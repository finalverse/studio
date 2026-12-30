import unittest
from finalverse.invention.apron import resolve


class Landing(unittest.TestCase):
    def test_order(self):
        d = dict(schema="landing/1", order="123", widths=[710, 640], revision=1)
        p = resolve(d)
        self.assertEqual(p["parts"][1]["depends"], 1)
        self.assertEqual(p["parts"][1]["center_mm"], [8000, 9730, 60])
        self.assertNotEqual(p["digest"], resolve({**d, "revision": 2})["digest"])
        for k in ("2", "132", "1234", "21", "11"):
            with self.assertRaises(ValueError):
                resolve({**d, "order": k})
        for update in ({"revision": True}, {"approve": True}, {"widths": [809, 480]}):
            with self.assertRaises(ValueError):
                resolve({**d, **update})
