# SPDX-License-Identifier: GPL-2.0-or-later
from copy import deepcopy
import unittest

from finalverse.invention.crossing_quay import CAPACITY, LUGGAGE, bounds, inspect, resolve

DRAWING = {
    "schema": "crossing-quay/1",
    "revision": 1,
    "boat": {"length": 5600, "beam": 1760},
    "aboard": ["bench", "pot", "pot"],
    "gangway": 960,
    "room": {"seats": 3, "stove": True},
    "luggage": ["satchel", "trunk", "tool roll"],
    "lamps": 2,
}


class Quay(unittest.TestCase):
    def test_four_groups_and_a_stable_digest(self):
        a, b = resolve(DRAWING), resolve(deepcopy(DRAWING))
        self.assertEqual(a, b)
        self.assertEqual({p["group"] for p in a["parts"]}, {"Quay", "Boat", "Waiting room", "Luggage"})
        self.assertEqual(a["status"], "review only")
        self.assertNotEqual(a["digest"], resolve(DRAWING | {"revision": 2})["digest"])

    def test_every_size_in_range_stands_up(self):
        for length in (4800, 5600, 7200):
            for beam in (1500, 2200):
                for aboard in ([], ["bench", "bench"], ["pot"] * 4, ["bench", "pot", "pot"]):
                    for lamps in (1, 2, 3):
                        resolve(DRAWING | {"boat": {"length": length, "beam": beam}, "aboard": aboard, "lamps": lamps, "luggage": list(LUGGAGE)})

    def test_the_boat_holds_four_units(self):
        self.assertEqual(resolve(DRAWING)["units"], CAPACITY)
        with self.assertRaises(ValueError):
            resolve(DRAWING | {"aboard": ["bench", "bench", "pot"]})

    def test_no_place_for_a_resident(self):
        for change in ({"owner": "Somebody"}, {"luggage": ["a letter from Somebody"]}, {"schema": "crossing-quay/2"}, {"gangway": 700}, {"lamps": True}):
            with self.assertRaises(ValueError):
                resolve(DRAWING | change)
        with self.assertRaises(ValueError):
            resolve(DRAWING | {"room": {"seats": 3, "stove": True, "guest": 1}})

    def test_floating_sinking_and_blocking_are_refused(self):
        for name, axis, by, words in (("Trunk", 2, 40, "nothing"), ("Table", 0, -1000, "blocks|runs"), ("Pot", 2, -60, "runs")):
            parts = resolve(DRAWING)["parts"]
            next(p for p in parts if p["name"] == name)["center_mm"][axis] += by
            if name == "Table":
                next(p for p in parts if p["name"] == name)["center_mm"][:2] = [-350, 1500]
            with self.assertRaisesRegex(ValueError, words):
                inspect(parts)

    def test_pots_stand_on_their_cradles(self):
        parts = resolve(DRAWING)["parts"]
        cradle = next(p for p in parts if p["name"] == "Pot cradle")
        pot = next(p for p in parts if p["name"] == "Pot")
        self.assertEqual(bounds(cradle)[2][1], bounds(pot)[2][0])


if __name__ == "__main__":
    unittest.main()
