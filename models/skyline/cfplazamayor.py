# SPDX-License-Identifier: GPL-3.0-or-later
"""Casco Antiguo · Frentes de Plaza Mayor.

Mapped: five building outlines, their patios and storey tags come from
OpenStreetMap. Observed in open Mapillary captures (2015 to 2026) and Wikimedia
Commons photographs: the four walls of the Museo del Canal, the plaza front and
both side walls of the Palacio Municipal, three walls of the Hotel Central, the
plaza front of Casa Lefevre and the two street walls of Casa Góngora.
Storey heights, bays, openings and colours are read by eye or scaled against
the mapped widths, so they are estimates. Inferred from the same building or
the block: party walls, patios, flat roofs, rear roof slopes, the side windows
of the tower, and the bay count of the museum's east wall. Signs, plaques and
arms are blank shapes. The sculpture groups are abstract masses.
"""
from math import atan2, ceil, cos, dist, hypot, pi, sin, tau
from pathlib import Path
import sys

from shapely import LineString, MultiLineString, Point, Polygon, box, constrained_delaunay_triangles, get_parts, line_merge, maximum_inscribed_circle, union_all
from shapely.geometry.polygon import orient
from shapely.ops import substring

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, polygons, shift
from casco_kit import Building, Front, arc, shade

scene = Scene(__file__, 1598)
rng = scene.rng
C = lambda h: ('Concrete', h)
M = lambda h: ('Metal', h)
V = lambda h: ('Glass', h)
NEGRO, HIERRO, HUECO = M('1b1d1e'), M('23282a'), V('1f282b')
CRISTAL, CLARO = V('3b4d54'), V('71868c')
MARMOL, CEMENTO = C('dcd9cf'), C('a5a39b')
HOJA = ('3f6b2e', '55833a', '2f5526', '6a9645')
FONDO = .45                      # the simple core sits this far behind a composed wall


# Plan helpers -----------------------------------------------------------------
def triangulos(shape):
    for poly in polygons(shape):
        for tri in get_parts(constrained_delaunay_triangles(poly)):
            p, q, r = tri.exterior.coords[:3]
            k = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(k) > 2e-4:
                yield (p, q, r) if k > 0 else (p, r, q)


def tapa(part, color, shape, h, abajo=False):
    """Level face seen from above, or from below."""
    for t in triangulos(shape):
        part.face(color, *[(*p, h) for p in (t[::-1] if abajo else t)])


def losa(part, color, shape, y0, y1, canto=None):
    """Level slab of any outline, in absolute heights."""
    tapa(part, color, shape, y1)
    tapa(part, color, shape, y0, True)
    for poly in polygons(shape):
        poly = orient(poly, 1)
        for ring in (poly.exterior, *poly.interiors):
            for a, b in zip(ring.coords, ring.coords[1:]):
                if dist(a, b) > .01:
                    part.face(canto or color, (*a, y0), (*b, y0), (*b, y1), (*a, y1))


def faldon(part, color, shape, h, p, a, n, slope, bajo=None, canto=.1):
    """Roof plane over a plan shape. h(x, z) is its height, p a point of the eave,
    a the eave direction and n the outward normal."""
    k = hypot(1, slope)
    for t in triangulos(shape):
        part.face(color, *[(*q, h(*q)) for q in t],
                  uv=[((q[0]-p[0])*a[0]+(q[1]-p[1])*a[1], -((q[0]-p[0])*n[0]+(q[1]-p[1])*n[1])*k) for q in t])
        if bajo:
            part.face(bajo, *[(*q, h(*q)-canto) for q in t[::-1]])
    if bajo:
        for poly in polygons(shape):
            ring = list(orient(poly, 1).exterior.coords)
            for s, t in zip(ring, ring[1:]):
                if dist(s, t) > .02:
                    part.face(bajo, (*s, h(*s)-canto), (*t, h(*t)-canto), (*t, h(*t)), (*s, h(*s)))


class Muro(Front):
    """Composed wall. Flat shapes are given as (u, y) points in any order of turn."""
    fondo = None
    libres = (False, False)     # street corners at u = 0 and u = width

    def esquinas(self, u0, u1):
        """1 at an end that turns a street corner, so raised work closes there with a mitre."""
        return float(self.libres[0] and abs(u0) < .002), float(self.libres[1] and abs(u1-self.width) < .002)

    def box(self, color, u0, u1, y0, y1, d0, d1, part=None, back=False):
        if any(self.esquinas(u0, u1)):
            self.perfil(color, u0, u1, [(d0, y1), (d1, y1), (d1, y0), (d0, y0)], part, False)
            return
        part = part or self.part
        antes = len(part.faces)
        super().box(color, u0, u1, y0, y1, d0, d1, part, back)
        if y0 < min(self.cota(u0), self.cota(u1))-.15:
            del part.faces[antes]           # underside below the sidewalk

    def cota(self, u, d=.6):
        """Sidewalk height beside a point of the wall, over the building's floor."""
        return scene.walk_y(*self.at(u, 0, d)[:2])-self.floor

    def bajo(self, u0, u1):
        n = max(2, ceil(abs(u1-u0)/2))
        return [self.cota(u0+(u1-u0)*i/n) for i in range(n+1)]

    def poly(self, color, pts, d=0, part=None):
        pts = [p for i, p in enumerate(pts) if dist(p, pts[i-1]) > 1e-4]
        if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1])) > 0:
            pts = pts[::-1]
        (part or self.part).face(color, *[self.at(u, y, d) for u, y in pts])

    def relieve(self, color, shape, d0, d1, part=None, lados=True):
        """Raised flat ornament from a Shapely shape or a list of points."""
        part = part or self.part
        shape = shape if hasattr(shape, 'geom_type') else Polygon(shape)
        for poly in polygons(shape):
            simple = not poly.interiors and len(poly.exterior.coords) < 6
            for t in ([list(poly.exterior.coords)[:-1]] if simple else [list(t) for t in triangulos(poly)]):
                self.poly(color, t, d1, part)
            if not lados:
                continue
            o = orient(poly, -1)
            for ring in (o.exterior, *o.interiors):
                pts = list(ring.coords)
                for p, q in zip(pts, pts[1:]):
                    if dist(p, q) > .004:
                        part.face(color, self.at(*p, d0), self.at(*q, d0), self.at(*q, d1), self.at(*p, d1))

    def pared(self, color, pts, huecos=(), d=0, reveal=.3, jamb=None, part=None, lejos=True):
        """Wall panel with openings of any outline and their reveals."""
        part = part or self.part
        rings = [Polygon(h) for h in huecos]
        for t in triangulos(Polygon(pts, [list(r.exterior.coords) for r in rings])):
            self.poly(color, list(t), d, part)
        for r in rings:
            ring = list(orient(r, -1).exterior.coords)
            piso = min(v[1] for v in ring)
            for p, q in zip(ring, ring[1:]):
                if dist(p, q) > .004:
                    if p[1] == q[1] == piso:        # leave the threshold or sill on top
                        p, q = (p[0], piso-.012), (q[0], piso-.012)
                    part.face(jamb(r.bounds) if callable(jamb) else jamb or color, self.at(*p, d), self.at(*q, d), self.at(*q, d-reveal), self.at(*p, d-reveal))
            if lejos and self.fondo:
                a, b, c, e = r.bounds
                self.quad(HUECO, a, c, b, e, .012-FONDO, self.fondo)

    def perfil(self, color, u0, u1, pts, part=None, tapas=True, cubierto=False):
        """Solid with a side profile of (d, y) points, drawn from top to bottom on its outside.
        cubierto leaves out the top, where a slab or sill lies on it."""
        part = part or self.part
        i, j = self.esquinas(u0, u1)
        for (a, y), (b, z) in list(zip(pts, pts[1:]))[cubierto:]:
            part.face(color, self.at(u1+j*b, z, b), self.at(u0-i*b, z, b), self.at(u0-i*a, y, a), self.at(u1+j*a, y, a))
        if tapas and not j:
            part.face(color, *[self.at(u1, y, d) for d, y in pts])
        if tapas and not i:
            part.face(color, *[self.at(u0, y, d) for d, y in reversed(pts)])

    def mensula(self, color, u, w, y, h, out, part=None, d=0):
        """Scrolled bracket centred on u. Its top is at y."""
        s = [(0, 0), (1, 0), (1.04, -.16), (.94, -.36), (.66, -.42), (.5, -.58), (.44, -.84), (.3, -1), (0, -1)]
        self.perfil(color, u-w/2, u+w/2, [(d+a*out, y+b*h) for a, b in s], part or self.near, cubierto=True)

    def taco(self, color, u, w, y, h, out, part=None, d=0, cubierto=False):
        """Small sill console."""
        self.perfil(color, u-w/2, u+w/2, [(d, y), (d+out, y), (d+out, y-h*.35), (d+out*.5, y-h), (d, y-h)], part or self.near, cubierto=cubierto)

    def disco(self, color, u, y, r, d0, d1, part=None, n=8):
        self.relieve(color, [(u+r*cos(tau*i/n), y+r*sin(tau*i/n)) for i in range(n)], d0, d1, part or self.near)

    def raya(self, color, a, b, w, d, part=None):
        """Thin flat stroke between two (u, y) points."""
        L = dist(a, b)
        s = (-(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2)
        self.poly(color, [(a[0]-s[0], a[1]-s[1]), (a[0]+s[0], a[1]+s[1]), (b[0]+s[0], b[1]+s[1]), (b[0]-s[0], b[1]-s[1])], d, part or self.near)

    def cinta(self, color, pts, w, d, part=None):
        """Flat ribbon along a curve. Its segments share their corners, so bends stay closed."""
        lados = []
        for i, p in enumerate(pts):
            a, b = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
            L = dist(a, b)
            n = (-(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2)
            lados.append(((p[0]-n[0], p[1]-n[1]), (p[0]+n[0], p[1]+n[1])))
        for (a, b), (c, e) in zip(lados, lados[1:]):
            self.poly(color, [a, b, e, c], d, part or self.near)

    def abanico(self, color, u0, u1, y, rise, e, rayos=7, cubo=.2, part=None):
        """Radial bars and hub in an arched head."""
        c, r = (u0+u1)/2, (u1-u0)/2
        for i in range(1, rayos+1):
            t = pi*i/(rayos+1)
            self.raya(color, (c-r*cubo*cos(t), y+rise*cubo*sin(t)), (c-r*.97*cos(t), y+rise*.97*sin(t)), .035, e, part)
        self.poly(color, arc(c-r*cubo, c+r*cubo, y, rise*cubo, 6), e+.004, part or self.near)

    def hojas(self, u0, u1, y0, y1, e, color, n, filas, borde=.075):
        """Door or window leaves. filas: (from, to, kind[, rows]) as fractions of the height.
        kind: vidrio, panel or persiana. The backing is already painted in color."""
        palido = int(color[1][:2], 16) > 150
        w, oscuro, claro = (u1-u0)/n, (color[0], shade(color[1], .8 if palido else .55)), (color[0], shade(color[1], 1.04 if palido else 1.25))
        for i in range(n):
            a, b = u0+i*w+borde, u0+(i+1)*w-borde
            if i:
                self.quad(oscuro, u0+i*w-.011, u0+i*w+.011, y0, y1, e+.012, self.near)
            for lo, hi, tipo, *k in filas:
                y, z = y0+(y1-y0)*lo+borde/2, y0+(y1-y0)*hi-borde/2
                if tipo == 'vidrio':
                    k = k[0] if k else 1
                    for j in range(k):
                        s = (z-y)/k
                        self.quad(CRISTAL, a, b, y+j*s+(.02 if j else 0), y+(j+1)*s-(.02 if j < k-1 else 0), e+.016, self.near)
                elif tipo == 'claro':
                    self.quad(CLARO, a, b, y, z, e+.016, self.near)
                elif tipo == 'panel':
                    self.quad(oscuro, a, b, y, z, e+.014, self.near)
                    self.quad(claro, a+.035, b-.035, y+.035, z-.035, e+.026, self.near)
                else:
                    self.quad(oscuro, a, b, y, z, e+.014, self.near)
                    m = max(3, round((z-y)/(.105 if y < 6 else .14)))
                    for j in range(m):
                        v = y+(z-y)*j/m
                        self.near.face(claro, self.at(b, v, e+.04), self.at(a, v, e+.04),
                                       self.at(a, v+(z-y)/m*.72, e+.02), self.at(b, v+(z-y)/m*.72, e+.02))

    def barras(self, color, u0, u1, y, h, d, paso=.13, nudo=False, d0=None):
        """Iron railing of flat bars. d0 adds the two returns to the wall."""
        for a, b in ((h-.05, h), (.06, .1)):
            self.box(color, u0, u1, y+a, y+b, d-.02, d+.02, self.near, True)
        n = max(1, round((u1-u0)/paso))
        for i in range(n+1):
            u = u0+(u1-u0-.024)*i/n
            self.quad(color, u, u+.024, y+.1, y+h-.05, d, self.near)
            if nudo and 0 < i < n:
                m = y+h*.52
                self.poly(color, [(u-.018, m), (u+.012, m+.06), (u+.042, m), (u+.012, m-.06)], d+.008, self.near)
        if d0 is not None:
            for u in (u0, u1):
                m = max(2, round((d-d0)/.16))
                for i in range(m):
                    s = d0+(d-d0)*i/m
                    self.near.face(color, self.at(u, y, s), self.at(u, y+h, s), self.at(u, y+h, s+.024), self.at(u, y, s+.024))
                for a, b in ((h-.05, h), (.06, .1)):
                    self.near.face(color, self.at(u, y+a, d0), self.at(u, y+b, d0), self.at(u, y+b, d), self.at(u, y+a, d))

    def malla(self, color, u0, u1, y, h, d, paso=.135):
        """Railing of waved bars that meet at beads, as on the hotel."""
        self.box(color, u0, u1, y+h-.05, y+h, d-.022, d+.022, self.near, True)
        self.quad(color, u0, u1, y+.05, y+.085, d, self.near)
        n = max(1, round((u1-u0)/paso))
        s = (u1-u0)/n
        ys = [y+.085, y+h*.3, y+h*.52, y+h*.74, y+h-.05]
        for i in range(n):
            c, k = u0+(i+.5)*s, 1 if i % 2 else -1
            us = [c-k*s*.05, c+k*s*.42, c-k*s*.42, c+k*s*.42, c-k*s*.05]
            for a, b in zip(zip(us, ys), zip(us[1:], ys[1:])):
                self.raya(color, a, b, .022, d)
            self.poly(color, [(us[2]-.03, ys[2]), (us[2], ys[2]+.045), (us[2]+.03, ys[2]), (us[2], ys[2]-.045)], d+.006, self.near)

    def farol(self, u, y, d=0, k=1.):
        """Globe lantern on a scrolled arm."""
        self.box(NEGRO, u-.05*k, u+.05*k, y-.1*k, y+.45*k, d, d+.04, self.near)
        for a, b in (((.04, .3), (.42, .12)), ((.04, -.05), (.42, .08)), ((.16, .22), (.2, -.02))):
            p, q = self.at(u, y+a[1]*k, d+a[0]*k), self.at(u, y+b[1]*k, d+b[0]*k)
            self.near.tube(NEGRO, [p, q], .018*k, 4)
        x, z, h = self.at(u, y, d+.42*k)
        self.near.post(NEGRO, (x, z), (x, z), h+.05*k, h+.16*k, .05*k, .11*k, 6)
        self.near.post(V('dcd8c4'), (x, z), (x, z), h+.16*k, h+.46*k, .1*k, .15*k, 6, False)
        self.near.post(NEGRO, (x, z), (x, z), h+.46*k, h+.68*k, .18*k, .03*k, 6)

    def farola_colgante(self, u, y, d, largo):
        x, z, h = self.at(u, y, d)
        self.near.post(NEGRO, (x, z), (x, z), h-largo, h, .012, .012, 3, False)
        self.near.post(V('cfc9a8'), (x, z), (x, z), h-largo-.34, h-largo-.06, .07, .12, 6)
        self.near.post(NEGRO, (x, z), (x, z), h-largo-.06, h-largo+.06, .14, .03, 6, False)

    def chorreo(self, pared, u0, u1, y, n, largo, d=.008, tonos=(.95, .91)):
        """Rain marks: thin parallel strips of uneven length, one tone darker than the wall."""
        for _ in range(n):
            u, w, L = rng.uniform(u0, u1-.1), rng.uniform(.025, .085), largo*rng.uniform(.12, 1)**1.4
            self.poly(C(shade(pared[1], rng.choice(tonos))), [(u, y), (u+w, y), (u+w, y-L), (u, y-L*rng.uniform(.94, 1))], d, self.near)

    def rustico(self, a, b, alto, tonos, d0=.04):
        """Rough stucco at the foot of a wall: pitted low relief with an uneven top edge.
        It follows the falling sidewalk, in short patches and broken courses."""
        n, m = max(2, round((b-a)/.19)), 4
        alta = max(self.bajo(a, b))
        cota = [self.cota(a+(b-a)*i/n) for i in range(n+1)]
        cima = lambda i: .6*alta+.4*cota[i]+alto
        self.box(C(tonos[0]), a, b, self.base, min(cima(0), cima(n))-.06, 0, d0+.006)
        giro = self.esquinas(a, b)
        malla = []
        surco = {2: 0}
        for i in range(n+1):
            borde = i in (0, n)
            g = -giro[0] if i == 0 else giro[1] if i == n else 0
            pie, top = cota[i]-.14, cima(i)+(0 if borde else rng.uniform(-.04, .04))
            for j in surco:
                if surco[j] == 0:
                    surco[j] = rng.choice((-7, -5, -4, 1, 2, 3))
            col = []
            for j in range(m+1):
                d = d0+(.045 if g else rng.uniform(.026, .05))
                if j in surco and surco[j] > 0 and not g:
                    d = d0+.016
                if j == m:
                    d = d0+.03
                y = pie+(top-pie)*j/m+(0 if j in (0, m) else rng.uniform(-.022, .022))
                col.append((a+(b-a)*i/n+(0 if borde else rng.uniform(-.045, .045))+g*d, y, d))
            for j in surco:
                surco[j] -= 1 if surco[j] > 0 else -1
            malla.append(col)
        mancha, resto = [0]*m, [0]*m
        for p, q in zip(malla, malla[1:]):
            for j in range(m):
                if resto[j] <= 0:
                    mancha[j], resto[j] = rng.choice((0, 0, 1, 2)), rng.choice((2, 3, 4, 5))
                resto[j] -= 1
                e, f, g, h = (self.at(*v) for v in (q[j], p[j], p[j+1], q[j+1]))
                c = C(tonos[mancha[j]])
                for t in ((e, f, g), (e, g, h)) if rng.random() < .5 else ((e, f, h), (f, g, h)):
                    self.near.face(c, *t)
            e, f = p[m], q[m]
            self.near.face(C(tonos[0]), self.at(*f), self.at(*e), self.at(e[0], e[1]+.012, 0), self.at(f[0], f[1]+.012, 0))
        for col, g in ((malla[0], giro[0]), (malla[-1], giro[1])):
            if not g:
                for p, q in zip(col, col[1:]):
                    self.near.face(C(tonos[1]), self.at(p[0], p[1], 0), self.at(*p), self.at(*q), self.at(q[0], q[1], 0))

    def placa(self, color, u0, u1, y0, y1, d=0, out=.03):
        self.box(color, u0, u1, y0, y1, d, d+out, self.near)


def arco(u0, u1, y0, spring, rise, n=10):
    """Outline of an arched opening."""
    return [(u0, y0)]+arc(u0, u1, spring, rise, n)+[(u1, y0)]


def rect(u0, u1, y0, y1):
    return [(u0, y0), (u0, y1), (u1, y1), (u1, y0)]


def volutas(campo, n, tope, w):
    """Scroll lace for a field: curls of falling size, each opening from the one it touches."""
    libre, hechas, curvas = campo.buffer(-.004), [], []
    for _ in range(n):
        m = maximum_inscribed_circle(libre, tolerance=.002)
        (x, y), r = m.coords[0], min(m.length, tope)
        if r < .03:
            break
        # The curl starts where it meets its nearest neighbour and turns the other way, like an S.
        v = min(hechas, key=lambda h: dist(h[:2], (x, y))-h[2]) if hechas else (x, y+1, 0, 1)
        giro, a = -v[3], atan2(v[1]-y, v[0]-x)
        pasos = ([.092]*10+[.19]*2) if r > .08 else ([.125]*7+[.21]) if r > .045 else [.17]*5
        t, R, curva = 0, r-w/2+.004, []
        for paso in [0]+pasos:
            t += paso
            q = R*(1.03-.2*t-.72*max(0, t-.6)/.7)
            curva.append((x+q*cos(a+giro*tau*t), y+q*sin(a+giro*tau*t)))
        # Its tail swings out into the neighbour and ties the two together.
        curva[0] = (x+R*1.22*cos(a-giro*.25), y+R*1.22*sin(a-giro*.25)) if len(hechas) else curva[0]
        curvas.append((curva, w if r > .045 else w*.7))
        hechas.append((x, y, r, giro))
        libre = libre.difference(Point(x, y).buffer(r, 12))
    return curvas


def orla(pts, w, piso=None):
    """Band of width w round an opening, open at the bottom."""
    hole = Polygon(pts)
    y = min(p[1] for p in pts) if piso is None else piso
    a, _, b, top = hole.bounds
    return hole.buffer(w, join_style='mitre', mitre_limit=2).difference(hole).intersection(box(a-w-1, y, b+w+1, top+w+1))


class Casa(Building):
    calle = frozenset()         # edges that face a street
    """Mapped outline with one floor level, a simple core and composed walls in front of it."""
    def __init__(self, ref, nombre, piso, sink=.5):
        super().__init__(scene, ref, nombre, [1], C('e0ddd4'), sink=sink)
        self.nombre, self.ring = nombre, list(self.shape.exterior.coords)[:-1]
        self.base += self.floor-piso
        self.floor = piso
        for f in self.edges:
            f.floor = piso

    def parte(self, nombre, near=False, coleccion='Edificios'):
        return scene.part('Detalle de fachadas' if near else coleccion, f'{"Near" if near else "Mid"} {nombre} · {self.nombre}')

    def muro(self, i, nombre, p=None, q=None, fondo=True):
        """Composed wall on edge i, or between two free plan points."""
        ring = self.ring
        p, q = (ring[i], ring[(i+1) % len(ring)]) if p is None else (p, q)
        f = Muro(self.parte('Muro '+nombre), self.parte('Detalle '+nombre, True), p, q, self.floor)
        f.fondo = self.core if fondo else None
        f.base = self.base
        if i is not None and len(ring) == 4:
            f.libres = ((i+1) % 4 in self.calle and i in self.calle, (i-1) % 4 in self.calle and i in self.calle)
        return f

    def lados(self, offs, ring=None):
        """Ends of every edge moved outward by its own offset, with mitred corners."""
        ring = ring or self.ring
        n, out = len(ring), []
        line = []
        for i in range(n):
            p, q = ring[i], ring[(i+1) % n]
            a = axis(p, q)
            line.append((p, q, a, (a[1], -a[0])))
        for i in range(n):
            p, q, a, m = line[i]
            ends = []
            for j, v in ((i-1, p), ((i+1) % n, q)):
                b, k = line[j][2], line[j][3]
                det = a[0]*b[1]-a[1]*b[0]
                base = v[0]+m[0]*offs[i], v[1]+m[1]*offs[i]
                if abs(det) < .08:
                    ends.append(base)
                    continue
                # Slide along this edge until the neighbour's offset line.
                s = (offs[j]-((base[0]-v[0])*k[0]+(base[1]-v[1])*k[1]))/(a[0]*k[0]+a[1]*k[1])
                ends.append((base[0]+a[0]*s, base[1]+a[1]*s))
            out.append(tuple(ends))
        return out

    def anillo(self, part, color, perfil, aristas=None, ring=None, colores=None, tapas=True, uv=False):
        """Moulding swept round the chosen edges. perfil: (offset, y) from bottom to top along its outside."""
        ring = ring or self.ring
        n = len(ring)
        aristas = range(n) if aristas is None else aristas
        filas = [self.lados([o if i in aristas else 0 for i in range(n)], ring) for o, _ in perfil]
        run = [0]
        for (o, y), (p, z) in zip(perfil, perfil[1:]):
            run.append(run[-1]+hypot(p-o, z-y))
        for i in aristas:
            a = axis(ring[i], ring[(i+1) % n])
            for k, ((o, y), (p, z)) in enumerate(zip(perfil, perfil[1:])):
                s, t = filas[k][i], filas[k+1][i]
                pts = [(*s[0], self.floor+y), (*s[1], self.floor+y), (*t[1], self.floor+z), (*t[0], self.floor+z)]
                m = ring[i]
                maps = [((x-m[0])*a[0]+(w-m[1])*a[1], run[k+(j > 1)]) for j, (x, w, _) in enumerate(pts)] if uv else None
                part.face(colores[k] if colores else color, *pts, uv=maps)
            for j, e in (((i-1) % n, 0), ((i+1) % n, 1)):
                if tapas and j not in aristas:
                    pts = [(*fila[i][e], self.floor+y) for fila, (_, y) in zip(filas, perfil)]
                    if len({tuple(round(v, 4) for v in p) for p in pts}) > 2 and abs(perfil[0][0]) < 1e-6:
                        part.face(colores[0] if colores else color, *pts)
        return filas

    def nucleo(self, color, y1, aristas, y0=None, medianera=None, ring=None):
        """Plain core walls: inset behind composed edges, on the line for party walls."""
        filas = self.lados([-FONDO if i in aristas else 0 for i in range(len(ring or self.ring))], ring)
        for i, (p, q) in enumerate(filas):
            lo, hi = self.floor+(self.base if y0 is None else y0), self.floor+y1
            self.core.face(color if i in aristas else medianera or color, (*p, lo), (*q, lo), (*q, hi), (*p, hi))
        return [p for p, _ in filas]


# Plants and roof equipment -------------------------------------------------------
def palma(part, x, z, h, alto, r=.9, n=9, tronco=True, maceta=None, mr=.26, mh=.45):
    """Small potted palm with arched fronds."""
    if maceta:
        part.post(maceta, (x, z), (x, z), h, h+mh, mr*.72, mr, 8)
        h += mh-.05
    if tronco:
        part.post(C('7d6a4c'), (x, z), (x, z), h, h+alto, .05, .035, 5, False)
    for i in range(n):
        t = tau*(i+rng.uniform(-.25, .25))/n
        k, up = r*rng.uniform(.75, 1.05), rng.uniform(.25, .75)
        d, s = (cos(t), sin(t)), (-sin(t)*.1, cos(t)*.1)
        y = h+(alto if tronco else .05)
        a = [(x, z, y), (x+d[0]*k*.5, z+d[1]*k*.5, y+k*up), (x+d[0]*k, z+d[1]*k, y+k*(up-.45))]
        c = ('Ground', rng.choice(HOJA), 'plain')
        part.face(c, a[0], (a[1][0]-s[0], a[1][1]-s[1], a[1][2]), (a[1][0]+s[0], a[1][1]+s[1], a[1][2]))
        part.face(c, (a[1][0]-s[0], a[1][1]-s[1], a[1][2]), a[2], (a[1][0]+s[0], a[1][1]+s[1], a[1][2]))


def areca(part, x, z, h, alto, r=.62, maceta=C('b5573c')):
    """Potted areca palm: thin stems, arched fronds and narrow leaflets on both sides."""
    part.post(maceta, (x, z), (x, z), h, h+.3, .14, .2, 9)
    part.post(maceta, (x, z), (x, z), h+.3, h+.37, .235, .235, 9)
    h += .33
    for i in range(11):
        t, k = tau*(i+rng.uniform(-.3, .3))/11, rng.uniform(.6, 1)
        d, up = (cos(t), sin(t)), alto*rng.uniform(.62, 1)
        eje = [(x+d[0]*r*k*a, z+d[1]*r*k*a, h+up*b) for a, b in ((.04, 0), (.16, .5), (.42, .84), (.82, .96), (1.25, .8))]
        for p, q, w in zip(eje, eje[1:], (.014, .012, .009, .006)):
            part.face(('Ground', '93943f', 'plain'), p, q, (q[0]-d[1]*w, q[1]+d[0]*w, q[2]), (p[0]-d[1]*w, p[1]+d[0]*w, p[2]))
        c = ('Ground', rng.choice(HOJA), 'plain')
        for j in range(9):
            s = 1.15+2.85*j/8
            n, f = min(3, int(s)), s-min(3, int(s))
            p = [eje[n][v]*(1-f)+eje[n+1][v]*f for v in range(3)]
            L = (.3-.17*abs(j/8-.35))*(alto*.35+.55)
            for q in (-1, 1):
                punta = p[0]+(d[0]*.62-d[1]*.78*q)*L, p[1]+(d[1]*.62+d[0]*.78*q)*L, p[2]-L*rng.uniform(.1, .5)
                part.face(c, tuple(p), (p[0]+d[0]*.05, p[1]+d[1]*.05, p[2]+.012), punta)


def helecho(part, x, z, h, largo, r=.3, n=24):
    """Hanging fern: many drooping fronds from one basket."""
    part.post(C('6b5137'), (x, z), (x, z), h-.1, h+.06, .08, .13, 7)
    for i in range(n):
        t, k, L = tau*(i+rng.uniform(-.4, .4))/n*2, r*rng.uniform(.45, 1), largo*rng.uniform(.35, 1)
        d, c = (cos(t), sin(t)), ('Ground', rng.choice(HOJA), 'plain')
        eje = [(x+d[0]*k*a, z+d[1]*k*a, h+.05+b*L) for a, b in ((.1, 0), (.7, .03), (1, -.3), (.92, -.66), (.8, -1))]
        ancho = (.02, .075, .085, .06, .006)
        for p, q, v, w in zip(eje, eje[1:], ancho, ancho[1:]):
            for s in (-1, 1):
                part.face(c, p, q, (q[0]-d[1]*w*s-d[0]*.03, q[1]+d[0]*w*s-d[1]*.03, q[2]-.02), (p[0]-d[1]*v*s-d[0]*.03, p[1]+d[0]*v*s-d[1]*.03, p[2]-.02))


def arbusto(part, x, z, h, alto, r, n=26, maceta=None):
    if maceta:
        part.post(maceta, (x, z), (x, z), h, h+.42, .17, .24, 8)
        h += .38
    for _ in range(n):
        t, k, y = rng.uniform(0, tau), r*rng.uniform(.15, 1), h+alto*rng.uniform(.05, 1)
        c, s = (x+k*cos(t), z+k*sin(t)), rng.uniform(.09, .17)
        v = rng.uniform(0, tau)
        part.face(('Ground', rng.choice(HOJA), 'plain'), (c[0]-s*cos(v), c[1]-s*sin(v), y), (c[0], c[1], y-s*.6),
                  (c[0]+s*cos(v), c[1]+s*sin(v), y+.05), (c[0], c[1], y+s*.8))


def equipo(part, x, z, h, a=(1, 0), w=1.2, d=.8, alto=.95):
    part.bar(M('c3c5c0'), (x, z), a, w, d, h+.12, h+alto)
    part.post(M('4d5355'), (x, z), (x, z), h+alto, h+alto+.05, min(w, d)*.38, min(w, d)*.36, 8, False)


def tanque(part, x, z, h, r=.62, alto=1.25, color=C('2f3a44')):
    part.post(color, (x, z), (x, z), h, h+alto*.82, r, r, 10)
    part.post(color, (x, z), (x, z), h+alto*.82, h+alto, r, r*.35, 10, False)


# 1. Museo del Canal ---------------------------------------------------------------
CREMA, TAUPE, GRIS = C('ece8dc'), C('857b6a'), C('8b959c')
VERDE, TEJA = C('1d463a'), ('Ground', 'd8622f', 'teja')
# Bay centres on the side walls, measured on a photograph that shows the whole west wall.
EJES = (2.0, 6.4, 11.8, 16.9, 20.35, 24.6, 29.1, 32.8, 36.4, 40.0, 43.7, 47.3, 50.9, 53.75)


def cerradura(u0, u1, y0, spring, rise, zocalo, entre=None):
    """Keyhole surround of the museum: wide round the arch, narrow at the jambs, flared into the plinth.
    zocalo is the top of the plinth at the left and at the right, which differ on a falling street.
    Both feet run 6 cm down into it. entre holds the middles of the two piers, where neighbours meet."""
    c, r, w, g = (u0+u1)/2, (u1-u0)/2, .36, .2
    pie = lambda z: [(r+w+.33, z-.06), (r+w+.33, z+.11), (r+w+.29, z+.12), (r+w+.2, z+.2), (r+w+.13, z+.32), (r+w+.1, z+.47), (r+w, z+.47)]
    hombro = [(r+w, spring-.62), (r+w+.05, spring-.48), (r+w+g, spring-.3), (r+w+g, spring)]
    izq, der = zocalo if isinstance(zocalo, tuple) else (zocalo, zocalo)
    R = r+w+g
    top = [(R*cos(pi*i/12), spring+(rise+w+g)*sin(pi*i/12)) for i in range(1, 12)]
    outer = [(c+a, b) for a, b in pie(der)+hombro+top]+[(c-a, b) for a, b in reversed(pie(izq)+hombro)]
    forma = Polygon(outer).buffer(0).difference(Polygon(arco(u0, u1, min(y0, izq, der)-1, spring, rise)))
    if not entre:
        return forma
    # On a pier too narrow for two flares the feet close into one straight block.
    for q, p, z in ((entre[0], u0, izq), (entre[1], u1, der)):
        if abs(q-p) < .6:
            forma = forma.union(box(min(p, q), z-.06, max(p, q), z+.47))
    return forma.intersection(box(entre[0], -50, entre[1], 50))


def puerta_museo(f, u0, u1, y0, spring, e, tipo, rise=None):
    rise = (u1-u0)/2 if rise is None else rise
    f.poly(HUECO, arc(u0, u1, spring, rise), e)
    f.quad(VERDE, u0, u1, y0, spring, e)
    f.abanico(HIERRO, u0, u1, spring, rise, e+.02, 7 if u1-u0 < 2.2 else 15, .26)
    f.box(VERDE, u0, u1, spring-.07, spring+.05, e, e+.07, f.near)
    filas = dict(vidrio=((.02, .17, 'panel'), (.19, .8, 'vidrio', 2), (.83, .97, 'panel')),
                 persiana=((.02, .2, 'panel'), (.23, .42, 'panel'), (.45, .97, 'persiana')),
                 alta=((.02, .22, 'panel'), (.25, .8, 'claro'), (.84, .97, 'panel')),
                 ciega=((.02, .2, 'panel'), (.24, .78, 'panel'), (.82, .97, 'panel')))[tipo]
    f.hojas(u0, u1, y0, spring-.07, e, VERDE, 2, filas, .1)


def ventana_museo(f, c, w, y0, spring, trim, tipo, d=0, consolas=True):
    """Arched French window with architrave, keystone, sill and iron rail."""
    u0, u1, r, e = c-w/2, c+w/2, w/2, d-.3
    f.poly(V('5d7279'), arc(u0, u1, spring, r), e)
    f.quad(VERDE, u0, u1, y0, spring, e)
    f.abanico(VERDE, u0, u1, spring, r, e+.02, 7, .22)
    f.box(VERDE, u0, u1, spring-.06, spring+.04, e, e+.06, f.near)
    f.hojas(u0, u1, y0, spring-.06, e, VERDE, 4,
            ((.02, .3, 'panel'), (.33, .84, 'claro' if tipo == 'vidrio' else 'persiana'), (.87, .98, 'claro' if tipo == 'vidrio' else 'panel')), .05)
    f.relieve(trim, orla(arco(u0, u1, y0, spring, r), .25), d, d+.07)
    top = spring+r
    f.relieve(trim, [(c-.1, top+.02), (c-.13, top+.36), (c+.13, top+.36), (c+.1, top+.02)], d, d+.12, f.near)
    if consolas:
        f.perfil(trim, u0-.42, u1+.42, [(d, y0+.02), (d+.42, y0+.02), (d+.42, y0-.1), (d+.3, y0-.2), (d, y0-.22)])
        for u in (u0-.15, u1+.15):
            f.taco(trim, u, .24, y0-.22, .32, .26, d=d, cubierto=True)
        f.barras(NEGRO, u0-.24, u1+.24, y0+.02, 1.05 if w > 1.5 else 1.15, d+.36, .135, True, d)


def museo():
    casa = Casa('r2389829', 'Museo del Canal', scene.walk_y(-1623.66, 1982.95), .6)
    casa.calle = {0, 1, 2, 3}
    F, A, B = casa.floor, 55.5, 26.7
    Y2, Y3, ALTO = 6.25, 11.45, 16.0
    # Core: full above the arcade, set back behind the gallery below it.
    casa.nucleo(CREMA, ALTO, range(4), 5.5)
    f0 = casa.edges[1]
    atras = [f0.at(u, 0, -3.5)[:2] for u in (0, f0.width)]
    bajo = [casa.ring[0], atras[1], atras[0], casa.ring[3]]
    casa.nucleo(CREMA, 5.5, (0, 2, 3), None, CREMA, bajo)
    tapa(casa.core, C('d8d4c8'), Polygon([casa.ring[1], casa.ring[2], atras[0], atras[1]]), F+5.5, True)

    # North front to the plaza ....................................................
    f = casa.muro(1, 'norte')
    B = f.width
    c5 = [B/2+4.72*k for k in (-2, -1, 0, 1, 2)]
    R, S = 1.93, 3.02
    suelo = .15
    tono = lambda u: GRIS if u < 15.7 else TAUPE
    for u0, u1, k in ((0, B/2+2.36, c5[:3]), (B/2+2.36, B, c5[3:])):
        f.pared(tono(u0), rect(u0 or -.07, u1 if u1 < B else B+.07, casa.base, 5.7), [arco(c-R, c+R, suelo, S, R, 14) for c in k], 0, .55, CREMA, lejos=False)
    f.pared(CREMA, rect(.5, B-.5, suelo, 5.35), [arco(c-R, c+R, suelo+.001, S, R, 14) for c in c5], -.55, .001, lejos=False)
    for c in c5:
        t = tono(c)
        # White band and frame, with the two sunk spandrel panels and the key between them.
        marco = Polygon([(c-R-.13, .74), (c-R-.13, S), (c-2.22, S), (c-2.22, 5.48), (c+2.22, 5.48), (c+2.22, S), (c+R+.13, S), (c+R+.13, .74)])
        f.relieve(CREMA, marco.difference(Polygon(arco(c-R, c+R, 0, S, R, 14))), 0, .035)
        disco = Point(c, S).buffer(R+.19, 10)
        for s in (-1, 1):
            p = Polygon([(c+s*.52, 5.36), (c+s*2.1, 5.36), (c+s*2.1, S+.1), (c+s*.3, S+.1), (c+s*.34, 4.8)]).difference(disco)
            f.relieve(t, max(polygons(p), key=lambda g: g.area), .035, .05, f.near, False)
        f.relieve(t, [(c-.2, S+R+.03), (c-.3, 5.6), (c+.3, 5.6), (c+.2, S+R+.03)], .03, .1, f.near)
        f.farola_colgante(c, 4.9, -.3, 1.05)
    pilares = [(0, c5[0]-R-.13)]+[(a+R+.13, b-R-.13) for a, b in zip(c5, c5[1:])]+[(c5[4]+R+.13, B)]
    for i, (a, b) in enumerate(pilares):
        t = tono(a)
        x, y = a-.13 if i else a, b+.13 if i < 5 else b
        x, y = x-.17 if not i else x, y+.17 if i == 5 else y
        f.box(t, x, y, casa.base, .64, 0, .1)
        f.perfil(t, x, y, [(0, .78), (.06, .78), (.15, .7), (.15, .6), (0, .6)], f.near)
        for h in (1.55, 2.55, 3.55, 4.55) if i in (0, 5) else (1.75, 2.8):
            f.quad(C('6b6353'), a, b, h, h+.045, .006, f.near)
    # The repaint has reached the fourth bay: uneven roller strokes instead of a straight joint.
    lim = B/2+2.36
    for lo, hi, t, s in ((.8, 5.58, TAUPE, -1),):
        y = lo+(0 if s < 0 else .35)
        while y < hi-.15:
            z = min(hi, y+rng.uniform(.18, .55))
            L = rng.uniform(.06, .2) if y > S else rng.uniform(.08, .28)
            f.poly(t, [(lim-.002*s, y), (lim-.002*s, z), (lim+s*L, z-rng.uniform(0, .05)), (lim+s*(L+rng.uniform(-.05, .05)), y+rng.uniform(0, .05))], .004, f.near)
            y = z+(0 if s < 0 else rng.uniform(.3, .9))
    panel = Polygon([(c5[2]+.52, 5.36), (c5[2]+2.1, 5.36), (c5[2]+2.1, S+.1), (c5[2]+.3, S+.1)]).difference(Point(c5[2], S).buffer(R+.19, 10))
    mano = union_all([box(c5[2]+2.1-rng.uniform(.15, .75), S+.3+i*.24, c5[2]+2.2, S+.3+i*.24+rng.uniform(.18, .3)) for i in range(8)])
    f.relieve(TAUPE, mano.intersection(panel), .05, .053, f.near, False)
    # Gallery behind the arches.
    for y, c, up in ((suelo, C('cfc8b8'), False), (5.35, CREMA, True)):
        tapa(f.part, c, Polygon([f.at(u, 0, d)[:2] for u, d in ((.0, -.0), (B, -.0), (B, -3.1), (0, -3.1))]), F+y, up)
    for k in range(9):
        a = .6+k*(B-1.2)/9
        if k % 2:
            p = [f.at(u, 0, d)[:2] for u, d in ((a, -.7), (a+(B-1.2)/9, -.7), (a+(B-1.2)/9, -2.9), (a, -2.9))]
            tapa(f.near, C('b9a88e'), Polygon(p), F+suelo+.008)
    puertas = [arco(c-.82, c+.82, suelo, 2.72, .82) for c in c5]
    f.pared(CREMA, rect(.5, B-.5, suelo, 5.35), puertas, -3.1, .25, GRIS, lejos=False)
    for i, c in enumerate(c5):
        f.relieve(GRIS, cerradura(c-.82, c+.82, suelo, 2.72, .82, 1.05), -3.1, -3.06)
        f.box(CEMENTO, c-.82, c+.82, suelo-.1, suelo+.025, -3.36, -3.04, back=True)
        if i == 2:
            f.poly(HUECO, arco(c-.82, c+.82, suelo, 2.72, .82), -3.34)
            f.abanico(HIERRO, c-.82, c+.82, 2.72, .82, -3.3, 9, .2)
            f.box(VERDE, c-.82, c+.82, 2.62, 2.74, -3.35, -3.25, f.near)
        else:
            puerta_museo(f, c-.82, c+.82, suelo, 2.72, -3.35, 'vidrio')
    for a, b in zip([.5]+[c+.82 for c in c5], [c-.82 for c in c5]+[B-.5]):
        f.box(GRIS, a, b, suelo, 1.05, -3.1, -3.06)
    f.placa(C('2b2a26'), c5[3]-2.75, c5[3]-2.1, 1.75, 2.2, -3.1)
    f.placa(C('c9b98a'), c5[1]+1.75, c5[1]+2.75, 1.65, 2.45, -3.1, .015)
    for c, h in ((c5[0]+2.3, 1.25), (c5[3]+2.36, 1.05), (c5[4]+2.1, 1.3)):
        areca(f.near, *f.at(c, 0, -2.5)[:2], F+suelo, h, .5, C('3a3c3c'))

    # Upper floors of the front.
    huecos = [arco(c-.97, c+.97, Y2, 9.38, .97) for c in c5]+[arco(c-.72, c+.72, Y3, 14.03, .72) for c in c5]
    f.pared(CREMA, rect(-.07, B+.07, 5.7, ALTO), huecos)
    for i, c in enumerate(c5):
        ventana_museo(f, c, 1.94, Y2, 9.38, TAUPE, 'vidrio', 0, i in (0, 4))
        ventana_museo(f, c, 1.44, Y3, 14.03, TAUPE, 'persiana')
        if 0 < i < 4:
            f.box(NEGRO, c-.96, c+.96, Y3+.86, Y3+.9, .35, .37, f.near, True)
            for k in range(6):
                f.disco(NEGRO, c-.8+k*.32, Y3+1.0, .07, .35, .37, n=6)
    for c in (B/2-7.08, B/2-2.36, B/2+2.36, B/2+7.08):
        f.box(TAUPE, c-.36, c+.36, 6.1, 14.5, -.01, .09)
        f.box(TAUPE, c-.42, c+.42, 6.1, 6.5, 0, .14, f.near)
        for k in range(4):
            f.quad(C('6a6253'), c-.25+k*.145, c-.19+k*.145, 6.6, 14.35, .096, f.near)
        f.box(TAUPE, c-.46, c+.46, 14.82, 15.0, 0, .2, f.near)
        f.box(TAUPE, c-.4, c+.4, 14.5, 14.82, 0, .13, f.near)
        for s in (-1, 1):
            f.disco(TAUPE, c+s*.38, 14.66, .17, .05, .2)
            f.disco(C('5f5749'), c+s*.38, 14.66, .07, .2, .21, n=6)
    for s in (0, 1):
        g = lambda a, b: (a, b) if not s else (B-b, B-a)
        for a, b, lo, hi in ((0, .42, 6.1, 15), (1.5, 1.86, 6.1, 15), (.42, 1.5, 6.1, 6.45), (.42, 1.5, 14.6, 15)):
            f.box(TAUPE, *g(a, b), lo, hi, 0, .05)
        u = .95 if not s else B-.95
        f.disco(MARMOL, u, 14.1, .09, 0, .05, n=6)
    # Long balcony on paired scroll brackets.
    a, b = B/2-7.45, B/2+7.45
    f.perfil(GRIS, a, b, [(0, 6.28), (1.12, 6.28), (1.12, 6.16), (1.02, 6.1), (1.02, 5.95), (0, 5.95)])
    for c in (B/2-7.08, B/2-2.36, B/2+2.36, B/2+7.08):
        for s in (-.21, .21):
            f.mensula(GRIS, c+s, .3, 5.95, .72, .98, f.near)
    for c in c5[1:4]:
        f.taco(GRIS, c, .3, 5.95, .4, .35)
    f.barras(NEGRO, a+.06, b-.06, 6.28, 1.05, 1.04, .15, True, 0)

    # Side walls ...................................................................
    def costado(f, ejes, oeste):
        W = f.width
        espejo = (lambda u: u) if oeste else (lambda u: W-u)
        def tramo(a, b):
            return (a, b) if oeste else (W-b, W-a)
        esquina, resto = tramo(-.07, 3.65), tramo(3.65, W)
        # The first bay stands slightly forward and opens to the gallery.
        c, r, sp = espejo(2.0), 1.02, 3.1
        t = TAUPE if oeste else GRIS
        f.pared(t, rect(*esquina, casa.base, 5.7), [arco(c-r, c+r, suelo, sp, r)], .07, .62, CREMA, lejos=False)
        f.pared(CREMA, rect(*tramo(.5, 3.5), suelo, 5.35), [arco(c-r, c+r, suelo+.001, sp, r)], -.55, .001, lejos=False)
        f.relieve(CREMA, orla(arco(c-r, c+r, .78, sp, r), .16), .07, .1)
        for a, b in (tramo(-.1, .98-.14), tramo(3.16, 3.65)):
            f.box(t, a, b, casa.base, .64, .07, .17)
            f.perfil(t, a, b, [(.07, .78), (.13, .78), (.22, .7), (.22, .6), (.07, .6)], f.near)
            for h in (1.55, 2.55, 3.55, 4.55):
                f.quad(C('6b6353'), a, b, h, h+.045, .076, f.near)
        for s in (-1, 1):
            f.raya(C('6b6353'), (c+s*.16, 4.45), (c+s*.2, 5.2), .035, .077)
        # Upper floors, one wall per plane.
        w2, w3 = 1.66, 1.4
        def altos(k): return ([arco(k-w2/2, k+w2/2, Y2, 9.45, w2/2), arco(k-w3/2, k+w3/2, Y3, 14.05, w3/2)])
        f.pared(CREMA, rect(*esquina, 5.7, ALTO), altos(c), .07, .37)
        lado = f.at(espejo(3.65), 0, 0)[:2], f.at(espejo(3.65), 0, .07)[:2]
        for lo, hi, q in ((casa.base, 5.7, t), (5.7, ALTO, CREMA)):
            f.part.face(q, (*lado[0], F+lo), (*lado[1], F+lo), (*lado[1], F+hi), (*lado[0], F+hi))
        cs = [espejo(u) for u in ejes]
        # Doors follow the falling sidewalk. Their heads come down by about a third of the fall.
        plan, huecos = [], []
        for i, k in enumerate(cs[1:], 1):
            w = {5: 2.3 if oeste else 1.45, 12: 1.9, 13: 1.8, 2: 1.6}.get(i, 1.4)
            a, b = k-w/2, k+w/2
            s = max(f.bajo(a, b))
            y0 = s+(.16 if i < 6 else .24)
            if not oeste and i in (2, 3, 4):
                y0 = rampa(u_de(k))+.03
            top = (4.25 if i == 5 and oeste else 3.9)+.36*s
            plan.append((i, k, w, y0, top-w/2, s))
            huecos += altos(k)
            huecos.append(arco(a, b, y0, top-w/2, w/2))
        def jamba(b):
            # The paint of the surround runs into the reveal of the ground-floor doors.
            if b[1] > 5:
                return CREMA
            i = min(plan, key=lambda p: abs(p[1]-(b[0]+b[2])/2))[0]
            return C('7d7b6c') if oeste and i == 5 else GRIS if oeste and (i < 5 or i == 13) else TAUPE
        f.pared(CREMA, rect(*resto, casa.base, ALTO), huecos, 0, .32, jamba)
        for i, k in enumerate(cs):
            ventana_museo(f, k, w2, Y2, 9.45, TAUPE, 'persiana' if i < 8 or not oeste else 'vidrio', 0 if i else .07)
            ventana_museo(f, k, w3, Y3, 14.05, TAUPE, 'persiana', 0 if i else .07)
        # Third-floor string course between the sills.
        xs = sorted([resto[0]]+[v for k in cs[1:] for v in (k-w3/2-.42, k+w3/2+.42)]+[resto[1]])
        for a, b in zip(xs[::2], xs[1::2]):
            if b-a > .05:
                f.box(TAUPE, a, b, 11.16, 11.4, 0, .06)
        bordes = [resto[0]]+sorted(v for _, k, w, *_ in plan for v in (k-w/2, k+w/2))+[resto[1]]
        cima = {}                   # plinth top at every jamb
        for a, b in zip(bordes[::2], bordes[1::2]):
            s = f.bajo(a, b)
            m = .36 if a > bordes[0] else 0
            n = .36 if b < bordes[-1] else 0
            lo, hi = a+m, b-n
            color = TAUPE if not oeste or (a+b)/2 > 24 else GRIS
            alto = max(s)+1.0
            cima[a] = cima[b] = alto
            f.box(color, a, b, casa.base, alto, 0, .04)
            if min(s) < -.5:
                # Rough stucco band under the plinth, deeper downhill.
                f.rustico(a, b, .3, ('83745f', '7d6f5a', '897a65'))
        for i, k, w, y0, sp, s in plan:
            a, b = k-w/2, k+w/2
            if i == 5 and oeste:
                portal(f, k, w, y0, sp)
                continue
            color = GRIS if oeste and (i < 5 or i == 13) else TAUPE
            n = bordes.index(a)
            forma = cerradura(a, b, y0, sp, w/2, (cima[a], cima[b]), ((bordes[n-1]+a)/2 if n > 1 else -1, (b+bordes[n+2])/2 if n+3 < len(bordes) else W+1))
            if color == GRIS and i == 13:
                # The repaint has reached only the foot of this surround: taupe up to an uneven roller line.
                y = cima[a]+.86
                bajo = Polygon([(a-2, y-9), (a-2, y), (a-.52, y), (a-.36, y-.03), (a-.27, y+.08), (a-.2, y+.03), (a-.09, y+.05), (a, y+.03), (b, y-.02), (b+.14, y+.06), (b+.3, y-.03), (b+2, y-.03), (b+2, y-9)])
                f.relieve(TAUPE, forma.intersection(bajo), 0, .045)
                forma = forma.difference(bajo)
                # White primer at the foot of its reveal.
                f.near.face(C('c9ccca'), *[f.at(a+.004, v, d) for v, d in ((y0, -.02), (y0+1.0, -.03), (y0+1.12, -.07), (y0+1.04, -.16), (y0+1.15, -.3), (y0, -.31))])
            f.relieve(color, forma, 0, .045)
            t = sp+w/2
            f.relieve(color, [(k-.13, t+.02), (k-.2, t+.78), (k+.2, t+.78), (k+.13, t+.02)], .0, .1, f.near)
            pie = min(f.bajo(a, b))-.2
            if oeste and i < 5:
                # Thin marble slab on a painted base, north of the old gateway.
                f.box(GRIS, a, b, pie, y0-.055, -.3, .04)
                f.box(C('bdbcb5'), a-.04, b+.04, y0-.055, y0, -.325, .09)
            else:
                # Dull grey block almost flush with the wall.
                f.box(C(('85898a', '8c8f8e', '7f8483')[i % 3]), a, b, pie, y0, -.325, .08)
            puerta_museo(f, a, b, y0, sp, -.32, 'alta' if w > 1.7 else 'vidrio' if i in (1, 3, 4, 9) else 'ciega')
        for k in (9.1, 22.3, 34.6, 45.5):
            u = espejo(k)
            f.farol(u, 2.75+.3*f.cota(u), 0, 1.25)
        for k in (8.6, 14.3, 18.6):
            f.box(NEGRO, espejo(k)-.07, espejo(k)+.07, 7.9, 8.25, 0, .16, f.near)

    def portal(f, k, w, y0, sp):
        """Old stone gateway that the later building kept."""
        PIEDRA, SOMBRA = C('7d7b6c'), C('65634f')
        a, b, r = k-w/2, k+w/2, w/2
        f.relieve(PIEDRA, orla(arco(a, b, y0, sp, r), .42), 0, .12)
        f.relieve(PIEDRA, orla(arco(a-.3, b+.3, sp, sp, r+.3), .14), .12, .2)
        for s in (-1, 1):
            x = k+s*(r+.21)
            f.box(PIEDRA, x-.27, x+.27, y0-.5, y0+.35, .1, .18)
            f.box(PIEDRA, x-.27, x+.27, sp-.12, sp+.06, .1, .2, f.near)
            f.disco(SOMBRA, x, sp-.65, .1, .12, .128)
            f.quad(SOMBRA, x-.1, x+.1, y0+1.35, sp-.65, .128, f.near)
            f.quad(SOMBRA, x-.12, x+.12, y0+.55, y0+1.1, .128, f.near)
        f.disco(PIEDRA, k, sp+r+.2, .2, .12, .27)
        f.box(C('7f8588'), a-.1, b+.1, min(f.bajo(a, b))-.2, y0-.06, -.3, .2)
        f.box(C('c6c5be'), a-.1, b+.1, y0-.06, y0, -.325, .24)
        f.poly(HUECO, arc(a, b, sp, r), -.32)
        f.quad(VERDE, a, b, y0, sp, -.32)
        f.box(VERDE, a, b, sp-.1, sp+.06, -.32, -.22, f.near)
        f.abanico(HIERRO, a, b, sp, r, -.3, 9, .25)
        f.hojas(a, b, y0, sp-.1, -.32, VERDE, 2, ((.02, .18, 'panel'), (.21, .62, 'panel'), (.65, .97, 'panel')), .12)
        f.placa(C('3f463f'), k-.32, k+.32, sp+r+.75, sp+r+1.15)
        f.placa(C('5b4a34'), k-r-1.0, k-r-.72, 1.9, 2.1)

    oeste = casa.muro(0, 'oeste')
    # Access ramp against the east wall, 13 m long from about 6.5 m south of the plaza corner.
    este = casa.muro(2, 'este')
    W = este.width
    u_de = lambda k: W-k
    INI, FIN = 7.2, 21.8
    arranque = este.cota(W-INI)
    nivel = min(este.bajo(W-FIN, W-INI))

    def rampa(k):
        """Ramp deck at a distance from the plaza corner."""
        return arranque+.03+(nivel+.62-arranque)*max(0, min(1, (k-INI)/(FIN-INI)))
    costado(oeste, EJES, True)
    costado(este, EJES, False)
    g, n = este, 9
    for i in range(n):
        k0, k1 = INI+(FIN-INI)*i/n, INI+(FIN-INI)*(i+1)/n
        u0, u1, y0, y1 = W-k0, W-k1, rampa(k0), rampa(k1)
        x = [g.at(u0, y0, .05), g.at(u1, y1, .05), g.at(u1, y1, 1.15), g.at(u0, y0, 1.15)]
        g.part.face(C('a7a49a'), *x[::-1])
        for d, c in ((1.15, C('9b978c')), (1.27, C('9b978c'))):
            g.part.face(c, g.at(u0, casa.base, d), g.at(u1, casa.base, d), g.at(u1, y1+.14, d), g.at(u0, y0+.14, d))
        g.part.face(C('b3afa4'), g.at(u0, y0+.14, 1.15), g.at(u0, y0+.14, 1.27), g.at(u1, y1+.14, 1.27), g.at(u1, y1+.14, 1.15))
        g.near.tube(NEGRO, [g.at(u0, y0+.3, 1.21), g.at(u1, y1+.3, 1.21)], .018, 4)
        for j in range(13):
            u, y = u0+(u1-u0)*j/13, y0+(y1-y0)*j/13
            w = .05 if j == 0 else .022
            g.near.face(NEGRO, g.at(u+w, y+.14, 1.21), g.at(u, y+.14, 1.21), g.at(u, y+1.03, 1.21), g.at(u+w, y+1.03, 1.21))
        g.near.tube(NEGRO, [g.at(u0, y0+1.04, 1.21), g.at(u1, y1+1.04, 1.21)], .03, 4)
    g.box(C('9b978c'), W-FIN-.12, W-FIN, casa.base, rampa(FIN)+.14, .05, 1.27)
    # Patches of raw filler left by the repainting of 2026: skimmed lower fields with a ragged top edge,
    # a large one beside the arch of the southernmost door and a few smaller ones above.
    azar = iter([rng.uniform(.6, 1.1) for _ in range(96)])
    f, MASILLA = oeste, C('d9d4c4')
    borde = lambda i, s: EJES[i]+s*{12: .95, 13: .9}.get(i, .7)
    for i, alto in ((8, .95), (10, 1.15), (11, 1.45)):
        a, b = borde(i, 1)+.3, borde(i+1, -1)-.3
        pie = max(f.bajo(a, b))+.98
        pts = [(a+(b-a)*k/6, pie+alto*(next(azar)*.22+.78)) for k in range(7)]
        f.poly(MASILLA, [(a, pie), *pts, (b, pie)], .007, f.near)
    y13, y9 = (3.9+.36*max(f.bajo(borde(i, -1), borde(i, 1)))-r for i, r in ((13, .9), (9, .7)))
    for u, y, k, forma in ((52.35, y13+.38, 1.1, ((-.5, .0), (-.42, .34), (-.1, .5), (.16, .72), (.5, .66), (.55, .1), (.3, -.3), (-.02, -.56), (-.28, -.4))),
                           (41.9, y9+.1, 1, ((-.5, -.1), (-.44, .3), (-.05, .42), (.4, .33), (.52, .02), (.2, -.16), (.1, -.4), (-.3, -.34))),
                           (52.05, 4.75, .8, ((-.1, -.5), (-.14, .3), (-.02, .62), (.1, .5), (.06, .05), (.1, -.42))),
                           (52.55, 5.0, .7, ((-.07, -.4), (-.1, .36), (.08, .44), (.12, -.1), (.05, -.46))),
                           (48.95, y13+.9, .8, ((-.3, -.12), (-.26, .14), (.05, .2), (.3, .1), (.24, -.16), (-.05, -.1)))):
        f.poly(MASILLA, [(u+k*p*(.55+.5*next(azar)), y+k*q*(.55+.5*next(azar))) for p, q in forma], .007, f.near)
    oeste.disco(VERDE, 30.95, 1.95, .42, 0, .05, n=14)
    oeste.disco(CREMA, 30.95, 1.95, .3, .05, .06, n=14)
    for f, u in ((oeste, .45), (oeste, W-.5)):
        f.placa(C('d9d6cc'), u-.3, u+.3, 2.6+f.cota(u), 2.85+f.cota(u), .07 if u < 1 else 0)
        f.placa(NEGRO, u-.3, u+.3, 2.3+f.cota(u), 2.58+f.cota(u), .07 if u < 1 else 0)
    oeste.box(C('e8e6df'), W-.16, W-.06, oeste.cota(W)-.45, 15, 0, .1, oeste.near)
    # Damp under the eave and the sills.
    for f in (oeste, este):
        for _ in range(26):
            u, L = rng.uniform(4, W-.5), rng.uniform(.5, 1.6)
            f.chorreo(CREMA, u-.12, u+.2, 14.95, 1, L, .005, (.95,))

    # South wall to Avenida A ......................................................
    f = casa.muro(3, 'sur')
    B = f.width
    k7 = [B*v for v in (.085, .225, .37, .525, .67, .795, .915)]
    s0 = [f.cota(k) for k in k7]
    huecos, plan = [], []
    for i, k in enumerate(k7):
        w = 3.2 if i == 3 else 1.55
        y0 = s0[i]+(.1 if i < 4 else 1.35)
        sp = 3.15-.775 if i != 3 else 3.4-1.6
        plan.append((k, w, y0, sp))
        huecos += [arco(k-w/2, k+w/2, y0, sp, w/2, 16 if i == 3 else 10),
                   arco(k-.85, k+.85, Y2, 9.45, .85), arco(k-.7, k+.7, Y3, 14.05, .7)]
    f.pared(CREMA, rect(0, B, casa.base, ALTO), huecos, 0, .32, lambda b: CREMA if b[1] > 5 else TAUPE)
    bordes = [0]+[v for (k, w, *_), i in zip(plan, range(7)) if i < 4 for v in (k-w/2, k+w/2)]+[B]
    cima = {}
    for a, b in zip(bordes[::2], bordes[1::2]):
        s = max(f.bajo(a, b))
        cima[a] = cima[b] = s+1.32
        f.box(TAUPE, a, b, casa.base, s+1.32, 0, .04)
        f.rustico(a, b, .56, ('776a5a', '716455', '7d705f'))
    for i, (k, w, y0, sp) in enumerate(plan):
        a, b, r = k-w/2, k+w/2, w/2
        if i < 4:
            f.box(C('85898a'), a, b, min(f.bajo(a, b))-.2, y0, -.325, .06)     # low step, as on Calle 6a
        if i == 3:
            f.relieve(TAUPE, orla(arco(a, b, sp-.2, sp, r, 16), .42), 0, .1)
            f.relieve(TAUPE, orla(arco(a-.3, b+.3, sp-.2, sp, r+.3, 16), .14), .1, .17)
            for s in (-1, 1):
                f.taco(TAUPE, k+s*(r+.24), .46, sp-.2, .34, .2)
            f.relieve(TAUPE, [(k-.14, sp+r), (k-.24, sp+r+.72), (k+.24, sp+r+.72), (k+.14, sp+r)], 0, .22, f.near)
            f.poly(HUECO, arc(a, b, sp, r, 16), -.32)
            f.quad(VERDE, a, b, y0, sp, -.32)
            f.abanico(NEGRO, a, b, sp, r, -.3, 19, .2)
            for q in (.45, .7):
                pts = arc(k-r*q, k+r*q, sp, r*q, 14)
                for p, t in zip(pts, pts[1:]):
                    f.raya(NEGRO, p, t, .035, -.292)
            f.box(VERDE, a, b, sp-.1, sp+.08, -.32, -.2, f.near)
            f.hojas(a, b, y0, sp-.1, -.32, VERDE, 4, ((.02, .17, 'panel'), (.2, .76, 'claro'), (.81, .96, 'claro')), .09)
        else:
            f.relieve(TAUPE, cerradura(a, b, y0, sp, r, (cima.get(a, cima[B]), cima.get(b, cima[B]))), 0, .05)
            t = sp+r
            f.relieve(TAUPE, [(k-.14, t+.02), (k-.22, t+.82), (k+.22, t+.82), (k+.14, t+.02)], 0, .1, f.near)
            if i > 3:
                f.box(TAUPE, a-.1, b+.1, y0-.1, y0, -.1, .1)
            puerta_museo(f, a, b, y0, sp, -.32, 'persiana' if i < 3 else 'vidrio')
        ventana_museo(f, k, 1.7, Y2, 9.45, TAUPE, 'vidrio')
        ventana_museo(f, k, 1.4, Y3, 14.05, TAUPE, 'vidrio')
    xs = [0]+[v for k in k7 for v in (k-1.12, k+1.12)]+[B]
    for a, b in zip(xs[::2], xs[1::2]):
        if b > a:
            f.box(TAUPE, a, b, 11.16, 11.4, 0, .06)
    # Fire escape: a landing by the fifth window above, one over the portal, and a last flight left of it.
    def descanso(a, b, y):
        for k in range(6):
            f.box(NEGRO, a, b, y-.06, y, .45+k*.13, .53+k*.13, f.near, True)
        f.barras(NEGRO, a, b, y, 1.0, 1.2, .3, d0=.45)
        for u in (a+.1, b-.1):
            f.near.tube(NEGRO, [f.at(u, y-.9, .02), f.at(u, y-.05, 1.15)], .025, 4)

    def tramo(a, y, b, z):
        for d in (.5, 1.15):
            f.near.tube(NEGRO, [f.at(a, y, d), f.at(b, z, d)], .04, 4)
            f.near.tube(NEGRO, [f.at(a, y+.9, d), f.at(b, z+.9, d)], .02, 4)
        n = round((y-z)/.26)
        for i in range(1, n):
            u, v = a+(b-a)*i/n, y+(z-y)*i/n
            f.near.bar(NEGRO, f.at(u, 0, .82)[:2], f.n, .65, .17, F+v-.02, F+v+.01)
    descanso(k7[4]-1.15, k7[4]+1.1, Y3)
    tramo(k7[4]-1.15, Y3, k7[3]+.4, Y2+.1)
    descanso(k7[3]-1.1, k7[3]+1.2, Y2+.1)
    tramo(k7[3]-1.1, Y2+.1, k7[3]-3.4, s0[3]+3.1)
    f.farol(k7[3]-2.35, s0[3]+2.9, 0, 1.25)
    f.box(NEGRO, k7[3]-2.9, k7[3]-2.5, s0[3]+3.9, s0[3]+4.15, 0, .25, f.near)
    for s in (-.28, .28):
        u = (k7[1]+k7[2])/2+s
        f.disco(M('8d8676'), u, s0[1]+.95, .13, 0, .05, n=8)
        f.near.tube(M('6f7274'), [f.at(u, s0[1]+.95, .05), f.at(u+.06, s0[1]+.9, .3)], .06, 6)
    for y in (2.55, 2.85):
        f.placa(C('d9d6cc') if y > 2.6 else NEGRO, B-.75, B-.15, f.cota(B)+y, f.cota(B)+y+.26)
    for i, h in ((0, 1.3), (1, 1.5), (3, 1.35), (5, 1.1), (6, 1.3)):
        u = (k7[i]+k7[i+1])/2 if i < 6 else k7[6]-1.15
        u += .5 if i == 1 else 0
        areca(f.near, *f.at(u, 0, .6)[:2], F+f.cota(u), h*1.3)

    # Entablature, deep boarded eave and mansard ....................................
    SOF, ALERO, ROTO = C('e6e3de'), C('b9c4c8'), 20.4
    casa.anillo(casa.core, TAUPE, [(0, 5.62), (.12, 5.68), (.12, 5.84), (.24, 5.98), (.24, 6.08), (0, 6.14)])
    casa.anillo(casa.core, TAUPE, [(0, 15.02), (.08, 15.02), (.08, 15.3), (.2, 15.45), (.2, 15.6), (.36, 15.78), (.44, 15.95), (.44, 16.02)])
    casa.anillo(casa.core, SOF, [(.44, 16.02), (1.44, 16.02)], tapas=False)
    casa.anillo(casa.core, ALERO, [(1.44, 16.02), (1.44, 16.5), (1.52, 16.55), (1.52, 16.66)], tapas=False)
    casa.anillo(casa.core, TEJA, [(1.52, 16.66), (-.3, 17.0), (-1.25, ROTO)], tapas=False, uv=True)
    fino = casa.parte('Alero', True)
    for o in (.66, .86, 1.06, 1.26):
        casa.anillo(fino, C('c4bfb6'), [(o, 16.012), (o+.018, 16.012)], tapas=False)
    casa.anillo(fino, C('9aa6ab'), [(1.447, 16.27), (1.447, 16.3)], tapas=False)
    casa.anillo(fino, C('b4502a'), [(-1.18, ROTO-.1), (-1.1, ROTO), (-1.18, ROTO+.1), (-1.34, ROTO+.06)], tapas=False)
    tope = [p for p, _ in casa.lados([-1.25]*4)]
    # Upper hip, seen from the far side of the plaza, with its finials.
    e = casa.edges[1]
    alto, mitad = 23.5, (e.width-2.5)/2
    r = [e.at(e.width/2, alto, -1.25-mitad), e.at(e.width/2, alto, -casa.edges[0].width+1.25+mitad)]
    for i in range(4):
        p, q = tope[i], tope[(i+1) % 4]
        a = axis(p, q)
        pts = [(*p, F+ROTO), (*q, F+ROTO)]+{1: [r[0]], 3: [r[1]], 0: [r[0], r[1]], 2: [r[1], r[0]]}[i]
        L = lambda x, z: (x-p[0])*a[0]+(z-p[1])*a[1]
        casa.core.face(TEJA, *pts, uv=[(L(x, z), 0 if h < F+ROTO+.5 else hypot(mitad, alto-ROTO)) for x, z, h in pts])
    for p in r:
        fino.post(C('b4502a'), p[:2], p[:2], p[2]-.05, p[2]+.25, .16, .1, 6)
        fino.post(C('b4502a'), p[:2], p[:2], p[2]+.25, p[2]+.75, .07, .01, 6)
    fino.tube(C('b4502a'), r, .1, 5)
    for i in range(4):
        fino.tube(C('b4502a'), [(*tope[i], F+ROTO+.02), r[0] if i in (1, 2) else r[1]], .09, 4)
        bajo = casa.lados([-.3]*4)[i][0]
        fino.tube(C('c0562c'), [(*bajo, F+17.02), (*tope[i], F+ROTO+.02)], .11, 5)
        punta = casa.lados([1.5]*4)[i][0]
        fino.post(C('5a4a40'), punta, punta, F+16.6, F+16.85, .12, .05, 6)
    for e, n in ((casa.edges[1], 88), (casa.edges[3], 54), (casa.edges[0], 110), (casa.edges[2], 110)):
        g = Muro(fino, fino, shift(e.p, e.a, e.width), e.p, F)
        for i in range(n):
            u, s = g.width*(i+.25)/n, g.width/n*.5
            g.quad(C('756b5b'), u, u+s, 15.47, 15.6, .235, fino)
            fino.face(C('756b5b'), g.at(u, 15.47, .2), g.at(u+s, 15.47, .2), g.at(u+s, 15.47, .235), g.at(u, 15.47, .235))
        m = 5 if n == 88 else 7 if n == 54 else 11
        for i in range(m):
            u = g.width*(i+.5)/m
            for w, y, c in ((.27, 16.008, C('b8b4ab')), (.2, 16.0, V('e9e4cf'))):
                p = [g.at(u+a*w, y, .95+b*w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                fino.face(c, *p)

    # Dormers: five ornate ones to the plaza, small hooded ones on the other sides.
    PIEDRA = C('b9c4c8')
    for i, nombre in enumerate(('oeste', 'norte', 'este', 'sur')):
        f = casa.muro(i, 'buhardillas '+nombre, fondo=False)
        if i == 1:
            for k in c5:
                y, z = 17.0, 18.98
                f.relieve(PIEDRA, rect(k-.62, k+.62, y-.2, z), -1.3, .02)
                for s in (-1, 1):
                    f.relieve(PIEDRA, [(k+s*.62, y-.1), (k+s*.98, y-.1), (k+s*.94, y+.25), (k+s*.74, y+.45), (k+s*.7, y+1.3), (k+s*.62, y+1.45)], -1.0, -.1)
                f.relieve(PIEDRA, [(k-.85, z), (k-.85, z+.14)]+arc(k-.8, k+.8, z+.14, .4, 8)[1:-1]+[(k+.85, z+.14), (k+.85, z)], -1.5, .18)
                f.disco(C('98a3a7'), k, z+.26, .18, .18, .28)
                f.quad(VERDE, k-.42, k+.42, y+.05, z-.12, .04, f.near)
                for s in (-1, 1):
                    for a, b in ((.1, .5), (.55, .98)):
                        f.quad(CRISTAL, k+min(s*.05, s*.36), k+max(s*.05, s*.36), y+.05+a*1.8, y+.05+b*1.8, .05, f.near)
                f.quad(CRISTAL, k-.42, k+.42, y+.05, z-.12, .03)
        else:
            n = 4 if i == 3 else 10
            for j in range(n):
                k = f.width*(j+.5)/n
                y = 17.05
                caja = [(k-.42, y-.2), (k-.42, y+.72), (k-.2, y+.98), (k+.2, y+.98), (k+.42, y+.72), (k+.42, y-.2)]
                f.relieve(C('7b8287'), caja, -1.1, -.02)
                f.poly(CRISTAL, [(k-.24, y), (k-.24, y+.6), (k-.1, y+.76), (k+.1, y+.76), (k+.24, y+.6), (k+.24, y)], -.01, f.near)
                f.quad(M('5f8f86'), k-.02, k+.02, y, y+.75, 0, f.near)


# 2. Palacio Municipal -------------------------------------------------------------
ROSA, PERLA, BLANCO = C('ecc2b2'), C('d3c9c8'), C('f2f0ec')
ZOCALO, PARDO, ROJIZO, CUPULA = C('bfb7b8'), C('33231f'), C('6e3a26'), C('ddd8d4')


def hiladas(f, color, tramos, y0, y1, h=.43, d=.05, arcos=()):
    """Channelled courses. arcos are (centre, spring, radius) discs that interrupt them."""
    n = max(1, round((y1-y0)/h))
    for i in range(n):
        lo, hi = y0+(y1-y0)*i/n+.022, y0+(y1-y0)*(i+1)/n-.022
        for a, b in tramos:
            cortes = []
            for c, s, r in arcos:
                if hi > s and lo-s < r:
                    w = (r*r-max(0, lo-s)**2)**.5
                    cortes.append((c-w, c+w))
            u = a
            for p, q in sorted(cortes)+[(b, b)]:
                p = min(p, b)
                if p-u > .08:
                    f.perfil(color, u, p, [(0, hi), (d, hi-.015), (d, lo+.015), (0, lo)], f.near, False)
                u = max(u, q)


def arco_almohadillado(f, c, r, spring, y0, sill=True):
    """Ground-floor arch: radiating blocks, scrolled key, impost and brown glazing."""
    n, R = 11, r+.52
    for i in range(n):
        if i == n//2:
            continue
        a, b = pi*(i+.06)/n, pi*(i+.94)/n
        f.relieve(BLANCO, [(c-r*cos(a), spring+r*sin(a)), (c-R*cos(a), spring+R*sin(a)), (c-R*cos(b), spring+R*sin(b)), (c-r*cos(b), spring+r*sin(b))], .02, .07, f.near)
    f.relieve(BLANCO, orla(arco(c-R, c+R, spring, spring, R, 12), .09), 0, .09)
    t = spring+r
    f.perfil(BLANCO, c-.15, c+.15, [(0, t+.62), (.26, t+.62), (.28, t+.44), (.2, t+.3), (.2, t+.06), (.1, t-.08), (0, t-.08)], f.near)
    for s in (-1, 1):
        a, b = sorted((c+s*(r+.02), c+s*(R+.12)))
        f.box(BLANCO, a, b, spring-.2, spring, 0, .1)
    if sill:
        f.box(BLANCO, c-r-.1, c+r+.1, y0-.1, y0, -.05, .1, f.near)


def vidriera(f, u0, u1, y0, spring, r, e, puerta=False, visillo=False):
    f.poly(CLARO if puerta else V('2c2a2b'), arc(u0, u1, spring, r), e)
    f.quad(PARDO, u0, u1, y0, spring, e)
    f.abanico(PARDO, u0, u1, spring, r, e+.02, 5, .4)
    f.box(PARDO, u0, u1, spring-.06, spring+.06, e, e+.07, f.near)
    if puerta:
        f.hojas(u0, u1, y0, spring-.06, e, PARDO, 1, ((.74, .99, 'claro'),), .08)
        f.hojas(u0, u1, y0, y0+(spring-y0)*.74, e, PARDO, 2, ((.02, .12, 'panel'), (.13, .99, 'claro')), .09)
    else:
        f.hojas(u0, u1, y0, spring-.06, e, PARDO, 4, ((.02, .98, 'vidrio'),), .045)
    if visillo:
        # Pale curtains behind the glass, drawn back a little at the middle.
        c, TELA, PLIEGUE = (u0+u1)/2, V('b4b8b1'), V('969c97')
        lo, hi = (y0+(spring-y0)*.15, y0+(spring-y0)*.71) if puerta else (y0+.08, spring-.14)
        for s in (-1, 1):
            hueco = rng.uniform(.06, .17)
            if puerta:
                paneles = ((.1, u1-c-.1),)
            else:
                m = (u1-c)/2
                paneles = ((.05, m-.05), (m+.05, 2*m-.05))
            for p, q in paneles:
                p2 = max(p, hueco)
                f.poly(TELA, [(c+s*p2, hi), (c+s*q, hi), (c+s*q, lo), (c+s*min(q-.03, p2+.07), lo)], e+.019, f.near)
                for k in (.3, .62):
                    u = c+s*(p2+(q-p2)*k)
                    f.quad(PLIEGUE, u, u+.022, lo+.02, hi-.02, e+.0215, f.near)


def frontis(f, c, w, y0, y1, balcon):
    """Second-floor window with a curved pediment on consoles."""
    a, b = c-w/2, c+w/2
    f.quad(PARDO, a, b, y0, y1, -.3)
    f.hojas(a, b, y0, y1, -.3, PARDO, 2, ((.02, .7, 'vidrio'), (.73, .98, 'vidrio')), .06)
    f.relieve(BLANCO, orla(rect(a, b, y0, y1), .24), 0, .07)
    f.box(BLANCO, a-.42, b+.42, y1+.52, y1+.68, 0, .34)
    f.relieve(BLANCO, Polygon([(a-.42, y1+.68)]+arc(a-.42, b+.42, y1+.68, .84, 10)+[(b+.42, y1+.68)]), 0, .2)
    f.relieve(BLANCO, orla(arco(a-.28, b+.28, y1+.68, y1+.68, .68, 10), .17), .2, .34, f.near)
    f.disco(PERLA, c, y1+.98, .2, .2, .27)
    for s in (-1, 1):
        f.relieve(PERLA, [(c+s*.25, y1+.78), (c+s*.8, y1+.78), (c+s*.55, y1+1.08), (c+s*.28, y1+1.12)], .2, .24, f.near)
        f.taco(BLANCO, c+s*(w/2+.2), .2, y1+.52, .5, .24)
    f.taco(PERLA, c, .24, y1+.52, .42, .2)
    if balcon:
        # Stone balcony between end blocks, on two scroll brackets.
        y, L, D = 6.05, 1.42, .85
        f.perfil(BLANCO, c-L, c+L, [(0, y+.42), (D-.06, y+.42), (D-.06, y+.12), (D+.06, y+.1), (D+.06, y-.1), (D-.05, y-.2), (0, y-.2)])
        for s in (-1, 1):
            f.box(BLANCO, c+s*L-.22-.1*s, c+s*L+.22-.1*s, y+.42, y+1.35, .0, D-.06)
            f.mensula(PERLA, c+s*.95, .3, y-.2, .72, .74, f.near)
        f.box(BLANCO, c-L+.1, c+L-.1, y+1.2, y+1.37, D-.32, D-.02, back=True)
        for i in range(7):
            u = c+(i-3)*.27
            x, z, h = f.at(u, y+.42, D-.17)
            f.near.post(BLANCO, (x, z), (x, z), h, h+.34, .05, .1, 6, False)
            f.near.post(BLANCO, (x, z), (x, z), h+.34, h+.78, .1, .045, 6, False)
        for s in (-.7, .7):
            f.box(NEGRO, c+s-.13, c+s+.13, y+1.37, y+1.52, D-.3, D-.08, f.near)
    else:
        f.perfil(BLANCO, a-.34, b+.34, [(0, y0+.02), (.26, y0+.02), (.26, y0-.1), (.12, y0-.2), (0, y0-.2)])
        for s in (-1, 1):
            f.taco(BLANCO, c+s*(w/2+.1), .2, y0-.2, .34, .18)


def cuadrada(f, c, w, y0, y1):
    """Small third-floor window with an eared surround and a carved drop."""
    a, b = c-w/2, c+w/2
    f.quad(PARDO, a, b, y0, y1, -.28)
    f.hojas(a, b, y0, y1, -.28, PARDO, 4, ((.02, .7, 'vidrio'), (.73, .98, 'vidrio')), .035)
    o = .24
    marco = union_all([box(a-o, y0-o, b+o, y1+o), box(a-o-.14, y1-.12, b+o+.14, y1+o), box(a-o-.14, y0-o, b+o+.14, y0+.12)])
    f.relieve(BLANCO, marco.difference(box(a, y0, b, y1)), 0, .07)
    f.relieve(PERLA, [(c-.16, y1+.03), (c-.22, y1+.42), (c+.22, y1+.42), (c+.16, y1+.03)], 0, .13, f.near)
    f.relieve(PERLA, [(c-.52, y0-o), (c+.52, y0-o), (c+.3, y0-o-.14), (c, y0-o-.38), (c-.3, y0-o-.14)], 0, .09, f.near)


def figura(part, x, z, h, a, n, filas, lados=14):
    """Draped body through elliptical sections (u, d, y, half width, half depth, pleat)."""
    anillos = []
    for u, d, y, ru, rd, p in filas:
        anillo = []
        for i in range(lados):
            e = cos(tau*i/lados), sin(tau*i/lados)
            k = 1+(p if i % 2 else -p)
            s, t = u+ru*k*(e[0]*a[0]+e[1]*a[1]), d+rd*k*(e[0]*n[0]+e[1]*n[1])
            anillo.append((x+a[0]*s+n[0]*t, z+a[1]*s+n[1]*t, h+y))
        anillos.append(anillo)
    for p, q in zip(anillos, anillos[1:]):
        for i in range(lados):
            part.face(BLANCO, p[i-1], p[i], q[i], q[i-1])
    part.face(BLANCO, *anillos[-1])


def grupo(lejos, cerca, x, z, h, a, n, s):
    """Abstract sculpture group: a tall standing draped figure and a lower seated one at its outer side."""
    at = lambda u, d, y: (x+a[0]*u+n[0]*d, z+a[1]*u+n[1]*d, h+y)
    escala = lambda filas, u, d, k: [(u+p*k, d+q*k, y*k, r*k, t*k, f) for p, q, y, r, t, f in filas]
    lejos.bar(BLANCO, at(0, 0, 0)[:2], a, 1.8, 1.55, h, h+.22)
    U, D, K = -.24*s, -.2, 1.06
    pie = [(0, 0, .2, .4, .37, .13), (.01*s, .02, .55, .38, .34, .15), (.03*s, .04, .95, .35, .31, .14), (.05*s, .04, 1.35, .34, .28, .1),
           (.05*s, .02, 1.68, .32, .25, .06), (.02*s, 0, 1.98, .22, .18, .04), (0, .01, 2.28, .28, .22, .02), (0, 0, 2.52, .34, .18, 0),
           (0, 0, 2.63, .2, .13, 0), (0, .01, 2.69, .085, .09, 0), (0, .02, 2.8, .085, .09, 0), (.01*s, .04, 2.86, .12, .14, 0),
           (.01*s, .04, 2.98, .15, .17, 0), (.01*s, .03, 3.12, .15, .17, 0), (.01*s, .01, 3.24, .1, .12, 0), (.01*s, 0, 3.3, .05, .06, 0)]
    figura(cerca, x, z, h, a, n, escala(pie, U, D, K))
    figura(lejos, x, z, h, a, n, [(u, d, y, p*.84, q*.84, 0) for u, d, y, p, q, _ in escala([pie[i] for i in (0, 3, 5, 7, 9, 12, 14)], U, D, K)], 6)
    punto = lambda u, d, y: at(U+u*K, D+d*K, y*K)
    # One arm reaches outward over the companion, the other holds the cloak at the waist.
    cerca.tube(BLANCO, [punto(.3*s, 0, 2.48), punto(.5*s, .12, 2.12), punto(.74*s, .3, 1.92), punto(.84*s, .36, 1.87)], [.115, .09, .06, .04], 7)
    cerca.tube(BLANCO, [punto(-.3*s, 0, 2.48), punto(-.47*s, .03, 2.05), punto(-.3*s, .27, 1.86), punto(-.16*s, .3, 1.9)], [.115, .095, .06, .045], 7)
    cerca.tube(BLANCO, [punto(.28*s, .08, 2.56), punto(.06*s, .25, 2.28), punto(-.2*s, .25, 1.93), punto(-.36*s, .1, 1.5), punto(-.42*s, .02, .9), punto(-.4*s, 0, .3)], [.07, .09, .1, .12, .14, .09], 7)
    cerca.tube(BLANCO, [punto(.24*s, -.1, 2.52), punto(.34*s, -.2, 1.9), punto(.4*s, -.16, 1.1), punto(.42*s, -.1, .22)], [.08, .15, .18, .2], 7)
    cerca.post(BLANCO, at(U+.01*s*K, D+.02, 0)[:2], at(U+.01*s*K, D, 0)[:2], h+3.14*K, h+3.24*K, .19, .15, 9, False)
    # Seated companion on a block, knees to the plaza.
    U2, D2 = .5*s, .12
    lejos.bar(BLANCO, at(U2, D2-.12, 0)[:2], a, .62, .6, h+.2, h+.82)
    torso = [(0, -.1, .7, .29, .27, .05), (0, -.1, .95, .25, .21, .05), (0, -.08, 1.15, .2, .16, .03), (.01*s, -.04, 1.38, .25, .19, .02),
             (.01*s, -.03, 1.56, .3, .16, 0), (.01*s, -.02, 1.64, .17, .12, 0), (.01*s, 0, 1.7, .075, .08, 0), (.01*s, .02, 1.78, .1, .12, 0),
             (.01*s, .03, 1.9, .135, .15, 0), (.01*s, .02, 2.02, .13, .15, 0), (.01*s, 0, 2.12, .07, .08, 0)]
    figura(cerca, x, z, h, a, n, escala(torso, U2, D2, 1), 12)
    figura(lejos, x, z, h, a, n, [(u, d, y, p*.84, q*.84, 0) for u, d, y, p, q, _ in escala([torso[i] for i in (0, 2, 4, 6, 8, 10)], U2, D2, 1)], 6)
    falda = [(0, .34, .2, .33, .22, .14), (0, .34, .5, .3, .2, .14), (0, .28, .78, .29, .24, .08), (0, .16, .97, .24, .24, .03)]
    figura(cerca, x, z, h, a, n, escala(falda, U2, D2, 1), 12)
    for q in (-1, 1):
        cerca.tube(BLANCO, [at(U2+q*.14, D2-.02, .88), at(U2+q*.17, D2+.44, .93), at(U2+q*.18, D2+.5, .6), at(U2+q*.17, D2+.56, .22)], [.15, .13, .1, .08], 7)
    cerca.tube(BLANCO, [at(U2+.27*s, D2-.04, 1.5), at(U2+.4*s, D2+.1, 1.2), at(U2+.24*s, D2+.4, 1.02)], [.095, .075, .05], 6)
    cerca.tube(BLANCO, [at(U2-.25*s, D2-.04, 1.5), at(U2-.36*s, D2+.12, 1.24), at(U2-.16*s, D2+.34, 1.1)], [.095, .075, .05], 6)


CAPITEL = C('c6bcba')


def capitel(f, c, d, y0, y1, r):
    """Composite capital in the round: bell, two leaf rows, corner volutes, swags and a concave abacus."""
    F, (x, z) = f.floor, f.at(c, 0, d)[:2]
    at = lambda u, v, y: f.at(c+u, y, d+v)
    f.part.post(BLANCO, (x, z), (x, z), F+y0, F+y0+.09, r+.06, r+.06, 14, False)
    f.part.post(CAPITEL, (x, z), (x, z), F+y0+.09, F+y1-.15, r-.02, r+.13, 14, False)
    lado = [(-.72, .8), (-.45, .69), (-.15, .63), (.15, .63), (.45, .69), (.72, .8)]
    planta = Polygon([at(*p, 0)[:2] for q in range(4) for p in [(lado[i] if q == 0 else (lado[i][1], -lado[i][0]) if q == 1 else (-lado[i][0], -lado[i][1]) if q == 2 else (-lado[i][1], lado[i][0])) for i in range(6)]])
    assert planta.is_valid
    losa(f.part, BLANCO, planta, F+y1-.15, F+y1)
    for n, fase, yb, h in ((8, 0, .1, .42), (8, .5, .3, .5)):
        for i in range(n):
            t = tau*(i+fase)/n
            e, g = (cos(t), sin(t)), (-sin(t), cos(t))
            perf = [(r-.01, 0, .17), (r+.05, .55, .2), (r+.15, .92, .17), (r+.25, 1, .11), (r+.27, .84, .03)]
            p = lambda q, s, o=0: (x+e[0]*(q[0]+o)+g[0]*q[2]*s, z+e[1]*(q[0]+o)+g[1]*q[2]*s, F+y0+yb+h*q[1])
            for a, b in zip(perf, perf[1:]):
                for s in (-1, 1):
                    f.near.face(CAPITEL, p(a, 0, .035), p(a, s), p(b, s), p(b, 0, .035))
    k = .5**.5
    for su in (-1, 1):
        for sv in (-1, 1):
            # Scroll in the diagonal plane, with a raised eye on both faces.
            def q(rad, y, w): return at(su*k*rad-sv*k*w, sv*k*rad+su*k*w, y)
            for R, ancho, n in ((.2, .1, 11), (.085, .135, 6)):
                caras = [[q(.86+R*cos(tau*i/n), y1-.36+R*sin(tau*i/n), w) for i in range(n)] for w in (-ancho, ancho)]
                f.near.face(CAPITEL if n > 6 else BLANCO, *caras[0])
                f.near.face(CAPITEL if n > 6 else BLANCO, *caras[1])
                for i in range(n):
                    f.near.face(BLANCO, caras[0][i-1], caras[0][i], caras[1][i], caras[1][i-1])
            f.near.tube(CAPITEL, [q(r+.04, y0+.5, 0), q(r+.12, y1-.34, 0), q(.74, y1-.19, 0), q(.88, y1-.17, 0)], [.06, .075, .08, .05], 5)
    for m in range(4):
        gira = lambda u, v: ((u, v), (v, -u), (-u, -v), (-v, u))[m]
        f.near.tube(CAPITEL, [at(*gira(u, v), y1-y) for u, v, y in ((-.48, .6, .24), (-.26, .69, .4), (0, .72, .47), (.26, .69, .4), (.48, .6, .24))], [.045, .065, .085, .065, .045], 5)
        f.near.tube(BLANCO, [at(*gira(0, .55), y1-.11), at(*gira(0, .74), y1-.11)], [.15, .1], 6)


def capitel_plano(g, a, b, y0, y1, d=.16):
    """The same order as a flat capital on a tower corner pilaster."""
    g.perfil(CAPITEL, a, b, [(0, y1), (d+.22, y1), (d+.22, y1-.1), (d+.1, y1-.15), (d+.05, y1-.5), (d, y0+.08), (0, y0+.08)])
    g.box(BLANCO, a, b, y0, y0+.08, 0, d+.05)
    w = b-a
    for n, fila, yb, h, out in ((4, 0, .08, .36, .1), (3, 1, .26, .4, .15)):
        for i in range(n):
            u = a+w*((i+.5)/n if not fila else (i+1)/(n+1))
            q = w/n*.44 if not fila else w*.13
            g.relieve(CAPITEL, [(u-q*.8, y0+yb), (u-q, y0+yb+h*.5), (u-q*.62, y0+yb+h*.86), (u, y0+yb+h), (u+q*.62, y0+yb+h*.86), (u+q, y0+yb+h*.5), (u+q*.8, y0+yb)], d+.04, d+out, g.near)
            g.raya(BLANCO, (u, y0+yb+.04), (u, y0+yb+h-.05), .03, d+out+.004)
    for u in (a+.1, b-.1):
        g.disco(CAPITEL, u, y1-.32, .2, d+.04, d+.26, n=11)
        g.disco(BLANCO, u, y1-.32, .085, d+.26, d+.3, n=6)
    g.disco(BLANCO, (a+b)/2, y1-.16, .1, d+.1, d+.28, n=7)
    pts = [(a+.24, y1-.24), (a+w*.36, y1-.38), (a+w*.5, y1-.43), (a+w*.64, y1-.38), (b-.24, y1-.24)]
    g.near.tube(CAPITEL, [g.at(u, y, d+.15) for u, y in pts], [.035, .05, .065, .05, .035], 5)


def municipal():
    casa = Casa('w301268537', 'Palacio Municipal', scene.walk_y(-1629.25, 1981.55), .6)
    F, CORN = casa.floor, 15.2
    calle = {0, 1, 2, 3, 4, 8}
    casa.nucleo(PERLA, 16.7, calle, medianera=C('d8d2cf'))
    tapa(casa.core, C('a9a69f'), casa.shape, F+16.72)
    n_ = casa.muro(0, 'norte', casa.ring[0], casa.ring[4])
    e_, o_ = casa.muro(4, 'este'), casa.muro(8, 'oeste')
    W = n_.width
    med = W/2
    n_.libres, e_.libres, o_.libres = (True, True), (False, True), (True, False)

    def piso_bajo(f, ventanas, puertas, r):
        sp = 3.5
        huecos = [arco(c-r, c+r, 1.52, sp, r) for c in ventanas]
        umbral = {c: max(f.bajo(c-r, c+r))+.16 for c in puertas}
        huecos += [arco(c-r, c+r, umbral[c], sp, r) for c in puertas]
        return huecos, umbral, sp

    def compone(f, ventanas, puertas, tiras, zonas, balcones, visillo=False):
        """One wall: channelled ground floor, pink panels between channelled strips."""
        r = .66
        huecos, umbral, sp = piso_bajo(f, ventanas, puertas, r)
        ejes = sorted(ventanas+puertas)
        for a, b in zonas:
            dentro = [h for h in huecos if a < h[0][0] < b]
            f.pared(C('c2b9ba'), rect(a, b, casa.base, 5.7), dentro, 0, .32, BLANCO)
            vivos = [c for c in ejes if a < c < b]
            f.pared(ROSA, rect(a, b, 5.7, 16.0), [rect(c-.64, c+.64, 7.3, 9.75) for c in vivos]+[rect(c-.63, c+.63, 12.78, 14.36) for c in vivos], 0, .3, BLANCO)
            xs = [a]+[v for c in vivos for v in (c-r-.02, c+r+.02)]+[b]
            hiladas(f, PERLA, [(p, q) for p, q in zip(xs[::2], xs[1::2])], 1.5, sp-.2)
            hiladas(f, PERLA, [(a, b)], sp, 5.6, .43, .05, [(c, sp, r+.66) for c in vivos])
            for p, q in zip(xs[::2], xs[1::2]):
                u, v = p+(.14+.52 if p > a else 0), q-(.14+.52 if q < b else 0)
                if v > u:
                    f.box(BLANCO, u, v, sp-.16, sp-.04, 0, .08)
            # Plinth, cut at the doors.
            cortes = [a]+[v for c in vivos if c in puertas for v in (c-r, c+r)]+[b]
            for p, q in zip(cortes[::2], cortes[1::2]):
                f.perfil(ZOCALO, p, q, [(0, 1.48), (.12, 1.42), (.12, 1.28), (.17, 1.2), (.17, .42+min(f.bajo(p, q))), (.24, .34+min(f.bajo(p, q))), (.24, casa.base), (0, casa.base)])
            f.box(BLANCO, a, b, 11.95, 12.22, 0, .06)
        for c in ventanas:
            arco_almohadillado(f, c, r, sp, 1.52)
            vidriera(f, c-r, c+r, 1.52, sp, r, -.32, False, visillo)
        for c in puertas:
            arco_almohadillado(f, c, r, sp, 1.52, False)
            vidriera(f, c-r, c+r, umbral[c], sp, r, -.32, True, visillo)
            f.box(ZOCALO, c-r-.1, c+r+.1, casa.base, umbral[c], -.32, .28)
        for c in ejes:
            frontis(f, c, 1.28, 7.3, 9.75, balcones)
            cuadrada(f, c, 1.26, 12.78, 14.36)
        for a, b in tiras:
            f.box(PERLA, a, b, 5.98, CORN, 0, .03)
            hiladas(f, PERLA, [(a, b)], 6.1, CORN, .455, .085)
            for i in range(20):
                y = 6.1+(CORN-6.1)*(i+.5)/20
                u = (a+b)/2+(.18 if i % 2 else -.18)
                f.quad(C('a69d9e'), u-.011, u+.011, y-.2, y+.2, .09, f.near)

    compone(n_, [med-10.55, med-6.85, med+6.85, med+10.55], [],
            [(0, .88), (med-9.17, med-8.23), (med-5.55, med-4.6), (med+4.6, med+5.55), (med+8.23, med+9.17), (W-.88, W)],
            [(0, med-4.6), (med+4.6, W)], True)
    E = e_.width
    compone(e_, [E*.30, E*.68, E*.87], [E*.12, E*.49],
            [(0, .85), (E*.21-.45, E*.21+.45), (E*.395-.45, E*.395+.45), (E*.585-.45, E*.585+.45), (E*.775-.45, E*.775+.45), (E-.85, E)], [(0, E)], False, True)
    O = o_.width
    k5 = [O*v for v in (.11, .30, .49, .68, .87)]
    compone(o_, k5, [], [(0, .9)]+[((a+b)/2-.6, (a+b)/2+.6) for a, b in zip(k5, k5[1:])]+[(O-.95, O)], [(0, O)], False)
    e_.cooler(E*.12-.4, 7.35, .1)
    e_.farol(.5, 2.9, .1, 1.1)
    o_.farol(1.1, 2.8, .1, 1.1)
    o_.box(M('8c8f90'), O*.775-.03, O*.775+.03, 1.6, 9.5, .09, .15, o_.near)
    for s in (-.5, .15):
        o_.box(M('b9bab4'), O*.775+s, O*.775+s+.38, .9, 1.4, .17, .36, o_.near)
    o_.placa(C('d9d6cc'), .15, .75, 2.5, 2.9, .06)

    # Mouldings that run round the three street sides.
    casa.anillo(casa.core, BLANCO, [(0, 5.62), (.1, 5.66), (.1, 5.78), (.22, 5.88), (.22, 5.98), (0, 6.04)], calle)
    casa.anillo(casa.core, PERLA, [(0, CORN), (.1, CORN), (.1, 15.75), (.24, 15.84), (.24, 15.98), (.32, 16.0)], calle)
    casa.anillo(casa.core, BLANCO, [(.32, 16.0), (.86, 16.0), (.86, 16.22), (.98, 16.38), (1.02, 16.62), (.2, 16.72)], calle, tapas=False)
    for f, a, b in ((n_, 0, med-4.6), (n_, med+4.6, W), (e_, 0, E), (o_, 0, O)):
        n = round((b-a)/.62)
        for i in range(n):
            u = a+(b-a)*(i+.5)/n
            f.perfil(PERLA, u-.11, u+.11, [(.24, 16.0), (.78, 16.0), (.8, 15.88), (.5, 15.78), (.24, 15.74)], f.near)
        m = max(2, round((b-a)/2.1))
        for i in range(m):
            p, q = a+(b-a)*i/m+.14, a+(b-a)*(i+1)/m-.14
            f.quad(C('a59c9d'), p, q, 15.3, 15.64, .106, f.near)
            for j in range(round((q-p)/.3)):
                u = p+.15+j*.3
                f.poly(C('ddd6d4'), [(u-.1, 15.47), (u, 15.57), (u+.1, 15.47), (u, 15.37)], .112, f.near)
    # Roof balustrade with pink pedestals.
    for nombre, f, tramos in (('norte', n_, ((0, med-4.7), (med+4.7, W))), ('este', e_, ((.0, E),)), ('oeste', o_, ((0, O),))):
        g = casa.muro(0, 'balaustrada '+nombre, fondo=False)
        g.p, g.a, g.n, g.width = f.p, f.a, f.n, f.width
        for a, b in tramos:
            n = 2 if nombre == 'norte' else 5
            g.box(BLANCO, a, b, 16.68, 16.95, -.3, .08, back=True)
            g.box(BLANCO, a, b, 17.92, 18.1, -.32, .1, back=True)
            s = (b-a-.62)/n
            for i in range(n+1):
                u = a+i*s
                antes = len(g.part.faces)
                g.box(ROSA, u, u+.62, 16.95, 17.92, -.26, .04, back=True)
                del g.part.faces[antes:antes+2]     # both ends lie in the rails
                if i < n:
                    m = round((s-.62)/.27)
                    for j in range(m):
                        x, z, h = g.at(u+.62+(s-.62)*(j+.5)/m, 16.95, -.11)
                        # Open at both ends, which the two rails hide.
                        aro = [[(x+r*cos(tau*q/5), z+r*sin(tau*q/5), h+y) for q in range(5)] for y, r in ((0, .05), (.4, .1), (.97, .05))]
                        for p, q in zip(aro, aro[1:]):
                            for w in range(5):
                                g.near.face(BLANCO, p[w-1], p[w], q[w], q[w-1])
    # Plain parapet and damp on the party walls, which rise above their neighbours.
    for i in (5, 6, 7):
        f = casa.edges[i]
        casa.core.face(C('d8d2cf'), f.at(f.width, 16.7), f.at(0, 16.7), f.at(0, 17.6), f.at(f.width, 17.6))
        casa.core.face(C('c9c4c0'), f.at(f.width, 16.7, -.22), f.at(0, 16.7, -.22), f.at(0, 17.6, -.22), f.at(f.width, 17.6, -.22))
        casa.core.face(BLANCO, f.at(f.width, 17.6), f.at(0, 17.6), f.at(0, 17.6, -.22), f.at(f.width, 17.6, -.22))
        g = Muro(casa.near, casa.near, casa.ring[i], casa.ring[i+1], F)
        g.chorreo(C('d8d2cf'), .2, f.width-.2, 17.58, round(f.width*2.6), 2.6)

    # Centre: portal, great window and two giant columns ............................
    f = n_
    a, b = med-4.6, med+4.6
    r, sp = 1.78, 12.12
    f.pared(ROSA, rect(a, b, casa.base, 16.0), [rect(med-1.3, med+1.3, .45, 4.86), arco(med-r, med+r, 7.35, sp, r, 16)], 0, .4, BLANCO)
    for s in (-1, 1):
        p, q = sorted((med+s*4.6, med+s*2.75))
        f.box(PERLA, p, q, casa.base, 15.3, 0, .12)
        c = med+s*3.5
        # Pedestal with a blank plaque, shaft, composite capital and broken entablature.
        for w, lo, hi, d in ((.98, casa.base, .62, 1.98), (.86, .62, 1.2, 1.86), (.8, 1.2, 3.15, 1.78), (.9, 3.15, 3.4, 1.9), (.98, 3.4, 3.66, 2.0)):
            f.box(PERLA if hi < 3.2 else BLANCO, c-w, c+w, lo, hi, 0, d)
        f.placa(C('2f2c2a'), c-.5, c+.5, 1.95, 2.4, 1.78)
        x, z, _ = f.at(c, 0, .98)
        for lo, hi, r0, r1, k in ((3.66, 3.86, .74, .74, 14), (3.86, 4.06, .68, .58, 14), (4.06, 9, .53, .53, 14), (9, 14.02, .53, .46, 14)):
            f.part.post(BLANCO if hi < 14.5 else PERLA, (x, z), (x, z), F+lo, F+hi, r0, r1, k, False)
        capitel(f, c, .98, 14.0, 15.2, .46)
        f.box(BLANCO, c-.76, c+.76, 15.2, 15.4, 0, 1.74)
        f.box(PERLA, c-.64, c+.64, 15.4, 16.0, 0, 1.62)
        for w, lo, hi, d in ((.74, 16.0, 16.15, 1.72), (1.12, 16.15, 16.42, 2.12), (1.26, 16.42, 16.72, 2.28), (1.0, 16.72, 17.05, 2.0)):
            f.box(BLANCO, c-w, c+w, lo, hi, 0, d)
        for i in range(4):
            f.taco(PERLA, c-.78+i*.52, .2, 16.15, .24, 2.02-1.62, d=1.62)
        lado = 'este' if s < 0 else 'oeste'
        grupo(casa.parte('Grupo escultórico '+lado), casa.parte('Figuras del grupo '+lado, True), *f.at(c, 0, 1.0)[:2], F+17.05, f.a, f.n, s)
    f.box(PERLA, med-2.75, med+2.75, 15.25, 16.0, 0, .42)
    f.quad(C('b9b0b0'), med-2.3, med+2.3, 15.42, 15.84, .426, f.near)
    f.box(BLANCO, med-2.75, med+2.75, 16.0, 16.2, 0, .95)
    f.box(BLANCO, med-2.75, med+2.75, 16.2, 16.72, 0, 1.15)
    for i in range(8):
        f.taco(PERLA, med-2.35+i*.67, .22, 16.0, .26, .44, d=.42)
    # Great window.
    f.poly(V('232a2e'), arc(med-r, med+r, sp, r, 16), -.4)
    f.quad(PARDO, med-r, med+r, 7.35, sp, -.4)
    f.box(PARDO, med-r, med+r, 11.3, 12.14, -.4, -.26)
    for y0, y1 in ((7.5, 8.75), (8.85, 10.35), (10.45, 11.2)):
        for i in range(6):
            u = med-r+.1+i*(2*r-.2)/6
            f.quad(C('cfc8ae'), u+.05, u+(2*r-.2)/6-.05, y0, y1, -.385, f.near)
    for i in range(1, 6):
        u = med-r+.1+i*(2*r-.2)/6
        f.box(PARDO, u-.05, u+.05, 7.35, 11.3, -.4, -.3, f.near)
    for i in range(1, 4):
        u = med-r+2*r*i/4
        f.raya(PARDO, (u, sp), (u, sp+(r*r-(u-med)**2)**.5), .08, -.36)
    for i in range(4):
        u0 = med-r+r*i/2
        for s in (0, 1):
            p, q = (u0+.05, sp+.1), (u0+r/2-.05, sp+1.0)
            if i in (0, 3):
                p, q = ((u0+r/2-.05, sp+.1), (u0+r*.28, sp+.8)) if i == 0 else ((u0+.05, sp+.1), (u0+r*.22, sp+.8))
            if s:
                p, q = (p[0], q[1]), (q[0], p[1])
            f.raya(PARDO, p, q, .035, -.37)
    f.raya(PARDO, (med-r*.8, sp+1.05), (med+r*.8, sp+1.05), .06, -.365)
    f.relieve(BLANCO, orla(arco(med-r, med+r, sp, sp, r, 16), .62), 0, .14)
    f.relieve(BLANCO, orla(arco(med-r-.42, med+r+.42, sp, sp, r+.42, 16), .2), .14, .24, f.near)
    f.mensula(BLANCO, med, .5, sp+r+.95, 1.0, .5, f.near)
    for s in (-1, 1):
        p, q = sorted((med+s*r, med+s*(r+.62)))
        f.box(ROSA, p, q, 7.35, sp-.55, 0, .1)
        f.box(BLANCO, p-.06, q+.06, sp-.55, sp, 0, .2)
        # Winged relief that follows the arch in one piece, with a garland down to the impost.
        R = r+.62
        fuera_arco = box(med-2.72, 12.3, med+2.72, 15.16).difference(Point(med, sp).buffer(R+.03, 24))
        polar = lambda g, rad: (med+s*rad*cos(pi*g/180), sp+rad*sin(pi*g/180))
        eje = LineString([polar(g, R+.2) for g in range(8, 75, 6)])
        feston = union_all([Point(polar(g, R+.2+.03*(k % 2))).buffer(.17 if g < 40 else .2, 2) for k, g in enumerate(range(8, 75, 5))])
        f.relieve(PERLA, eje.buffer(.2, 4).intersection(fuera_arco).simplify(.01), 0, .05)
        f.relieve(PERLA, feston.intersection(fuera_arco).simplify(.008), .05, .1)
        f.relieve(BLANCO, eje.buffer(.05, 2).intersection(fuera_arco), .1, .125, f.near)
        # Folded wing: smooth leading edge, scalloped feather tips, grooves between the feathers.
        hombro = polar(47, R+.16)
        en = lambda pts: [(hombro[0]+s*x, hombro[1]+y) for x, y in pts]
        ala = Polygon(en([(-.04, -.12), (-.07, .22), (.02, .58), (.2, .87), (.48, 1.05), (.84, 1.09), (.76, .95), (.89, .83), (.77, .71), (.87, .57),
                          (.72, .47), (.79, .32), (.61, .25), (.63, .09), (.43, .06), (.38, -.1), (.16, -.16)]))
        f.relieve(BLANCO, ala.intersection(fuera_arco), 0, .11)
        for p, q in (((.3, .9), (.76, .95)), ((.17, .74), (.77, .71)), ((.1, .58), (.72, .47)), ((.08, .4), (.61, .25)), ((.07, .2), (.43, .06))):
            f.raya(C('b3a9a8'), *en([p, q]), .03, .114)
        manto = Polygon(en([(-.05, -.08), (-.07, .22), (.02, .58), (.2, .87), (.48, 1.05), (.5, .93), (.36, .8), (.38, .68), (.25, .6), (.28, .46), (.18, .38), (.22, .22), (.13, .12), (.14, -.04)]))
        f.relieve(BLANCO, manto.intersection(fuera_arco), .11, .17, f.near)
        f.disco(BLANCO, *polar(60, R+.3), .15, .09, .24, n=10)
    # Portal.
    for s in (-1, 1):
        c = med+s*1.95
        f.box(BLANCO, c-.34, c+.34, casa.base, .95, 0, .62)
        f.box(BLANCO, c-.27, c+.27, .95, 5.05, 0, .46)
        for i in range(7):
            f.box(BLANCO, c-.33, c+.33, 1.1+i*.53, 1.45+i*.53, .3, .54, f.near)
        f.box(BLANCO, c-.4, c+.4, 4.85, 5.08, 0, .62)
    f.box(BLANCO, med-2.4, med+2.4, 5.08, 5.5, 0, .62)
    f.box(BLANCO, med-2.62, med+2.62, 5.5, 5.72, 0, .86)
    f.relieve(PERLA, [(med-2.45, 5.72), (med, 6.95), (med+2.45, 5.72)], 0, .58)
    for s in (-1, 1):
        f.relieve(BLANCO, [(med+s*2.66, 5.72), (med+s*2.66, 5.9), (med, 7.25), (med, 6.95), (med+s*2.1, 5.72)], .0, .86)
        f.relieve(C('b9b0ae'), [(med+s*.55, 5.85), (med+s*1.5, 5.85), (med+s*.9, 6.2), (med+s*.55, 6.45)], .58, .64, f.near)
    f.relieve(C('b8912f'), [(med-.3, 6.5), (med+.3, 6.5), (med+.3, 6.05), (med, 5.8), (med-.3, 6.05)], .58, .7, f.near)
    f.box(BLANCO, med-2.45, med+2.45, 6.1, 7.32, 0, .3)
    f.quad(ROJIZO, med-1.3, med+1.3, .45, 4.86, -.4)
    f.quad(V('262b2c'), med-1.1, med+1.1, 3.42, 4.7, -.36, f.near)
    f.box(ROJIZO, med-1.3, med+1.3, 3.2, 3.36, -.4, -.26, f.near)
    f.hojas(med-1.14, med+1.14, .5, 3.2, -.4, ROJIZO, 2, ((.02, .22, 'panel'), (.25, .55, 'panel'), (.58, .97, 'panel')), .12)
    for i in range(3):
        f.box(C('bdb8b2'), med-1.62, med+1.62, casa.base, .45-i*.16, .5 if i else -.4, .62+i*.32)

    # Tower and vault .............................................................
    T0, T1, D0, D1 = med-4.25, med+4.25, -.3, -13.4
    pies = [f.at(u, 0, d)[:2] for u, d in ((T1, D0), (T0, D0), (T0, D1), (T1, D1))]
    pies = list(orient(Polygon(pies), 1).exterior.coords)[:-1]
    for i in range(4):
        g = casa.muro(i, f'torre {i+1}', pies[i], pies[(i+1) % 4], False)
        g.libres = (True, True)
        L, norte = g.width, g.n[0]*f.n[0]+g.n[1]*f.n[1] > .9
        ks = [L/2] if L < 9 else [2.9, L/2, L-2.9]
        rr, s0 = .78, 20.52
        g.pared(ROSA, rect(0, L, 16.7, 22.2), [arco(k-rr, k+rr, 18.35, s0, rr) for k in ks], 0, .3, BLANCO)
        for k in ks:
            g.poly(V('2c3236'), arco(k-rr, k+rr, 18.35, s0, rr), -.3)
            g.abanico(PARDO, k-rr, k+rr, s0, rr, -.28, 5, .5)
            for j in (-.52, -.26, 0, .26, .52):
                g.quad(PARDO, k+j-.02, k+j+.02, 18.35, s0, -.28, g.near)
            g.box(PARDO, k-rr, k+rr, s0-.05, s0+.05, -.3, -.24, g.near)
            g.relieve(BLANCO, orla(arco(k-rr, k+rr, s0-.1, s0, rr), .42), 0, .12)
            g.relieve(PERLA, [(k-.14, s0+rr), (k-.22, s0+rr+.62), (k+.22, s0+rr+.62), (k+.14, s0+rr)], 0, .2, g.near)
            for s in (-1, 1):
                a, b = sorted((k+s*(rr+.02), k+s*(rr+.5)))
                g.box(PERLA, a, b, 18.1, s0-.4, 0, .07, g.near)
                g.box(BLANCO, a-.06, b+.06, s0-.4, s0-.1, 0, .13, g.near)
                if norte or k == L/2:
                    m = k+s*2.15
                    q = [(m-.55, 21.9), (m+.55, 21.9), (m+.55*(s > 0)+.1*(s < 0), 20.95), (m-.55*(s < 0)-.1*(s > 0), 20.95)]
                    g.relieve(BLANCO, Polygon(q).buffer(0).difference(Polygon(q).buffer(-.16, join_style='mitre')), 0, .06, g.near)
        g.box(BLANCO, 0, L, 17.95, 18.12, 0, .12)
        g.box(BLANCO, 1.2, L-1.2, s0-.1, s0+.12, 0, .1) if norte else None
        for a, b in ((0, 1.2), (L-1.2, L)):
            g.box(PERLA, a, b, 16.7, 21.25, 0, .16)
            capitel_plano(g, a, b, 21.25, 22.2)
        n = round((L-2.4)/.62)
        for j in range(n):
            u = 1.2+(L-2.4)*(j+.5)/n
            g.taco(BLANCO, u, .2, 22.88, .5, .34)
            if j < n-1:
                v = u+(L-2.4)/n/2
                g.box(BLANCO, v-.13, v+.13, 22.45, 22.72, 0, .04, g.near)
                g.quad(ROSA, v-.07, v+.07, 22.51, 22.66, .045, g.near)
        # Black weathering under the tower cornice.
        for _ in range(round(L*1.6)):
            u, w, y = rng.uniform(.2, L-.3), rng.uniform(.05, .2), rng.uniform(.25, .6)
            g.poly(C(rng.choice(('8f8986', 'a39c99', '7e7976'))), [(u, 22.88), (u+w, 22.88), (u+w*.7, 22.88-y), (u+w*.2, 22.88-y*.8)], .112, g.near)
    corona = casa.parte('Coronación de la torre')
    casa.anillo(corona, PERLA, [(.0, 22.2), (.1, 22.2), (.1, 22.9), (.5, 22.9), (.5, 23.1), (.68, 23.3), (.72, 23.45), (0, 23.5)], ring=pies, tapas=False)
    casa.anillo(corona, BLANCO, [(-.25, 23.45), (-.25, 24.25), (-.2, 24.3), (-.45, 24.35)], ring=pies, tapas=False)
    for p in pies:
        c = Polygon(pies).centroid
        q = (p[0]+(c.x-p[0])*.1, p[1]+(c.y-p[1])*.1*1.3)
        q = casa.lados([-.42]*4, pies)[pies.index(p)][0]
        corona.bar(PERLA, q, f.a, 1.35, 1.35, F+23.45, F+24.0)
        corona.bar(BLANCO, q, f.a, 1.5, 1.5, F+24.0, F+24.16)
        corona.bar(PERLA, q, f.a, 1.2, 1.2, F+24.16, F+24.5)
    # Smooth vault, rounded at its ends. The top is the least certain height.
    plano = Polygon(pies)
    medio = plano.centroid
    la, lb = (T1-T0)/2, (D0-D1)/2
    BROTE, ALZA = 24.3, 4.5
    def corte(t, menos=0):
        """Rounded rectangle of the vault at an angle up its elliptical side."""
        k = .45+menos+(la-.47-menos)*(1-cos(t))
        x, y = la-k, lb-k
        j = min(.5, x*.8)
        pts = []
        for e, (cx, cy) in enumerate(((x-j, y-j), (j-x, y-j), (j-x, j-y), (x-j, j-y))):
            for i in range(4):
                g = tau*(e+i/3)/4
                u, v = cx+j*cos(g), cy+j*sin(g)
                pts.append((medio.x+f.a[0]*u+f.n[0]*v, medio.y+f.a[1]*u+f.n[1]*v))
        return list(orient(Polygon(pts), 1).exterior.coords)[:-1] if len(pts) else pts
    # A plain inner vault for the distance and a finely ringed shell over it.
    fina = casa.parte('Bóveda de la torre', True)
    for part, pasos, menos in ((casa.core, 7, .1), (fina, 30, 0)):
        filas = [(corte(pi/2*k/pasos*.992, menos), BROTE+(ALZA-menos)*sin(pi/2*k/pasos)) for k in range(pasos+1)]
        m = len(filas[0][0])
        for (p, y), (q, z) in zip(filas, filas[1:]):
            assert len(p) == len(q) == m
            k = min(range(m), key=lambda j: dist(q[j], p[0]))
            q = q[k:]+q[:k]
            for j in range(m):
                part.face(CUPULA, (*p[j-1], F+y), (*p[j], F+y), (*q[j], F+z), (*q[j-1], F+z))
        tapa(part, CUPULA, Polygon(filas[-1][0]), F+filas[-1][1])
    tapa(casa.core, CUPULA, plano, F+23.47)
    # Roof equipment behind the balustrade, out of sight from the street.
    for u, d in ((3.2, -9), (3.2, -11.5), (22.6, -8)):
        equipo(casa.near, *f.at(u, 0, d)[:2], F+16.72, f.a)
    tanque(casa.near, *f.at(22.4, 0, -12)[:2], F+16.72)


# 3. Hotel Central ------------------------------------------------------------------
GRISV, NIEVE, AZUL, HUESO = C('a9b4b1'), C('f1f1ec'), C('7c8a99'), C('e6e0cf')
ACERO = M('6f7c86')
MANSARDA, JUNTA, CAPOTA = C('717b70'), C('7f897e'), ('Ground', '9db37a', 'zinc')
S1, S2, S3, MAN = 4.5, 8.55, 13.9, 18.3
LUZ = [(.05, 0), (.05, .56), (.27, .5), (.34, .39), (.47, .29), (.62, .235), (.79, .22), (.79, 0)]
ENCAJE = volutas(Polygon(LUZ), 11, .115, .026)
FLECHA = .34                     # rise of the flat basket arches on the ground floor


def puerta_hotel(f, c, y0, top, tipo, w=1.78):
    """Ground opening with a cream surround that steps into scrolled ears."""
    a, b, rise = c-w/2, c+w/2, FLECHA
    sp = top-rise
    e, SOMBRA, r = -.3, C('c9c2ae'), w/2
    hueco = Polygon(arco(a, b, y0, sp, rise))
    # Plain jambs, then a field over the arch up to the stepped cornice between the ears.
    f.relieve(HUESO, union_all([box(a-.24, y0, a, top), box(b, y0, b+.24, top), box(a-.24, sp-.1, b+.24, top+.3)]).difference(hueco), 0, .06)
    f.relieve(HUESO, orla(arco(a, b, sp-.35, sp, rise), .09).difference(hueco), .06, .09, f.near)
    f.perfil(HUESO, a-.24, b+.24, [(0, top+.56), (.3, top+.56), (.3, top+.48), (.22, top+.46), (.2, top+.38), (.13, top+.36), (.11, top+.26), (0, top+.24)])
    for s in (-1, 1):
        u = c+s*(r+.38)
        # Quarter-round shoulder, fluted ear and the scroll that crowns it.
        f.relieve(HUESO, [(c+s*(r+.06), sp-.62), (c+s*(r+.06), sp-.06), (c+s*(r+.52), sp-.06), (c+s*(r+.5), sp-.24), (c+s*(r+.42), sp-.42), (c+s*(r+.28), sp-.55)], 0, .14)
        f.box(HUESO, u-.14, u+.14, sp-.06, top+.6, 0, .18)
        f.disco(HUESO, u, top+.66, .155, 0, .23, n=9)
        f.disco(SOMBRA, u, top+.66, .06, .23, .245, n=6)
        f.disco(SOMBRA, c+s*(r+.24), sp-.24, .085, .14, .155, n=6)
        for k in (-.06, .015):
            f.quad(SOMBRA, u+k, u+k+.035, sp+.06, top+.44, .186, f.near)
        q = min(f.cota(u), y0)
        p, m = sorted((c+s*(r-.01), c+s*(r+.29)))
        f.box(AZUL, p, m, q-.2, y0+.36, 0, .13)
        f.box(C('8f9ba8'), p, m, y0+.36, y0+.41, 0, .1, f.near)
    f.box(MARMOL, a-.04, b+.04, y0-.35, y0, e, .1)
    if tipo == 'cristal':
        # Dark plate glass: a soft reflection of its own in every opening, and pale shelves behind two of three.
        f.poly(V('25302f'), arco(a, b, y0, sp, rise), e)
        f.box(NIEVE, a, a+.05, y0, sp, e, e+.05, f.near)
        f.box(NIEVE, b-.05, b, y0, sp, e, e+.05, f.near)
        u, k, z = a+rng.uniform(.1, .5), rng.uniform(.45, .9), y0+rng.uniform(.1, 1.1)
        f.poly(V('2d3a39'), [(u, z), (u+k, z+rng.uniform(-.1, .25)), (min(b-.07, u+k+.25), sp-.08), (u+.2, sp-.08)], e+.008, f.near)
        if rng.random() < .67:
            u, k, z = a+rng.uniform(.15, .7), rng.uniform(.5, .85), y0+rng.uniform(.45, .8)
            f.quad(V('6f7a77'), u, u+k, y0+.05, z, e+.012, f.near)
            f.quad(V('4a5654'), u, u+k, z+.5, z+.54, e+.012, f.near)
        return
    color = C('cfe0d2') if tipo == 'verde' else C('e9ddd0')
    f.poly(color, arco(a, b, y0, sp, rise), e)
    f.hojas(a, b, y0, top-.7, e, color, 4, ((.02, .2, 'panel'), (.24, .58, 'vidrio' if tipo == 'verde' else 'claro'), (.61, .98, 'vidrio' if tipo == 'verde' else 'claro')), .075)
    # Scroll lace in two lights that swoop up to the middle stile.
    for s in (-1, 1):
        g = lambda pts: [(c+s*u, top-.66+y) for u, y in pts]
        f.relieve(HUECO, g(LUZ), e, e+.014, f.near, False)
        for pts, ancho in ENCAJE:
            f.cinta(NIEVE, g(pts), ancho, e+.022)


def ventana_balcon(f, c, centro=False):
    """Second-floor French window with a pediment."""
    w, y0 = 1.4, S1+.04
    a, b = c-w/2, c+w/2
    if centro:
        a, b = c-.9, c+.9
        f.quad(NIEVE, a, b, y0, y0+2.35, -.26)
        f.hojas(a, b, y0, y0+2.35, -.26, NIEVE, 2, ((.02, .25, 'panel'), (.28, .97, 'vidrio', 2)), .12)
        for s in (-1, 1):
            f.box(NIEVE, c+s*1.1-.2, c+s*1.1+.2, y0, y0+3.45, 0, .12)
            f.mensula(NIEVE, c+s*1.1, .3, y0+3.9, .5, .7)
        f.box(NIEVE, a-.2, b+.2, y0+2.35, y0+2.55, 0, .1)
        f.relieve(NIEVE, box(c-.9, y0+2.65, c+.9, y0+3.35).difference(box(c-.8, y0+2.75, c+.8, y0+3.25)), 0, .05)
        q = Polygon([(c-.26, y0+3), (c, y0+3.24), (c+.26, y0+3), (c, y0+2.76)])
        f.relieve(NIEVE, q.difference(q.buffer(-.06, join_style='mitre')), 0, .06, f.near)
        return
    sp, rise = y0+2.02, .5
    f.poly(NIEVE, arco(a, b, y0, sp, rise), -.26)
    f.hojas(a, b, y0, sp, -.26, NIEVE, 2, ((.02, .2, 'panel'),), .1)
    m = (w/2-.1)/2
    for s in (-1, 1):
        for k in (0, 1):
            p, q = sorted((c+s*(.07+k*m), c+s*(.01+(k+1)*m)))
            h = lambda u: sp+rise*max(0, 1-((u-c)/(w/2))**2)**.5-.1
            f.quad(CRISTAL, p, q, y0+.55, y0+1.45, -.244, f.near)
            f.poly(CRISTAL, [(p, y0+1.52), (p, h(p)), (q, h(q)), (q, y0+1.52)], -.244, f.near)
    f.relieve(NIEVE, union_all([box(a-.3, y0, b+.3, y0+2.78)]).difference(Polygon(arco(a, b, y0-.1, sp, rise))), 0, .06)
    for s in (-1, 1):
        u = c+s*(w/2+.2)
        f.box(NIEVE, u-.09, u+.09, y0, y0+2.5, .06, .1, f.near)
        f.taco(NIEVE, u, .15, y0+2.78, .26, .16, f.near, cubierto=True)
    f.box(NIEVE, a-.42, b+.42, y0+2.78, y0+2.92, 0, .26)
    f.relieve(NIEVE, [(a-.34, y0+2.92), (c, y0+3.42), (b+.34, y0+2.92)], 0, .1)
    for s in (-1, 1):
        f.relieve(NIEVE, [(c+s*(w/2+.44), y0+2.92), (c+s*(w/2+.44), y0+3.0), (c, y0+3.6), (c, y0+3.44), (c+s*(w/2+.2), y0+2.92)], 0, .26)
    f.disco(C('dcdcd4'), c, y0+3.1, .1, .1, .14, n=6)


def gemela(f, c, y0, frontal=False, alto=2.25):
    """Third-floor pair of arched lights under one joined archivolt."""
    r, m = .31, .09
    luces = [arco(c+s*(m+r)-r, c+s*(m+r)+r, y0, y0+alto, r, 6) for s in (-1, 1)]
    for l in luces:
        a, b = l[0][0], l[-1][0]
        f.poly(NIEVE, l, -.24)
        f.hojas(a, b, y0, y0+alto+.02, -.24, NIEVE, 1, ((.02, .24, 'panel'), (.27, .98, 'vidrio', 2)), .07)
        f.poly(CRISTAL, arc(a+.07, b-.07, y0+alto+.05, r-.07, 6), -.224, f.near)
    forma = union_all([Polygon(l) for l in luces])
    if frontal:
        f.relieve(NIEVE, box(c-1.02, y0, c+1.02, y0+2.72).difference(forma), 0, .07)
        f.box(NIEVE, c-1.18, c+1.18, y0+2.72, y0+2.88, 0, .28)
        for s in (-1, 1):
            f.relieve(NIEVE, [(c+s*1.16, y0+2.88), (c+s*1.16, y0+3.0), (c+s*.34, y0+3.62), (c+s*.26, y0+3.42), (c+s*.9, y0+2.88)], 0, .24)
            f.disco(NIEVE, c+s*.3, y0+3.5, .12, .0, .24, n=6)
        return
    o = union_all([Polygon(arco(c+s*(m+r)-r-.24, c+s*(m+r)+r+.24, y0, y0+alto, r+.3, 8)) for s in (-1, 1)])
    f.relieve(NIEVE, o.union(box(c-m-.02, y0, c+m+.02, y0+alto+.2)).difference(forma), 0, .06)
    i = union_all([Polygon(arco(c+s*(m+r)-r-.1, c+s*(m+r)+r+.1, y0+alto-.1, y0+alto, r+.12, 8)) for s in (-1, 1)])
    g = o.buffer(-.07, join_style='mitre')
    f.relieve(C('dadbd5'), g.difference(i).intersection(box(c-2, y0+alto, c+2, y0+alto+1)), .06, .064, f.near, False)


def balcon(f, c, y, L, postes, D=.95, d=0):
    """Separate balcony: moulded slab, two scroll brackets and waved iron."""
    f.perfil(NIEVE, c-L, c+L, [(d, y), (d+D, y), (d+D, y-.1), (d+D-.07, y-.18), (d+D-.07, y-.26), (d, y-.26)])
    for s in (-1, 1):
        f.mensula(NIEVE, c+s*(L-.34), .26, y-.26, .46, D*.78, d=d)
    a, b, e = c-L+.06, c+L-.06, d+D-.1
    if postes:
        for u in (a, b-.24):
            f.box(NIEVE, u, u+.24, y, y+.96, e-.12, e+.1, f.near, True)
            f.box(NIEVE, u-.03, u+.27, y+.96, y+1.06, e-.15, e+.13, f.near, True)
        a, b = a+.24, b-.24
    f.malla(ACERO, a, b, y, 1.0, e)
    for u in (c-L+.08, c+L-.1):
        n = 4
        for i in range(n):
            s = d+(e-d)*(i+.3)/n
            f.near.face(ACERO, f.at(u, y+.05, s), f.at(u, y+.97, s), f.at(u, y+.97, s+.022), f.at(u, y+.05, s+.022))
        f.near.face(ACERO, f.at(u, y+.95, d), f.at(u, y+1.0, d), f.at(u, y+1.0, e), f.at(u, y+.95, e))


def buhardilla(f, c):
    """Attic window in the mansard, white frame and small crest."""
    y0, y1 = 14.35, 17.72
    f.relieve(NIEVE, box(c-.92, y0, c+.92, y1), -.75, .12)
    f.box(NIEVE, c-1.02, c+1.02, y1-.14, y1+.02, -.7, .24)
    f.quad(V('8b999c'), c-.64, c+.64, y0+.3, y1-.36, .13)
    for a, b, lo, hi in ((-.05, .05, y0+.3, y1-.36), (-.64, .64, (y0+y1)/2-.05, (y0+y1)/2+.05)):
        f.box(NIEVE, c+a, c+b, lo, hi, .12, .17, f.near)
    f.relieve(NIEVE, [(c-.34, y1+.02)]+arc(c-.22, c+.22, y1+.06, .24, 6)+[(c+.34, y1+.02)], -.2, .2, f.near)
    f.box(NIEVE, c-.98, c+.98, y0-.06, y0+.06, -.1, .2, f.near)


def hotel():
    casa = Casa('r21800994', 'Hotel Central', scene.walk_y(-1590.49, 1952.68), .6)
    F, calle = casa.floor, {0, 2, 3}
    casa.calle = calle
    patio = Polygon(scene.footprints['r21800994'].interiors[0])
    casa.nucleo(GRISV, 13.9, calle, medianera=C('b6bcb6'))
    m_ = casa.edges[1]
    casa.core.face(C('b6bcb6'), m_.at(m_.width, 13.9), m_.at(0, 13.9), m_.at(0, MAN), m_.at(m_.width, MAN))
    w_, s_, e_ = casa.muro(0, 'plaza'), casa.muro(3, 'Avenida Central'), casa.muro(2, 'Calle 4a')
    W, S, E = w_.width, s_.width, e_.width
    oeste = [W*v for v in (.06, .175, .29, .405, .52, .64, .755, .87)]
    sur = [S*(.05+.0565*k) for k in range(17)]
    este = [E*v for v in (.13, .235, .335, .435, .54, .645, .75)]
    eje = oeste[4]
    G0, G1 = eje-2.1, eje+2.1       # gable in the plaza front

    def compone(f, ejes, tipo, cabeza, centro=None, cochera=None, zocalo=.85):
        L, huecos, plan = f.width, [], []
        for i, c in enumerate(ejes):
            s = max(f.bajo(c-.9, c+.9))
            y0 = s+.14
            if c == centro:
                huecos.append(rect(c-1.25, c+1.25, y0, 3.95))
                huecos += [rect(c-.9, c+.9, S1+.04, S1+2.39)]
            else:
                top = cabeza+.2*s
                huecos.append(arco(c-.89, c+.89, y0, top-FLECHA, FLECHA))
                plan.append((i, c, y0, top))
                huecos.append(arco(c-.7, c+.7, S1+.04, S1+2.06, .5, 8))
            huecos += [arco(c+q*.4-.31, c+q*.4+.31, S2+.04, S2+2.29, .31, 6) for q in (-1, 1)]
        if cochera:
            c = cochera
            s = max(f.bajo(c-2.3, c+2.3))
            huecos.append(rect(c-2.3, c+2.3, min(f.bajo(c-2.3, c+2.3))-.12, s+3.65))
            huecos.append(arco(c-.7, c+.7, S1+.04, S1+2.06, .5, 8))
            huecos += [arco(c+q*.4-.31, c+q*.4+.31, S2+.04, S2+2.29, .31, 6) for q in (-1, 1)]
        f.pared(GRISV, rect(0, L, casa.base, 13.2), huecos, 0, .3, lambda b: NIEVE if b[1] > 4 or b[2]-b[0] > 4 else HUESO)
        for i, c, y0, top in plan:
            puerta_hotel(f, c, y0, top, tipo(i))
        for c in list(ejes)+([cochera] if cochera else []):
            ventana_balcon(f, c, c == centro)
            gemela(f, c, S2+.04, c == centro)
        # Plinth, cut at every opening and stepping with the street.
        cortes = [0]+sorted(v for c in ejes for v in ((c-1.25, c+1.25) if c == centro else (c-1.17, c+1.17)))+([cochera-2.3, cochera+2.3] if cochera else [])+[L]
        for a, b in zip(cortes[::2], cortes[1::2]):
            if b-a > .05:
                y = max(f.bajo(a, b))+zocalo
                f.box(AZUL, a, b, casa.base, y, 0, .06)
                f.box(C('8f9ba8'), a, b, y, y+.07, 0, .09, f.near)
        # Small up and down lights between the openings.
        for a, b in zip(ejes, ejes[1:]):
            f.box(C('c9ccc8'), (a+b)/2-.07, (a+b)/2+.07, 3.05, 3.35, 0, .13, f.near)
        for c in ejes:
            if c != centro:
                balcon(f, c, S2, 1.28, False)
            else:
                balcon(f, c, S2, 1.42, False)
        if cochera:
            balcon(f, cochera, S2, 1.28, False)

    compone(w_, oeste, lambda i: 'cristal', 3.66, eje)
    compone(s_, sur, lambda i: 'cristal' if i < 3 else 'verde', 3.6)
    compone(e_, este, lambda i: 'verde' if i < 4 else 'crema', 3.55, None, E*.89, .48)
    for c in sur[3:]:
        balcon(s_, c, S1, 1.34, True)
    for c in este:
        balcon(e_, c, S1, 1.3, True)
    balcon(e_, E*.89, S1, 2.05, True)

    # Wide garage door on Calle 4a.
    f, c = e_, E*.89
    s = max(f.bajo(c-2.3, c+2.3))
    y0, y1 = s+.05, s+3.65
    CR, yb = C('e9ddd0'), min(f.bajo(c-2.3, c+2.3))-.12
    f.quad(CR, c-2.3, c+2.3, yb, y1, -.3)
    f.quad(C('4b4740'), c-.025, c+.025, yb, y1, -.28, f.near)
    # Two leaves: lace along the head, two rows of four panels and two wide ones at the foot.
    tira = [(0, 0), (0, .52), (2.02, .52), (2.02, 0)]
    rizos = volutas(Polygon(tira), 20, .135, .027)
    for a in (c-2.18, c+.16):
        f.relieve(HUECO, [(a+u, y1-.68+v) for u, v in tira], -.3, -.286, f.near, False)
        for pts, ancho in rizos:
            f.cinta(CR, [(a+u, y1-.68+v) for u, v in pts], ancho, -.278)
        for n, lo, hi in ((2, .1, .72), (4, .84, 1.72), (4, 1.84, y1-y0-.8)):
            for k in range(n):
                p, q = a+2.02*k/n+.03, a+2.02*(k+1)/n-.03
                f.quad(C('bfb5a9'), p, q, y0+lo, y0+hi, -.286, f.near)
                f.quad(C('ede2d6'), p+.03, q-.02, y0+lo+.02, y0+hi-.03, -.276, f.near)
    # Concrete apron that follows the sidewalk and runs in under the leaves.
    for k in range(4):
        a, b = c-2.3+1.15*k, c-1.15+1.15*k
        p, q = f.cota(a), f.cota(b)
        f.part.face(CEMENTO, f.at(b, q, .45), f.at(a, p, .45), f.at(a, p+.035, -.3), f.at(b, q+.035, -.3))
        f.part.face(CEMENTO, f.at(b, casa.base, .45), f.at(a, casa.base, .45), f.at(a, p, .45), f.at(b, q, .45))
    for a, s in ((c-2.3, -1), (c+2.3, 1)):
        p = [f.at(a, casa.base, .45), f.at(a, casa.base, 0), f.at(a, f.cota(a)+.02, 0), f.at(a, f.cota(a), .45)]
        f.part.face(CEMENTO, *(p if s < 0 else p[::-1]))
    f.box(HUESO, c-2.62, c+2.62, y1, y1+.26, 0, .1)
    f.box(HUESO, c-2.5, c+2.5, y1+.26, y1+.42, 0, .22)
    for q in (-1, 1):
        u = c+q*2.52
        f.box(HUESO, u-.17, u+.17, y1-.75, y1+.5, 0, .16)
        f.disco(HUESO, u, y1+.55, .2, 0, .21)
        f.box(HUESO, u-.15, u+.15, y0, y1-.75, 0, .08)
        # The block stands a little higher than the plinth it meets, under a cap of its own.
        a, b = (este[-1]+1.17, c-2.3) if q < 0 else (c+2.3, E)
        y = max(y0+.35, max(f.bajo(a, b))+.48+.09)
        f.box(AZUL, u-.2, u+.2, casa.base, y, 0, .14)
        f.box(C('8f9ba8'), u-.22, u+.22, y, y+.05, 0, .165, f.near)
    for f, u in ((e_, E*.89-3.05), (s_, S-2.2)):
        y = f.cota(u)+.75
        f.disco(M('8d8676'), u, y, .15, 0, .05)
        f.near.tube(M('6f6a5c'), [f.at(u, y, .05), f.at(u, y, .3)], .07, 6)
        for q in (-.1, .1):
            f.near.tube(M('6f6a5c'), [f.at(u, y, .22), f.at(u+q, y-.05, .42)], .045, 6)

    # Hotel entrance: dark recess, brown door, blank plaque and two tall brackets.
    f, c = w_, eje
    y0 = max(f.bajo(c-1.2, c+1.2))+.14
    f.quad(C('4a2c22'), c-1.25, c+1.25, y0, 3.95, -.3)
    f.hojas(c-1.1, c+1.1, y0, 3.2, -.3, C('5f3526'), 2, ((.02, .25, 'panel'), (.28, .97, 'vidrio')), .14)
    f.quad(HUECO, c-1.1, c+1.1, 3.3, 3.85, -.285, f.near)
    f.relieve(NIEVE, orla(rect(c-1.25, c+1.25, y0, 3.95), .24), 0, .1)
    f.box(MARMOL, c-1.3, c+1.3, y0-.4, y0, -.3, .3)
    for q in (-1, 1):
        u = c+q*1.72
        f.perfil(NIEVE, u-.2, u+.2, [(0, 4.2), (1.7, 4.2), (1.72, 4.0), (1.45, 3.85), (1.0, 3.72), (.62, 3.35), (.46, 2.8), (.5, 2.5), (.34, 2.3), (0, 2.25)], f.near)
        for p in (1.35, .36):
            x, z, h = f.at(u, 3.98 if p > 1 else 2.55, p)
            f.near.tube(NIEVE, [f.at(u-.24, 3.98 if p > 1 else 2.55, p), f.at(u+.24, 3.98 if p > 1 else 2.55, p)], .17, 7)
    f.placa(C('2c2f31'), c+2.15, c+2.95, 2.3, 3.0)
    f.placa(C('3a3d3f'), c+2.3, c+2.65, 1.45, 1.95)

    # Continuous balcony on the plaza, round the corner and over three bays of the avenue.
    def franja(f, a, b, d):
        return Polygon([f.at(u, 0, e)[:2] for u, e in ((a, -.3), (b, -.3), (b, d), (a, d))])
    D = 1.05
    FINAL = sur[2]+1.75
    esquina = Point(casa.ring[0]).buffer(D, 7)
    planta = union_all([franja(w_, .12, W, D), franja(s_, 0, FINAL, D), franja(w_, eje-2.25, eje+2.25, 1.85), esquina]).buffer(.001)
    planta = max(polygons(planta.difference(casa.shape)), key=lambda g: g.area).simplify(.004)
    for y0, y1, o in ((S1-.28, S1-.16, -.08), (S1-.16, S1, 0)):
        losa(casa.parte(f'Balcón corrido {y1:.2f}'), NIEVE, planta.buffer(o, join_style='mitre').difference(casa.shape) if o else planta, F+y0, F+y1)
    hierro = casa.parte('Reja del balcón corrido', True)
    camino = planta.buffer(-.13, join_style='mitre')
    borde = [p for p in get_parts(LineString(orient(camino, 1).exterior.coords).difference(casa.shape.buffer(.14, join_style='mitre')))]
    borde = line_merge(MultiLineString([p for p in borde if p.length > .01])) if len(borde) > 1 else borde[0]
    borde = max(get_parts(borde), key=lambda g: g.length)
    total = borde.length
    # White pedestals every 1.9 m, and always at the sharp corners of the bowed centre.
    pts = list(borde.coords)
    fijos = [0, total]
    for p, q, r in zip(pts, pts[1:], pts[2:]):
        a, b = axis(p, q), axis(q, r)
        if a[0]*b[0]+a[1]*b[1] < .6:
            fijos.append(borde.project(Point(q)))
    fijos = sorted(fijos)
    paradas = []
    for a, b in zip(fijos, fijos[1:]):
        n = max(1, round((b-a)/1.9))
        paradas += [a+(b-a)*i/n for i in range(n)]
    paradas.append(total)
    for t in paradas:
        p, q = borde.interpolate(max(0, t-.05)).coords[0], borde.interpolate(min(total, t+.05)).coords[0]
        x = borde.interpolate(t).coords[0]
        hierro.bar(NIEVE, x, axis(p, q), .24, .24, F+S1, F+S1+.97)
        hierro.bar(NIEVE, x, axis(p, q), .31, .31, F+S1+.97, F+S1+1.07)
    for a, b in zip(paradas, paradas[1:]):
        g = substring(borde, a+.12, b-.12)
        for p, q in zip(g.coords, g.coords[1:]):
            if dist(p, q) > .06:
                m = Muro(hierro, hierro, p, q, F)
                m.malla(ACERO, 0, m.width, S1, .97, 0)
                m.box(NIEVE, 0, m.width, S1+.95, S1+1.04, -.06, .06, hierro, True)
    for f, ejes in ((w_, oeste), (s_, sur[:3])):
        for c in ejes:
            if f is w_ and c == eje:
                continue
            for q in (-1, 1):
                f.mensula(NIEVE, c+q*.95, .26, S1-.28, .46, .82)
    s_.mensula(NIEVE, .55, .24, S1-.28, .6, .8)
    # Pots on the balcony, as seen from the plaza.
    for k, (f, u, t) in enumerate(((w_, W-3.1, 'p'), (w_, oeste[6]+1.85, 'a'), (w_, oeste[3]+1.5, 'a'), (w_, eje-1.5, 'a'), (w_, eje+1.5, 'a'), (w_, oeste[2]+1.8, 'a'), (w_, oeste[0]+1.0, 'a'), (w_, oeste[7]-.2, 'p'))):
        x, z, _ = f.at(u, 0, .55)
        if t == 'p':
            palma(hierro, x, z, F+S1, .5, 1.15, 13, True, C('3c4143'))
        else:
            arbusto(hierro, x, z, F+S1, .95, .36, 26, C('4a4e50'))
    for f, u in ((w_, W-.35), (s_, .4)):
        y = f.cota(u)+2.75
        f.placa(C('dedbd2'), u-.2, u+.2, y+.21, y+.41)
        f.placa(NEGRO, u-.2, u+.2, y, y+.2)
    x, z, h = s_.at(-.1, S1-.75, .35)
    s_.near.post(NIEVE, (x, z), (x, z), h, h+.3, .1, .12, 7)
    s_.near.post(NEGRO, (x, z), (x, z), h-.2, h, .05, .12, 7)
    for u in (.5, E-.3):
        e_.placa(C('dedbd2'), u-.3, u+.3, e_.cota(u)+2.9, e_.cota(u)+3.2)
    e_.near.tube(M('d7d9d6'), [e_.at(.6, 4.2, 0), e_.at(.6, 4.3, .7)], .03, 4)

    # Cornice on long paired brackets, broken by the plaza gable .....................
    p, q = casa.ring[0], casa.ring[1]
    ring = [p, w_.at(G1, 0)[:2], w_.at(G0, 0)[:2], *casa.ring[1:]]
    vivas = {0, 2, 4, 5}
    casa.anillo(casa.core, NIEVE, [(0, 12.95), (.14, 13.02), (.14, 13.12), (1.02, 13.16), (1.02, 13.34), (1.14, 13.46), (1.22, 13.66), (1.22, 13.8), (.28, 13.94)], vivas, ring)
    for f, ejes in ((w_, [u for u in [oeste[0]-1.2]+[(a+b)/2 for a, b in zip(oeste, oeste[1:])]+[W-1.9] if not G0-.3 < u < G1+.3]),
                    (s_, [1.4]+[(a+b)/2 for a, b in zip(sur, sur[1:])]+[S-1.4]), (e_, [1.6]+[(a+b)/2 for a, b in zip(este+[E*.89], este[1:]+[E*.89])]+[E-.8])):
        for c in ejes:
            for o in (-.19, .19):
                f.perfil(NIEVE, c+o-.12, c+o+.12, [(.0, 13.14), (.86, 13.14), (.84, 12.98), (.2, 12.3), (.16, 12.16), (0, 12.12)], f.near)
    # Concave mansard and pale cap.
    perfil = [(.28, 13.94), (-.02, 14.7), (-.26, 15.8), (-.42, 17.0), (-.5, MAN)]
    # Both stop at the plaza gable. Two strips close them against the back of its curved arms.
    remate = [(-.5, MAN), (-.18, MAN+.02), (-.14, MAN+.2), (-.3, MAN+.24)]
    casa.anillo(casa.core, MANSARDA, perfil, vivas, ring)
    casa.anillo(casa.core, NIEVE, remate, vivas, ring)
    brazo = [(12.9, 2.1), (14.2, 2.1), (15.3, 1.98), (16.5, 1.8), (17.7, 1.5), (18.5, 1.22), (19.55, 0)]
    def ancho(y):
        """Half width of the gable at a height."""
        for (p, a), (q, b) in zip(brazo, brazo[1:]):
            if y <= q:
                return a+(b-a)*(y-p)/(q-p)
    for color, filas in ((MANSARDA, perfil), (NIEVE, remate)):
        for (o, y), (k, z) in zip(filas, filas[1:]):
            for s in (-1, 1):
                pts = [(eje+s*(ancho(y)-.15), y, o), (eje+s*2.1, y, o), (eje+s*2.1, z, k), (eje+s*(ancho(z)-.15), z, k)]
                casa.core.face(color, *[w_.at(*p) for p in (pts if s < 0 else pts[::-1])])
    todos = {0, 1, 2, 3}
    casa.anillo(casa.core, CAPOTA, [(-.3, MAN+.24), (-5.2, 20.55)], todos, tapas=False, uv=True)
    f = casa.edges[1]
    casa.core.face(C('b6bcb6'), f.at(f.width, MAN, -.0), f.at(0, MAN, -.0), f.at(0, MAN+.24, -.3), f.at(f.width, MAN+.24, -.3))
    tope = Polygon([p for p, _ in casa.lados([-5.2]*4)])
    tapa(casa.core, C('9c9a92'), tope.difference(patio), F+20.5)
    chapa = casa.parte('Juntas de la mansarda', True)
    for f in (w_, s_, e_):
        ventanas = {w_: [c for c in oeste if c != eje], s_: sur, e_: este+[E*.89]}
        n = round(f.width/.56)
        for i in range(1, n):
            u = f.width*i/n
            for (o, y), (k, z) in zip(perfil, perfil[1:]):
                if f is w_ and abs(u-eje) < ancho(y)+.05 or 14.6 < y < 16 and any(abs(u-c) < .9 for c in ventanas[f]):
                    continue    # behind the gable or a dormer
                # Raised standing seam with two flanks.
                for q, c in ((-1, shade(JUNTA[1], .8)), (1, JUNTA[1])):
                    pts = [f.at(u+q*.03, y, o+.002), f.at(u, y, o+.05), f.at(u, z, k+.05), f.at(u+q*.03, z, k+.002)]
                    chapa.face(C(c), *(pts if q < 0 else pts[::-1]))
            if i % 2 and 4.9*1.05 < u < f.width-4.9*1.05:
                chapa.face(M('8fa566'), f.at(u+.025, MAN+.27, -.3), f.at(u-.025, MAN+.27, -.3), f.at(u-.025, 20.58, -5.2), f.at(u+.025, 20.58, -5.2))
    casa.anillo(chapa, M('6d8650'), [(-5.1, 20.52), (-5.2, 20.68), (-5.3, 20.52)], todos, tapas=False)
    for nombre, i, ejes in (('plaza', 0, [c for c in oeste if c != eje]), ('avenida', 3, sur), ('calle 4a', 2, este+[E*.89])):
        g = casa.muro(i, 'mansardas '+nombre, fondo=False)
        for c in ejes:
            buhardilla(g, c)

    # Bell gable over the entrance.
    g = casa.muro(0, 'frontón', fondo=False)
    lado = [(a, y) for y, a in brazo[:-1]]
    fuera = Polygon([(eje-a, y) for a, y in lado]+[(eje, 19.55)]+[(eje+a, y) for a, y in reversed(lado)])
    dentro = fuera.buffer(-.34, join_style='mitre').union(box(eje-1.76, 13.2, eje+1.76, 14)).intersection(box(eje-1.76, 13.2, eje+1.76, 20))
    y0 = 14.05
    huecos = [arco(eje+q*.4-.31, eje+q*.4+.31, y0, y0+2.3, .31, 6) for q in (-1, 1)]
    cara = Polygon(dentro.exterior, huecos)
    g.relieve(GRISV, cara, -.25, 0)
    gemela(g, eje, y0, False, 2.3)
    g.relieve(NIEVE, fuera.difference(dentro), -1.3, .32)
    g.perfil(NIEVE, eje-1.22, eje+1.22, [(0, y0), (.72, y0), (.72, y0-.1), (.64, y0-.24), (0, y0-.24)])
    for q in (-1, 1):
        g.taco(NIEVE, eje+q*.8, .24, y0-.24, .4, .5)
    g.malla(ACERO, eje-1.14, eje+1.14, y0, .95, .64)
    for q in (-1.14, 1.12):
        g.barras(ACERO, eje+q-.01, eje+q+.02, y0, .95, .64, .1, d0=0)
    # Small roof behind the gable.
    for q in (-1, 1):
        a, b = g.at(eje, 19.4, -.1), g.at(eje, 19.4, -2.9)
        c, e = g.at(eje+q*1.16, 18.45, -.1), g.at(eje+q*1.16, 18.45, -1.4)
        g.part.face(CAPOTA, *((a, b, e, c) if q > 0 else (c, e, b, a)))

    # North party wall, not seen: render joints, two downpipes and rain marks under the eave.
    NORTE = C('b6bcb6')
    g = Muro(casa.near, casa.near, casa.ring[1], casa.ring[2], F)
    for y in (8.5, 13.9):
        g.quad(C('a3aaa4'), .1, g.width-.1, y, y+.035, .006)
    for i in range(1, 7):
        g.quad(C('a3aaa4'), g.width*i/7, g.width*i/7+.03, 4.5, MAN, .006)
    for u in (g.width*.18, g.width*.61):
        g.near.tube(M('c4c8c3'), [g.at(u, 5, .07), g.at(u, MAN-.1, .07)], .055, 6)
        g.box(M('b2b7b2'), u-.14, u+.14, MAN-.32, MAN-.05, .01, .2)
    for a, b in ((.05, .2), (.3, .5), (.56, .72), (.84, .97)):
        g.chorreo(NORTE, g.width*a, g.width*b, MAN-.02, 15, 2.4)
        g.chorreo(NORTE, g.width*a, g.width*b, 13.88, 7, 1.3)

    # Patio, not seen: white galleries round it, as in the restored houses nearby.
    lados = list(orient(patio, -1).exterior.coords)
    obra, fina = casa.parte('Patio'), casa.parte('Detalle del patio', True)
    tapa(casa.core, C('b9b1a2'), patio, F+.1)
    for p, q in zip(lados, lados[1:]):
        m = Muro(casa.core, fina, p, q, F)
        m.quad(C('dfe1da'), 0, m.width, 0, 20.5)
        n = max(2, round(m.width/2.6))
        for y in (S1, S2, 12.9):
            m.part = obra
            m.box(NIEVE, 0, m.width, y-.2, y, 0, 1.0)
            m.barras(ACERO, .9, m.width-.9, y, .95, .95, .32)
        for i in range(n):
            c = m.width*(i+.5)/n
            for y in (.15, S1+.05, S2+.05, 12.95):
                m.poly(C('cfd6cf'), arco(c-.55, c+.55, y, y+2.0, .4, 6), .02, fina)
                m.quad(CRISTAL, c-.42, c-.05, y+.8, y+1.95, .03, fina)
                m.quad(CRISTAL, c+.05, c+.42, y+.8, y+1.95, .03, fina)
    for u, d in ((20, -11), (24, -11), (28, -11.5), (20, -18), (24, -18), (36, -9), (12, -15)):
        equipo(casa.near, *s_.at(u, 0, d)[:2], F+20.5, s_.a, 1.8, 1.1, 1.1)
    azotea = casa.parte('Azotea')
    losa(azotea, C('b6bcb6'), patio.buffer(.3, join_style='mitre').difference(patio), F+20.45, F+21.3)
    azotea.bar(C('c6cac3'), s_.at(31, 0, -16)[:2], s_.a, 5.2, 3.6, F+20.45, F+23.0)
    azotea.bar(C('8b8f8a'), s_.at(31, 0, -16)[:2], s_.a, 5.6, 4.0, F+23.0, F+23.15)
    for u in (14, 16):
        tanque(casa.near, *s_.at(u, 0, -21)[:2], F+20.5, .7, 1.4)


# 4. Casa Lefevre ---------------------------------------------------------------------
def lefevre():
    casa = Casa('r18453898', 'Casa Lefevre', scene.walk_y(-1587.43, 1921.91)+.02, .5)
    F, CAL, GP, NG = casa.floor, C('f1efe9'), C('c9cad0'), M('1e2526')
    patio = Polygon(scene.footprints['r18453898'].interiors[0])
    y2, y3, ALTO, FONDOP = 4.45, 8.5, 12.25, 10.2
    casa.nucleo(CAL, 11.2, {0}, medianera=C('e4dfd2'))
    f = casa.muro(0, 'plaza')
    W = f.width
    ejes = [W*v for v in (.17, .5, .835)]
    p0 = max(f.bajo(0, W))+.1
    # Four different openings on the ground floor.
    a1, b1 = W*.15-.68, W*.15+.68
    v0, v1 = W*.42-1.12, W*.42+1.12
    d0, d1 = W*.635-.62, W*.635+.62
    t0, t1 = W*.865-1.28, W*.865+1.28
    huecos = [arco(a1, b1, p0, 2.72, .68), rect(v0, v1, .98, 3.5), rect(d0, d1, p0, 3.42), rect(t0, t1, .5, 3.1)]
    huecos += [arco(c-.68, c+.68, y+.03, y+t, .68) for y, t in ((y2, 2.0), (y3, 1.85)) for c in ejes]
    f.pared(CAL, rect(0, W, casa.base, ALTO), huecos, 0, .32)
    # Arched house door.
    f.poly(V('2a3336'), arco(a1, b1, p0, 2.72, .68), -.32)
    f.abanico(NG, a1, b1, 2.72, .68, -.3, 5, .28)
    f.box(NG, a1, b1, 2.66, 2.78, -.32, -.24, f.near)
    f.hojas(a1, b1, p0, 2.66, -.325, NG, 2, ((.02, .24, 'panel'), (.27, .98, 'vidrio', 4)), .09)
    for u in (a1, (a1+b1)/2-.04, b1-.07):
        f.box(NG, u, u+.07, p0, 2.66, -.32, -.27, f.near)
    f.relieve(GP, orla(arco(a1, b1, p0, 2.72, .68), .2), 0, .07)
    for s in (a1-.1, b1+.1):
        f.box(GP, s-.14, s+.14, 2.62, 2.74, 0, .12, f.near)
    f.box(M('c9ccca'), (a1+b1)/2+.05, (a1+b1)/2+.08, 1.1, 1.6, -.26, -.2, f.near)
    # Shop window in a black steel grid over a panelled sill.
    f.quad(V('26393c'), v0, v1, .98, 3.5, -.3)
    for i in range(5):
        u = v0+(v1-v0-.05)*i/4
        f.box(NG, u, u+.05, .98, 3.5, -.3, -.24, f.near)
    for i in range(5):
        y = .98+(3.5-.98-.05)*i/4
        f.box(NG, v0, v1, y, y+.05, -.3, -.245, f.near)
    f.box(CAL, v0-.16, v1+.16, .84, .98, -.3, .16)
    for i in range(2):
        u = v0+.06+i*1.1
        f.relieve(CAL, box(u, .2, u+1.02, .78).difference(box(u+.08, .28, u+.94, .7)), 0, .05, f.near)
    f.quad(C('1d2022'), v0+.2, v1-.2, 2.9, 3.35, -.235, f.near)
    # Recessed square door between half-columns.
    f.quad(HUECO, d0, d1, p0, 3.42, -.32)
    f.hojas(d0+.05, d1-.05, p0, 2.75, -.31, NG, 2, ((.02, .98, 'vidrio', 3),), .07)
    f.box(NG, d0, d1, 2.72, 2.84, -.32, -.22, f.near)
    for i in range(1, 4):
        u = d0+(d1-d0)*i/4
        f.box(NG, u-.02, u+.02, 2.84, 3.42, -.32, -.27, f.near)
    for u in ((v1+d0)/2+.02, d1+.24):
        x, z, _ = f.at(u, 0, .02)
        f.box(GP, u-.24, u+.24, casa.base, .55, 0, .28)
        f.near.post(GP, (x, z), (x, z), F+.55, F+3.35, .17, .155, 10, False)
        f.near.post(GP, (x, z), (x, z), F+3.35, F+3.47, .17, .24, 10, False)
        f.box(GP, u-.25, u+.25, 3.47, 3.58, 0, .26, f.near)
    # Wide shop front with a blank sign band, ferns and wicker lamps.
    f.quad(V('24363a'), t0, t1, .5, 3.1, -.3)
    for i in range(4):
        u = t0+(t1-t0-.06)*i/3
        f.box(NG, u, u+.06, .5, 3.1, -.3, -.22, f.near)
    f.box(NG, t0, t1, 2.3, 2.37, -.3, -.23, f.near)
    f.box(NG, t0, t1, 3.02, 3.1, -.3, -.2, f.near)
    f.box(C('ebe8e0'), t0-.1, t1+.1, 3.18, 4.02, 0, .05)
    f.box(CAL, t0-.1, t1+.1, .38, .5, -.3, .12)
    for u in (t0+.12, t1-.35):
        helecho(f.near, *f.at(u+.02, 0, .2)[:2], F+2.95, 1.15)
    for u in (t0+.75, t0+1.35, t0+1.95):
        x, z, _ = f.at(u, 0, .22)
        f.near.post(NG, (x, z), (x, z), F+2.72, F+3.15, .008, .008, 3, False)
        f.near.post(C('b08a5c'), (x, z), (x, z), F+2.45, F+2.72, .2, .09, 8)
    # Plinth, lights and blank plates.
    for a, b in ((0, a1-.2), (b1+.2, v0-.17), (t1+.1, W)):
        f.box(GP, a, b, casa.base, .9, 0, .06)
    f.box(GP, v0-.17, v1+.17, casa.base, .18, 0, .09)
    f.box(GP, t0-.02, t1+.02, casa.base, .38, 0, .06)
    f.placa(C('8f8a7c'), b1+.32, b1+.72, 1.85, 2.2, 0, .02)
    for y in (2.3, 6.9, 10.7):
        for u in ((ejes[0]+ejes[1])/2, (ejes[1]+ejes[2])/2, W-.45):
            f.box(NG, u-.06, u+.06, y+.7, y+.95, 0, .13, f.near)
    f.farol(W-.35, 2.55, 0, 1.0)
    # Upper floors: arched French windows and two continuous balconies.
    for y, t, br in ((y2, 2.0, .78), (y3, 1.85, .6)):
        for c in ejes:
            f.poly(V('5d7077'), arco(c-.68, c+.68, y+.03, y+t, .68), -.3)
            f.abanico(NG, c-.68, c+.68, y+t, .68, -.27, 7, .22)
            f.box(NG, c-.68, c+.68, y+t-.05, y+t+.05, -.3, -.22, f.near)
            for u in (-.68, -.05, .6):
                f.box(NG, c+u, c+u+.08, y+.03, y+t, -.3, -.24, f.near)
            for u in (-.34, .31):
                f.quad(NG, c+u, c+u+.03, y+.55, y+t, -.27, f.near)
            for k in (.55, 1.05, 1.5):
                f.quad(NG, c-.62, c+.62, y+k, y+k+.05, -.265, f.near)
            f.quad(NG, c-.62, c+.62, y+.03, y+.5, -.27, f.near)
        f.perfil(CAL, .03, W-.03, [(0, y), (1.0, y), (1.0, y-.1), (.94, y-.17), (.94, y-.22), (0, y-.22)])
        n = 7
        for i in range(n):
            u = .32+(W-.64)*i/(n-1)
            f.mensula(GP, u, .3, y-.22, br, .84)
            f.box(GP, u-.19, u+.19, y-.28, y-.2, 0, .9, f.near)
        # Iron scrolls: bars, a ring band and paired curls in every panel.
        a, b, e, h = .08, W-.08, .93, 1.0
        f.box(NG, a, b, y+h-.04, y+h, e-.02, e+.02, f.near, True)
        for v in (.05, h-.17):
            f.quad(NG, a, b, y+v, y+v+.025, e, f.near)
        m = 14
        s = (b-a)/m
        for i in range(m+1):
            u = a+s*i
            f.box(NG, u-.014, u+.014, y, y+h, e-.014, e+.014, f.near, True)
            if i < m:
                for q in (.28, .72):
                    o = Point(u+s*q, y+.34).buffer(.15, 2)
                    f.relieve(NG, o.difference(o.buffer(-.026)), e, e+.004, f.near, False)
                    k = 1 if q > .5 else -1
                    for p, r in (((q, .5), (.5, .8)), ((.5, .8), (.5+k*.4, .74)), ((q, .19), (.5, .07))):
                        f.raya(NG, (u+s*p[0], y+p[1]), (u+s*r[0], y+r[1]), .022, e+.002)
                f.raya(NG, (u+s*.25, y+h-.145), (u+s*.25, y+h-.04), .02, e)
                f.raya(NG, (u+s*.75, y+h-.145), (u+s*.75, y+h-.04), .02, e)
        for u in (a, b):
            for v in (.05, h-.17, h-.04):
                f.near.face(NG, f.at(u, y+v, 0), f.at(u, y+v+.03, 0), f.at(u, y+v+.03, e), f.at(u, y+v, e))
            for i in range(6):
                f.near.face(NG, f.at(u, y, e*i/6), f.at(u, y+h, e*i/6), f.at(u, y+h, e*i/6+.02), f.at(u, y, e*i/6+.02))
        for k, c in enumerate(ejes):
            u = c+(.95 if k < 2 else -.2) if y == y2 else c+(.9 if k == 0 else 2)
            if u < W-.3 and (y == y2 or k == 0):
                arbusto(f.near, *f.at(u, 0, .6)[:2], F+y, 1.25 if k == 2 else .85, .4, 34, NG)
    # Roofs: a tile gable to the street, then a lower one along the plot, cut at the patio.
    TEJAV, MADERA = ('Ground', '8d5540', 'teja'), C('33302c')
    def zona(u0, u1, a, b):
        return Polygon([f.at(u, 0, d)[:2] for u, d in ((u0, a), (u1, a), (u1, b), (u0, b))])
    m, sl = FONDOP/2, .42
    prof = lambda x, z: -((x-f.p[0])*f.n[0]+(z-f.p[1])*f.n[1])
    lat = lambda x, z: (x-f.p[0])*f.a[0]+(z-f.p[1])*f.a[1]
    h1 = lambda x, z: F+ALTO+prof(x, z)*sl
    h2 = lambda x, z: F+ALTO+(FONDOP-prof(x, z))*sl
    faldon(casa.core, TEJAV, zona(0, W, 1.25, -m), h1, f.p, f.a, f.n, sl, MADERA)
    faldon(casa.core, TEJAV, zona(0, W, -m, -FONDOP-.3), h2, f.at(0, 0, -FONDOP)[:2], f.a, (-f.n[0], -f.n[1]), sl, MADERA)
    for u in (0, W):
        casa.core.face(C('e4dfd2'), f.at(u, 11.2, 0), f.at(u, 11.2, -FONDOP), f.at(u, ALTO, -FONDOP), f.at(u, ALTO+m*sl, -m), f.at(u, ALTO, 0))
    casa.core.face(C('e4dfd2'), f.at(0, 11.2, -FONDOP), f.at(W, 11.2, -FONDOP), f.at(W, ALTO, -FONDOP), f.at(0, ALTO, -FONDOP))
    alero = casa.parte('Alero', True)
    for i in range(20):
        u = .3+(W-.6)*i/19
        alero.tube(MADERA, [f.at(u, ALTO-.02, .0), f.at(u, ALTO-.02-1.2*sl, 1.2)], .05, 4)
    alero.tube(MADERA, [f.at(.02, ALTO-.1-1.25*sl, 1.32), f.at(W-.02, ALTO-.1-1.25*sl, 1.32)], .07, 6)
    alero.tube(C('7d4a38'), [f.at(.02, ALTO+m*sl+.02, -m), f.at(W-.02, ALTO+m*sl+.02, -m)], .11, 5)
    n = round(W/.26)
    for i in range(n):
        u = (i+.5)*W/n
        alero.tube(('Ground', rng.choice(('8d5540', '7a4636', '9c6248')), 'plain'), [f.at(u, ALTO+.02-1.1*sl, 1.1), f.at(u, ALTO+.02-1.3*sl, 1.3)], .09, 5)
    L = casa.edges[1].width
    resto = zona(0, W, -FONDOP, -L).buffer(0).intersection(casa.shape.buffer(.02)).difference(patio)
    h3 = lambda x, z: F+11.2+lat(x, z)*.3
    h4 = lambda x, z: F+11.2+(W-lat(x, z))*.3
    nn = (-f.a[0], -f.a[1])
    faldon(casa.core, TEJAV, resto.intersection(zona(-1, W/2, -FONDOP, -L-1)), h3, f.p, f.n, nn, .3, MADERA)
    faldon(casa.core, TEJAV, resto.intersection(zona(W/2, W+1, -FONDOP, -L-1)), h4, f.at(W, 0)[:2], f.n, f.a, .3, MADERA)
    tras = casa.muro(2, 'fondo', fondo=False)
    T = tras.width
    tras.part.face(C('e4dfd2'), *[tras.at(u, y, .0) for u, y in ((T, 11.2), (0, 11.2), (T/2, 11.2+T/2*.3))])
    for y in (5.5, 9.0):
        for c in (T*.22, T*.5, T*.78):
            tras.quad(CAL, c-.55, c+.55, y-.1, y+1.5, .03)
            tras.quad(CRISTAL, c-.42, c+.42, y, y+1.36, .04)
            tras.box(NG, c-.02, c+.02, y, y+1.36, .04, .07, tras.near)
    tapa(casa.core, C('a8a296'), patio, F+.05)
    lados = list(orient(patio, -1).exterior.coords)
    fina = casa.parte('Patio', True)
    for p, q in zip(lados, lados[1:]):
        g = Muro(casa.core, fina, p, q, F)
        ya, yb = [(h3 if lat(*v) < W/2 else h4)(*v)-F for v in (p, q)]
        casa.core.face(C('e9e4d8'), (*p, F), (*q, F), (*q, F+yb-.05), (*p, F+ya-.05))
        for y in (.1, y2, y3):
            for c in (g.width*.28, g.width*.72):
                g.quad(C('5c3d28'), c-.5, c+.5, y+.02, y+2.25, .02, fina)
                g.quad(CRISTAL, c-.38, c-.05, y+.9, y+2.1, .03, fina)
                g.quad(CRISTAL, c+.05, c+.38, y+.9, y+2.1, .03, fina)
            if y > 1:
                g.box(CAL, 0, g.width, y-.15, y, 0, .7, fina)
                g.barras(NG, .7, g.width-.7, y, .95, .66, .18)
    Muro(casa.near, casa.near, casa.ring[2], casa.ring[3], F).chorreo(C('e4dfd2'), .4, casa.edges[2].width-.4, 11.15, 12, 1.1)
    for i, u in ((1, 9), (1, 27), (3, 8), (3, 24)):
        g = Muro(casa.near, casa.near, casa.ring[i], casa.ring[(i+1) % 4], F)
        g.chorreo(C('e4dfd2'), u-7, u+7, 11.15, 24, 1.7)


# 5. Casa Góngora ---------------------------------------------------------------------
def gongora():
    casa = Casa('w301269005', 'Casa Góngora', scene.walk_y(-1519.58, 1959.63), .5)
    F, CAL, MOST, VD = casa.floor, C('f0eee6'), C('d4a145'), C('1f4a38')
    MAD, GAL, UMB = C('3e2c23'), C('1f5a50'), C('7d4a3c')
    TJ = ('Ground', '8a5442', 'teja')
    PISO, ALTO, VUELO = 4.75, 8.15, 1.2
    casa.calle = {1, 2}
    casa.nucleo(CAL, ALTO, {1, 2}, medianera=C('e2ddd0'))
    o_, s_ = casa.muro(2, 'Calle 4a'), casa.muro(1, 'Avenida Central')
    W, S = o_.width, s_.width

    def puerta(f, c, w, top):
        a, b, r = c-w/2, c+w/2, w/2
        y0 = max(f.bajo(a, b))+.15
        sp = top-r
        e = -.15
        f.poly(HUECO, arco(a, b, y0, sp, r), e-.01)
        f.quad(VD, a, b, y0, sp, e)
        f.abanico(NEGRO, a, b, sp, r, e+.03, 15, .2)
        o = Point(c, sp).buffer(r*.55, 6).intersection(box(c-3, sp, c+3, sp+3))
        f.relieve(NEGRO, o.difference(o.buffer(-.03)), e+.03, e+.035, f.near, False)
        f.box(VD, a, b, sp-.06, sp+.06, e-.01, e+.07, f.near)
        # Two leaves, each with a pair of long louvred panels over raised ones.
        f.hojas(a, b, y0, sp-.06, e, VD, 4, ((.02, .28, 'panel'), (.31, .98, 'persiana')), .07)
        f.quad(C('0f2a20'), c-.018, c+.018, y0, sp-.06, e+.03, f.near)
        f.disco(M('7d7f7c'), c+.07, y0+1.05, .05, e, e+.06, n=6)
        f.relieve(MOST, orla(arco(a, b, y0, sp, r), .33), 0, .06)
        for s in (-1, 1):
            p, q = sorted((c+s*(r+.0), c+s*(r+.4)))
            f.box(MOST, p, q, sp-.13, sp+.08, 0, .1, f.near)
        f.relieve(MOST, [(c-.1, sp+r+.03), (c-.15, sp+r+.38), (c+.15, sp+r+.38), (c+.1, sp+r+.03)], 0, .11, f.near)
        umbral(f, a, b, y0, e, f is s_)
        return arco(a, b, y0, sp, r)

    def umbral(f, a, b, y0, e, escalon=False):
        """Thin worn slab in two stones on a painted base that reaches the ground, and a lower step where it falls."""
        f.box(MOST, a, b, casa.base, y0-.13, e, .035)
        m = a+(b-a)*rng.uniform(.4, .62)
        for p, q, t, h in ((a-.06, m, UMB, 0), (m, b+.06, C(shade(UMB[1], .93)), .02)):
            f.perfil(t, p, q, [(e, y0), (.06, y0), (.14-h, y0-.012-h), (.155-h, y0-.05), (.15-h, y0-.1), (.13-h, y0-.13), (e, y0-.13)])
        bajo = min(f.bajo(a, b))
        if escalon:
            # Worn stone block on the avenue, right under the red slab and down to the ground.
            f.perfil(C('a89f8e'), a-.03, b+.03, [(0, y0-.118), (.26, y0-.124), (.33, y0-.15), (.35, y0-.2), (.35, casa.base), (0, casa.base)])
        elif y0-bajo > .24:
            f.perfil(C(shade(UMB[1], 1.12)), a+.05, b-.05, [(0, y0-.15), (.38, y0-.155), (.41, y0-.19), (.41, casa.base), (0, casa.base)])

    def arriba(c, w=1.02, h=2.25):
        return rect(c-w/2, c+w/2, PISO+.05, PISO+h)

    def hoja(f, c, w=1.02, h=2.25):
        a, b, y0, y1 = c-w/2, c+w/2, PISO+.05, PISO+h
        f.quad(VD, a, b, y0, y1, -.22)
        f.hojas(a, b, y0, y1, -.22, VD, 2, ((.02, .3, 'panel'), (.33, .98, 'persiana')), .07)
        f.relieve(CAL, orla(rect(a, b, y0, y1), .1), 0, .035)

    bajos = [(W*.13, 1.9, 3.72), (W*.265, 1.85, 3.72), (W*.42, 1.65, 3.6), (W*.69, 1.6, 3.58), (W*.93, 1.45, 3.5)]
    bajos[4] = (min(bajos[4][0], W-1.2), 1.45, 3.5)
    altos = [W*v for v in (.09, .265, .42, .58, .74, .91)]
    # The mustard runs into the reveals of the ground floor. The gallery doors above keep the wall white.
    o_.pared(CAL, rect(0, W, casa.base, PISO), [puerta(o_, *p) for p in bajos], 0, .17, MOST)
    o_.pared(CAL, rect(0, W, PISO, ALTO), [arriba(c) for c in altos], 0, .34, CAL)
    for c in altos:
        hoja(o_, c)
    sur = [(S*.2, 1.75, 3.62), (S*.46, 1.45, 3.45)]
    q0 = max(s_.bajo(S*.77-.5, S*.77+.5))+.15
    cuadro = rect(S*.77-.56, S*.77+.56, q0, q0+2.3)
    altos_s = [S*.2, S*.5, S*.8]
    s_.pared(CAL, rect(0, S, casa.base, PISO), [puerta(s_, *p) for p in sur]+[cuadro], 0, .17, MOST)
    s_.pared(CAL, rect(0, S, PISO, ALTO), [arriba(c) for c in altos_s], 0, .34, CAL)
    for c in altos_s:
        hoja(s_, c)
    c = S*.77
    s_.quad(VD, c-.56, c+.56, q0, q0+2.3, -.15)
    for i in range(1, 7):
        s_.quad(C('143428'), c-.56+i*.16-.008, c-.56+i*.16+.008, q0, q0+2.3, -.14, s_.near)
    for y in (.35, 1.15, 1.95):
        s_.box(VD, c-.52, c+.52, q0+y-.06, q0+y+.06, -.15, -.11, s_.near)
    s_.relieve(MOST, orla(rect(c-.56, c+.56, q0, q0+2.3), .17), 0, .05)
    umbral(s_, c-.56, c+.56, q0, -.15, True)
    # Mustard plinth with a straight top edge.
    for f, ejes, L in ((o_, bajos, W), (s_, sur+[(S*.77, 1.12, 0)], S)):
        xs = [0]+[v for c, w, _ in ejes for v in (c-w/2, c+w/2)]+[L]
        y = max(f.bajo(0, L))+.92
        for a, b in zip(xs[::2], xs[1::2]):
            f.box(MOST, a, b, casa.base, y, 0, .035)
    # Slight wear low on the south wall: two soft patches, one tone from the mustard.
    for u, v, q in ((S*.63, .1, .3), (S*.9, .16, .2)):
        pie = s_.cota(u)
        pts = [(u+q*1.5*rng.uniform(.75, 1.1)*cos(tau*i/11), pie+max(.02, v+q*.55*rng.uniform(.7, 1.1)*sin(tau*i/11))) for i in range(11)]
        s_.poly(C('cd9b43'), pts, .039, s_.near)
    pie = s_.cota(S)
    s_.box(C('dcd9cf'), S-.16, S-.07, pie-.45, ALTO-.3, 0, .1, s_.near)
    s_.box(C('c9c5ba'), S-.18, S-.05, pie+.9, pie+.96, 0, .115, s_.near)

    # Timber gallery round the corner. It stops at both neighbours' walls.
    esquina = casa.ring[2]
    def banda(d0, d1):
        """Plan strip at a distance from the two street walls."""
        q = [casa.lados([0, d, d, 0]) for d in (d0, d1)]
        return union_all([Polygon([q[0][i][0], q[0][i][1], q[1][i][1], q[1][i][0]]).buffer(1e-4) for i in (1, 2)])
    vuelo = casa.parte('Galería')
    losa(vuelo, MAD, banda(0, VUELO), F+PISO-.07, F+PISO)
    fino = casa.parte('Detalle de galería', True)
    filo = casa.lados([0, VUELO, VUELO, 0])
    for i, L in ((1, S), (2, W)):
        f = Muro(vuelo, fino, casa.ring[i], casa.ring[i+1], F)
        ext = Muro(vuelo, fino, *filo[i], F)
        # Joists with rounded ends, and a drain stub at every fourth.
        n = round(L/.6)
        for k in range(n+1):
            u = .06+(L-.12)*k/n
            f.perfil(MAD, u-.06, u+.06, [(0, PISO-.07), (VUELO+.02, PISO-.07), (VUELO+.05, PISO-.14), (VUELO-.03, PISO-.24), (0, PISO-.26)], fino, cubierto=True)
            if k % 4 == 2:
                antes = len(fino.faces)
                fino.tube(C('e9e7e0'), [f.at(u+.25, PISO-.12, VUELO-.25), f.at(u+.25, PISO-.15, VUELO+.16)], .045, 6)
                del fino.faces[antes+6]     # inner end, hidden by the joists
        ext.box(GAL, 0, ext.width, PISO-.12, PISO+.1, -.05, 0, vuelo, True)
        ext.box(GAL, 0, ext.width, PISO+.9, PISO+.97, -.07, 0, fino, True)
        ext.box(GAL, 0, ext.width, PISO+.16, PISO+.21, -.055, -.015, fino, True)
        m = round(ext.width/.125)
        for k in range(m):
            u = ext.width*(k+.5)/m
            p = [(u-.017, -.052), (u+.017, -.052), (u+.017, -.018), (u-.017, -.018)]
            for (a, d), (b, h) in zip(p[-1:]+p, p):        # no ends: both rails hide them
                fino.face(GAL, ext.at(a, PISO+.2, d), ext.at(b, PISO+.2, h), ext.at(b, PISO+.9, h), ext.at(a, PISO+.9, d))
        p = max(2, round(ext.width/2.6))
        for k in range(p+1):
            u = min(ext.width-.1, max(0, ext.width*k/p-.05))
            ext.box(GAL, u, u+.1, PISO, 7.72, -.1, 0, vuelo, True)
            ext.box(GAL, u-.04, u+.14, 7.56, 7.72, -.14, .04, fino, True)
            if i == 2 and 0 < k < p:
                x, z, h = ext.at(u+.35, 7.25, .04)
                fino.post(C('efede6'), (x, z), (x, z), h, h+.34, .075, .075, 7)
        ext.box(GAL, 0, ext.width, 7.64, 7.77, -.1, 0, vuelo, True)
        for u in (0,) if i == 2 else (S-.05,):
            f.barras(GAL, u, u+.03, PISO, .97, VUELO-.04, .1, d0=0)
    # Clay tile roof over house and gallery.
    casa.wall, casa.height = C('e2ddd0'), ALTO
    casa.pitched(TJ, [0, 1, 2], .36, ALTO+.08, VUELO+.42, ('Concrete', '6b3f31'), soffit=MAD)
    for i, L in ((1, S), (2, W)):
        f = Muro(vuelo, fino, casa.ring[i], casa.ring[i+1], F)
        q, sl = VUELO+.42, .36
        n = round(L/.55)
        for k in range(n+1):
            u = .1+(L-.2)*k/n
            antes = len(fino.faces)
            fino.tube(C('4a342a'), [f.at(u, ALTO+.02, 0), f.at(u, ALTO+.02-(q-.05)*sl, q-.05)], .05, 4)
            del fino.faces[antes+4]         # inner end, in the wall
        n = round((L+(q if i else 0))/.24)
        for k in range(n):
            u = (k+.5)*.24-(q if i == 1 else 0)
            if u > L+(q if i == 2 else 0):
                break
            t = rng.uniform(-.03, .05)
            barro = ('Ground', rng.choice(('7a4a3a', '8f5a45', '5d4036', '6b4a3c')), 'plain')
            antes = len(fino.faces)
            fino.tube(barro, [f.at(u, ALTO+.02-(q-.3)*sl, q-.3), f.at(u, ALTO+.12-(q+t)*sl, q+t)], .085, 5)
            del fino.faces[antes+5]         # the upper end lies under the roof
    # Black mould on the old tiles.
    f = Muro(fino, fino, casa.ring[2], casa.ring[3], F)
    for _ in range(46):
        u, d, k = rng.uniform(.6, W-.6), rng.uniform(-3.6, 1.2), rng.uniform(.14, .5)
        y = lambda e: ALTO+.095-e*.36
        barro = ('Ground', rng.choice(('5f3f34', '4e3a32', '99654f')), 'plain')
        if W-u-k*.5 > k*1.5-d:          # past the hip they would hang in the air
            fino.face(barro, f.at(u-k*.5, y(d), d), f.at(u-k*.4, y(d-k*1.5), d-k*1.5), f.at(u+k*.5, y(d-k*1.4), d-k*1.4), f.at(u+k*.4, y(d+.1), d+.1))


museo()
municipal()
hotel()
lefevre()
gongora()
scene.build('Individually composed fronts of Museo del Canal, Palacio Municipal, Hotel Central, Casa Lefevre and Casa Góngora on Plaza Mayor', 190000, 9000, 18)
