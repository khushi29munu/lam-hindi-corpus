
import json
from pathlib import Path


def read_txt(file_path):
    """Read a text file line by line."""
    with open(file_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            text = line.strip()

            if text:
                yield {
                    "text": text,
                    "source_file": str(file_path),
                    "line_number": line_number
                }


def read_jsonl(file_path):
    """Read a JSONL file one record at a time."""
    with open(file_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            try:
                record = json.loads(line)

                if isinstance(record, dict):
                    text = record.get("text", "")

                    if isinstance(text, str) and text.strip():
                        yield {
                            "text": text,
                            "source_file": str(file_path),
                            "line_number": line_number
                        }

            except json.JSONDecodeError:
                continue


def read_json(file_path):
    """Read a JSON file containing a list of records."""
    with open(file_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    if isinstance(records, list):
        for index, record in enumerate(records, start=1):
            if isinstance(record, dict):
                text = record.get("text", "")

                if isinstance(text, str) and text.strip():
                    yield {
                        "text": text,
                        "source_file": str(file_path),
                        "line_number": index
                    }


def read_file(file_path):
    """Choose the correct reader based on file extension."""
    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if extension == ".txt":
        yield from read_txt(file_path)

    elif extension == ".jsonl":
        yield from read_jsonl(file_path)

    elif extension == ".json":
        yield from read_json(file_path)

    else:
        print(f"Unsupported file format: {file_path}")


def read_all_files(directory):
    """Read all supported files from a directory."""
    directory = Path(directory)

    for file_path in sorted(directory.rglob("*")):
        if file_path.is_file():
            yield from read_file(file_path)


def read_csv(file_path, text_column="text"):
    """Read a CSV file one row at a time."""
    import csv

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for line_number, record in enumerate(reader, start=2):
            text = record.get(text_column, "")

            if isinstance(text, str) and text.strip():
                yield {
                    "text": text,
                    "source_file": str(file_path),
                    "line_number": line_number
                }
