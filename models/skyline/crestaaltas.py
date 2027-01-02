# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Torres de La Cresta: P.H. El Botánico, Torre La Cresta, P.H. Miranda,
P.H. 44 & Park, P.H. Lemon Tower, P.H. Elite y P.H. Republic.

Mapped: lots, shaft outlines and storey tags come from OpenStreetMap.
Measured: storey pitch, bay positions, roof steps and heights come from open Mapillary
captures. Camera tilt and position were solved against the mapped shaft corners, with two to
five captures per tower. The error is about 2 m for El Botánico and Lemon Tower, 3 m for
44 & Park and Miranda, and 4 m for Elite, La Cresta and Republic, which are seen from afar or
without their roof in the near captures. The end wall of Republic looks 11.2 to 11.7 m wide in
the captures and 9.8 m on the map; the outline stays. Estimated: depth of recesses and balconies,
colours in shade, the 9 m podium of Elite.
Faces and roofs that no capture shows stay plain. Signs are blank panels.
Heights count from the floor of each building; the notes of each tower use metres over the datum.
"""
from math import cos, dist, hypot, pi, sin
from pathlib import Path
import sys

from shapely import Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, polygons
from street_fronts import Front, shade

scene = Scene(__file__, 3144)
ALTO = 3.1
ESTRECHO = 5.3
HUECO, NEGRO = ('Glass', '272d31'), ('Metal', '2f3234')
MARCO, BARRA = ('Metal', '3d4244'), ('Metal', 'd9dad6')
SUELO = ('Concrete', 'a5a198')
CORTINAS = [('Glass', c) for c in ('4a4f4e', '5b5a52', '3b4a50', '6a675d')]
HOJA = ('44692d', '365a28', '567c36')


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
        rayas(o.near, f, marco, [u0+.04, *us[1:-1], u1-.04], y+alf, y+dintel, g+.06, .07)
        for h in [y+alf+.04, y+dintel-.04]+([y+alf+(dintel-alf)*.32] if medio else []):
            f.quad(marco, u0, u1, h-.035, h+.035, g+.075, o.near)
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


def logia(o, f, u0, u1, P, color, prof=1.3, vuelo=.5, alto=.95, linea=None, tope=2.75, puertas=3, d=0, vidrio=HUECO, losa_c=None, reja=None, cerradas=0, abre=None):
    """Stack of recessed balconies with slab edges and parapets. linea: front edge in (u, d).
    reja: railing colour instead of a solid parapet. cerradas: share glazed in by their owners."""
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
            rayas(o.near, f, reja, [u0+.06, (u0+u1)/2, u1-.06], y, y+1.05, L[0][1]-.04, .06)
        us = pasos(u0, u1, (u1-u0)/puertas)
        rayas(o.near, f, MARCO, us[1:-1], y, y+tope-.1, d-prof+.05, .08)
        f.quad(MARCO, u0, u1, y+2.25, y+2.32, d-prof+.06, o.near)
        f.quad(shade_c(color, .86), u0, u1, y+tope-.05, y+piso-.21, d-prof+.03, o.mid)
        if scene.rng.random() < cerradas:
            a = [(u, e-.14) for u, e in L]
            cinta(o.mid, f, scene.rng.choice(CORTINAS), a, y+alto, y+piso-.22)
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


def palma(t, x, z, h, high, r):
    """Small palm: a thin trunk and eight arched fronds."""
    t.near.post(('Concrete', '8a8071'), (x, z), (x, z), h, h+high, .1, .07, 5)
    y = h+high
    for k in range(8):
        a = pi*k/4+scene.rng.uniform(-.2, .2)
        c, s, up = cos(a), sin(a), scene.rng.uniform(.35, .7)*r
        rib = [(0, 0), (.45*r, up), (.85*r, up*.7), (r*1.1, 0)]
        for (d, h0), (e, g) in zip(rib, rib[1:]):
            w = .16*r
            for m in (-1, 1):
                pts = [(x+c*d, z+s*d, y+h0), (x+c*e, z+s*e, y+g), (x+c*e-s*w*m, z+s*e+c*w*m, y+g-.14*r), (x+c*d-s*w*m, z+s*d+c*w*m, y+h0-.14*r)]
                t.near.face(('Foliage', HOJA[k % 3], 'leaf'), *(pts if m > 0 else pts[::-1]), uv=[(0, 0), (.5, 0), (.5, .4), (0, .4)])


def seto(t, f, u0, u1, d0, d1, y, h=.8, cae=.0):
    """Planter green on top of a parapet; cae hangs over the edge."""
    for a, b in zip(pasos(u0, u1, 1.6), pasos(u0, u1, 1.6)[1:]):
        k = scene.rng.uniform(.6, 1.15)
        f.box(('Foliage', scene.rng.choice(HOJA), 'leaf'), a, b, y-cae, y+h*k, d0, d1, t.near)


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


# w1285277975: white tower with dark corner stripes on a green planted podium --------
o = Torre('w1285277975', 'P.H. El Botánico')
Y = lambda h: h-o.floor
B, OSC, VEG = ('Concrete', 'e9eae8'), ('Metal', '20302a'), ('Concrete', '22382a')
GR = ('Glass', '43535a')
SW, SE, NE, NW = (-1566.66, -589.08), (-1544.95, -584.07), (-1538.81, -610.34), (-1560.53, -615.35)
R = anillo('w1568097221')
alto, y0, yr = 3.16, Y(40.0), Y(90.46)
P = plantas(Y(41.97), 15, alto)
cuerpo(o, R, y0, yr, B, 1.1)
S_, E_, N_, O_ = cara(o, SW, SE), cara(o, SE, NE), cara(o, NE, NW), cara(o, NW, SW)


def caja(f, a, b, vent, d=.5, cols=2):
    """Projecting bay with one window a storey and a ledge under each box."""
    repisa(o, f, B, P, a-.06, b+.06, d, .14)
    for y, up in ((yr, True), (y0, False)):
        techo(o.core, f, B, a, b, 0, d, y, up)
    return a, b, d, [franja(o, f, *vent, P, .9, 2.25, B, cols, hondo=.2, d=d, vidrio=GR)]


def tira(f, a, b, d=0, cols=2):
    """Floor to ceiling window strip with a white ledge at each floor."""
    repisa(o, f, B, P, a-.15, b+.15, d, .22)
    for y in P:
        f.quad(BARRA, a, b, y+1.1, y+1.2, d-.07, o.near)
    return franja(o, f, a, b, P, .05, 2.3, B, cols, hondo=.16, d=d, vidrio=GR)


# South: projecting bay, window strip, white framed balconies, window strip and end balcony.
planos(o, S_, B, y0, yr, [
    (0, 1.05, 0, []), caja(S_, 1.05, 4.3, (2.05, 3.35)),
    (4.3, 22.28, 0, [tira(S_, 4.7, 5.95),
                     logia(o, S_, 6.6, 9.14, P, B, .9, .4, .95, tope=2.55, puertas=2, vidrio=GR),
                     logia(o, S_, 9.46, 14.29, P, B, .9, .4, .95, tope=2.55, puertas=3, vidrio=GR),
                     franja(o, S_, 14.61, 16.94, P, .35, 2.5, B, 2, vuelo=.3, hondo=.5, vidrio=GR),
                     tira(S_, 17.5, 18.9),
                     logia(o, S_, 19.2, 21.4, P, B, .8, .12, .95, tope=2.5, puertas=1, vidrio=GR)])])
for u in (9.3, 14.45, 17.1):                # white fins stand proud between the balconies
    banda(o.mid, S_, ('Concrete', 'f5f5f2'), u-.16, u+.16, y0, yr, -.02, .75)
# East: three stripes, balcony bay, strip and boxes that follow the steps of the outline.
planos(o, E_, B, y0, yr, [
    (0, 6.33, 0, [veta(o, E_, OSC, a, b, y0, yr-.6, 0, .06) for a, b in ((.6, 1.1), (1.4, 2.6), (3.0, 4.3))]),
    (6.33, 10.75, -.85, [franja(o, E_, 9.1, 10.4, P, .9, 2.25, B, 2, d=-.85, vidrio=GR),
                         franja(o, E_, 6.7, 7.6, P, .1, 2.2, B, 1, d=-.85, vidrio=GR)]),
    (10.75, 12.72, -1.41, [tira(E_, 11.3, 12.5, -1.41)]),
    (12.72, 18.17, -1.41, [franja(o, E_, 14.0, 15.5, P, .5, 2.25, B, 2, d=-1.41, vidrio=GR)]),
    (18.17, 20.47, 0, [logia(o, E_, 18.4, 20.25, P, B, 1.1, .45, .85, tope=2.5, puertas=1, vidrio=GR)]),
    (20.47, 23.16, -.49, [tira(E_, 21.1, 22.6, -.49)]),
    (23.16, 26.98, 0, [franja(o, E_, 24.1, 25.5, P, .9, 2.25, B, 2, vidrio=GR), veta(o, E_, OSC, 26.1, 26.8, y0, yr-.6, 0, .06)])])
for a, b, d in ((6.33, 10.8, -.85), (13.3, 16.9, -1.41), (23.5, 25.9, 0)):
    repisa(o, E_, B, P, a, b, d)
ventanitas(o, E_, [5.2], P, 1.3, .5, .6)
# North: stripes at both ends, window columns and projecting bays between them.
planos(o, N_, B, y0, yr, [
    (0, 10.7, 0, [veta(o, N_, OSC, a, b, y0, yr-.6, 0, .06) for a, b in ((.2, .7), (1.1, 1.7), (2.5, 3.6), (9.6, 10.3))]
     + [franja(o, N_, 5.8, 7.2, P, .9, 2.25, B, 2, vidrio=GR), tira(N_, 8.1, 9.3)]),
    caja(N_, 10.7, 12.4, (11.0, 12.1)), (12.4, 13.2, 0, []), caja(N_, 13.2, 14.8, (13.4, 14.5)),
    (14.8, 18.4, 0, [tira(N_, 15.7, 17.1), veta(o, N_, OSC, 17.4, 18.2, y0, yr-.6, 0, .06)]),
    caja(N_, 18.4, 21.1, (19.1, 20.4)), (21.1, 22.29, 0, [veta(o, N_, OSC, 21.45, 22.15, y0, yr-.6, 0, .06)])])
ventanitas(o, N_, [4.4], P, 1.3, .5, .6)
repisa(o, N_, B, P, 5.5, 7.5)
# West: stripes, balcony, the two mapped projections and the striped corner.
planos(o, O_, B, y0, yr, [
    (0, 6.02, 0, [veta(o, O_, OSC, a, b, y0, yr-.6, 0, .06) for a, b in ((.6, 1.2), (2.5, 3.6))]
     + [logia(o, O_, 3.95, 5.9, P, B, .8, .12, .95, tope=2.5, puertas=1, vidrio=GR)]),
    (6.02, 10.71, .92, [franja(o, O_, 8.6, 10.3, P, .9, 2.25, B, 2, d=.92, vidrio=GR)]),
    (10.71, 16.04, 0, [tira(O_, 11.1, 12.6), veta(o, O_, OSC, 12.85, 13.85, y0, yr-.6, 0, .06)]),
    (16.04, 20.8, .92, [logia(o, O_, 17.0, 20.3, P, B, .8, .15, .95, tope=2.5, puertas=2, d=.92, vidrio=GR)]),
    (20.8, 26.98, 0, [veta(o, O_, OSC, a, b, y0, yr-.6, 0, .06) for a, b in ((22.2, 23.7), (24.6, 25.4), (26.1, 26.8))])])
ventanitas(o, O_, [15.0], P, 1.3, .5, .6)
ventanitas(o, O_, [7.2], P, 1.3, .6, .7, .92)
repisa(o, O_, B, P, 6.1, 10.6, .92)
repisa(o, O_, B, P, 16.2, 20.7, .92)
# Penthouse storey over the south west bays, with the green tank house behind it.
q = ccw(rect(S_, .9, 11.9, -12.5, .02))
yp = Y(93.6)
o.masa(q, yr-1.1, yp, B, set(), .6)
for a, b, c in ((1.3, 4.0, 3), (4.5, 6.1, 2), (6.5, 8.7, 2), (9.2, 10.9, 2)):
    S_.quad(GR, a, b, P[-1]+alto+.5, yp-.75, .06, o.mid)
    rayas(o.near, S_, BARRA, pasos(a, b, (b-a)/c), P[-1]+alto+.5, yp-.75, .09, .07)
S_.quad(B, 9.2, 10.9, P[-1]+alto+.5, P[-1]+alto+.62, .1, o.near)
VERDE = ('Concrete', '3f8a5f')
S_.box(VERDE, 4.7, 12.8, yr-1, Y(96.4), -9.5, -1.0, back=True)
for u in pasos(4.7, 12.8, .9)[1:-1]:
    S_.quad(shade_c(VERDE, .86), u-.03, u+.03, yp-.6, Y(96.4), -.97, o.near)
# Podium on the mapped lot. F1 is the street front, its left end at the north.
A, Bb, C, D, E, F = o_ring = [tuple(p) for p in scene.data['w1285277975']['points'][:-1]]
top = Y(40.2)
lot = ccw(o_ring)
o.masa(lot, o.pie, top, B, set(range(6)), 1.0)
for p, q in ((A, Bb), (Bb, C)):
    f = o.cara(p, q)
    f.quad(B, 0, f.width, o.pie, top)
for u in pasos(0, dist(A, Bb), 3.05)[1:-1]:
    o.cara(Bb, A).quad(shade_c(B, .86), u-.02, u+.02, Y(21.5), top, .02, o.near)
for h in (26.0, 30.6, 35.2):
    o.cara(Bb, A).quad(shade_c(B, .86), 0, dist(A, Bb), Y(h)-.02, Y(h)+.02, .02, o.near)
f = cara(o, C, D)
ab = [(26.7, 29.1, Y(lo), Y(hi), 1.5) for lo, hi in ((29.7, 31.0), (33.0, 34.4), (36.2, 38.6))]
muro(o, f, B, o.pie, top, ab)
for a, b, lo, hi, r in ab:
    f.quad(NEGRO, a, b, lo, hi, -r)
F1 = cara(o, D, E)
w1 = F1.width
OND = [(6.8+(w1-6.8)*i/14, .25+.75*(1-cos(2*pi*i/14*1.5))/2) for i in range(15)]
DECKS = [(27.5, 29.1), (30.4, 32.0), (33.2, 34.9), (37.9, 39.6)]
F1.quad(NEGRO, 0, w1-.9, Y(27.4), top-.9, -3.2)
for h in (29.7, 32.7, 36.2):
    F1.box(('Concrete', '6c706a'), 0, w1-.9, Y(h)-.35, Y(h)-.1, -3.2, -.1)
for lo, hi in DECKS:
    fuera = [(OND[0][0], -.3), *OND, (OND[-1][0], -.3)]
    cinta(o.core, F1, VEG, [(OND[0][0], .2), (OND[-1][0], .2)], Y(lo), Y(hi))
    losa(o.mid, F1, VEG, fuera, Y(lo), Y(hi))
    for u, d in ((11.5, .8), (20.5, .8)):
        F1.box(VEG, u, u+.7, Y(lo)-.3, Y(lo)+.02, -.1, d, o.mid)
    for (a, b), (c, e) in zip(OND, OND[1:]):  # clipped hedge texture
        for k in range(5):
            s = (k+.5)/5
            u, d = a+(c-a)*s, b+(e-b)*s
            for j in range(3):
                v = Y(lo)+(hi-lo)*(j+.5)/3+scene.rng.uniform(-.12, .12)
                F1.quad(('Foliage', scene.rng.choice(('2b4a31', '223c29', '335539')), 'leaf'), u-.2, u+.2, v-.18, v+.18, d+.05, o.near)
F1.box(VEG, w1-.9, w1, o.pie, top, -.9, .3, back=True)
# Perforated white screen over the car entrance.
F1.box(B, .2, 6.8, Y(26.0), top, .9, 1.4, back=True)
for i, u in enumerate(pasos(.7, 6.4, .19)):
    for j, v in enumerate(pasos(26.8, 39.6, .19)):
        if min(abs(v-h) for h in (29.6, 33.0, 36.4)) < .12 or min(abs(u-c) for c in (1.9, 3.3, 4.7, 5.7)) < .09:
            continue
        k = (sin(u*2.3+v*.6)+sin(u*.9-v*1.2)+sin(v*2.1+u))*.4+scene.rng.uniform(-.25, .25)
        if k > -.3:
            r = .03+.035*min(1, k+.35)
            x = u+.095*(j % 2)
            F1.quad(('Metal', '5f6461'), x-r, x+r, Y(v)-r, Y(v)+r, 1.43, o.near)
for h in (29.6, 33.0, 36.4):
    F1.quad(shade_c(B, .85), .2, 6.8, Y(h)-.02, Y(h)+.02, 1.42, o.near)
# Ground floor: louvred gate, booth and ramp under the screen, then the shop front.
g0 = Y(21.6)
muro(o, F1, B, o.pie, Y(27.4), [(.2, 9.0, o.pie, Y(26.9), 5.0), (10.1, 23.7, Y(22.3), Y(25.0), .35)])
F1.quad(NEGRO, .2, 9.0, o.pie, Y(26.9), -4.95)
GARAJE = ('Concrete', '4a4d4b')
lado(o.core, F1, GARAJE, 8.98, o.pie, Y(26.9), -5, -.01)
lado(o.core, F1, GARAJE, .22, o.pie, Y(26.9), -5, -.01, False)
techo(o.core, F1, GARAJE, .2, 9.0, -5, -.01, Y(26.88))
F1.quad(('Metal', '5d625f'), .25, 4.9, g0, Y(26.8), -1.65)
for v in pasos(g0+.1, Y(26.7), .26):
    F1.quad(('Metal', 'c9cbc8'), .25, 4.9, v-.06, v+.05, -1.6, o.near)
F1.box(('Concrete', '8a3f33'), 5.0, 5.12, o.pie, Y(26.8), -1.2, -1.08, o.near)
F1.quad(('Metal', '5d625f'), .25, 2.9, g0, Y(24.6), .2)
for v in pasos(g0+.1, Y(24.5), .24):
    F1.quad(('Metal', 'dadcd9'), .3, 2.8, v-.07, v+.05, .26, o.near)
F1.box(('Concrete', '7c7f7c'), 3.3, 4.9, o.pie, Y(24.6), -1.6, .1, back=True)
F1.quad(HUECO, 3.6, 4.6, Y(22.7), Y(24.0), .13, o.mid)
F1.quad(('Glass', '3a5a50'), 10.1, 23.7, Y(22.3), Y(25.0), -.34)
for a, b in ((10.1, 13.2), (13.2, 17.6), (17.6, 20.4), (20.4, 23.7)):
    for u in pasos(a, b, 1.05):
        F1.quad(BARRA, u-.05, u+.05, Y(22.3), Y(25.0), -.29, o.near)
for h in (22.35, 24.2, 24.95):
    F1.quad(BARRA, 10.1, 23.7, Y(h)-.045, Y(h)+.045, -.27, o.near)
for u in (13.3, 19.6):
    F1.box(B, u, u+.5, Y(22.3), Y(25.0), -.34, .05, o.mid)
F1.box(('Concrete', 'c44a6e'), 12.2, 15.6, Y(25.55), Y(26.35), 0, .12)
for i in range(4):
    F1.box(('Concrete', 'a9a8a3'), 9.8, 24.0, o.pie, Y(22.25)-.16*i, .02+.35*i, .37+.35*i, o.mid if i < 3 else o.core)
for u in (9.6, 17.4, 24.4):
    x, z = F1.at(u, 0, 2.4)[:2]
    F1.box(('Concrete', '5f625f'), u-.8, u+.8, suelo(o, F1, u, 2.4)-.2, suelo(o, F1, u, 2.4)+.35, 1.9, 2.9, back=True)
    palma(o, x, z, o.floor+suelo(o, F1, u, 2.4)+.4, 2.6, 1.5)
# South west corner: green return, white parking bands, sloping soffit canopy and the residents' entrance.
f = cara(o, E, F)
for lo, hi in DECKS:
    f.quad(VEG, 0, f.width, Y(lo), Y(hi))
f.quad(NEGRO, 0, f.width, Y(27.4), top, -.4)
f.quad(VEG, 0, f.width, o.pie, Y(27.5))
f.quad(B, 0, f.width, Y(39.6), top)
f = cara(o, F, A)
ab = [(.1, 5.6, Y(lo), Y(hi), .45) for lo, hi in ((27.9, 29.7), (31.2, 32.9), (34.5, 37.7))]
muro(o, f, B, o.pie, top, [*ab, (0, 5.0, o.pie, Y(27.4), .8)])
for a, b, lo, hi, r in ab:
    f.quad(NEGRO, a, b, lo, hi, .01-r)
f.quad(B, 0, 5.0, o.pie, Y(27.4), -.79)
banda(o.mid, f, ('Concrete', '3a3d3a'), 4.9, 5.05, o.pie, Y(27.4), -.7, .05)
f.quad(('Glass', '262d2b'), 1.7, 4.5, Y(21.9), Y(24.2), -.74)
f.quad(('Glass', '3f7f62'), 1.7, 4.5, Y(24.2), Y(25.4), -.74)
rayas(o.near, f, BARRA, (1.74, 2.6, 3.55, 4.46), Y(21.9), Y(25.4), -.7, .08)
for h in (24.2, 25.36):
    f.quad(BARRA, 1.7, 4.5, Y(h)-.05, Y(h)+.05, -.69, o.near)
MADERA = ('Concrete', '7d5236')
# The outer corners come from the capture: 28.2 m at the front edge, 27.5 m at the wall.
CUB = [(-.3, 28.3, .02), (5.9, 27.5, .02), (5.4, 28.2, 2.4), (.15, 28.2, 3.3)]
o.core.solid(MADERA, [f.at(u, Y(h)-.28, d) for u, h, d in CUB], [f.at(u, Y(h), d) for u, h, d in CUB])
for k in range(1, 12):
    s = k/12
    (u, h, d), (v, g, e) = [tuple(p+(q-p)*s for p, q in zip(*par)) for par in ((CUB[0], CUB[3]), (CUB[1], CUB[2]))]
    o.near.face(shade_c(MADERA, .7), f.at(u, Y(h)-.29, d), f.at(v, Y(g)-.29, e), f.at(v, Y(g)-.29, e-.05), f.at(u, Y(h)-.29, d-.05))
o.mid.solid(('Concrete', '6b4a34'), *[[f.at(3.1+.55*cos(pi*k/8), Y(26.4)+.55*sin(pi*k/8), d) for k in range(16)] for d in (-.78, -.68)], False)
seto(o, f, 5.3, 8.4, .3, 1.5, Y(21.9), .7, .6)


# w1351860211: grey tower seen from afar, slab bands between dark vertical slots ------
o = Torre('w1351860211', 'Torre La Cresta')
Y = lambda h: h-o.floor
B, GRIS, CLARO = ('Concrete', 'dcdcd6'), ('Concrete', '9d9da3'), ('Glass', 'cfd2b4')
OSC, VID = ('Metal', '2d3639'), ('Glass', '56676b')
R = anillo('w1351860212')
n1, n2, e1, e2, c0, c1 = (-1510.97, -1070.42), (-1511.23, -1072.25), (-1527.02, -1070.01), (-1527.16, -1070.91), (-1534.51, -1069.87), (-1532.83, -1058.2)
s1, s2, s3 = (-1531.55, -1058.39), (-1530.47, -1050.85), (-1508.59, -1053.97)
y0, alto, n = Y(47.4), 2.86, 24
P = plantas(y0+.2, n, alto)
yr = P[-1]+alto+1.1
cuerpo(o, R, y0, yr, GRIS, 1.0, tope=B)
lisas(o, R, [(n1, n2), (e1, e2), (c1, s1), (s1, s2), (s3, n1)], GRIS, y0, yr)
# North: grey wall with slab lines, pale glass strip, one window column, wide windows at the west end.
f = cara(o, n2, e1)
muro(o, f, GRIS, y0, yr, [(7.7, 9.5, y0, yr-1.2, .2), franja(o, f, 12.4, 15.2, P, .95, 2.15, GRIS, 3, hondo=.3, lejos=False)])
f.quad(CLARO, 7.7, 9.5, y0, yr-1.2, -.19)
for y in P:
    banda(o.mid, f, shade_c(GRIS, .9), .2, 7.5, y-.12, y+.06, 0, .07, False)
    f.quad(BARRA, 7.7, 9.5, y-.05, y+.05, -.16, o.near)
    f.quad(BARRA, 7.7, 9.5, y+alto/2-.03, y+alto/2+.03, -.16, o.near)
rayas(o.near, f, BARRA, (7.75, 8.6, 9.45), y0, yr-1.2, -.15, .07)
f = cara(o, e2, c0)
planos(o, f, GRIS, y0, yr, [(0, f.width, 0, [franja(o, f, .7, 6.1, P, .8, 2.3, GRIS, 5, vuelo=.1, hondo=.3, vidrio=VID),
                                          veta(o, f, OSC, 6.55, 7.1, y0, yr-.4)])])
# West: one bay of windows, then a blank grey strip.
f = cara(o, c0, c1)
muro(o, f, GRIS, y0, yr, [franja(o, f, 1.6, 6.9, P, .8, 2.3, B, 4, vuelo=.12, hondo=.3, vidrio=VID)])
# South: three dark slots, white parapets in front of glass between them.
f = cara(o, s2, s3)
huecos = [veta(o, f, OSC, a, b, y0, yr-.4, 0, .5) for a, b in ((.1, .75), (6.1, 6.95), (15.35, 16.25))]
huecos += [logia(o, f, a, b, P, B, 1.2, .35, 1.1, tope=2.5, puertas=k, vidrio=('Glass', '73868c')) for a, b, k in ((.9, 5.95, 4), (7.1, 15.2, 7), (16.4, 21.3, 4))]
muro(o, f, B, y0, yr, huecos)
# Crown box behind the north edge and the raised parapet at its west end.
f = cara(o, n2, e1)
f.box(GRIS, 3.4, 11.9, yr-1, yr+3.6, -7.5, -.35, back=True)
f.box(GRIS, 3.1, 12.2, yr+3.6, yr+3.95, -7.8, -.05, o.core, back=True)
g = cara(o, e2, c0)
g.box(GRIS, 1.6, 7.3, yr-.02, yr+1.2, -2.5, -.02, back=True)
# One low level fills the lot; no capture shows it.
lot = ccw(o.ring)
o.masa(lot, o.pie, y0+.05, GRIS, set(), .15)


# w1351921095: two balcony wings beside a tall white core, on a grey and louvred podium ----
o = Torre('w1351921095', 'P.H. Miranda')
Y = lambda h: h-o.floor
B, GRIS, GCL = ('Concrete', 'efefeb'), ('Concrete', '7e8284'), ('Concrete', 'a9abab')
VID, BEIGE = ('Glass', '4d5a60'), ('Concrete', 'b9a47c')
W, E = (-1442.86, -860.76), (-1414.95, -881.32)
R = anillo('w1352263005')
y0, alto, n = Y(36.2), 2.58, 17
P = plantas(Y(36.6), n, alto)
yr = P[-1]+alto+.5
cuerpo(o, R, y0, yr, B, .7)
S_ = cara(o, W, E)


def vent(f, a, b, cols=2):
    """Full height strip: window, grey spandrel and thin white frames on each floor."""
    f.quad(VID, a, b, y0, yr-.35, -.14)
    for y in P:
        f.quad(GCL, a+.05, b-.05, y-.25, y+.6, -.12, o.mid)
        for h in (-.27, .18, .6, 2.05):
            f.quad(BARRA, a, b, y+h-.035, y+h+.035, -.09, o.near)
    rayas(o.near, f, BARRA, pasos(a+.04, b-.04, (b-a-.08)/cols), y0, yr-.35, -.085, .07)
    return a, b, y0, yr-.35, .14


def reja(f, a, b, d=.55):
    """Balcony behind four white framed glass panels."""
    for y in P:
        f.quad(BARRA, a+.02, b-.02, y+.88, y+.97, d+.02, o.near)
        f.quad(BARRA, a+.02, b-.02, y-.02, y+.12, d+.02, o.near)
        rayas(o.near, f, BARRA, pasos(a+.06, b-.06, (b-a-.12)/4), y+.1, y+.9, d+.02, .11)
    return logia(o, f, a, b, P, ('Glass', '858c8b'), 1.5, d, .95, tope=2.3, puertas=3, vidrio=HUECO, losa_c=B)


muro(o, S_, B, y0, yr, [
    vent(S_, 1.5, 2.9), vent(S_, 6.0, 7.1), logia(o, S_, 7.3, 9.6, P, B, 1.4, .7, .8, tope=2.3, puertas=2), reja(S_, 9.8, 12.8),
    vent(S_, 15.9, 17.4), (17.5, 19.4, y0, yr, .1),
    reja(S_, 22.4, 25.4), logia(o, S_, 25.5, 27.6, P, B, 1.4, .7, .8, tope=2.3, puertas=2), vent(S_, 28.0, 29.5), vent(S_, 32.5, 33.7)])
ventanitas(o, S_, [14.2, 20.7], P, 1.0, .42, .95)
S_.quad(GCL, 17.5, 19.4, y0, yr, -.09)
for y in P:
    banda(o.mid, S_, B, 17.5, 19.4, y-.1, y+.05, -.09, .05, False)
    for a, b in ((.25, 1.2), (33.95, 34.5)):
        S_.quad(NEGRO, a, b, y-.05, y+.05, .05, o.near)
for a, b in ((3.0, 5.9), (29.6, 32.4)):
    banda(o.core, S_, B, a, b, y0, yr+.25, 0, .35)
S_.quad(GRIS, 27.62, 27.96, y0, yr-.4, .03, o.mid)
# The inner west balconies go one storey higher.
S_.box(B, 7.3, 12.3, yr-.7, yr+1.2, -4, -.02, back=True)
S_.quad(HUECO, 7.6, 12.1, yr-.25, yr+.75, .04, o.mid)
# Core: slits, grey panel and a wider head above the roof.
yt = Y(91.2)
q = ccw(rect(S_, 12.3, 23.0, -7.5, .02))
o.masa(q, yr-.7, yt, B, set(), .5)
S_.quad(GCL, 16.0, 19.4, yr, yt-.15, .06)
for u in (14.3, 20.8):
    S_.quad(HUECO, u-.2, u+.2, yr+.2, yt-.8, .06, o.mid)
for y in plantas(P[-1]+alto, 4, alto):
    S_.quad(B, 16.0, 19.4, y-.05, y+.05, .1, o.near)
S_.quad(VID, 16.1, 17.4, yr+.3, yr+1.9, .1, o.mid)
for a, b in ((11.9, 12.3), (23.0, 23.35)):
    S_.box(B, a, b, Y(86.3), yt, -7.5, .02, back=True)
# Grey tank house behind the core over a dark gap.
S_.box(NEGRO, 13.2, 22.4, yr-.6, Y(83.4), -13.6, -7.5, back=True)
S_.box(GRIS, 12.5, 23.0, Y(83.4), Y(91.0), -14.3, -7.5, back=True)
# Side walls: front block with small solid balconies, back block with a window column between grey panels.
cortos = [(p, q) for p, q in zip(R, R[1:]+R[:1]) if dist(p, q) < 1.95]
lisas(o, R, [v for v in cortos if v[0][0] < -1430], GRIS, y0, yr)
lisas(o, R, [v for v in cortos if v[0][0] > -1430], B, y0, yr)
lisas(o, R, [((-1443.91, -869.05), (-1448.87, -865.4)), ((-1417.29, -888.63), (-1421.91, -885.24))], GRIS, y0, yr)
lisas(o, R, [((-1428.82, -894.53), (-1439.83, -886.44)), ((-1439.83, -886.44), (-1450.84, -878.36))], B, y0, yr)
for izq, der, giro in (((-1448.87, -865.4), (-1445.96, -861.49), False), ((-1414.37, -884.72), (-1417.29, -888.63), True)):
    f = cara(o, izq, der)
    w = f.width
    m = (lambda a, b: (w-b, w-a)) if giro else (lambda a, b: (a, b))
    f.quad(B if giro else GRIS, 0, w, y0, yr)
    if giro:
        banda(o.core, f, GRIS, *m(.02, 1.9), y0, yr-.3, 0, .05, False)
    a, b = m(2.1, 3.9)
    balcon(o, f, a, b, P, B, .85, .9, 3, 1.0)
for izq, der, giro in (((-1450.84, -878.36), (-1443.91, -869.05), False), ((-1421.91, -885.24), (-1428.82, -894.53), True)):
    f = cara(o, izq, der)
    w = f.width
    m = (lambda a, b: (w-b, w-a)) if giro else (lambda a, b: (a, b))
    f.quad(B, 0, w, y0, yr)
    a, b = m(3.1, 5.8)
    banda(o.core, f, GRIS, a, b, y0, yr-.3, 0, .05, False)
    a, b = m(9.7, 10.5)
    f.quad(NEGRO, a, b, y0, yr-.5, .04)
    a, b = m(6.7, 8.5)
    for y in P:
        f.quad(HUECO, a, b-.3, y+.95, y+2.1, .06, o.mid)
        banda(o.mid, f, B, a-.1, b, y+.1, y+.85, 0, .45)
# Podium on the mapped lot.
lot = ccw(o.ring)
top = Y(36.3)
pw, pe, ps = (-1448.27, -856.98), (-1403.44, -889.95), (-1433.54, -945.38)
o.masa(lot, o.pie, top, B, set(range(len(lot))), .9)
lisas(o, lot, [(p, q) for p, q in zip(lot, lot[1:]+lot[:1]) if {p, q}.isdisjoint({pe}) and not {p, q} <= {pw, W, E, pe}], GCL, o.pie, top)
T = cara(o, pw, pe)                       # one plane along the street; the outline bends by a few centimetres
w = T.width
u0 = 6.6                                  # where the shaft front begins
CORTE = u0+24.5
ab = [(u0+8.6, u0+14.3, Y(h)+1.25, Y(h)+3.0, 2.6) for h in (22.3, 25.5, 28.6)]+[(u0+8.6, u0+14.3, Y(31.4)+1.25, Y(36.0), 2.6),
      (u0+17.0, u0+19.2, Y(21.5), Y(33.6), .2), (u0+2.6, u0+8.5, o.pie, Y(21.8), 2.0), (u0+8.6, u0+14.3, o.pie, Y(22.3), 2.6),
      (u0+1.5, u0+2.9, Y(33.1), top-.02, .2), (u0+6.0, u0+7.1, Y(33.1), top-.02, .2)]
muro(o, T, GRIS, o.pie, Y(33.1), [h for h in ab if h[2] < Y(33)], u0+2.2, u0+8.6, .6)
lado(o.core, T, GRIS, u0+2.2, o.pie, Y(33.1), .12, .6, False)
lado(o.core, T, GRIS, u0+8.6, o.pie, Y(33.1), .12, .6)
techo(o.core, T, GRIS, u0+2.2, u0+8.6, .12, .6, Y(33.1), True)
muro(o, T, GRIS, o.pie, top, [(a, b, lo, min(hi, top-.02), r) for a, b, lo, hi, r in ab if a > u0+8], u0+8.6, CORTE, .12)
muro(o, T, B, o.pie, top, [(u0+.2, u0+2.0, o.pie, Y(21.8), 1.5), (u0+2.6, u0+8.58, o.pie, Y(21.8), .01), *[h for h in ab if h[3] == top-.02]], 0, u0+8.6, .12)
banda(o.core, T, BEIGE, u0+.35, u0+1.95, Y(22.0), Y(33.2), .12, 1.0)
T.quad(NEGRO, u0+.2, u0+2.0, o.pie, Y(21.8), -1.36)
for a, b, lo, hi, r in ab:
    T.quad(VID if b-a < 3 else NEGRO, a, b, lo, hi, .14-r)
for h in (22.3, 25.5, 28.6, 31.4):
    banda(o.core, T, B, u0+8.6, u0+10.4, Y(h)-.05, Y(h)+1.25, .7, .85)
    banda(o.core, T, B, u0+10.4, u0+14.5, Y(h)-.05, Y(h)+1.25, .7, 1.25)
    T.box(B, u0+8.62, u0+14.45, Y(h)-.05, Y(h)+.15, -2.4, 1.1, back=True)
for h in (24.0, 27.1, 30.2):
    banda(o.mid, T, B, u0+17.0, u0+19.2, Y(h)-.35, Y(h)+.35, -.05, .16)
for a, b, lo, hi in ((u0+17.0, u0+19.2, Y(21.5), Y(33.6)), (u0+1.5, u0+2.9, Y(33.1), top), (u0+6.0, u0+7.1, Y(33.1), top)):
    rayas(o.near, T, BARRA, pasos(a, b, .7), lo, hi, .02, .08)
    for v in pasos(lo, hi, 1.05):
        T.quad(BARRA, a, b, v-.035, v+.035, .03, o.near)
T.box(GCL, u0+8.0, u0+15.0, Y(36.0), Y(36.6), -2, .7)
# Louvre screen: white fins over beige parking parapets, on tall columns. It turns the east corner.
L2 = cara(o, pe, ps)
for f, a, b, fin in ((T, CORTE, w, False), (L2, 0, 15.0, True)):
    lo, hi = Y(27.0), Y(34.6)
    f.quad(NEGRO, a, b, o.pie, hi, -2.6)
    for h in (27.1, 29.1, 31.1, 33.1):
        banda(o.core, f, BEIGE, a, b, Y(h), Y(h)+1.05, -2.4, -.05, False)
    banda(o.core, f, B, a, b, hi, top, -2.6, .35)
    for k, u in enumerate(pasos(a+.1, b-.1, .34)):
        y = lo-.3*abs(k % 6-3)/1.5
        f.quad(BARRA, u-.06, u+.06, y, hi, .28, o.near if k % 4 else o.mid)
        lado(o.near, f, BARRA, u+.06, y, hi, .16, .28, False)
    banda(o.core, f, B, a, b, Y(23.5), Y(24.7), -2.2, -.3, False)
    techo(o.core, f, ('Concrete', '6f716d'), a, b, -2.6, .1, Y(27.0))
    f.quad(VID, a, b, Y(20.6), Y(23.1), -2.2)
    for u in pasos(a+.4, b-.4, (b-a-.8)/3):
        f.box(B, u-.38, u+.38, o.pie, Y(27.0), -2.4, .05, back=True)
    f.quad(GCL, a, b, Y(23.1), Y(23.5), -1.9)
    for u in pasos(a, b, 1.3):
        f.quad(BARRA, u-.04, u+.04, Y(20.6), Y(23.1), -2.16, o.near)
f = cara(o, pe, ps)
f.quad(GCL, 15.0, f.width, o.pie, top)
T.box(B, u0+26.5, u0+30.5, Y(23.3), Y(24.9), -.3, -.15)


# w995758294: lilac grey tower with teal glazing beside a balcony well -----------------
o = Torre('w995758294', 'P.H. 44 & Park')
Y = lambda h: h-o.floor
B, TEAL, CAL = ('Concrete', 'c3bfc6'), ('Glass', '5fa39f'), ('Concrete', 'dad6cf')
TOSTADO, MARCA = ('Concrete', 'a57f69'), ('Metal', 'dfe4e4')
R = anillo('w1361063938')
p1, p2, p3, p4, p5 = (-1042.95, -665.07), (-1053.79, -667.44), (-1056.51, -671.77), (-1056.07, -673.62), (-1065.0, -675.74)
y0, alto, n = Y(30.3), 3.22, 17
P = plantas(y0+.3, n, alto)
yr = P[-1]+alto+.6
cuerpo(o, R, y0, yr, B, .8)
vistas = [(p1, p2), (p2, p3), (p3, p4), (p4, p5)]
ES = [(-1042.5, -660.72), (-1043.85, -661.02), (-1044.48, -651.84), (-1045.83, -652.13), (-1046.59, -648.67)]
lado_e = [(p1, ES[1]), (ES[0], ES[2])]
lisas(o, R, [(p, q) for p, q in zip(R, R[1:]+R[:1]) if not any({p, q} == set(v) for v in vistas+lado_e)], B, y0, yr)


def teal(f, a, b, cols):
    """Large teal pane over a row of small dark ones."""
    for y in P:
        f.quad(HUECO, a, b, y+.1, y+.82, -.1, o.near)
        f.quad(MARCA, a, b, y+.82, y+.92, -.08, o.near)
        for k in range(cols):
            if scene.rng.random() < .45:
                w = (b-a)/cols
                f.quad(('Glass', scene.rng.choice(('4b86a0', '3f6f85', '6fa6a2'))), a+w*k, a+w*(k+1), y+.92, y+2.75, -.11, o.near)
    return franja(o, f, a, b, P, .05, 2.75, B, cols, hondo=.15, vidrio=TEAL, marco=MARCA, parte=0)


f = cara(o, p1, p2)
muro(o, f, B, y0, yr, [teal(f, 5.8, 8.3, 3), logia(o, f, 8.5, 9.5, P[:-2], TOSTADO, .8, .45, .8, tope=2.5, puertas=1),
                       franja(o, f, 8.5, 9.5, P[-2:], .05, 2.75, B, 1, hondo=.15, vidrio=TEAL, marco=MARCA, parte=0),
                       franja(o, f, 9.6, 11.05, P, .05, 2.75, TEAL, 1, hondo=.1, vidrio=TEAL, marco=MARCA, parte=0)])
ventanitas(o, f, [4.1], P[:-2], 1.15, .75, .75)   # none on the two top storeys
g = cara(o, p2, p3)
g.quad(TEAL, 0, g.width, y0, yr-.5)
g.quad(B, 0, g.width, yr-.5, yr)
rayas(o.near, g, MARCA, pasos(.05, 5.05, 1.0), y0, yr-.5, .04, .07)
for i, y in enumerate(P[:-1]):
    L = [(1.3, 1.5), (5.05, 1.5)]
    antepecho(o, g, CAL, L, y, .95 if i > 9 else .18, pies=.02)
    if i <= 9:
        for h in (.45, .7, .95):
            cinta(o.near, g, MARCA, [(u, d-.05) for u, d in L], y+h-.03, y+h+.03)
    g.quad(HUECO, 1.6, 4.8, y+.05, y+2.3, .07, o.mid)
    g.quad(MARCA, 0, 1.3, y-.06, y+.06, .06, o.near)
h = cara(o, p3, p4)
h.quad(B, 0, h.width, y0, yr)
f = cara(o, p4, p5)
muro(o, f, B, y0, yr, [teal(f, 3.3, 6.8, 3)])
ventanitas(o, f, [7.9], P, 1.15, .7, .75)
for i, y in enumerate(P):
    f.quad(MARCA, 3.3, 6.8, y-.14, y-.04, .03, o.near)
# East side near the north corner: two columns of small rounded balconies.
f = cara(o, ES[1], p1)
f.quad(B, 0, f.width, y0, yr)
balcon(o, f, .9, 3.1, P, CAL, .95, .8, 5, 1.2)
f = cara(o, ES[2], ES[0])
f.quad(B, 0, f.width, y0, yr)
balcon(o, f, f.width-2.9, f.width-.6, P, CAL, .95, .8, 5, 1.2)
# Raised blocks: east wing, west corner, a low one beside the well and one behind it.
f, yb = cara(o, p1, p2), Y(88.1)
f.box(B, .02, 5.2, yr-.8, yb, -5.5, -.02, back=True)
f = cara(o, p4, p5)
f.box(B, .02, 2.4, yr-.8, yr+.7, -3.0, -.02, back=True)
f.box(B, 5.4, f.width-.02, yr-.8, yb, -5.5, -.02, back=True)
f = cara(o, (-1052.7, -665.9), (-1056.1, -666.8))
f.box(B, 0, f.width, yr-.8, yb, -3.5, 0, back=True)
# Podium: a tall blank wall to the north; the other sides have no capture.
lot = ccw(o.ring)
o.masa(lot, o.pie, y0+.05, B, set(), .9)
f = cara(o, (-1035.5, -673.54), (-1063.91, -680.27))
for v in (18.2, 24.2):
    f.quad(shade_c(B, .88), 0, f.width, Y(v)-.02, Y(v)+.02, .02, o.near)


# w1316809649: cream tower with brown ribs and balconies over white parking bands --------
o = Torre('w1316809649', 'P.H. Lemon Tower')
Y = lambda h: h-o.floor
B, CAFE, TIERRA = ('Concrete', 'ebe7de'), ('Concrete', '66534c'), ('Concrete', '8f7a70')
VER, GRIS, PIED = ('Glass', '4f9080'), ('Concrete', '63605f'), ('Concrete', 'b9b3a8')
NW, NE, SE, SE2, SW = (-1070.42, -904.1), (-1041.4, -910.59), (-1036.37, -888.44), (-1037.7, -886.23), (-1064.99, -880.13)
LNE, LSE, LSW = (-1036.87, -911.61), (-1030.72, -884.51), (-1064.27, -877.0)
R = anillo('w1355564912')
y0, alto, n = Y(40.6), 2.9, 13
P = plantas(y0, n, alto)
yr = Y(79.9)
cuerpo(o, R, y0, yr, B, 1.2)
lisas(o, R, [(SE, SE2), (SE2, SW)], B, y0, yr)


def pareja(f, v1, b1, rib, b2, v2, respiros):
    """Two balcony stacks beside a brown rib, a window column on each side and thin white ledges."""
    for a, b in (v1, v2):
        cerca = [r for r in respiros if min(abs(r-a), abs(r-b)) < 2]
        a, b = min([a-.45, *[r-.6 for r in cerca]]), max([b+.45, *[r+.6 for r in cerca]])
        for y in P:
            banda(o.near, f, B, a, b, y+alto-.34, y+alto-.2, 0, .2)
            f.quad(shade_c(B, .7), a+.03, b-.03, y+alto-.5, y+alto-.34, .015, o.near)
    ventanitas(o, f, respiros, P, 1.5, .35, .45)
    banda(o.core, f, CAFE, *rib, y0, yr-1.4, 0, .5)
    return [franja(o, f, *v1, P, .95, 2.25, B, 2, vidrio=VER, marco=BARRA, lejos=False),
            logia(o, f, *b1, P, TIERRA, 1.0, .65, .8, tope=2.35, puertas=2, vidrio=VER),
            logia(o, f, *b2, P, TIERRA, 1.0, .65, .8, tope=2.35, puertas=2, vidrio=VER),
            franja(o, f, *v2, P, .95, 2.25, B, 2, vidrio=VER, marco=BARRA, lejos=False)]


O_ = cara(o, NW, SW)
muro(o, O_, B, y0, yr, pareja(O_, (6.5, 7.6), (8.4, 11.0), (11.0, 12.4), (12.4, 16.5), (17.2, 18.3), [5.2]))
E_ = cara(o, SE, NE)
muro(o, E_, B, y0, yr, pareja(E_, (4.8, 6.0), (6.5, 10.2), (10.2, 11.7), (11.7, 14.2), (14.9, 16.2), [17.5]))
# North: deep brown balconies at both ends, concrete wall, small grey balconies and a dark wall between them.
N_ = cara(o, NE, NW)
w = N_.width
muro(o, N_, B, y0, yr, [logia(o, N_, .3, 7.4, P, CAFE, 1.8, 1.3, .9, tope=2.4, puertas=4, vidrio=VER, linea=[(.3, .9), (1.6, 1.5), (7.38, 1.5)]),
                        logia(o, N_, 20.5, 28.5, P, CAFE, 1.8, 1.0, .9, tope=2.4, puertas=5, vidrio=VER)])
banda(o.core, N_, GRIS, 16.4, 20.4, y0, yr-1.4, 0, .05, False)
banda(o.core, N_, PIED, 7.5, 12.2, y0, yr-.02, 0, .6)
for y in P:
    antepecho(o, N_, GRIS, [(12.4, .9), (15.0, .9), (16.3, .5)], y, .55, pies=.01)
    N_.quad(HUECO, 12.9, 14.2, y+.1, y+2.1, .05, o.mid)
    N_.quad(HUECO, 17.3, 18.0, y+1.0, y+1.9, .09, o.mid)
    banda(o.mid, N_, CAFE, 18.5, 20.3, y-.1, y+.25, .05, .6)
# The west wall rises above its northern two thirds, with one dark notch.
yt = Y(82.0)
O_.box(B, 0, 16.0, yr-1.2, yt, -4.5, -.005, back=True)
O_.quad(HUECO, 13.1, 15.1, yr+.1, yt-.4, .03, o.mid)
O_.box(('Concrete', '8d7468'), 18.0, 22.0, yr-1.1, yr+.55, -5, -1.2, back=True)
# Podium: five parking slots on the street faces, blank elsewhere.
lot = ccw(o.ring)
o.masa(lot, o.pie, y0, B, set(range(len(lot))), .05)
lisas(o, lot, [(LNE, LSE), (LSE, LSW)], B, o.pie, y0)
F = cara(o, NW, LSW)
ab = [(4.8, 10.8, Y(a), Y(b), .5) for a, b in ((26.8, 27.8), (29.9, 30.85), (33.0, 33.95), (36.0, 36.95), (39.2, 40.15))]
ab += [(21.8, 27.5, Y(a), Y(b), .5) for a, b in ((28.9, 29.8), (31.95, 32.85), (35.0, 35.9), (39.0, 39.85))]
bajo = [(1.2, 8.6, o.pie, Y(22.7), 1.8), (10.2, 14.0, Y(18.0), Y(22.3), .9)]
muro(o, F, B, o.pie, y0, ab+bajo)
for a, b, lo, hi, r in ab+bajo:
    F.quad(NEGRO if r != .9 else VER, a, b, lo, hi, .02-r)
for a, b, lo, hi, r in ab:
    banda(o.near, F, B, a-.5, b+.1, lo-.16, lo-.02, 0, .1)
    banda(o.near, F, B, a-.5, b+.1, hi+.02, hi+.14, 0, .1)
# Field of grey slats with an uneven upper edge.
for i, u in enumerate(pasos(11.1, 18.3, .27)):
    lo = 24.6+.5*abs(sin(i*1.7))
    hi = 33.0-1.6*abs(sin(i*2.3+.6))-.7*(i < 3)
    F.box(('Concrete', ('6b6763', '7a7570', '5d5956')[i % 3]), u, u+.2, Y(lo), Y(hi), 0, .2+.16*(i*7 % 3)/2, o.mid if i % 2 else o.near)
F.quad(('Concrete', '5a5653'), 11.2, 18.4, Y(25.1), Y(31.4), .05)
# North face of the podium: white bands between open decks and the glazed ground floor.
G = cara(o, LNE, NW)
w = G.width
muro(o, G, B, o.pie, y0, [(.5, w-.3, Y(a), Y(b), 1.8) for a, b in ((26.5, 27.7), (29.9, 30.9), (33.0, 33.95), (36.0, 36.95), (39.1, 39.85))]
     + [(1.0, w-1.2, Y(18.4), Y(23.0), 1.0)])
for a, b in ((26.5, 27.7), (29.9, 30.9), (33.0, 33.95), (36.0, 36.95), (39.1, 39.85)):
    G.quad(NEGRO, .5, w-.3, Y(a), Y(b), -1.78)
    techo(o.core, G, ('Concrete', '57504a'), .5, w-.3, -1.78, -.12, Y(b)-.02)
    for u in (.9, 17.9, w-1.0):
        G.box(B, u-.3, u+.3, Y(a), Y(b), -.6, -.05, o.core)
    banda(o.near, G, B, .5, w-.3, Y(a)-.14, Y(a)-.02, 0, .1)
G.quad(('Glass', '39413f'), 1.0, w-1.2, Y(18.4), Y(23.0), -.98)
for u in pasos(1.0, w-1.2, 5.3):
    G.box(B, max(1.0, u-.2), min(w-1.2, u+.2), Y(18.4), Y(23.0), -1, -.1, o.core)
for u in pasos(1.0, w-1.2, 2.65):
    G.quad(MARCO, u-.03, u+.03, Y(18.4), Y(23.0), -.94, o.near)
# Deep white canopy round the north west corner, a lower porch on two posts and one to the south.
G.box(B, 1.0, w+.05, Y(24.4), Y(26.5), 0, 2.4)
F.box(B, -2.4, 1.5, Y(24.4), Y(26.5), 0, 1.2, back=True)
F.box(B, -1.9, 3.5, Y(21.8), Y(22.7), .05, 2.6, back=True)
for u in (.7, 2.9):
    F.box(PIED, u-.25, u+.25, o.pie, Y(21.8), 1.9, 2.4, back=True)
F.box(B, 20.6, 25.4, Y(23.0), Y(24.5), 0, 3.0)
F.box(PIED, 21.0, 21.7, o.pie, Y(23.0), 2.1, 2.8, back=True)
g1 = suelo(o, F, 3, 1.5)
F.box(B, -3.3, 7.3, g1-.5, g1+1.2, 1.9, 2.1, back=True)
seto(o, F, -2.5, 7.3, 2.4, 3.1, suelo(o, F, 3, 2.4), .6, .2)
seto(o, F, 8.0, 10.0, 1.2, 2.2, suelo(o, F, 9, 2), 1.0, .2)


# w1316810210: pale tower with bowed slabs to the south -------------------------------
o = Torre('w1316810210', 'P.H. Elite')
Y = lambda h: h-o.floor
B, CREMA, ROSA = ('Concrete', 'd9dad6'), ('Concrete', 'e6e4de'), ('Concrete', 'b9aba6')
VID, OSC = ('Glass', '4f5a62'), ('Metal', '272c30')
NW, NE, SE, SW = (-1494.31, -1109.04), (-1472.74, -1117.97), (-1470.18, -1097.83), (-1492.6, -1095.45)
R = anillo('w1351860210')
y0, alto, n = Y(51.2), 2.87, 17
P = plantas(y0, n, alto)
yr = P[-1]+alto+.9
cuerpo(o, R, y0, yr, B, .9)
# North: wide windows, two dark slots between fins, two window columns and the west bay.
N_ = cara(o, NE, NW)
muro(o, N_, B, y0, yr, [
    franja(o, N_, .5, 5.6, P, .75, 2.2, B, 5, vuelo=.08, hondo=.3, vidrio=VID),
    veta(o, N_, OSC, 6.3, 7.1, y0, P[-2]+.4, 0, .6), veta(o, N_, OSC, 8.0, 9.3, y0, P[-2]+.4, 0, .6),
    franja(o, N_, 10.0, 12.2, P, .85, 2.0, B, 2, hondo=.25, vidrio=VID),
    franja(o, N_, 13.3, 16.5, P, .85, 2.0, B, 3, hondo=.25, vidrio=VID),
    franja(o, N_, 18.0, 21.0, P, .85, 2.1, B, 3, hondo=.25, vidrio=VID)])
ventanitas(o, N_, [6.7, 8.65], P[-2:], .85, 1.0, 1.2)
for u in (5.95, 7.55, 9.65):
    banda(o.core, N_, CREMA, u-.17, u+.17, y0, yr-1.2, 0, .3)
for y in P[:-1]:
    for a, b in ((6.3, 7.1), (8.0, 9.3)):
        N_.quad(B, a, b, y-.12, y+.1, -.5, o.mid)
# East: two stacks of pale balconies beside the rounded bay.
E_ = cara(o, SE, NE)
muro(o, E_, B, y0, yr, [logia(o, E_, 3.4, 6.9, P, CREMA, 1.1, .7, .95, tope=2.3, puertas=2, vidrio=VID)], 0, 7.84)
muro(o, E_, B, y0, yr, [logia(o, E_, 14.1, 17.3, P, CREMA, 1.1, .7, .95, tope=2.3, puertas=2, vidrio=VID)], 13.24, E_.width)
L = [(7.84, 0), (9.04, .72), (10.44, 1.09), (12.01, .72), (13.24, 0)]
cinta(o.core, E_, ROSA, L, y0, yr)
for y in P:
    faja(o, E_, B, L, y-.1, y+.08, .06, o.mid)
# South: full width slab parapets in front of glass, bowed in the middle as the outline is.
S_ = cara(o, SW, SE)
L = [(.05, .0), (7.4, .0), (7.43, 1.88), (8.32, 2.67), (10.36, 2.95), (12.31, 2.71), (16.86, .11)]
DENTRO = [(.05, -1.3), (7.4, -1.3), (8.3, .4), (10.36, 1.4), (12.6, 1.0), (16.86, -1.2)]
cinta(o.core, S_, VID, DENTRO, y0, yr-.3)
CUERDA = [(.05, -.06), (7.4, -.06), (8.3, 2.5), (12.31, 2.6), (16.86, .05)]
for y in P:
    cinta(o.core, S_, CREMA, CUERDA, y-.2, y+.95)
    fuera = [(L[0][0], -1.3), *L, (L[-1][0], -1.2)]
    losa(o.mid, S_, CREMA, fuera, y-.22, y+.95)
    cinta(o.near, S_, shade_c(CREMA, .75), aparte(L, .02), y-.02, y+.03)
    for (a, b), (c, d) in zip(DENTRO, DENTRO[1:]):
        for k in range(3):
            s = k/3
            u, v = a+(c-a)*s, b+(d-b)*s
            e = .07/hypot(c-a, d-b)
            cinta(o.near, S_, MARCO, [(u, v+.05), (u+(c-a)*e, v+(d-b)*e+.05)], y+.95, y+alto-.22)
cinta(o.core, S_, B, CUERDA, yr-.9, yr)
banda(o.core, S_, CREMA, 16.9, 17.4, y0, yr, -1.2, .35)
muro(o, S_, B, y0, yr, [franja(o, S_, 18.0, 22.1, P, .85, 2.3, CREMA, 3, vuelo=.3, hondo=.4, vidrio=VID)], 17.4, S_.width)
# West: no capture. Lot level and crown box.
W_ = [(p, q) for p, q in zip(R, R[1:]+R[:1]) if all(v[0] < -1492.5 for v in (p, q))]
lisas(o, R, W_, B, y0, yr)
N_.box(B, 9.7, 17.8, yr-.9, yr+1.7, -7, -.01, back=True)
N_.box(B, 12.1, 16.9, yr+1.7, yr+2.7, -6, -.3, back=True)
N_.quad(HUECO, 15.7, 16.3, yr+.5, yr+1.5, .03, o.mid)
lot = ccw(o.ring)
o.masa(lot, o.pie, y0+.05, B, set(), .9)


# w237881171: ribbed office tower on a blue and white podium ---------------------------
o = Torre('w237881171', 'P.H. Republic')
Y = lambda h: h-o.floor
B, PAL, AZUL = ('Concrete', 'b9b1a6'), ('Concrete', 'cfccc6'), ('Concrete', '4089cf')
VID, AZV, AZO = ('Glass', '2c4054'), ('Glass', '6f9bc4'), ('Concrete', '245c9c')
a_, b_, c_, d_ = (-986.44, -1075.36), (-980.54, -1067.57), (-958.98, -1083.67), (-964.88, -1091.47)
Q0, Q1, Q2, Q3 = (-990.81, -1065.83), (-991.78, -1076.09), (-958.33, -1101.17), (-951.51, -1069.9)
R = anillo('w1349907895')
y0, alto, n = Y(33.4), 3.31, 15
P = plantas(Y(35.3), n, alto)
yr = P[-1]+alto+.1
cuerpo(o, R, y0, yr, B, 1.0, tope=PAL)


CLARA = ('Concrete', 'c5beb4')


EJES = [1.95+2.3*i for i in range(11)]


def costillas(f, ejes, nervios=True):
    """Long side: deep slots of dark blue glass, between bevelled concrete ribs where a capture shows them."""
    w = f.width
    hs = []
    for c in ejes:
        u0, u1 = c-.5, c+.5
        f.quad(VID, u0, u1, y0, yr-1.6, -.75)
        for y in P:
            f.quad(AZV, u0, u1, y-.42, y-.28, -.7, o.near)
            f.quad(AZV, u0, u1, y+.85, y+.93, -.7, o.near)
            f.quad(shade_c(VID, .7), u0, u1, y-.28, y+.1, -.72, o.mid)
        hs.append((u0, u1, y0, yr-1.6, .76))
    muro(o, f, B, y0, yr, hs)
    for a, b in zip([0]+[c+.5 for c in ejes], [c-.5 for c in ejes]+[w]) if nervios else ():
        m = (a+b)/2
        for u, e, d in ((a+.14, .13, .3), (b-.14, .13, .3), (m, .24, .42)):
            banda(o.mid, f, CLARA if e > .2 else B, u-e, u+e, y0, yr-.2, 0, d)
        for u in (a+(m-a)*.55, b-(b-m)*.55):
            f.quad(shade_c(B, .85), u-.05, u+.05, y0, yr-.2, .02, o.near)
    banda(o.core, f, PAL, 0, w, yr-.9, yr, 0, .12)


N_, S_ = cara(o, d_, a_), cara(o, b_, c_)
costillas(N_, EJES)
costillas(S_, EJES[-3:], False)          # one capture shows three slots near the east end; the rest stays plain
N_.quad(AZUL, .4, 5.4, yr-6.2, yr-1.0, .5)
lado(o.core, N_, AZUL, .4, yr-6.2, yr-1.0, 0, .5)
lado(o.core, N_, AZUL, 5.4, yr-6.2, yr-1.0, 0, .5, False)
# West end: four window columns, pale panels between the windows, dark slots at the top of the middle two.
f = cara(o, a_, b_)
cols = [(1.05, 2.15), (3.35, 4.45), (5.5, 6.65), (7.85, 8.8)]
hs = []
for i, (u0, u1) in enumerate(cols):
    Pn = P if i in (0, 3) else P[:-2]
    fin = Pn[-1]+2.5
    f.quad(('Concrete', 'c0c8cd'), u0, u1, y0, fin, -.25)
    for y in Pn:
        alta = y > P[-2]+1
        f.quad(NEGRO if alta else AZV, u0, u1, y+.95, y+2.3, -.22, o.mid)
        f.quad(('Glass', '3a5272'), u0, u1, y+.95, y+1.35, -.2, o.near)
        f.quad(('Glass', '8fb0cc'), u0, u1, y+1.95, y+2.02, -.19, o.near)
    hs.append((u0, u1, y0, fin, .26))
    if i in (1, 2):
        f.quad(NEGRO, u0, u1, P[-2]+.3, P[-1]+2.4, -1.2)
        hs.append((u0, u1, P[-2]+.3, P[-1]+2.4, 1.22))
muro(o, f, PAL, y0, yr, hs)
for a, b in zip([0]+[c[1] for c in cols], [c[0] for c in cols]+[f.width]):
    banda(o.mid, f, PAL, (a+b)/2-.3, (a+b)/2+.3, y0, yr-.2, 0, .18)
cara(o, c_, d_).quad(B, 0, 9.77, y0, yr)
# Podium: a blue fascia, a dark gap, a band of blue and white panels; the walls below stand back.
lot = ccw(o.ring)
fb, fm, fs, top = Y(30.1), Y(32.7), Y(33.2), Y(34.7)
o.masa(lot, fb, fm, AZUL, set(), 0, None, bajo=('Concrete', 'b5b5b0'))
dentro = ccw(Polygon(lot).buffer(-.7, join_style='mitre').exterior.coords[:-1])
for f in o.frentes(dentro):
    f.quad(NEGRO, 0, f.width, fm-.05, fs+.05)
o.plano(o.core, NEGRO, lot, fm)
o.masa(lot, fs, top, PAL, set(), .9, SUELO)
o.plano(o.core, NEGRO, lot, fs, False)
for f in o.frentes(lot):
    k = max(2, round(f.width/1.62))
    us = pasos(0, f.width, f.width/k)
    for i, (a, b) in enumerate(zip(us, us[1:])):
        if i % 2 == 0:
            f.quad(AZUL, a, b, fs, top, .04, o.core if f.width > 20 and i % 4 == 0 else o.mid)
        f.quad(shade_c(AZUL, .72), b-.03, b+.03, fb, fm, .03, o.near)
    for u in pasos(1.5, f.width-1.5, 7):
        f.box(PAL, u-.06, u+.06, fm, fs, -.5, -.3, o.near)
N_, W_, S_, E_ = cara(o, Q2, Q1), cara(o, Q1, Q0), cara(o, Q0, Q3), cara(o, Q3, Q2)
# North: a strip of upper windows over a blank blue sign band, then tall glass between white fins.
w, h = N_.width, 3.2


def cruce(f, d, g, e):
    """u on front f, moved back d metres, where it meets front g moved back e metres."""
    (x, z, _), (a, b, _), (r, s, _), (m, n, _) = f.at(0, 0, -d), f.at(1, 0, -d), g.at(0, 0, -e), g.at(1, 0, -e)
    a, b, m, n = a-x, b-z, m-r, n-s
    return ((r-x)*n-(s-z)*m)/(a*n-b*m)


fin = cruce(N_, h, W_, 2.6)               # the recessed walls turn the corner here
ini = cruce(W_, 2.6, N_, h)
N_.quad(PAL, 1.6, fin, Y(29.4), fb, -h)
N_.quad(HUECO, 1.6, fin, Y(27.7), Y(29.4), -h)
N_.box(AZO, 1.5, fin+.3, Y(25.5), Y(27.7), -h, -h+.45, back=True)
N_.quad(HUECO, 7.6, fin, Y(22.7), Y(25.5), -h)
N_.quad(('Concrete', '9b9c9a'), 7.6, fin, o.pie, Y(22.7), -h+.1)
N_.quad(NEGRO, 1.5, 7.6, o.pie, Y(25.5), -h-3)
for u, a in ((1.5, False), (7.6, True)):
    lado(o.core, N_, PAL, u, o.pie, Y(25.5), -h-3, -h, a)
N_.box(PAL, 4.6, 7.0, o.pie, Y(24.6), -h-.6, -h-.4, back=True)
for i, u in enumerate(pasos(7.7, fin-.1, (fin-7.8)/19)):
    banda(o.mid, N_, PAL, u-.09, u+.09, Y(22.7), Y(25.5), -h, -h+.3)
    if i in (4, 5, 17, 18):
        N_.quad(AZO, u+.1, u+1.45, Y(24.5), Y(25.45), -h+.06, o.mid)
        N_.quad(('Glass', '22303a'), u+.1, u+1.45, Y(22.1), Y(24.4), -h+.14, o.near)
        N_.quad(PAL, u+.05, u+1.5, Y(24.4), Y(24.5), -h+.16, o.near)
    if i == 0:
        N_.quad(AZO, u+.1, u+1.45, Y(22.75), Y(23.7), -h+.05, o.mid)
    if 14 <= i <= 16:
        N_.quad(AZO, u+.1, u+1.45, Y(22.75), Y(25.45), -h+.05, o.mid)
rayas(o.near, N_, PAL, pasos(1.7, fin-.1, 1.62), Y(27.7), Y(29.4), -h+.06, .1)
# Raking end pier at the east corner.
o.core.solid(PAL, [N_.at(u, o.pie, d) for u, d in ((.1, -h-4), (1.1, -h-4), (1.1, -.5), (.1, -.5))],
             [N_.at(u, fb, d) for u, d in ((.3, -h-4), (1.5, -h-4), (1.5, -1.3), (.3, -1.3))])
# West end: dark glass and a blue wall under the overhang, closed by a white pier.
w = W_.width
W_.box(AZO, ini-.3, w-1.5, Y(25.5), Y(27.7), -2.6, -2.15, back=True)
W_.quad(HUECO, ini, w-1.5, Y(27.7), fb, -2.6)
W_.quad(AZO, ini, w-1.5, o.pie, Y(25.5), -2.6)
W_.box(PAL, w-1.5, w-.6, o.pie, fb, -2.9, -.9, back=True)
rayas(o.mid, W_, PAL, pasos(ini+.2, w-1.6, 1.62), Y(22.0), Y(25.5), -2.5, .2)
rayas(o.near, W_, PAL, pasos(ini+.2, w-1.6, 1.62), Y(27.7), fb, -2.5, .1)
# South: white wall over a grey base with one metal door near its east end.
w = S_.width
S_.quad(PAL, 0, w, o.pie, fb, -1.0)
S_.quad(('Concrete', '8a8d8f'), 0, w, o.pie, Y(24.1), -.97)
S_.quad(('Metal', '8f979c'), w-5.2, w-3.9, Y(22.9), Y(25.6), -.94, o.mid)
E_.quad(PAL, 0, E_.width, o.pie, fb, -.6)


scene.build('Siete torres de La Cresta y Calle 44', limit=122000, far_limit=7000)
