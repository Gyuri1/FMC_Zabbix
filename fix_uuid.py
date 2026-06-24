#!/usr/bin/env python3
"""
Replace all `uuid:` values in a Zabbix template YAML file with freshly
generated UUIDv4 values (32 lowercase hex chars, no dashes).

Usage:
    python fix_uuids.py <inputfile> <outputfile>
"""

import re
import sys
import uuid


# Find "uuid:" (optionally preceded by "- ") followed by a 32-hex value.
# Not line-anchored, so it tolerates CRLF endings, BOMs, trailing spaces, etc.
# `key` captures everything up to and including the spaces after "uuid:".
UUID_RE = re.compile(
    r'(?P<key>uuid:\s*)'             # "uuid:" and following spaces
    r'[\'"]?([0-9a-fA-F]{32})[\'"]?' # the 32-hex value, optionally quoted
)


def new_uuid():
    """Return a valid UUIDv4 as 32 lowercase hex chars, no dashes."""
    return uuid.uuid4().hex


def replace_uuids(text):
    """Replace every uuid value in `text`. Returns (new_text, count)."""
    count = 0

    def _sub(match):
        nonlocal count
        count += 1
        return f"{match.group('key')}{new_uuid()}"

    new_text = UUID_RE.sub(_sub, text)
    return new_text, count


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <inputfile> <outputfile>", file=sys.stderr)
        return 1

    inputfile, outputfile = sys.argv[1], sys.argv[2]

    try:
        with open(inputfile, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print(f"Error reading '{inputfile}': {e}", file=sys.stderr)
        return 1

    # Diagnostic: how many times does the literal "uuid:" appear at all?
    raw_occurrences = text.count("uuid:")
    print(f"Found {raw_occurrences} occurrence(s) of the literal 'uuid:'.")

    new_text, count = replace_uuids(text)

    if count == 0:
        print("Warning: no 'uuid:' values matched the 32-hex pattern. "
              "Nothing was replaced.", file=sys.stderr)

    try:
        with open(outputfile, "w", encoding="utf-8") as f:
            f.write(new_text)
    except OSError as e:
        print(f"Error writing '{outputfile}': {e}", file=sys.stderr)
        return 1

    print(f"Replaced {count} UUID(s).")
    print(f"Wrote: {outputfile}")
    return 0


if __name__ == "__main__":
    sys.exit(main())