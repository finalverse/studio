# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
import unittest, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reed import compile_frame


class TestReed(unittest.TestCase):
    def setUp(self):
        self.design = dict(schema="reed/1", west=320, east=195, rise=60)

    def test_shape(self):
        c = compile_frame(self.design)
        self.assertEqual(c["cut_mm"], 1270)
        self.assertEqual(len(c["parts"]), 13)
        self.assertFalse(c["review"]["publication_authorized"])
        self.assertEqual(c["review"]["operation_count"], 27)
        self.assertEqual(c, compile_frame(dict(reversed(list(self.design.items())))))
        self.assertNotEqual(
            c["review"]["digest"],
            compile_frame(dict(self.design, west=196))["review"]["digest"],
        )

    def test_closed(self):
        for extra in (
            dict(west=0),
            dict(east=True),
            dict(rise=90.1),
            dict(shell="x"),
            dict(west=405, east=405, rise=170),
        ):
            with self.assertRaises(ValueError):
                compile_frame(dict(self.design, **extra))


if __name__ == "__main__":
    unittest.main()
