# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Torres altas detrás de la Avenida Balboa: P.H. Costanera, The Palace,
Marina Park Tower, Dynasty Residences, Bella Vista Park, Blue Park, Prestige y Torre Cerromar.

Mapped: footprints, shaft outlines and storey tags come from OpenStreetMap.
Measured: storey pitch, bay positions, roof steps and total heights were read by projecting
open Mapillary captures onto the mapped shaft corners. The error is about 3 percent, and
5 percent for Marina Park Tower, Dynasty Residences, Bella Vista Park and Prestige.
Ground floors, podium fronts and crowns follow close captures where one shows them.
Estimated: recess depths and lobby interiors. Faces and roofs that no capture shows stay plain,
with the wall and window rhythm of the nearest seen face. Planters and walls that stand more
than 2.5 m from a tower are left out.
Signs are left out.
"""
from math import atan2, cos, dist, pi, sin
from pathlib import Path
import sys

from shapely import Point, Polygon, box, constrained_delaunay_triangles, get_parts
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, polygons, shift
from street_fronts import Front, shade

scene = Scene(__file__, 1604)
rng = scene.rng
BLANCO, LOSA = ('Concrete', 'e7e8e6'), ('Concrete', 'f0f0ec')
VIDRIO, HUECO = ('Glass', '3c4d55'), ('Glass', '23292c')
MARCO, ALUMINIO, ACERO = ('Metal', 'd9dcda'), ('Metal', '8d9294'), ('Metal', '43474a')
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
        self.podio = orden(self.ring, .8)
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


def calado(f, color, u0, u1, y0, y1, holes):
    """Wall with openings that get their own inner faces."""
    rows = sorted({y0, y1, *[y for h in holes for y in h[2:4] if y0 < y < y1]})
    for lo, hi in zip(rows, rows[1:]):
        u = u0
        for a, b in sorted(h[:2] for h in holes if h[2] <= lo+1e-6 and h[3] >= hi-1e-6)+[(u1, u1)]:
            if a-u > .004:
                f.quad(color, u, a, lo, hi)
            u = max(u, b)


def junta(f, color, u0, u1, y, h=.035, d=0, part=None):
    f.quad(color, u0, u1, y-h/2, y+h/2, d+.03, part or f.near)


def raya(f, color, u, y0, y1, w=.035, d=0, part=None):
    f.quad(color, u-w/2, u+w/2, y0, y1, d+.03, part or f.near)


def pila(rows, u0, u1, color=None, vidrio=VIDRIO, marco=MARCO, cols=2, reveal=.22, trav=(), tela=.3, tonos=None):
    """Window stack: rows of (sill, head) between two u."""
    return dict(rows=rows, u=(u0, u1), color=color, vidrio=vidrio, marco=marco, cols=cols, reveal=reveal, trav=trav, tela=tela, tonos=tonos)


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
                    f.quad(p['marco'], u, u+.05, a, b, e+.09, t.near)
                banda(t.near, f, p['color'] or color, h[0]-.06, h[1]+.06, a-.07, a, d, d+.07, False, False)
                if p['tonos'] and rng.random() < .6:
                    f.quad(('Glass', rng.choice(p['tonos'])), h[0], h[1], a, b, e+.05, t.near)
                elif rng.random() < p['tela']:
                    # Curtain drawn over part of the opening.
                    u, w = h[0]+.06, (h[1]-h[0]-.12)*rng.choice((.35, .5, 1))
                    u += rng.choice((0, h[1]-h[0]-.12-w))
                    f.quad(('Concrete', rng.choice(('b9b2a3', 'a79f92', '8f8b84'))), u, u+w, a+.05, b-.05, e+.05, t.near)
                for y in (a, *[a+(b-a)*k for k in p['trav']], b-.05):
                    f.quad(p['marco'], h[0], h[1], y, y+.05, e+.1, t.near)


def pisos(first, pitch, n, sill, head):
    return [(first+pitch*i+sill, first+pitch*i+head) for i in range(n)]


def reflejos(t, f, tonos, u0, u1, y0, y1, du, dy, d, parte=.25):
    """Panes of a curtain wall that read lighter or darker than the rest."""
    n, m = max(1, round((u1-u0)/du)), max(1, round((y1-y0)/dy))
    for i in range(n):
        for j in range(m):
            if rng.random() < parte:
                f.quad(('Glass', rng.choice(tonos)), u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n, y0+(y1-y0)*j/m, y0+(y1-y0)*(j+1)/m, d+.05, t.near)


def ventana(t, f, u0, u1, y0, y1, d, glass=VIDRIO, frame=MARCO, cols=2, rows=1, part=None):
    """Framed pane in front of a wall, for openings that sit in a recess."""
    f.quad(glass, u0, u1, y0, y1, d+.05, part or t.mid)
    for i in range(cols+1):
        u = min(u1-.05, max(u0, u0+(u1-u0)*i/cols-.025))
        f.quad(frame, u, u+.05, y0, y1, d+.09, t.near)
    for j in range(rows+1):
        y = min(y1-.05, max(y0, y0+(y1-y0)*j/rows-.025))
        f.quad(frame, u0, u1, y, y+.05, d+.1, t.near)


def pasaje(t, f, color, a, b, hi, back, d=0, fondo=HUECO):
    """Deep ground-floor opening. Its inner side walls stay clear of the podium's outer walls."""
    dentro = Polygon(t.podio).buffer(-.3)
    def libre(u, k):
        for i in range(60):
            if all(dentro.covers(Point(f.at(u+k*i, 0, e)[:2])) for e in (back, d-.4)):
                return u+k*i
        raise ValueError((t.ref, u))
    p, q = libre(a, .05), libre(b, -.05)
    f.quad(fondo, p, q, t.base, hi, back)
    f.recess(color, p, q, t.base, hi, back, d)
    for u, v in ((a, p), (q, b)):
        if v-u > .01:
            f.quad(color, u, v, t.base, hi, d)


def costado(part, f, color, u, y0, y1, d0, d1):
    """Wall at right angles to a front, between two depths."""
    part.face(color, f.at(u, y0, d0), f.at(u, y0, d1), f.at(u, y1, d1), f.at(u, y1, d0))


def reticula(t, f, color, u0, u1, y0, y1, du, dy, d, w=.06, part=None):
    """Mullion grid in front of a curtain wall."""
    n, m = max(1, round((u1-u0)/du)), max(1, round((y1-y0)/dy))
    for i in range(n+1):
        u = min(u1-w, max(u0, u0+(u1-u0)*i/n-w/2))
        f.quad(color, u, u+w, y0, y1, d+.09, part or t.near)
    for j in range(m+1):
        y = min(y1-w, max(y0, y0+(y1-y0)*j/m-w/2))
        f.quad(color, u0, u1, y, y+w, d+.1, part or t.near)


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


def hoja(part, c, yaw, lean, s, tone):
    a, k = (cos(yaw)*s/2, sin(yaw)*s/2), s/2
    up = (-sin(yaw)*sin(lean)*k, cos(yaw)*sin(lean)*k, cos(lean)*k)
    part.face(('Foliage', tone, 'leaf'), *[(c[0]+i*a[0]+j*up[0], c[1]+i*a[1]+j*up[1], c[2]+j*up[2]) for i, j in
                                           ((1, -1), (-1, -1), (-1, 1), (1, 1))], uv=[(s, 0), (0, 0), (0, s), (s, s)])


def orden(points, limpia=0):
    """Plan ring, left to right as seen from outside. limpia drops vertices that hardly bend it."""
    return [tuple(p) for p in orient(Polygon(points).simplify(limpia), -1).exterior.coords[:-1]]


def cuerpo(t, color, ring, y0, y1, caras=None, techo=AZOTEA, parte=None, pretil=.9):
    """Block with plain walls, except the edges that have a drawing function."""
    for i, f in enumerate(t.contorno(ring, parte)):
        if caras and i in caras:
            caras[i](f)
        else:
            f.quad(color, 0, f.width, y0, y1, 0, parte)
    t.tapa(parte or t.core, techo, ring, y1)
    if pretil:
        t.pretil(t.mid, color, ring, y1, y1+pretil)


def franja(ring, p, q, u0, u1, d0=-90, d1=90):
    """Part of a plan ring between two distances along p to q, and d0 to d1 to its left."""
    a = axis(p, q)
    cut = affine_transform(box(u0, d0, u1, d1), (a[0], -a[1], a[1], a[0], *p))
    return orden(max(polygons(Polygon(ring).intersection(cut)), key=lambda g: g.area).simplify(.01).exterior.coords)


def verja(t, f, u0, u1, y, d, tipo='vidrio', alto=1, lados=0, tono=None):
    """Railing along a balcony edge. lados: depth of its returns."""
    if tipo == 'barra':
        baranda(t, f, tono or ALUMINIO, u0, u1, y, alto, d-.03, .5)
    elif tipo == 'macizo':
        banda(t.mid, f, tono or LOSA, u0, u1, y, y+alto, d-.12, d)
        f.quad(tono or LOSA, u0, u1, y, y+alto, d-.12, t.mid)
    else:
        f.quad(tono or ('Glass', '8aa9a8'), u0, u1, y+.06, y+alto-.05, d-.03, t.mid)
        banda(t.near, f, ALUMINIO, u0, u1, y+alto-.05, y+alto, d-.07, d-.01, False, False)
    if lados and tipo != 'macizo':
        for u, k in ((u0+.02, 1), (u1-.02, -1)):
            quad = [f.at(u, y+.06, d-.03-lados), f.at(u, y+.06, d-.03), f.at(u, y+alto, d-.03), f.at(u, y+alto, d-.03-lados)]
            t.near.face(tono or ('Glass', '8aa9a8') if tipo == 'vidrio' else ALUMINIO, *(quad if k > 0 else reversed(quad)))


def balcones(t, f, color, u0, u1, ys, out, tipo='vidrio', h=.2, alto=1, tono=None, moldura=False):
    """One projecting slab and railing per storey."""
    for y in ys:
        banda(t.mid, f, color, u0, u1, y-h, y, 0, out)
        if moldura:
            banda(t.near, f, color, u0-.12, u1+.12, y-.08, y+.04, out-.1, out+.14)
        verja(t, f, u0, u1, y, out, tipo, alto, out-.03, tono)


def jardinera(t, f, u0, u1, y, out, tono, h=.42, aire_=False):
    """Shallow window ledge with a low railing, used to hide condensers."""
    banda(t.mid, f, tono, u0, u1, y, y+h, 0, out)
    if aire_:
        banda(t.near, f, ('Metal', 'd3d4cf'), u0+.25, u0+1.05, y+h, y+h+.5, .08, out-.1)


def punto(t, f, u, ys, w=.35, h=.35, color=HUECO, d=.05):
    for y in ys:
        f.quad(color, u-w/2, u+w/2, y, y+h, d, t.mid)


def liso(t, f, color, y0, y1, filas, centros, w=1.6, vidrio=VIDRIO):
    """Unseen or poorly seen wall: plain stacks in the rhythm of the next face."""
    muro(t, f, color, 0, f.width, y0, y1, [pila(filas, u-w/2, u+w/2, color, vidrio, MARCO, 2, tela=0) for u in centros])


def seto(t, points, y0, y1, tono='55772f', hojas=0):
    """Clipped hedge: a green block with loose leaf cards over its top."""
    t.prisma(t.mid, ('Concrete', tono), points, y0, y1, False)
    for _ in range(hojas):
        i = rng.randrange(len(points))
        (a, b), (c, d), (e, g), v, w = points[i], points[i-1], points[i-2], rng.random(), rng.random()
        if v+w > 1:
            v, w = 1-v, 1-w
        hoja(t.near, (b_(a, c, e, v, w), b_(b, d, g, v, w), t.floor+y1+.02), rng.uniform(0, pi), rng.uniform(-.9, .9), rng.uniform(.3, .5), rng.choice(('4b7a33', '3c6629', '6c9440')))


def b_(a, b, c, v, w):
    return a+(b-a)*v+(c-a)*w


def costanera(ref='w1237090400'):
    t = Torre(ref, 'P.H. Costanera')
    # The captures show the west wall running on to the north corner of the podium, 7 m past the mapped shaft.
    c = [(-909.6, -759.2), (-912.9, -774.4), (-914.5, -774), (-917.3, -786.8), (-915.6, -787.2), (-916.5, -791.3),
         (-917.6, -791.1), (-918.5, -795.4), (-928.2, -793.3), (-930.1, -801.7), (-941.9, -799.2), (-932.2, -754.4)]
    base, P, n, color = 33.6, 3.19, 46, BLANCO
    techo = base+P*n
    sur = t.frente(c[11], c[0])
    quilla = [sur.at(11, 0, 2.2)[:2], sur.at(12.5, 0, 2.2)[:2]]
    torre = orden(c+quilla)
    nw, sw = c[10], c[11]
    # Podium: a glass box whose lower edge rises to the street corner, a dark slot, and the tower coming down behind it.
    podio = orden(t.ring, .8)
    hielo, canto = ('Glass', '9cc0c6'), ('Concrete', 'd9c6b8')
    k = next(i for i, p in enumerate(podio) if dist(p, (-926, -727)) < 1.5)
    n_ = len(podio)
    yo, ye, yw = 13.5, 11, 6.8
    def vitrina(f, perfil):
        """Pale glass box with a lighter strip at every slab. perfil: (u, y) of its lower edge."""
        a, b = perfil[0][0], perfil[-1][0]
        def suelo(u):
            for (p, r), (q, s) in zip(perfil, perfil[1:]):
                if u <= q+1e-6:
                    return r+(s-r)*(u-p)/(q-p)
            return perfil[-1][1]
        for (p, r), (q, s) in zip(perfil, perfil[1:]):
            f.shape(hielo, [(q, s), (p, r), (p, base), (q, base)])
            f.shape(canto, [(q, s), (p, r), (p, r+.45), (q, s+.45)], .05, t.mid)
        ys = [base-2.87*i for i in range(1, 10)]
        m = round((b-a)/1.5)
        for y in ys:
            u0, u1 = a, b
            # Where the lower edge climbs, the strip stops at it.
            libres = [a+(b-a)*i/60 for i in range(61) if suelo(a+(b-a)*i/60) < y-.5]
            if not libres:
                continue
            u0, u1 = min(libres), max(libres)
            f.quad(('Glass', 'c3dadb'), u0, u1, y-.05, y+.55, .03, t.mid)
            junta(f, ('Metal', '7f9ba0'), u0, u1, y+.6, .05, .03)
        for i in range(m+1):
            u = min(b-.04, max(a+.04, a+(b-a)*i/m))
            raya(f, ('Metal', '86a5a9'), u, suelo(u)+.45, base, .04, .035)
    def frente(f):
        w = f.width
        vitrina(f, [(0, yo), (w, ye)])
        # Strips of dark slots, each one divided by the glass ribs, and a row of clear panes under the lowest.
        for i in range(1, 7):
            y = base-2.87*i-.7
            f.quad(HUECO, w*.34, w*.78, y, y+.5, .06, t.mid)
            for j in range(1, 12):
                raya(f, hielo, w*(.34+.44*j/12), y, y+.5, .2, .06)
        for j in range(6):
            f.quad(('Glass', 'd3e4e4'), 9.6+1.15*j, 10.3+1.15*j, base-2.87*6-2, base-2.87*6-1.1, .07, t.mid)
        oe, es = t.frente(podio[k-1], podio[k]), t.frente(podio[(k+1) % n_], podio[(k+2) % n_])
        q, a, b = oe.width-8, f.at(0, yo), f.at(w, ye)
        d = oe.at(q, yw)
        fondo, cerca = f.at(9, yw, -12), f.at(w, yw+.4, -9)
        sofito = ('Concrete', 'b9b0a3')
        for tri in ((a, b, cerca), (a, cerca, fondo), (a, fondo, d)):
            t.core.face(sofito, *tri)
        t.tapa(t.core, sofito, orden([d[:2], oe.at(oe.width-26, 0)[:2], oe.at(oe.width-26, 0, -10)[:2], fondo[:2]]), yw, True)
        # Lobby wall at the back of the open base.
        g = t.frente(oe.at(oe.width-9, 0, -3.5)[:2], f.at(w, 0, -9)[:2])
        g.quad(('Concrete', '77736c'), 0, g.width, t.base, yw+2.5)
        g.quad(('Glass', '2c3234'), 1, g.width-1, t.base+.4, 5, .03, t.mid)
        for i in range(round(g.width/1.6)):
            raya(g, ('Metal', '6b6f70'), 1.05+1.6*i, t.base+.4, 5, .07, .05)
        junta(g, ('Metal', '6b6f70'), 1, g.width-1, 2.9, .07, .05)
        for u0, u1, y in ((6.8, 5, 12), (7.9, 13, 11.2)):
            t.core.post(('Concrete', '8b8f90'), f.at(u0, 0, -3)[:2], f.at(u1, 0, -3)[:2], t.floor+t.base, t.floor+y, .7, .7, 16)
        # Terraced hedge on the corner, inside a low dark wall, and a paved strip along it.
        muro_ = orden([oe.at(oe.width-11, 0, .6)[:2], oe.at(oe.width+1.9, 0, 1.6)[:2], f.at(1.6, 0, 2)[:2], f.at(15, 0, .9)[:2], f.at(14, 0, -3.6)[:2], oe.at(oe.width-11, 0, -2)[:2]])
        t.prisma(t.mid, ('Concrete', '5b5d5c'), muro_, t.base, .45, False)
        seto(t, orden(Polygon(muro_).buffer(-.3, join_style='mitre').exterior.coords), .4, .75, '6d8f35', 90)
        seto(t, orden(Polygon(muro_).buffer(-1.5, join_style='mitre').exterior.coords), .7, 1.15, '55772f', 60)
    def oeste_(f):
        """Podium side under the tower. North is at u = 0."""
        w, s = f.width, 46
        azul = ('Glass', '7f9fb4')
        f.wall(color, 0, w-24, t.base, base, [(.8, s-5.2, 9.6, base-.4), (s+.1, s+1.3, 9.6, base-.3), (s+1.5, w-24.1, 9.6, base-.3), (.5, w-24, t.base, 3.6)], 0, .25)
        f.quad(azul, .8, s-5.2, 9.6, base-.4, -.25)
        f.quad(azul, s+.1, s+1.3, 9.6, base-.3, -.25)
        reflejos(t, f, ('9fb9c4', '8eb0bd', '5f7f92'), .8, s-5.2, 9.6, base-.4, 1.6, P, -.25, .4)
        reticula(t, f, MARCO, .8, s-5.2, 9.6, base-.4, 1.6, P, -.25, .07)
        # Dark slot with white slabs between the tower and the glass box.
        a, b = s+1.5, w-24.1
        f.quad(HUECO, a, b, 9.6, base-.3, -2.4)
        f.recess(('Concrete', 'b9bbb9'), a, b, 9.6, base-.3, -2.4, -.25)
        for i in range(1, 8):
            banda(t.mid, f, LOSA, a, b, 9.6+P*i-.35, 9.6+P*i, -2.4, 0, False)
        # Grey louvred wall at the north end, over the open ground floor.
        f.quad(('Concrete', 'a9adad'), .1, 29, 3.7, 9.3, .03, t.mid)
        for i in range(58):
            raya(f, ('Metal', '7d8283'), .4+.5*i, 3.8, 9.2, .12, .05)
        f.quad(('Concrete', '77797a'), .5, w-24, t.base, 3.6, -5)
        f.recess(('Concrete', 'b9b9b4'), .5, w-24, t.base, 3.6, -5, -.25)
        g = t.frente(f.at(w-24, 0, -3.5)[:2], f.at(w-9, 0, -3.5)[:2])
        g.quad(('Concrete', '77736c'), 0, g.width, t.base, yw)
        for u0, u1 in ((.6, 6.6), (7.4, g.width-.5)):
            ventana(t, g, u0, u1, .1, 4.2, 0, ('Glass', '36424a'), cols=5, rows=2)
        for i in range(12):
            u = 3+5.2*i
            t.core.post(color, f.at(u, 0, -.7)[:2], f.at(u, 0, -.7)[:2], t.floor+t.base, t.floor+(3.7 if u < w-24 else yw+.05), .24, .24, 10)
        vitrina(f, [(w-24, yw), (w-8, yw), (w, yo)])
        t.core.face(hielo, f.at(w-24, yw, 0), f.at(w-24, yw, -1.5), f.at(w-24, base, -1.5), f.at(w-24, base, 0))
    gris = ('Concrete', 'd3d6d5')
    def este_(f, v=True):
        """Short return of the glass, then a pale wall with one dark open storey near the top."""
        a = min(4.6, f.width) if v else 0
        if v:
            vitrina(f, [(0, ye), (a, ye-.2)])
        if a < f.width-.1:
            b = min(f.width, a+15)
            f.wall(gris, a, f.width, t.base, base, [(a+.3, b-.3, base-4.3, base-1.7)], 0, .2)
            f.quad(HUECO, a+.3, b-.3, base-4.3, base-1.7, -3)
            f.recess(('Concrete', '8f9393'), a+.3, b-.3, base-4.3, base-1.7, -3, -.2)
            for i in range(1, 9):
                junta(f, ('Concrete', 'bfc2c1'), a+.1, f.width-.1, i*3.2, .05, part=t.mid)
        # Flat dark beam over the terrace.
        if f.width > 9:
            banda(t.core, f, ('Metal', '55595a'), 0, 13, base+2.7, base+3.2, -2.6, -.3)
            for u in (.4, 6.5, 12.4):
                banda(t.mid, f, ('Metal', '55595a'), u, u+.25, base, base+2.7, -1.4, -1.15, True, False, False)
    caras = {k: frente, (k-1) % n_: oeste_, (k+1) % n_: este_}
    if dist(podio[(k+1) % n_], podio[(k+2) % n_]) < 9:
        caras[(k+2) % n_] = lambda f: este_(f, False)
    cuerpo(t, color, podio, t.base, base, caras, pretil=1)
    tonos = ('9dbab5', '86a6a3', '56686c', '3a474c', 'a9c2bd')
    def ys(m, a=0): return [base+P*i for i in range(a, m)]
    def col(u0, u1, m, alta=True, cols=2, a=0, **k):
        return pila(pisos(base+P*a, P, m-a, .2 if alta else 1.1, 2.88), u0, u1, color, cols=cols, trav=(.5,) if alta else (), tonos=tonos, **k)
    # Steps of the roof, as distances from the north corner of the west wall.
    tramos = [(-9, 7.3, 136.2), (7.3, 11.6, 142.4), (11.6, 14.2, 148.5), (14.2, 16.2, 153.6), (16.2, 28.3, 165.4), (28.3, 38.1, techo), (38.1, 50, techo)]
    L = len(tramos)-1
    def oeste(f, a, b, top):
        g = t.frente(nw, sw)
        if a < 0:
            muro(t, g, color, 0, b, base, top, [col(1, 3.6, 32, cols=3), col(4.2, 7.1, 32, False, 4)])
        elif a == 7.3:
            muro(t, g, color, a, b, base, top, [pila(pisos(base, P, 34, .02, 2.95), 8.1, 11.5, color, HUECO, ('Metal', '5b6164'), 3, 1.7, tela=.15)])
            for y in ys(34):
                verja(t, g, 8.1, 11.5, y+.02, -.05)
        elif a == 11.6:
            muro(t, g, color, a, b, base, top, [col(12.5, 14.1, 36)])
        elif a == 14.2:
            muro(t, g, color, a, b, base, top, [col(14.3, 15.8, 37)])
        elif a == 16.2:
            alto = base+P*35
            muro(t, g, color, a, b, base, top, [col(16.5, 19, 37, False, 3), col(19.7, 22.9, 35, False, 4), col(23.2, 25.7, 35, False, 3), pila([(base, 162)], 26.3, 27.9, color, ('Glass', '262f33'), None, 1, .8)])
            for y in ys(35):
                # The balcony reaches out, and its neighbour carries a deep ledge for the condensers.
                banda(t.mid, g, LOSA, 19.6, 23, y-.2, y+.05, 0, .95)
                verja(t, g, 19.65, 22.95, y+.05, .92, lados=.85)
                jardinera(t, g, 23.15, 25.75, y+.35, .7, LOSA, .5, True)
            for y in ys(40):
                banda(t.mid, g, ('Metal', '5c6568'), 26.3, 27.9, y-.1, y+.1, -.8, -.6, False)
            for y in (150.9, 154.2, 157.5, 161):
                for u0, u1 in ((20.5, 23), (23.8, 26)):
                    ventana(t, g, u0, u1, y, y+1.5, 0, cols=3)
            for y0, y1 in ((alto+.6, alto+4), (163.4, 165.6)):
                banda(t.core, g, ('Concrete', 'c9cbc9'), 19.8, 28.3, y0, y1, 0, .6)
        elif a == 28.3:
            muro(t, g, color, a, b, base, top, [col(28.7, 30.7, n), col(31.4, 34.2, 30, False, 3), col(31.4, 34.2, n, a=30, cols=3), col(34.7, 37.6, n, cols=3)])
        else:
            m = 41
            g.quad(color, a, g.width, base, top)
            punto(t, g, 39.9, [y+1.35 for y in ys(m)], .5, .5)
            # Upper glazing reaches over the blank wall.
            g.quad(('Glass', '56686c'), 38.1, 40.7, base+P*m, top-.3, .04, t.mid)
            for y in ys(n, m):
                g.quad(color, 38.1, 40.7, y-.15, y+.3, .08, t.mid)
                for u in (38.9, 39.8, 40.65):
                    raya(g, MARCO, u, y+.3, y+P-.2, .06, .06)
    def sur_(f):
        izquierda = f.width > 6 and dist(f.at(0, 0)[:2], sw) < .1
        rows = pisos(base, P, n, .02, 2.9)
        if izquierda:
            muro(t, f, color, 0, f.width, base, techo, [col(.35, 3, n, cols=3), pila(pisos(base, P, n, .02, 2.5), 4.4, 5, color, HUECO, None, 1),
                 pila(rows, 6.2, f.width-.3, color, ('Glass', '4b595c'), MARCO, 4, .5, tela=.2)])
            balcones(t, f, LOSA, 5.9, f.width, ys(n, 1), 1.35)
            for y in ys(n):
                aire(t, f, 3.3, y+.1)
        elif f.width < 2:
            f.quad(('Glass', '262f33'), 0, f.width, base, techo+1.5, -.03)
            for y in ys(n):
                f.quad(('Glass', 'b9d3cb'), .3, f.width-.3, y+.9, y+1.9, .02, t.mid)
        else:
            w = f.width
            muro(t, f, color, 0, w, base, techo, [pila(rows, .3, 5, color, ('Glass', '4b595c'), MARCO, 4, .5, tela=.2), col(5.4, 8.3, n, cols=3)])
            balcones(t, f, LOSA, 0, w-1.6, ys(n, 1), 1.35)
            for y in ys(n):
                jardinera(t, f, w-1.5, w, y-.2, .5, LOSA, .9)
    # East walls: window stacks at their distance from the south end of each mapped wall.
    vistos = ((0, 1, ((9.2, 11.1), (11.9, 13.8))), (2, 3, ((5.5, 7), (10, 11.2), (11.7, 12.9))), (4, 5, ((1.2, 3),)), (6, 7, ((1.2, 3),)))
    def este(f, top):
        p, m = f.at(0, 0)[:2], int((top-base)/P)
        for i, j, us in vistos:
            a, b = c[i], c[j]
            off = dist(a, p)
            if abs(dist(a, p)+dist(p, b)-dist(a, b)) < .03 and off < dist(a, b)-.3:
                dentro = [(u0-off, u1-off) for u0, u1 in us if u0-off > .15 and u1-off < f.width-.1]
                muro(t, f, color, 0, f.width, base, top, [pila(pisos(base, P, m, 1, 2.75), *u, color, cols=2, tonos=tonos) for u in dentro])
                if i == 0 and off < 6 and f.width > 8.2-off:
                    for y in ys(m):
                        jardinera(t, f, 6-off, 8-off, y, .6, LOSA, .5, True)
                for s in (1.2, 4, 8.2):
                    if i == 2 and .4 < s-off < f.width-.4:
                        punto(t, f, s-off, [y+1.3 for y in ys(m)], .5, .6)
                return True
    def frio(a, b, top, vecino):
        """Cut between two steps: only the part above the lower neighbour shows."""
        return lambda f: f.quad(color, 0, f.width, vecino, top)
    def lado(f, top):
        if este(f, top):
            return
        if f.width > 5.5:
            liso(t, f, color, base, top, pisos(base, P, int((top-base)/P), 1, 2.6), (f.width*.5,), 1.8)
        else:
            f.quad(color, 0, f.width, base, top)
    for i, (a, b, top) in enumerate(tramos):
        ring = franja(torre, nw, sw, a, b)
        caras = {}
        g = t.frente(nw, sw)
        for k, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
            u = [(x-nw[0])*g.a[0]+(z-nw[1])*g.a[1] for x, z in (p, q)]
            d = [(x-nw[0])*g.n[0]+(z-nw[1])*g.n[1] for x, z in (p, q)]
            if max(map(abs, d)) < .12:
                caras[k] = lambda f, v=(a, b, top): oeste(f, *v)
            elif abs(u[0]-u[1]) < .05 and i and abs(u[0]-a) < .05:
                caras[k] = (lambda f, v=(a, b, top, tramos[i-1][2]): frio(*v)(f)) if tramos[i-1][2] < top else (lambda f: None)
            elif abs(u[0]-u[1]) < .05 and i < L and abs(u[0]-b) < .05:
                caras[k] = lambda f: None
            elif i == L and (dist(p, sw) < .1 or any(dist(x, y) < .1 for x in (p, q) for y in quilla)):
                caras[k] = sur_
            else:
                caras[k] = lambda f, top=top: lado(f, top)
        cuerpo(t, color, ring, base, top, caras, pretil=.9 if i < L-1 else 1.8)
        if i < 4:
            # Glass railing of the roof terraces along the street side.
            g.quad(('Glass', 'a8cdc4'), max(a, .1), b, top+.9, top+1.9, -.1, t.mid)
    # Blank wall behind the upper steps, windows beside it, and the open frame on top.
    alto = franja(torre, nw, sw, 17.2, 28.3, -60, -3.5)
    for f in t.contorno(alto):
        f.quad(color, 0, f.width, 150, 186.3)
    t.tapa(t.core, AZOTEA, alto, 186.3)
    t.pretil(t.mid, color, alto, 186.3, 186.6)
    g = t.frente(nw, sw)
    for y in (167.9, 171.2, 174.4, 177.6):
        for u0, u1 in ((23.8, 25.9), (26.4, 28.2)):
            ventana(t, g, u0, u1, y, y+2.2, -3.5, cols=3, rows=2)
    y0, y1 = techo+3.4, 190
    hojas = [(30.9, 32.4, 187, 189.3), (32.9, 36.4, 187, 189.3)]
    for d in (0, -6):
        g.wall(color, 30, 40.9, y0, y1, hojas, d, .3, part=t.core)
        h = t.frente(g.at(40.9, 0, d-.3)[:2], g.at(30, 0, d-.3)[:2])
        h.wall(color, 0, h.width, y0, y1, [(40.9-b, 40.9-a, *v) for a, b, *v in hojas], 0, .01, part=t.mid)
    for u in (30, 32.5, 40.6):
        t.prisma(t.mid, color, [g.at(u, 0, -.02)[:2], g.at(u+.3, 0, -.02)[:2], g.at(u+.3, 0, -6)[:2], g.at(u, 0, -6)[:2]], techo, y1-.02, False)


def palace(ref='w995758296'):
    t = Torre(ref, 'The Palace')
    c = [(-1081.2, -724.2), (-1083.3, -724.7), (-1082.7, -727.5), (-1099.1, -731.5), (-1099.9, -728.1), (-1107.5, -729.9),
         (-1111, -715.9), (-1113.1, -716.4), (-1116.3, -703.6), (-1088.1, -696.7)]
    # The captures show one almost flat west wall, so the small steps of the mapped outline are left out.
    c[5:9] = [(-1109.35, -730.3), c[8]]
    color, beis, azul = ('Concrete', 'e9e9e6'), ('Concrete', 'cfc6b6'), ('Glass', '4f8fa8')
    tonos = ('4f8fa8', '5b97a8', '45606c', '3a4c56')
    podio, y1, y2, y3, y4, t1, t2, t3, techo = orden(t.ring, .8), 18.6, 22, 64, 75.4, 141.5, 147.7, 144.6, 153
    norte = next(i for i, p in enumerate(podio) if dist(p, (-1075, -726)) < 1.2)
    def frente(f):
        w = f.width
        # Beige panels with five slits on both sides, white piers, six stacked terraces in the middle.
        paneles = [(0, 11), (w-13, w)]
        huecos = [(a+.3, b-.3, 5.9+2.45*i, 6.35+2.45*i) for a, b in paneles for i in range(5)]
        f.wall(color, 0, w, 5.2, y1, [(a, b, 5.2, y1) for a, b in paneles]+[(17.6, 25.4, 5.6, y1-.2)], part=t.core, reveal=.02)
        for a, b in paneles:
            f.wall(beis, a, b, 5.2, y1, [h for h in huecos if a <= h[0] < b], -.02, .8)
            for h in huecos:
                if a <= h[0] < b:
                    f.quad(HUECO, *h, -.82)
            for i in range(1, 6):
                junta(f, ('Concrete', 'b3aa9a'), a, b, 5.2+2.45*i-.2, .03, -.02)
        f.quad(HUECO, 17.6, 25.4, 5.6, y1-.2, -3)
        f.recess(color, 17.6, 25.4, 5.6, y1-.2, -3, -.01)
        for i in range(5):
            y = 5.8+2.6*i
            banda(t.mid, f, LOSA, 17.3, 25.7, y-.3, y, -3, .8)
            banda(t.near, f, LOSA, 17.15, 25.85, y-.12, y+.02, .6, .95)
            verja(t, f, 17.4, 25.6, y+.02, .75, lados=.7)
        # Ground floor: garage entries at both ends below a dark louvre band, lobby between beige columns under a black canopy.
        negro, marron = ('Metal', '2b2d2e'), ('Concrete', '5e4b40')
        for a, b, d in ((0, 11, -9), (11, 27.6, -4), (27.6, w, -9)):
            pasaje(t, f, ('Concrete', 'dcdbd6'), a, b, 5.18, d, -.04, HUECO if d < -4 else ('Concrete', '4a4744'))
            t.core.face(('Concrete', 'b9b3a8'), *[f.at(u, 5.2, e) for u, e in ((a, 0), (b, 0), (b, d), (a, d))])
        f.quad(('Concrete', 'dcdbd6'), .5, 6.4, t.base, 5.15, -6.5, t.mid)
        f.quad(HUECO, 2.6, 4, 3.1, 4, -6.48, t.near)
        f.quad(HUECO, 5.2, 5.9, 0, 2.1, -6.48, t.near)
        for u, k in ((9.8, 1.9), (17.1, 1.5), (27.7, 1), (w-.9, .87)):
            t.prisma(t.core, beis, [f.at(a, 0, d)[:2] for a, d in ((u, -.06), (u+k, -.06), (u+k, -1.1), (u, -1.1))], t.base, 5.19, False)
        f.quad(marron, 11.8, 13.6, .05, 3.6, -3.97, t.mid)
        ventana(t, f, 13.8, 16.8, .05, 3.3, -3.95, ('Glass', '2b2f30'), ('Metal', '6b6f70'), 4)
        ventana(t, f, 19, 26.8, .5, 3.3, -3.95, ('Glass', '2b2f30'), ('Metal', '6b6f70'), 7)
        junta(f, ('Metal', '6b6f70'), 13.8, 16.8, 2.3, .07, -3.85)
        for a, b in ((0, 11), (28, w)):
            f.quad(('Metal', '3a3d3e'), a, b, 3.3, 5.2, .03, t.mid)
            f.quad(('Metal', '3a3d3e'), b, a, 3.3, 5.2, .0, t.mid)
            for i in range(9):
                banda(t.near, f, ('Metal', '55595a'), a, b, 3.36+.2*i, 3.44+.2*i, .03, .1, False)
        # Canopy: flat top, underside rising to a thin front edge, open truss at each end.
        u0, u1 = 11.2, 27.6
        t.mid.face(negro, *[f.at(u, y, d) for u, y, d in ((u0, 5.35, 0), (u0, 5.35, 2.3), (u1, 5.35, 2.3), (u1, 5.35, 0))][::-1])
        t.mid.face(negro, *[f.at(u, y, d) for u, y, d in ((u0, 4, 0), (u0, 4.95, 2.3), (u1, 4.95, 2.3), (u1, 4, 0))])
        f.quad(negro, u0, u1, 4.95, 5.35, 2.3, t.mid)
        for u in (u0, u1):
            for a, b in (((3.4, .1), (5.2, 2.2)), ((3.4, .1), (5.2, .1)), ((3.4, .1), (4.6, 2.2)), ((4.6, 2.2), (5.2, 1.1))):
                t.near.tube(negro, [f.at(u, *a), f.at(u, *b)], .07, 4)
    cuerpo(t, color, podio, t.base, y1, {norte: frente}, pretil=1)
    # Recessed amenity storey, then a lower shaft of 14 storeys that stands 2.8 m further south than the upper one.
    bajo_ = c[:6]+[shift(p, axis(c[5], c[6]), 2.8) for p in c[6:]]
    dentro = orden(Polygon(bajo_).buffer(-1.2, join_style='mitre').exterior.coords)
    for f in t.contorno(dentro):
        f.quad(('Glass', '2f8a88'), 0, f.width, y1, y2)
        reticula(t, f, ('Metal', '9fc4c0'), 0, f.width, y1, y2-.2, 1.6, 9, 0)
    t.tapa(t.core, color, bajo_, y2, True)
    bajo, medio, arriba = pisos(y2, 3, 14, .1, 2.35), pisos(y3, 3.8, 3, .5, 3.45), pisos(y4, 3.48, 19, .4, 2.85)
    verdes = ('3f7f8c', '57a0a5', '2f5964', '4a9a94')
    osc = ('Metal', '55504c')
    def col(a, b, k=2, rows=arriba, **kw):
        return pila(rows, a, b, color, azul, cols=k, trav=(.45,), tonos=tonos, **kw)
    def oeste_bajo(f):
        """West side, lower shaft: glazed corner, blank wall, three window columns with ledges and small windows between."""
        w = f.width
        muro(t, f, color, 0, w, y2, y3, [pila(bajo, .1, 1.35, color, azul, cols=1, tonos=verdes, tela=0)]
             + [pila(bajo, a, b, color, ('Glass', '45555a'), cols=4, tonos=('4f8f8a', '3a4c56', '5f8d90')) for a, b in ((7.1, 11), (15.3, 19.1), (23.5, 27.6))])
        for s, h in bajo:
            for a, b in ((7, 11.1), (15.2, 19.2), (23.4, 27.7)):
                jardinera(t, f, a, b, s-.25, .6, osc, .55)
                baranda(t, f, osc, a+.05, b-.05, s+.3, .45, .56, .5)
            ventana(t, f, 11.8, 13.4, s+.75, h-.1, 0)
            f.quad(HUECO, 14.2, 14.6, s+1.1, s+1.7, .05, t.near)
            for u in (20.2, 22.4):
                f.quad(HUECO, u-.4, u+.4, s+1.2, s+1.65, .05, t.near)
            banda(t.near, f, LOSA, 11.7, 13.5, s+.62, s+.72, 0, .12, False)
    def oeste_alto(f):
        """West side, upper shaft: four then three glazed amenity storeys, two columns of loggias, a slot and a long window band."""
        w, yb = f.width, y3+13.2
        lo = pisos(yb, (t1-yb)/18, 18, .03, 2.9)
        muro(t, f, color, 0, 6.75, y3, t1, [pila(pisos(y3, 3.3, 4, .35, 3.05)[0:4]+lo[:13], .35, 6.2, color, ('Glass', '5b5650'), MARCO, 4, .9, tela=.1),
                                            pila(lo[13:], .35, 6.2, color, azul, MARCO, 4, .2, tonos=tonos, tela=0)])
        for i, (a, b) in enumerate(pisos(y3, 3.3, 4, .35, 3.05)):
            ventana(t, f, .4, 6.15, a, b, -.25, ('Glass', verdes[(i+1) % 4]), cols=6)
        lb = [(y4+3.48*i+.03, y4+3.48*i+2.85) for i in range(1, 17)]
        muro(t, f, color, 6.75, w, y3, t1, [pila(medio, 7.9, 26.7, color, azul, cols=13, tonos=verdes, tela=0)], huecos=[(7.1, 11.3, lb[0][0], lb[-1][1])]
             + [(12.8, 13.5, arriba[0][0], arriba[16][1]), (15.1, 22.7, arriba[0][0], arriba[16][1]), (23.2, 26.7, arriba[0][0], arriba[16][1])])
        for p in (pila(lb, 7.1, 11.3, color, ('Glass', '5b5650'), MARCO, 3, .9, tela=.1), col(12.8, 13.5, 1, arriba[:17]), col(15.1, 22.7, 6, arriba[:17]), col(23.2, 26.7, 3, arriba[:17])):
            g = (*p['u'], p['rows'][0][0], p['rows'][-1][1])
            f.quad(p['vidrio'], *g, -p['reveal'])
            f.recess(color, *g, -p['reveal'], 0)
            for (_, a), (b, _) in zip(p['rows'], p['rows'][1:]):
                banda(t.mid, f, color, g[0], g[1], a, b, -p['reveal'], 0, False)
            for a, b in p['rows']:
                for i in range(1, p['cols']):
                    raya(f, MARCO, g[0]+(g[1]-g[0])*i/p['cols'], a, b, .06, -p['reveal']+.06)
                if p['reveal'] < .5:
                    f.quad(('Glass', rng.choice(tonos)), g[0], g[1], a, b, -p['reveal']+.04, t.near)
                    junta(f, MARCO, g[0], g[1], a+1.1, .05, -p['reveal']+.07)
        ventana(t, f, 7.8, 10.9, y4+.5, y4+2.9, 0, cols=3)
        for y, _ in lo[:13]:
            verja(t, f, .35, 6.2, y, -.04, 'barra')
        for y, _ in lb:
            verja(t, f, 7.1, 11.3, y, -.04, 'barra')
        # The three long amenity storeys stand proud of the wall and turn the south corner.
        for y in (y3, y3+3.8, y3+7.6, y3+11.4):
            banda(t.mid, f, LOSA, 7.6, w+.45, y-.2, y+.15, 0, .5)
    def norte_bajo(f): norte_(f, [y2+3*i for i in range(14)], y2, y3)
    def norte_alto(f): norte_(f, [y3+3.8*i for i in range(3)]+[y4+3.48*i for i in range(18)], y3, t1)
    def norte_(f, ys, a, b):
        """North side: glass bands between running white slabs, with balconies over the western two thirds."""
        w = f.width
        filas = [(y+.1, y+2.55) for y in ys]
        muro(t, f, color, 0, w, a, b, [pila(filas, .3, w-.3, color, ('Glass', '55656b'), MARCO, 9, .4, tela=.15)])
        for y in ys:
            e = y+.03
            banda(t.mid, f, LOSA, .1, w-.1, e-.28, e, 0, 1.7)
            banda(t.near, f, LOSA, -.05, w+.05, e-.1, e+.05, 1.5, 1.85)
            for u in (.2, w/3, 2*w/3, w-.35):
                banda(t.mid, f, color, u, u+.16, e, e+2.72, 0, 1.5, True, False, False)
            verja(t, f, .1, w-.1, e+.05, 1.65, lados=1.6)
            # The west third is glazed in, with its side pane.
            f.quad(('Glass', rng.choice(('4f8fa8', '5b97a8', '3f7f8c'))), 2*w/3+.2, w-.35, e+.05, e+2.6, 1.5, t.mid)
            for u in (2*w/3+1.9, 2*w/3+3.6):
                raya(f, MARCO, u, e+1, e+2.6, .07, 1.5)
            t.mid.face(('Glass', '4f8fa8'), f.at(w-.17, e+.05, 1.5), f.at(w-.17, e+.05, 0), f.at(w-.17, e+2.6, 0), f.at(w-.17, e+2.6, 1.5))
    niveles = {y2: [y2+3*i for i in range(14)], y3: [y3+3.8*i for i in range(3)]+[y4+3.48*i for i in range(18)]}
    def retorno(a, b):
        """Side of the balcony block: one wide window per storey under the running slab."""
        def g(f):
            w = f.width
            muro(t, f, color, 0, w, a, b, [pila([(y+.4, y+2.55) for y in niveles[a]], .9, w-.3, color, azul, cols=3, tonos=tonos, tela=0)])
            for y in niveles[a]:
                banda(t.mid, f, LOSA, 0, w, y-.28, y+.02, 0, .3, False)
        return g
    def azules(a_, b_):
        def g(f):
            w = f.width
            r = 1.35 if w > 4 else .8
            for y in niveles[a_]:
                # Bay window with glass sides on a white sill.
                a, b = w/2-r, w/2+r
                banda(t.mid, f, LOSA, a-.05, b+.05, y-.3, y+.35, 0, .7)
                f.quad(('Glass', rng.choice(('4f8fa8', '3f7f9c', '6ba6b6'))), a, b, y+.35, y+2.7, .62, t.mid)
                t.mid.face(azul, f.at(a, y+.35, .62), f.at(a, y+.35, 0), f.at(a, y+2.7, 0), f.at(a, y+2.7, .62))
                t.mid.face(azul, f.at(b, y+.35, 0), f.at(b, y+.35, .62), f.at(b, y+2.7, .62), f.at(b, y+2.7, 0))
                raya(f, MARCO, w/2, y+.35, y+2.7, .07, .62)
                for v in (1.1, 2.66):
                    junta(f, MARCO, a, b, y+v, .07, .625)
            f.quad(color, 0, w, a_, b_)
        return g
    def rincon_(f):
        """North end of the western block: pairs of loggias beside the corner pier."""
        w, yb = f.width, y3+13.2
        lo = pisos(yb, (t1-yb)/18, 18, .03, 2.9)
        cols = ((.8, w/2-.25), (w/2+.25, w-.7))
        muro(t, f, color, 0, w, y3, t1, [pila(pisos(y3, 3.3, 4, .35, 3.05)+lo, a, b, color, ('Glass', '5b5650'), MARCO, 2, .9, tela=.1) for a, b in cols])
        for y, _ in lo:
            for a, b in cols:
                verja(t, f, a, b, y, -.04, 'barra')
    def este_bajo(f):
        """East side below the neighbour's roof line: no photo, plain stacks in the rhythm of the storeys above."""
        liso(t, f, color, y2, y3, bajo, (6.4, 11.8, 16.6, 25), 2.2, azul)
    def este_alto(f):
        """East side: window columns, and at the north corner a glazed bay below a larger box that hangs further out."""
        w = f.width
        muro(t, f, color, 0, w, y3, t1, [pila(medio+arriba, a, b, color, azul, cols=k, trav=(.45,), tonos=tonos) for a, b, k in ((1.5, 3.3, 2), (5.1, 7.7, 3), (8.4, 9.5, 1), (11, 12.5, 2), (13.8, 19.4, 6))])
        b0, b1 = y4+3.48*6.4, 121.6
        banda(t.core, f, color, 22, w+.1, b0-.4, b1, 0, .3)
        banda(t.mid, f, LOSA, 21.9, w+.2, b0-.45, b0-.05, 0, .45)
        f.quad(('Glass', '7f9ea3'), 22.3, 27.2, b0+.2, b1-.1, .33, t.mid)
        for i in range(8):
            junta(f, LOSA, 22.3, 27.2, b0+.1+3.48*i, .4, .37, t.mid)
            if i < 7:
                for j in range(4):
                    f.quad(('Glass', rng.choice(('7db7bd', '5b97a8', '45606c', '9cc4c6'))), 22.4+1.2*j, 23.5+1.2*j, b0+.55+3.48*i, b0+3.1+3.48*i, .39, t.near)
                raya(f, MARCO, 24.75, b0+.5+3.48*i, b0+3.2+3.48*i, .1, .41)
    def sur_(a, b, filas):
        def g(f):
            muro(t, f, color, 0, f.width, a, b, [col(14.6, 16.6, 2, filas), col(19, 20.6, 2, filas)])
            for y, h in filas:
                banda(t.near, f, ('Metal', 'd3d4cf'), 16.9, 17.7, y-.1, y+.45, 0, .45)
                banda(t.near, f, ('Metal', 'd3d4cf'), 20.9, 21.7, y-.1, y+.45, 0, .45)
            if a == y3:
                punto(t, f, 9.5, [y+.6 for y, _ in medio[1:]+arriba[17:]], .7, 1)
                # Glazed amenity storeys turn the corner; the corner bay above them stands out by .6 m.
                for y in (y3, y3+3.8, y3+7.6, y3+11.4):
                    banda(t.mid, f, LOSA, -.5, 3, y-.2, y+.15, 0, .5)
                f.quad(azul, 0, 2.6, y3+.15, y3+11.2, .06, t.mid)
                banda(t.core, f, color, .02, 9.6, 126.4, 136.2, 0, .6)
        return g
    for anillo, a, b, caras in ((bajo_, y2, y3, {5: oeste_bajo, 2: norte_bajo, 4: azules(y2, y3), 0: azules(y2, y3), 1: retorno(y2, y3), 3: retorno(y2, y3), 7: este_bajo, 6: sur_(y2, y3, bajo)}),
                                (c, y3, t1, {5: oeste_alto, 2: norte_alto, 4: rincon_, 0: azules(y3, t1), 1: retorno(y3, t1), 3: retorno(y3, t1), 7: este_alto, 6: sur_(y3, t1, medio+arriba)})):
        ring = orden(anillo)
        donde = {k: next(i for i, p in enumerate(ring) if dist(p, anillo[k]) < .01) for k in caras}
        cuerpo(t, color, ring, a, b, {donde[k]: g for k, g in caras.items()}, pretil=.3)
    # Crown, in three heights: glass box over the north-east, white box over the south-west corner, roof block.
    este = t.frente(c[7], c[0])
    alto = franja(c, c[7], c[0], 11, 90, -14, 90)
    cuerpo(t, color, alto, t1, t3, pretil=.6)
    norte_f = t.frente(c[2], c[3])
    banda(t.core, norte_f, ('Glass', '3a5064'), .1, 11.8, t1-3, t3+.3, 0, 1.85)
    for i in range(7):
        raya(norte_f, MARCO, .1+11.7*i/6.02, t1-3, t3+.3, .09, 1.87)
    junta(norte_f, MARCO, .1, 11.8, t1+.2, .1, 1.87)
    for u0, u1, k in ((13.8, 19.4, 6), (11, 12.5, 2)):
        ventana(t, este, u0, u1, t1+.9, t1+2.5, .02, azul, cols=k)
    # Box at the north-east corner: four storeys with a white frame, on a slab that reaches out.
    f, pie = este, 122
    cubo = [f.at(u, 0, d)[:2] for u, d in ((21.7, -3), (21.7, .6), (31.1, .6), (31.1, -3))]
    t.prisma(t.core, color, cubo, pie, t3+.6)
    t.prisma(t.mid, LOSA, [f.at(u, 0, d)[:2] for u, d in ((21.5, -.5), (21.5, 2.1), (31.5, 2.1), (31.5, -2))], pie-.4, pie)
    for i in range(4):
        y = pie+2+4.6*i
        for j in range(4):
            a = 22.6+1.35*j
            f.quad(('Glass', rng.choice(('4fa3b5', '3f8fa8', '7cc0c6', '5b97a8'))), a, a+1.3, y, y+3.6, .63, t.mid)
            raya(f, MARCO, a, y, y+3.6, .08, .66)
        junta(f, LOSA, 22.5, 28.1, y-.5, .4, .67, t.mid)
    f.quad(('Glass', '2f4250'), 28.9, 30.9, pie+6, t3-.3, .63, t.mid)
    g = t.frente(cubo[2], cubo[3])
    g.quad(('Glass', '3a5064'), .05, 2.7, t1-3, t3+.3, .03, t.mid)
    for i in range(5):
        g.quad(('Glass', '55656b'), .3, 2.7, pie+.5+3.3*i, pie+2.7+3.3*i, .03, t.mid)
    # South-west box: two window storeys under a tall blank parapet.
    f = t.frente(c[5], c[6])
    caja = [f.at(u, 0, d)[:2] for u, d in ((7.2, -10), (7.2, .3), (f.width+.6, .3), (f.width+.6, -10))]
    cara = next(i for i, g in enumerate(t.contorno(orden(caja))) if abs(g.width-(f.width-6.6)) < .01 and dist(g.at(0, 0, 0)[:2], caja[1]) < .1)
    def frontal(g):
        filas = [(136.9, 139.6), (140.5, 143.1)]
        muro(t, g, color, 0, g.width, 136.2, t2, [pila(filas, a, b, color, azul, cols=k, tonos=('5f7f86', '7a8f90', '4f8fa8')) for a, b, k in ((.8, 4.8, 3), (5.4, 12, 5), (12.6, g.width-.8, 6))])
        banda(t.mid, g, LOSA, .3, 5, 136.1, 136.4, 0, 1.2)
    cuerpo(t, color, orden(caja), 136.2, t2, {cara: frontal}, pretil=0)
    t.tapa(t.core, color, caja, 136.2, True)
    bloque = [(-1099, -727.6), (-1091, -725.6), (-1092.9, -717.8), (-1100.9, -719.8)]
    cuerpo(t, color, orden(bloque), t1, techo, pretil=.5)


def curva(t, f, color, line, y, h=.2, vidrio=('Glass', '7fb2bb'), alto=1):
    """Slab and glass railing along a curved outline."""
    t.mid.face(color, *[f.at(u, y-h, d) for u, d in line])
    t.mid.face(color, *[f.at(u, y, d) for u, d in reversed(line)])
    for (a, b), (c, d) in zip(line, line[1:]):
        t.mid.face(color, f.at(c, y-h, d), f.at(a, y-h, b), f.at(a, y, b), f.at(c, y, d))
        b, d = max(0, b-.06), max(0, d-.06)
        t.mid.face(vidrio, f.at(c, y, d), f.at(a, y, b), f.at(a, y+alto, b), f.at(c, y+alto, d))
        t.near.face(ALUMINIO, f.at(a, y+alto, b), f.at(a, y+alto, max(0, b-.06)), f.at(c, y+alto, max(0, d-.06)), f.at(c, y+alto, d))


def marina(ref='w146826463'):
    t = Torre(ref, 'Marina Park Tower')
    a = [(-1045.2, -556), (-1044.7, -560.9), (-1055.9, -563.6), (-1057.5, -559.2), (-1059.8, -542.5), (-1051.4, -540.4)]
    ala = [(-1055.9, -563.6), (-1044.7, -560.9), (-1043.3, -572.6), (-1051.6, -574.7)]
    color, azul = ('Concrete', 'ebe9e2'), ('Glass', '4d7f95')
    tonos = ('4d87a3', '5a96ae', '437890', '3f5a68')
    y0, P, n, y1, y2 = 20, 3.1, 27, 103.9, 82
    podio = orden(t.ring, .8)
    def col(u0, u1, k, rows, **kw): return pila(rows, u0, u1, color, azul, cols=k, trav=(.35,), tonos=tonos, tela=.02, **kw)
    filas = pisos(y0, P, n, .35, 2.75)
    # Podium: blank white walls with pour joints, framed openings at the top of the west wall and parking decks with
    # solid parapets that stand out at both street corners. Garage entries pass below the decks.
    def ciego(f):
        w = f.width
        oeste_ = dist(f.at(w, 0)[:2], (-1065, -544)) < 1.5
        este_ = dist(f.at(0, 0)[:2], (-1046, -539)) < 1.5
        calle = f.n[1] > .5
        if not (oeste_ or este_ or calle):
            f.quad(color, 0, w, t.base, y0)
            for i in range(1, 7):
                junta(f, ('Concrete', 'c4c1b8'), .1, w-.1, 3.05*i, .05, part=t.mid)
            return
        zonas = [(0, 7), (w-4.2, w)] if calle else [(w-2.7, w)] if oeste_ else [(0, 9)]
        cubiertas = [(a, b, 6.05+3.05*i, 7.4+3.05*i) for i in range(5) for a, b in zonas]
        # The corner decks and the entrance below the west ones are open on both streets, with no corner post.
        bajos = [(0, 4.6, t.base, 4.55)] if calle else [(w-2.7, w, t.base, 4.55)] if oeste_ else []
        huecos = [(a, b, t.base, 4.45) for a, b in ((10.2, w-5.2), (w-4, w-.9))] if calle else []
        banda_ = [(a, a+3.6, 17.5, 19.1) for a in (1.2+4.4*i for i in range(9)) if a+3.6 < w-3] if oeste_ else []
        calado(f, color, 0, w, t.base, y0, cubiertas+bajos+huecos+banda_)
        for h in banda_:
            f.quad(HUECO, *h, -2.2)
            f.recess(('Concrete', '8a8883'), h[0]+.03, h[1]-.03, h[2]+.02, h[3]-.02, -2.2, 0)
        if calle:
            techo_, piso = ('Concrete', '77756f'), ('Concrete', '66645f')
            for a, b, e, lado in ((0, 7, -2.68, 7), (w-4.2, w, -8.98, w-4.2)):
                for i in range(5):
                    lo, hi = 6.05+3.05*i, 7.4+3.05*i
                    f.quad(HUECO, a, b, lo, hi, e)
                    costado(t.core, f, HUECO, lado, lo, hi, 0, e)
                    for y, tono in ((lo, piso), (hi, techo_)):
                        t.core.face(tono, *[f.at(u, y, d) for u, d in ((a, 0), (b, 0), (b, e), (a, e))])
            # Entrance: open corner, then a deep drive behind the west wall.
            pared = ('Concrete', 'd9d7d0')
            f.quad(HUECO, .3, 4.6, t.base, 4.55, -9)
            f.quad(pared, 0, .3, t.base, 4.55, -2.7)
            costado(t.core, f, pared, .3, t.base, 4.55, -2.7, -9)
            costado(t.core, f, pared, 4.6, t.base, 4.55, 0, -9)
            for y in (t.base+.02, 4.55):
                t.core.face(pared, *[f.at(u, y, d) for u, d in ((0, 0), (4.6, 0), (4.6, -9), (.3, -9), (.3, -2.7), (0, -2.7))])
            f.quad(('Concrete', '6d6a62'), .8, 4.2, t.base, 2.7, -8.95, t.mid)
            for e in (-1.6, -5):
                banda(t.near, f, ('Concrete', 'f6f4ea'), 1.6, 3, 4.43, 4.5, e-.1, e+.1, True, True, False)
        for a, b, y, _ in cubiertas:
            # The parapets of both streets meet in a mitred corner.
            o, i, j = .15 if oeste_ else .9, (.15 if calle else .9)*(a == 0), .9*(b == w)
            t.mid.face(color, *[f.at(u, v, o) for u, v in ((b+j, y-1.5), (a-i, y-1.5), (a-i, y), (b+j, y))])
            for v, r in ((y-1.5, 0), (y, 1)):
                q = [f.at(b, v, 0), f.at(a, v, 0), f.at(a-i, v, o), f.at(b+j, v, o)]
                t.mid.face(color, *(q if not r else reversed(q)))
            for u, k in ((a, i), (b, j)):
                if not k:
                    q = [f.at(u, y-1.5, 0), f.at(u, y-1.5, o), f.at(u, y, o), f.at(u, y, 0)]
                    t.mid.face(color, *(q if u == b else reversed(q)))
            junta(f, ('Concrete', 'c4c1b8'), a-i+.1, b+j-.1, y-.75, .04, o)
        for a, b, y, h in huecos:
            f.quad(('Concrete', '55564f'), a, b, y, h, -3.5)
            f.recess(('Concrete', 'd9d7d0'), a, b, y, h, -3.5, 0)
        for i in range(1, 6):
            for a, b in ([(7.1, w-4.3)] if calle else [(.1, w-2.8)] if oeste_ else [(9.1, w-.1)]):
                junta(f, ('Concrete', 'c4c1b8'), a, b, 1.95+3.05*i, .05, part=t.mid)
        if calle:
            banda(t.near, f, ('Concrete', 'dcd9d0'), 5.3, 6, 1, 2.2, 0, .05)
    cuerpo(t, color, podio, t.base, y0, {i: ciego for i in range(len(podio))}, pretil=.9)
    def finas(f, u0, u1, top, punta=0):
        """Thin slab edges. Towards the south corner they taper to a point on the blank wall."""
        for i in range(n+1):
            y = y0+P*i
            if y > top:
                break
            banda(t.mid, f, LOSA, u0+punta, u1, y-.14, y+.04, 0, .4, False)
            if punta:
                v = u0+punta
                for h, r in ((y+.04, 1), (y-.14, 0)):
                    q = [f.at(v, h, 0), f.at(u0+.45, h, .012), f.at(v, h, .4)]
                    t.mid.face(LOSA, *(reversed(q) if r else q))
                t.mid.face(LOSA, f.at(v, y-.14, .4), f.at(u0+.45, y-.14, .012), f.at(u0+.45, y+.04, .012), f.at(v, y+.04, .4))
    def este(f):
        w = f.width
        muro(t, f, color, 0, w, y0, y1-.2, [col(1.7, 4.05, 4, filas), col(4.25, 6.8, 4, filas), col(8.2, 12.6, 6, filas),
             pila(pisos(y0, P, n, .08, 2.8), 13.2, w-.1, color, ('Glass', '4c555a'), MARCO, 2, 1.6, tela=.1)])
        finas(f, 0, w, y1, 1.7)
        for i in range(n):
            y = y0+P*i
            curva(t, f, LOSA, [(12.9, 0), (13.3, .7), (15, 1.25), (w+.6, 1.35), (w+1.3, .8), (w+1.3, 0)], y+.02, .16, ('Glass', 'c3d0cf'), .95)
        # Sloping top storey behind blue glass.
        f.shape(color, [(0, y1-.2), (0, 108.6), (w, 105.2), (w, y1-.2)])
        f.shape(azul, [(1.2, y1+.2), (1.2, 107.2), (12.8, 105), (12.8, y1+.2)], .02, t.mid)
        for i in range(10):
            u = 1.2+i*1.27
            f.quad(MARCO, u, u+.07, y1+.2, 107.2-(u-1.2)*.19, .05, t.near)
    def punta(f):
        muro(t, f, color, 0, f.width, y0, y1-.2, [pila(pisos(y0, P, n, 1, 1.9), u, u+.6, color, VIDRIO, None, 1) for u in (3.1, 4.6)])
        f.quad(color, 0, f.width, y1-.2, 108.6)
    def oeste(f):
        w = f.width
        muro(t, f, color, 0, w, y0, y1-.2, [col(.35, 2.2, 2, filas), col(2.5, 5.4, 3, filas), col(6, 9.5, 4, filas), pila(pisos(y0, P, n, 1, 2.3), 10.1, 11.2, color, azul), col(11.7, 15, 4, filas)])
        f.shape(color, [(0, y1-.2), (0, 105.2), (w, 108.6), (w, y1-.2)])
        finas(f, 0, w-1.8, y1)
        for s, _ in filas:
            jardinera(t, f, .25, 2.3, s-.3, .55, LOSA, .26, True)
            jardinera(t, f, 2.4, 5.5, s-.3, .55, LOSA, .26, True)
    def redonda(f):
        """Rounded north-west corner with a thin slab edge at every floor."""
        line = [f.at(f.width*i/8, 0, sin(pi*i/8)) for i in range(9)]
        for p, q in zip(line, line[1:]):
            g = t.frente(p[:2], q[:2])
            g.quad(color, 0, g.width, y0, 105.2)
            for i in range(1, n+1):
                banda(t.mid, g, LOSA, 0, g.width, y0+P*i-.14, y0+P*i+.04, 0, .18, False)
        t.tapa(t.core, AZOTEA, [p[:2] for p in line], 105.2)
    def norte(f):
        w = f.width
        f.quad(color, 0, w, y2, 105.2)
        punto(t, f, w*.45, [y2+2+P*i for i in range(6)], 1.1, 1.1)
        for i in range(1, 7):
            junta(f, ('Concrete', 'bdbab2'), .1, w-.1, y2+P*i, .05, part=t.mid)
    def rincon(f):
        muro(t, f, color, 0, f.width, y0, 105.2, [pila(pisos(y0, P, n, .08, 2.8), .1, f.width-.15, color, ('Glass', '4c555a'), MARCO, 3, 1.2, tela=.1)])
        for y in range(n):
            banda(t.mid, f, LOSA, 0, f.width, y0+P*y-.14, y0+P*y+.02, 0, 1)
    cuerpo(t, color, a, y0, 105.2, {0: rincon, 1: norte, 2: redonda, 3: oeste, 4: punta, 5: este}, pretil=0)
    # Wing: bowed window front towards the east, blank north end with paired vents.
    f = t.frente(ala[1], ala[2])
    w = f.width
    arco = [f.at(w*i/6, 0, 1.7*sin(pi*(.12+.76*i/6))-.62)[:2] for i in range(7)]
    ala_ = [ala[0], ala[1], *arco, ala[2], ala[3]]
    alto = pisos(y0, P, 20, .35, 2.75)
    def ventanas(g):
        muro(t, g, color, 0, g.width, y0, y2, [col(.12, g.width-.12, 2, alto)])
        for y in [y0+P*i for i in range(1, 21)]:
            banda(t.mid, g, LOSA, 0, g.width, y-.14, y+.04, 0, .4, False)
    def remate(g):
        g.quad(color, 0, g.width, y0, y2)
        for k in (-.45, .45):
            punto(t, g, g.width*.5+k, [y0+P*i+1.6 for i in range(20)], .32, .32)
        for i in range(1, 20):
            junta(g, ('Concrete', 'c4c1b8'), .1, g.width-.1, y0+P*i, .04)
    caras = {i: ventanas for i in range(2, 8)}
    caras[9] = remate
    caras[10] = lambda g: liso(t, g, color, y0, y2, alto, (g.width*.35, g.width*.7), 2.2, azul)
    cuerpo(t, color, ala_, y0, y2, caras, pretil=1)
    # Stepped roof blocks over the north end.
    for d0, d1, u0, u1, top in ((3, 9.5, 1.8, 8.2, 108.4), (4, 8.2, 2.6, 6.6, 117)):
        g = t.frente(a[1], a[2])
        ring = orden([g.at(u, 0, -d)[:2] for u, d in ((u0, .6), (u1, .6), (u1, d1), (u0, d1))])
        cuerpo(t, color, ring, 102, top, pretil=.3)
        punto(t, t.frente(*[g.at(u, 0, -.6)[:2] for u in (u0, u1)]), (u1-u0)/2, [top-2.2], .9, .9)


def dynasty(ref='w1361498445'):
    t = Torre(ref, 'Dynasty Residences')
    c = [(-1136.7, -522.6), (-1140.5, -523.6), (-1139, -529.5), (-1135.3, -528.6), (-1132.4, -540.2), (-1158.6, -546.7),
         (-1161.4, -535.6), (-1157.7, -534.7), (-1159.2, -529), (-1162.8, -529.9), (-1165.4, -519.3), (-1139.2, -512.8)]
    color, crema, oxido = ('Concrete', 'ece5d5'), ('Concrete', 'e1d5b9'), ('Metal', '7d5240')
    azul, tonos = ('Glass', '3b8aa8'), ('3b8aa8', '4f9fb5', '2f7690', '35606f')
    y0, P, n = 27.5, 3.12, 27
    y1 = y0+P*n
    alto, corto = pisos(y0, P, n, .35, 2.7), pisos(y0, P, n, .9, 2.45)
    ys = [y0+P*i for i in range(n)]
    def col(u0, u1, k=2, rows=corto, **kw): return pila(rows, u0, u1, color, VIDRIO, cols=k, tonos=('39464c', '2c3539', '6d8288'), **kw)
    def antepechos(f, u0, u1, tono=oxido, out=.65, ys=ys):
        for y in ys:
            banda(t.mid, f, color, u0-.15, u1+.15, y+.05, y+.25, 0, out)
            banda(t.near, f, tono, u0-.15, u1+.15, y+.9, y+.96, out-.06, out, True, False)
            f.quad(tono, u0-.15, u1+.15, y+.25, y+.5, out-.02, t.mid)
    top, bandas = 21.6, [6.2+3.1*i for i in range(5)]
    vidrio_ = ('Glass', '3e7f86')
    def banda_vidrio(f, a, b, y, cola=True):
        f.quad(vidrio_, a, b, y, y+2.05, .1, t.mid)
        m = max(1, round((b-a)/1.15))
        for k in range(m):
            if rng.random() < .5:
                f.quad(('Glass', rng.choice(('4f9fb5', '2f6a74', '5f9a94', '2b4f55'))), a+(b-a)*k/m, a+(b-a)*(k+1)/m, y, y+2.05, .13, t.near)
            raya(f, ALUMINIO, a+(b-a)*k/m, y, y+2.05, .06, .15)
        junta(f, ALUMINIO, a, b, y+1.55, .05, .15)
        # Brown slats close the gap between the glass and the slab above it.
        for k in range(3):
            banda(t.near, f, ('Concrete', '7d6f66'), a, b, y+2.1+.16*k, y+2.18+.16*k, .02, .12, False)
    def vuelta(f):
        """West side of the street podium: the glazed corner turns in, then a white pier and a plain wall."""
        f.quad(color, 0, f.width, 4.1, top)
        f.quad(color, 2.6, f.width, t.base, 4.1)
        for y in bandas:
            banda_vidrio(f, .05, 1.6, y)
            banda(t.mid, f, LOSA, 0, 1.6, y-.55, y, 0, .8)
        banda(t.mid, f, LOSA, 0, 1.6, top-.4, top, 0, .8)
        verja(t, f, 0, 1.6, top, .7)
        banda(t.core, f, color, 1.6, 2.5, t.base, top+.9, 0, .9)
    def norte(f):
        """Street front of the podium, from east to west: stone box over the garage passage, slats, green wall over the lobby
        and its pergola, pale stone box and glazed corner."""
        w = f.width
        muro_, piedra, ocre = ('Concrete', 'dedad0'), ('Concrete', 'cfc4af'), ('Concrete', 'b98a4a')
        f.wall(color, 0, w, 4.1, top, [(13.5, w, 4.1, 5.5)], 0, .05)
        for a, b, h in ((0, 13.5, 4.1), (13.5, w, 5.5)):
            t.core.face(color, *[f.at(u, h, d) for u, d in ((a, 0), (b, 0), (b, -4), (a, -4))])
        for a, b, d, tono in ((7.5, 13.5, -1.2, muro_), (13.5, 33.9, -4, ('Concrete', '6f675c'))):
            f.quad(tono, a, b, t.base, 4.1 if b < 14 else 5.5, d)
        f.recess(muro_, 13.5, w-.35, t.base, 5.48, -4, -.05)
        f.quad(muro_, w-.35, w, t.base, 5.48, -.05)
        pasaje(t, f, muro_, .5, 7.5, 4.08, -9, -1.1)
        pasaje(t, f, muro_, 33.9, w, 5.48, -9, -4)
        # White walls with a planted niche, then the glass of the lobby behind round-edged columns.
        f.quad(('Concrete', 'b4aea2'), 8.6, 12.6, .9, 3.4, -1.18, t.mid)
        banda(t.mid, f, muro_, 8.4, 12.8, .3, .95, -1.2, -.7)
        for _ in range(26):
            hoja(t.near, f.at(rng.uniform(8.7, 12.5), 1.15, -.9), rng.uniform(0, pi), rng.uniform(-.3, .3), rng.uniform(.5, .8), rng.choice(('3f6128', '4d7232')))
        ventana(t, f, 13.6, 30.9, t.base+.1, 5.3, -3.9, ('Glass', '2c2f2e'), cols=7)
        for _ in range(16):
            u, y = rng.uniform(14, 30), rng.uniform(4.1, 4.9)
            f.quad(('Concrete', 'fbf3dc'), u, u+.55, y, y+.05, -3.79, t.near)
        # Pale wall with a dark screen between the lobby and the garage passage.
        f.quad(muro_, 30.9, 33.9, t.base, 5.45, -3.9, t.mid)
        f.quad(HUECO, 31.2, 32.6, 1.5, 2.9, -3.86, t.near)
        for u, k, d in ((0, .9, -.1), (17.2, 1, -.5), (23.2, 1, -.5), (27.7, 1.4, -.5), (32.9, 1, -2.2)):
            t.prisma(t.core, piedra, [f.at(a, 0, e)[:2] for a, e in ((u, d), (u+k, d), (u+k, d-1), (u, d-1))], t.base, 4.1 if u < 13 else 5.5, False)
        # Stone box in large slabs with a bevelled lower edge.
        banda(t.core, f, ocre, .3, 10.8, 4.1, 14.5, 0, 1.6)
        for i in range(1, 9):
            junta(f, ('Concrete', 'a0763c'), .3, 10.8, 4.1+1.16*i, .025, 1.6)
            for j in range(5):
                raya(f, ('Concrete', 'a0763c'), 1+2.1*j+(1 if i % 2 else 0), 4.1+1.16*(i-1), 4.1+1.16*i, .025, 1.6)
        for y in (15.1, 18.2):
            f.quad(('Metal', '34383b'), .5, 10.8, y, y+2.2, .25, t.mid)
            for j in range(7):
                raya(f, ALUMINIO, .6+1.68*j, y, y+2.2, .06, .28)
            banda(t.mid, f, LOSA, .3, 11, y+2.3, y+2.85, 0, 1)
        verja(t, f, .3, 16.7, top, .2, 'barra')
        f.quad(('Concrete', '3f2f28'), 10.8, 16.7, 5.6, top, .06, t.mid)
        for i in range(53):
            banda(t.near, f, ('Concrete', '5b4539'), 10.8, 16.7, 5.7+.3*i, 5.84+.3*i, .06, .14, False, False)
        # Green wall: dark and light patches of leaves.
        f.quad(('Foliage', '2f4a26'), 16.7, 29.3, 5.5, top, .08, t.mid)
        for a, b, y, h, tono in ((16.9, 19.3, 5.6, 21.3, '3f5c29'), (26, 29.2, 5.6, 8.6, '456128'), (23.4, 26.6, 16, 21.3, '3b5727'), (20, 22.4, 10, 16, '3a5828')):
            f.quad(('Foliage', tono), a, b, y, h, .11, t.mid)
        for _ in range(400):
            u, y = rng.uniform(16.9, 29.1), rng.uniform(5.7, top-.2)
            if not (u > 26.5 and 8.5 < y < 15.3):
                hoja(t.near, f.at(u, y, .17), atan2(f.a[1], f.a[0]), rng.uniform(-.3, .3), rng.uniform(.5, .9), rng.choice(('3f6128', '34552a', '5d8034', '2b4722')))
        # Pergola over the lobby: white frame that steps out towards the east, cross beams and blue glass.
        for a, b, d in ((16.2, 19.4, 2.45), (19.4, 28, 2.1)):
            banda(t.mid, f, LOSA, a, b, 4.7, 5.25, d-.4, d)
            f.quad(LOSA, b, a, 4.7, 5.25, d-.4, t.mid)
            for y, r_ in ((5.1, 0), (4.95, 1)):
                q = [f.at(u, y, e) for u, e in ((a, 0), (b, 0), (b, d-.4), (a, d-.4))]
                t.mid.face(('Glass', '3f7488'), *(q if r_ else reversed(q)))
            m = round((b-a)/1.6)
            for i in range(m+1):
                u = a+(b-a-.25)*i/m
                banda(t.mid, f, LOSA, u, u+.25, 4.72, 5.2, .02, d-.4)
        banda(t.mid, f, LOSA, 16.2, 28, 5.25, 5.55, 0, .3)
        # Pale stone box and the glazed corner.
        banda(t.core, f, ('Concrete', 'ddd5c4'), 26.8, 33.7, 8.85, 15, 0, 1.35)
        for i in range(1, 5):
            junta(f, ('Concrete', 'c2b8a4'), 26.8, 33.7, 8.85+1.23*i, .025, 1.35)
            for j in range(4):
                raya(f, ('Concrete', 'c2b8a4'), 27.6+1.9*j+(.9 if i % 2 else 0), 8.85+1.23*(i-1), 8.85+1.23*i, .025, 1.35)
        for i, y in enumerate(bandas):
            a = 29.35
            banda_vidrio(f, a, w-.06, y)
            banda(t.mid, f, LOSA, 33.8 if i else 32, w+.8, y-.55, y-.02, 0, .9)
            if not i:
                junta(f, ('Glass', '4f9fb5'), a, 32, y-.3, .25, .12, t.mid)
        verja(t, f, 30, w-.1, top, .8)
        banda(t.mid, f, LOSA, 30, w+.8, top-.4, top, 0, .9)
    # The street half of the podium is a storey group higher than the half behind the shaft.
    eje = t.frente(c[10], c[11])
    podio = orden(t.ring, .8)
    calle, fondo = [franja(podio, c[10], c[11], -60, 60, *d) for d in ((-60, -9), (-9, 60))]
    k = next(i for i, p in enumerate(calle) if dist(p, (-1126, -541)) < 1.6)
    cuerpo(t, color, calle, t.base, top, {k: norte, (k+1) % len(calle): vuelta}, pretil=.9)
    cuerpo(t, color, fondo, t.base, 13.6, pretil=.9)
    base = orden(c)
    y2 = y0-3*P
    cuerpo(t, color, base, 13.6, y0, {i: lambda f, h=h: f.quad(color, 0, f.width, 13.6, h) for a, h in ((10, y2), (4, y0-2*P)) for i, p in enumerate(base) if dist(p, c[a]) < .1}, pretil=0)
    def sur(f):
        alto, ys, abierto = pisos(y2, P, n+3, .35, 2.7), [y2+P*i for i in range(n+3)], pisos(y2, P, n+3, .03, 2.85)
        w = f.width
        muro(t, f, color, 0, w, y2, y1, [pila(alto, 1, 4.9, ('Concrete', '9cb4b4'), azul, cols=3, trav=(.6,), tonos=tonos), pila(abierto, 5.2, 6.9, color, VIDRIO, None, 1, 1.1),
             col(8.5, 10.6, 2, alto), col(11.4, 14.2, 2, alto), pila(abierto, 15, 19.9, color, ('Glass', '59676c'), MARCO, 4, 1.1, tela=.2),
             pila(abierto, 21.2, 23.7, color, ('Glass', '59676c'), MARCO, 2, 1.1), pila(alto, 24, 26.3, ('Concrete', '9cb4b4'), azul, cols=2, trav=(.6,), tonos=tonos)])
        for u, a in ((.1, .8), (7.1, 1.1), (14.45, .45), (20.1, .9), (26.35, .5)):
            banda(t.core, f, color, u, u+a, y2, y1, 0, .45, True, True)
        balcones(t, f, LOSA, 14.9, 20, ys, .9, 'barra')
        balcones(t, f, LOSA, 21.1, 23.8, ys, .4, 'barra')
        balcones(t, f, LOSA, 5.1, 7, ys, .4, 'barra')
        for y in ys:
            # Ledge with a folded white screen for the condensers.
            banda(t.mid, f, LOSA, 8.3, 14.35, y-.12, y+.08, 0, .8)
            banda(t.near, f, LOSA, 10.7, 10.95, y+.08, y+2.1, .5, .8)
            banda(t.near, f, LOSA, 8.3, 10.95, y+2, y+2.15, .5, .8)
            aire(t, f, 8.6, y+.1, .05)
            aire(t, f, 12, y+.1, .05)
    def ala1(f):
        muro(t, f, color, 0, f.width, y0, y1, [col(2, 4.2), col(f.width-2.1, f.width-.5)])
        antepechos(f, 2, 4.2)
        antepechos(f, f.width-2.1, f.width-.5)
        f.quad(crema, 4.9, f.width-2.6, y0, y1-9, .02, t.mid)
        for u in (5.8, 7.6):
            punto(t, f, u, [y+1.5 for y in ys], .35, .35, d=.07)
    def ala2(f):
        muro(t, f, color, 0, f.width, y0, y1, [col(.4, 1.9), col(6.7, 8.9)])
        antepechos(f, .4, 1.9)
        antepechos(f, 6.7, 8.9)
        for u in (4.3, 5.6):
            punto(t, f, u, [y+1.5 for y in ys], .35, .35)
    def patio(f):
        w = f.width
        if w > 5:
            muro(t, f, color, 0, w, y0, y1-4.5, [col(.5, 1.9), pila(pisos(y0, P, n-2, .03, 2.8), 2.4, 3.8, color, HUECO, None, 1, 1), col(4.3, 5.6)])
            antepechos(f, 4.3, 5.6)
        else:
            muro(t, f, color, 0, w, y0, y1-4.5, [col(1.2, 2.4)])
    def este(f, y0=y0, n=n):
        corto, ys = pisos(y0, P, n, .9, 2.45), [y0+P*i for i in range(n)]
        muro(t, f, color, 0, f.width, y0, y1, [col(2, 3.8, rows=corto), col(f.width-4, f.width-2.2, rows=corto)])
        antepechos(f, 2, 3.8, ys=ys)
        antepechos(f, f.width-4, f.width-2.2, ys=ys)
        punto(t, f, f.width/2, [y+1.5 for y in ys], .35, .35)
    zb = y0-2*P
    def atras(f):
        """North side: a blue strip at both ends, white fins, ledged windows and terracotta spandrels.
        The captures show the lower storeys at both corners; the middle repeats the plain window."""
        w, y0, ys = f.width, zb, [zb+P*i for i in range(n+2)]
        corto = pisos(zb, P, n+2, .9, 2.45)
        def col(u0, u1, k=2): return pila(corto, u0, u1, color, VIDRIO, cols=k, tonos=('39464c', '2c3539', '6d8288'))
        pilas = [(3.4, 4.4), (5.6, 7.3), (7.6, 9.4), (w-9.4, w-7.6), (w-7.3, w-5.6), (w-4.4, w-3.4)]
        muro(t, f, color, 0, w, y0, y1, [pila([(y0, y1-1)], a, a+2, color, azul, None, 1) for a in (.9, w-2.9)]+[col(a, b) for a, b in pilas]+[col(a, a+1.3, 1) for a in (10.9, w-12.2)])
        for a in (.9, w-2.9):
            for u in (a-.25, a+2):
                banda(t.mid, f, ('Concrete', 'd9b590'), u, u+.25, y0, y1, 0, .12, True, False, False)
            reflejos(t, f, tonos, a, a+2, y0, y1-1, 2, P/2, -.21, .6)
            reticula(t, f, ('Metal', '59646a'), a, a+2, y0, y1-1, 2, P/2, -.2)
        for u, k, d in ((4.6, .7, 1), (9.9, .4, .5), (w-10.3, .4, .5), (w-5.3, .7, 1)):
            banda(t.core, f, color, u, u+k, y0, y1, 0, d)
        for y in ys:
            # Running ledges, and a deeper basket with a dark grille for the condensers.
            for a, b in ((3.15, 4.6), (5.3, 7.5), (w-7.5, w-5.3), (w-4.6, w-3.15)):
                banda(t.mid, f, color, a, b, y-.02, y+.18, 0, .5, False)
            for a in (7.5, w-9.5):
                banda(t.mid, f, color, a, a+2, y-.02, y+.2, 0, 1.05)
                f.quad(('Metal', '4a4240'), a, a+2, y+.2, y+.95, 1.02, t.mid)
                f.quad(('Metal', '4a4240'), a+2, a, y+.2, y+.95, 1, t.near)
                banda(t.near, f, color, a, a+2, y+.95, y+1.03, .96, 1.05)
            for a in (10.9, w-12.2):
                f.quad(('Concrete', 'c98a6a'), a, a+1.3, y-.62, y+.8, .02, t.mid)
    # The two wings stand higher than the block between them.
    norte_, sur_, medio = [c[3], c[4], c[5], c[6]], [c[11], c[0], c[9], c[10]], [c[2], c[7], c[8], c[1]]
    nada = lambda f: None
    def sobre(f): f.quad(color, 0, f.width, y1-4.5, y1)
    cuerpo(t, color, norte_, y0, y1, {0: este, 1: atras, 2: ala1, 3: sobre}, pretil=1.2)
    cuerpo(t, color, sur_, y0, y1, {3: sur, 2: ala2, 0: lambda f: este(f, y2, n+3), 1: sobre}, pretil=1.2)
    for p, q in ((c[6], c[7]), (c[8], c[9]), (c[0], c[1]), (c[2], c[3])):
        patio(t.frente(p, q))
    cuerpo(t, color, medio, y0, y1-4.5, {0: nada, 1: patio, 2: nada, 3: patio}, pretil=1)
    a = t.frente(c[5], c[6])
    cuerpo(t, color, orden([a.at(u, 0, d)[:2] for u, d in ((5.2, 0), (a.width, 0), (a.width, -6), (5.2, -6))]), y1, y1+2.6, pretil=.3)


def vistapark(ref='w146826464'):
    t = Torre(ref, 'Bella Vista Park')
    c = [(-1089, -559.8), (-1084.4, -558.7), (-1082.4, -567.8), (-1089.8, -569.5), (-1088.9, -573.2), (-1083.8, -572), (-1083.5, -573.2),
         (-1082.2, -572.8), (-1081.3, -576.5), (-1080.4, -576.2), (-1079.5, -580.1), (-1111.6, -587.7), (-1112.6, -583.9), (-1110.8, -583.5),
         (-1111.7, -579.8), (-1110.3, -579.4), (-1110.6, -578.3), (-1105.9, -577.2), (-1106.8, -573.5), (-1114.6, -575.4), (-1116.9, -566.5), (-1112.7, -565.5)]
    color, jade = ('Concrete', 'e0dace'), ('Concrete', '2cab9e')
    azul, tonos = ('Glass', '4a7d97'), ('4a7d97', '6f9fb5', '3b5566', '86a9b8')
    y0, P, n = 17, 3, 24
    y1 = y0+P*n
    ys = [y0+P*i for i in range(n)]
    alto, corto = pisos(y0, P, n, .3, 2.75), pisos(y0, P, n, .8, 2.4)
    def col(u0, u1, k=2, rows=corto, **kw): return pila(rows, u0, u1, color, azul, cols=k, trav=(.4,), tonos=tonos, **kw)
    podio = orden(t.ring, .8)
    sur = next(i for i, p in enumerate(podio) if dist(p, (-1090, -554)) < 1.3)
    este = next(i for i, p in enumerate(podio) if dist(p, (-1083, -552)) < 1.3)
    def lateral(f):
        """Blank beige wall with slits that follow the ramp inside."""
        f.quad(color, 0, f.width, t.base, y0)
        for k in range(4):
            for fila in range(3):
                u, y = 2.7+5.5*k, 15.6-.5*k-2.95*fila
                f.quad(HUECO, u, u+2.3, y, y+.5, .016, t.mid)
        f.quad(HUECO, 20.3, 22.3, 1.6, 2.7, .016, t.mid)
        for i in range(1, 6):
            junta(f, ('Concrete', 'bfb7a6'), .1, f.width-.1, 2.9*i+.4, .03)
    sw = next(i for i, p in enumerate(podio) if dist(p, (-1120.9, -560.9)) < 1.3)
    F = t.frente(podio[sw], podio[(sur+1) % len(podio)])
    hondo = next(i for i, p in enumerate(podio) if dist(p, (-1112.7, -565.5)) < 1.3)
    gris, blanco = ('Concrete', 'c3c1ba'), ('Concrete', 'e8e7e2')
    def esquina(izq):
        """End block: white wall with close pour joints and a set-back strip of jade louvre panels at the outer corner."""
        def g(f):
            w = f.width
            a, b = (.15, 2) if izq else (w-2, w-.15)
            f.wall(blanco, 0, w, t.base, y0, [(a, b, 2, y0-.3)], 0, .25)
            f.quad(('Glass', '1f4f4c'), a, b, 2, y0-.3, -.25)
            for i in range(5):
                y = 2+3.05*i
                banda(t.mid, f, blanco, a, b, y-.1, y+.12, -.25, -.02, False)
                for j in range(9):
                    if y+.5+.3*j < y0-.3:
                        banda(t.near, f, jade, a, b, y+.2+.3*j, y+.37+.3*j, -.22, -.08, False)
            for i in range(19):
                junta(f, gris, *((2.15, w-.1) if izq else (.1, w-2.15)), .85*(i+1), .03)
        return g
    def fondo(f):
        """Behind the drive: free-standing columns, a glazed lobby set back behind them and open passages at both ends.
        Above the terrace, two storeys of the tower front."""
        w, m, e = f.width, f.width/2, -1.3
        pared, metal = ('Concrete', 'd3d0c7'), ('Metal', 'c9cdca')
        f.quad(color, 0, w, 10.9, y0)
        for y in (t.base+.02, 5):
            t.core.face(pared, *[f.at(u, y, d) for u, d in ((0, 0), (w, 0), (w, e), (0, e))])
        f.quad(pared, 4.5, 20.6, t.base, 5, e)
        costado(t.core, f, pared, w, t.base, 5, e, 0)
        # West passage: it widens behind the end block, where a ramp climbs behind a white parapet.
        pasaje(t, f, pared, -5.4, 4.5, 5, -6.5, e, ('Concrete', 'a5a29a'))
        costado(t.core, f, pared, 0, t.base, 5, 0, e)
        f.shape(('Concrete', '35373a'), [(-5.3, .5), (4.45, 2.9), (4.45, t.base), (-5.3, t.base)], -5.15, t.mid)
        f.shape(blanco, [(-5.3, .5), (-5.3, 1.8), (4.45, 3.2), (4.45, 2.85)], -5.1, t.mid)
        pasaje(t, f, ('Concrete', '6b6a66'), 20.6, w, 5, -8, e)
        for a, b, y, n_ in ((5.05, 12.9, -.3, 7), (14.8, 18.8, .3, 4)):
            ventana(t, f, a, b, y, 4.97, e, ('Glass', '2c3033'), metal, n_)
            for h in (3, 3.65, 4.3):
                junta(f, metal, a, b, h, .05, e+.08)
        f.quad(HUECO, 18.8, 19.8, .1, 4.3, e+.05, t.mid)
        banda(t.core, f, pared, 12.9, 14.8, t.base, 4.98, e, e+.8, True, False, False)
        for i in range(2):
            banda(t.near, f, ('Concrete', 'a89c88'), 14.8, 18.9, t.base, .25-.15*i, e, e+.7+.35*i, True, False)
        for u in (3.4, 19.5):
            t.prisma(t.core, LOSA, [f.at(a, 0, d)[:2] for a, d in ((u, .1), (u+1, .1), (u+1, .9), (u, .9))], t.base, 5, False)
        for k in range(2):
            y = 11+3*k
            ventana(t, f, m-3.6, m-.25, y+.3, y+2.75, .02, azul, cols=3)
            ventana(t, f, m+.25, m+3.6, y+.3, y+2.75, .02, azul, cols=3)
            for a, b in ((5.5, m-3.9), (m+3.9, w-2)):
                ventana(t, f, a, b, y+.1, y+2.7, .02, ('Glass', '55707c'), cols=2)
        banda(t.core, f, color, m-.25, m+.25, 10.9, y0, 0, .5)
    def interior(f):
        """Inner side of the east block, seen under the drive: white wall with one framed window."""
        f.quad(blanco, 0, f.width, t.base, y0)
        if f.n[0] < 0:
            ventana(t, f, f.width-4.4, f.width-2, 1, 3, .02, ('Glass', '39434a'), cols=3)
    frentes = {este: lateral, sur: esquina(False), sw: esquina(True), hondo: fondo}
    for k in (sw+1, sur-1):
        frentes[k % len(podio)] = interior
    cuerpo(t, color, podio, t.base, y0, frentes, pretil=.9)
    # Two glazed storeys bridge the drive between the end blocks, with a terrace on top.
    caja = [F.at(u, 0, d)[:2] for u, d in ((6.95, -6.35), (6.95, -.6), (31.2, -.6), (31.2, -6.35))]
    g = t.frente(caja[1], caja[2])
    w = g.width
    t.tapa(t.core, LOSA, caja, 5, True)
    t.tapa(t.core, AZOTEA, caja, 10.9)
    g.wall(LOSA, 0, w, 5, 10.9, [(.05, w-.05, 5.3, 7.55), (.05, w-.05, 8.15, 10.4)], 0, .2)
    for a, b in ((5.3, 7.55), (8.15, 10.4)):
        g.quad(('Glass', '35414a'), .05, w-.05, a, b, -.2)
        n_ = 21
        for i in range(n_+1):
            u = 1.7+(w-3.4)*i/n_
            banda(t.mid, g, LOSA, u-.05, u+.05, a, b, -.18, 0, True, False, False)
            if i < n_ and i % 4 != 2:
                g.quad(('Glass', rng.choice(('4a5b66', '2f3a42', '5c7079', '6a6a58'))), u+.06, u+(w-3.4)/n_-.06, a+.05, b-.05, -.17, t.near)
        junta(g, LOSA, 1.7, w-1.7, a+.75, .05, -.15)
        for c0 in (.1, w-1.65):
            g.quad(('Glass', '1f4f4c'), c0, c0+1.55, a, b, -.17, t.mid)
            for j in range(7):
                banda(t.near, g, jade, c0, c0+1.55, a+.08+.31*j, a+.26+.31*j, -.15, 0, False)
    baranda(t, g, LOSA, .1, w-.1, 10.95, .95, -.1, .9)
    for h in (.3, .6):
        junta(g, LOSA, .1, w-.1, 10.95+h, .04, -.08)
    # Canopy: swept slab that rises towards the street. Its tip is cut 2.5 m before the building line.
    izq, der = [(9.2, -.7, 4.35), (11, .3, 4.5), (12.6, 1.5, 4.85), (13.7, 2.45, 5.25)], [(25, 2.3, 5.75), (26.4, 1.1, 5), (27.6, .1, 4.55), (29, -.7, 4.35)]
    for (a, b) in zip(izq, izq[1:]):
        (c0, c1) = [der[3-izq.index(q)] for q in (a, b)]
        t.mid.face(LOSA, *[F.at(u, y, d) for u, d, y in (a, b, c1, c0)][::-1])
        t.mid.face(LOSA, *[F.at(u, y+.4, d) for u, d, y in (a, b, c1, c0)])
    borde = izq+der
    for a, b in zip(borde, borde[1:]):
        t.mid.face(LOSA, F.at(a[0], a[2], a[1]), F.at(b[0], b[2], b[1]), F.at(b[0], b[2]+.4, b[1]), F.at(a[0], a[2]+.4, a[1]))
    def principal(f):
        """Street front: glass bank with a spine between sweeping balconies, which pass two jade panels or stop against them."""
        w, e = f.width, 12.9
        vano = pisos(y0, P, n, .03, 2.7)
        bronce = ('Glass', '55707c')
        muro(t, f, color, 0, w, y0, y1, [pila(vano, 2.6, 8.8, color, bronce, MARCO, 5, .9), pila(alto, 9.1, e-.2, color, azul, cols=4, trav=(.4, .75), tonos=tonos),
             pila(alto, e+.2, 16.1, color, azul, cols=3, trav=(.4, .75), tonos=tonos), pila(vano, 16.5, 23.6, color, bronce, MARCO, 5, .9), pila(vano, 26.4, w-.5, color, bronce, MARCO, 2, .9)])
        banda(t.core, f, color, e-.2, e+.2, y0, y1+1, 0, .5)
        izq = [(.1, 0), (.15, 1.4), (2.3, 1.9), (5.4, 1.75), (8.4, .95), (9.2, 0)]
        der = [(15.9, 0), (16.6, .95), (19.9, 1.75), (23.9, 2), (26, 1.9), (w-.5, 1.45), (w-.1, 0)]
        for i, y in enumerate(ys):
            # Jade panels: in front of the balconies on storeys 6 to 12 and on the last four, behind them in between.
            if 6 <= i < 13 or i >= 20:
                trazos = ([(2.35, 0)]+izq[2:], der[:3]+[(23.85, 2), (23.85, 0)], [(26.05, 0), (26.05, 1.9)]+der[-2:])
            else:
                trazos = (izq, der)
            for linea in trazos:
                curva(t, f, LOSA, linea, y-.03, .3)
            banda(t.mid, f, LOSA, 9.1, 16, y-.1, y+.08, 0, .35, False)
        for u in (.2, 23.9):
            for i, j in ((6, 13), (20, n)):
                banda(t.core, f, jade, u, u+2.1, y0+P*i-.3, y0+P*j-.2, 0, 2.05)
            f.quad(jade, u, u+2.1, y0+P*13, y0+P*20, .05, t.core)
        for u, v in ((2.3, 9), (16.2, 23.9)):
            banda(t.core, f, jade, u, v, y1-1.9, y1-.25, .05, 2)
        f.quad(azul, 9.1, 16.1, y1, y1+1.6, .25, t.mid)
        f.quad(azul, 16.1, 9.1, y1, y1+1.6, .2, t.mid)
        reticula(t, f, ('Metal', 'e6e8e6'), 9.1, 16.1, y1+.05, y1+1.6, 1, .8, .25)
    def ladera(f):
        """Stepped side walls: blank, with a narrow window strip."""
        w = f.width
        muro(t, f, color, 0, w, y0, y1, [col(w*.62-.5, w*.62+.5, 1, alto)] if w > 3 else [])
    def atras(f):
        w = f.width
        # Two wide glazed stacks with jade spandrels, and the kitchen balconies between them.
        verde = ('Glass', '5b9a8f')
        def banco(a, b): return pila(alto, a, b, verde, ('Glass', '557b80'), cols=3, tonos=('3f5a62', '5f9d95', '78aaa6', '35454d'), tela=.1)
        muro(t, f, color, 0, w, y0, y1, [banco(7.2, 12), pila(pisos(y0, P, n, .03, 2.8), 12.9, 17.4, color, ('Glass', '55707c'), MARCO, 2, .8), banco(w-10.8, w-6.7)])
        for y in ys:
            f.quad(('Concrete', 'a87464'), 9.5, 10.2, y-.2, y+.9, .03, t.near)
        punto(t, f, 5.5, [y+1 for y in ys], .8, .8)
        punto(t, f, w-5.6, [y+1 for y in ys], .8, .8)
        balcones(t, f, ('Concrete', 'c98a5a'), 12.8, 17.5, ys[1:], 1, h=.35)
        for y in ys:
            curva(t, f, LOSA, [(0, 0), (.1, .9), (1.1, .9), (1.9, 0)], y-.03)
    def ala1(f):
        muro(t, f, color, 0, f.width, y0, y1, [col(1.2, 2.3)] if f.width > 3 else [])
    def ala2(f):
        muro(t, f, color, 0, f.width, y0, y1, [col(2, 2.5, 1), col(6, 7.9, 3, alto)])
        punto(t, f, .8, [y+1 for y in ys], .3, 1.2)
    # c[0] lies on the straight street front.
    ring = orden(c[1:])
    en = {tuple(p): i for i, p in enumerate(ring)}
    caras = {en[c[21]]: principal, en[c[10]]: atras, en[c[19]]: ala2, en[c[13]]: ala1, en[c[11]]: ala1}
    for k in (1, 3, 8, 9, 5, 7):
        caras[en[c[k]]] = ladera
    cuerpo(t, color, ring, y0, y1, caras, pretil=1)
    # Crown: taller blocks over both wings.
    a, b = t.frente(c[19], c[20]), t.frente(c[11], c[12])
    cuerpo(t, color, orden([a.at(u, 0, d)[:2] for u, d in ((3.2, 0), (9.1, 0), (9.1, -9), (3.2, -9))]), y1, y1+2.9, pretil=.4)
    cuerpo(t, color, orden([b.at(u, 0, d)[:2] for u, d in ((.6, -.4), (3.4, -.4), (3.4, -8), (.6, -8))]), y1, y1+2.2, pretil=.4)


def bluepark(ref='w383662608'):
    t = Torre(ref, 'Blue Park')
    c = [(-1063.6, -691.9), (-1054.6, -689.7), (-1048.4, -714.8), (-1057.3, -717), (-1056.3, -721), (-1068.6, -724),
         (-1071.3, -713.1), (-1073.4, -713.5), (-1076.3, -701.7), (-1074.3, -701.2), (-1077, -690.3), (-1064.7, -687.3)]
    color, gris, pizarra = ('Concrete', 'e3e5e6'), ('Concrete', 'b3bbc4'), ('Concrete', '4a4a4d')
    azul, tonos = ('Glass', '3d78a8'), ('3d78a8', '5b9cc8', '2f4f6b', '7fb4d6')
    y0, y1, P, n = 18.6, 39.6, 5.9, 9
    y2 = y1+P*n
    podio = orden(t.ring, .8)
    k = next(i for i, p in enumerate(podio) if dist(p, (-1044, -718)) < 1.2)
    def norte(f):
        """Four open parking decks between two closed ends, over a dark slate ground floor."""
        w = f.width
        decks = [(8.8, 21.3, 6.2+3.1*i, 7.9+3.1*i) for i in range(4)]
        chicos = [(25.4, 27.6, 6.2+3.1*i, 8.1+3.1*i) for i in range(4)]
        f.wall(gris, 0, w, 5.2, y0, decks+chicos+[(7.1, 7.6, 5.8, 17.9)], 0, 1.2)
        for h in decks+chicos:
            f.quad(HUECO, *h, -1.2)
        f.quad(('Glass', '2b3a46'), 7.1, 7.6, 5.8, 17.9, -1.2)
        for u0, u1, y, _ in decks:
            banda(t.mid, f, LOSA, u0-.3, u1, y-.35, y, 0, .35)
            for u in (14.5, 20.8):
                banda(t.near, f, LOSA, u, u+.5, y+1.35, y+1.9, -1.2, .3)
        for i, (u0, u1, y, _) in enumerate(chicos):
            banda(t.mid, f, LOSA, u0-.2, u1+.2, y-.5, y, 0, .6)
            if i == 2:
                for j in range(12):
                    hoja(t.near, f.at(u0+.2+j*.18, y+.15, .35), rng.uniform(0, pi), rng.uniform(-.5, .5), .55, rng.choice(('4b7a33', '3c6629')))
        for a, b in ((4.4, 6.8), (22.3, 25)):
            banda(t.core, f, LOSA, a, b, 4.9, y0, 0, .7)
        for i in range(1, 4):
            for a, b in ((0, 4.3), (28, w)):
                junta(f, ('Concrete', '8e959c'), a+.05, b-.05, 5.2+3.3*i, .04)
        for u in (6.9, 14, 21, 25.5):
            banda(t.mid, f, LOSA, u, u+.9, 4.5, 5.2, -2.5, .3)
        for y in (8.1, 11.9, 15.1):
            f.quad(gris, 7.1, 7.6, y, y+.3, -1.1, t.mid)
        # Ground floor: garage entry, slate wall with the guard's window, lobby glazing, two shop windows and the ramp.
        f.quad(pizarra, 6.4, 25.6, t.base, 5.2, -2.4)
        for a, b in ((0, 6.4), (25.6, w)):
            pasaje(t, f, ('Concrete', '9a9da0'), a, b, 5.17, -9, -2.4)
            for d in (-4, -6.5):
                banda(t.mid, f, ('Concrete', '8b8e91'), a+.5, b-.5, 4.7, 5.15, d-.3, d, False, True, False)
        t.core.face(LOSA, *[f.at(u, 5.2, d) for u, d in ((0, 0), (w, 0), (w, -9), (0, -9))])
        for u in (0, w-.8):
            t.prisma(t.core, LOSA, [f.at(a, 0, d)[:2] for a, d in ((u+.03, -.05), (u+.77, -.05), (u+.77, -1), (u+.03, -1))], t.base, 5.2, False)
        ventana(t, f, 6.8, 8.8, .9, 2.2, -2.4, ('Glass', '59676d'), cols=3)
        f.quad(HUECO, 9.6, 14.6, t.base, 4.3, -2.36, t.mid)
        ventana(t, f, 10, 14.2, .1, 3.7, -2.34, ('Glass', '39434a'), cols=4, rows=3)
        for u in (11.7, 12.9):
            raya(f, MARCO, u, .1, 2.5, .1, -2.2)
        for u in (16, 20.3):
            banda(t.mid, f, LOSA, u-.2, u+3.9, 0, 2.9, -2.4, -2.2)
            ventana(t, f, u, u+3.7, .2, 2.7, -2.2, ('Glass', '6f7f86'), cols=4)
        banda(t.mid, f, ('Concrete', '3b4a66'), 17, 22.4, 3.3, 4.6, -2.4, -2.25)
        for u in (.3, 6.2):
            banda(t.near, f, ('Concrete', 'd8b23a'), u, u+.25, -.1, .7, -2.3, -2.05)
    def rendijas(f):
        """East side: two runs of parking slots, half a storey apart, and the open side of the garage entry."""
        w = f.width
        f.wall(gris, 0, w, t.base, y0, [(w-3.1, w-.5, 1, 4.3)], 0, .25)
        f.quad(HUECO, w-3.1, w-.5, 1, 4.3, -.25)
        for y, ranuras in ((13.3, ((19.8, 23.4), (25.5, 34))), (10.2, ((20, 24), (26, 34.2))), (7, ((20, 24), (26.3, 34.5), (36.8, 39.7))), (4, ((31, 34.8),)),
                           (11.6, ((.8, 12.2), (14.5, 19.5))), (8.1, ((1.2, 12.6), (14.8, 19.5)))):
            for a, b in ranuras:
                f.quad(HUECO, a, b, y, y+.32, .016, t.mid)
                banda(t.near, f, ('Concrete', 'd5dade'), a, b, y-.07, y, 0, .06, False)
        for i in range(1, 5):
            junta(f, ('Concrete', '959da5'), .1, w-.1, 2+3.3*i, .04)
        for i in range(1, 6):
            raya(f, ('Concrete', '959da5'), w*i/6, t.base, y0, .03)
    cuerpo(t, gris, podio, t.base, y0, {k: norte, (k-1) % len(podio): rendijas}, pretil=.9)
    ya = y0+3.7
    filas = pisos(ya, 2.95, 23, .03, 2.66)
    def abierta(f, u0, u1):
        """Open storey between the podium roof and the frames."""
        h = u0, u1, y0+.05, y0+2.3
        f.quad(('Concrete', '6f757b'), *h, -3)
        f.recess(('Concrete', '9aa0a5'), *h, -3, -.22)
        return [h]
    def torre_norte(f):
        """Glazed blue bay beside the recess, a stack of blue bay windows and the white pier that rises from the podium."""
        w = f.width
        muro(t, f, gris, 0, w, y0, y2, [], huecos=abierta(f, .2, w-3.4))
        banda(t.core, f, LOSA, 0, w-3.1, y0+2.3, ya-.05, 0, 1.1)
        banda(t.core, f, LOSA, 0, w-3.1, y1-1.3, y1, 0, 1.25)
        f.quad(azul, 0, 2.4, ya, y2-.6, .8)
        t.core.face(azul, f.at(2.4, ya, 0), f.at(2.4, ya, .8), f.at(2.4, y2-.6, .8), f.at(2.4, y2-.6, 0))
        h = t.frente(c[3], c[4])
        h.quad(azul, h.width-2.2, h.width+.8, ya, y2-.6, .03)
        for e, a, b, d in ((f, 0, 2.4, .8), (h, h.width-2.2, h.width+.8, .03)):
            reflejos(t, e, tonos, a, b, ya, y2-.6, 1.2, 1.5, d, .45)
            reticula(t, e, MARCO, a, b, ya, y2-.6, 1.2, 1.5, d, .07)
        banda(t.core, f, color, 0, 2.4, y2-.6, y2+.3, 0, .8)
        for s, _ in filas:
            # Blue bay window on a white sill.
            a, b = 4.6, 7.8
            banda(t.mid, f, LOSA, a-.25, b+.25, s-.1, s+.4, 0, 1)
            f.quad(('Glass', rng.choice(tonos)), a, b, s+.4, s+2.6, .75, t.mid)
            t.mid.face(azul, f.at(a, s+.4, .75), f.at(a, s+.4, 0), f.at(a, s+2.6, 0), f.at(a, s+2.6, .75))
            t.mid.face(azul, f.at(b, s+.4, 0), f.at(b, s+.4, .75), f.at(b, s+2.6, .75), f.at(b, s+2.6, 0))
            for u in (a+.04, a+1.1, a+2.2, b-.04):
                raya(f, MARCO, u, s+.4, s+2.6, .07, .76)
            for v in (1.2, 2.56):
                junta(f, MARCO, a, b, s+v, .07, .77)
        banda(t.core, f, LOSA, w-3.1, w-.4, y0, y1+43, 0, .7)
    def torre_lado(f):
        """Recessed wall with a window slot and two balcony bays, behind two stacked white frames."""
        w = f.width
        muro(t, f, gris, 0, w, y0, y2, [pila(filas, 4.3, 6.55, color, ('Glass', '5d6a72'), MARCO, 2, 1.4, tela=.15), pila(filas, 6.75, w-.05, color, ('Glass', '5d6a72'), MARCO, 2, 1.4, tela=.15),
             pila([(ya+.4, y2-2)], 2.5, 3, color, ('Glass', '3a4c5a'), None, 1)], huecos=abierta(f, .2, w-.1))
        for s, _ in filas:
            f.quad(azul, 2.5, 3, s+.2, s+1.5, -.19, t.mid)
            banda(t.mid, f, LOSA, 4.2, w, s-.3, s-.03, 0, .25, True)
            verja(t, f, 4.3, 6.55, s, .2, 'barra', tono=MARCO)
            verja(t, f, 6.75, w, s, .2, 'barra', tono=MARCO)
        fondo = dist(c[3], c[4])+.3
        alto = y1+6.5*P
        # Lower frame over the podium; the upper one reaches two thirds of the tower.
        banda(t.core, f, LOSA, 0, w, y0+2.3, y0+3.6, 0, fondo)
        banda(t.core, f, LOSA, 0, .9, y0+3.6, alto, 1.7, fondo)
        t.core.face(azul, f.at(.3, y0+3.6, 1.75), f.at(.3, y0+3.6, 0), f.at(.3, alto, 0), f.at(.3, alto, 1.75))
        for s, _ in filas:
            if s < alto-1:
                banda(t.mid, f, LOSA, 0, .9, s-.45, s+.1, 0, 1.7, True)
        for y in (y1-1.3, alto):
            banda(t.core, f, LOSA, 0, w, y, y+1.3, 0, fondo)
    def este(f):
        """White grid of three bays. Every cell is a double-height flat."""
        w = f.width
        ys = [y1+P*i for i in range(n)]
        # The middle bay holds one open shaft that runs the full height behind the beams.
        f.wall(gris, 0, w, y0, y2, [(12.2, 15.1, y1-1, y2-.3)], -1.1, 2.6, jamb=('Concrete', '7f868c'))
        f.quad(HUECO, 12.2, 15.1, y1-1, y2-.3, -3.7)
        t.core.face(color, *[f.at(u, y0, d) for u, d in ((0, 0), (w, 0), (w, -1.1), (0, -1.1))])
        for a, b in ((.03, .9), (7.6, 9), (15.1, 16.5), (w-2.2, w)):
            banda(t.core, f, color, a, b, y1-.6 if a < 12 else y0, y2+6.6, -1.1, .03, True, True)
        for a, b in ((.9, 7.6), (9, 15.1), (16.5, w-2.2)):
            banda(t.core, f, color, a, b, y2+5.3, y2+6.6, -1.1, 0, False)
            for y in ys+[y2+.04]:
                banda(t.mid, f, color, a, b, y-.85, y, -1.1, -.02, False)
        alto = P-.85
        for y in ys:
            f.quad(azul, 1, 5, y, y+alto, -.98, t.mid)
            for a, b in ((1, 2.95), (2.95, 5)):
                f.quad(('Glass', rng.choice(tonos)), a, b, y+alto*.5, y+alto, -.96, t.near)
            for u in (1, 2.9, 4.95):
                raya(f, MARCO, u+.03, y, y+alto, .08, -.95)
            for v in (.02, .5, .98):
                junta(f, MARCO, 1, 5, y+alto*v, .08, -.94)
            verja(t, f, .95, 5, y, -.1, 'barra')
            ventana(t, f, 5.6, 7, y+1.6, y+3.4, -1.1, cols=2, rows=2)
            ventana(t, f, 17.3, 19.6, y+1.5, y+3.5, -1.1, cols=3, rows=2)
            f.quad(azul, 20.6, w-2.5, y+1, y+3.9, -1.06, t.mid)
            # Open top-hung sash.
            t.near.face(('Glass', '7fb4d6'), *[f.at(u, y+v, d) for u, v, d in ((w-2.6, 2.6, -.4), (20.7, 2.6, -.4), (20.7, 3.9, -1), (w-2.6, 3.9, -1))])
            for v in (1, 2.45, 3.82):
                f.quad(MARCO, 20.6, w-2.5, y+v, y+v+.08, -1.02, t.near)
            aire(t, f, 17.4, y+.3, -1.1)
        # Lower storeys stand further to the right over an open base.
        for i in range(5):
            y = y0+4.6+2.95*i
            banda(t.mid, f, color, 12.6, w-2.2, y-.9, y, -1.1, .25)
            f.quad(('Glass', '5d656d'), 13, w-2.5, y, y+1.9, -1.05, t.mid)
            ventana(t, f, 17, 18.7, y+.2, y+1.5, -1.02, cols=2)
    def oeste(f):
        """Window stacks between white ledges. Only the first one behind the street is seen; the rest repeat it."""
        k = [f.width*.3, f.width*.7] if f.width > 8 else []
        liso(t, f, gris, y0, y2, pisos(y0, 2.95, 25, .7, 2.5), k, 2.2, azul)
        for u in k if dist(f.at(0, 0)[:2], c[5]) < .1 else ():
            for s, _ in filas:
                banda(t.mid, f, LOSA, u-1.3, u+1.3, s, s+.5, 0, .7)
    cuerpo(t, gris, orden(c), y0, y2, {1: este, 2: torre_lado, 4: torre_norte, 5: oeste, 7: oeste, 9: oeste, 11: oeste}, pretil=.9)
    # Open frame over the roof, seen from the east.
    f = t.frente(c[1], c[2])
    for u in (.1, f.width-1):
        banda(t.mid, f, color, u, u+.9, y2+5.4, y2+6.5, -7.5, -1.1, True)
    f = t.frente(c[4], c[5])
    cuerpo(t, color, orden([f.at(u, 0, d)[:2] for u, d in ((2, -9), (10, -9), (10, -16), (2, -16))]), y2, y2+4, pretil=.3)


def prestige(ref='w1237315213'):
    t = Torre(ref, 'Prestige')
    c = [(-1000.1, -683.5), (-999.1, -683.3), (-995.7, -697.3), (-996.8, -697.5), (-995.9, -701.4), (-997.2, -701.7), (-996.6, -704.4), (-1008.4, -707.1),
         (-1009, -704.5), (-1010.7, -704.9), (-1011.6, -701), (-1012.5, -701.2), (-1015.8, -687.2), (-1014.9, -687), (-1016.3, -681.2), (-1001.5, -677.7)]
    color, blanco, oscuro = ('Concrete', 'a09a93'), ('Concrete', 'dedad3'), ('Glass', '2c3439')
    tonos = ('2c3439', '3d4a50', '55646a', '222a2e')
    y0, yb, P, n = 17, 21.3, 3.12, 23
    y1 = yb+P*n
    ys = [yb+P*i for i in range(n)]
    filas = pisos(yb, P, n, .75, 2.3)
    podio = orden(t.ring, .8)
    ne = next(i for i, p in enumerate(podio) if dist(p, (-991, -707)) < 1.2)
    def norte(f):
        """Three bands of vertical slats over a recessed ground floor: louvred wall, white pier, tall lobby glass and garage entry."""
        w, h, d = f.width, 5, -3.4
        f.quad(('Concrete', '5b5552'), 0, w, h, y0)
        negro = ('Concrete', '3b3a3a')
        for a, b, e, tono in ((.3, 3.5, d, blanco), (3.5, 13.4, d, negro), (13.4, w-.5, -9, HUECO)):
            f.quad(tono, a, b, t.base, h, e)
        for a, b, e, z in ((.3, 13.4, d, 0), (13.4, w-.5, -9, 0)):
            t.core.face(('Concrete', 'a9a6a1'), *[f.at(u, t.base+.02, v) for u, v in ((a, z), (b, z), (b, e), (a, e))])
        costado(t.core, f, blanco, .3, t.base, h, 0, d)
        costado(t.core, f, blanco, w-.5, t.base, h, -9, 0)
        f.quad(blanco, 0, .3, t.base, h)
        # The lobby glass turns the corner and runs back along the garage.
        costado(t.core, f, ('Glass', '3a464b'), 13.4, t.base, h, d, -9)
        for e in (-3.45, -4.8, -6.2, -7.6, -8.9):
            costado(t.near, f, ('Metal', '8d9294'), 13.43, t.base, h, e, e-.06)
        costado(t.near, f, ('Metal', '8d9294'), 13.44, 2.87, 2.94, d, -9)
        f.quad(blanco, w-.5, w, t.base, h)
        t.core.face(('Concrete', '77706b'), *[f.at(u, h, e) for u, e in ((0, 0), (w, 0), (w, -9), (0, -9))])
        for i in range(40):
            banda(t.near, f, ('Concrete', '5b5552'), .3+.5*i, .45+.5*i, h-.1, h-.01, -1.1, -.05, True, True, False)
        for i in range(11):
            banda(t.near, f, ('Metal', 'a9a9a6'), 1.1, 3.4, .1+.25*i, .24+.25*i, d, d+.07, False)
        # White pier with the guard's window.
        t.prisma(t.core, ('Concrete', 'eceae6'), [f.at(u, 0, e)[:2] for u, e in ((3.5, -2.9), (5.8, -2.9), (5.8, -3.9), (3.5, -3.9))], t.base, h-.03, False)
        ventana(t, f, 4, 5.5, .85, 2, -2.88, ('Glass', '39424a'), ('Metal', '6b6f70'), 3)
        ventana(t, f, 5.9, 11.3, .1, h-.1, d+.05, ('Glass', '3a464b'), ('Metal', '8d9294'), 5, 1)
        junta(f, ('Metal', '8d9294'), 5.9, 11.3, 2.9, .07, d+.17)
        for u in (8, 9.1):
            raya(f, ('Metal', '8d9294'), u, .1, 2.9, .1, d+.18)
        # Column clad in pale green glass, one glass door leaf beside it.
        t.prisma(t.core, ('Glass', '8fb0aa'), [f.at(u, 0, e)[:2] for u, e in ((11.5, -2.5), (12.5, -2.5), (12.5, -3.5), (11.5, -3.5))], t.base, h-.03, False)
        for u in (11.5, 11.83, 12.16, 12.45):
            raya(f, LOSA, u, t.base, h-.1, .05, -2.48)
        f.quad(('Glass', '7f979a'), 12.6, 13.4, .1, 4.6, d+.05, t.mid)
        t.prisma(t.core, ('Concrete', 'd9d6d0'), [f.at(u, 0, e)[:2] for u, e in ((17, -2.9), (17.6, -2.9), (17.6, -3.5), (17, -3.5))], t.base, h-.03, False)
        f.quad(('Concrete', 'b9a98f'), 17.7, w-.6, t.base, 3.1, -6.5, t.mid)
        for a, b in ((13.6, 16.8), (17.8, 20)):
            banda(t.near, f, ('Metal', 'd8d8d4'), a, b, .95, 1.03, -4.05, -3.97)
            banda(t.near, f, ('Metal', 'd0a23a'), b-.2, b, t.base, 1.1, -4.15, -3.87)
        for i in range(2):
            banda(t.near, f, LOSA, 7.4, 11, t.base, .1-.14*i, d+.05, d+.5+.35*i, True, False)
        m = int(w/.19)
        for fila, (a, b) in enumerate(((h, 8.9), (9, 12.9), (13, 16.9))):
            k, tono = 0, None
            for i in range(m):
                if k <= 0:
                    # The slats change spacing and shade in runs, and the runs differ from band to band.
                    k, tono, hueco = rng.randint(4, 16), rng.choice(('a29a96', 'b3aba7', '938b87')), rng.random() < .25
                k -= 1
                if hueco and i % 2:
                    continue
                u = w*i/m
                banda(t.near, f, ('Concrete', tono), u, u+.1, a, b, .02, .14, True, False, False)
            f.quad(('Concrete', ('5c5653', '625b58', '5c5653')[fila]), 0, w, a, b, .02, t.mid)
        banda(t.mid, f, ('Concrete', '77706b'), 0, w, h-.15, h, -.2, .16)
    def ranuras(f):
        f.quad(('Concrete', 'bdbab5'), 0, f.width, t.base, y0)
        if f.n[0] < -.5:
            for i in range(4):
                for k in range(5):
                    for j in (0, 1.9):
                        f.quad(HUECO, 3.5+k*7+j, 5+k*7+j, 4.6+3.4*i, 5+3.4*i, .016, t.mid)
    cuerpo(t, ('Concrete', 'bdbab5'), podio, t.base, y0, {ne: norte, **{(ne+k) % len(podio): ranuras for k in (1, 2, 3)}}, pretil=.3)
    # Clear glass rail: only its bars read from the street.
    for f in t.contorno(podio):
        baranda(t, f, ALUMINIO, .1, f.width-.1, y0+.3, 1.1, -.05, 1.6)
    # Dark recessed storey between podium and shaft.
    hueco = orden(Polygon(c).buffer(-.9, join_style='mitre').exterior.coords)
    for f in t.contorno(hueco):
        f.quad(oscuro, 0, f.width, y0, yb)
    t.tapa(t.core, blanco, c, yb, True)
    def col(u0, u1, k=2, rows=filas): return pila(rows, u0, u1, color, oscuro, ('Metal', '6b6f70'), k, tonos=tonos)
    def lado(f, espejo=False):
        w = f.width
        g = (lambda a, b: (w-b, w-a)) if espejo else (lambda a, b: (a, b))
        b = g(6, 8.6)
        muro(t, f, color, 0, w, yb, y1, [col(*g(1, 2.2), 1), col(*g(3, 5.1)), pila(pisos(yb, P, n, .03, 2.75), *b, color, ('Glass', '3a4145'), ('Metal', '6b6f70'), 2, 1.3, tela=.1), col(*g(10.6, 12.9))])
        balcones(t, f, blanco, b[0]-.05, b[1]+.05, ys, .7, tono=('Glass', '9fb0b2'))
        u = sum(g(9.5, 9.5))/2
        punto(t, f, u, [y+1.8 for y in ys], .25, .25)
    def vidriada(f):
        """Dark glazed corner with white slab bands."""
        w = f.width
        muro(t, f, blanco, 0, w, yb, y1, [pila(pisos(yb, P, n, .1, 2.55), .1, w-.1, blanco, oscuro, ('Metal', '8d9294'), 3, .25, tonos=tonos, tela=0)])
        for y in ys:
            banda(t.near, f, blanco, 0, w, y-.5, y+.1, 0, .3, True)
    def claro(f):
        banda(t.core, f, blanco, 0, f.width, yb, y1+1, 0, .3)
        f.quad(blanco, 0, f.width, yb, y1)
    def frente(f):
        w, m = f.width, f.width/2
        filas = pisos(yb, P, n, .03, 2.7)
        muro(t, f, blanco, 0, w, yb, y1, [pila(filas, .7, m-.4, blanco, ('Glass', '465258'), ('Metal', '8d9294'), 3, 1.5, tonos=('3b4a52', '5f7078')), pila(filas, m+.4, w-.7, blanco, ('Glass', '465258'), ('Metal', '8d9294'), 3, 1.5, tonos=('3b4a52', '5f7078'))])
        for y in ys:
            for a, b in ((.7, m-.4), (m+.4, w-.7)):
                verja(t, f, a, b, y+.03, -.03, tono=('Glass', '86a3ad'))
    def sur(f):
        liso(t, f, color, yb, y1, filas, (4, f.width-4), 2, oscuro)
    caras = {1: lado, 11: lambda f: lado(f, True), 3: vidriada, 4: claro, 5: claro, 6: frente, 7: claro, 9: vidriada, 14: sur}
    cuerpo(t, color, c, yb, y1, caras, pretil=1.1)
    f = t.frente(c[11], c[12])
    cuerpo(t, color, orden([f.at(u, 0, d)[:2] for u, d in ((1.5, 0), (12.5, 0), (12.5, -14), (1.5, -14))]), y1, y1+4.2, pretil=.5)


def boveda(t, f, color, u0, u1, d0, d1, y, alto, n=8):
    """Barrel vault with its axis square to the front and closed arched ends."""
    m, r = (u0+u1)/2, (u1-u0)/2
    arco = [(m-r*cos(pi*i/n), y+alto*sin(pi*i/n)) for i in range(n+1)]
    for (a, b), (c, d) in zip(arco, arco[1:]):
        t.core.face(color, f.at(a, b, d1), f.at(a, b, d0), f.at(c, d, d0), f.at(c, d, d1))
    t.core.face(color, *[f.at(a, b, d1) for a, b in arco])
    t.core.face(color, *[f.at(a, b, d0) for a, b in reversed(arco)])
    for (a, b), (c, d) in zip(arco, arco[1:]):
        t.mid.face(shade_(color, .85), f.at(c, d-.25, d1+.02), f.at(a, b-.25, d1+.02), f.at(a, b, d1+.02), f.at(c, d, d1+.02))


def shade_(color, k):
    return color[0], shade(color[1], k)


def cerromar(ref='w383645004'):
    t = Torre(ref, 'Torre Cerromar')
    c = [(-999.1, -851), (-998.5, -848.4), (-993.3, -849.5), (-993.9, -852.1), (-991, -852.7), (-992.5, -859.5), (-989.9, -860), (-993.2, -875.1),
         (-995.8, -874.5), (-996.9, -879.6), (-999.7, -879), (-1000.3, -881.7), (-1005.5, -880.6), (-1004.9, -877.9), (-1007.9, -877.2), (-1002.1, -850.4)]
    color, oscuro = ('Concrete', 'e2dbd2'), ('Glass', '5a6672')
    tonos = ('5f9ea6', '5a7f8a', '78b5b6', '6a7480', '69a3a8')
    y0, P, n = 6.4, 3, 25
    y1 = y0+P*n
    ys = [y0+P*i for i in range(n)]
    def banda_(u0, u1, k, rows=None, tonos=tonos): return pila(rows or pisos(y0, P, n, .95, 2.75), u0, u1, color, oscuro, ('Metal', '5a6068'), k, .25, tonos=tonos, tela=.1)
    podio = orden(t.ring)
    def entrada(f):
        """Plain deep parapet over a recessed strip: red barrel awning, stone panels behind a hedge, garage gate at the north end."""
        w, a, d = f.width, 23.6, -1.5
        beis, claro = ('Concrete', 'd9d0c1'), ('Concrete', 'f0eeea')
        f.wall(color, 0, w, t.base, y0, [(a, w-.12, t.base, 4.2)], 0, .05)
        f.recess(beis, a, w-.12, t.base, 4.18, d, -.05)
        banda(t.core, f, beis, a+.03, w-.15, 3.1, 4.15, d, -.5, False)
        f.quad(HUECO, a+.05, 27.2, t.base, 3.1, d+.05, t.mid)
        for u0, u1 in ((27.6, 29.8), (30.2, 32.8), (33.2, 35.9)):
            f.quad(('Concrete', 'd3c6a8'), u0, u1, t.base, 3.1, d+.05, t.mid)
            junta(f, ('Concrete', 'bfb08f'), u0, u1, 2.4, .03, d+.04)
        for u in (27.4, 30, 33, 36.1):
            banda(t.mid, f, claro, u-.2, u+.2, t.base, 3.1, d, d+.45)
        # Garage gate: louvres over a solid panel.
        f.quad(claro, 36.35, w-.2, t.base, 3.1, d+.05, t.mid)
        f.quad(('Metal', '4a4d4f'), 36.5, w-.35, 1.65, 2.55, d+.08, t.mid)
        for i in range(7):
            banda(t.near, f, ('Metal', 'd5d3cf'), 36.5, w-.35, 1.67+.13*i, 1.73+.13*i, d+.08, d+.13, False, True, False)
        junta(f, ('Metal', 'bdbbb6'), 36.35, w-.2, 2.75, .04, d+.04)
        banda(t.mid, f, beis, 27.7, 35.8, t.base, 1.05, d+.05, -.25)
        seto(t, [f.at(u, 0, e)[:2] for u, e in ((27.8, -.35), (35.7, -.35), (35.7, -.9), (27.8, -.9))], 1.05, 2, '4d7530', 160)
        # The awning runs on to the kerb; it is cut 2.4 m from the wall.
        rojo = ('Metal', '7c2229')
        arco = [(25.5-1.5*cos(pi*i/10), 2.7+1.2*sin(pi*i/10)) for i in range(11)]
        for (a0, h0), (a1, h1) in zip(arco, arco[1:]):
            for tono, y in ((rojo, 0), (('Metal', '4a1a1f'), -.05)):
                p = [f.at(a0, h0+y, 2.4), f.at(a0, h0+y, -.5), f.at(a1, h1+y, -.5), f.at(a1, h1+y, 2.4)]
                t.mid.face(tono, *(p if not y else p[::-1]))
        for u in (24, 27):
            banda(t.mid, f, rojo, u-.03, u+.03, 2.45, 2.72, -.5, 2.4)
            t.near.tube(('Metal', 'c9c9c6'), [f.at(u, t.base, 2.3), f.at(u, 2.7, 2.3)], .04, 6)
    caras = {i: entrada for i, f in enumerate(t.contorno(podio)) if f.n[0] > .5}
    cuerpo(t, color, podio, t.base, y0, caras, pretil=.9)
    def este(f):
        """Wide window bands with a four-storey curtain wall in the middle."""
        w = f.width
        a, b = .5, w-1.1
        bajas, altas = pisos(y0, P, 15, .95, 2.75), pisos(y0+P*19, P, 6, .95, 2.75)
        muro(t, f, color, 0, w, y0, y1, [banda_(a, b, 9, bajas), pila([(y0+P*15+.95, y0+P*19-.25)], a, b, color, ('Glass', '4d9aa2'), None, 1, .25), banda_(a, b, 9, altas)])
        u0, v0, v1 = a, y0+P*15+.95, y0+P*19-.25
        reflejos(t, f, ('4a8c96', '5aa0a6', '6db3b5', '4f7f8b'), a, b, v0, v1, (b-a)/9, P/2, -.24, .55)
        reticula(t, f, ('Metal', '4a555c'), a, b, v0, v1, (b-a)/9, P/2, -.25)
        banda(t.core, f, color, w-1.1, w, y0, y1+.8, 0, .25)
    def angosta(f):
        muro(t, f, color, 0, f.width, y0, y1, [banda_(1, f.width-3, 3)])
    def zigzag(f):
        """Window with a folded ledge that carries the condenser."""
        w = f.width
        muro(t, f, color, 0, w, y0, y1, [banda_(.9, w-.15, 3)])
        for y in ys:
            p = [(0, 0), (.1, 1.6), (1.5, 1.6), (w, .15), (w, 0)]
            t.mid.face(color, *[f.at(u, y-.25, d) for u, d in p])
            t.mid.face(color, *[f.at(u, y+.9, d) for u, d in reversed(p)])
            for (a, b), (e, d) in zip(p, p[1:-1]):
                t.mid.face(color, f.at(e, y-.25, d), f.at(a, y-.25, b), f.at(a, y+.9, b), f.at(e, y+.9, d))
            banda(t.near, f, ('Metal', 'c9cac5'), .25, 1.05, y+.9, y+1.45, .7, 1.15)
            f.quad(('Metal', '4d5355'), .33, .78, y+.96, y+1.39, 1.162, t.near)
    def pilar(f):
        banda(t.core, f, color, 0, f.width, y0, y1+.8, 0, .25)
    def esquina(f, y0=y0, n=n):
        """Folded bay: glass bands between deep white parapets that run round its corners."""
        muro(t, f, color, 0, f.width, y0, y0+P*n, [banda_(.1 if f.width > 4 else .6, f.width-.1, 4 if f.width > 4 else 2, pisos(y0, P, n, .95, 2.75))])
        for i in range(n):
            banda(t.mid, f, color, 0, f.width, y0+P*i-.25, y0+P*i+.85, 0, .5, True)
    def oeste(f):
        """Five window stacks, two blind panels in a darker tone and three upright ribs."""
        muro(t, f, color, 0, f.width, y0, y1, [banda_(a, b, k, tonos=('4b555d', '5a6672', '434c54', '62808a')) for a, b, k in ((.9, 4.3, 3), (5.8, 9.5, 3), (16.9, 18.7, 2), (19.8, 20.6, 1), (24.9, 26.4, 2))])
        for a, b in ((9.9, 16.6), (21, 24.5)):
            f.quad(tostado, a, b, y0, y1-.3, .05, t.core)
        for a, b in ((5, 5.4), (19.1, 19.5), (26.9, f.width)):
            banda(t.core, f, color, a, b, y0, y1, 0, .25)
    tostado = ('Concrete', 'c6bbab')
    cuerpo(t, color, c, y0, y1, {0: esquina, 1: esquina, 2: esquina, 4: angosta, 6: este, 7: pilar, 8: zigzag, 9: pilar, 10: esquina, 11: esquina, 12: esquina, 14: oeste}, pretil=1)
    # Low vault over the north bay.
    f = t.frente(c[11], c[12])
    ring = orden([f.at(u, 0, d)[:2] for u, d in ((.05, -7.5), (f.width-.05, -7.5), (f.width-.05, .02), (.05, .02))])
    for g in t.contorno(ring):
        g.quad(color, 0, g.width, y1, y1+1)
    boveda(t, f, color, .05, f.width-.05, -7.5, .02, y1+1, 2.1)
    # Three-storey vaulted plant room, flush with the west wall.
    o = t.frente(c[14], c[15])
    esq = [o.at(u, 0, d)[:2] for u, d in ((5.4, -6.6), (5.4, .05), (18.8, .05), (18.8, -6.6))]
    for g in t.contorno(esq):
        g.quad(tostado, 0, g.width, y1, y1+9.2)
    boveda(t, t.frente(esq[0], esq[1]), tostado, 0, 6.65, -13.4, 0, y1+9.2, 3.3)
    o.quad(HUECO, 5.9, 11.2, y1+1.6, y1+2.7, .08, t.mid)
    o.quad(HUECO, 16.9, 18.75, y1+6, y1+7.5, .08, t.mid)
    banda(t.core, o, color, 16.6, 19.5, y1, y1+5.6, -.5, .25)
    o.quad(HUECO, 16.9, 18.7, y1+1.6, y1+2.7, .27, t.mid)
    # One more storey over the south end; the folded bay goes up with it.
    alto = franja(c, c[14], c[15], 19.5, 40, -8.4, 1)
    bahia = [f.at(f.width/2, 0, 0) for f in t.contorno(c)[:3]]
    caras = {}
    for i, g in enumerate(t.contorno(alto)):
        m = g.at(g.width/2, 0, 0)
        if min(dist(m[:2], q[:2]) for q in bahia) < .5:
            caras[i] = lambda f: esquina(f, y1, 1)
        elif g.n[0] < -.9:
            def ranura(f):
                f.quad(color, 0, f.width, y1, y1+3.4)
                f.quad(HUECO, .7, f.width-1.3, y1+1.6, y1+2.7, .03, t.mid)
            caras[i] = ranura
    cuerpo(t, color, alto, y1, y1+3.4, caras, pretil=.6)


TORRES = dict(costanera=costanera, palace=palace, marina=marina, dynasty=dynasty, vistapark=vistapark, bluepark=bluepark, prestige=prestige, cerromar=cerromar)
if __name__ == '__main__':
    for nombre, torre in TORRES.items():
        if not getattr(scene, 'solo', None) or nombre in scene.solo:
            torre()
    scene.build('Eight high-rises behind Avenida Balboa. Recess depths are estimated; faces that no photo shows stay plain.',
                limit=190000, far_limit=8000)
