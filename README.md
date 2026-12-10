# Building a Clean Indic Training Corpus
## Flam Data Curation Engineer Assignment

A Python-based data curation pipeline for collecting, cleaning, normalizing, classifying, deduplicating and preparing Hindi and Hinglish text for LLM training and evaluation.

The objective is to build a reproducible Hindi and Hinglish corpus from public sources, maintain a document-level processing ledger, create a held-out evaluation set and check for contamination between training and evaluation data.

---

## 1. Project Overview

This project collects text from two public sources:

1. **PHINC** – a Hinglish dataset containing Hindi written in the Latin script.
2. **Hindi Wikipedia** – Hindi text primarily written in Devanagari.

The collected data is converted into a common JSONL representation and processed through a Python pipeline.

The pipeline performs:

- Input reading and document identification.
- Unicode normalization and whitespace cleanup.
- Language identification.
- Low-quality text filtering.
- PII detection and redaction.
- Exact deduplication.
- Near-duplicate detection.
- Evaluation-set creation.
- Exact and cross-script contamination checks.
- Output generation and processing statistics.

The implementation aims to make the processing steps understandable, reproducible and configurable.

## 2. End-to-End Pipeline Architecture

The following diagram shows how the data moves through the project.

```mermaid
flowchart TD
    A["Public Data Sources"] --> B["PHINC Dataset"]
    A --> C["Hindi Wikipedia Dump"]

    B --> D["Raw Data"]
    C --> D

    D --> E["Source Preparation"]
    E --> F["Processed JSONL Files"]

    F --> G["run.sh"]
    G --> H["Document Reader"]

    H --> I["Unicode Normalization"]
    I --> J["Language Identification"]

    J --> K["Quality Filtering"]
    K --> L["PII Detection and Redaction"]

    L --> M["Exact Deduplication"]
    M --> N["Near-Duplicate Detection"]

    N --> O["Unique Documents"]
    O --> P["Train / Evaluation Split"]

    P --> Q["Exact Contamination Check"]
    P --> R["Cross-Script Contamination Check"]

    Q --> S["Output Generation"]
    R --> S

    S --> T["clean.jsonl"]
    S --> U["eval.jsonl"]
    S --> V["ledger.jsonl"]
    S --> W["near_duplicates.jsonl"]
    S --> X["contamination Reports"]
    S --> Y["Pipeline Statistics"]
```

### Pipeline execution flow

| Stage | What happens | Main implementation |
|---|---|---|
| 1. Data collection | Download public source datasets | `download.sh` |
| 2. Source preparation | Prepare source data in JSONL format | Source preparation |
| 3. Input reading | Read documents from the input directory | `src/reader.py` |
| 4. Normalization | Normalize Unicode, remove unwanted control characters and normalize whitespace | `src/normalizer.py` |
| 5. Language identification | Assign language labels based on text characteristics | `src/language.py` |
| 6. Quality filtering | Reject empty, short, repetitive or low-quality documents | `src/quality.py` |
| 7. PII redaction | Detect and replace common Indian PII patterns | `src/pii.py` |
| 8. Exact deduplication | Identify exact duplicates using normalized text | `src/dedup.py` |
| 9. Near-duplicate detection | Identify similar documents using MinHash and LSH | `src/dedup.py` |
| 10. Evaluation split | Hold out 200 documents from training | `src/evaluation.py` |
| 11. Contamination checks | Check exact and cross-script matches between training and evaluation | `src/evaluation.py` |
| 12. Output generation | Write cleaned data, evaluation data, ledger and reports | `src/pipeline.py` |

---

## 3. Dataset Sources

Two public sources were used to collect Hindi and Hinglish documents.

### Source 1: PHINC

- **Dataset:** PHINC
- **Publisher:** LingoIITGN
- **Source URL:** https://huggingface.co/datasets/LingoIITGN/PHINC
- **Raw format:** CSV
- **Language:** Hinglish
- **License:** CC BY 4.0
- **Attribution:** Lingo Research Group, IIT Gandhinagar; PHINC dataset, Srivastava and Singh, W-NUT 2020.
- **Records converted:** 13,738

PHINC provides Hindi-English code-mixed text written using the Latin script. It is used as the Hinglish source.

### Source 2: Hindi Wikipedia

- **Dataset:** Hindi Wikipedia content export
- **Publisher:** Wikimedia Foundation
- **Source URL:** https://dumps.wikimedia.org/other/mediawiki_content_current/hiwiki/2026-12-01/xml/bzip2/
- **Raw format:** Compressed XML (BZ2)
- **Language:** Hindi
- **License:** CC BY-SA and GFDL
- **Download date:** 10 December 2026
- **Dump date:** 1 December 2026
- **Articles extracted:** 12,000
- **Raw dump:** Approximately 344 MiB

Wikipedia provides Hindi content primarily written in Devanagari.

### Source summary

| Source | Documents | Language | Format |
|---|---:|---|---|
| PHINC | 13,738 | Hinglish | CSV |
| Hindi Wikipedia | 12,000 | Hindi | XML/BZ2 |
| **Total** | **25,738** | Hindi and Hinglish | Mixed |

The original downloaded source files are kept separately from the processed JSONL files.

---

## 4. Repository Structure

```text
flam-hindi-corpus/
│
├── config/
│   └── config.json
│
├── data/
│   ├── raw/
│   │   ├── hinglish/
│   │   │   └── PHINC.csv
│   │   └── wikipedia/
│   │       └── hiwiki-2026-12-01.xml.bz2
│   │
│   ├── processed/
│   │   ├── hinglish.jsonl
│   │   └── hindi_wikipedia.jsonl
│   │
│   └── sample/
│       └── clean_sample.jsonl
│
├── metadata/
│   └── manifest.json
│
├── src/
│   ├── __init__.py
│   ├── reader.py
│   ├── normalizer.py
│   ├── language.py
│   ├── quality.py
│   ├── pii.py
│   ├── dedup.py
│   ├── evaluation.py
│   ├── config_loader.py
│   └── pipeline.py
│
├── output/
│   ├── clean.jsonl
│   ├── eval.jsonl
│   ├── ledger.jsonl
│   ├── near_duplicates.jsonl
│   ├── contamination.jsonl
│   └── cross_script_contamination.jsonl
│
├── download.sh
├── run.sh
├── requirements.txt
├── README.md
└── DECISIONS.md
```

### Explanation of the source files

#### `src/reader.py` — Input Reader

Responsible for reading documents from the input directory.

Supported input formats:

- `.txt`
- `.jsonl`
- `.json`

The reader traverses files in sorted order and yields document records containing text and source information.

The reader provides a common input representation so the rest of the pipeline does not need to depend on individual source formats.

#### `src/normalizer.py` — Unicode Normalization

Text normalization is important for Indic languages because visually similar text can have different Unicode representations.

The implementation:

- Applies Unicode NFC normalization.
- Removes the Byte Order Mark (BOM).
- Removes unwanted control and formatting characters.
- Preserves Devanagari ZWNJ and ZWJ characters.
- Normalizes spaces, tabs and newlines.
- Creates a normalized comparison key for deduplication.

The `comparison_key()` function removes punctuation and symbols and applies case folding before comparison.

This helps identify text that differs only in superficial formatting.

#### `src/language.py` — Language Identification

The pipeline assigns language labels using text characteristics instead of trusting labels supplied by the source dataset.

The supported labels are:

| Label | Meaning |
|---|---|
| `hi` | Hindi in Devanagari, including mixed English words |
| `hi-Latn` | Hindi written in Latin script, including Hinglish |
| `en` | English |
| `other` | Other or unclassified text |

The implementation uses script-character ratios and configurable thresholds.

The allowed training labels are configured in `config/config.json`.

#### `src/quality.py` — Quality Filtering

This module checks whether a document is suitable for inclusion in the corpus.

The current checks include:

- Empty text.
- Minimum text length.
- Minimum alphabetic-character ratio.
- Excessively repeated characters.

The goal is to remove clearly low-quality records without depending on a fixed list of document contents.

Short legitimate text and unusual formats remain an important area for manual quality review.

#### `src/pii.py` — Personally Identifiable Information Redaction

The pipeline applies pattern-based detection to common PII formats.

The requested replacement tokens are:

| PII type | Replacement |
|---|---|
| Indian phone number | `<PHONE>` |
| Email address | `<EMAIL>` |
| Aadhaar number | `<AADHAAR>` |
| PAN number | `<PAN>` |

Numbers that do not match the implemented PII patterns are retained.

The implementation is pattern-based and does not guarantee detection of every possible PII representation.

#### `src/dedup.py` — Exact and Near-Duplicate Detection

This module handles two types of duplicate detection.

**Exact deduplication**

- Normalizes the document using the comparison key.
- Generates a SHA-256 fingerprint.
- Identifies repeated normalized text.
- Retains one copy and marks repeated records as rejected in the processing ledger.

**Near-duplicate detection**

- Uses word shingles.
- Generates MinHash signatures.
- Uses Locality-Sensitive Hashing (LSH) to identify candidate pairs.
- Calculates similarity for candidate pairs.
- Records pairs that meet the configured threshold.

Current configuration:

| Parameter | Value |
|---|---:|
| Similarity threshold | 0.70 |
| MinHash permutations | 128 |
| Shingle size | 2 |

Near-duplicate pairs are flagged for review rather than automatically removed.

The threshold was reviewed against actual Wikipedia document pairs. Examples and decisions are documented in `DECISIONS.md`.

#### `src/evaluation.py` — Evaluation and Contamination

This module creates a held-out evaluation set and checks for overlap with training data.

**Evaluation set**

- Selects 200 documents.
- Uses a fixed random seed.
- Keeps evaluation documents separate from the training output.

**Exact contamination**

Checks whether normalized evaluation text appears in the training corpus.

**Cross-script contamination**

Uses ITRANS transliteration and similarity comparison to identify possible matches between Devanagari and Latin-script text.

The current cross-script candidate threshold is 0.85.

The checks are useful for identifying possible leakage, but they do not establish that all near-copy or cross-script contamination has been eliminated.

#### `src/config_loader.py` — Configuration Management

Loads processing thresholds and settings from:

`config/config.json`

This keeps important processing parameters outside the Python implementation.

#### `src/pipeline.py` — Pipeline Orchestration

This is the main entry point for the project.

It coordinates the processing stages:

1. Load configuration.
2. Read input documents.
3. Assign document IDs.
4. Normalize text.
5. Identify language.
6. Apply quality checks.
7. Apply language eligibility rules.
8. Redact PII.
9. Perform exact deduplication.
10. Identify near-duplicate pairs.
11. Create the evaluation set.
12. Run contamination checks.
13. Write output files.
14. Print processing statistics.

---

## 5. Configuration

Processing settings are stored in `config/config.json`.

Current configuration:

| Setting | Value |
|---|---|
| Allowed languages | `hi`, `hi-Latn` |
| Devanagari ratio threshold | 0.50 |
| Latin ratio threshold | 0.50 |
| Minimum text length | 10 |
| Minimum letter ratio | 0.50 |
| Maximum repeated characters | 10 |
| Near-duplicate threshold | 0.70 |
| MinHash permutations | 128 |
| Shingle size | 2 |
| Evaluation size | 200 |
| Random seed | 42 |
| PII redaction | Enabled |

These settings can be changed without modifying the main pipeline orchestration code.

---

## 6. Installation and Execution

### Prerequisites

- Python 3.12
- Bash
- Git
- Internet connection for downloading source data
- Required Python packages

### Step 1: Clone the repository

```bash
git clone https://github.com/khushi29munu/lam-hindi-corpus.git
cd lam-hindi-corpus
```

### Step 2: Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Download the source data

Downloading is kept separate from pipeline execution.

```bash
chmod +x download.sh
./download.sh
```

The download script retrieves the PHINC CSV and Hindi Wikipedia dump and verifies the configured Wikipedia SHA-256 checksum.

### Step 5: Prepare the processed input files

The current pipeline consumes the JSONL files in `data/processed/`.

The source data used in the completed run was prepared as:

```text
data/processed/
├── hinglish.jsonl
└── hindi_wikipedia.jsonl
```

PHINC records were converted from CSV, and Hindi Wikipedia articles were extracted from the compressed XML dump.

### Step 6: Run the pipeline

The command-line interface is:

```bash
./run.sh <input_dir> <out_dir>
```

For the completed project:

```bash
./run.sh data/processed output
```

The pipeline runs locally using the existing Python environment and does not download data during execution.

**Important implementation note:** The current `run.sh` passes its input directory to the JSON/JSONL/TXT reader. It therefore expects prepared input files, not the original CSV or compressed XML files. Source preparation is a separate step and is not yet integrated into `run.sh`.

---

## 7. Output Files

The pipeline generates the following files inside the selected output directory.

### `clean.jsonl`

Contains the training documents retained after processing and evaluation-set separation.

Each JSONL line represents one document.

Records retain fields such as:

- Document ID.
- Text.
- Source file.
- Language.
- Processing status and reason.

The clean training output contains 10,013 documents.

### `eval.jsonl`

Contains 200 documents held out from training.

The evaluation set is intended to measure the quality and suitability of curated Hindi and Hinglish text and to provide a separate set for checking data leakage.

### `ledger.jsonl`

Maintains a record of input documents and their processing outcomes.

The current implementation records document information, status and rejection reason.

This makes it possible to inspect why a document passed or failed the implemented checks.

### `near_duplicates.jsonl`

Contains candidate near-duplicate document pairs and their similarity scores.

These pairs are flagged for review rather than automatically deleted.

### `contamination.jsonl`

Contains exact normalized contamination matches detected between training and evaluation data.

### `cross_script_contamination.jsonl`

Contains possible cross-script matches detected using transliteration and similarity comparison.

### `data/sample/clean_sample.jsonl`

Contains a random sample of 1,000 cleaned records for inspection and submission.

### `metadata/manifest.json`

Stores source metadata, including dataset names, URLs, formats, licenses and source-file information.

---

## 8. Completed Pipeline Run — Results

The following statistics are from the completed local pipeline execution.

### Input and processing statistics

| Metric | Count |
|---|---:|
| PHINC records | 13,738 |
| Hindi Wikipedia articles | 12,000 |
| Total input documents | 25,738 |
| Eligible documents | 10,221 |
| Unique documents after exact deduplication | 10,213 |
| Training documents | 10,013 |
| Evaluation documents | 200 |
| Exact duplicates removed | 8 |
| Near-duplicate pairs flagged | 235 |
| Exact contamination matches detected | 0 |
| Cross-script contamination candidates detected | 0 |

### Language distribution

Language statistics at the input stage:

| Language | Documents |
|---|---:|
| `hi` | 11,100 |
| `hi-Latn` | 7,483 |
| `en` | 7,135 |
| `other` | 20 |
| **Total** | **25,738** |

Final training and evaluation distribution:

| Language | Training | Evaluation | Total |
|---|---:|---:|---:|
| `hi` | 2,710 | 54 | 2,764 |
| `hi-Latn` | 7,303 | 146 | 7,449 |
| **Total** | **10,013** | **200** | **10,213** |

The final retained corpus contains more Hinglish than Devanagari Hindi. Therefore, the current output does not satisfy the assignment's requirement that most documents should be Hindi in Devanagari. This is an important limitation of the current source mix and filtering results.

---

## 9. Reproducibility and Engineering Considerations

### Configuration-driven processing

The main processing thresholds are maintained in `config/config.json`.

### Deterministic evaluation sampling

Evaluation sampling uses a fixed random seed of 42.

### Separate downloading and processing

`download.sh` handles downloading. `run.sh` handles local pipeline execution.

This separation allows the processing command to run without downloading data.

### Output generation

JSONL output is written through temporary files before replacing the destination file. This reduces the chance of leaving a partially written final output file if writing fails.

### Current engineering limitations

The current implementation is a local prototype. The following behaviours have not been fully implemented or verified:

- End-to-end ingestion directly from the original raw CSV and compressed XML through `run.sh`.
- Fully streaming processing for all supported input formats; JSONL is read line by line, while JSON arrays are loaded into memory.
- Complete recovery from an interrupted run with verified identical output.
- Comprehensive malformed-record skip accounting.
- Full train/evaluation near-copy contamination checking.
- Complete ledger fields matching the requested `stage` and `dup_of` schema.
- The exact requested output layout of `<out_dir>/clean/` with Parquet or compressed JSONL.
- Complete input-file hashing and per-stage counts in the manifest.

These are known areas for further engineering work.

---

## 10. Near-Duplicate Review

Near-duplicate candidates were inspected using actual records from the generated output.

Three examples:

1. **Badami Chalukya-related articles:** Similar Wikipedia structure and shared content were flagged. Both were kept pending a more complete article-content comparison.

2. **Ma Bu Ching-related text:** A similarity score of 0.7891 was observed. The pair was flagged for manual review rather than automatically removed.

3. **John O'Hara and Clifton Fadiman:** A similarity score of 0.8594 was observed. Both articles describe different people but share a common writer infobox and category markup. Both were kept.

This review demonstrates why near-duplicate detection should not automatically remove every similar pair. Shared templates and boilerplate can increase similarity even when the underlying subjects are different.

Further details are documented in `DECISIONS.md`.

---

## 11. Scaling to Larger Datasets

For a corpus of approximately 2 TB on object storage, the current local design would not scale efficiently.

Likely bottlenecks include:

- XML decompression and parsing.
- Repeated text normalization.
- MinHash candidate generation and similarity comparisons.
- Cross-script contamination checks.
- Memory and disk usage during deduplication.

A larger implementation could use distributed processing with Apache Spark, partition data by source or document hash, store intermediate and final data in Parquet, and maintain indexed fingerprints for deduplication and contamination checks.

---

## 12. Known Limitations and Future Work

The following items are not fully implemented in the current version:

1. Integrate raw CSV and XML ingestion into the main pipeline.
2. Improve the final Devanagari Hindi to Hinglish distribution to meet the requested source balance.
3. Add near-copy contamination checking between training and evaluation data.
4. Improve Wikipedia markup and boilerplate removal.
5. Expand PII detection and validate redaction against more formats.
6. Improve streaming and malformed-record accounting across all input formats.
7. Verify interruption recovery and safe reruns.
8. Align the final output directory and ledger schema exactly with the assignment specification.
9. Complete input hashing and per-stage manifest statistics.

---

## 13. Assignment Deliverables

The repository contains the main deliverables:

- `download.sh` — separate source-data download script.
- `run.sh` — command-line pipeline execution script.
- `src/` — Python implementation.
- `config/config.json` — processing configuration.
- `DECISIONS.md` — data decisions, threshold choices and limitations.
- `metadata/manifest.json` — source metadata.
- `data/sample/clean_sample.jsonl` — 1,000-row random sample.
- `output/eval.jsonl` — held-out evaluation set generated by the pipeline.

The complete raw datasets and full processed corpus are not included in the Git repository.

---

## 14. Conclusion

This project demonstrates a local Hindi and Hinglish data curation workflow covering source collection, text normalization, language identification, quality filtering, PII redaction, exact and near-duplicate detection, evaluation-set creation and contamination checks.

The implementation and its results are documented with actual run statistics and known limitations. The next step is to strengthen raw-data ingestion, Devanagari corpus balance, streaming behaviour and contamination validation before using the output as a production training corpus.
