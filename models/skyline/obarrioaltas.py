# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio - Panama Business Tower, Fortune Plaza, Edificio Central and the round
tower beside it, Mini Design House.

Mapped: four outlines, the tower part of Mini Design House and the storey tags
(37, 32, 43 and 18) come from OpenStreetMap. Counted and measured: bays, window
bands, slab lines, fins and panels, read from open Mapillary captures whose
cameras were solved on the mapped corners. Podium tops are uncertain by about
4 m, the roof of Fortune Plaza by 5 m. The roof of the business tower follows
the tag and its storey pitch; two far pictures that show it over the roof of
Fortune Plaza agree within 7 m, and give its lower north end.
Edificio Central is the dark office block of seven floors that carries the name
and stands on the outline (roof 25.5 m, within 3 m). The round cream and glass
tower beside it has NO mapped outline: its position (within 2.5 m), its size
and its height (43 storeys, 35 of them counted; roof 150 m, within 8 m) are
estimated from eleven pictures, three of them close. The tag of 43 storeys on
the low outline describes this round tower, not the low block. Its foot (tall
glass lobby, canopy, planters, palms) follows three close panoramas turned to
it; the planters stand up to 4 m nearer to the tower than in the pictures, to
stay off the mapped avenue. The annex behind it is seen only by its tops.
Mini Design House shows the bare concrete frame of the pictures of January
2024, seen over the shop in front of it; its plain podium box is estimated.
Estimated: depths behind glass, levels hidden by neighbours or trees. Sides
without a picture stay plain. Heights count from the floor of each building.
"""
from math import cos, dist, hypot, pi, sin
from pathlib import Path
import sys

from shapely import Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, polygons
from street_fronts import Front, shade

scene = Scene(__file__, 1604)
SUELO, HOJA = ('Concrete', 'a5a198'), ('44692d', '365a28', '567c36')
BLANCO, GRIS = ('Concrete', 'e3e5e6'), ('Concrete', '868a8f')
OSCURO, RAYA = ('Glass', '252c31'), ('Metal', '3b4348')


def ccw(points):
    return [tuple(p) for p in orient(Polygon(points), 1).exterior.coords][:-1]


class Torre:
    """One building: three detail levels, a floor and its mapped outline."""
    def __init__(self, ref, name, ring=None):
        self.core = scene.part('Torres', f'{name} · {ref}')
        self.mid = scene.part('Torres', f'Mid Relieve {name} · {ref}')
        self.near = scene.part('Detalle de torres', f'Near Detalle {name} · {ref}')
        self.ring = ccw(ring or scene.data[ref]['points'])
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


def prisma(part, color, points, lo, hi):
    ring = ccw(points)
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def cinta(part, f, color, line, y0, y1):
    """Upright strip along (u, d) points, left to right."""
    for (a, b), (c, d) in zip(line, line[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(c, y0, d), f.at(a, y0, b), f.at(a, y1, b), f.at(c, y1, d))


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


def mezclada(q, c, k):
    """Plan point q moved the share k toward c."""
    return q[0]+(c[0]-q[0])*k, q[1]+(c[1]-q[1])*k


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


def tablero(o, f, color, u0, u1, y0, y1, d0, d1, part=None, tapas=True):
    """Panel that stands proud of a wall: front, ends and, if asked, top and underside."""
    part = part or o.core
    f.quad(color, u0, u1, y0, y1, d1, part)
    lado(part, f, color, u0, y0, y1, d0, d1)
    lado(part, f, color, u1, y0, y1, d0, d1, False)
    if tapas:
        techo(part, f, color, u0, u1, d0, d1, y1, True)
        techo(part, f, color, u0, u1, d0, d1, y0)


def barrotes(part, f, color, us, y0, y1, d, w, sale=.1):
    """Window bars with depth: front and both sides."""
    for u in us:
        a, b = max(0, u-w/2), min(f.width, u+w/2)
        f.quad(color, a, b, y0, y1, d+sale, part)
        lado(part, f, color, a, y0, y1, d, d+sale)
        lado(part, f, color, b, y0, y1, d, d+sale, False)


def rotulo(o, f, color, u0, u1, y0, y1, d):
    """Blank sign panel."""
    tablero(o, f, color, u0, u1, y0, y1, d, d+.12, o.near)


def hacia(o, ring, n, k=0):
    """Number of the edge that faces plan direction n, the widest first."""
    caras = o.frentes(ring)
    return sorted((i for i, f in enumerate(caras) if f.n[0]*n[0]+f.n[1]*n[1] > .9), key=lambda i: -caras[i].width)[k]


def menos(n):
    return -n[0], -n[1]


def mezcla(a, b, k):
    """Colour a with a share k of b, for the far mesh."""
    a, b = (int(c[1], 16) for c in (a, b))
    return ''.join(f'{round((a >> s & 255)*(1-k)+(b >> s & 255)*k):02x}' for s in (16, 8, 0))


def balcones(o, f, u0, u1, P, y1, hondo, vidrio, losa=BLANCO, peto=('Glass', '86a7b4'), d=0):
    """Stack of narrow balconies in an opening: glass at the back, white slab ends, glass parapets."""
    f.quad((vidrio[0], mezcla(vidrio, losa, .16)), u0, u1, P[0], y1, d-hondo)
    for y in P:
        banda(o.mid, f, losa, u0, u1, y-.34, y, d-hondo, d+.12, False)
        f.quad(peto, u0, u1, y+.04, y+1.0, d-.02, o.near)
        banda(o.near, f, RAYA, u0, u1, y+1.0, y+1.07, d-.1, d, False)
        rayas(o.near, f, RAYA, pasos(u0, u1, 1.4)[1:-1], y, y+2.9, d-hondo+.05, .07)


def lineas(part, f, color, u0, u1, ys, alto, d):
    """Flat level lines."""
    for y in ys:
        f.quad(color, u0, u1, y-alto/2, y+alto/2, d, part)


def reja(part, f, color, u0, u1, ys, paso, y0, y1, d):
    """Curtain wall grid with relief: proud mullions and slightly lower level bars."""
    barrotes(part, f, color, pasos(u0, u1, paso)[1:-1], y0, y1, d, .06, .09)
    for y in ys:
        banda(part, f, color, u0, u1, y-.05, y+.05, d, d+.05, False)


def tonos(part, f, u0, u1, ys, alto, paso, d, colores, parte):
    """Single panes of another tone, for a share parte of the grid."""
    us = pasos(u0, u1, paso)
    for y in ys:
        for a, b in zip(us, us[1:]):
            if scene.rng.random() < parte:
                f.quad(('Glass', scene.rng.choice(colores)), a+.04, b-.04, y+.07, y+alto-.07, d, part)


def borde(puntos, y):
    """Plan position on a broken edge of (y, u) points at level y."""
    for (a, u), (b, v) in zip(puntos, puntos[1:]):
        if y <= b:
            return u+(v-u)*(y-a)/(b-a)
    return puntos[-1][1]


def vela(o, f, vidrio, canto, filo, recto, P, d0, d1, izquierda, tintes=(None,), retorno=None):
    """Folded glass sheet: filo is its broken edge as (y, u) points, recto the straight one.
    Each storey carries a white slab. izquierda: the broken edge is the left one.
    tintes: other pane tones; retorno: colour of the straight side, where the slabs stick out."""
    for (a, u), (b, v) in zip(filo, filo[1:]):
        pts = [(recto, a), (u, a), (v, b), (recto, b)] if izquierda else [(u, a), (recto, a), (recto, b), (v, b)]
        f.shape(vidrio, pts, d1)
        p, q = (f.at(u, a, e) for e in (d0, d1)), (f.at(v, b, e) for e in (d1, d0))
        pts = [*p, *q]
        o.core.face(canto, *(pts[::-1] if izquierda else pts))
    lado(o.core, f, retorno or canto, recto, filo[0][0], filo[-1][0], d0, d1, not izquierda)
    for y, up in ((filo[0][0], False), (filo[-1][0], True)):
        u = borde(filo, y)
        techo(o.core, f, canto, min(u, recto), max(u, recto), d0, d1, y, up)
    paso = P[1]-P[0]
    vuelo = .4 if retorno else -.1
    for k, y in enumerate(P):
        u = borde(filo, y)
        a, b = (u-.05, recto+vuelo) if izquierda else (recto-vuelo, u+.05)
        banda(o.mid, f, BLANCO, a, b, y-.15, y+.15, d1, d1+.34)
        if retorno:                                     # the slab tips turn the corner
            for h, up in ((-.15, False), (.15, True)):
                techo(o.mid, f, BLANCO, *sorted((recto, recto+vuelo)), d0, d1, y+h, up)
            e = recto+vuelo if izquierda else recto-vuelo
            lado(o.mid, f, BLANCO, e, y-.15, y+.15, d0, d1, not izquierda)
        alto = min(paso, filo[-1][0]-y)
        if alto < 1:
            continue
        w = [borde(filo, e) for e in (y, y+alto/2, y+alto)]
        u0, u1 = (max(w)+.05, recto-.03) if izquierda else (recto+.03, min(w)-.05)
        us = pasos(u0, u1, 1.3)
        barrotes(o.near, f, (vidrio[0], shade(vidrio[1], .62)), us[1:-1], y+.15, y+alto-.15, d1, .05, .07)
        banda(o.near, f, (vidrio[0], shade(vidrio[1], .7)), u0, u1, y+.95, y+1.0, d1, d1+.05, False)
        tono = None
        for a, b in zip(us, us[1:]):
            if scene.rng.random() < .45:
                tono = scene.rng.choice(tintes if 3 <= k <= 11 else tintes[:2]+(None,))
            if tono and tintes:
                f.quad(('Glass', tono), a+.03, b-.03, y+1.0, y+alto-.16, d1+.012, o.near)


def sillar(o, f, color, u0, u1, y0, y1, d, paso=.62):
    """Courses of small stone blocks: fine level joints and staggered upright ones."""
    junta = color[0], shade(color[1], .86)
    filas = pasos(y0, y1, paso)
    lineas(o.near, f, junta, u0, u1, filas[1:-1], .035, d+.015)
    for i, (a, b) in enumerate(zip(filas, filas[1:])):
        if i % 2:
            us = [u0+scene.rng.uniform(.3, 1.6)]
            while us[-1] < u1-2.4:
                us.append(us[-1]+scene.rng.uniform(1.6, 3.4))
            rayas(o.near, f, junta, us, a, b, d+.015, .035)


# w382503812: Fortune Plaza --------------------------------------------------
o = Torre('w382503812', 'Fortune Plaza')
A, B, C, D = [tuple(p) for p in scene.data['w382503812']['points'][:4]]
W, S, N, E = o.cara(B, A), o.cara(C, B), o.cara(A, D), o.cara(D, C)
PB, PISO = 39.7, 3.5
P, AZ = [PB+PISO*i for i in range(19)], PB+19*PISO
V = [5+2.892*i for i in range(12)]                     # parking floors
PIEDRA, TINTO = ('Concrete', '9b9ea3'), ('Glass', '55636a')
VERDE, CANTO = ('Glass', '4f9c86'), ('Glass', '1f4640')
VERDES = '3d8470', '478f7a', '6cbb9c', '86cdab', None, None   # pane tones of the folded sheets
NOCHE, AZUL = ('Glass', '27343b'), ('Glass', '4384a6')
MALVA = ('Concrete', 'd9dbdd')


def lote(x, y):
    """Plan point x metres in from the west wall and y from the north wall."""
    return W.at(y, 0, -x)[:2]


# Ground floor set back under the podium on the two street sides.
bajo = ccw([lote(3.6, 3.2), lote(3.6, 34.6), lote(.5, 34.6), lote(.5, 36.4), lote(35.9, 36.4), lote(35.9, 3.2)])
o.masa(bajo, o.pie, 5.05, ('Glass', '2b3236'), (), 0, techo=None)
zocalo = ccw([lote(.3, .6), lote(.3, 36.5), C, lote(35.98, .6)])
caras = o.masa(zocalo, 5, PB, MALVA, (0, 1, 2, 3), .9, bajo=('Concrete', '55595d'))
E.quad(MALVA, 0, E.width-.6, 5, PB, -.13)
# North: two stone sheets with the folded green glass between them.
T = 36.1
N.quad(('Glass', '2a3338'), 0, T-.3, 5, PB, -.6)
tablero(o, N, PIEDRA, .25, 14.3, 8.6, PB, -.6, 0)
tablero(o, N, PIEDRA, 23.4, T, 10, PB, -.6, 0)
sillar(o, N, PIEDRA, .25, 14.3, 8.6, PB, 0)
sillar(o, N, PIEDRA, 23.4, T, 10, PB, 0)
tablero(o, N, BLANCO, .1, 1.3, 4.9, PB, -.6, .12)
FN = [(5.05, 21.4), (10.5, 22.2), (16.3, 23.5), (23, 25.6), (30, 26.6), (36.5, 25.6), (49.5, 24.3), (AZ+.6, 24.3)]
vela(o, N, VERDE, CANTO, FN, 14.4, [*V[2:], *P], -.9, .9, False, VERDES)
# First floor: a glazed gallery over a white ledge, blank shop signs.
CLARA = 'Glass', '7d9fa9'
u0, u1, y0, d = 23.4, T, 7.1, .55
N.quad(('Glass', '4d6570'), u0, u1, y0, 9.9, d)
lado(o.core, N, ('Glass', '4d6570'), u0, y0, 9.9, -.6, d)
techo(o.core, N, BLANCO, u0, u1, 0, d, 9.9, True)
barrotes(o.near, N, BLANCO, pasos(u0, u1, 1.55), y0, 9.9, d+.04, .09)
tablero(o, N, MALVA, u0, u1, 4.9, y0, -.6, d+.12)
lineas(o.near, N, RAYA, u0, u1, (y0-.5, y0-.9), .04, d+.14)
tablero(o, N, MALVA, 1.3, 3.5, 5.2, 8.6, -.6, .3)
tablero(o, N, MALVA, 3.5, 14.4, 4.75, 5.3, -.6, .1)
for a, b in ((3.6, 8.2), (13.3, 14.3)):                 # pale windows on both sides of a dark opening
    N.quad(CLARA, a, b, 5.3, 8.1, -.35)
    lado(o.mid, N, MALVA, b, 5.3, 8.1, -.6, -.35, False)
    lado(o.mid, N, MALVA, a, 5.3, 8.1, -.6, -.35)
    barrotes(o.near, N, BLANCO, pasos(a, b, 1.15), 5.3, 8.1, -.34, .09, .12)
    banda(o.near, N, BLANCO, a, b, 7.2, 7.28, -.34, -.24, False)
rotulo(o, N, BLANCO, 9.1, 14, 4.8, 6, .1)
# Entrance: the green glass ends on a pale ledge over a recessed glass front on a raised terrace.
SELVA, LOSA = ('Glass', '24503f'), ('Concrete', 'b4b6b0')
N.shape(SELVA, [(14.45, 5.1), (21.35, 5.1), (22.1, 10.45), (14.45, 10.45)][::-1], .93, o.mid)
barrotes(o.near, N, ('Glass', '163428'), pasos(14.45, 21.5, 1.3)[1:-1], 5.1, 10.4, .93, .05, .07)
banda(o.near, N, ('Glass', '163428'), 14.45, 21.6, 7.75, 7.81, .93, .99, False)
N.box(LOSA, 14.3, 22, 4.55, 5.05, -3.1, 1.6, back=True)
N.box(LOSA, 3.7, 22.2, o.pie, 1.35, -3.15, 2.8, back=True)
N.quad(('Glass', '3f6f60'), 14.6, 22, 1.35, 4.55, -1)
lado(o.core, N, ('Glass', '3f6f60'), 14.6, 1.35, 4.55, -3.1, -1)
lado(o.core, N, ('Glass', '3f6f60'), 22, 1.35, 4.55, -3.1, -1, False)
barrotes(o.near, N, BLANCO, (14.7, 16.1, 17.5, 19.1, 20.5, 21.9), 1.35, 4.55, -.98, .11, .14)
for a, b in ((17.56, 18.27), (18.33, 19.04)):           # double door
    N.quad(('Glass', '8fa9a2'), a, b, 1.4, 3.7, -.97, o.near)
banda(o.near, N, BLANCO, 17.5, 19.1, 3.7, 3.8, -.98, -.86, False)
for i in range(9):                                      # open stair up to the ledge
    N.box(('Metal', '3a4145'), 14.45, 15.6, 1.62+.33*i, 1.69+.33*i, 2.6-.28*i, 2.9-.28*i, o.near, True)
for u in (7, 7.6, 11.5, 14):                            # slender white posts
    N.box(BLANCO, u-.09, u+.09, 1.35, 4.9, -2.1, -1.92, o.mid, True)
g = o.cara(lote(3.6, 3.2), lote(35.9, 3.2))
a = dist(g.at(0, 0)[:2], N.at(0, 0)[:2])
barrotes(o.near, g, BLANCO, pasos(21, g.width-.5, 2.1), .1, 4.9, .05, .09)
lineas(o.near, g, BLANCO, 21, g.width-.5, (2.5,), .09, .06)
for u in pasos(.4, 7.4, .5):                            # drawn curtains behind the glass
    g.quad(('Concrete', scene.rng.choice(('6b5a42', '7a684c', '594b38'))), u, u+.4, 1.4, 4.4, .05, o.near)
for u in (26, 33):
    N.box(('Concrete', '8f9396'), u-.3, u+.3, o.pie, 5, -2.2, -1.6, o.mid, True)
# West: white frame round a stack of strip windows, then two white piers.
marco = [(.3+1.3, 8.9, 50.9-h-14.46, 50.9-14.46) for h in (2.7,)]
marco += [(1.6, 8.9, 32.34-2.9*k-1.45, 32.34-2.9*k) for k in range(8)]
muro(o, W, BLANCO, 10, PB, [(a, b, c, e, .28) for a, b, c, e in marco]+[(8.9, 9.75, 10.05, PB-.02, 1.3)], 0, 9.8, .3)
W.quad(NOCHE, 8.9, 9.75, 10.05, PB-.02, -.98)
for a, b, c, e in marco:
    W.quad(AZUL, a, b, c, e, .02)
    barrotes(o.near, W, BLANCO, pasos(a, 8.2, 1.3)[1:], c, e, .06, .06)
    W.quad(NOCHE, 8.25, b, c, e, .05, o.mid)
banda(o.mid, W, BLANCO, 1.6, 9.8, PB-1.55, PB-.02, .3, .62)
lado(o.core, W, BLANCO, 0, 10, PB, -.3, .3)
techo(o.core, W, BLANCO, 0, 9.8, -.3, .3, 10)
W.quad(('Glass', '4d6570'), 0, 9.8, 7.1, 9.9, .85)
lado(o.core, W, ('Glass', '4d6570'), 9.8, 7.1, 9.9, -.3, .85, False)
lado(o.core, W, ('Glass', '4d6570'), 0, 7.1, 9.9, -.3, .85)
techo(o.core, W, BLANCO, 0, 9.8, 0, .85, 9.9, True)
barrotes(o.near, W, BLANCO, pasos(0, 9.8, 1.6), 7.1, 9.9, .9, .09)
tablero(o, W, MALVA, -.5, 9.8, 4.9, 7.1, -.3, .97)
for u0, u1 in ((9.8, 15.8), (20.8, 26.6)):
    tablero(o, W, MALVA, u0, u1, 5, 110, -3.2, .75)
    rayas(o.near, W, ('Concrete', 'b4b8bd'), ((u0+u1)/2, u1-.35), 5, 110, .77, .05)
    for y in (22, 39.7, 57.2, 74.7, 92.2):
        W.quad(('Concrete', 'b4b8bd'), u0, u1, y-.03, y+.03, .77, o.near)
W.quad(('Glass', '4a93b5'), 15.8, 19.9, 5, AZ, .1)
W.quad(NOCHE, 19.9, 20.8, 5, AZ, -.5)
lado(o.core, W, NOCHE, 19.9, 5, AZ, -.5, .1, False)
lineas(o.near, W, ('Glass', '3c6c82'), 15.8, 19.9, [*V, *P], .1, .12)
barrotes(o.near, W, ('Glass', '3c6c82'), pasos(15.8, 19.9, 1.37)[1:-1], 5, AZ, .12, .06)
# Canopy slab along the west side, on columns.
tablero(o, W, BLANCO, 9.8, 36.3, 4.55, 5, -3, 1.9)
for u in (12.5, 16.5, 20.5, 26, 31.5):
    W.box(('Concrete', 'a4a8ab'), u-.35, u+.35, o.pie, 4.55, -2.6, -1.9, o.mid, True)
# South end of the podium: four strip windows that wrap the corner.
tiras = [(PB-3.45-2.87*k, PB-1.75-2.87*k) for k in range(4)]
muro(o, S, BLANCO, 5, PB, [(.9, S.width-.05, a, b, .3) for a, b in tiras])
muro(o, W, BLANCO, 5, PB, [(26.7, 35.6, a, b, .3) for a, b in tiras], 26.6, 36.5, -.28)
S.quad(BLANCO, 0, S.width, o.pie, 5, -.05)
for a, b in tiras:
    S.quad(AZUL, .9, S.width-.05, a, b, -.3)
    W.quad(AZUL, 26.7, 35.6, a, b, -.58)
    barrotes(o.near, S, RAYA, pasos(.9, S.width-.05, 1.75)[1:-1], a, b, -.26, .06)
    barrotes(o.near, W, RAYA, pasos(26.7, 35.6, 1.7)[1:-1], a, b, -.54, .06)
banda(o.mid, S, BLANCO, 0, S.width-.05, PB-1.2, PB, 0, .22)
S.quad(('Concrete', '4b5054'), .2, S.width-.05, tiras[-1][0]-1.75, tiras[-1][0]-1.6, .02, o.mid)
# Tower over the podium.
torre = ccw([lote(*p) for p in ((.5, .8), (.5, 25.5), (3.2, 25.5), (3.2, 34.5), (35.6, 34.5), (35.6, 7), (28.8, 7), (28.8, .8))])
i, j, k, t = hacia(o, torre, W.n), hacia(o, torre, W.n, 1), hacia(o, torre, N.n), hacia(o, torre, S.n)
caras = o.masa(torre, PB-.9, AZ+1.1, NOCHE, (i, j, k, t), 1.1, tope=('Metal', '9aa3a8'))
w, r, n, s = (caras[q] for q in (i, j, k, t))
# West glass: a light and a dark bay, white slab ends by the pier.
w.quad(('Glass', '5b6d74'), .45, 5, PB-.9, AZ+1.1)
w.quad(NOCHE, 5, w.width, PB-.9, AZ+1.1)
tablero(o, w, BLANCO, 0, .45, PB, AZ+1.1, -.3, .35)
for y in P:
    if y < PB+12.5*PISO:
        banda(o.mid, w, BLANCO, 7.3, 9, y+PISO-.35, y+PISO-.1, 0, .45, False)
reja(o.near, w, RAYA, .45, 5, P, 1.5, PB, AZ+1, 0)
lineas(o.near, w, RAYA, 5, 9, P, .1, .03)
tablero(o, W, BLANCO, 6.9, 9.8, PB+13*PISO, AZ+1.1, -.8, .55)
r.quad(('Glass', '3d5757'), 0, r.width, PB-.9, AZ+1.1)
lineas(o.mid, r, ('Metal', '6d7c85'), 0, r.width, P[1:], .16, .04)
# North glass beside the folded sheet.
n.quad(('Glass', '31474a'), 0, n.width, PB-.9, AZ+1.1)
tablero(o, n, BLANCO, 0, 1.0, PB, AZ+1.1, -.3, .3)
n.quad(('Glass', '5f7f8c'), 1.25, 6.9, PB-.9, AZ+1, .05)
reja(o.near, n, RAYA, 1.25, 6.9, P, 1.4, PB, AZ+1, .05)
tonos(o.near, n, 1.25, 6.9, P, PISO, 1.4, .065, ('6d8d99', '527180', '7b9aa4'), .3)
reja(o.near, n, RAYA, 18, n.width, P, 1.5, PB, AZ+1, 0)
tonos(o.near, n, 18, n.width, P, PISO, 1.5, .012, ('39545a', '2a3f43', '45626a'), .25)
# South face, left to right: fin, balconies, grey sheet, folded sheet, dark glass, fin, balconies.
CAJA = PB+15*PISO
muro(o, s, NOCHE, PB-.9, AZ+1.1, [(.9, 3.4, PB, CAJA, 1.2), (.9, 9.5, CAJA, AZ-.2, 1.2), (28.1, 32.3, PB, AZ-.2, 1.2)])
balcones(o, s, .9, 3.4, [y for y in P if y < CAJA], CAJA, 1.2, AZUL)
balcones(o, s, .9, 9.5, [y for y in P if y >= CAJA-.1], AZ-.2, 1.2, ('Glass', '2f5578'))
balcones(o, s, 28.1, 32.3, P, AZ-.2, 1.2, AZUL)
tablero(o, s, BLANCO, 0, .9, PB, AZ+1.1, -.4, .5)
tablero(o, s, BLANCO, 26.3, 28.1, PB, AZ+1.1, -.4, .5)
tablero(o, s, TINTO, 3.4, 10.2, PB-.05, CAJA-.2, 0, .3)
tablero(o, s, BLANCO, 9.5, 10.15, CAJA-.2, AZ+1.1, 0, .45)
s.quad(TINTO, 18.6, 26.3, PB, AZ+1, .05)
for u0, u1, d in ((3.4, 8, .32), (18.8, 26.3, .07)):
    pisos = [y for y in P if y < CAJA-1 or u0 > 9]
    reja(o.near, s, ('Glass', '414d54'), u0, u1, pisos[1:], 1.5, PB, CAJA-.3 if u0 < 9 else AZ+1, d)
    tonos(o.near, s, u0, u1, pisos, PISO, 1.5, d+.012, ('4c5960', '58666d'), .15)
FS = [(PB, 9.0), (48, 10.0), (65.3, 6.5), (AZ+.6, 11.9)]
vela(o, s, VERDE, CANTO, FS, 18.7, P, -.2, 1.0, True, VERDES, ('Glass', '9db79d'))
# Roof: white box over the balconies and a glazed core.
s.box(BLANCO, .2, 8.2, AZ+1.1, AZ+4, -6.5, .3, o.mid, True)
s.box(('Glass', '4f9297'), 10.4, 20.5, AZ, AZ+7, -16, -1.5, back=True)
lineas(o.near, s, ('Metal', 'b9c6c6'), 10.4, 20.5, pasos(AZ+1.4, AZ+6.9, 1.4), .08, -1.47)
# Forecourt: ramp up to the terrace with its railing, walls on both sides.
us = pasos(-6, 11, 2.1)
suelo = [min(scene.walk_y(*N.at(u, 0, d)[:2]) for d in (5, 8))-o.floor for u in us]
rampa = [max(y+.04, suelo[0]+(1.35-suelo[0])*(u+6)/17) for u, y in zip(us, suelo)]
for u, v, a, b, g0, g1 in zip(us, us[1:], rampa, rampa[1:], suelo, suelo[1:]):
    o.core.solid(('Concrete', '9a9b97'), [N.at(*q) for q in ((u, g0-.4, 5), (v, g1-.4, 5), (v, g1-.4, 8), (u, g0-.4, 8))],
                 [N.at(*q) for q in ((u, a, 5), (v, b, 5), (v, b, 8), (u, a, 8))])
    if u > 4:
        for e in (.5, .95):
            o.near.face(BLANCO, N.at(v, b+e, 8), N.at(u, a+e, 8), N.at(u, a+e+.06, 8), N.at(v, b+e+.06, 8))
            o.near.face(BLANCO, N.at(u, a+e, 7.97), N.at(v, b+e, 7.97), N.at(v, b+e+.06, 7.97), N.at(u, a+e+.06, 7.97))
        N.box(BLANCO, u-.03, u+.03, a-.1, a+1, 7.95, 8.01, o.near, True)
N.box(('Concrete', '9a9b97'), 11, 15.6, min(suelo)-.5, 1.35, 2.8, 7.98, back=True)
N.quad(('Concrete', 'd6d8d9'), 11, 15.6, min(suelo)-.4, 1.3, 8.02, o.mid)
for e in (.5, .95):                                     # the railing goes on along the terrace
    N.box(BLANCO, 11, 15.6, 1.35+e, 1.41+e, 7.94, 8, o.near, True)
for u in (12.5, 14, 15.5):
    N.box(BLANCO, u-.03, u+.03, 1.35, 2.35, 7.95, 7.99, o.near, True)
N.box(('Concrete', 'c9cac6'), -6.2, 7.5, min(suelo)-.4, 1.65, 4.7, 4.98, o.mid, True)
N.box(('Metal', '8b979e'), -5.6, -1.7, 1.65, 9.2, 4.6, 4.9, o.mid, True)          # blank sign pylon
rotulo(o, N, BLANCO, -5.1, -2.4, 7.9, 8.8, 4.9)
rotulo(o, N, BLANCO, -5.1, -2.4, 5.9, 7.3, 4.9)
rotulo(o, N, ('Metal', '2f6ea5'), -5.3, -2.0, 1.9, 5, 4.9)
N.box(('Metal', '26352f'), -1.4, 2.8, 1.65, 5.8, 4.75, 4.9, o.mid, True)          # dark hoarding
for a, b in zip(pasos(15.7, 37, 3.5), pasos(15.7, 37, 3.5)[1:]):
    y = min(scene.walk_y(*N.at(u, 0, 6.6)[:2]) for u in (a, b))-o.floor
    N.box(('Concrete', 'd6d8d9'), a, b, y-.4, max(y+1.3, 2.3 if b < 24 else 0), 6.5, 6.75, o.mid if b < 24 else o.near, True)


# w382503809: Panama Business Tower ------------------------------------------
o = Torre('w382503809', 'Panama Business Tower')
D2, C2, E2, F2, G2 = [tuple(p) for p in scene.data['w382503809']['points'][:5]]
S, N = o.cara(F2, E2), o.cara(D2, G2)
NL = N.width
CIELO, HIELO = ('Glass', '3f92c4'), ('Glass', '93c2d8')
PARDO, SOMBRA = ('Concrete', '7d8384'), ('Glass', '232b30')
PB, PISO = 31.5, 3.5
P, AZ = [PB+PISO*i for i in range(27)], PB+27*PISO


def solar(u, d):
    """Plan point on the lot: u from the west corner of the south front, d outward."""
    return S.at(u, 0, d)[:2]


fondo = S.at(0, 0)[:2]
largo = -((G2[0]-fondo[0])*S.n[0]+(G2[1]-fondo[1])*S.n[1])
# Podium: the glass block on the north-east corner keeps its own faces.
q = lambda u, d=0: N.at(NL-u, 0, d)[:2]                 # u from the party wall with Fortune Plaza
K = o.cara(G2, F2)
KL = K.width
z = lambda u, d=0: K.at(KL-u, 0, d)[:2]                 # u from the north corner along the east side
pod = ccw([D2, C2, E2, F2, z(11.5), z(11.5, -11), q(27.0, -.02)])
caras = o.masa(pod, o.pie, PB, GRIS, [i for i, (a, b) in enumerate(zip(pod, pod[1:]+pod[:1])) if {a, b} in ({E2, F2}, {D2, q(27.0, -.02)})], 1.0)
BQ = 21.4                                               # roof of the low glass block
bloque = ccw([q(27.0, -.02), z(11.5, -11), z(11.5), G2])
o.masa(bloque, o.pie, BQ+.4, CIELO, (), .6, tope=BLANCO)
for f, a, b in ((N, 0, NL-27.05), (K, KL-11.45, KL)):
    lineas(o.near, f, ('Glass', '2b566f'), a, b, [3.06*i for i in range(1, 7)], .07, .03)
    barrotes(o.near, f, ('Glass', '2b566f'), pasos(a, b, 1.55), .2, BQ, .04, .06)
    lineas(o.mid, f, BLANCO, a, b, (BQ+.2,), .4, .05)
rotulo(o, K, ('Concrete', 'd9d2c0'), KL-11.3, KL-9.2, 6, 17, .05)
# South side of the podium: white frame, row of openings, grey sheet.
fila = [(6.2, 12.4), (13.5, 19.6), (20.5, 26), (27, 33)]
muro(o, S, ('Concrete', 'dcdcd9'), o.pie, PB, [(a, b, 27.2, 28.7, .5) for a, b in fila]+[(6.2, 37.2, 1.2, 26.4, .32)]
     + [(34.3, 36.6, y, y+1.35, .5) for y in (27.25,)])
S.quad(('Concrete', 'a5a5a2'), 6.2, 37.2, 1.2, 26.4, -.32)
S.quad(('Concrete', 'bab8b4'), 11.5, 37.2, 1.2, 26.4, -.18)
for a, b in (*fila, (34.3, 36.6)):
    S.quad(SOMBRA, a, b, 27.2, 28.7, -.5)
    rayas(o.near, S, BLANCO, pasos(a, b, 1.5)[1:-1], 27.2, 28.7, -.3, .1)
for y in (17.6, 20.8, 24):
    S.quad(SOMBRA, 34.6, 36.4, y, y+1.3, -.08, o.mid)
lineas(o.near, S, ('Concrete', '9f9f9c'), 11.5, 37.2, (7.3, 13.4, 19.5), .05, -.15)
banda(o.mid, S, BLANCO, 0, S.width, PB-.9, PB, 0, .25)
# North side: grey sheets between white piers, white head beam, entrance portico.
W2 = NL-27.02
m = lambda u0, u1: (NL-u1, NL-u0)
N.quad(GRIS, W2, NL, 10.6, PB, -.35)
N.quad(('Glass', '30383c'), W2, NL, o.pie, 10.6, -1.6)
lado(o.core, N, GRIS, W2, o.pie, 10.6, -1.6, -.02, False)
techo(o.core, N, GRIS, W2, NL, -1.6, -.35, 10.6)
for u0, u1 in ((2.1, 5.5), (14.2, 18.7)):
    tablero(o, N, BLANCO, *m(u0, u1), 4.6 if u0 < 9 else 5.2, PB+.6, -.35, .35)
tablero(o, N, BLANCO, *m(5.5, 14.2), PB-1.9, PB+.6, -.35, .35, tapas=True)
tablero(o, N, BLANCO, *m(0, 2), 4.6, PB+.6, -.35, .15)
N.quad(SOMBRA, *m(2, 2.12), 4.6, PB, -.2, o.mid)
JP = 'Concrete', '777b80'
for u0, u1, y1, paso in ((18.7, 27, PB, 2.1), (5.5, 14.2, PB-1.9, 2.2)):
    lineas(o.near, N, JP, *m(u0, u1), pasos(10.6, y1, 1.0)[1:-1], .03, -.33)
    rayas(o.near, N, JP, pasos(*m(u0, u1), paso)[1:-1], 10.6, y1, -.33, .03)
for u0, u1 in ((2.1, 5.5), (14.2, 18.7)):
    lineas(o.near, N, ('Concrete', 'bfc2c4'), *m(u0, u1), pasos(5.2, PB, 1.45)[1:-1], .035, .37)
    rayas(o.near, N, ('Concrete', 'bfc2c4'), pasos(*m(u0, u1), 1.6)[1:-1], 5.2, PB, .37, .035)
# White window frame over the entrance.
a, b = m(18.9, 27)
for u0, u1, y0, y1 in ((a, b, 9.6, 10.7), (a, b, 5.5, 6.2), (a, a+.7, 6.2, 9.6)):
    tablero(o, N, BLANCO, u0, u1, y0, y1, -1.6, .2)
N.quad(('Glass', '34454e'), a+.7, b, 6.2, 9.6, -1.2)
barrotes(o.near, N, BLANCO, pasos(a+.7, b, 1.5)[1:-1], 6.2, 9.6, -1.15, .08)
# Portico: deep canopy with a white fascia on square columns.
a, b = m(15, 26.6)
N.box(BLANCO, a, b, 5.5, 6.9, .36, 9.3, back=True)
N.quad(('Concrete', 'bfc3c5'), a+.01, b-.01, 5.66, 5.72, 9.33, o.near)
techo(o.core, N, ('Concrete', '63676b'), a+.45, b-.45, .6, 8.9, 5.49)
for u in pasos(a+.9, b-.9, 1.6):
    banda(o.near, N, ('Concrete', '7b8084'), u-.06, u+.06, 5.36, 5.48, .6, 8.9)
for u, d in ((26.2, .5), (26.2, 3.6), (19.6, 3.0), (18.3, 7.0)):
    u = NL-u
    y = min(0, scene.walk_y(*N.at(u, 0, d)[:2])-o.floor)
    N.box(BLANCO, u-.35, u+.35, y-.3, 5.5, d-.35, d+.35, back=True)
barrotes(o.near, N, ('Metal', 'c8cdcf'), pasos(NL-26, NL-15, 1.35), .1, 4.3, -1.55, .07)
lineas(o.near, N, ('Metal', 'c8cdcf'), NL-26, NL-15, (.15, 2.4, 4.3), .09, -1.54)
# Palms and a low hedge on the green in front of the portico.
for u, high in ((16.6, 5.6), (12.4, 6.2), (8.6, 5.4)):
    x, zz = N.at(NL-u, 0, 10.6)[:2]
    palma(o, x, zz, scene.walk_y(x, zz)-.1, high, 2.3)
for a, b in zip(pasos(NL-17.5, NL-6, 1.5), pasos(NL-17.5, NL-6, 1.5)[1:]):
    y = min(scene.walk_y(*N.at(u, 0, d)[:2]) for u in (a, b) for d in (11, 12))-o.floor
    N.box(('Foliage', scene.rng.choice(HOJA), 'leaf'), a, b, y-.1, y+scene.rng.uniform(.5, .75), 11, 12, o.near)
# Tower: blue glass to the roof, and a lower glass volume at the north end.
NORTE = PB+15*PISO
ala = ccw([solar(*p) for p in ((.15, -largo+11.9), (29.4, -largo+11.9), (29.4, -largo+.3), (.15, -largo+.3))])
ac = o.masa(ala, PB-1, NORTE+1.1, CIELO, (), 1.1, tope=('Metal', '8f989d'))
ala_o, ala_n, ala_e = (ac[hacia(o, ala, n)] for n in (menos(S.a), menos(S.n), S.a))
ala_o.quad(SOMBRA, 0, ala_o.width, PB-1, NORTE+1, .12)
torre = ccw([solar(*p) for p in ((.15, -.3), (35, -.3), (35, -largo+19), (29.4, -largo+19), (29.4, -largo+11.9), (.15, -largo+11.9))])
caras = o.masa(torre, PB-1, AZ+1.2, CIELO, [hacia(o, torre, menos(S.a)), hacia(o, torre, S.a)], 1.2, tope=('Metal', '8f989d'))
f, oeste, norte = (caras[hacia(o, torre, n)] for n in (S.n, menos(S.a), menos(S.n)))
este = [caras[hacia(o, torre, S.a, k)] for k in (1, 0)]
JUNTA = 'Glass', '34769d'
f.quad(HIELO, 0, 1.5, PB-1, AZ+1, .03)                  # pale strip on the corner
for g, u0, u1, pisos, top in ((f, 1.5, f.width, P, AZ), (ala_n, 0, ala_n.width, P[:15], NORTE), (ala_e, 2.7, ala_e.width, P[:15], NORTE)):
    reja(o.near, g, JUNTA, u0, u1, pisos[1:], 1.5, PB, top+1, 0)
    tonos(o.near, g, u0, u1, pisos, PISO, 1.5, .012, ('3d8ab9', '3a83b0'), .12)
    lineas(o.mid, g, ('Metal', '8f989d'), u0, u1, (top+.55,), 1.2, .06)
# Dark west side, with a stack of slabbed glass bays cut in next to the corner.
LW = oeste.width
muro(o, oeste, SOMBRA, PB-1, AZ+1.2, [(LW-4.9, LW-.7, PB, AZ-.3, 1.5)], d=.02)
oeste.quad(('Glass', '2a566f'), LW-4.9, LW-.7, PB, AZ-.3, -1.48)
for y in P:
    banda(o.mid, oeste, ('Metal', '87949a'), LW-4.9, LW-.7, y-.16, y+.16, -1.48, .14, False)
    banda(o.near, oeste, RAYA, LW-4.9, LW-.7, y+1.0, y+1.06, -.06, .02, False)
barrotes(o.near, oeste, RAYA, pasos(LW-4.9, LW-.7, 1.05)[1:-1], PB, AZ-.3, -1.46, .07)
reja(o.near, oeste, ('Metal', '39444a'), 0, LW-5, P[1:], 3, PB, AZ+1, .03)
# Grey sheets that hang in front of the glass: south and east.
LARGO_P = 109
tablero(o, f, PARDO, 24.4, 34.9, 38.9, LARGO_P, 0, 2.6)
tablero(o, f, BLANCO, 31, 34.9, 38.75, 39.2, 2.6, 2.7, o.near)
lineas(o.near, f, ('Concrete', '6d7374'), 24.4, 34.9, pasos(38.9, LARGO_P, 3.5)[1:-1], .05, 2.62)
rayas(o.near, f, ('Concrete', '6d7374'), pasos(24.4, 34.9, 3.5)[1:-1], 38.9, LARGO_P, 2.62, .05)
for y in P[1:3]:
    banda(o.mid, f, BLANCO, 33.4, 34.8, y-.3, y, 0, .5)
techo(o.mid, f, SOMBRA, 24.4, 31, .02, 2.6, 38.88)
x = este[1]                                             # long east side, left end at the south corner
b = x.width
muro(o, x, CIELO, PB-1, AZ+1.2, [(b-14.3, b-4.1, PB+.05, 56.4, 2.4)])
x.quad(('Glass', '4fa3d3'), b-14.3, b-4.1, PB+.05, 56.4, -2.38)      # blue bay under the hanging sheet
lado(o.mid, x, GRIS, b-4.12, PB+.05, 56.4, -2.38, 0)
bajos = [y for y in P if y < 56]
reja(o.near, x, JUNTA, b-14.3, b-4.1, bajos[1:], 1.5, PB+.05, 56.4, -2.37)
tonos(o.near, x, b-14.3, b-4.1, bajos, PISO, 1.5, -2.36, ('6cb6de', '3c8dbd'), .3)
for y in bajos[1:]:
    banda(o.mid, x, ('Metal', '9fb4bd'), b-14.3, b-4.1, y-.14, y+.1, -2.38, -2.1, False)
techo(o.mid, x, SOMBRA, b-14.35, b-4.05, .02, 2.58, 56.38)
tablero(o, x, ('Concrete', '8b8f8b'), b-14.4, b-4, 56.4, LARGO_P, 0, 2.6)
lineas(o.near, x, ('Concrete', '777b78'), b-14.4, b-4, pasos(56.4, LARGO_P, 3.5)[1:-1], .05, 2.62)
rayas(o.near, x, ('Concrete', '777b78'), pasos(b-14.4, b-4, 3.5)[1:-1], 56.4, LARGO_P, 2.62, .05)
x.quad(('Glass', '5d9aa0'), 0, b-14.4, PB-1, AZ+1, .1)
reja(o.near, x, ('Glass', '47797e'), 0, b-14.4, P[1:], 1.5, PB, AZ+1, .1)
tonos(o.near, x, 0, b-14.4, P, PISO, 1.5, .112, ('6daab0', '508c92', '7cb7ba'), .35)
x.quad(GRIS, b-3.2, b-.1, PB, 52.4, .1)
x.quad(SOMBRA, b-3.2, b-.1, 52.4, AZ+1, .1)
for y in pasos(52.8, AZ+.6, 1.05):
    x.quad(('Concrete', '8b8f92'), b-3.1, b-.2, y-.16, y+.16, .2, o.near)
# Stair tower with white slats on two sides.
esc = ccw([z(12.7, -.1), z(19, -.1), z(19, -10.4), z(12.7, -10.4)])
caras = o.masa(esc, PB-.9, AZ+.4, BLANCO, (), .8, tope=BLANCO)
for h in caras:
    if h not in (caras[hacia(o, esc, S.a)], caras[hacia(o, esc, menos(S.n))]):
        continue
    u0, u1 = .5, h.width-.5
    h.quad(('Glass', '8a9094'), u0, u1, PB+1.5, AZ-.6, .03)
    h.quad(('Glass', '3a4046'), u0, u1, PB+1.5, AZ-.6, .06, o.mid)
    for y in pasos(PB+1.9, AZ-1, 1.53):
        banda(o.mid, h, BLANCO, u0, u1, y-.34, y+.34, .06, .22, False)
# Dark recess between the stair tower and the north glass.
c = este[0]
c.quad(SOMBRA, 0, c.width, PB, AZ+1, .12)
ala_e.quad(SOMBRA, 0, 2.7, PB, NORTE+1, .12)


# w382489829: Edificio Central -----------------------------------------------
o = Torre('w382489829', 'Edificio Central')
P0, P1, P2, P3 = [tuple(p) for p in scene.data['w382489829']['points'][:4]]
GRANITO, VID = ('Concrete', '5f6468'), ('Glass', '39434a')
CLARO, JT = ('Concrete', '878d91'), ('Concrete', '565c61')
S, W, E = o.cara(P2, P1), o.cara(P1, P0), o.cara(P3, P2)
SL, EL = S.width, E.width
PISO, BAJO, PILA, HONDO_S = 3.25, 4.3, 7.6, 3.2        # storey, soffit, pier width, main face behind the pier
FILAS = [9.1+PISO*i for i in range(5)]                 # window sills
ALTO = 25.5
k0, k1, k2 = S.at(PILA, 0, -HONDO_S)[:2], S.at(35.1, 0, -HONDO_S)[:2], E.at(7.9, 0)[:2]
n0, n1, n2, n3 = (E.at(u, 0, d)[:2] for u, d in ((21.5, 0), (21.5, -2.4), (24.5, -2.4), (24.5, 0)))
fondo = W.at(.02, 0, -PILA)[:2]
o.masa(ccw([k0, k1, k2, n0, n1, n2, n3, P3, P0, fondo]), BAJO, ALTO, GRANITO, (), .9, bajo=('Concrete', '33373a'), tope=CLARO)
o.masa(ccw([P1, S.at(PILA, 0)[:2], fondo, P0]), BAJO, ALTO-1, GRANITO, (), .5, bajo=('Concrete', '33373a'), tope=CLARO)
E.box(GRANITO, 24.5, EL, ALTO-.9, ALTO+.7, -5, -.02, back=True)
e = [W.at(W.width-v, 0, -.03)[:2] for v in (.05, 8)]    # raised roof box on the pier, along its west face
k = [b-a for a, b in zip(S.at(0, 0)[:2], S.at(4.5, 0)[:2])]
e += [(x+k[0], zz+k[1]) for x, zz in reversed(e)]
prisma(o.core, ('Concrete', '83898d'), e, o.floor+ALTO-1.6, o.floor+ALTO+.6)
banda(o.mid, S, ('Concrete', '5a6065'), .05, 4.55, ALTO+.42, ALTO+.62, -.01, .1)
base = ccw([S.at(.4, 0, -4.6)[:2], S.at(33, 0, -5.2)[:2], E.at(10.5, 0, -2.4)[:2], E.at(24.5, 0, -.3)[:2], E.at(EL-.1, 0, -.1)[:2], W.at(.3, 0, -4.6)[:2]])
o.masa(base, o.pie, BAJO+.05, ('Glass', '2b3033'), (), 0, techo=None)
# Strip windows: reflecting panes between stone spandrels, round the cut corner.
tramos = [o.cara(q, p) for p, q in ((k0, k1), (k1, k2), (k2, n0))]
for h in tramos:
    for y in FILAS:                                     # one dark mirror, butt joints, set back in the stone
        h.quad(VID, 0, h.width, y+.02, y+2.25, .04)
        banda(o.mid, h, GRANITO, 0, h.width, y-1.0, y+.02, 0, .32, False)
        h.quad(('Concrete', '23282b'), 0, h.width, y+2.17, y+2.25, .07, o.near)
        rayas(o.near, h, ('Glass', '252d32'), pasos(0, h.width, 1.9)[1:-1], y+.02, y+2.25, .055, .03)
        rayas(o.near, h, JT, pasos(0, h.width, 1.9)[1:-1], y-1.0, y+.02, .33, .03)
    banda(o.mid, h, CLARO, 0, h.width, ALTO-1.15, ALTO-.02, 0, .32, False)
h, corte, _ = tramos
# Blank sign band over the ground floor, blank panels on the windows and the cut corner.
tablero(o, h, ('Concrete', '26292c'), 0, h.width-1, BAJO, 7.4, 0, .45)
rotulo(o, h, ('Concrete', '33373a'), .5, 8, 4.95, 7, .45)
rotulo(o, h, ('Concrete', '3c4145'), 8.3, 21.5, 4.95, 7, .45)
rotulo(o, h, ('Concrete', 'd9dddd'), 7, 12.6, 9.4, 10.9, .08)
tablero(o, corte, GRANITO, .05, corte.width-.05, BAJO, 8.4, 0, .6, o.mid)
rotulo(o, corte, ('Concrete', '9a3d3f'), .1, 2.6, 4.5, 7, .6)
rotulo(o, tramos[2], ('Concrete', 'd0d4d3'), .5, 4.6, 4.9, 8.6, .34)
g = o.cara(S.at(33, 0, -5.2)[:2], S.at(.4, 0, -4.6)[:2])
g.quad(('Concrete', 'bcd0bf'), 15.5, 31, .4, 3.9, .05, o.near)
g.quad(('Concrete', 'eef0ec'), 15.8, 20.5, .6, 3.7, .08, o.near)
barrotes(o.near, g, ('Metal', '8a9094'), pasos(6, 15, 1.5), .1, 4.2, .06, .07)
# Pier: polished slabs with fine joints, one deeper joint, glass stack on the west side.
for h, u0, u1 in ((S, 0, PILA), (W, 0, W.width), (o.cara(k0, S.at(PILA, 0)[:2]), 0, HONDO_S)):
    lineas(o.near, h, JT, u0, u1, pasos(BAJO, ALTO-1.1, 1.28)[1:-1], .035, .02)
    rayas(o.near, h, JT, pasos(u0, u1, 1.4)[1:-1], BAJO, ALTO-1, .02, .025)
S.quad(CLARO, 0, PILA, BAJO, BAJO+.35, .03, o.mid)
W.quad(('Glass', '6a767d'), 9, 15.5, BAJO, ALTO-2, .05)
lineas(o.mid, W, GRANITO, 9, 15.5, [y-.45 for y in FILAS], .8, .08)
# East side: recessed balconies and a second, higher pier.
h = o.cara(n2, n1)
for y in FILAS:
    h.quad(OSCURO, .1, 2.9, y, y+2.3, .04, o.mid)
    E.box(GRANITO, 21.5, 24.5, y-.4, y+.8, -2.39, -.1, o.mid)
E.quad(('Concrete', '9da3a6'), 25.4, 28, BAJO, ALTO+.4, .05)
lineas(o.near, E, JT, 24.5, EL, pasos(BAJO, ALTO+.5, 1.28)[1:-1], .035, .07)
# Planting: hedge and palms by the pier, a big hedge in front of the cut corner.
plantas = [(u, .9, 2.1, 1.3, 1.7) for u in pasos(.2, 4.2, 1.35)[:-1]]
for u, d0, d1, bajo, alto in plantas:
    y = min(scene.walk_y(*S.at(v, 0, d)[:2]) for v in (u, u+1.35) for d in (d0, d1))-o.floor
    S.box(('Foliage', scene.rng.choice(HOJA), 'leaf'), u, u+1.35, y-.1, y+scene.rng.uniform(bajo, alto), d0, d1, o.near)
us = pasos(1, corte.width+5.5, 1.4)
for u, v in zip(us, us[1:]):
    for d0, d1 in ((.9, 2.2), (2.2, 3.5)):
        y = min(scene.walk_y(*corte.at(a, 0, d)[:2]) for a in (u, v) for d in (d0, d1))-o.floor
        corte.box(('Foliage', scene.rng.choice(HOJA), 'leaf'), u, v, y-.1, y+scene.rng.uniform(2.1, 2.5), d0, d1, o.near)
for u, d, high in ((.3, 1.2, 5.6), (1.4, 1.0, 7.2), (2.5, 1.3, 6.2)):
    x, zz = S.at(u, 0, d)[:2]
    palma(o, x, zz, scene.walk_y(x, zz)-.1, high, 1.6)


# Round tower beside Edificio Central: no mapped outline, all of it estimated -
EJE = 129.5*pi/180                                      # the nose looks south-east
AX, LAT = (sin(EJE), -cos(EJE)), (-cos(EJE), -sin(EJE))


def rt(p, q):
    """Plan point p metres ahead of the nose tip and q metres to the north-east side."""
    return -480.2+p*AX[0]+q*LAT[0], -1542.2+p*AX[1]+q*LAT[1]


def pano(a, b, fuera):
    """Front between two (p, q) points that looks toward plan direction fuera."""
    f = o.cara(rt(*a), rt(*b))
    d = fuera[0]*AX[0]+fuera[1]*LAT[0], fuera[0]*AX[1]+fuera[1]*LAT[1]
    return f if f.n[0]*d[0]+f.n[1]*d[1] > 0 else o.cara(rt(*b), rt(*a))


RADIO, MEDIO = 14.7, 9.5                                # nose radius, half width of the body


def proa(s):
    """Point of the nose curve s metres from its tip, to the north-east when positive."""
    return RADIO*(cos(s/RADIO)-1), RADIO*sin(s/RADIO)


def hombro(k, m=1):
    """Rounded pale panel from the end of the nose curve (k=0) to the recess (k=1)."""
    p, q = proa(10.9)
    return p+(-8.5-p)*(1-cos(k*pi/2)), m*(q+(MEDIO-q)*sin(k*pi/2))


PASO, VESTIBULO = 3.317, 6.9                            # storey pitch; the lobby is two storeys high
NIV = [0, *(VESTIBULO+PASO*i for i in range(43))]       # floor levels; the last one is the roof
TEJADO, CORONA, ALETA, ALA = NIV[43], 150.5, 157, 131
CALADO, LLENO = 6, 20                                   # first storey with bays; on the nose 19 and 20 are recessed
HUECO, SOFITO = NIV[LLENO-1], NIV[LLENO+1]
CREMA, MARFIL, PANEL = ('Concrete', 'f3ead3'), ('Concrete', 'f0ede3'), ('Concrete', 'ccd3d2')
ARENA, CAL2, MURO = ('Concrete', 'b9ae9a'), ('Concrete', 'efebdf'), ('Concrete', 'a6abac')
VID1, VID2, MARCO = ('Glass', '59676e'), ('Glass', '2e373c'), ('Metal', 'eceae2')
orilla = [proa(s) for s in (-10.9, -9.4, -8, -6.77, -5.53, -4.3, -3.17, -2.03, -.9, .9, 2.03, 3.17, 4.3, 5.53, 6.77, 8, 9.4, 10.9)]
curva = [hombro(k/6) for k in range(1, 7)]
cuerpo = [*orilla, *curva, (-8.5, 8.3), (-12, 8.3), (-12, -5.8), (-8.5, -5.8), *[(p, -q) for p, q in reversed(curva)]]
nucleo = [(-12, 11.6), (-18, 11.6), (-18, -7.3), (-13.2, -7.3), (-13.2, -5.8), (-12, -5.8)]
ala = [(-18, 16.3), (-22.4, 16.3), (-22.4, 18.2), (-26.2, 18.2), (-26.6, 15.5), (-26.75, 12), (-26.6, 8.5), (-26.2, 5.5), (-18, 5.5)]
o = Torre('sin contorno', 'Torre redonda junto a Edificio Central', [rt(*p) for p in cuerpo])
plan = lambda ring: ccw([rt(*p) for p in ring])
todas = range(40)
o.masa(plan(cuerpo), 0, CORONA, MARFIL, todas, CORONA-TEJADO, tope=MARFIL)
o.masa(plan(nucleo), 0, CORONA, ARENA, todas, 1.1, tope=ARENA)
o.masa(plan(ala), 0, ALA, CAL2, todas, 1.2, tope=CAL2)
aleta = plan([(-12, 11.6), (-18, 11.6), (-18, -1.5), (-12, -1.5)])
o.masa(aleta, TEJADO, ALETA, ARENA, [hacia(o, aleta, n) for n in (AX, LAT)], .8, tope=CREMA)


def huecos(f, u0, u1, pisos, y0, y1, d, luces, vidrio=VID2, pared=ARENA, antepecho=True, parte=None):
    """Column of windows on a wall: one per storey, with frame, lights and a sill ledge."""
    a, b = pisos[0], pisos[-1]
    f.quad((vidrio[0], mezcla(vidrio, pared, 1-(y1-y0)/PASO)), u0, u1, NIV[a]+y0, NIV[b]+y1, d+.02)
    for k in pisos[:-1]:
        f.quad(pared, u0-.01, u1+.01, NIV[k]+y1, NIV[k+1]+y0, d+.06, o.mid)
    for k in pisos:
        y = NIV[k]
        f.quad(vidrio, u0, u1, y+y0, y+y1, d+.045, o.mid)
        barrotes(o.near, f, MARCO, pasos(u0+.04, u1-.04, (u1-u0-.08)/luces), y+y0, y+y1, d+.05, .07, .05)
        for e in (y+y0, y+y1-.07):
            f.quad(MARCO, u0, u1, e, e+.07, d+.11, o.near)
        if antepecho:
            banda(o.mid, f, pared, u0-.15, u1+.15, y+y0-.22, y+y0-.02, d, d+.3, False)


LUNA, OLIVA, OFICINA = ('Glass', '262e2f'), ('Glass', '66683f'), ('Glass', '2f3a40')


def vestibulo(f, vidrio, partes=2):
    """One piece of the tall glass lobby: panes between thin mullions, a transom and a pale foot."""
    L = f.width
    f.quad(vidrio, 0, L, o.pie, NIV[1]-.5, -.12)
    banda(o.mid, f, MARFIL, 0, L, o.pie, .3, -.12, .1, False)
    techo(o.mid, f, CREMA, 0, L, -.3, .22, NIV[1]-.88)
    barrotes(o.near, f, MARCO, pasos(0, L, L/partes)[:-1], .3, NIV[1]-.85, -.1, .06, .08)
    banda(o.near, f, MARCO, 0, L, 3.25, 3.35, -.1, 0, False)


# Nose: bays of three panes between cream columns, a thin curved slab on every storey.
for i, (a, b) in enumerate(zip(orilla, orilla[1:])):
    m = (a[0]+b[0])/2+RADIO, (a[1]+b[1])/2
    f = pano(a, b, m)
    L = f.width
    f.quad(MARFIL, 0, L, TEJADO-.1, CORONA, .02)
    vestibulo(f, OLIVA if i in (0, 1, 8) else LUNA, 1)
    if 0 < i < 16:                                      # five storeys of unbroken dark glass
        f.quad(OFICINA, 0, L, NIV[1], NIV[CALADO], -.3)
        barrotes(o.near, f, ('Metal', '59646a'), (0, L/2), NIV[1], NIV[CALADO], -.28, .05, .05)
        for k in range(1, CALADO):
            if 1 < i < 15 and scene.rng.random() < .4:
                f.quad(('Glass', scene.rng.choice(('4a5a62', '6f8894', '55594f', '27302f'))), .05, L/2-.05, NIV[k]+.2, NIV[k+1]-.55, -.285, o.near)
    if i in (0, 16):                                    # narrow balconies in a dark slot
        f.quad((VID2[0], mezcla(VID2, CREMA, .25)), 0, L, NIV[1], TEJADO, -1.3)
        lado(o.core, f, ARENA, 0, NIV[1], TEJADO, -1.3, 0, False)
        lado(o.core, f, ARENA, L, NIV[1], TEJADO, -1.3, 0)
        for k in range(1, 43):
            banda(o.mid, f, CREMA, 0, L, NIV[k]-.3, NIV[k]+.06, -1.3, .22, False)
            for e in (.45, .8, 1.1):
                banda(o.near, f, MARCO, 0, L, NIV[k]+e-.03, NIV[k]+e+.03, .05, .1, False)
            rayas(o.near, f, MARCO, (L*.5,), NIV[k]+.06, NIV[k]+2.9, -1.25, .09)
    elif i in (1, 8, 15):                               # cream columns
        for y, e in ((NIV[CALADO], HUECO), (SOFITO, TEJADO)) if i == 8 else ((NIV[1], TEJADO),):
            f.quad(CREMA, 0, L, y, e, .03)
            lado(o.core, f, CREMA, 0, y, e, -.3, .03)
            lado(o.core, f, CREMA, L, y, e, -.3, .03, False)
    else:
        f.quad((VID1[0], mezcla(VID1, MARFIL, .22)), 0, L, NIV[CALADO], HUECO, -.3)
        f.quad((VID1[0], mezcla(VID1, MARFIL, .22)), 0, L, SOFITO, TEJADO, -.3)
        for k in range(CALADO, 43):
            y = NIV[k]
            if k in (LLENO-1, LLENO):
                continue
            f.quad(VID1, 0, L, y+.1, y+3.1, -.28, o.mid)
            banda(o.near, f, MARCO, 0, L, y+.86, y+.95, -.27, -.16, False)
            f.quad(MARCO, 0, L, y+3, y+3.12, -.2, o.near)
            borde_u = (0, L) if i in (5, 10) else (0,) if i in (2, 9, 12) else (0, L)
            barrotes(o.near, f, MARCO, borde_u, y+.1, y+3.05, -.27, .13, .13)
            if scene.rng.random() < .3:                 # drawn curtains
                f.quad(('Glass', scene.rng.choice(('a7aaa4', '8d9698', '6f7d84'))), .07, L-.07, y+.97, y+2.98, -.255, o.near)
        if i in (5, 11):                                # white pier between two bays
            for y, e in ((NIV[CALADO], HUECO), (SOFITO, TEJADO)):
                tablero(o, f, MARFIL, 0 if i == 11 else L-.3, .3 if i == 11 else L, y, e, -.3, .02, o.mid, False)
    if i not in (0, 16):
        for k in range(1, 43):
            if k == LLENO and 1 < i < 15:
                continue
            bajo, alto = (.85, .12) if k == 1 else (.5, .12) if k <= CALADO else (.28, .08)
            banda(o.mid, f, CREMA, -.012, L+.012, NIV[k]-bajo, NIV[k]+alto, -.3, .22, False)
            if k <= CALADO:                             # second moulding of the thick lower rings
                banda(o.near, f, CREMA, -.02, L+.02, NIV[k]-.1, NIV[k]+.1, .2, .34, False)
# The deep crescent terrace, two storeys high: glass on a straight line behind the curve.
g, y = pano(orilla[2], orilla[15], (1, 0)), HUECO
g.quad(VID2, 0, g.width, y, SOFITO, -.8)
barrotes(o.near, g, MARCO, pasos(0, g.width, 1.2), y+.1, SOFITO-.3, -.78, .1)
banda(o.mid, g, CREMA, 0, g.width, NIV[LLENO]-.3, NIV[LLENO]+.05, -.8, -.6, False)
terraza = [orilla[2], *orilla[3:15], orilla[15]]
for h, arriba in ((y+.02, True), (SOFITO-.3, False)):
    o.plano(o.mid, CREMA if arriba else ('Concrete', '9d927d'), [rt(p-.3, q) for p, q in terraza], h, arriba)
for a, b in zip(terraza, terraza[1:]):
    f = pano(a, b, ((a[0]+b[0])/2+RADIO, (a[1]+b[1])/2))
    f.quad(MARFIL, 0, f.width, y, y+.45, -.02, o.mid)
# Smooth pale panels on both shoulders, with a joint on every storey.
for m in (1, -1):
    puntos = [hombro(k/6, m) for k in range(7)]
    for k, (a, b) in enumerate(zip(puntos, puntos[1:])):
        f = pano(a, b, (1-k/6, m))
        f.quad(PANEL, 0, f.width, NIV[1]-.5, CORONA, .02)
        vestibulo(f, OLIVA if m < 0 and k < 3 else LUNA, 1)
        banda(o.mid, f, CREMA, 0, f.width, NIV[1]-.85, NIV[1]+.12, -.12, .22, False)
        lineas(o.near, f, ('Concrete', '9ea7a8'), 0, f.width, NIV[2:], .06, .035)
        if k in (2, 4):
            rayas(o.near, f, ('Concrete', 'b3bcbc'), (0,), NIV[1]+.2, CORONA-.3, .04, .04)
    fondo = 8.3 if m > 0 else -5.8
    f = pano((-8.5, MEDIO*m), (-8.5, fondo), (-1, 0))
    f.quad(PANEL, 0, f.width, o.pie, CORONA)
    # Recess behind the panel: paired windows over ledges.
    fin = -12 if m > 0 else -13.2
    f = pano((-8.5, fondo), (fin, fondo), (0, m))
    f.quad(ARENA, 0, f.width, o.pie, CORONA)
    pisos = [k for k in range(2, 43) if k != LLENO]
    L = f.width
    for u0, u1 in (((.25, 3.25),) if m > 0 else ((.35, 1.85), (2.85, 4.35))):
        huecos(f, u0, u1, pisos[:LLENO-2], .85, 2.75, 0, 2)
        huecos(f, u0, u1, pisos[LLENO-2:], .85, 2.75, 0, 2)
    if m < 0:
        tablero(o, f, ARENA, 2.1, 2.6, NIV[2], TEJADO, 0, .3, o.mid, False)
# Core: a cream edge toward the nose, blank sides, a strip of stair lights at the back.
for a, b, out, tono in (((-12, 8.3), (-12, 11.6), (1, 0), CREMA), ((-12, 11.6), (-18, 11.6), (0, 1), ARENA),
                        ((-13.2, -5.8), (-13.2, -7.3), (1, 0), CREMA), ((-13.2, -7.3), (-18, -7.3), (0, -1), ARENA),
                        ((-18, -7.3), (-18, 5.5), (-1, 0), ARENA)):
    f = pano(a, b, out)
    f.quad(tono, 0, f.width, o.pie, TEJADO if a[0] == -12 else CORONA)
    lineas(o.near, f, ('Concrete', shade(tono[1], .9)), 0, f.width, NIV[1:], .04, .015)
f = pano((-18, 5.5), (-18, 11.6), (-1, 0))
f.quad(ARENA, 0, f.width, ALA-1.3, CORONA)
pano((-12, -1.5), (-12, 11.6), (1, 0)).quad(CREMA, 0, 13.1, TEJADO, ALETA)
pano((-12, 11.6), (-18, 11.6), (0, 1)).quad(ARENA, 0, 6, TEJADO, ALETA)
f = pano((-18, -7.3), (-18, 5.5), (-1, 0))
u0 = f.width-8 if dist(f.at(0, 0)[:2], rt(-18, -7.3)) > 1 else 4.3
f.quad(('Glass', '8c9692'), u0, u0+2.8, NIV[1], TEJADO, .03)
lineas(o.near, f, ('Metal', 'b9beb8'), u0, u0+2.8, [y+e for y in NIV[1:43] for e in (0, 1.13, 2.25)], .1, .05)
f = pano((-13.2, -7.3), (-18, -7.3), (0, -1))
a = 0 if dist(f.at(0, 0)[:2], rt(-13.2, -7.3)) < 1 else f.width-1.1
tablero(o, f, CREMA, a, a+1.1, NIV[2], CORONA, 0, .35, o.mid)
# Lower wing at the back.
PISOS_ALA = list(range(CALADO, 38))
f = pano((-18, 11.6), (-18, 16.3), (1, 0))
f.quad(CAL2, 0, f.width, o.pie, ALA)
huecos(f, *((.5, 1.9) if dist(f.at(0, 0)[:2], rt(-18, 11.6)) < 1 else (f.width-1.9, f.width-.5)), PISOS_ALA, .9, 2.6, 0, 1, pared=CAL2)
f = pano((-18, 16.3), (-22.4, 16.3), (0, 1))
muro(o, f, CAL2, o.pie, ALA, [(1.3, f.width, NIV[CALADO], NIV[38], .7)])
f.quad(ARENA, 1.3, f.width, NIV[CALADO], NIV[38], -.7)
huecos(f, 1.45, f.width-.15, PISOS_ALA, .95, 2.65, -.7, 2, antepecho=True)
f = pano((-22.4, 16.3), (-22.4, 18.2), (1, 0))
f.quad(CAL2, 0, f.width, o.pie, ALA)
f = pano((-22.4, 18.2), (-26.2, 18.2), (0, 1))
f.quad(CAL2, 0, f.width, o.pie, ALA)
huecos(f, 1.2, f.width-.3, PISOS_ALA, .1, 2.6, 0, 2, pared=CAL2, antepecho=False)
for k in PISOS_ALA:                                     # rounded balconies with solid parapets
    bandeja = [(-23.3, 18.2), (-23.5, 19), (-24.3, 19.5), (-25.3, 19.5), (-26.1, 19), (-26.2, 18.2)]
    y = o.floor+NIV[k]
    prisma(o.mid, ('Concrete', 'bdbbb2'), [rt(*p) for p in bandeja], y-.3, y+.9)
atras = ala[3:8]
for a, b in zip(atras, atras[1:]):
    f = pano(a, b, (-1, 0))
    f.quad(MURO, 0, f.width, o.pie, ALA)
    lineas(o.near, f, ('Concrete', '979d9f'), 0, f.width, NIV[1:38], .04, .015)
f = pano(atras[1], atras[2], (-1, 0))
for u in (1.9, 2.9):                                    # pairs of tiny windows
    u = f.width-u if dist(f.at(0, 0)[:2], rt(*atras[1])) > 1 else u
    for k in PISOS_ALA:
        f.quad(VID2, u-.28, u+.28, NIV[k]+1.7, NIV[k]+2.3, .03, o.mid)
f = pano((-18, 5.5), (-26.2, 5.5), (0, -1))             # u runs from the back corner to the core
f.quad(CAL2, 0, f.width, o.pie, ALA)
lineas(o.mid, f, ARENA, 0, f.width, (NIV[CALADO]-.4,), .5, .06)
huecos(f, 4, 7.6, PISOS_ALA, .35, 2.8, 0, 3, pared=CAL2)
huecos(f, .7, 3, PISOS_ALA, .1, 2.6, 0, 2, pared=CAL2, antepecho=False)
for k in PISOS_ALA:
    bandeja = [(-26, 5.5), (-25.8, 4.7), (-25, 4.25), (-23.9, 4.25), (-23.1, 4.7), (-22.9, 5.5)]
    y = o.floor+NIV[k]
    prisma(o.mid, CAL2, [rt(*p) for p in bandeja], y-.25, y+.05)
    for a, b in zip(bandeja, bandeja[1:]):
        h = pano(a, b, ((a[0]+b[0])/2+24.45, (a[1]+b[1])/2-5.5))
        lineas(o.near, h, MARCO, 0, h.width, (NIV[k]+.5, NIV[k]+1.0), .07, 0)
        lineas(o.near, pano(b, a, (-(a[0]+b[0])/2-24.45, 5.5-(a[1]+b[1])/2)), MARCO, 0, h.width, (NIV[k]+.5, NIV[k]+1.0), .07, .02)


# Foot of the round tower, after the turned panoramas of the avenue: canopy, glass hall, planters.
def suelo_pq(*q):
    return scene.walk_y(*rt(*q))-o.floor


def caja(part, color, ring, y0, y1):
    prisma(part, color, [rt(*q) for q in ring], o.floor+y0, o.floor+y1)


VIA = [(-99.3, -110.5), (11.4, -17.7), (18, -9.8), (25.3, 1.2)]   # centre line of the avenue in p, q


def orillada(t, d):
    """Point t metres along the avenue from its bend at (11.4, -17.7) and d metres toward the tower."""
    a, b = (VIA[0], VIA[1]) if t < 0 else (VIA[1], VIA[2]) if t < dist(VIA[1], VIA[2]) else (VIA[2], VIA[3])
    t -= dist(VIA[1], VIA[2]) if a == VIA[2] else 0
    L = dist(a, b)
    e, c = ((b[0]-a[0])/L, (b[1]-a[1])/L), b if t < 0 else a
    return c[0]+e[0]*t-e[1]*d, c[1]+e[1]*t+e[0]*d


# Flat canopy over the driveway, from the left shoulder of the nose toward the west.
PALIDO, GRISACEO = ('Concrete', 'd9d6cb'), ('Concrete', 'bdbab0')
a, j = (4.6, -16.4), (-3.9, -9.2)
b, c = (-2.6, -20), (-11.1, -12.8)
caja(o.core, PALIDO, [a, j, c, b], 5.05, 6.15)
caja(o.mid, ('Concrete', 'f1eee4'), [mezclada(q, (-3.25, -14.6), .06) for q in (a, j, c, b)], 4.98, 5.06)
for q in ((3.6, -16.4), (-.9, -18.7)):                 # square columns under the west end
    caja(o.mid, GRISACEO, [(q[0]-.28, q[1]-.28), (q[0]+.28, q[1]-.28), (q[0]+.28, q[1]+.28), (q[0]-.28, q[1]+.28)], suelo_pq(*q)-.3, 5)
# Dark glass hall at the back of the canopy, with the transom of the lobby and a pale pier.
caja(o.core, GRISACEO, [(-8.9, -14.6), (-7.0, -9.45), (-12, -7.6), (-13.9, -12.7)], o.pie, 6.1)
f = pano((-8.9, -14.6), (-7.0, -9.45), (1, -.4))
f.quad(LUNA, 0, f.width, o.pie, 5.0, .06)
barrotes(o.near, f, MARCO, pasos(0, f.width, 1.05), .1, 5, .08, .06, .08)
banda(o.near, f, MARCO, 0, f.width, 3.25, 3.35, .08, .17, False)
caja(o.mid, ('Concrete', 'cfc4ad'), [(-9.3, -15.6), (-8.5, -15.8), (-8.1, -14.7), (-8.9, -14.5)], o.pie, 5)
# Beige annex between the tower and the dark block: only two blank tops are seen.
caja(o.core, ARENA, [(-12.6, 11.65), (-12.6, 17.4), (-17.9, 17.4), (-17.9, 11.65)], o.pie, 25.8)
caja(o.core, CREMA, [(-12.6, 17.45), (-12.6, 20.5), (-17.9, 20.5), (-17.9, 17.45)], o.pie, 21.7)
# Planters along the avenue on both sides of the driveway: low dark wall, shrubs, palms.
VERDES_B = ('6c8a35', '8a9a3c', '4d7a2f', '5b8434')
for t0, t1 in ((-6.5, 3.4), (8.3, 19.5)):
    ts = sorted({t for t in (0, dist(VIA[1], VIA[2])) if t0 < t < t1} | set(pasos(t0, t1, 1.5)))
    for u, v in zip(ts, ts[1:]):
        if v-u < .05:
            continue
        m = (u+v)/2
        q = [orillada(m+(w-m)*.999, d) for w, d in ((u, 4.7), (v, 4.7), (v, 5.95), (u, 5.95))]
        h = [suelo_pq(*e) for e in q]
        caja(o.mid, ('Concrete', '5b5f5e'), q, min(h)-.3, max(h)+.5)
        q = [orillada(m+(w-m)*.94, d) for w, d in ((u, 4.85), (v, 4.85), (v, 5.8), (u, 5.8))]
        caja(o.near, ('Foliage', scene.rng.choice(VERDES_B), 'leaf'), q, max(h)+.45, max(h)+scene.rng.uniform(.75, 1.15))
# Blank stone slab and pale box among the plants.
for color, q, e, ancho, hondo, alto in ((('Concrete', '8c8a80'), (11.9, -5.3), (.75, .66), 3, .3, 1.9), (MARFIL, (15.1, -1.2), (.553, .833), 2.5, 1.2, 1.7)):
    w = [(q[0]+e[0]*s-e[1]*d, q[1]+e[1]*s+e[0]*d) for s, d in ((0, 0), (ancho, 0), (ancho, hondo), (0, hondo))]
    y = min(suelo_pq(*i) for i in w)
    caja(o.mid, color, w, y-.3, y+alto)
for q, high, radio in ((orillada(-1.2, 5.3), 1.7, 1.9), (orillada(-5.6, 5.3), 1.5, 1.8), (orillada(9.6, 5.3), 1.5, 1.3), (orillada(15.4, 5.3), 3, 2.1),
                       ((12.6, .2), 2.6, 1.7), ((10.6, .9), 3.2, 1.7), ((13.6, 1.9), 2.3, 1.5), ((11.3, -1.9), 1.7, 1.3)):
    palma(o, *rt(*q), o.floor+suelo_pq(*q)-.1, high, radio)


# w930788945: Mini Design House, bare frame ----------------------------------
o = Torre('w930788945', 'Mini Design House')
CAL, BLOQUE, HONDO = ('Concrete', 'cdc8b8'), ('Concrete', 'a5a49d'), ('Glass', '2b2826')
PISO, PB = 3.3, 11.8
AZ = 5.2+17*PISO
o.masa(o.ring, o.pie, PB, BLOQUE, (), .8)
ring = ccw(scene.data['w1593118149']['points'])
P = [PB+PISO*i for i in range(15)]
sur, ori = hacia(o, ring, (.51, .86)), hacia(o, ring, (.86, -.51))
caras = o.masa(ring, PB-.8, AZ, CAL, (sur, ori), .5, tope=CAL)


def esqueleto(f, vanos, chicos, bloques, repisas, abierto=None):
    """Concrete frame with open bays (u0, u1), small high windows, block infill and short ledges.
    abierto: the bay by the corner, which has no dark back: the sky shows through it."""
    top = P[-1]+2.75
    muro(o, f, CAL, PB-.8, AZ, [(a, b, P[0]+.45, top, .45) for a, b in vanos])
    for a, b in vanos:
        if (a, b) != abierto:
            f.quad((HONDO[0], mezcla(HONDO, CAL, .3)), a, b, P[0]+.45, top, -.45)
            f.quad(HONDO, a, b, P[0]+.45, top, -.43, o.mid)
        for y in P[1:]:
            banda(o.core if (a, b) == abierto else o.mid, f, CAL, a, b, y-.5, y+.45, -.43, -.02, False)
        for y in P:
            if scene.rng.random() < .45 and (a, b) != abierto:
                f.quad(BLOQUE, a, b, y+.45, y+.95, -.2, o.near)
    for y in P:
        for a, b in bloques:
            f.quad(BLOQUE, a, b, y+.05, y+2.85, .03, o.mid)
        for a, b in chicos:
            f.quad(HONDO, a, b, y+2.1, y+2.7, .06, o.mid)
        for a, b in repisas:
            banda(o.mid, f, CAL, a, b, y-.22, y, 0, .55)
        banda(o.near, f, ('Concrete', 'b9b4a5'), 0, f.width, y-.25, y+.02, 0, .1, False)
    us = sorted({0, f.width, *[u for v in vanos for u in v]})
    rayas(o.near, f, ('Concrete', 'dcd8ca'), [u+(.14 if u == 0 else -.14 if u == f.width else 0) for u in us], PB, AZ-.5, .05, .24)


esqueleto(caras[sur], [(1.5, 2.3), (3.6, 4.7), (6.6, 8.3), (10.1, 12.3), (13.2, 14.7), (15.5, 16.9), (18.6, 20), (23.3, 24.8)],
          [(5.3, 6), (21.4, 22.2)], [(2.45, 3.45), (4.95, 6.45), (20.3, 23.1)], [(3.5, 6.1), (12.2, 15), (23, 25.5)], (23.3, 24.8))
esqueleto(caras[ori], [(1, 3.5), (4, 6), (6.5, 7.7), (10.8, 12.5), (13, 15.4), (16, 17.4)], [], [(7.9, 10.6)], [], (1, 3.5))
# Open corner room between both bays: floors, two inner walls and the inner faces of the frame.
sf, ori_f = caras[sur], caras[ori]
SW, techo_y = sf.width, P[-1]+2.75
sf.quad(('Concrete', '8f8b80'), 22.9, SW, PB, techo_y+.3, -3.8)
ori_f.quad(('Concrete', '8f8b80'), 0, 3.8, PB, techo_y+.3, 22.9-SW)
for y in P[1:]:
    techo(o.core, sf, CAL, 22.9, SW-.45, -3.8, -.45, y, True)
    techo(o.core, sf, CAL, 22.9, SW-.45, -3.8, -.45, y-.25)
techo(o.core, sf, CAL, 22.9, SW-.45, -3.8, -.45, techo_y)
for f, a, b, u0, u1 in ((sf, 23.3, 24.8, 22.9, SW), (ori_f, 1, 3.5, 0, 3.8)):
    h = o.cara(f.at(u0, 0, -.45)[:2], f.at(u1, 0, -.45)[:2])
    h = h if h.n[0]*f.n[0]+h.n[1]*f.n[1] < 0 else o.cara(f.at(u1, 0, -.45)[:2], f.at(u0, 0, -.45)[:2])
    L = h.width
    for c, d in ((0, u1-b), (u1-a, L)):
        h.quad(CAL, c, d, PB, techo_y)
    for y in P[1:]:
        h.quad(CAL, u1-b, u1-a, y-.5, y+.45)

scene.build('Five buildings of Obarrio with podiums, balconies, fins and entrances; the round tower has no mapped outline and is estimated', limit=90000, far_limit=7000)
