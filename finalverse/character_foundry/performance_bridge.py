# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Isolated authoring route for a locally trusted Connect performer.

Do not use for arbitrary uploads. The caller pins the original private master.
No changes to the small-rig automation, publication or collision profiles.
"""

from hashlib import sha256
import json
import math
from pathlib import Path
import struct

CONTROLS = ["Smile", "Blink", "Jaw", "Brows", "Round"]
PROFILE = "finalverse.connect-master/1"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def inspect_master(path, expected):
    """Reject lossy source substitutions before entering the Studio importer."""
    with Path(path).open("rb") as f:
        data = f.read(32 * 1024 * 1024 + 1)
    require(
        32 <= len(data) <= 32 * 1024 * 1024 and sha256(data).hexdigest() == expected,
        "Master digest or budget",
    )
    magic, version, length, count, kind = struct.unpack_from("<4sIII4s", data)
    require(
        (magic, version, length, kind) == (b"glTF", 2, len(data), b"JSON")
        and count <= 1_048_576
        and count + 28 <= length,
        "Expected binary glTF",
    )
    doc = json.loads(data[20 : 20 + count])
    n, kind = struct.unpack_from("<I4s", data, 20 + count)
    buf = memoryview(data)[28 + count :]
    require(
        kind == b"BIN\0"
        and n == len(buf)
        and len(doc["buffers"]) == 1
        and doc["buffers"][0].get("byteLength") in range(n - 3, n + 1),
        "Invalid buffer",
    )
    require(
        doc["asset"]["generator"] == "KINETIQ Connect"
        and doc["asset"]["extras"]["source"] == "synthetic",
        "Only synthetic masters",
    )
    require(
        not doc.get("extensionsUsed")
        and not any("uri" in d for d in doc["buffers"] + doc["images"]),
        "External or extended data",
    )
    require(
        len(doc["skins"]) == len(doc["meshes"]) == len(doc["animations"]) == 1
        and len(doc["nodes"]) == 89,
        "Unexpected master layout",
    )
    skin = doc["skins"][0]
    require(
        skin["joints"] == list(range(88)) and doc["nodes"][88]["skin"] == 0,
        "Need all 88 joints",
    )
    names = [j["name"] for j in doc["nodes"][:88]]
    require(len(set(names)) == 88, "Joint identifier collision")
    mesh = doc["meshes"][0]
    require(
        len(mesh["primitives"]) == 1 and mesh["extras"]["targetNames"] == CONTROLS,
        "Expression binding",
    )
    prim = mesh["primitives"][0]
    require(len(prim["targets"]) == 5, "Morph count")
    a = prim["attributes"]

    def packed(index, kind, component, channels, number=None):
        require(
            type(index) is int and 0 <= index < len(doc["accessors"]),
            "Invalid accessor",
        )
        entry = doc["accessors"][index]
        i = entry["bufferView"]
        require(type(i) is int and 0 <= i < len(doc["bufferViews"]), "Invalid view")
        view = doc["bufferViews"][i]
        size = entry["count"]
        require(
            type(size) is int
            and 0 < size <= 100_000
            and (number is None or number == size),
            "Mismatched rows",
        )
        require(
            view["buffer"] == 0
            and entry["type"] == kind
            and entry["componentType"] == component
            and not any(k in entry for k in ("sparse", "normalized"))
            and "byteStride" not in view,
            "Non-packed channel",
        )
        offset = view.get("byteOffset", 0)
        start = entry.get("byteOffset", 0)
        fmt = "<" + str(channels) + {5121: "B", 5126: "f"}[component]
        stop = start + size * struct.calcsize(fmt)
        require(
            min(offset, start) >= 0 and stop <= view["byteLength"] <= len(buf) - offset,
            "Bad channel span",
        )
        return struct.iter_unpack(fmt, buf[offset + start : offset + stop])

    points = packed(a["POSITION"], "VEC3", 5126, 3)
    total = sum(1 for v in points if all(map(math.isfinite, v)))
    require(total == doc["accessors"][a["POSITION"]]["count"], "Invalid coordinate")
    joints = [packed(a["JOINTS_" + i], "VEC4", 5121, 4, total) for i in "01"]
    weights = [packed(a["WEIGHTS_" + i], "VEC4", 5126, 4, total) for i in "01"]
    secondary = 0
    for j, k, s, t in zip(*joints, *weights):
        require(
            max(j + k) < 88 and min(s + t) >= 0 and abs(sum(s + t) - 1) < 1e-5,
            "Invalid skin influence",
        )
        secondary += sum(t) > 0
    require(secondary > 0, "Empty second weight set")
    positions = [None] * 88
    positions[0] = [0.0] * 3
    inverse = packed(skin["inverseBindMatrices"], "MAT4", 5126, 16, 88)
    for i, m in enumerate(inverse):
        node = doc["nodes"][i]
        require(
            positions[i] is not None
            and not any(x in node for x in ("matrix", "rotation", "scale")),
            "Non-translation rest transform",
        )
        here = [x + y for x, y in zip(positions[i], node["translation"], strict=True)]
        for child in node.get("children", []):
            require(
                i < child < 88 and positions[child] is None, "Ambiguous joint parent"
            )
            positions[child] = here
        matrix = [float(k % 5 == 0) for k in range(16)]
        matrix[12:15] = [-x for x in here]
        require(all(abs(x - y) < 1e-5 for x, y in zip(matrix, m)), "Bind mismatch")
    for target in prim["targets"]:
        require(
            all(
                math.isfinite(x)
                for v in packed(target["POSITION"], "VEC3", 5126, 3, total)
                for x in v
            ),
            "Nonfinite morph",
        )
    return dict(
        schema=PROFILE,
        source=expected,
        joints=names,
        vertices=total,
        secondary=secondary,
        controls=CONTROLS,
    )


def check_import(record, rig, mesh):
    """Verify a reopened Studio document against the source representation."""
    require(
        record["schema"] == PROFILE
        and sorted(b.name for b in rig.data.bones) == sorted(record["joints"]),
        "Lost bones",
    )
    require(
        [k.name for k in mesh.data.shape_keys.key_blocks][1:] == record["controls"],
        "Lost face controls",
    )
    require(len(mesh.data.vertices) == record["vertices"], "Changed vertex count")
    require(
        sum(sum(g.weight > 0 for g in v.groups) > 4 for v in mesh.data.vertices)
        == record["secondary"],
        "Dropped secondary influences",
    )


def elbow(shoulder, wrist, guide, upper, lower):
    """Two-link reach at constant bone lengths. Guide selects the bend plane."""
    from mathutils import Vector

    origin = Vector(shoulder)
    delta = Vector(wrist) - origin
    d = delta.length
    require(
        abs(upper - lower) < d < upper + lower and min(upper, lower) > 0, "Out of reach"
    )
    axis = delta / d
    pole = Vector(guide)
    pole -= axis * pole.dot(axis)
    require(pole.length > 1e-6, "Ambiguous bend plane")
    x = (upper**2 - lower**2 + d**2) / (2 * d)
    return origin + axis * x + pole.normalized() * math.sqrt(max(0, upper**2 - x**2))


def restore_tracks(original, expected, studio_bytes):
    """Rejoin synchronized scene tracks and restore source weight sets.

    Studio can prune tiny influences even with export_all_influences. Rebind
    against the unique unmodified UV and its bind coordinates. Only for our
    trusted, single-mesh, packed Studio export. No guessed vertex matches.
    """
    rec = inspect_master(original, expected)

    def split(raw):
        require(
            len(raw) <= 32 * 1024**2
            and struct.unpack_from("<4sII", raw) == (b"glTF", 2, len(raw)),
            "Unexpected file",
        )
        size = struct.unpack_from("<I", raw, 12)[0]
        doc = json.loads(raw[20 : 20 + size])
        blob = bytearray(raw[28 + size :])
        require(
            struct.unpack_from("<I4s", raw, 20 + size) == (len(blob), b"BIN\0"),
            "Unexpected data",
        )
        return doc, blob

    raw = Path(original).read_bytes()
    require(sha256(raw).hexdigest() == expected, "Input changed")
    src, source = split(raw)
    dst, blob = split(studio_bytes)
    require(
        len(dst["meshes"]) == len(dst["skins"]) == len(dst["buffers"]) == 1,
        "Expected one Studio body",
    )
    require(
        not any("uri" in v for v in dst["buffers"] + dst["images"]), "External data"
    )
    mesh = dst["meshes"][0]
    require(
        mesh["extras"]["targetNames"] == rec["controls"]
        and len(mesh["primitives"]) == 1,
        "Morph layout changed",
    )
    names = [dst["nodes"][i]["name"] for i in dst["skins"][0]["joints"]]
    require(sorted(names) == sorted(rec["joints"]), "Joint inventory changed")
    translate = bytes.maketrans(
        bytes(range(88)), bytes(names.index(n) for n in rec["joints"])
    )

    def channel(doc, buf, key, count, typ, component, width):
        a = doc["accessors"][doc["meshes"][0]["primitives"][0]["attributes"][key]]
        v = doc["bufferViews"][a["bufferView"]]
        require(
            a["count"] == count
            and a["type"] == typ
            and a["componentType"] == component
            and v["buffer"] == 0
            and "byteStride" not in v
            and "sparse" not in a
            and "normalized" not in a,
            "Unsupported layout",
        )
        start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        require(
            start >= 0
            and start + count * width <= len(buf)
            and a.get("byteOffset", 0) + count * width <= v["byteLength"],
            "Invalid layout",
        )
        return memoryview(buf)[start : start + count * width]

    def pair(key, typ, component, width):
        return tuple(
            channel(d, b, key, rec["vertices"], typ, component, width)
            for d, b in ((src, source), (dst, blob))
        )

    uv, other = pair("TEXCOORD_0", "VEC2", 5126, 8)
    p, q = pair("POSITION", "VEC3", 5126, 12)
    require(
        uv == other and len(set(struct.iter_unpack("<ff", uv))) == rec["vertices"],
        "Changed vertex order or seams",
    )
    require(
        all(
            abs(a - b) < 1e-6
            for (a,), (b,) in zip(
                struct.iter_unpack("<f", p), struct.iter_unpack("<f", q)
            )
        ),
        "Changed rest coordinates",
    )
    for i in "01":
        joints, out = pair("JOINTS_" + i, "VEC4", 5121, 4)
        weights, values = pair("WEIGHTS_" + i, "VEC4", 5126, 16)
        out[:] = bytes(joints).translate(translate)
        values[:] = weights
    animation = dict(name="Studio performance", channels=[], samplers=[])
    used = set()
    for clip in dst["animations"]:
        base = len(animation["samplers"])
        for chan in clip["channels"]:
            key = (chan["target"]["node"], chan["target"]["path"])
            require(
                key not in used and 0 <= chan["sampler"] < len(clip["samplers"]),
                "Conflicting animation tracks",
            )
            used.add(key)
            chan["sampler"] += base
            animation["channels"].append(chan)
        animation["samplers"].extend(clip["samplers"])
    require(
        sum(path == "weights" for _, path in used) == 1
        and any(path == "rotation" for _, path in used),
        "Incomplete animation",
    )
    dst["animations"] = [animation]
    encoded = json.dumps(dst, separators=(",", ":"), allow_nan=False).encode()
    encoded += b" " * (-len(encoded) % 4)
    return (
        struct.pack(
            "<4sIII4s", b"glTF", 2, 28 + len(encoded) + len(blob), len(encoded), b"JSON"
        )
        + encoded
        + struct.pack("<I4s", len(blob), b"BIN\0")
        + blob
    )
