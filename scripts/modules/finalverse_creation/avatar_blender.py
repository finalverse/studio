# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Build editable, non-authoritative avatar studies from data alone."""
import json
from pathlib import Path

import bpy
from bpy_extras.io_utils import ImportHelper
from mathutils import Matrix

from . import avatar, creation2


def material(name, color):
    m = bpy.data.materials.new(name)
    rgb = tuple((int(color[i:i + 2], 16) / 255.) ** 2.2 for i in (1, 3, 5))
    m.diffuse_color = (*rgb, 1.)
    return m


def build(scene, recipe):
    r = avatar.validate(recipe)
    h = r['height_cm'] / 100.
    width = r['build_pct'] / 100.
    if r['family'] == 'human':
        obj = creation2.humanoid(scene, dict(name='Keeper', height=h, build='human'))
        obj.data.transform(Matrix.Diagonal((width, 1., 1., 1.)))
    elif r['family'] == 'echo':
        obj = creation2.spirit(scene, dict(name='Echo', height=.48, body_width=width))
        obj.location.z = .9
    else:
        obj = creation2.tree(scene, dict(name='Grove', seed=r['seed'], height=1.1, trunk_radius=.055,
                                         kind='broadleaf', branches=6, location=[0, 0, 0]))
    obj['finalverse.avatar'] = json.dumps(r, sort_keys=True)
    obj['finalverse.preview'] = avatar.preview(r)['carry']
    accent = material('Trim', r['edge'])
    obj.data.materials.append(material('Cloth', r['color']))
    obj.data.materials.append(accent)
    parts = json.loads(obj[creation2.PARTS])
    part_ids = obj.data.attributes[creation2.PART_ATTR].data
    for face in obj.data.polygons:
        label, role = parts[part_ids[face.index].value]
        if role in {'eyes', 'fins', 'canopy'} or label == 'foot':
            face.material_index = 1
    if r['family'] == 'human' and r['hat'] != 'none':
        hat = creation2.Builder()
        cap = r['hat'] == 'cap'
        hat.ellipsoid('brim', 'hat', (0, -.015 if cap else .022, h*.961 if cap else h*.908),
                      (h*.094*width, h*.098, h*(.047 if cap else .109)))
        piece = hat.finish(scene, 'Headwear', (0, 0, 0))
        piece.parent = obj
        piece.data.materials.append(accent)
    return obj


class FINALVERSE_OT_avatar(bpy.types.Operator, ImportHelper):
    bl_idname = 'finalverse.import_avatar_recipe'
    bl_label = 'Open Avatar Study'
    bl_description = 'Create a local editable study. No binding or publication'
    bl_options = {'REGISTER', 'UNDO'}
    filename_ext = '.json'
    filter_glob: bpy.props.StringProperty(default='*.json', options={'HIDDEN'})

    def execute(self, context):
        try:
            p = Path(self.filepath)
            if not p.is_file() or p.stat().st_size > 4096:
                raise ValueError('Select an avatar recipe up to 4 KiB')
            recipe = avatar.validate(json.loads(p.read_bytes()))
        except (ValueError, OSError, RecursionError) as e:
            self.report({'ERROR'}, str(e))
            return {'CANCELLED'}
        obj = build(context.scene, recipe)
        self.report({'INFO'}, obj['finalverse.preview'])
        return {'FINISHED'}
