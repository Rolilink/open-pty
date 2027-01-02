# SPDX-License-Identifier: GPL-3.0-or-later
"""Plaza Herrera norte, Casco Antiguo: five buildings composed one by one.

Mapped: the five outlines, names and storey tags (OpenStreetMap), and the grade.
Observed: the street fronts, read from open photos of 2012 to 2026. Heights are
scaled from the photos against the mapped widths.
Inferred: party walls, light wells, most roofs, the middle of the east wall of
the American Trade Hall, the lower rear of Plaza Central and the patio of the Mansion
Baluarte. Each function says so where it applies. Signs, clock and emblems are
blank on purpose.
"""
import copy
from math import atan2, cos, dist, hypot, pi, sin, tan
from pathlib import Path
from random import Random
import sys

from shapely import LineString, Point, Polygon, union_all
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from casco_kit import IRON, Building, Front, arc, shade
from street_kit import Scene, axis, polygons, shift

C = lambda code: ('Concrete', code)
M = lambda code: ('Metal', code)
G = lambda code: ('Glass', code)
HOJA = ('4f7d38', '6b9440', '3c6230', '7fa04c')


def area(points):
    p = points[0]
    total = [0, 0, 0]
    for q, r in zip(points[1:], points[2:]):
        a, b = [q[i]-p[i] for i in range(3)], [r[i]-p[i] for i in range(3)]
        total = [t+a[(i+1) % 3]*b[(i+2) % 3]-a[(i+2) % 3]*b[(i+1) % 3] for i, t in enumerate(total)]
    return hypot(*total)/2


# Shared tools -------------------------------------------------------------
class Edif(Building):
    """Building with a fixed floor level and free wall segments."""
    def __init__(self, scene, ref, name, datum, height, wall, sink=.6):
        levels = [scene.walk_y(*p) for p in orient(Polygon(scene.data[ref]['points']), 1).exterior.coords[:-1]]
        super().__init__(scene, ref, name, [height], wall, sink=sink, lift=datum-(min(levels)+max(levels))/2)

    def span(self, left, right, part=None):
        """Wall between two points, as seen from outside."""
        return Front(part or self.core, self.near, right[:2], left[:2], self.floor)

    def walk(self, f, u):
        """Sidewalk level at u, relative to the floor."""
        x, z, _ = f.at(u, 0, .3)
        return self.scene.walk_y(x, z)-self.floor

    def plate(self, color, shape, y0, y1, part=None, under=None):
        part = part or self.core
        for g in polygons(shape):
            g = orient(Polygon(g.exterior).simplify(.004), 1)
            self._top(color, g, self.floor+y1, part)
            self._under(under or color, g, self.floor+y0, part)
            ring = list(g.exterior.coords)
            for a, b in zip(ring, ring[1:]):
                part.face(color, (*a, self.floor+y0), (*b, self.floor+y0), (*b, self.floor+y1), (*a, self.floor+y1))

    def crown(self, shape, y, up, wall, cap, roof, thick=.22, other=None, also=()):
        """Flat roof, parapet with its inner face, and coping. other = (edge numbers, colour) for walls in another tone, also = more walls in that tone."""
        h = self.floor+y
        inner = shape.buffer(-thick, join_style='mitre')
        self._top(roof, inner, h)
        borde, lados = shape.difference(inner), [self.edges[i] for i in other[0]]+list(also) if other else []
        if other:
            otro = borde.intersection(union_all([Polygon([e.at(u, 0, d)[:2] for u, d in ((0, 1), (e.width, 1), (e.width, -thick), (0, -thick))]) for e in lados]))
            self._top(other[1], otro, h+up)
            borde = borde.difference(otro)
        self._top(cap, borde, h+up)
        for ring, back in ((shape, False), (inner, True)):
            pts = list(orient(ring, 1).exterior.coords)
            for a, b in zip(pts, pts[1:]):
                m = (a[0]+b[0])/2, (a[1]+b[1])/2
                tono = other[1] if any(abs((m[0]-e.p[0])*e.n[0]+(m[1]-e.p[1])*e.n[1]) < thick+.05 for e in lados) else wall
                if back:
                    a, b = b, a
                self.core.face(tono, (*a, h), (*b, h), (*b, h+up), (*a, h+up))

    def hipped(self, color, ring, y, rise, soffit, fascia, cap=True):
        """Hip roof over four corners, with a flat soffit and ridge caps."""
        ring = list(orient(Polygon(ring), 1).exterior.coords)[:-1]
        if dist(ring[0], ring[1]) < dist(ring[1], ring[2]):
            ring = ring[1:]+ring[:1]
        half = dist(ring[1], ring[2])/2
        a = axis(ring[0], ring[1])
        m = [tuple((p+q)/2 for p, q in zip(ring[i], ring[j])) for i, j in ((0, 3), (1, 2))]
        r = [shift(m[0], a, half), shift(m[1], a, -half)]
        lo, hi = self.floor+y, self.floor+y+rise
        for i, tops in enumerate(((r[1], r[0]), (r[1],), (r[0], r[1]), (r[0],))):
            p, q = ring[i], ring[(i+1) % 4]
            self.core.face(color, (*p, lo), (*q, lo), *[(*t, hi) for t in tops])
            self.core.face(fascia, (*p, lo-.16), (*q, lo-.16), (*q, lo), (*p, lo))
        self.core.face(soffit, *[(*p, lo-.16) for p in reversed(ring)])
        if cap:
            tile = C(shade(color[1], .82))
            for p, q in ((ring[0], r[0]), (ring[3], r[0]), (ring[1], r[1]), (ring[2], r[1])):
                self.near.tube(tile, [(*p, lo+.02), (*q, hi+.02)], .09, 4)
            self.near.tube(tile, [(*r[0], hi+.02), (*r[1], hi+.02)], .1, 4)


def saltar(rng, n):
    """Step over n random words, so that a redrawn detail leaves all later ones as they were."""
    rng.getrandbits(32*n)


def fino(f):
    """The same wall, with everything drawn in the close-up part."""
    g = copy.copy(f)
    g.part = f.near
    return g


def ligero(f):
    """Keep the reveals of this wall in the close-up part. The panes stay at all distances."""
    f.recess = lambda color, a, b, lo, hi, back, d, part=None: Front.recess(f, color, a, b, lo, hi, back, d, f.near)
    return f


def vano(f, color, u0, u1, y0, y1, holes, d=0, reveal=.2):
    """Wall with arched openings in few faces. Curved reveals go to the close-up part."""
    f.arcade(color, u0, u1, y0, y1, holes, d, 0, n=8)
    for a, b, lo, sp, r in holes:
        pts = [(a, lo)]+(arc(a, b, sp, r, 8) if r else [(a, sp), (b, sp)])+[(b, lo), (a, lo)]
        for p, q in zip(pts, pts[1:]):
            if dist(p, q) > .001:
                f.near.face(color, f.at(*p, d), f.at(*q, d), f.at(*q, d-reveal), f.at(*p, d-reveal))


def perfil(f, color, pts, d0, d1, part=None, back=True):
    """Extruded outline. pts are (u, y), clockwise as seen from the street."""
    part = part or f.part
    part.face(color, *[f.at(*p, d1) for p in pts])
    if back:
        part.face(color, *[f.at(*p, d0) for p in reversed(pts)])
    for p, q in zip(pts, pts[1:]+pts[:1]):
        part.face(color, f.at(*p, d0), f.at(*q, d0), f.at(*q, d1), f.at(*p, d1))


def mensula(f, color, u, w, y, h, deep, part=None, d=0):
    """Curved corbel under a slab or an oriel."""
    part = part or f.near
    pts = [(0, y), (deep, y), (deep, y-.14), (deep*.72, y-.22-.1*h), (deep*.4, y-.45*h), (deep*.2, y-.75*h), (0, y-h)]
    for v, ring in ((u, pts), (u+w, pts[::-1])):
        part.face(color, *[f.at(v, b, d+a) for a, b in ring])
    for p, q in zip(pts[1:], pts[2:]):
        part.face(color, f.at(u, p[1], d+p[0]), f.at(u+w, p[1], d+p[0]), f.at(u+w, q[1], d+q[0]), f.at(u, q[1], d+q[0]))


def balaustres(f, color, u0, u1, y, h, d, step=.27, piers=3.0, rail=None, ends=True):
    """Bottle balusters between square pedestals. The rails stay at all distances."""
    t = .17
    rail = rail or f.part
    f.box(color, u0, u1, y, y+.1, d-t, d, rail, True)
    f.box(color, u0, u1, y+h-.13, y+h, d-t-.03, d+.03, rail, True)
    n = max(1, round((u1-u0)/piers))
    us = [u0+(u1-u0-.24)*i/n for i in range(n+1)]
    for i, u in enumerate(us):
        if ends or 0 < i < n:
            f.box(color, u, u+.24, y+.1, y+h-.13, d-t, d, f.near, True)
    c, lo, hi = d-t/2, y+.1, y+h-.13
    for a, b in zip(us, us[1:]):
        a, b = a+.24, b
        m = max(1, round((b-a)/step))
        for k in range(m):
            u = a+(k+.5)*(b-a)/m
            rows = [(lo, .05), (lo+.28*(hi-lo), .085), (hi, .038)]
            for (y0, r0), (y1, r1) in zip(rows, rows[1:]):
                p = [f.at(u+i*r0, y0, c+j*r0) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                q = [f.at(u+i*r1, y1, c+j*r1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for i in range(4):
                    f.near.face(color, p[i-1], p[i], q[i], q[i-1])


def lluvia(f, color, spots, rng, d=.012, long=(.5, 1.6), n=3, wide=(.03, .1)):
    """Soft-ended rain runs in one tone near the wall colour. spots are (u0, u1, y) under a sill, slab or coping."""
    for u0, u1, y in spots:
        for _ in range(n):
            w, h = rng.uniform(*wide)*1.3, rng.uniform(*long)
            u = rng.uniform(u0, max(u0, u1-w))
            for k, (a, b, t) in enumerate(((0, 1, 1), (.25, .8, rng.uniform(1.15, 1.5)))):
                x0, x1, m = u+w*a, u+w*b, (b-a)*w
                f.near.face(color, *[f.at(x, v, d+k*.0015) for x, v in (
                    (x1-m*.3, y-h*t), (x0+m*.3, y-h*t), (x0+m*.08, y-h*t*.9), (x0, y), (x1, y), (x1-m*.06, y-h*t*.88))])


def escurrido(f, wall, spots, rng, n=3, long=(.4, 1.1), wide=(.02, .05), d=.008, tint=.88, clear=()):
    """Thin rain marks that fade into the wall, with blunt ends. They stop above every opening in clear."""
    for u0, u1, y in spots:
        for i in range(n):
            w = rng.uniform(*wide)
            u = u0+(u1-u0)*(i+rng.uniform(.15, .85))/n
            h = rng.uniform(*long)
            for a, b, lo, hi in clear:
                if a-.1 < u+w and u-w < b+.1 and lo < y and hi > y-h:
                    h = y-hi-.06
            if h < .05:
                continue
            for k in range(3):
                g, v = w*(1-.16*k), h*(k+rng.uniform(.85, 1))/3
                f.near.face(C(shade(wall[1], tint+(1-tint)*.3*k)), *[f.at(x, t, d+.001*(3-k)) for x, t in (
                    (u+g, y-v), (u-g, y-v), (u-g, y-h*k/3 if k else y), (u+g, y-h*k/3 if k else y))])


def tizne(f, wall, u0, u1, y, rng, drop=.3, d=.006, tint=.93):
    """Soft grime band under a slab or coping: two close tones with an uneven lower edge, never deeper than drop."""
    n = max(2, round((u1-u0)/.45))
    v, low = .7, []
    for _ in range(n+1):
        v = min(1, max(.45, v+rng.uniform(-.18, .18)))
        low.append(v*drop)
    for k, part in enumerate((1, .5)):
        tono = C(shade(wall[1], tint**(k+1)))
        for i in range(n):
            a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
            f.shape(tono, [(b, y-low[i+1]*part), (a, y-low[i]*part), (a, y), (b, y)], d+.003*k, f.near)


def manchon(f, wall, u, y, rx, ry, rng, box, d=.006, tints=(.965, .935)):
    """Mottled render: a loose cloud of small uneven blots in close tones, clipped to box (u0, u1, y0, y1)."""
    for k, (t, many, size) in enumerate(zip(tints, (6, 4), (.5, .22))):
        for _ in range(many):
            cu, cy = u+rx*rng.uniform(-.75, .75), y+ry*rng.uniform(-.75, .75)
            su, sy, a, b = rx*size*rng.uniform(.6, 1.15), ry*size*rng.uniform(.6, 1.15), rng.uniform(0, 6), rng.uniform(0, 6)
            o = []
            for i in range(12):
                g = -2*pi*i/12
                m = 1+.28*sin(2*g+a)+.2*sin(3*g+b)
                o.append((min(box[1], max(box[0], cu+su*m*cos(g))), min(box[3], max(box[2], cy+sy*m*sin(g)))))
            f.shape(C(shade(wall[1], t)), o, d+.003*k, f.near)


def maceta_flor(part, p, h, rng, color):
    """Pot with a green plant and blossoms, each on its own stem."""
    x, z, y = p
    mata(part, p, h, rng, leaves=11, size=.36, pot=C('8d5a42'))
    for i in range(9):
        t, e = i*2.4+rng.uniform(-.3, .3), rng.uniform(.08, .3)
        q, top = (x+e*cos(t), z+e*sin(t)), y+h*rng.uniform(.72, 1.02)
        n = (-sin(t)*.012, cos(t)*.012)
        part.face(('Ground', '3c6230', 'plain'), (x-n[0], z-n[1], y+h*.4), (x+n[0], z+n[1], y+h*.4), (q[0]+n[0], q[1]+n[1], top), (q[0]-n[0], q[1]-n[1], top))
        part.post(('Ground', color, 'plain'), q, q, top-.05, top+.03, .03, .075, 5)


def copa(part, p, r, rng):
    """Loose, rounded cloud of a trained tree: small uneven leaf clumps and free leaves all round them."""
    x, z, y = p
    verde = lambda v: ('Ground', v, 'plain')
    bultos = [(0, 0, 0, .55*r)]
    for k in range(7):
        t, e = k*2.4+rng.uniform(-.4, .4), r*rng.uniform(.45, .8)
        bultos.append((e*cos(t), e*sin(t), rng.uniform(-.06, .07), r*rng.uniform(.26, .42)))
    for k, (dx, dz, dy, s) in enumerate(bultos):
        giro = rng.uniform(0, 2)
        anillos = [[(x+dx+s*m*rng.uniform(.82, 1.15)*cos(giro+2*pi*i/7), z+dz+s*m*rng.uniform(.82, 1.15)*sin(giro+2*pi*i/7), y+dy+s*h+rng.uniform(-.015, .015)) for i in range(7)]
                   for m, h in ((.5, -.55), (1, -.08), (.68, .5))]
        for lo, hi, g in ((anillos[0], anillos[1], '355a2b'), (anillos[1], anillos[2], rng.choice(('4f7d38', '47733a')))):
            for i in range(7):
                part.face(verde(g), lo[i], hi[i], hi[i-1], lo[i-1])
        part.face(verde('2f5127'), *anillos[0])
        part.face(verde(rng.choice(HOJA[:2])), *anillos[2][::-1])
        for i in range(26):
            # Leaves stand away from the clump in every direction.
            t, a = i*2.4+giro, rng.uniform(-.5, 1.25)
            e, l = s*rng.uniform(.8, 1.12), rng.uniform(.07, .14)
            c = (x+dx+e*cos(a)*cos(t), z+dz+e*cos(a)*sin(t), y+dy+e*.68*sin(a))
            q = (c[0]+l*cos(t), c[1]+l*sin(t), c[2]+l*rng.uniform(-.35, .8))
            n = (-sin(t)*l*.33, cos(t)*l*.33)
            m = [(c[j]+q[j])/2 for j in range(3)]
            part.face(verde(rng.choice(HOJA)), c, (m[0]+n[0], m[1]+n[1], m[2]+.02), q, (m[0]-n[0], m[1]-n[1], m[2]+.02))


def toldo(f, u0, u1, y, color, out=.75, drop=.5):
    """Small sloping awning on two arms."""
    f.part.face(color, f.at(u1, y-drop, out), f.at(u0, y-drop, out), f.at(u0, y, .04), f.at(u1, y, .04))
    low = (color[0], shade(color[1], .6))
    f.near.face(low, f.at(u0, y-drop-.02, out), f.at(u1, y-drop-.02, out), f.at(u1, y-.02, .04), f.at(u0, y-.02, .04))
    f.near.face(color, *[f.at(u, v, out) for u, v in ((u1, y-drop-.16), (u0, y-drop-.16), (u0, y-drop), (u1, y-drop))])
    for u, s in ((u0, 1), (u1, -1)):
        pts = [f.at(u, y-drop, out), f.at(u, y-drop-.16, out), f.at(u, y-.3, .04), f.at(u, y, .04)]
        f.near.face(low, *pts[::s])


def mata(part, p, h, rng, color=None, leaves=9, size=.3, pot=None):
    """Potted plant: a loose dark body with blades growing out of it. p is (x, z, y)."""
    x, z, y = p
    if pot:
        part.post(pot, (x, z), (x, z), y, y+.3, .13, .19, 6)
        y += .28
    green = lambda: ('Ground', color or rng.choice(HOJA), 'plain')
    low = ('Ground', color or '35562b', 'plain')
    top = y+h*.72
    part.post(low, (x, z), (x, z), y, y+h*.35, size*.18, size*.62, 5)
    part.post(low, (x, z), (x, z), y+h*.35, top, size*.62, size*.12, 5, False)
    for i in range(round(leaves*1.9)):
        t, v = i*2.4+rng.uniform(-.3, .3), y+h*rng.uniform(.12, .78)
        body = size*.5*(1-abs((v-y)/h-.35))
        s, k = size*rng.uniform(.6, 1.15), rng.uniform(-.25, .75)
        c = (x+body*cos(t), z+body*sin(t))
        e = (c[0]+s*cos(t), c[1]+s*sin(t))
        n = (-sin(t)*s*.24, cos(t)*s*.24)
        m = ((c[0]+e[0])/2, (c[1]+e[1])/2)
        part.face(green(), (*c, v), (m[0]+n[0], m[1]+n[1], v+k*s*.7), (*e, v+k*s), (m[0]-n[0], m[1]-n[1], v+k*s*.7))


def rejas(f, u0, u1, y0, y1, d, color=IRON, step=.14, rows=(0, .5, 1), bar=.02):
    """Flat iron bars with cross rails."""
    n = max(1, round((u1-u0)/step))
    for i in range(n+1):
        u = u0+(u1-u0-bar)*i/n
        f.quad(color, u, u+bar, y0, y1, d, f.near)
    for r in rows:
        y = y0+(y1-y0-.04)*r
        f.quad(color, u0, u1, y, y+.04, d+.006, f.near)


def rombos(f, u0, u1, y0, y1, d, color, pitch=.3, bar=.022):
    """Diamond lattice."""
    h, w = y1-y0, u1-u0
    for s in (1, -1):
        n = int((w+h)/pitch)+1
        for i in range(n):
            a = i*pitch-h
            lo, hi = max(a, 0), min(a+h, w)
            if hi-lo < .05:
                continue
            p, q = (lo, lo-a), (hi, hi-a)
            if s < 0:
                p, q = (w-q[0], q[1]), (w-p[0], p[1])
            k = bar*.7
            f.near.face(color, *[f.at(u0+u, y0+v, d) for u, v in ((p[0], p[1]-k), (p[0], p[1]+k), (q[0], q[1]+k), (q[0], q[1]-k))])


def lamas(f, u0, u1, y0, y1, d, color, n):
    """Louvre panel: dark back and tilted blades."""
    f.quad(C('1b1c1e'), u0, u1, y0, y1, d)
    for i in range(n):
        a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+.8)/n
        f.near.face(color, f.at(u1, a, d+.08), f.at(u0, a, d+.08), f.at(u0, b, d+.015), f.at(u1, b, d+.015))


def bloques(f, u0, u1, y0, y1, d, glass, joint, cell=.3):
    """Glass block panel: pane with joints."""
    f.quad(glass, u0, u1, y0, y1, d)
    for n, a, b, up in ((round((u1-u0)/cell), u0, u1, True), (round((y1-y0)/cell), y0, y1, False)):
        for i in range(1, max(1, n)):
            v = a+(b-a)*i/n
            f.quad(joint, *((v-.014, v+.014, y0, y1) if up else (u0, u1, v-.014, v+.014)), d+.008, f.near)


def pegada(f, u0, u1, y0, y1, frame, glass=G('2c373b'), cols=2, rows=3, trim=None):
    """Window of a quiet wall: raised casing with the pane inside it."""
    g = fino(f)
    g.quad(glass, u0, u1, y0, y1, .012)
    for a, b, c, e in ((u0-.1, u0, y0-.1, y1+.1), (u1, u1+.1, y0-.1, y1+.1), (u0, u1, y1, y1+.1), (u0, u1, y0-.1, y0)):
        g.box(trim or frame, a, b, c, e, 0, .07)
    for i in range(1, cols):
        u = u0+(u1-u0)*i/cols
        g.quad(frame, u-.02, u+.02, y0, y1, .03)
    for i in range(1, rows):
        y = y0+(y1-y0)*i/rows
        g.quad(frame, u0, u1, y-.016, y+.016, .034)


# 1. American Trade Hotel ---------------------------------------------------
def hotel(s):
    """Observed: both street fronts. Inferred: light wells, party walls, roof planes."""
    W, CREMA, NEGRO, ACERO = C('f1f0ea'), C('ece6d6'), C('1b1b1d'), M('1c1c1e')
    SOMBRA, TEJA, ALERO, TUBO = C('e0dfd8'), ('Ground', 'b5532f', 'teja'), C('5a2f26'), M('8f9190')
    VIDRIO, TOLDO = G('232b2e'), C('5a5550')
    b, rng = Edif(s, 'w301268565', 'American Trade Hotel', 13.27, 19.6, W), s.rng
    f = b.front(10)
    w = f.width
    sur_hotel(b, f, w, rng, W, CREMA, NEGRO, ACERO, SOMBRA, TUBO, VIDRIO, TOLDO)
    norte_hotel(b, b.front(4), rng, W, CREMA, NEGRO, ACERO, SOMBRA, TUBO, VIDRIO, TOLDO)

    # West wall over the two-storey neighbour, seen in 2015 and 2024.
    e = b.front(11)
    e.quad(W, 0, e.width, b.base, 19.6)
    for y in (10.7, 14.4):
        pegada(e, e.width-2.6, e.width-1.9, y, y+1.3, ACERO, cols=1, rows=2, trim=W)
    pegada(e, e.width-8.2, e.width-6.0, 15.2, 17.2, CREMA, cols=5, rows=4, trim=W)
    escurrido(e, W, [(1, e.width-1, 19.3)], rng, n=6, long=(.6, 1.8), tint=.92)
    # Inferred: other party walls stay blank below the neighbours and get a few lights above.
    for i, spots in ((9, (4, 11)), (3, (5.7,)), (5, (5.7,)), (12, (3.6,))):
        e = b.front(i)
        e.quad(W, 0, e.width, b.base, 19.6)
        for u in spots:
            pegada(e, u-.5, u+.5, 14.2, 15.9, CREMA, trim=W)
    # Inferred: light wells with cream casements on every floor.
    for i in (0, 1, 2, 6, 7, 8):
        e = b.front(i)
        e.quad(W, 0, e.width, b.base, 19.6)
        for y in (6.6, 10.3, 14.0, 17.3):
            for u in ((e.width*.3, e.width*.72) if e.width > 6 else (e.width*.5,)):
                pegada(e, u-.55, u+.55, y, y+(1.9 if y < 17 else 1.5), CREMA, rows=4 if y < 17 else 3, trim=W)
        fino(e).box(TUBO, .25, .36, .5, 19.3, .02, .13)

    # Low hipped tile roofs over both wings. Ridge lines are inferred.
    P = lambda u, d: f.at(u, 0, d)[:2]
    b.hipped(TEJA, [P(-.45, 1.8), P(w+.45, 1.8), P(w+.45, -16.3), P(-.45, -16.3)], 19.76, 2.0, ALERO, C('6b4a3c'))
    k = b.edges[4]
    Q = lambda u, d: k.at(u, 0, d)[:2]
    b.hipped(TEJA, [Q(-.45, 1.75), Q(k.width+.45, 1.75), Q(k.width+.45, -11.9), Q(-.45, -11.9)], 19.76, 1.55, ALERO, C('6b4a3c'))
    b.hipped(TEJA, [Q(6.9, -9), Q(14.7, -9), Q(14.7, -19.5), Q(6.9, -19.5)], 19.72, .9, ALERO, C('6b4a3c'), False)
    # Gutters and the line of rafters under the eave.
    for h, W0, out in ((f, w, 1.8), (k, k.width, 1.75)):
        g = fino(h)
        g.box(TUBO, -.45, W0+.45, 19.62, 19.74, out, out+.13, back=True)
        for i in range(round(W0/.9)):
            u = .2+i*.9
            g.box(C('44241d'), u, u+.09, 19.5, 19.6, 1.0, out-.02)
    # Tiled hut, white plant and antenna near the north-west, as in 2015.
    x, z = P(5.2, -9.5)
    b.core.bar(C('e4e2da'), (x, z), f.a, 3.2, 2.4, b.floor+20.4, b.floor+22.1)
    c = [shift((x, z), f.a, i, j) for i, j in ((-1.9, -1.5), (1.9, -1.5), (1.9, 1.5), (-1.9, 1.5))]
    b.hipped(TEJA, c, 22.25, .5, ALERO, C('6b4a3c'), False)
    x, z = P(8.2, -8.6)
    b.near.bar(M('dcdcd6'), (x, z), f.a, 1.6, 1.0, b.floor+21.2, b.floor+22.3)
    b.near.post(M('7c7f80'), P(6.6, -7), P(6.6, -7), b.floor+21, b.floor+23.6, .03, .02, 4)


def voladizo(f, y, u0, u1, deep, W, n, h=.16, thick=.14):
    """Thin slab on flat cantilever beams."""
    f.box(W, u0, u1, y-thick, y, 0, deep)
    f.box(W, u0, u1, y-thick-.07, y-thick, deep-.1, deep-.02, f.near)
    for i in range(n+1):
        u = u0+.05+(u1-u0-.3)*i/n
        f.box(W, u, u+.2, y-thick-h, y-thick, 0, deep-.1, f.near)


def globo(f, u, y, d=.1):
    """Pale globe under a wide dark hood, on a curved arm (photos 482106406446614 and 915959359245767)."""
    PARDO = M('4a3a31')
    fino(f).box(PARDO, u-.05, u+.05, y+.12, y+.3, d, d+.03)
    f.near.tube(PARDO, [f.at(u, y+h, d+e) for e, h in ((.02, .2), (.1, .3), (.2, .33), (.28, .28), (.3, .2))], .016, 5)
    x, z, h = f.at(u, y, d+.3)
    for lo, hi, r0, r1, color in ((.1, .13, .2, .19, PARDO), (.13, .18, .19, .09, PARDO), (.18, .25, .07, .04, PARDO),
                                  (.04, .1, .125, .11, G('f1ecdc')), (-.04, .04, .1, .125, G('f1ecdc')), (-.1, -.04, .045, .1, G('f1ecdc'))):
        f.near.post(color, (x, z), (x, z), h+lo, h+hi, r0, r1, 12)


def voluta(f, color, u, w, y, h, deep, part=None):
    """Full corbel in three scrolled lobes that shrink towards the wall."""
    part = part or f.near
    top = [(0, y), (deep, y), (deep, y-.12)]
    stops = [(deep*.97, y-.12), (deep*.66, y-.4*h), (deep*.36, y-.7*h), (.04, y-.97*h)]
    pts = list(top)
    for (a0, b0), (a1, b1) in zip(stops, stops[1:]):
        k, n = dist((a0, b0), (a1, b1)), 5
        ox, oy = -(b1-b0)/k, (a1-a0)/k
        for i in range(n+1):
            s = .3*k*sin(pi*i/n)
            pts.append((min(deep, a0+(a1-a0)*i/n+ox*s), b0+(b1-b0)*i/n+oy*s))
    pts.append((0, y-h))
    for v, ring in ((u, pts), (u+w, pts[::-1])):
        part.face(color, *[f.at(v, b, a) for a, b in ring])
    for p, q in zip(pts[1:], pts[2:]):
        if dist(p, q) > .002:
            part.face(color, f.at(u, p[1], p[0]), f.at(u+w, p[1], p[0]), f.at(u+w, q[1], q[0]), f.at(u, q[1], q[0]))


def mirador(b, f, u0, u1, d, y0, y1, W, corbel=mensula):
    """Box oriel: returns its front wall. Sides, floor and top are closed here."""
    a = b.span(f.at(u0, 0, 0), f.at(u0, 0, d))
    c = b.span(f.at(u1, 0, d), f.at(u1, 0, 0))
    for e in (a, c):
        e.quad(W, 0, e.width, y0, y1)
        fino(e).box(W, 0, e.width, y0, y0+.22, 0, .05)
        fino(e).box(W, 0, e.width, 13.3, 13.45, 0, .05)
    f.part.face(W, *[f.at(u, y0, e) for u, e in ((u0, d), (u1, d), (u1, 0), (u0, 0))])
    f.part.face(W, *[f.at(u, y1, e) for u, e in ((u0, 0), (u1, 0), (u1, d), (u0, d))])
    for u in (u0+.05, u1-.43):
        corbel(f, W, u, .38, y0, 1.35, d-.05, f.part)
    return b.span(f.at(u0, 0, d), f.at(u1, 0, d))


def sur_hotel(b, f, w, rng, W, CREMA, NEGRO, ACERO, SOMBRA, TUBO, VIDRIO, TOLDO):
    g = fino(f)
    bays = [(.01, .055, 1), (.105, .19, 2), (.26, .345, 2), (.405, .50, 3), (.555, .613, 1), (.68, .777, 2), (.84, .96, 3)]
    bays = [(a*w, c*w, n) for a, c, n in bays]
    holes = [(a, c, .08, 2.9) for a, c, _ in bays]+[(a+.06, c-.06, 3.6, 5.28) for a, c, _ in bays]
    f.wall(W, 0, w, b.base, 5.56, holes, reveal=.3)
    for j, (a, c, n) in enumerate(bays):
        wide = c-a > 2
        f.quad(VIDRIO, a, c, .08, 2.9, -.3)
        m = n if wide else 2
        for i in range(m+1):
            u = a+(c-a-.08)*i/m
            g.box(ACERO, u, u+.08, .08, 2.9, -.3, -.2)
        g.box(ACERO, a, c, .08, .34, -.3, -.22)
        g.box(ACERO, a, c, 2.8, 2.9, -.3, -.2)
        if j in (1, 4, 5):
            # Glazed doors with mid rails and pulls.
            g.box(ACERO, a, c, 1.02, 1.1, -.3, -.23)
            g.box(ACERO, a, c, 2.2, 2.28, -.3, -.23)
            g.box(M('a58a4c'), (a+c)/2+.1, (a+c)/2+.13, .95, 1.4, -.22, -.17)
        if j == 1:
            for i in range(9):
                u = a+.1+(c-a-.2)*i/9
                g.quad(C('b9bdb8' if i % 2 else 'a9ada8'), u, u+(c-a-.2)/9, .36, 2.78, -.285)
        cols = 5 if wide else 3
        f.window(a+.06, c-.06, 3.6, 5.28, 0, .26, VIDRIO, ACERO, cols, 4, .04)
        for u, v in ((a+.06, .28), (c-.06, -.28)):
            pts = [(u, 5.28), (u+v, 5.28), (u, 5.0)]
            f.near.face(W, *[f.at(*p, .002) for p in (pts if v > 0 else pts[::-1])])
        g.box(W, a-.02, c+.02, 2.9, 3.5, 0, .07)
        g.box(W, a-.06, c+.06, 3.4, 3.5, .07, .14)
        g.box(W, a-.04, c+.04, 2.96, 3.02, .07, .1)
        f.box(NEGRO, a, c, b.base, .1, -.3, .03)
    piers = [(0, bays[0][0])]+[(p[1], q[0]) for p, q in zip(bays, bays[1:])]+[(bays[-1][1], w)]
    for a, c in piers:
        f.quad(NEGRO, a, c, b.base, .9, .035)
        g.box(NEGRO, a, c, .9, .93, 0, .05)
        if c-a > .6:
            u, k = (a+c)/2, min(.9, (c-a)*.7)
            g.box(W, u-k/2, u+k/2, .93, 5.1, 0, .09)
            g.box(W, u-k/2-.06, u+k/2+.06, 4.86, 4.93, .0, .13)
            g.box(W, u-k/2-.1, u+k/2+.1, 5.06, 5.24, 0, .17)
            globo(f, u, 3.0, .09)
    g.box(TUBO, w-.22, w-.1, .1, 19.4, .02, .14)
    g.box(M('3a3d3f'), w-.55, w-.4, 3.5, 3.62, .05, .35)

    # Floor 2: one balcony along the whole front.
    voladizo(f, 5.7, 0, w, 1.3, W, 18)
    balaustres(f, W, 0, w, 5.7, 1.0, 1.27, piers=2.9)
    for side in (b.span(f.at(0, 0, 0), f.at(0, 0, 1.27)), b.span(f.at(w, 0, 1.27), f.at(w, 0, 0))):
        balaustres(side, W, 0, side.width, 5.7, 1.0, 0, piers=2, ends=False)
    ligero(f)
    o1, o2, o3, o4 = 0, .12*w, .517*w, .654*w
    abajo = [(.06, 1.5), (.185, 1.5), (.315, 1.5), (.445, 1.5), (.585, 2.3), (.73, 1.6), (.90, 1.6)]
    arriba = [(.185, 1.5), (.315, 1.5), (.445, 1.5), (.73, 1.6), (.90, 1.6)]
    holes = [(c*w-k/2, c*w+k/2, 5.72, 8.55) for c, k in abajo]+[(c*w-k/2, c*w+k/2, 9.72, 12.35) for c, k in arriba]
    f.wall(W, 0, w, 5.56, 13.4, holes, reveal=.22)
    for i, h in enumerate(holes):
        k = fino(f)
        f.quad(G('39464a'), *h, -.2)
        k.door(*h, reveal=.2, color=CREMA, leaves=2 if h[1]-h[0] < 2 else 4, style='glazed', transom=.55, light=G('39464a'))
        if i not in (0, 4):
            toldo(f, h[0]-.12, h[1]+.12, h[3]+.25, TOLDO, .8, .5)
    # Floor 3: iron balconies between and beside the oriels.
    for a, c in ((o2, o3), (o4, .985*w)):
        f.balcony(a+.02, c-.02, 9.7, .95, W, IRON, 1.0, thick=.14, step=.13)
        g.box(IRON, a+.02, c-.02, 9.85, 9.88, .9, .93)
        n = round((c-a)/1.9)
        for i in range(n+1):
            mensula(f, W, a+.06+(c-a-.3)*i/n, .14, 9.56, .42, .8)
    # Oriel at the west end.
    W1 = mirador(b, f, o1, o2, 1.0, 9.55, 17.1, W, voluta)
    c = W1.width/2
    vano(W1, W, 0, W1.width, 9.55, 17.1, [(c-.75, c+.75, 10.6, 12.8, 0), (c-.65, c+.65, 14.2, 15.75, .65)], reveal=.14)
    W1.window(c-.75, c+.75, 10.6, 12.8, 0, .12, G('5a6a6e'), CREMA, 4, 5, .05)
    h = fino(W1)
    h.casing(W, c-.75, c+.75, 10.6, 12.8, w=.18, thick=.06, hood='pediment')
    W1.fill(G('5a6a6e'), c-.65, c+.65, 14.2, 15.75, .65, -.12, n=8)
    for i in range(1, 4):
        h.box(CREMA, c-.65+1.3*i/4-.025, c-.65+1.3*i/4+.025, 14.2, 15.75, -.12, -.07)
    for y in (14.2, 14.72, 15.24):
        h.box(CREMA, c-.65, c+.65, y, y+.05, -.12, -.07)
    W1.fanlight(c-.65, c+.65, 15.75, .65, -.09, CREMA, 3)
    h.casing(W, c-.65, c+.65, 14.2, 15.75, w=.14, thick=.05, rise=.65, key=True)
    for a in (0, W1.width-.22):
        h.box(W, a, a+.22, 9.55, 17.0, 0, .05)
    h.band(W, 13.3, .18, .09)
    h.cornice(W, 16.85, steps=((.1, .06), (.1, .13), (.08, .2)))
    # Central oriel with its broken gable.
    W2 = mirador(b, f, o3, o4, 1.2, 9.55, 17.1, W)
    c = W2.width/2
    vano(W2, W, 0, W2.width, 9.55, 17.1, [(c-1.0, c+1.0, 10.85, 12.3, .42), (c-.85, c+.85, 14.0, 15.95, .85)], reveal=.16)
    h = fino(W2)
    for r, lo, sp, ri, n in ((1.0, 10.85, 12.3, .42, 4), (.85, 14.0, 15.95, .85, 3)):
        W2.fill(G('5a6a6e'), c-r, c+r, lo, sp, ri, -.14, n=8)
        for i in range(n+1):
            u = c-r+(2*r-.06)*i/n
            h.box(CREMA, u, u+.06, lo, sp, -.14, -.08)
        for y in (lo, lo+(sp-lo)*.35, lo+(sp-lo)*.68):
            h.box(CREMA, c-r, c+r, y, y+.05, -.14, -.09)
        W2.fanlight(c-r, c+r, sp, ri, -.1, CREMA, 4)
        h.casing(W, c-r, c+r, lo, sp, w=.16, thick=.06, rise=ri, key=True)
    W2.balcony(c-1.0, c+1.0, 13.95, .32, W, IRON, .55, thick=.08, step=.12)
    for a in (0, W2.width-.3):
        h.box(W, a, a+.3, 9.55, 17.3, 0, .07)
        h.box(W, a-.04, a+.34, 16.6, 16.72, 0, .12)
    h.band(W, 13.25, .16, .08)
    L = W2.width
    perfil(W2, W, [(L, 17.1), (0, 17.1), (0, 17.85), (.55, 18.0), (c-.7, 18.45), (c-.35, 18.75), (c+.35, 18.75),
                   (c+.7, 18.45), (L-.55, 18.0), (L, 17.85)], -.45, 0)
    for s1 in (1, -1):
        a = [(0 if s1 > 0 else L, 17.85), (c-s1*.5, 18.55)]
        pts = [(a[0][0]-s1*.08, a[0][1]), (a[1][0], a[1][1]), (a[1][0], a[1][1]+.16), (a[0][0]-s1*.08, a[0][1]+.16)]
        perfil(h, W, pts[::-1] if s1 > 0 else pts, -.1, .2)
    h.box(W, c-.3, c+.3, 17.35, 18.35, 0, .1)
    h.box(W, c-.18, c+.18, 17.5, 18.2, .1, .16)

    # Floor 4: loggia on curved brackets, with paired slender columns.
    bays = [(o2, .245*w), (.245*w, .372*w), (.372*w, o3), (o4, .815*w), (.815*w, .99*w)]
    for a, c in ((o2, o3), (o4, .99*w)):
        f.box(W, a, c, 13.3, 13.48, 0, 1.0)
        g.box(W, a, c, 13.2, 13.3, .8, .96)
        f.box(W, a, c, 16.72, 17.1, .74, 1.0, back=True)
        f.quad(W, a, c, 17.08, 17.1, .01)
        f.part.face(W, *[f.at(u, 17.0, e) for u, e in ((a, .8), (c, .8), (c, 0), (a, 0))])
        f.box(W, c-.08 if c > .9*w else a, c if c > .9*w else a+.02, 13.48, 14.38, .1, .95)
    arcs = [((a+c)/2-.72, (a+c)/2+.72, 13.5, 15.45, .72) for a, c in bays]
    vano(f, W, 0, w, 13.4, 19.6, arcs, reveal=.2)
    for a, c, lo, sp, ri in arcs:
        f.fill(G('39464a'), a, c, lo, sp, ri, -.2, n=8)
        k = fino(f)
        k.door(a, c, lo, sp, reveal=.19, color=CREMA, leaves=2, style='glazed', light=G('39464a'), rise=ri)
        k.casing(W, a, c, lo, sp, w=.12, thick=.04, rise=ri, sill=False)
    for a, c in bays:
        balaustres(f, W, a+.16, c-.16, 13.48, .92, .95, step=.3, piers=9, ends=False)
    for u in (o2+.14, .245*w, .372*w, o3-.14, o4+.14, .815*w, .99*w-.12):
        for v in (-.13, .13):
            if o2 <= u+v <= .99*w:
                x, z, _ = f.at(u+v, 0, .86)
                f.near.post(W, (x, z), (x, z), b.floor+13.48, b.floor+16.6, .095, .075, 6)
        g.box(W, u-.27, u+.27, 16.58, 16.72, .74, 1.0, back=True)
        g.box(W, u-.24, u+.24, 13.48, 14.42, .74, .98, back=True)
        mensula(f, W, u-.12, .24, 13.3, .75, .9)
    # Attic over the loggia. Its west end steps back behind a small terrace.
    A = b.span(f.at(o2, 0, 1.0), f.at(w, 0, 1.0))
    L = A.width
    ws = [(a/w*w-o2, c-o2) for a, c in ((.135*w, .24*w), (.255*w, .365*w), (.38*w, .505*w), (.535*w, .637*w), (.668*w, .80*w), (.83*w, .965*w))]
    A.wall(W, 0, L, 17.1, 19.6, [(a, c, 17.9, 19.15) for a, c in ws], reveal=.3)
    k = fino(A)
    for a, c in ws:
        n = max(4, round((c-a)/.62))
        A.window(a, c, 17.9, 19.15, 0, .28, G('20282b'), C('b9b4a6'), n, 1, .06)
        k.box(IRON, a, c, 18.25, 18.28, -.04, -.01)
        k.box(IRON, a, c, 18.05, 18.08, -.04, -.01)
        for u in (a-.24, c+.06):
            k.box(W, u, u+.18, 17.75, 19.45, 0, .09)
    k.cornice(W, 17.12, steps=((.14, .06), (.12, .14), (.1, .24)))
    k.band(W, 19.32, .12, .06)
    for p, q in (((o2, 0), (o2, 1.0)), ((w, 1.0), (w, 0))):
        e = b.span(f.at(p[0], 0, p[1]), f.at(q[0], 0, q[1]))
        e.quad(W, 0, e.width, 17.1, 19.6)
    balaustres(W1, W, 0, W1.width, 17.1, .7, -.02, step=.3, piers=4)
    pegada(f, .9, 2.5, 17.5, 19.0, CREMA, cols=3, rows=1, trim=W)

    # Plants on every terrace, trimmed trees in white planters on the sidewalk.
    for c in (.03, .1, .25, .38, .52, .66, .8, .96):
        x, z, y = f.at(c*w, 5.7, .95)
        mata(f.near, (x, z, y), 1.5, rng, leaves=14, size=.42, pot=C('b9a58c'))
    for c in (.135, .26, .5, .69, .97):
        mata(f.near, f.at(c*w, 9.7, .7), 1.2, rng, leaves=11, size=.34, pot=C('8d5a42'))
    for c in (.255, .36, .66, .835):
        mata(f.near, f.at(c*w, 13.5, .6), 1.6, rng, leaves=12, size=.36, pot=C('b9a58c'))
    for u in (.5, 1.6, 2.8):
        mata(f.near, f.at(u, 17.15, .6), 1.0, rng, leaves=12, size=.36)
    hoja = Random(915)
    for c in (.225, .375, .528, .65, .81):
        # Trained trees: three loose rounded clouds on a crooked trunk, in a white bowl planter (2015).
        u = c*w
        x, z, _ = f.at(u, 0, .62)
        y = b.floor+b.walk(f, u)
        f.near.post(C('dedcd4'), (x, z), (x, z), y, y+.14, .17, .17, 12)
        f.near.post(C('e8e6df'), (x, z), (x, z), y+.14, y+.58, .2, .33, 12)
        tronco = [(x, z, y+.5)]
        for h, r in ((1.02, .5), (1.42, .52), (1.86, .44)):
            t = hoja.uniform(0, 2*pi)
            q = (x+.1*cos(t), z+.1*sin(t), y+h)
            tronco.append(q)
            copa(f.near, q, r, hoja)
        f.near.tube(C('6b5844'), tronco, .03, 5)
    saltar(rng, 7090)
    # Rain grime: a soft band under each slab. It ends above the transoms and awnings.
    tizne(f, W, 0, w, 5.55, rng, .2)
    for a, c in ((o2, o3), (o4, .985*w)):
        tizne(f, W, a, c, 9.56, rng, .4)
        escurrido(f, W, [(a+.3, c-.3, 9.5)], rng, n=4, long=(.25, .6), tint=.91)


def norte_hotel(b, f, rng, W, CREMA, NEGRO, ACERO, SOMBRA, TUBO, VIDRIO, TOLDO):
    """Avenida Central side. Its sidewalk is 1.4 m over the plaza side, the floors stay level."""
    g, w = fino(f), f.width
    y0 = (b.walk(f, 1)+b.walk(f, w-1))/2
    s1, dr, s2 = (.035*w, .42*w), (.455*w, .58*w), (.615*w, .965*w)
    r = (dr[1]-dr[0])/2
    sill, beam, tr, top = y0+.55, y0+2.45, y0+2.85, 5.28
    spring = 5.28-r*.92
    holes = [(*s1, sill, beam, 0), (*s2, sill, beam, 0), (*s1, tr, top, 0), (*s2, tr, top, 0), (*dr, y0+.1, spring, r*.92)]
    vano(f, W, 0, w, b.base, 5.56, holes, reveal=.3)
    for a, c in (s1, s2):
        f.quad(VIDRIO, a, c, sill, beam, -.3)
        n = 5 if c-a > 8 else 4
        for i in range(n+1):
            u = a+(c-a-.07)*i/n
            g.box(ACERO, u, u+.07, sill, beam, -.3, -.22)
        for i in range(n):
            # White half-height curtains seen in 2024.
            u = a+(c-a)*i/n+.14
            g.quad(C('d9d8d2'), u, u+(c-a)/n-.2, sill+.04, sill+.82, -.28)
        g.box(ACERO, a, c, sill, sill+.06, -.3, -.2)
        g.box(ACERO, a, c, beam-.06, beam, -.3, -.2)
        f.window(a, c, tr, top, 0, .26, VIDRIO, ACERO, 16 if c-a > 8 else 14, 3, .032)
        for i in range(1, 4):
            u = a+(c-a)*i/4
            g.box(ACERO, u-.05, u+.05, tr, top, -.26, -.18)
        g.box(W, a-.02, c+.02, beam, tr, 0, .07)
        g.box(W, a-.05, c+.05, tr-.1, tr, .07, .13)
    a, c = dr
    f.fill(VIDRIO, a, c, y0+.1, spring, r*.92, -.3, n=8)
    door = spring-.22
    g.box(W, a, c, door, spring, -.3, .03)
    for i in range(3):
        u = a+(c-a-.08)*i/2
        g.box(ACERO, u, u+.08, y0+.1, door, -.3, -.22)
    for i in range(1, 6):
        y = y0+.1+(door-y0-.1)*i/6
        g.box(ACERO, a, c, y-.015, y+.015, -.3, -.24)
    for u in (a+r*.5, a+r*1.5):
        g.box(ACERO, u-.015, u+.015, y0+.1, door, -.3, -.24)
    f.fanlight(a, c, spring, r*.92, -.27, ACERO, 7)
    g.casing(W, a, c, y0+.5, spring, w=.17, thick=.07, rise=r*.92, key=True, sill=False)
    for u in (a+.05, c-.2):
        g.box(W, u, u+.15, door-.25, door, -.1, .12)
    f.box(C('8c8982'), a-.1, c+.1, b.base, y0+.13, -.3, .3)
    # Black stone plinth, fluted pilasters with leaf capitals.
    for p, q in ((0, a), (c, w)):
        f.quad(NEGRO, p, q, b.base, y0+.5, .03)
        g.box(NEGRO, p, q, y0+.47, y0+.5, 0, .05)
    for u, k in ((s1[0]/2, .5), ((s1[1]+a)/2, .5), ((c+s2[0])/2, .5), ((s2[1]+w)/2, .5)):
        g.box(W, u-k/2, u+k/2, y0+.5, 4.95, 0, .08)
        for i in range(4):
            v = u-k/2+k*(i+.7)/4.9
            g.quad(SOMBRA, v, v+.035, y0+.75, 4.7, .085)
        g.box(W, u-k/2-.05, u+k/2+.05, 4.95, 5.12, 0, .13)
        g.box(W, u-k/2-.1, u+k/2+.1, 5.12, 5.3, 0, .18)
        for i in range(3):
            v = u-k/2+.06+i*(k-.12)/2
            g.shape(SOMBRA, [(v+.06, 4.97), (v-.06, 4.97), (v, 5.16)], .15)
        globo(f, u, tr-.3, .08)
    for u in (.06, w-.2):
        g.box(TUBO, u, u+.13, y0, 19.4, .1, .22)
    # Floor 2 balcony.
    ligero(f)
    voladizo(f, 5.7, 0, w, 1.2, W, 14)
    balaustres(f, W, 0, w, 5.7, 1.0, 1.17, piers=2.7)
    for side in (b.span(f.at(0, 0, 0), f.at(0, 0, 1.17)), b.span(f.at(w, 0, 1.17), f.at(w, 0, 0))):
        balaustres(side, W, 0, side.width, 5.7, 1.0, 0, piers=2, ends=False)
    o1, o2 = .43*w, .605*w
    puertas = [.1, .29, .517, .72, .9]
    holes = [(c*w-.72, c*w+.72, 5.72, 8.5) for c in puertas]+[(c*w-.68, c*w+.68, 9.72, 12.3) for c in puertas if c != .517]
    f.wall(W, 0, w, 5.56, 13.4, holes, reveal=.22)
    for h in holes:
        f.quad(G('39464a'), *h, -.2)
        g.door(*h, reveal=.2, color=CREMA, leaves=2, style='glazed', transom=.55, light=G('39464a'))
        g.casing(W, *h, w=.12, thick=.05, sill=False)
    for c in puertas:
        if c != .517:
            f.balcony(c*w-1.35, c*w+1.35, 9.7, .8, W, IRON, 1.0, thick=.13, step=.13)
            for v in (-1.2, 1.06):
                mensula(f, W, c*w+v, .14, 9.57, .5, .7)
    # Centre oriel over the door, cream multi-pane windows on three sides.
    O = mirador(b, f, o1, o2, 1.05, 9.3, 17.1, W)
    c, h = O.width/2, fino(O)
    vano(O, W, 0, O.width, 9.3, 17.1, [(c-1.25, c+1.25, 10.3, 12.7, 0), (c-1.05, c+1.05, 14.0, 15.6, .8)], reveal=.14)
    O.window(c-1.25, c+1.25, 10.3, 12.7, 0, .12, G('5a6a6e'), CREMA, 6, 5, .05)
    h.casing(W, c-1.25, c+1.25, 10.3, 12.7, w=.14, thick=.05, hood='flat')
    O.fill(G('5a6a6e'), c-1.05, c+1.05, 14.0, 15.6, .8, -.12, n=8)
    for i in range(7):
        u = c-1.05+2.05*i/6
        h.box(CREMA, u, u+.05, 14.0, 15.6, -.12, -.07)
    for y in (14.0, 14.55, 15.1, 15.57):
        h.box(CREMA, c-1.05, c+1.05, y, y+.05, -.12, -.07)
    O.fanlight(c-1.05, c+1.05, 15.6, .8, -.09, CREMA, 5)
    h.casing(W, c-1.05, c+1.05, 14.0, 15.6, w=.14, thick=.05, rise=.8, key=True)
    O.balcony(c-1.2, c+1.2, 13.9, .4, W, IRON, .6, thick=.1, step=.12)
    h.band(W, 13.3, .16, .08)
    h.cornice(W, 16.85, steps=((.1, .06), (.1, .13), (.08, .2)))
    for u, k in ((o1, 1), (o2, -1)):
        e = b.span(f.at(u, 0, 0), f.at(u, 0, 1.05)) if k > 0 else b.span(f.at(u, 0, 1.05), f.at(u, 0, 0))
        pegada(e, .3, .78, 10.4, 12.6, CREMA, G('5a6a6e'), 2, 5, W)
        pegada(e, .3, .78, 14.1, 16.2, CREMA, G('5a6a6e'), 2, 5, W)
    # Floor 4 loggias and attic.
    bays = [(.0, .215*w), (.215*w, o1), (o2, .80*w), (.80*w, w)]
    for a, c in ((0, o1), (o2, w)):
        f.box(W, a, c, 13.3, 13.48, 0, 1.0)
        f.box(W, a, c, 16.72, 17.1, .74, 1.0, back=True)
        f.part.face(W, *[f.at(u, 17.0, e) for u, e in ((a, .8), (c, .8), (c, 0), (a, 0))])
    arcs = [((a+c)/2-.68, (a+c)/2+.68, 13.5, 15.45, .68) for a, c in bays]
    vano(f, W, 0, w, 13.4, 17.1, arcs, reveal=.2)
    for a, c, lo, sp, ri in arcs:
        f.fill(G('39464a'), a, c, lo, sp, ri, -.2, n=8)
        g.door(a, c, lo, sp, reveal=.19, color=CREMA, leaves=2, style='glazed', light=G('39464a'), rise=ri)
    for a, c in bays:
        balaustres(f, W, a+.16, c-.16, 13.48, .92, .95, step=.3, piers=9, ends=False)
    for u in (.14, .215*w, o1-.14, o2+.14, .80*w, w-.14):
        for v in (-.12, .12):
            x, z, _ = f.at(min(w-.1, max(.1, u+v)), 0, .86)
            f.near.post(W, (x, z), (x, z), b.floor+13.48, b.floor+16.6, .09, .075, 6)
        g.box(W, u-.14, u+.14, 16.58, 16.72, .74, 1.0, back=True)
        g.box(W, u-.14, u+.14, 13.48, 14.42, .74, .98, back=True)
        mensula(f, W, u-.1, .2, 13.3, .75, .9)
    A = b.span(f.at(0, 0, 1.0), f.at(w, 0, 1.0))
    ws = [(a*w, c*w) for a, c in ((.03, .2), (.235, .41), (.45, .585), (.625, .785), (.82, .97))]
    A.wall(W, 0, w, 17.1, 19.6, [(a, c, 17.9, 19.15) for a, c in ws], reveal=.3)
    k = fino(A)
    for a, c in ws:
        A.window(a, c, 17.9, 19.15, 0, .28, G('20282b'), C('b9b4a6'), 5, 1, .06)
        for u in (a-.22, c+.05):
            k.box(W, u, u+.17, 17.75, 19.45, 0, .09)
    k.cornice(W, 17.12, steps=((.14, .06), (.12, .14), (.1, .24)))
    for p, q in (((0, 0), (0, 1.0)), ((w, 1.0), (w, 0))):
        e = b.span(f.at(p[0], 0, p[1]), f.at(q[0], 0, q[1]))
        e.quad(W, 0, e.width, 17.1, 19.6)
    for c, y, n in ((.05, 5.7, 16), (.18, 5.7, 12), (.36, 5.7, 14), (.66, 5.7, 14), (.82, 5.7, 12), (.95, 5.7, 16), (.05, 9.7, 12), (.25, 9.7, 12), (.33, 9.7, 11),
                    (.68, 9.7, 12), (.86, 9.7, 11), (.94, 9.7, 12), (.04, 13.5, 10), (.25, 13.5, 10), (.78, 13.5, 10), (.96, 13.5, 11)):
        mata(f.near, f.at(c*w, y, .62 if y > 6 else .85), 1.35, rng, leaves=n, size=.38, pot=C('8d5a42'))
    for c in (.14, .4, .6, .88):
        maceta_flor(f.near, f.at(c*w, 5.7, .8), 1.15, rng, 'c2453f')
    # Water marks lie on the wall just under each slab, above the openings.
    tizne(f, W, 0, w, 5.55, rng, .2, tint=.9)
    for c in puertas:
        if c != .517:
            tizne(f, W, c*w-1.3, c*w+1.3, 9.56, rng, .5, tint=.91)


# 2. American Trade Hall ----------------------------------------------------
def hall(s):
    """Observed: north, west and south walls and both ends of the east wall.
    Inferred: the middle of the east wall mirrors the west wall. The map grade
    falls 2.3 m, so the plinth and the sills step down while the heads stay level."""
    W, GRIS, NEGRO = C('f2f2ee'), C('54545a'), C('141416')
    ACERO, VIDRIO, LISO = M('2a2c30'), G('6f8796'), C('e2e2dc')
    b, rng = Edif(s, 'w301268622', 'American Trade Hall', 12.3, 13.2, W, .7), s.rng
    R = 1.15
    ring = orient(b.shape.buffer(-R, join_style='mitre').buffer(R, quad_segs=3).simplify(.01), 1)
    b.shape = ring
    pts = list(ring.exterior.coords)
    limits = []
    for i, f in enumerate(b.edges):
        on = []
        for x, z in pts[:-1]:
            v = (x-f.p[0], z-f.p[1])
            if abs(v[0]*f.n[0]+v[1]*f.n[1]) < .02:
                on.append(v[0]*f.a[0]+v[1]*f.a[1])
        limits.append((min(on), max(on)))
    norte, sur = 3.3, 1.6
    plinto = ring.buffer(.07, quad_segs=3)
    corners = [Point(p) for p in Polygon(s.data[b.ref]['points']).exterior.coords[:-1]]
    for p in corners:
        # The turn is not square, so each corner has its own tangent length.
        reach = min(dist((p.x, p.y), f.at(u, 0)[:2]) for f, lim in zip(b.edges, limits) for u in lim)+.05
        zona = plinto.difference(ring).intersection(p.buffer(reach, quad_segs=6))
        b.plate(NEGRO, zona, b.base, norte if p.y < 1950 else sur)
    for p, q in zip(pts, pts[1:]):
        if dist(p, q) < 2:
            e = Front(b.core, b.near, p, q, b.floor)
            e.quad(W, 0, e.width, b.base, 13.2)
    # Grey string band and coping run round the corners.
    for grow, y0, y1, color in ((.09, 9.3, 9.72, GRIS), (.13, 9.72, 9.82, GRIS), (.05, 13.12, 13.26, W)):
        if y0 < 13:
            b.plate(color, ring.buffer(grow, quad_segs=2), y0, y1, b.core if y0 < 9.5 else b.near)
            continue
        # The coping is an open ring, so the roof shows .9 m below it.
        fuera, dentro = ring.buffer(grow, quad_segs=2), ring.buffer(-.3, join_style='mitre')
        b._top(color, fuera.difference(dentro), b.floor+y1, b.near)
        for borde, sentido in ((fuera, 1), (dentro, -1)):
            v = list(orient(borde, 1).exterior.coords)[::sentido]
            for p, q in zip(v, v[1:]):
                b.near.face(color, (*p, b.floor+y0), (*q, b.floor+y0), (*q, b.floor+y1), (*p, b.floor+y1))
    b.crown(ring, 12.35, .85, W, W, C('b9b7ae'), .25)
    # Fluted reveals beside every rounded corner.
    for i, (lo, hi) in enumerate(limits):
        g = fino(b.edges[i])
        for u in (lo+.1, lo+.3, lo+.5, hi-.18, hi-.38, hi-.58):
            g.box(W, u, u+.07, norte if i == 0 else 2.4, 13.05, 0, .05)
            g.quad(LISO, u+.075, u+.1, norte if i == 0 else 2.4, 13.05, .004)
        b.done.add(i)
    norte_hall(b, limits[0], norte, W, GRIS, NEGRO, ACERO, VIDRIO, LISO)
    sur_hall(b, limits[2], sur, W, GRIS, NEGRO, ACERO, VIDRIO, LISO)
    oeste = [(1931, 'puerta'), (1937, 'mixto'), (1942, 'alto'), (1946.6, 'alto'), (1951, 'alto'), (1956, 'alto'), (1960.5, 'alto'), (1965, 'alto'), (1971.5, 'gemelo')]
    este = [(1938.3, 'mixto'), (1943.3, 'alto'), (1948, 'alto'), (1952.7, 'alto'), (1957.4, 'alto'), (1962.1, 'alto'), (1966.8, 'alto'), (1971.5, 'alto'), (1977.8, 'celosia')]
    for i, rows, groups in ((3, oeste, (1, 1, 2, 2, 2, 1)), (1, este, (1, 2, 2, 1, 3))):
        largo_hall(b, i, limits[i], rows, groups, norte, sur, W, GRIS, NEGRO, ACERO, VIDRIO)
    techo_hall(b, rng, W, GRIS, ACERO, VIDRIO)


def largo_hall(b, i, lim, rows, groups, norte, sur, W, GRIS, NEGRO, ACERO, VIDRIO):
    f = b.edges[i]
    g = fino(f)
    bays = sorted((((z-f.p[1])/f.a[1]), kind) for z, kind in rows)
    if f.a[1] < 0:
        groups = groups[::-1]
    # Half width of the doorway and width of its fluted jambs.
    VP, JP = 1.14, .6
    # Stepped plinth: one level for each group of bays.
    rows, k, left = [], 0, lim[0]
    for n in groups:
        part = bays[k:k+n]
        k += n
        right = (part[-1][0]+bays[k][0])/2 if k < len(bays) else lim[1]
        t = (left+right)/2/f.width
        t = t if f.a[1] > 0 else 1-t
        # The last group reaches the south corner at the level of the south plinth.
        # On the east side it takes three bays, as photos 482106406446614 and 801765194074005 show.
        ultimo = k == (len(bays) if f.a[1] > 0 else n)
        top = norte if t < .12 else sur if ultimo else min(norte, max(sur, b.walk(f, (left+right)/2)+1.0+.5*t))
        rows += [(u, kind, top, left, right) for u, kind in part]
        # The plinth stops at the jambs of the door and closes against them.
        puerta = [u for u, kind in part if kind == 'puerta']
        for p, q in ((left, puerta[0]-VP-JP+.01), (puerta[0]+VP+JP-.01, right)) if puerta else ((left, right),):
            f.box(NEGRO, p, q, b.base, top, 0, .07)
            g.box(C('2b2b2e'), p, q, top-.03, top+.02, 0, .1)
        left = right
    holes, half = [], dict(alto=1.3, puerta=VP, mixto=1.15, gemelo=1.25, celosia=1.12)
    for u, kind, top, *_ in rows:
        lo = max(b.walk(f, u+e) for e in (-VP, 0, VP))+.05 if kind == 'puerta' else top
        holes.append((u-half[kind], u+half[kind], lo, 7.7))
        # East side: a square vent at the south end, then wide windows standing on the band.
        holes.append((u-.68, u+.68, 10.55, 11.95) if i == 3 else (u-.62, u+.62, 10.6, 11.84) if kind == 'celosia' else (u-.98, u+.98, 9.9, 12.0))
    f.wall(W, *lim, b.base, 12.4, holes, reveal=.34, jamb=GRIS)
    for (u, kind, top, *_), h in zip(rows, holes[::2]):
        a, c, lo, hi = h
        if kind == 'puerta':
            puerta_hall(b, f, a, c, lo, hi, JP, GRIS, ACERO, VIDRIO)
            continue
        # Dark surround: jambs in two steps and a shouldered lintel.
        foot = lo
        for x, y, p in ((a-.42, a, 1), (c, c+.42, -1)):
            f.box(GRIS, x, y, foot, 7.95, 0, .1)
            g.box(GRIS, *((x+.24, y) if p > 0 else (x, y-.24)), foot, 8.15, .1, .16)
        f.box(GRIS, a-.22, c+.22, 7.7, 8.4, 0, .13)
        g.box(GRIS, a-.02, c+.02, 7.7, 8.2, .13, .19)
        D = -.3
        if kind == 'alto':
            n = max(6, round((hi-lo)/.72))
            f.window(a, c, lo, hi, 0, .3, VIDRIO, ACERO, 4, n, .045)
            for v in (a+(c-a)/2, ):
                g.box(ACERO, v-.05, v+.05, lo, hi, D, D+.09)
            for j in (n//3, 2*n//3):
                y = lo+(hi-lo)*j/n
                g.box(ACERO, a, c, y-.045, y+.045, D, D+.09)
        elif kind == 'mixto':
            m, n = lo+(hi-lo)*.42, lo+(hi-lo)*.6
            f.window(a, c, lo, m, 0, .3, VIDRIO, ACERO, 4, 3, .045)
            f.window(a, c, n, hi, 0, .3, VIDRIO, ACERO, 4, 3, .045)
            enjuta(f, a, c, m, n, D+.08, GRIS)
        elif kind == 'celosia':
            # One dark opening: two windows on top, ribbed spandrel, two tall louvre panels.
            e = (a+c)/2
            m, n = lo+(hi-lo)*.42, lo+(hi-lo)*.71
            for p, q in ((a, e-.08), (e+.08, c)):
                lamas(f, p+.07, q-.07, lo+.07, m-.05, -.22, C('606066'), 17)
                f.window(p+.05, q-.05, n, hi-.05, 0, .24, VIDRIO, ACERO, 3, 3, .035)
                enjuta(f, p, q, m, n, -.2, GRIS)
                for v in (p, q-.07):
                    g.box(GRIS, v, v+.07, lo, hi, -.3, -.1)
                for y in (lo, m-.05, n-.04, hi-.06):
                    g.box(GRIS, p, q, y, y+.08, -.3, -.1)
            f.box(GRIS, e-.08, e+.08, lo, hi, D, -.06)
        else:
            e = (a+c)/2
            m, n = lo+(hi-lo)*.4, lo+(hi-lo)*.55
            for p, q in ((a, e-.16), (e+.16, c)):
                f.window(p, q, lo, m, 0, .3, VIDRIO, ACERO, 2, 4, .045)
                f.window(p, q, n, hi, 0, .3, VIDRIO, ACERO, 2, 4, .045)
                enjuta(f, p, q, m, n, D+.08, GRIS)
            f.box(GRIS, e-.16, e+.16, lo, hi, D, -.02)
            for p, q in ((a+.1, e-.2), (e+.2, c-.1)):
                lamas(f, p, q, max(b.walk(f, u)+.35, top-1.1), top-.2, .08, C('33343a'), 8)
    for h, row in zip(holes[1::2], rows):
        if row[1] == 'celosia':
            lamas(f, *h, -.2, C('3c3d42'), 9)
        else:
            f.window(*h, 0, .2, VIDRIO, ACERO, 3 if i == 3 else 4, 3, .05)
        g.box(W, h[0]-.06, h[1]+.06, h[2]-.1, h[2], 0, .07)
    # Planter boxes on the sidewalk in front of the glazed bays (2015).
    if i == 3:
        for u in (holes[4][1]+.9, holes[8][1]+.9, holes[12][1]+.9):
            x, z, _ = f.at(u, 0, .55)
            y = b.floor+b.walk(f, u)
            b.near.bar(C('8d8a82'), (x, z), f.a, 1.1, .55, y-.1, y+.5)
            mata(b.near, (x, z, y+.45), .6, b.scene.rng, leaves=9, size=.35)
    else:
        # Shrub by the third bay from the south, then a row of pots along the passage. The first bays stand clear.
        u = rows[2][0]+2.1
        x, z, _ = f.at(u, 0, .6)
        y = b.floor+b.walk(f, u)
        for k, h in ((-.35, 1.9), (.3, 2.3), (.75, 1.6)):
            q = f.at(u+k, 0, .55+.1*k)
            mata(b.near, (q[0], q[1], y-.05), h, b.scene.rng, color='35562b' if k < 0 else None, leaves=20, size=.62)
        for u in (20, 29.4, 38.6, 46.6):
            x, z, _ = f.at(u, 0, .42)
            mata(b.near, (x, z, b.floor+b.walk(f, u)), 1.1, b.scene.rng, leaves=12, size=.42, pot=C('7c7a73'))


def puerta_hall(b, f, a, c, lo, hi, J, GRIS, ACERO, VIDRIO):
    """Door bay at the north end of the west wall. Observed in photos 309177290650312 and 1193545621118605:
    fluted jambs, corrugated spandrel, transom in two paned groups, zigzag frieze, framed leaves with narrow
    panes at the margins. Inferred, behind a parked car there: the foot of the leaves, the pulls and the threshold.
    The map grade leaves less height here than the photos, so each part is a little lower."""
    g, e, D = fino(f), (a+c)/2, -.3
    HOJA_P, HONDO, CLARO = C('58575e'), C('3e3e44'), C('5f5f66')
    k0, k1, t0, t1, s0, s1 = lo+2.12, lo+2.42, lo+2.46, lo+3.27, lo+3.27, lo+4.47
    # Jambs down to the ground, each with four flutes on the outer side and a flat inner strip.
    for s, x in ((-1, a), (1, c)):
        f.box(GRIS, *sorted((x, x+s*J)), b.base, 7.95, 0, .1)
        g.box(GRIS, *sorted((x, x+s*.17)), lo, 8.15, .1, .17)
        g.quad(HONDO, *sorted((x+s*.17, x+s*(J-.01))), lo, 7.9, .104)
        for i in range(4):
            g.box(GRIS, *sorted((x+s*(.21+.1*i), x+s*(.27+.1*i))), lo, 7.95, .1, .17-.012*i)
    f.box(GRIS, a-.3, c+.3, 7.7, 8.4, 0, .13)
    g.box(GRIS, a-.02, c+.02, 7.7, 8.2, .13, .19)
    # Threshold between the jambs, down into the sidewalk.
    f.box(C('4b4b50'), a, c, b.base, lo+.02, D-.1, .16)
    f.quad(GRIS, a, c, lo, s1, D)
    # Upper window: four lights by two.
    f.window(a, c, s1+.1, hi, 0, .3, VIDRIO, ACERO, 4, 2, .045)
    # Corrugated spandrel: folded sheet between two rails.
    for y0, y1 in ((s0, s0+.1), (s1-.02, s1+.12)):
        g.box(GRIS, a, c, y0, y1, D, D+.18)
    n, y0, y1 = 11, s0+.1, s1-.02
    w = (c-a)/n
    for i in range(n):
        u, m, v = a+w*i, a+w*(i+.5), a+w*(i+1)
        for p, q, dp, dq, tono in ((u, m, .03, .13, CLARO), (m, v, .13, .03, HONDO)):
            f.near.face(tono, f.at(q, y0, D+dq), f.at(p, y0, D+dp), f.at(p, y1, D+dp), f.at(q, y1, D+dq))
    # Transom: two groups of two by two panes with a heavy post between them.
    for p, q in ((a+.05, e-.05), (e+.05, c-.05)):
        f.quad(VIDRIO, p, q, t0+.05, t1, D+.02)
        for i in range(3):
            v = p+(q-p-.05)*i/2
            g.box(GRIS, v, v+.05, t0, t1, D, D+.07)
        for y in (t0, (t0+t1)/2):
            g.box(GRIS, p, q, y, y+.05, D, D+.065)
    for p, q in ((a, a+.06), (e-.06, e+.06), (c-.06, c)):
        g.box(GRIS, p, q, t0, t1, D, D+.12)
    # Zigzag frieze: raised chevrons on a dark strip, between two fillets.
    z0, z1 = k0+.07, k1-.05
    g.quad(HONDO, a, c, z0, z1, D+.03)
    for y0, y1, d in ((k0, z0, .12), (z1, t0, .13)):
        g.box(GRIS, a, c, y0, y1, D, D+d)
    w, r = (c-a)/n, .05
    for i in range(n):
        u, m, v = a+w*i, a+w*(i+.5), a+w*(i+1)
        perfil(g, CLARO, [(m, z0), (u, z1-r), (u, z1), (m, z0+r)], D+.03, D+.1, back=False)
        perfil(g, CLARO, [(v, z1-r), (m, z0), (m, z0+r), (v, z1)], D+.03, D+.1, back=False)
    # Two framed leaves. Each light has narrow panes at both margins and a short top row.
    for p, q, s in ((a+.05, e-.008, 1), (e+.008, c-.05, -1)):
        x0, x1, y0, y1 = p+.17, q-.17, lo+.5, k0-.18
        for u0, u1, v0, v1 in ((p, x0, lo+.03, k0-.02), (x1, q, lo+.03, k0-.02), (x0, x1, y1, k0-.02), (x0, x1, lo+.03, y0)):
            g.box(HOJA_P, u0, u1, v0, v1, D, D+.08)
        f.quad(G('27333a'), x0, x1, y0, y1, D+.015)
        for v in (x0+.1, x1-.13):
            g.box(HOJA_P, v, v+.03, y0, y1, D+.015, D+.06)
        for y in (y1-.3, y0+.3):
            g.box(HOJA_P, x0, x1, y, y+.035, D+.015, D+.055)
        g.box(HONDO, x0+.02, x1-.02, lo+.14, y0-.1, D+.08, D+.086)
        v = q-.1 if s > 0 else p+.07
        g.box(M('8f8f8c'), v, v+.03, lo+.85, lo+1.25, D+.11, D+.14, back=True)
        for y in (lo+.9, lo+1.17):
            g.box(M('8f8f8c'), v, v+.03, y, y+.03, D+.08, D+.11)
    g.quad(C('1d1d20'), e-.008, e+.008, lo+.03, k0, D+.01)
    for p, q in ((a, a+.045), (c-.045, c)):
        g.box(GRIS, p, q, lo, k0, D, D+.11)


def enjuta(f, a, c, y0, y1, d, color):
    """Ribbed grey spandrel."""
    f.quad(color, a, c, y0, y1, d)
    n = max(3, round((c-a)/.16))
    for i in range(n):
        u = a+(c-a)*(i+.25)/n
        f.box(color, u, u+(c-a)/n*.5, y0+.04, y1-.04, d, d+.04, f.near)


def farol(f, u, y, d, color=C('5a5a5f')):
    """Trapezoid wall lantern with a dark cap."""
    def level(h, k, o):
        return [f.at(u+i*k, h, d+j) for i, j in ((-1, 0), (1, 0), (1, o), (-1, o))]
    f.near.solid(G('d9d4c0'), level(y, .15, .2), level(y+.62, .27, .34))
    f.near.solid(color, level(y+.62, .31, .38), level(y+.74, .26, .32))
    f.near.solid(color, level(y-.1, .1, .14), level(y, .17, .22))
    for i in (-1, 1):
        f.near.face(color, f.at(u+i*.15+.02, y, d+.21), f.at(u+i*.15-.02, y, d+.21), f.at(u+i*.27-.02, y+.62, d+.35), f.at(u+i*.27+.02, y+.62, d+.35))


def norte_hall(b, lim, top, W, GRIS, NEGRO, ACERO, VIDRIO, LISO):
    f = b.edges[0]
    g, w = fino(f), f.width
    c0, c1, D = .30*w, .70*w, .35
    m, y0 = w/2, b.walk(f, w/2)
    p0, p1, head = m-1.65, m+1.65, 8.65
    ven = [(.165*w-.6, .165*w+.6, top, 6.35), (.835*w-.6, .835*w+.6, top, 6.35)]
    alt = [(.17*w-.62, .17*w+.62, 10.45, 11.7), (.83*w-.62, .83*w+.62, 10.45, 11.7)]
    f.wall(W, lim[0], c0, b.base, 12.4, [ven[0], alt[0]], reveal=.3)
    f.wall(W, c1, lim[1], b.base, 12.4, [ven[1], alt[1]], reveal=.3)
    for h in ven:
        f.window(*h, 0, .28, G('2b353b'), ACERO, 2, 4, .05)
        # The grille lies inside the opening, almost flush with the wall.
        rejas(f, h[0]+.02, h[1]-.02, h[2], h[3]-.9, -.05, IRON, .15, (0, .33, .66, 1))
    for h in alt:
        f.window(*h, 0, .2, VIDRIO, ACERO, 3, 2, .05)
        g.box(W, h[0]-.06, h[1]+.06, h[2]-.1, h[2], 0, .07)
    for a, c in ((lim[0], c0), (c1, lim[1])):
        f.box(NEGRO, a, c, b.base, top, 0, .07)
    # Central block: slightly forward and taller, with stepped sides.
    f.wall(W, c0, c1, b.base, 13.65, [(p0, p1, y0+.05, head)], D, reveal=1.7)
    for a, c in ((c0-.03, p0-.72), (p1+.72, c1+.03)):
        f.box(NEGRO, a, c, b.base, top, 0, D+.07)
    for u, k in ((c0, 1), (c1, -1)):
        e = b.span(f.at(u, 0, -.5), f.at(u, 0, D)) if k > 0 else b.span(f.at(u, 0, D), f.at(u, 0, -.5))
        e.quad(W, 0, e.width, b.base, 13.65)
        e.quad(NEGRO, 0, e.width, b.base, top, .015)
        for i in (.0, .22):
            a = u+k*(.1+i)
            g.box(W, min(a, a+k*.1), max(a, a+k*.1), top, 13.5, D, D+.05)
        g.box(W, *sorted((u, u-k*.22)), top, 13.35, 0, D*.5)
    f.part.face(W, *[f.at(u, 13.65, d) for u, d in ((c0, -.5), (c1, -.5), (c1, D), (c0, D))])
    f.part.face(W, *[f.at(u, y, -.5) for u, y in ((c0, 12.3), (c1, 12.3), (c1, 13.65), (c0, 13.65))])
    # Portal surround in stepped grey flutes.
    for a, c in ((p0-.72, p0), (p1, p1+.72)):
        f.box(GRIS, a, c, b.base, head+.55, D, D+.12)
        for i in range(3):
            u = a+.1+i*.2
            g.box(C('606067'), u, u+.1, y0+.4, head+.35, D+.12, D+.17)
    f.box(GRIS, p0-.72, p1+.72, head, head+.75, D, D+.14)
    g.box(C('606067'), p0-.5, p1+.5, head+.12, head+.24, D+.14, D+.2)
    # Crest with scrolls and a blank cartouche.
    r = [(m+1.75, head+.75), (m-1.75, head+.75), (m-1.75, head+1.15), (m-1.35, head+1.3), (m-1.25, head+1.85), (m-.85, head+2.1), (m-.45, head+1.95),
         (m, head+2.25), (m+.45, head+1.95), (m+.85, head+2.1), (m+1.25, head+1.85), (m+1.35, head+1.3), (m+1.75, head+1.15)]
    perfil(f, GRIS, r, D, D+.16, back=False)
    for k, (rx, ry, dd, color) in enumerate(((.62, .68, .24, C('64646b')), (.46, .52, .29, GRIS))):
        n = 12
        o = [(m+rx*cos(-2*pi*i/n), head+1.2+ry*sin(-2*pi*i/n)) for i in range(n)]
        perfil(g, color, o, D+.16, D+dd, back=False)
    for k in (-1, 1):
        for cx, cy, rr in ((.95, 1.55, .26), (1.35, 1.0, .2), (.75, .75, .17)):
            o = [(m+k*cx+rr*cos(-2*pi*i/8), head+cy+rr*sin(-2*pi*i/8)) for i in range(8)]
            perfil(g, C('64646b'), o, D+.16, D+.24, back=False)
        g.box(C('64646b'), *sorted((m+k*1.1, m+k*1.6)), head+.2, head+.7, D+.14, D+.2)
    # White recess: broad vertical flutes above (photo 1550967026660566), black doors with grilles below.
    B = D-1.7
    K = B+.75
    Z, y1, y2 = K+.1, y0+3.55, head-.75
    f.quad(W, p0, p1, y1, head, Z)
    f.box(C('8c8a84'), p0, p1, b.base, y0+.08, B, D+.1)
    for side in (-1, 1):
        for i in range(5):
            a, c = sorted((m+side*(.48+.215*i), m+side*(.48+.215*(i+1)-.02)))
            e = (a+c)/2
            # Each flute is a shallow fold, closed at its head.
            for u, v, du, dv, tono in ((a, e, Z+.005, Z+.11, C(shade(W[1], .96 if side > 0 else .84))), (e, c, Z+.11, Z+.005, C(shade(W[1], .84 if side > 0 else .96)))):
                f.near.face(tono, f.at(v, y1, dv), f.at(u, y1, du), f.at(u, y2, du), f.at(v, y2, dv))
            g.quad(C(shade(W[1], .64)), a-.035 if side > 0 else c-.015, a+.015 if side > 0 else c+.035, y1, y2, Z+.03)
            f.near.face(W, f.at(a, y2, Z+.005), f.at(e, y2, Z+.005), f.at(c, y2, Z+.005), f.at(e, y2, Z+.11))
    g.box(W, m-.44, m+.44, y1, y2+.3, Z, Z+.04)
    for u in (-.44, -.15, .11, .4):
        g.quad(C(shade(W[1], .8)), m+u, m+u+.03, y1, y2+.3, Z+.046)
    f.box(W, p0, p1, y0+3.2, y0+3.55, B, K+.12)
    # Pale panel that slopes from the foot of the flutes to the back of the canopy.
    FALDA = C(shade(W[1], .95))
    lomo = ((Z, y1+.5), (Z+.12, y1+.5), (D-.12, y0+3.42), (D-.12, y0+3.3), (K+.12, y0+3.3))
    for (d0, v0), (d1, v1) in zip(lomo, lomo[1:]):
        f.near.face(FALDA, f.at(p1, v1, d1), f.at(p0, v1, d1), f.at(p0, v0, d0), f.at(p1, v0, d0))
    for a, c in ((p0, p0+.28), (p1-.28, p1)):
        f.box(W, a, c, y0, y0+3.2, B, K+.1)
    f.quad(C('17181a'), p0+.28, p1-.28, y0+.05, y0+3.2, K)
    for a, c in ((p0+.32, m-.03), (m+.03, p1-.32)):
        g.box(NEGRO, a, c, y0+.1, y0+.75, K, K+.06)
        g.box(NEGRO, a, c, y0+2.75, y0+2.9, K, K+.06)
        g.quad(G('39454b'), a+.1, c-.1, y0+.8, y0+2.7, K+.02)
        rejas(f, a+.08, c-.08, y0+.78, y0+2.74, K+.06, IRON, .13, (0, .2, .8, 1))
        for v in (a, c-.08):
            g.box(NEGRO, v, v+.08, y0+.1, y0+2.9, K, K+.07)
        g.box(IRON, a, c, y0+2.95, y0+3.15, K, K+.08)
    # Flat slatted canopy: deep open edge beams with slats on top, on brackets and rods.
    y = y0+3.45
    for lo in (0, .2):
        for d in (D+.1, D+1.55):
            g.box(ACERO, p0-.35, p1+.35, y+lo, y+lo+.05, d, d+.06, back=True)
        for u in (p0-.35, p1+.29):
            g.box(ACERO, u, u+.06, y+lo, y+lo+.05, D+.16, D+1.55, back=True)
    for i in range(23):
        u = p0-.35+(p1-p0+.7-.03)*i/22
        g.box(ACERO, u, u+.03, y+.05, y+.2, D+1.56, D+1.6, back=True)
    for i in range(1, 9):
        for u in (p0-.34, p1+.31):
            g.box(ACERO, u, u+.03, y+.05, y+.2, D+.1+.16*i, D+.13+.16*i, back=True)
    for i in range(13):
        u = p0-.33+(p1-p0+.66-.05)*i/12
        g.box(ACERO, u, u+.05, y+.25, y+.39, D+.1, D+1.72, back=True)
    for u in (p0-.35, p1+.35):
        f.near.tube(ACERO, [f.at(u, y+.1, D+1.5), f.at(u, y+1.5, D+.12)], .016, 4)
        mensula(f, ACERO, u-.04, .08, y, .5, .8, d=D)
    for u in (m-2.95, m+2.95):
        farol(f, u, y0+3.3, D)
    # Long bare flagpoles on ribbed rosettes, each with a pair of stays, and two small round spots on an arm.
    for u, k in ((.225*w, -1), (.775*w, 1)):
        o = 7.9
        n = 32
        perfil(g, ACERO, [(u+(.3 if i % 2 else .284)*cos(-2*pi*i/n), o+(.3 if i % 2 else .284)*sin(-2*pi*i/n)) for i in range(n)], 0, .05, back=False)
        for rr, d0, d1, tono in ((.235, .05, .075, C('53565a')), (.18, .075, .1, ACERO), (.12, .1, .135, C('53565a')), (.07, .135, .2, ACERO)):
            perfil(g, tono, [(u+rr*cos(-2*pi*i/14), o+rr*sin(-2*pi*i/14)) for i in range(14)], d0, d1, back=False)
        tip = f.at(u+k*.5, o+3.5, 3.1)
        f.near.tube(M('1e1f21'), [f.at(u, o, .08), tip], [.05, .03], 6)
        f.near.post(M('1e1f21'), tip[:2], tip[:2], tip[2]-.06, tip[2]+.1, .07, .05, 6)
        lazo = f.at(u+k*.125, o+.875, .835)
        for v in (u-.34, u+.34):
            f.near.tube(ACERO, [f.at(v, o+1.22, .03), lazo], .016, 4)
            perfil(g, ACERO, [(v+.055*cos(-2*pi*i/8), o+1.22+.055*sin(-2*pi*i/8)) for i in range(8)], 0, .05, back=False)
        FOCO = C('b9b9b4')
        perfil(g, FOCO, [(u+.07*cos(-2*pi*i/8), 6.85+.07*sin(-2*pi*i/8)) for i in range(8)], 0, .06, back=False)
        f.near.tube(FOCO, [f.at(u, 6.85, .05), f.at(u+.04, 6.83, .15)], .022, 5)
        f.near.tube(FOCO, [f.at(u+.02, 6.89, .11), f.at(u+.06, 6.85, .17), f.at(u+.14, 6.77, .27)], [.045, .07, .08], 10)
        f.near.tube(C('4c4f52'), [f.at(u+.138, 6.772, .268), f.at(u+.142, 6.768, .273)], .066, 10)
    # White pot with a yucca at the corner of the passage.
    x, z, _ = f.at(.25, 0, .75)
    y = b.floor+b.walk(f, .25)
    f.near.post(C('e9e7e0'), (x, z), (x, z), y-.05, y+.85, .3, .42, 10)
    yuca(f.near, (x, z, y+.8), 1.3, b.scene.rng)


def yuca(part, p, h, rng):
    x, z, y = p
    part.post(C('6e5b45'), (x, z), (x, z), y, y+h*.5, .05, .04, 5)
    for i in range(18):
        t, e, r = 2*pi*i/18+rng.uniform(-.1, .1), rng.uniform(.1, .9), h*.6
        c = (x+.02*cos(t), z+.02*sin(t), y+h*.5)
        q = (x+r*cos(t)*cos(e), z+r*sin(t)*cos(e), y+h*.5+r*sin(e))
        n = (-sin(t)*.035, cos(t)*.035)
        part.face(('Ground', rng.choice(HOJA), 'plain'), (c[0]-n[0], c[1]-n[1], c[2]), (c[0]+n[0], c[1]+n[1], c[2]), q)


def sur_hall(b, lim, top, W, GRIS, NEGRO, ACERO, VIDRIO, LISO):
    f = b.edges[2]
    g, w = fino(f), f.width
    m, D = w/2, .32
    p0, p1, head = .405*w, .595*w, 7.75
    bay = [(c*w-.88, c*w+.88, top, 7.4) for c in (.19, .81)]
    alt = [(c*w-.68, c*w+.68, 10.6, 11.9) for c in (.19, .81)]
    a0, a1, t0, t1 = .285*w, .715*w, .325*w, .675*w
    f.wall(W, lim[0], a0+.5, b.base, 12.4, [bay[0], alt[0]], reveal=.3)
    f.wall(W, a1-.5, lim[1], b.base, 12.4, [bay[1], alt[1]], reveal=.3)
    for a, c in ((lim[0], a0), (a1, lim[1])):
        f.box(NEGRO, a, c, b.base, top, 0, .07)
    # Battered central block with rounded shoulders.
    left = [(p0, b.base), (a0, b.base), (a0, top), (t0-.25, 12.2), (t0-.12, 13.0), (t0+.25, 13.55), (t0+.7, 13.65), (p0, 13.65)]
    perfil(f, W, left, -.35, D)
    perfil(f, W, [(w-u, y) for u, y in reversed(left)], -.35, D)
    cw = (m-.95, m+.95, 10.55, 11.75)
    f.wall(W, p0, p1, head, 13.65, [cw], D, reveal=.2)
    f.window(*cw, D, .2, VIDRIO, ACERO, 2, 2, .06)
    g.box(W, cw[0]-.08, cw[1]+.08, cw[2]-.1, cw[2], D, D+.07)
    f.part.face(W, *[f.at(u, 13.65, d) for u, d in ((p0, -.35), (p1, -.35), (p1, D), (p0, D))])
    f.part.face(W, *[f.at(u, y, -.35) for u, y in ((p0, 12.3), (p1, 12.3), (p1, 13.65), (p0, 13.65))])
    for a, c in ((a0-.03, p0), (p1, a1+.03)):
        f.box(NEGRO, a, c, b.base, top, 0, D+.07)
    # Portal: plain grey recess, paned doors, tall transom and upper window.
    y0 = b.walk(f, m)+.06
    f.recess(GRIS, p0+.015, p1-.015, y0, head-.015, -.75, D+.01)
    f.box(C('77756f'), p0, p1, b.base, y0+.03, -.75, D+.35)
    q0, q1, B = m-.92, m+.92, -.75
    f.wall(GRIS, p0, p1, y0, head, [(q0, q1, y0, 7.2)], B, reveal=.25)
    f.window(q0, q1, y0+2.55, y0+4.5, B, .22, VIDRIO, ACERO, 3, 3, .05)
    enjuta(f, q0, q1, y0+4.5, y0+5.1, B-.14, GRIS)
    f.window(q0, q1, y0+5.1, 7.2, B, .22, VIDRIO, ACERO, 2, 3, .05)
    f.quad(C('4a4a50'), q0, q1, y0, y0+2.55, B-.2)
    for a, c in ((q0, m-.02), (m+.02, q1)):
        g.quad(G('35424a'), a+.16, c-.16, y0+.95, y0+2.2, B-.18)
        for i in range(3):
            v = a+.13+(c-a-.3)*i/2
            g.box(C('5d5d63'), v, v+.04, y0+.92, y0+2.23, B-.2, B-.13)
        for i in range(4):
            v = y0+.92+1.28*i/3
            g.box(C('5d5d63'), a+.13, c-.13, v, v+.04, B-.2, B-.13)
        g.box(C('5d5d63'), a+.13, c-.13, y0+.2, y0+.78, B-.2, B-.15)
        g.box(M('b9bcbb'), (c-.1 if a < m-.5 else a+.06), (c-.06 if a < m-.5 else a+.1), y0+1.0, y0+1.3, B-.2, B-.08)
    for u in (.35*w, .65*w):
        farol(f, u, 3.5, D)
    # Tall bays of the wings: windows with a spandrel west, louvres east.
    for i, h in enumerate(bay):
        a, c, lo, hi = h
        # The reveal is as dark as the surround.
        Front.recess(f, GRIS, a+.006, c-.006, lo+.004, hi-.006, -.3, .05, f.near)
        for x, y in ((a-.3, a+.008), (c-.008, c+.3)):
            f.box(GRIS, x, y, lo, 7.7, 0, .09)
        f.box(GRIS, a-.14, c+.14, 7.392, 8.05, 0, .12)
        if i == 0:
            f.window(a, c, lo, 4.1, 0, .28, VIDRIO, ACERO, 4, 4, .045)
            enjuta(f, a, c, 4.1, 5.0, -.2, GRIS)
        else:
            lamas(f, a, c, lo, 5.0, -.22, C('3c3d42'), 16)
        f.window(a, c, 5.0, hi, 0, .28, VIDRIO, ACERO, 4, 4, .045)
        g.box(ACERO, (a+c)/2-.045, (a+c)/2+.045, lo if i == 0 else 5.0, hi, -.28, -.18)
    for h in alt:
        lamas(f, *h, -.2, C('3c3d42'), 9)
        g.box(W, h[0]-.08, h[1]+.08, h[2]-.1, h[2], 0, .08)


def techo_hall(b, rng, W, GRIS, ACERO, VIDRIO):
    """Penthouse seen from south and north. Its plan is an estimate."""
    f = b.edges[2]
    w = f.width
    # Depth runs along the street walls, which are not square to the south front.
    largo = axis(b.edges[3].at(b.edges[3].width, 0)[:2], b.edges[3].at(0, 0)[:2])
    P = lambda u, d: shift(f.at(u, 0)[:2], largo, -d)
    for (u0, u1, d0, d1, y) in ((.31*w, .64*w, -1.9, -11, 16.5), (.24*w, .74*w, -11, -33, 14.9)):
        ring = Polygon([P(u0, d0), P(u1, d0), P(u1, d1), P(u0, d1)]).buffer(-.5).buffer(.5, quad_segs=2)
        b.plate(W, ring, 12.35, y)
        b.plate(W, ring.buffer(.1, quad_segs=2), y-.28, y-.12, b.near)
    S = b.span(P(.31*w+.5, -1.9), P(.64*w-.5, -1.9))
    pegada(S, .5, S.width-.5, 12.5, 14.5, ACERO, VIDRIO, 5, 1, W)
    for i in range(4):
        u = .74*w
        e = b.span(P(u, -13-i*5), P(u, -16.2-i*5))
        pegada(e, .1, 3.0, 12.5, 14.4, ACERO, VIDRIO, 3, 1, W)
        e = b.span(P(.24*w, -16.2-i*5), P(.24*w, -13-i*5))
        pegada(e, .1, 3.0, 12.5, 14.4, ACERO, VIDRIO, 3, 1, W)
    # Glass rail over the south end, 2024.
    for a, c in (((.07*w, -.14), (.3*w, -.14)), ((.7*w, -.14), (.93*w, -.14))):
        e = b.span(P(*a), P(*c))
        e.quad(G('b9d3d2'), 0, e.width, 13.22, 14.0, 0, b.near)
        for i in range(4):
            u = (e.width-.04)*i/3
            e.box(M('b9bcbb'), u, u+.04, 13.2, 14.05, -.03, .01, b.near, True)
    # Hanging roof garden on both long parapets.
    for i in (1, 3):
        e = b.edges[i]
        e.plants(6, e.width-9, 13.15, .1, rng, HOJA, drop=.75, density=9)
        for k in range(11):
            u = 7+k*(e.width-17)/10
            mata(b.near, e.at(u, 12.68, -.75), 1.2, rng, leaves=10, size=.5)
    for u, d in ((.3*w, -36), (.38*w, -36), (.46*w, -36), (.7*w, -36), (.62*w, -38.5)):
        x, z = P(u, d)
        b.near.bar(M('cfd0ca'), (x, z), f.a, 1.0, .9, b.floor+12.5, b.floor+13.6)
        b.near.post(M('4d5355'), (x, z), (x, z), b.floor+13.6, b.floor+13.66, .36, .36, 10)
    # Roof surfaces, inferred: planted beds behind the long parapets, paved terrace at the south, membrane at the back.
    def losa(u0, u1, d0, d1, y, color, thick=.05, part=None):
        b.plate(color, Polygon([P(u0*w, d0), P(u1*w, d0), P(u1*w, d1), P(u0*w, d1)]), y, y+thick, part)
    for u0, u1, m in ((.035, .1, .068), (.9, .965, .932)):
        losa(u0, u1, -7, -43, 12.35, ('Ground', '55703a', 'plain'), .35)
        losa(u0-.006, u1+.006, -6.9, -43.1, 12.35, C('a79f8e'), .3, b.near)
        for k in range(17):
            mata(b.near, (*P(m*w+rng.uniform(-.3, .3), -8-k*2.1), b.floor+12.68), rng.uniform(.5, .95), rng, leaves=7, size=.42)
    for u0, u1 in ((.05, .3), (.65, .95)):
        losa(u0, u1, -1, -6.6, 12.35, C('b8a48a'), .04)
        for k in range(1, 5):
            losa(u0, u1, -1-k*1.12, -1.03-k*1.12, 12.39, C('93826c'), .006, b.near)
    losa(.32, .63, -2.3, -10.6, 16.5, C('c4c1b6'), .012)
    losa(.255, .725, -11.4, -32.6, 14.9, C('c4c1b6'), .012)
    for k in range(1, 9):
        losa(.255, .725, -11.4-k*2.36, -11.46-k*2.36, 14.912, C('a5a298'), .008, b.near)
    for d in (-17, -24):
        losa(.43, .55, d, d-1.6, 14.9, C('e9e7df'), .28, b.near)
        losa(.44, .54, d-.12, d-1.48, 15.18, G('6f8796'), .02, b.near)
    for k in range(8):
        losa(.115, .885, -34-k*1.75, -34.07-k*1.75, 12.35, C('9a988f'), .01, b.near)
    losa(.5, .72, -42.2, -45.4, 12.352, C('a9a69c'), .006, b.near)
    for u, d in ((.15, -45), (.85, -45), (.15, -34), (.85, -34)):
        x, z = P(u*w, d)
        b.near.post(M('4d5355'), (x, z), (x, z), b.floor+12.35, b.floor+12.42, .17, .13, 8)
    for d in (-36, -38.5):
        losa(.3, .7, d-.52, d-.6, 12.4, M('a9abaa'), .08, b.near)
    for u, d, h in ((.14*w, -4, 3.2), (.24*w, -1.6, 1.9), (.6*w, -12, 5.2)):
        b.near.post(M('9b9fa0'), P(u, d), P(u, d), b.floor+12.3, b.floor+13.3+h, .03, .015, 4)


# 3. P.H. Plaza Central ------------------------------------------------------
def plaza(s):
    """Streamline flats on a rounded corner. Observed: both streets, corner, the top of
    the rear, the lift tower on two sides, the cream storey beside it. Inferred: the lower rear and the party wall."""
    OCRE, NARANJA, ROJO, BASE = C('e0a046'), C('c2562a'), C('b8492a'), C('8a3a22')
    REPISA, MARCO, NEGRO, VIDRIO = C('ece8dc'), C('e9e6dc'), M('2b2b2d'), G('2f393c')
    b, rng = Edif(s, 'w301269036', 'P.H. Plaza Central', 15.68, 17.1, OCRE), s.rng
    E, SW = b.edges[3].at(0, 0)[:2], b.edges[0].at(b.edges[0].width, 0)[:2]
    a1, a2 = b.edges[3].a, b.edges[0].a
    # Where both street lines would meet, then a round corner tangent to both.
    det = a1[0]*a2[1]-a1[1]*a2[0]
    t = ((SW[0]-E[0])*a2[1]-(SW[1]-E[1])*a2[0])/det
    X = shift(E, a1, t)
    turn = abs(atan2(a1[0]*a2[1]-a1[1]*a2[0], a1[0]*a2[0]+a1[1]*a2[1]))
    T, far = 3.6, dist(X, SW)
    r = T/tan(turn/2)
    sign = 1 if det > 0 else -1
    O = shift(shift(E, a1, t-T), a1, 0, sign*r)
    n = 8

    def at(v):
        """Point and outward direction at arc parameter v from 0 to 1."""
        g0 = atan2(-sign*a1[0], sign*a1[1])
        g = g0+sign*turn*v
        return (O[0]+r*cos(g), O[1]+r*sin(g)), (cos(g), sin(g))
    L1, L2 = t-T-.8, far-T-.8
    A, B = shift(E, a1, L1), shift(X, a2, T+.8)
    curva = [A]+[at(i/n)[0] for i in range(n+1)]+[B]
    nor = [b.edges[3].n]+[at(i/n)[1] for i in range(n+1)]+[b.edges[0].n]
    rear = s.data[b.ref]['points']
    b.shape = orient(Polygon([E]+curva+[SW]+[tuple(rear[5])]), 1)
    e3, e0 = b.span(E, A), b.span(B, SW)
    cu = [b.span(p, q) for p, q in zip(curva, curva[1:])]

    def visor(pts, ns, deep, y, color=NARANJA, thick=.13, taper=True, part=None):
        out = []
        for i, (p, k) in enumerate(zip(pts, ns)):
            d = deep*(.35 if taper and i in (0, len(pts)-1) else 1)
            out.append((p[0]+k[0]*d, p[1]+k[1]*d))
        inner = [(p[0]-k[0]*.15, p[1]-k[1]*.15) for p, k in zip(pts, ns)]
        # The rear and party walls are not square to the streets: cut the slab flush with them.
        forma = Polygon(inner+out[::-1]).buffer(0)
        for e in (b.edges[4], b.edges[5]):
            forma = forma.difference(Polygon([e.at(u, 0, d)[:2] for u, d in ((-6, -.02), (e.width+6, -.02), (e.width+6, 6), (-6, 6))]))
        b.plate(color, max(polygons(forma), key=lambda v: v.area), y, y+thick, part, C(shade(color[1], .8)))

    # Thin canopy over the ground floor along both streets, and its brackets.
    todo, tn = [E]+curva+[SW], [b.edges[3].n]+nor+[b.edges[0].n]
    visor(todo, tn, 1.2, 3.5, NARANJA, .14, False)
    for h, k in ((e3, 7), (e0, 9)):
        for i in range(k):
            mensula(h, NARANJA, .4+(h.width-1)*i/(k-1), .18, 3.5, .3, .85)
    PISOS = [5.1+3*i for i in range(4)]
    for q in PISOS[1:]+[17.1]:
        visor(curva, nor, 1.35, q-.2)
    visor(curva, nor, .5, 4.95, NARANJA, .1)

    # Curved bay: lattice band, then four floors of ledge and casements.
    kind = {1: 1, 3: 2, 4: 2, 5: 2, 7: 1}
    for i, c in enumerate(cu):
        g, L = fino(c), c.width
        c.quad(OCRE, 0, L, 3.55, 4.15)
        g.box(REPISA, -.02, L+.02, 4.08, 4.17, 0, .1)
        open_ = i in kind
        if open_:
            c.quad(C('3a2c22'), 0, L, 4.17, 4.85, -.14)
            rombos(c, 0, L, 4.17, 4.85, -.05, MARCO, .24)
            c.quad(OCRE, 0, L, 4.85, 5.1)
        else:
            c.quad(OCRE, 0, L, 4.17, 5.1)
        for y in PISOS:
            c.quad(OCRE, 0, L, y, y+1.2)
            g.box(REPISA, -.02, L+.02, y+1.2, y+1.28, 0, .1)
            if open_:
                c.quad(VIDRIO, 0, L, y+1.28, y+2.6, -.14)
                c.quad(OCRE, 0, L, y+2.6, y+3)
                for u in (0, L/2-.025, L-.05):
                    g.box(MARCO, u, u+.05, y+1.28, y+2.6, -.14, -.07)
                for v in (1.28, 1.72, 2.14, 2.55):
                    g.box(MARCO, 0, L, y+v, y+v+.045, -.14, -.08)
            else:
                c.quad(OCRE, 0, L, y+1.28, y+3)
        if open_ != ((i-1) in kind):
            for lo, hi in [(4.17, 4.85)]+[(y+1.28, y+2.6) for y in PISOS]:
                c.near.face(OCRE, c.at(0, lo, 0), c.at(0, hi, 0), c.at(0, hi, -.14), c.at(0, lo, -.14))

    # Straight parts: fins next to the corner, a flat bay at the end.
    for h, flat, mirror in ((e3, L1-6.4, False), (e0, L2-6.4, True)):
        conv = (lambda u0, u1, W=h.width: (W-u1, W-u0)) if mirror else (lambda u0, u1: (u0, u1))
        recta_plaza(b, h, flat, conv, PISOS, OCRE, NARANJA, REPISA, MARCO, VIDRIO, visor, rng)
    bajos_plaza(b, e3, e0, curva, ROJO, BASE, REPISA, NEGRO, rng)

    fondo_plaza(b)
    saltar(rng, 1350)
    b.done |= {0, 1, 2, 3}
    techo_plaza(b, [E]+curva+[SW], OCRE, NARANJA, NEGRO, VIDRIO)


PALIDO = C('dfc1a2')
# South-west end of the rear, in metres from the south end of edge 4 and inwards from it. Triangulated from
# photos 1360563695917168, 1550967026660566 and 3013045955686772: a wing flush with the rear wall, a court
# between it and the lift tower, and a wall set back 3.5 m that closes the court.
ALA, TORRE, FONDO, ATRAS = 6.4, 13.4, -3.5, -8.5
PATIO, ALERO = 14.5, 20.2


def fondo_plaza(b):
    """Rear to the ruin lot and party wall, in faded peach render (2026). The top storey from the
    avenue corner to the lift tower was seen blank. Openings and pipes lower down are inferred."""
    MARCO, VIDRIO, GUARDA, TAPIA, TUBO = C('e9e6dc'), G('2f393c'), C('cdb091'), C('d7b999'), C('cab093')
    PISOS, rng = [5.1+3*i for i in range(4)], Random(1550)
    for i in (4, 5):
        e = b.front(i)
        if i == 4:
            # Lower in front of the court, and up to the cream storey at the south-west end.
            e.quad(PALIDO, 0, TORRE, b.base, PATIO)
            e.quad(PALIDO, TORRE, e.width, b.base, 17.1)
        else:
            e.quad(PALIDO, 0, e.width, b.base, 17.1)
        g = fino(e)
        # Columns differ: bath vents, living rooms, a kitchen with its flue, a blind stretch and the plain east end.
        if i == 4:
            cols = ((.11, .9, .9, 1.45), (.27, 1.9, 1.2, 1.25), (.42, .5, .5, 1.85), (.475, .5, .5, 1.85), (.72, 1.2, 1.1, 1.3))
            lisas = {(.11, 3), (.27, 3), (.42, 3), (.475, 3), (.72, 3)}
            tapiada, cajas, tubos = {(.72, 1), (.11, 2)}, ((.27, 0), (.27, 2)), ((.447, .12, 13.9), (.19, .09, 14.3))
        else:
            cols = ((.3, 1.3, 1.1, 1.3), (.66, .55, .55, 1.8))
            lisas, tapiada, cajas, tubos = set(), {(.3, 2)}, ((.3, 1),), ((.72, .1, 17),)
        libre = []
        for k, y in enumerate(PISOS):
            if i == 5 and not k:
                continue
            for c, wide, high, sill in cols:
                if (c, k) in lisas:
                    continue
                u0, u1, v = c*e.width-wide/2, c*e.width+wide/2, y+sill
                libre.append((u0-.1, u1+.9, v-.1, v+high+.1))
                if (c, k) in tapiada:
                    # Opening closed with block and painted over.
                    g.quad(TAPIA, u0, u1, v, v+high, .01)
                    g.box(GUARDA, u0-.08, u1+.08, v-.1, v, 0, .06)
                    continue
                pegada(e, u0, u1, v, v+high, MARCO, VIDRIO, 4 if wide > 1.5 else 2 if wide > .7 else 1, 2, GUARDA)
                if (c, k) in cajas:
                    g.cooler(u1+.25, v+.1, .02)
                    g.box(TUBO, u1+.5, u1+.53, v-1.4, v+.1, 0, .03)
        for c, ancho, alto in tubos:
            # Down to the ground of the lot, with a shoe over a small concrete pad.
            u = c*e.width
            x, z, _ = e.at(u, 0, .2)
            suelo = b.scene.ground(x, z)-b.floor
            g.box(TUBO, u, u+ancho, suelo-.1 if i == 4 else .2, alto, .02, .02+ancho)
            for y in PISOS:
                if y+.5 < alto:
                    g.box(C('b89f83'), u-.03, u+ancho+.03, y+.4, y+.48, .0, .04+ancho)
            if i == 4:
                g.box(C('b89f83'), u-.03, u+ancho+.03, suelo+.95, suelo+1.03, 0, .04+ancho)
                g.box(C('9d9a92'), u-.22, u+ancho+.22, suelo-.1, suelo+.68, 0, .5)
                g.box(TUBO, u-.01, u+ancho+.01, suelo+.68, suelo+.8, .02, .3)
        if i == 4:
            for y in PISOS[:3]:
                g.box(TUBO, .42*e.width, .475*e.width, y+1.5, y+1.58, .02, .1)
        for c, y, rx, ry in ((.6, 8.2, 1.9, 1.1), (.9, 12.8, 1.2, 1.5), (.2, 3.6, 2.4, .8), (.66, 15.6, 1.6, .7)):
            manchon(e, PALIDO, c*e.width, y, rx, ry, rng, (.1, e.width-.1, .3, 17), tints=(.98, .965))
        if i == 4:
            e.damp(PALIDO, 0, e.width, rng, 1.2, d=.004, foot=lambda u: b.walk(e, u)-.61, tint=.965)
        # Soft grey weathering that hangs from the wall head.
        GRISEO = C('d4bba1')
        # Only under the flat parapet: the cream storey takes the south-west end of both walls.
        desde, hasta = (TORRE, e.width) if i == 4 else (0, e.width+ATRAS)
        tizne(e, PALIDO, desde, hasta, 17.36, rng, .42, d=.013, tint=.94)
        for c in (.08, .31, .57, .84, .93):
            a = c*e.width+rng.uniform(-.4, .4)
            if not desde < a < hasta-1.8:
                continue
            escurrido(e, GRISEO, [(a, min(e.width-.15, a+rng.uniform(.8, 1.7)), 17.2)], rng, n=2, long=(.3, 1.9), wide=(.06, .16), d=.018, tint=.95, clear=libre)
        # Heavier weathering of 2024 and 2026: brown runs from the wall head and darker clouds on the blank strip.
        viejo = Random(2026+i)
        lluvia(e, C(shade(PALIDO[1], .91)), [(desde+.3+k*(min(hasta, e.width)-desde-.6)/4, desde+.3+(k+1)*(min(hasta, e.width)-desde-.6)/4, 17.25) for k in range(4)], viejo, d=.023, long=(.3, 1.3), n=2, wide=(.05, .16))
        for c, y, rx, ry in ((.72, 15.9, 1.7, 1.0), (.9, 15.3, 1.1, 1.3), (.35, 11.3, 1.5, .8)):
            if y < 12 or desde < c*e.width < hasta:
                manchon(e, PALIDO, c*e.width, y, rx, ry, viejo, (max(.1, desde if y > 12 else .1), e.width-.1, .3, 17), d=.011, tints=(.95, .915))


def piso_fondo(b, P):
    """Cream upper storey left of the lift tower, round a small court. Observed from the avenue: the wing, its
    flank with the canopy and tall windows, the wall beside the tower, the dark eave and the green lean-to.
    Inferred: depth, back and party side, roof ridge, the left window of the wing and the court floor."""
    CREMA, LUZ, OCREMA = C('e0d2b8'), C('e6dabd'), C('ecd6b0')
    BLANCO, VIDRIO, SOFITO, ALAR = C('efece3'), G('3d4a50'), C('cfcabd'), C('453b3a')
    VERDE, SUELO = C('2f4a3c'), C('a39a89')
    ala, costado = b.span(P(0, 0), P(ALA, 0)), b.span(P(ALA, 0), P(ALA, FONDO))
    muro = b.span(P(ALA, FONDO), P(TORRE, FONDO))
    ala.quad(OCREMA, 0, ala.width, PATIO, ALERO)
    costado.quad(LUZ, 0, costado.width, PATIO, ALERO)
    muro.quad(CREMA, 0, muro.width, PATIO, ALERO)
    b.span(P(TORRE, FONDO), P(TORRE, ATRAS)).quad(CREMA, 0, FONDO-ATRAS, 17.1, ALERO+.3)
    atras, lado = b.span(P(TORRE, ATRAS), P(0, ATRAS)), b.span(P(0, ATRAS), P(0, 0))
    atras.quad(CREMA, 0, atras.width, 17.1, ALERO)
    lado.quad(OCREMA, 0, lado.width, 17.1, ALERO)
    b.core.face(SUELO, *[(*P(u, d), b.floor+PATIO) for u, d in ((0, 0), (TORRE, 0), (TORRE, FONDO), (0, FONDO))][::-1])

    # Three tall narrow windows with a low glazed light: two in the flank, the third round the corner, all under one canopy.
    for f, u0, u1 in ((costado, .4, 1.0), (costado, 2.1, 2.75), (muro, .25, 1.0)):
        g = fino(f)
        pegada(f, u0, u1, 16.45, 18.75, BLANCO, VIDRIO, 1, 1, f is muro and CREMA or LUZ)
        g.box(BLANCO, u0, u1, 17.1, 17.18, .012, .05)
        g.box(BLANCO, u0-.06, u1+.06, 16.37, 16.45, 0, .1)
        for u in (u0, u1-.035):
            g.quad(BLANCO, u, u+.035, 16.45, 18.75, .03)
    # The canopy is a thin slab with a stained edge. It dies into the set-back wall.
    b.plate(LUZ, Polygon([P(ALA, 0), P(ALA+1.1, 0), P(ALA+1.1, FONDO), P(ALA, FONDO)]), 18.95, 19.07, b.near, C('8f8a80'))
    canto = b.span(P(ALA+1.1, 0), P(ALA+1.1, FONDO))
    tizne(canto, LUZ, 0, canto.width, 19.075, Random(2015), .07, d=.006, tint=.72)
    # Small sliding window beside the tower, and the windows of the wing (the left one is inferred).
    for f, u0, u1, y0, y1 in ((muro, 2.8, 3.9, 17.65, 18.65), (ala, 5.2, 5.85, 18.0, 19.05), (ala, 1.7, 2.7, 18.0, 19.05)):
        pegada(f, u0, u1, y0, y1, BLANCO, VIDRIO, 2 if u1-u0 > .8 else 1, 1, BLANCO if f is muro else OCREMA)
        fino(f).box(BLANCO, u0-.1, u1+.1, y0-.14, y0-.06, 0, .11)
    # Inferred: a door and a window to the terrace at the back.
    g = fino(atras)
    g.quad(C('6f5a45'), 3.0, 3.9, 17.12, 19.2, .02)
    g.casing(BLANCO, 3.0, 3.9, 17.12, 19.2, w=.08, thick=.05, sill=False)
    pegada(atras, 6.2, 7.6, 18.0, 19.2, BLANCO, VIDRIO, 2, 1, CREMA)
    # Dark green lean-to beside the tower, about 2 m below the terrace.
    a, c = 9.5, TORRE
    pie = [(a, FONDO, 15.45), (c, FONDO, 15.45), (c, .1, 14.85), (a, .1, 14.85)]
    b.near.solid(VERDE, [(*P(u, d), b.floor+y) for u, d, y in pie], [(*P(u, d), b.floor+y+.17) for u, d, y in pie])
    b.span(P(a, 0), P(c, 0)).quad(CREMA, 0, c-a, PATIO, 14.9)
    b.span(P(a, FONDO), P(a, 0)).shape(CREMA, [(-FONDO, PATIO), (0, PATIO), (0, 15.5), (-FONDO, 14.9)], 0, b.near)

    # Dark eave with a pale soffit, and a roof too low to see from the street.
    v, y0, y1, yr = .6, ALERO, ALERO+.3, ALERO+.68
    L = [(-.02, v), (ALA+v, v), (ALA+v, FONDO+v), (TORRE, FONDO+v), (TORRE, ATRAS-v), (-.02, ATRAS-v)]
    at = lambda q, y: (*P(*q), b.floor+y)
    for p, q in zip(L, L[1:]+L[:1]):
        b.core.face(ALAR, at(q, y0), at(p, y0), at(p, y1), at(q, y1))
    for q in (L[:3]+[(-.02, FONDO+v)], [(-.02, FONDO+v)]+L[3:]):
        b.core.face(SOFITO, *[at(p, y0) for p in q])
    m, h = (ATRAS+FONDO)/2, (ALA+v)/2
    r1, r2, r3 = (h, v-h), (h, m), (TORRE, m)
    for cara, tops in (((L[0], L[1]), (r1,)), ((L[1], L[2]), (r2, r1)), ((L[2], L[3]), (r3, r2)), ((L[4], L[5]), (r2, r3)), ((L[5], L[0]), (r1, r2))):
        b.core.face(C('5a5250'), *([at(q, y1) for q in cara]+[at(q, yr) for q in tops])[::-1])
    b.core.face(CREMA, at(L[4], y1), at(L[3], y1), at(r3, yr))
    sombra = Random(9)
    for f in (ala, costado, muro):
        tizne(f, CREMA, 0, f.width, ALERO, sombra, .22, tint=.95)


def techo_plaza(b, line, OCRE, NARANJA, NEGRO, VIDRIO):
    """Terrace with its railing, and the lift tower that rises flush from the rear wall.
    Place and size of the tower are measured from photos 1550967026660566, 1360563695917168
    and 3013045955686772, which agree within half a metre."""
    R = b.edges[4]
    P = lambda u, d: R.at(u, 0, d)[:2]
    # The terrace stops against the cream storey at the south-west end.
    corte = Polygon([P(u, d) for u, d in ((-2, 2), (TORRE, 2), (TORRE, ATRAS+.05), (-2, ATRAS+.05))])
    b.crown(orient(max(polygons(b.shape.difference(corte)), key=lambda v: v.area), 1), 17.1, .28, NARANJA, NARANJA, C('b3a793'), .25,
            ((4, 5), PALIDO), (b.span(P(0, ATRAS+.05), P(TORRE, ATRAS+.05)), b.span(P(TORRE, 0), P(TORRE, ATRAS-.3))))
    piso_fondo(b, P)
    TUBO = M('b7babb')
    for p, q in zip(line, line[1:]):
        e = b.span(p, q)
        if e.width < .3:
            continue
        e.box(TUBO, 0, e.width, 18.25, 18.3, -.5, -.45, b.near, True)
        e.quad(G('a9c0c0'), .03, e.width-.03, 17.5, 18.15, -.47, b.near)
        m = max(1, round(e.width/1.6))
        for i in range(m):
            e.box(TUBO, e.width*i/m, e.width*i/m+.05, 17.35, 18.3, -.5, -.45, b.near, True)
    # u runs from the south end. The red band stands out 1.2 m over the terrace.
    U0, U1, U2, D = TORRE, 19.4, 20.6, -4.1
    Y1, Y2 = 20.25, 22.65
    CHAPA, BANDA = C('d3d6d4'), C('b25f3e')
    OSCURO = C('7c3a24')
    b.core.solid(PALIDO, [(*p, b.floor+17.1) for p in orient(Polygon([P(U0, -.25), P(U1, -.25), P(U1, D), P(U0, D)]), 1).exterior.coords[:-1]],
                 [(*p, b.floor+17.38) for p in orient(Polygon([P(U0, -.25), P(U1, -.25), P(U1, D), P(U0, D)]), 1).exterior.coords[:-1]])
    sur, oeste, norte = b.span(P(U0, 0), P(U1, 0)), b.span(P(U0, D), P(U0, 0)), b.span(P(U1, D), P(U0, D))
    for f in (sur, oeste, norte):
        f.quad(PALIDO, 0, f.width, PATIO if f is oeste else 17.38, Y1)
    este = b.span(P(U1, 0), P(U1, D))
    lado = -D
    # Avenue side below the band: pale sheeting, an open doorway, and the red boarding of the stair.
    a, c = .47*lado, .74*lado
    este.wall(CHAPA, 0, c+.12, 17.38, Y1, [(a, c, 17.4, 19.75)], reveal=.5, jamb=C('8d8a84'))
    este.quad(C('201f20'), a, c, 17.4, 19.75, -.5)
    este.quad(OSCURO, c+.12, lado, 17.38, Y1)
    g = fino(este)
    for k in range(7):
        u = .1+k*(a-.16)/6.4
        g.box(C('c3c7c6'), u, u+.05, 17.4, Y1, 0, .03)
    g.quad(C('b3b4b0'), .28, .6, 17.5, 18.5, .034)
    g.box(C('c9ccca'), a-.07, a, 17.4, 19.82, 0, .06)
    g.box(C('c9ccca'), a, c, 19.75, 19.82, 0, .06)
    g.box(C('93482f'), c, c+.12, 17.4, 19.82, 0, .08)
    for k in range(4):
        g.box(C('93482f'), c+.2, lado+.05, 18.5+.42*k, 18.56+.42*k, .02, .5)
    # Upper band: brick red and blank to the rear, grey-white panel to the avenue.
    banda = b.span(P(U0, 0), P(U2, 0))
    panel = b.span(P(U2, 0), P(U2, D))
    banda.quad(BANDA, 0, banda.width, Y1, Y2)
    panel.quad(C('d6dad9'), 0, panel.width, Y1, Y2)
    for p, q in ((P(U2, D), P(U0, D)), (P(U0, D), P(U0, 0))):
        f = b.span(p, q)
        f.quad(BANDA, 0, f.width, Y1, Y2)
    b.core.face(OSCURO, *[(*p, b.floor+Y1) for p in reversed(orient(Polygon([P(U1, 0), P(U2, 0), P(U2, D), P(U1, D)]), 1).exterior.coords[:-1])])
    k = fino(banda)
    k.box(OSCURO, 0, banda.width, Y1-.09, Y1+.02, 0, .03)
    k = fino(panel)
    for u in (0, panel.width/3, 2*panel.width/3, panel.width-.05):
        k.box(C('bfc4c3'), u, u+.05, Y1, Y2, 0, .025)
    k.box(OSCURO, 0, panel.width, Y1-.09, Y1+.03, 0, .035)
    tizne(banda, BANDA, 0, banda.width, Y2, Random(7), .35, tint=.93)
    tizne(panel, C('d6dad9'), 0, panel.width, Y2, Random(8), .3, d=.03, tint=.96)
    sombra = Random(1360)
    for u in (.9, 2.6, 4.4):
        manchon(sur, PALIDO, u, 19.3, .55, .5, sombra, (.05, sur.width-.05, 17.5, Y1-.12), tints=(.975, .955))
    escurrido(sur, C('d4bba1'), [(.3, 2.2, Y1-.1), (3.4, 5.6, Y1-.1)], sombra, n=2, long=(.3, 1.5), wide=(.05, .12), d=.014, tint=.95)
    p = P(U2-.1, D+.12)
    b.near.post(C('93482f'), p, p, b.floor+17.1, b.floor+Y1, .05, .05, 6)
    # Dark corrugated sheet roof with a slight fall to the back. The far side is inferred.
    alero = [P(U0-.6, .45), P(U2+.45, .45), P(U2+.45, D-.5), P(U0-.6, D-.5)]
    alto = (23.0, 23.0, 22.68, 22.68)
    b.near.solid(('Ground', '5b5c5c', 'zinc'), [(*p, b.floor+y) for p, y in zip(alero[::-1], alto[::-1])], [(*p, b.floor+y+.09) for p, y in zip(alero[::-1], alto[::-1])])
    b.core.solid(C('4a4a49'), [(*p, b.floor+y-.04) for p, y in zip(alero[::-1], alto[::-1])], [(*p, b.floor+y-.005) for p, y in zip(alero[::-1], alto[::-1])])
    # Close the head of the tower up to the sloping sheet.
    cab = [P(U0, 0), P(U2, 0), P(U2, D), P(U0, D)]
    b.core.solid(OSCURO, [(*p, b.floor+Y2) for p in cab[::-1]], [(*p, b.floor+y) for p, y in zip(cab[::-1], (22.66, 22.66, 22.94, 22.94))], False)
    p = P(U0+2.2, -2)
    b.near.post(M('9b9fa0'), p, p, b.floor+22.9, b.floor+23.6, .03, .02, 4)
    b.near.post(M('c9c4bd'), P(U0+2.2, -1.85), P(U0+2.2, -1.6), b.floor+23.4, b.floor+23.62, .1, .3, 9)
    # Open tube railing on the rear edge, from the tower to the avenue corner, with two small pots behind it.
    for y in (17.78, 18.12, 18.48):
        R.box(TUBO, U1+.03, R.width-.3, y, y+.04, -.17, -.13, b.near, True)
    n = 6
    for i in range(n+1):
        u = U1+.05+(R.width-.35-U1-.05)*i/n
        R.box(TUBO, u, u+.045, 17.36, 18.5, -.175, -.125, b.near, True)
    for u in (22.6, 25.4):
        mata(b.near, R.at(u, 17.1, -.75), .75, Random(int(u*10)), leaves=8, size=.24, pot=C('8d5a42'))
    # Inferred: condenser and water tank behind the tower, out of sight from the avenue.
    b.near.bar(M('cfd0ca'), P(15.0, -7.7), R.a, 1.1, .9, b.floor+17.1, b.floor+18.2)
    b.near.post(C('2f4f78'), P(14.7, -5.6), P(14.7, -5.6), b.floor+17.1, b.floor+18.7, .75, .7, 12)


def recta_plaza(b, h, flat, conv, PISOS, OCRE, NARANJA, REPISA, MARCO, VIDRIO, visor, rng):
    """One street: flat bay with two window units a floor, then four narrow lights between five fins."""
    g, W = fino(h), h.width
    unit = [conv(flat*a, flat*c) for a, c in ((.09, .46), (.55, .92))]
    step = (W-flat)/4
    thin = [conv(flat+step*i+.26, flat+step*(i+1)-.06) for i in range(4)]
    holes = [(*u, 4.2, 4.85) for u in unit+thin]
    for y in PISOS:
        holes += [(*u, y+1.28, y+2.6) for u in unit+thin]
    ligero(h).wall(OCRE, 0, W, 3.55, 17.1, holes, reveal=.16)
    for a, c, lo, hi in holes:
        if lo < 5:
            h.quad(C('3a2c22'), a, c, lo, hi, -.15)
            rombos(h, a, c, lo, hi, -.05, MARCO, .26)
            continue
        wide = c-a > 2
        h.quad(VIDRIO, a, c, lo, hi, -.15)
        n = round((c-a)/.72) if wide else 2
        for i in range(n+1):
            u = a+(c-a-.05)*i/n
            g.box(MARCO, u, u+.05, lo, hi, -.15, -.08)
        for v in ((0, .47, .96) if (round(lo) % 2 or wide) else (0, .96)):
            g.box(MARCO, a, c, lo+(hi-lo)*v, lo+(hi-lo)*v+.05, -.15, -.09)
    u0, u1 = conv(0, flat-.05)
    for y in [3.0]+PISOS:
        g.box(REPISA, u0+.3, u1-.1, y+1.12 if y < 5 else y+1.2, y+1.2 if y < 5 else y+1.28, 0, .1)
    for a, c in thin:
        for y in PISOS:
            g.box(REPISA, a-.02, c+.02, y+1.2, y+1.28, 0, .1)
            for i in range(5):
                u = a+(c-a)*(i+.3)/5
                g.box(C('d2933c'), u, u+.07, y-.1 if y > 5.2 else y-.2, y+1.16, 0, .035)
        g.box(REPISA, a-.02, c+.02, 4.1, 4.2, 0, .1)
    for i in range(5):
        u = flat+step*i
        a, c = conv(u-.05, u+.25) if i < 4 else conv(W-.3, W)
        h.box(NARANJA, a, c, 3.6, 17.38, 0, .55)
    # Angular visors: deep plates with slanted ends and a raised lip.
    for q in PISOS[1:]+[17.1]:
        pts = [h.at(u, 0)[:2] for u in (u0+.02, u0+.8, u1-.8, u1-.02)]
        visor(pts, [h.n]*4, 1.05, q-.22, NARANJA, .15, True)
        for a, c in unit:
            g.box(C('a84a24'), a-.1, c+.1, q-.42, q-.22, 0, .25)
    a, c = unit[1]
    g.cooler(a-.1, PISOS[0]+.55, .02)
    g.cooler(a+.85, PISOS[0]+.55, .02)
    g.cooler(thin[1][0]-.05, PISOS[1]+1.3, .02)
    g.cooler(thin[3][0]-.05, PISOS[0]+1.3, .02)
    lluvia(h, C('cb9040'), [(a, c, y+1.2) for y in PISOS for a, c in unit]+[(a, c, y+1.15) for y in PISOS[::2] for a, c in thin], rng, n=3, long=(.4, 1.0))


def bajos_plaza(b, e3, e0, curva, ROJO, BASE, REPISA, NEGRO, rng):
    """Ground floor: 2024 glass shopfronts, gate at the east end, door on the corner."""
    V = G('27333a')
    gris = C('8f9596')

    def vitrina(f, a, c, lo=.35, hi=3.0, n=2, D=.22, low=True):
        g = fino(f)
        f.quad(V, a, c, lo, hi, -D)
        for i in range(n+1):
            u = a+(c-a-.06)*i/n
            g.box(NEGRO, u, u+.06, lo, hi, -D, -D+.08)
        for y in (lo, lo+.72, hi-.55, hi-.06):
            g.box(NEGRO, a, c, y, y+.06, -D, -D+.08)
        if low:
            g.quad(gris, a+.06, c-.06, lo+.06, lo+.72, -D+.02)

    def muro(f, holes):
        y = max(.3, 0)
        f.wall(ROJO, 0, f.width, b.base, 3.6, holes, reveal=.24)
        k = [0]+[v for h in sorted(holes) if h[2] < .3 for v in h[:2]]+[f.width]
        for a, c in zip(k[::2], k[1::2]):
            if c-a > .05:
                fino(f).box(BASE, a, c, b.base, .32, 0, .03)

    w = e3.width
    lo3 = max(b.walk(e3, .8), b.walk(e3, 2))+.06
    shops = [(2.9, 4.6), (5.3, 8.3), (9.0, 11.9), (12.6, w-.6)]
    muro(e3, [(.5, 2.2, lo3, 3.05)]+[(a, c, .35, 3.0) for a, c in shops])
    for (a, c), n in zip(shops, (1, 3, 3, 2)):
        vitrina(e3, a, c, n=n)
    # Tall black ornamental gate under a blank sign.
    e3.quad(C('1d1c1c'), .5, 2.2, lo3, 3.05, -.24)
    rejas(e3, .5, 2.2, lo3, 3.05, -.02, IRON, .13, (0, .3, .62, 1))
    for k in range(4):
        cx, cy = .77+.39*k, lo3+1.35
        o = [(cx+.15*cos(pi*i/4), cy+.2*sin(pi*i/4)) for i in range(8)]
        for p, q in zip(o, o[1:]+o[:1]):
            i = [(cx+(v[0]-cx)*.78, cy+(v[1]-cy)*.78) for v in (p, q)]
            e3.near.face(IRON, *[e3.at(*v, -.008) for v in (q, p, i[0], i[1])])
    fino(e3).box(C('d8cdb4'), .55, 2.15, 3.1, 3.42, 0, .07)

    w = e0.width
    d1 = b.walk(e0, w-1.5)+.06
    shops = [(.7, 3.4), (4.1, 8.0), (8.7, 11.8), (12.5, 15.6)]
    muro(e0, [(a, c, .35, 3.0) for a, c in shops]+[(w-2.6, w-1.0, d1, 2.9)])
    for (a, c), n in zip(shops, (2, 4, 3, 3)):
        vitrina(e0, a, c, n=n)
    e0.quad(C('1b1b1c'), w-2.6, w-1.0, d1, 2.9, -.24)
    fino(e0).door(w-2.6, w-1.0, d1, 2.9, reveal=.23, color=C('2a221d'), leaves=2, style='panel', transom=.5)
    # Corner in three straight faces under the curved floors: window, door, window.
    m = len(curva)//2
    p = [curva[0], curva[m-2], curva[m+1], curva[-1]]
    faces = [b.span(a, c) for a, c in zip(p, p[1:])]
    for i, f in enumerate(faces):
        L = f.width
        g = fino(f)
        if i != 1:
            a, c = L/2-.75, L/2+.75
            muro(f, [(a, c, .35, 3.0)])
            vitrina(f, a, c, n=1)
            continue
        lo = b.walk(f, L/2)+.12
        muro(f, [(.2, L-.2, lo, 3.05)])
        f.quad(V, .2, L-.2, lo, 3.05, -.24)
        for u in (.2, .2+(L-.4)*.22, L/2-.03, L-.2-(L-.4)*.22-.06, L-.26):
            g.box(NEGRO, u, u+.06, lo, 3.05, -.24, -.14)
        for y in (lo, lo+.2, 2.45, 2.99):
            g.box(NEGRO, .2, L-.2, y, y+.07, -.24, -.15)
        for u in (L/2-.16, L/2+.13):
            g.box(M('c5c8c7'), u, u+.03, lo+.85, lo+1.35, -.14, -.09)
        f.box(C('a09a8e'), -.1, L+.1, b.base, lo+.02, -.24, .38)
        x, z, y = f.at(L/2, 3.2, .45)
        g.near.post(M('3a3a3c'), (x, z), (x, z), y, y+.3, .012, .012, 4)
        g.near.post(G('efe6c6'), (x, z), (x, z), y-.16, y, .1, .05, 7)
    # Close the gap between the straight ground faces and the curved floors.
    b.plate(ROJO, Polygon(curva).buffer(0), 3.5, 3.6)


# 4. Loteria Nacional ---------------------------------------------------------
def loteria(s):
    """Observed: avenue front and the rear bays on the parking. Inferred: party
    walls, patio, roof and the line where the tall front block ends."""
    AZUL, PIE, W, CREMA = C('6b93b8'), C('4f7fb0'), C('e8ebe8'), C('d8ceb2')
    MANCHA, DADO, PIEDRA, NAVY = C('ccd0ca'), C('1f1f20'), C('2a2320'), C('2c4a66')
    VB, JUNTA, ACERO, VIDRIO = G('93a09a'), C('dfe3dd'), M('33383a'), G('2a3438')
    b, rng = Edif(s, 'w301268947', 'Lotería Nacional', 15.62, 15.7, W), s.rng
    f = b.front(5)
    g, w = fino(f), f.width
    for i in range(12):
        b.done.add(i)
    # Front block 16 m deep, a low rear wing and a stair tower.
    P = lambda u, d: f.at(u, 0, d)[:2]
    half = Polygon([P(-3, 3), P(w+30, 3), P(w+30, -15.6), P(-3, -15.6)])
    frente = b.shape.intersection(half).buffer(0)
    frente = orient(max(polygons(frente), key=lambda q: q.area).simplify(.02), 1)
    resto = orient(max(polygons(b.shape.difference(frente)), key=lambda q: q.area).simplify(.02), 1)
    t9 = b.edges[9]
    Q = lambda u, d: t9.at(u, 0, d)[:2]
    torre = orient(Polygon([Q(-.02, 0), Q(t9.width, 0), Q(t9.width, -4.6), Q(-.02, -4.6)]).buffer(0), 1)
    # Front block: other walls. Patio and party walls are inferred.
    ring = list(frente.exterior.coords)
    for p, q in zip(ring, ring[1:]):
        e = Front(b.core, b.near, p, q, b.floor)
        if e.width < .1 or (e.n[0]*f.n[0]+e.n[1]*f.n[1]) > .98:
            continue
        e.quad(W, 0, e.width, b.base, 15.7)
        lluvia(e, MANCHA, [(.5, e.width-.5, 15.6)], rng, n=6, long=(1.5, 4), wide=(.08, .25))
        if e.n[0]*f.n[0]+e.n[1]*f.n[1] < -.9:
            for u in (3, 8, 13, 18):
                if u < e.width-1:
                    pegada(e, u-.8, u+.8, 12.0, 13.5, ACERO, VIDRIO, 3, 2, W)
    b.crown(frente, 15.1, .6, W, MANCHA, C('9b9a92'), .22)
    ring = list(resto.exterior.coords)
    for p, q in zip(ring, ring[1:]):
        e = Front(b.core, b.near, p, q, b.floor)
        m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
        if e.width < .1 or any(b.edges[i].n == e.n or hypot(b.edges[i].n[0]-e.n[0], b.edges[i].n[1]-e.n[1]) < .01 for i in (9, 10)) and min(
                LineString([b.edges[i].at(0, 0)[:2], b.edges[i].at(b.edges[i].width, 0)[:2]]).distance(Point(m)) for i in (9, 10)) < .05:
            continue
        e.quad(W, 0, e.width, b.base, 10.9)
        lluvia(e, MANCHA, [(.3, e.width-.3, 10.8)], rng, n=5, long=(1, 3), wide=(.08, .22))
    b.crown(resto, 10.4, .55, W, MANCHA, C('9b9a92'), .2)
    for i, (u, d) in enumerate(((3, -4), (5.5, -7), (3, -10))):
        x, z = b.edges[10].at(u, 0, d)[:2]
        b.near.bar(M('c9cac4'), (x, z), b.edges[10].a, 1.2, .9, b.floor+10.45, b.floor+11.5)

    # Avenue front: eight blue pilasters, six strips of windows and a centre panel.
    edge = [0, .06, .12, .17, .227, .274, .328, .40, .60, .672, .726, .773, .831, .881, .94, 1]
    azul = [(edge[i]*w, edge[i+1]*w) for i in range(0, 7, 2)]+[(edge[i]*w, edge[i+1]*w) for i in range(8, 15, 2)]
    blanco = [(edge[i]*w, edge[i+1]*w) for i in (1, 3, 5, 9, 11, 13)]
    c0, c1 = .40*w, .60*w
    TOP, rows = 15.7, ((3.7, 6.35), (8.6, 10.5), (12.15, 14.2))
    holes = [(a+.13, c-.13, y0, y1) for a, c in blanco for y0, y1 in rows]
    f.wall(W, 0, w, 3.3, TOP, holes, reveal=.2)
    for a, c, y0, y1 in holes:
        tall = y1-y0 > 2.5
        f.window(a, c, y0, y1, 0, .18, VIDRIO, ACERO, 3, 6 if tall else 4, .035)
        if tall:
            # Some panes are painted blue.
            n = 6
            for i in range(3):
                for j in range(n):
                    if rng.random() < .45:
                        u = a+(c-a)*i/3
                        g.quad(G(rng.choice(('2f6aa0', '3b7cb4', '27598a'))), u+.02, u+(c-a)/3-.02, y0+(y1-y0)*j/n+.02, y0+(y1-y0)*(j+1)/n-.02, -.16)
        elif rng.random() < .5:
            # Awning sash standing open.
            y = (y0+y1)/2
            f.near.face(G('56666b'), f.at(c, y0+.05, .22), f.at(a, y0+.05, .22), f.at(a, y, -.1), f.at(c, y, -.1))
            f.near.face(ACERO, f.at(c, y0+.02, .225), f.at(a, y0+.02, .225), f.at(a, y0+.07, .22), f.at(c, y0+.07, .22))
        g.box(W, a-.05, c+.05, y0-.1, y0, 0, .08)
    for a, c in azul:
        # Rounded tops stand over the white parapet.
        r = .22
        pts = [(c, 3.3), (a, 3.3), (a, 16.0), (a+r*.3, 16.0+r*.75), (a+r, 16.0+r), (c-r, 16.0+r), (c-r*.3, 16.0+r*.75), (c, 16.0)]
        perfil(f, AZUL, pts, -.35, .3)
        g.quad(PIE, a, c, 3.3, 4.5, .306)
        lluvia(f, C('7da0c0'), [(a+.1, c-.2, 16)], rng, d=.308, n=2, long=(1, 4), wide=(.04, .14))
        lluvia(f, C('5f88ae'), [(a+.1, c-.2, 9)], rng, d=.309, n=2, long=(1, 3), wide=(.04, .1))
    for y in (14.85, 15.15):
        g.quad(MANCHA, 0, w, y, y+.05, .004)
    m = w/2
    perfil(f, W, [(c1, TOP), (c0, TOP), (c0, 16.1), (m-1.2, 16.9), (m+1.2, 16.9), (c1, 16.1)], -.3, .0)
    for a, c in ((c0+.1, .42*w-.1), (.58*w+.1, c1-.1)):
        lluvia(f, MANCHA, [(a, c-.1, 15.9), (a, c-.1, 9)], rng, n=3, long=(1, 4), wide=(.05, .2))
    # Half-cylinder bow: three tiers of glass block with a steel window up the middle.
    b0, b1, deep, k = .42*w, .58*w, 1.15, 8
    pts = [f.at(m-(b1-b0)/2*cos(pi*i/k), 0, deep*sin(pi*i/k)) for i in range(k+1)]
    tiers = ((3.75, 7.3), (7.6, 11.3), (11.6, 15.3))
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        e = b.span(p, q)
        L = e.width
        for y0, y1 in tiers:
            if i in (3, 4):
                e.window(0, L, y0, y1, 0, .0, VIDRIO, ACERO, 2 if y0 > 4 else 2, 6, .045)
            else:
                bloques(e, .0, L, y0, y1, 0, VB, JUNTA, .3)
                if i % 2:
                    lluvia(e, C('7f8b85'), [(.1, L-.2, y1)], rng, d=.02, n=1, long=(.6, 2), wide=(.05, .14))
        for y0, y1 in ((3.3, 3.75), (7.3, 7.6), (11.3, 11.6), (15.3, 15.75)):
            e.quad(W, 0, L, y0, y1, .03 if y0 > 3.5 else 0)
    b.plate(W, Polygon([p[:2] for p in pts]), 15.7, 15.8)
    b.plate(W, Polygon([p[:2] for p in pts]), 3.25, 3.35)
    o = [(m+.38*cos(-2*pi*i/12), 4.25+.38*sin(-2*pi*i/12)) for i in range(12)]
    perfil(g, C('d5d6cf'), o, deep, deep+.07, back=False)
    g.cooler(c0+.05, 4.3, .05)
    g.cooler(c0+.05, 5.0, .05)
    bajos_loteria(b, f, w, AZUL, CREMA, DADO, PIEDRA, NAVY, ACERO, VIDRIO, rng)
    fondo_loteria(b, resto, torre, W, MANCHA, VB, JUNTA, ACERO, VIDRIO, rng)


def bajos_loteria(b, f, w, AZUL, CREMA, DADO, PIEDRA, NAVY, ACERO, VIDRIO, rng):
    g, m = fino(f), w/2
    lo = b.walk(f, m)+.04
    en = (m-3.0, m+3.0)
    wins = [(u-.55, u+.55, 1.95, 2.75) for u in (1.9, 4.2, 6.6, w-6.6, w-4.2, w-1.9)]
    f.wall(CREMA, 0, w, b.base, 3.3, wins+[(*en, lo, 3.05)], reveal=.3, jamb=CREMA)
    for h in wins:
        f.window(*h, 0, .28, VIDRIO, C('2c5f93'), 2, 1, .06)
    for a, c in ((0, en[0]), (en[1], w)):
        f.quad(DADO, a, c, b.base, 1.2, .025)
        g.box(DADO, a, c, 1.14, 1.22, 0, .05)
        for _ in range(6):
            # Peeling patches on the black dado.
            u, y, r = rng.uniform(a+.4, c-.5), rng.uniform(.25, .95), rng.uniform(.06, .2)
            g.shape(C('37342f'), [(u+r, y-r*.3), (u-r*.2, y-r*.5), (u-r, y), (u-r*.4, y+r*.5), (u+r*.7, y+r*.35)], .03)
        for u in (3.05, 5.4):
            v = u if a == 0 else w-u
            g.box(CREMA, v-.16, v+.16, 1.22, 3.1, 0, .07)
        lluvia(f, C('bcb297'), [(u, u+.9, 3.2) for u in ((2.6, 4.9) if a == 0 else (w-5.8, w-3.5))], rng, n=3, long=(.5, 1.5), wide=(.05, .2))
    for u in (7.9, w-7.9):
        g.box(C('3f66a8'), u-.65, u+.65, 1.5, 2.85, 0, .05)
        g.box(C('d9d4c4'), u-.48, u+.48, 1.65, 2.7, .05, .08)
    # Black stone entrance with a wide iron gate. The emblem is a blank ring.
    f.recess(PIEDRA, *en, lo, 3.05, -1.0, -.29)
    f.quad(C('15110f'), *en, lo, 3.05, -1.0)
    f.box(C('6f5f55'), en[0], en[1], b.base, lo+.02, -1.0, .2)
    for a, c in ((en[0], m-1.75), (m+1.75, en[1])):
        f.box(PIEDRA, a, c, lo, 3.05, -1.0, .06)
        for y in (.9, 1.75, 2.6):
            g.box(C('3a302b'), a, c, y, y+.02, .06, .07)
    rejas(f, m-1.75, m+1.75, lo+.05, 2.95, -.35, IRON, .16, (0, .25, .75, 1), .035)
    g.box(IRON, m-.05, m+.05, lo, 2.95, -.4, -.33)
    for k0, k1 in ((.62, .54), (.36, .3)):
        for i in range(16):
            t, v = 2*pi*i/16, 2*pi*(i+1)/16
            q = [(m+r*cos(x), 1.55+r*sin(x)) for r, x in ((k0, v), (k0, t), (k1, t), (k1, v))]
            f.near.face(IRON, *[f.at(*p, -.33) for p in q])
    # Navy awning with a scalloped valance, bowed out over the entrance.
    path = [(.9, 1.3, 3.55), (m-4.4, 1.3, 3.55), (m-4.1, 1.45, 3.75), (m-2, 2.1, 3.95), (m, 2.35, 4.1), (m+2, 2.1, 3.95), (m+4.1, 1.45, 3.75), (m+4.4, 1.3, 3.55), (w-.35, 1.3, 3.55)]
    ye = 2.95
    for (u0, d0, y0), (u1, d1, y1) in zip(path, path[1:]):
        f.part.face(NAVY, f.at(u1, ye, d1), f.at(u0, ye, d0), f.at(u0, y0, .31), f.at(u1, y1, .31))
        # Flat dark lining, so that the foot of the bow stays hidden above it.
        f.near.face(C('1c3044'), f.at(u0, ye-.02, d0), f.at(u1, ye-.02, d1), f.at(u1, 3.12, .31), f.at(u0, 3.12, .31))
        f.near.face(C('1c3044'), f.at(u0, 3.12, .31), f.at(u1, 3.12, .31), f.at(u1, 3.16, 0), f.at(u0, 3.16, 0))
        n = max(1, round(hypot(u1-u0, d1-d0)/.34))
        for i in range(n):
            a, c = [(u0+(u1-u0)*t, d0+(d1-d0)*t) for t in (i/n, (i+1)/n)]
            e = ((a[0]+c[0])/2, (a[1]+c[1])/2)
            q = lambda p, z, r: (p[0]+(r[0]-p[0])*z, p[1]+(r[1]-p[1])*z)
            a2, c2 = q(a, .14, c), q(a, .86, c)
            f.near.face(NAVY, *[f.at(p[0], y, p[1]) for p, y in ((c, ye-.19), (c2, ye-.25), (e, ye-.29), (a2, ye-.25), (a, ye-.19), (a, ye), (c, ye))])
    for u, d, yw in (path[0], path[-1]):
        pts = [f.at(u, ye-.2, d), f.at(u, 3.0, .05), f.at(u, yw, .3), f.at(u, ye, d)]
        f.near.face(NAVY, *(pts if u < m else pts[::-1]))
    # 2026: protective fan of corrugated sheet on dark steel props, over the awning.
    ZINC, PROP = ('Ground', '7f897f', 'zinc'), M('2d3234')
    u0, u1 = .385*w, .625*w
    low, high = 6.0, 8.3
    for u in (u0, u1-.12):
        for d in (.35, 1.55):
            g.box(PROP, u, u+.12, 3.5, low, d, d+.12, back=True)
        g.box(PROP, u, u+.12, low-.12, low, .3, 1.7, back=True)
    mid = [u0+(u1-u0)*i/2 for i in range(3)]
    for a, c in zip(mid, mid[1:]):
        for p, q in (((a, 3.5), (c, low)), ((a, low), (c, 3.5))):
            f.near.tube(PROP, [f.at(*p, 1.6), f.at(*q, 1.6)], .04, 4)
    f.quad(C('22272a'), u0, u1, 3.7, low, 1.5, b.near)
    for y in (3.45, low-.06):
        g.box(PROP, u0, u1, y-.05, y+.07, 1.55, 1.68, back=True)
    # Three rows of sheet that open outwards, then five facets that curl round the west end (photos 1361879469374806, 992772013659371).
    perf, eje = ((1.6, low), (2.05, 6.85), (2.62, 7.62), (3.3, high)), .95
    filas = []
    for o, y in perf:
        sube = (y-low)/(high-low)
        giro = [(u0-(o-eje)*sin(pi/2*i/5), y-.07*i*sube, eje+(o-eje)*cos(pi/2*i/5)) for i in range(5, -1, -1)]
        filas.append(giro+[(u1, y, o)])
    for j, (bajo, alto) in enumerate(zip(filas, filas[1:])):
        for i in range(len(bajo)-1):
            q = [f.at(*v) for v in (bajo[i+1], bajo[i], alto[i], alto[i+1])]
            a0, a1 = dist(bajo[i], bajo[i+1]), dist(alto[i], alto[i+1])
            uv = [(a0, j), (0, j), (0, j+1), (a1, j+1)]
            f.part.face(ZINC, *q, uv=uv)
            f.part.face(ZINC, *[(v[0], v[1], v[2]+.05) for v in q[::-1]], uv=uv[::-1])
    for t in (0, .25, .5, .75, 1):
        u = u0+(u1-u0)*t
        f.near.tube(PROP, [f.at(u, y-.06, o-.05) for o, y in perf], .05, 4)
        f.near.tube(PROP, [f.at(u, low-.9, 1.6), f.at(u, 6.82, 1.98)], .035, 4)
    for fila in filas[1:3]:
        f.near.tube(PROP, [f.at(u, y-.05, d-.04) for u, y, d in fila], .03, 4)


def fondo_loteria(b, resto, torre, W, MANCHA, VB, JUNTA, ACERO, VIDRIO, rng):
    AZUL = M('3f5f7d')
    f = b.edges[10]
    g, w = fino(f), f.width
    # The parking lies on the mapped ground, .61 m under the sidewalk datum: gate and bays come down to it.
    suelo = lambda e, u: b.walk(e, u)-.61
    lo = max(suelo(f, .5), suelo(f, w-.5))+.1
    bays = [(.45, 2.1), (2.65, 5.1), (5.65, 7.3)]
    strip = (.6, w-.75, 7.0, 8.7)
    f.wall(W, 0, w, b.base, 10.95, [(a, c, lo, 4.3) for a, c in bays]+[strip], reveal=.3)
    for a, c in bays:
        f.quad(C('20272b'), a, c, lo, 4.3, -.3)
        rejas(f, a, c, lo, 4.3, -.05, AZUL, .15, (0, .3, .72, 1), .03)
        f.box(C('b9b8ae'), a-.05, c+.05, b.base, lo+.06, -.3, .07)
    bloques(f, strip[0], strip[0]+2.2, 5.7, 6.9, .012, VB, JUNTA, .28)
    bloques(f, strip[1]-2.3, strip[1], 5.7, 6.9, .012, VB, JUNTA, .28)
    g.box(W, strip[0]+2.35, strip[1]-2.45, 5.75, 6.85, 0, .06)
    g.box(W, 0, w, 6.9, 7.0, 0, .08)
    f.quad(VIDRIO, *strip, -.3)
    rejas(f, *strip, .02, IRON, .17, (0, .35, .7, 1))
    for i in range(5):
        u = strip[0]+(strip[1]-strip[0]-.08)*i/4
        g.box(W, u, u+.08, 7.0, 8.7, -.3, -.2)
    # Thin curved canopy and a hood with one rounded corner.
    def losa(y, out, thick, u0, u1):
        q = [f.at(u, 0, d)[:2] for u, d in [(u0, 0), (u0, out)]+[(u1-out+out*sin(pi/2*i/4), out*cos(pi/2*i/4)) for i in range(5)]]
        b.plate(W, Polygon(q), y, y+thick)
        b.plate(MANCHA, Polygon(q).buffer(-.03), y+thick, y+thick+.015, b.near)
    losa(4.55, 1.0, .13, 0, w)
    losa(8.95, 1.0, .14, .2, w-.2)
    # Mildew: soft bands under the coping, above both slabs and along their edges, a few thin runs, damp feet of the piers.
    tizne(f, W, 0, w, 10.93, rng, .75, tint=.9)
    escurrido(f, W, [(.3, w-.3, 10.5)], rng, n=5, long=(.4, 1.0), d=.013)
    tizne(f, W, .2, w-.2, 8.93, rng, .2, tint=.9)
    tizne(f, W, 0, w-1, 4.67, rng, .11, d=1.004, tint=.72)
    tizne(f, W, .2, w-1.2, 9.08, rng, .12, d=1.004, tint=.72)
    for u, y, rx, ry in ((1.5, 5.15, 1.3, .32), (5.6, 5.1, 1.5, .28), (2.2, 9.5, 1.6, .3), (6.2, 9.6, 1.1, .35)):
        manchon(f, W, u, y, rx, ry, rng, (.05, w-.05, 4.72 if y < 6 else 9.12, 5.65 if y < 6 else 10.9), tints=(.95, .9))
    k = [0]+[v for h in bays for v in h]+[w]
    for a, c in zip(k[::2], k[1::2]):
        f.damp(W, a, c, rng, .5, foot=lambda u: suelo(f, u), tint=.93)
    # Dark mildew of 2024 under the parapet, under the slabs and below the glass block panels.
    moho, NEGRUZCO = Random(2024), C(shade(W[1], .84))
    tizne(f, W, 0, w, 10.94, moho, .5, d=.02, tint=.84)
    lluvia(f, NEGRUZCO, [(.2+k*(w-.4)/3, .2+(k+1)*(w-.4)/3, 10.8) for k in range(3)], moho, d=.027, long=(.35, 1.0), n=2, wide=(.05, .14))
    tizne(f, W, .1, w-.1, 4.53, moho, .2, d=.02, tint=.82)
    for a, c in ((strip[0], strip[0]+2.2), (strip[1]-2.3, strip[1])):
        tizne(f, W, a, c, 5.69, moho, .35, d=.016, tint=.88)
    # Stair tower: stacked glass block panels, one storey higher.
    f = b.edges[9]
    g, w = fino(f), f.width
    ring = list(torre.exterior.coords)
    for p, q in zip(ring, ring[1:]):
        e = Front(b.core, b.near, p, q, b.floor)
        if e.width > .1 and e.n[0]*f.n[0]+e.n[1]*f.n[1] < .9:
            e.quad(W, 0, e.width, 9, 13.9)
            tizne(e, W, 0, e.width, 13.88, rng, .7, tint=.9)
            escurrido(e, W, [(.2, e.width-.3, 13.5)], rng, n=3, long=(.5, 1.2), d=.013)
    lo = suelo(f, 3)+.12
    door = (1.7, 4.3, lo, 2.9)
    f.wall(W, 0, w, b.base, 13.9, [door], reveal=.4)
    b.crown(torre, 13.4, .5, W, MANCHA, C('9b9a92'), .18)
    f.quad(C('17181a'), *door, -.4)
    # Concrete threshold over the full width of the gate, one low step above the parking.
    f.box(C('9a968c'), door[0]-.2, door[1]+.2, b.base, lo+.02, -.4, .45)
    rejas(f, *door, -.1, IRON, .15, (0, .3, .75, 1), .03)
    c = (door[0]+door[1])/2
    for i in range(14):
        t, v = 2*pi*i/14, 2*pi*(i+1)/14
        f.near.face(IRON, *[f.at(c+r*cos(x), lo+1.55+r*sin(x), -.08) for r, x in ((.55, v), (.55, t), (.45, t), (.45, v))])
    for y0, y1 in ((3.9, 5.9), (6.5, 8.9), (9.5, 11.5), (12.0, 13.2)):
        a = 1.9
        bloques(f, a, a+2.3, y0, y1, .012, VB, JUNTA, .25)
        for x0, x1, z0, z1 in ((a-.08, a, y0-.08, y1+.08), (a+2.3, a+2.38, y0-.08, y1+.08), (a, a+2.3, y1, y1+.08), (a, a+2.3, y0-.08, y0)):
            g.box(W, x0, x1, z0, z1, 0, .05)
    q = [f.at(3+1.9*cos(pi*i/8), 0, .95*sin(pi*i/8))[:2] for i in range(9)]
    b.plate(W, Polygon(q), 3.2, 3.5)
    for u in (1.9, 2.5, 3.2, 3.9):
        mata(f.near, f.at(u, 3.5, .45), .45, rng, leaves=7, size=.25)
    paneles = [(1.75, 4.35, y0-.1, y1+.1) for y0, y1 in ((3.9, 5.9), (6.5, 8.9), (9.5, 11.5), (12.0, 13.2))]
    tizne(f, W, 0, w, 13.88, rng, .55, tint=.9)
    escurrido(f, W, [(.3, w-.3, 13.4)], rng, n=5, long=(.5, 1.2), d=.013, clear=paneles)
    tizne(f, W, 1.3, 4.7, 3.48, rng, .2, tint=.85)
    tizne(f, W, 0, w, 13.89, moho, .45, d=.02, tint=.8)
    lluvia(f, NEGRUZCO, [(.1, 1.6, 13.7), (4.5, w-.1, 13.7)], moho, d=.027, long=(.5, 1.5), n=3, wide=(.05, .16))
    for y0 in (3.9, 6.5, 9.5):
        tizne(f, W, 1.85, 4.25, y0-.09, moho, .28, d=.016, tint=.88)
    for u, y, rx, ry, a, c in ((.8, 11.2, .7, 1.2, .05, 1.7), (.9, 6.2, .6, 1.5, .05, 1.7), (5.2, 9.4, .7, 1.7, 4.4, w-.05), (5.1, 4.4, .7, .9, 4.4, w-.05)):
        manchon(f, W, u, y, rx, ry, rng, (a, c, 3.55, 13.3), tints=(.96, .925))
    for a, c in ((0, door[0]-.2), (door[1]+.2, w)):
        f.damp(W, a, c, rng, .5, foot=lambda u: suelo(f, u), tint=.93)


# 5. P.H. Mansion Baluarte ------------------------------------------------------
def mansion(s):
    """Stalled shell as of January 2024. Observed: south front, chamfer, north
    blind wall. Partly observed: east wall. Inferred: patio frame and east bay sizes."""
    GRIS, RED, PALO, MANCHA = C('8b8a84'), C('3d403f'), C('cfc8b0'), C('7c7b75')
    # Everything behind the dark net of 2024 keeps close to its tone.
    VELO, VBAL, PROP, VANO = C('484b4b'), C('54575a'), M('7b7f81'), C('232527')
    BAL, TEJA, HIERRO, HUECO = C('8f8d86'), ('Ground', 'a5482f', 'teja'), M('a8abad'), C('1d1e20')
    b, rng = Edif(s, 'w301268957', 'P.H. Mansión Baluarte', 12.75, 12.3, GRIS, .7), s.rng
    f = b.front(8)
    g, w = fino(f), f.width
    F2, F3, F4, H = 2.9, 5.7, 8.85, 12.3
    # South front under the dark net.
    tres = [(c*w-.58, c*w+.58) for c in (.70, .79, .87)]
    dos = [(.15*w-.6, .15*w+.6), (.285*w-.6, .285*w+.6)]
    ancha = (.50*w, .59*w)
    holes = []
    for y, balcony in ((F2, 0), (F3, 1), (F4, 1)):
        holes += [(a, c, y+.88, y+2.5) for a, c in tres]
        holes += [(a, c, y+(.05 if balcony else 1.0), y+2.4) for a, c in dos]
        holes += [(*ancha, y+(.05 if balcony else 1.0), y+2.4)]
    holes += [(.06*w, .2*w, .5, 2.6), (.47*w, .6*w, b.walk(f, .5*w)+.05, 2.6)]
    f.wall(RED, 0, w, F2, H, [h for h in holes if h[2] > F2], reveal=.35, jamb=C('333637'))
    f.wall(GRIS, 0, .66*w, b.base, F2, [h for h in holes if h[2] < F2], reveal=.35)
    f.quad(C('b4b0a4'), .66*w, w, b.base, F2)
    for h in holes:
        f.quad(VANO if h[2] > F2 else HUECO, *h, -.35)
        if h[2] > F2 and rng.random() < .5:
            # Broken frames and a timber prop left in some openings.
            g.box(C('3f3a35'), h[0]+.1, h[0]+.18, h[2], h[3], -.3, -.22)
        if h[2] > F2:
            g.box(VELO, h[0]-.1, h[1]+.1, h[2]-.1, h[2], 0, .09)
    g.box(C('2a2a2a'), .68*w, w-.1, 2.45, 2.62, 0, .012)
    for y in (F2, F3, F4):
        g.band(VELO, y-.18, .2, .09)
    g.cornice(VELO, H-.45, steps=((.12, .06), (.14, .14), (.16, .24)))
    for a, c in ((.02*w, .33*w), (.43*w, .68*w)):
        for y in (F3, F4):
            f.box(VELO, a, c, y-.24, y, 0, .85)
            g.box(VELO, a, c, y-.34, y-.24, 0, .7)
            balaustres(f, VBAL, a, c, y, .85, .83, piers=3.4)
            for e in (b.span(f.at(a, 0, 0), f.at(a, 0, .83)), b.span(f.at(c, 0, .83), f.at(c, 0, 0))):
                balaustres(e, VBAL, 0, e.width, y, .85, 0, piers=2, ends=False, rail=b.near)
            for u in (a+.3, (a+c)/2, c-.5):
                mensula(f, VELO, u, .2, y-.24, .5, .6)
    # Blind arch in relief on the plain pier, and the steel props in front.
    for y in (F3, F4):
        g.casing(VELO, .355*w, .405*w, y+.6, y+1.9, w=.09, thick=.06, rise=.5, sill=False)
    for u in (.335*w, .425*w, .685*w, .905*w):
        x, z, _ = f.at(u, 0, 1.15)
        b.near.post(PROP, (x, z), (x, z), b.floor+b.walk(f, u)-.1, b.floor+12.1, .06, .06, 6)
        for y in (F2, F3, F4, 11.6):
            g.box(PROP, u-.03, u+.03, y+.3, y+.36, 0, 1.15)
    # The net: seams, horizontal ties and the dark drape next to the corner.
    for i in range(16):
        u = .25+(w-.6)*i/15
        g.quad(C('4d5051' if i % 2 else '45484a'), u, u+.05, F2+.1, H-.5, .011)
    for y in (4.3, 7.0, 10.1, 11.4):
        g.quad(C('4a4d4e'), 0, w, y, y+.035, .013)
    # Uneven net: paler and darker clouds on the blind stretches, and soft vertical folds.
    velado = Random(346)
    for a, c, y0, y1 in ((.0, .055, 3.1, 11.4), (.33, .425, 3.1, 11.4), (.6, .685, 3.1, 11.4), (.69, .89, 8.3, 9.55), (.69, .89, 5.25, 6.45)):
        u0, u1, h = a*w+.02, c*w-.02, y1-y0
        if h < 2:
            manchon(f, RED, (u0+u1)/2, (y0+y1)/2, (u1-u0)*.55, h*.5, velado, (u0, u1, y0, y1), d=.004, tints=(1.09, .93))
            continue
        # Long folds: each hangs from a seam and fades in two tones.
        for k in range(3):
            u, g, top = u0+(u1-u0)*(k+velado.uniform(.1, .5))/3, velado.uniform(.1, .22), y1-h*velado.uniform(0, .3)
            low, t = top-h*velado.uniform(.4, .68), velado.choice((.9, 1.1))
            for m, s in ((1, t), (.5, t*t)):
                f.shape(C(shade(RED[1], s)), [(u+g*.6, low+(1-m)*.8), (u+g*.4, low+(1-m)*.8), (u+g*(.5-m/2), top-.5), (u+g*.45, top), (u+g*.55, top), (u+g*(.5+m/2), top-.5)], .008-.003*m, f.near)
    # Loose net beside the corner: soft folds from the eave, ragged at the foot.
    n, tonos = 10, ('343738', '383b3b', '353839', '393c3c', '333637')
    D = [(.895*w, .06, 3.9)]+[((.895+.105*i/n)*w, .62+.11*sin(i*1.9), 3.3+.28*sin(i*.8+1)+rng.uniform(-.1, .1)) for i in range(1, n)]+[(w+.1, 1.0, 3.1)]
    for i, ((u0, d0, y0), (u1, d1, y1)) in enumerate(zip(D, D[1:])):
        pie = [(u1, y1, d1), ((u0+u1)/2, (y0+y1)/2-rng.uniform(.02, .1), (d0+d1)/2), (u0, y0, d0)]
        cara = pie+[(u0, 12.1, .2+d0*.5), (u1, 12.1, .2+d1*.5)]
        b.core.face(C(tonos[i % 5]), *[f.at(*q) for q in cara])
        b.near.face(C('232627'), *[f.at(u, y, d-.02) for u, y, d in cara[::-1]])
    # Soft grime along the foot.
    saltar(rng, 48)
    for u, y, rx, ry in ((.73*w, .9, 1.1, .5), (.84*w, 1.5, .9, .6), (.95*w, .8, .9, .5)):
        manchon(f, C('b4b0a4'), u, y, rx, ry, rng, (.665*w, w-.05, b.walk(f, .85*w), 2.4), tints=(.96, .93))
    for a, c, tono in ((0, .06*w, GRIS), (.2*w, .47*w, GRIS), (.6*w, .66*w, GRIS), (.66*w, w, C('b4b0a4'))):
        f.damp(tono, a, c, rng, 1.0, d=.004, foot=lambda u: b.walk(f, u)-.61, tint=.92)

    # Chamfered corner: two balconies, crest and the blank sheet hung in 2024.
    f = b.front(7)
    g, w = fino(f), f.width
    lo = b.walk(f, w/2)+.06
    c0, c1 = .34*w, .67*w
    hs = [(c0, c1, F4+.95, F4+1.95), (c0, c1, F3+.95, F3+2.0), (c0+.1, c1-.1, F2+.9, F2+2.0), (.4*w, .73*w, lo, 2.55)]
    f.wall(PALO, 0, w, b.base, H, hs, reveal=.35)
    for h in hs:
        f.quad(HUECO, *h, -.35)
    g.door(*hs[3], reveal=.25, color=C('3c6a8f'), leaves=2, style='plank')
    for y in (F2, F3, F4):
        g.band(PALO, y-.16, .16, .08)
    for y, solid in ((F3, False), (F4, True)):
        f.box(PALO, .0, w, y-.2, y, 0, .75)
        if solid:
            f.box(PALO, 0, w, y, y+.9, .62, .75, back=True)
            g.box(PALO, .25*w, .75*w, y+.2, y+.7, .75, .79)
        else:
            balaustres(f, BAL, 0, w, y, .85, .74, piers=2.1)
    crest(f, PALO, .17*w, .86*w, H+.35)
    for u in (.1*w, .9*w):
        b.near.tube(M('6d6a66'), [f.at(u, H+1.7, .5), f.at(w/2, H+2.3, .3)], .05, 4)
        b.near.tube(M('6d6a66'), [f.at(u, H+.3, .5), f.at(u, H+1.75, .5)], .05, 4)
    b.near.tube(M('6d6a66'), [f.at(-.3, H+1.35, .45), f.at(w+.5, H+1.05, .45)], .06, 4)
    S = [(.02*w, 1.12), (.2*w, 1.22), (.45*w, 1.14), (.7*w, 1.24), (.99*w, 1.13)]
    bajo = (3.1, 3.17, 3.09, 3.2, 3.14)
    for i, (p, q) in enumerate(zip(S, S[1:])):
        for y0, y1, tone_ in ((5.2, 12.0, ('b7bebb', 'c3c9c5', 'adb4b2', 'bcc2bf')[i]), (None, 5.2, ('363a3d', '3e4245', '333639', '3a3e41')[i])):
            l, m = (y0, y0) if y0 else (bajo[i], bajo[i+1])
            b.core.face(C(tone_), *[f.at(u, y, d) for (u, d), y in ((q, m), (p, l), (p, y1), (q, y1))])
            b.near.face(C('6a6d6c'), *[f.at(u, y, d-.02) for (u, d), y in ((p, l), (q, m), (q, y1), (p, y1))])
    andamio(b, f, -.1, w+.1, .3, 1.05, 11.9, HIERRO, 2)

    # East wall. Observed: ground openings closed in blue sheet, arch near the north end, scaffold. Bay sizes inferred.
    f = b.front(6)
    g, w = fino(f), f.width
    hs, sheet = [], []
    for c in (.14, .39, .63):
        y = b.walk(f, c*w)+.05
        sheet.append((c*w-1.3, c*w+1.3, y, max(y+2.1, 2.7), 0))
    y = b.walk(f, .88*w)+.05
    arco = (.88*w-.55, .88*w+.55, y, y+1.75, .5)
    up = [(c*w-.55, c*w+.55, F2+1.0, F2+2.2, 0) for c in (.14, .39, .63, .87)]
    up += [(c*w-.55, c*w+.55, y+.05, y+2.35, 0) for c in (.14, .39, .63, .87) for y in (F3, F4)]
    f.arcade(GRIS, 0, w, b.base, H, sheet+[arco]+up, reveal=.35)
    for a, c, y0, y1, r in up+[arco]:
        f.fill(HUECO, a, c, y0, y1, r, -.35)
    for a, c, y0, y1, _ in sheet:
        f.quad(('Ground', '4a78a0', 'zinc'), a, c, y0, y1, -.2)
        g.box(GRIS, a-.25, c+.25, y1, y1+.22, 0, .16)
        g.box(GRIS, a-.32, c+.32, y1+.22, y1+.32, 0, .24)
    for y in (F2, F3, F4):
        g.band(GRIS, y-.16, .16, .08)
    for c in (.265, .75):
        a, e = c*w-2.75, c*w+2.75
        for y in (F3, F4):
            f.box(GRIS, a, e, y-.22, y, 0, .7)
            balaustres(f, BAL, a, e, y, .85, .68, piers=2.8)
    g.cornice(GRIS, H-.45, steps=((.12, .06), (.14, .14), (.16, .24)))
    tizne(f, GRIS, 0, w, 11.82, rng, .3)
    escurrido(f, GRIS, [(c*w-.6, c*w+.6, y) for c in (.265, .51, .75) for y in (11.6, 5.45)], rng, n=2, long=(.4, 1.0), d=.013)
    andamio(b, f, .2, w-.3, .85, 1.45, 11.9, HIERRO, 7)

    # North blind wall to the parking: rough grey render with patches and one small opening.
    f = b.front(5)
    g, w = fino(f), f.width
    hs = [(.75*w-.35, .75*w+.35, 10.2, 11.0)]
    f.wall(C('9c9a93'), 0, w, b.base, H, hs, reveal=.35)
    f.quad(HUECO, *hs[0], -.35)
    # Patched render: uneven blots in slightly different greys, with no straight edges, that keep clear of the opening.
    nubes = Random(1947)
    MURO, libre = C('9c9a93'), lambda u0, u1, y0, y1: u1 < hs[0][0]-.05 or u0 > hs[0][1]+.05 or y1 < 10.1 or y0 > 11.1
    alturas = (3.0, 4.4, 5.7, 7.2, 8.85, 10.1, 11.2, H)
    for y0, y1 in zip(alturas, alturas[1:]):
        u = 0
        while u < w:
            v = min(w, u+rng.uniform(1.4, 3.2))
            if libre(u, v, y0, y1):
                k = rng.uniform(.95, 1.04)
                manchon(f, MURO, (u+v)/2, (y0+y1)/2, (v-u)*.5, (y1-y0)*.55, nubes, (.04, w-.04, 3.05, 12.2), d=.003, tints=(k, (1+k)/2))
            u = v
    for _ in range(17):
        u, y, rx, ry = rng.uniform(.6, w-.6), rng.uniform(3.6, 11.5), rng.uniform(.7, 1.9), rng.uniform(.35, 1.0)
        if libre(u-rx*1.5, u+rx*1.5, y-ry*1.5, y+ry*1.5):
            manchon(f, MURO, u, y, rx, ry, rng, (.04, w-.04, 3.05, 12.2), d=.007+rng.random()*.004, tints=rng.choice(((.95, .9), (1.05, 1.08), (.93, .97), (.96, .91))))
    junta = Random(194)
    for y in (4.4, 5.7, 7.2, 8.85, 10.1):
        u = 0
        while u < w-.4:
            v = min(w, u+rng.uniform(.6, 2.2))
            if not (y > 10 and v > hs[0][0] and u < hs[0][1]):
                # Broken pour lines: some are missing, the rest wander and slope a little.
                h, k, c, e = rng.uniform(.015, .04), junta.random(), junta.uniform(-.16, .16), junta.uniform(-.05, .05)
                if k < .55:
                    g.shape(C('93918a'), [(v, y+c+e), (u, y+c-e), (u, y+c-e+h), (v, y+c+e+h*.5)], .016)
            u = v+rng.uniform(.1, .9)
    f.damp(MURO, 0, w, rng, 1.3, foot=lambda u: b.walk(f, u)-.61, tint=.92)
    # Wall head: it follows the roof from the street, then steps up to a raised block (photo 770477643669843).
    perfil(f, MURO, [(w, H), (0, H), (0, H+.16), (.42*w, H+.9), (.42*w, H+1.75), (w, H+2.05)], -.3, 0)
    for a, c, y0, y1 in ((0, .42*w, H+.16, H+.9), (.42*w, w, H+1.75, H+2.05)):
        g.shape(C('6f6e69'), [(c, y1-.1), (a, y0-.1), (a, y0), (c, y1)], .006)
    manchon(f, MURO, .7*w, H+1.1, 1.5, .5, rng, (.44*w, w-.05, H+.5, H+1.7))
    g.box(C('77756f'), 0, w, 2.85, 3.0, 0, .06)
    # Patio sides: open concrete frame. Bays are inferred.
    for i, n in ((1, 2), (2, 1), (3, 1), (4, 1)):
        f = b.front(i)
        g, w = fino(f), f.width
        hs = [(w*k/n+.45, w*(k+1)/n-.45, y+(.9 if k % 2 else .1), y+2.45) for k in range(n) for y in (F2, F3, F4)]
        f.wall(GRIS, 0, w, b.base, H, hs, reveal=.3)
        for h in hs:
            f.quad(HUECO, *h, -.3)
        for y in (F2, F3, F4):
            g.band(C('9a988f'), y-.2, .24, .05)
        # Grime only in the lintel strip over the empty bays.
        for y, drop in ((F2-.2, .5), (F3-.2, .13), (F4-.2, .14), (H, .7)):
            tizne(f, GRIS, 0, w, y, rng, drop, tint=.9)
    b.front(0).quad(GRIS, 0, b.edges[0].width, b.base, H)
    # Low tile roof with slopes to both streets. The ridge is inferred.
    q = list(b.shape.exterior.coords)
    k = b.edges[4]
    lado = Polygon([k.at(-.0, 0, 0)[:2], k.at(-60, 0, 0)[:2], k.at(-60, 0, -60)[:2], k.at(60, 0, -60)[:2], k.at(60, 0, 0)[:2]]).buffer(0)
    este = b.shape.intersection(lado)
    oeste = b.shape.difference(lado)
    for shape, eaves in ((oeste, [8, 1]), (este, [8, 7, 6])):
        shape = max(polygons(shape), key=lambda v: v.area)
        # The roof stops behind the head of the north wall.
        k5 = b.edges[5]
        shape = shape.difference(Polygon([k5.at(u, 0, d)[:2] for u, d in ((-.01, .2), (k5.width+.3, .2), (k5.width+.3, -.2), (-.01, -.2))]))
        shape = max(polygons(shape), key=lambda v: v.area)
        b.pitched(TEJA, eaves, .2, H, .5, shape=orient(shape.simplify(.01), 1), soffit=C('4a403a'), gable=GRIS)
    f = b.edges[8]
    w = f.width
    caja = Polygon([f.at(u, 0, d)[:2] for u, d in ((.39*w, -1.9), (.53*w, -1.9), (.53*w, -4.3), (.39*w, -4.3))])
    b.plate(C('8f9190'), caja, 12.5, 13.6)
    b.plate(C('a2a4a2'), caja.buffer(.25, join_style='mitre'), 13.6, 13.72, b.near)
    for u, h in ((.3, 2.2), (.33, 1.4), (.6, 2.6)):
        p = f.at(u*w, 0, -2.5)[:2]
        b.near.post(M('7c7f80'), p, p, b.floor+12.6, b.floor+13+h, .025, .012, 4)
    for u in (.05, .5, .97):
        fino(f).box(M('77797b'), u*w, u*w+.1, 11.3, 12.2, .25, .36)


def crest(f, color, u0, u1, y):
    """Curved gable with an upright oval opening and a scroll at each side."""
    m, h, n = (u0+u1)/2, 2.0, 20
    cy = y+1.0
    outer, inner = [], []
    for i in range(n):
        t = 2*pi*i/n-pi/2
        cx, sy = cos(t), sin(t)
        half = (u1-u0)/2*.72
        k = max(abs(cx)/half, (sy/1.0 if sy > 0 else -sy/1.0))
        r = 1/k if sy < .35 else 1/hypot(cx/half, sy/1.0)
        outer.append((m+cx*r, cy+sy*r))
        inner.append((m+.36*cx, cy+.1+.58*sy))
    for i in range(n):
        p, q, v, z = outer[i-1], outer[i], inner[i], inner[i-1]
        f.part.face(color, *[f.at(*k, .12) for k in (q, p, z, v)])
        f.part.face(color, *[f.at(*k, -.12) for k in (p, q, v, z)])
        f.near.face(color, f.at(*p, .12), f.at(*q, .12), f.at(*q, -.12), f.at(*p, -.12))
        f.near.face(color, f.at(*v, .12), f.at(*z, .12), f.at(*z, -.12), f.at(*v, -.12))
    g = fino(f)
    for s in (-1, 1):
        c = (m+s*(u1-u0)*.41, y+.4)
        o = [(c[0]+.3*cos(-2*pi*i/8), c[1]+.4*sin(-2*pi*i/8)) for i in range(8)]
        perfil(g, color, o, -.1, .14)
    f.box(color, u0-.1, u1+.1, y-.15, y+.05, -.15, .25, back=True)


def andamio(b, f, u0, u1, d0, d1, top, color, bays):
    """Tube scaffold: standards, ledgers, braces and a few boards."""
    lift = 2.0
    for i in range(bays+1):
        u = u0+(u1-u0)*i/bays
        y = b.walk(f, u)
        for d in (d0, d1):
            x, z, _ = f.at(u, 0, d)
            b.near.post(color, (x, z), (x, z), b.floor+y-.02, b.floor+top+.5, .028, .028, 4)
        for k in range(1, int(top/lift)+1):
            fino(f).box(color, u-.02, u+.02, k*lift, k*lift+.04, d0, d1, back=True)
    for k in range(1, int(top/lift)+1):
        for d in (d0, d1):
            b.near.tube(color, [f.at(u0, k*lift, d), f.at(u1, k*lift, d)], .026, 4)
        if k % 2 == 0:
            a, c = u0+(u1-u0)*((k//2)%3)/3, u0+(u1-u0)*((k//2)%3+1)/3
            f.box(C('7a6650'), a, c, k*lift+.04, k*lift+.09, d0+.05, d1-.05, b.near, True)
    for i in range(bays):
        a, c = u0+(u1-u0)*i/bays, u0+(u1-u0)*(i+1)/bays
        for k in range(1, int(top/lift), 2):
            y = k*lift+(lift if i % 2 else 0)
            b.near.tube(color, [f.at(a, y, d1), f.at(c, y+lift, d1)], .02, 3)


scene = Scene(__file__, 1598)
for make in (hotel, hall, plaza, loteria, mansion):
    make(scene)
# Cut outlines can leave needle triangles. Drop faces without any area.
for part in scene.parts:
    part.faces = [face for face in part.faces if area(face[1]) > 2e-6]
scene.build('Plaza Herrera norte: American Trade Hotel, American Trade Hall, P.H. Plaza Central, Lotería Nacional y P.H. Mansión Baluarte', 190000, 9000, 18)
