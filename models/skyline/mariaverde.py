# SPDX-License-Identifier: GPL-3.0-or-later
# 2027-01-01: extend tapered verges and layer golf-edge planting.
"""Santa María #911 / #1601, quick street planting. Run from the repo root.

mariagolf 0–1: spreading shade and irregular hedge ends. mariagreen 0–1:
low broadleaf understory and open road sight lines. mariaeste 0–1: clipped
screens with crowns above. marianorte 0–1: paired, graduated palm rows.
Local form references only. No frame locates a specific plant in this patch.
All spacing, setbacks, access gaps, planting, species and grades estimated.
"""
from collections import Counter
import json
from math import cos, sin, tau, hypot, floor
import os
from pathlib import Path
from random import Random
from subprocess import check_output

import bpy
from shapely import LineString, Point, Polygon, box, prepare, union_all
from shapely.ops import nearest_points

SITE = Path(__file__).resolve()
ROOT = SITE.parents[2]
PLAN = json.loads(SITE.with_suffix('.plan.json').read_bytes())
assert PLAN['pin'] == '1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55'
AREA = PLAN['regions']['mariaverde']
X, Z = AREA['base']
FRAME = box(*AREA['terrainBounds'])
R = Random(9111601)
counts = Counter()
parts = {}
CREDIT = ('Open PTY · Santa María · CC BY 4.0 artwork. © OpenStreetMap contributors, ODbL 1.0. '
          'Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH '
          '2014-2018 provided under COPERNICUS by the European Union and ESA, all rights reserved. '
          'The organisations in charge of the Copernicus programme by law or by delegation do not incur '
          'any liability for any use of the Copernicus WorldDEM-30.')


def guard():
    for path in (ROOT/'.cache/PAUSE', Path(os.getenv('OPEN_PTY_PAUSE', '.cache/PAUSE'))):
        if path.exists() or path.is_symlink():
            raise SystemExit('Paused')


guard()
# All display cells here have 5 m or 50 m spacing and the same NE-SW split.
grid = json.loads(check_output(['node', 'scripts/centro_grade.mjs', '--lattice',
                               *map(str, AREA['terrainBounds'])], cwd=ROOT))


def ground(x, z):
    u, v = (x-grid['west'])/5, (z-grid['north'])/5
    i, j = floor(u), floor(v)
    a, b = u-i, v-j
    nw, ne = grid['heights'][j][i:i+2]
    sw, se = grid['heights'][j+1][i:i+2]
    return (nw*(1-a-b)+ne*a+sw*b if a+b < 1 else se*(a+b-1)+ne*(1-b)+sw*(1-a))


def way(key):
    return LineString(PLAN['features'][key]['points'])


def clearance():
    # Include the visible shoulders, segment overlaps, and unsimplified OSM
    # bends. Reserve extra space for ramps, lot mouths and missing crossings.
    avoid, lots, roads = [], [], []
    bounds = FRAME.buffer(35)

    def street(line, width):
        if bounds.intersects(line):
            margin = 17 if width >= 9 else (2.45 if width >= 7 else 2)
            avoid.append(line.buffer(width/2 + margin))
            roads.append(line)

    for tile in PLAN['clearanceTiles']:
        data = json.loads((ROOT/'public/city'/f'{tile}.json').read_bytes())
        for _, width, _, points in data['roads']:
            street(LineString(points), width)
        for _, _, _, rings, *_ in data['buildings']:
            plot = Polygon(rings[0])
            if bounds.intersects(plot):
                lots.append(plot)
                avoid.append(plot.buffer(5))
        for rings in data['water']:
            avoid.append(Polygon(rings[0]).buffer(2.5))
        for x, z, r, *_ in data.get('trees', []):
            avoid.append(Point(x, z).buffer(r/10+1))

    for k, item in PLAN['features'].items():
        t, p = item['tags'], item['points']
        if len(p) == 1:
            avoid.append(Point(p[0]).buffer(13))
        elif 'highway' in t:
            street(way(k), PLAN['widths'][k])
            if t['highway'].startswith('motorway'):
                avoid.append(way(k).buffer(25))
        elif 'waterway' in t:
            avoid.append(way(k).buffer(5))
        elif 'barrier' in t:
            avoid.append(way(k).buffer(1.5))
        elif t.get('natural') in ('water', 'sand') or t.get('amenity') or t.get('leisure') == 'swimming_pool':
            avoid.append(Polygon(p).buffer(2.5))

    # Unmapped entrances remain uncertain. Keep a broad gap from each
    # nearby plot to the facing street, including across a possible walk.
    streets = union_all(roads)
    for plot in lots:
        a, b = nearest_points(plot.centroid, streets)
        if a.distance(b) < 85:
            avoid.append(LineString([a, b]).buffer(6))
    clear = FRAME.buffer(-1).difference(union_all(avoid))
    prepare(clear)
    return clear


CLEAR = clearance()
# Linear RGB, kept identical for Blender materials and GLB vertex colours.
# Four opaque batches, even for the conventional Glass and Metal slots.
PALETTE = {
    'Concrete': {'bark': (.235, .165, .101), 'ring': (.39, .325, .226),
                 'trunk': (.136, .103, .063), 'neck': (.193, .252, .081)},
    'Glass': {'palm': (.052, .202, .093), 'sea': (.037, .143, .091),
              'sun': (.18, .36, .098), 'jade': (.082, .266, .139)},
    'Metal': {'shade': (.038, .125, .047), 'leaf': (.115, .245, .052),
              'fern': (.073, .196, .048), 'lime': (.247, .39, .087)},
    'Paint': {'sod': (.211, .389, .124), 'mat': (.285, .446, .153),
              'grass': (.116, .275, .071), 'edging': (.43, .411, .343),
              'reed': (.331, .402, .109), 'rush': (.177, .32, .082)}
}


class Part:
    def __init__(self):
        self.verts, self.faces, self.colors = [], [], []

    def add(self, color, points, faces):
        start = len(self.verts)
        self.verts.extend(points)
        for face in faces:
            # [east,south,height] becomes [east,north,height] in Blender.
            self.faces.append(tuple(start+i for i in reversed(face)))
            self.colors.append(color)


def part(area, label, lod=''):
    key = (area, lod + label)
    if key not in parts:
        parts[key] = Part()
    return parts[key]


def ring(x, z, h, rx, rz, n, angle):
    return [(x+rx*cos(angle+i*tau/n), z+rz*sin(angle+i*tau/n), h) for i in range(n)]


def loft(mesh, color, sections, caps=True):
    n = len(sections[0])
    faces = [tuple(reversed(range(n)))] if caps else []
    for j in range(len(sections)-1):
        for i in range(n):
            a, b = j*n+i, j*n+(i+1) % n
            faces.append((a, b, b+n, a+n))
    if caps:
        faces.append(tuple(range(n*(len(sections)-1), n*len(sections))))
    mesh.add(color, sum(sections, []), faces)


def stem(mesh, color, start, end, r, tip, n=5):
    loft(mesh, color, [ring(*start, r, r, n, .2), ring(*end, tip, tip, n, .2)])


def blade(mesh, color, root, angle, reach, width, arch, fall, split=False):
    # Folded, tapered blade with a raised spine and hanging tip.
    x, z, y = root
    c, s = cos(angle), sin(angle)

    def p(u, v, h):
        return (x+c*u-s*v, z+s*u+c*v, y+h)
    d = reach*.51
    if split:
        # Short pinnae fan down on both sides of the central rib.
        mesh.add(color, [root, p(d, -width, fall*.35), p(d, width, fall*.35),
                         p(reach, 0, fall)],
                 [(0, 1, 2), (1, 3, 2), (0, 3, 1), (0, 2, 3)])
        return
    mesh.add(color, [root, p(d, -width, arch*.62), p(d, 0, arch),
                     p(d, width, arch*.7), p(reach, 0, fall), p(d, 0, arch*.36)],
             [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3),
              (0, 5, 1), (0, 3, 5), (1, 5, 4), (5, 3, 4)])


trees = []


def tree(area, x, z, size, palm=True):
    radius = size*.37 if palm else size*.56
    if not CLEAR.contains(Point(x, z).buffer(radius+.12)):
        return
    if any(hypot(a-x, b-z) < radius+r+.8 for a, b, r in trees):
        return
    trees.append((x, z, radius))
    y = ground(x, z)
    angle = R.random()*tau
    dx, dz = .24*cos(angle), .24*sin(angle)
    top = x+dx, z+dz, y+size*.78
    foot = (x, z, y-.14)
    if palm:
        counts['palms'] += 1
        stem(part(area, 'Palm shafts'), 'bark', foot, top, .29, .16)
        stem(part(area, 'Swollen feet', 'Mid '), 'ring', foot, (x, z, y+.72), .42, .26, 7)
        stem(part(area, 'Crown shafts', 'Mid '), 'neck',
             (x+dx*.88, z+dz*.88, y+size*.676), top, .2, .29, 7)
        for j in range(4):
            t = .18+j*.15
            u, v, h = x+dx*t, z+dz*t, y-.14+(size*.78+.14)*t
            r = .29-.13*t
            # Tuck both edges inside the tapered shaft.
            loft(part(area, 'Leaf scars', 'Near '), 'ring',
                 [ring(u, v, h+dh, r+dr, r+dr, 5, .2)
                  for dh, dr in [(-.062, -.008), (0, .028), (.035, -.008)]], caps=False)
        for i in range(13):
            a = angle+i*tau/5+(i//5)*.54
            if i < 5:
                lod, span, arch, drop = '', .33, .105, -.165
            elif i < 10:
                lod, span, arch, drop = ('Mid ' if i >= 8 else ''), .295, .15, -.054
            else:
                lod, span, arch, drop = 'Near ', .17, .18, .13
            length = size*span*R.uniform(.88, 1.025)
            shade = R.choice(('palm', 'sea', 'jade') if i < 8 else ('jade', 'sun'))
            blade(part(area, 'Arching fans', lod), shade, top, a, length,
                  size*.058, size*arch, size*drop*R.uniform(.74, 1.14))
            if i < 10:
                for sign in (-1, 1):
                    p = (top[0]+length*.51*cos(a), top[1]+length*.51*sin(a), top[2]+size*arch)
                    blade(part(area, 'Split tips', 'Near '), shade, p, a+sign*.42,
                          length*.48, .16, 0, size*(drop-arch)*.89, split=True)
    else:
        counts['broadleaf'] += 1
        stem(part(area, 'Shade trees'), 'trunk', foot, top, .39, .19)
        for i in range(4):
            a = angle+i*tau/3
            reach = 0 if i == 0 else size*.235
            u, v = top[0]+reach*cos(a), top[1]+reach*sin(a)
            h = top[2] if not i else top[2]-size*R.uniform(.07, .2)
            r = size*(.41 if not i else .257)
            # Keep the branching silhouette in distant views of the lawn.
            lod = ''
            if i:
                stem(part(area, 'Forks', lod), 'trunk', (x, z, y+size*.37), (u, v, h), .16, .09)
            loft(part(area, 'Spreading crowns', lod), R.choice(('shade', 'fern', 'leaf')), [
                ring(u, v, h-r*.44, r*.51, r*.43, 7, a),
                ring(u, v, h, r, r*.91, 7, a+.13),
                ring(u, v, h+r*.5, r*.58, r*.55, 7, a+.22)])


def beside(line, distance, offset):
    p = line.interpolate(distance)
    a, b = line.interpolate(max(0, distance-2)), line.interpolate(distance+2)
    ratio = offset / a.distance(b)
    return p.x-(b.y-a.y)*ratio, p.y+(b.x-a.x)*ratio


beds = []
screens = []
understory = []


def border(area, line, start, offset, length, half, height):
    # Short separate sections leave gaps through the screen. Check the
    # whole bed including its ends, blades and intervening chords.
    p, q = beside(line, start, offset), beside(line, start+length, offset)
    axis = LineString([p, q])
    footprint = axis.buffer(half+.85)
    # Golf screens grow through the existing turf mounds.
    hedge = height > .25
    obstacles = screens if hedge and area == 'Golf verge' else beds
    if not CLEAR.contains(footprint) or any(footprint.intersects(b) for b in obstacles):
        return
    if height > .25 and any(axis.distance(Point(x, z)) < half+1 for x, z, _ in trees):
        return
    length = axis.length
    if length < 4:
        return
    beds.append(footprint)
    if hedge:
        screens.append(footprint)
        if area != 'Path approach':
            height *= 1.13
    counts['hedges' if hedge else 'turf'] += 1
    # Screens and grass define the edge of the road at all distances.
    lod = ''
    mesh = part(area, 'Clipped screens' if hedge else 'Grass cushions', lod)
    shade = R.choice(('shade', 'fern', 'leaf') if hedge else ('sod', 'mat'))
    slices = max(3, round(length/3))
    sections = []
    for i in range(slices+1):
        s = length*i/slices
        taper = .68 if i in (0, slices) else R.uniform(.87, 1)
        w = (half + (.23 if hedge else 0))*taper
        h = height*R.uniform(.92, 1.06)
        if hedge and i in (0, slices):
            h *= .84
        profile = [(-.8*w, -.12), (.8*w, -.12), (w, h*.73),
                   (.72*w, h), (-.74*w, h*.97), (-w, h*.66)]
        section = []
        for v, rise in profile:
            x, z = beside(axis, s, v)
            section.append((x, z, ground(x, z)+rise))
        sections.append(section)
    loft(mesh, shade, sections)
    if hedge and height > 1.3:
        # Tall broad leaves break up the clipped hedge on its street side.
        side = -1 if offset > 0 else 1
        for t in (.15, .26, .71):
            understory.append((area, *beside(axis, t*length, side*(half+.23))))
    for j in range(1, slices):
        s = length*(j+R.uniform(-.3, .3))/slices
        if hedge:
            x, z = beside(axis, s, half*R.choice((-.86, .86)))
            h = ground(x, z)+height*R.uniform(.42, .67)
            loft(part(area, 'New growth', 'Near '), R.choice(('fern', 'leaf', 'lime')), [
                ring(x, z, h-.23, .36, .35, 5, .1), ring(x, z, h+.17, .69, .58, 5, .4),
                ring(x, z, h+height*.39, .31, .29, 5, .6)])
        elif j % 2 or area == 'Pond':
            x, z = beside(axis, s, half*R.uniform(-.53, .53))
            tuft(area, x, z, .66 if area == 'Pond' else .43)


def tuft(area, x, z, h):
    counts['tufts'] += 1
    a = R.random()*tau
    for i in range(5):
        blade(part(area, 'Sedges and rosettes', 'Near '),
              R.choice(('reed', 'rush', 'sun') if area == 'Pond' else ('leaf', 'lime', 'fern')),
              (x, z, ground(x, z)-.04), a+tau*i/5, h*R.uniform(.5, 1), h*.2,
              h*.76, h*R.uniform(.51, 1.54))


def verge(area, line, start, end, inner, outer):
    # A low continuous apron under the higher turf cushions and shrubs.
    # Restrict each span to the clear envelope, including on bends.
    runs = [[]]
    previous = None
    for s in range(start, end+1, 4):
        across = LineString([beside(line, s, inner), beside(line, s, outer)])
        if previous is not None:
            span = previous.union(across).convex_hull
            if CLEAR.contains(span) and span.area > 1.5*(outer-inner):
                if not runs[-1]:
                    runs[-1].append(previous)
                runs[-1].append(across)
            elif runs[-1]:
                runs.append([])
        previous = across

    for run in runs:
        if len(run) < 4:
            continue
        grass, edge = [], []
        for j, across in enumerate(run):
            inset = (outer-inner)*(.27 if j in (0, len(run)-1) else 0)

            def profile(lo, hi, rise):
                section = []
                for d, h in [(lo, -.09), (hi, -.09), (hi, rise), (lo, rise)]:
                    p = across.interpolate(d)
                    section.append((p.x, p.y, ground(p.x, p.y)+h))
                return section

            grass.append(profile(inset+.18, across.length-inset, .067))
            edge.append(profile(inset, inset+.18, .135))
        loft(part(area, 'Tapered verges'), 'grass', grass)
        loft(part(area, 'Bed edging', 'Mid '), 'edging', edge)
        counts['verges'] += 1


def golf_screen(line, start, end):
    # Stagger smaller shade trees in the long breaks between mature
    # crowns. Keep the screens discontinuous even on open stretches.
    for s in range(start+13, end-6, 18):
        tree('Golf verge', *beside(line, s, 14.6), R.uniform(6.6, 8.3), False)
    for s in range(start+3, end-10, 39):
        length = min(end-s, R.uniform(25, 31))
        border('Golf verge', line, s, 8.35, length, 1.27, R.uniform(1.63, 2.14))


def plant():
    # Distances along the projected ways, in metres. Positive offsets
    # point to the outside of each one-way pair in the east/south grid.
    boulevard = [('w180572126', 31, 369), ('w180572156', 438, 784)]
    for key, start, end in boulevard:
        line = way(key)
        for s in range(start, end, 14):
            # Slightly shorter palms near the junction, open crown spacing.
            h = 8.4+min(1, (s if key == 'w180572126' else 811-s)/220)*2.65
            tree('Boulevard', *beside(line, s, R.uniform(10.7, 11.3)), h+R.uniform(-.6, .6))
        for s in range(start, end-18, 27):
            border('Boulevard', line, s, 9.4, R.uniform(15, 21), 1.8, .128)
    guard()
    # Small clusters, solely in mapped grass. Leave the centre of each
    # lawn open and avoid filling the air above the junctions.
    for key in ('w1290134070', 'w1290134072', 'w1290134076', 'w1290134077', 'w1286830092'):
        lawn = Polygon(way(key).coords)
        edge = lawn.buffer(-6).boundary
        for i in range(3):
            p = edge.interpolate(.11+i*.34, normalized=True)
            tree('Lawns', p.x, p.y, R.uniform(6.7, 9.5), False)

    cross = [('w180572140', 501, 682), ('w180572141', 647, 821),
             ('w180572140', 762, 1060), ('w180572141', 306, 544)]
    for key, start, end in cross:
        line = way(key)
        for s in range(start, end, 36):
            tree('Cross street', *beside(line, s, 13.8), R.uniform(7.5, 10.5), s % 3 == 0)
            border('Cross street', line, s+4, 8.7, R.uniform(13, 23), .96, R.uniform(1.32, 2.03))

    # Residential one-way pair, mostly on the open inside of the curve.
    # The other shoulder backs on a stream and wall. Leave it clear
    # wherever the setback cannot contain a complete crown or bed.
    garden = [('w366213779', 220, 850), ('w366213780', 849, 1180)]
    for key, start, end in garden:
        line = way(key)
        for i, s in enumerate(range(start, end, 18)):
            palm = i % 7 not in (3, 4)
            tree('Garden drive', *beside(line, s, 14.8 if not palm else 11.2),
                 R.uniform(8.4, 11) if palm else R.uniform(7, 9.8), palm)
        for i, s in enumerate(range(start, end, 31)):
            border('Garden drive', line, s, 8.6, R.uniform(14, 24), .92,
                   .14 if i % 4 == 1 else R.uniform(1.17, 2.23))

    # Two approaches to the footway at w694306788. Keep the house side
    # of the drives open, including the full return and the blind bend.
    for key, side in [('w572285833', 1), ('w572285832', -1)]:
        line = way(key)
        for s in range(18, 153, 16):
            tree('Path approach', *beside(line, s, side*10.8), R.uniform(7.6, 9.3))
        for s in range(16, 141, 27):
            border('Path approach', line, s, side*8.2, 16, .75, R.uniform(.72, 1.31))
    guard()
    golf = [('w652392565', 41, 468), ('w652392563', 94, 477)]
    for key, start, end in golf:
        line = way(key)
        for i, s in enumerate(range(start, end, 37)):
            if i % 3:
                tree('Golf verge', *beside(line, s, 13), R.uniform(6.2, 9.9), False)
            border('Golf verge', line, s+4, 7.9, R.uniform(14, 24), 2.25, .155)

    # Dry side only, no new water surface, retaining wall or course line.
    pond = way('w254084169')
    for s in [*range(0, 113, 15), *range(295, 367, 15)]:
        border('Pond', pond, s, -6.1, 10, 1.22, .18)
    for s in range(0, 376, 5):
        x, z = beside(pond, s, -4.1)
        if CLEAR.contains(Point(x, z).buffer(.94)):
            tuft('Pond', x, z, R.uniform(.62, .87))

    for area, x, z in understory:
        if CLEAR.contains(Point(x, z).buffer(.87)):
            tuft(area, x, z, R.uniform(.68, .83))
    # Append after the original seeded pass to keep its crown silhouettes.
    guard()
    for area, routes, inner, outer in [
            ('Boulevard', boulevard, 6.22, 11.95),
            ('Cross street', cross, 6.22, 10.4),
            ('Garden drive', garden, 6.22, 10.25),
            ('Golf verge', golf, 4.55, 10.6)]:
        for key, start, end in routes:
            verge(area, way(key), start, end, inner, outer)
    for key, start, end in golf:
        golf_screen(way(key), start, end)

    # A lower scalloped layer along the street face of the screens.
    for area, x, z in understory:
        if not CLEAR.contains(Point(x, z).buffer(.82)):
            continue
        y = ground(x, z)
        h = R.uniform(.53, .94)
        loft(part(area, 'Low shrubs', 'Mid '), R.choice(('fern', 'leaf', 'shade')), [
            ring(x, z, y-.08, .36, .32, 5, .1),
            ring(x, z, y+h*.56, .79, .72, 5, .27),
            ring(x, z, y+h, .44, .4, 5, .37)])
        counts['shrubs'] += 1

    # Short clumps just inside the edging, clear of the tapered ends.
    for key, start, end in boulevard:
        line = way(key)
        for s in range(start+8, end-8, 26):
            for along, offset, h in [(-.75, 7.55, .49), (0, 7.9, .73), (.56, 7.45, .55)]:
                x, z = beside(line, s+along, offset)
                if CLEAR.contains(Point(x, z).buffer(1.5)):
                    tuft('Boulevard', x, z, h)
    print(counts)


def material(name, rgb):
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = m.diffuse_color
    bsdf.inputs['Roughness'].default_value = .86
    return m


def editable(base, height):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'
    # Clear even the unused tail of the stock workspace's directory buffer.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    space.params.directory = b'/' * len(space.params.directory)
                    space.params.directory = b'//'
    scene = bpy.context.scene
    scene.render.filepath = '//'
    scene.name = AREA['title']
    scene.unit_settings.system = 'METRIC'
    scene['credit'] = CREDIT
    scene['scope'] = PLAN['estimates']
    scene['grade'] = 'GLO-30 DSM derived display terrain, EGM2008. Local zero at lowest buried root.'
    scene['groundM'], scene['heightM'] = base, height
    scene['originXZ'] = [X, Z]
    colors = {k: material(k, rgb) for group in PALETTE.values() for k, rgb in group.items()}
    cols = {}
    levels = Counter()
    for (area, label), data in parts.items():
        if area not in cols:
            cols[area] = bpy.data.collections.new(area)
            scene.collection.children.link(cols[area])
        name = label + ' · ' + area
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(x-X, Z-z, y-base) for x, z, y in data.verts], [], data.faces)
        names = list(dict.fromkeys(data.colors))
        for k in names:
            mesh.materials.append(colors[k])
        mesh.polygons.foreach_set('material_index', [names.index(k) for k in data.colors])
        assert not mesh.validate(), name
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        cols[area].objects.link(obj)
        mesh.calc_loop_triangles()
        n = len(mesh.loop_triangles)
        levels['near'] += n
        if not label.startswith('Near '):
            levels['mid'] += n
            if not label.startswith('Mid '):
                levels['far'] += n
    bpy.context.view_layer.update()
    guard()
    bpy.ops.wm.save_as_mainfile(filepath=str(SITE.with_suffix('.blend')), compress=False, check_existing=False)
    print('Native triangles', dict(levels))
    return levels


def export(expected):
    # Regroup the same triangulation in memory. The saved scene keeps its
    # regional collections, per-part colours and Near / Mid names.
    batches = {k: ([], [], []) for k in PALETTE}
    groups = {name: k for k, table in PALETTE.items() for name in table}
    for obj in bpy.context.scene.objects:
        mesh = obj.data
        mesh.calc_loop_triangles()
        indices = {}
        for tri in mesh.loop_triangles:
            mat = mesh.materials[tri.material_index]
            verts, faces, colors = batches[groups[mat.name]]
            face = []
            for index in tri.vertices:
                key = (index, mat.name)
                if key not in indices:
                    indices[key] = len(verts)
                    verts.append(tuple(mesh.vertices[index].co))
                    colors.extend(mat.diffuse_color)
                face.append(indices[key])
            faces.append(face)
    assert sum(len(f) for _, f, _ in batches.values()) == expected
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, (verts, faces, colors) in batches.items():
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(material(name, (1, 1, 1)))
        attr = mesh.color_attributes.new(name='Leaves', type='FLOAT_COLOR', domain='POINT')
        attr.data.foreach_set('color', colors)
        mesh.update()
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, mesh))
    guard()
    path = SITE.with_suffix('.glb')
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format='GLB', export_copyright=CREDIT,
        export_materials='EXPORT', export_vertex_color='ACTIVE', export_yup=True,
        export_normals=False, export_texcoords=False, export_animations=False,
        export_cameras=False, export_lights=False, export_extras=False)
    assert 'FINISHED' in result
    raw = path.read_bytes()
    doc = json.loads(raw[20:20+int.from_bytes(raw[12:16], 'little')])
    draws = [p for m in doc['meshes'] for p in m['primitives']]
    assert len(draws) == 4 and {m['name'] for m in doc['materials']} == set(PALETTE)
    assert all('COLOR_0' in p['attributes'] for p in draws)
    assert not doc.get('images') and all('uri' not in b for b in doc['buffers'])
    assert sum(doc['accessors'][p['indices']]['count'] for p in draws) == 3*expected
    print('GLB', len(raw), 'bytes, four indexed draws')


if __name__ == '__main__':
    plant()
    verts = [v for p in parts.values() for v in p.verts]
    assert all(CLEAR.contains(Point(x, z)) for x, z, _ in verts)
    base = min(y for x, z, y in verts)
    height = max(y for x, z, y in verts)-base
    print('mariaverde', X, Z, 'groundM', round(base, 5), 'heightM', round(height, 5))
    levels = editable(base, height)
    export(levels['near'])
