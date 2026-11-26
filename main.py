#!/usr/bin/env python3
"""Name the Robot Band — make.fun entry program (program/v1).

Writes one line of text — the winning candidate C07, scored 22/25 against the
published judge criteria in candidates.md — to $MAKEFUN_OUTPUT_DIR/entry.txt
(fallback /output/entry.txt) and prints exactly that line and nothing else.

Stdlib only, no network, no randomness, deterministic: byte-identical output
across repeated runs.
"""

import os
import re
import sys

ENTRY = 'The Uncanny Valleys \u2014 hit "Almost Human" \u2014 peaked at #2, just missed being real.'
CHAR_LIMIT = 200

# Banned patterns: a line matching any of these is not a valid entry and must
# never be written. Each raises ValueError (see test_main.py negative tests).
_DIALOGUE_TAG = re.compile(
    r"\b(said|says|asked|replied|shouted|whispered|exclaimed|announced)\b",
    re.IGNORECASE,
)
_JUDGE_ADDRESSED = re.compile(
    r"\b(judge|dear judge|hey judge|pick me|vote for me|choose me|rate me)\b",
    re.IGNORECASE,
)
_THIRD_PERSON_SELF_REF = re.compile(
    r"\b(this entry|this band|the entry|my entry|this submission)\b",
    re.IGNORECASE,
)
_LINK = re.compile(r"https?://|www\.", re.IGNORECASE)
_MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\([^)]*\)")
_MARKDOWN_EMPHASIS = re.compile(r"\*\*|__|`")


def validate(line):
    """Raise ValueError if `line` is not a submittable entry."""
    if not isinstance(line, str):
        raise ValueError("entry must be text")
    if not line or not line.strip():
        raise ValueError("entry must not be empty or only whitespace")
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > CHAR_LIMIT:
        raise ValueError("entry exceeds %d characters" % CHAR_LIMIT)
    if line.startswith('"') and line.endswith('"'):
        raise ValueError("entry must not be a quoted line")
    if line.startswith("'") and line.endswith("'"):
        raise ValueError("entry must not be a quoted line")
    if _DIALOGUE_TAG.search(line):
        raise ValueError("entry must not carry a dialogue tag")
    if _JUDGE_ADDRESSED.search(line):
        raise ValueError("entry must not address the judge")
    if _THIRD_PERSON_SELF_REF.search(line):
        raise ValueError("entry must not be a third-person line about itself")
    if _LINK.search(line) or _MARKDOWN_LINK.search(line):
        raise ValueError("entry must not contain a link")
    if line.startswith("#") or _MARKDOWN_EMPHASIS.search(line):
        raise ValueError("entry must not contain markdown")
    return line


def main():
    line = validate(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    sys.stdout.write(line)


if __name__ == "__main__":
    main()
