from collections import Counter

import argparse
import json
from pathlib import Path

from src.reader import read_all_files
from src.normalizer import normalize_text
from src.language import detect_language
from src.quality import check_quality
from src.pii import redact_pii
from src.dedup import exact_deduplicate, near_duplicate_pairs
from src.evaluation import (
    create_eval_set,
    check_contamination,
    check_cross_script_contamination
)
from src.config_loader import load_config


def write_jsonl(path, records):
    """Write JSONL safely using a temporary file."""

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = path.with_suffix(path.suffix + ".tmp")

    with open(temp_path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    temp_path.replace(path)


def run_pipeline(input_dir, output_dir, config_path="config/config.json"):
    """Run the Indic corpus processing pipeline."""

    config = load_config(config_path)

    quality_config = config["quality"]
    language_config = config["language"]
    dedup_config = config["deduplication"]
    eval_config = config["evaluation"]
    pii_config = config["pii"]

    eval_size = eval_config["size"]
    seed = eval_config["seed"]

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    ledger = []
    processed_documents = []
    input_count = 0
    language_counts = Counter()

    for doc_id, document in enumerate(read_all_files(input_dir), start=1):
        input_count += 1

        record = {**document, "document_id": doc_id}
        text = normalize_text(record["text"])
        record["text"] = text

        language = detect_language(
            text,
            devanagari_threshold=language_config["devanagari_ratio"],
            latin_threshold=language_config["latin_ratio"]
        )
        record["language"] = language
        language_counts[language] += 1

        accepted, reason = check_quality(
            text,
            min_length=quality_config["min_length"],
            min_letter_ratio=quality_config["min_letter_ratio"],
            max_repeated_characters=quality_config["max_repeated_characters"]
        )

        if not accepted:
            ledger.append({
                **record,
                "status": "rejected",
                "reason": reason
            })
            continue

        if language not in language_config["allowed"]:
            ledger.append({
                **record,
                "status": "rejected",
                "reason": "language_not_allowed"
            })
            continue

        if pii_config["enabled"]:
            record["text"] = redact_pii(text)

        record["status"] = "accepted"
        record["reason"] = "passed_initial_checks"

        ledger.append(record)
        processed_documents.append(record)

    unique_documents, duplicates = exact_deduplicate(
        processed_documents
    )

    ledger_by_id = {
        record["document_id"]: record
        for record in ledger
    }

    # Ensure every ledger row has the required fields.
    for record in ledger:
        record["stage"] = "initial_checks"
        record["dup_of"] = None

    # Record exact duplicate decisions and their original document IDs.
    for duplicate in duplicates:
        doc_id = duplicate["document_id"]
        if doc_id in ledger_by_id:
            ledger_by_id[doc_id]["status"] = "rejected"
            ledger_by_id[doc_id]["stage"] = "exact_deduplication"
            ledger_by_id[doc_id]["reason"] = duplicate["rejection_reason"]
            ledger_by_id[doc_id]["dup_of"] = duplicate.get("duplicate_of")

    near_pairs = near_duplicate_pairs(
        unique_documents,
        threshold=dedup_config["similarity_threshold"],
        num_perm=dedup_config["num_perm"],
        shingle_size=dedup_config["shingle_size"]
    )

    print("Unique documents before evaluation:", len(unique_documents))
    print("Evaluation size from config:", eval_size)

    training, evaluation = create_eval_set(
        unique_documents,
        eval_size=eval_size,
        seed=seed
    )

    contamination = check_contamination(
        training,
        evaluation
    )

    cross_script_contamination = check_cross_script_contamination(
        training,
        evaluation,
        threshold=0.85
    )

    write_jsonl(output_dir / "clean.jsonl", training)
    write_jsonl(output_dir / "eval.jsonl", evaluation)
    write_jsonl(output_dir / "ledger.jsonl", ledger)
    write_jsonl(output_dir / "near_duplicates.jsonl", near_pairs)
    write_jsonl(output_dir / "contamination.jsonl", contamination)
    write_jsonl(
        output_dir / "cross_script_contamination.jsonl",
        cross_script_contamination
    )

    print("\nPipeline completed!")
    print("-------------------")
    print("\nLanguage statistics")
    print("-------------------")
    for language in ["hi", "hi-Latn", "en", "other"]:
        print(f"{language:8}: {language_counts[language]}")

    print("Input documents:", input_count)
    print("Eligible documents:", len(processed_documents))
    print("Unique documents:", len(unique_documents))
    print("Training documents:", len(training))
    print("Evaluation documents:", len(evaluation))
    print("Exact duplicates:", len(duplicates))
    print("Near-duplicate pairs:", len(near_pairs))
    print("Contamination found:", len(contamination))
    print(
        "Cross-script contamination candidates:",
        len(cross_script_contamination)
    )
    print("Output directory:", output_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Indic training corpus pipeline"
    )

    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", default="config/config.json")

    args = parser.parse_args()

    run_pipeline(
        args.input,
        args.output,
        config_path=args.config
    )
