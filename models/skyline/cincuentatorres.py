# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio y Bella Vista · Cuatro torres junto a Calle 50.

Mapped: the four outlines, the storey tags and the shaft outlines of the hotel
w660911425 and of Torre VIP come from OpenStreetMap. Measured: roof lines,
storey pitch, bay widths, canopy and podium levels, from cameras fitted to open
Mapillary captures whose building corners are known (about 6 % uncertain).
Estimated: reveals, frames, railings, colours, roof plant, every side that no
capture shows and the inside of the lobby. The red roof letters of the first
hotel and all other signs are left out. Heights written h are metres over the
project datum, the others count from the floor of each building.
"""
from math import cos, dist, hypot, pi, radians, sin
from pathlib import Path
import sys

from shapely import Point, Polygon, box, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, polygons, shift, smooth
from street_fronts import Front, shade

scene = Scene(__file__, 1604)
SUR, ESTE, NORTE, OESTE = 149, 59, 329, 239
HUECO, NEGRO = ('Glass', '1b2225'), ('Metal', '2a2c2e')
MARCO, ALUMINIO = ('Metal', 'dfe1df'), ('Metal', '9a9fa1')
PISO = ('Concrete', 'a5a198')


def ccw(points):
    return [tuple(p) for p in orient(Polygon(points), 1).exterior.coords][:-1]


def mira(f, bearing, tol=.94):
    return f.n[0]*sin(radians(bearing))-f.n[1]*cos(radians(bearing)) > tol


obras = []


class Obra:
    """One building: three detail levels, a floor and its mapped outline."""
    def __init__(self, ref, name, lift=0, vecinos=()):
        self.core = scene.part('Edificios', f'{name} · {ref}')
        self.mid = scene.part('Edificios', f'Mid Relieve {name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near Detalle {name} · {ref}')
        self.ring = ccw(scene.data[ref]['points'])
        levels = [scene.walk_y(*p) for p in self.ring]
        suelo = min(levels)
        if vecinos:
            # Lots that read as one building share one floor.
            levels = [scene.walk_y(*p) for r in vecinos for p in scene.data[r]['points']]
        self.floor = (min(levels)+max(levels))/2+lift
        self.pie = suelo-.5-self.floor
        self.cuerpos, self.pendientes = [], []
        obras.append(self)
        scene.counts['edificios'] += 1

    def frentes(self, ring=None):
        ring = ccw(ring) if ring else self.ring
        return [Front(self.core, self.near, p, q, self.floor) for p, q in zip(ring, ring[1:]+ring[:1])]

    def cara(self, bearing, width=None, ring=None):
        """Front that looks to a compass bearing, the widest or the one nearest a width."""
        found = [f for f in self.frentes(ring) if mira(f, bearing)]
        return max(found, key=lambda f: f.width) if width is None else min(found, key=lambda f: abs(f.width-width))

    def plano(self, part, color, ring, y, up=True):
        for poly in polygons(Polygon(ring)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                if ((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) < 0) == up:
                    q, r = r, q
                part.face(color, *[(*c, self.floor+y) for c in (p, q, r)])

    def cuerpo(self, ring, y0, y1, wall, libres=(), pretil=.8, roof='8e8a82', soffit=None, units=0, cap=None):
        """Volume with quiet walls, except towards the bearings in libres, roof and parapet."""
        part = self.core
        ring = ccw(ring or self.ring)
        for f in self.frentes(ring):
            if not any(mira(f, b) for b in libres):
                f.quad(wall, 0, f.width, y0, y1)
        if soffit:
            self.plano(part, soffit, ring, y0, False)
        # An inner volume without parapet or units ends under a slab, so it needs no roof.
        if pretil or units:
            self.plano(part, ('Concrete', roof), ring, y1-pretil)
        inside = list(Polygon(ring).buffer(-.25, join_style='mitre').exterior.coords)[:-1]
        if pretil and len(inside) == len(ring):
            inside = ccw(inside)
            k = min(range(len(ring)), key=lambda j: dist(inside[j], ring[0]))
            inside = inside[k:]+inside[:k]
            a = self.floor+y1
            for p, q, r, s in zip(ring, ring[1:]+ring[:1], inside[1:]+inside[:1], inside):
                part.face(cap or wall, (*p, a), (*q, a), (*r, a), (*s, a))
                self.mid.face(wall, (*r, a-pretil), (*s, a-pretil), (*s, a), (*r, a))
        self.cuerpos.append((Polygon(ring), y0, y1))
        if units:
            self.pendientes.append((ring, y1-pretil, units))

    def equipos(self, ring, y, n):
        """Condensers on the free part of a roof, with fan rings up close."""
        spot = Polygon(ring).buffer(-1.9)
        for other, lo, hi in self.cuerpos:
            if lo < y+.5 < hi and other.symmetric_difference(Polygon(ring)).area > .1:
                spot = spot.difference(other.buffer(1.4))
        a = axis(*ring[:2])
        for _ in range(400 if n and not spot.is_empty else 0):
            west, north, east, south = spot.bounds
            x, z = scene.rng.uniform(west, east), scene.rng.uniform(north, south)
            if n and spot.contains(box(x-.1, z-.1, x+.1, z+.1)):
                w, h, b = scene.rng.uniform(1.2, 2.4), scene.rng.uniform(.9, 1.5), self.floor+y
                self.mid.bar(('Metal', scene.rng.choice(('c3c5c0', 'adb1b1', 'b9b7ae'))), (x, z), a, w, w*.7, b+.15, b+.15+h)
                self.near.post(('Metal', '565b5d'), (x, z), (x, z), b+.16+h, b+.28+h, w*.28, w*.28, 8)
                spot = spot.difference(box(x-2, z-2, x+2, z+2))
                n -= 1
                if spot.is_empty:
                    break

    def azotea(self, f, y, caja, tanques=(), ductos=(), antenas=(), color=('Concrete', 'bdb9ae')):
        """Machine room with door and louvres, tanks, ducts and rods on a tower roof.
        Plan places are (u, d) on a front."""
        a, b, c, e, h = caja
        q = [(f.at(u, y, d)[:2]) for u, d in ((a, c), (b, c), (b, e), (a, e))]
        prisma(self.core, color, q, self.floor+y, self.floor+y+h)
        self.cuerpos.append((Polygon(q), y-.5, y+h))
        grow = Polygon(q).buffer(.25, join_style='mitre').exterior.coords
        prisma(self.mid, (color[0], shade(color[1], .82)), grow, self.floor+y+h, self.floor+y+h+.2)
        for g in self.frentes(q):
            if g.width > 5:
                g.quad(('Metal', '4b5154'), 1, 1.95, y+.1, y+2.15, .05, self.near)
                for k in range(8):
                    banda(self.near, g, ALUMINIO, g.width-3, g.width-1, y+.7+k*.2, y+.8+k*.2, .03, .12)
        for u, d, r, t in tanques:
            p = f.at(u, 0, d)[:2]
            self.cuerpos.append((Point(p).buffer(r), y-.5, y+t))
            for j in range(4):
                s = shift(p, (cos(j*pi/2), sin(j*pi/2)), r*.7)
                self.near.post(ALUMINIO, s, s, self.floor+y, self.floor+y+.6, .06, .06, 5)
            self.mid.post(('Metal', 'c9ccc8'), p, p, self.floor+y+.6, self.floor+y+.6+t, r, r, 14)
            self.mid.post(('Metal', 'b4b8b5'), p, p, self.floor+y+.6+t, self.floor+y+.95+t, r, r*.3, 14)
        for u, v, d in ductos:
            self.cuerpos.append((Polygon(rect(f, u, v, d-.4, d+.4)), y-.5, y+1.05))
            prisma(self.mid, ('Metal', 'b9bdbb'), rect(f, u, v, d-.4, d+.4), self.floor+y+.35, self.floor+y+1.05)
            for k in pasos(u+.3, v-.3, 2.2):
                prisma(self.near, ALUMINIO, rect(f, k-.05, k+.05, d-.45, d+.45), self.floor+y, self.floor+y+.35)
        for u, d, base, t in antenas:
            p = f.at(u, 0, d)[:2]
            self.core.post(('Metal', 'a7abab'), p, p, self.floor+base, self.floor+base+t, .07, .025, 5)


# Shared pieces. (u, d) pairs are metres along a front and outward from it. ---
def zona(f, *points):
    return [f.at(u, 0, d)[:2] for u, d in points]


def rect(f, u0, u1, d0, d1):
    return zona(f, (u0, d0), (u1, d0), (u1, d1), (u0, d1))


def corte(ring, f, u0, u1, d0=-90, d1=9):
    """Part of an outline between two lines across a front."""
    found = polygons(Polygon(ring).buffer(0).intersection(Polygon(rect(f, u0, u1, d0, d1))))
    return ccw(max(found, key=lambda g: g.area).simplify(.02).exterior.coords)


def prisma(part, color, points, lo, hi):
    ring = ccw(points)
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def perfil(part, color, f, u0, u1, points):
    """Side profile of (d, y) points, outward along the bottom, extruded along a front."""
    hi, lo = ([f.at(u, y, d) for d, y in reversed(points)] for u in (u0, u1))
    part.solid(color, lo, hi)


def cinta(part, f, color, line, y0, y1):
    """Upright strip along (u, d) points, left to right."""
    for (a, b), (c, d) in zip(line, line[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(c, y0, d), f.at(a, y0, b), f.at(a, y1, b), f.at(c, y1, d))


def losa(part, f, color, line, y0, y1):
    """Slab with an outline of (u, d) points, left to right, closed by the wall."""
    cinta(part, f, color, line, y0, y1)
    part.face(color, *[f.at(u, y0, d) for u, d in line])
    part.face(color, *[f.at(u, y1, d) for u, d in reversed(line)])


def lado(part, f, color, u, y0, y1, d0, d1, izq=True):
    """Side face of something that projects, seen from the left or the right."""
    pts = [f.at(u, y0, d1), f.at(u, y0, d0), f.at(u, y1, d0), f.at(u, y1, d1)]
    part.face(color, *(pts if izq else reversed(pts)))


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True):
    """Front, top, underside and ends of a projecting band."""
    part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    f.quad(color, u0, u1, y0, y1, d1, part)
    if lados:
        lado(part, f, color, u0, y0, y1, d0, d1)
        lado(part, f, color, u1, y0, y1, d0, d1, False)


def rayas(part, f, color, us, y0, y1, d, w=.06):
    """Flat upright lines."""
    for u in us:
        f.quad(color, u-w/2, u+w/2, y0, y1, d, part)


def montantes(part, f, color, us, y0, y1, d, t=.1, w=.06):
    """Upright bars with real depth."""
    for u in us:
        f.quad(color, u-w/2, u+w/2, y0, y1, d+t, part)
        lado(part, f, color, u-w/2, y0, y1, d, d+t)
        lado(part, f, color, u+w/2, y0, y1, d, d+t, False)


def renglones(part, f, color, ys, u0, u1, d, w=.06):
    """Flat level lines."""
    for y in ys:
        f.quad(color, u0, u1, y-w/2, y+w/2, d, part)


def travesanos(part, f, color, ys, u0, u1, d, t=.1, w=.1):
    """Level bars with real depth, e.g. slab edges."""
    for y in ys:
        banda(part, f, color, u0, u1, y-w/2, y+w/2, d, d+t, False)


def pasos(a, b, paso, ends=True):
    """Even stations between two limits."""
    n = max(1, round((b-a)/paso))
    return [a+(b-a)*i/n for i in range(0 if ends else 1, n+1 if ends else n)]


def cortina(o, f, u0, u1, y0, y1, vidrio, marco, ancho=1.5, alto=1.8, d=0, part=None, w=.07, t=.09):
    """Curtain wall: one pane and a grid of bars that stand out from it."""
    f.quad(vidrio, u0, u1, y0, y1, d, part or o.core)
    montantes(o.near, f, marco, [u0+w/2, *pasos(u0, u1, ancho, False), u1-w/2], y0, y1, d, t, w)
    travesanos(o.near, f, marco, [y0+w/2, *pasos(y0, y1, alto, False), y1-w/2], u0, u1, d, t*.6, w)


def reflejos(o, f, colores, u0, u1, ancho, ys, alto, d, parte=.3):
    """Some panes of a curtain wall answer the sky in another tone."""
    us = pasos(u0, u1, ancho)
    for y in ys:
        for a, b in zip(us, us[1:]):
            if scene.rng.random() < parte:
                f.quad(scene.rng.choice(colores), a, b, y, y+alto, d, o.near)


def pilas(o, f, color, y0, y1, pisos, stacks, reveal=.22, d=0, marco=MARCO, u0=0, u1=None, vidrio=HUECO, alfeizar=None):
    """Wall with window stacks. Each stack is one tall recess far away. Mid
    spandrels close it between storeys. stacks: (u0, u1, sill, head[, cols[, spandrel]])."""
    u1 = f.width if u1 is None else u1
    tall = [(p[0], p[1], pisos[0]+p[2], pisos[-1]+p[3]) for p in stacks]
    f.wall(color, u0, u1, y0, y1, tall, d, reveal)
    for p, h in zip(stacks, tall):
        cols, tono = (list(p[4:])+[None, None])[:2]
        f.quad(vidrio, *h, d-reveal)
        for a, c in zip(pisos, pisos[1:]):
            banda(o.mid, f, tono or color, h[0], h[1], a+p[3], c+p[2], d-reveal, d, False)
        for a in pisos:
            montantes(o.near, f, marco, [h[0]+.03, *pasos(h[0], h[1], (h[1]-h[0])/(cols or 2), False), h[1]-.03], a+p[2], a+p[3], d-reveal, .06)
            renglones(o.near, f, marco, [a+p[2]+.03, a+p[3]-.03], h[0], h[1], d-reveal+.075)
            if alfeizar:
                banda(o.near, f, alfeizar, h[0]-.08, h[1]+.08, a+p[2]-.1, a+p[2], d, d+.1)


def baranda(part, f, color, line, y, high=1.0, paso=.16, pie=.1):
    """Metal railing along (u, d) points."""
    for (a, b), (c, d) in zip(line, line[1:]):
        size = hypot(c-a, d-b)
        cinta(part, f, color, [(a, b), (c, d)], y+high-.06, y+high)
        cinta(part, f, color, [(a, b), (c, d)], y+pie, y+pie+.04)
        n = max(1, round(size/paso))
        for i in range(n+1):
            t, w = min(i/n, 1-.025/size), .025/size
            cinta(part, f, color, [(a+(c-a)*t, b+(d-b)*t), (a+(c-a)*(t+w), b+(d-b)*(t+w))], y+pie+.04, y+high-.06)


def tejas(o, points, y, rise, color, eave=.5, paso=.5):
    """Hipped tile roof over a rectangle, with ribs up close and a boxed eave."""
    ring = ccw(Polygon(points).minimum_rotated_rectangle.buffer(eave, join_style='mitre').exterior.coords)
    if dist(ring[0], ring[1]) < dist(ring[1], ring[2]):
        ring = ring[1:]+ring[:1]
    a, short = axis(ring[0], ring[1]), dist(ring[1], ring[2])
    left, right = [tuple((i+j)/2 for i, j in zip(ring[m], ring[n])) for m, n in ((0, 3), (1, 2))]
    lo, hi = o.floor+y, o.floor+y+rise
    s, r = (*shift(left, a, short/2), hi), (*shift(right, a, -short/2), hi)
    c = [(*p, lo) for p in ring]
    edge, rib = (color[0], shade(color[1], .55)), (color[0], shade(color[1], .8))
    for p, q, tops in ((c[0], c[1], (r, s)), (c[1], c[2], (r,)), (c[2], c[3], (s, r)), (c[3], c[0], (s,))):
        o.core.face(color, p, q, *tops)
        size = dist(p, q)
        e = [(j-i)/size for i, j in zip(p, q)]
        for i in range(1, int(size/paso)):
            u = i*paso
            t = min(1, u/(short/2), (size-u)/(short/2))-.03
            if t < .05:
                continue
            n = -e[1]*short/2, e[0]*short/2
            m = [p[k]+e[k]*u for k in range(3)]
            o.near.face(rib, *[(m[0]+e[0]*w+n[0]*v, m[1]+e[1]*w+n[1]*v, m[2]+rise*v+.05)
                               for w, v in ((-.06, 0), (.06, 0), (.06, t), (-.06, t))])
        o.mid.face(edge, (p[0], p[1], lo-.2), (q[0], q[1], lo-.2), q, p)
    o.mid.face(edge, *[(x, z, lo-.2) for x, z, _ in reversed(c)])


def techo(part, f, color, u0, u1, d0, d1, y, up=False):
    """Level face under a canopy, or on top of one."""
    pts = [f.at(u, y, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
    part.face(color, *(pts if up else reversed(pts)))


def arco(u0, u1, flecha, n=8, d=0):
    """(u, d) points of a shallow bow, left to right."""
    return [(u0+(u1-u0)*i/n, d+flecha*(1-(2*i/n-1)**2)**.5 if flecha else d) for i in range(n+1)]


def balconcillo(o, f, u0, u1, y, losa_c, metal, d=0, vuelo=.42):
    """French balcony: a small moulded slab and a barred railing."""
    banda(o.mid, f, losa_c, u0, u1, y-.22, y, d, d+vuelo)
    e = d+vuelo-.05
    for a, b in ((y+.06, y+.11), (y+.92, y+.98)):
        f.quad(metal, u0, u1, a, b, e, o.near)
    for u in pasos(u0+.02, u1-.02, .3):
        f.quad(metal, u-.02, u+.02, y+.11, y+.92, e, o.near)
    for u, izq in ((u0+.01, True), (u1-.01, False)):
        lado(o.near, f, metal, u, y+.92, y+.98, d, e, izq)


def ventanita(o, f, u, y, w=.6, h=.7, d=0, cruz=False, marco=('Concrete', 'd5d1c6')):
    """Small window on a wall that stays whole far away."""
    f.quad(HUECO, u-w/2, u+w/2, y-h/2, y+h/2, d+.03, o.mid)
    for a, b, c, e in ((u-w/2-.07, u-w/2, y-h/2, y+h/2), (u+w/2, u+w/2+.07, y-h/2, y+h/2),
                       (u-w/2-.07, u+w/2+.07, y+h/2, y+h/2+.07), (u-w/2-.07, u+w/2+.07, y-h/2-.07, y-h/2)):
        f.quad(marco, a, b, c, e, d+.06, o.near)
    f.quad(ALUMINIO, u-.02, u+.02, y-h/2, y+h/2, d+.05, o.near)
    if cruz:
        f.quad(ALUMINIO, u-w/2, u+w/2, y-.02, y+.02, d+.075, o.near)


HOJA = ('44692d', '365a28', '567c36')


def palma(t, p, foot, high, r):
    """Small palm: a thin trunk and nine arched fronds of leaflets."""
    t.near.post(('Concrete', '8a8071'), p, p, foot, foot+high, .09, .06, 6)
    y = foot+high
    for k in range(9):
        a = 2*pi*k/9+scene.rng.uniform(-.2, .2)
        c, s, up = cos(a), sin(a), scene.rng.uniform(.35, .75)*r
        rib = [(0, 0), (.4*r, up*.9), (.8*r, up*.75), (r*1.1, up*.1)]
        for (d, h), (e, g) in zip(rib, rib[1:]):
            for side in (-1, 1):
                w = .13*r
                pts = [(p[0]+c*d, p[1]+s*d, y+h), (p[0]+c*e, p[1]+s*e, y+g),
                       (p[0]+c*e-s*w*side, p[1]+s*e+c*w*side, y+g-.12*r), (p[0]+c*d-s*w*side, p[1]+s*d+c*w*side, y+h-.12*r)]
                t.near.face(('Foliage', HOJA[k % 3], 'leaf'), *(pts if side > 0 else pts[::-1]), uv=[(0, 0), (.5, 0), (.5, .4), (0, .4)])


# Hotel w660911425: podium, two white end blocks and a taller glass centre ---
o = Obra('w660911425', 'Hotel de Calle 50')
H0, P, WB, WE, T, TC = o.floor, 36.5-o.floor, 114.3-o.floor, 121.3-o.floor, 145.2-o.floor, 152-o.floor
BLANCO, BEIGE, CARBON = ('Concrete', 'e4e4df'), ('Concrete', 'cfc8b9'), ('Metal', '33363a')
AZUL, AZUL2, NOCHE = ('Glass', '35709f'), ('Glass', '2a5580'), ('Glass', '1d2c38')
TONOS = (('Glass', '447fa9'), ('Glass', '2e618e'), ('Glass', '5a93b4'))
JUNTA, PERFIL = ('Concrete', 'c3c3bd'), ('Metal', '8fa6b8')
NN, WN = (-95.35, -1283.76), (-168.84, -1236.64)
fr = Front(o.core, o.near, WN, NN, H0)
assert mira(fr, 327), fr.n
mapa = Polygon(o.ring)
este, medio, oeste = (Polygon(rect(fr, *r)) for r in ((-9, 9, -99, -6.5), (9, 79, -99, -5), (79, 99, -99, -9.2)))
podio = mapa.intersection(este.union(medio).union(oeste))
# The south-east corner is a curved drum in the photo, so the mapped chamfer is rounded.
esquina = Point(-58, -1217).buffer(21)
podio = podio.difference(esquina).union(podio.buffer(-9.5).buffer(9.5, quad_segs=6).intersection(esquina))
podio = ccw(max(get_parts(podio.buffer(.01).buffer(-.01)), key=lambda g: g.area).simplify(.03).exterior.coords)
o.cuerpo(podio, o.pie, P, BEIGE, (327,), 1.1, '8d8b85', units=14)
yd = lambda u: 13-H0 if u < 55 else 13-H0-.9*min(1, (u-55)/13)
# Forecourt behind the sidewalk scene, lobby and the tall glass of the front.
for a, b in ((9, 55), (55, 68), (68, 79)):
    o.core.face(('Concrete', '9c968a'), *[fr.at(u, yd(u), d) for u, d in ((a, -11), (b, -11), (b, -.03), (a, -.03))])
    o.core.face(('Concrete', '8a857b'), fr.at(b, o.pie, -.03), fr.at(a, o.pie, -.03), fr.at(a, yd(a), -.03), fr.at(b, yd(b), -.03))
# Glass band to black fascia is 2.1 to 1, measured on the mapped front in two captures.
D, y1, y2, y3, y4 = -5, 23.3-H0, 24.3-H0, 32.4-H0, 1.25
fila = (y3-y2)/3
vest = (26.9, 64.6, y4, y1)
paneles = [(10, 15.2, y4+.1, y3), (17.2, 24.6, y4+.1, y3), (71, 78.3, yd(75)+.05, 21.3), (65.6, 69.2, yd(68)+.05, y3)]
fr.wall(CARBON, 9, 79, o.pie, P, [vest, (26.9, 64.6, y2, y3), *paneles], D, .3)
fr.quad(('Glass', '3a7ea8'), 26.9, 64.6, y2, y3, D-.3)
reflejos(o, fr, (('Glass', '2f6b92'), ('Glass', '5b9cbd')), 26.9, 64.6, 1.8, [y2+.05+fila*k for k in range(3)], fila-.1, D-.285, .3)
montantes(o.near, fr, MARCO, [27, *pasos(26.9, 64.6, 1.8, False), 64.5], y2, y3, D-.3, .16, .08)
travesanos(o.near, fr, MARCO, (y2+fila, y2+2*fila), 26.9, 64.6, D-.3, .12, .08)
for a, b, c, e in paneles:
    fr.quad(('Glass', '2b5775'), a, b, c, e, D-.3)
    fr.quad(NOCHE, a, b, c, c+7.1, D-.285, o.mid)
    reflejos(o, fr, (('Glass', '3a7ea8'), ('Glass', '356c8d')), a, b, 1.75, [c+7.2+(e-c-7.3)/3*k for k in range(3)], (e-c-7.3)/3-.1, D-.28, .45)
    montantes(o.near, fr, NEGRO, [a+.05, *pasos(a, b, 1.75, False), b-.05], c, e, D-.3, .18, .1)
    travesanos(o.near, fr, NEGRO, pasos(c, e, 3.45)[1:-1], a, b, D-.3, .12, .09)
for a, b, c, e in ((26.53, 26.88, yd(26), P), (64.62, 64.97, yd(64), P), (26.9, 64.6, y3, y3+.3)):
    fr.box(MARCO, a, b, c, e, D-.05, D+.22, o.mid)
# Blank sign field over the glass, with cladding joints.
rayas(o.near, fr, ('Metal', '24272a'), pasos(28, 64, 3, False), y3+.35, P-.1, D+.015, .05)
renglones(o.near, fr, ('Metal', '24272a'), (y3+2.1,), 9.1, 78.9, D+.018, .05)
# Lobby: set back glass wall, round columns, hanging lamps and the edge of a mezzanine.
L = D-6
for c, pts in ((('Concrete', '5b5248'), ((26.9, L), (26.9, D-.3))), (('Concrete', '5b5248'), ((64.6, D-.3), (64.6, L)))):
    cinta(o.core, fr, c, pts[::-1], y4, y1)
fr.quad(NOCHE, 26.9, 64.6, y4, y1, L)
techo(o.core, fr, ('Concrete', '4a4138'), 26.9, 64.6, L, D-.3, y1)
montantes(o.near, fr, NEGRO, pasos(27.1, 64.4, 2.05), y4, y1, L, .15, .09)
travesanos(o.near, fr, NEGRO, (y4+3.1, y4+6.3), 26.9, 64.6, L, .14, .14)
fr.quad(('Glass', '7d5a34'), 37.5, 57, y4+.1, y4+3, L+.03, o.mid)
banda(o.mid, fr, ('Concrete', '6a5d4e'), 26.95, 64.5, y4+6.3, y4+6.9, L+.05, L+1.3, False)
for u in (30, 37.1, 44.2, 51.3, 58.5):
    p = fr.at(u, 0, D-1.5)[:2]
    o.mid.post(('Concrete', 'b6b2aa'), p, p, H0+y4, H0+y1, .42, .42, 14)
    o.near.post(('Metal', '6b6660'), p, p, H0+y4, H0+y4+.25, .5, .5, 14)
for u in pasos(39.5, 56, 2.35):
    for k, d in enumerate((L+1.6, L+3.1)):
        p, h = fr.at(u+k*.8, 0, d)[:2], y4+5.6+.9*((round(u*3)+k) % 3)
        o.near.post(NEGRO, p, p, H0+h+1.1, H0+y1, .015, .015, 4)
        o.near.post(('Glass', 'c8843a' if k else 'a8452f'), p, p, H0+h, H0+h+1.1, .2, .26, 8)
# The great flat canopy ends on the mapped line.
fr.box(('Concrete', 'dcdad3'), 27, 63.5, y1+.02, y2+.1, D, -.05, o.core)
techo(o.mid, fr, ('Concrete', '40382f'), 27.5, 63, D+.05, -.5, y1)
rayas(o.near, fr, ('Concrete', 'a9a79f'), pasos(27, 63.5, 3.04, False), y1+.04, y2+.08, -.035, .04)
renglones(o.near, fr, ('Metal', '77756e'), (y1+.09,), 27.05, 63.45, -.03, .1)
for u in pasos(28.6, 62, 3.7):
    for d in (-4.2, -2.9, -1.5):
        p = fr.at(u, 0, d)[:2]
        ring = [(*shift(p, (cos(k*pi/4), sin(k*pi/4)), .17), H0+y1-.02) for k in range(8)]
        o.near.face(('Glass', 'ffd48c'), *reversed(ring))
# East wing: three parking openings over a dark entrance.
for g, a, b, d in ((fr, .55, 8.4, -6.5), (fr, 79.05, 87.3, -9.2)):
    if a < 9:
        vanos = [(a+.5, b-.4, y-H0, y+2.5-H0) for y in (20, 25.3, 30.6)]
        entrada = (a+.3, b-.2, yd(0)-.9, 18.4-H0)
        g.wall(BEIGE, .05, 9, o.pie, P, [*vanos, entrada], d, .7)
        for h in vanos:
            g.quad(NEGRO, *h, d-.7)
            banda(o.near, g, ('Metal', 'b5b3aa'), h[0], h[1], h[2]+.9, h[2]+1, d-.3, d-.2, False)
            banda(o.mid, g, ('Concrete', 'b9b2a3'), h[0], h[1], h[2], h[2]+.75, d-.35, d-.15, False)
    else:
        entrada = (a+.5, b-.5, 11.3-H0, 20-H0)
        g.wall(BEIGE, 79, 87.35, o.pie, P, [entrada], d, 2.4, ('Concrete', 'a39c8e'))
    g.quad(('Metal', '1f2224'), *entrada, d-(.7 if a < 9 else 2.4))
# The long walls: parking ribbons to the east, a glass slot and small windows to the west.
ribs = [20-H0, 25.3-H0, 30.6-H0]
for f in o.frentes(podio):
    if mira(f, 57, .9) and f.width > 9:
        for y in ribs:
            f.quad(HUECO, .8, f.width-1.5, y, y+2.3, .02, o.mid)
            montantes(o.near, f, BEIGE, pasos(.8, f.width-1.5, 5.2), y, y+2.3, .02, .1, .45)
            banda(o.near, f, ('Concrete', 'dcd6c8'), .6, f.width-1.3, y-.25, y, 0, .12)
            renglones(o.near, f, ALUMINIO, (y+.5, y+.95), .8, f.width-1.5, .05, .05)
    elif mira(f, 237, .9) and f.width > 9:
        f.quad(NOCHE, 2, 3, 20-H0, 33.4-H0, .03, o.mid)
        montantes(o.near, f, BLANCO, (1.95, 3.05), 20-H0, 33.4-H0, 0, .14, .1)
        renglones(o.near, f, PERFIL, [21.9-H0+1.9*k for k in range(6)], 2, 3, .04, .06)
        for h in (22.3, 26):
            ventanita(o, f, 8.1, h-H0, 1.3, 1.5, 0, True, BLANCO)
        f.quad(('Metal', '1f2224'), .6, 9.2, 12.9-H0, 20-H0, .03, o.mid)
        banda(o.mid, f, BEIGE, .3, 9.5, 20-H0, 20.5-H0, 0, .25)
        renglones(o.near, f, ('Concrete', 'b5ae9f'), (20-H0, 26-H0-2, 31-H0), .1, f.width-.1, .015, .05)
    elif mira(f, 149, .9) and f.width > 9:
        for y in ribs:
            f.quad(HUECO, 1.5, f.width-1.5, y, y+1.6, .02, o.mid)
            montantes(o.near, f, BEIGE, pasos(1.5, f.width-1.5, 6), y, y+1.6, .02, .1, .5)
    elif f.width < 9 and Point(f.p).distance(Point(-58, -1217)) < 21.1 and f.width > .3:
        f.quad(('Metal', '4a4d4e'), 0, f.width, 21-H0, 32.4-H0, .03, o.mid)
        renglones(o.near, f, ('Metal', '7b7f80'), [21.6-H0+.9*k for k in range(12)], 0, f.width, .05, .07)
        rayas(o.near, f, ('Metal', '6b6f70'), pasos(0, f.width, .9), 21-H0, 32.4-H0, .045, .05)
        f.quad(BLANCO, 0, f.width, 32.4-H0, P, .03, o.mid)
        f.quad(BLANCO, 0, f.width, 18-H0, 21-H0, .03, o.mid)

# Shaft: 31 storeys of 3.49 m. u runs along the long faces, symmetrical.
TORRE = [(-121.61, -1199.56), (-129.11, -1197.33), (-138.9, -1212.56), (-133.17, -1218.14), (-134.37, -1220.03), (-91.32, -1247.31),
         (-90.27, -1245.67), (-82.78, -1248.76), (-73.31, -1234.02), (-79.62, -1227.45), (-78.48, -1225.68), (-121.05, -1198.69)]
PASO = (T-P)/31
pisos = [P+PASO*k for k in range(31)]
sur = o.cara(148, 50.4, TORRE)
BQ = 13.4
bloques = [corte(TORRE, sur, *r) for r in ((-12, BQ), (sur.width-BQ, 64))]
centro = corte(TORRE, sur, BQ, sur.width-BQ, -22.15, -3)
for ring in bloques:
    o.cuerpo(ring, P-1.2, WE, BLANCO, (148, 328), 0)
    o.cuerpo(ring, WE, T, AZUL, (), 1.1, '8a8c8c')
o.cuerpo(centro, P-1.2, TC, AZUL, (), 1.1, '8a8c8c')
for ring in bloques:
    for f in o.frentes(ring):
        W = f.width
        if W <= 10 and (mira(f, 148) or mira(f, 328)):
            f.quad(BLANCO, 0, W, P-1.2, WE)
        if W > 10 and (mira(f, 148) or mira(f, 328)):
            # Four white piers and three recessed window strips; all glass over WB.
            izq = Point(f.at(0, 0)[:2]).distance(Point(centro[0])) > 20
            s, r = W/13.4, .4
            tiras = [(2.05*s, 3.9*s), (5.85*s, 7.7*s), (9.65*s, 11.5*s)]
            f.wall(BLANCO, 0, W, P-1.2, WB, [(a, b, P, WB) for a, b in tiras], 0, r)
            f.quad(AZUL, 0, W, WB, WE, 0)
            for a, b in tiras:
                f.quad(AZUL, a, b, P, WB, -r)
                for y in pisos:
                    if y < WB-1:
                        f.quad(AZUL2, a, b, y, y+.95, -r+.03, o.mid)
                        banda(o.near, f, PERFIL, a, b, y+.95, y+1.03, -r, -r+.1, False)
                        f.quad(PERFIL, a, b, y-.05, y+.05, -r+.06, o.near)
                montantes(o.near, f, PERFIL, (a+.04, (a+b)/2, b-.04), P, WB, -r+.03, .07, .06)
                reflejos(o, f, TONOS, a+.08, b-.08, (b-a)/2, [y+1.04 for y in pisos if y < WB-PASO], PASO-1.1, -r+.014, .35)
            for a, b in zip([0]+[t[1] for t in tiras], [t[0] for t in tiras]+[W]):
                renglones(o.near, f, JUNTA, [y for y in pisos if P < y < WB], a+.05, b-.05, .012, .05)
            montantes(o.near, f, PERFIL, pasos(.05, W-.05, 1.9), WB, T, 0, .1, .07)
            reflejos(o, f, TONOS, .05, W-.05, 1.9, [y+.3 for y in pisos if y > WB-1], PASO-.6, .012, .3)
            travesanos(o.mid, f, AZUL2, [y for y in pisos if y > WB-1], 0, W, 0, .06, .55)
            banda(o.mid, f, MARCO, 0, W, T-.35, T, 0, .18)
        elif W > 12:
            # End face: white panels split by one glass strip that widens into the crown.
            hueco = (W*.47, W*.68) if mira(f, 58) else (W*.32, W*.53)
            f.quad(AZUL, *hueco, P, WE, .03, o.mid)
            montantes(o.near, f, BLANCO, (hueco[0]-.1, hueco[1]+.1), P, WE, 0, .22, .2)
            montantes(o.near, f, PERFIL, pasos(*hueco, 1.2, False), P, T, .03, .09, .06)
            for y in pisos:
                if y < WE:
                    f.quad(AZUL2, *hueco, y, y+.9, .045, o.mid)
                    renglones(o.near, f, JUNTA, (y,), .1, hueco[0]-.25, .012, .05)
                    renglones(o.near, f, JUNTA, (y,), hueco[1]+.25, W-.1, .012, .05)
            rayas(o.near, f, JUNTA, [u for u in pasos(0, W, 2.2, False) if not hueco[0]-.5 < u < hueco[1]+.5], P, WE, .014, .04)
        elif W > 5:
            # Chamfers with a stack of small windows and a low white service box.
            # Only the chamfers towards the south carry the windows.
            al_sur = f.n[1] > 0
            junto = (.5, 2) if mira(f, 103, .7) or mira(f, 283, .7) else (W-2, W-.5)
            for y in pisos:
                if y < WE-1 and not al_sur:
                    renglones(o.near, f, JUNTA, (y,), .1, W-.1, .012, .05)
            for y in pisos if al_sur else ():
                if y < WE-1:
                    f.quad(NOCHE, *junto, y+.95, y+2.5, .02, o.mid)
                    montantes(o.near, f, MARCO, (junto[0], sum(junto)/2, junto[1]), y+.95, y+2.5, .02, .07, .06)
                    banda(o.near, f, BLANCO, junto[0]-.05, junto[1]+.05, y+.85, y+.95, 0, .14)
                    renglones(o.near, f, JUNTA, (y,), .1, W-.1, .012, .05)
            rayas(o.near, f, JUNTA, pasos(3, W-.3, 2.3), P, WE, .014, .04)
            caja = (2.9, 6.6) if junto[0] < 1 else (W-6.6, W-2.9)
            f.box(BLANCO, *caja, P-1, 69-H0, .0, .9, o.mid)
            renglones(o.near, f, JUNTA, [y for y in pisos if y < 68-H0], caja[0]+.05, caja[1]-.05, .915, .05)
        elif W < 3.1:
            f.quad(NOCHE, 0, W, WE-6*PASO, T-.4, .02, o.mid)
            renglones(o.near, f, PERFIL, [y for y in pisos if y > WE-6*PASO], 0, W, .04, .1)
        if 3.1 <= W < 12 or (W >= 12 and not (mira(f, 148) or mira(f, 328))):
            montantes(o.near, f, PERFIL, pasos(.05, W-.05, 1.9), WE, T, 0, .1, .07)
            reflejos(o, f, TONOS, .05, W-.05, 1.9, [y+.3 for y in pisos if y > WE-1], PASO-.6, .012, .3)
            travesanos(o.mid, f, AZUL2, [y for y in pisos if y > WE-1], 0, W, 0, .06, .55)
            banda(o.mid, f, MARCO, 0, W, T-.35, T, 0, .18)
for f in o.frentes(centro):
    if f.width > 20:
        todos = [*pisos, T, T+PASO]
        us = pasos(.05, f.width-.05, 1.97)
        for y in todos:
            f.quad(AZUL2, 0, f.width, y, y+.9, .02, o.mid)
        montantes(o.near, f, PERFIL, us, P, TC, 0, .16, .07)
        travesanos(o.near, f, PERFIL, [y+.94 for y in todos], 0, f.width, .02, .07, .06)
        rayas(o.mid, f, ('Metal', 'c9d4da'), us[1:-1:2], P, 74-H0, .175, .12)
        reflejos(o, f, TONOS, .1, f.width-.1, 1.97, [y+.98 for y in todos], PASO-1.05, .012, .28)
        banda(o.mid, f, MARCO, 0, f.width, TC-.4, TC, 0, .2)
        banda(o.mid, f, CARBON, 0, f.width, P, P+.9, 0, .5)
# White fins where the blocks step out, and the roof plant.
for f in (sur, o.cara(328, 51, TORRE)):
    for u in (BQ, f.width-BQ):
        f.box(MARCO, u-.12, u+.12, P, T+.5, -3, .05, o.mid)
o.azotea(Front(o.core, o.near, sur.at(sur.width, 0, -12)[:2], sur.at(0, 0, -12)[:2], H0), TC-1.1, (19, 32, -4.5, 4.5, 3.4),
         ((21, 7, 1.1, 1.9),), ((28, 34, 6.5),), ((20, 0, TC+2.3, 5), (30, 1, TC+2.3, 3.5)), ('Concrete', 'd2d3d0'))
o.equipos(bloques[0], T-1.1, 5)
o.equipos(bloques[1], T-1.1, 5)

# Galeria Uno w283529482: stepped off-white tower on a blank parking base ----
# zg(u, v): u metres along the south edge from the west, v metres into the lot.
o = Obra('w283529482', 'Galería Uno')
H0 = o.floor
CAL, TOPO, CANTO = ('Concrete', 'e6e0d3'), ('Concrete', 'b3a796'), ('Concrete', 'd3ccbd')
MARCO_V, VERDE = ('Metal', 'cfd2cd'), ('Glass', '4f7472')
O0, E0 = min(o.ring, key=lambda p: dist(p, (-65.16, -1419.76))), min(o.ring, key=lambda p: dist(p, (-27.55, -1440.97)))
ga = Front(o.core, o.near, E0, O0, H0)
assert mira(ga, 149), ga.n
zg = lambda *pts: [ga.at(u, 0, -v)[:2] for u, v in pts]
PB, TG = 26.3-H0, 84.2-H0
NP = 17
PG = (TG-.9-PB)/NP
pg = [PB+PG*k for k in range(NP)]
o.cuerpo(o.ring, o.pie, PB, CAL, (), 1.0, '9b968b', units=7)
comba = [(11.9-1.3*(1-(2*k/10-1)**2)**.5, 12.2+9.3*k/10) for k in range(11)]
brazo = zg(*comba[::-1], (13.6, 12.2), (13.6, 9.6), (22.7, 9.6), (22.7, 21.5))
torre_g = zg((22.66, 5.06), (39.82, 5.06), (39.82, 28), (22.66, 28))
o.cuerpo(brazo, PB-1, TG, CAL, (), .9, '938e84', units=3)
o.cuerpo(torre_g, PB-1, TG+.6, CAL, (), .9, '938e84', units=4)


def frente(p, q):
    """Front between two (u, v) stations of Galeria Uno, left to right from outside."""
    a, b = zg(p, q)
    return Front(o.core, o.near, b, a, H0)


def con_repisa(f, u0, u1, d=0):
    """Window stack with the thin ledge of its air conditioner."""
    for y in pg:
        f.quad(HUECO, u0, u1, y+.95, y+2.35, d+.02, o.core)
        f.quad(TOPO, u0, u1, y+.35, y+.95, d+.02, o.mid)
        montantes(o.near, f, MARCO_V, (u0+.03, (u0+u1)/2, u1-.03), y+.95, y+2.35, d+.02, .06)
        renglones(o.near, f, MARCO_V, (y+.98, y+2.32), u0, u1, d+.09)
        banda(o.mid, f, CANTO, u0-.45, u1+.45, y+2.6, y+2.72, d, d+.6)
        banda(o.near, f, CANTO, u0-.2, u1+.2, y+.22, y+.34, d, d+.5)
        if scene.rng.random() < .5:
            f.box(('Metal', 'c3c5c0'), u0+.15, u0+.95, y+.35, y+.85, d+.02, d+.4, o.near)


def mirador(f, u0, u1, flecha, vanos, chica=None):
    """Bowed balcony: curved solid parapets in front of two windows a storey."""
    linea = arco(u0, u1, flecha, 10)
    for y in pg:
        losa(o.mid, f, CANTO, linea, y-.12, y+.95)
        for a, b in vanos:
            f.quad(scene.rng.choice((HUECO, HUECO, VERDE)), a, b, y+.05, y+2.45, .02, o.core)
            montantes(o.near, f, MARCO_V, (a+.03, (a+b)/2, b-.03), y+.05, y+2.45, .02, .06)
            renglones(o.near, f, MARCO_V, (y+2.42,), a, b, .09)
        if chica:
            ventanita(o, f, chica, y+1.9, .55, .6, 0, False, CANTO)
    losa(o.mid, f, CANTO, linea, pg[-1]+PG-.12, pg[-1]+PG+.9)


s_, n_ = frente((22.66, 5.06), (39.82, 5.06)), frente((39.82, 28), (22.66, 28))
for f in (s_, n_):
    W = f.width
    al_norte = f is n_
    chicas, bahia, repisa = ((1.35, 11.1), (2.6, 10.1), (13.7, 15.4)) if not al_norte else ((4.9, 15.6), (6.2, 13.4), (1.3, 2.9))
    a, b = bahia
    mirador(f, a, b, 1.15, ((a+.2, a+2.2), (b-2.4, b-.3)), (a+b)/2-.1)
    for u in chicas:
        for y in pg:
            ventanita(o, f, u, y+1.9, .55, .6, 0, False, CANTO)
    con_repisa(f, *repisa)
    if al_norte:
        for y in pg:
            f.quad(HUECO, .15, .7, y+.5, y+2.5, .02, o.mid)
            f.quad(MARCO_V, .1, .75, y+1.45, y+1.5, .05, o.near)
    renglones(o.near, f, JUNTA, [y-.06 for y in pg], .05, W-.05, .012, .03)
oe, es = frente((22.66, 9.6), (22.66, 5.06)), frente((39.82, 5.06), (39.82, 28))
con_repisa(oe, 1.35, 3.15)
# East face, hardly seen in the photos: one bowed balcony between window stacks.
mirador(es, 7.6, 15.3, 1.15, ((7.9, 10.1), (12.9, 15)), 11.5)
con_repisa(es, 1.8, 3.6)
con_repisa(es, 19.3, 21.1)
for y in pg:
    ventanita(o, es, 5.8, y+1.9, .55, .6, 0, False, CANTO)
    ventanita(o, es, 17.2, y+1.9, .55, .6, 0, False, CANTO)
# The notch: round drum balconies, a window slit and the narrow hooded stack.
ta = frente((13.6, 9.6), (22.66, 9.6))
for y in [*pg, pg[-1]+PG]:
    losa(o.mid, ta, CANTO, arco(.7, 6.2, 2.1, 12), y-.15, y+1.15)
for y in pg:
    ta.quad(HUECO, 1.5, 5.4, y+.05, y+2.45, .02, o.core)
    montantes(o.near, ta, MARCO_V, (1.5, 2.8, 4.1, 5.4), y+.05, y+2.45, .02, .06)
    ventanita(o, ta, 7, y+1.9, .55, .6, 0, False, CANTO)
    ta.quad(HUECO, 7.75, 8.6, y+.5, y+2.5, .02, o.mid)
    renglones(o.near, ta, MARCO_V, (y+.5, y+1.5, y+2.5), 7.7, 8.65, .06, .07)
con_repisa(frente((13.6, 12.2), (13.6, 9.6)), .75, 1.85)
frente((11.9, 12.2), (13.6, 12.2)).quad(TOPO, 0, 1.69, PB, TG-1.2, .02, o.mid)
# Curved west end: pairs of tiny windows and one balcony cut into the wall.
for k, ((u, v), (w, z)) in enumerate(zip(comba[1:], comba[:-1])):
    f = frente((u, v), (w, z))
    if k in (0, 1):
        f.quad(TOPO, 0, f.width, PB, TG-1.2, .02, o.mid)
    for y in pg:
        if k in (7, 9):
            ventanita(o, f, f.width/2, y+1.9, .55, .6, 0, False, CANTO)
        if k in (2, 3, 4):
            f.quad(('Concrete', 'a79c8b'), 0, f.width, y+.05, y+2.75, .02, o.mid)
            if k > 2:
                f.quad(VERDE if (round(y)+k) % 3 else HUECO, .06, f.width-.06, y+.1, y+2.35, .035, o.mid)
                montantes(o.near, f, MARCO_V, (.06, f.width-.06), y+.1, y+2.35, .035, .05)
oc = frente((11.2, 17.3), (11.2, 13.4))
for y in pg:
    losa(o.mid, oc, CANTO, arco(0, 3.9, 1.35, 8), y-.12, y+.9)
nb = frente((22.66, 21.5), (11.9, 21.5))
con_repisa(nb, 3.6, 5.3)
nb.quad(TOPO, .05, .7, PB, TG-1.2, .02, o.mid)
for y in pg:
    nb.quad(HUECO, .95, 1.6, y+.4, y+2.5, .02, o.mid)
    nb.quad(('Concrete', '9d8f93'), .95, 1.6, y-.35, y+.4, .02, o.near)
    renglones(o.near, nb, MARCO_V, (y+.4, y+1.45, y+2.5), .9, 1.65, .05, .06)
nm = frente((22.66, 28), (22.66, 21.5))
nm.quad(TOPO, 4.8, 6.4, PB, TG-1.2, .02, o.mid)
# Small penthouse with red tile, seen behind the parapet.
caseta = zg((25, 9), (34, 9), (34, 19), (25, 19))
prisma(o.core, CAL, caseta, H0+TG-.6, H0+TG+2.6)
tejas(o, caseta, TG+2.6, 1.3, ('Concrete', '9a4a35'), .5, .6)
o.cuerpos.append((Polygon(caseta), TG-1, TG+4))
o.azotea(s_, TG-.3, (3.2, 7.5, -20.5, -16, 2.6), ((12.5, -20, 1, 1.7),), (), ((5, -18, TG+2.2, 4.5),), CAL)
# Parking base: joints, louvre strips and the vehicle doors towards the street (estimated).
for f in o.frentes():
    renglones(o.near, f, CANTO, (3.4, 6.8, 10.2), .05, f.width-.05, .015, .08)
    banda(o.near, f, CANTO, 0, f.width, PB-.3, PB, 0, .15)
    rayas(o.near, f, CANTO, pasos(0, f.width, 5.4, False), .1, PB-.3, .014, .05)
fe = o.cara(59)
banda(o.mid, fe, CANTO, 2.6, 15.4, 3.5, 3.75, 0, 1.3)
for a, b, t in ((3, 8.4, 3), (9.6, 15, 3), (18.4, 21.4, 2.7), (23.2, 28.8, 2.9)):
    fe.quad(('Metal', '4a4f50'), a, b, 0, t, .03, o.mid)
    montantes(o.near, fe, CANTO, (a-.1, b+.1), 0, t+.15, 0, .15, .2)
    if b-a > 5.3:
        renglones(o.near, fe, ('Metal', '6c7273'), [.25*k for k in range(1, 12)], a+.02, b-.02, .05, .04)
    else:
        rayas(o.near, fe, ALUMINIO, pasos(a+.05, b-.05, 1.1), 0, t, .05, .07)

# Hotel w300879339: cream classical tower on a scored grey podium -----------
o = Obra('w300879339', 'Hotel clásico')
H0 = o.floor
CREMA, GRIS, BASE = ('Concrete', 'e8dfca'), ('Concrete', 'cdc4b4'), ('Concrete', 'aaa59b')
MOLDURA, REJA, TEJA = ('Concrete', 'f0e9d8'), ('Metal', '55626c'), ('Concrete', 'b5603f')
PC, C1, C2, TA = 33.4-H0, 60.6-H0, 79.3-H0, 108.1-H0
W0, S0, E1, N0 = ((-571.19, -1209.38), (-547.43, -1183.05), (-530.39, -1198.09), (-554.15, -1224.57))
nivel = [75.6-H0+3.75*k for k in range(-11, 9)]
nivel = [y for y in nivel if y > PC+.3]
# Podium outline is the map; the tower over it keeps the same walls.
o.cuerpo(o.ring, o.pie, PC-4.4, BASE, (), 0)
o.cuerpo(o.ring, PC-4.4, C1, GRIS, (), 0)
o.cuerpo(o.ring, C1, TA, CREMA, (), .5, '9a948a', units=3)
sw, se, ne, nw = (o.cara(b) for b in (222, 139, 42, 319))


def francesa(f, u, y, w=1.6, arqueada=False):
    """French window with a moulded surround and its balcony."""
    f.quad(('Glass', '3c5055'), u-w/2, u+w/2, y+.08, y+2.3, .03, o.core)
    montantes(o.near, f, MOLDURA, (u-w/2-.06, u+w/2+.06), y, y+2.42, .0, .1, .14)
    banda(o.near, f, MOLDURA, u-w/2-.13, u+w/2+.13, y+2.3, y+2.44, 0, .13)
    montantes(o.near, f, MARCO, (u,), y+.08, y+2.3, .02, .05, .08)
    renglones(o.near, f, MARCO, (y+1.75,), u-w/2, u+w/2, .065)
    if arqueada:
        losa(o.mid, f, MOLDURA, arco(u-w/2-.3, u+w/2+.3, .75, 6), y-.25, y)
        losa(o.near, f, REJA, arco(u-w/2-.25, u+w/2+.25, .68, 6), y+.9, y+.97)
        for a, d in arco(u-w/2-.25, u+w/2+.25, .68, 10)[1:-1]:
            f.quad(REJA, a-.02, a+.02, y, y+.9, d, o.near)
        # Shallow arched hood over the window.
        for (a, d), (b, e) in zip(arco(u-w/2-.25, u+w/2+.25, .5, 6), arco(u-w/2-.25, u+w/2+.25, .5, 6)[1:]):
            f.shape(MOLDURA, [(a, y+2.5), (a, y+2.5+d), (b, y+2.5+e), (b, y+2.5)], .1, o.mid) if d+e > .6 else None
    else:
        balconcillo(o, f, u-w/2-.3, u+w/2+.3, y, MOLDURA, REJA)


def cornisa(f, y, alto=.7, vuelo=.45, u0=None, u1=None):
    a, b = -vuelo if u0 is None else u0, f.width+vuelo if u1 is None else u1
    banda(o.mid, f, MOLDURA, a, b, y-alto*.45, y, 0, vuelo)
    banda(o.near, f, MOLDURA, a+vuelo*.5, b-vuelo*.5, y-alto, y-alto*.45, 0, vuelo*.55)


SW_U = (2.9, 7.7, 14.5, 17.75, 21, 27.8, 32.6)
for f in (sw, se, ne, nw):
    cornisa(f, C1+.35, .7, .5)
    cornisa(f, C2+.3, .6, .38)
    renglones(o.near, f, ('Concrete', 'b0aa9d'), [PC+1.2+2.5*k for k in range(10)], .05, f.width-.05, .012, .04)
# Street face: two bays, a framed centre with three bays, two bays.
for u in (11.2, 24.3):
    sw.box(('Concrete', 'cbbfa6'), u-.55, u+.55, PC, TA-.3, .0, .45, o.core)
for y in nivel:
    for i, u in enumerate(SW_U):
        centro_ = 2 <= i <= 4
        alto = y > TA-4.5
        if alto and not centro_:
            continue
        francesa(sw, u, y, 1.7, y > TA-(17 if centro_ else 12))
    if y > TA-17:
        banda(o.mid, sw, MOLDURA, 11.8, 23.7, y-.38, y-.25, 0, .5)
# Open loggias in the top corners and the raised gable of the centre.
for a, b in ((.7, 9.8), (sw.width-9.8, sw.width-.7)):
    sw.quad(NEGRO, a, b, TA-3, TA-.9, .03, o.mid)
    montantes(o.mid, sw, CREMA, pasos(a, b, 3), TA-3, TA-.9, 0, .3, .5)
    banda(o.mid, sw, MOLDURA, a-.4, b+.4, TA-3.25, TA-3, 0, .35)
g0, g1, gd = 6.6, sw.width-6.6, -7.5
perfil_g = [(g0, TA-.5), (g0, TA+4.6), (g0+3.5, TA+5.2), (g0+7, TA+7.2), ((g0+g1)/2, TA+9), (g1-7, TA+7.2), (g1-3.5, TA+5.2), (g1, TA+4.6), (g1, TA-.5)]
sw.shape(CREMA, perfil_g, .04)
o.core.face(CREMA, *[sw.at(u, y, gd) for u, y in reversed(perfil_g)])
for (u, y), (v, z) in zip(perfil_g[1:-1], perfil_g[2:-1]):
    o.core.face(TEJA, *[sw.at(a, b, d) for a, b, d in ((u, y, gd-.6), (v, z, gd-.6), (v, z, 1.0), (u, y, 1.0))])
    o.mid.face(MOLDURA, sw.at(u, y-.45, 1), sw.at(u, y, 1), sw.at(v, z, 1), sw.at(v, z-.45, 1))
    o.mid.face(MOLDURA, *[sw.at(a, b, d) for a, b, d in ((u, y-.45, 1), (v, z-.45, 1), (v, z-.45, .0), (u, y-.45, .0))])
for u, izq in ((g0, True), (g1, False)):
    lado(o.core, sw, CREMA, u, TA-.5, TA+4.6, gd, .04, izq)
for y in (TA+.4, TA+3.2):
    for c, e, g, h in ((11.8, 23.7, y, y+.12), (11.8, 23.7, y+2.2, y+2.32), (11.8, 11.92, y+.12, y+2.2), (23.58, 23.7, y+.12, y+2.2)):
        sw.quad(MOLDURA, c, e, g, h, .07, o.near)
for u in SW_U[2:5]:
    francesa(sw, u, TA+.55, 1.5)
# The lower north corner of the tower steps out.
ala = Front(o.core, o.near, nw.at(7.4, 0, .3)[:2], nw.at(0, 0, .3)[:2], H0)
# North-west and south-east faces: French windows at the edges, small ones inside.
for f, grandes, chicas, corte_ in ((nw, (2.8, 5.5, 18.6), (9.6, 13.9), 7.4), (se, (3.9, 8.9, 17.9), (), 0)):
    for y in nivel:
        for u in grandes:
            if f is se and u < 5 and y > TA-4:
                continue
            if y > C1+.5:
                francesa(f, u, y, 1.5)
            elif f is nw and u < corte_:
                francesa(ala, u, y, 1.7)
        for u in chicas:
            if y > C1-1:
                ventanita(o, f, u, y+1.35, .8, 1.25, 0, True, MOLDURA)
    if corte_:
        f.box(GRIS, 0, corte_, PC, C1-.35, 0, .3, o.mid)
    if f is se:
        f.quad(NEGRO, .6, 4.8, TA-2.4, TA-.9, .03, o.mid)
# North-east wall is blank, with one slit in the stair tower.
ne.box(CREMA, 15.5, 27.6, TA-.5, TA+5.2, -6.5, -.02, o.core)
losa_t = rect(ne, 14.9, 28.2, -7.1, .6)
prisma(o.mid, MOLDURA, losa_t, H0+TA+5.2, H0+TA+5.6)
tejas(o, rect(ne, 15.5, 27.6, -6.5, 0), TA+5.8, 1.6, TEJA, .5, .6)
ne.quad(('Concrete', '9f9788'), 25.3, 25.95, C2+1, TA+4.4, .02, o.mid)
renglones(o.near, ne, ('Concrete', 'd6ccb6'), [y for y in nivel if y > C1], .1, ne.width-.1, .012, .04)
# Eaves with a white soffit and a low tile slope around the flat roof.
AL = 1.5
for f, a, b in ((se, -.2, se.width+AL), (nw, -AL, nw.width+.2), (ne, 28.6, ne.width+AL), (ne, -AL, 14.5), (sw, -AL, g0-.1), (sw, g1+.1, sw.width+AL)):
    alto = f in (se, nw)
    d1, t = (AL, 3.1) if alto else (.7, .4)
    y = TA
    pts = [(u, d) for u, d in ((a, -.05), (b, -.05), (b, d1), (a, d1))]
    o.mid.face(MOLDURA, *[f.at(u, y, d) for u, d in reversed(pts)])
    f.quad(MOLDURA, a, b, y, y+.4, d1, o.mid)
    lado(o.mid, f, MOLDURA, a, y, y+.4, -.05, d1)
    lado(o.mid, f, MOLDURA, b, y, y+.4, -.05, d1, False)
    if alto:
        o.core.face(TEJA, f.at(b, y+.4, d1), f.at(a, y+.4, d1), f.at(a+2.5, y+t, -3.5), f.at(b-2.5, y+t, -3.5))
        o.core.face(CREMA, f.at(a+2.5, y-.5, -3.5), f.at(b-2.5, y-.5, -3.5), f.at(b-2.5, y+t, -3.5), f.at(a+2.5, y+t, -3.5))
        for u, v, w in ((a, a+2.5, True), (b, b-2.5, False)):
            tri = [f.at(u, y+.4, d1), f.at(u, y+.4, -3.5), f.at(v, y+t, -3.5)]
            o.core.face(CREMA, *(tri if w else tri[::-1]))
        for u in pasos(a+3, b-3, .8):
            o.near.face(('Concrete', '964b30'), f.at(u+.06, y+.45, d1), f.at(u-.06, y+.45, d1), f.at(u-.06, y+t+.05, -3.5), f.at(u+.06, y+t+.05, -3.5))
    else:
        techo(o.mid, f, MOLDURA, a, b, -.05, d1, y+.4, True)
o.azotea(ne, TA-.5, (4.5, 11.5, -13, -7.5, 3), ((2.6, -6, 1, 1.9), (13, -14.5, 1, 1.9)), ((5, 12, -16.5),), ((7, -10, TA+2.5, 4),), CREMA)
# Podium on the street: scored joints, crossed square windows, two garage doors,
# a terrace with glass rail and the cream portal under a dark awning.
renglones(o.near, sw, ('Concrete', '837e75'), [.65+.62*k for k in range(27)], .05, sw.width-.05, .014, .05)
for h in (24.8, 21.4, 17.9):
    for u in (2.7, 6.8, 9.8, 13.5, 24.4, 28.3, 33):
        if 11 < u < 23 and h < 23:
            continue
        ventanita(o, sw, u, h-H0, .6, .6, 0, True, ('Concrete', '8d887e'))
for a, b in ((.8, 4.65), (5.35, 9.5)):
    sw.quad(('Metal', '1c1e1f'), a, b, 0, 3, .03, o.mid)
    montantes(o.near, sw, BASE, (a-.12, b+.12), 0, 3.2, 0, .2, .24)
    banda(o.near, sw, BASE, a-.24, b+.24, 3, 3.3, 0, .2)
sw.box(CREMA, 11.3, 23, o.pie, 11, 0, .45, o.mid)
sw.box(('Concrete', 'd3c8b0'), 12.8, 21.5, .0, 9.7, .45, .5, o.mid)
for k in range(14):
    for a, b in ((11.3, 12.8), (21.5, 23)):
        banda(o.near, sw, ('Concrete', 'd9cfb9'), a+.04, b-.04, .05+.75*k, .72+.75*k, .45, .53, True)
banda(o.near, sw, CREMA, 11.1, 23.2, 11, 11.35, 0, .75)
rayas(o.near, sw, ('Concrete', 'b9ae98'), pasos(12.8, 21.5, 1.1), 9.72, 10.98, .465, .04)
sw.wedge(('Metal', '2f3133'), 12.3, 30.5, 3.9, 3.2, .5, 3.0, .12, o.mid)
for u in pasos(12.5, 30.3, 3.5):
    o.near.tube(NEGRO, [sw.at(u, 6.6, .5), sw.at(u, 3.45, 2.7)], .03, 4)
sw.quad(NOCHE, 14, 20.8, .05, 3.1, .52, o.mid)
montantes(o.near, sw, MARCO, pasos(14, 20.8, 1.13), .05, 3.1, .52, .07, .07)
for u in (25, 27.6, 30.2, 32.8):
    sw.quad(NOCHE, u-.8, u+.8, .5, 3, .03, o.mid)
    montantes(o.near, sw, MOLDURA, (u-.85, u, u+.85), .5, 3, .03, .08, .1)
    renglones(o.near, sw, MOLDURA, (.5, 1.75, 3), u-.85, u+.85, .1, .08)
for u in (14.2, 16.4, 18.6, 20.6):
    o.near.tube(ALUMINIO, [sw.at(u, 6.4, .5), sw.at(u, 8.3, 2)], .035, 5)
RT = 29-H0
sw.quad(NOCHE, 7, 31.5, RT+1, PC-.5, .03, o.mid)
montantes(o.near, sw, CREMA, pasos(7, 31.5, 3.5), RT+1, PC-.5, .03, .15, .3)
banda(o.mid, sw, MOLDURA, 6.5, 32, RT-.9, RT, 0, 1.7)
banda(o.near, sw, MOLDURA, 6.3, 32.2, RT-.3, RT, 1.7, 1.9)
banda(o.mid, sw, MOLDURA, 6.5, 32, PC-.5, PC+.1, 0, 1.2)
sw.quad(('Glass', '7f9aa0'), 6.6, 31.9, RT, RT+1.05, 1.62, o.mid)
montantes(o.near, sw, ALUMINIO, pasos(6.6, 31.9, 1.6), RT, RT+1.1, 1.62, .04, .04)
sw.quad(('Glass', '6d8489'), .6, 6, RT+1.3, RT+3.4, .03, o.mid)
montantes(o.near, sw, NEGRO, pasos(.6, 6, 1.35), RT+1.3, RT+3.4, .03, .06, .06)
banda(o.mid, sw, NEGRO, .2, 6.3, RT+3.5, RT+3.75, 0, .9)
banda(o.near, nw, MOLDURA, 0, nw.width, RT-.5, RT, 0, .3)

# Torre VIP w1580822605: white office tower with bronze window bays ----------
o = Obra('w1580822605', 'Torre VIP')
H0 = o.floor
CALV, DURAZNO, BRONCE = ('Concrete', 'f0eee8'), ('Concrete', 'dcb98a'), ('Glass', '3d3630')
MB, PARDO, TIERRA = ('Metal', '6b5a49'), ('Concrete', '8a6e58'), ('Concrete', 'b79576')
CORTINAS = (('Glass', 'a8925f'), ('Glass', '8c7a58'), ('Glass', '55483a'), ('Glass', '4a3a32'), ('Glass', '2e2b29'))
V = [(-371.57, -1205.5), (-368.57, -1210.74), (-365.82, -1210.9), (-363.4, -1215.89), (-366.34, -1220.85),
     (-373.83, -1220.47), (-375.17, -1218.04), (-382.17, -1217.66), (-386.82, -1209.79), (-384.05, -1204.84)]
BV, TV, PV = 20.2-H0, 45.7-H0, 2.5
pv = [BV+PV*k for k in range(10)]
planta = Polygon(o.ring)
GIRO = Polygon(V).exterior.is_ccw
# Two base levels, except where the photo shows an open porch on the street side.
LB = 17.6-H0
porche = Polygon([(-365, -1202.6), (-365.5, -1210.9), (-370.6, -1210.9), (-370.6, -1202.6)])
bajo = ccw(max(polygons(planta.difference(porche)), key=lambda g: g.area).exterior.coords)
o.cuerpo(bajo, o.pie, LB, CALV, (), .7, '9d9a92', units=5)
o.cuerpo(V, LB-.8, TV, CALV, (), .6, '96938b')


caras = [Front(o.core, o.near, *((V[k], V[(k+1) % 10]) if GIRO else (V[(k+1) % 10], V[k])), H0) for k in range(10)]


def ventanal(f, u0, u1, y0, y1, cols, d=.03, medio=True, vidrio=None):
    """Bronze window with a slab line, frames and a few drawn curtains."""
    w = (u1-u0)/cols
    f.quad(vidrio or BRONCE, u0, u1, y0, y1, d, o.core)
    for k in range(cols):
        if scene.rng.random() < .55:
            f.quad(scene.rng.choice(CORTINAS), u0+k*w, u0+(k+1)*w, y0, y1, d+.012, o.near)
    montantes(o.near, f, MB, [u0+.03, *pasos(u0, u1, w, False), u1-.03], y0, y1, d+.01, .06, .06)
    if medio:
        renglones(o.near, f, MB, ((y0+y1)/2,), u0, u1, d+.06, .06)


# East corner bays: the whole face is glass between white slab edges.
f = caras[2]
for y in pv:
    ventanal(f, .12, f.width-.12, y+.12, y+PV-.1, 4)
    banda(o.mid, f, CALV, 0, f.width, y-.1, y+.12, 0, .12)
f = caras[3]
for y in pv:
    ventanal(f, .5, f.width-.9, y+.75, y+PV-.1, 3, .03, False)
    banda(o.mid, f, CALV, .3, f.width-.6, y+.55, y+.75, 0, .14)
# South-east: white wall and a stack with peach sills.
f = caras[0]
for y in pv:
    f.quad(DURAZNO, 3.05, 5.55, y-.05, y+1.1, .1, o.mid)
    lado(o.mid, f, DURAZNO, 3.05, y-.05, y+1.1, 0, .1)
    ventanal(f, 3.05, 5.55, y+1.1, y+PV-.15, 3, .03, False)
    banda(o.mid, f, CALV, 2.95, 5.65, y+1.06, y+1.14, 0, .16)
    banda(o.mid, f, CALV, 2.95, 5.65, y+PV-.15, y+PV-.05, 0, .16)
# South: bronze grid that turns the corner, dark windows, and the tall stair fin.
f, g = caras[9], caras[8]
for h, a, b, n in ((f, .1, 3.95, 3), (g, .3, 5.2, 4)):
    for y in pv:
        ventanal(h, a, b, y+.06, y+PV-.06, n, vidrio=('Glass', '45474a'))
        h.quad(MB, a, b, y-.06, y+.06, .06, o.mid)
for y in pv:
    ventanal(f, 4.75, 7.75, y+.5, y+PV-.1, 2, .03, False)
    banda(o.mid, f, CALV, 4.6, 7.8, y+.3, y+.5, 0, .2)
    f.quad(HUECO, 10.85, 11.95, y+.7, y+PV-.3, .02, o.mid)
    montantes(o.near, f, MARCO, (10.85, 11.4, 11.95), y+.7, y+PV-.3, .02, .06, .05)
f.box(CALV, 7.85, 10.6, LB-.5, 48.1-H0, -2.6, .55, o.core, True)
renglones(o.near, f, JUNTA, pv, 7.9, 10.55, .565, .04)
# North: wide bays with peach bands, a rounded white pier, and a pair of window stacks.
f = caras[4]
for y in pv:
    f.quad(DURAZNO, .45, 5.05, y-.15, y+.95, .32, o.mid)
    banda(o.mid, f, CALV, .35, 5.15, y+.95, y+1.03, 0, .4)
    lado(o.mid, f, DURAZNO, .45, y-.15, y+.95, 0, .32)
    lado(o.mid, f, DURAZNO, 5.05, y-.15, y+.95, 0, .32, False)
    techo(o.mid, f, DURAZNO, .45, 5.05, 0, .32, y-.15)
    ventanal(f, .6, 4.9, y+1.03, y+PV-.15, 4, .03, False)
cinta(o.mid, f, CALV, [(5.15, .02), (5.4, .5), (6, .72), (6.7, .6), (7.2, .3), (7.45, .02)], LB-.6, TV)
o.mid.face(CALV, *[f.at(u, TV, d) for u, d in ((7.45, .02), (7.2, .3), (6.7, .6), (6, .72), (5.4, .5), (5.15, .02))])
f = caras[6]
for y in pv:
    for a, b, n in ((.05, 1.35, 1), (1.6, 4.35, 2)):
        ventanal(f, a, b, y+.35, y+PV-.1, n, .03, True)
    banda(o.mid, f, CALV, 0, 4.5, y+.1, y+.35, 0, .35)
    for u in (.2, 1.8):
        if scene.rng.random() < .6:
            f.box(('Metal', 'c9cbc6'), u, u+.85, y+.36, y+.95, .05, .42, o.near)
f.box(CALV, 1.36, 1.59, LB, TV, 0, .3, o.mid)
f = caras[7]
for y in pv:
    f.quad(DURAZNO, 2.3, 6, y-.05, y+.95, .06, o.mid)
    ventanal(f, 2.3, 6, y+.95, y+PV-.15, 3, .03, False)
for k in range(10):
    f = caras[k]
    banda(o.mid, f, CALV, 0, f.width, TV-.7, TV, 0, .1)
    renglones(o.near, f, JUNTA, [y-.01 for y in pv], .05, f.width-.05, .012, .03)
# Brown machine room, round at its west end, with a dark strip and a field of antennas.
f = caras[4]
pent = zona(f, (1.3, -2.2), (1.3, -9.5), (9.5, -9.5), (11, -8.6), (11.6, -7), (11.6, -4.8), (11, -3.2), (9.5, -2.2))
prisma(o.core, PARDO, pent, H0+TV-.6, 48.6)
prisma(o.mid, ('Concrete', '6f5847'), Polygon(pent).buffer(.18, join_style='mitre').exterior.coords, 48.6, 48.9)
f.quad(NOCHE, 1.6, 7, TV-.1, 46.9-H0, -2.17, o.mid)
montantes(o.near, f, MB, pasos(1.6, 7, 1.35), TV-.1, 46.9-H0, -2.17, .06, .06)
o.cuerpos.append((Polygon(pent), TV-1, 49-H0))
for k in range(17):
    u, d, t = 1.8+9*(k*.755 % 1), -8.9+6*(k*.57 % 1), 1.6+(k*1.9) % 2.7
    p = f.at(u, 0, d)[:2]
    if Polygon(pent).buffer(-.3).contains(Point(p)):
        o.near.post(('Metal', '8d9294'), p, p, 48.6, 48.6+t, .05, .03, 5)
        if k % 2:
            o.near.bar(('Metal', 'd5d7d3'), p, f.a, .28, .16, 48.4+t*.5, 48.5+t)
p = f.at(3, 0, -4)[:2]
o.core.post(('Metal', '8d9294'), p, p, 48.6, 53, .1, .06, 5)
# Street base: raking bronze window on a tan frame over the porch, one square column.
ca = Front(o.core, o.near, (-365.82, -1210.9), (-365.4, -1203.07), H0)
hy = lambda h: h-H0
perfil(o.core, CALV, ca, 0, ca.width, [(-5.2, hy(16.6)), (1.0, hy(16.6)), (1.0, hy(17.9)), (-.2, hy(20.2)), (-5.2, hy(20.9))])
o.mid.face(BRONCE, ca.at(6.9, hy(18), 1.03), ca.at(.35, hy(18), 1.03), ca.at(.35, hy(20), .02), ca.at(6.9, hy(20), .02))
for u in pasos(.4, 6.85, 1.62):
    o.near.face(MB, ca.at(u+.05, hy(18), 1.07), ca.at(u-.05, hy(18), 1.07), ca.at(u-.05, hy(20), .06), ca.at(u+.05, hy(20), .06))
for k, u in enumerate(pasos(.4, 6.85, 1.62)[:-1]):
    o.near.face(('Glass', 'a8946a'), ca.at(u+1.52, hy(18.35), .89), ca.at(u+.1, hy(18.35), .89), ca.at(u+.1, hy(19.9), .11), ca.at(u+1.52, hy(19.9), .11))
banda(o.mid, ca, TIERRA, -.25, 7.55, hy(16.3), hy(16.62), .6, 1.3)
techo(o.mid, ca, ('Concrete', 'd9c0a4'), .1, 7.5, -5, .62, hy(16.32))
banda(o.mid, ca, TIERRA, -.25, 7.55, hy(17.65), hy(17.95), .9, 1.3)
ca.quad(('Glass', '2a2622'), .1, 7.2, hy(16.62), hy(17.65), 1.06, o.mid)
for u in (-.25, 7.25):
    ca.box(TIERRA, u, u+.3, hy(16.62), hy(17.65), .9, 1.3, o.mid, True)
ca.box(TIERRA, 2.9, 3.5, o.pie, hy(16.3), .2, .8, o.mid, True)
ca.box(CALV, -.2, .15, o.pie, hy(16.3), -5, .8, o.mid, True)
ca.box(TIERRA, -.25, .2, o.pie, hy(16.3), .8, 1.25, o.mid, True)
for u in (1.4, 4.4, 5.9):
    p = ca.at(u, 0, -1.2)[:2]
    o.near.post(('Glass', 'ffe2ae'), p, p, 16.25, 16.29, .13, .13, 8)
# Porch back wall with a garage door, tan parapet with dark coping down to the street.
atras = Front(o.core, o.near, (-370.6, -1210.9), (-370.6, -1202.95), H0)
assert atras.n[0] > 0 and ca.n[0] > 0 and caras[0].n[0] > 0
atras.quad(('Concrete', 'cdb79f'), 0, atras.width, 0, hy(16.3), .03, o.mid)
atras.quad(('Metal', '8d6c55'), .8, 3.6, 0, 2.3, .05, o.mid)
renglones(o.near, atras, ('Metal', '6f5543'), (.45, .9, 1.35, 1.8), .8, 3.6, .07, .05)
atras.quad(NEGRO, 4.4, 5.4, .3, 2.5, .05, o.mid)
atras.quad(NOCHE, 5.9, 7.4, .9, 2.4, .05, o.mid)
pts = [(3.2, o.pie), (3.2, 2.2), (7.4, .7), (7.4, o.pie)]
ca.shape(TIERRA, pts, 1.15, o.mid)
o.mid.face(TIERRA, *[ca.at(u, v, .85) for u, v in reversed(pts)])
o.mid.face(NEGRO, *[ca.at(u, v, d) for u, v, d in ((3.2, 2.22, .78), (7.4, .72, .78), (7.4, .72, 1.22), (3.2, 2.22, 1.22))])
lado(o.mid, ca, TIERRA, 7.4, o.pie, .7, .85, 1.15, False)
ca.box(TIERRA, .2, 3.2, o.pie, 2.2, .85, 1.15, o.mid, True)
techo(o.mid, ca, ('Concrete', 'a79c8c'), .2, 7.3, -4.95, .85, 1.25, True)
for k in range(6):
    ca.box(('Concrete', 'c9c2b4'), 3.3+.66*k, 3.96+.66*k, o.pie, 1.2-.19*k, -1.2, .84, o.near)
# Dark tiled strip and a service door under the porch deck.
ca.quad(NEGRO, .25, .95, 0, 2.15, 1.17, o.mid)
ca.quad(('Metal', 'a4745a'), 1.05, 2.5, 0, 1.95, 1.17, o.mid)
rayas(o.near, ca, ('Metal', '7d5743'), (1.08, 1.78, 2.47), 0, 1.95, 1.185, .05)
renglones(o.near, ca, ('Metal', '4a4c4d'), (.45, .9, 1.35, 1.8), .25, .95, 1.185, .03)
ca.box(NEGRO, .1, 3.3, 2.2, 2.32, .78, 1.22, o.mid, True)
# Glazed entrance under the corner bay, and the low wing to the north.
f = caras[2]
for a, b, y, z, c in ((.1, 2.4, hy(16), hy(18.5), BRONCE), (.1, 5.3, hy(15), hy(15.9), NOCHE), (.3, 2.9, .5, hy(14.6), NOCHE), (3.2, 5.2, .5, hy(14.6), NOCHE)):
    f.quad(c, a, b, y, z, .03, o.mid)
    montantes(o.near, f, MARCO, pasos(a, b, 1.1), y, z, .03, .07, .07)
banda(o.mid, f, CALV, -.05, f.width, hy(14.65), hy(14.95), 0, 1.0)
f.box(('Concrete', 'd7d3c8'), .1, 5.2, o.pie, .32, 0, 1.0, o.mid)
f.box(('Concrete', 'd7d3c8'), .1, 5.2, o.pie, .16, 1.0, 1.35, o.mid)
for f in o.frentes(bajo):
    if f.n[0] > .9 and f.at(f.width/2, 0)[1] < -1219 and f.width > 2:
        f.quad(BRONCE, .3, f.width-.3, 2.9, LB-1, .03, o.mid)
        montantes(o.near, f, MB, pasos(.3, f.width-.3, .9), 2.9, LB-1, .03, .07, .07)
    elif f.width > 9:
        f.quad(BRONCE, 1.2, f.width-1.2, 3.1, 4.5, .03, o.mid)
        montantes(o.near, f, MB, pasos(1.2, f.width-1.2, 1.8), 3.1, 4.5, .03, .07, .07)
        banda(o.near, f, CALV, 1, f.width-1, 2.95, 3.1, 0, .18)
        for u in pasos(2.5, f.width-2.5, 5.5):
            f.quad(('Metal', '5c6264'), u-1, u+1, 0, 2.3, .03, o.mid)
for u, d, high, rr in ((2.2, 2.9, 3.6, 1.7), (4.4, 2.6, 4.4, 1.9), (6.4, 1.6, 2.6, 1.4)):
    p = caras[2].at(u, 0, d)[:2]
    palma(o, p, scene.walk_y(*p)-.1, high, rr)
for u in (1.2, 5.6):
    palma(o, ca.at(u, 0, -2.8)[:2], 20.3, 1.5, 1.2)
p = ca.at(8, 0, 1.3)[:2]
o.near.post(NEGRO, p, p, H0+o.pie, H0+2.1, .05, .05, 6)
o.near.post(('Glass', 'f6efdd'), p, p, H0+2.1, H0+2.55, .2, .2, 8)

# Roof plant of every building goes last, once all volumes are known --------
for o in obras:
    for ring, y, n in o.pendientes:
        o.equipos(ring, y, n)
scene.build('Cuatro torres junto a Calle 50: dos hoteles, Galería Uno y Torre VIP', limit=130000, far_limit=7000)
