from dataclasses import dataclass


@dataclass
class BlastHit:
    """
    Represents one BLAST alignment hit.

    Attributes
    ----------
    query_id : str
        Identifier for the query sequence.

    subject_id : str
        Identifier or accession for the matched database sequence.

    percent_identity : float
        Percent identity of the alignment.

    alignment_length : int
        Length of the aligned region.

    evalue : float
        BLAST E-value for the hit.

    bit_score : float
        BLAST bit score for the hit.
    """

    query_id: str
    subject_id: str
    percent_identity: float
    alignment_length: int
    evalue: float
    bit_score: float