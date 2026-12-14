"""Tes stdlib atas sumber asli; dapat dijalankan tanpa paket pihak ketiga."""
import hashlib
import json
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "data" / "raw" / "Online Retail.xlsx"
AUDIT = ROOT / "data" / "processed" / "audit_workbook.json"


@unittest.skipUnless(FILE.exists() and AUDIT.exists(), "Workbook atau hasil audit belum tersedia")
class WorkbookIntegrityTests(unittest.TestCase):
    def test_workbook_valid_and_shape(self):
        with ZipFile(FILE) as archive:
            self.assertIsNone(archive.testzip())
            header = archive.open("xl/worksheets/sheet1.xml").read(2000)
        match = re.search(rb'<dimension ref="A1:H(\d+)"', header)
        self.assertIsNotNone(match)
        self.assertEqual(int(match.group(1)) - 1, 541909)

    def test_audit_matches_workbook(self):
        report = json.loads(AUDIT.read_text(encoding="utf-8"))
        hasher = hashlib.sha256()
        with FILE.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                hasher.update(chunk)
        self.assertEqual(hasher.hexdigest(), report["sha256"])
        self.assertEqual(FILE.stat().st_size, report["size_bytes"])
        self.assertEqual(report["raw_rows"], sum(report["status_counts"].values()))
        self.assertEqual(report["raw_rows"], report["valid_rows"] + report["excluded_rows"])
        self.assertEqual(report["valid_rows"], report["status_counts"]["penjualan_valid"])


if __name__ == "__main__":
    unittest.main()
