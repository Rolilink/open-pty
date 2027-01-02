# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Frentes de las calles 47, 48 y 49 Este junto a Calle Uruguay.

Measured: the 22 building outlines, the two tower outlines inside w383649417
and the storey or height tags come from OpenStreetMap. Estimated: every bay,
opening, depth, sill and colour is read by eye from open Mapillary captures of
2024 and 2026, and so are the heights of untagged buildings. Walls that no
capture shows carry a quiet window rhythm. Signs are blank panels and murals
are plain colour fields.

Three mapped houses are gone in the 2024 captures. w383665948 and w383665947
are an open lot behind a mesh fence, and w383665946 is the gateway of an empty paved lot.
In w146803171 and w387006637 the street end of the outline is a yard, so the
body starts behind it.
"""
from math import atan2, cos, dist, hypot, pi, radians, sin, tau
from pathlib import Path
import sys

from shapely import Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, shift
from street_fronts import Building, Front, shade

scene = Scene(__file__, 4749)
BLANCO, NEGRO = ('Concrete', 'eceeeb'), ('Metal', '2b2c2e')
VIDRIO, HUECO = ('Glass', '33444a'), ('Glass', '1d2325')
MARCO, ALUMINIO = ('Metal', 'd9dcda'), ('Metal', '8d9294')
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

    def cara(self, bearing, width=None):
        """Front that looks to a compass bearing, the widest or the one nearest a width."""
        n = sin(radians(bearing)), -cos(radians(bearing))
        found = [i for i, f in enumerate(self.edges) if f.n[0]*n[0]+f.n[1]*n[1] > .96]
        return self.front(max(found, key=lambda i: self.edges[i].width) if width is None else
                          min(found, key=lambda i: abs(self.edges[i].width-width)))

    def quedan(self):
        """Fronts not described yet."""
        return [self.front(i) for i in range(len(self.edges)) if i not in self.done]


def nivel(ref, lift=0):
    """Shared floor of a mapped outline."""
    heights = [scene.walk_y(*p) for p in scene.data[ref]['points']]
    return (min(heights)+max(heights))/2+lift


def borde(ref, bearing, floor, part=None, near=None, points=None):
    """Front on a mapped edge, for plots that carry several volumes."""
    n = sin(radians(bearing)), -cos(radians(bearing))
    ring = list(orient(Polygon(points or scene.data[ref]['points']), 1).exterior.coords)
    fronts = [Front(part, near, p, q, floor) for p, q in zip(ring, ring[1:])]
    return max((f for f in fronts if f.n[0]*n[0]+f.n[1]*n[1] > .96), key=lambda f: f.width)


def zona(f, *points):
    """Plan points from (u, d) pairs on a front."""
    return [f.at(u, 0, d)[:2] for u, d in points]


def cota(f, u, d=0):
    """Sidewalk height under a point of a front, over its floor."""
    return scene.walk_y(*f.at(u, 0, d)[:2])-f.floor


def prisma(part, color, points, lo, hi):
    ring = list(orient(Polygon(points).simplify(.002), 1).exterior.coords)[:-1]
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def patio(ref, name, points, color='8f8b83', offset=-.02, lejos=True):
    """Paved yard inside a mapped outline."""
    scene.sheet(scene.part('Edificios', f'{"" if lejos else "Mid "}{name} · {ref}'), ('Concrete', color), Polygon(points), scene.walk_y, offset=offset)


def curvo(u0, u1, depth, r, left=True, right=True, n=3):
    """Balcony outline with rounded outer corners, as (u, d) pairs."""
    arc = [(sin(pi/2*i/n), cos(pi/2*i/n)) for i in range(n+1)]
    return ([(u0, 0)]+([(u0+r-r*c, depth-r+r*s) for s, c in arc] if left else [(u0, depth)]) +
            ([(u1-r+r*s, depth-r+r*c) for s, c in arc] if right else [(u1, depth)])+[(u1, 0)])


def cinta(part, f, color, line, y0, y1):
    """Upright strip along (u, d) points, left to right."""
    for (a, b), (c, d) in zip(line, line[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(c, y0, d), f.at(a, y0, b), f.at(a, y1, b), f.at(c, y1, d))


def faja(part, f, color, line, y0, y1, t=.12, piso=.16, dentro=True):
    """Solid parapet along a balcony outline with its slab."""
    inner = []
    for i, (u, d) in enumerate(line):
        if i in (0, len(line)-1):
            inner.append((u+(t if not i else -t), d))
            continue
        (a, b), (c, e) = line[i-1], line[i+1]
        p, q = ((u-a), (d-b)), ((c-u), (e-d))
        p, q = [(v[0]/hypot(*v), v[1]/hypot(*v)) for v in (p, q)]
        n = p[1]+q[1], -p[0]-q[0]
        k = t/max(.5, (1+p[0]*q[0]+p[1]*q[1]))
        inner.append((u+n[0]*k, d+n[1]*k))
    cinta(part, f, color, line, y0, y1)
    part.face(color, *[f.at(u, y0, d) for u, d in line])
    for (a, b), (c, d), (e, g), (h, i) in zip(line, line[1:], inner, inner[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(a, y1, b), f.at(e, y1, g), f.at(h, y1, i), f.at(c, y1, d))
            if dentro:
                part.face(color, f.at(e, y0+piso, g), f.at(h, y0+piso, i), f.at(h, y1, i), f.at(e, y1, g))
    if dentro:
        part.face(color, *[f.at(u, y0+piso, d) for u, d in reversed(inner)])


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True):
    """Front, top, underside and ends of a projecting band."""
    part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    f.quad(color, u0, u1, y0, y1, d1, part)
    if lados:
        part.face(color, f.at(u0, y0, d1), f.at(u0, y0, d0), f.at(u0, y1, d0), f.at(u0, y1, d1))
        part.face(color, f.at(u1, y0, d0), f.at(u1, y0, d1), f.at(u1, y1, d1), f.at(u1, y1, d0))


def pilas(b, f, color, y0, y1, pisos, pilas, reveal=.22, d=0, marco=MARCO, hasta=99, u0=0, u1=None, huecos=(), vidrio=VIDRIO):
    """Wall with window stacks. Each stack is one tall recess in the far mesh and
    Mid spandrels close it between the storeys, as flat strips above `hasta`. pilas: (u0, u1, sill, head[, cols[, spandrel]])."""
    u1 = f.width if u1 is None else u1
    first, last = pisos[0], pisos[-1]
    tall = [(p[0], p[1], first[0]+p[2], last[0]+p[3]) for p in pilas]
    f.wall(color, u0, u1, y0, y1, tall+list(huecos), d, reveal)
    for p, h in zip(pilas, tall):
        cols, tono = (list(p[4:])+[None, None])[:2]
        f.quad(vidrio, *h, d-reveal)
        for (a, _), (c, _) in zip(pisos, pisos[1:]):
            if a < hasta:
                banda(b.mid, f, tono or color, h[0], h[1], a+p[3], c+p[2], d-reveal, d, False)
            else:
                f.quad(tono or color, h[0], h[1], a+p[3], c+p[2], d, b.mid)
        for a, _ in pisos:
            if a < hasta and marco:
                for i in range((cols or 2)+1):
                    u = min(h[1]-.05, max(h[0], h[0]+(h[1]-h[0])*i/(cols or 2)-.025))
                    f.quad(marco, u, u+.05, a+p[2], a+p[3], d-reveal+.03, b.near)
                f.quad(marco, h[0], h[1], a+p[2], a+p[2]+.05, d-reveal+.034, b.near)


def azotea(b, parapet=.9, caja=None, tanque=False):
    """Roof with parapet and machine room. caja: (u0, u1, d0, d1, height) on the first front."""
    b.finish(parapet, windows=False, units=2)
    if caja:
        f = b.edges[0]
        u0, u1, d0, d1, h = caja
        prisma(b.core, b.wall, zona(f, (u0, d0), (u1, d0), (u1, d1), (u0, d1)), b.floor+b.height, b.floor+b.height+h)
        prisma(b.mid, ('Concrete', shade(b.wall[1], .8)), zona(f, (u0-.25, d0+.25), (u1+.25, d0+.25), (u1+.25, d1-.25), (u0-.25, d1-.25)),
               b.floor+b.height+h, b.floor+b.height+h+.18)


def tirante(part, color, f, a, b, d, r=.035, d2=None):
    """Slender member between two (u, y) points of a front."""
    part.tube(color, [f.at(*a, d), f.at(*b, d if d2 is None else d2)], r, 4)


def cilindro(part, color, p, q, r, sides=12):
    part.tube(color, [p, q], r, sides)


def poste(b, f, u, d, y0, y1, r, color, sides=8, part=None):
    p = f.at(u, 0, d)[:2]
    (part or b.mid).post(color, p, p, f.floor+y0, f.floor+y1, r, r, sides)


def muro(b, f, color, u0, u1, d0, d1, high, tramo=4, part=None, cap=None):
    """Garden wall whose top steps down with the sidewalk."""
    n = max(1, round((u1-u0)/tramo))
    for i in range(n):
        a, c = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        y = [cota(f, u, d1) for u in (a, c)]
        f.box(color, a, c, min(y)-.15, max(y)+high, d0, d1, part or b.mid, True)
        if cap:
            f.box(cap, a, c, max(y)+high, max(y)+high+.07, d0-.05, d1+.05, part or b.mid, True)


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


def toldo(b, f, color, line_in, line_out, y0, y1, fleco=.25, paso=.36):
    """Canvas awning between two lines of (u, d) points, left to right."""
    lo, hi = f.floor+y1, f.floor+y0
    under = (color[0], shade(color[1], .72))
    inner, outer = zona(f, *line_in), zona(f, *line_out)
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


def pisos(y0, high, n):
    return [(y0+i*high, y0+(i+1)*high) for i in range(n)]


# Calle 47 ------------------------------------------------------------------
def torre_curva(ref='w146803724'):
    """Twenty-three storeys of rounded parapet bands with a finned stair on the corner."""
    name, arena, sombra = 'Torre de bandas curvas', ('Concrete', 'c6b7a8'), ('Concrete', '5d564f')
    azul, blanco = ('Glass', '45586a'), ('Concrete', 'dcdad4')
    floor = nivel(ref)
    n, c, w = (borde(ref, k, floor) for k in (354, 307, 256))
    ring = zona(n, (23.58, -1.7), (4.2, -1.7))
    tail = [(-725.5, -774.55), (-730.31, -772.87), (-735.03, -766.71), (-733.61, -758.08)]
    ring += tail+zona(w, (21.37, -1.5), (-1.21, -1.5))
    t = Cuerpo(ref, name, [66.1], arena, ring, y=2.9, floor=floor, soffit=('Concrete', 'a89c8f'))
    base = Cuerpo(ref, 'Planta libre '+name, [2.9], ('Concrete', '9d8f80'),
                  list(Polygon(ring).buffer(-3.2, join_style='mitre').exterior.coords)[:-1], floor=floor)
    for f in base.quedan():
        f.wall(base.wall, 0, f.width, base.base, 2.9)
    rows, high = pisos(5.25, 3.04, 20), 3.04
    # North: open balconies, then glazed galleries that turn the corner.
    f = t.cara(354)
    W = f.width
    puertas = [(1.3, 2.9), (3.5, 5)]
    f.wall(arena, 0, W, 4.9, 66.1, [(*p, 4.9, 66.1) for p in puertas], reveal=.5)
    for p, q in puertas:
        f.quad(VIDRIO, p, q, 4.9, 66.1, -.5)
        for y, _ in rows:
            if y > 24:
                f.quad(arena, p, q, y+2.45, min(66.1, y+high), 0, t.mid)
            else:
                banda(t.mid, f, arena, p, q, y+2.45, y+high, -.5, 0, False)
                f.quad(MARCO, (p+q)/2-.03, (p+q)/2+.03, y, y+2.45, -.46, t.near)
    f.quad(sombra, 0, 17.2, 0, 4.9)
    f.quad(arena, 17.2, W, 0, 4.9)
    gal, gal2 = (curvo(5.7, 17.4, 1.75, 1.7, left=False, n=k) for k in (3, 2))
    hojas = [(u-(.1 if u > 15 else 0), max(0, d-.1)) for u, d in gal2]
    cinta(t.core, f, azul, hojas, 4.95, 66.1)
    for i, (y, _) in enumerate(rows):
        faja(t.mid, f, arena, gal if y < 24 else gal2, y-.35, y+1, dentro=False)
        bal = curvo(.9, 5.6, 1.3, 1.2, right=False, n=3 if y < 24 else 2)
        faja(t.mid, f, arena, bal, y-.3, y+.55)
        if y < 30:
            cinta(t.near, f, ('Metal', '6d655c'), bal, y+.95, y+1)
            for u in [5.9+.95*k for k in range(11)]:
                f.quad(MARCO, u, u+.07, y+1, y+high-.35, 1.68, t.near)
            for p, q in zip(hojas[2:], hojas[3:]):
                cinta(t.near, f, MARCO, [(q[0]-.02, q[1]+.05), (q[0]+.05, q[1]+.02)], y+1, y+high-.35)
            if i in (0, 2, 3, 6):
                f.quad(azul, 6, 12.6, y-.02, y+1.02, 1.765, t.near)
                for k in range(5):
                    f.quad(MARCO, 6+1.64*k, 6.06+1.64*k, y, y+1, 1.78, t.near)
    # Two parking decks run past the tower to the east end of the plot.
    for y in (.3, 2.8):
        faja(t.mid, f, arena, curvo(-4.2, 17.4, 1.95, 1.7, left=False), y, y+1.4)
        borde(ref, 79, t.floor).box(arena, 0, 12.5, y, y+1.4, -.15, 0, t.mid, True)
    e = borde(ref, 79, t.floor)
    prisma(t.core, sombra, zona(e, (.3, -3.9), (.3, -.5), (10.8, -.5), (10.8, -3.9)), t.floor, t.floor+4.1)
    # Corner: blank wall, then the stair behind upright fins.
    f = t.cara(307)
    W = f.width
    f.wall(arena, 0, W, 0, 66.1, [(3.8, 7.1, 1.5, 64.6)], reveal=.55)
    f.quad(('Concrete', '332a25'), 3.8, 7.1, 1.5, 64.6, -.55)
    for u in (3.45, 7.1):
        f.box(blanco, u, u+.35, 1.4, 66.1, 0, .4)
    for i in range(12):
        u = 3.9+i*.27
        cinta(t.mid, f, ('Concrete', 'b3a89b'), [(u, -.25), (u, .05), (u+.08, .05), (u+.08, -.25)], 1.5, 64.6)
    for y in range(0, 24):
        f.quad(('Concrete', '231d1a'), 3.8, 7.1, 1.7+y*.75, 1.82+y*.75, -.535, t.near)
    for y in range(20):
        banda(t.mid, f, ('Concrete', '54483e'), 3.8, 7.1, 3.4+y*3.04, 3.75+y*3.04, -.55, -.3, False)
    f.box(blanco, 2.2, 6.3, .45, 1.4, 0, 2.3, t.core, True)
    f.box(blanco, 6.3, 8.9, .75, 1.35, 0, 1.9, t.mid, True)
    # West: rounded balconies that start beside the stair and turn the corner.
    w1 = t.cara(256)
    pilas(t, w1, arena, 2.9, 66.1, rows, [(1.2, 6.2, 0, 2.5, 3), (9.6, 11.4, .95, 2.35), (13.6, 15.6, .95, 2.35), (18.4, 20.2, .95, 2.35)], hasta=14)
    w1.quad(sombra, 0, w1.width, 0, 2.9)
    def en(u, d):
        x, z, _ = w1.at(u, 0, d)
        return (x-f.p[0])*f.a[0]+(z-f.p[1])*f.a[1], (x-f.p[0])*f.n[0]+(z-f.p[1])*f.n[1]
    vueltas = [curvo(7.55, 20, 1.45, 1.4, right=False, n=k)[:-2]+[(f.width+.69, 1.45)]+
               [en(u, d) for u, d in curvo(-2, 7.6, 1.45, 1.4, left=False, n=m)[2:]] for k, m in ((4, 3), (2, 2))]
    for y, _ in [(.35, 0), (2.8, 0), *rows]:
        faja(t.mid, f, arena, vueltas[y > 20], y-.3, y+.95)
    f = t.cara(79)
    pilas(t, f, arena, 4.9, 66.1, rows, [(2.2, 4, .95, 2.35), (7, 8.8, .95, 2.35)], hasta=14)
    f.quad(sombra, 0, f.width, 0, 4.9)
    for f in t.quedan():
        k = max(1, int(f.width//3.6))
        pilas(t, f, arena, 2.9, 66.1, rows, [((i+.5)*f.width/k-.8, (i+.5)*f.width/k+.8, .95, 2.35) for i in range(k)], hasta=10)
        f.quad(sombra, 0, f.width, 0, 2.9)
    for f, us in ((n, (.5, 4.9, 9.4, 13.8, 18.2, 21.4)), (w, (1, 6, 11, 16, 20.6))):
        for u in us:
            f.box(arena, u-.35, u+.35, cota(f, u)-.4, 2.9, -.9, -.2, base.mid, True)
    for u in (1.1, 4.9, 9.4):
        c.box(arena, u-.35, u+.35, cota(c, u)-.4, 3.25, -.4, .3, base.mid, True)
    c.box(('Concrete', 'd8c7b2'), 1.6, 4.4, cota(c, 3)-.3, 2.1, -2.6, -2.4, base.mid, True)
    azotea(t, 1, None)
    prisma(t.core, arena, zona(t.cara(307), (4, -2), (12, -2), (12, -9), (4, -9)), t.floor+66.1, t.floor+69.2)


def casa_azul(ref='w146803723'):
    """White two-storey residence behind a royal blue wall and a tall hedge."""
    name, blanco, azul = 'Casa del muro azul', ('Concrete', 'e6e8e6'), ('Concrete', '1f4fc0')
    floor = nivel(ref)
    s = borde(ref, 166, floor)
    ring = zona(s, (12.5, 0), (0, 0), (0, -20.31), (12.5, -20.31))
    bajo = zona(s, (26, -6), (12.5, -6), (12.5, -20.31), (26, -20.31))
    marco, teja = ('Metal', '35518f'), ('Concrete', '4a4d50')
    b = Cuerpo(ref, name, [3.1, 3.1], blanco, ring, floor=floor)
    ala = Cuerpo(ref, 'Ala baja '+name, [3.3], blanco, bajo, floor=floor)
    patio(ref, 'Jardín', zona(s, (35.33, 0), (12.5, 0), (12.5, -6), (26, -6), (26, -20.31), (35.33, -20.31)), '77786f')
    for f, holes in ((ala.cara(166), [(1.5, 3.5, .9, 2.4), (5, 6.6, 0, 2.3), (8.5, 11, .9, 2.4)]), (ala.cara(76), [(3, 5, .9, 2.4), (9, 11, .9, 2.4)])):
        f.wall(blanco, 0, f.width, ala.base, 3.3, holes)
        for h in holes:
            f.window(*h, frame=marco)
    for f in ala.quedan():
        f.wall(blanco, 0, f.width, ala.base, 3.3)
    tejado(ala, bajo, 3.3, 1.1, teja, .7, .5, paso=.8)
    f = b.cara(166)
    W, H = f.width, b.height
    altas, bajas = [(1.2, 2.9, 4, 5.5), (5, 6.7, 4, 5.5), (9, 10.7, 4, 5.5)], [(.6, 7, .9, 2.5), (8.6, 10.6, 0, 2.5)]
    f.wall(blanco, 0, W, 3.1, H, altas)
    for h in altas:
        f.window(*h, frame=marco, cols=2, rows=2)
        f.box(marco, h[0]-.08, h[1]+.08, h[2]-.16, h[2], 0, .09, b.mid)
    f.wall(('Concrete', '3c4044'), 0, W, b.base, 3.1, bajas, reveal=.3)
    for h in bajas:
        f.quad(HUECO, *h, -.3)
    f.box(blanco, -.1, W+.1, 2.95, 3.12, 0, .35)
    f.wedge(('Metal', '3a3e41'), 0, 9, 3, 2.75, .35, 1.6, .06, b.mid)
    for g, us in ((b.cara(76), (2.5, 7, 11.5, 16)), (b.cara(256), (2.5, 7, 11.5, 16)), (b.cara(346), (2, 7.5))):
        holes = [(u, u+1.6, 4, 5.4) for u in us]
        g.wall(blanco, 0, g.width, b.base, H, holes)
        for h in holes:
            g.window(*h, frame=marco)
    tejado(b, ring, H, 1.5, teja, .8, .5, paso=.8)
    # Street wall with raised courses, a ribbed gate and a mesh fence above it.
    f = s
    puerta = 9.3, 14.3
    for u0, u1, k in ((-.3, puerta[0], 2), (puerta[1], 19.8, 2)):
        muro(b, f, azul, u0, u1, 2.05, 2.25, 2.4, 5, b.core)
        for i in range(1, 6):
            for j in range(k):
                p, q = u0+(u1-u0)*j/k, u0+(u1-u0)*(j+1)/k
                top = max(cota(f, p, 2.25), cota(f, q, 2.25))+2.4
                f.quad(('Concrete', '173d99'), p, q, top-.4*i-.02, top-.4*i+.02, 2.262, b.near)
    y = max(cota(f, puerta[0], 2.2), cota(f, puerta[1], 2.2))
    f.box(('Metal', '1b46ae'), *puerta, y+.08, y+2.3, 2.08, 2.14, b.core, True)
    for i in range(33):
        f.quad(('Metal', '16398f'), puerta[0]+.08+i*.148, puerta[0]+.13+i*.148, y+.1, y+2.25, 2.155, b.near)
    for h in (.5, 1.6):
        f.box(('Metal', '1b46ae'), *puerta, y+h, y+h+.07, 2.14, 2.2, b.near, True)
    malla, y = ('Metal', 'b4baba'), cota(f, 10, 2.1)+2.3
    for u in (0, 4.7, 9.3, 14.3, 19.7):
        poste(b, f, u, 2.12, y-.2, y+2.3, .035, malla, 5)
    for h in (1.1, 2.25):
        tirante(b.mid, malla, f, (0, y+h), (19.7, y+h), 2.12, .018)
    for i in range(42):
        u = i*.45
        f.shape(malla, [(u+1.06, y+2.25), (u+.01, y+.1), (u, y+.1), (u+1.05, y+2.25)], 2.13, b.near)
        f.shape(malla, [(u+.01, y+2.25), (u+1.06, y+.1), (u+1.05, y+.1), (u, y+2.25)], 2.115, b.near)
    for u0, u1 in ((19.8, 25), (25, 30), (30, 35.2)):
        seto(b, f, u0, u1, min(cota(f, u0, 2), cota(f, u1, 2))-.1, 3.9+scene.rng.uniform(-.3, .3), .9, 2.2,
             ('2f4a26', '274020', '3c5a2c'), 1.25)


def bloque_blanco(ref='w146803171'):
    """White clinic-like block behind two grey tanks, with an open steel stair on its corner."""
    name, blanco, gris = 'Bloque de la escalera', ('Concrete', 'e3e4e3'), ('Metal', '9aa0a3')
    floor = nivel(ref)
    n = borde(ref, 347, floor)
    pts = scene.data[ref]['points']
    south = sorted(pts[:4], key=lambda p: -p[1])[:2]
    south.sort(key=lambda p: p[0])
    ring = zona(n, (18.75, -8), (0, -8))+[south[1], south[0]]
    b = Cuerpo(ref, name, [5.9]+[3.2]*6, blanco, ring, floor=floor)
    H = b.height
    patio(ref, 'Patio de los tanques', zona(n, (0, 0), (18.75, 0), (18.75, -8), (0, -8)), '8a8884')
    oscuro, tira = ('Concrete', '55585b'), ('Glass', '4b565a')
    # North wall: strip windows, a chamfered lower bay and the white box on top.
    f = b.cara(347)
    W = f.width
    tiras = [(2.6, 5, 11.2, 11.8), (14.6, 17.8, 13.4, 14.1), (14.6, 17.8, 16.8, 17.5), (.9, 2.1, 16, 18), (5.4, 7.6, 9.2, 9.8)]
    f.wall(blanco, 0, W, 5, H, tiras)
    for h in tiras:
        f.window(*h, cols=4 if h[1]-h[0] > 2 else 2, glass=tira, frame=ALUMINIO)
    f.wall(('Concrete', 'c3c7c9'), 0, W, b.base, 5, [(10, 11.8, 2.6, 4.85)], reveal=.2)
    f.quad(('Metal', '565c60'), 10, 11.8, 2.6, 4.85, -.2)
    bay = [(9.3, 0), (12.6, 2.7), (W, 2.7), (W, 0)]
    cinta(b.core, f, blanco, bay, 5.75, 12.6)
    b.core.face(('Concrete', '4d5053'), *[f.at(u, 5.75, d) for u, d in bay])
    b.core.face(blanco, *[f.at(u, 12.6, d) for u, d in reversed(bay)])
    for (a, c), (e, g), y in (((10, .57), (11.9, 2.13), 8.3), ((14.4, 2.7), (17.2, 2.7), 7.6), ((14.4, 2.7), (17.2, 2.7), 10.6)):
        k = [(a+(e-a)*i/4, c+(g-c)*i/4+.03) for i in range(5)]
        cinta(b.mid, f, tira, [k[0], k[-1]], y, y+.62)
        for (p, q), (v, w) in zip(k, k[1:]):
            cinta(b.near, f, ALUMINIO, [(p, q+.02), (p+(v-p)*.07, q+(w-q)*.07+.02)], y, y+.62)
        cinta(b.near, f, ALUMINIO, [(k[0][0], k[0][1]+.02), (k[-1][0], k[-1][1]+.02)], y-.05, y)
    f.quad(('Concrete', 'c3c5c4'), 12.64, 12.72, 5.75, 12.6, 2.712, b.near)
    f.box(('Concrete', 'd4d6d5'), 9.6, W+.1, 4.95, 5.12, 0, 3.7, b.core, True)
    # Steep ramp to the raised door, its sloped wall, the basement hatch and the vent wall.
    suelo = lambda u: cota(f, u, 7.4)
    b.mid.face(('Concrete', '7f7f7c'), f.at(11.9, suelo(11.9), 7.6), f.at(9.9, suelo(9.9), 7.6), f.at(9.9, 2.58, .8), f.at(11.9, 2.58, .8))
    b.mid.face(('Concrete', '7f7f7c'), f.at(11.9, 2.58, .8), f.at(9.9, 2.58, .8), f.at(9.9, 2.58, 0), f.at(11.9, 2.58, 0))
    b.mid.face(('Concrete', 'b4b6b5'), f.at(9.9, suelo(9.9), 7.6), f.at(9.9, 0, 0), f.at(9.9, 2.58, 0), f.at(9.9, 2.58, .8))
    for u in (11.9,):
        y = suelo(u)
        b.mid.solid(blanco, [f.at(a, v, d) for a, v, d in ((u, -.6, .1), (u+.2, -.6, .1), (u+.2, y-.3, 7.2), (u, y-.3, 7.2))],
                    [f.at(a, v, d) for a, v, d in ((u, 3.55, .1), (u+.2, 3.55, .1), (u+.2, y+.8, 7.2), (u, y+.8, 7.2))])
        b.near.tube(NEGRO, [f.at(u+.1, 3.6, .1), f.at(u+.1, y+.85, 7.2)], .08, 5)
    f.box(('Concrete', 'dfe1e1'), 13.5, W, -1, 3.5, 4.1, 4.3, b.core, True)
    f.box(('Concrete', 'dfe1e1'), 12.1, 13.5, 2.45, 3.5, 4.1, 4.3, b.mid, True)
    f.box(HUECO, 12.1, 13.5, -1, 2.45, 3.6, 3.75, b.mid, True)
    f.box(NEGRO, 12.1, 13.55, 2.4, 2.52, 4.0, 4.4, b.mid, True)
    f.box(NEGRO, 13.43, 13.55, -1, 2.4, 4.0, 4.4, b.mid, True)
    f.box(('Concrete', '75797b'), 14, 16.6, 2.1, 3.05, 4.3, 4.33, b.mid)
    for i in range(5):
        for j in range(7):
            u, y = 14.06+j*.36+(.12 if i % 2 else 0), 2.15+i*.18
            f.quad(blanco, u, min(16.55, u+.24), y, y+.1, 4.345, b.near)
    f.wedge(('Metal', '6f7679'), 12.3, W+.2, 4.5, 3.6, 3.7, 5, .1, b.mid)
    f.quad(('Glass', 'e8eef0'), 12.9, 14.1, 3.72, 3.8, 3.72, b.near)
    # Two horizontal tanks on cradles inside a chain-link fence.
    acero = ('Metal', 'a4aaac')
    for u in (4.3, 7.95):
        for d in (1.6, 4.8):
            f.box(('Concrete', '7c7f80'), u-1.1, u+1.1, cota(f, u, d)-.2, 2.9, d, d+.5, b.mid, True)
        p = [f.at(u, 3.55, d) for d in (1.2, 1.5, 6.3, 6.6)]
        b.mid.tube(acero, p, [1.15, 1.52, 1.52, 1.15], 14)
        b.near.tube(MARCO, [f.at(u, 5, 5.8), f.at(u, 5.35, 5.8)], .07, 6)
    for u0, u1 in ((2.2, 4.6), (4.6, 7), (7, 9.5)):
        y = max(cota(f, u0, 7), cota(f, u1, 7))
        for h in (.3, 1.6, 2.9):
            tirante(b.mid, gris, f, (u0, y+h), (u1, y+h), 7.2, .03)
        f.box(('Concrete', '9b9d9c'), u0, u1, cota(f, u0, 7.2)-.4, y+.28, 7.1, 7.3, b.mid, True)
        for u in (u0, u1):
            tirante(b.mid, gris, f, (u, y-.3), (u, y+2.95), 7.2, .035)
        for k in range(9):
            a = u0+(u1-u0)*k/9
            for s in (1, -1):
                v = min(u1, max(u0, a+s*1.35))
                if abs(v-a) > .1:
                    h, k0, k1 = y+.3+abs(v-a)*1.9, min(a, v), max(a, v)
                    f.shape(gris, [(k1+.008, h if s > 0 else y+.3), (k0+.008, y+.3 if s > 0 else h), (k0-.008, y+.3 if s > 0 else h), (k1-.008, h if s > 0 else y+.3)], 7.2+s*.008, b.near)
    # Open steel stair.
    hierro = ('Metal', '7d8487')
    for u0, u1, y in ((-.2, 7.4, 8.4), (1, 6.8, 15.4)):
        f.box(hierro, u0, u1, y-.16, y, .05, 1.9, b.mid, True)
        f.railing(hierro, u0, u1, y, 1.05, 1.85, .22)
        f.box(hierro, u0, u1, y+1, y+1.05, 1.85, 1.9, b.mid, True)
        f.box(hierro, u0, u0+.05, y+1, y+1.05, .05, 1.85, b.mid, True)
    for s in (.55, 1.45):
        b.mid.solid(hierro, [f.at(u, y, d) for u, y, d in ((6.6, 8.35, s), (6.6, 8.35, s+.08), (1.6, 15.15, s+.08), (1.6, 15.15, s))],
                    [f.at(u, y, d) for u, y, d in ((6.6, 8.65, s), (6.6, 8.65, s+.08), (1.6, 15.45, s+.08), (1.6, 15.45, s))])
    for i in range(30):
        k = (i+.5)/30
        f.box(('Metal', '5d6467'), 6.6-5*k-.14, 6.6-5*k+.14, 8.47+6.8*k, 8.52+6.8*k, .6, 1.5, b.near, True)
    for s in (.58, 1.5):
        tirante(b.mid, hierro, f, (6.6, 9.5), (1.6, 16.3), s, .03)
    for u in (.3, 7):
        f.box(hierro, u, u+.18, -.5, 15.3, 1.66, 1.84, b.mid, True)
    # White box on the top floors with a glazed lantern and lean-to roofs.
    u0, u1, d1 = 5.2, 13.2, 2.9
    f.box(('Concrete', 'eceded'), u0, u1, 13.5, 19.3, 0, d1, b.core)
    for u in (6.3, 8.6):
        f.box(ALUMINIO, u, u+.95, 16.2, 16.75, d1, d1+.03, b.near)
        f.quad(VIDRIO, u+.06, u+.89, 16.26, 16.69, d1+.045, b.near)
    f.quad(('Concrete', 'c8cac9'), u0, u1, 15.4, 15.45, d1+.012, b.near)
    f.box(('Glass', '8fa0a5'), u0+.1, u1-.1, 19.3, 21.9, 0, d1-.1, b.core)
    for i in range(17):
        f.box(MARCO, u0+.06+i*.485, u0+.13+i*.485, 19.3, 21.9, d1-.1, d1-.03, b.near)
    f.wedge(('Metal', '8b8578'), u0-.3, u1+.5, 23.2, 21.95, -.5, d1+1, .12, b.core)
    for u in (u0, u1):
        tirante(b.near, hierro, f, (u, 20.2), (u, 21.95), d1, .04, d1+.8)
    f.wedge(('Metal', '8b8578'), 13.2, W+.3, 20.2, 19, 0, 1.9, .1, b.mid)
    f.box(('Concrete', 'eceded'), 13.2, W, 13.9, 15.3, 0, 1.5, b.mid)
    # East wall: dark recessed base, big windows near the corner, strips and galleries above.
    f = b.cara(77)
    W = f.width
    f.wall(oscuro, 0, W, b.base, 5.5, [(.8, W-3, 1.2, 4.9)], reveal=.5)
    f.quad(HUECO, .8, W-3, 1.2, 4.9, -.5)
    f.quad(('Concrete', '8d9192'), W-3, W, b.base, 5.5, .012, b.mid)
    grandes = [(W-10.3, W-6.6, 7.1, 9.5), (W-5.6, W-1.9, 7.1, 9.5)]
    bajos, altos = [(.8, W-.8, 12, 12.75)], [(.8, W-4, y, y+1.75) for y in (14.6, 17.8, 21)]
    f.wall(blanco, 0, W, 5.5, H, grandes+bajos+altos, reveal=.45)
    for h in grandes:
        f.window(*h, reveal=.25, cols=5, rows=1, glass=('Glass', '5d6866'), frame=ALUMINIO)
    for h in bajos+altos:
        f.quad(HUECO, *h, -.45)
        for i in range(1, int((h[1]-h[0])/3.7)+1):
            f.box(blanco, h[0]+i*3.7-.3, h[0]+i*3.7+.2, *h[2:], -.44, 0, b.mid)
    for y in (5.5, 13.9, 17.1, 20.3):
        f.box(('Concrete', 'd6d7d5'), 0, W, y, y+.18, 0, .22, b.mid)
    for i in range(9):
        f.box(('Concrete', '9da0a0'), 1.5+i*3.7, 1.85+i*3.7, 4.9, 5.5, 0, .8, b.mid)
    for u in (W-31, W-20.6, W-11.4, W-6.1, W-.9, W-.4):
        poste(b, f, u, .3, -.5, H-.6, .09, ('Concrete', 'f0f1f0'), 6)
    for f in b.quedan():
        W, k = f.width, int(f.width//4.4)
        holes = [(.6+i*4.4, 4.1+i*4.4, y, y+1.3) for i in range(k) for y in (7.2, 10.4, 13.6, 16.8, 20, 23)]
        f.wall(blanco, 0, W, b.base, H)
        for h in holes:
            f.quad(tira, *h, .012, b.mid)
    b.finish(.7, windows=False, units=5)
    # Glazed guard booth by the driveway.
    x, z = -672.84, -701.1
    u, d = (x-n.p[0])*n.a[0]+(z-n.p[1])*n.a[1], (x-n.p[0])*n.n[0]+(z-n.p[1])*n.n[1]
    y = cota(n, u, d)
    n.box(blanco, u-.75, u+.75, y-.2, y+1, d-.75, d+.75, b.mid, True)
    n.box(('Glass', '5b6f74'), u-.7, u+.7, y+1, y+2.1, d-.7, d+.7, b.mid, True)
    for p in (-.75, 0, .67):
        for q in (-.75, .67):
            n.box(BLANCO, u+p, u+p+.08, y+1, y+2.1, d+q, d+q+.08, b.near, True)
    n.box(blanco, u-.95, u+.95, y+2.1, y+2.28, d-.95, d+.95, b.mid, True)


def bloque_aleros(ref='w387006637'):
    """Nine white floors with sloped hoods over an open parking level."""
    name, blanco, gris = 'Bloque de aleros', ('Concrete', 'e8e9e7'), ('Concrete', '4f4d4b')
    franja, alero = ('Concrete', '8f8f8d'), ('Concrete', 'd2d3d0')
    floor = nivel(ref)
    n = borde(ref, 348, floor)
    pts = sorted(scene.data[ref]['points'][:4], key=lambda p: -p[1])[:2]
    pts.sort(key=lambda p: p[0])
    fondo = zona(n, (15.13, -4.6), (0, -4.6))+[pts[1], pts[0]]
    b = Cuerpo(ref, name, [9*2.85], blanco, fondo, y=6.4, floor=floor, soffit=('Concrete', 'b9b9b5'))
    rows, H = pisos(0, 2.85, 9), 9*2.85
    patio(ref, 'Patio de autos', scene.data[ref]['points'], '7d7a75')
    s = Cuerpo(ref, 'Estacionamiento '+name, [6.4], ('Concrete', '3d3b3a'),
               list(Polygon(fondo).buffer(-2.6, join_style='mitre').exterior.coords)[:-1], floor=floor)
    for f in s.quedan():
        f.wall(s.wall, 0, f.width, s.base, 6.4)
    f = b.cara(348)
    W = f.width
    for u in (.1, 5, 9.6, W-.9):
        f.box(gris, u, u+.8, -7.2, 0, -.9, -.1, s.core, True)
        f.box(gris, u, u+.8, -7.2, 0, -12.6, -11.8, s.core, True)
    f.box(('Concrete', '5b5957'), .9, W-.9, -2.3, 0, -2.5, -2.4, s.mid, True)
    pilas(b, f, blanco, 0, H, rows, [(.5, 2, .95, 2.3, 2), (5.6, 10.3, .2, 2.55, 3), (11.2, 13.3, .95, 2.35, 2)], hasta=14)
    f.box(blanco, W-1.4, W+.02, -.25, H, 0, .55)
    for i, (y, _) in enumerate(rows):
        f.wedge(alero, 4.7, 11, y-.1, y-.32, 0, 2.3, .1, b.mid)
        f.box(blanco, 5.4, 10.4, y-.08, y+.38, .02, 1.25, b.mid)
        for u0, u1 in ((.2, 2.2), (11, 13.5)):
            f.wedge(alero, u0, u1, y+2.62, y+2.46, 0, .8, .07, b.mid)
        for u in (5.4, 10.28):
            f.box(blanco, u, u+.12, y+.38, y+1.1, 0, 1.25, b.mid, True)
        if y < 17:
            f.railing(MARCO, 5.5, 10.3, y+.3, .85, 1.18, .8)
            if i % 3 != 1:
                f.box(MARCO, 5.5, 10.3, y+.72, y+.76, 1.18, 1.22, b.near, True)
            else:
                f.quad(('Glass', '5b6a6c'), 5.5, 10.3, y+.4, y+1.1, 1.17, b.near)
    f.wedge(alero, 4.7, 11, H+.1, H-.15, 0, 2.3, .12, b.mid)
    f = b.cara(78)
    W = f.width
    cols = [(W-2.6, W-1.1, .95, 2.35, 2, franja), (W-8.4, W-7, .95, 2.35, 2, franja)]
    minis = [(W-u-.4, W-u, y+1.5, y+1.95) for y, _ in rows for u in (4.2, 5.8)]
    hueco = (W-10.8, W-9.2, 0, H)
    pilas(b, f, blanco, 0, H, rows, cols, hasta=14, huecos=[hueco])
    f.recess(blanco, *hueco, -2.2, 0)
    f.quad(('Concrete', 'bfc0bd'), *hueco, -2.2)
    for h in minis:
        f.quad(VIDRIO, *h, .012, b.mid)
    f.box(blanco, .05, W-11.2, -.25, H+.3, 0, .45)
    for i, (y, _) in enumerate(rows):
        f.quad(VIDRIO, hueco[0]+.3, hueco[1]-.3, y+1, y+2.2, -2.185, b.mid)
        for a, c, *_ in cols:
            f.wedge(alero, a-.15, c+.15, y+2.62, y+2.45, 0, .7, .07, b.mid)
            if y < 20 and (i+int(a)) % 2:
                f.cooler(a+.3, y+.2, 0)
    for a in (W-2.95, W-.85, W-8.75, W-6.7):
        f.box(franja, a, a+.12, 0, H, 0, .1, b.mid)
    for f in b.quedan():
        k = int(f.width//3.4)
        pilas(b, f, blanco, 0, H, rows, [((i+.5)*f.width/k-.75, (i+.5)*f.width/k+.75, .95, 2.35) for i in range(k)], hasta=8)
    azotea(b, .7, (4, 9, -3.5, -8.5, 2.6))
    # Fence on the mapped edge and the meter wall.
    muro(s, n, ('Concrete', '5a5751'), -2.4, .5, .1, .5, 1.5, 3, s.mid, ('Concrete', 'a8a395'))
    reja(s, n, NEGRO, .1, 15, -.35, 2.7)
    for u in (3, 9):
        y = cota(n, u)
        n.box(('Metal', 'd9a92c'), u-.07, u+.07, y+2.8, y+2.94, -.42, -.28, s.near, True)
# Calle 49 and Calle Uruguay --------------------------------------------------
def pabellon_lamas(ref='w383649419'):
    """Taupe shop pavilion whose corner opens under a screen of brown slats."""
    name, malva, lama = 'Pabellón de lamas', ('Concrete', 'b3a49d'), ('Metal', '6a4c40')
    floor = nivel(ref)
    s = borde(ref, 169, floor)
    este = borde(ref, 78, floor)
    b = Cuerpo(ref, name, [7.5], malva, zona(s, (9.7, 0), (0, 0), (0, -30.5), (9.7, -30.4)), floor=floor)
    f = b.cara(169)
    holes = [(.35, 4.5, .75, 3.55), (7.1, 9.2, .75, 3.55)]
    f.wall(malva, 0, f.width, b.base, 7.5, holes, reveal=.3)
    f.window(*holes[0], reveal=.3, glass=('Glass', '5c666b'), frame=('Metal', '4e5659'), cols=1)
    f.window(*holes[1], reveal=.3, glass=('Glass', '2c3437'), frame=('Metal', '3c4143'), cols=1)
    f.quad(('Concrete', '63bfc0'), 7.7, 8.1, 1.1, 2.4, -.28, b.near)
    f.box(('Concrete', '6e6a66'), 0, f.width, b.base, .28, 0, .12, b.mid)
    for g in b.quedan():
        k = int(g.width//6)
        g.wall(malva, 0, g.width, b.base, 7.5)
        for i in range(k):
            g.quad(VIDRIO, (i+.5)*g.width/k-.9, (i+.5)*g.width/k+.9, 4.5, 6, .012, b.mid)
    b.finish(.35, ('Concrete', '938681'), False, 3)
    # Upper gallery behind the slats, over an open ground floor.
    nudo = [(-631.31, -957.13), (-632.6, -963.47)]
    alto = Cuerpo(ref, 'Galería '+name, [3], ('Concrete', 'd8d4cd'), zona(s, (9.7, -30.4), (9.7, -1.1), (16.4, -1.1))+zona(este, (24.07, -1.1))+nudo,
                  y=3.6, floor=floor, soffit=('Concrete', 'e3e1dc'))
    for brg in (169, 78):
        f = alto.cara(brg)
        k = max(2, round(f.width/2.6))
        f.wall(alto.wall, 0, f.width, 0, 3, [(.3, f.width-.3, .5, 2.6)], reveal=.15)
        f.quad(('Glass', '7f9a97'), .3, f.width-.3, .5, 2.6, -.15)
        for i in range(k+1):
            f.box(ALUMINIO, .3+i*(f.width-.66)/k, .36+i*(f.width-.66)/k, .5, 2.6, -.14, -.05, alto.near)
    alto.finish(.3, None, False, 3)
    bajo = Cuerpo(ref, 'Mid Vitrinas '+name, [3.6], ('Concrete', '8f867f'), zona(s, (9.7, -30.2), (9.7, -3.6), (14.2, -3.6))+zona(este, (23.9, -3.4))+[(-631.5, -957.3), (-632.8, -963.2)], floor=floor)
    for brg in (169, 78):
        f = bajo.cara(brg)
        f.wall(bajo.wall, 0, f.width, bajo.base, 3.6, [(.3, f.width-.3, .1, 3.1)], reveal=.12)
        f.quad(('Glass', '28312f' if brg > 100 else '6f8a86'), .3, f.width-.3, .1, 3.1, -.12)
        for i in range(int(f.width/1.9)):
            f.box(('Metal', '4a4f51'), 1.2+i*1.9, 1.27+i*1.9, .1, 3.1, -.1, -.03, bajo.near)
    for g in bajo.quedan():
        g.wall(bajo.wall, 0, g.width, bajo.base, 3.6)
    patio(ref, 'Portal', zona(s, (9.7, 0), (17.55, 0))+zona(este, (24.07, 0))+[nudo[0], nudo[1]]+zona(s, (9.7, -30.4)), 'b9b3a8', .03)
    losa = zona(s, (9.7, -1), (9.7, 0), (17.55, 0))+zona(este, (24.07, 0), (24.07, -1.1))+zona(s, (16.4, -1.1))
    prisma(alto.core, ('Concrete', 'e3e1dc'), losa, floor+3.5, floor+3.72)
    for f, u0, u1 in ((s, 9.7, 17.55), (este, 0, 24.07)):
        f.box(lama, u0, u1, 3.72, 4.85, -.12, -.02, alto.core, True)
        for i in range(7):
            f.box(lama, u0, u1, 4.91+i*.25, 5.11+i*.25, -.1, 0, alto.mid, True)
        k = round((u1-u0)/2.6)
        for i in range(k+1):
            u = u0+(u1-u0-.08)*i/k
            f.box(('Metal', '4f3a32'), u, u+.08, 4.85, 6.65, -.2, -.12, alto.mid, True)
        for i in range(3):
            f.quad(('Metal', '4f3a32'), u0, u1, 4.05+i*.28, 4.07+i*.28, -.008, alto.near)
    for f, us in ((s, (10.1, 13.4, 16.8)), (este, (5.4, 10.4, 15.4, 20.4, 23.2))):
        for u in us:
            f.box(('Concrete', 'a69c93'), u, u+.42, b.base, 3.5, -.75, -.33, bajo.core, True)
    # Terrace edge along the south front.
    for u0, u1 in ((.2, 9.6), (12.2, 17.2)):
        muro(b, s, ('Concrete', 'c9bda6'), u0, u1, 2.1, 2.3, .38, 5)
        scene.sheet(b.mid, ('Foliage', '6f8a45'), Polygon(zona(s, (u0+.2, 1), (u1-.3, 1), (u1-.1, 2.1), (u0+.2, 2.1))), scene.walk_y, offset=.1)
    for i in range(3):
        s.box(('Concrete', 'cfc4b0'), 9.7, 12.1, cota(s, 11, 2)-.2, cota(s, 11, 2)+.12*(i+1), 0, 2.3-i*.4, b.mid)


def marquesina_azul(ref='w382328030'):
    """Filling station canopy with a deep blue fascia."""
    name, azul, gris = 'Marquesina azul', ('Metal', '1f4da6'), ('Metal', '4b5054')
    floor = nivel(ref)
    n = borde(ref, 352, floor)
    ring = scene.data[ref]['points']
    b = Cuerpo(ref, name, [1.35], azul, ring, y=5.5, floor=floor, soffit=('Metal', 'bfc4c5'), roof=('Metal', 'a9aeb0'))
    for f in b.quedan():
        f.wall(azul, 0, f.width, 0, 1.35)
        f.box(('Metal', 'd9532c'), -.03, f.width+.03, -.02, .1, 0, .035, b.mid)
        f.quad(('Metal', '2b5cbb'), 0, f.width, 1.2, 1.3, .013, b.mid)
        for i in range(1, 9):
            f.quad(('Metal', '1b4494'), i*f.width/9, i*f.width/9+.03, .1, 1.2, .012, b.near)
    b.finish(.12, ('Metal', '3a67bd'), False, 0)
    W = n.width
    for i in range(1, 11):
        for k, v in ((i*W/11, 1),):
            p = [n.at(k, 5.48, -.3), n.at(k+.03, 5.48, -.3), n.at(k+.03, 5.48, -16.9), n.at(k, 5.48, -16.9)]
            b.near.face(('Metal', '949a9c'), *p)
    for d in (4, 8.5, 13):
        for u in (3.5, 8.2, 13):
            p = [n.at(u-.5, 5.47, -d+.3), n.at(u+.5, 5.47, -d+.3), n.at(u+.5, 5.47, -d-.3), n.at(u-.5, 5.47, -d-.3)]
            b.near.face(('Glass', 'e9eff0'), *p)
    patio(ref, 'Pista', ring, '7d7c78')
    pista = scene.part('Edificios', f'Mid Surtidores {name} · {ref}')
    near = scene.part('Detalle de fachadas', f'Near Detalle Surtidores {name} · {ref}')
    for u in (2.7, 8.2, 13.7):
        for d in (-4.4, -12.6):
            y = cota(n, u, d)
            n.box(gris, u-.24, u+.24, y-.2, 5.5, d-.24, d+.24, b.core, True)
            n.box(('Concrete', 'c2c1bb'), u-.6, u+.6, y-.1, y+.16, d-2.1, d+2.1, pista, True)
            for e in (-1.35, 1.35):
                n.box(('Metal', '34383b'), u-.32, u+.32, y+.16, y+1.25, d+e-.42, d+e+.42, pista, True)
                n.box(('Metal', '2b2f33'), u-.3, u+.3, y+1.25, y+1.75, d+e-.4, d+e+.4, pista, True)
                n.box(('Metal', '2a57ae'), u-.34, u+.34, y+1.75, y+2, d+e-.46, d+e+.46, pista, True)
                for s in (-1, 1):
                    x = u+s*.33
                    pts = [n.at(x, y+h, d+e+o) for h, o in ((1.3, -.25), (1.3, .25), (1.66, .25), (1.66, -.25))]
                    near.face(('Glass', 'cfd8da'), *(pts if s > 0 else reversed(pts)))
                    near.tube(NEGRO, [n.at(x, y+1.2, d+e-.3), n.at(x+s*.2, y+.5, d+e-.34), n.at(x, y+.9, d+e-.4)], .018, 4)
            for e in (-2, 2):
                poste(b, n, u, d+e, y+.1, y+.95, .06, ('Metal', 'd6d7d2'), 6, near)
    n.box(NEGRO, 5.1, 6.3, cota(n, 5.7, -4)+.3, cota(n, 5.7, -4)+2.6, -4.6, -4.45, pista, True)


def torre_galerias(ref='w383673780'):
    """Eight white storeys with open galleries, a wavy fin and a boxed window grid."""
    name, blanco, teja = 'Bloque de galerías', ('Concrete', 'eff0ee'), ('Concrete', '45474a')
    floor, h = nivel(ref), 3.3
    sur, oeste = borde(ref, 168, floor), borde(ref, 257, floor)
    H = 8*h
    b = Cuerpo(ref, name, [H], blanco, zona(sur, (14.04, 0), (1.35, 0), (1.35, -20.75), (14.04, -20.75)), floor=floor)
    rows = pisos(0, h, 8)
    # South: grid of windows in a deep white frame, blank wall beside it.
    f = b.cara(168)
    u0, u1, y0, y1 = 1, 5.7, 2*h, H-.55
    f.wall(blanco, 0, f.width, b.base, H, [(u0, u1, y0, y1)], reveal=.5)
    f.quad(VIDRIO, u0, u1, y0, y1, -.5)
    for u in (2.55, 4):
        f.box(blanco, u, u+.16, y0, y1, -.5, 0)
    for i in range(6):
        y = y0+i*h
        banda(b.mid, f, blanco, u0, u1, y-.12, y+.14, -.5, 0, False)
        for a, c, top in ((u0, 2.55, 1.35), (2.71, 4, 2.1), (4.16, u1, 1.35)):
            f.quad(('Concrete', 'e2e4e2'), a, c, y+.14, y+top, -.46, b.mid)
            tela = scene.rng.choice((None, None, '4f9a8e', 'b9a9a4', '8c5a62', 'a8b79d'))
            if tela and top < 2:
                f.quad(('Concrete', tela), a+.06, a+(c-a)*.55, y+top, y+h-.5, -.47, b.near)
            f.quad(MARCO, (a+c)/2-.02, (a+c)/2+.02, y+top, y+h-.12, -.45, b.near)
            f.quad(MARCO, a, c, y+h-.9, y+h-.86, -.452, b.near)
    for i in range(4):
        f.box(('Concrete', 'd7dad8'), 7.6+i*1.1, 7.85+i*1.1, H-1, H-.86, 0, .45, b.near, True)
    # West: open galleries, slab edges and the wavy fin.
    f = b.cara(257)
    f.wall(('Concrete', 'd5d8d6'), 0, f.width, b.base, H, [(.8+i*3.9, 3.6+i*3.9, .1, H-.6) for i in range(5)], reveal=.1)
    for i in range(5):
        f.quad(('Glass', '515d60'), .8+i*3.9, 3.6+i*3.9, .1, H-.6, -.1)
    g = oeste
    for y, _ in rows[1:]+[(H, 0)]:
        g.box(blanco, 0, g.width, y-.2, y+.12, -1.35, 0, b.mid)
        if y < H:
            g.box(ALUMINIO, 0, g.width, y+1, y+1.05, -.08, -.03, b.near)
            g.quad(('Glass', '7d8a8c'), 0, g.width, y+.2, y+.95, -.06, b.near)
            for i in range(5):
                f.box(blanco, .8+i*3.9, 3.6+i*3.9, y-.5, y+.14, -.1, 0, b.mid)
    for u in (0, g.width-.14):
        g.box(blanco, u, u+.14, b.base, H, -1.35, 0 if u else -.02, b.core if not u else b.mid)
    for i in range(1, 5):
        g.box(blanco, i*4.15-.06, i*4.15+.06, 0, H, -1.35, -.1, b.mid)
    onda = [(g.width-2.3+.38*sin(i*.62), i*H/24) for i in range(25)]
    for (p, y), (q, z) in zip(onda, onda[1:]):
        for c, w in ((0, .55),):
            b.mid.face(blanco, g.at(p+w, y, .5), g.at(p, y, .5), g.at(q, z, .5), g.at(q+w, z, .5))
            b.mid.face(blanco, g.at(p, y, .5), g.at(p, y, -.1), g.at(q, z, -.1), g.at(q, z, .5))
            b.mid.face(blanco, g.at(p+w, y, -.1), g.at(p+w, y, .5), g.at(q+w, z, .5), g.at(q+w, z, -.1))
    # North and east: paired windows beside a small one, sunshade slabs.
    f = b.cara(348)
    W = f.width
    pilas(b, f, blanco, b.base, H, rows, [(W-7.2, W-5.5, 1, 2.45), (W-3.2, W-1.5, 1, 2.45)], hasta=30)
    for y, _ in rows:
        f.box(ALUMINIO, W-4.9, W-3.8, y+1.75, y+2.35, 0, .03, b.near)
        f.quad(VIDRIO, W-4.84, W-3.86, y+1.8, y+2.3, .042, b.mid)
    f = b.cara(77)
    pilas(b, f, blanco, b.base, H, rows, [(1.2, 3, .95, 2.4), (8, 10, .95, 2.4), (14.6, 16.6, .95, 2.4)], hasta=12)
    for y, _ in rows:
        f.box(blanco, .2, 3.4, y+2.6, y+2.72, 0, .9, b.mid)
    b.finish(0, None, False, 0)
    prisma(b.core, teja, list(Polygon(scene.data[ref]['points']).buffer(.55, join_style='mitre').exterior.coords)[:-1], floor+H+.02, floor+H+.3)
    s = sur
    prisma(b.mid, ('Concrete', 'dfe1df'), zona(s, (8, -7), (12, -7), (12, -12), (8, -12)), floor+H+.3, floor+H+2.4)
    for u, d, t in ((9, -8.4, 5.4), (10, -8, 6), (11, -8.6, 5.2), (10.4, -10.4, 5.8)):
        poste(b, s, u, d, H+2.4, H+t, .05, ('Metal', 'cfd3d3'), 5, b.near)
        for k in (-.28, .28):
            s.box(('Metal', 'e4e6e4'), u+k-.1, u+k+.1, H+t-1.4, H+t-.1, d-.08, d+.08, b.near, True)


def cafe_negro(ref='w383649418'):
    """Corner terrace under a huge black metal canopy lined with timber."""
    name, negro, madera = 'Café de la marquesina negra', ('Metal', '24282a'), ('Concrete', '8a5a37')
    hormigon = ('Concrete', 'b4aea2')
    floor = nivel(ref)
    s = borde(ref, 167, floor)
    W, D = s.width, 16.7
    b = Cuerpo(ref, name, [3.6], ('Concrete', '35322f'), zona(s, (W, -2.6), (19.2, -2.6), (19.2, -4.6), (3.4, -4.6), (3.4, -D+.1), (W, -D+.1)), floor=floor)
    techo = Cuerpo(ref, 'Marquesina '+name, [3.1], negro, zona(s, (W, 2), (-1.3, 2), (-1.3, -D), (W, -D)), y=3.6, floor=floor,
                   soffit=madera, roof=('Metal', '4a4f51'))
    for f in techo.quedan():
        f.wall(negro, 0, f.width, 0, 3.1)
        k = round(f.width/1.5)
        for i in range(1, k):
            f.quad(('Metal', '15181a' if i % 2 else '33383a'), i*f.width/k, i*f.width/k+.025, 0, 3.1, .012, techo.near)
        f.quad(('Metal', '3a3f42'), 0, f.width, 2.98, 3.1, .014, techo.mid)
    techo.finish(.25, negro, False, 5)
    for i in range(1, 22):
        u = -1.4+i*1.45
        techo.near.face(('Concrete', '6c452a'), s.at(u, 3.585, 2), s.at(u+.05, 3.585, 2), s.at(u+.05, 3.585, -4.5), s.at(u, 3.585, -4.5))
    # Recessed interior: dark glazing to the west, pale panels to the east.
    f = b.cara(167, 15.8)
    f.wall(b.wall, 0, f.width, b.base, 3.6, [(.3, f.width-.3, .2, 3.1)], reveal=.2)
    f.quad(('Concrete', '17191a'), .3, f.width-.3, .2, 3.1, -.2)
    for i in range(9):
        f.box(('Metal', '24282a'), .3+i*1.87, .37+i*1.87, .2, 3.1, -.18, -.1, b.near)
    f.box(('Concrete', '6a4a33'), 9, 13, .2, 1.15, .25, .8, b.mid)
    f.quad(('Glass', 'd9a95c'), 9.2, 12.8, 2.3, 2.42, -.17, b.near)
    f = b.cara(167, 11.4)
    f.wall(b.wall, 0, f.width, b.base, 3.6, [(.2, 1.1, .2, 2.6)], reveal=.3)
    f.quad(HUECO, .2, 1.1, .2, 2.6, -.3)
    f.box(('Concrete', '55524c'), 1.6, 5.9, .35, 1.75, 0, .06, b.mid)
    f.box(('Concrete', '67635c'), 6.1, 8.2, .25, 1.8, 0, .1, b.mid)
    f.quad(('Glass', '2c3335'), 8.6, 11.2, .3, 2.9, .015, b.mid)
    for g in b.quedan():
        g.wall(('Concrete', '5b5752'), 0, g.width, b.base, 3.6)
    for u, d in ((-.2, -1.6), (-.2, -8.6), (-.2, -14.6), (8.9, -1.6), (17.6, -1.6), (27.4, -1.6)):
        poste(b, s, u, d, b.base, 3.6, .29, hormigon, 12)
    # Raised terrace, planter wall with dry grass, white railing with a timber top.
    prisma(b.core, ('Concrete', '9b958a'), zona(s, (17.5, 1.7), (-.9, 1.7), (-.9, -D+.2), (3.4, -D+.2), (3.4, -4.6), (17.5, -4.6)), floor+b.base, floor+.22)
    prisma(b.mid, ('Concrete', 'a59f94'), zona(s, (W, 1.2), (19.9, 1.2), (19.9, -2.6), (W, -2.6)), floor+b.base, floor+.2)
    oeste = borde(ref, 257, floor)
    for f, u0, u1, d in ((s, -1.1, 17.5, 2.25), (oeste, 2, 14.6, 1.15)):
        f.box(hormigon, u0, u1, b.base-.3, .72, d-.2, d, b.core, True)
        f.box(('Foliage', '6f6a3a'), u0+.1, u1-.1, .2, .85, d-.62, d-.2, b.mid, True)
        for i in range(round((u1-u0)/.16)):
            u, v = u0+.1+i*.16, d-.4+scene.rng.uniform(-.14, .14)
            w, t, lean = .24, scene.rng.uniform(.35, .55), scene.rng.uniform(-.12, .12)
            b.near.face(('Foliage', scene.rng.choice(('b39a4c', '9c9a48', 'c2a95a')), 'blade'), f.at(u+w, .75, v), f.at(u, .75, v),
                        f.at(u+lean, .75+t, v+lean), f.at(u+w+lean, .75+t, v+lean), uv=[(v+w, 0), (v, 0), (v, 1), (v+w, 1)])
        k = round((u1-u0)/1.25)
        for i in range(k+1):
            u = u0+.05+(u1-u0-.15)*i/k
            f.box(BLANCO, u, u+.05, .6, 1.55, d-.72, d-.66, b.mid, True)
        f.box(madera, u0, u1, 1.55, 1.62, d-.76, d-.62, b.mid, True)
        f.box(BLANCO, u0, u1, .95, .98, d-.71, d-.68, b.near, True)
    for i in range(4):
        y = .22-.16*i
        s.box(madera, 17.6, 19.4, y-.5, y, .5+i*.42, .95+i*.42, b.mid, True)
    for u in (17.5, 19.35):
        tirante(b.near, ('Metal', 'e9ebe9'), s, (u, .15), (u, 1.15), 1.9, .025)
        tirante(b.near, ('Metal', 'e9ebe9'), s, (u, 1.15), (u, 1.6), 1.9, .025, .6)
    s.box(hormigon, 19.5, 19.95, b.base-.3, 2.15, 1.8, 2.25, b.mid, True)
    # Plain terrace furniture under the canopy.
    for i in range(7):
        u, d = 1.2+i*2.3, -.8-(i % 2)*1.7
        poste(b, s, u, d, .22, .95, .03, NEGRO, 5, b.near)
        poste(b, s, u, d, .95, .99, .38, ('Concrete', '5c4636'), 8, b.near)
        for k in (-.62, .62):
            s.box(('Metal', 'a8322c'), u+k-.2, u+k+.2, .62, .68, d-.2, d+.2, b.near, True)
            s.box(('Metal', 'a8322c'), u+k*1.3-.02, u+k*1.3+.02, .68, 1.08, d-.2, d+.2, b.near, True)


def casa_lamas(ref='w1580930854'):
    """Two-storey corner bar with a brown slatted crown over black glass."""
    name, lama, piedra = 'Local de la corona de lamas', ('Metal', '6e4f45'), ('Concrete', '857868')
    negro, oro = ('Glass', '1b1f21'), ('Concrete', 'c9a467')
    floor = nivel(ref)
    s, e = borde(ref, 168, floor), borde(ref, 78, floor)
    W, L, H = s.width, e.width, 8.7
    b = Cuerpo(ref, name, [5.2, 3.5], piedra, floor=floor)
    f = b.cara(168)
    f.wall(piedra, 0, W, 7.45, H)
    f.wall(('Concrete', '4a4641'), 0, W, b.base, 7.45, [(.3, W-.12, 5.25, 7.3), (.4, 7.6, 0, 4.4)], reveal=.1)
    f.quad(negro, .3, W-.12, 5.25, 7.3, -.1)
    f.recess(('Concrete', '4c3527'), .4, 7.6, 0, 4.4, -1.6, 0)
    f.quad(('Glass', '22211f'), .4, 7.6, 0, 4.4, -1.6)
    for u in (1.4, 3, 4.8, 6.2):
        f.box(('Concrete', '5b3c28'), u, u+.22, 0, 4.4, -1.58, -1.4, b.mid)
    f.quad(('Glass', 'd6b06a'), 1.9, 2.7, 1.6, 2.5, -1.57, b.near)
    f.quad(('Concrete', '6a655e'), 8, W, b.base, 4.6, .012, b.mid)
    for i in range(1, 7):
        f.quad(NEGRO, .3+i*1.62, .34+i*1.62, 5.25, 7.3, -.085, b.near)
    g = b.cara(78)
    g.wall(piedra, 0, 9, 7.45, H)
    g.wall(NEGRO, 0, 9, b.base, 7.45, [(.12, 8.8, 5.25, 7.3), (.12, 8.8, .2, 4.5)], reveal=.08)
    for y0, y1 in ((5.25, 7.3), (.2, 4.5)):
        g.quad(negro, .12, 8.8, y0, y1, -.08)
        for i in range(1, 4):
            g.quad(('Metal', '4e5558'), .12+i*2.17, .15+i*2.17, y0, y1, -.065, b.near)
    for y in (2.9, 3.35):
        g.quad(('Metal', 'd8dcdc'), .12, 8.8, y, y+.05, -.06, b.near)
    ladrillo = ('Concrete', 'c6a27a')
    g.wall(ladrillo, 9, L, b.base, H, [(13.6, 14.6, 0, 2.2)], reveal=.2)
    g.quad(NEGRO, 13.6, 14.6, 0, 2.2, -.2)
    for i in range(1, 29):
        y = i*.3
        if y > 2.2:
            g.quad(('Concrete', 'ad8a64'), 9, L, y, y+.025, .012, b.near)
    for f, w in ((s, W), (e, 9)):
        f.box(BLANCO, 0, w, 7.3, 7.48, 0, .1, b.mid, True)
        for i in range(3):
            f.quad(('Concrete', shade('857868', (.86, 1.1, .94)[i])), (.1, 2.7, 1.2)[i], w-(3.2, .2, 2)[i], 7.6+i*.34, 7.82+i*.34, .012, b.near)
    for q in b.quedan():
        q.wall(('Concrete', '9a9086'), 0, q.width, b.base, H)
    # Slatted crown oversailing the street corner.
    corona = Cuerpo(ref, 'Corona '+name, [1.65], lama, zona(s, (W+1.4, 1.4), (-.3, 1.4), (-.3, -L+.1), (W+1.4, -L+.1)), y=H, floor=floor,
                    soffit=('Concrete', 'b5afa6'))
    for f in corona.quedan():
        f.wall(lama, 0, f.width, 0, 1.65)
        if f.n[0]*s.n[0]+f.n[1]*s.n[1] > .9 or f.n[0]*e.n[0]+f.n[1]*e.n[1] > .9:
            for i in range(7):
                banda(corona.mid, f, ('Metal', '83604f'), 0, f.width, .08+i*.225, .2+i*.225, 0, .07)
            for i in range(1, int(f.width/2.4)):
                f.quad(('Metal', '523a32'), i*2.4, i*2.4+.05, .05, 1.6, .075, corona.near)
    corona.finish(0, None, False, 3)
    # Street canopy with a blue edge, thin posts, planter and hedge.
    f = s
    b.core.solid(oro, [f.at(u, y, d) for u, y, d in ((-.3, 5.02, 0), (9, 5.02, 0), (9, 4.55, 2.4), (-.3, 4.55, 2.4))],
                 [f.at(u, y, d) for u, y, d in ((-.3, 5.16, 0), (9, 5.16, 0), (9, 4.72, 2.4), (-.3, 4.72, 2.4))])
    f.box(('Metal', '234a94'), -.35, 9.05, 4.55, 4.85, 2.4, 2.46, b.mid, True)
    f.wedge(('Metal', '2c56a6'), -.35, 9.05, 5.24, 4.84, 0, 2.44, .05, b.mid)
    for u in (.2, 4.5, 8.7):
        poste(b, f, u, 2.25, b.base, 4.6, .05, NEGRO, 6)
        f.quad(('Glass', 'f0e3c0'), u+.9, u+1.05, 4.3, 4.5, 2.1, b.near)
    f.box(('Concrete', '8e5a36'), -.2, 1.5, b.base, 1.15, 1.6, 2.35, b.mid, True)
    for i in range(6):
        f.quad(('Concrete', '6f4427'), -.2, 1.5, .1+i*.18, .13+i*.18, 2.362, b.near)
    seto(b, f, 1.7, 8.4, b.base+.3, .95, 1.75, 2.3, ('4f7a33', '456d2c', '628c40'), .6)
    # Steel bracket shade on the east glass.
    for u in (.3, 2.3, 4.3, 6.3, 8.3):
        tirante(b.mid, NEGRO, g, (u, 4.75), (u, 4.75), 0, .04, 1.5)
        tirante(b.near, NEGRO, g, (u, 4.3), (u, 4.72), .05, .03, 1.1)
    for d in (.35, .75, 1.15, 1.5):
        g.box(('Metal', '3d4345'), 0, 8.9, 4.78, 4.84, d-.09, d+.06, b.mid, True)
    for u in (9.9, 10.9):
        tirante(b.near, ('Metal', '5a4632'), g, (u, 0), (u+.8, 4.4), .25, .04)


def garita_policial(ref='w382328032'):
    """Open empty bay under a tapering white canopy, with a low yard behind."""
    name, blanco, azul = 'Cobertizo blanco', ('Concrete', 'eef0ef'), ('Concrete', '2f6fc4')
    floor = nivel(ref)
    s, e = borde(ref, 168, floor), borde(ref, 78, floor)
    W, L = s.width, e.width
    patio(ref, 'Patio', scene.data[ref]['points'], '8b8985', lejos=False)
    b = Cuerpo(ref, name, [3.4], ('Concrete', 'd9dbd9'), zona(s, (14.2, -12), (0, -12), (0, -L+6), (14.2, -L+6)), floor=floor)
    f = b.cara(168)
    holes = [(1, 2.2, 0, 2.2), (3.2, 5.6, 1, 2.2), (7.2, 9.6, 1, 2.2), (11, 12.2, 0, 2.2)]
    f.wall(('Concrete', '6c7073'), 0, f.width, b.base, 3.4, holes)
    for h in holes:
        f.window(*h, glass=HUECO if not h[2] else VIDRIO)
    f.quad(azul, 0, f.width, b.base, .9, .012, b.near)
    b.finish(.3, blanco, True, 3)
    # Canopy: deep fascia to the west, running out to a thin tip at the east end.
    hi, lo = [(-.2, 5), (14.5, 3.82)], 3.58
    techo = scene.part('Edificios', f'Cubierta {name} · {ref}')
    a = [s.at(-.2, lo, 0), s.at(14.5, lo, 0), s.at(14.5, lo, -12.4), s.at(-.2, lo, -12.4)]
    t = [s.at(-.2, 5, 0), s.at(14.5, 3.8, 0), s.at(14.5, 3.8, -12.4), s.at(-.2, 5, -12.4)]
    techo.face(('Concrete', '9fa4a5'), *a)
    techo.face(blanco, *reversed(t))
    for i in range(4):
        j = (i+1) % 4
        techo.face(blanco, a[j], a[i], t[i], t[j])
    for i in range(1, 8):
        y, k = 5-1.2*(i*1.8+.2)/14.7, i*1.8
        s.quad(('Concrete', 'd3d6d5'), k, k+.03, lo, y, .012, b.near)
        b.near.face(('Metal', '7f8486'), s.at(k, lo-.01, -.1), s.at(k+.12, lo-.01, -.1), s.at(k+.12, lo-.01, -12), s.at(k, lo-.01, -12))
    for u, d in ((.3, -.5), (6.6, -.5), (12.9, -.5), (13.9, -3.6), (13.9, -8.5), (.3, -6.5)):
        s.box(blanco, u-.28, u+.28, b.base, 1.95, d-.28, d+.28, b.mid, True)
        s.box(azul, u-.29, u+.29, b.base, 1, d-.29, d+.29, b.mid, True)
        poste(b, s, u, d, 1.95, lo, .09, blanco, 8)
    # Striped wall at the corner and a plain grey fence along the east side.
    y = cota(e, 1.5)
    e.box(blanco, 0, 3.2, y-.3, y+1.95, -.25, -.05, b.mid, True)
    for i in range(3):
        u = .1+i*1.05
        e.shape(('Concrete', 'a93236'), [(u+1, y), (u+.5, y), (u, y+1.9), (u+.5, y+1.9)], -.037, b.near)
    muro(b, e, ('Concrete', '8d8f8e'), 3.2, L-6, -.2, -.05, 2.1, 9, b.mid)
    o = borde(ref, 258, floor)
    muro(b, o, ('Concrete', 'd2d4d2'), 1, o.width, -.2, -.05, 2.4, 9, b.mid)
    fondo = borde(ref, 348, floor)
    prisma(b.core, ('Concrete', 'c9c7c1'), zona(fondo, (0, -.1), (W, -.1), (W, -5), (0, -5)), floor+b.base, floor+3.1)
# Calle 47 tower and Calle 48 -------------------------------------------------
def fuste(b, f, color, y0, y1, rows, stacks, reveal=.25, d=0, vidrio=VIDRIO, u0=0, u1=None):
    """Upper shaft wall. Tall recesses stay far, flat Mid spandrels mark the storeys.
    stacks: (u0, u1, sill, head[, spandrel colour])."""
    u1 = f.width if u1 is None else u1
    tall = [(s[0], s[1], rows[0][0]+s[2], rows[-1][0]+s[3]) for s in stacks]
    f.wall(color, u0, u1, y0, y1, tall, d, reveal)
    for s, h in zip(stacks, tall):
        f.quad(vidrio, *h, d-reveal)
        for (a, _), (c, _) in zip(rows, rows[1:]):
            f.quad((list(s[4:])+[color])[0], h[0], h[1], a+s[3], c+s[2], d, b.mid)


def torre_capotas(ref='w146804086'):
    """Blue-grey parking podium with white hoods under a cream tower of angular balconies."""
    name, azul, capota = 'Torre de las capotas blancas', ('Concrete', 'a7b2bc'), ('Concrete', 'eceeee')
    crema, beige, hondo = ('Concrete', 'e3ddd0'), ('Concrete', 'd6ccb8'), ('Concrete', '34383a')
    floor = nivel(ref)
    n, o = borde(ref, 347, floor), borde(ref, 259, floor)
    W, L = n.width, o.width
    g = cota(n, W-3)
    giro = [(W-2.4+2.4*sin(k*pi/8), -2.4+2.4*cos(k*pi/8)) for k in (3, 2, 1)]
    ring = zona(n, (W-2.4, 0), (0, 0), (0, -L+.05), (W, -L+.05), (W, -2.4), *giro)
    p = Cuerpo(ref, name, [10], azul, ring, y=g+4.9, floor=floor, soffit=beige)
    f = p.cara(347)
    def ranuras(f, u0, u1, ys, celosia):
        f.wall(azul, 0, f.width, 0, 10, [(u0, u1, y, y+1.3) for y in ys], reveal=.9)
        for y in ys:
            f.quad(hondo, u0, u1, y, y+1.3, -.9)
            banda(p.core, f, capota, u0-.1, u1+.28, y+1.3, y+1.56, 0, .38)
            f.box(capota, u1+.02, u1+.28, y-.3, y+1.3, 0, .38, p.mid, True)
            if celosia:
                f.box(azul, u1-1.5, u1-1.3, y, y+1.3, -.5, -.1, p.mid, True)
                for i in range(8):
                    a = u1-1.28+i*.16
                    tirante(p.near, ('Metal', 'bfc6c9'), f, (a, y+.04), (min(u1, a+1.1), y+.04+min(u1-a, 1.1)), -.14, .012)
            for i in range(1, int((u1-u0)/5)):
                f.box(('Concrete', '8b9399'), u0+i*5, u0+i*5+.45, y, y+1.3, -.88, -.5, p.near, True)
    ranuras(f, 1, f.width-1.2, (1.5, 4.5, 7.5), True)
    f = p.cara(259)
    ranuras(f, .25, 18.5, (.8, 3.8, 6.8), False)
    for g2 in p.quedan():
        ys = (1.5, 4.5, 7.5) if g2.width > 20 else ()
        g2.wall(azul, 0, g2.width, 0, 10, [(2, g2.width-2, y, y+1.3) for y in ys], reveal=.5)
        for y in ys:
            g2.quad(hondo, 2, g2.width-2, y, y+1.3, -.5)
    p.finish(0, None, False, 0)
    # Bevelled underside, round columns and a deep dark shop front.
    outer = list(orient(Polygon(ring), 1).exterior.coords)[:-1]
    inner = list(orient(Polygon(ring).buffer(-1.8, join_style='mitre'), 1).exterior.coords)[:-1]
    assert len(inner) == len(outer)
    k = min(range(len(inner)), key=lambda j: dist(inner[j], outer[0]))
    inner = inner[k:]+inner[:k]
    hi, lo = floor+g+4.88, floor+g+3.9
    for a, c, d, e in zip(outer, outer[1:]+outer[:1], inner[1:]+inner[:1], inner):
        p.core.face(beige, (*c, hi), (*a, hi), (*e, lo), (*d, lo))
    p._under(('Concrete', 'bdb4a3'), Polygon(inner), lo, p.core)
    b = Cuerpo(ref, 'Planta libre '+name, [g+3.95], ('Concrete', '4a4c4d'), list(Polygon(ring).buffer(-5, join_style='mitre').exterior.coords)[:-1], floor=floor)
    for f in b.quedan():
        if f.width > 8:
            f.wall(b.wall, 0, f.width, b.base, g+3.95, [(.3, f.width-.3, g+.1, g+3.5)], reveal=.15)
            f.quad(('Glass', '20262a'), .3, f.width-.3, g+.1, g+3.5, -.15)
            for i in range(int(f.width/2.2)):
                f.box(('Metal', '5b6164'), 1+i*2.2, 1.07+i*2.2, g+.1, g+3.5, -.14, -.06, b.near)
            f.quad(('Concrete', 'e2e0d8'), f.width-5, f.width-2.2, g+.2, g+2.6, -.12, b.mid)
            f.quad(('Glass', 'e8b56a'), f.width-5, f.width-1, g+3.05, g+3.3, -.11, b.near)
        else:
            f.wall(b.wall, 0, f.width, b.base, g+3.95)
    for u, d in [(u, -2.3) for u in (2.6, 8.2, 13.8, 19.4, 25)]+[(W-2.4, -3.9), (W-2.3, -10), (W-2.3, -16.5), (W-2.3, -23), (W-2.3, -29.5)]:
        poste(b, n, u, d, b.base, g+3.95, .5, ('Concrete', '9ba6ad'), 12)
    patio(ref, 'Portal', scene.data[ref]['points'], 'aaa59a', 0, False)
    # Set-back shaft: 18 storeys, chevron balconies on the long axes.
    alto = zona(n, (W-2.6, -4), (5, -4), (5, -L+4.5), (W-2.6, -L+4.5))
    t = Cuerpo(ref, 'Fuste '+name, [54.9], crema, alto, y=g+14.9, floor=floor)
    rows = pisos(0, 3.05, 18)
    for brg in (347, 259, 167, 79):
        f = t.cara(brg)
        w = f.width
        bal = [(w*.07, w*.33), (w*.67, w*.93)]
        fuste(t, f, crema, 0, 54.9, rows, [(a+.5, c-.5, .1, 2.45, ('Concrete', 'cfc7b8')) for a, c in bal], .3)
        for y, _ in rows:
            for a, c in ((w*.38, w*.47), (w*.53, w*.62)):
                f.quad(VIDRIO, a, c, y+.9, y+2.3, .012, t.mid)
            for a, c in bal:
                line = [(a, 0), ((a+c)/2, 1.45), (c, 0)]
                cinta(t.mid, f, ('Concrete', 'efeadf'), line, y-.25, y+.85)
                t.mid.face(('Concrete', 'bdb5a6'), *[f.at(u, y-.25, d) for u, d in line])
                t.mid.face(('Concrete', 'd9d2c4'), *[f.at(u, y-.05, d) for u, d in reversed(line)])
    t.finish(1, ('Concrete', 'efeadf'), False, 0)
    prisma(t.core, crema, zona(n, (W-8, -11), (11, -11), (11, -L+12), (W-8, -L+12)), t.floor+54.9, t.floor+59)
    for brg in (347, 259):
        borde(ref, brg, floor).box(azul, 6, 11, g+14.9, g+16, -1.2, -.9, p.mid, True)


def club_terraza(ref='w383662615'):
    """Two-storey club: black ground floor, glass terrace room and tall blank sign walls."""
    name, negro, gris = 'Club de la terraza', ('Concrete', '2f3236'), ('Concrete', 'c3c6c6')
    rojo, blanco = ('Metal', '93291f'), ('Concrete', 'e6e7e4')
    floor = nivel(ref)
    s, o, e = (borde(ref, k, floor) for k in (168, 258, 78))
    W, L = s.width, o.width
    b = Cuerpo(ref, name, [4.55], negro, floor=floor, roof=('Concrete', '77746e'))
    f = b.cara(168)
    f.wall(negro, 0, W, b.base, 4.55, [(1.1, 2.7, .05, 2.6), (4.9, 14.1, .05, 3.5)], reveal=.18)
    f.louvres(1.1, 2.7, .05, 2.6, reveal=.18, color=('Metal', '3d4144'), pitch=.17)
    f.quad(rojo, 4.9, 14.1, .05, 2.5, -.12)
    f.box(('Metal', 'a9b3ad'), 5, 12.9, 2.3, 3.45, -.12, -.05, b.mid, True)
    f.quad(('Metal', '6f2a22'), 12.9, 14.1, 2.5, 3.5, -.14)
    for i in range(48):
        f.quad(('Metal', '77201a'), 4.95+i*.19, 5.0+i*.19, .05, 2.3, -.108, b.near)
        if i < 41:
            f.quad(('Metal', '8b9690'), 5.03+i*.19, 5.08+i*.19, 2.32, 3.43, -.038, b.near)
    f.quad(blanco, 3.2, 4.5, .2, 2.75, .014, b.mid)
    f.quad(('Metal', 'a7acad'), 3.35, 3.75, 1.4, 2.5, .027, b.near)
    for g in b.quedan():
        g.wall(negro, 0, g.width, b.base, 4.55)
    b.finish(0, None, False, 0)
    for i in range(9):
        u = 8+i*3
        o.box(blanco, u, u+.14, cota(o, u, .5)-.1, cota(o, u, .5)+1.35, .5, .64, b.mid, True)
    # White slab edge round the terrace, then a glass balustrade.
    for g, w in ((s, W), (o, L)):
        u0 = 0 if g is s else 14
        g.box(('Concrete', 'dfe1df'), u0, w, 4.1, 5, 0, .12, b.core, True)
        for i in range(1, int((w-u0)/2.4)):
            g.quad(('Concrete', 'b9bcba'), u0+i*2.4, u0+i*2.4+.025, 4.1, 5, .134, b.near)
    for g, a, c in ((s, 5.9, 14.2), (o, 14.2, L-7.6)):
        k = max(2, round((c-a)/1.5))
        for side in (0, 1):
            q = [g.at(u, y, -.08-.03*side) for u, y in ((c, 5.05), (a, 5.05), (a, 5.95), (c, 5.95))]
            b.mid.face(('Glass', '8fa6a3'), *(reversed(q) if side else q))
        g.box(ALUMINIO, a, c, 5.95, 6, -.13, -.05, b.mid, True)
        for i in range(k+1):
            u = a+(c-a-.05)*i/k
            g.box(ALUMINIO, u, u+.05, 5, 5.95, -.14, -.05, b.near, True)
    # Roof slab on slim posts over the terrace and the white rear volume.
    alto = Cuerpo(ref, 'Sala alta '+name, [3.4], blanco, zona(s, (W-.1, -13), (2.4, -13), (2.4, -L+.1), (W-.1, -L+.1)), y=4.6, floor=floor)
    f = alto.cara(168)
    f.wall(('Concrete', '3a3d40'), 0, f.width, 0, 3.4, [(.5, f.width-.5, .1, 2.6)], reveal=.15)
    f.quad(HUECO, .5, f.width-.5, .1, 2.6, -.15)
    for i in range(6):
        f.box(ALUMINIO, .5+i*2.2, .56+i*2.2, .1, 2.6, -.13, -.06, alto.near)
    f = alto.cara(258)
    holes = [(2, 3.4, 1, 2.2), (9.5, 12, .1, 2.4), (16, 20.5, .1, 2.6)]
    f.wall(blanco, 0, f.width, 0, 3.4, holes)
    for h in holes:
        f.window(*h, glass=HUECO, frame=BLANCO, cols=max(2, round((h[1]-h[0])/1.1)))
    for u in (4.4, 6.2):
        f.cooler(u, 2.2)
    for u, v in ((8, -1.2), (10.2, -1.2), (12.6, -1.3)):
        o.box(('Metal', 'b9bcb8'), u, u+1, 4.6, 5.9, v-.8, v, b.mid, True)
        o.quad(('Metal', '4d5355'), u+.12, u+.88, 4.95, 5.75, v+.012, b.near)
    for g in alto.quedan():
        g.wall(blanco, 0, g.width, 0, 3.4)
    techo = Cuerpo(ref, 'Cubierta '+name, [.9], gris, zona(s, (W, .1), (-.1, .1), (-.1, -L), (W, -L)), y=8, floor=floor,
                   soffit=('Concrete', '9a9d9d'), roof=('Concrete', 'aaa9a4'))
    for g in techo.quedan():
        g.wall(gris, 0, g.width, 0, .9)
    techo.finish(0, None, False, 4)
    for u, d, y in ((W-.25, -.1, b.base), (5.85, -.15, 5), (.05, -.15, 5), (.05, -7.4, 5), (.05, -13, 5), (10.2, -.2, 5), (W-.25, -7, 5)):
        s.box(('Metal', 'd7dadb'), u-.09, u+.13, y, 8, d-.11, d+.11, b.core, True)
    # Glazed corner room.
    for g, a, c in ((s, .15, 5.75), (o, L-7.3, L-.15)):
        g.quad(('Glass', '93a9ab'), a, c, 5, 7.9, -.3, b.core)
        k = round((c-a)/1.9)
        for i in range(1, k):
            g.box(('Metal', 'c9cdce'), a+(c-a)*i/k-.05, a+(c-a)*i/k+.05, 5, 8, -.3, -.2, b.mid, True)
        g.box(('Metal', 'c9cdce'), a, c, 7.55, 7.68, -.3, -.2, b.near, True)
        g.quad(('Concrete', '6d7172'), a, c, 5, 5.35, -.285, b.near)
    # Tall sign walls, left blank.
    u = L-13
    ring = [o.at(u, 0, .02), o.at(u+7.2, 0, .02), o.at(u+7.2, 0, -.5), o.at(u, 0, -.5)]
    base, top = [(*q[:2], floor+y) for q, y in zip(ring, (7.3, 7.3, 7.3, 7.3))], [(*q[:2], floor+y) for q, y in zip(ring, (11.3, 10, 10, 11.3))]
    b.core.solid(('Concrete', 'b7bab9'), list(reversed(base)), list(reversed(top)))
    o.box(('Metal', '3f4549'), u+7.3, u+11.2, 8.5, 10.5, -.25, .2, b.core, True)
    o.quad(('Metal', '4d5458'), u+7.45, u+11.05, 8.65, 10.35, .215, b.near)


def bodega_negra(ref='w383662614'):
    """Single-storey white wall under a deep black band, with barred doorways."""
    name, blanco, negro = 'Local de la franja negra', ('Concrete', 'dcdbd6'), ('Concrete', '2c2f33')
    floor = nivel(ref)
    b = Cuerpo(ref, name, [6.2], blanco, floor=floor)
    f = b.cara(167)
    W = f.width
    holes = [(1.95, 3.9, .1, 4.5), (5.3, 6.45, .1, 3.5), (7.3, 8.5, .1, 3.35)]
    f.wall(blanco, 0, W, b.base, 4.5, holes, reveal=.35)
    f.wall(negro, 0, W, 4.5, 6.2)
    f.quad(negro, 0, .55, b.base, 4.5, .012, b.mid)
    f.box(('Concrete', 'b9b7b0'), 7.05, 8.75, 3.35, 3.55, 0, .1, b.mid)
    f.box(('Concrete', 'c9c7c0'), 0, W, b.base, .12, 0, .09, b.mid)
    for h in holes:
        f.quad(('Glass', '15191b'), *h, -.35)
        k = round((h[1]-h[0])/.13)
        for i in range(k+1):
            u = h[0]+(h[1]-h[0]-.025)*i/k
            f.quad(NEGRO, u, u+.025, h[2], h[3], -.08, b.near)
        for y in ((.9, 1.8, 2.7, 3.6) if h is holes[0] else (.8, 1.6, 2.4)):
            f.quad(NEGRO, h[0], h[1], y, y+.05, -.07, b.near)
    f.box(('Metal', '6c7073'), .8, 1.7, .5, 1.6, 0, .18, b.near)
    f.quad(HUECO, .9, 1.35, .6, 1.5, .195, b.near)
    for a, y, c, z in ((.6, 3.2, 1.3, 3.9), (4.2, 3.6, 5, 4.3), (8.9, 1.2, 9.5, 2.1), (4.1, .2, 5.1, .7)):
        f.shape(('Concrete', 'c4c1b8'), [(c, y+.1), (a, y), (a+.15, z), (c-.1, z-.15)], .013, b.near)
    # Empty yellow frame at the east end of the band.
    ocre = ('Metal', 'd8a021')
    for a, c, y, z in ((8.25, 9.75, 4.3, 4.56), (8.25, 9.75, 6.3, 6.56), (8.25, 8.51, 4.56, 6.3), (9.49, 9.75, 4.56, 6.3)):
        f.box(ocre, a, c, y, z, 0, .28, b.mid, True)
    f.quad(('Concrete', 'd9dad4'), 8.51, 9.49, 4.56, 6.3, .1, b.mid)
    e = b.cara(79)
    e.wall(negro, 0, e.width, b.base, 6.2, [(1.2, 2.1, .1, 2.2)], reveal=.15)
    e.quad(('Metal', '4b5154'), 1.2, 2.1, .1, 2.2, -.15)
    for u in (4.5, 9.5):
        poste(b, e, u, .1, b.base+.3, 5.8, .05, ('Metal', 'd4d5d1'), 6, b.near)
    for g in b.quedan():
        g.wall(negro if g.width > 15 else blanco, 0, g.width, b.base, 6.2)
    b.finish(.25, negro, False, 2)
    # Rusted roof frame left over from a canopy.
    oxido = ('Metal', '7a6a5e')
    for u in (1.5, 4.5, 7.5):
        tirante(b.mid, oxido, e, (u, 6.2), (u, 7.6), -3.2, .05)
        tirante(b.mid, oxido, e, (u, 7.6), (u, 6.5), -3.2, .05, .9)
    for d, y in ((-3.2, 7.6), (-1.8, 7.22), (-.4, 6.85), (.9, 6.5)):
        tirante(b.mid, oxido, e, (.9, y), (8.4, y), d, .04)
    tirante(b.near, oxido, f, (1, 6.3), (1, 7.5), -1, .05)
    tirante(b.near, oxido, f, (-.4, 7), (1.6, 7.1), -1, .05)


def casa_aleros(ref='w383665938'):
    """White two-storey house with small tiled eaves, grid windows and yellow awnings."""
    name, blanco, teja = 'Casa de los toldos amarillos', ('Concrete', 'e7e6e0'), ('Concrete', 'a35a43')
    floor, H = nivel(ref), 7.6
    s = borde(ref, 168, floor)
    W, L = s.width, 10.86
    a, c = 2.55, 3.65
    b = Cuerpo(ref, name, [4, 3.6], blanco, zona(s, (W, 0), (c, 0), (c, -1.1), (a, -1.1), (a, 0), (0, 0), (0, -L), (W, -L)), floor=floor)
    s.part, s.near = b.core, b.near
    lona = ('Concrete', 'eadcae')
    for g, w in ((b.cara(168, a), a), (b.cara(168, W-c), W-c)):
        up, lo = (.35, w-.3, 5.35, 6.75), (.25, w-.25, .35, 2.9)
        g.wall(blanco, 0, w, b.base, H, [up, lo], reveal=.14)
        g.window(*up, reveal=.14, glass=HUECO, frame=BLANCO, cols=6, rows=3, bar=.05)
        g.window(*lo, reveal=.14, glass=('Glass', '243133'), frame=('Metal', 'e9e7e0'), cols=2, rows=1, bar=.1)
        g.box(blanco, up[0]-.1, up[1]+.1, 5.2, 5.35, 0, .14, b.mid)
        g.box(blanco, 0, w, 4.15, 4.3, 0, .06, b.mid)
        toldo(b, g, lona, [(0, .02), (w, .02)], [(-.08, 1.05), (w+.08, 1.05)], 3.2, 4.1, .24)
        g.quad(('Concrete', 'dcae3c'), -.08, w+.08, 3.02, 3.2, 1.062, b.mid)
        p, q, r, t = (g.at(u, y, d) for u, y, d in ((w+.2, 7.15, .8), (-.2, 7.15, .8), (-.2, 7.72, 0), (w+.2, 7.72, 0)))
        faldon(b, teja, p, q, r, t, .24, .05)
        g.quad(('Concrete', '6e4034'), -.2, w+.2, 7.03, 7.15, .8, b.mid)
        b.mid.face(('Concrete', 'd9d6cd'), g.at(-.2, 7.03, .8), g.at(w+.2, 7.03, .8), g.at(w+.2, 7.03, 0), g.at(-.2, 7.03, 0))
        for u in (-.2, w+.2):
            b.mid.face(('Concrete', '8b4a38'), *[g.at(u, y, d) for y, d in (((7.03, 0), (7.72, 0), (7.15, .8), (7.03, .8)) if u > 0 else ((7.03, .8), (7.15, .8), (7.72, 0), (7.03, 0)))])
    g = b.cara(168, c-a)
    door = (.15, .95, 4.3, 6.6)
    g.wall(blanco, 0, g.width, b.base, H, [door], reveal=.12)
    g.window(*door, reveal=.12, glass=HUECO, frame=BLANCO, cols=4, rows=6, bar=.035)
    s.box(blanco, a, c, 4, 4.3, -1.1, 0, b.mid, True)
    s.railing(BLANCO, a, c, 4.3, .95, -.08, .13)
    s.panel(('Concrete', 'd5d8d2'), c+.3, W-.2, 4.42, 5.05, 0, .06)
    e = b.cara(77)
    holes = [(2.5, 4, 5.2, 6.5), (6.5, 8, 5.2, 6.5), (3, 4.4, 1, 2.4)]
    e.wall(blanco, 0, e.width, b.base, H, holes)
    for h in holes:
        e.window(*h, glass=HUECO, frame=BLANCO, cols=3, rows=2)
    for g in b.quedan():
        g.wall(blanco, 0, g.width, b.base, H)
    poste(b, s, .12, .1, .1, 7, .05, ('Metal', 'cfcfc8'), 6, b.near)
    b.finish(.35, ('Concrete', 'bdbab1'), False, 1)


def solar_cercado(ref='w383665948', otro='w383665947'):
    """Two cleared plots: empty marked asphalt and grass behind a teal mesh fence."""
    verde = ('Metal', '1f8f7e')
    for k, r in enumerate((ref, otro)):
        floor = nivel(r)
        part, mid = scene.part('Edificios', f'Solar · {r}'), scene.part('Edificios', f'Mid Cerca del solar · {r}')
        near = scene.part('Detalle de fachadas', f'Near Detalle solar · {r}')
        scene.sheet(part, ('Concrete', '83827e'), Polygon(scene.data[r]['points']), scene.walk_y, offset=-.01)
        n = borde(r, 348, floor, part, near)
        W = n.width
        scene.sheet(mid, ('Foliage', '6f8444'), Polygon(zona(n, (.2, -1.6), (W-.2, -1.6), (W-.2, -.4), (.2, -.4))), scene.walk_y, offset=.03)
        for i in range(int(W/2.5)+1):
            scene.sheet(near, ('Concrete', 'dfe0dc'), Polygon(zona(n, (.2+i*2.5, -11.5), (.32+i*2.5, -11.5), (.32+i*2.5, -6.8), (.2+i*2.5, -6.8))), scene.walk_y, offset=.02)
        k = 4
        for i in range(k):
            a, c = W*i/k, W*(i+1)/k
            y, z = cota(n, a, -.2), cota(n, c, -.2)
            for d, order in ((-.2, (0, 1, 2, 3)), (-.215, (3, 2, 1, 0))):
                q = [n.at(c, z+.1, d), n.at(a, y+.1, d), n.at(a, y+2, d), n.at(c, z+2, d)]
                part.face(verde, *[q[j] for j in order])
            tirante(mid, ('Metal', 'a6aaa8'), n, (a, y+2), (c, z+2), -.2, .025)
            for u, h in ((a+.05, y), (c-.05, z)):
                tirante(mid, ('Metal', 'a6aaa8'), n, (u, h-.2), (u, h+2.1), -.25, .035)
            for j in range(1, 4):
                u = a+(c-a)*j/4
                n.quad(('Metal', '187667'), u, u+.03, min(y, z)+.15, min(y, z)+1.95, -.18, near)


def portico_parqueo(ref='w383665946'):
    """Gateway of an empty paved lot: a wide blank panel on two painted pillars."""
    floor = nivel(ref)
    part, mid = scene.part('Edificios', f'Pórtico del solar · {ref}'), scene.part('Edificios', f'Mid Pórtico del solar · {ref}')
    near = scene.part('Detalle de fachadas', f'Near Detalle pórtico · {ref}')
    scene.sheet(part, ('Concrete', '7f7e7a'), Polygon(scene.data[ref]['points']), scene.walk_y, offset=-.01)
    n = borde(ref, 349, floor, part, near)
    W, g = n.width, max(cota(n, 0), cota(n, n.width))
    naranja, rojo, hondo = ('Concrete', 'd9692b'), ('Concrete', 'a6332c'), ('Concrete', '23262a')
    n.box(naranja, 0, 1, g-.6, g+6.6, -1, -.1, part, True)
    n.box(rojo, W-2.6, W-.05, g-.6, g+4.7, -1.1, -.1, part, True)
    n.quad(naranja, W-2.6, W-2.2, g-.3, g+4.7, -.086, mid)
    # Mural field, red middle and a dark grille on the outer half of the pier.
    for i, (c, y) in enumerate((('3f6f97', 3.4), ('6d8fa6', 2.6), ('2e4b66', 3.1))):
        n.quad(('Concrete', c), W-2.6+i*.2, W-2.42+i*.2, g+.1, g+y, -.072, near)
    n.quad(hondo, W-1.48, W-.05, g-.3, g+4.5, -.086, mid)
    for i in range(9):
        n.box(('Metal', '4a4e52'), W-1.44+i*.16, W-1.4+i*.16, g-.3, g+4.5, -.084, -.05, near, True)
    for u in (1.2, W-1.3):
        n.box(('Metal', '5d5852'), u, u+.2, g-.3, g+5, -.75, -.55, mid, True)
    marco, panel = ('Metal', '3aa79c'), ('Metal', '6e2a30')
    n.box(('Metal', '4b4540'), .9, W-.9, g+4.95, g+7.15, -.8, -.45, part, True)
    n.quad(panel, 1, W-1, g+5.05, g+7.05, -.436)
    for a, c, y, z, col in ((.95, W-.95, 6.98, 7.1, marco), (.95, W-.95, 5, 5.1, ('Metal', 'd9b23c')), (.95, 1.07, 5, 7.1, ('Metal', 'd9b23c')), (W-1.07, W-.95, 5, 7.1, marco)):
        n.quad(col, a, c, g+y, g+z, -.42, mid)
    for i in range(6):
        u = 2+i*(W-4)/5
        tirante(near, ('Metal', '6b6660'), n, (u, g+7.1), (u, g+7.7), -.6, .02)
        n.box(('Metal', '3a3d3f'), u-.12, u+.12, g+7.6, g+7.8, -.62, -.3, near, True)
    # Low black wall with plain discs.
    w = borde(ref, 257, floor, part, near)
    muro_y = max(cota(w, 0), cota(w, 6))
    w.box(hondo, 1.1, 6.5, muro_y-.5, muro_y+2.1, -2.85, -2.6, part, True)
    for i, (c, y, r) in enumerate((('d9dcd8', 1.3, .42), ('c4703a', .8, .3), ('8fb0b8', 1.5, .3), ('d9dcd8', .7, .28), ('d3b257', 1.35, .36))):
        u = 1.8+i*.98
        w.shape(('Concrete', c), [(u+r*cos(-k*tau/12), muro_y+y+r*sin(-k*tau/12)) for k in range(12)], -2.586, near)
    back = Front(part, near, w.at(1.1, 0, -2.85)[:2], w.at(6.5, 0, -2.85)[:2], floor)
    for i, (c, y, r) in enumerate((('d9dcd8', 1.2, .4), ('8fb0b8', .9, .3), ('c4703a', 1.5, .3), ('d3b257', .8, .32))):
        back.shape(('Concrete', c), [(1+i*1.15+r*cos(-k*tau/12), muro_y+y+r*sin(-k*tau/12)) for k in range(12)], .014, near)
    # Barrier machine on its island, arm up.
    u, d = 5.8, -2.4
    y = cota(n, u, d)
    n.box(('Concrete', 'd8ab2e'), u-.5, u+.5, y-.2, y+.16, d-1.1, d+1.1, mid, True)
    n.box(('Metal', '1f4fa8'), u-.2, u+.2, y+.16, y+1.25, d-.2, d+.2, mid, True)
    n.box(('Metal', '1f4fa8'), u-.2, u+.2, y+.16, y+1.45, d-.95, d-.55, mid, True)
    tirante(mid, ('Metal', 'e8e6e0'), n, (u+.1, y+1.05), (u+1, y+4.2), d, .04)
# Calle 49 north side, the twin towers and the seven-storey block --------------
def restaurante_crema(ref='w383654383'):
    """Cream two-storey restaurant over an open ground floor, with a tall tiled entrance box."""
    name, crema, teja = 'Restaurante crema', ('Concrete', 'd6ccb9'), ('Concrete', '6b4236')
    granito, cafe = ('Concrete', '55585b'), ('Concrete', '4c3a30')
    floor = nivel(ref)
    ring = [tuple(p) for p in scene.data[ref]['points'][:-1]]
    pieces = [Front(None, None, p, q, floor) for p, q in zip(*(lambda r: (r, r[1:]))(list(orient(Polygon(ring), 1).exterior.coords)))]
    norte = [f for f in pieces if f.n[1] < -.9]
    ala, salida, oeste = (min(norte, key=lambda f: abs(f.width-w)) for w in (16.27, 7.39, 8.59))
    g = cota(ala, 8)
    a = Cuerpo(ref, name, [4.3], crema, zona(ala, (0, 0), (ala.width, 0), (ala.width, -21.6), (0, -21.6)), y=g+4.1, floor=floor, soffit=('Concrete', 'c9bfae'))
    f = a.cara(348)
    W = f.width
    holes = [(u, u+2.2, 1.35, 3.35) for u in (1.7, 6.9, 12.1)]
    f.wall(crema, 0, W, 0, 4.3, holes, reveal=.35)
    for h in holes:
        f.window(*h, reveal=.35, glass=('Glass', '6f8a9a'), frame=NEGRO, cols=2, bar=.06)
        for p, q, y, z in ((h[0]-.25, h[1]+.25, 1.1, 1.35), (h[0]-.25, h[1]+.25, 3.35, 3.6), (h[0]-.25, h[0], 1.35, 3.35), (h[1], h[1]+.25, 1.35, 3.35)):
            f.box(cafe, p, q, y, z, 0, .2, a.mid, True)
    for q in a.quedan():
        q.wall(crema, 0, q.width, 0, 4.3)
    a.finish(0, None, False, 3)
    banda(a.core, f, teja, -.1, W+.1, 4.1, 4.42, 0, .5)
    banda(a.near, f, ('Concrete', '52332a'), -.1, W+.1, 4.0, 4.1, 0, .4)
    b = Cuerpo(ref, 'Planta baja '+name, [g+4.1], ('Concrete', 'a79c8a'), zona(ala, (0, -3.2), (W, -3.2), (W, -21.5), (0, -21.5)), floor=floor)
    f = b.cara(348)
    f.wall(('Concrete', '7d7061'), 0, W, b.base, g+4.1, [(.8, 4.6, g+1.1, g+2.8), (5.8, 10.3, g+1.1, g+2.8), (11.6, 13, g, g+2.6)], reveal=.2)
    for h in ((.8, 4.6, g+1.1, g+2.8), (5.8, 10.3, g+1.1, g+2.8), (11.6, 13, g, g+2.6)):
        f.window(*h, reveal=.2, glass=HUECO, frame=('Metal', '5a463a'), cols=max(1, round((h[1]-h[0])/1.3)), bar=.07)
    for q in b.quedan():
        q.wall(b.wall, 0, q.width, b.base, g+4.1)
    patio(ref, 'Portal', zona(ala, (0, 0), (W, 0), (W, -3.3), (0, -3.3)), 'a8a298', .03, False)
    for u in (.3, 4, 8, 12):
        ala.box(cafe, u, u+.4, g-.4, g+4.1, -.5, -.1, b.mid, True)
    # Entrance box on the bump of the outline, its low rear volume and canopy.
    c = Cuerpo(ref, 'Volumen de entrada '+name, [g+7.6], crema, zona(salida, (0, 0), (salida.width, 0), (salida.width, -3.4))+zona(oeste, (0, 0), (oeste.width, 0), (oeste.width, -24.6), (-salida.width, -24.6)), floor=floor)
    f = c.cara(348, 7.39)
    w = f.width
    f.wall(granito, 0, w, c.base, g+5.6, [(3.6, 6.4, g, g+2.8)], reveal=.9)
    f.quad(HUECO, 3.6, 6.4, g, g+2.8, -.9)
    f.wall(crema, 0, w, g+5.6, g+7.6)
    for i in range(1, 5):
        f.quad(('Concrete', '3f4245'), i*w/5, i*w/5+.03, c.base, g+5.6, .012, c.near)
    for y in (1.4, 2.8, 4.2):
        f.quad(('Concrete', '3f4245'), 0, 3.6 if y < 2.9 else w, g+y, g+y+.03, .012, c.near)
    f.quad(('Concrete', 'b9452f'), .5, 2.1, g+2, g+2.9, .03, c.mid)
    f = c.cara(348, 8.59)
    hs = [(1.2, 3.4, g+4.7, g+6.3), (5, 7.2, g+4.7, g+6.3), (1.2, 7.2, g+.9, g+2.9)]
    f.wall(crema, 0, f.width, c.base, g+7.6, hs, reveal=.25)
    for h in hs:
        f.window(*h, reveal=.25, glass=VIDRIO, frame=NEGRO, cols=max(2, round((h[1]-h[0])/1.3)))
    f = c.cara(258)
    hs = [(u, u+2, g+4.7, g+6.3) for u in (3, 9, 15, 20)]
    f.wall(crema, 0, f.width, c.base, g+7.6, hs)
    for h in hs:
        f.window(*h, glass=VIDRIO, frame=NEGRO)
    for q in c.quedan():
        q.wall(crema, 0, q.width, c.base, g+7.6)
    c.finish(.2, teja, False, 3)
    caja = zona(salida, (-.35, .35), (w+.35, .35), (w+.35, -8), (-.35, -8))
    prisma(c.core, ('Concrete', 'ded5c3'), caja, floor+g+5.6, floor+g+10.2)
    tejado(c, caja, g+10.25, 1.1, teja, .45, .5, paso=.7)
    salida.box(('Concrete', 'cfc4af'), .3, w-.3, g+6.5, g+9.4, .35, .43, c.mid, True)
    salida.box(BLANCO, -4.2, .4, g+3.5, g+3.8, -3.3, -1, c.core, True)
    for u in (-3.9, -2):
        salida.box(('Metal', 'd9dad6'), u, u+.12, g-.3, g+3.5, -1.3, -1.18, c.mid, True)
    salida.box(('Concrete', '7a4a34'), .2, 2.6, g-.5, g+.75, .5, 1.2, c.mid, True)
    seto(c, salida, .3, 2.5, g+.6, g+1.2, .55, 1.15, size=.5, solid=False)


def local_torre_gris(ref='w108848617'):
    """Grey blind volume over a white slab canopy, between navy wings, with a glazed pylon."""
    name, gris, marino = 'Local del pórtico blanco', ('Concrete', 'a5a8a8'), ('Concrete', '33476a')
    claro = ('Concrete', 'dfe0dd')
    floor = nivel(ref)
    n, e = (borde(ref, k, floor) for k in (348, 78))
    W = n.width
    g = cota(n, W/2)
    b = Cuerpo(ref, name, [g+6.3], ('Concrete', 'd9d4c8'), floor=floor)
    f = b.cara(348)
    f.wall(gris, 0, 13, g+4.3, g+6.3)
    f.wall(marino, 13, 18.6, b.base, g+6.3, [(16.2, 17.6, g+.1, g+2.6)], reveal=.2)
    f.quad(HUECO, 16.2, 17.6, g+.1, g+2.6, -.2)
    f.wall(gris, 18.6, W, b.base, g+6.3, [(20.4, 22.2, g+.1, g+2.8)], reveal=.2)
    f.quad(HUECO, 20.4, 22.2, g+.1, g+2.8, -.2)
    f.wall(claro, 0, 5, b.base, g+4.3)
    f.box(('Metal', '8a4f43'), 2, 3, g+1.1, g+2.2, 0, .16, b.mid, True)
    f.wall(('Concrete', '6b6e70'), 5, 13, b.base, g+4.3, [(5.4, 12.6, g, g+3.9)], reveal=2.4)
    f.quad(('Glass', '262d31'), 5.4, 12.6, g, g+3.9, -2.4)
    for i in range(6):
        f.box(('Metal', '767c7e'), 5.4+i*1.424, 5.48+i*1.424, g, g+3.9, -2.38, -2.28, b.mid if i % 2 else b.near, True)
    f.box(claro, 8.9, 9.25, g-.3, g+4.3, -.5, -.15, b.core, True)
    f.panel(('Concrete', 'b9bec2'), 13.6, 15.7, g+3.9, g+5.9, 0, .06)
    for u, v in ((4.6, 13), (18.9, W-.5)):
        f.box(claro, u, v, g+4.35, g+4.85, 0, 1.9, b.core)
        f.box(('Concrete', 'c5c8c6'), u+.1, v-.1, g+4.3, g+4.35, .1, 1.8, b.near)
    f.box(('Concrete', 'bdbab2'), 5, 13, g-.3, g+.12, 0, .8, b.mid)
    matas(b, f, 3.4, 5, .5, 1.2, .9)
    f = o = b.cara(258, 10.56)
    f.wall(('Concrete', 'b9bcbc'), 0, f.width, b.base, g+6.3)
    for u in (4.9, 6.8, 8.7):
        f.box(marino, u, u+1.75, b.base, g+6.15, 0, .08, b.mid, True)
    for q in b.quedan():
        hs = [(3+i*6, 4.4+i*6, 3.4, 4.5) for i in range(int(q.width//6))] if abs(q.width-25.38) < .1 else []
        q.wall(b.wall, 0, q.width, b.base, g+6.3, hs)
        for h in hs:
            q.window(*h)
    b.finish(.4, claro, False, 4)
    t = Cuerpo(ref, 'Volumen ciego '+name, [6], gris, zona(n, (10, -4), (24, -4), (24, -16), (10, -16)), y=g+6.3, floor=floor)
    for q in t.quedan():
        q.wall(gris, 0, q.width, 0, 6)
        k = round(q.width/2.8)
        for i in range(1, k):
            q.quad(('Concrete', '8f9393'), i*q.width/k, i*q.width/k+.025, 0, 6, .012, t.near)
        q.quad(('Concrete', '8f9393'), 0, q.width, 3, 3.03, .014, t.near)
    t.finish(.3, ('Concrete', 'bcbfbe'), False, 1)
    # Pylon at the corner: pale posts, cross beams and a glazed grid along the side.
    blanco = ('Concrete', 'd8dad8')
    H = g+12.6
    for u in (.05, 4.3):
        o.box(blanco, u, u+.5, b.base, H, -.45, .1, b.core, True)
    for y in (g+6.4, g+9.4, H-.45):
        o.box(blanco, .5, 4.35, y, y+.35, -.35, 0, b.mid, True)
    for side in (0, 1):
        q = [o.at(u, y, -.15-.04*side) for u, y in ((4.3, g+6.7), (.55, g+6.7), (.55, H-.4), (4.3, H-.4))]
        b.mid.face(('Glass', '5d7482'), *(reversed(q) if side else q))
    for i in range(1, 4):
        o.box(('Metal', 'b9bfc0'), .55+i*.94, .61+i*.94, g+6.7, H-.4, -.14, -.06, b.near, True)
    for y in (7.7, 8.6, 10.6, 11.5):
        o.box(('Metal', 'b9bfc0'), .55, 4.3, g+y, g+y+.06, -.14, -.07, b.near, True)
    # Blank sign tower and party wall on the east side.
    L = e.width
    e.box(('Concrete', 'e6e7e4'), L-7.4, L-4.2, b.base, g+11.6, -.6, .12, b.core, True)
    e.box(('Metal', '9aa0a2'), L-4, L-.2, g+6.9, g+10.4, -.35, -.1, b.core, True)
    e.quad(('Metal', 'e7eaea'), L-3.9, L-.3, g+7, g+10.3, -.085, b.mid)
    for u in (L-3.4, L-1):
        tirante(b.mid, ('Metal', '6f7577'), e, (u, g+6.3), (u, g+7), -.25, .05)


def cerca_calle(ref, a, q, puerta):
    """Teal bar fence on a concrete plinth along the sidewalk, open at the driveway."""
    floor = nivel(ref)
    mid, near = scene.part('Edificios', f'Mid Cerca de la calle · {ref}'), scene.part('Edificios', f'Near Cerca de la calle · {ref}')
    f = Front(mid, near, a, q, floor)
    teal, zocalo = ('Metal', '4f8f96'), ('Concrete', 'bdbab0')
    for u0, u1 in ((0, puerta[0]), (puerta[1], f.width)):
        n = max(1, round((u1-u0)/2.6))
        for i in range(n):
            u, v = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
            y = max(cota(f, u), cota(f, v))
            f.box(zocalo, u, v, min(cota(f, u), cota(f, v))-.2, y+.45, -.1, .1, mid, True)
            for h in (.58, 1.55):
                f.box(teal, u, v, y+h, y+h+.05, -.025, .025, mid if h > 1 else near, True)
            f.box(teal, u-.03, u+.03, y+.45, y+1.65, -.035, .035, near, True)
            m = max(1, round((v-u)/.13))
            for j in range(1, m):
                x = u+(v-u)*j/m
                f.quad(teal, x-.012, x+.012, y+.5, y+1.62, .03, near)
    u = puerta[1]
    f.box(('Concrete', '5a524c'), u-.35, u+.35, cota(f, u)-.2, cota(f, u)+2.7, -.35, .35, mid, True)


def casona_toldos(ref='w383654384'):
    """White two-storey restaurant whose cranked front carries long blue awnings."""
    name, blanco, lona = 'Casona de los toldos azules', ('Concrete', 'ebebe6'), ('Concrete', '3578cc')
    floor = nivel(ref)
    ring = list(orient(Polygon(scene.data[ref]['points']), 1).exterior.coords)
    fs = [Front(None, None, p, q, floor) for p, q in zip(ring, ring[1:])]
    frente = [min(fs, key=lambda f: abs(f.width-w)) for w in (6.63, 3.36, 13.04)]
    g = max(cota(f, u) for f in frente for u in (0, f.width))
    alto = Cuerpo(ref, name, [4.4], blanco, y=g+3.4, floor=floor, soffit=('Concrete', 'dcdcd6'))
    bajo = Cuerpo(ref, 'Planta baja '+name, [g+3.4], ('Concrete', 'd9d9d2'), list(Polygon(ring).buffer(-1.9, join_style='mitre').simplify(.05).exterior.coords)[:-1], floor=floor)
    for f0 in frente:
        f = min((alto.edges[i] for i in range(len(alto.edges))), key=lambda q: abs(q.width-f0.width))
        alto.done.add(alto.edges.index(f))
        w = f.width
        fin = w-2.3 if w > 10 else w
        f.wall(blanco, 0, w, 0, 1.05)
        f.wall(blanco, 0, w, 3.2, 4.4)
        f.quad(('Glass', '4c5a58'), 0, w, 1.05, 3.2, -1)
        # Floor of the gallery and its rail.
        alto.core.face(('Concrete', 'bdbbb2'), f.at(0, .2, -1), f.at(w, .2, -1), f.at(w, .2, 0), f.at(0, .2, 0))
        alto.core.face(('Concrete', 'd5d4cd'), f.at(0, 3.2, 0), f.at(w, 3.2, 0), f.at(w, 3.2, -1), f.at(0, 3.2, -1))
        for y in (1.25, 1.5, 1.75):
            f.box(('Metal', '8a8f90'), .05, w-.05, y, y+.04, -.12, -.08, alto.near, True)
        k = max(1, round(w/1.6))
        for i in range(k+1):
            u = .02+(w-.1)*i/k
            f.box(('Metal', '8a8f90'), u, u+.05, 1.05, 1.8, -.13, -.07, alto.near, True)
            f.quad(('Metal', 'cfd4d2'), u, u+.06, 1.05, 3.2, -.98, alto.near)
        m = max(2, round(w/.62))
        for i in range(m):
            u = (i+.5)*w/m
            f.quad(('Concrete', '6f7170'), u-.06, u+.06, 3.95, 4.2, .012, alto.near)
        f.box(blanco, 0, w, 4.28, 4.42, 0, .1, alto.mid, True)
        cols = [.2] if w < 4 else [.25, w-.3] if w < 8 else [.25, 3.7, 7.2, 10.6, 12.8]
        for u in cols:
            poste(bajo, f, u, -.25, bajo.base-f.floor+bajo.floor, 0, .15, BLANCO, 10)
        if w > 10:
            f.box(blanco, fin-.12, fin+.12, 0, 3.3, -1, .05, alto.core, True)
            toldo(alto, f, ('Concrete', '3a8ae6'), [(fin+.15, .03), (w, .03)], [(fin+.15, 1.5), (w, 1.5)], 1.95, 3.15, .2)
            f.quad(HUECO, fin+.5, w-.5, .3, 2.5, -.985, alto.mid)
    # One awning line follows the crank of the front.
    f = frente[1]
    def punto(h, u, d):
        x, z, _ = h.at(u, 0, d)
        return (x-f.p[0])*f.a[0]+(z-f.p[1])*f.a[1], (x-f.p[0])*f.n[0]+(z-f.p[1])*f.n[1]
    n7, n3, n13 = frente
    y = alto.floor-floor
    for h, a, c, d0, d1 in ((n7, 0, n7.width, -.1, .65), (n3, 0, n3.width, -.65, -.43), (n13, 0, n13.width-2.3, .43, 0)):
        h.floor = alto.floor
        toldo(alto, h, lona, [(a, .03), (c, .03)], [(a+d0, 1.15), (c+d1, 1.15)], 2.35, 3.25, .22)
        h.floor = floor
    for h in bajo.quedan():
        north = h.n[1] < -.6 and h.width > 1.5
        h.wall(bajo.wall, 0, h.width, bajo.base, g+3.4, [(.2, h.width-.2, g+.15, g+2.9)] if north else [], reveal=.12)
        if north:
            h.quad(('Glass', '2b3634'), .2, h.width-.2, g+.15, g+2.9, -.12)
            k = max(2, round(h.width/1.25))
            for i in range(k+1):
                u = .2+(h.width-.48)*i/k
                h.box(('Metal', 'd5d8d4'), u, u+.08, g+.15, g+2.9, -.11, -.03, bajo.near, True)
    alto.finish(0, None, True, 3)
    patio(ref, 'Portal', ring[:-1], 'b5aea2', .02, False)
    for h in (n7, n13):
        h.box(('Concrete', 'c0703c'), 0, h.width-(2.4 if h is n13 else 0), g-.4, g+.14, -.3, 0, bajo.mid, True)
    for u in (n13.width-1.9, n13.width-.9):
        cilindro(bajo.mid, ('Metal', '2a63b4'), n13.at(u, g+.1, -.9), n13.at(u, g+1.75, -.9), .42, 12)
        n13.box(('Metal', '2a63b4'), u-.18, u+.18, g+1.75, g+1.88, -1.08, -.72, bajo.near, True)
    cerca_calle(ref, (-483.5, -940.9), (-506, -936.5), (10.6, 16.1))


def torres_gemelas(ref='w383649417'):
    """Twin 24-storey towers with paired dark balconies over a salmon parking podium."""
    name, rosa, pardo = 'Torres gemelas', ('Concrete', 'c9a596'), ('Concrete', '8f6c5e')
    crema, claro = ('Concrete', 'dcd4cd'), ('Concrete', 'ece8e2')
    tostado = ('Concrete', 'c3ada0')
    floor = nivel(ref)
    s, se, o = (borde(ref, k, floor) for k in (167, 143, 232))
    W = s.width
    g = cota(s, W/2)
    p = Cuerpo(ref, 'Podio '+name, [9.2], rosa, y=g+3.6, floor=floor, soffit=('Concrete', 'd9cfc6'), roof=('Concrete', 'a39a92'))
    H = 9.2
    f = p.cara(167)
    # Dark recessed stair bay beside two parking openings, under a white soffit.
    huecos = [(18.6, 21.9, .9+3*i, 2.3+3*i) for i in range(3)]+[(1.2, 8.5, .9+3*i, 2.3+3*i) for i in range(3)]
    f.wall(rosa, 0, 22.3, 0, H, huecos, reveal=.8)
    for h in huecos:
        f.quad(('Concrete', '2c2d2e'), *h, -.8)
    f.wall(claro, 27, W, 0, H)
    f.wall(rosa, 22.3, 27, H-1, H)
    f.recess(pardo, 22.3, 27, 0, H-1, -1.8, 0)
    f.quad(pardo, 22.3, 24.3, 0, H-1, -1.8)
    f.quad(('Concrete', 'b79585'), 24.3, 27, 0, H-1, -1.8)
    f.quad(('Concrete', 'efece6'), 22.3, 27, H-1, H-.85, .012, p.mid)
    for a, y, c, z in ((13.1, 1.2, 13.3, 8.3), (3.2, 7.9, 6.4, 8.1), (9.6, 6.7, 12, 6.85), (28.2, 5.4, 31.5, 5.52), (16, 7.4, 16.14, 8.8)):
        f.shape(('Concrete', 'e5dcd2'), [(c, y+.07), (a, y), (a+.05, z), (c-.03, z+.05)], .013, p.near)
    f = p.cara(143)
    f.wall(claro, 0, f.width, 0, H)
    for i in range(1, 3):
        f.quad(('Concrete', 'cfc8c0'), 0, f.width, i*3, i*3+.03, .012, p.near)
    for q in p.quedan():
        # One long slot per parking level, divided by wide piers.
        hs = [(1.6, q.width-1.6, .9+3*j, 2.2+3*j) for j in range(3)] if q.width > 11 else []
        q.wall(rosa, 0, q.width, 0, H, hs, reveal=.5)
        k = max(1, int(q.width//7))
        for h in hs:
            q.quad(('Concrete', '2c2d2e'), *h, -.5)
            for i in range(1, k):
                u = h[0]+(h[1]-h[0])*i/k
                banda(p.mid, q, rosa, u-.9, u+.9, h[2], h[3], -.5, 0)
    p.finish(.9, ('Concrete', 'd8c0b4'), False, 4)
    patio(ref, 'Portal', scene.data[ref]['points'], 'aaa196', 0, False)
    b = Cuerpo(ref, 'Planta baja '+name, [g+3.6], ('Concrete', 'b08d7f'), list(Polygon(scene.data[ref]['points']).buffer(-3.4, join_style='mitre').exterior.coords)[:-1], floor=floor)
    for q in b.quedan():
        ok = q.n[1] > .5 and q.width > 12
        q.wall(b.wall, 0, q.width, b.base, g+3.6, [(4, 12.5, g, g+3)] if ok else [], reveal=.6)
        if ok:
            q.quad(('Concrete', '1f2122'), 4, 12.5, g, g+3, -.6)
            q.quad(('Glass', '2b3335'), 14, 18, g+.1, g+2.8, .013, b.mid)
    for u in (2.2, 7.4, 12.6, 17.6, 22):
        poste(b, s, u, -1.1, b.base, g+3.6, .4, ('Concrete', '8e8d8b'), 10)
    for u in (5, 11, 17, 23, 29):
        poste(b, o, u, -1.1, b.base, g+3.6, .4, ('Concrete', '8e8d8b'), 10)
    # Street corner wall with two louvred gates.
    prisma(b.core, claro, [s.at(27, 0)[:2], s.at(W, 0)[:2], se.at(se.width, 0)[:2], se.at(se.width, 0, -3.6)[:2], s.at(27, 0, -3.6)[:2]], floor+b.base, floor+g+3.61)
    for q, a, c in ((s, 27.5, 30.2), (se, 1, 3.6), (se, 4.3, 6.9)):
        y = cota(q, (a+c)/2)
        q.quad(('Concrete', '4a4644'), a, c, y+.15, y+2.9, .012, b.mid)
        for i in range(13):
            q.box(('Metal', 'd8d2ca'), a, c, y+.22+i*.205, y+.33+i*.205, .015, .05, b.near)
    matas(b, s, 22.6, 26.8, -.95, 1.9, 1.05, n=34)
    matas(b, s, 8.6, 12.2, -.7, 1, 1.1)
    x, z, _ = s.at(4.6, 0, -1)
    poste(b, s, 4.6, -1, cota(s, 4.6)-.1, cota(s, 4.6)+1.3, .09, ('Concrete', '6b5a48'), 6)
    ramas(b.near, x, z, floor+cota(s, 4.6)+1.9, 1.5, .85, 90, size=(.5, .85))
    s.box(('Concrete', 'd3a92f'), 22.4, 27, cota(s, 25)-.2, cota(s, 25)+.16, -.2, -.02, b.mid, True)
    s.box(('Concrete', 'c98678'), .6, 2, cota(s, 1)-.2, cota(s, 1)+1.7, -.7, -.2, b.mid, True)
    rows, high = pisos(0, 2.95, 20), 2.95
    for tower, side in (('w1580945901', 231), ('w1580945902', 53)):
        t = Cuerpo(ref, f'Torre {name} {tower[-1]}', [59], crema, scene.data[tower]['points'][:-1], y=g+12.8, floor=floor)
        f = t.cara(side)
        w = f.width
        k = w/25.68
        win = [(2.8*k, 4.2*k), (19.7*k, 21.2*k)]
        bal = [(7.5*k, 11.7*k), (12.4*k, 16.7*k)]
        f.wall(crema, 0, w, 0, 59, [(a, c, .9, 58.3) for a, c in win]+[(a, c, .1, 58.3) for a, c in bal], reveal=.3)
        for a, c in win:
            f.quad(VIDRIO, a, c, .9, 58.3, -.3)
        for a, c in bal:
            f.quad(HUECO, a, c, .1, 58.3, -.3)
        f.box(claro, 11.75*k, 12.35*k, 0, 60.2, 0, .55, t.core, True)
        for i, (y, _) in enumerate(rows):
            for a, c in bal:
                banda(t.mid, f, claro, a-.1, c+.1, y-.15, y+.95, 0, .5, True)
            if i:
                for a, c in win:
                    f.quad(crema, a, c, y-.65, y+.9, 0, t.mid)
            for u in (.9*k, 5.9*k, 18.2*k, 24*k):
                f.quad(HUECO, u, u+.42, y+1.3, y+1.85, .012, t.mid if i % 2 else t.near)
            if i < 10:
                f.box(claro, 4.9*k, 7.3*k, y-.1, y+.05, 0, .35, t.near)
                f.box(claro, 16.9*k, 19*k, y-.1, y+.05, 0, .35, t.near)
        for q in t.quedan():
            n = max(1, int(q.width//3.4))
            if q.width < 8:
                q.wall(crema, 0, q.width, 0, 59)
                if q.width > 5:
                    for i in range(n):
                        u = (i+.5)*q.width/n
                        q.quad(tostado, u-.8, u+.8, 0, 58.8, .012, t.mid)
                        for y, _ in rows:
                            q.quad(VIDRIO, u-.75, u+.75, y+.9, y+2.25, .024, t.mid)
                continue
            fuste(t, q, crema, 0, 59, rows, [((i+.5)*q.width/n-.75, (i+.5)*q.width/n+.75, .9, 2.25, tostado) for i in range(n)], .2)
        t.finish(1.1, claro, False, 1)
        corona = t.shape.buffer(-2.2, join_style='mitre')
        corona = max(getattr(corona, 'geoms', [corona]), key=lambda q: q.area).simplify(.3)
        prisma(t.core, crema, list(corona.convex_hull.exterior.coords)[:-1] if corona.convex_hull.difference(t.shape).area < .5 else
               zona(f, (w*.3, -2), (w*.7, -2), (w*.7, -7.5), (w*.3, -7.5)), t.floor+59, t.floor+62)


def bloque_miradores(ref='w336197242'):
    """Seven white storeys with blue-grey slab lines, boxed bays and raking corner balconies."""
    name, blanco, linea = 'Bloque de los miradores', ('Concrete', 'e9e9e6'), ('Concrete', '8d97a6')
    verde, jade = ('Glass', '2f6b5c'), ('Glass', '2f8f74')
    floor = nivel(ref)
    n = borde(ref, 347, floor)
    W = n.width
    g = cota(n, W/2)
    ring = [tuple(p) for p in scene.data[ref]['points'][:-1]]
    inset = Polygon(ring).intersection(Polygon(zona(n, (-20, -.9), (W+20, -.9), (W+20, -60), (-20, -60))))
    patio(ref, 'Jardinera', scene.data[ref]['points'], '8d8b84', 0, False)
    b = Cuerpo(ref, name, [g+4.3]+[3.2]*6, blanco, list(inset.simplify(.02).exterior.coords)[:-1], floor=floor)
    H, rows = b.height, pisos(g+4.3, 3.2, 6)
    f = b.cara(347)
    w = f.width
    m1, m2 = (.2, 5.6), (9.2, 14.6)
    # Ground floor glazing between white piers.
    bajos = [(.9, 2, g+.1, g+2.9), (2.9, 5.6, g+.6, g+3), (6.3, 8.9, g+.6, g+3), (9.9, 12.2, g+.6, g+3), (12.9, 15, g+.1, g+3), (16, 18.6, g+.6, g+3)]
    chicas = [(6.2, 7), (7.7, 8.5), (15.1, 15.9), (16.5, 17.3)]
    f.wall(blanco, 0, w, rows[0][0], H, [(18.2, w-.3, rows[0][0]+.1, rows[-1][0]+2.6)], reveal=.3)
    f.quad(('Concrete', 'd0d4d2'), 0, w, b.base, rows[0][0], -.34)
    f.wall(blanco, 0, w, b.base, rows[0][0], bajos, reveal=.3, part=b.mid)
    for h in bajos:
        f.quad(jade, *h, -.3, b.mid)
        for i in range(round((h[1]-h[0])/.9)+1):
            u = h[0]+(h[1]-h[0]-.05)*i/round((h[1]-h[0])/.9)
            f.quad(BLANCO, u, u+.05, h[2], h[3], -.27, b.near)
    f.quad(VIDRIO, 18.2, w-.3, rows[0][0]+.1, rows[-1][0]+2.6, -.3)
    for i, (y, z) in enumerate(rows):
        f.box(linea, 5.6, 9.2, y-.16, y+.16, 0, .14, b.mid)
        f.box(linea, 14.6, 18.1, y-.16, y+.16, 0, .14, b.mid)
        for a, c in chicas:
            f.quad(VIDRIO, a, c, y+1.5, y+2.3, .014, b.mid)
            for p, q, r, s in ((a-.05, a, 1.45, 2.35), (c, c+.05, 1.45, 2.35), (a, c, 2.3, 2.35), (a, c, 1.45, 1.5)):
                f.box(MARCO, p, q, y+r, y+s, 0, .05, b.near)
        if i:
            banda(b.mid, f, blanco, 18.2, w-.3, y-.6, y+.1, -.3, 0, False)
        if i in (1, 2, 4):
            f.cooler(8.1, y+.3)
        for j in range(4):
            f.quad(MARCO, 18.4+j*1.5, 18.46+j*1.5, y+.1, y+2.6, -.27, b.near)
    f.box(blanco, 8.3, 8.9, g+4.3, H, 0, .45, b.core)
    # Two boxed bays: full green glass on the first floor, wide strips above.
    tonos = (jade, ('Glass', '27323c'), ('Glass', '3a5e5a'), ('Glass', '2b3946'), ('Glass', '36525a'), ('Glass', '2c3a42'))
    for a, c in (m1, m2):
        f.box(blanco, a, c, rows[0][0], H+.3, 0, .9)
        for i, (y, z) in enumerate(rows):
            lo, hi = (y+.25, y+2.95) if not i else (y+1.15, y+2.75)
            f.quad(tonos[i], a+.35, c-.35, lo, hi, .915, b.mid)
            f.box(linea, a-.06, c+.06, y-.18, y+.16, .0, 1, b.mid)
            k = 3 if not i else 4
            for j in range(k+1):
                u = a+.35+(c-a-.76)*j/k
                f.box(MARCO if i else ('Metal', '7f9c93'), u, u+.06, lo, hi, .9, .96, b.near)
            f.box(MARCO, a+.35, c-.35, lo-.05, lo, .9, .99, b.near)
            if i in (1, 2, 3, 5):
                u = a+.1 if i % 2 else c-.95
                f.cooler(u, y+.35, .9)
        for u in (a-.12, c-.08):
            f.box(linea, u, u+.2, rows[0][0]-.1, H+.3, .5, .97, b.near, True)
    # Corner balconies that rake outward towards the west.
    linea_b = [(17.9, 0), (18.3, .9), (w+.5, 2.7), (w+.9, -5.5), (w, -5.5)]
    for i, (y, z) in enumerate(rows):
        b.mid.face(blanco, *[f.at(u, y+.16, d) for u, d in reversed(linea_b)])
        b.mid.face(('Concrete', 'cfd1d0'), *[f.at(u, y-.16, d) for u, d in linea_b])
        cinta(b.core, f, linea, linea_b[:4], y-.16, y+.16)
        inner = [(18.35, .8), (w+.4, 2.55), (w+.78, -5.4)]
        if i in (0, 3):
            for side in (0, 1):
                cinta(b.mid, f, jade if i else verde, inner if not side else inner[::-1], y+.16, z-.16)
            for j in range(6):
                u, d = 18.35+(w-17.95)*j/5, .83+1.75*j/5
                f.box(('Metal', '7f9c93'), u-.03, u+.03, y+.16, z-.16, d-.02, d+.04, b.near, True)
        elif i == 4:
            for side in (0, 1):
                cinta(b.mid, f, blanco, inner if not side else inner[::-1], y+.16, y+1.25)
            f.box(('Glass', '2f4a6b'), w-1.3, w+.3, y+1.25, z-.16, 2.2, 2.3, b.mid, True)
        else:
            cinta(b.mid, f, ('Metal', 'd6d9d8'), inner, y+1.12, y+1.2)
            cinta(b.mid, f, ('Metal', 'd6d9d8'), inner[::-1], y+1.12, y+1.2)
            for (a, d), (c, e) in zip(inner, inner[1:]):
                k = round(hypot(c-a, e-d)/.28)
                for j in range(k):
                    u, v = a+(c-a)*j/k, d+(e-d)*j/k
                    cinta(b.near, f, ('Metal', 'd6d9d8'), [(u, v), (u+(c-a)/k*.14, v+(e-d)/k*.14)], y+.16, y+1.15)
    # Other sides: window strips between blue-grey slab lines and pier lines.
    for q in b.quedan():
        if q.width < 5:
            q.wall(blanco, 0, q.width, b.base, H)
        else:
            k = max(1, int(q.width//4.2))
            q.wall(blanco, 0, q.width, b.base, g+4.3)
            fuste(b, q, blanco, g+4.3, H, rows, [((i+.5)*q.width/k-1.1, (i+.5)*q.width/k+1.1, 1.1, 2.6) for i in range(k)], .2)
            for i in range(1, k):
                q.box(linea, i*q.width/k-.08, i*q.width/k+.08, g+4.3, H, 0, .08, b.near)
        for y, _ in rows:
            q.box(linea, 0, q.width, y-.14, y+.14, 0, .07, b.mid if q.width > 10 else b.near)
    b.finish(.9, linea, False, 3)
    techo = [(18, .5), (w+.4, 2.2), (w+.7, -5), (18, -5)]
    prisma(b.core, ('Concrete', 'd3d4d2'), zona(f, *techo), b.floor+H+.02, b.floor+H+.25)
    prisma(b.core, blanco, zona(f, (8, -6), (14, -6), (14, -12), (8, -12)), b.floor+H, b.floor+H+2.8)
    # Shrubs behind a yellow kerb.
    for u0, u1 in ((.6, 5.4), (6.2, 9.4), (10.2, 15.4), (16.2, 21)):
        y = cota(n, (u0+u1)/2, 0)
        matas(b, n, u0, u1, -.45, 1.05, 1.2)
        n.box(('Concrete', 'd0a32c'), u0-.3, u1+.3, y-.2, y+.14, .05, .2, b.mid, True)
    for u in (2.4, 7.4, 13, 17.2):
        x, z = n.at(u, 0, -.45)[:2]
        ramas(b.near, x, z, floor+cota(n, u)+2, .55, .9, 9, ('3c5f2c', '4a6f34', '365a28'), (.5, .9))


for modelar in (torre_curva, casa_azul, bloque_blanco, bloque_aleros, pabellon_lamas, marquesina_azul, torre_galerias, cafe_negro, casa_lamas, garita_policial, torre_capotas, club_terraza, bodega_negra, casa_aleros, solar_cercado, portico_parqueo, restaurante_crema, local_torre_gris, casona_toldos, torres_gemelas, bloque_miradores):
    modelar()
scene.build('street fronts', limit=95000)
