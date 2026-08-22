from pathlib import Path


# Standard IUPAC nucleotide symbols.
# Includes:
# A, C, G, T = standard DNA bases
# U = RNA uracil
# N = any nucleotide
# R, Y, K, M, S, W, B, D, H, V = ambiguity codes
ALLOWED_NUCLEOTIDES = set("ACGTUNRYKMSWBDHV")


def read_fasta(file_path: str | Path) -> dict[str, str]:
    """
    Read sequences from a FASTA file.

    Parameters
    ----------
    file_path : str | Path
        Path to the FASTA file.

    Returns
    -------
    dict[str, str]
        Dictionary mapping FASTA headers to nucleotide sequences.

        Example:
        {
            "sequence_1": "ATGCGTACGTA",
            "sequence_2": "GGCTAACGTTA"
        }

    Raises
    ------
    FileNotFoundError
        If the FASTA file does not exist.

    ValueError
        If the FASTA file is empty, contains sequence data before
        the first header, contains an empty header, or contains
        duplicate headers.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"FASTA file not found: {file_path}"
        )

    if not file_path.is_file():
        raise ValueError(
            f"FASTA path is not a file: {file_path}"
        )

    sequences: dict[str, str] = {}

    current_id: str | None = None
    current_sequence: list[str] = []

    with file_path.open("r", encoding="utf-8") as fasta_file:
        for line_number, line in enumerate(fasta_file, start=1):
            line = line.strip()

            # Ignore blank lines.
            if not line:
                continue

            # Beginning of a new FASTA record.
            if line.startswith(">"):
                # Save the previous sequence before starting a new one.
                if current_id is not None:
                    sequences[current_id] = "".join(current_sequence)

                current_id = line[1:].strip()

                if not current_id:
                    raise ValueError(
                        f"Empty FASTA header at line {line_number}."
                    )

                if current_id in sequences:
                    raise ValueError(
                        f"Duplicate FASTA header found: '{current_id}'."
                    )

                current_sequence = []

            else:
                if current_id is None:
                    raise ValueError(
                        "Invalid FASTA file: sequence data found "
                        f"before the first header at line {line_number}."
                    )

                # Remove internal whitespace in case sequences contain spaces.
                cleaned_line = "".join(line.split())
                current_sequence.append(cleaned_line)

    # Save final FASTA record.
    if current_id is not None:
        if current_id in sequences:
            raise ValueError(
                f"Duplicate FASTA header found: '{current_id}'."
            )

        sequences[current_id] = "".join(current_sequence)

    if not sequences:
        raise ValueError(
            f"No FASTA records found in file: {file_path}"
        )

    return sequences


def validate_nucleotide_sequence(
    sequence: str,
    *,
    allow_gaps: bool = False,
) -> str:
    """
    Clean and validate a nucleotide sequence.

    Parameters
    ----------
    sequence : str
        Nucleotide sequence to validate.

    allow_gaps : bool, default=False
        Whether '-' gap characters should be allowed.

        Gaps are generally inappropriate for raw BLAST queries,
        but will be useful later for aligned MUSCLE output.

    Returns
    -------
    str
        Cleaned, uppercase nucleotide sequence.

    Raises
    ------
    ValueError
        If the sequence is empty or contains invalid characters.
    """

    # Remove all whitespace and normalize case.
    cleaned_sequence = "".join(sequence.split()).upper()

    if not cleaned_sequence:
        raise ValueError("Nucleotide sequence cannot be empty.")

    allowed = ALLOWED_NUCLEOTIDES.copy()

    if allow_gaps:
        allowed.add("-")

    invalid_characters = set(cleaned_sequence) - allowed

    if invalid_characters:
        invalid_display = ", ".join(
            sorted(invalid_characters)
        )

        raise ValueError(
            "Invalid nucleotide character(s) found: "
            f"{invalid_display}"
        )

    return cleaned_sequence


def validate_fasta_sequences(
    sequences: dict[str, str],
    *,
    allow_gaps: bool = False,
) -> dict[str, str]:
    """
    Validate every nucleotide sequence in a parsed FASTA collection.

    Parameters
    ----------
    sequences : dict[str, str]
        Dictionary mapping FASTA headers to nucleotide sequences.

    allow_gaps : bool, default=False
        Whether '-' characters should be allowed.

    Returns
    -------
    dict[str, str]
        New dictionary containing cleaned, validated sequences.

    Raises
    ------
    ValueError
        If the collection is empty or any sequence is invalid.
    """

    if not sequences:
        raise ValueError("No FASTA sequences were provided.")

    validated_sequences: dict[str, str] = {}

    for sequence_id, sequence in sequences.items():
        if not sequence_id.strip():
            raise ValueError("FASTA sequence ID cannot be empty.")

        try:
            validated_sequences[sequence_id] = (
                validate_nucleotide_sequence(
                    sequence,
                    allow_gaps=allow_gaps,
                )
            )

        except ValueError as error:
            raise ValueError(
                f"Invalid sequence '{sequence_id}': {error}"
            ) from error

    return validated_sequences


def load_fasta(
    file_path: str | Path,
    *,
    allow_gaps: bool = False,
) -> dict[str, str]:
    """
    Read and validate a nucleotide FASTA file.

    This is the main convenience function other parts of the
    application should normally use.

    Parameters
    ----------
    file_path : str | Path
        Path to the FASTA file.

    allow_gaps : bool, default=False
        Whether '-' gap characters should be accepted.

    Returns
    -------
    dict[str, str]
        Parsed and validated nucleotide sequences.
    """

    sequences = read_fasta(file_path)

    return validate_fasta_sequences(
        sequences,
        allow_gaps=allow_gaps,
    )


def write_fasta(
    sequences: dict[str, str],
    file_path: str | Path,
    *,
    line_width: int = 80,
    allow_gaps: bool = False,
) -> None:
    """
    Write nucleotide sequences to a FASTA file.

    Parameters
    ----------
    sequences : dict[str, str]
        Dictionary mapping sequence headers to sequences.

    file_path : str | Path
        Destination FASTA file.

    line_width : int, default=80
        Number of nucleotide characters written per line.

    allow_gaps : bool, default=False
        Whether '-' gap characters should be permitted.

    Raises
    ------
    ValueError
        If sequences are invalid or line_width is less than 1.
    """

    if line_width < 1:
        raise ValueError(
            "FASTA line width must be at least 1."
        )

    validated_sequences = validate_fasta_sequences(
        sequences,
        allow_gaps=allow_gaps,
    )

    file_path = Path(file_path)

    # Create parent folders if they do not yet exist.
    file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with file_path.open("w", encoding="utf-8") as fasta_file:
        for sequence_id, sequence in validated_sequences.items():
            fasta_file.write(f">{sequence_id}\n")

            for start in range(0, len(sequence), line_width):
                fasta_file.write(
                    sequence[start:start + line_width] + "\n"
                )