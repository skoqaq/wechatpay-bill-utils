"""Unit tests for merge_bills.py."""

from __future__ import annotations

import csv
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import merge_bills


class MergeBillsTests(unittest.TestCase):
    def test_merge_bill_directory_skips_preamble_and_deduplicates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bill_a = root / "jan.csv"
            bill_b = root / "feb.csv"
            out_csv = root / "merged.csv"

            bill_a.write_text(
                "微信支付账单明细\n"
                "导出时间,2026-01-31\n"
                "----------------------\n"
                "交易时间,交易类型,金额(元)\n"
                "2026-01-01 10:00:00,商户消费,12.50\n"
                "2026-01-02 11:00:00,转账,50.00\n",
                encoding="utf-8-sig",
            )
            bill_b.write_text(
                "微信支付账单明细\n"
                "交易时间,交易类型,金额(元)\n"
                "2026-01-02 11:00:00,转账,50.00\n"
                "2026-02-01 09:30:00,商户消费,8.00\n",
                encoding="utf-8-sig",
            )

            with mock.patch.object(
                sys,
                "argv",
                ["merge_bills.py", "--dir", str(root), "--output", str(out_csv)],
            ):
                rc = merge_bills.main()

            self.assertEqual(rc, 0)
            self.assertTrue(out_csv.is_file())
            with out_csv.open("r", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))

            self.assertEqual(
                rows,
                [
                    ["交易时间", "交易类型", "金额(元)"],
                    ["2026-01-01 10:00:00", "商户消费", "12.50"],
                    ["2026-01-02 11:00:00", "转账", "50.00"],
                    ["2026-02-01 09:30:00", "商户消费", "8.00"],
                ],
            )

    def test_missing_directory_returns_1(self) -> None:
        with mock.patch.object(
            sys,
            "argv",
            ["merge_bills.py", "--dir", "nonexistent_bills_dir"],
        ):
            self.assertEqual(merge_bills.main(), 1)

    def test_skips_non_bill_csv_and_supports_gbk_encoding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            other_csv = root / "notes.csv"
            gbk_bill = root / "gbk_bill.csv"
            out_csv = root / "merged.csv"

            other_csv.write_text("col_a,col_b\n1,2\n", encoding="gbk")
            gbk_bill.write_text(
                "微信支付账单明细\n"
                "交易时间,交易类型,金额(元)\n"
                "2026-03-01 08:00:00,微信红包,20.00\n",
                encoding="gbk",
            )

            with mock.patch.object(
                sys,
                "argv",
                [
                    "merge_bills.py",
                    "--dir",
                    str(root),
                    "--output",
                    str(out_csv),
                    "--encoding",
                    "gbk",
                ],
            ):
                rc = merge_bills.main()

            self.assertEqual(rc, 0)
            with out_csv.open("r", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            self.assertEqual(
                rows,
                [
                    ["交易时间", "交易类型", "金额(元)"],
                    ["2026-03-01 08:00:00", "微信红包", "20.00"],
                ],
            )


if __name__ == "__main__":
    unittest.main()
