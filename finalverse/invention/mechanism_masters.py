# SPDX-License-Identifier: GPL-2.0-or-later
"""Part masters for the mechanism bench (GENESIS XII, Core ADR 0013), and the bench and the
workshop as editable scenes.

Every master is a part class of the mechanism grammar with measured dimensions in
millimetres: the sizes a kernel drawing may give a part of that kind, and the size the
master is modelled at. Masters are authoring stock. They carry no resident, no study and no
drawing: a drawing is a resident's act in a workshop's books, and those books never enter
Studio.

    resolve()                    the masters and both scenes as plain data, with a digest
    build(bpy, scene="bench")    the editable scene in an open Studio document

`build` needs Studio's Python (``bpy``); everything else runs anywhere.
"""
from __future__ import annotations

import hashlib
import json

SCHEMA = "mechanism-masters/1"
CLASSES = ("structure", "motion", "tension", "energy", "control", "interface")

# kind: (class, modelled size mm (x y z), least size mm, greatest size mm, how it is drawn)
MASTERS = {
    "base": ("structure", (1200, 100, 800), (300, 40, 300), (4000, 400, 4000), "box"),
    "post": ("structure", (100, 1000, 100), (60, 300, 60), (300, 3000, 300), "box"),
    "beam": ("structure", (1200, 100, 100), (300, 40, 40), (4000, 400, 400), "box"),
    "axle": ("motion", (60, 60, 900), (20, 20, 100), (200, 200, 3000), "cylinder_z"),
    "drum": ("motion", (200, 200, 400), (80, 80, 100), (800, 800, 2000), "cylinder_z"),
    "lever": ("motion", (2400, 60, 60), (300, 20, 20), (4000, 200, 200), "box"),
    "gear": ("motion", (300, 300, 30), (60, 60, 10), (1200, 1200, 120), "cylinder_z"),
    "pulley": ("motion", (200, 200, 40), (60, 60, 10), (800, 800, 160), "cylinder_z"),
    "wheel": ("motion", (1200, 1200, 200), (300, 300, 40), (3000, 3000, 800), "cylinder_z"),
    "rope": ("tension", (20, 2200, 20), (8, 200, 8), (40, 8000, 40), "cylinder_y"),
    "flywheel": ("energy", (600, 600, 60), (200, 200, 20), (2000, 2000, 300), "cylinder_z"),
    "spring": ("energy", (80, 300, 80), (20, 60, 20), (300, 1200, 300), "cylinder_y"),
    "pawl": ("control", (80, 40, 30), (30, 15, 10), (300, 150, 100), "box"),
    "brake": ("control", (200, 60, 60), (60, 20, 20), (800, 240, 240), "box"),
    "stop": ("control", (60, 60, 60), (20, 20, 20), (240, 240, 240), "box"),
    "crank": ("interface", (400, 30, 30), (150, 15, 15), (600, 60, 60), "box"),
    "handle": ("interface", (300, 40, 40), (100, 20, 20), (600, 80, 80), "box"),
    "rope_end": ("interface", (250, 16, 16), (100, 8, 8), (400, 40, 40), "cylinder_x"),
    "treadle": ("interface", (300, 40, 500), (150, 20, 200), (600, 80, 900), "box"),
    "hook": ("interface", (80, 120, 30), (30, 40, 10), (240, 400, 120), "box"),
    "sled": ("interface", (1200, 300, 800), (400, 100, 300), (3000, 800, 2000), "box"),
}

# the two editable scenes: what stands where on an empty floor, in millimetres, y up
SCENES = {
    "bench": {
        "floor_mm": (6000, 4000),
        "objects": [
            ("bench_top", "beam", (0, 900, 0), (2400, 80, 800)),
            ("bench_leg_1", "post", (-1100, 430, -300), (80, 860, 80)),
            ("bench_leg_2", "post", (1100, 430, -300), (80, 860, 80)),
            ("bench_leg_3", "post", (-1100, 430, 300), (80, 860, 80)),
            ("bench_leg_4", "post", (1100, 430, 300), (80, 860, 80)),
            ("drawing_board", "beam", (0, 1700, -1900), (1200, 900, 30)),
            ("stock_posts", "post", (-2400, 500, 1200), (100, 1000, 100)),
            ("stock_drum", "drum", (-2000, 100, 1200), (200, 200, 400)),
            ("stock_rope", "rope", (-1600, 1100, 1200), (20, 2200, 20)),
            ("stock_crank", "crank", (-1200, 15, 1200), (400, 30, 30)),
        ],
    },
    "workshop": {
        "floor_mm": (12000, 9000),
        "objects": [
            ("ground", "base", (0, 50, 0), (1200, 100, 800)),
            ("post_left", "post", (-400, 600, 0), (100, 1000, 100)),
            ("post_right", "post", (400, 600, 0), (100, 1000, 100)),
            ("axle", "axle", (0, 1100, 0), (60, 60, 900)),
            ("drum", "drum", (0, 1100, 0), (200, 200, 400)),
            ("crank", "crank", (0, 1100, 520), (400, 30, 30)),
            ("pawl", "pawl", (140, 1100, 0), (80, 40, 30)),
            ("operator_box", "stop", (0, 900, 720), (500, 1800, 500)),
            ("quay_rail", "beam", (0, 500, 4200), (6000, 100, 100)),
            ("stock_shelf", "beam", (-4800, 1200, 0), (100, 60, 3000)),
        ],
    },
}
OPERATOR_BOX_MM = 250   # the kernel's keep-out around a body at an interface, each side


def resolve():
    """Masters and scenes as data, checked, with a digest that changes when anything does."""
    masters = []
    for kind, (cls, size, least, greatest, draw) in MASTERS.items():
        if cls not in CLASSES or len(size) != 3 or any(b < a or b > c for a, b, c in zip(least, size, greatest)):
            raise ValueError(f"master {kind} is outside its own limits")
        masters.append({"kind": kind, "class": cls, "class_index": CLASSES.index(cls), "size_mm": list(size), "least_mm": list(least), "greatest_mm": list(greatest), "draw": draw})
    scenes = {}
    for name, sc in SCENES.items():
        objs = []
        for oname, kind, at, size in sc["objects"]:
            if kind not in MASTERS:
                raise ValueError(f"{name}.{oname}: no master {kind}")
            objs.append({"name": oname, "master": kind, "at_mm": list(at), "size_mm": list(size)})
        scenes[name] = {"floor_mm": list(sc["floor_mm"]), "objects": objs, "operator_box_mm": OPERATOR_BOX_MM}
    out = {"schema": SCHEMA, "masters": masters, "scenes": scenes, "status": "authoring stock; no resident, no study, no drawing"}
    out["digest"] = hashlib.sha256(json.dumps(out, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return out


def fits(kind, size_mm):
    """Whether a drawing's part of this kind, at this size, is within the master's measured limits."""
    if kind not in MASTERS:
        return False
    _, _, least, greatest, _ = MASTERS[kind]
    return all(a <= s <= b for a, s, b in zip(least, size_mm, greatest))


def clear_of(objects, body_at_mm):
    """Which scene objects a body standing at `body_at_mm` (x, z, feet on the floor) would be inside of,
    by the kernel's keep-out: the operator box is 250 mm each side, 0 to 1800 mm high."""
    bx, bz = body_at_mm[0], body_at_mm[2] if len(body_at_mm) == 3 else body_at_mm[1]
    inside = []
    for o in objects:
        ax, ay, az = o["at_mm"]
        sx, sy, sz = o["size_mm"]
        if o.get("master") == "stop" and o["name"] == "operator_box":
            continue
        overlap_x = abs(ax - bx) < sx / 2 + OPERATOR_BOX_MM
        overlap_z = abs(az - bz) < sz / 2 + OPERATOR_BOX_MM
        overlap_y = ay - sy / 2 < 1800 and ay + sy / 2 > 0
        if overlap_x and overlap_z and overlap_y:
            inside.append(o["name"])
    return inside


def build(bpy, scene="bench", collection="Mechanism"):
    """Make the scene in the open document: one mesh object per master use, named, sized and placed in metres
    (Studio is z-up; the bench is y-up). Returns the names made. Never writes a file."""
    data = resolve()
    sc = data["scenes"][scene]
    coll = bpy.data.collections.get(collection) or bpy.data.collections.new(collection)
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    made = []
    for o in sc["objects"]:
        draw = MASTERS[o["master"]][4]
        x, y, z = (v / 1000 for v in o["at_mm"])
        sx, sy, sz = (v / 1000 for v in o["size_mm"])
        if draw == "box":
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, z, y))
            obj = bpy.context.active_object
            obj.scale = (sx, sz, sy)
        else:
            axis = draw[-1]
            radius = {"x": sy, "y": sx, "z": sx}[axis] / 2
            depth = {"x": sx, "y": sy, "z": sz}[axis]
            bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=(x, z, y))
            obj = bpy.context.active_object
            if axis == "y":
                obj.rotation_euler = (0.0, 0.0, 0.0)          # the bench's y is Studio's z: already upright
            elif axis == "x":
                obj.rotation_euler = (0.0, 1.5707963267948966, 0.0)
            else:
                obj.rotation_euler = (1.5707963267948966, 0.0, 0.0)   # the bench's z is Studio's y
        obj.name = f"{scene}.{o['name']}"
        obj["mechanism_master"] = o["master"]
        obj["mechanism_class"] = MASTERS[o["master"]][0]
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        coll.objects.link(obj)
        made.append(obj.name)
    return made
