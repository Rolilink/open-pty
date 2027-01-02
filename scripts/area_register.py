# SPDX-License-Identifier: MIT
"""Enter finished area scenes in the public registries.

area_scenes.json lists each scene, its cameras and its checked bounds. This
script copies measured values from the exported GLB and writes native.json
entries and src/area_views.js. Scenes without an export are left out, and
their buildings stay in the quick layer.

  python3 -B scripts/area_register.py --write SCENE [SCENE ...]
"""
import argparse
import json
from math import cos, floor, hypot, radians, sin
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ROWS, NATIVE, VIEWS = ROOT/'scripts/area_scenes.json', ROOT/'models/native.json', ROOT/'src/area_views.js'


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1)+'\n')


def merge(text, entries):
    """Insert or replace our entries without touching the formatting of earlier ones."""
    for entry in entries:
        block = '\n'.join('  '+s for s in json.dumps(entry, ensure_ascii=False, indent=2).split('\n'))
        start = text.find(f'  {{\n    "id": "{entry["id"]}",\n')
        if start >= 0:
            end = text.index('\n  }', start)+4
            text = text[:start]+block+text[end:]
        else:
            text = text.rstrip()
            assert text.endswith('\n]')
            text = text[:-2]+',\n'+block+'\n]\n'
    return text


def positions(path):
    raw = path.read_bytes()
    size = int.from_bytes(raw[12:16], 'little')
    doc, blob = json.loads(raw[20:20+size]), raw[28+size:]
    for mesh in doc['meshes']:
        for part in mesh['primitives']:
            a = doc['accessors'][part['attributes']['POSITION']]
            view = doc['bufferViews'][a['bufferView']]
            start = view.get('byteOffset', 0)+a.get('byteOffset', 0)
            step = view.get('byteStride', 12)
            for i in range(a['count']):
                yield struct.unpack_from('<3f', blob, start+i*step)


def limits(name, row, datum):
    """West, east, north, south, then lowest and highest vertex over the map grade."""
    pts = [(x+row['base'][0], y+datum, z+row['base'][1]) for x, y, z in positions(ROOT/f'models/skyline/{name}.glb')]
    xs, zs = [p[0] for p in pts], [p[2] for p in pts]
    box = [floor(min(xs)/5)*5-5, floor(min(zs)/5)*5-5, floor(max(xs)/5)*5+10, floor(max(zs)/5)*5+10]
    g = json.loads(subprocess.check_output(['node', 'scripts/centro_grade.mjs', '--lattice', *map(str, box)], cwd=ROOT))
    low, high = 1e9, -1e9
    for x, y, z in pts:
        u, v = (x-g['west'])/5, (z-g['north'])/5
        i, j = int(u), int(v)
        a, b = u-i, v-j
        top, bottom = g['heights'][j:j+2]
        h = top[i]*(1-a-b)+top[i+1]*a+bottom[i]*b if a+b < 1 else bottom[i+1]*(a+b-1)+top[i+1]*(1-b)+bottom[i]*(1-a)
        low, high = min(low, y-h), max(high, y-h)
    return [round(v, 2) for v in (min(xs)-.05, max(xs)+.05, min(zs)-.05, max(zs)+.05, low-.06, high+.06)]


def camera(x, z, bearing, pitch, reach=14):
    """Turn an eye position and compass heading into the viewer's orbit row."""
    b, p = radians(bearing), radians(pitch)
    return [round(x+reach*cos(p)*sin(b), 2), round(z-reach*cos(p)*cos(b), 2), reach,
            round(-((bearing+180) % 360-180), 1), round(-pitch, 1)]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('scenes', nargs='*')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    rows, native = json.loads(ROWS.read_text()), json.loads(NATIVE.read_text())
    index, fresh = {m['id'] for m in native}, []
    for name in args.scenes:
        row, built = rows[name], json.loads((ROOT/f'.cache/{name}-built.json').read_text())
        plan = json.loads((ROOT/f'models/skyline/{name}.plan.json').read_text())
        sources = json.loads((ROOT/f'models/skyline/{name}.sources.json').read_text())
        x, z = row['base']
        above, street = f'{row["zone"]}-{name}', f'street-centro-{name}'
        found = ROOT/f'.cache/work/{name}.json'
        if found.exists():
            row['suppressed'] = json.loads(found.read_text()).get('suppressedRoads', [])
        spare = row.get('suppressed', [])
        row['limits'] = limits(name, row, built['groundM'])
        entry = dict(id=name, name=row['title'], native=f'models/skyline/{name}.blend', export=f'models/skyline/{name}.glb',
                     generator=f'models/skyline/{name}.py', exportOnlyInSource=[], lat=round(8.97-z/110601, 11), lon=round(x/109967-79.52, 11),
                     x=x, z=z, groundM=built['groundM'], heightM=built['heightM'], heightBasis='Model estimate', terrainFollowing=True,
                     nearRadius=round(min(420, max(190, hypot(row['window'][2]-row['window'][0], row['window'][3]-row['window'][1])/2+130))),
                     inspection=[above, street], featureRef=row['feature'], detail='quick',
                     modelNote=sources[0]['modifications'].split('scene metres. ', 1)[1],
                     replaces=plan['replaces'], suppressedRoads=spare, evidenceDate='2026-12-26', sources=[s['url'] for s in sources])
        if row.get('supersedes'):
            entry['supersedes'] = row['supersedes']
        index.add(name)
        fresh.append(entry)
    lines = []
    for name, row in rows.items():
        if name not in index:
            continue
        w, n, e, s = row['window']
        size = max(e-w, s-n)
        shots = row['views']
        assert len(shots) >= 2, name+' needs a street view and a detail'
        ids = [f'street-centro-{name}', f'street-centro-{name}-detail']+[f'street-centro-{name}{k}' for k in 'abcdefgh'[:len(shots)-2]]
        cams = [[f'{row["zone"]}-{name}', row['title'], round((w+e)/2), round((n+s)/2), round(size*1.15), row.get('from', 25), 42]]
        cams += [[i, v['label'], *camera(v['x'], v['z'], v['bearing'], v.get('pitch', 0), v.get('reach', 14))] for i, v in zip(ids, shots)]
        lines += ['  ['+','.join(json.dumps(c, ensure_ascii=False) if isinstance(c, (int, float)) else "'"+c.replace("'", '’')+"'" for c in cam)+'],' for cam in cams]
    text = ('// SPDX-License-Identifier: CC0-1.0\n// Written by scripts/area_register.py from area_scenes.json. Do not edit by hand.\n'
            '// id, label, x, z, distance, bearing, pitch\nexport const areaViews=[\n'+'\n'.join(lines).rstrip(',')+'\n]\n')
    if args.write:
        dump(ROWS, rows)
        NATIVE.write_text(merge(NATIVE.read_text(), fresh))
        VIEWS.write_text(text)
    print(len(lines), 'cameras', len([n for n in rows if n in index]), 'registered scenes')


if __name__ == '__main__':
    main()
