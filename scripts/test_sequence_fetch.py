from blast_filter.blast import get_blast_results # type: ignore
from blast_filter.filtering import ( # type: ignore
    filter_hits,
    parse_blast_results,
)
from blast_filter.sequences import fetch_hit_sequences # type: ignore


RID = "8MA7K53T014"


def main():
    print(f"Retrieving BLAST results for RID: {RID}")

    raw_results = get_blast_results(RID)

    hits = parse_blast_results(raw_results)

    print(f"Parsed {len(hits)} BLAST alignments.")

    filtered_hits = filter_hits(
        hits,
        minimum_identity=99.0,
    )

    print(
        f"{len(filtered_hits)} alignments "
        "passed the identity threshold."
    )

    # Keep this small for the first real sequence-fetch test.
    test_hits = filtered_hits[:5]

    print(
        f"Fetching {len(test_hits)} matched "
        "sequence regions from NCBI..."
    )

    output_path = fetch_hit_sequences(
        test_hits,
        "results/filtered_sequences.fasta",
    )

    print(f"Saved sequences to: {output_path}")


if __name__ == "__main__":
    main()