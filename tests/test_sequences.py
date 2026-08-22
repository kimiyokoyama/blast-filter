from unittest.mock import Mock, patch

import pytest # type: ignore

from blast_filter.models import BlastHit # type: ignore
from blast_filter.sequences import ( # type: ignore
    extract_unique_hits,
    fetch_hit_sequence,
    get_subject_region,
    rename_fasta_header,
)


def make_hit(
    subject_id="ABC123.1",
    start=100,
    end=200,
):
    return BlastHit(
        query_id="query1",
        subject_id=subject_id,
        percent_identity=98.5,
        alignment_length=101,
        evalue=1e-50,
        bit_score=500.0,
        subject_start=start,
        subject_end=end,
    )


def test_forward_subject_region():
    hit = make_hit(
        start=100,
        end=200,
    )

    start, stop, strand = get_subject_region(hit)

    assert start == 100
    assert stop == 200
    assert strand == 1


def test_reverse_subject_region():
    hit = make_hit(
        start=200,
        end=100,
    )

    start, stop, strand = get_subject_region(hit)

    assert start == 100
    assert stop == 200
    assert strand == 2


def test_missing_subject_coordinates():
    hit = make_hit()

    hit.subject_start = None

    with pytest.raises(ValueError):
        get_subject_region(hit)


def test_extract_unique_hits():
    hit1 = make_hit(
        subject_id="ABC123.1",
        start=100,
        end=200,
    )

    hit2 = make_hit(
        subject_id="ABC123.1",
        start=100,
        end=200,
    )

    hit3 = make_hit(
        subject_id="ABC123.1",
        start=300,
        end=400,
    )

    result = extract_unique_hits(
        [hit1, hit2, hit3]
    )

    assert len(result) == 2


@patch("blast_filter.sequences.requests.get")
def test_fetch_hit_sequence(mock_get):
    hit = make_hit()

    mock_response = Mock()

    mock_response.text = (
        ">ABC123.1 test sequence\n"
        "ATGCATGC\n"
    )

    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    result = fetch_hit_sequence(hit)

    assert ">ABC123.1" in result
    assert "ATGCATGC" in result

    _, kwargs = mock_get.call_args

    assert kwargs["params"]["seq_start"] == 100
    assert kwargs["params"]["seq_stop"] == 200
    assert kwargs["params"]["strand"] == 1


@patch("blast_filter.sequences.requests.get")
def test_fetch_reverse_hit_sequence(mock_get):
    hit = make_hit(
        start=200,
        end=100,
    )

    mock_response = Mock()

    mock_response.text = (
        ">ABC123.1 reverse sequence\n"
        "ATGCATGC\n"
    )

    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    fetch_hit_sequence(hit)

    _, kwargs = mock_get.call_args

    assert kwargs["params"]["seq_start"] == 100
    assert kwargs["params"]["seq_stop"] == 200
    assert kwargs["params"]["strand"] == 2


def test_rename_fasta_header():
    hit = make_hit(
        subject_id="ABC123.1",
        start=100,
        end=200,
    )

    fasta_text = (
        ">ABC123.1 original header\n"
        "ATGCATGC\n"
    )

    result = rename_fasta_header(
        fasta_text,
        hit,
    )

    assert result.startswith(
        ">ABC123.1|start=100|end=200|"
        "strand=forward|identity=98.50"
    )