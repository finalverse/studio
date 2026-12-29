# SPDX-FileCopyrightText: 2026 Finalverse Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Portable authoring intents and the reviewed facial performance export path.

No identity, authority, assets or Python expressions can enter via this recipe.
The standalone bake takes a trusted Studio GLB, never an unreviewed upload.
"""
import copy
import hashlib
import json
import math
import re
import struct


CHOICES = {
    'family': ('human', 'echo', 'rooted'),
    'greeting': ('wave', 'bow', 'pulse'),
    'gait': ('calm', 'brisk', 'glide', 'sway'),
    'style': ('linen', 'moss', 'ember'),
    'hat': ('none', 'cap', 'hood'),
}
LIMITS = {'seed': (0, 4294967295), 'height_cm': (135, 210), 'build_pct': (70, 140)}
FIELDS = {'schema', 'color', 'edge', *CHOICES, *LIMITS}


def validate(recipe):
    if type(recipe) is not dict or set(recipe) != FIELDS or recipe['schema'] != 'finalverse.avatar/1':
        raise ValueError('Unexpected avatar fields')
    for key, values in CHOICES.items():
        if recipe[key] not in values:
            raise ValueError(key)
    for key, (low, high) in LIMITS.items():
        x = recipe[key]
        if type(x) is not int or not low <= x <= high:
            raise ValueError(key)
    for key in ('color', 'edge'):
        if not isinstance(recipe[key], str) or not re.fullmatch(r'#[A-Fa-f0-9]{6}', recipe[key]):
            raise ValueError(key)
    if recipe['gait'] not in {'human': ('calm', 'brisk'), 'echo': ('glide',), 'rooted': ('sway',)}[recipe['family']]:
        raise ValueError('Incompatible gait')
    return dict(recipe)


def preview(recipe):
    r = validate(recipe)
    h = r['height_cm'] * .01
    # Display-only estimates. A capable body still needs host contact validation.
    if r['family'] == 'human':
        return dict(reach_m=round(.42 * h, 3), width_m=round(.26*h*r['build_pct']/100, 3),
                    actions=['walk', 'request grip check'], carry='Check both hands and route')
    if r['family'] == 'echo':
        return dict(reach_m=0., width_m=.46, actions=['hover', 'inspect', 'signal'],
                    carry='No grip. Release the load before changing form.')
    return dict(reach_m=0., width_m=.76, actions=['sense nearby', 'signal'],
                carry='Rooted. Cannot walk or take custody.')


def variants(base, intent, locked=()):
    """A bounded text editor. Repeated calls are independent of saved choices."""
    r = validate(base)
    if not isinstance(intent, str) or len(intent) > 512 or not set(locked) <= FIELDS:
        raise ValueError('Invalid request')
    text = intent.casefold()
    locks = set(locked)
    if re.search(r'keep.*greet|保留.*问候|保留.*招呼', text):
        locks.add('greeting')
    if re.search(r'keep.*edge|保留.*边', text):
        locks.add('edge')
    rules = [
        ('family', 'echo', r'echo|float|fly|飞|浮|回声'),
        ('family', 'rooted', r'root|tree|树|扎根'),
        ('family', 'human', r'human|person|人形'),
        ('hat', 'hood', r'hood|兜帽'), ('hat', 'cap', r'cap|帽子'),
        ('hat', 'none', r'no hat|摘帽'), ('greeting', 'wave', r'wave|挥手'),
        ('greeting', 'bow', r'bow|鞠躬'), ('greeting', 'pulse', r'pulse|脉冲'),
        ('edge', '#62B6FE', r'blue edge|蓝边|蓝色.*边'),
        ('height_cm', 192, r'tall|高大'), ('height_cm', 153, r'short|矮'),
        ('build_pct', 122, r'broad|壮'), ('build_pct', 84, r'slim|瘦'),
    ]
    for field, value, pattern in rules:
        if field not in locks and re.search(pattern, text):
            r[field] = value
    if 'gait' not in locks:
        r['gait'] = {'human': 'brisk' if re.search(r'fast|run|快|跑', text) else 'calm',
                     'echo': 'glide', 'rooted': 'sway'}[r['family']]
    if r['family'] != 'human' and 'hat' not in locks:
        r['hat'] = 'none'
    proposals = []
    for i, (style, color) in enumerate(zip(CHOICES['style'], ('#286A82', '#286B48', '#9D4824'))):
        v = r.copy()
        for key, val in [('style', style), ('color', color), ('seed', (r['seed'] + i) & 0xffffffff)]:
            if key not in locks:
                v[key] = val
        proposals.append(validate(v))
    return proposals


FOLLOWERS = {'Lower teeth': {'jawOpen'}, 'Lower gum': {'jawOpen'}, 'Tongue': {'jawOpen'},
             'Lip roll and oral lining': {'jawOpen', 'smile'}}


def bindings(doc, head):
    if head in FOLLOWERS or not head:
        raise ValueError('Select a distinct face')
    required = {head: {'jawOpen', 'smile'}, **FOLLOWERS}
    result = []
    for i, node in enumerate(doc['nodes']):
        name = node.get('name')
        if name not in required:
            continue
        mesh = doc['meshes'][node['mesh']]
        fields = mesh.get('extras', {}).get('targetNames', [])
        if (len(set(fields)) != len(fields) or set(fields) != required[name] or
                not mesh['primitives'] or any(
                    len(p.get('targets', [])) != len(fields) or
                    any('POSITION' not in t for t in p['targets']) for p in mesh['primitives'])):
            raise ValueError('Incomplete follower ' + name)
        result.append(dict(node=i, name=name, order=list(fields)))
    if len(result) != len(required) or {r['name'] for r in result} != set(required):
        raise ValueError('Missing or duplicated follower')
    return result


def split_glb(data):
    if not 32 <= len(data) <= 128 * 1024 * 1024:
        raise ValueError('Unexpected asset length')
    magic, version, size, n, tag = struct.unpack_from('<4sIII4s', data)
    if (magic, version, size, tag) != (b'glTF', 2, len(data), b'JSON') or n > size - 28 or n % 4:
        raise ValueError('Bad GLB header')
    doc = json.loads(data[20:20+n])
    length, tag = struct.unpack_from('<I4s', data, 20+n)
    if length != size - n - 28 or tag != b'BIN\0' or length % 4:
        raise ValueError('Invalid buffer size')
    if (doc['asset']['version'] != '2.0' or len(doc['buffers']) != 1 or
            not 0 <= length - doc['buffers'][0]['byteLength'] <= 3 or
            any('uri' in entry for k in ('buffers', 'images') for entry in doc.get(k, []))):
        raise ValueError('Require a self-contained GLB')
    return doc, data[28+n:]


def static_head(data):
    doc, _ = split_glb(data)
    if (doc.get('animations') or doc.get('skins') or not doc.get('meshes') or
            any('skin' in n for n in doc.get('nodes', [])) or
            any(p.get('targets') or any(a.startswith(('JOINTS_', 'WEIGHTS_')) for a in p['attributes'])
                for m in doc['meshes'] for p in m['primitives']) or not doc.get('images') or
            any('bufferView' not in im for im in doc['images'])):
        raise ValueError('Only static textured head geometry can enter fitting')
    return doc


def bake(data, head, frames):
    """Bake explicit tracks from (seconds, smile, jawOpen). No runtime drivers."""
    doc, payload = split_glb(data)
    if doc.get('animations') or not 2 <= len(frames) <= 4096:
        raise ValueError('Use an unanimated master with a bounded performance')
    pairs = bindings(doc, head)
    times = []
    for t, s, j in frames:
        if (any(type(x) not in (int, float) or not math.isfinite(x) for x in (t, s, j))
                or not 0 <= t <= 600 or (times and t - times[-1] < .001)
                or min(s, j) < 0 or s+j > 1):
            raise ValueError('Unsafe facial weights or timeline')
        times.append(t)
    payload = bytearray(payload)

    def floats(seq, bounds=False):
        info = dict(bufferView=len(doc['bufferViews']), componentType=5126, count=len(seq), type='SCALAR')
        if bounds:
            info.update(min=[min(seq)], max=[max(seq)])
        doc['bufferViews'].append(dict(buffer=0, byteOffset=len(payload), byteLength=len(seq)*4))
        payload.extend(struct.pack('<%df' % len(seq), *seq))
        doc['accessors'].append(info)
        return len(doc['accessors'])-1

    inputs = floats(times, True)
    anim = dict(name='Expression', samplers=[], channels=[])
    for i, item in enumerate(pairs):
        values = [s if name == 'smile' else j for t, s, j in frames for name in item['order']]
        anim['samplers'].append(dict(input=inputs, output=floats(values), interpolation='LINEAR'))
        anim['channels'].append(dict(sampler=i, target=dict(node=item['node'], path='weights')))
    doc['animations'] = [anim]
    doc['buffers'][0]['byteLength'] = len(payload)
    info = dict(schema='finalverse.expression/1', mode='baked', source_sha256=hashlib.sha256(data).hexdigest(),
                channels=pairs, timeline_s=times, constraint='smile + jawOpen <= 1')
    doc.setdefault('extras', {})['finalverse_expression'] = copy.deepcopy(info)
    header = json.dumps(doc, separators=(',', ':'), allow_nan=False).encode()
    header += b' ' * (-len(header) % 4)
    result = (struct.pack('<4sIII4s', b'glTF', 2, len(header)+len(payload)+28, len(header), b'JSON') + header
              + struct.pack('<I4s', len(payload), b'BIN\0') + payload)
    if len(result) > 128 * 1024 * 1024:
        raise ValueError('Performance exceeds file budget')
    info.update(sha256=hashlib.sha256(result).hexdigest())
    return result, info
