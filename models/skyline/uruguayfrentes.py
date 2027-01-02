# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Frentes de Calle Uruguay entre las calles 47 y 49 Este.

Outlines are mapped in OpenStreetMap. Storeys, bays, openings, depths, heights
and daylight colours are read by eye from open Mapillary captures of 2024 and
2026, so every dimension above the ground is estimated. Signs are blank panels
and murals are plain colour fields.

Three mapped houses no longer stand in the 2024 captures. Their plots carry
what the photos show: a gravel car park (w383669576), the open plaza
(w383665949) and the painted party wall at its south end (w383669577).
"""
from math import atan2, cos, dist, hypot, pi, sin, tau
from pathlib import Path
import sys

from shapely import Polygon, box as rect
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, shift
from street_fronts import Building, Front, shade

scene = Scene(__file__, 655)
# Outward direction of the four street sides. The grid is turned 12 degrees.
LADOS = dict(N=(-.215, -.977), S=(.215, .977), E=(.977, -.215), W=(-.977, .215))
BLANCO, NEGRO = ('Concrete', 'eceeeb'), ('Metal', '2b2c2e')
VIDRIO, HUECO = ('Glass', '33444a'), ('Glass', '1d2325')
HOJA = ('44692d', '365a28', '567c36')


class Cuerpo(Building):
    """Building on part of a mapped outline, y metres above the shared floor."""
    def __init__(self, ref, name, levels, wall, points=None, y=0, floor=None, lift=0,
                 roof=('Concrete', '9a978f'), soffit=None):
        mapped = scene.data[ref]
        if points is not None:
            scene.data[ref] = dict(mapped, points=points)
        super().__init__(scene, ref, name, levels, wall, roof, lift=lift)
        scene.data[ref] = mapped
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        move = (self.floor if floor is None else floor)+y-self.floor
        self.floor += move
        self.base = self.base-move if not y else 0
        for edge in self.edges:
            edge.floor = self.floor
        if y:
            self._under(soffit or wall, self.shape, self.floor, self.core)

    def lados(self, side):
        """Edge numbers on one street side, longest first."""
        n = LADOS[side]
        found = [i for i, f in enumerate(self.edges) if f.n[0]*n[0]+f.n[1]*n[1] > .8]
        return sorted(found, key=lambda i: -self.edges[i].width)

    def lado(self, side, width=None):
        """Front on a street side, the longest or the one nearest a width."""
        found = self.lados(side)
        return self.front(found[0] if width is None else min(found, key=lambda i: abs(self.edges[i].width-width)))

    def cerrar(self):
        """Plain remaining walls, without a roof."""
        for i in range(len(self.edges)):
            if i not in self.done:
                self.plain(i, False)


def nivel(ref, lift=0):
    """Shared floor of a mapped outline."""
    heights = [scene.walk_y(*p) for p in scene.data[ref]['points']]
    return (min(heights)+max(heights))/2+lift, min(heights)-.5


def borde(ref, side, floor, part=None, near=None):
    """Front on a mapped edge, for plots that carry several volumes."""
    n, ring = LADOS[side], list(orient(Polygon(scene.data[ref]['points']), 1).exterior.coords)
    fronts = [Front(part, near, p, q, floor) for p, q in zip(ring, ring[1:])]
    return max((f for f in fronts if f.n[0]*n[0]+f.n[1]*n[1] > .8), key=lambda f: f.width)


def zona(f, *points):
    """Plan points from (u, d) pairs on a front."""
    return [f.at(u, 0, d)[:2] for u, d in points]


def prisma(part, color, points, lo, hi):
    ring = list(orient(Polygon(points).simplify(.002), 1).exterior.coords)[:-1]
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def curvo(u0, u1, depth, r, n=4):
    """Balcony outline with rounded outer corners, as (u, d) pairs."""
    arc = [(sin(pi/2*i/n), cos(pi/2*i/n)) for i in range(n+1)]
    return ([(u0, 0)]+[(u0+r-r*c, depth-r+r*s) for s, c in arc] +
            [(u1-r+r*s, depth-r+r*c) for s, c in arc]+[(u1, 0)])


def antepecho(part, f, color, outline, y0, y1, thick=.12, slab=.18):
    """Solid parapet that follows a balcony outline, with its floor."""
    shape = Polygon(outline)
    u0, _, u1, depth = shape.bounds
    hollow = shape.buffer(-thick, join_style='mitre').union(rect(u0+thick, -1, u1-thick, min(.3, depth/2)))
    wall = max(getattr(shape.difference(hollow), 'geoms', [shape.difference(hollow)]), key=lambda g: g.area)
    prisma(part, color, zona(f, *list(wall.exterior.coords)[:-1]), f.floor+y0+slab, f.floor+y1)
    prisma(part, color, zona(f, *outline), f.floor+y0, f.floor+y0+slab)


def raya(part, f, color, outline, y, high=.07):
    """Painted line around a balcony."""
    grown = [(u, d+.012) for u, d in outline[1:-1]]
    for (a, b), (c, d) in zip(grown, grown[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(c, y, d), f.at(a, y, b), f.at(a, y+high, b), f.at(c, y+high, d))


def tirante(part, color, f, a, b, d, r=.035):
    """Slender member between two (u, y) points of a front."""
    part.tube(color, [f.at(*a, d), f.at(*b, d)], r, 4)


def aspas(part, color, f, u0, u1, y0, y1, d, r=.035, marco=True):
    """Crossed rails in one bay."""
    tirante(part, color, f, (u0, y0), (u1, y1), d, r)
    tirante(part, color, f, (u0, y1), (u1, y0), d+r*2, r)
    if marco:
        for y in (y0, y1):
            f.box(color, u0, u1, y-r, y+r, d-r, d+r, part, True)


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


def toldo(b, color, inner, outer, y0, y1, fleco=.25, paso=.36):
    """Canvas awning over plan points, left to right from the street."""
    lo, hi = b.floor+y1, b.floor+y0
    under = (color[0], shade(color[1], .72))
    for i in range(len(inner)-1):
        a, c, p, q = inner[i], inner[i+1], outer[i], outer[i+1]
        b.mid.face(color, (*q, lo), (*p, lo), (*a, hi), (*c, hi))
        b.mid.face(under, (*p, lo-.02), (*q, lo-.02), (*c, hi-.02), (*a, hi-.02))
        if fleco:
            d, v = dist(p, q), axis(p, q)
            n = max(1, round(d/paso))
            for k in range(n):
                x, z = [shift(p, v, d*t/n) for t in (k, k+1)]
                m = shift(p, v, d*(k+.5)/n)
                b.near.face(color, (*z, lo-fleco*.55), (*m, lo-fleco), (*x, lo-fleco*.55), (*x, lo), (*z, lo))


def ramas(part, x, z, y, rx, ry, n, tones=HOJA, size=(.7, 1.3)):
    """Loose foliage cards in an ellipsoid."""
    for _ in range(n):
        a, v, r = scene.rng.uniform(0, tau), scene.rng.uniform(-.8, 1), scene.rng.uniform(.45, 1)
        c = x+cos(a)*rx*r*(1-v*v*.5), z+sin(a)*rx*r*(1-v*v*.5), y+v*ry*r
        hoja(part, c, scene.rng.uniform(0, pi), scene.rng.uniform(-.7, .7), scene.rng.uniform(*size), tones)


def hoja(part, c, yaw, lean, s, tones):
    a, k = (cos(yaw)*s/2, sin(yaw)*s/2), s/2
    up = (-sin(yaw)*sin(lean)*k, cos(yaw)*sin(lean)*k, cos(lean)*k)
    part.face(('Foliage', scene.rng.choice(tones), 'leaf'),
              *[(c[0]+i*a[0]+j*up[0], c[1]+i*a[1]+j*up[1], c[2]+j*up[2]) for i, j in
                ((1, -1), (-1, -1), (-1, 1), (1, 1))], uv=[(s, 0), (0, 0), (0, s), (s, s)])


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


def motas(b, f, u0, u1, y0, y1, d, n, color=('Concrete', '7f8284')):
    """Pale flecks of a pebbled or perforated fascia."""
    for _ in range(n):
        u, y, s = scene.rng.uniform(u0+.06, u1-.1), scene.rng.uniform(y0+.06, y1-.1), scene.rng.uniform(.03, .09)
        f.quad(color, u, u+s, y, y+s, d+.013, b.near)


def piedra(b, f, u0, u1, y0, y1, d0, d1, color, n=0, back=True):
    """Rubble wall with a few stones of other tones standing out."""
    f.box(color, u0, u1, y0, y1, d0, d1, b.mid, back)
    for _ in range(n or round((u1-u0)*(y1-y0)*5)):
        u = scene.rng.uniform(u0+.05, u1-.5)
        y = scene.rng.uniform(min(y1-.32, max(y0, scene.walk_y(*f.at(u, 0, d1)[:2])-f.floor)), y1-.3)
        w, h = scene.rng.uniform(.18, .42), scene.rng.uniform(.13, .26)
        tint = (color[0], shade(color[1], scene.rng.choice((.72, .85, 1.16, 1.28))))
        f.shape(tint, [(u+w, y+h*.2), (u+w*.45, y), (u, y+h*.35), (u+w*.2, y+h), (u+w*.85, y+h*.9)], d1+.013, b.near)


def poste(b, x, z, y0, y1, r, color, sides=10, part=None):
    (part or b.mid).post(color, (x, z), (x, z), b.floor+y0, b.floor+y1, r, r, sides)


def disco(part, color, f, u, y, d, r, thick=.12, sides=18):
    """Round blank sign."""
    part.tube(color, [f.at(u, y, d), f.at(u, y, d+thick)], r, sides)


def galeria(ref='w1220433194'):
    """Five white storeys with lilac curved balconies, awning and open corner."""
    banda, marco = ('Concrete', 'b2b7cb'), ('Metal', '35373a')
    linea, toldo_gris, oscuro = ('Concrete', '6e7590'), ('Concrete', '5b5e63'), ('Glass', '2c363b')
    low, h = 3.9, 3.3
    alto = Cuerpo(ref, 'Galería de balcones', [h]*4, BLANCO, y=low)
    s = alto.lado('S')
    W, D = s.width, alto.edges[alto.lados('E')[0]].width
    bajo = Cuerpo(ref, 'Galería planta baja', [low], BLANCO, floor=alto.floor-low, points=zona(
        s, (0, 0), (24.4, 0), (24.4, -8), (W, -8), (W, -D), (0, -D)))
    # Ground floor behind the forecourt.
    f = bajo.lado('S')
    doors = [(1.2, 4.4, .1, 3.0), (5.6, 7.4, .1, 3.0)]
    panes = [(9.2, 12, .5, 3.0), (12.9, 14.2, .5, 3.0), (20.4, 23.6, .1, 3.1)]
    f.wall(BLANCO, 0, f.width, bajo.base, low, doors+panes+[(15.4, 18.6, .45, 3.2)], reveal=.25)
    for hole in doors:
        f.shutter(*hole, reveal=.25, color=('Metal', '303234'))
    for hole in panes:
        f.window(*hole, reveal=.25, glass=HUECO, frame=marco, cols=3, rows=3 if hole[0] > 20 else 1)
    f.quad(HUECO, 15.4, 18.6, .45, 3.2, -.25)
    f.box(marco, 16.9, 17.0, .45, 3.2, -.25, -.18, bajo.near)
    gris = ('Concrete', '7b7d82')
    for u0, u1, y0, y1 in ((14.9, 15.4, 0, 3.6), (18.6, 19.1, 0, 3.6), (15.4, 18.6, 3.2, 3.6)):
        f.box(gris, u0, u1, y0, y1, 0, .14, bajo.mid)
    for k in range(3):
        f.box(('Concrete', '8d8d8c'), 15.1, 18.9, k*.15, k*.15+.15, 0, 1.6-k*.45, bajo.mid)
    f.box(BLANCO, 9, 12.2, 0, .5, 0, .7, bajo.mid)
    ramas(bajo.near, *f.at(10.6, 0, .35)[:2], bajo.floor+.9, 1.3, .5, 22, size=(.35, .7))
    f.box(('Concrete', 'dba62c'), 19.3, 24.3, 0, .12, .02, .16, bajo.near)
    # Open corner bay used as parking.
    back, side = bajo.lado('S', 6), bajo.lado('E', 8)
    back.wall(BLANCO, 0, back.width, 0, low, [(.6, 2.8, .1, 2.9)], reveal=.2)
    back.quad(HUECO, .6, 2.8, .1, 2.9, -.2)
    side.wall(BLANCO, 0, side.width, 0, low, [(1.2, 3.6, .1, 3.0)], reveal=.2)
    side.quad(HUECO, 1.2, 3.6, .1, 3.0, -.2)
    prisma(bajo.core, ('Concrete', 'cbc9c2'), zona(s, (24.4, 0), (W, 0), (W, -8), (24.4, -8)), bajo.floor+bajo.base, bajo.floor)
    for u, d in ((24.9, -.4), (W-.4, -.4), (W-.4, -7.4), (W-.4, -3.9)):
        poste(bajo, *s.at(u, 0, d)[:2], 0, low, .24, BLANCO, 12)
    bajo.cerrar()
    # Street front. West bay, small balconies, long balconies, corner bay.
    holes, blue = [], []
    for k in range(4):
        y = k*h
        if k:
            blue += [(.9, 3.5, y+.1, y+2.5), (4.1, 6.6, y+.1, y+2.5), (7.2, 9.9, y+.1, y+2.5)]
        else:
            holes += [(1.3, 2.6, 1, 2.35), (3.1, 4.4, 1, 2.35), (4.9, 6.2, 1, 2.35), (7.3, 9.7, .8, 2.75)]
        holes += [(12.1, 13.5, y+.1, y+2.4), (15.9, 20.7, y+.1, y+2.6), (23.2, 23.75, y+.2, y+2.75), (24.9, 29.5, y+.5, y+2.75)]
    s.wall(BLANCO, 0, W, 0, h*4, holes+blue, reveal=.2)
    for hole in holes:
        s.window(*hole, reveal=.2, glass=oscuro, frame=marco, cols=max(1, round((hole[1]-hole[0])/1.3)))
    for hole in blue:
        s.window(*hole, reveal=.2, glass=('Glass', '557388'), frame=marco, cols=2)
    s.box(banda, 0, 10.9, -.3, .7, 0, .55, alto.mid)
    for u in (2.8, 4.6):
        s.quad(marco, u, u+.28, .2, .48, .563, alto.near)
    s.cooler(9.95, .72, .05)
    for k in range(1, 4):
        y = k*h
        line = [(.2, 0), (.2, 1.25), (10.6, 1.25), (10.6, 0)]
        antepecho(alto.mid, s, banda, line, y-.3, y+.72)
        raya(alto.near, s, linea, line, y+.25)
    for u0, u1 in ((0, .2), (10.6, 10.95)):
        s.box(BLANCO, u0, u1, h-.45, h*4, 0, 1.4, alto.core, True)
    s.box(BLANCO, 0, 10.95, h*4, h*4+1, 0, 1.4, alto.core, True)
    s.box(BLANCO, .2, 10.6, h-.45, h-.3, 0, 1.25, alto.mid)
    s.box(BLANCO, 14.3, 14.85, 0, h*4, 0, .3, alto.mid)
    for k in range(4):
        y = k*h
        for u0, u1, depth, r in ((11.6, 14.1, 1.0, .95), (15.0, 22.5, 1.55, 1.3)):
            line = curvo(u0, u1, depth, r)
            antepecho(alto.mid, s, banda, line, y-.3, y+.62)
            raya(alto.near, s, linea, line, y+.2)
        s.railing(marco, 19.8, 21.3, y+.6, .45, 1.45, .3)
        s.railing(marco, 24.9, 29.5, y+.5, .55, -.1, .9)
        for i in range(3):
            s.box(marco, 24.9, 29.5, y+.65+i*.11, y+.68+i*.11, -.09, -.06, alto.near)
        for u, m in ((16.4, 14), (18.6, 18), (20.4, 8), (12.8, 8)):
            ramas(alto.near, *s.at(u, 0, .8)[:2], alto.floor+y+.8+.1*(k % 2), .75, .45, m, size=(.35, .7))
    # Uruguay side.
    e = alto.lado('E')
    holes = [q for k in range(4) for q in (
        (1.0, 4.0, k*h+1, k*h+2.7), (5.6, 9.6, k*h+(.2 if k else .9), k*h+2.55), (12, 15.4, k*h+1, k*h+2.7))]
    e.wall(BLANCO, 0, e.width, 0, h*4, holes, reveal=.2)
    for hole in holes:
        e.window(*hole, reveal=.2, glass=oscuro, frame=marco, cols=3)
    for k in range(1, 4):
        line = curvo(4.7, 11.2, 1.25, 1.1)
        antepecho(alto.mid, e, banda, line, k*h-.3, k*h+.3)
        raya(alto.near, e, linea, line, k*h)
        e.railing(marco, 5.2, 10.7, k*h+.3, .7, 1.12, .9)
        for i in range(2):
            e.box(marco, 5.2, 10.7, k*h+.55+i*.2, k*h+.58+i*.2, 1.13, 1.16, alto.near)
    ramas(alto.near, *e.at(7, 0, .7)[:2], alto.floor+h+1.0, 1.3, .9, 34, size=(.45, .9))
    # Scalloped awning along the front and round the corner.
    inner = zona(s, (11.8, .06), (W+.06, .06))+zona(e, (4.2, .06))
    outer = zona(s, (11.2, 1.75), (W+1.75, 1.75))+zona(e, (4.4, 1.75))
    toldo(bajo, toldo_gris, inner, outer, low-.15, low-.75)
    for p, q, r, t in zip(inner, inner[1:], outer, outer[1:]):
        k = max(1, round(dist(p, q)/1.5))
        for i in range(k+1):
            a, c = [tuple(x+(y-x)*i/k for x, y in zip(*e)) for e in ((p, q), (r, t))]
            fin = tuple(x+(y-x)*.8 for x, y in zip(a, c))
            arriba, abajo = bajo.floor+low-.15-.6*.8-.05, bajo.floor+low-1.25
            bajo.near.tube(('Metal', '34373a'), [(*a, abajo), (*fin, arriba)], .022, 4)
            bajo.near.tube(('Metal', '34373a'), [(*a, bajo.floor+low-.25), (*fin, arriba)], .022, 4)
    for u in (20, 24, 28):
        tirante(bajo.near, marco, f if u < 24 else s, *(((u, 2.7), (u, 2.95)) if u < 24 else ((u, -1.2), (u, -.95))), .8, .03)
    alto.finish(parapet=1.0, units=3)
    for u, d in ((11.5, -.5), (W-.5, -.5), (W-.5, -5), (W-.5, -D+.5), (20, -.5), (.6, -.6)):
        poste(alto, *s.at(u, 0, d)[:2], h*4, h*4+2, .17, BLANCO, 6, alto.near)


def despacho(ref='w383669581'):
    """Glass curtain wall over a recessed corner, blind white west half."""
    blanco, sombra = ('Concrete', 'f0f2f1'), ('Concrete', 'dadddd')
    alu, claro, azul = ('Metal', 'dfe5e6'), ('Glass', '8fa9ae'), ('Glass', '35566f')
    lo, h = 8.5, 4.0
    alto = Cuerpo(ref, 'Despacho acristalado', [h]*4, blanco, y=lo, soffit=('Concrete', '5b6064'))
    s, e = alto.lado('S'), alto.lado('E')
    W, D = s.width, e.width
    bajo = Cuerpo(ref, 'Despacho planta baja', [lo], blanco, floor=alto.floor-lo, points=zona(
        s, (0, 0), (8, 0), (8, -1.7), (W-1.7, -1.7), (W-1.7, -D), (0, -D)))
    # Curtain wall. Floors in the silhouette, fins and blinds nearby.
    def cortina(f, u0, u1, seed):
        bays = round((u1-u0)/1.44)
        w = (u1-u0)/bays
        for k in range(4):
            y = k*h
            f.quad(claro, u0, u1, y+.4, y+3.95, -.3)
            for i in range(bays):
                a = u0+i*w
                tint = ('c3d3d6', 'a9c0c5', '8fabb2', '769aa4')[(i*7+k*5+seed) % 4]
                f.quad(('Glass', tint), a+.03, a+w-.03, y+1.35, y+3.9, -.28, alto.near)
                dark = (i*3+k*2+seed) % 5 < 2
                f.quad(('Glass', '33505a' if dark else '7d9ba3'), a+.03, a+w-.03, y+.45, y+1.28, -.28, alto.near)
            f.box(alu, u0, u1, y+1.27, y+1.36, -.28, -.2, alto.near)
            f.box(('Metal', '5f6d72'), u0, u1, y+.2, y+.4, -.01, .05, alto.mid)
            f.box(alu, u0, u1, y+.02, y+.1, .16, .24, alto.near, True)
            for v in (1.3, 2.65):
                f.box(alu, u0, u1, y+v, y+v+.05, .14, .24, alto.near, True)
        for i in range(bays+1):
            u = min(u1-.03, u0+i*w)
            f.box(alu, u, u+.03, .05, h*4, -.28, .2, alto.near, True)
            if i < bays:
                f.quad(('Metal', 'eef3f3'), u+w/2, u+w/2+.025, .4, h*4, .05, alto.near)
    e.wall(blanco, 0, D, 0, h*4, [(.15, D-.15, k*h+.4, k*h+3.95) for k in range(4)], reveal=.3)
    cortina(e, .15, D-.15, 1)
    blue = (4.2, 7.0, 0, h*4-.35)
    panes = [(8.3, 11.4, k*h+.8, k*h+3.4) for k in range(4)]
    s.wall(blanco, 0, W, 0, h*4, [blue]+panes+[(16, W-.15, k*h+.4, k*h+3.95) for k in range(4)], reveal=.3)
    cortina(s, 16, W-.15, 2)
    s.window(*blue, reveal=.3, glass=azul, frame=('Metal', '4b5c68'), cols=2, rows=8)
    for hole in panes:
        s.window(*hole, reveal=.3, glass=('Glass', 'aebfc2'), frame=('Metal', '5c666a'), cols=3)
    s.box(blanco, 7.0, 8.0, 0, h*4, 0, .18, alto.mid)
    # West and north party walls.
    w = alto.lado('W')
    holes = [(4, 8.5, 12.7, 14.6), (9, 13.5, 12.7, 14.6)]
    w.wall(sombra, 0, w.width, 0, h*4, holes)
    for hole in holes:
        w.window(*hole, cols=4)
    n = alto.lado('N')
    n.wall(sombra, 0, n.width, 0, h*4)
    for y in (4, 8, 12):
        n.quad(('Concrete', 'c9cccc'), 0, n.width, y, y+.04, .012, alto.near)
    # Ground floor.
    f = bajo.lado('S', 8)
    f.wall(blanco, 0, f.width, bajo.base, lo, [(.3, 3.9, .2, 3.1), (4.2, 7, .3, lo)], reveal=.3)
    f.shopfront(.3, 3.9, .2, 3.1, reveal=.3, bays=4, glass=('Glass', 'aebccd'))
    f.window(4.2, 7, .3, lo, reveal=.3, glass=azul, frame=('Metal', '4b5c68'), cols=2, rows=4)
    g = bajo.lado('S', 9.4)
    g.wall(blanco, 0, g.width, bajo.base, lo, [(1, g.width-.3, .5, 7.9)], reveal=.2)
    g.window(1, g.width-.3, .5, 7.9, reveal=.2, glass=('Glass', '5f7c84'), frame=alu, cols=6, rows=3, bar=.07)
    g = bajo.lado('E')
    holes = [(.3, 7.4, .5, 7.9), (9, 20, .6, 3.6), (9, 20, 4.4, 7.9), (21, 32, 4.4, 7.9), (27, 31, .3, 3.3)]
    g.wall(blanco, 0, g.width, bajo.base, lo, holes, reveal=.2)
    g.window(*holes[0], reveal=.2, glass=('Glass', '5f7c84'), frame=alu, cols=5, rows=3, bar=.07)
    g.shopfront(*holes[1], reveal=.2, bays=7, glass=('Glass', 'b9c3da'), plinth=('Concrete', 'd6d8dc'))
    for hole in holes[2:4]:
        g.window(*hole, reveal=.2, glass=('Glass', '7f9aa0'), frame=alu, cols=7)
    g.quad(HUECO, *holes[4], -.2)
    acero = ('Metal', 'a8c4dc')
    g.box(acero, 21.5, 32.5, 3.75, 3.95, .1, 2.9, bajo.mid, True)
    for u in (21.9, 25.4, 28.9, 32.1):
        g.box(acero, u-.08, u+.08, 0, 3.75, 2.6, 2.76, bajo.mid, True)
    for grow, top in ((1.75, .15), (1.15, .3), (.55, .45)):
        prisma(bajo.mid, ('Concrete', 'a5a49e'), zona(s, (8.6, -1.7), (8.6, grow), (W+grow, grow), (W+grow, -14),
               (W-1.7, -14), (W-1.7, -1.7)), bajo.floor+bajo.base, bajo.floor+top)
    bajo.cerrar()
    alto.finish(parapet=.9, units=2)
    # Set-back roof storeys on the north-west and the planted terrace.
    top = lo+h*4
    attic = Cuerpo(ref, 'Despacho ático', [6.2], sombra, y=top, floor=bajo.floor,
                   points=zona(s, (.02, -D+.02), (10, -D+.02), (10, -D+17), (.02, -D+17)))
    f = attic.lado('E')
    f.wall(sombra, 0, f.width, 0, 6.2, [(1, 11, .3, 2.9)])
    f.window(1, 11, .3, 2.9, cols=7)
    attic.finish(parapet=.4, windows=False, units=1)
    caja = Cuerpo(ref, 'Despacho caja de escalera', [2.6], blanco, y=top+6.2, floor=bajo.floor,
                  points=zona(s, (.04, -D+.04), (6, -D+.04), (6, -D+8), (.04, -D+8)))
    caja.finish(parapet=0, windows=False, units=0)
    for u in (2, 4):
        poste(caja, *s.at(u, 0, -D+3)[:2], 2.6, 4, .7, ('Metal', '2a2b2c'), 10)
    prisma(alto.core, blanco, zona(s, (.02, -.02), (7, -.02), (7, -5), (.02, -5)), alto.floor+h*4, alto.floor+h*4+1.9)
    for i in range(7):
        x, z = s.at(W-2.1-scene.rng.uniform(0, .8), 0, -4-i*3.4)[:2]
        tall = scene.rng.uniform(1.8, 3.2)
        alto.near.post(('Foliage', '6a5a45'), (x, z), (x, z), alto.floor+h*4, alto.floor+h*4+tall, .09, .05, 5)
        ramas(alto.near, x, z, alto.floor+h*4+tall+.5, 1.5, 1.1, 20, ('4c7434', '3c6230', '5c8540'), (1.0, 1.7))


def estacionamiento(ref='w383662612'):
    """White parking deck beside the office. Mapped as a car park, not a building."""
    blanco, gris, techo = ('Concrete', 'f1f2f0'), ('Concrete', 'd3d3cf'), ('Concrete', '8d8b85')
    o = scene.data[ref]['points']
    a, b, c, d = o[1], o[2], o[3], o[5]
    k = axis(d, a)
    deck = Cuerpo(ref, 'Estacionamiento por niveles', [13.4], gris, points=[a, b, shift(c, k, .06), shift(d, k, .06)])
    f = deck.lado('S')
    W, wing = f.width, 14.2
    rows = [(y, y+1.75) for y in (4.3, 7.4, 10.5)]
    bays = [(.35, wing-1.6, y0, y1) for y0, y1 in rows]
    f.wall(blanco, 0, wing, 3.3, deck.height, bays, reveal=5, jamb=techo)
    f.wall(blanco, wing, W, 3.3, deck.height+1.5)
    for u0, u1, y0, y1 in bays:
        f.quad(('Concrete', '3c3d3c'), u0, u1, y0, y1, -5)
        f.quad(blanco, wing-1.5, wing-.3, y0, y1, .013, deck.near)
        for u in (4.4, 8.6):
            f.box(techo, u, u+.4, y0, y1, -1.6, -1.2, deck.mid)
    f.box(blanco, wing, W, deck.height, deck.height+1.5, -4.5, 0, deck.core, True)
    f.wall(blanco, 0, W, deck.base, 3.3, [(.8, 5.6, 0, 2.9), (6.4, 13.6, 0, 2.9), (wing+.6, W-.6, .2, 2.9)], reveal=2.5, jamb=techo)
    for u0, u1 in ((.8, 5.6), (6.4, 13.6)):
        f.quad(HUECO, u0, u1, 0, 2.9, -2.5)
    f.shopfront(wing+.6, W-.6, .2, 2.9, reveal=.3, bays=4, glass=('Glass', 'b4bfd4'))
    w = deck.lado('W')
    w.wall(gris, 0, w.width, deck.base, deck.height)
    deck.finish(parapet=.25, windows=False, units=0)


def asador(ref='w383662613'):
    """White steak house with red tile roofs, canopy terrace and stone base."""
    muro, teja = ('Concrete', 'f0eee6'), ('Concrete', '954a3a')
    reja, lona, roca = ('Metal', '26272a'), ('Concrete', '4f3b35'), ('Concrete', '7d6a59')
    terraza = scene.part('Edificios', f'Mid Terraza de la parrilla · {ref}')
    fino = scene.part('Edificios', f'Near Terraza de la parrilla · {ref}')
    floor, ground = nivel(ref)
    s = borde(ref, 'S', floor, terraza, fino)
    W, D = s.width, borde(ref, 'E', floor).width
    c = Cuerpo(ref, 'Casa de tejas rojas', [3.5], muro, floor=floor, points=zona(s, (7, 0), (W, 0), (W, -D), (7, -D)))
    c.base = ground-floor
    f = c.lado('S')
    L = f.width
    holes = [(.7, 2.0, 1, 2.5), (3.6, 4.5, 1, 2.6), (5.1, 6.0, 1, 2.6), (7.65, 8.1, 1.1, 2.35), (8.3, 8.75, 1.1, 2.35),
             (10.4, 11.2, 1.1, 2.4), (11.5, 12.3, 1.1, 2.4), (13.5, 14.3, 1.1, 2.4), (14.6, 15.3, 1.1, 2.4)]
    f.wall(muro, 0, L, c.base, 3.5, holes, reveal=.22)
    for u0, u1, y0, y1 in holes:
        f.window(u0, u1, y0, y1, reveal=.22, glass=HUECO, frame=('Metal', '3a332e'), cols=2, rows=2, sill=muro)
        for k in range(1, 5):
            u = u0+(u1-u0)*k/5
            f.box(reja, u, u+.02, y0, y1, -.05, -.03, c.near)
    # Stepped parapets and the bay that stands forward.
    for u0, u1, y1, d in ((0, 3.1, 3.9, .02), (3.1, 6.9, 4.25, .05), (6.9, 9.5, 4.4, .35), (9.5, L, 4.1, .03)):
        f.box(muro, u0, u1, 3.5, y1, -.3, d, c.core, True)
        f.box(('Concrete', 'dedbd0'), u0-.03, u1+.03, y1, y1+.09, -.34, d+.05, c.mid, True)
    for u0, u1, y0, y1 in ((6.9, 7.55, 0, 3.5), (8.85, 9.5, 0, 3.5), (7.55, 8.85, 2.45, 3.5), (7.55, 8.85, 0, 1.0)):
        f.box(muro, u0, u1, y0, y1, 0, .35, c.mid)
    piedra(c, f, 0, 6.9, c.base, .38, 0, .09, roca, 24)
    piedra(c, f, 6.9, 9.5, c.base, .38, .35, .44, roca, 10)
    piedra(c, f, 9.5, L, c.base, .38, 0, .09, roca, 22)
    for u0, u1 in ((3.3, 6.3), (10.1, 12.6), (13.2, 15.5)):
        p, q, r, t = f.at(u1, 2.68, .75), f.at(u0, 2.68, .75), f.at(u0, 3.1, .03), f.at(u1, 3.1, .03)
        faldon(c, teja, p, q, r, t, .25)
        c.mid.face((teja[0], '5e2a1e'), p, t, r, q)
    tejado(c, zona(f, (2.6, -1.2), (9.6, -1.2), (9.6, -D+1), (2.6, -D+1)), 3.75, 1.75, teja)
    tejado(c, zona(f, (10.2, -.9), (L-.5, -.9), (L-.5, -D+1), (10.2, -D+1)), 3.65, 1.25, teja)
    w = c.lado('W')
    w.wall(muro, 0, D, c.base, 3.5, [(7, 8.6, .1, 2.4), (9.6, 13, .3, 2.5)], reveal=.2)
    w.quad(HUECO, 7, 8.6, .1, 2.4, -.2)
    w.window(9.6, 13, .3, 2.5, reveal=.2, glass=HUECO, frame=reja, cols=4)
    w.box(('Concrete', 'b0402f'), 0, 6.5, 0, 3.9, 0, .12, c.mid)
    c.cerrar()
    c._top(c.roof, c.shape, floor+3.5)
    # Canopy terrace on the corner. Flat metal roofs over an open floor.
    prisma(terraza, ('Concrete', '8c6a58'), zona(s, (-1.6, 1.6), (7.3, 1.6), (7.3, -D), (-1.6, -D)), ground, floor+.02)
    for u0, u1, d0, d1, y in ((-.3, 6.9, -6.5, .6, 2.75), (1.2, 6.8, -D, -6.7, 3.0)):
        prisma(c.core, lona, zona(s, (u0, d0), (u1, d0), (u1, d1), (u0, d1)), floor+y, floor+y+.26)
        for i in range(3):
            for d in (d0+.3, d1-.15):
                poste(c, *s.at(u0+.15+i*(u1-u0-.3)/2, 0, d)[:2], 0, y, .05, reja, 6, fino)
    toldo(c, lona, zona(s, (6.9, .05), (11.2, .05)), zona(s, (6.7, 1.75), (11.4, 1.75)), 3.0, 2.5, .22, .3)
    for u in (6.9, 11.2):
        poste(c, *s.at(u, 0, 1.65)[:2], -.3, 2.5, .04, reja, 6, fino)
    # Low stone wall with pickets, round the corner.
    west = Front(terraza, fino, s.at(-1.75, 0, 1.75)[:2], s.at(-1.75, 0, -8)[:2], floor)
    for g, u0, u1, a, b in ((s, -1.35, 6.6, 1.35, 1.75), (west, 0, 9.6, -.4, 0)):
        piedra(c, g, u0, u1, ground-floor, .95, a, b, roca)
        g.box(('Concrete', '94816d'), u0, u1, .95, 1.02, a-.03, b+.03, terraza, True)
        g.railing(reja, u0+.05, u1-.05, 1.0, .78, (a+b)/2, .15)
    seto(c, s, -1.25, 3.4, 0, 1.55, .65, 1.2, size=.6)
    for i in range(3):
        aspas(fino, ('Metal', 'd9d6cc'), s, 1.6+i*1.5, 3.0+i*1.5, .15, .95, -.1, .025)
    # Blank sign under its own little tile roof.
    u, d = .4, 1.5
    madera = ('Concrete', '3f3127')
    for k in (0, 3.0):
        s.box(madera, u+k-.08, u+k+.08, 1.0, 4.05, d-.08, d+.08, terraza, True)
    s.box(madera, u+.1, u+2.9, 2.05, 3.75, d-.16, d-.06, terraza, True)
    s.panel(('Concrete', 'e9e2cd'), u+.1, u+2.9, 2.05, 3.75, d-.06, .14, madera)
    tejado(c, zona(s, (u-.15, d-.2), (u+3.15, d-.2), (u+3.15, d+.2), (u-.15, d+.2)), 4.05, .55, teja, .35, 0, madera, .28)


def enredadera(ref='w383654381'):
    """Corner bar under a hipped pan-tile roof, creepers along the north side."""
    teja, ocre = ('Concrete', '957a5b'), ('Concrete', 'b08036')
    oscuro, zocalo = ('Concrete', '3f4348'), ('Concrete', '7c6c5c')
    blanco, bajo_teja = ('Metal', 'e4e3dc'), ('Concrete', '4d3a28')
    o0, o1, o6 = (scene.data[ref]['points'][i] for i in (0, 1, 7))
    floor, ground = nivel(ref)
    c = Cuerpo(ref, 'Esquina de la enredadera', [3.1], ('Concrete', '5a4d40'), floor=floor, points=[
        (-592.29, -913.63), (-591.25, -908.18), (-594.22, -907.62), (-591.04, -891.05), (-575.08, -894.05), (-579.3, -916.09)],
        roof=('Concrete', '7a5c45'))
    c.base = ground-floor
    fino = scene.part('Edificios', f'Near Pabellón de madera · {ref}')
    n = Front(c.core, fino, o0, shift(o0, axis(o0, o6), 20.4), floor)
    o = Front(c.core, fino, o1, o0, floor)
    N, O = n.width, o.width
    prisma(c.mid, ('Concrete', '6d655b'), [o0, o1, (-591.25, -908.18), o6], ground, floor+.05)
    # Creeper front facing Calle 49. Two open timber bays stand at the corner.
    piedra(c, n, 0, N, c.base, .5, -.35, 0, zocalo, 50)
    for u in (N-.1, N-2.7, N-5.3, N-9.0):
        n.box(ocre, u-.08, u+.08, .5, 3.0, -.24, -.08, c.mid, True)
    for u0, u1 in ((N-2.6, N-.2), (N-5.2, N-2.8)):
        for a, b in ((u0, (u0+u1)/2), ((u0+u1)/2, u1)):
            aspas(fino, ocre, n, a, b, .62, 1.75, -.15, .03)
    n.quad(HUECO, N-9, N-.1, .5, 3.0, -2.05)
    n.box(('Concrete', 'd9d6cb'), N-8.9, N-5.5, .75, 2.7, -.2, -.1, c.mid, True)
    for i in range(7):
        for j in range(4):
            u, y = N-8.7+i*.45+(j % 2)*.2, .9+j*.45
            n.shape(('Concrete', '55584e'), [(u+.3, y+.12), (u+.14, y), (u, y+.16), (u+.1, y+.34), (u+.27, y+.3)], -.088, fino)
    seto(c, n, .2, N-9.0, .2, 3.3, -.55, -.02, ('38592a', '48692f', '2c4a22'), .95)
    seto(c, n, 1.0, N-5.4, 2.6, 3.9, -.3, .12, ('416329', '557a35', '36562a'), .8, False)
    # Uruguay side: slate panel, white props, then a lower lean-to.
    piedra(c, o, 0, O, c.base, .55, -.35, 0, zocalo, 25)
    o.panel(oscuro, .5, O-1.9, .7, 2.0, -.16, .1)
    for u in (.15, O-1.6, O-.15):
        o.box(ocre, u-.07, u+.07, .5, 3.0, -.24, -.1, c.mid, True)
    for u in (0, O/2, O):
        poste(c, *o.at(u, 0, .28)[:2], c.base, 2.95, .04, blanco, 6, fino)
    west = c.lado('W', 16.9)
    L = west.width
    holes = [(L-7.6, L-6.2, .1, 2.3), (L-5.4, L-1, .8, 2.4), (1, 6.6, .9, 2.4)]
    west.wall(c.wall, 0, L, c.base, 3.1, holes, reveal=.2)
    for hole in holes:
        west.quad(HUECO, *hole, -.2)
    p, q, r, t = [west.at(u, y, d) for u, y, d in ((L-.2, 2.55, 2.1), (.3, 2.55, 2.1), (.3, 3.2, .02), (L-.2, 3.2, .02))]
    faldon(c, ('Concrete', '9a7a54'), p, q, r, t)
    c.mid.face(bajo_teja, p, t, r, q)
    for u in (.5, 4.4, 8.4, 12.4, L-.5):
        poste(c, *west.at(u, 0, 2.0)[:2], c.base, 2.6, .045, blanco, 6, fino)
    west.box(ocre, .5, 8.4, -.3, .75, 1.8, 1.95, c.mid, True)
    west.box(ocre, 8.9, L-.5, 0, .5, .02, .1, c.mid)
    for i in (1, 2, 3):
        c.near.bar(('Metal', 'c3c5c0'), west.at(1+i*3.2, 0, -6-i)[:2], west.a, 1, .8, floor+3.1, floor+3.9)
    rim = c.lado('E')
    rim.wall(('Concrete', 'd5cdbb'), 0, rim.width, c.base, 3.1)
    c.cerrar()
    c._top(c.roof, c.shape, floor+3.1)
    tejado(c, zona(n, (0, 0), (N, 0), (N, -8), (0, -8)), 3.05, 2.0, teja, .35, soffit=bajo_teja)


def celosia(ref='w383654382'):
    """Black steel canopy, gilt perforated band and stepped glass terrace."""
    acero, oro, negro = ('Metal', '26272a'), ('Metal', 'b08a3c'), ('Concrete', '2e2d2f')
    casa, cromo = ('Concrete', 'd8c7a4'), ('Metal', 'dfe0dc')
    floor, ground = nivel(ref, .45)
    fino = scene.part('Edificios', f'Near Terraza de la celosía · {ref}')
    medio = scene.part('Edificios', f'Mid Terraza de la celosía · {ref}')
    n, e = borde(ref, 'N', floor, medio, fino), borde(ref, 'E', floor, medio, fino)
    N, E = n.width, e.width
    c = Cuerpo(ref, 'Celosía dorada', [3.9], casa, floor=floor, points=zona(n, (0, -5), (N, -5), (N, -E), (0, -E)))
    c.base = ground-floor
    prisma(medio, negro, zona(n, (0, 0), (N, 0), (N, -5.1), (0, -5.1)), ground, floor)
    f = c.lado('N')
    holes = [(.5, 3.2, .1, 2.6), (4.0, 7.6, 0, 2.7), (8.4, N-.5, .5, 2.6)]
    f.wall(negro, 0, N, c.base, 3.9, holes, reveal=.3)
    for hole in holes:
        f.window(*hole, reveal=.3, glass=HUECO, frame=acero, cols=4)
    # Gilt lattice band with its own depth.
    f.box(oro, 0, N, 2.7, 3.9, 0, 2.3, c.core)
    for i in range(int(N/.3)):
        for j in range(4):
            u, y = .12+i*.3+(j % 2)*.15, 2.78+j*.27
            if u < N-.25:
                f.shape(('Metal', '4a3a1c'), [(u+.2, y+.1), (u+.1, y), (u, y+.1), (u+.1, y+.2)], 2.313, c.near)
    # Steel canopy with slatted fascia and a pale tilted underside.
    for u in (.12, 6.4, N-.12):
        n.box(acero, u-.09, u+.09, 0, 4.55, -.21, -.03, medio, True)
    for u0, u1, d0, d1 in ((0, N, -.25, 0), (0, N, -5.1, -4.9), (0, .12, -4.9, -.25), (N-.12, N, -4.9, -.25)):
        n.box(acero, u0, u1, 4.55, 5.35, d0, d1, c.core, True)
    for k in range(5):
        n.box(('Metal', '45474a'), 0, N, 4.62+k*.15, 4.66+k*.15, .012, .04)
    c.core.face(('Concrete', '8b877e'), *[n.at(u, y, d) for u, y, d in ((N-.1, 4.6, -.2), (N-.1, 4.25, -5), (.1, 4.25, -5), (.1, 4.6, -.2))])
    c.core.face(('Metal', '3a3b3d'), *[n.at(u, 5.0, d) for u, d in ((N-.1, -.2), (.1, -.2), (.1, -5), (N-.1, -5))])
    # East screen wall, steps with patterned risers, glass rails and planting.
    e.box(negro, E-5.1, E-.02, ground-floor, 4.5, -.2, 0, back=True)
    for k in range(18):
        e.box(acero, E-5.05, E-.05, .3+k*.233, .36+k*.233, .012, .05, fino)
    n.panel(('Concrete', '1f1f20'), .3, 3.3, .7, 2.3, -.35, .1)
    for k in range(3):
        n.box(negro, 4.0, 7.4, ground-floor, -.15*k, .3*(k-1), .3*k, medio)
        if k:
            for i in range(17):
                u, y = 4.05+i*.2, -.15*k
                n.shape(('Concrete', 'e8e6df'), [(u+.16, y-.075), (u+.08, y-.14), (u, y-.075), (u+.08, y-.015)], .3*k+.013)
    for u0, u1 in ((3.35, 4.0), (7.5, N-.3)):
        n.box(('Glass', 'a9bcbc'), u0, u1, .1, .95, -.3, -.27, medio, True)
        n.box(cromo, u0, u1, .95, 1.0, -.31, -.25, fino, True)
        for u in (u0, u1-.04):
            n.box(cromo, u, u+.04, 0, .95, -.31, -.25, fino, True)
    seto(c, n, 7.6, N-.2, ground-floor, .25, .05, .55, size=.6)
    n.box(('Concrete', 'd9b23c'), N-.06, N+.02, 0, 2.75, -2.75, -2.65, medio, True)
    e.box(('Concrete', 'e3e2dc'), 9.5, E-5.3, 2.5, 3.95, 0, .12)
    for k in range(5):
        e.box(('Concrete', 'b9b8b2'), 9.5, E-5.3, 2.62+k*.26, 2.68+k*.26, .12, .16, fino)
    seto(c, e, 9.0, E-5.3, ground-floor, 1.7, .02, .22, ('2c5233', '355f3a', '24462b'), .5)
    e.box(('Metal', 'b5b8b8'), 7.2, 8.0, 3.9, 6.3, -2.6, -1.8, back=True)
    o = c.lado('W')
    arcs = [(1.5, 2.9), (4.2, 5.6), (6.9, 8.3)]
    o.wall(casa, 0, o.width, c.base, 3.9, [(a, b, .9, 2.4) for a, b in arcs], reveal=.2)
    for a, b in arcs:
        o.window(a, b, .9, 2.4, reveal=.2, glass=HUECO, frame=acero, cols=2)
    c.cerrar()
    c._top(c.roof, c.shape, floor+3.9)
    D = o.width
    tejado(c, zona(f, (.3, -1.2), (N-.3, -1.2), (N-.3, -D+.3), (.3, -D+.3)), 3.95, 1.5, ('Concrete', '954a3a'), .3)


def brasas(ref='w383654380'):
    """Corner pavilion on a stone planter in front of a low white house."""
    muro, grava, marco = ('Concrete', 'ecebe6'), ('Concrete', '3d3f42'), ('Concrete', '8f8474')
    roca, teja, negro = ('Concrete', '7d6654'), ('Concrete', '864a3e'), ('Metal', '232426')
    floor, ground = nivel(ref, .35)
    o = scene.data[ref]['points']
    fino = scene.part('Edificios', f'Near Pabellón de las brasas · {ref}')
    medio = scene.part('Edificios', f'Mid Pabellón de las brasas · {ref}')
    oeste = Cuerpo(ref, 'Casa de las brasas', [3.7], muro, floor=floor, points=[o[0], o[1], (-615.4, -889.58), o[7]])
    este = Cuerpo(ref, 'Ala de las brasas', [3.7], muro, floor=floor, points=[(-615.4, -889.58), o[2], o[3], (-617.57, -901.6)])
    oeste.base = este.base = ground-floor
    def ventana(f, hole):
        u0, u1, y0, y1 = hole
        f.window(*hole, reveal=.2, glass=('Glass', '26302f'), frame=('Metal', '3b3833'), cols=1)
        for a, b, c, d in ((u0-.16, u1+.16, y1, y1+.16), (u0-.16, u1+.16, y0-.16, y0), (u0-.16, u0, y0, y1), (u1, u1+.16, y0, y1)):
            f.box(marco, a, b, c, d, 0, .07, fino)
    def visera(f, u0, u1, y0, y1, depth, n, part):
        f.box(grava, u0, u1, y0, y1, 0, depth, part)
        motas(oeste, f, u0, u1, y0, y1, depth, n)
    # House front on Calle 49.
    f = oeste.lado('N')
    L = f.width
    holes = [(5.35, 7.15, 1, 2.55), (9.35, 11.15, 1, 2.55)]
    f.wall(muro, 0, L, oeste.base, 3.7, holes+[(1.2, 2.6, .1, 2.5)], reveal=.2)
    f.quad(HUECO, 1.2, 2.6, .1, 2.5, -.2)
    for hole in holes:
        ventana(f, hole)
    visera(f, 4.3, L, 2.85, 3.75, 1.1, 130, oeste.core)
    f.box(('Concrete', '8b857b'), 4.0, L, oeste.base, .12, 0, .8, oeste.mid)
    oeste.cerrar()
    oeste._top(oeste.roof, oeste.shape, floor+3.7)
    tejado(oeste, zona(f, (4.9, -.2), (L-.1, -.2), (L-.1, -13.4), (4.9, -13.4)), 3.8, 1.2, teja, .15)
    # Taller white portal behind the pavilion.
    torre = Cuerpo(ref, 'Portal blanco', [3.3], muro, y=3.7, floor=floor, points=zona(f, (.05, -.05), (4.7, -.05), (4.7, -6), (.05, -6)))
    for side in 'NE':
        g = torre.lado(side)
        hole = (.55, g.width-.55, .35, 2.6)
        g.wall(muro, 0, g.width, 0, 3.3, [hole], reveal=.35)
        g.window(*hole, reveal=.35, glass=('Glass', '3a464a'), frame=('Metal', '4b4b48'), cols=3)
    torre.slab(('Concrete', 'f4f3ef'), 3.3, .32, .2, torre.mid)
    torre.slab(('Concrete', 'dad8d0'), 2.85, .14, .12, torre.mid)
    torre.cerrar()
    # Uruguay wing with the brick-red upper terrace.
    g = este.lado('E')
    holes = [(7.6, 9.7, .9, 2.5), (3.6, 5.6, .9, 2.5)]
    g.wall(muro, 0, g.width, este.base, 3.7, holes, reveal=.2)
    for hole in holes:
        ventana(g, hole)
    piedra(este, g, 0, g.width, este.base, .55, 0, .18, roca, 40)
    visera(g, 1.2, g.width, 2.75, 3.5, 1.4, 70, este.core)
    este.cerrar()
    este._top(este.roof, este.shape, floor+3.7)
    ladrillo = ('Concrete', '9c6a59')
    sala = Cuerpo(ref, 'Sala alta rojiza', [2.1], ladrillo, y=3.7, floor=floor,
                  points=zona(g, (.05, -5.2), (g.width-3.2, -5.2), (g.width-3.2, -7.5), (.05, -7.5)))
    k = sala.lado('E')
    holes = [(1, 4.2, .9, 1.55), (5, 8.2, .9, 1.55)]
    k.wall(ladrillo, 0, k.width, 0, 2.1, holes, reveal=.3)
    for hole in holes:
        k.quad(HUECO, *hole, -.3)
    k.box(('Concrete', 'efece4'), 0, k.width, 1.62, 2.1, 0, .06, sala.mid)
    sala.cerrar()
    tejado(sala, zona(k, (0, 0), (k.width, 0), (k.width, -2.3), (0, -2.3)), 2.12, .7, teja, .3)
    k.box(('Concrete', 'efece4'), 0, k.width, -.05, .5, 2.6, 2.75, sala.mid, True)
    # Pavilion over the mapped corner projection, set to its own sidewalk.
    tail = [q for q in (o[4], o[5], o[6], o[7])]
    floor = sum(scene.walk_y(*q) for q in tail[1:3])/2+.1
    n = Front(medio, fino, tail[2], tail[1], floor)
    x0, x1, d0, d1 = -1.0, 6.9, -7.3, .95
    este_ = Front(medio, fino, n.at(x0, 0, d1)[:2], n.at(x0, 0, d0)[:2], floor)
    B = este_.width
    prisma(medio, ('Concrete', '5d564d'), zona(n, (x0+.5, d0+.5), (x1-.4, d0+.5), (x1-.4, d1-.5), (x0+.5, d1-.5)), ground, floor+.3)
    for h, u0, u1 in ((n, x0, x1-.6), (este_, 0, B)):
        d = d1 if h is n else 0
        piedra(oeste, h, u0, u1, ground-floor, .75, d-.55, d, roca, 46)
        seto(oeste, h, u0+.1, u1-.1, .7, 1.15, d-.5, d-.02, size=.5)
    posts = [(x0+.9, d1-.9), (x1-.5, d1-.9), (x0+.9, d0+.7), (x1-.5, d0+.7), ((x0+x1)/2, d1-.9), (x0+.9, (d0+d1)/2)]
    for u, d in posts:
        n.box(negro, u-.13, u+.13, .3, 3.6, d-.13, d+.13, back=True)
    for h, u0, u1, d in ((n, x0+1, x1-.6, d1-.9), (este_, .7, B-.9, -.9)):
        bays = 5
        for i in range(bays):
            a, b = u0+i*(u1-u0)/bays, u0+(i+1)*(u1-u0)/bays
            aspas(fino, negro, h, a, b, 1.45, 2.3, d, .03)
            h.box(('Concrete', 'd58f45'), (a+b)/2-.3, (a+b)/2+.3, 1.48, 1.62, d-.35, d-.12, fino, True)
        h.box(('Metal', '2c2d30'), u0, u1, .3, 1.35, d-.06, d+.02, back=True)
        h.box(('Concrete', 'bdb7ab'), u0, u1, 1.35, 1.41, d-.3, d+.06, back=True)
    # Deep pebbled fascia, pale hipped roof, blank round signs.
    top, low = 4.55, 3.6
    prisma(oeste.core, grava, zona(n, (x0, d0), (x1, d0), (x1, d1), (x0, d1)), floor+low, floor+top)
    motas(oeste, n, x0, x1, low, top, d1, 110)
    motas(oeste, este_, 0, B, low, top, 0, 110)
    eave = [(*q, floor+top+.02) for q in reversed(zona(n, (x0+.25, d1-.25), (x1-.25, d1-.25), (x1-.25, d0+.25), (x0+.25, d0+.25)))]
    eave = [(*q, floor+top+.02) for q in list(orient(Polygon([p[:2] for p in eave]), 1).exterior.coords)[:-1]]
    peak = (sum(p[0] for p in eave)/4, sum(p[1] for p in eave)/4, floor+top+2.0)
    for p, q in zip(eave, eave[1:]+eave[:1]):
        oeste.core.face(('Concrete', 'b4b9b1'), p, q, peak)
        for t in (.2, .4, .6, .8):
            a, b = [tuple(i+(j-i)*t for i, j in zip(v, peak)) for v in (p, q)]
            fino.face(('Concrete', '9fa59d'), (a[0], a[1], a[2]+.012), (b[0], b[1], b[2]+.012), (b[0], b[1], b[2]+.05), (a[0], a[1], a[2]+.05))
    disco(fino, ('Metal', 'd6d8d2'), n, x0+.55, 2.95, d1-.62, .47, .1)
    disco(fino, ('Metal', '1f3a2c'), n, x0+.55, 2.95, d1-.6, .4, .1)
    alto_ = Front(medio, fino, n.at(2.6, 0, -1.4)[:2], n.at(.9, 0, -3.1)[:2], floor)
    w = alto_.width/2
    disco(medio, ('Concrete', '2a2822'), alto_, w, 6.1, -.12, 1.15, .24, 20)
    disco(fino, ('Concrete', '4a4536'), alto_, w, 6.1, .12, 1.02, .02, 20)
    alto_.box(('Concrete', '26241d'), w-1.45, w+1.45, 5.75, 6.45, -.1, .2, back=True)
    alto_.box(('Concrete', '8e8a4a'), w-1.35, w+1.35, 5.85, 6.35, .2, .225, fino)
    for u in (w-.5, w+.5):
        alto_.box(negro, u-.05, u+.05, 4.6, 5.2, -.05, .05, back=True)


def club(ref='w383654379'):
    """Black-fronted club: garage, rail terrace, glass stair panel, pale sides."""
    pared, negro, hormigon = ('Concrete', 'e2ddd3'), ('Concrete', '262729'), ('Concrete', '77736c')
    roca, cromo, acero = ('Concrete', 'b4a68d'), ('Metal', 'd2d4d3'), ('Metal', '2b2d30')
    low, deck, mid, H = 2.9, 3.6, 6.9, 12.4
    floor, ground = nivel(ref)
    n = borde(ref, 'N', floor)
    W, D = n.width, borde(ref, 'E', floor).width
    c = Cuerpo(ref, 'Club de fachada negra', [H], pared, floor=floor, points=zona(n, (0, -3.6), (W, -3.6), (W, -D), (0, -D)))
    c.base = base = ground-floor
    n = borde(ref, 'N', floor, c.core, c.near)
    f = c.lado('N')
    f.wall(negro, 0, W, base, H, [(4.4, 6.2, deck, 5.9), (9.4, 12.6, deck, 5.9)], reveal=.25)
    for hole in ((4.4, 6.2, deck, 5.9), (9.4, 12.6, deck, 5.9)):
        f.quad(HUECO, *hole, -.25)
    # Garage under the terrace between rubble piers.
    piedra(c, n, 7.2, 8.6, base, low, -1.1, 0, roca, 30)
    piedra(c, n, 14.35, W, base, deck+.1, -1.1, 0, roca, 26)
    for u0, u1 in ((7.2, 8.6), (14.35, W-.02)):
        n.box(negro, u0, u1, base, low, -3.6, -1.1, c.mid)
    n.box(acero, 7.2, 14.35, low, deck, -3.6, 0, c.core)
    for k in range(4):
        n.box(acero, 8.6, 14.35, low-.25, low, -3.3+k*.95, -3.15+k*.95, c.near)
    n.quad(HUECO, 8.6, 14.35, base, low, -3.55)
    prisma(c.mid, ('Concrete', '6b6862'), zona(n, (0, -3.6), (W, -3.6), (W, 0), (0, 0)), floor+base, floor+.02)
    def baranda(u0, u1, y, d, h=1.05):
        for k in range(3):
            n.box(cromo, u0, u1, y+h-.04-k*.36, y+h-k*.36, d, d+.04, c.near, True)
        m = max(1, round((u1-u0)/1.6))
        for i in range(m+1):
            u = u0+(u1-u0-.05)*i/m
            n.box(cromo, u, u+.05, y, y+h, d-.005, d+.045, c.near, True)
    baranda(7.35, W-.05, deck, -.1)
    n.box(('Concrete', 'd9ab2e'), W-.5, W-.25, deck, mid+.3, -.16, -.04, c.mid, True)
    # Stair panel: steel door below, frosted glass above.
    n.box(hormigon, 5.9, 7.2, base, deck, -3.6, 0, c.mid)
    n.box(('Metal', '8b8d8a'), 6.1, 7.0, .05, 2.5, 0, .04, c.near)
    n.box(('Glass', '8fa5ab'), 6.0, 7.1, deck-.1, mid+.2, -.08, .05, c.mid, True)
    for a, b, y0, y1 in ((5.92, 6.0, deck-.2, mid+.3), (7.1, 7.18, deck-.2, mid+.3), (5.92, 7.18, mid+.2, mid+.3), (5.92, 7.18, deck-.2, deck-.1)):
        n.box(('Metal', 'e3e5e3'), a, b, y0, y1, -.1, .09, c.near, True)
    # Concrete base, side stair and a light steel pergola on the east end.
    n.box(hormigon, 0, 2.6, base, 1.6, -3.6, 0, c.mid)
    n.box(hormigon, 2.6, 3.9, base, 1.6, -3.6, -1.3, c.mid)
    for k in range(8):
        n.box(hormigon, 3.9-.0, 5.9, base, 1.6-k*.2, -3.6, -2.0+k*.28, c.mid) if k < 1 else \
            n.box(hormigon, 2.6+.0, 3.9, base, 1.6-k*.2, -1.3+(k-1)*.3, -1.3+k*.3, c.mid)
    for u in (2.7, 3.8):
        c.near.tube(cromo, [n.at(u, 2.55, -1.3), n.at(u, 1.15, .75)], .025, 5)
        c.near.tube(cromo, [n.at(u, 2.15, -1.3), n.at(u, .75, .75)], .02, 5)
        c.near.tube(cromo, [n.at(u, 0, .75), n.at(u, 1.15, .75)], .025, 5)
    baranda(.1, 2.6, 1.6, -.15)
    for u in (.15, 2.8, 5.6):
        n.box(acero, u-.07, u+.07, 1.6 if u < 5 else deck, 5.6, -.2, -.06, c.mid, True)
        n.box(acero, u-.05, u+.05, 5.6, 5.8, -3.6, -.06, c.mid, True)
    for d in (-3.3, -2.4, -1.5, -.6, -.12):
        n.box(acero, .1, 5.7, 5.8, 5.9, d, d+.08, c.mid, True)
    # Upper black box with crossed steel behind dark glass.
    n.box(negro, 0, W, mid+.4, H, -3.62, -.12, c.core)
    c.core.face(('Concrete', '1d1e20'), *[n.at(u, mid+.4, d) for u, d in ((W, -3.6), (0, -3.6), (0, -.12), (W, -.12))])
    n.quad(('Glass', '20282d'), .25, W-.25, mid+.8, H-.3, -.1)
    for i in range(5):
        a, b = .3+i*(W-.6)/5, .3+(i+1)*(W-.6)/5
        aspas(c.near, ('Metal', '5a5f63'), n, a, b, mid+.85, H-.35, -.05, .075, False)
    n.panel(('Concrete', '1a1b1c'), 1.2, 6.4, 8.3, 9.5, -.02, .08, ('Concrete', 'aeb2b2'))
    for a, b, y0, y1 in ((-.02, .14, mid+.4, H+.15), (W-.14, W+.02, mid+.4, H+.15), (.14, W-.14, H, H+.15)):
        n.box(('Concrete', 'ece9e2'), a, b, y0, y1, -3.6, 0, c.mid, True)
    # Weathered sides with pilasters and a low roof.
    for side in 'EW':
        g = c.lado(side)
        g.wall(pared, 0, g.width, base, H)
        for k in range(1, 6):
            u = k*g.width/6
            g.box(('Concrete', 'd5cfc3'), u-.18, u+.18, base, H-.6, 0, .1, c.mid)
            g.quad(('Concrete', 'c3bbac'), u+.5, u+.5+scene.rng.uniform(.2, .8), H-scene.rng.uniform(1.5, 4), H, .012, c.near)
        g.box(('Concrete', '9f988b'), 0, g.width, H-.02, H+.16, -.2, .1, c.mid, True)
    e = c.edges[c.lados('E')[0]]
    e.box(('Metal', '55595b'), 12, 15.6, 6.2, 7.9, .05, .95, c.mid, True)
    c.cerrar()
    c._top(('Concrete', 'a9a59c'), c.shape, floor+H)
    vault = [(4, 0), (11.5, 0), (10.8, 1.0), (9, 1.6), (6.5, 1.6), (4.7, 1.0)]
    for a, b in zip(vault, vault[1:]+vault[:1]):
        c.core.face(('Metal', 'a4493a'), *[n.at(u, H+y, d) for (u, y), d in ((a, -16), (b, -16), (b, -9), (a, -9))])
    for d, order in ((-9, 1), (-16, -1)):
        c.core.face(('Metal', '8d3f33'), *[n.at(u, H+y, d) for u, y in [vault[i] for i in (0, 5, 4, 3, 2, 1)][::order]])


def franjas(ref='w383654378'):
    """Cream flats on columns with blue, green, yellow and red floor bands."""
    crema, blanco = ('Concrete', 'ece2cc'), ('Metal', 'e8ebea')
    bandas = [('Concrete', c) for c in ('2f86cf', '6cbd3a', 'ecc13c')]
    low, h = 3.9, 3.25
    floor, ground = nivel(ref, .5)
    alto = Cuerpo(ref, 'Edificio de franjas', [h]*3, crema, y=low, floor=floor, soffit=('Concrete', 'd9d3c4'))
    n = alto.lado('N')
    W = n.width
    planta = borde(ref, 'N', floor)
    bajo = Cuerpo(ref, 'Edificio de franjas planta baja', [low], crema, floor=floor,
                  points=zona(planta, (3.4, -9), (W-.1, -9), (W-.1, -26.6), (3.4, -26.6)))
    bajo.base = ground-floor
    prisma(bajo.core, ('Concrete', '84817a'), zona(planta, (0, 0), (W, 0), (W, -9.1), (0, -9.1)), ground, floor)
    def banda(f, u0, u1, holes, sill, part=None):
        f.wall(crema, u0, u1, 0, h*3, holes, reveal=.18)
        for u, v, y0, y1 in holes:
            if y1-y0 > 2:
                continue
            m = max(2, round((v-u)/1.45))
            f.window(u, v, y0, y1, reveal=.18, glass=('Glass', '4d6068'), frame=blanco, cols=m, bar=.07)
            for i in range(m):
                a = u+i*(v-u)/m
                f.quad(('Glass', ('3b4a50', '6d8087', '55666c')[(i+round(y0)) % 3]), a+.08, a+(v-u)/m-.05, y0+.06, y1-.06, -.165, alto.near)
    rows = [(k*h+1.2, k*h+2.75) for k in range(3)]
    banda(n, 0, W, [(.12, W-.35, a, b) for a, b in rows], True)
    e = alto.lado('E')
    L = e.width
    banda(e, 0, L, [(7.2, L-.12, a, b) for a, b in rows]+[(.5, 6.4, k*h+.1, k*h+2.7) for k in range(3)], True)
    for k in range(3):
        e.recess(crema, .5, 6.4, k*h+.1, k*h+2.7, -1.5, 0)
        e.quad(('Glass', '3a4448'), .5, 6.4, k*h+.1, k*h+2.7, -1.5)
        e.box(crema, .5, 6.4, k*h+.1, k*h+1.0, -.1, .02, alto.mid, True)
        for u in (1.2, 4.4):
            e.cooler(u, k*h+.25, .04)
        for i, u in enumerate((8.0, 10.9, 13.8)):
            e.louvres(u, u+1.3, k*h+1.26, k*h+2.69, -.02, .1, ('Metal', '9b9c96'), .17)
    w = alto.lado('W')
    banda(w, 0, w.width, [(.12, 7.5, a, b) for a, b in rows]+
          [(10+i*4.4, 12.2+i*4.4, a, b) for a, b in rows for i in range(4)], False)
    # Floor bands step up at the west end of the street front.
    for k, color in enumerate(bandas):
        for i, f in enumerate(alto.edges):
            f.box(color, -.1, f.width+.1, k*h-.32, k*h+.12, 0, .1, alto.core)
        n.box(color, W-1.5, W+.1, k*h+.12, k*h+1.15, 0, .1, alto.mid)
        w.box(color, -.1, .9, k*h+.12, k*h+1.15, 0, .1, alto.mid)
    alto.slab(('Concrete', 'b9604b'), h*3+.16, .55, .16)
    alto._top(('Concrete', 'a39d92'), alto.shape.buffer(.35, join_style='mitre'), alto.floor+h*3+.18)
    alto.cerrar()
    # Columns and the painted back wall of the covered parking.
    for u, d in ((.8, -.7), (W-.9, -.7), (.8, -5), (W-.9, -5), (.6, -8.7), (W-.9, -8.7)):
        planta.part = bajo.mid
        planta.box(('Concrete', 'e6dcc4'), u-.24, u+.24, 0, low, d-.32, d+.32, back=True)
    for d in (-1, -5):
        planta.box(('Concrete', 'd9d3c4'), 0, W, low-.45, low, d-.2, d+.2, back=True)
    g = bajo.lado('N')
    G = g.width
    holes = [(1.0, 3.0, 1.9, 2.7), (4.4, 6.4, 1.9, 2.7)]
    g.wall(('Concrete', 'dfe3cf'), 0, G, 0, low, holes)
    for hole in holes:
        g.window(*hole, glass=HUECO, frame=blanco, cols=4)
    g.quad(('Concrete', '9db24e'), 0, G, .02, .95, .013)
    bajo.cerrar()


def letrero(ref='w383669580'):
    """Black two-storey house with a tall sign wall, terraces and dark tiles."""
    negro, teja, blanco = ('Concrete', '2f2e30'), ('Concrete', '3b3735'), ('Metal', 'dcdcd6')
    arena = ('Concrete', 'c4b295')
    c = Cuerpo(ref, 'Casa del letrero', [3.4, 3.5], negro, lift=.25)
    floor = c.floor
    e = c.lado('E')
    L = e.width
    ground = [(.6, 2.6, .1, 2.6), (3.6, 6.6, .1, 2.6), (7.6, 9.2, .1, 2.5), (10.2, 12.6, .7, 2.5)]
    upper = [(.8, 6.4, 3.7, 5.7), (8.0, 9.6, 3.5, 5.6), (10.4, 12.4, 4.1, 5.6)]
    e.wall(negro, 0, L, c.base, c.height, ground+upper, reveal=.35)
    for hole in ground:
        e.window(*hole, reveal=.35, glass=HUECO, frame=('Metal', '4a4845'), cols=2)
    for hole in upper:
        e.window(*hole, reveal=.35, glass=('Glass', '3d494d'), frame=blanco, cols=max(2, round(hole[1]-hole[0])))
    for u in (.3, 3.1, 7.1):
        e.box(arena, u-.2, u+.2, c.base, 3.2, .9, 1.3, c.mid, True)
    e.balcony(0, 7.3, 3.45, 1.35, ('Concrete', '403d3b'), blanco, .95, step=.3)
    e.balcony(7.7, 12.7, 3.35, 1.0, ('Concrete', '403d3b'), blanco, .95, step=.3)
    p, q, r, t = [e.at(u, y, d) for u, y, d in ((7.4, 5.75, 1.6), (-.2, 5.75, 1.6), (-.2, 6.5, .02), (7.4, 6.5, .02))]
    faldon(c, teja, p, q, r, t)
    c.mid.face(('Concrete', '242120'), p, t, r, q)
    for u in (.1, 2.5, 4.9, 7.1):
        e.box(blanco, u-.04, u+.04, 3.45, 5.8, 1.2, 1.28, c.near, True)
    # Sign wall on the north corner with a blank white disc.
    e.box(negro, 12.8, L, c.base, 8.9, -3.2, 1.0, c.core, True)
    e.box(('Concrete', 'cfcfca'), 12.7, L+.1, 8.9, 9.0, -3.25, 1.06, c.mid, True)
    e.box(('Concrete', 'cfcfca'), 12.7, 12.8, 7.6, 8.9, -.1, 1.06, c.mid, True)
    disco(c.mid, ('Concrete', 'dcdcd6'), e, 14.2, 7.85, 1.0, .6, .1)
    n = c.lado('N')
    n.wall(negro, 0, n.width, c.base, c.height, [(8, 9.4, 4.1, 5.3)])
    n.window(8, 9.4, 4.1, 5.3)
    n.cooler(3.6, 4.1)
    n.cooler(5.0, 4.1)
    for k in range(3):
        e.box(('Concrete', '8d8a83'), 7.5, 9.4, c.base, -.08*k, .35*k, .35*k+.35, c.mid)
    for u in (7.5, 9.4):
        c.near.tube(blanco, [e.at(u, .95, .1), e.at(u, .8, 1.2)], .025, 5)
        c.near.tube(blanco, [e.at(u, -.1, 1.2), e.at(u, .8, 1.2)], .025, 5)
    c.cerrar()
    c._top(c.roof, c.shape, floor+c.height)
    tejado(c, zona(e, (0, 0), (L-.4, 0), (L-.4, -11.5), (0, -11.5)), c.height+.05, 1.5, teja, .4)


def balaustres(ref='w383669579'):
    """Old two-storey house. Only its upper gallery shows between the trees."""
    muro, teja, blanco = ('Concrete', 'd9d6cc'), ('Concrete', '564a44'), ('Concrete', 'efede6')
    c = Cuerpo(ref, 'Casa de la galería alta', [3.3, 3.1], muro)
    ring = scene.data[ref]['points']
    w = c.lado('W', 8.9)
    L = w.width
    holes = [(.8, 3.2, .1, 2.5), (4.2, 8.0, .3, 2.5), (.7, 2.3, 4.2, 5.8), (3.5, 5.1, 4.2, 5.8), (6.3, 7.9, 4.2, 5.8)]
    w.wall(muro, 0, L, c.base, c.height, holes, reveal=.25)
    for hole in holes:
        w.window(*hole, reveal=.25, glass=('Glass', '39464a'), frame=('Metal', '6c6f6c'), cols=2, rows=2)
    w.balcony(0, L, 3.35, 1.3, ('Concrete', 'bdb9ae'), blanco, .9, step=.22)
    for u in (.15, 2.9, 5.7, L-.15):
        w.box(blanco, u-.11, u+.11, 3.35, c.height, 1.0, 1.22, c.mid, True)
        w.box(blanco, u-.13, u+.13, c.base, 3.2, .98, 1.24, c.mid, True)
    f = c.lado('W', 5.8)
    f.wall(muro, 0, f.width, c.base, c.height, [(1.6, 4.2, .2, 2.5), (2.1, 3.7, 4.2, 5.6)], reveal=.25)
    f.shutter(1.6, 4.2, .2, 2.5, reveal=.25, color=('Metal', '6f736f'))
    f.window(2.1, 3.7, 4.2, 5.6, reveal=.25, cols=2)
    f.wedge(('Concrete', '5d7468'), .4, f.width-.2, 3.05, 2.6, 0, 1.5)
    w.box(('Concrete', 'bdb9ae'), 0, L, c.height-.02, c.height+.12, 0, 1.45, c.mid, True)
    c.cerrar()
    c._top(c.roof, c.shape, c.floor+c.height)
    tejado(c, [ring[1], ring[2], ring[3], (-587.6, -890.7)], c.height+.14, 1.7, teja, .55)
    seto(c, f, .1, 1.5, c.base, 5.2, .02, .4, size=.9)


def tejas(ref='w383669575'):
    """Low tiled house behind a black fence, blue awning and hedge in front."""
    muro, teja, lona = ('Concrete', 'e6ddcc'), ('Concrete', 'b96f48'), ('Concrete', '3565a6')
    roja, negro = ('Concrete', '97503c'), ('Metal', '242527')
    c = Cuerpo(ref, 'Casa de tejas bajas', [3.1], muro)
    floor = c.floor
    e = c.lado('E')
    L, D = e.width, c.edges[c.lados('N')[0]].width
    holes = [(.8, 4.2, .1, 2.5), (5.2, 9.0, .1, 2.5), (10, 13.2, .1, 2.5)]
    e.wall(muro, 0, L, c.base, 3.1, holes, reveal=.5)
    for hole in holes:
        e.shopfront(*hole, reveal=.5, bays=3, glass=('Glass', '2a3234'), frame=('Metal', '5d5248'))
    toldo(c, lona, zona(e, (.1, .05), (L-.1, .05)), zona(e, (.1, 2.1), (L-.1, 2.1)), 3.05, 2.5, .22, .4)
    c.near.tube(lona, [e.at(.1, 2.62, 2.1), e.at(L-.1, 2.62, 2.1)], .13, 8)
    for u in (.3, L/2, L-.3):
        poste(c, *e.at(u, 0, 2.0)[:2], c.base, 2.5, .045, negro, 6, c.near)
    e.box(('Concrete', '3a3c3d'), .2, 5.4, c.base, .5, 1.6, 2.15, c.mid, True)
    e.box(('Concrete', '3a3c3d'), 8.6, L-.2, c.base, .5, 1.6, 2.15, c.mid, True)
    for u0, u1 in ((.3, 5.3), (8.7, L-.3)):
        seto(c, e, u0, u1, .4, 1.25, 1.65, 2.05, ('7c9a35', '5d8a33', '93a83e'), .55)
    # Black fence on the side of the open lot, with one blank board.
    n = c.lado('N')
    n.wall(muro, 0, D, c.base, 3.1)
    n.box(negro, .3, D-.2, c.base, 2.9, .5, .58, c.core, True)
    for k in range(int((D-.6)/2.4)):
        n.box(('Metal', '35373a'), .4+k*2.4, .5+k*2.4, c.base, 2.98, .58, .66, c.near)
    n.panel(('Concrete', 'ecebe7'), 11.5, 13.9, .5, 2.7, .6, .06, ('Metal', 'b9bbb9'))
    for u in (10.2, 15.5):
        n.box(('Metal', '9fa2a1'), u, u+.95, 3.15, 3.85, -.5, .3, c.mid, True)
    c.cerrar()
    c._top(c.roof, c.shape, floor+3.1)
    # Three separate roofs: street gables in red, the long one in ochre clay.
    tejado(c, zona(e, (7.4, -.2), (L-.2, -.2), (L-.2, -5.2), (7.4, -5.2)), 3.35, 1.25, roja, .35, 0, ('Concrete', 'efe9dc'))
    tejado(c, zona(e, (.2, -.2), (6.8, -.2), (6.8, -5.2), (.2, -5.2)), 3.2, 1.1, roja, .35)
    tejado(c, zona(e, (.3, -5.9), (L-.3, -5.9), (L-.3, -D+5.5), (.3, -D+5.5)), 3.4, 1.75, teja, .35)
    tejado(c, zona(e, (5.5, -D+4.6), (L-.1, -D+4.6), (L-.1, -D+.4), (5.5, -D+.4)), 3.5, .8, ('Concrete', '7a5240'), .5)


def terrazas(ref='w383669574'):
    """Three storeys: white half with square windows, half of deep terraces."""
    blanco, arena, losa = ('Concrete', 'e6e7e4'), ('Concrete', 'd2bf9a'), ('Concrete', '45413e')
    h = [4.0, 3.4, 3.4]
    c = Cuerpo(ref, 'Terrazas apiladas', h, blanco)
    H = c.height
    e = c.lado('E')
    L = e.width
    cut = 7.2
    # South half, seen on the left.
    holes = [(.7+i*2.2, 2.1+i*2.2, y+.95, y+2.45) for y, _ in c.floors()[1:] for i in range(3)]
    e.wall(blanco, 0, cut, c.base, H, holes+[(.6, 6.4, .1, 3.1)], reveal=.2)
    for hole in holes:
        e.window(*hole, reveal=.2, cols=2, glass=('Glass', '3a474c'), sill=blanco)
    e.shopfront(.6, 6.4, .1, 3.1, reveal=.2, bays=4)
    # North half: recessed brown walls behind projecting slabs.
    pardo = ('Concrete', '7a6152')
    floors = c.floors()
    e.wall(blanco, cut, L, c.base, H, [(cut+.3, L-.3, y0+.02, y1-.35) for y0, y1 in floors], reveal=3.2, jamb=pardo)
    for k, (y0, y1) in enumerate(floors):
        e.quad(pardo, cut+.3, L-.3, y0+.02, y1-.35, -3.2)
        e.shopfront(cut+.9, L-.9, y0+.05, y1-.8, -3.18, reveal=-.02, bays=4, glass=('Glass', '2b3538'), frame=('Metal', '2f3133'))
        if k:
            e.box(losa, cut-.3, L+.15, y0-.3, y0, 0, 1.7, c.core)
            e.railing(('Metal', 'c6c9c8'), cut, L, y0, .95, 1.55, .5)
            e.box(('Concrete', '5a4a41'), cut+5.2, cut+5.9, y0, y1-.35, .2, .9, c.mid, True)
    e.box(losa, cut-.3, L+.15, H-.3, H, 0, 1.9, c.core)
    n = c.lado('N')
    n.wall(arena, 0, n.width, c.base, H)
    for _ in range(34):
        u, y = scene.rng.uniform(.5, n.width-3), scene.rng.uniform(4.5, H-.5)
        w, t = scene.rng.uniform(.6, 2.6), scene.rng.uniform(.04, .12)
        n.quad(('Concrete', scene.rng.choice(('a8946f', 'b9a683', 'e0d0ae'))), u, u+w, y, y+t, .012+.004*scene.rng.random(), c.near)
    n.box(('Concrete', '9b8764'), 1.2, 1.55, 4, H-.6, 0, .12, c.mid)
    # Blue awning and parasol line over the front terrace.
    azul = ('Concrete', '2f6fc0')
    toldo(c, azul, zona(e, (.2, .06), (cut-.2, .06)), zona(e, (.2, 2.3), (cut-.2, 2.3)), 3.55, 2.9, .25, .4)
    e.box(azul, cut+.4, L-.4, 2.85, 2.95, .1, 2.3, c.mid, True)
    for u in (.4, cut-.4, cut+.6, L-.6):
        poste(c, *e.at(u, 0, 2.2)[:2], c.base, 2.9, .05, ('Metal', '4f7fb5'), 6, c.near)
    c.finish(parapet=.75, units=3)
    e.box(blanco, 8, 12.5, H+.05, H+2.2, -6, -2.2, c.core, True)


def lote(ref='w383669576'):
    """Gravel car park that replaces the mapped corner restaurant."""
    part = scene.part('Edificios', f'Lote de grava · {ref}')
    fino = scene.part('Edificios', f'Near Lote de grava · {ref}')
    floor, _ = nivel(ref)
    shape = Polygon(scene.data[ref]['points'])
    scene.sheet(part, ('Concrete', '8b857a'), shape, scene.walk_y, offset=-.03)
    s, e = (borde(ref, side, floor, part, fino) for side in 'NE')
    for f, u0, u1, d0, d1 in ((s, .2, 8.5, -1.5, -.1), (s, 12, 20.8, -1.1, -.1), (e, .3, 6, -1.3, -.1)):
        scene.sheet(fino, ('Foliage', '7a8a45'), Polygon(zona(f, (u0, d0), (u1, d0), (u1-.6, d1), (u0+.5, d1))), scene.walk_y, offset=.0)
        for _ in range(26):
            u, d = scene.rng.uniform(u0, u1-.5), scene.rng.uniform(d0+.1, d1-.05)
            x, z, _ = f.at(u, 0, d)
            y, a, w = scene.walk_y(x, z), scene.rng.uniform(0, pi), scene.rng.uniform(.35, .7)
            fino.face(('Foliage', scene.rng.choice(('6f8a3c', '88954a')), 'blade'), (x+cos(a)*w, z+sin(a)*w, y), (x, z, y),
                      (x, z, y+.16), (x+cos(a)*w, z+sin(a)*w, y+.16), uv=[(w, 0), (0, 0), (0, 1), (w, 1)])



def explanada(corner='w383665949', wall='w383669577'):
    """Plaza on two cleared plots, closed by the last house's party wall."""
    floor, _ = nivel(wall)
    for ref in (corner, wall):
        part = scene.part('Edificios', f'Explanada · {ref}')
        scene.sheet(part, ('Concrete', '8f8b83'), Polygon(scene.data[ref]['points']), scene.walk_y, offset=-.01)
    cesped = scene.part('Edificios', f'Mid Césped · {corner}')
    n, w = borde(corner, 'N', floor), borde(wall, 'N', floor)
    for f, ring in ((n, ((1.0, -4.2), (11.7, -6.4), (11.7, -12.2), (1.0, -12.2))), (w, ((.8, -1.2), (10.8, -1.2), (12.6, -5.6), (.8, -6.4)))):
        base = Polygon(zona(f, *ring))
        scene.sheet(cesped, ('Concrete', 'b5b2a8'), base.buffer(.14, join_style='mitre'), scene.walk_y, offset=.02)
        scene.sheet(cesped, ('Foliage', '6b8340'), base, scene.walk_y, offset=.05)
    part = scene.part('Edificios', f'Medianera pintada · {wall}')
    fino = scene.part('Edificios', f'Near Medianera pintada · {wall}')
    s = borde(wall, 'S', floor, part, fino)
    W, H, base = s.width, 4.7, scene.walk_y(*scene.data[wall]['points'][1])-floor-.6
    s.box(('Concrete', 'd8c9a8'), 0, W, base, H, -.3, 0, back=True)
    s.box(('Concrete', 'bdb096'), -.05, W+.05, H, H+.1, -.36, .06, back=True)
    # Murals are plain fields: ochre border and teal on the plaza, warm sand inside.
    back = Front(part, fino, s.at(0, 0, -.3)[:2], s.at(W, 0, -.3)[:2], floor)
    back.quad(('Concrete', 'e4e5e2'), .1, 4.9, base, H-.05, .013)
    back.quad(('Concrete', 'd9a83a'), 4.9, W-.1, .25, H-.05, .013)
    back.quad(('Concrete', '4f97a0'), 5.2, W-.4, .55, H-.4, .026)
    back.quad(('Concrete', '8b6fa8'), 7.6, 10.2, .55, H-.4, .038, fino)
    s.quad(('Concrete', 'c99c62'), 1.2, W-2.2, .6, H-.5, .013, fino)
    for i in range(9):
        s.box(('Concrete', 'f3dfa2'), 1+i*1.45, 1.1+i*1.45, 4.1-.16*(i % 3), 4.22-.16*(i % 3), .05, .15, fino, True)


# Lawn corners: house south-west, house south-east, then both on the fence line by Calle 47.
SOLAR = (-565.2, -770), (-544.1, -775.1), (-539.6, -753.4), (-560.5, -749)


def patio(ref='w383669578', wall='w383669577'):
    """Low white house with a rusted lean-to, and its railed yard to the north."""
    muro, oxido, zinc = ('Concrete', 'eae6da'), ('Metal', 'ab8163'), ('Metal', 'b9b3a6')
    reja = ('Metal', '232427')
    c = Cuerpo(ref, 'Casa del patio', [3.2], muro)
    floor = c.floor
    s = c.lado('S')
    W = s.width
    holes = [(2.2, 3.8, 1, 2.45), (5.1, 6.4, .05, 2.4), (8.6, 10.2, 1, 2.4), (11.3, 12.6, 1, 2.4), (14.3, 15.9, 1, 2.45), (17.8, 19.1, 1, 2.1)]
    s.wall(muro, 0, W, c.base, 3.2, holes, reveal=.2)
    for k, hole in enumerate(holes):
        barred = k in (0, 4)
        s.window(*hole, reveal=.2, glass=HUECO, frame=('Metal', 'f0eee6' if barred else '3d4042'), cols=6 if barred else 2, bar=.07 if barred else .045)
    s.box(('Concrete', 'cfc9ba'), 0, W, c.base, .25, 0, .05, c.mid)
    # Corrugated lean-to along the lawn, patched with rust.
    p, q, r, t = [s.at(u, y, d) for u, y, d in ((W+.3, 2.9, 1.0), (4.2, 2.9, 1.0), (4.2, 3.95, -3.2), (W+.3, 3.95, -3.2))]
    faldon(c, zinc, p, q, r, t, .3, .03)
    for u0, u1, a, b in ((6, 9, .1, .5), (10.5, 15, .45, .9), (16, 19.5, .15, .7), (12, 13.5, .05, .4)):
        pts = []
        for u, k in ((u1, a), (u0, a), (u0, b), (u1, b)):
            pts.append(s.at(u, 2.9+1.05*k+.045, 1.0-4.2*k))
        c.near.face(oxido, *pts)
    c.mid.face(('Metal', '6f6a60'), *[s.at(u, y-.05, d) for u, y, d in ((W+.3, 2.9, 1.0), (W+.3, 3.95, -3.2), (4.2, 3.95, -3.2), (4.2, 2.9, 1.0))])
    for u in (4.4, 9.5, 14.6, W):
        poste(c, *s.at(u, 0, .9)[:2], c.base, 2.85, .05, ('Metal', 'd9d6cc'), 6, c.near)
    # Uruguay side: white wall with two buttresses and downpipes.
    w = c.lado('W')
    L = w.width
    w.wall(muro, 0, L, c.base, 3.2)
    w.box(muro, 0, L, 3.2, 4.1, -.25, 0, c.core, True)
    for u in (4.6, 7.6, 10.6):
        lo = [w.at(a, c.base, d) for a, d in ((u+.35, 0), (u, 0), (u, .75), (u+.35, .75))]
        hi = [w.at(a, 3.6, d) for a, d in ((u+.35, 0), (u, 0), (u, .12), (u+.35, .12))]
        c.mid.solid(muro, lo, hi)
    c.near.tube(('Metal', 'c9c9c4'), [w.at(9.2, c.base, .08), w.at(9.2, 3.9, .08)], .05, 6)
    w.box(('Concrete', 'bcb9b0'), 0, L, c.base, .1, 0, .14, c.mid)
    w.quad(('Concrete', '5b6fa8'), .5, 3.4, 1.6, 3.6, .013, c.near)
    c.cerrar()
    c._top(c.roof, c.shape, floor+3.2)
    n = c.edges[c.lados('N')[0]]
    n.box(('Concrete', 'd98b3a'), 3.5, 6.1, 3.2, 4.3, -2.2, -1.7, c.mid, True)
    # Yard wall on the building line between this house and the painted wall.
    a, b = scene.data[ref]['points'][0], scene.data[wall]['points'][1]
    part = scene.part('Edificios', f'Mid Muro del patio · {ref}')
    fino = scene.part('Edificios', f'Near Muro del patio · {ref}')
    y = Front(part, fino, shift(a, axis(a, b), .05), shift(b, axis(b, a), .05), floor)
    base = min(scene.walk_y(*a), scene.walk_y(*b))-floor-.5
    y.box(('Concrete', 'efeeea'), 0, y.width, base, 1.1, -.2, 0, back=True)
    y.box(('Concrete', 'c9c7bf'), 0, y.width, 1.1, 1.16, -.23, .03, back=True)
    y.railing(reja, .05, y.width-.05, 1.16, 1.05, -.12, .14)
    for k in range(5):
        u = .05+k*(y.width-.16)/4
        y.box(reja, u, u+.07, 1.16, 2.3, -.13, -.06, fino, True)
    # Bar fence on a rubble base around the lawn towards Calle 47.
    piedras, cal = ('Concrete', '6a5d4e'), ('Concrete', 'a79c8a')
    for p, q in ((SOLAR[0], SOLAR[3]), (SOLAR[3], SOLAR[2])):
        f = Front(part, fino, q, p, floor)
        m = round(f.width/3)
        for i in range(m):
            u, v = i*f.width/m, (i+1)*f.width/m
            suelo = [scene.walk_y(*f.at(x, 0, 0)[:2])-floor for x in (u, v)]
            lo, hi = min(suelo)-.25, max(suelo)+.62
            f.box(cal, u, v, lo, hi, -.18, .18, part, True)
            for _ in range(16):
                w, h = scene.rng.uniform(.28, .6), scene.rng.uniform(.18, .34)
                x, z = scene.rng.uniform(u+.03, v-w-.03), scene.rng.uniform(lo+.27, hi-h-.02)
                tint = 'Concrete', shade(piedras[1], scene.rng.choice((.7, .85, 1, 1.2)))
                f.shape(tint, [(x+w, z+h*.2), (x+w*.45, z), (x, z+h*.35), (x+w*.2, z+h), (x+w*.85, z+h*.9)], .193, fino)
            for y0 in (hi+.12, hi+1.05):
                f.box(reja, u, v, y0, y0+.04, -.02, .02, part if y0 > hi+1 else fino, True)
            f.box(reja, u-.035, u+.035, hi, hi+1.3, -.035, .035, part, True)
            n = round((v-u)/.13)
            for j in range(1, n):
                x = u+(v-u)*j/n
                f.quad(reja, x-.011, x+.011, hi, hi+1.2, .024, fino)


def construir():
    galeria()
    despacho()
    estacionamiento()
    asador()
    enredadera()
    celosia()
    brasas()
    club()
    franjas()
    letrero()
    balaustres()
    tejas()
    terrazas()
    lote()
    explanada()
    patio()


if __name__ == '__main__':
    construir()
    scene.build('Sixteen plots on Calle Uruguay and Calles 47 to 49 Este, Bella Vista, plus the office parking deck (w383662612). '
            'Mapped outlines, heights and details estimated from open photos. Three plots are open ground since their houses went.')
