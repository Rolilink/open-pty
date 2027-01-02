# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Torres del oeste: Creta Palace, Signature Point, Azurre 42, Altamira Residences,
Torre Imperial, El Alcázar, El Cenit, Panorama y Bella Vista Gardens.

Mapped: footprints, storey tags and the height of Azurre 42 (92.48 m) come from OpenStreetMap.
The shafts of Creta Palace, El Alcázar and Torre Imperial follow their own mapped parts
(w1351860205, w1351980053, w1351980068), which fit the street captures better than the old estimates.
Measured: shaft corners, bays, storey pitch and roof heights were solved from several open
Mapillary captures of each tower together, and from a 2014 Wikimedia Commons view for the north
sides of Creta Palace, El Alcázar and El Cenit. The heights of Creta Palace and El Alcázar were
solved on their mapped shafts, with the camera pitch taken from the verticals of other buildings,
and agree with a storey count. The error is about 4 percent, about 5 m for Creta Palace.
Hold: Torre Imperial has its roof at 160 m over the sea. The captures read 159 to 169, and 30
mapped storeys counted from the ground reach 152. The model assumes that the 30 exclude the
base of 9.5 m, which no capture shows.
Estimated: recess depths, the bases of the hill towers, which trees hide, and every face that no
capture shows. On El Alcázar and Torre Imperial those faces are plain walls; on the other towers
they stay plain, with the wall and window rhythm of the nearest seen face.
Azurre 42 is drawn finished and white, as its seen storeys are. Signs are left out.
"""
from math import cos, dist, pi, sin
from pathlib import Path
import sys

from shapely import Point, Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, polygons  # noqa: E402
from street_fronts import Front  # noqa: E402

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


CORTO = 1.0


def canto(part, near, salida):
    """Part for the top, underside and ends of a band. Under a metre deep they do not read from 300 m
    and stay in the near mesh; the middle mesh keeps the front."""
    return near if part.name.startswith('Mid ') and salida < CORTO else part


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True, bajo=True, alto=True):
    """Front, top, underside and ends of a projecting band."""
    f.quad(color, u0, u1, y0, y1, d1, part)
    part = canto(part, f.near, d1-d0)
    if alto:
        part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    if bajo:
        part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    if lados:
        part.face(color, f.at(u0, y0, d1), f.at(u0, y0, d0), f.at(u0, y1, d0), f.at(u0, y1, d1))
        part.face(color, f.at(u1, y0, d0), f.at(u1, y0, d1), f.at(u1, y1, d1), f.at(u1, y1, d0))


def junta(f, color, u0, u1, y, h=.035, d=0, part=None):
    f.quad(color, u0, u1, y-h/2, y+h/2, d+.03, part or f.near)


def raya(f, color, u, y0, y1, w=.035, d=0, part=None):
    f.quad(color, u-w/2, u+w/2, y0, y1, d+.03, part or f.near)


def pila(rows, u0, u1, color=None, vidrio=VIDRIO, marco=MARCO, cols=2, reveal=.22, trav=(), tela=.08, tonos=None):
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


def ventana(t, f, u0, u1, y0, y1, d, glass=VIDRIO, frame=MARCO, cols=2, rows=1, part=None):
    """Framed pane in front of a wall, for openings that sit in a recess."""
    f.quad(glass, u0, u1, y0, y1, d+.05, part or t.mid)
    for i in range(cols+1):
        u = min(u1-.05, max(u0, u0+(u1-u0)*i/cols-.025))
        f.quad(frame, u, u+.05, y0, y1, d+.09, t.near)
    for j in range(rows+1):
        y = min(y1-.05, max(y0, y0+(y1-y0)*j/rows-.025))
        f.quad(frame, u0, u1, y, y+.05, d+.1, t.near)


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


def liso(t, f, color, y0, y1, filas, centros, w=1.6, vidrio=VIDRIO, part=None):
    """Unseen or poorly seen wall: plain stacks in the rhythm of the next face."""
    muro(t, f, color, 0, f.width, y0, y1, [pila(filas, u-w/2, u+w/2, color, vidrio, MARCO, 2, tela=0) for u in centros], part=part)


def planta(f, u0, u1, d0, d1):
    return [f.at(u, 0, d)[:2] for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))]


def bloque(t, color, f, u0, u1, d0, d1, y0, y1, frente=None, der=None, atras=None, izq=None, techo=AZOTEA, pretil=.9, parte=None, piso=False):
    """Box set out from a front. Each side takes a drawing function, None for a plain wall, or False for a hidden one."""
    ring = planta(f, u0, u1, d0, d1)
    for g, hacer in zip(t.contorno(ring, parte), (frente, der, atras, izq)):
        if hacer:
            hacer(g)
        elif hacer is None:
            g.quad(color, 0, g.width, y0, y1, 0, parte)
    t.tapa(parte or t.core, techo, ring, y1)
    if piso:
        t.tapa(parte or t.core, color, ring, y0, True)
    if pretil:
        t.pretil(t.mid, color, ring, y1, y1+pretil)


def arco(f, u0, u1, d, flecha, n, k=2):
    """Plan points of a wall that bows outwards between u0 and u1. A larger k gives rounder ends."""
    return [f.at(u0+(u1-u0)*i/n, 0, d+flecha*(1-abs(2*i/n-1)**k))[:2] for i in range(n+1)]


def desfase(points, d, cerrada=False):
    """The same plan line moved outwards, with mitred corners."""
    n, out = len(points), []
    normal = lambda a, b: ((a[1]-b[1])/dist(a, b), (b[0]-a[0])/dist(a, b))
    for i, p in enumerate(points):
        ns = [normal(points[i-1], p)] if i or cerrada else []
        if i < n-1 or cerrada:
            ns.append(normal(p, points[(i+1) % n]))
        nx, nz = sum(q[0] for q in ns), sum(q[1] for q in ns)
        k = d*len(ns)/max(.3, nx*nx+nz*nz)
        out.append((p[0]+nx*k, p[1]+nz*k))
    return out


def medidos(points, cortes):
    """Points along a plan line at the given distances from its first point."""
    out, run = [], 0
    for p, q in zip(points, points[1:]):
        w = dist(p, q)
        out += [tuple(a+(b-a)*(c-run)/w for a, b in zip(p, q)) for c in cortes if run-1e-6 <= c < run+w-1e-6]
        run += w
    return out+[tuple(points[-1])]


def parte_(ref):
    """Mapped outline of a tower part, in the order of the map."""
    return [tuple(p) for p in scene.data[ref]['points'][:-1]]


def cinta(t, part, color, dentro, fuera, y0, y1, bajo=True, alto=True, cerrada=False):
    """Slab edge or parapet that follows a plan line, between its inner and outer points."""
    n = len(dentro)
    for i in range(n if cerrada else n-1):
        j = (i+1) % n
        a, b, c, d = dentro[i], dentro[j], fuera[j], fuera[i]
        g = Front(part, t.near, c, d, t.floor)
        g.quad(color, 0, g.width, y0, y1)
        fino = canto(part, t.near, dist(b, c))
        if alto:
            fino.face(color, *[(*p, t.floor+y1) for p in (a, b, c, d)])
        if bajo:
            fino.face(color, *[(*p, t.floor+y0) for p in (d, c, b, a)])


def persiana(t, f, u0, u1, y, out, n=7, color=('Metal', '8f9692')):
    """Louvred sunshade: a frame with slats that run out from the wall."""
    t.mid.face(color, *[f.at(u, y-.05, d) for u, d in ((u0, out), (u1, out), (u1, out-.1), (u0, out-.1))])
    banda(t.mid, f, color, u0, u1, y, y+.16, out-.12, out)
    for i in range(n+1):
        u = u0+(u1-u0-.16)*i/n
        t.near.face(color, *[f.at(v, y+.1, d) for v, d in ((u, 0), (u+.16, 0), (u+.16, out-.12), (u, out-.12))])
        t.near.face(color, *[f.at(v, y+.1, d) for v, d in ((u, out-.12), (u+.16, out-.12), (u+.16, 0), (u, 0))])
        t.near.face(color, f.at(u+.16, y, 0), f.at(u+.16, y, out-.12), f.at(u+.16, y+.1, out-.12), f.at(u+.16, y+.1, 0))


def balaustre(t, f, color, u0, u1, y, d, alto=.95, step=.4):
    """Concrete balustrade: rail, foot and turned posts drawn as flat ones."""
    banda(t.mid, f, color, u0, u1, y+alto-.14, y+alto, d-.18, d)
    banda(t.near, f, color, u0, u1, y, y+.1, d-.18, d, False, False)
    n = max(1, round((u1-u0)/step))
    for i in range(n+1):
        u = u0+(u1-u0-.13)*i/n
        f.quad(color, u, u+.13, y+.1, y+alto-.14, d-.05, t.near)


def tejadillo(t, f, color, u0, u1, y, out, sube=.75, vuelo=.45):
    """Small hipped canopy with a tiled slope and a flat eave."""
    a, b = [f.at(u, y, d) for u, d in ((u0-vuelo, 0), (u1+vuelo, 0), (u1+vuelo, out+vuelo), (u0-vuelo, out+vuelo))], [f.at(u, y+sube, d) for u, d in ((u0+.3, 0), (u1-.3, 0))]
    t.mid.face(('Concrete', '94897a'), *reversed(a))
    t.mid.face(color, a[3], a[2], b[1], b[0])
    t.mid.face(color, a[2], a[1], b[1])
    t.mid.face(color, a[0], a[3], b[0])
    banda(t.mid, f, ('Concrete', '45484b'), u0-vuelo, u1+vuelo, y-.14, y+.06, out+vuelo-.1, out+vuelo+.02)
    for u, k in ((u0-vuelo, -1), (u1+vuelo, 1)):
        q = [f.at(u, v, d) for v, d in ((y-.14, 0), (y-.14, out+vuelo), (y+.06, out+vuelo), (y+.06, 0))]
        t.mid.face(('Concrete', '45484b'), *(q if k < 0 else reversed(q)))


def esquinera(t, f, color, u0, u1, y0, y1, rows, cols, vidrio, tonos, fin):
    """Window bands that turn a corner. fin: -1 when the corner is at u0, 1 when it is at u1."""
    a, b = (u0+.05, u1+.05) if fin < 0 else (u0-.05, u1-.05)
    f.quad(vidrio, a, b, rows[0][0], rows[-1][1], -.05)
    f.quad(color, u0, u1, y0, rows[0][0])
    f.quad(color, u0, u1, rows[-1][1], y1)
    for (_, lo), (hi, _) in zip(rows, rows[1:]):
        banda(t.mid, f, color, u0, u1, lo, hi, -.05, 0, False)
    for lo, hi in rows:
        if rng.random() < .6:
            f.quad(('Glass', rng.choice(tonos)), a, b, lo, hi, -.03, t.near)
        for i in range(cols+1):
            u = a+(b-a-.06)*i/cols
            f.quad(MARCO, u, u+.06, lo, hi, -.015, t.near)


def signature(ref='w1352466403'):
    t = Torre(ref, 'Signature Point')
    z, P, color = t.floor, 2.92, BLANCO
    piso, gris, verde = ('Concrete', 'c4c5c0'), ('Concrete', 'b4b6b1'), ('Concrete', '56615d')
    podio, deck = orden(t.ring, .8), 44-z
    y0, n = deck+.9, 28
    alto, bajo = y0+n*P, y0+26*P
    azul, tonos = ('Glass', '6f93ad'), ('7fa3ba', '5b7c93', '4a6070', '8fb0c2')
    c3, c5 = podio[max(range(len(podio)), key=lambda i: podio[i][1])], podio[max(range(len(podio)), key=lambda i: podio[i][0])]
    calle = t.frente(c3, c5)
    w = calle.width

    def street(f):
        # Textured panels in overlapping planes with dark joints, over two dark glazed storeys.
        y1 = 25.6-z
        abiertos = [(22, 27.2, 26.4-z, 27.4-z), (31.5, 40.5, 29.4-z, 30.3-z), (44.2, 45.1, 34.6-z, 40-z), (36.7, 38.5, 42.4-z, 43.5-z)]
        cubos = [(w-1.5, w-.15, 29.6-z+2.45*i, 31.4-z+2.45*i) for i in range(6)]
        f.wall(piso, 0, w, y1, deck, abiertos+cubos, 0, .7)
        for h in abiertos+cubos:
            f.quad(HUECO, *h, -.7)
        planos = [(.3, 6.8, 30, 43.2, .14), (7.2, 14.4, 30.6, 42.6, .2), (7.2, 9.8, 31, 36, .32), (15, 21.6, 30.4, 40.8, .16), (27.5, 43.4, 31.3, 41.9, .22),
                  (26.8, 38, 25.7, 29.1, .18), (45.6, 50.8, 31.8, 41.6, .24), (51.4, w-2, 29.2, 43.4, .2), (44, 50.6, 28.2, 31.1, .12), (9, 20.5, 25.8, 28.6, .15)]
        for u0, u1, a, b, d in planos:
            banda(t.mid, f, piso if (u0*7) % 2 < 1 else gris, u0, u1, a-z, b-z, 0, d)
            for i in range(1, round((u1-u0)/1.3)):
                raya(f, ('Concrete', 'a1a29e'), u0+1.3*i, a-z+.02, b-z-.02, .03, d)
            for i in range(1, round((b-a)/.65)):
                junta(f, ('Concrete', 'a1a29e'), u0+.02, u1-.02, a-z+.65*i, .025, d+.002)
        for u, a, b in ((7, 30.6, 42.6), (14.7, 30.4, 40.8), (27.3, 31.2, 41.9), (51.1, 31.5, 43.3)):
            raya(f, HUECO, u, a-z, b-z, .22, 0, t.mid)
        for u0, u1, y in ((9.9, 13, 35.9), (15, 21, 30.2), (27.5, 42, 31.1), (40.2, 50, 28), (1, 7, 29.8)):
            junta(f, HUECO, u0, u1, y-z, .2, 0, t.mid)
        # Ground storeys: dark piers, glazing, and glass rails on the upper one.
        medio = 22.7-z
        f.quad(('Glass', '35454b'), 0, w, t.base, y1, -2)
        t.core.face(('Concrete', '8f918d'), *[f.at(u, y1, d) for u, d in ((0, 0), (w, 0), (w, -2), (0, -2))])
        banda(t.mid, f, verde, 0, w, medio-.35, medio, -2, 0)
        for i in range(12):
            u = 5.15*i
            t.prisma(t.core, verde, planta(f, u, min(w, u+1.25), -2, -.01), t.base, y1, False)
            if i < 11 and i not in (8, 9):
                verja(t, f, u+1.25, u+5.15, medio, -.1)
            for k in range(1, 4):
                raya(f, ('Metal', 'c9ccca'), u+1.25+.975*k, t.base+.5, y1-.1, .07, -1.95)
        for a, b in ((39.6, 47.9),):
            banda(t.mid, f, verde, a, b, medio, y1, -2, -.05)
        f.quad(('Glass', '5f7f92'), w-4.6, w-2.6, medio-2, y1+1.4, .04, t.mid)
        for k in range(3):
            raya(f, ('Metal', 'd9dcda'), w-4.6+k, medio-2, y1+1.4, .09, .06)

    def este(f):
        # Staggered panels beside the green corner, above the open lobby.
        u1, y1 = f.width, 28.6-z
        f.quad(verde, 0, u1, y1, deck)
        for a, b, lo, hi, d in ((1.8, u1, 40.5, 43.9, .35), (3, u1, 36.9, 40.2, .2), (.6, u1, 33.4, 36.8, .35), (1.9, u1, 28.7, 33.2, .22)):
            banda(t.mid, f, piso, a, b, lo-z, hi-z, 0, d)
            for i in range(1, int((b-a)/1.4)+1):
                raya(f, ('Concrete', 'a1a29e'), min(b-.05, a+1.4*i), lo-z+.02, hi-z-.02, .03, d)
            for i in range(1, round((hi-lo)/.8)):
                junta(f, ('Concrete', 'a1a29e'), a+.02, b-.02, lo-z+.8*i, .025, d+.002)
        t.core.face(('Concrete', 'c9cac6'), *[f.at(u, y1, d) for u, d in ((0, 0), (u1, 0), (u1, -6), (0, -6))])
        f.quad(('Concrete', 'b9b7ae'), 0, u1, t.base, y1, -6)
        f.quad(('Glass', '262e31'), 4.4, 11, t.base+.5, y1-.5, -5.95, t.mid)
        for k in range(7):
            raya(f, ('Metal', '7b8183'), 4.4+1.1*k, t.base+.5, y1-.5, .08, -5.9)
        f.quad(('Concrete', '8f897c'), 1.4, 2.8, y1-4.4, y1-3, -5.94, t.mid)
        for u in (6.6, 14):
            t.core.post(verde, f.at(u, 0, -1.3)[:2], f.at(u, 0, -1.3)[:2], z+t.base, z+y1, .8, .8, 12)
        t.prisma(t.core, verde, planta(f, 0, 1.3, -6, -.01), t.base, y1, False)

    def resto(f):
        oeste = f.n[0] < -.6 and f.width > 15
        f.quad(('Concrete', 'd9dad7') if f.n[0] < -.6 else gris, 0, f.width, t.base, deck)
        if oeste:
            # Bare steel frame that stands on the slope in front of the blank west wall.
            negro = ('Metal', '4b4540')
            us, hs = [8, 9.9, 11.8, 13.7], [27.2, 30, 32.8, 35.6, 38.4]
            for d in (2.2, 3.2):
                for u in us:
                    f.box(negro, u, u+.12, t.base, hs[-1]-z, d, d+.12, t.mid if d > 3 else t.near, True)
                for h in hs:
                    f.box(negro, us[0], us[-1]+.12, h-z, h-z+.1, d, d+.12, t.near, True)
            for u in us:
                for h in hs[::2]:
                    f.box(negro, u, u+.1, h-z, h-z+.1, 2.3, 3.2, t.near, True)

    caras = {}
    for i, (p, q) in enumerate(zip(podio, podio[1:]+podio[:1])):
        caras[i] = street if dist(p, c3) < .1 and dist(q, c5) < 1 else este if dist(p, c5) < .1 else resto
    if street not in caras.values():
        raise ValueError('street front not found')
    cuerpo(t, piso, podio, t.base, deck, caras, ('Concrete', '8f918c'), pretil=.9)

    a = w-33.9-2.3
    eje = t.frente(calle.at(a, 0, -.35)[:2], calle.at(w-2.3, 0, -.35)[:2])
    L = eje.width
    filas = pisos(y0, P, n, 1, 2.45)

    def col(u0, u1, cols, rows=filas, vidrio=azul, **k):
        return pila(rows, u0, u1, color, vidrio, MARCO, cols, tonos=tonos, **k)

    def sur(f):
        hondo = dict(reveal=.9, tela=.12)
        puertas = pisos(y0, P, n-1, .15, 2.45)
        altas = pisos(y0+24*P, P, 4, .35, 2.6)
        normal = pisos(y0, P, 24, 1, 2.45)
        ventanas = [(11.9, 15.6, 4), (16.6, 20.4, 4)]
        y4 = y0+24*P
        for u0, u1, c, fin in ((0, 5.5, 5, -1), (26.6, L, 7, 1)):
            esquinera(t, f, color, u0, u1, y0, y4, normal, c, azul, tonos, fin)
            esquinera(t, f, color, u0, u1, y4, alto, altas, c, ('Glass', '5e88a6'), tonos, fin)
        muro(t, f, color, 5.5, 26.6, y0, y4, [col(u0, u1, c, normal) for u0, u1, c in ventanas]+[col(*b, 4, puertas[:24], ('Glass', '4d5d66'), **hondo) for b in ((6.3, 11.2), (21.3, 26))])
        muro(t, f, color, 5.5, 26.6, y4, alto, [col(u0, u1, c, altas, ('Glass', '5e88a6'), trav=(.45,)) for u0, u1, c in ventanas]+[col(*b, 4, pisos(y4, P, 4, .15, 2.45), ('Glass', '4d5d66'), **hondo) for b in ((6.3, 11.2), (21.3, 26))])
        for i in range(n):
            y = y0+P*i
            for u0, u1 in ((6.3, 11.2), (21.3, 26)):
                banda(t.mid, f, color, u0, u1, y-.2, y+.85, -.25, .55)
                if i < 11 or i > 22:
                    persiana(t, f, u0-.55, u1+.35, y+2.5, 1.9)
            for u in (11.5, 16.1, 20.85):
                f.quad(('Concrete', 'd4d6d3'), u-.22, u+.22, y+1, y+2.45, .03, t.mid)
        # Glazed boxes that lean out beside the second balcony bay on seven storeys.
        for i in range(12, 19):
            y = y0+P*i
            banda(t.mid, f, ('Glass', '7f9aa6'), 26.05, 28.9, y+.2, y+2.6, 0, .95)
            for u in (26.05, 27, 27.95, 28.84):
                raya(f, MARCO, u+.03, y+.2, y+2.6, .07, .95)
            for v in (.2, 1.05, 2.53):
                junta(f, MARCO, 26.05, 28.9, y+v+.03, .07, .955)

    def lado(espejo):
        m = lambda u0, u1, W: (W-u1, W-u0) if espejo else (u0, u1)
        def delante(f):
            W = f.width
            esquinera(t, f, color, *m(0, 3.9, W), y0, alto, filas, 4, azul, tonos, 1 if espejo else -1)
            muro(t, f, color, *m(3.9, W, W), y0, alto, [col(*m(4.5, 5.2, W), 1), col(*m(7.1, 10.2, W), 4, pisos(y0, P, n, .9, 2.45), ('Glass', '4d5d66'), reveal=.7)])
            for i in range(n):
                y = y0+P*i
                u0, u1 = m(6.9, 10.35, W)
                banda(t.mid, f, color, u0, u1, y-.15, y+.92, -.1, .5)
                f.quad(('Concrete', 'd4d6d3'), *m(3.95, 4.45, W), y+1, y+2.45, .03, t.mid)
        def detras(f):
            W = f.width
            muro(t, f, color, 0, W, y0, bajo, [pila(pisos(y0, P, 26, .95, 2.35), *m(.9, 4.1, W), color, HUECO, None, 1, 1.5, tela=0),
                 col(*m(5, 5.5, W), 1, pisos(y0, P, 26, 1.3, 2)), col(*m(6.3, 8.3, W), 3, pisos(y0+5*P, P, 21, .25, 2.7), ('Glass', '6c9cc0'), trav=(.35,))])
            # The five lowest storeys stand out and end in a small terrace.
            u0, u1 = m(.3, W-.02, W)
            f.wall(color, u0, u1, y0, y0+5*P+.9, [(*m(.9, 4.6, W), y0+P*i+.95, y0+P*i+2.3) for i in range(5)]+[(*m(6, 8.2, W), y0+P*i+1, y0+P*i+2.4) for i in range(5)], .9, .25, part=t.core)
            for i in range(5):
                for a_, b_, c in ((.9, 4.6, 4), (6, 8.2, 3)):
                    ventana(t, f, *m(a_, b_, W), y0+P*i+1, y0+P*i+2.3, .6, azul, cols=c)
            for v in (u0, u1):
                q = [f.at(v, y0, .9), f.at(v, y0, 0), f.at(v, y0+5*P+.9, 0), f.at(v, y0+5*P+.9, .9)]
                t.core.face(color, *(q if v == u0 else reversed(q)))
            t.core.face(AZOTEA, *[f.at(u, y0+5*P, d) for u, d in ((u0, 0), (u1, 0), (u1, .9), (u0, .9))])
        return delante, detras

    (e1, e2), (o1, o2) = lado(False), lado(True)
    # Two halves with a dark slot between them; the street half is higher.
    bloque(t, color, eje, 0, L, -10.6, 0, y0, alto, sur, e1, None, o1, pretil=1)
    def espalda(f):
        liso(t, f, color, y0, bajo, pisos(y0, P, 26, 1, 2.45), (3, 9, 15, 21, 27, L-4), 2.4, azul)
    bloque(t, color, eje, .3, L-.3, -19.8, -11.3, y0, bajo, False, e2, espalda, o2, pretil=1)
    bloque(t, ('Concrete', '76817d'), eje, 1.4, L-1.4, -11.4, -10.5, y0, bajo, False, None, False, None, pretil=0)
    t.tapa(t.core, ('Concrete', '8f918c'), planta(eje, -.6, L+.6, -20.4, .3), deck+.4)
    # West end of the crown: the two highest storeys run over the slot, under one slab.
    def remate(f):
        w = f.width
        muro(t, f, color, 0, w, bajo, alto, [pila(pisos(bajo, P, 2, 1, 2.45), .5, 2.6, color, azul, MARCO, 2, tonos=tonos), pila(pisos(bajo, P, 2, .95, 2.35), 3.4, w-.5, color, HUECO, MARCO, 2, 1, tela=0)])
    bloque(t, color, eje, .2, 9.4, -16.8, -10.6, bajo, alto, False, None, None, remate, pretil=0)
    g = t.frente(eje.at(0, 0, -16.9)[:2], eje.at(0, 0, -.2)[:2])
    banda(t.core, g, color, 0, g.width, alto+.55, alto+1.05, -2, 1)
    # Crown: lower rail, plant room, and the raised glazed end under one sloping roof.
    for u0, u1, d0, d1 in ((0, 10, 0, 0),):
        g = t.frente(eje.at(0, 0, -.1)[:2], eje.at(10, 0, -.1)[:2])
        baranda(t, g, ALUMINIO, 0, 10, alto+1, 1, 0, 1.2)
        g = t.frente(eje.at(0, 0, -10.4)[:2], eje.at(0, 0, -.1)[:2])
        baranda(t, g, ALUMINIO, 0, g.width, alto+1, 1, 0, 1.2)
    bloque(t, ('Concrete', 'd9d4c4'), eje, 9.5, 17, -10.3, -3, alto, alto+5.3, pretil=0)
    lo, hi = alto+1, 133.4-z
    u0, u1, metal = 15.5, L+.5, ('Metal', '6c6f70')
    techo = [[eje.at(u, y, d) for u, y, d in ((u0, lo+s, -10.9), (u1, hi+s, -10.9), (u1, hi+s, .7), (u0, lo+s, .7))] for s in (0, .45)]
    t.core.face(metal, *techo[1])
    t.core.face(('Concrete', 'dfe0dd'), *reversed(techo[0]))
    for i in range(4):
        j = (i+1) % 4
        t.core.face(metal, techo[0][j], techo[0][i], techo[1][i], techo[1][j])
    for d, cara in ((-.2, 1), (-10.5, -1)):
        p = [eje.at(u, y, d) for u, y in ((L-.05, alto), (16.5, alto), (16.5, lo+.1), (L-.05, hi-.2))]
        t.core.face(color, *(p if cara > 0 else reversed(p)))
    g = t.frente(eje.at(L, 0, -.05)[:2], eje.at(L, 0, -10.55)[:2])
    muro(t, g, color, 0, g.width, alto, hi-.1, [pila([(alto+.9, hi-.7)], .5, 5.6, color, azul, MARCO, 5, trav=(.5,), tonos=tonos), pila([(alto+.9, hi-.7)], 6.9, 10.1, color, azul, MARCO, 3, trav=(.5,), tonos=tonos)])


def azurre(ref='w1568097260'):
    t = Torre(ref, 'Azurre 42')
    z, P, color = t.floor, 3.15, ('Concrete', 'e3e2dd')
    gris, claro = ('Concrete', 'b9b6ae'), ('Concrete', 'c9c6be')
    a0, a1, a2, a3 = [tuple(p) for p in t.ring[:4]]
    deck, y0, n = 36.7-z, 40.3-z, 21
    alto = y0+n*P
    verde, oscuro = ('Glass', '4f8f8c'), ('Glass', '3c4953')
    tonos = ('3c4953', '4c5d68', '5d7180', '6b8290')

    def cubierta(ciegos, apoyos, hondo=0):
        """Open car decks between blank panelled corners."""
        def dibujar(f):
            w, u0, u1 = f.width, *ciegos
            bandas = [(20.3, 21.75), (23.35, 24.8), (26.05, 27.5), (28.4, 29.9), (30.8, 32.6), (35.3, 36.7)]
            f.quad(('Concrete', '4b4845'), u0, u1, 20.3-z, deck, -4.5)
            for a, b in bandas:
                banda(t.core, f, gris, u0, u1, a-z, b-z, -4.5, -hondo, False, False)
                t.core.face(('Concrete', '55524e'), *[f.at(u, a-z, d) for u, d in ((u0, -hondo), (u1, -hondo), (u1, -4.5), (u0, -4.5))])
                junta(f, ('Concrete', '94918a'), u0, u1, a-z+.3, .05, -hondo)
            for u in apoyos:
                t.prisma(t.core, claro, planta(f, u-.35, u+.35, -1.5, -.8), t.base, deck-.1, False)
            for k in range(1, 7) if not hondo else ():
                u = u0+(u1-u0)*k/7
                f.quad(claro, u-.13, u+.13, 21.75-z, 23.35-z, -.15-hondo, t.mid)
            for a, b in ((0, u0), (u1, w)):
                if b-a > .1:
                    f.quad(gris, a, b, 20.3-z, deck)
                    for i in range(7):
                        junta(f, ('Concrete', '7f7d78'), a, b, 20.5-z+2.4*i, .05, 0, t.mid)
                    for i in range(1, int((b-a)/2.4)+1):
                        raya(f, ('Concrete', '8b8984'), a+2.4*i-.1, 20.3-z, deck, .04)
                    for v, k in ((a, -1), (b, 1)):
                        if u0 <= v <= u1:
                            q = [f.at(v, 20.3-z, -4.5), f.at(v, 20.3-z, 0), f.at(v, deck, 0), f.at(v, deck, -4.5)]
                            t.core.face(gris, *(q if k < 0 else reversed(q)))
        return dibujar

    def norte(f):
        f.quad(gris, 0, f.width, t.base, deck)
        for i in range(8):
            junta(f, ('Concrete', '7f7d78'), .05, f.width-.05, 20.5-z+2.1*i, .05, 0, t.mid)

    podio = orden([a0, a1, a2, a3])
    caras = {}
    for i, (p, q) in enumerate(zip(podio, podio[1:]+podio[:1])):
        caras[i] = (cubierta((6.7, 29.5), (13.5, 21.5)) if dist(p, a1) < .1 else cubierta((5.5, 25.75), (11.8, 18.6)) if dist(p, a2) < .1
                    else cubierta((14.3, 18.8), (), 1.6) if dist(p, a0) < .1 else norte)
    cuerpo(t, gris, podio, t.base, deck, caras, pretil=0)
    # Open ground storey: the decks stand over a set-back dark wall.
    t.tapa(t.core, gris, podio, 20.3-z, True)
    for f in t.contorno(orden(Polygon(podio).buffer(-3, join_style='mitre').exterior.coords)):
        f.quad(('Concrete', '56534f'), 0, f.width, t.base, 20.3-z)

    eje = t.frente(a1, a2)
    L, H = 30, 18.5
    f0 = t.frente(eje.at(1.5, 0, -4.4)[:2], eje.at(1.5+L, 0, -4.4)[:2])
    ys = [y0+P*i for i in range(n)]

    def col(u0, u1, cols, lo=.55, hi=2.6, rows=None, vidrio=oscuro, **k):
        return pila(rows or pisos(y0, P, n, lo, hi), u0, u1, color, vidrio, MARCO, cols, tonos=k.pop('tonos', tonos), **k)

    forro = ('Concrete', 'bdbab3')

    def fondo(u0, u1, cols, vidrio=oscuro, **k):
        return pila(pisos(y0, P, n, .12, 2.7), u0, u1, forro, vidrio, MARCO, cols, 1.3, tonos=k.get('tonos', tonos))

    sombra = ('39424a', '485159', '2f363b', '545e66')

    def sur(f):
        muro(t, f, color, 0, L, y0, alto, [col(.4, 6.3, 4, .2, 2.75, trav=(.35,)), fondo(7.1, 11.3, 3), col(12, 15.3, 4, .2, 2.75, trav=(.35,)),
                                           *[col(u, u+.95, 1, 1.15, 2.45) for u in (17.4, 19.3, 21.9, 24.1, 27.6)]])
        for y in ys:
            banda(t.mid, f, color, 0, 7, y-.25, y+.06, 0, .25)
            verja(t, f, 7.1, 11.3, y+.12, -.08)
        for u in (6.7, 11.65, 16):
            banda(t.core, f, color, u-.22, u+.22, y0, alto, 0, .3, True, False)
        # Box that stands out over the three highest storeys at the west corner.
        banda(t.core, f, color, 0, 6.5, alto-2.9*P, alto+1, 0, 1)
        for i in range(3):
            f.quad(oscuro, .6, 5.9, alto-2.9*P+.6+P*i, alto-2.9*P+2.5+P*i, 1.04, t.mid)
            for k in range(5):
                raya(f, MARCO, .6+1.325*k, alto-2.9*P+.6+P*i, alto-2.9*P+2.5+P*i, .07, 1.05)

    def este(f):
        w = f.width
        k = w/16.7
        muro(t, f, color, 0, w, y0, alto, [fondo(2.3*k, 4.4*k, 2, verde, tonos=('4f8f8c', '62a19c', '3c4953')), col(4.9*k, 7.1*k, 3, .2, 2.75, trav=(.35,)),
                                           fondo(8.8*k, 12.2*k, 4, verde, tonos=('4f8f8c', '62a19c', '3f7774')), col(12.9*k, 15.9*k, 4, .2, 2.75, trav=(.35,))])
        for u in (7.9*k, 12.55*k, 16.35*k):
            banda(t.core, f, color, u-.28, u+.28, y0, alto+.6, 0, .6, True, False)
        for y in ys:
            banda(t.mid, f, color, -.1, 4.6*k, y-.28, y+.02, 0, .95)
            banda(t.mid, f, ('Concrete', 'dcdad4'), 0, 2*k, y+.02, y+1, 0, .6)
            verja(t, f, 2.3*k, 4.4*k, y+.12, -.08, tono=('Glass', '86b5ad'))
            verja(t, f, 8.8*k, 12.2*k, y+.12, -.08, tono=('Glass', '86b5ad'))

    def nor(f):
        muro(t, f, color, 0, L, y0, alto, [col(1.5, 2.3, 1, .6, 2.6), fondo(4.7, 7.5, 2), col(8.5, 9.3, 1, .9, 2.6), fondo(12, 14.8, 3), fondo(15.1, 18, 3),
                                           col(19.7, 20.6, 1, .8, 2.5), pila([(y0, alto)], 21.6, 23.1, color, ('Concrete', 'a5a39d'), None, 1, 1.4, tela=0),
                                           col(23.7, 24.4, 1, .8, 2.5), fondo(25.3, 28.2, 3)])
        for y in ys:
            banda(t.mid, f, color, 4.5, 7.6, y-.22, y+.06, 0, 1.15)
            baranda(t, f, MARCO, 4.5, 7.6, y+.06, .95, 1.12, 1.5)
            for u0, u1 in ((9.4, 11.8), (2.5, 4.3)):
                banda(t.mid, f, ('Concrete', 'dcdad4'), u0, u1, y+.05, y+1.05, 0, .3)
            for u0, u1 in ((12, 14.8), (15.1, 18), (25.3, 28.2)):
                baranda(t, f, MARCO, u0, u1, y+.12, .95, -.08, 1.4)

    def oeste(f):
        w = f.width
        k = w/20
        muro(t, f, color, 0, w, y0, alto, [col(1.3*k, 2*k, 1, .8, 2.5), fondo(2.8*k, 8.9*k, 4, tonos=sombra), col(9.9*k, 10.6*k, 1, .9, 2.5), fondo(12.6*k, 18.9*k, 3, HUECO, tonos=None)])
        for u in (2.4*k, 9.4*k, 11.6*k, 19.5*k):
            banda(t.core, f, color, u-.25, u+.25, y0, alto, 0, .3, True, False)
        for y in ys:
            for u0, u1 in ((2.8*k, 8.9*k), (12.6*k, 18.9*k)):
                baranda(t, f, MARCO, u0, u1, y+.12, .95, -.08, 1.5)

    bloque(t, color, f0, 0, L, -H, 0, y0, alto, sur, este, nor, oeste, pretil=1, piso=True)
    # Open transfer storey between the car decks and the first apartments.
    bloque(t, ('Concrete', '5b5854'), f0, 3, L-3, -H+3, -3, deck, y0, pretil=0)
    for u in (.3, 7, 15, 22, L-1.1):
        for d in (-H+.1, -.9):
            t.prisma(t.core, claro, planta(f0, u, u+.8, d, d+.8), deck, y0, False)
    bloque(t, color, f0, 9, 21, -13.5, -7, alto, alto+4.6, pretil=.3)
    bloque(t, color, f0, 1.5, 7, -H+1.2, -H+7.5, alto, alto+2.6, pretil=.3)


def altamira(ref='w1315716958'):
    t = Torre(ref, 'Altamira Residences')
    z, P, color = t.floor, 2.85, ('Concrete', 'ecebe7')
    p0, p1, p2, _, p4 = t.ring
    deck, y0, n = 35.1-z, 39.7-z, 23
    alto = y0+n*P
    teal, tonos = ('Glass', '5aa39b'), ('5aa39b', '6fb5ab', '4b8a88', '46606d', '7cbdb2')
    pardo, osc = ('Concrete', '9b8f84'), ('Glass', '46535a')
    suelo = [p0, p1, (p2[0], p2[1]), p4]
    podio = orden(suelo)

    def base(f):
        w = f.width
        oriente, sur = f.n[0] > .7, f.n[1] > .7
        huecos = [(1.2, 10, 33.2-z, 34.5-z), (10.4, 19, 33.2-z, 34.5-z)] if oriente else [(.6, 7.5, 33.2-z, 34.5-z)] if sur else []
        f.wall(color, 0, w, t.base, deck, huecos, 0, .8, part=t.core)
        for h in huecos:
            f.quad(HUECO, *h, -.8)
        if oriente or sur:
            for i in range(1, 5):
                junta(f, ('Concrete', 'd5d3cc'), .1, w-.1, 2.9*i+.6, .05, 0, t.mid)
            banda(t.core, f, color, 0, w, deck-.55, deck, 0, .7)
            for i in range(round(w/1.9)+1):
                raya(f, MARCO, min(w-.05, 1.9*i+.05), deck, deck+1.15, .07, .72)
        verja(t, f, 0, w, deck, .68 if oriente or sur else 0, alto=1.15, tono=('Glass', 'b9d6d0'))
    cuerpo(t, color, podio, t.base, deck, {i: base for i in range(4)}, ('Concrete', 'b8b2a6'), pretil=0)

    eje = t.frente(p0, p4)
    ys = [y0+P*i for i in range(n)]
    filas = pisos(y0, P, n, .1, 2.45)

    def col(u0, u1, cols=2, rows=None, vidrio=teal, fondo=color, **k):
        return pila(rows or filas, u0, u1, fondo, vidrio, MARCO, cols, tonos=k.pop('tonos', tonos), **k)

    def sur(f):
        w = f.width
        muro(t, f, color, 0, w, deck, alto, [col(.15, 3.9, 4, trav=(.35,)), col(4.4, 7, 2, None, osc, reveal=1.2, tonos=None), col(9, 10.4, 2, pisos(y0, P, n, .5, 2.4), osc, pardo),
                                             col(12.2, 12.9, 1, pisos(y0, P, n, 1.2, 1.9), osc, pardo, reveal=.25)])
        for y in ys:
            banda(t.mid, f, color, -.1, 4.1, y-.25, y+.05, 0, .35)
            banda(t.mid, f, color, 4.3, 7.1, y-.2, y+.95, -.1, .5)
        f.quad(color, 8.95, 10.45, y0+15*P-.5, y0+15*P+.45, .05, t.mid)
        banda(t.core, f, color, 7.3, w+.35, alto+.3, alto+1.6, -2, .9)
        banda(t.mid, f, color, -.3, 4.3, alto-.1, alto+.5, 0, .6)

    def sur_este(f):
        w = f.width
        muro(t, f, color, 0, w, deck, alto, [col(.7, 2, 2, pisos(y0, P, n, .15, 2.5), osc, pardo), col(2.7, 4.8, 2, None, osc, reveal=1.2, tonos=('6fb5ab', '46535a')), col(5, w-.15, 2, None, osc, reveal=1.2, tonos=None)])
        for y in ys:
            banda(t.mid, f, color, 2.55, 4.9, y-.2, y+.95, -.1, .55)
            banda(t.mid, f, color, 4.9, w, y-.2, y, -.1, .95)
            verja(t, f, 4.95, w, y, .92)
        f.quad(color, .65, 2.05, y0+15*P-.5, y0+15*P+.45, .05, t.mid)

    def ciega(f):
        # Blank end wall, with a brown strip of small windows in the slot.
        w = f.width
        muro(t, f, pardo, 0, 1.9, y0, alto, [col(.5, 1.1, 1, pisos(y0, P, n, 1, 2), osc, pardo, tonos=None)])
        f.quad(color, 1.9, w, y0, alto)
        banda(t.core, f, color, 1.2, w+.5, alto+.2, alto+1.4, -1, .5)

    def nor_este(f):
        w = f.width
        muro(t, f, color, 0, w, y0, alto, [col(.25, 7, 4, None, HUECO, ('Concrete', 'a59c92'), reveal=1.5, tonos=('3f474b', '4b6a69', '34393c')), col(7.6, w-.1, 7, pisos(y0, P, n, .08, 2.55), trav=(.35,))])
        for y in ys:
            banda(t.mid, f, color, .1, 7.05, y-.22, y+.98, -.12, .25)
            banda(t.mid, f, color, 7.35, w+.9, y-.24, y+.02, 0, .35)
        banda(t.core, f, color, 7.1, 7.5, y0-.4, alto, 0, .4, True)
        banda(t.core, f, color, -.4, w+.9, alto-.05, alto+.55, 0, .55)

    def punta(f):
        # Balcony corner with glass rails on the north end.
        w = f.width
        muro(t, f, color, 0, w, y0, alto, [col(.1, 3.3, 3, None, teal, reveal=.3), col(4.6, 5.8, 1, pisos(y0, P, n, .3, 2.5), osc, pardo), col(6.6, w-.1, 2, None, HUECO, reveal=1.4, tonos=None)])
        for y in ys:
            banda(t.mid, f, color, -.35, 3.6, y-.24, y+.02, 0, 1.5)
            verja(t, f, -.3, 3.6, y+.02, 1.47, lados=1.4)
            banda(t.mid, f, pardo, 6.5, w, y-.2, y+.95, -.1, .2)
        banda(t.core, f, color, 3.6, 4.2, y0-.3, alto, 0, 1.5, True)

    def costado(f):
        w = f.width
        muro(t, f, color, 0, w, deck, alto+1.9, [col(1.4, 2.4, 1, pisos(y0, P, n, .2, 2.5), osc, pardo)])

    def norte(f):
        # Tall white frame around two mirrored bays, cut by one deep band.
        w = f.width
        corte, medio = y0+15*P, w/2
        bajas, altas = pisos(y0, P, 15, .12, 2.5), pisos(corte+.5, P, 7, .12, 2.5)
        bahias = [(1, medio-.35), (medio+.35, w-1)]
        muro(t, f, color, 0, w, deck, alto+2.3, [pila([(y0, corte-.5)], *b, color, pardo, None, 1, .8, tela=0) for b in bahias]+[pila([(corte+.5, alto+.8)], *b, color, pardo, None, 1, .8, tela=0) for b in bahias])
        for k, (a, b) in enumerate(bahias):
            for s, e in bajas+altas:
                for u0, u1, c in ((0, 2.6, 2), (4.9, 7, 2)) if not k else ((b-a-2.6, b-a, 2), (b-a-7, b-a-4.9, 2)):
                    u1 = min(u1, b-a)
                    ventana(t, f, a+u0, a+u1, s, e, -.78, ('Glass', rng.choice(tonos)), cols=c)
                banda(t.mid, f, color, a, b, s-.34, s-.1, -.8, -.1, False)
                u0, u1 = (a+4.6, b) if not k else (a, b-4.6)
                banda(t.mid, f, color, u0, u1, s-.3, s-.1, -.8, .75)
                verja(t, f, u0, u1, s-.1, .72, 'macizo' if s < y0+6*P and k == 0 else 'vidrio', .95, tono=color if s < y0+6*P and k == 0 else None)

    sombra = dict(techo=('Concrete', 'b3b0a8'))
    bloque(t, color, eje, .9, 18.3, -14.2, -6.8, deck, alto, sur, sur_este, False, None, pretil=0, **sombra)
    def ladrillo(f):
        liso(t, f, ('Concrete', '7b7169'), deck, alto-.4, pisos(y0, P, n, 1, 2), (1.4,) if f.width < 8 else (1.2, f.width-1.4), .7, osc)
    bloque(t, pardo, eje, 1.6, 16.4, -30.5, -14, deck, alto-.4, False, ladrillo, False, None, pretil=.8)
    bloque(t, color, eje, 16.3, 25.7, -29.6, -16, y0, alto, ciega, nor_este, punta, False, pretil=.9, piso=True, **sombra)
    bloque(t, color, eje, 1.2, 17.9, -34.8, -28.5, deck, alto, False, costado, norte, None, pretil=0, **sombra)
    t.tapa(t.core, color, planta(eje, 1, 18.1, -35, -33), alto+2.3)
    t.tapa(t.mid, color, planta(eje, 1, 18.1, -35, -33), alto+1.9, True)
    bloque(t, ('Concrete', 'a79c90'), eje, 8.5, 14.5, -21.5, -15.5, alto-.4, alto+3.6, pretil=.3)
    for u, d in ((20.4, -18), (23.6, -27)):
        t.prisma(t.core, color, planta(eje, u, u+1.3, d-1.3, d), deck, y0, False)


def gardens(ref='w382537471'):
    t = Torre(ref, 'Bella Vista Gardens')
    z, P = t.floor, 2.82
    color, azul, marco = ('Concrete', 'eceae6'), ('Concrete', 'a3acb6'), ('Metal', 'dfe1df')
    teja, vidrio = ('Concrete', '67686c'), ('Glass', '46535c')
    tonos = ('46535c', '5d6d78', '74858f', '39444b')
    deck, n = 34-z, 14
    y0, alto = deck+.15, deck+.15+n*P
    p0, p1, p2, p3 = t.ring
    calle = t.frente(p1, p0)
    w = calle.width

    def podio(f):
        # Three open car decks: planters, columns, arches, and a zigzag terrace edge.
        # The side walls are not square to the street, so the deck ends follow them.
        def fin(q, d):
            x, zz = q[0]-f.p[0], q[1]-f.p[1]
            u, v = x*f.a[0]+zz*f.a[1], x*f.n[0]+zz*f.n[1]
            return u*d/v if q is p2 else w-(w-u)*d/v
        e0, e1, g0, g1 = fin(p2, -6.5)+.03, fin(p3, -6.5)-.03, fin(p2, -.5)+.03, fin(p3, -.5)-.03
        f.quad(('Concrete', '3e3d3b'), e0, e1, t.base, deck-.9, -6.5)
        hondos = [(24.2-z, 25.1-z), (28.4-z, 29.1-z)]
        for a, b in [*hondos, (deck-1, deck)]:
            # Dark undersides: the decks are deep and open only to the street.
            banda(t.core, f, color, 0, w, a+.02, b, -.5, 0)
            t.core.face(('Concrete', '6c6a66'), *[f.at(u, a, d) for u, d in ((.03, 0), (w-.03, 0), (e1, -6.5), (e0, -6.5))])
            t.core.face(('Concrete', '77746e'), *[f.at(u, b, d) for u, d in ((e0, -6.5), (e1, -6.5), (g1, -.5), (g0, -.5))])
        pasos = [(0, 8, 0), (8, 17.5, .7), (17.5, 26.5, 0), (26.5, 36, .7), (36, 46, 1.2), (46, 56, .5), (56, 65, .9), (65, w, .2)]
        for u0, u1, d in pasos:
            for a, b in hondos:
                banda(t.mid, f, color, u0, u1, a, b, 0, d+.25)
            banda(t.mid, f, color, u0, u1, deck-.9, deck, .3, d+.75)
            balaustre(t, f, color, u0, 28.6 if u0 == 26.5 else u1, deck, d+.72, 1.1)  # the rail stops past the west tower
        columnas = [.5, 6.2, 11.9, 17.6, 23.3, 28.5, 36.6, 41.6, 47.5, 53.4, 59.3, 65.2, w-.6]
        piel = ('Concrete', '9aa3ad')
        for u in columnas:
            t.core.post(piel, f.at(u, 0, -.5)[:2], f.at(u, 0, -.5)[:2], z+t.base, z+deck-.95, .4, .4, 8)
        # Flat arches under the terrace, seen from the street.
        for a, b in zip(columnas, columnas[1:]):
            top, r, k = deck-1, (b-a)/2-.3, 6
            m = (a+b)/2
            curva = [(m-r*cos(pi*i/k), top-1.45+1.15*sin(pi*i/k)) for i in range(k+1)]
            for (u, y), (v, s) in zip(curva, curva[1:]):
                t.mid.face(color, *[f.at(*c, -.25) for c in ((v, s), (u, y), (u, top), (v, top))])
            t.mid.face(color, *[f.at(*c, -.25) for c in ((a+.3, top-1.45), (a, top-1.45), (a, top), (a+.3, top))])
            t.mid.face(color, *[f.at(*c, -.25) for c in ((b, top-1.45), (b-.3, top-1.45), (b-.3, top), (b, top))])
        # Hanging greenery of the lowest planter and sparse plants above.
        for u0, u1, d in pasos:
            if 30 < u0 < 40:
                continue
            m = round((u1-u0)/.55)
            for i in range(m):
                u = u0+(u1-u0)*(i+.5)/m
                s, c = .35+.4*rng.random(), rng.choice(('5d7a35', '6d8a3c', '4c6a30', '7d9443'))
                y = 25.1-z+.1
                t.near.face(('Foliage', c, 'leaf'), *[f.at(u+a*.45, y+b*s-.1, d+.3+e) for a, b, e in ((1, -.7, .08), (-1, -.7, .08), (-1, .8, -.12), (1, .8, -.12))], uv=[(.9, 0), (0, 0), (0, .9), (.9, .9)])
                if rng.random() < .3:
                    t.near.face(('Foliage', c, 'leaf'), *[f.at(u+a*.22, 29.1-z+.2+b*.3, d+.1) for a, b in ((1, -1), (-1, -1), (-1, 1), (1, 1))], uv=[(.5, 0), (0, 0), (0, .5), (.5, .5)])
            f.quad(('Foliage', '5d7a35'), u0, u1, 24.5-z, 25.2-z, d+.27, t.mid)
        # Entrance with a booth under a small tiled roof, as the south photo shows.
        caseta = planta(f, 41.3, 46.6, .2, 3.4)
        t.prisma(t.core, ('Concrete', 'dcdedb'), caseta, t.base, .9, False)
        t.prisma(t.core, ('Glass', '39444b'), planta(f, 41.5, 46.4, .4, 3.2), .9, 2, False)
        a, b = [(*p, z+2) for p in planta(f, 40.8, 47.1, -.1, 3.9)], f.at(43.9, 3.3, 1.8)
        for i in range(4):
            t.core.face(('Concrete', 'a5604a'), a[i], a[(i+1) % 4], b)
        t.core.face(color, *reversed(a))
        for u in range(5):
            raya(t.frente(caseta[0], caseta[1]), marco, .25+1.2*u, .9, 2, .08, -.18)

    ring = orden(t.ring)
    lados = {i: podio for i, p in enumerate(ring) if dist(p, p1) < .1}
    def muro_bajo(f):
        f.quad(color, 0, f.width, t.base, deck)
    cuerpo(t, color, ring, t.base, deck, {i: lados.get(i, muro_bajo) for i in range(4)}, ('Concrete', 'b0a99c'), pretil=0)

    salientes = [(1, 2), (5, 8), (10, 13)]
    def shaft(u0):
        eje = t.frente(calle.at(u0, 0, -2.4)[:2], calle.at(u0+20, 0, -2.4)[:2])
        W, ys = 20, [y0+P*i for i in range(n)]
        def frente(f):
            bahias = [(4.9, 9.2, 1), (11.3, 18.1, 2)]
            filas = pisos(y0, P, n, .95, 2.35)
            muro(t, f, color, 0, W, y0, alto, [pila(filas, 2.5, 4, azul, vidrio, marco, 2, tonos=tonos), pila(filas, 18.5, 19.6, azul, vidrio, marco, 2, tonos=tonos),
                 pila(pisos(y0, P, n, .1, 2.4), 9.5, 11, color, HUECO, marco, 1, .8), *[pila(pisos(y0, P, n, .12, 2.5), a, b, color, vidrio, marco, 3*k+1, 1, tonos=tonos) for a, b, k in bahias]])
            for a, b in ((0, 2.5), (4, 4.55), (19.6, W)):
                f.quad(azul, a, b, y0, alto, .02, t.core)
            for a, b in ((2.5, 4), (18.5, 19.6)):
                for y in ys:
                    f.quad(azul, a, b, y-.45, y+.95, .02, t.mid)
            for i, y in enumerate(ys):
                fuera = any(a <= i < b for a, b in salientes)
                banda(t.mid, f, color, 9.25, 11.25, y-.15, y+.02, 0, 1.15)
                balaustre(t, f, color, 9.3, 11.2, y+.02, 1.1, .9, .3) if i else None
                for a, b, k in bahias:
                    if fuera:
                        banda(t.mid, f, color, a-.25, b+.25, y-.3, y+.05, 0, 1.75)
                        balaustre(t, f, color, a-.2, b+.2, y+.05, 1.7)
                        for u in [a-.1, b-.2]+([(a+b)/2-.15] if k > 1 else []):
                            banda(t.mid, f, color, u, u+.3, y, y+P-.25, 1.35, 1.65)
                        if i == 12:
                            # Arched lintel under the highest canopy.
                            m = [(a, b)] if k == 1 else [(a, (a+b)/2), ((a+b)/2, b)]
                            for c, e in m:
                                r, q = (e-c)/2-.2, 5
                                arc = [((c+e)/2-r*cos(pi*j/q), y+1.7+.75*sin(pi*j/q)) for j in range(q+1)]
                                for (u, v), (s, x) in zip(arc, arc[1:]):
                                    t.mid.face(color, *[f.at(*p_, 1.6) for p_ in ((s, x), (u, v), (u, y+P-.2), (s, y+P-.2))])
                    else:
                        # Grey-blue spandrels between white posts.
                        f.quad(azul, a, b, y+.12, y+1.05, -.35, t.mid)
                        banda(t.mid, f, color, a, b, y-.25, y+.1, -1, .12)
                        for j in range(1, k+2):
                            raya(f, color, a+(b-a)*j/(k+1), y, y+P-.2, .22, -.2, t.mid) if j < k+1 else None
            for a, b in salientes:
                for u0_, u1_, k in bahias:
                    tejadillo(t, f, teja, u0_-.2, u1_+.2, y0+P*b-.25, 1.7)
                    if a:
                        for u in (u0_-.1, u1_-.2):
                            # Corbels below the lowest projecting storey.
                            v = y0+P*a-.3
                            q = [f.at(u+.15, v, 0), f.at(u+.15, v-1.2, 0), f.at(u+.15, v, 1.5)]
                            t.near.face(color, *q)
                            t.near.face(color, *reversed(q))
        def costado(espejo):
            def dibujar(f):
                D = f.width
                m = lambda a, b: (D-b, D-a) if espejo else (a, b)
                f0, f1 = m(0, 10.2)
                fila, chica = pisos(y0, P, n, .15, 2.3), pisos(y0, P, n, 1.35, 1.95)
                muro(t, f, color, f0, f1, y0, alto, [pila(fila, *m(3.7, 4.7), color, vidrio, marco, 1, tonos=tonos), pila(chica, *m(6.1, 6.6), color, HUECO, marco, 1), pila(chica, *m(7.9, 8.4), color, HUECO, marco, 1)])
                f.quad(azul, *m(0, 3), y0, alto, .02)
                bajo = alto-P
                f0, f1 = m(15.4, D)
                fila, chica = fila[:-1], chica[:-1]
                muro(t, f, color, f0, f1, y0, bajo, [pila(fila, *m(D-4.7, D-3.7), color, vidrio, marco, 1, tonos=tonos), pila(chica, *m(16.8, 17.3), color, HUECO, marco, 1), pila(chica, *m(18.6, 19.1), color, HUECO, marco, 1)])
                f.quad(azul, *m(D-3, D), y0, bajo, .02)
                for i, y in enumerate(ys):
                    for a, b in (m(3.2, 5.5), m(D-5.5, D-3.2))[:1 if i == n-1 else 2]:
                        banda(t.mid, f, color, a, b, y-.18, y+.42, 0, 1.15)
                        baranda(t, f, marco, a+.05, b-.05, y+.42, .5, 1.12, .5)
            return dibujar
        def hueco(f):
            D = f.width
            muro(t, f, azul, 0, D, y0, alto-P, [pila(pisos(y0, P, n-1, 1, 2.3), .3, D-.3, azul, vidrio, marco, 5, tonos=tonos)])
        def atras(f):
            liso(t, f, color, y0, alto-P, pisos(y0, P, n-1, .95, 2.35), (3.3, 7.5, 12.5, 16.7), 1.7, vidrio)
        der, izq = costado(False), costado(True)
        bloque(t, color, eje, 0, W, -10.2, 0, y0, alto, frente, lambda f: trozo(f, der, 0), None, lambda f: trozo(f, izq, 14.8), pretil=0)
        bloque(t, color, eje, 0, W, -25, -15.4, y0, alto-P, None, lambda f: None, atras, lambda f: None, pretil=.8)
        bloque(t, azul, eje, 2.4, W-2.4, -15.4, -10.2, y0, alto-P, False, hueco, False, hueco, pretil=.5)
        # Penthouse storey, flat white eave and the lift tower.
        bloque(t, color, eje, 0, W, -10.2, 0, alto, alto+.01, False, False, False, False, pretil=0)
        banda_alta = planta(eje, -.9, W+.9, -11, .9)
        t.prisma(t.core, color, banda_alta, alto, alto+1)
        bloque(t, color, eje, 6.5, 13.5, -14, -9, alto-P, alto+4.6, pretil=.3)
    def trozo(f, hacer, salto):
        """The side drawing spans both wings, so it starts from the full depth."""
        g = t.frente(f.at(-salto, 0)[:2], f.at(25-salto, 0)[:2])
        hacer(g)
    shaft(7.4)
    shaft(48.2)


def panorama(ref='w179213729'):
    t = Torre(ref, 'Panorama')
    z, P, n = t.floor, 2.88, 20
    color, losa, blanco = ('Concrete', 'd8d0bd'), ('Concrete', 'f1eee6'), ('Metal', 'f0f0ec')
    vidrio, tonos = ('Glass', '49565b'), ('49565b', '5d6b6f', '6d7f80', '3a4447')
    c = [tuple(p) for p in t.ring]
    y0 = 49-z
    alto = y0+n*P
    ys = [y0+P*i for i in range(n)]
    ring = orden(c)
    hondo = dict(reveal=.9, tonos=tonos)

    def terraza(f, a=0, b=None, doblar=0, nicho=None):
        w = f.width
        b = b or w
        vanos = max(2, round((b-a)/4))
        ancho = (b-a)/vanos
        muro(t, f, color, 0, w, t.base, alto, [pila(pisos(y0, P, n, .1, 2.4), a+ancho*i+.12, a+ancho*(i+1)-.12, color, vidrio, MARCO, 3, **hondo) for i in range(vanos)]
             + ([pila([(y0, alto)], *nicho, color, HUECO, None, 1, 1.9, tela=0)] if nicho else []))
        for i, y in enumerate(ys):
            u1 = b+doblar
            banda(t.mid, f, losa, a-.15, u1, y-.3, y+.04, 0, 1.6)
            baranda(t, f, MARCO, a-.1, u1-.05, y+.04, 1, 1.55, .5)
            banda(t.mid, f, blanco, a-.12, u1, y+.96, y+1.1, 1.5, 1.6)
            if rng.random() < .14:
                # Roll-down awnings seen on some storeys.
                u = a+rng.choice((0, .5))*(b-a)
                f.quad(('Concrete', rng.choice(('4c6461', '5c5f60', '4a5560'))), u+.1, u+(b-a)*.45, y+1.1, y+2.45, 1.5, t.mid)
        banda(t.core, f, losa, a-.15, b+doblar, alto-.3, alto+.5, 0, 1.6)

    def sur_este(f):
        terraza(f, b=f.width-.8)

    def sur_este2(f):
        # A dark recess parts the two balcony runs; its small slabs stay behind the front line.
        terraza(f, a=2, doblar=1.6, nicho=(0, 1.75))
        for i, y in enumerate(ys):
            banda(t.mid, f, losa, 0, 1.75, y-.25, y+.04, -1.9, -.3)
            if rng.random() < .25:
                f.quad(('Glass', '8fa3a3'), .1, 1.65, y+.1, y+2.4, -.4, t.mid)

    def quiebre(f):
        f.quad(color, 0, f.width, t.base, alto)
        for y in ys:
            f.quad(vidrio, .2, f.width-.2, y+1, y+2.2, .03, t.mid)

    def nor_este(f):
        w = f.width
        muro(t, f, color, 0, w, t.base, alto, [pila(pisos(y0, P, n, .1, 2.4), u0, u1, color, vidrio, MARCO, 2, **hondo) for u0, u1 in ((2.7, 4.8), (6.6, 9), (11, 13.6))])
        for y in ys:
            banda(t.mid, f, losa, 2.3, 14.2, y-.3, y+.04, 0, 1.3)
            baranda(t, f, MARCO, 2.4, 14.1, y+.04, 1, 1.25, .9)
            banda(t.mid, f, losa, 15.8, w, y-.3, y+.95, 0, 1.4)

    def plano(f):
        w = f.width
        if w < 4:
            f.quad(color, 0, w, t.base, alto)
        else:
            k = max(1, round(w/4.5))
            liso(t, f, color, t.base, alto, pisos(y0, P, n, .95, 2.35), [w*(i+.5)/k for i in range(k)], 1.8, vidrio)

    caras = {}
    for i, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
        es = lambda a, b: dist(p, c[a]) < .1 and dist(q, c[b]) < .1
        caras[i] = sur_este if es(7, 6) else quiebre if es(6, 5) else sur_este2 if es(5, 4) else nor_este if es(4, 3) else plano
    cuerpo(t, color, ring, t.base, alto, caras, pretil=1)


def cenit(ref='w179213722'):
    t = Torre(ref, 'El Cenit')
    z, P, n = t.floor, 2.74, 22
    color, banda_ = ('Concrete', 'ddd8ca'), ('Concrete', 'b9b0a0')
    vidrio, tonos = ('Glass', '39434a'), ('39434a', '4c5a63', '69808f', '2f373c', '56666f')
    c = [tuple(p) for p in t.ring]
    ring = orden(c)
    y0 = 110.3-z-n*P
    alto = y0+n*P
    ys = [y0+P*i for i in range(n)]
    bajos = 11  # storeys with the second bay, which ends well below the roof

    def sur(f):
        w = f.width
        muro(t, f, color, 0, w, t.base, alto, [pila(pisos(y0, P, n, .55, 2.35), .2, 2.9, banda_, vidrio, MARCO, 3, .35, tonos=tonos), pila(pisos(y0, P, n, 1.05, 1.95), 3.7, 4.25, color, vidrio, MARCO, 1),
                                               pila(pisos(y0, P, n, 1.05, 1.95), 5, 5.55, color, vidrio, MARCO, 1), pila(pisos(y0, P, n, .55, 2.35), 6.6, w-.25, banda_, vidrio, MARCO, 5, .35, tonos=tonos)])
        for i, y in enumerate(ys):
            banda(t.mid, f, banda_, 0, 3.05, y-.3, y+.1, 0, .4)
            banda(t.mid, f, banda_, 6.3, w, y-.3, y+.1, 0, .4)
            banda(t.near, f, color, 3.6, 5.65, y+.93, y+1.03, 0, .1)
            if rng.random() < .25:
                aire(t, f, 6.8+rng.random()*3, y+.12, .02)
        # Glazed polygonal bay of the lower storeys.
        bahia = [f.at(u, 0, d)[:2] for u, d in ((-.3, -2), (-2.2, -2), (-2.2, .7), (-.7, 2.1), (4.3, 2.1), (5.9, .8), (5.9, 0))]
        mirador(bahia, 0, bajos, True)

    def mirador(puntos, a, b, tapa, abiertos=()):
        """Bay with bands that step out at every storey and glazing of four panes."""
        lo, hi = y0+P*a, y0+P*b
        for k, (p, q) in enumerate(zip(puntos, puntos[1:])):
            g = t.frente(p, q)
            if g.width < .3:
                continue
            g.quad(vidrio, 0, g.width, lo-.3, hi)
            m = max(1, round(g.width/.95))
            for i in range(a, b):
                y = y0+P*i
                banda(t.mid, g, banda_, -.08, g.width+.08, y-.32, y+.32, 0, .32)
                if i in abiertos:
                    # Balconies left open, with a solid parapet.
                    g.quad(HUECO, .05, g.width-.05, y+.3, y+P-.3, .03, t.mid)
                    banda(t.mid, g, color, -.08, g.width+.08, y+.32, y+1.15, .2, .32)
                    continue
                if i > a+1 and rng.random() < .55:
                    f_ = ('Glass', rng.choice(tonos))
                    g.quad(f_, .05, g.width-.05, y+.5, y+2.3, .04, t.near)
                for j in range(m+1):
                    raya(g, MARCO if rng.random() < .7 else ACERO, min(g.width-.05, max(.05, g.width*j/m)), y+.5, y+P-.3, .06, .05)
                junta(g, MARCO, 0, g.width, y+1.25, .05, .06)
        if tapa:
            t.tapa(t.core, banda_, puntos, hi+.25)
            t.tapa(t.core, banda_, puntos, lo-.3, True)
            for p, q in zip(puntos, puntos[1:]):
                g = t.frente(p, q)
                g.quad(banda_, 0, g.width, hi, hi+.25)

    def norte(huecos):
        # Two blocks and a groove between them, as the far view from the north shows.
        def dibujar(f):
            muro(t, f, color, 0, f.width, t.base, alto, [pila(pisos(y0, P, n, lo, 2.25), u0, u1, color, vidrio, MARCO, c, tonos=tonos) for u0, u1, c, lo in huecos])
            for y in ys:
                banda(t.mid, f, banda_, 0, f.width, y-.16, y+.02, 0, .12)
        return dibujar

    def nor_este(f):
        # Seen whole in 2014: glazed balconies, then two window stacks and a blank end.
        w = f.width
        muro(t, f, color, 0, w, t.base, alto, [pila(pisos(y0, P, n, .5, 2.4), .4, 6.6, banda_, vidrio, MARCO, 5, .5, tonos=tonos), pila(pisos(y0, P, n, .95, 2.15), 8.1, 9.5, color, vidrio, MARCO, 2, tonos=tonos),
                                               pila(pisos(y0, P, n, .8, 2.2), 10.9, 13.1, color, vidrio, MARCO, 2, tonos=tonos)])
        for y in ys:
            banda(t.mid, f, banda_, 0, 6.8, y-.25, y+.3, 0, .3)
            banda(t.mid, f, banda_, 6.8, w, y-.16, y+.02, 0, .12)
            if rng.random() < .3:
                aire(t, f, 11+rng.random(), y+.1, .02)

    def plano(f):
        w = f.width
        k = max(1, round(w/4))
        liso(t, f, color, t.base, alto, pisos(y0, P, n, .8, 2.3), [w*(i+.5)/k for i in range(k)], 1.8, vidrio)

    def ala(f):
        # North-west wing: its highest storey is glazed from side to side.
        w, filas = f.width, pisos(y0, P, n-1, .8, 2.25)
        muro(t, f, color, 0, w, t.base, alto, [pila(filas, .7, 2.6, color, vidrio, MARCO, 2, tonos=tonos), pila(filas, 4, 7.3, color, vidrio, MARCO, 4, tonos=tonos)], huecos=[(.3, w-.25, ys[-1]+.3, alto-.3)])
        f.quad(('Glass', '343d43'), .3, w-.25, ys[-1]+.3, alto-.3, -.2)
        for k in range(4):
            raya(f, ACERO, .33+(w-.61)*k/3, ys[-1]+.3, alto-.3, .06, -.18)
        for y in ys:
            banda(t.mid, f, banda_, 0, w, y-.16, y+.02, 0, .12)

    def escalera(f):
        """Open stair tower in the groove: upright fins, dark slots at both sides, top above the roof."""
        f.quad(('Concrete', '57534c'), 0, f.width, t.base, alto+1.2)
        a, ancho, cima = f.width/2-1.35, 2.7, alto+3.6
        def frente(g):
            muro(t, g, color, 0, ancho, t.base, cima, [pila(pisos(y0, P, n+1, .3, 2.5), .22+.8*k, .84+.8*k, color, HUECO, None, 1, .5, tela=0) for k in range(3)])
        bloque(t, color, f, a, a+ancho, -1.2, 2.3, t.base, cima, frente, pretil=0)

    caras = {}
    for i, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
        j = min(range(len(c)), key=lambda k: dist(p, c[k]))
        caras[i] = (sur if j == 12 else (lambda f: None) if j in (11, 10, 9) else nor_este if j == 8 else plano if j == 0 else norte([(.3, 2, 3, .9), (4.1, 4.9, 1, 1.2), (6, 8, 3, .9)]) if j == 5
                    else ala if j == 1 else escalera if j == 3 else norte([]))
    cuerpo(t, color, ring, t.base, alto, caras, pretil=0)
    # The corner bay is wide above and narrower below its open balconies.
    g, K = t.frente(c[12], c[11]), 12
    dx, dz = (g.at(g.width+2.4, 0)[k]-c[11][k] for k in (0, 1))
    q, r = (c[11][0]+dx, c[11][1]+dz), (c[10][0]+dx, c[10][1]+dz)
    mirador([c[11], c[10], c[9], c[8]], K, n, False, (12, 13, 14, 15))
    t.tapa(t.core, banda_, [c[11], c[10], r, q], y0+K*P-.3, True)
    muro(t, t.frente(c[11], q), color, 0, 2.4, t.base, y0+K*P, [pila(pisos(y0+P, P, K-1, .6, 2.3), .5, 1.9, color, vidrio, MARCO, 2, tonos=tonos)])
    esquina = [q, r, c[9], c[8]]
    mirador(esquina, 1, K, False, (10,))
    for p, q in zip(esquina, esquina[1:]):
        g = t.frente(p, q)
        g.quad(color, 0, g.width, t.base, y0+P)
    # Glazed roof room over the north-west block.
    bloque(t, ('Glass', '343d43'), t.frente(c[1], c[0]), .4, 6.8, -4, -.6, alto+1.2, alto+3.5, pretil=0)
    # Deep eave, the set-back roof storey and its own slab.
    fuera = list(orient(Polygon(ring).buffer(.55, join_style='mitre'), -1).exterior.coords)[:-1]
    t.prisma(t.core, color, fuera, alto-.1, alto+1.2)
    dentro = orden(Polygon(ring).buffer(-2.6, join_style='mitre').buffer(0).simplify(.6).exterior.coords)
    for g in t.contorno(dentro):
        g.quad(color, 0, g.width, alto+1.2, alto+3.1)
        if g.width > 3:
            g.quad(vidrio, .5, g.width-.5, alto+1.5, alto+2.7, .03, t.mid)
    t.prisma(t.core, color, list(orient(Polygon(dentro).buffer(.5, join_style='mitre'), -1).exterior.coords)[:-1], alto+3.1, alto+3.7)


def creta(ref='w179213740'):
    t = Torre(ref, 'Creta Palace')
    z = t.floor
    color, crema = ('Concrete', 'eeede8'), ('Concrete', 'eae1ca')
    vidrio, tonos = ('Glass', '4b5558'), ('4b5558', '5d6a6e', '7b8a8e', '3b4346')
    azul, tonos2 = ('Glass', '47596a'), ('47596a', '5f7a8e', '39464f', '6b7f8a')
    # Storeys are taller towards the top: 22 of 3.28 m, 6 of 3.87 and 4 of 4.4 over the hidden base.
    alturas = [3.28]*22+[3.87]*6+[4.4]*4
    n, alto = len(alturas), 165.7-z
    y0 = alto-sum(alturas)
    niv = [y0+sum(alturas[:i]) for i in range(n+1)]
    ys = niv[:n]
    cima = alto+2.6                                 # top of the cream frame round the north half
    # Hidden by trees in every capture: a plain base over the mapped outline.
    base = orden(t.ring)
    def zocalo(f):
        f.quad(color, 0, f.width, t.base, y0)
        for i in range(1, 3):
            junta(f, ('Concrete', 'cfcec8'), .05, f.width-.05, y0*i/3, .06, 0, t.mid)
    cuerpo(t, color, base, t.base, y0, {i: zocalo for i in range(len(base))}, ('Concrete', 'b0aca2'), pretil=1)
    # Mapped shaft: a deep bow to the south whose ends pass the straight body, drawn at the balcony edge.
    m = parte_('w1351860205')
    eje = t.frente(m[16], m[2])
    L, N, FONDO = eje.width, 9, -13.5
    # Joints from the east end: blank bay, then post lines at 12 and 17.5 m, as the captures show them.
    borde = medidos(m[3:16], (0, 4, 8, 12, 17.5, 23, 27, 33, 39.5, 44))[::-1]
    proa = desfase(borde, -.75)
    V = len(proa)-1

    def curva(puntos, cristal, tono, ciegos, abiertos, techo):
        """Bowed side: glass behind white balcony bands, with posts."""
        pasos = list(zip(puntos, puntos[1:]))
        for k, (p, q) in enumerate(pasos):
            g = t.frente(p, q)
            tope = techo[k]
            m = n
            if k in ciegos:
                g.quad(color, 0, g.width, y0, tope)
            else:
                g.quad(cristal, 0, g.width, y0, tope)
            for i in range(m):
                y, P = niv[i], alturas[i]
                if k in ciegos:
                    for v in (.9, 1.25, 1.6, 1.95):
                        junta(g, ('Concrete', 'b9bab6'), 0, g.width, y+v, .05)
                    continue
                if rng.random() < .6:
                    g.quad(('Glass', rng.choice(tono)), 0, g.width, y+.9, y+P-.2, .04, t.near)
                if k in abiertos and i % 3 != 1:
                    g.quad(HUECO, .15, g.width-.15, y+.9, y+P-.25, .075, t.near)
                c = max(2, round(g.width/2.2))
                for j in range(c):
                    raya(g, MARCO, .05+(g.width-.1)*j/c, y+.9, y+P-.2, .06, .1)
        return pasos

    def bandas(part, puntos, fuera, filas, h0=-.25, h1=.8):
        for i in filas:
            cinta(t, part, color, puntos, fuera, niv[i]+h0, niv[i]+h1)

    corte = niv[n-4]
    curva(proa, vidrio, tonos, (V-1,), (3, 4), [alto]*V)
    fuera = desfase(proa, .75)
    bandas(t.mid, proa, fuera, range(n-4))
    # On the four highest storeys one bay, between the posts at 17.5 and 23 m, has dark flush glazing without bands.
    O = 5
    for tramo in (slice(0, O+1), slice(O+1, None)):
        bandas(t.mid, proa[tramo], fuera[tramo], range(n-4, n))
        cinta(t, t.core, color, proa[tramo], fuera[tramo], alto-.25, alto+.9)
    bandas(t.mid, proa[O:O+2], fuera[O:O+2], range(n-4, n-3))
    poco = desfase(proa, .4)
    g = t.frente(poco[O], poco[O+1])
    g.quad(color, 0, g.width, corte+.8, alto-.05, -.02, t.mid)
    g.quad(('Glass', '2d3542'), .7, g.width-.7, corte+.8, alto-.05, .02, t.core)
    for u in (1, 2):
        raya(g, MARCO, .7+(g.width-1.4)*u/3, corte+.8, alto-.05, .05, .02)
    junta(g, MARCO, .7, g.width-.7, niv[n-2]+.3, .1, .02, t.near)
    cinta(t, t.core, color, proa[O:O+2], poco[O:O+2], alto-.05, alto+.9)
    for u in (4, 5, 6, 7):                          # the bands pass in front of the posts
        p = [fuera[u][k]*.5+proa[u][k]*.5 for k in (0, 1)]
        t.core.post(color, p, p, z+y0, z+alto, .36, .36, 6)
    atras = [eje.at(L, 0)[:2], eje.at(0, 0)[:2]]
    t.tapa(t.core, AZOTEA, [*proa, *atras], alto)
    for p, q in ((proa[-1], atras[0]), (atras[1], proa[0])):
        g = t.frente(p, q)
        g.quad(color, 0, g.width, y0, alto)

    def ventanas(espejo):
        """Two window columns beside the cream end, then a narrow dark recess behind the bow."""
        def dibujar(f):
            w = f.width
            m = lambda a, b: (w-b, w-a) if espejo else (a, b)
            filas = [(a+.75, b-.35) for a, b in zip(niv, niv[1:n])]
            muro(t, f, color, 0, w, y0, alto-.6, [pila(filas, *m(.3, 2.5), color, vidrio, MARCO, 2, .15, tonos=tonos), pila(filas, *m(2.8, 4.9), color, vidrio, MARCO, 2, .35, tonos=tonos),
                                                 pila([(y0, alto-.8)], *m(5.2, w-.1), ('Concrete', '857e74'), HUECO, None, 1, .8, tela=0)])
            for y in ys:
                banda(t.mid, f, color, *m(0, 5), y-.1, y+.12, 0, .14)
        return dibujar
    bloque(t, color, eje, 0, L, -6.8, 0, y0, alto-.6, False, ventanas(True), False, ventanas(False), pretil=0)

    def crema_(f):
        f.quad(crema, 0, f.width, y0, cima)
    # North half: cream blank ends and the glazed bow between them.
    fondo, hondo = FONDO, 2.7
    norte = t.frente(eje.at(L, 0, fondo)[:2], eje.at(0, 0, fondo)[:2])
    popa = arco(norte, 1.8, L-1.3, -hondo, 2.5, N)  # the bow stands inside a flat frame
    for a, b in ((eje.at(L, 0, -6.8)[:2], eje.at(L, 0, fondo)[:2]), (eje.at(0, 0, fondo)[:2], eje.at(0, 0, -6.8)[:2])):
        crema_(t.frente(a, b))
    for a, b in ((0, 1.8), (L-1.3, L)):
        norte.quad(crema, a, b, y0, cima)
        v = b if a == 0 else a
        q = [norte.at(v, y, d) for y, d in ((y0, -hondo), (y0, 0), (alto, 0), (alto, -hondo))]
        t.core.face(crema, *(reversed(q) if a == 0 else q))
    g = t.frente(eje.at(0, 0, -6.8)[:2], eje.at(L, 0, -6.8)[:2])
    g.quad(color, 0, 1, y0, cima)
    g.quad(color, L-1, L, y0, cima)
    g.quad(color, 1, L-1, alto-.6, cima)
    t.tapa(t.core, AZOTEA, [eje.at(0, 0, -6.8)[:2], eje.at(L, 0, -6.8)[:2], eje.at(L, 0, fondo)[:2], *popa, eje.at(0, 0, fondo)[:2]], cima-.6)
    curva(popa, azul, tonos2, (), (5, 6), [alto]*N)
    fuera = desfase(popa, .7)
    # Seen from the north in 2014: thin slabs on the five highest storeys, short parapets on the next five.
    bandas(t.mid, popa, fuera, range(n-10), -.22, .55)
    bandas(t.mid, popa, fuera, range(n-10, n), -.15, .1)
    bandas(t.mid, popa[1:-1], fuera[1:-1], range(n-10, n-5), .1, .85)
    cinta(t, t.core, color, popa, fuera, alto-.25, alto+.1)
    banda(t.core, norte, crema, 1.8, L-1.3, alto-.1, cima, -hondo, 0)
    # Roof room with a sloped east end.
    bloque(t, crema, eje, 13.1, 21.6, -12.3, -6.8, cima-.6, cima+3.4, pretil=0)
    g = t.frente(eje.at(24, 0, -12.3)[:2], eje.at(13.1, 0, -12.3)[:2])
    q = [g.at(u, y, 0) for u, y in ((2.4, cima-.6), (0, cima-.6), (2.4, cima+3.4))]
    q2 = [g.at(u, y, -5.5) for u, y in ((2.4, cima-.6), (0, cima-.6), (2.4, cima+3.4))]
    t.core.face(crema, *q)
    t.core.face(crema, *reversed(q2))
    t.core.face(crema, q[2], q[1], q2[1], q2[2])
    g.quad(('Concrete', 'b98d6e'), 5, 6.8, cima, cima+2.2, .03, t.near)
    for u in (4, 7.7):
        g.quad(HUECO, u, u+.4, cima+1.3, cima+1.7, .03, t.near)
    for u in (1, N-1):
        t.core.post(color, popa[u], popa[u], z+y0, z+niv[n-10], .25, .25, 4)


def alcazar(ref='w179213732'):
    t = Torre(ref, 'El Alcázar')
    z, P, n = t.floor, 2.9, 24
    color, losa = ('Concrete', 'e4e8e5'), ('Concrete', 'f0f2ef')
    vidrio, tonos = ('Glass', '343d42'), ('343d42', '46535a', '5b6a70', '2b3236')
    c = [tuple(p) for p in t.ring]
    alto = 111.1-z
    y0 = alto-n*P
    zoc = y0+2*P
    base = orden(c)
    def zocalo(f):
        f.quad(color, 0, f.width, t.base, zoc)
        for i in range(2):
            junta(f, ('Concrete', 'c9cdca'), .05, f.width-.05, y0+P*i+.05, .06, 0, t.mid)
    cuerpo(t, color, base, t.base, zoc, {i: zocalo for i in range(len(base))}, ('Concrete', 'b0aca2'), pretil=.9)
    # No capture shows the west side: it stays plain.
    # Mapped shaft: the crown slabs reach its outline, the walls stand 1 to 2 m inside. A slot cuts the north side.
    m = parte_('w1351980053')
    eje = t.frente(m[0], m[1])
    U0, U1, D0, D1 = 1.5, 24, -23.2, -1.9
    R0, R1, RD = 10.9, 14.3, -15.6  # slot: its two sides and its inner wall
    A, B = 6.9, 14.2  # the two piers of the south side, from the west end
    medio, tope = y0+20*P, y0+22*P  # open double-height corner between these levels
    LOSA_ = 14                      # a wide slab ten storeys below the roof ends the long balconies
    forro = ('Concrete', 'b4b9b6')

    def sur(f, lo=2, hi=20):
        w = f.width
        filas = pisos(y0+lo*P, P, hi-lo, .12, 2.5)
        muro(t, f, color, 0, w, y0+lo*P, y0+hi*P, [pila(filas, .3, 6.5, forro, vidrio, MARCO, 4, 1, tonos=tonos), pila(pisos(y0+LOSA_*P, P, hi-LOSA_, .5, 2.4), 8.4, 13.2, color, vidrio, MARCO, 4, .5, tonos=tonos), pila(filas, 15.4, w-.3, forro, vidrio, MARCO, 5, 1, tonos=tonos)])
        for u in (A, B):
            banda(t.core, f, losa, u, u+.95, y0+lo*P, y0+hi*P, 0, 1.95, True, False)
        # Below the wide slab: a blank white panel between dark slots, and short balconies with a solid part.
        banda(t.core, f, losa, 8.3, B-.45, y0+lo*P, y0+LOSA_*P-.35, 0, 1, True, False, False)
        for a, b in ((A+.95, 8.3), (B-.45, B)):
            f.quad(HUECO, a, b, y0+lo*P, y0+LOSA_*P-.35, .03, t.mid)
        banda(t.core, f, losa, w-.9, w, y0+lo*P, y0+LOSA_*P-.35, 0, .5, True, False, False)
        for i in range(lo, LOSA_):
            y = y0+P*i
            for a, b, c, d in ((0, A, A-3.5, A), (B+.95, w, B+.95, B+5)):
                banda(t.mid, f, losa, a, b, y-.3, y+.3, -.2, .45)
                f.quad(losa, c, d, y+.3, y+.9, .45, t.mid)
                t.near.face(losa, *[f.at(u, y+.9, e) for u, e in ((c, .33), (d, .33), (d, .45), (c, .45))])
        y = y0+P*LOSA_
        banda(t.core, f, losa, -1.2, w+1.5, y-.35, y+.4, -.2, 1.6)
        for i in range(LOSA_+1, hi):
            y = y0+P*i
            banda(t.mid, f, losa, -.2, A, y-.3, y+.3, -.2, 1.4)
            verja(t, f, -.1, A-.1, y+.3, 1.36, alto=.7, tono=('Glass', '6a7a7c'))
            banda(t.mid, f, losa, A+.95, B, y-.2, y+.75, -.2, 1.1)
            banda(t.mid, f, losa, B+.95, w+1.3, y-.3, y+.3, -.2, 1.3)
            verja(t, f, B+1.05, w+1.2, y+.3, 1.26, alto=.7, tono=('Glass', '6a7a7c'))

    def norte(f, lo=2, hi=20, oeste=False):
        """North side of 2014: one balcony bay on each side of the slot, with flat piers."""
        w = f.width
        filas = pisos(y0+lo*P, P, hi-lo, .1, 2.45)
        bahia = (1.5, w-.5) if oeste else (1, w-2.2)
        lisas = [pila(pisos(y0+lo*P, P, hi-lo, 1, 2), .3, 1.2, color, vidrio, MARCO, 1, tonos=tonos)] if oeste else []
        muro(t, f, color, 0, w, y0+lo*P, y0+hi*P, [*lisas, pila(filas, *bahia, forro, vidrio, MARCO, 3, 1, tonos=tonos)])
        for i in range(lo, hi):
            y = y0+P*i
            banda(t.mid, f, color, bahia[0]-.2, bahia[1]+.2, y-.28, y+.75, -.2, .12)

    def ranura(f):
        """Inner wall of the slot, dark in the 2014 view."""
        muro(t, f, color, 0, f.width, *alturas, [pila([alturas], .4, f.width-.4, forro, HUECO, None, 1, .25, tela=0)])

    def planta_(u0, u1, d0, d1):
        """Ring of a body that the slot cuts from the north."""
        return [eje.at(u, 0, d)[:2] for u, d in ((u0, d1), (u1, d1), (u1, d0), (R1, d0), (R1, RD), (R0, RD), (R0, d0), (u0, d0))]

    def este(f):
        w = f.width
        bajas = pisos(zoc, P, 18, .12, 2.5)
        muro(t, f, color, 0, w, zoc, medio, [pila(bajas, .3, 9, forro, vidrio, MARCO, 6, 1, tonos=tonos), pila(bajas, 10, 15.5, forro, vidrio, MARCO, 3, .9, tonos=tonos), pila(pisos(zoc, P, 18, 1, 2.2), 18.4, 19.8, color, vidrio, MARCO, 2, tonos=tonos)])
        banda(t.core, f, losa, -1.6, 16.5, y0+P*LOSA_-.35, y0+P*LOSA_+.4, -.2, 1.5)
        for i in range(2, LOSA_):
            banda(t.mid, f, losa, 0, 15.5, y0+P*i-.3, y0+P*i+.3, -.2, .4)
        for i in range(LOSA_+1, 20):
            y = y0+P*i
            banda(t.mid, f, losa, -1.3, 16.5, y-.3, y+.3, -.2, 1.3)
            verja(t, f, -1.2, 9.5, y+.3, 1.26, alto=.7, tono=('Glass', '6a7a7c'))
            if i % 2:
                # White balcony boxes that stand out on alternate storeys.
                banda(t.mid, f, losa, 10.2, 15.2, y+.3, y+1.15, 1, 1.5)

    def fondo(f):
        """Dark glazing behind the open corner."""
        w = f.width
        f.quad(vidrio, 0, w, medio, tope)
        for k in range(round(w/1.6)+1):
            raya(f, MARCO, min(w-.05, max(.05, 1.6*k)), medio+.1, tope-.3, .07, .04)
        banda(t.mid, f, losa, 0, w, medio+P-.25, medio+P+.1, 0, .25)
        if w > 11:
            banda(t.mid, f, losa, 5, w, medio+P*.75, medio+P*.75+1.1, 0, 2.9)

    alturas = (zoc, medio)
    cuerpo(t, color, planta_(U0, U1, D0, D1), zoc, medio, {0: sur, 1: este, 2: norte, 4: ranura, 6: lambda f: norte(f, oeste=True)}, pretil=0)
    def alta(f):
        w = f.width
        liso(t, f, color, medio, tope, pisos(medio, P, 2, .95, 2.35), (w*.3, w*.75), 1.8, vidrio)
    O, M, E = U0+A, U0+B+.95, D1-16.5
    def hueco(f):
        """Open double storey under the west end of the crown."""
        muro(t, f, color, 0, f.width, medio, tope, [pila([(medio+.3, tope-.3)], .5, f.width-.05, forro, vidrio, MARCO, 4, 2.4)])
    def nucleo(f):
        """Bay between the two piers, which run unbroken through the crown."""
        w = f.width
        muro(t, f, color, 0, w, medio, alto, [pila(pisos(medio, P, 4, .5, 2.4), 1.5, w-1.95, color, vidrio, MARCO, 4, .5, tonos=tonos)])
        for i in range(4):
            banda(t.mid, f, losa, .95, w-.95, medio+P*i-.2, medio+P*i+.75, -.2, 1.1)
        for u, y in ((0, alto+1), (w-.95, alto+6)):
            banda(t.core, f, losa, u, u+.95, medio, y, -.3, 1.95, True, False)
    bloque(t, color, eje, U0, O, D0, D1, medio, tope, hueco, False, False, None, pretil=0)
    alturas = (medio, alto)
    cuerpo(t, color, planta_(O, M, D0, D1), medio, alto, {0: nucleo, 2: lambda f: None, 4: ranura, 6: lambda f: None})
    bloque(t, color, eje, M, U1, D0, E, medio, tope, False, alta, False, False, pretil=0)
    norte(t.frente(eje.at(U1, 0, D0)[:2], eje.at(R1, 0, D0)[:2]), 20, 22)
    norte(t.frente(eje.at(R0, 0, D0)[:2], eje.at(U0, 0, D0)[:2]), 20, 22, True)
    bloque(t, color, eje, M, U1-3, E, D1-3, medio, tope, fondo, fondo, False, False, pretil=0)
    banda(t.core, eje, losa, M, U1+1.3, medio-.3, medio+.3, D1-.2, D1+1.3)
    banda(t.core, t.frente(eje.at(U1, 0, D1)[:2], eje.at(U1, 0, D0)[:2]), losa, -1.3, 16.5, medio-.3, medio+.3, -.2, 1.3)
    t.core.post(losa, eje.at(U1-.8, 0, D1-3.6)[:2], eje.at(U1-.8, 0, D1-3.6)[:2], z+medio, z+tope, .55, .55, 8)
    # Two cantilevered storeys with ledges and rails, and the set-back roof storey.
    def corona(f, a=-.5, b=.5):
        w = f.width
        f.quad(vidrio, 0, w, tope+.3, alto)
        for i in (0, 1):
            y = tope+P*i
            banda(t.core, f, losa, a, w+b, y-.3, y+.35, 0, .9)
            baranda(t, f, MARCO, a+.1, w+b-.1, y+.35, .75, .85, 1.1)
            for k in range(round(w/1.5)+1):
                raya(f, MARCO, min(w-.05, max(.05, 1.5*k)), y+.35, y+P-.3, .07, .04)
            if rng.random() < .9:
                f.quad(('Glass', '5b6a70'), w*.25, w*.6, y+.4, y+P-.35, .03, t.near)
    bloque(t, losa, eje, M, U1+1, D0, D1+1, tope-.3, alto, lambda f: corona(f, 0), corona, False, False, pretil=0, piso=True)
    bloque(t, losa, eje, U0-1, O, D0, D1+1, tope-.3, alto, lambda f: corona(f, b=0), False, False, None, piso=True)
    corona(t.frente(eje.at(U1+1, 0, D0)[:2], eje.at(R1, 0, D0)[:2]), b=0)
    corona(t.frente(eje.at(R0, 0, D0)[:2], eje.at(U0-1, 0, D0)[:2]), a=0)
    def remate(f):
        """First roof tier: a low wall, a dark strip and a thin roof slab."""
        w = f.width
        f.quad(color, 0, w, alto, alto+2)
        f.quad(vidrio, 0, w, alto+2, alto+3.7, -.3)
        for k in range(round(w/2.4)+1):
            raya(f, color, min(w-.3, 2.4*k), alto+2, alto+3.7, .3, -.02)
        banda(t.core, f, losa, 0, w, alto+3.7, alto+4.4, -.4, 0, False)
    def atico(f):
        w = f.width
        f.quad(color, 0, w, alto+4.4, alto+6)
        ventana(t, f, .6, w-.6, alto+4.8, alto+5.6, 0, vidrio, cols=4)
    # Roof structure in two tiers; the upper one stands over the bay between the piers.
    bloque(t, color, eje, O+.95, U1+.8, RD-2.2, D1+.8, alto, alto+4.4, remate, remate, remate, None, pretil=0)
    bloque(t, color, eje, O+.95, M-.95, D1-7, D1-.4, alto+4.4, alto+6, atico, None, None, None, pretil=0)


def imperial(ref='w1316811208'):
    t = Torre(ref, 'Torre Imperial')
    z, P, n = t.floor, 3.62, 30
    color, losa = ('Concrete', 'e2e1dc'), ('Concrete', 'e8e7e2')
    vidrio, tonos = ('Glass', '353c40'), ('353c40', '465056', '2b3134', '5a666b')
    # The 30 mapped storeys are taken to start above the base, which trees hide in every capture.
    y0 = 9.5
    alto = y0+n*P
    cuerpo(t, color, orden(t.ring), t.base, y0, None, ('Concrete', 'a9a69d'), pretil=1)
    # Mapped shaft at the slab edge, without two corners of half a metre. The walls stand .75 m inside,
    # and 1.75 m inside in the round bay, where the balconies are deeper.
    mapa = [p for i, p in enumerate(parte_('w1351980068')) if i not in (1, 17)]
    hondo = desfase(mapa, -1.75, True)
    ring = [hondo[i] if 20 <= i <= 24 else p for i, p in enumerate(desfase(mapa, -.75, True))]
    m = len(ring)
    SUR, CURVA = (0, 1, *range(19, 26)), (2, 3, 4, 5)  # glazed sides; window columns of the north-east curve
    fuera = mapa
    caras = {2: [(.3, 2.3)], 3: [(-2, -.3)], 4: [(-2, -.3)], 5: [(.3, 1.4)]}
    for i in range(m):
        a, b = ring[i], ring[(i+1) % m]
        f = t.frente(a, b)
        w = f.width
        if i in SUR:
            f.quad(vidrio, 0, w, y0, alto)
            c = max(1, round(w/2.2))
            for s in range(n):
                y = y0+P*s
                f.quad(('Glass', rng.choice(tonos)), .1, w-.1, y+.35, y+P-.3, .03, t.near) if w > 1 else None
                for j in range(c+1) if w > 1 else ():
                    raya(f, ACERO, min(w-.04, max(.04, w*j/c)), y+.3, y+P-.25, .06, .05)
        elif i in CURVA:
            filas = pisos(y0, P, n, .1, 2.95)
            muro(t, f, color, 0, w, y0, alto, [pila(filas, *[u % w for u in q], color, vidrio, MARCO, 2, .5, tonos=tonos) for q in caras[i]])
        elif i in (6, 7):                           # one window stack each, seen between trees from the north
            liso(t, f, color, y0, alto, pisos(y0, P, n, .95, 2.45), [w*.35], 1.4, vidrio)
        else:
            f.quad(color, 0, w, y0, alto)
    for s in range(n+1):
        y = y0+P*s
        cinta(t, t.mid if s < n else t.core, losa, ring, fuera, y-.3, y+.24 if s < n else y+1, cerrada=True)
    for s in range(1, n):
        y = y0+P*s
        for i in (*SUR, *CURVA):
            f = t.frente(fuera[i], fuera[(i+1) % m])
            f.quad(ALUMINIO, 0, f.width, y+.98, y+1.04, -.06, t.near)
            for j in range(int(f.width//2.6)+1) if f.width > 2.6 else ():
                f.quad(ALUMINIO, 1.6*j, 1.6*j+.04, y+.12, y+1, -.06, t.near)
    t.tapa(t.core, AZOTEA, ring, alto+.3)
    # Two round columns of the lobe, solved from two captures, and the flat piers of the east half.
    for i, k in ((22, .45), (24, .4)):
        p, q = (tuple(a*.2+b*.8 for a, b in zip(ring[j], fuera[j])) for j in (i, i+1))
        p = tuple(a+(b-a)*k for a, b in zip(p, q))
        t.core.post(color, p, p, z+y0, z+alto, .75, .75, 6)
    este_ = t.frente(ring[1], ring[2])
    for u, v in ((.4, 2.2), (este_.width-.9, este_.width)):
        banda(t.core, este_, color, u, v, y0, alto, 0, .6, True, False)
    # Roof house, its north-east corner crossed from five captures and the rest by eye: a round part behind the bay, a slightly taller flat-sided block and a low wing.
    redondo = [(-1379, -1041), (-1382.2, -1041.2), (-1385, -1042.8), (-1386.7, -1045.4), (-1387, -1048.2), (-1386, -1050.6), (-1378, -1050.2)]
    bloque_ = [(-1379.2, -1042.6), (-1382.6, -1043.2), (-1381.6, -1050.5), (-1378, -1050)]
    ala = [(-1378.6, -1047), (-1376.3, -1047.4), (-1375.6, -1052.6), (-1379.2, -1053)]
    for planta_, h in ((redondo, 6.5), (bloque_, 7.5), (ala, 5)):
        t.prisma(t.core, color, planta_, alto+.3, alto+h)


TORRES = dict(creta=creta, signature=signature, azurre=azurre, altamira=altamira, imperial=imperial, alcazar=alcazar, cenit=cenit, panorama=panorama, gardens=gardens)
# Draws that the three towers took from the shared random stream before they were reshaped.
# Skipping as many keeps the glass tones of the other six towers.
SORTEOS = dict(creta=2073, imperial=1665, alcazar=964)
if __name__ == '__main__':
    for nombre, torre in TORRES.items():
        if not getattr(scene, 'solo', None) or nombre in scene.solo:
            antes = rng.getstate()
            torre()
            if nombre in SORTEOS:
                rng.setstate(antes)
                rng.getrandbits(32*SORTEOS[nombre])
    scene.build('Nine high-rises in western Bella Vista. Recess depths, hill tower bases and hidden faces are estimated.',
                limit=170000, far_limit=8000)
