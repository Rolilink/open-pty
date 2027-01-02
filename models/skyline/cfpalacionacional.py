# SPDX-License-Identifier: GPL-3.0-or-later
"""Casco Antiguo · Palacio Nacional y Teatro Nacional.

Mapped: one outline and its building parts (theatre, porticoes, stage tower,
palace wings and court) come from OpenStreetMap. Observed in open Mapillary
captures (2015 to 2024) and Wikimedia Commons photographs (2009 to 2018): the
theatre front, both porticoes and the roofs of the theatre, and every street
wall of the palace. Colours follow the white theatre of 2024.
Heights, bays and depths are scaled against the mapped widths, so they are
estimates. Inferred: the base and door leaves of the palace's west centre, the
north half of the east portico, the south side of the stage tower, roofs after
2018, and the court roof's exact form.
The map terrain falls about six metres across this block, far more than the
real pavement. The theatre therefore stands 2.85 m below the palace, on a
podium with more steps than in reality, and the palace plinth grows to the east.
The stage tower follows the palace, so that its cornice clears the palace
parapet; it rises higher over the auditorium than in reality.
Signs, medallions and arms are blank shapes.
"""
from math import ceil, cos, dist, hypot, pi, sin, tau, asin
from pathlib import Path
import sys

from shapely import LineString, Point, Polygon, box, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, polygons, shift
from casco_kit import Front, arc, shade

scene = Scene(__file__, 1598)
rng = scene.rng
REF = 'w140348512'
C = lambda h: ('Concrete', h)
M = lambda h: ('Metal', h)
V = lambda h: ('Glass', h)
G = lambda h, f='plain': ('Ground', h, f)
ALTO, BAJO, MOLDE = C('e6e1d6'), C('d8c39b'), C('e0cfab')
MOHO, SUCIO = C('6b675b'), C('b9b2a0')
HOJA_P, VIDRIO = C('4b4641'), V('2b3437')
BLANCO, SOMBRA, AZUL = C('e8e6e1'), C('d3d1cb'), C('8b93a0')
PUERTA_T, NEGRO, HIERRO = C('2a1c17'), M('232a27'), M('2b2e2a')
GLOBO, LATON = V('e9e7dc'), M('a88d4e')
ROJO, GRANATE = G('a8323a', 'zinc'), G('9c2f3b', 'zinc')
MARMOL, PIEDRA = C('d9d5ca'), C('a9a598')
VERDES = ('3f6b2e', '55833a', '2f5526', '6a9645')
P0, T0 = 8.6, 5.75                # palace and theatre datum, metres in the map
FONDO = .66                      # simple core behind the composed walls


# Plan helpers, adapted from cfplazamayor.py -----------------------------------
def triangulos(shape):
    for poly in polygons(shape):
        for tri in get_parts(constrained_delaunay_triangles(poly)):
            p, q, r = tri.exterior.coords[:3]
            k = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(k) > 2e-4:
                yield (p, q, r) if k > 0 else (p, r, q)


def tapa(part, color, shape, h, abajo=False):
    """Level face, or any height function (x, z)."""
    h = h if callable(h) else (lambda x, z, v=h: v)
    for t in triangulos(shape):
        part.face(color, *[(*p, h(*p)) for p in (t[::-1] if abajo else t)])


def losa(part, color, shape, y0, y1, canto=None, debajo=True):
    """Level slab of any outline, in absolute heights."""
    tapa(part, color, shape, y1)
    if debajo:
        tapa(part, color, shape, y0, True)
    for poly in polygons(shape):
        ring = list(orient(poly, 1).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            if dist(a, b) > .01:
                part.face(canto or color, (*a, y0), (*b, y0), (*b, y1), (*a, y1))


def faldon(part, color, pts, bajo=None):
    """Sheet roof plane from (x, z, h) corners. The first two are the eave."""
    (x, z, h), b = pts[0], pts[1]
    a = axis(pts[0][:2], b[:2])
    uv = [((p[0]-x)*a[0]+(p[1]-z)*a[1], hypot((p[1]-z)*a[0]-(p[0]-x)*a[1], p[2]-h)) for p in pts]
    part.face(color, *pts, uv=uv)
    if bajo:
        part.face(bajo, *[(p[0], p[1], p[2]-.1) for p in reversed(pts)])
        for p, q in zip(pts, pts[1:]+pts[:1]):
            part.face(bajo, (*p[:2], p[2]-.1), (*q[:2], q[2]-.1), q, p)


def arco(u0, u1, y0, spring, rise=None, n=10):
    return [(u0, y0)]+arc(u0, u1, spring, (u1-u0)/2 if rise is None else rise, n)+[(u1, y0)]


def rect(u0, u1, y0, y1):
    return [(u0, y0), (u0, y1), (u1, y1), (u1, y0)]


def orla(pts, w, abierta=True):
    """Band of width w round an opening. abierta leaves the foot open."""
    hole = Polygon(pts)
    a, y, b, top = hole.bounds
    band = hole.buffer(w, join_style='mitre', mitre_limit=2).difference(hole)
    return band.intersection(box(a-w-1, y+.004, b+w+1, top+w+1)) if abierta else band


class Muro(Front):
    """Composed wall. Shapes are (u, y) points in any order of turn."""
    fondo = None

    def cota(self, u, d=.6):
        """Sidewalk height beside the wall, over the datum."""
        return scene.walk_y(*self.at(u, 0, d)[:2])-self.floor

    def poly(self, color, pts, d=0, part=None):
        pts = [p for i, p in enumerate(pts) if dist(p, pts[i-1]) > 1e-4]
        if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1])) > 0:
            pts = pts[::-1]
        (part or self.part).face(color, *[self.at(u, y, d) for u, y in pts])

    def relieve(self, color, shape, d0, d1, part=None, lados=True, atras=False):
        """Raised flat ornament from a shape or a list of points."""
        part = part or self.near
        shape = shape if hasattr(shape, 'geom_type') else Polygon(shape).buffer(0)
        for poly in polygons(shape):
            simple = not poly.interiors and len(poly.exterior.coords) < 6 and abs(poly.convex_hull.area-poly.area) < 1e-6
            for t in ([list(poly.exterior.coords)[:-1]] if simple else [list(t) for t in triangulos(poly)]):
                self.poly(color, t, d1, part)
                if atras:
                    k = len(part.faces)
                    self.poly(color, t, d0, part)
                    c, pts, uv = part.faces[k]
                    part.faces[k] = (c, tuple(reversed(pts)), uv)
            if lados:
                o = orient(poly, -1)
                for ring in (o.exterior, *o.interiors):
                    pts = list(ring.coords)
                    for p, q in zip(pts, pts[1:]):
                        if dist(p, q) > .004:
                            part.face(color, self.at(*p, d0), self.at(*q, d0), self.at(*q, d1), self.at(*p, d1))

    def pared(self, color, pts, huecos=(), d=0, reveal=.3, jamb=None, part=None, lejos=True):
        """Wall panel with openings of any outline, their reveals and far windows on the core."""
        part = part or self.part
        rings = [Polygon(h).buffer(0) for h in huecos]
        shape = Polygon(pts).buffer(0)
        for t in triangulos(shape.difference(union_all(rings)) if rings else shape):
            self.poly(color, list(t), d, part)
        for r in rings:
            ring = list(orient(r, -1).exterior.coords)
            for p, q in zip(ring, ring[1:]):
                if dist(p, q) > .004:
                    part.face(jamb or color, self.at(*p, d), self.at(*q, d), self.at(*q, d-reveal), self.at(*p, d-reveal))
            if lejos and self.fondo:
                a, b, c, e = r.bounds
                self.quad(VIDRIO, a, c, b, e, .02-FONDO, self.fondo)

    def perfil(self, color, u0, u1, pts, part=None, tapas=True, colores=None, esq=(0, 0)):
        """Solid with a side profile of (d, y) points, from top to bottom along its outside.
        esq mitres an end: 1 at an outer corner, -1 at an inner one."""
        part = part or self.near
        L, R = (lambda d: u0-esq[0]*d), (lambda d: u1+esq[1]*d)
        for i, ((a, y), (b, z)) in enumerate(zip(pts, pts[1:])):
            part.face(colores[i] if colores else color, self.at(R(b), z, b), self.at(L(b), z, b), self.at(L(a), y, a), self.at(R(a), y, a))
        if tapas:
            for u, k, e in ((u1, 1, esq[1]), (u0, -1, esq[0])):
                if not e:
                    part.face(color, *[self.at(u, y, d) for d, y in pts][::k])

    def resalte(self, color, u0, u1, y0, y1, d, esq=(0, 0), part=None):
        """Flat projecting block. esq mitres an end with the block round the corner."""
        self.perfil(color, u0, u1, [(0, y1), (d, y1), (d, y0), (0, y0)], part, esq=esq)

    def voluta(self, color, u, w, y, h, out, part=None, d=0):
        """Scroll bracket centred on u with its top at y."""
        s = [(0, 0), (1, 0), (1.04, -.16), (.94, -.36), (.66, -.42), (.5, -.58), (.44, -.84), (.3, -1), (0, -1)]
        self.perfil(color, u-w/2, u+w/2, [(d+a*out, y+b*h) for a, b in s], part)

    def disco(self, color, u, y, r, d0, d1, n=10, ry=None, part=None):
        self.relieve(color, [(u+r*cos(tau*i/n), y+(ry or r)*sin(tau*i/n)) for i in range(n)], d0, d1, part)

    def raya(self, color, a, b, w, d, part=None):
        L = dist(a, b)
        s = (-(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2)
        self.poly(color, [(a[0]-s[0], a[1]-s[1]), (a[0]+s[0], a[1]+s[1]), (b[0]+s[0], b[1]+s[1]), (b[0]-s[0], b[1]-s[1])], d, part or self.near)

    def abanico(self, color, u0, u1, y, e, rayos=4, cubo=.3, w=.035):
        """Radial bars and a half-round hub in an arched head."""
        c, r = (u0+u1)/2, (u1-u0)/2
        for i in range(1, rayos+1):
            t = pi*i/(rayos+1)
            self.raya(color, (c-r*cubo*cos(t), y+r*cubo*sin(t)), (c-r*.98*cos(t), y+r*.98*sin(t)), w, e)
        self.poly(color, arc(c-r*cubo, c+r*cubo, y, r*cubo, 6), e+.004, self.near)

    def sillares(self, color, u0, u1, y0, y1, arcos=(), n=9, d=.045, marco=.15, junta=.05, rectos=()):
        """Channelled rustication: long courses whose joints fan round every arch.
        arcos: (centre, width, foot, spring). rectos: plain openings (u0, u1, y0, y1)."""
        ys = [y0+(y1-y0)*k/n for k in range(1, n)]
        libre = [Polygon(arco(c-w/2, c+w/2, min(f, y0)-1 if f <= y0 else f, s)).buffer(marco, join_style='mitre') for c, w, f, s in arcos]
        libre += [box(*[r[0], r[2], r[1], r[3]]).buffer(marco, join_style='mitre') for r in rectos]
        zonas, rayas = [], []
        for c, w, f, s in arcos:
            r, R = w/2+marco, w/2+marco+.62
            zonas.append((Point(c, s).buffer(R, 24).intersection(box(c-R, s, c+R, s+R)), c, s, r, R))
            for y in ys:
                t = y-s
                if 0 < t < R*.985:
                    a = asin(t/R)
                    for k in (1, -1):
                        rayas.append(LineString([(c+k*r*.9*cos(a), s+r*.9*sin(a)), (c+k*R*cos(a), y)]))
            for k in (.16, -.16):   # keystone joints run up to the next course
                top = min([y for y in ys if y > s+R*.95] or [y1])
                rayas.append(LineString([(c+k*.8, s+r*.9), (c+k*1.35, top)]))
        corte = union_all([z[0].buffer(-.01) for z in zonas]) if zonas else Polygon()
        rayas += [LineString([(u0-1, y), (u1+1, y)]).difference(corte) for y in ys]
        shape = box(u0, y0, u1, y1).difference(union_all(libre+[l.buffer(junta/2, cap_style='flat') for l in rayas]))
        self.relieve(color, shape, 0, d, self.near, lados=False)

    def moho(self, u0, u1, y, h, d, peso=.5, fina='a39c8c', densa=MOHO):
        """Black mould on the edge of a ledge: a thin continuous line of dirt and darker runs over it.
        h is the height of the moulding's upright face, peso the share covered by the dark runs."""
        n = max(3, round((u1-u0)/.24))
        us, v = [u0+(u1-u0)*i/n for i in range(n+1)], .5
        fino, grueso = [], []
        for _ in us:
            v = min(1, max(.2, v+rng.uniform(-.22, .22)))
            fino.append(h*(.3+.3*v))
            grueso.append(h*(.45+.55*v))
        for i in range(n):
            self.poly(C(fina), [(us[i], y), (us[i+1], y), (us[i+1], y-fino[i+1]), (us[i], y-fino[i])], d, self.near)
        i = 0
        while i < n:
            tramo = rng.randint(4, 14)
            if rng.random() < peso:
                j = min(n, i+tramo)
                for k in range(i, j):
                    p, q = (h*.1 if k == i else grueso[k]), (h*.1 if k == j-1 else grueso[k+1])
                    self.poly(densa, [(us[k], y), (us[k+1], y), (us[k+1], y-q), (us[k], y-p)], d+.005, self.near)
            i += tramo

    def mata(self, u, y, d, r=.3, n=14):
        """Small plant rooted in a cornice."""
        for _ in range(n):
            a, b, s, t = u+rng.uniform(-r, r), y+rng.uniform(0, r*1.3), rng.uniform(.06, .13), rng.uniform(0, pi)
            e = d+rng.uniform(-.2, .05)
            self.near.face(G(rng.choice(VERDES)), self.at(a-s*cos(t), b-s*sin(t), e), self.at(a+s*.5*sin(t), b-s*.5*cos(t), e+.05),
                           self.at(a+s*cos(t), b+s*sin(t), e), self.at(a-s*.5*sin(t), b+s*.5*cos(t), e-.03))


class Cuerpo:
    """A ring of walls with one datum. Mouldings are swept round it with mitred corners."""
    def __init__(self, nombre, ring, y):
        self.nombre, self.ring, self.floor = nombre, ring, y
        self.core = scene.part('Edificios', nombre)

    def parte(self, nombre, near=False):
        return scene.part('Detalle de fachadas' if near else 'Edificios', f'{"Near" if near else "Mid"} {self.nombre} · {nombre}')

    def muro(self, i, mid, near, fondo=True):
        n = len(self.ring)
        f = Muro(mid, near, self.ring[i], self.ring[(i+1) % n], self.floor)
        f.fondo = self.core if fondo else None
        return f

    def esquinas(self, i):
        """Turn at the left and right end of wall i: 1 outer corner, -1 inner corner, 0 straight."""
        n, out = len(self.ring), []
        for j in ((i+1) % n, i):        # the left end is the ring's next corner
            p, q, r = self.ring[j-1], self.ring[j], self.ring[(j+1) % n]
            a, b = axis(p, q), axis(q, r)
            k = a[0]*b[1]-a[1]*b[0]
            out.append(0 if abs(k) < .2 else 1 if k > 0 else -1)
        return out

    def lados(self, offs):
        ring, n, line, out = self.ring, len(self.ring), [], []
        for i in range(n):
            a = axis(ring[i], ring[(i+1) % n])
            line.append((ring[i], ring[(i+1) % n], a, (a[1], -a[0])))
        for i in range(n):
            p, q, a, m = line[i]
            ends = []
            for j, v in ((i-1, p), ((i+1) % n, q)):
                b, k = line[j][2], line[j][3]
                base = v[0]+m[0]*offs[i], v[1]+m[1]*offs[i]
                if abs(a[0]*b[1]-a[1]*b[0]) < .08:
                    ends.append(base)
                    continue
                s = (offs[j]-((base[0]-v[0])*k[0]+(base[1]-v[1])*k[1]))/(a[0]*k[0]+a[1]*k[1])
                ends.append((base[0]+a[0]*s, base[1]+a[1]*s))
            out.append(tuple(ends))
        return out

    def anillo(self, part, color, perfil, aristas, colores=None):
        """Moulding swept round the chosen edges. perfil: (offset, y) from bottom to top.
        part is one part or a function of the edge index."""
        n = len(self.ring)
        filas = [self.lados([o if i in aristas else 0 for i in range(n)]) for o, _ in perfil]
        for i in aristas:
            P = part(i) if callable(part) else part
            for k, ((o, y), (p, z)) in enumerate(zip(perfil, perfil[1:])):
                s, t = filas[k][i], filas[k+1][i]
                P.face(colores[k] if colores else color, (*s[0], self.floor+y), (*s[1], self.floor+y), (*t[1], self.floor+z), (*t[0], self.floor+z))
            for j, e in (((i-1) % n, 0), ((i+1) % n, 1)):
                if j not in aristas:
                    pts = [(*fila[i][e], self.floor+y) for fila, (_, y) in zip(filas, perfil)]
                    pts = [p for k, p in enumerate(pts) if p != pts[k-1]]
                    if len(pts) > 2:
                        P.face(colores[0] if colores else color, *pts)

    def nucleo(self, color, y0, y1, aristas, tope=None):
        """Plain inset core, used from afar and behind the openings."""
        filas = self.lados([-FONDO if i in aristas else 0 for i in range(len(self.ring))])
        for p, q in filas:
            self.core.face(color, (*p, self.floor+y0), (*q, self.floor+y0), (*q, self.floor+y1), (*p, self.floor+y1))
        if tope:
            tapa(self.core, tope, Polygon([p for p, _ in filas]), self.floor+y1)


def quiebres(p, q, cortes):
    """Edge p to q with recessed runs. cortes: (metres from p, metres from p, depth inward)."""
    a = axis(p, q)
    n = (-a[1], a[0])
    out = [p]
    at = lambda s, k: (p[0]+a[0]*s+n[0]*k, p[1]+a[1]*s+n[1]*k)
    L = dist(p, q)
    for s, t, k in cortes:
        if s > .01:
            out.append(at(s, 0))
        else:
            out.pop()
        out += [at(s, k), at(t, k)]
        if t < L-.01:
            out.append(at(t, 0))
    if not cortes or cortes[-1][1] < L-.01:
        out.append(q)
    return out


# Shared small pieces ------------------------------------------------------------
def palma(part, x, z, h, alto, r=1.1, n=10, maceta=None):
    """Areca palm: a clump of thin stems with feathered fronds. Pot and roots reach the map's ground."""
    if maceta:
        part.bar(C('a29d90'), (x, z), (1, 0), .74, .74, h-.85, h+.03)
        h += .03
        part.post(maceta, (x, z), (x, z), h, h+.46, .2, .28, 10)
        part.post(maceta, (x, z), (x, z), h+.4, h+.5, .31, .31, 10)
        part.post(C('4d3f30'), (x, z), (x, z), h+.48, h+.505, .26, .26, 8, False)
        h += .46
    m = 3 if r < .8 else 5
    for i in range(m):
        t = tau*(i+rng.uniform(-.2, .2))/m
        k, lean = (.03, .05) if not i else (.1, .28*r)
        y = h+alto*(1 if not i else rng.uniform(.55, .85))
        foot, top = (x+k*cos(t), z+k*sin(t)), (x+lean*cos(t), z+lean*sin(t))
        part.post(C('7f8a4e'), foot, top, h-(0 if maceta else .8), y, .032, .02, 5, False)
        hojas_ = max(5, round(n*.6))
        for j in range(hojas_):
            a = tau*(j+rng.uniform(-.3, .3))/hojas_+t
            L, up, c = r*rng.uniform(.7, 1.02), rng.uniform(.25, .95), G(rng.choice(VERDES))
            d, e = (cos(a), sin(a)), (-sin(a), cos(a))
            P = lambda q: (top[0]+d[0]*L*q*(1-.12*up), top[1]+d[1]*L*q*(1-.12*up), y+L*(up*1.25*q-(.55+up*.75)*q*q))
            pts = [P(q/4) for q in range(5)]
            for p, q, w, v in zip(pts, pts[1:], (.014, .012, .01, .007), (.012, .01, .007, .0)):
                f = [(p[0]-e[0]*w, p[1]-e[1]*w, p[2]), (q[0]-e[0]*v, q[1]-e[1]*v, q[2]), (q[0]+e[0]*v, q[1]+e[1]*v, q[2]), (p[0]+e[0]*w, p[1]+e[1]*w, p[2])]
                part.face(C('8f9a58'), *(f if v else [f[0], f[1], f[3]]))
            for q in range(9):
                u = .15+.095*q
                p, o = P(u), P(u+.05)
                w = L*(.4-.34*abs(u-.42))
                for lado in (1, -1):
                    tip = (p[0]+d[0]*w*.62+e[0]*w*.8*lado, p[1]+d[1]*w*.62+e[1]*w*.8*lado, p[2]-w*.28)
                    part.face(c, *[p, tip, o][::lado])


def esfera(part, color, x, z, y, r, lados=12, anillos=6):
    """Glass globe centred at y."""
    def aro(k):
        t = pi*k/anillos-pi/2
        return [(x+r*cos(t)*cos(tau*i/lados), z+r*cos(t)*sin(tau*i/lados), y+r*sin(t)) for i in range(lados)]
    for k in range(anillos):
        lo, hi = aro(k), aro(k+1)
        for i in range(lados):
            pts = [lo[i-1], lo[i], hi[i], hi[i-1]]
            if not k:
                pts = [(x, z, y-r), hi[i], hi[i-1]]
            elif k == anillos-1:
                pts = [lo[i-1], lo[i], (x, z, y+r)]
            part.face(color, *pts)


def condensador(f, u, y, d=.1, suelo=False):
    """Outdoor air-conditioning unit with a round fan grille. On the ground it stands on a concrete pad."""
    caja, gris, hondo = M('cfd1cb'), M('a9ada9'), M('3a4042')
    N = f.near
    if suelo:
        f.box(C('a29d90'), u-.12, u+.98, y-.85, y+.04, d-.06, d+.5, N, True)
        y += .1
        for a in (u+.06, u+.68):
            f.box(HIERRO, a, a+.12, y-.07, y, d+.02, d+.34, N, True)
    else:
        for a in (u+.1, u+.7):
            f.box(HIERRO, a, a+.05, y-.05, y, 0, d+.32, N, True)
    f.box(caja, u, u+.86, y, y+.62, d, d+.34, N, True)
    c, v, e = u+.34, y+.31, d+.34
    f.poly(hondo, [(c+.265*cos(tau*i/16), v+.265*sin(tau*i/16)) for i in range(16)], e+.004, N)
    for r in (.275, .2, .125):
        f.relieve(gris, Point(c, v).buffer(r, 4).difference(Point(c, v).buffer(r-.022, 4)), e, e+.02, lados=r > .25)
    for i in range(4):
        t = pi*i/4
        f.raya(gris, (c-.26*cos(t), v-.26*sin(t)), (c+.26*cos(t), v+.26*sin(t)), .012, e+.014)
    f.disco(gris, c, v, .055, e, e+.03, 8)
    for i in range(4):
        f.quad(gris, u+.66, u+.81, y+.14+i*.09, y+.17+i*.09, e+.004, N)


def farola(part, x, z, h):
    """Dark tripod stand with five globes, on a balustrade pedestal."""
    for i in range(3):
        t = tau*i/3
        part.tube(NEGRO, [(x+.2*cos(t), z+.2*sin(t), h), (x+.05*cos(t), z+.05*sin(t), h+.45), (x+.16*cos(t), z+.16*sin(t), h+.85)], .03, 3)
    part.post(NEGRO, (x, z), (x, z), h+.05, h+1.15, .05, .05, 5, False)
    part.post(NEGRO, (x, z), (x, z), h+.8, h+.92, .1, .24, 6)
    for i in range(5):
        t = tau*i/4
        k = .3 if i < 4 else 0
        gx, gz, gy = x+k*cos(t), z+k*sin(t), h+(1.02 if i < 4 else 1.25)
        if k:
            part.tube(NEGRO, [(x, z, h+.9), (gx, gz, gy-.02)], .022, 3)
        esfera(part, GLOBO, gx, gz, gy+.155, .165)


def gradas(part, color, f, u0, u1, arriba, rellano, alto=.165, huella=.3, vuelta=.0, d0=0, tope=None):
    """Flight of steps before a wall, each tread a slab with optional rounded ends.
    It continues until it is under the lowest sidewalk point it meets."""
    k, y = 0, arriba
    while k < 30:
        out = d0+rellano+k*huella
        a, b = u0-k*vuelta, u1+k*vuelta
        bajo = min(f.cota(a, out+.2), f.cota((a+b)/2, out+.2), f.cota(b, out+.2))
        r = .5 if vuelta else 0
        pts = [(a, d0), (b, d0), (b, out-r)]+[(b-r+r*cos(pi/2*i/3), out-r+r*sin(pi/2*i/3)) for i in range(1, 4) if r]
        pts += [(a+r-r*sin(pi/2*i/3), out-r+r*cos(pi/2*i/3)) for i in range(0, 3) if r]+[(a, out-r)]
        plan = Polygon([f.at(u, 0, d)[:2] for u, d in pts]).buffer(0)
        losa(part, color, plan, f.floor+(y-alto if y-alto > bajo-.1 else bajo-.5), f.floor+y, debajo=False)
        y -= alto
        if y < bajo+.02:
            return out
        k += 1
    return out


def equipo(part, x, z, h, a=(1, 0), w=1.2, d=.8, alto=.95):
    part.bar(M('c3c5c0'), (x, z), a, w, d, h+.1, h+alto)
    part.post(M('4d5355'), (x, z), (x, z), h+alto, h+alto+.05, min(w, d)*.38, min(w, d)*.36, 8, False)


def hojas(f, u0, u1, y0, y1, e, color, filas, n=2, w=.07, fondo=VIDRIO):
    """Glazed leaves: dark glass with flat timber bars."""
    f.quad(fondo, u0, u1, y0, y1, e, f.near)
    L = (u1-u0)/n
    for i in range(n+1):
        k = w*(1 if i in (0, n) else 1.5)
        a = min(u1-k, max(u0, u0+i*L-k/2))
        f.quad(color, a, a+k, y0, y1, e+.03, f.near)
        if i < n:
            m = u0+(i+.5)*L
            f.quad(color, m-.016, m+.016, y0, y1, e+.02, f.near)
    for j in range(filas+1):
        k = w if j in (0, filas) else .035
        y = min(y1-k, max(y0, y0+(y1-y0)*j/filas-k/2))
        f.quad(color, u0, u1, y, y+k, e+.024, f.near)


# Palacio Nacional ----------------------------------------------------------------
def balaustre(part, x, z, h, alto, color):
    """Turned baluster with four sides."""
    for lo, hi, a, b in ((0, .18, .07, .05), (.18, .42, .05, .085), (.42, .8, .085, .04), (.8, 1, .04, .075)):
        part.post(color, (x, z), (x, z), h+alto*lo, h+alto*hi, a, b, 4, False)


def frontis(f, c, w, y, color=MOLDE, d=0, fondo=None, alto=.62, vuelo=.2):
    """Moulded head with consoles, entablature and a triangular pediment. y is the head of the opening."""
    a, b = c-w/2-.3, c+w/2+.3
    for u in (c-w/2-.17, c+w/2+.17):
        f.voluta(color, u, .15, y+.42, .42, .13, d=d)
    f.relieve(color, rect(c-w/2, c+w/2, y+.15, y+.36), d, d+.04)
    f.relieve(color, rect(c-.12, c+.12, y+.12, y+.42), d, d+.1)
    f.perfil(color, a, b, [(d, y+.56), (d+vuelo, y+.56), (d+vuelo, y+.5), (d+.1, y+.42), (d, y+.42)])
    tri = Polygon([(a, y+.56), (c, y+.56+alto), (b, y+.56)])
    hueco = tri.buffer(-.12, join_style='mitre')
    f.relieve(color, tri.difference(hueco), d, d+vuelo)
    f.relieve(fondo or color, hueco, d, d+.05, lados=False)


def ventana_baja(f, c, w=1.13, y0=2.1, top=4.95, marco=BAJO):
    s = top-w/2
    f.relieve(MOLDE if marco is None else marco, orla(arco(c-w/2, c+w/2, y0, s), .13), 0, .075)
    f.perfil(MOLDE, c-w/2-.2, c+w/2+.2, [(0, y0), (.15, y0), (.15, y0-.09), (.07, y0-.16), (0, y0-.16)])
    e = -.28
    f.poly(VIDRIO, arc(c-w/2, c+w/2, s, w/2, 10), e, f.near)
    hojas(f, c-w/2, c+w/2, y0, s, e, HOJA_P, 4)
    f.abanico(HOJA_P, c-w/2, c+w/2, s, e+.02, 4, .3)
    f.relieve(HOJA_P, orla(arco(c-w/2+.06, c+w/2-.06, s, s), .06), e, e+.03, lados=False)


def ventana_media(f, c, w=1.08, y0=7.8, y1=10.0, balcon=False):
    f.relieve(MOLDE, orla(rect(c-w/2, c+w/2, y0, y1), .15), 0, .08)
    hojas(f, c-w/2, c+w/2, y0, y1, -.28, HOJA_P, 5 if balcon else 4)
    if balcon:
        f.quad(HOJA_P, c-w/2+.1, c+w/2-.1, y0, y0+.55, -.25, f.near)
    frontis(f, c, w, y1, fondo=ALTO)


def ventana_alta(f, c, w=1.1, y0=13.9, y1=15.45, abierta=0):
    f.relieve(MOLDE, orla(rect(c-w/2, c+w/2, y0, y1), .14, False), 0, .07)
    hojas(f, c-w/2, c+w/2, y0, y1, -.28, HOJA_P, 3)
    if abierta:                     # leaf turned outward, three panes in a dark frame
        u, lo, hi = (c-w/2 if abierta < 0 else c+w/2), y0+.05, y1-.05
        P = lambda q, y, e=0: f.at(u+.12*abierta*q+e*abierta, y, .02+.48*q)
        marco = [(0, .13, 0, 1), (.87, 1, 0, 1)]+[(.13, .87, k/3-(.035 if k else 0), k/3+(.035 if k < 3 else 0)) for k in range(4)]
        for e, k in ((.022, 1), (-.022, -1)):
            for (p, q, y, z), color in [(m, HOJA_P) for m in marco]+[((.13, .87, 0, 1), V('5b6c72'))]:
                y, z, o = lo+(hi-lo)*y, lo+(hi-lo)*z, e if color == HOJA_P else e*.3
                pts = [P(p, y, o), P(q, y, o), P(q, z, o), P(p, z, o)]
                f.near.face(color, *pts[::k*abierta])
        for p, q in (((1, lo), (1, hi)), ((1, hi), (0, hi)), ((0, lo), (1, lo))):
            f.near.face(HOJA_P, P(*p, -.022), P(*p, .022), P(*q, .022), P(*q, -.022))
            f.near.face(HOJA_P, P(*q, -.022), P(*q, .022), P(*p, .022), P(*p, -.022))


def celosia(f, u0, u1, y0, y1, color, d=0):
    """Pierced panel: dark ground, frame and crossing ribs."""
    f.quad(C(shade(color[1], .6)), u0, u1, y0, y1, d+.008, f.near)
    n = max(2, round((u1-u0)/(y1-y0)))
    for i in range(n):
        a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        f.raya(color, (a, y0), (b, y1), .055, d+.02)
        f.raya(color, (a, y1), (b, y0), .055, d+.024)
        f.disco(color, (a+b)/2, (y0+y1)/2, .075, d, d+.04, 6)
    f.relieve(color, orla(rect(u0, u1, y0, y1), .05, False), d, d+.04, lados=False)


def hojarasca(f, u0, u1, y0, y1, color, d, fuera, n=9, r0=.07, r1=.13):
    """Carved leaf scrolls as a loose field of small raised lobes, kept clear of a shape."""
    hechas, k = [], 0
    while len(hechas) < n and k < (200 if n < 26 else 900):
        k += 1
        u, y, r, t = rng.uniform(u0+.08, u1-.08), rng.uniform(y0+.08, y1-.08), rng.uniform(r0, r1), rng.uniform(0, pi)
        lobe = Polygon([(u+r*a*cos(t)-r*b*sin(t), y+r*a*sin(t)+r*b*cos(t)) for a, b in ((-1.2, 0), (-.3, .45), (.8, .5), (1.2, 0), (.5, -.4), (-.4, -.35))])
        if fuera.distance(lobe) < .02 or any(h.intersection(lobe).area > .004 for h in hechas):
            continue
        hechas.append(lobe)
        f.relieve(color, lobe, d, d+.035)


def ventana_noble(f, c, w, y0, top, ancho):
    """South pavilion window: arch between two small columns, archivolt and carved spandrels."""
    s = top-w/2
    hueco = arco(c-w/2, c+w/2, y0, s)
    e = -.3
    f.poly(VIDRIO, arc(c-w/2, c+w/2, s, w/2, 10), e, f.near)
    hojas(f, c-w/2, c+w/2, y0, s, e, HOJA_P, 4, w=.08)
    f.abanico(HOJA_P, c-w/2, c+w/2, s, e+.02, 4, .28)
    f.relieve(HOJA_P, orla(arco(c-w/2+.07, c+w/2-.07, s, s), .07), e, e+.03, lados=False)
    for u in (c-w/2-.2, c+w/2+.2):
        x, z, h = f.at(u, 0, .16)
        f.box(MOLDE, u-.17, u+.17, y0-.02, y0+.14, 0, .34, f.near)
        f.near.post(MOLDE, (x, z), (x, z), h+y0+.14, h+s-.32, .115, .095, 7, False)
        f.near.post(MOLDE, (x, z), (x, z), h+s-.32, h+s-.1, .1, .18, 6, False)
        f.box(MOLDE, u-.21, u+.21, s-.1, s+.04, 0, .38, f.near)
    f.relieve(MOLDE, orla(arco(c-w/2, c+w/2, s+.04, s+.04), .2), 0, .2)
    f.relieve(MOLDE, orla(arco(c-w/2-.2, c+w/2+.2, s+.04, s+.04), .1), 0, .28)
    f.relieve(MOLDE, [(c-.1, top+.02), (c-.17, top+.46), (c+.17, top+.46), (c+.1, top+.02)], 0, .36)
    enjuta(f, c, w, s+.04, top+.46, ancho/2)


def enjuta(f, c, w, s, y, m):
    """Carved square panel round an arch: raised field, a rosette in each corner, leaves and a moulded head.
    s: spring line, y: top of the field, m: half its width."""
    fondo, hoja = C('d2c09a'), C('ecdfc2')
    R = w/2+.3
    arco_ = Point(c, s).buffer(R, 16)
    campo = box(c-m, s, c+m, y).difference(arco_)
    f.relieve(fondo, campo, 0, .05)
    f.relieve(MOLDE, campo.difference(box(c-m+.07, s-1, c+m-.07, y-.05)), .05, .1)
    hechas = []
    for k in (-1, 1):
        q, v = m-.3, y-s-.27
        r = min(.17, hypot(q, v)-R-.03)
        x, z = c+k*q, s+v
        for a, b, e in ((r, r*.72, .11), (r*.48, 0, .12)):
            f.relieve(hoja, Point(x, z).buffer(a, 3).difference(Point(x, z).buffer(b, 3)) if b else Point(x, z).buffer(a, 2), .05, e)
        hechas.append(Point(x, z).buffer(r))
        for g in range(8):          # leaves that follow the arch
            t = pi*(4+11.5*g)/180
            libre = min((m-.07)/max(.01, cos(t)), (y-.05-s)/max(.01, sin(t)))-R
            l = min(.15, libre*.42)
            if l < .035:
                continue
            o, tt = R+.02+l, t+(.55 if g % 2 else -.45)
            p, d, n = (c+k*o*cos(t), s+o*sin(t)), (k*cos(tt), sin(tt)), (-k*sin(tt), cos(tt))
            hoja_ = Polygon([(p[0]+l*i*d[0]+l*j*n[0], p[1]+l*i*d[1]+l*j*n[1]) for i, j in ((-1, 0), (-.35, .42), (.45, .36), (1, 0), (.45, -.3), (-.35, -.4))])
            if not any(h.intersects(hoja_) for h in hechas) and campo.contains(hoja_):
                f.relieve(hoja, hoja_, .05, .095)
                hechas.append(hoja_)
    fuera = union_all([arco_, *hechas, box(c-m-1, s-1, c+m+1, y+1).difference(box(c-m+.07, s, c+m-.07, y-.05))])
    hojarasca(f, c-m, c+m, s, y, hoja, .05, fuera, 26, .035, .085)
    f.perfil(MOLDE, c-m-.02, c+m+.02, [(0, y+.24), (.22, y+.21), (.22, y+.13), (.13, y+.06), (.11, y), (0, y)])


def capitel(f, u, w, y0, y1, d, color=MOLDE, esq=(0, 0)):
    """Leafy capital for a flat pilaster: astragal, two leaf tiers, volutes and abacus."""
    h = y1-y0
    f.resalte(color, u-w/2-.03*(not esq[0]), u+w/2+.03*(not esq[1]), y0, y0+.07, d+.04, esq)
    f.resalte(color, u-w/2, u+w/2, y0+.07, y1-.14, d+.02, esq)
    L, Q = u-w/2-esq[0]*d, u+w/2+esq[1]*d
    W = Q-L
    for tier, n in ((0, 3 if W < 1.2 else 4), (1, 2 if W < 1.2 else 3)):
        b, t = y0+.08+tier*h*.32, y0+.08+(tier+1)*h*.36
        for i in range(n):
            c = (L+Q)/2+(i-(n-1)/2)*W/n
            k = W/n*.42
            p = [f.at(c-k, b, d+.02), f.at(c+k, b, d+.02), f.at(c+k*.8, t-.05, d+.11), f.at(c, t+.02, d+.16), f.at(c-k*.8, t-.05, d+.11)]
            f.near.face(color, *p[::-1])
            f.near.face(C(shade(color[1], .8)), p[2], p[3], f.at(c, t-.12, d+.03))
            f.near.face(C(shade(color[1], .8)), p[3], p[4], f.at(c, t-.12, d+.03))
    for v in (L+W*.08, Q-W*.08):
        f.disco(color, v, y1-.24, .11, d, d+.14, 8)
    f.resalte(color, u-w/2-.1*(not esq[0]), u+w/2+.1*(not esq[1]), y1-.14, y1, d+.15, esq)


def pilastra(f, u0, u1, y0, y1, esq=(0, 0)):
    """Giant pilaster: pedestal, a stepped shaft and its capital. An end marked in esq turns the
    outer corner of the building, so that two of them make one solid pier."""
    fuste, paso = C('ece7dc'), C('d6d0c2')
    i, j = not esq[0], not esq[1]
    f.resalte(ALTO, u0, u1, 6.66, y0-.16, .36, esq, f.part)
    f.resalte(MOLDE, u0, u1, 6.66, 6.82, .4, esq)
    f.resalte(MOLDE, u0-.04*i, u1+.04*j, y0-.16, y0+.01, .46, esq)
    f.resalte(SUCIO, u0-.04*i, u1+.04*j, y0-.02, y0+.014, .465, esq)
    f.relieve(paso, orla(rect(u0+.2, u1-.2, 6.96, y0-.3), .05, False), .36, .375)
    f.resalte(paso, u0, u1, y0, y1, .15, esq, f.part)
    a, b = u0+.12*i, u1-.12*j
    f.resalte(fuste, a, b, y0, y1, .31, esq, f.part)
    f.resalte(MOLDE, a-.07*i, b+.07*j, y0, y0+.2, .41, esq)
    f.resalte(MOLDE, a-.035*i, b+.035*j, y0+.2, y0+.34, .36, esq)
    for k, e in ((0, .05), (1, .035)):      # edge lines of the shaft
        f.quad(paso, a+.09-e/2, a+.09+e/2-.02, y0+.5, y1-1.2, .314, f.near)
        f.quad(paso, b-.09-e/2+.02, b-.09+e/2, y0+.5, y1-1.2, .314, f.near)
    capitel(f, (a+b)/2, b-a, y1-1.05, y1, .31, esq=esq)


def columna(f, u, r, y0, y1):
    """Engaged giant column."""
    x, z, h = f.at(u, 0, .12)
    f.box(MOLDE, u-r-.08, u+r+.08, y0, y0+.16, 0, .12+r+.08, f.near)
    f.near.post(MOLDE, (x, z), (x, z), h+y0+.16, h+y0+.32, r+.07, r+.02, 10, False)
    f.part.post(ALTO, (x, z), (x, z), h+y0+.3, h+y1-.95, r, r*.87, 8, False)
    f.box(ALTO, u-r*.8, u+r*.8, y1-1.0, y1, 0, .2, f.part)
    capitel(f, u, r*2, y1-1.0, y1, .12+r*.75)


def palmeta(f, u, y, k=1.):
    """Roof ornament: fan of five lobes on a scrolled foot."""
    lob = [Point(u+.34*k*cos(t), y+.42*k+.34*k*sin(t)).buffer(.15*k, 2) for t in (0.15, pi/4+.1, pi/2, 3*pi/4-.1, pi-.15)]
    shape = union_all(lob+[box(u-.45*k, y, u+.45*k, y+.24*k), Point(u, y+.42*k).buffer(.3*k, 3)]).simplify(.02)
    f.relieve(MOLDE, shape, -.3, -.04, f.part, atras=True)
    f.disco(MOLDE, u, y+.45*k, .15*k, -.04, .06, 7)
    for s in (-1, 1):
        f.disco(MOLDE, u+s*.42*k, y+.14*k, .13*k, -.04, .05, 6)


def puerta_palacio(f, c, w, y0, spring, reveal=.45):
    """Arched doorway with panelled leaves, fanlight and a carved keystone."""
    a, b, e = c-w/2, c+w/2, -reveal
    f.relieve(MOLDE, orla(arco(a, b, y0, spring), .2), 0, .09)
    f.quad(HOJA_P, a, b, y0, spring, e, f.near)
    f.poly(VIDRIO, arc(a, b, spring, w/2, 10), e, f.near)
    f.abanico(HOJA_P, a, b, spring, e+.03, 7, .24)
    f.box(HOJA_P, a, b, spring-.09, spring+.06, e, e+.1, f.near)
    claro, hondo = C('5d5750'), C('2e2a27')
    L = (w-.1)/2
    for i in range(2):
        p, q = a+.05+i*L+.07, a+.05+(i+1)*L-.07
        H = spring-.14-y0
        for lo, hi in ((.03, .2), (.23, .6), (.63, .97)):
            f.quad(hondo, p, q, y0+H*lo, y0+H*hi, e+.012, f.near)
            f.box(claro, p+.05, q-.05, y0+H*lo+.05, y0+H*hi-.05, e, e+.04, f.near)
    f.quad(hondo, c-.012, c+.012, y0, spring-.09, e+.02, f.near)
    f.box(LATON, c+.07, c+.11, y0+1.05, y0+1.4, e+.04, e+.1, f.near)
    top = spring+w/2
    f.voluta(MOLDE, c, .34, top+.52, .66, .26)
    f.disco(MOLDE, c, top+.25, .15, .2, .33, 8, .2)
    for s in (-1, 1):
        f.relieve(MOLDE, [(c+s*.17, top+.05), (c+s*.42, top+.2), (c+s*.36, top+.42), (c+s*.17, top+.48)], 0, .1)


def sucio(h, g, t, noble, W, esq):
    """Black mould on every ledge of one wall. The south pavilion and the east side of its wing are worst."""
    peso = .85 if noble or t == '8' else .6 if t in ('7', '10', '11') else .42
    filas = [(6.612, .078, .384), (19.2, .15, .125 if noble else .135), (18.8, .17, .805) if noble else (17.98, .17, .505)]
    if not noble:
        filas.append((12.85, .105, .605))
    if peso > .8:
        filas.append((7.74, .09, .165))
    for y, alto, d in filas:
        h.moho(-esq[0]*d, W+esq[1]*d, y, alto, d, peso)
    if W > 1:                       # soft grey band on the parapet, under its coping
        h.moho(0, W, 19.045, .26 if peso > .8 else .18, .054, peso, 'd2ccbe', C('aca596'))


def palacio():
    """Palacio Nacional: south pavilion front, two wings and the returns to the theatre."""
    pts = [tuple(p) for p in scene.data[REF]['points']]
    V = dict(ne=(-1417.94, 1918.2), se1=(-1420.54, 1951.33), i1=(-1432.1, 1950.44), se=(-1433.29, 1965.59), sw=(-1460.64, 1963.47),
             i2=(-1459.45, 1948.31), sw1=(-1470.23, 1947.47), nw=(-1467.63, 1914.35), tw=(-1454.64, 1915.34), te=(-1429.23, 1917.31))
    assert all(any(dist(p, v) < .01 for p in pts) for k, v in V.items() if k not in ('tw', 'te'))
    L6, L8, L9 = dist(V['ne'], V['se1']), dist(V['i1'], V['se']), dist(V['se'], V['sw'])
    K9 = (.265*L9, .75*L9)
    tramos = [('5', V['te'], V['ne'], []), ('6', V['ne'], V['se1'], [(0, .31*L6, .14), (.655*L6, L6, .14)]), ('7', V['se1'], V['i1'], []),
              ('8', V['i1'], V['se'], [(0, .565*L8, .3)]), ('9', V['se'], V['sw'], [(K9[0], K9[1], .35)]),
              ('10', V['sw'], V['i2'], [(.435*L8, L8, .3)]), ('11', V['i2'], V['sw1'], []),
              ('12', V['sw1'], V['nw'], [(0, .31*L6, .14), (.655*L6, L6, .14)]), ('13', V['nw'], V['tw'], [])]
    ring, tags = [], []
    for tag, p, q, cortes in tramos:
        run = quiebres(p, q, cortes)
        for k, s in enumerate(run):
            if ring and dist(ring[-1], s) < .4 and not k:
                # A recessed run that reaches a corner slides along the neighbour's line.
                if min(dist(s, v) for v in V.values()) > .01:
                    ring[-1] = s
                tags[-1] = tag
                continue
            ring.append(s)
            tags.append(tag)
    a_h, n = len(ring)-1, len(ring)     # last edge is hidden against the stage
    C_ = Cuerpo('Palacio Nacional', ring, P0)
    calle = [i for i in range(n) if i != a_h]
    largo = {i: dist(ring[i], ring[(i+1) % n]) for i in range(n)}
    # Parts that stay in the distance are split per wall so the heavy ones can drop out first.
    bajos, altos, cerca = {}, {}, {}
    for t in dict.fromkeys(tags):
        bajos[t], altos[t], cerca[t] = C_.parte('planta baja '+t), C_.parte('pisos altos '+t), C_.parte('detalle '+t, True)
    molde = C_.parte('zócalo y cordones')
    coron = C_.parte('cornisa mayor')
    medio = C_.parte('cornisa media')
    base = min(scene.walk_y(*p) for p in ring)-P0-.5
    origen = dict((t, (p, q)) for t, p, q, _ in tramos)

    def frente(i, mid):
        f = C_.muro(i, mid, cerca[tags[i]])
        p, q = origen[tags[i]]
        a = axis(q, p)
        f.u0 = (f.p[0]-q[0])*a[0]+(f.p[1]-q[1])*a[1]
        f.total = dist(p, q)
        return f

    # Which ring edges belong to the giant order.
    sur = []
    for i in calle:
        if tags[i] == '9':
            sur.append(i)
        elif tags[i] in ('8', '10'):
            m = [(a+b)/2 for a, b in zip(ring[i], ring[(i+1) % n])]
            s = dist(m, origen[tags[i]][0 if tags[i] == '10' else 1])
            if s < .44*L8:
                sur.append(i)
    alas = [i for i in calle if i not in sur]

    # Openings per original wall: fractions from the left end, as read on the photographs.
    nueve = (.055, .155, .25, .385, .5, .617, .748, .845, .943)
    ejes = {'5': (.19, .43, .80), '6': nueve, '7': (.275, .527, .775), '8': (.205, .575, .85), '9': (.128, .375, .5, .625, .868),
            '10': (.15, .425, .795), '11': (.225, .5, .765), '12': nueve, '13': (.246, .541, .751)}
    abiertas = {('12', 1): -1, ('12', 4): 1, ('12', 7): -1, ('6', 2): 1, ('11', 1): -1, ('8', 2): 1}
    for i in calle:
        t, W = tags[i], largo[i]
        g, h = frente(i, bajos[t]), frente(i, altos[t])
        c0 = [(k, x*g.total-g.u0) for k, x in enumerate(ejes[t])]
        c0 = [(k, c) for k, c in c0 if .3 < c < W-.3]
        if W < 1:                       # short returns of the pavilions
            g.quad(BAJO, 0, W, base, 6.1, 0)
            h.quad(ALTO, 0, W, 6.1, 19.2, 0)
            g.perfil(BAJO, 0, W, [(0, 1.78), (.13, 1.7), (.12, -.38), (.3, -.55), (.3, base)], g.part, False, esq=C_.esquinas(i))
            sucio(h, g, t, i in sur, W, C_.esquinas(i))
            continue
        noble = i in sur
        # Ground floor
        puertas = (t == '9' and len(c0) == 3) or (t in ('6', '12') and len(c0) == 3 and c0[0][0] == 3)
        arcos, vanos = [], []
        for k, c in c0:
            if t in ('5', '13') and not (k in ((0, 1) if t == '5' else (1, 2))):
                continue
            if puertas:
                w, y0, top = (1.45, 1.1, 4.95) if t == '9' else (1.95, 1.2, 5.1) if t == '12' else (1.95, -.6, 5.1)
            else:
                w, y0, top = (1.0 if t == '9' else 1.13), 2.1, 4.95
            if t in ('5', '13'):
                w = 1.25
            arcos.append((c, w, y0, top-w/2))
            vanos.append(arco(c-w/2, c+w/2, y0, top-w/2))
        fondo_b = C(shade(BAJO[1], .8))
        g.pared(fondo_b, rect(0, W, base, 6.1), vanos, reveal=.45 if puertas else .28, jamb=BAJO)
        # The low end walls stop at the theatre's porticoes, so their rustication is only drawn in the open.
        u0, u1 = (0, 6.0) if t == '5' else (W-8.0, W) if t == '13' else (0, W)
        g.sillares(BAJO, u0, u1, 1.78, 6.05, arcos, 9, marco=.2 if puertas else .13)
        if t == '5':
            g.sillares(BAJO, 6.0, W, 4.4, 6.05, (), 4)
        if t == '13':
            g.sillares(BAJO, 0, W-8.0, 4.4, 6.05, (), 4)
        for c, w, y0, s in arcos:
            (puerta_palacio(g, c, w, y0, s) if puertas else ventana_baja(g, c, w, y0, s+w/2))
        # Plinth, cut at the doorways
        zoc = [(0, 1.78), (.13, 1.7), (.2, 1.62), (.2, 1.5), (.12, 1.44), (.12, -.38), (.3, -.55), (.3, base)]
        libres, u = [], 0
        for c, w, y0, s in arcos if puertas else ():
            libres.append((u, c-w/2-.2))
            u = c+w/2+.2
        libres.append((u, W))
        ez, ed = C_.esquinas(i)
        for a, b in libres:
            a, b = max(a, u0 if t == '13' else 0), min(b, u1 if t == '5' else W)
            g.perfil(BAJO, a, b, zoc, g.part, colores=[SUCIO, BAJO, BAJO, BAJO, C(shade(BAJO[1], .94)), SUCIO, C(shade(BAJO[1], .84))],
                     esq=(ez if a < .01 else 0, ed if b > W-.01 else 0))
        # Courses of the tall base where the map's street drops away
        for k in range(1, 7):
            y = -.55-.62*k
            m = max(1, round(W/2.5))
            for j in range(m):
                a, b = u0+(u1-u0)*j/m, u0+(u1-u0)*(j+1)/m
                if y > g.cota((a+b)/2, .7)-.1:
                    g.quad(C(shade(BAJO[1], .62)), a, b, y, y+.035, .306, g.near)
        # Upper floors
        vanos2, medias, altas = [], [], []
        for k, c in c0:
            if noble:
                w, y0, top = (1.5, 7.85, 11.45) if t != '9' else (1.25, 7.85, 11.4) if not puertas else (1.05, 7.85, 11.05)
                vanos2.append(arco(c-w/2, c+w/2, y0, top-w/2))
                medias.append((c, w, y0, top))
                v0, v1 = (13.45, 15.0) if puertas else (13.7, 15.5)
            else:
                y0 = 6.95 if puertas else 7.8
                if t in ('5', '13') and k == (2 if t == '5' else 0):   # service door to the terrace
                    vanos2.append(rect(c-.45, c+.45, 7.0, 9.0))
                else:
                    vanos2.append(rect(c-.54, c+.54, y0, 10.0))
                    medias.append((c, 1.08, y0, 10.0))
                v0, v1 = 13.9, 15.45
            vanos2.append(rect(c-.55, c+.55, v0, v1))
            altas.append((k, c, v0, v1))
        h.pared(ALTO, rect(0, W, 6.1, 18.3), vanos2, reveal=.28)
        for c, w, y0, top in medias:
            if noble:
                ventana_noble(h, c, w, y0, top, 2.56 if w > 1.3 else 2.3 if not puertas else 2.0)
                celosia(h, c-.55, c+.55, 6.95, 7.5, MOLDE, .065)
            else:
                ventana_media(h, c, w, y0, top, puertas)
        for k, c, v0, v1 in altas:
            ventana_alta(h, c, 1.1, v0, v1, abiertas.get((t, k), 0))
        if t in ('5', '13'):
            c = [c for k, c in c0 if k == (2 if t == '5' else 0)][0]
            h.door(c-.45, c+.45, 7.0, 9.0, 0, .28, HOJA_P, 1, 'glazed')
            h.relieve(MOLDE, orla(rect(c-.45, c+.45, 7.0, 9.0), .13), 0, .07)
            h.perfil(MOLDE, c-.75, c+.75, [(0, 9.5), (.3, 9.4), (.3, 9.3), (.1, 9.16), (0, 9.16)])
            h.relieve(MOLDE, [(c-.5, 9.45), (c-.3, 9.75), (c, 9.95), (c+.3, 9.75), (c+.5, 9.45)], 0, .12)
            for du in (-1.75, 1.0):
                condensador(h, c+du, 7.3+.3*(du > 0))
            condensador(h, altas[-1 if t == '5' else 0][1]+.75, 14.1)
        # Mould along the ledges, and faint thin rain marks straight under them
        sucio(h, g, t, noble, W, C_.esquinas(i))
        if noble:
            for k, c, v0, v1 in altas:
                h.streaks(ALTO, c-.6, c+.6, v0-.14, rng, 4, .7, tint=.93)
        else:
            h.streaks(ALTO, .2, W-.2, 11.79, rng, round(W*.7), .6, tint=.92)
            h.streaks(ALTO, .2, W-.2, 13.55, rng, round(W*.5), .4, tint=.92)
        h.streaks(ALTO, .1, W-.1, 7.59, rng, round(W*(.9 if noble or t == '8' else .5)), .65, .06, .93)
        h.streaks(ALTO, .1, W-.1, 19.05, rng, round(W*(1.4 if noble or t == '8' else .9)), .85, .05, .9)
        g.streaks(BAJO, u0+.1, u1-.1, 6.05, rng, round(W*.45), .5, .045, .93)
        if not noble:
            m = max(1, round(W/.52))
            for k in range(m):
                c = (k+.5)*W/m
                h.perfil(MOLDE, c-.08, c+.08, [(.05, 12.62), (.46, 12.62), (.46, 12.52), (.2, 12.36), (.05, 12.3)])
                h.quad(C('c3b28f'), c-W/m/2+.1, c+W/m/2-.1, 12.02, 12.26, .052, h.near)
        else:
            m = max(1, round(W/.62))
            for k in range(m):
                c = (k+.5)*W/m
                h.perfil(MOLDE, c-.1, c+.1, [(.2, 18.45), (.62, 18.45), (.62, 18.33), (.36, 18.1), (.2, 18.05)])
                h.disco(MOLDE, c, 17.72, .12, .2, .25, 8)
        if t in ('7', '8', '10', '11') and not noble:
            for _ in range(2):
                h.mata(rng.uniform(.6, W-.6), 12.95, .35, rng.uniform(.2, .42))
        if noble:
            h.mata(rng.uniform(1, W-1), 18.95, .5, .22, 8)

        # Giant order
        if noble:
            if t == '9' and puertas:
                cs = [c for _, c in c0]
                for u in ((cs[0]-(cs[1]-cs[0])/2), (cs[0]+cs[1])/2, (cs[1]+cs[2])/2, cs[2]+(cs[2]-cs[1])/2):
                    h.box(ALTO, u-.5, u+.5, 6.66, 7.78, 0, .42, h.near)
                    h.box(MOLDE, u-.56, u+.56, 7.62, 7.79, 0, .48, h.near)
                    columna(h, min(W-.42, max(.42, u)), .34, 7.79, 16.9)
            else:
                junto = lambda j: int(j % n in sur and largo[j % n] > 1 and C_.esquinas(i)[0 if j > i else 1] == 1)
                pilastra(h, 0, 1.1, 7.78, 16.9, (junto(i+1), 0))
                pilastra(h, W-1.1, W, 7.78, 16.9, (0, junto(i-1)))

    # Continuous mouldings
    techo = C('8d877a')
    C_.anillo(molde, BAJO, [(0, 6.05), (.05, 6.07), (.05, 6.33), (.12, 6.38), (.12, 6.44), (.34, 6.5), (.38, 6.53), (.38, 6.61), (.06, 6.68),
                            (.06, 7.58), (.16, 7.64), (.16, 7.74), (0, 7.79)], calle,
              [BAJO, BAJO, BAJO, BAJO, BAJO, BAJO, SUCIO, techo, ALTO, ALTO, SUCIO, techo])
    C_.anillo(medio, MOLDE, [(0, 11.78), (.1, 11.82), (.1, 11.92), (.04, 11.95), (.04, 12.58), (.12, 12.63), (.52, 12.66), (.6, 12.74), (.6, 12.85), (.03, 13.02)], alas,
              [MOLDE, MOLDE, MOLDE, ALTO, MOLDE, MOLDE, MOLDE, SUCIO, techo])
    C_.anillo(medio, MOLDE, [(0, 13.55), (.09, 13.57), (.09, 13.68), (0, 13.7)], alas)
    for y in (16.45, 17.0):
        C_.anillo(medio, MOLDE, [(0, y), (.06, y+.02), (.06, y+.1), (0, y+.12)], alas)
    C_.anillo(coron, ALTO, [(0, 17.3), (.1, 17.34), (.12, 17.5), (.34, 17.68), (.42, 17.76), (.5, 17.8), (.5, 17.98), (.05, 18.12), (.05, 18.98), (.13, 19.04), (.13, 19.2), (-.3, 19.22)],
              alas, [MOLDE, MOLDE, MOLDE, MOLDE, MOLDE, SUCIO, techo, ALTO, ALTO, SUCIO, techo])
    C_.anillo(coron, ALTO, [(0, 16.88), (.34, 16.9), (.34, 17.1), (.4, 17.12), (.4, 17.36), (.2, 17.42), (.2, 18.02), (.26, 18.06), (.28, 18.44), (.66, 18.48), (.8, 18.62), (.8, 18.8),
                            (.05, 18.96), (.05, 19.08), (.12, 19.1), (.12, 19.2), (-.3, 19.22)],
              sur, [MOLDE, ALTO, ALTO, MOLDE, MOLDE, ALTO, MOLDE, MOLDE, MOLDE, MOLDE, SUCIO, techo, ALTO, ALTO, SUCIO, techo])
    # Backs of the parapets
    filas = C_.lados([-.3 if i in calle else 0 for i in range(n)])
    for i in calle:
        p, q = filas[i]
        coron.face(SUCIO, (*q, P0+18.1), (*p, P0+18.1), (*p, P0+19.22), (*q, P0+19.22))
    C_.nucleo(ALTO, base, 18.15, calle)

    # South front: crest, palmettes, flagpole, sign strip, steps and palms
    s9 = [i for i in sur if tags[i] == '9' and largo[i] > 1]
    for i in s9+[i for i in sur if tags[i] != '9' and largo[i] > 1]:
        h = frente(i, altos[tags[i]])
        W = h.width
        if tags[i] != '9':
            for u in ((.45, W-.4) if tags[i] == '8' else (.4, W-.45)):
                palmeta(h, u, 19.2, .95)
        elif W < 9:
            for u in (.45, W-.45):
                palmeta(h, u, 19.2, 1.0)
        else:
            c = W/2
            alto = [(c-2.9, 19.2), (c-2.9, 19.75), (c-2.3, 19.85), (c-2.15, 20.5)]+[(c-2.05*cos(pi*k/10), 20.5+1.5*sin(pi*k/10)) for k in range(11)]
            alto += [(c+2.15, 20.5), (c+2.3, 19.85), (c+2.9, 19.75), (c+2.9, 19.2)]
            alto = Polygon(alto).buffer(0)
            h.relieve(ALTO, alto, -.45, .05, h.part, atras=True)
            h.relieve(MOLDE, alto.difference(alto.buffer(-.2)).intersection(box(c-2.4, 20.3, c+2.4, 23)), .05, .24, h.part)
            h.disco(MOLDE, c, 20.55, .62, .05, .2, 12, .85)
            h.disco(ALTO, c, 20.55, .46, .2, .27, 12, .68)
            hojarasca(h, c-1.95, c+1.95, 19.4, 21.5, MOLDE, .05, union_all([Polygon([(c+.7*cos(tau*k/12), 20.55+.95*sin(tau*k/12)) for k in range(12)]), box(c-3, 19, c+3, 22.5).difference(alto.buffer(-.25))]), 20)
            for s in (-1, 1):
                h.disco(MOLDE, c+s*2.45, 19.85, .3, .05, .2, 9)
                h.disco(ALTO, c+s*2.45, 19.85, .14, .2, .27, 7)
            p, q = h.at(c, 11.9, .15), h.at(c-.15, 15.2, 2.3)
            h.near.tube(M('d8d6cf'), [p, q], .035, 5)
            h.near.tube(M('5a5a55'), [h.at(c, 13.2, .1), h.at(c-.06, 13.2, 1.0)], .02, 4)
            h.box(C('cbb88f'), c-2.6, c+2.6, 6.07, 6.34, .05, .12, h.near)
            h.quad(C('b9a67e'), c-2.5, c+2.5, 6.11, 6.3, .125, h.near)
            gradas(h.near, PIEDRA, h, c-5.0, c+5.0, 1.08, .95, .17, .32, .32)
            # The outer two stand on the pavement, clear of the rounded ends of the flight.
            for u, a, d in ((c-7.75, 1.2, 1.15), (c-1.72, 1.0, .55), (c+1.72, 1.9, .55), (c+7.75, 1.5, 1.15)):
                y = 1.08 if abs(u-c) < 5 else h.cota(u, d)
                x, z, _ = h.at(u, 0, d)
                palma(h.near, x, z, P0+y-(.03 if abs(u-c) < 5 else 0), a, 1.1, 10, C('9a5b3c'))
            for u in (c-4.1, c+4.2):
                x, z, _ = h.at(u, 0, .5)
                for _ in range(1):
                    palma(h.near, x, z, P0+1.08, .35, .6, 8, C('9a5b3c'))
    # Spouts at the pavilion corners
    for i in s9:
        h = frente(i, altos['9'])
        if h.width < 9:
            for u in (.1, h.width-.1):
                h.near.tube(MOLDE, [h.at(u, 18.9, .6), h.at(u, 18.95, 1.15)], .09, 6)

    # Balconies of the two long walls, with their doors, steps and cables
    for t in ('6', '12'):
        i = [i for i in calle if tags[i] == t and largo[i] > 9 and abs(largo[i]-.345*L6) < .6][0]
        f = frente(i, altos[t])
        W = f.width
        cs = [x*f.total-f.u0 for x in nueve[3:6]]
        a, b, D = .12, W-.12, 1.3
        f.box(ALTO, a, b, 6.62, 6.92, 0, D)
        f.perfil(MOLDE, a+.08, b-.08, [(0, 6.63), (D-.06, 6.63), (D-.2, 6.48), (0, 6.48)])
        for c in cs:
            for s in (-1, 1):
                for v in (1.28, 1.72):
                    if a+.15 < c+s*v < b-.15:
                        f.voluta(BAJO, c+s*v, .3, 6.5, .95, D*.86)
        f.box(SUCIO, a, b, 6.66, 6.78, D, D+.01, f.near)
        for u in (a, a+(b-a)/3-.15, a+2*(b-a)/3-.15, b-.3):
            f.box(ALTO, u, u+.3, 6.92, 7.95, D-.32, D-.02, back=True)
            f.box(MOLDE, u-.05, u+.35, 7.95, 8.05, D-.37, D+.03, f.near, True)
        oxido = M('4a3a31')
        for k in range(3):
            p, q = a+(b-a)*k/3+.3-(.15 if k else 0), a+(b-a)*(k+1)/3-(.15 if k < 2 else .3)
            for lo, hi in ((7.82, 7.87), (7.02, 7.05)):
                f.box(oxido, p, q, lo, hi, D-.19, D-.15, f.near, True)
            m = round((q-p)/.13)
            for j in range(m):
                u = p+(q-p)*(j+.5)/m
                f.quad(oxido, u-.011, u+.011, 7.05, 7.82, D-.17, f.near)
        for u in (a+.1, b-.14):
            f.box(oxido, u, u+.04, 7.82, 7.87, 0, D-.3, f.near, True)
            for j in range(8):
                f.box(oxido, u, u+.02, 6.92, 7.82, .08+j*.12, .1+j*.12, f.near, True)
        condensador(f, a+.5 if t == '6' else b-1.5, 7.05, .1)
        if t == '6':
            # Landing and side flights: the map's street lies lower than the real one.
            y, D2 = -.6, 1.3
            bloque, peldano, junta = C('a7a091'), C('bcb5a6'), C('857f72')
            f.box(bloque, .5, W-.5, base, y, .12, D2, f.near)
            for k in range(1, 5):
                f.quad(junta, .5, W-.5, y-.08-.6*k, y-.045-.6*k, D2+.006, f.near)
            f.box(MARMOL, .45, W-.45, y-.08, y, .12, D2+.05, f.near)
            for s in (-1, 1):
                k, u = 0, .5 if s < 0 else W-.5
                while k < 24:
                    k += 1
                    v, yy = u+s*.28, y-k*.165
                    if yy < f.cota(v, .9)+.02:
                        break
                    f.box(peldano, min(u, v), max(u, v), base, yy-.06, .3, D2, f.near, True)
                    f.quad(junta, min(u, v), max(u, v), yy-.085, yy-.06, D2+.005, f.near)
                    f.box(MARMOL, min(u, v), max(u, v), yy-.06, yy, .3, D2+.03, f.near, True)
                    u = v
                top = .5 if s < 0 else W-.5
                f.near.tube(NEGRO, [f.at(top, y+.95, D2-.06), f.at(u, y-k*.165+.95, D2-.06), f.at(u+s*.1, y-k*.165+.3, D2-.06)], .025, 4)
                for j in range(0, k+1, 3):
                    w0 = top+s*.28*j
                    f.near.tube(NEGRO, [f.at(w0, y-j*.165, D2-.06), f.at(w0, y-j*.165+.95, D2-.06)], .016, 3)
            f.near.tube(NEGRO, [f.at(.5, y+.95, D2-.06), f.at(W-.5, y+.95, D2-.06)], .025, 4)
            for j in range(round(W/1.1)):
                u = .5+(W-1)*j/(round(W/1.1)-1)
                f.near.tube(NEGRO, [f.at(u, y, D2-.06), f.at(u, y+.95, D2-.06)], .016, 3)
        else:
            gradas(f.near, PIEDRA, f, .7, W-.7, 1.18, .5, .17, .3)
            s = [i for i in calle if tags[i] == t and i != 0 and largo[i] > 9 and dist(ring[i], V['sw1']) < 1][0]
            k = frente(s, altos[t])
            for y0, y1, v in ((6.75, 6.72, .03), (6.95, 6.9, .12)):
                k.near.tube(M('1d1f20'), [k.at(k.width*j/8, y0+(y1-y0)*j/8-v*sin(pi*j/8), .1) for j in range(9)], .014, 3)
            k.near.tube(M('1d1f20'), [k.at(3.4*j/6, 7.9+1.6*j/6-.35*sin(pi*j/6), .12+.9*(1-j/6)) for j in range(7)], .013, 3)
    # Condensers and pots on the ground beside the south-east court, palms in the south-west court
    for i in alas+sur:
        f = frente(i, altos[tags[i]])
        if tags[i] == '8' and f.width > 2:
            for u in ((1.0, 2.1) if i in sur else (f.width*.72,)):
                condensador(f, u, f.cota(u+.4, .6), .38, True)
            if i not in sur:
                x, z, _ = f.at(.55, 0, .75)
                palma(f.near, x, z, P0+f.cota(.55, .75), 1.5, 1.0, 9, C('9a5b3c'))
        if tags[i] == '11' or (tags[i] == '10' and f.width > 2):
            us = (1.25, 4.0, 6.85, 9.6) if tags[i] == '11' else (1.0, f.width-1.0)
            for u in us:
                x, z, _ = f.at(u, 0, .7)
                palma(f.near, x, z, P0+f.cota(u, .7)-.05, rng.uniform(.9, 1.6), 1.15, 10)
        if tags[i] == '11':
            f.near.tube(M('1d1f20'), [f.at(f.width-.12, y, .05) for y in (19.0, 13.1)], .014, 3)
            f.near.tube(M('1d1f20'), [f.at(f.width-.12, y, .08) for y in (11.7, 7.9)], .014, 3)
            f.near.tube(M('1d1f20'), [f.at(f.width-.1, y, .08) for y in (6.0, 1.9)], .014, 3)
        if tags[i] == '13':
            for u in (f.width-4.9, f.width-1.3):
                x, z, _ = f.at(u, 0, 1.0)
                palma(f.near, x, z, P0+f.cota(u, 1.0), 1.6, 1.4, 12, C('33363a'))

    # Roofs: low red sheet on the wings, three flat red monitors, ribbed glass over the court
    techos = C_.parte('cubiertas')
    dentro = [p for p, _ in filas]
    patio = Polygon([(-1451.79, 1927.8), (-1435.62, 1929.0), (-1437.16, 1948.4), (-1453.3, 1947.1)])
    torre = Polygon([(-1454.9, 1910.0), (-1428.5, 1912.0), (-1430.09, 1928.1), (-1455.5, 1926.1)])
    todo = Polygon(dentro).buffer(0)
    tapa(C_.core, C('8f8a80'), todo.difference(patio).difference(torre), P0+18.16)

    def paño(p, q, r, s, y0, y1):
        faldon(techos, ROJO, [(*p, P0+y0), (*q, P0+y0), (*r, P0+y1), (*s, P0+y1)], C('7a2a2e'))
    m = .75
    paño((-1418.8, 1919.1), (-1421.25, 1950.4), (-1436.9, 1949.2), (-1434.6, 1920.1), 18.35, 19.0)
    paño((-1469.4, 1946.6), (-1466.95, 1915.3), (-1455.9, 1916.3), (-1453.4, 1947.6), 18.35, 19.0)
    paño((-1434.2, 1964.6), (-1459.8, 1962.6), (-1458.9, 1950.6), (-1433.2, 1952.6), 18.35, 19.0)
    for c, a, L in (((-1427.9, 1935.6), axis(V['ne'], V['se1']), 17), ((-1461.2, 1934.2), axis(V['nw'], V['sw1']), 17), ((-1446.5, 1957.4), axis(V['sw'], V['se']), 15)):
        techos.bar(C('93333a'), c, a, L, 3.4, P0+18.5, P0+19.75)
        techos.bar(G('b03a40', 'zinc'), c, a, L+.5, 3.9, P0+19.75, P0+19.87)
        for k in range(round(L/1.6)):
            for s in (-1, 1):
                x = shift(c, a, -L/2+.8+k*1.6, s*1.71)
                cerca['9'].bar(HIERRO, x, a, 1.0, .03, P0+19.05, P0+19.55)
    # Court vault: eight glazed strips between two gables
    A, B, Cc, D_ = list(patio.exterior.coords)[:4]
    nr = 8
    hilo = lambda p, q, k: (p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k)
    alto = lambda k: P0+18.9+1.7*sin(pi*k)
    for k in range(nr):
        s, t = k/nr, (k+1)/nr
        p, q, r, u = hilo(A, B, s), hilo(A, B, t), hilo(D_, Cc, t), hilo(D_, Cc, s)
        techos.face(V_COURT, (*p, alto(s)), (*q, alto(t)), (*r, alto(t)), (*u, alto(s)))
        for e0, e1 in ((p, q), (r, u)):
            ka, kb = (s, t) if e0 is p else (t, s)
            techos.face(C('9aa3aa'), (*e0, P0+18.15), (*e1, P0+18.15), (*e1, alto(kb)), (*e0, alto(ka)))
        for j in range(1, 10):
            x, y = hilo(p, u, j/10), hilo(q, r, j/10)
            cerca['9'].tube(M('7d8890'), [(*x, alto(s)+.03), (*y, alto(t)+.03)], .035, 3)
    for e0, e1 in ((B, Cc), (D_, A)):
        techos.face(C('9aa3aa'), (*e0, P0+18.15), (*e1, P0+18.15), (*e1, P0+18.9), (*e0, P0+18.9))
    for x, z in ((-1424.5, 1924.5), (-1463.4, 1922.6), (-1441.0, 1953.6)):
        equipo(cerca['9'], x, z, P0+18.9, (1, 0))
    scene.counts['edificios'] += 1


V_COURT = V('7f939c')


# Teatro Nacional -------------------------------------------------------------------
NW, B, A, NE = (-1457.33, 1884.9), (-1452.28, 1885.29), (-1426.85, 1887.26), (-1421.59, 1887.67)
WS, ES, WO, EO = (-1454.64, 1915.34), (-1429.23, 1917.31), (-1459.69, 1914.96), (-1423.95, 1917.73)


def estatua(f, u, y, lira):
    """Classical figure in a niche: draped lathe with arms, head and an attribute."""
    x, z, h = f.at(u, y, -.22)
    N = f.near
    N.bar(BLANCO, (x, z), f.a, .85, .5, h-.3, h)
    N.bar(BLANCO, (x, z), f.a, .7, .42, h, h+.12)
    h += .12
    for lo, hi, a, b in ((0, .12, .27, .24), (.12, .95, .24, .17), (.95, 1.12, .18, .2), (1.12, 1.42, .2, .23), (1.42, 1.52, .23, .09), (1.52, 1.6, .07, .07),
                         (1.6, 1.72, .08, .125), (1.72, 1.86, .125, .11), (1.86, 1.93, .11, .03)):
        N.post(BLANCO, (x, z), (x, z), h+lo, h+hi, a, b, 9, False)
    P = lambda du, dy, dd: f.at(u+du, y+.12+dy, -.22+dd)
    for k in range(5):      # folds of the robe
        t = -.16+.08*k
        N.tube(SOMBRA, [P(t, .05, .24), P(t*.8+.03, .55, .21), P(t*.6, 1.0, .18)], .022, 3)
    N.tube(BLANCO, [P(-.2, 1.38, 0), P(-.3, 1.1, .1), P(-.1, 1.05, .25)], .06, 5)
    N.tube(BLANCO, [P(.2, 1.38, 0), P(.33, 1.15, .1), P(.2 if lira else .28, 1.4 if lira else .85, .26)], .06, 5)
    N.tube(BLANCO, [P(-.22, 1.35, .1), P(0, 1.12, .22), P(.2, .8, .2)], .05, 4)
    if lira:
        N.tube(BLANCO, [P(.1, 1.1, .3), P(.02, 1.35, .3), P(.08, 1.6, .3)], .03, 4)
        N.tube(BLANCO, [P(.28, 1.1, .3), P(.38, 1.35, .3), P(.32, 1.6, .3)], .03, 4)
        N.tube(BLANCO, [P(.08, 1.55, .3), P(.32, 1.55, .3)], .025, 4)
        N.tube(BLANCO, [P(.1, 1.1, .3), P(.28, 1.1, .3)], .05, 4)
    else:
        N.tube(BLANCO, [P(.28, .85, .26), P(.3, .6, .24)], .05, 4)


def medallon(f, u, y):
    f.disco(SOMBRA, u, y, .45, 0, .05, 14)
    f.relieve(BLANCO, Point(u, y).buffer(.45, 4).difference(Point(u, y).buffer(.36, 4)), 0, .11)
    f.disco(BLANCO, u, y+.07, .13, .05, .15, 8, .17)
    f.relieve(BLANCO, [(u-.22, y-.28), (u-.1, y-.1), (u+.1, y-.1), (u+.22, y-.28)], .05, .11)
    f.relieve(BLANCO, [(u-.16, y+.42), (u-.26, y+.58), (u, y+.52), (u+.26, y+.58), (u+.16, y+.42)], 0, .09)


def puerta_teatro(f, c, w, y0, spring, e=-.5):
    a, b = c-w/2, c+w/2
    hondo, claro = C('0e0807'), C('573e32')
    f.quad(PUERTA_T, a, b, y0, spring, e, f.near)
    f.poly(hondo, arc(a, b, spring, w/2, 12), e, f.near)
    f.abanico(C('6f5f45'), a, b, spring, e+.03, 11, .3, .03)
    f.relieve(C('6f5f45'), orla(arco(c-w*.33, c+w*.33, spring, spring), .04), e, e+.035, lados=False)
    f.box(PUERTA_T, a, b, spring-.08, spring+.08, e, e+.1, f.near)
    L, H = w/2, spring-.08-y0
    for i in range(2):
        for j, (lo, hi) in enumerate(((.03, .15), (.17, .29), (.31, .43), (.57, .69), (.71, .83), (.85, .97))):
            for k in range(2):
                p = a+i*L+.1+k*(L-.17)/2
                q = p+(L-.17)/2-.05
                f.quad(hondo, p, q, y0+H*lo, y0+H*hi, e+.012, f.near)
                f.quad(claro, p+.045, q-.045, y0+H*lo+.045, y0+H*hi-.045, e+.03, f.near)
        m = a+(i+.5)*L+.015
        f.disco(claro, m, y0+H*.5, .22, e, e+.05, 10)
        s = 1 if i else -1
        f.disco(LATON, c+s*.2, y0+H*.47, .1, e, e+.06, 8)
        f.box(LATON, c+s*.1-.02, c+s*.1+.02, y0+.85, y0+1.5, e+.04, e+.12, f.near, True)
    f.quad(hondo, c-.012, c+.012, y0, spring-.08, e+.02, f.near)


def teatro():
    """Teatro Nacional: main front, auditorium over the terraces, porticoes and stage tower."""
    L2 = dist(B, A)
    frente_r = quiebres(B, A, [(.29*L2, .715*L2, .28)])
    ring = [WS]+frente_r+[ES]
    n = len(ring)
    T = Cuerpo('Teatro Nacional', ring, T0)
    ultimo = n-1
    fachada = list(range(1, n-2))        # front pieces
    oeste, este = 0, n-2
    base = min(scene.walk_y(*p) for p in (NW, B, A, NE, EO))-T0-.5
    mid, alto, near = T.parte('frente bajo'), T.parte('frente alto'), T.parte('detalle del frente', True)
    lat, latn = T.parte('sala'), T.parte('detalle de la sala', True)
    podio = C('9b9d9f')
    T.nucleo(BLANCO, base, 12.9, [*fachada, oeste, este])

    grandes = [i for i in fachada if dist(ring[i], ring[i+1]) > 1]
    for i in fachada:
        g, h = T.muro(i, mid, near), T.muro(i, alto, near)
        W = g.width
        if W < 1:
            g.quad(BLANCO, 0, W, base, 6.1, 0)
            h.quad(BLANCO, 0, W, 6.1, 13.9, 0)
            continue
        centro = W > 9
        u0 = (g.p[0]-A[0])*g.a[0]+(g.p[1]-A[1])*g.a[1]
        U = lambda k: k*L2-u0
        fondo = C(shade(BLANCO[1], .8))
        if centro:
            cs = [U(k) for k in (.373, .4925, .613)]
            w, y0, s = 1.95, .5, 4.55-.975
            g.pared(fondo, rect(0, W, base, 6.1), [arco(c-w/2, c+w/2, y0, s) for c in cs], reveal=.5, jamb=BLANCO)
            g.sillares(BLANCO, 0, W, 1.78, 6.05, [(c, w, y0, s) for c in cs], 10, marco=.12)
            for c in cs:
                g.relieve(BLANCO, orla(arco(c-w/2, c+w/2, y0, s), .12), 0, .06)
                puerta_teatro(g, c, w, y0, s)
            for k in (.432, .5525):
                medallon(g, U(k), 4.15)
            libres = [(0, cs[0]-w/2-.12), (cs[0]+w/2+.12, cs[1]-w/2-.12), (cs[1]+w/2+.12, cs[2]-w/2-.12), (cs[2]+w/2+.12, W)]
        else:
            c = W/2
            w, y0, s = 1.25, 1.95, 4.15
            g.pared(fondo, rect(0, W, base, 6.1), [arco(c-w/2, c+w/2, y0, s)], reveal=.05, jamb=BLANCO, lejos=False)
            # Half-round niche
            pts = [(c+w/2*cos(pi*k/6), -w/2*.85*sin(pi*k/6)) for k in range(7)]
            for p, q in zip(pts, pts[1:]):
                near.face(SOMBRA, g.at(p[0], y0, p[1]), g.at(q[0], y0, q[1]), g.at(q[0], s, q[1]), g.at(p[0], s, p[1]))
                near.face(SOMBRA, g.at(p[0], s, p[1]), g.at(q[0], s, q[1]), g.at(c+(q[0]-c)*.6, s+.45, q[1]*.6), g.at(c+(p[0]-c)*.6, s+.45, p[1]*.6))
                near.face(SOMBRA, g.at(c+(p[0]-c)*.6, s+.45, p[1]*.6), g.at(c+(q[0]-c)*.6, s+.45, q[1]*.6), g.at(c, s+w/2, 0))
            near.face(BLANCO, *[g.at(u, y0, d) for u, d in reversed(pts)])
            g.sillares(BLANCO, 0, W, 1.78, 6.05, [(c, w, y0, s)], 10, marco=.1)
            g.relieve(BLANCO, orla(arco(c-w/2, c+w/2, y0, s), .1), 0, .07)
            estatua(g, c, y0+.2, u0 > L2/2)
            for du in (-1.25, 1.25):
                medallon(g, c+du, 5.15)
            libres = [(0, W)]
        zoc = [(0, 1.78), (.13, 1.7), (.2, 1.6), (.2, 1.48), (.1, 1.42), (.1, .92), (.16, .88), (.16, -.02), (.34, -.12), (.34, base)]
        ez, ed = T.esquinas(i)
        ez, ed = (0 if i == fachada[-1] else ez), (0 if i == fachada[0] else ed)
        for a, b in libres:
            g.perfil(BLANCO, a, b, zoc, mid, colores=[SOMBRA, BLANCO, BLANCO, BLANCO, BLANCO, AZUL, AZUL, podio, podio],
                     esq=(ez if a < .01 else 0, ed if b > W-.01 else 0))

        # Upper floor
        if centro:
            cs = [U(k) for k in (.3735, .4925, .6115)]
            w, y0, s = 1.4, 7.82, 10.5-.7
            h.pared(BLANCO, rect(0, W, 6.1, 13.0), [arco(c-w/2, c+w/2, y0, s) for c in cs], reveal=.3)
            for c in cs:
                h.poly(VIDRIO, arc(c-w/2, c+w/2, s, w/2, 10), -.3, near)
                hojas(h, c-w/2, c+w/2, y0, s, -.3, C('2e2a28'), 3)
                h.abanico(C('2e2a28'), c-w/2, c+w/2, s, -.28, 3, .25)
                h.relieve(BLANCO, orla(arco(c-w/2, c+w/2, s, s), .22), 0, .1)
                h.relieve(SOMBRA, orla(arco(c-w/2-.22, c+w/2+.22, s, s), .07), 0, .15)
                h.voluta(BLANCO, c, .26, s+w/2+.4, .5, .24)
                h.disco(BLANCO, c, s+w/2+.72, .2, 0, .07, 10)
                for k in (-1, 1):
                    h.box(BLANCO, c+k*(w/2+.15)-.15, c+k*(w/2+.15)+.15, y0, s-.02, 0, .07, near)
                celosia(h, c-.62, c+.62, 7.0, 7.5, BLANCO, .06)
            for a, b in ((0, cs[0]-w/2-.3), (cs[0]+w/2+.3, cs[1]-w/2-.3), (cs[1]+w/2+.3, cs[2]-w/2-.3), (cs[2]+w/2+.3, W)):
                h.perfil(BLANCO, a, b, [(0, s+.1), (.12, s+.1), (.12, s-.02), (.06, s-.1), (0, s-.1)])
            for k in (.314, .433, .552, .671):
                u = U(k)
                h.relieve(SOMBRA, rect(u-.33, u+.33, 10.05, 11.5), 0, .03)
                h.relieve(BLANCO, orla(rect(u-.33, u+.33, 10.05, 11.5), .06, False), 0, .07)
                h.disco(BLANCO, u, 11.15, .2, .03, .11, 9)
                h.disco(BLANCO, u, 10.75, .13, .03, .09, 7)
                for z in (-1, 1):
                    h.relieve(BLANCO, [(u+z*.04, 10.15), (u+z*.26, 10.3), (u+z*.2, 10.65), (u+z*.06, 10.5)], .03, .08)
                h.relieve(BLANCO, [(u-.05, 10.12), (u-.05, 10.6), (u+.05, 10.6), (u+.05, 10.12)], .03, .1)
            # Blank name strip with scrolled ends
            h.relieve(BLANCO, rect(U(.492)-3.0, U(.492)+3.0, 11.93-.02, 12.3), 0, .16)
            for z in (-1, 1):
                h.disco(BLANCO, U(.492)+z*3.05, 12.1, .22, 0, .18, 9)
        else:
            c, w = W/2, 1.4
            h.pared(BLANCO, rect(0, W, 6.1, 13.0), [rect(c-w/2, c+w/2, 7.88, 10.0)], reveal=.3)
            hojas(h, c-w/2, c+w/2, 7.88, 10.0, -.3, C('2e2a28'), 3)
            h.relieve(BLANCO, orla(rect(c-w/2, c+w/2, 7.88, 10.0), .2), 0, .1)
            frontis(h, c, w+.1, 10.05, BLANCO, .0, SOMBRA, .66, .26)
            for u in (1.35, W-1.35):        # rusticated strips
                for k in range(9):
                    y = 7.85+k*.425
                    h.box(BLANCO, u-.56, u+.56, y+.02, y+.405, 0, .09, near)
            hojarasca(h, c-1.5, c+1.5, 11.98, 12.34, BLANCO, .045, Point(-9, 0), 11)
        m = round(W/.5)
        for k in range(m):
            c = (k+.5)*W/m
            h.perfil(BLANCO, c-.09, c+.09, [(.05, 12.74), (.5, 12.74), (.5, 12.64), (.22, 12.48), (.05, 12.44)])
            if k % 2 == 0:
                h.quad(SOMBRA, c+.14, c+W/m-.14, 12.46, 12.68, .068, near)
    # Mouldings of the front and the foyer's returns
    L0 = dist(WS, B)
    fx = 4.69
    a0, a2 = axis(WS, B), axis(A, ES)
    wf, ef = shift(B, a0, -fx), shift(A, a2, fx)
    F = Cuerpo('Vestíbulo', [wf]+frente_r+[ef], T0)
    vueltas = list(range(0, len(F.ring)-1))
    solo = vueltas[1:-1]
    F.anillo(mid, BLANCO, [(0, 6.05), (.05, 6.07), (.05, 6.33), (.12, 6.38), (.12, 6.44), (.34, 6.5), (.38, 6.53), (.38, 6.62), (.06, 6.7), (.06, 7.58), (.16, 7.64), (.16, 7.75), (0, 7.8)], solo,
             [BLANCO]*8+[SOMBRA, BLANCO, BLANCO, BLANCO])
    F.anillo(alto, BLANCO, [(0, 11.7), (.1, 11.74), (.1, 11.9), (.04, 11.93), (.04, 12.4), (.12, 12.44), (.14, 12.72), (.54, 12.76), (.66, 12.9), (.72, 13.05), (.72, 13.16), (.05, 13.32),
                            (.05, 13.78), (.12, 13.82), (.12, 13.94), (-.3, 13.95)], vueltas)
    filas = F.lados([-.3]*(len(F.ring)))
    for i in vueltas:
        p, q = filas[i]
        alto.face(SOMBRA, (*q, T0+12.95), (*p, T0+12.95), (*p, T0+13.95), (*q, T0+13.95))
    tapa(T.core, C('2c3f38'), Polygon([p for p, _ in filas]).buffer(0), T0+13.0)
    for i in grandes:
        h = T.muro(i, alto, near)
        W = h.width
        if W > 9:
            for k in range(7):
                u = (k+.5)*W/7
                h.box(BLANCO, u-.42, u+.42, 13.95, 14.12, -.3, .1, alto, True)
            continue
        c = W/2
        # Pediment with carved tympanum over each pavilion
        tri = Polygon([(-.55, 13.32), (c, 15.2), (W+.55, 13.32)])
        hueco = tri.buffer(-.3, join_style='mitre')
        h.relieve(BLANCO, tri.difference(hueco), -.05, .7, alto)
        h.relieve(SOMBRA, hueco, -.05, .1, alto, lados=False)
        h.disco(BLANCO, c, 14.0, .33, .1, .26, 10, .4)
        hojarasca(h, c-2.1, c+2.1, 13.5, 14.5, BLANCO, .1, union_all([Point(c, 14).buffer(.4), box(-2, 13, W+2, 16).difference(hueco.buffer(-.04))]), 16)
        for s in (-1, 1):
            p, q = (c+s*(W/2+.6), 13.36), (c, 15.28)
            r, t = h.at(*p, .76), h.at(*q, .76)
            r2, t2 = h.at(*p, -.45), h.at(*q, -.45)
            alto.face(BLANCO, *((r, t, t2, r2) if s > 0 else (t, r, r2, t2)))
        # Attic block and leafy crest
        a, b = .95, W-.9
        h.box(BLANCO, a, b, 13.9, 15.1, -1.15, -.06, alto, True)
        h.box(BLANCO, a-.12, b+.12, 15.1, 15.32, -1.27, .06, alto, True)
        cres = union_all([Point(c+x, 15.3+y).buffer(r, 2) for x, y, r in ((0, .62, .42), (-.5, .42, .36), (.5, .42, .36), (-1.0, .22, .3), (1.0, .22, .3), (-1.45, .08, .2), (1.45, .08, .2))]).intersection(box(0, 15.3, W, 17))
        h.relieve(BLANCO, cres.simplify(.02), -.4, -.04, alto, atras=True)
        hojarasca(h, c-1.3, c+1.3, 15.35, 16.25, SOMBRA, -.04, box(-9, 15, 20, 18).difference(cres.buffer(-.06)), 9)
        h.disco(BLANCO, c, 15.85, .22, -.04, .1, 8, .28)

    # Canopy: ribbed sheet, flat soffit, lacy fringe and tie rods
    i = [i for i in grandes if dist(ring[i], ring[i+1]) > 9][0]
    f = T.muro(i, mid, near)
    W = f.width
    a, b, D = W/2-5.35, W/2+5.35, 3.75
    f.leanto(M('2f332f'), a, b, 6.3, 5.72, .1, D, part=mid)
    for k in range(1, 36):           # ribs of the sheet
        u = a+(b-a)*k/36
        near.tube(M('464b45'), [f.at(u, 6.31, .12), f.at(u, 5.73, D-.02)], .022, 3)
    f.quad(HIERRO, a, b, 5.38, 5.7, D, mid)
    f.box(C('dcd6cb'), a+.05, b-.05, 5.34, 5.4, .05, D-.05, mid, True)
    for u, v in ((a, 1), (b, -1)):
        mid.face(HIERRO, *[f.at(u, y, d) for y, d in ((5.38, .1), (5.38, D), (5.72, D), (6.3, .1))][::v])
    def encaje(at, L):
        """Iron lace: a row of small round drops under a pierced band."""
        m = round(L/.24)
        for k in range(m):
            c, r = (k+.5)*L/m, L/m*.46
            pts = [(c+r*cos(pi+pi*q/6), 5.3+r*1.1*sin(pi+pi*q/6)) for q in range(7)]
            near.face(HIERRO, *[at(u, y) for u, y in [(c+r, 5.4), (c-r, 5.4)]+pts])
            ojo = [(c+r*.36*cos(tau*q/6), 5.29-r*.3+r*.36*sin(tau*q/6)) for q in range(6)]
            near.face(M('b9bab4'), *[at(u, y, .006) for u, y in ojo[::-1]])
    encaje(lambda u, y, e=0: f.at(a+u, y, D+.03+e), b-a)
    encaje(lambda u, y, e=0: f.at(a-.01-e, y, .2+u), D-.2)
    encaje(lambda u, y, e=0: f.at(b+.01+e, y, .2+u), D-.2)
    for k in range(22):
        f.disco(M('4a4f49'), a+(k+.5)*(b-a)/22, 5.54, .085, D+.005, D+.035, 7)
    f.box(HIERRO, a-.04, b+.04, 5.68, 5.76, D-.03, D+.06, near, True)
    for k in range(5):
        u = a+.15+(b-a-.3)*k/4
        f.relieve(HIERRO, union_all([Point(u+x, 5.78+y).buffer(q, 2) for x, y, q in ((0, .12, .11), (-.16, .05, .08), (.16, .05, .08), (0, .24, .05))]).intersection(box(a-1, 5.76, b+1, 7)).simplify(.01), D-.02, D+.02, atras=True)
    for k in (.305, .43, .5525, .68):
        u = k*L2-((f.p[0]-A[0])*f.a[0]+(f.p[1]-A[1])*f.a[1])
        u = min(b-.15, max(a+.15, u))
        near.tube(NEGRO, [f.at(u, 7.25, .08), f.at(u, 5.78, D-.25)], .022, 4)
        f.disco(NEGRO, u, 7.25, .17, .06, .16, 8)
        x, z, h = f.at(u, 5.34, D*.55)
        near.post(GLOBO, (x, z), (x, z), h-.08, h, .1, .13, 7)
    fondo_gr = gradas(near, MARMOL, f, W/2-5.3, W/2+5.3, .5, .75, .165, .32)

    # Auditorium: side walls over the terraces
    for i, lado in ((oeste, 1), (este, -1)):
        f = T.muro(i, lat, latn)
        W = f.width
        X = (lambda k: k*W) if lado > 0 else (lambda k: (1-k)*W)
        vent = [X(k) for k in (.10, .29, .455, .62, .79)]
        lun = [X(k) for k in (.285, .45, .62, .78)]
        u_f, u_t = X(fx/W), X(.852)
        sala = (min(u_f, u_t), max(u_f, u_t))
        vest = (min(u_f, X(0)), max(u_f, X(0)))
        f.pared(BLANCO, rect(0, W, 6.4, 13.0), [rect(c-.55, c+.55, 7.75, 9.55) for c in vent], reveal=.28)
        f.pared(BLANCO, rect(*sala, 13.0, 15.75), [[(c-.66, 13.3)]+arc(c-.66, c+.66, 13.32, .66, 10)+[(c+.66, 13.3)] for c in lun], reveal=.25, lejos=False)
        for c in vent:
            hojas(f, c-.55, c+.55, 7.75, 9.55, -.28, C('2e2a28'), 3)
            f.relieve(BLANCO, orla(rect(c-.55, c+.55, 7.75, 9.55), .14), 0, .08)
            f.perfil(BLANCO, c-.95, c+.95, [(0, 9.98), (.28, 9.92), (.28, 9.82), (.1, 9.7), (0, 9.7)])
            # Crest joined to the hood: a scrolled gable with a shell and two volutes
            cresta = Polygon([(c-.86, 9.9), (c-.8, 10.06), (c-.56, 10.1), (c-.34, 10.22), (c-.2, 10.42), (c, 10.5), (c+.2, 10.42), (c+.34, 10.22), (c+.56, 10.1), (c+.8, 10.06), (c+.86, 9.9)])
            f.relieve(SOMBRA, cresta, 0, .17)
            f.relieve(BLANCO, cresta.difference(cresta.buffer(-.065)).intersection(box(c-2, 9.97, c+2, 11)), .17, .22)
            f.voluta(BLANCO, c, .24, 10.42, .5, .1, d=.17)
            for z in (-1, 1):
                f.disco(BLANCO, c+z*.52, 10.0, .1, .17, .24, 8)
                f.voluta(BLANCO, c+z*.72, .13, 9.72, .34, .17)
            f.perfil(BLANCO, c-.75, c+.75, [(0, 7.75), (.13, 7.75), (.13, 7.66), (0, 7.58)])
        for c in lun:
            f.poly(VIDRIO, [(c-.66, 13.3)]+arc(c-.66, c+.66, 13.32, .66, 10)+[(c+.66, 13.3)], -.25, latn)
            f.abanico(C('2e2a28'), c-.66, c+.66, 13.32, -.23, 3, .2)
            f.relieve(BLANCO, orla(arco(c-.66, c+.66, 13.3, 13.32), .11), 0, .06)
            f.box(BLANCO, c-.85, c+.85, 13.2, 13.3, 0, .12, latn)
        for y, h in ((6.45, .25), (11.66, .2), (12.5, .14)):
            x0, x1 = (0, W) if y < 7 else sala
            f.perfil(BLANCO, x0, x1, [(0, y+h), (.1, y+h), (.1, y+.06), (0, y)], lat)
    # Gabled roof: ridge in the middle, from the foyer to the stage tower
    a = axis(B, A)
    k2 = shift(B, a0, -25.75), shift(A, a2, 25.75)
    wn, en, wss, ess = wf, ef, k2[0], k2[1]
    medio = lambda p, q: ((p[0]+q[0])/2, (p[1]+q[1])/2)
    rn, rs = medio(wn, en), medio(wss, ess)
    ya, yc, v = T0+15.75, T0+18.2, .5
    dn = axis(rs, rn)
    rn2, kn = shift(rn, dn, .18), .18
    for p, q, s in ((wss, wn, -1), (ess, en, 1)):
        p2, q2 = shift(p, a, s*v), shift(shift(q, a, s*v), dn, kn)
        ye = ya-v*(yc-ya)/(L2/2)
        pts = [(*p2, ye), (*q2, ye), (*rn2, yc), (*rs, yc)]
        faldon(lat, GRANATE, pts if s < 0 else [pts[1], pts[0], pts[3], pts[2]], C('b5533a'))
        m = 17
        for k in range(m+1):            # pale standing seams running down the slope
            e, c = [tuple(u+(w-u)*k/m for u, w in zip(P, Q)) for P, Q in ((pts[0], pts[1]), (pts[3], pts[2]))]
            latn.tube(M('d9b9b4'), [(e[0], e[1], e[2]+.03), (c[0], c[1], c[2]+.03)], .04, 3)
    lat.tube(C('d8cfc8'), [(*rn2, yc+.05), (*rs, yc+.05)], .12, 4)
    fg = Muro(lat, latn, wn, en, T0)
    W = fg.width
    fg.pared(BLANCO, [(0, 12.9), (0, 15.75), (W/2, 18.2), (W, 15.75), (W, 12.9)])
    fg.relieve(SOMBRA, Point(W/2, 14.9).buffer(1.75, 6).difference(Point(W/2, 14.9).buffer(1.4, 6)).intersection(box(0, 14.9, W, 18)), 0, .09)
    fg.quad(HIERRO, W/2-.35, W/2+.35, 15.3, 15.75, .02, latn)
    fg.box(C('3b3f41'), W/2-.5, W/2+.5, 13.0, 14.3, 0, .04, latn)
    for u in (1.6, W-3.1):
        fg.quad(M('8f9594'), u, u+1.5, 14.0, 14.8, .02, latn)
        for k in range(5):
            fg.box(M('b5bab8'), u, u+1.5, 14.02+k*.16, 14.1+k*.16, 0, .05, latn)
    for u in (4.2, 5.6, W-5.9, W-4.6):
        x, z, _ = fg.at(u, 0, 1.1)
        equipo(latn, x, z, T0+13.0, a, 1.05, 1.05, 1.1)
    for s in (-.2, .2):                 # ladder on the foyer roof
        latn.tube(M('9aa0a0'), [fg.at(W/2+2+s, 13.02, .5), fg.at(W/2+2.1+s, 15.6, .1)], .025, 4)
    for k in range(8):
        latn.tube(M('9aa0a0'), [fg.at(W/2+1.8+.012*k, 13.2+k*.3, .47-k*.045), fg.at(W/2+2.2+.012*k, 13.2+k*.3, .47-k*.045)], .018, 3)

    # Stage tower
    dq = 15.3
    sw_, se_ = shift(k2[0], a0, -(dq-.3)), shift(k2[1], a2, dq-.3)
    # It stands on the palace datum, plus 0.7 m: its bracket cornice has to clear the palace parapet, as in the
    # photograph from the Malecón, and the map's street there lies about four metres lower than the real one.
    H0 = P0+.7
    S = Cuerpo('Caja escénica', [sw_, k2[0], k2[1], se_], H0)
    rosa, celeste, chapa = C('e7e0dc'), M('74aeb4'), G('6e3a33', 'zinc')
    dy = H0-T0
    torre, torren = S.parte('muros'), S.parte('detalle', True)
    corn = S.parte('cornisa')
    for i in range(4):
        f = S.muro(i, torre, torren, False)
        W = f.width
        f.quad(rosa, 0, W, (6.4 if i % 2 == 0 else 15.0 if i == 1 else 17)-dy, 25.2)
        for y in ((14.2, 15.8) if i % 2 == 0 else ())+(17.4, 19.0, 20.6, 22.2):
            f.quad(C('cfc8c3'), 0, W, y, y+.035, .006, torren)
        if i != 1:                      # blind arches; the north wall shows none in 2012 and 2024
            m = 3 if i % 2 == 0 else 5
            for k in range(m):
                c = (k+.5)*W/m
                f.relieve(SOMBRA, arco(c-.38, c+.38, 20.4, 21.5), 0, .015, torren, lados=False)
                f.relieve(rosa, orla(arco(c-.38, c+.38, 20.4, 21.5), .1, False), 0, .06, torren)
        m = round(W/.6)
        for k in range(m):
            c = (k+.5)*W/m
            f.perfil(BLANCO, c-.08, c+.08, [(0, 24.2), (.4, 24.2), (.4, 24.08), (0, 23.8)], torren)
        m = round(W/1.1)                # square sunk panels of the parapet
        for k in range(m):
            c = (k+.5)*W/m
            f.relieve(BLANCO, orla(rect(c-.3, c+.3, 24.87, 25.3), .07, False), .04, .09, torren)
            f.quad(C('bfbab5'), c-.3, c+.3, 24.87, 25.3, .046, torren)
    S.anillo(corn, BLANCO, [(0, 23.6), (.1, 23.64), (.1, 23.78), (0, 23.82), (0, 24.2), (.44, 24.24), (.56, 24.4), (.56, 24.6), (.04, 24.74), (.04, 25.42), (.12, 25.46), (.12, 25.58), (-.35, 25.6)], range(4))
    fl = S.lados([-.35]*4)
    for p, q in fl:
        corn.face(SOMBRA, (*q, H0+24.6), (*p, H0+24.6), (*p, H0+25.6), (*q, H0+25.6))
    dentro = [p for p, _ in fl]
    tapa(corn, C('8f8a80'), Polygon(dentro), H0+24.62)
    # Low gabled roof, ridge east to west, its two gable ends set back behind the parapet.
    ya_, yc_, sep = 25.45, 27.6, .9
    oo, ee = medio(dentro[0], dentro[1]), medio(dentro[3], dentro[2])
    lg = axis(oo, ee)
    at_ = lambda p, s: shift(p, lg, s)
    for p, q, r, t in ((dentro[1], dentro[2], ee, oo), (dentro[3], dentro[0], oo, ee)):
        s = 1 if r is ee else -1
        e0, e1, c1, c0 = at_(p, s*sep), at_(q, -s*sep), at_(r, -s*sep), at_(t, s*sep)
        faldon(corn, chapa, [(*e0, H0+ya_), (*e1, H0+ya_), (*c1, H0+yc_), (*c0, H0+yc_)][::1], C('5b5550'))
        for a_, b_ in (((e0, ya_), (c0, yc_)), ((e1, ya_), (c1, yc_)), ((e0, ya_), (e1, ya_))):   # pale blue edge sheet of 2018
            corn.tube(celeste, [(*a_[0], H0+a_[1]+.03), (*b_[0], H0+b_[1]+.03)], .1, 4)
    for lo, hi, c in ((dentro[0], dentro[1], oo), (dentro[2], dentro[3], ee)):
        s = (1 if c is oo else -1)*(sep+.5)
        g = Muro(corn, torren, at_(lo, s), at_(hi, s), H0)
        W = g.width
        alto_ = lambda u: ya_+(yc_-ya_)*(1-abs(u-W/2)/(W/2))-.06
        g.poly(rosa, [(.05, 24.62), (.05, alto_(.05)), (W/2, alto_(W/2)), (W-.05, alto_(W-.05)), (W-.05, 24.62)])
        for k in range(4):              # strip of small windows under the gable
            u = W/2-2.0+k*1.0
            g.quad(VIDRIO, u+.08, u+.92, 26.0, 26.6, .012, torren)
            g.relieve(C('4b4641'), orla(rect(u+.08, u+.92, 26.0, 26.6), .06, False), 0, .03, torren)
    # Square pedestals on the two northern corners: two stages and a rounded hood in relief
    for p, j in ((S.ring[1], 2), (S.ring[2], 1)):
        e, v = axis(p, S.ring[j]), axis(p, S.ring[0 if j == 2 else 3])
        q = shift(p, e, .74)
        q = (q[0]+v[0]*.74, q[1]+v[1]*.74)
        for w, lo, hi in ((1.62, 24.7, 25.72), (1.9, 25.72, 25.9), (1.56, 25.9, 26.74), (1.84, 26.74, 26.9), (1.5, 26.9, 27.0)):
            corn.bar(BLANCO, q, e, w, w, H0+lo, H0+hi)
        for d in ((-v[0], -v[1]), (-e[0], -e[1])):    # the two outer faces
            m = (q[0]+d[0]*.78, q[1]+d[1]*.78)
            l = (d[1]*.78, -d[0]*.78)
            k = Muro(corn, torren, (m[0]-l[0], m[1]-l[1]), (m[0]+l[0], m[1]+l[1]), H0)
            if k.n[0]*d[0]+k.n[1]*d[1] < 0:
                k = Muro(corn, torren, (m[0]+l[0], m[1]+l[1]), (m[0]-l[0], m[1]-l[1]), H0)
            c = k.width/2
            for r, b_ in ((.68, .1), (.42, .07)):
                k.relieve(BLANCO if r > .5 else SOMBRA, [(c+r*cos(pi*z/10), 25.92+r*1.05*sin(pi*z/10)) for z in range(11)]+[(c-(r-b_)*cos(pi*z/10), 25.92+(r-b_)*1.05*sin(pi*z/10)) for z in range(11)], 0, .07, torren)
            k.disco(SOMBRA, c, 25.3, .24, .03, .1, 12)

    portico(WO, NW, B, WS, 'pórtico oeste', 1, base)
    portico(EO, NE, A, ES, 'pórtico este', -1, base)
    scene.counts['edificios'] += 1


def portico(pal, esq, fren, ints, nombre, lado, base):
    """Open arcade beside the auditorium with terrace, balustrade and lamps.
    pal, esq: outer corners at the palace and at Avenida B. fren, ints: the same on the inner wall."""
    P = Cuerpo('Teatro '+nombre, [pal, esq, fren, ints] if lado > 0 else [pal, ints, fren, esq], T0)
    mid, near = P.parte('arcos'), P.parte('detalle', True)
    suelo_p = P.parte('suelo')
    f = Muro(mid, near, pal, esq, T0) if lado > 0 else Muro(mid, near, esq, pal, T0)
    W = f.width
    X = (lambda k: k*W) if lado > 0 else (lambda k: (1-k)*W)
    G_ = .75                          # pier depth
    # Finished floor over the map's terrain: a gentle ramp on the west, level on the east.
    dentro = dist(esq, fren)
    nivel = lambda k: max(scene.walk_y(*f.at(X(k), 0, d)[:2]) for d in (.1, -1.5, -3, -dentro))-T0
    if lado > 0:
        y_n, y_s = max(nivel(0), nivel(.1)-.05)+.06, max(nivel(1), nivel(.9)+.1)+.06
    else:
        y_n = y_s = max(.0, nivel(1)+.05)
    piso = lambda k: y_n+(y_s-y_n)*k
    podio = C('9b9d9f')
    claros = [(.05, .175, 0), *[(c-1.45/W, c+1.45/W, 1) for c in (.275, .425, .575, .725)], (.85, .965, 0)]
    vanos, arcs, rectos = [], [], []
    for a, b, es in claros:
        u0, u1 = sorted((X(a), X(b)))
        y = piso((a+b)/2)
        if es:
            s = 5.0-(u1-u0)/2
            vanos.append(arco(u0, u1, y, s))
            arcs.append(((u0+u1)/2, u1-u0, y, s))
        else:
            vanos.append(rect(u0, u1, y, 5.3))
            rectos.append((u0, u1, y, 5.3))
    fondo = C(shade(BLANCO[1], .8))
    f.pared(fondo, rect(0, W, base, 6.1), vanos, reveal=G_, jamb=BLANCO)
    f.sillares(BLANCO, 0, W, 1.78, 6.05, arcs, 10, marco=.24, rectos=rectos)
    # Inner face of the piers, seen from the walk
    g = Muro(mid, near, f.at(0, 0, -G_)[:2], f.at(W, 0, -G_)[:2], T0)
    g.pared(BLANCO, rect(0, W, base, 6.2), [[(W-u, y) for u, y in v] for v in vanos], reveal=.01)
    for c, w, y, s in arcs:
        f.relieve(BLANCO, orla(arco(c-w/2, c+w/2, s, s), .24), 0, .1)
        f.relieve(SOMBRA, orla(arco(c-w/2-.24, c+w/2+.24, s, s), .05), 0, .13)
        f.voluta(BLANCO, c, .36, s+w/2+.5, .62, .22)
        for k in (-1, 1):
            u = c+k*(w/2+.13)
            f.box(BLANCO, u-.3, u+.3, s-.24, s+.02, -.3, .15, near, True)
    for a, b, *_ in rectos:
        f.box(BLANCO, a-.2, b+.2, 5.3, 5.52, 0, .1, near)
    # Plinth on every pier, kept a step above the local floor
    piers = [0]+sorted(u for v in vanos for u in (min(p[0] for p in v), max(p[0] for p in v)))+[W]
    for a, b in zip(piers[::2], piers[1::2]):
        k = (a+b)/2/W if lado > 0 else 1-(a+b)/2/W
        top = max(1.78, piso(k)+1.0)
        az = max(.9, piso(k)+.55) if top > 1.8 else .9
        e_ = 1 if (a < .01 if lado > 0 else b > W-.01) else 0
        f.perfil(BLANCO, a, b, [(0, top), (.13, top-.08), (.2, top-.18), (.2, top-.3), (.1, top-.36), (.1, az+.02), (.16, az-.02), (.16, -.02), (.34, -.12), (.34, base)], mid,
                 colores=[SOMBRA, BLANCO, BLANCO, BLANCO, BLANCO, AZUL, AZUL, podio, podio], esq=(e_, 0) if lado > 0 else (0, e_))
        f.perfil(AZUL, a, b, [(-G_-.0, az), (-G_-.05, az-.02), (-G_-.05, piso(k)-.1)], near, tapas=False)
    for a, b in zip(piers[1::2], piers[2::2]):  # stylobate under the openings
        y = piso((a+b)/2/W if lado > 0 else 1-(a+b)/2/W)
        f.box(podio, a, b, base, y, -.1, .34, mid)
        f.box(SOMBRA, a, b, y-.1, y+.005, -.1, .38, near)
    if lado < 0:                     # stone steps up to the two middle arches
        for k in (.425, .575):
            gradas(near, PIEDRA, f, X(k)-1.42, X(k)+1.42, piso(k), .5, .165, .3, 0, 0)
    # Columns in the two square openings
    def toscana(u, d, y0, y1=5.3, r=.24):
        x, z, h = f.at(u, 0, d)
        near.bar(AZUL, (x, z), f.a, .78, .74, h+y0-.3, h+y0+.42)
        near.bar(BLANCO, (x, z), f.a, .72, .68, h+y0+.42, h+y0+.85)
        near.bar(BLANCO, (x, z), f.a, .8, .76, h+y0+.85, h+y0+.95)
        mid.post(BLANCO, (x, z), (x, z), h+y0+.95, h+y0+1.1, r+.09, r+.03, 10, False)
        mid.post(BLANCO, (x, z), (x, z), h+y0+1.1, h+y1-.34, r, r*.86, 10, False)
        near.post(BLANCO, (x, z), (x, z), h+y1-.34, h+y1-.16, r*.9, r+.08, 10, False)
        near.bar(BLANCO, (x, z), f.a, .68, .68, h+y1-.16, h+y1)
    toscana(X(.148), -.38, piso(.148))
    toscana(X(.06), -.38, piso(.06))
    toscana(X(.948), -.38, piso(.948))

    # End arch on Avenida B
    e = Muro(mid, near, esq, fren, T0) if lado > 0 else Muro(mid, near, fren, esq, T0)
    w = e.width
    c = w/2
    yp = piso(0)
    aw, s = 2.7, 4.7-1.35
    e.pared(fondo, rect(0, w, base, 6.1), [arco(c-aw/2, c+aw/2, yp, s)], reveal=G_, jamb=BLANCO)
    e.sillares(BLANCO, 0, w, 1.78, 6.05, [(c, aw, yp, s)], 10, marco=.16)
    e.relieve(BLANCO, orla(arco(c-aw/2, c+aw/2, max(yp, 1.78), s), .16), 0, .09)
    e.voluta(BLANCO, c, .36, s+aw/2+.52, .64, .24)
    e.disco(BLANCO, c, s+aw/2+.24, .17, .18, .32, 8, .22)
    for a, b in ((0, c-aw/2), (c+aw/2, w)):
        e.perfil(BLANCO, a, b, [(0, 1.78), (.13, 1.7), (.2, 1.6), (.2, 1.48), (.1, 1.42), (.1, .92), (.16, .88), (.16, -.02), (.34, -.12), (.34, base)], mid,
                 colores=[SOMBRA, BLANCO, BLANCO, BLANCO, BLANCO, AZUL, AZUL, podio, podio],
                 esq=(0, 1) if lado > 0 and a > 0 else (1, 0) if lado < 0 and a == 0 else (0, 0))
    e2 = Muro(mid, near, e.at(0, 0, -G_)[:2], e.at(w, 0, -G_)[:2], T0)
    e2.pared(BLANCO, rect(0, w, base, 6.2), [[(w-u, y) for u, y in arco(c-aw/2, c+aw/2, yp, s)]], reveal=.01)
    gradas(near, MARMOL, e, c-aw/2, c+aw/2, yp, .45, .165, .3)

    # Floor, ceiling beams and lanterns
    plano = [esq, fren, ints, pal] if lado > 0 else [fren, esq, pal, ints]
    alt = lambda k: T0+piso(k)
    q = [(*esq, alt(0)), (*fren, alt(0)), (*ints, alt(1)), (*pal, alt(1))]
    suelo_p.face(G('b99a86'), *(q if lado > 0 else q[::-1]))
    at = lambda k, v, y: (*[pal[j]*k+esq[j]*(1-k)+(ints[j]*k+fren[j]*(1-k)-pal[j]*k-esq[j]*(1-k))*v for j in (0, 1)], y)
    def tira(color, k0, k1, v0, v1, up=.008):
        p = [at(k0, v0, alt(k0)+up), at(k0, v1, alt(k0)+up), at(k1, v1, alt(k1)+up), at(k1, v0, alt(k1)+up)]
        near.face(color, *(p if lado > 0 else p[::-1]))
    for v0, v1, col in ((.24, .28, '7c8480'), (.28, .33, 'cfcabd'), (.33, .82, 'c9c2b4'), (.82, .87, 'cfcabd'), (.87, .91, '7c8480')):
        tira(G(col), .02, .98, v0, v1)
    nd = 44
    for j in range(nd):
        k = .03+.94*(j+.5)/nd
        for v in (.41, .575, .74):
            p = [at(k-.008, v, alt(k-.008)+.014), at(k, v+.05, alt(k)+.014), at(k+.008, v, alt(k+.008)+.014), at(k, v-.05, alt(k)+.014)]
            near.face(G(('b08c7c', '9aa39d')[j % 2]), *(p if lado > 0 else p[::-1]))
    plan = Polygon([esq, fren, ints, pal]).buffer(0)
    tapa(mid, SOMBRA, plan, T0+6.0, True)
    for k in (.2, .35, .5, .65, .815):
        p, r = at(k, .12, 0)[:2], at(k, 1, 0)[:2]
        m = ((p[0]+r[0])/2, (p[1]+r[1])/2)
        mid.bar(BLANCO, m, axis(p, r), dist(p, r), .5, T0+5.55, T0+6.0)
        near.bar(SOMBRA, m, axis(p, r), dist(p, r), .62, T0+5.48, T0+5.56)
    for k in (.12, .275, .425, .575, .725, .9):
        x, z, _ = at(k, .58, 0)
        h = T0+6.0
        fin = h-1.05 if piso(k) > 1.2 else h-1.4
        near.post(NEGRO, (x, z), (x, z), fin+.5, h, .012, .012, 3, False)
        near.post(NEGRO, (x, z), (x, z), fin+.38, fin+.55, .2, .05, 7)
        near.post(GLOBO, (x, z), (x, z), fin+.05, fin+.38, .1, .17, 12)
        near.post(NEGRO, (x, z), (x, z), fin-.06, fin+.06, .03, .12, 7)
    # Back wall with half columns, doors, half-round lights and plain panels
    b = Muro(mid, near, ints, fren, T0) if lado > 0 else Muro(mid, near, fren, ints, T0)
    Wb = b.width
    Y = (lambda k: k*Wb) if lado > 0 else (lambda k: (1-k)*Wb)
    puertas = [(Y(k), piso(k)) for k in (.425, .575)]
    huecos = [rect(c-.8, c+.8, y+(.64 if lado < 0 else .17), 3.95 if lado < 0 else 4.15) for c, y in puertas]
    b.pared(BLANCO, rect(0, Wb, base, 6.1), huecos, reveal=.2, lejos=False)
    for (c, y), v in zip(puertas, huecos):
        y0, y1 = v[0][1], v[1][1]
        b.quad(C('25211f'), c-.8, c+.8, y0, y1, -.2, near)
        for i in range(2):
            p, r = c-.8+i*.8+.07, c-.8+(i+1)*.8-.07
            for j in range(5):
                z = (y1-y0-.1)/5
                b.quad(C('131110'), p, r, y0+.06+j*z, y0+(j+1)*z, -.19, near)
                b.quad(C('3a3431'), p+.05, r-.05, y0+.11+j*z, y0+(j+1)*z-.05, -.17, near)
        b.relieve(BLANCO, orla(v, .12), 0, .07)
        r0 = 4.45 if lado < 0 else 4.6
        b.poly(VIDRIO, arc(c-.7, c+.7, r0, .7, 10), .012, near)
        b.abanico(C('25211f'), c-.7, c+.7, r0, .02, 5, .25)
        b.relieve(BLANCO, orla(arco(c-.7, c+.7, r0-.02, r0), .1, False), 0, .07)
        n = 4 if lado < 0 else 1
        for j in range(n):
            b.box(G('9c5545'), c-1.05-.0*j, c+1.05, piso(.5)-.4, y0-j*(y0-y)/n, 0, .32*(j+1), near)
    for k in (.11, .275, .725, .89):
        c, y = Y(k), piso(k)
        b.relieve(SOMBRA, rect(c-1.15, c+1.15, y+1.35, 4.9), 0, .01, lados=False)
        b.relieve(BLANCO, orla(rect(c-1.15, c+1.15, y+1.35, 4.9), .1, False), 0, .07)
        b.relieve(C('bdbbb5'), orla(rect(c-1.09, c+1.09, y+1.41, 4.84), .03, False), .01, .016, lados=False)
        b.relieve(BLANCO, orla(rect(c-.92, c+.92, y+1.58, 4.67), .05, False), .01, .035)
    for k in (.2, .35, .5, .65, .815):
        c, y = Y(k), piso(k)
        x, z, h = b.at(c, 0, .1)
        b.box(AZUL, c-.38, c+.38, y-.3, y+.5, 0, .45, near)
        b.box(BLANCO, c-.35, c+.35, y+.5, y+.95, 0, .42, near)
        near.post(BLANCO, (x, z), (x, z), h+y+.95, h+5.25, .23, .2, 8, False)
        b.box(BLANCO, c-.3, c+.3, 5.25, 5.5, 0, .38, near)
    for j in range(8):               # blue-grey foot of the back wall, following the floor
        k0, k1 = .01+.98*j/8, .01+.98*(j+1)/8
        free = not any(abs(Y((k0+k1)/2)-c) < 1.9 for c, _ in puertas)
        if free:
            b.quad(AZUL, *sorted((Y(k0), Y(k1))), piso(k0)-.3, max(piso(k0), piso(k1))+.55, .015, near)
    # South end wall with its arched door, against the palace
    z0 = Muro(mid, near, ints, pal, T0)
    wz, y = z0.width, piso(1)
    c, yd = wz/2+.1, y+(.85 if lado < 0 else .34)
    sp = 3.75 if lado < 0 else 4.35
    # The wall faces north, towards the walk.
    fn = z0 if z0.n[1] < 0 else Muro(mid, near, pal, ints, T0)
    fn.pared(BLANCO, rect(0, wz, base, 6.1), [arco(c-.75, c+.75, yd, sp)], d=.06, reveal=.04, lejos=False)
    fn.quad(C('25211f'), c-.75, c+.75, yd, sp, .03, near)
    fn.poly(VIDRIO, arc(c-.75, c+.75, sp, .75, 10), .03, near)
    fn.abanico(C('3a3431'), c-.75, c+.75, sp, .045, 7, .25)
    for i in range(2):
        p, r = c-.75+i*.75+.07, c-.75+(i+1)*.75-.05
        for j in range(4):
            z = (sp-yd-.1)/4
            fn.quad(C('3a3431'), p, r, yd+.08+j*z, yd+(j+1)*z, .045, near)
    fn.relieve(BLANCO, orla(arco(c-.75, c+.75, yd, sp), .13), .06, .13)
    n = 5 if lado < 0 else 2
    for j in range(n):
        fn.box(MARMOL, c-1.2, c+1.2, y-.3, yd-j*(yd-y)/n, .06, .5+.3*j, near)

    # Entablature, terrace, balustrade and lamps
    E = Cuerpo('Terraza '+nombre, [pal, esq, fren] if lado > 0 else [fren, esq, pal], T0)
    E.anillo(mid, BLANCO, [(0, 6.05), (.05, 6.07), (.05, 6.33), (.12, 6.38), (.12, 6.44), (.34, 6.5), (.38, 6.53), (.38, 6.62), (.02, 6.7), (-.42, 6.7)], [0, 1])
    tapa(mid, G('8f917c'), plan, T0+6.45)
    filas = E.lados([-.42, -.42, 0])
    for i in (0, 1):
        p, r = filas[i]
        near.face(SOMBRA, (*r, T0+6.45), (*p, T0+6.45), (*p, T0+6.7), (*r, T0+6.7))
    for w_, peds, luces in ((f, [X(k) for k in (.0, .17, .32, .47, .62, .78, .975)], (.17, .32, .47, .62)+((.78,) if lado < 0 else ())), (e, [], ())):
        L = w_.width
        peds = sorted(min(L-.3, max(.3, u)) for u in peds) if peds else [.3, L-.25]
        for u in peds:
            w_.box(BLANCO, u-.29, u+.29, 6.7, 7.62, -.5, .06, mid, True)
            w_.box(BLANCO, u-.36, u+.36, 7.62, 7.78, -.57, .13, near, True)
            w_.relieve(SOMBRA, rect(u-.17, u+.17, 6.95, 7.45), .06, .065, lados=False)
        for u0, u1 in zip(peds, peds[1:]):
            u0, u1 = u0+.29, u1-.29
            w_.box(BLANCO, u0, u1, 6.7, 6.84, -.4, -.06, near, True)
            w_.box(BLANCO, u0, u1, 7.56, 7.74, -.42, -.02, mid, True)
            m = max(1, round((u1-u0)/.31))
            for j in range(m):
                x, z, h = w_.at(u0+(u1-u0)*(j+.5)/m, 0, -.23)
                balaustre(near, x, z, h+6.84, .72, BLANCO)
        for k in luces:
            x, z, h = w_.at(X(k), 7.78, -.22)
            farola(near, x, z, h)
    x, z, h = f.at(X(0)+(.32 if lado > 0 else -.32), 7.78, -.24)
    farola(near, x, z, h)
    if lado > 0:                     # planters and equipment seen on the west terrace
        for k, w1 in ((.9, 1.3), (.95, .9)):
            x, z, _ = at(k, .6, 0)
            near.bar(C('a89a86'), (x, z), (1, 0), w1, .5, T0+6.45, T0+6.95)
            palma(near, x, z, T0+6.9, .2, .7, 8)
        equipo(near, *at(.83, .75, 0)[:2], T0+6.45)


palacio()
teatro()
scene.build('Individually composed Palacio Nacional and Teatro Nacional, with porticoes, roofs, court and stage tower', 190000, 9000, 18)
