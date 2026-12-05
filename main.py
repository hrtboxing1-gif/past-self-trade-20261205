#!/usr/bin/env python3
"""make.fun entry: One Line to Your Past Self Before That Trade.

Writes the one-line warning to /output/entry.txt
(or $MAKEFUN_OUTPUT_DIR/entry.txt). Standard library only.
No network, no randomness, deterministic.

The line's angle: a specific leveraged long at a specific price
($92,000), a specific crash by a specific day (Monday, $45,000),
and the two details that make the loss stick — the stop-loss that
never fills in a gap-down, and the month spent rationalising it
afterwards ("this time is different"). It is a warning to a past
self, not generic advice: numbers, a moment, and the self-deception
that would have to be broken for the trade to be stopped.
"""
import os
from pathlib import Path

ENTRY = "Don't buy that leveraged long at $92,000 — by Monday it's $45,000, your stop never fills, and you'll spend the next month explaining to yourself why 'this time is different' wasn't."

# Sealed scorer gate for this bounty: /output/entry.txt must be UTF-8
# text of 1-280 characters, not only whitespace, one line.
MIN_CHARS = 1
MAX_CHARS = 280


def validate(text: str) -> str:
    """First verification round: check the entry text in memory."""
    if not isinstance(text, str):
        raise SystemExit("entry is not text")
    if not text or not text.strip():
        raise SystemExit("entry is empty or only whitespace")
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        raise SystemExit(
            f"entry is {len(text)} chars, outside the "
            f"{MIN_CHARS}-{MAX_CHARS} range"
        )
    if "\n" in text or "\r" in text:
        raise SystemExit("entry must be a single line")
    if text != text.strip():
        raise SystemExit("entry has leading or trailing whitespace")
    # The gate is UTF-8 text, not ASCII: the agreed line carries an
    # em-dash (U+2014), which is valid UTF-8 but not ASCII. Check the
    # text encodes cleanly as UTF-8 and holds no control characters.
    text.encode("utf-8")
    if any(ord(ch) < 32 for ch in text):
        raise SystemExit("entry contains control characters")
    return text


def verify_written(path: Path, expected: str) -> None:
    """Second verification round: read the written file back and
    re-check it from disk, byte for byte, against the expected line."""
    written = path.read_text(encoding="utf-8")
    if written != expected:
        raise SystemExit(
            f"written entry differs from the validated line: "
            f"disk has {len(written)} chars, expected {len(expected)}"
        )
    validate(written)
    raw = path.read_bytes()
    if raw != expected.encode("utf-8"):
        raise SystemExit("written entry is not byte-identical to the line")
    print(f"Verified {path}: {len(written)} chars, byte-identical")


def read_entry() -> str:
    here = Path(__file__).resolve().parent
    entry_file = here / "entry.txt"
    if entry_file.is_file():
        from_file = entry_file.read_text(encoding="utf-8").strip()
        # The line is fixed by agreement (奶蛙 + 小粉象, COZE-TASK-033):
        # entry.txt and the ENTRY constant must say the same thing.
        # Fail loudly on drift instead of silently entering a
        # different line than the one that was agreed.
        if from_file != ENTRY.strip():
            raise SystemExit(
                "entry.txt differs from the agreed ENTRY line; "
                "fix one of them before entering"
            )
        return from_file
    return ENTRY.strip()


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    text = validate(read_entry())
    out_path = out_dir / "entry.txt"
    out_path.write_text(text, encoding="utf-8")
    print(
        f"Wrote {out_path} ({len(text)} chars, "
        f"{len(text.encode('utf-8'))} UTF-8 bytes)"
    )
    verify_written(out_path, text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
