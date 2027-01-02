# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Más frentes junto a Calle Uruguay.

Measured: the 19 building outlines and the storey or height tags come from
OpenStreetMap. Estimated: bays, openings, depths, heights and colours are read
from open Mapillary captures, with the cameras fitted to the mapped
corners, so positions along a wall are good to about half a metre and heights
to about ten per cent. Walls that no capture shows carry a quiet rhythm. Signs
are blank panels and murals are plain colour fields.

The small mapped shed w383665942 is gone in the 2024 captures. Its plot carries
the paved lot and the wall with bars that the photos show. The map tags one
storey on w1221221263, where the captures show a block of about nine storeys.
"""
from math import atan2, cos, dist, hypot, pi, radians, sin, tau
from pathlib import Path
import sys

from shapely import LineString, Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
import street_flora as flora  # noqa: E402
from street_kit import Scene, axis, polygons, shift
from street_fronts import Building, Front, shade

scene = Scene(__file__, 1604)
BLANCO, NEGRO = ('Concrete', 'e9eae7'), ('Metal', '2b2c2e')
VIDRIO, HUECO = ('Glass', '33444a'), ('Glass', '1d2325')
MARCO, ALUMINIO = ('Metal', 'd9dcda'), ('Metal', '8d9294')
TEJA = ('Concrete', 'b0623f')
HOJA = ('44692d', '365a28', '567c36')


class Cuerpo(Building):
    """Building on part of a mapped outline, y metres above the shared floor.

    The far mesh keeps one plain mass set back from the walls. Walls, roof and
    openings stay in the middle mesh, which leaves room for real recesses.
    """
    def __init__(self, ref, name, levels, wall, points=None, y=0, floor=None, fondo=.55,
                 masa=None, tono=None, roof=('Concrete', '9a978f'), soffit=None):
        mapped = scene.data[ref]
        if points is not None:
            scene.data[ref] = dict(mapped, points=points)
        super().__init__(scene, ref, name, levels, wall, roof)
        scene.data[ref] = mapped
        move = (self.floor if floor is None else floor)+y-self.floor
        self.floor += move
        self.base = self.base-move if not y else 0
        self.lejos, self.mid = self.core, scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        self.core = self.mid
        for edge in self.edges:
            edge.floor, edge.part = self.floor, self.mid
        if y:
            self._under(soffit or wall, self.shape, self.floor, self.mid)
        solid = Polygon(masa) if masa else self.shape.buffer(-fondo, join_style='mitre')
        for poly in polygons(solid):
            prisma(self.lejos, tono or wall, list(poly.exterior.coords)[:-1], self.floor+self.base+.05, self.floor+self.height-.06)

    def cara(self, bearing, width=None):
        """Front that looks to a compass bearing, the widest or the one nearest a width."""
        n = sin(radians(bearing)), -cos(radians(bearing))
        found = [i for i, f in enumerate(self.edges) if f.n[0]*n[0]+f.n[1]*n[1] > .96]
        return self.front(max(found, key=lambda i: self.edges[i].width) if width is None else
                          min(found, key=lambda i: abs(self.edges[i].width-width)))

    def quedan(self):
        """Fronts not described yet."""
        return [self.front(i) for i in range(len(self.edges)) if i not in self.done]

    def frente(self, left, right):
        """Free front between two plan points, left and right as seen from the street."""
        return Front(self.mid, self.near, right, left, self.floor)


def piso(*points):
    """Mean sidewalk height at some plan points."""
    return sum(scene.walk_y(*p) for p in points)/len(points)


def esquinas(ref):
    return list(orient(Polygon(scene.data[ref]['points']), 1).exterior.coords)[:-1]


def zona(f, *points):
    """Plan points from (u, d) pairs on a front."""
    return [f.at(u, 0, d)[:2] for u, d in points]


def cota(f, u, d=0):
    """Sidewalk height under a point of a front, over its floor."""
    return scene.walk_y(*f.at(u, 0, d)[:2])-f.floor


def prisma(part, color, points, lo, hi):
    ring = list(orient(Polygon(points).simplify(.002), 1).exterior.coords)[:-1]
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def cinta(part, f, color, line, y0, y1):
    """Upright strip along (u, d) points, left to right."""
    for (a, b), (c, d) in zip(line, line[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(c, y0, d), f.at(a, y0, b), f.at(a, y1, b), f.at(c, y1, d))


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True):
    """Front, top, underside and ends of a projecting band."""
    part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    f.quad(color, u0, u1, y0, y1, d1, part)
    if lados:
        part.face(color, f.at(u0, y0, d1), f.at(u0, y0, d0), f.at(u0, y1, d0), f.at(u0, y1, d1))
        part.face(color, f.at(u1, y0, d0), f.at(u1, y0, d1), f.at(u1, y1, d1), f.at(u1, y1, d0))


def tirante(part, color, f, a, b, d, r=.035, d2=None):
    """Slender member between two (u, y) points of a front."""
    part.tube(color, [f.at(*a, d), f.at(*b, d if d2 is None else d2)], r, 4)


def reja(b, f, color, u0, u1, d, high, step=.14, postes=2.4, pie=.08):
    """Bar fence that follows the sidewalk."""
    n = max(1, round((u1-u0)/postes))
    for i in range(n):
        a, c = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        y = max(cota(f, a, d), cota(f, c, d))
        for h in (pie, high*.82, high-.06):
            f.box(color, a, c, y+h, y+h+.05, d-.025, d+.025, b.mid, True)
        f.box(color, a-.04, a+.04, min(cota(f, a, d), y)-.1, y+high+.05, d-.04, d+.04, b.mid, True)
        m = max(1, round((c-a)/step))
        for j in range(1, m):
            u = a+(c-a)*j/m
            f.quad(color, u-.011, u+.011, y+pie, y+high+.04, d+.03, b.near)
    f.box(color, u1-.04, u1+.04, cota(f, u1, d)-.1, cota(f, u1, d)+high+.05, d-.04, d+.04, b.mid, True)


def faldon(b, color, p, q, r, s, paso=.42, alto=.055):
    """Tiled slope. p to q is the eave in ring order, r over q and s over p."""
    b.core.face(color, *([p, q, r] if dist(r, s) < .02 else [p, q, r, s]))
    size = dist(p, q)
    e = [(j-i)/size for i, j in zip(p, q)]
    def local(t):
        v = [j-i for i, j in zip(p, t)]
        along = sum(i*j for i, j in zip(v, e))
        up = [i-along*j for i, j in zip(v, e)]
        return along, hypot(*up), up
    (sr, tr, up), (ss, ts, _) = local(r), local(s)
    g = [v/tr for v in up]
    n = [e[1]*g[2]-e[2]*g[1], e[2]*g[0]-e[0]*g[2], e[0]*g[1]-e[1]*g[0]]
    if n[2] < 0:
        n = [-v for v in n]
    def top(u):
        return ts*u/ss if u < ss else tr*(size-u)/(size-sr) if u > sr else ts+(tr-ts)*(u-ss)/max(sr-ss, .01)
    def at(u, t, h):
        return tuple(p[k]+e[k]*u+g[k]*t+n[k]*h for k in range(3))
    dark = (color[0], shade(color[1], .86))
    for i in range(int(size/paso)):
        u = (i+.5)*size/int(size/paso)
        w = paso*.27
        long = min(top(u-w), top(u+w))-.03
        if long < .2:
            continue
        b.near.face(color, at(u-w, 0, .006), at(u, 0, alto), at(u, long, alto), at(u-w, long, .006))
        b.near.face(dark, at(u, 0, alto), at(u+w, 0, .006), at(u+w, long, .006), at(u, long, alto))


def tejado(b, points, y, rise, color, eave=.45, hip=.5, muro=None, paso=.42, soffit=None):
    """Tiled hip roof over a rectangle. hip 0 gives two gables."""
    ring = list(orient(Polygon(points).buffer(eave, join_style='mitre'), 1).exterior.coords)[:-1]
    if dist(ring[0], ring[1]) < dist(ring[1], ring[2]):
        ring = ring[1:]+ring[:1]
    a, short = axis(ring[0], ring[1]), dist(ring[1], ring[2])
    left, right = [tuple((i+j)/2 for i, j in zip(ring[m], ring[n])) for m, n in ((0, 3), (1, 2))]
    lo, hi = b.floor+y, b.floor+y+rise
    s, r = (*shift(left, a, short*hip), hi), (*shift(right, a, -short*hip), hi)
    ring = [(*p, lo) for p in ring]
    faldon(b, color, ring[0], ring[1], r, s, paso)
    faldon(b, color, ring[2], ring[3], s, r, paso)
    if hip:
        faldon(b, color, ring[1], ring[2], r, r, paso)
        faldon(b, color, ring[3], ring[0], s, s, paso)
    else:
        b.core.face(muro or b.wall, ring[1], ring[2], r)
        b.core.face(muro or b.wall, ring[3], ring[0], s)
    cap = (color[0], shade(color[1], .9))
    for path in ([s, r], [ring[0], s], [ring[3], s], [ring[1], r], [ring[2], r]):
        if dist(*path) > .2:
            b.near.tube(cap, [(x, z, h+.03) for x, z, h in path], .09, 5)
    edge = (color[0], shade(color[1], .62))
    for p, q in zip(ring, ring[1:]+ring[:1]):
        b.mid.face(edge, (p[0], p[1], lo-.14), (q[0], q[1], lo-.14), q, p)
    b.core.face(soffit or edge, *[(x, z, lo-.14) for x, z, _ in reversed(ring)])


def hoja(part, c, yaw, lean, s, tones):
    a, k = (cos(yaw)*s/2, sin(yaw)*s/2), s/2
    up = (-sin(yaw)*sin(lean)*k, cos(yaw)*sin(lean)*k, cos(lean)*k)
    part.face(('Foliage', scene.rng.choice(tones), 'leaf'),
              *[(c[0]+i*a[0]+j*up[0], c[1]+i*a[1]+j*up[1], c[2]+j*up[2]) for i, j in
                ((1, -1), (-1, -1), (-1, 1), (1, 1))], uv=[(s, 0), (0, 0), (0, s), (s, s)])


def ramas(part, x, z, y, rx, ry, n, tones=HOJA, size=(.7, 1.3)):
    """Loose foliage cards in an ellipsoid."""
    for _ in range(n):
        a, v, r = scene.rng.uniform(0, tau), scene.rng.uniform(-.8, 1), scene.rng.uniform(.45, 1)
        c = x+cos(a)*rx*r*(1-v*v*.5), z+sin(a)*rx*r*(1-v*v*.5), y+v*ry*r
        hoja(part, c, scene.rng.uniform(0, pi), scene.rng.uniform(-.7, .7), scene.rng.uniform(*size), tones)


def matas(b, f, u0, u1, d, high, paso=1.25, tones=HOJA, n=24):
    """Row of loose shrubs on a front, each a small dark core with leaf cards."""
    k = max(1, round((u1-u0)/paso))
    for i in range(k):
        u, h = u0+(i+.5)*(u1-u0)/k+scene.rng.uniform(-.15, .15), high*scene.rng.uniform(.8, 1.12)
        x, z, _ = f.at(u, 0, d)
        y = scene.walk_y(x, z)
        b.mid.post(('Foliage', shade(tones[1], .6)), (x, z), (x, z), y-.05, y+h*.62, .34, .2, 6)
        ramas(b.near, x, z, y+h*.52, .62, h*.5, n, tones, (.42, .75))


def seto(b, f, u0, u1, y0, y1, d0, d1, tones=HOJA, size=.8, solid=True):
    """Hedge or creeper on a front, as a dark mass with leaf cards on it."""
    if solid:
        f.box(('Foliage', shade(tones[1], .62)), u0+.1, u1-.1, y0, y1-.12, d0, d1-.1, b.mid, True)
    yaw = atan2(f.a[1], f.a[0])
    n = max(1, round((u1-u0)/(size*.55)))
    for i in range(n):
        for j in range(max(1, round((y1-y0)/(size*.55)))):
            u = u0+(i+scene.rng.uniform(.1, .9))*(u1-u0)/n
            y = min(y1, y0+size*.35+(j+scene.rng.uniform(-.2, .3))*size*.55)
            hoja(b.near, f.at(u, y, d1+scene.rng.uniform(-.12, .1)), yaw+scene.rng.uniform(-.5, .5),
                 scene.rng.uniform(-.5, .5), size*scene.rng.uniform(.8, 1.25), tones)


def reticula(b, f, u0, u1, y0, y1, cols, rows, d=0, glass=VIDRIO, bar=ALUMINIO, w=.05, part=None):
    """Curtain wall: one glass sheet with slender bars in the near mesh."""
    f.quad(glass, u0, u1, y0, y1, d, part or b.mid)
    for i in range(cols+1):
        u = min(u1-w, max(u0, u0+(u1-u0)*i/cols-w/2))
        f.quad(bar, u, u+w, y0, y1, d+.03, b.near)
    for j in range(rows+1):
        y = min(y1-w, max(y0, y0+(y1-y0)*j/rows-w/2))
        f.quad(bar, u0, u1, y, y+w, d+.045, b.near)


def verja(b, f, muro, tapa, hierro, u0, u1, d, h0, h1, alto, step=.13, postes=None, cada=1, g=.2):
    """Garden wall with a sloping cap and upright bars. h0 and h1 are cap heights over the sidewalk at the ends."""
    c0, c1 = cota(f, u0, d)+h0, cota(f, u1, d)+h1
    y = lambda u: c0+(c1-c0)*(u-u0)/(u1-u0)
    pie = min(cota(f, u0, d), cota(f, u1, d))-.3
    def viga(color, lo, hi, e, part, a=u0, c=u1):
        part.face(color, f.at(a, y(a)+hi, d-e), f.at(c, y(c)+hi, d-e), f.at(c, y(c)+hi, d+e), f.at(a, y(a)+hi, d+e))
        for s, t, k in ((a, c, e), (c, a, -e)):
            low = [pie, pie] if lo is None else [y(t)+lo, y(s)+lo]
            part.face(color, f.at(t, low[0], d+k), f.at(s, low[1], d+k), f.at(s, y(s)+hi, d+k), f.at(t, y(t)+hi, d+k))
        for s, k in ((a, e), (c, -e)):
            low = pie if lo is None else y(s)+lo
            part.face(color, f.at(s, low, d+k), f.at(s, low, d-k), f.at(s, y(s)+hi, d-k), f.at(s, y(s)+hi, d+k))
    viga(muro, None, -.07, g/2, b.mid)
    viga(tapa, -.07, 0, g/2+.04, b.mid)
    for h in (.1, alto-.14):
        viga(hierro, h, h+.045, .02, b.mid)
    n = max(1, round((u1-u0)/step))
    for i in range(n):
        u = u0+(i+.5)*(u1-u0)/n
        for e in (.024, -.024):
            a, c = (u-.011, u+.011) if e > 0 else (u+.011, u-.011)
            b.near.face(hierro, f.at(c, y(u)-.01, d+e), f.at(a, y(u)-.01, d+e), f.at(a, y(u)+alto, d+e), f.at(c, y(u)+alto, d+e))
    if postes:
        n = max(1, round((u1-u0)/cada))
        for i in range(1, n):
            u = u0+(u1-u0)*i/n
            f.box(postes, u-.025, u+.025, y(u)-.03, y(u)+alto+.05, d-.035, d+.035, b.mid, True)
    return y


def pilar(b, f, color, tapa, u0, u1, d, fondo, alto):
    """Brick gate pier with a pale cap and its courses."""
    y = cota(f, (u0+u1)/2, d)
    f.box(color, u0, u1, y-.3, y+alto-.1, d-fondo/2, d+fondo/2, b.mid, True)
    f.box(tapa, u0-.05, u1+.05, y+alto-.1, y+alto, d-fondo/2-.05, d+fondo/2+.05, b.mid, True)
    for i in range(int((alto-.15)/.15)):
        h, junta = y+.1+i*.15, tono(color, 1.22)
        f.quad(junta, u0, u1, h, h+.014, d+fondo/2+.012, b.near)
        for u, s in ((u0-.012, 1), (u1+.012, -1)):
            b.near.face(junta, *[f.at(u, q, d+s*e) for q, e in ((h, fondo/2), (h, -fondo/2), (h+.014, -fondo/2), (h+.014, fondo/2))])


def lamas(b, f, color, u0, u1, y0, y1, paso, ancho, d0, d1, part=None):
    """Upright fins with both flanks."""
    n = max(1, round((u1-u0)/paso))
    for i in range(n):
        u = u0+(i+.5)*(u1-u0)/n
        cinta(part or b.near, f, color, [(u-ancho/2, d0), (u-ancho/2, d1), (u+ancho/2, d1), (u+ancho/2, d0)], y0, y1)


def tablillas(b, f, color, u0, u1, y0, y1, paso, alto, d0, d1, part=None):
    """Level fins with top, front and underside."""
    n = max(1, round((y1-y0)/paso))
    for i in range(n):
        y = y0+(i+.5)*(y1-y0)/n
        banda(part or b.near, f, color, u0, u1, y-alto/2, y+alto/2, d0, d1, False)


def huecos(b, f, color, u0, u1, y0, y1, holes, cols=2, rows=1, reveal=.18, glass=VIDRIO, marco=MARCO, d=0, sill=None):
    """Wall with plain glazed openings."""
    f.wall(color, u0, u1, y0, y1, holes, d, reveal, part=b.mid)
    for h in holes:
        f.window(*h, d=d, reveal=reveal, glass=glass, frame=marco, cols=cols, rows=rows, sill=sill)


def ritmo(f, pisos, paso, ancho, lo, hi, margen=.8):
    """Even window rhythm for walls that no photo shows."""
    n = max(1, int((f.width-2*margen)//paso))
    return [(margen+(i+.5)*(f.width-2*margen)/n-ancho/2, margen+(i+.5)*(f.width-2*margen)/n+ancho/2, y+lo, y+hi)
            for y in pisos for i in range(n)]


def alero(b, f, u0, u1, y, alto, fondo, izq=0, der=0, d=0, color=TEJA, paso=.38, canto=.1):
    """Tiled skirt roof on a wall. izq and der lengthen the edge at the ends for mitred corners."""
    def at(t, k):
        return f.at(u0-izq*k+t*(u1-u0+(izq+der)*k), y+alto*(1-k), d+fondo*k)
    dark = color[0], shade(color[1], .55)
    b.mid.face(color, at(1, 1), at(0, 1), at(0, 0), at(1, 0))
    low = [(p[0], p[1], p[2]-canto) for p in (at(0, 1), at(1, 1))]
    b.mid.face(dark, low[1], low[0], at(0, 1), at(1, 1))
    b.mid.face(dark, low[0], low[1], f.at(u1, y-canto+.1, d), f.at(u0, y-canto+.1, d))
    for t, (q, r) in ((0, (low[0], f.at(u0, y-canto+.1, d))), (1, (low[1], f.at(u1, y-canto+.1, d)))):
        b.mid.face(dark, *((at(t, 1), q, r, at(t, 0)) if t else (q, at(t, 1), at(t, 0), r)))
    n = max(2, round((u1-u0+izq+der)/paso))
    k = hypot(alto, fondo)
    up = lambda p, h: (p[0]+f.n[0]*h*alto/k, p[1]+f.n[1]*h*alto/k, p[2]+h*fondo/k)
    edge = color[0], shade(color[1], .84)
    def rib(u, t, h):
        return up(f.at(u, y+alto*(1-t), d+fondo*t), h)
    for i in range(n):
        u = u0-izq+(i+.5)*(u1-u0+izq+der)/n
        t = max(0, (u0-u)/izq if izq and u < u0 else 0, (u-u1)/der if der and u > u1 else 0)
        if t > .9:
            continue
        w = paso*.27
        b.near.face(color, rib(u, 1, .05), rib(u-w, 1, .005), rib(u-w, t, .005), rib(u, t, .05))
        b.near.face(edge, rib(u+w, 1, .005), rib(u, 1, .05), rib(u, t, .05), rib(u+w, t, .005))


def mensula(b, f, color, u, y, alto=.55, fondo=.7, ancho=.16, d=0, part=None):
    """Curved bracket under an eave, drawn with three slopes."""
    line = [(0, y-alto), (fondo*.35, y-alto*.55), (fondo, y-alto*.3), (fondo, y), (0, y)]
    part = part or b.near
    for s in (0, 1):
        pts = [f.at(u+ancho*s, h, d+e) for e, h in line]
        part.face(color, *(pts if s else pts[::-1]))
    for (e, h), (g, i) in zip(line[:3], line[1:4]):
        part.face(color, f.at(u+ancho, h, d+e), f.at(u, h, d+e), f.at(u, i, d+g), f.at(u+ancho, i, d+g))


def celosia(b, f, color, u0, u1, y0, y1, d, paso=.3, w=.035):
    """Diagonal lattice clipped to a rectangle."""
    high, wide = y1-y0, u1-u0
    for s in (1, -1):
        n = int((wide+high)/paso)
        for i in range(1, n+1):
            c = i*paso
            a, e = max(0, c-high), min(wide, c)
            if e-a < .05:
                continue
            p, q = [(u0+t if s > 0 else u1-t, y0+c-t) for t in (a, e)]
            p, q = sorted((p, q))
            b.near.face(color, f.at(q[0], q[1]-w, d+s*.01), f.at(p[0], p[1]-w, d+s*.01), f.at(p[0], p[1]+w, d+s*.01), f.at(q[0], q[1]+w, d+s*.01))


def arco(b, f, color, u0, u1, spring, top, d=0, reveal=.25, n=7, borde=None, ancho=.28):
    """Fills the corners of a rectangular opening so that it reads as an arch."""
    c, r, h = (u0+u1)/2, (u1-u0)/2, top-spring
    pts = [(c-r*cos(pi*i/(2*n)), spring+h*sin(pi*i/(2*n))) for i in range(2*n+1)]
    f.shape(color, [*pts[:n+1], (u0, top)][::-1], d, b.mid)
    f.shape(color, [*pts[n:], (u1, top)][::-1], d, b.mid)
    for p, q in zip(pts, pts[1:]):
        b.mid.face(color, f.at(*q, d), f.at(*p, d), f.at(*p, d-reveal), f.at(*q, d-reveal))
    if borde:
        k = 1+ancho/r
        ring = [(c-(c-u)*k, spring+(y-spring)*(1+ancho/h)) for u, y in pts]
        for p, q, s, t in zip(pts, pts[1:], ring, ring[1:]):
            f.shape(borde, [p, s, t, q], d+.03, b.near)


def disco(b, f, color, u, y, r, d, n=14, part=None):
    f.shape(color, [(u+r*sin(tau*i/n), y+r*cos(tau*i/n)) for i in range(n)], d, part or b.near)


def escalones(part, f, color, u0, u1, d, top, n, huella=.3, alto=.16):
    """Straight steps that go down from a landing at depth d."""
    for i in range(n):
        f.box(color, u0, u1, top-(i+1)*alto-.4, top-(i+1)*alto, d-.05, d+(i+1)*huella, part, False)


def balaustres(b, f, color, u0, u1, y, alto, d, paso=.2):
    f.box(color, u0, u1, y+alto-.1, y+alto, d-.1, d+.06, b.mid, True)
    f.box(color, u0, u1, y, y+.1, d-.1, d+.06, b.mid, True)
    n = max(1, round((u1-u0)/paso))
    for i in range(n):
        u = u0+(i+.5)*(u1-u0)/n
        for lo, hi, w, e in ((y+.1, y+alto*.5, .03, .055), (y+alto*.5, y+alto-.1, .055, .03)):
            b.near.face(color, f.at(u+w, lo, d+.02), f.at(u-w, lo, d+.02), f.at(u-e, hi, d+.02), f.at(u+e, hi, d+.02))
            b.near.face(color, f.at(u-w, lo, d-.06), f.at(u+w, lo, d-.06), f.at(u+e, hi, d-.06), f.at(u-e, hi, d-.06))


def suelo(ref, name, points, color, alto=.02, pie=.4):
    """Paved platform that stands a little over the sidewalk."""
    part = scene.part('Edificios', f'Mid {name} · {ref}')
    y = max(scene.walk_y(*p) for p in points)+alto
    prisma(part, color, points, min(scene.walk_y(*p) for p in points)-pie, y)
    return y


# Aquilino de la Guardia, Calle 48 and the lanes behind ---------------------
def cristal_azul(ref='w383665944'):
    """Blue mirror glass over an open base, with a raised lobby behind wide stairs."""
    name, gris, claro, azul = 'Cristal azul', ('Concrete', '74787b'), ('Concrete', 'cbc9c2'), ('Glass', '318db5')
    osc, linea = ('Concrete', '3a3c3e'), ('Metal', '20303a')
    ring, floor = esquinas(ref), piso((-391, -857), (-367, -868), (-359, -870))
    t = Cuerpo(ref, name, [6.5], gris, ring, y=5.1, floor=floor, soffit=claro, fondo=.6, tono=('Glass', '2c76a6'))
    dentro = list(Polygon(ring).buffer(-3, join_style='mitre').exterior.coords)[:-1]
    b = Cuerpo(ref, 'Base '+name, [5.1], osc, dentro, floor=floor, fondo=.4)
    # Slab of the raised lobby over an open parking level.
    prisma(b.mid, claro, list(Polygon(ring).buffer(-.25, join_style='mitre').exterior.coords)[:-1], floor+1.25, floor+2.1)
    for f in b.quedan():
        f.quad(('Concrete', '2c2d2e'), 0, f.width, b.base, 1.25)
        f.quad(osc, 0, f.width, 2.1, 5.1)
        if f.width > 5:
            reticula(b, f, .3, f.width-.3, 2.15, 4.9, round(f.width/1.7), 1, .04, ('Glass', '27414c'))
    for f in t.edges:
        n = round(f.width/7)
        for k in range(n if f.width > 6 else 0):
            p = f.at((k+.5)*f.width/n, 0, -.9)[:2]
            b.mid.post(claro, p, p, floor-.5, floor+5.1, .32, .32, 10, False)
    def cristal(f, u0, u1, cols):
        f.quad(azul, u0, u1, 0, 6.5)
        for y in (2.55, 3.15):
            f.quad(linea, u0, u1, y, y+.09, .02, t.mid)
        for y in (.9, 5.9):
            f.quad(linea, u0, u1, y, y+.03, .02, t.near)
        for i in range(1, cols):
            f.quad(linea, u0+(u1-u0)*i/cols-.012, u0+(u1-u0)*i/cols+.012, 0, 6.5, .035, t.near)
    f, w, n, e = t.cara(348, 25.7), t.cara(258, 6.1), t.cara(348, 8.5), t.cara(78, 2.6)
    for g, cols in ((f, 17), (w, 4), (n, 6), (e, 2)):
        cristal(g, 0, g.width, cols)
    g = t.cara(348, 6.9)
    g.quad(gris, 0, g.width, 0, 6.5)
    for y in (.5, 3.7):
        g.quad(HUECO, .6, 6.3, y, y+2, .012, t.mid)
        tablillas(t, g, ('Metal', '9ea3a4'), .6, 6.3, y, y+2, .25, .05, .02, .14)
    o = t.cara(258, 22.6)
    cristal(o, 0, 6.4, 4)
    huecos(t, o, gris, 6.4, o.width, 0, 6.5, [(u, u+2.6, y, y+1.5) for y in (.8, 4) for u in (8.4, 13, 17.6)], 2)
    for g in t.quedan():
        huecos(t, g, gris, 0, g.width, 0, 6.5, [(1.2, g.width-1.2, y, y+1.45) for y in (.9, 4)], round(g.width/1.6))
    # Sign box without name over the stairs that climb into the notch.
    n.box(osc, 4.9, 15.4, -1.75, -.3, -2.4, .9, t.mid, True)
    n.box(claro, 4.76, 4.9, -1.78, -.27, -2.42, .93, t.mid, True)
    for i in range(11):
        n.box(('Concrete', 'a9a7a0'), 8.9, 15.2, -5.4, -3-i*.19, -4.9+i*.36-.02, -4.9+(i+1)*.36, t.mid)
    for u in (9, 12.05, 15.1):
        tirante(t.near, ALUMINIO, n, (u, -2.1), (u, -4.1), -4.8, .025, -1)
        for k in range(4):
            n.box(ALUMINIO, u-.02, u+.02, -3.1-k*.66, -2.15-k*.66, -4.8+k*1.25, -4.76+k*1.25, t.near, True)
    reja(b, f, ('Metal', '2c2f31'), .5, f.width-1, -.1, 1.15, .17, 2.6)
    for u in (1, 2.6, 4.2, 6, 7.6):
        x, z = n.at(u, 0, .9)[:2]
        ramas(b.near, x, z, scene.walk_y(x, z)+.45, .7, .5, 16, size=(.5, .8))
    t.finish(.35, ('Metal', '2c3a42'), False, 4)


def tono(color, k):
    return color[0], shade(color[1], k)


def pilon_rojo(ref='w383665943'):
    """Grey panel block with a mirrored curtain wall, a red pylon and a glazed porch."""
    name, gris, hondo = 'Pilón rojo', ('Concrete', '9b9da0'), ('Concrete', '55585b')
    rojo, espejo, celeste = ('Concrete', 'd0213f'), ('Glass', '3a4d57'), ('Glass', '5f8ba3')
    barra, raya = ('Metal', '20272b'), ('Metal', '3a5564')
    izq, der, sur, norte = (-403.2, -881.6), (-373.6, -902.9), (-389.2, -924.7), (-419, -903.8)
    floor, H = piso(izq, der, (-388, -884)), 16
    corte, tras = shift(izq, axis(izq, der), 4), shift(norte, axis(norte, sur), 4)
    b = Cuerpo(ref, name, [H], gris, [corte, der, sur, tras], floor=floor, fondo=1.3)
    ala = Cuerpo(ref, 'Ala '+name, [8.9], gris, [izq, corte, tras, norte], floor=floor, fondo=1.2)
    b.cara(145)
    f = b.frente(izq, der)
    f.wall(gris, 4, 36.5, b.base, H, [(5, 21, 2.4, 14.4), (21, 36.3, 5.6, 14.4), (21, 29, .1, 5.6), (29.6, 36, .1, 3.4)], reveal=.25)
    reticula(b, f, 5, 21, 2.4, 14.4, 9, 12, -.25, espejo, barra)
    reticula(b, f, 21, 36.3, 5.6, 14.4, 6, 9, -.25, celeste, raya)
    f.quad(HUECO, 21, 29, .1, 5.6, -.25)
    f.shopfront(29.6, 36, .1, 3.4, 0, .25, 4)
    for u in (8, 12, 20.6, 24.7, 28.8, 32.8):
        f.quad(hondo, u, u+.025, 14.4, H, .012, b.near)
    f.quad(hondo, 4.2, 13.8, 1.55, 2, .012, b.mid)
    f.panel(('Concrete', 'eceae8'), 30.4, 36.3, 5.9, 9.3, 0, .15)
    # Pylon and porch stand on the mapped projection.
    f.box(rojo, 13.9, 18.6, -.4, 11.9, 0, 3.1, b.mid)
    f.box(('Concrete', 'eeeceb'), 13.85, 18.65, 11.9, 12, 0, 3.15, b.mid)
    for u in (15.5, 17.2):
        f.quad(tono(rojo, .72), u, u+.03, -.1, 11.9, 3.112, b.near)
    for y in (2.9, 5.6, 8.3, 10.6):
        f.quad(tono(rojo, .72), 13.9, 18.6, y, y+.03, 3.125, b.near)
    f.box(gris, 20.4, 28.6, 9.5, 10.8, 0, 3.4, b.mid)
    f.box(('Concrete', 'd7d8d8'), 20.35, 28.65, 10.8, 10.9, 0, 3.45, b.mid)
    f.box(espejo, 20.6, 28.4, 3.3, 9.5, 0, 3.2, b.mid)
    for i in range(7):
        f.quad(barra, 20.6+7.75*i/6, 20.65+7.75*i/6, 3.3, 9.5, 3.23, b.near)
    for y in (3.3, 4.9, 6.4, 8):
        f.quad(barra, 20.6, 28.4, y, y+.05, 3.245, b.near)
    for u in (20.6, 24.3, 27.9):
        f.box(gris, u, u+.5, -.4, 3.3, 2.6, 3.1, b.mid, True)
    f.box(gris, 18.6, 20.4, -.4, 3, 0, .6, b.mid)
    f.box(('Concrete', 'e6e4df'), 12.6, 20.1, -.4, .32, 3.1, 4.1, b.mid)
    for u in (13.2, 14.6, 16, 17.4, 18.8, 19.7):
        x, z, h = f.at(u, .5, 3.7)
        ramas(b.near, x, z, h+.15, .4, .4, 11, ('6b7f3a', '7f8f45', '557035'), (.4, .7))
    suelo(ref, 'Explanada '+name, zona(f, (11.3, .05), (26.1, .05), (26.1, 6.4), (11.3, 6.4)), ('Concrete', 'b9b4a8'))
    # Low wing with its own door, blank red sign and thin canopy.
    f = ala.cara(145)
    f.wall(gris, 0, 4, ala.base, 8.9, [(.3, 3.1, .05, 2.45)], reveal=.5)
    f.quad(('Concrete', 'd8cfbf'), .3, 3.1, .05, 2.45, -.5)
    f.quad(HUECO, 1.15, 2.1, .05, 2.2, -.48, ala.near)
    f.quad(MARCO, 1.6, 1.65, .05, 2.2, -.46, ala.near)
    f.panel(rojo, .05, 3.95, 2.95, 4, 0, .22)
    f.box(('Metal', '4b4f52'), -.3, 3.9, 2.55, 2.67, 0, 1.3, ala.mid)
    f = ala.cara(235)
    huecos(ala, f, gris, 0, f.width, ala.base, 8.9, [(u, u+2.2, y, y+1.2) for y in (1.2, 5) for u in (4, 10, 16, 22)])
    f = ala.cara(55)
    b.cara(235).quad(gris, 0, f.width, 8.9, H)
    # North-east side: hanging box of glass and panels over a raised terrace.
    f = b.cara(55)
    f.wall(gris, 0, f.width, b.base, H, [(0, 22.6, 6.1, 14.4), (0, 24.9, .9, 4.8)], reveal=.3)
    reticula(b, f, 0, 22.6, 6.1, 14.4, 16, 4, -.3, celeste, raya)
    f.quad(hondo, 0, 24.9, .9, 4.8, -.3)
    reticula(b, f, .6, 15, .9, 3.9, 9, 1, -.26, ('Glass', '22333a'))
    for y0, y1 in ((4.35, 5.8), (9.1, 12.4)):
        f.box(gris, 3.4, 20.8, y0, y1, -.3, 2.1, b.mid)
        for u in (7.7, 12, 16.4):
            f.quad(hondo, u, u+.025, y0, y1, 2.112, b.near)
    f.box(celeste, 3.5, 20.7, 5.8, 9.1, -.3, 1.95, b.mid)
    for i in range(1, 11):
        f.quad(raya, 3.5+1.56*i, 3.53+1.56*i, 5.8, 9.1, 1.97, b.near)
    f.box(('Concrete', 'b5b3ad'), 5.1, 5.8, .9, 4.35, -.2, .5, b.mid)
    # Terrace with its two-level wall, rail and side stairs.
    f.box(hondo, 0, 14.2, b.base, .9, 0, 1.95, b.mid)
    f.box(('Concrete', '7b7d7f'), 0, 14.2, b.base, 1.45, 1.95, 2.15, b.mid, True)
    f.box(('Concrete', '7b7d7f'), 14.2, 24.9, b.base, 1.05, 1.95, 2.2, b.mid, True)
    f.box(('Concrete', 'dddcd7'), 14.1, 14.22, b.base, 1.5, 1.9, 2.24, b.near, True)
    for h in (1.8, 2.15, 2.5):
        f.box(ALUMINIO, 0, 14, h-.035, h, 1.98, 2.015, b.near, True)
        f.box(ALUMINIO, 17.3, 24.8, h-.3, h-.265, 1.98, 2.015, b.near, True)
        tirante(b.near, ALUMINIO, f, (14, h), (17.3, h-.28), 1.99, .02)
    for u in [1.7*i for i in range(9)]+[17.3, 19, 21, 23, 24.8]:
        f.box(ALUMINIO, u, u+.045, 1, 2.5 if u < 14 else 2.2, 1.97, 2.03, b.near, True)
    for i in range(6):
        f.box(hondo, 14.3+i*.5, 14.8+i*.5, b.base, .9-i*.16, .4, 1.9, b.mid)
    # Red fin that closes the gap to the next building.
    f.box(gris, 26.95, 30.6, 3.2, H, -2.4, -.4, b.mid, True)
    f.box(rojo, 25.5, 30.6, 3.1, H+.05, -.35, .12, b.mid, True)
    f.box(('Concrete', 'dfe0df'), 30.6, 30.85, 3.1, H+.05, -.35, .14, b.mid, True)
    for o in (b, ala):
        for g in o.quedan():
            filas = (1, 4.8, 8.6, 12.3) if o is b else (1, 4.8)
            huecos(o, g, gris, 0, g.width, o.base, o.height, ritmo(g, filas, 5, 2.4, .2, 1.5) if g.width > 5 and g is not f else [])
    b.finish(.5, windows=False, units=5)
    ala.finish(.4, windows=False, units=1)


def lamas_grises(ref='w1212654380'):
    """Parking and shop block wrapped in upright grey fins, with a big blank red banner."""
    name, blanco, lama = 'Lamas grises', ('Concrete', 'e2e2de'), ('Metal', 'c6cacd')
    negro, rojo = ('Concrete', '191b1e'), ('Concrete', 'd0392c')
    este, norte, sur, oeste = (-390.1, -929.5), (-413.5, -961), (-408.5, -915.9), (-432, -947.5)
    b = Cuerpo(ref, name, [13.3], blanco, [este, norte, oeste, sur], floor=piso(norte, este), fondo=1, tono=('Concrete', '6d7072'))
    f = b.cara(53)
    W = f.width
    # Shop storey.
    f.wall(blanco, 0, W, b.base, 3.7, [(2.5, 8.1, .85, 2.9), (9, 17.2, .85, 2.9), (18.1, 26.2, .85, 2.9), (27.6, 33.6, b.base, 3.1)], reveal=.5)
    for u0, u1, n in ((2.5, 8.1, 3), (9, 17.2, 4), (18.1, 26.2, 4)):
        f.window(u0, u1, .85, 2.9, reveal=.5, glass=HUECO, frame=('Metal', '55595b'), cols=n)
    f.box(('Concrete', '9a9b98'), 2.3, 26.6, b.base, .55, 0, .75, b.mid)
    f.quad(negro, 27.6, 33.6, b.base, 3.1, -.5)
    f.quad(('Concrete', '34373a'), 30.6, 33.4, b.base+.2, 2.7, -.47, b.near)
    f.box(('Metal', 'e0dfda'), 27.95, 28.05, b.base, 2.9, .45, .55, b.near, True)
    # Ribbed canopy.
    f.wedge(('Metal', 'aeb2b4'), .9, 34.9, 4.4, 3.85, 0, .95, .1, b.mid)
    for i in range(85):
        f.quad(('Metal', 'd3d5d5'), 1+i*.4, 1.2+i*.4, 3.6, 3.86, .97, b.near)
    # Fins over dark floors.
    f.wall(blanco, 0, W, 3.7, 13.3, [(.5, 34.9, 4.4, 13.1)], reveal=.6)
    f.quad(negro, .5, 34.9, 4.4, 13.1, -.6)
    for y in (7.2, 10.2):
        f.box(('Concrete', '5b5f63'), .5, 34.9, y, y+.3, -.6, -.3, b.mid)
    for u0, u1, y in ((.55, 7.5, 13.2), (7.5, 27.6, 6.1), (27.6, 34.9, 13.2)):
        lamas(b, f, lama, u0, u1, 4.42, y, .29, .13, .02, .1)
    for u0, u1 in ((.5, 7.4), (27.7, 34.9)):
        f.quad(('Metal', '3d4347'), u0, u1, 4.4, 13.1, -.28, b.mid)
        f.quad(('Concrete', '7d8288'), u0, u1, 8.6, 9, -.25, b.mid)
    f.box(rojo, 7.4, 27.7, 6, 13.3, .13, .3, b.mid, True)
    f.box(('Concrete', 'eeeeea'), 34.9, 36, b.base, 13.6, 0, .35, b.mid)
    f.quad(('Concrete', 'c6ccd0'), 36, W, b.base, 13.3, .012, b.mid)
    f.box(('Concrete', 'a09d94'), 33.9, W+1.8, b.base, 2.2, 1.4, 1.6, b.mid, True)
    def marco(g, tramos, bajos):
        """White frame with fin panels."""
        g.wall(blanco, 0, g.width, b.base, 13.3, [(*t, 4.2, 12.9) for t in tramos]+bajos, reveal=.6)
        for t in tramos:
            g.quad(negro, *t, 4.2, 12.9, -.6)
            for y in (6.9, 9.8):
                g.box(('Concrete', 'b9bbb9'), *t, y, y+.28, -.6, -.16, b.mid)
            lamas(b, g, lama, *t, 4.22, 12.88, .31, .12, -.14, .1)
        for h in bajos:
            g.quad(negro, *h, -.6)
    g = b.cara(324)
    marco(g, [(1, 10.6), (12, 21.9)], [(1.2, 9.6, b.base, 3), (12.4, 21.5, b.base, 3)])
    g.box(('Concrete', 'f0f0ec'), 10.7, 11.9, b.base, 13.4, 0, .45, b.mid)
    marco(b.cara(233), [(1, 12.4), (13.6, 25.4), (26.6, 38.2)], [(u, u+8, .9, 2.8) for u in (2.4, 15.4, 28.4)])
    g = b.cara(144)
    huecos(b, g, ('Concrete', 'bfc1bf'), 0, g.width, b.base, 13.3, ritmo(g, (4.6, 7.6, 10.6), 5.2, 2, 0, 1.3))
    b.finish(.2, windows=False, units=3)
    # Open roof storey on white posts.
    prisma(b.mid, ('Metal', '4a4e50'), list(b.shape.buffer(-1, join_style='mitre').exterior.coords)[:-1], b.floor+15.1, b.floor+15.3)
    prisma(b.lejos, ('Concrete', '8f8f8b'), zona(f, (6, -6), (20, -6), (20, -17), (6, -17)), b.floor+13.2, b.floor+15.05)
    for g in b.edges:
        n = 12 if g is f else round(g.width/3.3)
        for i in range(n):
            u = 1.2+i*(g.width-2.6)/(n-1)
            g.box(blanco, u, u+.16, 13.3, 15.1, -1.3, -1.1, b.mid, True)
            if g is f and 1 < i < 7:
                g.quad(rojo if i in (2, 5, 6) else ('Glass', '2b3338'), u+.16, u+3.3, 13.5, 15.1, -1.25, b.mid)


def persianas(ref='w383649415'):
    """Bank with level white louvres around two storeys, on a dark stone base."""
    name, crema, piedra = 'Persianas horizontales', ('Concrete', 'd2cbb6'), ('Concrete', '353335')
    claro, lama = ('Concrete', 'dcdcd8'), ('Metal', 'd5d8da')
    ring, floor = esquinas(ref), piso((-416.2, -1004.7), (-399.3, -980.8))
    bajo = Cuerpo(ref, 'Base '+name, [5.4], piedra, list(Polygon(ring).buffer(-4.2, join_style='mitre').exterior.coords)[:-1], floor=floor, fondo=.5)
    b = Cuerpo(ref, name, [11.2], crema, ring, y=5.4, floor=floor, soffit=claro, fondo=1)
    for g in bajo.quedan():
        g.quad(('Concrete', '6a6965'), 0, g.width, bajo.base, 5.4)
        if g.width > 12:
            reticula(bajo, g, 1, g.width-1, .9, 4.6, round(g.width/1.5), 1, .05, ('Glass', '9fa9a3'), MARCO)
    f = b.cara(235)
    W = f.width
    g = bajo.frente(f.at(0, 0)[:2], f.at(W, 0)[:2])
    # Stone block on the left, recessed lobby behind steps on the right.
    prisma(bajo.lejos, piedra, zona(g, (.3, -.3), (12.7, -.3), (12.7, -4.3), (.3, -4.3)), floor-.5, floor+5.3)
    g.wall(piedra, 0, 13, bajo.base, 5.4, [(2.4, 5.6, 2.2, 2.75), (6.7, 11.9, 2.2, 2.75)], reveal=.2)
    for u0, u1 in ((2.4, 5.6), (6.7, 11.9)):
        g.window(u0, u1, 2.2, 2.75, reveal=.2, glass=('Glass', 'b9c4c0'), frame=MARCO, cols=2 if u1 > 6 else 1)
    for y in (.55, 1.1, 1.65, 3.3, 3.85, 4.4, 4.95):
        g.quad(tono(piedra, .7), 0, 13, y, y+.02, .012, bajo.near)
    for u, s in ((13, 0), (0, 1)):
        q = [g.at(u, bajo.base, -4.25), g.at(u, bajo.base, 0), g.at(u, 5.4, 0), g.at(u, 5.4, -4.25)]
        bajo.mid.face(piedra, *(q[::-1] if s else q))
    g.box(('Concrete', 'bdbcb6'), 13, W, bajo.base, .75, -4.25, -1.3, bajo.mid)
    for i in range(4):
        g.box(('Concrete', 'c9c7c0'), 13.05, 20.1, bajo.base, .75-(i+1)*.17, -1.3+i*.34, -1.3+(i+1)*.34, bajo.mid)
    g.box(piedra, 20.1, 27.2, bajo.base, 1.5, -.35, 0, bajo.mid, True)
    g.box(piedra, 26.9, 27.2, bajo.base, 1.5, -4, -.35, bajo.mid, True)
    for u in (13.9, 20.3, 26.4):
        g.box(claro, u, u+.62, .5, 5.4, -1.15, -.55, bajo.mid, True)
    def cajon(h, u0, u1):
        """Louvre box that overhangs the base and turns the corner."""
        h.quad(('Glass', '3f5059'), u0, u1, .1, 5.1, .02, b.mid)
        n = round((u1-u0)/3)
        for i in range(n):
            u, hoja_azul = u0+(i+.1)*(u1-u0)/n, i % 5 == 1
            h.quad(('Concrete', '2b489c') if hoja_azul else ('Concrete', 'a7a9a8'), u, u+(1.1 if hoja_azul else 1.7), .2, 5, .05, b.mid)
        for y in (-.12, 5.1):
            h.box(claro, u0, u1, y, y+.2, 0, 1.15, b.mid, True)
        tablillas(b, h, lama, u0, u1, .1, 5.1, .29, .11, .95, 1.15)
        n = round((u1-u0)/1.6)
        for i in range(n+1):
            u = min(u1-.05, u0+i*(u1-u0)/n)
            h.quad(('Metal', '8f9496'), u, u+.05, .1, 5.1, .93, b.near)
    def alto(h, tiras):
        """Cream storey with recessed louvre strips."""
        h.wall(crema, 0, h.width, 5.3, 11.2, [(*t, 6.7, 9.2) for t in tiras], reveal=.5)
        for t in tiras:
            h.quad(('Glass', '2f3c44'), *t, 6.7, 9.2, -.5)
            tablillas(b, h, lama, *t, 6.7, 9.2, .28, .1, -.32, -.14)
        for i in range(1, round(h.width/2.4)):
            h.quad(tono(crema, .84), i*2.4, i*2.4+.02, 9.2, 11.2, .012, b.near)
        h.quad(tono(crema, .84), 0, h.width, 10.2, 10.22, .012, b.near)
    f.quad(piedra, 0, 2.5, 0, 5.3)
    f.quad(crema, 2.5, W, 0, 5.3)
    f.box(MARCO, .45, 1.9, .9, 3.7, 0, .06, b.mid)
    f.quad(('Glass', '8fa3a6'), .55, 1.8, 1, 3.6, .075, b.near)
    cajon(f, 2.5, W+1.13)
    alto(f, [(2.5, W-2)])
    s = b.cara(145)
    s.quad(crema, 0, s.width, 0, 5.3)
    cajon(s, 0, 40)
    alto(s, [(3, 15), (17, 29), (31, 41)])
    for h in b.quedan():
        huecos(b, h, crema, 0, h.width, 0, 11.2, ritmo(h, (1, 6.6), 4.6, 2.4, 0, 1.6))
    for h in b.edges:
        n = round(h.width/7)
        for i in range(n if h.width > 9 and h is not f else 0):
            p = h.at((i+.5)*h.width/n, 0, -.8)[:2]
            bajo.mid.post(claro, p, p, floor-.5, floor+5.4, .32, .32, 10, False)
    b.finish(.3, windows=False, units=6)


def solar_con_reja(ref='w383665942'):
    """Paved lot behind a low wall with bars, where a small shed is mapped."""
    a, c, d, e = (-427, -876), (-424.5, -877.6), (-428, -882.7), (-430.4, -881.1)
    mid, near = scene.part('Edificios', f'Mid Cuerpo Tapia del solar · {ref}'), scene.part('Detalle de fachadas', f'Near Reja del solar · {ref}')
    floor, hierro = piso(a, c), ('Metal', '2a2c30')
    suelo(ref, 'Firme del solar', [a, c, d, e], ('Concrete', 'b7b3a9'))
    f = Front(mid, near, c, a, floor)
    f.box(('Concrete', 'c9c6bd'), -2.4, 5.3, -.5, .95, .3, .48, mid, True)
    f.box(('Concrete', 'b3b0a7'), -2.4, 5.3, .95, 1.02, .26, .52, mid, True)
    for y in (1.15, 2.1):
        f.box(hierro, -2.4, 5.3, y, y+.05, .37, .41, mid, True)
    for u in (-2.4, .15, 2.7, 5.2):
        f.box(hierro, u, u+.1, 1.02, 2.4, .34, .44, mid, True)
    for i in range(50):
        f.quad(hierro, -2.3+i*.15, -2.275+i*.15, 1.02, 2.3, .43, near)
    scene.counts['solares'] += 1


def toldos_rayados(ref='w383649416'):
    """Long restaurant with steep red and white awnings between dark piers."""
    name, topo, pilar = 'Toldos rayados', ('Concrete', '8b7f71'), ('Concrete', '4b4540')
    rojo, blanco, ocre = ('Concrete', 'b5303c'), ('Concrete', 'dfd9d0'), ('Concrete', 'c99a55')
    marron = ('Metal', '3a3532')
    b = Cuerpo(ref, name, [8.4], topo, floor=piso((-427.7, -938.2), (-456.1, -932)), fondo=.9)
    def toldo(g, x0, x1):
        for i in range(6):
            g.wedge(rojo if i % 2 else blanco, x0+(x1-x0)*i/6, x0+(x1-x0)*(i+1)/6, 6.7, 3.25, .05, 1.1, .04, b.mid)
    f = b.cara(348)
    W, T = f.width, 24.4
    ejes = [0, 4.5, 9.2, 14.2, 19.3, T]
    vanos = list(zip(ejes, ejes[1:]))
    f.wall(topo, 0, T, b.base, 8.4, [(u+.3, v-.2, 1.45, 3.3) for u, v in vanos], reveal=.35)
    for u, v in vanos:
        f.window(u+.3, v-.2, 1.45, 3.3, reveal=.35, glass=HUECO, frame=marron, cols=3)
        f.box(pilar, v-.18, v+.27 if v < T else v, b.base, 6.9, 0, .3, b.mid)
        toldo(f, u+.34, v-.22)
        f.box(('Concrete', '9c9284'), u+.3, v-.18, b.base, 1.2, 0, .12, b.near)
        for k in range(2):
            x, z, h = f.at(u+1.3+k*2.1, 1.55, .62)
            ramas(b.near, x, z, h+.35, .6, .55, 11, size=(.5, .85))
    f.box(pilar, 0, T, 7.95, 8.75, -.3, .22, b.mid, True)
    # Entrance tower with a blank ochre panel over a red band.
    f.wall(pilar, T, W, b.base, 9.9, [(T+.7, W-.7, b.base, 4.3)], reveal=1.6)
    f.quad(HUECO, T+.7, W-.7, b.base, 4.3, -1.6)
    reticula(b, f, T+.7, W-.7, .02, 3.2, 4, 1, -1.5, ('Glass', '27282a'), ('Metal', '6b655f'))
    f.box(ocre, T+.35, W-.35, 6, 9.4, 0, .1, b.mid)
    f.panel(rojo, T+.5, W-.5, 4.6, 5.6, 0, .18)
    f.box(pilar, T-.1, W+.12, 9.9, 10.15, -.3, .25, b.mid, True)
    prisma(b.mid, pilar, zona(f, (T, -.02), (W, -.02), (W, -4.2), (T, -4.2)), b.floor+8.4, b.floor+9.9)
    # Brick planter with a white balustrade, and a dense shrub at the corner.
    f.box(('Concrete', '9b5a41'), 5.3, 9.4, b.base, .95, 1.2, 2.4, b.mid)
    balaustres(b, f, ('Concrete', 'e3e0d8'), 5.4, 9.3, .95, .6, 2.3)
    for u in (.9, 2.4, 3.9):
        x, z, h = f.at(u, 1.1, 1.5)
        ramas(b.near, x, z, h, .9, 1.1, 24, size=(.7, 1.1))
    for g in b.quedan():
        n = int((g.width-1)//4.6) if g.width > 9 else 0
        hs = [(1.2+4.6*i, 4+4.6*i, 1.45, 3.3) for i in range(n)]
        g.wall(topo, 0, g.width, b.base, 8.4, hs, reveal=.3)
        for h in hs:
            g.window(*h, reveal=.3, glass=HUECO, frame=marron, cols=2)
            if g.n[1] < .5:
                toldo(g, h[0]-.3, h[1]+.3)
        if g.width > 2:
            g.box(pilar, 0, g.width, 7.95, 8.4, 0, .2, b.mid)
    b.finish(.35, pilar, False, 6)


# Calle Uruguay and Calle 47 -------------------------------------------------
def celosia_tejida(ref='w1221221263'):
    """Narrow office block behind a woven screen of bowed metal panels.

    The map tags one storey. The captures show three tall lower levels and a
    screen of about six storeys. Its top is read against the storeys of the
    Twin Towers and the parking decks of Tower One.
    """
    name, blanco, gris = 'Celosía tejida', ('Concrete', 'e3e5e6'), ('Concrete', 'b4b9bb')
    metal, lente, negro = ('Metal', 'a3a8aa'), ('Concrete', '26292b'), ('Concrete', '2a2d30')
    ring = esquinas(ref)
    a, c = (-515.56, -739.18), (-529.56, -736.28)
    floor, H, BAJO, ALTO = piso(a, c), 26.8, 8.7, 25.2
    g = Front(None, None, c, a, floor)
    L = dist(a, (-507.3, -699.76))
    b = Cuerpo(ref, name, [H], gris, ring, floor=floor, masa=zona(g, (.6, -5.3), (g.width-.6, -5.3), (g.width-.6, .6-L), (.6, .6-L)))
    prisma(b.lejos, gris, zona(g, (.6, -.7), (g.width-.6, -.7), (g.width-.6, -5.3), (.6, -5.3)), floor+4.7, floor+H-.06)
    for g in b.edges:
        if g.n[1] < -.9:
            b.done.add(b.edges.index(g))
    f = b.frente(a, c)
    W, V = f.width, 11.2
    L0, L1 = .55, W-.6
    # White frame, its lower beam and the jamb beside the second glazing.
    f.quad(blanco, 0, W, BAJO, H)
    for u0, u1, y0, y1 in ((0, L0, 5.9, H), (L1, W, 4.6, H), (L0, L1, ALTO, H), (L0, V, 8.25, BAJO), (V-.4, V, 5.9, 8.25)):
        f.box(blanco, u0, u1, y0, y1, 0, .5, b.mid)
    f.quad(tono(blanco, .8), 0, W, ALTO+.85, ALTO+.87, .512, b.near)
    f.quad(tono(metal, .78), L0, L1, BAJO, ALTO, .02, b.mid)
    f.quad(gris, V, W, 4.4, BAJO)
    f.quad(tono(metal, .78), V, L1, 5.3, BAJO, .02, b.mid)
    # Each strip bows out and in along the front. The next strip does the opposite, so a lens opens under every second panel.
    filas, n = 17, 6
    w, h = (L1-L0)/7.5, (ALTO-BAJO)/filas
    ini = L0-w/2
    def panza(u, k):
        """Depth of strip k at u."""
        s = sin(pi*(u-ini)/w)*(1 if k % 2 else -1)
        return .22+(.17 if s > 0 else .12)*s
    def tira(k, j0, j1, y0, y1):
        for j in range(j0, j1):
            arc = [max(L0, ini+w*(j+i/n)) for i in range(n+1)]
            arc = [L0]*(arc[-1] > L0 and arc[0] == L0)+[u for u in arc if u > L0 or arc[0] > L0]
            arc = sorted(set(arc))
            for p, q in zip(arc, arc[1:]):
                s = (panza(p, k)+panza(q, k))/2-.22
                b.near.face(tono(metal, 1+s*.7), f.at(q, y0, panza(q, k)), f.at(p, y0, panza(p, k)), f.at(p, y1, panza(p, k)), f.at(q, y1, panza(q, k)))
            if (j % 2 == 0) == bool(k % 2):
                # Lens under and over the panel that stands out.
                for y, under in ((y0+.004, True), (y1-.004, False)):
                    pts = [f.at(u, y, panza(u, k)) for u in arc]+[f.at(u, y, panza(u, k+1)) for u in (arc[-2:0:-1] if j else arc[-2::-1])]
                    b.near.face(lente if under else metal, *(pts[::-1] if under else pts))
            f.quad(tono(metal, .74), max(L0, ini+j*w), max(L0, ini+j*w)+.02, y0, y1, .228, b.near)
    for k in range(filas):
        tira(k, 0, 8, BAJO+k*h, BAJO+(k+1)*h)
        for j in range(1, 8):
            if (j % 2 == 0) == bool(k % 2):
                f.shape(lente, [(ini+(j+.1)*w, BAJO+k*h), (ini+(j+.5)*w, BAJO+k*h+.13), (ini+(j+.9)*w, BAJO+k*h)], .035, b.mid)
    for k in (-1, -2, -3):
        tira(k, 7, 8, BAJO+k*h, BAJO+(k+1)*h)
    # Second glazing behind white fins of uneven spacing.
    f.quad(HUECO, 0, V, 5.9, 8.25, -.35)
    b.mid.face(blanco, f.at(0, 5.9, -.35), f.at(V, 5.9, -.35), f.at(V, 5.9, .1), f.at(0, 5.9, .1))
    b.mid.face(blanco, f.at(0, 8.25, .1), f.at(V, 8.25, .1), f.at(V, 8.25, -.35), f.at(0, 8.25, -.35))
    for u in (.05, .75, 1.25, 1.75, 2.9, 3.95, 5.5, 6.75, 8.1, 8.75, 9.75, 10.1):
        f.box(('Metal', 'cfd6da'), u, u+.09, 5.9, 8.25, -.35, .02, b.near)
    f.box(MARCO, 1.3, V-.4, 6.35, 6.42, -.35, -.25, b.near)
    # Blank sign band with its white end.
    f.box(negro, -.05, V+.1, 4.4, 5.85, -.35, .75, b.mid, True)
    f.box(blanco, -.17, -.05, 4.35, 5.9, -.35, .78, b.mid, True)
    f.quad(('Concrete', '3b3f42'), .15, V-.1, 4.55, 5.7, .765, b.near)
    # Ground floor glass with slender white mullions and a double door.
    f.quad(HUECO, 0, V, b.base, 4.4, -.6)
    f.box(('Concrete', '8f8b84'), 0, V, b.base, .15, -.6, .3, b.mid)
    f.quad(('Concrete', '55595b'), 0, V, 4.4, 4.41, -.3)
    for u in (.05, 1.3, 2.4, 3.3, 4.3, 5.2, 6.4, 7.6, 8.5, 9.1, 10.2, V-.12):
        f.box(MARCO, u, u+.07, .15, 4.4, -.6, -.5, b.near)
    for y in (.95, 3.6):
        for u0, u1 in ((0, 3.3), (5.2, V)) if y < 2 else ((0, V),):
            f.box(MARCO, u0, u1, y, y+.05, -.6, -.52, b.near)
    for u in (3.37, 4.18, 4.4, 5.13):
        f.box(('Metal', 'aeb3b5'), u, u+.06, .15, 2.5, -.6, -.48, b.near)
    f.box(('Metal', 'aeb3b5'), 3.37, 5.19, 2.5, 2.58, -.6, -.48, b.near)
    f.box(blanco, V-.05, V+.3, b.base, 4.4, -.6, .3, b.mid, True)
    # Driveway under a white soffit that rises and swings out towards the west.
    f.quad(('Concrete', '191b1c'), V+.3, W, b.base, 4.6, -5)
    b.mid.face(('Concrete', '3a3c3d'), f.at(V+.3, b.base, -.6), f.at(V+.3, b.base, -5), f.at(V+.3, 4.6, -5), f.at(V+.3, 4.6, -.6))
    b.mid.face(('Concrete', '4a4d4e'), f.at(W, b.base, -5), f.at(W, b.base, 0), f.at(W, 4.6, 0), f.at(W, 4.6, -5))
    b.mid.face(('Concrete', '8e9294'), f.at(V+.3, 4.4, 0), f.at(W, 4.4, 0), f.at(W, 4.4, -5), f.at(V+.3, 4.4, -5))
    f.box(('Concrete', '9aa0a2'), W-.45, W, b.base, 4.5, -.5, 0, b.mid, True)
    alas = [(V+.1, .75), (W+.35, 2.45), (W+.35, 0), (V+.1, 0)]
    lo = [f.at(u, 4.4+.28*max(0, u-V)*(d/2.45), d) for u, d in alas]
    hi = [f.at(u, 5.85+.1*max(0, u-V), d) for u, d in alas]
    b.mid.solid(blanco, lo[::-1], hi[::-1])
    suelo(ref, 'Rampa '+name, zona(f, (0, .35), (W, .35), (W, 2.4), (0, 2.4)), ('Concrete', '8b7468'))
    x, z, y = f.at(.9, .6, 1.7)
    b.near.post(('Foliage', '6d5b3f'), (x, z), (x, z), y-1.1, y+1.2, .07, .05, 6)
    for i in range(9):
        t = tau*i/9+.3
        b.near.tube(('Foliage', '3d6a2c'), [(x, z, y+1.2), (x+.6*cos(t), z+.6*sin(t), y+1.65), (x+1.2*cos(t), z+1.2*sin(t), y+1.15)], .07, 3)
    ramas(b.near, x, z, y+1.25, 1, .5, 24, size=(.4, .8))
    # Blank flanks, a blue glass strip on the roof edge and a service core.
    for g in b.quedan():
        g.quad(gris, 0, g.width, b.base, H)
        for y in (8.7, 14.2, 19.7, 25.2):
            g.quad(tono(gris, .86), 0, g.width, y, y+.03, .012, b.near)
    b.finish(.25, blanco, False, 4)
    azul = ('Glass', '3f6f9e')
    f.box(azul, .3, W-.3, H, H+1.4, -.75, -.6, b.mid, True)
    for i in range(10):
        f.quad(ALUMINIO, .3+i*1.5, .34+i*1.5, H, H+1.4, -.58, b.near)
    for u0, u1 in ((.3, .45), (W-.45, W-.3)):
        f.box(azul, u0, u1, H, H+1.4, -12, -.75, b.mid, True)
    prisma(b.lejos, gris, zona(f, (4, -14), (10.5, -14), (10.5, -21), (4, -21)), b.floor+H-.1, b.floor+H+2.2)


def casa_amarilla(ref='w383649420'):
    """Three-storey tiled apartment house with arches, scalloped parapets and plant boxes."""
    name, ocre, blanco = 'Casa amarilla de apartamentos', ('Concrete', 'e6d29f'), ('Concrete', 'f1eee6')
    teja, piedra, verde = ('Concrete', 'b3674a'), ('Concrete', 'a39d90'), ('Metal', '2f6b4a')
    b = Cuerpo(ref, name, [12.1], ocre, floor=piso((-704.5, -917.6), (-696.1, -917.7)), masa=[
        (-712, -935.3), (-708.3, -918.2), (-704, -919), (-703.9, -917.5), (-696.9, -919), (-697, -921), (-693.5, -921.7), (-697.3, -938.7)], roof=teja)
    FF, H = (.5, 4.1, 7.7), 3.6
    c, l, r = b.cara(169, 8.3), b.cara(168, 4.7), b.cara(168, 4)
    # Central bay: paired tall windows on planter sills under tiled skirts.
    pares = (.25, 1.6), (1.85, 3.2), (5.1, 6.45), (6.7, 8.05)
    vanos = [(u0, u1, y+.75, y+2.55) for y in FF[1:] for u0, u1 in pares]
    bajos = [(.5, 1.5, 1.35, 2.9), (1.8, 2.8, 1.35, 2.9), (3.45, 4.85, .5, 3.05), (5.5, 6.5, 1.35, 2.9), (6.8, 7.8, 1.35, 2.9)]
    c.wall(ocre, 0, c.width, b.base, 12.1, vanos+bajos, reveal=.22)
    for h in vanos+bajos:
        if h[0] != 3.45:
            c.window(*h, reveal=.22, glass=HUECO, frame=('Metal', '4b3a2c'), cols=2, rows=2)
    c.quad(('Metal', '5b3a25'), 3.45, 4.85, .5, 3.05, -.22)
    for u in (3.55, 4.2):
        for y in (.65, 1.75):
            c.box(('Metal', '6f4a30'), u, u+.55, y, y+.95, -.22, -.17, b.near)
    c.box(piedra, 0, c.width, b.base, .75, 0, .1, b.mid)
    for i in range(34):
        u, y = .15+(i % 17)*.48, -.1+(i//17)*.45
        c.box(tono(piedra, .82+.05*(i*7 % 6)), u, u+.4, y-.1, y+.28, .1, .14, b.near)
    escalones(b.mid, c, ('Concrete', 'b9a58c'), 3.3, 5, .1, .5, 3)
    for n, y in enumerate(FF[1:]):
        for u0, u1 in ((.1, 3.35), (4.95, 8.2)):
            c.box(ocre, u0, u1, y+.15, y+.68, 0, .5, b.mid)
            c.box(blanco, u0-.04, u1+.04, y+.68, y+.75, 0, .55, b.mid)
            for k in range(6):
                if n or u0 < 1:
                    x, z, h = c.at(u0+.3+k*.53, y+.85, .33)
                    ramas(b.near, x, z, h, .3, .2, 5, size=(.25, .45))
            for k in range(3):
                mensula(b, c, blanco, u0+.2+k*1.3, y+.15, .3, .42, .14)
    # White scrolls over the door.
    for y, a in ((3.75, .55), (4.5, .4), (8.1, .45)):
        for s in (-1, 1):
            pts = [(4.15+s*a*t, y+.28*sin(pi*t*1.3)) for t in (0, .25, .5, .75, 1)]
            for p, q in zip(pts, pts[1:]):
                c.box(blanco, min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])+.09, 0, .07, b.near)
    for k in range(6):
        t, u = pi*k/6, pi*(k+1)/6
        b.mid.face(verde, c.at(4.15-.95*cos(u), 3.1+.55*sin(u), .05), c.at(4.15-.95*cos(t), 3.1+.55*sin(t), .05), c.at(4.15-.95*cos(t), 3.1, .9), c.at(4.15-.95*cos(u), 3.1, .9))
    # Side loggias: lattice, scalloped white parapets, stone piers and arches below.
    def loggia(f, izq):
        w = f.width
        u0, u1 = .25, w-.25
        huecos_ = [(u0, u1, y+.05, y+2.75) for y in FF[1:]]
        bajo = [(.1, 1.2, .5, 2.7), (1.55, w-.3, 1.2, 2.9)] if izq else [(.6, w-.6, .5, 2.9)]
        f.wall(ocre, 0, w, b.base, 3.6, bajo, reveal=.9)
        f.wall(blanco, 0, w, 3.6, 12.1, huecos_, reveal=.9)
        for h in huecos_+bajo:
            f.quad(('Concrete', '4a4133'), *h, -.9)
        for h in bajo:
            arco(b, f, ocre, h[0], h[1], h[3]-.55, h[3], borde=piedra, ancho=.2)
        for a, c in ((1.25, w),) if izq else ((0, .6), (w-.6, w)):
            f.box(piedra, a, c, b.base, 1.15, 0, .1, b.mid)
        for y in FF[1:]:
            f.quad(HUECO, u0+.5, u1-.6, y+.1, y+2.3, -.87, b.near)
            n = max(3, round((u1-u0)/.75))
            s = (u1-u0)/n
            f.box(blanco, u0, u1, y+.05, y+.8, -.12, .03, b.mid, True)
            for i in range(n):
                a = u0+i*s
                f.shape(blanco, [(a, y+.8), (a+.1*s, y+.96), (a+.5*s, y+1.05), (a+.9*s, y+.96), (a+s, y+.8)], .03, b.near)
                f.shape(blanco, [(a+s, y+.8), (a+.9*s, y+.96), (a+.5*s, y+1.05), (a+.1*s, y+.96), (a, y+.8)], -.03, b.near)
            celosia(b, f, verde, u0, u0+1, y+1.1, y+2.75, -.05, .26, .016)
            celosia(b, f, verde, u1-.5, u1, y+1.1, y+2.75, -.05, .26, .016)
            arco(b, f, blanco, u0, u1, y+2.35, y+2.75)
        if izq:
            f.quad(verde, .1, 1.2, .5, 2.7, -.5)
            for i in range(5):
                f.box(tono(verde, 1.25), .18+i*.2, .22+i*.2, .5, 2.7, -.5, -.46, b.near)
    loggia(l, False)
    loggia(r, True)
    e, o = b.cara(78, 19.8), b.cara(258, 20.1)
    for g, cols in ((e, 8), (o, 7)):
        paso = (g.width-1)/cols
        hs = [(.5+(i+.5)*paso-.45, .5+(i+.5)*paso+.45, y+1, y+2.5) for y in FF for i in range(cols)]
        huecos(b, g, ocre, 0, g.width, b.base, 12.1, hs, 1, 2, .14, HUECO, ('Metal', 'cfc9b8'), sill=blanco)
        for i, h in enumerate(hs):
            if (i*5+cols) % 7 < 2:
                g.cooler(h[0], h[2]-.75)
    for g in b.quedan():
        if g.width > 10:
            huecos(b, g, ocre, 0, g.width, b.base, 12.1, ritmo(g, FF, 3, 1, 1, 2.4), 2)
        else:
            g.wall(ocre, 0, g.width, b.base, 12.1)
    # Tile skirts on every storey and the roof.
    for y in (3.55, 7.15, 11.05):
        alero(b, c, 0, c.width, y, .55, .95, .95, .95, color=teja)
        for g in (l, r):
            alero(b, g, 0, g.width, y, .55, .8, color=teja)
        for i in range(6):
            mensula(b, c, blanco, .1+i*1.58, y-.02, .5, .75)
        for g, k in ((l, 3), (r, 3)):
            for i in range(k):
                mensula(b, g, blanco, .1+i*(g.width-.4)/(k-1), y-.02, .45, .6)
    for y in (7.15, 11.05):
        alero(b, e, 0, e.width, y, .5, .7, color=teja)
        alero(b, o, 0, o.width, y, .5, .7, color=teja)
    b.finish(.35, ocre, False, 2)


def casa_blanca(ref='w1580903658'):
    """White two-storey house with a hipped clay roof and dark louvred shutters."""
    name, blanco, teja, reja_ = 'Casa blanca de persianas', ('Concrete', 'ebe8e0'), ('Concrete', 'c27a4b'), ('Metal', '3a332c')
    b = Cuerpo(ref, name, [5.9], blanco, tono=blanco)
    s, e = b.cara(168), b.cara(78)
    def ventana(f, u0, u1, y0, y1):
        f.window(u0, u1, y0, y1, reveal=.14, glass=VIDRIO, frame=BLANCO, cols=3, rows=4, sill=blanco)
        for a in (u0-.5, u1+.06):
            f.box(reja_, a, a+.44, y0, y1, 0, .05, b.mid)
            for i in range(9):
                f.quad(tono(reja_, 1.5), a+.05, a+.39, y0+.08+i*.15, y0+.14+i*.15, .062, b.near)
    hs = [(1.1, 2.2, 3.95, 5.35), (3.4, 4.5, 3.95, 5.35), (6.6, 7.7, 3.95, 5.35), (9, 10.1, 3.95, 5.35)]
    bajo = [(1.2, 2.6, .95, 2.4), (5, 6.1, .05, 2.35), (8, 9.8, .95, 2.4)]
    s.wall(blanco, 0, s.width, b.base, 5.9, hs+bajo, reveal=.14)
    for h in hs:
        ventana(s, *h)
    for h in (bajo[0], bajo[2]):
        s.window(*h, reveal=.14, glass=VIDRIO, frame=BLANCO, cols=3, rows=3, sill=blanco)
    s.quad(('Metal', '5a3a27'), *bajo[1], -.14)
    s.box(('Metal', '754d34'), 5.15, 5.5, .25, 2.1, -.14, -.1, b.near)
    s.box(('Metal', '754d34'), 5.6, 5.95, .25, 2.1, -.14, -.1, b.near)
    escalones(b.mid, s, ('Concrete', 'b9ada0'), 4.7, 6.4, .05, .05, 1)
    alero(b, s, 4.3, 6.8, 2.75, .5, 1.1, color=teja)
    hs = [(u, u+1.1, y, y+1.35) for y in (.95, 3.95) for u in (1.6, 5.9, 10.2)]
    e.wall(blanco, 0, e.width, b.base, 5.9, hs, reveal=.14)
    for h in hs:
        ventana(e, *h)
    for g in b.quedan():
        huecos(b, g, blanco, 0, g.width, b.base, 5.9, ritmo(g, (0, 3), 3.6, 1.1, .95, 2.3), 2, 2, .14, sill=blanco)
    for g in b.edges:
        g.box(tono(blanco, .94), 0, g.width, 3.12, 3.27, 0, .06, b.mid)
    tejado(b, scene.data[ref]['points'], 5.9, 1.9, teja, .6, .5)
    for u in (.4, 2.9, 8.1, 10.6):
        x, z, _ = s.at(u, 0, .8)
        ramas(b.near, x, z, scene.walk_y(x, z)+.45, .65, .5, 22, size=(.4, .7))
    # Garden wall with iron bars, brick piers and a tiled gate, just inside the sidewalk.
    # A dark foot gate closes its left end, at the edge of the photo.
    muro, tapa, hierro = ('Concrete', 'dcdcd6'), ('Concrete', '77756f'), ('Metal', '222426')
    ladrillo, losa, D = ('Concrete', 'b56a4a'), ('Concrete', 'd9d5cb'), 9.6
    for u0, u1, h0, h1 in ((1.72, 5.1, .88, .85), (9.6, 15.2, .85, .9)):
        verja(b, s, muro, tapa, hierro, u0, u1, D, h0, h1, 1.6)
    for u0, u1, alto in ((5.1, 5.85, 2.55), (8.8, 9.6, 2.6), (15.2, 15.95, 3.3)):
        pilar(b, s, ladrillo, losa, u0, u1, D, .6, alto)
    y = cota(s, 7.3, D)
    for u0, u1 in ((5.87, 7.31), (7.34, 8.78)):
        s.box(hierro, u0, u1, y+.08, y+2.3, D-.03, D+.02, b.mid, True)
        for a, c in ((u0, u0+.06), (u1-.06, u1)):
            s.box(tono(hierro, 1.5), a, c, y+.08, y+2.3, D+.02, D+.05, b.near)
        tirante(b.near, tono(hierro, 1.9), s, (u0+.12, y+2.22), (u1-.12, y+.18), D+.05, .028)
    y = cota(s, 1.1, D)
    for u in (.62, 1.64):
        s.box(hierro, u-.06, u+.06, y-.1, y+2.4, D-.06, D+.06, b.mid, True)
    for h in (.12, 1.05, 2.1):
        s.box(hierro, .68, 1.58, y+h, y+h+.05, D-.02, D+.02, b.mid, True)
    for i in range(8):
        s.box(hierro, .74+i*.11, .76+i*.11, y+.17, y+2.1, D-.01, D+.01, b.near)
    # Small hip roof on posts behind the gate.
    tejado(b, zona(s, (4.9, 7.1), (8.1, 7.1), (8.1, 8.7), (4.9, 8.7)), cota(s, 6.5, 8)+2.75, .85, teja, .3, .5, soffit=('Metal', '4a3626'))
    for u in (5, 8):
        for d in (7.2, 8.6):
            s.box(('Metal', '4a3626'), u-.07, u+.07, cota(s, u, d)-.15, cota(s, 6.5, 8)+2.62, d-.07, d+.07, b.mid, True)
    matas(b, s, 2.2, 5, D-1, 1.5, 1.2)
    matas(b, s, 9.9, 12.6, D-1, 1.7, 1.3)


def casa_oculta(ref='w1580903632'):
    """One-storey house that the captures hide behind trees, composed by estimate."""
    name, pared, teja = 'Casa baja tras los árboles', ('Concrete', '8d877c'), ('Concrete', '8a5844')
    b = Cuerpo(ref, name, [3.1], pared)
    s, e = b.cara(169), b.cara(79)
    clara = ('Concrete', 'cfc9bb')
    hs = [(.9, 2.3, .9, 2.25), (3.9, 4.95, .05, 2.25), (6, 8.6, .9, 2.25)]
    s.wall(pared, 0, s.width, b.base, 3.1, hs, reveal=.25)
    for h in (hs[0], hs[2]):
        s.louvres(*h, reveal=.25, color=('Glass', '55646a'))
    s.quad(('Metal', '4a3426'), *hs[1], -.25)
    for u in (.05, 3, 5.6, s.width-.35):
        s.box(clara, u, u+.3, b.base, 2.95, 1.1, 1.4, b.mid, True)
    alero(b, s, 0, s.width, 2.72, .36, 1.6, color=teja)
    suelo(ref, 'Portal '+name, zona(s, (0, .02), (s.width, .02), (s.width, 1.5), (0, 1.5)), ('Concrete', '9c8f80'))
    hs = [(u, u+1.5, .95, 2.2) for u in (1.6, 6, 10.4, 14.6)]
    e.wall(pared, 0, e.width, b.base, 3.1, hs, reveal=.16)
    for h in hs:
        e.louvres(*h, reveal=.16, color=('Glass', '55646a'))
    for g in b.quedan():
        huecos(b, g, pared, 0, g.width, b.base, 3.1, ritmo(g, (0,), 4, 1.4, .95, 2.2))
    tejado(b, scene.data[ref]['points'], 3.1, 1.7, teja, .55, .5)


def techo_naranja(ref='w383673779'):
    """Low restaurant with orange pent roofs, a dark sign box and palms."""
    name, gris, naranja = 'Techos naranja', ('Concrete', 'aaa59c'), ('Concrete', 'c9683a')
    pardo, caf = ('Concrete', '4a3a34'), ('Concrete', '76523f')
    b = Cuerpo(ref, name, [5], gris, tono=('Concrete', 'a9a399'))
    f = b.cara(348)
    W = f.width
    hs = [(4.9, 6, .05, 2.3), (7.3, 8.7, .6, 2.3), (10.9, 12.6, .05, 2.3), (14, 16.6, .6, 2.3), (17.4, 20.2, .6, 2.3)]
    f.wall(gris, 0, W, b.base, 5, hs, reveal=.25)
    for h in hs:
        f.window(*h, reveal=.25, glass=HUECO, frame=pardo, cols=2 if h[1]-h[0] < 2 else 3, rows=1)
    for u0, u1 in zip([3.55]+[h[1] for h in hs], [h[0] for h in hs]+[W]):
        f.quad(pardo, u0+.04, u1-.04, b.base, 2.6, .014, b.mid)
        if u1-u0 > 1:
            f.box(('Concrete', 'dedbd2'), (u0+u1)/2-.35, (u0+u1)/2+.35, .6, 2.2, .014, .06, b.near)
    for h in (hs[1], hs[3], hs[4]):
        f.box(('Concrete', 'e6e1d6'), h[0]-.06, h[1]+.06, .5, .6, 0, .12, b.near)
        f.box(('Concrete', 'dfe0dc'), h[0]+.1, h[0]+.55, .75, 2.15, -.2, -.16, b.near)
    alero(b, f, 3.6, W, 2.8, .8, 1.5, .0, .6, color=naranja)
    for u in (4.2, 9.6, 13.3, 17, W-.3):
        f.box(caf, u, u+.16, b.base, 2.78, 1.25, 1.41, b.mid, True)
        tirante(b.near, caf, f, (u+.08, 2.2), (u+.75, 2.8), 1.33, .05)
    f.box(naranja, 3.6, W+.1, 4.85, 5.12, -.25, .12, b.mid, True)
    f.box(pardo, 5.3, 11.7, 3.85, 6, .05, .45, b.mid, True)
    f.quad(tono(pardo, 1.25), 5.45, 11.55, 4, 5.85, .465, b.near)
    for i in range(6):
        u = 4.4+i*3.1
        f.box(('Metal', '2e2a28'), u, u+.06, 5.1, 5.35, .1, .7, b.near, True)
        f.box(('Concrete', 'efe3c4'), u-.07, u+.13, 4.95, 5.1, .55, .78, b.near, True)
    # Brown stair tower at the east end, with an orange hat.
    t = zona(f, (0, .05), (3.5, .05), (3.5, -3.4), (0, -3.4))
    prisma(b.mid, caf, t, b.floor-.4, b.floor+6.1)
    f.box(('Concrete', 'd8cfbf'), .7, 2.8, 1, 2.6, .05, .12, b.mid)
    f.quad(HUECO, .8, 2.7, 1.1, 2.5, .135, b.near)
    f.box(('Concrete', 'c8452d'), -.12, 3.62, 6.1, 6.4, -3.5, .2, b.mid, True)
    for i in range(12):
        f.quad(tono(caf, .78), .1+i*.29, .16+i*.29, 2.9, 6.1, .065, b.near)
    # Open patio roof on the east side.
    e = b.cara(77)
    hs = [(1.5, 6.6, .9, 2.5), (8.2, 13, .9, 2.5)]
    e.wall(gris, 0, e.width, b.base, 5, hs, reveal=.25)
    for h in hs:
        e.window(*h, reveal=.25, glass=HUECO, frame=pardo, cols=4)
    alero(b, e, .6, e.width-3.6, 2.85, .75, 2.2, color=naranja)
    for u in (.9, 4.9, 8.9, 12.9):
        e.box(caf, u, u+.16, b.base, 2.83, 1.95, 2.11, b.mid, True)
    for g in b.quedan():
        huecos(b, g, gris, 0, g.width, b.base, 5, ritmo(g, (0,), 4.6, 1.8, 1, 2.2) if g.width > 6 else [])
    for u, h in ((3.9, 3.1), (13.2, 2.6)):
        x, z, _ = f.at(u, 0, 1.9)
        y = scene.walk_y(x, z)
        b.near.post(('Foliage', '6d5b3f'), (x, z), (x, z), y-.05, y+h, .08, .06, 6)
        for i in range(8):
            t = tau*i/8+u
            b.near.tube(('Foliage', '3d6a2c'), [(x, z, y+h), (x+.7*cos(t), z+.7*sin(t), y+h+.4), (x+1.3*cos(t), z+1.3*sin(t), y+h-.15)], .07, 3)
    matas(b, f, 6, 9.4, 1.85, .7, n=14)
    matas(b, f, 14, W-.5, 1.85, .7, n=14)
    b.finish(.3, naranja, False, 3)


def tienda_estacion(ref='w383673783'):
    """Filling-station shop: tall white storey under thick flat slabs."""
    name, blanco, rojo = 'Tienda de la estación', ('Concrete', 'e6e6e2'), ('Concrete', 'd4512f')
    negro = ('Concrete', '202224')
    b = Cuerpo(ref, name, [4.2], blanco, fondo=.5)
    n1, ch, e6, n2, d2 = b.cara(348, 3.5), b.cara(318, 3.4), b.cara(259, 6.1), b.cara(349, 4.4), b.cara(304, 5.5)
    def vitrina(f, u0, u1, cols, puerta=None):
        f.wall(blanco, 0, f.width, b.base, 4.2, [(u0, u1, .1, 2.75)], reveal=.15)
        f.window(u0, u1, .1, 2.75, reveal=.15, glass=('Glass', '3b4a4d'), frame=MARCO, cols=cols)
        f.box(rojo, 0, f.width, 2.95, 3.5, 0, .1, b.mid)
        f.quad(('Concrete', 'e59a3c'), 0, f.width, 2.95, 3.06, .112, b.near)
        for u in puerta or ():
            f.box(ALUMINIO, u, u+.06, .1, 2.2, -.15, -.06, b.near)
            f.box(('Metal', 'e7e9e8'), u+.14, u+.17, .9, 1.4, -.1, -.03, b.near)
    vitrina(e6, .3, 5.8, 5)
    vitrina(n2, .3, 4.1, 4, (1.3, 2.2, 3.1))
    vitrina(d2, .3, 5.2, 5)
    n1.wall(blanco, 0, n1.width, b.base, 4.2, [(.6, 2.9, 1, 2.6)], reveal=.15)
    n1.window(.6, 2.9, 1, 2.6, reveal=.15, frame=MARCO, cols=2)
    ch.quad(blanco, 0, ch.width, b.base, 4.2)
    ch.box(negro, .25, ch.width-.25, .55, 3.5, 0, .1, b.mid)
    for i in range(2):
        for j in range(4):
            disco(b, ch, ('Concrete', 'eeeeea'), ch.width/2-.55+i*1.1, .98+j*.7, .26, .115)
    w = b.cara(258, 7.2)
    w.wall(blanco, 0, w.width, b.base, 4.2, [(1, 2, .1, 2.2), (3.6, 5.6, 1.4, 2.3)], reveal=.14)
    w.quad(('Metal', '8b9094'), 1, 2, .1, 2.2, -.14)
    w.louvres(3.6, 5.6, 1.4, 2.3, reveal=.14)
    w.cooler(5.9, 2.6)
    w.cooler(2.4, 2.6)
    for g in b.quedan():
        g.quad(blanco, 0, g.width, b.base, 4.2)
        for i in range(1, round(g.width/3)):
            g.box(tono(blanco, .9), i*3, i*3+.25, b.base, 4.2, 0, .08, b.near)
    # Overhanging roof slabs at two heights.
    cuerpo = b.shape
    ala = Polygon(zona(n1, (-.6, .7), (7.2, .7), (7.2, -7.2), (-.6, -7.2)))
    for zone, y0, y1 in ((cuerpo.intersection(ala).buffer(.6, join_style='mitre'), 4.25, 4.85), (cuerpo.buffer(.25, join_style='mitre'), 4.2, 4.5)):
        for poly in polygons(zone if y1 > 4.6 else zone.difference(cuerpo.intersection(ala).buffer(.62, join_style='mitre'))):
            prisma(b.mid, ('Concrete', 'f0f0ec'), list(poly.exterior.coords)[:-1], b.floor+y0, b.floor+y1)
    b.finish(0, None, False, 0)
    for u in (1.5, 3.4, 5.3):
        x, z, _ = b.edges[0].at(0, 0)
    for k in range(3):
        x, z, _ = w.at(2+k*1.6, 0, -4)
        b.near.bar(('Metal', 'c3c5c0'), (x, z), w.a, 1, .8, b.floor+4.5, b.floor+5.3)


def blanco_y_negro(ref='w383665939'):
    """Two-storey restaurant in black and white with an open terrace under a thin slab."""
    name, blanco, negro, gris = 'Restaurante blanco y negro', ('Concrete', 'e5e4e0'), ('Concrete', '252629'), ('Concrete', '9b9c9b')
    b = Cuerpo(ref, name, [6.7], blanco, fondo=.5, masa=None, tono=('Concrete', '55575a'))
    f = b.cara(168)
    W = f.width
    f.wall(blanco, 0, W, b.base, 6.7, [(1.9, 2.8, .1, 6), (3.8, W-.3, b.base, 3.9), (5.5, 7.9, 4.8, 5.65)], reveal=.45)
    f.quad(HUECO, 3.8, W-.3, b.base, 3.9, -.45)
    f.box(blanco, 0, 1.9, b.base, 7.1, 0, .4, b.mid)
    disco(b, f, ('Concrete', 'c9c6bb'), .95, 6, .55, .415, 18, b.mid)
    disco(b, f, negro, .95, 6, .49, .43, 18)
    for u, d, h in ((3.3, 1.6, 6.4), (W+.9, 1.2, 5.4)):
        x, z, _ = f.at(u, 0, d)
        y = scene.walk_y(x, z)
        b.mid.post(('Foliage', '77695a'), (x, z), (x, z), y-.05, y+h, .17, .13, 7)
        for i in range(11):
            t = tau*i/11+u
            b.near.tube(('Foliage', '4b7434'), [(x, z, y+h), (x+.9*cos(t), z+.9*sin(t), y+h+.55), (x+1.9*cos(t), z+1.9*sin(t), y+h+.2), (x+2.3*cos(t), z+2.3*sin(t), y+h-.5)], .13, 3)
    f.quad(VIDRIO, 1.9, 2.8, .1, 6, -.45)
    for y in (2.1, 3.2, 4.6):
        f.box(ALUMINIO, 1.9, 2.8, y, y+.06, -.44, -.38, b.near)
    f.box(negro, 2.8, 3.8, b.base, 6.9, 0, .22, b.mid)
    f.window(5.5, 7.9, 4.8, 5.65, reveal=.45, glass=HUECO, frame=('Metal', '2b2c2e'), cols=3)
    f.panel(gris, 8.3, W, 5, 8.4, 0, .22)
    for u in (9, 11.3, 13.6):
        f.box(('Metal', '55585a'), u, u+.08, 6.7, 8.1, -.5, 0, b.near, True)
    # Terrace: thin slab on slender posts, folding doors, bar counter and planters.
    f.box(negro, 2.9, W+.4, 4, 4.18, 0, 2.3, b.mid)
    for u in (4.1, 7.5, 10.9, W):
        f.box(negro, u, u+.14, b.base, 4, 2, 2.14, b.mid, True)
    for i in range(9):
        u = 4+i*(W-4.5)/8
        f.box(('Metal', '4a4d4f'), u, u+.07, .05, 3.9, -.45, -.36, b.near)
    f.box(('Metal', '4a4d4f'), 3.9, W-.4, 2.5, 2.57, -.45, -.37, b.near)
    f.box(('Concrete', 'd9d7d0'), 9.2, W+.1, b.base, .95, 1.75, 2.3, b.mid, True)
    for i in range(6):
        x, z, h = f.at(9.6+i*.9, 1.15, 2.02)
        ramas(b.near, x, z, h, .45, .35, 9, size=(.35, .6))
    w = b.cara(257)
    w.wall(gris, 0, w.width, b.base, 6.7, [(8.6, 10.6, 1, 2.4)], reveal=.16)
    w.window(8.6, 10.6, 1, 2.4, frame=('Metal', '2b2c2e'), cols=2)
    for y in (2.4, 4.3):
        w.quad(tono(gris, .82), 0, w.width, y, y+.025, .012, b.near)
    w.wedge(('Metal', '6c7072'), .5, 7.6, 4.1, 3.3, 0, 1.3, .07, b.mid)
    matas(b, w, .6, 8, .8, 1.3, n=26)
    for g in b.quedan():
        huecos(b, g, gris, 0, g.width, b.base, 6.7, ritmo(g, (.4, 3.7), 4, 1.3, .8, 2))
    b.finish(.3, ('Concrete', 'd0cfca'), False, 4)


def villa_amarilla(ref='w336197249'):
    """Yellow villa with a tiled roof, arches and round balconies, next to an open upper terrace."""
    name, oro, claro, blanco = 'Villa amarilla', ('Concrete', 'e8c236'), ('Concrete', 'f0d878'), ('Concrete', 'f0ece0')
    teja, piedra, rosa = ('Concrete', 'b4603f'), ('Concrete', 'b9a98c'), ('Concrete', 'd9a585')
    v1, v2, v3, v4 = (-767.5, -678.5), (-770.5, -691.3), (-773, -702.2), (-794.2, -697.4)
    alto = [v2, v3, v4, shift(v4, axis(v3, v2), 11.2)]
    ring = esquinas(ref)
    g = Front(None, None, v3, v2, 0)
    resto = Polygon(ring).difference(Polygon(zona(g, (-.01, 3), (30, 3), (30, -40), (-.01, -40))))
    resto = max(polygons(resto), key=lambda p: p.area)
    floor = piso(v2, v3)
    b = Cuerpo(ref, name, [10.3], oro, alto, floor=floor, fondo=.6)
    t = Cuerpo(ref, 'Terraza '+name, [4.1], tono(oro, .85), list(resto.exterior.coords)[:-1], floor=piso(v1, v2), fondo=.6)
    f = b.cara(77)
    W = f.width
    hs = [(.95, 1.9, 2.9, 5.2), (.95, 1.9, 6.6, 9), (2.9, 6.4, 3.45, 5.15), (2.55, 3.55, 7.15, 9.2), (3.8, 4.9, 7.3, 9.2), (5.15, 6.15, 7.15, 9.2),
          (9.1, 10.05, 3.4, 5.1), (9.1, 10.05, 7, 8.7), (.5, 2.3, .1, 2.4), (3.1, 5.8, .1, 2.45), (6.7, 9.9, .1, 2.45)]
    f.wall(oro, 0, W, b.base, 10.3, hs, reveal=.25)
    for k, h in enumerate(hs):
        bajo = h[2] < 1
        f.window(*h, reveal=.25, glass=HUECO if bajo else VIDRIO, frame=blanco, cols=3 if h[1]-h[0] > 1.5 else 2, rows=3)
        if k != 2:
            arco(b, f, piedra if bajo else oro, h[0], h[1], h[3]-min(.55, (h[1]-h[0])/2), h[3], borde=piedra if bajo else blanco, ancho=.22 if bajo else .12)
        if bajo:
            for i in range(1, int((h[1]-h[0])/.16)):
                f.quad(blanco, h[0]+i*.16, h[0]+i*.16+.025, h[2], h[3], -.1, b.near)
            for u0, u1 in ((h[0]-.22, h[0]), (h[1], h[1]+.22)):
                f.box(piedra, u0, u1, b.base, h[3]-.5, 0, .06, b.mid)
    f.box(rosa, 2.3, 6.4, 6.8, 7, 0, .12, b.mid)
    for u0, u1, y0, y1 in ((2.35, 6.4, 7, 7.15), (2.35, 2.55, 7.15, 9.7), (3.55, 3.8, 7.15, 9.7), (4.9, 5.15, 7.15, 9.7), (6.15, 6.4, 7.15, 9.7), (2.55, 6.15, 9.32, 9.7), (3.8, 4.9, 7.15, 7.3)):
        f.quad(rosa, u0, u1, y0, y1, .012, b.mid)
    for u in (2.25, 6.4):
        f.box(claro, u, u+.1, 6.3, 9.6, 0, .1, b.mid)
    f.quad(claro, .3, .7, 2.6, 10, .012, b.near)
    f.quad(claro, 7.3, 7.7, 2.6, 10, .012, b.near)
    alero(b, f, 2.5, 7.1, 5.5, .55, .75, .1, .1, color=teja)
    f.panel(blanco, 2.4, 6.9, 2.55, 3.3, 0, .1)
    # Round corner balconies with scalloped white parapets.
    for y in (2.75, 6.25):
        for k in range(8):
            s0, s1 = pi*k/8, pi*(k+1)/8
            p, q = [(9.55-1.5*cos(s), 1.25*sin(s)) for s in (s0, s1)]
            b.mid.face(blanco, f.at(q[0], y, q[1]), f.at(p[0], y, p[1]), f.at(p[0], y+.95, p[1]), f.at(q[0], y+.95, q[1]))
            b.mid.face(blanco, f.at(p[0], y, p[1]*.9), f.at(q[0], y, q[1]*.9), f.at(q[0], y+.95, q[1]*.9), f.at(p[0], y+.95, p[1]*.9))
            b.mid.face(blanco, f.at(9.55, y, 0), f.at(p[0], y, p[1]), f.at(q[0], y, q[1]))
            b.mid.face(('Concrete', 'cfc6b2'), f.at(9.55, y+.12, 0), f.at(q[0], y+.12, q[1]), f.at(p[0], y+.12, p[1]))
            b.mid.face(blanco, f.at(q[0], y+.95, q[1]), f.at(p[0], y+.95, p[1]), f.at(p[0], y+.95, p[1]*.9), f.at(q[0], y+.95, q[1]*.9))
    n = b.cara(347)
    hs = [(u, u+1.1, y, y+1.6) for y in (.9, 3.5, 7.1) for u in (1.5, 5.3, 9.1, 12.9, 16.7)]
    huecos(b, n, oro, 0, n.width, b.base, 10.3, hs, 2, 3, .2, marco=blanco, sill=blanco)
    for g in b.quedan():
        huecos(b, g, oro, 0, g.width, b.base, 10.3, ritmo(g, (0, 3.5, 6.9), 3.8, 1.1, 1, 2.4), 2, 3, marco=blanco)
    tejado(b, alto, 10.35, 2.2, teja, .75, .5, soffit=blanco)
    for g, k in ((f, 8), (n, 12)):
        for i in range(k):
            mensula(b, g, blanco, .2+i*(g.width-.6)/(k-1), 10.2, .4, .6, .14)
    # Upper terrace behind a balustrade, under a curved dark awning.
    f = t.cara(77)
    w = f.width
    oscuro = ('Concrete', '4a4440')
    hs = [(1.2, 4.6, .1, 2.6), (5.6, 8, .1, 2.6), (9.2, 12, .9, 2.5)]
    f.wall(oscuro, 0, w, t.base, 4.1, hs, reveal=.3)
    for h in hs:
        f.window(*h, reveal=.3, glass=HUECO, frame=('Metal', '5a514a'), cols=3)
    f.box(oro, 0, w, 3.6, 4.5, -.15, .12, t.mid, True)
    balaustres(t, f, blanco, .2, w-.2, 4.5, 1, .05, .24)
    for u in (.6, 3.9, 7, 9.9, 12.7):
        f.box(oro, u-.14, u+.14, 4.5, 5.6, -.15, .14, t.mid, True)
        f.box(('Metal', '3a3735'), u-.06, u+.06, 5.6, 7.1, -.08, .04, t.mid, True)
    lona = ('Concrete', '2f3033')
    for k in range(5):
        a0, a1 = k/5, (k+1)/5
        p, q = [(7+1.35*sin(pi/2*s), .75-4.2*s) for s in (a0, a1)]
        for s in (0, 1):
            pts = [f.at(0, p[0]+s*.05, p[1]), f.at(0, q[0]+s*.05, q[1]), f.at(w, q[0]+s*.05, q[1]), f.at(w, p[0]+s*.05, p[1])]
            t.mid.face(lona, *(pts if s else pts[::-1]))
    f.box(lona, 0, w, 6.72, 7.05, .72, .78, t.mid, True)
    f.quad(('Concrete', '3a3532'), 0, w, 4.1, 8.3, -3.5, t.mid)
    f.box(oro, .3, w-.4, t.base, .55, .35, 1.1, t.mid)
    seto(t, f, .4, w-.5, .55, 1.25, .45, 1, size=.5)
    for g in t.quedan():
        huecos(t, g, tono(oro, .85), 0, g.width, t.base, 4.1, ritmo(g, (0,), 4, 1.3, 1, 2.3) if g.width > 3 else [])
    t.finish(.9, oro, False, 2)


def bloque_manchado(ref='w146826460'):
    """Old grey block of seven storeys with balcony bays on the west side."""
    name, gris, claro, hueco = 'Bloque gris de siete pisos', ('Concrete', '9da09b'), ('Concrete', 'b5b8b2'), ('Concrete', '4f514d')
    PB, H = 2.8, 2.75
    T = PB+6*H
    b = Cuerpo(ref, name, [T], gris, fondo=1.7, tono=('Concrete', '858883'))
    f = b.cara(259)
    W, rows = f.width, [PB+H*i for i in range(6)]
    bays = (.25, 7.55), (8.05, 14.4)
    nichos = [(u0, u1, y+.05, y+H-.3) for y in rows for u0, u1 in bays]
    vanos = [(15, 18.7, y+.95, y+2.25) for y in rows]
    f.wall(gris, 0, W, b.base, T, nichos+[(.5, 4.6, .05, 2.3), (5.2, 7.4, .05, 2.3), (8.3, 14, .05, 2.3), (15.2, 16.3, .05, 2.2)], reveal=1.4)
    for i, h in enumerate(nichos):
        u0, u1, y = h[0], h[1], h[2]
        f.quad(hueco, *h, -1.4)
        m = (u1-u0)/3
        f.quad(VIDRIO, u0+.3, u0+m*1.5, y, y+2.05, -1.37, b.mid)
        for k in range(4):
            f.box(ALUMINIO, u0+.3+k*(m*1.5-.3)/3-.02, u0+.3+k*(m*1.5-.3)/3+.02, y, y+2.05, -1.36, -1.31, b.near)
        f.quad(VIDRIO, u0+m*2, u1-.4, y+.9, y+2.05, -1.37, b.mid)
        f.box(MARCO, u0+m*2, u1-.4, y+1.45, y+1.5, -1.36, -1.32, b.near)
        if i % 5 in (0, 3):
            f.railing(('Metal', '6f6a62'), u0, u1, y, .95, -.1, .16)
        else:
            f.box(claro if i % 3 else tono(gris, .88), u0, u1, y, y+.95, -.12, 0, b.mid, True)
        if i % 4 == 1:
            f.cooler(u0+m*1.55, y+.1, -1.4)
        if i % 5 == 2:
            f.quad(('Concrete', '8a8479'), u0+.1, u0+1.1, y+.2, y+.93, .012, b.near)
    for y, h in zip(rows, vanos):
        f.box(claro, 14.5, 19.1, y+.05, y+.9, 0, .06, b.mid)
        f.window(*h, d=.03, reveal=0, glass=HUECO, frame=('Metal', 'b9bab5'), cols=4)
        f.box(claro, 14.5, 19.1, y+2.3, y+2.42, 0, .1, b.near)
        f.box(tono(gris, .93), -.1, W+.1, y+H-.18, y+H-.04, 0, .8, b.mid, True)
        for i in range(9):
            u = scene.rng.uniform(.2, W-1)
            f.quad(tono(gris, .74), u, u+scene.rng.uniform(.1, .6), y+H-.17, y+H-scene.rng.uniform(.05, .11), .812, b.near)
            if i < 5:
                v = scene.rng.uniform(14.6, 18.6)
                f.quad(tono(claro, .8), v, v+scene.rng.uniform(.06, .25), y+scene.rng.uniform(.1, .5), y+.89, .072, b.near)
    f.cooler(18, rows[1]+.2, .06)
    f.cooler(15.2, rows[3]+.2, .06)
    f.box(claro, 7.6, 8, PB, T, 0, .25, b.mid)
    # Ground floor shops: gates, white grilles and a blank red band.
    for h in ((.5, 4.6), (8.3, 14)):
        f.quad(HUECO, *h, .05, 2.3, -.5, b.mid)
        n = int((h[1]-h[0])/.16)
        for i in range(n):
            f.quad(blanco_ := ('Metal', 'd9dad6'), h[0]+i*.16, h[0]+i*.16+.025, .05, 2.3, -.05, b.near)
        f.box(blanco_, *h, 1.15, 1.2, -.08, -.03, b.near, True)
    f.shutter(5.2, 7.4, .05, 2.3, 0, .3, ('Metal', '8f908a'))
    f.quad(('Metal', '5d5147'), 15.2, 16.3, .05, 2.2, -.3, b.mid)
    f.panel(('Concrete', 'b23a34'), .5, 7.4, 2.35, 2.78, 0, .12)
    s = b.cara(169, 13.5)
    s.wall(gris, 0, s.width, b.base, T, [(1, 5.4, .05, 2.3), (7.8, 12.3, .05, 2.3)], reveal=.3)
    for h in ((1, 5.4), (7.8, 12.3)):
        s.shopfront(*h, .05, 2.3, 0, .3, 3)
    s.box(claro, 6.1, 7.2, PB, T+.5, 0, .35, b.mid)
    for y in rows:
        for u0, u1 in ((.5, 5.7), (7.6, 13)):
            s.box(tono(gris, .9), u0, u1, y+.3, y+2.3, 0, .05, b.mid)
            for k in range(round((u1-u0)/.35)):
                s.quad(tono(gris, .72), u0+.1+k*.35, u0+.16+k*.35, y+.4, y+2.2, .062, b.near)
        s.box(tono(gris, .93), -.1, s.width+.1, y+H-.18, y+H-.04, 0, .5, b.mid, True)
    e = b.cara(79, 5.2)
    e.quad(gris, 0, e.width, b.base, T)
    s2 = b.cara(169, 11.2)
    for g in [s2]+b.quedan():
        huecos(b, g, gris, 0, g.width, b.base, T, [(h[0], h[1], y+.95, y+2.15) for y in rows for h in ritmo(g, (0,), 3.6, 1.5, 0, 1)] if g.width > 5 else [], 2, 1, .15, HUECO, ('Metal', 'b9bab5'))
    b.finish(.8, claro, False, 3)
    f.box(('Concrete', '8c8a82'), 9, 13, T, T+2.6, -8, -4, b.mid, True)


def escultorico(ref='w383654389'):
    """White four-storey office made of stacked and folded volumes.

    Heights and the landing come from two photos fitted to the mapped corners.
    """
    name, blanco, sombra, vidrio = 'Oficinas de volúmenes blancos', ('Concrete', 'e9e8e3'), ('Concrete', 'c9c8c3'), ('Glass', '36464c')
    H, metal = 15, ('Metal', '2b2f31')
    masa = Polygon(esquinas(ref)).buffer(-.9, join_style='mitre').difference(LineString([(-809.6, -858.2), (-807.5, -861.9), (-811.3, -864)]).buffer(4.4, quad_segs=2))
    b = Cuerpo(ref, name, [H], blanco, floor=piso((-808.5, -853.4), (-811.3, -864))+.45, masa=list(masa.exterior.coords)[:-1])
    e6, e5, e4, n = b.cara(77, 4.9), b.cara(120, 4.2), b.cara(30, 4.4), b.cara(348, 8.8)
    cielo = ('Glass', '557a8c')
    # Folded corner over a deep open portal. The lower edge of the fold rises towards the corner.
    junta, pliegue, final = 2.9, 3.65, 3.5
    w, v = e5.width, e4.width
    nicho = (.75, 3.75, 4.05, 7.3)
    for f, bandas, extra in ((e5, ((8, 10.9), (11.5, 13.9)), [nicho]), (e4, ((9.3, 10.9), (11.5, 13.9)), [])):
        huecos_ = [(.06, f.width-.06, y0, y1) for y0, y1 in bandas]
        f.wall(blanco, 0, f.width, 7.6, H, huecos_, reveal=.3)
        f.wall(blanco, 0, f.width, pliegue, 7.6, extra, reveal=.85)
        for h in huecos_:
            reticula(b, f, *h, 2, 1, -.3, cielo, metal)
        f.box(sombra, 0, f.width, 11.1, 11.25, 0, .08, b.near)
    e5.quad(sombra, *nicho, -.85, b.mid)
    e5.window(1.55, 3.7, 5, 6.9, d=-.8, reveal=.04, glass=cielo, frame=metal, cols=2)
    e5.shape(blanco, [(w, pliegue), (0, junta), (0, pliegue)], 0, b.mid)
    e4.shape(blanco, [(v, final), (0, pliegue), (v, pliegue)], 0, b.mid)
    fondo = e5.at(-.87, 0, -3)[:2]
    B, C, D = e5.at(0, 0)[:2], e5.at(w, 0)[:2], e4.at(v, 0)[:2]
    palido, y0 = ('Concrete', 'dccbbf'), b.floor+b.base
    techo = {B: junta, C: pliegue, D: final, fondo: 2.95}
    for p, q, color in ((B, fondo, tono(palido, .93)), (fondo, D, palido)):
        b.mid.face(color, (*q, y0), (*p, y0), (*p, b.floor+techo[p]), (*q, b.floor+techo[q]))
    for tri in ((B, C, fondo), (C, D, fondo)):
        ring = list(orient(Polygon(tri), 1).exterior.coords)[:3]
        flat = [(*p, b.floor+techo[p]) for p in ring]
        up = (flat[1][0]-flat[0][0])*(flat[2][1]-flat[0][1])-(flat[1][1]-flat[0][1])*(flat[2][0]-flat[0][0])
        b.mid.face(('Concrete', 'ece6df'), *(flat[::-1] if up < 0 else flat))
    ladrillo = ('Concrete', 'a9563f')
    b._top(tono(ladrillo, .95), Polygon([B, C, D, fondo]), b.floor+.02, b.mid)
    g = b.frente(fondo, D)
    g.box(blanco, 3, g.width-.1, b.base, .95, 0, .55, b.mid, True)
    e4.box(blanco, 1.7, v, b.base, .5, -.25, 0, b.mid, True)
    # Flank with the jutting upper block: windows sit at the back of deep niches.
    w = e6.width
    e6.wall(blanco, 0, w, b.base, H, [(1.5, 4.1, 4.2, 6.3)], reveal=.35)
    e6.window(1.5, 4.1, 4.2, 6.3, reveal=.35, glass=vidrio, frame=metal, cols=3)
    nichos = [(.95, 2.95, 8.4, 10.4), (.95, 2.95, 11.1, 13.5)]
    e6.wall(blanco, 0, w, 7, H+.25, nichos, 1.1, 1, part=b.mid)
    e6.box(blanco, 0, w, 6.98, 7, 0, 1.1, b.mid)
    e6.box(blanco, 0, w, H+.25, H+.27, 0, 1.1, b.mid)
    for u, s in ((0, 0), (w, 1)):
        q = [e6.at(u, 7, 1.1), e6.at(u, 7, 0), e6.at(u, H+.25, 0), e6.at(u, H+.25, 1.1)]
        b.mid.face(blanco, *(q[::-1] if s else q))
    for a, c, lo, hi in nichos:
        e6.quad(sombra, a, c, lo, hi, .1, b.mid)
        e6.window(a+.45, c-.05, lo+.75, hi-.35, d=.16, reveal=.05, glass=vidrio, frame=metal, cols=2)
    e6.quad(tono(sombra, .8), 1.15, 2.4, 7.75, 8.2, 1.112, b.near)
    for i in range(4):
        e6.quad(tono(sombra, .6), 1.2, 2.35, 7.81+.1*i, 7.84+.1*i, 1.124, b.near)
    e6.quad(sombra, .2, w-.2, 10.72, 10.75, 1.112, b.near)
    # North side: three projecting white boxes between narrow slots.
    hs = [(.6, 1.1, 2.4, 13.4), (2.6, 6.4, 2.6, 4.6)]
    n.wall(blanco, 0, n.width, b.base, H, hs, reveal=.3)
    for h in hs:
        n.window(*h, reveal=.3, glass=vidrio, frame=metal, cols=1 if h[1] < 2 else 4, rows=6 if h[1] < 2 else 1)
    for i, y in enumerate((6.4, 9.4, 12.4)):
        n.box(blanco, 2.2, 7.6, y, y+2.2, 0, 1.3-.15*i, b.mid, True)
        n.quad(vidrio, 2.9, 6.9, y+.95, y+1.9, 1.32-.15*i, b.mid)
        for k in range(5):
            n.box(metal, 2.9+k*.99, 2.95+k*.99, y+.95, y+1.9, 1.32-.15*i, 1.36-.15*i, b.near)
    # South flank: two stacked glass slits beside the front corner, the regular bays start behind them.
    q = b.cara(168)
    ranuras = [(q.width-1.5, q.width-.95, .7, 3.5), (q.width-1.5, q.width-.95, 3.75, 6.6)]
    q.wall(blanco, q.width-4.6, q.width, b.base, H, ranuras, reveal=.25)
    for h in ranuras:
        q.window(*h, reveal=.25, glass=cielo, frame=('Metal', 'd9dcda'), cols=1)
    huecos(b, q, blanco, 0, q.width-4.6, b.base, H, [h for h in ritmo(q, (1, 4.4, 7.8, 11.2), 4.4, 2.6, 0, 1.5) if h[1] < q.width-5], 3, 1, .22, vidrio, metal)
    for g_ in b.quedan():
        filas = (1, 4.4, 7.8, 11.2)
        huecos(b, g_, blanco, 0, g_.width, b.base, H, ritmo(g_, filas, 4.4, 2.6, 0, 1.5) if g_.width > 6 else [], 3, 1, .22, vidrio, metal)
    # Red landing with broad steps that turn the corner towards both streets.
    L, K, R = (-807.2, -854.5), (-804.1, -855.3), (-800.8, -861)
    rellano = Polygon([L, K, R, e4.at(v, 0, .6)[:2], D, C, B, e6.at(4.3, 0)[:2]])
    along = axis(K, R)
    lado, fuera = (.6*6, .8*6), (-along[1]*6, along[0]*6)
    ancho = Polygon([L, (L[0]+lado[0], L[1]+lado[1]), (K[0]+6, K[1]+9), (R[0]+fuera[0], R[1]+fuera[1]), R, K])
    bajo = min(scene.walk_y(*p) for p in (L, K, R, (-801.6, -853.4)))-.25
    prisma(b.mid, ladrillo, list(rellano.exterior.coords)[:-1], bajo, b.floor)
    for i in range(1, 5):
        aro = rellano.buffer(.55*i, join_style='mitre').difference(rellano.buffer(.55*(i-1), join_style='mitre')).intersection(ancho)
        aro = max(getattr(aro, 'geoms', [aro]), key=lambda q: q.area)
        prisma(b.mid, tono(ladrillo, 1-.05*(i % 2)), list(aro.exterior.coords)[:-1], bajo, b.floor-.15*i)
    for g_, u, d, lo, k in ((e6, 1.9, .55, -.1, 1.3), (g, 3.9, .28, .9, .7)):
        x, z, h = g_.at(u, 0, d)
        b.near.post(('Foliage', '6d5b3f'), (x, z), (x, z), h+lo-.1, h+lo+k, .04, .03, 5)
        ramas(b.near, x, z, h+lo+k, .55, .55, 20, size=(.35, .6))
    b.finish(.6, blanco, False, 4)


def club_negro(ref='w385876343'):
    """Black club behind a tall framed glass screen over an open portal."""
    name, negro, carbon, vidrio = 'Club negro', ('Concrete', '1f2022'), ('Concrete', '303235'), ('Glass', '3f4f50')
    sur = (-678.6, -1016.3), (-658.1, -1020.9)
    floor, g = piso(*sur)+.15, Front(None, None, sur[1], sur[0], 0)
    W = g.width
    b = Cuerpo(ref, name, [9.6], negro, zona(g, (0, -.62), (W, -.62), (W, -42.1), (0, -42.1)), floor=floor, masa=zona(g, (.6, -4.6), (20.4, -4.6), (20.4, -41.5), (.6, -41.5)))
    b.cara(167)
    f = b.frente(*sur)
    # Recessed ground floor with colour fields.
    f.quad(carbon, 0, W, b.base, 9.6, -4)
    for u0, u1, tint in ((1.2, 4.2, 'a33a5b'), (4.6, 7.2, '3f7f8e'), (12.9, 15.3, 'c98a3a'), (15.6, 18.6, '5b4a86')):
        f.quad(('Concrete', tint), u0, u1, .4, 2.3, -3.97, b.mid)
    f.shopfront(8, 12.2, .05, 2.3, -3.75, .2, 3, ('Metal', '15171a'), glass=HUECO)
    for u, s in ((0, 0), (W, 1)):
        for v, hondo, lado in ((u, -.62, s), (u+(.02 if not s else -.02), -4, 1-s)):
            q = [f.at(v, b.base, 0), f.at(v, b.base, hondo), f.at(v, 2.45, hondo), f.at(v, 2.45, 0)]
            b.mid.face(carbon, *(q[::-1] if lado else q))
    f.box(('Concrete', '5b5a57'), 0, W, b.base, .03, -4, .1, b.mid)
    scene.sheet(b.mid, ('Concrete', '9a968e'), Polygon(zona(f, (0, .05), (W, .05), (W, 2.45), (0, 2.45))), scene.walk_y, offset=.03)
    f.quad(negro, 0, W, 2.45, 2.46, -4)
    b.mid.face(carbon, f.at(0, 2.45, 0), f.at(W, 2.45, 0), f.at(W, 2.45, -4), f.at(0, 2.45, -4))
    for u in (2.6, 7.3, 12.9, 18.1):
        p = f.at(u, 0, -.9)[:2]
        b.mid.post(carbon, p, p, floor-.6, floor+2.5, .3, .3, 12, False)
    # Screen: black frame around a curtain wall.
    f.wall(negro, 0, W, 2.45, 14.9, [(3, 18.5, 2.75, 11.5)], .25, .35)
    f.quad(negro, 0, W, 2.45, 14.9, -.6)
    prisma(b.lejos, negro, zona(f, (.1, -.15), (W-.1, -.15), (W-.1, -.55), (.1, -.55)), floor+2.6, floor+14.8)
    for u, s in ((0, 0), (W, 1)):
        q = [f.at(u, 2.45, .25), f.at(u, 2.45, -.6), f.at(u, 14.9, -.6), f.at(u, 14.9, .25)]
        b.mid.face(negro, *(q[::-1] if s else q))
    b.mid.face(negro, f.at(0, 14.9, -.6), f.at(W, 14.9, -.6), f.at(W, 14.9, .25), f.at(0, 14.9, .25))
    b.mid.face(negro, f.at(0, 2.45, .25), f.at(W, 2.45, .25), f.at(W, 2.45, -.6), f.at(0, 2.45, -.6))
    reticula(b, f, 3, 18.5, 2.75, 11.5, 15, 6, -.1, vidrio, ('Metal', 'b9c0c2'), .06)
    for k in range(16):
        u, j = 3.1+(k*7 % 15)*1.033, (k*5) % 6
        f.quad(tono(vidrio, .7 if k % 3 else 1.3), u, u+.85, 2.85+j*1.458, 4.15+j*1.458, -.085, b.near)
    for u in (1.5, W-1.3):
        f.quad(carbon, u, u+.03, 2.45, 14.9, .262, b.near)
    for y in (5.6, 8.7, 11.8):
        for u0, u1 in ((0, 2.9), (18.6, W)):
            f.quad(carbon, u0, u1, y, y+.03, .265, b.near)
    f.panel(('Concrete', 'e5e5e1'), 3.8, 5.8, 8.6, 10.5, .25, .15)
    f.panel(('Concrete', 'e5e5e1'), 6.8, 12, 4.6, 6.1, .25, .12)
    # Long west side with slit windows, and a covered roof terrace.
    o, e = b.cara(257), b.cara(77)
    hs = [(17, 22, 5.9, 6.5), (25, 31, 5.9, 6.5), (34, 35.1, .05, 2.2)]
    o.wall(negro, 0, o.width, b.base, 9.6, hs, reveal=.2)
    for h in hs[:2]:
        o.window(*h, reveal=.2, glass=VIDRIO, frame=('Metal', '55595b'), cols=5)
    o.quad(('Metal', '45484b'), *hs[2], -.2)
    o.box(('Concrete', '2f8f83'), 24, 26.4, 10.3, 12, -3, -2.9, b.mid, True)
    for i in range(1, 9):
        o.quad(carbon, i*4.6, i*4.6+.04, b.base, 9.6, .014, b.near)
        e.quad(carbon, i*4.6, i*4.6+.04, b.base, 9.6, .014, b.near)
    e.quad(negro, 0, e.width, b.base, 9.6)
    b.cara(347).quad(negro, 0, W, b.base, 9.6)
    b.finish(.6, negro, False, 5)
    lo = zona(f, (.3, -.65), (W-.3, -.65), (W-.3, -34), (.3, -34))
    prisma(b.mid, ('Metal', '3a3c3f'), lo, floor+13.1, floor+13.3)
    for d in (-3.5, -9.5, -15.5, -21.5, -27.5, -33.5):
        for u in (.5, W-.5):
            p = f.at(u, 0, d)[:2]
            b.mid.post(ALUMINIO, p, p, floor+9.5, floor+13.1, .07, .07, 6, False)


def casa_de_teja(ref='w1355388736'):
    """White one-storey house under a clay hip roof behind a hedge."""
    name, blanco, teja = 'Casa de tejas', ('Concrete', 'ece8de'), ('Concrete', 'b76a45')
    b = Cuerpo(ref, name, [3.5], blanco, tono=blanco)
    e = b.cara(77)
    hs = [(2.1, 3.3, .05, 2.3), (5, 7, .9, 2.3), (8.6, 9.8, .9, 2.3), (11.4, 13.4, .9, 2.3)]
    e.wall(blanco, 0, e.width, b.base, 3.5, hs, reveal=.2)
    e.quad(('Metal', '3a2a20'), *hs[0], -.2)
    for h in hs[1:]:
        e.window(*h, reveal=.2, glass=HUECO, frame=('Metal', '5a4636'), cols=3, rows=2, sill=blanco)
        for i in range(1, int((h[1]-h[0])/.14)):
            e.quad(BLANCO, h[0]+i*.14, h[0]+i*.14+.018, h[2], h[3], -.04, b.near)
    escalones(b.mid, e, ('Concrete', 'a98f78'), 1.8, 3.6, .02, .05, 2)
    matas(b, e, 4.2, e.width-.3, 1, 1.1, n=22)
    for g in b.quedan():
        huecos(b, g, blanco, 0, g.width, b.base, 3.5, ritmo(g, (0,), 4.4, 1.5, .95, 2.25), 2, 2, .15, sill=blanco)
    tejado(b, scene.data[ref]['points'], 3.5, 2, teja, .7, .5, soffit=blanco)


def casa_de_colores(ref='w1580903638'):
    """Club house in yellow, orange and blue with a tiled entrance porch."""
    name, oro, azul, naranja = 'Club de colores', ('Concrete', 'e0b03c'), ('Concrete', '2f5f9f'), ('Concrete', 'd9702c')
    teja, pardo, negro = ('Concrete', '8a5f4b'), ('Concrete', '6b4630'), ('Concrete', '26282a')
    mapa = esquinas(ref)
    so, no = (-774.2, -901.3), (-779.4, -925.9)
    v = axis(no, so)
    corte, fondo = shift(no, v, 17.2), shift((-761.8, -929.6), v, 17.2)
    b = Cuerpo(ref, name, [5.5], oro, [no, corte, fondo, (-761.8, -929.6)], floor=piso(no, so), fondo=.6)
    f = b.cara(258)
    W = f.width
    f.wall(oro, 0, W, b.base, 5.5, [(1, 9.3, b.base, 3.6)], reveal=.4)
    reticula(b, f, 1, 9.3, b.base, 3.6, 7, 2, -.4, HUECO, ('Metal', '3b3d3f'))
    f.box(negro, 1.6, 9.5, 2.2, 4, .05, .3, b.mid, True)
    f.quad(tono(negro, 1.4), 1.8, 9.3, 2.35, 3.85, .315, b.near)
    f.wedge(naranja, .8, 9.6, 4.9, 4.4, 0, 1.3, .12, b.mid)
    f.box(azul, 9.6, 11.2, b.base, 1.9, 0, .35, b.mid)
    f.box(oro, 9.6, 11.2, 1.9, 5.7, 0, .35, b.mid)
    # Mural kept as plain colour fields.
    for u0, u1, y0, y1, c in ((11.4, 13, .2, 2.4, azul), (13, 14.9, .2, 1.5, ('Concrete', '4f7f78')), (14.9, 16.4, .2, 2.9, ('Concrete', 'b3683c')),
                              (11.4, 13, 2.4, 4.6, ('Concrete', '8f4a40')), (13, 14.9, 1.5, 4.6, ('Concrete', '6a4f41')), (14.9, 16.4, 2.9, 4.6, ('Concrete', '7c5a46'))):
        f.quad(c, u0, u1, y0, y1, .012, b.mid)
    f.box(naranja, 9.5, W, 4.8, 5.15, 0, .2, b.mid)
    # Yellow upper storey set back from the street.
    alto = zona(f, (.6, -3.5), (16.6, -3.5), (16.6, -14), (.6, -14))
    prisma(b.lejos, oro, zona(f, (.9, -3.9), (16.3, -3.9), (16.3, -13.7), (.9, -13.7)), b.floor+5.4, b.floor+8.2)
    prisma(b.mid, oro, alto, b.floor+5.5, b.floor+8.3)
    for i in range(5):
        u = 1.6+i*3
        f.quad(HUECO, u, u+1.7, 6.5, 7.7, -3.485, b.mid)
        f.box(azul, u-.1, u+1.8, 7.7, 7.82, -3.5, -3.35, b.near)
        f.box(MARCO, u+.82, u+.88, 6.5, 7.7, -3.48, -3.44, b.near)
    tejado(b, alto, 8.3, 1.5, teja, .5, .5)
    for g in b.quedan():
        huecos(b, g, oro, 0, g.width, b.base, 5.5, ritmo(g, (.6,), 4, 1.5, .5, 1.8) if g is not b.edges[1] else [])
    b.finish(.4, naranja, False, 2)
    # Open porch under a hip roof, painted posts and counter.
    d = Front(b.mid, b.near, so, corte, b.floor)
    L = d.width
    prof = 9
    for u in (.35, L-.45):
        for k in (0, 1, 2):
            e = -.5-k*3.9
            d.box(azul, u-.2, u+.2, b.base, 1.5, e-.2, e+.2, b.mid, True)
            d.box(oro, u-.2, u+.2, 1.5, 5.5, e-.2, e+.2, b.mid, True)
    d.quad(azul, 0, L, b.base, 2, -prof, b.mid)
    d.quad(oro, 0, L, 2, 5.5, -prof, b.mid)
    d.box(pardo, .9, 3.8, b.base, 1.1, -5.6, -4.9, b.mid, True)
    d.box(tono(pardo, .7), .8, 3.9, 1.1, 1.18, -5.7, -4.8, b.mid, True)
    tejado(b, zona(d, (.1, -.2), (L, -.2), (L, -prof), (.1, -prof)), 5.5, 1.7, teja, .35, .5, soffit=pardo)
    c = b.cara(168)
    resto = [q for q in (shift(so, axis(so, (-756.5, -905)), prof+.1), (-756.5, -905), fondo, shift(corte, axis(corte, fondo), prof+.1))]
    r = Cuerpo(ref, 'Salón '+name, [4.4], oro, resto, floor=b.floor, fondo=.5)
    for g in r.quedan():
        huecos(r, g, oro, 0, g.width, r.base, 4.4, ritmo(g, (.6,), 3.6, 1.5, .5, 1.8) if g.width > 5 else [])
    r.finish(.3, naranja, False, 1)
    scene.sheet(b.mid, ('Concrete', '9b8b7c'), Polygon(zona(d, (.02, .3), (L, .3), (L, -prof), (.02, -prof))), scene.walk_y, offset=.03)
    # Street fence on a blue plinth with an orange cap, open in front of the porch.
    # The last stretch ends at a taller blue post on the corner of the side street.
    zocalo, tapa, hierro, rojizo = ('Concrete', '35618f'), ('Concrete', 'd9783f'), ('Metal', '2f343b'), ('Metal', 'c5522f')
    for u0, u1, h0, h1 in ((.3, 9.2, .82, .85), (9.2, 15.05, .55, .95), (26.1, 32, .75, .98)):
        verja(b, f, zocalo, tapa, hierro, u0, u1, 5.5, h0, h1, 1.65, .13, rojizo, .97)
    for u, h, r, c in ((.36, 2.6, .05, naranja), (9.2, 2.6, .08, naranja), (14.8, 2.85, .05, naranja), (26.2, 2.75, .06, naranja), (32.15, 2.95, .2, zocalo)):
        y = cota(f, u, 5.5)
        f.box(c, u-r, u+r, y-.1, y+h, 5.5-r, 5.5+r, b.mid, True)
    # Tall palm on the sidewalk, a lower one behind the fence, dense shrubs and a slim tree beside the porch.
    for i, (x, z, alto, hojas) in enumerate(((-783.9, -908.1, 10, 3.4), (-779.9, -911.3, 6.6, 2.5))):
        flora.palm(scene, b.near, b.mid if i == 0 else b.near, x, z, scene.walk_y(x, z)-.05, height=alto, fronds=17, reach=hojas)
    for u, d, t in ((21.9, 3.3, 2), (22.9, 2.4, 2.7), (23.7, 3.9, 2.3), (24.6, 2.8, 3), (25.3, 4, 2.2), (25.9, 2.2, 2.6)):
        x, z, _ = f.at(u, 0, d)
        flora.shrub(scene, b.near, x, z, scene.walk_y(x, z)-.1, t)
    x, z, _ = f.at(27.2, 0, 1.2)
    flora.broad_tree(scene, b.near, b.near, x, z, scene.walk_y(x, z)-.05, height=7.2, spread=2.6)


celosia_tejida()
cristal_azul()
pilon_rojo()
lamas_grises()
persianas()
toldos_rayados()
solar_con_reja()
casa_amarilla()
casa_blanca()
casa_oculta()
techo_naranja()
tienda_estacion()
blanco_y_negro()
villa_amarilla()
bloque_manchado()
escultorico()
club_negro()
casa_de_teja()
casa_de_colores()
scene.build('Individually composed buildings around Calle Uruguay, Calle 47 and Calle 48', limit=90000, far_limit=6000, distant=0)
