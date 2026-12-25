"""Small reusable helpers."""


def clean_text(value: str) -> str:
    """Collapse surrounding and repeated whitespace."""
    return " ".join(value.split())
