# SPDX-License-Identifier: GPL-3.0-or-later
"""Clayton #1253 / #1600 • quick landscape, Ciudad del Saber.

Run from the root with Blender Python and Shapely after saberverde_plan.py
--write. Original artwork CC BY 4.0, database © OpenStreetMap contributors
ODbL 1.0. Existing terrain and streets remain entirely with their owners.

Coordinator's credited views, factual cues only. sabercentro 0/1 and
saberacceso 1 show shade on lawns, slender lights and a palm approach.
saberplaza 0/1 and sabermuseo 0/1 show the low planting, open sight lines
to existing red roofs and yellow edges. saberoficina 0/1 and saberacceso 0
inform the breaks for movement, stripe rhythm and verge scale. No precise
camera registration, measured dimensions, species or access status inferred.
"""
from collections import Counter, defaultdict
import json
from math import ceil, cos, dist, hypot, sin, tau
from os import environ
from pathlib import Path
from random import Random
import subprocess

import bpy
from shapely import LineString, Point, Polygon, box, union_all

ROOT = Path(__file__).resolve().parents[2]
FILE = Path(__file__).resolve()
PIN = '1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55'
CREDIT = 'Open PTY • Ciudad del Saber CC BY 4.0 • © OpenStreetMap contributors ODbL 1.0'


def guard():
    for p in (ROOT / '.cache/PAUSE', Path(environ.get('OPEN_PTY_PAUSE', '.cache/PAUSE'))):
        if p.exists() or p.is_symlink():
            raise SystemExit('Paused')


guard()
plan = json.loads(FILE.with_suffix('.plan.json').read_bytes())
assert plan['pin'] == PIN
area = plan['regions']['saberverde']
east, south = area['base']
data = plan['features']
window = area['terrainBounds']
frame = box(*window)
grid = json.loads(subprocess.check_output(
    ['node', 'scripts/centro_grade.mjs', '--lattice', *map(str, window)], cwd=ROOT))
tile = json.loads((ROOT / 'public/city/-4_-2.json').read_bytes())


def ground(x, z):
    # The viewer divides each cell from NE to SW.
    u, v = (x-grid['west'])/5, (z-grid['north'])/5
    i, j = int(u), int(v)
    a, b = u-i, v-j
    top, bottom = grid['heights'][j:j+2]
    if a+b < 1:
        return top[i]*(1-a-b) + top[i+1]*a + bottom[i]*b
    return bottom[i+1]*(a+b-1) + top[i+1]*(1-b) + bottom[i]*(1-a)


def ring(key):
    return Polygon(data[key]['points'])


def masks():
    occupied, pavement, cuts = [], [], []
    for _, _, _, rings, *_ in tile['buildings']:
        poly = Polygon(rings[0], rings[1:])
        if frame.intersects(poly):
            occupied.append(poly.buffer(0))
    for rings in tile['water']:
        occupied.append(Polygon(rings[0], rings[1:]).buffer(0))
    for i, width, _, pts in tile['roads']:
        line = LineString(pts)
        if frame.distance(line) > 15:
            continue
        pad = line.buffer(width/2 + (1 if width >= 7 else .25))
        pavement.append(pad)
        if i not in (85687352, 1206696778):
            cuts.append(pad.buffer(1.15))
    for key, f in data.items():
        t, p = f['tags'], f['points']
        if t.get('highway') == 'crossing':
            cuts.append(Point(p[0]).buffer(5))
        if key in area['refs']:
            continue
        if len(p) == 1:
            occupied.append(Point(p[0]).buffer(18 if 'artwork_type' in t else 4))
        elif 'barrier' in t or p[0] != p[-1]:
            occupied.append(LineString(p).buffer(1.5))
        else:
            occupied.append(ring(key).buffer(1))
    return union_all(occupied), union_all(pavement), union_all(cuts)


obstacles, paved, openings = masks()
counts = Counter()
parts = []
rng = Random(12531600)
# Keep additional leaf detail independent of the surveyed layout and ridge.
canopy = Random(1600)
used = []
lights = []


def shift(p, a, along, across=0):
    return p[0]+a[0]*along-a[1]*across, p[1]+a[1]*along+a[0]*across


def axis(a, b):
    d = dist(a, b)
    return (b[0]-a[0])/d, (b[1]-a[1])/d


def tone(hexcode):
    return tuple(((int(hexcode[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4)) + (1,)


class Part:
    """Named editable part. Construct in east, south, up and reflect on save."""
    def __init__(self, collection, name):
        self.collection, self.name = collection, name
        self.faces = []
        parts.append(self)

    def face(self, color, *points):
        self.faces.append((color, points))

    def solid(self, color, lo, hi, foot=True):
        if foot:
            self.face(color, *reversed(lo))
        self.face(color, *hi)
        for i in range(len(lo)):
            self.face(color, lo[i-1], lo[i], hi[i], hi[i-1])

    def post(self, color, p, q, bottom, top, r, tip, sides=6, foot=True):
        def section(c, h, radius):
            return [(c[0]+radius*cos(tau*i/sides), c[1]+radius*sin(tau*i/sides), h)
                    for i in range(sides)]
        self.solid(color, section(p, bottom, r), section(q, top, tip), foot)

    def bar(self, color, p, a, length, width, bottom, top):
        corners = [shift(p, a, i*length/2, j*width/2)
                   for i, j in ((-1,-1), (1,-1), (1,1), (-1,1))]
        self.solid(color, [(*q, bottom) for q in corners], [(*q, top) for q in corners])


# All dimensions below are estimates. Retain whole branching silhouettes
# across distance changes. Mid infill can disappear without orphaned leaves.
bark = 'Metal', '705744'
leaf = ['315e43', '427345', '557e42', '326951', '406934', '648646']
lime = ['779743', '719348', '86a34a', '5c8840']


def foliage(part, p, h, r, depth, shade, rng=rng):
    # Asymmetric flattened lobes, with a darker skirt and sunward facets.
    n = 7
    phi = rng.random()*tau
    edge, cap = [], []
    for i in range(n):
        t = phi+i*tau/n
        a = cos(t), sin(t)
        edge.append((*shift(p, a, r*rng.uniform(.85, 1)), h+depth*rng.uniform(-.14, .1)))
        cap.append((*shift(p, a, r*.61), h+depth*.66))
    for i in range(n):
        part.face(('Paint', shade), (*p, h-depth), edge[i], edge[i-1])
        part.face(('Paint', shade), edge[i-1], edge[i], cap[i], cap[i-1])
    part.face(('Paint', rng.choice(lime)), *cap)


def plant(key, p, radius, palm=False, mapped=False, mid=False):
    pt = Point(p)
    if (frame.boundary.distance(pt) < radius+1 or not frame.contains(pt)
            or pt.distance(obstacles) < radius+.4 or pt.distance(paved) < radius+.1
            or any(dist(p, q) < radius+r+.6 for q, r in used)):
        return False
    h = ground(*p)
    if any(abs(ground(*shift(p, a, 1))-h) > .065 for a in ((1,0), (-1,0), (0,1), (0,-1))):
        return False
    used.append((p, radius))
    kind = 'Palm' if palm else 'Shade'
    counts[kind] += 1
    counts[key] += 1
    part = Part('Palmas' if palm else 'Copas',
                f'{"Mid " if mid else ""}{kind} {key} · {counts[key]}')
    angle = rng.random()*tau
    a = cos(angle), sin(angle)
    trunk = min(.32, radius*.071)
    q = shift(p, a, radius*.07)
    if palm:
        y = h+rng.uniform(8.2, 11.2)
        part.post(('Concrete', '96836e'), p, q, h-.13, y, .21, .115, 7)
        part.post(('Paint', '718444'), q, q, y-.72, y+.22, .16, .23)
        for i in range(11):
            t = angle+tau*i/11
            v = cos(t), sin(t)
            r = radius*rng.uniform(.72, .91)
            rise = rng.uniform(.55, 1.24)
            tip = (*shift(q, v, r), y+rng.uniform(-1.75, -.42))
            base = (*q, y)
            keel = (*shift(q, v, r*.47), y+rise)
            color = 'Paint', rng.choice(leaf+lime)
            for side in (-1, 1):
                elbow = (*shift(q, v, r*.52, side*.155*r), y+rise-.39)
                first, last = (base, tip) if side == 1 else (tip, base)
                part.face(color, first, keel, elbow)
                part.face(color, keel, last, elbow)
                rib = (*keel[:2], keel[2]-.13)
                part.face(color, elbow, rib, first)
                part.face(color, elbow, last, rib)
    else:
        y = h+3.8+radius*rng.uniform(.72, 1.02)
        part.post(bark, p, q, h-.13, y-.7, trunk*1.28, trunk*.58)
        shade = rng.choice(leaf)
        # Broad shade on the two recreation lawns only. Fit the entire
        # canopy inside the setback, including the lean of the trunk.
        lawn = key in ('w300885893', 'w678917547')
        spread = min(1.4*radius, 6.85, pt.distance(paved)-.1,
                     pt.distance(obstacles)-.4) if lawn else radius
        for i in range(3):
            t = angle+tau*i/3
            c = shift(q, (cos(t), sin(t)), spread*.36)
            level = y+radius*rng.uniform(-.16, .31)
            part.post(bark, q, c, y-1.65, level, trunk*.62, trunk*.26, 4, foot=False)
            foliage(part, c, level, spread*.57, radius*.45, shade if i else rng.choice(leaf))
            if lawn:
                # Lower limbs fill the gaps between forks without raising
                # the treetop. Keep each limb and its leaves in the tree LOD.
                t += tau/6 + canopy.uniform(-.18, .18)
                c = shift(p, (cos(t), sin(t)), spread*.46)
                level = y-radius*canopy.uniform(.16, .25)
                part.post(bark, q, c, y-2.3, level, trunk*.49, trunk*.2, 4, foot=False)
                foliage(part, c, level, spread*.53, radius*.32, canopy.choice(leaf[:4]), canopy)
        if lawn:
            counts['broadened crowns'] += 1
    if mapped:
        counts['survey trees'] += 1
    return True


def landscape():
    # Forecourt nodes are fixed. Fit a small crown or omit a tight node.
    for key in area['refs']:
        if data[key]['tags'].get('natural') == 'tree':
            p = data[key]['points'][0]
            r = min(2.2, Point(p).distance(obstacles)-.46)
            if r >= 1.1:
                plant(key, p, r, mapped=True)
    # Keep the playing lawns open. Pair palms only along the Carlos Lara
    # sidewalks. Put wider branching shade on the outer path returns.
    for key, start in [('w300885893', 2), ('w678917547', 0)]:
        lawn = ring(key)
        pts = data[key]['points']
        for i in range(4):
            u, v = pts[i:i+2]
            a = axis(u, v)
            side = 1 if lawn.contains(Point(shift(u, a, 5, 2))) else -1
            palm = i == start
            n = round(dist(u, v)/(15 if palm else 17))
            for j in range(n):
                s = (j+rng.uniform(.4, .6))*dist(u, v)/n
                r = rng.uniform(2.85, 3.4) if palm else rng.uniform(4, 6)
                p = shift(u, a, s, side*(5.15 if palm else r+rng.uniform(1.7, 4)))
                if lawn.contains(Point(p)):
                    plant(key, p, r, palm, mid=(j%2 == 1 and not palm))
    # Use only mapped greens inside the survey. Screen pitches, fences,
    # parking, adjacent plots and the full road shoulders before planting.
    for key, limit in [('w1348034077', 4), ('w1387598108', 9), ('w225959150', 28)]:
        patch = ring(key).intersection(frame).buffer(-6)
        x, z, u, v = patch.bounds
        for _ in range(900):
            if counts[key] == limit:
                break
            p = rng.uniform(x, u), rng.uniform(z, v)
            if patch.contains(Point(p)):
                plant(key, p, rng.uniform(3.6, 5.7), mid=counts[key]%4 != 0)


def details():
    # Stay within the open part of the mapped outdoor seating polygon.
    key = 'w1202990398'
    start, end = data[key]['points'][:2]
    a = axis(start, end)
    metal = 'Metal', '3d524e'
    wood = 'Paint', 'ab6940'
    for u, v in [(6, 3.4), (6, 9), (10.4, 6.7)]:
        p = shift(start, a, u, v)
        assert ring(key).contains(Point(p).buffer(1.55))
        assert Point(p).distance(obstacles) > 2 and Point(p).distance(paved) > 2
        assert min(dist(p, q) for q, _ in used) > 2.4
        part = Part('Plaza', f'Near {key} · mesa {u} {v}')
        h = ground(*p)
        for offset in (-.88, 0, .88):
            q = shift(p, a, 0, offset)
            y = h+(.46 if offset else .77)
            for side in (-.57, .57):
                leg = shift(q, a, side)
                part.bar(metal, leg, a, .095, .28, ground(*leg)-.05, y-.055)
            if offset:
                for slat in (-.113, .113):
                    part.bar(wood, shift(q, a, 0, slat), a, 1.67, .205, y-.064, y)
                counts['benches'] += 1
            else:
                part.bar(('Concrete', 'dec6a6'), p, a, 1.78, .78, y-.085, y)
                counts['tables'] += 1

    # Small, broken planting groups and slim lights on the lawn side
    # of retained paths. Keep the four corners and door axes open.
    for key, edge in [('w300885893', 1), ('w678917547', 2),
                      ('w300885893', 3), ('w678917547', 1)]:
        start, end = data[key]['points'][edge:edge+2]
        a = axis(start, end)
        n = round(dist(start, end)/27)
        for j in range(n):
            p = shift(start, a, (j+.5)*dist(start, end)/n, -2.65)
            if not ring(key).contains(Point(p)):
                p = shift(p, a, 0, 5.3)
            if (Point(p).distance(paved) < 1 or Point(p).distance(obstacles) < 3
                    or any(dist(p, q) < r+1 for q, r in used)):
                continue
            h = ground(*p)
            pole = Part('Paseos', f'Near {key} · luz {edge}.{j}')
            pole.post(metal, p, p, h-.12, h+3.86, .077, .05)
            pole.post(('Concrete', 'c6bba3'), p, p, h-.12, h+.18, .18, .14)
            pole.bar(metal, p, a, .32, .68, h+3.83, h+3.93)
            pole.bar(('Glass', 'fff1c7'), p, a, .27, .6, h+3.78, h+3.84)
            lights.append(p)
            counts['lights'] += 1
    for key in ('w1202990399', 'w1348034077'):
        a = axis(*data[key]['points'][:2])
        poly = ring(key).buffer(-1.25)
        x, z, u, v = poly.bounds
        beds = []
        for _ in range(120):
            if len(beds) >= 4:
                break
            p = rng.uniform(x, u), rng.uniform(z, v)
            if (not poly.contains(Point(p)) or Point(p).distance(paved) < 2
                    or Point(p).distance(obstacles) < 2
                    or any(dist(p, q) < 2 for q, _ in used)
                    or any(dist(p, q) < 3.5 for q in beds)):
                continue
            beds.append(p)
            part = Part('Paseos', f'Near {key} · macizo {len(beds)}')
            for s in (-.55, 0, .55):
                q = shift(p, a, s)
                foliage(part, q, ground(*q)+.25, .65, .46, rng.choice(leaf))
            counts['beds'] += 1


def verge_planting():
    # Estimated short, layered groups like the plaza and office verges.
    # Leave the lawn centres and the sight lines through both crossings open.
    plants = Random(9512444692)
    for key, frontage, side in [('w300885893', 2, -1), ('w678917547', 0, 1)]:
        lawn = ring(key)
        pts = data[key]['points']
        for turn in (-1, 1):
            for edge in (frontage, (frontage+turn)%4):
                u, v = pts[edge:edge+2]
                a = axis(u, v)
                for offset in ((15, 30) if edge == frontage else (8, 23)):
                    s = offset if (turn < 0) == (edge == frontage) else dist(u, v)-offset
                    p = shift(u, a, s, side*3.85)
                    # Reserve the whole bed including the outermost leaves.
                    bed = Polygon([shift(p, a, x, z) for x, z in
                                   ((-2.8,-1), (2.8,-1), (2.8,1), (-2.8,1))])
                    if (not lawn.contains(bed) or bed.intersects(openings)
                            or bed.distance(paved) < 1 or bed.distance(obstacles) < 2
                            or any(bed.distance(Point(q)) < 1 for q in lights)
                            or any(bed.distance(Point(q)) < 1.5 for q, _ in used)):
                        continue
                    part = Part('Paseos', f'Mid {key} · orla {edge}.{turn}.{offset}')
                    # Darker, higher shrubs behind a low clipped border.
                    for n, step, inset, height, palette in (
                            (4, 1.29, .33, .77, leaf), (5, 1.05, -.42, .39, lime)):
                        shade = plants.choice(palette)
                        for j in range(n):
                            q = shift(p, a, (j-(n-1)/2)*step, side*inset)
                            h = height*plants.uniform(.86, 1.08)
                            rows = []
                            for scale, rise in ((.72, -.09), (1, h*.62), (.63, h)):
                                row = []
                                for i in range(6):
                                    t = i*tau/6
                                    c = shift(q, a, scale*step*.64*cos(t), scale*.62*sin(t))
                                    row.append((*c, ground(*c)+rise))
                                rows.append(row)
                            base, rim, top = rows
                            for i in range(6):
                                part.face(('Paint', shade), base[i-1], base[i], rim[i], rim[i-1])
                                part.face(('Paint', shade), rim[i-1], rim[i], top[i], top[i-1])
                            part.face(('Paint', plants.choice(lime)), *top)
                    counts['verge beds'] += 1


class Street:
    """Sample src/geometry.js Batch.street, including simplified tile joints."""
    def __init__(self, key):
        self.key = key
        _, width, bridge, pts = next(r for r in tile['roads'] if 'w'+str(r[0]) == key)
        assert not bridge and width == plan['widths'][key]
        self.width = width
        self.line = LineString(pts)
        self.segments = []
        for p, q in zip(pts, pts[1:]):
            a = axis(p, q)
            length = dist(p, q)
            n = ceil(length/12)
            for i in range(n):
                start = length*i/n - (.09*width if i == 0 else 0)
                end = length*(i+1)/n + (.09*width if i+1 == n else 0)
                levels = [ground(*shift(p, a, s, d)) + .32 + .015*width
                          for s in (start, end) for d in (-width/2, width/2)]
                self.segments.append((shift(p, a, start), a, end-start, levels))

    def top(self, p):
        heights = []
        for origin, a, length, levels in self.segments:
            x, z = p[0]-origin[0], p[1]-origin[1]
            u = (x*a[0]+z*a[1])/length
            v = .5+(z*a[0]-x*a[1])/self.width
            if 0 <= u <= 1 and 0 <= v <= 1:
                l, r, m, n = levels
                heights.append(l*(1-u-v)+m*u+r*v if u+v <= 1 else
                               n*(u+v-1)+m*(1-v)+r*(1-u))
        return max(heights, default=-100)

    def crossing(self, key):
        p = data[key]['points'][0]
        s = self.line.project(Point(p))
        center = self.line.interpolate(s).coords[0]
        assert dist(center, p) < .25
        a = axis(*(self.line.interpolate(s+i).coords[0] for i in (-2, 2)))
        part = Part('Cruces', f'Mid {self.key} · paso {key}')
        n = self.width+1
        for i in range(n):
            d = (i-(n-1)/2)*.79
            # A thin contrast keyline keeps white paint legible over the
            # pale base. Only the stripe footprint receives geometry.
            for col, length, width, lift in [('706d5e', 2.72, .445, .018),
                                              ('fffdf2', 2.6, .34, .033)]:
                corners = [shift(center, a, u*length/2, d+v*width/2)
                           for u, v in ((-1,-1), (1,-1), (1,1), (-1,1))]
                vertices = [(*q, self.top(q)+lift) for q in corners]
                assert min(y-ground(x, z) for x, z, y in vertices) > .3
                part.face(('Paint', col), *vertices)
            counts['stripes'] += 1
        counts['crossings'] += 1

    def edges(self, start, end):
        # Follow the actual outer lane, stop for every return and crossing.
        # Leave the centreline and sidewalk to the original city tile.
        for side in (-1, 1):
            part = Part('Cruces', f'Mid {self.key} · borde {side}')
            for s in range(start, end, 3):
                p, q = (self.line.interpolate(s+i).coords[0] for i in (0, 3))
                a = axis(p, q)
                half = self.width/2
                points = [shift(c, a, 0, side*(half+d)) for c, d in
                          ((p,.04), (q,.04), (q,.26), (p,.26))]
                poly = Polygon(points)
                if openings.intersects(poly) or obstacles.intersects(poly):
                    continue
                levels = [self.top(shift(c, a, 0, side*(half-.14))) for c in (p,q,q,p)]
                if min(levels) < 0:
                    continue
                if side < 0:
                    points.reverse()
                    levels.reverse()
                part.solid(('Paint', 'efb626'),
                           [(*v, h-.19) for v, h in zip(points, levels)],
                           [(*v, h+.115) for v, h in zip(points, levels)])
                counts['curb m'] += 3
            # Remove both internal end caps where successive runs meet.
            incidence = Counter(frozenset(face) for _, face in part.faces)
            part.faces = [(c, f) for c, f in part.faces if incidence[frozenset(f)] == 1]


def arrivals():
    for key, start, end in [('w85687352', 19, 166), ('w1206696778', 31, 121)]:
        street = Street(key)
        for k in area['refs']:
            f = data[k]
            if f['tags'].get('highway') == 'crossing' and f['points'][0] in data[key]['points']:
                street.crossing(k)
        street.edges(start, end)
        if key == 'w1206696778':
            # Arrival between n11155271570 and n11155271573. Leave the
            # middle of the pavilion frontage free as an access reserve.
            street.edges(292, 325)
            for s in (294, 316, 326):
                c, q = (street.line.interpolate(s+i).coords[0] for i in (0, 1))
                plant(key, shift(c, axis(c, q), 0, -11.6), 2.65, palm=True)


def material(name, rgba):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    mat.diffuse_color = rgba
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = rgba
    shader.inputs['Roughness'].default_value = .76
    mat.use_backface_culling = False
    return mat


def mesh_object(name, collection, vertices, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    assert not mesh.validate(), name
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return mesh


def build():
    guard()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene['credit'] = CREDIT
    scene['scope'] = 'Quick • Clayton #1253 / #1600 • estimated landscaping and display grade'
    scene['base'] = area['base']
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'
    # Factory workspaces include a file browser with a machine-specific path.
    for screen in bpy.data.screens:
        for panel in screen.areas:
            for space in panel.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    space.params.directory = b'/' * len(space.params.directory)
                    space.params.directory = b'//'
    blend = FILE.with_suffix('.blend')
    export = FILE.with_suffix('.glb')
    assert not blend.is_symlink() and not export.is_symlink()
    # Keep complete skyline trees through the last distance change.
    # On sloping ground a small uphill tree can set the silhouette.
    crowns = [part for part in parts if part.collection in ('Palmas', 'Copas')]
    peaks = [(max(y for _, face in tree.faces for _, _, y in face), tree) for tree in crowns]
    ridge = max(y for y, _ in peaks)
    for y, tree in peaks:
        if y >= ridge - .8:
            tree.name = tree.name.removeprefix('Mid ')
    heights = [y for part in parts for _, face in part.faces for _, _, y in face]
    datum = min(heights)
    scene['groundM'] = datum
    scene['heightM'] = max(heights)-datum
    materials, collections = {}, {}
    batches = defaultdict(list)
    lod = Counter()
    for part in parts:
        if not part.faces:
            continue
        if part.collection not in collections:
            coll = bpy.data.collections.new(part.collection)
            scene.collection.children.link(coll)
            collections[part.collection] = coll
        vertices, faces, slots = {}, [], {}
        for color, face in part.faces:
            slots.setdefault(color, len(slots))
            faces.append([vertices.setdefault((x-east, south-z, h-datum), len(vertices))
                          for x, z, h in reversed(face)])
        mesh = mesh_object(part.name, collections[part.collection], list(vertices), faces)
        for key in slots:
            if key not in materials:
                materials[key] = material(' '.join(key), tone(key[1]))
            mesh.materials.append(materials[key])
        for polygon, (key, _) in zip(mesh.polygons, part.faces):
            polygon.material_index = slots[key]
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            group, color = part.faces[tri.polygon_index][0]
            points = tuple(tuple(mesh.vertices[i].co) for i in tri.vertices)
            assert tri.area > 1e-7, part.name
            batches[group].append((points, tone(color)))
        n = len(mesh.loop_triangles)
        lod['near'] += n
        if not part.name.startswith('Near '):
            lod['mid'] += n
            if not part.name.startswith('Mid '):
                lod['far'] += n
    guard()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=False, copy=True)
    # Group native triangles in memory only. The near GLB uses linear
    # vertex colours and has one primitive per material family.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert set(batches) == {'Concrete', 'Glass', 'Metal', 'Paint'}
    for group, triangles in sorted(batches.items()):
        vertices, faces, colors = {}, [], []
        for points, rgba in triangles:
            faces.append([vertices.setdefault(p, len(vertices)) for p in points])
            colors.extend(rgba*3)
        mesh = mesh_object(group, bpy.context.scene.collection, list(vertices), faces)
        mesh.materials.append(material(group, (1, 1, 1, 1)))
        attr = mesh.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='CORNER')
        attr.data.foreach_set('color', colors)
        mesh.color_attributes.active_color = attr
    guard()
    bpy.ops.export_scene.gltf(filepath=str(export), export_format='GLB',
                              export_copyright=CREDIT, export_vertex_color='ACTIVE',
                              export_texcoords=False, export_animations=False, export_yup=True)
    raw = export.read_bytes()
    doc = json.loads(raw[20:20+int.from_bytes(raw[12:16], 'little')])
    primitives = [p for m in doc['meshes'] for p in m['primitives']]
    assert len(primitives) == 4 and all('COLOR_0' in p['attributes'] for p in primitives)
    assert not doc.get('images') and not doc.get('textures')
    assert sum(doc['accessors'][p['indices']]['count'] for p in primitives) == lod['near']*3
    print('saberverde', area['base'], 'groundM', round(datum, 5),
          'heightM', round(max(heights)-datum, 5), 'triangles', dict(lod))
    print(dict(counts))


if __name__ == '__main__':
    landscape()
    details()
    arrivals()
    verge_planting()
    build()
