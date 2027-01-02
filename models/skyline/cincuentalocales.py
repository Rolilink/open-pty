# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Locales de Calle 50.

Mapped in OpenStreetMap: eight outlines and the storey tags of w383673782 (2)
and w383673785 (8). Measured by sight lines from open Mapillary captures, give
or take 10 %: the heights of w383673787 (24 m), w383699146 (29 m), w336197246
(20.5 m) and w383673786 (14 m). Estimated: bay widths, depths and
colours. Walls and roofs that no capture shows are left plain. Signs are blank.
"""
from math import cos, dist, hypot, pi, radians, sin
from pathlib import Path
import sys

from shapely import Point, Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, polygons
from street_fronts import Front

scene = Scene(__file__, 1604)
BLANCO, ACERO, NEGRO = ('Concrete', 'e6e5df'), ('Metal', 'a4aaac'), ('Metal', '26292b')
HUECO, VIDRIO = ('Concrete', '1f2426'), ('Glass', '56676c')
LOSA, GRAVA = ('Concrete', 'd0d0ca'), ('Concrete', '8f8d86')
HOJA = ('44692d', '365a28', '567c36')


def ring(points):
    """Plan points in the order whose walls look outward."""
    return list(orient(Polygon(points), 1).exterior.coords)[:-1]


def tramos(line, closed=True):
    return list(zip(line, line[1:]+line[:1])) if closed else list(zip(line, line[1:]))


def fuera(line, d, closed=True):
    """The same line moved outward, mitred at every corner."""
    if not d:
        return list(line)
    normals = [((q[1]-p[1])/dist(p, q), -(q[0]-p[0])/dist(p, q)) for p, q in tramos(line, closed)]
    moved = []
    for i, p in enumerate(line):
        m = normals[i-1] if closed or i else normals[0]
        n = normals[i] if i < len(normals) else normals[-1]
        k = d/max(.3, 1+m[0]*n[0]+m[1]*n[1])
        moved.append((p[0]+(m[0]+n[0])*k, p[1]+(m[1]+n[1])*k))
    return moved


def arco(line, a, b):
    """Open stretch of a closed line, from the corner nearest a to the one nearest b."""
    i, j = (min(range(len(line)), key=lambda k: dist(line[k], p)) for p in (a, b))
    return line[i:j+1] if j > i else line[i:]+line[:j+1]


def sin_cara(line, azimut):
    """Open line round an outline that leaves out its widest side to one bearing."""
    n = sin(radians(azimut)), -cos(radians(azimut))
    def ancho(k):
        p, q = line[k-1], line[k]
        d = dist(p, q)
        return d if ((q[1]-p[1])*n[0]-(q[0]-p[0])*n[1])/d > .9 else 0
    k = max(range(len(line)), key=ancho)
    return line[k:]+line[:k]


def redondo(points, radios, n=4):
    """Outline with rounded corners. radios maps a corner index to its tangent length."""
    line = []
    for i, p in enumerate(points):
        t = radios.get(i)
        if not t:
            line.append(tuple(p))
            continue
        a, b = points[i-1], points[(i+1) % len(points)]
        s, e = [[p[k]+(c[k]-p[k])*t/dist(c, p) for k in (0, 1)] for c in (a, b)]
        line += [tuple(s[k]*(1-v)**2+2*p[k]*v*(1-v)+e[k]*v*v for k in (0, 1)) for v in (j/n for j in range(n+1))]
    return ring(line)


def zona(f, *points):
    """Plan points from (u, d) pairs on a front."""
    return [f.at(u, 0, d)[:2] for u, d in points]


class Edificio:
    """Parts and shared floor of one mapped outline."""
    def __init__(self, ref, name):
        self.ref, self.points = ref, [tuple(p) for p in scene.data[ref]['points'][:-1]]
        heights = [scene.walk_y(*p) for p in self.points]
        self.floor = (min(heights)+max(heights))/2
        self.base = min(heights)-.5-self.floor
        self.core = scene.part('Edificios', f'{name} · {ref}')
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near Detalle {name} · {ref}')
        scene.counts['edificios'] += 1

    def cara(self, bearing, points=None):
        """Widest edge that looks to a compass bearing. u runs left to right from the street."""
        n = sin(radians(bearing)), -cos(radians(bearing))
        found = [self.frente(p, q) for p, q in tramos(ring(points or self.points))]
        return max((f for f in found if f.n[0]*n[0]+f.n[1]*n[1] > .9), key=lambda f: f.width)

    def frente(self, p, q):
        return Front(self.core, self.near, p, q, self.floor)

    def muro(self, color, line, y0, y1, part=None, closed=True):
        for p, q in tramos(line, closed):
            (part or self.core).face(color, *[(*t, self.floor+y) for t, y in ((p, y0), (q, y0), (q, y1), (p, y1))])

    def tapa(self, color, shape, y, part=None, down=False):
        for poly in polygons(shape.simplify(.002)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                turn = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                if abs(turn) < 1e-4:
                    continue
                if (turn < 0) != down:
                    q, r = r, q
                (part or self.core).face(color, *[(*t, self.floor+y) for t in (p, q, r)])

    def faja(self, color, line, y0, y1, out, back=0, part=None, closed=True):
        """Band that projects from a wall, with its top, underside and ends."""
        part = part or self.mid
        a, b = fuera(line, back, closed), fuera(line, out, closed)
        lo, hi = self.floor+y0, self.floor+y1
        for (i, j), (p, q) in zip(tramos(a, closed), tramos(b, closed)):
            part.face(color, (*p, lo), (*q, lo), (*q, hi), (*p, hi))
            part.face(color, (*p, hi), (*q, hi), (*j, hi), (*i, hi))
            part.face(color, (*i, lo), (*j, lo), (*q, lo), (*p, lo))
        if not closed:
            part.face(color, (*a[0], lo), (*b[0], lo), (*b[0], hi), (*a[0], hi))
            part.face(color, (*b[-1], lo), (*a[-1], lo), (*a[-1], hi), (*b[-1], hi))

    def linea(self, color, line, y0, y1, out=.07, part=None, closed=True):
        """Flat strip just in front of a wall."""
        self.muro(color, fuera(line, out, closed), y0, y1, part or self.mid, closed)

    def montantes(self, color, line, y0, y1, paso=1.5, w=.07, out=.1, part=None, closed=True):
        """Upright mullions, each a tall fin with a face and two sides."""
        for p, q in tramos(line, closed):
            d = dist(p, q)
            n = max(1, round(d/paso))
            e, o = ((q[0]-p[0])/d, (q[1]-p[1])/d), ((q[1]-p[1])/d, -(q[0]-p[0])/d)
            for i in range(n):
                c = [(p[0]+e[0]*(d*i/n+s)+o[0]*t, p[1]+e[1]*(d*i/n+s)+o[1]*t)
                     for s, t in ((-w/2, .01), (-w/2, out), (w/2, out), (w/2, .01))]
                for a, b in zip(c, c[1:]):
                    (part or self.near).face(color, *[(*t, self.floor+y) for t, y in
                                                      ((a, y0), (b, y0), (b, y1), (a, y1))])

    def reflejos(self, tonos, line, niveles, paso=1.5, closed=True, out=.03):
        """Sky and cloud reflections in the panes, darkest tone first."""
        for p, q in tramos(fuera(line, out, closed), closed):
            for y0, y1 in niveles:
                self.nubes(tonos, p, q, y0, y1, max(1, round(dist(p, q)/paso)))

    def nubes(self, tonos, p, q, y0, y1, n):
        """One row of panes toned by a slow wave, so that neighbours and storeys belong together."""
        def tono(i):
            k = (i+.5)/n
            x, z, y = p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k, (y0+y1)/2
            v = sin(.13*x+.06*z+.055*y)+.7*sin(.21*z-.11*x-.10*y+2)+.45*sin(.3*y+.35*(x+z))+scene.rng.gauss(0, .22)
            j = int((v/4+.5)*(len(tonos)+1))
            j = max(0, min(len(tonos), j))
            return None if j == len(tonos)//2 else tonos[j-(j > len(tonos)//2)]
        fila, i = [tono(i) for i in range(n)], 0
        while i < n:
            j = i
            while j < n and fila[j] == fila[i]:
                j += 1
            if fila[i]:
                a, b = [(p[0]+(q[0]-p[0])*v, p[1]+(q[1]-p[1])*v) for v in (i/n, j/n)]
                self.near.face(('Glass', fila[i]), *[(*t, self.floor+y) for t, y in
                               ((a, y0), (b, y0), (b, y1), (a, y1))])
            i = j

    def prisma(self, color, points, y0, y1, part=None):
        line = ring(points)
        (part or self.core).solid(color, [(*p, self.floor+y0) for p in line], [(*p, self.floor+y1) for p in line])

    def techo(self, line, y, high=1.1, color=LOSA, roof=GRAVA, equipos=3, hueco=None):
        """Roof slab, a parapet with an inner face, and plant on plinths."""
        shape = Polygon(line)
        if hueco:
            shape = shape.difference(hueco)
        self.tapa(roof, shape, y)
        inner = fuera(line, -.3)
        self.muro(color, line, y, y+high)
        for (i, j), (p, q) in zip(tramos(inner), tramos(line)):
            self.core.face(color, *[(*t, self.floor+y+high) for t in (p, q, j, i)])
            self.near.face(color, *[(*t, self.floor+h) for t, h in ((j, y), (i, y), (i, y+high), (j, y+high))])
        spot = shape.buffer(-2.3)
        if spot.is_empty:
            return
        west, north, east, south = spot.bounds
        a = [(v-u)/dist(*line[:2]) for u, v in zip(*line[:2])]
        for _ in range(equipos*15):
            p = scene.rng.uniform(west, east), scene.rng.uniform(north, south)
            if equipos and spot.contains(Point(p)):
                equipos -= 1
                self.near.bar(LOSA, p, a, 2.6, 1.8, self.floor+y, self.floor+y+.2)
                self.near.bar(('Metal', 'c3c5c0'), p, a, 2.2, 1.5, self.floor+y+.2, self.floor+y+1.5)
                self.near.bar(('Metal', '565c5e'), p, a, 1.5, 1.1, self.floor+y+1.5, self.floor+y+1.62)


def perfil(part, f, color, points, d0, d1):
    """Extruded upright shape from (u, y) points, clockwise from the street."""
    part.face(color, *[f.at(u, y, d1) for u, y in points])
    for (a, b), (c, d) in zip(points, points[1:]+points[:1]):
        part.face(color, f.at(a, b, d1), f.at(a, b, d0), f.at(c, d, d0), f.at(c, d, d1))


def ramas(part, p, y, rx, ry, n, size=(.5, .95)):
    """Loose foliage cards in an ellipsoid."""
    for _ in range(n):
        a, v = scene.rng.uniform(0, 2*pi), scene.rng.uniform(-.8, 1)
        r, s, yaw = scene.rng.uniform(.3, 1), scene.rng.uniform(*size)/2, scene.rng.uniform(0, pi)
        x, z, h = p[0]+cos(a)*rx*r, p[1]+sin(a)*rx*r, y+v*ry*r
        part.face(('Foliage', scene.rng.choice(HOJA), 'leaf'),
                  *[(x+i*cos(yaw)*s, z+i*sin(yaw)*s, h+j*s) for i, j in ((1, -1), (-1, -1), (-1, 1), (1, 1))],
                  uv=[(2*s, 0), (0, 0), (0, 2*s), (2*s, 2*s)])


def jardinera(t, f, u0, u1, d0, d1, high, color, planta=.9):
    """Planter wall with shrubs. Its top follows the floor and its foot the ground."""
    f.box(color, u0, u1, t.base, high, d0, d1, t.mid, True)
    f.box(('Foliage', '2a4520'), u0+.15, u1-.15, high, high+planta*.4, d0+.15, d1-.15, t.mid, True)
    n = max(1, round((u1-u0)/1.1))
    for i in range(n):
        ramas(t.near, f.at(u0+(i+.5)*(u1-u0)/n, 0, (d0+d1)/2)[:2], t.floor+high+planta*.5, .55, planta*.55, 10)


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


def vitrina(t, f, u0, u1, y0, y1, d, glass, bays, frame=NEGRO, filas=(.5,)):
    """Glazed wall with upright and level frame members in front of it."""
    f.quad(glass, u0, u1, y0, y1, d)
    for i in range(bays+1):
        u = min(u1-.09, max(u0, u0+(u1-u0)*i/bays-.045))
        f.box(frame, u, u+.09, y0, y1, d, d+.11, t.near)
    for k in (0, *filas, 1):
        y = min(y1-.09, y0+(y1-y0)*k)
        f.box(frame, u0, u1, y, y+.09, d+.01, d+.09, t.near)


# ---------------------------------------------------------------------------
def frente_de(t, a, b):
    """Front between the two outline corners nearest to a and b."""
    line = arco(ring(t.points), a, b)
    return t.frente(line[0], line[-1])


def atras(t, f, d):
    """Mapped outline cut back d metres from a front, so its side walls stay on the map."""
    lado = Polygon(zona(f, (-60, -d), (60+f.width, -d), (60+f.width, -200), (-60, -200)))
    return ring(polygons(Polygon(t.points).intersection(lado))[0].exterior.coords[:-1])


def cintas(t, f, filas, u0, u1, alto=1.5, glass=VIDRIO, paso=1.6, sill=LOSA):
    """Ribbon windows set into a plain wall that is already there."""
    for y in filas:
        f.quad(glass, u0, u1, y, y+alto, .03, t.mid)
        f.box(sill, u0-.1, u1+.1, y-.14, y, 0, .16, t.mid, True)
        f.box(sill, u0-.1, u1+.1, y+alto, y+alto+.1, 0, .12, t.near)
        for k in range(max(1, round((u1-u0)/paso))+1):
            u = u0+(u1-u0-.05)*k/max(1, round((u1-u0)/paso))
            f.box(ACERO, u, u+.05, y, y+alto, .03, .09, t.near)


def ventanas(t, f, filas, sitios, ancho=1.2, alto=1.3, glass=VIDRIO):
    """Separate windows with a sill and a middle bar."""
    for y in filas:
        for u in sitios:
            f.quad(glass, u, u+ancho, y, y+alto, .03, t.mid)
            f.box(LOSA, u-.1, u+ancho+.1, y-.12, y, 0, .14, t.near, True)
            for a in (u, u+ancho/2-.025, u+ancho-.05):
                f.box(ACERO, a, a+.05, y, y+alto, .03, .08, t.near)


def embajador(ref='w383673787'):
    """Green glass offices in two bays beside a dark lift shaft that carries a hood."""
    t = Edificio(ref, 'Edificio del ascensor oscuro')
    GRIS, CLARO = ('Concrete', '8f9597'), ('Concrete', 'b6babb')
    VERDE, TONOS = ('Glass', '0f6b4d'), ('0c4a3b', '0d5a45', '118058', '159a69')
    SOMBRA = ('0a2420', '0c2c27', '103a33', '155448')
    # The two lower floors mirror the street and read much darker than the bays above.
    alto, piso = 24, 3.3
    s, e, o, n = [t.cara(b) for b in (151, 60, 240, 331)]
    W, E = s.width, e.width
    cuerpo = atras(t, s, 1.4)
    e, o, n = [t.cara(b, cuerpo) for b in (60, 240, 331)]
    t.muro(GRIS, cuerpo, 4.1, alto)
    t.techo(cuerpo, alto, 1, GRIS, GRAVA, 0)
    bajo = atras(t, s, 3.4)
    t.muro(('Concrete', '6f7476'), bajo, t.base, 4.1)
    t.tapa(GRIS, Polygon(cuerpo), 4.1, down=True)
    # Calle 50 front: the left bay stands on a wider two-storey box.
    def bahia(a, b, y0, y1, d):
        s.box(VERDE, a, b, y0, y1, -1.4, d)
        m = round((b-a)/1.25)
        y = y0
        while y < y1-.5:
            t.nubes(SOMBRA if y < 13 else TONOS, s.at(b, 0, d+.02)[:2], s.at(a, 0, d+.02)[:2], y+.08, min(y1, y+piso)-.34, m)
            s.quad(('Glass', '174a3a'), a, b, min(y1, y+piso)-.34, min(y1, y+piso)-.06, d+.03, t.mid)
            s.box(('Metal', '5d6768'), a, b, min(y1, y+piso)-.1, min(y1, y+piso), d, d+.12, t.mid)
            y += piso
        for k in range(m+1):
            u = a+(b-a-.05)*k/m
            s.box(('Metal', '4c5b58'), u, u+.05, y0, y1, d, d+.08, t.near)
    bahia(2.8, 10.2, 10.9, alto-.1, -.5)
    bahia(13.5, 22.6, 7.6, alto-.1, -.5)
    s.box(GRIS, 0, 10.2, 4.1, 10.9, -1.4, 0, back=True)
    for a, b, y in ((2.8, 8, 4.9), (4.9, 8, 8.1)):
        s.quad(VERDE, a, b, y, y+2.2, .03, t.core)
        t.nubes(SOMBRA, s.at(b, 0, .045)[:2], s.at(a, 0, .045)[:2], y, y+2.2, round((b-a)/1.1))
        for k in range(round((b-a)/1.1)+1):
            u = a+(b-a-.05)*k/round((b-a)/1.1)
            s.box(('Metal', '4c5b58'), u, u+.05, y, y+2.2, .03, .12, t.near)
    s.box(CLARO, 0, 10.2, 7.25, 7.6, 0, .25, t.mid, True)
    s.box(CLARO, 0, 10.2, 10.9, 11.25, -1.3, .25, t.mid, True)
    for y in (4.9, 8.1):
        s.box(('Concrete', 'c6c9c8'), 8.5, 9.8, y, y+2, 0, .12, t.near)
    s.box(HUECO, 13.5, 22.6, 4.1, 7.6, -1.4, -1)
    vitrina(t, s, 15.6, 22.6, 5.2, 7.5, -.95, ('Glass', '24584a'), 5, NEGRO, ())
    for k in range(8):
        s.box(CLARO, 13.7, 15.3, 5+k*.3, 5.14+k*.3, -.95, -.75, t.near)
    # Lift shaft in dark glass, a green line at each floor, and the hood above the roof.
    s.box(('Glass', '30383c'), 10.5, 13.2, 0, 26.5, -1.4, .7, back=True)
    for k in range(7):
        y = 4.1+piso*k
        s.box(('Glass', '35a47d'), 10.45, 13.25, y, y+.55, .1, .76, t.mid, True)
        s.box(('Metal', '565f62'), 10.45, 13.25, y+1.9, y+1.96, .1, .76, t.near)
    for u in (10.5, 11.35, 12.25, 13.12):
        s.box(('Metal', '565f62'), u, u+.08, 0, 26.5, .7, .78, t.near)
    c = s.at(11.85, 0, -1.2)
    octo = ring([(c[0]+3.3*cos(pi*(k+.5)/4), c[1]+3.3*sin(pi*(k+.5)/4)) for k in range(8)])
    t.core.solid(('Metal', '45484a'), [(*p, t.floor+26.4) for p in octo], [(*p, t.floor+31) for p in octo])
    for y in (26.4, 27.9, 29.4, 30.85):
        t.faja(('Metal', '33373a'), octo, y, y+.15, .08, 0, t.near)
    # Grey frame with a flared left edge, carried above the roof as an open portal.
    perfil(t.core, s, CLARO, [(.9, 11.2), (1.5, 14), (2.1, 18), (2.2, 24.8), (2.85, 24.8), (2.8, 18), (2.3, 14), (1.9, 11.2)], -1.3, .1)
    s.box(CLARO, 2.2, 10.5, 24.1, 24.8, -1.3, .1, back=True)
    perfil(t.core, s, CLARO, [(23.6, 4.1), (23.1, 9), (22.7, 15), (22.7, 27.2), (23.5, 27.2), (23.5, 15), (23.9, 9), (24.4, 4.1)], -1.4, .1)
    s.box(CLARO, 13.5, 23.5, 26.6, 27.2, -.9, .1, back=True)
    s.box(CLARO, 13.2, 13.7, 24, 26.6, -.9, .1, back=True)
    # Street level: a deep porch with piers, a white sign band and two shop fronts.
    for u in (.3, 7, 14.2, 20.4, W-.9):
        s.box(('Concrete', 'a5a9a9'), u, u+.6, t.base, 4.1, -2, -1.4, t.mid)
    vitrina(t, s, 1.2, 9.6, .05, 3.3, -3.34, ('Glass', 'a08a75'), 6, NEGRO, (.75,))
    vitrina(t, s, 14.6, W-.8, .05, 3.3, -3.34, ('Glass', '59625f'), 8, ACERO, (.75,))
    s.box(('Metal', 'eceeec'), 14.6, W+.1, 3.5, 4.6, -1.2, .3, t.core, True)
    s.box(VERDE, 24.6, W+.02, 5.2, 10.6, -1.4, -.1, t.core, True)
    for k in range(4):
        s.box(('Metal', '4c5b58'), 24.6, W, 5.2+1.8*k-.05, 5.2+1.8*k, -.1, -.02, t.near)
    for k in range(4):
        s.box(('Metal', 'c9cdcb'), 14.6, W+.1, 3.65+k*.25, 3.69+k*.25, .3, .33, t.near)
    s.panel(('Metal', 'b3262b'), 11.6, 13.9, 3.6, 4.6, .8, .12)
    # Side street: ribbon windows in concrete, green glass in the middle, a rail on the roof.
    for k in range(5):
        y = 5+piso*k
        e.box(CLARO, 0, E-1.4, y-.5, y-.2, 0, .22, t.mid, True)
        for a, b in ((2, 11.4), (13.6, 21.4)):
            e.quad(VERDE, a, b, y, y+2.35, .03, t.core if a < 5 else t.mid)
            t.nubes(TONOS, e.at(b, 0, .045)[:2], e.at(a, 0, .045)[:2], y, y+2.35, 7)
            e.box(('Metal', '4c5b58'), a, b, y+1.55, y+1.6, .03, .1, t.near)
            for i in range(8):
                u = a+(b-a-.06)*i/7
                e.box(('Metal', '4c5b58'), u, u+.06, y, y+2.35, .03, .12, t.near)
    e.box(GRIS, 11.6, 13.4, 4.1, alto+1.6, 0, .5, t.core, True)
    for k in range(10):
        e.box(HUECO, 12, 13, 6+1.8*k, 6.9+1.8*k, .5, .52, t.near)
    e.panel(('Metal', 'a9c3cf'), 2, 7.2, 18.5, 20.4, .14, .1)
    e.box(CLARO, 9.5, E-1.4, 7.6, 8.1, 0, .9, t.core, True)
    e.panel(('Metal', 'd9d6cd'), 12, 20.5, 8.2, 9.7, .7, .08)
    for h in (1.5, 2):
        t.near.tube(ACERO, [e.at(.3, alto+h, -.2), e.at(E-1.6, alto+h, -.2)], .03, 4)
    for k in range(13):
        e.box(ACERO, .3+(E-2)*k/12, .35+(E-2)*k/12, alto+1, alto+2, -.23, -.17, t.near)
    vitrina(t, e, 2, 20, .1, 3.2, .05, ('Glass', '4b5654'), 10, ACERO, (.75,))


def caja_negra(ref='w383673786'):
    """Showroom under an overhanging black perforated box."""
    t = Edificio(ref, 'Sala de la caja negra')
    NEGRA, soffit, alto = ('Metal', '2a2d30'), 5.7, 14
    p = ring(t.points)
    frente = arco(p, (-552, -1049.2), (-575.3, -1040.7))
    resto = arco(p, (-575.3, -1040.7), (-552, -1049.2))
    t.muro(NEGRA, p, soffit, alto)
    t.techo(p, alto, .5, NEGRA, GRAVA, 0)
    dentro = fuera(frente, -1.9, False)
    bajo = ring([*resto, *dentro])
    t.muro(('Concrete', '33373a'), resto, t.base, soffit, closed=False)
    t.muro(('Glass', '3b3a37'), dentro, t.base, soffit, closed=False)
    for a, b in ((resto[-1], dentro[0]), (dentro[-1], resto[0])):
        for c, d in ((a, b), (b, a)):
            t.core.face(('Concrete', '33373a'), (*c, t.floor+t.base), (*d, t.floor+t.base), (*d, t.floor+soffit), (*c, t.floor+soffit))
    t.tapa(('Metal', '1d2022'), Polygon(p), soffit, down=True)
    # Perforated skin: panels that stand at two depths, with open joints between them.
    for i, (a, b) in enumerate(tramos(frente, False)):
        f = t.frente(a, b)
        m = max(1, round(f.width/2.1))
        for k in range(m):
            d = .22 if (k+i) % 3 else .36
            u, v = f.width*k/m+.02, f.width*(k+1)/m-.02
            f.box(('Metal', '2e3235' if k % 2 else '35393c'), u, v, soffit-.25, alto+.3, .02, d, t.mid, True)
            for j in range(1, 7):
                f.box(('Metal', '1a1c1e'), u, v, soffit+j*1.18, soffit+j*1.18+.04, d, d+.02, t.near)
            # Round lattice ornament, kept as a plain tone.
            if (k+2*i) % 3 == 1:
                y = 8.2+2.6*((k+i) % 2)
                disco = [(f.at((u+v)/2+.82*cos(-2*pi*q/20), y+.82*sin(-2*pi*q/20), d+.03)) for q in range(20)]
                t.near.face(('Metal', '4b5054'), *disco)
                for q in (-.5, -.25, 0, .25, .5):
                    f.box(('Metal', '2e3235'), (u+v)/2-.6, (u+v)/2+.6, y+q-.03, y+q+.03, d+.03, d+.05, t.near)
                    f.box(('Metal', '2e3235'), (u+v)/2+q-.03, (u+v)/2+q+.03, y-.6, y+.6, d+.05, d+.07, t.near)
    # Showroom glass, lit displays, steel columns and a dark plinth.
    for a, b in tramos(dentro, False):
        f = t.frente(a, b)
        m = max(1, round(f.width/1.5))
        t.nubes(('4a3d2c', '6b5232', '2c2f2f', '8a6b41'), f.at(f.width, 0, .02)[:2], f.at(0, 0, .02)[:2], .5, 2.6, m)
        for k in range(m+1):
            u = (f.width-.08)*k/m
            f.box(NEGRO, u, u+.08, t.base, soffit, .01, .14, t.near)
        for y in (.2, 2.7, 4.3):
            f.box(NEGRO, 0, f.width, y, y+.09, .01, .12, t.near)
        f.box(('Concrete', '303335'), 0, f.width, t.base, .2, .01, .3, t.mid, True)
        for k in range(m):
            f.box(('Metal', 'e9d9ae'), f.width*(k+.25)/m, f.width*(k+.75)/m, 4.7, 4.76, .2, .28, t.near)
    for a in frente[1:-1:2]+[frente[0], frente[-1]]:
        q = Polygon(p).buffer(-.6).exterior
        c = q.interpolate(q.project(Point(a)))
        t.mid.bar(NEGRO, (c.x, c.y), (1, 0), .4, .4, t.floor+t.base, t.floor+soffit)
    f = t.frente(*max(tramos(dentro, False), key=lambda q: dist(*q)))
    f.panel(('Metal', 'd9d9d5'), 1.2, min(5, f.width-.6), 2.9, 4.2, .2, .1)
    for a, b in tramos(resto, False):
        f = t.frente(a, b)
        for k in range(1, int(f.width/3)):
            f.box(('Metal', '1d2022'), k*3, k*3+.04, soffit, alto, 0, .03, t.near)
        for y in (soffit, 9.8):
            f.box(('Metal', '1d2022'), 0, f.width, y, y+.05, 0, .03, t.near)


def casa_blanca(ref='w383673781'):
    """White two-storey house: tiled roof, a balcony on the left and a gable on the right."""
    t = Edificio(ref, 'Casa blanca de las tejas')
    CAL, TEJA, AZUL = ('Concrete', 'e7e6e1'), ('Concrete', '6d5f57'), ('Metal', '26305f')
    s, e, o, n = [t.cara(b) for b in (166, 76, 256, 346)]
    W, D = s.width, e.width
    alero, cumbre = 6.5, 8.5
    cuerpo = atras(t, s, 1.5)
    t.muro(CAL, cuerpo, t.base, alero)
    s.box(CAL, 3.9, W, 3.4, alero, -1.5, .25, back=True)
    # Hipped tile roof with a ridge, and a small gable over the bay.
    R = lambda u, d, y: s.at(u, y, d)
    a, b = .45, W+.45
    faldon = [[R(-a, .45, alero), R(b, .45, alero), R(W/2, -3.2, cumbre)],
              [R(b, .45, alero), R(b, -D-.4, alero), R(W/2, 3.2-D, cumbre), R(W/2, -3.2, cumbre)],
              [R(b, -D-.4, alero), R(-a, -D-.4, alero), R(W/2, 3.2-D, cumbre)],
              [R(-a, -D-.4, alero), R(-a, .45, alero), R(W/2, -3.2, cumbre), R(W/2, 3.2-D, cumbre)]]
    for f in faldon:
        t.core.face(TEJA, *reversed(f))
    t.core.face(('Concrete', 'c9c7c0'), R(b, .45, alero-.02), R(b, -D-.4, alero-.02), R(-a, -D-.4, alero-.02), R(-a, .45, alero-.02))
    for k in range(1, 26):
        v = -D*k/26
        t.near.tube(('Concrete', '574b45'), [R(b-.05, v, alero+.05), R(W/2+.1, min(-3.3, max(3.3-D, v)), cumbre)], .05, 4)
        t.near.tube(('Concrete', '574b45'), [R(.05-a, v, alero+.05), R(W/2-.1, min(-3.3, max(3.3-D, v)), cumbre)], .05, 4)
    t.mid.tube(TEJA, [R(W/2, -3.2, cumbre+.05), R(W/2, 3.2-D, cumbre+.05)], .13, 5)
    perfil(t.core, s, CAL, [(3.75, alero-.3), (3.75, 7), (5.1, 8.7), (W+.15, 7.1), (W+.15, alero-.3)], -2.4, .3)
    for p, q in (((3.55, 6.85), (5.1, 8.8)), ((5.1, 8.8), (W+.3, 6.95))):
        t.core.face(TEJA, s.at(*p, -2.45), s.at(*q, -2.45), s.at(*q, .38), s.at(*p, .38))
        t.mid.tube(TEJA, [s.at(*p, .25), s.at(*q, .25)], .12, 5)
    # Balcony over a recessed porch: round posts and a blank sign in two colours.
    s.box(CAL, 0, W, 3.2, 3.42, -1.5, 0, back=True)
    s.box(CAL, 0, 3.9, 3.2, 3.42, 0, .3, t.core, True)
    for u0, u1, c in ((0, 2.35, 'eceae6'), (2.35, 4.3, '2b2c31')):
        s.box(('Metal', c), u0, u1, 3.42, 4.45, .28, .42, t.mid, True)
    s.box(CAL, 0, .12, 3.42, 4.4, -1.5, .28, t.mid, True)
    for u in (.16, 2.1, 3.72):
        c = s.at(u, 0, .12)[:2]
        t.mid.post(CAL, c, c, t.floor+3.42, t.floor+alero-.05, .1, .08, 8)
        t.near.post(CAL, c, c, t.floor+alero-.3, t.floor+alero-.05, .09, .17, 8)
    s.quad(('Glass', '4a5456'), .95, 1.95, 3.5, 5.75, -1.46, t.mid)
    for k in range(4):
        s.box(BLANCO, .95+.94*k/3, 1.01+.94*k/3, 3.5, 5.75, -1.46, -1.4, t.near)
    def arco_en(u, y, w, high, d, color, part):
        """Round-headed panel on the front."""
        pts = [(u, y), (u, y+high-w/2)]+[(u+w/2-w/2*cos(pi*k/8), y+high-w/2+w/2*sin(pi*k/8)) for k in range(1, 8)]+[(u+w, y+high-w/2), (u+w, y)]
        part.face(color, *[s.at(a, b, d) for a, b in pts])
    arco_en(2.55, 3.45, .9, 2.1, -1.46, ('Glass', '434b4d'), t.mid)
    # Two arched windows with grilles in the bay, a sill and a tiled eave on brackets.
    u0 = 4.5
    hoja = (W-.35-u0-.14)/2
    for u in (u0, u0+hoja+.14):
        arco_en(u, 4.3, hoja, 1.4, .28, ('Glass', '525c5d'), t.mid)
        for k in range(6):
            a = u+(hoja-.03)*k/5
            s.box(BLANCO, a, a+.03, 4.3, 5.05, .3, .36, t.near)
        for y in (4.3, 4.68, 5.02):
            s.box(BLANCO, u, u+hoja, y, y+.04, .3, .37, t.near)
    s.box(LOSA, u0-.15, W-.2, 4.1, 4.26, .25, .45, t.mid, True)
    t.mid.face(TEJA, s.at(4.1, 6.25, .27), s.at(W+.1, 6.25, .27), s.at(W+.1, 5.85, .95), s.at(4.1, 5.85, .95))
    t.mid.face(CAL, s.at(4.1, 5.8, .95), s.at(W+.1, 5.8, .95), s.at(W+.1, 6.2, .27), s.at(4.1, 6.2, .27))
    for u in (4.2, W-.1):
        t.near.tube(CAL, [s.at(u, 5.25, .26), s.at(u, 5.85, .85)], .05, 4)
    # Porch: its right edge flares under the balcony, and the stair climbs behind the wall.
    P = 3.05
    s.box(CAL, P, W, t.base, 3.2, -.2, 0, back=True)
    s.box(CAL, W-.2, W, t.base, 3.2, -1.5, -.2, back=True)
    s.box(CAL, 0, .16, t.base, 3.2, -1.5, 0, back=True)
    s.box(('Concrete', 'd4d2cb'), .16, P, t.base, .12, -1.5, 0)
    perfil(t.core, s, CAL, [(P, 2.2), (P-.1, 2.6), (P-.32, 2.9), (P-.65, 3.05), (P-.65, 3.2), (P, 3.2)], -.2, 0)
    perfil(t.core, s, CAL, [(.16, 2.5), (.16, 3.2), (.6, 3.2), (.6, 3.08), (.3, 2.85)], -.2, 0)
    for k in range(11):
        u, y = 2+.27*k, .4+.28*k
        s.box(('Concrete', 'c3c0b8'), u, u+.29, max(.12, y-.55), y, -1.48, -.2, t.mid, True)
    perfil(t.core, s, CAL, [(1.95, .1), (1.95, .28), (2.27, .48), (P, 1.3), (P, .1)], -.2, 0)
    # Dark blue panels in the porch and right of the niche, an orange awning.
    for u0, u1, y0, y1, d in ((.3, 1.3, .3, 2.5, -1.46), (1.42, 1.95, .14, 2.15, -1.46), (1.42, 1.95, 2.22, 2.5, -1.46), (4.55, 5.55, .6, 2.6, .04), (5.72, 6.12, .6, 2.6, .04)):
        s.quad(AZUL, u0, u1, y0, y1, d, t.mid)
        for a_, b_, c_, d_ in ((u0, u1, y0-.05, y0), (u0, u1, y1, y1+.05), (u0-.05, u0, y0, y1), (u1, u1+.05, y0, y1)):
            s.box(BLANCO, a_, b_, c_, d_, d-.02, d+.06, t.near)
    t.mid.face(('Metal', 'c65a33'), s.at(4.3, 3.2, .03), s.at(W, 3.2, .03), s.at(W, 2.75, .95), s.at(4.3, 2.75, .95))
    t.mid.face(('Metal', 'a84a2a'), s.at(4.3, 2.72, .95), s.at(W, 2.72, .95), s.at(W, 3.17, .03), s.at(4.3, 3.17, .03))
    arco_en(3.5, 1.35, .44, 1.05, .02, ('Concrete', 'bdbbb4'), t.mid)
    arco_en(3.54, 1.41, .36, .95, .03, ('Concrete', 'dad8d2'), t.near)
    s.box(CAL, 3.44, 4, 1.27, 1.35, 0, .09, t.near, True)
    # Two low curved steps in front of the porch, as in capture 1795088797640103.
    for k in range(2):
        r = 1.62-.3*k
        medio = [s.at(1.62+r*cos(pi*q/12), 0, .02+(1.1-.3*k)*sin(pi*q/12))[:2] for q in range(13)]
        t.prisma(('Concrete', 'd4d2cb'), medio, t.base, -.18+.16*k, t.mid)
    # Side street: only the upper windows and the awning by the corner are in a capture.
    O = o.width
    ventanas(t, o, (4.2,), (O-3.2, O-6.2), 1.1, 1.3, ('Glass', '59666a'))
    t.mid.face(('Metal', 'c65a33'), o.at(O-3.6, 3, .03), o.at(O-1.6, 3, .03), o.at(O-1.6, 2.6, .7), o.at(O-3.6, 2.6, .7))
    t.mid.face(('Metal', 'a84a2a'), o.at(O-3.6, 2.57, .7), o.at(O-1.6, 2.57, .7), o.at(O-1.6, 2.97, .03), o.at(O-3.6, 2.97, .03))


def restaurante(ref='w383673782'):
    """Restaurant with a dark porch, a white box set back above and brick bands on the side."""
    t = Edificio(ref, 'Restaurante del portico')
    LADRILLO, GRIS, NARANJA = ('Concrete', 'b0552f'), ('Concrete', '84888b'), ('Metal', 'd97a2e')
    n, o, e, s = [t.cara(b) for b in (348, 258, 78, 168)]
    W, D = n.width, o.width
    # The upper box stands back; the porch roof covers the front bay.
    caja = atras(t, n, 3.4)
    t.muro(BLANCO, caja, t.base, 8)
    t.techo(caja, 8, .5, BLANCO, GRAVA, 0)
    n.box(LADRILLO, .6, W-1.4, 4.6, 5.4, -3.4, -3.3, t.mid)
    n.panel(('Metal', 'd8dcdd'), 1.4, W-1.6, 5.8, 7.4, -3.34, .14)
    n.box(('Metal', '2c2f31'), -1.9, 7.4, 4, 4.6, -3.4, 1.5, back=True)
    for k in range(9):
        n.box(('Metal', '3d4143'), -1.8, 7.3, 3.9, 4, -3.3+k*.5, -3.2+k*.5, t.near)
    for u, d in ((-1.8, 1.1), (7.1, 1.1), (-1.8, -3.2)):
        n.box(('Metal', '2c2f31'), u, u+.24, t.base, 4, d, d+.24, t.mid, True)
    n.quad(('Glass', '3a3029'), .5, 7.4, .05, 4, -3.36)
    vitrina(t, n, .6, 7.3, .05, 3.7, -3.3, ('Glass', '57402b'), 7, NEGRO, (.7,))
    for k in range(11):
        c = n.at(.9+.6*k, 3.3, -1.4-.5*(k % 3))
        t.near.post(('Metal', 'e8b45a'), c[:2], c[:2], t.floor+3.15, t.floor+3.4, .09, .06, 6)
        t.near.tube(NEGRO, [(c[0], c[1], t.floor+3.4), (c[0], c[1], t.floor+4)], .015, 4)
    # Service block on the right: grey wall, dark glass and an orange panel.
    n.box(('Concrete', '4c4f52'), 7.4, W, t.base, 5, -3.4, 0)
    n.quad(NARANJA, 7.6, W-.2, 3.8, 4.8, .03, t.mid)
    n.quad(('Glass', '40352c'), 7.6, W-.2, 1.9, 3.7, .03, t.mid)
    for k in range(4):
        u = 7.6+(W-7.86)*k/3
        n.box(NEGRO, u, u+.06, 1.9, 3.7, .03, .1, t.near)
    for k in range(7):
        n.box(('Concrete', '5b5f62'), 7.6, W-.2, t.base+.1+.35*k, t.base+.38+.35*k, 0, .04, t.near) if t.base+.38+.35*k < 1.8 else None
    # Terracotta ramp, coloured panels on the terrace rail and a planted wall.
    t.mid.face(('Concrete', 'b4653f'), n.at(4.7, .03, .1), n.at(7.2, .03, .1), n.at(7.2, t.base+.52, 2.4), n.at(4.7, t.base+.52, 2.4))
    n.box(('Concrete', 'b9532f'), 0, 7.3, t.base, .04, -3.3, .1, t.mid)
    jardinera(t, n, -.2, 4.5, 1.35, 1.95, .25, ('Concrete', 'e2e1db'), .5)
    for k, c in enumerate(('d8b62f', '2f8f86', 'c4472e', '7b3f86', 'd97a2e', '4f9a45', 'c23a6e')):
        n.box(('Metal', c), .05+.63*k, .6+.63*k, .35, .95, 1.3, 1.36, t.mid, True)
    for h in (.28, 1.02):
        t.near.tube(NEGRO, [n.at(0, h, 1.33), n.at(4.5, h, 1.33)], .03, 4)
    # Long side toward the petrol station: white base with service doors, brick above.
    for u0, u1, d in ((3.5, 13, .12), (13, D, .05)):
        o.box(LADRILLO, u0+.2, u1-.1, 4.3, 7.2, 0, d, t.core, True)
        for k in range(1, int((u1-u0)/2.4)):
            o.box(('Concrete', '8f4526'), u0+k*2.4, u0+k*2.4+.05, 4.3, 7.2, d, d+.02, t.near)
        for k in range(1, 8):
            o.quad(('Concrete', '9f4c2a'), u0+.2, u1-.1, 4.3+k*.36, 4.33+k*.36, d+.015, t.near)
    o.box(GRIS, 3.4, D, 3.5, 4.3, 0, .14, t.mid, True)
    o.box(BLANCO, 3.4, D, 7.3, 8.5, 0, .16, t.mid, True)
    for u, w, c in ((7.4, 2.3, '5a5f66'), (11.6, 2.6, '3b6fa8'), (16, 2.3, '6f7478'), (21.6, 1.1, '5a5f66')):
        o.quad(('Metal', c), u, u+w, .05, 2.7, .03, t.mid)
        for k in range(8):
            o.box(('Metal', '474b50'), u, u+w, .2+.31*k, .23+.31*k, .03, .06, t.near)
        o.box(LOSA, u-.1, u+w+.1, 2.7, 2.82, 0, .12, t.near)
    for u in (6, 10.5, 15, 20):
        o.box(NEGRO, u, u+.3, 3, 3.16, 0, .25, t.near)


def ejecutivo(ref='w383673785'):
    """Eight-storey offices: two tall glass leaves that meet in a shallow fold, on stilts."""
    t = Edificio(ref, 'Edificio de las dos hojas')
    BRONCE, TAPIA, alto = ('Metal', '5d5449'), ('Concrete', 'b3a893'), 25
    p = ring(t.points)
    f = frente_de(t, (-514, -1031.5), (-505, -1038.8))
    F = f.width
    # Only the strip behind the two leaves is tall. The wing beside it is a low car park.
    franja = Polygon(zona(f, (-3, -1), (F+.05, -1), (F+.05, -60), (-3, -60)))
    hundido = ring(max(polygons(Polygon(p).intersection(franja)), key=lambda g: g.area).simplify(.08).exterior.coords[:-1])
    ala = ring(max(polygons(Polygon(p).difference(Polygon(hundido).buffer(.02, join_style='mitre'))), key=lambda g: g.area).simplify(.08).exterior.coords[:-1])
    t.muro(TAPIA, hundido, 4.2, alto)
    t.techo(hundido, alto, .9, TAPIA, GRAVA, 0)
    bajo = ring(Polygon(hundido).buffer(-1.6, join_style='mitre').exterior.coords[:-1])
    t.muro(('Glass', '3b4143'), bajo, t.base, 4.2)
    t.tapa(('Concrete', '8d8678'), Polygon(hundido), 4.2, down=True)
    for a, b in tramos(hundido):
        d = dist(a, b)
        for k in range(int(d/6)+1):
            v = (.5+(d-1)*k/max(1, int(d/6)))/d
            c = t.frente(a, b).at(d*v, 0, -.5)[:2]
            t.mid.post(('Concrete', '9b917f'), c, c, t.floor+t.base, t.floor+4.2, .32, .32, 8)
    t.muro(('Concrete', '25292a'), fuera(ala, -.9), t.base, 9.4)
    for k in range(3):
        y = 3.2*k
        t.faja(('Concrete', 'd8d5cc'), ala, y+2.9 if k < 2 else 8.9, y+3.9 if k < 2 else 10, 0, -.9, t.core)
        if k:
            t.linea(ACERO, fuera(ala, -.1, True), y+1, y+1.06, .05, t.near)
    t.techo(ala, 9.1, .9, ('Concrete', 'd8d5cc'), GRAVA, 0)
    for a, b in tramos(ala):
        g = t.frente(a, b)
        for k in range(int(g.width/5)+1):
            c = g.at(.4+(g.width-.8)*k/max(1, int(g.width/5)), 0, -.35)[:2]
            t.mid.bar(('Concrete', 'c9c6bd'), c, g.a, .4, .4, t.floor+t.base, t.floor+9)
    # The fold: each leaf is a tall glass panel in a thick bronze frame.
    filo, piso = 1.3, 2.6
    for a, b, d0, d1 in ((0, F/2, .1, filo), (F/2, F, filo, .1)):
        g = t.frente(f.at(b, 0, d1)[:2], f.at(a, 0, d0)[:2])
        G = g.width
        g.quad(('Glass', '6f95a6'), .7, G-.25, 4.4, alto-.9, -.15)
        for u0, u1, y0, y1 in ((0, .7, t.base, alto+.9), (G-.25, G, 4, alto+.9), (.7, G-.25, alto-.9, alto+.9), (.7, G-.25, 4, 4.4)):
            if a and u0 in (0, G-.25):
                u0, u1 = (0, .25) if not u0 else (G-.7, G)
                y0 = 4 if u0 == 0 else t.base
            g.box(BRONCE, u0, u1, y0, y1, -.6, .12, t.core, True)
        m = 4
        for k in range(1, m):
            u = .7+(G-.95)*k/m
            g.box(('Metal', '3e474a'), u, u+.06, 4.4, alto-.9, -.15, .02, t.near)
        for k in range(8):
            y = 4.4+piso*k
            t.nubes(('547b8d', '6188a0', '86abba', '9dbfc9'), g.at(G-.25, 0, -.13)[:2], g.at(.7, 0, -.13)[:2], y+.35, min(alto-.95, y+piso-.03), 4)
            g.quad(('Glass', '4a6a78'), .7, G-.25, y, y+.32, -.12, t.near)
            g.box(('Metal', '3e474a'), .7, G-.25, y+.32, y+.38, -.15, 0, t.near)
    q = f.at(F/2, 0, filo+.08)
    t.mid.tube(('Metal', 'd6d2c6'), [(q[0], q[1], t.floor+4.1), (q[0], q[1], t.floor+alto+1.4)], .16, 6)
    techo_hoja = ring([f.at(0, 0, .1)[:2], f.at(F/2, 0, filo)[:2], f.at(F, 0, .1)[:2], f.at(F, 0, -1)[:2], f.at(0, 0, -1)[:2]])
    t.tapa(BRONCE, Polygon(techo_hoja), alto+.2)
    t.tapa(BRONCE, Polygon(techo_hoja), 4.1, down=True)


def banco(ref='w383699146'):
    """Bank offices: pale concrete pillars that flare at the foot and a mirror glass grid."""
    t = Edificio(ref, 'Banco de los pilares')
    HORM, ESPEJO, alto = ('Concrete', 'bdbab5'), ('Glass', '7d9fb8'), 29
    p = ring(t.points)
    nucleo = fuera(p, -.9)
    vista = sin_cara(nucleo, 54)
    t.muro(ESPEJO, nucleo, 9.6, 26.6)
    t.muro(('Glass', '39434a'), fuera(p, -1.3), 5.5, 8.1)
    t.muro(('Glass', '46423c'), fuera(p, -2), t.base, 4)
    for y0, y1, out in ((4, 5.5, 0), (8.1, 9.6, 0), (26.6, alto, 0)):
        t.muro(HORM, fuera(p, out), y0, y1)
        t.tapa(HORM, Polygon(p), y0, down=True)
        if y1 < alto:
            t.tapa(HORM, Polygon(p), y1)
        t.linea(('Concrete', '9f9c97'), p, y0+.12, y0+.18, .02, t.near)
        t.linea(('Concrete', '9f9c97'), p, y1-.22, y1-.16, .02, t.near)
    t.techo(p, alto-1, 1, HORM, GRAVA, 0)
    for k in range(13):
        y = 9.6+17*k/13
        t.linea(('Metal', '39424a'), vista, y-.04, y+.04, .05, t.near if k % 3 else t.mid, False)
        t.reflejos(('5d7f99', '6c8fa9', '97b6ca', 'b2cbd9'), vista, [(y+.06, y+17/13-.06)], 1.4, False)
    t.montantes(('Metal', '39424a'), vista, 9.6, 26.6, 1.4, .07, .1, closed=False)
    for line, y0, y1 in ((fuera(p, -1.3), 5.5, 8.1), (fuera(p, -2), t.base, 4)):
        line = sin_cara(line, 54)
        t.montantes(('Metal', '22272a'), line, y0, y1, 1.9, .08, .1, closed=False)
        t.linea(('Metal', '22272a'), line, y1-1, y1-.92, .05, t.near, False)
    # Pillars: three on each side in view, curving outward in the last four metres.
    lados = [t.cara(b) for b in (324, 234, 144)]
    for f in lados:
        F = f.width
        for u in (0, F*.36, F-1):
            f.box(HORM, u, u+1, 4, alto-.6, -.9, .3, back=True)
            for (y0, d0), (y1, d1) in zip(((t.base, 1), (1.3, .68), (2.7, .42)), ((1.3, .68), (2.7, .42), (4, .3))):
                if not (0 < u < F-1 or f is lados[0] and not u):
                    d0 = d1 = .3
                pts = [(u, y0, d0), (u+1, y0, d0), (u+1, y1, d1), (u, y1, d1)]
                t.core.face(HORM, *[f.at(a, y, d) for a, y, d in reversed(pts)])
                t.core.face(HORM, f.at(u, y1, -1), f.at(u, y1, d1), f.at(u, y0, d0), f.at(u, y0, -1))
                t.core.face(HORM, f.at(u+1, y1, d1), f.at(u+1, y1, -1), f.at(u+1, y0, -1), f.at(u+1, y0, d0))
        for y in (12, 17, 22):
            for u in (0, F*.36, F-1):
                f.box(('Concrete', '9f9c97'), u, u+1, y, y+.05, .3, .32, t.near)
    nw, so, se = lados
    # Corner canopies with a folded edge, the entrance and its steps.
    for f, a, b in ((nw, nw.width*.42, nw.width+.3), (so, so.width*.62, so.width+.3), (se, -.3, 6.5)):
        perfil(t.core, f, HORM, [(a+.6, 4), (a, 5.1), (b, 5.1), (b, 4)], .3, 2.3)
        t.near.face(('Concrete', 'a29f9a'), *[f.at(u, 3.97, d) for u, d in ((b-.1, 2.2), (b-.1, .35), (a+.7, .35), (a+.7, 2.2))])
        f.box(('Concrete', '9f9c97'), a+.1, b, 4.9, 4.95, 2.3, 2.33, t.near)
    nw.panel(('Metal', 'd5d8d8'), nw.width*.5, nw.width*.95, 4.25, 4.85, 2.34, .08)
    vitrina(t, nw, nw.width*.5, nw.width*.8, .05, 3.6, -1.9, ('Glass', '2f3234'), 5, ACERO, (.7,))
    for k in range(3):
        nw.box(('Concrete', '6f6d6a'), nw.width*.4-.3*k, nw.width-1.1, t.base, -.02-k*.15, -1.9, 1.2+k*.4, t.mid, True)
    # Stone planter with a hedge and palms on the side street.
    jardinera(t, so, 1.4, so.width-.4, 1.15, 2.1, .75, ('Concrete', '94897e'), .8)
    for k in range(20):
        so.box(('Concrete', '7c7269'), 1.5+(so.width-2.1)*k/20, 2.1+(so.width-2.1)*k/20, .1+.25*(k % 2), .13+.25*(k % 2), 2.1, 2.12, t.near)
    for u in (3.4, 5, 8.2):
        palma(t, so.at(u, 0, 1.45)[:2], t.floor+.7, 3.1+.4*(u > 4), .85)
    jardinera(t, se, 7, se.width-1.4, 1.1, 2, .6, ('Concrete', '94897e'), .9)


def tambor(ref='w336197246'):
    """Shop with a green glass drum on the corner under a cream band, and a white frame behind."""
    t = Edificio(ref, 'Tienda del tambor verde')
    CREMA, VERDE, alto = ('Concrete', 'd9d0b8'), ('Glass', '43948f'), 20.5
    TONOS = ('2f7b77', '3a8884', '5caaa3', '80c0b7')
    p = ring(t.points)
    k1, k2 = [p.index(min(p, key=lambda q: dist(q, c))) for c in ((-420.8, -1082.2), (-413.1, -1081))]
    curva = redondo(p, {k1: 3.85, k2: 3.85}, 6)
    oeste = (-437, -1072.8)
    fin = min(curva, key=lambda q: abs(dist(q, (-413.1, -1081))-3.85)+(q[1] < -1080.9)*9)
    tambor_ = arco(curva, oeste, fin)
    resto = arco(curva, fin, oeste)
    # Drum and street front: one glass skin up to the cream band.
    t.muro(VERDE, tambor_, .25, 14.6, closed=False)
    t.muro(('Concrete', '8d8a84'), tambor_, t.base, .25, closed=False)
    for i in range(12):
        y = .25+14.35*i/12
        t.reflejos(TONOS, tambor_, [(y+.05, y+14.35/12-.05)], 1.35, False)
        t.faja(('Metal', '9fb5b0'), tambor_, y-.035, y+.035, .08, 0, t.near if i % 3 else t.mid, False)
    t.montantes(('Metal', '9fb5b0'), tambor_, .25, 14.6, 1.35, .06, .12, closed=False)
    t.faja(CREMA, tambor_, 14.6, alto, .45, -.3, t.core, False)
    for y in (14.6, 17.4, alto-.14):
        t.faja(('Concrete', 'bfb69f'), tambor_, y, y+.14, .52, .4, t.near, False)
    t.muro(CREMA, resto, t.base, 19.4, closed=False)
    t.techo(curva, 19.4, .9, CREMA, GRAVA, 0)
    nw = t.cara(330)
    nw.panel(('Metal', 'b6342f'), 9.4, 16, 15.4, 16.9, .5, .18)
    nw.panel(('Metal', 'e6e8e6'), 11.6, 14.4, 3.8, 13.2, .14, .12)
    nw.box(CREMA, nw.width-.45, nw.width+.05, t.base, alto, -.3, 1.1, t.core, True)
    # White frame along the parking court: four storeys of glass, the top row leaning back.
    for a, b in tramos(resto, False):
        f = t.frente(a, b)
        F = f.width
        if f.n[0] < .7 or F < 15:
            continue
        m = round(F/5.4)
        f.quad(VERDE, 0, F, .2, 15.7, .05)
        for y in (.2, 4.1, 8, 11.9):
            for h in (0, 1.9):
                t.nubes(TONOS, f.at(F, 0, .07)[:2], f.at(0, 0, .07)[:2], y+h+.1, y+h+1.85, m*4)
            f.box(('Metal', '8fa39f'), 0, F, y+1.9, y+1.97, .05, .16, t.near)
        for k in range(m*4+1):
            f.box(('Metal', '8fa39f'), (F-.06)*k/(m*4), (F-.06)*k/(m*4)+.06, .2, 15.7, .05, .16, t.near)
        for y in (3.9, 7.8, 11.7, 15.5):
            f.box(BLANCO, 0, F, y, y+.5, .05, .75, t.mid, True)
        for k in range(m+1):
            u = (F-.6)*k/m
            f.box(BLANCO, u, u+.6, t.base, 16, .05, .95, t.core)
            perfil(t.mid, f, BLANCO, [(u, 16), (u, 19.9), (u+.6, 19.9), (u+.6, 16)], .05, .35)
            t.mid.face(BLANCO, f.at(u, 19.9, .35), f.at(u+.6, 19.9, .35), f.at(u+.6, 16, .95), f.at(u, 16, .95))
            for v, s in ((u, 1), (u+.6, -1)):
                tri = [f.at(v, 16, .35), f.at(v, 16, .95), f.at(v, 19.9, .35)]
                t.mid.face(BLANCO, *(tri if s < 0 else tri[::-1]))
        t.core.face(VERDE, f.at(0, 19.7, .25), f.at(F, 19.7, .25), f.at(F, 16, .8), f.at(0, 16, .8))
        t.core.face(BLANCO, f.at(0, 19.7, 0), f.at(F, 19.7, 0), f.at(F, 19.7, .25), f.at(0, 19.7, .25))
        for k in range(m*3):
            u = F*k/(m*3)
            t.near.tube(('Metal', '8fa39f'), [f.at(u, 16, .83), f.at(u, 19.7, .28)], .04, 4)
        f.box(BLANCO, 0, F, 19.7, 20.3, -.2, .5, t.mid, True)
    # Entrance canopy by the drum, on two square posts.
    f = t.frente(*next((a, b) for a, b in tramos(resto, False) if dist(a, b) > 15 and t.frente(a, b).n[0] > .7))
    f.box(('Concrete', 'efeeea'), 0, 9, 4.9, 5.5, .96, 2.45, t.core, True)
    for u in (.4, 8):
        f.box(('Concrete', 'efeeea'), u, u+.6, t.base, 4.9, 1.75, 2.35, t.mid)
    vitrina(t, f, 1, 5.2, .05, 3.6, .18, ('Glass', '2e5f59'), 4, ACERO, (.75,))


def parada(ref='w1317784683'):
    """Bus shelter: a dark roof that slopes to the kerb, thin posts, benches and blank panels."""
    t = Edificio(ref, 'Parada de bus')
    f, b = t.cara(330), t.cara(150)
    F, D = f.width, t.cara(239).width
    ACER, TECHO = ('Metal', '5a6063'), ('Metal', '43484b')
    lo, hi = 2.55, 2.95
    R = lambda u, y, d: f.at(u, y, d)
    esquinas = [(-.3, lo, .5), (F+.3, lo, .5), (F+.3, hi, -D-.2), (-.3, hi, -D-.2)]
    t.core.face(TECHO, *[R(u, y+.1, d) for u, y, d in reversed(esquinas)])
    t.core.face(('Metal', '6b7174'), *[R(u, y, d) for u, y, d in esquinas])
    for p, q in tramos(esquinas):
        t.core.face(TECHO, R(p[0], p[1]+.1, p[2]), R(q[0], q[1]+.1, q[2]), R(*q), R(*p))
    for k in range(20):
        u = -.3+(F+.6)*(k+.5)/20
        t.near.tube(('Metal', '565c5f'), [R(u, lo+.12, .48), R(u, hi+.12, -D-.18)], .03, 4)
    for k in range(5):
        u = .2+(F-.4)*k/4
        for d, h in ((-.15, lo+.1), (-D+.15, hi-.06)):
            c = R(u, 0, d)[:2]
            t.mid.post(ACER, c, c, t.floor+t.base, t.floor+h, .06, .05, 8)
            t.near.bar(ACER, c, f.a, .3, .3, t.floor-.02, t.floor+.03)
        t.near.tube(ACER, [R(u, lo-.02, .4), R(u, hi-.06, -D+.1)], .045, 5)
    for k in range(4):
        a, c = .35+(F-.4)*k/4, -.05+(F-.4)*(k+1)/4
        f.box(('Glass', 'a9bcbc'), a, c, .5, 2.2, -D+.1, -D+.14, t.core, True)
        for y in (.45, 2.2):
            f.box(ACER, a, c, y, y+.05, -D+.08, -D+.17, t.near, True)
        f.box(('Metal', '8a9092'), a+.25, c-.25, .44, .5, -D+.35, -D+.8, t.mid, True)
        for u in (a+.4, c-.45):
            f.box(ACER, u, u+.06, 0, .44, -D+.4, -D+.75, t.near, True)
    for u in (-.1, F):
        f.box(('Metal', '3a3f42'), u, u+.14, .25, 2.25, -D+.35, -.5, t.core, True)
        f.box(('Metal', 'd5d9d8'), u-.02, u+.16, .4, 2.1, -D+.5, -.65, t.near, True)


for modelar in (embajador, caja_negra, casa_blanca, restaurante, ejecutivo, banco, tambor, parada):
    modelar()
scene.build('eight shop and office buildings on Calle 50', limit=90000, far_limit=5800)
