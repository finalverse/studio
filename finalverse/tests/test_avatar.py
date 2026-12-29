# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
import json
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts/modules'))
from finalverse_creation import avatar

BASE = dict(schema='finalverse.avatar/1', family='human', seed=17, build_pct=100, height_cm=172,
            style='linen', hat='none', gait='calm', greeting='wave', color='#233a40', edge='#1799dd')


def fixture(**overrides):
    doc = dict(asset=dict(version='2.0'), nodes=[], meshes=[], buffers=[dict(byteLength=4)],
               accessors=[], bufferViews=[])
    for name, fields in dict(Head=['smile', 'jawOpen'], **avatar.FOLLOWERS).items():
        doc['nodes'].append(dict(name=name, mesh=len(doc['meshes'])))
        doc['meshes'].append(dict(extras=dict(targetNames=sorted(fields)),
                                  primitives=[dict(attributes={}, targets=[dict(POSITION=0) for _ in fields])]))
    doc.update(overrides)
    text = json.dumps(doc).encode()
    text += b' ' * (-len(text) % 4)
    return (struct.pack('<4sIII4s', b'glTF', 2, len(text) + 32, len(text), b'JSON') + text +
            struct.pack('<I4sI', 4, b'BIN\0', 0))


class TestIntent(unittest.TestCase):
    def test_bilingual(self):
        for ask in ['Keep my greeting and the blue edge of my coat. Give me a body that floats.',
                    '保留衣服蓝边和问候，让我漂浮在河面上。']:
            v = avatar.variants(BASE, ask)
            self.assertEqual(len({r['style'] for r in v}), 3)
            for r in v:
                self.assertEqual((r['family'], r['gait'], r['edge'], r['greeting']),
                                 ('echo', 'glide', BASE['edge'], BASE['greeting']))
                self.assertEqual(avatar.preview(r)['reach_m'], 0)

    def test_incompatible(self):
        for change in [dict(powers='carry'), dict(seed=True), dict(height_cm=134), dict(family='rooted'),
                       dict(color='red'), dict(schema='another')]:
            with self.assertRaises(ValueError):
                avatar.validate(BASE | change)
        with self.assertRaises(ValueError):
            avatar.variants(BASE, 'rooted', ['gait'])

    def test_bake(self):
        data, report = avatar.bake(fixture(), 'Head', [(0, 1, 0), (1, .5, .5)])
        doc, raw = avatar.split_glb(data)
        self.assertEqual(len(report['channels']), 5)
        self.assertEqual(len(doc['animations'][0]['channels']), 5)
        self.assertEqual(struct.unpack_from('<4f', raw, 12), (0., 1., .5, .5))
        with self.assertRaises(ValueError):
            avatar.bake(data, 'Head', [(0, 0, 0), (1, 0, 0)])

    def test_missing_or_duplicate(self):
        d, _ = avatar.split_glb(fixture())
        for nodes in [d['nodes'][:-1], d['nodes'] + d['nodes'][:1]]:
            with self.assertRaises(ValueError):
                avatar.bindings(d | {'nodes': nodes}, 'Head')

    def test_ranges(self):
        for key in [(1, .5, .6), (0, 0, 1), (1, -1, 0), (1, float('nan'), 0)]:
            with self.assertRaises(ValueError):
                avatar.bake(fixture(), 'Head', [(0, 0, 0), key])

    def test_static_route(self):
        static = dict(meshes=[dict(primitives=[dict(attributes={})])], images=[dict(bufferView=0)])
        avatar.static_head(fixture(**static))
        for extra in [dict(animations=[{}]), dict(skins=[{}]), dict(images=[dict(uri='https://example.invalid/')])]:
            with self.assertRaises(ValueError):
                avatar.static_head(fixture(**(static | extra)))
        with self.assertRaises(ValueError):
            avatar.static_head(fixture(images=[dict(bufferView=0)]))


if __name__ == '__main__':
    unittest.main()
