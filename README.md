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

## Current Status

### V1 — BLAST Search and Filtering

Implemented and tested:

- FASTA file reading
- IUPAC nucleotide sequence validation
- FASTA writing
- Remote `blastn` submission to NCBI
- NCBI Request ID (RID) handling
- Asynchronous BLAST status polling
- Retrieval of completed BLAST results
- Parsing of standard NCBI tabular BLAST output
- Representation of BLAST alignments as Python objects
- User-defined percent identity filtering
- BLAST subject-coordinate tracking
- Forward/reverse strand detection
- Retrieval of matched nucleotide regions using NCBI EFetch
- Duplicate BLAST-region handling
- Generation of filtered FASTA files
- MUSCLE 5 multiple sequence alignment
- Automated tests for individual components
- Live integration testing against NCBI BLAST

### Current Pipeline

The following workflow has now been successfully implemented:

```text
Input FASTA
    ↓
NCBI BLAST
    ↓
BLAST results
    ↓
Parse BlastHit objects
    ↓
Percent identity filter
    ↓
Identify matched subject regions
    ↓
NCBI EFetch
    ↓
filtered_sequences.fasta
    ↓
MUSCLE 5
    ↓
alignment.fasta
```

### Next Development Stage

The next stage will extend the pipeline from sequence alignment into phylogenetic inference:

```text
alignment.fasta
    ↓
MEGA-CC
    ↓
tree.nwk
    ↓
FigTree
```

This stage will require explicit selection of phylogenetic analysis parameters, including tree-building method, substitution model, bootstrap settings, and treatment of gaps or missing data.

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
│       ├── models.py
│       ├── sequences.py
│       └── alignment.py
│
├── tests/
│   ├── test_fasta.py
│   ├── test_blast.py
│   ├── test_filter.py
│   ├── test_sequences.py
│   └── test_alignment.py
│
├── scripts/
│   ├── test_ncbi.py
│   └── test_sequence_fetch.py
│
├── examples/
│   └── example.fasta
│
├── results/
│   ├── filtered_sequences.fasta
│   └── alignment.fasta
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

Each parsed alignment is represented by a `BlastHit` dataclass.

The current model stores:

```text
query_id
subject_id
percent_identity
alignment_length
evalue
bit_score
query_start
query_end
subject_start
subject_end
```

The coordinate fields are important for downstream phylogenetic analysis because they allow the application to retrieve only the homologous region identified by BLAST.

For example:

```text
BlastHit
├── subject_id: CP050257.1
├── percent_identity: 100.0
├── alignment_length: 60
├── query_start: 1
├── query_end: 60
├── subject_start: 472297
├── subject_end: 472356
├── evalue: 2.49e-20
└── bit_score: 109
```

### `filtering.py`

Handles BLAST result parsing and filtering.

Current functions include:

- `parse_blast_results()` — converts NCBI tabular output into `BlastHit` objects
- `filter_hits()` — retains alignments meeting a user-defined minimum percent identity

The parser currently supports both the standard 12-column NCBI BLAST tabular representation and the simplified six-column representation used by internal tests.

### `sequences.py`

Handles retrieval of nucleotide regions identified by BLAST.

BLAST results can reference very large NCBI records, including complete chromosomes. The pipeline therefore does not retrieve an entire subject record for every hit. Instead, it uses the subject coordinates reported by BLAST to retrieve the corresponding matched region.

Current functionality includes:

- Extraction of unique BLAST regions
- Identification of subject coordinates
- Forward/reverse strand detection
- Nucleotide retrieval through NCBI EFetch
- Correct orientation of reverse-strand matches
- Research-friendly FASTA header generation
- Combined FASTA output for downstream alignment

For example, a BLAST alignment containing:

```text
subject: CP050257.1
subject start: 472297
subject end: 472356
```

results in retrieval of that specific region rather than the entire `CP050257.1` record.

Reverse-strand hits are detected when:

```text
subject_start > subject_end
```

and are retrieved in the appropriate orientation for alignment.

### `alignment.py`

Provides an interface between the Python pipeline and MUSCLE 5.

MUSCLE is treated as an external bioinformatics dependency rather than implementing multiple sequence alignment directly within the project.

The primary function is:

```python
run_muscle(
    input_fasta,
    output_fasta,
)
```

For example:

```python
from blast_filter.alignment import run_muscle

alignment = run_muscle(
    "results/filtered_sequences.fasta",
    "results/alignment.fasta",
)
```

Internally, the application executes the equivalent of:

```bash
muscle \
    -align results/filtered_sequences.fasta \
    -output results/alignment.fasta
```

The module also verifies that:

- The input FASTA exists
- MUSCLE is installed and available on `PATH`
- MUSCLE exits successfully
- The expected alignment file is produced

Normal automated tests mock the MUSCLE executable so that the test suite does not depend on an external installation.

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

### V1 — BLAST Search and Filtering 

```text
FASTA
→ NCBI BLAST
→ parse results
→ percent identity filtering
```

### V1.5 — Sequence Retrieval 

```text
filtered BLAST hits
→ identify subject coordinates
→ retrieve matched regions with NCBI EFetch
→ orient forward/reverse strands
→ filtered_sequences.fasta
```

### V2 — Multiple Sequence Alignment 

```text
filtered_sequences.fasta
→ MUSCLE 5
→ alignment.fasta
```

### V3 — Phylogenetic Inference ← NEXT

```text
alignment.fasta
→ MEGA-CC
→ tree.nwk
```

Planned work:

- Install and configure MEGA-CC
- Determine appropriate phylogenetic method
- Determine nucleotide substitution model
- Configure bootstrap analysis
- Configure treatment of gaps/missing data
- Create/export MEGA `.mao` analysis files
- Implement `phylogeny.py`
- Test Newick tree generation

### V4 — Tree Visualization

```text
tree.nwk
→ FigTree
```

Initial integration will focus on producing standards-compatible Newick files that can be opened directly in FigTree.

Automated styling or manipulation of FigTree project files is not currently a priority.

### V5 — Research-Quality Filtering

Potential additions include:

- Query coverage thresholds
- E-value thresholds
- Minimum alignment length
- Maximum number of hits
- Species/taxonomic metadata
- Representative sequence selection
- More sophisticated duplicate handling
- Configurable flanking regions
- Outgroup selection
- Run metadata
- Caching of NCBI results

### V6 — Unified Pipeline and CLI

The individual components will be combined into a single workflow such as:

```bash
blast-filter input.fasta \
    --identity 95 \
    --align \
    --tree
```

Conceptually:

```text
input.fasta
    │
    ▼
BLAST
    │
    ▼
Filter
    │
    ▼
Sequence retrieval
    │
    ▼
MUSCLE
    │
    ▼
MEGA
    │
    ▼
tree.nwk
```

### V7+ — User Interface

Once the scientific pipeline and its configuration options are stable, possible interfaces include:

- Expanded command-line interface
- Streamlit research application
- FastAPI backend
- Full-stack web application

The underlying scientific pipeline will remain independent of the user interface.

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

## Installation

### Python dependencies

The project currently requires Python and the `requests` package for communication with NCBI.

Development also requires `pytest`.

### MUSCLE

MUSCLE 5 must be installed separately because it is an external bioinformatics executable rather than a Python library.

When using Conda:

```bash
conda install bioconda::muscle
```

Verify the installation with:

```bash
which muscle
muscle -version
```

The project currently targets MUSCLE 5 and uses its `-align` and `-output` command-line interface.

### Running the test suite

From the project root:

```bash
PYTHONPATH=src pytest
```