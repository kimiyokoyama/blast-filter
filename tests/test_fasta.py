import pytest # type: ignore

from blast_filter.fasta import ( # type: ignore
    load_fasta,
    validate_nucleotide_sequence,
    write_fasta,
)

def test_valid_nucleotide_sequence():
    result = validate_nucleotide_sequence("atgc")

    assert result == "ATGC"


def test_invalid_nucleotide_sequence():
    with pytest.raises(ValueError):
        validate_nucleotide_sequence("ATGCZ")


def test_gaps_not_allowed_by_default():
    with pytest.raises(ValueError):
        validate_nucleotide_sequence("ATGC--ATGC")


def test_gaps_allowed():
    result = validate_nucleotide_sequence(
        "ATGC--ATGC",
        allow_gaps=True,
    )

    assert result == "ATGC--ATGC"


def test_load_fasta(tmp_path):
    fasta_file = tmp_path / "test.fasta"

    fasta_file.write_text(
        ">sequence_1\n"
        "ATGCATGC\n"
        ">sequence_2\n"
        "ggccaatt\n"
    )

    sequences = load_fasta(fasta_file)

    assert sequences == {
        "sequence_1": "ATGCATGC",
        "sequence_2": "GGCCAATT",
    }


def test_write_fasta(tmp_path):
    output_file = tmp_path / "output.fasta"

    sequences = {
        "sequence_1": "ATGCATGC",
        "sequence_2": "GGCCAATT",
    }

    write_fasta(
        sequences,
        output_file,
    )

    contents = output_file.read_text()

    assert ">sequence_1" in contents
    assert "ATGCATGC" in contents
    assert ">sequence_2" in contents
    assert "GGCCAATT" in contents