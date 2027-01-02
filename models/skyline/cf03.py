# SPDX-License-Identifier: GPL-3.0-or-later
"""San Felipe · Avenida B, Calle 8 Este and the north side of Calle Pedro J. Sosa.

Mapped: the eight outlines, storey counts and the clinic's use come from
OpenStreetMap. Calle Pedro J. Sosa runs .6 to .9 m above Avenida B, so every
street front is levelled on its own stretch of sidewalk and its wall goes down
below the lowest point.
Observed: street fronts are read by eye from open Mapillary captures of 2015,
2020, 2024 and 2026 and from an aerial Commons photo of October 2018. The
newest usable state wins. Heights, depths and colours are estimates.
Inferred: the upper openings of the white building on Avenida B, the walls
behind the shade mesh of the corner house, the lane side and the back of the
orange house with its patch of bare brick, ground-floor doors of the light blue and cream fronts, patios
and every roof detail that changed after 2018.
Signs are blank panels. Lamp posts, hydrants and the folded street gate belong
to the floor scene. Eaves and canopies are cut to the mapped street widths,
which are narrower than the real streets.
"""
from math import atan2, ceil, cos, dist, hypot, pi, radians, sin
from pathlib import Path
from random import Random
import sys

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, polygons, shift
from casco_kit import BRICK, DARK, IRON, STONE, WHITE, WOOD, Building, Front, arc, shade

scene = Scene(__file__, 1598)
rng = Random(1598)
azar = Random(8301)
HUECO = ('Glass', '14191a')
NEGRO = ('Metal', '202429')
BLANCO = ('Concrete', 'ecebe5')
BOMBILLO = ('Glass', 'ffe2a0')
HOJAS = ('4d7a33', '6b9440', '3c6230', '5d8a3a')


def C(code):
    return ('Concrete', code)


def G(code, finish):
    return ('Ground', code, finish)


def tono(c, f):
    return (c[0], shade(c[1], f), *c[2:])


def lados(rise):
    """Segments of an arched head. Wall, trim, reveal and leaf all use the same number."""
    return 18 if rise > .5 else 12


def curva(a, b, y, rise, n=None):
    """Arched head from left to right. Low heads are true circle segments, the others ellipses."""
    n, h = n or lados(rise), (b-a)/2
    if rise > .4*h:
        return arc(a, b, y, rise, n)
    r = (h*h+rise*rise)/2/rise
    return [(a+2*h*i/n, y+(r*r-(h*(2*i/n-1))**2)**.5-(r-rise)) for i in range(n+1)]


def reparto(a, b, paso):
    n = max(1, round((b-a)/paso))
    return [a+(b-a)*i/n for i in range(n+1)]


class Cara(Front):
    """Casco front that keeps its openings until the wall is drawn."""
    def listo(self, casa):
        self.casa, self.huecos, self.propio = casa, [], {}
        return self

    def acera(self, u, d=.45):
        x, z, _ = self.at(u, 0, d)
        return scene.walk_y(x, z)-self.floor

    def cara(self, part, color, pts, uv=None):
        keep = [i for i, p in enumerate(pts) if dist(p, pts[i-1]) > 1e-3]
        if len(keep) > 2:
            p = [pts[i] for i in keep]
            a, b = [[q[k]-p[0][k] for k in range(3)] for q in (p[1], p[2])]
            if hypot(a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]) > 1e-5:
                part.face(color, *p, uv=uv and [uv[i] for i in keep])

    # Walls --------------------------------------------------------------
    def abre(self, a, b, y0, sp, rise=0, propio=None):
        """Opening. propio = (depth, colour) overrides the reveal of its wall."""
        self.huecos.append((a, b, y0, sp, rise))
        if propio:
            self.propio[a, b, y0] = propio

    def fill(self, color, u0, u1, y0, spring, rise, d, part=None, n=None):
        pts = [(u1, y0), (u0, y0)]+(curva(u0, u1, spring, rise, n) if rise else [(u0, spring), (u1, spring)])
        pts = [p for i, p in enumerate(pts) if dist(p, pts[i-1]) > 1e-4]
        (part or self.part).face(color, *[self.at(*p, d) for p in pts])

    def fondo(self, color, a, b, y0, sp, rise, d):
        """Dark backing 3 cm wider than an arched opening, so no light shows round the leaf."""
        self.fill(color, a-.03, b+.03, y0-.03, sp, rise+.03, d-.012, self.near, lados(rise))

    def muro(self, color, y0, y1, u0=0, u1=None, hueco=.3, jamba=None, d=0, part=None):
        u1 = self.width if u1 is None else u1
        mios = [h for h in self.huecos if h[0] >= u0-.01 and h[1] <= u1+.01 and h[2] >= y0-.01 and h[3]+h[4] <= y1+.01]
        self.arcade(color, u0, u1, y0, y1, mios, d, hueco, jamba, part)

    def cerca(self, hacer, *args, **kw):
        """Draw a kit detail in the close-up part."""
        lejos, self.part = self.part, self.near
        try:
            return hacer(*args, **kw)
        finally:
            self.part = lejos

    def recess(self, color, a, b, lo, hi, back, d, part=None):
        if (a, b, lo) in self.propio:
            back, color = d-self.propio[a, b, lo][0], self.propio[a, b, lo][1]
        super().recess(color, a, b, lo, hi, back, d, self.near)

    def arcade(self, color, u0, u1, y0, y1, holes, d=0, reveal=.3, jamb=None, part=None, n=12):
        """As in the kit, with the reveals in the close-up part."""
        part, limpio = part or self.part, []
        for a, b, lo, sp, r in holes:
            limpio.append((a, b, lo, sp+r, 0))
            if not r:
                continue
            cabeza, top = curva(a, b, sp, r), sp+r
            fondo, lado = self.propio.get((a, b, lo), (reveal, jamb or color))
            for p, q in zip(cabeza, cabeza[1:]):
                self.cara(part, color, [self.at(u, y, d) for u, y in ((q[0], q[1]), (p[0], p[1]), (p[0], top), (q[0], top))])
                self.near.face(lado, self.at(*p, d), self.at(*q, d), self.at(*q, d-fondo), self.at(*p, d-fondo))
        super().arcade(color, u0, u1, y0, y1, limpio, d, reveal, jamb, part, n)

    def casing(self, color, u0, u1, y0, y1, d=0, w=.16, thick=.05, rise=0, *args, **kw):
        kw.setdefault('n', lados(rise))
        return self.cerca(super().casing, color, u0, u1, y0, y1, d, w, thick, rise, *args, **kw)

    def pilaster(self, *args, **kw):
        return self.cerca(super().pilaster, *args, **kw)

    def libres(self, u0, u1, y0, y1, extra=0):
        cortes = sorted((h[0]-extra, h[1]+extra) for h in self.huecos if h[2]-.3 < y1 and h[3]+h[4] > y0+.01)
        u, out = u0, []
        for a, b in cortes+[(u1, u1)]:
            if min(a, u1)-u > .04:
                out.append((u, min(a, u1)))
            u = max(u, b)
        return out

    def zocalo(self, color, y1, extra=0, grueso=.02, y0=None, u0=0, u1=None, part=None):
        for a, b in self.libres(u0, self.width if u1 is None else u1, 0, y1, extra):
            self.box(color, a, b, self.casa.fondo-self.floor if y0 is None else y0, y1, -.01, grueso, part)

    # Openings -----------------------------------------------------------
    def puerta(self, c, w, sp, rise=0, y0=None, hoja=WOOD, estilo='panel', hojas=2, transom=0, hueco=.3, luz=DARK,
               alza=.1, umbral=C('8b877f'), cabeza=None, rayos=0):
        """Door with a threshold that meets the sidewalk, and its head over the spring."""
        a, b, calle = c-w/2, c+w/2, y0 is None
        if calle:
            y0 = max(self.acera(a), self.acera(b))+alza
        self.abre(a, b, y0, sp, rise)
        self.door(a, b, y0, sp, 0, hueco, hoja, hojas, estilo, transom, luz)
        if rise:
            self.fill(cabeza or luz, a, b, sp, sp, rise, -hueco)
            self.fondo(luz, a, b, y0, sp, rise, -hueco)
            if rayos:
                self.fanlight(a, b, sp, rise, -hueco+.04, NEGRO, rayos)
        if calle and umbral:
            self.grada(a, b, y0, hueco, umbral)
        return a, b, y0

    def abierta(self, c, w, sp, rise=0, hueco=.3, alza=.1, hoja=None, fondo=HUECO, umbral=C('8b877f'), rayos=0, cabeza=None):
        """Open doorway with leaves folded back against the jambs."""
        a, b = c-w/2, c+w/2
        y0 = max(self.acera(a), self.acera(b))+alza
        self.abre(a, b, y0, sp, rise)
        self.quad(fondo, a, b, y0, sp, -hueco)
        if rise:
            self.fill(cabeza or fondo, a, b, sp, sp, rise, -hueco)
            self.fondo(fondo, a, b, y0, sp, rise, -hueco)
        if rayos:
            self.fanlight(a, b, sp, rise, -hueco+.04, NEGRO, rayos)
        if hoja:
            for s in (a+.02, b-.3):
                for k in range(2):
                    self.box(hoja, s+k*.15, s+k*.15+.1, y0+.02, sp-.06, -hueco+.01, -hueco+.05+.05*k, self.near)
                    self.box(tono(hoja, .8), s+k*.15+.02, s+k*.15+.08, y0+.25, sp-.3, -hueco+.05+.05*k, -hueco+.07+.05*k, self.near)
        self.grada(a, b, y0, hueco, umbral)
        return a, b, y0

    def grada(self, a, b, y0, hueco, color):
        lo = min(self.acera(a), self.acera(b))
        self.box(color, a-.05, b+.05, lo-.2, y0, -hueco, .05, self.near)
        if y0-lo > .22:
            self.box(color, a-.1, b+.1, lo-.2, y0-.17, 0, .33, self.near)

    def vano(self, c, w, y0, y1, cols=2, rows=2, perfil=BLANCO, vidrio=DARK, hueco=.2, rise=0, sill=None, bar=.045):
        a, b = c-w/2, c+w/2
        self.abre(a, b, y0, y1, rise)
        self.window(a, b, y0, y1, 0, hueco, vidrio, perfil, cols, rows, bar, sill)
        if rise:
            self.fill(vidrio, a, b, y1, y1, rise, -hueco)
        return a, b

    # Flat and bent members ----------------------------------------------
    def perfil(self, color, u0, u1, pts, part=None, tapas=True):
        """A (d, y) outline extruded from u0 to u1."""
        part = part or self.near
        area = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1]))
        pts = pts[::-1] if area > 0 else pts
        a, b = [self.at(u0, y, d) for d, y in pts], [self.at(u1, y, d) for d, y in pts]
        if tapas and len(pts) < 5:
            self.cara(part, color, a)
            self.cara(part, color, b[::-1])
        elif tapas:
            # Stepped brackets are concave, so their ends are cut into triangles here.
            for tri in get_parts(constrained_delaunay_triangles(Polygon(pts))):
                p, q, r = tri.exterior.coords[:3]
                if (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) > 0:
                    q, r = r, q
                for u, v in ((u0, (p, q, r)), (u1, (r, q, p))):
                    self.cara(part, color, [self.at(u, y, d) for d, y in v])
        for i in range(len(pts)):
            self.cara(part, color, [a[i-1], b[i-1], b[i], a[i]])

    def cinta(self, color, pts, w=.02, d=.02, part=None, cerrar=False):
        """Ribbon through (u, y) points, parallel to the wall."""
        for p, q in zip(pts, pts[1:]+(pts[:1] if cerrar else [])):
            L = dist(p, q)
            if L < .004:
                continue
            n = -(q[1]-p[1])/L*w/2, (q[0]-p[0])/L*w/2
            if w > .06:
                # Wide bands overlap a little so their joints stay closed.
                e = [(b-a)/L*w*.16 for a, b in zip(p, q)]
                p, q = (p[0]-e[0], p[1]-e[1]), (q[0]+e[0], q[1]+e[1])
            (part or self.near).face(color, *[self.at(u, y, d) for u, y in
                                              ((q[0]+n[0], q[1]+n[1]), (q[0]-n[0], q[1]-n[1]), (p[0]-n[0], p[1]-n[1]), (p[0]+n[0], p[1]+n[1]))])

    def fleje(self, color, u, pts, w=.025):
        """Flat iron in the plane across the wall. pts are (d, y)."""
        for p, q in zip(pts, pts[1:]):
            L = dist(p, q)
            if L < .004:
                continue
            n = -(q[1]-p[1])/L*w/2, (q[0]-p[0])/L*w/2
            self.near.face(color, *[self.at(u, y, d) for d, y in ((p[0]-n[0], p[1]-n[1]), (p[0]+n[0], p[1]+n[1]), (q[0]+n[0], q[1]+n[1]), (q[0]-n[0], q[1]-n[1]))])
            self.near.face(color, *[self.at(u+s*.009, y, d) for s, (d, y) in ((-1, p), (1, p), (1, q), (-1, q))])

    def barra(self, color, u, y0, y1, d, w=.02):
        """Three-sided upright."""
        p = [(u-w/2, d+w/2), (u+w/2, d+w/2), (u, d-w/2)]
        for (a, e), (b, f) in zip(p, p[1:]+p[:1]):
            self.near.face(color, self.at(b, y0, f), self.at(a, y0, e), self.at(a, y1, e), self.at(b, y1, f))

    def abanico(self, color, u, d, y, r=1.25, a0=-12, a1=95, n=15, aros=(.62, .8), dentro=.12):
        """Fan of iron spikes that keeps neighbours off the balcony."""
        for i in range(n):
            t = radians(a0+(a1-a0)*i/(n-1))
            self.fleje(color, u, [(d+r*dentro*cos(t), y+r*dentro*sin(t)), (d+r*(1 if i % 2 else .93)*cos(t), y+r*(1 if i % 2 else .93)*sin(t))], .018)
        for k in (dentro, *aros):
            self.fleje(color, u, [(d+r*k*cos(radians(a)), y+r*k*sin(radians(a))) for a in reparto(a0, a1, 14)], .024)

    def disco(self, color, u, y, r, d=0, grueso=.07, n=16, borde=None):
        pts = [(u-r*cos(2*pi*i/n), y+r*sin(2*pi*i/n)) for i in range(n)]
        self.near.face(color, *[self.at(*p, d+grueso) for p in pts[::-1]])
        for p, q in zip(pts, pts[1:]+pts[:1]):
            self.near.face(borde or tono(color, .7), self.at(*p, d), self.at(*q, d), self.at(*q, d+grueso), self.at(*p, d+grueso))
        if borde:
            self.cinta(borde, pts, .035, d+grueso+.006, cerrar=True)

    def domo(self, color, u0, u1, y0, alto, sale, falda=.16, ondas=0, n=12, m=5):
        """Quarter dome of canvas over a door, with its valance."""
        c, r = (u0+u1)/2, (u1-u0)/2
        def p(i, j):
            a, b = pi*i/n, pi/2*j/m
            return self.at(c-r*cos(a), y0+alto*sin(a)*cos(b), .03+sale*sin(a)*sin(b))
        for i in range(n):
            for j in range(m):
                self.cara(self.near, tono(color, (1, .93)[i//2 % 2]), [p(i, j+1), p(i, j), p(i+1, j), p(i+1, j+1)])
            a, b = p(i, m), p(i+1, m)
            hojas = 2 if ondas else 1
            for k in range(hojas):
                q, s = [tuple(v+(w-v)*(k+e)/hojas for v, w in zip(a, b)) for e in (0, 1)]
                low = [(*[a0+(b0-a0)*i/6 for a0, b0 in zip(s[:2], q[:2])], s[2]+(q[2]-s[2])*i/6-falda-ondas*sin(pi*i/6)) for i in range(7)] if ondas else [(s[0], s[1], s[2]-falda), (q[0], q[1], q[2]-falda)]
                self.near.face(tono(color, .86), s, *low, q)

    def chorreo(self, u, y, alto, ancho, color, d=.012):
        """Rain streaks under a sill or a moulding: a few thin runs of uneven length."""
        n = max(2, round(ancho/.13))
        for i in range(n):
            x, w, h = u+(rng.uniform(i, i+1)/n-.5)*ancho, rng.uniform(.03, .085), alto*rng.uniform(.35, 1)
            k = rng.uniform(-.012, .012)
            self.near.face(color, *[self.at(*p, d) for p in (
                (x+w/2, y), (x-w/2, y), (x-w*.42+k, y-h*.5), (x-w*.14, y-h), (x+w*.14, y-h), (x+w*.38+k, y-h*.5))])

    def parche(self, u0, u1, y0, y1, color, d=.014, picos=30, part=None):
        """Soft irregular patch of damp or lost paint, longer than it is high."""
        c, m, f1, f2 = (u0+u1)/2, (y0+y1)/2, rng.uniform(0, 6), rng.uniform(0, 6)
        pts = []
        for i in range(picos):
            t = 2*pi*i/picos
            q = .86+.09*sin(3*t+f1)+.06*sin(7*t+f2)+rng.uniform(-.03, .03)
            s = min(1/max(abs(cos(t)), abs(sin(t)))**.7, 1.22)
            pts.append((c-(u1-u0)/2*cos(t)*q*s, m+(y1-y0)/2*sin(t)*q*s))
        (part or self.near).face(color, *[self.at(*p, d) for p in pts[::-1]])

    def placa(self, color, u0, u1, y0, y1, d=0, borde=None, grueso=.04):
        self.box(borde or tono(color, .6), u0, u1, y0, y1, d, d+grueso, self.near)
        self.quad(color, u0+.04, u1-.04, y0+.04, y1-.04, d+grueso+.008, self.near)

    def farol(self, u, y, d=0, color=NEGRO, luz=('Glass', 'e9dcb4')):
        """Carriage lantern on a curled arm: hexagonal lamp with a pointed cap."""
        self.box(color, u-.035, u+.035, y-.02, y+.26, d, d+.025, self.near)
        self.fleje(color, u, [(d+.02, y+.02), (d+.1, y-.04), (d+.2, y-.02), (d+.24, y+.06)], .022)
        e = d+.24
        anillos = [(y+.06, .05), (y+.09, .07), (y+.34, .105), (y+.35, .135), (y+.47, .03), (y+.53, .005)]
        for k, ((ya, ra), (yb, rb)) in enumerate(zip(anillos, anillos[1:])):
            for i in range(6):
                s, t = pi*i/3, pi*(i+1)/3
                self.cara(self.near, luz if k == 1 else color, [self.at(u+ra*cos(t), ya, e+ra*sin(t)), self.at(u+ra*cos(s), ya, e+ra*sin(s)),
                                                               self.at(u+rb*cos(s), yb, e+rb*sin(s)), self.at(u+rb*cos(t), yb, e+rb*sin(t))][::-1])
        for i in range(6):
            s = pi*i/3
            a, b = [(u+r*cos(s), yy, e+r*sin(s)) for yy, r in ((y+.09, .074), (y+.34, .109))]
            self.near.tube(color, [self.at(*a), self.at(*b)], .008, 3)

    def foco(self, u, y, d=0, color=NEGRO):
        self.box(color, u-.06, u+.06, y-.16, y+.16, d, d+.1, self.near)

    def cable(self, pts, r=.012, color=NEGRO, caida=.12):
        """Thin sagging cable through (u, y, d) points."""
        for p, q in zip(pts, pts[1:]):
            path = [self.at(*[a+(b-a)*t-(4*caida*t*(1-t) if k == 1 else 0) for k, (a, b) in enumerate(zip(p, q))]) for t in [i/9 for i in range(10)]]
            self.near.tube(color, path, r, 3)

    def chapa(self, color, u0, u1, y_pared, y_borde, sale, bajo, rizo=.2):
        """Thin ribbed canopy whose underside stays light."""
        self.leanto(color, u0, u1, y_pared, y_borde, 0, sale, .02)
        self.near.face(bajo, self.at(u0, y_borde-.026, sale), self.at(u1, y_borde-.026, sale), self.at(u1, y_pared-.026, .01), self.at(u0, y_pared-.026, .01))
        for u in reparto(u0+.05, u1-.05, rizo):
            self.near.face(tono(bajo, .8), self.at(u-.012, y_borde-.032, sale), self.at(u+.012, y_borde-.032, sale), self.at(u+.012, y_pared-.032, .01), self.at(u-.012, y_pared-.032, .01))

    def humedad(self, pared, u0, u1, alto, d, tonos=9, fin=.8):
        """Rising damp that fades out in many close tones, down to the sidewalk."""
        us, f = reparto(u0, u1, .12), azar.uniform(0, 6)
        def borde(u, k):
            s = 1-k/tonos
            return self.acera(u)+alto*(s**1.3*(.86+.1*sin(3.1*u+f)+.05*sin(8.3*u+2*f)))
        for k in range(tonos):
            color = tono(pared, 1-(1-fin)*((k+1)/tonos)**1.2)
            for a, b in zip(us, us[1:]):
                lo = [borde(u, k+1) if k < tonos-1 else self.acera(u)-.3 for u in (a, b)]
                self.near.face(color, self.at(b, lo[1], d+.006), self.at(a, lo[0], d+.006), self.at(a, borde(a, k), d+.006), self.at(b, borde(b, k), d+.006))

    def zapata(self, color, u, r=.05, d=.07):
        """Shoe that turns a drainpipe away from the wall at the ground. Returns its top."""
        x, z, _ = self.at(u, 0, .3)
        y = scene.ground(x, z)-self.floor+.1
        self.near.tube(color, [self.at(u, y+.3, d), self.at(u, y+.16, d+.015), self.at(u, y+.06, d+.09), self.at(u, y+.02, d+.24)], r*1.12, 8)
        self.box(C('8d8a82'), u-.22, u+.22, y-.3, y-.06, 0, .5, self.near)
        return y+.25

    def hiladas(self, u0, u1, y0, y1, color, mortero, d, tope=None, rota=.0, paso=(.27, .08)):
        """Level brick courses. tope(u) cuts the top, rota makes the left end uneven."""
        largo, alto = paso
        for r in range(int((y1-y0)/alto)):
            y, u = y0+r*alto, u0-(largo/2 if r % 2 else 0)
            izq = u0+azar.uniform(0, rota)
            while u < u1:
                a, b = max(izq, u+.007), min(u1, u+largo-.007)
                if b-a > .04 and (tope is None or y+alto < min(tope(a), tope(b))):
                    self.quad(tono(color, azar.uniform(.8, 1.16)), a, b, y+.007, y+alto-.007, d, self.near)
                u += largo

    def desconchado(self, u0, u1, y0, y1, color, mortero, pared, fondo=.028, paso=(.27, .08)):
        """Lost plaster set into a wall: level brick courses behind a broken plaster edge.

        Call before the wall is drawn, because it cuts its own opening.
        """
        self.abre(u0, u1, y0, y1, 0, (fondo, mortero))
        self.quad(mortero, u0, u1, y0, y1, -fondo)
        n, borde = round((y1-y0)/paso[1]), []
        for i in range(30):
            a, r = 2*pi*i/30, .8+.1*sin(3*i+1)+azar.uniform(-.1, .1)
            k = min(1.25, 1/max(abs(cos(a)), abs(sin(a)))**.8)
            borde.append(((u0+u1)/2+(u1-u0)/2*min(.98, r*k)*cos(a), (y0+y1)/2+(y1-y0)/2*min(.98, r*k)*sin(a)))
        mancha = Polygon(borde).buffer(0)
        for poly in polygons(Polygon([(u0, y0), (u1, y0), (u1, y1), (u0, y1)]).difference(mancha)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                if (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) > 0:
                    q, r = r, q
                self.cara(self.near, pared, [self.at(*v) for v in (p, q, r)])
        for poly in polygons(mancha):
            e = list(poly.exterior.coords)
            for p, q in zip(e, e[1:]):
                self.cara(self.near, tono(pared, .9), [self.at(*p), self.at(*q), self.at(*q, -fondo), self.at(*p, -fondo)])
        self.hiladas(u0, u1, y0, y1, color, mortero, -fondo+.008, paso=(paso[0], (y1-y0)/n))

    def bajante(self, color, u, y0, y1, r=.05, d=.07, abrazaderas=2.2):
        a, b = self.at(u, y0, d), self.at(u, y1, d)
        self.near.post(color, a[:2], b[:2], a[2], b[2], r, r, 6, False)
        for y in reparto(y0+.5, y1-.3, abrazaderas):
            self.box(tono(color, .88), u-r-.015, u+r+.015, y, y+.05, 0, d+r+.012, self.near)

    def maceta(self, u, y, d, r=.15, alto=.26, copa=.5, hojas=12, color=C('9a5638')):
        for w, a, b in ((r*.8, 0, alto*.8), (r, alto*.8, alto)):
            self.box(color, u-w, u+w, y+a, y+b, d-w, d+w, self.near, True)
        self.mata(u, y+alto, d, copa, hojas)

    def mata(self, u, y, d, copa, hojas, cae=0):
        """Loose bunch of leaves around a stem point."""
        for _ in range(hojas):
            t, e, L, w = rng.uniform(0, 2*pi), rng.uniform(.1, 1.2)-cae, copa*rng.uniform(.5, 1), copa*rng.uniform(.09, .17)
            tip = (u+L*cos(t)*cos(e), y+L*sin(e), d+L*sin(t)*cos(e)*.7)
            mid = (u+L*.55*cos(t)*cos(e), y+L*.6*sin(e)+.04, d+L*.55*sin(t)*cos(e)*.7)
            s = (-sin(t)*w, cos(t)*w*.7)
            self.near.face(G(rng.choice(HOJAS), 'plain'), self.at(u, y, d), self.at(mid[0]-s[0], mid[1], mid[2]-s[1]), self.at(*tip), self.at(mid[0]+s[0], mid[1], mid[2]+s[1]))

    def bocatejas(self, color, u0, u1, y, d, k, paso=.24, largo=.5):
        """Barrel tile ends along an eave. k is the roof slope, (y, d) the top of the edge."""
        for u in reparto(u0+paso/2, u1-paso/2, paso):
            c, r = tono(color, rng.choice((.86, .95, 1.04, 1.12))), paso*.36
            pts = [(u-r, 0), (u-r*.55, r*.8), (u+r*.55, r*.8), (u+r, 0)]
            e = [self.at(a, y+b+.005, d+.05) for a, b in pts]
            w = [self.at(a, y+b+.005+k*largo, d+.05-largo) for a, b in pts]
            for i in range(3):
                self.near.face(c, e[i+1], e[i], w[i], w[i+1])
            self.near.face(tono(color, .5), *e)

    def canes(self, color, u0, u1, y, d0, d1, k, paso=.6, w=.07, h=.12):
        """Rafters under an eave. y is their top at d1, k the slope."""
        for u in reparto(u0, u1-w, paso):
            top = y+k*(d1-d0)
            self.perfil(color, u, u+w, [(d0, top), (d1, y), (d1, y-h*.6), (d1-.12, y-h), (d0, top-h)])

    # Terrain of walls above roofs ---------------------------------------
    def remate(self, color, y0, alto, us=None, d=0, part=None, baja=.03):
        """Wall from y0 up to a roof. alto is a function of (x, z)."""
        us = us or reparto(0, self.width, 1.5)
        for a, b in zip(us, us[1:]):
            ya, yb = [alto(*self.at(u, 0, min(d, -.01))[:2])-self.floor-baja for u in (a, b)]
            self.cara(part or self.part, color, [self.at(b, y0, d), self.at(a, y0, d), self.at(a, max(ya, y0), d), self.at(b, max(yb, y0), d)])


class Curva(Cara):
    """Front bent along a plan line, for railings and mouldings that turn a corner."""
    def __init__(self, casa, pts, floor, part=None, near=None):
        self.casa, self.floor, self.huecos = casa, floor, []
        self.near, self.part = near or casa.near, part or near or casa.near
        self.pts, self.cortes = pts, [0]
        for p, q in zip(pts, pts[1:]):
            self.cortes.append(self.cortes[-1]+dist(p, q))
        self.width = self.cortes[-1]
        ejes = [axis(p, q) for p, q in zip(pts, pts[1:])]
        # Mitred direction at each vertex.
        self.normales = []
        for i in range(len(pts)):
            a, b = ejes[max(0, i-1)], ejes[min(i, len(ejes)-1)]
            n = (-(a[1]+b[1]), a[0]+b[0])
            s = n[0]*-b[1]+n[1]*b[0]
            self.normales.append((n[0]/s, n[1]/s))

    def at(self, u, y, d=0):
        k = 0
        while k < len(self.pts)-2 and u > self.cortes[k+1]:
            k += 1
        t = (u-self.cortes[k])/(self.cortes[k+1]-self.cortes[k])
        p, q, m, n = self.pts[k], self.pts[k+1], self.normales[k], self.normales[k+1]
        return (p[0]+(q[0]-p[0])*t+(m[0]+(n[0]-m[0])*t)*d, p[1]+(q[1]-p[1])*t+(m[1]+(n[1]-m[1])*t)*d, self.floor+y)

    def tramos(self, u0, u1):
        stops = [u0]+[c for c in self.cortes if u0+.004 < c < u1-.004]+[u1]
        return list(zip(stops, stops[1:]))

    def box(self, color, u0, u1, y0, y1, d0, d1, part=None, back=False):
        for a, b in self.tramos(u0, u1):
            super().box(color, a, b, y0, y1, d0, d1, part, back)

    def perfil(self, color, u0, u1, pts, part=None, tapas=True):
        t = self.tramos(u0, u1)
        for i, (a, b) in enumerate(t):
            super().perfil(color, a, b, pts, part, tapas and i in (0, len(t)-1))


class Casa(Building):
    """Mapped outline. Each street front has its own floor level."""
    def __init__(self, ref, name, pared, nivel):
        super().__init__(scene, ref, name, [1], pared)
        ring = list(self.shape.exterior.coords)[:-1]
        self.fondo = min(scene.walk_y(*p) for p in ring)-.8
        for f in self.edges:
            f.__class__ = Cara
            f.listo(self)
        self.floor = self.edges[nivel].floor = self.medio(nivel)
        for f in self.edges:
            f.floor = self.floor
        self.base = self.fondo-self.floor

    def medio(self, i):
        f = self.edges[i]
        x, z, _ = f.at(f.width/2, 0, .45)
        return scene.walk_y(x, z)

    def calle(self, i, nivel=None):
        """Street front levelled on its own sidewalk."""
        f = self.front(i)
        f.floor = self.medio(i) if nivel is None else nivel
        f.base = self.fondo-f.floor
        return f

    def zona(self, f, u0, u1, d0, d1):
        return Polygon([f.at(u, 0, d)[:2] for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])

    def losa(self, color, shape, h, part=None):
        """Flat surface at an absolute height."""
        self._top(color, shape, h, part or self.core)

    def prisma(self, color, shape, lo, hi, part=None, tapa=None, suelo=False):
        """Extruded plan between absolute heights."""
        part = part or self.core
        for poly in polygons(shape):
            poly = orient(poly, 1)
            self._top(tapa or color, poly, hi, part)
            if suelo:
                self._under(color, poly, lo, part)
            for ring in (poly.exterior, *poly.interiors):
                c = list(ring.coords)
                for a, b in zip(c, c[1:]):
                    part.face(color, (*a, lo), (*b, lo), (*b, hi), (*a, hi))

    def cubre(self, shape, planos, part=None, soffit=None, fascia=None, grosor=.1, cuerpo=None, cap=None):
        """Roof made of sloping planes. planos are (front, height over its level, slope, colour).

        Each plane rises inward from the line of its front. The lowest plane
        wins at every point. Returns the height function.
        """
        part, filas = part or self.core, []
        for f, y, k, color in planos:
            x, z, _ = f.at(0, 0)
            filas.append((-k*f.n[0], -k*f.n[1], f.floor+y+k*(x*f.n[0]+z*f.n[1]), f, k, color))
        def alto(x, z):
            return min(a*x+b*z+c for a, b, c, *_ in filas)
        cuerpo = self.shape if cuerpo is None else cuerpo
        zonas = []
        for i, (a, b, c, f, k, color) in enumerate(filas):
            zona = shape
            for j, (p, q, r, *_) in enumerate(filas):
                g = (a-p, b-q)
                s = hypot(*g)
                if j == i or s < 1e-9:
                    continue
                # a·x + c <= p·x + r
                n, h = (g[0]/s, g[1]/s), (r-c)/s
                o, t = (n[0]*h, n[1]*h), (-n[1], n[0])
                # The plane starts near the origin of the map, so the box must be large.
                zona = zona.intersection(Polygon([(o[0]+t[0]*i2*6e3-n[0]*j2*6e3, o[1]+t[1]*i2*6e3-n[1]*j2*6e3) for i2, j2 in ((-1, 0), (1, 0), (1, 1), (-1, 1))]))
            zonas.append(zona)
            fx, fz, _ = f.at(0, 0)
            uv = lambda x, z: ((x-fx)*f.a[0]+(z-fz)*f.a[1], -((x-fx)*f.n[0]+(z-fz)*f.n[1])*hypot(1, k))
            bajo = soffit or C(shade(color[1], .5))
            for poly in polygons(zona):
                poly = orient(poly, 1)
                for forma, arriba in ((poly, True), (poly.difference(cuerpo.buffer(-.06)), False)):
                    for pieza in polygons(forma):
                        for tri in get_parts(constrained_delaunay_triangles(pieza)):
                            p, q, r = tri.exterior.coords[:3]
                            cruz = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                            if abs(cruz) < 2e-3:
                                continue
                            pts = (p, q, r) if (cruz > 0) == arriba else (p, r, q)
                            part.face(color if arriba else bajo, *[(x, z, a*x+b*z+c-(0 if arriba else grosor)) for x, z in pts],
                                      uv=[uv(x, z) for x, z in pts] if arriba else None)
                for ring in (poly.exterior, *poly.interiors):
                    e = list(ring.coords)
                    for p, q in zip(e, e[1:]):
                        if dist(p, q) > .03 and shape.boundary.distance(Point((p[0]+q[0])/2, (p[1]+q[1])/2)) < 1e-4:
                            hp, hq = a*p[0]+b*p[1]+c, a*q[0]+b*q[1]+c
                            part.face(fascia or bajo, (*p, hp-grosor), (*q, hq-grosor), (*q, hq), (*p, hp))
        if cap:
            for i in range(len(zonas)):
                for j in range(i+1, len(zonas)):
                    (p, q, r, *_), (u, v, w, *_) = filas[i], filas[j]
                    g = (p-u, q-v)
                    s = hypot(*g)
                    if s < 1e-9 or zonas[i].is_empty or zonas[j].is_empty:
                        continue
                    o, t = (g[0]*(w-r)/s/s, g[1]*(w-r)/s/s), (-g[1]/s, g[0]/s)
                    linea = LineString([shift(o, t, -6e3), shift(o, t, 6e3)])
                    for l in get_parts(linea.intersection(zonas[i].buffer(.02)).intersection(zonas[j].buffer(.02))):
                        if l.geom_type == 'LineString' and l.length > .5:
                            m, n = l.coords[0], l.coords[-1]
                            self.near.tube(cap, [(*v2, alto(*v2)+.02) for v2 in (m, n)], .11, 6)
        return alto

    def tanque(self, f, u, d, y, r=.55, alto=1.2, color=('Metal', '2c3c48')):
        x, z, h = f.at(u, y, d)
        for s in (-.5, .5):
            self.near.bar(('Metal', '6d7072'), shift((x, z), f.a, 0, s*r), f.a, r*2, .1, h, h+.25)
        self.near.post(color, (x, z), (x, z), h+.25, h+.25+alto*.85, r, r*.97, 12)
        self.near.post(color, (x, z), (x, z), h+.25+alto*.85, h+.25+alto, r*.9, r*.3, 12, False)




# 1. White building between Avenida B and Calle Pedro J. Sosa ------------------
def edificio_blanco():
    b = Casa('w1273934775', 'Edificio blanco', C('e8e7e1'), 5)
    muro, gris, zocalo = C('e8e7e1'), C('5d646c'), C('4d555b')
    techo = 26.46
    n, s = b.calle(5), b.calle(2)
    W, top = n.width, techo-n.floor
    hierro = NEGRO
    # Avenida B, ground floor: three arches, the middle one wider.
    burdeos, hoja = C('6b1a28'), C('e6e6e2')
    datos = [(2.4, 1.85, 'abierta', hoja), (7.0, 2.45, 'puerta', hoja), (11.8, 1.75, 'puerta', burdeos)]
    for c, w, modo, color in datos:
        sube = .93 if w < 2 else 1.1
        sp = 2.72
        if modo == 'abierta':
            a, e, y0 = n.abierta(c, w, sp, sube, .32, .1, color, C('241d18'), cabeza=color)
        else:
            a, e, y0 = n.puerta(c, w, sp, sube, hoja=color, estilo='panel', hojas=4, hueco=.32, cabeza=color)
            m = e-a
            # Two small square panels close the foot of every leaf.
            for k in range(4):
                u = a+.07+(m-.14)*(k+.5)/4
                n.box(tono(color, .82), u-m*.075, u+m*.075, y0+.42, y0+.46, -.28, -.255, n.near)
        n.casing(gris, a, e, n.acera(c)-.25, sp, 0, .21, .05, sube, sill=False)
        n.casing(tono(gris, 1.25), a, e, y0, sp, 0, .05, .075, sube, sill=False)
        n.box(gris, a, e, sp-.02, sp+.12, -.32, -.12)
        for k in range(4):
            r = (e-a)/2
            u0 = c+(k-2)*r*.42+r*.07
            u1 = u0+r*.28
            alto = [sp+sube*.84*max(0, 1-((u-c)/(r*.86))**2)**.5 for u in (u0, u1)]
            n.near.face(HUECO, *[n.at(u, y, -.3) for u, y in ((u1, sp+.2), (u0, sp+.2), (u0, max(alto[0], sp+.24)), (u1, max(alto[1], sp+.24)))])
            for t in (.3, .55, .8):
                y = sp+.2+(min(alto)-sp-.2)*t
                n.box(hierro, u0, u1, y-.01, y+.01, -.298, -.285, n.near)
    a, e = 2.4-.925, 2.4+.925
    for i in range(9):
        n.box(BOMBILLO, a+.06+i*.208-.02, a+.06+i*.208+.02, 2.6, 2.64, -.2, -.16, n.near)
    for i in range(10):
        for u in (a+.05, e-.05):
            n.box(BOMBILLO, u-.02, u+.02, .5+i*.21, .54+i*.21, -.2, -.16, n.near)
    n.zocalo(zocalo, .45, .22)
    # Balconies with a soffit that climbs towards the edge.
    pisos = (5.4, 9.25)
    for y in pisos:
        n.perfil(muro, .1, W-.6, [(0, y-.65), (1.05, y-.35), (1.05, y), (0, y)], n.part)
        n.box(tono(muro, .94), .1, W-.6, y-.05, y+.02, 1.0, 1.1, n.near)
        n.box(gris, .05, W-.55, y-.8, y-.65, 0, .05)
        for u in (1.2, 3.1, 4.4, 6.9, 8.6, 10.2, 12.9):
            u += rng.uniform(-.3, .3)
            n.chorreo(u, y-.04, rng.uniform(.14, .29), rng.uniform(.14, .4), C('b9b7ae'), 1.062)
        # Cast iron: paired uprights, loops and a diamond medallion per bay.
        d, postes = .98, reparto(.16, W-.68, 2.9)
        for u in postes:
            n.box(hierro, u-.045, u+.045, y, y+1.0, d-.045, d+.045, n.near, True)
            for w, lo, hi in ((.075, 1.0, 1.05), (.045, 1.05, 1.1), (.075, 1.1, 1.2), (.03, 1.2, 1.3)):
                n.box(hierro, u-w, u+w, y+lo, y+hi, d-w, d+w, n.near, True)
        n.box(hierro, .1, W-.6, y+.92, y+.97, d-.03, d+.03, n.near, True)
        n.box(hierro, .1, W-.6, y+.08, y+.12, d-.02, d+.02, n.near, True)
        for p, q in zip(postes, postes[1:]):
            m = max(1, round((q-p)/.33))
            for i in range(m):
                c, w = p+(q-p)*(i+.5)/m, (q-p)/m
                for u in (c-w*.27, c+w*.27):
                    n.barra(hierro, u, y+.1, y+.93, d)
                for yy, g in ((y+.16, 1), (y+.86, -1)):
                    n.cinta(hierro, [(c-w*.27*cos(pi*k/4), yy+g*.11*sin(pi*k/4)) for k in range(5)], .022, d+.012)
                n.cinta(hierro, [(c-.085, y+.52), (c, y+.62), (c+.085, y+.52), (c, y+.42)], .035, d+.014, cerrar=True)
        for u in (.13, W-.63):
            n.box(hierro, u-.025, u+.025, y+.92, y+.97, 0, d, n.near, True)
            for e in reparto(.14, d-.16, .16):
                n.barra(hierro, u, y, y+.93, e)
        n.abanico(hierro, W-.6, .72, y+.95, .95, 0, 88, 9, (.55,))
        # Tall French doors behind, as on the plaza side. Not seen in any photo.
        for k, f in enumerate((.10, .30, .50, .70, .88)):
            c = W*f
            a, e, _ = n.puerta(c, 1.15, y+2.35, .28, y+.04, BLANCO, 'louvre', cabeza=DARK, hueco=.22)
            n.casing(tono(gris, 1.5), a, e, y+.04, y+2.35, 0, .15, .05, .28, True, False)
            if k < 4:
                n.foco(W*(f+.1), y+2.0)
    for y0, y1 in ((b.fondo-n.floor, 4.75), (4.75, 9.2), (9.2, top)):
        n.muro(muro, y0, y1, hueco=.32)
    # Ribbed sheet on thin steel arms over the top balcony.
    chapa = G('8e9698', 'zinc')
    n.chapa(chapa, .05, W-.55, 12.42, 12.1, 1.3, C('b3b9ba'))
    for u in reparto(.3, W-.8, 2.2):
        n.fleje(('Metal', '7b8184'), u, [(.02, 11.85), (1.2, 12.06)], .05)
    n.farol(.55, 2.75)
    n.farol(4.1, 2.75)
    n.disco(C('1f2a3c'), 4.55, 2.0, .43, 0, .08, 20, C('c9d0da'))
    n.placa(C('e3e1dc'), 7.85, 9.95, 1.75, 2.45, .06, C('9a9a98'))
    n.placa(C('a92a2a'), 7.85, 9.95, 2.42, 2.95, .06, C('9a9a98'))
    n.placa(C('33363a'), 12.95, 13.3, 1.42, 1.98)
    n.bajante(C('dedcd5'), W-.12, -.1, 9.0)
    n.maceta(5.35, n.acera(5.35), .22, .17, .34, .55, 12, C('3a4046'))
    n.cable([(9.4, 3.9, .03), (13.4, 3.6, .03), (W-.15, 3.75, .05)], .01)
    # Calle Pedro J. Sosa, ground floor: door, shopfront, door, shopfront, door.
    W, top, casing = s.width, techo-s.floor, C('7d8084')
    piso = C('3a3d40')
    for f in (.08, .5, .92):
        c = W*f
        a, e, y0 = s.puerta(c, 1.02, 3.05, 0, None, BLANCO, 'panel', 2, .78, .26, HUECO)
        s.casing(casing, a, e, s.acera(c)-.2, 3.05, 0, .2, .06, 0, sill=False)
        s.grille(a+.05, e-.05, 2.34, 3.0, -.22, .05, NEGRO, .11)
        for u in (a+.3, e-.3):
            s.box(HUECO, u-.05, u+.05, y0+1.1, y0+1.9, -.21, -.2, s.near)
        # Broken-tympanum pediment: a sloping frame with an open centre.
        m, y = .82, 3.3
        s.box(casing, c-m, c+m, y, y+.13, 0, .17)
        for g in (-1, 1):
            s.cinta(casing, [(c+g*(m-.05), y+.19), (c, y+.72)], .15, .15, s.part)
            s.cinta(tono(casing, 1.18), [(c+g*(m+.02), y+.27), (c, y+.83)], .05, .19)
        s.near.face(tono(casing, .55), *[s.at(u, v, .05) for u, v in ((c+.5, y+.13), (c-.5, y+.13), (c, y+.55))])
        s.shape(muro, [(c-m, y+.13), (c, y+.8), (c+m, y+.13)], .03, s.near)
    for f in (.28, .72):
        c = W*f
        a, e = c-1.02, c+1.02
        y0 = max(s.acera(a), s.acera(e))+.1
        s.abre(a, e, y0, 3.05)
        s.window(a, e, y0, 3.05, 0, .24, ('Glass', '262e31'), NEGRO, 4, 4, .05)
        s.box(NEGRO, c-.03, c+.03, y0, 3.05, -.24, -.17, s.near)
        s.grada(a, e, y0, .24, C('8b877f'))
        s.box(tono(muro, .9), a-.1, e+.1, 3.05, 3.17, 0, .05, s.near)
        s.quad(tono(casing, .62), c-.86, c+.86, 3.56, 4.02, .012)
        for i in range(6):
            s.box(casing, c-.86, c+.86, 3.58+i*.075, 3.61+i*.075, .012, .04, s.near)
        s.box(casing, c-.92, c+.92, 4.02, 4.07, 0, .05, s.near)
    for f in (.17, .385, .61, .815):
        s.foco(W*f, 2.25)
    u = W*.845
    s.box(NEGRO, u-.015, u+.015, 3.05, 3.08, 0, .95, s.near, True)
    s.near.post(NEGRO, s.at(u-.06, 0, .55)[:2], s.at(u-.06, 0, .55)[:2], s.floor+2.9, s.floor+3.05, .01, .01, 4)
    for g in (-1, 1):
        pts = [s.at(u+g*.05, 2.62+.33*sin(2*pi*i/16), .58+.33*cos(2*pi*i/16)) for i in range(16)]
        s.near.face(C('26282b'), *pts)
    for i in range(16):
        p, q = [(2.62+.33*sin(2*pi*k/16), .58+.33*cos(2*pi*k/16)) for k in (i, i+1)]
        s.near.face(C('8d9092'), s.at(u-.05, *p), s.at(u+.05, *p), s.at(u+.05, *q), s.at(u-.05, *q))
    s.zocalo(C('c8c7c2'), .3, .22, .03)
    for nivel, y in enumerate((4.8, 8.5)):
        s.box(BLANCO, .02, W-.02, y-.25, y, 0, 1.1)
        s.box(tono(BLANCO, .95), 0, W, y-.06, y+.02, 1.04, 1.15, s.near)
        # White concave scroll brackets.
        for u in reparto(.5, W-.7, 2.7):
            curva = [(0, y-.25), (.95, y-.25), (.95, y-.34)]+[(.95-.85*sin(pi/2*t), y-.34-.42*(1-cos(pi/2*t))-.06*t) for t in (.15, .35, .55, .75, 1)]+[(0, y-.86)]
            s.perfil(tono(BLANCO, .97), u, u+.2, curva)
            s.box(BLANCO, u-.03, u+.23, y-.92, y-.84, 0, .13, s.near)
        d, postes = 1.03, reparto(.1, W-.1, 2.9)
        for u in postes:
            s.box(NEGRO, u-.045, u+.045, y, y+1.05, d-.045, d+.045, s.near, True)
            for w, lo, hi in ((.07, 1.05, 1.09), (.035, 1.09, 1.14), (.075, 1.14, 1.24), (.045, 1.24, 1.3), (.015, 1.3, 1.38)):
                s.box(NEGRO, u-w, u+w, y+lo, y+hi, d-w, d+w, s.near, True)
        for yy in (.1, .3, .86):
            s.box(NEGRO, .05, W-.05, y+yy, y+yy+.035, d-.02, d+.02, s.near, True)
        for p, q in zip(postes, postes[1:]):
            m = round((q-p)/.145)
            for i in range(1, m):
                u = p+(q-p)*i/m
                s.barra(NEGRO, u, y+.1, y+1.0, d, .022)
                s.near.face(NEGRO, *[s.at(x, v, d) for x, v in ((u+.028, y+1.0), (u-.028, y+1.0), (u, y+1.11))])
                if i % 2:
                    s.cinta(NEGRO, [(u+.073-.06*cos(pi*k/3), y+.3-.0+.06*sin(pi*k/3)) for k in range(4)], .018, d+.012)
                    s.cinta(NEGRO, [(u+.073-.06*cos(pi*k/3), y+.86-.08*sin(pi*k/3)) for k in range(4)], .018, d+.012)
        for u in (.07, W-.07):
            s.box(NEGRO, u-.025, u+.025, y+.86, y+.9, 0, d, s.near, True)
            for e in reparto(.15, d-.15, .15):
                s.barra(NEGRO, u, y, y+.98, e)
        s.abanico(NEGRO, W-.03, .3, y+.9, 1.32, -8, 96, 17, (.55, .74, .92))
        s.abanico(NEGRO, .03, .45, y+.9, .95, 0, 92, 11, (.6,))
        for k, f in enumerate((.08, .28, .5, .72, .92)):
            c, gr = W*f, C('8f8d8a')
            abre = nivel == 0 and k == 1
            a, e, _ = s.puerta(c, 1.08, y+2.2, .24, y+.03, HUECO if abre else BLANCO, 'louvre', cabeza=DARK, hueco=.2)
            if abre:
                s.shutters(a, e, y+.1, y+2.15, .05, BLANCO, .9)
            s.casing(gr, a, e, y+.03, y+2.2, 0, .16, .05, .24, True, False)
            if k < 4:
                s.foco(W*(f+.105), y+2.15)
        for u in (2.4, 6.8, 11.9):
            s.chorreo(u+rng.uniform(-.4, .4), y-.02, .2, .3, C('c3c1b8'), 1.112)
    for y0, y1 in ((b.fondo-s.floor, 4.55), (4.55, 8.25), (8.25, top)):
        s.muro(muro, y0, y1, hueco=.24)
    # Translucent grey canopy on light arms, parapet and crest.
    s.chapa(G('9aa3a6', 'zinc'), .02, W-.02, 11.62, 11.28, 1.25, C('b6bcbd'))
    for u in reparto(.3, W-.3, 2.3):
        s.fleje(('Metal', '8a8f92'), u, [(.02, 11.0), (1.2, 11.24)], .04)
    s.cornice(BLANCO, top-.34, steps=((.1, .08), (.12, .16), (.12, .1)))
    c = W/2
    cresta = [(c-1.5, 0), (c-1.25, .12), (c-.8, .16)]+[(c-.62*cos(pi*i/8), .18+.5*sin(pi*i/8)) for i in range(9)]+[(c+.8, .16), (c+1.25, .12), (c+1.5, 0)]
    for d in (.06, -.14):
        s.near.face(BLANCO, *[s.at(u, top+y, d) for u, y in cresta])
    for p, q in zip(cresta, cresta[1:]):
        s.near.face(tono(BLANCO, .9), s.at(p[0], top+p[1], .06), s.at(q[0], top+q[1], .06), s.at(q[0], top+q[1], -.14), s.at(p[0], top+p[1], -.14))
    s.cinta(C('b7b6b0'), [(c-.4*cos(pi*i/8), top+.2+.3*sin(pi*i/8)) for i in range(9)], .05, .07)
    s.maceta(W*.3, 4.8, .7, .16, .3, .6, 14)
    s.maceta(W*.64, 8.5, .7, .16, .3, .55, 14)
    # East wall towards the vacant lot, closed and stained.
    e = b.front(0)
    alto = techo-e.floor
    for u, y in ((4.1, 6.3), (11.2, 10.0)):
        e.vano(u, .7, y, y+.8, 2, 1, C('b9b7b0'), sill=tono(muro, .85))
        e.chorreo(u, y-.1, 1.3, .6, C('c9c7bf'))
    e.muro(muro, b.base, 4.9)
    e.muro(muro, 4.9, alto)
    for u, y, h, w in ((1.4, alto-.1, 2.6, .8), (6.3, alto-.1, 3.4, 1.1), (9.1, alto-.1, 1.7, .5), (13.6, alto-.1, 2.9, .9)):
        e.chorreo(u, y, h, w, C('cfcdc4'))
    e.parche(.3, 4.4, -.6, .8, tono(muro, .965))
    e.parche(7.2, 13.1, -.8, .55, tono(muro, .95))
    e.parche(8.6, 11.4, 3.2, 4.1, tono(muro, .97))
    e.bajante(C('c9c8c2'), 8.0, 0, alto-.2)
    e.band(tono(muro, .9), 4.9, .1, .04)
    for i, h in ((1, techo), (3, techo), (4, techo)):
        f = b.front(i)
        f.quad(muro, 0, f.width, b.base, h-f.floor)
    o = b.edges[4]
    for u, h, w in ((3.0, 2.2, .8), (8.2, 1.5, .6), (14.1, 2.9, 1.0)):
        o.chorreo(u, techo-o.floor-.05, h, w, C('cbc9c0'))
    y = techo-o.floor
    o.parche(.2, 2.2, y-2.0, y-.2, C('b3a58f'), .006)
    o.masonry(.3, 2.1, y-1.85, y-.35, azar, C('96543f'), C('a99c86'), .006)
    # Roof terrace, penthouse, pergola and lean-to, as in the 2018 aerial.
    losa = techo-.95
    b.losa(C('a8a49a'), b.shape, losa)
    dentro = b.shape.buffer(-.2, join_style='mitre')
    b.losa(BLANCO, b.shape.difference(dentro), techo)
    c = list(orient(dentro, 1).exterior.coords)
    for p, q in zip(c, c[1:]):
        b.core.face(muro, (*q, losa), (*p, losa), (*p, techo), (*q, techo))
    y = losa-s.floor
    verde = C('2c5446')
    s.box(BLANCO, 2.6, 9.6, y, y+2.8, -17.5, -9.5, back=True)
    s.box(tono(BLANCO, .93), 2.4, 9.8, y+2.8, y+2.98, -17.7, -9.0, back=True)
    s.box(C('4b4f49'), 5.4, 7.6, y+2.98, y+3.02, -15.6, -13.2, s.near)
    for u0, u1, d0, d1 in ((5.3, 7.7, -13.2, -13.05), (5.3, 7.7, -15.75, -15.6), (5.25, 5.4, -15.75, -13.05), (7.6, 7.75, -15.75, -13.05)):
        s.box(BLANCO, u0, u1, y+2.98, y+3.2, d0, d1, s.near, True)
    s.quad(('Glass', '24453b'), 2.9, 9.3, y+.15, y+2.5, -9.48, s.near)
    for u in reparto(2.9, 9.24, 1.06):
        s.box(verde, u, u+.06, y+.1, y+2.55, -9.48, -9.42, s.near)
    for u in (1.0, 4.3, 7.6):
        for d in (-8.6, -5.4):
            s.box(verde, u, u+.11, y, y+2.35, d, d+.11, s.near, True)
    for d in (-8.6, -5.4):
        s.box(verde, .8, 7.9, y+2.35, y+2.48, d, d+.1, s.near, True)
    for u in reparto(.9, 7.7, .55):
        s.box(verde, u, u+.06, y+2.48, y+2.56, -9.0, -5.0, s.near, True)
    for u, d in ((2.2, -6.6), (5.4, -7.2), (9.6, -4.4)):
        s.near.post(C('7a5a40'), s.at(u, 0, d)[:2], s.at(u, 0, d)[:2], losa, losa+.72, .05, .05, 6)
        s.near.post(C('8c6a4b'), s.at(u, 0, d)[:2], s.at(u, 0, d)[:2], losa+.72, losa+.76, .45, .45, 10)
        for k in (-1, 1):
            s.box(C('4e3b2b'), u+k*.7-.2, u+k*.7+.2, y, y+.45, d-.2, d+.2, s.near, True)
    for u, d in ((.7, -1.0), (2.0, -.8), (4.6, -.9), (8.9, -.8), (11.3, -1.0), (13.7, -1.1), (13.5, -4.0), (11.2, -20.5), (4.0, -22.0), (7.0, -24.5), (2.0, -26.2)):
        s.maceta(u, y, d, .2, .36, .95, 16)
    for u0, u1 in ((11.4, 14.1),):
        s.box(C('d5d3cc'), u0, u1, y, y+2.1, -17.4, -6.6, back=True)
        s.quad(HUECO, u0+.5, u0+1.5, y+.05, y+2.0, -6.58, s.near)
    este = b.edges[0]
    este.leanto(G('a3adb2', 'zinc'), 5.5, 15.4, losa-este.floor+2.75, losa-este.floor+2.3, -.35, -3.7)
    n.box(C('c9c7c0'), 3.0, 6.2, losa-n.floor, losa-n.floor+2.3, -6.4, -3.6, back=True)
    n.leanto(G('8a5648', 'zinc'), 2.8, 6.4, losa-n.floor+2.3, losa-n.floor+2.55, -6.6, -3.3)
    b.near.face(('Glass', '27506a'), *[s.at(u, y+h, d) for u, h, d in ((.3, 1.25, -11.3), (.3, 1.7, -14.2), (2.2, 1.7, -14.2), (2.2, 1.25, -11.3))])
    b.tanque(s, 12.7, -21.5, y)
    b.tanque(s, 11.3, -21.9, y, .5, 1.1, ('Metal', '33383b'))
    s.cooler(10.2, y, -14.2)
    s.cooler(10.2, y, -15.6)


# 2. Narrow grey-white house on Avenida B --------------------------------------
def casa_gris():
    b = Casa('w301268605', 'Casa gris de dos pisos', C('c9c5bf'), 1)
    f = b.calle(1)
    W, bajo, alto, raya, negro = f.width, C('c9c5bf'), C('d9d8d2'), C('6a6c70'), C('26262b')
    for c in (1.55, 5.62):
        a, e, y0 = f.puerta(c, 1.7, 2.5, 0, None, negro, 'glazed', 2, 0, .34, HUECO)
        # Shallow segmental field round the door with a raised outline.
        ins = [(c-1.05, y0), (c-1.05, 2.52)]+[(c-1.05*cos(pi*i/8), 2.52+.34*sin(pi*i/8)) for i in range(1, 8)]+[(c+1.05, 2.52), (c+1.05, y0)]
        f.cinta(raya, ins, .12, .045, f.part)
        f.cinta(tono(raya, 1.3), [(c+(u-c)*.95, y-.05) for u, y in ins], .03, .03)
        f.cinta(tono(raya, .7), [(c+(u-c)*1.05, y+(.05 if y > 2 else 0)) for u, y in ins], .02, .06)
    f.domo(C('202126'), .4, 2.72, 2.55, .95, 1.0, .2)
    for u in (.58, 2.52):
        for i in range(34):
            x, y, r = u+rng.uniform(-.1, .1), .25+i*.07, rng.uniform(.04, .07)
            f.near.face(C(rng.choice(('c8452f', 'd98a2b', 'b8326a', 'd9b33a', '7d2f5e', '4f7a3a'))), *[f.at(x+r*cos(k*pi/2+.4), y+r*sin(k*pi/2+.4), .05+rng.uniform(0, .05)) for k in range(4)])
    f.placa(C('d0508c'), 2.74, 4.5, 1.38, 1.83, 0, C('a53a6c'))
    pts = [(3.6-.33*cos(2*pi*i/14), 2.42+.45*sin(2*pi*i/14)) for i in range(14)]
    f.near.face(C('d5dad8'), *[f.at(*p, .05) for p in pts[::-1]])
    f.cinta(C('8fa6ae'), pts, .04, .055, cerrar=True)
    f.zocalo(C('6d7072'), .35, .33)
    y = 3.98
    f.box(C('d4d2cb'), 0, W, y-.25, y, 0, 1.0)
    f.box(C('dedcd6'), -.0, W, y-.07, y+.02, .96, 1.07)
    f.box(C('c6c4bd'), 0, W, y-.33, y-.25, 0, .9)
    # Heavy corbels with two large steps, chamfered at the foot.
    for u in (.08, 3.72, W-.4):
        f.perfil(C('cfcdc6'), u, u+.32, [(0, y-.33), (.86, y-.33), (.86, y-.58), (.5, y-.58), (.5, y-.76), (.42, y-.84), (0, y-.84)])
    # Slim uprights, S scrolls and a small circled cross between square posts.
    d = .93
    for u in reparto(.08, W-.08, 1.88):
        f.box(negro, u-.06, u+.06, y, y+.95, d-.06, d+.06, f.near, True)
        f.box(negro, u-.085, u+.085, y+.95, y+1.0, d-.085, d+.085, f.near, True)
        f.near.post(negro, f.at(u, 0, d)[:2], f.at(u, 0, d)[:2], f.floor+y+1.0, f.floor+y+1.1, .07, .03, 6)
    f.box(negro, .05, W-.05, y+.84, y+.9, d-.04, d+.04, f.near, True)
    f.box(negro, .05, W-.05, y+.07, y+.1, d-.02, d+.02, f.near, True)
    def voluta(c, e=None, s=1):
        put = (lambda p: f.cinta(negro, p, .018, d+.012)) if e is None else (lambda p: f.fleje(negro, c, [(e+u-c, v) for u, v in p], .018))
        for g, m in ((1, y+.67), (-1, y+.27)):
            put([(c+s*g*.07*cos(t)*(1-i*.05), m+g*.1*sin(t)) for i, t in enumerate([pi*.5-i*.72 for i in range(8)])])
        for v0, v1 in ((.1, .17), (.37, .42), (.52, .57), (.77, .86)):
            put([(c, y+v0), (c, y+v1)])
        put([(c+.05*cos(k*pi/3), y+.47+.05*sin(k*pi/3)) for k in range(7)])
    for u in reparto(.3, W-.3, .36):
        # Scrolls alternate left and right, with a plain upright between two of them.
        voluta(u, s=1 if round(u/.36) % 2 else -1)
        if u < W-.4:
            f.barra(negro, u+.18, y+.1, y+.86, d, .016)
    for u in (.06, W-.06):
        f.box(negro, u-.04, u+.04, y+.84, y+.9, 0, d, f.near, True)
        for e in (.28, .6):
            f.barra(negro, u, y+.05, y+.86, e, .016)
            voluta(u, e)
    for c in (1.55, 5.62):
        a, e, _ = f.puerta(c, 1.25, y+2.5, .3, y+.04, C('3d4043'), 'glazed', 2, 0, .24)
        f.casing(C('bdbcb6'), a, e, y+.04, y+2.5, 0, .2, .06, .3, False, False)
    f.muro(bajo, b.base, y, hueco=.34)
    f.muro(alto, y, 7.7, hueco=.24)
    f.band(C('c4c2bb'), 7.35, .12, .05)
    f.bajante(C('dad8d2'), .07, -.05, 7.2, .045, .06)
    f.chorreo(2.9, y-.4, .7, .3, C('aaa69e'))
    f.chorreo(6.9, y-.4, .9, .35, C('aaa69e'))
    f.chorreo(3.5, 7.3, 1.0, .4, C('c3c1b9'))
    f.cooler(3.2, y+.02, .1)
    # Barrel tile lean-to with a boarded white soffit on struts.
    teja, k = G('9c5f48', 'teja'), .36
    frente = b.zona(f, .02, W-.02, 1.12, -6.0)
    alto_f = b.cubre(frente, [(f, 7.0+1.12*k, k, teja)], soffit=C('dcdad3'), fascia=C('cfcdc5'), cuerpo=b.zona(f, 0, W, 0, -6))
    f.bocatejas(teja, .04, W-.04, 7.0, 1.12, k)
    # Three thick brackets on solid wall: level arm, sloping foot that dies into the wall.
    for u in (.18, 3.52, W-.35):
        f.perfil(C('dad8d1'), u, u+.16, [(0, 6.9), (1.0, 6.9), (1.0, 6.74), (.92, 6.66), (.36, 6.57), (.28, 6.42), (.1, 6.32), (0, 6.32)])
    f.canes(C('d0cec6'), .1, W-.1, 6.9, .03, 1.05, k, .62, .06, .08)
    # Rear: faded sheet, a small patio and a service wing. Inferred from 2018.
    hoja, cumbre = G('a8666a', 'zinc'), 7.0+7.12*k
    alto_r = b.cubre(b.shape.intersection(b.zona(f, -.5, W+.5, -6.0, -13.6)), [(b.edges[3], 7.2, .17, hoja)], cuerpo=b.shape)
    atras = f.part
    for (d0, d1, u0, u1, h0, h1, c) in ((-13.6, -13.6, 0, W, b.base, 8.1, alto),):
        xz = [f.at(u, 0, d0) for u in (u1, u0)]
        m = Cara(b.core, b.near, xz[0][:2], xz[1][:2], f.floor).listo(b)
        m.puerta(m.width*.25, .9, 2.4, 0, .3, C('5c6a66'), 'plank', 1, umbral=None)
        m.puerta(m.width*.72, .9, 6.2, 0, 4.1, C('5c6a66'), 'glazed', 2)
        m.vano(m.width*.28, 1.0, 4.9, 6.1, 2, 2)
        m.muro(alto, b.base, y)
        m.muro(alto, y, 7.5)
        m.remate(alto, 7.5, alto_r)
        m.box(C('c6c4bd'), 2.6, m.width, 4.0, 4.1, 0, .85, back=True)
        m.rail(negro, 2.6, m.width, 4.1, .9, .8, .16)
    b.losa(C('8d8a82'), b.zona(f, .02, W-.02, -13.6, -19.0).intersection(b.shape), f.floor+.3)
    lado = b.zona(f, W*.52, W+.3, -15.9, -19.5).intersection(b.shape)
    b.prisma(C('cfccc4'), lado, f.floor+.3, f.floor+3.1, tapa=C('9a968d'))
    for u, d in ((1.0, -18.0), (2.6, -18.3), (.8, -14.9)):
        f.maceta(u, .3, d, .2, .36, 1.0, 16)
    b.tanque(f, 5.7, -17.4, 3.1, .5, 1.0)
    for i in (0, 2, 3):
        g = b.front(i)
        g.quad(alto, 0, g.width, b.base, 7.2 if i != 3 else 3.2)
    for i, d in ((0, 0), (2, 0)):
        g = b.edges[i]
        ring = reparto(0, g.width, .8)
        # Party walls follow the two roofs and drop along the patio.
        def h(x, z):
            p = -((x-f.p[0])*f.n[0]+(z-f.p[1])*f.n[1])
            return alto_f(x, z) if p < 6 else alto_r(x, z) if p < 13.6 else f.floor+7.2
        g.remate(alto, 7.2, h, ring)
    g = f
    f.near.tube(tono(teja, .8), [f.at(0.05, cumbre+.03, -6.0), f.at(W-.05, cumbre+.03, -6.0)], .1, 6)
    m = b.zona(f, 0, W, -5.98, -6.02)
    b.core.face(alto, f.at(0, 7, -6), f.at(W, 7, -6), f.at(W, cumbre, -6), f.at(0, cumbre, -6))


# 3. Yellow institutional building with a cream plaza front --------------------
def edificio_amarillo():
    b = Casa('w301268918', 'Edificio amarillo', C('e6cf94'), 0)
    amarillo, coral, crema = C('e6cf94'), C('dd8a66'), C('dfc793')
    n, s = b.calle(0), b.calle(3)
    W = n.width
    reja = ('Metal', '2b2a28')
    fondo = b.fondo-n.floor
    # Lower row: blank field on a sloping ledge, tall barred window above.
    FL = .32
    for k, c in enumerate((2.18, 5.75)):
        a, e = c-1.05, c+1.05
        n.abre(a, e, .5, 3.85, FL)
        h = -.14
        n.quad(amarillo, a, e, .5, 2.05, h)
        n.perfil(tono(amarillo, .86), a, e, [(h, .5), (0, .5), (.1, .36), (.1, fondo), (h, fondo)], n.part)
        n.quad(DARK, a, e, 2.05, 3.85, -.3)
        n.fill(HUECO, a, e, 3.85, 3.85, FL, -.3)
        n.box(tono(amarillo, 1.04), a, e, 1.97, 2.05, -.3, -.04)
        marco, m = C('d9d5c6'), (e-a)/3
        for i in range(3):
            p, q = a+i*m, a+(i+1)*m
            if (k, i) == (0, 0):
                n.quad(C('dcc68c'), p+.04, q-.04, 2.1, 3.7, -.27, n.near)
            elif (k, i) == (1, 1):
                n.quad(C('4f4a40'), p+.04, q-.04, 2.1, 3.7, -.27, n.near)
            else:
                n.slats(('Glass', '8b9a98'), p+.05, q-.05, 2.1, 3.7, -.28, .12)
            n.box(marco, p, p+.05, 2.05, 3.78, -.3, -.22, n.near)
            n.box(marco, q-.05, q, 2.05, 3.78, -.3, -.22, n.near)
        for y in (2.05, 3.72):
            n.box(marco, a, e, y, y+.06, -.3, -.21, n.near)
        # Guard of close verticals that stands proud of the wall, with hooks.
        for i in range(19):
            u = a+.03+(e-a-.06)*i/18
            t = (u-c)/1.05
            n.barra(reja, u, 1.9, 3.83+FL*(1-t*t), .07, .018)
        for y in (1.98, 2.55, 3.12, 3.72):
            n.box(reja, a-.02, e+.02, y, y+.03, .05, .075, n.near, True)
        for u in (a+.55, e-.6):
            n.cinta(reja, [(u, 1.9), (u, 1.78), (u+.05, 1.73), (u+.1, 1.77)], .02, .07)
        for y in (2.2, 3.5):
            for u in (a, e):
                n.box(reja, u-.015, u+.015, y, y+.03, -.1, .07, n.near)
        # Coral hood: low segment with square shoulders and a short drop at both sides.
        ins, out = curva(a, e, 3.85, FL, 16), curva(a-.28, e+.28, 4.08, .36, 16)
        ins, out = [(a, 3.5)]+ins+[(e, 3.5)], [(a-.28, 3.5)]+out+[(e+.28, 3.5)]
        for p, q, r, t in zip(ins, ins[1:], out[1:], out):
            n.cara(n.part, coral, [n.at(*v, .09) for v in (q, p, t, r)])
            n.cara(n.near, tono(coral, 1.12), [n.at(*t, 0), n.at(*r, 0), n.at(*r, .09), n.at(*t, .09)])
            n.cara(n.near, tono(coral, .8), [n.at(*q, 0), n.at(*p, 0), n.at(*p, .09), n.at(*q, .09)])
        for u in (a-.28, e):
            n.box(tono(coral, .8), u, u+.28, 3.46, 3.5, 0, .1, n.near)
        n.chorreo(c-.5, 1.96, 1.2, .5, C('d3bd84'), h+.01)
        n.chorreo(c+.6, 1.96, .9, .35, C('cdb67e'), h+.01)
    n.muro(amarillo, fondo, 5.0, hueco=.3)
    # Piers stand proud; bare render shows at their foot.
    for u0, u1 in ((0, .85), (3.5, 4.43), (7.08, W)):
        n.box(amarillo, u0, u1, .0+fondo, 3.4, 0, .07)
        n.box(coral, u0, u1, 1.08, 1.13, .06, .09, n.near)
        n.humedad(amarillo, u0, u1, 1.02, .07)
    for y in (5.7, 6.6):
        n.box(coral, 0, W, y, y+.11, 0, .08)
        n.box(tono(coral, 1.12), 0, W, y+.11, y+.15, 0, .11, n.near)
        n.box(tono(coral, .78), 0, W, y-.03, y, 0, .045, n.near)
    # Upper row: wide deep recesses with a low head and three sliding panes.
    for c in (2.18, 5.75):
        a, e, lo, hi = c-1.0, c+1.0, 8.05, 9.12
        n.abre(a, e, lo, hi, .24)
        n.quad(('Glass', '35464b'), a, e, lo, hi, -.28)
        n.fill(tono(amarillo, .93), a, e, hi-.01, hi, .24, -.22)
        n.box(tono(amarillo, .9), a, e, hi-.03, hi, -.28, -.22, n.near)
        aluminio = ('Metal', 'b9bdbb')
        for i in range(3):
            # The middle pane runs on the outer track.
            p, q, d = a+i*.667, a+(i+1)*.667, -.27+(.035 if i == 1 else 0)
            n.quad(('Glass', ('4c6167', '6d858b', '425459')[i]), p+.03, q-.03, lo+.05, hi-.06, d, n.near)
            for u0, u1, v0, v1 in ((p, p+.045, lo, hi), (q-.045, q, lo, hi), (p, q, lo+.02, lo+.07), (p, q, hi-.08, hi-.03)):
                n.box(aluminio, u0, u1, v0, v1, d, d+.03, n.near)
        n.box(aluminio, a, e, lo, lo+.03, -.28, -.18, n.near)
        n.chorreo(c+.3, lo-.02, .9, .4, C('d5bf85'))
        n.chorreo(c-.5, lo-.02, 1.2, .3, C('d9c48c'))
    # Three piers run from the upper band to the cornice, with a thin double line across them.
    for u0, u1 in ((0, 1.06), (3.3, 4.63), (6.87, W)):
        n.box(amarillo, u0, u1, 6.74, 10.06, 0, .075)
        for v in (8.98, 9.1):
            n.box(tono(amarillo, .97), u0, u1, v, v+.045, .07, .112, n.near)
    n.muro(amarillo, 5.0, 10.9, hueco=.28)
    y = n.cornice(crema, 10.05, steps=((.14, .08), (.14, .17), (.14, .26)))
    n.box(crema, 0, W, 10.47, 10.9, -.25, .06, back=True)
    for u in (0, W-.5):
        n.box(crema, u, u+.5, 10.47, 11.12, -.3, .1, back=True)
    for u in (.55, 3.75, 4.25, 7.2):
        n.chorreo(u, 10.0, rng.uniform(.5, 1.0), rng.uniform(.3, .6), C('cdb983'), .088)
    n.bajante(C('dcc79a'), 7.5, -.1, 10.1, .055, .15)
    n.cable([(0, 3.72, .1), (3.9, 3.7, .12), (W, 3.85, .1)], .01)
    # Plaza front: awning floor, blank band and one tall window floor.
    W, suelo = s.width, b.fondo-s.floor
    pared = C('ccd6d6')
    for c, w, h, modo in ((.2*W, 1.15, 2.6, 'plank'), (.5*W, 1.5, 2.65, 'reja'), (.81*W, 1.15, 2.6, 'panel')):
        if modo == 'reja':
            a, e, y0 = s.abierta(c, w, h, 0, .3, .1)
            s.shutter(a, e, y0+1.5, h, 0, .22, ('Metal', '77797a'))
        else:
            s.puerta(c, w, h, 0, None, C('4a4f4d') if modo == 'plank' else C('6a4a38'), modo, 2, .4)
        s.casing(C('b9c3c3'), c-w/2, c+w/2, s.acera(c)-.1, h, 0, .1, .03, sill=False)
    s.muro(pared, suelo, 4.4)
    s.cooler(.34*W, 2.95)
    s.zocalo(C('8f9a9b'), .4, .1)
    toldo = G('7a3e42', 'zinc')
    s.leanto(toldo, .02, W-.02, 4.15, 3.62, 0, 1.12)
    for u in reparto(.15, W-.15, 1.85):
        s.fleje(NEGRO, u, [(.02, 3.05), (.55, 3.3), (1.08, 3.58)], .03)
        s.fleje(NEGRO, u, [(.02, 3.05), (.14, 3.0), (.17, 3.12), (.08, 3.16)], .022)
    s.muro(crema, 4.4, 10.5, hueco=.28)
    for u in (.36, W-.36):
        s.pilaster(crema, u, .6, 5.15, 9.25, 0, .12)
        s.box(tono(crema, 1.05), u-.16, u+.16, 5.9, 8.6, .11, .14, s.near)
    s.cornice(tono(crema, .96), 4.88, steps=((.08, .08), (.12, .2), (.07, .13)))
    b_s = []
    for c in (.31*W, .69*W):
        a, e = c-.95, c+.95
        for k in range(2):
            for j in range(3):
                u0, u1 = a+.06+k*.95, a+.89+k*.95
                y0, y1 = 5.95+j*.97, 5.95+j*.97+.9
                b_s.append((u0, u1, y0, y1))
                s.quad(('Glass', '2c373a'), u0, u1, y0, y1, .012)
                for i in range(1, 3):
                    u = u0+(u1-u0)*i/3
                    s.box(C('c9b68d'), u-.012, u+.012, y0, y1, .012, .035, s.near)
                s.box(C('c9b68d'), u0, u1, (y0+y1)/2-.015, (y0+y1)/2+.015, .012, .04, s.near)
        for k in range(3):
            s.box(C('d2c097'), a+k*.95-.055, a+k*.95+.055, 5.9, 8.9, 0, .09)
        for j in range(4):
            s.box(C('d2c097'), a, e, 5.88+j*.97-.01, 5.88+j*.97+.07, 0, .085)
        s.casing(tono(crema, 1.06), a-.06, e+.06, 5.84, 8.9, 0, .16, .1, 0, False, True)
        s.box(tono(crema, .93), a, e, 5.3, 5.66, 0, .05, s.near)
        s.box(tono(crema, 1.05), a+.1, e-.1, 5.36, 5.6, .05, .07, s.near)
        s.chorreo(c-.4, 5.28, .36, .4, C('c2ab79'))
    s.cornice(crema, 9.25, steps=((.14, .12), (.1, .24), (.16, .44), (.08, .52)), dentils=.3)
    for u in (.06, W-.56):
        s.perfil(crema, u, u+.5, [(0, 9.3), (.42, 9.3), (.42, 9.12), (.28, 8.95), (.16, 8.72), (0, 8.6)], s.part)
    s.box(crema, 0, W, 10.42, 10.52, -.3, .1, back=True)
    for u in (0, W-.62):
        s.box(crema, u, u+.62, 9.73, 10.85, -.34, .14, back=True)
        s.box(tono(crema, 1.05), u-.0, u+.62, 10.85, 10.95, -.38, .2, back=True)
    p = s.at(W-.31, 0, -.08)[:2]
    for lo, hi, r0, r1 in ((10.95, 11.05, .2, .1), (11.05, 11.3, .1, .22), (11.3, 11.42, .22, .08)):
        b.near.post(crema, p, p, s.floor+lo, s.floor+hi, r0, r1, 8)
    for u in (1.7, 3.1, 5.9):
        s.mata(u, 9.85, .25, .55, 14, .3)
    s.chorreo(3.85, 9.2, 1.3, .5, C('c4ad7b'))
    s.chorreo(6.62, 9.2, .8, .3, C('c9b382'))
    # Single maroon slope from the east ridge to the west wall.
    o, w4, este = b.edges[5], b.edges[4], (b.edges[1], b.edges[2])
    hoja = G('a04556', 'zinc')
    y_o = 23.95-o.floor
    alto = b.cubre(b.shape.buffer(-.02), [(o, y_o, .155, hoja)], grosor=.06)
    for shape, color in ((b.zona(o, 2.2, 27.0, -5.3, -6.5), G('cfd3d0', 'zinc')),):
        pts = list(orient(shape, 1).exterior.coords)[:-1]
        b.near.face(color, *[(*q, alto(*q)+.05) for q in pts], uv=[(0, 0), (1.2, 0), (1.2, 25), (0, 25)])
    for i in (4, 5):
        g = b.front(i)
        gris = C('cfc6c4')
        g.quad(gris, 0, g.width, b.base, 21.0-g.floor if i == 5 else 17.6-g.floor)
    g = w4
    base = 17.6-g.floor
    # West wall over the clinic: one barred opening under a sheet hood.
    c = g.width-3.5
    y = 20.25-g.floor
    g.vano(c, 1.6, y, y+2.0, 3, 2, C('4b443e'), HUECO)
    g.grille(c-.8, c+.8, y, y+2.0, 0, .08, NEGRO, .13)
    g.vano(c-4.2, .9, y+.3, y+1.5, 2, 2, C('6a615a'), HUECO)
    g.muro(gris, base, 23.5-g.floor, hueco=.25)
    for u, w, h in ((c, 2.1, y+2.45), (c-4.2, 1.9, y+2.0)):
        g.leanto(toldo, u-w/2, u+w/2, h, h-.3, 0, .7)
        for e in (u-w/2+.15, u+w/2-.15):
            g.fleje(NEGRO, e, [(.02, h-.75), (.6, h-.33)], .03)
    o.quad(gris, 0, o.width, 21.0-o.floor, 23.5-o.floor)
    def borde(x, z):
        return alto(x, z)+.28
    o.remate(gris, 23.5-o.floor, borde)
    # The cream front climbs at the corner, so the wall rises towards the street.
    def sube(x, z):
        q = (x-w4.p[0])*w4.a[0]+(z-w4.p[1])*w4.a[1]
        return 24.2+.9*min(1, max(0, (q-3.0)/(w4.width-4.2)))
    w4.remate(gris, 23.5-w4.floor, sube)
    w4.remate(tono(gris, .9), 23.5-w4.floor, sube, d=-.22)
    for u, yy, h, a in ((c+1.5, y+2.2, 1.9, .5), (c-1.9, y+3.3, 2.5, .8), (2.1, y+3.2, 1.6, .5), (g.width-.8, y+4.0, 2.3, .6)):
        g.chorreo(u, yy, h, a, C('a99a9f'))
    g.parche(g.width-1.9, g.width-1.1, y+.2, y+1.7, C('8d7c80'))
    g.parche(c-2.6, c-1.6, y-.7, y+.1, C('b3a6a6'))
    g.cable([(.5, y+3.1, .03), (4.0, y+3.0, .04), (g.width-.3, y+3.5, .03)], .012)
    # Dish on the top edge.
    x, z, h = g.at(g.width-5.4, 24.9-g.floor, -.1)
    b.near.post(('Metal', '8d9294'), (x, z), (x, z), 24.2, 25.1, .03, .03, 5)
    b.near.post(('Metal', 'c9ccca'), shift((x, z), g.a, .08), shift((x, z), g.a, .3), 25.0, 25.25, .08, .42, 12)
    for i in (1, 2):
        g = b.front(i)
        g.quad(C('c9c1b4'), 0, g.width, b.base, 20.2-g.floor)
        g.remate(C('c3bbae'), 20.2-g.floor, lambda x, z: alto(x, z)+.1)
    # Ragged brick and rubble at the north-east top, a landmark of the street.
    g = b.edges[1]
    L = g.width
    us = reparto(L-7.5, L, .42)
    tops = [alto(*g.at(u, 0, -.02)[:2])-g.floor+.1+rng.uniform(0, .28)+(.35 if u > L-3 else 0) for u in us]
    ladrillo, cal = C('9a5441'), C('b9a48c')
    for p, q, h, j in zip(us, us[1:], tops, tops[1:]):
        for d in (.03, -.3):
            lo = 20.3-g.floor if d > 0 else h-.7
            g.cara(g.part if d > 0 else g.near, cal, [g.at(q, lo, d), g.at(p, lo, d), g.at(p, h, d), g.at(q, h, d)])
        g.cara(g.near, tono(ladrillo, 1.1), [g.at(p, h, .03), g.at(q, h, .03), g.at(q, h, -.3), g.at(p, h, -.3)])
        g.cara(g.near, ladrillo, [g.at(q, min(h, j), .03), g.at(q, max(h, j), .03), g.at(q, max(h, j), -.3), g.at(q, min(h, j), -.3)])
    def tope(u):
        return max(h for p, q, h in zip(us, us[1:], tops) if p-.01 <= u <= q+.01)
    g.hiladas(us[0], L, 20.3-g.floor, max(tops)+.1, ladrillo, cal, .042, tope)
    # Loose bricks that stand out of the face, and two remains of plaster.
    for _ in range(16):
        u, r = azar.uniform(L-6.8, L-.4), azar.randrange(4, 34)
        v = 20.3-g.floor+r*.08
        if v+.08 < min(tope(u), tope(u+.24)):
            g.box(tono(ladrillo, azar.uniform(.85, 1.2)), u, u+.24, v+.007, v+.073, .03, .085, g.near)
    g.parche(L-6.4, L-4.6, 21.3-g.floor, 22.2-g.floor, C('cdc3b2'), .052)
    g.parche(L-2.4, L-1.0, 20.7-g.floor, 21.5-g.floor, C('d8c79a'), .052)


# 4. Light blue house with green galleries --------------------------------------
def casa_celeste():
    b = Casa('w301268887', 'Casa celeste', C('a3c3cb'), 2)
    f = b.calle(2)
    W, celeste, bajo, verde, blanco = f.width, C('a3c3cb'), C('9aaebb'), C('1f5a4c'), C('e6e8e4')
    for k, fr in enumerate((.17, .5, .83)):
        c = W*fr
        a, e, y0 = f.puerta(c, (1.15, 1.35, 1.15)[k], 2.95, 0, None, C(('2e3b38', '343230', '2e3b38')[k]), ('panel', 'glazed', 'panel')[k], 2, .5, .28)
        f.casing(C('b4c5cd'), a, e, f.acera(c)-.15, 2.95, 0, .13, .04, sill=False)
    f.zocalo(C('6f8089'), .5, .14)
    f.muro(bajo, b.base, 4.3, hueco=.28)
    f.farol(W*.335, 2.65)
    f.farol(W*.665, 2.65)
    f.parche(2.15, 2.95, .55, 1.0, C('93a7b4'))
    for nivel, y in enumerate((4.5, 8.1)):
        f.box(blanco, 0, W, y-.16, y, 0, 1.0)
        f.box(tono(blanco, .92), 0, W, y-.22, y-.14, .92, 1.05)
        for u in reparto(.25, W-.47, 1.77):
            f.perfil(verde, u, u+.22, [(0, y-.16), (.9, y-.16), (.9, y-.34), (.6, y-.34), (.6, y-.5), (.3, y-.5), (.3, y-.66), (0, y-.66)])
        d, postes = .95, reparto(.05, W-.05, 1.54)
        for u in postes:
            f.box(blanco, u-.035, u+.035, y, y+1.02, d-.035, d+.035, f.near, True)
        f.box(verde, 0, W, y+.95, y+1.0, d-.03, d+.03, f.near, True)
        for p, q in zip(postes, postes[1:]):
            # Green wire mesh in a flat frame.
            a, e = p+.05, q-.05
            for u0, u1, v0, v1 in ((a, a+.035, y+.1, y+.95), (e-.035, e, y+.1, y+.95), (a, e, y+.1, y+.14)):
                f.box(verde, u0, u1, v0, v1, d-.015, d+.015, f.near, True)
            for u in reparto(a+.05, e-.05, .062):
                f.quad(tono(verde, 1.12), u-.01, u+.01, y+.13, y+.95, d+.004, f.near)
            for v in reparto(y+.19, y+.9, .062):
                f.quad(verde, a+.02, e-.02, v-.01, v+.01, d-.004, f.near)
        for u in (.03, W-.03):
            f.box(verde, u-.015, u+.015, y+.1, y+.98, 0, d, f.near, True)
        for k, fr in enumerate((.17, .5, .83)):
            a, e, _ = f.puerta(W*fr, 1.1, y+2.45, 0, y+.03, C('1d4a3f'), 'louvre' if nivel else 'panel', 2, 0 if nivel else .4, .2)
            f.casing(C('cfdcdd'), a, e, y+.03, y+2.45, 0, .11, .04, sill=False)
    f.abanico(NEGRO, W-.02, .35, 5.4, 1.05, -5, 95, 14, (.55, .8))
    f.muro(celeste, 4.3, 8.0, hueco=.2)
    f.muro(celeste, 8.0, 10.66, hueco=.2)
    f.cooler(W-1.55, 6.55, .1)
    for u in (W-1.44, W-.88):
        f.box(('Metal', '6b6f70'), u, u+.035, 6.44, 6.5, 0, .52, f.near, True)
        f.fleje(('Metal', '6b6f70'), u+.017, [(.02, 6.1), (.46, 6.44)], .03)
    for u, y in ((1.0, 4.5), (2.7, 4.5), (5.2, 4.5), (1.9, 8.1), (4.1, 8.1), (6.4, 8.1)):
        f.maceta(u, y, .68, .15, .28, .7, 15, C(rng.choice(('9a5638', '7c8a86', '6d4a34'))))
    for u in (.9, 2.4, 5.6):
        f.mata(u, 5.5, .98, .5, 12, 1.2)
    f.cable([(0, 7.0, .3), (3.5, 6.85, .5), (W, 7.1, .2)], .012)
    f.cable([(0, 3.9, .05), (4.5, 3.85, .05), (W, 4.0, .05)], .012)
    f.bajante(C('b8cbd0'), .1, 0, 10.4, .04, .05)
    # Old barrel tile with a deep white boarded eave. The back slope is inferred.
    teja, blanca, k = G('b4685b', 'teja'), C('e9e9e5'), .28
    at = b.edges[0]
    forma = union_all([b.shape, b.zona(f, .02, W-.02, 1.18, -.2)])
    alto = b.cubre(forma, [(f, 10.38+1.18*k, k, teja), (at, 25.3-at.floor, .3, G('a35d50', 'teja'))], soffit=blanca, fascia=blanca, cap=tono(teja, .82))
    f.bocatejas(teja, .05, W-.05, 10.38, 1.18, k)
    for i in range(1, 7):
        d = i*1.18/7
        f.box(C('cfd0cb'), .05, W-.05, 10.38+(1.18-d)*k-.115, 10.38+(1.18-d)*k-.1, d-.012, d+.012, f.near)
    for i in (1, 3):
        g = b.front(i)
        g.quad(C('b9cbd0'), 0, g.width, b.base, 24.5-g.floor)
        g.remate(C('b9cbd0'), 24.5-g.floor, alto, baja=.05)
    for u in (.04, W-.04):
        f.fleje(blanca, u, [(1.18, 10.33), (-.02, 10.33+1.2*k)], .2)
    g = b.front(0)
    g.puerta(2.0, .85, 21.2-g.floor, 0, 19.0-g.floor, C('35574e'), 'panel', 1)
    g.vano(5.4, 1.1, 20.0-g.floor, 21.2-g.floor, 2, 2)
    g.vano(2.4, 1.1, 23.1-g.floor, 24.3-g.floor, 2, 2)
    g.vano(5.4, 1.1, 23.1-g.floor, 24.3-g.floor, 2, 2)
    g.muro(C('a9bfc4'), b.base, 22.0-g.floor)
    g.muro(C('a9bfc4'), 22.0-g.floor, 25.2-g.floor)
    g.bajante(C('b8cbd0'), 3.9, 17-g.floor, 25-g.floor)


# 5. White house with brown timber galleries ------------------------------------
def casa_galerias():
    b = Casa('w301268640', 'Casa de las galerías', C('e9e7df'), 1)
    f = b.calle(1)
    W = f.width
    cal, alta, pardo, madera, viga, gris = C('e2dfd6'), C('efeee9'), C('493a35'), C('7a5238'), C('74483a'), C('8c8474')
    oscura = C('3d3029')
    ejes = (2.1, 6.2, 11.0, 15.2)
    sp, sube, w = 2.45, .84, 1.72
    for k, c in enumerate(ejes):
        if k == 0:
            a, e, y0 = f.abierta(c, w, sp, sube, .34, .15, C('5a4031'), C('2a1d14'), rayos=15)
        elif k == 1:
            a, e, y0 = f.puerta(c, w, sp, sube, None, C('26211f'), 'glazed', 4, 0, .34, HUECO, .15, rayos=15)
        elif k == 2:
            a, e, y0 = f.puerta(c, w, sp, sube, None, C('7c2f2a'), 'glazed', 4, 0, .34, HUECO, .15, rayos=9)
        else:
            a, e = c-w/2, c+w/2
            y0 = max(f.acera(a), f.acera(e))+.12
            f.abre(a, e, y0, sp, sube)
            f.quad(C('4a4031'), a, e, y0, sp, -.55)
            f.fill(C('4a4031'), a, e, sp, sp, sube, -.34)
            f.quad(('Glass', '9a8c62'), a+.3, e-.25, 1.3, 2.1, -.53, f.near)
            f.fanlight(a, e, sp, sube, -.3, NEGRO, 15)
            for u in (a, c-.02, e-.06):
                f.box(WHITE, u, u+.06, y0, sp, -.34, -.27, f.near)
            f.box(WHITE, a, e, sp-.06, sp, -.34, -.27, f.near)
            for u in (c-.12, c+.1):
                f.box(('Metal', 'c9ccca'), u, u+.025, .95, 1.5, -.27, -.23, f.near)
            f.grada(a, e, y0, .34, C('8b877f'))
        f.casing(pardo, a, e, f.acera(c)-.2, sp, 0, .22, .07, sube, False, False)
        for u in (a-.11, e+.11):
            f.box(tono(pardo, 1.15), u-.15, u+.15, sp-.02, sp+.1, 0, .13, f.near)
            f.box(tono(pardo, 1.1), u-.14, u+.14, f.acera(c)-.2, f.acera(c)+.35, 0, .11, f.near)
    for i in range(12):
        f.box(BOMBILLO, 1.3+i*.145, 1.318+i*.145, 2.36-(i % 3)*.05, 2.38-(i % 3)*.05, -.2, -.185, f.near)
    for c, color in ((11.0, C('3a2a24')), (15.2, C('1e1d1f'))):
        f.domo(color, c-1.15, c+1.15, 2.5, .92, .92, .14, .06)
    f.zocalo(pardo, 1.6, .22, .025)
    f.muro(cal, b.base, 4.15, hueco=.34, jamba=tono(pardo, 1.15))
    f.placa(C('33261f'), 7.55, 9.55, 2.85, 3.3, 0, C('1f1815'))
    f.placa(C('33261f'), 7.75, 9.35, 2.62, 2.78, 0, C('1f1815'), .03)
    f.placa(C('e4e2da'), 7.65, 8.3, 1.72, 2.5, 0, C('7a4a33'), .05)
    f.placa(('Glass', '2a2f55'), 3.5, 3.95, 1.75, 2.3, 0, C('1b1b1f'), .08)
    f.placa(C('3f2c24'), 12.55, 13.3, 1.75, 2.5, 0, C('241a16'), .05)
    f.placa(C('f0eee6'), 16.55, 17.12, 1.7, 2.3, 0, C('8a8c8d'), .09)
    f.maceta(4.95, f.acera(5), .2, .18, .4, .7, 14, C('4a3a33'))
    for u in (4.3, 9.3, 13.6):
        f.box(NEGRO, u-.14, u+.14, 3.72, 3.8, .35, .55, f.near, True)
    f.cable([(.6, 3.55, .1), (4.2, 3.5, .1), (9.0, 3.55, .1), (13.4, 3.5, .1), (17.6, 3.55, .1)], .01)
    # Two timber galleries on posts that run from the first floor to the eave.
    ini, D = .5, 1.08
    pisos = (4.2, 7.55)
    for nivel, y in enumerate(pisos):
        f.box(madera if nivel else viga, ini, W, y-.06, y, 0, D)
        f.box(viga if not nivel else C('8a6a55'), ini, W, y-.3, y+.03, D-.1, D+.02, back=True)
        f.box(viga, ini, ini+.1, y-.3, y, 0, D, f.near, True)
        for u in reparto(ini+.1, W-.1, .6):
            f.box(tono(oscura, .95), u-.03, u+.03, y-.1, y-.06, 0, D-.1, f.near)
        f.box(C('50352a'), ini+.1, W, y-.075, y-.06, 0, D-.1, f.near)
        for e in reparto(.14, D-.16, .15):
            f.box(C('33211a'), ini+.1, W, y-.08, y-.075, e-.008, e+.008, f.near)
        d = D-.06
        f.box(oscura, ini, W, y+.9, y+.97, d-.05, d+.05, f.near, True)
        f.box(oscura, ini, ini+.07, y+.9, y+.97, 0, d, f.near, True)
        for u in reparto(ini+.03, W-.05, .32):
            f.barra(oscura, u, y, y+.92, d, .026)
        for e in (.28, .6):
            f.barra(oscura, ini+.03, y, y+.92, e, .026)
        # Four-leaf glazed doors and the brick niches at their sides.
        for c in ejes:
            a, e, _ = f.puerta(c, 1.6, y+2.35, 0, y+.03, C('8a6242'), 'glazed', 4, .0, .2, ('Glass', '7f9aa6'))
            f.box(C('5d4331'), a-.1, e+.1, y+2.35, y+2.47, 0, .05, f.near)
            for u in (a-.1, e):
                f.box(C('5d4331'), u, u+.1, y, y+2.35, 0, .05, f.near)
            for g in (-1, 1):
                m = c+g*1.62
                if not .25 < m < W-.25:
                    continue
                p, q, lo, al = m-.29, m+.29, y+1.0, y+1.38
                f.abre(p, q, lo, al, .26, (.05, C('8f5f46')))
                f.fill(C('a8947a'), p, q, lo, al, .26, -.05)
                # Rough level courses up to the crown, and a few broken bricks past the edge.
                hilos = 9
                for r in range(hilos):
                    v0, v1 = lo+.64*r/hilos, lo+.64*(r+1)/hilos
                    h = .29*max(0, 1-(max(0, v1-.012-al)/.26)**2)**.5
                    u = m-.29-azar.uniform(0, .14)
                    while u < m+h:
                        z = azar.uniform(.13, .21)
                        a0, e0 = max(u, m-h), min(u+z, m+h)
                        if e0-a0 > .035:
                            x, color = azar.uniform(0, .008), C(azar.choice(('a5694c', '94583f', 'b07a5a', '8a5540', 'b58a6c')))
                            f.near.face(color, *[f.at(i, j, -.034) for i, j in ((e0, v0+.006+x), (a0, v0+.006), (a0, v1-.008), (e0, v1-.006-x))])
                        u += z+.014
                    for s in (-1, 1):
                        if azar.random() < .4:
                            w = azar.uniform(.02, .055)
                            x, y2 = m+s*(h-.004), v1-v0
                            pts = [(x, v0+.012), (x+s*w, v0+.02+azar.uniform(0, .012)), (x+s*w*azar.uniform(.75, 1), v1-.014), (x, v1-.01)]
                            f.near.face(C(azar.choice(('a5694c', '94583f', 'b08a70'))), *[f.at(*i, .007) for i in pts[::-s]])
        for c in (3.95, 8.6, 13.15):
            # Slatted flower boxes hooked on the rail.
            u0, u1, lo, hi = c-.55, c+.55, y+.62, y+.98
            for e in (d+.06, d+.36):
                f.box(oscura, u0, u1, lo, lo+.05, e, e+.03, f.near, True)
                f.box(oscura, u0, u1, hi-.05, hi, e, e+.03, f.near, True)
            for u in reparto(u0, u1-.03, .1):
                f.box(oscura, u, u+.035, lo, hi, d+.36, d+.38, f.near)
            for u in (u0, u1-.03):
                for v in reparto(lo, hi-.05, .11):
                    f.box(oscura, u, u+.03, v, v+.04, d+.06, d+.38, f.near)
            for e in reparto(d+.08, d+.32, .08):
                f.box(oscura, u0, u1, lo, lo+.025, e, e+.04, f.near)
            if nivel or c > 10:
                f.mata(c+rng.uniform(-.25, .25), lo+.1, d+.2, .5, 12, .2)
        # Louvred screen at the west end and a partition at mid length.
        for u, h in ((W-.07, 2.5), (.41*W, 1.95)):
            f.box(C('5f4534'), u, u+.05, y, y+h, 0, .07, f.near, True)
            f.box(C('5f4534'), u, u+.05, y, y+h, D-.2, D-.13, f.near, True)
            for v in reparto(y+.1, y+h-.08, .13):
                f.near.face(C('76563f'), f.at(u-.01, v, .07), f.at(u-.01, v, D-.2), f.at(u+.06, v+.09, D-.2), f.at(u+.06, v+.09, .07))
    postes = [W*t for t in (.035, .22, .41, .60, .79, .985)]
    for u in postes:
        f.box(gris, u-.08, u+.08, pisos[0], 10.55, D-.16, D, f.part, True)
        f.box(tono(oscura, .8), u-.13, u+.13, pisos[0]-.36, pisos[0]-.02, D-.06, D+.07, f.near)
        for g in (-1, 1):
            f.cinta(gris, [(u+g*.06, 9.95), (u+g*.42, 10.42)], .09, D-.08)
    f.box(viga, ini-.1, W, 10.42, 10.58, D-.15, D, back=True)
    f.muro(alta, 4.15, 7.5, hueco=.2)
    f.muro(alta, 7.5, 10.85, hueco=.2)
    for u in (4.1, 8.7, 13.2):
        f.chorreo(u, 7.3, .6, .3, C('d6d4cb'))
    f.cinta(C('4b4a48'), [(.2, 6.7), (.32, 6.55), (.25, 6.35), (.36, 6.15)], .06, .03)
    for u in reparto(1.5, W-1, 2.3):
        f.box(BOMBILLO, u-.03, u+.03, 7.12, 7.2, D-.1, D-.04, f.near, True)
    f.cable([(ini, 7.25, D), *[(u, 7.25, D) for u in postes[1:-1]], (W-.1, 7.25, D)], .009, caida=.08)
    # Long tile roof, ridge from east to west, with a terrace cut in the north slope.
    teja, k, s = G('b5654a', 'teja'), .25, b.calle(3, f.floor)
    forma = union_all([b.shape, b.zona(f, .03, W-.03, 1.38, -.2), b.zona(s, .03, s.width-.03, 1.2, -.2)])
    hueco = b.zona(f, 12.3, 17.2, -2.6, -6.6)
    solido = b.shape.difference(hueco)
    alto = b.cubre(forma.difference(hueco), [(f, 10.5+1.38*k, k, teja), (s, 10.45+1.2*k, k, tono(teja, 1.05))], soffit=C('6b4436'), fascia=C('5b3a2e'), cuerpo=solido, cap=tono(teja, .8))
    f.bocatejas(teja, .05, W-.05, 10.5, 1.38, k)
    s.bocatejas(teja, .05, s.width-.05, 10.45, 1.2, k)
    f.canes(C('5d3c2f'), .1, W-.1, 10.38, .02, 1.3, k, .62, .07, .1)
    s.canes(C('5d3c2f'), .1, W-.1, 10.33, .02, 1.12, k, .9, .07, .1)
    piso = 10.0
    b.losa(C('a49d90'), hueco, f.floor+piso)
    c = list(orient(hueco, 1).exterior.coords)
    for p, q in zip(c, c[1:]):
        hp, hq = alto(*p)+.22, alto(*q)+.22
        b.core.face(alta, (*q, f.floor+piso), (*p, f.floor+piso), (*p, hp), (*q, hq))
        g = axis(p, q)
        o = [shift(v, g, 0, -.14) for v in (p, q)]
        b.core.face(tono(alta, .95), (*p, hp), (*q, hq), (*o[1], hq), (*o[0], hp))
        b.core.face(alta, (*o[1], alto(*o[1])-.02), (*o[0], alto(*o[0])-.02), (*o[0], hp), (*o[1], hq))
    for u, d in ((12.8, -3.1), (14.4, -3.0), (16.6, -3.1), (16.7, -5.9), (12.8, -6.0)):
        f.maceta(u, piso, d, .2, .36, 1.05, 18)
    f.box(C('6a4a36'), 14.1, 15.1, piso+.65, piso+.72, -5.2, -4.2, f.near, True)
    f.box(C('6a4a36'), 14.5, 14.7, piso, piso+.65, -4.8, -4.6, f.near, True)
    f.quad(HUECO, 15.0, 16.0, piso+.05, piso+2.0, -6.58, f.near)
    # Rear gallery above the clinic roof.
    W = s.width
    y1, y2 = 4.3, 7.65
    for fr in (.1, .3, .5, .7, .9):
        s.puerta(W*fr, 1.15, y1+2.75, 0, y1, C('4d3526'), 'glazed', 2, .4, .2, umbral=None)
        s.puerta(W*fr, 1.15, y2+2.3, 0, y2+.03, C('4d3526'), 'panel' if fr in (.3, .9) else 'glazed', 2, 0, .2, umbral=None)
    s.muro(alta, b.base, y2-.12, hueco=.2)
    s.muro(alta, y2-.12, 10.8, hueco=.2)
    s.box(oscura, 0, W, y2-.14, y2, 0, .95)
    s.box(C('4a3225'), 0, W, y2-.3, y2+.02, .87, .99, back=True)
    s.rail(C('3c2a20'), .05, W-.05, y2, .95, .87, .17)
    for u in reparto(.09, W-.09, 3.55):
        s.box(C('45301f'), u-.08, u+.08, 6.0, 10.45, .82, .96, s.part, True)
    for u in (1.6, 5.1, 8.9, 12.3, 16.4):
        s.maceta(u, y2, .6, .16, .28, .65, 13)
    s.cooler(3.1, 6.55)
    for u in (4.5, 11.0, 15.4):
        s.chorreo(u, 7.3, .8, .4, C('cfccc2'))
    for i in (0, 2):
        g = b.front(i)
        g.quad(alta, 0, g.width, b.base, 10.3)
        g.remate(alta, 10.3, alto, baja=.05)


# 6. Mauve corner house under a shade mesh ---------------------------------------
def casa_esquina():
    b = Casa('w301268759', 'Casa malva de la esquina', C('a98a8b'), 3)
    nivel = 13.9
    f, g = b.calle(3, nivel), b.calle(2, nivel)
    malva, trim, caoba, clavo = C('a98a8b'), C('6b5052'), C('5b2a22'), ('Metal', '9a7a5a')
    base = b.fondo-nivel
    def porton(m, c, w, sp, sube, macizo=False):
        """Studded double door whose leaves follow the arch."""
        a, e = c-w/2, c+w/2
        y0 = max(m.acera(a), m.acera(e))+.12
        m.abre(a, e, y0, sp, sube)
        m.fill(caoba, a, e, y0, sp, sube, -.3)
        m.fondo(tono(caoba, .5), a, e, y0, sp, sube, -.3)
        oscuro, claro = tono(caoba, .6), tono(caoba, 1.22)
        medio = y0+(sp-y0)*.5
        for i in range(4):
            p, q = a+w*i/4, a+w*(i+1)/4
            x = (p+q)/2
            m.box(claro, p+.005, p+.045, y0, sp, -.3, -.265, m.near)
            m.box(claro, q-.045, q-.005, y0, sp, -.3, -.265, m.near)
            m.quad(oscuro, p+.09, q-.09, y0+.16, medio-.1, -.292, m.near)
            m.box(claro, p+.12, q-.12, y0+.2, medio-.14, -.292, -.27, m.near)
            m.quad(oscuro if macizo else ('Glass', '59656a'), p+.1, q-.1, medio+.12, sp-.12, -.29, m.near)
            if macizo:
                m.box(claro, p+.13, q-.13, medio+.16, sp-.16, -.29, -.268, m.near)
            # The same slot goes on in the arched head.
            if not macizo:
                h = [sp+sube*.86*max(0, 1-((u-c)/(w*.45))**2)**.5 for u in (p+.1, q-.1)]
                if min(h) > sp+.2:
                    m.near.face(('Glass', '59656a'), *[m.at(u, v, -.29) for u, v in ((q-.1, sp+.1), (p+.1, sp+.1), (p+.1, h[0]), (q-.1, h[1]))])
                else:
                    m.near.face(('Glass', '59656a'), *[m.at(u, v, -.29) for u, v in ((q-.1, sp+.1), (p+.1, sp+.1), (x, sp+.34))])
            for v in (y0+.08, medio+.01, sp-.02):
                for u in (p+.06, x, q-.06):
                    m.near.face(clavo, *[m.at(u+.017*cos(t), v+.017*sin(t), -.258) for t in (0, pi/2, pi, 3*pi/2)])
        for v in (y0+.02, medio-.05, sp-.07):
            m.box(claro, a, e, v, v+.1, -.3, -.262, m.near)
        if macizo:
            for s in (-1, 1):
                m.near.face(oscuro, *[m.at(u, v, -.288) for u, v in ((c+s*.06, sp+.1), (c+s*(w*.4), sp+.1), (c+s*.06, sp+sube*.82))])
        m.box(oscuro, c-.008, c+.008, y0, sp+sube*.97, -.3, -.262, m.near)
        m.box(('Metal', 'b08d4c'), c+.05, c+.09, medio-.12, medio+.06, -.265, -.2, m.near)
        m.grada(a, e, y0, .3, C('8f8782'))
        return a, e, y0
    def vitrina(m, c, w, sp, sube):
        a, e = c-w/2, c+w/2
        y0 = max(m.acera(a), m.acera(e))+.12
        m.abre(a, e, y0, sp, sube)
        m.fill(('Glass', '3c4a4c'), a, e, y0, sp, sube, -.3)
        m.fondo(C('33211d'), a, e, y0, sp, sube, -.3)
        m.quad(('Glass', '8d8f78'), a+.12, e-.5, y0+.9, y0+1.7, -.292, m.near)
        marco = C('33211d')
        for u in (a, a+w*.3, a+w*.7-.06, e-.06):
            m.box(marco, u, u+.06, y0, sp, -.3, -.24, m.near)
        for v in (y0, y0+1.95, sp-.03):
            m.box(marco, a, e, v, v+.07, -.3, -.24, m.near)
        m.cinta(marco, arc(a+.03, e-.03, sp, sube-.03, 18), .07, -.25)
        for s in (-.35, 0, .35):
            m.cinta(marco, [(c+s*w*.6, sp), (c+s*w*.95, sp+sube*(.93 if not s else .68))], .045, -.25)
        m.box(('Metal', 'c2c4c0'), c+.2, c+.225, y0+.85, y0+1.35, -.24, -.2, m.near)
        m.grada(a, e, y0, .3, C('8f8782'))
        return a, e, y0
    def orla(m, a, e, sp, sube, c):
        pie = m.acera(c)
        m.casing(trim, a, e, pie-.25, sp, 0, .3, .07, sube, False, False)
        m.cinta(tono(trim, 1.2), [(a-.27, pie+.4), (a-.27, sp), *arc(a-.27, e+.27, sp, sube+.27, 18), (e+.27, sp), (e+.27, pie+.4)], .05, .085)
        for u in (a-.15, e+.15):
            m.box(tono(trim, 1.12), u-.19, u+.19, sp-.03, sp+.1, 0, .14, m.near)
            m.box(tono(trim, .92), u-.18, u+.18, pie-.25, pie+.4, 0, .11, m.near)
        m.box(tono(trim, 1.1), c-.14, c+.14, sp+sube-.02, sp+sube+.36, 0, .13, m.near)
    W, S = f.width, g.width
    for k, c in enumerate((2.05, 6.6, 11.3, 16.3)):
        orla(f, *porton(f, c, 1.88, 2.85, .93)[:2], 2.85, .93, c)
    for k, t in enumerate((.115, .315, .51, .70, .88)):
        c = S*t
        if k < 3:
            a, e, _ = vitrina(g, c, 1.88, 2.9, .9)
            orla(g, a, e, 2.9, .9, c)
        elif k == 3:
            a, e, _ = porton(g, c, 1.88, 2.9, .9)
            orla(g, a, e, 2.9, .9, c)
        else:
            a, e, _ = porton(g, c, 1.5, 2.78, .74, True)
            orla(g, a, e, 2.78, .74, c)
    f.muro(malva, base, 4.95)
    g.muro(malva, base, 4.95)
    for m in (f, g):
        m.zocalo(tono(malva, .82), .28 if m is f else .5, .33, .015)
    for u in (4.3, 8.95, 13.8, W-.72):
        f.farol(u, 2.75)
    for t in (.018, .215, .412, .605, .79, .965):
        g.farol(S*t, 2.95)
    f.placa(C('dcdcd6'), W-.5, W-.08, 2.5, 2.72, 0, C('26262a'), .02)
    c = S*.412
    g.placa(C('7a5a3a'), c-.3, c+.3, 1.75, 2.35, 0, C('32241d'), .05)
    g.fill(C('32241d'), c-.3, c+.3, 2.35, 2.35, .24, .045, g.near, 8)
    c = S*.215
    g.cinta(NEGRO, [(c-.08, 2.55), (c, 2.4), (c-.04, 2.2), (c+.06, 2.05)], .05, .03)
    for t, z in ((.605, .5), (.79, .38)):
        g.placa(C('d9d4c6'), S*t-z/2, S*t+z/2, 1.75, 2.35, 0, C('3b2a24'), .03)
    # Canopy round the corner: boarded soffit, curved brackets, metal fascia.
    esquina = Curva(b, [f.at(0, 0)[:2], f.at(W, 0)[:2], g.at(S, 0)[:2]], nivel, b.core)
    L, D, y = esquina.width, 1.12, 5.0
    esquina.box(C('6d3436'), 0, L, y-.24, y, 0, D)
    esquina.box(('Metal', 'b9c0c4'), -0, L, y-.28, y+.02, D, D+.05, back=True)
    for e in reparto(.12, D-.1, .14):
        esquina.box(C('4f2527'), 0, L, y-.248, y-.24, e-.008, e+.008, b.near)
    def mensula(m, u):
        pts = [(0, y-.24), (D-.08, y-.24), (D-.08, y-.36)]+[(D-.08-.86*t, y-.36-.1*t-.1*sin(pi*t)**2-.06*sin(2*pi*t)) for t in (.15, .3, .45, .6, .75, .9, 1)]+[(.06, y-.66), (0, y-.66)]
        m.perfil(C('3a2a24'), u-.11, u+.11, pts)
    for u in reparto(.35, W-.6, 1.95):
        mensula(f, u)
    for u in reparto(.6, S-.35, 1.98):
        mensula(g, u)
    p, q = f.at(W, 0)[:2], esquina.at(W, 0, D-.1)[:2]
    a = axis(p, q)
    b.near.bar(C('3a2a24'), ((p[0]+q[0])/2, (p[1]+q[1])/2), a, dist(p, q), .2, nivel+y-.5, nivel+y-.24)
    g.fleje(NEGRO, .32, [(.03, y-1.35), (.03, y-.3)], .03)
    g.fleje(NEGRO, .32, [(.04, y-1.3), (.22, y-1.1), (.5, y-.75), (.85, y-.5), (.95, y-.3)], .035)
    for c0, v0, r in ((.25, y-.55, .17), (.5, y-.45, .1)):
        g.fleje(NEGRO, .32, [(c0+r*(1-i*.07)*cos(i*.75), v0+r*(1-i*.07)*sin(i*.75)) for i in range(11)], .025)
    for _ in range(16):
        u = rng.uniform(.5, L-1)
        esquina.box(C(rng.choice(('5d5046', '6f6355', '4b4038'))), u, u+rng.uniform(.4, 1.3), y+.02, y+.07, D-.3, D-.02+rng.uniform(0, .06), b.near, True)
    for u in (W+1.2, W-2.2, W+6.5, 4.4):
        esquina.mata(u, y+.03, D+.1, .35, 9, .7)
    # Upper walls, never seen behind the mesh. Posts stand at the slab edge.
    crema = C('d8cfba')
    for m, ancho in ((f, W), (g, S)):
        for y0 in (y, 8.2):
            for t in (.1, .3, .5, .7, .9):
                u = ancho*t
                m.abre(u-.55, u+.55, y0+.05, y0+2.4)
                m.quad(C('5f6f6b'), u-.55, u+.55, y0+.05, y0+2.4, -.15)
                m.box(C('4c5956'), u-.02, u+.02, y0+.05, y0+2.4, -.15, -.11, m.near)
                for z in (-.5, .06):
                    m.slats(C('6f817c'), u+z, u+z+.44, y0+1.0, y0+2.3, -.14, .16)
        m.muro(crema, 4.95, 8.15, hueco=.15)
        m.muro(crema, 8.15, 11.3, hueco=.15)
    for u in [*reparto(.15, W-.0, 3.8)[:-1], *[W+v for v in reparto(1.0, S-.15, 3.8)]]:
        esquina.box(C('6f5b4b'), u-.07, u+.07, y, 11.1, D-.24, D-.1, b.near, True)
    esquina.box(C('5d4b3f'), .1, L-.1, 8.1, 8.22, .05, D-.12, b.near, True)
    # Black shade mesh: two wide sheets in long soft folds, one joint, torn in the south.
    negra, techo_m, junta = C('101a26'), 11.19, W+6.6
    crestas, u = [-.6], -.6
    while u < L+1:
        u += azar.uniform(.8, 1.5)
        crestas.append(u)
    hondas = [azar.uniform(.08, .15) for _ in crestas]
    def pliegue(u):
        """Smooth ridge and valley between two crests, flat close to the corner."""
        i = next(i for i in range(len(crestas)-1) if crestas[i+1] >= u)
        t = (u-crestas[i])/(crestas[i+1]-crestas[i])
        h = hondas[i]+(hondas[i+1]-hondas[i])*t
        return h*(.5+.5*cos(2*pi*t))*min(1, abs(u-W)/.9)**1.5*(.6 if u < W else 1)
    def pie(u):
        roto = max(0, u-(L-2.7))
        return y+.03+(.92*roto+.07*sin(roto*9)+.05*sin(roto*23) if roto else .02*sin(u*2.1))
    def malla(u0, u1, fuera):
        n, m = ceil((u1-u0)/.09), 7
        us = sorted([u0+(u1-u0)*i/n for i in range(n+1) if abs(u0+(u1-u0)*i/n-W) > .03]+([W] if u0 < W < u1 else []))
        def p(u, j):
            lo = pie(u)
            v = lo+(techo_m-lo)*j/m
            t = (v-y)/(techo_m-y)
            return esquina.at(u, v, D+.035+fuera+pliegue(u)*(.55+.45*sin(pi*(.12+.8*t)))+.1*sin(pi*t)*min(1, abs(u-W)/2+.35))
        for a, e in zip(us, us[1:]):
            for j in range(m):
                b.near.face(negra, p(e, j), p(a, j), p(a, j+1), p(e, j+1))
    malla(.06, junta+.12, 0)
    malla(junta, L-.05, .045)
    # Hem on the joint.
    for k in range(7):
        v0, v1 = [y+.05+(techo_m-y-.05)*i/7 for i in (k, k+1)]
        e0, e1 = [D+.092+pliegue(junta+.02)*(.55+.45*sin(pi*(.12+.8*t)))+.1*sin(pi*t) for t in ((v0-y)/(techo_m-y), (v1-y)/(techo_m-y))]
        b.near.face(tono(negra, 1.5), esquina.at(junta+.035, v0, e0), esquina.at(junta, v0, e0), esquina.at(junta, v1, e1), esquina.at(junta+.035, v1, e1))
    # Plain mesh planes keep the dark volume in the distant view.
    esquina.box(negra, .1, L-2.8, y, 11.15, D-.09, D-.06, back=True)
    esquina.box(negra, L-2.8, L-.1, 7.8, 11.15, D-.09, D-.06, back=True)
    # Old corrugated roof: hipped in the west, patched with maroon sheets.
    zinc, s, k = G('93a0a4', 'zinc'), b.calle(1, nivel), .2
    V = 1.42
    forma = union_all([b.shape, b.zona(f, .03, W+V, V, -.2), b.zona(g, -V, S-3.4, V, -.2), b.zona(s, .05, s.width*.6, .55, -.2)])
    alto = b.cubre(forma, [(f, 11.2+V*k, k, zinc), (g, 11.2+V*k, k, tono(zinc, .96)), (s, 11.2+.55*k, k, tono(zinc, 1.04))], soffit=C('54493f'), fascia=('Metal', '6f7678'), cap=('Metal', '8b9699'), grosor=.07)
    g.leanto(tono(zinc, .9), S-4.2, S-.05, 11.05, 10.55, .1, 1.62)
    g.leanto(tono(zinc, 1.05), S-2.0, S-.02, 10.65, 10.15, .1, 1.5)
    # Ragged sheet ends along both streets.
    for m, a0, e0 in ((f, .1, W+1.2), (g, -1.2, S-3.6)):
        u = a0
        while u < e0-.5:
            w = rng.uniform(.7, .9)
            z = rng.uniform(.02, .2)
            pts = [m.at(u+w, 11.2-(z+.02)*k+.012, V+z), m.at(u, 11.2-z*k+.012, V+z), m.at(u, 11.2+.3*k+.02, V-.3), m.at(u+w, 11.2+.3*k+.02, V-.3)]
            b.near.face(tono(zinc, rng.choice((.82, .92, 1.0, 1.1))), *pts, uv=[(u+w, 0), (u, 0), (u, .5), (u+w, .5)])
            u += w+(.02 if rng.random() > .15 else .3)
    f.canes(C('4a3d34'), .1, W-.3, 11.1, .05, V-.1, k, 1.1, .06, .09)
    g.canes(C('4a3d34'), .3, S-3.6, 11.1, .05, V-.1, k, 1.1, .06, .09)
    granate = G('96545f', 'zinc')
    def hoja(m, color, u0, u1, d0, d1, sube=.035, gira=0):
        pts = [m.at(u, 0, d)[:2] for u, d in ((u1, d0), (u0, d0), (u0+gira, d1), (u1+gira, d1))]
        b.near.face(color, *[(*q, alto(*q)+sube) for q in pts], uv=[(u1, 0), (u0, 0), (u0, d0-d1), (u1, d0-d1)])
    hoja(s, granate, 8.2, 9.9, -.6, -4.4, .04, -.5)
    hoja(s, granate, 6.9, 8.6, -4.5, -8.4, .05, -.4)
    hoja(s, granate, 9.9, 10.7, -.2, -2.3)
    hoja(g, granate, 9.4, 12.0, -6.2, -8.0, .04)
    for u, d in ((8.0, -2.2), (10.0, -3.0), (5.2, -4.8)):
        hoja(g, tono(zinc, 1.18), u, u+.85, d, d-3.1, .07, .5)
        hoja(g, C('3b3532'), u+.9, u+1.15, d-.2, d-2.7, .03, .45)
    hoja(s, C('463a33'), 5.9, 6.6, -1.9, -3.2, .03, -.5)
    hoja(f, tono(zinc, .82), 5.5, 7.1, -2.0, -6.0, .04)
    hoja(f, G('8a5a4c', 'zinc'), 12.1, 13.0, -.5, -3.6, .04)
    # South wall over the clinic: four dark arches, a gap under the eave, a cream block.
    W = s.width
    blanco, X = C('dedcd3'), W*.6
    for c in (1.7, 4.35, 7.0, 9.65):
        s.abre(c-.9, c+.9, 5.6, 7.0, .88)
        s.fill(HUECO, c-.9, c+.9, 5.6, 7.0, .88, -.45)
        s.casing(tono(blanco, .9), c-.9, c+.9, 5.6, 7.0, 0, .12, .04, .88, sill=False)
        s.box(C('4b3a30'), c-.03, c+.03, 5.6, 7.85, -.45, -.4, s.near)
    for i in range(4):
        u = .2+i*(X-.2)/4
        s.abre(u, u+(X-.2)/4-.18, 9.9, 10.85)
        s.quad(HUECO, u, u+(X-.2)/4-.18, 9.9, 10.85, -.5)
    s.muro(blanco, base, 8.4, 0, X, .45)
    s.muro(blanco, 8.4, 11.28, 0, X, .5)
    bloque = C('e4ddcb')
    for c in (X+1.5, X+3.35, X+5.2):
        s.vano(c, .62, 9.75, 10.4, 1, 1, C('6b6257'), HUECO, .2, sill=tono(bloque, .9))
        s.chorreo(c+.1, 9.65, 1.2, .3, C('c6bda8'))
    s.muro(bloque, base, 11.9, X, W, .2)
    s.box(bloque, X, W, 10.9, 11.9, -2.6, -.0, back=True)
    for u0, u1, h in ((X, X+.7, 12.2), (X, W, 12.0), (W-.6, W, 12.3)):
        s.box(tono(bloque, 1.04), u0, u1, 11.9, h, -.3, .06, back=True)
    for u, v, h, a in ((3.05, 9.8, 2.0, .7), (6.0, 9.8, 1.4, .5), (8.33, 9.8, 2.4, .7), (X+4.3, 11.8, 2.6, .7), (X+6.6, 11.8, 1.8, .5)):
        s.chorreo(u, v, h, a, C('bdb9ad'))
    o = b.front(0)
    o.quad(crema, 0, o.width, b.base, 11.0)
    o.remate(crema, 11.0, alto, baja=.05)


# 7. Orange corner house with attic -----------------------------------------------
def casa_naranja():
    b = Casa('w301268884', 'Casa naranja de la esquina', C('d08a2a'), 2)
    f = b.calle(2)
    N0 = f.floor
    este, norte = b.calle(1, N0), b.calle(0, N0)
    W = f.width
    ocre, sombra, blanco, amarillo = C('d08a2a'), C('b87726'), C('eeeae0'), C('e3c77f')
    y1, y2, teja_y = 4.6, 8.95, 12.25
    # Ground floor: three arches in a wide plain white band.
    for k, t in enumerate((.24, .52, .79)):
        c, w, sp, sube = W*t, 1.5, 2.75, .75
        if k == 1:
            a, e, _ = f.puerta(c, w, sp, sube, None, blanco, 'glazed', 2, 0, .34, ('Glass', '4d5b5e'), cabeza=HUECO)
        else:
            a, e, _ = f.puerta(c, w, sp, sube, None, blanco, 'panel', 2, 1.45, .34, HUECO, cabeza=HUECO)
        # Scrolled fan grille in the head.
        for i in range(1, 8):
            q = pi*i/8
            f.cinta(NEGRO, [(c-.14*cos(q), sp+.14*sin(q)), (c-.5*cos(q), sp+.5*sin(q)), (c-.72*cos(q), sp+.72*sin(q))], .018, -.2)
            f.cinta(NEGRO, [(c-.5*cos(q)+.07*cos(z), sp+.5*sin(q)+.07*sin(z)) for z in (0, 1.2, 2.4, 3.6, 4.8)], .016, -.19)
        f.cinta(NEGRO, arc(a+.45, e-.45, sp, .3, 8), .02, -.2)
        f.box(blanco, a, e, sp-.05, sp+.05, -.34, -.2, f.near)
        f.casing(blanco, a, e, f.acera(c)-.15, sp, 0, .28, .07, sube, sill=False)
        if k != 1:
            f.mata(c, 2.15, -.05, .6, 26, .7)
            f.maceta(c, 2.0, -.05, .13, .2, .1, 0, C('5a4a3c'))
            f.cinta(NEGRO, [(c-.1, 2.2), (c, 2.7), (c+.1, 2.2)], .012, -.05)
    for p, q in ((.25, 2.9), (2.9, W-.25)):
        f.near.tube(blanco, [f.at(p, 2.95, .32), f.at(q, 2.95, .32)], .075, 8)
    for u in (1.1, 4.6, 8.05, 11.3):
        f.fleje(NEGRO, u, [(.02, 2.5), (.3, 2.88)], .03)
        f.fleje(NEGRO, u, [(.02, 2.95), (.3, 2.95)], .03)
    for t in (.385, .66):
        f.farol(W*t, 3.3)
    for t in (.1, .9):
        f.box(NEGRO, W*t-.07, W*t+.07, 3.2, 3.32, .05, .25, f.near, True)
    u = W*.945
    f.box(NEGRO, u-.012, u+.012, 2.72, 2.75, 0, .95, f.near, True)
    f.box(C('5f4634'), u-.025, u+.025, 2.15, 2.62, .15, .9, f.near, True)
    for e in (.3, .75):
        f.fleje(NEGRO, u, [(e+.09*cos(i*.8)*(1-i*.08), 2.86+.09*sin(i*.8)*(1-i*.08)) for i in range(9)], .018)
    f.zocalo(tono(ocre, .9), .25, .29)
    f.parche(W-1.2, W-.1, -.05, .5, C('b98b52'))
    f.muro(ocre, b.base, y1-.9, hueco=.34)
    f.box(blanco, 0, W, 4.16-.0, 4.22, 0, .05) if y1 > 5.5 else None
    f.box(blanco, 0, W, 3.62, 3.68, 0, .05)
    for u in reparto(.3, W-.3, .42):
        f.box(BOMBILLO, u-.02, u+.02, 3.56, 3.6, .03, .07, f.near)
    # Balconies with a cove below. They turn into the lane, cut to half a metre there.
    R, Le, prof = 1.0, .5, 1.9
    giro = [(W-Le+(2*Le)*sin(pi/2*i/8), R*cos(pi/2*i/8)) for i in range(9)]
    borde = [(0, R)]+giro+[(W+Le, -prof)]
    plan = [f.at(u, 0, d)[:2] for u, d in borde]
    losa = Polygon([f.at(0, 0, 0)[:2], f.at(W, 0, 0)[:2], f.at(W, 0, -prof)[:2], *plan[::-1]]).buffer(0)
    raiz = [(0, 0)]+[(W-Le+2*Le*min(1, i/4)*.5, 0) if i < 4 else (W, 0) for i in range(9)]+[(W, -prof)]
    for y in (y1, y2):
        b.prisma(blanco, losa, N0+y-.16, N0+y, suelo=True)
        b.prisma(tono(blanco, .97), losa.buffer(.05, join_style='mitre').difference(b.shape), N0+y-.1, N0+y+.02, b.near, suelo=True)
        def baja(r, t, yy):
            return y-.16-(y-.16-yy)*(.25+.75*min(1, dist(r, t)))
        perfil = [(1-cos(pi/2*i/6), y-.95+.79*sin(pi/2*i/6)) for i in range(7)]
        for (r0, t0), (r1, t1) in zip(zip(raiz, borde), zip(raiz[1:], borde[1:])):
            for (a, ya), (c, yc) in zip(perfil, perfil[1:]):
                # The cove gets shallower where the lane slab is narrow.
                p = lambda r, t, k, yy: f.at(r[0]+(t[0]-r[0])*k*.93, baja(r, t, yy), r[1]+(t[1]-r[1])*k*.93)
                f.cara(b.core if (a, ya) in perfil[::2] or True else b.near, tono(blanco, .98), [p(r1, t1, a, ya), p(r0, t0, a, ya), p(r0, t0, c, yc), p(r1, t1, c, yc)])
        for r, t, g in ((raiz[0], borde[0], 1), (raiz[-1], borde[-1], -1)):
            pts = [f.at(r[0]+(t[0]-r[0])*k*.93, baja(r, t, yy), r[1]+(t[1]-r[1])*k*.93) for k, yy in perfil]+[f.at(r[0], y-.16, r[1])]
            f.cara(b.core, blanco, pts[::g])
        este.box(blanco, prof-.02, prof+.09, y-.16-.56, y-.16, 0, Le*.95, este.near, True)
        riel = Curva(b, plan, N0)
        L, d = riel.width, -.07
        riel.box(NEGRO, 0, L, y+.97, y+1.02, d-.03, d+.03, None, True)
        riel.box(NEGRO, 0, L, y+.08, y+.11, d-.015, d+.015, None, True)
        riel.box(NEGRO, 0, L, y+.8, y+.82, d-.012, d+.012, None, True)
        n = round(L/.46)
        for i in range(n):
            c, m = L*(i+.5)/n, L/n
            riel.barra(NEGRO, c-m/2+.012, y+.1, y+.98, d, .022)
            riel.barra(NEGRO, c, y+.1, y+.82, d, .014)
            # Lyre: two mirrored scrolls that meet at the foot.
            for g in (-1, 1):
                riel.cinta(NEGRO, [(c+g*x, y+v) for x, v in ((.01, .13), (.09, .2), (.16, .34), (.15, .48), (.08, .58), (.05, .68), (.09, .76), (.15, .74), (.15, .66), (.11, .65))], .018, d+.012)
        for u in (.02,):
            f.box(NEGRO, u, u+.04, y+.97, y+1.02, 0, R-.06, f.near, True)
            for e in reparto(.15, R-.2, .16):
                f.barra(NEGRO, u+.02, y, y+.98, e)
        este.box(NEGRO, prof-.04, prof, y+.97, y+1.02, 0, Le-.06, este.near, True)
        este.barra(NEGRO, prof-.02, y, y+.98, .2)
        f.abanico(NEGRO, .04, .3, y+.95, 1.25, -8, 92, 15, (.5, .75))
        # Tall white French doors under stucco hoods with a leafy broken crest.
        for k, t in enumerate((.22, .52, .8)):
            c = W*t
            a, e, _ = f.puerta(c, 1.2, y+3.0 if y == y1 else y+2.65, 0, y+.03, blanco, 'glazed', 2, .7 if y == y1 else .5, .22, ('Glass', '8fa09f'), umbral=None)
            h = y+3.0 if y == y1 else y+2.65
            f.casing(blanco, a, e, y+.03, h, 0, .08, .04, sill=False)
            v = h+.16
            for s, (alto, sale) in enumerate(((.05, .1), (.05, .17), (.04, .23))):
                f.box(blanco, a-.14-.03*s, e+.14+.03*s, v, v+alto, 0, sale, f.near)
                v += alto
            if y == y1:
                cresta = [(c-.56, 0), (c-.5, .1), (c-.4, .09), (c-.34, .19), (c-.24, .17), (c-.17, .29), (c-.08, .26), (c-.05, .37), (c+.05, .37), (c+.08, .26),
                          (c+.17, .29), (c+.24, .17), (c+.34, .19), (c+.4, .09), (c+.5, .1), (c+.56, 0)]
                f.near.face(blanco, *[f.at(x, v+z, .1) for x, z in cresta])
                for p, q in zip(cresta, cresta[1:]):
                    f.near.face(tono(blanco, .88), f.at(p[0], v+p[1], .1), f.at(q[0], v+q[1], .1), f.at(q[0], v+q[1], 0), f.at(p[0], v+p[1], 0))
                f.near.face(tono(blanco, .84), *[f.at(c+.1*cos(z), v+.14+.08*sin(z), .115) for z in (0, 1, 2, 3, 4, 5)])
        for t in (.37, .66):
            if y == y1:
                for z in (0, .34):
                    f.near.post(C('4a3a34'), f.at(W*t+z*.6, 0, .1)[:2], f.at(W*t+z*.6, 0, .1)[:2], N0+y+1.45-z, N0+y+1.75-z, .05, .13, 7)
                    f.mata(W*t+z*.6, y+1.72-z, .1, .2, 6)
            else:
                f.farol(W*t, y+1.9)
    o = f.at(W*.36, y1+2.35, .3)
    for i in range(12):
        s, z = 2*pi*i/12, 2*pi*(i+1)/12
        f.near.face(C('dcdcd8'), f.at(W*.36, y1+2.35, .22), f.at(W*.36+.3*cos(s), y1+2.35+.3*sin(s), .34), f.at(W*.36+.3*cos(z), y1+2.35+.3*sin(z), .34))
    f.fleje(NEGRO, W*.36, [(0, y1+2.2), (.22, y1+2.35)], .03)
    for u in (1.3, 3.9, 5.1, 7.4, 8.6, 10.9):
        f.maceta(u, y2, .66, .15, .28, .75, 18)
    for u in (3.9, 8.3):
        f.maceta(u, y1, .66, .15, .28, .55, 13)
    f.muro(ocre, y1-.9, y2-.9, hueco=.22)
    f.muro(ocre, y2-.9, 12.6, hueco=.22)
    f.chorreo(.35, 8.0, 1.5, .3, C('b87f34'))
    # Dark tile lean-to over the top balcony and the cream strip above.
    teja = G('6e4a3c', 'teja')
    f.leanto(teja, .02, W+Le-.05, 12.72, teja_y, 0, 1.25)
    f.bocatejas(teja, .05, W+Le-.08, teja_y, 1.25, .376, .22)
    f.canes(C('6b4a35'), .15, W+.3, teja_y-.08, .02, 1.18, .376, .58, .06, .1)
    f.box(C('e6d3a0'), 0, W, 12.6, 13.0, -.5, .04)
    f.box(blanco, 0, W, 13.0, 13.08, -.52, .1, back=True)
    # Attic, set back from the plaza, with five pairs of sash windows.
    atico = Cara(b.core, b.near, f.at(W, 0, -.5)[:2], f.at(0, 0, -.5)[:2], N0).listo(b)
    for i in range(5):
        c = W*(i+.5)/5
        for g in (-.5, .5):
            atico.vano(c+g*.88, .78, 13.45, 14.72, 1, 2, blanco, ('Glass', '55666a'), .14)
        atico.casing(blanco, c-.84, c+.84, 13.45, 14.72, 0, .07, .035)
    atico.muro(amarillo, 13.0, 15.1, hueco=.14)
    atico.cornice(blanco, 15.0, steps=((.08, .08), (.09, .2)))
    for i in (0, 1):
        g = b.edges[i]
        A = (este, norte)[1-i]
        if A is este:
            for c in (1.5, 3.4):
                for z in (-.42, .42):
                    A.vano(c+z, .74, 13.45, 14.72, 1, 2, blanco, ('Glass', '55666a'), .14)
                A.casing(blanco, c-.8, c+.8, 13.45, 14.72, 0, .07, .035)
            for c in (6.4, 10.6):
                for y in (5.7, 9.9):
                    A.vano(c, .85, y, y+1.25, 2, 2, C('d9d3c2'), DARK, .2, sill=blanco)
                    A.grille(c-.42, c+.42, y, y+1.25, 0, .07, NEGRO, .12)
                    A.chorreo(c-.1, y-.1, 1.4, .4, C('93601f'))
            A.puerta(8.2, 1.0, 2.35, 0, None, C('4a3a2c'), 'plank', 1, 0, .22)
            A.vano(11.6, .8, 1.5, 2.4, 2, 1, C('d9d3c2'), DARK, .2)
            A.grille(11.2, 12.0, 1.5, 2.4, 0, .07, NEGRO, .12)
            A.muro(sombra, b.base, y1-.9, hueco=.22)
            A.muro(sombra, y1-.9, 12.9, hueco=.2)
            A.muro(amarillo, 12.9, 15.1, .5, None, .14)
            A.box(C('e6d3a0'), .02, A.width, 12.85, 13.0, 0, .05)
            A.cornice(blanco, 15.0, .45, None, steps=((.08, .08), (.09, .2)))
            A.parche(.2, 2.2, -.1, .75, C('c29b66'))
            A.parche(.5, 1.5, .05, .5, C('a99f8c'), .02)
            A.parche(4.6, 7.3, -.6, .6, tono(sombra, .93))
            A.parche(9.0, 13.8, -.8, .5, tono(sombra, .9))
            A.placa(C('e4e3dd'), .75, 1.3, 2.9, 3.1, 0, C('9a9a96'), .02)
            A.bajante(C('c9c2b2'), 5.1, -.4, 12.8)
            A.bajante(('Metal', '5a5d5e'), 12.9, -.4, 9.5, .035, .05)
            A.cooler(7.0, 7.4)
            A.cable([(2.0, 3.35, .03), (6.0, 3.3, .03), (13.9, 3.4, .03)], .012)
            A.chorreo(3.1, 8.3, 2.4, .7, C('9c6823'))
            A.chorreo(9.1, 12.7, 2.9, .9, C('9c6823'))
        else:
            gris = C('b39a72')
            for c in (3.3, 8.9):
                for y in (5.6, 9.7):
                    A.vano(c, .9, y, y+1.2, 2, 2, C('cfc8b6'), DARK, .2, sill=tono(gris, .85))
                    A.chorreo(c, y-.1, 1.5, .5, C('9a845f'))
            A.vano(6.1, .55, 7.6, 8.2, 1, 1, C('cfc8b6'), DARK, .2)
            A.vano(6.1, .55, 11.7, 12.3, 1, 1, C('cfc8b6'), DARK, .2)
            A.desconchado(5.5, 6.75, 2.85, 3.65, C('98563f'), C('a8977c'), gris)
            A.muro(gris, b.base, y1, hueco=.2)
            A.muro(gris, y1, 8.9, hueco=.2)
            A.muro(gris, 8.9, 13.0, hueco=.2)
            A.muro(tono(amarillo, .9), 13.0, 15.1)
            A.parche(.6, 5.4, -.9, 1.5, tono(gris, .95))
            A.parche(6.2, 12.0, -.9, .9, tono(gris, .92))
            A.bajante(C('c9c2b2'), 5.1, A.zapata(C('c9c2b2'), 5.1), 12.9)
            A.bajante(C('c9c2b2'), 7.15, A.zapata(C('c9c2b2'), 7.15, .035, .05), 8.3, .035, .05)
            A.cooler(9.9, 6.9)
            A.cornice(blanco, 15.0, steps=((.08, .08), (.09, .2)))
    o = b.front(3)
    o.floor = N0
    o.quad(sombra, 0, o.width, b.base, 12.6)
    o.quad(tono(amarillo, .94), 0, o.width, 12.6, 15.1)
    o.chorreo(9.0, 15.0, 1.8, .7, C('cbb06f'))
    # Hipped roof over the attic, with the grey patch and skylight of 2018.
    cubierta = b.shape.difference(b.zona(f, -.5, W+.5, .5, -.5))
    oscura, k = G('5b4046', 'teja'), .24
    alero = b.zona(f, -.0, W+.3, -.18, -14.5).union(cubierta)
    alero = alero.intersection(union_all([cubierta, b.zona(f, 0, W+.3, -.1, -14.45)])).difference(scene.footprints['w1273934775'].buffer(-.02))
    medios = [(atico, 15.17+.32*k, k, oscura), (este, 15.17+.3*k, k, oscura), (norte, 15.17+.25*k, k, tono(oscura, .95)), (o, 15.17, k, tono(oscura, 1.05))]
    alto = b.cubre(alero, medios, soffit=blanco, fascia=blanco, cuerpo=cubierta, cap=tono(oscura, .85))
    atico.bocatejas(oscura, .1, W, 15.17, .32, k, .22, .35)
    def hoja(color, u0, u1, d0, d1, sube):
        pts = [norte.at(u, 0, d)[:2] for u, d in ((u1, d0), (u0, d0), (u0, d1), (u1, d1))]
        b.near.face(color, *[(*q, alto(*q)+sube) for q in pts], uv=[(u1, 0), (u0, 0), (u0, d0-d1), (u1, d0-d1)])
    hoja(G('b9bdb8', 'zinc'), 4.2, 7.0, -.4, -3.9, .04)
    hoja(('Glass', '7f9298'), 5.0, 5.9, -1.5, -2.6, .1)
    hoja(G('b0624a', 'teja'), 2.9, 4.0, -.8, -2.6, .04)


# 8. Health centre on one tall storey ----------------------------------------------
def centro_de_salud():
    b = Casa('w301268937', 'Centro de salud', C('dcdcd6'), 5)
    L0 = 14.75
    s, o, c0 = b.calle(5, L0), b.calle(1, L0), b.calle(0, L0)
    b.floor = L0
    blanco, verde, W, Wo = C('dcdcd6'), C('2f6f66'), s.width, o.width
    base = b.fondo-L0
    reja = ('Metal', '26292b')
    def zocalo(m, u0, u1, alza=1.2):
        """Painted dado that climbs with the sidewalk."""
        for a, e in zip(reparto(u0, u1, 1.6), reparto(u0, u1, 1.6)[1:]):
            libres = m.libres(a, e, 0, max(m.acera(a), m.acera(e))+.9)
            for p, q in libres:
                yp, yq = m.acera(p)+alza, m.acera(q)+alza
                m.cara(m.part, verde, [m.at(q, base, .02), m.at(p, base, .02), m.at(p, yp, .02), m.at(q, yq, .02)])
                m.cara(m.near, tono(verde, .8), [m.at(q, yq, 0), m.at(q, yq, .02), m.at(p, yp, .02), m.at(p, yp, 0)])
                m.cinta(tono(verde, 1.25), [(p, yp-.55), (q, yq-.55)], .02, .026)
    def marquesina(m, c, w, y, sale):
        """Concrete canopy whose ends step down like corbels."""
        m.box(blanco, c-w/2, c+w/2, y, y+.14, 0, sale)
        pts = [(0, y), (sale-.04, y), (sale-.04, y-.08), (sale*.74, y-.08), (sale*.74, y-.2), (sale*.5, y-.2), (sale*.5, y-.32), (sale*.27, y-.32), (sale*.27, y-.44), (0, y-.44)]
        for u in (c-w/2, c+w/2-.2):
            m.perfil(tono(blanco, .96), u, u+.2, pts)
        m.chorreo(c+rng.choice((-1, 1))*rng.uniform(.97, 1.12), y-.46, rng.uniform(.3, .7), .25, C('c2c2b9'))
    vanos = (6.1, 11.8, 17.7, 22.6, 27.3, 32.2)
    for i, c in enumerate(vanos):
        a, e = c-.7, c+.7
        entrada = i == 5
        y0 = max(s.acera(a), s.acera(e))+.12 if entrada else s.acera(c)+1.35
        sp, sube = 2.55, .68
        s.abre(a, e, y0, sp, sube)
        s.fill(HUECO, a, e, y0, sp, sube, -.28)
        if entrada:
            s.door(a, e, y0, sp, 0, .28, C('3a4a47'), 2, 'glazed')
            s.grada(a, e, y0, .28, C('8d8b84'))
        else:
            for u in (a, c-.03, e-.06):
                s.box(C('55605e'), u, u+.06, y0, sp+.1, -.28, -.23, s.near)
            s.box(C('55605e'), a, e, (y0+sp)/2, (y0+sp)/2+.05, -.28, -.23, s.near)
            s.box(tono(blanco, .9), a-.05, e+.05, y0-.07, y0, -.2, .05)
            s.chorreo(c+.3, y0-.08, .5, .3, C('c6c6bd'))
        for j in range(11):
            u = a+.04+(e-a-.08)*j/10
            s.barra(reja, u, y0, sp+sube*.97*max(0, 1-((u-c)/.7)**2)**.5, .03, .018)
        for v in (y0+.15, (y0+sp)/2, sp):
            s.box(reja, a, e, v, v+.03, .015, .045, s.near, True)
        marquesina(s, c, 2.7, 3.6, .9)
        if i in (0, 2, 4):
            s.box(C('3b3a38'), c-.35, c+.35, 3.74, 4.2, .05, .75, s.near, True)
            s.box(C('6b6a66'), c-.28, c+.28, 3.8, 4.14, .75, .77, s.near)
        else:
            s.cooler(c-.1, 3.76, .1)
    s.muro(blanco, base, 4.2, .9, hueco=.28)
    zocalo(s, 1.5, W)
    def moldura(m, u0, u1, y, alto, sale):
        """One large hollow curve between two fillets below and two above."""
        h, d = alto*.5, sale*.62
        hueca = [(sale*.24+d*(1-cos(pi/2*i/7)), y+alto*.2+h*sin(pi/2*i/7)) for i in range(8)]
        m.perfil(blanco, u0, u1, [(0, y), (sale*.12, y), (sale*.12, y+alto*.12), (sale*.24, y+alto*.12), *hueca,
                                  (sale*.92, y+alto*.7), (sale*.92, y+alto*.78), (sale, y+alto*.78), (sale, y+alto), (0, y+alto)], m.part)
    moldura(s, .9, W, 4.08, .64, .38)
    for u in (8.9, 14.8, 20.2, 24.9, 29.7):
        s.chorreo(u, 4.07, rng.uniform(.6, 1.5), rng.uniform(.3, .6), C('c9c9c0'))
    s.cable([(1.42, 3.95, .05), (9, 3.9, .05), (19.5, 3.95, .05), (29, 3.9, .05), (W, 4.0, .05)], .01)
    # Oval blank sign on a wrought-iron hanger between the fourth and fifth openings.
    u = 25.0
    ovalo = [(u-.34*cos(2*pi*i/16), 2.1+.52*sin(2*pi*i/16)) for i in range(16)]
    s.near.face(C('c9cfcb'), *[s.at(*p, .07) for p in ovalo[::-1]])
    s.cinta(reja, ovalo, .05, .08, cerrar=True)
    for g in (-1, 1):
        s.cinta(reja, [(u+g*(.05+.16*sin(i*.7)*(1-i*.06)), 2.75+.16*(1-cos(i*.7))*(1-i*.06)) for i in range(9)], .022, .06)
        s.cinta(reja, [(u+g*(.05+.12*sin(i*.7)*(1-i*.06)), 1.48-.12*(1-cos(i*.7))*(1-i*.06)) for i in range(9)], .022, .06)
    # Calle 8: a blind canopy on long struts over a walled-up opening.
    c = Wo*.4
    marquesina(o, c, 2.6, 3.35, 1.0)
    for u in (c-1.15, c+1.15):
        for p, q in zip([(.02, 1.95), (.9, 3.3)], [(.9, 3.3)]):
            n = (-(q[1]-p[1]), q[0]-p[0])
            z = hypot(*n)
            n = (n[0]/z*.045, n[1]/z*.045)
            o.perfil(C('d3d6d4'), u-.045, u+.045, [(p[0]-n[0], p[1]-n[1]), (p[0]+n[0], p[1]+n[1]), (q[0]+n[0], q[1]+n[1]), (q[0]-n[0], q[1]-n[1])])
    o.cinta(tono(blanco, .84), [(c-.75, base+.9), (c-.75, 2.85), (c+.75, 2.85), (c+.75, base+.9)], .03, .008)
    o.cinta(tono(blanco, .88), [(Wo*.68, 1.9), (Wo*.68, 2.6), (Wo*.68+.7, 2.6), (Wo*.68+.7, 1.9)], .025, .008)
    o.muro(blanco, base, 4.5)
    o.box(blanco, .05, .5, base, 4.2, 0, .1)
    o.box(blanco, 0, .58, 4.2, 4.4, 0, .17)
    zocalo(o, .5, Wo-.8)
    o.box(verde, .05, .5, base, o.acera(.3)+1.2, .1, .115)
    o.bajante(C('c8cbc8'), .72, -.1, 4.3, .045, .07)
    moldura(o, 0, Wo-.55, 4.28, .46, .32)
    for u, h in ((1.6, 1.6), (6.0, 1.1), (7.3, 1.9)):
        o.chorreo(u, 4.3, h, .5, C('c4c5bd'))
    o.parche(5.6, 7.1, 1.5, 2.3, C('cfcfc7'))
    # Rounded corner drum, higher than both walls.
    A, B = o.at(Wo-.55, 0, .12)[:2], s.at(.55, 0, .12)[:2]
    cuerda, flecha = dist(A, B), .82
    r = cuerda**2/8/flecha+flecha/2
    a = axis(A, B)
    M = ((A[0]+B[0])/2, (A[1]+B[1])/2)
    n = (-a[1], a[0])
    centro = (M[0]-n[0]*(r-flecha), M[1]-n[1]*(r-flecha))
    medio = atan2(cuerda/2, r-flecha)
    pts = []
    for i in range(17):
        t = -medio+2*medio*i/16
        pts.append((centro[0]+n[0]*r*cos(t)+a[0]*r*sin(t), centro[1]+n[1]*r*cos(t)+a[1]*r*sin(t)))
    tambor = Curva(b, pts, L0, b.core)
    T = tambor.width
    planta = Polygon([*pts, s.at(.55, 0, -1.0)[:2], o.at(Wo-.55, 0, -1.0)[:2]]).buffer(0)
    b.prisma(blanco, planta, b.fondo, L0+5.75, tapa=C('b5b4ad'))
    # The drum ends in a deep recess, then a wide pilaster stands in front of the plaza wall.
    R0, R1, P1, HO, PR = .55, .9, 1.4, -.3, .22
    sombra = tono(blanco, .7)
    s.quad(sombra, R0-.05, R1, base, 4.74, HO)
    s.box(sombra, R0, R1, 4.6, 4.74, HO, .02)
    s.box(blanco, R1, P1, base, 4.72, HO, PR)
    # Grime and deep shade on the cheeks of the recess.
    b.near.face(tono(blanco, .8), s.at(R1-.006, base, HO), s.at(R1-.006, base, PR), s.at(R1-.006, 4.0, PR), s.at(R1-.006, 4.0, HO))
    b.near.face(sombra, s.at(R0+.006, base, .1), s.at(R0+.006, base, HO), s.at(R0+.006, 4.7, HO), s.at(R0+.006, 4.7, .1))
    capitel = [(PR+.2*(1-cos(pi/2*i/6)), 4.0+.62*sin(pi/2*i/6)) for i in range(7)]
    s.perfil(blanco, R1-.01, P1+.01, [(PR-.02, 4.0), *capitel, (PR+.2, 4.73), (PR-.02, 4.73)])
    s.box(blanco, R1-.02, P1+.02, 3.93, 4.0, HO, PR+.035, s.near)
    # One continuous dado from Calle 8 round the drum, the recess and the pilaster.
    en_o = [(Wo-.8, 0), (Wo-.55, 0)]
    en_s = [(R0, HO), (R1, HO), (R1, PR), (P1, PR), (P1, 0), (1.5, 0)]
    vuelta = [o.at(u, 0, d)[:2] for u, d in en_o]+pts+[s.at(u, 0, d)[:2] for u, d in en_s]
    altos = [o.acera(u) for u, _ in en_o]+[tambor.acera(u) for u in tambor.cortes]+[s.acera(u) for u, _ in en_s]
    banda = Curva(b, vuelta, L0, b.core)
    for k, (p, q) in enumerate(zip(banda.cortes, banda.cortes[1:])):
        def punto(i, g, y):
            g = (banda.normales[i][0]*g, banda.normales[i][1]*g)
            return (vuelta[i][0]+g[0], vuelta[i][1]+g[1], L0+y)
        yp, yq = altos[k]+1.2, altos[k+1]+1.2
        oscuro = {len(pts)+1: .62, len(pts)+2: .58, len(pts)+3: .74}.get(k, 1)
        banda.cara(b.core, tono(verde, oscuro), [punto(k+1, .02, base), punto(k, .02, base), punto(k, .02, yp), punto(k+1, .02, yq)])
        banda.cara(b.near, tono(verde, .8), [punto(k+1, 0, yq), punto(k+1, .02, yq), punto(k, .02, yp), punto(k, 0, yp)])
        banda.cara(b.near, tono(verde, 1.25*oscuro), [punto(k+1, .026, yq-.56), punto(k, .026, yp-.56), punto(k, .026, yp-.54), punto(k+1, .026, yq-.54)])
    # Thin curved canopy with pointed ends, a blind half round above, a bold cornice.
    for (p, q) in tambor.tramos(.15, T-.15):
        d0, d1 = [.85*sin(pi*(u-.15)/(T-.3))**.6+.01 if .15 < u < T-.15 else .01 for u in (p, q)]
        for lado, y in ((1, 3.72), (0, 3.6)):
            v = [tambor.at(q, y, d1), tambor.at(p, y, d0), tambor.at(p, y, 0), tambor.at(q, y, 0)]
            tambor.cara(b.core, blanco, v if lado else v[::-1])
        tambor.cara(b.core, tono(blanco, 1.04), [tambor.at(q, 3.6, d1), tambor.at(p, 3.6, d0), tambor.at(p, 3.72, d0), tambor.at(q, 3.72, d1)])
    c = T/2
    for rr, w, d in ((1.3, .07, .03), (1.14, .03, .015)):
        tambor.cinta(tono(blanco, .93 if w > .05 else .85), [(c-rr*cos(pi*i/16), 3.74+rr*.88*sin(pi*i/16)) for i in range(17)], w, d)
    y = 5.05
    for h, sale in ((.1, .07), (.12, .16), (.2, .29)):
        tambor.box(blanco, 0, T, y, y+h, -.05, sale, b.near)
        y += h
    tambor.box(tono(blanco, .97), .1, T-.1, y, 5.78, -.05, .03)
    tambor.placa(C('2e2c2a'), T-.95, T-.55, 1.75, 2.05, 0, C('5a5752'), .02)
    for u, h in ((.7, 1.3), (1.9, .8), (3.0, 1.5)):
        tambor.chorreo(u, 5.0, h, .4, C('c6c6bd'))
    tambor.mata(T-.35, 5.8, -.15, .5, 16)
    # Long low sheet roof that falls to both streets and meets the taller walls behind.
    chapa = G('94434f', 'zinc')
    forma = union_all([b.shape, b.zona(s, .6, W-.02, .42, -.2), b.zona(o, .02, Wo-.6, .38, -.2)]).difference(planta.buffer(.02))
    forma = max(polygons(forma), key=lambda p: p.area)
    alto = b.cubre(forma, [(s, 4.74, .05, chapa), (o, 4.78, .09, tono(chapa, .94))], soffit=tono(blanco, .7), fascia=('Metal', '8f9496'), grosor=.06, cap=tono(chapa, .8))
    for i, u in enumerate((4.6, 9.4, 13.9, 18.3, 23.0, 27.6, 31.8)):
        x, z = s.at(u, 0, -2.3-(i % 2)*.5)[:2]
        h = alto(x, z)
        b.near.post(C('d9dad5'), (x, z), (x, z), h-.05, h+.28, .13, .13, 8, False)
        b.near.post(C('e6e7e2'), (x, z), (x, z), h+.26, h+.44, .3, .1, 10)
    def hoja(color, u0, u1, d0, d1, sube=.03):
        q = [s.at(u, 0, d)[:2] for u, d in ((u1, d0), (u0, d0), (u0, d1), (u1, d1))]
        b.near.face(color, *[(*p, alto(*p)+sube) for p in q], uv=[(u1, 0), (u0, 0), (u0, d0-d1), (u1, d0-d1)])
    hoja(G('7b5a48', 'teja'), 1.9, 4.0, .44, -3.4, .05)
    hoja(G('8b3f4a', 'zinc'), 12.2, 14.0, -3.8, -9.6)
    hoja(G('9b4853', 'zinc'), 20.5, 21.4, .4, -6.5)
    hoja(G('8d4a56', 'zinc'), 28.9, 30.6, -4.4, -10.0)
    # Three open courses of old barrel tile on the sheet, and bent sheet ends beside the drum.
    for d in (.42, -.02, -.46):
        s.bocatejas(G('7d4f3c', 'teja'), 1.95, 3.95, 4.79-.05*d, d, .05, .24, .5)
    for u0, u1, punta, fin in ((.62, .98, .24, -.7), (1.12, 1.62, .15, -.9)):
        lomo = [(.47, punta), (.36, punta*.45), (.2, .03), (fin, .03)]
        linea = [(d, 4.745-.05*d+h) for d, h in lomo]
        s.perfil(('Metal', '4a3f3e'), u0, u1, linea+[(d+.012, v+.018) for d, v in linea[::-1]])
    s.mata(W-9.5, 5.55, -9.6, 1.3, 46)
    s.mata(W-8.7, 5.5, -9.7, 1.0, 34)
    for i in (2, 3, 4):
        g = b.front(i)
        g.quad(blanco, 0, g.width, b.base, 4.6)
        g.remate(blanco, 4.6, alto)


def limpiar():
    """Drop repeated corners and slivers that clipping leaves behind."""
    for part in scene.parts:
        caras = []
        for color, pts, uv in part.faces:
            i = [k for k, p in enumerate(pts) if dist(p, pts[k-1]) > 2e-3]
            while len(i) > 3:
                # A corner on a straight edge adds only an empty triangle.
                mal = next((k for k in range(len(i)) if area(pts[i[k-1]], pts[i[k]], pts[i[(k+1) % len(i)]]) < 2e-5), None)
                if mal is None:
                    break
                i.pop(mal)
            if len(i) > 3 or len(i) == 3 and area(*[pts[k] for k in i]) > 2e-6:
                caras.append((color, tuple(pts[k] for k in i), uv and [uv[k] for k in i]))
        part.faces = caras


def area(p, q, r):
    a, b = [q[k]-p[k] for k in range(3)], [r[k]-p[k] for k in range(3)]
    return hypot(a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])/2


for modelar in (edificio_blanco, casa_gris, edificio_amarillo, casa_celeste, casa_galerias, casa_esquina, casa_naranja, centro_de_salud):
    modelar()
limpiar()
assert set(scene.plan['replaces']) == {p.name.rsplit(' · ', 1)[1] for p in scene.parts if p.collection == 'Edificios' and p.faces}
if __name__ == '__main__':
    lejos = {}
    for part in scene.parts:
        if not part.name.startswith('Near '):
            for color, pts, _ in part.faces:
                k = part.name[:18], color[1]
                lejos[k] = lejos.get(k, 0)+len(pts)-2
    print(sorted(((v, k) for k, v in lejos.items()), reverse=True)[:26])
    scene.build('street fronts', 190000, 9000, 18)
