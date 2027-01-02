# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Torres de Calle 50.

Mapped in OpenStreetMap: the three outlines, the shafts w1580838300 and
w1363457686, the 54, 57, 32 and 12 storey tags and the 122 m height tag.
Measured by sight lines from open Mapillary captures of 2024, give or take 5 %:
the 209 m roof and 40 m podium of w336197245, the 42 m podium of w336197244,
and the 70 m wings, 156 m shoulders and 213 m crown of w383646839.
Estimated: bay widths, depths, colours and the two plain stair heads. Walls that
no capture shows are left plain. Signs are blank panels.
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
BLANCO, ACERO, NEGRO = ('Metal', 'e4e7e6'), ('Metal', 'aab0b2'), ('Metal', '24282b')
HUECO, ORO = ('Concrete', '1c2124'), ('Metal', 'f2bd2e')
FONDO = ('Concrete', '0b0e10')
LOSA, GRAVA = ('Concrete', 'd9d9d4'), ('Concrete', '8f8d86')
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


class Torre:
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
        for poly in polygons(shape):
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
                w = .2*r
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
def torre_hombros(ref='w383646839'):
    """Mirror glass shaft with tapering shoulders and a gold crown. A gold seam
    splits the Calle 50 face, dark seams split the two side faces, dark wings
    with white lines wrap its foot and a louvred beam leans over the corner."""
    t = Torre(ref, 'Torre de los hombros')
    piso, hombro, punta, valle, ala, cola = 3.7, 156, 190, 185.5, 70, 57
    CLARO, FALDA = ('Glass', '789cb5'), ('Glass', '64869f')
    OSCURO, BANCO = ('Glass', '26333f'), ('Glass', 'a9c6c8')
    JUNTA, FILETE = ('Metal', 'c9d8df'), ('Metal', '9db4c2')
    s, e = t.cara(146), t.cara(56)
    W, E = s.width, e.width
    fuste = ring(zona(s, (3, -1.6), (W-.3, -1.6), (W-.3, -38), (3, -38)))
    sur, oeste, norte, este = [t.cara(b, fuste) for b in (146, 236, 326, 56)]
    # Each seam is a real slot through the glass plane: (front, from, to, depth, colour).
    juntas = [(sur, 23.3, 25.9, .7, ORO), (oeste, 18.3, 20.1, 1.3, HUECO), (este, 27.3, 29.1, 1.3, HUECO), (norte, 0, 0, 0, None)]
    niveles = [11.2+piso*i for i in range(-2, 39)]
    metido = lambda y: max(0, y-hombro)*6.5/(punta-hombro)
    for f, a, b, hondo, tono in juntas:
        F = f.width
        pie = {id(oeste): ala-.2, id(norte): cola-.2, id(sur): 3.6, id(este): 6.3}[id(f)]
        if tono:
            f.wall(CLARO, 0, F, pie, hombro, [(a, b, pie, hombro)], reveal=hondo)
            f.quad(tono, a, b, pie, hombro, -hondo)
        else:
            f.quad(CLARO, 0, F, pie, hombro)
        mitades = [(0, a), (b, F)] if tono else [(0, F)]
        for y in niveles:
            if not pie < y < hombro:
                continue
            for c, d in mitades:
                f.quad(JUNTA, c, d, y-.11, y+.11, .05, t.mid)
                f.box(JUNTA, c, d, y-.06, y+.06, .05, .16, t.near)
                f.quad(JUNTA, c, d, y+.52, y+.6, .05, t.near)
            if tono:
                f.quad(('Metal', 'cf9c26') if tono is ORO else ('Metal', '39444b'), a, b, y-.09, y+.09, -hondo+.04, t.near)
        for c, d in mitades:
            m = round((d-c)/1.5)
            for k in range(m+1):
                u = c+(d-c-.06)*k/m
                for p, q in (((u, .01), (u, .11)), ((u, .11), (u+.06, .11)), ((u+.06, .11), (u+.06, .01))):
                    t.near.face(FILETE, *[f.at(a_, y, b_) for (a_, b_), y in ((p, pie), (q, pie), (q, hombro), (p, hombro))])
            # Cloud reflections.
            for y in niveles[:-1]:
                if pie < y < hombro-4:
                    t.nubes(('6a8ba3', '7697ae', '90afc3', '9fbccc'), f.at(d, 0, .018)[:2], f.at(c, 0, .018)[:2], y+.62, y+piso-.12, m)
        # Shoulder: the plane leans in, and its top dips towards the seam.
        en = lambda u, y, o=0: f.at(u, y, o-metido(y))
        alto = valle if tono else punta
        for c, d, izq in ((0, a, True), (b, F, False)) if tono else ((0, F, True),):
            libre = metido(punta)
            tope = [(libre, punta), (d, alto)] if izq and tono else [(c, alto), (F-libre, punta)] if tono else [(libre, punta), (F-libre, punta)]
            forma = [(d, hombro), (c, hombro), *tope]
            t.core.face(FALDA, *[en(*p) for p in forma])
            t.mid.face(('Metal', '5c6a73'), *[en(*p, -.3) for p in reversed(forma)])
            for p, q in zip(tope, tope[1:]):
                t.mid.face(JUNTA, en(*p), en(*p, -.3), en(*q, -.3), en(*q))
            def borde(y):
                """Left and right limits of the leaning plane at a height."""
                k = metido(y)
                lo, hi = (k, d) if izq and tono else (c, F-k) if tono else (k, F-k)
                if tono and y > valle:
                    v = (y-valle)/(punta-valle)
                    lo, hi = (lo, d+(libre-d)*v) if izq else (c+(F-libre-c)*v, hi)
                return lo, hi
            y = hombro+1.2
            while y < punta-.6:
                (p, q), (r, v) = borde(y), borde(y+.2)
                if q-p > .5:
                    t.mid.face(JUNTA, en(q, y, .06), en(p, y, .06), en(r, y+.2, .06), en(v, y+.2, .06))
                y += piso/2
            for k in range(1, round((d-c)/1.5)):
                u = c+(d-c)*k/round((d-c)/1.5)
                tops = [y for y in [hombro+i*.5 for i in range(70)] if borde(y)[0] <= u-.03 and u+.03 <= borde(y)[1]]
                if tops and tops[-1] > hombro+1:
                    h = tops[-1]
                    t.near.face(FILETE, en(u+.03, hombro, .04), en(u-.03, hombro, .04), en(u-.03, h, .04), en(u+.03, h, .04))
        if tono:
            pasos = [(a, hombro), (a, valle-.5), (b, valle-.5), (b, hombro)]
            t.core.face(tono, *[en(u, y, -hondo) for u, y in pasos])
            for u, v in ((a, 1), (b, -1)):
                lado = [en(u, hombro), en(u, hombro, -hondo), en(u, valle, -hondo), en(u, valle)]
                t.core.face(FALDA, *(lado if v < 0 else lado[::-1]))
        f.box(JUNTA, 0, F, hombro-.1, hombro+.12, 0, .1, t.mid)
    # Inside the shoulders: a roof, then the dark core and the gold crown in two leaves.
    t.tapa(GRAVA, Polygon(fuera(fuste, -metido(valle)-.05)), valle-.5)
    corona = 197.5
    abajo = ring(zona(s, (10.5, -8.5), (40.5, -8.5), (40.5, -31), (10.5, -31)))
    arriba = ring(zona(s, (14.5, -10.5), (37, -10.5), (37, -29), (14.5, -29)))
    t.core.solid(('Glass', '2c3740'), [(*p, t.floor+valle-.5) for p in abajo], [(*p, t.floor+corona) for p in arriba], False)
    for k in range(1, 7):
        v = k/7
        nivel = [tuple(a[i]+(b[i]-a[i])*v for i in (0, 1)) for a, b in zip(abajo, arriba)]
        t.faja(('Metal', 'a9b8c0'), nivel, valle-.5+(corona-valle+.5)*v-.06, valle-.5+(corona-valle+.5)*v+.06, .1, -.05)
    for (a, b), (c, d) in zip(tramos(abajo), tramos(arriba)):
        for k in range(1, 15):
            t.near.tube(('Metal', '64737c'), [(*[p[i]+(q[i]-p[i])*k/15 for i in (0, 1)], t.floor+h) for p, q, h in ((a, b, valle-.4), (c, d, corona))], .05, 4)
    for a, b, h in ((15.5, 25.3, (211, 210)), (26.5, 36, (210, 213))):
        pts = [(a, corona), (a, h[0]), (b, h[1]), (b, corona)]
        perfil(t.core, s, ORO, pts, -28, -11)
        t.core.face(('Metal', 'dba628'), s.at(b, corona, -28), s.at(b, h[1], -28), s.at(a, h[0], -28), s.at(a, corona, -28))
        for k in range(1, 6):
            u = a+(b-a)*k/6
            s.box(('Metal', 'd09d27'), u-.04, u+.04, corona, h[0]+(h[1]-h[0])*k/6, -11, -10.93, t.near)
        for y in (201.5, 205.5):
            s.box(('Metal', 'd09d27'), a, b, y, y+.08, -11, -10.92, t.near)
    # Dark wing on the side street, dark hotel block on Calle 50, low rear wing.
    lado = ring(zona(s, (0, -.9), (3.05, -.9), (3.05, -38.05), (0, -38.05)))
    t.prisma(OSCURO, lado, t.base, ala)
    hotel = list(reversed(zona(s, (29.6, -1.6), (29.6, 0), (48.4, 0), (48.4, -1.6))))
    t.prisma(OSCURO, hotel, 11.2, ala-1.5)
    perfil(t.core, s, OSCURO, [(29.6, ala-1.5), (29.6, ala-1), (48.4, ala+2.5), (48.4, ala-1.5)], -1.6, 0)
    plano = [s.at(u, 0, d)[:2] for u, d in ((-90, -38.1), (90, -38.1), (90, -90), (-90, -90))]
    trasera = ring(polygons(Polygon(t.points).intersection(Polygon(plano)))[0].exterior.coords[:-1])
    t.muro(('Glass', '34495a'), trasera, t.base, cola)
    t.techo(trasera, cola, 1.2, ('Metal', '33414f'), GRAVA, 0)
    for line, cerrado, tope in ((lado, True, ala), (hotel, False, ala-1.5), (trasera, True, cola)):
        y = 7.5 if line is trasera else 11.2+piso
        while y < tope-1:
            for a in (0, .5):
                t.linea(BLANCO, line, y+a, y+a+.12, .06, t.mid if not a else t.near, cerrado)
            t.reflejos(('2c3f4e', '3b5467', '486579', '55748a') if line is trasera else ('1f2b34', '232e38', '2e3c48', '36454f'), line, [(y+.65, min(y+piso-.05, tope-.1))], 1.5, cerrado, .02)
            y += piso
        t.montantes(('Metal', '41515d'), line, 11.2 if line is hotel else 6, tope, 1.5, .06, .05, closed=cerrado)
        t.faja(('Metal', '4a5a66'), line, tope-.02, tope+(.5 if cerrado else .1), .08, -.3, closed=cerrado)
    # Gold corner at the rear. It is seen from both side streets.
    n = t.frente(*max(tramos(trasera), key=lambda q: dist(*q)*(abs(t.frente(*q).n[1]+.9) < .35)))
    e.box(ORO, 38.2, E+.35, 8.3, cola+3, -.3, .35, back=True)
    n.box(ORO, 0, 9, 8.3, cola+3, -.3, .35, back=True)
    n.quad(HUECO, 9.1, 11, 6, cola, .07)
    for k in range(1, 15):
        for f, a, b in ((e, 38.2, E+.35), (n, 0, 9)):
            f.box(('Metal', 'd09d27'), a, b, 8.3+piso*(k-1)+.9, 8.4+piso*(k-1)+.9, .35, .39, t.near)
    # External stair on the wing to the west, seen as a zigzag.
    w = t.cara(236, lado)
    w.quad(('Glass', '4d626f'), 0, w.width, 41.2, ala-.1, .03, t.mid)
    for k in range(8):
        y = 11.2+piso*(8+k)
        t.nubes(('3d505c', '465b68', '5b717f', '6b8290'), w.at(w.width, 0, .045)[:2], w.at(0, 0, .045)[:2], max(41.3, y+.65), min(ala-.1, y+piso-.05), 24)
    for k in range(7):
        y = 14.9+piso*k
        w.quad(('Glass', '1c1a18'), 1, w.width-.6, y+.75, y+piso-.2, .09, t.mid)
        for i in range(6):
            w.box(('Metal', '7b6a58'), 1, w.width-.6, y+.85+.42*i, y+1.03+.42*i, .1, .24, t.near)
        for i in range(7):
            u = 1+(w.width-1.8)*i/6
            w.box(('Metal', '5f5248'), u, u+.16, y+.75, y+piso-.2, .1, .3, t.near)
    for k in range(8):
        y = 41+k*3.5
        a, b = (21.5, 25.5) if k % 2 else (25.5, 21.5)
        w.box(('Metal', '4f4338'), 20.6, 26.4, y-.2, y, 0, 1.6, t.mid, True)
        for d in (.25, 1.35):
            t.mid.tube(('Metal', '4f4338'), [w.at(a, y, d), w.at(b, y+3.4, d)], .16, 4)
        for h in (.5, 1):
            t.near.tube(('Metal', '6b5c4d'), [w.at(20.6, y+h, 1.5), w.at(26.4, y+h, 1.5)], .04, 4)
        for i in range(8):
            t.near.face(('Metal', '6b5c4d'), *[w.at(a+(b-a)*(i+j)/8, y+3.4*(i+.5)/8, d) for j, d in ((0, .3), (0, 1.3), (1, 1.3), (1, .3))])
    for u in (20.5, 26.4):
        w.box(('Metal', '4f4338'), u, u+.14, 38, 69, 1.45, 1.6, t.mid)
    # Foot of the shaft: dark lobby glass, then the bank corner in clear glass.
    podio = ring(zona(s, (3.05, -2.7), (28.6, -2.7), (28.6, -.4), (W-.05, -.4), (W-.05, -6.9), (W-1.9, -6.9), (W-1.9, -38.05), (3.05, -38.05)))
    for y, a, b, c, d in ((3.6, 3.05, 28.6, -2.7, -1.6), (6.3, W-1.9, W-.3, -38, -6.9)):
        t.core.face(('Metal', '2b2f31'), *[s.at(u, y, v) for u, v in ((a, c), (a, d), (b, d), (b, c))])
    t.muro(('Glass', '26343d'), podio, t.base, 11.2)
    t.tapa(LOSA, Polygon(podio).difference(Polygon(fuste)), 11.2)
    esquina = zona(s, (W+.05, -7), (W+.05, .05), (28.7, .05))
    t.muro(BANCO, esquina, .7, 11.2, closed=False)
    t.faja(('Concrete', 'c9cbc8'), esquina, t.base, .7, .1, -.1, t.core, False)
    for y in (4.9, 8.2, 11):
        t.faja(BLANCO, esquina, y, y+.26, .2, 0, closed=False)
    t.montantes(('Metal', 'dce6e6'), esquina, .7, 11.2, 1.25, .08, .16, closed=False)
    t.reflejos(('8fb1b5', '9cbcbf', 'b6d0d1', 'c6dcda'), esquina, [(.8, 4.8), (5.2, 8.1), (8.5, 10.9)], 1.25, False)
    s.box(BLANCO, 32, 46.5, 5.5, 5.75, .2, 2.3, t.mid, True)
    s.box(('Metal', '8d9294'), 32.1, 46.4, 5.38, 5.49, .25, 2.2, t.mid)
    s.panel(('Metal', 'a82c5e'), 36, 42.6, 6.1, 6.9, 2.0, .12)
    for u in (35, 39.5, 44):
        t.near.tube(ACERO, [s.at(u, 5.75, 2), s.at(u, 8.3, .2)], .035, 4)
    vitrina(t, s, 37.4, 41.4, .05, 3.5, .14, ('Glass', '6d8688'), 2, BLANCO, (.75,))
    for k in range(3):
        s.box(('Concrete', '8d8d89'), 34.5, 46, t.base, -.02-k*.15, .2, 1.3+k*.35, t.mid, True)
    for i in range(18):
        s.box(NEGRO, 3.6+1.42*i, 3.69+1.42*i, .1, 3.5, -2.7, -2.55, t.near)
    s.box(ACERO, 3.2, 28.4, 3.5, 3.75, -1.6, -1.35, t.mid)
    # Brown portico to the garage, then a shelf of white pots over a planted slope.
    s.box(('Concrete', '332c28'), 2.5, 15, 4.9, 6.3, -1.6, 2.4, back=True)
    for a, b in ((2.5, 3.6), (13.9, 15)):
        s.box(('Concrete', '332c28'), a, b, t.base, 4.9, -1.6, 2.3)
    s.quad(('Metal', '2a2320'), 3.6, 13.9, t.base, 4.9, -1.2)
    for k in range(13):
        s.box(('Metal', '3a322d'), 3.6, 13.9, .3+k*.36, .34+k*.36, -1.2, -1.15, t.near)
    s.panel(('Metal', 'c6cac9'), 5, 13, 6.4, 7.1, 1.7, .1)
    s.box(('Concrete', 'e4e4df'), 15.3, 31.5, 1.35, 1.6, -1.2, .6, t.mid, True)
    t.mid.face(('Foliage', '3f6328'), *[s.at(u, y, d) for u, y, d in ((15.3, 1.3, -.4), (31.5, 1.3, -.4), (31.5, t.base+.5, 1.9), (15.3, t.base+.5, 1.9))])
    for k in range(9):
        p = s.at(16.2+1.8*k, 0, -.1)[:2]
        t.near.post(LOSA, p, p, t.floor+1.6, t.floor+2.05, .22, .3, 8)
        if k % 2:
            ramas(t.near, p, t.floor+2.45, .45, .4, 16, (.3, .55))
        else:
            palma(t, p, t.floor+2, 1.9+.35*(k % 3), 1.25)
    for k in range(28):
        ramas(t.near, s.at(15.8+.56*k, 0, scene.rng.uniform(.3, 1.6))[:2], t.floor+.6, .5, .3, 3, (.4, .6))
    # Leaning beam: two mirrored edges with a louvred belly between them.
    u0, u1, y0, y1 = 17, W+1.1, t.base, 23.2
    g, k = (y1-y0)/(u1-u0), 1.3/hypot(1, (y1-y0)/(u1-u0))
    faja = [(u0, y0), (u0-g*k, y0+k), (u1-g*k, y1+k), (u1, y1)]
    for d0, d1 in ((.35, .75), (1.8, 2.2)):
        perfil(t.core, s, ('Metal', 'a4bccb'), faja, d0, d1)
    t.core.face(('Metal', 'b7ccd8'), *[s.at(u, y, d) for (u, y), d in ((faja[1], .75), (faja[2], .75), (faja[2], 1.8), (faja[1], 1.8))])
    for i in range(1, 14):
        u, y = u0+(u1-u0)*i/14, y0+(y1-y0)*i/14
        t.near.tube(('Metal', '71899a'), [s.at(u, y+.02, 2.22), s.at(u-g*k, y+k-.02, 2.22)], .03, 4)
    for i in range(64):
        u = u0+2.5+(u1-u0-3)*i/64
        y = y0+(u-u0)*g+.12
        t.near.face(('Metal', '39434a'), *[s.at(*p) for p in ((u+.14, y+.1, .75), (u-.14, y-.1, .75), (u-.14, y-.1, 1.8), (u+.14, y+.1, 1.8))])
    for u in (34.5, 45):
        y = y0+(u-u0)*g
        s.box(NEGRO, u-.4, u+.4, y+.2, y+1.1, 0, .4, t.mid)
    # Side street: canopy on a tall dark lobby, a grey shop front, ramp wall and rails.
    e.quad(HUECO, 15, 37.5, t.base, 6.2, .06)
    e.box(('Metal', '9aa0a2'), 15.5, 28.5, 5.7, 6.1, .06, 2.45, t.mid, True)
    for i in range(20):
        e.box(('Metal', '2b2f31'), 15.8+.64*i, 15.9+.64*i, 5.5, 5.69, .1, 2.35, t.near)
    e.panel(('Metal', 'c6cac9'), 17.5, 26, 6.2, 7.1, 1.9, .12)
    for u in (17, 21.3, 25.6):
        for a, b in (((u, .1), (u+1.9, 5.5)), ((u+1.9, .1), (u, 5.5))):
            t.near.tube(ACERO, [e.at(*a, .3), e.at(*b, .3)], .05, 5)
    vitrina(t, e, 16.3, 27.8, .05, 5.4, .1, ('Glass', '2a3234'), 8, ACERO, (.55,))
    perfil(t.mid, e, ('Concrete', '6f7274'), [(29, t.base), (29.8, 6.1), (38.4, 6.1), (38.4, t.base)], .06, .5)
    vitrina(t, e, 30.6, 37.6, .05, 3.7, .54, ('Glass', '4b5a5d'), 5, ACERO, (.72,))
    e.panel(('Metal', '2b2e30'), 30.8, 37.4, 4, 5.4, .5, .1)
    for a, b in ((.4, 15), (29, 40)):
        y = max(max(scene.walk_y(*e.at(u, 0, 2)[:2]) for u in (a, b))-t.floor+.75, .05)
        e.box(('Concrete', 'dfdfda'), a, b, t.base-.4, y, 2.05, 2.35, t.mid, True)
        for h in (.5, .95):
            t.near.tube(ACERO, [e.at(a, y+h, 2.2), e.at(b, y+h, 2.2)], .03, 5)
        for i in range(int((b-a)/1.8)+1):
            e.box(ACERO, a+i*1.8, a+i*1.8+.05, y, y+.95, 2.17, 2.23, t.near)
    # Rear court: chrome canopy on leaning dark piers, a glazed restaurant and its planter.
    n.box(('Metal', 'b9bfc1'), .5, 15, 5, 5.5, .36, 2.45, t.mid, True)
    for u in (1.5, 13.5):
        perfil(t.mid, n, ('Metal', '2b2f31'), [(u, t.base), (u+.8, 5), (u+1.7, 5), (u+.9, t.base)], .5, 1.3)
    if n.width > 24:
        vitrina(t, n, 16, min(n.width-1, 34), .1, 3.4, .12, ('Glass', '4a423a'), 11, ACERO, (.8,))
        n.box(('Metal', '2b2f31'), 15.5, min(n.width-.5, 34.5), 3.5, 4.4, .06, 1.9, t.mid, True)
        jardinera(t, n, 3.5, 13, 1.2, 2.05, .5, ('Concrete', 'dfdfda'), .8)


def torre_vela(ref='w336197245', parte='w1580838300'):
    """Near-black slab tower between two lower side plates, a pale green fin and
    sail over the roof, and a prow of louvred bands that leans on one column."""
    t = Torre(ref, 'Torre de la vela')
    alto, caja, punta, soffit, piso, podio_alto = 209, 214, 231, 9.2, 3.15, 40.4
    PIZARRA, PLACA = ('Glass', '2f3a43'), ('Glass', '36424c')
    # The south-west side reads near-black blue in the captures. It is matte here,
    # because the glass material turns grey when it is seen along the wall.
    MARINO, JUNTA = ('Concrete', '182638'), ('Concrete', '24364a')
    PANEL, LAMA, FRANJA = ('Metal', 'b4b3ac'), ('Metal', '8d8d88'), ('Glass', '232c35')
    CAL, VELA = ('Concrete', 'e2e0d8'), ('Glass', 'a4cbbd')
    v = t.points
    podio = redondo(v, {4: 17}, 7)
    shaft = ring(scene.data[parte]['points'][:-1])
    hueco = Polygon(shaft)
    s, w, e, n = [t.cara(b, shaft) for b in (150, 240, 60, 330)]
    W, L = s.width, e.width
    # Louvred bands: the side street, the prow, and the corner past the front.
    largo = arco(podio, v[6], v[3])
    c, d = v[8], v[9]
    corte = tuple(c[k]+(d[k]-c[k])*12.5/dist(c, d) for k in (0, 1))
    corto = [corte, c, v[7]]
    for line in (largo, corto):
        corta = line is corto
        y0 = 18.6 if corta else soffit
        t.muro(FRANJA, line, y0, podio_alto, closed=False)
        k = 3 if corta else 0
        while soffit+k*piso < podio_alto-1:
            y = soffit+k*piso
            t.faja(BLANCO, line, y-.1, y+.42, .7, 0, closed=False)
            t.faja(PANEL, line, y+1.25, y+piso-.1, .3, 0, t.core, False)
            for j in range(6):
                t.faja(LAMA, fuera(line, .3, False), y+1.38+j*.28, y+1.5+j*.28, .1, 0, t.near, False)
            t.montantes(('Metal', '55595b'), line, y+.42, y+1.25, 2.6, .07, .12, closed=False)
            k += 1
        t.faja(BLANCO, line, podio_alto-.35, podio_alto+.9, .75, -.3, t.core, False)
    t.faja(BLANCO, largo, soffit-.75, soffit-.1, .45, -.3, t.core, False)
    # Ground floor set back below the prow, on piers and one leaning column.
    atras = fuera(largo, -2.4, False)
    t.muro(('Glass', '2c393b'), atras, t.base, soffit-.7, closed=False)
    t.tapa(('Concrete', '9a9b98'), Polygon(podio).difference(hueco), soffit-.72, down=True)
    t.montantes(NEGRO, atras, t.base, soffit-.7, 1.7, .09, .1, closed=False)
    for y in (2.6, 5.6):
        t.faja(NEGRO, atras, y, y+.12, .09, 0, t.near, False)
    t.reflejos(('1f2a2c', '253133', '36464a', '435654'), atras, [(.2, 2.5), (2.8, 5.5)], 1.7, False)
    lateral = t.cara(240)
    for k in range(1, int(lateral.width/8.2)):
        x = lateral.width-1-k*8.2
        lateral.box(('Metal', '4a4f52'), x-.45, x+.45, t.base, soffit-.7, -1.4, -.5, t.mid)
    pie = [lateral.at(lateral.width+a, 0, b)[:2] for a, b in ((-2.6, -2.5), (-2.6, -.2), (.5, -.2), (.5, -2.5))]
    top = [lateral.at(lateral.width+a, 0, b)[:2] for a, b in ((-4.1, -2.5), (-4.1, -.2), (-1.3, -.2), (-1.3, -2.5))]
    t.core.solid(('Metal', 'a5a6a3'), [(*p, t.floor+t.base) for p in ring(pie)], [(*p, t.floor+soffit-.7) for p in ring(top)])
    for k in range(1, 7):
        h = k/7
        f = lateral
        a, b = f.width-2.6-1.5*h, f.width+.5-1.8*h
        y = t.base+(soffit-.7-t.base)*h
        f.box(('Metal', '6e706e'), a, b, y-.025, y+.025, -.2, -.17, t.near)
    jardinera(t, lateral, lateral.width-17, lateral.width-5, -1.5, -.3, .7, ('Concrete', '5b5d5c'), .6)
    # Painted parking walls on the inner side, with open decks in real recess.
    def decks(f, a, b, filas, u0=0, y0=None, y1=podio_alto):
        holes = [(a, b, y, y+1.6) for y in filas]
        f.wall(CAL, u0, f.width, t.base if y0 is None else y0, y1, holes, reveal=1.2, jamb=('Concrete', 'a9a8a2'))
        for k in range(1, 7):
            f.box(('Concrete', 'bdbcb4'), u0, f.width, 3.1*k, 3.1*k+.06, 0, .03, t.near)
        for h in holes:
            f.quad(HUECO, *h, -1.2)
            n_ = int((b-a)/8)
            for i in range(1, n_+1):
                u = a+(b-a)*i/(n_+1)
                f.box(('Concrete', 'b5b4ae'), u-.25, u+.25, h[2], h[3], -1.15, -.5, t.near)
            f.box(ACERO, a, b, h[2]+.85, h[2]+.92, -.2, -.13, t.near)
        f.box(('Concrete', 'bdbcb5'), u0, f.width, y1, y1+.9, -.3, .06, t.core, True)
    decks(t.frente(d, corte), 1, 17, (25.4, 29, 32.6))
    f = t.frente(corte, c)
    f.quad(CAL, 0, f.width, t.base, 18.6)
    f.box(CAL, 0, f.width, 18.6, 20.6, 0, .5, t.mid, True)
    for y in (6, 10, 14):
        f.box(('Concrete', 'a7a69f'), 0, f.width, y, y+.06, 0, .03, t.near)
    for p, q in tramos(podio):
        f = t.frente(p, q)
        if not any(dist(p, x) < .01 and dist(q, y) < .01 for x, y in tramos(arco(podio, v[3], v[9]), False)):
            continue
        # Only the wing wall is in a capture. The rear sides stay plain.
        if min(dist(p, v[9])+dist(q, v[10]), dist(q, v[9])+dist(p, v[10])) < .1:
            decks(f, 1, f.width-1, [25.4, 29, 32.6, 36.2])
        else:
            f.quad(CAL, 0, f.width, t.base, podio_alto+.9)
            f.quad(('Concrete', 'bdbcb5'), 0, f.width, podio_alto, podio_alto+.9, -.3)
    t.tapa(GRAVA, Polygon(podio).difference(hueco), podio_alto)
    # Shaft: the core stands back a little and a plate covers each broad side.
    nucleo = ring(zona(s, (1.3, 0), (W-1.3, 0), (W-1.3, -L), (1.3, -L)))
    hoja = (alto-soffit)/55
    filas = [soffit+hoja*k for k in range(1, 55)]
    frente = t.cara(150, nucleo)
    F = frente.width
    # The slot is open from the podium to the roof, and the fin fills its upper part.
    frente.wall(('Glass', '49565f'), 0, F, soffit, alto, [(F/2-.55, F/2+.55, podio_alto, alto-.1)], reveal=2.4, jamb=FONDO)
    frente.quad(FONDO, F/2-.55, F/2+.55, podio_alto, alto-.1, -2.4)
    for b in (240, 60, 330):
        f = t.cara(b, nucleo)
        f.quad(MARINO if b == 240 else PIZARRA, 0, f.width, soffit, alto)
    for y in filas:
        for a, b in ((0, F/2-.6), (F/2+.6, F)):
            frente.quad(('Metal', '687680'), a, b, y-.08, y+.08, .05, t.mid)
            frente.box(('Metal', '687680'), a, b, y-.05, y+.05, .05, .2, t.near)
        for k, b in enumerate((240, 330, 60)):
            g = t.cara(b, nucleo)
            g.quad(('Metal', '47535c') if k else JUNTA, 0, g.width, y-.06, y+.06, .05, t.mid)
    lados = [[g.at(g.width, 0)[:2], g.at(0, 0)[:2]] for g in (t.cara(240, nucleo), t.cara(330, nucleo), t.cara(60, nucleo))]
    for line in (*lados, [frente.at(F/2-.6, 0)[:2], frente.at(0, 0)[:2]], [frente.at(F, 0)[:2], frente.at(F/2+.6, 0)[:2]]):
        if line is not lados[0]:
            t.reflejos(('29333b', '2f3a43', '3b4751', '44515c') if line in lados else ('404c55', '4b5862', '5b6973', '697782'), line, [(y+.1, y+hoja-.1) for y in filas if y > podio_alto], 1.5, False, .025)
        t.montantes(JUNTA if line is lados[0] else ('Metal', '4a5761'), line, podio_alto, alto, 1.5, .06, .07, closed=False)
    for f, sube in ((e, True), (w, False)):
        # Plate heights: 150 m at the Calle 50 end and 184 m at the far end.
        a, b = (3.4, L-1) if sube else (1, L-3.4)
        ya, yb = (150, 184) if sube else (184, 150)
        y_pie = soffit
        perfil(t.core, f, PLACA if sube else MARINO, [(a, y_pie), (a, ya), (b, yb), (b, y_pie)], -1.3, 0)
        tope = lambda u: ya+(yb-ya)*(u-a)/(b-a)
        # The end that faces Calle 50 is a pale pier on one side and a dark one on the other.
        canto, mano = (a, -1) if sube else (b, 1)
        pts = [f.at(canto+mano*o, y, d) for o, y, d in ((.03, podio_alto+.9, -1.28), (.03, podio_alto+.9, -.02), (.03, 149.7, -.02), (.03, 149.7, -1.28))]
        t.core.face(('Metal', '5d686f' if sube else 'b9bec0'), *(pts if mano > 0 else pts[::-1]))
        # Dark recess between the plate end and the front corner.
        g, h = (.05, a) if sube else (b, L-.05)
        f.quad(FONDO, g, h, podio_alto, 149.7, -1.18)
        for p, q in (((a, podio_alto), (a, ya)), ((a, ya), (b, yb)), ((b, yb), (b, podio_alto))):
            t.mid.tube(BLANCO, [f.at(*p, .04), f.at(*q, .04)], .11, 4)
        for y in filas:
            if y <= podio_alto or y > max(ya, yb):
                continue
            corte_u = a+(y-ya)/(yb-ya)*(b-a)
            p, q = (a, b) if y < 150 else (corte_u, b) if sube else (a, corte_u)
            if q-p > .4:
                f.quad(('Metal', '54626c') if sube else JUNTA, p, q, y-.07, y+.07, .045, t.mid)
                f.quad(('Metal', '43505a') if sube else JUNTA, p, q, y+hoja/2-.03, y+hoja/2+.03, .045, t.near)
        m = round((b-a)/1.35)
        for k in range(1, m):
            u = a+(b-a)*k/m
            f.box(('Metal', '4e5c66') if sube else JUNTA, u-.03, u+.03, podio_alto, tope(u), .01, .08, t.near)
        for y in filas:
            if sube and podio_alto < y < 146:
                t.nubes(('2f3a43', '333e48', '3b4852', '414e59'), f.at(b, 0, .02)[:2], f.at(a, 0, .02)[:2], y+.1, y+hoja-.1, m)
    # Calle 50 front: a dark sheet hung over the lobby, with a pale edge and a curved leg.
    curva = lambda y: 2.4*(1-min(1, max(0, (y-soffit)/15))**2*(3-2*min(1, max(0, (y-soffit)/15))))
    ys = [soffit-.6+15*k/7 for k in range(8)]+[38.6]
    der = [(W-.6+curva(y), y) for y in ys]
    hoja_baja = [(1.1, ys[0]), (1.1, 38.6)]+der[::-1]
    perfil(t.core, s, ('Glass', '1b232a'), hoja_baja, .05, .8)
    for a, b in zip([(1.1, 38.6), (1.1, ys[0])]+der, [(1.1, ys[0])]+der):
        t.mid.tube(BLANCO, [s.at(*a, .82), s.at(*b, .82)], .08, 4)
    for y in [y for y in filas if ys[0] < y < 38]:
        s.box(('Metal', '4d5a63'), 1.2, W-.7+curva(y), y-.05, y+.05, .8, .86, t.near)
    for k in range(1, 10):
        u = 1.1+(W-1.7)*k/10
        s.box(('Metal', '3a464f'), u-.03, u+.03, ys[0]+.1, 38.5, .8, .85, t.near)
    s.panel(('Metal', 'd6d5cf'), 7.6, 11.4, 24, 28.2, .84, .3)
    s.panel(('Metal', 'd3d6d6'), 4, 14.6, 17.6, 19.4, .84, .2)
    q = [(t.base, 4.7, 7.1), (4, 4.4, 6.6), (8.4, 3.6, 6.1), (13, 2, 5.1), (18, .7, 4.7), (23.5, 0, 4.6)]
    pts = [(W+a, y) for y, a, _ in q]+[(W+b, y) for y, _, b in q[::-1]]
    perfil(t.core, s, PANEL, pts, -.5, 1.2)
    for y, a, b in q[1:-1]:
        s.box(('Metal', '7f8485'), W+a+.03, W+b-.03, y-.03, y+.03, 1.2, 1.24, t.near)
    # Lobby under the sheet, set well back, with a car entrance on the right.
    s.quad(('Concrete', '5f6466'), 0, W, soffit-.61, soffit-.6, -2.6)
    t.core.face(('Concrete', '77797a'), s.at(0, soffit-.6, -2.6), s.at(0, soffit-.6, .05), s.at(W, soffit-.6, .05), s.at(W, soffit-.6, -2.6))
    s.quad(HUECO, 0, W+4.9, t.base, soffit, -2.62)
    s.box(PANEL, 9.9, 11.3, t.base, soffit-.6, -2.6, -.3)
    vitrina(t, s, .3, 9.9, .05, soffit-.7, -2.5, ('Glass', '4a6066'), 7, ACERO, (.35, .7))
    for k in range(7):
        s.box(('Metal', '30373b'), 11.5, W-.1, 3.6+k*.68, 3.8+k*.68, -2.55, -2.45, t.near)
    # Roof, the set-back sign box, then the sail along the middle plane and its fin.
    t.techo(nucleo, alto, 1, ('Metal', '2b353c'), GRAVA, 0)
    cima = ring(zona(s, (2.9, -1.6), (W-2.9, -1.6), (W-2.9, 1.6-L), (2.9, 1.6-L)))
    t.muro(('Metal', '262f36'), cima, alto, caja)
    t.tapa(GRAVA, Polygon(cima), caja)
    t.faja(('Metal', '262f36'), cima, caja-.05, caja+.9, .1, -.25, closed=True)
    # One plain stair head. No capture shows the rest of this roof.
    s.box(('Metal', 'b9bdbb'), W/2-2.6, W/2+2.6, caja, caja+3, -41, -35, back=True)
    t.montantes(('Metal', '3a464e'), cima, alto+1, caja, 2, .08, .08)
    for f in (t.cara(60, cima), t.cara(240, cima)):
        f.panel(('Metal', 'cdd2d3'), f.width*.14, f.width*.86, alto+2, alto+4, .05, .15)
    eje = lambda d, y, o: s.at(W/2+o, y, d)
    fondo = -L*.52
    for o, giro in ((-.18, 1), (.18, -1)):
        cara = [eje(-.2, caja, o), eje(fondo, caja, o), eje(-.2, punta, o)]
        t.core.face(VELA, *(cara if giro > 0 else cara[::-1]))
    t.core.face(BLANCO, eje(-.2, punta, -.18), eje(fondo, caja, -.18), eje(fondo, caja, .18), eje(-.2, punta, .18))
    for k in range(1, 8):
        x = -.2+(fondo+.2)*k/8
        y = punta-(punta-caja)*k/8
        t.near.tube(ACERO, [eje(x, caja, 0), eje(x, y, 0)], .24, 4)
        t.near.tube(ACERO, [eje(-.2, y, 0), eje(-.2+(fondo+.2)*(1-(y-caja)/(punta-caja)), y, 0)], .23, 4)
    s.box(VELA, W/2-.75, W/2+.75, 178, punta, 0, 1.1, back=True)
    for a, b in ((W/2-.8, W/2-.68), (W/2+.68, W/2+.8)):
        s.box(BLANCO, a, b, 178, punta+.1, .95, 1.16, t.mid, True)
    for k in range(13):
        s.box(BLANCO, W/2-.75, W/2+.75, 178+k*4.05, 178.14+k*4.05, 1.1, 1.14, t.near)


def torre_bandas(ref='w336197244', parte='w1363457686'):
    """Pale blue tower with two rounded corners over seven glass bands split by
    black recesses, all on a set-back granite ground floor."""
    t = Torre(ref, 'Torre de las bandas')
    soffit, bajo, medio, alto = 9.9, 37.6, 42.4, 122
    AZUL, ESPEJO, BANDA = ('Glass', '7aa0bf'), ('Glass', '7ca3bb'), ('Metal', '22272a')
    GRANITO = ('Concrete', '857666')
    s, w, e, n = [t.cara(b) for b in (146, 236, 56, 326)]
    p = ring(t.points)
    sur, este = w.at(w.width, 0)[:2], s.at(s.width, 0)[:2]
    junto = lambda line, *qs: {k for k, x in enumerate(line) if min(dist(x, q) for q in qs) < .6}
    bloque = redondo(p, {k: 3.6 for k in junto(p, sur, este)}, 5)
    grada = ring(zona(s, (0, 0), (s.width-4.3, 0), (s.width-4.3, -w.width), (0, -w.width)))
    g_este = zona(s, (s.width-4.3, 0))[0]
    grada = redondo(grada, {k: 3.6 for k in junto(grada, sur, g_este)}, 5)
    shaft = ring(scene.data[parte]['points'][:-1])
    f = t.cara(146, shaft)
    fs, fe = f.at(0, 0)[:2], f.at(f.width, 0)[:2]
    fuste = redondo(shaft, {k: 2.2 for k in junto(shaft, fs, fe)}, 4)
    # Bands: mirror glass, each one parted from the next by a black recess.
    cortes = [18.4, 22.4, 26.5, 30.5, 34.5]
    def banda(line, y0, y1):
        t.muro(ESPEJO, line, y0, y1)
        line = sin_cara(line, 326)
        t.faja(('Metal', '4a585f'), line, y0, y0+.14, .07, 0, t.near, False)
        t.faja(('Metal', '4a585f'), line, y1-.14, y1, .07, 0, t.near, False)
        h = y0+1.25
        while h < y1-.5:
            t.linea(('Metal', '5d6f78'), line, h, h+.07, .04, t.near, False)
            h += 1.25
        t.montantes(('Metal', '5d6f78'), line, y0, y1, 1.35, .06, .07, closed=False)
        h = y0+.2
        while h < y1-.5:
            t.reflejos(('557c94', '6a92aa', '8fb5c9', 'a8c8d6'), line, [(h, min(h+1.2, y1-.2))], 1.35, False)
            h += 1.25
    hundido = fuera(bloque, -.75)
    limites = [soffit]+[y for c in cortes for y in (c-.45, c+.45)]+[bajo]
    for y0, y1 in zip(limites[::2], limites[1::2]):
        banda(bloque, y0, y1)
    for c in cortes:
        t.muro(BANDA, hundido, c-.45, c+.45)
        anillo = Polygon(bloque).difference(Polygon(hundido))
        t.tapa(BANDA, anillo, c-.45)
        t.tapa(BANDA, anillo, c+.45, down=True)
    t.techo(bloque, bajo, .5, ('Metal', '4a585f'), GRAVA, 0, Polygon(grada))
    t.muro(BANDA, fuera(grada, -.75), bajo, 39)
    t.tapa(BANDA, Polygon(grada).difference(Polygon(fuera(grada, -.75))), 39, down=True)
    banda(grada, 39, medio)
    t.techo(grada, medio, .9, ESPEJO, GRAVA, 0, Polygon(fuste))
    t.tapa(('Concrete', '9c9992'), Polygon(bloque), soffit, down=True)
    t.faja(('Concrete', 'd5d2ca'), bloque, soffit-.5, soffit-.02, -.1, -.5)
    # Pale parking wall to the next lot, and the plain rear wall.
    E = e.width
    holes = [(u, u+10.4, c-.95, c+1.15) for c in cortes for u in (4.8, 16.6, 28.4, 40.2)]
    e.wall(('Concrete', '9ea2a3'), 3.8, E, t.base, bajo+.5, holes, .45, .39)
    e.box(('Concrete', '9ea2a3'), 3.8, E, bajo+.3, bajo+.5, .02, .46, t.core, True)
    e.box(('Concrete', '9ea2a3'), E-.1, E+.01, t.base, bajo+.5, .02, .46, t.core, True)
    for k in range(1, 9):
        e.quad(('Concrete', '7f8385'), 3.9, E, 2+k*1.9, 2.05+k*1.9, .465, t.near)
    for k in range(1, 13):
        e.quad(('Concrete', '7f8385'), 3.8+k*3.9, 3.85+k*3.9, t.base, 17.3, .465, t.near)
    for h in holes:
        e.quad(HUECO, *h, .06)
        for k in (.45, .85):
            e.box(ACERO, h[0], h[1], h[2]+k, h[2]+k+.06, .36, .42, t.near)
        for u in (h[0]+5.2,):
            e.box(('Concrete', 'aeb1af'), u-.15, u+.15, h[2], h[3], .07, .34, t.near)
    e.box(('Concrete', 'b7bab8'), 3.55, 3.8, t.base, bajo+.5, .02, .6, t.mid, True)
    # Granite ground floor set back under the bands.
    adentro = ring(Polygon(p).buffer(-3.3, join_style='mitre').exterior.coords[:-1])
    t.muro(GRANITO, adentro, t.base, soffit)
    wi, si = t.cara(236, adentro), t.cara(146, adentro)
    for f, sitios in ((wi, ((1.2, 7.2), (8.6, 15), (33.5, 40), (41.6, 48.5))), (si, ((1.4, 9.2), (10.8, 18.6)))):
        for a, b in sitios:
            f.box(('Concrete', '74675a'), a-.25, b+.25, 1.15, 1.35, 0, .25, t.mid, True)
            vitrina(t, f, a, b, 1.35, 7.4, .04, ('Glass', '333a3b'), round((b-a)/1.15), ('Metal', '2d2825'), (.5,))
        for k in range(1, int(f.width/2.6)):
            f.quad(('Concrete', '6b6054'), k*2.6, k*2.6+.035, t.base, soffit, .014, t.near)
        for y in (2.9, 5.6, 8.1):
            f.quad(('Concrete', '6b6054'), 0, f.width, y, y+.035, .013, t.near)
    wi.quad(HUECO, 17.5, 31.5, .75, 6.9, .02)
    vitrina(t, wi, 18, 31, .75, 6.6, .08, ('Glass', '4a4238'), 9, ('Metal', '2d2825'), (.45, .72))
    for f in (w, s):
        m = round(f.width/7.4)
        for k in range(m):
            q = f.at(1.9+(f.width-3.8)*k/max(1, m-1), 0, -1.7)[:2]
            t.mid.post(('Metal', '2f2b2a'), q, q, t.floor+t.base, t.floor+soffit, .5, .5, 14)
            t.near.post(('Concrete', '6e6256'), q, q, t.floor+t.base, t.floor+.55, .62, .62, 14)
    for k in range(5):
        wi.box(('Concrete', 'a89b89'), 16-k*.35, 33+k*.35, t.base, .74-k*.16, 0, 1.3+k*.4, t.mid, True)
    for f, sitios in ((w, ((4.5, 14.5), (38.5, 51))), (s, ((3.5, 10), (12.5, 20)))):
        for a, b in sitios:
            jardinera(t, f, a, b, -1.1, .5, 1.05, ('Concrete', 'aa9c8a'), 1.5)
    # Entrance canopy on struts along the side street, under the glass bands.
    c0, c1 = 13, 41
    w.box(('Metal', '2a3033'), c0, c1, 6.7, 7, -3.2, 2.45, t.core, True)
    for k in range(15):
        u = c0+.2+(c1-c0-.4)*k/14
        w.box(NEGRO, u-.05, u+.05, 6.45, 6.7, -3.1, 2.4, t.near)
        if k % 2 == 0:
            t.mid.tube(NEGRO, [w.at(u, 7, 2.3), w.at(u, soffit+.5, .1)], .065, 5)
    t.mid.tube(NEGRO, [w.at(c0, 8.45, 1.25), w.at(c1, 8.45, 1.25)], .05, 5)
    s.panel(('Metal', '2f5f9e'), 7.5, 18.5, 13.2, 14.9, .1, .14)
    # Shaft.
    t.muro(AZUL, fuste, medio, alto)
    vista = sin_cara(fuste, 326)
    hoja = (alto-medio)/20
    filas = [medio+hoja*k for k in range(20)]
    for y in filas[1:]:
        t.linea(('Metal', '4d6f8a'), vista, y-.1, y+.1, .05, closed=False)
        t.faja(('Metal', '4d6f8a'), vista, y-.06, y+.06, .15, .05, t.near, False)
    for y in filas:
        for k in (1, 2):
            t.linea(('Metal', '5f819b'), vista, y+hoja*k/3-.03, y+hoja*k/3+.03, .04, t.near, False)
    t.montantes(('Metal', '5f819b'), vista, medio, alto, 1.35, .06, .08, closed=False)
    t.reflejos(('628aa9', '6d94b3', '87abc8', '97b8d1'), vista, [(y+.15, y+hoja-.15) for y in filas], 1.35, False)
    fs, fe = t.cara(146, shaft), t.cara(56, shaft)
    # Darker bay with a pale grid to the north-east, and a slit beside the south corner.
    ws = t.cara(236, shaft)
    ws.box(('Glass', '1d262d'), ws.width-3.3, ws.width-2.6, medio, alto, 0, .17, t.core)
    fe.box(('Glass', '35434f'), 2.4, 19.6, medio, alto, 0, .17, t.core)
    fe.box(('Metal', 'bccbd5'), 2.15, 2.4, medio, alto, 0, .4, t.mid)
    for k in range(1, 13):
        fe.box(('Metal', '8798a4'), 2.4+17.2*k/13-.04, 2.4+17.2*k/13+.04, medio, alto, .17, .29, t.near)
    for y in filas:
        for k in range(3):
            fe.box(('Metal', '8798a4'), 2.4, 19.6, y+hoja*k/3-.04, y+hoja*k/3+.04, .17, .27, t.near if k else t.mid)
        t.nubes(('25313a', '2d3944', '40505d', '4b5d6b'), fe.at(19.6, 0, .19)[:2], fe.at(2.4, 0, .19)[:2], y+.1, y+hoja-.1, 13)
    fe.box(('Glass', '222c34'), 20, 23.4, filas[6]+.3, filas[7]-.4, 0, .17, t.mid)
    for k in range(5):
        fe.box(('Metal', '55656f'), 20.1, 23.3, filas[6]+.6+k*.6, filas[6]+.75+k*.6, .17, .22, t.near)
    t.techo(fuste, alto, 1.8, ('Metal', '8ba9bf'), GRAVA, 0)
    t.prisma(('Concrete', 'b9bcbb'), zona(fs, (6, -10), (16, -10), (16, -22), (6, -22)), alto, alto+1.7)
    q = fs.at(1.6, 0, -1.6)[:2]
    t.near.post(ACERO, q, q, t.floor+alto, t.floor+alto+6, .09, .03, 6)


for modelar in (torre_hombros, torre_vela, torre_bandas):
    modelar()
scene.build('three towers on the west half of Calle 50', limit=150000, far_limit=5800)
