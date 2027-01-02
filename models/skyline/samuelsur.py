# SPDX-License-Identifier: GPL-3.0-or-later
"""Avenida Samuel Lewis, south side · a beige tower, a dark tower, P.H. Omega, a building on
round columns, Torre Generali, AFRA and Plaza Globus.

Mapped: positions and outlines from OpenStreetMap. Ground level comes from the shared terrain. No height is mapped.
Measured on open street panoramas with camera poses solved on mapped corners: see the numbers beside each
building. The five mapped shops w382498101 to w382498105 are one building, a parking block with a glass tower on top.
Estimated: depths of recesses, slabs and glazing, the curves of the glass tower, mullions, glazing in the shade
of the ground storeys, roof boxes, and the plans of both western podiums away from the street.
Plain because no photo shows them: all rear faces not named below.
No names, signs or marks are modelled; sign panels are blank.

All heights below are metres of the shared terrain, not metres over the lot.
"""
from math import cos, dist, pi, sin, tau
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, unary_union
from shapely.geometry.polygon import orient

from street_fronts import Front, shade
from street_kit import Scene, polygons

scene = Scene(__file__, 1604)

ROOF, SOFFIT = ('Concrete', 'a5a29a'), ('Concrete', '9a968d')
NIGHT, BLACK = ('Glass', '23292d'), ('Metal', '1f2224')
CHROME, FRAME = ('Metal', 'b9bdbe'), ('Metal', '3a3f42')


def area(ring):
    return sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(ring, ring[1:]+ring[:1]))


def lerp(p, q, t):
    return p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t


def hacia(p, q, s):
    """Point s metres from p towards q."""
    return lerp(p, q, s/dist(p, q))


def ccw(ring):
    """Ring wound so that each edge runs left to right as seen from outside."""
    ring = [tuple(p[:2]) for p in ring]
    return ring[::-1] if area(ring) > 0 else ring


def visto(pts, inside):
    """Open line ordered left to right as seen from outside."""
    pts = [tuple(p) for p in pts]
    return pts if area([*pts, inside]) < 0 else pts[::-1]


def fuera(pts, d, closed=False):
    """Polyline moved d metres outward (left to right as seen from outside), with mitred corners."""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        es = []
        for a, b in ((i-1, i), (i, i+1)):
            if closed or 0 <= a and b < n:
                a, b = pts[a % n], pts[b % n]
                w = dist(a, b)
                es.append((-(b[1]-a[1])/w, (b[0]-a[0])/w))
        if len(es) == 1:
            es *= 2
        (ax, az), (bx, bz) = es
        k = max(.35, 1+ax*bx+az*bz)
        out.append((p[0]+(ax+bx)*d/k, p[1]+(az+bz)*d/k))
    return out


class Marco:
    """Local frame: u along p to q, d into the lot (towards c)."""
    def __init__(self, p, q, c):
        self.w = dist(p, q)
        self.p, self.e = p, ((q[0]-p[0])/self.w, (q[1]-p[1])/self.w)
        self.n = -self.e[1], self.e[0]
        if (c[0]-p[0])*self.n[0]+(c[1]-p[1])*self.n[1] < 0:
            self.n = self.e[1], -self.e[0]

    def __call__(self, u, d):
        return self.p[0]+self.e[0]*u+self.n[0]*d, self.p[1]+self.e[1]*u+self.n[1]*d


class Obra:
    """One building with its three distance parts. Plan points are (x, z); heights are terrain metres."""
    floor = 0

    def __init__(self, ref, name, centro):
        self.ref, self.name, self.dentro = ref, name, centro
        self.far = scene.part('Torres', f'{name} · {ref}')
        self.mid = scene.part('Ritmo de fachadas', f'Mid {name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near {name} · {ref}')
        scene.counts['edificios'] += 1

    def suelo(self, *pts):
        return min(scene.ground(*p[:2]) for p in pts)

    def cara(self, p, q, dentro=None):
        """Straight face from p to q; u runs from p whichever side it is seen from."""
        return Cara(self, p, q, dentro or self.dentro)

    def plano(self, color, pts, y, up=True, part=None):
        """Horizontal polygon at one height."""
        pts = list(pts)
        part = part or self.far
        if (area(pts) > 0) != up:
            pts.reverse()
        if len(pts) < 5:
            part.face(color, *[(*p, y) for p in pts])
            return
        for poly in polygons(Polygon(pts).buffer(0)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                t = list(tri.exterior.coords)[:3]
                if abs(area(t)) < .004:
                    continue
                if (area(t) > 0) != up:
                    t.reverse()
                part.face(color, *[(*p, y) for p in t])

    def muro(self, color, p, q, y0, y1, part=None):
        """Plain wall from the left point to the right point, seen from outside."""
        (part or self.far).face(color, (*q, y0), (*p, y0), (*p, y1), (*q, y1))

    def lienzo(self, color, pts, y0, y1, part=None):
        for p, q in zip(pts, pts[1:]):
            self.muro(color, p, q, y0, y1, part)

    def prisma(self, color, ring, y0, y1, top=None, part=None, foot=False, skip=()):
        """Closed block over a ring. skip: edges of the ring as given by ccw() left open."""
        ring = ccw(ring)
        for k, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
            if k not in skip:
                self.muro(color, p, q, y0, y1, part)
        if top is not False:
            self.plano(top or color, ring, y1, True, part)
        if foot:
            self.plano(color if foot is True else foot, ring, y0, False, part)

    def pretil(self, color, ring, y, h=1.0, thick=.25, part=None):
        """Parapet on a closed ring, with cap and inner face."""
        ring = ccw(ring)
        inside = fuera(ring, -thick, True)
        for a, b, c, d in zip(ring, ring[1:]+ring[:1], inside[1:]+inside[:1], inside):
            self.muro(color, a, b, y, y+h, part)
            self.plano(color, (a, b, c, d), y+h, True, self.mid)
            self.muro(color, c, d, y, y+h, self.mid)

    def banda(self, color, pts, y0, y1, out, back=0, closed=False, part=None, lips=None, ends=True):
        """Strip standing out metres proud of a line; lips close it to the line."""
        part, lips = part or self.far, lips or self.mid
        a, b = fuera(pts, out, closed), (fuera(pts, back, closed) if back else list(pts))
        if closed:
            a, b = a+a[:1], b+b[:1]
        for i in range(len(a)-1):
            self.muro(color, a[i], a[i+1], y0, y1, part)
            if lips is not False:
                self.plano(color, (a[i], a[i+1], b[i+1], b[i]), y1, True, lips)
                self.plano(color, (a[i], a[i+1], b[i+1], b[i]), y0, False, lips)
        if ends and not closed:
            self.muro(color, b[0], a[0], y0, y1, part)
            self.muro(color, a[-1], b[-1], y0, y1, part)

    def montantes(self, color, pts, y0, y1, step, width=.07, out=.06, part=None, closed=False):
        """Upright bars in front of a glazed line."""
        pts = list(pts)+(list(pts[:1]) if closed else [])
        for p, q in zip(pts, pts[1:]):
            w = dist(p, q)
            n = max(1, round(w/step))
            ex, ez = (q[0]-p[0])/w, (q[1]-p[1])/w
            for i in range(n+1):
                u = min(max(0, w*i/n-width/2), w-width)
                a = p[0]+ex*u-ez*out, p[1]+ez*u+ex*out
                self.muro(color, a, (a[0]+ex*width, a[1]+ez*width), y0, y1, part or self.near)

    def nervios(self, color, pts, y0, y1, step, depth=.16, width=.2, part=None, closed=False):
        """Upright ribs of wedge section on a line."""
        pts = list(pts)+(list(pts[:1]) if closed else [])
        part = part or self.near
        for p, q in zip(pts, pts[1:]):
            w = dist(p, q)
            n = max(1, round(w/step))
            ex, ez = (q[0]-p[0])/w, (q[1]-p[1])/w
            for i in range(n+1):
                u = min(max(width/2, w*i/n), w-width/2)
                a, c = (p[0]+ex*(u-width/2), p[1]+ez*(u-width/2)), (p[0]+ex*(u+width/2), p[1]+ez*(u+width/2))
                b = p[0]+ex*u-ez*depth, p[1]+ez*u+ex*depth
                self.muro(color, a, b, y0, y1, part)
                self.muro(color, b, c, y0, y1, part)

    def pilar(self, color, c, r, y0, y1, sides=10, part=None, caps=False):
        ring = ccw([(c[0]+r*cos(2*pi*k/sides), c[1]+r*sin(2*pi*k/sides)) for k in range(sides)])
        for p, q in zip(ring, ring[1:]+ring[:1]):
            self.muro(color, p, q, y0, y1, part or self.mid)
        if caps:
            self.plano(color, ring, y1, True, part or self.mid)

    def caja(self, color, ring, y0, y1, part=None):
        self.prisma(color, ring, y0, y1, None, part or self.mid, True)


class Lado(Front):
    """Straight face from a left to a right corner as seen from outside."""
    def __init__(self, t, left, right):
        super().__init__(t.far, t.near, right, left, t.floor)
        self.t, self.mid = t, t.mid


class Vuelta:
    """Part proxy for a face measured from right to left: keeps the winding outward."""
    def __init__(self, part):
        self.part = part

    def face(self, color, *points, uv=None):
        self.part.face(color, *reversed(points))


class Cara(Lado):
    """Straight face in the order of measurement. u = 0 may be the right end."""
    def __init__(self, t, p, q, c):
        self.flip = -(q[1]-p[1])*(c[0]-p[0])+(q[0]-p[0])*(c[1]-p[1]) > 0
        super().__init__(t, *((q, p) if self.flip else (p, q)))
        if self.flip:
            self.part, self.near, self.mid = Vuelta(t.far), Vuelta(t.near), Vuelta(t.mid)

    def at(self, u, y, d=0):
        return super().at(self.width-u if self.flip else u, y, d)

    def hueco(self, glass, u0, u1, y0, y1, reveal, cols=0, bar=.06, frame=FRAME, rows=(), part=None):
        """Back of an opening with its bars. The wall around it comes from Front.wall."""
        self.quad(glass, u0, u1, y0, y1, -reveal, part or self.part)
        for i in range(cols+1 if cols else 0):
            u = min(u1-bar, max(u0, u0+(u1-u0)*i/cols-bar/2))
            self.quad(frame, u, u+bar, y0, y1, .05-reveal, self.near)
        for y in rows:
            self.quad(frame, u0, u1, y, y+bar, .065-reveal, self.near)


def reflejos(t, pts, ys, glass, tones, rate, off=.05, step=3.0):
    """Panes of another tone, as the photos show blinds and reflections. Which pane is random."""
    for p, q in zip(pts, pts[1:]):
        w = dist(p, q)
        n = max(1, round(w/step))
        ex, ez = (q[0]-p[0])/w, (q[1]-p[1])/w
        for y0, y1 in ys:
            for i in range(n):
                if scene.rng.random() < rate:
                    a, b = lerp(p, q, i/n), lerp(p, q, (i+1)/n)
                    o = lambda m: (m[0]-ez*off, m[1]+ex*off)
                    t.muro((glass[0], shade(glass[1], scene.rng.choice(tones))), o(a), o(b), y0, y1, t.near)


def foot(ref):
    return [tuple(p) for p in scene.data[ref]['points'][:-1]]


def beige():
    """w416481794 and w382489831. Shaft top 100.6 ± 2.4, 22 ribbed bands at 3.14 m. Podium 20.7 to 26.8 ± 0.7, not mapped:
    its avenue corners were solved at (-434.8, -1516.5) and (-400.8, -1537.9), ± 2 m and ± 0.7 m."""
    cream, pale, dark = ('Concrete', 'ada18d'), ('Concrete', 'd8cfbd'), ('Glass', '2a2c2d')
    A = ccw(foot('w416481794'))
    t = Obra('w416481794', 'Torre beige', Polygon(A).centroid.coords[0])
    top, low, pitch = 100.6, 26.8, 3.14
    core = fuera(A, -.4, True)
    t.prisma(dark, core, low, 96.2, False)
    levels = [29.9+pitch*k for k in range(22)]                  # foot of each dark strip
    edges = [low]+[y+.55 for y in levels]
    for lo, hi in zip(edges, [*levels, top]):
        t.banda(cream, A, lo, hi, 0, -.42, True)
        t.nervios(pale, A, lo+.12, hi-.12, .62, .11, .2, closed=True)
    for p, q in zip(A, A[1:]+A[:1]):
        f = t.cara(p, q)
        for y in levels[:-1]:
            f.quad(pale, f.width/2-.5, f.width/2+.5, y, y+.55, -.1, f.near)
        n = round(f.width/1.7)
        for k in range(n+1):                                    # small piers of the last strip
            u = .3+(f.width-.9)*k/n
            f.quad(pale, u, u+.5, levels[-1], levels[-1]+.55, -.1, f.near)
    t.plano(ROOF, A, 100.0)
    t.muro(cream, A[0], A[1], 100, 100.01, t.near)
    for p, q in zip(core, core[1:]+core[:1]):
        t.muro(cream, q, p, 100, top, t.mid)

    m = Marco((-434.8, -1516.5), (-400.8, -1537.9), (-410, -1500))
    L = lambda *pts: [m(*p) for p in pts]
    box = ccw(L((0, 0), (40, 0), (40, 17.5), (13.5, 17.5), (13.5, 34.4), (0, 34.4)))
    p = Obra('w382489831', 'Podio beige', m(20, 10))
    y0, y1, y2, y3 = 20.7, 22.75, 23.85, 26.8
    glass = ('Glass', '35424b')
    p.prisma(cream, box, y0, y1, False, foot=('Concrete', 'a19a8b'))
    p.prisma(glass, fuera(box, -.5, True), y1, y2, False)
    p.prisma(cream, box, y2, y3, ROOF)
    for y, up in ((y1, True), (y2, False)):
        ring = fuera(box, -.5, True)
        for a, b, c, d in zip(box, box[1:]+box[:1], ring[1:]+ring[:1], ring):
            p.plano(cream, (a, b, c, d), y, up, p.mid)
    for a, b in zip(box, box[1:]+box[:1]):
        f = p.cara(a, b)
        hidden = a in L((40, 17.5), (13.5, 17.5)) and b in L((40, 17.5), (13.5, 17.5), (13.5, 34.4))
        if hidden:
            continue
        n = round(f.width/1.34)
        for k in range(n+1):
            u = (f.width-.3)*k/n
            f.box(pale, u, u+.3, y1, y2, -.5, .02, f.mid if k % n else f.part)
        line = [a, b]
        p.nervios(pale, line, y0+.1, y1-.1, .67, .2, .16)
        p.nervios(pale, line, y2+.1, y3-.1, .67, .2, .16)
        for y in (y0, y1-.1, y2, y3-.1):
            p.banda(pale, line, y, y+.1, .21, lips=p.near, part=p.near)
    # Banking floor in the shade of the box: ribbed band, dark glazing, oversailing slab.
    B = ccw(L((14, 1.7), (38.5, 1.7), (38.5, 16), (14, 16)))
    p.prisma(NIGHT, fuera(B, -.35, True), 17.2, 20.7, False)
    p.banda(cream, B, 19.0, 20.1, 0, -.35, True)
    face = visto(L((14, 1.7), (38.5, 1.7), (38.5, 16)), m(20, 10))
    p.nervios(pale, face, 19.05, 20.05, .8, .18, .16)
    p.montantes(('Metal', 'cfd2d0'), fuera(face, -.35), 17.2, 19, 1.75, .09, .05)
    p.banda(pale, B, 16.5, 17.2, .9, -.35, True, lips=p.mid)
    low = ccw(L((14, 2.8), (37.5, 2.8), (37.5, 16), (14, 16)))
    p.prisma(('Concrete', '8f877a'), low, 13.2, 16.5, False)
    f = p.cara(m(14, 2.8), m(37.5, 2.8))
    for a, b in ((1, 5.5), (6.5, 11), (12, 16)):                # dark garage bays below the slab
        f.quad(NIGHT, a, b, 13.6, 16.1, .05, f.mid)
    # Shop storey on Calle 3 A Sur, recessed under the box, with its blade columns.
    shop = ccw(L((3, 8.5), (13.5, 8.5), (13.5, 33.6), (3, 33.6)))
    p.prisma(('Concrete', 'b9ab90'), shop, 13.2, y0, False)
    p.prisma(('Concrete', '8c8a83'), L((1.9, 7.6), (13.4, 7.6), (13.4, 34.3), (1.9, 34.3)), 13.2, 14.75, part=p.mid)
    for a, b in ((m(3, 8.5), m(3, 33.6)), (m(3, 8.5), m(13.5, 8.5))):
        f = p.cara(a, b)
        f.quad(NIGHT, .3, f.width-.3, 14.85, 20.3, .06, f.mid)
        n = round((f.width-.6)/1.5)
        for k in range(n+1):
            f.box(('Metal', 'd5d8d6'), .3+(f.width-.68)*k/n, .38+(f.width-.68)*k/n, 14.85, 20.3, .06, .14, f.near)
        for y in (17.4, 18.9):
            f.box(('Metal', 'd5d8d6'), .3, f.width-.3, y, y+.07, .06, .13, f.near)
        if f.width > 20:
            f.quad(('Metal', '20242c'), 10.2, 15.5, 18.97, 20.2, .1, f.near)       # blank dark sign panels
            f.quad(('Metal', '5b5a62'), 2.0, 6.6, 19.2, 20.1, .1, f.near)
    for u, d in ((3.4, 2.6), (9.6, 2.6), (3.2, 33.9)):
        p.caja(cream, [m(u+a, d+b) for a, b in ((-.3, -.55), (.3, -.55), (.3, .55), (-.3, .55))], scene.ground(*m(u, d))-.2, y0)
    b = ccw(foot('w382489831'))                                # low garage block on its own outline
    g = Obra('w382489831 bajo', 'Garaje blanco', Polygon(b).centroid.coords[0])
    white = ('Concrete', 'd3d5d3')
    g.prisma(white, b, 13.3, 16.35, ROOF)
    f = g.cara(foot('w382489831')[3], foot('w382489831')[0])
    f.quad(('Metal', '4b4b4c'), .5, 4.4, 14.0, 16.0, .05, f.mid)
    for k in range(12):
        f.box(('Metal', '39393a'), .5, 4.4, 14.05+k*.16, 14.1+k*.16, .05, .09, f.near)
    f.quad(('Metal', '2f3b38'), 6.1, 7.8, 13.6, 16.0, .05, f.mid)


def oscura():
    """w416481795, w382493740 and w382498098. Seven cameras solved together: front slab 85.5 ± 1.2, west slab
    102.3 ± 1.7, upper slab 110.1 ± 1.6 behind a plain cream frame, oblique core 113.4 ± 1.6. The tops of the upper slab and the core
    stand up to 3.5 m off the mapped corners (corners ± 1.5 m). Cream lines every 2.07 m; they are sills and heads, so the storey count is not read from them."""
    F = foot('w416481795')
    cream, pale, glass = ('Concrete', 'cfc8ba'), ('Concrete', 'd9d3c7'), ('Glass', '27313a')
    white = ('Concrete', 'dcdcda')
    t = Obra('w416481795', 'Torre oscura', (-362, -1535))
    d0, d1, d2, d3, d4, d5, d6, d7, d8 = F
    P, I2 = (-376.9, -1536.0), (-369.6, -1534.5)                # west slab: front pier and where it meets the upper slab
    L1, C3, Q1 = (-367.8, -1543.2), (-349.4, -1540.6), (-345.9, -1536.3)
    U0, U1, E1 = (-355.55, -1521.2), (-371.6, -1524.2), (-358.6, -1521.75)
    K1, K2, C6, N1 = (-342.5, -1530.6), (-352.35, -1522.65), (-346.65, -1535.5), (-356.5, -1527.5)
    # Three cameras put the south-west corner of the front slab 5 m beyond the mapped one (± 1 m).
    D = (-370.6, -1540.2)
    step = 2.07

    def losa(ring, faces, low, top, piers=(1.25, 1.25), cap=1.5, tint=True):
        """Glazed slab: closed body, cream lines on the listed edges, corner piers (left, right) and a plain cream cap."""
        ring = ccw(ring)
        t.prisma(glass, ring, low, top-cap, False)
        t.banda(pale, ring, top-cap, top, .3, -.3, True)
        t.plano(ROOF, ring, top-.5)
        for p, q in zip(ring, ring[1:]+ring[:1]):
            if not any(dist(p, a)+dist(q, b) < .1 or dist(p, b)+dist(q, a) < .1 for a, b in faces):
                continue
            a, b = hacia(p, q, piers[0]), hacia(q, p, piers[1])
            y = low+.05
            while y < top-cap-.9:
                t.banda(pale, [a, b], y, y+.34, .28, ends=False)
                y += step
            for u, v in ((p, a), (b, q)):
                t.banda(pale, [u, v], low, top-cap, .36, lips=False)
            t.montantes(('Metal', '2c3134'), [a, b], low, top-cap, 1.45, .07, .05)
            reflejos(t, [a, b], [(low+.5+step*k, low+step*(k+1)) for k in range(int((top-cap-2-low)/step))], glass, (1.3, .8), .1, .025, 1.45)
    soffit, a0 = 27.0, 85.5
    losa([D, d4, d5, d6], [(D, d4), (d4, d5), (d5, d6)], 28.1, a0)
    t.banda(pale, ccw([D, d4, d5, d6]), soffit, 28.1, .36, -.3, True)
    t.plano(cream, [D, d4, d5, d6], soffit+.05, False)
    losa([P, I2, U1, E1, d0, d1], [(P, I2), (d1, P), (d0, d1), (E1, d0)], 26.0, 102.3)
    # Upper slab: the frame on the avenue side is measured, 6.5 m of blank cap, piers of 3.1 and 1.7 m.
    inner = [(-350, -1533), (-353, -1526), lerp(K2, N1, .1)]
    upper = [L1, C3, Q1, lerp(C6, N1, .1), *inner, U0, U1]
    losa(upper, [(L1, C3)], 26.05, 110.1, (3.1, 1.7), 6.5)
    for p, q in ((L1, lerp(L1, I2, .96)), ):                    # its west return, seen in the slot beside the pier
        line = visto([p, q], (-360, -1535))
        for k in range(38):
            t.banda(pale, line, 26.1+k*step, 26.44+k*step, .28, ends=False)
        t.banda(pale, visto([p, hacia(p, q, 1.2)], (-360, -1535)), 26.05, 103.6, .36, lips=False)
    for p, q in ((C3, Q1), (Q1, lerp(C6, N1, .1)), (U0, lerp(K2, N1, .1))):           # blank walls beside the core
        t.banda(pale, visto([p, q], (-358, -1531)), 26.05, 103.6, .3, lips=False)
    # Blank core, and the slit columns of its south-east face and of the walls on both sides of it.
    t.prisma(cream, ccw([K2, K1, C6, N1]), 13.3, 113.4, ROOF)
    foot_ = [P, I2, L1, C3, Q1, *inner, U0, E1, d0, d1]
    t.prisma(cream, ccw(foot_), 13.3, 26.0, False)               # no photo shows the foot of these slabs
    for p, q, u, o, hi in ((K2, K1, 8.2, .05, 108.1), (Q1, C3, 2.7, .35, 106.3), (U0, lerp(K2, N1, .1), 1.9, .35, 108.1), (Q1, C6, .4, .35, 101.8)):
        f = t.cara(p, q, (-356, -1532))
        y = 30.0
        while y+1.25 < hi:
            f.quad(NIGHT, u-.25, u+.25, y, y+1.25, o+.06, f.near)
            y += step
        f.quad(('Concrete', '8d877b'), u-.3, u+.3, 28, hi, o, f.mid)

    # Lobby below the front slab: piers, tall glazing set back, glass canopy.
    brown = ('Glass', '7d7062')
    hall = ccw([(-366.0, -1544.6), (-364.6, -1552.6), (-357.6, -1551.0), (-353.2, -1541.4)])
    t.prisma(brown, hall, 14.0, soffit, False, t.far)
    front = visto([(-366.0, -1544.6), (-364.6, -1552.6), (-357.6, -1551.0)], (-361, -1546))
    t.montantes(BLACK, front, 14.0, soffit, 2.5, .12, .1)
    for y in (17.2, 20.4, 23.6):
        t.banda(BLACK, front, y, y+.14, .1, lips=False, part=t.near)
    for c, r in ((d4, .75), (D, .6), (lerp(d4, D, .4), .45)):
        q = hacia(c, (-360, -1546), .6 if r > .5 else .1)
        ex, ez = (d5[0]-d4[0])/17, (d5[1]-d4[1])/17
        t.prisma(pale, [(q[0]+ex*a*r-ez*b*r, q[1]+ez*a*r+ex*b*r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], scene.ground(*q)-.2, soffit, False)
    canopy = [(-381.4, -1549.4), (-372.2, -1547.4), (-371.2, -1551.6), (-380.4, -1553.6)]
    t.caja(('Glass', 'b9c9c4'), canopy, 17.9, 17.98)
    for p, q in zip(canopy, canopy[1:]+canopy[:1]):
        t.near.tube(CHROME, [(*p, 17.82), (*q, 17.82)], .05, 4)
    for q in canopy:
        t.pilar(CHROME, hacia(q, (-376.3, -1550.5), .25), .07, scene.ground(*q)-.1, 17.9, 6, t.near)

    # Vestibule between lobby and podium, below the rear slab.
    t.prisma(NIGHT, ccw([(-371.4, -1541.6), (-369.5, -1542.5), (-365.5, -1544.4), (-356, -1541.2), (-356, -1531), (-372.3, -1535.6)]), 13.6, 26.05, False)
    # White wedge east of the lobby, in front of the tower (not mapped): top 27.2 ± 0.9.
    J, W, E, R = (-358.0, -1552.7), (-355.6, -1558.6), (-342.3, -1554.3), (-339.6, -1541)
    v = Obra('w416481795 este', 'Cuerpo blanco', (-348, -1550))
    wedge = ccw([J, W, E, R, d7, (-353, -1541)])
    f, g = v.cara(W, E), v.cara(W, J)
    for p, q in zip(wedge, wedge[1:]+wedge[:1]):
        if not any(dist(p, a)+dist(q, b) < .1 or dist(p, b)+dist(q, a) < .1 for a, b in ((W, E), (W, J), (E, R))):
            v.muro(white, p, q, 13.8, 27.2)
    v.plano(ROOF, wedge, 27.2)
    e = v.cara(E, R)
    f.wall(white, 0, f.width, 18.7, 27.2, [(6.4, f.width, 21.8, 24.2)], reveal=.2)
    f.quad(white, 0, 5.8, 13.8, 18.7)
    g.wall(white, 0, g.width, 13.8, 27.2, [(2.9, 6.0, 14.0, 19.3), (2.9, 5.9, 22.0, 24.1)], reveal=.2)
    e.wall(white, 0, 2.87, 18.7, 27.2, [(0, 1.2, 21.8, 24.2)], reveal=.2)
    e.quad(white, 2.87, e.width, 25.4, 27.2)
    e.wall(('Concrete', 'cdb998'), 2.87, e.width, 13.8, 25.4, [(3+2.4*k, 4.9+2.4*k, y, y+h) for k in range(4) for y, h in ((16.0, 1.3), (20.6, 1.7))], reveal=.2)
    for k in range(4):
        for y, h in ((16.0, 1.3), (20.6, 1.7)):
            e.hueco(NIGHT, 3+2.4*k, 4.9+2.4*k, y, y+h, .2, 2)
    f.hueco(NIGHT, 6.4, f.width, 21.8, 24.2, .2, 6)
    g.hueco(NIGHT, 2.9, 5.9, 22.0, 24.1, .2, 3)
    e.quad(NIGHT, 0, 1.2, 21.8, 24.2, -.2)
    warm = ('Concrete', 'd8c7a8')                                # open corner under the overhang
    f.quad(warm, 5.8, f.width+1.41, 13.8, 18.7, -2.5)
    f.part.face(white, f.at(5.8, 13.8), f.at(5.8, 18.7), f.at(5.8, 18.7, -2.5), f.at(5.8, 13.8, -2.5))
    v.plano(white, [f.at(5.8, 0)[:2], f.at(f.width, 0)[:2], f.at(f.width+1.41, 0, -2.5)[:2], f.at(5.8, 0, -2.5)[:2]], 18.7, False)
    g.quad(('Concrete', 'd8cfbd'), 2.9, 6.0, 14, 19.3, -.2)
    g.quad(BLACK, 4.9, 5.7, 14.6, 17.0, -.14, g.near)

    # Podium with the prow over w382493740: prow solved at (-393.8, -1543.8) ± 0.7, top 25.5 to 26.9.
    c0, c1, c2 = foot('w382493740')
    N, S = (-393.8, -1543.8), (-370.9, -1543.9)
    s = Obra('w382493740', 'Podio blanco', (-381, -1537))
    body = ccw([N, (-382.5, -1544.4), S, (-372.5, -1536.5), P, d1, (-392.5, -1527), (-391.6, -1535.6)])
    lo, a, b, top = 19.9, 21.9, 23.4, 25.9
    ledge = fuera(body, -.35, True)
    s.prisma(white, body, lo, a, False, foot=('Concrete', 'b9b8b4'))
    s.prisma(('Glass', '3a3232'), ledge, a, b, False)
    s.prisma(white, body, b, top, ROOF)
    for i in range(len(body)):
        q = (body[i], body[(i+1) % len(body)], ledge[(i+1) % len(body)], ledge[i])
        s.plano(white, q, a, True, s.mid)
        s.plano(white, q, b, False, s.mid)
    # The strip turns the prow for 3.5 m; the rest of the west side is white, then beige with small windows.
    w = s.cara(N, (-391.6, -1535.6))
    w.quad(white, 3.5, w.width, a, b, .01)
    w.box(white, 5.6, 6.9, 13.5, top, 0, .5, w.part, True)
    w = s.cara((-391.6, -1535.6), (-392.5, -1527))
    w.quad(('Concrete', 'd5bf98'), 0, w.width, 13.5, top, .05)
    for u in (2.2, 4.3):
        for y in (17.2, 21.8):
            w.quad(NIGHT, u, u+.9, y, y+1.0, .1, w.near)
    street = visto([N, (-382.5, -1544.4), S], P)
    s.montantes(('Metal', '2b2d2f'), fuera(street, -.35), a, b, 1.3, .08, .05)
    inner = ccw([(-391.4, -1541.6), (-382.4, -1542.3), (-371.4, -1541.8), (-373.5, -1534), (-391.5, -1530)])
    s.prisma(BLACK, inner, 13.6, lo, False)
    f = s.cara((-391.4, -1541.6), (-382.4, -1542.3))
    f.quad(NIGHT, .4, f.width-.2, 15.4, 18.2, .05, f.mid)
    for k in range(7):
        f.quad(('Metal', '6d6a63'), .4+k*1.37, .47+k*1.37, 15.4, 18.2, .1, f.near)
    h = s.cara((-382.4, -1542.3), (-371.4, -1541.8))
    h.quad(NIGHT, .2, h.width-.2, 15.2, 19.2, .05, h.mid)
    for k in range(3):
        q = lerp((-382.9, -1543.4), (-372.2, -1543.0), k/2)
        s.pilar(white, q, .3, scene.ground(*q)-.1, lo, 8)
    for k in range(4):                                          # brown entrance steps
        o = .45*k
        s.prisma(('Concrete', '7a5f50'), [(-391.8+.3*o, -1541.7), (-382.4, -1542.4), (-382.4, -1544.6+o), (-391.8+.3*o, -1543.9+o)], 13.6, 14.55+.2*k, part=s.near)
    # The mapped block w382498098 stands in the entrance drive, where photos show open paving: no building, only floor.
    # The same paving closes the forecourts that the street scene leaves open, 2 cm below its edge.
    fore = [(-386.1, -1546), (-335.4, -1576.3), (-332.4, -1550.5), (-343, -1549), (-355, -1556), (-356.5, -1548), (-366, -1543.5), (-384, -1541)]
    bank = [(-386.1, -1546), (-394.5, -1548.6), (-393, -1542), (-398.7, -1538.5), (-401.2, -1542.6), (-409.3, -1537.2), (-424, -1527.3), (-422.8, -1522),
            (-422.6, -1512), (-400, -1526), (-390, -1535), (-384, -1541)]
    floor = unary_union([Polygon(p).buffer(.25, join_style='mitre') for p in (fore, bank, foot('w382498098'))])
    scene.sheet(s.mid, ('Concrete', 'a39f95'), floor, scene.walk_y, offset=-.02)


def anexo():
    """w416481796: low annex in the service passage, about 3.9 m high (± 0.6). Its east half lies inside the west block
    of the scene santuarionacional, 10.4 m west of the church outline (± 0.8): the annex stops 2 cm before that block."""
    a, b, c, d = foot('w416481796')
    F = ccw([a, b, lerp(b, c, .49), lerp(a, d, .542)])
    t = Obra('w416481796', 'Anexo', Polygon(F).centroid.coords[0])
    wall = ('Concrete', 'd9cfba')
    y = t.suelo(*F)-.2
    t.prisma(wall, F, y, 17.9, ROOF)
    t.pretil(wall, F, 17.9, .35)
    f = t.cara(lerp(a, d, .542), a)
    f.quad(NIGHT, 1.2, 2.5, 15.9, 17.0, .05, f.near)


def omega():
    """P.H. Omega, w382498100. Nine cameras on two streets solved together, corners within 3 px: podium soffit 20.6, sign band
    to 21.8, mirror band to 24.8 (all ± 0.4); seven storeys of 3.26 m; crown from 47.6 ± 0.8 to 51.5 ± 0.9."""
    F = foot('w382498100')
    blue, violet, mirror = ('Glass', '3b8fb8'), ('Glass', '46608c'), ('Glass', '5aa3ab')
    deep, green, joint = ('Glass', '2c3c5e'), ('Glass', '4f9a7e'), ('Glass', '2f7799')
    line = ('Metal', '20262b')
    mid = Polygon(F).centroid.coords[0]
    t = Obra('w382498100', 'P.H. Omega', mid)
    low, sign, lo, hi, top = 20.6, 21.8, 24.8, 47.6, 51.5
    o, pitch = F, (47.6-24.8)/7
    levels = [lo+pitch*k for k in range(8)]
    set_ = .8                                                   # the corner stands back this far below the crown (± 0.5)

    def esquina(i, a, b, c=set_):
        """Corner i set back c metres over a metres of the edge before it and b metres of the edge after it."""
        q = o[i]
        u, v, i1, i2 = hacia(q, o[i-1], a), hacia(q, o[i+1], b), hacia(q, o[i-1], c), hacia(q, o[i+1], c)
        ex, ez, fx, fz = i1[0]-q[0], i1[1]-q[1], i2[0]-q[0], i2[1]-q[1]
        return [u, (u[0]+fx, u[1]+fz), (q[0]+ex+fx, q[1]+ez+fz), (v[0]+ex, v[1]+ez), v]

    def ranura(a, b, d):
        """Slot d metres deep between two points of a face."""
        w = dist(a, b)
        n = (b[1]-a[1])/w*d, (a[0]-b[0])/w*d
        n = n if (mid[0]-a[0])*n[0]+(mid[1]-a[1])*n[1] > 0 else (-n[0], -n[1])
        return [a, (a[0]+n[0], a[1]+n[1]), (b[0]+n[0], b[1]+n[1]), b]
    f0, f1 = hacia(o[1], o[3], 3.0), hacia(o[1], o[3], 5.0)
    oeste, norte = ranura(f0, f1, 1.6), ranura(o[10], o[12], 2.2)
    typ = esquina(0, 2.7, 2.2), esquina(4, 3.2, 2.2), esquina(9, 2.2, 3.1)
    alto = esquina(0, 4.0, 3.9), esquina(4, 5.8, 3.9), esquina(9, 3.9, 4.7)          # top storey: wider recess

    def tono(p, q, cs):
        """Blue on the faces; in a recess, violet where it looks outward and darker on the returns."""
        for s in (*cs, norte, oeste):
            if p in s and q in s:
                i, j = sorted((s.index(p), s.index(q)))
                return violet if (i, j) in (((1, 2),) if len(s) == 4 else ((1, 2), (2, 3))) else deep
        return blue
    for cs, y0, y1, slot in ((typ, lo, levels[6], oeste), (alto, levels[6], hi, [])):
        ring = ccw([*cs[0], o[1], *slot, o[3], *cs[1], o[5], o[6], o[8], *cs[2], *norte])
        for p, q in zip(ring, ring[1:]+ring[:1]):
            color = tono(p, q, cs)
            t.muro(color, p, q, y0, y1)
            if dist(p, q) > 1.6:
                t.montantes(joint if color == blue else deep, [p, q], y0, y1, 1.25, .03, .02)
        if slot:
            for y in levels[1:7]:
                t.banda(line, ring, y-.17, y+.17, .07, closed=True)
            t.plano(line, ring, y1+.17, True, t.mid)
    # Panes of green glass where the photos show them: edge, metres along it, storey.
    for p, q, a, b, k in ((o[0], o[1], 7.0, 8.3, 2), (o[0], o[1], 2.3, 3.1, 4), (o[0], o[1], 8.0, 8.8, 5), (o[9], o[10], 3.2, 4.6, 4), (o[9], o[10], 8.6, 9.6, 2), (o[3], o[4], 7.2, 8.1, 1)):
        t.cara(p, q).quad(green, a, b, levels[k]+.19, levels[k+1]-.19, .035, t.near)
    # Crown over the full outline, with its pointed bays: soffit, glazing, black cap.
    R = ccw(o)
    t.prisma(blue, R, hi+.35, top-.8, False)
    t.banda(line, R, hi, hi+.35, .08, -.3, True)
    t.banda(line, R, top-.8, top, .08, -.3, True)
    t.plano(ROOF, R, top-.35)
    t.plano(line, R, hi, False, t.far)
    for p, q in zip(R, R[1:]+R[:1]):
        t.montantes(joint, [p, q], hi+.35, top-.8, 1.25, .03, .02)
    # Mirrored boxes two storeys high under two of the bays (underside 41.1 ± 0.8). The slot below is only seen on the south-west.
    for p, q, a, b in ((o[1], o[3], .8, 6.7), (o[6], o[8], .5, 5.3)):
        a, b = hacia(p, q, a), hacia(p, q, b)
        out = fuera(visto([a, b], mid), .8)
        box, y = ccw([a, b, *(out if dist(out[0], b) < dist(out[0], a) else out[::-1])]), levels[5]
        t.prisma(('Glass', '4f9db8'), box, y, hi, False)
        t.banda(line, box, y-.12, y+.2, .07, closed=True, part=t.mid)
        t.banda(line, box, levels[6]-.08, levels[6]+.08, .06, closed=True, part=t.near)
        t.plano(line, box, y-.02, False)
        t.montantes(joint, box, y+.2, hi, 1.25, .03, .02, closed=True)

    # Mirrored podium on the mapped corners; it runs 4.6 m past the tower to the north-east and 0.8 m to the south.
    PN, PS = (-207.9, -1653.6), (-219.8, -1617.6)
    pod = ccw([o[0], o[1], o[2], o[3], PS, (-195.9, -1630.2), (-201.4, -1640.9), PN, o[10], o[11], o[12]])
    t.prisma(mirror, pod, sign, lo-.35, False)
    t.banda(line, pod, lo-.35, lo, .1, -.2, True)
    t.banda(BLACK, pod, low, sign, .1, -.2, True)
    t.plano(ROOF, pod, lo-.1)
    t.plano(('Concrete', '4a4c4e'), pod, low+.05, False)
    t.montantes(('Glass', '4a8d97'), pod, sign, lo-.35, 1.25, .03, .03, closed=True)

    # Arcade 1.9 m above the side street: dark platform, recessed shops, chrome columns under the edge of the soffit.
    gnd, floor = t.suelo(*pod)-.3, 17.9
    stone, shop = ('Concrete', '45484a'), ('Concrete', 'b3a996')
    base = ccw([hacia(o[0], mid, .4), hacia(o[1], mid, .4), hacia(o[3], mid, .7), (-224.4, -1626.0), (-217.0, -1630.5), (-201.9, -1640.6), hacia(PN, mid, .4), hacia(o[10], mid, .4), hacia(o[12], mid, .4)])
    t.prisma(stone, base, gnd, floor, ('Concrete', '8b8780'))
    inner = ccw([(-230.3, -1641.0), (-226.9, -1635.4), (-222.6, -1632.0), (-222.0, -1627.0), (-202.6, -1638.5), (-207.6, -1650.0), (-212.8, -1652.0), (-221.8, -1647.3)])
    t.prisma(shop, inner, floor, low, False)
    for p, q in zip(inner, inner[1:]+inner[:1]):
        f = t.cara(p, q)
        if f.width < 3 or lerp(p, q, .5)[0] > -207:
            continue
        f.quad(NIGHT, .3, f.width-.3, floor+.1, low-.15, .05, f.mid)
        n = round(f.width/1.5)
        for k in range(n+1):
            u = .3+(f.width-.68)*k/n
            f.box(CHROME, u, u+.08, floor+.1, low-.15, .05, .12, f.near)
    # South-west side: garage opening 2.4 m high, guard room and a second opening under a concrete lintel; windows above.
    f = t.cara(o[3], PS)
    wall, back = ('Concrete', '7d828a'), -1.1
    f.quad(wall, 0, f.width, gnd, low, back)
    for u0, u1 in ((2.7, 6.6), (9.5, 11.7)):
        f.quad(NIGHT, u0, u1, gnd, 18.5, back+.05, f.mid)
    for u0, u1 in ((2.2, 2.7), (6.6, 7.1), (9.3, 9.5)):
        f.box(wall, u0, u1, gnd, 18.5, back, back+.5, f.mid, True)
    f.box(wall, 2.2, f.width, 18.5, 18.95, back, -.05, f.part, True)
    f.quad(NIGHT, 7.4, 9.1, 17.0, 18.3, back+.05, f.mid)
    f.quad(shop, .3, f.width-.3, 19.1, low-.05, back+.05, f.mid)
    for u0, u1 in ((.5, 1.9), (3.9, 6.4), (7.6, 10.6)):
        f.quad(NIGHT, u0, u1, 19.1, low-.1, back+.1, f.near)
    t.cara(PS, (-195.9, -1630.2)).quad(wall, 0, 26, gnd, low, -.3)
    # Columns read from two cameras (within 2 m); those on the other faces repeat the spacing of the photos.
    at = lambda p, q, u: hacia(hacia(p, q, u), mid, .8)
    spots = [at(o[0], o[1], 1.8), at(o[0], o[1], 6.7), (-226.2, -1633.4), (-225.4, -1630.9), *[at(o[3], PS, u) for u in (2.2, 7.1, 11.3)],
             at(o[10], o[9], 2.6), at(o[10], o[9], 8.2), hacia(o[11], mid, 1), at(o[0], o[12], 1.6), at(o[0], o[12], 6.4)]
    for p in spots:
        y = floor if Polygon(base).buffer(.1).contains(Point(p)) else gnd
        t.pilar(CHROME, p, .3, max(y, 18.95) if p in spots[4:7] else y, low, 10)
    # Entrance under the south-west bay: landing and two flights with steel rails.
    e0, e1 = hacia(o[1], mid, .2), hacia(o[3], mid, .2)
    d = dist(e0, e1)
    f = t.cara(e0, e1)
    a, b = .5*d, .85*d
    f.box(stone, a, b, gnd, floor-.02, 0, 2.2, f.part, True)
    rise = (floor-.02-16.25)/8
    for sign_, u in ((-1, a), (1, b)):
        for k in range(7):
            q0, q1 = sorted((u+sign_*.29*k, u+sign_*.29*(k+1)))
            f.box(stone, q0, q1, gnd, floor-.02-rise*(k+1), .9, 2.2, f.mid, True)
        for dd in (.95, 2.15):
            p = [f.at(u, floor+.88, dd), f.at(u+sign_*2.05, 16.25+.95, dd)]
            t.near.tube(CHROME, p, .03, 4)
            for x in (.05, 1.95):
                y = floor+.88-(floor-16.3)*x/2.05
                t.near.tube(CHROME, [f.at(u+sign_*x, y-.9, dd), f.at(u+sign_*x, y, dd)], .025, 4)
    t.near.tube(CHROME, [f.at(a, floor+.88, 2.15), f.at(b, floor+.88, 2.15)], .03, 4)


def generali():
    """Torre Generali: w382498101 to w382498105 are one building. Parking block underside 25.5 ± 0.3, west pier 53.9 ± 0.7,
    east pier 50.5 ± 1. Plan of the glass tower fitted to both outlines in 13 cameras (all within 2 m): it bows 3 m past the
    side wall and 4.7 m past the mapped rear. Roof 131.6 and fin 133 (± 4), white box 140.5 ± 3, lower volumes 87 and 100 (± 4)."""
    s = [foot(f'w38249810{k}') for k in range(1, 6)]
    A, B, C, D = s[0][0], s[4][1], s[4][2], s[0][1]
    m = Marco(A, B, D)
    grey, pale, deep = ('Concrete', 'cbc5ba'), ('Concrete', 'c9c4ba'), ('Concrete', '6f6c66')
    t = Obra('w382498101', 'Torre Generali', m(20, 16))
    W, H = m.w, 31.9
    lo, deck, west, east = 25.5, 48.9, 53.9, 50.5
    # Closed rear part and the two blank piers.
    a0, a1 = 10.9, 35.9
    joint = ('Concrete', '9f9a92')
    t.prisma(grey, [m(0, 0), m(a0, 0), m(a0, 10), m(0, 10)], lo, west, ROOF, foot=True)
    t.prisma(grey, [m(a1, 0), m(W, 0), m(W, 17), m(a1, 17)], lo, east, ROOF, foot=True)
    t.prisma(grey, [m(0, 10), m(W, 17), m(W, H), m(0, H)], lo, deck, ROOF, foot=True)
    t.prisma(deep, [m(a0, 9.9), m(a1, 9.9), m(a1, 16.4), m(a0, 11.9)], lo, deck, ROOF, foot=True)
    for p, q, top in ((m(0, 0), m(a0, 0), west), (m(W, 0), m(W, 17), east), (m(0, 0), m(0, 10), west), (m(a1, 0), m(W, 0), east)):
        f = t.cara(p, q)
        y = lo+4.1
        while y < top-1:
            f.quad(joint, 0, f.width, y, y+.05, .02, f.near)
            y += 4.1
        if f.width > 10:
            f.quad(joint, f.width*.5, f.width*.5+.05, lo, top, .025, f.near)
    # Six open decks with bowed parapets in three waves.
    line = []
    for k in range(3):
        u0, u1 = a0+(a1-a0)*k/3, a0+(a1-a0)*(k+1)/3
        line += [(u0+(u1-u0)*i/8, .75-.55*(1-(2*i/8-1)**2)-.55*(1-((k+i/8)/1.5-1)**2)) for i in range(1 if k else 0, 9)]
    front = [m(*q) for q in line]
    front = visto(front, m(20, 9))
    pitch = (deck-.6-lo)/7
    for k in range(7):
        y = lo+pitch*k
        h = 2.45 if k == 0 else 1.3
        back = [m(a1, 9.9), m(a0, 9.9)] if dist(front[0], m(a0, .9)) < 3 else [m(a0, 9.9), m(a1, 9.9)]
        t.banda(pale, front, y, y+h, 0, -.18, ends=False)
        t.plano(('Concrete', '8d8981'), [*front, *back], y+.02, False, t.far if k in (0, 6) else t.mid)
        if k:
            t.plano(('Concrete', '8d8981'), [*fuera(front, -.18), *back], y+.35, True, t.near)
        for j in (1, 2):                                        # beam ends and columns behind the waves
            u = a0+(a1-a0)*j/3
            if k < 6:
                t.caja(pale, [m(u-.3, 1.2), m(u+.3, 1.2), m(u+.3, 2.2), m(u-.3, 2.2)], y+h, y+pitch, t.near)
        if 0 < k:
            for u in (14, 18.5, 23.4, 28, 32.5):
                t.caja(('Concrete', '9b978e'), [m(u-.15, .9), m(u+.15, .9), m(u+.15, 9.8), m(u-.15, 9.8)], y-.45, y+.02, t.near)
    for u in (a0+.15, a1-.15):
        f = t.cara(m(u, .05), m(u, 9.9), m(u-1 if u < 20 else u+1, 5))
        f.quad(('Concrete', '8a867e'), 0, f.width, lo, deck-.1, .1, f.mid)
    # Glazed stair on the east side, bowed like the tower above it.
    steel = ('Metal', '4a4f52')
    stair = visto([m(W-.2+2.6*(1-(2*k/8-1)**2), 17.5+8.5*k/8) for k in range(9)], m(20, 20))
    t.lienzo(NIGHT, stair, lo+1, 55.2)
    ends = [m(W-.2, 17.5), m(W-.2, 26)]
    t.plano(steel, [*stair, *(ends if dist(ends[0], stair[-1]) < 1 else ends[::-1])], lo+1, False)
    t.montantes(steel, stair, lo+1, 55.2, 1.1, .07, .12)
    for k in range(16):
        t.banda(steel, stair, lo+1+k*1.85, lo+1.1+k*1.85, .1, lips=False, part=t.near, ends=False)
    f = t.cara(m(0, 0), m(0, H))
    for k in range(6):
        f.quad(NIGHT, 11, 17.5, lo+2.5+pitch*k, lo+4.1+pitch*k, .05, f.mid)
    f.quad(('Metal', '2b2e33'), 1.6, 8.2, 37.5, 48.0, .12, f.mid)               # blank dark panel on the west pier

    # Shops: glazing strip, white sign band, recessed glass below.
    S = Obra('w382498103', 'Locales Generali', m(20, 16))
    gnd = S.suelo(A, B, C, D)-.3
    R = ccw([m(1.3, 1.5), m(W-5.2, 1.5), m(W-5.2, 4.3), m(W-1.2, 4.3), m(W-1.2, H-.5), m(1.3, H-.5)])
    blue = ('Glass', '35657c')
    S.prisma(blue, R, 23.1, lo, False)
    S.montantes(BLACK, R, 23.1, lo, 1.55, .09, .06, closed=True)
    band = ccw([m(.1, -.1), m(W-.1, -.1), m(W-.1, 9), m(.1, 9)])
    white = ('Concrete', 'dedcd6')
    S.prisma(white, band, 21.7, 23.1, ROOF, foot=('Concrete', 'a9a6a0'))
    f = S.cara(m(.1, -.1), m(W-.1, -.1))
    for a, b, c in ((.3, 4.6, '2c5fa3'), (W-9.2, W-6.3, '2c437f'), (W-3.4, W-.5, 'd9602f'), (W-6.0, W-3.7, 'e9e7e2')):
        f.quad(('Metal', c), a, b, 21.95, 22.9, .05, f.near)
    f = S.cara(m(W-.1, -.1), m(W-.1, 9))
    f.quad(('Metal', '2c437f'), .3, 3.3, 21.95, 22.9, .05, f.near)
    f.quad(('Metal', 'd9602f'), 5.9, 8.5, 21.95, 22.9, .05, f.near)
    # Terrace on the north-east corner, where the glazing steps back: column and glass rail on the sign band.
    S.caja(('Concrete', 'b3b0a8'), [m(W-3.3, 3.2), m(W-2.6, 3.2), m(W-2.6, 3.9), m(W-3.3, 3.9)], 23.1, lo)
    rail = visto([m(W-5.2, .15), m(W-.35, .15), m(W-.35, 4.3)], m(20, 16))
    S.lienzo(('Glass', '6fa3bb'), rail, 23.1, 24.3, S.mid)
    S.lienzo(('Glass', '6fa3bb'), [(q[0], q[1]) for q in fuera(rail, -.03)][::-1], 23.1, 24.3, S.near)
    S.banda(BLACK, rail, 24.3, 24.38, .03, -.06, part=S.near, lips=S.near)
    S.montantes(BLACK, rail, 23.1, 24.3, 1.6, .06, .03)
    G = ccw([m(1.3, 3.4), m(W-3.6, 3.4), m(W-3.6, H-.5), m(1.3, H-.5)])
    S.prisma(NIGHT, G, gnd, 23.1, False)
    S.montantes(('Metal', '8d9294'), G, gnd, 21.7, 1.6, .08, .06, closed=True)
    for u in (1.2, 8.6, 16.1, 23.6, 31, W-1.2):
        q = m(u, 1.1)
        S.caja(('Concrete', 'a7a49d'), [m(u-.35, .75), m(u+.35, .75), m(u+.35, 1.45), m(u-.35, 1.45)], gnd, 21.7)
    # Large metal canopy over the tower entrance on the east side, on two chrome columns.
    lip = [m(W+.1, 10.5), m(W+3.4, 11.4), m(W+4.3, 15.5), m(W+3.4, 20.0), m(W+.1, 21.5)]
    S.prisma(('Metal', '8f8b84'), lip, 23.3, 23.9, part=S.mid, foot=True)
    for d in (12.2, 19.6):
        S.pilar(CHROME, m(W+2.2, d), .38, scene.ground(*m(W, d))-.2, 23.3, 12)

    # Glass tower: two bowed faces that meet at a fin towards the avenue, flat rear wall.
    bow = lambda p, q, r: [(p[0]+(q[0]-p[0])*k/20+n_[0]*r*(1-(2*k/20-1)**2), p[1]+(q[1]-p[1])*k/20+n_[1]*r*(1-(2*k/20-1)**2))
                           for n_ in [((q[1]-p[1])/dist(p, q), -(q[0]-p[0])/dist(p, q))] for k in range(21)]
    oeste = bow((22.0, 3.8), (15.5, 33), -4.0)
    este = bow((22.9, 2.7), (37.1, 36.6), 12.0)
    lens = [*oeste, *este[::-1]]
    G = lambda pts: [m(*q) for q in pts]
    slab, top = 55.2, 131.6
    g = Obra('w382498104', 'Torre de cristal', m(25, 18))
    sky, skin = ('Glass', '4386a8'), ('Glass', '2f74b4')
    thin, thin2, rear = ('Glass', '2f6886'), ('Glass', '1f5689'), ('Concrete', 'a4abb0')
    body = ccw(G(lens))
    g.prisma(sky, body, slab, top, ROOF, foot=BLACK)
    g.banda(BLACK, body, slab, slab+.8, .35, -.1, True)
    foot_ = ccw([q for q in fuera(body, -1.0, True)])
    g.prisma(NIGHT, foot_, deck-.5, slab, False)                # glazing set back below the black slab
    g.montantes(('Metal', '6b7478'), foot_, deck, slab, 1.6, .06, .05, closed=True)
    # Lower volumes: flat fronts 4 m wide to the avenue, sharp corners, sides that die into the bow.
    lado_o = [q for q in fuera(oeste, .5) if q[1] > 13]
    lado_e = [q for q in fuera(este, -.5) if q[1] > 10.5]
    cajas = (([(20.5, 3.9), (16.4, 3.9), *lado_o], [(17, 31), (20.5, 9)], 87.0, deck+.05),
             ([(30.4, 5.6), (36.8, 5.6), *lado_e], [(35, 33), (36, 20), (31.5, 9)], 100.0, slab))
    for path, inner, cap, y0 in cajas:
        ring = G([*path, *inner])
        g.prisma(skin, ring, y0, cap, ROOF, foot=BLACK if y0 == slab else ('Concrete', '8a8f93'))
        line = visto(G(path), m(26, 18))
        if y0 == slab:
            g.banda(BLACK, line, slab-.05, slab+.75, .35, -.1)
        y = slab+.5 if y0 < slab else slab+4.4
        while y < cap-1:
            g.banda(thin2, line, y, y+.12, .05, lips=False, part=g.mid, ends=False)
            g.banda(thin2, line, y+1.25, y+1.32, .05, lips=False, part=g.near, ends=False)
            y += 3.9
    for path, cap in ((oeste, 87.0), (este, 100.0)):
        line = visto(G(path), m(26, 18))
        y = slab+.5+3.9
        while y < top-1:
            cut_ = line if y > cap else visto(G([q for q in path if q[1] < (9 if path is oeste else 7)]), m(26, 18))
            g.banda(thin, cut_, y, y+.12, .05, lips=False, part=g.mid, ends=False)
            g.banda(thin, cut_, y+1.25, y+1.32, .05, lips=False, part=g.near, ends=False)
            y += 3.9
    grey = ('Concrete', '87888b')
    g.prisma(grey, G([(21.5, 2.0), (22.9, 2.0), (22.9, 4.2), (21.5, 4.2)]), deck-.5, 133.0)
    f = g.cara(m(15.5, 33), m(37.1, 36.6), m(25, 18))
    f.quad(rear, 0, f.width, slab+.8, top, .06)
    g.prisma(('Concrete', 'e6e5e1'), G([(25, 15), (34, 15), (34, 26), (25, 26)]), top, 140.5, part=g.far)
    g.far.tube(('Metal', 'b5563f'), [(*m(28, 17.5), 140.5), (*m(28, 17.5), 152)], [.16, .05], 4)


def afra():
    """AFRA, w382498106. Lower block 23.1 ± 0.3 to 39.1 ± 0.4 with five rows at 2.62 m; office tower on top, six storeys
    of 3.75 m to 62 ± 1.5, its west face flush with the outline within 1 m, corner radius 5 ± 1 m. The east side has two stacks
    of terraces about 3 m behind the outline with a stepped middle. Estimated: depth of the west recess, pergola and plants."""
    F = foot('w382498106')
    m = Marco(F[3], F[0], F[1])                                # u from the east corner along the avenue
    W, H = m.w, 29.9
    cream, tan, teal = ('Concrete', 'ece6da'), ('Concrete', 'c9b193'), ('Glass', '2d5560')
    t = Obra('w382498106', 'AFRA', m(12, 14))
    lo, top = 23.1, 39.1
    rows = [25.0+2.62*k for k in range(5)]
    f = t.cara(m(0, 0), m(W, 0))
    decks = [(.35, 13, y, y+.95) for y in rows]
    wins = [(14.5, 18.7, y+.1, y+1.45) for y in rows]
    f.wall(cream, 0, W, lo, 38.2, decks+wins, reveal=.3)
    f.quad(cream, 13, W, 38.2, top)
    for a, b, c, d in decks:
        f.quad(NIGHT, a, b, c, d, -.3)
    for a, b, c, d in wins:
        f.hueco(teal, a, b, c, d, .3, 3)
    e = t.cara(m(0, 0), m(0, H))
    rust = ('Metal', 'a5948a')
    for h, gaps in ((f, ((1.5, 5.0), (5.8, 9.1), (10.0, 13.1))), (e, ((.6, 2.9), (3.9, 6.4), (7.3, 9.6), (10.9, 13.0), (14.1, 17.0)))):
        u = 0                                                   # parapet: narrow piers and barred openings
        for a, b in (*gaps, (13.3 if h is f else H, 0)):
            h.box(cream, u, a, 38.2, top, -.3, 0, h.mid, True)
            for k in range(4 if b else 0):
                h.quad(rust, a, b, 38.3+.22*k, 38.38+.22*k, -.12, h.near)
            u = b
    g = t.cara(m(W, 0), m(W, H))
    gw = [(a, b, y+.1, y+1.45) for y in rows for a, b in ((6.5, 11.5), (14, 17.5))]
    gd = [(19.2, 25.6, y, y+.95) for y in rows]
    g.wall(cream, 0, H, lo, top, gw+gd, reveal=.3)
    for a, b, c, d in gw:
        g.hueco(teal, a, b, c, d, .3, 3)
    for a, b, c, d in gd:
        g.quad(NIGHT, a, b, c, d, -.3)
    g.quad(('Concrete', 'd8bd62'), 25.9, 27.2, lo, top, .03, g.mid)
    for p, q in ((m(0, H), m(0, 0)), (m(W, H), m(0, H))):       # blank east wall; rear not seen
        h = t.cara(p, q)
        h.quad(cream, 0, h.width, lo, top if p == m(W, H) else 38.2)
    ring = [m(0, 0), m(W, 0), m(W, H), m(0, H)]
    t.plano(ROOF, ring, 38.2)
    t.plano(('Concrete', 'b9ae9c'), ring, lo, False)
    f.quad(NIGHT, 14.5, 20.6, 38.3, 38.85, .04, f.mid)          # slits under the curved corner
    g.quad(NIGHT, 5.0, 8.4, 38.3, 38.85, .04, g.mid)

    # Ground storey behind the overhang: arcade with black awnings, brown piers on the side street.
    gnd = t.suelo(*ring)-.3
    inner = [m(1, 2.4), m(W-3.2, 2.4), m(W-3.2, H-1), m(1, H-1)]
    t.prisma(tan, inner, gnd, lo, False)
    f = t.cara(m(1, 2.4), m(W-3.2, 2.4))
    sill = scene.ground(*m(12, 2))
    for k in range(7):
        u = 1.0+2.5*k
        f.quad(NIGHT, u, u+1.5, sill+.2, 22.0, .05, f.mid)
        f.wedge(BLACK, u-.15, u+1.65, 22.3, 21.3, .05, .95, .05, f.mid)
        f.box(('Concrete', 'e2d8c5'), u+1.65, u+2.2, sill, 22.5, 0, .2, f.mid)
    f.quad(('Metal', 'b08f3e'), 7.2, 12.8, 22.35, 22.95, .12, f.near)          # blank gold sign
    f.quad(NIGHT, 18.6, 20.9, sill+.2, 22.3, .05, f.mid)
    brown = ('Concrete', '8a6a4c')
    g = t.cara(m(W-3.2, 2.4), m(W-3.2, H-1))
    for a, b in ((4, 9), (10, 15), (16, 23)):
        g.quad(NIGHT, a, b, scene.ground(*m(W, a))+.1, 22.6, .05, g.mid)
    for d in (2.0, 9.5, 15.6, 22.5):
        t.caja(brown, [m(W-1.6, d-.45), m(W-.7, d-.45), m(W-.7, d+.45), m(W-1.6, d+.45)], gnd, lo)
    lip = [m(W-3.2, 8.2), m(W-.4, 8.2), m(W+.5, 9.5), m(W+.5, 13.5), m(W-.4, 14.8), m(W-3.2, 14.8)]
    t.prisma(('Concrete', 'e1d8c8'), lip, 21.9, 22.8, part=t.mid, foot=True)

    # Office tower.
    o = Obra('w382498106 torre', 'Oficinas AFRA', m(13, 12))
    x, R = W-.1, 5.0
    bend = [(x-R+R*sin(pi/2*k/10), .1+R-R*cos(pi/2*k/10)) for k in range(11)]
    E, N, M = 4.0, 2.6, 5.6                                     # east wall, north wall of the terraces, recessed middle
    plan = [(13.3, .1), *bend, (x, 19.5), (x-2.6, 19.5), (x-2.6, 22.6), (x, 22.6), (x, 29.6), (E, 29.6), (E, 22.6), (M, 22.6), (M, 13), (E, 13), (E, N), (13.3, N)]
    shell = ccw([m(*q) for q in plan])
    base, cap = 38.2, 62.0
    levels = [39.55+3.72*k for k in range(6)]
    o.prisma(cream, shell, base, cap, ROOF)
    o.pretil(cream, shell, cap, .55)
    f = o.cara(m(13.3, .1), m(x-R, .1))
    w = o.cara(m(x, 0), m(x, 29.6))
    curve = visto([m(*q) for q in [*bend, (x, R+.9)]], m(12, 12))
    for y in levels:
        f.quad(teal, 1.2, 4.9, y, y+1.35, .05, f.mid)
        for k in range(4):
            f.quad(FRAME, 1.2+1.21*k, 1.27+1.21*k, y, y+1.35, .09, f.near)
        for a, b in ((7.2, 12.0), (15, 18.6), (24, 28.4)):
            w.quad(teal, a, b, y, y+1.35, .05, w.mid)
            for k in range(4):
                w.quad(FRAME, a+(b-a-.07)*k/3, a+.07+(b-a-.07)*k/3, y, y+1.35, .09, w.near)
        o.banda(teal, curve, y, y+1.35, .05, lips=False, part=o.mid, ends=False)
        o.banda(cream, curve, y-.12, y, .12, part=o.near)
        o.banda(cream, curve, y+1.35, y+1.47, .12, part=o.near)
    # Terraces on the east half: green glazing between projecting cream slabs.
    green, dark = ('Glass', '5f9a80'), ('Glass', '2f3a40')
    north = visto([m(13.3, N), m(E, N), m(E, 13)], m(12, 12))
    south = visto([m(E, 22.6), m(E, 29.6)], m(12, 26))
    for edge in (north, south):
        for k, y in enumerate([*levels, 61.55]):
            o.banda(cream, edge, y-.55, y+.25 if k < 6 else y+.45, 1.25, part=o.far if k in (0, 6) else o.mid, lips=o.mid if k < 6 else o.far)
            if k < 6:
                o.banda(green if (k+(edge is south)) % 2 == 0 else dark, edge, y+.25, y+3.17, .05, lips=False, part=o.mid, ends=False)
                o.montantes(FRAME, edge, y+.25, y+3.17, 1.45, .07, .09)
                o.banda(RAIL, edge, y+1.0, y+1.06, 1.2, lips=False, part=o.near, ends=False)
    # Middle of the east side: three upper storeys step out with four small windows each, the lower ones have one.
    for k, y in enumerate([*levels, 61.55]):
        end = 19.2 if k >= 3 else 16.6
        o.banda(cream, visto([m(E, 13), m(E, end)], m(12, 15)), y-.55, y+.05 if k < 6 else 62, 1.25 if k >= 3 else .6, part=o.mid)
        o.banda(cream, visto([m(M, end), m(M, 22.6)], m(12, 15)), y-.3, y+.05, .5, part=o.near)
        if k < 6:
            o.prisma(cream, [m(E, 13), m(M, 13), m(M, end), m(E, end)], y+.05, [*levels, 61.55][k+1]-.55, False, o.mid)
            e = o.cara(m(E, 13), m(E, end))
            for a, b in [(.7+1.4*i, 1.6+1.4*i) for i in range(4)] if k >= 3 else [(.5, 3.0)]:
                e.quad(NIGHT, a, b, y+1.5, y+2.4, .05, e.near)
    o.plano(cream, [m(E, 13), m(M, 13), m(M, 22.6), m(E, 22.6)], cap-.05)
    # Roof pergola along the east edge, with plants behind the north edge.
    wood = ('Metal', 'c98f78')
    for d in (2.2, 6.2, 10.2, 14.2):
        for u in (3.4, 6.2):
            o.caja(wood, [m(u, d), m(u+.14, d), m(u+.14, d+.14), m(u, d+.14)], cap, 64.0, o.near)
    for u in (3.35, 6.15):
        o.caja(wood, [m(u, 1.8), m(u+.2, 1.8), m(u+.2, 14.8), m(u, 14.8)], 64.0, 64.2, o.mid)
    for k in range(27):
        d = 1.9+.48*k
        o.caja(wood, [m(2.9, d), m(6.8, d), m(6.8, d+.1), m(2.9, d+.1)], 64.2, 64.36, o.near)
    for u, d, a, h in ((8.0, 2.4, .8, 2.1), (9.3, 2.6, .9, 2.6), (10.6, 2.3, .7, 1.8), (11.9, 2.6, .8, 2.2)):
        leaf = [m(u+a*cos(pi/3*i), d+a*.7*sin(pi/3*i)+.6) for i in range(6)]
        tip = [m(u+a*.45*cos(pi/3*i), d+a*.3*sin(pi/3*i)+.6) for i in range(6)]
        for y, z, s in ((cap+.05, cap+h*.7, leaf), (cap+h*.7, cap+h, tip)):
            o.prisma(('Foliage', '7d8a45'), s, y, z, part=o.near)
    o.prisma(('Concrete', 'd9d3c7'), [m(12, 11), m(18, 11), m(18, 18), m(12, 18)], cap, 64.2, part=o.far)


RAIL = ('Metal', '6d7476')


def pabellon():
    """w1466778039: louvred pavilion on the west half, 24.5 ± 1, and a cream building on the east half, 36 ± 1.5."""
    F = foot('w1466778039')
    m = Marco(F[0], F[1], F[2])
    W, H = m.w, 23.6
    t = Obra('w1466778039', 'Pabellón', m(10, 12))
    green, dark = ('Concrete', '4a5a4c'), ('Metal', '2b2826')
    gnd = t.suelo(*F)-.3
    t.prisma(('Concrete', '55574f'), [m(1, 5), m(20.5, 5), m(20.5, H), m(1, H)], gnd, 23.6, ROOF)
    f = t.cara(m(1, 5), m(20.5, 5))
    f.box(green, 5.2, 17.0, 22.2, 23.0, 0, .35, f.part, True)
    for a, b in ((5.2, 6.2), (8.6, 9.4), (13.2, 14.0), (16.2, 17.0)):
        f.box(green, a, b, gnd, 22.2, 0, .35, f.mid, True)
    for a, b in ((6.2, 8.6), (9.4, 13.2), (14.0, 16.2)):
        f.quad(NIGHT, a, b, gnd+.5, 22.2, .06, f.mid)
    # Pergola of horizontal louvres on dark posts.
    for d in (1.0, 4.9):
        for k in range(8):
            u = 1.2+k*2.72
            t.caja(dark, [m(u-.08, d-.08), m(u+.08, d-.08), m(u+.08, d+.08), m(u-.08, d+.08)], gnd, 24.5, t.mid)
    g = t.cara(m(1, 1), m(20.5, 1))
    for k in range(9):
        y = 22.9+k*.19
        g.box(dark, 0, g.width, y, y+.07, 0, .05, g.mid if k in (0, 8) else g.near, True)
    for k in range(26):
        u = .1+k*.77
        t.near.face(dark, *[(*m(1+u+a, d), 24.5) for a, d in ((0, 1), (.06, 1), (.06, 4.9), (0, 4.9))])
        t.near.face(dark, *[(*m(1+u+a, d), 24.5) for a, d in ((0, 4.9), (.06, 4.9), (.06, 1), (0, 1))])
    f.box(dark, 0, f.width, 24.35, 24.5, 0, .1, f.mid, True)
    for o in (0, 15.2):                                         # sloping dark canopies at both ends
        q = [m(-.3+o, .6), m(5.2+o, .6), m(5.2+o, 5.2), m(-.3+o, 5.2)]
        hs = (24.1, 24.6, 24.9, 24.4)
        ring = [(*a, h) for a, h in zip(q, hs)]
        ring = ring if area([a[:2] for a in ring]) > 0 else ring[::-1]
        t.mid.solid(dark, [(x, z, h-.1) for x, z, h in ring], ring)

    b = Obra('w1466778039 este', 'Edificio crema', m(32, 12))
    white, trim, glass = ('Concrete', 'ddd8cc'), ('Concrete', 'b5564a'), ('Glass', '35524c')
    a0 = 22.8
    B = [m(a0, .6), m(W, .6), m(W, H), m(a0, H)]
    b.prisma(('Concrete', 'c9bd9a'), [m(a0+.6, 6.2), m(W-.5, 6.2), m(W-.5, H), m(a0+.6, H)], gnd, 25.6, False)
    f = b.cara(m(a0+.6, 6.2), m(W-.5, 6.2))
    for k in range(4):
        f.quad(NIGHT, 1+4.2*k, 4.2+4.2*k, 23.3, 24.5, .05, f.mid)
    for u in (a0+.5, a0+6.5, a0+12.5, W-.6):
        b.caja(('Concrete', 'b9ad8c'), [m(u-.25, 1.0), m(u+.25, 1.0), m(u+.25, 1.6), m(u-.25, 1.6)], scene.ground(*m(u, 1))-.2, 25.6)
    R = ccw(B)
    b.prisma(white, R, 25.6, 27.2, False, foot=True)
    b.prisma(glass, fuera(R, -.25, True), 27.2, 29.7, False)
    b.prisma(white, R, 29.7, 31.4, ROOF)
    for y in (27.2, 31.4):
        b.banda(trim, R, y-.14, y, .07, closed=True)
    b.plano(white, R, 29.7, False, b.mid)
    b.plano(white, R, 27.2, True, b.mid)
    b.montantes(FRAME, fuera(R, -.25, True), 27.2, 29.7, 1.5, .06, .05, closed=True)
    top = ccw([m(a0+11.5, .6), m(W, .6), m(W, H), m(a0+11.5, H)])
    b.prisma(white, top, 31.4, 36.0, ROOF)
    b.prisma(white, [m(a0, 5), m(a0+11.5, 5), m(a0+11.5, H), m(a0, H)], 31.4, 33.4, ROOF)
    b.banda(trim, top, 35.8, 36.0, .07, closed=True)
    e = b.cara(m(W, .6), m(W, H))
    e.quad(glass, 1.2, 17, 31.6, 35.5, .05, e.mid)
    for k in range(11):
        e.quad(FRAME, 1.2+1.57*k, 1.27+1.57*k, 31.6, 35.5, .09, e.near)
    for y in (32.8, 34.2):
        e.quad(FRAME, 1.2, 17, y, y+.07, .1, e.near)


def globus():
    """Plaza Globus, w382493737. Solved from nine cameras: top of the colonnade 52.4 ± 1.7, underside of the wings 39 ± 1.
    Two wings project: the north one 9 m beyond the mapped outline, its corners at (-66.2, -1754.6) and (-74.4, -1749.6).
    Two cameras give the clay corner (-57.1, -1751.1), the clay wall 3.6 m wide, the fold of the glazing at (-65.9, -1752.4) and the
    white rear wall to 55.4 ± 1 with a glazed strip to 58 ± 1. Estimated: depth of that top storey. The south faces are plain."""
    F = foot('w382493737')
    g0, g1, g2, g3, g4, g5, g6, g7 = F
    W5 = dist((-56.1, -1747.2), g5)
    teal, blue, dark = ('Glass', '367f74'), ('Glass', '36859c'), ('Glass', '2c5470')
    white, clay = ('Concrete', 'dfdcd4'), ('Concrete', 'c0603d')
    t = Obra('w382493737', 'Plaza Globus', (-61, -1732))
    EO, L, V, V2, S = (-66.2, -1754.6), (-74.4, -1749.2), (-70.8, -1740.6), (-59.5, -1745.9), (-76.4, -1724.9)
    E2, E3, B = (-57.1, -1751.1), (-56.1, -1747.2), (-65.4, -1752.6)
    plan = ccw([EO, L, V, g1, g2, g3, g4, g5, E3, V2])     # storeys with both notches
    first = ccw([EO, L, V, g1, g2, g3, g4, g5, E3, E2, B])    # lowest upper storey also fills the east notch
    lo = 39.0
    gnd = t.suelo(*F)-.4

    def planta(ring, y0, y1, glass, slab=.35, step=1.5, sill=0):
        """Storey with a white slab at its foot and recessed glazing."""
        t.banda(white, ring, y0, y0+slab, .35, -.3, True)
        t.prisma(glass, ring, y0+slab, y1, False)
        t.montantes(FRAME, ring, y0+slab, y1, step, .06, .05, closed=True)
        for a, b in ((y0+slab, y0+slab+sill), (y1-sill*.8, y1)) if sill else ():          # dark spandrels
            t.banda(('Glass', '222e36'), ring, a, b, .03, closed=True, lips=False, part=t.mid)
    t.plano(white, fuera(first, .35, True), lo, False)
    planta(first, lo, 42.9, blue, sill=.75)
    t.plano(ROOF, first, 42.95)
    planta(plan, 42.9, 46.9, dark, sill=.6)
    rail = visto([E2, B], V2)                                  # glass rail of the terrace on the oblique storey
    t.banda(('Glass', '8fb5b0'), hacia(*rail, .05) and rail, 43.0, 43.95, -.1, lips=False, ends=False)
    t.banda(FRAME, rail, 43.95, 44.02, -.07, -.14, part=t.near)
    planta(plan, 46.9, 51.8, ('Glass', '2a4a50'), .35, 9)
    t.banda(white, plan, 51.8, 52.4, .33, -.3, True)
    t.plano(ROOF, plan, 52.3)
    for p, q in zip(plan, plan[1:]+plan[:1]):                   # white colonnade of the top storey
        if Point(lerp(p, q, .5)).distance(Point(-57, -1726)) < 12 and p[1] > -1736:
            continue
        f = t.cara(p, q)
        n = max(2, round(f.width/1.45))
        for k in range(n+1):
            u = (f.width-.35)*k/n
            f.box(white, u, u+.35, 47.5, 51.8, .05, .3, f.mid)
    # Penthouse: a quarter vault, high at the front of the north wing, and glass boxes behind.
    a, c, d, e = lerp(EO, L, .03), lerp(EO, L, .97), V, V2
    n = 9
    curve = lambda p, q: [(*lerp(p, q, k/n), 52.4+3.7*(1-(k/n)**2.6)**.5) for k in range(n+1)]
    one, two = curve(a, e), curve(c, d)
    up = [(x, z, h+.35) for x, z, h in one], [(x, z, h+.35) for x, z, h in two]
    t.muro(teal, *visto([a, c], d), 52.4, 56.1)
    t.montantes(FRAME, visto([a, c], d), 52.4, 56.1, 1.5, .07, .05)
    for low, high, other in ((one, up[0], c), (two, up[1], a)):
        for p, q, s in zip(low, low[1:], high[1:]):
            h = {p[:2]: p[2], q[:2]: q[2]}
            i, j = visto([p[:2], q[:2]], other[:2])
            t.far.face(teal, *[v for v in ((*i, 52.4), (*i, h[i]), (*j, h[j]), (*j, 52.4))][::-1])
            t.mid.face(white, *[(*i, h[i]), (*i, h[i]+.35), (*j, h[j]+.35), (*j, h[j])][::-1])
    for pts, other in ((one, c), (two, a)):                     # mullions of the gables
        for k in range(1, n):
            p, q = visto([pts[k-1][:2], pts[k][:2]], other[:2])
            i = pts[k][:2]
            j = hacia(i, p if q == i else q, .08)
            t.montantes(FRAME, visto([i, j], other[:2]), 52.4, pts[k][2], 9, .07, .05)
    for k in range(n):
        for pts, color, part, top_ in (((up[0][k], up[1][k], up[1][k+1], up[0][k+1]), white, t.far, True), ((one[k], two[k], two[k+1], one[k+1]), white, t.mid, False)):
            flat = [p[:2] for p in pts]
            part.face(color, *(pts if (area(flat) > 0) == top_ else pts[::-1]))
    t.banda(white, visto([a, c], d), 56.1, 56.45, .45, -.1)
    u5 = lambda u, d: (hacia(E3, g5, u)[0]-.853*d, hacia(E3, g5, u)[1]+.524*d)          # from E3 along the rear wall, inwards
    attic = [u5(0, 0), u5(W5, 0), u5(W5, 4.5), u5(0, 4.5)]
    t.prisma(white, attic, 52.4, 55.3, False)
    t.cara(attic[0], attic[3], g5).quad(('Glass', '20302f'), 0, 4.5, 52.4, 55.3, .05)
    t.plano(ROOF, attic, 55.35)
    strip = ccw([u5(.1, .1), u5(18.8, .1), u5(18.8, 3.6), u5(.1, 3.6)])
    t.prisma(teal, strip, 55.4, 57.85, False)
    t.montantes(FRAME, strip, 55.4, 57.85, 1.3, .06, .05, closed=True)
    t.caja(white, [u5(-.2, -.45), u5(18.8, -.45), u5(18.8, 3.9), u5(-.2, 3.9)], 57.85, 58.0, t.far)
    t.pilar(white, u5(23.5, 2.6), 2.0, 55.4, 58.2, 14, t.mid, True)                     # round white tank
    west = ccw([lerp(V, g1, .1), lerp(V, g1, .97), lerp(g1, g2, .8), (-61.5, -1726)])
    t.prisma(teal, west, 52.4, 56.6, ROOF)
    t.montantes(FRAME, west, 52.4, 56.6, 1.5, .07, .05, closed=True)
    t.banda(white, west, 56.6, 56.9, .2, -.2, True)

    # Two-storey glass drum between clay bands, radius 17.9 m.
    cx, cz, r = -57.5, -1733.5, 17.9
    G, K = (-60.6, -1751.5), (-65.9, -1752.3)                    # flat glazing between clay wall and fold
    arc = [(cx+r*cos(w), cz+r*sin(w)) for w in [(-131-87*k/26)*pi/180 for k in range(27)]]
    arc = [K, *[lerp(K, arc[0], k/3) for k in (1, 2)], *arc]
    drum = ccw([E2, G, *arc, g2, g3, g4, g5, E3])
    line = visto([G, *arc], (cx, cz))
    t.lienzo(teal, line, 28.6, lo)
    t.plano(('Concrete', 'cfcac0'), drum, 28.6, False)
    t.banda(clay, line, 28.6, 30.4, .5, lips=t.mid)
    t.banda(white, line, 28.3, 28.6, .65)
    t.banda(clay, line, 37.8, lo, .25, lips=t.mid)
    plain = visto([G, K], (cx, cz))                             # transoms on the north side, folded glazing on the west
    for y in (32.0, 32.6, 33.2, 33.9, 34.5):
        t.banda(FRAME, plain, y, y+.12, .08, lips=False, part=t.near, ends=False)
    t.montantes(FRAME, plain, 30.4, 37.8, 1.9, .07, .06)
    line = visto(arc, (cx, cz))
    zig = []                                                    # folded edge below the upper clay band and above the lower one
    for k, (p, q) in enumerate(zip(line, line[1:])):
        u = fuera([p, q], .9)
        zig += [p, lerp(u[0], u[1], .5)]
    zig.append(line[-1])
    for k in range(len(zig)-1):                                 # glazing folded in plan, light and dark by turns
        t.muro(('Glass', '3a6b5b') if k % 2 else ('Glass', '1d3833'), *[hacia(a, (cx, cz), -.02) if i % 2 == 0 else hacia(a, (cx, cz), .35) for i, a in ((k, zig[k]), (k+1, zig[k+1]))], 30.65, 37.5, t.mid)
    for y in (30.4, 37.5):
        for k in range(0, len(zig)-1, 2):
            for up_ in (True, False):
                t.plano(white, (zig[k], zig[k+1], zig[k+2]), y+(.25 if up_ else 0), up_, t.near)
            t.muro(white, zig[k], zig[k+1], y, y+.25, t.near)
            t.muro(white, zig[k+1], zig[k+2], y, y+.25, t.near)
    # Side and rear walls.
    rear = ('Concrete', 'efede7')
    flank = [(g2, g3), (g3, g4), (g4, g5)]                      # south faces: no photo shows them
    for p, q, c_, a_, b_ in ((arc[-1], g2, clay, gnd, 39.0), (E2, G, clay, 28.6, 39.0), (E3, E2, clay, 28.6, 43.4), (E3, g5, rear, gnd, 55.4), *[(p, q, rear, gnd, 52.35) for p, q in flank]):
        f = t.cara(p, q)
        o = .4 if c_ == rear else 0                             # thick walls meet at the corners
        f.quad(c_, -o*((p, q) != (E3, g5)), f.width+o*((p, q) != (E3, E2)), a_, b_, .4 if o or b_ == 43.4 else .05)
        if (p, q) == (E2, G):                                   # returns that close the corners
            f.quad(clay, -.42, 0, a_, 43.4, .05)
            f.quad(clay, -.42, 0, 39.0, 43.4, .37)
        if (p, q) == (E3, E2):
            f.quad(rear, -.42, 0, gnd, 55.4, .06)
        if b_ == 55.4:                                          # two columns of large balconies; the south end is blank
            f.quad(rear, 0, f.width, 52.4, b_, .1, Vuelta(f.part))
            for u, v, n in ((2.3, 8.0, 3), (10.5, 17.5, 5)):
                for y in [51.6-3.9*k for k in range(n)]:
                    f.quad(NIGHT, u+.1, v-.1, y+1.1, y+2.7, .45, f.mid)
                    f.box(rear, u, v, y-.9, y+1.15, .4, 1.6, f.mid, True)
                    f.quad(('Concrete', 'd8d5cd'), u+2.3, u+2.7, y+1.1, y+2.7, .5, f.near)

    # Double-height ground storey, recessed, with chrome columns.
    inner = ccw([(-69.5, -1738.2), (-68.5, -1746), (-60.2, -1748.2), (-57.0, -1746.0), g5, g4, g3, (-66.5, -1716.5)])
    t.prisma(('Glass', '23403c'), inner, gnd, 28.6, False)
    t.montantes(FRAME, inner, gnd, 28.6, 1.7, .07, .05, closed=True)
    t.banda(FRAME, inner, 24.3, 24.45, .07, closed=True, lips=False, part=t.near)
    for k in range(6):
        w = (-98-21*k)*pi/180
        c = cx+(r-1.6)*cos(w), cz+(r-1.6)*sin(w)
        t.pilar(CHROME, c, .42, scene.ground(*c)-.2, 26.3, 12)
        t.pilar(white, c, .34, 26.3, 28.6, 10)


def columnas():
    """w1466778033, the building on round columns beside P.H. Omega. Four cameras: underside 20.3 ± 0.5, top 31.1 ± 1.1, corners
    within 2 m of the outline. Openings read on the street face, ± 0.5 m. Estimated: pierced panel.
    Under the building, measured from the face: four panoramas solved together on shared points. Row of columns 3.7 ± 0.4 m,
    wide pier 3.4 to 5.3, entrance wall 11.2 and 12.5 ± 0.5, north block 7.2 ± 0.4, open south end 3.6 ± 0.4; along the face ± 1 m.
    Floor: level with the sidewalk of `cruzherrera` along the street face, 0.61 m over the grade. Photos show the dark drive
    running in at the south end, the porch one step up, the kerbed island at two columns and two white planters. Estimated:
    step heights, depth of the drive, leaves."""
    a, b, c, d = foot('w1466778033')
    m = Marco(d, a, c)                                          # u from the south end of the street face
    W, H = m.w, dist(a, b)
    cream, brown, shade_ = ('Concrete', 'cdc8bb'), ('Concrete', '5f4a40'), ('Concrete', '26231f')
    t = Obra('w1466778033', 'Edificio de columnas', m(W/2, H/2))
    lo, top = 20.3, 31.1
    ring = [d, a, b, c]
    gnd = t.suelo(*ring)-.3
    f = t.cara(m(0, 0), m(W, 0))
    # u0, u1, foot and head of the opening, kind: louvres, stepped pierced panel, long slot
    bays = [(0, 10.2, 0, 0), (10.2, 19.0, 21.0, 22.2), (19.0, 19.8, 0, 0), (19.8, 21.8, 20.55, 21.9), (21.8, 28.9, 20.55, 24.5),
            (28.9, 30.7, 20.55, 26.7), (30.7, 32.1, 26.1, 26.7), (32.1, 37.8, 26.0, 26.7), (37.8, W, 0, 0)]
    last = (0, 0)
    for u, v, y0, y1 in bays:
        if not y1:
            f.quad(cream, u, v, lo, top)
        else:
            f.quad(cream, u, v, lo, y0)
            f.quad(cream, u, v, y1, top)
            panel = 19.5 < u < 32
            f.quad(brown if panel else shade_, u, v, y0, y1, -.3)
            t.plano(cream, [m(u, 0), m(v, 0), m(v, .3), m(u, .3)], y0, True, t.mid)
            t.plano(cream, [m(u, 0), m(v, 0), m(v, .3), m(u, .3)], y1, False, t.mid)
            if panel:
                n, k = round((v-u)/.34), round((y1-y0)/.34)
                for i in range(n):
                    for j in range(k):
                        x, y = u+(v-u)*(i+.2)/n, y0+(y1-y0)*(j+.2)/k
                        f.quad(shade_, x, x+.2, y, y+.2, -.27, f.near)
        for p, q, away in ((last, (y0, y1), -9), ((y0, y1), last, 9)):       # jambs where an opening starts, ends or steps
            for s0, s1 in ((q[0], min(q[1], p[0])), (max(q[0], p[1]), q[1])) if p[1] and q[1] else (q,):
                if s1 > s0+.01:
                    t.cara(m(u, 0), m(u, .3), m(u+away, 0)).quad(cream, 0, .3, s0, s1, 0, t.mid)
        last = (y0, y1)
    for k in range(1, 9):                                       # fins and rail of the long opening
        u = 10.2+8.8*k/9
        f.box(cream, u, u+.1, 21.0, 22.2, -.28, -.05, f.mid)
    for y in (21.3, 21.6, 21.9):
        f.quad(('Concrete', 'a9a498'), 10.2, 19.0, y, y+.08, -.16, f.near)
    for u, v in ((35.5, 36.7), (33.3, 34.4), (30.95, 32.1)):    # small vents
        for y in (25.25, 25.4, 25.55):
            f.quad(shade_, u, v, y, y+.07, .02, f.near)
    SUR = 3.6
    f = t.cara(c, d)                                            # blank south end, open below at the street
    w = f.width
    f.quad(cream, 0, w-SUR, gnd, top)
    f.quad(cream, w-SUR, w, lo, top)
    t.muro(cream, *visto([b, c], m(W/2, 5)), gnd, top)           # rear and north side: no photo shows them
    t.muro(cream, *visto([a, b], m(W/2, 5)), lo, top)
    t.plano(ROOF, ring, top-.05)
    t.plano(('Concrete', 'a39f95'), ring, lo, False)
    planta = [(11.1, 12.5), (18.4, 12.5), (18.4, 11.2), (29.5, 11.2), (29.5, 7.2), (W-3, 7.2), (W-3, H-.5), (11.1, H-.5)]
    inner = [m(*p) for p in planta]
    t.prisma(('Concrete', 'b9b3a5'), inner, gnd, lo, False)
    t.muro(cream, *visto([m(.3, SUR), m(.3, H-.1)], m(-5, 9)), gnd, lo, t.mid)
    t.muro(cream, *visto([hacia(d, c, SUR), m(.3, SUR)], m(0, 9)), gnd, lo, t.mid)

    def zona(*pts):
        return Polygon([m(*p) for p in pts])

    def nivel(h):
        return lambda x, z: scene.ground(x, z)+h

    def mancha(u, v, ru, rv):
        return zona(*[(u+ru*k*cos(w), v+rv*k*sin(w)) for w, k in ((tau*i/11, azar.uniform(.7, 1.1)) for i in range(11))])

    azar, WALK, STEP = Random(1466), .61, .17                   # WALK: the finished sidewalk level of every street scene
    junta = [(-225.503, -1606.019), (-225.554, -1606.103), (-219.207, -1609.907), hacia(a, b, 7.711)]       # edge of the sidewalk, up to 10 cm off the outline
    bajo = scene.footprints['w1466778033'].difference(Polygon(inner)).difference(zona((-1, SUR), (.3, SUR), (.3, H+1), (-1, H+1)))
    piso = unary_union([bajo, Polygon([a[:2], *junta])])        # the coarse levels of the street already reach the outline
    porche = zona((20.6, .45), (W-.45, .45), (W-.45, 7.2), (29.5, 7.2), (29.5, 11.2), (18.95, 11.2), (18.95, 3.3), (19.3, 1.9), (19.9, .9)).intersection(piso)
    isla = zona((5.6, 1.5), (11.9, 1.5), (12.25, 1.85), (12.25, 6.7), (11.9, 7), (5.6, 7), (5.3, 6.7), (5.3, 1.8))
    verde = isla.buffer(-.14, join_style='mitre')
    suelto = piso.difference(unary_union([porche, isla]))
    hondo = zona((.3, 7.2), (11.1, 7.2), (11.1, H+1), (.3, H+1))      # drive into the building
    gastado = [(c_, unary_union([mancha(*p) for p in spots])) for c_, spots in (
        ('63605b', [(2.9, 4.4, 1, 2.2), (4.2, 11.5, .9, 2.8), (7.6, 17, .9, 3.4), (15.4, 3.4, 1.6, .8), (15, 9.4, 1.2, 1.7)]),
        ('706d67', [(1.7, 2, 1, 1.2), (7.2, .8, 1.6, .5), (16.4, 1.2, 1.1, .6), (14.6, 6.1, 1, .8), (4.2, 24, 1.4, 2.5)]))]
    capas = [*[(('Concrete', c_), s) for c_, s in gastado], (('Concrete', '5c5a56'), hondo),
             (('Concrete', '6c6a65'), zona((-1, -1), (19.2, -1), (19.2, 13), (-1, 13))), (('Concrete', '7d7972'), piso)]
    for color, where in capas:
        scene.sheet(t.near, color, suelto.intersection(where), nivel(WALK))
        suelto = suelto.difference(where)
    resto = porche
    for color, where in ((('Concrete', '878077'), unary_union([mancha(*p) for p in ((22.8, 2.6, 1.8, .8), (26.4, 5, 2.2, 1.2), (32, 2.2, 1.6, 1), (22.4, 8.2, 1.5, .9))])), (('Concrete', '8e877e'), porche)):
        scene.sheet(t.near, color, resto.intersection(where), nivel(WALK+STEP))
        resto = resto.difference(where)
    nucleo = Polygon(inner).buffer(.03)
    scene.riser(t.near, ('Concrete', 'a0958a'), porche.boundary.difference(nucleo), nivel(WALK-.05), nivel(WALK+STEP))
    scene.sheet(t.near, ('Concrete', 'c9c6bd'), isla.difference(verde), nivel(WALK+.15))
    scene.sheet(t.near, ('Concrete', '4f6153'), verde, nivel(WALK+.13))
    scene.riser(t.near, ('Concrete', 'c9c6bd'), isla.boundary, nivel(WALK-.05), nivel(WALK+.15))
    scene.riser(t.near, ('Concrete', 'c9c6bd'), verde.boundary, nivel(WALK+.13), nivel(WALK+.15))
    libre = unary_union([LineString([hacia(d, c, 3.134), hacia(d, c, SUR)]), LineString([*junta[2:], b])])      # edges where no sidewalk meets the floor
    scene.riser(t.near, ('Concrete', 'a19b8f'), libre, nivel(-.2), nivel(WALK))
    scene.sheet(t.mid, ('Concrete', '6c6a65'), bajo, nivel(WALK-.16))                     # same drops as the coarse levels of the street
    scene.sheet(t.far, ('Concrete', '6c6a65'), bajo, nivel(WALK-.35), size=10)
    def boca(p, q, u, v, alto, step=STEP):
        g = t.cara(m(*p), m(*q))
        at = [lerp(m(*p), m(*q), k/g.width) for k in (u, v)]
        y = min(scene.ground(*k) for k in at)+WALK+step
        g.quad(NIGHT, u, v, y, y+alto, .05, g.mid)
        return g, y

    boca(planta[0], planta[1], 5.8, 7.1, 3.1, 0)                # dark doorway beside the entrance
    for u, v in ((1.85, 3.1), (3.3, 4.65), (5.5, 10.9)):        # two leaves, glazed front
        g, y = boca(planta[2], planta[3], u, v, 3.25)
        if v < 5:
            g.quad(FRAME, u, v, y+2.45, y+2.52, .09, g.near)
    for u in (1.65, 3.1, 4.65):
        g.quad(cream, u, u+.2, y, y+3.35, .1, g.near)
    boca(planta[3], planta[4], .2, 3.5, 3.25)
    boca(planta[4], planta[5], 3.4, 4, 2.7)
    for u in (6.3, 11.4, 28.1, 33):
        p = m(u, 3.7)
        t.pilar(cream, p, .45, scene.ground(*p)-.2, lo, 14)
    pila = [m(19.9-.43*cos(pi*k/8), 3.78-.43*sin(pi*k/8)) for k in range(9)]+[m(20.33, 5.3), m(19.47, 5.3)]
    t.prisma(cream, pila, t.suelo(*pila)-.2, lo, False, t.mid)
    bajada = [(s, scene.ground(*m(.2, s))+WALK+h) for s, h in ((.06, .85), (SUR, 1.9))]          # side wall sloping down to the street
    (s0, y0), (s1, y1) = bajada
    for u in (.3, .1):
        (p, h), (q, k) = sorted(((m(u, s0), y0), (m(u, s1), y1)), key=lambda e: e[0] != visto([m(u, s0), m(u, s1)], m(.2, 2))[0])
        t.mid.face(cream, (*q, gnd), (*p, gnd), (*p, h), (*q, k))
    t.muro(cream, *visto([m(.1, s0), m(.3, s0)], m(.2, 2)), gnd, y0, t.mid)
    tapa = [(*m(.1, s0), y0), (*m(.3, s0), y0), (*m(.3, s1), y1), (*m(.1, s1), y1)]
    t.mid.face(cream, *(tapa if area([p[:2] for p in tapa]) > 0 else tapa[::-1]))
    for u, s in ((21.7, 1.4), (28.1, 1.5)):                     # white tapered planters
        y = scene.ground(*m(u, s))+WALK+STEP
        pie, boca_ = [[m(u+i*k, s+j*k) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in (.17, .24)]
        pie, boca_ = ccw(pie), ccw(boca_)
        for i in range(4):
            j = (i+1) % 4
            t.near.face(('Concrete', 'dcdcd8'), (*pie[j], y-.03), (*pie[i], y-.03), (*boca_[i], y+1), (*boca_[j], y+1))
        t.plano(('Concrete', '4b3f33'), boca_, y+.97, True, t.near)
        for i in range(30):
            w, k, h = tau*i/30*3+azar.uniform(-.2, .2), azar.uniform(.2, .5), azar.uniform(.12, .5)
            p, q = m(u+.13*cos(w+1.3), s+.13*sin(w+1.3)), m(u-.13*cos(w-1.3), s-.13*sin(w-1.3))
            x = m(u+k*cos(w), s+k*sin(w))
            t.near.face(('Foliage', azar.choice(('3f5a2c', '55713a', '6b8447'))), (*p, y+.97), (*q, y+.97), (*x, y+1+h))
    t.pilar(cream, m(W-.1, 1.0), .42, lo, 29.4, 12, caps=True)    # round upright on the north corner


beige()
oscura()
columnas()
anexo()
omega()
generali()
afra()
pabellon()
globus()

scene.build('South side of Avenida Samuel Lewis, Obarrio: two office towers, P.H. Omega, Torre Generali, AFRA and Plaza Globus', limit=110000, far_limit=8000)
