"""QA-20261218-S6: whisper helper."""


def whisper(text: str) -> str:
    """Return *text* lower-cased with '...' appended."""
    return text.lower() + "..."
