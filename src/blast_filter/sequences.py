from pathlib import Path

import requests # type: ignore

from .models import BlastHit


EFETCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/"
    "entrez/eutils/efetch.fcgi"
)


def extract_unique_hits(
    hits: list[BlastHit],
) -> list[BlastHit]:
    """
    Remove duplicate BLAST hits based on accession and coordinates.

    Parameters
    ----------
    hits : list[BlastHit]
        BLAST hits.

    Returns
    -------
    list[BlastHit]
        Unique hits, preserving original order.
    """

    seen = set()
    unique_hits = []

    for hit in hits:
        key = (
            hit.subject_id,
            hit.subject_start,
            hit.subject_end,
        )

        if key not in seen:
            seen.add(key)
            unique_hits.append(hit)

    return unique_hits


def get_subject_region(
    hit: BlastHit,
) -> tuple[int, int, int]:
    """
    Determine sequence coordinates and strand for an NCBI EFetch request.

    Returns
    -------
    tuple[int, int, int]
        (start, stop, strand)

        strand = 1 for forward strand
        strand = 2 for reverse strand

    Raises
    ------
    ValueError
        If the BLAST hit does not contain subject coordinates.
    """

    if (
        hit.subject_start is None
        or hit.subject_end is None
    ):
        raise ValueError(
            f"BLAST hit {hit.subject_id} does not contain "
            "subject coordinates."
        )

    if hit.subject_start <= hit.subject_end:
        return (
            hit.subject_start,
            hit.subject_end,
            1,
        )

    return (
        hit.subject_end,
        hit.subject_start,
        2,
    )


def fetch_hit_sequence(
    hit: BlastHit,
    *,
    database: str = "nuccore",
) -> str:
    """
    Retrieve the nucleotide region corresponding to one BLAST hit.

    Parameters
    ----------
    hit : BlastHit
        BLAST hit containing accession and subject coordinates.

    database : str, default="nuccore"
        NCBI Entrez nucleotide database.

    Returns
    -------
    str
        FASTA-formatted sequence corresponding to the matched region.

    Raises
    ------
    requests.HTTPError
        If the NCBI request fails.

    RuntimeError
        If NCBI returns an empty response.
    """

    start, stop, strand = get_subject_region(hit)

    parameters = {
        "db": database,
        "id": hit.subject_id,
        "rettype": "fasta",
        "retmode": "text",
        "seq_start": start,
        "seq_stop": stop,
        "strand": strand,
    }

    response = requests.get(
        EFETCH_URL,
        params=parameters,
        timeout=60,
    )

    response.raise_for_status()

    fasta_text = response.text.strip()

    if not fasta_text:
        raise RuntimeError(
            f"NCBI returned no sequence for "
            f"{hit.subject_id}:{start}-{stop}"
        )

    return fasta_text


def rename_fasta_header(
    fasta_text: str,
    hit: BlastHit,
) -> str:
    """
    Replace the NCBI FASTA header with a compact research-friendly header.

    The new header preserves accession, coordinates, and percent identity.
    """

    lines = fasta_text.splitlines()

    if not lines:
        raise ValueError("Empty FASTA text.")

    start, stop, strand = get_subject_region(hit)

    strand_name = (
        "forward"
        if strand == 1
        else "reverse"
    )

    header = (
        f">{hit.subject_id}"
        f"|start={start}"
        f"|end={stop}"
        f"|strand={strand_name}"
        f"|identity={hit.percent_identity:.2f}"
    )

    return "\n".join(
        [header] + lines[1:]
    ) + "\n"


def fetch_hit_sequences(
    hits: list[BlastHit],
    output_path: str | Path,
    *,
    database: str = "nuccore",
) -> Path:
    """
    Retrieve BLAST-matched sequence regions and save them as FASTA.

    Parameters
    ----------
    hits : list[BlastHit]
        Filtered BLAST hits.

    output_path : str | Path
        Destination FASTA file.

    database : str, default="nuccore"
        NCBI Entrez database.

    Returns
    -------
    Path
        Path to the resulting FASTA file.
    """

    if not hits:
        raise ValueError(
            "At least one BLAST hit is required."
        )

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    unique_hits = extract_unique_hits(hits)

    fasta_records = []

    for hit in unique_hits:
        fasta_text = fetch_hit_sequence(
            hit,
            database=database,
        )

        renamed = rename_fasta_header(
            fasta_text,
            hit,
        )

        fasta_records.append(renamed)

    output_path.write_text(
        "".join(fasta_records),
        encoding="utf-8",
    )

    return output_path