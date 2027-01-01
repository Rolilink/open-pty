# SPDX-License-Identifier: MIT
"""Z4 #1582, provisional Centenario bank canopy. Run with Python -B from repo root.

Geometry: © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/
https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf
Canopy: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel
data (2021) processed by ESA WorldCover consortium. N09W081 v200, CC BY 4.0.
https://doi.org/10.5281/zenodo.7254221
https://creativecommons.org/licenses/by/4.0/
Changes: projected OSM features and polygonized class 10, then clipped,
filtered and sampled for estimated crowns. See SOURCES.md and TERRAIN.md
for the public Copernicus GLO-30 ground estimate and full notices. The 50 m
grid can include surface returns. Positions, sizes and setbacks are modeling
estimates. Supplied photos establish wooded slopes and open infrastructure
context only. No image pixels or image-derived coordinates enter the layer.
"""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import cos, hypot, sin
from os import getenv
from pathlib import Path
from random import Random

import osmium
from shapely import LineString, Point, Polygon, box, from_wkb, unary_union
from shapely.affinity import affine_transform

from centenario import terrain
from city import OUT, PBF, SHA256, WIDTH, xy
from woodland import extract, sample_woods
from worldcover import tree_cover

PUBLIC = OUT.parent
KEY = '-7_-4'
TARGET = PUBLIC / 'riberas' / f'{KEY}.json'
TILE = box(-13999, -7999, -12001, -6001)
BRIDGE = {147612784, 147612785}
CANAL = 603141917
MAX_TREES = 3400
MAX_RADIUS = 5.9
WATER_FLOOR = 27.0  # 25 m flat channel in the public grid, plus 2 m tolerance.
PAUSE = (Path('.cache/PAUSE'), Path(getenv('OPEN_PTY_PAUSE', '.cache/PAUSE')))


class AreaCache:
    """The sample_woods cache interface, held in memory for an offline rebuild."""

    def write_text(self, content):
        self.content = content

    def read_text(self):
        return self.content


def read(path):
    return json.loads(path.read_text())


def mapped_geometry():
    """Collect the local canal axis and obstacles omitted by the area sampler."""
    lines = {}
    masks = defaultdict(list)
    search = TILE.buffer(80)
    for obj in osmium.FileProcessor(PBF).with_locations():
        tags = obj.tags
        power = tags.get('power')
        if obj.is_node():
            if power in {'tower', 'pole', 'portal'} or tags.get('bridge:support'):
                point = Point(xy(obj.location.lon, obj.location.lat))
                if search.intersects(point):
                    kind = 'power' if power else 'support'
                    masks[f'{kind} n{obj.id}'].append(point.buffer(24 + MAX_RADIUS))
            continue
        if not obj.is_way():
            continue
        highway = tags.get('highway')
        waterway = tags.get('waterway')
        clearance = None
        if highway:
            # Cover foot and maintenance routes even if absent from city roads.
            clearance = WIDTH.get(highway, 7) / 2 + (23 if highway.startswith('motorway') else 11)
        if power in {'line', 'minor_line'}:
            clearance = 32 if power == 'line' else 17
        if waterway and obj.id != CANAL:
            clearance = max(clearance or 0, 10)
        structural = (tags.get('man_made') in {'bridge', 'pier', 'breakwater'} or
                      tags.get('bridge:support') or power in {'substation', 'plant'})
        if clearance is None and not structural and obj.id != CANAL:
            continue
        coords = [xy(n.lon, n.lat) for n in obj.nodes if n.location.valid()]
        if len(coords) < 2:
            continue
        line = LineString(coords)
        if obj.id == CANAL:
            lines[obj.id] = line
        if (clearance is not None or structural) and line.intersects(search):
            geometry = Polygon(coords).buffer(0) if structural and line.is_ring else line
            ref = f'w{obj.id}'
            if power:
                ref = f'power {ref}'
            masks[ref].append(geometry.buffer((26 if structural else clearance) + MAX_RADIUS))
    return lines[CANAL], masks


def frame_at_crossing(canal, decks):
    crossings = [canal.intersection(LineString([(x, z) for x, _, z in w['points']]))
                 for w in decks if w['id'] in BRIDGE]
    if len(crossings) != 2 or any(p.geom_type != 'Point' or p.is_empty for p in crossings):
        raise ValueError('Expected both carriageways to cross the pinned canal axis')
    station = sum(canal.project(p) for p in crossings) / 2
    center = canal.interpolate(station)
    start, end = [canal.interpolate(station + offset) for offset in (-100, 100)]
    dx, dz = end.x - start.x, end.y - start.y
    length = hypot(dx, dz)
    ax, az = dx / length, dz / length
    if ax < 0:
        ax, az = -ax, -az
    # First axis follows the canal. Second points towards the east bank.
    frame = affine_transform(Point(0, 0).buffer(1, quad_segs=48),
                             [650*ax, 600*az, 650*az, -600*ax, center.x, center.y])
    return frame.intersection(TILE), center, (ax, az)


def baseline(frame):
    # These are the public woodland stores and the embedded supplemental stores
    # used by the existing tile. Close small canopy gaps inside old groups.
    area = frame.buffer(30)
    west, north, east, south = area.bounds
    extras = [read(PUBLIC / f'{name}.json')['wood']['tiles'] for name in ('west', 'crossings')]
    trees = []
    tile_count = 0
    for a in range(int(west // 2000), int(east // 2000) + 1):
        for b in range(int(north // 2000), int(south // 2000) + 1):
            key = f'{a}_{b}'
            rows = []
            for folder in ('woodland', 'avenidas', 'north', 'pacora'):
                path = PUBLIC / folder / f'{key}.json'
                if path.exists():
                    rows.extend(read(path))
            for tiles in extras:
                rows.extend(tiles.get(key, ()))
            trees.extend(rows)
            if key == KEY:
                tile_count = len(rows)
    crowns = [p.buffer(r / 10 + MAX_RADIUS + 1, quad_segs=8)
              for x, z, r, _ in trees if area.covers(p := Point(x, z))]
    envelope = unary_union(crowns)
    return envelope.union(envelope.buffer(8).buffer(-8)), tile_count


def load_inputs():
    if sha256(PBF.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Unexpected Panama extract')
    deck_data = read(PUBLIC / 'decks.json')
    if deck_data['source']['osmSha256'] != SHA256:
        raise ValueError('Unexpected deck source revision')
    decks = deck_data['ways']
    canal, masks = mapped_geometry()
    frame, center, axis = frame_at_crossing(canal, decks)
    old, old_count = baseline(frame)
    masks['old wood groups'].append(old)

    for way in decks + read(PUBLIC / 'centenario.json')['ways']:
        line = LineString([(x, z) for x, _, z in way['points']])
        if frame.buffer(42).intersects(line):
            # Full projected span remains open, including the pier corridor.
            setback = 27 if way['id'] in BRIDGE else 18
            masks['released routes'].append(line.buffer(way['width'] / 2 + setback + MAX_RADIUS))

    tile = read(OUT / f'{KEY}.json')
    land = unary_union([Polygon(rings[0], rings[1:]) for rings in tile['land']]).buffer(-MAX_RADIUS)
    # Keep the channel, airspace over water, and open bank maintenance apron
    # clear. This planar strip is an estimate, separate from road and grade.
    for rings in tile['water']:
        water = Polygon(rings[0], rings[1:])
        masks['water and shore'].append(water.buffer(28 + MAX_RADIUS))
    for _, _, _, rings in tile['buildings']:
        masks['released buildings'].append(Polygon(rings[0], rings[1:]).buffer(8 + MAX_RADIUS))

    cache = AreaCache()
    extract(frame.buffer(50), cache)
    woods = defaultdict(list)
    for kind, ref, wkb in json.loads(cache.read_text())[1]:
        geometry = from_wkb(wkb)
        if kind == 'wood':
            if geometry.intersects(frame):
                woods[ref].append(geometry)
        else:
            masks[ref].append(geometry.buffer(6.1))
    woods = {ref: unary_union(parts) for ref, parts in sorted(woods.items())}
    canopy = tree_cover(frame)
    exclusion = unary_union([g for parts in masks.values() for g in parts])
    ways = [w for w in decks if w['id'] in BRIDGE]
    sampled = sample_woods(ways, frame, cache=cache, grid=(-7, -4, -6, -3), additional=canopy)
    return frame, center, axis, land, woods, canopy, exclusion, sampled, old_count, masks


def coordinates(x, z, center, axis):
    dx, dz = x - center.x, z - center.y
    ax, az = axis
    return dx * ax + dz * az, dx * az - dz * ax


def generate(inputs):
    frame, center, axis, land, woods, canopy, exclusion, sampled, _, _ = inputs
    supported = unary_union([*woods.values(), canopy])
    domain = frame.buffer(-MAX_RADIUS).intersection(land).intersection(supported).difference(exclusion)
    ground = terrain()
    rng = Random(1582)
    candidates = []
    stats = Counter()
    accepted = defaultdict(list)
    # The original sampler supplies stable 10 m jitter and mixed crown sizes.
    # Coherent density and height variation make clusters traceable without
    # equating vegetation pixels with individual surveyed trees.
    for x, z, r, height in sampled['tiles'].get(KEY, ()):
        point = Point(x, z)
        if not domain.contains(point):
            continue
        radius = r / 10
        if min(ground(x+dx, z+dz) for dx, dz in
               ((0, 0), (radius, 0), (-radius, 0), (0, radius), (0, -radius))) <= WATER_FLOOR:
            continue
        along, across = coordinates(x, z, center, axis)
        edge = max(0, min(1, (1 - hypot(along / 650, across / 600)) / .22))
        edge = edge * edge * (3 - 2 * edge)
        patch = .82 + .16 * sin(along/64 + sin(across/49)) * cos(across/71)
        if rng.random() < edge * patch:
            candidates.append((rng.random(), [x, z, r, height]))
    for _, row in sorted(candidates)[:MAX_TREES]:
        x, z, r, height = row
        cell = x // 10, z // 10
        # Prevent extreme near-neighbor overlap while allowing interlocking crowns.
        if any(hypot(x-u, z-v) < .075 * (r+s)
               for a in range(cell[0]-1, cell[0]+2)
               for b in range(cell[1]-1, cell[1]+2)
               for u, v, s, _ in accepted[a, b]):
            continue
        accepted[cell].append(row)
        point = Point(x, z)
        refs = [ref for ref, g in woods.items() if g.covers(point)]
        for ref in refs:
            stats[ref] += 1
        stats['OSM'] += bool(refs)
        stats['class 10'] += canopy.covers(point)
        stats['class 10 only'] += not refs
        stats['east' if coordinates(x, z, center, axis)[1] > 0 else 'west'] += 1
    rows = sorted(row for items in accepted.values() for row in items)
    return rows, stats


def render_json(rows):
    return json.dumps(rows, separators=(',', ':')) + '\n'


def main():
    if any(path.exists() for path in PAUSE):
        raise SystemExit('Paused')
    inputs = load_inputs()
    rows, stats = generate(inputs)
    if not stats['east'] or not stats['west']:
        raise ValueError('Expected supported canopy on both banks')
    if any(path.exists() for path in PAUSE):
        raise SystemExit('Paused')
    TARGET.parent.mkdir(exist_ok=True)
    TARGET.write_text(render_json(rows))
    frame, center, axis, land, woods, canopy, exclusion, sampled, old_count, masks = inputs
    print('Stems', len(rows), 'baseline', old_count, 'candidates', len(sampled['tiles'][KEY]))
    print('Sample area m²', round(frame.area), 'class 10', round(canopy.area),
          'OSM wood', round(unary_union(list(woods.values())).intersection(frame).area))
    print('OSM wood IDs', sampled['sources'], 'accepted coverage', dict(sorted(stats.items())))
    print('Crossing centre', tuple(round(v, 2) for v in center.coords[0]))
    print('Canal and deck IDs', CANAL, sorted(BRIDGE), 'power lines',
          sorted(k.removeprefix('power ') for k in masks if k.startswith('power w')))


if __name__ == '__main__':
    main()
