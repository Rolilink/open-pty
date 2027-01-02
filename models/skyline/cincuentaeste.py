# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio · Frentes de Calle 50, mitad este.

Mapped: the 19 building outlines, the storey tags and the outline of the shaft
over the podium of w383679712 come from OpenStreetMap. Estimated: storey
heights, bays, openings, depths, sills and colours are read by eye from open
Mapillary captures of 2024 and 2026. Heights were worked out from the camera
position and the roof line of those captures where the roof shows. The storey
height of w383679712 was solved from slab lines against its mapped shaft width.
Walls and roofs that no capture shows are quieter and estimated. Signs are
blank panels and billboards are plain colour fields.
"""
from math import cos, dist, hypot, pi, radians, sin
from pathlib import Path
import sys

from shapely import Polygon, box, constrained_delaunay_triangles, get_parts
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

    def cuerpo(self, ring, y0, y1, wall, libres=(), pretil=.8, roof='8e8a82', soffit=None, techo=False, cap=None):
        """Volume with quiet walls, except towards the bearings in libres, roof and parapet."""
        part = self.core
        ring = ccw(ring or self.ring)
        for f in self.frentes(ring):
            if not any(mira(f, b) for b in libres):
                f.quad(wall, 0, f.width, y0, y1)
        if soffit:
            self.plano(part, soffit, ring, y0, False)
        # An inner volume without parapet ends under a slab, so it needs no roof unless asked.
        if pretil or techo:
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

    def remate(self, f, y, caja, varillas=(), color=('Concrete', 'bdb9ae')):
        """One plain stair head, placed by (u0, u1, d0, d1, height) on a front. Rods only where a capture shows them."""
        a, b, c, e, h = caja
        prisma(self.core, color, rect(f, a, b, c, e), self.floor+y, self.floor+y+h)
        prisma(self.mid, (color[0], shade(color[1], .82)), rect(f, a-.2, b+.2, max(c, e)+.2, min(c, e)-.2),
               self.floor+y+h, self.floor+y+h+.2)
        for u, d, base, t in varillas:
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


def vitrina(o, f, u0, u1, y0, y1, d, paso=1.6, vidrio=('Glass', '2c3a3e'), marco=NEGRO, puertas=()):
    """Shop glazing with posts, a head rail and glass doors with pulls."""
    f.quad(vidrio, u0, u1, y0, y1, d, o.mid)
    montantes(o.near, f, marco, [min(u1-.05, max(u0+.05, u)) for u in pasos(u0, u1, paso)], y0, y1, d, .1, .1)
    travesanos(o.near, f, marco, (y0+.07, y1-.05), u0, u1, d, .09, .12)
    for u in puertas:
        banda(o.near, f, marco, u-1, u+1, y0+2.25, y0+2.37, d, d+.13)
        f.quad(marco, u-.03, u+.03, y0, y0+2.25, d+.115, o.near)
        for v in (u-.14, u+.11):
            banda(o.near, f, MARCO, v, v+.03, y0+.85, y0+1.45, d+.1, d+.17)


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


def panel(o, f, color, u0, u1, y0, y1, d=0, thick=.14, borde=None):
    """Blank sign panel with a visible edge."""
    banda(o.mid, f, borde or (color[0], shade(color[1], .72)), u0, u1, y0, y1, d, d+thick)
    f.quad(color, u0+.06, u1-.06, y0+.06, y1-.06, d+thick+.015, o.mid)


def gradas(o, f, u0, u1, n, d, huella=.34, color=('Concrete', 'b9b4a9')):
    """Steps down from the floor."""
    for i in range(n):
        f.box(color, u0, u1, o.pie, -i*.17-.01, d+i*huella, d+(i+1)*huella, o.mid)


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


# Calle 50, north side from west to east ------------------------------------
def torre_arco(ref='w383679712'):
    """Glass shaft with two projecting window blocks under a low arched lintel, on a podium of ribbons.

    Storey height and bays were solved from two captures against the mapped
    shaft width: eighteen storeys of 3.35 m over the podium."""
    o = Obra(ref, 'Torre del arco de vidrio', -.45)
    gris, viga, azul = ('Concrete', 'd9d9da'), ('Concrete', '9b9da1'), ('Glass', '80afb9')
    junta, tonos = ('Glass', '64929d'), (('Glass', '9cc6cb'), ('Glass', '6fa0ad'), ('Glass', 'abd0c6'), ('Glass', '8abac6'))
    f = o.cara(SUR)
    W, D, P = f.width, 35.9, 18.6
    o.cuerpo(None, 3.29, P, gris, (SUR, ESTE, NORTE, OESTE), .9, '9c9a94', ('Concrete', '66686b'))
    # Open ground floor: granite columns with dark joints, a drive at the west end.
    o.cuerpo(rect(f, .6, W-.6, -6.2, -D+.3), o.pie, 3.3, ('Concrete', 'b5b5b5'), (SUR,), 0)
    f.box(PISO, .02, W-.02, o.pie, .02, -6.2, 0)
    f.quad(HUECO, .6, W-.6, .02, 3.25, -6.2)
    montantes(o.near, f, ALUMINIO, pasos(9.6, W-1, 2.2), .02, 3.25, -6.2, .1, .08)
    travesanos(o.near, f, ALUMINIO, (2.3,), 9.6, W-1, -6.2, .08, .08)
    for u in (0, 1.1, W-.5):
        f.box(gris, u, u+.5, o.pie, 3.25, -6.2, -.02, o.core if u != 1.1 else o.mid)
    f.box(('Metal', 'a9adae'), 1.6, 8.2, 2.75, 3.2, -1.2, -.5, o.mid)
    renglones(o.near, f, ('Metal', '7f8586'), (2.85, 2.97, 3.09), 1.6, 8.2, -.48, .03)
    for u in (8.6, 16.8, 33.2, 41.4):
        f.box(('Concrete', 'cbc8c2'), u-.5, u+.5, 0, 3.25, -1.6, -.6, o.mid, True)
        for y in (.65, 1.3, 1.95, 2.6):
            f.box(('Concrete', '3e4042'), u-.515, u+.515, y, y+.07, -1.615, -.585, o.near, True)
    vitrina(o, f, 21.5, 29.5, .02, 3.1, -4, 1.6, ('Glass', '4a3b2e'), ('Metal', '8f6a45'), (25.5,))
    for u in (21.3, 29.5):
        f.box(('Concrete', '8c6a52'), u, u+.2, 0, 3.25, -6.2, -3.9, o.mid)
    for u in pasos(4, W-4, 7):
        f.box(('Metal', 'f2eee0'), u, u+.5, 3.18, 3.24, -3, -2.5, o.near)
    # Beam, recessed mezzanine, then three ribbon storeys.
    f.box(viga, 0, W, 3.25, 4.8, -1.5, .12)
    f.quad(HUECO, 0, W, 4.8, 6.7, -1.5)
    for a, b in ((.1, 21.5), (28.5, W-.1)):
        f.quad(('Glass', '2f464c'), a, b, 4.85, 6.35, -1.47, o.mid)
        montantes(o.near, f, NEGRO, pasos(a, b, 1.9), 4.8, 6.7, -1.46, .1, .08)
        travesanos(o.near, f, NEGRO, (5.4, 6.35), a, b, -1.46, .07, .07)
    o.mid.face(('Concrete', '9b9ca0'), *[f.at(u, 6.7, d) for u, d in ((0, 0), (W, 0), (W, -1.5), (0, -1.5))])
    cintas = [(8.5, 10.3), (11.85, 13.45), (15.15, 16.85)]
    e, w, n = o.cara(ESTE), o.cara(OESTE), o.cara(NORTE)
    sombra = ('Concrete', '55585b')
    # Glass turns the two street corners, so those ribbon ends have no jamb.
    for g, tramos in ((f, ((0, 21.5), (28.5, W))), (e, ((0, 4.6),)), (n, ()), (w, ((w.width-3, w.width),))):
        muros = [0, *[v for t in tramos for v in t], g.width]
        for lo, hi in zip((6.7, *[c[1] for c in cintas]), (*[c[0] for c in cintas], P)):
            g.quad(gris, 0, g.width, lo, hi)
        if g is not f:
            g.quad(gris, 0, g.width, 3.25, 6.7)
        for lo, hi in cintas:
            for a, b in zip(muros[::2], muros[1::2]):
                if b-a > .1:
                    g.quad(gris, a, b, lo, hi)
            for a, b in tramos:
                x, y = a < .01, b > g.width-.01
                i, j = a+.35*x, b-.35*y
                o.core.face(sombra, *[g.at(u, lo, d) for u, d in ((i, -.35), (j, -.35), (b, 0), (a, 0))])
                o.core.face(sombra, *[g.at(u, hi, d) for u, d in ((a, 0), (b, 0), (j, -.35), (i, -.35))])
                for u, izq in ((a, False), (b, True)):
                    if not (x if u == a else y):
                        lado(o.core, g, sombra, u, lo, hi, -.35, 0, izq)
                g.quad(HUECO, i, j, lo, hi, -.35)
                i, j = a+.2*x, b-.2*y
                g.quad(azul, i, j, lo+.27, hi-.27, -.2, o.mid)
                reflejos(o, g, tonos, i, j, 1.6, [lo+.27], hi-lo-.54, -.185, .35)
                montantes(o.near, g, MARCO, pasos(i+.05, j-.05, 3.2), lo, hi, -.34, .1, .07)
                rayas(o.near, g, junta, pasos(i+.05, j-.05, 1.6), lo+.27, hi-.27, -.165, .04)
    for g, a, b in ((e, 5.2, e.width), (w, 0, w.width-3.4)):
        renglones(o.near, g, ('Concrete', 'bcbcbf'), (6.7, 10.3, 13.45, 16.85), a, b, .02, .04)
        rayas(o.near, g, ('Concrete', 'bcbcbf'), pasos(a, b, 7.5, False), 3.25, P, .02, .04)
    e.quad(gris, 6.2, e.width, o.pie, 3.25)
    # Tall round-headed window, smooth glass just behind a slim projecting surround.
    # Its proportions come from a nearly frontal capture: 5.6 m wide, crown above the parapet.
    a, b, r, y, out, H, jamba = 22.2, 27.8, 2.8, 16.7, .95, P+2.3, .55
    arco = [(a+r-r*cos(pi*i/24), y+r*sin(pi*i/24)) for i in range(25)]
    vidrio, hilo = out-.28, ('Glass', '2f4247')
    for u, v in ((a-jamba, a), (b, b+jamba)):
        f.box(gris, u, v, 4.95, y, 0, out)
        f.quad(gris, u, v, y, H, out)
    for p, q in zip(arco, arco[1:]):
        o.core.face(gris, f.at(*q, out), f.at(*p, out), f.at(p[0], H, out), f.at(q[0], H, out))
        o.mid.face(('Concrete', 'b9babc'), f.at(*p, out), f.at(*q, out), f.at(*q, vidrio), f.at(*p, vidrio))
    lado(o.core, f, gris, a-jamba, y, H, -6.2, out)
    lado(o.core, f, gris, b+jamba, y, H, -6.2, out, False)
    o.plano(o.core, ('Concrete', 'c4c2bc'), rect(f, a-jamba, b+jamba, -6.2, out), H)
    f.shape(('Glass', '55757c'), [(a, 4.9), *arco, (b, 4.9)], vidrio)
    # Hairline joints: five panes across, then a fan around a flat-sided ring in the head.
    aro = [(a+r-1.5*cos(pi*i/4), y+1.5*sin(pi*i/4)) for i in range(5)]
    hilos = [((u, 4.9), (u, y if abs(u-a-r) > 1.5 else y+1.5*(1-.414*abs(u-a-r)/1.5))) for u in pasos(a, b, 1.12, False)]
    hilos += [((a, v), (b, v)) for v in (7.4, 10.3, 13.1, 15.6)] + [((a, y), aro[0]), (aro[-1], (b, y))]
    hilos += [*zip(aro, aro[1:])] + [(q, (a+r+(q[0]-a-r)*r/1.5, y+(q[1]-y)*r/1.5)) for q in aro[1:-1]]
    for p, q in hilos:
        n = ((p[0]-q[0])**2+(p[1]-q[1])**2)**.5/.022
        x, z = (q[1]-p[1])/n, (p[0]-q[0])/n
        # Counter-clockwise from the street, where u runs from right to left.
        o.near.face(hilo, *[f.at(u, v, vidrio+.02) for u, v in ((p[0]-x, p[1]-z), (q[0]-x, q[1]-z), (q[0]+x, q[1]+z), (p[0]+x, p[1]+z))])
    f.box(('Concrete', 'bcbec1'), 19.7, 30.3, 3.1, 4.9, 0, 2.3)
    f.box(('Concrete', 'd2d3d4'), 19.6, 30.4, 4.9, 5, 0, 2.4, o.mid)
    panel(o, f, ('Concrete', 'd9dadb'), 21, 29, 3.5, 4.5, 2.3, .06)
    panel(o, f, ('Metal', '55595c'), 34, 41, 3.55, 4.55, .12, .08)

    # Mapped shaft. The glass wraps the corners in eighteen storeys.
    plan = [(-259.59, -1240.51), (-269.49, -1256.65), (-303.96, -1235.77), (-294.05, -1219.63)]
    high, k = 3.35, 18
    top = P+high*k
    pisos = [P+i*high for i in range(k)]
    blanco, canto, cemento = ('Concrete', 'e3e3e3'), ('Metal', 'd5d9da'), ('Concrete', 'd3ccc2')
    s, este, oeste, norte = (o.cara(b, ring=plan) for b in (SUR, ESTE, OESTE, NORTE))
    L, d = s.width, este.width
    o.cuerpo(plan, top-1, top+1.2, azul, (SUR, ESTE, OESTE, NORTE), 1.4, 'a3a19b', cap=canto)
    # The north strip hangs one storey over the podium roof on round columns.
    suelto = P+high-.35
    o.plano(o.core, ('Concrete', '8f9093'), rect(s, 0, L, -d+5.4, -d), suelto, False)
    o.cara(NORTE, ring=rect(s, 0, L, 0, -d+5.4)).quad(HUECO, 0, L, P-.9, suelto)
    for u in (1.2, L-1.2):
        c = s.at(u, 0, -d+1)[:2]
        o.mid.post(cemento, c, c, o.floor+P-.9, o.floor+suelto, .35, .35, 10)

    def piel(g, a, b, lo, hi, oscuro=()):
        """Glass skin with slab edges, joints, uneven panes and darker end panes."""
        g.quad(azul, a, b, lo, hi)
        cantos = [p for p in [*pisos, top] if lo+.5 < p < hi+.1]
        travesanos(o.mid, g, canto, cantos, a, b, 0, .2, .2)
        travesanos(o.near, g, ('Metal', '8e979b'), [p-.14 for p in cantos], a, b, 0, .12, .07)
        reflejos(o, g, tonos, a, b, 1.25, [p for p in pisos if lo-.1 <= p < hi-1], high, .015, .42)
        rayas(o.near, g, junta, pasos(a+.04, b-.04, 1.25), lo, hi, .03, .05)
        for u, v in oscuro:
            g.quad(('Glass', '456b79'), u, v, lo, hi, .05, o.mid)

    for g in (s, norte):
        g.quad(('Glass', '8ab0b8'), 0, L, top, top+1.2)
        banda(o.mid, g, canto, -.12, L+.12, top+1.1, top+1.3, -.1, .24)
    a, b, c0, c1 = 8.5, 31.4, 16.1, 23.2
    fuera, marco = 1, 1.35
    piel(s, 0, a, P-.9, top, ((a-.8, a),))
    piel(s, b, L, P-.9, top, ((b, b+.8),))
    piel(s, c0, c1, P-.9, top-5*high, ((c0, c0+.7), (c1-.7, c1)))
    piel(s, a, b, top-5*high, top)
    # Two blocks of windows stand out from the glass. Their sides carry small holes.
    bajos, m = pisos[:12], top-5.9*high
    for u, v in ((a, c0), (c1, b)):
        pilas(o, s, blanco, P-.9, m, bajos, [(u+.5, v-.5, .77, 2.62, 5)], .25, fuera, ALUMINIO, u, v, azul)
        reflejos(o, s, tonos, u+.5, v-.5, (v-u-1)/5, [p+.77 for p in bajos], 1.85, fuera-.235, .3)
        o.plano(o.mid, blanco, rect(s, u, v, 0, fuera), m)
        lado(o.core, s, blanco, u, P-.9, m, 0, fuera)
        lado(o.core, s, blanco, v, P-.9, m, 0, fuera, False)
        for p in bajos:
            banda(o.near, s, blanco, u+.42, v-.42, p+.69, p+.77, fuera, fuera+.07)
            for h in (.35, 2.1):
                for x, izq in ((u-.015, True), (v+.015, False)):
                    lado(o.near, s, HUECO, x, p+h, p+h+.16, .42, .58, izq)
    for u in (c0-.5, c1):
        s.box(blanco, u, u+.5, m, top-5.45*high, 0, fuera, o.mid)
    # Low arched lintel with a strip of glass, on the two outer jambs.
    for u in (a, b-.5):
        s.box(blanco, u, u+.5, P-.9, top-4.9*high, 0, marco)
    mitad = (a+b)/2

    def curva(u, base, flecha):
        return top-high*(base-flecha*(1-((u-mitad)/(b-mitad))**2))
    us = pasos(a, b, 1.15)
    for u, v in zip(us, us[1:]):
        bajo, alto = [(x, curva(x, 5.25, .65)) for x in (u, v)], [(x, curva(x, 3.6, .7)) for x in (u, v)]
        v0, v1 = [(x, curva(x, 4.42, .68)) for x in (u, v)], [(x, curva(x, 3.93, .7)) for x in (u, v)]
        luz = a+.4 < u and v < b-.4
        for p, q in ((bajo, v0), (v1, alto)) if luz else ((bajo, alto),):
            o.core.face(blanco, s.at(*p[1], marco), s.at(*p[0], marco), s.at(*q[0], marco), s.at(*q[1], marco))
        o.core.face(('Concrete', 'bfc0c1'), s.at(*bajo[0], marco), s.at(*bajo[1], marco), s.at(*bajo[1], 0), s.at(*bajo[0], 0))
        o.core.face(blanco, s.at(*alto[1], marco), s.at(*alto[0], marco), s.at(*alto[0], 0), s.at(*alto[1], 0))
        if luz:
            o.mid.face(azul, s.at(*v0[1], marco-.2), s.at(*v0[0], marco-.2), s.at(*v1[0], marco-.2), s.at(*v1[1], marco-.2))
            o.near.face(sombra, s.at(*v0[1], marco), s.at(*v0[1], marco-.2), s.at(*v0[0], marco-.2), s.at(*v0[0], marco))
            o.near.face(sombra, s.at(*v1[0], marco), s.at(*v1[0], marco-.2), s.at(*v1[1], marco-.2), s.at(*v1[1], marco))
            montantes(o.near, s, ALUMINIO, (u+.03,), v0[0][1], v1[0][1], marco-.2, .1, .06)
        # Shade behind the arch, over the window blocks.
        o.mid.face(('Glass', '22353d'), s.at(v, m, .24), s.at(u, m, .24), s.at(*bajo[0], .24), s.at(*bajo[1], .24))
    for u, izq in ((a, True), (b, False)):
        lado(o.core, s, blanco, u, top-4.9*high, top-3.6*high, 0, marco, izq)
    # Short sides: blind concrete band with two columns of square holes.
    for g, (u, v) in ((este, (7.5, 13.8)), (oeste, (d-13.8, d-7.5))):
        sur, nor = ((0, u), (v, d)) if g is este else ((v, d), (0, u))
        piel(g, *sur, P-.9 if g is este else P+.6, top, ((u-.8, u) if g is este else (v, v+.8),))
        piel(g, *nor, suelto, top, ((v, v+.5) if g is este else (u-.5, u),))
        for z in (sur, nor):
            g.quad(('Glass', '8ab0b8'), *z, top, top+1.2)
            banda(o.mid, g, canto, z[0]-.12, z[1]+.12, top+1.1, top+1.3, -.1, .24)
        if g is oeste:
            g.quad(HUECO, *sur, P-.9, P+.6, -.02)
        g.box(cemento, u, v, P-.9, top+2.4, -2.4, .7, o.core, True)
        banda(o.mid, g, ('Concrete', 'bdb6ab'), u-.06, v+.06, top+2.4, top+2.52, -2.4, .78)
        rayas(o.near, g, ('Concrete', 'b9b2a7'), [(u+v)/2], P, top+2.4, .715, .04)
        renglones(o.near, g, ('Concrete', 'b9b2a7'), pisos[1:], u, v, .715, .04)
        huecos = (u+.68, v-.88) if g is este else (u+.42, v-1.12)
        for i, p in enumerate(pisos):
            for x in huecos:
                g.quad(('Glass', '14191b'), x, x+.46, p+2.35, p+2.81, .72, o.mid)
                banda(o.near, g, cemento, x-.07, x+.53, p+2.25, p+2.35, .7, .82)
    # North face: no capture shows it, so the glass of the two sides simply goes on.
    piel(norte, 0, L, suelto, top)
    o.remate(s, top-.2, (16, 24, -6.5, -11.5, 2.4), (), cemento)


def casa_ocre(ref='w1466778040'):
    """Ochre house with tiled roofs, a porch of arches and one small balcony."""
    o = Obra(ref, 'Casona ocre de tejas', .85)
    ocre, teja, piedra = ('Concrete', 'd9ae57'), ('Concrete', '8f4b35'), ('Concrete', '7f7a70')
    f = o.cara(SUR, 14.5)
    este, patio = rect(f, 8.3, f.width, 0, -14.4), rect(f, 0, 8.3, -3.4, -12)
    ala = corte(o.ring, f, -12, 0)
    for ring, h in ((este, 6.7), (patio, 5.9), (ala, 4.1)):
        o.cuerpo(ring, o.pie, h, ocre, (SUR, ESTE) if ring is este else (SUR,) if ring is patio else (), 0)
    tejas(o, este, 6.85, 1.15, teja, .55)
    tejas(o, patio, 6.05, 1, teja, .35)
    tejas(o, ala, 4.25, 1.3, teja, .4)
    # Round stair turret between the two wings.
    c = f.at(6.9, 0, -4.2)[:2]
    o.core.post(('Concrete', 'e0b968'), c, c, o.floor, o.floor+8.1, 1.7, 1.7, 14)
    o.mid.post(('Concrete', 'c99c49'), c, c, o.floor+7.7, o.floor+8.25, 1.9, 1.9, 14)
    # Street side of the tall volume: one French window on a small balcony.
    g = o.cara(SUR, ring=este)
    holes = [(2.2, 3.9, 3.75, 6), (1.7, 4.3, 1, 2.5)]
    g.wall(ocre, 0, g.width, o.pie, 6.7, holes, 0, .25)
    for h in holes:
        g.window(*h, reveal=.25, glass=HUECO, frame=NEGRO, cols=4, rows=3)
    losa(o.mid, g, ('Concrete', 'e5c67f'), [(1.5, 0), (1.9, .75), (4.2, .75), (4.6, 0)], 3.45, 3.7)
    baranda(o.near, g, NEGRO, [(1.6, .05), (1.95, .68), (4.15, .68), (4.5, .05)], 3.7, .95, .13)
    g.wedge(('Concrete', '6e4634'), 1.7, 4.4, 6.35, 6.1, 0, .7, .1, o.mid)
    # Porch: three arches under a lean-to roof, upper windows behind.
    h = o.cara(SUR, ring=patio)
    h.wall(ocre, 0, h.width, 3, 5.9, [(.7, 3.6, 4.1, 5.3)], 0, .2)
    h.window(.7, 3.6, 4.1, 5.3, reveal=.2, glass=HUECO, frame=('Metal', '5a4a3c'), cols=3)
    h.quad(('Concrete', '9c7a3d'), 0, h.width, o.pie, 3)
    h.quad(HUECO, 2.9, 4.6, 0, 2.5, .03, o.mid)
    f.box(PISO, 0, 8.3, o.pie, 0, -3.4, -.02)
    for i in range(3):
        u, r = .35+i*2.66, 1.13
        arco = [(u+r+.1-r*cos(pi*k/8), 1.65+r*.8*sin(pi*k/8)) for k in range(9)]
        for p, q in zip(arco, arco[1:]):
            o.mid.face(ocre, f.at(*q, 0), f.at(*p, 0), f.at(p[0], 3, 0), f.at(q[0], 3, 0))
            o.near.face(('Concrete', 'c39a49'), f.at(*p, 0), f.at(*q, 0), f.at(*q, -.3), f.at(*p, -.3))
        f.box(ocre, u-.3, u+.1, o.pie, 1.65, -.3, 0, o.mid, True)
        f.quad(ocre, u-.3, u+.1, 1.65, 3, 0, o.mid)
    f.box(ocre, 8.02, 8.3, o.pie, 3, -.3, 0, o.mid, True)
    f.wedge(teja, -.2, 8.3, 3.95, 3.05, -3.4, .45, .12)
    # East side along Calle 51: shaded gallery under the eave.
    e = o.cara(ESTE, ring=este)
    bajas = [(1.6, 3.4, .9, 2.4), (5.6, 7.4, .9, 2.4), (10.6, 12.4, .9, 2.4)]
    e.wall(ocre, 0, e.width, o.pie, 6.7, [(4.2, 11.4, 4, 6.2), *bajas], 0, .3)
    e.quad(HUECO, 4.2, 11.4, 4, 6.2, -.3)
    for u in (6.6, 9):
        e.box(ocre, u-.14, u+.14, 4, 6.2, -.3, 0, o.mid)
    baranda(o.near, e, ('Metal', '5a4a3c'), [(4.2, -.05), (11.4, -.05)], 4, .85, .18)
    for q in bajas:
        e.window(*q, reveal=.3, glass=HUECO, frame=NEGRO, cols=3, rows=2, sill=('Concrete', 'e5c67f'))
    for q in (g, e):
        q.box(piedra, 0, q.width, o.pie, .55, 0, .1, o.mid)


def hotel_ajedrez(ref='w1466778041'):
    """Tall hotel whose dark windows step sideways on every floor."""
    o = Obra(ref, 'Hotel de ventanas alternadas')
    crema, muro, pardo = ('Concrete', 'e6e1d6'), ('Concrete', 'c6c5c3'), ('Glass', '3a322f')
    pisos, alto = [6.4+i*3.2 for i in range(15)], 55.6
    calle = o.cara(OESTE)
    otras = [f for f in o.frentes() if f.width > 9 and (mira(f, ESTE) or mira(f, 78, .9) or mira(f, NORTE))]
    o.cuerpo(None, o.pie, alto, muro, (), 1.2, '97958f')
    # Cladding stands off the structure, so each window is a real recess.
    for f, bay in ((calle, 3.5), *((g, 3.3) for g in otras)):
        holes = []
        for i, y in enumerate(pisos):
            for k in range(int(f.width/bay)+1):
                u = (k+.5*(i % 2))*bay+.6
                if u+1.6 < f.width-.3 and not (f is calle and u < 4.5 and i > 12):
                    holes.append((u, u+1.55, y+.3, y+2.95))
        f.quad(crema, 0, f.width, 6.4, alto, .05)
        f.wall(crema, 0, f.width, 6.4, alto+.02, holes, .42, .3, ('Concrete', 'cbc5b8'), o.mid)
        banda(o.mid, f, crema, 0, f.width, 6.25, 6.4, 0, .42)
        o.plano(o.mid, crema, rect(f, 0, f.width, 0, .42), alto+.02)
        lado(o.mid, f, crema, 0, 6.4, alto+.02, 0, .42)
        lado(o.mid, f, crema, f.width, 6.4, alto+.02, 0, .42, False)
        for a, b, lo, hi in holes:
            f.quad(pardo, a, b, lo, hi, .12, o.mid)
            montantes(o.near, f, NEGRO, (a+.03, (a+b)/2, b-.03), lo, hi, .12, .07, .06)
            travesanos(o.near, f, NEGRO, (lo+.03, lo+.75, hi-.03), a, b, .12, .05, .06)
            if f is calle:
                banda(o.near, f, crema, a-.2, a, lo-.15, hi+.15, .42, .62)
    f = calle
    f.box(('Glass', '30373b'), -.03, 4.2, pisos[13], alto+.1, 0, .6)
    travesanos(o.near, f, ALUMINIO, pasos(pisos[13], alto, 1.6, False), 0, 4.2, .6, .06, .07)
    montantes(o.near, f, ALUMINIO, (1.4, 2.8), pisos[13], alto, .6, .08, .07)
    # Dark glazed base and a red entrance at street level.
    f.box(('Glass', '242b2e'), .8, f.width-.8, .2, 5.6, 0, .08, o.mid)
    montantes(o.near, f, NEGRO, pasos(.9, f.width-.9, 2.2), .2, 5.6, .08, .08, .09)
    f.box(('Concrete', 'a3232b'), 13.6, 21.4, 3.5, 5.9, 0, 2.2)
    for u in (13.6, 21):
        f.box(('Concrete', 'a3232b'), u, u+.4, o.pie, 3.5, 1.7, 2.2, o.mid, True)
    vitrina(o, f, 15, 20, .05, 3.3, .2, 1.25, HUECO, NEGRO, (17.5,))
    # Blind south wall with one stack of slit windows.
    s = o.cara(SUR)
    renglones(o.near, s, ('Concrete', 'adacaa'), pisos, 0, s.width, .02, .07)
    for y in pisos:
        s.quad(pardo, 5.2, 6.3, y+.7, y+2.9, .03, o.mid)
        for a, b, lo, hi in ((5, 6.5, .55, .7), (5, 6.5, 2.9, 3.05), (5, 5.2, .7, 2.9), (6.3, 6.5, .7, 2.9)):
            banda(o.near, s, MARCO, a, b, y+lo, y+hi, 0, .18)
    o.remate(f, alto-1.2, (9, 15, -9, -14, 3))


def mastil(o, x, z, y, h):
    """Lattice radio mast on a roof."""
    acero = ('Metal', '9b9fa0')
    pies = [shift((x, z), (cos(a), sin(a)), .55) for a in (0, 2*pi/3, 4*pi/3)]
    puntas = [shift((x, z), (cos(a), sin(a)), .22) for a in (0, 2*pi/3, 4*pi/3)]
    for p, q in zip(pies, puntas):
        o.mid.post(acero, p, q, y, y+h, .05, .04, 4)
    n = round(h/1.2)
    def punto(k, t):
        return tuple(a+(b-a)*t for a, b in zip(pies[k % 3], puntas[k % 3]))+(y+h*t,)
    for i in range(n):
        for k in range(3):
            o.near.tube(acero, [punto(k, i/n), punto(k+1, (i+1)/n)], .025, 3)
            o.near.tube(acero, [punto(k, (i+1)/n), punto(k+1, (i+1)/n)], .02, 3)
    for k, t in ((0, .62), (1, .78), (2, .9)):
        p = punto(k, t)
        o.mid.bar(MARCO, p[:2], (1, 0), .35, .2, p[2]-.9, p[2]+.9)


def edificio_lavanda(ref='w383711203'):
    """Lavender blue offices with pale floor slabs and round columns."""
    o = Obra(ref, 'Oficinas lavanda', .1)
    azul, losas, fondo = ('Concrete', '8795bb'), ('Concrete', 'd6d9e0'), ('Concrete', 'a8afc4')
    p = scene.data[ref]['points']
    x = (-218.97, -1273.13)
    frente, trasero = [p[0], p[1], p[2], x, p[7], p[8], p[9]], [p[2], p[3], p[4], p[5], p[6], x]
    pisos, alto = [3.7+i*3.05 for i in range(5)], 20.3
    o.cuerpo(frente, o.pie, alto, azul, (SUR,), 1, '9a9a9c')
    o.cuerpo(trasero, o.pie, 16.6, azul, (), .9, '8c8b88')
    vidrio = ('Glass', '8fa6ad')
    for f in [q for q in o.frentes(frente) if mira(q, SUR)]:
        w, ancho = f.width, f.width > 10
        # Ground floor shops behind a deep overhang.
        f.box(PISO, .02, w-.02, o.pie, .02, -2.4, 0)
        o.core.face(fondo, *[f.at(u, 3.23, d) for u, d in ((0, 0), (w, 0), (w, -2.4), (0, -2.4))])
        vitrina(o, f, .3, w-.3, .02, 3.25, -2.4, 1.7, HUECO, ('Metal', '3b3f46'), (8.2,) if ancho else ())
        f.quad(fondo, 0, w, 3.25, 19, -.95)
        f.box(azul, 0, w, 18.95, alto, -.95, .25)
        for u in (0, w-.35):
            f.box(azul, u, u+.35, o.pie, 18.95, -2.4, .05)
        bahias = ((.9, 4.9), (6.1, 10.3), (11.5, 15.7)) if ancho else ((.8, 3.9),)
        for i, y in enumerate(pisos):
            f.box(losas, .35, w-.35, y-.45, y, -.95, .12, o.mid)
            for a, b in bahias:
                f.quad(vidrio if (i+int(a)) % 4 else ('Glass', '4c5c63'), a, b, y+.55, y+2.3, -.92, o.mid)
                montantes(o.near, f, MARCO, [a+.04, (a+b)/2, b-.04], y+.55, y+2.3, -.92, .1, .08)
                travesanos(o.near, f, MARCO, [y+.59, y+1.4, y+1.85, y+2.26], a, b, -.92, .07, .06)
                banda(o.near, f, losas, a-.1, b+.1, y+.4, y+.55, -.95, -.72)
        if ancho:
            for u in (5.5, 10.9):
                c = f.at(u, 0, -.5)[:2]
                o.mid.post(('Concrete', '76829f'), c, c, o.floor+o.pie, o.floor+18.95, .36, .36, 10)
            panel(o, f, ('Concrete', '3b4a78'), 5.2, 11.6, 3, 4.25, .14, .1)
    # East wall: blank, with one stack of boxed windows.
    e = o.cara(ESTE, 15.7, frente)
    for y in [1, *pisos[1:]]:
        e.quad(('Glass', '6b7d86'), 9.3, 11.5, y+.5, y+2.3, .03, o.mid)
        for a, b, lo, hi in ((9, 9.3, .3, 2.5), (11.5, 11.8, .3, 2.5), (9.3, 11.5, .3, .5), (9.3, 11.5, 2.3, 2.5)):
            banda(o.mid, e, losas, a, b, y+lo, y+hi, 0, .5)
        montantes(o.near, e, MARCO, [10.4], y+.5, y+2.3, .03, .06)
    # Calle 51: framed blank bays, pierced balconies, a tall fin, then windows.
    w = o.cara(OESTE, 12.5, frente)
    S = w.width
    w.quad(HUECO, .5, S-.4, .1, 3.1, .03, o.mid)
    montantes(o.near, w, NEGRO, pasos(.6, S-.5, 1.7), .1, 3.1, .03, .07, .09)
    for y in [*pisos, 18.95]:
        banda(o.mid, w, losas, S-5.5, S-.35, y-.14, y+.14, 0, .1)
    for y in pisos:
        w.quad(HUECO, 1.9, 6.4, y+.1, y+2.55, .025, o.mid)
        banda(o.mid, w, losas, 1.75, 6.55, y-.15, y+1.05, 0, .7)
        for k in range(7):
            w.quad(azul, 2.15+k*.62, 2.4+k*.62, y+.4, y+.65, .715, o.near)
        montantes(o.near, w, MARCO, [3.3, 4.9], y+1.05, y+2.55, .025, .07, .08)
    w.box(azul, .9, 1.35, o.pie, alto+.9, 0, .8)
    w.box(azul, S-.35, S, o.pie, alto, 0, .22)
    for q in o.frentes(trasero):
        if q.width < 9 or not mira(q, OESTE):
            continue
        for y in pisos[:-1]:
            for u in pasos(1, q.width-3.2, 3.6):
                q.quad(('Glass', '5f727b'), u, u+1.9, y+.9, y+2.3, .03, o.mid)
                banda(o.near, q, losas, u-.1, u+2, y+.75, y+.9, 0, .16)
                montantes(o.near, q, MARCO, [u+.04, u+.95, u+1.86], y+.9, y+2.3, .03, .05)
    c = Polygon(trasero).representative_point()
    mastil(o, c.x, c.y, o.floor+15.7, 13)


def torre_balcones(ref='w525237294'):
    """Cream flats with two stacks of splayed balconies beside a pierced stair."""
    o = Obra(ref, 'Apartamentos de balcones', 1.05)
    crema, borde, teal = ('Concrete', 'e3d8b8'), ('Concrete', 'ece4cf'), ('Concrete', '23a5a5')
    vidrio, alto, high = ('Glass', '46555a'), 31.5, 2.95
    pisos = [4.2+i*high for i in range(9)]
    o.cuerpo(None, o.pie, alto, crema, (SUR, ESTE, OESTE, NORTE), .6, '9f9a8e')
    f, atras = o.cara(SUR), o.cara(NORTE)
    for g in o.frentes():
        if mira(g, NORTE) and g.width < atras.width-.1:
            g.quad(crema, 0, g.width, o.pie, alto)
    v = atras.width
    pilas(o, atras, crema, o.pie, alto, pisos, [(a*v, a*v+b, c, 2.35, n) for a, b, c, n in ((.08, 1.8, 1, 2), (.28, 1.1, 1.3, 2), (.62, 1.1, 1.3, 2), (.8, 1.8, 1, 2))], .2, vidrio=vidrio, alfeizar=borde)
    W = f.width
    pilas(o, f, crema, 4.2, alto, pisos, [(.5, 2, .9, 2.35, 2), (2.7, 6.9, .05, 2.35, 3), (11, 15.2, .05, 2.35, 3), (15.9, 17.4, .9, 2.35, 2)], .3, vidrio=vidrio)
    left = [(-.8, -2.6), (-.8, 1.45), (6.2, 1.9), (7.5, .05)]
    right = [(10.4, .05), (11.7, 1.9), (W+.8, 1.45), (W+.8, -2.6)]
    for i, y in enumerate(pisos):
        for line in (left, right):
            losa(o.mid, f, borde, line, y-.28, y+.03)
            cinta(o.mid, f, crema, line, y+.05, y+.32)
            cinta(o.near, f, borde, [(u, v-.1 if v > 1 else v) for u, v in reversed(line)], y+.05, y+.32)
            baranda(o.near, f, MARCO, line, y+.22, .85, .2)
    for line in (left, right):
        losa(o.core, f, ('Concrete', '8d8375'), [(u, v+(.25 if v > 1 else 0)) for u, v in line], alto-.1, alto+.12)
    # Stair shaft with pierced blocks.
    f.box(crema, 7.55, 10.35, o.pie, alto+1.1, -2, .3)
    for y in pisos:
        f.quad(('Concrete', '7d7462'), 7.95, 9.95, y+.35, y+2.6, .315, o.mid)
        for r in range(8):
            for c in range(4 if r % 2 else 5):
                u = 7.97+c*.42+(.21 if r % 2 else 0)
                f.quad(borde, u, min(9.94, u+.27), y+.38+r*.28, y+.54+r*.28, .36, o.near)
    # Raised ground floor with two glazed shops, teal panels and steps.
    f.box(PISO, .02, W-.02, o.pie, 0, -1.6, -.02)
    f.quad(crema, 0, W, 3.5, 4.2, -.02)
    o.mid.face(borde, *[f.at(u, 3.5, d) for u, d in ((0, 0), (W, 0), (W, -1.6), (0, -1.6))])
    vitrina(o, f, .4, 7.3, 0, 3.5, -1.55, 1.38, ('Glass', '5b7073'), MARCO, (4.5,))
    vitrina(o, f, 10.6, W-.4, 0, 3.5, -1.55, 1.38, ('Glass', '5b7073'), MARCO, (13.4,))
    vitrina(o, f, 8.1, 9.8, 0, 2.6, .33, .85, HUECO, NEGRO)
    for u in (0, W-.4):
        f.box(crema, u, u+.4, o.pie, 3.5, -1.6, 0, o.core)
    for u0, u1, line in ((-.83, 6.2, left[1:3]), (11.7, W+.83, right[1:3])):
        losa(o.mid, f, teal, [(u0, 0), *[(u, v+.1) for u, v in line], (u1, 0)], 3.1, 4.15)
    gradas(o, f, 1.2, 16.8, 5, 0, .4)
    for u in (7.3, 10.5):
        f.box(('Concrete', 'a58f7c'), u-.45, u+.45, o.pie, .35, .05, 1.1, o.mid, True)
    baranda(o.near, f, ALUMINIO, [(17, .1), (17, 2.1)], -.5, .95, .3)
    # Long sides: window stacks, pierced service panels and condensers.
    for g, flip in ((o.cara(ESTE), False), (o.cara(OESTE), True)):
        w = g.width
        filas = [(3.2, 5.6, 1, 2.35, 3), (7, 8.2, 1.2, 2.3, 2), (13.6, 15.4, 1, 2.35, 2), (17, 19.2, 1, 2.35, 3), (21.4, 23, 1, 2.35, 2), (24.3, 25.5, 1.2, 2.3, 2)]
        if flip:
            filas = [(w-b, w-a, *r) for a, b, *r in reversed(filas)]
        pilas(o, g, crema, o.pie, alto, pisos, filas, .2, vidrio=vidrio, alfeizar=borde)
        a = w-12 if flip else 9.6
        for i, y in enumerate(pisos):
            g.quad(('Concrete', 'a79b80'), a, a+2.4, y+.35, y+2.55, .025, o.mid)
            travesanos(o.near, g, crema, [y+.55+k*.33 for k in range(7)], a, a+2.4, .025, .06, .13)
            if i % 2 == 0:
                g.cooler((w-20.6 if flip else 19.7), y+.9)
            elif i % 3:
                g.cooler((w-9.3 if flip else 8.4), y+.9)
        g.box(('Concrete', 'd5c69d'), 0, w, 3.9, 4.15, 0, .12, o.mid)
    o.remate(f, alto-.6, (6.5, 11.5, -9, -13, 2.6), (), crema)


# The low row: five narrow lots under one green-edged roof -------------------
TIRA = ('w385876346', 'w385876347', 'w385876348', 'w383711204', 'w385876349')
VERDE = ('Concrete', '1f9a77')


def local_bajo(ref, name, fondo, color, trasera, izq=0, der=0):
    """Two-storey lot: curtained upper glazing and a winged roof on green brackets.

    fondo is the height of the back part. The roof line sags between brackets."""
    o = Obra(ref, name, .3, TIRA)
    f = o.cara(SUR)
    W, crema, techo = f.width, ('Concrete', 'e3e0d2'), ('Concrete', 'd7d6cb')
    o.cuerpo(rect(f, 0, W, -12, -31.1), o.pie, fondo, trasera, (), .5, color)
    o.cuerpo(rect(f, 0, W, 0, -12), 3.3, 6.75, crema, (SUR,), 0, 'b9b6aa', ('Concrete', 'bdbaad'))
    for g in o.frentes(rect(f, 0, W, -3, -12)):
        g.quad(crema, 0, g.width, o.pie, 3.3)
    # Roof: a thin slab, lowest in the middle of the lot, with a green edge.
    tramo = [(-izq, 7.45 if izq else 7.2), *([(0, 7.2)] if izq else []), (W*.5, 6.98), (W, 7.2), *([(W+der, 7.5)] if der else [])]
    for (a, h), (b, k) in zip(tramo, tramo[1:]):
        da, db = (1.5 if -.01 < u < W+.01 else .9 for u in (a, b))
        arriba = [f.at(a, h, da), f.at(b, k, db), f.at(b, k, -12), f.at(a, h, -12)]
        o.core.face(techo, *reversed(arriba))
        o.core.face(('Concrete', 'efece0'), f.at(a, h-.24, da), f.at(b, k-.24, db),
                    f.at(b, 6.72 if b <= W+.01 else k-.24, -.05), f.at(a, 6.72 if a > -.01 else h-.24, -.05))
        o.core.face(VERDE, f.at(b, k-.24, db), f.at(a, h-.24, da), f.at(a, h, da), f.at(b, k, db))
        o.mid.face(VERDE, f.at(b, k+.02, db), f.at(a, h+.02, da), f.at(a, h+.02, da-.3), f.at(b, k+.02, db-.3))
    o.core.face(techo, f.at(0, 6.75, -12), f.at(W, 6.75, -12), f.at(W, 7.2, -12), f.at(0, 7.2, -12))
    for u, h, largo in ((-izq, 7.45, izq), (W+der, 7.5, der)):
        if largo:
            lado(o.core, f, VERDE, u, h-.24, h, -12, .9, u < 0)
            x = 0 if u < 0 else W
            pts = [f.at(x, 6.5, -.05), f.at(u, h-.24, -.05), f.at(u, h-.24, -12), f.at(x, 6.5, -12)]
            o.core.face(('Concrete', 'efece0'), *(pts if u > 0 else reversed(pts)))
    for u in ([0] if izq else [])+[W]:
        perfil(o.mid, VERDE, f, u-.11, u+.11, [(-.05, 3.72), (.22, 3.72), (.5, 5.2), (1.4, 6.85), (1.4, 7), (-.05, 7)])
    # Upper glazing with pale blinds.
    f.quad(('Glass', '5d6964'), 0, W, 3.75, 6.75, -.12)
    n = round(W/.34)
    for i in range(n):
        if scene.rng.random() < .8:
            u = .1+i*(W-.2)/n
            f.quad(('Concrete', scene.rng.choice(('c9cbbf', 'bcc0b4', 'd6d5c9'))), u, u+(W-.2)/n*scene.rng.uniform(.6, .92), 3.85, 6.5, -.09, o.near)
    montantes(o.near, f, MARCO, pasos(.15, W-.15, 1.7), 3.75, 6.75, -.08, .09, .07)
    travesanos(o.near, f, MARCO, (3.8, 5.9), 0, W, -.08, .07, .07)
    banda(o.mid, f, crema, 0, W, 3.28, 3.75, -.12, .3)
    # Shared platform with a yellow edge.
    f.box(('Concrete', 'b5b0a4'), 0, W, o.pie, -.015, -3, 1.35, o.mid)
    f.quad(('Concrete', 'd6a02e'), 0, W, -.3, -.02, 1.365, o.mid)
    return o, f, W


def local_garaje(ref=TIRA[0]):
    """West end: open dark bay between white posts, roof wing over the drive."""
    o, f, W = local_bajo(ref, 'Local del ala oeste', 4.6, '8f8d86', ('Concrete', 'd9d5c6'), izq=2.3)
    f.quad(('Concrete', '3a3a38'), 0, W, 0, 3.3, -2.9)
    f.shutter(1, W-1, 0, 2.7, -2.7, .1, ('Metal', '5d6060'))
    for u in (.05, W-.4):
        f.box(('Concrete', 'e8e6dd'), u, u+.35, 0, 3.3, -.35, 0, o.mid, True)
    f.box(('Concrete', '2f9f92'), 1.2, 3.2, 0, .9, -1.6, -.8, o.mid, True)


def local_bar(ref=TIRA[1]):
    """Dark timber-toned sign over a recessed black door."""
    o, f, W = local_bajo(ref, 'Bar de letrero oscuro', 5.3, '77746d', ('Concrete', 'cfc9b8'))
    f.wall(('Concrete', '2f2a27'), 0, W, 0, 3.3, [(1.1, 3.5, 0, 2.5), (4.3, 6.4, .5, 2.4)], -.5, .9)
    f.quad(HUECO, 1.1, 3.5, 0, 2.5, -1.4, o.mid)
    f.quad(('Glass', '39453f'), 4.3, 6.4, .5, 2.4, -1.4, o.mid)
    montantes(o.near, f, MARCO, (1.2, 2.3, 3.4), 0, 2.5, -1.4, .07, .08)
    travesanos(o.near, f, MARCO, (2.45, 1.1), 1.1, 3.5, -1.4, .06, .07)
    panel(o, f, ('Concrete', '4b3526'), .3, W-1.2, 2.55, 3.95, .3, .18)
    panel(o, f, ('Concrete', 'a8343a'), W-1.05, W-.15, 2.5, 3.6, .3, .1)


def local_vitrinas(ref=TIRA[2]):
    """White fascia over full-height shop windows."""
    o, f, W = local_bajo(ref, 'Tienda de faja blanca', 4.9, 'a09d93', ('Concrete', 'dedbd0'))
    vitrina(o, f, .2, W-.2, 0, 2.75, -.7, 1.3, ('Glass', '55666a'), MARCO, (3.4,))
    f.box(('Concrete', 'd8d5c9'), 0, W, 2.75, 3.3, -.8, -.1, o.mid)
    panel(o, f, ('Concrete', 'ecebe6'), .2, W-.2, 2.6, 3.7, .3, .12)
    for u in (.9, 5.1):
        f.quad(('Concrete', 'b9c3c4'), u, u+.9, .25, 2.1, -.62, o.near)


def local_letrero(ref=TIRA[3]):
    """Bright blue and red box sign over dark printed glass."""
    o, f, W = local_bajo(ref, 'Salón de letrero azul', 5.6, '6f6d68', ('Concrete', 'c5bfae'))
    vitrina(o, f, .2, W-.2, 0, 2.75, -.7, 1.55, ('Glass', '30343b'), NEGRO, (4.4,))
    f.box(('Concrete', 'd8d5c9'), 0, W, 2.75, 3.3, -.8, -.1, o.mid)
    panel(o, f, ('Concrete', '2b62b8'), .1, W-.1, 2.55, 3.95, .3, .35, ('Concrete', 'd9dce0'))
    f.quad(('Concrete', 'b32b33'), .9, W-.5, 2.95, 3.6, .68, o.mid)
    for u in (.35, 1.9):
        f.quad(('Concrete', '8d8f92'), u, u+1.1, .2, 2.2, -.62, o.near)


def local_cortina(ref=TIRA[4]):
    """East end: grey rolling shutter, white end pier and the raised roof tip."""
    o, f, W = local_bajo(ref, 'Local de cortina metálica', 4.4, '93918a', ('Concrete', 'd4cfc0'), der=1.7)
    f.wall(('Concrete', 'dcd9ce'), 0, W, 0, 3.3, [(.5, W-1, 0, 2.95)], -.25, .2)
    f.shutter(.5, W-1, 0, 2.95, -.25, .18, ('Metal', '8d9092'))
    banda(o.mid, f, ('Metal', '6c7072'), .5, W-1, 2.75, 3, -.4, -.1)
    f.box(('Concrete', 'eceae2'), W-.3, W, 0, 3.3, -3, .05, o.mid, True)


# Bank corner ----------------------------------------------------------------
LAMA, TRAS = ('Metal', 'd3d6d7'), ('Concrete', '878d8f')


def celosia(o, f, y0=3.9, y1=13.4, lleno=11.7):
    """Horizontal blades in front of the upper storeys, open above the terrace."""
    w = f.width
    f.quad(TRAS, 0, w, y0, lleno, -.4)
    n = round((y1-y0)/.31)
    for i in range(n):
        y = y0+i*(y1-y0)/n
        o.mid.face(LAMA, f.at(w, y, 0), f.at(0, y, 0), f.at(0, y+.2, -.13), f.at(w, y+.2, -.13))
        o.near.face(('Metal', '9ba0a2'), f.at(0, y, 0), f.at(w, y, 0), f.at(w, y+.03, -.2), f.at(0, y+.03, -.2))
    for u in pasos(.1, w-.1, 2.9):
        banda(o.near, f, ('Metal', 'a9adae'), u-.05, u+.05, y0, y1, -.32, -.2)
    for u in pasos(.1, w-.1, 5.8):
        f.quad(('Glass', '2e383c'), u+.5, min(w-.1, u+4.6), 6.9, 8.5, -.37, o.near)
    f.box(LAMA, 0, w, y1, y1+.12, -.35, .03, o.core, True)
    banda(o.mid, f, ('Concrete', 'dcddda'), 0, w, y0-.25, y0, -1.5, 0)


def banco_lamas(ref='w383711205'):
    """Bank podium wrapped in aluminium blades with a billboard on its street side."""
    o = Obra(ref, 'Podio de lamas', 0, ('w383711205', 'w383709062'))
    blanco, verde = ('Concrete', 'e7e8e5'), ('Concrete', '2c9a5f')
    o.cuerpo(None, 3.68, 11.7, TRAS, (SUR, ESTE, OESTE, NORTE), 0, 'aaa79f', ('Concrete', 'd5d6d2'), True)
    o.cuerpo(Polygon(o.ring).buffer(-1.5, join_style='mitre').exterior.coords, o.pie, 3.7, blanco, (SUR,), 0)
    f, e, w = o.cara(SUR), o.cara(ESTE), o.cara(OESTE)
    for g in (f, e, w):
        celosia(o, g)
    f.box(('Concrete', 'bab7ae'), 0, f.width, o.pie, .02, -2.5, 0)
    e.box(('Concrete', 'bab7ae'), 0, e.width, o.pie, .02, -1.5, 0)
    # Long banking hall window with a green skirt.
    vitrina(o, f, 1.6, f.width-1.6, .02, 3.65, -1.5, 2, ('Glass', 'a9c0b6'), MARCO, (20.5,))
    f.quad(verde, 3, 18.5, .2, 1.05, -1.42, o.mid)
    f.quad(verde, 23, 33, .2, .8, -1.42, o.mid)
    for u in (9.5, 26.5):
        f.box(blanco, u, u+.6, .02, 3.65, -1.5, -.9, o.mid)
    # Billboard as plain colour fields, and a blank green panel.
    f.box(('Concrete', 'e9ebe6'), .8, 16.6, 4.3, 12.2, .02, .3)
    o.mid.face(('Concrete', 'e7b79d'), *[f.at(u, y, .32) for u, y in ((4.6, 4.5), (1, 4.5), (1, 12), (6.4, 12))])
    o.mid.face(('Concrete', '6fb07a'), *[f.at(u, y, .32) for u, y in ((8.4, 4.5), (4.75, 4.5), (6.55, 12), (10.2, 12))])
    panel(o, f, verde, 22.5, 32.5, 7.4, 8.9, .05, .2)
    # East corner booth and window.
    e.box(verde, .3, 3.2, .02, 3.3, -1.5, -.5, o.mid)
    e.quad(('Glass', '24503a'), .8, 2.7, .1, 2.5, -.48, o.near)
    e.quad(('Glass', 'a9c0b6'), 7.4, e.width, .7, 3.1, -1.47, o.mid)
    montantes(o.near, e, NEGRO, pasos(7.45, e.width-.05, 2.3), .7, 3.1, -1.47, .07, .08)
    travesanos(o.near, e, NEGRO, (.72, 3.08), 7.4, e.width, -1.47, .06, .08)
    # Pergola over the terrace.
    for u in pasos(.6, f.width-.6, 1.6):
        prisma(o.near, LAMA, rect(f, u-.05, u+.05, -.3, -5.5), o.floor+13.2, o.floor+13.35)
    prisma(o.mid, LAMA, rect(f, .3, f.width-.3, -5.5, -5.7), o.floor+13.1, o.floor+13.38)
    for a, b in zip(pasos(.6, f.width-.6, 5.8), pasos(.6, f.width-.6, 5.8)[1:]):
        # Shade panels with rows of slots, seen from below through the blades.
        prisma(o.mid, ('Metal', 'e4e5e1'), rect(f, a+.12, b-.12, -.9, -5.3), o.floor+12.95, o.floor+13.03)
        for d in pasos(-1.3, -4.9, .6):
            for u in pasos(a+.4, b-1.1, 1):
                o.near.face(NEGRO, *[(*q, o.floor+12.93) for q in rect(f, u, u+.62, d, d-.2)[::-1]])
    for u in pasos(1, f.width-1, 8.5):
        prisma(o.mid, LAMA, rect(f, u-.08, u+.08, -5.68, -5.52), o.floor+11.7, o.floor+13.1)


def torre_banco(ref='w383709062'):
    """Ten office storeys over the blades: white piers to the street, dark glass to the sides."""
    o = Obra(ref, 'Torre de pilares blancos', 0, ('w383711205', 'w383709062'))
    blanco, oscuro, acero = ('Concrete', 'e9e9e6'), ('Glass', '2c383c'), ('Metal', '59636a')
    e = o.cara(ESTE)
    o.cuerpo(None, 3.68, 11.7, ('Concrete', 'c9c9c4'), (SUR, ESTE), 0, 'a19e96', ('Concrete', 'd5d6d2'), True)
    o.cuerpo(Polygon(o.ring).buffer(-1.5, join_style='mitre').exterior.coords, o.pie, 3.7, blanco, (), 0)
    celosia(o, e)
    e.box(('Concrete', 'bab7ae'), 0, e.width, o.pie, .02, -1.5, 0)
    e.quad(('Glass', 'a9c0b6'), 0, 6.5, .7, 3.1, -1.47, o.mid)
    montantes(o.near, e, NEGRO, pasos(.05, 6.45, 2.2), .7, 3.1, -1.47, .07, .08)
    travesanos(o.near, e, NEGRO, (.72, 3.08), 0, 6.5, -1.47, .06, .08)
    for a, b, h in ((10.5, 12.4, 2.5), (17, 21.5, 2.9)):
        e.quad(HUECO, a, b, .02, h, -1.47, o.mid)
        montantes(o.near, e, ALUMINIO, (a, (a+b)/2, b), .02, h, -1.47, .08, .08)
    # Shaft: terrace on the west side, east face flush with the blades.
    f = o.cara(SUR)
    ring = rect(f, 5.5, f.width, 0, -23.4)
    y0, high, top = 11.7, 3.25, 11.7+32.5
    pisos = [y0+i*high for i in range(10)]
    o.cuerpo(ring, y0, top+2.6, blanco, (SUR, ESTE, OESTE, NORTE), 1.5, '9f9d97')
    sur, norte, este, oeste = (o.cara(b, ring=ring) for b in (SUR, NORTE, ESTE, OESTE))
    pilares = (2.1, 8.1, 13.5, 18.8, 26.5)
    for g in (sur, norte):
        # White grid of piers and floors in front of recessed dark glass.
        w = g.width
        g.quad(oscuro, 0, w, y0, top, -.55)
        g.quad(blanco, 0, w, top, top+2.6)
        o.plano(o.mid, blanco, rect(g, 0, w, -.55, 0), top, False)
        for u in pilares:
            g.box(blanco, u, u+1.1, y0, top, -.55, .16)
        bordes = [0, *[v for u in pilares for v in (u, u+1.1)], w]
        for a, b in zip(bordes[::2], bordes[1::2]):
            for y in pisos:
                # The two edge bays are glass from top to bottom.
                if a > .1 and b < w-.1:
                    banda(o.mid, g, blanco, a, b, y-.1, y+.8, -.55, 0, False)
                else:
                    travesanos(o.mid, g, acero, (y+.1,), a, b, -.55, .1, .22)
                travesanos(o.near, g, acero, (y+1.9, y+high-.15), a, b, -.55, .07, .07)
            montantes(o.near, g, acero, pasos(a+.05, b-.05, 1.3), y0, top, -.55, .1, .07)
    lado(o.core, sur, blanco, 0, top, top+2.6, -.55, 0)
    # Crown with a raised middle, as the street side shows it.
    sur.box(blanco, 2.7, 27, top+.35, top+3.5, -1.2, .3)
    panel(o, sur, ('Concrete', 'dfe5e0'), 11, 22.5, top+1, top+2.7, .3, .08)
    reflejos(o, sur, (('Glass', '40535c'), ('Glass', '4d6168')), .1, 3, 1.4, pisos, high, -.53, .4)
    # Long side to the avenue: square reflective panes behind upright bars.
    espejo, perfiles = ('Glass', '4a6472'), ('Metal', '20272a')
    este.quad(espejo, 0, este.width, y0, top+2.3)
    este.quad(blanco, 0, este.width, top+2.3, top+2.6)
    montantes(o.near, este, perfiles, pasos(.06, este.width-.06, 1.46), y0, top+2.3, 0, .12, .07)
    travesanos(o.near, este, perfiles, [y+high/2 for y in pisos]+[top+1.2], 0, este.width, 0, .07, .07)
    travesanos(o.mid, este, perfiles, [*pisos, top], 0, este.width, 0, .09, .13)
    reflejos(o, este, (('Glass', '526d7b'), ('Glass', '425a67'), ('Glass', '5b7581')), .06, este.width-.06, 1.46,
             [y+k*high/2 for y in pisos for k in (0, 1)], high/2, .015, .35)
    travesanos(o.near, este, ('Metal', '3a3f42'), (y0+.1,), -.1, este.width, 0, .25, .22)
    # West side: banded windows, a cream pier, then the same grid.
    a, b, w = 6.6, 10.4, oeste.width
    oeste.quad(blanco, 0, w, top, top+2.6)
    oeste.quad(('Glass', '5f6b66'), b, w, y0, top)
    montantes(o.near, oeste, NEGRO, pasos(b+.05, w-.05, 1.46), y0, top, 0, .12, .07)
    travesanos(o.near, oeste, NEGRO, [y+high/2 for y in pisos], b, w, 0, .07, .07)
    travesanos(o.mid, oeste, NEGRO, pisos, b, w, 0, .08, .14)
    reflejos(o, oeste, (('Glass', '727f78'), ('Glass', '4f5b57'), ('Glass', '848f84')), b+.05, w-.05, 1.46,
             [y+k*high/2 for y in pisos for k in (0, 1)], high/2, .015, .35)
    oeste.quad(oscuro, 0, a, y0, top)
    for y in pisos:
        banda(o.mid, oeste, blanco, 0, a, y, y+1.2, 0, .3, False)
    montantes(o.near, oeste, acero, pasos(.1, a-.1, 1.6), y0, top, 0, .1, .07)
    oeste.box(('Concrete', 'd4c8b2'), a, b, y0, top+2.6, 0, .4)
    renglones(o.near, oeste, ('Concrete', 'bdb19c'), pisos[1:], a, b, .415, .04)
    o.remate(sur, top+1.1, (11, 18, -9, -14, 2.9), ((28.9, -.6, top+2.6, 4), (29.5, -1.4, top+2.6, 2.8), (.5, -.8, top+2.6, 2.2)))


def plaza_tecnica(ref='w383710488'):
    """White panelled box held over an open drive, with a banded glass tower behind."""
    o = Obra(ref, 'Plaza de la caja blanca')
    blanco, lama, azul = ('Concrete', 'eceded'), ('Concrete', 'c3c6c6'), ('Glass', '4f7088')
    viga, verde = ('Concrete', 'b9b6ae'), ('Glass', '2f5a60')
    e = o.cara(ESTE, 40.7)
    L, A, H = e.width, 13.5, 14.7
    C, piso = 30.5, ('Concrete', 'd4d4cf')
    o.cuerpo(corte(o.ring, e, -40, A, -60, -4.4), o.pie, 10.8, piso, (), .9, '9a9890')
    larga, punta = rect(e, A, C, 0, -10), corte(o.ring, e, C, 60, -10, 1)
    quiebro = [g for g in o.frentes(punta) if mira(g, NORTE) or mira(g, ESTE) and g.width < 9]
    bajo = Polygon(corte(o.ring, e, A, 60, -60, -4.4))
    for g in quiebro:
        bajo = bajo.difference(Polygon(rect(g, -.7, g.width+.7, -.7, .1)))
    bajo = ccw(max(polygons(bajo), key=lambda q: q.area).exterior.coords)
    o.cuerpo(bajo, o.pie, 6.12, piso, (ESTE,), 0)
    for g in o.frentes(bajo):
        if mira(g, ESTE) and g.width < 20:
            g.quad(piso, 0, g.width, o.pie, 6.12)
    fondo = corte(o.ring, e, A, 60, -60, -10)
    o.cuerpo(fondo, 6.2, 12.4, piso, (), .9, '9a9890')
    e.box(('Concrete', 'aaa69c'), 0, L, o.pie, .02, -4.4, 0)
    # South part: low canopy in front of a recessed wall.
    e.box(blanco, 0, A, 3.4, 4.1, -4.4, -.3)
    vitrina(o, e, .6, A-.4, .02, 3.4, -4.3, 2, HUECO, ALUMINIO, (6.7,))
    for g in o.frentes(rect(e, 0, A, -4.4, -9)):
        if mira(g, ESTE):
            for y in (5.2, 8):
                g.quad(azul, .6, g.width-.6, y, y+1.9, .03, o.mid)
                montantes(o.near, g, ALUMINIO, pasos(.65, g.width-.65, 1.6), y, y+1.9, .03, .08, .07)
                travesanos(o.near, g, ALUMINIO, (y+.04, y+1.2, y+1.86), .6, g.width-.6, .03, .06, .07)
    # North part: open drive under a cantilevered box, which is cut back over a glazed band at its end.
    e.quad(('Concrete', '4a4b4b'), A, L, .02, 3.5, -4.38)
    for u in (A+1.2, 22, 31.5, L-1.5):
        e.box(('Concrete', '33373a'), u-.55, u+.55, .02, 3.5, -2.9, -1.9, o.mid, True)
    o.cuerpo(larga, 3.5, H, blanco, (ESTE, SUR, NORTE), .5, 'c5c4bf', viga)
    o.cuerpo(punta, 6.2, H, blanco, (ESTE, SUR, NORTE), .5, 'c5c4bf', viga)
    o.cara(NORTE, ring=larga).quad(blanco, 0, 10, 3.5, 6.2)
    bajas, altas = ((3.95, 7.1), (7.45, 10.7), (11.05, 14.2)), ((6.7, 10.7), (11.05, 14.2))

    def paneles(g, a, b, filas, paso, textura):
        """White frame around long grey panels, ribbed or with plain joints."""
        k = pasos(a+.35, b-.35, paso)
        tramos = list(zip(k, k[1:]))
        g.wall(blanco, a, b, filas[0][0]-.45, H, [(u+.12, v-.12, *r) for r in filas for u, v in tramos], 0, .14)
        for u, v in tramos:
            for lo, hi in filas:
                g.quad(lama, u+.12, v-.12, lo, hi, -.14)
                if textura:
                    travesanos(o.near, g, ('Concrete', 'adb1b1'), pasos(lo, hi, .3, False), u+.12, v-.12, -.14, .05, .1)
                else:
                    rayas(o.near, g, ('Concrete', '9fa3a3'), pasos(u+.12, v-.12, 1.5, False), lo, hi, -.12, .04)
                    renglones(o.near, g, ('Concrete', '9fa3a3'), pasos(lo, hi, 1.1, False), u+.12, v-.12, -.105, .04)
    paneles(e, A, C, bajas, 8.5, True)
    paneles(e, C, L, altas, 9, True)
    # South side: one bay of panels beside an upright strip of blue glass.
    g = o.cara(SUR, ring=larga)
    g.quad(blanco, 0, 2.2, 3.5, H)
    paneles(g, 2.2, 8, bajas, 9, True)
    g.wall(blanco, 8, 10, 3.5, H, [(8.25, 9.45, 4, H-.5)], 0, .2)
    g.quad(azul, 8.25, 9.45, 4, H-.5, -.2)
    for i, y in enumerate(pasos(4, H-.5, 1.7)[:-1]):
        g.quad(('Glass', ('3fa3c9', 'a9c6d0', '33454e')[i % 3]), 8.3, 9.4, y+.05, y+1.6, -.185, o.mid)
    travesanos(o.near, g, blanco, pasos(4, H-.5, 1.7, False), 8.25, 9.45, -.185, .1, .12)
    # North end: slab, two tiers of glass and the panelled box above them.
    for g in quiebro:
        paneles(g, 0, g.width, altas, 7, False)
    for g, a, b in ((e, C, L), *((g, 0, g.width) for g in quiebro)):
        g.box(viga, a, b, 3.5, 4, -.6, -.15)
        banda(o.near, g, MARCO, a, b, 3.94, 4.04, -.6, -.1)
        g.quad(verde, a, b, 4, 6.2, -.6)
        montantes(o.near, g, MARCO, pasos(a+.05, b-.05, 1.9), 4, 6.2, -.6, .08, .05)
        travesanos(o.near, g, MARCO, (4.95,), a, b, -.6, .14, .09)
    o.plano(o.core, viga, punta, 3.48, False)
    # Tower set back from the street.
    y0, high, n = 11.5, 3.4, 10
    top = y0+high*n
    ring = rect(e, 9.3, 37, -8.8, -25)
    o.cuerpo(ring, y0, top+1.6, ('Concrete', 'c9cbca'), (ESTE, SUR, NORTE, OESTE), 1.2, '8f8d88')
    pisos = [y0+i*high for i in range(n)]
    for b in (ESTE, SUR, NORTE, OESTE):
        g = o.cara(b, ring=ring)
        w = g.width
        g.quad(blanco, 0, w, top, top+1.6)
        if b == ESTE:
            for u, v in ((0, 16.2), (20.4, w)):
                g.quad(azul, u, v, y0, top)
                travesanos(o.mid, g, MARCO, pisos, u, v, 0, .14, .26)
                montantes(o.near, g, ('Metal', '8ea0aa'), pasos(u+.05, v-.05, 1.55), y0, top, 0, .08, .06)
                renglones(o.near, g, ('Glass', '3d5c72'), [y+1.1 for y in pisos], u, v, .03, .08)
            g.box(('Concrete', '9a9c9d'), 16.2, 20.4, y0, top+2.6, -1, .4, o.core, True)
            for y in pisos:
                g.quad(HUECO, 17.9, 18.7, y+1.2, y+2, .42, o.near)
        else:
            g.quad(('Glass', '3b4143'), 0, w, y0, top, -.3)
            for y in pisos:
                banda(o.mid, g, blanco, 0, w, y-.1, y+1.25, -.3, 0, False)
            montantes(o.near, g, ('Metal', '71797c'), pasos(.1, w-.1, 1.5), y0, top, -.3, .1, .06)
    o.remate(o.cara(ESTE, ring=ring), top+.4, (8, 14, -5, -9, 2.6))


# East end: fins, grey box and dark tower ------------------------------------
ALETA, CANTO, FONDO = ('Metal', 'dfe2e6'), ('Metal', 'f4f6f7'), ('Glass', '23282f')
# Groups of fins: how many, hinge on the left, flat at the foot, then heights where they turn.
GRUPOS = ((2, True, True, ()), (3, False, False, (.42,)), (3, False, False, (.24, .36, .76)), (4, True, True, (.44,)),
          (2, True, False, ()), (5, True, True, (.36,)), (4, False, True, (.3, .68)), (4, True, False, (.56,)),
          (3, False, True, (.6,)), (4, True, False, (.26, .7)), (3, False, True, (.34, .62)))


def aletas(o, f, u0, u1, y0, y1, paso=.47, d=0, salto=0):
    """Upright metal sheets that twist: flat to the street at some heights, edge-on at others.

    Each sheet turns about one front edge, so lens-shaped gaps open and close. Inside a
    group every turn sits a little higher than the one before."""
    f.quad(FONDO, u0, u1, y0, y1, d)
    f.quad(('Glass', '4c6271'), u0+.2, u1-.2, y0+1.5, y0+4.9, d+.02, o.mid)
    n, high, grueso = round((u1-u0)/paso), y1-y0, .08
    celda = (u1-u0)/n
    ancho, fondo, frente = celda-.06, .45, d+.49
    orden = [(g, k) for g in GRUPOS[salto:]+GRUPOS[:salto] for k in range(g[0])]
    for i in range(n):
        # Seen from the street u runs from right to left, and the groups are listed from the left.
        (_, izq, plano, giros), k = orden[(n-1-i) % len(orden)]
        izq = not izq
        ys, estados, estado, medio = [0], [float(plano)], float(plano), .55 if len(giros) > 2 else .7
        for g in giros:
            y = (g+.035*k)*high
            for t in [m*medio for m in (-1, -.5, -.24, 0, .24, .5, 1)]:
                ys.append(y+t)
                estados.append(estado+(1-2*estado)*smooth((t/medio+1)/2))
            estado = 1-estado
        ys, estados = [*ys, high], [*estados, estado]
        gozne, signo = (u0+i*celda+.015, 1) if izq else (u0+(i+1)*celda-.015, -1)
        perfiles = []
        for y, plana in zip(ys, estados):
            a = (1-plana)*pi/2
            # Front edge, free edge and the same two on the back of the sheet.
            eje = gozne+signo*grueso*sin(a)
            vivo, libre = (eje, frente), (eje+signo*ancho*cos(a), frente-fondo*sin(a))
            atras = [(u-signo*grueso*sin(a), v-grueso*cos(a)) for u, v in (vivo, libre)]
            perfiles.append((y0+y, vivo, libre, *atras))
        for p, q in zip(perfiles, perfiles[1:]):
            for part, color, j, k2 in ((o.mid, ALETA, 1, 2), (o.near, ('Metal', 'a9afb7'), 4, 3), (o.near, CANTO, 3, 1), (o.near, CANTO, 2, 4)):
                a, b, c, e = (f.at(r[m][0], r[0], r[m][1]) for r, m in ((p, j), (p, k2), (q, k2), (q, j)))
                # The same diagonal on both sides of the sheet keeps them from crossing in the twist.
                for tri in ((a, b, c), (a, c, e)):
                    part.face(color, *(reversed(tri) if izq else tri))
    banda(o.mid, f, NEGRO, u0, u1, y0-.1, y0, d, frente)
    f.box(('Concrete', '4a4f55'), u0, u1, y1-.25, y1-.05, d-.3, d+.03, back=True)


def esquina_aletas(ref='w385316837'):
    """Corner volume of swinging fins over a glazed café."""
    o = Obra(ref, 'Esquina de aletas')
    o.cuerpo(None, 4.3, 14.5, ('Concrete', '8d8a84'), (ESTE, NORTE, OESTE), .8, 'a7a49c', ('Concrete', '4c4b49'))
    f, e = o.cara(NORTE), o.cara(ESTE)
    # The café stands 3 m back under the fins. Its fascia runs flush over the glass.
    hondo = 3.1
    dentro = corte(o.ring, f, 3, 26.5, -60, -hondo)
    o.cuerpo(dentro, o.pie, 4.3, ('Concrete', '4a4846'), (NORTE, ESTE), 0)
    for b, salto in ((NORTE, 0), (ESTE, 3), (OESTE, 7)):
        aletas(o, o.cara(b), 0, o.cara(b).width, 4.4, 14.4, salto=salto)
    o.plano(o.mid, PISO, o.ring, .02)
    for g in (f, e):
        g.quad(PISO, 0, g.width, o.pie, .02, 0)
    faja = ('Concrete', 'dcd8cc')
    f.box(faja, 2.9, 26.5, 3.4, 4.3, -hondo, -hondo+.18, o.mid)
    g = o.cara(ESTE, ring=dentro)
    g.box(faja, -.1, g.width, 3.4, 4.3, 0, .18, o.mid)
    claro = ('Glass', '737b76')
    tonos = (('Glass', '8d8068'), ('Glass', '82938d'), ('Glass', '626b68'), ('Glass', '9a8f78'))
    for h, u0, u1, d, puertas in ((f, 3, 26.5, -hondo, (8.3, 20)), (g, 0, g.width, 0, (3.4,))):
        vitrina(o, h, u0, u1, .3, 3.4, d+.02, 1.3, claro, NEGRO)
        reflejos(o, h, tonos, u0+.05, u1-.05, 1.3, [.3], 3.05, d+.035, .6)
        h.box(('Concrete', 'bdbbb4'), u0, u1, .02, .3, d, d+.12, o.mid)
        for u in puertas:
            h.quad(('Glass', '5d6663'), u-1, u+1, .03, 2.3, d+.15, o.mid)
            montantes(o.near, h, NEGRO, (u-.97, u, u+.97), .03, 2.35, d+.155, .07, .06)
            banda(o.near, h, NEGRO, u-1, u+1, 2.28, 2.38, d+.02, d+.23)
            for v in (u-.14, u+.11):
                banda(o.near, h, MARCO, v, v+.03, .9, 1.5, d+.2, d+.26)
    for u in (3.2, 9.9, 15.6, 26.2):
        f.box(('Concrete', '4f4d4a'), u-.25, u+.25, .02, 3.4, -hondo, -hondo+.16, o.mid)


def plaza_caja_gris(ref='w383709058'):
    """Grey box with four wide windows and a dark tower of pale upright ribs."""
    o = Obra(ref, 'Plaza de la caja gris')
    gris, hueso, noche = ('Concrete', '9e9b96'), ('Concrete', 'dcd8cb'), ('Glass', '26363c')
    f, sur = o.cara(ESTE, 19), o.cara(ESTE, 6.1)
    W = f.width
    o.cuerpo(None, 4.5, 14.5, gris, (ESTE,), .8, '969490', ('Concrete', '6a6866'))
    o.cuerpo(corte(o.ring, f, -20, 40, -60, -2.8), o.pie, 4.5, ('Concrete', '555351'), (), 0)
    f.box(PISO, 0, W, o.pie, .02, -2.8, 0)
    ventanas = [(.7, 2.9), (3.5, 8.1), (8.7, 13.5), (14.1, 18.4)]
    f.wall(gris, 0, W, 4.5, 14.5, [(*v, 6, 9.4) for v in ventanas], 0, .45, ('Concrete', '5e5c59'))
    for a, b in ventanas:
        f.quad(('Glass', '5b7283'), a, b, 6, 9.4, -.45)
        for u in pasos(a+.15, b-.15, .5)[:-1]:
            if scene.rng.random() < .55:
                f.quad(('Concrete', 'b9bcc0'), u, u+.42, 6.1, 9.3, -.43, o.near)
        montantes(o.near, f, NEGRO, [a+.05, *pasos(a, b, 2.3, False), b-.05], 6, 9.4, -.41, .09, .09)
    renglones(o.near, f, ('Concrete', '888582'), (10.9, 12.7), 0, W, .015, .03)
    rayas(o.near, f, ('Concrete', '888582'), pasos(0, W, 2.4, False), 9.6, 14.5, .015, .03)
    panel(o, f, ('Metal', '4d5a64'), 14.6, 18, 9.9, 11.1, 0, .12)
    # Ground floor: pale fascia, charcoal portal, shops.
    f.box(hueso, 0, 6.2, 3.5, 4.5, -2.8, -1.8, o.mid)
    f.box(hueso, 11.4, W, 3.5, 4.5, -2.8, -1.8, o.mid)
    f.box(('Concrete', '4a4846'), 6.2, 11.4, 3.2, 4.5, -2.8, -1.2, o.mid)
    for u in (6.2, 10.7):
        f.box(('Concrete', '6a6865'), u, u+.7, .02, 3.2, -2.8, -1.2, o.mid)
    vitrina(o, f, 7, 10.6, .02, 3.1, -2.72, 1.2, HUECO, ALUMINIO, (8.8,))
    vitrina(o, f, .2, 6, .02, 3.45, -2.72, 1.6, ('Glass', '3c3f3d'), NEGRO, (3,))
    vitrina(o, f, 11.6, W-.2, .02, 3.45, -2.72, 1.6, ('Glass', '4b463d'), NEGRO, (15.3,))
    # Fins again on the south part, brought forward as far as its plot allows.
    sur.box(('Concrete', '4a4f55'), 0, sur.width, 4.4, 14.4, 0, 1.95)
    sur.quad(('Concrete', '555351'), 0, sur.width, o.pie, 4.5, .02)
    aletas(o, sur, 0, sur.width, 4.4, 14.4, d=1.98, salto=5)
    vitrina(o, sur, .2, sur.width-.2, .02, 3.6, .06, 1.5, HUECO, NEGRO)
    # Tower: pale blind core to the south, dark ribbed glass to the north.
    y0, high, n = 13.7, 3.55, 19
    top = y0+high*n
    pisos = [y0+i*high for i in range(n)]
    nucleo, fuste = rect(f, -5.4, 4.6, -7, -21.8), rect(f, 4.6, W-.2, -4.4, -27.8)
    crema, corona, costilla = ('Concrete', 'e3dfd2'), ('Concrete', 'b9b6ac'), ('Concrete', 'd0ccbf')
    o.cuerpo(nucleo, y0, top+3, crema, (), 1, 'a3a098')
    o.cuerpo(fuste, y0, top+3.2, corona, (SUR, NORTE, ESTE, OESTE), 1.2, '8e8b84')
    for g in o.frentes(nucleo):
        renglones(o.near, g, ('Concrete', 'c9c5b7'), pisos[1:], 0, g.width, .015, .05)
        for y in pisos:
            for u in (2.4, g.width-2.9) if mira(g, ESTE) else ():
                g.quad(HUECO, u, u+.5, y+1.5, y+2.1, .03, o.mid)
    for g in o.frentes(fuste):
        w = g.width
        g.quad(noche, 0, w, y0, top, -.25)
        g.box(corona, 0, w, top, top+3.2, -.25, .45)
        renglones(o.near, g, ('Concrete', '9f9c93'), (top+1.1, top+2.2), 0, w, .465, .04)
        rayas(o.near, g, ('Concrete', '9f9c93'), pasos(0, w, 3.5, False), top, top+3.2, .465, .04)
        reflejos(o, g, (('Glass', '33474e'), ('Glass', '4a5c61'), ('Glass', '1d2a2f')), .5, w-.5, 1.17, pisos, high, -.235, .3)
        ribs = pasos(.25, w-.25, 3.5)
        for u in ribs:
            g.box(costilla, u-.25, u+.25, y0, top, -.25, .42)
        for a, b in zip(ribs, ribs[1:]):
            montantes(o.near, g, ('Metal', '6d7a7e'), (a+(b-a)/3, b-(b-a)/3), y0, top, -.25, .1, .08)
            travesanos(o.near, g, ('Metal', '6d7a7e'), [y+1.7 for y in pisos], a+.25, b-.25, -.25, .07, .06)
            travesanos(o.mid, g, ('Glass', '43545a'), [y+.15 for y in pisos], a+.25, b-.25, -.25, .07, .75)
    o.remate(o.cara(ESTE, ring=fuste), top+2, (4, 10, -9, -14, 2.8), ((13.6, -.6, top+3.2, 5),), crema)


def plaza_larga(ref='w1237640473'):
    """Long white shopping court: panelled bank corner, ribbon wings and a slotted block."""
    o = Obra(ref, 'Plaza blanca de galerías')
    blanco, junta, noche = ('Concrete', 'e6e6e3'), ('Metal', '5b6063'), ('Glass', '202b31')
    rojo, gris, losa_gris = ('Concrete', 'b3242c'), ('Concrete', 'c5c4bf'), ('Concrete', 'a9a8a2')
    eje = o.cara(OESTE, 28.9)
    cortes = [(-40, 0), (0, 28.87), (28.87, 42.67), (42.67, 70), (70, 120)]
    tramos = [corte(o.ring, eje, a, b, -80, 20) for a, b in cortes]
    altos = (10.4, 9.2, 14.6, 9.2, 11.4)
    techos = ('a9a79f', '9b9991', 'b3b1aa', '94928b', 'a5a29a')
    for i, (ring, h) in enumerate(zip(tramos, altos)):
        # The sides towards the street are described below. The others stay quiet.
        o.cuerpo(ring, 4.2, h, blanco if i != 2 else ('Concrete', 'ededea'), (OESTE,), .9, techos[i], losa_gris)
        dentro = Polygon(ring).buffer(-.9, join_style='mitre') if i in (0, 4) else \
            Polygon(ring).intersection(Polygon(rect(eje, *cortes[i], -4, -80)))
        dentro = ccw(max(polygons(dentro), key=lambda g: g.area).exterior.coords)
        o.cuerpo(dentro, o.pie, 4.2, gris, (), 0)
        o.plano(o.mid, PISO, ring, .03)
        for f in o.frentes(ring):
            if not mira(f, ESTE):
                f.quad(PISO, 0, f.width, o.pie, .03, .02, o.mid)

    def caja(f, a, b, y0, y1, d, cols, rows):
        """Projecting box of pale panels with dark joints."""
        f.box(blanco, a, b, y0, y1, -.3, d, back=True)
        rayas(o.near, f, junta, pasos(a, b, (b-a)/cols, False), y0, y1, d+.02, .05)
        renglones(o.near, f, junta, pasos(y0, y1, (y1-y0)/rows, False), a, b, d+.03, .05)
    # Bank corner. West side: dark curtain wall, then a taller panelled box.
    banco = tramos[0]
    w = o.cara(OESTE, 13.5, banco)
    w.quad(blanco, 0, w.width, 4.2, 10.4)
    cortina(o, w, .6, 5.9, 4.6, 10, noche, ALUMINIO, 1.05, 1.8, .05)
    cortina(o, w, 6.1, 7.5, 4.6, 10.1, ('Glass', '27434a'), ALUMINIO, .7, 1.8, .2)
    caja(w, 7.6, w.width, 4.25, 12.8, .7, 3, 4)
    n = o.cara(NORTE, 13.7, banco)
    cortina(o, n, 1.3, 5, 4.6, 10, noche, ALUMINIO, 1.1, 1.8, .05)
    n.box(blanco, .1, 1.3, 4.2, 11.2, 0, .5)
    caja(n, 5.2, 12.6, 4.25, 12.8, .7, 4, 4)
    for f in o.frentes(banco):
        if mira(f, 39, .97) and f.width > 9 or mira(f, 351, .9) and f.width > 9:
            cortina(o, f, .8, f.width-.8, 4.7, 9.8, noche, ALUMINIO, 1.3, 1.7, .04)
    # Red fascia and bank glazing around the corner.
    bajo = ccw(Polygon(banco).buffer(-.9, join_style='mitre').exterior.coords)
    for f in o.frentes(bajo):
        if mira(f, ESTE, .97) or f.width < 1.2 or mira(f, SUR, .9):
            continue
        banda(o.mid, f, rojo, 0, f.width, 3.25, 4.15, 0, .3)
        if f.width > 9:
            f.quad(blanco, 0, f.width, .03, 3.25, .02, o.mid)
            for a, b in ((.6, 5.2), (7, 9.8), (10.2, f.width-.3)):
                if b-a > 1:
                    vitrina(o, f, a, b, .1, 3.15, .05, 1.5, ('Glass', '56646a'), ALUMINIO, (((a+b)/2,) if b-a > 2 and a > 10 else ()))
    # South step of the corner: two upright glazed strips between white blades.
    s = min((f for f in o.frentes(banco) if mira(f, 178, .8)), key=lambda f: abs(f.width-8))
    for a, b in ((.5, 2.5), (3.4, 5.6)):
        cortina(o, s, a, b, 4.5, 10.1, noche, ALUMINIO, .8, 2, .06)
    for a in (2.6, 5.8):
        s.box(blanco, a, a+.5, 4.2, 11.3, 0, 1, o.mid, True)
    # Ribbon wings over an open arcade.
    tonos = ('54504a', '7a2f2c', 'd8d5cb', '3f5a52')
    for ring, largo in ((tramos[1], 28.9), (tramos[3], 27.3)):
        f = o.cara(OESTE, largo, ring)
        W = f.width
        f.wall(blanco, 0, W, 4.2, 9.2, [(.15, W-.15, 4.55, 6.9)], 0, .3)
        f.quad(noche, .15, W-.15, 4.55, 6.9, -.3)
        montantes(o.near, f, ALUMINIO, pasos(.2, W-.2, 1.15), 4.55, 6.9, -.3, .1, .06)
        travesanos(o.near, f, ALUMINIO, (5.3, 6.85), .15, W-.15, -.3, .08, .06)
        rayas(o.near, f, junta, pasos(0, W, 2.9, False), 6.95, 9.2, .02, .04)
        f.wedge(ALUMINIO, 0, W, 4.5, 4.15, 0, .8, .06, o.mid)
        for u in pasos(.4, W-.4, 1.4):
            o.near.face(NEGRO, f.at(u+.03, 4.2, .83), f.at(u-.03, 4.2, .83), f.at(u-.03, 4.57, .02), f.at(u+.03, 4.57, .02))
        for u in pasos(.5, W-.5, 7):
            f.box(gris, u-.25, u+.25, .03, 4.2, -.8, -.3, o.mid, True)
        k = pasos(1, W-1, 6.7)
        for i, (a, b) in enumerate(zip(k, k[1:])):
            vitrina(o, f, a+.2, b-.2, .03, 3, -3.94, 1.55, (('Glass', '39403e'), ('Glass', '4b463c'), ('Glass', '33424a'))[i % 3], NEGRO, ((a+b)/2,))
            panel(o, f, ('Concrete', tonos[(i+round(largo)) % 4]), a+.4, b-.4, 3.1, 3.9, -4, .12)
    # Slotted white block that steps forward.
    f = o.cara(OESTE, 12.3, tramos[2])
    W = f.width
    ranuras = [(1.1, 1.8, 6.2, 11.6), (2.6, 3.3, 6.2, 11.6), *[(7.8+i*.85, 8.22+i*.85, 5, 13.6) for i in range(5)]]
    f.wall(('Concrete', 'ededea'), 0, W, 4.2, 14.6, ranuras, 0, .3)
    for h in ranuras:
        f.quad(noche, *h, -.3)
        travesanos(o.near, f, ALUMINIO, pasos(h[2], h[3], 1.8, False), h[0], h[1], -.3, .06, .06)
    panel(o, f, ('Concrete', '3f4653'), 4.3, 7.2, 8.6, 11.8, 0, .12)
    for u in (.3, 4.2, 8.2, W-.9):
        f.box(('Concrete', 'dededa'), u, u+.6, .03, 4.2, -.9, -.05, o.mid, True)
    vitrina(o, f, .6, W-.6, .03, 3.5, -3.94, 1.6, HUECO, NEGRO, (6,))
    # South end: no capture shows it up close, so the ribbon of the wing goes on.
    for g in [q for q in o.frentes(tramos[4]) if mira(q, OESTE)]:
        hueco = (.5, g.width-.5, 4.55, 6.9)
        g.wall(blanco, 0, g.width, 4.2, 11.4, [hueco] if g.width > 2 else [], 0, .3)
        if g.width > 2:
            g.quad(noche, *hueco, -.3)
            montantes(o.near, g, ALUMINIO, pasos(.55, g.width-.55, 1.15), 4.55, 6.9, -.3, .1, .06)


# Calle 50, south side -------------------------------------------------------
def banco_bandas(ref='w383703897'):
    """Concrete slab building whose street front stacks white bands over dark glass."""
    o = Obra(ref, 'Banco de bandas blancas', .5)
    concreto, claro, blanco, noche = ('Concrete', '8f8c87'), ('Concrete', 'b1aeaa'), ('Concrete', 'e4e5e5'), ('Glass', '27343a')
    barra, alto = ('Metal', '77828a'), 34
    f = o.cara(NORTE)
    W = f.width
    o.cuerpo(None, 5, alto, concreto, (NORTE, OESTE, SUR), 1, '8b8983', ('Concrete', '55534f'))
    o.cuerpo(corte(o.ring, f, 0, W, -60, -3), o.pie, 5, concreto, (NORTE,), 0)
    w = o.cara(OESTE)
    w.quad(claro, 0, w.width-3.4, 5, alto)
    w.quad(('Concrete', '55565a'), w.width-3.4, w.width, 5, alto)
    for g in (w, o.cara(ESTE)):
        renglones(o.near, g, ('Concrete', '7d7a75'), [9.2+4.2*i for i in range(6)], 0, g.width, .02, .05)
        rayas(o.near, g, ('Concrete', '7d7a75'), pasos(0, g.width, 4.8, False), 5, alto, .02, .04)
    # Front: glass corner strip, five bands, blind strip on the west end.
    f.quad(noche, 0, W, 5, alto, -.4)
    for a, b in ((0, .5), (W-1.9, W)):
        f.box(('Concrete', '77757a'), a, b, 4.97, alto+.06, -.4, .25)
    for i in range(5):
        y = 14.6+4.2*i
        f.box(blanco, 3.7, W-1.9, y, min(alto+.04, y+2.75), -.4, .45)
        rayas(o.near, f, ('Concrete', 'bfc1c2'), pasos(3.7, W-1.9, 4.5, False), y, min(alto, y+2.75), .465, .03)
    panel(o, f, ('Concrete', 'f0f1f2'), 4.2, W-2.4, 14.85, 17.1, .45, .1)
    montantes(o.near, f, barra, pasos(.6, W-2, 1.5), 5, alto, -.4, .12, .07)
    travesanos(o.near, f, barra, pasos(5, 14.6, 1.6, False), .5, W-1.9, -.4, .08, .07)
    travesanos(o.near, f, barra, pasos(14.6, alto, 1.4, False), .5, 3.7, -.4, .08, .07)
    travesanos(o.mid, f, blanco, [9.2], .5, W-1.9, -.4, .2, .3)
    # Rear: no capture shows it, so the plain concrete of the sides goes on.
    r = o.cara(SUR)
    r.quad(concreto, 0, r.width, 5, alto)
    renglones(o.near, r, ('Concrete', '7d7a75'), [9.2+4.2*i for i in range(6)], 0, r.width, .02, .05)
    # Curved canopy over a dark recessed entrance.
    arco = [(2+(W-4)*i/10, .5+1.75*sin(pi*i/10)) for i in range(11)]
    losa(o.mid, f, blanco, [(2, 0), *arco, (W-2, 0)], 4.45, 4.8)
    f.box(('Concrete', 'a39e95'), 0, W, o.pie, .02, -3, 0)
    f.quad(('Concrete', '3c3a38'), 0, W, .02, 5, -2.98)
    vitrina(o, f, 5, 14.5, .02, 3.6, -2.9, 1.6, HUECO, MARCO, (8.2, 12.9))
    for u in (.3, 4, 15.2, W-.9):
        f.box(('Concrete', '5b5955'), u, u+.6, .02, 5, -.9, -.1, o.mid, True)
    gradas(o, f, 9.5, 15, 3, 0)
    f.box(('Concrete', 'a39e95'), .8, 9.2, o.pie, -.02, 0, 1.35, o.mid)
    baranda(o.near, f, ALUMINIO, [(1, 1.25), (9, 1.25)], 0, .95, .8)
    o.remate(f, alto-1, (7, 12, -9, -13, 2.6))


def pollo_rojo(ref='w383703895'):
    """Fast food front: red portal on the left, grey glazing on the right."""
    o = Obra(ref, 'Local del portal rojo', .55)
    rojo, gris, alto = ('Concrete', 'a8222a'), ('Concrete', 'b4b7b8'), 10.2
    f = o.cara(NORTE)
    W = f.width
    o.cuerpo(None, o.pie, alto, ('Concrete', '9da0a1'), (NORTE,), .9, '85837d')
    f.wall(gris, 0, W, o.pie, alto, [(1, 3.5, 0, 3.6), (5, 8, 5.9, 9.3), (4.9, 8.6, o.pie+.1, .9)], 0, .5)
    f.quad(HUECO, 1, 3.5, 0, 3.6, -.5)
    f.quad(('Glass', '55666b'), 5, 8, 5.9, 9.3, -.5)
    f.quad(('Concrete', '2b2b2a'), 4.9, 8.6, o.pie+.1, .9, -.5)
    montantes(o.near, f, NEGRO, (5.04, 6, 7, 7.96), 5.9, 9.3, -.5, .08, .07)
    travesanos(o.near, f, NEGRO, (5.94, 8, 9.26), 5, 8, -.5, .07, .07)
    montantes(o.near, f, NEGRO, (1.05, 2.25, 3.45), 0, 2.6, -.5, .08, .08)
    travesanos(o.near, f, NEGRO, (2.6,), 1, 3.5, -.5, .07, .1)
    # Red portal and its blank face panel.
    for u in (0, 3.5):
        f.box(rojo, u, u+1, o.pie, 4.2, 0, .6)
    f.box(rojo, 0, 4.5, 4.2, alto-.1, 0, .6)
    f.box(rojo, 1, 3.5, 3.6, 4.2, 0, .6)
    panel(o, f, ('Concrete', 'd0303a'), .8, 4.1, 4.7, 9.6, .6, .1)
    f.quad(('Concrete', 'ecd9d2'), 1.5, 3.4, 5.4, 9, .73, o.mid)
    for u in (.35, 4):
        f.box(('Metal', 'e6ddc8'), u, u+.2, 2.9, 3.3, .6, .78, o.near)
    panel(o, f, ('Concrete', 'eeeceb'), 4.7, 8.1, 4.75, 5.7, 0, .25)
    renglones(o.near, f, rojo, (4.95, 5.2, 5.45), 4.8, 8, .28, .07)
    panel(o, f, ('Concrete', 'e9cfcb'), 4.9, 8.1, 1.3, 4.5, 0, .1)
    # Wavy metal edge next to the black neighbour.
    olas = [(8.55+.5*sin(pi*(y-.3)/5.2), y) for y in pasos(o.pie, alto+.2, 1)]
    for (a, p), (b, q) in zip(olas, olas[1:]):
        o.mid.face(ALUMINIO, f.at(a+.28, p, .45), f.at(a, p, .45), f.at(b, q, .45), f.at(b+.28, q, .45))
        o.mid.face(('Metal', '7c8285'), f.at(a, p, .45), f.at(a, p, 0), f.at(b, q, 0), f.at(b, q, .45))
        o.near.face(('Metal', '7c8285'), f.at(a+.28, p, 0), f.at(a+.28, p, .45), f.at(b+.28, q, .45), f.at(b+.28, q, 0))
    f.box(('Concrete', 'bdb8ad'), -.05, 4.55, o.pie, -.01, 0, 1.6, o.mid)
    gradas(o, f, .6, 3.9, 2, 1.6)
    # Canopy of the drive lane on the east side.
    e = o.cara(ESTE)
    e.box(gris, e.width-7, e.width-.5, 3.2, 3.55, 0, 2.3, o.mid, True)


def caja_negra(ref='w383703894'):
    """Black box with two offset concrete frames around its glazing."""
    o = Obra(ref, 'Caja negra de marcos grises', .6)
    negro, marco, alto = ('Concrete', '2c2b2d'), ('Concrete', '9ba0a2'), 11.4
    f = o.cara(NORTE)
    W = f.width
    o.cuerpo(None, o.pie, alto, negro, (NORTE,), .9, '7d7b76')
    huecos = [(2.9, 6, 5.3, 9.1), (3.5, 6.2, 0, 4.2)]
    f.wall(negro, 0, W, o.pie, alto, huecos, 0, .4)
    for a, b, lo, hi in huecos:
        f.quad(('Glass', '3c484b'), a, b, lo, hi, -.4)
        montantes(o.near, f, NEGRO, [a+.04, (a+b)/2, b-.04], lo, hi, -.4, .08, .07)
        travesanos(o.near, f, NEGRO, pasos(lo, hi, 1.35, False), a, b, -.4, .07, .06)
    # Upper frame: lintel, right jamb and sill. Lower frame: lintel and right jamb.
    for a, b, lo, hi in ((2.5, 6.8, 9.1, 9.75), (6, 6.8, 5.3, 9.1), (2.5, 6.8, 4.85, 5.3), (6.2, 6.8, o.pie, 4.85), (3.2, 6.2, 4.2, 4.5)):
        f.box(marco, a, b, lo, hi, 0, .55)
    panel(o, f, ('Concrete', '7c2a26'), 1.6, 7, 10.2, 10.95, 0, .08)
    renglones(o.near, f, ('Concrete', '3d3c3e'), pasos(o.pie, alto, 1.4, False), 0, 2.4, .02, .03)
    f.box(('Concrete', 'aba79e'), 1.8, W, o.pie, -.01, 0, 1.3, o.mid)
    gradas(o, f, 3, 6.6, 2, 1.3)
    baranda(o.near, f, ALUMINIO, [(1.9, .1), (1.9, 1.25), (3, 1.25)], 0, .95, .5)


for modelar in (torre_arco, casa_ocre, hotel_ajedrez, edificio_lavanda, torre_balcones,
                local_garaje, local_bar, local_vitrinas, local_letrero, local_cortina,
                banco_lamas, torre_banco, plaza_tecnica, esquina_aletas, plaza_caja_gris, plaza_larga,
                banco_bandas, pollo_rojo, caja_negra):
    modelar()
scene.build('street fronts and high-rises', 150000, 8000, 0)
