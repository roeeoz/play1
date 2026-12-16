"""snake_case_pe helper."""


def snake_case_pe(text: str) -> str:
    """Lower-case *text* and join its words with underscores.

    Words are separated by whitespace, hyphens or dots.
    """
    return "_".join(text.lower().replace("-", " ").replace(".", " ").split())
