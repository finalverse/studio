# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Interactive regression probe. Use a disposable factory session with event simulation enabled."""
import json
import os
from pathlib import Path
import sys
import traceback
import uuid

import bpy
from bl_ui import finalverse_studio as studio
from finalverse_creation import ui

output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
output.mkdir(parents=True, exist_ok=False)
os.environ["FINALVERSE_STUDIO_WORKSPACE"] = str(output / "workspace")
bpy.context.preferences.view.show_splash = False
assert not bpy.app.background and bpy.app.use_event_simulate


def tap(win, key, area):
    x = area.x + area.width // 2
    y = area.y + area.height // 2
    for value in ("PRESS", "RELEASE"):
        win.event_simulate(type=key, value=value, x=x, y=y)


def steps():
    win = bpy.context.window_manager.windows[0]
    assert win.workspace.name == studio.WORKSPACE
    asset = next(a for a in win.screen.areas if a.type == "FILE_BROWSER" and a.ui_type == "ASSETS")
    view = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    assert view.spaces.active.show_region_ui
    tap(win, "ESC", asset)
    yield
    tap(win, "F3", asset)
    yield
    tap(win, "ESC", asset)
    yield
    host = ui.current()
    snapshot = host.refresh()
    job = host.store.submit(
        {"schema_version": "finalverse.creation/v1", "summary": "Read-only review",
         "operations": [{"op": "scene.inspect"}]},
        snapshot["scene_id"], snapshot["revision"], str(uuid.uuid4()), source="test-fixture")
    region = next(r for r in view.regions if r.type == "WINDOW")
    with bpy.context.temp_override(window=win, area=view, region=region):
        assert bpy.ops.finalverse.ai_approve("INVOKE_DEFAULT", job_id=job["id"]) == {"RUNNING_MODAL"}
    yield
    tap(win, "ESC", view)
    yield
    assert host.store.get(job["id"])["state"] == "Proposed"
    assert host.refresh()["revision"] == snapshot["revision"]
    host.cancel(job["id"])
    (output / "result.json").write_text(json.dumps({
        "workspace": win.workspace.name, "asset_browser": asset.ui_type,
        "f3_dispatched": True, "proposal_cancelled_without_approval": True,
        "build": bpy.app.build_hash.decode(),
    }, indent=2))


sequence = steps()


def tick():
    try:
        next(sequence)
        return 0.9
    except StopIteration:
        print("STUDIO_UI_OK")
    except Exception:
        traceback.print_exc()
    bpy.app.use_event_simulate = False
    bpy.ops.wm.quit_blender()
    return None


bpy.app.timers.register(tick, first_interval=2)
