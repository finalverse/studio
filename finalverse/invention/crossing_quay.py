# SPDX-License-Identifier: GPL-2.0-or-later
"""Compile a small drawing into an editable quay, boat, waiting room and luggage.

A drawing holds sizes and counts from closed lists. It cannot hold a name, a
letter or anything else about a resident. Review only, no authority to install.
"""

import hashlib
import json
from pathlib import Path
import sys

KEYS = {"schema", "revision", "boat", "aboard", "gangway", "room", "luggage", "lamps"}
UNITS = {"bench": 2, "pot": 1}
CAPACITY = 4
LUGGAGE = {"satchel": (360, 140, 300), "trunk": (760, 420, 440), "tool roll": (520, 190, 190), "bedroll": (560, 260, 260)}
WALK = 900  # clear width for two people with a litter
FINISH = {
    "deck oak": ((0.28, 0.15, 0.07), 0.55, 0.0),
    "tarred pine": ((0.07, 0.045, 0.03), 0.6, 0.0),
    "painted hull": ((0.05, 0.12, 0.13), 0.38, 0.0),
    "bronze": ((0.36, 0.19, 0.07), 0.32, 0.85),
    "leather": ((0.2, 0.08, 0.03), 0.45, 0.0),
    "canvas": ((0.42, 0.36, 0.26), 0.85, 0.0),
    "iron": ((0.05, 0.05, 0.055), 0.5, 0.7),
    "stone": ((0.24, 0.23, 0.22), 0.8, 0.0),
    "lamp glass": ((1.0, 0.62, 0.25), 0.2, 0.0),
}


def whole(value, low, high, name):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(name)
    return value


def resolve(drawing):
    """Turn a drawing into parts in millimetres, or refuse it."""
    if set(drawing) != KEYS or drawing["schema"] != "crossing-quay/1":
        raise ValueError("drawing")
    whole(drawing["revision"], 0, 10**6, "revision")
    if set(drawing["boat"]) != {"length", "beam"} or set(drawing["room"]) != {"seats", "stove"}:
        raise ValueError("drawing")
    length = whole(drawing["boat"]["length"], 4800, 7200, "length")
    beam = whole(drawing["boat"]["beam"], 1500, 2200, "beam")
    gangway = whole(drawing["gangway"], WALK, 1200, "gangway")
    lamps = whole(drawing["lamps"], 1, 3, "lamps")
    seats = whole(drawing["room"]["seats"], 1, 4, "seats")
    if type(drawing["room"]["stove"]) is not bool:
        raise ValueError("stove")
    aboard, luggage = drawing["aboard"], drawing["luggage"]
    if any(a not in UNITS for a in aboard) or sum(UNITS[a] for a in aboard) > CAPACITY:
        raise ValueError("the boat takes four units")
    if any(a not in LUGGAGE for a in luggage) or len(luggage) > 4:
        raise ValueError("luggage")

    parts = []

    def put(group, name, centre, size, finish, shape="box", rests=None):
        parts.append(dict(id=len(parts), group=group, name=name, center_mm=list(centre), size_mm=list(size), finish=finish, shape=shape, rests=rests))
        return parts[-1]

    # Quay. The top of the deck is zero and the water is a metre and a bit below.
    for i in range(40):
        put("Quay", "Plank", (-3900 + 200 * i, 2100, -30), (194, 4200, 60), "deck oak", rests="bearer")
    for y in (200, 1500, 2800, 4000):
        put("Quay", "Bearer", (0, y, -150), (8000, 180, 180), "tarred pine", rests="pile")
        for x in (-3600, -1200, 1200, 3600):
            put("Quay", "Pile", (x, y, -1240), (240, 240, 2000), "tarred pine", "round", rests="bed")
    for x in (-2600, 2600):
        put("Quay", "Bollard", (x, 260, 190), (220, 220, 380), "iron", "round", rests="deck")
    for x in (-3600, 3600, 600)[:lamps]:
        put("Quay", "Lamp post", (x, 700, 1300), (90, 90, 2600), "iron", "round", rests="deck")
        put("Quay", "Lamp", (x, 700, 2760), (230, 230, 320), "lamp glass", "round", rests="post")
    # Boat, moored bow to the right. Its floor sits 420 below the quay.
    floor, side = -420, -260 - beam // 2
    put("Boat", "Hull", (0, side, floor - 170), (length, beam, 700), "painted hull", "hull", rests="water")
    boards = beam * 7 // 10 // 150
    for i in range(boards):
        put("Boat", "Floor board", (0, side - (boards - 1) * 75 + 150 * i, floor - 15), (length * 6 // 10, 144, 30), "deck oak", rests="hull")
    slots = {"bench": iter((-length // 5, length // 14)), "pot": iter((length * 21 // 100, length * 28 // 100, length * 14 // 100, length * 7 // 100))}
    for kind in sorted(aboard):
        x = next(slots[kind])
        if kind == "bench":
            for dy in (-1, 1):
                put("Boat", "Bench leg", (x, side + dy * beam // 4, floor + 190), (320, 60, 380), "tarred pine", rests="floor")
            put("Boat", "Bench", (x, side, floor + 400), (360, beam * 6 // 10, 40), "deck oak", rests="leg")
        else:
            put("Boat", "Pot cradle", (x, side, floor + 50), (300, 420, 100), "tarred pine", rests="floor")
            put("Boat", "Pot", (x, side, floor + 230), (260, 260, 260), "bronze", "round", rests="cradle")
    put("Boat", "Stern lamp post", (-length * 28 // 100, side, floor + 600), (60, 60, 1200), "iron", "round", rests="floor")
    put("Boat", "Stern lamp", (-length * 28 // 100, side, floor + 1300), (180, 180, 200), "lamp glass", "round", rests="post")
    # The gangway joins the quay to the floor of the boat between the seats.
    reach = 260 + beam // 5
    put("Quay", "Gangway", (-length // 16, 250 - (250 + reach) // 2, floor // 2 + 20), (gangway, 250 + reach, 60), "deck oak", "ramp", rests="deck and boat")
    # Waiting room, open to the water. Three stools at a table, because three listen.
    for x in (900, 3700):
        for y in (2300, 4000):
            put("Waiting room", "Post", (x, y, 1150), (120, 120, 2300), "tarred pine", rests="deck")
    put("Waiting room", "Roof", (2300, 3150, 2360), (3200, 2200, 120), "tarred pine", rests="post")
    put("Waiting room", "Back wall", (2300, 4090, 1150), (2680, 60, 2300), "deck oak", rests="deck")
    for i in range(seats):
        put("Waiting room", "Seat", (1250 + 520 * i, 3830, 225), (460, 400, 450), "deck oak", rests="deck")
    put("Waiting room", "Table", (2500, 3050, 380), (1100, 560, 760), "deck oak", rests="deck")
    for i in range(3):
        put("Waiting room", "Stool", (2140 + 360 * i, 2560, 225), (300, 300, 450), "tarred pine", "round", rests="deck")
    if drawing["room"]["stove"]:
        put("Waiting room", "Stove", (3450, 3700, 400), (380, 380, 800), "iron", "round", rests="deck")
    for i, kind in enumerate(luggage):
        a, b, c = LUGGAGE[kind]
        put("Luggage", kind.capitalize(), (-3300 + 900 * i, 3300, c // 2), (a, b, c), {"satchel": "leather", "trunk": "deck oak"}.get(kind, "canvas"), "roll" if "roll" in kind else "box", rests="deck")
    inspect(parts)
    text = json.dumps(drawing, sort_keys=True, separators=(",", ":")).encode()
    return dict(input=drawing, frame="local XYZ millimetres, Z up", units=sum(UNITS[a] for a in aboard), parts=parts, digest=hashlib.sha256(text).hexdigest(), status="review only")


def bounds(p):
    return [(c - s / 2, c + s / 2) for c, s in zip(p["center_mm"], p["size_mm"])]


def inspect(parts):
    """Nothing floats, nothing sinks into something else, and a litter can pass."""
    solid = [p for p in parts if p["shape"] not in ("hull", "ramp")]
    boxes = {p["id"]: bounds(p) for p in parts}
    for i, p in enumerate(solid):
        for q in solid[i + 1 :]:
            deep = [min(a[1], b[1]) - max(a[0], b[0]) for a, b in zip(boxes[p["id"]], boxes[q["id"]])]
            if min(deep) > 1:
                raise ValueError(f"{p['name']} runs into {q['name']}")
    for p in parts:
        if p["rests"] in ("bed", "water", "hull", "deck and boat"):
            continue
        a = boxes[p["id"]]
        under = [q for q in solid if q is not p and abs(boxes[q["id"]][2][1] - a[2][0]) <= 1 and all(min(a[k][1], boxes[q["id"]][k][1]) - max(a[k][0], boxes[q["id"]][k][0]) > 0 for k in (0, 1))]
        if not under:
            raise ValueError(f"{p['name']} rests on nothing")
    # From the waiting room to the gangway, a clear lane as wide as a litter.
    way = next(p for p in parts if p["name"] == "Gangway")
    x = way["center_mm"][0]
    lane = [(x - WALK / 2, x + WALK / 2), (0, 2200), (10, 1900)]
    for p in solid:
        if all(min(a[1], b[1]) - max(a[0], b[0]) > 0 for a, b in zip(lane, boxes[p["id"]])):
            raise ValueError(f"{p['name']} blocks the way to the boat")


def hull(bm, size):
    """Lofted stations. A plain mesh, so a builder can pull any of them."""
    length, beam, depth = (v / 1000 for v in size)
    stations, ribs = 15, 9
    rings = []
    for i in range(stations):
        t = -1 + 2 * i / (stations - 1)
        half = beam / 2 * (1 - abs(t) ** 2.6) ** 0.55 if abs(t) < 1 else 0.03
        rise = depth * (0.14 * t * t + 0.1 * max(t, 0) ** 3)
        ring = []
        for j in range(ribs):
            u = -1 + 2 * j / (ribs - 1)
            z = -depth / 2 + rise + (depth + rise * 0.6) * abs(u) ** 2.4
            ring.append(bm.verts.new((t * length / 2, half * (abs(u) ** 0.55 if u else 0) * (1 if u >= 0 else -1), z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(ribs - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))


def author(drawing, dest):
    """Write a fresh .blend with one collection for each of the four groups."""
    import math

    import bmesh
    import bpy

    dest = Path(dest)
    if dest.exists() or dest.suffix != ".blend":
        raise FileExistsError(dest)
    plan = resolve(drawing)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene["input_sha256"], scene["status"] = plan["digest"], plan["status"]
    materials, groups = {}, {}
    for name, (color, rough, metal) in FINISH.items():
        m = materials[name] = bpy.data.materials.new(name)
        m.diffuse_color, m.roughness, m.metallic = (*color, 1), rough, metal
        m.use_nodes = True
        shader = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = rough
        shader.inputs["Metallic"].default_value = metal
        if name == "lamp glass":
            shader.inputs["Emission Color"].default_value = (1.0, 0.55, 0.2, 1)
            shader.inputs["Emission Strength"].default_value = 6.0
    for p in plan["parts"]:
        if p["group"] not in groups:
            groups[p["group"]] = bpy.data.collections.new(p["group"])
            scene.collection.children.link(groups[p["group"]])
        size = [v / 1000 for v in p["size_mm"]]
        bm = bmesh.new()
        if p["shape"] == "hull":
            hull(bm, p["size_mm"])
        elif p["shape"] in ("round", "roll"):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.5, radius2=0.5, depth=1)
            if p["shape"] == "roll":
                bmesh.ops.rotate(bm, verts=bm.verts, matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "Y"))
            bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        else:
            bmesh.ops.create_cube(bm, size=1)
            bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if p["shape"] == "ramp":
            drop = 0.42
            for v in bm.verts:
                v.co.z += drop * v.co.y / size[1]
        mesh = bpy.data.meshes.new(p["name"])
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(p["name"], mesh)
        obj.location = [v / 1000 for v in p["center_mm"]]
        obj["part"], obj["input_sha256"] = p["id"], plan["digest"]
        mesh.materials.append(materials[p["finish"]])
        groups[p["group"]].objects.link(obj)
        if p["shape"] == "hull":
            skin = obj.modifiers.new("Planking", "SOLIDIFY")
            skin.thickness = 0.03
            for f in mesh.polygons:
                f.use_smooth = True
        else:
            edge = obj.modifiers.new("Soft edges", "BEVEL")
            edge.width, edge.segments, edge.limit_method = 0.006, 2, "ANGLE"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    dest.with_suffix(".json").write_text(json.dumps(plan, indent=2))
    return plan


if __name__ == "__main__":
    source, out = sys.argv[sys.argv.index("--") + 1 :]
    author(json.loads(Path(source).read_bytes()), Path(out).resolve())
