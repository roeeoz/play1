"""QA-20261230-S5 Y: ``whisper``, a quiet version of a text.

The function itself lives in :mod:`testbed_utils.textutils` (also exported as
``testbed_utils.whisper``); this module re-exports it so there is one
implementation.

>>> whisper("Hi")
'hi...'
"""

from __future__ import annotations

from testbed_utils.textutils import whisper

__all__ = ["whisper"]
