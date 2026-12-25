"""Greeting helper."""


def greet(name: str = "world") -> str:
    """Return a greeting for ``name``, or for ``world`` when no name is given.

    >>> greet("Ada")
    'Hello, Ada!'
    >>> greet()
    'Hello, world!'
    """
    return f"Hello, {name}!"
