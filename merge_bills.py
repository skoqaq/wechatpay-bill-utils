#!/usr/bin/env python3
"""Merge multiple exported WeChat Pay CSV bill files into one deduplicated CSV."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


DEFAULT_HEADER_PREFIX = "交易时间"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Merge exported WeChat Pay CSV bill files into one deduplicated CSV."
    )
    parser.add_argument(
        "-d",
        "--dir",
        required=True,
        help="Directory containing exported WeChat Pay CSV files",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="merged_bills.csv",
        help="Output CSV file path (default: merged_bills.csv)",
    )
    parser.add_argument(
        "--encoding",
        default="utf-8-sig",
        help="Input CSV encoding (default: utf-8-sig)",
    )
    return parser.parse_args()


def read_bill_rows(
    csv_path: Path, encoding: str, header_prefix: str = DEFAULT_HEADER_PREFIX
) -> tuple[list[str], list[list[str]]]:
    with csv_path.open("r", encoding=encoding, newline="") as file:
        reader = csv.reader(file)
        header: list[str] | None = None
        rows: list[list[str]] = []
        for row in reader:
            if not row or not any(cell.strip() for cell in row):
                continue
            cleaned = [cell.strip() for cell in row]
            if header is None:
                if cleaned[0].lstrip("\ufeff").startswith(header_prefix):
                    cleaned[0] = cleaned[0].lstrip("\ufeff")
                    header = cleaned
                continue
            rows.append(cleaned)
    return (header or []), rows


def merge_bill_directory(
    input_dir: Path, output_path: Path, encoding: str = "utf-8-sig"
) -> tuple[int, int]:
    csv_files = sorted(
        p for p in input_dir.rglob("*.csv") if p.resolve() != output_path.resolve()
    )
    merged_header: list[str] = []
    seen_rows: set[tuple[str, ...]] = set()
    merged_rows: list[list[str]] = []

    for csv_file in csv_files:
        header, rows = read_bill_rows(csv_file, encoding=encoding)
        if not header:
            continue
        if not merged_header:
            merged_header = header
        for row in rows:
            key = tuple(row)
            if key not in seen_rows:
                seen_rows.add(key)
                merged_rows.append(row)

    if not merged_header:
        return len(csv_files), 0

    merged_rows.sort(key=lambda r: r[0])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as out_file:
        writer = csv.writer(out_file)
        writer.writerow(merged_header)
        writer.writerows(merged_rows)

    return len(csv_files), len(merged_rows)


def main() -> int:
    args = parse_args()
    input_dir = Path(args.dir)
    if not input_dir.is_dir():
        print(f"Directory not found: {input_dir}")
        return 1

    output_path = Path(args.output)
    file_count, row_count = merge_bill_directory(
        input_dir, output_path, encoding=args.encoding
    )
    if row_count == 0:
        print(f"No bill rows found across {file_count} CSV file(s).")
        return 0

    print(f"Merged {row_count} unique row(s) from {file_count} file(s) -> {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
