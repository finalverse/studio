# SPDX-License-Identifier: GPL-2.0-or-later
"""Background Studio export of evaluated rig and rigid attachments to native vertex poses.
Coordinates use metres, X-right Y-up and negative Z forward in the host.
Run with document scripts disabled on reviewed local master copies only.
"""

import sys
from pathlib import Path
import struct
import bpy
import numpy as np


def vertices(data, key, width, dtype=np.float32):
    out = np.empty((len(data), width), dtype=dtype)
    data.foreach_get(key, out.ravel())
    return out


def geometry(objects, first):
    offset = 0
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in objects:
        current = obj.evaluated_get(deps)
        mesh = current.to_mesh()
        try:
            world = np.asarray(current.matrix_world, dtype=np.float32)
            xyz = vertices(mesh.vertices, "co", 3) @ world[:3, :3].T + world[:3, 3]
            normal = vertices(mesh.vertices, "normal", 3) @ np.linalg.inv(world[:3, :3])
            normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-6)
            if np.linalg.det(world[:3, :3]) <= 0 or not np.isfinite(xyz).all():
                raise ValueError("invalid pose")
            tint = np.ones((len(xyz), 4), dtype=np.float32)
            triangles = vertices(mesh.loop_triangles, "vertices", 3, np.int32)
            if first and obj.name == "Look":
                image = obj.active_material.node_tree.nodes["Image Texture"].image
                w, h = image.size
                pixels = np.empty(w * h * 4, np.float32)
                image.pixels.foreach_get(pixels)
                uv = vertices(mesh.uv_layers.active.data, "uv", 2)
                idx = vertices(mesh.loops, "vertex_index", 1, np.int32).ravel()
                xy = np.floor(uv * [w, h]).astype(int)
                tint[idx, :3] = np.power(
                    pixels.reshape(h, w, 4)[xy[:, 1] % h, xy[:, 0] % w, :3].clip(0, 1),
                    2.2,
                )
            elif first:
                node = obj.active_material.node_tree.nodes.get("Principled BSDF")
                tint[:, :3] = tuple(node.inputs["Base Color"].default_value)[:3]
            for v in (xyz, normal):
                v[:, 1], v[:, 2] = v[:, 2].copy(), -v[:, 1].copy()
            yield np.concatenate((xyz, normal), axis=1), tint, triangles + offset
            offset += len(xyz)
        finally:
            current.to_mesh_clear()


def export(master, out):
    bpy.ops.wm.open_mainfile(filepath=str(master), load_ui=False, use_scripts=False)
    objects = [
        o
        for o in bpy.context.scene.objects
        if o.type == "MESH"
        and (o.name == "Look" or (o.parent and o.parent.type == "ARMATURE"))
    ]
    if not any(o.name == "Look" for o in objects):
        raise ValueError("missing body")
    frames = [1, 6, 12, 18, 24, 42, 48, 54, 60]
    with out.open("xb") as f:
        for i, t in enumerate(frames):
            bpy.context.scene.frame_set(t)
            xyz, rgb, tri = [np.concatenate(v) for v in zip(*geometry(objects, i == 0))]
            if not i:
                index = tri.copy()
                count = len(xyz)
                f.write(struct.pack("<4I", 1, count, tri.size, len(frames)))
                rgb.astype("<f4").tofile(f)
                tri.astype("<i4").tofile(f)
            if len(xyz) != count or not np.array_equal(index, tri):
                raise ValueError("unstable topology")
            xyz.astype("<f4").tofile(f)
    print("exported", master.name, count, len(objects), flush=True)


if __name__ == "__main__":
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :])
    for master in sorted(src.glob("[0-5].blend")):
        out = dst / (master.stem + ".pose")
        if out.exists():
            continue
        tmp = out.with_suffix(".tmp")
        export(master, tmp)
        tmp.rename(out)
