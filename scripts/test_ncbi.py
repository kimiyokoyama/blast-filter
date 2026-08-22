from blast_filter.blast import get_blast_results # type: ignore
from blast_filter.filtering import ( # type: ignore
    filter_hits,
    parse_blast_results,
)


RID = "8MA7K53T014"


def main():
    print(f"Retrieving BLAST request: {RID}")

    raw_results = get_blast_results(RID)

    hits = parse_blast_results(raw_results)

    print(f"\nParsed {len(hits)} BLAST alignments.")

    minimum_identity = 99.0

    filtered_hits = filter_hits(
        hits,
        minimum_identity=minimum_identity,
    )

    print(
        f"{len(filtered_hits)} alignments "
        f"have >= {minimum_identity}% identity."
    )

    print("\nFirst 10 filtered hits:\n")

    for hit in filtered_hits[:10]:
        print(
            f"{hit.subject_id:15} "
            f"{hit.percent_identity:7.2f}% "
            f"length={hit.alignment_length:4} "
            f"E={hit.evalue:.2e} "
            f"bitscore={hit.bit_score:.1f}"
        )


if __name__ == "__main__":
    main()