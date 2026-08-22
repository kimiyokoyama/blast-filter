from blast_filter.models import BlastHit


def parse_blast_results(raw_results: str) -> list[BlastHit]:
    """
    Parse NCBI tabular BLAST output into BlastHit objects.

    Supports:
    - Standard 12-column BLAST tabular output
    - Simplified 6-column output used by this project

    Standard NCBI column order:
        qseqid
        sseqid
        pident
        length
        mismatch
        gapopen
        qstart
        qend
        sstart
        send
        evalue
        bitscore

    Parameters
    ----------
    raw_results : str
        Raw BLAST response returned by NCBI.

    Returns
    -------
    list[BlastHit]
        Parsed BLAST alignment hits.

    Raises
    ------
    ValueError
        If a BLAST data row has an unexpected format.
    """

    if not raw_results.strip():
        return []

    hits: list[BlastHit] = []

    for line_number, line in enumerate(
        raw_results.splitlines(),
        start=1,
    ):
        line = line.strip()

        # Skip blank lines.
        if not line:
            continue

        # Skip BLAST comment lines.
        if line.startswith("#"):
            continue

        # Skip HTML/control lines surrounding NCBI's <PRE> output.
        if (
            line.startswith("<")
            or line.startswith("-->")
            or line.startswith("QBlastInfo")
            or line.startswith("Status=")
        ):
            continue

        # BLAST tabular results are whitespace separated.
        columns = line.split()

        try:
            # Standard NCBI BLAST tabular output.
            if len(columns) == 12:
                hit = BlastHit(
                    query_id=columns[0],
                    subject_id=columns[1],
                    percent_identity=float(columns[2]),
                    alignment_length=int(columns[3]),
                    query_start=int(columns[6]),
                    query_end=int(columns[7]),
                    subject_start=int(columns[8]),
                    subject_end=int(columns[9]),
                    evalue=float(columns[10]),
                    bit_score=float(columns[11]),
                )

            # Our simplified six-column representation.
            elif len(columns) == 6:
                hit = BlastHit(
                    query_id=columns[0],
                    subject_id=columns[1],
                    percent_identity=float(columns[2]),
                    alignment_length=int(columns[3]),
                    evalue=float(columns[4]),
                    bit_score=float(columns[5]),
                )

            else:
                raise ValueError(
                    f"expected 6 or 12 columns, "
                    f"found {len(columns)}"
                )

        except ValueError as error:
            raise ValueError(
                f"Invalid BLAST row {line_number}: "
                f"{line}"
            ) from error

        hits.append(hit)

    return hits


def filter_hits(
    hits: list[BlastHit],
    minimum_identity: float,
) -> list[BlastHit]:
    """
    Filter BLAST hits by minimum percent identity.

    Parameters
    ----------
    hits : list[BlastHit]
        BLAST hits to filter.

    minimum_identity : float
        Minimum allowed percent identity, from 0 to 100.

    Returns
    -------
    list[BlastHit]
        Hits whose percent identity is greater than or equal to
        the threshold.

    Raises
    ------
    ValueError
        If minimum_identity is outside the range 0-100.
    """

    if not 0 <= minimum_identity <= 100:
        raise ValueError(
            "minimum_identity must be between 0 and 100."
        )

    return [
        hit
        for hit in hits
        if hit.percent_identity >= minimum_identity
    ]