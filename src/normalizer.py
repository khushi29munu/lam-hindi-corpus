import re
import unicodedata


def normalize_text(text):
    if not isinstance(text, str):
        return ""

    text = unicodedata.normalize("NFC", text)
    text = text.replace("\ufeff", "")

    cleaned = []
    for char in text:
        category = unicodedata.category(char)

        if category == "Cc" and char not in "\n\t":
            continue

        if category == "Cf" and char not in ("\u200c", "\u200d"):
            continue

        cleaned.append(char)

    text = "".join(cleaned)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n+", "\n", text)

    return text.strip()


def comparison_key(text):
    text = normalize_text(text)

    text = "".join(
        char for char in text
        if not unicodedata.category(char).startswith(("P", "S"))
    )

    text = re.sub(r"\s+", " ", text)
    return text.strip().casefold()
