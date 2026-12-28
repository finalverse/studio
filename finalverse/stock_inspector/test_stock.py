# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("inspect_stock.py")
ROW = ["--row", "Tiles", "12", "8", "4", "3", "1", "4"]


def cli(*args, data=b""):
    return subprocess.run([sys.executable, "-B", SCRIPT, *args], input=data, capture_output=True)


class Stock(unittest.TestCase):
    def test_multiline_round_trip(self):
        result = cli("create", *ROW, "--row", "Spare pegs", "5", "5", "0", "5", "0", "0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["rows"][0]["held"], 3)
        stdin = cli("inspect", "-", data=result.stdout)
        self.assertEqual(stdin.returncode, 0, stdin.stderr)
        self.assertIn(b"Spare pegs", stdin.stdout)
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "summary.json"
            file.write_bytes(result.stdout)
            self.assertEqual(cli("inspect", file).stdout, stdin.stdout)
            self.assertEqual(file.read_bytes(), result.stdout)

    def test_conservation_on_creation(self):
        for field in range(2, len(ROW)):
            row = ROW.copy()
            row[field] = "7"
            result = cli("create", *row)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")

    def test_untrusted_document(self):
        valid = cli("create", *ROW).stdout
        for bad in (valid.replace(b"12", token) for token in
                    (b"true", b"12.0", b"NaN", b"-1", b"9007199254740992", b'"12"', b"11")):
            self.reject(bad)
        for bad in (valid.replace(b"Tiles", b"Tiles\\n"),
                    valid.replace(b"Tiles", b"Tiles "),
                    valid.replace(b"/v1", b"/v2"),
                    valid.replace(b'"used":', b'"used": 4, "used":'),
                    valid.replace(b'"raw":', b'"extra":'),
                    b'{"rows": [], "schema": "finalverse.stock-summary/v1"}',
                    b" " * 131073, b"[" * 2000, b"\xff"):
            self.reject(bad)

    def test_duplicate_material(self):
        self.assertNotEqual(cli("create", *ROW, "--row", "TILES", *ROW[2:]).returncode, 0)

    def reject(self, data):
        result = cli("inspect", "-", data=data)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(b"Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
