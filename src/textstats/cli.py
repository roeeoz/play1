"""Command line: read a text file and print its statistics as text or JSON."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from textstats import analysis, readability


class TextStatsError(Exception):
    """An input problem reported to the user with exit code 2."""


def read_text(path: str) -> str:
    """Read *path* as UTF-8 text; raise TextStatsError if unreadable or empty."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise TextStatsError(f"cannot read '{path}': not valid UTF-8 text") from exc
    except OSError as exc:
        reason = exc.strerror or str(exc)
        raise TextStatsError(f"cannot read '{path}': {reason}") from exc
    if text.strip() == "":
        raise TextStatsError(f"'{path}' is empty")
    return text


def build_report(text: str) -> dict:
    """Compute the full report for *text*; raise TextStatsError if it has no words."""
    words = analysis.tokenize_words(text)
    if not words:
        raise TextStatsError("text contains no words")
    n_words = len(words)
    n_sentences = analysis.sentence_count(text)
    syllables = analysis.total_syllables(words)
    polysyllables = analysis.polysyllable_count(words)
    return {
        "word_count": n_words,
        "sentence_count": n_sentences,
        "average_sentence_length": round(
            analysis.average_sentence_length(n_words, n_sentences), 2
        ),
        "top_words": [
            {"word": word, "count": count} for word, count in analysis.top_words(words)
        ],
        "readability": {
            "flesch_reading_ease": round(
                readability.flesch_reading_ease(n_words, n_sentences, syllables), 2
            ),
            "flesch_kincaid_grade": round(
                readability.flesch_kincaid_grade(n_words, n_sentences, syllables), 2
            ),
            "gunning_fog": round(
                readability.gunning_fog(n_words, n_sentences, polysyllables), 2
            ),
            "smog_index": round(
                readability.smog_index(n_sentences, polysyllables), 2
            ),
        },
    }


def format_text(report: dict) -> str:
    """Render *report* as human-readable lines (no trailing newline)."""
    scores = report["readability"]
    lines = [
        f"Words: {report['word_count']}",
        f"Sentences: {report['sentence_count']}",
        f"Average sentence length: {report['average_sentence_length']:.2f} words",
        f"Flesch reading ease: {scores['flesch_reading_ease']:.2f}",
        f"Flesch-Kincaid grade: {scores['flesch_kincaid_grade']:.2f}",
        f"Gunning fog index: {scores['gunning_fog']:.2f}",
        f"SMOG index: {scores['smog_index']:.2f}",
    ]
    if report["top_words"]:
        lines.append("Most common words:")
        lines.extend(
            f"  {rank}. {item['word']} ({item['count']})"
            for rank, item in enumerate(report["top_words"], start=1)
        )
    else:
        lines.append("Most common words: (none)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Run the command line; return the exit code (0 success, 2 bad input)."""
    parser = argparse.ArgumentParser(
        prog="textstats",
        description="Report word, sentence and readability statistics for a text file.",
    )
    parser.add_argument("file", help="path of the UTF-8 text file to analyse")
    parser.add_argument(
        "--json", action="store_true", help="print the report as JSON"
    )
    args = parser.parse_args(argv)
    try:
        text = read_text(args.file)
        try:
            report = build_report(text)
        except TextStatsError:
            raise TextStatsError(f"'{args.file}' contains no words") from None
    except TextStatsError as exc:
        print(f"textstats: error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_text(report))
    return 0
