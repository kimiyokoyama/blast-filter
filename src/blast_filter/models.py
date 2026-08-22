from dataclasses import dataclass


@dataclass
class BlastHit:
    """
    Represents one BLAST alignment hit.
    """

    query_id: str
    subject_id: str
    percent_identity: float
    alignment_length: int
    evalue: float
    bit_score: float

    query_start: int | None = None
    query_end: int | None = None

    subject_start: int | None = None
    subject_end: int | None = None