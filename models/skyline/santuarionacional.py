# SPDX-License-Identifier: GPL-3.0-or-later
"""Santuario Nacional del Corazón de María (Obarrio) with its convent wing and the newer west block.

Measured from solved open photos (17 street panoramas of January 2024 and 14 Commons photos of 2012-16), on rectified
planes: front width, portal, tiers, ledges, gable, entrance platform, openings of wing and west block, roof edges,
transept with its bulge (1.0 m, error 0.3 m), canopy and apse. Heights carry about 0.4 m of error (0.6 m on the apse);
the entrance floor 0.04 m relative to the front. Estimated: depth of carving, statues, size of the planters, hidden sides.
Local frame: U along the avenue from the west corner of the mapped front, D into the lot, y over FLOOR (17.55 m).
"""
import sys
from math import atan2, ceil, cos, hypot, pi, radians, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
import shapely  # noqa: E402
from shapely import Polygon  # noqa: E402
from shapely.geometry import box  # noqa: E402
import street_flora as flora  # noqa: E402
from street_kit import Scene, blend, newell, polygons  # noqa: E402

scene = Scene(__file__, 1604)
RING = scene.data['w382498099']['points']
A0, B0 = RING[1], RING[2]
K = hypot(B0[0]-A0[0], B0[1]-A0[1])
UX, UZ = (B0[0]-A0[0])/K, (B0[1]-A0[1])/K
DX, DZ = -UZ, UX
FLOOR, FOOT = 17.55, -3.3   # Height origin over datum; hidden foot of every wall.
EJE = 52.15


def V(u, d, y):
    return A0[0]+UX*u+DX*d, A0[1]+UZ*u+DZ*d, FLOOR+y


def put(part, color, pts, n):
    """Face from local points, wound so that it looks along n = (u, d, y)."""
    pts = [p for i, p in enumerate(pts) if max(abs(a-b) for a, b in zip(p, pts[i-1])) > 1.5e-3]
    if len(pts) < 3:
        return
    sides = [[pts[k][e]-pts[0][e] for e in range(3)] for k in range(1, len(pts))]
    if max(hypot(a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]) for a, b in zip(sides, sides[1:])) < 1e-5:
        return
    m = newell(pts)
    if sum(a*b for a, b in zip(m, n)) < 0:
        pts = pts[::-1]
    part.face(color, *[V(*p) for p in pts])


def grid(part, color, rows, out, close=False):
    """Quads between rows of points. out(i, j, centre) gives the side to look at. Twisted quads are split."""
    for i in range(len(rows)-1):
        m = len(rows[i])
        for j in range(m if close else m-1):
            q = [rows[i][j], rows[i][(j+1) % m], rows[i+1][(j+1) % m], rows[i+1][j]]
            c = [sum(p[k] for p in q)/4 for k in range(3)]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                a, b = [[t[k][e]-t[0][e] for e in range(3)] for k in (1, 2)]
                x = a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]
                if hypot(*x) > 3e-5:
                    put(part, color, t, out(i, j, c))


class Plano:
    """Vertical plane. s to the right as seen from outside, y up, e outward."""
    def __init__(self, u, d, s, n):
        self.o, self.s, self.n = (u, d), s, n

    def at(self, s, y, e=0):
        return self.o[0]+self.s[0]*s+self.n[0]*e, self.o[1]+self.s[1]*s+self.n[1]*e, y

    def flat(self, part, color, shape, e=0):
        """Polygon in (s, y), with holes."""
        for g in polygons(shape.buffer(0)):
            if g.interiors or len(g.exterior.coords) > 5:
                faces = [t for t in shapely.constrained_delaunay_triangles(g).geoms if t.area > 2e-5]
            else:
                faces = [g]
            for t in faces:
                put(part, color, [self.at(a, b, e) for a, b in t.exterior.coords[:-1]], (*self.n, 0))

    def rim(self, part, color, pts, e0, e1, closed=True, inward=False):
        """Sides of an extruded outline. inward: reveals of an opening."""
        g = Polygon(pts)
        for i in range(0 if closed else 1, len(pts)):
            (a, b), (c, d) = pts[i-1], pts[i]
            h = hypot(c-a, d-b)
            if h < 1e-4:
                continue
            m = (d-b)/h, -(c-a)/h
            if g.exterior.is_ccw == inward:
                m = -m[0], -m[1]
            put(part, color, [self.at(a, b, e0), self.at(c, d, e0), self.at(c, d, e1), self.at(a, b, e1)], (self.s[0]*m[0], self.s[1]*m[0], m[1]))

    def prism(self, part, color, pts, e0, e1):
        self.flat(part, color, Polygon(pts), e1)
        self.rim(part, color, pts, e0, e1)

    def block(self, part, color, s0, s1, y0, y1, e0, e1):
        self.prism(part, color, [(s0, y0), (s1, y0), (s1, y1), (s0, y1)], e0, e1)

    def plan(self, part, color, pts, y0, y1, under=True):
        """Vertical extrusion of a plan in (s, e), open against the wall."""
        q = [self.at(s, 0, e) for s, e in pts]
        put(part, color, [(a, b, y1) for a, b, _ in q], (0, 0, 1))
        if under:
            put(part, color, [(a, b, y0) for a, b, _ in q], (0, 0, -1))
        c = sum(p[0] for p in q)/len(q), sum(p[1] for p in q)/len(q)
        for a, b in zip(q, q[1:]):
            m = -(b[1]-a[1]), b[0]-a[0]
            if m[0]*((a[0]+b[0])/2-c[0])+m[1]*((a[1]+b[1])/2-c[1]) < 0:
                m = -m[0], -m[1]
            put(part, color, [(a[0], a[1], y0), (b[0], b[1], y0), (b[0], b[1], y1), (a[0], a[1], y1)], (*m, 0))

    def loft(self, part, color, a, ea, b, eb):
        """Band between an outer path a and an inner path b with as many points."""
        for i in range(1, len(a)):
            q = [(*a[i-1], ea), (*a[i], ea), (*b[i], eb), (*b[i-1], eb)]
            p = [self.at(*v) for v in q]
            ds, dy, de = b[i][0]-a[i][0]+b[i-1][0]-a[i-1][0], b[i][1]-a[i][1]+b[i-1][1]-a[i-1][1], 2*(eb-ea)
            tx, ty = a[i][0]-a[i-1][0]+b[i][0]-b[i-1][0], a[i][1]-a[i-1][1]+b[i][1]-b[i-1][1]
            n = dy*0-de*ty, de*tx-ds*0, ds*ty-dy*tx
            m = (a[i][0]+a[i-1][0])/2, (a[i][1]+a[i-1][1])/2
            # Looks outward; a pure reveal looks at the axis of the opening.
            if n[2] < -1e-6 or (abs(n[2]) <= 1e-6 and n[0]*(0-m[0])+n[1]*(a[0][1]-m[1]) < 0):
                n = [-v for v in n]
            w = self.s[0]*n[0]+self.n[0]*n[2], self.s[1]*n[0]+self.n[1]*n[2], n[1]
            put(part, color, p[:3], w), put(part, color, [p[0], p[2], p[3]], w)


class Curvo(Plano):
    """Wall bowed outward b metres at s = c, as a parabola that ends at c-h and c+h."""
    def __init__(self, u, d, s, n, c, b, h):
        super().__init__(u, d, s, n)
        self.c, self.b, self.h = c, b, h
        self.cortes = [c+h*(i/3-1) for i in range(7)]

    def at(self, s, y, e=0):
        return super().at(s, y, e+self.b*max(0, 1-((s-self.c)/self.h)**2))

    def flat(self, part, color, shape, e=0):
        q = [-99, *self.cortes[1:-1], 99]
        for a, b in zip(q, q[1:]):
            super().flat(part, color, shape.intersection(box(a, -99, b, 99)), e)

    def densa(self, pts):
        """Outline with a point at every vertical cut."""
        out = [pts[0]]
        for (a, b), (c, d) in zip(pts, pts[1:]):
            out += [(s, b+(d-b)*(s-a)/(c-a)) for s in sorted(self.cortes, reverse=c < a) if min(a, c)+.02 < s < max(a, c)-.02]+[(c, d)]
        return out


def arco(c, r, y0, y1, n=8, rise=None):
    """Outline of an arched opening of half width r, top y1."""
    h = r if rise is None else rise
    return [(c-r, y0), *[(c-r*cos(pi*i/n), y1-h+h*sin(pi*i/n)) for i in range(n+1)], (c+r, y0)]


def torno(part, color, u, d, prof, sides=10, star=0, twist=0, phase=0, lid=True):
    """Turned piece. prof [(r, y)…] upward. star: ribs, as a share of the radius; twist in turns per metre."""
    rows = []
    for r, y in prof:
        ring = []
        for k in range(sides):
            a = tau*(k/sides+twist*y)+phase
            q = r*(1-star*(k % 2))
            ring.append((u+q*cos(a), d+q*sin(a), y))
        rows.append(ring)
    grid(part, color, rows, lambda i, j, c: (c[0]-u, c[1]-d, prof[i][0]-prof[i+1][0]+(.001 if prof[i][1] <= prof[i+1][1] else -.001)), True)
    if lid and prof[-1][0] > .02:
        put(part, color, rows[-1], (0, 0, 1))
    if lid and prof[0][0] > .02:
        put(part, color, rows[0], (0, 0, -1))


def bola(part, color, u, d, y, r, n=8, ky=1):
    torno(part, color, u, d, [(max(.004, r*sin(pi*i/5)), y-r*ky*cos(pi*i/5)) for i in range(6)], n, lid=False)


def cordon(part, color, F, path, r, strands=2, turns=3, sides=8, deep=.3):
    """Rope along a path of (s, y, e): round strands with a sharp groove between them, turns of them per metre."""
    rows, run = [], 0
    for i, p in enumerate(path):
        a, b = path[max(0, i-1)], path[min(len(path)-1, i+1)]
        h = hypot(b[0]-a[0], b[1]-a[1])
        m = -(b[1]-a[1])/h, (b[0]-a[0])/h
        if i:
            run += hypot(p[0]-path[i-1][0], p[1]-path[i-1][1])
        ring = []
        for k in range(sides+1):
            t = pi*k/sides
            q = r*(1-deep+deep*abs(cos((strands*t+tau*turns*run)/2))**.7)
            ring.append(F.at(p[0]+m[0]*q*cos(t), p[1]+m[1]*q*cos(t), p[2]+q*sin(t)))
        rows.append(ring)

    def out(i, j, c):
        p, o = path[i], path[i+1]
        q = F.at((p[0]+o[0])/2, (p[1]+o[1])/2, p[2])
        return [a-b for a, b in zip(c, q)]
    grid(part, color, rows, out)


PIE = [(.19, 0), (.2, .04), (.175, .2), (.15, .42), (.135, .58), (.15, .7), (.155, .78), (.11, .835), (.045, .86)]
RODILLAS = [(.3, 0), (.31, .05), (.27, .2), (.2, .38), (.165, .55), (.17, .68), (.165, .76), (.11, .825), (.05, .855)]
BRAZOS = ((.03, .2, .6), (.19, .1, .66)), ((.05, .2, .58), (.21, .08, .6))


def manto(part, color, u, d, y, h, face, lean=0, w=1, folds=7, arms=BRAZOS, kneel=False, cloak=True):
    """Draped standing or kneeling figure without features. face: unit vector in (u, d) it looks to.
    arms: elbow and wrist of each side, as (forward, sideways, up) shares of h. Returns its local frame."""
    side = -face[1], face[0]

    def Q(f, s, t):
        f += lean*t*t
        return u+(face[0]*f+side[0]*s)*h, d+(face[1]*f+side[1]*s)*h, y+h*t
    rows, n = [], folds*2
    for r, t in RODILLAS if kneel else PIE:
        ring = []
        for k in range(n):
            a = tau*k/n
            q = r*w*(1-(.2*(1-t)+.03)*(k % 2))
            ring.append(Q(q*cos(a)*(.8 if not kneel else 1.25-.5*t)-(.16*(1-t) if kneel else 0), q*sin(a), t))
        rows.append(ring)
    mid = [[sum(p[k] for p in r)/n for k in range(3)] for r in rows]
    grid(part, color, rows, lambda i, j, c: [a-b for a, b in zip(c, mid[i])][:2]+[.02], True)
    hu, hd, hy = Q(.01, 0, .925)
    bola(part, color, hu, hd, hy, h*.066, 10, 1.2)
    for k, (codo, mano) in zip((-1, 1), arms):   # Bent sleeve, wide at the cuff, and a plain hand.
        a, b, c = (0, k*.115, .785), (codo[0], k*codo[1], codo[2]), (mano[0], k*mano[1], mano[2])
        m = [(p+q)/2+x for p, q, x in zip(a, b, (-.01, k*.02, .01))]
        part.tube(color, [V(*Q(*p)) for p in (a, m, b, [p+(q-p)*.55 for p, q in zip(b, c)], c)], [h*q for q in (.045, .055, .052, .056, .068)], 8)
        z = [q+(q-p)*.3 for p, q in zip(b, c)]
        part.tube(color, [V(*Q(*c)), V(*Q(*z)), V(*Q(*[q+(q-p)*.25 for p, q in zip(c, z)]))], [h*.03, h*.03, h*.014], 6)
    if cloak:
        capa(part, color, Q, [(.845, .06, .01), (.79, .15, .01), (.6, .185, .03), (.38, .2, .04), (.16, .225, .05), (.02, .24, .06)], 105)
    return Q


def capa(part, color, Q, prof, ancho, n=16, pliegue=.12):
    """Cloak or veil open at the front. prof [(t, r, back)…] downward; ancho: degrees covered to each side of the back."""
    rows = []
    for t, r, back in prof:
        row = []
        for j in range(n+1):
            a = radians(ancho)*(2*j/n-1)
            q = r*(1-pliegue*(j % 2)*min(1, 1.3-t))*(.86 if j in (0, n) else 1)
            row.append(Q(-back-q*cos(a), q*sin(a), t+(.012 if j % 2 else 0)*(1-t)))
        rows.append(row)
    c0 = Q(0, 0, .5)
    grid(part, color, rows, lambda i, j, c: (c[0]-c0[0], c[1]-c0[1], .05 if prof[i][1] < prof[i+1][1] else 0))


def part(name):
    return scene.part(scene_collection(name), name)


def scene_collection(name):
    return 'Iglesia' if any(k in name for k in ('Fachada', 'Nave', 'Crucero', 'Ábside', 'Portal', 'Torres', 'Balcón del', 'Atrio')) else 'Convento'


# Colours -----------------------------------------------------------------------------------------------------
TRAV = ['e6d4be', 'e3d0ba', 'e9d8c4', 'e5d2bb', 'e1cdb6']
TALLA, TALLA2, MARMOL = ('Concrete', 'eadcc8'), ('Concrete', 'd3c2ab'), ('Concrete', 'e2dfd8')
NAVE, NAVE2 = ('Concrete', 'f4cd9a'), ('Concrete', 'f6dab0')
CREMA, CREMA2, PALIDO = ('Concrete', 'eddfca'), ('Concrete', 'e2cba7'), ('Concrete', 'f1e9da')
TOSTADO, TOSTADO2, DURAZNO = ('Concrete', 'e7d3b3'), ('Concrete', 'e2c597'), ('Concrete', 'fbdcb6')
BLANCO = ('Concrete', 'efe9dc')
TEJA, TEJA2, TEJA3, BORDE = ('Metal', 'a3584a'), ('Metal', '8f4a3e'), ('Metal', '8c3b35'), ('Metal', '5e3630')
VIDRIO, NEGRO, PLOMO = ('Glass', '39464c'), ('Glass', '1f2326'), ('Metal', '97875a')
CUPULA = ('Concrete', 'f4e6bf')
VITRAL2, COBRE = ('Glass', '4b4046'), ('Concrete', 'e0ab82')   # Apse glass and its orange pilasters.
VITRAL, MADERA, PUERTA = ('Glass', '5b3a32'), ('Metal', '5a3a2e'), ('Concrete', '4a2a24')
ALUM, HIERRO, LADRILLO, LOSETA = ('Metal', 'd5d6d2'), ('Metal', '35302d'), ('Concrete', 'b28d6c'), ('Concrete', 'd2b999')
TECHO = ('Concrete', 'a39d92')

# Front of the church -----------------------------------------------------------------------------------------
F = Plano(EJE, 0, (-1, 0), (0, -1))
fach, mfach, nfach = part('Fachada de travertino'), part('Mid Fachada remates'), part('Near Fachada talla')
portal, nportal = part('Mid Portal'), part('Near Portal cordones')
torres, ntorres = part('Mid Torres'), part('Near Torres talla')
balcon, nbalcon = part('Mid Balcón del frente'), part('Near Balcón del frente talla')
HOMBRO = [(5.34, 16.5), (6.9, 16.5), (7.0, 16.4), (7.12, 16.18), (7.35, 15.98), (7.65, 15.82), (7.88, 15.62), (7.95, 15.4), (7.8, 15.2)]
FRONTON = [(2.95, 18.45), (2.6, 18.45), (2.55, 18.68), (2.25, 18.75), (2.04, 18.95), (1.95, 19.2), (1.9, 19.42), (1.62, 19.44), (1.6, 19.62), (1.36, 19.62), (1.34, 19.9), (1.22, 20.12),
           (.98, 20.2), (.82, 20.36), (.74, 20.6), (.56, 20.62), (.5, 20.82), (.34, 20.92), (.22, 21.12), (0, 21.14)]
VENTANA = [(1.15, 9), (1.15, 14.85), (.98, 15.0), (.88, 15.22), (.62, 15.42), (.42, 15.72), (.2, 15.86), (0, 15.9)]
MARCO = [(1.62, 9), (1.62, 14.95), (1.4, 15.12), (1.24, 15.4), (1.16, 15.66), (.78, 15.9), (.42, 16.28), (0, 16.42)]
FONDO = [(.9, 9), (.9, 14.3), (.76, 14.46), (.66, 14.62), (.52, 14.8), (.34, 15.0), (.17, 15.1), (0, 15.13)]


def doble(half):
    """Both halves of a path given from the outside to the axis."""
    return [(-s, y) for s, y in half]+[(s, y) for s, y in reversed(half) if s]


def hiladas(shape, e, plane=F, tints=TRAV, step=(.34, .5, .3, .62, .42, .55)):
    """Travertine courses with slightly different tones."""
    _, y, _, top = shape.bounds
    i = 0
    while y < top-.01:
        h = step[(i*5+i//3) % len(step)]*4.8
        plane.flat(fach, ('Concrete', tints[(i*7+i//4) % len(tints)]), shape.intersection(box(-99, y, 99, min(top, y+h) if top-y-h > .2 else top)), e)
        y += h if top-y-h > .2 else 99
        i += 1


centro = Polygon([(-2.95, FOOT), *doble(FRONTON), (2.95, FOOT)])
for hole in (arco(0, 2.3, FOOT, 7.55, 18), doble(VENTANA), arco(0, .5, 18.05, 19.75, 8)):
    centro = centro.difference(Polygon(hole))
hiladas(centro, 0)
for k in (-1, 1):
    hiladas(Polygon([(k*5.34, FOOT), *[(k*s, y) for s, y in HOMBRO], (k*7.8, FOOT)]), 0)
# Backs, sides and tops of the front block.
back = Plano(EJE, 1.6, (1, 0), (0, 1))
back.flat(fach, ('Concrete', TRAV[1]), Polygon([(-7.8, 9), (-7.8, 15.2), (-7.0, 16.4), (-5.2, 16.5), (5.2, 16.5), (7.0, 16.4), (7.8, 15.2), (7.8, 9)]))
for k in (-1, 1):
    lado = Plano(EJE-k*7.8, 0, (0, k*1), (-k, 0))
    hiladas(Polygon([(0, FOOT), (k*1.6, FOOT), (k*1.6, 15.2), (0, 15.2)]), 0, lado)
    F.rim(fach, ('Concrete', TRAV[2]), [(k*s, y) for s, y in HOMBRO], -1.6, 0, False, k < 0)
    top = [(k*s, y) for s, y in HOMBRO]
    # Moulded coping and scroll of the shoulder.
    low = [(5.34, 16.26), (6.8, 16.26), (6.86, 16.2), (6.98, 16.02), (7.24, 15.8), (7.55, 15.64), (7.72, 15.5), (7.76, 15.4), (7.7, 15.3)]
    F.prism(mfach, TALLA, top+[(k*s, y) for s, y in reversed(low)], 0, .2)
    F.prism(nfach, TALLA, [(k*7.72+.32*cos(tau*i/12), 15.4+.32*sin(tau*i/12)) for i in range(12)], .0, .36)
    F.prism(nfach, TALLA2, [(k*7.72+.14*cos(tau*i/10), 15.4+.14*sin(tau*i/10)) for i in range(10)], .36, .43)
# Gable behind its own wall line.
F.rim(fach, ('Concrete', TRAV[2]), doble(FRONTON), -.55, 0, False, False)
Plano(EJE, .55, (1, 0), (0, 1)).flat(fach, ('Concrete', TRAV[1]), Polygon([(s, y) for s, y in doble(FRONTON)]))
for k in (-1, 1):
    a = [(k*s, y) for s, y in FRONTON]
    for i0, i1 in ((1, 7), (7, 9), (11, 16), (15, 20)):
        seg = a[i0:i1]
        F.prism(mfach, TALLA, seg+[(s*(.965 if i0 else 1)-k*.02, y-.22) for s, y in reversed(seg)], 0, .34)
    F.prism(nfach, TALLA, [(k*1.2+.22*cos(tau*i/12), 19.88+.22*sin(tau*i/12)) for i in range(12)], 0, .4)
    F.prism(nfach, TALLA2, [(k*1.2+.1*cos(tau*i/10), 19.88+.1*sin(tau*i/10)) for i in range(10)], .4, .46)
    F.block(mfach, TALLA, *sorted((k*2.3, k*2.95)), 18.27, 18.45, 0, .24)
    # Six hanging pendants of the gable.
    for s, y0, y1 in ((.9, 18.08, 19.1), (1.46, 17.38, 18.5), (2.08, 16.98, 17.85)):
        u, d, _ = F.at(k*s, 0, .1)
        h = y1-y0
        torno(nfach, TALLA, u, d, [(.03, y0), (.07, y0+.08*h), (.05, y0+.16*h), (.1, y0+.24*h), (.07, y0+.34*h), (.13, y0+.6*h), (.1, y0+.68*h), (.2, y0+.76*h), (.12, y0+.84*h), (.13, y0+.93*h), (.03, y1)], 8, .15)
# Shallow niche of the gable and its figure.
n = arco(0, .5, 18.05, 19.75, 8)
F.flat(fach, TALLA2, Polygon(n), -.2)
F.rim(mfach, TALLA, n, -.2, 0, True, True)
F.loft(nfach, TALLA, [(s*1.14, y+(.07 if y > 18.1 else 0)) for s, y in n], .09, n, .02)
manto(nfach, MARMOL, EJE-.02, -.02, 18.12, 1.0, (0, -1), .03, .9, 6)
# Cross. It is the top of the scene, so it has its own part and stays in the far mesh.
cruz = part('Mid Fachada cruz')
for s0, s1, y0, y1, w in ((-.13, .13, 21.12, 21.3, .13), (-.085, .085, 21.3, 22.98, .085), (-.56, -.085, 22.18, 22.36, .08), (.085, .56, 22.18, 22.36, .08)):
    F.block(cruz, TALLA, s0, s1, y0, y1, .1-w, .1+w)
    Plano(EJE, 0, (1, 0), (0, 1)).flat(cruz, TALLA, box(-s1, y0, -s0, y1), w-.1)
for s, y in ((0, 22.94), (-.6, 22.27), (.6, 22.27)):
    bola(nfach, TALLA, EJE-s, -.1, y, .13, 8)

# Portal: every ring is a real step of the splay.
Yp, UMBRAL = 5.25, -.08   # UMBRAL: the threshold, solved with eight close photos (error 0.04 m).


def puerta(r):
    return [(-r, .78), *[(-r*cos(pi*i/20), Yp+r*sin(pi*i/20)) for i in range(21)], (r, .78)]


perfil = [(2.42, 0), (2.42, .1), (2.36, .1), (2.12, -.02), (2.08, .03), (2.02, .03), (1.98, -.1), (1.76, -.24), (1.72, -.18), (1.56, -.34), (1.5, -.34), (1.47, -.5), (1.42, -.56), (1.38, -.56), (1.35, -.95), (1.29, -1), (1.18, -2.35)]
for (r, e), (q, f) in zip(perfil, perfil[1:]):
    F.loft(portal, TALLA if r > 1.4 else ('Concrete', 'dfcfba'), puerta(r), e, puerta(q), f)
F.loft(fach, ('Concrete', 'dfcfba'), puerta(2.3), -.12, puerta(1.22), -2.36)
F.flat(fach, PUERTA, Polygon([(-1.24, FOOT), (-1.24, 5.42), (1.24, 5.42), (1.24, FOOT)]), -2.36)
F.flat(fach, ('Glass', '2b2f33'), Polygon([(-1.24, 5.42), *[(1.24*cos(pi-pi*i/14), Yp+1.24*sin(pi*i/14)) for i in range(1, 14)], (1.24, 5.42)]), -2.36)
rope = [(-2.24, .78+4.47*i/82) for i in range(82)]+[(-2.24*cos(pi*i/130), Yp+2.24*sin(pi*i/130)) for i in range(131)]+[(2.24, .78+4.47*i/82) for i in range(81, -1, -1)]
cordon(nportal, TALLA, F, [(s, y, .02) for s, y in rope], .17, 3, 3.1, 11, .3)


def corre(t, r, rm):
    """Point and direction at run t of the ring of radius rm, read on the parallel ring of radius r."""
    a = Yp-.8
    if t < a:
        return -r, .8+t, pi/2
    if t < a+pi*rm:
        w = pi-(t-a)/rm
        return r*cos(w), Yp+r*sin(w), w-pi/2
    return r, Yp-(t-a-pi*rm), -pi/2


def sobre(t, r, rm, base, lift):
    """The same point on a splayed band; base(r) is the depth of the band."""
    s, y, _ = corre(t, r, rm)
    return F.at(s, y, base(r)+lift)


# Inner band: diamond lattice between two beads, a small pyramid in every gap.
def chaflan(r):
    return r-1.9


total = 2*(Yp-.8)+pi*1.64
m = round(total/.165)
for r in (1.57, 1.71):
    nportal.tube(TALLA, [V(*sobre(total*i/90, r, 1.64, chaflan, .012)) for i in range(91)], .016, 4)
for i in range(m):
    a, b = total*i/m, total*(i+1)/m
    for p, q in ((1.58, 1.7), (1.7, 1.58)):
        nportal.tube(TALLA, [V(*sobre(a, p, 1.64, chaflan, .01)), V(*sobre(b, q, 1.64, chaflan, .016))], .015, 3)
    if i:
        o, top = [sobre(a+x, 1.64+z, 1.64, chaflan, .004) for x, z in ((-.042, 0), (0, .034), (.042, 0), (0, -.034))], sobre(a, 1.64, 1.64, chaflan, .03)
        for p, q in zip(o, o[1:]+o[:1]):
            put(nportal, TALLA, [p, q, top], (0, -1, 0))


# Flat band: running S scrolls, alternating.
def liso(r):
    return -.24+(r-1.76)*.636


total, CINTA = 2*(Yp-.8)+pi*1.87, ('Concrete', 'dccab3')
media = [(-.082+(.02+.062*j/8)*cos(pi*1.9*(1-j/8)), (.02+.06*j/8)*sin(pi*1.9*(1-j/8))) for j in range(9)]
ese = media+[(-x, -z) for x, z in media[-2::-1]]
for i in range(25):
    t, lado = (i+.5)/25*total, 1 if i % 2 else -1
    nportal.tube(CINTA, [V(*sobre(t+x*1.45, 1.87+lado*z*1.1, 1.87, liso, .008)) for x, z in ese], [.01+.008*min(1, j/5, (16-j)/5) for j in range(17)], 5)
    if i:
        nportal.tube(CINTA, [V(*sobre(t-total/50+x, 1.87+lado*z, 1.87, liso, .006)) for x, z in ((-.06, .07), (-.01, .03), (0, -.03), (.05, -.07))], [.008, .018, .018, .008], 4)
for k in (-1, 1):
    pts = [(2.46, 0), (2.46, .3), (1.9, .3), (1.62, .02), (1.37, -.32), (1.37, -.98), (1.25, -1.02), (1.19, -2.34)]
    F.plan(portal, TALLA, [(k*s, e) for s, e in pts], UMBRAL, .78, False)
    for s0, s1, y0, y1 in ((.1, 1.05, -.25, 1.75), (.1, 1.05, 1.95, 3.45), (.1, 1.05, 3.65, 5.15)):
        F.block(nportal, ('Concrete', '553029'), *sorted((k*s0, k*s1)), y0, y1, -2.36, -2.32)
    F.block(nportal, ('Metal', '8d7a4f'), *sorted((k*.06, k*.1)), 2.3, 2.75, -2.36, -2.27)
F.block(nportal, ('Concrete', '3a211d'), -1.2, 1.2, 5.34, 5.5, -2.36, -2.26)
F.block(nportal, ('Concrete', '3a211d'), -.03, .03, UMBRAL, 5.34, -2.36, -2.3)
ring = [(.44*cos(tau*i/20), 5.98+.44*sin(tau*i/20)) for i in range(20)]
F.loft(nportal, HIERRO, ring+ring[:1], -2.3, [(s*.86, 5.98+(y-5.98)*.86) for s, y in ring+ring[:1]], -2.3)
for i in range(1, 8):
    w = pi*i/8
    nportal.tube(HIERRO, [V(*F.at(.44*cos(w), 5.98+.44*sin(w), -2.32)), V(*F.at(1.2*cos(w), max(5.5, Yp+1.2*sin(w)), -2.32))], .012, 4)
# Urn-shaped pendants on both sides of the arch.
for k in (-1, 1):
    u, d, _ = F.at(k*2.3, 0, .16)
    torno(nportal, TALLA, u, d, [(.02, 6.88), (.08, 6.95), (.05, 7.05), (.1, 7.12), (.06, 7.22), (.11, 7.36), (.1, 7.5), (.17, 7.95), (.24, 8.02), (.25, 8.1), (.2, 8.18), (.1, 8.22), (.08, 8.32), (.02, 8.42)], 12, .07)

# Two tower strips --------------------------------------------------------------------------------------------
E0, TRAV0 = .15, ('Concrete', TRAV[0])


def nicho(G, c, r, y0, y1, e, depth, color, far=fach, mid=torres):
    """Round niche: curved back and quarter dome."""
    m, ys = 8, y1-r
    def p(t, v):
        return G.at(c-r*cos(t)*cos(v), ys+r*sin(v) if v else ys, e-depth*sin(t)*cos(v))
    rows = [[G.at(c-r*cos(pi*i/m), y0, e-depth*sin(pi*i/m)) for i in range(m+1)], *[[p(pi*i/m, pi/2*j/4*.999) for i in range(m+1)] for j in range(5)]]
    grid(mid, color, rows, lambda i, j, q: [a-b for a, b in zip(G.at(c, (y0+y1)/2, e+.05), q)])
    put(mid, color, rows[0], (0, 0, 1))


def capitel(part_, u, d, y0, y1, r):
    h = y1-y0
    torno(part_, TALLA, u, d, [(r, y0), (r*1.18, y0+.08*h), (r*1.02, y0+.14*h), (r*1.3, y0+.42*h), (r*1.12, y0+.46*h), (r*1.55, y0+.78*h), (r*1.3, y0+.86*h)], 16, .17)
    for a in range(4):
        w = pi/4+a*pi/2
        bola(part_, TALLA, u+r*1.55*cos(w), d+r*1.55*sin(w), y0+.8*h, r*.34, 6)


def cuadro(part_, color, u, d, prof, flat=.72):
    """Square tapered stack; r is half the width."""
    rows = [[(u+a*r, d+b*r*flat, y) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, y in prof]
    for lo, hi in zip(rows, rows[1:]):
        c = u, d
        for i in range(4):
            q = [lo[i-1], lo[i], hi[i], hi[i-1]]
            m = (q[0][0]+q[1][0])/2-c[0], (q[0][1]+q[1][1])/2-c[1]
            size = sum(hypot(*[a-b for a, b in zip(q[j], q[j-1])]) for j in range(4))
            if size > .02 and max(abs(a-b) for p_, r_ in zip(lo, hi) for a, b in zip(p_, r_)) > 1e-3:
                lean = hypot(lo[0][0]-u, lo[0][1]-d)-hypot(hi[0][0]-u, hi[0][1]-d)
                put(part_, color, q, (*m, lean*3))
    put(part_, color, rows[-1], (0, 0, 1)), put(part_, color, rows[0], (0, 0, -1))


def pendiente(part_, u, d, y0, y1, r, color=TALLA):
    h = y1-y0
    torno(part_, color, u, d, [(.02, y0), (.3*r, y0+.08*h), (.18*r, y0+.18*h), (.5*r, y0+.3*h), (.38*r, y0+.42*h), (.85*r, y0+.62*h), (.6*r, y0+.72*h), (r, y0+.88*h), (r, y1)], 10, .14)


def rollo(part_, G, c, y, r, e0, e1, n=12):
    """End of a volute: a roll that runs into the wall, with its eye."""
    G.prism(part_, TALLA, [(c+r*cos(tau*i/n), y+r*sin(tau*i/n)) for i in range(n)], e0, e1)
    espiral = [(r*(.9-.75*i/9), .4+tau*1.35*i/9) for i in range(10)]
    part_.tube(TALLA, [V(*G.at(c+q*cos(w), y+q*sin(w), e1+.004)) for q, w in espiral], r*.13, 3)


def mensula(part_, G, c, y0, y1, w, e0, e1):
    """Hanging bracket: two wide scrolls with a leaf on the outside and an acorn between them."""
    h = y1-y0
    for k in (-1, 1):
        o = [(.0, 0), (.6, 0), (.8, .1), (.62, .2), (.5, .16), (.24, .34), (.0, .42)]
        G.prism(part_, TALLA, [(c+k*w*s, y1-h*t) for s, t in o], e0, e1-.05)
        rollo(part_, G, c+k*w*.4, y1-h*.46, h*.17, e0, e1)
        for lift, tip in ((0, .02), (.13, .16)):   # Two lobes of the leaf.
            part_.tube(TALLA, [V(*G.at(c+k*w*s, y1-h*(t+lift), e)) for s, t, e in ((.45, .5, e1-.06), (.68, .44, e1-.01), (.86, .27, e1-.02), (1.02-tip, .06, e1+.01))], [.02, .045, .04, .012], 5)
    u, d, _ = G.at(c, 0, e0+(e1-e0)*.55)
    torno(part_, TALLA, u, d, [(.01, y0), (.05, y0+.05*h), (.07, y0+.14*h), (.06, y0+.22*h)], 10, lid=False)
    torno(part_, TALLA, u, d, [(.062, y0+.22*h), (.095, y0+.27*h), (.085, y0+.36*h), (.045, y0+.42*h), (.06, y0+.62*h)], 14, .14)


def escamas(part_, u, d, y0, y1, r, filas=9, n=12):
    """Shaft covered by overlapping fish scales in offset rows; none on the side of the wall."""
    torno(part_, TALLA2, u, d, [(r, y0), (r, y1)], 12, lid=False)
    h, ancho = (y1-y0)/filas, tau/n
    for i in range(filas):
        for a in range(n):
            t = ancho*(a+.5*(i % 2))
            if sin(t) > .62:
                continue
            top = y0+(i+1)*h

            def p(x, y, e):
                return u+(r+e)*cos(t+x*ancho), d+(r+e)*sin(t+x*ancho), y
            borde_ = [(x, max(y0, top-h*(.42+.78*f)), .012+.03*f) for x, f in ((-.49, 0), (-.4, .6), (-.2, .93), (0, 1.02), (.2, .93), (.4, .6), (.49, 0))]
            m = cos(t), sin(t)
            for q, s in zip(borde_, borde_[1:]):
                put(part_, TALLA, [p(0, top, .006), p(*q), p(*s)], (*m, .1))
                put(part_, TALLA2, [p(*q), p(*s), p(s[0], s[1], 0), p(q[0], q[1], 0)], (q[0]*-m[1], q[0]*m[0], -1))


def pedestal(part_, G, c, y0, y1, e):
    """Tapered pedestal, wider at the top, with a volute capital and a small shield; e: depth of its axis."""
    u, d, _ = G.at(c, 0, e)
    h, k = y1-y0, .8
    def y(t):
        return y0+h*t
    cuadro(part_, TALLA, u, d, [(.27, y(0)), (.27, y(.05)), (.225, y(.09)), (.19, y(.14)), (.19, y(.18)), (.225, y(.2)), (.225, y(.225)), (.17, y(.25)), (.235, y(.6)), (.2, y(.615)), (.2, y(.63))], k)
    cuadro(part_, TALLA, u, d, [(.2, y(.63)), (.2, y(.76)), (.235, y(.77)), (.27, y(.81)), (.235, y(.84)), (.235, y(1))], k)
    for s in (-1, 1):
        rollo(part_, G, c+s*.2, y(.695), h*.062, e-.2, e+.215)
    f = e+.2*k
    G.prism(part_, TALLA, [(c+a*.08, y(.52)+b*.075) for a, b in ((-1, 1), (1, 1), (.9, .1), (.45, -.15), (0, -1.1), (-.45, -.15), (-.9, .1))], f-.03, f+.04)
    G.prism(part_, TALLA2, [(c-.07, y(.68)), (c, y(.645)), (c+.07, y(.68)), (c+.05, y(.74)), (c-.05, y(.74))], f-.02, f+.03)


for k in (-1, 1):
    c = k*4.15
    strip = box(c-1.24, FOOT, c+1.24, 18.35)
    low, upp, top = arco(c, .38, 2.4, 7.12, 6), arco(c, .43, 10.3, 14.95, 6), arco(c, .26, 17.05, 17.9, 6)
    hiladas(strip.difference(Polygon(low)).difference(Polygon(upp)).difference(Polygon(top)), E0)
    for s in (-1, 1):
        put(fach, ('Concrete', TRAV[3]), [F.at(c+s*1.24, FOOT, 0), F.at(c+s*1.24, FOOT, E0), F.at(c+s*1.24, 18.35, E0), F.at(c+s*1.24, 18.35, 0)], (-s, 0, 0))
    # Upper boxes stand free above the shoulders.
    put(fach, ('Concrete', TRAV[0]), [F.at(c+k*1.24, 16.3, 0), F.at(c+k*1.24, 16.3, -.5), F.at(c+k*1.24, 18.5, -.5), F.at(c+k*1.24, 18.5, 0)], (-k, 0, 0))
    put(fach, TALLA, [F.at(c-1.24, 18.5, 0), F.at(c+1.24, 18.5, 0), F.at(c+1.24, 18.5, -.5), F.at(c-1.24, 18.5, -.5)], (0, 0, 1))
    put(fach, TRAV0, [F.at(c-1.24, 16.3, -.5), F.at(c+1.24, 16.3, -.5), F.at(c+1.24, 18.5, -.5), F.at(c-1.24, 18.5, -.5)], (0, 1, 0))
    put(fach, TRAV0, [F.at(k*4.5, 16.5, -.5), F.at(k*5.34, 16.5, -.5), F.at(k*5.34, 16.5, -1.6), F.at(k*4.5, 16.5, -1.6)], (0, 0, 1))
    for hole, win, ring, r, shelf, h in ((low, arco(c, .27, 2.5, 5.05, 6), (5.35, 7.02), .3, 5.3, 1.45), (upp, arco(c, .33, 10.34, 11.5, 6), (12.12, 14.62), .33, 12.08, 1.95)):
        F.rim(torres, TALLA, hole, E0-.2, E0, True, True)
        F.loft(ntorres, TALLA, [(c+(s-c)*1.17, y+(.07 if y > hole[0][1] else 0)) for s, y in hole], E0+.07, hole, E0+.01)
        pane = Polygon(hole).difference(Polygon(win)).difference(Polygon(arco(c, r, *ring, 8)))
        F.flat(fach, TALLA2, pane, E0-.2)
        F.flat(fach, NEGRO, Polygon(win), E0-.42)
        F.rim(torres, TALLA2, win, E0-.42, E0-.2, True, True)
        nicho(F, c, r, *ring, E0-.2, .42, TALLA2)
        F.block(torres, TALLA, c-r-.06, c+r+.06, shelf-.1, shelf+.03, E0-.2, E0+.12)
        u, d, _ = F.at(c, 0, E0-.28)
        Q = manto(ntorres, MARMOL, u, d, shelf+.05, h, (.25*k, -.97), .02, .76, 7, (BRAZOS[::-1], BRAZOS)[k > 0])
        if shelf < 9:   # Left: a friar with a bundle in his arms. Right: one with a cross.
            if k < 0:
                bola(ntorres, MARMOL, *Q(.2, .0, .66), h*.07, 8, 1.3), bola(ntorres, MARMOL, *Q(.21, .02, .775), h*.036, 8)
            else:
                ntorres.tube(MARMOL, [V(*Q(.24, .06, .42)), V(*Q(.2, .1, .98))], h*.016, 5), ntorres.tube(MARMOL, [V(*Q(.212, -.03, .84)), V(*Q(.212, .21, .84))], h*.015, 5)
        w = win[-1][0]-c
        for s in (-.34*w, .34*w):
            F.block(ntorres, PLOMO, c+s-.012, c+s+.012, win[0][1], win[3][1]-.03, E0-.42, E0-.4)
        q = win[0][1]+.45
        while q < win[1][1]:
            F.block(ntorres, PLOMO, c-w, c+w, q, q+.022, E0-.42, E0-.395)
            q += .55
    for s in (-.87, .87):
        u, d, _ = F.at(c+s, 0, E0+.32)
        # Foot, console and band of the lower tier.
        F.block(torres, TALLA, c+s-.34, c+s+.34, -1.5, .5, E0, E0+.8)
        pedestal(ntorres, F, c+s, .5, 1.86, E0+.32)
        cuadro(torres, TALLA, u, d, [(.27, 2.12), (.27, 2.28)], 1)
        torno(ntorres, TALLA, u, d, [(.25, 2.28), (.25, 2.36), (.2, 2.42)], 12)
        escamas(ntorres, u, d, 2.42, 3.72, .195)
        torno(torres, TALLA, u, d, [(.19, 2.3), (.155, 6.46)], 6)
        torno(ntorres, TALLA, u, d, [(.235, 3.72), (.235, 3.8), (.19, 3.84)], 12), torno(ntorres, TALLA, u, d, [(.185, 3.84), (.215, 4.0), (.245, 4.12), (.2, 4.14)], 18, .16), torno(ntorres, TALLA, u, d, [(.215, 4.14), (.215, 4.2), (.18, 4.24)], 12)
        torno(ntorres, TALLA, u, d, [(.182, 4.24), (.17, 5.72)], 20, .13, lid=False)
        torno(ntorres, TALLA, u, d, [(.165, 5.82), (.162, 6.2)], 20, .13, lid=False)
        torno(ntorres, TALLA, u, d, [(.17, 5.72), (.2, 5.74), (.2, 5.8), (.16, 5.82)], 12)
        torno(ntorres, TALLA, u, d, [(.195, 6.22), (.195, 6.28), (.165, 6.32), (.165, 6.46)], 10)
        capitel(ntorres, u, d, 6.44, 6.98, .165)
        cuadro(torres, TALLA, u, d, [(.27, 6.95), (.27, 7.05), (.31, 7.08), (.33, 7.2)], 1)
        # Pier block above the capital.
        cuadro(ntorres, TALLA, u, d, [(.22, 7.2), (.22, 7.3), (.14, 7.36), (.14, 7.5), (.19, 8.05), (.24, 8.1), (.24, 8.2), (.17, 8.24), (.19, 8.44), (.24, 8.5), (.17, 8.56), (.2, 8.78), (.27, 8.84), (.27, 8.92)])
        for a in (-1, 1):
            rollo(ntorres, F, c+s+a*.2, 8.15, .075, E0+.14, E0+.53), rollo(ntorres, F, c+s+a*.2, 9.845, .06, E0+.14, E0+.53)
        F.prism(ntorres, TALLA2, [(c+s-.07, 7.98), (c+s-.07, 7.8), (c+s, 7.68), (c+s+.07, 7.8), (c+s+.07, 7.98)], E0+.42, E0+.475)
        cuadro(ntorres, TALLA, u, d, [(.2, 9.27), (.2, 9.34), (.14, 9.4), (.2, 9.78), (.25, 9.82), (.25, 9.87), (.28, 9.9), (.28, 9.98)])
        # Upper column: twisted third, rings, plain shaft, capital.
        cuadro(torres, TALLA, u, d, [(.25, 10.3), (.25, 10.42)], 1)
        torno(ntorres, TALLA, u, d, [(.235, 10.42), (.235, 10.5), (.17, 10.56)], 12)
        torno(ntorres, TALLA, u, d, [(.185-.01*i/18, 10.56+1.46*i/18) for i in range(19)], 14, .2, .36*k*(1 if s > 0 else -1), lid=False)
        torno(torres, TALLA, u, d, [(.155, 10.42), (.14, 14.56)], 6)
        torno(ntorres, TALLA, u, d, [(.2, 12.02), (.2, 12.1), (.17, 12.14), (.175, 12.3), (.2, 12.34), (.2, 12.4), (.16, 12.44), (.155, 13.0), (.15, 13.46), (.185, 13.49), (.185, 13.56), (.15, 13.6),
                                    (.145, 14.22), (.18, 14.25), (.18, 14.32), (.15, 14.36), (.15, 14.56)], 12)
        capitel(ntorres, u, d, 14.5, 15.0, .15)
        cuadro(torres, TALLA, u, d, [(.24, 14.97), (.24, 15.05), (.28, 15.08), (.29, 15.18)], 1)
        u, d, _ = F.at(c+s, 0, E0+.16)
        pendiente(ntorres, u, d, 16.05, 16.68, .24)
        cuadro(ntorres, TALLA, u, d, [(.22, 16.92), (.22, 17.02), (.16, 17.06), (.17, 17.8), (.21, 17.85), (.17, 17.9), (.2, 18.12), (.24, 18.18), (.24, 18.3)], .68)
        torno(torres, TALLA, *F.at(c+s, 0, .33)[:2], [(.22, 18.72), (.25, 18.78), (.25, 19.0), (.16, 19.05), (.07, 19.1), (.07, 19.25), (.15, 19.34), (.17, 19.44), (.1, 19.55), (.01, 19.74)], 10)
    # Scrolled arches over both niches.
    for y, r, q, out in ((7.05, .53, .37, .58), (15.05, .57, .42, .46)):
        o = [(-1.2, y), (-1.2, y+.17), (-.84, y+.2), (-.72, y+.3), (-.66, y+.46), *[(-r*cos(pi*i/12), y+.5+r*sin(pi*i/12)) for i in range(13)], (.66, y+.46), (.72, y+.3), (.84, y+.2), (1.2, y+.17), (1.2, y),
             (.6, y), (.52, y+.28), (q, y+.3), *[(q*cos(pi*i/10), y+.46+q*sin(pi*i/10)) for i in range(11)], (-q, y+.3), (-.52, y+.28), (-.6, y)]
        F.prism(torres, TALLA, [(c+a, b) for a, b in o], E0, E0+out)
        F.loft(ntorres, TALLA2, [(c-(r-.03)*cos(pi*i/12), y+.5+(r-.03)*sin(pi*i/12)) for i in range(13)], E0+out+.05, [(c-(q+.05)*cos(pi*i/12), y+.47+(q+.05)*sin(pi*i/12)) for i in range(13)], E0+out+.012)
    for y0, y1, w, e in ((1.86, 1.93, 1.18, .54), (1.93, 2.06, 1.24, .62), (2.06, 2.12, 1.28, .68), (8.92, 8.99, 1.16, .54), (8.99, 9.18, 1.2, .59), (9.18, 9.27, 1.26, .65), (16.68, 16.78, 1.18, .4), (16.78, 16.92, 1.24, .46),
                         (18.3, 18.42, 1.27, .34), (18.42, 18.58, 1.32, .4), (18.58, 18.72, 1.37, .45)):
        F.block(torres, TALLA, c-w, c+w, y0, y1, E0, E0+e)
        if y0 > 18:
            for s in (-1, 1):
                F.block(torres, TALLA, *sorted((c+s*1.24, c+s*w)), y0, y1, -.6, E0)
    put(torres, TALLA, [F.at(c-1.37, 18.72, E0), F.at(c+1.37, 18.72, E0), F.at(c+1.37, 18.72, -.6), F.at(c-1.37, 18.72, -.6)], (0, 0, 1))
    Plano(EJE, .6, (1, 0), (0, 1)).flat(torres, TALLA, box(-c-1.37, 18.3, -c+1.37, 18.72))
    for i in range(15):
        F.block(ntorres, TALLA2, c-1.1+i*.155, c-1.03+i*.155, 9.02, 9.15, E0+.59, E0+.625)
        F.block(ntorres, TALLA2, c-1.14+i*.16, c-1.07+i*.16, 1.95, 2.04, E0+.62, E0+.655)
    F.block(torres, TALLA, c-1.32, c+1.32, -1.5, .47, E0-.17, E0+.24)
    # Convex shelf under the upper tier.
    for y0, y1, g in ((9.98, 10.08, -.08), (10.08, 10.22, 0), (10.22, 10.3, .06)):
        F.plan(torres, TALLA, [(c-1.22-g, E0), (c-1.22-g, .76+g), (c-.62, .76+g), *[(c-.55*cos(pi*i/6), .8+g+.2*sin(pi*i/6)) for i in range(7)], (c+.62, .76+g), (c+1.22+g, .76+g), (c+1.22+g, E0)], y0, y1)
    for y0, y1, w, e in ((8.2, 8.92, .5, .42), (9.36, 9.98, .5, .36), (1.34, 1.86, .46, .4), (15.28, 15.62, .24, .3)):
        mensula(ntorres, F, c, y0, y1, w, E0, E0+e)
    if k < 0:   # Blank marble plaque between the pedestals.
        F.block(torres, ('Concrete', '8b939b'), c-.45, c+.45, .64, 1.3, E0, E0+.05)
    F.rim(torres, TALLA, top, E0-.3, E0, True, True)
    F.flat(fach, TALLA2, Polygon(top), E0-.3)
    manto(ntorres, MARMOL, *F.at(c, 0, E0-.08)[:2], 17.06, .76, (0, -1), 0, .95, 5, cloak=False)
    u, d, _ = F.at(c, 0, .31)
    torno(torres, TALLA, u, d, [(.28, 18.72), (.28, 18.82), (.22, 18.88), (.15, 19.02), (.17, 19.1), (.2, 19.35), (.25, 19.72), (.38, 19.86), (.4, 19.98), (.36, 20.06), (.2, 20.14), (.17, 20.28), (.09, 20.36), (.1, 20.44), (.01, 20.6)], 14)
    torno(ntorres, TALLA, u, d, [(.19, 19.12), (.24, 19.4), (.28, 19.7)], 16, .16, lid=False)

# Balcony, window, hood ---------------------------------------------------------------------------------------
v0, v1, v2 = doble(MARCO), doble(VENTANA), doble(FONDO)
F.flat(fach, NEGRO, Polygon(v1), -1.1)
paso = [((a[0]+b[0])/2, (a[1]+b[1])/2) for a, b in zip(v1, v2)]
for a, ea, b, eb, color in ((v0, 0, v0, .14, TALLA), (v0, .14, [(s*.95, y-.05) for s, y in v0], .2, TALLA), ([(s*.95, y-.05) for s, y in v0], .2, [(s*1.1, y+.06) for s, y in v1], .06, TALLA2), ([(s*1.1, y+.06) for s, y in v1], .06, v1, .1, TALLA),
                            (v1, .1, paso, -.5, TALLA2), (paso, -.5, [(s*.96, y-.03) for s, y in paso], -.5, TALLA), ([(s*.96, y-.03) for s, y in paso], -.5, v2, -1.1, TALLA2)):
    F.loft(balcon, color, a, ea, b, eb)
guia = [((a+c)/2, (b+d)/2) for (a, b), (c, d) in zip(MARCO, VENTANA)]
guia[0] = guia[0][0], 9.25
tramos = [hypot(c-a, d-b) for (a, b), (c, d) in zip(guia, guia[1:])]
HOJA = [(-.17, -.1), (-.08, -.12), (.03, -.08), (.11, .0), (.12, .09), (.05, .14), (.0, .1), (.03, .06)]   # (inward, along) of one curling leaf
for i in range(28):
    t, j = (i+.5)/28*sum(tramos), 0
    while t > tramos[j]:
        t, j = t-tramos[j], j+1
    (a, b), (c, d) = guia[j], guia[j+1]
    x, y, tx, ty = a+(c-a)*t/tramos[j], b+(d-b)*t/tramos[j], (c-a)/tramos[j], (d-b)/tramos[j]
    for k in (-1, 1):
        path = [(x-ty*n+tx*m, y+tx*n+ty*m) for n, m in HOJA]
        if min(p[0] for p in path) > .01:
            nbalcon.tube(TALLA, [V(*F.at(k*p[0], p[1], .15-.02*j_/7)) for j_, p in enumerate(path)], [.012, .03, .04, .038, .03, .024, .018, .008], 5)
for s in (-.27, .27):
    F.block(nbalcon, PLOMO, s-.014, s+.014, 9, 14.6, -1.1, -1.07)
for i in range(9):
    F.block(nbalcon, PLOMO, -.9, .9, 9.5+i*.55, 9.525+i*.55, -1.1, -1.065)


def borde(g):
    """Edge of the balcony plan in (s, e): concave wings and a bowed centre."""
    half = [(2.7+g, 0), (2.7+g, .3+g), (2.5+g, .36+g), (2.3+g, .48+g), (2.12+g, .68+g), (2.04+g, .86+g), (1.9, .88+g)]
    return [(-s, e) for s, e in half]+[(1.7*sin(pi*(i/8-.5)), .9+g+.4*cos(pi*(i/8-.5))) for i in range(1, 8)]+[(s, e) for s, e in reversed(half)]


for y0, y1, g in ((8.66, 8.74, -.06), (8.74, 8.9, 0), (8.9, 9.0, .07)):
    F.plan(balcon, TALLA, borde(g), y0, y1)
rows = []
for t in (.06, .16, .3, .46, .62, .78, .9, 1):   # Shell of 20 round-ended lobes with deep grooves.
    row = []
    for i in range(121):
        a, x = pi*(i/120-.5), (i % 6)/6
        lobo = sin(pi*x)**.55 if x else 0
        q = t-.085*(1-sin(pi*x)**.8 if x else 1)*max(0, (t-.78)/.22)
        fuera = .02+1.17*max(0, cos(a))**.55
        row.append(F.at(1.9*sin(a)*q**1.1*(1+.05*lobo*q), 8.07+.56*q**1.45-(.1*lobo-.045)*q**.8, .24*(1-q)+fuera*q**.95*(1+.05*lobo*q)))
    rows.append(row)
grid(nbalcon, TALLA, rows, lambda i, j, c: (c[0]-EJE, -1, -1.2))
u, d, _ = F.at(0, 0, .26)
bola(nbalcon, TALLA2, u, d, 7.99, .1, 8), torno(nbalcon, TALLA2, u, d, [(.05, 7.94), (.17, 8.0), (.19, 8.06), (.1, 8.12)], 16, .22)
F.prism(balcon, TALLA2, [(-1.5, 8.66), (-1.1, 8.3), (-.5, 8.06), (.5, 8.06), (1.1, 8.3), (1.5, 8.66)], 0, .1)
for k in (-1, 1):
    u, d, _ = F.at(k*2.3, 0, .36)
    for a, b, lo, hi in ((.035, .035, 9.0, 9.58), (.17, .03, 9.3, 9.4)):
        for s0, s1 in ((-a, a),):
            F.block(nbalcon, HIERRO, k*2.3+s0, k*2.3+s1, lo, hi, .32, .39 if a < .1 else .385)
# Broken hood: bowed slab, side shelves, outer arms on box brackets.
o = [(1.5, 16.32), (1.42, 16.52), (1.22, 16.64), (1.02, 16.74), (.82, 16.96), (.5, 17.22), (.2, 17.33), (0, 17.35)]
i_ = [(1.28, 16.2), (1.27, 16.3), (1.14, 16.42), (.95, 16.52), (.74, 16.74), (.44, 16.99), (.18, 17.1), (0, 17.12)]
F.prism(balcon, TALLA, doble(o)+doble(i_)[::-1], 0, .95)
F.prism(nbalcon, TALLA, [(s*1.02, y+.05) for s, y in doble(o)]+[(s, y-.05) for s, y in doble(o)[::-1]], .95, 1.03)
for k in (-1, 1):
    F.block(balcon, TALLA, *sorted((k*1.27, k*1.96)), 15.6, 16.2, 0, .95)
    F.block(balcon, TALLA, *sorted((k*1.25, k*2.02)), 16.2, 16.32, 0, 1.03)
    arm = [(1.96, 16.3), (2.06, 16.1), (2.22, 15.92), (2.5, 15.78), (2.5, 15.66), (2.16, 15.7), (1.96, 15.86)]
    F.prism(balcon, TALLA, [(k*s, y) for s, y in arm], 0, .84)
    F.block(balcon, TALLA, *sorted((k*1.98, k*2.68)), 15.0, 15.66, 0, .76)
    F.block(balcon, TALLA, *sorted((k*1.92, k*2.74)), 15.66, 15.8, 0, .84)
    F.block(nbalcon, TALLA2, *sorted((k*2.1, k*2.56)), 15.14, 15.54, .76, .79)
    mensula(nbalcon, F, k*2.33, 14.2, 15.0, .4, 0, .5)
# Two white marble figures: a veiled woman standing on a cloud and a kneeling man who offers a crown.
cu, cd = F.at(-.66, 0, .58)[:2]
for a, b, y, r in ((0, 0, 9.3, .46), (-.3, .1, 9.2, .34), (.3, .08, 9.25, .36), (.05, -.22, 9.5, .3), (-.2, -.1, 9.52, .28), (.2, .15, 9.5, .3)):
    bola(nbalcon, MARMOL, cu+a, cd+b, y, r, 9, .8)
Q = manto(nbalcon, MARMOL, cu, cd, 9.6, 2.4, (-.6, -.8), .05, .8, 10, (((.07, .17, .6), (.2, .22, .52)), ((.04, .17, .6), (.2, .1, .645))), cloak=False)
capa(nbalcon, MARMOL, Q, [(1.004, .012, .0), (.985, .05, .0), (.95, .075, .005), (.9, .08, .012), (.85, .085, .02), (.8, .115, .015), (.7, .14, .02), (.55, .14, .035), (.38, .165, .06), (.3, .18, .075)], 92, 20, .14)
capa(nbalcon, MARMOL, Q, [(.5, .14, .02), (.3, .165, .04), (.1, .185, .055), (.01, .2, .06)], 75, 14, .16)
ku, kd = F.at(.62, 0, .58)[:2]
Q = manto(nbalcon, MARMOL, ku, kd, 9.0, 1.74, (.92, -.39), .08, .9, 10, (((.13, .17, .66), (.31, .08, .83)), ((.13, .17, .66), (.31, .08, .83))), kneel=True, cloak=False)
capa(nbalcon, MARMOL, Q, [(.85, .06, .0), (.79, .165, .0), (.66, .2, .02), (.46, .235, .07), (.26, .28, .14), (.1, .32, .2), (.01, .35, .27)], 118, 20, .1)
u, d, y = Q(.0, 0, .955)   # Tall domed headdress with three plain rings.
torno(nbalcon, MARMOL, u, d, [(.1, y), (.14, y+.02), (.145, y+.07), (.13, y+.08), (.15, y+.1), (.148, y+.16), (.132, y+.17), (.145, y+.19), (.135, y+.25), (.118, y+.26), (.125, y+.28), (.085, y+.34), (.03, y+.375), (.03, y+.4), (.01, y+.43)], 14)
u, d, y = Q(.39, 0, .86)   # Cushion and the crown on it.
cuadro(nbalcon, MARMOL, u, d, [(.1, y-.02), (.18, y+.02), (.2, y+.06), (.18, y+.1), (.1, y+.13)], 1)
torno(nbalcon, MARMOL, u, d, [(.115, y+.12), (.125, y+.13), (.125, y+.17), (.115, y+.18), (.14, y+.29)], 16, .09)
for i in range(8):
    bola(nbalcon, MARMOL, u+.14*cos(tau*i/8), d+.14*sin(tau*i/8), y+.31, .026, 6)

# Travertine veins: thin wavy lines that run along every course, close in tone to the stone so they fade with distance.
for lado in (-1, 1):
    for a, b, y, top in ((5.42, 7.76, .2, 15.1), (1.72, 2.88, 9.3, 14.9), (2.5, 2.88, .9, 6.6)):
        while y < top:
            for dy, grueso in ((0, .03), (scene.rng.uniform(.08, .17), .016), (scene.rng.uniform(.2, .32), .022)):
                n, f, g = ceil((b-a)/.26), scene.rng.uniform(0, tau), scene.rng.uniform(1.2, 2.6)
                linea = [(lado*(a+(b-a)*i/n), y+dy+.05*sin(f+g*i*.26)+.018*sin(2*f+3.1*i)) for i in range(n+1)]
                ancho = [grueso*(.25+.9*abs(sin(f+.7*i)*sin(1.7*f+1.9*i))) for i in range(n+1)]
                tono = 'Concrete', scene.rng.choice(('d8c4aa', 'dbc7ae', 'dcc4a6', 'd4c1a9', 'ecdbc7'))
                for (s, h), (q, v), p, w in zip(linea, linea[1:], ancho, ancho[1:]):
                    put(nfach, tono, [F.at(s, h, .014), F.at(q, v, .014), F.at(q, v+w, .014), F.at(s, h+p, .014)], (*F.n, 0))
            y += scene.rng.uniform(.36, .46)

# Entrance platform: three brick-edged treads that turn with a chamfer and reach both corners of the front, a concrete
# base, the paved slope down to the gates and a raised planter with square posts on each side.
atrio, plantas, hojas = part('Mid Atrio y gradas'), part('Mid Atrio plantas'), part('Near Atrio plantas')
ACERA, GRIS, ROSADO, VERDOSO, TIERRA = ('Concrete', 'c9bda6'), ('Concrete', 'a9a69d'), ('Concrete', 'd9b39c'), ('Concrete', 'e3e2cf'), ('Concrete', '5d5140')
for i in range(3):
    g, y1, y0 = .34*i, UMBRAL-i*.15, UMBRAL-(i+1)*.15
    for lip, a, b, color in ((0, y0, y1-.045, LADRILLO), (.02, y1-.045, y1, LOSETA)):
        half = [(7.05+g+lip, 0), (6.95+g+lip, 1.55+g*.42), (6.35+g*.62+lip, 2.1+g*.76), (4.3+g*.3+lip, 2.5+g+lip)]
        F.plan(atrio, color, [(-s, e) for s, e in half]+half[::-1], a, b, False)
put(atrio, LOSETA, [F.at(-2.46, UMBRAL, 0), F.at(2.46, UMBRAL, 0), F.at(2.46, UMBRAL, -2.36), F.at(-2.46, UMBRAL, -2.36)], (0, 0, 1))
pie, baja, E1, E2, A, B = UMBRAL-.45, 15.64-FLOOR, 3.32, 6.05, 4.3, 7.75
F.plan(atrio, GRIS, [(-7.85, 0), (-7.85, E1), (7.85, E1), (7.85, 0)], FOOT, pie, False)
put(atrio, ACERA, [F.at(-A-.1, pie-.004, E1-.01), F.at(A+.1, pie-.004, E1-.01), F.at(A+.1, baja, 6.9), F.at(-A-.1, baja, 6.9)], (0, 0, 1))
put(atrio, ACERA, [F.at(-A-.1, baja, 6.9), F.at(A+.1, baja, 6.9), F.at(A+.1, FOOT, 6.9), F.at(-A-.1, FOOT, 6.9)], (*F.n, 0))
for k in (-1, 1):
    put(atrio, ACERA, [F.at(k*(A+.1), baja, 6.9), F.at(k*(A+.1), FOOT, 6.9), F.at(k*(A+.1), FOOT, E2-.05), F.at(k*(A+.1), pie+(baja-pie)*(E2-.05-E1)/(6.9-E1), E2-.05)], (-k, 0, 0))
    for s0, s1, e0, e1 in ((A, A+.72, E2-.72, E2), (B-.72, B, E2-.72, E2), (B-.72, B, E1, E1+.72), (A, A+.72, E1, E1+.5)):   # Corner posts.
        F.block(atrio, VERDOSO, *sorted((k*s0, k*s1)), FOOT, .0, e0, e1)
        F.block(atrio, ROSADO, *sorted((k*(s0-.035), k*(s1+.035))), .0, .05, e0-.035, e1+.035)
        F.block(atrio, ROSADO, *sorted((k*(s0-.06), k*(s1+.06))), .05, .1, e0-.06, e1+.06)
    for s0, s1, e0, e1 in ((A+.7, B-.7, E2-.3, E2-.08), (A+.08, A+.3, E1+.48, E2-.7), (B-.3, B-.08, E1+.7, E2-.7), (A+.7, B-.7, E1+.02, E1+.22)):   # Lower panels and their moulded coping.
        F.block(atrio, VERDOSO, *sorted((k*s0, k*s1)), FOOT, -.17, e0, e1)
        F.block(atrio, ROSADO, *sorted((k*(s0-.03), k*(s1+.03))), -.17, -.12, e0-.03, e1+.03)
        F.block(atrio, ROSADO, *sorted((k*(s0-.05), k*(s1+.05))), -.12, -.065, e0-.05, e1+.05)
    put(atrio, TIERRA, [F.at(k*(A+.2), -.22, E1+.1), F.at(k*(B-.2), -.22, E1+.1), F.at(k*(B-.2), -.22, E2-.2), F.at(k*(A+.2), -.22, E2-.2)], (0, 0, 1))


def planta(s, e, y):
    return V(*F.at(s, y, e))


def abanico(s, e, y, alto, hojas_=11, radio=.52):
    """Small fan palm: dark fibrous trunk and round pleated leaves on long stems."""
    rng, root = scene.rng, planta(s, e, y)
    flora.limb(plantas, ('Foliage', '4a3b2b', 'bark'), [root, flora.add(root, (flora.UP, alto*.62))], [.085, .06], 6)
    copa = flora.add(root, (flora.UP, alto*.6))
    flora.lobe(plantas, ('Foliage', flora.FRONDS[0], 'leaf'), rng, flora.add(copa, (flora.UP, .22)), .5, .22, .2, 7, ((-.3, .8), (.4, .8)), .1, 1.6)
    for i in range(hojas_):
        a, sube = i*flora.GOLDEN, 1.25-1.15*i/hojas_
        eje = flora.heading(a, sube)
        p = flora.add(copa, (eje, .5))
        hojas.tube(('Foliage', '5d7a34'), [copa, p], .012, 3)
        cara = flora.heading(a, sube+pi/2)
        lado = flora.cross(cara, eje)
        for j in range(9):
            w = (j-4)*.42
            flora.spray(hojas, ('Foliage', flora.pick(rng, flora.FRONDS, 1-i/hojas_), 'plain'), p, flora.unit(flora.add((0, 0, 0), (eje, cos(w)), (lado, sin(w)))), cara, radio*(1-.03*abs(j-4)), radio*.27, .12, .62)


FLOR = '3f6328', '50772f', '6c8d3b', 'c4402f'   # Low shrubs with a few red flowers.
for k in (-1, 1):
    for s, e, alto in ((A+.36, E2-.36, 1.0), (B-.36, E2-.36, 1.12), (B-.36, E1+.36, 1.0)):   # Clipped balls on the posts' beds.
        x, z, h = planta(k*s, e, .0)
        c, q = (x, z, h+alto*.58), alto*.46
        flora.limb(plantas, ('Foliage', '6b5a44', 'bark'), [(x, z, h-.05), c], [.05, .04], 5)
        flora.lobe(plantas, ('Foliage', flora.CLIPPED[1], 'leaf'), scene.rng, c, q, q, q, 10, ((-.8, .55), (-.4, .9), (.1, 1), (.55, .84), (.86, .5)), .03, 1.6)
        flora.crown(hojas, scene.rng, [(c, q, q)], flora.CLIPPED, 54, q*.4, .1, .28, .85)
    suelo = [planta(k*s, e, 0)[:2] for s, e in ((A+.36, E1+.6), (B-.36, E1+.8), (B-.36, E2-.8), (A+.36, E2-.8))]
    flora.groundcover(scene, hojas, Polygon(suelo), lambda x, z: FLOOR-.22, .26)
    usual, flora.BUSHY = flora.BUSHY, FLOR
    for s, e, size in ((5.3, 5.55, .62), (6.0, 5.5, .7), (6.65, 5.55, .6), (4.75, 4.7, .55)):
        x, z, h = planta(k*s, e, -.22)
        flora.shrub(scene, hojas, x, z, h, size)
    flora.BUSHY = usual
abanico(-5.5, 4.6, -.22, 2.5), abanico(6.6, 4.3, -.22, 1.3, 8, .42)
x, z, h = planta(5.5, 4.5, -.22)
flora.palm(scene, hojas, plantas, x, z, h, 2.3, 11, 1.4)
x, z, h = planta(-6.7, 4.35, -.22)
flora.palm(scene, hojas, plantas, x, z, h, 2.0, 10, 1.2)

# Nave --------------------------------------------------------------------------------------------------------
nave, mnave, nnave = part('Nave'), part('Mid Nave aleros y vanos'), part('Near Nave detalle')
D0, D1, MU = 1.6, 34.4, 60.15
PERFIL = [(0, 18.9), (1.5, 18.62), (2.9, 17.9), (4.2, 16.95), (4.2, 16.82), (5.8, 15.6), (7.2, 14.26), (7.2, 14.12), (8.05, 12.75), (8.85, 11.25)]


def techo(part_, near, color, axis, prof, a, b, step=.46, rib=.07, along='d', sides=(-1, 1), edge=BORDE, lip=.12):
    """Barrel roof over an axis. prof from the ridge outward; ribs stay in the near part."""
    def q(x, t, y):
        return (axis+x, t, y) if along == 'd' else (t, axis+x, y)
    fin = b if callable(b) else lambda _, fijo=b: fijo
    for k in sides:
        for (x, y), (v, w) in zip(prof, prof[1:]):
            n, b = (k*(y-w), 0, v-x) if along == 'd' else (0, k*(y-w), v-x), fin(v)
            put(part_, color if v-x > .01 else edge, [q(k*x, a, y), q(k*x, b, y), q(k*v, b, w), q(k*v, a, w)], n if v-x > .01 else ((k, 0, 0) if along == 'd' else (0, k, 0)))
            if v-x < .01:
                continue
            m = max(1, round((b-a)/step))
            h = hypot(v-x, y-w)
            nx, ny = k*(y-w)/h*rib, (v-x)/h*rib
            for i in range(m):
                t, g = a+(i+.5)*(b-a)/m, (b-a)/m*.3
                for s in (-1, 1):
                    put(near, color, [q(k*x, t+s*g, y+.008), q(k*v, t+s*g, w+.008), q(k*v+nx, t, w+ny), q(k*x+nx, t, y+ny)], (n[0]*.2, s, n[2]*.2) if along == 'd' else (s, n[1]*.2, n[2]*.2))
        # Underside and lip of the eave.
        x, y = prof[-1]
        put(part_, edge, [q(k*x, a, y), q(k*x, b, y), q(k*(x-.03), b, y-lip), q(k*(x-.03), a, y-lip)], (k, 0, 0) if along == 'd' else (0, k, 0))
        put(part_, edge, [q(k*(x-.03), a, y-lip), q(k*(x-.03), b, y-lip), q(k*(x-1.0), b, y-lip+.02), q(k*(x-1.0), a, y-lip+.02)], (0, 0, -1))


def testero(part_, color, axis, prof, d, y0, n, half):
    """End wall under a barrel roof, with the thickness of its verge."""
    pts = [(x, y) for x, y in prof if x < (half)]
    last = next((i for i, (x, _) in enumerate(prof) if x >= (half)), None)
    if last:
        (x, y), (v, w) = prof[last-1], prof[last]
        pts.append((half, y+(w-y)*(half-x)/(v-x)))
    out = [(-x, y-.03) for x, y in reversed(pts)]+[(x, y-.03) for x, y in pts if x]
    G = Plano(axis, d, (n, 0), (0, n))
    G.flat(part_, color, Polygon([(out[0][0], y0), *out, (out[-1][0], y0)]).buffer(0))


techo(nave, nnave, TEJA, EJE, PERFIL, D0+.02, D1+.35)
techo(nave, nnave, TEJA, EJE, [(0, 18.9), (1.5, 18.62), (2.9, 17.9), (4.2, 16.95), (5.1, 16.25)], .62, D0+.02)   # Runs on to the back of the towers.
for k in (-1, 1):   # Verge boards of the south end.
    for (x, y), (v, w) in zip(PERFIL, PERFIL[1:]):
        if v > x:
            put(mnave, BORDE, [(EJE+k*x, D1+.36, y+.04), (EJE+k*v, D1+.36, w+.04), (EJE+k*v, D1+.36, w-.2), (EJE+k*x, D1+.36, y-.2)], (0, 1, 0))
            put(mnave, BORDE, [(EJE+k*x, D1+.36, y-.2), (EJE+k*v, D1+.36, w-.2), (EJE+k*v, D1, w-.2), (EJE+k*x, D1, y-.2)], (0, 0, -1))
testero(nave, NAVE2, EJE, PERFIL, D1, 5, 1, half=7.95)
E_ = Plano(MU, 0, (0, 1), (1, 0))
VN = [(4.55, .86, 7.6, 11.1), (10.2, 1.0, 5.75, 11.15), (15.75, 1.0, 5.75, 11.15), (21.25, 1.0, 5.75, 11.15), (27.1, .95, 7, 11.05)]
muro = box(D0, 4.5, D1, 12.6)
for s, r, y0, y1 in VN:
    h = arco(s, r, y0, y1, 6)
    muro = muro.difference(Polygon(h))
    E_.rim(mnave, NAVE, h, -.95, -.55, True, True)
    E_.flat(nave, NEGRO if s < 5 else VITRAL, Polygon(h), -.95)
    for q in (-1, -.36, .3, .94):
        E_.block(nnave, MADERA, s+q*r, s+q*r+.07, y0, y1-r*(1 if abs(q) > .5 else .1), -.95, -.88)
    for i in range(1, 9):
        if y0+.55*i < y1-.4:
            E_.block(nnave, ALUM if s < 5 else MADERA, s-r, s+r, y0+.55*i, y0+.55*i+.04, -.95, -.9)
    if s > 5:
        E_.flat(nnave, ('Glass', '5d6658'), box(s-.33*r, y0+.05, s+.27*r, y1-.45), -.92)
    E_.block(mnave, NAVE2, s-r-.15, s+r+.15, y0-.14, y0, -.55, -.38)
E_.flat(nave, NAVE, muro, -.55)
Plano(2*EJE-MU, 0, (0, -1), (-1, 0)).flat(nave, NAVE, box(-D1, 4.5, -D0, 12.6), )
for a, b in ((D0, 2.35), (7.1, 7.95), (12.75, 13.55), (18.35, 19.1), (23.95, 24.75), (33.6, D1+.06)):
    E_.block(nave, NAVE2, a, b, 2, 12.2, -.55, .05)
Plano(0, D1, (-1, 0), (0, 1)).flat(nave, NAVE, box(-MU, FOOT, -2*EJE+MU, 5.02))
for s, y in ((-.55, 16.25), (.55, 16.25), (-6.55, 13.3), (6.55, 13.3)):
    Plano(EJE, D1, (-1, 0), (0, 1)).flat(mnave, VIDRIO, box(s-.1, y, s+.1, y+.95), .02)
# Iron balcony of the first bay over its moulded box.
E_.block(nave, NAVE2, 2.35, 7.1, 7.32, 7.52, -.55, .5)
E_.block(mnave, NAVE, 2.35, 7.0, 5.0, 7.32, -.55, .12)
E_.block(nnave, ('Concrete', 'efb98f'), 3.0, 6.3, 5.7, 6.75, .12, .16)
for y in (7.62, 8.02, 8.48):
    nnave.tube(HIERRO, [V(*E_.at(s, y, e)) for s, e in ((2.4, .0), (2.4, .44), (7.05, .44), (7.05, .0))], .02, 4)
for i in range(37):
    s = 2.4+i*4.65/36
    nnave.tube(HIERRO, [V(*E_.at(s, 7.52, .44)), V(*E_.at(s+(.05 if i % 2 else -.05), 7.82, .44)), V(*E_.at(s, 8.02, .44)), V(*E_.at(s-(.05 if i % 2 else -.05), 8.25, .44)), V(*E_.at(s, 8.48, .44))], .01, 3)
# East aisle: low roof over flat arches.
AU = 65.0
A_ = Plano(AU, 0, (0, 1), (1, 0))
arcos = [(4.45, 1.85), (11.25, 2.0), (16.6, .5), (20.85, 1.55)]
w = box(2.0, FOOT, 23.3, 3.9)
for s, r in arcos:
    h = arco(s, r, FOOT, 2.62, 8) if r < 1 else [(s-r, FOOT), (s-r, 1.75), (s-r*.94, 2.15), (s-r*.75, 2.42), (s-r*.4, 2.58), (s, 2.62), (s+r*.4, 2.58), (s+r*.75, 2.42), (s+r*.94, 2.15), (s+r, 1.75), (s+r, FOOT)]
    w = w.difference(Polygon(h))
    A_.rim(mnave, NAVE2, h[:-1]+[h[-1]], -.35, 0, False, True)
    if s < 5:   # Open into the porch, behind a grille.
        for i in range(25):
            q = s-r+.06+i*(2*r-.12)/24
            A_.block(nnave, HIERRO, q-.011, q+.011, -1.6, 2.6-.5*(abs(q-s)/r)**3, -.2, -.178)
        for y in (-1.5, .3, 1.7):
            A_.block(nnave, HIERRO, s-r, s+r, y, y+.035, -.21, -.17)
        continue
    A_.flat(nave, ('Concrete', '6a5d46'), box(s-r-.3, FOOT, s+r+.3, 2.8), -2.2)
    for a in (-1, 1):
        put(mnave, ('Concrete', '94825c'), [A_.at(s+a*(r+.3), FOOT, -.35), A_.at(s+a*(r+.3), 2.8, -.35), A_.at(s+a*(r+.3), 2.8, -2.2), A_.at(s+a*(r+.3), FOOT, -2.2)], (0, -a, 0))
    put(mnave, ('Concrete', '7f6f50'), [A_.at(s-r-.3, 2.8, -.35), A_.at(s+r+.3, 2.8, -.35), A_.at(s+r+.3, 2.8, -2.2), A_.at(s-r-.3, 2.8, -2.2)], (0, 0, -1))
    put(mnave, LOSETA, [A_.at(s-r-.3, -1.6, 0), A_.at(s+r+.3, -1.6, 0), A_.at(s+r+.3, -1.6, -2.2), A_.at(s-r-.3, -1.6, -2.2)], (0, 0, 1))
A_.flat(nave, NAVE, w)
put(nave, TEJA3, [(MU-.5, 2.2, 5.85), (MU-.5, 23.4, 5.85), (66.05, 23.4, 3.6), (66.05, 2.2, 3.6)], (1, 0, 2))
put(nave, BORDE, [(66.05, 2.2, 3.6), (66.05, 23.4, 3.6), (66.05, 23.4, 3.42), (66.05, 2.2, 3.42)], (1, 0, 0))
put(nave, NAVE, [(66.05, 2.2, 3.42), (66.05, 23.4, 3.42), (65.0, 23.4, 3.46), (65.0, 2.2, 3.46)], (0, 0, -1))
for i in range(52):
    t = 2.3+i*.406
    for s in (-1, 1):
        put(nnave, TEJA3, [(MU, t+.1+s*.09, 5.66), (66.04, t+.1+s*.09, 3.62), (66.04, t+.1, 3.675), (MU, t+.1, 5.715)], (.2, s, .5))
# Porch end wall with one round arch and a stepped, scrolled parapet.
PD = 2.0
P_ = Plano(0, PD, (1, 0), (0, -1))   # seen from the avenue; s = U runs to the left
escal = [(60.15, 7.45), (60.95, 7.4), (61.1, 7.25), (61.15, 6.95), (61.3, 6.6), (61.35, 6.15), (61.75, 6.05), (61.9, 5.75), (62.2, 5.4), (62.45, 5.3), (62.5, 4.95), (64.6, 5.1), (64.9, 4.95), (65.1, 4.75)]
ar = arco(62.35, 1.65, FOOT, 3.5, 12)
w = Polygon([(60.15, FOOT), *escal, (65.1, FOOT)]).difference(Polygon(ar))
P_.flat(nave, NAVE2, w)
P_.rim(mnave, NAVE2, ar, -.35, 0, False, True)
Plano(0, PD+.35, (1, 0), (0, 1)).flat(nave, NAVE2, Polygon([(60.15, 3), *escal, (65.1, 3)]).difference(Polygon(ar)))
put(nave, NAVE2, [(59.9, D0-.01, FOOT), (60.2, D0-.01, FOOT), (60.2, D0-.01, 7.4), (59.9, D0-.01, 7.4)], (0, -1, 0))   # Closes the corner behind the front.
put(nave, NAVE2, [(65.1, PD, FOOT), (65.1, PD+.35, FOOT), (65.1, PD+.35, 4.75), (65.1, PD, 4.75)], (1, 0, 0))
for (a, b), (c, d) in zip(escal, escal[1:]):
    h = hypot(c-a, d-b)
    m = (b-d)/h, (c-a)/h
    put(mnave, ('Concrete', '6f6350'), [(a, PD-.05, b), (c, PD-.05, d), (c, PD+.4, d), (a, PD+.4, b)], (m[0], 0, m[1]))
    put(mnave, ('Concrete', '6f6350'), [(a, PD-.05, b), (c, PD-.05, d), (c, PD-.05, d-.1), (a, PD-.05, b-.1)], (0, -1, 0))
put(nave, ('Concrete', 'b99f74'), [(60.15, 6.45, FOOT), (64.9, 6.45, FOOT), (64.9, 6.45, 3.85), (60.15, 6.45, 4.3)], (0, -1, 0))
put(mnave, ('Concrete', 'a58c64'), [(60.15, 2.35, 4.25), (64.65, 2.35, 3.85), (64.65, 6.45, 3.85), (60.15, 6.45, 4.25)], (0, 0, -1))
put(nave, LOSETA, [(60.15, 2, -1.2), (65, 2, -1.2), (65, 6.45, -1.2), (60.15, 6.45, -1.2)], (0, 0, 1))
Plano(64.65, 0, (0, -1), (-1, 0)).flat(mnave, NAVE2, box(-6.45, FOOT, -2.35, 3.86).difference(Polygon([(-s, y) for s, y in [(2.6, FOOT), (2.6, 1.75), (2.71, 2.15), (3.06, 2.42), (3.71, 2.58), (4.45, 2.62), (5.19, 2.58), (5.84, 2.42), (6.19, 2.15), (6.3, 1.75), (6.3, FOOT)]])))
dentro = arco(3.55, .88, -1.2, 2.55, 8)   # Dark arched door in the nave wall, inside the porch.
E_.flat(mnave, ('Concrete', '33281f'), Polygon(dentro), .03)
E_.loft(nnave, NAVE2, [(3.55+(s-3.55)*1.14, y+(.12 if y > 0 else 0)) for s, y in dentro], .06, dentro, .05)
E_.rim(nnave, NAVE2, [(3.55+(s-3.55)*1.14, y+(.12 if y > 0 else 0)) for s, y in dentro], 0, .06, False, False)
E_.flat(nave, NAVE, box(D0, FOOT, 23.5, 5.9)), E_.flat(nave, NAVE, box(23.5, FOOT, D1, 4.52), -.55)
# West aisle and back rooms: no photo shows them, so they stay plain.
W_ = Plano(39.25, 0, (0, -1), (-1, 0))
W_.flat(nave, CREMA, box(-35, FOOT, -13.5, 3.6))
put(nave, TEJA3, [(39.0, 13.5, 3.6), (39.0, 35, 3.6), (2*EJE-MU, 35, 5.85), (2*EJE-MU, 13.5, 5.85)], (-1, 0, 2))
bloque = [(33, 35), (44.5, 35), (44.5, 41.5), (33, 41.5)]
for (a, b), (c, d), n in zip(bloque, bloque[1:]+bloque[:1], ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
    put(nave, NAVE2, [(a, b, FOOT), (c, d, FOOT), (c, d, 5.9), (a, b, 5.9)], n)
for u, n in ((32.7, (-.25, 0, 1)), (44.8, (.35, 0, 1))):
    put(nave, TEJA3, [(41, 34.7, 7.3), (41, 41.8, 7.3), (u, 41.8, 5.85), (u, 34.7, 5.85)], n)
for d, n in ((35, -1), (41.5, 1)):
    put(nave, NAVE2, [(33, d, 5.9), (44.5, d, 5.9), (41, d, 7.28)], (0, n, 0))

# Transept: a scrolled gable, lower barrel roof behind it -------------------------------------------------------
cruc, mcruc, ncruc = part('Crucero'), part('Mid Crucero remates'), part('Near Crucero detalle')
GC, OJ, OY = 27.6, 27.65, 5.4   # Axis of the gable; centre of its round window.
G_ = Curvo(65.5, 0, (0, 1), (1, 0), GC, 1.0, 4.3)   # Bulge solved from four panoramas: 1.0 m, error 0.3 m.
HASTIAL = [(-4.3, FOOT), (-4.3, 8.75), (-4.55, 8.95), (-4.55, 9.25), (-4.2, 9.45), (-4.05, 9.95), (-2.35, 10.0), (-2.1, 10.15), (-1.85, 10.55), (-1.45, 10.78), (-1.1, 11.1), (-.7, 11.5), (-.3, 11.68), (.1, 11.68), (.55, 11.5), (.9, 11.1), (1.15, 10.72), (1.6, 10.4), (1.85, 10.1), (2.1, 9.98),
           (3.3, 9.95), (3.45, 9.6), (3.85, 9.35), (4.1, 9.15), (4.1, 8.85), (4.0, 8.7), (4.0, FOOT)]
hast = G_.densa([(GC+a, b) for a, b in HASTIAL])
g = Polygon(hast)
ojo = [(OJ+.97*cos(tau*i/16), OY+.97*sin(tau*i/16)) for i in range(16)]
nic, sl = arco(27.7, .4, 8.5, 10.3, 8), [arco(s, .15, 1.45, 4.0, 4) for s in (25.4, 29.9)]
for h in (ojo, nic, *sl):
    g = g.difference(Polygon(h))
G_.flat(cruc, NAVE, g)
for h, e, color in ((ojo, -.35, NEGRO), (nic, -.3, NAVE2), (sl[0], -.3, NEGRO), (sl[1], -.3, NEGRO)):
    G_.flat(cruc, color, Polygon(h), e)
    G_.rim(mcruc, NAVE2, h, e, 0, True, True)
G_.loft(ncruc, NAVE2, [(OJ+(s-OJ)*1.07, OY+(y-OY)*1.07) for s, y in ojo+ojo[:1]], .05, ojo+ojo[:1], .02)
for a in range(3):
    w = pi*a/3
    ncruc.tube(HIERRO, [V(*G_.at(OJ-.95*cos(w), OY-.95*sin(w), -.33)), V(*G_.at(OJ+.95*cos(w), OY+.95*sin(w), -.33))], .02, 4)
G_.rim(mcruc, NAVE2, hast, -.45, 0, False, False)
Curvo(65.05, 0, (0, -1), (-1, 0), -GC, -1.0, 4.3).flat(cruc, NAVE2, Polygon([(-a, max(b, 7)) for a, b in hast]))
for (a, b), (c, d) in zip(hast[2:-3], hast[3:-2]):   # Red tile coping along the whole curve.
    h = hypot(c-a, d-b)
    m = -(d-b)/h, (c-a)/h
    q = [(a, b), (c, d), (c+m[0]*.13, d+m[1]*.13), (a+m[0]*.13, b+m[1]*.13)]
    for e, n in ((.12, 1), (-.55, -1)):
        put(mcruc, TEJA2, [G_.at(*p, e) for p in q], (n, 0, 0))
    put(mcruc, TEJA2, [G_.at(*q[3], .12), G_.at(*q[2], .12), G_.at(*q[2], -.55), G_.at(*q[3], -.55)], (0, *m))
    put(mcruc, TEJA2, [G_.at(*q[0], .12), G_.at(*q[1], .12), G_.at(*q[1], 0), G_.at(*q[0], 0)], (0, -m[0], -m[1]))
for d, n, y in ((GC-4.0, -1, 7.4), (GC+3.9, 1, 7.3)):
    put(cruc, NAVE, [(MU-.5, d, FOOT), (65.4, d, FOOT), (65.4, d, y), (MU-.5, d, y)], (0, n, 0))
for k, fin in ((1, (4.3, 7.15)), (-1, (4.02, 7.56))):   # The north eave stays behind the gable.
    techo(cruc, ncruc, TEJA2, GC-.05, [(0, 10.2), (1.4, 10.0), (2.5, 9.5), (3.25, 8.85), (3.25, 8.72), fin], MU-.5, lambda x: 65.2+max(0, 1-(x/4.3)**2), .42, .06, 'u', (k,))

# Apse: round hall, choir with its own roof, white half dome ------------------------------------------------------
abs_, mabs, nabs = part('Ábside'), part('Mid Ábside vanos'), part('Near Ábside detalle')
CU, CD, R, GIRO, PASO = 51.9, 35.8, 9.75, -12.5, 25.625


def faceta(t0, t1, r=R):
    a, b = (CU+r*cos(t0), CD+r*sin(t0)), (CU+r*cos(t1), CD+r*sin(t1))
    h = hypot(b[0]-a[0], b[1]-a[1])
    m = cos((t0+t1)/2), sin((t0+t1)/2)
    return Plano(*a, ((b[0]-a[0])/h, (b[1]-a[1])/h), m), h


for i in range(8):
    b0, tercio = radians(GIRO+PASO*i), radians(PASO/3)
    visto = i < 7
    for j in range(3):
        G, h = faceta(b0+tercio*j, b0+tercio*(j+1))
        top = [(0, 9.6), (h*.5, 9.7), (h, 9.9)] if j == 0 else [(0, 9.9), (h*.5, 10.02), (h, 9.9)] if j == 1 else [(0, 9.9), (h*.5, 9.7), (h, 9.6)]
        w = Polygon([(0, FOOT), *(top if visto else top[::2]), (h, FOOT)])
        if visto:
            alta, baja = arco(h/2, .4, 5.0, 8.4, 4), arco(h/2, .33, 1.3, 3.1, 4)
            for q, y0, y1 in ((alta, 5.0, 8.4), (baja, 1.3, 3.1))[:1 if i < 2 else 2]:   # The canopy hides the first six below.
                w = w.difference(Polygon(q))
                G.flat(abs_, VITRAL2, Polygon(q), -.3)
                G.rim(mabs, BLANCO, q, -.3, 0, True, True)
                r = q[-1][0]-h/2
                G.loft(mabs if y0 > 4 else nabs, BLANCO, [(h/2+(s-h/2)*1.42, y+(.17 if y > y0 else 0)) for s, y in q], .07, q, .07)
                G.rim(nabs, BLANCO, [(h/2+(s-h/2)*1.42, y+(.17 if y > y0 else 0)) for s, y in q], 0, .07, False, False)
                G.block(nabs, BLANCO, h/2-.022, h/2+.022, y0, y1-.03, -.3, -.26)
                for y in range(1, 7):
                    if y0+.55*y < y1-.25:
                        G.block(nabs, BLANCO, h/2-r, h/2+r, y0+.55*y, y0+.55*y+.03, -.3, -.265)
            G.block(mabs, BLANCO, 0, h, 4.62, 4.86, 0, .22)
            G.block(mabs, NAVE2, 0, h, 3.75, 3.88, 0, .12)
            G.block(mabs, BLANCO, 0, h, 1.0, 1.16, 0, .12)
            if j == 1:
                G.block(nabs, BLANCO, .2, h-.2, 8.84, 8.95, 0, .2)
                G.block(nabs, BLANCO, .35, h-.35, 8.76, 8.84, 0, .12)
                o = [(h/2+.27*cos(tau*a/16), 9.4+.27*sin(tau*a/16)) for a in range(17)]
                G.loft(nabs, BLANCO, o, .06, [(h/2+(s-h/2)*.68, 9.4+(y-9.4)*.68) for s, y in o], .06)
                G.rim(nabs, BLANCO, o, 0, .06, False, False)
        G.flat(abs_, NAVE2, w)
        G.rim(mabs, BLANCO, [(0, 9.3), *top, (h, 9.3)][1:-1], -.3, .08, False, True)
        for (a, y), (c, z) in zip(top, top[1:]):
            put(mabs, BLANCO, [G.at(a, y-.14, .08), G.at(c, z-.14, .08), G.at(c, z, .08), G.at(a, y, .08)], (*G.n, 0))
            put(mabs, NAVE2, [G.at(a, 8.9, -.3), G.at(c, 8.9, -.3), G.at(c, z, -.3), G.at(a, y, -.3)], (-G.n[0], -G.n[1], 0))
    if visto:
        for t in (b0,):
            G = Plano(CU+R*cos(t), CD+R*sin(t), (-sin(t), cos(t)), (cos(t), sin(t)))
            G.block(mabs, COBRE, -.2, .2, 4.86, 7.85, -.1, .2), G.block(mabs, BLANCO, -.28, .28, 7.85, 8.0, -.1, .32), G.block(mabs, COBRE, -.24, .24, 8.0, 9.3, -.1, .26)
            G.block(mabs, BLANCO, -.32, .32, 9.3, 9.45, -.1, .36), G.block(mabs, NAVE2, -.22, .22, FOOT, 4.62, -.1, .2)
            torno(nabs, BLANCO, *G.at(0, 0, .12)[:2], [(.14, 9.45), (.17, 9.55), (.08, 9.68), (.14, 9.78), (.15, 9.88), (.06, 10.0), (.01, 10.15)], 8)
            torno(nabs, COBRE, *G.at(0, 0, .24)[:2], [(.02, 7.2), (.1, 7.35), (.16, 7.6), (.2, 7.85)], 8)
for i in range(24):
    a, b = radians(GIRO+PASO/3*i), radians(GIRO+PASO/3*(i+1))
    put(abs_, TECHO, [(CU, CD, 9.0), (CU+(R-.3)*cos(a), CD+(R-.3)*sin(a), 8.95), (CU+(R-.3)*cos(b), CD+(R-.3)*sin(b), 8.95)], (0, 0, 1))
CP = [(0, 16.4), (1.1, 16.25), (2.2, 15.7), (3.2, 14.95), (3.2, 14.83), (4.6, 13.8), (5.75, 12.55)]
CF = 39.3
techo(abs_, nabs, TEJA, EJE, CP, D1, CF+.35, .46, .06)
for k in (-1, 1):
    for (x, y), (v, w) in zip(CP, CP[1:]):
        if v > x:
            put(mabs, BORDE, [(EJE+k*x, CF+.36, y+.04), (EJE+k*v, CF+.36, w+.04), (EJE+k*v, CF+.36, w-.18), (EJE+k*x, CF+.36, y-.18)], (0, 1, 0))
            put(mabs, BORDE, [(EJE+k*x, CF+.36, y-.18), (EJE+k*v, CF+.36, w-.18), (EJE+k*v, CF, w-.18), (EJE+k*x, CF, y-.18)], (0, 0, -1))
    G = Plano(EJE+k*5.0, 0, (0, k), (k, 0))
    v = arco(k*35.7, .2, 11.15, 12.2, 4)
    w = Polygon([(k*D1, 8.9), (k*CF, 8.9), (k*CF, 13.1), (k*D1, 13.1)])
    if k > 0:
        w = w.difference(Polygon(v))
        G.flat(abs_, VIDRIO, Polygon(v), -.3), G.rim(mabs, BLANCO, v, -.3, 0, True, True)
        G.block(nabs, BLANCO, 35.4, 36.0, 11.03, 11.15, 0, .1)
    G.flat(abs_, NAVE2, w)
testero(abs_, NAVE2, EJE, CP, CF, 8.9, 1, half=5.0)
def cupula(r, n, m):
    """Half dome against the choir gable, 15% wider than it is high."""
    return [[(EJE+1.15*r*cos(pi*i/n)*cos(pi/2*j/m*.998), CF+1.15*r*sin(pi*i/n)*cos(pi/2*j/m*.998), 9.85+r*sin(pi/2*j/m)) for i in range(n+1)] for j in range(m+1)]


grid(abs_, CUPULA, cupula(3.95, 9, 4), lambda i, j, c: (c[0]-EJE, c[1]-CF+.3, c[2]-9.6))
grid(nabs, CUPULA, cupula(4.05, 20, 8), lambda i, j, c: (c[0]-EJE, c[1]-CF+.3, c[2]-9.6))
# Flat canopy over the side entrance, carried by a white wall at its south end.
mar = part('Mid Ábside marquesina')
C0, C1, CX = 31.65, 41.7, 65.0
prof = [(CU+7.9, C0), (CX, C0), (CX, 40.5), (61.0, C1), (CU+6.6, C1)]
S_ = Plano(0, 0, (1, 0), (0, 1))
S_.plan(mar, PALIDO, prof, 3.45, 4.3)
S_.plan(mar, BLANCO, [(CU+7.9, C0-.08), (CX+.08, C0-.08), (CX+.08, 40.56), (61.03, C1+.08), (CU+6.6, C1+.08)], 4.3, 4.42)
S_.plan(mar, BLANCO, [(60.4, 40.0), (64.9, 40.0), (64.9, 40.45), (61.0, 41.6), (59.5, 41.6)], FOOT, 3.46, False)   # White wall of its south end, closed against the apse.
S_.plan(mar, ('Concrete', '4c4540'), [(64.35, 35.8), (64.8, 35.8), (64.8, 36.9), (64.35, 36.9), (64.35, 35.8)], FOOT, 3.46, False)   # Dark post under the middle.
M_ = Plano(62.2, 0, (0, 1), (1, 0))
w = box(31.4, FOOT, 37.9, 3.46)
for q, y0, e in ((arco(33.65, .47, 1.25, 2.9, 6), 1.25, -.16), (arco(32.15, .6, -1.3, 2.98, 6), -1.3, -.22), (arco(36.5, .5, -1.3, 2.95, 6), -1.3, -.22)):   # The third shows only in 1499934, behind the post.
    w = w.difference(Polygon(q))
    M_.flat(mar, NEGRO, Polygon(q), e), M_.rim(mar, NAVE2, q, e, 0, True, True)
    c, r = (q[0][0]+q[-1][0])/2, (q[-1][0]-q[0][0])/2
    M_.loft(nabs, BLANCO, [(c+(s-c)*1.16, y+(.08 if y > y0 else 0)) for s, y in q], .03, q, .03)
M_.flat(mar, NAVE2, w)
put(mar, NAVE2, [(62.2, 37.9, FOOT), (61.0, 37.9, FOOT), (61.0, 37.9, 3.46), (62.2, 37.9, 3.46)], (0, 1, 0))
Plano(61.85, 0, (0, 1), (1, 0)).flat(mar, ('Concrete', '3b3733'), box(37.9, FOOT, 40.0, 3.46))   # Dark recess beside the white wall.
o = [(36.2+.3*cos(tau*a/16), 3.87+.3*sin(tau*a/16)) for a in range(17)]
Plano(CX, 0, (0, 1), (1, 0)).loft(nabs, BLANCO, o, .05, [(36.2+(s-36.2)*.68, 3.87+(y-3.87)*.68) for s, y in o], .05)
Plano(CX, 0, (0, 1), (1, 0)).rim(nabs, BLANCO, o, 0, .05, False, False)

# Convent wing ------------------------------------------------------------------------------------------------
ala, mala, nala = part('Ala del convento'), part('Mid Ala vanos y balcones'), part('Near Ala detalle')
WD, W0, W1, WB = .8, 4.85, 44.35, 14.1
# s runs to the right seen from the street, so s = -U.
L = Plano(0, WD, (-1, 0), (0, -1))


def rect(c, r, y0, y1):
    return [(c-r, y0), (c-r, y1), (c+r, y1), (c+r, y0)]


def vano(P, far, mid, near, pts, depth=.18, glass=VIDRIO, frame=ALUM, cols=2, trans=None, trim=None, tw=.1, sill=True, jamb=CREMA2):
    """One opening: glass, reveal, sliding frame, trim and sill. Returns the hole."""
    P.flat(far, glass, Polygon(pts), -depth)
    P.rim(mid, jamb, pts, -depth, 0, True, True)
    a, b, y0, y1 = pts[0][0], pts[-1][0], pts[0][1], max(y for _, y in pts)
    side = pts[1][1]
    if frame:
        for i in range(cols+1):
            s = a+(b-a-.05)*i/cols
            P.block(near, frame, s, s+.05, y0, side if i in (0, cols) else (trans or y1-.04), -depth, -depth+.05)
        for y in (y0, trans or side-.05):
            P.block(near, frame, a, b, y, y+.05, -depth, -depth+.055)
    if trim:
        c, r = (a+b)/2, (b-a)/2
        o = [(c+(s-c)*(1+tw/r), y+(tw if y > y0 else 0)) for s, y in pts]
        P.loft(near, trim, o, .045, pts, .045)
        P.rim(near, trim, o, 0, .045, False, False)
    if sill:
        P.block(near, trim or jamb, a-.14, b+.14, y0-.1, y0, 0, .1)
    return Polygon(pts)


def alero(P, mid, c, w, y, rise, out=.55, steps=(), color=CREMA2, thick=.13):
    """Moulded hood: a wave from scrolled ends to a raised middle, on two brackets."""
    n = 16
    def f(t):
        t = abs(t)
        return rise*(.5+.5*cos(pi*min(1, t/.78))) if t < .78 else 0
    top = [(c+w*(2*i/n-1), y+f(2*i/n-1)) for i in range(n+1)]
    low = [(s, h-thick) for s, h in top]
    for i in range(n):
        q = [P.at(*top[i], 0), P.at(*top[i+1], 0), P.at(*top[i+1], out), P.at(*top[i], out)]
        put(mid, color, q, (0, 0, 1))
        put(mid, color, [(a, b, h-thick) for a, b, h in q], (0, 0, -1))
        put(mid, color, [P.at(*top[i], out), P.at(*top[i+1], out), P.at(*low[i+1], out), P.at(*low[i], out)], (*P.n, 0))
    for k, (s, h) in ((-1, top[0]), (1, top[-1])):
        put(mid, color, [P.at(s, h, 0), P.at(s, h, out), P.at(s, h-thick, out), P.at(s, h-thick, 0)], (P.s[0]*k, P.s[1]*k, 0))
        a, b = sorted((s, s-k*.2))
        P.block(mid, color, a, b, h-thick-.14, h-thick, 0, out*.8)
        P.block(mid, color, a, b, h-thick-.3, h-thick-.14, 0, out*.45)


def antepecho(P, mid, near, c, w, y0, y1, out=.8, color=PALIDO, peak=.95):
    """Solid balcony with rounded corners over a triangular corbel."""
    pts = [(c-w, 0), (c-w, out*.55), (c-w+.1, out*.82), (c-w+.3, out), (c+w-.3, out), (c+w-.1, out*.82), (c+w, out*.55), (c+w, 0)]
    P.plan(mid, color, pts, y0, y1)
    P.plan(near, CREMA2, [(s+(.04 if s > c else -.04), e+(.04 if e else 0)) for s, e in pts], y1, y1+.07)
    P.plan(near, CREMA2, [(s+(.03 if s > c else -.03), e+(.03 if e else 0)) for s, e in pts], y0-.06, y0)
    tip = P.at(c, y0-peak, .02)
    ring = [P.at(s, y0-.06, e) for s, e in pts]
    for a, b in zip(ring, ring[1:]):
        m = (a[0]+b[0])/2-tip[0], (a[1]+b[1])/2-tip[1]
        put(mid, CREMA2, [a, b, tip], (*m, -1))


def anillo(P, near, s, y, r=.3, color=CREMA2):
    o = [(s+r*(1+.12*cos(8*tau*a/24))*cos(tau*a/24), y+r*(1+.12*cos(8*tau*a/24))*sin(tau*a/24)) for a in range(25)]
    P.loft(near, color, o, .05, [(s+(p-s)*.72, y+(q-y)*.72) for p, q in o], .05)
    P.rim(near, color, o, 0, .05, False, False)


alto = Polygon([(-W1, FOOT), (-W1, 13.2), (-38.9, 13.2), (-38.9, 9.6), (-W0, 9.6), (-W0, FOOT)])
cuts = []


def hueco(pts, **kw):
    cuts.append(vano(L, ala, mala, nala, pts, **kw))


# Blank bay beside the church: single arched windows and the roof terrace arcade.
for u, r, y0, y1 in ((43.35, .33, 6.35, 8.1), (43.35, .33, 2.4, 4.08), (39.22, .36, 3.85, 5.62)):
    hueco(arco(-u, r, y0, y1, 4), trim=CREMA2, tw=.12, trans=y1-r*1.2)
for u in (43.9, 43.15, 42.05, 41.3, 40.3, 39.55):
    a = arco(-u, .28, 11.15, 12.75, 4)
    cuts.append(Polygon(a))
    L.rim(mala, CREMA, a, -.25, 0, True, True)
# Third floor: sliding windows under blind arched heads.
for u, r, y0, y1 in ((36.9, .3, 7.65, 8.75), (34.35, .3, 7.7, 8.8), (32.45, .48, 7.7, 8.65), (30.6, .3, 7.7, 8.8), (24.1, .32, 7.7, 8.8), (18.15, .3, 7.65, 8.7), (11.2, .32, 7.65, 8.75)):
    hueco(rect(-u, r, y0, y1))
    L.loft(nala, CREMA2, arco(-u, r+.07, y1, y1+r+.1, 4)[1:-1], .03, arco(-u, r-.03, y1, y1+r, 4)[1:-1], .03)
for a, b, c_, d_ in ((28.6, 27.05, 26.9, 26.4), (20.95, 19.55, 22.0, 21.45)):
    hueco(rect(-(a+b)/2, (a-b)/2, 7.7, 8.75)), hueco(rect(-(c_+d_)/2, (c_-d_)/2, 7.7, 8.75), cols=1)
for a, b in ((15.85, 13.7), (10.25, 8.65)):
    hueco(rect(-(a+b)/2, (a-b)/2, 7.7, 8.72))
for a, b in ((28.7, 26.3), (22.1, 19.45), (15.95, 13.6), (10.35, 8.55)):   # Curved moulding over the wide groups.
    c, r = -(a+b)/2, (a-b)/2
    o = [(c-r, 8.86), (c-r, 9.0), (c-r*.72, 9.02), (c-r*.55, 9.12), (c, 9.24), (c+r*.55, 9.12), (c+r*.72, 9.02), (c+r, 9.0), (c+r, 8.86)]
    L.prism(nala, CREMA2, o, 0, .05)
for u in (25.35, 16.7, 6.35):
    hueco(rect(-u, .22, 8.3, 8.85))
# Second floor: open loggias, twins and triples with hoods and rounded balconies.
SOMBRA = ('Concrete', 'bda988')


def loggia(pts, window=None):
    cuts.append(vano(L, ala, mala, nala, pts, depth=.9, glass=SOMBRA, frame=None, trim=CREMA2, sill=False, tw=.09))
    if window:
        a, b, y = window
        L.flat(mala, VIDRIO, box(a, pts[0][1], b, y), -.88)
        L.block(nala, ALUM, a, b, y-.05, y, -.88, -.84), L.block(nala, ALUM, (a+b)/2-.025, (a+b)/2+.025, pts[0][1], y, -.88, -.83)


hueco(arco(-36.9, .42, 3.95, 5.68, 4), trim=CREMA2, trans=5.1)
hueco(arco(-7.05, .45, 4.15, 5.75, 4), trim=CREMA2, trans=5.15)
loggia(arco(-34.35, .38, 3.95, 5.58, 4), (-34.35, -33.97, 4.85))
loggia(arco(-32.45, .5, 4.0, 5.8, 4), (-32.95, -31.95, 4.9))
loggia(arco(-9.45, .45, 4.0, 5.85, 4))
for u in (30.9, 30.2, 24.5, 23.85, 18.3, 17.65, 12.45, 11.8):
    loggia(arco(-u, .24, 3.97, 5.5, 4), (-u-.24, -u+.24, 4.75) if u in (24.5, 23.85, 18.3, 11.8) else None)
for c, g in ((27.8, 0), (21.2, .1), (14.85, 0)):
    loggia(arco(-c, .48+g/2, 4.05, 5.78, 4), (-c-.45, -c+.3, 4.8) if c > 25 else None)
    for k in (-1, 1):
        loggia(arco(-c+k*(.95+g), .22, 4.05, 5.5, 4), (-c+k*(.95+g)-.22, -c+k*(.95+g)+.22, 4.75) if k < 0 and c < 16 else None)
        torno(nala, CREMA2, *L.at(-c+k*(.6+g*.7), 0, .03)[:2], [(.09, 4.05), (.06, 4.15), (.06, 5.15), (.1, 5.25)], 8)
for c, w, y, rise in ((36.9, .92, 5.95, .32), (32.45, 1.18, 6.0, .32), (27.8, 1.62, 5.8, .62), (24.17, 1.0, 5.8, .26), (21.2, 1.78, 5.8, .62), (17.97, .95, 5.8, .26), (14.85, 1.45, 5.8, .62), (9.45, 1.1, 6.05, .3)):
    alero(L, mala, -c, w, y, rise)
for c, w in ((36.9, .78), (32.45, 1.18), (27.8, 1.35), (21.2, 1.75), (14.85, 1.32), (9.45, .98)):
    antepecho(L, mala, nala, -c, w, 2.9, 3.9, peak=.55)
# Ground floor: dark openings under a continuous shallow canopy.
for a, b, y0, y1, grid_ in ((43.7, 43.3, .55, 1.15, 0), (41.5, 40.7, .2, 1.15, 0), (34.55, 33.9, 0, 1.35, 0), (31.0, 30.35, 0, 1.35, 1), (28.95, 26.4, .05, 1.42, 1), (25.1, 23.1, .1, 1.42, 1), (21.95, 21.55, .4, 1.5, 1), (21.2, 20.2, .4, 1.5, 1), (19.95, 19.55, .4, 1.5, 1),
                            (18.45, 17.45, .45, 1.5, 1), (15.45, 14.0, .15, 1.5, 1), (12.35, 11.2, .2, 1.5, 1), (7.85, 6.4, .2, 1.5, 1)):
    hueco(rect(-(a+b)/2, (a-b)/2, y0, y1), cols=max(1, round((a-b)/.65)))
    if grid_:
        m = ceil((a-b)/.16)
        for i in range(1, m):
            L.block(nala, BLANCO, -a+(a-b)*i/m-.008, -a+(a-b)*i/m+.008, y0, y1, .0, .016)
for a, b, color in ((37.3, 36.5, ('Concrete', '8a5a34')), (33.05, 31.95, ('Concrete', '3a2b26')), (10.25, 8.85, ('Concrete', '5a372c'))):
    hueco(rect(-(a+b)/2, (a-b)/2, -1.25, 1.42), glass=color, frame=None, sill=False, depth=.25)
L.flat(ala, CREMA, alto.difference(shapely.union_all(cuts)))
L.block(ala, CREMA, -39.1, -W0, 1.6, 2.35, 0, 1.15)
L.block(nala, CREMA2, -39.14, -W0, 2.35, 2.43, 0, 1.2)
frente = Plano(0, WD-1.15, (-1, 0), (0, -1))
for u in (37.0, 32.45, 27.4, 21.5, 15.1, 9.3):
    anillo(frente, nala, -u, 1.98)
for u in (35.0, 29.75, 23.05, 16.25, 5.4):   # Downpipes.
    nala.tube(CREMA2, [V(u, WD-.06, 2.45), V(u, WD-.06, 9.45)], .05, 6)
# Flat eave, parapet and curved pediment with a plain disc.
CE = .72
L.block(ala, CREMA, -39.2, -W0, 9.28, 10.25, 0, CE)
L.block(nala, CREMA2, -39.25, -W0, 10.17, 10.27, CE, CE+.06)
P2 = Plano(0, WD-CE, (-1, 0), (0, -1))
med = [(-3.45, 0), (-3.45, .28), (-2.75, .3), (-2.4, .5), (-1.95, .78), (-1.35, .98), (-1.3, 1.18), (-.72, 1.2), (-.5, 1.36), (-.25, 1.47), (0, 1.5)]
med = [(-21.65+s, 10.25+y) for s, y in med+[(-s, y) for s, y in med[-2::-1]]]
P2.prism(ala, CREMA, med, -.25, 0)
Plano(0, WD-CE+.25, (1, 0), (0, 1)).flat(ala, CREMA, Polygon([(-s, y) for s, y in med]))
for (a, b), (c, d) in zip(med[1:-2], med[2:-1]):
    put(nala, CREMA2, [P2.at(a, b, .05), P2.at(c, d, .05), P2.at(c, d-.08, .05), P2.at(a, b-.08, .05)], (*P2.n, 0))
    put(nala, CREMA2, [P2.at(a, b+.03, .05), P2.at(c, d+.03, .05), P2.at(c, d+.03, -.28), P2.at(a, b+.03, -.28)], (0, 0, 1))
P2.prism(mala, BLANCO, [(-21.65+.52*cos(tau*i/20), 10.3+.58*sin(tau*i/20)) for i in range(20)], 0, .06)
# Roof terrace over the church-end bay.
T_ = Plano(38.9, 0, (0, -1), (-1, 0))
w = box(-4.2, 9.5, -WD, 13.2)
for s in (-2.0, -3.0):
    a = arco(s, .3, 11.15, 12.75, 4)
    w = w.difference(Polygon(a))
    T_.rim(mala, CREMA, a, -.25, 0, True, True)
T_.flat(ala, CREMA, w)
Plano(38.65, 0, (0, 1), (1, 0)).flat(ala, CREMA, Polygon([(-x, y) for x, y in w.exterior.coords], [[(-x, y) for x, y in i.coords] for i in w.interiors]))
T2 = Plano(0, 4.2, (-1, 0), (0, -1))
w = box(-38.9, 9.5, -37.0, 13.2)
for s in (-38.35, -37.55):
    a = arco(s, .3, 11.15, 12.75, 4)
    w = w.difference(Polygon(a))
    T2.rim(mala, CREMA, a, -.25, 0, True, True)
T2.flat(ala, CREMA, w)
Plano(37.0, 0, (0, -1), (-1, 0)).flat(ala, CREMA, box(-WB, 9.5, -4.2, 13.2))
Plano(0, WD+.25, (1, 0), (0, 1)).flat(ala, CREMA, Polygon([(38.9, 10.1), (W1, 10.1), (W1, 13.2), (38.9, 13.2)]).difference(shapely.union_all([Polygon([(-x, y) for x, y in c.exterior.coords]) for c in cuts if c.bounds[1] > 11])))
Plano(0, WB, (1, 0), (0, 1)).flat(ala, CREMA, box(37.0, 9.5, W1, 13.2))
for a, b, c, d in ((38.65, WD, W1, WD+.25), (38.65, WD, 38.9, 4.2), (37.0, 4.2, 38.9, 4.45), (37.0, 4.2, 37.25, WB), (37.0, WB-.25, W1, WB)):
    put(ala, PALIDO, [(a, b, 13.2), (c, b, 13.2), (c, d, 13.2), (a, d, 13.2)], (0, 0, 1))
put(ala, TECHO, [(W0, WD-.4, 9.9), (W1, WD-.4, 9.9), (W1, WB, 9.9), (W0, WB, 9.9)], (0, 0, 1))
Plano(0, WD-CE+.25, (1, 0), (0, 1)).flat(ala, CREMA, box(W0, 9.9, 39.2, 10.25))
put(ala, CREMA, [(W0, WD-CE, 10.25), (39.2, WD-CE, 10.25), (39.2, WD-CE+.25, 10.25), (W0, WD-CE+.25, 10.25)], (0, 0, 1))
Plano(0, WB, (1, 0), (0, 1)).flat(ala, CREMA, box(W0, FOOT, W1, 10.2))   # No photo shows the back.

# West block of six storeys -----------------------------------------------------------------------------------
blo, mblo, nblo = part('Bloque oeste'), part('Mid Bloque vanos y balcones'), part('Near Bloque detalle')
BU0, BU1, BD0, BD1, BC = -10.4, 4.85, .7, 42.0, -2.75
B_ = Plano(0, BD0, (-1, 0), (0, -1))
par = [(-7.6, FOOT), (-7.6, 20.3), (-5.65, 20.3), (-5.65, 20.66), (-2.75, 20.7), (-2.3, 20.95), (-1.85, 21.2), (-1.4, 21.35), (-1.38, 21.55), (-.75, 21.57), (-.5, 21.75), (-.25, 21.83), (0, 21.85)]
par = [(-BC+s, y) for s, y in par+[(-s, y) for s, y in par[-2::-1]]]
par[0], par[1], par[-1], par[-2] = (-BU1, FOOT), (-BU1, 20.3), (-BU0, FOOT), (-BU0, 20.3)
cuts = []


def hb(pts, **kw):
    cuts.append(vano(B_, blo, mblo, nblo, pts, jamb=TOSTADO2, trim=TOSTADO2, **kw))


FILA = 3.75
for r in range(5):   # Single arched windows of both sides.
    for u in (1.6, -6.78):
        if r in (1, 3) and u < 0:
            continue
        y = 15.7-FILA*r
        hb(arco(-u, .43, y, y+1.55, 4), trans=y+1.02)
for r in (0, 2, 4):
    for u in (-1.35, -3.85):
        y = 15.7-FILA*r
        hb([(-u-.8, y), (-u-.8, y+1.45), (-u, y+1.68), (-u+.8, y+1.45), (-u+.8, y)], trans=y+1.38)
for r in (1, 3):
    y = 15.7-FILA*r+.4
    for c in (-1.2, -6.78):
        hb(arco(-c, .3, y, y+1.2, 4), cols=1, trans=y+.9, sill=False)
        for k in (-1, 1):
            hb(arco(-c+k*.74, .18, y, y+1.02, 4), cols=1, trans=y+.8, sill=False)
        alero(B_, mblo, -c, 1.4, y+1.28, .62, .8, color=TOSTADO2)
        antepecho(B_, mblo, nblo, -c, 1.22, y-1.28, y-.08, .85, TOSTADO)
    for s in (-.3, .3):
        hb(arco(3.67+s, .2, y-.35, y+1.05, 4), cols=1, trans=y+.75)
cuts.append(vano(B_, blo, mblo, nblo, rect(3.4, 1.15, FOOT, -1.0), .7, NEGRO, None, sill=False))   # Garage under the canopy.
B_.flat(blo, TOSTADO, Polygon(par).difference(shapely.union_all(cuts)))
B_.block(mblo, PALIDO, -BU1, 4.72, -.75, -.02, 0, 1.2)
B_.block(nblo, CREMA2, -BU1, 4.72, -.02, .06, 0, 1.25)
# Low front room of the ground floor: door, arched door, window and a white balustrade before them.
SALA, e = Plano(0, BD0-2.2, (-1, 0), (0, -1)), -2.72
w = box(4.85, FOOT, -BU0-.03, -.78)
for pts, kw in ((rect(5.4, .38, e, -1.02), dict(glass=('Concrete', '3a2d28'), frame=None, sill=False)), (arco(8.5, .57, e, -1.0, 6), dict(glass=('Concrete', '3a2521'), frame=None, sill=False)), (rect(9.95, .2, -2.4, -1.42), dict(cols=1))):
    w = w.difference(vano(SALA, mblo, mblo, nblo, pts, trim=TOSTADO2, **kw))
SALA.flat(mblo, TOSTADO, w)
for u, n in ((-4.85, 1), (BU0+.03, -1)):
    put(mblo, TOSTADO, [(u, BD0, FOOT), (u, BD0-2.2, FOOT), (u, BD0-2.2, -.78), (u, BD0, -.78)], (n, 0, 0))
B_.block(mblo, PALIDO, 4.75, -BU0-.01, -.8, -.05, 0, 2.5)
B_.block(nblo, CREMA2, 4.75, -BU0-.01, -.05, .03, 0, 2.55)
B_.block(mblo, BLANCO, 5.9, 9.2, -2.27, -2.18, 3.0, 3.2), B_.block(mblo, BLANCO, 5.9, 9.2, FOOT, -2.62, 3.0, 3.2)
for s in (5.98, 7.55, 9.12):
    B_.block(mblo, BLANCO, s-.1, s+.1, FOOT, -2.14, 2.98, 3.22)
for i in range(18):
    s = 6.2+i*.155+(.16 if i > 7 else 0)
    torno(nblo, BLANCO, s*-1, BD0-3.1, [(.045, -2.62), (.03, -2.58), (.055, -2.48), (.03, -2.36), (.045, -2.27)], 6, lid=False)
B_.rim(blo, TOSTADO2, par[1:-1], -.3, 0, False, False)
B_.rim(nblo, TOSTADO2, par[1:-1], 0, .05, False, False)
for (a, b), (c, d) in zip(par[1:-2], par[2:-1]):
    put(nblo, TOSTADO2, [B_.at(a, b, .05), B_.at(c, d, .05), B_.at(c, d-.1, .05), B_.at(a, b-.1, .05)], (*B_.n, 0))
Plano(0, BD0+.3, (1, 0), (0, 1)).flat(blo, TOSTADO, Polygon([(-s, max(y, 19)) for s, y in par]))
# West wall: groups of three wide windows, rows repeated at the storey height.
WW = Plano(BU0, 0, (0, -1), (-1, 0))
w = box(-BD1, FOOT, -BD0, 20.3)
for r in range(4):
    for d in (5.3, 7.6, 9.9, 13.0, 15.3, 17.6, 21.0, 23.3, 25.6):
        if r > 1 and d > 20:   # Hidden by the garage next door in every photo.
            continue
        y = 16.0-FILA*r
        small = r == 1 and d in (9.9, 13.0)
        pts = rect(-d, .3, y+.75, y+1.25) if small else [(-d-.75, y), (-d-.75, y+1.08), (-d, y+1.3), (-d+.75, y+1.08), (-d+.75, y)]
        w = w.difference(vano(WW, blo, mblo, nblo, pts, jamb=TOSTADO2, trim=None if small else TOSTADO2, trans=None if small else y+1.02))
WW.flat(blo, TOSTADO, w)
# East side over the wing: two ledges and two hooded windows per storey.
EE, ALERO = Plano(BU1, 0, (0, 1), (1, 0)), 2.2   # Behind ALERO the front parapet stops and the eave is the top.
w = Polygon([(BD0, FOOT), (BD1, FOOT), (BD1, 19.2), (ALERO, 19.2), (ALERO, 20.3), (BD0, 20.3)])
for y in (12.2, 15.98):   # Two-leaf windows; only the upper pair and one head below show over the wing.
    for d in (3.7, 7.75, 11.8):
        w = w.difference(vano(EE, blo, mblo, nblo, rect(d, .85, y, y+1.28), jamb=DURAZNO, frame=None, trim=CREMA))
        EE.block(mblo, CREMA, d-.15, d+.15, y, y+1.28, -.17, .02)
        if y < 15:
            alero(EE, mblo, d, 1.15, y+1.5, .3, color=DURAZNO)
EE.flat(blo, DURAZNO, w)
for y in (10.55, 14.45):
    EE.block(mblo, CREMA, BD0, BD1, y, y+.22, 0, .7), EE.block(mblo, DURAZNO, BD0, BD1, y-.2, y, 0, .4)
EE.block(mblo, CREMA, BD0, BD1, 18.3, 19.24, 0, 1.0), EE.block(mblo, COBRE, BD0+.05, BD1-.05, 18.2, 18.3, 0, .95)   # Deep eave with a warm soffit.
Plano(0, BD1, (1, 0), (0, 1)).flat(blo, TOSTADO, box(BU0, FOOT, BU1, 20.3))
put(blo, TECHO, [(BU0, BD0, 19.19), (BU1, BD0, 19.19), (BU1, BD1, 19.19), (BU0, BD1, 19.19)], (0, 0, 1))
for P, a, b in ((Plano(BU0+.25, 0, (0, 1), (1, 0)), BD0+.3, BD1), (Plano(BU1-.25, 0, (0, -1), (-1, 0)), -ALERO, -BD0-.3), (Plano(0, BD1-.25, (-1, 0), (0, -1)), -BU1, -BU0)):
    P.flat(blo, TOSTADO, box(a, 19.1, b, 20.3))
for q in (((BU0, BD0+.3), (BU0+.25, BD1)), ((BU1-.25, BD0+.3), (BU1, ALERO)), ((BU0+.25, BD1-.25), (BU1, BD1))):
    (a, b), (c, d) = q
    put(blo, TOSTADO2, [(a, b, 20.3), (c, b, 20.3), (c, d, 20.3), (a, d, 20.3)], (0, 0, 1))

Plano(0, ALERO, (1, 0), (0, 1)).flat(blo, TOSTADO, box(BU1-.25, 19.1, BU1, 20.3))
Plano(BU1, 0, (0, 1), (1, 0)).flat(blo, TOSTADO, box(BD1-.25, 19.19, BD1, 20.3))

if __name__ == '__main__':
    scene.build('Santuario Nacional del Corazón de María, convent wing and west block', limit=110000, far_limit=4000)
