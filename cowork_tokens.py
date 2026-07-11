#!/usr/bin/env python3

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

TOKEN_FIELDS = (
    "input_tokens",
    "output_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
)

def collect_token_values(value: Any, totals: dict[str, int]) -> int:
    """Recursively collect supported token fields from a JSON value."""
    usage_records = 0

    if isinstance(value, dict):
        found_usage = False

        for field in TOKEN_FIELDS:
            token_value = value.get(field)

            if isinstance(token_value, int) and not isinstance(token_value, bool):
                totals[field] += token_value
                found_usage = True

        if found_usage:
            usage_records += 1

        for child in value.values():
            usage_records += collect_token_values(child, totals)

    elif isinstance(value, list):
        for child in value:
            usage_records += collect_token_values(child, totals)

    return usage_records

def read_audit_file(audit_file: Path) -> tuple[dict[str, int], int, int]:
    """Read an audit JSONL file and return totals, usage record count, and invalid line count."""
    totals: dict[str, int] = defaultdict(int)
    usage_records = 0
    invalid_lines = 0

    with audit_file.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            if not line:
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                invalid_lines += 1
                print(
                    f"Warning: skipped invalid JSON on line {line_number}: {error}",
                    file=__import__("sys").stderr,
                )
                continue

            usage_records += collect_token_values(record, totals)

    return dict(totals), usage_records, invalid_lines

def print_report(
    audit_file: Path,
    totals: dict[str, int],
    usage_records: int,
    invalid_lines: int,
) -> None:
    """Print token totals in a readable format."""
    print()
    print("Claude Cowork token totals")
    print(f"File: {audit_file}")
    print("-" * 58)

    for field in TOKEN_FIELDS:
        print(f"{field:34} {totals.get(field, 0):>20,}")

    print("-" * 58)
    print(f"{'Usage records found':34} {usage_records:>20,}")
    print(f"{'Invalid JSONL lines skipped':34} {invalid_lines:>20,}")

    if usage_records == 0:
        print()
        print("No matching token fields were found in this audit.jsonl file.")

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Extract Claude Cowork token totals from an audit.jsonl session file."
        )
    )
    parser.add_argument(
        "audit_file",
        type=Path,
        help="Path to the Claude Cowork audit.jsonl file",
    )
    return parser.parse_args()

def main() -> int:
    args = parse_arguments()
    audit_file: Path = args.audit_file.expanduser().resolve()

    if not audit_file.exists():
        print(f"Error: file not found: {audit_file}", file=__import__("sys").stderr)
        return 1

    if not audit_file.is_file():
        print(f"Error: path is not a file: {audit_file}", file=__import__("sys").stderr)
        return 1

    try:
        totals, usage_records, invalid_lines = read_audit_file(audit_file)
    except PermissionError:
        print(
            f"Error: permission denied while reading: {audit_file}",
            file=__import__("sys").stderr,
        )
        return 1
    except OSError as error:
        print(f"Error reading {audit_file}: {error}", file=__import__("sys").stderr)
        return 1

    print_report(audit_file, totals, usage_records, invalid_lines)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
