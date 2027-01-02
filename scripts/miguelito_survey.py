# SPDX-License-Identifier: MIT
"""Rank every mapped building, street and block of one San Miguelito zone.

Reads the field tables in research/field (© OpenStreetMap contributors,
ODbL 1.0) and orders them by what a person on foot notices first: Metro
entrances and footbridges, then stairs, landmarks, tall buildings, main
streets and homes. Each row names its current owner and whether this pass
modelled it, left it open or set it aside with a reason.

  python3 -B scripts/miguelito_survey.py S1 [--write]
"""
import argparse
import csv
import glob
import io
import json
import re
from math import dist
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZONES = {'S1': (162, 165, 166), 'S2': (163, 168), 'S3': (167, 169), 'S4': (164, 170)}
STREETS = dict(trunk=50, primary=60, secondary=55, tertiary=45, motorway=20, residential=25,
               unclassified=25, living_street=30, steps=70, pedestrian=55, footway=30, path=20, service=8)


def table(issue, name):
    with open(ROOT/f'research/field/{issue}/{name}.csv', newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def place(row):
    return (float(row['lon'])+79.52)*109967, (8.97-float(row['lat']))*110601


def owners():
    held = json.loads((ROOT/'models/held.json').read_text())
    found = {}
    for file in sorted(glob.glob(str(ROOT/'models/blocks/*.json'))):
        book = json.loads(Path(file).read_text())
        for ref, site in book['sites'].items():
            found[ref] = ('study ' if site.get('observed') else 'quick ')+book['area']
    for m in json.loads((ROOT/'models/native.json').read_text()):
        state = 'held ' if m['native'] in held or m['generator'] in held else 'scene '
        for ref in m.get('replaces', []):
            if state == 'scene ' or ref not in found:
                found[ref] = state+m['id']
    # The earlier interchange model keeps its outlines in its own source.
    legacy = (ROOT/'models/skyline/station.js').read_text().split('const footways')[0]
    for ref in re.findall(r"'([wr]\d+)'", legacy):
        found[ref] = 'scene station'
    return found


def survey(zone):
    rows = json.loads((ROOT/'scripts/area_scenes.json').read_text())
    live = {m['id'] for m in json.loads((ROOT/'models/native.json').read_text())}
    mine = {}
    for name, r in rows.items():
        if r['zone'] == zone and name in live:
            for ref in r['streets']+r.get('refs', [])+r.get('replaces', []):
                mine[ref] = name
    owned = owners()
    objects, streets, blocks = {}, {}, {}
    for issue in ZONES[zone]:
        for r in table(issue, 'objects'):
            objects.setdefault(r['osm'], dict(r, issue=issue))
        for r in table(issue, 'streets'):
            streets.setdefault(r['osm'], dict(r, issue=issue))
        for r in table(issue, 'blocks'):
            blocks.setdefault(r['block'], dict(r, issue=issue))
    metro = [place(r) for r in objects.values() if 'metro' in r['flags'].split() and r['lat']]
    out, score_of = [], {}
    for ref, r in objects.items():
        flags, tags = set(r['flags'].split()), set(r['tags_present'].split())
        kind = streets.get(ref, {}).get('way_type', '')
        levels = float(r['levels'] or 0)
        area = float(r['plan_m2'] or 0)
        if 'metro' in flags or ('rail' in flags and 'transit' in flags):
            group, score = 'metro', 100
        elif kind == 'steps' or ('vertical' in tags and r['role'] == 'walk'):
            group, score = 'stairs', 70
        elif r['role'] == 'walk' and 'bridge' in flags:
            group, score = 'footbridge', 85
        elif 'landmark-review' in flags or 'civic' in flags or 'mall-review' in flags:
            group, score = 'landmark', 75 if ref[0] != 'n' else 50
        elif 'building' in flags and levels >= 8:
            group, score = 'high-rise', 72
        elif 'building' in flags and ('commerce' in flags or area > 2500):
            group, score = 'commerce', 55+min(15, area/500)
        elif 'park-sport' in flags:
            group, score = 'park', 45
        elif 'building' in flags:
            group, score = 'home' if 'housing' in flags else 'building', 20+min(10, levels*2)+min(8, area/100)
        elif r['role'] in ('road', 'walk'):
            group, score = 'street', STREETS.get(kind.replace('_link', ''), 20)+(5 if 'crossing' in flags else 0)
        else:
            group, score = 'other', 0
        near = min((dist(place(r), m) for m in metro), default=9e9) if r['lat'] and score else 9e9
        score += max(0, 20-near/20) if group != 'metro' and score else 0
        owner = owned.get(ref, r['model'])
        if ref in mine:
            state = 'modelled in '+mine[ref]
        elif r['review'] == 'hold' or r['geometry_hold'] or owner.startswith('held '):
            state = 'out of scope: on hold'
        elif group == 'other':
            state = 'out of scope: neither building, street nor landmark'
        elif owner.startswith(('scene ', 'study ')) or r['model'] == 'detailed':
            state = 'out of scope: already modelled individually'
        elif kind in ('motorway', 'motorway_link'):
            state = 'out of scope: no walking route'
        else:
            state = 'open'
        score_of[ref] = score
        out.append((round(score, 1), ref, r['issue'], group, r['name'], r['block'], owner, state))
    members = {}
    for o in out:
        members.setdefault(o[5], []).append(o)
    for ref, b in blocks.items():
        inside = members.get(ref, [])
        top = max((o[0] for o in inside), default=0)
        done = sorted({o[7] for o in inside if o[7].startswith('modelled')})
        out.append((round(top, 1), ref, b['issue'], 'block', b['perimeter_names'], '', '',
                    'partly '+done[0] if done else 'open'))
    out.sort(key=lambda o: (-o[0], o[1]))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('zone', choices=sorted(ZONES))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    rows = survey(args.zone)
    text = io.StringIO()
    w = csv.writer(text, lineterminator='\n')
    w.writerow(['rank', 'score', 'id', 'issue', 'group', 'name', 'block', 'owner', 'state'])
    for i, r in enumerate(rows, 1):
        w.writerow([i, *r])
    if args.write:
        path = ROOT/f'research/miguelito/{args.zone}.csv'
        path.parent.mkdir(exist_ok=True)
        path.write_text(text.getvalue(), encoding='utf-8')
    counts = {}
    for r in rows:
        key = r[3], r[7].split(' in ')[0].split(':')[0]
        counts[key] = counts.get(key, 0)+1
    for k, v in sorted(counts.items()):
        print(*k, v)


if __name__ == '__main__':
    main()
