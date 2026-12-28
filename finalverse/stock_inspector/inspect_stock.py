#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Author and inspect a single aggregate stock summary offline."""
import argparse
import json
from pathlib import Path
import re
import sys

SCHEMA = "finalverse.stock-summary/v1"
COUNTS = ("initial", "made", "used", "held", "discarded", "raw")
LIMIT = 128 * 1024
MAX_COUNT = 2**53 - 1


def count(token):
    if not re.fullmatch(r"[0-9]{1,16}", token) or int(token) > MAX_COUNT:
        raise ValueError("expected a nonnegative safe integer")
    return int(token)


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON field")
        obj[key] = value
    return obj


def validate(doc):
    if not isinstance(doc, dict) or set(doc) != {"schema", "rows"} or doc["schema"] != SCHEMA:
        raise ValueError("expected a stock summary v1 document")
    rows = doc["rows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 256:
        raise ValueError("expected 1 to 256 rows")
    labels = set()
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != {"label", *COUNTS}:
            raise ValueError(f"row {index} has missing or unknown fields")
        label = row["label"]
        if not isinstance(label, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,47}", label):
            raise ValueError(f"row {index} has an invalid material label")
        if label.endswith(" ") or label.lower() in labels:
            raise ValueError(f"row {index} has a trailing space or a repeated label")
        labels.add(label.lower())
        if any(type(row[key]) is not int or not 0 <= row[key] <= MAX_COUNT for key in COUNTS):
            raise ValueError(f"row {index} has an invalid count")
        if row["initial"] != row["made"] + row["raw"]:
            raise ValueError(f"row {index} does not balance starting material")
        if row["made"] != row["used"] + row["held"] + row["discarded"]:
            raise ValueError(f"row {index} does not balance finished units")
    return rows


def inspect(source):
    data = source.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("input exceeds 128 KiB")
    doc = json.loads(data.decode("utf-8"), object_pairs_hook=unique_keys, parse_int=count)
    rows = validate(doc)
    headers = ["Material", *(key.title() for key in COUNTS)]
    cells = [[row["label"], *(str(row[key]) for key in COUNTS)] for row in rows]
    widths = [max(map(len, column)) for column in zip(headers, *cells)]
    for line in [headers, ["-" * width for width in widths], *cells]:
        print("  ".join(value.ljust(width) if i == 0 else value.rjust(width)
                        for i, (value, width) in enumerate(zip(line, widths))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    author = commands.add_parser("create", help="emit validated JSON to standard output")
    author.add_argument("--row", required=True, action="append", nargs=7,
                        metavar=("LABEL", *(key.upper() for key in COUNTS)))
    view = commands.add_parser("inspect", help="check and display a table")
    view.add_argument("file", help="regular file or - for standard input")
    args = parser.parse_args()
    try:
        if args.action == "create":
            rows = [{"label": label, **dict(zip(COUNTS, map(count, values)))} for label, *values in args.row]
            doc = {"schema": SCHEMA, "rows": rows}
            validate(doc)
            print(json.dumps(doc, indent=2))
        elif args.file == "-":
            inspect(sys.stdin.buffer)
        else:
            path = Path(args.file)
            if path.is_symlink() or not path.is_file():
                raise ValueError("expected a regular file")
            with path.open("rb") as source:
                inspect(source)
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
