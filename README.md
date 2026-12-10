# Indic Training Corpus Pipeline

A Python pipeline for collecting, cleaning and validating Hindi and Hinglish text data.

## Data Sources

1. PHINC — Hinglish-English corpus (CSV).
2. Hindi Wikipedia — Wikimedia compressed XML export.

## Features

- Unicode NFC normalization.
- Language classification: hi, hi-Latn, en, other.
- Text quality filtering.
- Indian PII redaction (phone, email, Aadhaar and PAN patterns).
- Exact and near-duplicate detection.
- Reproducible evaluation dataset.
- Exact and cross-script contamination checks.
- Per-document processing ledger.

## Setup

Create and activate a virtual environment:

    python3 -m venv venv
    source venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

## Configuration

Pipeline settings are maintained in config/config.json.

Evaluation size: 200
Random seed: 42

## Project Structure

- src/ — Pipeline modules.
- config/ — Processing configuration.
- data/raw/ — Original downloaded datasets.
- data/processed/ — Converted source datasets.
- output/ — Pipeline outputs.

## Expected Outputs

- clean.jsonl
- eval.jsonl
- ledger.jsonl
- near_duplicates.jsonl
- contamination.jsonl
- cross_script_contamination.jsonl

## Reproducibility

Evaluation sampling uses a fixed random seed. Processing thresholds are stored in configuration. Original source files are preserved.

## Current Status

The pipeline has completed successfully on the collected dataset.

- Input records: 25,738
- Eligible records: 10,221
- Unique records: 10,213
- Clean training records: 10,013
- Held-out evaluation records: 200
- Exact duplicates removed: 8
- Near-duplicate pairs flagged for review: 235
- Exact and cross-script contamination matches detected: 0

A reproducible 1,000-record clean sample is included in data/sample/clean_sample.jsonl.

## Limitations

- Language classification is rule-based and may require manual validation.
- PII detection uses patterns and cannot guarantee complete detection.
- Near-duplicate and cross-script checks may require optimization for large-scale datasets.

## Data Sources and Licensing

### PHINC
- Publisher: Lingo Research Group, IIT Gandhinagar
- Dataset: https://huggingface.co/datasets/LingoIITGN/PHINC
- Licence: CC BY 4.0
- Contains Hinglish-English sentence pairs.
- Attribution and citation should be retained when redistributing the dataset.

### Hindi Wikipedia
- Publisher: Wikimedia Foundation
- Source: https://dumps.wikimedia.org/other/mediawiki_content_current/hiwiki/
- Licence: CC BY-SA and GFDL
- Wikipedia content should retain appropriate attribution to its contributors.
