#!/usr/bin/env python3
"""Flatten extracted subdirectories by moving files into the target root directory."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Move files from immediate subdirectories up into the target directory."
    )
    parser.add_argument(
        "-d",
        "--dir",
        required=True,
        help="Target root directory containing extracted subdirectories",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview moves without modifying files or removing directories",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.dir)
    if not root.is_dir():
        print(f"Directory not found: {root}")
        return 1

    subdirs = sorted(p for p in root.iterdir() if p.is_dir())
    moved = 0
    skipped = 0

    for subdir in subdirs:
        files = sorted(p for p in subdir.iterdir() if p.is_file())
        for file_path in files:
            dest_path = root / file_path.name
            if dest_path.exists():
                print(f"Skip (already exists): {dest_path}")
                skipped += 1
                continue
            if args.dry_run:
                print(f"[DRY-RUN] Move {file_path} -> {dest_path}")
            else:
                shutil.move(str(file_path), str(dest_path))
                print(f"Moved: {file_path.name}")
            moved += 1

        if not args.dry_run and not any(subdir.iterdir()):
            subdir.rmdir()

    print(f"Summary: {moved} moved, {skipped} skipped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
