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

## 10. Results and Remaining Work

### Completed pipeline run

- PHINC: 13,738 Hinglish records converted from CSV.
- Hindi Wikipedia: 12,000 articles extracted from the compressed XML dump.
- Total input records: 25,738.
- Eligible records: 10,221.
- Unique records after exact deduplication: 10,213.
- Training records: 10,013.
- Held-out evaluation records: 200.
- Exact duplicates removed: 8.
- Near-duplicate pairs flagged for review: 235.
- Exact contamination matches detected: 0.
- Cross-script contamination candidates detected: 0.
- Random clean sample: 1,000 records.

### Known limitations and remaining work

- Inspect near-duplicate pairs and document three borderline examples with decisions.
- Review filtering examples to identify possible false positives.
- Document one rejected contamination candidate if available; do not invent one.
- Add final per-language counts for eligible and training records.
- Near-duplicate train/evaluation contamination checking is not yet implemented.
- PII detection is pattern-based and may miss unusual formats.
- Wikipedia extraction retains some wiki markup.
- Verify restart safety and run the pipeline on unfamiliar input.
- Record actual time spent on the assignment.

The current implementation is a working local prototype. Processing 2 TB would require distributed processing, partitioned storage and indexed deduplication rather than loading the corpus into memory.

## 11. Near-Duplicate Review Examples

The configured MinHash LSH similarity threshold is 0.70. Near-duplicate
pairs are flagged for review rather than automatically deleted.

Three observed examples:

1. Badami Chalukya-related Wikipedia articles: flagged for review.
   Keep both pending comparison of their actual article content.

2. Ma Bu Ching-related Wikipedia text: similarity 0.7891.
   Review manually; do not automatically remove based on similarity alone.

3. John O'Hara and Clifton Fadiman Wikipedia articles: similarity 0.8594.
   Keep both. Their shared writer infobox and category markup can inflate
   similarity despite different subjects.

The review shows a limitation: Wikipedia markup is retained by the current
normalizer. Shared templates and boilerplate can therefore create false
near-duplicate candidates. A future improvement would compare extracted
article text after removing markup.

## Final Pipeline Run and PII Validation

Latest pipeline run:
- Input documents: 25,738
- Eligible documents: 10,221
- Unique documents: 10,213
- Training documents: 10,013
- Evaluation documents: 200
- Exact duplicates: 8
- Near-duplicate pairs flagged for review: 236
- Exact contamination candidates: 0
- Cross-script contamination candidates: 0

PII masking was tested for common Indian data formats:
- Email addresses are replaced with `<EMAIL>`.
- Indian mobile numbers are replaced with `<PHONE>`.
- Aadhaar numbers are replaced with `<AADHAAR>`.
- PAN numbers are replaced with `<PAN>`.

A test containing a year, a price, and a population figure confirmed that
ordinary numerical information remains unchanged.

Limitation: PII detection uses regular expressions for common formats and
may not identify every possible representation of personal information.

## Final Language Distribution

The final corpus contains 10,213 documents:

| Language | Documents | Percentage |
|---|---:|---:|
| Hindi (Devanagari) | 2,764 | 27.1% |
| Hinglish (Latin script) | 7,449 | 72.9% |
| Total | 10,213 | 100% |

The corpus meets the minimum document-count requirement and the
minimum requirement of 1,000 Hinglish documents.

However, the corpus does not meet the target of containing mostly
Hindi documents in Devanagari. This is a known limitation of the
current source distribution.

## Known Limitations

1. The pipeline currently consumes preprocessed JSONL files rather
   than directly processing the original raw CSV and compressed
   Wikipedia XML files.

2. Some Wikipedia source markup may remain in the extracted text.

3. Near-duplicate pairs are flagged for manual review rather than
   automatically removed.

4. PII detection uses regular expressions for common formats and
   may not identify every possible representation of personal data.

5. Malformed input records are not currently reported through a
   dedicated skipped-record count.

## Future Improvements

- Increase the proportion of Hindi Devanagari documents.
- Add direct raw CSV and Wikipedia XML ingestion.
- Improve markup and boilerplate removal.
- Add more comprehensive near-duplicate contamination checks.
- Track malformed records and skipped-record reasons.
- Improve PII detection for additional Indian data formats.
