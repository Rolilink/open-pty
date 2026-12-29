"""Offline, generic road continuations. Run .cache/venv/bin/python -B scripts/verified_decks.py.

Only the pinned database, filtered DSM and released road engineering are inputs.
See SOURCES.md and TERRAIN.md for notices, projection and processing history.
All Y values are display estimates in metres, never surveyed clearances.
"""
from hashlib import sha256
import json
from os import getenv
from math import ceil, dist, hypot
from pathlib import Path
from struct import unpack_from

import osmium


PBF = Path('.cache/panama-latest.osm.pbf')
PUBLIC = Path('public')
OSM = '1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55'
DSM = '5f90b64baddbd9aaa1abb8e2cce21f91092c22d3f0b7d96c83f9ce3bff14377e'
AMERICAS = (863696429, 147612377)
WALKS = (1294803418, 1294803421)
CENTENARIO = (147612784, 147612785)
# Pairs in mapped direction. The first road ends at the crossing and
# the second starts there. Each approach already has an engineered grade.
APPROACHES = {
    147612784: (147613374, 147612759),
    147612785: (160390032, 147613375),
    177689218: (380601091, 177689246),
    299929521: (630314572, 299929520),
    299929522: (858691125, 630314573),
    173470530: (1454375271, 1454375270),
    473924313: (622353288, 387214571),
    603137820: (52459652, 621605151),
}
PACORA_WALK = 1454375273
IDS = (*AMERICAS, *WALKS, *APPROACHES, PACORA_WALK)


def read(name):
    return json.loads((PUBLIC / f'{name}.json').read_bytes())


def check_pause():
    for marker in (Path('.cache/PAUSE'),
                   Path(getenv('OPEN_PTY_PAUSE', '.cache/PAUSE'))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


def mapped():
    if sha256(PBF.read_bytes()).hexdigest() != OSM:
        raise ValueError('Expected the cleared 2026-12-26 Panama extract')
    ways = {}
    for w in osmium.FileProcessor(str(PBF), osmium.osm.WAY).with_filter(osmium.filter.IdFilter(IDS)):
        if w.tags.get('bridge') != 'yes':
            raise ValueError(w.id)
        ways[w.id] = dict(nodes=[n.ref for n in w.nodes], version=w.version,
                          name=w.tags.get('bridge:name') or w.tags.get('name', ''),
                          highway=w.tags['highway'], lanes=int(w.tags.get('lanes', '1')),
                          oneway=w.tags.get('oneway') == 'yes')
    refs = {n for way in ways.values() for n in way['nodes']}
    coords = {}
    for n in osmium.FileProcessor(str(PBF), osmium.osm.NODE).with_filter(osmium.filter.IdFilter(refs)):
        coords[n.id] = ((n.location.lon + 79.52) * 109967, (8.97 - n.location.lat) * 110601)
    # Match the precision of the adjoining roads. Keep every mapped bend.
    for key in IDS:
        digits = 3 if key in CENTENARIO else 2
        ways[key]['axis'] = [[round(c, digits) for c in coords[n]] for n in ways[key]['nodes']]
    return ways


def smooth(t):
    t = max(0, min(1, t))
    return t*t*(3-2*t)


def abutments(west, east):
    grid = (PUBLIC / 'relief/heights.bin').read_bytes()
    if sha256(grid).hexdigest() != DSM:
        raise ValueError('Expected the registered 50 m GLO-30 derivative')
    # Road lift = .32 + 13*.015. Keep the east makeTerrain transition.
    pads = [[*east, 29-.515, 72, 240]]
    # Restrict the western fill to land-side grid posts. A radial pad
    # would also lift the coast and the lower Vía Veracruz carriageway.
    for x in range(-5850, -5549, 50):
        for z in (3200, 3250, 3300):
            index = (z+42000)//50*1401 + (x+24000)//50
            raw = unpack_from('<H', grid, 2*index)[0]/10
            influence = 1-smooth((dist((x, z), west)-72)/168)
            if x == -5550:
                influence *= .45
            fill = raw + influence*max(0, 36-.515-raw)
            if fill > raw+.01:
                pads.append([x, z, round(fill, 3), 1, 2])
    return pads


def americas(west, joint, east):
    # Independent vertical alignment through the estimated terrain checks
    # (36 west, 67 over the channel, 29 east). Straight grades joined
    # with a 240 m parabolic transition on each side of the high point.
    split = dist(west, joint)
    length = split + dist(joint, east)
    peak = split + dist(joint, (-4939.12, 2960.62))

    def height(s):
        d = abs(s-peak)
        rise, run = (31, peak) if s < peak else (38, length-peak)
        return 67 - rise*(d*d/480 if d < 240 else d-120)/(run-120)

    def profile(key, t, span):
        s = split*t if key == AMERICAS[0] else length-t*(length-split)
        if key in WALKS:
            # Paths have a .35 m tile lift. Transition to a shallow curb
            # above the roadway within 20 m of each bank.
            return height(length*(1-t)) - .165 + .305*smooth(min(t, 1-t)*span/20)
        return height(s)
    return profile


def centenario(key, t):
    # Normalized SW chainage used by the driveHeight interface. The
    # actual OSM carriageways differ slightly in length and direction.
    station = (t if key == 147612785 else 1-t)*1049.14
    return 110.5 - 6.5*(abs(station-590)/(590 if station < 590 else 459.14))**3


def sample(axis, profile):
    lengths = [dist(a, b) for a, b in zip(axis, axis[1:])]
    span = sum(lengths)
    points = []
    offset = 0
    for (x, z), (u, v), length in zip(axis, axis[1:], lengths):
        steps = ceil(length/5)
        for i in range(steps):
            f = i/steps
            y = profile((offset+length*f)/span, span)
            points.append([round(x+(u-x)*f, 3), round(y, 4), round(z+(v-z)*f, 3)])
        offset += length
    points.append([axis[-1][0], round(profile(1, span), 4), axis[-1][1]])
    return points


def generate():
    mapped_ways = mapped()
    west, joint = mapped_ways[AMERICAS[0]]['axis']
    east, other = mapped_ways[AMERICAS[1]]['axis']
    if joint != other:
        raise ValueError('Disconnected Américas ways')
    grade = americas(west, joint, east)
    pacora = read('pacora')
    roads = {w['id']: w for d in (read('centenario'), read('north'), pacora) for w in d['ways']}
    walks = {w['id']: w for w in pacora['walks']}
    rows = []
    for key in IDS:
        row = mapped_ways[key]
        axis = row.pop('axis')
        if key in AMERICAS + WALKS:
            # Add 25 cm per edge to the 13 m tile width. The two OSM
            # walks run up to 7.69 m off axis at the carriageway split.
            width = 13.5 if key in AMERICAS else 2
            points = sample(axis, lambda t, span: grade(key, t, span))
        else:
            if key == PACORA_WALK:
                start, end = walks[1454375274], walks[1454375272]
                width = 2
                y0, y1 = start['top'], end['top']
                ends = [start['points'][-1], end['points'][0]]
            else:
                start, end = (roads[i] for i in APPROACHES[key])
                width = start.get('deckWidth', start['width'])
                if width != end.get('deckWidth', end['width']):
                    raise ValueError(key)
                a, b = start['points'][-1], end['points'][0]
                y0, y1 = a[1], b[1]
                ends = [a[::2], b[::2]]
            if axis[0] != ends[0] or axis[-1] != ends[1]:
                raise ValueError(f'Approach mismatch for {key}')
            if key in CENTENARIO:
                points = sample(axis, lambda t, _: centenario(key, t))
            else:
                # Smooth interpolation between approach levels with an
                # estimated shallow crown. Keep the Pacora paths parallel.
                crown = .9 if key in (299929521, 299929522) else .35
                points = sample(axis, lambda t, _: y0+(y1-y0)*smooth(t)+16*crown*t*t*(1-t)**2)
        rows.append(dict(id=key, width=width, points=points, **row))
    terrain = read('relief/grid')
    return dict(ways=rows, ties=abutments(west, east), source={
        'geometry': '© OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26',
        'osmSha256': OSM,
        'extract': 'https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf',
        'attribution': 'https://www.openstreetmap.org/copyright',
        'odbl': 'https://opendatacommons.org/licenses/odbl/1-0/',
        'database': 'Keep the adapted OSM database available under ODbL 1.0.',
        'terrain': 'Filtered Copernicus GLO-30 DSM, 50 m grid, WGS 84 / EGM2008',
        'gridSha256': DSM,
        'copernicus': {k: terrain[k] for k in ('credit', 'license', 'disclaimer', 'sources',
                                               'horizontal', 'vertical', 'sourceSpacingArcSeconds')},
        'changes': 'Projected and sampled axes. Widths, edited ground and road heights are estimates.',
        'notices': 'See SOURCES.md and TERRAIN.md. Retain ODbL and Copernicus notices separately.'
    })


if __name__ == '__main__':
    check_pause()
    data = generate()
    check_pause()
    (PUBLIC / 'decks.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n')
