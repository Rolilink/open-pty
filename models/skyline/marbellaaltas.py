# SPDX-License-Identifier: GPL-3.0-or-later
"""Marbella · Torres altas: P.H. Ultramar Plaza, P.H. Solimar, P.H. Alfil, Royal Center y P.H. Vista Bella Plaza.

Mapped: lots, outlines, tower parts and storey tags come from OpenStreetMap.
Measured: storey pitch, bay positions, roof edges and heights come from open Mapillary
captures. Camera tilt and position were solved against the mapped corners, with two to
five captures per tower. The roof error is about 1 m for Ultramar, Solimar, Alfil and
Royal Center and 3 m for Vista Bella. Vista Bella stands on a plan solved from the
captures: its two north blocks reach about 5 m further north than the mapped outline.
Its end walls have 17 rows of windows over the podium and the chevron 16. The map cuts
the corners of the Royal Center towers; the two northern ones are built sharp, as the
captures show them. Solimar's storeys read 2.46 m on the north and east sides and 2.76 m
on the south side; 2.58 m is built, so window rows may sit up to 1.7 m off low on the
south side.
One open photo from a high floor shows the roofs and the court of Royal Center. Its camera
was solved to about 0.3 m on the ground; basin, fence, gate house and lane canopies are
placed with it, and the south end of the entry canopy (error about 1 m) with one capture.
Estimated: depth of recesses and balconies, colours in shade, which storeys carry an air
conditioner, the level of the parking decks, and the edges of the unmapped podiums of
Ultramar and Vista Bella.
Faces and roofs that no capture shows stay plain. Signs are blank panels.
Heights count from the floor of each building; Y() turns metres over the datum into them.
Helpers from `ALTO` to `repisa` adapted from crestaaltas.py (GPL-3.0-or-later).
"""
from math import cos, dist, hypot, pi, sin
from pathlib import Path
import sys

from shapely import Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, polygons
from street_fronts import Front, shade
import street_flora as flora

scene = Scene(__file__, 1604)
ALTO = 3.1
ESTRECHO = 5.3
HUECO, NEGRO = ('Glass', '272d31'), ('Metal', '2f3234')
MARCO, BARRA = ('Metal', '3d4244'), ('Metal', 'd9dad6')
SUELO = ('Concrete', 'a5a198')
CALADO = ('Glass', '4b5357')
CORTINAS = [('Glass', c) for c in ('4a4f4e', '5b5a52', '3b4a50', '6a675d')]


def ccw(points):
    return [tuple(p) for p in orient(Polygon(points), 1).exterior.coords][:-1]


class Torre:
    """One building: three detail levels, a floor and its mapped outline."""
    def __init__(self, ref, name):
        self.core = scene.part('Torres', f'{name} · {ref}')
        self.mid = scene.part('Torres', f'Mid Relieve {name} · {ref}')
        self.near = scene.part('Detalle de torres', f'Near Detalle {name} · {ref}')
        self.ring = ccw(scene.data[ref]['points'])
        levels = [scene.walk_y(*p) for p in self.ring]
        self.floor = (min(levels)+max(levels))/2
        self.pie = min(levels)-.6-self.floor
        scene.counts['edificios'] += 1

    def frentes(self, ring=None):
        ring = ccw(ring or self.ring)
        return [Front(self.core, self.near, p, q, self.floor) for p, q in zip(ring, ring[1:]+ring[:1])]

    def cara(self, p, q):
        """Front between two plan points, p on its right as seen from the street."""
        return Front(self.core, self.near, p, q, self.floor)

    def plano(self, part, color, ring, y, up=True):
        for poly in polygons(Polygon(ring)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                if ((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) < 0) == up:
                    q, r = r, q
                part.face(color, *[(*c, self.floor+y) for c in (p, q, r)])

    def masa(self, ring, y0, y1, pared, abiertas=(), pretil=1.1, techo=SUELO, bajo=None, tope=None):
        """Volume with quiet walls, except the edges listed in abiertas, with roof and parapet."""
        assert list(ring) == ccw(ring), ccw(ring)
        caras = self.frentes(ring)
        for i, f in enumerate(caras):
            if i not in abiertas:
                f.quad(pared, 0, f.width, y0, y1)
        if bajo:
            self.plano(self.core, bajo, ring, y0+.07, False)
        if techo:
            self.plano(self.core, techo, ring, y1-pretil)
        dentro = list(Polygon(ring).buffer(-.25, join_style='mitre').exterior.coords)[:-1]
        if pretil and techo and len(dentro) == len(ring):
            dentro = ccw(dentro)
            k = min(range(len(ring)), key=lambda j: dist(dentro[j], ring[0]))
            dentro, a = dentro[k:]+dentro[:k], self.floor+y1
            for p, q, r, s in zip(ring, ring[1:]+ring[:1], dentro[1:]+dentro[:1], dentro):
                self.core.face(tope or pared, (*p, a), (*q, a), (*r, a), (*s, a))
                self.mid.face(pared, (*r, a-pretil), (*s, a-pretil), (*s, a), (*r, a))
        return caras


# Shared pieces. (u, d) pairs are metres along a front and outward from it. ---
def zona(f, *points):
    return [f.at(u, 0, d)[:2] for u, d in points]


def rect(f, u0, u1, d0, d1):
    return zona(f, (u0, d0), (u1, d0), (u1, d1), (u0, d1))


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


def perfiles(part, f, color, us, hs, d, w=.06, e=.055):
    """Window frame with depth: uprights at us and rails at hs, between the outer ones."""
    (u0, *_, u1), (y0, *_, y1) = us, hs
    for u in us:
        f.quad(color, u-w/2, u+w/2, y0, y1, d+e, part)
        lado(part, f, color, u-w/2, y0, y1, d, d+e)
        lado(part, f, color, u+w/2, y0, y1, d, d+e, False)
    for y in hs:
        f.quad(color, u0, u1, y-w/2, y+w/2, d+e+.006, part)
        techo(part, f, color, u0, u1, d, d+e, y+w/2, True)
        techo(part, f, color, u0, u1, d, d+e, y-w/2)


def pasos(a, b, paso, ends=True):
    """Even stations between two limits."""
    n = max(1, round((b-a)/paso))
    return [a+(b-a)*i/n for i in range(0 if ends else 1, n+1 if ends else n)]


def techo(part, f, color, u0, u1, d0, d1, y, up=False):
    """Level face under a canopy, or on top of one."""
    pts = [f.at(u, y, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
    part.face(color, *(pts if up else reversed(pts)))


def muro(o, f, color, y0, y1, huecos=(), u0=0, u1=None, d=0):
    """Wall around tall openings (u0, u1, y0, y1, depth), with their reveals."""
    u1 = f.width if u1 is None else u1
    filas = sorted({y0, y1, *[y for h in huecos for y in h[2:4] if y0 < y < y1]})
    for lo, hi in zip(filas, filas[1:]):
        u = u0
        for a, b in sorted((h[0], h[1]) for h in huecos if h[2] <= lo+1e-6 and h[3] >= hi-1e-6)+[(u1, u1)]:
            if a-u > .004:
                f.quad(color, u, a, lo, hi, d)
            u = max(u, b)
    for a, b, lo, hi, r in huecos:
        part = o.core if r > .35 else o.mid  # shallow reveals do not show from afar
        lado(part, f, color, a, lo, hi, d-r, d, False)
        lado(part, f, color, b, lo, hi, d-r, d)
        for y, up in ((lo, True), (hi, False)):
            techo(part, f, color, a, b, d-r, d, y, up)


def lamina(o, f, vidrio, color, u0, u1, y0, y1, g, ancha):
    """Sheet of glass behind a stack. Narrow stacks get a blended tone in the far mesh instead of their slabs."""
    if ancha:
        f.quad(vidrio, u0, u1, y0, y1, g)
    else:
        a, b = (int(c[1], 16) for c in (vidrio, color))
        f.quad((vidrio[0], ''.join(f'{((a >> s & 255)+(b >> s & 255))//2:02x}' for s in (16, 8, 0))), u0, u1, y0, y1, g-.06)
        f.quad(vidrio, u0, u1, y0, y1, g, o.mid)


def franja(o, f, u0, u1, P, alf, dintel, color, cols=2, vuelo=0, hondo=.18, d=0, vidrio=HUECO, marco=MARCO, parte=.14, medio=False, lejos=True):
    """Stack of windows over the floors P: one tall sheet of glass in a recess,
    spandrels (flush, or bands that project by vuelo), frames and a few curtains."""
    g, alto = d-hondo, (P[1]-P[0] if len(P) > 1 else ALTO)
    lejos = lejos and u1-u0 > ESTRECHO
    lamina(o, f, vidrio, color, u0, u1, P[0]+alf, P[-1]+dintel, g, lejos)
    for a, c in zip(P, P[1:]):
        if lejos:
            f.quad(color, u0, u1, a+dintel, c+alf, d+vuelo-.06 if vuelo else d-.06)
        banda(o.mid, f, color, u0, u1, a+dintel, c+alf, g, d+vuelo, bool(vuelo))
    us = pasos(u0, u1, (u1-u0)/cols)
    for y in P:
        perfiles(o.near, f, marco, [u0+.03, *us[1:-1], u1-.03], [y+alf+.03, *([y+alf+(dintel-alf)*.32] if medio else []), y+dintel-.03], g+.01)
        for a, b in zip(us, us[1:]):
            if scene.rng.random() < parte:
                f.quad(scene.rng.choice(CORTINAS), a, b, y+alf, y+dintel, g+.025, o.near)
    return u0, u1, P[0]+alf, P[-1]+dintel, hondo


def antepecho(o, f, color, linea, y, alto, grueso=.12, bajo=.22, losa_c=None, pies=0):
    """Slab edge and solid parapet along a line of (u, d) points that starts and ends at pies."""
    fuera = [(linea[0][0], pies), *linea, (linea[-1][0], pies)]
    losa(o.mid, f, losa_c or color, fuera, y-bajo, y)
    if alto:
        a, b = linea[0][0], linea[-1][0]
        dentro = [(min(max(u, a+grueso), b-grueso), d-grueso) for u, d in linea]
        cinta(o.mid, f, color, fuera, y, y+alto)
        for (p, q), (r, s) in zip(zip(linea, linea[1:]), zip(dentro, dentro[1:])):
            o.near.face(color, *[f.at(u, y+alto, d) for u, d in (r, s, q, p)])


def shade_c(color, k):
    return color[0], shade(color[1], k)


def logia(o, f, u0, u1, P, color, prof=1.3, vuelo=.5, alto=.95, linea=None, tope=2.75, puertas=3, d=0, vidrio=HUECO, losa_c=None, reja=None, cerradas=0, huecos=0):
    """Stack of recessed balconies with slab edges and parapets. linea: front edge in (u, d).
    reja: railing colour instead of a solid parapet. cerradas: share glazed in by their owners.
    huecos: square holes in the last stretch of the parapet."""
    piso = P[1]-P[0]
    L = linea or [(u0+.02, d+vuelo), (u1-.02, d+vuelo)]
    ancha = u1-u0 > 4.4
    lamina(o, f, vidrio, color, u0, u1, P[0], P[-1]+tope, d-prof, ancha)
    k = sum(e for _, e in L)/len(L)-.06
    lejos = [(L[0][0], k), (L[-1][0], k)]
    for y in P:
        if ancha:
            cinta(o.core, f, losa_c or color, lejos, y-.2, y+(0 if reja else alto))
        antepecho(o, f, color, L, y, 0 if reja else alto, losa_c=losa_c, pies=d-prof+.01)
        if reja:
            for h in (.35, .6, .85, 1.05):
                cinta(o.near, f, reja, [(u, e-.05) for u, e in L], y+h-.05, y+h+.03)
            rayas(o.near, f, reja, pasos(u0+.06, u1-.06, .34), y, y+1.05, L[0][1]-.04, .035)
        us = pasos(u0, u1, (u1-u0)/puertas)
        rayas(o.near, f, MARCO, us[1:-1], y, y+tope-.1, d-prof+.05, .08)
        f.quad(MARCO, u0, u1, y+2.25, y+2.32, d-prof+.06, o.near)
        f.quad(shade_c(color, .86), u0, u1, y+tope-.05, y+piso-.21, d-prof+.03, o.mid)
        if scene.rng.random() < cerradas:
            a = [(u, e-.14) for u, e in L]
            cinta(o.mid, f, scene.rng.choice(CORTINAS), a, y+alto, y+piso-.22)
            if huecos:
                rayas(o.near, f, BARRA, pasos(a[-2][0], a[-1][0]-.04, 1.0), y+alto, y+piso-.22, a[-1][1]+.02, .08)
        for i in range(huecos):
            c = L[-2][0]+(L[-1][0]-L[-2][0])*(i+.5)/huecos
            f.quad(CALADO, c-.2, c+.2, y+.3, y+.7, L[-1][1]+.012, o.mid)
    return u0, u1, P[0]-.05, P[-1]+tope, prof


def balcon(o, f, u0, u1, P, color, vuelo=1.1, alto=.95, n=6, w=1.5, d=0):
    """Small bowed balconies in front of a wall, each with a dark door behind."""
    L = [(u0+(u1-u0)*i/n, d+vuelo*(1-abs(2*i/n-1)**2.6)+.02) for i in range(n+1)]
    for y in P:
        f.quad(HUECO, (u0+u1-w)/2, (u0+u1+w)/2, y, y+2.25, d+.06, o.mid)
        f.quad(color, u0+.2, u1-.2, y-.18, y+alto-.03, d+vuelo*.6, o.mid)
        antepecho(o, f, color, L, y, alto, .1, .2, pies=d+.01)


def aparte(linea, e):
    """Line of (u, d) points moved e metres outward, with mitred corners."""
    normales = [((b-g)/dist((a, b), (c, g)), (c-a)/dist((a, b), (c, g))) for (a, b), (c, g) in zip(linea, linea[1:])]
    out = []
    for i, (u, d) in enumerate(linea):
        (a, b), (c, g) = normales[max(0, i-1)], normales[min(len(normales)-1, i)]
        k = e*min(1.6, 2/max(.4, 1+a*c+b*g))/2
        out.append((u+(a+c)*k, d+(b+g)*k))
    return out


def faja(o, f, color, linea, y0, y1, vuelo=.2, part=None):
    """Plain band along a line of (u, d) points."""
    losa(part or o.core, f, color, [linea[0], *aparte(linea, vuelo), linea[-1]], y0, y1)


def suelo(o, f, u, d):
    """Ground under a point of a front, above the floor of the building."""
    return scene.walk_y(*f.at(u, 0, d)[:2])-o.floor


def ventanitas(o, f, us, P, y, w=.5, h=.6, d=0, marco=None):
    """Small square windows that the far wall leaves out."""
    for p in P:
        for u in us:
            f.quad(HUECO, u-w/2, u+w/2, p+y, p+y+h, d+.06, o.mid)
            if marco:
                for a, b, c, e in ((u-w/2-.06, u+w/2+.06, p+y-.07, p+y), (u-w/2-.06, u+w/2+.06, p+y+h, p+y+h+.07)):
                    f.quad(marco, a, b, c, e, d+.08, o.near)


def palma(t, x, z, high, r, fronds=15):
    """Palm on the ground at a plan point."""
    flora.palm(scene, t.near, t.mid, x, z, scene.walk_y(x, z), high, fronds, r)


def seto(t, f, u0, u1, d, y, w=.7, h=.8):
    """Clipped hedge along a front."""
    flora.hedge(scene, t.near, [f.at(u, 0, d)[:2] for u in (u0, u1)], lambda x, z: t.floor+y, w, h)


def anillo(ref):
    """Mapped outline of a shaft, counter-clockwise."""
    return ccw(scene.data[ref]['points'])


def plantas(y, n, alto):
    return [y+alto*i for i in range(n)]


def cara(o, izq, der):
    """Front between its left and right end as seen from outside."""
    return o.cara(der, izq)


def planos(o, f, color, y0, y1, zonas):
    """Wall in several depths: (u0, u1, d, openings), left to right, with the returns between them."""
    antes = None
    for u0, u1, d, huecos in zonas:
        muro(o, f, color, y0, y1, huecos, u0, u1, d)
        if antes is not None and abs(d-antes) > .02:
            lado(o.core, f, color, u0, y0, y1, min(d, antes), max(d, antes), d > antes)
        antes = d


def veta(o, f, color, a, b, y0, y1, d=0, hondo=.25):
    """Full height dark strip in a shallow recess."""
    f.quad(color, a, b, y0, y1, d-hondo)
    return a, b, y0, y1, hondo


def cuerpo(o, ring, y0, y1, color, pretil=1.0, techo_c=SUELO, tope=None):
    """Roof and parapet of a shaft; its walls are drawn face by face."""
    o.masa(ring, y0, y1, color, set(range(len(ring))), pretil, techo_c, tope=tope)


def lisas(o, ring, pares, color, y0, y1):
    """Plain walls on the edges that start at these outline points."""
    for p, q in zip(ring, ring[1:]+ring[:1]):
        if any(dist(p, a) < .05 and dist(q, b) < .05 or dist(p, b) < .05 and dist(q, a) < .05 for a, b in pares):
            o.cara(p, q).quad(color, 0, dist(p, q), y0, y1)


def repisa(o, f, color, P, a, b, d=0, vuelo=.2):
    """White ledge at each floor with its shadow line."""
    for y in P:
        banda(o.near, f, color, a, b, y-.15, y+.03, d, d+vuelo)
        f.quad(shade_c(color, .62), a+.05, b-.05, y-.33, y-.15, d+.015, o.near)
def frente(o, V):
    """Fronts between outline points given by number, left and right as seen from outside."""
    return lambda i, j: cara(o, V[i], V[j % len(V)])


def esquina(f, g, e):
    """Plan point e metres outside the corner where front f meets front g."""
    k = e/(1+f.n[0]*g.n[0]+f.n[1]*g.n[1])
    x, z = f.at(f.width, 0)[:2]
    return x+(f.n[0]+g.n[0])*k, z+(f.n[1]+g.n[1])*k


def lamas(o, part, color, pts, y0, y1):
    """Upright strip over plan points, left to right as seen from outside."""
    a, b = o.floor+y0, o.floor+y1
    for p, q in zip(pts, pts[1:]):
        if dist(p, q) > .01:
            part.face(color, (*q, a), (*p, a), (*p, b), (*q, b))


def placa(o, part, color, fuera, dentro, y0, y1):
    """Slab between an outer line and an inner line of plan points."""
    lamas(o, part, color, fuera, y0, y1)
    ring = [*fuera, *reversed(dentro)]
    o.plano(part, color, ring, y1)
    o.plano(part, color, ring, y0, False)


def aire(o, f, u, y, d=0, w=.8):
    """Window air conditioner on two brackets."""
    f.box(('Metal', 'cfd0cb'), u, u+w, y, y+.56, d, d+.34, o.near)
    f.quad(('Metal', '6b6f6e'), u+.08, u+w-.24, y+.07, y+.49, d+.355, o.near)


def aires(o, f, us, P, y, d=0, parte=.6):
    """Air conditioners on part of the storeys."""
    for p in P:
        for u in us:
            if scene.rng.random() < parte:
                aire(o, f, u, p+y, d)


def cornisas(o, f, color, P, u0, u1, y0, y1, vuelo, d=0, part=None):
    """The same projecting band on every storey."""
    for p in P:
        banda(part or o.mid, f, color, u0, u1, p+y0, p+y1, d-.02, d+vuelo)


def caja(o, color, ring, y0, y1, techo_c=SUELO, pretil=.5):
    """Plain box over plan points, such as a stair or lift house."""
    o.masa(ccw(ring), y0, y1, color, set(), pretil, techo_c)


def pilares(o, puntos, y0, y1, r=.35, color=('Concrete', 'dcdcd7')):
    """Round columns that run down into the ground."""
    for x, z in puntos:
        o.core.post(color, (x, z), (x, z), o.floor+y0, o.floor+y1, r, r, 8, False)


def hundido(ring, e):
    return ccw(list(Polygon(ring).buffer(-e, join_style='mitre').exterior.coords)[:-1])


OSCURO = ('Concrete', '4b4e4d')


# w146827880: white tower with a prism corner, ledges and two staggered balcony bays ------------
o = Torre('w146827880', 'P.H. Ultramar Plaza')
Y = lambda h: h-o.floor
B, GC, VID = ('Concrete', 'e6e7e6'), ('Concrete', 'd3d5d4'), ('Glass', '35414a')
V = [tuple(p) for p in scene.data['w146827880']['points'][:-1]]
F = frente(o, V)
alto, y0, yr, yl = 2.85, Y(15.9), Y(62.4), Y(59.7)   # yl: lower roof over the prism and the balconies
P = plantas(Y(15.7), 16, alto)
PB = P[:15]
N_, PR, NW = F(9, 10), F(10, 11), F(11, 12)
nw = lambda *ps: [NW.at(u, 0, d)[:2] for u, d in ps]
# Slab edge of the balconies: a splayed bay, a notch, a second bay set back by a metre, and its return.
BORDE = [(3.95, 0), (5.2, .55), (9.35, .55), (10.0, -.45), (12.2, -.45), (12.75, -1.9), (12.75, -4.1)]
FONDO = [(3.95, -1.1), (9.1, -1.1), (9.7, -2.1), (11.3, -2.1), (11.3, -4.1), (12.75, -4.1)]
fuera, dentro = nw(*BORDE), nw(*FONDO)
fino = [BORDE[0], *aparte(BORDE, -.1)[1:-1], BORDE[-1]]
cuerpo(o, ccw([*V[16:], *V[:11]]), y0, yr, B, 1.1)
cuerpo(o, ccw([V[10], V[11], *fuera, V[16]]), y0, yl, B, 1.1)
g = cara(o, V[10], V[16])                    # the taller part steps up behind the balconies
g.quad(B, 0, g.width, yl-1.1, yr, .02)
# North: blank panel, small high window, tall window over its air conditioner, wide recessed windows.
alta = lambda a, b, c, d=-.3: franja(o, N_, a, b, P[-1:], 1.1, 2.3, B, c, hondo=.2, d=d, vidrio=VID)
planos(o, N_, B, y0, yr, [
    (0, 5.3, 0, [franja(o, N_, .25, 1.1, P[:-2], 1.2, 2.2, B, 1, vidrio=VID), franja(o, N_, 3.7, 5.1, P[:-1], 1.45, 2.2, B, 2, vidrio=VID), alta(3.7, 5.0, 2, 0)]),
    (5.3, 11.15, -.3, [franja(o, N_, 5.5, 6.9, P[:-1], .75, 2.25, B, 2, hondo=.2, d=-.3, vidrio=VID, medio=True),
                       franja(o, N_, 7.95, 11.0, P[:-1], .7, 2.3, GC, 4, hondo=.35, d=-.3, vidrio=VID, parte=.3, medio=True),
                       *[alta(a, b, c) for a, b, c in ((5.5, 6.9, 2), (7.2, 7.85, 1), (8.1, 9.4, 2), (9.7, 11.0, 2))]]),
    (11.15, N_.width, 0, [])])
cornisas(o, N_, B, P[:-2], .1, 1.3, .9, 1.05, .35)
cornisas(o, N_, B, P[1:], 5.3, 11.15, -.12, .1, .34, -.3)
banda(o.mid, N_, B, 7.15, 7.75, y0, P[-1]-.1, -.32, .1)
aires(o, N_, [5.75], P[:-1], .12, -.3, .7)
# Prism: fifteen storeys with one window in the middle and one that turns the corner, each under a ledge.
planos(o, PR, B, y0, yl, [(0, PR.width, 0, [franja(o, PR, 1.15, 2.2, PB, .95, 2.2, B, 2, vidrio=VID, marco=BARRA),
                                          franja(o, PR, 3.15, 3.93, PB, .8, 2.3, B, 1, hondo=.2, vidrio=VID, marco=BARRA)])])
planos(o, NW, B, y0, yl, [(0, 3.95, 0, [franja(o, NW, .07, 1.15, PB, .8, 2.3, B, 1, hondo=.2, vidrio=VID, marco=BARRA)])])
for y in P[1:]:
    placa(o, o.mid, B, [PR.at(.2, 0)[:2], PR.at(.9, 0, .5)[:2], esquina(PR, NW, .5), NW.at(1.5, 0, .5)[:2], NW.at(1.5, 0)[:2]],
          [PR.at(.2, 0, -.02)[:2], V[11], NW.at(1.5, 0, -.02)[:2]], y-.16, y+.04)
# Cap over the blank band of the prism: a dark open slot under a white band, set back from the corner.
tapa = lambda e: ccw([PR.at(u, 0, d)[:2] for u, d in ((.1+e, -.3-e), (3.5-e, -.3-e), (3.5-e, -3.5+e), (.1+e, -3.5+e))])
o.masa(tapa(.35), yl-1.1, Y(61.15), OSCURO, set(), 0, None)
o.masa(tapa(0), Y(61.1), Y(62.6), B, set(), .4, bajo=GC)
for u in (.3, 1.8, 3.25):
    PR.box(B, u-.1, u+.1, yl-.3, Y(61.1), -.62, -.4, o.mid, True)
# North west: fourteen balconies over a glazed storey. Which ones are glazed in was read from 418295967679973,
# from the bottom up: G glazed, O open, p glazed in its right half.
lado(o.core, NW, B, 3.95, y0, yl, -1.1, 0, False)
for p, q in zip(dentro, dentro[1:]):
    f = cara(o, p, q)
    f.quad(B, 0, f.width, y0, yl)
    if f.width > 1.5:
        f.quad(HUECO, .12, f.width-.12, P[0], P[14]+2.45, .03)
        for y in P[1:15]:
            f.quad(GC, 0, f.width, y-.4, y-.02, .06, o.mid)
        for y in PB:
            rayas(o.near, f, MARCO, pasos(.12, f.width-.12, 1.1), y, y+2.4, .05, .07)
g = cara(o, dentro[-1], V[16])
g.quad(B, 0, g.width, y0, yr)
AZULES = (('Glass', '4a6b86'), ('Glass', '3b4f63'), ('Glass', '587a92'))
for i, (y, e) in enumerate(zip(PB, 'GOGGGOpGOGGOGOG')):
    if i:
        placa(o, o.mid, B, fuera, [fuera[0], *dentro], y-.2, y)
        lamas(o, o.core, B, fuera, y-.2, y+.95)
        lamas(o, o.near, GC, nw(*fino)[::-1], y, y+.95)
        for p, q, r, t in zip(fuera, fuera[1:], nw(*fino)[1:], nw(*fino)):
            o.near.face(B, *[(*c, o.floor+y+.95) for c in (p, q, r, t)])
        x, z = NW.at(12.6, 0, -2.3)[:2]
        o.near.post(B, (x, z), (x, z), o.floor+y+.95, o.floor+y+alto-.2, .09, .09, 6, False)
    if e != 'O':                             # glazed in by the owners, with white mullions
        linea = nw(*(fino[:5] if e == 'G' else [(7.4, .45), *fino[2:5]]))
        lo = y+(.95 if i else 1.2)
        lamas(o, o.mid, AZULES[i % 3], linea, lo, y+alto-.2)
        for p, q in zip(linea, linea[1:]):
            g = cara(o, p, q)
            rayas(o.near, g, BARRA, pasos(.03, g.width-.03, .85), lo, y+alto-.2, .03, .07)
            for h in (lo+.04, lo+.55, y+alto-.25):
                g.quad(BARRA, 0, g.width, h-.03, h+.03, .035, o.near)
    elif i % 4 == 1:
        aire(o, NW, 5.6, y+1.0, -.5)
placa(o, o.core, B, fuera, [fuera[0], *dentro], P[15]-.2, P[15])
lamas(o, o.core, B, fuera, P[15], yl)        # plain edge of the roof, no fifteenth balcony
# West: a narrow and a wide window beside the podium of the next lot.
f = F(16, 17)
muro(o, f, B, y0, yr, [franja(o, f, .2, .98, P, .9, 2.25, B, 1, vidrio=VID, marco=BARRA)])
f = F(17, 18)
muro(o, f, B, y0, yr, [franja(o, f, .25, 1.85, P, .6, 2.25, B, 2, vidrio=VID, marco=BARRA, medio=True)])
# South west, south and east: no capture shows them, apart from the ledges by the north east corner.
lisas(o, V, [(V[i], V[(i+1) % 20]) for i in (18, 19, 0, 1, 2, 3, 4, 5, 6, 7)], B, y0, yr)
E_ = F(8, 9)
E_.quad(B, 0, E_.width, y0, yr)
for y in P[1:-2]:
    banda(o.mid, E_, B, .15, E_.width-.1, y-.16, y+.02, 0, .95)
    banda(o.near, E_, B, .15, E_.width-.1, y+.02, y+.5, .8, .95)
# Podium: parapet with a groove, tall windows between flat piers, open ground floor.
POD = ccw([*V[:12], NW.at(9.72, 0, .0)[:2], (-141.3, -832.0), (-143.0, -825.3), V[18], V[19]])
ya, yb = Y(11.1), Y(16.9)
o.masa(POD, ya, yb, B, set(), 1.0, bajo=('Concrete', 'b9bab6'))
o.masa(hundido(V, 2.6), o.pie, ya+.1, OSCURO, set(), 0, None)
for f, n in ((PR, 3), (NW, 6), (N_, 0)):
    f.quad(shade_c(B, .55), 0, f.width, Y(15.72), Y(15.86), .012, o.mid)
    f.quad(shade_c(B, .8), 0, f.width, Y(15.3), Y(15.42), .012, o.near)
    w = f.width/n if n else 0
    for i in range(n):
        u = w*(i+.5)
        f.quad(VID, u-.42, u+.42, Y(12.3), Y(15.0), .015, o.mid)
        rayas(o.near, f, BARRA, (u-.4, u+.05, u+.4), Y(12.3), Y(15.0), .03, .07)
        banda(o.near, f, B, u-.6, u+.6, Y(12.1), Y(12.28), 0, .16)
        for a in (u-w/2, u+.58):
            banda(o.mid, f, B, a, a+w/2-.58, Y(11.1), Y(15.25), 0, .12)
N_.quad(VID, 2.9, 5.2, Y(14.0), Y(15.0), .015, o.mid)
pilares(o, [f.at(u, 0, -.6)[:2] for f, us in ((N_, (1, 6.4, 11.8)), (NW, (1.2, 5.2, 9.0)), (F(0, 9), (1, 7, 13, 19)), (F(18, 19), (1, 6.5, 12))) for u in us], o.pie, ya+.1, .3, B)
# Dark sign wall at the west end of the front, without its lettering.
g = cara(o, NW.at(9.72, 0)[:2], (-141.3, -832.0))
g.box(('Concrete', '4a4f54'), .1, g.width+.3, o.pie, Y(17.3), .0, .3, back=True)


# w1212654377: two white slabs with ribbon windows and a deep court between them -----
o = Torre('w1212654377', 'P.H. Solimar')
Y = lambda h: h-o.floor
B, GS, VID = ('Concrete', 'e3e2dd'), ('Concrete', 'b9bab8'), ('Glass', '3b4754')
V = [tuple(p) for p in scene.data['w1212654377']['points'][:-1]]
F = frente(o, V)
alto, y0, yr = 2.58, Y(14.9), Y(47.1)
P = plantas(Y(15.05), 12, alto)
cuerpo(o, ccw(V), y0, yr, B, .9)
o.plano(o.core, GS, ccw(V), y0+.02, False)
MANCHA = ('Concrete', 'a9a79f')
# East: blank wall, small window, two window bays either side of the mapped step.
E1, E2, E3 = F(0, 1), F(2, 3), F(4, 5)
E1.quad(shade_c(B, .96), 0, E1.width, y0, yr)
lisas(o, V, [(V[1], V[2]), (V[3], V[4])], GS, y0, yr)
muro(o, E2, B, y0, yr, [franja(o, E2, .15, 1.25, P, 1.2, 2.2, B, 2, vidrio=VID),
                       franja(o, E2, 1.9, 4.2, P, .9, 2.4, B, 3, vidrio=VID, marco=BARRA),
                       franja(o, E2, 5.1, 7.0, P, .9, 2.4, B, 3, vidrio=VID, marco=BARRA)])
cornisas(o, E2, B, P, 1.7, E2.width, -.15, .12, .32)
aires(o, E2, [4.25], P, .35, 0, .55)
muro(o, E3, B, y0, yr, [franja(o, E3, .45, 4.7, P, .9, 2.42, B, 4, vidrio=VID, marco=BARRA, parte=.35),
                       franja(o, E3, 5.6, 7.75, P, .9, 2.42, B, 3, vidrio=VID, marco=BARRA, parte=.35),
                       franja(o, E3, 8.55, 9.55, P, .9, 2.42, B, 1, vidrio=VID)])
cornisas(o, E3, B, P, 0, E3.width+.3, -.15, .12, .34)
for u in (7.95, 8.25):
    banda(o.mid, E3, B, u, u+.2, y0, yr-1.9, 0, .2)
aires(o, E3, [8.65], P, .3, 0, .12)
x, z = E3.at(.1, 0, .12)[:2]
o.near.post(('Metal', 'd7b36a'), (x, z), (x, z), o.floor+Y(8.2), o.floor+yr-1.5, .07, .07, 5)
# North: blank panel, a small window, a set back bay with five windows, blank panel with a small window.
N_ = F(5, 6)
PN = [franja(o, N_, a, b, P, lo, 2.4, B, c, d=-.35, vidrio=VID, marco=BARRA) for a, b, lo, c in ((6.5, 7.8, .5, 2), (8.5, 9.7, .6, 2), (10.55, 11.2, .7, 1), (11.5, 12.15, .7, 1), (13.0, 14.3, .5, 2), (14.7, 16.1, .6, 2))]
planos(o, N_, B, y0, yr, [(0, 6.2, 0, [franja(o, N_, 4.6, 5.9, P, 1.3, 2.1, B, 2, vidrio=VID)]),
                         (6.2, 16.6, -.35, PN),
                         (16.6, N_.width, 0, [franja(o, N_, 19.6, 20.6, P, 1.3, 2.2, B, 2, vidrio=VID)])])
cornisas(o, N_, B, P, 6.2, 16.6, -.15, .12, .5, -.35)
cornisas(o, N_, B, P, .05, 3.3, 2.28, 2.36, .07, 0, o.near)
aires(o, N_, [3.1], P, .9, 0, .5)
aires(o, N_, [7.85, 9.75, 12.25], P, .15, -.35, .35)
aires(o, N_, [13.2, 15.0], P, .0, -.35, .3)
# South: ribbons of four panes, white spandrels, balconies in the east corner.
S1, S2 = F(11, 12), F(15, 0)
cinta_s = lambda f, a, b: franja(o, f, a, b, P, .9, 2.43, B, 4, vuelo=.34, vidrio=VID, marco=BARRA, parte=.2)
muro(o, S2, B, y0, yr, [cinta_s(S2, .4, 4.65), cinta_s(S2, 4.9, 8.45), logia(o, S2, 8.6, 10.0, P, B, 1.1, .62, .9, tope=2.4, puertas=1)])
muro(o, S1, B, y0, yr, [logia(o, S1, .08, 1.6, P, B, 1.1, .62, .9, tope=2.4, puertas=1), cinta_s(S1, 1.75, 5.5), cinta_s(S1, 5.75, 9.6)])
cornisas(o, S2, B, P, 0, .42, -.15, .9, .34)
cornisas(o, S1, B, P, 9.6, 10.25, -.15, .9, .34)
for f in (S1, S2):                           # rain marks along the top of the parapet
    for u in pasos(.3, f.width-.5, .62):
        f.quad(MANCHA, u, u+scene.rng.uniform(.2, .5), yr-scene.rng.uniform(.15, .5), yr-.02, .012, o.near)
# Court between the slabs: plain side walls, dark openings at the back.
lisas(o, V, [(V[12], V[13]), (V[14], V[15])], GS, y0, yr)
f = F(13, 14)
muro(o, f, GS, y0, yr, [franja(o, f, .3, 1.95, P, .5, 2.2, GS, 2, hondo=.4, vidrio=HUECO)])
aires(o, f, [.6], P, -.2, 0, .5)
# West side: seen only edge on; the slab ends by the north corner show, the wall stays plain.
cornisas(o, F(6, 7), B, P, .05, 1.9, -.15, .02, .75)
lisas(o, V, [(V[i], V[i+1]) for i in range(6, 11)], B, y0, yr)
# Open ground: columns, a blue band with a blank sign, and the metal roof by the north east corner.
AZ = ('Concrete', '5d83a6')
dentro = hundido([V[i] for i in (0, 5, 6, 11)], 3.2)
o.masa(dentro, o.pie, y0+.1, ('Concrete', '77797a'), set(), 0, None)
for f, a, b in ((F(11, 0), 0, 22.54), (F(0, 1), 0, 5.75), (F(0, 5), 5.9, 13.2)):
    d = -.1 if f.width < 23 else -.3
    banda(o.core, f, AZ if d == -.1 else shade_c(AZ, 1.05), a, b, Y(11.1), Y(13.4), -2.2, d)
    for u in pasos(a+.6, b-.6, 4.6):
        f.box(('Concrete', 'dfe0dc'), u-.25, u+.25, o.pie, y0+.1, d-.85, d-.3, back=True)
for u in pasos(1.2, 25, 4.8):
    N_.box(('Concrete', 'dfe0dc'), u-.25, u+.25, o.pie, y0+.1, -1.0, -.45, back=True)
E3.box(('Concrete', 'cfd2d0'), -.6, 9.9, Y(11.1), Y(12.9), -2, 3.3, back=True)
E3.box(AZ, -.62, 2.2, Y(11.12), Y(12.92), 3.2, 3.33, back=True)
E3.wedge(('Metal', '9a9d9b'), -.5, 9.9, Y(14.25), Y(13.85), 0, 3.5, .1)
for u in pasos(-.2, 9.6, 3.2):
    x, z = E3.at(u, 0, 3.2)[:2]
    o.mid.post(('Metal', 'd5d6d3'), (x, z), (x, z), o.floor+o.pie, o.floor+Y(13.85), .07, .07, 6)
for u, r in ((.6, 2.0), (3.4, 1.7), (6.2, 2.1), (9.4, 1.8)):   # palms on the south side
    x, z = F(11, 0).at(u, 0, 2.2)[:2]
    palma(o, x, z, 4.6+r, r+.5)


# w1282265766: off-white shaft on its mapped part, over an open deck and a low podium -----
o = Torre('w1282265766', 'P.H. Alfil')
Y = lambda h: h-o.floor
B, CR, VID = ('Concrete', 'e6e4dd'), ('Concrete', 'd2cab8'), ('Glass', '43525c')
V = [tuple(p) for p in scene.data['w383693736']['points'][:-1]]
F = lambda i, j: cara(o, V[i % 24], V[j % 24])   # this outline runs right to left
alto, y0, yr = 3.0, Y(15.4), Y(56.8)
P = plantas(Y(16.22), 13, alto)
cuerpo(o, ccw(V), y0, yr, B, 1.2)
o.plano(o.core, CR, ccw(V), y0+.02, False)
VUELTA = lambda u0, u1: [(u0+.05, .05), (u0+1.3, .5), (u1-.02, .5)]   # splayed left end, then a straight front
# South west, left to right: window bay, balcony bay, dark slot, balcony bay and end bay.
f = F(9, 8)
muro(o, f, B, y0, yr, [franja(o, f, .25, 4.5, P, .8, 2.5, B, 4, vuelo=.34, hondo=.25, vidrio=VID, parte=.25)])
aires(o, f, [1.0, 3.0], P, .1, .34, .25)
f = F(8, 7)
f.quad(B, 0, f.width, y0, yr)
f = F(7, 6)
muro(o, f, B, y0, yr, [logia(o, f, .2, 6.35, P, B, 1.25, .5, 1.0, VUELTA(.2, 6.35), 2.4, 4, vidrio=VID, cerradas=.35, huecos=5)])
f = F(6, 5)
f.quad(B, 0, f.width, y0, yr)
f = F(5, 4)
muro(o, f, CR, y0, yr, [veta(o, f, ('Glass', '2c3336'), .25, 1.1, y0, yr-2.2, 0, .3)])
for y in P:
    f.quad(CR, .25, 1.1, y-.3, y+.3, -.24, o.near)
f = F(4, 3)
f.quad(B, 0, f.width, y0, yr)
for g, w in ((F(7, 6), 6.6), (F(3, 2), 6.45)):   # white slab edges below the pierced parapets
    cornisas(o, g, B, P, 1.5, w-.15, -.42, .12, .54)
f = F(3, 2)
muro(o, f, B, y0, yr, [logia(o, f, .2, 6.25, P, B, 1.25, .5, 1.0, VUELTA(.2, 6.25), 2.4, 4, vidrio=VID, cerradas=.6, huecos=5)])
f = F(2, 1)
f.quad(B, 0, f.width, y0, yr)
f = F(1, 0)
muro(o, f, B, y0, yr, [franja(o, f, .4, 3.7, P, .95, 2.4, B, 3, vuelo=.3, hondo=.25, vidrio=VID)])
cornisas(o, f, B, P, .2, f.width, -.3, -.1, .55)
# North west end wall: two blank panels, and a set back strip with one small window.
for i, j in ((10, 9), (11, 10), (13, 12), (14, 13)):
    F(i, j).quad(B, 0, F(i, j).width, y0, yr)
f = F(12, 11)
muro(o, f, CR, y0, yr, [franja(o, f, .9, 1.9, P, 1.2, 2.2, CR, 1, vidrio=VID)])
cornisas(o, f, B, P, .1, f.width-.1, -.3, -.1, .3)
f = F(14, 13)                                # ledges that run past the north corner, and the box above them
cornisas(o, f, B, P, -1.0, 1.1, -.3, .5, .4)
f.box(B, -1.0, 1.3, yr-1.9, yr, -1.2, 1.0, back=True)
# South east end: wall with small air conditioner balconies, then a set back window bay.
f = F(0, 23)
muro(o, f, B, y0, yr, [logia(o, f, 3.0, 4.4, P, B, .7, .45, 1.0, tope=2.3, puertas=1, reja=BARRA)])
aires(o, f, [3.3], P, .1, -.5, .6)
lisas(o, V, [(V[23], V[22]), (V[21], V[20]), (V[20], V[19])], B, y0, yr)
f = F(22, 21)
muro(o, f, CR, y0, yr, [franja(o, f, .7, 2.9, P, .9, 2.4, CR, 2, hondo=.35, vidrio=VID)])
cornisas(o, f, B, P, .3, 3.3, -.3, -.08, .5)
# North and north east: no capture shows them.
lisas(o, V, [(V[i], V[i+1]) for i in range(14, 19)], B, y0, yr)
# Open deck on columns over a podium with a white band, and a planted edge at street level.
lot = ccw([tuple(p) for p in scene.data['w1282265766']['points'][:-1]])
o.masa(lot, Y(11.2), Y(13.6), B, set(), 1.0, bajo=CR)
o.masa(hundido(lot, 3.4), o.pie, Y(11.3), OSCURO, set(), 0, None)
caja(o, CR, [(-24.5, -937.5), (-15.5, -931.5), (-18.5, -927.8), (-27.5, -933.6)], Y(12.6), y0+.1, None, 0)
L0, L1 = (-39.91, -942.13), (-8.67, -922.03)
LS, LE = cara(o, L0, L1), cara(o, L1, (2.17, -939.2))
for f, us in ((F(9, 0), (.6, 5.2, 12.2, 15.2, 21.6, 26.3)), (F(14, 9), (1, 6, 10.5)), (F(0, 19), (.8, 5.6, 10.5))):
    pilares(o, [f.at(u, 0, -.9)[:2] for u in us], Y(12.6), y0+.1, .38, B)
for f, n in ((LS, 7), (LE, 4)):
    for u in pasos(.8, f.width-.8, (f.width-1.6)/n):
        f.box(B, u-.25, u+.25, o.pie, Y(11.3), -.7, -.2, back=True)
    f.quad(shade_c(B, .72), 0, f.width, Y(13.0), Y(13.08), .012, o.near)
    f.box(('Concrete', 'dedcd3'), .2, f.width-.2, o.pie, Y(9.2), .05, .25, back=True)
    seto(o, f, .4 if f is LE else 22, f.width-.4, .75, Y(8.5), .85, .95)
for p, q in ((L0, (-27.13, -962.69)), ((-27.13, -962.69), (2.17, -939.2))):   # unseen sides: plain down to the ground
    o.cara(p, q).quad(B, 0, dist(p, q), o.pie, Y(11.25), -.02)
    o.cara(q, p).quad(B, 0, dist(p, q), o.pie, Y(11.25), .02)
LE.box(('Concrete', 'eceae4'), 4.2, 8.6, Y(9.2), Y(10.9), -.05, .2, back=True)
for f, us in ((LS, (27, 31, 35)), (LE, (1.5, 3.4, 10))):
    for u in us:
        x, z = f.at(u, 0, 1.5)[:2]
        palma(o, x, z, 3.6+scene.rng.random(), 1.9)


# w660911127: two equal towers on a podium with two wings around a parking court -----
o = Torre('w660911127', 'Royal Center')
Y = lambda h: h-o.floor
OL, OLR, CR = ('Concrete', 'd2cd97'), ('Concrete', 'b6b483'), ('Concrete', 'e4dfcd')
BL, AZUL, GW = ('Concrete', 'efede6'), ('Glass', '456f96'), ('Concrete', 'dfe0dd')
alto, y0, yr, yp = 2.91, Y(20.2), Y(52.6), Y(51.1)
P = plantas(Y(50.95-2.2-10*2.91), 11, alto)
pts = lambda ref: [tuple(p) for p in scene.data[ref]['points'][:-1]]


def cinta_az(f, a, b, color=CR, d=0, vuelo=.1, cols=None):
    """Blue window band over a cream spandrel and a thin ledge with its shadow."""
    for y in P:
        banda(o.near, f, BL, a-.05, b+.05, y-.02, y+.1, d, d+.24)
        f.quad(shade_c(color, .6), a, b, y-.09, y-.02, d+vuelo+.012, o.near)
    return franja(o, f, a, b, P, .9, 2.2, color, cols or max(1, round((b-a)/1.05)), vuelo=vuelo, hondo=.2, d=d, vidrio=AZUL, marco=('Metal', '5c6b75'), parte=.07)


def torre_royal(ref, caseta):
    """One tower. Captures show the north and east faces; south and west stay plain."""
    R = pts(ref)
    x0, x1 = min(p[0] for p in R), max(p[0] for p in R)
    medio, zn = (x0+x1)/2, -867.12
    # The map cuts the corners; the captures show the two northern ones sharp.
    R = [p for p in R if p[1] > -860 or abs(p[0]-medio) < 4]
    i = next(i for i, p in enumerate(R) if p[1] < -860)
    R = ccw([*R[:i], (x1, zn), *R[i:], (x0, zn)] if R[i][0] > medio else [*R[:i], (x0, zn), *R[i:], (x1, zn)])[::-1]
    n = len(R)
    cuerpo(o, ccw(R), y0, yr, OL, 1.1, tope=CR)
    for i in range(n):
        (ax, az), (bx, bz) = R[i], R[(i+1) % n]
        g = cara(o, R[i], R[(i+1) % n])
        w, hundida = g.width, 0
        if az < -860 and ax-bx > 4:                       # the two flat parts of the north face
            if ax > medio+2:
                hundida = -.35
                planos(o, g, CR, y0, yp, [(0, 4.5, 0, [cinta_az(g, .15, 4.35)]), (4.5, w, -.35, [])])
                g.quad(OLR, 4.85, w, y0, yp, -.335)
                banda(o.mid, g, BL, 4.5, 4.85, y0, yp, -.35, .3)
                aires(o, g, [5.0], P, .2, -.335, .5)
            else:
                muro(o, g, CR, y0, yp, [cinta_az(g, .5, w-.15)])
                banda(o.mid, g, BL, .0, .3, y0, yp, 0, .3)
        elif az < -860 and abs((ax+bx)/2-medio) < 2.2:    # hexagonal bay
            muro(o, g, OLR, y0, yp, [cinta_az(g, .06, w-.06, OLR, 0, .06, 1)])
        elif az-bz > 15:                                  # east face, from south to north
            muro(o, g, CR, y0, yp, [cinta_az(g, a, b) for a, b in ((.4, 3.7), (5.9, 8.7), (10.9, w-.4))])
            for a, b in ((3.9, 5.7), (8.9, 10.7)):
                banda(o.mid, g, CR, a, b, y0, yp, 0, .1)
            cornisas(o, g, BL, P, .2, w-.2, -.1, .04, .2, 0, o.near)
            aires(o, g, [3.95, 9.1], P, .25, .1, .35)
        else:
            g.quad(CR, 0, w, y0, yp)
        banda(o.core, g, OL, 0, w, yp, yr, hundida, .02, False)
    caja(o, CR, caseta, yr-1.1, Y(55.0), CR, .0)


rect_xz = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
torre_royal('w1328292348', rect_xz(117.5, 126.8, -864.6, -853.5))
torre_royal('w1328292349', rect_xz(144.9, 152.2, -864.6, -853.5))
# Podium: south body around both towers and two wings. Only the court and the street ends show.
BANDAS = ((9.6, 11.1), (12.2, 13.9), (15.2, 16.9), (18.2, 19.9))
OSCV = ('Glass', '2f3c46')


def ala(f, a=.2, b=None, vidrio=OSCV, bandas=BANDAS, tope=21.0):
    """Podium wall with ribbon glass between white bands."""
    b = f.width-.2 if b is None else b
    hue = [(a, b, Y(lo), Y(hi), .22) for lo, hi in bandas]
    muro(o, f, GW, o.pie, Y(tope), hue)
    for u, v, lo, hi, _ in hue:
        f.quad(vidrio, u, v, lo, hi, -.22)
        rayas(o.near, f, ('Metal', '59656d'), pasos(u+.04, v-.04, 1.3), lo, hi, -.16, .06)
        for h in (lo+.03, (lo+hi)/2, hi-.03):
            f.quad(('Metal', '59656d'), u, v, h-.03, h+.03, -.15, o.near)
        banda(o.near, f, BL, u, v, lo-.16, lo, 0, .09)


def cuerpo_bajo(ref, tope, color, vistas):
    """Podium block with its seen edges drawn by ala(); vistas maps (left, right) to its options."""
    ring = ccw(pts(ref))
    salta = {i for i, p in enumerate(ring) for q in vistas if {p, ring[(i+1) % len(ring)]} == set(q)}
    assert len(salta) == len(vistas)
    o.masa(ring, o.pie, Y(tope), color, salta, 1.0)
    for (izq, der), op in vistas.items():
        ala(cara(o, izq, der), tope=tope, **op)


AZ3 = dict(vidrio=AZUL, bandas=BANDAS[1:])
cuerpo_bajo('w1328292351', 23.9, GW, {((143.57, -865.75), (129.83, -865.63)): dict(bandas=(*BANDAS, (21.5, 23.1)))})
cuerpo_bajo('w1328292352', 21.0, GW, {((170.22, -888.78), (160.96, -898.06)): dict(a=.25, b=12.2, **AZ3),
                                      ((160.09, -891.71), (150.24, -891.6)): {}, ((150.24, -891.6), (150.46, -871.82)): {},
                                      ((150.46, -871.82), (145.22, -867.12)): {}})
cuerpo_bajo('w1328292353', 21.0, GW, {((135.28, -910.48), (126.89, -923.83)): dict(vidrio=AZUL, bandas=BANDAS[2:]),
                                      ((127.14, -905.44), (135.28, -910.48)): dict(vidrio=AZUL), ((131.17, -899.27), (127.21, -903.05)): {},
                                      ((127.58, -895.57), (131.17, -899.27)): {}, ((127.9, -867.12), (127.58, -895.57)): {}})
# Glazed lift tower on the mapped corner of the west wing, with a thin dark line at every panel.
TV = [(127.58, -895.57), (131.17, -899.27), (127.21, -903.05), (123.5, -899.3)]
aro = list(Polygon(TV).buffer(.08, join_style='mitre').exterior.coords)[:-1]
o.masa(ccw(aro), Y(12.1), Y(25.0), ('Glass', '6a93b4'), set(), .5, tope=('Metal', 'aebdc6'))
for f in o.frentes(aro):
    for k in range(1, 7):
        f.quad(NEGRO, 0, f.width, Y(12.1+1.85*k)-.04, Y(12.1+1.85*k)+.04, .015, o.mid)
    rayas(o.near, f, ('Metal', '8fa9bb'), pasos(.05, f.width-.05, 1.35), Y(12.1), Y(25.0), .012, .05)
# Shop front, blank panel and terrace railing at the end of the east wing.
f = cara(o, (170.22, -888.78), (160.96, -898.06))
f.quad(AZUL, .3, 6.8, Y(9.6), Y(11.1), .02, o.mid)
rayas(o.near, f, ('Metal', '59656d'), pasos(.35, 6.75, 1.3), Y(9.6), Y(11.1), .035, .07)
f.box(('Concrete', 'bfc2c1'), 7.2, 11.6, Y(9.6), Y(11.3), 0, .12, o.mid)
f.box(GW, 0, f.width, o.pie, Y(8.6), 0, 1.1, back=True)
for h in (.3, .6, .95):
    f.box(BARRA, .1, f.width-.1, Y(8.6)+h-.03, Y(8.6)+h+.03, 1.0, 1.05, o.near, True)
rayas(o.near, f, BARRA, pasos(.1, f.width-.1, .4), Y(8.6), Y(9.55), 1.04, .04)
# Two levels at the north west end: a white band over open parking.
bajo = ccw(pts('w1328292350'))
o.masa(bajo, Y(11.6), Y(13.4), GW, set(), .8, bajo=OSCURO)
o.masa(hundido(bajo, 2.2), o.pie, Y(11.7), OSCURO, set(), 0, None)
f = cara(o, (141.05, -914.05), (130.66, -930.57))
for u in pasos(.5, f.width-.5, 4.6):
    f.box(GW, u-.25, u+.25, o.pie, Y(11.7), -.8, -.25, back=True)
# Its ribbed metal roof slopes down to the court inside the parapets, over a dark glass band.
T0, T1, T2, T3 = (131.0, -929.3), (140.7, -914.15), (135.35, -910.8), (127.4, -923.6)
o.core.face(('Metal', 'aebdc6'), *[(*q, o.floor+Y(h)) for q, h in ((T0, 12.9), (T1, 12.9), (T2, 13.5), (T3, 13.5))])
o.core.face(GW, *[(*q, o.floor+Y(h)) for q, h in ((T1, 12.5), (T2, 12.5), (T2, 13.5), (T1, 12.9))])
for k in range(1, 15):
    (ax, az), (bx, bz) = [tuple(p+(q-p)*k/15 for p, q in zip(*par)) for par in ((T0, T1), (T3, T2))]
    o.near.tube(('Metal', 'c6d1d8'), [(ax, az, o.floor+Y(12.93)), (bx, bz, o.floor+Y(13.53))], .05, 4)
f.quad(OSCV, .3, f.width-.3, Y(9.9), Y(11.55), -.3)
rayas(o.near, f, ('Metal', '59656d'), pasos(.4, f.width-.4, 1.5), Y(9.9), Y(11.55), -.27, .06)
# Sloping glass awning over the court side of the same block.
f = cara(o, (132.2, -910.5), (140.6, -914.5))
if f.n[1] < 0:
    f = cara(o, (140.6, -914.5), (132.2, -910.5))
f.wedge(('Glass', '3d5261'), 0, f.width, Y(11.55), Y(10.5), .05, 2.1, .06)
for u in pasos(.05, f.width-.05, 1.15):
    f.wedge(BARRA, u-.04, u+.04, Y(11.6), Y(10.55), .05, 2.12, .05, o.near)
# Condensers on the roof of the east wing, by its court end.
for x, z in ((151.9, -890.2), (153.1, -890.3), (154.5, -890.5)):
    b = o.floor+Y(20.0)
    o.mid.solid(('Metal', 'd3d5d2'), [(x-.45, z+.4, b), (x+.45, z+.4, b), (x+.45, z-.4, b), (x-.45, z-.4, b)], [(x-.45, z+.4, b+.95), (x+.45, z+.4, b+.95), (x+.45, z-.4, b+.95), (x-.45, z-.4, b+.95)])
    o.near.post(('Metal', '4e5354'), (x, z), (x, z), b+.95, b+1.0, .32, .32, 10, False)
# Round basin on the paving beside the north west end.
x, z = 139.4, -923.1
y = scene.walk_y(x, z)
o.mid.post(('Concrete', '6f7472'), (x, z), (x, z), y-.3, y+.35, 2.5, 2.4, 20, False)
o.near.post(('Concrete', '565c5b'), (x, z), (x, z), y+.35, y+.45, 1.75, 1.6, 20, False)
o.near.post(('Concrete', '6d8088'), (x, z), (x, z), y+.45, y+.95, .75, .45, 12, False)


def marquesina(g, color, u0, u1, d0, d1, y0, y1, n=5):
    """Curved metal roof, low at depth d0 and high at depth d1."""
    arco = [(d0+(d1-d0)*i/n, y0+(y1-y0)*sin(pi/2*i/n)) for i in range(n+1)]
    for (a, h), (b, k) in zip(arco, arco[1:]):
        g.wedge(color, u0, u1, h, k, a, b, .1)
    for u in (u0+.5, u1-.5):
        o.near.tube(color, [g.at(u, h-.16, d) for d, h in arco], .06, 5)


# Court: gate house whose roof reaches over the exit lane, and two curved canopies that stand on the
# islands between the lanes. Placed with the solved camera of the high photo;
# that photo cuts the south end of the second canopy, which comes from 1177596886762685.
BG, CH = ('Concrete', 'b59f83'), ('Metal', '5a5f60')
base = scene.walk_y(155.5, -928)-o.floor
g = cara(o, (154.9, -926.3), (156.9, -929.4))
w = g.width
o.masa(ccw(rect(g, 0, w, -2.0, 0)), base-.5, base+2.65, BG, set(), 0, SUELO)
for a in (.35, 2.1):
    g.quad(HUECO, a, a+1.15, base+1.05, base+2.3, .02, o.mid)
    for h in (1.05, 2.3):
        g.box(('Concrete', 'd8cfbd'), a-.08, a+1.23, base+h-.05, base+h+.05, 0, .07, o.near)
    rayas(o.near, g, MARCO, (a+.57,), base+1.05, base+2.3, .03, .06)
h = cara(o, g.at(w, 0, 0)[:2], g.at(w, 0, -2.0)[:2])        # street end with a window, west side with the door
h.quad(HUECO, .5, 1.5, base+1.05, base+2.3, .02, o.mid)
h = cara(o, g.at(w, 0, -2.0)[:2], g.at(0, 0, -2.0)[:2])
h.quad(NEGRO, 1.9, 2.75, base+.05, base+2.2, .02, o.mid)
marquesina(g, ('Metal', '8d989d'), -.15, w+.15, -2.4, 2.3, base+2.75, base+3.75)
AMAR = ('Concrete', 'c7a545')
for p, q, u0, u1, d0, d1, lo, hi, us in (((157.1, -920.3), (159.7, -924.1), -.7, 3.2, -.55, 3.45, 10.4, 11.5, (.15, 2.9)),
                                       ((167.0, -911.8), (163.1, -912.6), 0, 3.95, -3.0, 3.6, 9.75, 11.8, (.5, 3.4))):
    g = cara(o, p, q)
    y = scene.walk_y(*g.at(g.width/2, 0)[:2])-o.floor
    marquesina(g, CH, u0, u1, d0, d1, Y(lo), Y(hi))
    g.box(AMAR, -.2, g.width+.2, y-.2, y+.16, -.4, .4, o.mid, True)
    for u in us:
        x, z = g.at(u, 0)[:2]
        o.mid.post(CH, (x, z), (x, z), o.floor+y, o.floor+Y(lo+(hi-lo)*sin(-pi/2*d0/(d1-d0)))-.1, .11, .1, 6)
# Fence along the creek: wire mesh first, then white bars up to the gate house. Short gate by the east wing.
MALLA = ('Metal', '7f8784')
for color, paso, *tramo_ in ((MALLA, .55, (134.1, -926.3), (138.4, -931.8), (142.5, -936.7)),
                            (BARRA, .17, (142.5, -936.7), (143.6, -936.9), (152.8, -930.6)), (BARRA, .17, (153.7, -903.7), (158.3, -901.7))):
    for p, q in zip(tramo_, tramo_[1:]):
        y = scene.walk_y(*p)-o.floor
        for g in (cara(o, p, q), cara(o, q, p)):
            rayas(o.near, g, color, pasos(.05, g.width-.05, paso), y+.1, y+1.4, .035, .04)
        for h in (.15, 1.35):
            g.box(color, 0, g.width, y+h, y+h+.07, -.03, .03, o.near, True)
        for u in (.05, g.width-.05):
            x, z = g.at(u, 0)[:2]
            o.mid.post(color, (x, z), (x, z), o.floor+y-.1, o.floor+y+1.55, .05, .05, 5)
g = cara(o, (175.7, -904.0), (171.2, -906.7))
y = scene.walk_y(173.4, -905.3)-o.floor
g.box(('Concrete', '9a6d55'), 0, g.width, y-.4, y+.65, -1.4, 0, back=True)
seto(o, g, .2, g.width-.2, -.7, y+.6, 1.0, .55)
for x, z, r in ((171.7, -901.8, 2.9), (176.6, -899.6, 2.2)):
    palma(o, x, z, 3.2+r*1.1, r)


# w383697949: cream chevron on a white parking podium, on a plan solved from the captures ---
o = Torre('w383697949', 'P.H. Vista Bella Plaza')
Y = lambda h: h-o.floor
B, TAN, LAD, VID = ('Concrete', 'e9e3da'), ('Concrete', 'cfc7b6'), ('Concrete', 'b58e77'), ('Glass', '3a4246')
BN = ('Concrete', 'ecebe6')
V = [tuple(p) for p in scene.data['w383697949']['points'][:-1]]
Ei, Eb, Es, Et = (14.5, -804.0), (14.2, -809.2), (9.6, -808.3), (9.6, -807.8)
S2, T2, T1, S1 = (6.1, -806.4), (6.2, -805.2), (4.95, -805.5), (4.85, -806.7)
Wt, Ws, Wb, Wi, Wo = (2.25, -808.2), (2.5, -808.64), (-.97, -810.64), (-4.07, -805.27), V[12]
Eo = V[7]
alto, y0, yr = 2.92, Y(19.3), Y(69.9)
P = plantas(Y(19.45), 17, alto)
R = [*V[:8], Ei, Eb, Es, Et, S2, T2, T1, S1, Wt, Ws, Wb, Wi, Wo]
# The chevron has sixteen rows of windows, the end walls and the south side seventeen.
PN, yn = P[:16], Y(67.5)
mas = lambda p, q, a, b=0: (p[0]+(q[0]-p[0])*a/dist(p, q)+(q[1]-p[1])*b/dist(p, q), p[1]+(q[1]-p[1])*a/dist(p, q)-(q[0]-p[0])*b/dist(p, q))
E1, E2 = mas(Eo, Ei, 1.1), mas(Eo, Ei, 1.1, 4.7)
W1, W2 = mas(Wo, Wi, 1.1), mas(Wo, Wi, 1.1, -4.7)
cuerpo(o, ccw([*V[:8], E1, E2, W2, W1, Wo]), y0, yr, B, 1.0)
cuerpo(o, ccw([E1, *R[8:-1], W1, W2, E2]), y0, yn, B, 1.3)
for p, q in ((E1, E2), (E2, W2), (W2, W1)):
    f = cara(o, p, q)
    f.quad(B, 0, f.width, yn-1.3, yr, .02)
for p, q in ((Eo, E1), (W1, Wo)):
    f = cara(o, p, q)
    f.quad(B, 0, f.width, yn, yr)


def fila(f, ventanas, balcones=(), losas=(), color=B, vuelo=.42):
    """Face with windows (u0, u1, sill, head, panes), recessed balconies and projecting slab ledges."""
    huecos = [franja(o, f, a, b, PN, lo, hi, color, c, hondo=.25, vidrio=VID, parte=.22) for a, b, lo, hi, c in ventanas]
    huecos += [logia(o, f, a, b, PN, color, 1.0, .05, 1.05, tope=2.6, puertas=c, vidrio=VID, cerradas=.45) for a, b, c in balcones]
    muro(o, f, color, y0, yn, huecos)
    for a, b in losas:
        cornisas(o, f, BN, PN, a, b, -.2, .08, vuelo)


# North, left to right: east wing, side of the east block, both blocks with the slot, west block and wing.
f = cara(o, Eo, Ei)
fila(f, [(.9, 3.7, 1.15, 2.6, 3)], [(5.0, 7.9, 2)], [(0, f.width-.1)], vuelo=.6)
banda(o.mid, f, B, 4.2, 4.75, y0, yn-1, 0, .14)
aires(o, f, [.15], PN, .2, 0, .6)
aires(o, f, [5.3], PN, .1, .05, .4)
f = cara(o, Ei, Eb)
fila(f, [(.7, 2.3, 1.1, 2.6, 2), (3.4, 4.3, 1.1, 2.55, 1)], losas=[(0, f.width)])
f = cara(o, Eb, Es)
fila(f, [(1.0, 1.9, 1.1, 2.6, 1), (3.0, 3.75, 1.85, 2.6, 1)], losas=[(-.3, f.width)])
f = cara(o, Es, Et)
f.quad(B, 0, f.width, y0, yn)
f = cara(o, Et, S2)
fila(f, [(.8, 2.6, 1.15, 2.6, 2)], losas=[(0, 3.5)])
for p, q in ((S2, T2), (T1, S1)):
    f = cara(o, p, q)
    f.quad(shade_c(B, .9), 0, f.width, y0, yn)
f = cara(o, T2, T1)
muro(o, f, shade_c(B, .84), y0, yn, [franja(o, f, .12, 1.18, PN, 1.9, 2.75, shade_c(B, .84), 1, hondo=.3, vidrio=HUECO)])
f = cara(o, S1, Wt)
fila(f, [(.4, 2.2, 1.15, 2.6, 2)], losas=[(0, f.width)])
f = cara(o, Wt, Ws)
f.quad(B, 0, f.width, y0, yn)
f = cara(o, Ws, Wb)
fila(f, [(.35, 1.1, 1.85, 2.6, 1), (2.2, 3.1, 1.1, 2.6, 1)], losas=[(0, f.width+.3)])
f = cara(o, Wb, Wi)
fila(f, [(.9, 1.8, 1.1, 2.55, 1), (3.5, 5.1, 1.1, 2.6, 2)], losas=[(0, f.width)])
f = cara(o, Wi, Wo)
fila(f, [(3.7, 6.5, 1.15, 2.6, 3)], [(.3, 2.9, 2)], [(.1, f.width)], vuelo=.6)
banda(o.mid, f, B, 3.05, 3.5, y0, yn-1, 0, .14)
aires(o, f, [5.4], PN, .3, 0, .6)
aires(o, f, [1.0], PN, .1, .05, .4)
# End walls: a blank tan panel that stands proud, then a bay with two windows between deep slabs.
f = cara(o, Wo, V[0])
w = f.width
fin = f
planos(o, f, B, y0, yr, [(0, .5, 0, []), (.5, 4.7, .3, []), (4.7, w, 0, [
    franja(o, f, a, b, P, lo, 2.5, B, c, hondo=.25, vidrio=VID) for a, b, lo, c in ((5.5, 6.2, 1.3, 1), (7.3, 9.9, 1.0, 3))])])
cornisas(o, f, BN, P, 4.75, w, -.2, .08, .7)
aires(o, f, [6.4], P, .3, 0, .4)
g = cara(o, V[6], Eo)
w = g.width
planos(o, g, B, y0, yr, [(0, 5.9, 0, [
    franja(o, g, a, b, P, lo, 2.5, B, c, hondo=.25, vidrio=VID) for a, b, lo, c in ((1.4, 3.6, 1.0, 2), (4.7, 5.3, 1.3, 1))]), (5.9, w-.5, .3, []), (w-.5, w, 0, [])])
cornisas(o, g, BN, P, 0, 5.8, -.2, .08, .85)
aires(o, g, [5.0], P, .2, 0, .5)
fin.quad(TAN, .5, 4.7, y0, yr, .315)
g.quad(TAN, 5.9, w-.5, y0, yr, .315)
# South west: balcony bands with a big pier at the step, and recessed balconies with a clay red wall.
# Left to right: strip of small windows, balconies, pier, balconies, then slabs that turn outward at an angle.
# The two top storeys run through above the strip and the pier, a metre in from the corner.
f = cara(o, V[0], V[1])
w = f.width
arriba = logia(o, f, 1.0, w-.1, P[-2:], B, 1.1, .02, .95, tope=2.45, puertas=5, vidrio=VID, cerradas=.3)
muro(o, f, B, y0, yr, [logia(o, f, 2.75, w-.1, P[:-2], B, 1.1, .65, .95, tope=2.45, puertas=4, vidrio=VID, cerradas=.3), arriba])
ventanitas(o, f, (.95,), P[:-2], 1.25, 1.0, .95, 0, BN)
banda(o.mid, f, BN, 1.85, 2.65, y0, P[-2]-.1, -.02, .12)
f = cara(o, V[1], V[2])
f.quad(B, 0, f.width, y0, yr)
f = cara(o, V[2], V[3])
banda(o.core, f, BN, .05, 1.35, y0, P[-2]+.9, -.02, .75)
muro(o, f, B, y0, yr, [logia(o, f, 1.45, 6.3, P[:-2], B, 1.3, .65, .95, tope=2.45, puertas=3, vidrio=VID, cerradas=.3),
                       logia(o, f, 6.4, 8.9, P[:-2], B, 1.3, .3, .95, [(6.42, .65), (8.88, 2.1)], 2.45, 2, vidrio=VID),
                       logia(o, f, .1, 8.9, P[-2:], B, 1.3, .02, .95, tope=2.45, puertas=6, vidrio=VID, cerradas=.3)])
for y in P[:-2]:
    f.quad(LAD, 1.55, 2.55, y+.02, y+2.4, -1.24, o.mid)
# South east: no capture shows it.
lisas(o, V, [(V[i], V[i+1]) for i in (3, 4, 5)], B, y0, yr)
# Planting on the roof of the west block beside the slot.
for (x, z), k in ((mas(Ws, Wb, .6, 1.0), 2.2), (mas(Ws, Wb, 2.2, 1.1), 1.7), (mas(S1, Wt, 1.2, 1.2), 1.9)):
    flora.shrub(scene, o.near, x, z, o.floor+yn-1.25, k)
q = mas(Ws, Wb, .2, .6), mas(Ws, Wb, 3.6, .6)
flora.hedge(scene, o.near, q, lambda x, z: o.floor+yn-1.25, .8, 1.7)
# Parking podium: three white parapets with a groove, an open ground floor and a terrace
# with thin white posts under a wide slab that carries the tower.
lot = ccw([(-17.6, -803.2), (-17.9, -821.0), (15.2, -821.0), (15.2, -805.0), (25.4, -805.0), (25.4, -793.2), (-5.5, -796.2)])
o.plano(o.core, BN, ccw(R), y0+.02, False)
L = [tuple(p) for p in lot]
PARDO = ('Concrete', '6d5046')
GRIS = ('Concrete', 'a9a9a4')
yd = Y(15.55)
for lo, hi in ((8.3, 9.95), (11.1, 12.75), (13.9, 15.55)):
    o.masa(L, Y(lo), Y(hi), BN, set(), 1.1, bajo=GRIS)
alero = hundido(L, .9)
o.masa(alero, Y(17.7), y0+.03, BN, set(), 0, SUELO, bajo=PARDO)
o.masa(hundido(L, 6.0), o.pie, Y(17.8), OSCURO, set(), 0, None)
for f in o.frentes(L):
    for lo in (8.3, 11.1, 13.9):
        f.quad(shade_c(BN, .58), 0, f.width, Y(lo)+.72, Y(lo)+.82, .012, o.mid)
    for u in pasos(.9, f.width-.9, 5.4):
        f.box(BN, u-.3, u+.3, o.pie, Y(14.0), -1.3, -.55, back=True)
    f.quad(GRIS, .6, f.width-.6, Y(7.3), Y(8.35), -1.0)
for f in o.frentes(alero):
    for u in pasos(.2, f.width-.2, 4.4):
        x, z = f.at(u, 0, -.15)[:2]
        o.mid.post(('Metal', 'e4e4e0'), (x, z), (x, z), o.floor+yd-1.1, o.floor+Y(17.75), .08, .08, 5)
# Under the east wing there is no terrace: its lowest storey stands closed over the parapets, with two grilles.
f = cara(o, Eo, Ei)
f.quad(BN, 0, f.width, yd-1.1, y0, .12)
f.box(BN, 0, f.width, yd-.1, yd+.55, .12, .3, back=True)
for a, b in ((1.0, 3.6), (5.1, 7.6)):
    f.quad(HUECO, a, b, yd+1.35, yd+2.9, .135, o.mid)
    rayas(o.near, f, BARRA, pasos(a, b, .16), yd+1.35, yd+2.9, .17, .03)
    for h in (1.35, 2.1, 2.9):
        f.quad(BARRA, a, b, yd+h-.03, yd+h+.03, .175, o.near)
# Palms on the street side of the podium.
f = cara(o, (-17.9, -821.0), (-17.6, -803.2))
for u in (1.5, 18.8, 21.6, 24.6):
    x, z = f.at(u, 0, 1.3)[:2]
    palma(o, x, z, 3.0+scene.rng.random()*1.6, 2.3)


scene.build('Cinco torres de Marbella', limit=110000, far_limit=7000)
