# SPDX-License-Identifier: GPL-3.0-or-later
"""Punta Paitilla - Siete torres del lado oeste.

Mapped: the seven outlines and the storey tags come from OpenStreetMap. None has
a mapped height. Measured on open Mapillary captures: window rows, bay order and
bay widths, storey pitch and the levels of slabs, bands, crowns and canopies.
Each camera was fitted to mapped corners and to rows seen from several places.
Roof heights are about 4 % uncertain for w342631438, w385055671, w342631448 and
Crillon, 5 % for w342631451 and Maresias, 8 % for Regent. Maresias stands at
88.5 m, as the one photo of its top shows it against Crillon; rows seen from the
street give 80 m. Regent follows the street rows, 3.1 m per storey; the photo of
its back reads 3.4 m or more with the north front on its mapped line, where it
stands. Estimated: depth of recesses, colours in shade, the storeys hidden
between the seen rows, roof boxes, how far the railed terrace of Maresias runs
west, and which balconies above the seen rows are glazed. Plan changes against
the map, all from photos: the podium of Crillon is 2.4 m wider at both ends; the
south wall of Regent stands 3 m inside its outline; the tower of Maresias fills
only part of its outline, a low podium fills the rest, and its terrace projects
up to 3.7 m over the street side. Faces without a picture stay plain. Heights
are absolute levels of the map ground.
"""
from math import asin, atan2, cos, dist, hypot, pi, radians, sin
from pathlib import Path
import sys

from shapely import Point, Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, polygons
from street_fronts import shade

scene = Scene(__file__, 1607)
HUECO, NEGRO = ('Glass', '2b3235'), ('Metal', '2f3234')
MARCO, CLARO = ('Metal', '3d4244'), ('Metal', 'd9dad6')
SUELO, GRIS = ('Concrete', 'a5a198'), ('Concrete', '8f8d87')
HOJA = ('44692d', '365a28', '567c36')


def ccw(points):
    return [tuple(p) for p in orient(Polygon(points), 1).exterior.coords][:-1]


class Curva:
    """Wall along plan points, left to right as seen from outside. u runs along it, d outward; corners are mitred."""
    def __init__(self, points, closed=False):
        self.pts = [tuple(p) for p in points]
        self.s = [0]
        for p, q in zip(self.pts, self.pts[1:]):
            self.s.append(self.s[-1]+dist(p, q))
        self.width, self.knots = self.s[-1], self.s[1:-1]
        ns = []
        for p, q in zip(self.pts, self.pts[1:]):
            w = dist(p, q)
            ns.append((-(q[1]-p[1])/w, (q[0]-p[0])/w))
        self.m = []
        for i in range(len(self.pts)):
            a = ns[i-1] if i else ns[-1] if closed else ns[0]
            b = ns[i] if i < len(ns) else ns[0] if closed else ns[-1]
            k = 1+a[0]*b[0]+a[1]*b[1]
            self.m.append(((a[0]+b[0])/k, (a[1]+b[1])/k))

    def at(self, u, y, d=0):
        i = max(0, min(len(self.pts)-2, next((j for j, s in enumerate(self.s[1:]) if u <= s), len(self.pts)-2)))
        t = (u-self.s[i])/(self.s[i+1]-self.s[i])
        p, q, m, n = self.pts[i], self.pts[i+1], self.m[i], self.m[i+1]
        return (p[0]+m[0]*d+(q[0]+n[0]*d-p[0]-m[0]*d)*t, p[1]+m[1]*d+(q[1]+n[1]*d-p[1]-m[1]*d)*t, y)

    def xz(self, u, d=0):
        return self.at(u, 0, d)[:2]

    def sub(self, line):
        """Wall along (u, d) points of this one."""
        return Curva([self.xz(u, d) for u, d in line])

    def cortes(self, u0, u1):
        ks = [u0]+[k for k in self.knots if u0+.03 < k < u1-.03]+[u1]
        return list(zip(ks, ks[1:]))


class Torre:
    """One building: far, middle and near parts, its mapped outline and the level of its foot."""
    def __init__(self, ref, name):
        self.core = scene.part('Torres', f'{name} · {ref}')
        self.mid = scene.part('Torres', f'Mid Relieve {name} · {ref}')
        self.near = scene.part('Detalle de torres', f'Near Detalle {name} · {ref}')
        self.ring = ccw(scene.data[ref]['points'])
        levels = [scene.walk_y(*p) for p in self.ring]
        self.pie, self.alza = min(levels)-.6, max(levels)
        scene.counts['edificios'] += 1


# Shared pieces: u along a wall, y level, d outward. ---
def pa(part, f, c, u0, u1, y0, y1, d=0):
    """Upright face."""
    if u1-u0 > .004 and y1-y0 > .004:
        for a, b in f.cortes(u0, u1):
            part.face(c, f.at(b, y0, d), f.at(a, y0, d), f.at(a, y1, d), f.at(b, y1, d))


def ni(part, f, c, u0, u1, d0, d1, y, up=True):
    """Level face, seen from above or from below."""
    for a, b in f.cortes(u0, u1):
        pts = [f.at(a, y, d0), f.at(b, y, d0), f.at(b, y, d1), f.at(a, y, d1)]
        part.face(c, *(pts if up else pts[::-1]))


def la(part, f, c, u, y0, y1, d0, d1, izq=True):
    """Side face seen from the left or from the right."""
    pts = [f.at(u, y0, d1), f.at(u, y0, d0), f.at(u, y1, d0), f.at(u, y1, d1)]
    part.face(c, *(pts if izq else pts[::-1]))


def ba(part, f, c, u0, u1, y0, y1, d0, d1, lados=True, arriba=True, abajo=True, canto=None):
    """Projecting band or block. canto: another colour for its front."""
    pa(part, f, canto or c, u0, u1, y0, y1, d1)
    if arriba:
        ni(part, f, c, u0, u1, d0, d1, y1)
    if abajo:
        ni(part, f, c, u0, u1, d0, d1, y0, False)
    if lados:
        la(part, f, c, u0, y0, y1, d0, d1)
        la(part, f, c, u1, y0, y1, d0, d1, False)


def caja(part, f, c, u0, u1, y0, y1, d0, d1):
    """Free block with its back."""
    ba(part, f, c, u0, u1, y0, y1, d0, d1)
    for a, b in f.cortes(u0, u1):
        part.face(c, f.at(a, y0, d0), f.at(b, y0, d0), f.at(b, y1, d0), f.at(a, y1, d0))


def plano(part, color, ring, y, up=True):
    for poly in polygons(Polygon(ring)):
        for tri in get_parts(constrained_delaunay_triangles(poly)):
            p, q, r = tri.exterior.coords[:3]
            if ((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) < 0) == up:
                q, r = r, q
            part.face(color, *[(*c, y) for c in (p, q, r)])


def azotea(o, ring, y, c, pretil=1.1, suelo=SUELO, grueso=.25):
    """Roof deck behind a parapet whose top is at y."""
    plano(o.core, suelo, ring, y-pretil)
    r = ccw(ring)
    dentro = ccw(Polygon(r).buffer(-grueso, join_style='mitre').exterior.coords)
    if len(dentro) != len(r):
        return
    k = min(range(len(r)), key=lambda j: dist(dentro[j], r[0]))
    dentro = dentro[k:]+dentro[:k]
    for p, q, s, t in zip(r, r[1:]+r[:1], dentro[1:]+dentro[:1], dentro):
        o.mid.face(c, (*p, y), (*q, y), (*s, y), (*t, y))
        o.mid.face(c, (*s, y-pretil), (*t, y-pretil), (*t, y), (*s, y))


def cuerpo(part, c, ring, y0, y1, techo=None, menos=()):
    """Plain volume; menos lists edges that other faces cover."""
    r = ccw(ring)
    for i, (p, q) in enumerate(zip(r, r[1:]+r[:1])):
        if i not in menos:
            part.face(c, (*p, y0), (*q, y0), (*q, y1), (*p, y1))
    if techo:
        plano(part, techo, r, y1)


def bloque(o, c, ring, y0, y1, techo=SUELO, part=None):
    cuerpo(part or o.core, c, ring, y0, y1, techo)


def bola(u0, u1, flecha, n=6, d=0, e=.5):
    """(u, d) points of a bow."""
    return [(u0+(u1-u0)*i/n, d+flecha*(1-(2*i/n-1)**2)**e) for i in range(n+1)]


def sitios(a, b, paso):
    n = max(1, round((b-a)/paso))
    return [a+(b-a)*i/n for i in range(n+1)]


def barras(part, f, c, us, y0, y1, d, w=.06):
    for u in us:
        pa(part, f, c, u-w/2, u+w/2, y0, y1, d)


def pila(o, f, u0, u1, P, alf, din, color, cols=2, hondo=.2, vuelo=0, d=0, vidrio=HUECO, marco=MARCO,
         lejos=True, medio=None, tela=.35, grueso=True):
    """Stack of windows over the floors P: one sheet of glass in a recess, spandrels between storeys
    (flush, or projecting by vuelo), frames and some curtains."""
    g = d-hondo
    pa(o.core, f, vidrio, u0, u1, P[0]+alf, P[-1]+din, g)
    for a, c in zip(P, P[1:]):
        pa(o.core if lejos else o.mid, f, color, u0, u1, a+din, c+alf, d+vuelo)
        t = o.mid if vuelo > .15 else o.near
        ni(t, f, color, u0, u1, g, d+vuelo, c+alf)
        ni(t, f, color, u0, u1, g, d+vuelo, a+din, False)
        if vuelo > .04:
            la(t, f, color, u0, a+din, c+alf, d, d+vuelo)
            la(t, f, color, u1, a+din, c+alf, d, d+vuelo, False)
    la(o.mid, f, color, u0, P[0]+alf, P[-1]+din, g, d, False)
    la(o.mid, f, color, u1, P[0]+alf, P[-1]+din, g, d)
    barras(o.near, f, marco, [u0+.03, u1-.03]+[u0+(u1-u0)*i/cols for i in range(1, cols)], P[0]+alf, P[-1]+din, g+.04, .055)
    for y in P:
        pa(o.near, f, marco, u0, u1, y+din-.06, y+din-.005, g+.045)
        pa(o.near, f, marco, u0, u1, y+alf+.005, y+alf+.06, g+.045)
        if medio:
            pa(o.near, f, marco, u0, u1, y+alf+medio, y+alf+medio+.05, g+.045)
        for i in range(cols):
            if scene.rng.random() < tela:
                a, w = u0+(u1-u0)*i/cols, (u1-u0)/cols
                pa(o.near, f, ('Glass', scene.rng.choice(('5f5c52', '4a4f4e', '6d675a', '43525a'))), a+.05, a+w*scene.rng.uniform(.5, .95),
                   y+alf+.06, y+din-.06, g+.02)


def muro(o, f, c, y0, y1, tapados, u0=0, u1=None, d=0, part=None):
    """Wall strips from y0 to y1 beside stacks (a, b, lo, hi), and the wall under and over them."""
    u = u0
    for a, b, lo, hi in sorted(tapados):
        pa(part or o.core, f, c, u, a, y0, y1, d)
        pa(part or o.core, f, c, a, b, y0, lo, d)
        pa(part or o.core, f, c, a, b, hi, y1, d)
        u = b
    pa(part or o.core, f, c, u, f.width if u1 is None else u1, y0, y1, d)


def calado(o, f, c, u0, u1, y0, y1, columnas, hondo=.9):
    """Wall with open dark bays: columnas lists (a, b, ((lo, hi), ...))."""
    u = u0
    for a, b, filas in columnas:
        pa(o.core, f, c, u, a, y0, y1)
        y = y0
        for lo, hi in filas:
            pa(o.core, f, c, a, b, y, lo)
            pa(o.core, f, NEGRO, a, b, lo, hi, -hondo)
            la(o.mid, f, c, a, lo, hi, -hondo, 0, False)
            la(o.mid, f, c, b, lo, hi, -hondo, 0)
            ni(o.mid, f, c, a, b, -hondo, 0, lo)
            ni(o.mid, f, c, a, b, -hondo, 0, hi, False)
            y = hi
        pa(o.core, f, c, a, b, y, y1)
        u = b
    pa(o.core, f, c, u, u1, y0, y1)


def equipo(o, f, u, y, d, w=.85):
    """Air conditioner outside the wall at depth d."""
    ba(o.near, f, CLARO, u, u+w, y, y+.58, d, d+.34)
    pa(o.near, f, ('Metal', '4d5355'), u+.08, u+.56, y+.06, y+.52, d+.355)


def baranda(part, f, c, u0, u1, y, alto=1., d=0, paso=.16):
    """Metal railing with upright bars."""
    pa(part, f, c, u0, u1, y+alto-.06, y+alto, d)
    pa(part, f, c, u0, u1, y+.08, y+.12, d)
    barras(part, f, c, sitios(u0+.02, u1-.02, paso), y+.12, y+alto-.06, d, .025)


def poste(part, c, x, z, r, y0, y1, n=8):
    part.post(c, (x, z), (x, z), y0, y1, r, r, n)


def pilar(part, c, f, u, d, w, y0, y1):
    caja(part, f, c, u-w/2, u+w/2, y0, y1, d-w/2, d+w/2)


def palma(o, x, z, h, high, r):
    """Small palm: a thin trunk and eight arched fronds."""
    o.near.post(('Concrete', '8a8071'), (x, z), (x, z), h, h+high, .1, .07, 5)
    y = h+high
    for k in range(8):
        a = pi*k/4+scene.rng.uniform(-.2, .2)
        c, s, up = cos(a), sin(a), scene.rng.uniform(.35, .7)*r
        rib = [(0, 0), (.45*r, up), (.85*r, up*.7), (r*1.1, 0)]
        for (d, h0), (e, g) in zip(rib, rib[1:]):
            w = .16*r
            for m in (-1, 1):
                pts = [(x+c*d, z+s*d, y+h0), (x+c*e, z+s*e, y+g), (x+c*e-s*w*m, z+s*e+c*w*m, y+g-.14*r), (x+c*d-s*w*m, z+s*d+c*w*m, y+h0-.14*r)]
                o.near.face(('Foliage', HOJA[k % 3], 'leaf'), *(pts if m > 0 else pts[::-1]), uv=[(0, 0), (.5, 0), (.5, .4), (0, .4)])


def seto(o, f, u0, u1, d0, d1, y, h=.8):
    """Planter green."""
    us = sitios(u0, u1, 1.3)
    for a, b in zip(us, us[1:]):
        ba(o.near, f, ('Foliage', scene.rng.choice(HOJA), 'leaf'), a, b, y, y+h*scene.rng.uniform(.65, 1.15), d0, d1, abajo=False)


def escalera(o, f, c, u0, u1, d0, y, n, alto=.165, huella=.32):
    """Steps going down and outward from a landing at y and depth d0."""
    for i in range(n):
        ba(o.near, f, c, u0, u1, y-alto*(i+1)-.9, y-alto*(i+1), d0+huella*i, d0+huella*(i+1), abajo=False)


def cajon(o, f, c, u0, u1, y0, y1, d0, d1, lados=True):
    """Projecting band whose front also stays in the far mesh."""
    pa(o.core, f, c, u0, u1, y0, y1, d1)
    fino = o.mid if d1-d0 > .6 else o.near    # shallow tops and ends do not show from afar
    ni(fino, f, c, u0, u1, d0, d1, y1)
    ni(o.mid, f, c, u0, u1, d0, d1, y0, False)
    if lados:
        la(fino, f, c, u0, y0, y1, d0, d1)
        la(fino, f, c, u1, y0, y1, d0, d1, False)


def ventanitas(o, f, u0, u1, P, a, b, d=0, cols=1, part=None, vidrio=HUECO, repisa=None):
    """Small separate windows, one in each storey."""
    for y in P:
        pa(part or o.mid, f, vidrio, u0, u1, y+a, y+b, d+.02)
        for lo, hi in ((a, a+.05), (b-.05, b)):
            pa(o.near, f, MARCO, u0, u1, y+lo, y+hi, d+.035)
        barras(o.near, f, MARCO, [u0+(u1-u0)*i/cols for i in range(cols+1)], y+a, y+b, d+.036, .05)
        if repisa:
            ba(o.near, f, repisa, u0-.08, u1+.08, y+a-.1, y+a, d, d+.1)


def logia(o, f, u0, u1, y0, y1, hondo, c, vidrio=HUECO, d=0):
    """Tall recess with a dark back and plain side walls."""
    pa(o.core, f, vidrio, u0, u1, y0, y1, d-hondo)
    la(o.mid, f, c, u0, y0, y1, d-hondo, d, False)
    la(o.mid, f, c, u1, y0, y1, d-hondo, d)


def ventanal(o, f, u0, u1, P, alto, d, cols, medio=.9, marco=MARCO):
    """Frames of full-height glazing at the back of a recess."""
    us = [u0+(u1-u0)*i/cols for i in range(cols+1)]
    barras(o.near, f, marco, [u0+.03]+us[1:-1]+[u1-.03], P[0], P[-1]+alto, d+.03, .055)
    for y in P:
        pa(o.near, f, marco, u0, u1, y+medio, y+medio+.05, d+.04)
        pa(o.near, f, marco, u0, u1, y+alto-.1, y+alto, d+.04)


# w342631438: curved white front over a low portico ------------------------
def torre_blanca():
    o = Torre('w342631438', 'Torre blanca curva')
    B, L = ('Concrete', 'e6e8e7'), ('Concrete', 'cfd2d2')
    K, t, n = 15.5, 2.66, 28
    P = [K+t*k for k in range(n)]
    alto = K+t*n
    curva = [(351.5, -213.9), (351.9, -219.5), (351.0, -225.2), (349.4, -230.8), (347.1, -235.36)]
    e = Curva(curva)
    w = e.width
    resto = [(344.9, -235.22), (324.93, -233.94), (322.04, -229.19), (323.37, -218.64), (326.47, -212.63)]
    ring = curva+resto
    s = Curva([resto[-1], curva[0]])
    q = s.width
    # Curved front: an open corner balcony, a pier, a deep bay, two window bays behind solid parapets,
    # a second deep bay and a narrow open strip. Thin walls stand out between the bays.
    nichos, ventanas = ((2.2, 5.7), (14.8, 18.7), (19.6, 20.9)), ((6.5, 9.5), (10.1, 13.7))
    muro(o, e, B, K-.2, alto, [(a, b, K, alto) for a, b in nichos]+[(a, b, K+1.05, alto-.22) for a, b in ventanas], 1.0)
    pa(o.core, e, B, 0, 1.0, o.pie, K, 0)
    hueco = Curva([s.xz(q-1, 0), s.xz(q-1, -1), e.xz(1.0, 0)])
    pa(o.core, hueco, L, 0, hueco.width, K, alto)
    losa = [s.xz(q-1, 0), curva[0], e.xz(1.0, 0), s.xz(q-1, -1)]
    for a, b in nichos:
        h = 1.0 if b-a > 2 else .7
        logia(o, e, a, b, K, alto, h, B)
        ventanal(o, e, a, b, P, t-.2, -h, 3 if b-a > 2 else 1, .75)
    for a, b in ventanas:
        pila(o, e, a, b, P[:18], 1.05, 2.44, B, 3, lejos=False, medio=.3)
        pila(o, e, a, b, P[18:], .45, 2.44, B, 3, lejos=False, medio=.55)
        pa(o.core, e, B, a, b, P[17]+2.44, P[18]+.45, 0)
    for a, b in ((6.1, 6.38), (14.2, 14.5)):
        ba(o.core, e, B, a, b, K, alto, 0, .48, arriba=False, abajo=False)
    for k, y in enumerate(P+[alto]):
        cajon(o, e, B, 0, w, y-.22, y+.1, 0, .5)
        plano(o.mid, L, losa, y-.22, False)
        if k < n:
            plano(o.near, L, losa, y)
        for a, b in nichos:
            ni(o.mid, e, L, a, b, -1.0 if b-a > 2 else -.7, 0, y-.22, False)
            if k < n:
                ni(o.near, e, L, a, b, -1.0 if b-a > 2 else -.7, 0, y)
        if k == n:
            continue
        baranda(o.near, e, CLARO, 0, 1.0, y+.1, .85, .42, .16)
        baranda(o.near, s, CLARO, q-1.0, q, y+.1, .85, .12, .16)
        if k < 18:  # solid parapet boxes; the upper storeys keep thin bands
            cajon(o, e, B, 7.4, 13.65, y+.1, y+1.05, 0, .58)
            baranda(o.near, e, CLARO, 6.4, 7.4, y+.1, .85, .44, .14)
            baranda(o.near, e, CLARO, 13.65, 14.2, y+.1, .85, .44, .14)
        else:
            ba(o.mid, e, B, 6.5, 13.7, y+.1, y+.45, 0, .12)
        baranda(o.near, e, CLARO, 19.6, 22.1, y+.1, .85, .42, .16)
        if k < n-2:
            for a, p in ((3.5, .75), (4.6, .6), (15.3, .5), (16.3, .4)):
                if scene.rng.random() < p:
                    equipo(o, e, a, y+.1, .02)
    # South wall: windows at the left, a deep groove, then blank panels between slab edges up to the corner.
    muro(o, s, B, o.pie, alto, [(5.6, 7.6, P[0]+.9, P[-1]+2.25), (14.3, 16.3, K, alto)], 0, q-1)
    pa(o.core, s, B, q-1, q, o.pie, K, 0)
    pila(o, s, 5.6, 7.6, P, .9, 2.25, B, 2, lejos=False)
    ventanitas(o, s, 9.5, 10.6, P, 1.0, 2.2)
    ventanitas(o, s, 11.5, 13.4, P, 1.35, 2.2, cols=2)
    logia(o, s, 14.3, 16.3, K, alto, 1.1, L, ('Concrete', '9da0a0'))
    for y in P+[alto]:
        for a, b in ((0, 14.3), (14.3, 16.3), (16.3, q)):
            pa(o.mid, s, B, a, b, y-.2, y, .2)
            ni(o.mid, s, L, a, b, 0, .2, y-.2, False)
            ni(o.near, s, L, a, b, 0, .2, y)
    # North and west have no photo.
    cuerpo(o.core, B, ring, o.pie, alto, menos=[i for i, (p, r) in enumerate(zip(ccw(ring), ccw(ring)[1:]+ccw(ring)[:1]))
                                                if (p in curva and r in curva) or {p, r} in ({resto[-1], curva[0]}, {curva[-1], resto[0]})])
    f = Curva([curva[-1], resto[0]])
    pa(o.core, f, B, 0, f.width, K-.2, alto)
    azotea(o, ring, alto+.9, B, .9)
    for p, r in zip(ring, ring[1:]+ring[:1]):
        f = Curva([p, r]) if Polygon(ring).buffer(.5).contains(Polygon([p, r, Curva([p, r]).xz(1, -.3)])) else Curva([r, p])
        pa(o.core, f, B, 0, f.width, alto, alto+.9, 0)
    # Foot, under the first slab: recessed lobby, a stone-faced wall, steps, thin portico on one pillar, a low white wall.
    a = [e.xz(u, -3.4) for u in (1.0, 5, 10, 15, w)]+[resto[0]]
    fondo = Curva(a)
    plano(o.core, L, [e.xz(1.0, 0), *curva[1:]]+a[::-1], K-.2, False)
    pa(o.core, fondo, L, 0, fondo.width, o.pie, K-.2)
    la(o.core, e, B, 1.0, o.pie, K-.2, -3.4, 0, False)
    lobby = 7.2
    pa(o.mid, fondo, NEGRO, 7.6, 16.5, 8.9, 12.7, .03)
    barras(o.near, fondo, L, (10.6, 13.6), 8.9, 12.7, .05, .3)
    pa(o.mid, fondo, NEGRO, 1.9, 4.9, lobby, 11.6, .03)
    barras(o.near, fondo, MARCO, sitios(2.0, 4.8, .93), lobby, 11.6, .05)
    pa(o.near, fondo, MARCO, 1.9, 4.9, 9.5, 9.6, .05)
    caja(o.mid, e, ('Concrete', 'bca88e'), 6.5, 7.0, 3.0, 13.0, -3.35, 1.7)
    linea = [(4.6, -3.4), (5.2, 2.0), (13.4, 2.0), (13.8, -3.4)]
    p = e.sub(linea)
    poly = [e.xz(*q) for q in linea]
    pa(o.core, p, B, 0, p.width, 13.1, 14.1)
    plano(o.mid, L, poly, 13.1, False)
    plano(o.core, L, poly, 14.1)
    pilar(o.mid, B, e, 13.1, 1.6, .5, 3.4, 13.1)
    pilar(o.mid, B, e, w-.35, -.35, .45, 2.4, K-.2)
    o.mid.post(('Concrete', 'cdbfa6'), e.xz(7.7, .9), e.xz(7.7, .9), 14.1, K-.2, .5, .85, 10)
    ba(o.mid, e, L, 3.0, 6.5, 2.4, lobby, -3.4, .2, abajo=False)
    escalera(o, e, ('Concrete', '9c8a80'), 3.4, 6.5, .2, lobby, 15, .17, .28)
    ba(o.mid, e, B, 2.9, 3.4, 2.4, lobby+.9, .2, 3.0, abajo=False)
    ba(o.mid, e, B, 9.0, 18.6, 2.6, 8.6, .9, 1.2)
    pa(o.mid, e, NEGRO, 9.5, 12.3, 4.0, 7.0, 1.22)
    ba(o.near, e, B, 8.9, 18.7, 8.6, 8.75, .85, 1.3)
    seto(o, e, 14.0, 18.4, 1.5, 2.6, 3.9, 1.3)
    for u, d in ((1.4, 3.2), (2.4, 4.4), (16.4, 3.4), (18.2, 2.6)):
        x, z = e.xz(u, d)
        palma(o, x, z, scene.walk_y(x, z), scene.rng.uniform(5.5, 7.5), 2.1)


torre_blanca()


# w385055671 Mediterrané: glazed brown bays, paired balconies, a crown that stands forward ----
def mediterrane():
    o = Torre('w385055671', 'Mediterrané')
    B, L, Y = ('Concrete', 'e6dcc6'), ('Concrete', 'd6cab2'), ('Concrete', 'ead09a')
    V, M = ('Glass', '4c433b'), ('Metal', 'd8d0bd')
    F0, t, n = 13.55, 2.54, 18
    P = [F0+t*j for j in range(n)]
    corona = F0+t*n+.2
    c = Curva([(344.9, -235.22), (344.19, -254.34)])
    w = c.width
    telas = ('6b4a35', '83664a', '8f8570', '4a4038')

    def mirador(f, a, b, pisos_, d, sale):
        """Glazed bay with cut corners."""
        g = f.sub([(a, d), (a+.9, d+sale), (b-.9, d+sale), (b, d)])
        pila(o, g, 0, g.width, pisos_, .38, 2.2, B, 5, hondo=.08, vuelo=.12, vidrio=V, marco=M, medio=.55, tela=0)
        pa(o.core, g, B, 0, g.width, pisos_[0]-.25, pisos_[0]+.38, .12)
        ni(o.mid, g, B, 0, g.width, -.1, .12, pisos_[0]+.38)
        pa(o.core, g, B, 0, g.width, pisos_[-1]+2.2, pisos_[-1]+t+.02, .12)
        poly = [f.xz(a, d)]+[g.xz(u, .12) for u in (0, *g.knots, g.width)]+[f.xz(b, d)]
        plano(o.mid, L, poly, pisos_[0]-.25, False)
        k = [0, *g.knots, g.width]
        for y in pisos_:
            tono = ('Glass', scene.rng.choice(telas))
            for u, v in zip(k, k[1:]):
                for i in range(3 if v-u > 2 else 1):
                    if scene.rng.random() < .62:
                        m = 3 if v-u > 2 else 1
                        pa(o.near, g, tono, u+(v-u)*i/m+.06, u+(v-u)*(i+1)/m-.06, y+.45, y+2.13, -.066)

    def balcon(f, a, b, pisos_, d, alto, hondo):
        for y in pisos_:
            cajon(o, f, B, a, b, y-.22, y+.86, d-.1, d+.16)
            pa(o.near, f, L, a+.12, b-.12, y+.14, y+.72, d+.172)
            barras(o.near, f, B, sitios(a+.2, b-.2, .24), y+.14, y+.72, d+.186, .1)
            ba(o.near, f, B, a-.03, b+.03, y+.8, y+.9, d-.1, d+.22)
            ni(o.mid, f, L, a, b, d-hondo, d-.1, y+.005)
            ni(o.mid, f, L, a, b, d-hondo, d-.1, y-.22, False)
            pa(o.near, f, B, b-.55, b, y, y+alto, d-hondo+.07)
        ventanal(o, f, a, b, pisos_, alto, d-hondo, 3, 1.9, MARCO)

    piezas = ((7.1, 9.68), (10.02, 13.1))
    muro(o, c, B, F0-.3, corona, [(a, b, F0, corona-.01) for a, b in piezas])
    for a, b in piezas:
        logia(o, c, a, b, F0, corona, 1.5, Y)
        balcon(c, a, b, P, 0, t-.22, 1.5)
    ba(o.core, c, Y, 9.68, 10.02, F0-.3, corona, -1.5, .42)
    for a, b in ((5.25, 6.75), (13.4, 14.5)):
        ventanitas(o, c, a, b, P, 1.35, 2.05, cols=2, repisa=B)
    bajo = [F0-t]+P
    mirador(c, .15, 4.9, bajo, 0, .95)
    mirador(c, 14.85, 19.0, bajo, 0, .95)
    # Crown: four storeys on a plane 1.6 m further out, with the same bays.
    T, m = 2.9, 4
    C = [corona+T*j for j in range(m)]
    alto = corona+T*m
    f = c.sub([(.08, 1.6), (w+.4, 1.6)])
    caja_ = [c.xz(u, d) for u, d in ((.08, -9), (w+.4, -9), (w+.4, 1.6), (.08, 1.6))]
    plano(o.core, B, [c.xz(u, d) for u, d in ((.08, 0), (w+.4, 0), (w+.4, 1.6), (.08, 1.6))], corona, False)
    la(o.core, c, B, w+.4, corona, alto, -9, 1.6, False)
    la(o.core, c, B, .08, corona, alto, -9, 1.6)
    ni(o.mid, c, B, w, w+.4, -9, 0, corona, False)
    muro(o, f, B, corona, alto, [(a, b, corona+.01, alto-.35) for a, b in piezas])
    for a, b in piezas:
        logia(o, f, a, b, corona+.01, alto-.35, 1.2, Y)
        balcon(f, a, b, C, 0, T-.25, 1.2)
    ba(o.core, f, Y, 9.68, 10.02, corona+.02, alto, -1.2, .42)
    for u in (6.95, 13.25):
        ba(o.mid, f, B, u-.12, u+.12, corona, alto, 0, .3)
    for a, b in ((5.25, 6.6), (13.5, 14.6)):
        ventanitas(o, f, a, b, C, .9, 2.1, cols=2)
    mirador(f, .1, 4.85, C, 0, .85)
    mirador(f, 14.85, 19.3, C, 0, .85)
    for a, b in ((.1, 4.85), (14.85, 19.3)):
        plano(o.mid, B, [f.xz(a, 0), f.xz(b, 0), f.xz(b-.9, .97), f.xz(a+.9, .97)], alto)
    muro(o, f, B, alto, alto+.9, ())
    la(o.core, c, B, w+.4, alto, alto+.9, -9, 1.6, False)
    la(o.core, c, B, .08, alto, alto+.9, -9, 1.6)
    plano(o.core, SUELO, caja_, alto+.1)
    resto = [p for p in o.ring if dist(p, c.pts[0]) > .1 and dist(p, c.pts[1]) > .1]
    lados = ccw([c.pts[0], c.pts[1], *o.ring[0:0], (321.81, -253.23), (322.78, -233.81), (324.93, -233.94)])
    assert len(resto) == 3
    cuerpo(o.core, B, lados, o.pie, alto, SUELO, [i for i, (p, q) in enumerate(zip(lados, lados[1:]+lados[:1])) if {p, q} == {c.pts[0], c.pts[1]}])
    # Set-back white penthouse in two steps, with a slot of windows and a thin mast.
    for a, b, d0, d1, y0, y1 in ((2.6, 16.4, -12, -3.2, alto, alto+3.3), (5.6, 13.2, -11, -4.8, alto+3.3, alto+5.7)):
        caja(o.core, c, ('Concrete', 'e7e4dc'), a, b, y0, y1, d0, d1)
    pa(o.mid, c, HUECO, 3.4, 15.6, alto+1.5, alto+2.4, -3.17)
    poste(o.core, CLARO, *c.xz(9.4, -6.5), .05, alto+5.7, alto+8.6, 3)
    # Foot: open garage mouths under the bays, dark lobby, faceted canopy on square columns, steps between planters.
    suelo = F0-t-.25
    fondo = c.sub([(0, -1.0), (w, -1.0)])
    pa(o.core, fondo, L, 0, w, o.pie, suelo+.02)
    pa(o.core, c, B, 4.9, 14.85, suelo, F0-.3)
    plano(o.core, L, [c.xz(u, d) for u, d in ((0, -1.0), (w, -1.0), (w, 0), (0, 0))], suelo, False)
    la(o.core, c, B, w, o.pie, suelo, -1.0, 0, False)
    ba(o.core, c, B, .0, .55, o.pie, suelo, -1.0, .1, abajo=False)
    pa(o.mid, fondo, NEGRO, .6, 5.9, 3.0, 10.5, .03)
    pa(o.mid, fondo, NEGRO, 15.4, 18.9, 3.6, 7.0, .03)
    pa(o.mid, fondo, HUECO, 7.9, 13.0, 6.6, 10.7, .03)
    barras(o.near, fondo, MARCO, sitios(8.0, 12.9, 1.0), 6.6, 10.7, .05)
    pa(o.near, fondo, MARCO, 7.9, 13.0, 9.0, 9.1, .05)
    pa(o.mid, fondo, HUECO, 13.6, 14.6, 7.6, 10.0, .03)
    linea = [(4.9, .05), (7.1, 3.3), (14.9, 3.3), (17.0, 1.35), (w, 1.35)]
    k = c.sub(linea)
    pa(o.core, k, B, 0, k.width, 11.5, 13.6)
    plano(o.mid, L, [c.xz(*p) for p in linea+[(w, 0), (4.9, 0)]], 11.2, False)
    plano(o.core, L, [c.xz(*p) for p in linea+[(w, 0), (4.9, 0)]], 13.6)
    pa(o.mid, k, B, 0, k.width, 11.2, 11.75, .1)
    ni(o.mid, k, B, 0, k.width, 0, .1, 11.75)
    ni(o.near, k, L, 0, k.width, 0, .1, 11.2, False)
    ba(o.near, k, B, 0, k.width, 13.25, 13.6, 0, .08, lados=False)
    for u, d in ((7.7, 2.7), (7.2, .9), (13.0, .9), (14.6, 2.6), (17.3, .7)):
        pilar(o.mid, B, c, u, d, .82, 2.6, 11.2)
    ba(o.mid, c, L, 6.3, 15.2, 2.0, 6.6, -1.0, .6, abajo=False)
    escalera(o, c, ('Concrete', 'd5c8b2'), 9.0, 12.6, .6, 6.6, 15, .17, .28)
    for a, b in ((5.9, 8.95), (12.65, 15.9)):
        g = c.sub([(a, .6)]+[(a+.5, 3.5), (b-.5, 3.8), (b, .6)])
        pa(o.mid, g, B, 0, g.width, 2.4, 7.2)
        plano(o.mid, GRIS, [c.xz(a, .6), *g.pts[1:3], c.xz(b, .6)], 7.1)
        seto(o, c, a+.6, b-.6, 1.3, 3.2, 7.1, .8)
    for u in (10.9,):
        barras(o.near, c, CLARO, [u], 4.8, 6.6, 2.6, .05)
        barras(o.near, c, CLARO, [u], 6.4, 7.5, .9, .05)
    for u, d in ((16.3, 3.4), (17.6, 4.3), (15.6, 4.9), (18.6, 3.2)):
        x, z = c.xz(u, d)
        palma(o, x, z, scene.walk_y(x, z), scene.rng.uniform(6, 8.5), 2.2)


mediterrane()


def aro(cx, cz, r, b0, b1, paso=10):
    """Arc of a round wall between compass bearings, left to right from outside (bearings go down)."""
    n = max(1, round((b0-b1)/paso))
    return Curva([(cx+r*sin(radians(b0+(b1-b0)*i/n)), cz-r*cos(radians(b0+(b1-b0)*i/n))) for i in range(n+1)])


# w342631451: round tower with curved window bands --------------------------
def redonda():
    o = Torre('w342631451', 'Torre redonda clara')
    B, L, R = ('Concrete', 'ddd7ca'), ('Concrete', 'cbc3b5'), ('Concrete', 'd9c5ba')
    cx, cz, r = 377.2, -355.3, 11.0
    K, t, n = 12.4, 3.14, 20
    P = [K+t*k for k in range(1, n)]
    alto = K+t*n
    f, g, h = aro(cx, cz, r, 190, 82, 12), aro(cx, cz, r, 82, 8, 10.6), aro(cx, cz, r, 8, -170, 14.8)
    U = lambda a: (a+54)*f.width/108  # degrees right of the axis of the front
    G = lambda b: (82-b)*g.width/74   # compass bearing on the north-east flank
    frente = ((-50, -45, 1), (-39, -20, 3), (0, 12.8, 2), (14.2, 27, 2), (37, 48, 2), (49.2, 52, 1))
    lado_ = ((78.5, 74.5, 1), (72.5, 60.5, 3), (32, 23, 2), (20, 11, 2))
    muro(o, f, B, o.pie, alto, [(U(a), U(b), P[0]+.95, P[-1]+2.72) for a, b, _ in frente])
    muro(o, g, B, o.pie, alto, [(G(a), G(b), P[0]+.95, P[-1]+2.72) for a, b, _ in lado_])
    for a, b, m in frente:
        pila(o, f, U(a), U(b), P, .95, 2.72, B, m, lejos=False, tela=.3)
    for a, b, m in lado_:
        pila(o, g, G(a), G(b), P, .95, 2.72, B, m, lejos=False, tela=.3)
    for a, b in ((-16.5, -7), (-5.5, -1)):  # short windows high under the slab
        ventanitas(o, f, U(a), U(b), P[5:], 2.05, 2.7, cols=3 if b < -6 else 2)
    ventanitas(o, f, U(-12), U(-5), P[:5], 1.0, 2.6, cols=2)
    for a, b, m in ((55, 50, 2), (48.5, 43.5, 2), (42, 37, 2)):
        ventanitas(o, g, G(a), G(b), P, 2.1, 2.72, cols=m)
    pa(o.core, f, R, U(28), U(36.3), K+.9, alto, .03)
    for k, y in enumerate(P, 1):
        if k < 6:  # the lowest storeys are flat, with a thin edge at the floor
            for q, a, b in ((f, U(-53), U(53)), (g, G(79.5), G(10))):
                ba(o.mid, q, L, a, b, y-.2, y, 0, .08)
            continue
        cajon(o, f, B, U(-53), U(27.6), y-.45, y+.95, 0, .34)
        cajon(o, f, B, U(36.6), U(53), y-.45, y+.95, 0, .34)
        cajon(o, g, B, G(79.5), G(59.5), y-.45, y+.95, 0, .28)
        cajon(o, g, R, G(56.5), G(35), y-.35, y+1.75, 0, .42)
        cajon(o, g, B, G(33), G(10), y-.45, y+.95, 0, .28)
        for q, u, p in ((f, U(8), .22), (f, U(44), .4), (g, G(59), .45)):
            if scene.rng.random() < p:
                equipo(o, q, u-.4, y+1.0, .05)
    # Two piers frame the front.
    for q, u in ((f, .0), (g, .0)):
        ba(o.core, q, R, u-.1 if q is g else u, u+.75, o.pie, alto+.6, -.3, .5)
    ba(o.core, f, R, f.width-.75, f.width, o.pie, alto+.6, -.3, .5)
    # No photo shows the west half.
    pa(o.core, h, B, 0, h.width, o.pie, alto)
    todo = aro(cx, cz, r, 360, 0, 15)
    pa(o.core, todo, B, 0, todo.width, alto, alto+.9)
    pa(o.mid, todo, B, 0, todo.width, alto-.1, alto+.3, .36)
    ni(o.mid, todo, B, 0, todo.width, 0, .36, alto+.3)
    ni(o.mid, todo, B, 0, todo.width, 0, .36, alto-.1, False)
    dentro = aro(cx, cz, r-.25, 360, 0, 15)
    ni(o.mid, dentro, B, 0, dentro.width, 0, .25, alto+.9)
    for a, b in dentro.cortes(0, dentro.width):
        o.mid.face(B, dentro.at(a, alto, 0), dentro.at(b, alto, 0), dentro.at(b, alto+.9, 0), dentro.at(a, alto+.9, 0))
    plano(o.core, SUELO, todo.pts[:-1], alto+.02)
    # Small pale awnings on the roof edge over the front.
    for a, b in ((-40, -25), (-12, 2)):
        v = f.sub([(U(a), -2.6), (U(b), -2.6)])
        ba(o.core, v, ('Metal', 'dedcd4'), 0, v.width, alto+2.3, alto+2.38, 0, 2.2)
        for u in (.1, v.width-.1):
            for d in (.1, 2.1):
                poste(o.near, CLARO, *v.xz(u, d), .03, alto, alto+2.3, 4)


redonda()


# w342631448 Plaza Paitilla Inn: dark glass drum with ribs and a scalloped crown ----
def plaza():
    o = Torre('w342631448', 'Plaza Paitilla Inn')
    B, L, C = ('Concrete', 'efe9db'), ('Concrete', 'dbd1bd'), ('Concrete', 'd9c7a6')
    V, F = ('Glass', '283035'), ('Metal', '59605f')
    cx, cz, K, t, n = 376.0, -391.4, 30.1, 2.77, 14
    P = [K+t*k for k in range(n)]
    base, cuello, borde = 28.6, 65.7, 67.2
    paso = 22.5
    lisas = {0, 3, 6, 9, 12}            # wide plain ribs; the others stand in a slot with air conditioners
    sin_foto = {8, 9, 10, 11}           # south-west: no photo, so only the drum and the crown
    r0, rc = 15.35, 18.2
    plaza_ = lambda r, b: (cx+r*sin(radians(b)), cz-r*cos(radians(b)))
    for i in range(16):
        b = 6+paso*i                    # rib at the right end of bay i, seen from outside
        izq, der = (i+1) % 16 in lisas, i % 16 in lisas
        q = Curva([plaza_(r0, b+paso), plaza_(r0, b)])
        w = q.width
        u0, u1 = (.3 if izq else .72), w-(.3 if der else .72)
        ciego, sin_costilla = i in sin_foto, i in sin_foto and i+1 in sin_foto
        if ciego:
            u0, u1 = .02, w-.02
        # Far: flat glass and slab edges. Nearer: the bowed bay.
        pa(o.core, q, V, 0, w, base-.4, borde+.2, -.12)
        for y in () if ciego else P:
            pa(o.core, q, L, u0, u1, y-.16, y+.14, .0)
        s = q.sub(bola(u0, u1, .8, 5, .02, .5))
        pa(o.mid, s, V, 0, s.width, base-.4, cuello+1.2, 0)
        if not ciego:
            for y in P[:-1]:
                pa(o.mid, s, L, 0, s.width, y-.16, y+.14, .17)
                ni(o.near, s, L, 0, s.width, 0, .17, y+.14)
                ni(o.near, s, L, 0, s.width, 0, .17, y-.16, False)
                pa(o.near, s, F, 0, s.width, y+.95, y+1.0, .02)
                pa(o.near, s, F, 0, s.width, y+2.05, y+2.1, .02)
            barras(o.near, s, F, [s.width*k/5 for k in (1, 2, 3, 4)]+[.04, s.width-.04], base, cuello+1, .03, .05)
        # Rib at the left end.
        if not sin_costilla:
            z = Curva([plaza_(r0, b+paso+2.2), plaza_(r0, b+paso-2.2)])
            m = z.width/2
            ancho, sale = (.27, .95) if izq else (.17, .42)
            ba(o.core, z, L, m-ancho, m+ancho, base-.3, cuello, -.3, sale, arriba=False, abajo=False)
            perfil = [(cuello, sale), (66.2, sale+.35), (66.7, sale+1.25), (67.1, 3.2)]
            for (y, d), (y2, d2) in zip(perfil, perfil[1:]):
                o.mid.face(L, z.at(m+ancho, y, d), z.at(m-ancho, y, d), z.at(m-ancho, y2, d2), z.at(m+ancho, y2, d2))
                for u, izq_ in ((m-ancho, True), (m+ancho, False)):
                    pts = [z.at(u, y, d), z.at(u, y, -.2), z.at(u, y2, -.2), z.at(u, y2, d2)]
                    o.mid.face(L, *(pts if izq_ else pts[::-1]))
            if not izq:
                pa(o.mid, z, NEGRO, m-.62, m+.62, base-.4, cuello+1, .0)
                for k, y in enumerate(P[:-1]):
                    v = -1 if (k+i) % 2 else 1
                    u = m+.22 if v > 0 else m-.22-.5
                    ba(o.near, z, CLARO, u, u+.5, y+.25, y+.8, .05, .5)
                    ba(o.near, z, L, m-.62, m+.62, y-.1, y-.02, 0, .55)
        # Crown: each bay bows out further, under a white parapet with an arched edge.
        e = Curva([plaza_(rc, b+paso), plaza_(rc, b)])
        W = e.width
        N = 6
        linea = bola(.0, W, 1.45, N, 0, .5)
        x = e.sub(linea)
        g = [x.width*k/N for k in range(N+1)]
        xs = x.s
        pa(o.core, e, C, 0, W, borde-.35, borde+.2, .3)
        pa(o.core, e, B, 0, W, 71.2, 73.9, .3)
        pa(o.core, e, V, 0, W, borde+.2, 71.2, -.2)
        o.core.face(C, q.at(0, 66.1, .3), q.at(w, 66.1, .3), e.at(W, borde-.35, .3), e.at(0, borde-.35, .3))
        pa(o.mid, x, C, 0, x.width, borde-.35, borde+.2, .02)
        ni(o.mid, x, L, 0, x.width, -.75, .02, borde+.2)
        vi = e.sub([(u, d-.55) for u, d in linea])
        pa(o.mid, vi, V, 0, vi.width, borde+.2, 72, .0)
        if not ciego:
            barras(o.near, vi, F, [vi.width*k/6 for k in range(1, 6)], borde+.2, 71.6, .03, .05)
            pa(o.near, vi, ('Glass', '59656a'), 0, vi.width, borde+.25, borde+1.1, .015)
            pa(o.near, vi, F, 0, vi.width, borde+1.1, borde+1.17, .04)
        arco_ = lambda k: (1-(2*k/N-1)**2)**.5
        bajo, arriba = [70.2+1.25*arco_(k) for k in range(N+1)], [73.5+1.0*arco_(k) for k in range(N+1)]
        # Soffit that flares from the neck to the rim.
        margen = 0 if ciego else .1
        cuellos = q.sub(bola(margen, w-margen, .82, N, .02, .5))
        medio = [tuple(.62*p+.38*v for p, v in zip(a, c)) for a, c in zip(cuellos.pts, x.pts)]
        for k in range(N):
            a, c = k, k+1
            o.mid.face(C, (*cuellos.pts[a], 66.0), (*cuellos.pts[c], 66.0), (*medio[c], 66.5), (*medio[a], 66.5))
            o.mid.face(C, (*medio[a], 66.5), (*medio[c], 66.5), x.at(xs[c], borde-.35, .02), x.at(xs[a], borde-.35, .02))
            o.mid.face(B, x.at(xs[c], bajo[c], 0), x.at(xs[a], bajo[a], 0), x.at(xs[a], arriba[a], 0), x.at(xs[c], arriba[c], 0))
            o.near.face(B, x.at(xs[a], arriba[a], 0), x.at(xs[a], arriba[a], -.35), x.at(xs[c], arriba[c], -.35), x.at(xs[c], arriba[c], 0))
            o.near.face(B, x.at(xs[a], 72.2, -.35), x.at(xs[c], 72.2, -.35), x.at(xs[c], arriba[c], -.35), x.at(xs[a], arriba[a], -.35))
            o.near.face(L, x.at(xs[c], bajo[c], 0), x.at(xs[c], bajo[c], -.55), x.at(xs[a], bajo[a], -.55), x.at(xs[a], bajo[a], 0))
        # Rib and finial between two crown bays.
        if not sin_costilla:
            y = Curva([plaza_(rc, b+paso+1), plaza_(rc, b+paso-1)])
            m = y.width/2
            ba(o.mid, y, L, m-.16, m+.16, 66.6, 73.7, -.4, .42)
            ba(o.near, y, L, m-.06, m+.06, 73.7, 74.7, .1, .22)
    corona = [plaza_(rc, 6+paso*i) for i in range(16)]
    plano(o.core, SUELO, corona, 72.2)
    # Podium: pale curved band over the mapped outline, set back below, splayed piers and a dark lobby.
    r = [p for p in o.ring]
    dentro = ccw(Polygon(r).buffer(-3.0, join_style='mitre').exterior.coords)
    cuerpo(o.core, B, r, 25.5, base)
    plano(o.core, SUELO, r, base-.35)
    plano(o.core, C, r, 25.5, False)
    # Between the seen piers the ground floor is a deep open recess under a beige soffit wall.
    cuna = Polygon([(cx, cz)]+[plaza_(60, b) for b in range(-68, 41, 12)]+[plaza_(60, 40)])
    nucleo = Polygon(dentro).buffer(-6.0, join_style='mitre')
    hondo = Polygon(dentro).intersection(cuna).difference(nucleo)
    hondo = max(get_parts(hondo), key=lambda g: g.area)
    firme = ccw(max(get_parts(Polygon(dentro).difference(hondo)), key=lambda g: g.area).simplify(.01).exterior.coords)
    borde_ = Polygon(dentro).exterior
    for p, q_ in zip(firme, firme[1:]+firme[:1]):
        fuera = borde_.distance(Point((p[0]+q_[0])/2, (p[1]+q_[1])/2)) < .05
        o.core.face(C if fuera else ('Concrete', '4a4640'), (*p, o.pie), (*q_, o.pie), (*q_, 22.7), (*p, 22.7))
    cuerpo(o.core, C, dentro, 22.7, 25.5)
    plano(o.core, L, ccw(hondo.exterior.coords), 22.7, False)
    x, z = plaza_(16.0, 24.5)
    o.mid.post(('Concrete', 'b58d78'), (x, z), (x, z), o.pie, 22.7, .3, .3, 6)
    for p, q_ in zip(r, r[1:]+r[:1]):
        f = Curva([q_, p])
        pa(o.near, f, L, 0, f.width, 25.5, 25.72, .05)
        pa(o.near, f, L, 0, f.width, base-.12, base+.02, .05)
    for b in (62, 350, 322, 294):
        a = Curva([plaza_(19.2, b+2.6), plaza_(19.2, b-2.6)])
        y0 = scene.walk_y(*plaza_(20.5, b))-.4
        m = a.width
        for lo, hi, d0, d1 in ((y0, base+.15, 1.9, .55),):
            for u, izq_ in ((.2, True), (m-.2, False)):
                pts = [a.at(u, lo, d0), a.at(u, lo, -1.4), a.at(u, hi, -1.4), a.at(u, hi, d1)]
                o.mid.face(B, *(pts if izq_ else pts[::-1]))
            o.mid.face(B, a.at(m-.2, lo, d0), a.at(.2, lo, d0), a.at(.2, hi, d1), a.at(m-.2, hi, d1))
            ni(o.mid, a, B, .2, m-.2, -1.4, d1, hi)
    # Flag poles and hedge stand beyond the covered drive, which crosses the mapped roof in front of the lobby.
    for x, z, y in ((386.6, -416.0, 30.0), (384.8, -417.7, 29.5), (383.3, -419.2, 28.9)):
        poste(o.near, CLARO, x, z, .06, scene.walk_y(x, z)-.2, y, 6)
    for p, q in (((392.9, -412.2), (388.2, -416.1)), ((387.8, -416.5), (383.3, -420.6)), ((382.9, -421.0), (378.0, -426.4))):
        v = Curva([p, q])
        seto(o, v, 0, v.width, .3, 1.5, scene.walk_y(*v.xz(1, 1))-.3, 1.4)
    for b in (70, 58):
        v = aro(cx, cz, 21.6, b+5, b-5, 5)
        seto(o, v, 0, v.width, -.7, .9, scene.walk_y(*v.xz(1, 0))-.3, 1.4)
    for x, z in (plaza_(21.6, 58), (389.9, -416.2), (381.6, -423.6)):
        palma(o, x, z, scene.walk_y(x, z), scene.rng.uniform(4, 6.5), 2.0)


plaza()


def balcones(o, f, linea, P, c, losa=.25, antep=.95, suelo=None, atras=0, rail=0, banda=None):
    """Projecting balconies along (u, d) points: slab, solid parapet and, if asked, a glass rail over it."""
    s = f.sub(linea)
    planta = s.pts+[f.xz(linea[-1][0], atras), f.xz(linea[0][0], atras)]
    dentro = Curva([f.xz(u, max(atras, d-.12)) for u, d in linea])
    for y in P:
        pa(o.mid, s, c, 0, s.width, y-losa, y if banda else y+antep)
        if banda:
            pa(o.mid, s, banda, 0, s.width, y, y+antep, .02)
        plano(o.mid, c, planta, y-losa, False)
        plano(o.near, suelo or c, planta, y+.03)
        for a, b in dentro.cortes(0, dentro.width):
            o.near.face(banda or c, dentro.at(a, y), dentro.at(b, y), dentro.at(b, y+antep), dentro.at(a, y+antep))
        ni(o.near, s, banda or c, 0, s.width, -.1, .02 if banda else 0, y+antep)
        if rail:
            pa(o.near, s, ('Glass', '86a9ab'), 0, s.width, y+antep, y+rail-.05, -.04)
            pa(o.near, s, CLARO, 0, s.width, y+rail-.05, y+rail, -.02)
    return s


def lineas(o, f, c, P, u0=0, u1=None, sale=.06, alto=.22):
    """Slab edges that show on a plain wall."""
    for y in P:
        ba(o.near, f, c, u0, f.width if u1 is None else u1, y-alto, y, 0, sale, lados=False)


# w336197258 Crillón: striped car park, bowed teal balconies, paired fins -----------------
def crillon():
    o = Torre('w336197258', 'Crillón')
    B, L, Q = ('Concrete', 'edf0ef'), ('Concrete', 'd5d8d6'), ('Concrete', 'b3a698')
    T, M, U = ('Concrete', 'b4e0db'), ('Concrete', '8f7665'), ('Concrete', 'a99c87')
    r, s, p, q = (318.97, -100.35), (344.92, -122.72), (332.65, -136.78), (306.69, -114.41)
    c = Curva([r, s])
    w, m0 = c.width, c.width/2
    K, t, n = 13.1, 2.95, 24
    P = [K+t*k for k in range(n)]
    alto = K+t*n
    # Car park: four white bands with rounded ends over open floors.
    A, Z, D = -2.4, w+2.4, -18.3
    esquina = lambda u, k: [(u+k*1.5*(1-sin(pi*i/8)), .5-1.5*(1-cos(pi*i/8))) for i in range(5)]
    frente = [(A, D)]+esquina(A, 1)[::-1]+[(m0-10.3, .5), (m0-9.9, 0), (m0+9.9, 0), (m0+10.3, .5)]+esquina(Z, -1)+[(Z, D)]
    g = c.sub(frente)
    planta = [c.xz(*a) for a in frente]
    dentro = c.sub([(A+.3, D), (A+.3, -5.5), (Z-.3, -5.5), (Z-.3, D)])
    fondo = Curva([c.xz(Z, D), c.xz(A, D)])
    pa(o.core, fondo, B, 0, fondo.width, o.pie, K)
    pa(o.core, dentro, ('Concrete', '4c4843'), 0, dentro.width, o.pie, K-1)
    for k in range(4):
        y = K-3.05*k
        pa(o.core, g, B, 0, g.width, y-1.3, y-.3)
        pa(o.core, g, U, 0, g.width, y-.3, y, -.06)
        ni(o.near, g, B, 0, g.width, -.06, 0, y-.3)
        pa(o.near, g, M, 0, g.width, y-1.34, y-1.3, .02)
        ni(o.mid, g, U, 0, g.width, -.28, -.06, y)
        pa(o.core, g, U, 0, g.width, y-1.78, y-1.3, -.12)
        ni(o.near, g, B, 0, g.width, -.12, 0, y-1.3, False)
        plano(o.mid, ('Concrete', 'a3a5a2'), [g.xz(a, -.12) for a in (0, *g.knots, g.width)], y-1.78, False)
        plano(o.core if not k else o.mid, SUELO, planta, y-1.0)
        if k < 3:
            for u in (1.0, 6.4, 12.0, m0+5.2, w-6.4, w-1.0):
                pilar(o.mid, L, c, u, -.9, .6, y-4.05, y-1.78)
    for u in (1.0, 6.4, 12.0, m0+5.2, w-6.4, w-1.0):
        pilar(o.mid, L, c, u, -.9, .6, o.pie, 2.2)
    # Entrance: brown lobby wall, pale box canopy with rounded corners on posts.
    v = c.sub([(m0-7, -5.45), (m0+7, -5.45)])
    pa(o.mid, v, ('Concrete', '7d5a49'), 0, 14, .0, 2.9)
    pa(o.mid, v, HUECO, 4.5, 9.5, .05, 2.6, .03)
    barras(o.near, v, MARCO, sitios(4.5, 9.5, 1.25), .05, 2.6, .05)
    k = c.sub([(m0-3.5, .1), (m0-3.5, 1.8), (m0-3.1, 2.3), (m0+3.1, 2.3), (m0+3.5, 1.8), (m0+3.5, .1)])
    pa(o.mid, k, B, 0, k.width, 2.9, 3.95)
    plano(o.mid, L, k.pts, 2.9, False)
    plano(o.mid, L, k.pts, 3.95)
    pa(o.near, k, M, 0, k.width, 3.87, 3.95, .03)
    for u in (-2.7, 0, 2.7):
        pilar(o.mid, B, c, m0+u, 1.9, .42, -.3, 2.9)
    seto(o, c, m0+4.5, m0+9, 1.0, 1.9, -.1, .8)
    seto(o, c, w-5.4, w+1.0, 1.3, 2.6, -.1, 1.0)
    for u, d in ((w-3.4, 2.2), (w-.6, 2.0)):
        palma(o, *c.xz(u, d), 0, 4.6, 2.0)
    # Tower, set back over the car park.
    e = -2.0
    f = c.sub([(.9, e), (w-.9, e)])
    H = lambda u: u-.9
    lado_d = c.sub([(w, e-.9), (w, -18.57)])
    atras = Curva([c.xz(w, -18.57), c.xz(0, -18.57)])
    lado_i = c.sub([(0, -18.57), (0, e-.9)])
    # Street front, the same on both sides of a teal pier: a beige strip, one wide bowed stack,
    # a beige shelf, two fins with small ledges in the gap between them, and windows at the end.
    par = lambda k, a, b: tuple(sorted((H(m0+k*a), H(m0+k*b))))
    huecos = []
    for k in (-1, 1):
        huecos += [(*par(k, .4, 10.6), K, alto-.1), (*par(k, 11.0, 12.05), K-1, alto+.9), (*par(k, 12.75, 16.05), K+.75, P[-1]+2.45)]
    muro(o, f, B, K-1, alto, huecos)
    ba(o.core, f, ('Concrete', 'cdebe7'), H(m0-.4), H(m0+.4), K, alto+.9, 0, 1.9)
    for k in (-1, 1):
        a, b = par(k, 12.75, 16.05)
        pila(o, f, a, b, P, .75, 2.45, B, 3, hondo=.15, vuelo=.05, medio=.45)
        a, b = par(k, .4, 10.6)
        logia(o, f, a, b, K, alto-.1, 1.1, Q)
        a, b = par(k, 1.65, 9.7)
        ventanal(o, f, a, b, P, 2.55, -1.1, 6)
        linea = bola(a, b, 2.7, 8, .05, .5)
        arco_ = balcones(o, f, linea, P, B, .3, .38, L, -1.1, 1.0, T)
        for y in P:
            pa(o.core, f, B, a+.3, b-.3, y-.28, y+.36, 1.6)
        ni(o.core, f, L, a+.3, b-.3, -1.1, 1.6, K-.28, False)
        cerca_ = f.sub([(u, d-.16) for u, d in linea])
        for y in P[1:]:  # some owners have glazed the balcony in
            if scene.rng.random() < .35:
                pa(o.mid, cerca_, HUECO, 0, cerca_.width, y+.3, y+t-.32)
                barras(o.near, cerca_, MARCO, [.05, *cerca_.knots, cerca_.width-.05], y+.4, y+t-.32, .03, .06)
                pa(o.near, cerca_, MARCO, 0, cerca_.width, y+2.0, y+2.06, .03)
        plano(o.mid, L, arco_.pts+[f.xz(b, -1.1), f.xz(a, -1.1)], alto-.1, False)
        pa(o.mid, arco_, B, 0, arco_.width, alto-.1, alto+.5)
        plano(o.mid, B, arco_.pts+[f.xz(b, 0), f.xz(a, 0)], alto+.5)
        for lo, hi, y0, y1, d in ((.4, 1.65, -.35, 1.4, .9), (9.7, 10.6, -.3, .85, .75)):
            a, b = par(k, lo, hi)
            for y in P:
                cajon(o, f, Q, a, b, y+y0, y+y1, -1.1, d, lados=False)
                pa(o.near, f, MARCO, a, b, y+2.5, y+2.56, -1.06)
                if lo > 5 and scene.rng.random() < .5:
                    equipo(o, f, a+.08, y+y1, .1, .7)
        for lo, hi in ((10.6, 11.0), (12.05, 12.45)):
            a, b = par(k, lo, hi)
            ba(o.core, f, B, a, b, K-1, alto+.9, 0, .9, abajo=False)
        a, b = par(k, 11.0, 12.05)
        logia(o, f, a, b, K-1, alto+.9, .5, B, L)
        s_ = f.sub(bola(a, b, 1.05, 4, .1, .5))
        for y in P:
            for h in (y-.35, y+1.0):
                pa(o.mid, f, B, a, b, h-.14, h, .1)
                pa(o.near, s_, B, 0, s_.width, h-.14, h)
                for z_, up in ((h, True), (h-.14, False)):
                    ni(o.near, f, B, a, b, -.5, .1, z_, up)
                    plano(o.near, B, s_.pts, z_, up)
    # Rounded corners: white bands with beige between them turn onto the side walls.
    for esq, lado_, k in (([(w-.9, e), (w-.27, e-.26), (w, e-.9)], lado_d, 1), ([(0, e-.9), (.27, e-.26), (.9, e)], lado_i, -1)):
        z = c.sub(esq)
        pa(o.core, z, Q, 0, z.width, K-1, alto)
        x0, x1 = (0, 3.6) if k > 0 else (lado_.width-4.0, lado_.width)
        pa(o.core, lado_, Q, x0, x1, K-1, alto)
        pa(o.core, lado_, B, *((3.6, lado_.width-5.3) if k > 0 else (0, lado_.width-4.0)), K-1, alto)
        for y in P+[alto]:
            pa(o.mid, z, B, 0, z.width, y-.55, y+.55, .05)
            ba(o.mid, lado_, B, x0, x1, y-.55, y+.55, 0, .05)
            ni(o.near, z, B, 0, z.width, 0, .05, y+.55)
            ni(o.near, z, B, 0, z.width, 0, .05, y-.55, False)
        if k > 0:
            ventanitas(o, lado_, 1.0, 2.9, P, .6, 2.35, cols=2)
            for y in P:
                if scene.rng.random() < .4:
                    equipo(o, lado_, 2.95, y+.7, .05, .6)
        else:  # the one storey seen without a window stays closed
            ventanitas(o, lado_, 14.6, 15.5, P[:2]+P[3:], .65, 2.3, cols=2)
            for y in P[1:]:
                if scene.rng.random() < .5:
                    equipo(o, lado_, 12.4, y+.75, .02, .8)
    lineas(o, lado_d, L, P, 3.6, lado_d.width-5.3)
    lineas(o, lado_i, L, P, 0, lado_i.width-4.0)
    # Back: two stacks of balconies with zigzag parapets, a fin between them and small windows.
    a1, a2 = (.35, 4.5), (6.5, 11.8)
    vanos = ((14.0, 15.4), (16.4, 17.8), (20.0, 21.0))
    muro(o, atras, B, K-1, alto, [(*a1, K, alto-.3), (*a2, K, alto-.3)])
    lineas(o, atras, L, P, 12.0)
    for a, b in (a1, a2):
        logia(o, atras, a, b, K, alto-.3, 1.2, L)
        ventanal(o, atras, a, b, P, 2.5, -1.2, 3)
        h = (b-a)/3
        balcones(o, atras, [(a, .05), (a+.15, .9), (a+h, 1.35), (b-h, .75), (b-.15, 1.35), (b, .05)], P, B, .25, .95, L, -1.2)
        for y in P:
            pa(o.core, atras, B, a+.1, b-.1, y-.2, y+.9, .5)
    ba(o.core, atras, B, 5.35, 5.7, K-1, alto+.9, 0, 1.1, abajo=False)
    # The corner stack also opens to the north-east, behind straight solid parapets.
    a, b = lado_d.width-5.2, lado_d.width-1.3
    muro(o, lado_d, B, K-1, alto, [(a, b, K, alto-.3)], a-.1)
    logia(o, lado_d, a, b, K, alto-.3, 1.1, L)
    ventanal(o, lado_d, a, b, P, 2.5, -1.1, 3)
    for y in P:
        cajon(o, lado_d, B, a, b, y-.25, y+.95, -.12, .12)
        ni(o.mid, lado_d, L, a, b, -1.1, -.12, y-.25, False)
        ni(o.near, lado_d, L, a, b, -1.1, -.12, y)
    for a, b in vanos:
        ventanitas(o, atras, a, b, P, 1.0, 2.1, cols=2)
    anillo = [c.xz(*a) for a in ((0, -18.57), (0, e-.9), (.27, e-.26), (.9, e), (w-.9, e), (w-.27, e-.26), (w, e-.9), (w, -18.57))]
    for x in (Curva(anillo+anillo[:1], True),):
        pa(o.core, x, B, 0, x.width, alto, alto+.9)
    azotea(o, anillo, alto+.9, B, .85)
    caja(o.core, c, B, 17.5, 28.0, alto+.05, alto+3.8, -18.3, -9.5)
    caja(o.mid, c, L, 19.5, 25.0, alto+3.8, alto+4.5, -16.5, -11)


crillon()


# w342631433 Regent: stacks of rounded parapets around a white block ----------------------
def regent():
    o = Torre('w342631433', 'Regent')
    B, L, G = ('Concrete', 'e6e6e0'), ('Concrete', 'cbc9be'), ('Concrete', 'dadad3')
    V = ('Glass', '3c3f3e')
    a, b, c = (343.32, -140.68), (351.05, -125.58), (365.78, -131.83)   # a and h are mapped corners
    g, h, kk = (371.47, -135.07), (364.93, -149.96), (362.9, -136.4)    # kk: inner corner of the plain east wall
    K, t, n = 15.3, 3.1, 25
    P = [K+t*k for k in range(n)]
    alto = K+t*n
    O_, S_ = Curva([a, b]), Curva([b, c])
    wo, ws = O_.width, S_.width
    cx, cz = 370.0, -132.8
    torreon = aro(cx, cz, 4.1, 255, -20, 25)
    gg = torreon.pts[-1]
    D = ('Concrete', 'd6d2c1')

    def apilado(linea, ventana, P_, cierre, lejos=2, antep=1.0, tapa=True):
        """Stack of solid rounded parapets with faceted glazing above each: both lines in plan points."""
        x, v = Curva(linea), Curva(ventana)
        planta = linea+cierre
        pa(o.core, v, V, 0, v.width, P_[0], P_[-1]+t)
        for y in P_:
            pa(o.mid, x, D, 0, x.width, y-.28, y+antep)
            plano(o.mid, L, planta, y-.28, False)
            ni(o.near, x, D, 0, x.width, -.16, 0, y+antep)
            dentro = [x.xz(u, -.16) for u in (0, *x.knots, x.width)]
            for p, q in zip(dentro, dentro[1:]):
                o.near.face(L, (*p, y+.1), (*q, y+.1), (*q, y+antep), (*p, y+antep))
            barras(o.near, v, L, [.05]+[u for j, u in enumerate(v.knots)]+[v.width-.05], y+.2, y+t-.28, .03, .1)
            for p, q in v.cortes(0, v.width):
                if q-p > 1.1:
                    barras(o.near, v, MARCO, [(p+q)/2], y+.9, y+t-.3, .025, .05)
            pa(o.near, v, MARCO, 0, v.width, y+2.15, y+2.21, .03)
        # Far chords sit inside the curve.
        i = [0, *x.knots, x.width]
        js = [i[round(k*(len(i)-1)/lejos)] for k in range(lejos+1)]
        y0 = Curva([x.xz(u, -.18) for u in js])
        for y in P_:
            pa(o.core, y0, D, 0, y0.width, y-.2, y+antep-.05)
        if tapa:
            y = P_[-1]+t
            pa(o.mid, x, D, 0, x.width, y-.28, y+.5)
            plano(o.mid, L, planta, y-.28, False)
            plano(o.mid, D, planta, y+.5)
        return x

    # Corner stack: rounded parapets from the west window round to the south bay, and back to the wall in a curve.
    linea = [O_.xz(wo-1.7, 0), O_.xz(wo-1.62, .85), O_.xz(wo-1.0, 1.4), O_.xz(wo-.1, 1.55), (b[0]-1.15, b[1]+1.25), S_.xz(.5, 1.65),
             S_.xz(2.1, 1.6), S_.xz(3.2, 1.05), S_.xz(3.8, .4), S_.xz(4.4, .03)]
    vidrio = [S_.xz(.45, .0), S_.xz(.5, .95), S_.xz(2.1, .95), S_.xz(3.7, 0)]
    apilado(linea, vidrio, P, [b], 3)
    ventanitas(o, O_, wo-1.35, wo-.45, P, 1.0, 2.55)
    # West wall: the corner window, a wide plain wall, a column of small balconies, a pier and a second bay.
    pa(o.core, O_, G, 0, wo, 15.2, alto)
    calado(o, O_, G, 0, wo, o.pie, 15.2, ((wo-9, wo-5.3, ((10.2, 11.9), (13.3, 14.95))), (wo-4.7, wo-.95, ((10.2, 11.9), (13.3, 14.95)))))
    lineas(o, O_, L, P, 0, 7.4, .04, .06)
    u = wo-5.1
    ventanitas(o, O_, u, u+.95, P, .9, 2.5)
    for y in P:
        s_ = O_.sub(bola(u-.3, u+1.3, .7, 4, .02, .5))
        pa(o.mid, s_, D, 0, s_.width, y-.2, y+.9)
        plano(o.mid, L, s_.pts, y-.2, False)
        plano(o.near, D, s_.pts, y+.9)
    u = wo-8.9
    apilado([O_.xz(u+k, d) for k, d in bola(0, 3.0, 1.3, 6, .0, .5)], [O_.xz(u+k, d) for k, d in ((.15, 0), (.7, .8), (2.3, .8), (2.85, 0))], P, [], 2)
    # South wall with slit windows, and two bays that meet in an S.
    pa(o.core, S_, B, 0, ws, 15.2, alto)
    calado(o, S_, B, 0, ws, o.pie, 15.2, ((.95, 4.1, ((10.2, 11.3), (13.3, 14.95))), (6.1, 11.5, ((10.15, 11.35), (13.5, 15.1))), (12.2, 15.6, ((10.15, 11.35), (13.4, 15.0)))))
    ventanitas(o, S_, 5.5, 6.8, P, 1.6, 2.1, cols=2)
    barras(o.near, S_, L, [6.15], K, alto, .012, .03)
    ese = [(9.2, 0), (9.3, .7), (9.8, 1.15), (11.4, 1.2), (11.9, .95), (12.3, 1.1), (12.9, 1.75), (14.2, 1.85), (15.3, 1.5), (15.7, .9)]
    sv = [(9.5, 0), (9.9, .7), (11.5, .7), (12.2, .1), (13.2, .6), (14.6, .6), (15.3, .05)]
    apilado([S_.xz(*q) for q in ese], [S_.xz(*q) for q in sv], P, [S_.xz(15.7, 0)], 4)
    apilado(aro(cx, cz, 5.0, 255, -20, 21).pts, torreon.pts, [K-t]+P, [(cx, cz)], 4)
    # East of the round bay no photo shows the wall: plain.
    for p, q in ((gg, kk), (kk, h)):
        f = Curva([p, q])
        pa(o.core, f, G, 0, f.width, o.pie, alto)
    # North front on the mapped line, from the east: a faceted balcony stack, a grey wall set back with a narrow and
    # a wide window, a plain pier with tiny vents and a window column, a slot with small boxes, a second window column.
    N_ = Curva([h, a])
    x0, x1, x2, x3 = .05, 3.35, 8.1, 15.85
    pa(o.core, N_, G, 0, x1, o.pie, alto)
    apilado([N_.xz(*q) for q in ((x0, .02), (1.0, .9), (x1-.05, .9), (x1, .02))],
            [N_.xz(*q) for q in ((x0+.1, 0), (1.1, .45), (x1-.15, .45), (x1-.1, 0))], P, [], 3)
    pa(o.core, N_, G, x1, x2, o.pie, alto, -.5)
    la(o.core, N_, B, x2, o.pie, alto, -.5, 0)
    la(o.core, N_, G, x1, o.pie, alto, -.5, 0, False)
    ventanitas(o, N_, 4.35, 4.95, P, 1.0, 2.3, -.5)
    ventanitas(o, N_, 5.4, 6.5, P, .9, 2.3, -.5, 2)
    bajo_c = alto-3.5                       # underside of the boxed cornice
    muro(o, N_, B, 11.9, alto, [(13.2, 15.2, K+.9, P[-1]+2.3), (15.9, 17.9, K, bajo_c), (18.8, 20.9, K+.5, P[-2]+2.25)], x2)
    pa(o.core, N_, B, x2, N_.width, o.pie, 11.9)
    ventanitas(o, N_, 9.8, 10.15, P, 1.3, 1.8)
    pila(o, N_, 13.2, 15.2, P, .9, 2.3, B, 2)
    pila(o, N_, 18.8, 20.9, P[:-1], .5, 2.25, B, 2, medio=.5)
    logia(o, N_, 15.9, 17.9, K, bajo_c, .7, L)
    for y in P[:-1]:
        cajon(o, N_, L, 16.35, 17.9, y-.15, y+1.0, -.7, -.08)
        pa(o.near, N_, L, 15.9, 17.9, y+2.45, y+2.6, -.68)
    ba(o.core, N_, B, x3, N_.width, bajo_c, alto+1.0, 0, 1.1)
    for u, v, y0, y1 in ((16.9, 18.9, alto-.75, alto-.4), (20.5, N_.width-.25, alto-2.3, alto-.75)):
        pa(o.mid, N_, HUECO, u, v, y0, y1, 1.12)
        barras(o.near, N_, MARCO, sitios(u, v, .8), y0, y1, 1.14)
    for x in (Curva([a, b]), Curva([b, c]), Curva([gg, kk]), Curva([kk, h]), N_.sub([(0, 0), (x3, 0)])):
        pa(o.core, x, B, 0, x.width, alto, alto+1)
        ba(o.mid, x, B, 0, x.width, alto+.85, alto+1.0, 0, .12, lados=False)
    plano(o.core, SUELO, [a, b, c, (cx, cz), gg, kk, h], alto+.05)
    techo = aro(cx, cz, 5.0, 255, -20, 21)
    pa(o.core, techo, B, 0, techo.width, alto+.5, alto+1)
    plano(o.core, SUELO, techo.pts+[(cx, cz)], alto+.95)
    # The pier rises two storeys more, with one more window.
    caja(o.core, N_, B, x2, x3-.03, alto+.06, alto+6.3, -5.4, .02)
    ventanitas(o, N_, 13.2, 15.2, [alto], .9, 2.3, .02, 2)
    ventanitas(o, N_, 9.8, 10.15, [alto, alto+t], 1.3, 1.8, .02)
    # Podium: white wall with long dark openings behind solid parapets, and a low wing to the north-east.
    bajo = ccw([g, h, kk])
    plano(o.core, SUELO, bajo, 11.0)
    f = Curva([g, h])
    pa(o.core, f, B, 0, f.width, o.pie, 11.0)
    for y in (8.85, 11.95):
        x = Curva(linea)
        planta = linea+[b]
        pa(o.core, x, D, 0, x.width, y, y+1.35)
        plano(o.mid, L, planta, y, False)
        plano(o.mid, L, planta, y+1.35)
    for y, u0, u1, u2, d in ((8.95, 9.6, 12.5, 15.9, .6), (12.0, 9.2, 12.1, 15.9, .75)):
        ba(o.mid, S_, D, u0, u1, y, y+1.35, 0, d)
        ba(o.mid, S_, D, u1, u2, y-.05, y+1.35, 0, d+.55)
    for y in (4.9, 5.8, 6.7, 7.6):
        ba(o.near, S_, L, 0, 5.6, y, y+.03, 0, .02)
    pa(o.mid, S_, ('Concrete', 'd2d4d0'), 6.3, 9.8, 3.6, 6.7, .03)
    for y in (4.3, 4.9, 5.5, 6.1):
        pa(o.near, S_, GRIS, 6.3, 9.8, y, y+.03, .045)
    pa(o.mid, S_, NEGRO, 10.5, 15.6, 3.4, 6.8, .03)
    x = aro(cx, cz, 4.15, 255, -20, 25)
    pa(o.core, x, ('Concrete', 'a9a69c'), 0, x.width, o.pie, K-t)
    # Thin canopy: it leaves the wall near the corner, curves out over the drive and runs east.
    linea = [(3.6, .04), (3.9, .7), (8.0, .95), (11.6, 1.5), (13.8, 2.9), (15.6, 5.2), (17.4, 7.6), (19.4, 7.9), (21.8, 8.0), (24.0, 7.6), (25.4, 6.4), (26.0, 4.5)]
    k = S_.sub(linea)
    cierre = [(cx, cz), S_.xz(15.5, .04)]
    pa(o.core, k, B, 0, k.width, 7.0, 7.3)
    pa(o.mid, k, B, 0, k.width, 7.3, 7.55, .1)
    ni(o.near, k, L, 0, k.width, 0, .1, 7.3, False)
    ni(o.near, k, L, 0, k.width, -.15, .1, 7.55)
    plano(o.mid, L, k.pts+cierre, 7.0, False)
    plano(o.core, L, k.pts+cierre, 7.5)
    f = Curva([S_.xz(-.5, 3.6), S_.xz(5.0, 4.0)])
    y = scene.walk_y(*f.xz(3))
    caja(o.mid, f, ('Concrete', 'd7d4c8'), 0, 5.4, y-.5, y+.7, -1.3, 0)
    seto(o, f, .15, 5.25, -1.2, -.1, y+.55, .8)
    x = S_.xz(8.5, 4.4)
    palma(o, *x, scene.walk_y(*x), 2.6, 1.9)


regent()


# w336197257 Maresias: sand tower with slab ledges over a pink-brown podium ---------------
def maresias():
    o = Torre('w336197257', 'Maresias')
    B, L, R = ('Concrete', 'ebdfc8'), ('Concrete', 'd3c1a1'), ('Concrete', 'bd9a82')
    C, N = ('Concrete', 'a88069'), ('Concrete', 'dcc9ae')
    A, S, H = (316.96, -97.43), (289.63, -74.7), (291.64, -127.88)
    K, t, n = 9.8, 3.15, 25
    P = [K+t*k for k in range(n)]
    alto = K+t*n
    e = Curva([S, A])
    w = 31.1                                  # the street corner stands here, short of the mapped one
    x0, d0, fondo = w-26, -1.6, -27.6
    f = e.sub([(x0, d0), (w, d0)])
    ne = e.sub([(w, d0), (w, fondo)])
    no = e.sub([(w, fondo), (x0, fondo)])
    so = e.sub([(x0, fondo), (x0, d0)])
    # Street side: a wide window bay beside the corner, then narrow columns and bays between projecting hoods.
    anchas, chicas = ((3.2, 6.8), (12.2, 15.8), (19.9, 24.8)), ((1.2, 2.1), (8.2, 9.1), (10.0, 10.9), (17.6, 18.6))
    muro(o, f, B, K-1, alto, [(a, b, K+.6, P[-1]+2.35) for a, b in anchas])
    for a, b in anchas:
        pila(o, f, a, b, P, .6, 2.35, B, 4 if b > 20 else 3, medio=.8, hondo=.2, tela=.15)
        for y in P[1:]:
            ba(o.mid, f, L, a-.15, b+.15, y-.15, y+.1, 0, .32)
    for a, b in chicas:
        ventanitas(o, f, a, b, P, .9, 2.35, repisa=L)
    for y in P+[alto]:
        for a, b in ((0, 3.0), (7.0, 12.0), (16.0, 19.4)):
            ba(o.mid, f, L, a, b, y-.18, y, 0, .6)
    # North-east: blank framed panels between slab edges, one small vent per storey near the street and two windows near the back corner.
    m = ne.width
    pa(o.core, ne, L, .8, m-.6, K-1, alto, -.3)
    pa(o.core, ne, B, 0, m, o.pie, K-1)
    for u, v in ((0, .8), (m-.6, m)):
        pa(o.core, ne, B, u, v, K-1, alto)
    la(o.mid, ne, B, .8, K-1, alto, -.3, 0, False)
    la(o.mid, ne, B, m-.6, K-1, alto, -.3, 0)
    for y in P+[alto]:
        pa(o.core, ne, B, .8, m-.6, y-.5, min(y+.2, alto))
        ni(o.mid, ne, B, .8, m-.6, -.3, 0, y-.5, False)
        if y < alto:
            ni(o.near, ne, B, .8, m-.6, -.3, 0, y+.2)
    ventanitas(o, ne, 3.9, 4.9, P, 2.05, 2.62, -.3)
    ventanitas(o, ne, 21.0, 22.2, P, .9, 2.15, -.3)
    ventanitas(o, ne, 23.1, 24.6, P[:-2], .9, 2.15, -.3, 2)
    ventanitas(o, ne, 23.1, 25.3, P[-2:], .9, 2.15, -.3, 3)
    for i in range(16):
        ba(o.near, ne, B, .6+i*.55, .9+i*.55, 8.4, 9.2, 0, .12)
    # Back: pairs of small windows. South-west has no photo.
    pa(o.core, no, B, 0, no.width, o.pie, alto)
    for u in (2.2, 4.0, 9.6, 11.4, 17.0, 18.8):
        ventanitas(o, no, u, u+.95, P, 1.1, 2.35)
    pa(o.core, so, B, 0, so.width, K-1, alto)
    anillo = [e.xz(x0, d0), e.xz(w, d0), e.xz(w, fondo), e.xz(x0, fondo)]
    for x in (f, ne, no, so):
        pa(o.core, x, B, 0, x.width, alto, alto+1)
    azotea(o, anillo, alto+1, B, .95)
    caja(o.core, f, B, 9, 18, alto+.05, alto+3.6, -16, -8)
    # Podium over the mapped outline south-west of the tower, with a railed terrace; a low plain strip north-east of it.
    todo = Polygon(o.ring)
    corte = Polygon([e.xz(w, 9), e.xz(w, -60), e.xz(w+20, -60), e.xz(w+20, 9)])
    bajo = ccw(max(get_parts(todo.intersection(corte)), key=lambda q: q.area).exterior.coords)
    bloque(o, N, bajo, o.pie, 3.2)
    r = ccw(max(get_parts(todo.difference(corte)), key=lambda q: q.area).exterior.coords)
    alto_p = K-.95
    for p, q in zip(r, r[1:]+r[:1]):
        x = Curva([q, p])
        m = x.xz(x.width/2)
        u, d = (m[0]-S[0])*(A[0]-S[0])/35.55+(m[1]-S[1])*(A[1]-S[1])/35.55, 0
        if abs(Polygon([S, A, x.xz(x.width/2)]).area) < .5 or u > w-.3:
            continue
        pa(o.core, x, N, 0, x.width, o.pie, alto_p)
        pa(o.mid, x, L, 0, x.width, alto_p-.25, alto_p, .1)
        baranda(o.near, x, MARCO, 0, x.width, alto_p, 1.0, -.15, .2)
    plano(o.core, SUELO, r, alto_p)
    pa(o.core, Curva([e.xz(w, 0), e.xz(w, d0)]), N, 0, -d0, o.pie, alto_p)
    # Pink-brown street wall: the upper part stands forward over a darker base, under a pale cornice with four curved ribs.
    v0 = w-9.1
    pa(o.core, e, ('Concrete', '9c7862'), v0, w, o.pie, 3.3)
    ba(o.core, e, R, v0, w, 3.3, 8.7, 0, .3, arriba=False, abajo=False)
    ni(o.mid, e, R, v0, w, 0, .3, 3.3, False)
    ba(o.mid, e, N, v0, w, 8.7, alto_p, 0, .55)
    seto(o, e, x0+10, v0-.1, -.9, .2, alto_p, .9)
    # West of it the terrace is open below: a railed parapet over the street on square columns, dark behind.
    bajo_t, sombra = 8.3, ('Concrete', '574a41')
    linea = [(.3, 0), (6.5, 0), (6.5, 3.7), (8.5, 3.7), (8.7, 1.9), (v0, 1.9), (v0, .55)]
    k = e.sub(linea)
    pa(o.core, k, N, 0, k.width, bajo_t, alto_p+.75)
    ni(o.mid, k, N, 0, k.width, -.2, 0, alto_p+.75)
    pa(o.near, k, MARCO, 0, k.width, alto_p+1.15, alto_p+1.22, -.1)
    for u in sitios(.15, k.width-.15, 2.3):
        pilar(o.near, L, k, u, -.1, .3, alto_p+.75, alto_p+1.3)
    for u, v in zip([0, *k.knots], [*k.knots, k.width]):
        o.near.face(N, k.at(u, alto_p, -.2), k.at(v, alto_p, -.2), k.at(v, alto_p+.75, -.2), k.at(u, alto_p+.75, -.2))
    planta = [e.xz(*q) for q in linea[1:-1]]+[e.xz(v0, 0)]
    plano(o.core, SUELO, planta, alto_p)
    plano(o.core, L, planta+[e.xz(v0, -4), e.xz(.3, -4), e.xz(.3, 0)], bajo_t, False)
    pa(o.core, e, sombra, .3, v0, o.pie, bajo_t, -4)
    la(o.core, e, sombra, v0, o.pie, bajo_t, -4, 0)
    la(o.core, e, sombra, .3, o.pie, bajo_t, -4, 0, False)
    plano(o.mid, SUELO, [e.xz(u, d) for u, d in ((.3, 0), (v0, 0), (v0, -4), (.3, -4))], o.alza+.05)
    for u in (10.0, 17.0):
        pilar(o.mid, N, e, u, 1.3, .7, o.pie, bajo_t)
    for u in (w-6.9, w-4.7, w-2.5, w-.3):
        perfil = [(4.4, .5), (6.0, .58), (7.6, .7), (9.3, .95)]
        for (y, d), (y2, d2) in zip(perfil, perfil[1:]):
            for v, izq in ((u, True), (u+.26, False)):
                pts = [e.at(v, y, d), e.at(v, y, .3), e.at(v, y2, .3), e.at(v, y2, d2)]
                o.mid.face(N, *(pts if izq else pts[::-1]))
            o.mid.face(N, e.at(u+.26, y, d), e.at(u, y, d), e.at(u, y2, d2), e.at(u+.26, y2, d2))
        ni(o.mid, e, N, u, u+.26, .3, .95, 9.3)
    # Entrance canopy: brown fascia over a white edge, white soffit with round lights, two piers, a planter in front.
    linea = [(w-9.2, .3), (w-7.0, 4.4), (w+.2, 4.4), (w+.2, .0)]
    k = e.sub(linea)
    planta = [e.xz(*q) for q in linea]
    claro = ('Concrete', 'efece4')
    pa(o.core, k, C, 0, k.width, 3.75, 4.4)
    pa(o.mid, k, claro, 0, k.width, 3.27, 3.75, .0)
    pa(o.near, k, N, 0, k.width, 4.32, 4.42, .05)
    plano(o.mid, claro, planta, 3.27, False)
    plano(o.core, N, planta, 4.4)
    for u in (w-7.6, w-.6):
        pilar(o.mid, C, e, u, 2.6, .75, -.4, 3.3)
    for u, d in ((w-6.4, 1.4), (w-5.2, 3.4), (w-3.0, 1.4), (w-1.6, 3.4)):
        poste(o.near, ('Glass', 'e9e4d4'), *e.xz(u, d), .16, 3.15, 3.3, 6)
    pa(o.mid, e, HUECO, w-6.8, w-1.2, .1, 2.9, .03)
    barras(o.near, e, MARCO, sitios(w-6.8, w-1.2, 1.4), .1, 2.9, .05)
    k = e.sub([(w-14, 1.0), (w-13, 3.3), (w-9.6, 4.6), (w-7.9, 4.7), (w-7.7, 3.0)])
    pa(o.mid, k, ('Concrete', 'a9795f'), 0, k.width, -.4, .7)
    plano(o.mid, GRIS, k.pts, .65)
    seto(o, e, w-12.4, w-9.8, 1.6, 3.2, .65, .8)
    seto(o, e, w-9.8, w-8.1, 2.4, 4.3, .65, .7)
    for u, d in ((2.5, -4), (3.2, -9), (2.2, -14)):
        palma(o, *e.xz(u, d), alto_p, 2.6, 1.7)


maresias()


scene.build('Siete torres del lado oeste de Punta Paitilla', limit=130000, far_limit=7000)
