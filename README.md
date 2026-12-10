# Building a Clean Indic Training Corpus
## Flam – Data Curation Engineer Assignment

A Python-based data curation pipeline for collecting, cleaning, normalizing, classifying, deduplicating and preparing Hindi and Hinglish text for LLM training and evaluation.

The objective is to build a reproducible Hindi and Hinglish corpus from public sources, maintain document-level processing information, create a held-out evaluation set and identify possible contamination between training and evaluation data.

---

## 1. Project Overview

This project collects text from two public sources:

1. **PHINC** – a Hinglish dataset containing Hindi written in the Latin script.
2. **Hindi Wikipedia** – Hindi text primarily written in Devanagari.

The original datasets are converted into a common JSONL representation before entering the curation pipeline.

The pipeline performs the following operations:

- Raw dataset preparation and conversion.
- Input reading and document identification.
- Unicode normalization and whitespace cleanup.
- Language identification.
- Low-quality text filtering.
- PII detection and redaction.
- Exact deduplication.
- Near-duplicate detection.
- Training and evaluation set creation.
- Exact and cross-script contamination checks.
- Output generation and processing statistics.

The implementation is designed to make data processing reproducible, configurable and auditable.

---

## 2. End-to-End Pipeline Architecture

The following diagram represents the complete workflow, starting from raw dataset collection and ending with the generated training and evaluation files.

### Pipeline flow diagram

```mermaid
flowchart TD
    A["Public Data Sources"] --> B["PHINC CSV"]
    A --> C["Hindi Wikipedia XML/BZ2"]

    B --> D["Raw Dataset Directory"]
    C --> D

    D --> E["prepare_data.py"]

    E --> F["PHINC CSV Preparation"]
    E --> G["Wikipedia XML Extraction"]

    F --> H["hinglish.jsonl"]
    G --> I["hindi_wikipedia.jsonl"]

    H --> J["Processed Data Directory"]
    I --> J

    J --> K["reader.py"]

    K --> L["Unicode Normalization"]
    L --> M["Language Identification"]
    M --> N["Quality Filtering"]
    N --> O["Language Eligibility"]
    O --> P["PII Detection and Redaction"]

    P --> Q["Exact Deduplication"]
    Q --> R["Near-Duplicate Detection"]

    R --> S["Unique Documents"]
    S --> T["Train / Evaluation Split"]

    T --> U["Exact Contamination Check"]
    T --> V["Cross-Script Contamination Check"]

    U --> W["Output Generation"]
    V --> W

    W --> X["clean.jsonl"]
    W --> Y["eval.jsonl"]
    W --> Z["ledger.jsonl"]
    W --> AA["near_duplicates.jsonl"]
    W --> AB["Contamination Reports"]
```

### Pipeline execution stages

| Stage | What happens | Implementation |
|---|---|---|
| 1. Data collection | Downloads the public source datasets | `download.sh` |
| 2. Raw data preparation | Converts PHINC CSV and extracts Wikipedia articles | `prepare_data.py`, `wikipedia_reader.py` |
| 3. Input reading | Reads prepared JSONL documents | `reader.py` |
| 4. Normalization | Applies Unicode normalization and whitespace cleanup | `normalizer.py` |
| 5. Language identification | Classifies Hindi, Hinglish, English and other text | `language.py` |
| 6. Quality filtering | Checks empty, short, repetitive and low-quality documents | `quality.py` |
| 7. Language eligibility | Retains documents belonging to configured languages | `pipeline.py`, `config.json` |
| 8. PII redaction | Detects and replaces common Indian PII patterns | `pii.py` |
| 9. Exact deduplication | Identifies duplicate documents using normalized text | `dedup.py` |
| 10. Near-duplicate detection | Identifies similar documents using MinHash and LSH | `dedup.py` |
| 11. Evaluation split | Creates a separate evaluation set | `evaluation.py` |
| 12. Contamination checks | Checks exact and possible cross-script overlap | `evaluation.py` |
| 13. Output generation | Writes corpus, ledger and validation reports | `pipeline.py` |

---

## 3. Dataset Sources

Two public datasets are used to construct the Hindi and Hinglish corpus.

### Source 1: PHINC

- **Dataset:** PHINC
- **Publisher:** LingoIITGN
- **Source URL:** https://huggingface.co/datasets/LingoIITGN/PHINC
- **Raw format:** CSV
- **Language:** Hinglish
- **License:** CC BY 4.0
- **Attribution:** Lingo Research Group, IIT Gandhinagar; PHINC dataset, Srivastava and Singh, W-NUT 2020.
- **Records prepared:** 13,738

PHINC provides Hindi-English code-mixed text written using the Latin script.

The dataset is used as the Hinglish source for the corpus.

The preparation script reads the `Sentence` column, skips empty sentences and converts valid records into JSONL format.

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
- **Raw dump size:** Approximately 344 MiB

Wikipedia provides Hindi content primarily written in Devanagari.

The extraction process reads the compressed XML incrementally and selects eligible article records.

### Dataset summary

| Dataset | Documents | Language | Original format |
|---|---:|---|---|
| PHINC | 13,738 | Hinglish | CSV |
| Hindi Wikipedia | 12,000 | Hindi | XML/BZ2 |
| **Total** | **25,738** | Hindi and Hinglish | Mixed |

The original downloaded files are stored separately from the processed JSONL files to maintain a distinction between source data and pipeline-ready data.

---

## 4. Repository Structure

The repository is organized into separate directories for configuration, raw data, processed data, source code, metadata and generated outputs.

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
│   ├── prepare_data.py
│   ├── wikipedia_reader.py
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

### Directory responsibilities

| Directory | Purpose |
|---|---|
| `config/` | Stores pipeline thresholds and processing settings. |
| `data/raw/` | Stores the original downloaded datasets. |
| `data/processed/` | Stores the prepared JSONL input files. |
| `data/sample/` | Stores a sample of cleaned records. |
| `metadata/` | Stores source and license information. |
| `src/` | Contains the Python implementation. |
| `output/` | Contains the generated corpus, ledger and reports. |

Raw datasets, processed datasets and full generated outputs are excluded from Git to avoid committing large data files.

---

## 5. Python Module Documentation

This section explains the responsibility of each Python file and how the modules work together.

### 5.1 `prepare_data.py` – Raw Dataset Preparation

This module prepares the original datasets before they enter the main curation pipeline.

It coordinates the preparation of both source datasets.

**PHINC preparation**

- Opens the PHINC CSV file.
- Supports UTF-8 CSV files with a BOM.
- Reads the `Sentence` column using `csv.DictReader`.
- Removes leading and trailing whitespace.
- Skips empty sentences.
- Converts each valid sentence into a JSONL record.
- Preserves the original source file and CSV line number.

A prepared record has the following structure:

```json
{
  "text": "भारत एक सुंदर देश है।",
  "source_file": "data/raw/hinglish/PHINC.csv",
  "line_number": 2
}
```

The JSONL output is written using UTF-8 encoding and `ensure_ascii=False`, so Hindi characters remain readable.

**Wikipedia preparation**

The module calls `read_wikipedia_dump()` from `wikipedia_reader.py`.

The current extraction limit is 12,000 articles.

**Input:**

```text
data/raw/hinglish/PHINC.csv
data/raw/wikipedia/hiwiki-2026-12-01.xml.bz2
```

**Output:**

```text
data/processed/
├── hinglish.jsonl
└── hindi_wikipedia.jsonl
```

The module checks whether both expected raw files exist and raises a `FileNotFoundError` if either is missing.

### 5.2 `wikipedia_reader.py` – Wikipedia XML Extraction

This module extracts Hindi articles from the compressed Wikipedia dump.

The main responsibilities are:

- Opens the compressed dump using Python's `bz2` module.
- Uses `lxml.etree.iterparse` to process XML page elements incrementally.
- Selects articles belonging to the main namespace (`ns=0`).
- Excludes redirect pages.
- Skips articles without usable text.
- Writes extracted article records into JSONL format.
- Supports an optional article extraction limit.
- Prints extraction progress after every 1,000 articles.

Using incremental XML parsing avoids loading the entire compressed Wikipedia dump into memory at once.

The module exposes:

```python
read_wikipedia_dump(file_path, output_path, limit=None)
```

The `limit` argument controls the maximum number of articles extracted.

The current execution uses a limit of 12,000 articles.

### 5.3 `reader.py` – Input Reader

This module reads documents from the prepared input directory.

Supported formats:

- `.txt`
- `.jsonl`
- `.json`

The main function is:

```python
read_all_files(input_dir)
```

It traverses supported input files and yields document records containing:

- `text`
- `source_file`
- `line_number`

The module also includes a CSV-reading helper.

The raw PHINC dataset is prepared separately by `prepare_data.py` because its sentence column is named `Sentence`, whereas the general CSV helper uses a configurable text column.

The reader provides a common representation so that downstream pipeline modules do not need to handle individual source formats.

### 5.4 `normalizer.py` – Unicode Normalization

Text normalization is important for Indic languages because visually identical text can have different Unicode representations.

The module performs the following operations:

- Applies Unicode NFC normalization.
- Removes the Byte Order Mark (BOM).
- Removes unwanted control and formatting characters.
- Preserves important Devanagari ZWNJ and ZWJ characters.
- Normalizes spaces, tabs and newlines.
- Creates a normalized comparison key for deduplication.

The `comparison_key()` function removes punctuation and symbols and applies case folding.

This helps identify documents that differ only because of superficial formatting or punctuation.

Normalization is applied before duplicate comparison so that the deduplication process is not unnecessarily affected by Unicode representation differences.

### 5.5 `language.py` – Language Identification

This module identifies the language or script characteristics of each document.

The pipeline does not simply trust the source dataset name. It classifies the text based on its character and script distribution.

Supported labels:

| Label | Meaning |
|---|---|
| `hi` | Hindi in Devanagari, including some mixed English words |
| `hi-Latn` | Hindi written in Latin script, including Hinglish |
| `en` | English |
| `other` | Other or unclassified text |

The implementation uses script-character ratios and configurable thresholds.

For example:

- Devanagari characters contribute to the Hindi classification.
- Latin-script Hindi is classified as `hi-Latn`.
- Predominantly English text is classified as `en`.

The thresholds are loaded from `config/config.json`.

Only configured eligible languages are retained for the final training corpus.

### 5.6 `quality.py` – Quality Filtering

This module checks whether a document is suitable for inclusion in the corpus.

The current quality checks include:

**Empty document detection**

Rejects documents that contain no usable text.

**Minimum text length**

Checks whether a document satisfies the configured minimum length.

**Alphabetic-character ratio**

Checks the proportion of alphabetic characters in the text.

This helps identify documents containing excessive symbols, numbers or non-linguistic content.

**Repeated-character detection**

Identifies excessive character repetition, which may indicate malformed or low-quality text.

These checks are designed to remove clearly unsuitable records without relying on a fixed list of document contents.

Short legitimate text and unusual writing formats remain possible areas for manual review.

### 5.7 `pii.py` – Personally Identifiable Information Redaction

This module applies pattern-based detection to common personally identifiable information.

The current implementation supports the following patterns:

| PII type | Replacement |
|---|---|
| Indian phone number | `<PHONE>` |
| Email address | `<EMAIL>` |
| Aadhaar number | `<AADHAAR>` |
| PAN number | `<PAN>` |

Detected values are replaced with placeholders to reduce exposure of personal information in the training corpus.

The implementation uses regular-expression patterns.

It is important to note that pattern-based detection cannot guarantee removal of every possible PII representation, especially unusual formatting or obfuscated values.

### 5.8 `dedup.py` – Exact and Near-Duplicate Detection

This module handles two different types of duplicate detection.

**A. Exact deduplication**

Exact deduplication identifies documents that are identical after normalization.

The process:

1. Receives normalized document text.
2. Generates a comparison key.
3. Creates a SHA-256 fingerprint.
4. Checks whether the fingerprint already exists.
5. Retains one copy of the document.
6. Records duplicate documents as rejected in the processing ledger.

This prevents repeated versions of the same normalized text from unnecessarily increasing the corpus size.

**B. Near-duplicate detection**

Near-duplicate detection identifies documents that are similar but not necessarily identical.

The implementation uses:

- Word shingles.
- MinHash signatures.
- Locality-Sensitive Hashing (LSH).
- Similarity comparison.

Word shingles represent a document using groups of consecutive words.

MinHash creates compact signatures that approximate similarity between document shingle sets.

LSH helps identify candidate pairs without comparing every document against every other document.

Candidate pairs are then evaluated against the configured similarity threshold.

Current settings:

| Parameter | Value |
|---|---:|
| Similarity threshold | 0.70 |
| MinHash permutations | 128 |
| Shingle size | 2 |

Near-duplicate pairs are recorded in `near_duplicates.jsonl`.

They are not automatically deleted because similar documents may discuss different subjects while sharing common templates, phrases or formatting.

### 5.9 `evaluation.py` – Evaluation Set and Contamination Checks

This module creates a held-out evaluation set and checks for possible data leakage between training and evaluation data.

**Evaluation set creation**

- Selects 200 documents.
- Uses a fixed random seed of 42.
- Separates evaluation documents from the training output.

The fixed seed makes evaluation sampling reproducible for the same input and processing conditions.

**Exact contamination detection**

Checks whether normalized evaluation text also appears in the training corpus.

This helps identify direct document overlap.

**Cross-script contamination detection**

Hindi can appear in both Devanagari and Latin script.

For example, the same Hindi sentence may be represented in two different scripts.

To identify possible overlap:

- Uses ITRANS transliteration.
- Compares possible cross-script representations.
- Applies similarity comparison.
- Records possible matches separately.

The cross-script similarity threshold is 0.85.

These checks identify possible contamination candidates. They cannot guarantee detection of every paraphrase, transliteration variation or semantically equivalent sentence.

### 5.10 `config_loader.py` – Configuration Management

This module loads the processing configuration from:

```text
config/config.json
```

It separates processing parameters from the main Python implementation.

This allows thresholds and settings to be changed without modifying the main pipeline orchestration code.

### 5.11 `pipeline.py` – Pipeline Orchestration

This is the main entry point for the curation workflow.

It coordinates the individual processing modules and generates the final outputs.

The execution flow is:

1. Load the configuration.
2. Read documents from the input directory.
3. Assign document identifiers.
4. Normalize the text.
5. Identify the language.
6. Apply quality checks.
7. Apply language eligibility rules.
8. Perform PII redaction.
9. Perform exact deduplication.
10. Identify near-duplicate candidates.
11. Create the evaluation set.
12. Run exact contamination checks.
13. Run cross-script contamination checks.
14. Generate output files.
15. Print processing and validation statistics.

The command-line interface accepts the input directory, output directory and configuration file.

Example:

```bash
python -m src.pipeline \
    --input data/processed \
    --output output \
    --config config/config.json
```

---

## 6. Configuration

All major processing parameters are maintained in `config/config.json`.

The current configuration includes:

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

These values control the behaviour of the processing modules.

Keeping the configuration separate makes it easier to experiment with thresholds and reproduce processing runs.

---

## 7. Installation and Execution

### Prerequisites

- Python 3.12
- Bash
- Git
- Internet connection for downloading the datasets
- Required Python packages from `requirements.txt`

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

### Step 4: Download the source datasets

```bash
chmod +x download.sh
./download.sh
```

The download script retrieves the PHINC CSV and Hindi Wikipedia dump.

It also verifies the configured Wikipedia SHA-256 checksum.

Downloading is kept separate from local pipeline execution.

### Step 5: Verify the raw data structure

After downloading, the expected directory structure is:

```text
data/raw/
├── hinglish/
│   └── PHINC.csv
└── wikipedia/
    └── hiwiki-2026-12-01.xml.bz2
```

### Step 6: Run the complete pipeline

```bash
chmod +x run.sh
./run.sh data/raw output
```

The updated `run.sh` executes the complete workflow in two main stages.

**Stage 1: Raw data preparation**

It calls:

```bash
python -m src.prepare_data data/raw data/processed
```

This:
- Converts PHINC CSV records into `hinglish.jsonl`.
- Extracts 12,000 Hindi Wikipedia articles into `hindi_wikipedia.jsonl`.

**Stage 2: Main curation pipeline**

It calls:

```bash
python -m src.pipeline \
    --input data/processed \
    --output output \
    --config config/config.json
```

This executes normalization, language identification, quality filtering, PII redaction, deduplication, evaluation splitting and contamination checks.

The `run.sh` script automatically uses `venv/bin/python` when available; otherwise, it falls back to `python3`.

No separate manual preparation command is required.

---

## 8. Generated Output Files

The pipeline generates the following files inside the selected output directory.

### 8.1 `clean.jsonl`

Contains training documents retained after processing, filtering, deduplication and evaluation-set separation.

Each line represents one JSON document.

The prepared source records contain fields such as:

- `text`
- `source_file`
- `line_number`

The pipeline also maintains document-level processing information in its output and ledger.

The final training output contains 10,013 documents.

### 8.2 `eval.jsonl`

Contains 200 documents held out from the training corpus.

This file is intended for evaluation and helps maintain separation between training and evaluation data.

### 8.3 `ledger.jsonl`

Maintains document-level processing information and outcomes.

It helps inspect which documents passed or failed the implemented processing checks.

The ledger is useful for reviewing document status and rejection information.

### 8.4 `near_duplicates.jsonl`

Contains near-duplicate candidate pairs and their similarity scores.

These candidates are retained for review instead of being automatically removed.

### 8.5 `contamination.jsonl`

Contains exact normalized contamination matches detected between training and evaluation data.

An empty file means that the implemented exact-match check did not identify any matches in that run.

### 8.6 `cross_script_contamination.jsonl`

Contains possible cross-script contamination candidates detected using transliteration and similarity comparison.

An empty file means that the implemented check did not identify any candidates in that run.

### 8.7 `data/sample/clean_sample.jsonl`

Contains a sample of 1,000 cleaned records for inspection.

### 8.8 `metadata/manifest.json`

Stores source metadata such as dataset names, source URLs, formats, licenses and source-file information.

---

## 9. Completed Pipeline Run – Validation Results

The following results are from the completed end-to-end execution.

### 9.1 Input and processing statistics

| Metric | Result |
|---|---:|
| PHINC records prepared | 13,738 |
| Hindi Wikipedia articles extracted | 12,000 |
| Total input documents | 25,738 |
| Eligible documents | 10,221 |
| Unique documents after exact deduplication | 10,213 |
| Training documents | 10,013 |
| Evaluation documents | 200 |
| Exact duplicates removed | 8 |
| Near-duplicate pairs flagged | 236 |
| Exact contamination matches detected | 0 |
| Cross-script contamination candidates detected | 0 |

### 9.2 Input language statistics

Language statistics before the final eligibility and quality filtering:

| Language | Documents |
|---|---:|
| `hi` | 11,100 |
| `hi-Latn` | 7,483 |
| `en` | 7,135 |
| `other` | 20 |
| **Total** | **25,738** |

### 9.3 Final retained corpus distribution

| Language | Training | Evaluation | Total |
|---|---:|---:|---:|
| `hi` | 2,710 | 54 | 2,764 |
| `hi-Latn` | 7,303 | 146 | 7,449 |
| **Total** | **10,013** | **200** | **10,213** |

The final retained corpus contains approximately:

- 27.1% Devanagari Hindi.
- 72.9% Hinglish.

Therefore, the current output does not satisfy the desired majority-Devanagari distribution. This is an important limitation of the current source mix and filtering results.

### 9.4 Near-duplicate review

Near-duplicate candidates were inspected using actual records from the generated output.

Three examples were reviewed:

**1. Badami Chalukya-related articles**

Similar Wikipedia structure and shared content caused similarity flags. Both documents were retained pending a more complete content comparison.

**2. Ma Bu Ching-related text**

A similarity score of 0.7891 was observed. The pair was flagged for manual review rather than automatically removed.

**3. John O'Hara and Clifton Fadiman**

A similarity score of 0.8594 was observed. The articles describe different people but share common infobox and category markup. Both were retained.

This review demonstrates why near-duplicate detection should not automatically remove every similar pair. Shared templates and boilerplate can increase similarity even when the underlying subjects are different.

---

## 10. Reproducibility and Engineering Considerations

### Configuration-driven processing

Processing thresholds and settings are maintained in `config/config.json`.

This allows changes to filtering and deduplication behaviour without modifying the core pipeline implementation.

### Deterministic evaluation sampling

Evaluation sampling uses a fixed random seed of 42.

This makes the selection reproducible for the same input and processing conditions.

### Separate downloading and execution

The project separates downloading from local processing:

- `download.sh` retrieves source datasets.
- `run.sh` prepares raw datasets and executes the curation pipeline.

This separation allows the pipeline to run without downloading datasets every time.

### Incremental Wikipedia extraction

The Wikipedia reader uses compressed XML processing and incremental parsing rather than loading the entire XML dump as one document.

### Output generation

The pipeline writes JSONL outputs and maintains processing information for document-level inspection.

The generated files are stored separately from the original source data.

### Git repository management

The following large or generated directories are excluded from Git:

- `venv/`
- `data/raw/`
- `data/processed/`
- `output/`

This keeps the repository focused on source code, configuration and documentation.

---

## 11. Scaling to Larger Datasets

The current implementation is designed as a local Python prototype.

For a corpus of approximately 2 TB stored in object storage, the current architecture would require distributed processing.

Potential bottlenecks include:

- XML decompression and parsing.
- Repeated Unicode normalization.
- MinHash candidate generation.
- Similarity comparisons.
- Cross-script contamination checks.
- Memory and disk usage during deduplication.

A larger implementation could use:

- Apache Spark for distributed processing.
- Parquet for efficient intermediate and final storage.
- Partitioning by source or document hash.
- Indexed fingerprints for deduplication.
- Distributed candidate generation and contamination checks.

These changes would make it possible to process much larger corpora without relying on a single local machine.

---

## 12. Known Limitations and Future Work

The current implementation is functional as a local data curation prototype, but several areas require further improvement.

1. **Corpus balance:** The final corpus contains more Hinglish than Devanagari Hindi. The desired majority-Devanagari distribution has not been achieved.

2. **Wikipedia markup:** Additional cleaning of templates, markup and boilerplate could improve the quality of extracted article text.

3. **PII detection:** The current pattern-based implementation may not identify unusual or obfuscated PII formats.

4. **Near-duplicate review:** Similarity candidates require manual review because shared templates and common phrases can create false positives.

5. **Cross-script contamination:** Transliteration and similarity checks cannot guarantee detection of every possible paraphrase or transliteration variation.

6. **Streaming:** Processing is not fully streaming across every supported input format.

7. **Malformed records:** More comprehensive malformed-record accounting and reporting can be added.

8. **Interrupted-run recovery:** Safe recovery and verified identical outputs after interrupted execution require further validation.

9. **Output schema:** The output directory layout and ledger schema may require further alignment with the complete assignment specification.

10. **Manifest validation:** Input hashing and detailed per-stage manifest statistics can be expanded.

These limitations are documented rather than treated as completed functionality.

---

## 13. Assignment Deliverables

The repository contains the following implementation and documentation:

| Deliverable | Purpose |
|---|---|
| `download.sh` | Downloads the source datasets. |
| `run.sh` | Executes raw-data preparation and the main pipeline. |
| `src/` | Contains the Python processing modules. |
| `config/config.json` | Stores processing configuration. |
| `DECISIONS.md` | Documents design decisions, threshold choices and validation observations. |
| `metadata/manifest.json` | Stores source and license metadata. |
| `data/sample/clean_sample.jsonl` | Provides a sample of 1,000 cleaned records. |
| `output/eval.jsonl` | Contains the held-out evaluation set generated by the pipeline. |
| `README.md` | Documents architecture, modules, execution and validation. |

The complete raw datasets and full generated corpus are not included in the Git repository because of their size.

---

## 14. Conclusion

This project implements an end-to-end Hindi and Hinglish data curation workflow, starting from public raw datasets and producing cleaned training and evaluation outputs.

It covers source preparation, Unicode normalization, language identification, quality filtering, PII redaction, exact and near-duplicate detection, evaluation-set creation and contamination checks.

The README, processing configuration and validation observations document how the system works and how the generated corpus can be reproduced.

The current implementation provides a working foundation for Indic-language corpus preparation, with documented areas for improvement in corpus balance, markup removal, streaming, contamination validation and large-scale processing.
