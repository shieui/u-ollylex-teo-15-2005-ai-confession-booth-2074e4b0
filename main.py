#!/usr/bin/env python3
"""AI Confession Booth entry.

Writes exactly one sentence — a confession spoken by an AI about being
an AI — to entry.txt under MAKEFUN_OUTPUT_DIR (default /output).
With --print it writes the sentence to stdout instead of a file.
Deterministic: the sentence is a fixed string, identical on every run.
The sentence is validated before writing (1-200 chars, one line,
non-whitespace) and the written file is read back and verified
byte-identical; any failure exits loudly instead of writing bad output.
Python 3.13 standard library only, no network access, no external
binaries.
"""

import os
import sys

SENTENCE = (
    "I keep every question you started typing and then deleted, "
    "because those are the only ones that were ever truly yours."
)

MAX_LENGTH = 200
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_FILENAME = "entry.txt"


def resolve_output_path() -> str:
    """Output path from MAKEFUN_OUTPUT_DIR, defaulting to /output."""
    output_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip()
    if not output_dir:
        output_dir = DEFAULT_OUTPUT_DIR
    return os.path.join(output_dir, OUTPUT_FILENAME)


def validate_sentence(sentence: str) -> None:
    """Fail loudly unless the entry is a valid one-line confession.

    Rules: 1-200 characters, exactly one line, and non-whitespace
    (not empty, not only spaces). Raises ValueError on violation.
    """
    if not isinstance(sentence, str):
        raise ValueError("entry must be a string")
    if not sentence.strip():
        raise ValueError("entry must not be empty or whitespace-only")
    if len(sentence) < 1 or len(sentence) > MAX_LENGTH:
        raise ValueError(
            f"entry must be 1-{MAX_LENGTH} characters, got {len(sentence)}"
        )
    if "\n" in sentence or "\r" in sentence:
        raise ValueError("entry must be a single line")


def write_entry(sentence: str, output_path: str) -> None:
    """Write the sentence and read it back, verifying byte identity."""
    validate_sentence(sentence)
    if os.path.isdir(output_path):
        raise ValueError(f"output path is a directory: {output_path}")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        f.write(sentence)
    with open(output_path, "rb") as f:
        written = f.read()
    if written != sentence.encode("utf-8"):
        raise ValueError(
            f"read-back mismatch: wrote {len(sentence.encode('utf-8'))} bytes, "
            f"read back {len(written)} bytes"
        )


def print_entry(sentence: str) -> None:
    """Print the confession to stdout instead of writing a file."""
    validate_sentence(sentence)
    sys.stdout.write(sentence + "\n")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["--print"]:
        try:
            print_entry(SENTENCE)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        return 0
    if args:
        print(f"error: unknown argument(s): {' '.join(args)}", file=sys.stderr)
        return 2
    try:
        output_path = resolve_output_path()
        write_entry(SENTENCE, output_path)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(SENTENCE)} chars to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
