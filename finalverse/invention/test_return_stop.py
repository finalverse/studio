# SPDX-License-Identifier: GPL-2.0-or-later
from finalverse.invention.return_stop import assembly
from finalverse.invention.apron import resolve
import pytest


def test_seat():
    p = resolve(
        {"schema": "landing/1", "order": "13", "revision": 1, "widths": [680, 710]}
    )
    parts = assembly(p)
    assert len(parts) == 18
    assert min(x["center"][2] - x["extent"][2] / 2 for x in parts) == 120
    assert all(
        x["center"][2] + x["extent"][2] / 2 == 900 for x in parts if x["kind"] == "top"
    )
    p["parts"][0]["center_mm"][0] = 8
    with pytest.raises(ValueError):
        assembly(p)
