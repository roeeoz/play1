"""slug_case_pe helper."""


def slug_case_pe(text: str) -> str:
    """Return *text* lower-cased, its words (split on whitespace and hyphens) joined by underscores."""
    return "_".join(text.lower().replace("-", " ").split())
