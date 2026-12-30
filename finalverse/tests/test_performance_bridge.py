# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""In-memory fixture. No character assets or external dependencies required."""

import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "character_foundry"))
import performance_bridge as bridge


def fixture():
    buf = bytearray()
    doc = dict(
        asset=dict(
            generator="KINETIQ Connect", version="2.0", extras=dict(source="synthetic")
        ),
        nodes=[
            dict(
                name=f"joint{i}",
                translation=[0, 0, 0],
                children=[i + 1] if i < 87 else [],
            )
            for i in range(88)
        ]
        + [dict(skin=0, mesh=0)],
        images=[],
        meshes=[],
        accessors=[],
        bufferViews=[],
        animations=[{}],
    )

    def add(kind, count, spec, row):
        data = struct.pack("<" + spec, *row) * count
        doc["accessors"].append(
            dict(
                bufferView=len(doc["bufferViews"]),
                count=count,
                type=kind,
                componentType=5121 if "B" in spec else 5126,
            )
        )
        doc["bufferViews"].append(
            dict(buffer=0, byteOffset=len(buf), byteLength=len(data))
        )
        buf.extend(data)
        return len(doc["accessors"]) - 1

    props = dict(
        POSITION=add("VEC3", 1, "3f", [0] * 3), TEXCOORD_0=add("VEC2", 1, "2f", [0, 0])
    )
    for i in range(2):
        props[f"JOINTS_{i}"] = add("VEC4", 1, "4B", [4 * i + k for k in range(4)])
        props[f"WEIGHTS_{i}"] = add("VEC4", 1, "4f", [0.125] * 4)
    doc["meshes"] = [
        dict(
            extras=dict(targetNames=bridge.CONTROLS[:]),
            primitives=[dict(attributes=props, targets=[dict(POSITION=0)] * 5)],
        )
    ]
    doc["skins"] = [
        dict(
            joints=list(range(88)),
            inverseBindMatrices=add(
                "MAT4", 88, "16f", [float(k % 5 == 0) for k in range(16)]
            ),
        )
    ]
    doc["buffers"] = [dict(byteLength=len(buf))]
    return doc, buf


def pack(doc, buf):
    js = json.dumps(doc).encode()
    js += b" " * (-len(js) % 4)
    return (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(buf) + len(js), len(js), b"JSON")
        + js
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )


class Tests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.src = Path(td.name) / "source.glb"
        self.doc, self.buf = fixture()
        self.seal()

    def seal(self):
        data = pack(self.doc, self.buf)
        self.src.write_bytes(data)
        self.pin = hashlib.sha256(data).hexdigest()

    def reject(self):
        self.seal()
        with self.assertRaises(ValueError):
            bridge.inspect_master(self.src, self.pin)

    def test_bind(self):
        self.assertEqual(bridge.inspect_master(self.src, self.pin)["secondary"], 1)
        self.doc["nodes"][4]["translation"][1] = 0.1
        self.reject()

    def test_immutability(self):
        with self.assertRaises(ValueError):
            bridge.inspect_master(self.src, "stale")
        self.doc["buffers"][0]["uri"] = "external.bin"
        self.reject()

    def test_names(self):
        self.doc["meshes"][0]["extras"]["targetNames"].reverse()
        self.reject()

    def test_weights(self):
        self.buf[self.doc["bufferViews"][4]["byteOffset"]] = 255
        self.reject()

    def test_remap(self):
        d = self.doc
        d["skins"][0]["joints"].reverse()
        d["animations"] = [
            dict(
                channels=[dict(target=dict(node=n, path=path), sampler=0)],
                samplers=[{}],
            )
            for n, path in [(2, "rotation"), (88, "weights")]
        ]
        start = d["bufferViews"][4]["byteOffset"]
        self.buf[start : start + 4] = bytes(4)
        new = bridge.restore_tracks(self.src, self.pin, pack(d, self.buf))
        size = struct.unpack_from("<I", new, 12)[0]
        joined = json.loads(new[20 : 20 + size])["animations"]
        self.assertEqual(len(joined), 1)
        self.assertEqual(joined[0]["channels"][1]["sampler"], 1)
        self.assertEqual(
            new[28 + size + start : 32 + size + start], bytes([83, 82, 81, 80])
        )
        with self.assertRaises(ValueError):
            d["animations"].append(d["animations"][0])
            bridge.restore_tracks(self.src, self.pin, pack(d, self.buf))

    def test_different_uv(self):
        self.buf[12] = 1
        with self.assertRaisesRegex(ValueError, "seams"):
            bridge.restore_tracks(self.src, self.pin, pack(self.doc, self.buf))


if __name__ == "__main__":
    unittest.main()
