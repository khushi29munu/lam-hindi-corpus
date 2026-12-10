# Engineering Decisions

## 1. Data Sources

Two public sources are used:

- PHINC: Provides Hinglish text in CSV format.
- Hindi Wikipedia: Provides Hindi article text through Wikimedia's compressed XML export.

Raw source files are preserved separately from processed data to support reproducibility.

## 2. Data Processing

The pipeline uses modular Python components for reading, normalization, language classification, quality filtering, PII redaction and deduplication.

Unicode NFC normalization is used to maintain consistent text representation.

Wikipedia XML is processed incrementally using bz2 and lxml rather than extracting the entire compressed file into memory.

## 3. Language Classification

The classifier uses script ratios and language-specific word patterns.

The supported labels are:
- hi: Hindi in Devanagari.
- hi-Latn: Hindi written in Latin script.
- en: English.
- other: Other or unsupported content.

Rule-based classification is simple and reproducible, but ambiguous Hinglish and mixed-language documents may be misclassified. Manual evaluation is needed to estimate accuracy.

## 4. Quality Filtering

Documents are checked for:
- Empty or very short text.
- Low alphabetic character ratio.
- Excessive repeated characters.

These checks remove obvious noise while keeping the filtering logic configurable.

## 5. PII Redaction

Pattern-based detection is used for email addresses, Indian phone numbers, Aadhaar-like numbers and PAN-like identifiers.

This approach is lightweight but may miss unusual formats or produce false positives. It is not a guarantee of complete anonymization.

## 6. Deduplication

Exact duplicates are identified using normalized text and SHA-256 hashes.

Near-duplicate candidates are identified using word shingles and MinHash LSH. The configured similarity threshold is 0.70.

Near-duplicate detection is approximate. Candidate pairs should be reviewed before deciding whether to remove them, especially for short Hindi documents.

## 7. Evaluation and Contamination

A reproducible held-out evaluation set is generated using a fixed random seed.

Exact normalized-text overlap and cross-script similarity checks are implemented.

Cross-script matches are flagged for review because transliteration similarity does not always mean two documents have identical content.

## 8. Reproducibility and Reliability

- Processing thresholds are stored in config/config.json.
- Evaluation sampling uses a fixed seed.
- Raw input files are kept unchanged.
- Processing decisions are recorded in a ledger.
- Output files are generated separately from raw inputs.

## 9. Scaling to 2 TB

The current implementation is designed as a local prototype and is not yet suitable for processing 2 TB on a single machine.

Likely bottlenecks include:
- XML decompression and parsing.
- Repeated text normalization.
- MinHash candidate generation and similarity comparisons.
- Cross-script contamination checks.
- Memory and disk usage during deduplication.

For larger datasets, I would use distributed processing with Spark, partition data by source or document hash, use persistent storage such as Parquet, and maintain indexed fingerprints for deduplication and contamination checks.

## 10. Remaining Work

- Complete Hindi Wikipedia data extraction.
- Run the combined corpus through the complete pipeline.
- Verify final language distribution and document counts.
- Generate and inspect the 200-record evaluation set.
- Review PII redaction and duplicate detection results.
- Record final contamination counts and rejected matches.
- Add source-specific license and attribution details.
- Run final reproducibility and restart checks.
