"""Small numeric summary helpers.

Deliberately simple and genuinely extendable — pure Python, no numpy.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Iterable

_EMPTY_MSG = "numbers must not be empty"
_RANGE_MSG = "p must be between 0 and 100"
_PROPORTION_MSG = "proportion must be at least 0 and below 0.5"


def mean(numbers: Iterable[float]) -> float:
    """Return the arithmetic mean of *numbers*.

    >>> mean([1, 2, 3, 4])
    2.5
    """
    data = list(numbers)
    if not data:
        raise ValueError(_EMPTY_MSG)
    return sum(data) / len(data)


def median(numbers: Iterable[float]) -> float:
    """Return the median of *numbers*.

    For an odd-length input this is the middle value; for an even-length
    input it is the mean of the two middle values.

    >>> median([3, 1, 2])
    2
    >>> median([1, 2, 3, 4])
    2.5
    """
    data = sorted(numbers)
    if not data:
        raise ValueError(_EMPTY_MSG)
    mid = len(data) // 2
    if len(data) % 2:
        return data[mid]
    return (data[mid - 1] + data[mid]) / 2


def percentile(numbers: Iterable[float], p: float) -> float:
    """Return the *p*-th percentile of *numbers*, linearly interpolated.

    Interpolation runs between the two nearest ranks. *p* must be in the
    inclusive range 0 to 100.

    >>> percentile([1, 2, 3, 4, 5], 90)
    4.6
    """
    data = sorted(numbers)
    if not data:
        raise ValueError(_EMPTY_MSG)
    if not 0 <= p <= 100:
        raise ValueError(_RANGE_MSG)
    rank = (len(data) - 1) * p / 100
    lower = int(rank)
    upper = min(lower + 1, len(data) - 1)
    return data[lower] + (data[upper] - data[lower]) * (rank - lower)


def mode(numbers: Iterable[float]) -> float:
    """Return the most common value in *numbers*.

    When several values are equally common, the smallest of them is returned.

    >>> mode([1, 2, 2, 3])
    2
    >>> mode([3, 1, 3, 1])
    1
    """
    counts = Counter(numbers)
    if not counts:
        raise ValueError(_EMPTY_MSG)
    top = max(counts.values())
    return min(value for value, count in counts.items() if count == top)


def trimmed_mean(numbers: Iterable[float], proportion: float) -> float:
    """Return the mean of *numbers* after trimming both ends.

    *proportion* of the values (rounded down to whole values) is dropped
    from each end of the sorted input. *proportion* must be at least 0 and
    below 0.5.

    >>> trimmed_mean([1, 2, 3, 4, 100], 0.2)
    3.0
    >>> trimmed_mean([1, 2, 3], 0)
    2.0
    """
    data = sorted(numbers)
    if not data:
        raise ValueError(_EMPTY_MSG)
    if not 0 <= proportion < 0.5:
        raise ValueError(_PROPORTION_MSG)
    # Round down, but treat a product within float error of a whole number
    # as that number: 100 * 0.29 (28.999...) cuts 29 and 3 * (1/3)
    # (0.999...) cuts 1.
    exact = len(data) * proportion
    nearest = round(exact)
    if math.isclose(exact, nearest, rel_tol=1e-9, abs_tol=1e-9):
        cut = int(nearest)
    else:
        cut = math.floor(exact)
    # proportion < 0.5, so at least one value must remain even when the
    # snap above rounds a proportion just below 0.5 up to half the input.
    cut = min(cut, (len(data) - 1) // 2)
    return mean(data[cut : len(data) - cut])
