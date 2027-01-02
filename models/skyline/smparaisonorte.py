# SPDX-License-Identifier: GPL-3.0-or-later
"""San Miguelito · Paraíso, north side of Avenida Domingo Díaz.

Mapped (OpenStreetMap): outlines of the clinic, the fire station, the small
civic building, the four-storey apartments and four houses near x 2450; the
stadium perimeter wall, the fire station wall, the parking fence and its gate,
the flagpole and the public steps. Storey counts are tagged for all but the clinic.
Observed (Mapillary, January 2024): one-storey clinic with a red sheet gable
roof and a covered walk; fire station as one tall hall with a red fascia and
two open truck bays either side of a red pier; cream and red civic building;
pale green apartments with recessed loggias to the south and galleries to the
north; grey stadium wall with a sliding gate and the painted back of a roofed
grandstand with a deep white fascia on the west end of its roof; yellow house
with a partial upper floor; white house on a pink plinth; concrete steps with
pipe rails.
Estimated: every height, bay width, recess depth, colour and the position and
length of the grandstand along the wall. The photos show a steeper bank than
the terrain near the houses: the steps rise up to 1.4 m over walk level with
solid sides and return to it, and three houses stand on raised plinths.
The yellow house has a one-storey wing 4 m west of its outline, because the
photos show a front about 17 to 18 m wide against 13.4 m mapped.
Unseen walls stay plain. Signs are blank panels. No vehicles.
"""
from math import ceil, cos, dist, pi, sin
from pathlib import Path
import sys

from shapely import Point, Polygon, union_all

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from casco_kit import Front as Arch  # noqa: E402
from miguelito_kit import (LAWN, HillScene, House, axis, beam, cap, door, interp,  # noqa: E402
                           opening, polygons, prism, rail, roof, shade, shift, stairs, wall)

scene = HillScene(__file__, 1651)
walk, ground = scene.walk_y, scene.ground
C = lambda h: ('Concrete', h)
M = lambda h: ('Metal', h)
Z = lambda h: ('Ground', h, 'zinc')
DARK, GLASS, WHITE = C('2c2c2b'), ('Glass', '34454b'), C('e4e2da')
IRON, STEEL = M('3a3c3d'), M('b9bcb8')
underlays = []


def face(part, near, p, q, floor):
    """Front from left end p to right end q, seen from outside."""
    return Arch(part, near, q, p, floor)


def xz(f, u, d=0):
    return f.at(u, 0, d)[:2]


def rect(f, u0, u1, d0, d1):
    return Polygon([xz(f, u0, d0), xz(f, u1, d0), xz(f, u1, d1), xz(f, u0, d1)])


def sub(f, u0, u1, d=0, part=None):
    """Front parallel to f, shifted outward by d."""
    return face(part or f.part, f.near, xz(f, u0, d), xz(f, u1, d), f.floor)


def gy(f, u, d=.3):
    return walk(*xz(f, u, d))-f.floor


def house(ref, name, levels, color, at=.5, lift=0):
    h = House(scene, ref, name, levels, color)
    for f in h.edges:
        f.__class__ = Arch
    h.main = h.side(0, 1)[0]
    f = h.edges[h.main]
    h.floor = walk(*xz(f, f.width*at, .5))+lift
    h.base = min(-.4, min(ground(*p) for p in h.shape.exterior.coords)-.5-h.floor)
    for f in h.edges:
        f.floor = h.floor
    return h


def side(h, dx, dz):
    return h.front(h.side(dx, dz)[0])


def pave(part, color, shape, y=walk):
    """Floor outside the neighbouring street scene, closed down to the terrain."""
    shape = shape.difference(scene.beside)
    shape = union_all([g for g in polygons(shape) if g.area > .5])
    if shape.is_empty:
        return
    scene.sheet(part, color, shape, y)
    scene.skirt(part, shape, y)
    underlays.append((color, shape, y))


def sign(f, part, color, u0, u1, y0, y1, d, thick=.08):
    """Blank sign panel."""
    f.box(C(shade(color[1], .75)), u0, u1, y0, y1, d, d+thick, part, True)
    f.quad(color, u0+.06, u1-.06, y0+.06, y1-.06, d+thick+.01, part)


def slope(f, color, u0, u1, d0, d1, y0, y1, thick=.1, part=None):
    """Sloping slab from y0 at depth d0 to y1 at depth d1."""
    hi = [f.at(u0, y0, d0), f.at(u1, y0, d0), f.at(u1, y1, d1), f.at(u0, y1, d1)]
    (part or f.part).solid(color, [(x, z, y-thick) for x, z, y in hi], hi)


def gate_frame(f, u0, u1, y0, y1, d, color=STEEL):
    """Open tubular frame of a gate."""
    for a, b in (((u0, y0), (u0, y1)), ((u1, y0), (u1, y1)), ((u0, y1), (u1, y1)), ((u0, y0+.1), (u1, y0+.1)),
                 ((u0, y0+.1), (u1, y1))):
        beam(f.near, color, f.at(*a, d), f.at(*b, d), .05)
    n = int((u1-u0)/.5)
    for i in range(1, n):
        u = u0+(u1-u0)*i/n
        f.quad(color, u, u+.015, y0+.1, y1, d, f.near)


def run_wall(part, pts, height, color, thick=.2, top=None):
    """Wall per mapped segment so corners stay sharp. height is over walk level."""
    for p, q in zip(pts, pts[1:]):
        wall(part, [p, q], walk, height, color, thick, 8, top, sink=.9)


def paint_side(part, p, q, y0, y1, color, off):
    """Paint on the right-hand side of the run p -> q."""
    a = axis(p, q)
    n = max(1, ceil(dist(p, q)/4))
    pts = [shift(p, a, dist(p, q)*i/n, off) for i in range(n+1)]
    for s, t in zip(pts, pts[1:]):
        part.face(color, (*t, walk(*t)+y0), (*s, walk(*s)+y0), (*s, walk(*s)+y1), (*t, walk(*t)+y1))


# Clinic ---------------------------------------------------------------------
def clinic():
    tan, trim = C('d2ad8e'), C('c29c7e')
    h = house('w387217183', 'Clínica', [3.0], tan, at=.68)
    f = side(h, 0, 1)
    W, D = f.width, 1.8
    g = sub(f, 0, W, -D)
    bars = M('4a4440')
    holes = []
    door_u = 21.0
    for i in range(9):
        u = 1.0+i*2.2
        holes.append(opening(g, u, u+1.4, 1.0, 2.2, bars, 'louvre'))
        g.box(trim, u+1.7, u+1.95, h.base, 3.0, 0, .2, h.mid)
    y = gy(g, door_u+1.0)
    g.quad(C('1a1a19'), door_u, door_u+2.0, y, y+2.6, -3.5)
    g.wall(tan, door_u, door_u+2.0, h.base, 3.0, [(door_u, door_u+2.0, y, y+2.6)], reveal=3.5, jamb=C('4a4038'))
    g.box(C('b8b2a6'), door_u-.2, door_u+2.2, h.base, y, 0, .6)
    g.box(C('6e6a62'), door_u, door_u+2.0, h.base, y+.01, -3.5, 0)
    holes.append(door(g, 26.6, gy(g, 27), 1.0, 2.1, M('7a6a58'), bars))
    holes.append(opening(g, 28.4, 29.6, gy(g, 29)+.2, gy(g, 29)+1.3, bars, 'dark'))
    holes.append(opening(g, 30.3, 31.6, 1.0, 2.2, bars, 'louvre'))
    g.wall(tan, 0, door_u, h.base, 3.0, holes[:9])
    g.wall(tan, door_u+2.0, W, h.base, 3.0, holes[9:])
    g.box(trim, door_u+2.0, door_u+2.35, h.base, 3.0, 0, .3, h.mid)
    sign(g, h.mid, C('8fb3b8'), 23.6, 26.2, 1.75, 2.7, 0, .04)
    # covered walk on slim posts, with a low plinth and tubular gates
    for i in range(12):
        u = .12+(W-.24)*i/11
        if abs(u-(door_u+1.0)) > 1.3:
            g.box(M('8a7a6c'), u-.06, u+.06, h.base, 3.0, D-.2, D-.08, back=True)
    g.box(C('b9b6ad'), 0, W, 2.88, 3.05, D-.2, D+.3, back=True)
    cap(h.core, C('6d655b'), rect(g, 0, W, 0, D), h.floor+2.98, True)
    g.box(trim, .3, door_u-.6, h.base, .4, D-.45, D-.28, h.mid, True)
    gate_frame(g, door_u-5.5, door_u-.2, gy(g, door_u-3, D)+.05, 2.5, D-.1)
    gate_frame(g, 26.4, 30.2, gy(g, 28, D)+.05, 2.4, D-.1)
    ry = gy(g, 24.9)+.2
    g.box(C('b8b2a6'), 23.6, 26.2, h.base, ry, 0, 1.0)
    rail(h.near, [xz(g, 23.7, .95), xz(g, 26.1, .95)], lambda x, z: h.floor+ry, .9, IRON, 1.3)
    sign(f, h.mid, C('e6e6e0'), 5.5, 13.0, 3.05, 4.3, .1, .1)
    # gable ends
    w = side(h, -1, 0)
    ws = [opening(w, 12.5, 15.0, 1.0, 2.0, bars, 'louvre'), opening(w, 16.5, 18.5, 1.0, 2.0, bars, 'louvre')]
    w.wall(tan, 0, w.width-D, h.base, 3.0, ws)
    for u in (8.0, 9.2, 10.4, 14.5):
        w.cooler(u, 2.25)
    e = side(h, 1, 0)
    e.wall(tan, D, e.width, h.base, 3.0)
    h.close()
    cap(h.core, C('8e8a82'), h.shape, h.floor+3.0)
    roof(h.core, h.shape, h.floor+3.0, Z('8a4a44'), 'gable', 2.6, .45, gable=tan, under=C('a9a59c'))


# Fire station ---------------------------------------------------------------
RED, CREAM = C('a33a2c'), C('dccdb0')


def fire_station():
    h = house('w387218857', 'Estación de bomberos', [5.6], C('cfc6b6'))
    f = side(h, 0, 1)
    W, top, clear, deep, open_ = f.width, 5.6, 4.15, 16.0, 3.0
    a, b = 7.6, 13.0                       # central pier
    inner, ceil_ = C('5c5853'), C('33312f')
    # fascia and roof slab
    f.box(RED, 0, W, clear, top, -.35, 0, back=True)
    f.box(RED, -.02, .35, clear, top, -9, -.35, back=True)
    body = rect(f, 0, W, -deep, 0).intersection(h.shape)
    cap(h.core, ceil_, body, h.floor+clear, True)
    cap(h.core, C('8d8a84'), h.shape, h.floor+top)
    for u in (5.0, 11.0, 17.0):
        f.box(M('d8d8d0'), u, u+.4, clear+.1, clear+.3, 0, .15, h.near)
    # corner columns
    for u in (.3, W-.3):
        f.box(STEEL, u-.1, u+.1, h.base, clear, -.5, -.3, back=True)
    # pier
    p = sub(f, a, b, -.6)
    pw = p.width
    win = (1.4, 4.2, 1.1, 2.6)
    niche = (2.3, 3.3, 0, .85)
    p.wall(RED, 0, pw, h.base, clear, [win, niche], reveal=.2)
    p.window(*win, reveal=.2, frame=STEEL, cols=3)
    p.quad(WHITE, *niche, -.2)
    p.box(WHITE, 2.25, 3.35, .85, .95, 0, .12, h.near)
    p.box(C('d9d4c8'), 1.3, 4.35, 3.4, clear, 0, .05)
    for i in range(3):
        u0 = 1.45+i*.93
        p.fill(C('7b5a4c'), u0, u0+.8, 2.9, 3.0, .38, .03, h.mid, 8)
        p.box(C('d9d4c8'), u0-.13, u0, 2.85, 3.4, 0, .08, h.mid)
    p.box(C('d9d4c8'), 4.24, 4.35, 2.85, 3.4, 0, .08, h.mid)
    p.box(C('d9d4c8'), 1.3, 4.35, 2.78, 2.9, 0, .12, h.mid)
    for u, s in ((a, -1), (b, 1)):
        q = [xz(f, u, -.6), xz(f, u, -deep)]
        sf = face(h.core, h.near, *(q if s > 0 else q[::-1]), h.floor)
        u0 = 0 if s > 0 else sf.width-2.5
        sf.quad(RED, u0, u0+2.5, h.base, clear)
        r0 = 2.5 if s > 0 else 0
        sf.wall(inner, r0, r0+sf.width-2.5, h.base, clear, [door(sf, r0+4, 0, 1.0, 2.1, M('6d6a64'))])
    # bays
    for u0, u1, outer in ((0, a, 0), (b, W, W)):
        back = sub(f, u0, u1, -deep)
        back.wall(C('47443f'), 0, back.width, h.base, clear,
                  [door(back, 1.5, 0, 1.1, 2.2, M('7c3a30')), opening(back, 4.0, 6.0, 1.2, 2.3, None, 'dark')])
        q = [xz(f, outer, -open_), xz(f, outer, -deep)]
        sf = face(h.core, h.near, *(q if outer == 0 else q[::-1]), h.floor)
        sf.wall(inner, 0, sf.width, h.base, clear, [opening(sf, 3, 5, 2.2, 3.2, None, 'louvre')])
        for k in (4, 9):
            f.box(C('e8e6dc'), (u0+u1)/2-.6, (u0+u1)/2+.6, clear-.08, clear, -k, -k+.2, h.near, True)
        for k in range(3):
            f.box(C('4a4743'), u0, u1, clear-.35, clear, -3-k*4.5, -2.7-k*4.5, h.mid, True)
    scene.sheet(h.core, ('Ground', '6c6963', 'slab'), body, walk)
    # outer walls behind the open canopy
    w, e = side(h, -1, 0), side(h, 1, 0)
    w.wall(h.wall, 0, w.width-open_, h.base, top)
    e.wall(h.wall, open_, e.width, h.base, top)
    e.box(RED, 0, 8.0, clear, top+.02, -.35, .04, back=True)   # follows the slightly skewed east wall
    for sf, u in ((w, w.width-open_), (e, open_)):
        sf.box(h.wall, u-.12, u+.12, h.base, clear, -.25, .01, back=True)
    h.close()
    # apron inside the lot, which the street scene leaves out
    lot = scene.outline('w1348034078')
    apron = union_all([lot.intersection(rect(f, -15, W+15, -8, 30)), lot.buffer(.6).intersection(rect(f, -15, W+15, 5, 30))])
    apron = apron.difference(union_all([h.shape.difference(body), scene.outline('w1348034063'),
                                        scene.outline('w387218858')])).difference(rect(f, a, b, -deep, -.6))
    floor = scene.part('Suelos', 'Mid Patio de la estación de bomberos')
    pave(floor, ('Ground', '918e87', 'slab'), apron.difference(body))
    scene.skirt(floor, body, walk, keep=rect(f, -1, W+1, -open_, 1))
    underlays.append((('Ground', 'a39f95'), body, walk))
    return f


def flagpole(f):
    x, z = scene.spot('n12469330344')
    y = walk(x, z)
    part = scene.part('Mobiliario', 'Asta de bandera · n12469330344')
    ring = [shift((x, z), f.a, 2.6*cos(2*pi*i/20), 1.7*sin(2*pi*i/20)) for i in range(20)]
    isle = Polygon(ring)
    prism(part, C('d2b04a'), isle, y-.9, y+.18)
    cap(part, LAWN, isle.buffer(-.15), y+.2)
    part.post(C('d8b65a'), (x, z), (x, z), y+.1, y+.95, .42, .22, 8, foot=False)
    part.post(M('d5d6d2'), (x, z), (x, z), y+.9, y+8.0, .07, .04, 8, foot=False)
    part.post(M('c9a94a'), (x, z), (x, z), y+8.0, y+8.15, .07, .05, 6)


def civic():
    h = house('w1348034063', 'Edificio cívico', [3.0], CREAM)
    for i, f in enumerate(h.edges):
        h.front(i)
        holes = []
        if i == h.main:
            holes = [door(f, 1.0, gy(f, 2.2), 2.4, 2.3, M('5d6062'))]
            f.wedge(Z('8c8a84'), .6, 4.0, 2.65, 2.45, 0, .9, .05, h.mid)
        lo = [(k[0], k[1], k[2], min(k[3], 1.1)) for k in holes if k[2] < 1.1]
        hi = [(k[0], k[1], max(k[2], 1.1), k[3]) for k in holes if k[3] > 1.1]
        f.wall(C('8e3a2c'), 0, f.width, h.base, 1.1, lo, reveal=.12)
        f.wall(CREAM, 0, f.width, 1.1, 3.0, hi, reveal=.12)
    h.slab(C('5f5c57'), 3.15, .35, .15)


def fire_wall():
    pts = [tuple(p) for p in scene.data['w1348034062']['points']]
    part = scene.part('Muros', 'Muro de la estación de bomberos · w1348034062')
    grey = C('a9a8a3')
    run_wall(part, pts, 2.5, grey)
    for p, q in zip(pts[:3], pts[1:3]):
        paint_side(part, q, p, -.3, 2.45, C('8e3a2c'), .115)


# Apartments -----------------------------------------------------------------
def apartments():
    pale, deep_g, low = C('b4cfa6'), C('98b98c'), C('7fa874')
    h = house('w1284448467', 'Apartamentos', [2.75]*4, pale)
    f = side(h, 0, 1)
    W, n, R = f.width, 6, 1.4
    m = W/n
    bars = M('d9dcd6')
    for i in range(n):
        u0 = i*m
        l0, l1 = u0+(1.0 if i == 0 else 2.5), u0+m-(4.6 if i == 0 else 2.8)
        for k, (y0, y1) in enumerate(h.floors()):
            col = low if k == 0 else pale
            for s0, s1 in ((u0, l0), (l1, u0+m)):
                c = (s0+s1)/2
                if s1-s0 < 2:
                    f.wall(col, s0, s1, h.base if k == 0 else y0, y1)
                    continue
                hole = opening(f, c-.8, c+.8, y0+1.0, y0+2.15, bars if k == 0 else None, frame=M('e2e4de'))
                f.wall(col, s0, s1, h.base if k == 0 else y0, y1, [hole])
                if k == 0:
                    f.wedge(Z('8fa08a'), c-1.05, c+1.05, 2.6, 2.35, 0, .8, .05, h.mid)
            g = sub(f, l0, l1, -R, h.mid)
            gw = g.width
            g.quad(deep_g, .01, gw-.01, h.base if k == 0 else y0, y1, -.3, h.core)
            hs = [door(g, .5, y0, .9, 2.1, M('6f6a5c'), bars if k == 0 else None),
                  opening(g, 2.2, gw-.6, y0+1.0, y0+2.15, bars if k == 0 else None)]
            g.wall(deep_g if k else low, 0, gw, h.base if k == 0 else y0, y1, hs)
            f.recess(deep_g, l0, l1, h.base if k == 0 else y0, y1, -R, 0)
            if k:
                f.box(deep_g, l0, l1, y0-.15, y0+1.0, -.05, .1, back=True)
                f.wedge(Z('9fb59a'), l0, l1, y1-.12, y1-.4, 0, .7, .05, h.mid)
                if (i+k) % 2 == 0:
                    f.cooler(l0+.6+(i % 3), y0+.35, .1)
            else:
                f.wedge(Z('8fa08a'), l0, l1, 2.6, 2.3, -R, .9, .05, h.mid)
                f.box(C('a9a59a'), l0, l1, h.base, min(0, gy(f, (l0+l1)/2)), -R, 0)
        f.box(deep_g, u0-.12 if i else 0, u0+.12 if i else .24, h.base, h.height, 0, .08, h.mid)
    # north side: galleries and stair towers
    b = side(h, 0, -1)
    G = 1.6
    towers = (W-22.0, W-50.0)
    cuts = [0, 5.0, towers[1], towers[1]+3.6, towers[0], towers[0]+3.6, W-5.0, W]
    for j, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
        if j in (0, 6):
            hs = [opening(b, u, u+1.6, y0+1.0, y0+2.15) for y0, _ in h.floors() for u in (u0+1.7,)]
            b.wall(pale, u0, u1, h.base, h.height, hs)
        elif j in (2, 4):
            prism(h.core, pale, rect(b, u0, u1, -G, 1.1), h.floor+h.base, h.floor+h.height+1.0, C('8e8a82'))
            t = sub(b, u0, u1, 1.1)
            for y0, _ in h.floors()[1:]:
                t.quad(DARK, 1.0, 2.6, y0+1.5, y0+2.5, .02)
            t.quad(DARK, 1.0, 2.6, 0, 2.3, .02)
        else:
            g = sub(b, u0, u1, -G, h.mid)
            g.quad(deep_g, .01, g.width-.01, h.base, h.height, -.4, h.core)
            cnt = max(1, round(g.width/5.5))
            s = g.width/cnt
            for k, (y0, y1) in enumerate(h.floors()):
                hs = []
                for t in range(cnt):
                    hs += [door(g, t*s+.8, y0, .9, 2.1, M('6f6a5c')), opening(g, t*s+2.4, t*s+4.0, y0+1.0, y0+2.1)]
                g.wall(deep_g if k else low, 0, g.width, h.base if k == 0 else y0, y1, hs)
                b.recess(deep_g, u0, u1, h.base if k == 0 else y0, y1, -G, 0)
                if k:
                    b.box(pale, u0, u1, y0-.15, y0+1.0, -.12, 0, back=True)
                else:
                    b.box(C('a9a59a'), u0, u1, h.base, 0, -G, 0)
            for t in range(1, cnt):
                b.box(pale, u0+t*s-.1, u0+t*s+.1, 0, h.height, -.2, .02, h.mid, True)
    h.close()
    cap(h.core, C('8f8c84'), h.shape, h.floor+h.height)
    h.slab(pale, h.height+.3, .15, .35)


def fence():
    pts = [tuple(p) for p in scene.data['w1284448470']['points']]
    part = scene.part('Muros', 'Mid Cerca del estacionamiento · w1284448470')
    near = scene.part('Muros', 'Near Malla de la cerca · w1284448470')
    rust, H = M('6e5a4c'), 2.3
    gate = pts[3]
    runs = [[*pts[:3], shift(gate, axis(gate, pts[2]), 3.2)], [shift(gate, axis(gate, pts[4]), 3.2), pts[4]]]
    for run in runs:
        for p, q in zip(run, run[1:]):
            L, a = dist(p, q), axis(p, q)
            n = max(1, round(L/3))
            feet = [shift(p, a, L*i/n) for i in range(n+1)]
            for s in feet:
                beam(part, rust, (*s, ground(*s)-.3), (*s, walk(*s)+H), .07)
            for s, t in zip(feet, feet[1:]):
                ys, yt = walk(*s), walk(*t)
                beam(part, rust, (*s, ys+H), (*t, yt+H), .08, .12)
                for k in (.1, 1.15):
                    beam(part, M('55585a'), (*s, ys+k), (*t, yt+k), .025)
                seg = dist(s, t)
                for i in range(int(seg/.6)):
                    c = shift(s, a, i*.6+.3)
                    beam(near, M('6a6c6c'), (*c, ys+.1), (*c, ys+H-.05), .01)
                for k in (.6, 1.7):
                    beam(near, M('6a6c6c'), (*s, ys+k), (*t, yt+k), .01)


# Stadium --------------------------------------------------------------------
GREY = C('a7a7a3')


def stadium():
    pts = [tuple(p) for p in scene.data['w1351270535']['points']]
    part = scene.part('Muros', 'Muro del estadio · w1351270535')
    mid = scene.part('Estadio', 'Mid Remates del estadio')
    near = scene.part('Estadio', 'Near Detalle del estadio')
    p, q = pts[4], pts[3]
    L = dist(p, q)
    a = axis(p, q)
    S0, S1, G0, G1 = 36.0, 77.0, 3.0, 9.0
    at = lambda u: shift(p, a, u)
    run_wall(part, [p, at(G0)], 3.1, GREY, .25)
    run_wall(part, [at(G1), at(S0)], 3.1, GREY, .25)
    run_wall(part, [at(S1), q], 3.1, GREY, .25)
    run_wall(part, pts[4:], 3.1, GREY, .25)
    run_wall(part, pts[:4], 3.0, GREY, .25)
    # sliding gate and its overhead track
    g = face(part, near, at(G0), at(G1), walk(*at(6)))
    g.box(M('a3a4a1'), 0, 6, -.9, 3.0, .05, .15, back=True)
    for i in range(1, 4):
        g.box(M('8c8d8a'), i*1.5-.03, i*1.5+.03, 0, 3.0, .15, .18, near)
    g.box(M('9a9b98'), -.3, 11.5, 3.1, 3.3, .1, .25, mid, True)
    # small gate in the jog
    j = face(mid, near, pts[6], pts[5], walk(*pts[5]))
    j.box(M('9c9d9a'), 1.0, 3.0, -.5, 2.2, .12, .17, back=True)
    for u in (1.0, 2.0, 2.96):
        j.box(M('80817e'), u, u+.05, 0, 2.2, .17, .2, near)

    # grandstand: only the back wall, west end, trusses and roof seen from the avenue
    stand = scene.part('Estadio', 'Gradería del estadio · w387218858')
    y0 = walk(*at(45))
    f = face(stand, near, at(S0), at(S1), y0)
    W, base, top, D = f.width, 3.5, 9.1, 10.0
    blue, dark = C('1f6fd0'), C('6d7072')
    du = 9.0
    hs = [door(f, du, 0, 1.0, 2.2, M('8e9092')), opening(f, du-2.2, du-1.2, 1.5, 2.2, None, 'louvre'),
          door(f, du+3.5, 0, 1.2, 2.3, M('7f8183'))]
    f.wall(GREY, 0, W, -1.8, base, hs)
    f.wall(WHITE, 0, W, base, top)
    for col, u0, u1, v0, v1 in ((dark, .5, 5.0, 7.8, 8.5), (blue, 0, 9.5, 5.4, 6.6), (dark, 8.5, 19.5, 6.6, 7.8),
                                (blue, 16.0, 26.5, 7.8, 9.0), (dark, 13.0, 24.0, 4.2, 5.4), (blue, 17.5, 19.5, 5.4, 6.6),
                                (dark, 25.5, 31.0, 8.2, 9.0), (blue, 31.0, 33.0, 8.5, 9.0), (dark, 27, 36, 5.8, 6.9)):
        f.quad(col, u0, u1, v0, v1, .02)
    # ends: the rake falls toward the pitch
    prof = [(0, -1.8), (0, top), (-3.5, top), (-D, 4.5), (-D, -1.8)]
    for u, s in ((0, -1), (W, 1)):
        ring = [f.at(u, v, d) for d, v in prof]
        stand.face(WHITE, *(ring if s > 0 else ring[::-1]))
    wend = face(stand, near, xz(f, 0, -D), xz(f, 0, 0), y0)
    wend.quad(GREY, 0, D, -1.8, 3.0, .02)
    wend.quad(blue, 2.2, D, 5.4, 6.6, .02)
    wend.quad(dark, 1.0, D, 3.6, 4.6, .02)
    eend = face(stand, near, xz(f, W, 0), xz(f, W, -D), y0)
    eend.quad(GREY, 0, D, -1.8, 3.0, .02)
    eend.quad(blue, 0, D-2.2, 5.4, 6.6, .02)
    f.box(GREY, 0, W, -1.8, 4.5, -D, -D+.2, back=True)
    # plain stepped mass closing the stand
    cap(stand, C('b5b4ae'), rect(f, 0, W, -3.5, 0), y0+top)
    steps = 8
    for i in range(steps):
        d1 = -3.5-(D-3.5)*i/steps
        d0 = -3.5-(D-3.5)*(i+1)/steps
        v = top-(top-4.5)*(i+1)/steps
        f.box(C('b5b4ae'), .02, W-.02, v-.8, v, d0, d1, back=True)
    f.box(C('b5b4ae'), .02, W-.02, top-.8, top, -3.55, -3.5, back=True)
    # steel frames and roof
    steel, R0, R1 = M('c9cbca'), 11.5, 12.4
    nb = 7
    for i in range(nb+1):
        u = .6+(W-1.2)*i/nb
        for d in (-.5, -2.2):
            f.box(steel, u-.12, u+.12, top, R0+.3, d-.12, d+.12, back=True)
        beam(stand, steel, f.at(u, R0, .4), f.at(u, R1, -D-1.5), .2, .3)
        beam(mid, steel, f.at(u, top+.6, -1.3), f.at(u, R1-.5, -D), .15)
        beam(mid, steel, f.at(u, top, -2.2), f.at(u, R0+.1, -.5), .12)
        if i < nb:
            v = .6+(W-1.2)*(i+1)/nb
            c = (u+v)/2
            beam(mid, steel, f.at(u, R0-.1, -.5), f.at(c, R0-1.3, -.5), .1)
            beam(mid, steel, f.at(c, R0-1.3, -.5), f.at(v, R0-.1, -.5), .1)
    f.box(steel, .6, W-.6, R0-1.4, R0-1.25, -.58, -.42, mid, True)
    slope(f, Z('a9adad'), -1.5, W+1.5, -D-1.8, .6, R1+.35, R0+.35, .3)
    f.box(M('c4c6c5'), -1.5, W+1.5, R1-.7, R1+.35, -D-1.9, -D-1.75, back=True)
    f.box(M('c4c6c5'), -1.5, W+1.5, R0-.05, R0+.35, .55, .7, back=True)
    slope(f, WHITE, -1.6, -1.4, -D-1.9, .7, R1+.4, R0+.4, 1.2)   # deep fascia on the west end
    # floodlight mast seen over the west wall
    mast = scene.part('Estadio', 'Torre de luz del estadio')
    c = (2300.5, -6695.0)
    y = ground(*c)
    mast.post(M('9a9c9a'), c, c, y-.5, y+20.0, .32, .16, 8, foot=False)
    d = axis(c, (2355, -6700))
    for k in range(3):
        yy = y+18.2+k*.8
        beam(mast, M('6f7273'), (*shift(c, d, .3, -1.8), yy), (*shift(c, d, .3, 1.8), yy), .12)
        for i in range(4):
            mast.bar(M('4c4f51'), shift(c, d, .45, -1.35+i*.9), (-d[1], d[0]), .6, .35, yy-.3, yy+.3)


# Houses ---------------------------------------------------------------------
def yellow_house():
    yel, grn = C('e0b52a'), C('5f9a4a')
    h = house('w1351270550', 'Casa amarilla', [2.9], yel)
    ring = [tuple(p) for p in scene.data['w1351270550']['points']]
    # main body behind the front projection
    f = face(h.core, h.near, ring[0], shift(ring[0], axis(ring[0], ring[1]), dist(ring[7], ring[6])), h.floor)
    W = f.width
    D = dist(ring[0], ring[7])
    body = rect(f, 0, W, -D, 0)
    for i in h.side(0, 1):
        g = h.front(i)
        if g.width > 6.5:
            hs = [opening(g, .8, 2.2, 1.0, 2.1, IRON, 'louvre'), door(g, 3.0, 0, 1.0, 2.15, M('4d4a44')),
                  opening(g, 4.8, 6.4, 0, 2.3, None, 'dark')]
            g.box(grn, 4.6, g.width, h.base, .5, 0, 1.2, back=True)
        else:
            hs = [door(g, .8, 0, 1.0, 2.15, M('4d4a44')), opening(g, 2.8, 4.6, 1.0, 2.1, IRON, 'louvre')]
            g.wedge(C('3f8a4c'), .3, g.width-.3, 2.7, 2.4, 0, 1.5, .06, h.mid)
            for u in (.5, g.width-.5):
                g.box(IRON, u-.04, u+.04, h.base, 2.4, 1.35, 1.43, h.mid, True)
        g.wall(yel, 0, g.width, h.base, 2.9, hs)
    h.close()
    cap(h.core, C('8e8a82'), h.shape, h.floor+2.9)
    # one-storey wing 4 m west of the outline
    wing = rect(f, -4.0, .1, -D, 0)
    prism(h.core, yel, wing, h.floor+h.base-.1, h.floor+2.9, C('8e8a82'))
    roof(h.core, rect(f, -4.0, 3.6, -D, 0), h.floor+2.92, Z('7a6a5c'), 'shed', .4, .3, along=f.a, gable=yel)
    roof(h.core, rect(f, 6.08, 13.35, -1.74, 2.43), h.floor+2.9, Z('7a6a5c'), 'shed', .3, .3, along=f.a, gable=yel)
    cap(h.core, C('8e8a82'), body, h.floor+2.92)
    # partial upper floor
    u0, u1, up = 4.0, W-.4, 5.8
    g = sub(f, u0, u1, -.4)
    hs = [opening(g, 1.8, 2.8, 3.9, 4.9), opening(g, 4.2, 5.2, 4.1, 4.9, None, 'louvre')]
    g.wall(yel, 0, g.width, 2.9, 5.0, hs)
    g.wall(C('c9c8c2'), 0, g.width, 5.0, up)
    prism(h.core, yel, rect(f, u0, u1, -D+.6, -.6), h.floor+2.9, h.floor+up)
    roof(h.core, rect(f, u0, u1, -D+.6, -.4), h.floor+up, Z('6f6258'), 'gable', .9, .6, along=f.n, gable=C('c9c8c2'))
    # outside stair on the east side
    s0, s1 = xz(f, 13.9, 2.6), xz(f, 13.9, -1.8)
    stairs(h.mid, s0, s1, walk(*s0), h.floor+2.9, .9, C('a8a498'), ground=ground, rails=IRON, near=h.near)
    f.box(C('a8a498'), W-.6, 14.35, 2.75, 2.92, -3.0, -1.8, h.mid, True)
    f.box(C('a8a498'), 14.1, 14.3, h.base, 2.75, -3.0, -2.8, h.mid, True)


def white_house():
    wht, pink = C('e6e4de'), C('d0606e')
    h = house('w1351270551', 'Casa blanca', [2.9], wht, lift=2.6)
    f = side(h, 0, 1)
    W, D = f.width, 2.2
    prism(h.core, pink, h.shape, h.floor+h.base, h.floor, C('b3aea4'))
    g = sub(f, 0, W, -D)
    hs = [(1.0, 3.4, 0, 2.3, 0), (5.0, 6.6, .9, 2.1, 0), (7.4, 8.6, 0, 1.9, .5), (9.2, 10.4, .9, 1.9, .5),
          (11.2, 13.4, .9, 2.1, 0), (14.6, 16.0, .9, 2.1, 0)]
    g.arcade(wht, 0, W, 0, 2.9, hs, reveal=.18)
    for k, (u0, u1, v0, v1, r) in enumerate(hs):
        g.fill(DARK if k == 0 else ('Glass', '3f6a66'), u0, u1, v0, v1, r, -.18)
        if not r and k:
            g.quad(STEEL, (u0+u1)/2-.03, (u0+u1)/2+.03, v0, v1, -.15, h.near)
    for i in range(6):
        u = .15+(W-.3)*i/5
        f.box(wht, u-.12, u+.12, 0, 2.9, -.3, -.06, back=True)
    f.box(wht, 4.2, W, 0, .8, -.25, -.1, back=True)
    f.railing(STEEL, 0, 4.2, 0, .95, -.2)
    f.box(wht, 0, W, 2.65, 2.9, -.3, 0, back=True)
    w, e = side(h, -1, 0), side(h, 1, 0)
    w.wall(wht, 0, w.width-D, 0, 2.9, [opening(w, 3, 4.6, 1.0, 2.1)])
    e.wall(wht, D, e.width, 0, 2.9)
    n = side(h, 0, -1)
    n.wall(wht, 0, n.width, 0, 2.9)
    cap(h.core, C('8e8a82'), h.shape, h.floor+2.89)
    roof(h.core, h.shape, h.floor+2.9, Z('8d8f8c'), 'shed', .8, .5, along=f.a, gable=wht)
    # grass bank in front of the plinth, from the steps to beyond the east corner
    bank = scene.part('Suelos', 'Talud bajo la casa blanca')
    grass = ('Ground', '6f853e', 'grass')
    us = [-.85, 0, 3, 6, 9, 12, 15, W, W+2.5, W+5]
    ds = [-.05, 2.5, 5, 7.5, 10.5]
    top = h.floor-1.5

    def by(u, d):
        x, z = xz(f, u, d)
        t, e = 1-max(0, d)/ds[-1], max(0, u-W)/5
        y = walk(x, z)+(max(walk(x, z), top)-walk(x, z))*t
        return (x, z, y+(ground(x, z)+.05-y)*e)
    grid = [[by(u, d) for d in ds] for u in us]
    for r, q in zip(grid, grid[1:]):
        for i in range(len(ds)-1):
            bank.face(grass, r[i], q[i], q[i+1], r[i+1])
    rim = [r[0] for r in grid]+grid[-1][1:]+[r[-1] for r in grid[-2::-1]]+[grid[0][i] for i in range(len(ds)-2, 0, -1)]
    for p, q in zip(rim, rim[1:]+rim[:1]):
        bank.face(C('9a968c') if p in grid[0] and q in grid[0] else grass, (*p[:2], ground(*p[:2])-.3), (*q[:2], ground(*q[:2])-.3), q, p)


def rear_houses():
    h = house('w1351270547', 'Casa de techo pardo', [2.9], C('dcd8cc'), lift=3.4)
    f = side(h, 0, 1)
    hs = [opening(f, u, u+1.8, 1.0, 2.1) for u in (10.5, 14.0)]
    prism(h.core, C('9a968c'), h.shape, h.floor+h.base, h.floor)
    h.base = 0
    f.wall(h.wall, 0, f.width, h.base, 2.9, hs)
    h.cover(Z('8a5a44'), 'hip', rise=1.3, eave=.4)
    h = house('w1351270548', 'Casa del fondo', [2.8], C('cfc8b8'), lift=2.2)
    prism(h.core, C('9a968c'), h.shape, h.floor+h.base, h.floor)
    h.base = 0
    h.cover(Z('8f8a82'), 'gable', rise=1.0, eave=.3)


# Public steps ---------------------------------------------------------------
def steps():
    line = scene.line('w1351270543')
    # The street scene paves the approach inside its floor. The flight starts at its edge.
    s0, L = line.project(Point(line.difference(scene.beside).coords[0])), line.length
    a = axis(line.coords[0], line.coords[-1])
    o = line.coords[0]
    at = lambda s, v=0: shift(o, a, s, v)
    part = scene.part('Escaleras', 'Escalera pública · w1351270543')
    rails = scene.part('Escaleras', 'Mid Pasamanos de la escalera')
    lift = [(s0, 0), (s0+1, 0), (s0+8, 1.4), (s0+20, 1.4), (s0+48, 0)]

    def y(s):
        return max(walk(*at(s, v)) for v in (-.8, 0, .8))+interp(lift, s)
    # flights of short treads alternating with landings, never below the terrain
    prof, s, cur = [], s0, y(s0)
    while s < L-.05:
        target = y(min(L, s+1.2))
        if target-cur > .14:
            run = .45 if target-cur > .3 else 1.2
            cur += .17
        else:
            run = 1.6
        e = min(L, s+run)
        cur = max(cur, max(walk(*at(t, v)) for t in (s, e) for v in (-.8, .8))+.02)
        prof.append((s, e, cur))
        s = e
    col = C('aaa69b')
    for s, e, t in prof:
        c = [at(s, -.8), at(e, -.8), at(e, .8), at(s, .8)]
        part.solid(col, [(*k, ground(*k)-.3) for k in c], [(*k, t) for k in c], foot=False)
    table = [(s, t) for s, _, t in prof]+[(L, prof[-1][2])]
    for v in (-.75, .75):
        rail(rails, [at(s0+.3, v), at(s0+30, v)], lambda x, z: interp(table, line.project(Point(x, z))), .95,
             M('b4b8b8'), 2.0, (.5, 1.0), .06)


clinic()
front = fire_station()
flagpole(front)
civic()
fire_wall()
apartments()
fence()
stadium()
yellow_house()
white_house()
rear_houses()
steps()
scene.underlay(underlays)
assert set(scene.plan['replaces']) == {p.name.rsplit(' · ', 1)[1] for p in scene.parts if p.collection == 'Edificios' and p.faces}
if __name__ == '__main__':
    scene.build('buildings north of Avenida Domingo Díaz at Paraíso')
