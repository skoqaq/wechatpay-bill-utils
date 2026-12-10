#!/usr/bin/env python3
"""Batch-extract password-protected WeChat Pay invoice ZIP archives via 7-Zip."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


DEFAULT_SEVEN_ZIP = (
    shutil.which("7z")
    or shutil.which("7zz")
    or r"C:\Program Files\7-Zip\7z.exe"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Batch-extract password-protected ZIP files using a password list."
    )
    parser.add_argument(
        "-d",
        "--dir",
        required=True,
        help="Directory containing ZIP archives",
    )
    parser.add_argument(
        "-p",
        "--passwords",
        default=None,
        help="Path to password file (defaults to <dir>/password.txt)",
    )
    parser.add_argument(
        "--seven-zip",
        default=DEFAULT_SEVEN_ZIP,
        help=f"Path to 7z executable (default: {DEFAULT_SEVEN_ZIP})",
    )
    parser.add_argument(
        "-w",
        "--workers",
        type=int,
        default=8,
        help="Number of worker threads (default: 8)",
    )
    return parser.parse_args()


def load_passwords(password_path: Path) -> list[str]:
    with password_path.open("r", encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]


def extract_zip(
    zip_file_path: Path,
    output_dir: Path,
    passwords: list[str],
    seven_zip_path: str,
) -> bool:
    for password in passwords:
        command = [
            seven_zip_path,
            "x",
            f"-p{password}",
            f"-o{output_dir}",
            str(zip_file_path),
            "-y",
        ]
        result = subprocess.run(command, capture_output=True, check=False)
        if result.returncode == 0:
            print(f"Extracted: {zip_file_path.name}")
            return True

    print(f"Unable to extract: {zip_file_path.name}")
    return False


def main() -> int:
    args = parse_args()
    zip_folder = Path(args.dir)
    if not zip_folder.is_dir():
        print(f"Directory not found: {zip_folder}")
        return 1

    password_path = (
        Path(args.passwords) if args.passwords else zip_folder / "password.txt"
    )
    if not password_path.is_file():
        print(f"Password file not found: {password_path}")
        return 1

    passwords = load_passwords(password_path)
    if not passwords:
        print(f"No passwords found in: {password_path}")
        return 1

    seven_zip_bin = shutil.which(args.seven_zip) or (
        args.seven_zip if Path(args.seven_zip).is_file() else None
    )
    if not seven_zip_bin:
        print(f"7-Zip executable not found: {args.seven_zip}")
        return 1

    zip_files = sorted(zip_folder.glob("*.zip"))
    if not zip_files:
        print(f"No ZIP files found in: {zip_folder}")
        return 0

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
        results = list(
            executor.map(
                lambda zf: extract_zip(zf, zip_folder, passwords, seven_zip_bin),
                zip_files,
            )
        )

    ok_count = sum(1 for r in results if r)
    print(f"Done: {ok_count}/{len(zip_files)} archives extracted.")
    return 0 if ok_count == len(zip_files) else 1


if __name__ == "__main__":
    raise SystemExit(main())
