# SPDX-License-Identifier: GPL-2.0-or-later
"""Build an inspectable timber return stop over a pinned Studio landing."""

import json
from pathlib import Path
import sys


def assembly(plan):
    if plan.get("frame") != "local XYZ millimetres, Z up" or [
        p["slot"] for p in plan["parts"]
    ] != [1, 3]:
        raise ValueError("unsupported apron")
    for p in plan["parts"]:
        x = 8000 if p["slot"] == 1 else 12000
        if p["center_mm"] != [x, 9910, 60] or p["size_mm"] != [2400, 180, 120]:
            raise ValueError("anchor changed")
    pieces = []

    def put(kind, x, y, z, a, b, c, finish):
        pieces.append(
            dict(kind=kind, center=[x, y, z], extent=[a, b, c], finish=finish)
        )

    for side in (-1, 1):
        for y in (10100, 10420):
            put("leg", 10000 + side * 320, y, 490, 70, 65, 740, "ash")
            put("foot", 10000 + side * 320, y, 145, 84, 80, 50, "bronze")
        put("brace", 10000 + side * 320, 10260, 358, 58, 345, 64, "oak")
        put("lip", 10000 + side * 409, 10260, 924, 22, 490, 86, "bronze")
    put("rail", 10000, 10260, 370, 640, 44, 56, "oak")
    for i in range(5):
        put("top", 10000, 10060 + i * 100, 880, 800, 96, 40, "ash" if i % 2 else "oak")
    return pieces


def stage(path, dest):
    import bpy

    if dest.exists() or dest.with_suffix(".json").exists() or path.suffix != ".blend":
        raise ValueError("choose a fresh destination")
    plan = json.loads(path.with_suffix(".json").read_bytes())
    parts = assembly(plan)
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    if scene.get("input_sha256") != plan["digest"]:
        raise ValueError("landing mismatch")
    group = bpy.data.collections.new("Return stop • editable")
    scene.collection.children.link(group)
    colors = {
        "oak": (0.25, 0.093, 0.035),
        "ash": (0.56, 0.28, 0.11),
        "bronze": (0.29, 0.14, 0.043),
    }
    materials = {}
    for name, c in colors.items():
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*c, 1)
        m.metallic = 0.78 if name == "bronze" else 0.0
        m.roughness = 0.31 if name == "bronze" else 0.49
        materials[name] = m
    for p in parts:
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=tuple(v / 1000 for v in p["center"])
        )
        obj = bpy.context.object
        obj.name = "Return " + p["kind"]
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        group.objects.link(obj)
        obj.dimensions = tuple(v / 1000 for v in p["extent"])
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        edge = obj.modifiers.new("Soft edges", "BEVEL")
        edge.width = 0.003
        edge.segments = 3
        obj.data.materials.append(materials[p["finish"]])
    scene["stop_status"] = "review only"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    dest.with_suffix(".json").write_text(
        json.dumps(
            {"frame": plan["frame"], "base": plan["digest"], "pieces": parts}, indent=2
        )
    )


if __name__ == "__main__":
    a, b = sys.argv[sys.argv.index("--") + 1 :]
    stage(Path(a).resolve(), Path(b).resolve())
