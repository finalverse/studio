# SPDX-License-Identifier: GPL-2.0-or-later
"""Compile a reviewed landing into a metric Studio master. No authority to install."""

from pathlib import Path
import json, sys, hashlib


def resolve(data):
    if (
        set(data) != {"schema", "widths", "order", "revision"}
        or data["schema"] != "landing/1"
    ):
        raise ValueError("drawing")
    west, east = data["widths"]
    if any(type(v) != int or not 540 <= v <= 1500 for v in (west, east)):
        raise ValueError("width")
    if type(data["revision"]) != int or data["revision"] < 0:
        raise ValueError("revision")
    order = data["order"]
    if order not in ("", "1", "3", "12", "13", "34", "123", "134"):
        raise ValueError("unsupported")
    parts = []
    for c in order:
        bay, j = divmod(int(c) - 1, 2)
        parts.append(
            dict(
                slot=int(c),
                depends=int(c) - 1 if j else None,
                center_mm=[8000 + 4000 * bay, 9910 - 180 * j, 60],
                size_mm=[2400, 180, 120],
            )
        )
    request = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    return dict(
        input=data,
        frame="local XYZ millimetres, Z up",
        parts=parts,
        kits=len(parts),
        digest=hashlib.sha256(request).hexdigest(),
    )


def author(drawing, dest):
    import bpy

    dest = Path(dest)
    if dest.exists():
        raise FileExistsError(dest)
    plan = resolve(drawing)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene["input_sha256"] = plan["digest"]
    palette = {}

    def timber(name, xyz, size, color):
        bpy.ops.mesh.primitive_cube_add(size=1, location=[v / 1000 for v in xyz])
        obj = bpy.context.object
        obj.name = name
        obj.dimensions = [v / 1000 for v in size]
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if color not in palette:
            m = bpy.data.materials.new(name)
            m.diffuse_color = (*color, 1)
            palette[color] = m
        obj.data.materials.append(palette[color])
        edge = obj.modifiers.new("Rounded ends", "BEVEL")
        edge.width = 0.004
        edge.segments = 3
        return obj

    for i, width in enumerate(drawing["widths"]):
        x = 8000 + i * 4000
        for j in range(12):
            timber(
                "Existing walk",
                (x - 1100 + 200 * j, 10000 + width / 2, 60),
                (196, width, 120),
                (0.35 + 0.02 * (j % 3), 0.19, 0.08),
            )
        for dx in (-1040, 1040):
            timber(
                "Bearing",
                (x + dx, 9820 + width / 2, -60),
                (130, 360 + width, 120),
                (0.15, 0.09, 0.05),
            )
    for x, w in [(5600, 2400), (10000, 1600), (14400, 2400)]:
        timber("Approach", (x, 11200, 60), (w, 3200, 120), (0.25, 0.15, 0.08))
    for p in plan["parts"]:
        obj = timber(
            "Edge " + str(p["slot"]), p["center_mm"], p["size_mm"], (0.88, 0.43, 0.12)
        )
        obj["slot"] = p["slot"]
        obj["input_sha256"] = plan["digest"]
        for dx in (-1040, 1040):
            timber(
                "Fixing",
                (p["center_mm"][0] + dx, p["center_mm"][1], 122),
                (66, 174, 4),
                (0.14, 0.18, 0.15),
            )
    bpy.ops.object.select_all(action="DESELECT")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_location = (10, 10.5, 0)
                view.region_3d.view_distance = 10
                view.shading.color_type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    dest.with_suffix(".json").write_text(json.dumps(plan, indent=2))


if __name__ == "__main__":
    source, out = sys.argv[sys.argv.index("--") + 1 :]
    author(json.loads(Path(source).read_bytes()), out)
