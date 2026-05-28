import re


def normalize(raw: str) -> str:
    """Strip formatting and ensure a consistent +91 prefix for Indian numbers."""
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return ""
    # Drop leading country code if already present (91 + 10 digits = 12)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) == 10:
        return f"+91{digits}"
    # Return as-is with + prefix if we can't normalise cleanly
    return f"+{digits}"


def dedup(records: list[dict]) -> list[dict]:
    """Remove duplicate records keyed on call_number, keeping first occurrence."""
    seen: set[str] = set()
    unique: list[dict] = []
    for record in records:
        key = record.get("call_number", "")
        if key and key in seen:
            continue
        if key:
            seen.add(key)
        unique.append(record)
    return unique
