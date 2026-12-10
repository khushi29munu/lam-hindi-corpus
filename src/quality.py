import re


def check_quality(
    text,
    min_length=10,
    min_letter_ratio=0.5,
    max_repeated_characters=10
):
    """Check whether a document contains usable text."""

    if not isinstance(text, str) or not text.strip():
        return False, "empty_text"

    cleaned = text.strip()

    if len(cleaned) < min_length:
        return False, "too_short"

    letters = sum(1 for char in cleaned if char.isalpha())
    total = len(cleaned)

    if letters / total < min_letter_ratio:
        return False, "mostly_symbols"

    if re.search(
        rf"(.)\1{{{max_repeated_characters - 1},}}",
        cleaned
    ):
        return False, "repeated_characters"

    return True, "accepted"
