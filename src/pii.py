import re


PATTERNS = {
    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "PHONE": re.compile(
        r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"
    ),

    "AADHAAR": re.compile(
        r"(?<!\d)\d{4}[\s-]\d{4}[\s-]\d{4}(?!\d)"
    ),

    "PAN": re.compile(
        r"\b[A-Z]{5}\d{4}[A-Z]\b",
        re.IGNORECASE
    ),
}


def redact_pii(text):
    """Replace common Indian PII patterns with redaction labels."""

    if not isinstance(text, str):
        return ""

    redacted_text = text

    for pii_type, pattern in PATTERNS.items():
        redacted_text = pattern.sub(
            f"[{pii_type}_REDACTED]",
            redacted_text
        )

    return redacted_text
