# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Cinco torres entre Calle Uruguay y Calle Aquilino de la Guardia.

Measured: the plot outlines, the shaft outlines of the three residential towers
with mapped parts and the storey tags come from OpenStreetMap. The office tower
(w146804079) has only its plot mapped. Its shaft curves, sun shade lines, podium
bands and top come from cameras of five open Mapillary captures fitted to mapped
corners, good to about 4 % in height and 2 to 3 m in plan. Roof heights of the
other towers come from the same kind of fit and the visible storey count.

Estimated: every bay, window, balcony, depth and colour is read by eye from
captures. No usable capture shows the ground floors of w146826466, w146826462
and w239524035, the south side of the w146804079 shaft, or the south and west
sides of w239524035: they stay plain or repeat the seen sides. Only part of the
west podium of w146826466 is seen. Sign panels are blank.
"""
from math import atan2, cos, dist, hypot, pi, sin
from pathlib import Path
import sys

from shapely import Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, shift
from street_fronts import Building, Front, shade

scene = Scene(__file__, 1604)
VIDRIO, HUECO = ('Glass', '33444a'), ('Glass', '1d2325')
MARCO, ALUMINIO = ('Metal', 'd9dcda'), ('Metal', '8d9294')
HOJA = ('44692d', '365a28', '567c36')


class Planta:
    """Local plan axes. u runs along the north side from its west end, v towards the south side."""
    def __init__(self, o, e):
        size = hypot(*e)
        self.o, self.e = o, (e[0]/size, e[1]/size)

    def w(self, u, v):
        return self.o[0]+self.e[0]*u-self.e[1]*v, self.o[1]+self.e[1]*u+self.e[0]*v

    def ring(self, *points):
        return [self.w(*p) for p in points]

    def cara(self, b, u, v):
        """Front of a block whose middle is nearest to a local point."""
        x, z = self.w(u, v)
        return b.front(min(range(len(b.edges)), key=lambda i: dist(b.edges[i].at(b.edges[i].width/2, 0)[:2], (x, z))))


class Bloque(Building):
    """One volume of a tower between two heights over the shared floor. Every front counts y from that floor."""
    def __init__(self, ref, name, y0, y1, wall, points=None, floor=None, roof=('Concrete', '9a978f'), soffit=None):
        mapped = scene.data[ref]
        if points is not None:
            scene.data[ref] = dict(mapped, points=points)
        super().__init__(scene, ref, name, [y1], wall, roof)
        scene.data[ref] = mapped
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        floor = self.floor if floor is None else floor
        self.base = y0 if y0 else self.base+self.floor-floor
        self.floor = floor
        for edge in self.edges:
            edge.floor = floor
        if y0:
            self._under(soffit or wall, self.shape, floor+y0, self.core)


def nivel(ref):
    heights = [scene.walk_y(*p) for p in scene.data[ref]['points']]
    return (min(heights)+max(heights))/2


def zona(f, *points):
    return [f.at(u, 0, d)[:2] for u, d in points]


def cota(f, u, d=0):
    """Sidewalk height under a point of a front, over its floor."""
    return scene.walk_y(*f.at(u, 0, d)[:2])-f.floor


def prisma(part, color, points, lo, hi, foot=True):
    ring = list(orient(Polygon(points).simplify(.002), 1).exterior.coords)[:-1]
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring], foot)


def pisos(y0, high, n):
    return [(y0+i*high, y0+(i+1)*high) for i in range(n)]


def curvo(u0, u1, depth, r, left=True, right=True, n=3):
    """Balcony outline with rounded outer corners, as (u, d) pairs."""
    arc = [(sin(pi/2*i/n), cos(pi/2*i/n)) for i in range(n+1)]
    return ([(u0, 0)]+([(u0+r-r*c, depth-r+r*s) for s, c in arc] if left else [(u0, depth)]) +
            ([(u1-r+r*s, depth-r+r*c) for s, c in arc] if right else [(u1, depth)])+[(u1, 0)])


def cinta(part, f, color, line, y0, y1):
    """Upright strip along (u, d) points, left to right."""
    for (a, b), (c, d) in zip(line, line[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(c, y0, d), f.at(a, y0, b), f.at(a, y1, b), f.at(c, y1, d))


def paralela(line, t):
    """The same (u, d) line moved t metres to its left, seen from above with the street in front."""
    out = []
    for i, (u, d) in enumerate(line):
        p = line[max(0, i-1)]
        q = line[min(len(line)-1, i+1)]
        a, b = [(y[0]-x[0], y[1]-x[1]) for x, y in ((p, (u, d)), ((u, d), q))]
        a, b = [(v[0]/hypot(*v), v[1]/hypot(*v)) if hypot(*v) > 1e-6 else None for v in (a, b)]
        a, b = a or b, b or a
        k = t/max(.5, 1+a[0]*b[0]+a[1]*b[1])
        out.append((u-(a[1]+b[1])*k, d+(a[0]+b[0])*k))
    return out


def faja(part, f, color, line, y0, y1, t=.12):
    """Solid band along a (u, d) line with its top, back and underside, t thick."""
    inner = paralela(line, -t)
    cinta(part, f, color, line, y0, y1)
    for (a, b), (c, d), (e, g), (h, i) in zip(line, line[1:], inner, inner[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(a, y1, b), f.at(e, y1, g), f.at(h, y1, i), f.at(c, y1, d))
            part.face(color, f.at(c, y0, d), f.at(h, y0, i), f.at(e, y0, g), f.at(a, y0, b))
            part.face(color, f.at(e, y0, g), f.at(h, y0, i), f.at(h, y1, i), f.at(e, y1, g))


def placa(part, f, color, line, y0, y1):
    """Slab whose outline is a (u, d) line that starts and ends on the wall."""
    part.face(color, *[f.at(u, y0, d) for u, d in line])
    part.face(color, *[f.at(u, y1, d) for u, d in reversed(line)])
    cinta(part, f, color, line, y0, y1)


def baranda(b, f, color, line, y, high=1, paso=.3, pie=.2, ancho=.11, tope=.13, t=.14):
    """Balustrade: curb, thick handrail and balusters along a (u, d) line."""
    faja(b.mid, f, color, line, y, y+pie, t)
    faja(b.mid, f, color, line, y+high-tope, y+high, t)
    for (a, p), (c, q) in zip(line, line[1:]):
        size = hypot(c-a, q-p)
        n = round(size/paso)
        for i in range(n):
            s, e = [(i+.5)/n+k*ancho/2/size for k in (-1, 1)]
            cinta(b.near, f, color, [(a+(c-a)*s, p+(q-p)*s), (a+(c-a)*e, p+(q-p)*e)], y+pie, y+high-tope)


def balcon(b, f, color, u0, u1, y, depth, high=1, losa=.18, line=None, **kw):
    line = line or [(u0, 0), (u0, depth), (u1, depth), (u1, 0)]
    placa(b.mid, f, color, line, y-losa, y)
    baranda(b, f, color, line, y, high, **kw)


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True):
    """Front, top, underside and ends of a projecting band."""
    part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    f.quad(color, u0, u1, y0, y1, d1, part)
    if lados:
        part.face(color, f.at(u0, y0, d1), f.at(u0, y0, d0), f.at(u0, y1, d0), f.at(u0, y1, d1))
        part.face(color, f.at(u1, y0, d0), f.at(u1, y0, d1), f.at(u1, y1, d1), f.at(u1, y1, d0))


def marcos(b, f, h, d, cols=3, marco=MARCO, ancho=.06, rows=1):
    """Frame bars over a glazed rectangle."""
    for i in range(cols+1):
        u = min(h[1]-ancho, max(h[0], h[0]+(h[1]-h[0])*i/cols-ancho/2))
        f.quad(marco, u, u+ancho, h[2], h[3], d, b.near)
    for j in range(rows+1):
        y = min(h[3]-ancho, max(h[2], h[2]+(h[3]-h[2])*j/rows-ancho/2))
        f.quad(marco, h[0], h[1], y, y+ancho, d+.012, b.near)


def pilas(b, f, color, y0, y1, filas, cols, reveal=.2, d=0, marco=MARCO, u0=0, u1=None, huecos=(), vidrio=VIDRIO, tonos=(), antepecho=None, alfeizar=None):
    """Wall with window stacks. Each stack is one tall recess in the far mesh and
    Mid spandrels close it between the storeys. cols: (u0, u1, sill, head[, panes[, glass rows]])."""
    u1 = f.width if u1 is None else u1
    tall = [(c[0], c[1], filas[0][0]+c[2], filas[-1][0]+c[3]) for c in cols]
    f.wall(color, u0, u1, y0, y1, tall+list(huecos), d, reveal)
    for c, h in zip(cols, tall):
        panes, rows = (list(c[4:])+[2, 1][len(c)-4:])[:2]
        f.quad(vidrio, *h, d-reveal)
        for (a, _), (z, _) in zip(filas, filas[1:]):
            banda(b.mid, f, antepecho or color, h[0], h[1], a+c[3], z+c[2], d-reveal, d, False)
        for a, _ in filas:
            hole = h[0], h[1], a+c[2], a+c[3]
            if tonos and scene.rng.random() < .62:
                f.quad(('Glass', scene.rng.choice(tonos)), *hole, d-reveal+.025, b.mid)
            if marco:
                marcos(b, f, hole, d-reveal+.055, panes, marco, rows=rows)
            if alfeizar and c[2] > .5:
                f.box(alfeizar, h[0]-.1, h[1]+.1, a+c[2]-.1, a+c[2], d, d+.1, b.near)
                f.box(alfeizar, h[0]-.1, h[1]+.1, a+c[3], a+c[3]+.12, d, d+.06, b.near)


def esquinas(part, f, color, u0, u1, y1, r, d=0, n=3):
    """Arched head: wall-coloured corners over a rectangular opening."""
    arc = [(r-r*cos(pi/2*i/n), r-r*sin(pi/2*i/n)) for i in range(n+1)]
    f.shape(color, [(u0+a, y1-c) for a, c in arc[:1]]+[(u0, y1)]+[(u0+a, y1-c) for a, c in reversed(arc[1:])], d, part)
    f.shape(color, [(u1, y1)]+[(u1-a, y1-c) for a, c in arc], d, part)


def capota(part, f, color, u0, u1, y, rise, depth, n=4):
    """Barrel hood over a window, with its curved edge outward."""
    m, r = (u0+u1)/2, (u1-u0)/2
    arc = [(m-r*cos(pi*i/n), y+rise*sin(pi*i/n)) for i in range(n+1)]
    for (a, p), (c, q) in zip(arc, arc[1:]):
        part.face(color, f.at(a, p, 0), f.at(c, q, 0), f.at(c, q-.1, depth), f.at(a, p-.1, depth))
        part.face((color[0], shade(color[1], .6)), f.at(a, p-.11, depth), f.at(c, q-.11, depth), f.at(c, q-.02, 0), f.at(a, p-.02, 0))
    f.shape(color, [(u, v-.1) for u, v in arc], depth, part)


def cornisa(b, color, y, grow, thick=.3, part=None):
    b.slab(color, y, grow, thick, part or b.mid)


def jardinera(b, f, u0, u1, d0, d1, alto, color=('Concrete', '9a968e')):
    """Concrete planter with a clipped hedge: a dark mass with leaf cards on its faces."""
    f.box(color, u0, u1, min(cota(f, u0, d1), cota(f, u1, d1))-.3, alto, d0, d1, b.mid, True)
    f.box(('Foliage', shade(HOJA[1], .62)), u0+.15, u1-.15, alto, alto+.45, d0+.15, d1-.12, b.mid, True)
    yaw = atan2(f.a[1], f.a[0])
    for i in range(round((u1-u0)/.3)):
        for y, d in ((alto+.25, d1-.06), (alto+.5, (d0+d1)/2)):
            x, z, h = f.at(u0+.3+(u1-u0-.6)*scene.rng.random(), y+scene.rng.uniform(-.08, .1), d)
            a, lean, k = yaw+scene.rng.uniform(-.6, .6), scene.rng.uniform(-.6, .6) if d == d1-.06 else 1.3, scene.rng.uniform(.25, .4)
            v, w = (cos(a)*k, sin(a)*k), (-sin(a)*sin(lean)*k, cos(a)*sin(lean)*k, cos(lean)*k)
            b.near.face(('Foliage', scene.rng.choice(HOJA), 'leaf'), *[(x+m*v[0]+n*w[0], z+m*v[1]+n*w[1], h+n*w[2]) for m, n in ((1, -1), (-1, -1), (-1, 1), (1, 1))],
                        uv=[(2*k, 0), (0, 0), (0, 2*k), (2*k, 2*k)])


def logias(b, f, suelos, y0, y1, huecos=()):
    """Arched open loggias of the crown with one projecting balcony beside them."""
    crema, blanco, high = b.wall, ('Concrete', 'f0ede6'), 2.95
    vanos = [(1, 7.5, y+.1, y+high) for y in suelos]+[(8.1, 11, y+.1, y+high) for y in suelos]
    f.wall(crema, 0, f.width, y0, y1, vanos+list(huecos), reveal=2.4, jamb=('Concrete', 'b9ab9a'))
    for k, h in enumerate(vanos):
        f.quad(('Concrete', 'b59a84'), *h, -2.4)
        esquinas(b.mid, f, crema, *h[:2], h[3], .9)
        vano = h[0]+.6, h[1]-.6, h[2], h[2]+2.1
        f.quad(HUECO, *vano, -2.36, b.mid)
        marcos(b, f, vano, -2.3, 4 if k < len(suelos) else 2)
        if k < len(suelos):
            baranda(b, f, blanco, [(h[0], -.08), (h[1], -.08)], h[2], .9, .34)
        else:
            balcon(b, f, blanco, h[0]-.1, h[1]+.1, h[2], 1.35)


def arcada(b, f, h, losas, r=2.3):
    """Tall arched window that spans two storeys."""
    f.quad(('Glass', '5c6f70'), *h, -.35)
    marcos(b, f, h, -.3, 3, rows=5)
    esquinas(b.mid, f, b.wall, *h[:2], h[3], r, n=4)
    for y in losas:
        banda(b.mid, f, ('Concrete', 'f2efe9'), h[0], h[1], y-.35, y+.35, -.35, -.05, False)


# P.H. Balboa Tower ----------------------------------------------------------
def balboa(ref='w146826466'):
    """Blank parking podium, columned amenity level, wide lower block, slimmer shaft and a wider crown."""
    crema, blanco = ('Concrete', 'eae2d5'), ('Concrete', 'f2efe9')
    sombra, rojizo = ('Concrete', 'b9ab9a'), ('Concrete', '8a5a48')
    agua = ('5f9c97', '6fa8a2', '3d5258', '2b3a40', '4f7f80', '93a7ab')
    p = Planta((-842.85, -707.45), (.877, .4785))
    floor = nivel(ref)
    D, A, L, H = 20.6, 24.4, 55, 3.75
    C, T, R = L+12*H, L+16*H, L+17*H
    # Podium: nothing of its street level shows in the captures, so the walls stay plain.
    b = Bloque(ref, 'Podio Balboa', 0, D, ('Concrete', 'ded5c6'), floor=floor, roof=('Concrete', 'b3aca0'))
    # The arches and the dark recess show only on the west half of the south side.
    def oeste(f):
        x, z, _ = f.at(f.width/2, 0)
        return (x-p.o[0])*p.e[0]+(z-p.o[1])*p.e[1] < 9
    sur = [f for f in b.edges if f.width > 6 and f.n[0]*-.4785+f.n[1]*.877 > .8 and oeste(f)]
    for f in sur:
        b.done.add(b.edges.index(f))
        n = max(2, round(f.width/3.4))
        arcos = [((i+.5)*f.width/n-1.1, (i+.5)*f.width/n+1.1, 14.6, 18.9) for i in range(n)]
        bajo = .8, f.width-.8, 5.6, 8.4
        f.wall(('Concrete', 'ded5c6'), 0, f.width, b.base, D, [*arcos, bajo], reveal=1.4, jamb=sombra)
        f.quad(HUECO, *bajo, -1.4)
        for h in arcos:
            f.quad(('Concrete', '8d8376'), *h, -1.4)
            esquinas(b.mid, f, ('Concrete', 'ded5c6'), *h[:2], h[3], 1.1, n=4)
            baranda(b, f, blanco, [(h[0], -.1), (h[1], -.1)], h[2], 1, .34)
        f.box(blanco, 0, f.width, 13.9, 14.2, 0, .12, b.mid)
    for f in b.edges:
        baranda(b, f, blanco, [(0, -.05), (f.width, -.05)], D, 1.05, .42, ancho=.14)
    cornisa(b, blanco, D, .18, .35)
    b.finish(0, windows=False, units=0)
    # Lower block over the open level.
    low = p.ring((24.3, -2.5), (24.3, 0), (28.5, 0), (28.5, 22.5), (17.8, 22.5), (17.8, 30.2), (2.5, 30.2), (2.5, 25), (-7.5, 25),
                 (-7.5, 0), (-3, 0), (-3, -2.5), (2.6, -2.5), (2.6, -1.3), (18.5, -1.3), (18.5, -2.5))
    b = Bloque(ref, 'Bloque bajo Balboa', A, L, crema, low, floor, soffit=blanco)
    prisma(b.core, sombra, p.ring((2, 3), (23, 3), (23, 19), (2, 19)), floor+D, floor+A, False)
    for u, v in [(u, v) for u in (-7, -2.6, 3, 8, 13, 18, 23.8, 28) for v in (.5,)]+[(u, 22) for u in (-7, 22.5, 28)]+[(28, v) for v in (6, 11, 16.5)]+[(-7, v) for v in (6, 11, 16.5)]+[(3, 29.7), (10, 29.7), (17.3, 29.7)]:
        b.mid.bar(blanco, p.w(u, v), p.e, .55, .55, floor+D, floor+A)
    filas = pisos(A, 3.4, 9)
    for u, ventana in ((21.4, (1.1, 4.9)), (-.2, (.9, 4.7))):
        f = p.cara(b, u, -2.5)
        pilas(b, f, crema, A, L, filas, [(*ventana, .85, 2.6, 4)], tonos=agua, alfeizar=blanco)
    f = p.cara(b, 10.5, -1.3)
    hondo = [(.5, 3, A, L-.6), (12.9, 15.4, A, L-.6)]
    cols = [(4, 4.9, 1, 2.2, 2), (5.6, 7.6, .1, 2.3, 2), (9.2, 11.2, .1, 2.3, 2), (11.7, 12.5, 1, 2.2, 1)]
    pilas(b, f, crema, A, L, filas, cols, huecos=hondo, tonos=agua, alfeizar=blanco)
    for h in hondo:
        f.recess(sombra, *h, -2.1, 0)
        f.quad(HUECO, *h, -2.1)
        for y, _ in filas[1:-1]:
            banda(b.mid, f, crema, h[0], h[1], y-.3, y+.1, -2.1, 0, False)
            f.quad(ALUMINIO, h[0], h[1], y+1, y+1.05, -.1, b.near)
            f.quad(ALUMINIO, h[0], h[1], y+.6, y+.64, -.1, b.near)
    for y, _ in filas:
        balcon(b, f, blanco, 4.1, 12.4, y+.05, 1.35)
    f.box(blanco, 8.1, 8.45, A, L-1.2, 0, 1.3, b.mid)
    for u in (26.4, -5.2):
        f = p.cara(b, u, 0)
        s = 1 if u > 0 else 0
        pilas(b, f, crema, A, L, filas, [(.5+1.1*s, 2.3+1.1*s, .1, 2.3, 2), (3.1-2.6*s, 3.6-2.6*s, 1.2, 1.9, 1)], tonos=agua, alfeizar=blanco)
        for y, _ in filas:
            balcon(b, f, blanco, .02, f.width-.02, y+.05, 2.35)
    f = p.cara(b, 28.5, 11)
    cols = [(1.2, 1.7, 1.3, 1.9, 1), (2.3, 2.8, 1.3, 1.9, 1), (5.1, 7.4, .85, 2.6, 3), (10.2, 13.2, .85, 2.6, 4), (20.2, 22, .85, 2.6, 2)]
    nicho = (14.7, 17.5, A+.1, L-.9)
    pilas(b, f, crema, A, L, filas, cols, huecos=[nicho], tonos=agua, alfeizar=blanco)
    f.recess(sombra, *nicho, -1.6, 0)
    f.quad(HUECO, *nicho, -1.6)
    for y, _ in filas:
        if y > A:
            banda(b.mid, f, crema, 14.7, 17.5, y-.45, y+.05, -1.6, 0, False)
        balcon(b, f, blanco, 14.6, 17.6, y+.05, .9)
    for u in (3.9, 8.8, 18.9):
        f.quad(sombra, u, u+.06, A, L, .015, b.near)
    # South bay of the block: tall dark loggias between pilasters.
    f = p.cara(b, 10, 30.2)
    W = f.width
    hondo = [(1.1, 7, A+.2, L-1), (8.3, 14.2, A+.2, L-1)]
    f.wall(crema, 0, W, A, L, hondo, reveal=1.8, jamb=sombra)
    for h in hondo:
        f.quad(HUECO, *h, -1.8)
        esquinas(b.mid, f, crema, h[0], h[1], h[3], 1.4)
        for y, _ in filas[1:]:
            banda(b.mid, f, crema, h[0], h[1], y-.3, y+.1, -1.8, 0, False)
        for y, _ in filas:
            marcos(b, f, (h[0]+.5, h[1]-.5, y+.1, y+2.4), -1.74, 4)
            baranda(b, f, blanco, [(h[0], -.1), (h[1], -.1)], y+.1, .95, .36)
    f = p.cara(b, 23, 22.5)
    pilas(b, f, crema, A, L, filas, [(1, 3, .85, 2.6, 2), (6, 9, .85, 2.6, 4)], tonos=agua, alfeizar=blanco)
    f.quad(('Glass', '5fa79a'), 6, 9, filas[-1][0]+.85, filas[-1][0]+2.6, -.15, b.mid)
    esquinas(b.mid, f, crema, 6, 9, filas[-1][0]+2.6, 1.4)
    f = p.cara(b, 17.8, 26)
    pilas(b, f, crema, A, L, filas, [(2.3, 5.2, .85, 2.6, 4)], tonos=agua, alfeizar=blanco)
    f = p.cara(b, -2.5, 25)
    pilas(b, f, crema, A, L, filas, [(1, 2, 1, 2.2, 1), (4.5, 7.3, .85, 2.6, 3)], tonos=agua, alfeizar=blanco)
    esquinas(b.mid, f, crema, 4.5, 7.3, filas[-1][0]+2.6, 1.35)
    f = p.cara(b, -7.5, 12)
    pilas(b, f, crema, A, L, filas, [(2, 4.6, .85, 2.6, 3), (8, 9, 1, 2.2, 1), (12, 15, .85, 2.6, 4), (19.5, 22, .85, 2.6, 3)], tonos=agua, alfeizar=blanco)
    f = p.cara(b, 2.5, 27.5)
    pilas(b, f, crema, A, L, filas, [(1.4, 3.6, .85, 2.6, 2)], tonos=agua, alfeizar=blanco)
    cornisa(b, blanco, L, .4, .35, b.core)
    cornisa(b, blanco, L-.55, .2, .18)
    cornisa(b, blanco, A+.15, .15, .3)
    b.finish(0, windows=False, units=0)
    for f in b.edges:
        if f.width > 2:
            baranda(b, f, blanco, [(.1, -.1), (f.width-.1, -.1)], L, .95, .42, ancho=.14)
    # Shaft on its mapped outline, with a balcony notch at the north-west corner.
    body = [(1.9, 0), (25.47, 0), (25.46, 4.77), (27.1, 4.77), (27.05, 16.1), (25.24, 16.09), (25.21, 21.74), (17, 21.74), (16.96, 28.28),
            (3.26, 28.3), (3.28, 24.45), (.5, 24.44), (.5, 21.78), (-4.23, 21.77), (-4.2, 13.06), (-.07, 13.07), (-.05, 2.6), (1.9, 2.6)]
    b = Bloque(ref, 'Torre Balboa', L, C, crema, p.ring(*body), floor)
    filas = pisos(L, H, 12)
    f = p.cara(b, 13.7, 0)
    cols = [(.3, .9, 1.2, 1.9, 1), (2.45, 5.6, .85, 2.6, 3), (7.5, 9.8, .35, 2.4, 3), (10.8, 14.05, .85, 2.6, 3), (18.1, 18.8, 1.2, 1.9, 1)]
    pilas(b, f, crema, L, C, filas, cols, tonos=agua, alfeizar=blanco)
    for u in (6.55, 15.1):
        f.box(blanco, u, u+.16, L, C, 0, .07, b.near)
    for y, _ in filas:
        balcon(b, f, blanco, 7.3, 10, y+.3, .45, .85)
    f = p.cara(b, 1, 2.6)
    f.wall(crema, 0, f.width, L, C)
    for y, _ in filas:
        f.quad(HUECO, .25, 1.7, y+.1, y+2.3, .02, b.mid)
        balcon(b, f, blanco, 0, 2.6, y+.05, 2.3)
    # East side: triangular balconies, open loggias between piers and square balconies.
    f = p.cara(b, 25.2, 19)
    pilas(b, f, crema, L, C, filas, [(.35, 1.75, .85, 2.6, 2), (2.6, 3, 1.3, 1.9, 1)], tonos=agua, alfeizar=blanco)
    for y, _ in filas:
        f.quad(HUECO, 3.9, 5.3, y+.1, y+2.35, .02, b.mid)
        balcon(b, f, blanco, 0, 0, y+.05, 0, line=[(3.6, 0), (5.62, 1.75), (5.64, 0)])
    f = p.cara(b, 27.1, 10.4)
    nichos = [(1.2, 7.3, L+.1, C-.55), (8.1, 11, L+.1, C-.55)]
    f.wall(crema, 0, f.width, L, C, nichos, reveal=2.6, jamb=sombra)
    for k, h in enumerate(nichos):
        f.quad(('Concrete', 'a58d7b'), *h, -2.6)
        for i, (y, _) in enumerate(filas):
            if i:
                banda(b.mid, f, crema, h[0], h[1], y-.55, y+.05, -2.6, 0, False)
            vano = h[0]+.5, h[1]-.5, y+.05, y+2.45
            f.quad(HUECO, *vano, -2.57, b.mid)
            marcos(b, f, vano, -2.52, 4 if not k else 2, MARCO)
            if not k:
                baranda(b, f, blanco, [(h[0], -.08), (h[1], -.08)], y+.05, .95, .34)
            else:
                balcon(b, f, blanco, h[0]-.15, h[1]+.1, y+.05, 1.35)
    esquinas(b.mid, f, crema, *nichos[0][:2], C-.55, .9)
    f = p.cara(b, 25.47, 2.4)
    pilas(b, f, crema, L, C, filas, [(.65, 2.9, .85, 2.6, 3)], tonos=agua, alfeizar=blanco)
    # Glazed box on the south-east corner at mid height.
    f = p.cara(b, 21, 21.74)
    pilas(b, f, crema, L, C, filas, [(.4, 2.3, .1, 2.3, 2), (5.1, 7.3, .85, 2.6, 3)], tonos=agua, alfeizar=blanco)
    y = L+7*H
    f.box(blanco, 5.6, 8.3, y-.3, y+H-.1, 0, 1.5, b.mid, True)
    f.quad(VIDRIO, 5.8, 8.1, y+.8, y+2.4, 1.52, b.mid)
    marcos(b, f, (5.8, 8.1, y+.8, y+2.4), 1.56, 3)
    for i in (3, 9):
        y = L+i*H
        f.box(crema, .1, 4.6, y-.5, y+.05, 0, 3.2, b.core, True)
        baranda(b, f, blanco, [(.1, 0), (.1, 3.15), (4.6, 3.15), (4.6, 0)], y+.05, .9, .4)
    # Green glass lantern on the lower roof.
    prisma(b.mid, crema, p.ring((17.3, 22.2), (21, 22.2), (21, 26.2), (17.3, 26.2)), floor+L, floor+L+1)
    prisma(b.mid, ('Glass', '6fae9f'), p.ring((17.6, 22.5), (20.7, 22.5), (20.7, 25.9), (17.6, 25.9)), floor+L+1, floor+L+3.1)
    prisma(b.mid, blanco, p.ring((17.1, 22), (21.3, 22), (21.3, 26.5), (17.1, 26.5)), floor+L+3.1, floor+L+3.4)
    # South bay: two stacks between pilasters, grouped under arches and hoods.
    f = p.cara(b, 10, 28.3)
    W = f.width
    cols = [(1.3, 6, .6, 2.45, 3), (7.7, 12.4, .6, 2.45, 3)]
    M = L+10*H
    pilas(b, f, crema, L, M, filas[:10], cols, .35, tonos=('8fa39c', '5c6f70', 'a9b3a8', '45565a'), antepecho=blanco)
    for u in (0, 6.55, W-.6):
        f.box(blanco, u, u+.6, L, C, 0, .3)
    altos = [(c[0], c[1], M+.5, C-.5) for c in cols]
    f.wall(crema, 0, W, M, C, altos, reveal=.35)
    for h in altos:
        arcada(b, f, h, [M+H])
    for i in (4, 9):
        for c in cols:
            capota(b.mid, f, rojizo, c[0]-.25, c[1]+.25, L+i*H+2.55, 1.15, 1)
    for i in (3, 10):
        f.box(blanco, 0, W, L+i*H-.2, L+i*H+.05, 0, .38, b.mid)
    # Return wall over the terraces: windows up to the tenth storey, then two stacked tall arches (the upper one is in the crown).
    f = p.cara(b, 17, 25)
    pilas(b, f, crema, L, M, filas[:10], [(1.6, 5, .85, 2.6, 4)], tonos=agua, alfeizar=blanco)
    arco = 1.3, 3.5, M+.4, C-.4
    f.wall(crema, 0, f.width, M, C, [arco], reveal=.35)
    arcada(b, f, arco, [], 1.08)
    f.box(blanco, .05, f.width, M+.05, M+.25, 0, .14, b.near)
    # West side: seen only from the north-west, one window stack per wall.
    f = p.cara(b, -4.2, 17.4)
    pilas(b, f, crema, L, C, filas, [(1, 3.6, .85, 2.6, 3), (5.9, 7.3, 1, 2.3, 2)], tonos=agua, alfeizar=blanco)
    f = p.cara(b, -2.1, 13)
    pilas(b, f, crema, L, C, filas, [(1, 3.3, .85, 2.6, 3)], tonos=agua, alfeizar=blanco)
    f = p.cara(b, 0, 7.8)
    pilas(b, f, crema, L, C, filas, [(1.2, 3.6, .1, 2.35, 3), (6.4, 8.8, .85, 2.6, 3)], tonos=agua, alfeizar=blanco)
    f = p.cara(b, 3.27, 26.4)
    f.wall(crema, 0, f.width, L, C)
    for g in ((-1.9, 21.8), (.5, 23.1)):
        f = p.cara(b, *g)
        m = f.width/2
        pilas(b, f, crema, L, C, filas, [(m-.7, m+.7, .85, 2.6, 2)], tonos=agua, alfeizar=blanco)
    b.finish(0, windows=False, units=0)
    # Crown: four storeys that close the corner notch and lean over the west wing.
    top = [(-.05, 0), (25.47, 0), (25.46, 4.77), (27.1, 4.77), (27.05, 16.1), (17, 16.09), (16.96, 28.28), (3.26, 28.3), (3.28, 24.45),
           (.5, 24.44), (.5, 21.78), (-4.23, 21.77), (-4.2, 10)]
    b = Bloque(ref, 'Corona Balboa', C, T, crema, p.ring(*top), floor, soffit=blanco)
    filas = pisos(C, H, 4)
    f = p.cara(b, 12.7, 0)
    cols = [(.5, 1.4, .85, 2.6, 1), (2.45, 5.6, .85, 2.6, 3), (7.5, 9.8, .85, 2.6, 3), (10.8, 14.05, .85, 2.6, 3), (15.1, 16.2, 1, 2.4, 1), (17.5, 20.1, .85, 2.6, 3), (21.1, 24.6, .85, 2.6, 4)]
    pilas(b, f, crema, C, T, filas, cols, tonos=agua, alfeizar=blanco)
    for c in cols[1:]:
        if c[1]-c[0] > 2:
            f.quad(ALUMINIO, c[0], c[1], C+3*H+.18, C+3*H+.5, .02, b.near)
            for k in range(3):
                f.quad(sombra, c[0], c[1], C+3*H+.23+k*.09, C+3*H+.26+k*.09, .035, b.near)
    y = C+.1
    media = curvo(7.1, 10.2, 1.5, 1.2)
    placa(b.mid, f, blanco, media, y-.9, y)
    baranda(b, f, blanco, media, y, .95)
    f = p.cara(b, 25.47, 2.4)
    pilas(b, f, crema, C, T, filas, [(.65, 3.3, .7, 2.7, 4, 2)], tonos=agua, alfeizar=blanco)
    f = p.cara(b, 27.1, 10.4)
    logias(b, f, [C+H, C+2*H, C+3*H], C, T, [(.9, 10.9, C+.45, C+H-.55)])
    claro = .9, 10.9, C+.45, C+H-.55
    f.quad(('Glass', '5b7476'), *claro, -2.4)
    for u0, u1 in ((.9, 4), (4.2, 7.4), (7.8, 10.9)):
        f.quad(('Glass', '5b7476'), u0, u1, *claro[2:], -.12, b.mid)
        marcos(b, f, (u0, u1, *claro[2:]), -.07, 4, rows=2)
        esquinas(b.mid, f, crema, u0, u1, claro[3], .8, -.02)
    for u0, u1 in ((.9, .91), (4, 4.2), (7.4, 7.8)):
        f.quad(crema, u0, u1, *claro[2:], -.02, b.mid)
    f = p.cara(b, 10, 28.3)
    W = f.width
    altos = [(1.3, 6, C+H+.5, C+3*H-.4), (7.7, 12.4, C+H+.5, C+3*H-.4)]
    bajos = [(*h[:2], y+.7, y+2.6) for h in altos for y in (C, C+3*H)]
    f.wall(crema, 0, W, C, T, altos+bajos, reveal=.35)
    for h in altos:
        arcada(b, f, h, [C+2*H])
    for h in bajos:
        f.quad(VIDRIO, *h, -.35)
        marcos(b, f, h, -.3, 3)
    for u in (0, 6.55, W-.6):
        f.box(blanco, u, u+.6, C, T, 0, .3)
    f = p.cara(b, 3.27, 26.4)
    m = f.width/2
    altos = [(m-.85, m+.85, C+.5, C+1.7*H), (m-.85, m+.85, C+2*H+.3, T-.5)]
    f.wall(crema, 0, f.width, C, T, altos, reveal=.3)
    for h in altos:
        f.quad(('Glass', '5fa79a'), *h, -.3)
        marcos(b, f, h, -.25, 2, rows=5)
        esquinas(b.mid, f, crema, *h[:2], h[3], .84, n=4)
    f = p.cara(b, 17, 22)
    liso = b.edges.index(f)
    arco = 1.3, 3.5, C+1.6, C+2.5*H
    f.wall(crema, 0, f.width, C, T, [arco], reveal=.35)
    arcada(b, f, arco, [], 1.08)
    f.quad(HUECO, .7, 6.1, C+3*H+.1, C+3*H+1.3, .02, b.mid)
    for k in range(3):
        f.quad(sombra, .7, 6.1, C+3*H+.35+k*.3, C+3*H+.45+k*.3, .035, b.near)
    verde = ('Glass', '4f9a94')
    f = p.cara(b, -4.2, 16)
    f.wall(crema, 0, f.width, C, T, [(3, 5.6, C+.6, C+1.9*H), (7.5, 10, C+.9, C+2.6), (3, 9, T-H+.9, T-1)], reveal=.3)
    f.quad(verde, 3, 5.6, C+.6, C+1.9*H, -.3)
    esquinas(b.mid, f, crema, 3, 5.6, C+1.9*H, 1.3)
    marcos(b, f, (3, 5.6, C+.6, C+1.9*H), -.25, 3, rows=4)
    f.quad(VIDRIO, 7.5, 10, C+.9, C+2.6, -.3)
    f.quad(VIDRIO, 3, 9, T-H+.9, T-1, -.3)
    marcos(b, f, (3, 9, T-H+.9, T-1), -.25, 6)
    f = p.cara(b, -2.1, 5)
    f.wall(crema, 0, f.width, C, T, [(3.6, 6.4, C+.7, C+1.9*H)], reveal=.3)
    f.quad(verde, 3.6, 6.4, C+.7, C+1.9*H, -.3)
    esquinas(b.mid, f, crema, 3.6, 6.4, C+1.9*H, 1.35)
    marcos(b, f, (3.6, 6.4, C+.7, C+1.9*H), -.25, 3, rows=4)
    cornisa(b, blanco, C+3*H, .14, .2)
    for i, f in enumerate(b.edges):                 # this band stops at the wall of the tall arch
        if i != liso:
            f.box(blanco, 0, f.width, C+2*H-.2, C+2*H, 0, .14, b.mid, True)
    cornisa(b, blanco, C+.1, .22, .3)
    cornisa(b, blanco, T+.1, .35, .35, b.core)
    b.finish(.9, blanco, False, 0)
    # Last storey steps back from the west side.
    b = Bloque(ref, 'Ático Balboa', T, R, crema, p.ring((5, .5), (25.2, .5), (25.2, 4.9), (26.9, 4.9), (26.9, 16), (16.9, 16), (16.9, 28.25), (3.3, 28.25), (3.3, 16), (5, 16)), floor)
    fila = pisos(T, H, 1)
    f = p.cara(b, 15, .5)
    pilas(b, f, crema, T, R, fila, [(1.2, 4, .85, 2.6, 3), (6, 8.6, .85, 2.6, 3), (11, 13.4, .85, 2.6, 3), (15, 18, .85, 2.6, 3)], tonos=agua, alfeizar=blanco)
    f = p.cara(b, 26.9, 10.4)
    logias(b, f, [T], T, R)
    f = p.cara(b, 10, 28.25)
    pilas(b, f, crema, T, R, fila, [(1.3, 6, .8, 2.5, 3), (7.6, 12.3, .8, 2.5, 3)], .35)
    cornisa(b, blanco, R+.1, .45, .4, b.core)
    b.finish(1, blanco, False, 0)
    # The south-east corner stops a storey lower, under an open pergola.
    b = Bloque(ref, 'Esquina sureste Balboa', C, C+3*H, crema, p.ring((17, 16.1), (25.24, 16.1), (25.21, 21.74), (17, 21.74)), floor)
    f = p.cara(b, 25.2, 19)
    f.wall(crema, 0, f.width, C, C+3*H, [(.5, 3.2, C+.5, C+2.6)])
    f.quad(('Glass', '4f9a94'), .5, 3.2, C+.5, C+2.6, -.16)
    marcos(b, f, (.5, 3.2, C+.5, C+2.6), -.1, 4, rows=3)
    for y, _ in pisos(C, H, 3):
        balcon(b, f, blanco, 0, 0, y+.05, 0, line=[(3.6, 0), (5.62, 1.75), (5.64, 0)])
    f = p.cara(b, 21, 21.74)
    pilas(b, f, crema, C, C+3*H, pisos(C, H, 3), [(1, 3.2, .85, 2.6, 3), (5, 7.3, .85, 2.6, 3)], tonos=agua, alfeizar=blanco)
    cornisa(b, blanco, C+3*H+.1, .35, .35)
    b.finish(.9, blanco, False, 0)
    for u, v in ((24.6, 21.1), (21, 21.1), (24.6, 17), (17.8, 21.1)):
        b.mid.bar(blanco, p.w(u, v), p.e, .45, .45, floor+C+3*H, floor+T-.5)
    prisma(b.mid, blanco, p.ring((17.1, 16.3), (25.6, 16.3), (25.6, 22.1), (17.1, 22.1)), floor+T-.5, floor+T-.1)
    # Stepped penthouse.
    b = Bloque(ref, 'Remate Balboa', R, R+4.6, crema, p.ring((5.2, 1.5), (12, 1.5), (12, 12), (5.2, 12)), floor)
    f = p.cara(b, 8.6, 1.5)
    for i in range(5):
        f.quad(HUECO, .7+i*1.15, 1.3+i*1.15, R+2.9, R+3.4, .02, b.near)
    cornisa(b, blanco, R+4.6, .25, .3)
    b.finish(.4, blanco, False, 0)
    f = Front(b.mid, b.near, p.w(16.96, 28.3), p.w(3.26, 28.3), floor)
    b.mid.face(blanco, f.at(0, R+1.05, .05), f.at(6.85, R+3.4, .05), f.at(13.7, R+1.05, .05))
    b.mid.face(blanco, f.at(13.7, R+1.05, -.3), f.at(6.85, R+3.4, -.3), f.at(0, R+1.05, -.3))


def franjas(b, f, vidrio, color, line, filas, alto=1, vuelo=.4, paso=1.5, marco=ALUMINIO, tonos=(), grueso=.14, lejos=True):
    """Ribbon glazing along a (u, d) line with a solid projecting band at every floor."""
    cinta(b.core, f, vidrio, line, filas[0][0], filas[-1][1])
    fuera, cerca, barras = (paralela(line, t) for t in (vuelo, .08, .06))
    for y, z in filas:
        if lejos:
            cinta(b.core, f, color, cerca, y-.25, y+alto-.1)
        faja(b.mid, f, color, fuera, y-.25, y+alto, grueso)
        for (a, p), (c, q), (e, g), (h, i) in zip(line, line[1:], fuera, fuera[1:]):
            b.mid.face(color, f.at(e, y+alto-.02, g), f.at(a, y+alto-.02, p), f.at(c, y+alto-.02, q), f.at(h, y+alto-.02, i))
            b.mid.face(color, f.at(a, y-.23, p), f.at(e, y-.23, g), f.at(h, y-.23, i), f.at(c, y-.23, q))
        for (a, p), (c, q) in zip(barras, barras[1:]):
            size = hypot(c-a, q-p)
            n = max(1, round(size/paso))
            for k in range(n+1):
                m, t = min(1-.04/size, max(.04/size, k/n)), .035/size
                cinta(b.near, f, marco, [(a+(c-a)*(m-t), p+(q-p)*(m-t)), (a+(c-a)*(m+t), p+(q-p)*(m+t))], y+alto, z-.25)
            for k in range(n):
                if tonos and scene.rng.random() < .35:
                    m, t = (k+.06)/n, (k+.94)/n
                    cinta(b.near, f, ('Glass', scene.rng.choice(tonos)), paralela([(a+(c-a)*m, p+(q-p)*m), (a+(c-a)*t, p+(q-p)*t)], -.03), y+alto, z-.25)


# P.H. Pacific Park ----------------------------------------------------------
def pacific(ref='w1355388730'):
    """Beige tower with dark ribbon glass, a blind projecting bay and round corner balconies."""
    beige, claro, sombra = ('Concrete', 'c2b6a3'), ('Concrete', 'd3c9b8'), ('Concrete', '978b7a')
    oscuro, tonos = ('Glass', '2a3136'), ('333d42', '3d494e', '1f2528', '465257')
    p = Planta((-880.1, -722.62), (.8695, .494))
    floor = nivel(ref)
    D, H = 8.2, 3.35
    M, N, R = D+10*H, D+20*H, D+23*H
    # Podium behind a garden wall. The wall stands on the mapped line and the canopy falls towards it.
    plot = Polygon(scene.data[ref]['points'])
    o, s = p.w(4.84, -9.6), p.w(-14.88, 26.61)
    q = p.w(-15.13, 33.98)
    borde = [Front(None, None, a, c, floor) for a, c in ((s, o), (q, s), (p.w(31.45, 33.72), q))]
    resta = plot
    for f, t, m in zip(borde, (2.7, 2.7, 1.5), (.01, .01, 3)):
        resta = resta.difference(Polygon(zona(f, (-3, 3), (f.width+m, 3), (f.width+m, -t), (-3, -t))))
    b = Bloque(ref, 'Podio Pacific', 0, D, beige, [tuple(c) for c in list(resta.simplify(.05).exterior.coords)[:-1]], floor, roof=('Concrete', 'a49c8f'))
    w, z, g = borde
    for f in b.edges:
        if max(f.n[0]*e.n[0]+f.n[1]*e.n[1] for e in borde) > .9:
            f.quad(sombra, 0, f.width, 5.95, 6.02, .015, b.near)
    f = max(b.edges, key=lambda e: e.n[0]*g.n[0]+e.n[1]*g.n[1] if e.width > 9 else -1)
    b.done.add(b.edges.index(f))
    porche = .5, 15, 2.7, 5.2
    f.wall(beige, 0, f.width, b.base, D, [porche], reveal=2.2, jamb=sombra)
    f.quad(HUECO, *porche, -2.2)
    for u in (5.3, 10.1):
        f.box(claro, u-.2, u+.2, 2.7, 5.2, -.5, -.1, b.mid, True)
    b.finish(1, claro, False, 0)
    for f in borde:
        f.part, f.near = b.mid, b.near
    muro, tope = ('Concrete', 'b5aa98'), ('Concrete', '8e8474')
    puerta = (25.2, 26.6)
    for a, c in ((0, 8), (8, 16), (16, puerta[0]), (puerta[1], 33), (33, w.width)):
        y = max(cota(w, a), cota(w, c))
        w.box(muro, a, c, min(cota(w, a), cota(w, c))-.3, y+2.5, -.3, -.02, b.core, True)
        w.box(tope, a, c, y+2.5, y+2.62, -.36, .04, b.mid, True)
    y = cota(w, 26)
    w.quad(('Metal', '23211f'), *puerta, y, y+2.1, -.2)
    w.box(tope, puerta[0]-1.8, puerta[1]+4.2, y+2.3, y+2.5, -.3, .06, b.mid, True)
    lona = ('Metal', 'b9b6a2')
    y = max(cota(z, 0), cota(z, z.width))
    z.box(muro, 0, z.width, min(cota(z, 0), cota(z, z.width))-.3, y+2.5, -.3, -.02, b.core, True)
    z.box(tope, 0, z.width, y+2.5, y+2.62, -.36, .04, b.mid, True)
    for f, a, n in ((w, 13.6, 9), (z, .1, 2)):
        paso = 3 if f is w else 3.45
        for i in range(n):
            f.wedge(lona, a+i*paso+.03, a+(i+1)*paso-.03, 5.5, 3.5, -2.7, -.45, .08, b.mid)
            f.box(('Metal', '6d6a60'), a+i*paso-.04, a+i*paso+.04, 3.3, 3.42, -2.7, -.45, b.near, True)
    for f, us in ((w, (34.4, 20.3)), (z, (.4, 6.9)), (g, (.4, 5.6, 10.8, 16, 21.2, 26.4))):
        for u in us:
            y = cota(f, u)
            f.box(claro, u-.28, u+.28, y-.3, y+2.95, -.5, .03, b.mid, True)
            f.quad(sombra, u-.05, u+.05, y+.4, y+2.4, .045, b.near)
            x, z, h = f.at(u, y+2.95, -.24)
            b.near.post(('Metal', '33312d'), (x, z), (x, z), h, h+.16, .07, .05, 6)
            for h0, h1, r0, r1 in ((.16, .28, .1, .19), (.28, .42, .19, .19), (.42, .54, .19, .08)):
                b.near.post(('Glass', 'e9e6d8'), (x, z), (x, z), h+h0, h+h1, r0, r1, 8)
    for a, c in zip((.7, 5.9, 11.1, 16.3, 21.5, 26.7), (5.3, 10.5, 15.7, 20.9, 26.1, 31)):
        y = max(cota(g, a), cota(g, c))
        g.box(muro, a, c, min(cota(g, a), cota(g, c))-.3, y+2.35, -.35, -.12, b.mid, True)
        b.near.tube(claro, [g.at(a, y+2.6, -.24), g.at(c, y+2.6, -.24)], .05, 6)
    # Green garden dome on the deck.
    x, z = p.w(-4.5, 22.5)
    for h0, h1, r0, r1 in ((0, .5, 1.8, 1.7), (.5, 1.1, 1.7, 1.2), (1.1, 1.5, 1.2, .2)):
        b.mid.post(('Metal', '3f8f62'), (x, z), (x, z), floor+D+h0, floor+D+h1, r0, r1, 8)
    # Shaft on its mapped outline.
    ring = p.ring((0, 0), (26.18, 0), (25.99, 21.19), (22.73, 21.07), (22.88, 23.91), (2.89, 23.74), (3.02, 20.98), (-.22, 20.95))
    b = Bloque(ref, 'Torre Pacific', D, R, beige, ring, floor)
    todas, bajas, medias = pisos(D, H, 23), pisos(D, H, 10), pisos(M, H, 10)
    # West: blind bay over ribbon windows, slot, two balcony bands and the round corner.
    f = p.cara(b, 0, 10)
    hondo = [(8.7, 13.3), (15.3, 19.6)]
    f.wall(beige, 7.1, f.width, D, N, [(*h, D+.9, N-.4) for h in hondo]+[(7.4, 8.3, D+1.2, N-1), (14.2, 14.9, D+1.2, N-1)], reveal=.9, jamb=sombra)
    f.wall(beige, 0, f.width, N, R, [(.01, 5.4, N+.9, N+H-.4), (.01, 5.4, N+H+.9, N+2*H-.4), (8.7, 13.3, N+.9, N+2*H-.4), (15.3, 19.6, N+.9, N+2*H-.4), (1, 2.2, R-2.6, R-.8), (9, 13, R-2.6, R-.9)], reveal=.5)
    for h in ((.01, 5.4, N+.9, N+H-.4), (.01, 5.4, N+H+.9, N+2*H-.4), (8.7, 13.3, N+.9, N+2*H-.4), (15.3, 19.6, N+.9, N+2*H-.4), (1, 2.2, R-2.6, R-.8), (9, 13, R-2.6, R-.9)):
        f.quad(oscuro, *h, -.5)
        marcos(b, f, h, -.44, max(1, round((h[1]-h[0])/1.3)), ALUMINIO)
    for h in hondo:
        f.quad(oscuro, *h, D+.9, N-.4, -.9)
        banda(b.mid, f, claro, *h, N+H-.45, N+H+.95, -.5, .1)
    for a, c in ((7.4, 8.3), (14.2, 14.9)):
        f.quad(HUECO, a, c, D+1.2, N-1, -.9)
        for y, _ in todas[1:20]:
            banda(b.mid, f, beige, a, c, y-.7, y+1.2, -.9, 0, False)
    for i, (y, _) in enumerate(todas[:20]):
        for a, c in hondo:
            if i < 10:
                banda(b.mid, f, claro, a-.1, c+.1, y-.3, y+.95, -.9, .25)
            else:
                faja(b.mid, f, claro, [(a-.1, .02), (a+.2, .42), (c-.2, .42), (c+.1, .02)], y-.3, y+.95, .14)
                placa(b.mid, f, claro, [(a, -.9), (a, .3), (c, .3), (c, -.9)], y-.28, y-.1)
            vano = a, c, y+.95, y+H-.35
            marcos(b, f, vano, -.84, 2 if i < 10 else 3, ALUMINIO)
            if scene.rng.random() < .5:
                m = (a+c)/2
                f.quad(('Glass', scene.rng.choice(tonos)), *((a, m) if scene.rng.random() < .5 else (m, c)), *vano[2:], -.87, b.near)
        medio = [(20.3-1.05*cos(pi*k/6), .02+1.15*sin(pi*k/6)) for k in range(7)]
        placa(b.mid, f, claro, medio, y-.3, y-.12)
        faja(b.mid, f, claro, medio, y-.12, y+.8, .1)
        b.near.tube(claro, [f.at(u, y+1, d) for u, d in medio], .035, 5)
        f.quad(HUECO, 19.75, 20.85, y+.1, y+2.3, .02, b.mid)
    b.mid.post(claro, f.at(20.3, 0, 1.15)[:2], f.at(20.3, 0, 1.15)[:2], floor+D, floor+N+.9, .34, .34, 8)
    # Blind bay, nine storeys high, with its soffit over the ribbon windows.
    S = D+9*H
    f.wall(beige, 0, 7.1, D, S, [(.5, 2.9, D+1.1, S-.5), (3.5, 6.7, D+1.1, S-.5)], reveal=.35)
    for a, c, k in ((.5, 2.9, 2), (3.5, 6.7, 3)):
        f.quad(oscuro, a, c, D+1.1, S-.5, -.35)
        for y, z in bajas[:9]:
            if y > D:
                banda(b.mid, f, claro, a-.1, c+.1, y-.5, y+1.1, -.35, .18)
            marcos(b, f, (a, c, y+1.1, z-.5), -.3, k, ALUMINIO)
    f.quad(beige, 0, 7.1, S, N, 0)
    ciego = Bloque(ref, 'Cuerpo ciego Pacific', S, N, claro, zona(f, (-.02, .05), (7.1, .05), (7.1, 1), (-.02, 1)), floor)
    k = max(ciego.edges, key=lambda e: e.at(e.width/2, 0)[0]*f.n[0]+e.at(e.width/2, 0)[1]*f.n[1])
    ciego.done.add(ciego.edges.index(k))
    pilas(ciego, k, claro, S, N, todas[9:20], [(.7, 1.7, 1.2, 2, 1), (3.3, 5.3, .9, 2.5, 2)], .22, marco=ALUMINIO, vidrio=oscuro)
    ciego.finish(0, windows=False, units=0)
    # Glass return beside the round balconies and the banded south face.
    f = p.cara(b, 2.95, 22.3)
    f.wall(beige, 0, f.width, D, R)
    f = p.cara(b, 12.9, 23.8)
    W = f.width
    franjas(b, f, oscuro, claro, [(-.2, -2.3), (-.05, .75), (6.9, .9), (6.9, 0)], bajas, 1.05, .35, 1.4, tonos=tonos)
    franjas(b, f, oscuro, claro, [(7.35, .02), (W, .02)], bajas, 1.05, .35, 1.4, tonos=tonos)
    f.quad(sombra, 0, W, D, M)
    f.quad(sombra, 0, W, M, N)
    arco = [(0, .75), (5, 1.05), (10, 1.15), (15, 1), (W, .6)]
    franjas(b, f, oscuro, claro, [(-.2, -2.3), (-.05, .75), *arco[1:]], medias, 1.05, .35, 1.4, tonos=tonos)
    for y, line in ((M, [(0, 0), *arco, (W, 0)]), (N-.3, [(0, 0), *paralela(arco, .35), (W, 0)])):
        placa(b.core, f, claro, line, y-.28, y-.08)
    b.core.face(sombra, f.at(W, M, .6), f.at(W, M, 0), f.at(W, N, 0), f.at(W, N, .6))
    grupos = [(4.4, 7.2), (8.2, 11), (12, 14.8)]
    lados = [(.5, 3.4), (16, 19.3)]
    f.wall(beige, 0, W, N, R, [(*h, N+.5, N+2*H-.35) for h in grupos]+[(*h, N+i*H+.7, N+(i+1)*H-.4) for h in lados for i in (0, 1)] +
           [(1.6, 4, R-2.5, R-.8), (4.6, 10.2, R-2.5, R-.8), (10.8, 14.2, R-2.5, R-.8), (15.2, 18, R-2.5, R-.8)], reveal=.4)
    for h in grupos:
        f.quad(oscuro, *h, N+.5, N+2*H-.35, -.4)
        marcos(b, f, (*h, N+.5, N+2*H-.35), -.34, 2, ALUMINIO, rows=5)
        banda(b.mid, f, sombra, *h, N+H-.25, N+H+.25, -.4, -.1, False)
    for h in lados:
        for i in (0, 1):
            vano = *h, N+i*H+.7, N+(i+1)*H-.4
            f.quad(oscuro, *vano, -.4)
            marcos(b, f, vano, -.34, 2, ALUMINIO)
            f.box(claro, h[0]-.3, h[1]+.3, N+i*H+.3, N+i*H+.62, 0, .5, b.mid)
    for a, c, k in ((1.6, 4, 2), (10.8, 14.2, 3), (15.2, 18, 2)):
        f.quad(HUECO, a, c, R-2.5, R-.8, -.4)
        marcos(b, f, (a, c, R-2.5, R-.8), -.34, k, ALUMINIO)
    f.quad(('Glass', '9fbccc'), 4.6, 10.2, R-2.5, R-.8, -.4)
    for u in (6.4, 8.3):
        f.box(beige, u, u+.3, R-2.5, R-.8, -.38, 0, b.mid)
    # East: paired window stacks with pale side panels and a recessed service slot.
    f = p.cara(b, 26, 10.6)
    pilas(b, f, beige, D, R, todas, [(1.5, 5, .95, 2.75, 3), (8.3, 10.1, .5, 2.75, 2), (12.9, 17, .95, 2.75, 3), (19, 20, 1.2, 2.2, 1)], .3, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, antepecho=claro)
    for y, z in todas[:-1]:
        for a, c in ((5.15, 7.3), (11, 12.75)):
            f.box(claro, a, c, y+.2, z-.5, 0, .1, b.mid)
            f.quad(HUECO, a, c, z-.45, z-.12, .02, b.near)
        banda(b.mid, f, claro, 8.2, 10.2, y-.12, y+.1, -.3, .35)
    f = p.cara(b, 24.3, 21.1)
    f.wall(beige, 0, f.width, D, R)
    f = p.cara(b, 22.8, 22.5)
    pilas(b, f, beige, D, R, todas, [(.4, 2.3, 1, 2.7, 2)], .3, marco=ALUMINIO, vidrio=oscuro)
    f = p.cara(b, 1.4, 20.97)
    f.wall(beige, 0, f.width, D, R)
    # North: ribbon windows, small corner windows and a blind top storey.
    f = p.cara(b, 13, 0)
    W = f.width
    cols = [(2.6, 5, .95, 2.6, 2), (11.2, 16.6, 1.05, 2.75, 4), (16.8, 22.2, 1.05, 2.75, 4), (24.4, 25.9, 1.1, 2.4, 1)]
    pilas(b, f, beige, D, R-3*H, todas[:20], cols, .3, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, antepecho=claro)
    for y, _ in todas[1:20]:
        f.box(claro, 11, 22.4, y+.85, y+1.03, 0, .22, b.mid)
        f.box(claro, 2.4, 5.2, y+.75, y+.93, 0, .5, b.mid)
        if y > M and scene.rng.random() < .5:
            f.cooler(2.5, y+.95, .05)
    altos = [(10.4, 11.3, N+H+1.5, N+H+2.3), (11.8, 15.2, N+H+.9, N+H+2.8), (15.8, 21.6, N+H+.7, N+H+2.9), (21.9, W-.05, N+H+.7, N+H+2.9),
             (2.6, 5, N+1, N+2.6), (11.2, 16, N+1, N+2.75), (16.2, 21.6, N+1, N+2.75), (24.4, 25.9, N+1.1, N+2.4), (2.6, 5, N+H+1, N+H+2.6),
             (10.3, 11.6, N+2*H+.8, N+2*H+2.5), (11.8, 14.4, N+2*H+.8, N+2*H+2.5), (24.9, 26, N+2*H+.8, N+2*H+2.6)]
    f.wall(beige, 0, W, N, R, altos, reveal=.3)
    for h in altos:
        f.quad(oscuro, *h, -.3)
        marcos(b, f, h, -.24, max(1, round((h[1]-h[0])/1.3)), ALUMINIO)
    f.box(claro, 10, 15.2, R-.75, R-.45, 0, .5, b.mid)
    for y in (N-.25, N+2*H-.1):
        cornisa(b, claro, y+.2, .12, .22)
    b.finish(1.1, claro, False, 0)
    b = Bloque(ref, 'Casa de máquinas Pacific', R, R+7.2, beige, p.ring((12.2, 2), (20, 2), (20, 12), (12.2, 12)), floor)
    b.finish(.5, claro, False, 0)


# P.H. Vista del Este --------------------------------------------------------
def este(ref='w146826462'):
    """White thirteen-storey block with brown panels under its windows and a thin flat roof."""
    blanco, pardo, sombra = ('Concrete', 'e9e8e3'), ('Concrete', '5e4039'), ('Concrete', 'c4c3bd')
    azul, oscuro, tonos = ('Metal', '2f5f9e'), ('Glass', '39444a'), ('2c3539', '55646a', '4a4f4c', '6d6a5f')
    p = Planta((-825.42, -675.55), (.8785, .4777))
    floor = nivel(ref)
    H, T, R = 2.95, 11*2.95, 13*2.95
    b = Bloque(ref, 'Vista del Este', 0, T, blanco, floor=floor)
    alto = Bloque(ref, 'Pisos altos Vista del Este', T, R, blanco, p.ring((0, 0), (21, 0), (21, 15.6), (0, 15.6)), floor)
    filas, arriba = pisos(0, H, 13), pisos(T, H, 2)

    def panel(f, a, c, y):
        f.quad(pardo, a, c, y+.08, y+.84, .02, b.mid)
        for k in range(1, 4):
            f.quad(('Concrete', '4c342f'), a, c, y+.08+k*.19, y+.11+k*.19, .034, b.near)

    # North: two pairs of window stacks, each window with a panel below to one side.
    f = p.cara(b, 10.5, 0)
    cols = [(.7, 3.8, .95, 2.4, 3), (4.75, 5.6, 1.25, 2, 1), (6.8, 10.6, .95, 2.4, 3), (11.1, 14.8, .95, 2.4, 3), (16, 16.8, 1.25, 2, 1), (17.8, 20.8, .95, 2.4, 3)]
    pilas(b, f, blanco, b.base, T, filas[1:11], cols, .22, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, alfeizar=blanco)
    for y, _ in filas[1:11]:
        for a, c in ((.6, 2.4), (6.8, 8.6), (12.9, 14.8), (18.9, 20.8)):
            panel(f, a, c, y)
    for u in (6.2, 15.4, 17.3):
        f.box(sombra, u, u+.08, H, T, 0, .05, b.near)
    f = p.cara(alto, 10.5, 0)
    altos = [[(.1, 3.9, .95, 2.4, 3), (4.5, 5.3, 1.3, 2, 1), (5.8, 6.8, 1.1, 2.1, 1), (7.2, 10.1, .95, 2.4, 3), (10.8, 13, .95, 2.4, 2), (13.5, 14.5, 1.2, 2, 1), (17, 20.6, .95, 2.4, 4)],
             [(.1, 3.8, .95, 2.4, 3), (4.5, 8.6, .95, 2.4, 4), (9, 9.8, 1.3, 2, 1), (11.2, 12, 1.3, 2, 1), (12.9, 16.3, .95, 2.4, 3), (17.3, 20.4, .95, 2.4, 3)]]
    for fila, grupo in zip(arriba, altos):
        pilas(alto, f, blanco, *fila, [fila], grupo, .22, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, alfeizar=blanco)
    for y, us in ((T, ((7.3, 9), (12.6, 14.2))), (T+H, ((.6, 2.4), (7, 8.6), (13, 14.7), (18.6, 20.3)))):
        for a, c in us:
            panel(f, a, c, y)
    # East: ledges under every row, condensers and a blind white strip at the corner.
    f = p.cara(b, 21, 9.3)
    cols = [(.9, 3.1, .95, 2.4, 2), (4.2, 8.3, .95, 2.4, 4), (9.2, 11, 1, 2.3, 1), (11.3, 13.1, 1, 2.3, 2)]
    pilas(b, f, blanco, b.base, T, filas[1:11], cols, .22, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, alfeizar=blanco)
    for i, (y, _) in enumerate(filas[1:11]):
        banda(b.mid, f, blanco, 0, 13.3, y+.02, y+.2, 0, .3)
        if i % 3 != 1:
            f.cooler(6.3+(i*7 % 5)*.35, y+.25)
    f = p.cara(alto, 21, 7.8)
    for fila, grupo in zip(arriba, ([(.2, 3, .95, 2.4, 3), (3.4, 4.6, 1, 2.3, 1), (5, 7.8, .95, 2.4, 3), (10.2, 11.2, 1.2, 2, 1)],
                                    [(.3, 5, .95, 2.4, 4), (5.9, 6.8, 1.3, 2, 1), (7.4, 8.3, 1.3, 2, 1), (9.1, 10, 1.3, 2, 1), (11.1, 14.6, .95, 2.4, 4)])):
        pilas(alto, f, blanco, *fila, [fila], grupo, .22, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, alfeizar=blanco)
        banda(b.mid, f, blanco, 0, 14.5 if fila[0] == T else 15, fila[0]+.02, fila[0]+.2, 0, .3)
        panel(f, .5, 1.9, fila[0]+.1)
        f.cooler(8.6, fila[0]+.3)
    # South: solid balconies, windows with panels, corner glazing and blue awnings.
    f = p.cara(b, 10.5, 18.6)
    cols = [(6.2, 7.3, .1, 2.35, 1), (7.5, 8.8, 1, 2.35, 1), (10.2, 11.3, .1, 2.35, 1), (11.5, 13, 1, 2.35, 2), (15.4, 20.9, .95, 2.4, 4)]
    nicho = .5, 5, H+.1, T-.4
    pilas(b, f, blanco, b.base, T, filas[1:11], cols, .22, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, alfeizar=blanco, huecos=[nicho])
    f.recess(sombra, *nicho, -1.5, 0)
    f.quad(HUECO, *nicho, -1.5)
    for i, (y, _) in enumerate(filas[1:11]):
        if i:
            banda(b.mid, f, blanco, .5, 5, y-.4, y+.1, -1.5, 0, False)
        linea = [(.2, 0), (.2, 1), (5.3, 1), (5.3, 0)]
        placa(b.mid, f, blanco, linea, y-.14, y+.04)
        faja(b.mid, f, blanco, linea, y+.04, y+.95, .12)
        marcos(b, f, (1, 4.6, y+.1, y+2.3), -1.45, 3, ALUMINIO)
        panel(f, 7.5, 8.8, y)
        panel(f, 11.5, 13, y)
        if i in (2, 4, 5, 9):
            f.wedge(azul, .3, 5.2, y+2.7, y+2.1, 0, 1.2, .05, b.mid)
    # Terrace on the eleventh floor slab, with two blue canopies.
    f = p.cara(alto, 10.5, 15.6)
    for fila in arriba:
        pilas(alto, f, blanco, *fila, [fila], [(1, 4.4, .1, 2.4, 3), (6, 9.4, .1, 2.4, 3), (11, 15, .1, 2.4, 3), (16.4, 19.8, .9, 2.4, 3)], .22, marco=ALUMINIO, vidrio=oscuro)
    g = p.cara(b, 10.5, 18.6)
    faja(b.mid, g, blanco, [(.01, -2.9), (.01, -.02), (g.width-.01, -.02), (g.width-.01, -2.9)], T, T+.95, .14)
    f.box(('Metal', '3c6ea8'), 9, 20.5, T+H-.1, T+H+.12, 0, 2.6, b.mid, True)
    f.box(('Metal', '3c6ea8'), 9, 20.5, T+H+.12, T+H+.8, 2.5, 2.6, b.mid, True)
    f.wedge(azul, 11.5, 20.8, R-.3, R-.95, .05, 3, .08, b.mid)
    for u in (11.7, 16, 20.4):
        f.box(('Metal', 'd9dcda'), u-.04, u+.04, T+H+.12, R-.9, 2.8, 2.9, b.near, True)
        f.box(('Metal', 'd9dcda'), u-.05, u+.05, T, T+H-.1, 2.45, 2.55, b.mid, True)
    # West: only its upper south half is visible, behind the neighbouring tower.
    f = p.cara(b, 0, 9.3)
    cols = [(1.5, 4.2, .95, 2.4, 3), (6, 8, .95, 2.4, 2), (10, 12.6, .95, 2.4, 3), (13.5, 14.5, 1.1, 2.1, 1), (15.1, 18, .95, 2.4, 3)]
    pilas(b, f, blanco, b.base, T, filas[1:11], cols, .22, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, alfeizar=blanco)
    for y, _ in filas[6:11]:
        panel(f, 10.1, 11.7, y)
        panel(f, 16.4, 18, y)
    f = p.cara(alto, 0, 7.8)
    for fila, grupo in zip(arriba, ([(1.5, 4.2, .95, 2.4, 3), (7.6, 10.2, .95, 2.4, 3), (10.8, 11.8, .95, 2.4, 1), (12.3, 15, .95, 2.4, 3)],
                                    [(1.5, 4.2, .95, 2.4, 3), (6.6, 7.2, 1.3, 2, 1), (8, 8.6, 1.3, 2, 1), (9.4, 10, 1.3, 2, 1), (10.8, 11.8, .95, 2.4, 1), (12.1, 14.1, .95, 2.4, 2), (14.4, 15.3, .95, 2.4, 1)])):
        pilas(alto, f, blanco, *fila, [fila], grupo, .22, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, alfeizar=blanco)
        panel(f, 12.4, 14, fila[0])
    b.finish(0, windows=False, units=0)
    alto.finish(0, windows=False, units=0)
    prisma(alto.core, blanco, p.ring((-.7, -.7), (21.7, -.7), (21.7, 16.3), (-.7, 16.3)), floor+R+.02, floor+R+.22)
    prisma(alto.mid, ('Metal', '33445c'), p.ring((-.78, -.78), (21.78, -.78), (21.78, 16.38), (-.78, 16.38)), floor+R+.23, floor+R+.36)
    prisma(alto.core, ('Concrete', 'dddcd6'), p.ring((5, 6.5), (11, 6.5), (11, 12), (5, 12)), floor+R+.37, floor+R+4)
    x, z = p.w(13, 8)
    for dx in (0, .5):
        for dv in (0, .5):
            q = p.w(13+dx, 8+dv)
            alto.near.post(('Metal', '8b8f90'), q, q, floor+R+.37, floor+R+4.6, .03, .03, 4)
    for k in range(5):
        for a, c in (((0, 0), (.5, .5)), ((.5, 0), (0, .5))):
            y = floor+R+.6+k*.8
            alto.near.tube(('Metal', '8b8f90'), [(*p.w(13+a[0], 8+a[1]), y), (*p.w(13+c[0], 8+c[1]), y+.7)], .02, 3)
    for u, v in ((13.25, 7.9), (12.9, 8.3), (13.6, 8.3)):
        alto.near.bar(('Metal', 'd5d7d4'), p.w(u, v), p.e, .22, .12, floor+R+2.9, floor+R+4.5)


# P.H. Vista Tower -----------------------------------------------------------
def vista(ref='w239524035'):
    """Cream tower read from the north-east. Window stacks with ledges north, hooded windows and framed strips east."""
    crema, claro, sombra = ('Concrete', 'f3ede1'), ('Concrete', 'faf6ee'), ('Concrete', 'd5cdbd')
    oscuro, pardo, tonos = ('Glass', '343c44'), ('Glass', '6b4a46'), ('2a3138', '4c565c', '5a5f63')
    p = Planta((-742.38, -1140.09), (.979, -.2042))
    floor = nivel(ref)
    D, H = 16, 2.9
    R = D+19*H
    b = Bloque(ref, 'Podio Vista Tower', 0, D, crema, floor=floor, roof=('Concrete', 'a39d8f'))
    b.finish(1, claro, False, 0)
    ring = p.ring((4.1, 19.4), (4.14, 29.29), (8.01, 33.37), (12.28, 29.37), (14.43, 31.63), (16.63, 29.57), (16.47, 19.26), (18.92, 17.26), (18.97, 7.29),
                  (18.08, 6.29), (2.59, 6.52), (1.73, 7.77), (1.75, 17.27))
    b = Bloque(ref, 'Torre Vista', D, R, crema, ring, floor)
    filas = pisos(D, H, 19)
    # North: three recessed window stacks between panels that stand forward.
    f = p.cara(b, 10.3, 6.4)
    W = f.width
    cols = [(2.5, 4.1, .85, 2.5, 2), (5.1, 6.3, 1.85, 2.3, 1), (7.3, 9.2, .85, 2.5, 2), (10, 11.3, 1.85, 2.3, 1), (12.4, 14.6, .85, 2.5, 2)]
    pilas(b, f, crema, D, R-H, filas[:-1], cols, .55, marco=ALUMINIO, vidrio=oscuro, tonos=tonos, antepecho=sombra)
    pilas(b, f, crema, R-H, R, filas[-1:], [(2.5, 4.3, .85, 2.5, 2), (5.1, 5.9, 1.6, 2.1, 1), (7.1, 9.3, .85, 2.5, 3), (9.9, 10.8, .85, 2.5, 1), (11.2, 11.9, 1.6, 2.1, 1), (12.5, 14.6, .85, 2.5, 2)], .4, marco=ALUMINIO, vidrio=oscuro)
    for i, (y, _) in enumerate(filas):
        f.box(claro, 2.3, 14.8, y-.1, y+.12, 0, .22, b.mid)
        if i < 18:
            for a, c in ((4.35, 7.1), (9.45, 12.2)):
                banda(b.near, f, claro, a, c, y+.12, y+1.75, 0, .12)
            for k, u in enumerate((3.25, 7.35, 13)):
                f.box(crema, u-.15, u+1.05, y+.12, y+.2, -.05, .55, b.near)
                if scene.rng.random() < .8:
                    f.cooler(u, y+.22, -.05, ('Metal', 'c6c3b6'))
    f.quad(sombra, 2.3, 14.8, R-H+.2, R-H+.75, .02, b.mid)
    # East: blind wall with one hooded window, then the framed strips of the southern bay.
    f = p.cara(b, 18.95, 12.3)
    pilas(b, f, crema, D, R, filas, [(2.3, 4.5, .85, 2.35, 3)], .25, marco=ALUMINIO, vidrio=oscuro, tonos=tonos)
    for y, _ in filas:
        f.wedge(claro, 1.9, 5, y+2.75, y+2.5, 0, .95, .13, b.mid)
        f.box(claro, 2.2, 4.6, y+.82, y+.95, 0, .12, b.near)
    f.box(sombra, 1.95, 2.03, D, R, 0, .06, b.near)
    f = p.cara(b, 16.55, 24.4)
    W = f.width
    pilas(b, f, claro, D, R, filas, [(.1, 1.7, .25, 2.55, 2), (2.05, 2.95, .25, 2.55, 1), (4.6, 5.35, .25, 2.55, 1), (5.6, 6.9, .25, 2.55, 2), (7.25, 9.6, .25, 2.55, 2)], .3, marco=ALUMINIO, vidrio=pardo, tonos=('5d4340', '775650', '4a4a4f'), antepecho=claro)
    for y, _ in filas:
        f.box(claro, -.1, W, y-.14, y+.16, 0, .45, b.mid)
        f.quad(oscuro, 3.1, 4.5, y+1.95, y+2.5, .02, b.near)
        f.quad(oscuro, 3.1, 3.5, y+1.1, y+1.95, .02, b.near)
    for u in (1.85, 3, 5.4, 7.05):
        f.box(claro, u, u+.14, D, R, 0, .3, b.mid)
    # South and west: not photographed. A quiet rhythm of the same windows.
    for g, k in (((15.5, 30.6), 1), ((13.35, 30.5), 1), ((10.1, 31.4), 1), ((6.1, 31.3), 1), ((4.1, 24.3), 2), ((1.74, 12.5), 2)):
        f = p.cara(b, *g)
        pilas(b, f, crema, D, R, filas, [((i+.5)*f.width/k-.9, (i+.5)*f.width/k+.9, .85, 2.4, 2) for i in range(k)], .22, marco=ALUMINIO, vidrio=oscuro, tonos=tonos)
    b.finish(1.6, claro, False, 0)
    for name, y, *q in (('Caja alta', 7, 12.8, 16, 6.65, 13), ('Caja baja', 4.8, 10.3, 12.8, 6.65, 13)):
        c = Bloque(ref, name+' Vista', R, R+y, claro, p.ring((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])), floor)
        c.finish(.3, claro, False, 0)


# Ocean Business Plaza -------------------------------------------------------
def suave(points, n=3):
    """Catmull-Rom curve through plan points."""
    out = []
    q = [tuple(2*a-c for a, c in zip(points[0], points[1]))]+points+[tuple(2*a-c for a, c in zip(points[-1], points[-2]))]
    for a, c, d, e in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*k1+(k2-k0)*t+(2*k0-5*k1+4*k2-k3)*t*t+(3*k1-k0-3*k2+k3)*t**3) for k0, k1, k2, k3 in zip(a, c, d, e)))
    return out+[points[-1]]


def banesco(ref='w146804079'):
    """Curtain-walled parking podium on recessed glass floors, with a curved shaft of sun shades behind it."""
    azul, teal, negro = ('Glass', '1b5a92'), ('Glass', '3a8796'), ('Glass', '141b22')
    blanco, arena, piedra = ('Metal', 'd5d8d8'), ('Concrete', 'cdc6b4'), ('Concrete', '403c3b')
    azules, teales = ('175084', '2064a0', '19548a', '2b70aa'), ('418f99', '37828d', '48969f', '327b86')
    floor = nivel(ref)
    A, B, C, D = [tuple(q) for q in scene.data[ref]['points'][:4]]
    assert A[0] < C[0] and B[0] > C[0] and D[1] < A[1]
    G, K, P = 4.7, 9.5, 32
    plot = orient(Polygon([A, B, C, D]), 1)

    def dentro(t):
        return [tuple(c) for c in list(orient(plot.buffer(-t, join_style='mitre'), 1).exterior.coords)[:-1]]

    def frente(b, a, c):
        m = (a[0]+c[0])/2, (a[1]+c[1])/2
        return b.front(min(range(len(b.edges)), key=lambda i: dist(b.edges[i].at(b.edges[i].width/2, 0)[:2], m)))

    # Lobby set well back, glazed mezzanine at the slab edge and dark round columns under it.
    cemento = ('Concrete', '5b5854')
    bajo = Bloque(ref, 'Planta baja Ocean Plaza', 0, G, cemento, dentro(5.4), floor)
    alto = Bloque(ref, 'Entrepiso Ocean Plaza', G, K, cemento, dentro(3.2), floor)
    for b, y0, y1, vidrio in ((bajo, bajo.base, G, ('Glass', '27343a')), (alto, G, K, ('Glass', '52666b'))):
        sur = max(range(len(b.edges)), key=lambda i: b.edges[i].n[1])
        for i in range(len(b.edges)):
            f = b.front(i)
            W = f.width
            if i == sur:
                f.wall(cemento, 0, W, y0, y1)
                continue
            n = max(2, round(W/5.2))
            hueco = (.4, W-.4, .4, 4.2) if b is bajo else (.3, W-.3, G+.95, 9.1)
            f.wall(cemento, 0, W, y0, y1, [hueco], reveal=.2)
            f.quad(vidrio, *hueco, -.2)
            marcos(b, f, hueco, -.14, n*(2 if b is bajo else 3), ALUMINIO, rows=1 if b is bajo else 2)
            for k in range(n*3):
                if scene.rng.random() < .3:
                    a = hueco[0]+(hueco[1]-hueco[0])*k/n/3
                    f.quad(('Glass', scene.rng.choice(('66787a', '8a8d82', '3c4c51'))), a+.06, a+(hueco[1]-hueco[0])/n/3-.06, hueco[2]+.1, hueco[3]-.1, -.17, b.near)
            if b is alto:
                # Dark glass rail over the white slab edge.
                f.quad(('Glass', '1d2a30'), 0, W, G+.1, G+.92, .03, b.mid)
                f.box(ALUMINIO, 0, W, G+.9, G+.96, 0, .08, b.near)
                continue
            f.box(('Metal', 'b9bcba'), .6, W-.6, 2.85, 3.45, 0, .16, b.mid)
            for k in range(1, n):
                f.quad(('Metal', '8f9492'), .6+k*(W-1.2)/n-.01, .6+k*(W-1.2)/n+.01, 2.87, 3.43, .175, b.near)
            m = max(3, round(W/6.8))
            for k in range(m):
                q = f.at((k+.5)*W/m, 0, 1.55)[:2]
                b.mid.post(('Concrete', '343b41'), q, q, scene.walk_y(*q)-.1, floor+G-.2, .45, .45, 12)
    alto._under(('Concrete', '85827c'), alto.shape, floor+G-.21, alto.mid)
    for f in alto.edges:
        f.box(blanco, -.05, f.width+.05, G-.25, G+.08, 0, .12, alto.core)
    # Dark stone wall under the curtain at the west end.
    w = Front(b.core, b.near, D, A, floor)
    if w.n[0] > 0:
        w = Front(b.core, b.near, A, D, floor)
    w.box(piedra, 3.2, w.width-.2, min(cota(w, 4), cota(w, w.width))-.3, K, -3.4, -.35, b.core, True)
    for k in range(1, 12):
        w.quad(('Concrete', '333030'), 3.2+k*3.3, 3.26+k*3.3, 0, K, -.335, b.near)
    # Raised forecourt: steps and planters on the north side, a planted edge on the avenue.
    n, e = [Front(bajo.mid, bajo.near, q, t, floor) for q, t in ((C, D), (B, C))]
    n, e = [f if (f.at(1, 0, 1)[0]-plot.centroid.x)*f.n[0]+(f.at(1, 0, 1)[1]-plot.centroid.y)*f.n[1] > 0 else Front(bajo.mid, bajo.near, f.p, tuple(shift(f.p, f.a, f.width)), floor) for f in (n, e)]
    patio = plot.buffer(-.5, join_style='mitre').difference(Polygon(zona(n, (-9, 9), (n.width+9, 9), (n.width+9, -3.3), (-9, -3.3))))
    prisma(bajo.core, ('Concrete', 'a29d93'), list(patio.exterior.coords)[:-1], floor-2.2, floor+.02)
    for u0, u1 in ((20, 27), (34, 41)):
        y = min(cota(n, u0, -.3), cota(n, u1, -.3))
        k = max(2, round(-y/.165))
        for i in range(k):
            n.box(('Concrete', '8d8a83'), u0, u1, y-.3, y-y*(i+1)/k-(.02 if i == k-1 else 0), -3.3+2.9*(k-1-i)/k-.01 if i < k-1 else -3.31, -.4-2.9*i/k, bajo.mid, True)
        for u in (u0+.1, (u0+u1)/2, u1-.1):
            bajo.near.tube(('Metal', 'a9adad'), [n.at(u, y+.95, -.45), n.at(u, .95, -3.3)], .03, 6)
            for t in (.02, .5, .98):
                q = n.at(u, 0, -.45-2.85*t)
                bajo.near.post(('Metal', 'a9adad'), q[:2], q[:2], floor+y*(1-t), floor+y*(1-t)+.95, .025, .025, 5)
    for u0, u1 in ((4, 11.5), (12, 19.7), (27.3, 33.7), (41.3, 50)):
        jardinera(bajo, n, u0, u1, -3.25, -.5, .55)
    for i in range(7):
        u0 = 3+i*6.9
        jardinera(bajo, e, u0, u0+5.2, -1.55, -.6, max(.3, cota(e, u0, -.6)+.35, cota(e, u0+5.2, -.6)+.35))
    # Podium curtain wall, its slits and the white crossing bars.
    b = Bloque(ref, 'Podio Ocean Plaza', K, P, azul, [A, B, C, D], floor, roof=('Concrete', '8f8c86'), soffit=('Concrete', '77746e'))
    lineas = [11.85, 14.9, 17.8, 20.65, 23.6, 26.5]
    cortes = [K, *lineas, 27.7]
    for a, c, trazo, verde, tintes in ((A, B, None, None, ()), (B, C, (37.5, 39.3, 44, 42.2), (41, 99), azules), (C, D, (17.6, 19.4, 13.8, 12), (0, 12.5), azules),
                                       (D, A, (23, 24.8, 19, 17.2), None, ('3a4650', '2c3842', '46545e'))):
        f = frente(b, a, c)
        W = f.width
        if trazo is None:
            # Only the last metres beside the avenue show: the glass turns the corner.
            f.wall(('Concrete', 'b9b7b0'), 0, W-7, K, P)
            f.quad(azul, W-7, W, K, 27.7)
            f.quad(blanco, W-7, W, 27.7, P)
            for y in lineas:
                f.quad(negro, W-7, W, y-.2, y+.2, .1, b.mid)
                for e in (-.27, .2):
                    f.box(blanco, W-7, W, y+e, y+e+.07, 0, .14, b.mid)
            for i in range(5):
                f.quad(ALUMINIO, W-7+i*1.55, W-6.96+i*1.55, K, 27.7, .115, b.near)
            continue
        tono = ('Glass', '36434d') if f.n[0] < -.8 else azul
        f.quad(tono, 0, W, K, 27.7)
        f.box(blanco, 0, W, 27.7, P, 0, .12)
        if verde:
            x0, x1, x2, x3 = trazo
            f.shape(teal, [(0, K), (0, 27.7), (x3+.2, 27.7), (x0+.2, K)] if not verde[0] else [(x1-.2, K), (x2-.2, 27.7), (W, 27.7), (W, K)], .05, b.core)
        for y in lineas:
            f.quad(negro, 0, W, y-.2, y+.2, .1, b.mid)
            for e in (-.27, .2):
                f.box(blanco, 0, W, y+e, y+e+.07, 0, .14, b.mid)
        n = round(W/1.55)
        for lo, hi in zip(cortes, cortes[1:]):
            m = (lo+hi)/2
            f.box(blanco, 0, W, m-.03, m+.03, 0, .09, b.near)
            for i in range(n):
                if tintes and scene.rng.random() < .3:
                    u = (i+.5)*W/n
                    t = scene.rng.choice(teales if verde and abs(u-(W if verde[0] else 0)) < abs(trazo[0]+(trazo[3]-trazo[0])*(m-K)/18.2-(W if verde[0] else 0)) else tintes)
                    a0 = scene.rng.random() < .5
                    f.quad(('Glass', t), i*W/n+.04, (i+1)*W/n-.04, *((lo+.25, m-.04) if a0 else (m+.04, hi-.28)), .075, b.near)
        for i in range(1, n):
            f.quad(ALUMINIO, i*W/n-.02, i*W/n+.02, K, 27.7, .115, b.near)
        for i in range(1, round(W/2.6)):
            f.quad(('Metal', 'b4b8b8'), i*2.6-.012, i*2.6+.012, 27.75, P-.05, .135, b.near)
        f.quad(('Metal', 'b4b8b8'), 0, W, 29.8, 29.83, .15, b.near)
        x0, x1, x2, x3 = trazo
        f.shape(blanco, [(x0, K), (x3, 27.7), (x2, 27.7), (x1, K)], .17, b.core)
    b.wall = blanco
    b.finish(.6, blanco, False, 0)
    # Shaft: measured glass lines, 0.8 m behind the shades.
    E1, W1 = (-306.5, -774.4), (-337.2, -767.9)
    norte = suave([E1, (-314.5, -774.3), (-322, -773.3), (-329.8, -770.9), W1])
    oeste = suave([(-336.3, -766.3), (-335.6, -763.2), (-334.2, -759.2), (-331.7, -755.7)], 2)
    este_ = suave([(-276, -754), (-276.6, -760), (-277.6, -765.6)], 3)
    hueco = suave([(-278.9, -769.1), (-286, -766.5), (-293, -765.4), (-299.5, -766.1), (-303.9, -768.2)], 3)
    S, T, H = P, 110.6, 3.69
    ring = [*norte, *oeste, (-331, -755), (-276, -745.6), *este_, (-276.2, -766.4), (-276, -768.6), (-278, -769.2), *hueco, (-304.2, -770.4), (-306.4, -770.4)]
    b = Bloque(ref, 'Torre Ocean Plaza', S, T, azul, ring, floor, roof=('Concrete', 'a19f99'))
    plisos = [104.6-k*H for k in range(20)]
    def linea(f, puntos):
        return sorted([((x-f.p[0])*f.a[0]+(z-f.p[1])*f.a[1], (x-f.p[0])*f.n[0]+(z-f.p[1])*f.n[1]) for x, z in puntos])
    def frente2(a, c):
        """Free front whose outside is to the right of the walk from a to c, seen from above."""
        f = Front(b.core, b.near, a, c, floor)
        m = b.shape.centroid
        x, z, _ = f.at(f.width/2, 0)
        return f if (x-m.x)*f.n[0]+(z-m.y)*f.n[1] > 0 else Front(b.core, b.near, c, a, floor)
    def muro_curvo(f, line, color, tintes, paso):
        """Curtain wall along a curve with floor lines, mullions and a few lighter panes."""
        cinta(b.core, f, color, line, S, T)
        fuera = paralela(line, .035)
        largo = [0]
        for (a, d), (c, e) in zip(fuera, fuera[1:]):
            largo.append(largo[-1]+hypot(c-a, e-d))
        def en(t):
            i = max(k for k in range(len(largo)-1) if largo[k] <= t+1e-9)
            k = (t-largo[i])/(largo[i+1]-largo[i])
            return tuple(a+(c-a)*k for a, c in zip(fuera[i], fuera[i+1]))
        n = round(largo[-1]/paso)
        for i in range(1, n):
            (a, d), (c, e) = en(largo[-1]*i/n-.025), en(largo[-1]*i/n+.025)
            cinta(b.near, f, ('Metal', '7f9199'), [(a, d+.03), (c, e+.03)], S, T-.1)
        for y in plisos:
            for i in range(n):
                if scene.rng.random() < .3:
                    cinta(b.near, f, ('Glass', scene.rng.choice(tintes)), [en(largo[-1]*i/n+.05), en(largo[-1]*(i+1)/n-.05)], y-2.6, y-.35)
    for i, e in enumerate(b.edges):
        b.done.add(i)
    sombras = []
    for puntos, margen in ((norte, 2), (oeste, .3), (este_, .6)):
        f = frente2(puntos[0], puntos[-1])
        line = linea(f, puntos)
        muro_curvo(f, line, azul, azules, 1.5)
        corta = [q for q in line if line[0][0]+margen < q[0] < line[-1][0]-margen*.15]
        gruesa = [corta[0], *corta[2:-1:2], corta[-1]] if len(corta) > 5 else corta
        for y in plisos:
            if y > S+1:
                faja(b.mid, f, arena, paralela(corta, .8), y-.38, y, .78)
                cinta(b.core, f, arena, paralela(gruesa, .07), y-.38, y)
                cinta(b.mid, f, ('Glass', '16304d'), paralela(line, .05), y-.95, y-.45)
        sombras.append((f, line))
    # White crown over the north-west front, blank where the sign stands.
    f, line = sombras[0]
    corona = [(line[0][0]-.3, line[0][1]-4), (line[0][0]-.3, line[0][1]+.9), *paralela(line, .95)[1:-1], (line[-1][0]+.3, line[-1][1]+.9), (line[-1][0]+.3, line[-1][1]-2)]
    faja(b.core, f, blanco, corona, 106.6, T+.5, .3)
    for i in range(1, 12):
        k = i*(len(line)-1)/12
        j = int(k)
        u, d = [a+(c-a)*(k-j) for a, c in zip(paralela(line, .97)[j], paralela(line, .97)[j+1])]
        f.quad(('Metal', 'b4b8b8'), u-.015, u+.015, 106.65, T+.45, d+.03, b.near)
    f, line = sombras[2]
    faja(b.core, f, blanco, paralela(line, .5), 107.6, T+.5, .45)
    # Green concave wall with paired white lines, no shades.
    f = frente2(hueco[0], hueco[-1])
    line = linea(f, hueco)
    muro_curvo(f, line, teal, teales, 1.6)
    for y in plisos:
        for e in (0, -.75):
            cinta(b.mid, f, ('Metal', 'b9c9c8'), paralela(line, .09), y+e-.05, y+e+.03)
    cinta(b.mid, f, blanco, paralela(line, .1), T-.5, T)
    # Prow and its piers, the blue return, the strip by the west front and the green east wall.
    for a, c, color, tintes in (((-276.2, -766.4), (-276, -768.6), blanco, ()), ((-276, -768.6), (-278, -769.2), teal, teales), ((-278, -769.2), hueco[0], blanco, ()),
                                (este_[-1], (-276.2, -766.4), blanco, ()), ((-306.4, -770.4), E1, azul, azules), (hueco[-1], (-304.2, -770.4), blanco, ()),
                                ((-304.2, -770.4), (-306.4, -770.4), blanco, ()), (W1, oeste[0], blanco, ()), ((-276, -745.6), este_[0], teal, teales), (oeste[-1], (-331, -755), blanco, ())):
        f = frente2(a, c)
        f.quad(color, 0, f.width, S, T)
        if tintes and f.width > 1:
            for y in plisos:
                f.quad(('Metal', 'b9c9c8'), 0, f.width, y-.08, y, .03, b.mid)
                f.quad(('Metal', 'b9c9c8'), 0, f.width, y-.85, y-.78, .03, b.mid)
            n = max(2, round(f.width/1.5))
            for i in range(1, n):
                f.quad(ALUMINIO, i*f.width/n-.025, i*f.width/n+.025, S, T, .045, b.near)
    prisma(b.core, blanco, [(-306.3, -770.6), (-303.9, -771), (-303.5, -768.3), (-305.9, -767.9)], floor+S, floor+T+.5)
    for a, c in (((-276.1, -766.3), (-275.5, -767.1)), ((-278.6, -769.6), (-277.8, -769.2))):
        prisma(b.mid, blanco, [(a[0], a[1]), (c[0], a[1]), (c[0], c[1]), (a[0], c[1])], floor+S, floor+T+.3)
    # South: not photographed. The glass of the strip beside it goes on with the same floor lines.
    f = frente2((-331, -755), (-276, -745.6))
    f.quad(teal, 0, f.width, S, T)
    for y in plisos:
        f.quad(('Metal', 'b9c9c8'), 0, f.width, y-.08, y, .05, b.mid)
        f.quad(('Metal', 'b9c9c8'), 0, f.width, y-.85, y-.78, .05, b.mid)
    n = round(f.width/1.5)
    for i in range(1, n):
        f.quad(ALUMINIO, i*f.width/n-.025, i*f.width/n+.025, S, T, .07, b.near)
    b._top(b.roof, b.shape, floor+T)


TORRES = dict(banesco=banesco, balboa=balboa, pacific=pacific, vista=vista, este=este)
for modelar in TORRES.values():
    modelar()
scene.build('five high-rises', limit=150000, far_limit=8000)
