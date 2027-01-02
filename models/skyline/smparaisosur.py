# SPDX-License-Identifier: GPL-3.0-or-later
"""San Miguelito · Sixteen buildings on the south side of Avenida Domingo Díaz at Paraíso.

Mapped (OpenStreetMap): the sixteen outlines, their tagged storeys, the church and hardware
store uses, the red roof colour of w1383387847 and the street lines the fronts face.
Observed (Mapillary January 2024, Wikimedia Commons): the ochre church with arched openings,
gabled porch, flanking stairs and set-back top floor; the blue two-storey house beside it; the
white, tan, lime and mint houses along Calle Progreso; the cream three-storey block with a red
fascia and blue gallery bands; the patchwork shed house and the raised yellow house east of the
station; the red-trimmed workshop and block buildings; the hardware store with its recessed
arcade, balcony and blank sign panels; the salmon house under a red carport; the low cream
house behind the footbridge.
Estimated: every height, bay width and depth, the split of irregular outlines into wings, the
position of the church body and its blue neighbour inside two mapped outlines, the rise of the
terrace under the Calle Progreso houses and the fronts hidden by trees, piers and the footbridge.
Unseen walls stay plain. No lettering, brand or vehicle is reproduced.
"""
from math import cos, dist, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, union_all  # noqa: E402
from shapely.geometry.polygon import orient  # noqa: E402

import casco_kit as casco  # noqa: E402
from miguelito_kit import (LAWN, SOIL, HillScene, House, axis, beam, cap, door, grille,  # noqa: E402
                           grille_fence, lines, mesh_fence, polygons, prism, roof, smooth, stairs, wall)

scene = HillScene(__file__, 166)
PROGRESO, AVENUE = scene.line('w179845093'), scene.line('w29425444')
yard = scene.walk_y
# Nothing of ours may stand in a carriageway or on the sidewalk beside it.
KEEP_OUT = union_all([scene.lanes('eastbound').buffer(8), PROGRESO.buffer(5.2),
                      scene.line('w623142791').buffer(5), scene.line('w559886609').buffer(5),
                      scene.outline('w1383387917')])


def C(h): return ('Concrete', h)
def M(h): return ('Metal', h)
def G(h): return ('Glass', h)
def Z(h, kind='zinc'): return ('Ground', h, kind)


IRON, WHITEBAR, DARK = M('2e3133'), M('dcdcd4'), C('2b2a28')
GLASS, PALE = G('33444a'), C('e6e2d6')
built = []
pads = []    # levelled ground round the houses on the terrace: (shape, bounds, height)
later = []   # fences on the terrace wait until its ground is known


class Wing(House):
    """One body of a building. Shares the parts of its House."""
    def __init__(self, host, shape, levels, paint, floor=None, base=None):
        self.scene, self.ref, self.levels, self.wall = scene, host.ref, levels, paint
        self.core, self.near, self.mid = host.core, host.near, host.mid
        self.shape = orient(max(polygons(shape), key=lambda g: g.area).simplify(.05), 1)
        self.floor = host.floor if floor is None else floor
        self.height, self.roof, self.done = sum(levels), C('8e8a82'), set()
        ring = list(self.shape.exterior.coords)[:-1]
        low = min(scene.terrain(*p) for p in self.shape.exterior.segmentize(2).coords)
        self.base = min(-.3, low-.6-self.floor) if base is None else base
        self.edges = [casco.Front(self.core, self.near, p, q, self.floor) for p, q in zip(ring, ring[1:]+ring[:1])]
        if base is None:
            built.append(self.shape)
            if scene.lift(*self.shape.centroid.coords[0]) > .5:
                pad = self.shape.buffer(1.2, join_style='mitre')
                pads.append((pad, pad.buffer(4).bounds, self.floor-.02))

    def idx(self, bearing):
        """Longest edge that looks toward a compass bearing."""
        d = sin(radians(bearing)), -cos(radians(bearing))
        return max(range(len(self.edges)), key=lambda i: (self.edges[i].n[0]*d[0]+self.edges[i].n[1]*d[1] > .75)*self.edges[i].width
                   + (self.edges[i].n[0]*d[0]+self.edges[i].n[1]*d[1])*.5)

    def f(self, bearing):
        return self.front(self.idx(bearing))

    def lid(self, color, kind='gable', ridge='across', **kw):
        """Roof whose ridge runs across (parallel to the front) or along the depth."""
        f = self.edges[self.main]
        along = f.a if ridge == 'across' else (-f.n[0], -f.n[1]) if ridge == 'deep' else ridge
        return self.cover(color, kind, along=along, **kw)

    def shed(self, color, rise=.8, high='back', eave=.4, **kw):
        """Mono-pitch roof. The kit puts the high side to the left of the axis."""
        f = self.edges[self.main]
        along = {'back': f.a, 'front': (-f.a[0], -f.a[1]), 'left': f.n, 'right': (-f.n[0], -f.n[1])}[high]
        return self.cover(color, 'shed', along=along, rise=rise, eave=eave, **kw)

    def flat(self, color=C('8e8a82'), parapet=.6, coping=None):
        self.close()
        self.roof = color
        self.finish(parapet, coping, windows=False, units=0)
        if parapet:  # inner face of the parapet also in the middle distance
            inner = self.shape.buffer(-.18, join_style='mitre')
            ring = list(orient(inner, -1).exterior.coords)
            h = self.floor+self.height
            for a, b in zip(ring, ring[1:]):
                self.mid.face(self.wall, (*a, h), (*b, h), (*b, h+parapet), (*a, h+parapet))


class Lot:
    """A mapped building in the frame of its street front: u to the right, v inward."""
    def __init__(self, ref, name, levels, paint, bearing, lift=0, shape=None, edge=None):
        self.ref, self.bearing = ref, bearing
        self.mapped = scene.outline(ref)
        keep = scene.data[ref]['points']
        if shape is not None:
            scene.data[ref]['points'] = list(shape.exterior.coords)
        d = sin(radians(bearing)), -cos(radians(bearing))
        c = scene.outline(ref).centroid
        self.host = House(scene, ref, name, levels, paint, toward=(c.x+d[0]*200, c.y+d[1]*200), lift=lift)
        scene.data[ref]['points'] = keep
        self.levels, self.paint = levels, paint
        self.core, self.near, self.mid = self.host.core, self.host.near, self.host.mid
        probe = Wing(self.host, self.host.shape, levels, paint, base=0)
        f = probe.edges[probe.idx(bearing) if edge is None else edge]
        self.o, self.a, self.n, self.W = f.p, f.a, f.n, f.width
        self.D = max((p[0]-self.o[0])*-self.n[0]+(p[1]-self.o[1])*-self.n[1] for p in self.host.shape.exterior.coords)
        self.floor = self.host.floor

    def P(self, u, v=0):
        return self.o[0]+self.a[0]*u-self.n[0]*v, self.o[1]+self.a[1]*u-self.n[1]*v

    def R(self, u0, u1, v0, v1):
        return Polygon([self.P(u0, v0), self.P(u1, v0), self.P(u1, v1), self.P(u0, v1)])

    def cut(self, u0=-60, u1=60, v0=-60, v1=60):
        return self.host.shape.intersection(self.R(u0, u1, v0, v1))

    def seat(self, shape=None, ahead=.5):
        """Floor level on the sloping terrace, read in front of the body that is built."""
        probe = Wing(self.host, self.host.shape if shape is None else shape, self.levels, self.paint, base=0)
        f = probe.edges[probe.idx(self.bearing)]
        front = [yard(*f.at(f.width*k, 0, ahead)[:2]) for k in (.1, .3, .5, .7, .9)]
        top = max(yard(*p) for p in probe.shape.exterior.segmentize(2).coords)
        mean = sum(front)/5
        self.floor = self.host.floor = max(mean, min(top-1.4, mean+.3))
        return self.floor

    def wing(self, shape=None, levels=None, paint=None, floor=None, base=None):
        w = Wing(self.host, self.host.shape if shape is None else shape, levels or self.levels, paint or self.paint,
                 self.floor if floor is None else floor, base)
        w.main = w.idx(self.bearing)
        return w

    def front(self, u0=0, u1=None, v=0, floor=None):
        """Free-standing front in the lot frame."""
        return casco.Front(self.core, self.near, self.P(self.W if u1 is None else u1, v), self.P(u0, v),
                           self.floor if floor is None else floor)

    def low(self, u, v):
        return scene.terrain(*self.P(u, v))-.4-self.floor


def dress(w, f, items, paint=None, d=0, lo=None, hi=None, bars=IRON, frame=M('c9ccc8'), reveal=.16):
    """Wall with openings. item = (kind, centre share, width, y0, y1[, extra])."""
    paint = paint or w.wall
    holes, arches = [], []
    for kind, s, width, y0, y1, *extra in items:
        ex = extra[0] if extra else {}
        c = min(max(s*f.width, width/2+.25), f.width-width/2-.25)
        a, b = c-width/2, c+width/2
        bar = ex.get('bars', bars)
        rise = ex.get('rise', 0)
        if kind == 'w':
            f.window(a, b, y0, y1, d, reveal, ex.get('glass', GLASS), ex.get('frame', frame),
                     ex.get('cols', max(1, round(width/.75))), ex.get('rows', 1), sill=ex.get('sill'))
        elif kind == 'l':
            f.louvres(a, b, y0, y1, d, reveal*.8, ex.get('glass', G('6c7d80')))
        elif kind == 'd':
            door(f, a, y0, width, y1-y0, ex.get('color', M('6b4a35')), None, d-reveal+.12)
        elif kind == 'k':
            f.quad(ex.get('color', DARK), a, b, y0, y1, d-reveal)
        elif kind == 's':
            f.shutter(a, b, y0, y1, d, reveal, ex.get('color', M('9a9c98')))
        elif kind == 'g':
            f.shopfront(a, b, y0, y1, d, reveal, ex.get('bays', 3))
        elif kind == 'b':  # breeze blocks
            f.quad(DARK, a, b, y0, y1, d-reveal)
            n, m = max(2, round(width/.22)), max(2, round((y1-y0)/.22))
            for i in range(n+1):
                u = a+(width-.05)*i/n
                f.quad(ex.get('color', C('b8b4aa')), u, u+.05, y0, y1, d-.03, f.near)
            for j in range(m+1):
                y = y0+(y1-y0-.05)*j/m
                f.quad(ex.get('color', C('b8b4aa')), a, b, y, y+.05, d-.025, f.near)
            bar = None
        elif kind == 'a':
            f.fill(ex.get('color', G('3a3f44')), a, b, y0, y1, rise, d-reveal)
            f.casing(ex.get('trim', PALE), a, b, y0, y1, d, .14, .05, rise, sill=y0 > w.base+1 and ex.get('sill', True))
            if ex.get('fan'):
                f.fanlight(a, b, y1, rise, d-reveal+.03, M('5a4636'), 4)
            bar = ex.get('bars')
        if bar and kind not in 'sg':
            grille(f, a, b, y0, y1, d+.04, bar, ex.get('pitch', .14))
        if ex.get('hood'):
            f.wedge(ex['hood'], a-.15, b+.15, y1+.3, y1+.12, d, d+.45, .05, w.mid)
        if ex.get('trim') and kind != 'a':
            f.casing(ex['trim'], a, b, y0, y1, d, .1, .03, sill=False)
        arches.append((a, b, y0, y1, rise))
        holes.append((a, b, y0, y1))
    lo = w.base if lo is None else lo
    hi = w.height if hi is None else hi
    if any(h[4] for h in arches):
        f.arcade(paint, 0, f.width, lo, hi, arches, d, reveal)
    else:
        f.wall(paint, 0, f.width, lo, hi, holes, d, reveal)
    return f


def plinth(w, f, color, h=.4, d=0):
    f.quad(color, 0, f.width, w.base, h, d+.015, w.mid)


def leanto(w, f, u0, u1, depth, y, color, post=M('4a4d4f'), posts=None, fall=.3, d0=0, size=.12, floor=None):
    """Porch roof on posts that reach below the terrain."""
    f.leanto(color, u0, u1, y+fall, y, d0, d0+depth)
    n = posts or max(2, round((u1-u0)/3.2)+1)
    for i in range(n):
        u = u0+.12+(u1-u0-.24)*i/(n-1)
        x, z, _ = f.at(u, 0, d0+depth-.15)
        f.box(post, u-size/2, u+size/2, scene.terrain(x, z)-.6-f.floor, y-.05, d0+depth-.15-size/2, d0+depth-.15+size/2, w.mid, True)
    f.box(post, u0, u1, y-.2, y-.08, d0+depth-.2, d0+depth-.1, w.mid, True)
    if floor:
        low = min(scene.terrain(*f.at(u, 0, d)[:2]) for u in (u0, (u0+u1)/2, u1) for d in (d0, d0+depth))
        f.box(floor, u0, u1, min(w.base, low-.6-f.floor), 0, d0, d0+depth)
        if scene.lift(*f.at(u0, 0, d0)[:2]) > .5:
            pad = Polygon([f.at(u, 0, d)[:2] for u, d in ((u0, d0), (u1, d0), (u1, d0+depth), (u0, d0+depth))]).buffer(1, join_style='mitre')
            pads.append((pad, pad.buffer(4).bounds, f.floor-.02))


def clear(pts):
    """Pieces of a fence line that stay off carriageways and sidewalks."""
    return [list(g.coords) for g in lines(LineString(pts).difference(KEEP_OUT)) if g.length > .6]


def sink(pts, ground=None):
    ground = ground or yard
    return max(.4, max(ground(*p)-scene.terrain(*p) for p in LineString(pts).segmentize(1).coords)+.6)


def on_ground(make):
    """Fences and gates on the terrace follow its finished ground."""
    def run(w, *a, **kw):
        if w.ref.startswith('w1384082') and later is not None:
            later.append(lambda: make(w, *a, ground=lawn, **kw))
        else:
            make(w, *a, ground=yard, **kw)
    return run


@on_ground
def fence(w, pts, h=1.6, color=IRON, base=.5, plinth_c=C('b5b0a5'), pitch=.15, ground=yard):
    for run in clear(pts):
        wall(w.mid, run, ground, base or .05, plinth_c, .2, 1.5, sink=sink(run, ground))
        grille_fence(w.near, run, ground, h, color, pitch, base or .05)


@on_ground
def murete(w, pts, h=1.2, color=C('b5b0a5'), thick=.2, top=None, ground=yard):
    for run in clear(pts):
        wall(w.mid, run, ground, h, color, thick, 1.5, top, sink(run, ground))


@on_ground
def gate(w, p, q, h=1.8, color=IRON, solid=None, ground=yard):
    if not clear([p, q]) or dist(*[clear([p, q])[0][i] for i in (0, -1)]) < dist(p, q)-.05:
        return
    if solid:
        wall(w.mid, [p, q], ground, h, solid, .06, 1.5, sink=sink([p, q], ground))
    else:
        wall(w.mid, [p, q], ground, .06, C('9d998f'), .3, 1.5, sink=sink([p, q], ground))  # sill
        grille_fence(w.near, [p, q], ground, h, color, .12, .06)
    for e in (p, q):
        w.mid.bar(C('a9a59b'), e, axis(p, q), .3, .3, scene.terrain(*e)-.6, ground(*e)+h+.15)


def frontage(lot, w, v, gap=(.45, .6), u0=0, u1=None, **kw):
    """Front fence or wall with one gate."""
    u1 = lot.W if u1 is None else u1
    g0, g1 = u0+(u1-u0)*gap[0], u0+(u1-u0)*gap[1]
    gkw = {k[5:]: kw.pop(k) for k in list(kw) if k.startswith('gate_')}
    solid = kw.pop('solid', False)
    for a, b in ((u0, g0), (g1, u1)):
        if b-a > .5:
            (murete if solid else fence)(w, [lot.P(a, v), lot.P(b, v)], **kw)
    gate(w, lot.P(g0, v), lot.P(g1, v), **gkw)


def block(o, bearing, width, depth):
    """Rectangle from its west front corner, facing a bearing."""
    n = sin(radians(bearing)), -cos(radians(bearing))
    e = -n[1], n[0]
    at = lambda u, v: (o[0]+e[0]*u-n[0]*v, o[1]+e[1]*u-n[1]*v)
    return Polygon([at(0, 0), at(width, 0), at(width, depth), at(0, depth)]), at


# ---------------------------------------------------------------- Calle Progreso
# w1384082138: long white house with a row of dark openings over a grey plinth wall.
L = Lot('w1384082138', 'Casa blanca del Progreso', [3.0], C('e4e6e2'), 17)
L.seat(L.cut(v0=1.6))
w = L.wing(L.cut(v0=1.6))
f = dress(w, w.f(17), [('w', .08, 1.1, 1.0, 2.2), ('d', .2, 1.0, 0, 2.2, {'color': M('3d4650')}), ('w', .31, 1.0, 1.0, 2.2),
                       ('w', .42, 1.0, 1.0, 2.2), ('k', .56, 2.2, 0, 2.3, {'color': C('3a3436')}), ('w', .71, 1.0, 1.0, 2.2),
                       ('w', .82, 1.1, 1.0, 2.2), ('w', .93, 1.0, 1.0, 2.2)], bars=M('3a3d40'), frame=M('e8e8e4'))
plinth(w, f, C('8d8f8c'), .25)
leanto(w, f, 0, f.width, 1.8, 2.75, Z('7d807c'), C('e4e6e2'), 6, .2, size=.22, floor=C('a8a59c'))
w.lid(Z('8b8d88'), 'hip', rise=1.3, eave=.5)
frontage(L, w, -2.2, (.5, .62), solid=True, h=1.1, color=C('a3a29b'), top=C('8a8983'), gate_h=1.5, gate_color=M('3a3d40'))

# w1384082126: small grey-beige house glimpsed beside the tree.
L = Lot('w1384082126', 'Casa gris junto al árbol', [2.9], C('b9b2a2'), 16)
L.seat(L.cut(u1=7.1))
w = L.wing(L.cut(u1=7.1))
f = dress(w, w.f(16), [('w', .25, 1.3, 1.0, 2.1), ('d', .62, .95, 0, 2.1, {'color': M('5b4a3c')}), ('l', .85, .8, 1.1, 2.1)], bars=M('4b4f4c'))
leanto(w, f, 2.6, f.width, 1.7, 2.5, Z('8a7f74'), M('6a645c'), 2, .25, floor=C('a39e92'))
f.railing(M('6a645c'), 2.7, 3.8, 0, .9, 1.5)
w.shed(Z('8d8478'), .9, 'back', .45)
w2 = L.wing(L.cut(u0=7.1), [2.7], C('aaa392'))
dress(w2, w2.f(16), [('w', .5, 1.0, 1.1, 2.0)], bars=M('4b4f4c'))
w2.shed(Z('7f7a72'), .4, 'left', .3)
frontage(L, w, -3.4, (.35, .5), h=1.5, color=M('55585a'), base=.7, plinth_c=C('a9a598'), gate_h=1.6, gate_color=M('55585a'))

# The church body and the blue house were triangulated from seven frames.
_, ch = block((2246.0, -6641.4), 20, 10, 12)
CW = 8.8
CHURCH = block(ch(.2, 0), 20, CW, 12)[0]
BW, BD, BU, BV = 6.6, 9.6, 9.2, 3.6
BLUE = block(ch(BU, BV), 20, BW, BD)[0]

# w1384082127: tan house with a deep porch, trimmed where the church body stands.
rest = block(ch(-8.4, -2.5), 20, 7.0, 14)[0]
L = Lot('w1384082127', 'Casa ocre con portal', [3.0], C('d2bf9c'), 18, shape=rest)
L.seat(L.cut(v0=2.4))
w = L.wing(L.cut(v0=2.4))
f = dress(w, w.f(18), [('d', .2, 1.0, 0, 2.15, {'color': M('5a4034')}), ('w', .5, 1.2, 1.0, 2.1), ('k', .8, 1.6, .9, 2.2)], bars=M('3b3632'))
plinth(w, f, C('9c8a70'), .5)
leanto(w, f, 0, f.width, 2.5, 2.7, Z('7a6a5c'), C('c8b592'), 3, .25, size=.25, floor=C('9d978b'))
f.railing(M('4a4440'), f.width*.35, f.width-.1, 0, .95, 2.35)
w.lid(Z('85786a'), 'gable', rise=1.0, eave=.45)
frontage(L, w, -.8, (.1, .32), solid=True, h=1.3, color=C('b3b0a6'), gate_h=1.7, gate_color=M('3b3632'))

# w1384082128: ochre church, two tall storeys on a high plinth and a set-back third.
OCHRE, TRIM, BROWN, STONE = C('e6c070'), C('efe6cc'), C('8a5a3c'), C('b3ada2')
y, h1, h2 = 1.9, 3.4, 3.3
L = Lot('w1384082128', 'Iglesia cristiana evangélica', [y, h1, h2], OCHRE, 20, shape=CHURCH)
L.seat()
w = L.wing()
f = w.f(20)
arch = {'rise': .5, 'trim': TRIM, 'fan': True, 'sill': False}
up = y+h1
dress(w, f, [('a', .27, 1.0, y, y+2.0, arch), ('a', .45, 1.4, y, y+2.0, {**arch, 'rise': .65, 'color': C('4a3528')}),
             ('a', .67, 1.3, y+.6, y+2.0, {**arch, 'rise': .6, 'sill': True}),
             ('a', .2, .8, up+.9, up+2.1, {'rise': .4, 'trim': STONE}),
             ('w', .37, 1.3, up+.8, up+2.5, {'trim': STONE, 'cols': 2, 'rows': 2}),
             ('w', .72, 1.6, up+1.0, up+2.3, {'cols': 2, 'rows': 2})], bars=None, frame=M('6a6258'), reveal=.22)
# Grey surround with a cut corner round the west window.
a, b = CW*.72-.8, CW*.72+.8
f.casing(STONE, a, b, up+1.0, up+2.3, 0, .3, .04)
f.shape(STONE, [(a-.3, up+.9), (a-1.0, up+.9), (a-1.0, up+1.9), (a-.3, up+2.6)], .03)
f.band(TRIM, up-.1, .14, .05)
for e in w.edges:
    e.quad(C('cfc6b0'), 0, e.width, w.base, y, .02)
# Gabled porch on two columns over a landing.
c = CW*.45
f.box(C('cfc6b0'), c-1.9, c+1.9, w.base-.5, y, 0, 1.9)
f.panel(C('b0645a'), c-1.3, c+1.3, .5, 1.5, 1.9, .04)
for s in (-1.55, 1.55):
    f.box(TRIM, c+s-.13, c+s+.13, y, y+2.9, 1.5, 1.76, None, True)
f.box(TRIM, c-1.75, c+1.75, y+2.9, y+3.1, 0, 1.85, None, True)
f.shape(OCHRE, [(c+1.75, y+3.1), (c-1.75, y+3.1), (c, y+4.05)], 1.85)
for s in (-1, 1):
    e = c+s*1.95
    q = [f.at(e, y+3.0, 2.05), f.at(e, y+3.0, 0), f.at(c, y+4.1, 0), f.at(c, y+4.1, 2.05)]
    q = q if s > 0 else q[::-1]
    w.core.face(Z('8a4a38'), *q)
    w.core.face(C('6a5040'), *[(p[0], p[1], p[2]-.08) for p in q[::-1]])
    beam(w.mid, BROWN, f.at(e, y+3.0, 2.05), f.at(c, y+4.1, 2.05), .16, .18)
# Flanking stairs that flare past the corners, with sloping cheek walls.
for s, end in ((-1, -2.0), (1, f.width+1.2)):
    top, foot = f.at(c+s*1.9, 0, 1.0)[:2], f.at(end, 0, 1.0)[:2]
    pad = LineString([foot, top]).buffer(1.6)
    pads.append((pad, pad.buffer(4).bounds, w.floor-.02))
    stairs(w.core, foot, top, w.floor-.02, w.floor+y, 1.5, C('cfc6b0'), ground=lambda x, z: scene.terrain(x, z)-.4)
    a, b = f.at(end, 0, 1.85)[:2], f.at(c+s*1.9, 0, 1.85)[:2]
    wall(w.core, [a, b], lambda x, z: w.floor, lambda t: .8+(y+.1)*t, OCHRE, .22, 1.5, top=TRIM,
         sink=w.floor-min(scene.terrain(*k) for k in LineString([a, b]).segmentize(1).coords)+.8)
    if s < 0:  # close the gap beside the corner
        f.box(OCHRE, end, 0, w.base-.5, .8, .1, .3, None, True)
dress(w, w.f(110), [('w', .62, 1.3, up+1.0, up+2.3), ('w', .85, 1.1, up+1.0, up+2.3)], bars=None, frame=M('6a6258'))
w.lid(Z('9a8f84'), 'gable', rise=.7, eave=.6)
t = L.wing(L.R(1.3, 7.9, 2.6, 10.4), [2.9], C('dfb868'), w.floor+w.height+.2, -.5)
dress(t, t.f(20), [('w', .3, 1.0, 1.1, 2.2), ('w', .62, 1.5, 1.1, 2.2)], bars=None, frame=M('6a6258'))
dress(t, t.f(110), [('w', .35, 1.1, 1.0, 2.2), ('w', .7, 1.1, 1.0, 2.2)], bars=None, frame=M('6a6258'))
t.lid(Z('8c6a5a'), 'gable', rise=1.0, eave=1.0)

# Blue two-storey house on the east part of the same outline.
B = Lot.__new__(Lot)
B.__dict__.update(L.__dict__)
B.host = Wing(L.host, BLUE, [2.9, 2.8], C('3f86c8'), base=0)
B.o, B.W, B.D = ch(BU+BW, BV), BW, BD
B.seat(B.cut(v0=.8))
g = B.wing(B.cut(v0=.8), [2.9], C('9a5a48'))
dress(g, g.f(20), [('d', .3, 1.0, 0, 2.1, {'color': M('4a3a30')}), ('w', .7, 1.6, 1.0, 2.1, {'glass': G('8fa89a')})], bars=M('2f4a3a'))
u = B.wing(BLUE, [2.8], C('3f86c8'), B.floor+2.9, 0)
cap(u.core, C('6f6a60'), u.shape, u.floor, True)
dress(u, u.f(20), [('w', .27, 1.3, 1.0, 2.2, {'frame': M('7a4a40')}), ('w', .72, 1.5, 1.0, 2.2, {'frame': M('7a4a40')})], bars=None)
dress(u, u.f(110), [('w', .3, 1.4, 1.0, 2.2, {'frame': M('7a4a40')}), ('w', .75, 1.4, 1.0, 2.2, {'frame': M('7a4a40')})], bars=None)
u.shed(Z('8f9496'), .5, 'back', .5)
fr = B.front(0, BW, .8)
leanto(g, fr, 0, BW, 3.6, 2.6, Z('8a4a40'), M('3f5a48'), 3, .35)
frontage(B, g, -2.9, (.15, .4), h=1.8, color=M('2f5a44'), base=.4, plinth_c=C('8f8c84'), gate_h=1.8, gate_color=M('2f5a44'))

# w1384082124: lime green house with a low gable and a turquoise awning.
L = Lot('w1384082124', 'Casa verde limón', [3.0], C('a9c85a'), 27)
L.seat()
w = L.wing()
f = dress(w, w.f(27), [('w', .18, 1.3, 1.0, 2.2, {'hood': C('dfe6c8')}), ('w', .45, 1.3, 1.0, 2.2, {'hood': C('dfe6c8')}),
                       ('d', .78, 1.0, 0, 2.15, {'color': M('4d5a3a')})], bars=M('3c4436'))
plinth(w, f, C('d8d6c0'), .45)
e = dress(w, w.f(117), [('w', .2, 1.2, 1.0, 2.1), ('d', .45, .95, 0, 2.1, {'color': M('4d5a3a')}), ('w', .7, 1.2, 1.0, 2.1)], bars=M('3c4436'))
plinth(w, e, C('d8d6c0'), .45)
leanto(w, e, 3.0, 8.5, 2.2, 2.45, Z('3fb5a8', 'plain'), M('6c7a60'), 3, .5)
w.lid(Z('7c7f78'), 'gable', rise=.9, eave=.6)
frontage(L, w, -2.5, (.7, .86), h=1.4, color=M('5d6b55'), base=.6, plinth_c=C('c9c6b4'), gate_h=1.5, gate_color=M('5d6b55'))

# w1384082123: mint house at the corner of Calle Altamira.
L = Lot('w1384082123', 'Casa verde menta', [3.1], C('8fd0a8'), 53)
L.seat()
w = L.wing()
f = dress(w, w.f(53), [('w', .15, 1.3, .9, 2.3), ('d', .4, 1.1, 0, 2.3, {'color': M('3a3a38')}), ('w', .65, 1.3, .9, 2.3),
                       ('d', .87, .95, 0, 2.2, {'color': M('55605a')})], bars=M('2f3a36'))
plinth(w, f, C('a8aaa2'), .35)
f.leanto(Z('8e9690'), -.2, f.width+.2, 3.05, 2.8, 0, 1.0)
s = dress(w, w.f(324), [('w', .15, 1.3, .9, 2.3), ('w', .4, 1.3, .9, 2.3), ('d', .62, 1.0, 0, 2.2, {'color': M('3a3a38')})], bars=M('2f3a36'))
plinth(w, s, C('a8aaa2'), .35)
w.lid(Z('9aa09c'), 'hip', rise=1.0, eave=.6)
frontage(L, w, -1.8, (.3, .5), solid=True, h=.7, color=C('b8b6ac'), gate_h=1.3, gate_color=M('2f3a36'))

# ---------------------------------------------------------------- w1383387847
CREAM, RED, NAVY = C('e9e3cf'), C('c23a2e'), C('2c3a8c')
# The floor stands 3 m up on a closed plinth. Galleries on the northeast face only.
L = Lot('w1383387847', 'Edificio de franja roja', [3.3, 3.0, 3.0], CREAM, 33, lift=3.0)
outer = L.host.shape
probe = L.wing(base=0)
e = probe.edges[probe.idx(33)]
strip = Polygon([e.at(-5, 0, 1)[:2], e.at(e.width+5, 0, 1)[:2], e.at(e.width+5, 0, -1.7)[:2], e.at(-5, 0, -1.7)[:2]])
w = L.wing(outer.difference(strip))
built.append(outer)
low = min(scene.terrain(*p) for p in outer.exterior.segmentize(2).coords)-.8
prism(w.core, C('a39f94'), outer.buffer(.06, join_style='mitre'), low, w.floor, top=C('b9b5aa'))
prism(w.mid, C('8f8b81'), outer.buffer(.1, join_style='mitre'), w.floor-.3, w.floor-.02, top=C('8f8b81'), bottom=True)
f = w.f(33)
n = max(2, round(f.width/4.2))
items = []
for k in range(n):
    s0 = (k+.5)/n
    items.append(('s' if k % 2 == 0 else 'g', s0, f.width/n-1.2, 0, 2.6, {'color': M('8d9296'), 'bays': 2}))
    for yy in (3.3, 6.3):
        items.append(('d', s0-.25/n, .9, yy, yy+2.1, {'color': M('6a5a4c')}))
        items.append(('w', s0+.15/n, 1.3, yy+1.0, yy+2.1))
dress(w, f, items, bars=None, frame=M('8d9294'))
# Northwest face: flush wall with small windows and flat blue bands.
nw = w.f(316)
dress(w, nw, [('w', s0, ww, yy+y0, yy+2.2, {'cols': 1}) for yy in (0, 3.3, 6.3)
              for s0, ww, y0 in ((.14, 1.0, 1.2), (.36, 1.0, 1.2), (.6, .6, 1.6), (.84, 1.2, 1.1))], bars=None, frame=M('8d9294'))
w.close()
deck = outer.intersection(strip.buffer(.05, join_style='mitre'))
for yy in (3.3, 6.3):
    prism(w.core, NAVY, deck, w.floor+yy-.55, w.floor+yy+.25, top=C('b9b5aa'), bottom=True)
    nw.quad(NAVY, 0, nw.width, yy-.55, yy+.25, .03)
prism(w.core, RED, outer.buffer(.15, join_style='mitre'), w.floor+9.0, w.floor+10.7, top=Z('7e2a22', 'plain'), bottom=True)
n = max(2, round(e.width/4.2))
for k in range(n+1):
    u0 = min(max(k*e.width/n, .25), e.width-.25)
    if not outer.buffer(-.1).contains(Point(e.at(u0, 0, -.25)[:2])):
        u0 = min(max(u0, 1.2), e.width-1.2)
    e.box(C('f1eee4'), u0-.17, u0+.17, -.1, 9.0, -.42, -.08, None, True)
e.railing(NAVY, .3, e.width-.3, 3.55, .7, -.1, .2)
e.railing(NAVY, .3, e.width-.3, 6.55, .7, -.1, .2)
e.quad(NAVY, 0, e.width, 2.45, 2.75, .03, w.mid)

# ---------------------------------------------------------------- east of the station
# w1426683807: low patchwork house under one broad sheet roof.
L = Lot('w1426683807', 'Casa de zinc junto a la estación', [2.7], C('a9a48f'), 340)
w = L.wing(L.cut(u0=0, u1=9.1, v0=0, v1=19.5).intersection(L.R(0, 9.1, 0, 18)))
f = dress(w, w.f(340), [('k', .3, 1.6, .9, 2.0), ('d', .7, 1.0, 0, 2.0, {'color': M('5d6f86')})], C('4f74a8'), bars=M('3a3f48'))
w.close()
w2 = L.wing(L.R(-6.2, 0, 2.8, 16.5), [2.6], C('9aa58e'))
f2 = dress(w2, w2.f(340), [('w', .3, 1.3, 1.0, 2.0), ('d', .7, .95, 0, 2.0, {'color': M('6d5a48')})], C('7fb59a'), bars=M('3a3f38'))
f2.quad(C('8a6f5c'), 0, f2.width, 2.15, 2.6, .02, w2.mid)
e = dress(w2, w2.f(70), [('k', .62, 1.4, 1.0, 2.0), ('d', .82, 1.0, 0, 2.0, {'color': M('5d6f86')})], C('7fb59a'), bars=M('3a3f38'))
e.quad(C('4f74a8'), e.width*.45, e.width*.75, w2.base, 2.6, .02)
e.quad(DARK, e.width*.62-.7, e.width*.62+.7, 1.0, 2.0, .03)
w2.close()


def sheet_y(x, z, o=L.o, n=L.n, a=L.a, y0=w.floor+2.75):
    """One low sheet over both wings, rising gently away from its north and east eaves."""
    return y0+.09*((x-o[0])*a[0]+(z-o[1])*a[1]+6.2)+.02*((o[0]-x)*n[0]+(o[1]-z)*n[1])


for k in (w, w2):
    prism(w.core, C('b7ad94'), k.shape, k.floor+k.height-.02, lambda x, z: sheet_y(x, z)-.06)
both = union_all([w.shape.buffer(.02, join_style='mitre'), w2.shape.buffer(.02, join_style='mitre')])
prism(w.core, C('6f6a60'), both.buffer(.8, join_style='mitre'), lambda x, z: sheet_y(x, z)-.08, sheet_y, top=Z('cfd1cd'), bottom=True)
for run in clear([L.P(-6, -1.2), L.P(9, -1.2)]):
    mesh_fence(w.near, run, yard, 1.6, M('7c8078'))

# w1426558475: raised pale yellow house, salmon side with barred openings.
L = Lot('w1426558475', 'Casa amarilla elevada', [3.0], C('d9d6a4'), 24, lift=.8)
w = L.wing()
for i in range(4):
    e = w.edges[i]
    e.quad(C('4a4844'), 0, e.width, w.base, 0, .02, w.mid)
f = dress(w, w.f(24), [('w', .8, .9, 1.4, 2.2)], bars=WHITEBAR)
e = dress(w, w.f(114), [('w', .25, 1.3, 1.0, 2.2), ('d', .5, 1.0, 0, 2.15, {'color': M('d8d8d0')}), ('w', .75, 1.4, 1.0, 2.2)],
          C('dcb8a8'), bars=WHITEBAR, frame=M('eeeeea'))
a, b = e.at(e.width/2, 0, 1.6)[:2], e.at(e.width/2, 0, .05)[:2]
stairs(w.mid, a, b, yard(*a), w.floor, 1.3, C('a8a498'), ground=scene.terrain)
w.lid(Z('8c6a5c'), 'gable', 'deep', rise=.7, eave=.35)

# w1426558476: shaded house behind a low wall, with a grey workshop front.
L = Lot('w1426558476', 'Casa bajo el árbol', [3.0], C('b9a48c'), 24, lift=.4, edge=5)
w = L.wing(L.cut(u0=-.5, u1=5.7, v1=12.7))
f = dress(w, w.f(24), [('w', .3, 1.3, 1.0, 2.1), ('d', .72, 1.0, 0, 2.1, {'color': M('5c4a40')})], bars=WHITEBAR)
leanto(w, f, 0, f.width, 1.8, 2.6, Z('7e5a4c'), M('5a5048'), 2, .3)
w.shed(Z('8a7468'), .7, 'back', .4)
w2 = L.wing(L.cut(u0=5.2, v0=12, v1=20), [2.9], C('c7bba6'), L.floor-.4)
dress(w2, w2.f(24), [('d', .3, 1.0, 0, 2.1), ('w', .7, 1.4, 1.0, 2.1)], bars=IRON)
w2.lid(Z('948c84'), 'gable', 'deep', rise=.8, eave=.35)
L.wing(L.cut(u1=5.2, v0=12.7).union(L.cut(u1=7.2, v0=19.5)), [3.0], C('b0a08a'), L.floor-.4).lid(Z('9a9890'), 'gable', 'deep', rise=.9, eave=.35)
frontage(L, w, -2.6, (.55, .85), u0=-.3, u1=5.5, h=1.8, color=M('2c2e2c'), base=.8, plinth_c=C('9c988e'), gate_h=1.9, gate_solid=M('3a3c3a'))

# w1426558465: grey workshop with red trim under a raised gable.
L = Lot('w1426558465', 'Taller gris con bordes rojos', [3.6], C('a7a9ab'), 24)
# The grey wall takes 60% of the front and stands 1.5 m ahead of the shutter.
sp = L.W*.4
w = L.wing(L.cut(v0=1.5))
f = dress(w, w.f(24), [('s', .2, sp-.5, 0, 3.2, {'color': M('a8453a')})], bars=None)
c = max(f.width*.2, (sp-.5)/2+.25)
f.quad(C('3a2a28'), c-.5, c+.5, 1.0, 1.5, -.1, w.mid)
f.box(C('a8453a'), 0, .2, w.base, 3.6, 0, .06, w.mid)
f.box(C('a8453a'), 0, sp, 3.4, 3.6, 0, .06, w.mid)
w.close()
cap(w.core, C('6f6a60'), w.shape, w.floor+3.6)
gw = L.wing(L.cut(u0=sp, v1=1.6), [3.9])
gf = gw.edges[gw.main]
for u0 in (0, gf.width-.2):
    gf.box(C('a8453a'), u0, u0+.2, gw.base, 3.9, 0, .06, w.mid)
gf.box(C('a8453a'), 0, gf.width, 3.7, 3.9, 0, .06, w.mid)
gw.close()
cap(w.core, C('6f6a60'), gw.shape, w.floor+3.9)
roof(w.core, L.cut(v1=9), w.floor+4.2, Z('6e5a56'), 'gable', .8, .7, along=(-L.n[0], -L.n[1]), gable=C('5a4a48'))
for u0 in (.1, L.W-.1):
    for v in (.3, 4.5, 8.8):
        w.mid.bar(M('8a3a32'), L.P(u0, v), L.a, .14, .14, scene.terrain(*L.P(u0, v))-.4, w.floor+4.2)
roof(w.core, L.cut(v0=9), w.floor+3.6, Z('8a8a86'), 'shed', .6, .3, along=L.a, gable=w.wall)
murete(w, [L.P(L.W+.2, -.8), L.P(L.W+1.6, -.8)], 1.0, C('a9a59b'))

# w1426558466: block building with a breeze-block window and maroon door.
L = Lot('w1426558466', 'Local de bloques', [3.3], Z('b9b2a4', 'block'), 27)
w = L.wing()
f = dress(w, w.f(27), [('b', .3, 1.2, .9, 2.2), ('d', .72, 1.0, 0, 2.1, {'color': M('7a3a3a')})], C('9a9c9e'), bars=None)
for s in (.2, .5, .8):
    f.panel(C('d8d6d0'), f.width*s-.4, f.width*s+.4, 2.55, 3.05)
f.box(C('a8453a'), 0, f.width, 3.15, 3.3, 0, .05, w.mid)
w.shed(Z('8e8c88'), .6, 'back', .3, gable=C('b9b2a4'))
murete(w, [L.P(-7.5, -2.4), L.P(-1.0, -2.4)], 2.0, C('d6d2c6'))
gate(w, L.P(-10.5, -2.4), L.P(-7.5, -2.4), 2.0, solid=M('2e3032'))
for run in clear([L.P(-7.5, -2.4), L.P(-1.0, -2.4)]):
    wall(w.mid, run, lambda x, z: yard(x, z)+.2, .35, C('b8433a'), .24, 3, sink=0)

# w1426683814: salmon house set back behind a steel canopy and mesh fence.
L = Lot('w1426683814', 'Casa salmón con galera', [3.0], C('d99a78'), 16, lift=-.2)
w = L.wing(L.cut(u0=-3, u1=9, v0=8, v1=21.5))
f = dress(w, w.f(16), [('w', .28, 1.3, 1.0, 2.1), ('d', .72, 1.0, 0, 2.1, {'color': M('6a4a3a')})], bars=IRON)
w.lid(Z('9a8a80'), 'gable', 'deep', rise=.8, eave=.35)
L.wing(L.cut(v0=21.5), [2.8], C('c9a088'), L.floor-.4).shed(Z('8f8f8a'), .6, 'left', .3)
leanto(w, f, -.3, f.width+.3, 7.5, 3.3, Z('a4a6a4'), M('8a8e90'), 2, .4)
for run in clear([L.P(-4, .3), L.P(1.5, .3)]):
    mesh_fence(w.near, run, yard, 2.0, M('8a8f8c'), 2.5)
gate(w, L.P(1.5, .3), L.P(5.5, .3), 2.0, M('8a8f8c'))
murete(w, [L.P(5.6, .3), L.P(9.5, .3)], 2.4, C('a8a8a4'))

# ---------------------------------------------------------------- w387179933 hardware store
GREY, OCH, SKY = C('a9aaa6'), C('d9a441'), C('a9bcd0')
L = Lot('w387179933', 'Ferretería de Paraíso', [4.2, 3.6], GREY, 22)
W = L.W
g = L.wing(L.cut(v0=3.0), [4.2], OCH)
gf = g.f(22)
dress(g, gf, [('d', .14, 1.0, 0, 2.2, {'color': M('3a3a36')}), ('s', .4, 3.6, 0, 3.0, {'color': M('2f4a3c')}),
              ('k', .62, 3.8, 0, 3.0, {'color': C('262a28')}), ('s', .87, 3.8, 0, 3.0, {'color': M('2f4a3c')})], bars=None, reveal=.25)
gf.quad(DARK, gf.width*.14-.7, gf.width*.14+.7, 2.9, 3.2, .02)
g.close()
for i, e in enumerate(g.edges):
    if i != g.main:
        e.quad(GREY, 0, e.width, g.base, 4.2, .02)
cap(g.core, C('b5ad98'), L.host.shape, g.floor+4.2, True)
prism(g.core, C('a8a498'), L.cut(v1=3.0), g.floor+g.base, g.floor)
# Upper storey: recessed balcony on the east two thirds, closed sign bay on the west.
split = W*.72
u = L.wing(L.cut(u1=split, v0=1.8), [3.6], SKY, g.floor+4.2, 0)
uf = dress(u, u.f(22), [('w', .12, 1.6, 1.1, 2.3), ('d', .3, .9, .2, 2.3, {'color': M('4a4f55')}), ('w', .45, 1.8, 1.1, 2.3),
                        ('w', .68, 1.8, 1.1, 2.3), ('w', .88, 1.4, 1.1, 2.3)], bars=None, frame=M('e0e2e0'))
uf.cooler(uf.width*.2, 1.3)
u.close()
for i, e in enumerate(u.edges):
    if i != u.main:
        e.quad(GREY, 0, e.width, 0, 3.6, .02)
v = L.wing(L.cut(u0=split), [3.6], C('e8e6e0'), g.floor+4.2, 0)
vf = dress(v, v.f(22), [('w', .5, 2.2, 1.5, 2.8, {'cols': 2})], bars=None, frame=M('e0e2e0'))
v.close()
for i, e in enumerate(v.edges):
    if i != v.main:
        e.quad(GREY, 0, e.width, 0, 3.6, .02)
vf.quad(C('c8352e'), 0, vf.width, .7, 1.45, .02)
vf.quad(C('c8352e'), 0, vf.width, 3.0, 3.6, .02)
vf.box(C('e8e6e0'), 0, vf.width, 3.6, 5.0, -.2, 0, None, True)
vf.quad(C('c8352e'), .5, vf.width-.5, 4.0, 4.6, .02)
fr = L.front()
fr.box(GREY, 0, W, 3.95, 4.4, -.25, 0, None, True)
fr.box(C('b4c2cf'), 0, split, 4.4, 5.3, -.15, 0, None, True)
fr.box(C('c9c24a'), W*.27, split-.1, 4.0, 5.2, 0, .12, None, True)
fr.quad(C('5f8a50'), W*.33, split-1.2, 4.5, 4.8, .13, g.mid)
fr.box(GREY, 0, split, 7.6, 9.2, -.25, 0, None, True)
fr.streaks(GREY, .2, split-.2, 9.2, scene.rng, 30, 1.2, 0, .86)
for k, col in enumerate((GREY, M('2f5a44'), M('c9a23a'), M('2f5a44'), GREY)):
    c = [.2, W*.27, W*.5, split, W-.2][k]
    fr.box(col, c-.2, c+.2, g.base, 4.0, -.45, -.05, None, True)
    fr.box(C('cfcabd'), c-.3, c+.3, 0, .8, -.55, .05, g.mid, True)
fr.box(C('d8d8d4'), W*.5-.18, W*.5+.18, 4.4, 7.6, -.4, -.05, None, True)
fr.box(GREY, 0, .3, 0, 7.8, -3.0, 0, None, True)
fr.box(GREY, W-.3, W, 0, 4.2, -3.0, 0, None, True)
prism(g.core, GREY, L.host.shape, g.floor+7.6, g.floor+7.8, top=C('8a8882'), bottom=True)
prism(g.core, GREY, L.host.shape.difference(L.host.shape.buffer(-.2, join_style='mitre')).difference(L.R(-5, W+5, -1, .3)), g.floor+7.8, g.floor+8.8)
# East side openings and the small third storey on the roof.
e = u.edges[u.idx(91)]
e.quad(DARK, .8, e.width-.6, 1.2, 2.6, .04)
t = L.wing(L.R(3, 10, 3, 9), [2.6], C('6fa3c4'), g.floor+7.8, 0)
dress(t, t.f(22), [('w', .5, 1.6, 1.0, 2.0)], bars=None)
t.shed(Z('8e9090'), .6, 'right', .6)
fr.railing(M('6a6e70'), split+.5, W-.4, 0, 1.0, 1.2, .5)

# w1426554053: salmon two-storey house behind a red carport.
L = Lot('w1426554053', 'Casa salmón de dos plantas', [2.9, 2.8], C('e3a898'), 24)
w = L.wing(L.cut(v0=5.0))
f = dress(w, w.f(24), [('w', .3, 1.8, 1.0, 2.1), ('d', .7, 1.0, 0, 2.15, {'color': M('5a4a44')})], C('e6e0d4'), bars=IRON, hi=2.9)
dress(w, f, [('w', .45, 2.6, 3.8, 5.0, {'cols': 3, 'frame': M('4a3a36')}), ('k', .82, 1.0, 2.9, 5.0)], lo=2.9, bars=None)
dress(w, w.f(114), [('w', .3, 1.2, 3.9, 5.0), ('w', .7, 1.2, 3.9, 5.0)], bars=None)
w.lid(Z('9a5a4c'), 'gable', 'deep', rise=1.3, eave=.7)
leanto(w, f, -.2, f.width+.2, 5.0, 2.75, Z('a85a58'), M('4a4444'), 4, .25)
frontage(L, w, -.6, (.1, .45), h=1.7, color=M('3a3a3a'), base=.6, plinth_c=C('b0aca2'), gate_h=1.8, gate_color=M('3a3a3a'))

# w1426554050: low cream building glimpsed behind the bus shelter and the footbridge.
L = Lot('w1426554050', 'Casa baja junto al puente', [3.0], C('d8cfb8'), 22)
w = L.wing(L.cut(u0=0, u1=L.W, v0=2.5))
f = dress(w, w.f(22), [('w', .2, 1.4, 1.0, 2.1), ('k', .5, 1.2, 0, 2.2), ('w', .8, 1.4, 1.0, 2.1)], bars=IRON)
plinth(w, f, C('a39d90'), .4)
w.lid(Z('8c6f62'), 'gable', rise=.8, eave=.4)
leanto(w, f, 0, f.width, 2.3, 2.6, Z('8a8c8a'), M('6a6e70'), 4, .25)
L.wing(L.cut(u1=0), [2.8], C('cfc6b0')).shed(Z('8c8e8c'), .5, 'back', .3)

# ---------------------------------------------------------------- terrace ground
edge, T = scene.terraces[0]
reach = T['depth']+T['back']
band = edge.buffer(reach, single_sided=True)
mine = union_all(built)
others = union_all([s for r, s in scene.footprints.items() if r not in scene.plan['refs']])
near = union_all([s for s in built if s.centroid.x < 2300]).buffer(14, join_style='mitre')
area = band.intersection(near).intersection(scene.frame).difference(scene.beside)
area = union_all([g for g in polygons(area.buffer(-.3).buffer(.3)) if g.area > 4])
soil = area.intersection(union_all([s.buffer(2.5) for s in built if s.centroid.x < 2300]))
ground = scene.part('Suelo', 'Mid Suelo de la terraza')
grass = area.difference(mine).difference(others)
slope = band.difference(edge.buffer(T['depth'], single_sided=True))
c0, c1 = T.get('climb', (9, 16))[:2]
climb = edge.buffer(c1+1, single_sided=True).difference(edge.buffer(c0-1, single_sided=True))
# Ease exposed side edges down toward the terrain, away from the street floor and the houses.
rim = area.boundary.difference(scene.beside.buffer(.5))
held = union_all([scene.beside, mine])
street = scene.beside.intersection(area.buffer(5))
memo = {}


def lawn(x, z):
    key = round(x, 3), round(z, 3)
    if key in memo:
        return memo[key]
    p = Point(x, z)
    k = max(smooth(rim.distance(p)/9), 1-smooth((held.distance(p)-1.5)/6))
    h = yard(x, z)-scene.lift(x, z)*(1-k)
    total = level = most = 0
    for pad, (x0, z0, x1, z1), y0 in pads:
        if x0 < x < x1 and z0 < z < z1:
            d = pad.distance(p)
            if d < 4:
                q = 1-smooth(d/4)
                wt = q/(d+.1)**2
                total, level, most = total+wt, level+wt*y0, max(most, q)
    if total:
        most *= smooth(street.distance(p)/2)
        h += (level/total-h)*most
    memo[key] = h
    return h


todo, later = later, None
for make in todo:
    make()
fine = union_all([slope, climb, rim.buffer(9), union_all([q[0] for q in pads]).buffer(4)])
scene.sheet(ground, ('Ground', '7d8a4a', 'grass'), grass.difference(soil), lawn, fine=fine, size=5)
scene.sheet(ground, SOIL, grass.intersection(soil), lawn, fine=fine, size=5)
deep = lambda x, z: scene.terrain(x, z)-.8
for piece in polygons(grass):  # every open edge, also round the footprints of neighbours
    scene.riser(ground, ('Ground', '857a66', 'soil'), piece.boundary, deep, lambda x, z: lawn(x, z)+.03, 1.0)
under = scene.underlay([(LAWN, area, lawn)], size=5, drop=-.5)
for piece in polygons(area.simplify(.4).buffer(-.05)):
    scene.riser(under, C('857a66'), piece.exterior, deep, lambda x, z: lawn(x, z)-.5, 2.5)

# The street floor stops at mapped outlines: close the yards left open inside them.
yards = scene.part('Suelo', 'Mid Patios')
for ref in scene.plan['refs']:
    hole = scene.outline(ref).intersection(scene.beside).difference(mine)
    hole = union_all([g for g in polygons(hole.buffer(-.05).buffer(.05)) if g.area > .5])
    if not hole.is_empty:
        scene.sheet(yards, SOIL if ref < 'w14' and ref != 'w387179933' else ('Ground', '9d998f', 'slab'), hole, yard, fine=climb, offset=-.04)
        scene.riser(yards, ('Ground', '857f73', 'plain'), hole.boundary, deep, lambda x, z: yard(x, z)-.04, 1.5)

if __name__ == '__main__':
    scene.build('Sixteen buildings south of Avenida Domingo Díaz at Paraíso, San Miguelito: houses on Calle Progreso, '
                'a church, a red-banded block, a hardware store and small shops. Heights and details are estimates from open photos.')
