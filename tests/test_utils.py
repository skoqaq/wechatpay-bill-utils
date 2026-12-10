"""Unit tests for wechatpay-bill-utils."""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent


def _load_module(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


decrypt_mod = _load_module("decrypt_py", "decrypt-py.py")
move_mod = _load_module("move_py", "move.py")


class WechatPayUtilsTests(unittest.TestCase):
    def test_load_passwords_strips_blank_lines(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pw_file = Path(tmp) / "password.txt"
            pw_file.write_text("  123456 \n\n  abcdef\r\n  \n", encoding="utf-8")
            self.assertEqual(decrypt_mod.load_passwords(pw_file), ["123456", "abcdef"])

    def test_move_dry_run_does_not_modify_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / "batch1"
            sub.mkdir()
            item = sub / "bill.csv"
            item.write_text("data", encoding="utf-8")

            with mock.patch.object(
                sys, "argv", ["move.py", "--dir", str(root), "--dry-run"]
            ):
                rc = move_mod.main()

            self.assertEqual(rc, 0)
            self.assertTrue(item.exists())
            self.assertFalse((root / "bill.csv").exists())

    def test_move_flattens_and_skips_collisions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            existing = root / "dup.csv"
            existing.write_text("keep", encoding="utf-8")

            sub = root / "batch1"
            sub.mkdir()
            (sub / "dup.csv").write_text("overwrite-attempt", encoding="utf-8")
            (sub / "unique.csv").write_text("moved-content", encoding="utf-8")

            with mock.patch.object(sys, "argv", ["move.py", "--dir", str(root)]):
                rc = move_mod.main()

            self.assertEqual(rc, 0)
            self.assertEqual(existing.read_text(encoding="utf-8"), "keep")
            self.assertEqual((root / "unique.csv").read_text(encoding="utf-8"), "moved-content")
            self.assertTrue((sub / "dup.csv").exists())

    def test_decrypt_missing_seven_zip_returns_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pw_file = root / "password.txt"
            pw_file.write_text("secret\n", encoding="utf-8")
            with mock.patch.object(
                sys,
                "argv",
                [
                    "decrypt-py.py",
                    "--dir",
                    str(root),
                    "--seven-zip",
                    "nonexistent-7z-binary",
                ],
            ):
                self.assertEqual(decrypt_mod.main(), 1)


if __name__ == "__main__":
    unittest.main()
