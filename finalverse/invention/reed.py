# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Compile a millimetre reed frame to a reviewable, local Studio exercise."""

from pathlib import Path
import json, sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts/modules"))
from finalverse_creation.protocol import digest, parse
from finalverse_creation.review import proposal_review


def compile_frame(raw):
    if (
        type(raw) is not dict
        or set(raw) != {"schema", "west", "east", "rise"}
        or raw["schema"] != "reed/1"
    ):
        raise ValueError("Malformed drawing")
    a, b, h = [raw[k] for k in ("west", "east", "rise")]
    if any(
        type(v) is not int or v < lo or v > hi
        for v, lo, hi in [(a, 85, 405), (b, 85, 405), (h, 25, 170)]
    ):
        raise ValueError("Coordinate outside the jig")
    cut = 2 * (a + b + 2 * h)
    if cut > 2200:
        raise ValueError("Not enough cane")
    # Base, four walls with butt joints and two inverted U-shaped rails.
    parts = [("base", 0, 0, 8, 480, 320, 16)]
    for side, s in enumerate((-1, 1)):
        parts.extend(
            [
                (f"end{side}", 232 * s, 0, 128, 16, 288, 224),
                (f"wall{side}", 0, 152 * s, 128, 480, 16, 224),
            ]
        )
        for j, x in enumerate((-a, b)):
            parts.append((f"post{side}{j}", x, 152 * s, 240 + h / 2, 14, 14, h))
        parts.append(
            (f"rail{side}", (b - a) / 2, 152 * s, 240 + h, (a + b) + 14, 14, 14)
        )
    ops = [dict(op="scene.inspect")]
    for label, x, y, z, dx, dy, dz in parts:
        ops.extend(
            [
                dict(op="object.create", ref="@" + label, name=label, primitive="cube"),
                dict(
                    op="object.transform",
                    target="@" + label,
                    location=[x / 1000, y / 1000, z / 1000],
                    scale=[dx / 2000, dy / 2000, dz / 2000],
                ),
            ]
        )
    for side, s in enumerate((-1, 1)):
        for i, (x, sgn) in enumerate(((a, -1), (b, 1))):
            if x + 7 > 240:
                # The rigid continuation of the rim supports the vertical grip.
                parts.append(
                    (
                        f"tie{side}{i}",
                        sgn * ((x + 7 + 240) / 2),
                        152 * s,
                        232,
                        x + 7 - 240,
                        16,
                        16,
                    )
                )
                if x + 7 > 240:
                    label, X, Y, Z, U, V, H = parts[-1]
                    ops.extend(
                        [
                            dict(
                                op="object.create",
                                ref="@" + label,
                                name=label,
                                primitive="cube",
                            ),
                            dict(
                                op="object.transform",
                                target="@" + label,
                                location=[X / 1000, Y / 1000, Z / 1000],
                                scale=[U / 2000, V / 2000, H / 2000],
                            ),
                        ]
                    )
    env = dict(
        scene_id="92b9cd9d-ff96-44cf-ab78-686aa2b274ff",
        base_revision=digest(raw),
        plan=dict(
            schema_version="finalverse.creation/v1",
            summary="Inspect a basket assembly. Metres, Z up.",
            operations=ops,
        ),
    )
    return dict(
        profile=raw,
        cut_mm=cut,
        review=proposal_review(dict(env, digest=digest(env))),
        parts=parts,
        envelope=env,
    )


def build(profile, dest):
    import bpy, bmesh

    result = compile_frame(profile)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"

    def mat(name, c):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*c, 1)
        m.use_nodes = True
        bs = m.node_tree.nodes.get("Principled BSDF")
        if bs:
            bs.inputs["Base Color"].default_value = (*c, 1)
        return m

    reed = mat("Cane", (0.52, 0.23, 0.055))
    cord = mat("Binding", (0.11, 0.26, 0.21))
    honey = mat("Willow", (0.76, 0.42, 0.15))

    def box(label, x, y, z, u, v, w, m):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x / 1000, y / 1000, z / 1000))
        o = bpy.context.object
        o.name = label
        o.dimensions = (u / 1000, v / 1000, w / 1000)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.data.materials.append(m)
        bevel = o.modifiers.new("Rounded corners", "BEVEL")
        bevel.width = min(0.002, min(u, v, w) / 4000)
        bevel.segments = 3

    for part in result["parts"]:
        box(*part, cord if part[0].startswith("rail") else reed)

    def glb(label):
        bpy.ops.export_scene.gltf(
            filepath=str(dest / label), export_format="GLB", export_apply=True
        )

    glb("proxy.glb")
    for s in (-1, 1):
        for j in range(14):
            z = 22 + 16 * j
            color = cord if j in (2, 10) else honey if j % 2 else reed
            box("Weft", 0, s * 162, z, 480, 4, 12, color)
            box("Weft", s * 242, 0, z, 4, 320, 12, color)
        for j in range(12):
            box("Upright", j * 40 - 220, 165 * s, 127, 6, 2, 220, reed)
    deps = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for obj in scene.objects:
        mesh = obj.evaluated_get(deps).data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        if any(not e.is_manifold for e in bm.edges) or bm.calc_volume() <= 0:
            raise ValueError("Invalid solid")
        bm.free()
        tris += sum(len(p.vertices) - 2 for p in mesh.polygons)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest / "Carrier.blend"), compress=True)
    glb("carrier.glb")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(dest / "carrier.glb"))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    result["triangles"] = tris
    result["reopened"] = sum(len(o.data.polygons) for o in meshes)
    if result["reopened"] != tris:
        raise ValueError("Geometry drift")
    (dest / "assembly.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    for name in args:
        p = Path(name).resolve()
        if p.stat().st_size > 1024:
            raise ValueError("Oversized drawing")
        build(parse(p.read_text()), p.parent)
