import bz2
import json
from lxml import etree


def read_wikipedia_dump(file_path, output_path, limit=None):
    namespace = "{http://www.mediawiki.org/xml/export-0.11/}"

    count = 0

    with bz2.open(file_path, "rb") as compressed_file:
        context = etree.iterparse(
            compressed_file,
            events=("end",),
            tag=f"{namespace}page"
        )

        with open(output_path, "w", encoding="utf-8") as output:
            for _, page in context:
                title = page.findtext(f"{namespace}title", default="")
                text = page.findtext(
                    f".//{namespace}revision/{namespace}text",
                    default=""
                )

                namespace_id = page.findtext(
                    f"{namespace}ns",
                    default=""
                )

                is_redirect = page.find(f"{namespace}redirect") is not None

                if namespace_id == "0" and not is_redirect and text.strip():
                    record = {
                        "text": text,
                        "title": title,
                        "source_file": str(file_path),
                        "source": "Hindi Wikipedia"
                    }

                    output.write(
                        json.dumps(record, ensure_ascii=False) + "\n"
                    )

                    count += 1

                    if count % 1000 == 0:
                        print(f"Extracted {count} articles")

                    if limit and count >= limit:
                        break

                page.clear()
                while page.getprevious() is not None:
                    del page.getparent()[0]

    print(f"Total articles extracted: {count}")


if __name__ == "__main__":
    read_wikipedia_dump(
        "data/raw/wikipedia/hiwiki-2026-12-01.xml.bz2",
        "data/processed/hindi_wikipedia.jsonl",
        limit=12000
    )
