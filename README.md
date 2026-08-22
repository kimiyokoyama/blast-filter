# BLAST Filter

*README Written and Edited by ChatGPT*

BLAST Filter is a Python research tool for running nucleotide FASTA sequences through the NCBI BLAST API and filtering returned alignments according to user-defined sequence similarity criteria.

The current version supports FASTA parsing and validation, remote NCBI BLAST submission, asynchronous BLAST job monitoring, BLAST result parsing, and percent-identity filtering.

The project is being developed toward a broader phylogenetic analysis workflow in which filtered BLAST sequences can be retrieved, aligned with MUSCLE, analyzed phylogenetically, and exported for visualization in tools such as FigTree.

## Project Goals

The initial goal is to automate the workflow:

```text
FASTA
  ↓
NCBI BLAST
  ↓
Parse BLAST results
  ↓
Filter by percent identity
  ↓
Filtered results
```

Future versions will extend this to:

```text
FASTA
  ↓
NCBI BLAST
  ↓
Filter hits
  ↓
Retrieve matching sequences
  ↓
MUSCLE alignment
  ↓
Phylogenetic analysis
  ↓
Newick tree
  ↓
FigTree visualization
```

## Current Status

### V1 — BLAST API and identity filtering

Currently implemented:

- FASTA file reading
- Nucleotide sequence validation
- FASTA writing
- Remote `blastn` submission to NCBI
- NCBI Request ID (RID) handling
- Asynchronous BLAST status polling
- Retrieval of completed BLAST results
- Parsing of standard NCBI tabular BLAST output
- Representation of BLAST alignments as Python objects
- Filtering by user-defined percent identity
- Unit tests for FASTA, BLAST, and filtering functionality
- Live integration testing against the NCBI BLAST service

Still to be completed for V1:

- CSV result export
- End-to-end FASTA → BLAST → filter → CSV pipeline
- Command-line interface

## Project Structure

```text
blast-filter-project/
│
├── src/
│   └── blast_filter/
│       ├── __init__.py
│       ├── fasta.py
│       ├── blast.py
│       ├── filtering.py
│       └── models.py
│
├── tests/
│   ├── test_fasta.py
│   ├── test_blast.py
│   └── test_filter.py
│
├── scripts/
│   └── test_ncbi.py
│
├── examples/
│   └── example.fasta
│
├── results/
│
├── pyproject.toml
└── README.md
```

### `fasta.py`

Handles FASTA input and output.

Current functions include:

- `read_fasta()` — reads FASTA records into Python
- `validate_nucleotide_sequence()` — validates nucleotide sequences using IUPAC nucleotide symbols
- `validate_fasta_sequences()` — validates all sequences in a FASTA collection
- `load_fasta()` — reads and validates a FASTA file
- `write_fasta()` — writes sequences to FASTA format

Raw BLAST query sequences do not permit alignment gaps by default. Gap characters can optionally be allowed to support future aligned sequence files.

### `blast.py`

Handles communication with the remote NCBI BLAST service.

Current functions include:

- `submit_blast()` — submits a sequence and returns an NCBI RID
- `check_blast_status()` — checks whether a submitted search is waiting, ready, failed, or unknown
- `wait_for_blast()` — polls NCBI until a search completes
- `get_blast_results()` — retrieves completed BLAST results
- `run_blast()` — convenience function for submission, waiting, and retrieval

BLAST searches are asynchronous. Submission therefore returns an RID rather than immediately returning search results.

### `models.py`

Defines structured representations of research data.

The current `BlastHit` dataclass represents one BLAST alignment and stores:

```text
query_id
subject_id
percent_identity
alignment_length
evalue
bit_score
```

Keeping BLAST hits as structured objects separates downstream filtering and analysis from NCBI's response format.

### `filtering.py`

Handles BLAST result parsing and filtering.

Current functions include:

- `parse_blast_results()` — converts NCBI tabular output into `BlastHit` objects
- `filter_hits()` — retains alignments meeting a user-defined minimum percent identity

The parser currently supports both the standard 12-column NCBI BLAST tabular representation and the simplified six-column representation used by internal tests.

## BLAST Result Model

NCBI's standard tabular BLAST output contains:

```text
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
```

V1 currently preserves the fields needed for the initial filtering workflow:

| Field | Meaning |
| --- | --- |
| `query_id` | Query sequence identifier |
| `subject_id` | Accession/identifier of the matching database sequence |
| `percent_identity` | Percent identity across the alignment |
| `alignment_length` | Length of the aligned region |
| `evalue` | Expected number of comparable matches occurring by chance |
| `bit_score` | Normalized BLAST alignment score |

Additional BLAST metadata will be preserved in later versions as additional filtering criteria are introduced.

## Example Workflow

Load a FASTA file:

```python
from blast_filter.fasta import load_fasta

sequences = load_fasta("examples/example.fasta")
```

Run one sequence through BLAST:

```python
from blast_filter.blast import run_blast

raw_results = run_blast(sequences["sequence_1"])
```

Parse the BLAST response:

```python
from blast_filter.filtering import parse_blast_results

hits = parse_blast_results(raw_results)
```

Filter by percent identity:

```python
from blast_filter.filtering import filter_hits

filtered_hits = filter_hits(
    hits,
    minimum_identity=95.0,
)
```

The complete V1 workflow will eventually expose these operations through a single pipeline and command-line interface.

## Testing

The project uses `pytest`.

Run all local tests from the project root with:

```bash
PYTHONPATH=src pytest
```

Tests are separated according to application component:

```text
test_fasta.py
    FASTA parsing, validation, and writing

test_blast.py
    NCBI communication logic using mocked HTTP responses

test_filter.py
    BLAST parsing and filtering
```

Network requests are mocked in the normal test suite. This prevents routine testing from repeatedly submitting jobs to NCBI.

### Live NCBI Integration Test

A separate integration script is provided at:

```text
scripts/test_ncbi.py
```

This script can be used to verify actual communication with NCBI.

It is intentionally kept separate from the normal pytest suite because running it contacts the live NCBI BLAST service.

Run it with:

```bash
PYTHONPATH=src python scripts/test_ncbi.py
```

## Design Principles

### Separation of responsibilities

The project intentionally separates:

```text
FASTA handling
      ↓
BLAST communication
      ↓
BLAST parsing
      ↓
Filtering
      ↓
Output / downstream analysis
```

This allows individual components to change without requiring the entire pipeline to be rewritten.

For example, downstream analysis code should operate on `BlastHit` objects rather than directly interpreting NCBI responses.

### Research reproducibility

Future versions will preserve:

- Original FASTA input
- BLAST request information
- Filtering parameters
- Raw BLAST results
- Filtered results
- Retrieved sequences
- Alignment files
- Tree files
- Run metadata

A future analysis directory may therefore resemble:

```text
results/
└── run_YYYY-MM-DD/
    ├── 01_blast_results.csv
    ├── 02_filtered_hits.csv
    ├── 03_sequences.fasta
    ├── 04_alignment.fasta
    ├── 05_tree.nwk
    └── run_metadata.json
```

## Roadmap

### V1 — BLAST API

```text
FASTA
→ NCBI BLAST
→ parse results
→ percent identity filtering
→ CSV
```

### V1.5 — Phylogenetics-ready FASTA

```text
filtered BLAST hits
→ accession extraction
→ NCBI sequence retrieval
→ filtered_sequences.fasta
```

### V2 — Research-quality filtering

Planned filtering and selection options include:

- Percent identity
- Query coverage
- E-value
- Alignment length
- Maximum hits
- Duplicate handling
- Species metadata
- Representative sequence selection
- Run caching and metadata

### V3 — Multiple Sequence Alignment

```text
filtered_sequences.fasta
→ MUSCLE
→ alignment.fasta
```

MUSCLE should be treated as an external alignment engine rather than reimplementing multiple sequence alignment within this project.

### V4 — Phylogenetic Analysis

```text
alignment.fasta
→ phylogenetic inference
→ tree.nwk
```

Potential integration with MEGA or another phylogenetic inference engine will be evaluated at this stage.

### V5 — Tree Visualization

```text
tree.nwk
→ FigTree
```

The initial goal will be production of standards-compatible Newick output rather than tightly coupling the application to a specific visualization program.

### V6+ — User Interface

Once the scientific pipeline is stable, possible interfaces include:

- Expanded command-line interface
- Streamlit research interface
- FastAPI backend
- Full-stack web application

The core scientific pipeline will remain independent of the interface.

## Important Biological Considerations

Percent identity alone is not necessarily sufficient to determine whether a BLAST hit is biologically useful.

For example, a short alignment with 100% identity may be less informative than a nearly full-length alignment with slightly lower identity.

Future versions will therefore incorporate query coverage, alignment length, E-value, and other selection criteria.

BLAST may also return multiple alignments against the same subject accession. These represent separate matching regions/HSPs and are currently retained independently. Future versions will provide configurable deduplication and representative-hit selection.

These decisions are intentionally treated as biological analysis choices rather than hidden implementation details.

## Development

Current development environment:

```text
Python 3.13
pytest
requests
```

The project currently uses a `src` layout. During development, commands can be run using:

```bash
PYTHONPATH=src ...
```

Packaging and editable installation will be configured as the command-line interface is developed.