# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Run in the built app after smoke.py. Accept only a trusted project from a prior smoke run."""
import json
from pathlib import Path
import sys

import bpy
from bl_ui import finalverse_studio as studio
import finalverse_fwd

args = sys.argv[sys.argv.index("--") + 1:]
smoke = Path(args[0]).resolve()
old = Path(args[1]).resolve() if len(args) > 1 else None
assert json.loads((smoke / "smoke.json").read_text())["built_in_startup_module"]
assert Path(bpy.app.binary_path).name == studio.PRODUCT
assert studio._load_workspace in bpy.app.handlers.load_post
assert hasattr(bpy.types, "FINALVERSE_PT_studio")
assert hasattr(bpy.types.WindowManager, "finalverse_creation")
assert bpy.data.workspaces.get(studio.WORKSPACE)
for _ in range(2):
    finalverse_fwd.register()
    assert hasattr(bpy.types, "FINALVERSE_PT_fwd")
    finalverse_fwd.unregister()
    assert not hasattr(bpy.types.Scene, "fv_fwd_definition")

if old:
    bpy.ops.wm.open_mainfile(filepath=str(old), use_scripts=False)
    assert bpy.data.objects["Studio authoring sample"]["finalverse.object_id"]
    assert len(bpy.data.objects["Studio authoring sample"].data.vertices) > 8
    print("PREVIOUS_PROJECT", bpy.data.version)

bpy.ops.wm.open_mainfile(filepath=str(smoke / "roundtrip.blend"), use_scripts=False)
scene = bpy.context.scene
assert json.loads(scene["finalverse.creation_history"])[-1]["operation"] == "inspect"
original = bpy.data.objects["Studio authoring sample"]
copy = original.copy()
scene.collection.objects.link(copy)
assert original["finalverse.object_id"] == copy["finalverse.object_id"]
studio.inspect_scene(scene)
assert original["finalverse.object_id"] != copy["finalverse.object_id"]
for index in range(70):
    studio.receipt(scene, "history", {"number": index})
history = json.loads(scene["finalverse.creation_history"])
assert len(history) == 64 and history[0]["result"]["number"] == 6

bpy.ops.wm.read_factory_settings(use_empty=True)
assert bpy.ops.ed.undo_push(message="Empty") == {"FINISHED"}
bpy.ops.mesh.primitive_cube_add()
assert bpy.ops.ed.undo_push(message="Mesh") == {"FINISHED"}
assert len(bpy.context.scene.objects) == 1
assert bpy.ops.ed.undo() == {"FINISHED"}
assert not bpy.context.scene.objects
assert bpy.ops.ed.redo() == {"FINISHED"}
assert len(bpy.context.scene.objects) == 1
bpy.ops.wm.read_factory_settings(use_empty=True)
glb = smoke / "sample.fvasset" / "asset.glb"
assert bpy.ops.import_scene.gltf(filepath=str(glb)) == {"FINISHED"}
assert any(o.type == "MESH" and len(o.data.vertices) > 8 for o in bpy.context.scene.objects)
print("STUDIO_STARTUP_RECEIPTS_UNDO_GLB_OK")
