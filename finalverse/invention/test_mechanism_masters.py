# SPDX-License-Identifier: GPL-2.0-or-later
import unittest

from finalverse.invention.mechanism_masters import CLASSES, MASTERS, SCENES, clear_of, fits, resolve


class Masters(unittest.TestCase):
    def test_every_master_has_a_class_and_a_measured_size_within_its_limits(self):
        data = resolve()
        self.assertEqual(len(data["masters"]), len(MASTERS))
        for m in data["masters"]:
            self.assertIn(m["class"], CLASSES)
            self.assertEqual(m["class_index"], CLASSES.index(m["class"]))
            self.assertTrue(fits(m["kind"], m["size_mm"]), m)
        self.assertEqual({m["class"] for m in data["masters"]}, set(CLASSES))

    def test_the_digest_is_stable_and_changes_with_any_measurement(self):
        a, b = resolve(), resolve()
        self.assertEqual(a["digest"], b["digest"])
        saved = MASTERS["crank"]
        try:
            MASTERS["crank"] = (saved[0], (420, 30, 30), saved[2], saved[3], saved[4])
            self.assertNotEqual(resolve()["digest"], a["digest"])
        finally:
            MASTERS["crank"] = saved

    def test_a_part_outside_the_measured_limits_does_not_fit(self):
        self.assertTrue(fits("crank", (400, 30, 30)))
        self.assertFalse(fits("crank", (900, 30, 30)))
        self.assertFalse(fits("rope", (20, 20000, 20)))
        self.assertFalse(fits("person", (1700, 400, 300)))

    def test_both_scenes_stand_on_masters_only_and_carry_nothing_of_anyone(self):
        data = resolve()
        self.assertEqual(set(data["scenes"]), {"bench", "workshop"})
        for name, sc in data["scenes"].items():
            self.assertGreaterEqual(len(sc["objects"]), 8, name)
            for o in sc["objects"]:
                self.assertIn(o["master"], MASTERS)
        text = str({k: v for k, v in data.items() if k != "status"})
        for word in ("landing/", "northlight/", '"author"', "'author'", "resident", "seed", "record", "lineage"):
            self.assertNotIn(word, text, word)
        self.assertEqual(data["status"], "authoring stock; no resident, no study, no drawing")

    def test_the_operator_box_is_the_kernels_keep_out(self):
        objs = resolve()["scenes"]["workshop"]["objects"]
        self.assertEqual(clear_of(objs, (0, 0, 720)), ["crank"])          # the crank is what a body at 720 mm holds
        self.assertIn("drum", clear_of(objs, (0, 0, 300)))                 # a body in the drum's sweep
        self.assertEqual(clear_of(objs, (0, 0, 3000)), [])                 # well clear of everything

    def test_build_is_only_for_studio(self):
        from finalverse.invention import mechanism_masters
        self.assertTrue(callable(mechanism_masters.build))
        with self.assertRaises(AttributeError):
            mechanism_masters.build(object(), "bench")


if __name__ == "__main__":
    unittest.main()
