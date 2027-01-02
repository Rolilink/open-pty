# SPDX-License-Identifier: GPL-3.0-or-later
"""Avenida Samuel Lewis, south side · a beige tower, a dark tower, P.H. Omega, Torre Generali, AFRA and Plaza Globus.

Mapped: positions and outlines from OpenStreetMap. Ground level comes from the shared terrain. No height is mapped.
Measured on open street panoramas with camera poses solved on mapped corners: see the numbers beside each
building. The five mapped shops w382498101 to w382498105 are one building, a parking block with a glass tower on top.
Estimated: depths of recesses, slabs and glazing, the curves of the glass tower, mullions, glazing in the shade
of the ground storeys, roof boxes, and the plans of both western podiums away from the street.
Plain because no photo shows them: all rear faces not named below.
No names, signs or marks are modelled; sign panels are blank.

All heights below are metres of the shared terrain, not metres over the lot.
"""
from math import cos, dist, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Point, Polygon, constrained_delaunay_triangles, get_parts, unary_union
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
    cream, pale, dark = ('Concrete', 'a8916a'), ('Concrete', 'dfcca6'), ('Glass', '2a2c2d')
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
    p.prisma(cream, box, y0, y1, False, foot=('Concrete', 'a39274'))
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
    for u, d in ((3.4, 2.6), (9.6, 2.6), (1.2, 16), (1.2, 30.5)):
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
    """w416481795, w382493740 and w382498098. Front slab top 85.5 ± 1.8, rear slab about 112, core 113 ± 2.6.
    Cream lines every 2.07 m; they are sills and heads, so the storey count is not read from them."""
    F = foot('w416481795')
    cream, pale, glass = ('Concrete', 'cfc8ba'), ('Concrete', 'd9d3c7'), ('Glass', '27313a')
    white = ('Concrete', 'dcdcda')
    t = Obra('w416481795', 'Torre oscura', (-362, -1535))
    d0, d1, d2, d3, d4, d5, d6, d7, d8 = F
    P = (-376.4, -1535.5)                                       # solved pier of the rear slab
    K = (-359.2, -1530.3)                                       # where its north face meets the core
    # Three cameras put the south-west corner of the front slab 5.6 m beyond the mapped one (± 1.5 m).
    D, I, X = (-369.3, -1538.5), (-366.4, -1532.5), (-364.6, -1538.1)
    step = 2.07

    def losa(ring, faces, low, top, stop, piers=1.25):
        """Glazed slab: closed body, cream lines on the listed edges, corner piers and a cream cap."""
        ring = ccw(ring)
        t.prisma(glass, ring, low, top-1.5, False)
        t.banda(pale, ring, top-1.5, top, .3, -.3, True)
        t.plano(ROOF, ring, top-.5)
        for p, q in zip(ring, ring[1:]+ring[:1]):
            if not any(dist(p, a)+dist(q, b) < .1 or dist(p, b)+dist(q, a) < .1 for a, b in faces):
                continue
            w = dist(p, q)
            a, b = hacia(p, q, piers), hacia(q, p, piers)
            y = low+.05
            while y < stop:
                t.banda(pale, [a, b], y, y+.34, .28, ends=False)
                y += step
            for u, v in ((p, a), (b, q)):
                t.banda(pale, [u, v], low, top-1.5, .36, lips=False)
            t.montantes(('Metal', '2c3134'), [a, b], low, top-1.5, 1.45, .07, .05)
            reflejos(t, [a, b], [(low+.5+step*k, low+step*(k+1)) for k in range(int((stop-low)/step))], glass, (1.5, 2.0, .7), .18, .025, 1.45)
    soffit, a0 = 27.0, 85.5
    losa([D, d4, d5, d6], [(D, d4), (d4, d5), (d5, d6)], 28.1, a0, 83)
    losa([I, X, d6, K], [(I, X)], 26.05, a0-.4, 83, .3)          # recessed link between the slabs
    t.banda(pale, ccw([D, d4, d5, d6]), soffit, 28.1, .36, -.3, True)
    t.plano(cream, [D, d4, d5, d6], soffit+.05, False)
    losa([P, d1, d0, d8, K], [(P, d1), (d1, d0), (P, K)], 26.0, 112.0, 109.5)
    # Blank core with one column of slits on its east face.
    core = ccw([d7, d8, K, d6])
    t.prisma(cream, core, 13.3, 113.2, ROOF)
    t.prisma(cream, ccw([P, d1, d0, d8, K]), 13.3, 26.0, False)   # no photo shows the foot of the rear slab
    for f, u in ((t.cara(d8, d7), 6.0), (t.cara(d7, d6), 6.8)):
        for k in range(40):
            f.quad(NIGHT, u, u+.6, 30+k*step, 31.25+k*step, .09, f.near)
        f.quad(('Concrete', '8d877b'), u-.05, u+.65, 28, 112.4, .05, f.mid)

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
    """w416481796: low annex in the service passage, about 3.9 m high (± 0.6)."""
    F = ccw(foot('w416481796'))
    t = Obra('w416481796', 'Anexo', Polygon(F).centroid.coords[0])
    wall = ('Concrete', 'd9cfba')
    y = t.suelo(*F)-.2
    t.prisma(wall, F, y, 17.9, ROOF)
    t.pretil(wall, F, 17.9, .35)
    f = t.cara(foot('w416481796')[3], foot('w416481796')[0])
    f.quad(NIGHT, 1.2, 2.5, 15.9, 17.0, .05, f.near)


def omega():
    """P.H. Omega, w382498100. Solved together from two avenue and three side-street cameras (corners within 3 px):
    podium soffit 20.4 ± 0.4, sign band to 21.6, mirror band to 24.4 ± 0.5; seven storeys of 3.0 ± 0.2 m; crown 50 ± 2.2."""
    F = foot('w382498100')
    blue, violet, mirror = ('Glass', '3d93b3'), ('Glass', '2d4577'), ('Glass', '5aa3ab')
    line = ('Metal', '20262b')
    mid = Polygon(F).centroid.coords[0]
    t = Obra('w382498100', 'P.H. Omega', mid)
    low, sign, lo, hi, top = 20.4, 21.6, 24.4, 45.4, 50.0
    o = F

    def esquina(i, a, b):
        """Square notch cut in corner i, a metres back and b metres forward."""
        p, q, r = o[i-1], o[i], o[(i+1) % len(o)]
        u, v = hacia(q, p, a), hacia(q, r, b)
        return [u, (u[0]+v[0]-q[0], u[1]+v[1]-q[1]), v]
    slot = [o[10], hacia(o[10], o[12], 2.2), o[12]]
    notch = esquina(0, 1.7, 1.7), esquina(9, 1.6, 3.6), slot
    # Typical storeys: the mapped ring without the two pointed bays and with notched corners.
    ring = ccw([*notch[0], o[1], *o[3:9], *notch[1], *slot])
    levels = [lo+(hi-lo)*k/7 for k in range(8)]
    dark = lambda p, q: any(p in n and q in n for n in notch)
    for p, q in zip(ring, ring[1:]+ring[:1]):
        t.muro(violet if dark(p, q) else blue, p, q, lo, hi)
        if dist(p, q) > 3:
            t.montantes(line, [p, q], lo, hi, 2.9, .07, .05)
            reflejos(t, [p, q], [(a+.18, b-.18) for a, b in zip(levels, levels[1:])], blue, (.72, 1.25, 1.5), .3, .03, 2.9)
    for y in levels[1:-1]:
        t.banda(line, ring, y-.17, y+.17, .07, closed=True)
    for i in (0, 9):                                            # corner columns of the notches
        t.pilar(line, hacia(o[i], mid, .5), .22, lo, hi, 8)
    # Crown over the full outline, with both bays: soffit, glazing, black cap.
    R = ccw(o)
    t.prisma(blue, R, hi+.35, top-.9, False)
    t.banda(line, R, hi, hi+.35, .08, -.3, True)
    t.banda(line, R, top-.9, top, .08, -.3, True)
    t.plano(ROOF, R, top-.35)
    t.plano(line, R, hi, False, t.mid)
    for p, q in zip(R, R[1:]+R[:1]):
        if dist(p, q) > 3:
            t.montantes(line, [p, q], hi+.35, top-.9, 2.9, .07, .05)
            reflejos(t, [p, q], [(hi+.4, top-1)], blue, (.75, 1.3), .4, .03, 2.9)
    x, z = -212.4, -1653.9                                      # small box at the north corner
    t.prisma(mirror, [(x-1.5, z-.9), (x+.5, z-1.1), (x+1.4, z+.5), (x-.5, z+1.4)], 35.9, 39.4, line, t.mid, line)
    t.prisma(('Concrete', '8d9294'), [(-214, -1640), (-208, -1643.5), (-204.5, -1637), (-210.5, -1633.5)], top-.35, 51.6, part=t.mid)

    # Mirrored podium on the mapped corners; it runs 4.6 m past the tower to the north-east and 0.8 m to the south.
    PN, PS = (-207.9, -1653.6), (-219.8, -1617.6)
    pod = ccw([o[0], o[1], o[2], o[3], PS, (-195.9, -1630.2), (-201.4, -1640.9), PN, o[10], o[11], o[12]])
    t.prisma(mirror, pod, sign, lo-.35, False)
    t.banda(line, pod, lo-.35, lo, .1, -.2, True)
    t.banda(BLACK, pod, low, sign, .1, -.2, True)
    t.plano(ROOF, pod, lo-.1)
    t.plano(('Concrete', '4a4c4e'), pod, low+.05, False)
    t.montantes(('Metal', '3d6268'), pod, sign, lo-.35, 1.9, .04, .05, closed=True)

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
    east pier 50.5 ± 1; glass tower with its fin at 133 ± 2.7, leaf-shaped plan (width ± 2 m)."""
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
    # Curved glazed stair on the east side and its solid neighbour.
    f = t.cara(m(W, 0), m(W, H))
    f.quad(NIGHT, 17.5, 26, lo+1, 47.5, .05, f.mid)
    for k in range(8):
        u = 17.5+8.42*k/7
        f.box(('Metal', '4a4f52'), u, u+.08, lo+1, 47.5, .05, .25, f.near)
    for k in range(12):
        f.box(('Metal', '4a4f52'), 17.5, 26, lo+1+k*1.85, lo+1.1+k*1.85, .05, .2, f.near)
    f = t.cara(m(0, 0), m(0, H))
    for k in range(6):
        f.quad(NIGHT, 11, 17.5, lo+2.5+pitch*k, lo+4.1+pitch*k, .05, f.mid)
    f.quad(('Metal', '2b2e33'), 1.6, 8.2, 37.5, 48.0, .12, f.mid)               # blank dark panel on the west pier

    # Shops: glazing strip, white sign band, recessed glass below.
    S = Obra('w382498103', 'Locales Generali', m(20, 16))
    gnd = S.suelo(A, B, C, D)-.3
    R = ccw([m(1.3, 1.5), m(W-1.6, 1.5), m(W-1.6, H-.5), m(1.3, H-.5)])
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
    f.quad(('Metal', 'd9602f'), .4, 3.4, 21.95, 22.9, .05, f.near)
    f.quad(('Metal', '2c437f'), 3.8, 7.5, 21.95, 22.9, .05, f.near)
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
    T = (24.13, 3.9)
    bow = lambda p, q, r: [(p[0]+(q[0]-p[0])*k/14+n_[0]*r*(1-(2*k/14-1)**2), p[1]+(q[1]-p[1])*k/14+n_[1]*r*(1-(2*k/14-1)**2))
                           for n_ in [((q[1]-p[1])/dist(p, q), -(q[0]-p[0])/dist(p, q))] for k in range(15)]
    oeste = bow(T, (14.5, 29.8), -4.6)
    este = bow(T, (38.2, 29.8), 7.4)
    este = [(min(u, 38.9), d) for u, d in este]
    lens = ccw([m(*q) for q in [*oeste, *este[:0:-1]]])
    base, top = 52.4, 131.6
    g = Obra('w382498104', 'Torre de cristal', m(25, 18))
    sky, skin, dark = ('Glass', '3f7f9e'), ('Glass', '2b6fae'), ('Metal', '2a3a45')
    g.prisma(sky, lens, deck-1, top, ROOF)
    g.banda(('Concrete', 'd8d6cf'), lens, base-.5, base+.1, .9, -.2, True)        # pale rim and black slab at the foot
    g.banda(BLACK, lens, 55.2, 55.7, .5, -.1, True)
    faces = []
    for path in (oeste, este):
        pts = [m(*q) for q in path]
        faces.append(visto(pts, m(25, 29.5)))
    levels = [55.7+3.9*k for k in range(20) if 55.7+3.9*k < top-2]
    for pts, cap in zip(faces, (94.7, 106.4)):
        for y in levels:
            if y > cap:
                g.banda(dark, pts, y, y+.16, .06, lips=False, part=g.mid, ends=False)
                g.banda(dark, pts, y+1.25, y+1.33, .06, lips=False, part=g.near, ends=False)
        g.montantes(dark, [pts[k] for k in range(len(pts))], 55.7, top, 2.2, .05, .05)
        # Lower skin, a metre proud of the face, starting a few metres from the fin.
        near = pts[2:] if dist(pts[0], m(*T)) < 1 else pts[:-2]
        g.banda(skin, near, 56.4, cap, 1.0)
        out = fuera(near, 1.0)
        for y in levels:
            if y < cap-2:
                g.banda(dark, out, y+.9, y+1.06, .05, lips=False, part=g.mid, ends=False)
                g.banda(dark, out, y+2.1, y+2.18, .05, lips=False, part=g.near, ends=False)
        g.montantes(dark, out, 56.4, cap, 2.2, .05, .04)
        reflejos(g, out, [(y+1.1, y+2.1) for y in levels if y < cap-3], skin, (.7, 1.25, 1.4), .25, .03, 2.2)
        reflejos(g, pts, [(y+.2, y+1.2) for y in levels if y > cap], sky, (.75, 1.25, 1.45), .2, .03, 2.2)
    light = ('Concrete', 'c9c9c4')
    g.prisma(light, [m(T[0]-.45, T[1]-1.3), m(T[0]+.45, T[1]-1.3), m(T[0]+.45, T[1]+.8), m(T[0]-.45, T[1]+.8)], deck-1, 133.0)
    g.banda(light, lens, top, top+.9, .05, -.25, True)
    f = g.cara(m(14.5, 29.8), m(38.2, 29.8), m(25, 18))
    f.quad(light, 0, f.width, deck, top, .06)
    g.prisma(('Concrete', 'dedcd7'), [m(20, 17), m(31, 17), m(31, 24), m(20, 24)], top, 134.6, part=g.far)
    g.far.tube(('Metal', 'b5563f'), [(*m(28, 20), 134.6), (*m(28, 20), 142)], [.16, .05], 4)


def afra():
    """AFRA, w382498106. Lower block 23.1 ± 0.3 to 39.1 ± 0.4 with five rows at 2.62 m; office tower on top, six storeys
    of 3.75 m to 62 ± 1.5, its west face 3 m and its balconies 1.5 m behind the outline."""
    F = foot('w382498106')
    m = Marco(F[3], F[0], F[1])                                # u from the east corner along the avenue
    W, H = m.w, 29.9
    cream, tan, teal = ('Concrete', 'd9ccb9'), ('Concrete', 'c9b193'), ('Glass', '2d5560')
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
    for k in range(4):                                          # notched parapet above the decks
        f.box(cream, .0+3.3*k, 2.5+3.3*k, 38.2, 39.1, -.3, 0, f.mid, True)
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
    for p, q in ((m(.25, .25), m(.25, H)), (m(W-.25, 0), m(W-.25, H))):
        h = t.cara(p, q)
        h.quad(cream, 0, h.width, 38.2, top, 0, h.mid)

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
    x, R = 22.3, 3.6
    bend = [(x-R+R*sin(pi/2*k/8), R-R*cos(pi/2*k/8)) for k in range(9)]
    depth = 29
    plan = [(13.3, 0), *bend, (x, depth), (4.6, depth), (4.6, 1.7), (13.3, 1.7)]
    shell = ccw([m(*q) for q in plan])
    base, cap = 38.2, 62.0
    levels = [39.55+3.72*k for k in range(6)]
    o.prisma(cream, shell, base, cap, ROOF)
    o.pretil(cream, shell, cap, .55)
    f = o.cara(m(13.3, 0), m(x-R, 0))
    w = o.cara(m(x, R), m(x, depth))
    curve = [m(*q) for q in [(x-R-.0, 0), *bend[1:], (x, R+2.0)]]
    curve = visto(curve, m(12, 12))
    for y in levels:
        f.quad(teal, 1.2, 4.9, y, y+1.35, .05, f.mid)
        for k in range(4):
            f.quad(FRAME, 1.2+1.21*k, 1.27+1.21*k, y, y+1.35, .09, f.near)
        for a, b in ((4.4, 9.4), (11.3, 15), (16.4, 19.4), (20.8, 24.6)):
            w.quad(teal, a, b, y, y+1.35, .05, w.mid)
            for k in range(4):
                w.quad(FRAME, a+(b-a-.07)*k/3, a+.07+(b-a-.07)*k/3, y, y+1.35, .09, w.near)
        o.banda(teal, curve, y, y+1.35, .05, lips=False, part=o.mid, ends=False)
        o.banda(cream, curve, y-.12, y, .12, part=o.near)
        o.banda(cream, curve, y+1.35, y+1.47, .12, part=o.near)
    o.banda(NIGHT, curve, 38.25, 38.75, .06, lips=False, part=o.mid, ends=False)
    f.quad(NIGHT, 1.2, 5.3, 38.25, 38.75, .06, f.mid)
    # Terraces on the east half: green glazing between projecting cream slabs.
    green = ('Glass', '3f7468')
    edge = [m(13.3, 1.7), m(4.6, 1.7), m(4.6, 13)]
    edge = visto(edge, m(12, 12))
    for k, y in enumerate([*levels, 61.55]):
        o.banda(cream, edge, y-.55, y+.25 if k < 6 else y+.45, 1.25, part=o.far if k in (0, 6) else o.mid, lips=o.mid if k < 6 else o.far)
        if k < 6:
            o.banda(green, edge, y+.25, levels[k]+3.72-.55, .05, lips=False, part=o.mid, ends=False)
            o.montantes(FRAME, edge, y+.25, y+3.17, 1.45, .07, .09)
            o.banda(RAIL, edge, y+1.0, y+1.06, 1.2, lips=False, part=o.near, ends=False)
    e = o.cara(m(4.6, 13), m(4.6, depth))
    for y in levels:
        for k in range(4):
            e.quad(NIGHT, 1.0+1.5*k, 1.8+1.5*k, y+.5, y+1.3, .05, e.near)
    o.prisma(('Concrete', 'd2c8b8'), [m(9, 9), m(18, 9), m(18, 17), m(9, 17)], cap, 64.4, part=o.mid)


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
    Two wings project: the north one 9 m beyond the mapped outline, its corners at (-66.5, -1753.9) and (-74.4, -1749.6)."""
    F = foot('w382493737')
    g0, g1, g2, g3, g4, g5, g6, g7 = F
    teal, blue, dark = ('Glass', '367f74'), ('Glass', '36859c'), ('Glass', '2c5470')
    white, clay = ('Concrete', 'dfdcd4'), ('Concrete', 'c0603d')
    t = Obra('w382493737', 'Plaza Globus', (-61, -1732))
    EO, L, V, V2, S = (-66.5, -1753.7), (-74.4, -1749.2), (-70.8, -1740.6), (-59.5, -1745.9), (-76.4, -1724.9)
    E2, E3 = (-57.0, -1750.6), (-56.3, -1746.6)
    plan = ccw([EO, L, V, g1, g2, g3, g4, g5, E3, V2])     # storeys with both notches
    first = ccw([EO, L, V, g1, g2, g3, g4, g5, E3, E2])    # lowest upper storey also fills the east notch
    lo = 39.0
    gnd = t.suelo(*F)-.4

    def planta(ring, y0, y1, glass, slab=.7, step=1.5, street=True):
        """Storey with a white slab at its foot and recessed glazing."""
        t.banda(white, ring, y0, y0+slab, .35, -.3, True)
        t.prisma(glass, ring, y0+slab, y1, False)
        t.montantes(FRAME, ring, y0+slab, y1, step, .06, .05, closed=True)
    t.plano(white, fuera(first, .35, True), lo, False)
    planta(first, lo, 42.9, blue)
    t.plano(ROOF, first, 42.95)
    planta(plan, 42.9, 46.9, dark)
    planta(plan, 46.9, 51.8, ('Glass', '2a4a50'), .6, 9)
    t.banda(white, plan, 51.8, 52.4, .4, -.3, True)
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
    for k in range(n):
        for pts, color, part, top_ in (((up[0][k], up[1][k], up[1][k+1], up[0][k+1]), white, t.far, True), ((one[k], two[k], two[k+1], one[k+1]), white, t.mid, False)):
            flat = [p[:2] for p in pts]
            part.face(color, *(pts if (area(flat) > 0) == top_ else pts[::-1]))
    t.banda(white, visto([a, c], d), 56.1, 56.45, .45, -.1)
    east = ccw([lerp(V2, E3, .15), E3, lerp(E3, g5, .5), (-57.5, -1732)])
    t.prisma(teal, east, 52.4, 56.3, ROOF)
    t.montantes(FRAME, east, 52.4, 56.3, 1.5, .07, .05, closed=True)
    west = ccw([lerp(V, g1, .1), lerp(V, g1, .97), lerp(g1, g2, .8), (-61.5, -1726)])
    t.prisma(teal, west, 52.4, 56.6, ROOF)
    t.montantes(FRAME, west, 52.4, 56.6, 1.5, .07, .05, closed=True)
    t.banda(white, west, 56.6, 56.9, .2, -.2, True)

    # Two-storey glass drum between clay bands, radius 17.9 m.
    cx, cz, r = -57.5, -1733.5, 17.9
    arc = [(cx+r*cos(w), cz+r*sin(w)) for w in [(-92-126*k/36)*pi/180 for k in range(37)]]
    drum = ccw([*arc, g2, g3, g4, g5, E3])
    line = visto(arc, (cx, cz))
    t.prisma(teal, drum, 28.6, lo, False)
    t.plano(('Concrete', 'cfcac0'), drum, 28.6, False)
    t.banda(clay, line, 28.6, 30.4, .5, lips=t.mid)
    t.banda(white, line, 28.3, 28.6, .65)
    t.banda(clay, line, 37.8, lo, .25, lips=t.mid)
    plain = [q for q in line if q[0] > -66.5]                   # transoms on the north side, folded edges on the west
    for y in (32.0, 32.6, 33.2, 33.9, 34.5):
        t.banda(FRAME, plain, y, y+.12, .08, lips=False, part=t.near, ends=False)
    t.montantes(FRAME, plain, 30.4, 37.8, 1.9, .07, .06)
    line = [q for q in line if q[0] < -65]
    zig = []                                                    # folded edge below the upper clay band and above the lower one
    for k, (p, q) in enumerate(zip(line, line[1:])):
        u = fuera([p, q], .9)
        zig += [p, lerp(u[0], u[1], .5)]
    zig.append(line[-1])
    for k in range(len(zig)-1):                                 # glazing folded in plan, light and dark by turns
        t.muro(('Glass', '5fb3a0') if k % 2 else ('Glass', '234f4a'), *[hacia(a, (cx, cz), -.02) if i % 2 == 0 else hacia(a, (cx, cz), .35) for i, a in ((k, zig[k]), (k+1, zig[k+1]))], 30.65, 37.5, t.mid)
    for y in (30.4, 37.5):
        for k in range(0, len(zig)-1, 2):
            for up_ in (True, False):
                t.plano(white, (zig[k], zig[k+1], zig[k+2]), y+(.25 if up_ else 0), up_, t.near)
            t.muro(white, zig[k], zig[k+1], y, y+.25, t.near)
            t.muro(white, zig[k+1], zig[k+2], y, y+.25, t.near)
    # Side and rear walls.
    rear = ('Concrete', 'cbc8c0')
    for p, q, c_, a_, b_ in ((arc[-1], g2, clay, gnd, 39.0), (E3, g5, rear, gnd, 51.75), (arc[0], E3, clay, 28.6, 39.0)):
        f = t.cara(p, q)
        f.quad(c_, 0, f.width, a_, b_, .4 if c_ == rear else .05)
        if c_ == rear:                                         # balconies on the north-east rear wall
            for y in (31.5, 35.3, 39.1, 42.9, 46.7):
                for u in (4.5, 12.5, 20.5):
                    f.quad(NIGHT, u, u+3.2, y, y+2.2, .45, f.mid)
                    f.box(('Concrete', 'f3f0e9'), u-.3, u+3.5, y-.2, y+.9, .4, 1.5, f.mid, True)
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


beige()
oscura()
anexo()
omega()
generali()
afra()
pabellon()
globus()

scene.build('South side of Avenida Samuel Lewis, Obarrio: two office towers, P.H. Omega, Torre Generali, AFRA and Plaza Globus', limit=110000, far_limit=8000)
