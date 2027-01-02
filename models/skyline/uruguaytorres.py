# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Torres junto a Calle Uruguay: Waldorf Astoria, Las Palmeras,
Twin Towers, edificio Banistmo y Hotel Terranova.

Mapped: the five footprints and the storey tags come from OpenStreetMap.
Measured: storey pitch, band and window positions, setbacks and total heights
were read by projecting open Mapillary captures onto the mapped corners. The
error is about 5 percent, and 10 percent for Twin Towers and Terranova.
Estimated: recess depths and lobby interiors. Faces and roofs that no capture
shows stay plain, with the wall and window rhythm of the nearest seen face.
Signs are left out.
"""
from math import cos, dist, hypot, pi, sin, tau
from pathlib import Path
import sys

from shapely import Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, polygons, shift
from street_fronts import Front, shade

scene = Scene(__file__, 1604)
rng = scene.rng
BLANCO, CREMA = ('Concrete', 'eceae4'), ('Concrete', 'd8cebc')
VIDRIO, HUECO = ('Glass', '33444a'), ('Glass', '1d2325')
MARCO, ALUMINIO, ACERO = ('Metal', 'd9dcda'), ('Metal', '8d9294'), ('Metal', '4b4f52')
AZOTEA = ('Concrete', '9a978f')


class Torre:
    """Named parts and finished floor of one mapped footprint."""
    def __init__(self, ref, name):
        self.ref, self.ring = ref, [tuple(p) for p in scene.data[ref]['points'][:-1]]
        self.core = scene.part('Edificios', f'{name} · {ref}')
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near Detalle {name} · {ref}')
        heights = [scene.walk_y(*p) for p in self.ring]
        self.floor = (min(heights)+max(heights))/2
        self.base = min(heights)-.5-self.floor
        scene.counts['edificios'] += 1

    def frente(self, left, right, part=None):
        """Front between two plan points, left and right as seen from outside."""
        return Front(part or self.core, self.near, right, left, self.floor)

    def contorno(self, points, part=None, close=True):
        """Fronts of a plan ring given left to right as seen from outside."""
        ends = points[1:]+points[:1] if close else points[1:]
        return [self.frente(p, q, part) for p, q in zip(points, ends)]

    def tapa(self, part, color, points, y, under=False):
        for poly in polygons(Polygon(points).buffer(0)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                if ((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) < 0) != under:
                    q, r = r, q
                part.face(color, *[(*c, self.floor+y) for c in (p, q, r)])

    def prisma(self, part, color, points, y0, y1, foot=True, top=None):
        ring = list(orient(Polygon(points).simplify(.002), 1).exterior.coords)[:-1]
        for p, q in zip(ring, ring[1:]+ring[:1]):
            part.face(color, (*p, self.floor+y0), (*q, self.floor+y0), (*q, self.floor+y1), (*p, self.floor+y1))
        self.tapa(part, top or color, ring, y1)
        if foot:
            self.tapa(part, color, ring, y0, True)

    def pretil(self, part, color, points, y0, y1, t=.2, cap=None):
        """Parapet along a closed plan ring."""
        outer = orient(Polygon(points), 1)
        inner = outer.buffer(-t, join_style='mitre')
        for a, b in zip(outer.exterior.coords, outer.exterior.coords[1:]):
            part.face(color, (*a, self.floor+y0), (*b, self.floor+y0), (*b, self.floor+y1), (*a, self.floor+y1))
        for a, b in zip(inner.exterior.coords, inner.exterior.coords[1:]):
            part.face(color, (*b, self.floor+y0), (*a, self.floor+y0), (*a, self.floor+y1), (*b, self.floor+y1))
        for tri in get_parts(constrained_delaunay_triangles(outer.difference(inner))):
            p, q, r = tri.exterior.coords[:3]
            if (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) < 0:
                q, r = r, q
            part.face(cap or color, *[(*c, self.floor+y1) for c in (p, q, r)])


class Plano:
    """Local plan axes: u along the first direction, d along the second."""
    def __init__(self, origin, along, inward):
        self.o, self.a, self.b = origin, axis(origin, along), axis(origin, inward)

    def __call__(self, u, d):
        return self.o[0]+self.a[0]*u+self.b[0]*d, self.o[1]+self.a[1]*u+self.b[1]*d

    def caja(self, u0, u1, d0, d1):
        """Rectangle, left to right as seen from outside on each side."""
        return [self(u0, d0), self(u1, d0), self(u1, d1), self(u0, d1)]


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True, bajo=True, alto=True):
    """Front, top, underside and ends of a projecting band."""
    if alto:
        part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    if bajo:
        part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    f.quad(color, u0, u1, y0, y1, d1, part)
    if lados:
        part.face(color, f.at(u0, y0, d1), f.at(u0, y0, d0), f.at(u0, y1, d0), f.at(u0, y1, d1))
        part.face(color, f.at(u1, y0, d0), f.at(u1, y0, d1), f.at(u1, y1, d1), f.at(u1, y1, d0))


def inglete(path, out):
    """Plan path pushed outward with mitred corners. Path runs left to right as seen from outside."""
    lines = []
    for p, q in zip(path, path[1:]):
        a = axis(p, q)
        n = (-a[1], a[0])
        lines.append(((p[0]+n[0]*out, p[1]+n[1]*out), a))
    res = [lines[0][0]]
    for ((x, z), a), ((u, w), b) in zip(lines, lines[1:]):
        det = a[0]*b[1]-a[1]*b[0]
        k = ((u-x)*b[1]-(w-z)*b[0])/det if abs(det) > 1e-6 else 0
        res.append((x+a[0]*k, z+a[1]*k) if abs(det) > 1e-6 else (u, w))
    (x, z), a = lines[-1]
    size = dist(path[-2], path[-1])
    return res+[(x+a[0]*size, z+a[1]*size)]


def cornisa(t, part, color, path, y0, y1, d0, d1, lados=True, dentro=False):
    """Continuous band along a plan path, mitred at the corners."""
    lo, hi = t.floor+y0, t.floor+y1
    inn, out = inglete(path, d0), inglete(path, d1)
    for p, q, u, v in zip(out, out[1:], inn, inn[1:]):
        part.face(color, (*q, lo), (*p, lo), (*p, hi), (*q, hi))
        part.face(color, (*q, hi), (*p, hi), (*u, hi), (*v, hi))
        part.face(color, (*p, lo), (*q, lo), (*v, lo), (*u, lo))
        if dentro:
            part.face(color, (*u, lo), (*v, lo), (*v, hi), (*u, hi))
    if lados:
        part.face(color, (*out[0], lo), (*inn[0], lo), (*inn[0], hi), (*out[0], hi))
        part.face(color, (*inn[-1], lo), (*out[-1], lo), (*out[-1], hi), (*inn[-1], hi))


def junta(f, color, u0, u1, y, h=.035, d=0, part=None):
    f.quad(color, u0, u1, y-h/2, y+h/2, d+.014, part or f.near)


def raya(f, color, u, y0, y1, w=.035, d=0, part=None):
    f.quad(color, u-w/2, u+w/2, y0, y1, d+.014, part or f.near)


def pila(rows, u0, u1, color=None, vidrio=VIDRIO, marco=MARCO, cols=2, reveal=.22, trav=(), tela=.3):
    """Window stack: rows of (sill, head) between two u."""
    return dict(rows=rows, u=(u0, u1), color=color, vidrio=vidrio, marco=marco, cols=cols, reveal=reveal, trav=trav, tela=tela)


def muro(t, f, color, u0, u1, y0, y1, pilas=(), d=0, huecos=(), part=None):
    """Wall with window stacks. Each stack is one tall recess in the far mesh.
    Spandrels close it between the storeys in the middle mesh."""
    tall = [(*p['u'], p['rows'][0][0], p['rows'][-1][1]) for p in pilas]
    f.wall(color, u0, u1, y0, y1, tall+[tuple(h) for h in huecos], d, .22, part=part)
    for p, h in zip(pilas, tall):
        e = d-p['reveal']
        f.quad(p['vidrio'], *h, e, part)
        if p['reveal'] > .22:
            f.recess(color, *h, e, d-.22, part)
        for (_, a), (b, _) in zip(p['rows'], p['rows'][1:]):
            banda(t.mid, f, p['color'] or color, h[0], h[1], a, b, e, d, False)
        if p['marco']:
            for a, b in p['rows']:
                for i in range(p['cols']+1):
                    u = min(h[1]-.05, max(h[0], h[0]+(h[1]-h[0])*i/p['cols']-.025))
                    f.quad(p['marco'], u, u+.05, a, b, e+.03, t.near)
                banda(t.near, f, p['color'] or color, h[0]-.06, h[1]+.06, a-.07, a, d, d+.07)
                if rng.random() < p['tela']:
                    # Curtain drawn over part of the opening.
                    u, w = h[0]+.06, (h[1]-h[0]-.12)*rng.choice((.35, .5, 1))
                    u += rng.choice((0, h[1]-h[0]-.12-w))
                    f.quad(('Concrete', rng.choice(('b9b2a3', 'a79f92', '8f8b84'))), u, u+w, a+.05, b-.05, e+.014, t.near)
                for y in (a, *[a+(b-a)*k for k in p['trav']], b-.05):
                    f.quad(p['marco'], h[0], h[1], y, y+.05, e+.034, t.near)


def pisos(first, pitch, n, sill, head):
    return [(first+pitch*i+sill, first+pitch*i+head) for i in range(n)]


def reflejos(t, f, tonos, u0, u1, y0, y1, du, dy, d, parte=.25):
    """Panes of a curtain wall that read lighter or darker than the rest."""
    n, m = max(1, round((u1-u0)/du)), max(1, round((y1-y0)/dy))
    for i in range(n):
        for j in range(m):
            if rng.random() < parte:
                f.quad(('Glass', rng.choice(tonos)), u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n, y0+(y1-y0)*j/m, y0+(y1-y0)*(j+1)/m, d+.014, t.near)


def ventana(t, f, u0, u1, y0, y1, d, glass=VIDRIO, frame=MARCO, cols=2, rows=1, part=None):
    """Framed pane in front of a wall, for openings that sit in a recess."""
    f.quad(glass, u0, u1, y0, y1, d+.02, part or t.mid)
    for i in range(cols+1):
        u = min(u1-.05, max(u0, u0+(u1-u0)*i/cols-.025))
        f.quad(frame, u, u+.05, y0, y1, d+.045, t.near)
    for j in range(rows+1):
        y = min(y1-.05, max(y0, y0+(y1-y0)*j/rows-.025))
        f.quad(frame, u0, u1, y, y+.05, d+.05, t.near)


def reticula(t, f, color, u0, u1, y0, y1, du, dy, d, w=.06, part=None):
    """Mullion grid in front of a curtain wall."""
    n, m = max(1, round((u1-u0)/du)), max(1, round((y1-y0)/dy))
    for i in range(n+1):
        u = min(u1-w, max(u0, u0+(u1-u0)*i/n-w/2))
        f.quad(color, u, u+w, y0, y1, d+.03, part or t.near)
    for j in range(m+1):
        y = min(y1-w, max(y0, y0+(y1-y0)*j/m-w/2))
        f.quad(color, u0, u1, y, y+w, d+.045, part or t.near)


def baranda(t, f, color, u0, u1, y, high, d, step=.16):
    """Light bar railing."""
    for a, b in ((high-.05, high), (.06, .1)):
        f.quad(color, u0, u1, y+a, y+b, d+.012, t.near)
    t.near.face(color, *[f.at(u, y+high, e) for u, e in ((u0, d-.04), (u1, d-.04), (u1, d+.012), (u0, d+.012))])
    n = max(1, round((u1-u0)/step))
    for i in range(1, n):
        u = u0+(u1-u0)*i/n
        f.quad(color, u-.011, u+.011, y+.1, y+high-.05, d, t.near)


def aire(t, f, u, y, d=0):
    """Wall condenser with its fan opening."""
    banda(t.near, f, ('Metal', 'd3d4cf'), u, u+.8, y, y+.55, d+.06, d+.38)
    f.quad(('Metal', '4d5355'), u+.08, u+.5, y+.06, y+.49, d+.394, t.near)


def equipo(t, plano, u, d, y, a=1.2, b=.9, h=1.1, color=('Metal', 'c3c5c0')):
    t.prisma(t.near, color, plano.caja(u, u+a, d, d+b), y+.15, y+h, False)
    t.prisma(t.near, ('Metal', '5a5f61'), plano.caja(u+.15, u+a-.15, d+.15, d+b-.15), y+h-.1, y+h+.06, False)


def columna(t, part, color, c, y0, y1, r, tip=None, sides=12):
    part.post(color, c, c, t.floor+y0, t.floor+y1, r, r if tip is None else tip, sides)


def hoja(part, c, yaw, lean, s, tone):
    a, k = (cos(yaw)*s/2, sin(yaw)*s/2), s/2
    up = (-sin(yaw)*sin(lean)*k, cos(yaw)*sin(lean)*k, cos(lean)*k)
    part.face(('Foliage', tone, 'leaf'), *[(c[0]+i*a[0]+j*up[0], c[1]+i*a[1]+j*up[1], c[2]+j*up[2]) for i, j in
                                           ((1, -1), (-1, -1), (-1, 1), (1, 1))], uv=[(s, 0), (0, 0), (0, s), (s, s)])


def mata(t, x, z, y, r, h, n=14, tones=('44692d', '365a28', '567c36')):
    """Loose shrub: small dark core with leaf cards."""
    t.mid.post(('Foliage', '27391f'), (x, z), (x, z), y-.05, y+h*.6, r*.55, r*.3, 6)
    for _ in range(n):
        a, e, v = rng.uniform(0, tau), rng.uniform(.3, 1), rng.uniform(.15, 1)
        hoja(t.near, (x+cos(a)*r*e, z+sin(a)*r*e, y+h*v*.85), rng.uniform(0, pi), rng.uniform(-.6, .6), rng.uniform(.5, .85), rng.choice(tones))


def fronda(part, p, yaw, length, rise, drop, w, tone):
    """Arching palm frond from p."""
    pts = [(p[0]+cos(yaw)*length*s, p[1]+sin(yaw)*length*s, p[2]+rise*sin(pi*min(1, s*1.15))-drop*s*s) for s in (0, .3, .62, 1)]
    side = -sin(yaw)*w, cos(yaw)*w
    run = 0
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        size = dist(a, b)
        for k in (1, -1):
            quad = [(*a[:2], a[2]), (*b[:2], b[2]), (b[0]+side[0]*k, b[1]+side[1]*k, b[2]-.1), (a[0]+side[0]*k, a[1]+side[1]*k, a[2]-.1)]
            part.face(('Foliage', tone, 'palm'), *quad, uv=[(run, 0), (run+size, 0), (run+size, w*k), (run, w*k)])
        run += size


def areca(t, x, z, high, along, canes=11):
    """Clump of cane palms splayed along a wall."""
    y = scene.walk_y(x, z)-.05
    for i in range(canes):
        k = (i+.5)/canes*2-1+rng.uniform(-.1, .1)
        h, side = high*rng.uniform(.74, 1), rng.uniform(-.35, .35)
        def punto(v, w): return x+along[0]*v-along[1]*w, z+along[1]*v+along[0]*w
        foot, half, head = punto(k*.45, side*.5), punto(k*1, side*.8), punto(k*2.3, side)
        t.near.tube(('Foliage', '5f5a40', 'bark'), [(*foot, y), (*half, y+h*.5), (*head, y+h)], [.055, .045, .03], 4)
        for v in range(7):
            fronda(t.near, (*head, y+h), tau*v/7+rng.uniform(-.3, .3), rng.uniform(.85, 1.12), .5, .6, .3, rng.choice(('3f6128', '34552a', '4d7232')))
    mata(t, x, z, y, 1, 1.5, 12)


def waldorf(ref='w146804084'):
    """Cream slab tower with twin brown pylons, on a blank nine-level parking podium."""
    t = Torre(ref, 'Torre crema con pilones pardos')
    nw, sw, se, ne = t.ring
    P = Plano(ne, nw, se)
    W, D = dist(ne, nw), dist(ne, se)
    PARDO, GRIS, COBRE = ('Concrete', '6d5750'), ('Concrete', 'a29b91'), ('Metal', 'b5835a')
    ESPEJO, CINTA = ('Glass', '7ea2c0'), ('Glass', '2f5069')
    PANO, LINEA = ('Glass', '476a80'), ('Concrete', 'b9ab97')
    podio, techo, corona = 29.8, 119, 123.6
    # Podium. North is blank; the two flanks carry louvred slots by the street.
    n, w, s, e = t.contorno(P.caja(0, W, 0, D))
    n.wall(CREMA, 0, W, t.base, podio)
    for y in (5.8, 11.6, 17.4, 23.4):
        junta(n, LINEA, 0, W, y)
    for f, flip in ((w, False), (e, True)):
        # u measured from the south street corner on both flanks.
        def q(a, b): return (a, b) if flip else (D-b, D-a)
        ranura, zanja = q(5.2, 6.4), q(.7, 1.7)
        holes = [(*ranura, 4, 27.8), (*zanja, 3.4, 27.8)]
        f.wall(CREMA, 0, D, t.base, podio, holes, 0, .9)
        for h in holes:
            f.quad(('Metal', '3a2f2b'), *h, -.9)
            for y in range(6):
                lo = h[2]+(h[3]-h[2])*y/6
                banda(t.mid, f, CREMA, h[0], h[1], lo, lo+.25, -.9, 0, False)
                for k in range(9):
                    v = lo+.4+k*.41
                    t.near.face(('Metal', '7a6355'), f.at(h[1], v, -.1), f.at(h[0], v, -.1), f.at(h[0], v+.3, -.45), f.at(h[1], v+.3, -.45))
        a, b = q(1.7, 5.2)
        banda(t.core, f, CREMA, a, b, 7.6, podio, 0, .55)
        f.quad(('Glass', '2a2523'), a+.1, b-.1, .2, 7.4, .02, t.mid)
        banda(t.mid, f, CREMA, a, b, t.base, 3.4, 0, .5)
        for y in (11.6, 17.4, 23.4):
            junta(f, LINEA, *((6.4, D) if flip else (0, D-6.4)), y)
    banda(t.mid, w, COBRE, D-3.2, D-2.85, 30.1, 34.9, 0, .6)
    t.tapa(t.core, AZOTEA, P.caja(0, W, 0, D), podio-.4)
    # Terrace over the podium: grey enclosure to the east, steel screen to the west.
    t.prisma(t.core, GRIS, P.caja(.05, 20, .05, 4.4), podio-.35, 34.3)
    t.pretil(t.mid, GRIS, P.caja(0, 11.3, 4.5, D), podio-.4, 31.7, .25)
    baranda(t, t.frente(P(.2, D), P(.2, 4.5)), ACERO, 0, D-4.5, 31.7, 1.1, 0, .9)
    oeste = t.frente(P(31.5, 0), P(W, 0)), t.frente(P(W, 0), P(W, 4.9))
    for f in oeste:
        banda(t.mid, f, ('Glass', '3f5a63'), 0, f.width, podio, 31, -.18, 0)
        k = max(1, round(f.width/4.6))
        for i in range(k+1):
            banda(t.mid, f, MARCO, max(0, f.width*i/k-.1), max(.1, f.width*i/k), 31, 33.3, -.14, -.02)
        for y in (31, 33.2):
            banda(t.mid, f, MARCO, 0, f.width, y, y+.1, -.14, -.02)
    t.prisma(t.mid, ('Metal', '3a3b3a'), P.caja(31.6, W-.2, .3, 4.6), 33.3, 33.4)
    n.quad(CREMA, 20, 31.5, podio, podio+.35, -.01, t.mid)
    for u in (21.5, 23.2, 25, 28.2):
        equipo(t, P, u, 1.2, podio-.35, 1.3, 1, 1.5)
    # Shaft. Row centres carry two taller service floors seen in the captures.
    u0, d0 = 11.5, 5
    N, O, S, E = t.contorno(P.caja(u0, W, d0, D))
    A, B = N.width, O.width
    filas = [62.6, 65.5, 69.2, 72.1, 75.8, 78.7]+[81.6+2.9*i for i in range(10)]
    chicas = [110.7, 113.6]
    ventanas = [(y-.75, y+.75) for y in filas]
    # North face, east strip: glazed shaft, blue collar, bedroom windows.
    bajos = [(31.2+2.94*i, 33.85+2.94*i) for i in range(7)]
    muro(t, N, CREMA, 0, 6.7, podio-.4, 52.6, [pila(bajos, .45, 6.1, vidrio=PANO, cols=1, reveal=.5, tela=0)], 0)
    muro(t, N, CREMA, 0, 6.7, 52.6, techo, [pila(ventanas, .5, 2.1, vidrio=('Glass', '3b4658'), reveal=.25)], 0)
    for a, b in ((5.6, 6.7), (25.3, 26.4)):
        t.prisma(t.core, GRIS, P.caja(u0+a, u0+b, d0-(.6 if a > 9 else 0), d0+3), techo+.8, techo+2.4, False)
    for y0, y1 in ((52.6, 55.5), (55.6, 58.6)):
        banda(t.core, N, CINTA, -1.5, 6.6, y0, y1, 0, 1.3, True)
    junta(N, ('Metal', '8fa3b0'), -1.5, 6.6, 55.55, .1, 1.3, t.mid)
    for i in range(1, 7):
        raya(N, ('Metal', '20384b'), -1.5+i*8.1/7, 52.6, 58.6, .05, 1.3)
    # West strip: the upper wall stands proud over a taller glazed shaft.
    bajos = [(31.2+2.85*i, 33.75+2.85*i) for i in range(10)]
    muro(t, N, CREMA, 25.3, A, podio-.4, 60.2, [pila(bajos, 27.5, A-.25, vidrio=PANO, cols=1, reveal=.5, tela=0)], 0)
    muro(t, N, CREMA, 25.3, A, 60.2, techo, [pila(ventanas, 31, 32.7, vidrio=('Glass', '3b4658'), reveal=.25)], .6)
    t.core.face(CREMA, *[N.at(u, 60.2, d) for u, d in ((25.3, .6), (A, .6), (A, 0), (25.3, 0))])
    t.core.face(CREMA, N.at(A, 60.2, 0), N.at(A, 60.2, .6), N.at(A, techo, .6), N.at(A, techo, 0))
    for y in chicas:
        for a, d in ((.9, 0), (31.5, .6)):
            N.quad(HUECO, a, a+.55, y-.28, y+.28, d+.016, t.mid)
    for y in filas+chicas:
        for a, d in ((5.5, 0), (27, .6)):
            N.quad(('Concrete', '7c7468'), a, a+.14, y-.07, y+.07, d+.014, t.near)
    # Brown pylons with pale panel joints, and the recess with service ledges.
    for a, b in ((6.7, 14.3), (18.3, 25.3)):
        N.quad(PARDO, a, b, podio-.4, corona, 1)
        for u, v in ((a, 1), (b, -1)):
            pts = [N.at(u, podio-.4, 0), N.at(u, corona, 0), N.at(u, corona, 1), N.at(u, podio-.4, 1)]
            t.core.face(PARDO, *(pts if v > 0 else pts[::-1]))
        t.prisma(t.core, PARDO, P.caja(u0+a, u0+b, d0-1, d0+4.5), techo, corona, False)
        for i in range(15):
            junta(N, ('Concrete', '9b877d'), a, b, 33.6+5.8*i+(1.2 if a > 10 else 0), .06, 1)
    N.wall(CREMA, 14.3, 18.3, podio-.4, 61.6, d=-.35)
    N.quad(('Concrete', '4a3f3b'), 14.3, 18.3, 61.6, 109, -1.6)
    for u, v in ((14.3, 1), (18.3, -1)):
        pts = [N.at(u, podio-.4, -1.6), N.at(u, corona-2, -1.6), N.at(u, corona-2, 0), N.at(u, podio-.4, 0)]
        t.core.face(PARDO, *(pts if v < 0 else pts[::-1]))
    N.quad(CREMA, 14.3, 18.3, 109, 120.5, -.35)
    banda(t.mid, N, PARDO, 14.3, 18.3, 60.9, 61.8, -1.6, .7, False)
    for y in [62.4, 65.3, 68.9, 71.8, 75.5, 78.4]+[81.3+2.9*i for i in range(9)]:
        banda(t.mid, N, ('Concrete', '7d6a61'), 14.3, 18.3, y-.6, y+.55, -.5, .1, False)
        N.quad(HUECO, 14.3, 18.3, y+.55, y+2.3, -1.585, t.mid)
        baranda(t, N, ALUMINIO, 14.35, 18.25, y+.55, .3, .05, .5)
        for u in (14.7, 15.9, 17.1):
            if rng.random() < .8:
                banda(t.near, N, ('Metal', 'b9bab5'), u, u+.85, y+.5, y+1.1+rng.random()*.4, -1.2, -.55)
                N.quad(('Metal', '4d5355'), u+.1, u+.55, y+.62, y+1.05, -.53, t.near)
    # West flank: one broad window column in a blank wall.
    columna_o = [(64.8+2.93*i, 67.35+2.93*i) for i in range(17)]
    muro(t, O, CREMA, 0, B, podio-.4, techo, [pila(columna_o, 2.6, 7.6, vidrio=('Glass', '4d5f6c'), cols=3, reveal=.18)])
    for i in range(18):
        for u in (11.6, 12.6):
            O.quad(('Concrete', '7c7468'), u, u+.13, 62.2+2.93*i, 62.34+2.93*i, .014, t.near)
    # East flank: window column over a brown three-tier volume.
    columna_e = [(73.9+2.95*i, 76.45+2.95*i) for i in range(14)]
    muro(t, E, CREMA, 0, B, podio-.4, techo, [pila(columna_e, 13.9, 19.6, vidrio=('Glass', '8b9ba3'), cols=3, reveal=.18)])
    for i in range(14):
        for u in (4.2, 10.4):
            E.quad(('Concrete', '7c7468'), u, u+.13, 75+2.95*i, 75.14+2.95*i, .014, t.near)
    banda(t.core, E, PARDO, 0, 19.4, 52.6, 73.5, 0, 1.6)
    for y in (59.6, 66.6):
        banda(t.mid, E, CREMA, -.05, 19.45, y-.1, y+.1, 1.5, 1.72)
    for y in (53.6, 60.6, 67.6):
        ventana(t, E, 12.6, 17.8, y, y+4.6, 1.6, ('Glass', '59666c'), ACERO, 4, 2)
        banda(t.near, E, PARDO, 12.4, 18, y-.12, y, 1.6, 1.85)
    for y in (58.7, 61.6, 64.5, 67.4, 70.3, 73.2):
        banda(t.mid, E, CREMA, 19.45, B-.2, y-.18, y, 0, 1.5)
        baranda(t, E, ACERO, 19.5, B-.2, y, 1, 1.45, .14)
    # Mirror wall to the street with the steel balcony cage at the brown tiers.
    S.quad(ESPEJO, 0, A, 10.2, techo, 0)
    reticula(t, S, ('Metal', '5d7f9b'), 0, A, 10.2, techo, 1.69, 2.95, 0, .045)
    reflejos(t, S, ('88abc8', '7398b7', '93b3cc'), .35, A-.35, 10.2, techo, 1.65, 2.95, 0, .3)
    for a, b in ((0, .35), (A-.35, A)):
        banda(t.mid, S, CREMA, a, b, podio, techo, 0, .12)
    JAULA = ('Metal', '5b4740')
    niveles = (52.6, 56.1, 59.6, 63.1, 66.6, 70.1)
    for i, fondo in enumerate((3, 3, 2, 1, 0, 0)):
        # The cage hangs lower bay by bay towards the east end.
        a, b = .9+5.4*i, .9+5.4*i+4.9
        for y in niveles[fondo:]:
            banda(t.mid, S, ('Metal', '2f2927'), a, b, y-.3, y, .05, 1.9)
            S.quad(('Glass', '6a7d86'), a+.05, b-.05, y+.05, y+1, 1.84, t.near)
            banda(t.near, S, JAULA, a, b, y+1, y+1.07, 1.8, 1.88)
            for k in range(1, 3):
                S.quad(JAULA, a+4.9*k/3-.03, a+4.9*k/3+.03, y, y+3.2, .06, t.near)
            if rng.random() < .35:
                x, z, _ = S.at(a+rng.uniform(.8, 4), 0, 1.1)
                mata(t, x, z, t.floor+y, .45, 1.1, 7)
        bajo = niveles[fondo]-.3
        for u in (a, (a+b)/2-.05, b-.1):
            banda(t.mid, S, JAULA, u, u+.1, bajo, 75.4, 1.8, 1.9)
        banda(t.mid, S, JAULA, a, b, 75.3, 75.4, 1.8, 1.9)
        for u in (a, b-.1):
            banda(t.near, S, JAULA, u, u+.1, 75.3, 75.4, 0, 1.8)
    # Crown band, roof slab and machine room.
    for f, a, b, d in ((N, 0, 6.7, 0), (N, 25.3, A, .6), (O, 0, B, 0), (E, 0, B, 0), (S, 0, A, .02)):
        banda(t.core, f, GRIS, a, b, 115.2, techo+.9, -.25, d+.05, False, False)
    t.tapa(t.core, AZOTEA, P.caja(u0, W, d0, D), techo)
    t.prisma(t.core, ('Concrete', 'bdb4a5'), P.caja(24, 36, 11, 20), techo, 122.4, False, AZOTEA)
    # Street front, kept within 2.5 m of the mapped edge.
    f = t.frente(P(W, D), P(0, D))
    hoja_ = t.contorno([P(W, D), P(W, D+2.45), P(W-3, D+2.45), P(W-3, D)], close=False)
    hoja_[0].wall(PARDO, 0, 2.45, t.base, 33.4)
    hoja_[1].wall(PARDO, 0, 3, t.base, 33.4)
    for y in (11, 14.4, 17.8, 21.2, 24.6, 28):
        ventana(t, hoja_[1], 2.2, 2.75, y, y+2.9, 0, ('Glass', '4f7893'), ACERO, 1)
    hoja_[2].wall(PARDO, 0, 2.45, t.base, 33.4)
    for g in hoja_:
        for i in range(9):
            junta(g, ('Concrete', 'a18f84'), 0, 2.45 if g is not hoja_[1] else 2.1, 3.4+3.4*i, .05)
    t.prisma(t.core, CREMA, P.caja(W-3.05, W+.05, D-1, D+2.5), 33.4, 33.9, True)
    ventana(t, hoja_[0], .3, 1.7, 24.6, 28.3, 0, ('Glass', '4f7893'), ACERO, 1)
    ventana(t, hoja_[0], .3, 1.7, 28.7, 32.4, 0, ('Glass', '4f7893'), ACERO, 1)
    banda(t.mid, hoja_[0], COBRE, .2, 2.3, 17.2, 23.6, 0, .35)
    L = f.width
    f.quad(ESPEJO, A, L, 10.2, podio, 0)
    reticula(t, f, ('Metal', '5d7f9b'), A, L, 10.2, podio, 1.69, 2.95, 0, .045)
    # Deep arcade under the copper band.
    f.recess(('Concrete', '4a3d37'), 3, L-1, t.base, 8.8, -6, 0)
    f.quad(HUECO, 3, L-1, t.base, 8.8, -6)
    f.wall(PARDO, L-1, L, t.base, 8.8)
    reticula(t, f, ('Metal', '57504b'), 8, L-2, .1, 5, 2.3, 2.45, -6, .07)
    banda(t.core, f, COBRE, 3, L, 8.8, 10.2, 0, .9)
    banda(t.mid, f, COBRE, 12, 22, 8.4, 10.25, .9, 2.4)
    f.quad(('Glass', '3a4b50'), 12.05, 21.95, 10.25, 11.3, 2.34, t.mid)
    banda(t.mid, f, COBRE, 4.2, 9.6, 17, 20.6, 0, 2.4)
    for a, b in ((3, 3.7), (L-.8, L)):
        banda(t.mid, f, COBRE, a, b, 10.2, podio, 0, .35)
    banda(t.mid, f, COBRE, 3, L, podio-.6, podio+.1, 0, .35)
    for i in range(1, 24):
        raya(f, ('Metal', '8f6546'), 3+i*(L-3)/24, 8.8, 10.2, .03, .9 if not 12 <= 3+i*(L-3)/24 <= 22 else 2.4)
    for i in range(6):
        f.quad(('Metal', 'f0e2c0'), 6+i*6.5, 6.35+i*6.5, 8.77, 8.79, -.4, t.near)
    # Folded entrance canopy on a flared column.
    lip, back = [(3, 2.3), (25, 2.3), (29, -2.5)], [(3, .7), (22.5, .7), (26, -2.9)]
    for (a, b), (c, d), (g, h), (i, j) in zip(lip, lip[1:], back, back[1:]):
        t.mid.face(COBRE, f.at(i, 4.9, j), f.at(g, 4.9, h), f.at(a, 7.2, b), f.at(c, 7.2, d))
    t.mid.face(('Metal', '8a6040'), *[f.at(u, 7.2, d) for u, d in ((3, -2.5), (29, -2.5), (25, 2.3), (3, 2.3))])
    t.mid.face(('Metal', '6e4c33'), *[f.at(u, 4.9, d) for u, d in ((3, .7), (22.5, .7), (26, -2.9), (3, -2.9))])
    columna(t, t.mid, COBRE, f.at(4.6, 0, .6)[:2], -.3, 4.95, .5, 1.25, 10)
    for u in (12, 19, 25):
        columna(t, t.mid, ACERO, f.at(u, 0, -.6)[:2], 7.2, 8.85, .11, .11, 6)
    for u in (10, 18, 26, 34, 41):
        columna(t, t.mid, ('Concrete', '5f524c'), f.at(u, 0, -3.6)[:2], t.base, 8.8, .45, .45, 10)
    for a, b in ((24, 33), (35, 44.5)):
        banda(t.mid, f, ('Concrete', '8f8a82'), a, b, t.base, .75, -2.6, 1.2)
        for i in range(6):
            x, z, _ = f.at(a+.9+i*(b-a-1.8)/5, 0, -.7+rng.uniform(-.8, .8))
            mata(t, x, z, t.floor+.7, .75, 1.3)
    t.prisma(t.mid, ('Concrete', '8b857c'), [f.at(u, 0, d)[:2] for u, d in ((3, -5.9), (L-1.05, -5.9), (L-1.05, 1.2), (3, 1.2))], t.base, .04, False)


def palmeras(ref='w1354565492'):
    """Stepped white tower with flared balconies and terracotta panels."""
    t = Torre(ref, 'Torre blanca de balcones abocinados')
    p = t.ring
    MURO, TERRA, DURAZNO = ('Concrete', 'ebe4da'), ('Concrete', 'c4673f'), ('Concrete', 'e3b283')
    ALERO, OSCURO, SUCIO = ('Concrete', 'c9c1ba'), ('Glass', '252a2c'), ('Concrete', 'a9a39c')
    H, K, Y = 3.2, 21, 7.1
    techo = Y+H*K
    piso = [Y+H*i for i in range(K)]
    a = axis(p[3], p[4])
    sur = shift(p[3], a, dist(p[3], p[4]))
    # Inner corner where the south and east wall planes meet behind the balcony.
    k = (p[8][0]-p[3][0])*a[0]+(p[8][1]-p[3][1])*a[1]
    c = shift(p[3], a, k)
    cuerpo = [p[0], p[1], p[2], p[3], c, p[8], p[9], p[10], p[11], p[12], p[13]]
    F = dict(zip(('O', 'S1', 'O1', 'S', 'E', 'E1', 'N1', 'E2', 'N2', 'O2', 'N3'), t.contorno(cuerpo)))

    def filas(sill, head):
        return pisos(Y, H, K, sill, head)

    def alero(f, u0, u1, y, out=.5, part=None):
        banda(part or t.mid, f, ALERO, u0, u1, y-.1, y, 0, out)

    y0 = Y-.5
    # South: two full-height piers frame a three-part bay with peach spandrels.
    f = F['S']
    medio = dist(p[3], p[4])
    muro(t, f, MURO, 0, medio, y0, techo, [
        pila(filas(1.05, 2.5), .15, 1.5, DURAZNO, cols=2), pila(filas(1.05, 2.55), 3.4, 5.9, DURAZNO, cols=3),
        pila(filas(1.75, 2.55), 6.3, 7.3, None, cols=1), pila(filas(1.05, 2.55), 7.7, 10.7, DURAZNO, cols=3)])
    # Behind the balconies the photo shows brown shade, so the back walls are dark. Their depth is estimated.
    FONDO = ('Concrete', '8a7464')
    muro(t, f, FONDO, medio, f.width, y0, techo, [
        pila(filas(.2, 2.35), 14.2, 16.4, None, OSCURO, cols=2), pila(filas(.2, 2.35), 17.6, 20.6, None, OSCURO, cols=3)])
    for u0, u1 in ((1.7, 3.2), (10.9, 13.1)):
        banda(t.core, f, MURO, u0, u1, y0, techo, 0, .55)
    for y in piso:
        for u0, u1 in ((0, 1.7), (3.2, 10.9)):
            banda(t.mid, f, MURO, u0, u1, y-.05, y+.1, 0, .3)
        for u in (2.4+1, 4.9, 7.8, 9.7):
            if rng.random() < .42:
                aire(t, f, u, y+.35)
                f.quad(('Metal', 'a8392c'), u-.05, u+.85, y+.24, y+.34, .3, t.near)
    # East wall behind the balcony, then the two stepped returns.
    f = F['E']
    muro(t, f, FONDO, 0, f.width, y0, techo, [pila(filas(.2, 2.35), 1, 3.6, None, OSCURO, cols=2), pila(filas(.2, 2.35), 4.5, min(7.4, f.width-.3), None, OSCURO, cols=3)])
    for name, u0, u1 in (('E1', 2, 2.85), ('E2', .25, 1.1)):
        f = F[name]
        muro(t, f, MURO, 0, f.width, y0, techo, [pila(filas(.15, 2.45), u0, u1, None, OSCURO, cols=1, trav=(.44,))])
        for y in piso:
            f.quad(TERRA, u0, u1, y+.15, y+1.15, -.17, t.mid)
            alero(f, max(0, u0-.3), f.width if name == 'E1' else 3.3, y+2.75)
    f = F['N1']
    muro(t, f, MURO, 0, f.width, y0, techo, [pila(filas(1.1, 2.3), .5, 3, cols=3)])
    for i, y in enumerate(piso):
        alero(f, 0, 3.5, y+2.75)
        if i % 5 == 3:
            ventana(t, f, 3.05, 4.9, y+1.1, y+2.3, 0, VIDRIO, ALUMINIO, 2)
        if rng.random() < .55:
            aire(t, f, rng.choice((.9, 1.9, 2.1)), y+.35)
    f = F['N2']
    muro(t, f, MURO, 0, f.width, y0, techo, [pila(filas(1.05, 2.4), 1.4, 3.6, cols=2), pila(filas(.35, 2.65), 4.7, 8.2, SUCIO, cols=4, reveal=.3)])
    for i, y in enumerate(piso):
        alero(f, 0, 4.2, y+2.72, .45)
        banda(t.mid, f, SUCIO, 4.7, 8.2, y+.35, y+1.05, -.3, -.02)
        if i % 3 == 1:
            for m in range(5):
                raya(f, ('Metal', 'b9b6ae'), 4.9+m*.75, y+1.05, y+2.65, .05, -.1)
        if rng.random() < .25:
            aire(t, f, 2.2, y+.3)
    banda(t.core, f, MURO, 9.1, f.width, y0, techo+2.3, -.6, .3)
    # West and north-west: no capture shows them, so they keep only the window rhythm.
    f = F['O2']
    muro(t, f, MURO, 0, f.width, y0, techo, [pila(filas(1.05, 2.4), 1.6, 3.8, cols=2)])
    f = F['N3']
    muro(t, f, MURO, 0, f.width, y0, techo, [pila(filas(1.05, 2.4), 1, 3, cols=2), pila(filas(1.05, 2.4), 4.6, 6.8, cols=2)])
    f = F['O']
    muro(t, f, MURO, 0, f.width, y0, techo, [pila(filas(1.05, 2.5), 1, 3.6, DURAZNO, cols=3), pila(filas(1.05, 2.5), 5.2, 7.8, DURAZNO, cols=3)])
    for name in ('S1', 'O1'):
        F[name].wall(MURO, 0, F[name].width, y0, techo)
    # Balconies. The slab edge drops outward in a pale flared lip, over grilles and terracotta panels.
    q4 = p[4]
    linea = [q4, p[5], p[6], p[7]]
    B = t.contorno(linea, close=False)
    borde = Polygon([q4, p[5], p[6], p[7], p[8], c])
    labio = Polygon(linea+[p[8], c]).buffer(.42, join_style='mitre')
    esquina = list(orient(labio, 1).exterior.coords)[:-1]
    def fuera(q): return min(esquina, key=lambda e: dist(e, q))
    lips = [None, fuera(p[5]), fuera(p[6]), fuera(p[7])]
    oeste = lips[1]
    # The west end returns to the wall plane at the same flare.
    lips[0] = (oeste[0]-B[1].n[0]*2.4, oeste[1]-B[1].n[1]*2.4)
    lips.append((lips[3][0]-B[2].n[0]*2.4, lips[3][1]-B[2].n[1]*2.4))
    rail = linea+[p[8]]
    PALIDO, SOFITO, NERVIO, CIEGO = [('Concrete', c) for c in ('f6f3ee', '7f776d', '938a7f', '8f5f4a')]
    paneles = {1: ((.35, 1.15), (2.9, 3.7), (5.6, 6.6)), 2: ((1.4, 2.35), (3.9, 4.85), (6.35, 7.3))}
    hierro = ('Metal', 'd2cfc9')
    for i, y in enumerate(piso):
        h = t.floor+y
        for (r, s), (l, m) in zip(zip(rail, rail[1:]), zip(lips, lips[1:])):
            t.core.face(PALIDO, (*m, h-.66), (*l, h-.66), (*r, h-.08), (*s, h-.08))
            t.mid.face(PALIDO, (*s, h-.08), (*r, h-.08), (*r, h+.28), (*s, h+.28))
            t.mid.face(SOFITO, (*l, h-.67), (*m, h-.67), (*s, h-.3), (*r, h-.3))
            # Ribs under the slab, as read from the street.
            k = max(1, round(dist(r, s)/1.25))
            for v in range(1, k):
                e, g = [(x[0]+(w_[0]-x[0])*v/k, x[1]+(w_[1]-x[1])*v/k) for x, w_ in ((r, s), (l, m))]
                d = axis(r, s)
                back = (e[0]*3.2-g[0]*2.2, e[1]*3.2-g[1]*2.2)
                for o in (-.05, .05):
                    u_ = [(c_[0]+d[0]*o, c_[1]+d[1]*o) for c_ in (back, e, g)]
                    t.near.face(NERVIO, (*u_[0], h-.46), (*u_[1], h-.46), (*u_[2], h-.68), (*u_[1], h-.28), (*u_[0], h-.28))
        t.tapa(t.mid, SOFITO, [q4, p[5], p[6], p[7], p[8], c], y-.3, True)
        t.tapa(t.mid, ('Concrete', 'b3a595'), [q4, p[5], p[6], p[7], p[8], c], y+.02)
        cerrado = i in (1, 4, 7, 9, 10, 13, 14, 15, 18)
        for j in (1, 2):
            f, W = B[j], B[j].width
            for u0, u1 in paneles[j]:
                banda(t.mid, f, TERRA, u0, u1, y+.28, y+1.22, -.12, -.02, True, False)
            huecos = sorted(paneles[j])
            tramos = [(x, z) for x, z in zip([0]+[v[1] for v in huecos], [v[0] for v in huecos]+[W]) if z-x > .2]
            for u0, u1 in tramos:
                if (i*3+j) % 5 == 2:
                    f.quad(CIEGO, u0, u1, y+.28, y+1.2, -.07, t.mid)
                    continue
                # Fretwork grille: close uprights tied by short staggered bars.
                baranda(t, f, hierro, u0, u1, y+.28, .92, -.06, .13)
                for v in range(3):
                    f.quad(hierro, u0, u1, y+.5+v*.2, y+.53+v*.2, -.05, t.near)
            if cerrado:
                f.quad(('Glass', '2b2f31'), .05, W-.05, y+1.22, y+H-.45, -.14, t.mid)
                n = round(W/1.35)
                for m in range(n+1):
                    f.quad(ALUMINIO, max(.05, W*m/n-.03), min(W-.05, W*m/n+.03), y+1.22, y+H-.45, -.1, t.near)
                f.quad(ALUMINIO, .05, W-.05, y+H-.55, y+H-.45, -.095, t.near)
        f = B[0]
        f.quad(MURO, 0, f.width, y+.28, y+1.2, -.05, t.mid)
        baranda(t, t.frente(p[7], p[8]), hierro, 0, 2, y+.28, .92, -.05, .15)
    # Roof, parapet and the penthouse with its overhanging slab.
    t.tapa(t.core, AZOTEA, cuerpo, techo)
    t.pretil(t.core, MURO, cuerpo, techo, techo+1.2, .22)
    A = Plano(p[3], p[4], shift(p[3], (-F['S'].n[0], -F['S'].n[1]), 1))
    w = dist(p[3], c)
    t.prisma(t.core, PALIDO, [q4, p[5], p[6], p[7], p[8], c], techo-.32, techo+.05)
    t.prisma(t.core, MURO, A.caja(w-10.5, w-.6, .6, 9.6), techo, techo+3.5, False)
    t.prisma(t.core, ALERO, A.caja(w-11.3, w+1.2, -.9, 10.4), techo+3.5, techo+3.8)
    for f in t.contorno(list(reversed(A.caja(w-10.5, w-.6, .6, 9.6)))):
        for m in range(7):
            f.quad(HUECO, .9+m*1.2, 1.55+m*1.2, techo+2, techo+3, .016, t.mid)
    t.core.tube(('Metal', 'b8bab8'), [(*A(w-6, 5), t.floor+techo+3.8), (*A(w-6, 5), t.floor+techo+11)], .04, 5)
    # Two open parking levels behind columns. Estimated: a hedge hides them from the street.
    hondo = orient(Polygon(cuerpo), 1).buffer(-1.6, join_style='mitre')
    t.prisma(t.core, ('Concrete', '8d8780'), list(hondo.exterior.coords)[:-1], t.base, Y-.5, False)
    t.tapa(t.core, MURO, cuerpo, Y-.5, True)
    t.tapa(t.mid, ('Concrete', '8d8780'), cuerpo, .3)
    for name, f in F.items():
        if f.width < 5.5 or name in ('O', 'N3'):
            banda(t.core, f, MURO, 0, f.width, t.base, Y-.5, -1.7, 0, True, False, False)
            continue
        banda(t.mid, f, MURO, 0, f.width, 3, 3.9, -1.6, 0, True)
        banda(t.mid, f, MURO, 0, f.width, t.base, .55, -.2, 0, True)
        if f.width > 4:
            m = max(1, round(f.width/4.4))
            for i in range(m+1):
                u = min(f.width-.55, max(0, f.width*i/m-.27))
                banda(t.core, f, MURO, u, u+.55, t.base, Y-.5, -.55, 0, True, False, False)
            f.quad(HUECO, .2, f.width-.2, .6, 2.95, -1.57, t.mid)
            f.quad(HUECO, .2, f.width-.2, 3.95, Y-.55, -1.57, t.mid)
            baranda(t, f, ACERO, .3, f.width-.3, 3.9, .9, -.1, .2)


def gemelas(ref='w383666840'):
    """Two mirrored shafts with faceted bays and blank service piers on one podium."""
    t = Torre(ref, 'Torres gemelas de miradores')
    ne, nw = t.ring[0], t.ring[1]
    sw = t.ring[2]
    W, D = dist(ne, nw), dist(nw, sw)
    P = Plano(ne, nw, (ne[0]+sw[0]-nw[0], ne[1]+sw[1]-nw[1]))
    MURO, LABIO, VERDE = ('Concrete', 'd9d1c2'), ('Concrete', 'e8e2d5'), ('Glass', '1f6b60')
    TINTO, OSCURO, ROJO = ('Glass', '3d3835'), ('Glass', '24282a'), ('Metal', '8f2f2c')
    LUNAS = TINTO, ('Glass', '4a423c'), ('Glass', '5f6d77'), ('Glass', '2e2d2e'), ('Glass', '71808a')
    REJA, PERFIL = ('Metal', 'e2e0d8'), ('Metal', '6b5d55')
    Y, H, K, plano, fondo = 9.2, 3.1, 16, 1, 28.5
    techo = Y+H*K
    piso = [Y+H*i for i in range(K)]
    v1 = 18.2

    def mirador(ruta, caras, tipo, j, abiertos=()):
        """Bay over a faceted path. S: solid parapet. H: row of small panes under the sill."""
        for f in caras:
            f.quad(TINTO, 0, f.width, Y-.3, techo, -.22)
        for i, y in enumerate(piso):
            if tipo == 'S':
                cornisa(t, t.core, MURO, ruta, y-.3, y+1, -.22, .1, False)
                cornisa(t, t.mid, LABIO, ruta, y+1, y+1.12, -.22, .24)
                cornisa(t, t.mid, LABIO, ruta, y-.42, y-.28, -.22, .2)
                sill = 1.12
            else:
                cornisa(t, t.core, LABIO, ruta, y-.42, y-.22, -.22, .2)
                cornisa(t, t.mid, LABIO, ruta, y+.5, y+.68, -.22, .2)
                sill = .68
            abierto = tipo == 'S' and i in abiertos
            # Owners changed the frames over time, so colour and blinds vary by storey and facet.
            rojo = (i*7+j) % 5 == 0
            for m, f in enumerate(caras):
                w, lo, hi = f.width, y+sill, y+H-.42
                if abierto:
                    f.quad(OSCURO, 0, w, lo, hi, -.2, t.mid)
                    f.quad(('Concrete', 'b9ae9a'), w*.1, w*.42, lo, hi, -.19, t.mid)
                    continue
                f.quad(LUNAS[(i*3+m*2+j*5+i//4) % 5], 0, w, lo, hi, -.2, t.mid)
                n = max(1, round(w/1.05))
                for k in range(n+1):
                    u = min(w-.05, max(0, w*k/n-.025))
                    f.quad(ROJO if rojo else PERFIL, u, u+.05, lo, hi, -.17, t.near)
                for v in (lo, hi-.05):
                    f.quad(ROJO if rojo else PERFIL, 0, w, v, v+.05, -.165, t.near)
                if (i*5+j*3+m) % 7 < 2:
                    f.quad(('Concrete', '8d8273'), w*.06, w*.94, lo+.3, hi-.05, -.185, t.near)
                    for v in range(4):
                        f.quad(('Concrete', '6f6659'), w*.06, w*.94, lo+.5+v*.25, lo+.53+v*.25, -.18, t.near)
                if tipo == 'H':
                    for k, a in enumerate((0, .38, .97) if w < 4.5 else [v/round(w/1.9) for v in range(round(w/1.9)+1)]):
                        u = min(w-.16, max(0, w*a-.08))
                        banda(t.mid, f, LABIO, u, u+.16, y-.22, y+.5, -.22, .12, True, False, False)
        cornisa(t, t.core, MURO, ruta, techo-.42, techo+1.7, -.22, .1, True, True)
        cornisa(t, t.mid, LABIO, ruta, techo+1.7, techo+1.85, -.4, .26)

    def poste(f, u, lado, w=.3, d=.14):
        u = f.width-u-w if lado else u
        banda(t.core, f, LABIO, u, u+w, Y-.42, techo+1.7, -.35, d, True, True, False)

    for lado in (0, 1):
        def V(v, out): return P(W-v if lado else v, plano-out)
        def ruta(*points):
            """Mirrored path, left to right as seen from outside."""
            pts = [V(*q) for q in points]
            return pts[::-1] if lado else pts
        planta = [(0, -4), (0, -3), (3, 0), (6, 0), (8, 0), (9, 1.5), (11.2, 1.5), (11.2, 0), (12.2, 0), (15.2, 1.5),
                  (v1, 0), (v1, -fondo+plano), (1.3, -fondo+plano), (1.3, -11), (0, -11)]
        fr = t.contorno(ruta(*planta), close=True)
        if lado:
            # Reversed order: index i is the segment between points i and i+1.
            n = len(planta)
            fr = [fr[(n-2-i) % n] for i in range(n)]
        mirador(ruta(*planta[:4]), fr[:3], 'S', lado, (1, 2, 9) if lado else (1, 7))
        # Strip between the corner bay and the service pier: louvres beside a green glass chase.
        f = fr[3]
        def q(a, b): return (a, b) if not lado else (f.width-b, f.width-a)
        f.quad(MURO, 0, f.width, Y-.9, techo+1.7, -.25)
        a, b = q(.3, .85)
        f.quad(HUECO, a, b, Y, techo, -.23, t.mid)
        c, d = q(1.1, 1.98)
        banda(t.core, f, VERDE, c, d, Y-.6, techo+.6, -.25, .02, True, False, False)
        for u in (0, .85):
            poste(f, u, lado, .25, 0)
        for i, y in enumerate(piso):
            banda(t.mid, f, LABIO, a, b, y-.15, y, -.25, .04, False)
            f.quad(LABIO, c, d, y-.08, y+.02, .07, t.mid)
            for m in range(14):
                f.quad(REJA, a, b, y+.1+m*.2, y+.2+m*.2, -.05, t.near)
        # Blank pier. Its outer cheek carries one small window per storey.
        alto = techo+3.4
        for k in (4, 5, 6):
            fr[k].quad(MURO, 0, fr[k].width, Y-1.3, alto, 0)
        g = fr[4]
        for y in piso:
            m = g.width*.5
            banda(t.near, g, LABIO, m-.42, m+.42, y+1.8, y+1.9, 0, .08)
            g.quad(HUECO, m-.36, m+.36, y+1.2, y+1.8, .016, t.mid)
        for k in (5, 6):
            for i in range(0, K, 3):
                junta(fr[k], ('Concrete', 'b5aea1'), 0, fr[k].width, piso[i], .03)
        t.prisma(t.core, MURO, [V(*q) for q in ((8, 0), (9, 1.5), (11.2, 1.5), (11.2, 0), (11.2, -7), (8, -7))], techo, alto, False, AZOTEA)
        t.tapa(t.core, MURO, [V(*q) for q in ((8, 0), (9, 1.5), (11.2, 1.5), (11.2, 0))], Y-1.3, True)
        f = fr[7]
        f.quad(HUECO, 0, f.width, Y-.9, techo+.5, -.5)
        poste(f, .68, lado, .32, .1)
        for i, y in enumerate(piso):
            banda(t.mid, f, LABIO, 0, f.width, y-.25, y, -.5, .05, False)
            for m in range(14):
                f.quad(REJA, 0, f.width, y+.1+m*.2, y+.2+m*.2, -.06, t.near)
        f.quad(MURO, 0, f.width, techo, techo+1.7, -.02)
        mirador(ruta(*planta[8:11]), fr[8:10], 'H', 4+lado)
        # Light slot between the shafts: stacked kitchen balconies and a blank pier.
        f = fr[10]
        def q(a, b): return (a, b) if not lado else (f.width-b, f.width-a)
        for a, b, y in ((0, 11, techo+1.7), (11, f.width, techo-H+1.2)):
            f.quad(MURO, *q(a, b), Y-.6, y, 0)
        a, b = q(1, 7.5)
        cuna = [(a, 0), (a+.9, .85), (b-.9, .85), (b, 0)]
        for y in piso:
            f.quad(HUECO, a, b, y+.2, y+2.5, .016, t.mid)
            t.prisma(t.mid, MURO, [f.at(u, 0, d)[:2] for u, d in cuna], y-.15, y+.95)
        a, b = q(8.2, 11)
        banda(t.core, f, MURO, a, b, Y-.6, techo+1.7, 0, .9, True, False)
        for u in (14, 18.5, 23):
            a, b = q(u, u+2.4)
            for y in piso[:-1]:
                ventana(t, f, a, b, y+1, y+2.4, 0, cols=2)
        # Rear and outer flank. The rear is estimated from the flank.
        for h in fr[11:13]:
            h.quad(TINTO, 0, h.width, Y-.4, techo-H, -.2)
            n = round(h.width/1.9)
            for i, y in enumerate(piso[:-1]):
                h.quad(LABIO, 0, h.width, y-.35, y+.95, .05)
                for a, b in ((.95, 1.05), (-.45, -.35)):
                    banda(t.mid, h, LABIO, 0, h.width, y+a, y+b, -.2, .2)
                for m in range(n):
                    a, b = h.width*m/n, h.width*(m+1)/n
                    f_ = (i*3+m*5+lado) % 7
                    if f_ < 3:
                        h.quad(LUNAS[f_+1], a, b, y+1.05, y+H-.45, -.18, t.mid)
                for m in range(n*2+1):
                    h.quad(PERFIL, max(0, h.width*m/n/2-.03), min(h.width, h.width*m/n/2+.03), y+1.05, y+H-.45, -.16, t.near)
            h.quad(MURO, 0, h.width, techo-H-.4, techo-H+1.2, .05)
            for m in range(3 if h is fr[11] else 4):
                u = (h.width-.4)*m/(2 if h is fr[11] else 3)
                banda(t.core, h, MURO, u, u+.4, Y-.4, techo-H+1.2, -.2, .25, True, False, False)
        fr[13].quad(MURO, 0, fr[13].width, Y-.4, techo+1.7, 0)
        mirador(ruta((0, -11), (0, -4)) if not lado else [V(0, -4), V(0, -11)], fr[14:], 'H', 8+lado)
        poste(fr[14], 0, lado)
        poste(fr[14], fr[14].width-.3, lado)
        # Undersides and roofs.
        frente = [V(*q) for q in ((0, -11), (0, -3), (3, 0), (12.2, 0), (15.2, 1.5), (v1, 0), (v1, -11))]
        t.tapa(t.core, MURO, frente, Y-.42, True)
        t.tapa(t.core, AZOTEA, frente, techo+.5)
        atras = [V(*q) for q in ((1.3, -11), (v1, -11), (v1, -fondo+plano), (1.3, -fondo+plano))]
        t.tapa(t.core, AZOTEA, atras, techo-H+.3)
        espalda = t.contorno([V(0, -11), V(v1, -11)] if lado else [V(v1, -11), V(0, -11)], close=False)[0]
        espalda.quad(MURO, 0, espalda.width, techo-H+.3, techo+1.7, -.01)
        # Parking level under the bays: louvred screens that follow the same facets.
        zocalo = t.contorno(ruta((.3, -3.7), (3, -.9), (11.9, -.9), (15.2, .8), (17.9, -.6), (17.9, -4)), close=False)
        for f in zocalo:
            w = f.width
            f.quad(MURO, 0, w, 4.9, Y-.4)
            if w < 3.6 and f is zocalo[0 if lado else -1]:
                continue
            huecos = [(.15, w-.15)] if w < 6 else [(.15, w*.48), (w*.56, w-.15)]
            for a, b in huecos:
                f.quad(('Concrete', '55514c'), a, b, 5.05, 8.3, .014, t.mid)
                banda(t.mid, f, ('Concrete', '7d6558'), a, b, 5.95, 6.4, 0, .14)
                for m in range(17):
                    y = 5.1+m*.19
                    if not 5.8 < y < 6.4:
                        f.quad(REJA, a, b, y, y+.11, .09, t.near)
                for m in range(round((b-a)/1.1)+1):
                    u = a+(b-a-.05)*m/round((b-a)/1.1)
                    f.quad(REJA, u, u+.05, 5.05, 8.3, .105, t.near)
    # Ground floor set back behind round columns, and the double-height lobby between the shafts.
    n = t.frente(ne, nw)
    c = W/2
    puerta = c-2.7, c+2.7
    n.wall(MURO, 0, c-3, t.base, 4.3, [(8.3, 9.6, 0, 2.5), (11, 15, 0, 3)], -3, .2)
    n.wall(MURO, c+3, W, t.base, 4.3, [(W-9.6, W-8.3, 0, 2.5), (W-15, W-11, 0, 3)], -3, .2)
    for a, b, y in ((8.3, 9.6, 2.5), (W-9.6, W-8.3, 2.5), (11, 15, 3), (W-15, W-11, 3)):
        n.quad(('Metal', '34403c'), a, b, 0, y, -3.2)
        for m in range(1, 5):
            raya(n, ('Metal', '56635e'), a+(b-a)*m/5, 0, y, .04, -3.19)
    n.recess(('Concrete', '4b3f3b'), *puerta, t.base, 7.36, -3.6, -1)
    n.quad(('Glass', '231e1e'), *puerta, t.base, 7.4, -3.6)
    reticula(t, n, ('Metal', '51403c'), *puerta, .1, 7.3, 1.35, 2.4, -3.6, .08)
    banda(t.core, n, MURO, c-3, c+3, 7.4, Y+.5, -4.6, -.95)
    for a, b in ((c-3, c-2.72), (c+2.72, c+3)):
        banda(t.core, n, MURO, a, b, t.base, 7.4, -3.6, -1, True, False, False)
    banda(t.mid, n, ('Metal', 'cfd0cc'), c-.75, c+.75, 0, .12, -3.6, -3.4)
    for a, b, pico in ((.3, puerta[0]-.05, 1), (puerta[1]+.05, W-.3, -1)):
        ring = [(a, -3), (b, -3), (b, 1.1), (b-1.6, 2.3), (a+.9, 2.3), (a, 1.3)] if pico > 0 else [(a, -3), (b, -3), (b, 1.3), (b-.9, 2.3), (a+1.6, 2.3), (a, 1.1)]
        t.prisma(t.core, LABIO, [n.at(u, 0, d)[:2] for u, d in ring], 4.3, 4.9)
    for u in (3.4, 10, puerta[0]-.8, puerta[1]+.8, W-10, W-3.4):
        columna(t, t.mid, LABIO, n.at(u, 0, -.1)[:2], .5, 4.3, .48, .48, 14)
        columna(t, t.mid, ('Concrete', '6c6a66'), n.at(u, 0, -.1)[:2], t.base, .5, .5, .5, 14)
    t.prisma(t.mid, ('Concrete', '8a6b60'), [n.at(u, 0, d)[:2] for u, d in ((.1, -3.3), (W-.1, -3.3), (W-.1, 1.6), (.1, 1.6))], t.base, .04, False)
    # Podium flanks: party walls and a rear that no capture shows.
    o, s1, s2, e = t.contorno(t.ring[1:]+t.ring[:1], close=False)
    for f in (o, s1, s2, e):
        a, b = (4.6, f.width) if f is o else (0, f.width-4.6) if f is e else (0, f.width)
        f.quad(MURO, a, b, t.base, Y-.05)
        junta(f, ('Concrete', 'b5aea1'), a, b, 4.4, .06)
    for f, a, b in ((o, 3, 4.6), (e, e.width-4.6, e.width-3)):
        f.quad(MURO, a, b, t.base, 4.9)
    techado = [P(0, 4.6), P(W, 4.6), *t.ring[2:5]]
    t.tapa(t.core, AZOTEA, techado, Y-.1)
    t.pretil(t.mid, MURO, techado, Y-.1, Y+.95, .2)


def banco(ref='w369912237'):
    """Office slab between two blank stone ends, with boxed concrete sunshades on both long sides."""
    t = Torre(ref, 'Lámina de parasoles de concreto')
    nw, ne, se, sw = t.ring
    PIEDRA, LINEA, CLARO = ('Concrete', 'afafad'), ('Concrete', '9f9c96'), ('Concrete', 'dcd8cf')
    AZUL, BAJO, PIZARRA = ('Glass', '20374c'), ('Glass', '1f3f63'), ('Concrete', '47525c')
    TURQUESA, NEGRO = ('Glass', '6fb3b0'), ('Glass', '191d20')
    Y, H, K, alto, macizo = 14.05, 3.85, 10, 56.1, 49.1
    n, o, s, e = t.contorno([ne, nw, sw, se])
    L = o.width
    # The long faces take low warm sun, so their concrete is mixed cooler than the end walls.
    for f in (n, s):
        f.wall(('Concrete', 'bbb6ad'), 0, f.width, t.base, alto)
        y = 1.28
        while y < alto-.3:
            junta(f, LINEA, 0, f.width, y, .03)
            y += 1.28
        for i in range(1, 6):
            raya(f, ('Concrete', 'aaa7a0'), f.width*i/6, 0, alto, .025, -.004)
    bahias = [1.5+3.175*i for i in range(18)]
    bahias = [u*(L-3)/(bahias[-1]-1.5)-1.5*(L-3)/(bahias[-1]-1.5)+1.5 for u in bahias]
    for f in (o, e):
        # Blank attic, glass wall set behind the end walls, and a stone base band.
        f.quad(PIEDRA, 0, L, macizo, alto)
        for y in (50.5, 51.9, 53.3, 54.7):
            junta(f, LINEA, 0, L, y, .03)
        f.recess(PIEDRA, .45, L-.45, 10.6, macizo, -.6, 0)
        for a, b in ((0, .45), (L-.45, L)):
            f.quad(PIEDRA, a, b, 10.6, macizo)
        f.quad(AZUL, .45, L-.45, 13.9, macizo, -.6)
        f.quad(BAJO if f is o else AZUL, .45, L-.45, 10.6, 13.9, -.6)
        for i in range(37):
            u = .5+(L-1.06)*i/36
            f.quad(('Metal', '131c24'), u, u+.06, 10.6, macizo, -.57, t.near)
        reflejos(t, f, ('2a4a68', '1a2b3b', '345c80'), .5, L-.5, 13.9, macizo, 1.6, H/2, -.6, .12)
        for k in range(K):
            y = Y+H*k
            # Upper slab with chamfered ends, tilted visor below it, and fins closing the box at every bay.
            planta = [(.5, -.6), (.5, 0), (.1, 0), (.1, .25), (1, 1.4), (L-1, 1.4), (L-.1, .25), (L-.1, 0), (L-.5, 0), (L-.5, -.6)]
            t.prisma(t.core, CLARO, [f.at(u, 0, d)[:2] for u, d in planta], y-.16, y)
            visera = (.55, .3), (L-.55, .3), (L-1, 1.45), (1, 1.45)
            lo = [f.at(u, y-(1.2 if d < 1 else 1.42), d) for u, d in visera]
            t.core.solid(CLARO, lo, [(x, z, h+.12) for x, z, h in lo])
            for u in bahias:
                for v in (u-.07, u+.07):
                    t.mid.face(CLARO, *[f.at(v, y-w, d) for w, d in ((.16, -.1), (.16, 1.32), (1.27, 1.34), (1.09, .31), (1.05, -.1))])
                f.shape(CLARO, [(u-.07, y-1.28), (u-.07, y-.16), (u+.07, y-.16), (u+.07, y-1.28)], 1.34, t.mid)
            f.quad(('Glass', '34506a'), .45, L-.45, y-3.35, y-3.25, -.56, t.near)
            f.quad(('Metal', '131c24'), .45, L-.45, y-1.75, y-1.68, -.56, t.near)
            for u in bahias[::3]:
                if rng.random() < .2:
                    f.quad(('Concrete', '66737a'), u+.3, u+2.8, y-3.1, y-1.9, -.585, t.near)
    # Avenue side: stone band, open parking slit, slate wall, dark glass and the tall portal.
    o.quad(PIEDRA, 0, L, 9.25, 10.6)
    t.core.face(PIEDRA, *[o.at(u, 10.6, d) for u, d in ((.45, -.6), (L-.45, -.6), (L-.45, 0), (.45, 0))])
    o.wall(PIEDRA, 0, .9, t.base, 9.25)
    o.wall(PIEDRA, L-.75, L, t.base, 9.25)
    o.recess(('Concrete', '4f4a45'), 6.2, L-.75, 7.9, 9.25, -5, 0)
    o.quad(('Concrete', '2f2d2b'), 6.2, L-.75, 7.9, 9.25, -5)
    portal = L-6.2
    o.wall(PIZARRA, 6.2, portal, 5.6, 7.9, d=-.25)
    o.quad(NEGRO, 6.2, portal, t.base, 5.6, -.45)
    banda(t.mid, o, PIZARRA, 6.2, portal, 5.5, 5.62, -.45, -.25, False)
    banda(t.mid, o, PIZARRA, 6.2, portal, 7.85, 7.95, -5, -.25, False)
    reticula(t, o, ('Metal', '343b40'), 6.4, portal-.2, .15, 5.5, 2.5, 2.7, -.45, .06)
    for i in range(1, 15):
        raya(o, ('Concrete', '38424b'), 6.2+(portal-6.2)*i/15, 5.62, 7.9, .03, -.25)
    for i in range(8):
        u = 7+(portal-8)*i/7
        banda(t.mid, o, ('Concrete', 'a39d93'), u, u+.5, 7.9, 9.25, -1.4, -.5, True, False, False)
        if i < 7:
            banda(t.near, o, ('Metal', 'f2efe2'), u+2, u+3.3, 8.9, 8.96, -2.1, -2)
    o.recess(('Concrete', '4b3d36'), portal, L-.75, t.base, 9.25, -6.5, 0)
    o.quad(('Glass', '171413'), portal, L-.75, t.base, 9.25, -6.5)
    reticula(t, o, ('Metal', '3d332e'), portal+.3, L-1, .1, 5, 1.6, 2.4, -6.5, .07)
    for i in range(1, 7):
        for u in (portal, L-.75):
            a, b = o.at(u+(.014 if u == portal else -.014), i*1.4, -6.5), o.at(u+(.014 if u == portal else -.014), i*1.4, 0)
            t.near.face(('Concrete', '66554b'), a, b, (*b[:2], b[2]+.03), (*a[:2], a[2]+.03))
    # Corner shop bay with two turquoise bands.
    o.recess(PIEDRA, .9, 6.2, t.base, 9.25, -.6, 0)
    o.quad(('Glass', '2b3437'), .9, 6.2, t.base, 9.25, -.6)
    for y0, y1 in ((2.5, 3.5), (6.3, 7.3)):
        banda(t.mid, o, TURQUESA, .9, 6.15, y0, y1, -.6, -.1, False)
    for i in range(6):
        u = .95+i*1.03
        banda(t.near, o, ('Metal', '4a5356'), u, u+.08, 0, 9.2, -.6, -.48, True, False, False)
    banda(t.mid, n, ('Concrete', 'a8a59e'), n.width-1.6, n.width, t.base, 1.9, 0, .25)
    # Side canopy, shortened to stay off the service lane.
    banda(t.mid, n, ('Metal', '27394a'), 4.5, 15.5, 3.9, 5.4, 0, 2.4)
    for u in (5.2, 14.6):
        columna(t, t.mid, ('Metal', 'b7bcbd'), n.at(u, 0, 2)[:2], t.base, 3.9, .14, .14, 8)
    # Rear base, mostly hidden by the parking building next door.
    e.quad(PIEDRA, 0, L, t.base, 10.6)
    t.core.face(PIEDRA, *[e.at(u, 10.6, d) for u, d in ((.45, -.6), (L-.45, -.6), (L-.45, 0), (.45, 0))])
    # Roof.
    t.tapa(t.core, AZOTEA, t.ring, alto-1.2)
    t.pretil(t.core, PIEDRA, t.ring, alto-1.2, alto+.02, .3)
    x, z, h = e.at(36, alto, -.2)
    t.core.tube(ALUMINIO, [(x, z, h-.3), (x, z, h+1.5)], .04, 5)
    for k in range(4):
        t.near.tube(ALUMINIO, [(*e.at(36+k*.45, 0, -.55+k*.05)[:2], h+1.35+k*.1), (*e.at(36+k*.45, 0, .2-k*.05)[:2], h+1.35+k*.1)], .018, 4)
    t.near.tube(ALUMINIO, [(x, z, h+1.3), (*e.at(38, 0, -.2)[:2], h+1.8)], .025, 4)
    # Cane palms against the south end.
    for u in (2, 5.4, 8.8, 12.2, 15.6):
        x, z, _ = s.at(u, 0, .98)
        areca(t, x, z, rng.uniform(8.8, 10.2), s.a)


def hotel(ref='w336197243'):
    """White hotel slab with mauve window panels over a blank podium and a gabled portico."""
    t = Torre(ref, 'Hotel blanco de pórtico')
    nw, sw, se, ne = t.ring
    P = Plano(ne, nw, se)
    W, D = dist(ne, nw), dist(ne, se)
    MURO, MALVA, LOSA = ('Concrete', 'eeece8'), ('Concrete', '9f918c'), ('Concrete', 'c6c1ba')
    GRANITO, PIEDRA, TEAL = ('Concrete', 'a89c90'), ('Concrete', '8a8178'), ('Glass', '2f6a72')
    SOMBRA, TEJA = ('Concrete', 'cdc9c2'), ('Concrete', '8a5a49')
    podio, H, K = 15, 3.15, 8
    techo = podio+H*K
    piso = [podio+H*i for i in range(K)]
    i0, R = .6, .9
    n, o, s, e = t.contorno(P.caja(0, W, 0, D))
    # Podium: blank flanks, one high opening, portico recess to the street.
    for f in (o, e):
        f.wall(MURO, 0, f.width, t.base, podio, [(19.6, 24.6, 10.3, 12.9)] if f is o else [], 0, .8)
        for h in ([(19.6, 24.6, 10.3, 12.9)] if f is o else []):
            f.quad(HUECO, *h, -.8)
            reticula(t, f, ALUMINIO, *h, 1.25, 1.3, -.8, .07)
        junta(f, ('Concrete', 'cfcac3'), 0, f.width, 9.4, .04)
    # Pierced vents low on the west flank.
    for i in range(16):
        for k in range(2):
            o.quad(HUECO, 17+i*.5, 17.25+i*.5, 5.2+k*.45+(i % 2)*.15, 5.5+k*.45+(i % 2)*.15, .014, t.near)
    s.quad(MURO, 0, W, t.base, podio)
    t.tapa(t.core, AZOTEA, P.caja(0, W, 0, D), podio-.02)
    for f in (o, e, s):
        banda(t.mid, f, MURO, 0, f.width, podio-.05, podio+.55, -.35, 0, True)
        banda(t.mid, f, LOSA, 0, f.width, podio+.55, podio+.63, -.4, .05, True)
    # Street face, one plane from the portico up. Window panels flank the glazed central strip.
    filas = pisos(podio, H, K, .55, 1.6)
    extra = [(filas[0][0]-H, filas[0][1]-H)]+filas
    f = n
    muro(t, f, MURO, i0+R, W-i0-R, 9.4, techo+1, [
        pila(extra, 2.7, 5.9, MURO, ('Glass', '39535c'), cols=4), pila(extra, 7.75, 9.55, MURO, TEAL, cols=2, reveal=.18),
        pila(extra, W-5.9, W-2.7, MURO, ('Glass', '39535c'), cols=4)])
    for a, b in ((0, i0+R), (W-i0-R, W)):
        f.wall(MURO, a, b, 9.4, podio+.6, d=.004)
    for a, b in ((6.75, 7.65), (9.65, 10.55)):
        banda(t.core, f, MALVA, a, b, 9.4, techo+.4, 0, .14, True, False)
    for y, _ in extra:
        y -= 1.05
        for a, b in ((2.7, 5.9), (W-5.9, W-2.7)):
            banda(t.mid, f, MALVA, a-.1, b+.1, y-.05, y+1.05, 0, .12)
            # Pointed window head over four lights.
            m = (a+b)/2
            f.shape(('Glass', '39535c'), [(a, y+2.1), (m, y+2.5), (b, y+2.1)], .012, t.mid)
            for u, v, w_, z_ in ((a-.08, 2.1, m, 2.5), (m, 2.5, b+.08, 2.1)):
                f.shape(MURO, [(u, y+v), (u, y+v+.16), (w_, y+z_+.16), (w_, y+z_)], .09, t.mid)
            f.quad(MARCO, m-.025, m+.025, y+2.1, y+2.47, .03, t.near)
    # Round pilasters with capitals at the podium corners.
    for u in (.5, W-.5):
        c = f.at(u, 0, .05)[:2]
        columna(t, t.mid, MALVA, c, 9.4, podio+.2, .45, .45, 14)
        for y, r in ((podio+.2, .55), (podio+.38, .66)):
            columna(t, t.mid, ('Concrete', '93867f'), c, y, y+.2, r, r+.04, 14)
    # Tower flanks, half a metre inside the podium.
    N, O, S, E = t.contorno(P.caja(i0, W-i0, 0, D-.4))
    L = O.width
    z0 = podio-.02
    # Rounded corners towards the street.
    for lado in (0, 1):
        arco = [(i0+R*(1-cos(pi/2*m/4)), R*(1-sin(pi/2*m/4))) for m in range(5)]
        pts = [P(W-u if lado else u, d) for u, d in (arco[::-1] if lado else arco)]
        for f_ in t.contorno(pts, close=False):
            f_.quad(MURO, 0, f_.width, z0, techo+1)
    # West: thin slabs with rounded ends in two groups around a deep notch.
    fondo, hondo = -.55, -1.9
    O.wall(MURO, R, 3.3, z0, techo+1)
    O.wall(MURO, 3.3, L, techo-.35, techo+1)
    t.core.face(SOMBRA, *[O.at(u, techo-.35, d) for u, d in ((3.3, 0), (L, 0), (L, fondo), (3.3, fondo))])
    O.quad(SOMBRA, 3.3, 11, z0, techo-.35, fondo)
    O.quad(SOMBRA, 11, 15, z0, techo-.35, hondo)
    O.quad(SOMBRA, 15, L, z0, techo-.35, fondo)
    for u, a, b, v in ((3.3, 0, fondo, 1), (11, fondo, hondo, 1), (15, fondo, hondo, -1)):
        pts = [O.at(u, z0, a), O.at(u, z0, b), O.at(u, techo-.35, b), O.at(u, techo-.35, a)]
        t.core.face(MURO, *(pts if v > 0 else pts[::-1]))
    O.wall(MURO, L-.3, L, z0, techo-.35)
    for i, y in enumerate(piso):
        if i:
            for a, b, r0, r1 in ((3.3, 11.6, 0, 1), (14.4, L-.1, 1, 0)):
                arco = []
                for end, u, sgn in ((r0, a, 1), (r1, b, -1)):
                    pts = [(u+sgn*(1-sin(pi/2*m/4))*1.2, .3-.85+.85*cos(pi/2*m/4)) for m in range(5)] if end else [(u, .3)]
                    arco += [(x, d) for x, d in (pts[::-1] if sgn > 0 else pts)]
                t.prisma(t.mid, LOSA, [O.at(u, 0, d)[:2] for u, d in [(a, fondo)]+arco+[(b, fondo)]], y-.14, y)
        for u in (7.6, 10.3):
            banda(t.mid, O, MURO, u, u+.45, y, y+H-.14, fondo, -.25, True, False, False)
        for u in (15.6, 20.2, 24.8):
            banda(t.mid, O, MURO, u, u+.5, y, y+H-.14, fondo, -.25 if u > 16 else .1, True, False, False)
        ventana(t, O, 8.5, 9.2, y+1.3, y+2, fondo, HUECO, ALUMINIO, 1)
        ventana(t, O, 11.6, 13.3, y+.9, y+2.2, hondo, VIDRIO, ALUMINIO, 2)
        for u in (17, 21.6, 26.3):
            ventana(t, O, u, u+1.6, y+.95, y+2.15, fondo, VIDRIO, MARCO, 2, 2)
        for u in (5.2, 18.8, 23.3, 28):
            if rng.random() < .75:
                banda(t.near, O, ('Metal', 'd3d4cf'), u, u+.75, y+.02, y+.55, fondo+.15, fondo+.5)
                O.quad(('Concrete', '8f8a83'), u+.3, u+.36, y+.55, y+rng.uniform(1.3, 2.2), fondo+.016, t.near)
    # East: open galleries with white upstands between short piers.
    fondo = -.75
    E.wall(MURO, L-2.9, L-R, z0, techo+1)
    E.wall(MURO, 0, L-2.9, techo-.25, techo+1)
    E.wall(MURO, 0, .5, z0, techo-.25)
    E.recess(MURO, .5, L-2.9, z0, techo-.25, fondo, 0)
    E.quad(SOMBRA, .5, L-2.9, z0, techo-.25, fondo)
    bordes = [.5, 5.6, 10.7, 15.9, 21.2, L-2.9]
    for i, y in enumerate(piso):
        banda(t.core if i else t.mid, E, MURO, .5, L-2.9, y-.15, y+.75, fondo+.2, .02, False, True, True)
        for u in bordes[1:-1]:
            banda(t.mid, E, MURO, u-.3, u+.3, y+.75, y+H-.15, fondo, -.02, True, False, False)
        for k, (a, b) in enumerate(zip(bordes, bordes[1:])):
            if k == 4:
                ventana(t, E, a+.7, a+1.3, y+1.55, y+2.15, fondo, HUECO, ALUMINIO, 1)
            elif i < K-1 or k != 3:
                ventana(t, E, a+2.2, a+3.9, y+1.05, y+2.35, fondo, VIDRIO, MARCO, 2, 2)
            if rng.random() < .8:
                banda(t.near, E, ('Metal', 'd3d4cf'), b-1.5, b-.75, y+.77, y+1.3, fondo+.22, fondo+.55)
                E.quad(('Concrete', '77726c'), b-1, b-.94, y+1.4, y+2.5, fondo+.016, t.near)
    muro(t, S, MURO, 0, S.width, z0, techo+1, [pila(filas, u, u+2, cols=2, tela=0) for u in (3, 7, 11)])
    # Roof: parapet, gabled hood, steel canopy and the stepped lift tower.
    arco = [(i0+R*(1-cos(pi/2*m/4)), R*(1-sin(pi/2*m/4))) for m in range(5)]
    cubierta = [P(u, d) for u, d in arco[::1]]+[P(W-u, d) for u, d in arco[::-1]]+[P(W-i0, D-.4), P(i0, D-.4)]
    t.tapa(t.core, AZOTEA, cubierta, techo)
    t.pretil(t.core, MURO, cubierta, techo, techo+1.02, .2)
    cejas = [(6.6, techo+1.02), (8.65, techo+1.9), (10.7, techo+1.02)]
    f.shape(MURO, [(6.75, techo+.9), (6.75, techo+1.05), (8.65, techo+1.85), (10.55, techo+1.05), (10.55, techo+.9)], .1, t.core)
    for (a, b), (c, d) in zip(cejas, cejas[1:]):
        hi = [f.at(u, y+.14, e_) for u, y, e_ in ((a, b, -1.1), (c, d, -1.1), (c, d, .5), (a, b, .5))]
        lo = [(x, z, h-.14) for x, z, h in hi]
        t.core.solid(TEJA, lo, hi)
    for a, b, c, d, h in ((6.2, 10.6, 6, 10.4, 12.4), (6.2, 10.6, 10.4, 14, 9.4), (5.6, 11, 14, 17.5, 6.2), (5.2, 11.4, 17.5, 21.5, 2.6)):
        t.prisma(t.core, MURO, P.caja(a, b, c, d), techo, techo+h, False, AZOTEA)
        t.prisma(t.mid, LOSA, P.caja(a-.15, b+.15, c-.15, d+.15), techo+h, techo+h+.14)
        g = t.frente(P(b, c), P(b, d))
        ventana(t, g, .8, 1.9, techo+h-2, techo+h-1.1, 0, HUECO, ALUMINIO, 2)
    CHAPA = ('Metal', '6b4f45')
    for u0, u1, y0, y1 in ((11.2, W-.9, 2.9, 5),):
        quad = [(*P(u, d), t.floor+techo+y) for u, d, y in ((u0, 5, y1), (u1, 5, y0), (u1, 14, y0), (u0, 14, y1))]
        t.mid.solid(CHAPA, [(x, z, h) for x, z, h in reversed(quad)], [(x, z, h+.12) for x, z, h in reversed(quad)])
        for u, d, y in ((u1-.3, 5.4, y0), (u1-.3, 13.6, y0), (u0+.3, 5.4, y1-.1), (u0+.3, 13.6, y1-.1)):
            columna(t, t.mid, ACERO, P(u, d), techo, techo+y, .07, .07, 6)
    t.prisma(t.mid, ('Concrete', '8d6f62'), P.caja(11.1, 11.4, 5.5, 13.5), techo, techo+4.9, False)
    t.near.tube(ALUMINIO, [(*P(W-1, .5), t.floor+techo+1), (*P(W-1, .5), t.floor+techo+4)], .03, 4)
    # Portico. Half its depth is taken inside the outline so it stays off the sidewalk.
    fuera, dentro, y1, y2 = 2.45, -3.6, 8, 10
    f.recess(GRANITO, .35, W-.35, t.base, y1+.04, dentro, 0)
    for a, b in ((0, .35), (W-.35, W)):
        f.wall(GRANITO, a, b, t.base, 9.4)
    f.quad(PIEDRA, .35, W-.35, 3.2, 4.9, dentro)
    f.quad(HUECO, .35, W-.35, 4.9, y1, dentro)
    f.quad(HUECO, .35, W-.35, t.base, 3.2, dentro-.02)
    f.quad(GRANITO, .35, W-.35, 7.1, y1, dentro+.02, t.mid)
    for a, b in ((.4, 3.6), (W-3.6, W-.4), (6.2, 6.9), (10.4, 11.1)):
        banda(t.mid, f, GRANITO, a, b, t.base, 3.2, dentro-.02, dentro+.35, True, False, False)
    reticula(t, f, ('Metal', '6e6a64'), 6.9, 10.4, .05, 3.1, .88, 1.5, dentro, .06)
    for a in range(1, 6):
        banda(t.mid, f, GRANITO, a*W/6-.3, a*W/6+.3, 4.9, 7.1, dentro, dentro+.25, True, False, False)
    baranda(t, f, ALUMINIO, .4, W-.4, 4.9, .95, dentro+.3, 1.1)
    for y in (5.2, 5.45, 5.65):
        f.quad(ALUMINIO, .4, W-.4, y, y+.03, dentro+.31, t.near)
    banda(t.mid, f, ('Concrete', '55504b'), 6.4, 10.9, 3.6, 4.5, dentro, dentro+.14)
    # Entablature, pediment and ceiling lights.
    # The side beam is one flat face from the soffit to the roof edge.
    banda(t.core, f, MURO, .1, W-.1, y1, y2, dentro, fuera, True, True, True)
    c = W/2
    f.shape(MURO, [(.1, y2), (c, 12), (W-.1, y2)], fuera-.1)
    for (a, b), (u, v) in (((.1, y2), (c, 12.1)), ((c, 12.1), (W-.1, y2))):
        hi = [f.at(x, y+.2, d) for x, y, d in ((a, b, 0), (u, v, 0), (u, v, fuera), (a, b, fuera))]
        t.core.solid(MURO, [(x, z, h-.2) for x, z, h in hi], hi)
        f.shape(LOSA, [(a, b+.13), (a, b+.2), (u, v+.2), (u, v+.13)], fuera+.03, t.mid)
    banda(t.mid, f, LOSA, .1, W-.1, y2-.16, y2, fuera-.02, fuera+.05, True)
    anillo = [(c+.42*cos(tau*i/10), 10.75+.42*sin(tau*i/10)) for i in range(11)]
    for (a, b), (u, v) in zip(anillo, anillo[1:]):
        t.near.tube(MALVA, [f.at(a, b, fuera-.05), f.at(u, v, fuera-.05)], .06, 4)
    # Grey soffit with rows of recessed round lights.
    t.mid.face(('Concrete', '8d8a86'), *[f.at(u, y1-.015, d) for u, d in ((.3, dentro), (W-.3, dentro), (W-.3, fuera-.2), (.3, fuera-.2))])
    for i in range(8):
        for k in range(4):
            x, d = 1.7+i*(W-3.4)/7, -2.9+k*1.5
            for color, r, y in ((ALUMINIO, .25, .028), (('Concrete', 'ffdf6e'), .19, .041)):
                t.near.face(color, *[f.at(x+r*cos(tau*m/10), y1-y, d-r*sin(tau*m/10)) for m in range(10)])
    for u in (.85, 5.9, W-5.9, W-.85):
        q = f.at(u, 0, fuera-.72)[:2]
        columna(t, t.mid, GRANITO, q, .35, y1-.7, .52, .44, 16)
        for y, h, r in ((t.base, .35-t.base, .66), (y1-.7, .16, .52), (y1-.54, .22, .6), (y1-.32, .32, .7)):
            columna(t, t.mid, ('Concrete', '94897e'), q, y, y+h, r, r, 16)
    t.prisma(t.mid, ('Concrete', 'a39a8f'), [f.at(u, 0, d)[:2] for u, d in ((.15, dentro), (W-.15, dentro), (W-.15, fuera), (.15, fuera))], t.base, .05, False)


TORRES = dict(waldorf=waldorf, palmeras=palmeras, gemelas=gemelas, banco=banco, hotel=hotel)
if __name__ == '__main__':
    for nombre, torre in TORRES.items():
        if not getattr(scene, 'solo', None) or nombre in scene.solo:
            torre()
    scene.build('Five high-rises of Bella Vista beside Calle Uruguay. Roof equipment, recess depths and hidden faces are estimated.',
                limit=150000, far_limit=8000)
