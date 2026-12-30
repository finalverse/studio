# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_macos import verify


class BuildInputs(unittest.TestCase):
    def test_requires_real_matching_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            item = {"name": "test.a", "size": 4, "oid": hashlib.sha256(b"data").hexdigest()}
            path = root / item["name"]
            with self.assertRaisesRegex(ValueError, "missing"):
                verify(root, [item])
            for content in (b"version https://git-lfs.github.com/spec/v1", b"oops"):
                path.write_bytes(content)
                with self.assertRaisesRegex(ValueError, "mismatched"):
                    verify(root, [item])
            path.write_bytes(b"data")
            self.assertEqual(verify(root, [item]), 1)
            with self.assertRaisesRegex(ValueError, "No LFS metadata"):
                verify(root, [])
