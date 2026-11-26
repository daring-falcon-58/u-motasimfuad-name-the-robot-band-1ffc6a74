#!/usr/bin/env python3
"""Negative tests + determinism tests for main.py. All must pass."""

import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import ENTRY, CHAR_LIMIT, validate  # noqa: E402

NEGATIVES = {
    "dialogue tag": 'The Roombas — "Suck It Up," said the vacuum.',
    "judge-addressed line": "Dear judge, pick me, I am the funniest robot band.",
    "quoted line": '"The Roombas — hit Suck It Up."',
    "third-person line": "This entry is about a robot band called The Roombas.",
    "link": "The Roombas — hit Suck It Up — see https://example.com for more.",
    "over-limit line": "x" * (CHAR_LIMIT + 1),
    "two-line line": "The Roombas — hit Suck It Up.\nThe encore was a vacuum solo.",
    "markdown": "The **Roombas** — hit Suck It Up.",
    "markdown link": "The Roombas — hit [Suck It Up](https://example.com).",
    "empty line": "",
    "whitespace only": "   ",
    "leading whitespace": " The Roombas — hit Suck It Up.",
}


def test_negatives():
    failures = []
    for name, bad in NEGATIVES.items():
        try:
            validate(bad)
        except ValueError:
            print("PASS (raised): %s" % name)
        else:
            failures.append(name)
            print("FAIL (no raise): %s" % name)
    assert not failures, "negative tests failed: %s" % failures


def test_winner_valid():
    validate(ENTRY)
    assert 1 <= len(ENTRY) <= CHAR_LIMIT, len(ENTRY)
    print("PASS: winner valid, %d chars, %d bytes"
          % (len(ENTRY), len(ENTRY.encode("utf-8"))))


def test_determinism():
    outs = []
    for _ in range(3):
        with tempfile.TemporaryDirectory() as d:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=d)
            p = subprocess.run([sys.executable, "main.py"],
                               capture_output=True, env=env, text=True)
            assert p.returncode == 0, p.stderr
            with open(os.path.join(d, "entry.txt"), "rb") as f:
                data = f.read()
            assert p.stdout.encode("utf-8") == data, "stdout != file bytes"
            assert data == ENTRY.encode("utf-8"), "file bytes != ENTRY"
            outs.append(data)
    assert outs[0] == outs[1] == outs[2], "output not byte-identical"
    print("PASS: byte-identical across 3 runs, stdout == file == ENTRY")


if __name__ == "__main__":
    test_negatives()
    test_winner_valid()
    test_determinism()
    print("ALL TESTS PASSED")
