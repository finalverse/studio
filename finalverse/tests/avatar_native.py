# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Run in Blender with factory startup on a disposable scene."""
from pathlib import Path
import sys
import json
import tempfile
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_avatar import avatar, BASE
from finalverse_creation.avatar_blender import FINALVERSE_OT_avatar

standalone = not FINALVERSE_OT_avatar.is_registered
if standalone:
    bpy.utils.register_class(FINALVERSE_OT_avatar)
with tempfile.TemporaryDirectory() as path:
    p = Path(path) / 'study.json'
    for ask in ('human cap', 'echo', '树'):
        r = avatar.variants(BASE, ask)[0]
        p.write_text(json.dumps(r))
        assert bpy.ops.finalverse.import_avatar_recipe(filepath=str(p)) == {'FINISHED'}
        obj, = [o for o in bpy.context.scene.objects if o.get('finalverse.avatar') == json.dumps(r, sort_keys=True)]
        print('AVATAR', r['family'], len(obj.data.vertices), obj['finalverse.preview'])
        assert len(obj.data.vertices) > 100
        assert not obj.animation_data
if standalone:
    bpy.utils.unregister_class(FINALVERSE_OT_avatar)
