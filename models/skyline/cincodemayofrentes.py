# SPDX-License-Identifier: GPL-3.0-or-later
"""Calidonia · Asamblea Nacional y frentes de Plaza 5 de Mayo.

Measured: the eleven building outlines, the building parts of Palacio Justo
Arosemena and the storey tags come from OpenStreetMap. Its tower is tagged as
twelve storeys, 38.4 m. Here that is the top of the roof plant. Two captures
with a solved camera give a main roof near 34.5 m and a storey pitch of 3.2 m.

Estimated: every bay, opening, depth and colour is read by eye from open
Mapillary captures of 2020 to 2026. So are the heights of the Assembly annex
(solved from six viaduct captures), Edificio Gandhi (from three), the concrete block, the Metro pavilion, the bank and the billboards, scaled
from the mapped outlines. The course of the Assembly fence is estimated too.

Not seen, plain: the south, west and east faces of the Palacio's main wing,
the north side of its session hall, its inner courts, the north-west foot of
the annex, the south-east end of the concrete block, the north-east end of the
Metro pavilion, the rear of Edificio Gandhi, the party walls of the cream
block, the west of the bank, the north of the apartments, three sides of the
kiosk and the west end of the service building on Calle 22B Este. These faces
get no doors, canopies or equipment. Where they have windows, these only
repeat the rhythm of a face that was seen.
Signs, seals and billboards are left blank, flagpoles carry no flags. The red
gate of Edificio Gandhi stands about 8 m before its front and the blue canopy
of the bank reaches farther too. Here they stop 2.5 m from the mapped outline.
"""
from math import cos, dist, pi, radians, sin, tau
from pathlib import Path
import json
import sys

from shapely import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, polygons, shift
from street_fronts import Building, Front, shade

scene = Scene(__file__, 1603)
VIDRIO, HUECO = ('Glass', '33444a'), ('Glass', '1d2325')
ALUMINIO, ACERO, NEGRO = ('Metal', '9a9fa1'), ('Metal', '55595c'), ('Metal', '26282a')


def rumbo(b):
    return sin(radians(b)), -cos(radians(b))


def anillo(shape):
    return list(orient(shape, 1).exterior.coords)[:-1]


def nivel(ref):
    """Shared floor of a mapped outline."""
    heights = [scene.walk_y(*p) for p in scene.data[ref]['points']]
    return (min(heights)+max(heights))/2


def mirar(part, near, p, q, bearing, floor):
    """Front on the line between two points, with its outside towards a bearing."""
    f, n = Front(part, near, p, q, floor), rumbo(bearing)
    return f if f.n[0]*n[0]+f.n[1]*n[1] > 0 else Front(part, near, q, p, floor)


class Cuerpo(Building):
    """Volume on part of a mapped outline, y metres above the shared floor."""
    def __init__(self, ref, name, levels, wall, points=None, y=0, floor=None, roof=('Concrete', '8f8d86'), soffit=None):
        mapped = scene.data[ref]
        if points is not None:
            scene.data[ref] = dict(mapped, points=points)
        super().__init__(scene, ref, name, levels, wall, roof)
        scene.data[ref] = mapped
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        move = (self.floor if floor is None else floor)+y-self.floor
        self.floor += move
        self.base = self.base-move if not y else 0
        for edge in self.edges:
            edge.floor = self.floor
        if y:
            self._under(soffit or wall, self.shape, self.floor, self.core)

    def caras(self, bearing, least=0):
        n = rumbo(bearing)
        return sorted((i for i, f in enumerate(self.edges) if f.n[0]*n[0]+f.n[1]*n[1] > .96 and f.width > least),
                      key=lambda i: -self.edges[i].width)

    def cara(self, bearing):
        """Widest front that looks to a compass bearing."""
        return self.front(self.caras(bearing)[0])

    def quedan(self):
        return [self.front(i) for i in range(len(self.edges)) if i not in self.done]

    def ciega(self, f, y1=None):
        f.wall(self.wall, 0, f.width, self.base, y1 or self.height)

    def delante(self, f, u0, u1, d, bearing=None):
        """Front parallel to f, d metres before it, from u0 to u1."""
        p, q = zona(f, (u1, d), (u0, d))
        g = Front(self.mid, self.near, p, q, self.floor)
        return g if g.n[0]*f.n[0]+g.n[1]*f.n[1] > 0 else Front(self.mid, self.near, q, p, self.floor)


def zona(f, *points):
    """Plan points from (u, d) pairs on a front."""
    return [f.at(u, 0, d)[:2] for u, d in points]


def frente(points, bearing, floor, part, near):
    """Widest front of a free outline towards a bearing."""
    ring, n = anillo(Polygon(points)), rumbo(bearing)
    fronts = [Front(part, near, p, q, floor) for p, q in zip(ring, ring[1:]+ring[:1])]
    return max((f for f in fronts if f.n[0]*n[0]+f.n[1]*n[1] > .96), key=lambda f: f.width)


def prisma(part, color, shape, lo, hi):
    for poly in polygons(shape if hasattr(shape, 'area') else Polygon(shape)):
        ring = anillo(poly.simplify(.002))
        part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def juntas(f, color, u0, u1, y0, y1, step=1.5, rows=(), d=.012, w=.03):
    """Panel joints as fine raised lines."""
    n = max(1, round((u1-u0)/step)) if step else 1
    for i in range(1, n):
        u = u0+(u1-u0)*i/n
        f.quad(color, u-w/2, u+w/2, y0, y1, d, f.near)
    for y in rows:
        f.quad(color, u0, u1, y-w*.7, y+w*.7, d+.003, f.near)


def valla(b, center, bearing, width, y0, y1, color, frame=ACERO, depth=2.4, foot=None, cols=6, rows=3, strip=None, back=None):
    """Blank hoarding on a braced steel frame, y over the floor of b."""
    n = rumbo(bearing)
    a = -n[1], n[0]
    lo, hi = b.floor+y0, b.floor+y1
    foot = b.floor+(b.height if foot is None else foot)
    def at(u, d):
        return center[0]+a[0]*u+n[0]*d, center[1]+a[1]*u+n[1]*d
    b.mid.bar(back or (color[0], shade(color[1], .8)), center, a, width, .1, lo, hi)
    f = mirar(b.mid, b.near, at(width/2, .05), at(-width/2, .05), bearing, b.floor)
    w, h = width/cols, (y1-y0)/rows
    for i in range(cols):
        for j in range(rows):
            f.quad((color[0], shade(color[1], scene.rng.uniform(.93, 1.05))), i*w+.02, (i+1)*w-.02, y0+j*h+.02, y0+(j+1)*h-.02, .014, b.near)
    for j in range(rows+1):
        f.box(frame, 0, width, y0+j*h-.04, y0+j*h+.04, .016, .05, b.near)
    if strip:
        f.quad(strip, .05, width-.05, y0+.05, y0+(y1-y0)*.22, .06, b.near)
    posts, half = max(2, round(width/2.6)), lo+(hi-lo)*.55
    for i in range(posts+1):
        u = -width/2+.1+(width-.2)*i/posts
        p, q = at(u, -.18), at(u, -depth)
        b.mid.tube(frame, [(*p, foot-.05), (*p, hi)], .07, 4)
        b.near.tube(frame, [(*q, foot-.05), (*q, half), (*p, hi-.2)], .05, 4)
        for k in range(rows+1):
            y = foot+.5+(half-foot-.5)*k/rows
            b.near.tube(frame, [(*p, y), (*q, y)], .035, 3)
            if k:
                b.near.tube(frame, [(*p, prev), (*q, y)], .03, 3)
            prev = y
        if i:
            for y in (foot+.6, (foot+hi)/2, hi-.3):
                b.near.tube(frame, [(*at(last, -.25), y), (*at(u, -.25), y)], .035, 3)
            b.near.tube(frame, [(*at(last, -.25), foot+.6), (*at(u, -.25), (foot+hi)/2)], .03, 3)
            b.near.tube(frame, [(*at(last, -depth), foot+.5), (*at(u, -depth), half)], .03, 3)
            b.near.tube(frame, [(*at(last, -depth), half), (*at(u, -depth), half)], .035, 3)
        last = u


def antena(b, p, y, r=.45, bearing=200):
    """Dish on a short mast."""
    b.near.post(ACERO, p, p, b.floor+y, b.floor+y+.7, .03, .03, 5)
    n = rumbo(bearing)
    a = -n[1], n[0]
    c = p[0]+n[0]*.1, p[1]+n[1]*.1, b.floor+y+.8
    ring = [(c[0]+a[0]*r*cos(t)+n[0]*.1*sin(t), c[1]+a[1]*r*cos(t)+n[1]*.1*sin(t), c[2]+r*sin(t)) for t in [tau*i/10 for i in range(10)]]
    b.near.face(('Metal', 'b9bbb8'), *ring)
    b.near.face(('Metal', 'b9bbb8'), *[(x-n[0]*.05, z-n[1]*.05, y) for x, z, y in reversed(ring)])


def reja(mid, near, points, high=2.4, step=.15, tramo=3.6, puntas=True, zocalo=0, tinta=NEGRO, pie=('Concrete', 'bdbab1')):
    """Picket fence that follows the ground, with spear heads."""
    line = LineString(points)
    stops = sorted({line.project(Point(p)) for p in points} |
                   {line.length*i/max(1, round(line.length/tramo)) for i in range(max(1, round(line.length/tramo))+1)})
    stops = [s for i, s in enumerate(stops) if not i or s-stops[i-1] > .3]
    for s, t in zip(stops, stops[1:]):
        p, q = (line.interpolate(k).coords[0] for k in (s, t))
        a, size = axis(p, q), dist(p, q)
        y0, y1 = scene.walk_y(*p), scene.walk_y(*q)
        h = lambda k: y0+(y1-y0)*k/size
        if zocalo:
            mid.solid(pie, [(*shift(p if k == 0 else q, a, 0, j), h(size*k)-.3) for k, j in ((0, -.1), (1, -.1), (1, .1), (0, .1))],
                      [(*shift(p if k == 0 else q, a, 0, j), h(size*k)+zocalo) for k, j in ((0, -.1), (1, -.1), (1, .1), (0, .1))])
        mid.bar(tinta, p, a, .1, .1, y0-.2, y0+high+.12)
        near.post(tinta, p, p, y0+high+.12, y0+high+.42, .07, .005, 4, False)
        for y in (zocalo+.15, high*.55, high-.12):
            mid.tube(tinta, [(*p, y0+y), (*q, y1+y)], .03, 4)
        n = max(2, round(size/step))
        for i in range(1, n):
            k = size*i/n
            c = shift(p, a, k)
            u, v = shift(c, a, -.011), shift(c, a, .011)
            top = h(k)+high+(.1 if puntas and i % 2 else 0)
            near.face(tinta, (*u, h(k)+zocalo+.1), (*v, h(k)+zocalo+.1), (*v, top), (*u, top))
            if puntas and i % 2:
                e, g = shift(c, a, -.045), shift(c, a, .045)
                near.face(tinta, (*e, top), (*g, top), (*c, top+.2))
    p = line.coords[-1]
    mid.bar(tinta, p, (1, 0), .1, .1, scene.walk_y(*p)-.2, scene.walk_y(*p)+high+.12)


# Asamblea Nacional -----------------------------------------------------------
def palacio(ref='w605386930'):
    """Low white volumes around a slab tower: eight ribbon-window storeys between blind ends."""
    name, blanco, pardo = 'Palacio Justo Arosemena', ('Concrete', 'e3e2dd'), ('Concrete', '988a82')
    gris, claro = ('Concrete', 'bdbab4'), ('Concrete', 'efeeea')
    floor = nivel(ref)
    parts = {p[0]: p[4][0] for p in
             json.loads((Path(__file__).resolve().parents[1]/'parts.json').read_bytes())['sites'][ref]}
    outline = parts['w1311096298'][0]
    foot, top, paso = 6.4, 34.1, 3.2
    t = Cuerpo(ref, 'Torre '+name, [top-foot], blanco, outline, foot, floor)
    H = t.height

    junto = ('Concrete', '7d7c77')

    def rejilla(f, u0, u1):
        """Eight storeys: two-light sash strips set back behind mullion fins, pale panels between."""
        rows = [(u0, u1, 2.55+paso*i, 4.05+paso*i) for i in range(8)]
        f.wall(blanco, 0, f.width, 0, H, rows, reveal=.38)
        n = round((u1-u0)/1.3)
        w = (u1-u0)/n
        for r, (_, _, a, c) in enumerate(rows):
            f.quad(('Glass', '4b575c'), u0, u1, a, c, -.38)
            f.box(claro, u0, u1, a-.1, a, -.02, .1, t.mid)
            f.box(('Concrete', 'd0cec8'), u0, u1, c, c+.1, -.05, .2, t.mid)
            for i in range(n):
                v, x = u0+i*w+.05, u0+(i+1)*w-.05
                k = scene.rng.random()
                # Blinds down in most bays, open dark sashes in clusters.
                dark = k < (.55 if (i*7+r*5) % 11 < 4 else .15)
                f.quad(('Glass', '1d2326' if dark else scene.rng.choice(('66747a', '707d82', '7c878a', '5a686d'))),
                       v, x, a+.05, c-.05, -.365, t.near)
                for lo, hi, d in ((0, .06, .1), (.5, .56, .06), (.98, 1.04, .06), (c-a-.06, c-a, .08)):
                    f.box(ALUMINIO, v, x, a+lo, a+hi, -.36, -.36+d, t.near)
                for u in (v, x-.05):
                    f.box(ALUMINIO, u, u+.05, a+.06, c-.06, -.36, -.29, t.near)
                if dark and k < .3:
                    # Top-hung sash pushed open.
                    t.near.face(('Glass', '7f9096'), f.at(v+.06, a+.58, -.08), f.at(x-.06, a+.58, -.08), f.at(x-.06, a+.97, -.3), f.at(v+.06, a+.97, -.3))
                    t.near.face(('Glass', '7f9096'), f.at(v+.06, a+.97, -.305), f.at(x-.06, a+.97, -.305), f.at(x-.06, a+.58, -.085), f.at(v+.06, a+.58, -.085))
            # Tall pale panels with open dark joints, one transom line near the foot.
            y0 = 0 if not r else rows[r-1][3]+.1
            f.quad(junto, u0, u1, y0, a-.1, .012, t.near)
            for i in range(n):
                v, x = u0+i*w+.035, u0+(i+1)*w-.035
                tono = scene.rng.uniform(.95, 1.04)
                f.box(('Concrete', shade('d9d7d0', tono)), v, x, y0+.03, a-.13, .014, .06, t.near)
        for i in range(n+1):
            u = u0+w*i
            f.box(junto, u-.04, u+.04, .05, rows[-1][3], -.36, .03, t.near)
        # Crown: projecting ledge, then a weathered parapet band.
        f.box(claro, 0, f.width, H-1.12, H-.75, 0, .42, t.mid)
        f.quad(gris, 0, f.width, H-.75, H+.5, .012, t.mid)
        juntas(f, ('Concrete', 'a7a49d'), 0, f.width, H-.72, H+.45, 2.6, d=.022)
    rejilla(t.cara(180), .5, 21.65)
    rejilla(t.cara(0), 1.7, 24.6)
    # East end: white return beside a brown slab that stands proud and higher.
    for f in [t.front(i) for i in t.caras(90)]:
        t.ciega(f)
        if f.width < 5:
            juntas(f, ('Concrete', 'd2d0ca'), 0, f.width, 0, H, 0, [paso*i for i in range(1, 9)])
    f = t.edges[t.caras(90)[0]]
    W = f.width
    losa = Polygon(zona(f, (-.02, .12), (W+.5, .12), (W+.5, -3.3), (-.02, -3.3)))
    prisma(t.core, pardo, losa, t.floor-.02, floor+37.2)
    g = t.delante(f, -.02, W+.5, .12)
    juntas(g, ('Concrete', '897b74'), 0, g.width, 0, 30.8, 0, [paso*i for i in range(1, 10)])
    for i in range(9):
        # Column of small square vents near the southern edge.
        g.box(HUECO, .75, 1.05, 2.9+paso*i, 3.2+paso*i, -.02, .015, t.near)
        g.box(('Concrete', '83766f'), .68, 1.12, 2.82+paso*i, 2.9+paso*i, 0, .07, t.near)
    g.box(('Concrete', '857870'), 0, g.width, 30.68, 30.85, -.3, .1, t.mid, True)
    # West end: blind wall, one small window per storey, full-height shaft.
    f = t.cara(270)
    W = f.width
    marco = [(6.5, 7.6, 2.4+paso*i, 3.2+paso*i) for i in range(8)]
    oeste = ('Concrete', 'c4c0ba')
    f.wall(oeste, 0, W, 0, H, marco, reveal=.22)
    for i, h in enumerate(marco):
        f.window(*h, reveal=.22, glass=HUECO, frame=ALUMINIO, cols=2)
        f.box(claro, h[0]-.1, h[1]+.1, h[3], h[3]+.08, 0, .2, t.near)
    juntas(f, ('Concrete', 'b3afa8'), 4.8, W, 0, H, 0, [paso*i for i in range(1, 9)])
    fuste = ('Concrete', 'cfccc6')
    prisma(t.core, fuste, zona(f, (1.1, .75), (4.7, .75), (4.7, -2.6), (1.1, -2.6)), t.floor, floor+38.5)
    s = t.delante(f, 1.1, 4.7, .75)
    juntas(s, gris, 0, 3.6, 0, 32, 0, [paso*i for i in range(1, 11)])
    for i in range(5):
        s.box(HUECO, .5+i*.55, .8+i*.55, 29.8, 31.5, -.02, .015, t.near)
    s.box(gris, -.08, 3.68, 31.97, 32.14, -3.4, .08, t.mid, True)
    f.box(('Metal', '4e5456'), 8.2, 10.4, .05, 1.7, 0, 1.3, t.mid, True)
    for i in range(7):
        f.box(('Metal', '33383a'), 8.25, 10.35, .25+i*.2, .33+i*.2, 1.3, 1.36, t.near)
    for f in t.quedan():
        t.ciega(f)
    t.finish(.5, coping=gris, units=0)
    roof = floor+top
    # Louvred plant room behind the slab, with its thin canopy and aerial.
    caja, lama = ('Concrete', '7f716a'), ('Metal', '5f5450')
    x0, x1, z0, z1 = -2458.2, -2452.35, 872.9, 877.4
    prisma(t.core, caja, box(x0, z0, x1, z1), roof, floor+38.25)
    prisma(t.mid, lama, box(x0-.15, z0-.15, x1+.15, z1+.15), floor+38.25, floor+38.4)
    for b1, p, q in ((180, (x0, z1), (x1, z1)), (0, (x0, z0), (x1, z0)), (270, (x0, z0), (x0, z1))):
        k = mirar(t.mid, t.near, p, q, b1, roof)
        u1 = k.width*.62
        k.quad(('Metal', '3a3432'), u1-.35, u1, .05, 3.9, .012, t.near)
        k.box(pardo, .05, u1-.4, .05, 3.85, 0, .1, t.mid)
        k.box(pardo, u1+.05, k.width-.05, .05, 3.85, 0, .1, t.mid)
    prisma(t.mid, ('Metal', '4a4443'), box(-2456.6, 871.4, -2448.4, 872.9), floor+37.25, floor+37.4)
    for x in (-2456.2, -2452.4):
        t.near.tube(ACERO, [(x, 871.6, floor+37.25), (x, 872.9, floor+35.6)], .05, 4)
    mast = (-2453.4, 876.2)
    t.core.post(ACERO, mast, mast, floor+38.35, floor+42.6, .05, .025, 6)
    for y, r in ((42.3, .8), (41.7, .65), (41.1, .5)):
        t.near.tube(ACERO, [(mast[0]-r, mast[1], floor+y), (mast[0]+r, mast[1], floor+y)], .018, 4)
        for i in range(-2, 3):
            t.near.tube(ACERO, [(mast[0]+r*i/2, mast[1]-.3, floor+y), (mast[0]+r*i/2, mast[1]+.3, floor+y)], .012, 3)
    # Small plant and a pale tank, glimpsed over the parapet.
    metal = ('Metal', 'c2c4bf')
    for i in range(2):
        x = -2467.6+i*2.9
        t.near.bar(metal, (x, 877.9), (1, 0), 1.9, 1.3, roof+.3, roof+1.5)
        for j in (-.45, .45):
            t.near.post(('Metal', '4b5153'), (x+j, 877.9), (x+j, 877.9), roof+1.5, roof+1.56, .36, .36, 10)
        for j in (-.55, .55):
            t.near.bar(ACERO, (x, 877.9+j), (1, 0), 2.1, .1, roof, roof+.3)
    t.mid.post(('Concrete', 'd9dad5'), (-2461.5, 880.3), (-2461.5, 880.3), roof+.25, roof+2.2, 1, 1, 14)
    t.near.bar(gris, (-2461.5, 880.3), (1, 0), 2.4, 2.4, roof, roof+.25)

    dentro = {k: Polygon(v[0]) for k, v in parts.items() if k != 'w1311096298'}
    def interior(key, f):
        """A wall that touches a neighbour part."""
        return any(s.buffer(.05).contains(Point(f.at(f.width/2, 0, .5)[:2])) for k, s in dentro.items() if k != key)

    # Session hall: long blank white box floating over a dark stone ground strip.
    junta, piedra = ('Concrete', 'd0cfca'), ('Concrete', '77706a')
    e = Cuerpo(ref, 'Sala de sesiones '+name, [9], blanco, parts['w1382197093'][0], 0, floor)
    for bearing in (90, 180):
        for f in [e.front(i) for i in e.caras(bearing, 3)]:
            W = f.width
            f.wall(blanco, 0, W, e.base, 9, [(0, W, e.base, 2.8)], reveal=1.5)
            f.quad(piedra, 0, W, e.base, 2.8, -1.5)
            f.box(claro, -.02, W+.02, 2.8, 2.98, -.1, .12, e.mid)
            f.box(claro, -.02, W+.02, 9.2, 9.65, -.2, .1, e.mid, True)
            juntas(f, junta, 0, W, 3, 9.15, 3.05, [5, 7.1])
            for i in range(1, int(W/1.5)):
                f.quad(('Concrete', '68625d'), i*1.5-.015, i*1.5+.015, .1, 2.7, -1.485, e.near)
            if bearing == 90:
                # Wall lamps and the brackets under the coping.
                for u in (W*.3, W*.66):
                    f.box(ACERO, u-.02, u+.02, 6.5, 6.55, 0, .3, e.near)
                    f.box(('Metal', '3d4143'), u-.1, u+.1, 6.38, 6.5, .18, .42, e.near, True)
                for i in range(int(W/2.4)):
                    f.box(claro, 1.2+i*2.4, 1.32+i*2.4, 8.95, 9.2, 0, .1, e.near)
    f = e.edges[e.caras(90)[0]]
    W = f.width
    for u0, u1, n in ((W*.58, W*.58+4.6, 4), (W*.16, W*.16+5.8, 5)):
        f.quad(('Glass', '20282b'), u0, u1, .1, 2.6, -1.46, e.mid)
        for i in range(n+1):
            f.box(ALUMINIO, u0+(u1-u0)*i/n-.035, u0+(u1-u0)*i/n+.035, .1, 2.6, -1.45, -1.36, e.near)
        f.box(ALUMINIO, u0, u1, 2.05, 2.12, -1.45, -1.37, e.near)
    f.box(claro, W*.12-3, W*.12-.4, .1, 2.45, -1.5, -1.3, e.mid)
    # South side: glazed strip, white wall ends, raised terrace with a ramp, flagpoles.
    f = e.edges[e.caras(180)[0]]
    W = f.width
    f.quad(('Glass', '20282b'), 1.2, 17.6, .2, 2.7, -1.44, e.mid)
    for i in range(12):
        u = 1.2+i*16.4/11
        f.box(ALUMINIO, u-.04, u+.04, .2, 2.7, -1.43, -1.32, e.near)
    f.quad(('Glass', '20282b'), 20.2, 22.9, .5, 2.6, -1.44, e.mid)
    f.box(claro, 23.4, W, e.base, 2.8, -1.45, -.15, e.mid, True)
    y0 = e.base
    f.box(blanco, 0, W+2, y0, .2, 0, 2.3, e.mid, True)
    f.box(claro, 0, W+2, .2, .95, 2.12, 2.3, e.mid, True)
    f.box(claro, W+1.82, W+2, .2, .95, 0, 2.12, e.mid, True)
    asta = ('Metal', 'e2e4e3')
    for i in range(13):
        p = f.at(.8+i*1.85, 0, 1.95)[:2]
        e.near.post(asta, p, p, floor+.2, floor+8.2, .045, .025, 6)
        e.near.post(asta, p, p, floor+8.2, floor+8.3, .07, .05, 6)
    for f in e.quedan():
        e.ciega(f)
    e.finish(.6, units=0)
    # Lower wings. A deep grey fascia runs over pale walls with paired windows.
    rosado = ('Concrete', 'd9ccc5')
    def lisa(f, top, b):
        # Faces no capture shows: wall and window rhythm of the western wing, nothing else.
        n = max(1, round(f.width/3.6))
        holes = [((j+.5)*f.width/n-.65, (j+.5)*f.width/n+.65, 1.15, 2.3) for j in range(n)]
        f.wall(rosado, 0, f.width, b.base, top, holes, reveal=.2)
        for h in holes:
            f.window(*h, reveal=.2, glass=HUECO, frame=ALUMINIO, cols=2)

    for key, label in (('w1382197091', 'Ala norte'), ('w1382197092', 'Remate norte'), ('w1382197094', 'Basamento')):
        b = Cuerpo(ref, label+' '+name, [6.4], blanco, parts[key][0], 0, floor)
        for i, f in enumerate(b.edges):
            b.front(i)
            W = f.width
            if interior(key, f) or W < 2:
                b.ciega(f)
                continue
            north_side = key == 'w1382197091' and f.n[1] < -.9
            if north_side:
                # Ground arcade of white columns and dark glass under a plain band.
                f.wall(blanco, 0, W, b.base, 6.4, [(.5, W-.5, .15, 2.9)], reveal=1.1)
                f.quad(('Glass', '232c30'), .5, W-.5, .15, 2.9, -1.1)
                n = round((W-1)/3.4)
                for j in range(n+1):
                    u = .5+(W-1)*j/n
                    f.box(claro, max(0, u-.2), min(W, u+.2), .15, 2.9, -.5, .06, b.mid)
                for j in range(1, n*2):
                    u = .5+(W-1)*j/n/2
                    f.box(ALUMINIO, u-.03, u+.03, .15, 2.9, -1.09, -1.02, b.near)
                f.box(ALUMINIO, .5, W-.5, 2.1, 2.16, -1.09, -1.03, b.near)
                high = [(.9+j*(W-1.8)/n+.2, .9+(j+1)*(W-1.8)/n-.2, 4.9, 5.5) for j in range(n)]
                for h in high:
                    f.box(('Glass', '39464b'), *h, 0, .02, b.near)
                f.box(claro, 0, W, 3.05, 3.25, 0, .5, b.mid)
            else:
                lisa(f, 6.4, b)
            f.box(gris, -.02, W+.02, 5.7, 6.9, 0, .55, b.mid, True)
            f.box(claro, -.02, W+.02, 6.9, 7, -.1, .6, b.near, True)
        b.finish(.5, units=0)
    c = Cuerpo(ref, 'Vestíbulo '+name, [3.2], blanco, parts['w1382197095'][0], 0, floor)
    for i, f in enumerate(c.edges):
        c.front(i)
        W = f.width
        if W < 5 or interior('w1382197095', f):
            c.ciega(f)
            continue
        if f.n[0] < -.9:
            # Western service wing: windows over condensers, deep flat fascia, pipe on the roof edge.
            n = round(W/3.6)
            holes = [((j+.5)*W/n-.65, (j+.5)*W/n+.65, 1.15, 2.3) for j in range(n)]
            f.wall(rosado, 0, W, c.base, 3.2, holes, reveal=.2)
            for j, x in enumerate(holes):
                f.window(*x, reveal=.2, glass=HUECO, frame=ALUMINIO, cols=2)
                if j % 4 != 3:
                    f.cooler(x[0]+.22, .45)
            f.box(gris, -.3, W+.3, 2.62, 3.5, 0, .95, c.mid, True)
            f.box(claro, -.3, W+.3, 3.5, 3.56, -.1, 1, c.near, True)
            c.near.tube(claro, [f.at(0, 3.85, .6), f.at(W, 3.85, .6)], .05, 5)
            for j in range(n+1):
                c.near.tube(claro, [f.at(j*W/n, 3.55, .6), f.at(j*W/n, 3.85, .6)], .03, 4)
            continue
        lisa(f, 3.2, c)
        f.box(gris, -.02, W+.02, 2.62, 3.5, 0, .55, c.mid, True)
    c.finish(.3, units=0)
    # Grounds: tall flagpole, picket fence, sliding gate, wall along the avenue.
    mid = scene.part('Recinto', f'Mid Cerca {name}')
    near = scene.part('Recinto', f'Near Cerca {name}')
    p = (-2437, 914)
    mid.post(asta, p, p, scene.walk_y(*p)-.2, scene.walk_y(*p)+12, .09, .04, 8)
    mid.bar(('Concrete', 'c9c5bb'), p, (1, 0), 1.6, 1.6, scene.walk_y(*p)-.2, scene.walk_y(*p)+.25)
    reja(mid, near, [(-2501, 838), (-2502, 873), (-2489, 902), (-2476, 921), (-2465, 932)], 2.5, .16, zocalo=.35)
    # Gate: heavy frame with a top beam, as seen from Calle 22B Este.
    a0, a1 = (-2413.5, 928.6), (-2391.2, 932.6)
    a, L = axis(a0, a1), dist(a0, a1)
    y = (scene.walk_y(*a0)+scene.walk_y(*a1))/2
    tallo = ('Metal', '1c1d20')
    for u in (0, 6.5, 13, L-5.2, L):
        mid.bar(tallo, shift(a0, a, u), a, .22, .22, scene.walk_y(*shift(a0, a, u))-.2, y+(3.7 if u < L-1 else 3.1))
    mid.bar(tallo, shift(a0, a, (L-5.2)/2, .12), a, L-5.2, .2, y+3.35, y+3.68)
    for lo in (.15, 1.15, 2.2, 3.1):
        mid.bar(tallo, shift(a0, a, L/2), a, L, .08, y+lo, y+lo+.1)
    n = int(L/.17)
    for i in range(1, n):
        q = shift(a0, a, L*i/n)
        near.bar(tallo, q, a, .025, .05, y+.2, y+3.15)
    tapia = ('Concrete', 'a8a59b')
    line = [(-2483, 803.5), (-2491, 813), (-2498.5, 825), (-2501, 838)]
    for p, q in zip(line, line[1:]):
        a, size = axis(p, q), dist(p, q)
        n = round(size/3)
        for i in range(n):
            s, e1 = shift(p, a, size*i/n), shift(p, a, size*(i+1)/n)
            h = max(scene.walk_y(*s), scene.walk_y(*e1))
            mid.bar(tapia, shift(s, a, size/n/2), a, size/n, .16, h-.7, h+2.1)
            near.bar(('Concrete', '96938a'), s, a, .3, .28, h-.7, h+2.22)


def anexo(ref='w605386929'):
    """Panelled wedge with ribbon windows. Both south corners are sharp prows with a tall fin."""
    name, panel = 'Anexo de la Asamblea', ('Concrete', 'd0d3d1')
    junta, sombra, pizarra = ('Concrete', 'b1b5b3'), ('Concrete', '565b5d'), ('Concrete', '9da1a1')
    banda, azul, perfil = ('Glass', '1f3f4e'), ('Glass', '2b7d95'), ('Metal', '2b3a42')
    marco_azul = ('Metal', '1f5a70')
    floor = nivel(ref)
    pts = scene.data[ref]['points']
    planta = Polygon(pts)
    mid = scene.part('Edificios', f'Mid Detalles {name} · {ref}')
    near = scene.part('Detalle de fachadas', f'Near Detalles {name} · {ref}')
    core = scene.part('Edificios', f'Remates {name} · {ref}')
    A, C = (-2477.0, 820.4), (-2369.9, 819.0)
    G, P, I = pts[6], pts[7], pts[8]
    sur = mirar(core, near, A, C, 180, floor)
    W = sur.width
    # Levels over the floor, solved from six viaduct captures on the mapped wall:
    # soffit, roofs, ribbons, blue prow ribbon, underside of the south fascia.
    vuelo, techo, alto = 1.7, 24.7, 27.65
    filas, alta = [7.25, 11.6, 16.05, 20.45], .82
    az0, az1, faja = 19.25, 21.05, 23.5
    fondo = 3.2
    libre = Polygon(zona(sur, (9.5, 3), (W-9.5, 3), (W-9.5, -fondo), (9.5, -fondo)))
    punta = Polygon([G, P, I])
    cuerpo = max(polygons(planta.difference(libre).difference(punta.buffer(.01))), key=lambda p: p.area)
    b = Cuerpo(ref, name, [techo-vuelo], panel, anillo(cuerpo), vuelo, floor, roof=('Concrete', '9da09d'), soffit=sombra)

    def paneles(f, u0, u1, y0, y1, step=1.02):
        for i in range(1, int((y1-y0)/step)+1):
            f.quad(junta, u0, u1, y0+i*step-.018, y0+i*step+.018, .012, near)

    for bearing in (58, 301):
        f = b.cara(bearing)
        L = f.width
        m = (lambda a, z: (a, z)) if bearing == 58 else (lambda a, z: (L-z, L-a))
        # North-west the ribbons run up to a thin flush fin, north-east a proud one cuts them.
        aleta, cresta, baja, tope = ((9.9, 12.3), 30.1, vuelo, 12.7) if bearing == 58 else ((9.9, 11.2), 30.5, techo-.5, 10.3)
        u0, u1 = m(tope, L-8.9)
        holes = [(u0, u1, y-vuelo, y-vuelo+alta) for y in filas]
        f.wall(panel, 0, L, 0, b.height, holes, reveal=.45)
        for h in holes:
            f.quad(banda, *h, -.45)
            n = round((u1-u0)/1.5)
            for i in range(n):
                u = u0+(u1-u0)*i/n
                f.box(perfil, u-.03, u+.03, h[2], h[3], -.44, -.36, b.near)
                if scene.rng.random() < .3:
                    f.quad(('Glass', scene.rng.choice(('3d6c80', '16303c', '5b7f88', '2f5a6d'))), u+.04, u+(u1-u0)/n-.04, h[2]+.06, h[3]-.04, -.43, b.near)
            f.box(perfil, u0, u1, h[2], h[2]+.06, -.44, -.34, b.near)
            f.box(('Concrete', 'bfc3c1'), u0, u1, h[2]-.07, h[2], -.05, .05, b.near)
        edges = [0]+[y for h in holes for y in h[2:4]]+[b.height]
        for lo, hi in zip(edges[::2], edges[1::2]):
            juntas(f, junta, u0, u1, lo+.02, hi-.08, 1.5, [(lo+hi)/2] if hi-lo > 2 else (), .026)
            # Weathered panels, each a slightly different pale grey.
            n = round((u1-u0)/1.5)
            for a, c in ((lo+.02, (lo+hi)/2), ((lo+hi)/2, hi-.08)):
                for i in range(n):
                    if scene.rng.random() < .6:
                        u = u0+(u1-u0)*i/n
                        f.quad(('Concrete', shade('d0d3d1', scene.rng.uniform(.965, 1.025))), u, u+(u1-u0)/n, a, c, .013, near)
        # Prow: taller, one blue ribbon that turns the corner.
        p0, p1 = m(0, 9.9)
        g = b.delante(f, p0, p1, 0)
        g.part, g.near, g.floor = core, near, floor
        corner = f.at(m(0, 0)[0], 0)[:2]
        s0, s1 = (W-9.5, W) if bearing == 58 else (0, 9.5)
        proa = Polygon([corner, f.at(m(9.9, 9.9)[0], 0)[:2], f.at(m(9.9, 9.9)[0], 0, -7.6)[:2],
                        sur.at((s0 if bearing == 58 else s1), 0, -7)[:2], sur.at((s0 if bearing == 58 else s1), 0)[:2]]).convex_hull.intersection(planta)
        prisma(core, panel, proa.buffer(-.015, join_style='mitre'), floor+techo-.02, floor+alto)
        gm = (lambda a, z: (a, z)) if bearing == 58 else (lambda a, z: (g.width-z, g.width-a))
        sm = (lambda a, z: (W-z, W-a)) if bearing == 58 else (lambda a, z: (a, z))
        for h, (v0, v1), (w0, w1) in ((g, gm(0, 8.9), gm(0, 9.9)), (sur, sm(0, 9.2), sm(0, 9.5))):
            h.box(azul, v0, v1, az0, az1, 0, .03, mid)
            n = round((v1-v0)/1.45)
            for i in range(1, n):
                u = v0+(v1-v0)*i/n
                h.box(marco_azul, u-.03, u+.03, az0, az1, .03, .09, near)
            h.box(panel, v0, v1, az1, az1+.25, 0, .22, mid, True)
            h.box(panel, v0, v1, az0-.2, az0, 0, .16, mid, True)
            paneles(h, w0, w1, vuelo, az0-.4)
            paneles(h, w0, w1, az1+.3, alto-.3)
        for y in filas[:3]:
            a, z = gm(8.6, 9.5)
            g.box(HUECO, a, z, y-.45, y+.4, -.02, .02, near)
            g.box(perfil, a-.04, z+.04, y-.53, y-.45, 0, .07, near)
            a, z = sm(5.6, 9.5)
            sur.box(HUECO, a, z, y+.3, y+.8, -.02, .025, near)
            sur.box(panel, a, z, y+.8, y+.92, 0, .12, near)
        # Roof fin beside the prow, closing block at the far end.
        for (a, z), crest, deep in ((m(*aleta), cresta, 5 if bearing == 58 else 6.5), (m(L-8.6, L), 27.95, 6)):
            thin = bearing == 301 and deep > 6
            d, foot = (.03, baja) if thin else (.22, vuelo)
            prisma(core, panel, zona(f, (a, d), (z, d), (z, -deep), (a, -deep)), floor+foot, floor+crest)
            k = b.delante(f, a, z, d)
            k.floor = floor
            paneles(k, 0, k.width, foot, crest-.2)
            for side, pq in ((1, ((z, .22), (z, -deep))), (-1, ((a, .22), (a, -deep)))):
                q = zona(f, *pq)
                n = f.a[0]*side, f.a[1]*side
                j = Front(mid, near, q[0], q[1], floor)
                j = j if j.n[0]*n[0]+j.n[1]*n[1] > 0 else Front(mid, near, q[1], q[0], floor)
                paneles(j, 0, j.width, techo, crest-.2)
    # North tip: roof rising to the point over a glazed corner.
    base = tuple((p+q)/2 for p, q in zip(G, I))
    v, size = axis(base, P), dist(base, P)
    def cubierta(p, extra=0):
        return floor+23.4+2.5*((p[0]-base[0])*v[0]+(p[1]-base[1])*v[1])/size+extra
    ring = anillo(punta)
    core.solid(panel, [(*p, floor+vuelo) for p in ring], [(*p, floor+22.2) for p in ring])
    inner = anillo(punta.buffer(-.15, join_style='mitre'))
    core.solid(azul, [(*p, floor+22.1) for p in inner], [(*p, cubierta(p)) for p in inner], False)
    ala = anillo(punta.buffer(.9, join_style='mitre', mitre_limit=2))
    core.solid(('Metal', '8f9698'), [(*p, cubierta(p)) for p in ala], [(*p, cubierta(p, .38)) for p in ala])
    for p, bearing in ((G, 57), (I, 301)):
        t = mirar(core, near, p, P, bearing, floor)
        # Distance from the point along the wall.
        pm = (lambda a, z: (t.width-z, t.width-a)) if dist(t.at(t.width, 0)[:2], P) < .1 else (lambda a, z: (a, z))
        a, z = pm(0, 1.3)
        t.box(azul, a, z, vuelo, 22.7, 0, .06, mid, True)
        for i in range(1, 18):
            t.box(marco_azul, a, z, vuelo+i*1.2, vuelo+i*1.2+.06, .06, .11, near)
        for i in range(1, 11):
            u = t.width*i/11
            y = cubierta(t.at(u, 0)[:2])-floor
            t.box(marco_azul, u-.03, u+.03, 22.2, y-.05, -.13, .0, near)
        for y, far in ((filas[0], 15.6), (filas[1], 16.4)) if bearing == 57 else ():
            a, z = pm(1.3, far)
            t.box(banda, a, z, y, y+alta, 0, .025, mid)
            n = round((z-a)/1.45)
            for i in range(1, n):
                t.box(ALUMINIO, a+(z-a)*i/n-.03, a+(z-a)*i/n+.03, y, y+alta, .025, .07, near)
        a, z = pm(1.3, t.width)
        paneles(t, a, z, vuelo, 22.1)
    # South: deep fascia and roof over recessed storeys.
    a0, a1 = 9.5, W-9.5
    alero = planta.intersection(Polygon(zona(sur, (a0, 1), (a1, 1), (a1, -5), (a0, -5))))
    prisma(core, panel, alero, floor+faja, floor+alto)
    sur.box(panel, a0, a1, faja, alto, 0, .9, core)
    f = b.delante(sur, a0, a1, .9)
    f.floor = floor
    juntas(f, junta, 0, f.width, faja, alto, 1.5, [faja+1.05, faja+2.1, faja+3.15])
    sur.box(('Metal', '7d8688'), a0, a1, alto, alto+.14, -.3, 1, mid, True)
    s = b.cara(180)
    s.part, S = s.part, s.width
    u = lambda g: g-9.5
    vis = faja-vuelo
    rows = [y-vuelo for y in filas]
    oeste, centro, este = (u(10.3), u(32.5)), (u(53.6), u(67.4)), (u(70), S-.3)
    s.wall(panel, 0, S, 0, vis, [(*oeste, y, y+1.5) for y in rows]+[(*centro, y, y+1.8) for y in rows]+[(*este, y, y+2.4) for y in rows], reveal=.5)
    s.quad(panel, 0, S, vis, b.height)
    for y in rows:
        s.window(*oeste, y, y+1.5, reveal=.5, glass=banda, frame=perfil, cols=15)
        s.window(*centro, y, y+1.8, reveal=.5, glass=('Glass', '17232a'), frame=perfil, cols=9)
        s.window(*este, y, y+2.4, reveal=.5, glass=('Glass', '20323a'), frame=ALUMINIO, cols=18)
        for j in range(4):
            s.box(('Metal', 'a8b0b2'), *este, y+.35+j*.55, y+.42+j*.55, -.15, .35, b.near)
        for k in range(7):
            v0 = este[0]+k*(este[1]-este[0]-.1)/6
            s.box(('Metal', '7f8789'), v0, v0+.1, y, y+2.4, -.5, .3, b.near)
        # Staggered pale sills.
        s.box(panel, centro[0]+(2.5 if y > 8 else 0), centro[1], y-.55, y-.05, 0, .9, b.mid, True)
        s.box(panel, oeste[0], oeste[1]-(3 if y > 8 else 0), y-.5, y-.05, 0, .7, b.mid, True)
    # Blue glass bay with pale louvre lines, grey stair block beside it.
    v0, v1 = u(42.6), u(53.2)
    s.box(azul, v0, v1, .9, vis, 0, 2.2, b.mid)
    bay = b.delante(s, v0, v1, 2.2)
    for i in range(1, 7):
        bay.box(marco_azul, i*1.5-.03, i*1.5+.03, .9, vis, 0, .06, b.near)
    for i in range(int(vis-.9)):
        y = 1.3+i*1
        solid = i % 4 == 0
        bay.box(panel if solid else ('Metal', 'c4d0d2'), 0, bay.width, y, y+(.45 if solid else .07), .02, .32, b.near)
    torre = Polygon(zona(s, (u(33.4), 2.6), (u(42.6), 2.6), (u(42.6), -5), (u(33.4), -5)))
    prisma(core, pizarra, torre, floor-.6, floor+33.7)
    for side in (180, 270, 90, 0):
        k = frente(anillo(torre), side, floor, mid, near)
        for i in range(1, 34):
            if side == 180 or i > 26 or side != 0 and i < 23:
                k.quad(('Concrete', '878b8b'), 0, k.width, i-.018, i+.018, .012, near)
        if side == 180:
            juntas(k, ('Concrete', '878b8b'), 0, k.width, 0, 33.6, 1.8)
    s.box(panel, u(68.1), u(69.6), 0, vis, 0, 2.6, b.mid)
    # Entrance slab on slender columns over the glazed ground storey.
    sur.box(panel, 38, 91, 4.4, 5.05, -3.2, 2.3, mid, True)
    sur.box(('Concrete', 'bfc3c1'), 38, 91, 5.05, 5.15, -3.2, 2.4, near, True)
    for i in range(9):
        p = sur.at(39.2+i*6.3, 0, 1.7)[:2]
        mid.post(('Concrete', 'c9ccca'), p, p, scene.walk_y(*p)-.3, floor+4.45, .2, .2, 10)
    for f in b.quedan():
        b.ciega(f)
    b.finish(.35, units=0)
    plinto = planta.difference(libre).buffer(-2.4, join_style='mitre')
    prisma(core, sombra, plinto, floor-2.2, floor+vuelo+.05)
    for p, q, bearing in ((C, pts[3], 58),):
        f = mirar(mid, near, p, q, bearing, floor)
        for i in range(11):
            q = f.at(2.6+6.1*i, 0, -.8)[:2]
            mid.bar(('Concrete', 'a7aaa7'), q, f.a, .7, .7, scene.walk_y(*q)-.4, floor+vuelo+.02)
    # Glazed ground storey to the plaza, where the ground stands higher.
    for g0, g1 in ((10.3, 32.5), (43, 67.4), (70, W-10)):
        s.box(('Glass', '24343b'), u(g0), u(g1), scene.walk_y(*sur.at(g0, 0)[:2])-floor-vuelo-.1, 1.3, 0, .05, b.mid)


def servicio(ref='w697835769'):
    """One-storey service building on Calle 22B Este: recessed bays, hipped entrance roof, grey pickets.

    The mapped corners fit two street captures. Heights scale from the wall foot and the camera height."""
    name = 'Edificio de servicio de la Asamblea'
    muro, nicho, pizarra = ('Concrete', 'c0c2c1'), ('Concrete', '8f9498'), ('Metal', '505a62')
    chapa, gris = ('Metal', '878d91'), ('Metal', '7f878b')
    pts = scene.data[ref]['points']
    floor = scene.walk_y(-2414, 944.5)
    alto, alero, x0, x1 = 3.8, 3.35, -2439.3, -2421.83
    planta = Polygon(pts)
    def trozo(a, z):
        return anillo(max(polygons(planta.intersection(box(a, 900, z, 980))), key=lambda p: p.area))
    def interior(f, c):
        return any(abs(f.at(f.width/2, 0)[0]-x) < .05 and abs(f.n[0]) > .9 for x in c)
    # West end: plain block with one wide window to the car park.
    o = Cuerpo(ref, name+' oeste', [alto], muro, trozo(-2460, x0), floor=floor)
    f = o.cara(0)
    u = f.width-3.9 if f.at(0, 0)[0] < f.at(f.width, 0)[0] else 2.1
    f.wall(muro, 0, f.width, o.base, alto)
    f.quad(HUECO, u, u+1.8, 2, 2.65, .015, o.mid)
    for g in o.quedan():
        o.ciega(g)
    o.finish(.12, units=0)
    # Middle: hipped metal roof over the recessed entrance.
    m = Cuerpo(ref, name+' entrada', [alero-.5], muro, trozo(x0, x1), floor=floor)
    f, H = m.cara(180), m.height
    W, hondo = f.width, 2.4
    f.wall(muro, 0, W, m.base, H, [(.5, W-.6, m.base, H)], reveal=.02)
    b = m.delante(f, .5, W-.6, -hondo)
    w = b.width
    b.quad(muro, 0, w, m.base, H)
    for a, side in ((.5, 1), (W-.6, -1)):
        q = [f.at(a, y, d) for y, d in ((m.base, 0), (H, 0), (H, -hondo), (m.base, -hondo))]
        m.mid.face(muro, *q[::side])
    f.box(('Concrete', 'a9aaa6'), .5, W-.6, H-.06, H, -hondo, 0, m.mid, True)
    b.quad(HUECO, 3.6, 8, 1.25, 2.65, .02, m.mid)
    for i in range(5):
        b.box(ALUMINIO, 3.6+i*1.1-.03, 3.6+i*1.1+.03, 1.25, 2.65, .02, .06, m.near)
    b.quad(HUECO, 8.5, 13.2, m.base, 2.7, .02, m.mid)
    b.quad(('Metal', '454b50'), 13.6, w-.3, m.base, 2.7, .02, m.mid)
    for i in range(1, 9):
        b.box(gris, 13.6+(w-13.9)*i/9-.012, 13.6+(w-13.9)*i/9+.012, .4, 2.7, .02, .05, m.near)
    g = m.cara(0)
    e = lambda x: abs(x-g.at(0, 0)[0])
    holes = [(*sorted((e(a), e(z))), y0, y1) for a, z, y0, y1 in (
        (-2438.6, -2437.3, m.base, 2.45), (-2435.4, -2434.5, 1.85, 2.45), (-2431.9, -2431, 1.85, 2.45))]
    g.wall(muro, 0, g.width, m.base, H)
    for h in holes:
        g.quad(HUECO, *h, .015, m.mid)
    for g in m.quedan():
        if not interior(g, (x0, x1)):
            m.ciega(g)
    ring = [f.at(u, 0, d)[:2] for u, d in ((.02, .35), (W-.02, .35), (W-.02, -14.5), (.02, -14.5))]
    cima = [f.at(u, 0, d)[:2] for u, d in ((6.6, -6.6), (W-6.6, -6.6), (W-6.6, -7.6), (6.6, -7.6))]
    lo, hi = [(*p, floor+H) for p in ring], [(*p, floor+alero) for p in ring]
    m.core.solid(pizarra, lo, hi)
    m.core.solid(chapa, hi, [(*p, floor+5.3) for p in cima], False)
    # East: walls with deep bays and a plain parapet, eaves to the car park.
    c = Cuerpo(ref, name+' este', [alto], muro, trozo(x1, -2390), floor=floor)
    T = c.height
    for i, f in enumerate(c.edges):
        c.front(i)
        W = f.width
        if interior(f, (x1,)) and W > 3:
            # Only the strip over the lower entrance roof shows.
            f.quad(muro, 0, W, 2.8, T)
            continue
        sur, norte = f.n[1] > .3, f.n[1] < -.9
        bays, slots, holes = [], [], []
        if sur and W > 11:
            bays = [(.2, 3.25), (4, 6.5), (7.15, 9.8)]
            slots = [(10.5, 11.6, 1.3, 1.72), (10.5, 11.6, 2, 2.42)]
        elif sur and W > 3.5:
            bays = [(.5, 3.3)]
        elif sur and 2 < W < 2.8:
            slots = [(.3, 1.4, 1.3, 1.72), (.3, 1.4, 2, 2.42)]
        elif norte:
            holes = [(*sorted((abs(a-f.at(0, 0)[0]), abs(a+1.1-f.at(0, 0)[0]))), .75, 2.45) for a in (-2421, -2412.8)]
        elif f.n[0] > .8 and W > 5:
            holes = [(1, 2.6, 1.35, 2.75), (3.7, 4.4, 2.15, 2.75)]
        f.wall(muro, 0, W, c.base, T, [(*b, c.base, 3) for b in bays], reveal=.6)
        for k, b in enumerate(bays):
            f.quad(nicho, *b, .8, 3, -.6)
            f.quad(muro, *b, c.base, .8, -.6)
            if W > 11 and k == 1:
                f.cooler(b[1]-.95, 2.2, -.58)
        for h in slots:
            f.quad(nicho, *h, .015, c.mid)
            f.box(('Concrete', '6f7478'), h[0], h[1], h[3]-.06, h[3], .015, .03, c.near)
        for h in holes:
            f.quad(HUECO if norte else VIDRIO, *h, .015, c.mid)
        if norte:
            f.box(chapa, 0, W, T-.16, T, .01, .7, c.mid, True)
        if f.n[0] > .8 and W > 5:
            # Flat canopy of the east gate, cut short of the drive.
            f.box(pizarra, .1, W-.1, 3.12, 3.5, .01, 2.4, c.mid, True)
            f.box(('Concrete', 'd3d2cc'), .25, W-.25, 3.08, 3.12, .01, 2.25, c.mid, True)
            k = f.at(.35, 0, .6)[:2]
            c.mid.post(pizarra, k, k, floor+c.base, floor+3.1, .08, .08, 6)
    c.finish(0, units=0)
    reja(c.mid, c.near, [(-2444.4, 949.5), (-2422.4, 949.3), (-2419.1, 946.6), (-2412.3, 945.35), (-2405.2, 942.6)],
         2.4, .16, 2.9, zocalo=.4, tinta=gris, pie=('Concrete', 'b2b4b3'))


# Avenida Justo Arosemena -----------------------------------------------------
def bloque(ref='w384048953'):
    """Old concrete block: finned upper deck over dark recessed shops, steel hoardings on top."""
    name, crudo = 'Bloque de aletas', ('Concrete', 'b3aa9b')
    viejo, oscuro = ('Concrete', '8b8479'), ('Concrete', '4b4a47')
    floor = nivel(ref)
    w, n, e, s = (-2263.8, 913.0), (-2233.8, 892.6), (-2215.8, 918.8), (-2246.0, 939.1)
    planta = Polygon([w, n, e, s])
    deck, top = 6.25, 9.25
    b = Cuerpo(ref, 'Cubierta '+name, [top-deck], crudo, [w, n, e, s], deck, floor, roof=('Concrete', '77736b'), soffit=('Concrete', '7d776c'))
    fondo = ('75695a', '8a8268', '5c5a52', 'a09a80', '8b7f68', '6b6458')
    for bearing in (326, 55, 235):
        f = b.cara(bearing)
        W, H = f.width, b.height
        f.wall(crudo, 0, W, 0, H, [(.35, W-.35, .32, H-.42)], reveal=.5)
        count = round((W-.7)/.88)
        step = (W-.7)/count
        f.quad(('Concrete', '55524a'), .35, W-.35, .32, H-.42, -.5)
        for i in range(count):
            u = .35+i*step
            r = scene.rng.random()
            f.quad(HUECO if r < .16 else ('Concrete', scene.rng.choice(fondo)), u+.03, u+step-.03, .36, H-.46, -.485, b.near)
            if r > .55:
                f.box(('Concrete', '6f695d'), u, u+step, 1.35, 1.43, -.48, -.4, b.near)
        for i in range(count+1):
            # Fins widen and lean outward towards the top beam.
            u, t = .35+i*step, .085
            tono = ('Concrete', shade('bdb4a5', scene.rng.uniform(.86, 1.06)))
            lo = [f.at(u+j, .28, d) for j, d in ((-t, -.5), (t, -.5), (t, -.02), (-t, -.02))]
            hi = [f.at(u+j, H-.4, d) for j, d in ((-t, -.5), (t, -.5), (t, .34), (-t, .34))]
            (b.near if i % 2 else b.mid).solid(tono, lo, hi, False)
        f.box(crudo, -.1, W+.1, H-.42, H+.05, -.1, .46, b.core, True)
        f.box(viejo, -.05, W+.05, H+.05, H+.12, -.1, .4, b.near, True)
        f.box(viejo, -.02, W+.02, -.02, .3, -.05, .1, b.mid)
        for _ in range(int(W/3)):
            u = scene.rng.uniform(.5, W-1.5)
            f.quad(('Concrete', '938a7c'), u, u+scene.rng.uniform(.3, 1.2), H-.4, H-.02, .472, b.near)
    for f in b.quedan():
        b.ciega(f)
    b.finish(0, units=0)
    # Set-back roof slab over a dark clerestory.
    prisma(b.core, oscuro, planta.buffer(-5, join_style='mitre'), floor+top, floor+top+.75)
    prisma(b.core, ('Concrete', '6e6a62'), planta.buffer(-4.2, join_style='mitre'), floor+top+.75, floor+top+1.15)
    # Recessed walls. The north-west one stands 4 m back behind the columns.
    nw, ne, sw = (frente([w, n, e, s], k, floor, b.mid, b.near) for k in (326, 55, 235))
    back = Polygon(zona(nw, (1.7, -4), (nw.width-1.7, -4), (nw.width-1.7, -60), (1.7, -60))).intersection(planta)
    g = Cuerpo(ref, 'Comercios '+name, [3.3, deck-3.3], ('Concrete', '66686a'), anillo(back.simplify(.05)), 0, floor)
    f = g.cara(326)
    W = f.width
    bays = [(1, 5.5), (6.5, 11), (12, 16.5), (17.5, 20.6)]
    f.wall(('Concrete', '58595a'), 0, W, g.base, deck, [(*h, .1, 2.7) for h in bays], reveal=.35)
    for i, h in enumerate(bays):
        f.shutter(*h, .1, 2.7, reveal=.35, color=('Metal', ('34507f', '3c4a5c', '34507f', '5a5f63')[i]))
    f.quad(('Concrete', '3a3937'), 6, 20.5, 4.3, 5.9, .02)
    f.panel(('Concrete', 'dfe2e4'), 7, 19, 3, 4.1, .03, .16, ('Metal', '2f4677'))
    # White portal with a curved gable near the western corner.
    u0, u1, blanco = W-8, W-3.4, ('Concrete', 'd9dcdd')
    c = (u0+u1)/2
    f.box(blanco, u0, u1, g.base, 3.5, 0, .5, g.mid)
    line = [(u0, 3.5), (u0, 3.9), (u0+.5, 3.9)]+[(c-1.5*cos(pi*i/8), 4+.95*sin(pi*i/8)) for i in range(9)]+[(u1-.5, 3.9), (u1, 3.9), (u1, 3.5)]
    f.shape(blanco, line, .5, g.mid)
    f.box(('Metal', '4b5358'), u0+1, u1-1, .05, 2.5, .5, .53, g.mid)
    for y in range(1, 11):
        f.quad(('Metal', '3b4246'), u0+1, u1-1, .05+y*.22, .09+y*.22, .545, g.near)
    for u in (u0+.15, u1-.5):
        f.box(('Concrete', 'c5c9ca'), u, u+.35, 0, 3.4, .5, .62, g.near)
    f.box(('Concrete', 'c5c9ca'), u0-.1, u1+.1, 3.35, 3.6, 0, .7, g.near)
    # Flared columns carry the deck along the avenue.
    for i in range(6):
        x = nw.at(1.2+i*(nw.width-2.4)/5, 0, -1.1)[:2]
        b.core.post(('Concrete', '77736b'), x, x, scene.walk_y(*x)-.3, floor+4.9, .42, .42, 10)
        b.mid.post(('Concrete', '77736b'), x, x, floor+4.9, floor+deck+.02, .42, 1.05, 10, False)
    f = g.cara(55)
    W = f.width
    beige, gris, verde = ('Concrete', 'd2c5ae'), ('Concrete', '737678'), ('Concrete', '7cc62f')
    bajos = [(W*.38, W*.38+1.3, .1, 2.45), (W*.47, W*.47+1.9, .9, 2.4), (W*.66, W*.66+3.6, .1, 2.6), (W*.84, W*.84+1.6, .9, 2.4)]
    f.wall(gris, 0, W, g.base, 3.3, bajos, reveal=.25)
    for h in bajos:
        f.window(*h, reveal=.25, glass=HUECO, frame=ALUMINIO, cols=2)
    f.wall(beige, 0, 4.4, 3.3, deck)
    f.wall(oscuro, 4.4, W, 3.3, deck)
    f.box(('Concrete', '57595a'), 4.4, 15.6, 3.55, deck-.05, 0, .75, g.mid)
    caja = g.delante(f, 4.4, 15.6, .75)
    for i in range(7):
        u = .3+i*1.53
        caja.box(('Metal', '2f3133'), u, u+1.45, 3.95, 5.95, .01, .07, g.near)
        caja.quad(('Glass', scene.rng.choice(('5d676a', '39464b', '7d8482', '2a3336'))), u+.08, u+1.37, 4.03, 5.87, .085, g.near)
    caja.cooler(7.6, 4.9, .09)
    f.box(verde, 4.4, W-3, 2.85, 3.5, .02, .82, g.mid)
    f = g.cara(235)
    W = f.width
    claro = ('Concrete', 'd4d5d1')
    altas = [(1+i*W/5, i*W/5+W/5-.4, 3.9, 5.5) for i in range(5)]
    f.wall(claro, 0, W, g.base, deck, altas, reveal=.3)
    for h in altas:
        f.window(*h, reveal=.3, glass=HUECO, frame=ACERO, cols=3)
    for f in g.quedan():
        g.ciega(f)
    for i in range(4):
        x = sw.at(1+i*(sw.width-2)/3, 0, -.5)[:2]
        b.mid.post(('Concrete', '8b8479'), x, x, scene.walk_y(*x)-.3, floor+deck+.02, .35, .35, 8)
    # Loading stair at the south-east end, full height.
    tira = [e, (-2217.7, 920.1), (-2215.6, 923.2), (-2241.4, 940.7), (-2244.3, 936.5), (-2246, 937.7)]
    tira = max(polygons(Polygon(scene.data[ref]['points']).difference(Polygon(zona(nw, (-3, 3), (nw.width+3, 3), (nw.width+3, -27.1), (-3, -27.1))))), key=lambda p: p.area)
    t = Cuerpo(ref, 'Escalera de carga '+name, [3.6, 3.2, 3.2], ('Concrete', 'b8b1a3'), anillo(tira.simplify(.05)), 0, floor)
    f = t.cara(55)
    W = f.width
    gate = (.4, W-.4)
    f.wall(t.wall, 0, W, t.base, t.height, [(*gate, .2, 2.9), (*gate, 3.9, 6.3), (*gate, 7, 9.4)], reveal=.2)
    f.shutter(*gate, .2, 2.9, reveal=.2, color=('Metal', '565a5c'))
    f.quad(('Glass', '2b3438'), *gate, 3.9, 6.3, -.2)
    f.shutter(*gate, 7, 9.4, reveal=.2, color=('Metal', '8d908d'))
    for f in t.quedan():
        t.ciega(f)
    t.finish(.4, units=0)
    chapa = ('Metal', 'c3c7c2')
    valla(b, (-2238, 919.5), 118, 8.4, 4.8, 13.4, chapa, foot=3, cols=7)
    valla(b, (-2237.2, 903.5), 107, 8, 4.6, 12.4, chapa, foot=3, cols=7)
    valla(b, (-2244.5, 905.5), 335, 6.6, 4.6, 14.4, ('Metal', '2d2f31'), ('Metal', 'b65a3c'), foot=3, cols=3, rows=2, back=('Metal', 'a3a698'))
    valla(b, (-2230, 926), 320, 2.4, 6.6, 9, ('Metal', '3a3d3f'), foot=3, cols=1, rows=1, depth=1)


def pabellon(ref='w384048960'):
    """Teal glass pavilion over the Metro stairs, with a stone wall and roof ducts."""
    name, teal, marco = 'Pabellón del Metro', ('Glass', '1a8589'), ('Metal', '8b9091')
    oscuro, piedra = ('Glass', '24524d'), ('Concrete', 'cdac8d')
    # The hall floor meets the plaza at the open south-west end.
    ring = scene.data[ref]['points']
    boca = min(ring, key=lambda v: v[0]-v[1])
    b = Cuerpo(ref, name, [6.7], teal, floor=scene.walk_y(*boca)+.05, roof=('Concrete', 'a3a5a1'))
    vano, cinta = 3.85, 4.25
    menta, perfil, junta = ('Concrete', 'a9cdb5'), ('Metal', '2c7f80'), ('Glass', '11686d')
    for bearing in (141, 321):
        f = b.cara(bearing)
        W = f.width
        side = bearing == 141
        posts = [6.6+i*(W-7.1)/8 for i in range(9)] if side else [.35+i*(W-.85)/11 for i in range(12)]
        f.quad(oscuro, posts[0], W-.2, .35, vano, -.12)
        f.quad(menta, posts[0], W-.2, .35, vano, -.4)
        f.wall(('Concrete', '8f918e'), 0, W, b.base, .35)
        for u in posts:
            f.box(perfil, u, u+.14, .35, vano, -.12, .05, b.mid)
        f.box(perfil, posts[0], W-.2, 1.9, 1.96, -.1, .01, b.near)
        if side:
            f.box(piedra, .35, 6.6, 0, vano, -.4, .06, b.core)
            f.box(menta, .4, 6.6, .1, vano, -.47, -.42, b.mid, back=True)
            for i in range(1, 5):
                f.quad(('Concrete', 'b6967a'), .35+i*1.25-.012, .35+i*1.25+.012, 0, vano, .075, b.near)
            for y in (1.3, 2.6):
                f.quad(('Concrete', 'b6967a'), .35, 6.6, y-.012, y+.012, .077, b.near)
        for end in ((0, .35), (W-.35, W)):
            f.box(marco, *end, 0, vano, -.5, .02, b.core)
    for bearing in (231, 51):
        f = b.cara(bearing)
        W = f.width
        for end in ((0, .5), (W-.5, W)):
            f.box(marco, *end, b.base, vano, -.5, .02, b.core)
        if bearing == 51:
            f.box(marco, .5, W-.5, .1, vano, -.3, -.1, b.core)
        else:
            portal = f
        f.wall(('Concrete', '8f918e'), 0, W, b.base, .1)
    for f in b.edges:
        W = f.width
        for i in range(3):
            f.box(('Metal', 'b4b9b9'), -.04, W+.04, vano+i*.14, vano+.09+i*.14, -.1, .1-i*.03, b.mid)
        f.quad(('Metal', '5e6668'), 0, W, vano, cinta)
        f.box(teal, 0, W, cinta, b.height, -.3, .03, b.core)
        n = max(2, round(W/1.75))
        for i in range(1, n):
            f.quad(junta, W*i/n-.02, W*i/n+.02, cinta, b.height, .045, b.near)
        f.quad(junta, 0, W, 5.45, 5.49, .048, b.near)
        f.box(('Metal', '2f3b3d'), 0, W, b.height, b.height+.1, -.3, .08, b.mid, True)
    # Hall floor, stair opening and rails seen through the open end.
    f = portal
    W, L = f.width, 20.8
    def plano(part, color, points, y, up=True):
        ring = [(*p, b.floor+y) for p in anillo(Polygon(zona(f, *points)))]
        part.face(color, *(ring if up else ring[::-1]))
    plano(b.mid, ('Concrete', 'bcbdb6'), ((.4, -.05), (.4, .5-L), (W-.4, .5-L), (W-.4, -.05)), .1)
    plano(b.mid, ('Concrete', 'cbd6cc'), ((.1, 0), (W-.1, 0), (W-.1, .1-L), (.1, .1-L)), vano, False)
    plano(b.near, ('Concrete', '2f3433'), ((1.5, -6), (1.5, -17), (W-1.5, -17), (W-1.5, -6)), .125)
    f.quad(menta, .4, W-.4, .1, vano, .9-L, b.mid)
    for u in (1.45, W/2, W-1.45):
        b.near.tube(('Metal', 'c6caca'), [f.at(u, .1, -5.8), f.at(u, 1.05, -5.8), f.at(u, 1.05, -9), f.at(u, .1, -12)], .03, 5)
    for i in range(6):
        for u in (.75, W-.75):
            p = f.at(u, 0, -1.5-i*3.2)[:2]
            b.mid.post(('Metal', 'a8acab'), p, p, b.floor+.05, b.floor+vano, .11, .11, 8)
    b.finish(0, units=0)
    side = b.edges[b.caras(141)[0]]
    Y, tubo = b.height, ('Metal', 'b9bcb8')
    for d, r, u0, u1 in ((-.8, .3, 4.6, 18.6), (-1.6, .22, 5.2, 17.6)):
        b.mid.tube(tubo, [side.at(u0, Y+.05, d-.9), side.at(u0, Y+.75, d-.5), side.at(u0+.5, Y+.95, d), side.at(u1-.4, Y+.95, d), side.at(u1, Y+.75, d-.3), side.at(u1, Y+.05, d-.5)], r, 8)
        for i in range(7):
            u = u0+1+i*(u1-u0-2)/6
            b.near.tube(ACERO, [side.at(u, Y, d), side.at(u, Y+.7, d)], .05, 4)
            b.near.tube(('Metal', '8f9391'), [side.at(u+.4, Y+.95, d), side.at(u+.48, Y+.95, d)], r+.04, 8)
    side.box(('Metal', '4b5254'), .9, 4, Y+.1, Y+1.7, -4.6, -1.5, b.mid, True)
    for i in range(7):
        side.box(('Metal', '30373a'), .95, 3.95, Y+.3+i*.19, Y+.38+i*.19, -1.5, -1.42, b.near)


def gandhi(ref='w609032978'):
    """Crimson apartments with a white mission arch, slim pilasters and a low gable.

    Heights and front widths solved from three captures on the mapped corners."""
    name, rojo = 'Edificio Gandhi', ('Concrete', 'c43a4b')
    blanco, hondo = ('Concrete', 'd8dadd'), ('Concrete', '9c2a3a')
    teja, high = ('Metal', '5c6166'), 3.34
    b = Cuerpo(ref, name, [high]*5, rojo, roof=teja)
    H = b.height
    f = b.cara(236)
    W, cumbre, friso = f.width, 2.1, .5
    def alero(u):
        return H+cumbre*(1-abs(u-W/2)/(W/2))
    c, r0, r1, ancho = W/2, 1.65, 3.52, .45
    spring, e, bajo = 16.75, .28, 13.2
    for u0, u1 in ((0, c-r1), (c+r1, W)):
        f.shape(rojo, [(u0, b.base), (u0, alero(u0)), (u1, alero(u1)), (u1, b.base)])
        f.shape(blanco, [(u0, alero(u0)), (u0, alero(u0)+friso), (u1, alero(u1)+friso), (u1, alero(u1))])
    for u in (0, W-.64):
        f.box(blanco, u, u+.64, b.base, H, 0, .14, b.mid)
    # White frame: opening wider below the top storey, round head above.
    F = b.delante(f, 0, W, e)
    F.part = b.core
    F.quad(blanco, c-r1, c-r0-ancho, b.base, bajo)
    F.quad(blanco, c+r0+ancho, c+r1, b.base, bajo)
    F.quad(blanco, c-r1, c-r0, bajo, spring)
    F.quad(blanco, c+r0, c+r1, bajo, spring)
    arc = [(c-r0*cos(pi*i/12), spring+r0*sin(pi*i/12)) for i in range(13)]
    top, hombro, paso = H+2.85, H+2.4, 1.4
    for (u, y), (v, w) in zip(arc, arc[1:]):
        F.shape(blanco, [(u, y), (u, top), (v, top), (v, w)])
    F.shape(blanco, [(c-r1, spring), (c-r1, hombro), (c-r1+paso, hombro), (c-r1+paso, top), (c-r0, top), (c-r0, spring)])
    F.shape(blanco, [(c+r0, spring), (c+r0, top), (c+r1-paso, top), (c+r1-paso, hombro), (c+r1, hombro), (c+r1, spring)])
    F.shape(blanco, [(c-1.1*cos(pi*i/10), top+.12*(0 < i < 10)+.48*sin(pi*i/10)) for i in range(11)])
    for u0, u1, y in ((c-r1, c-r1+paso, hombro), (c-r1+paso, c-1.1, top), (c+1.1, c+r1-paso, top), (c+r1-paso, c+r1, hombro)):
        F.box(blanco, u0, u1, y-.02, y+.12, -.5, .06, b.mid, True)
    f.box(blanco, c-r1, c-r1+.02, b.base, hombro, 0, e-.01, b.core)
    f.box(blanco, c+r1-.02, c+r1, b.base, hombro, 0, e-.01, b.core)
    f.box(blanco, c-r1+paso, c+r1-paso, H+1.9, top, -.5, 0, b.core, True)
    # Jambs, arch soffit and the stair well behind.
    fondo = -1.1
    for s, u, v in ((1, c-r0, c-r0-ancho), (-1, c+r0, c+r0+ancho)):
        for lo, hi, x in ((b.base, bajo, v), (bajo, spring, u)):
            pts = [f.at(x, lo, e), f.at(x, hi, e), f.at(x, hi, fondo), f.at(x, lo, fondo)]
            b.core.face(hondo, *(pts if s > 0 else pts[::-1]))
        pts = [f.at(u, bajo, e), f.at(v, bajo, e), f.at(v, bajo, fondo), f.at(u, bajo, fondo)]
        b.core.face(hondo, *(pts[::-1] if s > 0 else pts))
    for (u, y), (v, w) in zip(arc, arc[1:]):
        b.core.face(hondo, f.at(u, y, e), f.at(v, w, e), f.at(v, w, fondo), f.at(u, y, fondo))
    f.quad(hondo, c-r0-ancho, c+r0+ancho, b.base, spring+r0, fondo)
    for i in range(5):
        y, a = i*high, r0+(ancho if i < 4 else 0)
        if i:
            f.box(hondo, c-a, c+a, y-.18, y, fondo, -.3, b.mid)
            f.box(ACERO, c-a, c+a, y+.95, y+1, -.36, -.32, b.near)
            for q in range(1, 10):
                f.quad(ACERO, c-a+a*q/5-.012, c-a+a*q/5+.012, y, y+.95, -.34, b.near)
        f.quad(HUECO, c-1.55, c-.35, y+1.4, y+2.8, fondo+.03, b.mid)
        f.quad(('Metal', 'c9cccb'), c+.15, c+.2, y+.05, y+2.1, fondo+.05, b.near)
        f.quad(('Glass', '3a2c2e'), c+.2, c+1.1, y+.05, y+2.1, fondo+.03, b.mid)
        if i in (2, 4):
            f.cooler(c-1.3, y+.75, fondo+.02)
    # Ends: two hooded windows per storey, a white bay, then a strip of red wall.
    for bearing in (146, 326):
        g = b.cara(bearing)
        w = g.width
        m = (lambda a, z: (w-z, w-a)) if bearing == 326 else (lambda a, z: (a, z))
        holes = [(*m(x, x+1.2), i*high+1.4, i*high+2.85) for i in range(5) for x in (1.7, 4.1)]
        g.wall(rojo, 0, w, b.base, H, holes, reveal=.2)
        g.quad(rojo, 0, w, H, H+friso)
        for h in holes:
            g.window(*h, reveal=.2, frame=('Metal', 'd5d8d8'), cols=2, rows=3)
        for i in range(5):
            y = i*high
            # The roof itself shades the top storey.
            if i < 4:
                g.box(blanco, *m(1.1, 5.5), y+3.02, y+3.14, 0, .75, b.mid, True)
                g.box(blanco, *m(10.5, w-.1), y+3.02, y+3.14, 0, .6, b.mid, True)
            if bearing == 146 and i > 1:
                g.cooler(m(1.9, 2.72)[0], y+.5)
        x = m(6.3, 10.3)
        g.box(blanco, *x, .3, H+.1, 0, 1, b.core)
        k = b.delante(g, *x, 1)
        for i in range(5):
            y = i*high
            if i:
                k.box(rojo, 0, k.width, y-.1, y+.1, 0, .05, b.near)
            # Pierced blocks on the top storey, two grilled windows below.
            celosia = i == 4
            for a, z in ((.6, 3.4),) if celosia else ((.5, 1.55), (2.35, 3.4)):
                k.quad(('Concrete', '7d8083') if celosia else VIDRIO, a, z, y+1.1, y+2.75, .015, b.mid)
                n = 6 if celosia else 4
                for q in range(1, n):
                    k.quad(blanco, a, z, y+1.1+q*1.65/n-.03, y+1.1+q*1.65/n+.03, .03, b.near)
                n = 10 if celosia else 4
                for q in range(1, n):
                    v = a+(z-a)*q/n
                    k.quad(blanco, v-.025, v+.025, y+1.1, y+2.75, .034, b.near)
    g = b.cara(56)
    w = g.width
    holes = [(u, u+1.3, i*high+1.4, i*high+2.85) for i in range(5) for u in (2, 5, 8, 12.6, 15.8, 18.8)]
    g.wall(rojo, 0, w, b.base, H, holes)
    for h in holes:
        g.window(*h, frame=('Metal', 'd5d8d8'))
    g.shape(rojo, [(0, H), (0, H+friso), (w/2, H+cumbre+friso), (w, H+friso), (w, H)])
    for u in (0, w-.64):
        g.box(blanco, u, u+.64, b.base, H, 0, .14, b.mid)
    # Gable roof, ridge across the building. In front it stops at the white frame.
    depth, vuelo = -13.15-.7, 1.8
    y = lambda u: alero(u)+friso+.02
    for u0, u1, d in ((-vuelo, c-r1-.02, .75), (c-r1-.02, c, -.02), (c, c+r1+.02, -.02), (c+r1+.02, W+vuelo, .75)):
        lo = [(*p, b.floor+y((p[0]-f.p[0])*f.a[0]+(p[1]-f.p[1])*f.a[1])) for p in
              anillo(Polygon(zona(f, (u0, d), (u1, d), (u1, depth), (u0, depth))))]
        b.core.solid(teja, lo, [(p[0], p[1], p[2]+.16) for p in lo])
        n = round((u1-u0)/.68)
        for i in range(n):
            u = u0+(u1-u0)*(i+.5)/n
            b.near.tube(('Metal', '4d5257'), [f.at(u, y(u)+.17, d), f.at(u, y(u)+.17, depth)], .035, 3)
    # Red arched porch in front of the stair.
    P = b.delante(f, 0, W, 2.4)
    c = W/2
    r, sp = 2.1, 3.25
    arc = [(c-r*cos(pi*i/10), sp+r*sin(pi*i/10)) for i in range(11)]
    left = [(c-5.2, 4.85), (c-3.8, 5.15), (c-3.1, 5.55), (c-2.65, 7), (c-1.05, 7.28), (c-.85, 7.58), (c-.45, 7.78), (c, 7.85)]
    crest = left+[(2*c-u, y) for u, y in left[::-1]][1:]
    def sube(u):
        return next(y+(z-y)*(u-a)/(d-a) for (a, y), (d, z) in zip(crest, crest[1:]) if a-1e-5 <= u <= d+1e-5)
    def arco(u):
        return sp+max(0, r*r-(u-c)**2)**.5
    cuts = sorted({round(u, 6) for u, _ in crest} | {round(u, 6) for u, _ in arc})
    for u, v in zip(cuts, cuts[1:]):
        inside = u >= c-r-1e-4 and v <= c+r+1e-4
        a, d = (arco(u), arco(v)) if inside else (b.base, b.base)
        y, z = sube(u), sube(v)
        P.shape(rojo, [(u, a), (u, y), (v, z), (v, d)])
        b.mid.face(rojo, P.at(u, y, 0), P.at(u, y, -.45), P.at(v, z, -.45), P.at(v, z, 0))
        b.mid.face(rojo, *[P.at(x, t, -.45) for x, t in ((v, d), (v, z), (u, y), (u, a))])
        if inside:
            b.mid.face(hondo, P.at(u, a, 0), P.at(v, d, 0), P.at(v, d, -2.35), P.at(u, a, -2.35))
    for x in (c-r, c+r):
        pts = [P.at(x, b.base, 0), P.at(x, sp, 0), P.at(x, sp, -2.35), P.at(x, b.base, -2.35)]
        b.mid.face(hondo, *(pts if x < c else pts[::-1]))
    P.box(rojo, c-5.2, c-4.9, b.base, 4.8, -2.38, -.01, b.mid, True)
    P.box(rojo, c+4.9, c+5.2, b.base, 4.8, -2.38, -.01, b.mid, True)
    P.box(teja, c-5.2, c+5.2, 4.7, 4.8, -2.38, -.45, b.mid, True)
    P.shape(blanco, [(c-2.2, 5.45), (c-2.2, 5.95), (c, 6.46), (c+2.2, 5.95), (c+2.2, 5.45), (c, 5.9)], .03, b.mid)
    for x in (c-4.1, c+4.1):
        P.shape(HUECO, [(x-.55, .9), (x-.55, 2.4)]+[(x-.55*cos(pi*i/6), 2.4+.5*sin(pi*i/6)) for i in range(1, 6)]+[(x+.55, 2.4), (x+.55, .9)], .02, b.mid)
        for i in range(1, 4):
            P.quad(blanco, x-.55+i*.275-.015, x-.55+i*.275+.015, .9, 2.6, .035, b.near)
    for i in range(1, 10):
        P.quad(blanco, c-r+i*.42-.02, c-r+i*.42+.02, .1, 3.2, -2.2, b.near)
    for x in (c-2.5, c+4):
        antena(b, P.at(x, 0, -.25)[:2], sube(x)-.05)


def almacen(ref='w1488716006'):
    """Cream corner block: shop below, balconies at the end, long louvred ribbons on the side."""
    name, crema, manchado = 'Edificio de galerías', ('Concrete', 'dcd8ca'), ('Concrete', 'b7b3a6')
    b = Cuerpo(ref, name, [3.7, 3.2, 3.2], crema, roof=('Concrete', '8b887f'))
    H = b.height
    f = b.cara(234)
    W = f.width
    sol = ('Concrete', 'd2c6a8')
    # Street end: loggias behind a railing and a solid corner.
    logias = [(.4, 5.9, y+.02, y+2.6) for y in (3.7, 6.9)]
    lados = [(6.7, 7.8, y+1.05, y+2.4) for y in (3.7, 6.9)]
    f.wall(sol, 0, W, 3.7, H, logias+lados, reveal=1.25)
    f.wall(('Concrete', '6c2e2d'), 0, W, b.base, 3.7, [(.9, 6.2, .1, 2.55), (6.7, 7.9, .1, 2.7)], reveal=.5)
    f.shopfront(.9, 6.2, .1, 2.55, reveal=.5, bays=4, glass=('Glass', '4a5a5e'), frame=ALUMINIO)
    f.quad(HUECO, 6.7, 7.9, .1, 2.7, -.5)
    f.panel(('Concrete', 'e1ddcc'), .7, 6.3, 3.02, 3.72, .25, .14, ('Metal', 'b9b6a8'))
    f.box(('Metal', '1f5a63'), .5, 6.5, 2.55, 3.0, 0, .9, b.mid)
    for (u0, u1, y0, y1), lado in zip(logias, lados):
        f.quad(('Concrete', 'e3ddcb'), u0, u1, y0, y1, -1.25)
        f.box(('Metal', 'dadcd8'), 2.3, 4.2, y0+.5, y0+2.15, -1.25, -1.2, b.near)
        for k in range(2):
            f.quad(('Glass', '2c6672'), 2.36+k*.93, 3.2+k*.93, y0+.56, y0+2.09, -1.185, b.near)
        f.box(('Concrete', '7d4a33'), 4.65, 5.5, y0, y0+2.05, -1.25, -1.19, b.near)
        f.box(sol, 0, 6.1, y0-.42, y0, 0, .75, b.mid)
        f.railing(('Metal', '2d3234'), .05, 6.05, y0, .95, .66, .16)
        for v in (.25, .5, .72):
            f.quad(('Metal', '2d3234'), .05, 6.05, y0+v, y0+v+.025, .7, b.near)
        f.box(crema, 6.1, W+.05, y0-.42, y0+1.02, 0, .75, b.mid, True)
        f.quad(HUECO, *lado, -1.25)
    f.box(crema, 0, W, H-.15, H+.1, 0, .8, b.mid)
    # Long side towards Edificio Gandhi.
    g = b.cara(145)
    W = g.width
    bays = [(3.4, 8.3), (9.1, 15.8), (16.5, 20.7), (21.4, 25.4), (26.2, 29.2)]
    rows = [(u0, u1, y+1.15, y+2.6) for y in (3.7, 6.9) for u0, u1 in bays]
    esquina = [(.35, 2.5, y+1.02, y+2.65) for y in (3.7, 6.9)]
    g.wall(crema, 0, W, 3.7, H, rows+esquina, reveal=.3)
    for h in esquina:
        g.quad(('Concrete', '9a9486'), *h, -.3)
        g.box(crema, -.05, 2.7, h[2]-1.45, h[2], 0, .8, b.mid, True)
    for i, h in enumerate(rows):
        g.louvres(*h, reveal=.25, color=('Glass', ('8b8a80', '77807a', '93917f')[i % 3]), pitch=.2)
        n = round((h[1]-h[0])/1.1)
        for k in range(n+1):
            u = h[0]+(h[1]-h[0]-.06)*k/n
            g.quad(('Concrete', 'c9c4b5'), u, u+.06, h[2], h[3], .006, b.near)
        g.box(crema, h[0]-.05, h[1]+.05, h[2]-.1, h[2], 0, .1, b.near)
    for u in (2.8, 8.55, 16, 20.9, 25.6):
        g.box(crema, u, u+.3, 3.7, H+1.2, 0, .1, b.mid)
    abajo = [(1.2, 4.4), (5.4, 8.8), (10, 14.4), (16, 19), (20.5, 24.5), (26, 27.3)]
    g.wall(('Concrete', 'a9a598'), 0, W, b.base, 3.7, [(*h, .1, 2.75) for h in abajo], reveal=.3)
    for i, h in enumerate(abajo):
        g.shutter(*h, .1, 2.75, reveal=.3, color=('Metal', ('6a6f70', '4d5354', '7f8381')[i % 3]))
    g.wedge(('Metal', 'b9bcbc'), .8, 15, 3.3, 2.95, 0, 1.4, .05, b.mid)
    for h in b.quedan():
        # Party wall: slab lines, streaks and a few vents.
        W = h.width
        h.wall(crema, 0, W, b.base, H)
        if W < 6:
            continue
        for y in (3.7, 6.9):
            h.box(manchado, 0, W, y-.2, y, 0, .04, b.near)
        for i in range(round(W/5)+1):
            u = min(W-.3, i*W/round(W/5))
            h.box(('Concrete', 'cfcabb'), u, u+.3, b.base, H, 0, .05, b.mid)
        for i in range(round(W/5)):
            u = (i+.5)*W/round(W/5)
            h.quad(('Concrete', shade('cdc8b8', scene.rng.uniform(.92, 1))), u-1.6, u+scene.rng.uniform(0, 1.6), 7, H, .013, b.near)
    b.finish(1.25, coping=manchado, units=0)
    for h in (f, g):
        n = round(h.width/1.3)
        for i in range(n):
            u = h.width*i/n
            h.quad(('Concrete', shade('b7b3a6', scene.rng.uniform(.9, 1.08))), u, u+h.width/n, H+.25+scene.rng.uniform(0, .35), H+1.24, .014, b.near)
    valla(b, g.at(13.5, 0, -4)[:2], 146, 10.5, 11.8, 19.6, ('Metal', 'c3d8de'), ('Metal', '5d7688'), cols=5, back=('Metal', '98a0a1'))


def banco(ref='w384042716'):
    """Bank in a white drum under a broad blue band, with a hoarding on the rear roof."""
    name, blanco, azul = 'Banco del tambor', ('Concrete', 'dedfdc'), ('Metal', '2058a8')
    floor, techo = nivel(ref), ('Metal', '9c5748')
    c, R = (-2299.1, 818.6), 7.6
    circle = [(c[0]+R*cos(tau*i/36), c[1]+R*sin(tau*i/36)) for i in range(36)]
    mapped = Polygon(scene.data[ref]['points'])
    cola = max(polygons(mapped.difference(Polygon(circle).buffer(-.3))), key=lambda p: p.area)
    b = Cuerpo(ref, 'Nave '+name, [3.9, 3.7], blanco, anillo(cola.simplify(.3)), 0, floor, roof=techo)
    for i, f in enumerate(b.edges):
        b.front(i)
        W = f.width
        if W < 3 or Polygon(circle).contains(Point(f.at(W/2, 0, .4)[:2])):
            b.ciega(f)
            continue
        n = max(1, int(W//4))
        f.wall(blanco, 0, W, b.base, b.height)
        for k in range(n+1):
            u = min(W-.5, max(0, k*W/n-.25))
            f.box(('Concrete', 'cfd1cd'), u, u+.5, b.base, b.height-.1, 0, .32, b.mid)
        f.box(('Concrete', 'c6c7c3'), 0, W, b.height-.1, b.height+.25, 0, .35, b.mid)
    b.finish(.55, units=0)
    t = Cuerpo(ref, 'Tambor '+name, [7.9], blanco, circle, 0, floor, roof=techo)
    for i, f in enumerate(t.edges):
        t.front(i)
        W = f.width
        if i % 2:
            f.wall(blanco, 0, W, t.base, 7.9)
            f.quad(('Glass', '2a3338'), .06, W-.06, .6, 6.2, .02, t.mid)
            for y in (.6, 3.3, 6.1):
                f.box(('Metal', '9a9fa1'), .06, W-.06, y, y+.1, .02, .09, t.near)
            for u in (.06, W/2-.03, W-.12):
                f.box(('Metal', '9a9fa1'), u, u+.06, .6, 6.2, .02, .08, t.near)
        else:
            f.wall(('Concrete', 'd3cdc9'), 0, W, t.base, 7.9)
            f.box(('Concrete', 'd3cdc9'), 0, W, .3, 6.2, 0, .18, t.mid)
        if i % 6 == 0:
            f.box(('Concrete', 'b9bcba'), W*.25, W*.75, t.base, 6.3, .18, .62, t.mid)
    def aro(part, color, r0, r1, lo, hi, a0=0, a1=360, n=36):
        full = a1-a0 >= 360
        pts = [rumbo(a0+(a1-a0)*i/n) for i in range(n+(not full))]
        k = len(pts)
        at = lambda v, r, y: (c[0]+v[0]*r, c[1]+v[1]*r, floor+y)
        for i in range(k if full else k-1):
            p, q = pts[i], pts[(i+1) % k]
            part.face(color, at(p, r1, lo), at(q, r1, lo), at(q, r1, hi), at(p, r1, hi))
            part.face(color, at(p, r0, hi), at(p, r1, hi), at(q, r1, hi), at(q, r0, hi))
            part.face(color, at(p, r1, lo), at(p, r0, lo), at(q, r0, lo), at(q, r1, lo))
            part.face(color, at(q, r0, lo), at(p, r0, lo), at(p, r0, hi), at(q, r0, hi))
        if not full:
            for p, s in ((pts[0], 1), (pts[-1], -1)):
                quad = [at(p, r0, lo), at(p, r1, lo), at(p, r1, hi), at(p, r0, hi)]
                part.face(color, *quad[::s])
    aro(t.core, azul, R-.1, R+.5, 6.2, 7.95)
    aro(t.near, ('Metal', '2f72c9'), R+.4, R+.53, 6.1, 6.2)
    # Shallow metal cone with seams.
    for i in range(36):
        p, q = circle[i], circle[(i+1) % 36]
        t.core.face(techo, (*p, floor+7.92), (*q, floor+7.92), (*c, floor+9))
        t.near.tube(('Metal', '83483b'), [(*p, floor+7.95), (*c, floor+9.03)], .03, 3)
    t.near.post(techo, c, c, floor+8.9, floor+9.2, .5, .3, 10)
    # Street canopy and grille on the avenue side.
    aro(t.mid, azul, R, R+2.2, 3.15, 4.15, 55, 200, 16)
    aro(t.near, ('Concrete', 'cfd2d0'), R+1.7, R+1.95, -.5, .45, 60, 195, 16)
    for i in range(104):
        p = rumbo(60+135*i/103)
        t.near.bar(('Metal', 'c6cac9'), (c[0]+p[0]*(R+1.82), c[1]+p[1]*(R+1.82)), (p[1], -p[0]), .035, .03, floor+.45, floor+3.16)
    for y in (1.3, 2.7):
        aro(t.near, ('Metal', 'c6cac9'), R+1.79, R+1.85, y, y+.05, 60, 195, 16)
    for a in (57, 104, 151, 198):
        p = rumbo(a)
        q = c[0]+p[0]*(R+1.8), c[1]+p[1]*(R+1.8)
        t.mid.bar(azul, q, p, .5, .22, scene.walk_y(*q)-.2, floor+3.2)
    valla(b, (-2299.5, 805.6), 130, 11.5, 9.4, 13.8, ('Metal', 'abd6e8'), foot=7.6, cols=4, rows=2, strip=('Metal', '3f63ad'), depth=1.8)


# Viaduct side ----------------------------------------------------------------
def crema(ref='w1488716000'):
    """Cream four-storey block: open loggias to the viaduct, hoarding along the south-east roof."""
    name, pared, high = 'Apartamentos del viaducto', ('Concrete', 'd3ccba'), 2.95
    b = Cuerpo(ref, name, [high]*4, pared, roof=('Concrete', '8d8a81'))
    H = b.height
    f = b.cara(231)
    W = f.width
    sucio = ('Concrete', 'b9b2a1')
    logias = [(W-10.9, W-7.4), (W-7, W-5.9), (W-5.4, W-2.9), (W-2.5, W-.5)]
    ventanas = [(1.3, 2.7), (W-15.6, W-13.4)]
    abiertas = [(a, c, y+.95, y+2.35) for y in (2*high, 3*high) for a, c in logias]
    altas = [(a, c, y+.95, y+2.35) for y in (2*high, 3*high) for a, c in ventanas]
    bajos = [(W-15.2, W-11.6, high+1.1, high+2.1), (W-3, W-.7, high+1, high+2.1), (1.4, 2.6, high+1, high+2.2),
             (8.1, 10.7, .1, 2.4), (W-5, W-3.6, 1, 2.1)]
    f.wall(pared, 0, W, b.base, H, abiertas+altas+bajos, reveal=.25)
    for i, h in enumerate(abiertas):
        # Loggia: dark room with a pale back wall, bars on the end one.
        f.recess(pared, *h, -1.3, -.25, b.mid)
        f.quad(('Concrete', '57534a'), *h, -1.3)
        f.quad(HUECO, h[0]+.2, h[0]+(h[1]-h[0])*.45, h[2], h[3]-.25, -1.28, b.near)
        if i % 4 == 3 or i == 1:
            for k in range(1, 14):
                u = h[0]+(h[1]-h[0])*k/14
                f.quad(('Metal', '3c3f41'), u-.012, u+.012, h[2], h[3], -.1, b.near)
        f.box(sucio, h[0]-.05, h[1]+.05, h[2]-.08, h[2], -.02, .06, b.near)
    for h in altas:
        f.window(*h, reveal=.25, glass=('Glass', '55625f'), cols=3)
    for h in bajos:
        if h[2] < .5:
            f.shutter(*h, reveal=.25, color=('Metal', '747c78'))
        else:
            f.louvres(*h, reveal=.2, color=('Glass', '6a716e'))
    f.cooler(W-14.9, 2*high+.3)
    # Cream store under an orange sheet roof, leaning on the ground floor.
    bajo = scene.walk_y(*f.at(4.5, 0)[:2])-b.floor-.3
    f.box(('Concrete', 'bdb197'), 1.6, 7.7, bajo, 2.45, 0, 2.1, b.mid)
    f.wedge(('Metal', 'c0603c'), 1.4, 7.9, 2.95, 2.5, 0, 2.4, .05, b.mid)
    tienda = b.delante(f, 1.6, 7.7, 2.1)
    for u0, u1, y0, y1 in ((3.9, 5.2, 1, 1.9),):
        tienda.box(('Metal', '747c78'), u0, u1, y0, y1, 0, .03, b.near)
        for i in range(1, int((y1-y0)/.2)):
            tienda.quad(('Metal', '5c6461'), u0, u1, y0+i*.2, y0+i*.2+.03, .045, b.near)
    for i in range(1, 13):
        b.near.tube(('Metal', 'a04f31'), [f.at(1.4+i*.5, 2.97, .02), f.at(1.4+i*.5, 2.52, 2.4)], .025, 3)
    for u in (W-11.25, W-7.2):
        b.near.tube(('Metal', 'b5ae9e'), [f.at(u, b.base+.3, .05), f.at(u, H+.6, .05)], .035, 5)
    for y in (2*high, 3*high, H):
        f.box(sucio, 0, W, y-.05, y+.03, 0, .05, b.near)
    g = b.cara(129)
    W = g.width
    holes = [(u, u+1, i*high+1.05, i*high+2.1) for i in range(4) for u in (1.2, 4.9, 8.4, 12, 15.5, 19)]
    g.wall(pared, 0, W, b.base, H, holes, reveal=.2)
    for h in holes:
        g.louvres(*h, reveal=.2, color=('Glass', '5b6260'))
    rojo = ('Metal', 'b04436')
    g.box(rojo, 3.3, 3.75, .3, H-1.2, 0, .22, b.mid)
    g.box(rojo, .05, .35, .3, H-.6, 0, .18, b.mid)
    h = b.cara(10)
    W, n = h.width, 6
    holes = [((k+.5)*W/n-.8, (k+.5)*W/n+.8, i*high+1, i*high+2.3) for i in range(1, 4) for k in range(n)]
    h.wall(pared, 0, W, b.base, H, holes, reveal=.25)
    for x in holes:
        h.window(*x, reveal=.25, cols=2)
    # Rain streaks under the parapet.
    for k in (f, g, h):
        for _ in range(int(k.width*1.3)):
            u, y = scene.rng.uniform(.1, k.width-1), scene.rng.uniform(.35, 1.5)
            k.quad(('Concrete', shade('d3ccba', scene.rng.uniform(.82, .95))), u, u+scene.rng.uniform(.12, .8), H+.95-y, H+.94, .012+.002*(_ % 9), b.near)
    b.finish(1, coping=sucio, units=0)
    valla(b, g.at(g.width*.52, 0, -1.3)[:2], 129, 15.5, H+1.5, H+7.2, ('Metal', 'bcc0bb'), cols=10, back=('Metal', '45494b'))
    antena(b, f.at(7, 0, -2)[:2], H, .6, 150)


def galpon(ref='w1488716004'):
    """Long red sheet roof on steel posts, block wall beside the viaduct and a small store."""
    name, rojo, oxido = 'Galpón rojo', ('Metal', 'c05440'), ('Metal', '7b3c33')
    floor = nivel(ref)
    planta = Polygon(scene.data[ref]['points'])
    core = scene.part('Edificios', f'{name} · {ref}')
    mid = scene.part('Edificios', f'Mid Estructura {name} · {ref}')
    near = scene.part('Detalle de fachadas', f'Near Detalle {name} · {ref}')
    scene.counts['edificios'] += 1
    p, q = (-2349.4, 735.6), (-2313.2, 783.1)
    a, L = axis(p, q), dist(p, q)
    n = -a[1], a[0]
    # The sheet falls from the market side to the viaduct.
    def techo(x, z, extra=0):
        return floor+5.1-.075*((x-p[0])*n[0]+(z-p[1])*n[1])+extra
    wide = planta.buffer(.45, join_style='mitre', mitre_limit=2)
    ring = anillo(wide)
    core.solid(rojo, [(*v, techo(*v)) for v in ring], [(*v, techo(*v, .09)) for v in ring])
    def corte(shape, o):
        cut = shape.intersection(LineString([shift(o, n, -3), shift(o, n, 16)]))
        if cut.is_empty or cut.geom_type != 'LineString' or cut.length < .4:
            return None
        return sorted((cut.coords[0], cut.coords[-1]), key=lambda v: (v[0]-p[0])*n[0]+(v[1]-p[1])*n[1])
    for i in range(int(L/.6)+1):
        cut = corte(wide.buffer(-.03), shift(p, a, i*.6))
        if cut:
            near.tube(('Metal', shade('c05440', scene.rng.uniform(.8, .95))), [(*v, techo(*v, .1)) for v in cut], .05, 4)
    marcos = [m for m in (corte(planta.buffer(-.35), shift(p, a, .5+i*(L-1)/11)) for i in range(12)) if m]
    for s, t in marcos:
        for v in (s, t):
            mid.bar(oxido, v, a, .14, .14, scene.walk_y(*v)-.2, techo(*v))
        mid.tube(oxido, [(*s, techo(*s, -.16)), (*t, techo(*t, -.16))], .09, 4)
        near.tube(oxido, [(*t, techo(*t, -1.1)), (*[i+(j-i)*.2 for i, j in zip(t, s)], techo(*t, -.2))], .04, 4)
        near.tube(oxido, [(*s, techo(*s, -1.1)), (*[i+(j-i)*.2 for i, j in zip(s, t)], techo(*s, -.3))], .04, 4)
    for i in range(1, 5):
        line = [tuple(x+(y-x)*i/5 for x, y in zip(s, t)) for s, t in marcos]
        for v, w in zip(line, line[1:]):
            near.tube(oxido, [(*v, techo(*v, -.07)), (*w, techo(*w, -.07))], .045, 4)
    # Block wall and a sheet door at the northern end, open bays beyond.
    muro = ('Concrete', '747571')
    b = mirar(mid, near, (-2339.9, 759.5), (-2354.1, 739.8), 235, floor)
    W = b.width
    b.box(muro, 1.4, 9.2, -.9, 2.5, -.32, -.14, mid, True)
    for i in range(1, 12):
        b.quad(('Concrete', '62635f'), 1.4, 9.2, -.5+i*.25, -.48+i*.25, -.128, near)
    for i in range(3):
        u = 1.4+i*3.78
        b.box(('Concrete', '83847f'), u, u+.25, -.9, 2.65, -.36, -.08, mid, True)
    b.box(('Metal', '8d9290'), .1, 1.35, -.6, 2.3, -.26, -.2, mid, True)
    for i in range(1, 8):
        b.quad(('Metal', '757a78'), .1+i*.155, .13+i*.155, -.6, 2.3, -.188, near)
    c = mirar(mid, near, (-2354.1, 739.8), (-2349.4, 735.6), 318, floor)
    for u0, u1, y0, y1 in ((.1, 2.9, -.9, 2.3), (3.1, c.width-.1, -.9, 2.3), (.1, c.width-.1, 2.45, 3.4)):
        c.box(('Metal', '8d9290'), u0, u1, y0, y1, -.3, -.24, mid, True)
        for i in range(1, int((u1-u0)/.16)):
            c.quad(('Metal', '757a78'), u0+i*.16, u0+i*.16+.03, y0, y1, -.228, near)
    for u in (0, 2.95, c.width-.1):
        c.box(oxido, u, u+.1, -.9, 3.5, -.36, -.22, mid, True)
    # Red bar gate at the southern mouth.
    g = mirar(mid, near, (-2321.6, 788.9), (-2343.2, 761.6), 235, floor)
    for u0, u1 in ((17, g.width-2.5),):
        for y in (.2, 1.1, 1.95):
            g.box(oxido, u0, u1, y, y+.06, -.3, -.24, mid, True)
        k = round((u1-u0)/.16)
        for i in range(k+1):
            u = u0+(u1-u0)*i/k
            g.quad(oxido, u-.012, u+.012, .2, 2, -.22, near)


def caseta(ref='w1285239585'):
    """White service kiosk with a blue plinth and a thin overhanging slab."""
    name, blanco, azul = 'Caseta blanca', ('Concrete', 'e1e2dc'), ('Concrete', '2f67a5')
    b = Cuerpo(ref, name, [2.85], blanco, roof=('Concrete', 'd5d6d0'))
    for i, f in enumerate(b.edges):
        b.front(i)
        W = f.width
        # Only the long south-west side is seen, with two grilled windows.
        holes = [(1.1, 2.7, 1.1, 2.1), (W-2.7, W-1.1, 1.1, 2.1)] if f.n[0] < -.5 and W > 7 else []
        f.wall(blanco, 0, W, b.base, 2.85, holes, reveal=.15)
        for h in holes:
            f.window(*h, reveal=.15, cols=2, sill=blanco)
            for k in range(1, 9):
                u = h[0]+(h[1]-h[0])*k/9
                f.quad(('Metal', 'd0d3d1'), u-.012, u+.012, h[2], h[3], -.02, b.near)
        f.box(azul, 0, W, b.base, .92, 0, .03, b.mid)
    b.finish(0, units=0)
    b.slab(('Concrete', 'dcddd7'), 3.02, .65, .16)


if __name__ == '__main__':
    for build in (palacio, servicio, anexo, bloque, pabellon, gandhi, almacen, banco, crema, galpon, caseta):
        build()
    scene.counts['edificios'] = 11
    scene.build('Eleven composed buildings around Plaza 5 de Mayo', limit=150000, far_limit=5800)
