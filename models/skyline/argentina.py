# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · Vía Argentina. Carriageways, aceras, green median and trees.

Centre lines, side streets, signals and building outlines are mapped
(OpenStreetMap). Lane and sidewalk widths, the coloured concrete bands at the
flush crossings, planting and furniture are estimated from open
street photos taken in January 2024. No sign text or brand is reproduced.
"""
from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, box, prepare  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import Frame, Scene, polygons, shift  # noqa: E402
from street_section import (WHITE, Clear, Row, across, arrow, kerb, merge,  # noqa: E402
                            strip, tree_pit)

scene = Scene(__file__, 657)
rng = scene.rng
points = {k: scene.data[k]['points'] for k in scene.plan['streets']}
# Traffic runs east on the south side and west on the north side. Positive
# offsets point to the outer sidewalk on both.
EAST = LineString(points['w179823480']+points['w1256626413'][1:])
WEST = LineString(points['w179823482'])
INNER, KERBSIDE = -2.2, 3.45      # lane, then a parallel parking bay
WALK = {EAST: 8.2, WEST: 8.6}     # back of the sidewalk

CONCRETE = ('Ground', '86867e', 'slab')
GREY, TAN, RED = ('Ground', '9f9a90', 'broom'), ('Ground', 'b09d78', 'broom'), ('Ground', '99695b', 'broom')
DARK = ('Ground', '87847d', 'broom')
LAWN, SOIL = ('Ground', '66803a', 'grass'), ('Ground', '75593c', 'soil')
# The avenue is poured in coloured lengthwise strips, about 1.13 m wide, from
# the median kerb outwards. They run on across the flush crossings.
BRICK, OCHRE, SAGE, ASH = [('Ground', c, 'lane') for c in ('7e695f', '877d60', '6b7568', '757670')]
STRIP = (3.45+2.2)/5
KERB = ('Ground', '938f85', 'plain')     # weathered grey, close to the lanes
PARK = ('Ground', 'b0a48d', 'slab')     # esplanade slabs run on to the kerb beside the park
PLAIN = -604     # east of this easting the lanes are plain concrete
LANES = {EAST: ((-1000, -799, (ASH, ASH, BRICK, BRICK, SAGE)), (-799, PLAIN, (BRICK, ASH, ASH, OCHRE, SAGE))),
         WEST: ((-1000, -799, (BRICK, SAGE, ASH, BRICK, OCHRE)), (-799, PLAIN, (ASH, BRICK, ASH, SAGE, OCHRE)))}
WALKWAY = (SAGE, OCHRE, SAGE, ASH, ASH)


def station(line, x):
    """Distance along a line at map easting x."""
    return line.project(line.intersection(LineString([(x, -2200), (x, -1900)])))


# Side streets cut the sidewalks. Driveways only lower the kerb.
side, driveways = [], []
for ref, width, line in scene.roads:
    kind = scene.data.get(ref, {}).get('tags', {}).get('highway')
    if ref in points or kind in (None, 'footway', 'steps', 'path'):
        continue
    (driveways if kind == 'service' else side).append((ref, width, line))
side_area = merge(*[line.buffer(width/2, cap_style='flat') for _, width, line in side])
free = scene.frame.difference(scene.buildings.buffer(.03))

lanes = {line: strip(line, INNER, KERBSIDE) for line in (EAST, WEST)}
walks = {line: strip(line, KERBSIDE, WALK[line]).intersection(free) for line in lanes}
road = merge(*lanes.values())
inside = Polygon([*EAST.offset_curve(INNER).coords, *WEST.offset_curve(INNER).coords]).buffer(0)
median = inside.difference(side_area.buffer(.4)).difference(road)
# One turning gap crosses the median opposite the side street.
gaps = across(EAST, station(EAST, -805.5), -14, 0, 12.5)
median = merge(*[g for g in polygons(median.difference(gaps).buffer(-1).buffer(1)) if g.area > 25])
middle = merge(road, inside.difference(median))
walk = {line: shape.difference(side_area).difference(middle) for line, shape in walks.items()}
mouths = merge(*walks.values()).intersection(side_area).difference(middle)

# Flush crossings by map easting, with their length along the street.
tables = []
for line, rows in ((EAST, ((-862, 9), (-805.5, 13), (-742, 9), (-683, 17), (-594, 10), (-500, 9))),
                   (WEST, ((-862, 9), (-805.5, 17), (-738, 11), (-600, 10), (-498, 9)))):
    for x, length in rows:
        s = station(line, x)
        tables.append((line, s, across(line, s, INNER, WALK[line], length)))
coloured = box(-1000, -2300, PLAIN, -1900)
for _, _, shape in tables:
    scene.table(shape.intersection(road))
for shape in polygons(gaps.intersection(inside).difference(road)):
    scene.table(shape)
for shape in polygons(mouths):
    scene.table(shape)
for ref, width, line in driveways:
    for outer in lanes:
        edge = outer.offset_curve(KERBSIDE)
        for p in getattr(edge.intersection(line), 'geoms', [edge.intersection(line)]):
            if p.geom_type == 'Point':
                scene.ramp((p.x, p.y), width/2, 1.2)
zones = merge(*[t[2] for t in tables])
scene.detail = merge(zones.buffer(1.7), mouths.buffer(1.7), *[Point(p).buffer(r+f) for p, r, f in scene.ramps])
prepare(scene.detail)

# Roadway and sidewalks -----------------------------------------------------
roadway = scene.part('Suelo', 'Near Calzada de concreto')
aceras = scene.part('Suelo', 'Near Aceras')
bordillos = scene.part('Suelo', 'Near Bordillos')
for line, shape in lanes.items():
    shape = shape.difference(mouths)
    scene.sheet(roadway, CONCRETE, shape.difference(coloured), scene.road_y, line, scene.detail)
    for lo, hi, colors in LANES[line]:
        block = shape.intersection(box(lo, -2300, hi, -1900))
        for i, color in enumerate(colors):
            piece = strip(line, INNER+i*STRIP, INNER+(i+1)*STRIP+(.01 if i == 4 else 0))
            scene.sheet(roadway, color, piece.intersection(block), scene.road_y, line, scene.detail)
rest = inside.difference(median).difference(road)
scene.sheet(roadway, CONCRETE, rest.difference(coloured), scene.road_y, EAST, scene.detail)
for i in range(9):
    piece = strip(EAST, INNER-(i+1)*STRIP, INNER-i*STRIP)
    scene.sheet(roadway, (ASH, OCHRE, ASH, OCHRE, BRICK, SAGE, BRICK, ASH, SAGE)[i], piece.intersection(rest).intersection(coloured), scene.road_y,
                EAST, scene.detail)
for i, shape in enumerate(polygons(mouths)):
    scene.sheet(roadway, (RED, GREY, DARK)[i % 3], shape, scene.road_y, WEST, scene.detail)

raised = {}
for line, shape in walk.items():
    inner = kerb(scene, bordillos, shape, merge(road, mouths, side_area).buffer(.2), color=KERB)
    raised[line] = inner
pits, planting = [], []
pit_part = scene.part('Suelo', 'Near Alcorques')
blocked = merge(zones.buffer(.8), mouths.buffer(1.5), *[line.buffer(width/2+1.2) for _, width, line in driveways])
clear = Clear(blocked, scene.buildings.buffer(.2))
for line, shape in raised.items():
    ready = shape.buffer(-.75)
    prepare(ready)
    for x, z, a in Row(scene, line, KERBSIDE+1.15).places(10.8, 5, clear=clear, radius=.9, jitter=2):
        if ready.contains(Point(x, z)):
            pits.append(tree_pit(scene, pit_part, x, z, a))
            planting.append((x, z, a))
            clear.add(x, z, 1)
pit_area = merge(*pits)
for line, shape in raised.items():
    floor = shape.difference(pit_area)
    # A narrow red line by the kerb, grey slabs and a few tan panels behind them.
    panels = merge(*[across(line, t, KERBSIDE+.45, WALK[line], 3) for t in range(8, int(line.length)-4, 21)
                     if rng.random() < .6])
    esplanade = box(-737, -2300, -642, -1900) if line is WEST else Polygon()
    plain = merge(strip(line, KERBSIDE+.45, WALK[line]+.1), strip(line, KERBSIDE-.1, KERBSIDE+.5).intersection(esplanade))
    panels = panels.difference(esplanade)
    for color, shape in ((RED, strip(line, KERBSIDE-.1, KERBSIDE+.45).intersection(coloured).difference(esplanade)),
                         (TAN, strip(line, KERBSIDE-.1, KERBSIDE+.45).difference(coloured)), (TAN, plain.intersection(panels)),
                         (GREY, plain.difference(panels).difference(esplanade)), (PARK, plain.intersection(esplanade))):
        scene.sheet(aceras, color, shape.intersection(floor).difference(zones), scene.walk_y, line, scene.detail)
    for i, color in enumerate(WALKWAY):
        piece = strip(line, KERBSIDE-.1 if i == 0 else KERBSIDE+i*STRIP, KERBSIDE+(i+1)*STRIP)
        scene.sheet(aceras, color, piece.intersection(floor).intersection(zones), scene.walk_y, line, scene.detail)

# Forecourts between the sidewalk and the buildings. The park owns its edge.
park = Polygon(scene.data['w73814953']['points'])
taken = merge(*walks.values(), middle, median, side_area, park)
yards = []
for line, depth in ((EAST, 12.5), (WEST, 14)):
    yards.append(strip(line, WALK[line], depth).intersection(free).difference(taken))
yard = merge(*[g for g in polygons(merge(*yards).buffer(-.2).buffer(.2)) if g.area > 4])
green = merge(*[across(WEST, station(WEST, x), 8.6, 14, w) for x, w in ((-545, 22), (-455, 26), (-390, 20))]).intersection(yard)
scene.sheet(aceras, ('Ground', 'aaa59a', 'broom'), yard.difference(green), scene.walk_y, WEST)
scene.sheet(aceras, LAWN, green, scene.walk_y, WEST)
outside = merge(*raised.values(), yard, road, median, mouths, middle).buffer(.02).buffer(-.04)
back = merge(*walks.values(), yard).boundary.difference(outside)
scene.riser(bordillos, ('Ground', '8d877b', 'plain'), back, lambda x, z: scene.ground(x, z)-.15, scene.walk_y)

# Plain underlay for the middle and far levels, just below the finished surface.
full = merge(*walks.values(), yard).difference(merge(middle, mouths))
for name, size, drop in (('Mid Base', 5, -.05), ('Base lejana', 15, -.22)):
    under = scene.part('Suelo', name)
    for color, shape in ((CONCRETE, merge(middle, mouths)), (GREY, full), (LAWN, median)):
        scene.sheet(under, color, shape, scene.road_y if color == CONCRETE else scene.walk_y, EAST, offset=drop, size=size)

# Median --------------------------------------------------------------------
garden = scene.part('Suelo', 'Near Mediana')
inner = kerb(scene, bordillos, median, width=.2, color=KERB)
paths = merge(*[across(EAST, station(EAST, x), -11, 0, w) for x, w in ((-862, 3), (-741, 5), (-594, 3), (-500, 3))],
              across(EAST, station(EAST, -707), -11, 0, 27)).intersection(inner)
ring = Point(*shift(Frame(EAST).at(station(EAST, -718), -4.1)[0], (1, 0), 0))
bed = ring.buffer(1.75, 24)
lawn = inner.difference(paths)
spots = Clear(paths.buffer(.9), median.boundary.buffer(.85))
trees = []
# Cabinets, a clipped ball tree and planting masses seen in the panoramas.
boxes = [Frame(EAST).at(station(EAST, x), -4.4) for x in (-762.3, -637, -531, -524.5)]
ball = Frame(EAST).at(station(EAST, -767), -4.6)[0]
masses = [(x, v, r) for x, v, r in ((-775, -3.9, 1.5), (-771.8, -4.3, 1.4), (-747.5, -4.1, 1.5), (-750.5, -4, 1.3),
                                    (-793, -4.2, 1.3), (-824, -5, 1.7), (-820.5, -5.1, 1.6))]
for (x, z), _ in boxes:
    spots.add(x, z, 1.9)
spots.add(*ball, 3)
centre = Row(scene, EAST, -4.2)
for x, z, a in centre.places(7.4, 3, jitter=1.6, clear=spots, radius=.5):
    if lawn.contains(Point(x, z)):
        trees.append((x, z, a))
        spots.add(x, z, 2)
soil = merge(*[Point(x, z).buffer(rng.uniform(.7, 1.5), 7) for x, z, _ in trees]).intersection(lawn)
scene.sheet(garden, SOIL, soil, scene.walk_y, EAST)
scene.sheet(garden, LAWN, lawn.difference(soil), scene.walk_y, EAST)
scene.sheet(garden, GREY, paths.difference(bed), scene.walk_y, EAST)
plaza = scene.part('Mobiliario', 'Mid Plazoleta de las estrellas')
scene.sheet(plaza, KERB, bed.difference(bed.buffer(-.16)), scene.walk_y, offset=.2)
scene.riser(plaza, KERB, bed.exterior, lambda x, z: scene.walk_y(x, z)-.02, lambda x, z: scene.walk_y(x, z)+.2)
scene.sheet(plaza, SOIL, bed.buffer(-.16), scene.walk_y, offset=.14)


def star(part, x, z, turn, r=1.25, height=.46):
    """Low cast-concrete star seat, as beside the median path."""
    h = scene.walk_y(x, z)
    tips = [(x+q*cos(turn+pi*i/5), z+q*sin(turn+pi*i/5)) for i in range(10) for q in (r if i % 2 == 0 else r*.46,)]
    lo = [(x+(u-x)*.9, z+(v-z)*.9, h-.02) for u, v in tips]
    hi = [(u, v, h+height) for u, v in tips]
    color = ('Concrete', 'b3aea3')
    for i in range(10):
        part.face(color, lo[i-1], lo[i], hi[i], hi[i-1])
        part.face(color, hi[i-1], hi[i], (x, z, h+height))


for x, v in ((-712.5, -3.2), (-703, -5), (-697, -3.3)):
    (px, pz), _ = Frame(EAST).at(station(EAST, x), v)
    star(plaza, px, pz, rng.uniform(0, pi))

# Trees and planting ----------------------------------------------------------
number = 0


def plant(kind, x, z, **options):
    global number
    number += 1
    near = scene.part('Arbolado', f'Near Copa {number:03}')
    core = scene.part('Arbolado', f'Mid Tronco {number:03}')
    kind(scene, near, core, x, z, scene.walk_y(x, z)-.03, **options)
    scene.counts[kind.__name__] += 1


plant(flora.broad_tree, ring.x, ring.y, height=11, spread=5)
plant(flora.round_tree, *ball, height=5.6, spread=2.5)
for i, (x, z, a) in enumerate(trees):
    pick = rng.random()
    if pick < .5:
        plant(flora.feathery_tree, x, z, height=rng.uniform(8.5, 12), spread=rng.uniform(5.6, 7))
    elif pick < .78:
        plant(flora.broad_tree, x, z, height=rng.uniform(9, 12.5), spread=rng.uniform(5, 6.2))
    elif pick < .9:
        plant(flora.round_tree, x, z, height=rng.uniform(3.4, 4.2), spread=rng.uniform(1.6, 2))
    else:
        plant(flora.palm, x, z, height=rng.uniform(5.5, 8))
for x, z, a in planting:
    if rng.random() < .72:
        plant(flora.feathery_tree, x, z, height=rng.uniform(6, 8.4), spread=rng.uniform(3.6, 4.8))
    else:
        plant(flora.round_tree, x, z, height=rng.uniform(3.6, 4.8), spread=rng.uniform(1.4, 1.9), clipped=False)

beds = scene.part('Jardines', 'Near Setos y macizos')
ground = scene.walk_y
flora.groundcover(scene, beds, bed.buffer(-.3), lambda x, z: ground(x, z)+.14, .4)
area = lawn.buffer(-.35)
prepare(area)
for x, v, r in masses:
    (px, pz), _ = Frame(EAST).at(station(EAST, x), v)
    for i in range(5):
        u, w = px+rng.uniform(-r, r), pz+rng.uniform(-.6, .6)*r
        if area.contains(Point(u, w)):
            flora.heliconia(scene, beds, u, w, ground(u, w), rng.uniform(.8, 1.1))
for i in range(9):
    (px, pz), _ = Frame(EAST).at(station(EAST, -817)+rng.uniform(-1.8, 1.8), -3.6+rng.uniform(-.9, .9))
    flora.sansevieria(scene, beds, px, pz, ground(px, pz), rng.uniform(1, 1.35))
for offset, step, chance in ((-2.95, 8, .8), (-5.6, 9, .75)):
    line = EAST.offset_curve(offset)
    f, s = Frame(line), 2.
    while s < f.length-8:
        length = rng.uniform(3.5, 7)
        run = [f.at(s+length*i/4)[0] for i in range(5)]
        if rng.random() < chance and area.contains(LineString(run).buffer(.3)):
            kind = rng.random()
            if kind < .36:
                flora.spider_row(scene, beds, run, ground, spacing=.62, size=.55)
            elif kind < .62:
                flora.hedge(scene, beds, run, ground, width=.7, height=rng.uniform(.5, .8), loose=True)
            elif kind < .82:
                flora.row(flora.sansevieria, scene, beds, run, ground, spacing=.6)
            else:
                flora.row(flora.heliconia, scene, beds, run, ground, spacing=1.5)
        s += length+rng.uniform(.3, 1)*step
flora.tufts(scene, beds, lawn.difference(area).difference(soil), ground, density=.9)

# Furniture ---------------------------------------------------------------------
def level(x, z):
    return scene.walk_y(x, z)


posts = scene.part('Mobiliario', 'Near Bolardos de acero')
gap = Clear(merge(*[line.buffer(width/2+.1) for _, width, line in driveways], side_area.buffer(.1)))
for line in lanes:
    reach = merge(*[t[2] for t in tables if t[0] is line]).buffer(5)
    if line is WEST:
        reach = merge(reach, box(-735, -2300, -645, -1900))
    for x, z, a in Row(scene, line, KERBSIDE+.36).places(1.9, clear=gap, radius=.1):
        near = reach.contains(Point(x, z))
        if (near or rng.random() < .3) and raised[line].contains(Point(x, z)):
            kit.steel_bollard(posts, x, z, level(x, z), a)
            scene.counts['bolardos'] += 1
stones = scene.part('Mobiliario', 'Near Bolardos de concreto')
for offset, source in ((.45, EAST), (.45, WEST)):
    f = Row(scene, source, INNER-offset)
    for lo, hi in (((-818, -812), (-799, -748), (-575, -512)) if source is EAST else ((-489, -575), (-757, -780), (-370, -420))):
        a, b = station(source, lo), station(source, hi)
        for x, z, d in f.places(1.3, a, b, clear=Clear(paths.buffer(.2)), radius=.1):
            if inner.contains(Point(x, z)):
                kit.stone_bollard(stones, x, z, level(x, z), d, band=rng.random() < .55)
                scene.counts['bolardos'] += 1

furniture = scene.part('Mobiliario', 'Near Mobiliario')
poles = scene.part('Mobiliario', 'Mid Luminarias')
used = Clear(scene.buildings.buffer(.3), blocked)
for x, z, _ in planting:
    used.add(x, z, .9)
for line, start in ((EAST, 9), (WEST, 24)):
    for x, z, a in Row(scene, line, KERBSIDE+.8).places(31, start, clear=used, radius=.3, jitter=1):
        if raised[line].contains(Point(x, z)):
            # Arms reach the road, on the left of the sidewalk side.
            kit.light_pole(poles, x, z, level(x, z), (-a[0], -a[1]), height=8.5)
            used.add(x, z, .4)
for (px, pz), a in boxes:
    kit.transformer(furniture, px, pz, level(px, pz), a)
for line, x in ((EAST, -488), (WEST, -478), (EAST, -876), (WEST, -869)):
    s = min(max(.8, station(line, x)), line.length-.8) if line.bounds[0] < x < line.bounds[2] else (.8 if line is EAST else line.length-.8)
    (px, pz), a = Frame(line).at(s, INNER-.5)
    kit.traffic_signal(poles, px, pz, level(px, pz), a, reach=3.6)
for line in lanes:
    for x, z, a in Row(scene, line, WALK[line]-.75).places(23, 6, clear=used, radius=.6, jitter=4):
        if not raised[line].contains(Point(x, z)):
            continue
        used.add(x, z, .9)
        kind = rng.random()
        if kind < .3:
            kit.concrete_bench(furniture, x, z, level(x, z), a, style='slab')
        elif kind < .5:
            kit.bin(furniture, x, z, level(x, z), a)
        elif kind < .65:
            kit.cabinet(furniture, x, z, level(x, z), a, color=rng.choice(('sage', 'grey')))
        else:
            kit.cafe_table(furniture, x, z, level(x, z), a, seats=rng.choice((2, 4)))
            if rng.random() < .7:
                kit.umbrella(furniture, x, z, level(x, z), rng.choice(('e8e4da', 'a33a34', '3f5b4b')), 1.35, True, a)
for i, (x, z, a) in enumerate(Row(scene, EAST, KERBSIDE-.45).places(34, 12, jitter=3)):
    kit.drain(furniture, x, z, scene.road_y(x, z)+.012, a)
for x, z, a in Row(scene, WEST, .3).places(47, 15, jitter=5):
    kit.manhole(furniture, x, z, scene.road_y(x, z)+.012, a)

# Crossing bars and arrows ------------------------------------------------------
paint = scene.part('Suelo', 'Near Pasos y flechas')
for line, s, _ in tables:
    (px, pz), a = Frame(line).at(s, (INNER+KERBSIDE)/2)
    scene.zebra(paint, (px, pz), (-a[1], a[0]), KERBSIDE-INNER-.3, 2.8)
for ref, width, line in side:
    hit = merge(*polygons(mouths)).intersection(line)
    for piece in getattr(hit, 'geoms', [hit]):
        if piece.geom_type == 'LineString' and piece.length > 2.5:
            p, a = Frame(piece).at(piece.length/2)
            scene.zebra(paint, p, (-a[1], a[0]), width-.5, 2.6)
for line, places in ((EAST, (-820, -640, -540)), (WEST, (-460, -560, -680, -830))):
    for x in places:
        p, a = Frame(line).at(station(line, x), .1)
        arrow(scene, paint, p, a)

if __name__ == '__main__':
    scene.build('Vía Argentina between Plaza Einstein and Vía España. Street surfaces and furniture '
                'follow mapped centre lines. Widths, finishes, planting and furniture are estimates.', 190000, 9000, 18)
