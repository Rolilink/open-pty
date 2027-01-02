# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio · the twelve buildings on the north side of Avenida Samuel Lewis, from Floristería to Notaría Cuarta.

Mapped: positions, outlines and names from OpenStreetMap. Ground level comes from the shared terrain.
Measured on open street panoramas whose poses, tilt and heights were solved together on building corners:
roof heights (Torre Banco Aliado 126 m, error 4 m, with its recesses starting at 40.6, error 1.6, and its leaning
crown at 106.6; Tesoros de Panamá 32.9, error 1.5; Plaza 54 23.5 with its canopy at 29.6, error 1.1; Plaza Obarrio
20.3, error 1; the pale block behind Cable & Wireless 20, error 1.6; Cable & Wireless 15 with its billboard at 21.1,
error 0.9; Plaza Isora 11.9, Edificio gris 9.4, Joyería Mercurio 9.1, Tempo Design 8.6, all about 0.9), storeys
counted row by row, storey pitch, window and bay columns, the folded glass of Plaza 54 and Plaza Obarrio, the ladder
strips, recesses and leaning crown of the tower, both street sides of Tesoros de Panamá and its open balconies.
Estimated: depths of reveals, slabs and balconies, glass colours, what parked cars hide at the foot of the shops,
the lower rear part of the pale block, Floristería (6, error 1) and Notaría Cuarta (7.4, error 1).
Set back from the mapped edge because the photos show it: the block of Tesoros de Panamá behind its one-storey
terrace, that terrace itself (4.7 m, error 0.9), its rear wing on Calle 54 (4.5 m, error 1.2), the front of
Cable & Wireless (2.3 m, error 0.6), the glass of Plaza Obarrio, and the tower shaft behind its forecourt.
Drawn inside smaller mapped outlines: Floristería, and Notaría Cuarta, whose front runs on over the next lot.
Plain because no photo shows them: all rear faces, both sides of Tempo Design towards the rear and the drive,
the west side of Plaza Obarrio, the north side of Tesoros de Panamá, of the tower and of Edificio gris, and the
sides of Notaría Cuarta. The billboard on Cable & Wireless is a blank panel.
No names, signs or marks are modelled; sign panels are blank.
"""
from math import cos, dist, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Polygon, constrained_delaunay_triangles, get_parts

from street_fronts import Front, shade
from street_kit import Scene, polygons

scene = Scene(__file__, 1604)

ROOF, SOFFIT, PAVE = ('Concrete', 'a5a29a'), ('Concrete', '9a958c'), ('Concrete', 'a9a59b')
STONE, WHITE, CREAM = ('Concrete', 'd9d3c6'), ('Concrete', 'eceae4'), ('Concrete', 'e6dcc2')
DARK, NIGHT = ('Glass', '2c353b'), ('Glass', '1f262a')
STEEL, LINE, BLACK = ('Metal', 'c9cdcc'), ('Metal', '8f989b'), ('Metal', '2b2e30')


def area(ring):
    return sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(ring, ring[1:]+ring[:1]))


def crece(ring, r):
    """Mitred offset of a ring in (u, d), outwards for r > 0, corner by corner."""
    k, out = 1 if area(ring) > 0 else -1, []
    for a, b, c in zip(ring[-1:]+ring[:-1], ring, ring[1:]+ring[:1]):
        (ax, ay), (bx, by) = [((q[1]-p[1])/dist(p, q)*k, (p[0]-q[0])/dist(p, q)*k) for p, q in ((a, b), (b, c))]
        s = r/(1+ax*bx+ay*by)
        out.append((b[0]+(ax+bx)*s, b[1]+(ay+by)*s))
    return out


class Torre:
    """One lot with its local frame and the three distance parts.

    u runs along the front from left to right as seen from the avenue, d into the lot, y over the sidewalk
    at the middle of the front. Rings start at the left front corner and turn right."""
    def __init__(self, ref, name, i, j):
        foot = scene.data[ref]['points'][:-1]
        p, q = foot[i], foot[j]
        self.w = dist(p, q)
        e = (q[0]-p[0])/self.w, (q[1]-p[1])/self.w
        self.m = lambda u, d: (p[0]+e[0]*u+e[1]*d, p[1]+e[1]*u-e[0]*d)
        self.ring = [((x-p[0])*e[0]+(z-p[1])*e[1], (x-p[0])*e[1]-(z-p[1])*e[0]) for x, z in foot]
        if area(self.ring) < 0:
            self.ring.reverse()
        k = min(range(len(foot)), key=lambda k: dist(self.ring[k], (0, 0)))
        self.ring = self.ring[k:]+self.ring[:k]
        self.far = scene.part('Edificios', f'{name} · {ref}')
        self.mid = scene.part('Ritmo de fachadas', f'Mid {name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near {name} · {ref}')
        self.floor = scene.walk_y(*self.m(self.w/2, 0))
        self.b = min(scene.ground(*r) for r in foot)-.3-self.floor
        scene.counts['edificios'] += 1

    def vista(self, a, b):
        """Face from its left to its right end as seen from outside, both in (u, d)."""
        return Lado(self, self.m(*a), self.m(*b))

    def caras(self, ring, skip=()):
        for k, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
            if k not in skip:
                yield k, self.vista(a, b)

    def cuerpo(self, color, ring, y0, y1, skip=(), part=None):
        """Plain walls over the edges of a ring, except the composed ones."""
        for _, f in self.caras(ring, skip):
            f.quad(color, 0, f.width, y0, y1, 0, part)

    def plano(self, color, pts, y, up=True, part=None, hole=None):
        """Horizontal polygon at one height."""
        shape = Polygon(pts, [hole] if hole else None).buffer(0)
        for poly in polygons(shape):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                c = list(tri.exterior.coords)[:3]
                if abs(area(c)) < .004:
                    continue
                if (area(c) > 0) == up:
                    c.reverse()
                (part or self.far).face(color, *[(*self.m(*p), self.floor+y) for p in c])

    def bloque(self, color, ring, y0, y1, top=None, part=None, foot=False, skip=()):
        """Closed block over a ring."""
        self.cuerpo(color, ring, y0, y1, skip, part)
        self.plano(top or color, ring, y1, True, part)
        if foot:
            self.plano(color, ring, y0, False, part)

    def pretil(self, color, ring, y, h=.9, thick=.2, part=None):
        """Parapet on a closed ring, with cap and inner face."""
        inner = crece(ring, -thick)
        self.cuerpo(color, ring, y, y+h, (), part)
        self.plano(color, ring, y+h, True, part or self.mid, inner)
        for a, b in zip(inner, inner[1:]+inner[:1]):
            self.vista(b, a).quad(color, 0, dist(a, b), y, y+h, 0, self.near)

    def talud(self, color, lo, hi, y0, y1, part=None):
        """Walls between two rings with the same corners at different heights."""
        n = len(lo)
        for k in range(n):
            a, b, c, d = lo[k], lo[(k+1) % n], hi[(k+1) % n], hi[k]
            (part or self.far).face(color, *[(*self.m(*p), self.floor+y) for p, y in ((b, y0), (a, y0), (d, y1), (c, y1))])

    def cara(self, color, pts, part=None):
        """Any face from (u, d, y) points, clockwise as seen from outside."""
        (part or self.far).face(color, *[(*self.m(u, d), self.floor+y) for u, d, y in pts])

    def poste(self, color, u, d, y0, y1, r, sides=8, part=None):
        p = self.m(u, d)
        (part or self.far).post(color, p, p, self.floor+y0, self.floor+y1, r, r, sides, False)

    def viga(self, color, a, b, r=.05, sides=4, part=None):
        """Bar between two (u, d, y) points."""
        (part or self.near).tube(color, [(*self.m(u, d), self.floor+y) for u, d, y in (a, b)], r, sides)

    def solado(self, color, ring, lift=0):
        """Floor of an open ground storey or forecourt, on the sidewalk level."""
        scene.sheet(self.mid, color, Polygon([self.m(*p) for p in ring]), scene.walk_y, offset=lift)


class Lado(Front):
    """Straight face from a left to a right corner as seen from outside."""
    def __init__(self, t, left, right):
        super().__init__(t.far, t.near, right, left, t.floor)
        self.t, self.mid = t, t.mid

    def caja(self, color, u0, u1, y0, y1, d0, d1, part=None):
        self.box(color, u0, u1, y0, y1, d0, d1, part or self.mid, True)


def cortina(f, u0, u1, y0, y1, glass, rows=(), step=1.15, d=0, bar=STEEL, tint=.3, fine=LINE, thick=.07):
    """Curtain wall: glass far away, storey lines in the middle distance, uprights and uneven panes near."""
    f.quad(glass, u0, u1, y0, y1, d)
    for y in rows:
        f.quad(bar, u0, u1, y-thick/2, y+thick/2, d+.07, f.mid)
    n = max(1, round((u1-u0)/step))
    for i in range(1, n):
        u = u0+(u1-u0)*i/n
        f.quad(fine, u-.02, u+.02, y0, y1, d+.055, f.near)
    ys = [y0, *[y for y in rows if y0 < y < y1], y1]
    for a, b in zip(ys, ys[1:]):
        for i in range(n):
            if scene.rng.random() < tint:
                f.quad((glass[0], shade(glass[1], scene.rng.choice((.84, .92, 1.1, 1.2)))),
                       u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n, a, b, d+.025, f.near)


def vidriera(f, u0, u1, y0, y1, d=0, glass=NIGHT, step=1.4, rows=(2.3,), frame=STEEL, part=None, bar=.07):
    """Shop glazing: one pane plane, uprights and transoms, some lighter panes."""
    f.quad(glass, u0, u1, y0, y1, d, part or f.part)
    n = max(1, round((u1-u0)/step))
    for i in range(n+1):
        u = u0+(u1-u0-bar)*i/n
        f.box(frame, u, u+bar, y0, y1, d, d+.08, f.near)
    for r in (*rows, y1-y0-bar):
        f.box(frame, u0, u1, y0+r, y0+r+bar, d, d+.07, f.near)
    for i in range(n):
        if scene.rng.random() < .5:
            f.quad((glass[0], shade(glass[1], scene.rng.choice((1.25, 1.5, 1.8)))), u0+(u1-u0)*i/n+.09,
                   u0+(u1-u0)*(i+1)/n-.03, y0+.1, y1-.1, d+.02, f.near)


def ventanas(f, color, holes, y0, y1, u0=0, u1=None, r=.2, glass=NIGHT, frame=LINE, cols=2, rows=1, sill=None):
    """Plain wall with real openings; the glass stays visible far away."""
    f.wall(color, u0, f.width if u1 is None else u1, y0, y1, holes, reveal=r)
    for h in holes:
        f.window(*h[:4], reveal=r, glass=glass, frame=frame, cols=h[4] if len(h) > 4 else cols, rows=rows, sill=sill)


def franja(f, u0, u1, y0, y1, glass, n=2, d=.07, part=None):
    """Dark window flush on a far wall, for upper storeys seen from below."""
    f.quad(glass, u0, u1, y0, y1, d, part or f.mid)
    for i in range(n+1):
        u = u0+(u1-u0-.05)*i/n
        f.quad(STEEL, u, u+.05, y0, y1, d+.03, f.near)


def letrero(f, color, u0, u1, y0, y1, d=0, thick=.12):
    """Blank sign panel in its real colour."""
    f.caja(color, u0, u1, y0, y1, d, d+thick)


def plaza54():
    """Folded blue and green mirror glass over a recessed stone base, two stone spines and an inverted roof canopy."""
    t = Torre('w382493721', 'Plaza 54', 1, 2)
    blue, green, dark, sash = ('Glass', '3a9ad2'), ('Glass', '2f7f84'), ('Glass', '23414c'), ('Metal', '33464f')
    steps = [p for k in range(4) for p in ((19.4+1.45*k, 1.78*(k+1)), (20.85+1.45*k, 1.78*(k+1)))]
    body = [(0, .35), (19.4, .35), *steps, (25.2, 28.3), (0, 28.3)]
    low, high, roof = 8, 23.5, 22.9
    rows = [12.05, 13.1, 15.55, 16.6, 19.05, 20.1, 22.5]
    last = len(body)-1
    for k, f in t.caras(body, (last, last-1)):
        if k == 0:
            cortina(f, 0, 7.2, 8.3, high, blue, rows, 1.45, 0, sash, .2)
            f.box(STONE, 0, 7.2, 7.3, 8.3, 0, .3)
            f.quad(dark, 7.2, 17, 7.3, high)
            cortina(f, 17, f.width, low, high, blue, rows, 1.2, 0, sash, .2)
            f.quad(STONE, 17, f.width, 7.3, low)
        else:
            cortina(f, 0, f.width, low, high, blue if k % 2 == 0 else green, rows, 1.5, 0, sash, .2)
            f.quad(STONE, 0, f.width, 7.3, low)
    west, rear = t.vista((0, 28.3), (0, .35)), t.vista((25.2, 28.3), (0, 28.3))
    west.quad(WHITE, 0, west.width, t.b, high)
    letrero(west, ('Concrete', 'd5d8d6'), 12.5, 26.5, 12.5, 20.5)
    rear.quad(STONE, 0, rear.width, t.b, high)
    t.plano(ROOF, body, roof)
    inner = crece(body, -.2)
    t.plano(STEEL, body, high, True, t.mid, inner)
    for a, b in zip(inner, inner[1:]+inner[:1]):
        t.vista(b, a).quad(STONE, 0, dist(a, b), roof, high, 0, t.near)

    # Bay of dark glass between the spines, its cut corners catching the light.
    bay = [(9.7, .35), (10.4, -.15), (13.9, -.15), (14.6, .35)]
    for k, (a, b) in enumerate(zip(bay, bay[1:])):
        f = t.vista(a, b)
        cortina(f, 0, f.width, 6.2, 23.2, ('Glass', '8fb0bb') if k == 2 else dark, [9.6, *rows], 1.17, 0, sash, .15)
    for y, up in ((6.2, False), (23.2, True)):
        t.plano(STONE, bay, y, up)
    pane = ('Glass', '3d9dd0')
    for u0, u1, drop in ((7.2, 9.7, 0), (14.6, 17, .3)):
        ring = [(u0, 0), (u1, 0), (u1, 3), (u0, 3)]
        f = t.vista(ring[0], ring[1])
        w, holes = u1-u0, []
        for y in (8.95, 12.45, 15.95, 19.45):
            holes.append((w*.28, w*.84, y-drop, y+1.9-drop))
        for r in range(3):
            holes += [(w*.3+k*.95, w*.3+k*.95+.42, 23.5+r-drop, 23.98+r-drop) for k in range(2)]
        f.wall(STONE, 0, w, 7, 26.9-drop, holes, reveal=.25)
        for h in holes:
            big = h[3]-h[2] > 1
            f.window(*h, reveal=.25, glass=pane if big else NIGHT, frame=sash if big else None, cols=1)
            if big and scene.rng.random() < .4:
                f.quad(sash, h[0], h[1], h[2]+.6, h[2]+.65, -.2, t.near)
        for y in (11.6, 15.1, 18.6, 22.1, 23.2, 25.9):
            f.quad(('Concrete', 'b9b1a2'), 0, w, y-drop, y+.03-drop, .015, t.near)
        t.cuerpo(STONE, ring, 7, 26.9-drop, (0,))
        t.plano(STONE, ring, 26.9-drop)
        t.plano(STONE, ring, 7, False)

    # Pale box behind the spines and the roof canopy, a flat pyramid standing on its point.
    box = [(7.5, 1.1), (16.7, 1.1), (16.7, 8.6), (7.5, 8.6)]
    t.cuerpo(('Concrete', 'd6cfbe'), box, roof, 27)
    lip = [(6, -1.2), (19, -1.2), (19, 10.2), (6, 10.2)]
    t.talud(('Concrete', 'cfc5ae'), box, lip, 27, 29.3)
    t.cuerpo(('Concrete', 'bfb59f'), lip, 29.3, 29.62)
    t.plano(ROOF, lip, 29.62)
    for u in (11.2, 14.1):
        t.viga(BLACK, (u, .9, 24.9), (u+.25, .2, 26.9), .05, 4)

    # Recessed base with its own floor: glazing in the shade, a dark stone bay, the entrance canopy.
    shade_, trim = ('Concrete', '77756d'), ('Metal', '565c5b')
    base = [(0, 3.4), (18.2, 3.4), (24.8, 10.2), (24.8, 28.3), (0, 28.3)]
    t.solado(PAVE, [(0, 0), (19.4, 0), (25.2, 7.1), (25.2, 28.3), (24.8, 28.3), (24.8, 10.2), (18.2, 3.4), (0, 3.4)], .02)
    t.plano(STONE, body, 7.3, False)
    for k, f in t.caras(base, (2, 3, 4)):
        f.quad(shade_, 0, f.width, t.b, 7.3)
    f = t.vista(base[0], base[1])
    vidriera(f, .9, 6.5, .1, 4.1, .08, ('Glass', '4a4238'), 1.4, (3.45,), ('Metal', '5d5a52'))
    f.caja(BLACK, .9, 6.5, 3.6, 4.05, .1, .2)
    vidriera(f, 6.9, 9.2, .1, 4.1, .08, NIGHT, 1.15, (2.5,), trim)
    f.caja(('Concrete', '62615a'), 9.5, 14.2, t.b, 5, 0, .5)
    f.quad(NIGHT, 9.9, 13.8, 1.2, 4.6, .56, t.mid)
    f.caja(('Concrete', '8b887e'), 14.2, 14.9, t.b, 7.3, 0, .7)
    vidriera(f, 15.1, 18.1, .1, 4.3, .08, NIGHT, 1, (2.4,), trim)
    t.bloque(('Concrete', '4a4b4a'), [(-.06, .1), (.8, .1), (.8, .9), (-.06, .9)], t.b, 7.3)
    canopy = [(6.9, -3), (15.6, -3), (17.6, -1.1), (17.6, 3.55), (6.9, 3.55)]
    t.bloque(('Concrete', 'b9b6ad'), canopy, 4.95, 6, ('Concrete', '4d4c48'), None, True)
    for k, f in t.caras(canopy, (3, 4)):
        f.quad(('Metal', 'a8aaa4'), 0, f.width, 5.85, 5.99, .05, t.mid)
        f.quad(('Metal', '85867f'), 0, f.width, 4.97, 5.05, .05, t.near)
    f = t.vista(base[1], base[2])
    vidriera(f, .5, f.width-.2, .2, 4.2, .08, NIGHT, 1.25, (2.4,), trim)
    f.caja(BLACK, .5, f.width-.2, 2.45, 2.7, .1, .2)
    vidriera(f, .5, f.width-.2, 4.55, 6.3, .08, DARK, 1.25, (.9,), trim)
    # Calle 54: frosted two-row corner glazing, then a stone wall with one deep dark opening.
    side = t.vista(base[2], base[3])
    frost = ('Glass', '93a59c')
    holes = [(.1, 4, 1.2, 4), (.1, 4, 4.55, 6.3), (8, 12.6, .2, 4.9)]
    side.wall(STONE, 0, side.width, t.b, 7.3, holes, reveal=.9)
    side.quad(NIGHT, 8, 12.6, .2, 4.9, -.9)
    for a, b, y0, y1 in holes[:2]:
        vidriera(side, a, b, y0, y1, -.15, frost, 1.3, ((y1-y0)*.5,), trim)
    side.caja(('Concrete', 'dcdad2'), 8.2, 11, 2.4, 3.5, -.85, -.5)


def plazaobarrio():
    """Three storeys of folded blue mirror glass between granite bands, over a shop base on round columns."""
    t = Torre('w382493726', 'Plaza Obarrio', 0, 1)
    blue, granite = ('Glass', '3e7ca6'), ('Concrete', '83827f')
    F, C, O = 2, 3.8, 2.9
    front = [(.3, O), (3.3, O), (4.2, F), (12.9, F), (14.3, C), (29.8, C), (31, F), (40.3, F), (41.6, O),
             (47.1, O), (49, 5), (49, 13.4), (47.6, 14.8), (47.6, 26), (49, 27.4), (49, 37), (47.6, 38.4), (47.6, 46.4)]
    back = [(21.7, 46.4), (21.7, 33.6), (12.6, 33.6), (12.6, 25.3), (.3, 25.3)]
    ring, n = front+back, len(front)
    for k, f in t.caras(ring):
        if k < n-1:
            tone = {1: '6fa9cf', 3: '28495c', 5: '28536d', 7: '74aed2', 9: '6fa9cf'}.get(k, '3a7690' if k in (2, 8) else blue[1])
            cortina(f, 0, f.width, 8, 18.3, ('Glass', tone), (), 1.4, 0, STEEL, .16, ('Metal', '9db4bd'))
            for y in (11.45, 14.8):
                f.quad(STEEL, 0, f.width, y-.1, y+.1, .07, t.mid)
                f.quad(LINE, 0, f.width, y-.015, y+.015, .085, t.near)
        else:
            f.quad(CREAM if k < len(ring)-1 else ('Concrete', 'c9bda3'), 0, f.width, t.b, 20.3)

    def banda(out0, out1, y0, y1, edge):
        """Granite band with silver edges round the folded front; it may lean outwards."""
        lo, hi = crece(ring, out0), crece(ring, out1)
        for k in range(n-1):
            a, b, c, d = lo[k], lo[k+1], hi[k+1], hi[k]
            mix = lambda p, q, s: (p[0]+(q[0]-p[0])*s, p[1]+(q[1]-p[1])*s, y0+(y1-y0)*s)
            s0, s1 = edge/(y1-y0), 1-edge/(y1-y0)
            for col, q0, q1 in ((STEEL, 0, s0), (granite, s0, s1), (STEEL, s1, 1)):
                t.cara(col, [mix(b, c, q0), mix(a, d, q0), mix(a, d, q1), mix(b, c, q1)])
            t.cara(STEEL, [(*a, y0), (*b, y0), (*ring[k+1], y0), (*ring[k], y0)][::-1], t.mid)
            t.cara(STEEL, [(*d, y1), (*ring[k], y1), (*ring[k+1], y1), (*c, y1)], t.mid)
    banda(.25, .25, 7, 8, .16)
    banda(.3, .75, 18.3, 20.3, .24)
    t.plano(ROOF, ring, 19.3)
    inner = crece(ring, -.15)
    for a, b in zip(inner, inner[1:]+inner[:1]):
        t.vista(b, a).quad(ROOF, 0, dist(a, b), 19.3, 20.3, 0, t.near)
    for u, d, h in ((28, 12, 3), (28.9, 12.4, 2.2), (35, 15, 3.4), (30.5, 13, 1.6)):     # roof masts
        t.poste(STEEL, u, d, 19.3, 19.3+h+1, .05, 5, t.near)

    # Base: floor, soffit, round columns, shop glazing with sign panels and upper glazing.
    S, frame, pale = 5.8, ('Concrete', '9b968b'), ('Concrete', 'e9e7e0')
    shop = [(.3, S), (45.4, S), (45.4, 46.4), (.3, 46.4)]
    t.solado(PAVE, [(0, 0), (49.7, 0), (49.5, 46.4), (45.4, 46.4), (45.4, S), (0, S)], .02)
    t.plano(('Concrete', 'c4b8a4'), [*crece(ring, .25)[:n], *back], 7, False)
    f = t.vista(shop[0], shop[1])
    f.quad(frame, 0, 28.5, t.b, 7)
    f.quad(('Concrete', '4f5150'), 28.5, f.width, t.b, 7)
    side = t.vista(shop[1], shop[2])
    side.quad(('Concrete', '4f5150'), 0, side.width, t.b, 7)
    bays = (.1, 4, 8.3, 12.6, 16.6, 20.4, 24.2, 28.3, 32.4, 36.5, 40.9, 45.1)
    # lower glass, sign panel, upper glass per bay; None is a dark band
    kinds = (('white', None, 'white'), ('white', None, DARK), (NIGHT, 'd98aa6', 'white'), ('white', None, 'a8483a'),
             (NIGHT, None, DARK), (NIGHT, None, DARK), (NIGHT, None, NIGHT), (NIGHT, '33383a', NIGHT),
             (DARK, None, DARK), (DARK, None, 'white'), (NIGHT, '2d5f7d', DARK))
    for (a, b), (lo, sign, hi) in zip(zip(bays, bays[1:]), kinds):
        y = .1+.45*(a+b)/2/45
        vidriera(f, a+.25, b-.2, y, 3.45, .08, DARK if lo == 'white' else lo, 1.35, (2.35,))
        if lo == 'white':                                        # blinds or whitewashed panes
            f.quad(pale, a+.4, b-.35, y+.12, 3.3, .13, t.mid)
        vidriera(f, a+.25, b-.2, 4.5, 6.85, .08, NIGHT if isinstance(hi, str) else hi, 1.35, (1.2,))
        if isinstance(hi, str):
            f.quad(('Concrete', 'cfcdc4' if hi == 'white' else hi), a+.4, b-.35, 4.65, 6.7, .18, t.mid)
        f.caja(('Concrete', sign or '55554f'), a+.1, b-.05, 3.5, 4.4, 0, .3 if sign else .12)
    for a in range(0, 40, 8):
        vidriera(side, a+1, a+7.5, .7, 3.5, .08, NIGHT, 1.5, (2.3,))
        vidriera(side, a+1, a+7.5, 4.5, 6.8, .08, DARK, 1.5, (1,))
    post = ('Metal', 'a9a497')
    for u, d in ((4.4, 3), (9, 3), (13.9, 4.4), (17.9, 4.6), (22.2, 4.6), (26.8, 4.6), (30.7, 3.6), (35.9, 3), (40.6, 3),
                 (46.2, 4.4), (48.1, 13), (46.9, 20), (48.1, 28), (48.1, 36), (46.9, 43)):
        t.poste(post, u, d, t.b, 7, .17, 10)
    canopy = [(18.7, .9), (26.4, .9), (28, 2.6), (28, S+.15), (17.1, S+.15), (17.1, 2.6)]
    cap = ('Concrete', 'b9b7ae')
    t.bloque(cap, canopy, 3.7, 4.7, ROOF, None, True)
    for k, f in t.caras(canopy, (3,)):
        for y0, y1 in ((3.72, 3.86), (4.54, 4.68)):
            f.quad(STEEL, 0, f.width, y0, y1, .05, t.mid)
    for u, d in ((18.5, 1.4), (20.5, 1.4), (22.4, 1.4), (24.1, 1.4), (26.7, 1.7), (17.5, 2.9), (27.6, 2.9)):
        t.poste(post, u, d, t.b, 3.7, .1, 6, t.mid)


def hoja(f, color, pts, hacia, part=None):
    """Any flat face from (u, y, d) points of a front, turned to the side `hacia` points to."""
    a, b, c = pts[0], pts[1], pts[2]
    p, q = [[v[i]-a[i] for i in range(3)] for v in (b, c)]
    n = p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]
    if sum(x*y for x, y in zip(n, hacia)) > 0:
        pts = pts[::-1]
    (part or f.part).face(color, *[f.at(*v) for v in pts])


def aliado():
    """Bank tower of about 40 storeys: mirror recesses between navy ladder strips, a leaning crown, black glass base."""
    t = Torre('w382499499', 'Torre Banco Aliado', 2, 1)
    mirror, pale, slate = ('Glass', '45739a'), ('Glass', '7ea3ba'), ('Glass', '5b87a6')
    navy, high, rung = ('Glass', '1b2f52'), ('Concrete', '2c4062'), ('Metal', 'a9b9c8')   # matt: leaning glass glares white
    borde = ('Concrete', '8fb0c4')
    pitch = 3.14
    floors = [6.1+pitch*k for k in range(1, 38)]
    step, cut, top, valley = floors[10], floors[31], 126, 124.2
    U0, U1, D0, D1 = .7, 22.7, 10.3, 38.7
    inset, slot, out = 3, 1.85, (0, 0, 1)
    lean = lambda y: max(0, y-cut)*inset/(top-cut)               # all four faces lean in above the cut
    deep = lean(valley)
    shaft = [(U0, D0), (U1, D0), (U1, D1), (U0, D1)]

    def lineas(f, u0, u1, y0, y1, d=.06, uprights=1.4):
        """Pale double transom at every storey."""
        for y in floors:
            if y0 < y < y1:
                f.quad(STEEL, u0, u1, y-.02, y+.08, d, t.mid)
                f.quad(STEEL, u0, u1, y+.3, y+.38, d, t.near)
        m = round((u1-u0)/uprights)
        for i in range(1, m):
            f.quad(LINE, u0+(u1-u0)*i/m-.02, u0+(u1-u0)*i/m+.02, y0, y1, d-.02, t.near)

    def escalera(f, a, b, sun):
        """West or east face above the step: pale corner strips, ladder strips, and a mirror set back behind them.
        a and b are the ladder widths with their strips; sun is the colour of the return that faces south."""
        w, m, s = f.width, f.width/2, 1.2
        for edge, sg, x in ((a, 1, lambda u: u), (w-b, -1, lambda u: w-u)):
            e = a if sg > 0 else b
            strip, side = sorted((x(0), x(s))), sorted((x(s), x(e)))
            ridge = top-(top-valley)*s/(m-inset)                 # roof edge where the strip ends
            f.quad(pale, *strip, step, cut)
            f.quad(navy, *side, step, cut)
            hoja(f, high, [(x(s), cut, 0), (x(inset+s), ridge, -lean(ridge)), (m, valley, -deep), (x(e), cut, 0)], out)
            hoja(f, borde, [(x(0), cut, 0), (x(inset), top, -inset), (x(inset+s), ridge, -lean(ridge)), (x(s), cut, 0)], out)
            for y in floors:
                for z, h, part in ((y, .14, t.mid), (y+.3, .12, t.near)):
                    if step+.5 < z < cut-.4:
                        f.quad(rung, *side, z, z+h, .05, part)
                    elif cut-.4 <= z < valley-.5:
                        ends = [(x((lean(q)+s) if outer else e+(m-e)*max(0, q-cut)/(valley-cut)), q, .06-lean(q))
                                for outer, q in ((1, z), (1, z+h), (0, z+h), (0, z))]
                        hoja(f, rung, ends, out, part)
            # Return between the ladder and the mirror; it closes at the apex.
            tone = sun if (f is west) == (sg > 0) else navy      # north returns face south
            hoja(f, tone, [(edge, step, 0), (edge, cut, 0), (edge, cut, -deep), (edge, step, -deep)], (sg, 0, 0))
            hoja(f, tone, [(edge, cut, 0), (m, valley, -deep), (edge, cut, -deep)], (sg, -1, 0))
            if tone == sun:
                for y in floors[10:31]:
                    for z, h, part in ((y, .16, t.mid), (y+1.05, .05, t.near), (y+2.1, .05, t.near)):
                        hoja(f, ('Concrete', '5f5b53' if h > .1 else shade(sun[1], .8)),
                             [(edge+sg*.03, z, -.02), (edge+sg*.03, z+h, -.02), (edge+sg*.03, z+h, -deep), (edge+sg*.03, z, -deep)], (sg, 0, 0), part)
        f.quad(mirror, a, w-b, step, cut, -deep)
        f.shape(('Glass', '4f7c9f'), [(a, cut), (m, valley), (w-b, cut)], -deep)
        f.quad(STEEL, a, w-b, cut-.08, cut+.08, .06-deep, t.mid)
        for y in floors[10:31]:
            f.quad(('Glass', '5683a8'), a, w-b, y, y+.05, .03-deep, t.near)
        hoja(f, slate, [(a, step, 0), (w-b, step, 0), (w-b, step, -deep), (a, step, -deep)], (0, 1, 0), t.mid)

    west, east = t.vista(shaft[3], shaft[0]), t.vista(shaft[1], shaft[2])
    escalera(west, 6.2, 5.9, ('Concrete', '9a9382'))
    escalera(east, 5.6, 6.2, ('Concrete', 'e2dccb'))
    # Below the step both faces are flush and every storey line runs across.
    flush = t.vista((.2, D1), (.2, D0))
    w = flush.width
    for a, b, c in ((0, 1.2, pale), (1.2, 6.2, navy), (6.2, w-7, mirror), (w-7, w-1.2, navy), (w-1.2, w, pale)):
        flush.quad(c, a, b, 6, step)
    for y in floors[:10]:
        flush.quad(rung, 1.2, w-1.2, y-.02, y+.12, .05, t.mid)
        flush.quad(rung, 1.2, w-1.2, y+.3, y+.42, .05, t.near)
    for a, b, c in ((0, 1.2, pale), (1.2, 5.6, navy), (5.6, 22.2, mirror), (22.2, 27.2, navy), (27.2, 28.4, pale)):
        east.quad(c, a, b, 19, step)
    lineas(east, 0, east.width, 19, step+.5)
    t.plano(slate, [(.2, D0), (U0, D0), (U0, D1), (.2, D1)], step, True, t.mid)
    t.vista((U0, D1), (.2, D1)).quad(slate, 0, U0-.2, 6, step)

    # Avenue front: a slot between two piers, 1.85 m deep, that closes where the leaning face reaches its back.
    south = t.vista(shaft[0], shaft[1])
    w, a, b, end = south.width, 4.1, 15.9, cut+slot/inset*(top-cut)
    south.quad(slate, 0, w, 6, step)
    south.quad(pale, 0, a, step, cut)
    south.quad(slate, b, w, step, cut)
    south.quad(slate, a, b, step, end, -slot)
    for u, sg in ((a, 1), (b, -1)):
        hoja(south, navy, [(u, step, 0), (u, cut, 0), (u, end, -slot), (u, step, -slot)], (sg, 0, 0))
        for y in floors[10:31]:
            hoja(south, rung, [(u+sg*.04, y, -slot*.5), (u+sg*.04, y+.12, -slot*.5), (u+sg*.04, y+.12, -slot), (u+sg*.04, y, -slot)], (sg, 0, 0), t.mid)
    k = inset/(top-cut)*(end-cut)
    for c, pts in ((pale, [(0, cut), (k, end), (a, end), (a, cut)]), (slate, [(b, cut), (b, end), (w-k, end), (w, cut)]),
                   (slate, [(k, end), (inset, top), (w-inset, top), (w-k, end)])):
        hoja(south, c, [(u, y, -lean(y)) for u, y in pts], out)
    hoja(south, slate, [(a, step, 0), (b, step, 0), (b, step, -slot), (a, step, -slot)], (0, 1, 0), t.mid)
    lineas(south, 0, w, 6, step)
    lineas(south, 0, a, step, cut)
    lineas(south, b, w, step, cut)
    lineas(south, a, b, step, end, .06-slot)
    for y in floors[31:]:
        for z, h, part in ((y, .1, t.mid), (y+.3, .08, t.near)):
            for p, q in (((lean(z), a), (b, w-lean(z))) if z < end-.1 else ((lean(z), w-lean(z)),)):
                hoja(south, STEEL, [(p, z, .06-lean(z)), (p, z+h, .06-lean(z+h)), (q, z+h, .06-lean(z+h)), (q, z, .06-lean(z))], out, part)
    # The west pier of the lower volume stands 1 m forward.
    ring = [(.2, D0-1), (a+U0, D0-1), (a+U0, D0), (.2, D0)]
    t.bloque(pale, ring, 5.8, step, ROOF, None, True, (2,))
    f = t.vista(ring[0], ring[1])
    lineas(f, 0, f.width, 5.8, step)
    # North face: no photo shows it, so it stays plain.
    north = t.vista(shaft[2], shaft[3])
    north.quad(slate, 0, north.width, 6, cut)
    hoja(north, slate, [(0, cut, 0), (inset, top, -inset), (north.width-inset, top, -inset), (north.width, cut, 0)], out)
    # Butterfly roof: level along the north and south edges, folded down to a line between the two apexes.
    for f in (south, north):
        d = (D1-D0)/2
        hoja(f, ROOF, [(inset, top, -inset), (f.width-inset, top, -inset), (f.width-deep, valley, -d), (deep, valley, -d)], (0, 1, 0))

    # Lower volume, 2.6 m wider to the east, with a blank concrete side.
    wing, concrete = [(U1, D0), (25.3, D0), (25.3, D1), (U1, D1)], ('Concrete', '6c6e70')
    f = t.vista(wing[0], wing[1])
    f.quad(pale, 0, f.width, 5.2, 19)
    lineas(f, 0, f.width, 5.2, 19)
    t.cuerpo(concrete, wing, t.b, 19, (0, 3))
    t.plano(ROOF, wing, 19)
    t.pretil(concrete, wing, 19, .5)

    # Black glass base. The west side stands back under the shaft; a drive passes through the east end.
    t.solado(PAVE, [(0, 0), (25.6, 0), (25.5, D1), (0, D1)], .02)
    gloom = ('Concrete', '3a3b3a')
    base = [(2.9, D0), (18.8, D0), (18.8, D1), (2.9, D1)]
    f = t.vista((.3, D0), (25.3, D0))
    f.quad(NIGHT, 2.6, 18.5, t.b, 6)
    f.quad(NIGHT, 18.5, 22.4, 5.2, 6)
    for y in (2.9, 5.8):
        for e, part in ((0, t.mid), (.3, t.near)):
            f.quad(STEEL, 2.6, 18.5, y+e, y+e+.07, .06, part)
    for i in range(1, 12):
        f.quad(LINE, 2.6+1.33*i, 2.64+1.33*i, .7, 6, .055, t.near)
    f.box(('Concrete', '34322f'), 2.6, 18.5, t.b, .7, 0, .25)
    t.cuerpo(NIGHT, base, t.b, 6, (0,))
    t.plano(('Metal', '6d7274'), [(.3, 9.1), (2.9, 9.1), (2.9, D1), (.3, D1)], 5.95, False)
    f = t.vista((2.9, D1), (2.9, D0))
    vidriera(f, 1, 12, .5, 4.3, .08, NIGHT, 1.5, (2.3,))
    vidriera(f, 21.4, f.width, .5, 4.3, .08, DARK, 1.5, (2.3,))
    pier = [(.5, 17.6), (2.9, 17.6), (2.9, 22.6), (.5, 22.6)]
    t.bloque(BLACK, pier, t.b, 5.95)
    for k, f in t.caras(pier, (1,)):
        for i in range(11):
            f.caja(('Concrete', 'e2e0da'), 0, f.width, .4+i*.5, .62+i*.5, 0, .08, t.near)
    # Passage: dark walls and ceiling, lintel with its blank panel.
    for a, b in (((24.7, D0), (24.7, 32)), ((24.7, 32), (18.8, 32))):
        t.vista(b, a).quad(gloom, 0, dist(a, b), t.b, 3.6)
    t.plano(gloom, [(18.8, D0), (24.7, D0), (24.7, D1), (18.8, D1)], 3.65, False)
    f = t.vista((18.8, D0), (25.3, D0))
    f.box(BLACK, 0, 6.46, 3.6, 5.2, -.3, .15)
    f.quad(BLACK, 5.9, 6.5, t.b, 3.6)
    f.caja(('Concrete', 'd9dad6'), 2, 5.2, 3.85, 4.9, .15, .22)
    orange = ('Concrete', 'd8492c')
    letrero(t.vista(base[0], base[1]), orange, 9.6, 11.4, 3.7, 5.5, .1)
    letrero(t.vista((2.9, 22), (2.9, D0)), orange, 9.3, 10.9, 3.4, 5, .1)


def tempo():
    """Long white two-storey front: glass between piers, a continuous slab and a deep oversailing fascia."""
    t = Torre('w382493710', 'Tempo Design', 1, 2)
    white, glass, warm = ('Concrete', 'efeeea'), ('Glass', '4b5152'), ('Glass', '5a4b38')
    W, H, E = 24.3, 31.9, 15.4                                   # E: where the taller right part begins

    def redondo(u, d, r=1.5):
        """Front left corner of a ring, rounded."""
        return [(u+r-r*cos(pi/2*k/5), d+r-r*sin(pi/2*k/5)) for k in range(6)]
    front = t.vista((.9, 1.1), (E, 1.1))
    bays = ((.35, 4.2), (4.8, 7), (7.5, 10.8), (11.3, 14))
    f = front
    for y0, y1, tone in ((.5, 3.6, warm), (4.6, 7, glass)):
        f.quad(tone, 0, f.width, y0, y1, -.35)
        for a, b in bays:
            m = max(1, round((b-a)/1.9))
            for i in range(1, m):
                f.quad(LINE, a+(b-a)*i/m-.03, a+(b-a)*i/m+.03, y0, y1, -.3, t.near)
        for a, b in zip((0, *[b for _, b in bays]), (*[a for a, _ in bays], f.width)):
            f.box(white, a, b, y0, y1, -.35, 0)
    f.quad(white, 0, f.width, t.b, .5)
    f.quad(white, 0, f.width, 3.6, 4.6)
    f.caja(('Concrete', 'b08a78'), 0, f.width, .12, .3, 0, .12, t.near)
    t.plano(white, [(.9, 1.1), (E, 1.1), (E, 1.5), (.9, 1.5)], .5, True, t.near)
    side = t.vista((.9, H), (.9, 1.1))                          # measured from its far end
    low = [(14.3, 17, .2, 2.9), (18.1, 21.6, .2, 2.9), (22.6, 24.9, .2, 2.9), (28.9, 30.5, .2, 3.1)]
    high = [(14.3, 17, 4.2, 6.5), (18.1, 21.6, 4.2, 6.5), (22.6, 24.9, 4.2, 6.5), (28.9, 30.5, 4.3, 6.7)]
    side.wall(white, 0, side.width, t.b, 7.1, low+high+[(12.2, 12.8, 4.7, 5.3)], reveal=.3)
    for h in low+high:
        side.window(*h, reveal=.3, glass=warm if h[2] < 1 else glass, frame=LINE, cols=2 if h[1]-h[0] > 3 else 1)
    side.quad(NIGHT, 12.2, 12.8, 4.7, 5.3, -.3)
    side.caja(('Concrete', 'd9dad5'), 26.4, 28.3, .2, 3.1, 0, .06)
    # Slab between storeys and fascia, both round at the corner.
    for r0, y0, y1, far in ((.35, 3.6, 4.55, 20), (0, 7, 8.35, H)):
        t.bloque(white, [*redondo(r0, r0), (E, r0), (E, 1.4), (1.3, 1.4), (1.3, far), (r0, far)], y0, y1, None, None, True)
    t.bloque(white, [(.5, 17.5), (1, 17.5), (1, 24), (.5, 24)], 3.9, 4.35, None, t.mid, True)
    t.plano(ROOF, [(1, 1.2), (23.9, 1.2), (24, H), (1, H)], 7.5)
    # Right part: taller fascia, set back wall, pale green glass, a beam, and the blank black panel in front.
    green = ('Glass', 'a3c2b4')
    g = t.vista((E, .7), (W, .7))
    openings = [(.35, 2.85, 4.2, 5.6), (5.75, 8.5, 4.2, 5.6)]
    g.wall(white, 0, g.width, 3.3, 6.9, openings, reveal=.2)
    for a, b, y0, y1 in openings:
        g.quad(green, a, b, y0, y1, -.2)
        for i in range(1, 3):
            g.quad(STEEL, a+(b-a)*i/3-.02, a+(b-a)*i/3+.02, y0, y1, -.15, t.near)
    t.bloque(white, [(E, .1), (W, .1), (W, 1.6), (E, 1.6)], 6.8, 8.6, None, None, True)
    t.bloque(white, [(E, .25), (W, .25), (W, 1), (E, 1)], 3.3, 4.1, None, None, True)
    t.plano(white, [(E, .7), (W, .7), (W, 3), (E, 3)], 3.3, False)
    t.solado(PAVE, [(0, 0), (W, 0), (W, 3), (0, 3)], .02)
    f = t.vista((E, 3), (W, 3))
    f.quad(white, 0, f.width, t.b, 3.3)
    vidriera(f, .4, 3.4, .15, 3.1, .08, warm, 1.5, (2.4,))
    vidriera(f, 3.8, 5.8, .15, 3.1, .08, warm, 1, (2.4,))
    vidriera(f, 6.2, 8.6, .15, 3.1, .08, warm, 1.2, (2.4,))
    for u in (E, 18.1, 20.9, 23.75):
        t.bloque(white, [(u, .25), (u+.45, .25), (u+.45, .8), (u, .8)], t.b, 3.3)
    t.bloque(BLACK, [(18.3, -.1), (21.1, -.1), (21.1, .6), (18.3, .6)], 3.2, 8.65, None, None, True)
    # End wall at the drive, its face splayed inwards; the walls behind it are not in any photo.
    t.bloque(white, [(W-.5, .1), (W, .6), (W, 14), (W-.5, 14)], t.b, 8.6)
    t.vista((24.1, 14), (24.1, H)).quad(white, 0, H-14, t.b, 8.3)
    t.vista((24.1, H), (.9, H)).quad(white, 0, 23.2, t.b, 8.3)
    t.vista((23.9, H-.2), (23.9, 14)).quad(white, 0, H-14.2, 7.5, 8.3, 0, t.mid)
    t.vista((1.3, H-.2), (23.9, H-.2)).quad(white, 0, 22.6, 7.5, 8.3, 0, t.mid)
    t.plano(white, [(23.9, 14), (24.1, 14), (24.1, H), (1.3, H), (1.3, H-.2), (23.9, H-.2)], 8.3, True, t.mid)


def isora():
    """Low hall under one shallow barrel roof, open to the avenue, with shops along its back wall."""
    t = Torre('w893074964', 'Plaza Isora', 2, 1)
    W, n, D, B = t.w-.3, 20, 27.2, 8
    grey, under = ('Metal', 'b9bfc0'), ('Metal', '4b4c49')
    arco = lambda s: 8.9-.4*s+4*3.2*s*(1-s)
    pts = [(.15+W*k/n, arco(k/n)) for k in range(n+1)]
    rear = t.vista((t.w, D), (0, D))
    for (a, p), (b, q) in zip(pts, pts[1:]):
        t.cara(grey, [(a, .1, p), (a, D, p), (b, D, q), (b, .1, q)])
        t.cara(under, [(a, .1, p-.45), (b, .1, q-.45), (b, B, q-.45), (a, B, p-.45)])
        t.cara(('Metal', 'c9c7bd'), [(a, .1, p-.45), (a, .1, p), (b, .1, q), (b, .1, q-.45)])
        for r in range(1, 4):                               # ribs of the soffit and seams of the sheet
            u, y = a+(b-a)*r/4, p+(q-p)*r/4
            t.cara(('Metal', '565752'), [(u-.05, .2, y-.5), (u+.05, .2, y-.5), (u+.05, B-.1, y-.5), (u-.05, B-.1, y-.5)], t.near)
            if r == 2:
                t.cara(STEEL, [(u-.03, .15, y+.03), (u-.03, D, y+.03), (u+.03, D, y+.03), (u+.03, .15, y+.03)], t.near)
    rear.shape(STONE, [(0, t.b), *[(t.w-u, y-.02) for u, y in pts[::-1]], (t.w, t.b)])
    for a, b, y in (((.1, D), (.1, B), pts[0][1]), ((t.w-.1, B), (t.w-.1, D), pts[-1][1])):
        f = t.vista(a, b)
        f.quad(('Concrete', '8b8c8a'), 0, f.width, t.b, y-.02)
    t.solado(PAVE, [(0, 0), (t.w, 0), (t.w, B), (0, B)], .02)
    # Steel posts on low walls at both ends, thin ties under the eaves.
    for u, h in ((.25, pts[0][1]), (t.w-.75, pts[-1][1])):
        t.bloque(('Concrete', 'a9a8a2'), [(u, .3), (u+.5, .3), (u+.5, B), (u, B)], t.b, 1.3 if u < 9 else .9)
        for d in (.5, 7.3):
            t.bloque(('Metal', 'a9a59b'), [(u+.05, d), (u+.4, d), (u+.4, d+.35), (u+.05, d+.35)], .8, h-.35)
    for d in (.6,):
        for a, b in (((.6, 8.3), (6.5, 7.6)), ((t.w-.6, 7.9), (t.w-7, 7.2))):
            t.viga(STEEL, (a[0], d, a[1]), (b[0], B-.2, b[1]), .045, 4, t.mid)
    # Back wall with blank signs over the shops.
    f = t.vista((.1, B), (t.w-.1, B))
    wall = ('Concrete', '3f403e')
    f.shape(wall, [(0, t.b), *[(u-.1, y-.4) for u, y in pts], (W+.1, t.b)])
    for col, a, b in (('34393c', .1, 3.5), ('2f6b56', 3.5, 8.8), ('a99e88', 8.8, 15.1), ('343536', 15.1, 17.9), ('a99e88', 17.9, 18.7), ('25282a', 18.7, 23.5)):
        letrero(f, ('Concrete', col), a, b, 5.5, 7.2, .02, .2)
    for y in (5.6, 6.1):
        f.caja(('Concrete', 'd9b22f'), 18.8, 23.4, y, y+.4, .22, .28)
    letrero(f, ('Concrete', 'b9b6ac'), 9.4, 13.9, 8.3, 9.2, .02, .08)
    for u, col, r in ((1.9, 'cfd3d1', .65), (16.5, 'b5402f', .75)):             # round blank signs
        f.shape(('Concrete', col), [(u+r*cos(-tau*k/16), 6.35+r*sin(-tau*k/16)) for k in range(16)], .27, t.mid)
    for i in range(1, 7):
        f.quad(('Concrete', '7d745f'), 8.8+.9*i, 8.84+.9*i, 5.5, 7.2, .235, t.near)
    frame = ('Metal', 'a3aaa6')
    for a, b, tone in ((.4, 3.2, '4a4c48'), (4.9, 6.9, '2c3436'), (8.9, 13.6, '24292b'), (13.8, 18, '4a3b28'), (18.6, 23.4, '1f2527')):
        vidriera(f, a, b, .15, 4.5, .08, ('Glass', tone), 1.45, (2.5,), frame)
        f.quad(('Concrete', '54544f'), a, b, 4.5, 5.5, .05, t.mid)
    f.quad(('Concrete', '3a79a3'), 8.9, 13.6, 4.5, 5.45, .2, t.mid)
    for u in (3.9, 7.6):
        f.caja(('Concrete', 'aebfb4'), u-.5, u+.5, t.b, 5.5, 0, .25)
    for u in (8.75, 13.7, 18.3):
        f.caja(('Concrete', '8a8c86'), u-.1, u+.15, t.b, 5.5, 0, .25)


def gris():
    """Slate-grey metal front over a row of dark windows, between two blank brick towers."""
    t = Torre('w382566604', 'Edificio gris y ladrillo', 1, 2)
    W, brick, slate, plinth = t.w, ('Concrete', '94503a'), ('Concrete', '74818d'), ('Concrete', '8b959c')
    left, right, top = 3.5, 28.9, 9
    f = t.vista((0, 0), (W, 0))
    for a, b, s, y in ((0, left, 1.4, 2), (right, W, 1.1, 1.5)):
        slot = (a+s, a+s+.55, y, y+1.65)
        f.wall(brick, a, b, t.b, top+.35, [slot], reveal=.4)
        f.quad(NIGHT, *slot, -.4)
        f.quad(plinth, a, b, t.b, 1.3, .05, t.mid)
    w = t.vista((left, .55), (right, .55))
    scale = lambda u: (u-1.7)*1.063-left
    holes = [(scale(a), scale(b), 1.65, 3.7) for a, b in
             ((5.6, 7.1), (8.4, 9.8), (11.2, 12.5), (14.5, 15.9), (17.4, 18.9), (20.8, 22.2), (23.6, 25), (26.3, 27.8))]
    ventanas(w, slate, holes, t.b, 3.95, r=.3, glass=('Glass', '33302b'), frame=BLACK, cols=1, sill=plinth)
    w.caja(plinth, 0, w.width, t.b, 1, 0, .25)
    for a, b in ((13.5, 13.95), (19.35, 19.8)):
        w.caja(brick, scale(a), scale(b), 1, 3.95, 0, .12)
    for a in (20.3, 23.1, 25.7):
        w.caja(('Metal', 'dfe3e2'), scale(a), scale(a)+.18, 2.5, 2.8, 0, .07, t.near)
    for y0, y1, d in ((3.95, 5.4, .28), (5.4, 7, .32), (7, top, .5)):
        w.box(slate, 0, w.width, y0, y1, -.2, d)
        w.quad(('Concrete', '3a424a'), 0, w.width, y0+.01, y0+.07, d+.03, t.near)
    w.quad(('Concrete', '4f5862'), 18, 18.05, 3.95, 7, .345, t.near)
    w.quad(('Concrete', '4f5862'), 18, 18.05, 7, top, .53, t.near)
    t.plano(ROOF, [(0, 0), (left, 0), (left, .1), (right, .1), (right, 0), (W, 0), *t.ring[2:]], top-.02)
    for a, b, d in ((0, left, 1.8), (right, W, 1.8)):
        t.cuerpo(brick, [(a, 0), (b, 0), (b, d), (a, d)], top, top+.35, (0,))
        t.plano(brick, [(a, 0), (b, 0), (b, d), (a, d)], top+.35)
    # East side: two rows of dark windows behind a short brick return, hoods, vents and condensers.
    e = t.vista((W, 0), t.ring[2])
    e.quad(brick, 0, 1.8, t.b, top+.35)
    bays = ((1.9, 2.5), (3.2, 4.4), (5.2, 6.4), (7.1, 8.3), (9, 9.8))
    holes = [(a, b, y, y+h) for a, b in bays for y, h in ((1.65, 2), (5.2, 1.4))]
    ventanas(e, slate, holes, t.b, top, 1.8, None, .25, NIGHT, BLACK, 1)
    e.caja(slate, 1.8, 12, 5, 5.12, 0, .1, t.near)
    for u in (2.5, 3.5):
        t.viga(('Metal', 'e0e2df'), (W-.05, u, 7.2), (W+.35, u, 7.15), .2, 8, t.near)
    e.caja(('Metal', 'd9dcd9'), 7.2, 8.3, 7.05, 7.2, 0, .55, t.near)
    for y in (5.3, 6.9):
        e.cooler(9.9, y)
    # West side: dark, blank, over a lean-to; the remaining walls are not seen.
    o = t.vista(t.ring[-1], (0, 0))
    o.quad(slate, 0, o.width-1.8, t.b, top)
    o.quad(brick, o.width-1.8, o.width, t.b, top+.35)
    for k, g in t.caras(t.ring, (0, 1, len(t.ring)-1)):
        g.quad(slate, 0, g.width, t.b, top)
    t.bloque(('Metal', '8d9598'), [(21, 9), (28, 9), (28, 16), (21, 16)], top, top+1.7)
    for u, d, h in ((8.5, 6, 3.4), (9, 6.4, 2.8), (18.7, 7, 3.6), (19.2, 7.4, 3), (18.9, 7.8, 3.3)):
        t.poste(STEEL, u, d, top, top+h, .05, 5, t.near)
        t.bloque(('Metal', 'e3e5e2'), [(u-.12, d-.2), (u+.12, d-.2), (u+.12, d-.05), (u-.12, d-.05)], top+h-1.3, top+h, None, t.near, True)


def bloque_crema():
    """Cream apartment block set back behind its one-storey restaurant terrace: ten residential storeys."""
    t = Torre('w382493723', 'Tesoros de Panamá', 2, 1)
    cream, pale, pink, rim = ('Concrete', 'e3d5a8'), ('Concrete', 'efe6cd'), ('Concrete', 'd08a84'), ('Concrete', 'b9988a')
    W, bayr, P = 14.5, .8, 2.9
    floors = [3.5+P*k for k in range(11)]
    top = floors[-1]+.35
    # The rear wing stands on the mapped step at -8.2; its mapped edge lies 4.5 m farther out, where no photo shows a wall.
    # Its north corner shows 3.5 m before the mapped one; what stands behind it is hidden.
    wing, rear = -8.2, 17.4
    ring = [(bayr, 9.4), (W, 9.4), (W, 20.9), (-3.9, 20.9), (-3.9, rear), (wing, rear), (wing, 9.15), (-6.4, 9.15), (-6.4, 6.2), (bayr, 6.2)]
    t.cuerpo(cream, ring, t.b, top, (0, 1, 5, 7, 8, 9))
    t.plano(ROOF, ring, top-.05)
    t.solado(PAVE, [(-12.65, 11.6), (wing, 11.6), (wing, rear), (-3.9, rear), (-3.9, 21), (-12.7, 21)])
    # Thin slabs run round the block at every storey: deep over the front, shallow at the bay.
    lip = [(bayr+.25, 8.5), (6.3, 8.1), (6.6, 8.1), (W+1.2, 8.1), (W+1.2, 20.9), (-3.9, 20.9), (-3.9, rear), (wing, rear), (wing, 8.9), (-6.65, 8.9), (-6.65, 5.95), (bayr+.25, 5.95)]
    plate = Polygon(lip).difference(Polygon(ring))
    for y in floors[1:-1]:
        t.cuerpo(rim, lip, y-.16, y, (4, 5, 6, 7))
        for poly in polygons(plate):
            t.plano(pale, list(poly.exterior.coords)[:-1], y-.16, False, t.far, poly.interiors[0].coords if poly.interiors else None)
            t.plano(pale, list(poly.exterior.coords)[:-1], y, True, t.near, poly.interiors[0].coords if poly.interiors else None)
    eave = crece(ring, 1.5)
    t.bloque(('Concrete', 'e3dcc8'), eave, top-.25, top+.15, ROOF, None, True)
    for _, f in t.caras(eave):
        f.quad(('Concrete', 'b5705a'), 0, f.width, top-.24, top+.14, .05, t.mid)
    t.bloque(cream, [(2, 13), (9, 13), (9, 19), (2, 19)], top, top+2.4)
    # Front: recessed window with a pink slotted balcony, two strip windows, corner window.
    f = t.vista((bayr, 9.4), (W, 9.4))
    o = bayr
    f.quad(cream, 0, 2.6-o, 3.4, top)
    f.quad(cream, 5.9-o, W-o, 3.4, top)
    f.quad(DARK, 2.6-o, 5.9-o, 3.4, top, -.5)
    f.recess(cream, 2.6-o, 5.9-o, 3.4, top, -.5, 0)
    f.box(cream, 6.3-o, W-o, 3.4, top, 0, .35)
    tint = [('Glass', c) for c in ('4a5354', '6d7c7e', '55504a', '7f8b89')]
    for k, (y, z) in enumerate(zip(floors, floors[1:])):
        f.quad(cream, 2.6-o, 5.9-o, z-.55, z, -.44)
        f.quad(cream, 2.6-o, 5.9-o, y, y+.8, -.44, t.mid)
        f.box(pink, 2.7-o, 5.5-o, y+.05, y+1.1, .75, .87, None, True)
        for u in (2.7, 5.4):
            f.caja(pink, u-o, u+.1-o, y+.05, y+1.1, 0, .75, t.near)
        for i in range(4):
            f.quad(('Concrete', '7c4a46'), 3.05+.6*i-o, 3.2+.6*i-o, y+.25, y+.85, .89, t.near)
        for a, b in ((7.4, 8.7), (9, 10.3)):
            franja(f, a-o, b-o, y+1.75, y+2.3, NIGHT, 2, .42)
        f.quad(scene.rng.choice(tint), 11.5-o, W-.1-o, y+1, y+2.35, .42, t.mid)
        for i in range(4):
            u = 11.5+(W-.16-11.5)*i/3-o
            f.quad(STEEL, u, u+.05, y+1, y+2.35, .45, t.near)
        for u in (2.6, 4.2, 5.84):
            f.quad(STEEL, u-o, u+.05-o, y+.8, z-.55, -.42, t.near)
        if k in (3, 8):
            f.cooler(6.5-o, y+.3, .35)
    # Projecting bay on the left: glazed balconies with white mullions and pale green rails, three left open.
    g = t.vista((-6.4, 6.2), (bayr, 6.2))
    L = g.width
    cheek = t.vista((bayr, 6.2), (bayr, 9.4))
    cheek.quad(pale, 0, cheek.width, 3.4, top)
    # Calle 54 side: two windows per storey on the bay, one wide recessed opening over a pink ledge on the wing.
    flank = t.vista((-6.4, 9.15), (-6.4, 6.2))
    small = [(.15, 1, y+1.35, z-.35) for y, z in zip(floors[:-1], floors[1:-1])]
    big = [(1.6, 2.9, y+1.45, z-.25) for y, z in zip(floors[:-1], floors[1:-1])]
    flank.wall(cream, 0, flank.width, t.b, top, [*small, *big, (.15, 2.9, floors[9]+1.1, floors[10]-.2)], reveal=.15)
    for k, (a, b, lo, hi) in enumerate(small):
        flank.quad(NIGHT, a, b, lo, hi, -.15)
        flank.quad(STEEL, (a+b)/2-.03, (a+b)/2+.03, lo, hi, -.11, t.near)
    for k, (a, b, lo, hi) in enumerate(big):
        flank.quad(('Concrete', '8f8474') if k in (4, 6, 7) else ('Glass', '4d5258'), a, b, lo, hi, -.15)
        if k not in (4, 6, 7):
            for u in (a, (a+b)/2-.04, b-.07):
                flank.quad(('Metal', 'eeeeea'), u, u+.07, lo, hi, -.11, t.near)
    flank.quad(('Glass', '93a09e'), .15, 2.9, floors[9]+1.1, floors[10]-.2, -.15)
    for i in range(5):
        flank.quad(('Metal', 'd5dad7'), .15+.67*i, .21+.67*i, floors[9]+1.1, floors[10]-.2, -.11, t.near)
    side = t.vista((wing, rear), (wing, 9.15))
    o1, o2, clay = 2.3, 6.8, ('Concrete', 'bd8379')
    side.wall(cream, 0, side.width, t.b, top, [(o1, o2, y+.3, z-.22) for y, z in zip(floors, floors[1:])], reveal=.8)
    ledge = [(wing-1.1, 10.9), (wing, 10.2), (wing, 15.6), (wing-1.1, 15.4)]
    for k, (y, z) in enumerate(zip(floors, floors[1:])):
        side.quad(('Glass', ('3d4344', '8d9a98', '35393a', '7f8b89', '33383a', '8d9a98', '97a3a0', '33383a', '4a5051', '505758')[k]), o1, o2, y+.3, z-.22, -.8)
        for i in range(7):
            u = o1+(o2-o1-.06)*i/6
            side.quad(('Metal', 'b9beb9'), u, u+.06, y+.3, z-.22, -.76, t.near)
        t.cuerpo(clay, ledge, y-.25, y+.3, (1,))
        t.plano(clay, ledge, y+.3, True, t.mid)
        t.plano(pale, ledge, y-.25, False)
    g.quad(('Concrete', '2c2b28'), .3, L-.3, t.b, 3, -5)            # open parking under the bay
    g.recess(SOFFIT, .3, L-.3, t.b, 3, -5, 0)
    t.solado(PAVE, [(-6.4, 6.2), (bayr, 6.2), (bayr, 11.2), (-6.4, 11.2)], .02)
    for a, b, y in ((0, .3, t.b), (L-.3, L, t.b), (.3, L-.3, 3)):
        g.quad(cream, a, b, y, 3.5)
    rail, white = ('Metal', 'b9c4a8'), ('Metal', 'eeeeea')
    for k, (y, z) in enumerate(zip(floors, floors[1:])):
        abierto, tone = k in (4, 6, 7), ('Glass', ('5d6668', '4b5456', '565c5b', 'b9c0bd', '', '6a7a80', '', '', '5a4a44', '8f9c9c')[k] or '3b3f3c')
        g.quad(tone, 0, L, y, z, -1.3 if abierto else -.05)
        if abierto:
            g.recess(cream, .2, L-.2, y, z, -1.3, 0)
            for u in (0, L-.2):
                g.quad(cream, u, u+.2, y, z)
            g.quad(cream, 0, L*.68, y, z, -1.24, t.mid)
            t.plano(pale, [(-6.4, 6.3), (bayr, 6.3), (bayr, 7.5), (-6.4, 7.5)], y+.03, True, t.near)
        else:
            m = 8 if k == 8 else 6
            for i in range(m+1):
                u = (L-.07)*i/m
                g.caja(white, u, u+.07, y, z-.16, -.04, .03, t.near)
            g.quad(white, 0, L, y+1.05, y+1.11, .035, t.near)
        g.quad(('Metal', '55585a') if k == 9 else ('Metal', '747d71'), 0, L, y+.12, y+.95, .06, t.mid) if not abierto else None
        g.railing(rail, 0, L, y, 1, .1, .24)
    leaf = [('Foliage', c, 'leaf') for c in ('7d9450', '5f7d3e', '93a35f')]
    for u, r in ((-6, .55), (-5.2, .7), (-4.4, .6), (-3.6, .5), (-.6, .5), (.2, .45)):
        mata(t, leaf, u, 6.35, floors[7]+.95, r)
    # East side: two narrow dark windows per storey.
    e = t.vista((W, 9.4), (W, 20.9))
    e.quad(cream, 0, e.width, t.b, top)
    for k, (y, z) in enumerate(zip(floors, floors[1:])):
        e.quad(DARK, .05, 1.1, y+1, y+2.35, .07, t.mid)
        for a in (3.4, 7.6):
            franja(e, a, a+.9, y+.7, z-.5, NIGHT, 1)
        if k % 3 == 1:
            e.cooler(5.4, y+.3)
    # One-storey restaurant under the terrace: its front stands 4.7 m behind the mapped edge, over a paved forecourt.
    F, rust, tile = 4.7, ('Concrete', 'b58355'), ('Concrete', '9c6453')
    shop = [(0, F), (W, F), (W, 9.4), (0, 9.4)]
    s = t.vista(shop[0], shop[1])
    holes = [(1.3, 3.2, .9, 2.25), (3.5, 5.3, .9, 2.25), (7, 8.4, .06, 2.35), (9.5, 11, .9, 2.25), (11.5, 13.1, .9, 2.25)]
    ventanas(s, rust, holes, t.b, 2.65, r=.2, glass=NIGHT, frame=BLACK, cols=1)
    t.cuerpo(rust, shop, t.b, 2.65, (0, 2))
    t.plano(PAVE, shop, 3.3)
    lip = [(-.1, F-.1), (W+.1, F-.1), (W+.1, 9.4), (-.1, 9.4)]
    t.cuerpo(pale, lip, 2.65, 4.15, (2,))
    t.plano(pale, [(-.1, F-.1), (W+.1, F-.1), (W+.1, F+.15), (-.1, F+.15)], 4.15)
    t.plano(SOFFIT, lip, 2.65, False, t.mid)
    t.vista((W, F+.15), (0, F+.15)).quad(pale, 0, W, 3.3, 4.15, 0, t.near)
    for a, b in ((0, 6), (9.4, W)):
        t.solado(PAVE, [(a, .05), (b, .05), (b, 3.5), (a, 3.5)])
    t.solado(tile, [(6, .05), (9.4, .05), (9.4, 3.5), (W, 3.5), (W, F), (0, F), (0, 3.5), (6, 3.5)])
    toldo(s, BLACK, .2, 6.2, 2.5, 3.35, .9)
    toldo(s, BLACK, 9.2, 13.9, 2.5, 3.35, .9)
    # Long round-topped canopy from the door to the sidewalk, on two posts.
    c, r, n, front, under = 7.7, 1.45, 10, -2.2, ('Metal', '151617')
    arc = [(c-r, 2.1), *[(c-r*cos(pi*k/n), 2.35+1.25*sin(pi*k/n)) for k in range(n+1)], (c+r, 2.1)]
    for (a, p), (b, q) in zip(arc, arc[1:]):
        t.cara(BLACK, [(a, front, p), (a, F-.1, p), (b, F-.1, q), (b, front, q)])
        m = lambda u, y: (c+(u-c)*.97, y-.04)
        (a, p), (b, q) = m(a, p), m(b, q)
        t.cara(under, [(a, front, p), (b, front, q), (b, F-.1, q), (a, F-.1, p)])
    t.vista((c-r, front), (c+r, front)).shape(BLACK, [(u-c+r, y) for u, y in arc])
    t.vista((c+r, front+.03), (c-r, front+.03)).shape(under, [(c+r-u, y) for u, y in arc[::-1]], 0, t.mid)
    for u in (c-r+.1, c+r-.1):
        t.poste(BLACK, u, front+.1, t.b, 2.3, .05, 6, t.mid)
    # Corrugated lean-to on posts over the left part of the terrace.
    sheet = [(.9, 5, 5.2), (.9, 9, 5.7), (6.2, 9, 5.7), (6.2, 5, 5.2)]
    t.cara(('Metal', '9ba19f'), sheet)
    t.cara(('Metal', '6f7573'), [(u, d, y-.06) for u, d, y in sheet[::-1]])
    for i in range(24):
        u = .95+5.1*i/23
        t.cara(('Metal', 'b9bfbd'), [(u, 5, 5.23), (u, 9, 5.73), (u+.1, 9, 5.73), (u+.1, 5, 5.23)], t.near)
    for u in (1, 3.5, 6.1):
        t.poste(STEEL, u, 5.1, 3.3, 5.18, .05, 6, t.mid)


def toldo(f, color, u0, u1, y0, y1, out, n=5):
    """Quarter-round awning with closed ends."""
    arc = [(out*sin(pi/2*k/n), y0+(y1-y0)*cos(pi/2*k/n)) for k in range(n+1)]
    for (d, y), (e, z) in zip(arc, arc[1:]):
        f.mid.face(color, f.at(u1, z, e), f.at(u0, z, e), f.at(u0, y, d), f.at(u1, y, d))
        f.mid.face((color[0], shade(color[1], .6)), f.at(u1, y-.04, d), f.at(u0, y-.04, d), f.at(u0, z-.04, e), f.at(u1, z-.04, e))
    for u, flip in ((u0, 1), (u1, 0)):
        fan = [f.at(u, y0, 0), *[f.at(u, y, d) for d, y in arc]]
        f.mid.face(color, *(fan[::-1] if flip else fan))
        f.mid.face(color, *(fan if flip else fan[::-1]))


def cupula(f, color, u, y, r, n=8):
    """Half-dome awning over a window."""
    for k in range(n):
        a, b = pi*k/n, pi*(k+1)/n
        for s, e in ((0, pi/4), (pi/4, pi/2)):
            p = lambda g, h: f.at(u-r*cos(g)*cos(h), y+r*1.1*sin(h), r*.8*sin(g)*cos(h)+.02)
            q = [p(a, s), p(a, e), p(b, e), p(b, s)][:4]
            f.mid.face(color, *(q if e < pi/2 else q[:2]+q[3:]))
    f.mid.face((color[0], shade(color[1], .5)), *[f.at(u-r*cos(pi*k/n), y+.01, r*.8*sin(pi*k/n)+.02) for k in range(n, -1, -1)])


def joyeria():
    """White house with a two-storey gallery on candy-striped columns and a low pavilion on its left."""
    t = Torre('w382489834', 'Joyería Mercurio', 2, 1)
    W, white, grey, band = t.w, ('Concrete', 'f4f2ec'), ('Concrete', 'd3d2cc'), ('Concrete', '77786f')
    wall, back = 4.4, 24
    t.solado(PAVE, [(0, 0), (W, 0), (W, wall), (0, wall)], .25)
    f = t.vista((0, wall), (W, wall))
    glass = ('Glass', '35393a')
    low = [(1.9, 3.1, 1.2, 2.8, 1), (4.4, 5.5, 1.1, 2.7, 1), (8.3, 9.1, .35, 2.7, 2), (9.25, 10.05, .35, 2.7, 2), (12.4, 13.4, 1, 2.5, 1), (14.7, 15.7, .9, 2.4, 1)]
    high = [(2.4, 3.6, 5.2, 6.7, 2), (4.9, 6, 5.1, 6.6, 2), (8.8, 10.1, 4.9, 6.2, 3), (12.8, 13.8, 4.9, 6.3, 2), (15.2, 16.2, 4.8, 6.2, 2)]
    f.wall(white, 0, W, t.b, 7.1, low+high, reveal=.18)
    for k, (a, b, y0, y1, c) in enumerate(low+high):
        poster = k in (0, 1, 5)
        f.window(a, b, y0, y1, reveal=.18, glass=glass if poster else ('Glass', '8d9c9c'), frame=BLACK if poster else ('Metal', 'f0f0ec'), cols=c, rows=1 if poster else 4 if k in (2, 3) else 3)
        if poster:
            f.quad(('Concrete', '6a625a'), a+.2, b-.2, y0+.3, y1-.35, -.15, t.near)
    f.shape(('Glass', '6d7a7c'), [(9.45+.65*cos(pi*k/8), 6.24+.55*sin(pi*k/8)) for k in range(8, -1, -1)], .04, t.mid)
    for k in range(1, 6):
        a = pi*k/6
        p, q = (9.45, 6.26), (9.45+.63*cos(a), 6.24+.53*sin(a))
        f.near.face(('Metal', 'f0f0ec'), f.at(q[0]+.03, q[1], .07), f.at(p[0]+.03, p[1], .07), f.at(p[0]-.03, p[1], .07), f.at(q[0]-.03, q[1], .07))
    # Gallery: balcony with a grey band and balustrade, soffit, tall entablature.
    slab = [(0, .9), (W, .9), (W, wall), (0, wall)]
    t.bloque(white, slab, 3.2, 3.95, None, None, True, (2,))
    g = t.vista(slab[0], slab[1])
    g.quad(band, .2, W-.2, 3.3, 3.85, .05, t.mid)
    g.caja(white, 0, W, 3.95, 4.05, 0, .12)
    for a, b in ((.5, 6.1), (6.7, 11), (11.6, W-.4)):
        g.box(white, a, b, 4.72, 4.86, -.2, .02, t.mid, True)
        m = round((b-a)/.27)
        for i in range(m):
            p = t.m(a+(b-a)*(i+.5)/m, .99)
            t.near.post(white, p, p, t.floor+4.05, t.floor+4.72, .07, .045, 5, False)
        for u in (a, b-.55):
            g.box(('Concrete', 'dedbd2'), u, u+.55, 4.05, 4.86, -.22, .03, t.mid, True)
    t.plano(('Concrete', 'ded8c9'), [(0, .2), (W, .2), (W, wall), (0, wall)], 7.05, False)
    for d in (1.5, 2.9):
        t.bloque(('Concrete', 'e6e1d4'), [(.3, d), (W-.3, d), (W-.3, d+.2), (.3, d+.2)], 6.85, 7.05, None, t.near, True)
    crown = [(-.3, .1), (W+.3, .1), (W+.3, 1), (W, 1.1), (W, back), (.1, back), (.1, 1.1), (-.3, 1)]
    t.cuerpo(white, crown, 7.05, 8.75)
    lip = crece(crown, .25)
    t.cuerpo(white, lip, 8.75, 9.1)
    t.talud(white, crown, lip, 8.55, 8.75, t.mid)
    t.plano(white, lip, 9.1, True, None, crece(crown, -.2))
    t.plano(ROOF, crown, 8.4)
    for ring, lo, hi in ((crece(crown, -.2), 8.4, 9.1), (crece([(-12.3, 2.8), (-.9, 2.8), (-.9, 15.4), (-2.3, 15.4)], -.2), 5, 5.5)):
        for a, b in zip(ring, ring[1:]+ring[:1]):
            t.vista(b, a).quad(white, 0, dist(a, b), lo, hi, 0, t.near)
    h = t.vista(crown[0], crown[1])
    h.caja(('Concrete', 'dad7cd'), 0, W+.6, 7.5, 7.62, 0, .1)
    # Striped columns on square white feet.
    for u in (1.1, 6.8, 11.9, W-.5):
        t.bloque(white, [(u-.45, .5), (u+.45, .5), (u+.45, 1.4), (u-.45, 1.4)], t.b, .55)
        columna(t, u, .95, .55, 6.85)
        t.bloque(white, [(u-.38, .57), (u+.38, .57), (u+.38, 1.33), (u-.38, 1.33)], 6.8, 7.06)
    # Side and rear walls; the west side is blank in the photos, the others are not seen.
    for e, (a, b) in enumerate((((.05, wall), (.05, .95)), ((W-.05, .95), (W-.05, wall)))):       # gallery ends
        g = t.vista(a, b)
        g.box(white, 0, g.width, 4.72, 4.86, -.15, 0, t.mid, True)
        for i in range(12):
            g.quad(white, .1+.28*i, .22+.28*i, 4.05, 4.72, -.05, t.near)
    t.vista((0, back), (0, wall)).quad(grey, 0, back-wall, t.b, 7.1)
    t.vista((W, wall), (W, back)).quad(white, 0, back-wall, t.b, 7.1)
    t.vista((W, back), (0, back)).quad(white, 0, W, t.b, 7.1)
    rest = [(5.6, 24), (W, 24), (W, 29), (9.6, 29)]
    t.bloque(white, rest, t.b, 5, ROOF)
    # Pavilion with four windows under half-dome awnings.
    L = [(-12.3, 2.8), (-.9, 2.8), (-.9, 15.4), (-2.3, 15.4)]
    p = t.vista(L[0], L[1])
    holes = [(c-.5, c+.5, 1.3, 2.9, 1) for c in (1.7, 4.3, 6.9, 9.5)]
    ventanas(p, white, holes, t.b, 5.2, r=.15, glass=glass, frame=BLACK)
    t.cuerpo(white, L, t.b, 5.2, (0,))
    t.plano(ROOF, L, 5)
    t.cuerpo(white, crece(L, .2), 5.2, 5.5)
    t.plano(white, crece(L, .2), 5.5, True, None, crece(L, -.2))
    t.plano(white, crece(L, .2), 5.2, False, t.mid, L)
    p.caja(band, .3, p.width-.1, 4.35, 4.8, 0, .05)
    p.caja(white, 0, p.width, 4.05, 4.2, 0, .15)
    p.caja(white, 0, p.width, t.b, .6, 0, .12)
    for c in (1.7, 4.3, 6.9, 9.5):
        cupula(p, ('Concrete', '1f7a4d'), c, 2.85, .75)
    for a, b in ((0, .35), (p.width-.35, p.width)):
        p.caja(white, a, b, .6, 4.1, 0, .1)
    t.vista((-.9, 4.4), (.1, 4.4)).quad(NIGHT, 0, .88, t.b, 3.2)


def columna(t, u, d, y0, y1, r=.3, pitch=.56, n=10):
    """Column with a red and white spiral."""
    t.poste(('Concrete', 'ece4de'), u, d, y0, y1, r-.03, n)
    c = t.m(u, d)
    at = lambda i, h: (c[0]+r*cos(-tau*i/n), c[1]+r*sin(-tau*i/n), t.floor+min(y1, max(y0, h)))
    for k in range(-1, int((y1-y0)/pitch)+1):
        for i in range(n):
            lo = y0+pitch*(k+i/n)
            q = [at(i+1, lo+pitch/n), at(i, lo), at(i, lo+pitch/2), at(i+1, lo+pitch/2+pitch/n)]
            if max(p[2] for p in q)-min(p[2] for p in q) > .2:
                t.mid.face(('Concrete', 'c5303a'), *q[::-1])


def cable():
    """Cream four-storey box with blind framed panels, red strips and coping, behind its boundary wall."""
    t = Torre('w382493708', 'Cable & Wireless', 1, 2)
    cream, frame, red = ('Concrete', 'ffedd8'), ('Concrete', 'efdfc8'), ('Concrete', 'd2532f')
    top, low, F, W, step, back = 15, 12, 2.3, t.w, 9.45, 19.53
    f = t.vista((0, F), (W, F))
    t.solado(PAVE, [(0, .05), (W, .05), (W, F), (0, F)])
    rows = ((3.3, 4.7), (7.8, 9.2), (11.5, 13))
    holes = []
    for r, (y0, y1) in enumerate(rows):
        holes += [(3.9, 7.9, y0, y1), (9.5, 13.5, y0, y1), (14.5, 16, y0-.55, y1-.05), (.3, 1.6, y0-.4, y1+.1)]
        if r:
            holes.append((19.3, 24.4, y0-.15, y1-.15))
    f.wall(cream, 0, t.w, t.b, top, holes, reveal=.3)
    e = t.vista((W, F), (W, step))
    panels = [(2.8, 6.1, 7.65, 9.05), (2.8, 6.1, 11.35, 12.85)]
    e.wall(cream, 0, e.width, t.b, top, panels, reveal=.3)
    for f, a, b, y0, y1 in [*((f, *h) for h in holes), *((e, *h) for h in panels)]:
        f.quad(('Concrete', 'f0e5cb'), a, b, y0, y1, -.3)
        if b-a > 2:
            for lo, hi in ((y0-.16, y0), (y1, y1+.16)):
                f.caja(frame, a-.15, b+.15, lo, hi, 0, .25)
            for u in (a-.15, b):
                f.caja(frame, u, u+.15, y0, y1, 0, .16)
            if f is not e:
                f.caja(cream, (a+b)/2-.06, (a+b)/2+.06, y0, y1, -.3, -.2, t.near)
    f = t.vista((0, F), (W, F))
    franja(e, 2.9, 3.75, 11.45, 12.75, NIGHT, 1, -.24)
    franja(e, 4.05, 6, 11.45, 12.75, NIGHT, 2, -.24)
    franja(f, 9.6, 11.6, 11.6, 12.9, NIGHT, 2, -.24)
    franja(f, 9.6, 13.4, 8.6, 9.1, NIGHT, 3, -.24)
    for a in (19.5, 22):
        franja(f, a, a+2.2, 11.45, 12.75, NIGHT, 2, -.24)
    f.caja(red, 16.4, 16.65, 1.5, top, 0, .12)
    for u in (16.8, 17.05, 17.3):
        f.caja(('Metal', 'd9d4c4'), u, u+.1, 5.4, top-.1, .02, .14, t.near)
    f.caja(cream, 2.2, 2.45, t.b, top, 0, .25)
    for y in (4.2, 8.6, 12.4):
        for i in range(3):
            f.quad(('Concrete', '7f7a6c'), 17.75, 18.15, y+i*.14, y+i*.14+.06, .03, t.near)
    # Front block with the step at the east end, rear block, and the lower east wing with its orange fin.
    side, inner = ('Concrete', 'd3cdbf'), 16.9
    main = [(0, F), (W, F), (W, step), (inner, step), (inner, back), (0, back)]
    t.cuerpo(cream, main, t.b, top, (0, 1, 5))
    t.cuerpo(side, [main[5], main[0]], t.b, top, (1,))
    t.plano(ROOF, main, top)
    t.pretil(red, main, top, .3, .3)
    wing = [(inner, step), (27.8, step), (27.8, back), (inner, back)]
    g = t.vista(wing[1], wing[2])
    ventanas(g, cream, [(.7, 2.2, 7.6, 9), (6.2, 7.7, 7.6, 9)], t.b, low, r=.2)
    t.cuerpo(cream, wing, t.b, low, (0, 1, 3))
    t.plano(ROOF, wing, low)
    g.caja(red, 0, g.width, low, low+.12, -.3, .05)
    g.box(red, 3.7, 4.5, t.b, 13, 0, .35)
    for y in (6.4, 10):
        g.quad(frame, .5, 2.4, y, y+.1, .03, t.near)
    for d in (3.2, 3.7, 4.2, 4.7, 6.6):                         # white conduits on the west side
        t.poste(WHITE, -.25, d, t.b, top+.3, .14, 6, t.mid)
    # Rooftop billboard seen from both ends: blank panel, dark ribbed back, lattice and catwalk.
    grey, a, b, y0, y1 = ('Metal', '5d6265'), (0, 10.6), (5.5, .2), 16.5, 21.1
    L = dist(a, b)
    v = (b[0]-a[0])/L, (b[1]-a[1])/L
    at = lambda m, out: (a[0]+v[0]*m+v[1]*out, a[1]+v[1]*m-v[0]*out)
    t.bloque(grey, [at(0, 0), at(L, 0), at(L, -.3), at(0, -.3)], y0, y1, foot=True)
    sign = t.vista(a, b)
    sign.quad(('Concrete', 'e4e6e1'), .12, L-.12, y0+.12, y1-.12, .05)
    for i in range(6):
        m = .5+(L-1)*i/5
        t.viga(grey, (*at(m, -.45), y0-.5), (*at(m, -.45), y1+.5), .07, 4, t.mid)
        if at(m, 0)[1] > F+.4:
            t.viga(grey, (*at(m, -.45), top), (*at(m, -.45), y0-.5), .08, 4, t.mid)
            t.viga(grey, (*at(m, -2.2), top), (*at(m, -.45), y0+2.6), .06, 4, t.mid)
    for out, y in ((-.45, y0-.5), (.75, y0-.5), (-.45, y0+1.5), (-.45, y0+3.2)):
        t.viga(grey, (*at(0, out), y), (*at(L+(.6 if out > 0 else 0), out), y), .06, 4, t.mid)
    for i in range(15):
        m = L*i/14
        t.viga(grey, (*at(m, -.45), y0-.5), (*at(m, .75), y0-.5), .03)
        if i < 14:
            t.viga(grey, (*at(m, -.45), y0-.5 if i % 2 else y0), (*at(m+L/14, -.45), y0 if i % 2 else y0-.5), .03)
    t.viga(grey, (*at(L*.72, -.45), top), (*at(L, -.45), y0-.5), .08, 4, t.mid)


def bloque_beige():
    """Tall blank pale volume behind Cable & Wireless, with a railed flat roof and a hipped roof hut."""
    t = Torre('w382566605', 'Edificio beige', 1, 2)
    pale, shadow, top, W = ('Concrete', 'efe7d5'), ('Concrete', 'd3cdbf'), 20, t.w-.1
    main = [(0, .1), (W, .1), (W, 10.5), (13, 10.5), (13, 15.5), (0, 15.5)]
    t.cuerpo(pale, main, t.b, top, (5,))
    west = t.vista(main[5], main[0])
    west.quad(shadow, 0, west.width, t.b, top)
    for i in range(1, 9):                                       # sheet joints of the west side
        west.quad(('Concrete', 'aca698'), 1.7*i, 1.7*i+.06, 6, top, .03, t.near)
    t.plano(ROOF, main, top)
    for k, f in t.caras(main, (2, 3, 4)):
        f.railing(('Metal', 'd9dad6'), .1, f.width-.1, top, .95, -.1, 1.9)
    # Lower part at the back, not in any photo.
    t.bloque(pale, [(0, 15.5), (13, 15.5), (13, 10.5), (W, 10.5), (W, 23.7), (0, 23.7)], t.b, 13.5, ROOF, None, False, (0, 1, 2))
    hut, eave = [(15.5, 8.5), (20.5, 8.5), (20.5, 13.5), (15.5, 13.5)], [(14.8, 7.8), (21.2, 7.8), (21.2, 14.2), (14.8, 14.2)]
    t.cuerpo(pale, hut, 13.5, 22.2)
    tile = ('Metal', '6f6c68')
    for a, b in zip(eave, eave[1:]+eave[:1]):
        t.cara(tile, [(*b, 22.2), (*a, 22.2), (18, 11, 23.3)])
    t.plano(SOFFIT, eave, 22.18, False, t.mid)
    box = [(3.8, .5), (5.4, .5), (5.4, 2.1), (3.8, 2.1)]
    t.bloque(pale, box, top, top+1.1, None, t.mid)
    t.bloque(tile, crece(box, .25), top+1.1, top+1.3, None, t.mid, True)


def floristeria():
    """Small lime-green two-storey house with a dark low-pitched roof, drawn at its mapped size."""
    t = Torre('w382489830', 'Floristería', 1, 2)
    lime, W, D, top = ('Concrete', 'b5cf7f'), t.w, 5.2, 5.9
    board = ('Concrete', 'dfe2dd')
    ring = [(0, 0), (W, 0), (W, D), (0, D)]
    ridge = W/2
    gable = t.vista((0, 0), (W, 0))
    holes = [(.06, .65, 3.9, 5.2, 1), (1.3, 1.6, 4.6, 5, 1), (2.15, 2.85, 4.05, 5, 1), (3.05, 3.75, 4.05, 5, 1)]
    ventanas(gable, lime, holes, t.b, top-.4, r=.12)
    gable.shape(lime, [(0, top-.4), (ridge, top+.35), (W, top-.4)])
    rear = t.vista((W, D), (0, D))
    rear.quad(lime, 0, W, t.b, top-.4)
    rear.shape(lime, [(0, top-.4), (ridge, top+.35), (W, top-.4)])
    side = t.vista((0, D), (0, 0))
    window = (2.6, 5.14, 3.9, 5.2, 3)
    ventanas(side, lime, [window], t.b, top-.4, r=.12)
    side.caja(board, 2.6, 5.05, 2.65, 3.75, 0, .06)
    side.caja(('Concrete', '8f857c'), .3, 3.3, .2, 2.05, 0, .05)
    side.caja(board, 3.5, 4.95, .2, 2.05, 0, .06)
    for y in (2.2, 2.55):
        side.caja(('Metal', '9bbf5e'), 0, D, y, y+.05, .25, .3, t.near)
    for i in range(6):
        side.caja(('Metal', '9bbf5e'), i*(D-.05)/5, i*(D-.05)/5+.05, 2.2, 2.6, .25, .3, t.near)
    t.vista((W, 0), (W, D)).quad(lime, 0, D, t.b, top-.4)
    dark, over = ('Metal', '4b4744'), .45
    for a, b in ((-over, ridge), (ridge, W+over)):
        ya, yb = (top-.55, top+.35) if a < ridge and b == ridge else (top+.35, top-.55)
        t.cara(dark, [(a, -over, ya), (a, D+over, ya), (b, D+over, yb), (b, -over, yb)])
        t.cara(('Metal', '38322f'), [(a, -over, ya-.08), (b, -over, yb-.08), (b, D+over, yb-.08), (a, D+over, ya-.08)])
        t.cara(dark, [(a, -over, ya-.08), (a, -over, ya), (b, -over, yb), (b, -over, yb-.08)], t.mid)
    for a, b in (((-over, D+over), (-over, -over)), ((W+over, -over), (W+over, D+over))):
        t.vista(a, b).quad(dark, 0, D+2*over, top-.63, top-.55)
    t.cara(dark, [(W+over, D+over, top-.63), (W+over, D+over, top-.55), (ridge, D+over, top+.35), (ridge, D+over, top+.27)], t.mid)
    t.cara(dark, [(ridge, D+over, top+.27), (ridge, D+over, top+.35), (-over, D+over, top-.55), (-over, D+over, top-.63)], t.mid)
    gable.quad(NIGHT, 1.2, W-.15, .2, 2, .05)
    for i in range(12):
        gable.caja(BLACK, 1.25+i*.24, 1.28+i*.24, .2, 2, .06, .1, t.near)
    t.cara(('Metal', '6d6a63'), [(1, -1, 2.1), (1, 0, 2.5), (W, 0, 2.5), (W, -1, 2.1)])
    t.cara(('Metal', '4c4a46'), [(1, -1, 2.04), (W, -1, 2.04), (W, 0, 2.44), (1, 0, 2.44)])


def notaria():
    """Cream two-storey building: the left part of one front that runs on over the neighbouring lot."""
    t = Torre('w382499498', 'Notaría Cuarta', 1, 2)
    cream, W, top = ('Concrete', 'efe7d2'), t.w, 7.4
    f = t.vista((0, 0), (W, 0))
    holes = [(1, 5.4, 4, 6.2, 4), (6.3, 7, 4.6, 6.1, 1), (7.7, W-.02, 4.5, 6.1, 2)]
    doors = [(4.9, 6.9, .1, 3.5, 1), (8, W-.02, .1, 3.2, 1)]
    ventanas(f, cream, holes+doors, t.b, top, r=.6, frame=('Metal', '8f8a80'))
    f.caja(cream, 4.5, W-.02, 3.6, 4.7, 0, .85, t.far)
    toldo(f, BLACK, 8.3, W-.02, 2.8, 3.6, 1.1)
    for k, g in t.caras(t.ring, (0,)):
        g.quad(cream, 0, g.width, t.b, top)
    t.plano(ROOF, t.ring, top-.6)
    inner = crece(t.ring, -.2)
    t.plano(cream, t.ring, top, True, t.mid, inner)
    for a, b in zip(inner, inner[1:]+inner[:1]):
        t.vista(b, a).quad(cream, 0, dist(a, b), top-.6, top, 0, t.near)


def mata(t, colors, u, d, y, r):
    """Small balcony shrub: two crossed, faceted lobes."""
    for j, c in enumerate(colors[:2]):
        x = u+(j-.5)*r*.5
        lo = [(x+r*.8*cos(tau*k/6), d+r*.55*sin(tau*k/6)) for k in range(6)]
        hi = [(x+r*.45*cos(tau*k/6+.4), d+r*.35*sin(tau*k/6+.4)) for k in range(6)]
        h = y+scene.rng.uniform(-.1, .15)
        t.talud(c, lo, hi, h-r*.5, h+r*.45, t.mid)
        t.plano(c, hi, h+r*.45, True, t.mid)
        t.talud(c, [(x+r*.3*cos(tau*k/6), d+r*.2*sin(tau*k/6)) for k in range(6)], lo, h-r, h-r*.5, t.mid)


plaza54()
plazaobarrio()
aliado()
tempo()
isora()
gris()
bloque_crema()
joyeria()
cable()
bloque_beige()
floristeria()
notaria()

scene.build('North side of Avenida Samuel Lewis, Obarrio: twelve buildings from Floristería to Notaría Cuarta', limit=110000, far_limit=8000)
