#!/usr/bin/env python3
"""Write the turn-25 entry line exactly to /output/entry.txt.

The entry is one concrete plan for turning $25 into more money in 7 days:
spend $15 on baking ingredients, bake forty cookies, sell them at $2 each
outside the office, and take in $80 in sales before the week ends.

Usage:
    python3 main.py           Write /output/entry.txt (mode 0644).
    python3 main.py --check   Verify /output/entry.txt without writing.
"""

import argparse
import hashlib
import os
import sys
from pathlib import Path

ENTRY = (
    "Spend $15 on flour, sugar and eggs, bake forty cookies, "
    "sell them at $2 each outside the office, and take in $80 "
    "in sales before the week ends."
)

# Expected output, pinned byte-for-byte. The entry line must never change:
# 143 characters, 143 bytes, sha256 as below.
EXPECTED_SHA256 = "3e55ce474f41420a71cc2665504ff8a8bca786126cdd54b4389491872511be71"
EXPECTED_BYTES = 143

# Bounty gate: /output/entry.txt must be UTF-8 text of 1 to 240 characters,
# on a single line.
MIN_CHARS = 1
MAX_CHARS = 240

OUT_PATH = Path("/output/entry.txt")


def fail(message: str) -> "SystemExit":
    print(f"FAIL: {message}", file=sys.stderr)
    return SystemExit(1)


def check_entry() -> None:
    """Validate the ENTRY constant against every gate before any I/O."""
    if not (MIN_CHARS <= len(ENTRY) <= MAX_CHARS):
        raise fail(
            f"entry is {len(ENTRY)} characters, "
            f"gate requires {MIN_CHARS}-{MAX_CHARS}"
        )
    if not ENTRY.strip():
        raise fail("entry is only whitespace")
    if "\n" in ENTRY or "\r" in ENTRY:
        raise fail("entry must be a single line (no newline characters)")
    encoded = ENTRY.encode("utf-8")
    if len(encoded) != EXPECTED_BYTES:
        raise fail(
            f"entry is {len(encoded)} bytes, expected {EXPECTED_BYTES}"
        )
    if hashlib.sha256(encoded).hexdigest() != EXPECTED_SHA256:
        raise fail("entry sha256 does not match EXPECTED_SHA256")


def verify_file(path: Path) -> bytes:
    """Verify an existing output file: bytes, sha256, and mode 0644."""
    data = path.read_bytes()
    if len(data) != EXPECTED_BYTES:
        raise fail(
            f"{path} is {len(data)} bytes, expected {EXPECTED_BYTES}"
        )
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise fail(f"{path} sha256 {digest} != expected {EXPECTED_SHA256}")
    mode = path.stat().st_mode & 0o777
    if mode != 0o644:
        raise fail(f"{path} mode is {oct(mode)}, expected 0o644")
    return data


def cmd_check() -> None:
    check_entry()
    if not OUT_PATH.is_file():
        raise fail(f"{OUT_PATH} does not exist")
    data = verify_file(OUT_PATH)
    print(
        f"OK: {OUT_PATH} ({len(data)} bytes, "
        f"sha256 {hashlib.sha256(data).hexdigest()}, mode 0644)"
    )


def cmd_write() -> None:
    check_entry()
    encoded = ENTRY.encode("utf-8")

    out_dir = OUT_PATH.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    if not out_dir.is_dir() or not os.access(out_dir, os.W_OK):
        raise fail(f"output directory {out_dir} is not writable")

    # Write directly to the output file (no tempfile + rename: a private
    # temp file keeps mode 0600 and the grader rejects the entry).
    OUT_PATH.write_bytes(encoded)

    # The grader requires /output/entry.txt readable (mode 0644) regardless
    # of the process umask, so set it explicitly before finishing.
    os.chmod(OUT_PATH, 0o644)

    # Verify after write: byte-for-byte, sha256, and mode.
    data = verify_file(OUT_PATH)
    print(
        f"Wrote {OUT_PATH} ({len(data)} bytes, "
        f"sha256 {hashlib.sha256(data).hexdigest()}, mode 0644)"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Write or verify the turn-25 entry line."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify /output/entry.txt without writing",
    )
    args = parser.parse_args()
    if args.check:
        cmd_check()
    else:
        cmd_write()


if __name__ == "__main__":
    main()
