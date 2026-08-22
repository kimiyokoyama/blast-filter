import pytest # type: ignore

from blast_filter.filtering import ( # type: ignore
    filter_hits,
    parse_blast_results,
)


def test_parse_blast_results():
    raw_results = (
        "query1\tABC123.1\t98.5\t450\t1e-50\t500.2\n"
        "query1\tXYZ789.1\t92.1\t430\t2e-40\t420.0\n"
    )

    hits = parse_blast_results(raw_results)

    assert len(hits) == 2

    assert hits[0].query_id == "query1"
    assert hits[0].subject_id == "ABC123.1"
    assert hits[0].percent_identity == 98.5
    assert hits[0].alignment_length == 450
    assert hits[0].evalue == 1e-50
    assert hits[0].bit_score == 500.2


def test_filter_hits():
    raw_results = (
        "query1\tABC123.1\t98.5\t450\t1e-50\t500.2\n"
        "query1\tXYZ789.1\t92.1\t430\t2e-40\t420.0\n"
        "query1\tDEF456.1\t95.0\t440\t3e-45\t460.5\n"
    )

    hits = parse_blast_results(raw_results)

    filtered = filter_hits(
        hits,
        minimum_identity=95.0,
    )

    assert len(filtered) == 2

    assert filtered[0].subject_id == "ABC123.1"
    assert filtered[1].subject_id == "DEF456.1"


def test_filter_includes_exact_threshold():
    raw_results = (
        "query1\tABC123.1\t95.0\t450\t1e-50\t500.2\n"
    )

    hits = parse_blast_results(raw_results)

    filtered = filter_hits(
        hits,
        minimum_identity=95.0,
    )

    assert len(filtered) == 1


def test_invalid_identity_threshold():
    with pytest.raises(ValueError):
        filter_hits([], minimum_identity=105.0)


def test_empty_results():
    hits = parse_blast_results("")

    assert hits == []


def test_invalid_blast_row():
    raw_results = (
        "query1\tABC123.1\t98.5\n"
    )

    with pytest.raises(ValueError):
        parse_blast_results(raw_results)

def test_parse_real_ncbi_tabular_output():
    raw_results = """
<p><!--
QBlastInfoBegin
        Status=READY
QBlastInfoEnd
--><p>
<PRE>
# blastn
# Query:
# Database: core_nt
# Fields: query acc.ver, subject acc.ver, % identity, alignment length, mismatches, gap opens, q. start, q. end, s. start, s. end, evalue, bit score
Query_5646039\tCP050257.1\t100.000\t60\t0\t0\t1\t60\t472297\t472356\t2.49e-20\t109
Query_5646039\tOR395598.1\t98.500\t60\t1\t0\t1\t60\t9\t68\t1.20e-18\t104
</PRE>
"""

    hits = parse_blast_results(raw_results)

    assert len(hits) == 2

    first = hits[0]

    assert first.query_id == "Query_5646039"
    assert first.subject_id == "CP050257.1"
    assert first.percent_identity == 100.0
    assert first.alignment_length == 60
    assert first.evalue == 2.49e-20
    assert first.bit_score == 109.0

    second = hits[1]

    assert second.subject_id == "OR395598.1"
    assert second.percent_identity == 98.5

    assert first.query_start == 1
    assert first.query_end == 60

    assert first.subject_start == 472297
    assert first.subject_end == 472356

def test_parser_ignores_ncbi_html_wrapper():
    raw_results = """
<p><!--
QBlastInfoBegin
Status=READY
QBlastInfoEnd
--><p>
<PRE>
# blastn
query1\tABC123.1\t98.5\t450\t0\t0\t1\t450\t1\t450\t1e-50\t500.2
</PRE>
"""

    hits = parse_blast_results(raw_results)

    assert len(hits) == 1
    assert hits[0].subject_id == "ABC123.1"