# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · Más frentes de Vía Argentina. Eight buildings composed one by one.

Mapped: outlines, positions and storey tags from OpenStreetMap, street level from
the shared terrain. Measured on open street photos whose cameras were fitted to
mapped corners and warped onto the frontages: bays, openings, slab and sign
heights, colours (about ±0.4 m, ±0.8 m above the fourth storey). Estimated:
recess depths, rear walls, roofs, the school's street side and all of
w1348142753, which no photo shows. Signs are blank on purpose.
"""
from contextlib import contextmanager
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Point, Polygon
from shapely.geometry.polygon import orient

from street_fronts import GLASS, Building, Front, shade
from street_kit import Scene

scene = Scene(__file__, 657)

WHITE, CREAM, GREY = ('Concrete', 'e8e7e1'), ('Concrete', 'ead8ba'), ('Concrete', 'a9abab')
DARK, SHADOW = ('Concrete', '2c2b2b'), ('Concrete', '4a4845')
NIGHT, TEAL, PALE = ('Glass', '1d2529'), ('Glass', '4f8d88'), ('Glass', '93a59b')
FRAME, BLACK, STEEL = ('Metal', 'dfe1de'), ('Metal', '2a2c2e'), ('Metal', '8f9496')
LEAF = ('3f6b2c', '4d7a33', '5b8a3a')


class Wall(Front):
    """Front whose detailed wall is a near part over a plain far wall."""
    quiet = False

    def wedge(self, color, u0, u1, y_wall, y_edge, d0, d1, thick=.08, part=None):
        super().wedge(color, u0, u1, y_wall, y_edge, d0, d1, thick, part or self.mid)

    def recess(self, color, a, b, lo, hi, back, d, part=None):
        if not self.quiet:
            super().recess(color, a, b, lo, hi, back, d, part or self.mid)

    @contextmanager
    def on(self, part):
        old, self.part = self.part, part
        yield self
        self.part = old

    def muro(self, color, y0, y1, wins=(), deep=(), u0=0, u1=None, jamb=None, r=.1):
        """Wall with windows (u0, u1, y0, y1) and deep bays (…, depth[, lining])."""
        u1 = self.width if u1 is None else u1
        bays = [h[:4] for h in deep]
        # Middle distance shows the glass over the plain wall, so the cut wall is near only.
        self.quiet = True
        if wins:
            self.wall(color, u0, u1, y0, y1, [*[h[:4] for h in wins], *bays], part=self.near)
        self.wall(color, u0, u1, y0, y1, bays, d=-.16 if wins else 0)
        self.quiet = False
        for h in wins:
            self.recess(jamb or color, *h[:4], -r, 0, self.near)
        for h in deep:
            self.recess(h[5] if len(h) > 5 else jamb or color, *h[:4], -h[4], 0)

    def vanos(self, holes, d=0, r=.1, **kw):
        """Glazing for a list of openings."""
        with self.on(self.mid):
            for h in holes:
                self.window(*h[:4], d, r, **kw)
        return holes

    def fondo(self, color, u0, u1, y0, y1, d, part=None):
        self.quad(color, u0, u1, y0, y1, d, part or self.mid)

    def tienda(self, u0, u1, y0, y1, d, **kw):
        with self.on(self.mid):
            self.shopfront(u0, u1, y0, y1, d+.08, .08, **kw)

    def cortina(self, u0, u1, y0, y1, d, color=('Metal', '9a9c98')):
        with self.on(self.mid):
            self.shutter(u0, u1, y0, y1, d+.06, .06, color)

    def baranda(self, color, u0, u1, y, h, d, step=.2, mids=0):
        """Light railing: top and bottom rails, upright bars."""
        self.box(color, u0, u1, y+h-.05, y+h, d-.05, d, self.near)
        for i in range(1+mids):
            v = y+.08+i*(h-.13)/(1+mids)
            self.quad(color, u0, u1, v, v+.035, d-.01, self.near)
        n = max(1, round((u1-u0)/step)) if step else 0
        for i in range(n+1 if step else 0):
            u = u0+(u1-u0-.025)*i/n
            self.quad(color, u, u+.025, y+.1, y+h-.05, d-.02, self.near)

    def rieles(self, color, u, y, h, d0, d1, step=.25):
        """Side return of a railing."""
        self.near.face(color, self.at(u, y+h-.05, d0), self.at(u, y+h-.05, d1), self.at(u, y+h, d1), self.at(u, y+h, d0))
        n = max(1, round((d1-d0)/step))
        for i in range(n):
            e = d0+(i+.5)*(d1-d0)/n
            self.near.face(color, self.at(u, y, e), self.at(u, y, e+.025), self.at(u, y+h, e+.025), self.at(u, y+h, e))

    def rotulo(self, color, u0, u1, y0, y1, d=0, thick=.1, edge=None):
        """Blank sign panel, also kept in the middle distance."""
        self.box(edge or (color[0], shade(color[1], .7)), u0, u1, y0, y1, d, d+thick, self.mid, True)
        self.quad(color, u0+.06, u1-.06, y0+.06, y1-.06, d+thick+.013, self.mid)

    def postes(self, color, us, y0, y1, d, size=.1, part=None):
        for u in us:
            self.box(color, u-size/2, u+size/2, y0, y1, d-size/2, d+size/2, part or self.near, True)

    def gradas(self, color, u0, u1, top, n, rise, d0, d1, run=.32):
        for k in range(n):
            self.box(color, u0, u1, top-(k+1)*rise if k < n-1 else -1, top-k*rise, d0, d1+k*run, self.mid)

    def prisma(self, color, section, u0, u1, part=None):
        """Extrude a (d, y) outline along the wall."""
        part = part or self.mid
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(section, section[1:]+section[:1])) < 0:
            section = section[::-1]
        for (d, y), (e, w) in zip(section, section[1:]+section[:1]):
            part.face(color, self.at(u1, y, d), self.at(u0, y, d), self.at(u0, w, e), self.at(u1, w, e))
        part.face(color, *[self.at(u1, y, d) for d, y in section])
        part.face(color, *[self.at(u0, y, d) for d, y in reversed(section)])

    def toldo(self, color, u0, u1, y_wall, y_edge, out, drop=.3, d=0, thick=.03):
        """Canvas awning with a hanging valance."""
        self.wedge(color, u0, u1, y_wall, y_edge, d, d+out, thick)
        low = color[0], shade(color[1], .84)
        self.box(low, u0, u1, y_edge-drop, y_edge-.01, d+out-.02, d+out, self.mid, True)
        for u in (u0, u1):
            self.mid.face(low, self.at(u, y_edge-thick, d+out), self.at(u, y_wall-thick, d), self.at(u, y_edge-drop, d+out))

    def plan(self, *points):
        """Plan points from (u, d) pairs."""
        return [self.at(u, 0, d)[:2] for u, d in points]


def dress(b, name):
    b.mid = scene.part('Edificios', f'Mid Vanos {name} · {b.ref}')
    for f in b.edges:
        f.__class__, f.mid = Wall, b.mid
    return b


class Cuerpo(Building):
    """Part of a building on its own outline, y0 metres over the parent's floor."""
    def __init__(self, parent, name, points, y0, levels, wall, roof=('Concrete', '8e8a82'), soffit=None):
        self.scene, self.ref, self.levels = scene, parent.ref, levels
        self.shape = orient(Polygon(points), 1)
        self.core = scene.part('Edificios', f'{name} · {self.ref}')
        self.near = scene.part('Edificios', f'Near Detalle {name} · {self.ref}')
        self.floor, self.base = parent.floor+y0, 0
        self.height, self.wall, self.roof, self.done = sum(levels), wall, roof, set()
        ring = list(self.shape.exterior.coords)[:-1]
        self.edges = [Front(self.core, self.near, p, q, self.floor) for p, q in zip(ring, ring[1:]+ring[:1])]
        dress(self, name)
        if soffit:
            self._under(soffit, self.shape, self.floor, self.core)


def macizo(part, color, points, lo, hi):
    """Solid over plan points, any winding."""
    ring = list(orient(Polygon(points), 1).exterior.coords)[:-1]
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def hoja(part, c, s, tones=LEAF):
    yaw, lean = scene.rng.uniform(0, pi), scene.rng.uniform(-.6, .6)
    a, up = (cos(yaw)*s/2, sin(yaw)*s/2), (-sin(yaw)*sin(lean)*s/2, cos(yaw)*sin(lean)*s/2, cos(lean)*s/2)
    part.face(('Foliage', scene.rng.choice(tones), 'leaf'),
              *[(c[0]+i*a[0]+j*up[0], c[1]+i*a[1]+j*up[1], c[2]+j*up[2]) for i, j in ((1, -1), (-1, -1), (-1, 1), (1, 1))],
              uv=[(s, 0), (0, 0), (0, s), (s, s)])


def matas(f, u0, u1, y, d0, d1, n, size=(.5, .9), rise=.3, tones=LEAF):
    """Loose shrubs over a planter."""
    for _ in range(n):
        u, d = scene.rng.uniform(u0, u1), scene.rng.uniform(d0, d1)
        hoja(f.near, f.at(u, y+scene.rng.uniform(0, rise), d), scene.rng.uniform(*size), tones)


def casa(ref, name, levels, wall, calle, **kw):
    """Building whose floor meets the sidewalk at the street point calle."""
    h = [scene.walk_y(*p) for p in scene.data[ref]['points']]
    return dress(Building(scene, ref, name, levels, wall, lift=scene.walk_y(*calle)-(min(h)+max(h))/2, **kw), name)


def borde(b, i):
    """Front on the mapped edge from plan point i to the next."""
    ring = scene.data[b.ref]['points']
    ends = {tuple(ring[i]), tuple(ring[i+1])}
    for k, f in enumerate(b.edges):
        if {tuple(round(v, 3) for v in f.at(u, 0)[:2]) for u in (0, f.width)} == {tuple(round(v, 3) for v in p) for p in ends}:
            return b.front(k)
    raise KeyError(i)


def muro_en(b, left, right, y=0):
    """Front between two plan points, seen from outside, y metres over the floor of b."""
    f = Front(b.core, b.near, right, left, b.floor+y)
    f.__class__, f.mid = Wall, b.mid
    return f


def ventanas(f, color, y0, levels, rows, base=None, top=None, coolers=(), **kw):
    """Plain wall with the same window row (u0, u1, sill, head) on every storey."""
    holes, y = [], y0
    for h in levels:
        holes += [(a, b, y+lo, y+hi) for a, b, lo, hi in rows if b < f.width]
        y += h
    f.muro(color, y0 if base is None else base, y if top is None else top, f.vanos(holes, **kw))
    for u, v in coolers:
        f.cooler(u, v, .02)
    return f


def plantas(f, u0, u1, y, d0, d1, n, size=(.45, .95)):
    matas(f, u0, u1, y+.15, d0, d1, n, size, .35)


def calado(f, u0, u1, y0, y1, d, rows=6):
    """Terracotta screen with staggered openings."""
    f.box(('Concrete', 'bd6e4b'), u0, u1, y0, y1, 0, d, f.mid, True)
    h = (y1-y0)/rows
    n = max(3, round((u1-u0)/.36))
    w = (u1-u0)/n
    for j in range(rows):
        for i in range(n):
            u = u0+(i+(.28 if j % 2 else .62))*w
            f.quad(('Concrete', '4a2a20' if (i+j) % 3 else '6b3c2c'), max(u0, u-.1), min(u1, u+.1), y0+(j+.2)*h, y0+(j+.8)*h, d+.013, f.near)


def arco(f, color, u0, u1, y0, y1, holes, d=0, n=10, part=None):
    """Wall panel with arched openings (u0, u1, sill, spring). Rise is 40 % of the width."""
    part = part or f.mid
    edge = u0
    for a, b, sill, spring in [*holes, (u1, u1, y0, y0)]:
        if a-edge > .01:
            f.quad(color, edge, a, y0, y1, d, part)
        edge = b
        if a == b:
            break
        rise = .4*(b-a)
        if sill-y0 > .01:
            f.quad(color, a, b, y0, sill, d, part)
        curve = [(a+(b-a)*(1-cos(pi*k/n))/2, spring+rise*sin(pi*k/n)) for k in range(n+1)]
        for (u, y), (v, w) in zip(curve, curve[1:]):
            f.shape(color, [(v, w), (u, y), (u, y1), (v, y1)], d, part)
            part.face(color, f.at(u, y, d), f.at(v, w, d), f.at(v, w, d-.22), f.at(u, y, d-.22))
        for u, s in ((a, 1), (b, -1)):
            pts = [f.at(u, sill, d), f.at(u, spring, d), f.at(u, spring, d-.22), f.at(u, sill, d-.22)]
            part.face(color, *(pts if s > 0 else reversed(pts)))
        part.face(color, f.at(b, sill, d), f.at(a, sill, d), f.at(a, sill, d-.22), f.at(b, sill, d-.22))


def acanalado(f, color, u0, u1, y0, y1, d, step=.26):
    """Ribbed sheet fascia."""
    f.box(color, u0, u1, y0, y1, d-.06, d, f.mid, True)
    for i in range(int((u1-u0)/step)):
        u = u0+(i+.5)*step
        f.quad((color[0], shade(color[1], .72)), u, u+step*.38, y0+.02, y1-.02, d+.013, f.near)


def macabi(ref='w383872366'):
    """Nine storeys: two mirrored flats per floor, corner windows, tan bands, paired balconies."""
    tan, cream, ochre = ('Concrete', 'd59f6b'), CREAM, ('Concrete', 'dfc98a')
    P = scene.data[ref]['points']
    b = casa(ref, 'P.H. Macabi', [4.5], ('Concrete', 'd9c29e'), (-903.4, -2092.4))
    S, n = 2.95, 7
    g = muro_en(b, P[3], P[0], 4.5)
    L, D = g.width, 15.7
    # Ground floor: dark bar to the west, shutter and terrace to the east.
    f, w, e = borde(b, 5), borde(b, 3), borde(b, 7)
    black, soot = ('Metal', '26272a'), ('Concrete', '302e2f')
    f.muro(soot, b.base, 4.5, [], [(.15, 6.1, 0, 3.1, 1.5, DARK), (6.6, 9.0, 0, 3.2, 1.2, DARK), (9.4, 11.4, .35, 3.2, .35, ('Concrete', '8a6f58'))], u1=11.5)
    f.muro(ochre, b.base, 4.5, [], [(11.9, 13.2, 1.2, 3.0, .7, DARK), (13.5, 17.6, .9, 3.2, 1.9, SHADOW)], u0=11.5)
    f.tienda(3.4, 6.1, 0, 3.1, -1.5, bays=2, frame=FRAME, glass=NIGHT)
    f.fondo(('Concrete', '211f20'), .15, 3.4, 0, 3.1, -1.5)
    for u in (.9, 1.95):
        f.box(('Concrete', '6d2a1c'), u, u+1.0, 0, 2.5, -1.5, -1.42, b.mid, True)
        f.box(('Metal', 'b08a4a'), u+(.84 if u < 1 else .1), u+(.9 if u < 1 else .16), .9, 1.5, -1.42, -1.36, b.near)
    f.tienda(6.6, 9.0, 0, 3.2, -1.2, bays=2, frame=BLACK, glass=NIGHT)
    f.cortina(9.4, 11.4, .35, 3.2, -.35, ('Metal', '6f5142'))
    f.gradas(('Concrete', 'd8c49a'), 9.2, 11.6, .35, 2, .17, 0, .3)
    f.fondo(NIGHT, 11.9, 13.2, 1.2, 3.0, -.7)
    f.fondo(('Concrete', '5a4a3c'), 13.5, 17.6, .9, 3.2, -1.9)
    f.box(ochre, 11.52, 11.8, b.base, 3.35, 0, .16, b.mid, True)
    # Canopies: ribbed black over the bar, smooth black over the shutter.
    h = muro_en(b, f.at(-6.9, 0, 0)[:2], f.at(5.9, 0, .9)[:2])
    acanalado(h, black, 0, h.width, 3.2, 4.65, 0, .3)
    for y in (3.2, 4.5):
        macizo(b.mid, black, f.plan((-6.9, -.03), (5.9, .87), (5.9, .02), (.02, .02), (.02, -2.18), (-6.9, -2.18)), b.floor+y, b.floor+y+.08)
    h.rotulo(('Concrete', 'd5d6d3'), 3.7, 11.5, 3.55, 4.3, .015, .04)
    f.box(('Concrete', '222427'), 6.3, 14.6, 3.35, 4.7, 0, 1.25, b.mid, True)
    f.rotulo(('Concrete', 'c9cac7'), 8.0, 13.0, 3.75, 4.25, 1.26, .03)
    # West wing stands back behind the canopy, dark as the bar.
    w.muro(soot, b.base, 4.5, [], [(.5, 3.1, 0, 3.0, .5, DARK), (3.6, 6.8, 0, 3.1, .5, DARK)])
    w.tienda(3.6, 6.8, 0, 3.1, -.5, bays=3, frame=BLACK, glass=NIGHT)
    w.fondo(NIGHT, .5, 3.1, 0, 3.0, -.5)
    borde(b, 4).muro(soot, b.base, 4.5)
    borde(b, 6).muro(ochre, b.base, 4.5)
    out = 2.42
    # East wing: one wide cream arch beside the open corner, in the shade of a sheet and panel fascia.
    s, o, back = borde(b, 0), borde(b, 2), borde(b, 1)
    hondo, libre, sombra = 1.6, 3.0, ('Concrete', '3b322b')
    e.fondo(sombra, 0, e.width-hondo, b.base, 4.5, -hondo, b.core)
    arco(e, ochre, 0, 5.83, b.base, 4.5, [(3.25, 5.8, .9, 2.35)], .0)
    e.fondo(('Concrete', 'c9853f'), 3.5, 5.55, .95, 1.6, -.28, b.near)
    e.box(ochre, 5.83, 6.27, b.base, 3.4, -.3, 0, b.mid, True)
    e.box(ochre, 5.83, e.width, 3.4, 4.5, -.3, 0, b.mid, True)
    e.box(ochre, 6.27, e.width, b.base, .9, -.3, 0, b.mid, True)
    s.box(ochre, .3, libre, 3.4, 4.5, -.3, 0, b.mid, True)
    s.box(ochre, .3, libre, b.base, .9, -.3, 0, b.mid, True)
    s.box(ochre, libre, libre+.3, b.base, 4.5, -.3, 0, b.mid, True)
    acanalado(e, ('Metal', 'b9bcbb'), -3.2, 2.6, 3.95, 5.35, out)
    e.rotulo(('Concrete', 'ecd9c6'), 2.6, 4.1, 3.95, 5.4, out-.06, .06)
    e.rotulo(('Concrete', 'e8a63c'), 4.1, 7.1, 3.95, 5.4, out-.06, .06)
    for v, t in ((3.85, .11), (5.2, .08)):
        e.box(('Concrete', 'd9c29e'), 0, 7.1, v, v+t, 0, out-.08, b.mid, True)
        f.box(('Concrete', 'd9c29e'), 14.7, 17.9, v, v+t, 0, out-2.28, b.mid, True)
    e.rotulo(('Concrete', 'e6b93a'), -3.0, .9, 2.95, 3.75, out-.3, .08)
    s.fondo(sombra, hondo, s.width, b.base, 4.5, -hondo, b.core)
    # The panel starts after the post of the open corner.
    arco(s, ochre, libre+.3, s.width, b.base, 4.5, [(3.9, 6.2, .9, 2.4), (7.1, 9.4, .9, 2.4), (11.5, 12.6, 0, 2.1)], 0)
    macizo(b.mid, ('Concrete', '8d7a5c'), [e.at(0, 0, -.3)[:2], e.at(e.width-.3, 0, -.3)[:2], s.at(s.width, 0, -.3)[:2], s.at(s.width, 0, -hondo)[:2], e.at(e.width-hondo, 0, -hondo)[:2], e.at(0, 0, -hondo)[:2]], b.floor+3.9, b.floor+4)
    s.box(('Metal', '9b9da0'), 9.9, 11.0, 0, 2.1, .0, .05, b.mid, True)
    o.muro(('Concrete', 'bfa994'), b.base, 4.5, o.vanos([(3, 4, 2.6, 3.4), (9, 10, 2.6, 3.4)], glass=NIGHT))
    back.muro(('Concrete', 'bfa994'), b.base, 4.5, [], [(2, 13, 0, 2.9, 3, DARK), (18, 29, 0, 2.9, 3, DARK)])
    for a in (2, 18):
        back.fondo(DARK, a, a+11, 0, 2.9, -3)
    # Two-tier planter in front of the terrace and round the corner.
    low, high = ('Concrete', 'd3bb78'), ('Concrete', 'e6d08f')
    # A dark groove parts the tiers. Round the corner the upper tier ends after the open bay and the lower one goes on.
    ranura, tierra = ('Concrete', '4d4230'), ('Concrete', '4a3a2c')
    for h, u0, u1, u2, d in ((f, 11.9, 25.4, 25.4, .27), (s, -2.33, 3.3, 13.5, .55)):
        h.box(low, u0, u2, b.base, .58, d-.5, d-.06, b.mid, True)
        h.box(ranura, u0+.05, u1-.05, .58, .82, d-.5, d-.24, b.mid, True)
        h.box(high, u0-.05, u1, .82, 1.5, d-.55, d, b.mid, True)
        h.box(tierra, u0+.1, u1-.1, 1.5, 1.52, d-.47, d-.08, b.near)
        if u2 > u1:
            h.box(tierra, u1+.05, u2-.1, .58, .6, d-.42, d-.14, b.near)
        k = len(b.near.faces)
        plantas(h, u0+.3, u2-.3, 1.48, d-.45, d-.1, round((u2-u0)*3.4))
        (x0, z0), (x1, z1) = h.at(0, 0)[:2], h.at(1, 0)[:2]
        for i in range(k, len(b.near.faces)):                # plants past the end of the upper tier stand lower
            g_ = b.near.faces[i]
            if sum((q[0]-x0)*(x1-x0)+(q[1]-z0)*(z1-z0) for q in g_[1])/len(g_[1]) > u1:
                b.near.faces[i] = type(g_)((g_[0], [(q[0], q[1], q[2]-.92) for q in g_[1]], *g_[2:]))
    b.finish(0, units=0)
    # Tower body with the corner glazing set back from the side walls.
    k, r = .3, 1.7
    plan = [(k, 0), (L-k, 0), (L-k, -r), (L, -r), (L, r-D), (L-k, r-D), (L-k, -D), (k, -D), (k, r-D), (0, r-D), (0, -r), (k, -r)]
    t = Cuerpo(b, 'P.H. Macabi torre', g.plan(*plan), 4.5, [S]*n, cream)
    t.done = set(range(len(t.edges)))
    F = muro_en(t, g.at(0, 0)[:2], g.at(L, 0)[:2])
    R = muro_en(t, g.at(L, 0, -D)[:2], g.at(0, 0, -D)[:2])
    looks = [dict(glass=('Glass', '2a3436'), cols=4, rows=1, frame=('Metal', '4a5050')), dict(glass=PALE, cols=5, rows=1, frame=STEEL),
             dict(glass=('Glass', '34424c'), cols=9, rows=3, frame=FRAME, bar=.035), dict(glass=PALE, cols=4, rows=1, frame=FRAME),
             dict(glass=TEAL, cols=4, rows=1, frame=STEEL), dict(glass=('Glass', 'a79d8b'), cols=5, rows=1, frame=STEEL),
             dict(glass=('Glass', 'a9b5b2'), cols=5, rows=1, frame=FRAME)]
    for face in (F, R):
        wins = []
        for j in range(n):
            y = S*j
            for m in (0, 1):
                esp = (lambda a, c: (L-c, L-a)) if m else (lambda a, c: (a, c))
                look = looks[(j+(3*m if face is R else 2*m*(j > 2))) % n]
                corner, small = (*esp(k, 4.35), y+.98, y+2.55), (*esp(5.05, 6.75), y+.98, y+2.5)
                wins += face.vanos([corner], **look)+face.vanos([small], **{**look, 'cols': max(2, look['cols']//2)})
                if face is F:
                    doors, side = (*esp(8.0, 12.6), y+.05, y+2.35), (*esp(13.3, 14.7), y+.9, y+2.3)
                    wins += face.vanos([doors], cols=4, glass=('Glass', '3a4547'), frame=STEEL)+face.vanos([side], cols=2, glass=NIGHT)
                else:
                    wins += face.vanos([(*esp(8.4, 9.6), y+1, y+2.2), (*esp(11.5, 14), y+1, y+2.4)], cols=3, glass=NIGHT)
                a, c = esp(k-.02, 4.45)
                face.box(cream, a, c, y+.1, y+.95, 0, .16, t.mid, True)
                a, c = esp(4.55, 6.85)
                calado(face, a, c, y+.14, y+.93, .15)
                a, c = esp(4.4, 4.98)
                face.box(cream, a, c, y+.95, y+2.6, 0, .07, t.near)
        face.muro(cream, 0, S*n, wins, u0=k, u1=L-k)
    # Side walls: paired high windows, glazed returns at both corners.
    for left, right, glass in (((L, 0), (L, -D), ('Glass', '59666a')), ((0, -D), (0, 0), NIGHT)):
        v = muro_en(t, *g.plan(left, right))
        flip = (lambda a, c: (a, c)) if left[0] else (lambda a, c: (D-c, D-a))
        high = [(*flip(a, c), S*j+2.02, S*j+2.68) for j in range(n) for a, c in ((7.2, 8.9), (9.35, 10.8))]
        v.muro(cream, 0, S*n, v.vanos(high, cols=2, glass=glass, frame=STEEL), u0=r, u1=D-r)
        for a, c in ((0, r), (D-r, D)):
            q = muro_en(t, v.at(a, 0, -k)[:2], v.at(c, 0, -k)[:2])
            outer = a == 0
            hole = (0, r-.2) if outer else (.2, r)
            for j in range(n):
                look = looks[j % n]
                q.vanos([(*hole, S*j+.98, S*j+2.55)], **{**look, 'cols': 2 if look['cols'] < 9 else 4})
                q.box(cream, 0, r, S*j+.1, S*j+.95, 0, .2, t.mid, True)
            q.muro(cream, 0, S*n, [(*hole, S*j+.98, S*j+2.55) for j in range(n)], u0=0, u1=r)
            for z in (a, c) if 0 < a or c < D else ():
                if r-.01 < z < D-r+.01:
                    pts = [v.at(z, 0, -k), v.at(z, 0, 0), v.at(z, S*n, 0), v.at(z, S*n, -k)]
                    t.core.face(cream, *(pts if outer else reversed(pts)))
    # Tan bands with a chamfer at every corner.
    for j in range(1, n+1):
        ring = [(-.24, -1.0), (.3, .42), (L-.3, .42), (L+.24, -1.0), (L+.24, 1-D), (L-.3, -D-.42), (.3, -D-.42), (-.24, 1-D)]
        macizo(t.core, tan, g.plan(*ring), t.floor+S*j-.2, t.floor+S*j+.09)
    # Balcony pairs on the projecting block.
    white = ('Concrete', 'efe3cd')
    calla = ('Metal', 'd8d8d2')
    for j in range(n+1):
        y = S*j
        for m, (a, c) in enumerate(((6.95, 15.0), (16.6, 24.65))):
            F.box(white, a, c, y-.2, y+.02, .0, 2.2, t.core if j % 2 else t.mid, True)
            for u0, u1 in ((a, a+1.25), (c-1.25, c)):
                F.box(white, u0, u1, y, y+1.02, 2.06, 2.2, t.mid, True)
            for u0, u1 in ((a, a+.14), (c-.14, c)):
                F.box(white, u0, u1, y, y+1.02, .0, 2.06, t.mid, True)
            glazed = j == n or (m == 0 and j == 3)
            if glazed:
                F.box(white, a+1.25, c-1.25, y, y+.9, 2.08, 2.18, t.mid, True)
                F.quad(('Glass', '5b6a70'), a+.14, c-.14, y+1.0, y+2.6, 2.1, t.mid)
                cols = 10
                for i in range(cols+1):
                    u = a+.14+(c-a-.33)*i/cols
                    F.box(FRAME, u, u+.05, y+1.0, y+2.6, 2.1, 2.15, t.near)
                for v in (1.02, 1.75, 2.55):
                    F.box(FRAME, a+.1, c-.1, y+v, y+v+.05, 2.1, 2.15, t.near)
                for u, s in ((a+.1, 1), (c-.1, -1)):
                    pts = [F.at(u, y+1, 0), F.at(u, y+1, 2.1), F.at(u, y+2.6, 2.1), F.at(u, y+2.6, 0)]
                    t.mid.face(('Glass', '5b6a70'), *(pts if s < 0 else reversed(pts)))
            else:
                F.baranda(calla if j < 2 else BLACK, a+1.25, c-1.25, y, .98, 2.15, .15)
            if j in (1,):
                plantas(F, a+1.4, c-1.4, y+.55, 1.9, 2.1, 12, (.3, .55))
            if (j, m) in ((0, 1), (2, 1), (3, 1), (0, 0), (4, 0)):
                # Sheet awning on thin struts under the slab above.
                F.wedge(('Metal', 'd9dbd6'), a-.1, c+.15, y+2.68, y+2.2, 2.15, 3.1, .035)
                for i in range(12):
                    u = a+.2+(c-a-.4)*i/11
                    F.near.tube(STEEL, [F.at(u, y+2.66, 2.2), F.at(u, y+2.18, 3.08)], .014, 3)
                for u in (a+.1, c-.1):
                    F.near.tube(FRAME, [F.at(u, y+1.1, 2.16), F.at(u, y+2.19, 3.02)], .025, 4)
        # Narrow vent screen between the two balconies.
        if j < n:
            calado(F, 15.25, 16.35, y+1.1, y+2.3, .06, 7)
    for m, u, j in ((0, 9.2, 1), (1, 18.6, 3), (0, 12.8, 4), (1, 22.6, 5), (1, 20.1, 1)):
        F.cooler(u, S*j+.1, .9)
    # Penthouse gallery under a thin pale slab.
    y = 4.5+S*n
    h = Cuerpo(b, 'P.H. Macabi azotea', g.plan((1.1, -1.3), (L-1.1, -1.3), (L-1.1, 1.3-D), (1.1, 1.3-D)), y, [2.55], ('Concrete', '8d7f6c'))
    for i, q in enumerate(h.edges):
        h.done.add(i)
        m = round(q.width/2.1)
        q.muro(h.wall, 0, 2.55, q.vanos([(i*q.width/m+.1, (i+1)*q.width/m-.1, .25, 2.35) for i in range(m)], cols=2, glass=('Glass', '26302f'), frame=STEEL))
    h.finish(0, units=0)
    G = muro_en(h, g.at(0, 0)[:2], g.at(L, 0)[:2])
    pale = ('Concrete', 'c3cdb9')
    macizo(h.core, pale, g.plan((-.3, .45), (L+.3, .45), (L+.3, -D-.4), (-.3, -D-.4)), h.floor+2.56, h.floor+2.72)
    macizo(h.mid, ('Concrete', '4b4742'), g.plan((-.1, .25), (L+.1, .25), (L+.1, -D-.2), (-.1, -D-.2)), h.floor+2.5, h.floor+2.555)
    macizo(h.mid, ('Concrete', 'a9a79c'), g.plan((.0, .15), (L, .15), (L, -D-.1), (.0, -D-.1)), h.floor+2.7, h.floor+2.745)
    macizo(h.core, tan, g.plan((6.6, 2.4), (25, 2.4), (25, .46), (6.6, .46)), h.floor+2.5, h.floor+2.78)
    rails = [(G, 0, 6.85), (G, 24.8, L), (muro_en(h, *g.plan((L, 0), (L, -D))), 0, D), (muro_en(h, *g.plan((0, -D), (0, 0))), 0, D),
             (muro_en(h, *g.plan((L, -D), (0, -D))), 0, L)]
    for q, a, c in rails:
        q.baranda(('Metal', 'c3c6c3'), a, c, .08, .95, -.05, .22, 1)
        m = max(1, round((c-a)/4))
        q.postes(('Concrete', 'd7d3c4'), [a+.12+(c-a-.24)*i/m for i in range(m+1)], .09, 2.56, -.14, .2, h.mid)
    macizo(h.mid, ('Concrete', 'cdbd9f'), g.plan((12.5, -5), (19, -5), (19, -10.5), (12.5, -10.5)), h.floor+2.7, h.floor+5.0)
    macizo(h.near, ('Concrete', 'a89b85'), g.plan((12.3, -4.8), (19.2, -4.8), (19.2, -10.7), (12.3, -10.7)), h.floor+5.0, h.floor+5.15)
    for u in (8, 23.4):
        c = g.at(u, 0, -8)[:2]
        h.near.post(('Concrete', '3f6f86'), c, c, h.floor+2.72, h.floor+4.3, .75, .75, 12, False)


def elizabeth(ref='w907778684'):
    """Seven cream storeys over an open car deck, window bays on the lane, white pipes on the flank."""
    cream, tan, shady = ('Concrete', 'e3d7c0'), ('Concrete', 'c9ae88'), ('Concrete', '8f8474')
    P = scene.data[ref]['points']
    b = casa(ref, 'P.H. Elizabeth', [3.1], shady, (-571.5, -2118))
    w, s, e, back = borde(b, 3), borde(b, 0), borde(b, 1), borde(b, 2)
    W, L = w.width, s.width
    w.muro(shady, b.base, 3.1, [], [(.4, 4.9, 0, 2.7, 5, DARK), (5.6, 11.6, 0, 2.7, 6, DARK), (12.6, W-.5, 0, 2.7, 5, DARK)])
    for a, c, d in ((.4, 4.9, 5), (5.6, 11.6, 6), (12.6, W-.5, 5)):
        w.fondo(('Concrete', '3a3632'), a, c, 0, 2.7, -d)
    w.box(('Concrete', 'd9d5c8'), .3, 3.4, b.base, 1.5, .0, .2, b.mid, True)
    plantas(w, .5, 3.2, 1.4, .0, .15, 7, (.4, .8))
    for a, c in ((6.2, 7.4), (9.4, 10.6)):
        w.box(('Metal', '6d6f70'), a, c, 0, 2.0, -5.9, -5.8, b.near, True)
    s.muro(cream, b.base, 3.1)
    b.finish(0, units=0)
    levels = [2.8]*6
    H = sum(levels)
    # The lane bays stand proud of the middle bay. The flank starts behind a notch.
    plan = w.plan((0, 0), (5.2, 0), (5.2, -.7), (12.4, -.7), (12.4, 0), (W-.55, 0), (W-.55, -2.2), (W, -2.2), (W, -L), (0, -L))
    t = Cuerpo(b, 'P.H. Elizabeth alto', plan, 3.1, levels, cream, soffit=('Concrete', 'a79c89'))
    t.done = set(range(len(t.edges)))
    V = muro_en(t, *w.plan((0, 0), (W-.55, 0)))
    M = muro_en(t, *w.plan((5.2, -.7), (12.4, -.7)))
    white, smoke = ('Glass', 'b9c0ba'), ('Glass', '27323a')
    left, mid, right = [], [], []
    for k in range(6):
        y = 2.8*k
        top = k == 5
        left += V.vanos([(.35, 1.9, y+1.0, y+2.35)], cols=2, glass=white if k in (1, 2, 4) else smoke, frame=FRAME)
        left += V.vanos([(1.95, 4.7, y+1.0, y+2.35)], cols=3, glass=smoke, frame=FRAME)
        right += V.vanos([(13.2, 16.0, y+.95, y+2.35)], cols=3, glass=smoke if top else white, frame=FRAME)
        right += V.vanos([(16.0, 17.6, y+.95, y+2.35)], cols=2, glass=smoke if k in (3, 5) else white, frame=FRAME)
        if k in (3, 4):
            # Open balcony in the middle bay.
            mid.append((1.4, 5.8, y+.1, y+2.3))
            M.fondo(('Concrete', 'b3a184'), 1.4, 5.8, y+.1, y+2.3, -1.0)
            with M.on(t.mid):
                M.window(2.2, 4.6, y+.12, y+2.1, -.96, .02, smoke, STEEL, 3)
            V.box(cream, 6.3, 11.3, y-.12, y+.95, -.69, .25, t.mid, True)
            V.box(('Concrete', 'd2c0a0'), 6.3, 11.3, y-.2, y-.11, -.69, .3, t.mid)
        else:
            M.vanos([(1.3, 5.9, y+.95, y+2.35)], cols=4, glass=white if k in (1, 2) else smoke, frame=FRAME)
            mid.append((1.3, 5.9, y+.95, y+2.35))
        for a, c in ((0, 5.2), (12.4, W-.55)):
            V.box(tan, a, c, y-.06, y+.08, 0, .05, t.near)
    V.muro(cream, 0, H, left, u1=5.2)
    V.muro(cream, 0, H, right, u0=12.4)
    M.muro(cream, 0, H, [h for h in mid if h[2] % 2.8 > .5], [(*h, 1.0, ('Concrete', 'c9b797')) for h in mid if h[2] % 2.8 < .5])
    for u, n in ((5.2, 1), (12.4, -1)):
        pts = [V.at(u, 0, 0), V.at(u, 0, -.7), V.at(u, H, -.7), V.at(u, H, 0)]
        t.core.face(cream, *(pts if n > 0 else reversed(pts)))
    V.box(cream, 5.2, 12.4, H-.55, H+.02, -.7, 0, t.mid, True)
    # Return of the corner bay: paired dark windows, blank at the top.
    N = muro_en(t, *w.plan((W-.55, 0), (W-.55, -2.2)))
    pair = [(.12, 2.0, 2.8*k+.95, 2.8*k+2.3) for k in range(5)]
    N.muro(cream, 0, H, N.vanos(pair, cols=2, glass=smoke, frame=FRAME))
    N.cooler(1.1, 2.8*4+.3, .02)
    N.cooler(1.2, 2.8*1+.25, .02)
    q = muro_en(t, *w.plan((W-.55, -2.2), (W, -2.2)))
    q.muro(cream, 0, H)
    # Flank: ledge at every floor, windows towards the rear, three pipes.
    Q = muro_en(t, *w.plan((W, -2.2), (W, -L)))
    K = Q.width
    wins = []
    for k in range(6):
        y = 2.8*k
        if k < 5:
            wins += Q.vanos([(4.55, 7.3, y+1.1, y+2.35)], cols=3, glass=smoke, frame=STEEL)
            wins += Q.vanos([(7.75, 9.1, y+1.25, y+2.3), (9.85, 10.3, y+1.5, y+2.0), (11.3, 13.4, y+1.1, y+2.35)], cols=2, glass=smoke, frame=STEEL)
        else:
            wins += Q.vanos([(3.35, 4.0, y+1.85, y+2.3), (5.1, 6.9, y+1.85, y+2.3), (7.6, 9.3, y+1.5, y+2.3), (11.3, 13.2, y+1.5, y+2.3)], cols=2, glass=smoke, frame=STEEL)
        Q.box(('Concrete', 'a58d6c'), 0, K, y-.14, y-.02, 0, .22, t.mid, True)
        Q.box(('Concrete', '7d6a52'), 0, K, y-.2, y-.14, 0, .12, t.near, True)
    Q.muro(cream, 0, H, wins)
    Q.quad(('Concrete', '5fae86'), 4.5, 7.35, 2.8*4+1.0, 2.8*4+2.4, .06, t.near)
    for u in (.6, 3.3, 6.0):
        c = Q.at(u, 0, .42)[:2]
        t.near.post(('Metal', 'ebe9e2'), c, c, t.floor-.3, t.floor+H+.5, .055, .055, 6)
        for k in range(1, 7):
            Q.box(STEEL, u-.02, u+.02, 2.8*k-.1, 2.8*k-.05, 0, .4, t.near)
    Q.cooler(5.0, 2.8*2+.3, .02)
    Q.cooler(1.3, 2.8*5+.3, .02)
    Q.near.tube(BLACK, [Q.at(4.0, 2.8*3+2.2, .05), Q.at(3.85, 2.8*3+1.2, .05), Q.at(4.3, 2.8*3+.3, .05), Q.at(5.2, 2.8*3+.1, .05)], .025, 4)
    for face in (muro_en(t, *w.plan((W, -L), (0, -L))), muro_en(t, *w.plan((0, -L), (0, 0)))):
        m = 5
        rows = [(i*face.width/m+.8, (i+1)*face.width/m-.8, 1.0, 2.3) for i in range(m)]
        ventanas(face, cream, 0, levels, rows, cols=3, glass=smoke, frame=STEEL)
        for k in range(1, 6):
            face.box(tan, 0, face.width, 2.8*k-.14, 2.8*k-.02, 0, .12, t.mid, True)
    t.finish(.5, coping=('Concrete', 'b9a98c'), units=3)
    # Dark canopy over the north end of the sixth floor.
    V.wedge(('Metal', '3f3a37'), -.2, 4.9, H+.35, H-.25, -.1, 1.5, .1)
    V.box(cream, .1, 4.8, 2.8*5-.15, 2.8*5+.8, 0, .9, t.mid, True)
    macizo(t.mid, cream, w.plan((7, -7), (12, -7), (12, -11), (7, -11)), t.floor+H, t.floor+H+2.4)


def terraza_negra(ref='w907795099'):
    """Black open-deck bar with a deep roof fascia beside a tall white wall; long plain hall behind."""
    soot, slab, white = ('Concrete', '2d2d2f'), ('Concrete', '77797a'), ('Concrete', 'dcdddb')
    b = casa(ref, 'Terraza negra', [3.9], white, (-410.3, -2020.7))
    f, e, w = borde(b, 7), borde(b, 6), borde(b, 0)
    W, M = f.width, 7.35
    f.muro(soot, b.base, 3.9, [], [(.25, M-.1, 0, 3.0, 1.0, DARK)], u1=M)
    f.muro(white, b.base, 4.25, u0=M)
    f.fondo(('Concrete', '201f20'), .25, M-.1, 0, 3.0, -1.0)
    with f.on(b.mid):
        f.window(.45, 1.5, .75, 2.4, -.95, .04, NIGHT, BLACK, 2)
        f.window(1.8, 3.3, 1.2, 2.5, -.95, .04, NIGHT, BLACK, 2)
        f.window(4.9, 7.0, 1.3, 2.5, -.95, .04, NIGHT, BLACK, 3)
    red = ('Concrete', '7a2b1b')
    for u in (3.45, 4.12):
        f.box(red, u, u+.64, 0, 2.7, -.98, -.88, b.mid, True)
        for v in (.25, 1.0, 1.75):
            f.box(('Concrete', '8f3a26'), u+.1, u+.54, v, v+.6, -.88, -.85, b.near)
    f.box(('Metal', 'c9a050'), 4.02, 4.06, 1.0, 1.5, -.85, -.8, b.near)
    for v in (.95, 1.15, 1.35):
        f.box(('Concrete', '4a4a4c'), .4, 3.1, v, v+.05, -.9, -.75, b.near, True)
    f.rotulo(('Concrete', 'b9b7ae'), 5.0, 6.3, .78, 1.25, -.94, .05)
    f.box(('Concrete', '48494a'), 4.95, 7.0, 0, .7, -.94, -.75, b.mid, True)
    f.toldo(('Metal', '37383a'), 1.6, M-.15, 3.05, 2.8, .7, .14, 0)
    f.box(slab, 1.3, M+.05, 3.88, 4.08, 0, .9, b.mid, True)
    f.box(slab, 0, 1.3, 3.88, 4.08, 0, .15, b.mid, True)
    f.rotulo(('Concrete', 'c9cac6'), 1.75, 7.2, 4.1, 4.6, .8, .07)
    # Upper deck: open front bays under the heavy fascia.
    deep = 11.5
    room = f.plan((.25, -2.6), (M-.35, -2.6), (M-.35, -deep), (.25, -deep))
    t = Cuerpo(b, 'Terraza negra alto', room, 4.05, [2.75], ('Concrete', '252527'))
    for i, q in enumerate(t.edges):
        t.done.add(i)
        m = max(1, round(q.width/2.4))
        q.muro(t.wall, 0, 2.75, q.vanos([(j*q.width/m+.25, (j+1)*q.width/m-.25, .1, 2.2) for j in range(m)], cols=2, glass=NIGHT, frame=BLACK))
    t.finish(0, units=0)
    for u, d in ((1.75, .55), (4.4, .55), (M-.1, .55), (.15, -.2), (M-.1, -2.3), (.15, -2.5)):
        c = f.at(u, 0, d)[:2]
        b.mid.post(BLACK, c, c, b.floor+4.05, b.floor+6.9, .09, .09, 8, False)
    wood = ('Concrete', '5b473b')
    for a, c in ((1.8, 4.35), (4.45, M-.15)):
        for v in (4.25, 4.5, 4.75, 5.0):
            f.box(wood, a, c, v, v+.14, .55, .6, b.near, True)
    side = muro_en(b, f.at(M, 0, .6)[:2], f.at(M, 0, -2.6)[:2])
    for v in (4.25, 4.5, 4.75, 5.0):
        side.box(wood, .05, 3.1, v, v+.14, -.1, -.04, b.near, True)
    flank = muro_en(b, f.at(.05, 0, -2.6)[:2], f.at(.05, 0, .1)[:2])
    for v in (4.25, 4.5, 4.75, 5.0):
        flank.box(wood, .05, 2.6, v, v+.14, -.1, -.04, b.near, True)
    fascia = ('Concrete', '3c3d41')
    macizo(b.core, fascia, f.plan((-.1, 1.15), (M+.1, 1.15), (M+.1, -3.4), (-.1, -3.4)), b.floor+6.8, b.floor+8.25)
    macizo(b.mid, ('Concrete', '303135'), f.plan((.05, -3.4), (M-.2, -3.4), (M-.2, -deep-.3), (.05, -deep-.3)), b.floor+6.8, b.floor+7.75)
    f.box(('Concrete', '55575b'), .0, M, 8.2, 8.27, 1.0, 1.17, b.near, True)
    f.rotulo(('Concrete', 'c23b41'), 2.5, 3.6, 6.75, 9.0, 1.2, .14)
    f.box(BLACK, 6.6, 6.75, 8.25, 8.5, .9, 1.05, b.near, True)
    f.box(('Metal', '8d9092'), 6.5, 6.85, 8.5, 8.68, .85, 1.1, b.near, True)
    # Curved grey screen and service door seen from the ramp.
    vault = [(1.9+2.7*(1-cos(pi*i/12)), 8.0+1.9*sin(pi*i/12)) for i in range(13)]
    f.shape(('Concrete', '9a9c9f'), vault[::-1], -3.5, b.mid)
    b.mid.face(('Concrete', '9a9c9f'), *[f.at(u, y, -9) for u, y in vault])
    for (u, y), (v, z) in zip(vault, vault[1:]):
        b.mid.face(('Concrete', 'a7a9ab'), f.at(u, y, -3.5), f.at(v, z, -3.5), f.at(v, z, -9), f.at(u, y, -9))
    Le = e.width
    e.muro(white, b.base, 4.25, e.vanos([(11, 13, 2.2, 3.2), (16, 18, 2.2, 3.2)], glass=NIGHT))
    e.box(('Metal', '6f7787'), 1.5, 2.6, .05, 2.35, 0, .07, b.mid, True)
    e.box(('Metal', '8b93a2'), 1.6, 2.5, 1.0, 1.12, .07, .12, b.near, True)
    w.muro(('Concrete', 'd3d2cc'), b.base, 3.9, w.vanos([(9+6*i, 10.6+6*i, 1.6, 2.7) for i in range(7)], glass=NIGHT, cols=3))
    top = muro_en(b, f.at(M, 0, 0)[:2], f.at(W, 0, 0)[:2], 0)
    top.box(white, 0, W-M, 3.9, 4.25, -Le, -.005, b.mid, True)
    b.finish(0, units=4)
    # Third storey of the tag belongs to the hall at the back.
    hall = f.plan((.4, -24.5), (17.5, -24.5), (17.5, -37.5), (W-.4, -37.5), (W-.4, -54.5), (.4, -54.5))
    hull = Polygon(hall).intersection(b.shape.buffer(-.3, join_style='mitre'))
    hull = max(getattr(hull, 'geoms', [hull]), key=lambda p: p.area)
    a = Cuerpo(b, 'Nave trasera', list(hull.simplify(.05).exterior.coords)[:-1], 3.9, [3.1, 3.1], ('Concrete', 'd0d0cb'))
    for i, q in enumerate(a.edges):
        a.done.add(i)
        q.muro(a.wall, 0, a.height)                          # no photo shows these walls
    a.finish(.5, units=3)


def columnas_pardas(ref='w382551098'):
    """Three storeys of shops and offices between brown columns that rise past the roof."""
    brown, cream, sand = ('Concrete', '7b4a34'), ('Concrete', 'e2d9bf'), ('Concrete', 'd8c48f')
    b = casa(ref, 'Columnas pardas', [3.9, 2.95, 3.0], sand, (-317.5, -1982), roof=('Concrete', '8b8379'))
    f, n, s = borde(b, 0), borde(b, 10), borde(b, 1)
    W, H = f.width, b.height
    cols = (.3, 4.85, 9.35, 13.75, W-.3)
    # Ground floor set far back under the office floors, arched portico in the last bay.
    f.muro(('Concrete', '8d8068'), b.base, 3.9, [], [(.3, 13.6, 0, 3.75, 3.4, SHADOW)])
    f.tienda(.5, 8.2, 0, 3.0, -3.4, bays=8, frame=('Metal', '55595a'), glass=('Glass', '33413f'))
    f.fondo(DARK, 8.2, 13.6, 0, 3.75, -3.4)
    f.fondo(('Concrete', '3a2c29'), .3, 8.2, 3.0, 3.75, -3.38)
    f.rotulo(('Concrete', '9c2f2a'), 2.4, 5.4, 3.05, 3.6, -3.36, .08)
    f.box(('Concrete', '3b3a39'), 8.6, 13.4, 0, 1.0, -3.3, -2.7, b.mid, True)
    for v in (1.4, 1.9, 2.4):
        f.box(('Metal', '6b6e70'), 8.8, 13.2, v, v+.06, -3.35, -3.0, b.near, True)
    f.postes(('Concrete', '6a5a4c'), (4.85, 9.35), b.base, 3.8, -.35, .4, b.mid)
    arco(f, cream, 13.95, 18.35, b.base, 3.95, [(14.15, 14.65, .85, 2.75), (14.98, 17.32, .45, 2.5), (17.65, 18.15, .85, 2.75)], .55)
    f.fondo(('Concrete', '241f1f'), 13.95, 18.35, 0, 3.9, .2)
    for u in (13.95, 18.35):
        f.box(cream, u-.06, u+.06, b.base, 3.95, 0, .55, b.mid, True)
    f.box(('Metal', '1d1e20'), 14.98, 17.32, .45, .55, .3, .36, b.near, True)
    f.postes(('Metal', '1d1e20'), [15.25+.26*i for i in range(8)], .5, 2.9, .33, .025)
    f.box(('Concrete', 'c9c3a4'), 13.5, W+.35, 3.95, 4.6, 0, .85, b.mid, True)
    f.box(cream, 13.4, W+.45, 4.5, 4.65, 0, .95, b.mid, True)
    for u in (14.5, 17.9):
        a = [f.at(u+.27*cos(q), 4.23+.24*sin(q), .875) for q in [tau*i/10 for i in range(11)]]
        b.near.tube(('Concrete', '8c866c'), a, .03, 3)
    f.gradas(('Concrete', 'b9b2a0'), 14.6, 17.7, .3, 2, .15, .55, .75, .28)
    # Sign band: black sheet with blank strips.
    f.box(('Concrete', '29272a'), .35, 13.4, 3.75, 4.85, 0, .85, b.mid, True)
    f.rotulo(('Concrete', 'b23a35'), 3.3, 9.1, 4.15, 4.7, .86, .05)
    for a, c, k in ((.5, 2.0, 4), (9.35, 11.4, 3)):
        for i in range(k):
            f.box(('Concrete', 'd9d8d3'), a, c-(i % 2)*.5, 3.9+.24*i, 4.0+.24*i, .86, .89, b.near, True)
    f.box(('Concrete', 'bcc0c2'), 11.7, 13.1, 3.95, 4.6, .86, .9, b.near, True)

    # Offices: cream spandrels, window bands, brown beam between floors.
    wins = []
    for i, (a, c) in enumerate(zip(cols, cols[1:])):
        a, c = a+.24, c-.24
        low, high = (a, c, 5.0, 6.3), (a, c, 8.0, 9.2)
        if i == 3:
            wins.append(low)
            f.fondo(('Glass', '2b3436'), *low[:2], *low[2:], -.1)
            for u in range(13):
                f.box(cream, a+(c-a-.07)*u/12, a+(c-a-.07)*u/12+.07, 5.0, 6.3, -.09, .02, b.near)
            for v in range(5):
                f.box(cream, a, c, 5.0+.308*v, 5.07+.308*v, -.09, .03, b.near)
        else:
            wins += f.vanos([low], cols=(4, 4, 5)[i], glass=(NIGHT, ('Glass', '7f9196'), ('Glass', '8fa09e'))[i], frame=FRAME)
        wins += f.vanos([high], cols=4, rows=1, glass=(('Glass', '5c4b5c'), NIGHT, ('Glass', 'a9b1a4'), NIGHT)[i], frame=STEEL)
        f.box(('Concrete', 'd3c9ab'), a, c, 6.98, 7.95, 0, .1, b.mid, True)
        f.box(brown, a, c, 6.62, 6.9, 0, .22, b.mid, True)
        f.box(('Concrete', 'efe9d6'), a, c, 6.32, 6.6, 0, .12, b.near, True)
        f.box(('Concrete', 'efe9d6'), a, c, 4.82, 4.98, 0, .12, b.near, True)
    f.rotulo(('Concrete', 'd9d4d6'), .65, 4.5, 7.05, 8.0, .1, .04)
    f.muro(cream, 3.9, H, wins)
    for u in cols:
        f.box(brown, u-.22, u+.22, 4.65 if u > 13 else 3.7, 9.25, 0, .42, b.mid, True)
        # Fin above the eave, higher at the front edge.
        f.prisma(brown, [(1.05, 9.2), (1.25, 10.75), (.95, 10.8), (-1.6, 9.95), (-1.6, 9.2)], u-.15, u+.15, b.mid)
    f.box(('Concrete', 'bdb3a0'), -.1, W+.1, 9.25, 9.95, -.3, 1.0, b.core, True)
    f.box(('Concrete', '8a8073'), -.15, W+.15, 9.93, 10.05, -.4, 1.08, b.mid, True)
    f.cooler(6.5, 8.05, .1)
    f.cooler(6.6, 7.35, .1)
    f.cooler(10.9, 8.05, .1)
    # North flank: tall blank sand wall with a few small openings.
    n.muro(sand, b.base, H, n.vanos([(7.1, 8.2, 8.9, 9.3), (8.3, 9.4, 6.5, 7.0), (8.2, 9.0, 2.2, 2.7)], cols=1, glass=NIGHT))
    n.cooler(6.9, 7.7, .02)
    n.cooler(8.5, 7.3, .02)
    n.cooler(7.0, 5.2, .02)
    for u in (2.8, 11.2):
        n.postes(('Metal', 'cfc39d'), (u,), .2, H, .08, .1)
    # South flank: the one photo that shows it has a plain wall, a downpipe and two ledges near the front.
    s.muro(sand, b.base, H)
    for v in (3.3, 4.55):
        s.box(('Concrete', '8a6b4e'), 0, 9, v, v+.12, 0, .1, b.mid, True)
    s.postes(('Metal', '8d8776'), (6.5,), 4.7, H, .06, .08)
    b.finish(.75, units=5)


def tejas_rojas(ref='w382551099'):
    """Single-storey dining hall: tiled canopy on rust posts, big billboard, white arch on the flank."""
    white, rust, tile = ('Concrete', 'ebe9e2'), ('Concrete', '9c4a30'), ('Concrete', '94452f')
    b = casa(ref, 'Comedor de tejas', [3.5], white, (-328.2, -1951.5), roof=('Metal', '9aa0a0'))
    f, s, r, k, n = borde(b, 0), borde(b, 1), borde(b, 2), borde(b, 3), borde(b, 5)
    W = f.width
    dusk = ('Concrete', '33261f')
    f.muro(white, b.base, 3.5, [], [(.25, W-.15, 0, 3.05, 2.6, dusk)])
    f.fondo(dusk, .25, W-.15, 0, 3.05, -2.6)
    with f.on(b.mid):
        for a, c in ((.8, 3.4), (4.2, 7.0), (10.4, 13.0)):
            f.window(a, c, .9, 2.5, -2.55, .03, ('Glass', '2b2a26'), rust, 4)
    timber = ('Concrete', '6b3a24')
    for u in (7.9, 8.72):
        f.box(timber, u, u+.78, 0, 2.2, -2.5, -2.4, b.mid, True)
        for v in (.2, .85, 1.5):
            f.box(('Concrete', '8a4e31'), u+.12, u+.66, v, v+.5, -2.4, -2.36, b.near, True)
    posts = (.45, 3.85, 4.95, 7.55, 9.95, 12.2, W-.2)
    for u in posts:
        f.box(rust, u-.11, u+.11, -.05, 3.05, -.28, -.06, b.mid, True)
        f.box(('Concrete', '7d3a27'), u-.15, u+.15, -.05, .3, -.32, -.02, b.near, True)
    for a, c in ((.58, 3.72), (3.98, 4.82), (5.08, 7.4), (10.1, 12.05), (12.35, W-.33)):
        f.box(white, a, c, .08, 1.0, -.25, -.09, b.mid, True)
        f.box(('Concrete', 'd9d5c9'), a, c, 1.0, 1.05, -.28, -.06, b.near, True)
    f.box(('Concrete', 'a85c40'), 0, W, b.base, .08, -.05, .75, b.mid, True)
    for i in range(3):
        for a in (1.1, 5.6, 10.6):
            u = a+.75*i
            f.box(('Concrete', '5b3524'), u, u+.5, .7, .76, -1.6, -1.0, b.near, True)
    # Tile lean-to with rolls, pale gutter line and string lights.
    for h, a, c, out in ((f, -.55, W+.55, .95), (s, 0, s.width, .55)):
        h.wedge(tile, a, c, 3.55, 3.1, -.02, out, .09)
        m = round((c-a)/.4)
        for i in range(m):
            u, v = a+(c-a)*(i+.15)/m, a+(c-a)*(i+.8)/m
            mid = (u+v)/2
            for p, q, x, y, tint in ((u, mid, .012, .075, 'a34d35'), (mid, v, .075, .012, '7c3626')):
                h.near.face(('Concrete', tint), h.at(q, 3.1+y, out), h.at(p, 3.1+x, out), h.at(p, 3.55+x, -.02), h.at(q, 3.55+y, -.02))
        h.box(('Concrete', '4a2a20'), a, c, 2.93, 3.02, out-.12, out-.06, b.near, True)
    for i in range(34):
        u = -.3+(W+.6)*i/33
        f.box(('Concrete', 'f6e7b8'), u-.035, u+.035, 2.72+.06*(i % 3), 2.8+.06*(i % 3), .7, .77, b.near, True)
    # Blank billboard: white field with a warm end and a maroon end.
    f.box(('Metal', '8b8f90'), 0, W+.1, 3.62, 5.85, -.25, .0, b.core, True)
    f.quad(('Concrete', 'efeeec'), .05, W+.05, 3.67, 5.8, .014, b.mid)
    f.shape(('Concrete', 'd99a35'), [(3.0, 3.7), (.05, 3.7), (.05, 5.75), (1.9, 5.75), (2.7, 4.9)], .028, b.mid)
    f.shape(('Concrete', 'b4543a'), [(1.3, 3.7), (.05, 3.7), (.05, 4.7), (.9, 4.6)], .042, b.near)
    f.shape(('Concrete', '6d3740'), [(W+.05, 3.7), (10.9, 3.7), (11.6, 4.8), (12.6, 5.75), (W+.05, 5.75)], .028, b.mid)
    s.rotulo(('Concrete', 'e4e0da'), .1, 2.2, 3.7, 5.7, .02, .06)
    for u in (1.5, 5, 8.5, 12):
        f.near.tube(STEEL, [f.at(u, 5.6, -.28), f.at(u, 3.6, -2.0)], .04, 4)
    for u in (.2, 3.9, 7.3, 10.3):
        f.box(('Concrete', 'dedcd3'), u, u+.45, b.base, .38, 1.0, 1.45, b.mid, True)
        plantas(f, u+.1, u+.35, .36, 1.1, 1.35, 4, (.3, .6))
    # Setback wing under a red fascia.
    R = r.width
    s.muro(white, b.base, 3.5, [], [(.3, 3.6, 1.0, 2.9, .4, dusk)])
    s.fondo(('Glass', '2b2a26'), .3, 3.6, 1.0, 2.9, -.4)
    s.box(rust, 1.8, 2.0, 0, 3.0, -.1, .06, b.mid, True)
    red = ('Concrete', 'b0432f')
    r.muro(('Concrete', '564640'), b.base, 3.5, [], [(.4, R-.4, 0, 3.0, 2.2, DARK)])
    r.fondo(('Concrete', '2f2826'), .4, R-.4, 0, 3.0, -2.2)
    r.box(red, 0, R, 3.05, 3.95, .0, .3, b.mid, True)
    r.baranda(BLACK, .4, R-.4, 0, 2.3, -1.9, .18, 1)
    r.box(('Concrete', 'c9c8c2'), R-2.1, R-.3, 0, 1.5, -.6, -.2, b.mid, True)
    # Flank towards the white house: arched opening near the street, blank behind.
    Ln = n.width
    n.muro(white, b.base, 3.5, n.vanos([(a, a+1.2, 2.0, 2.9) for a in (6, 12, 18, 24, 30)], glass=NIGHT), u1=Ln-5)
    n.fondo(dusk, Ln-5, Ln, b.base, 3.5, -.3, b.core)
    arco(n, white, Ln-5, Ln, b.base, 3.5, [(Ln-4.2, Ln-1.0, 1.15, 2.15)], 0)
    n.rotulo(('Concrete', 'a92f2c'), Ln-3.0, Ln-1.1, .3, .85, .0, .04)
    n.prisma(white, [(.9, b.base), (.9, .55), (.75, .55), (.75, b.base)], Ln-4.5, Ln+.2)
    ventanas(k, white, 0, [3.5], [(a, a+1.2, 2.0, 2.9) for a in (8, 16, 24, 32)], base=b.base, glass=NIGHT)
    b.finish(.35, units=6)
    macizo(b.mid, ('Concrete', 'cfcabd'), f.plan((3, -24), (10, -24), (10, -31), (3, -31)), b.floor+3.5, b.floor+5.6)
    for u in (4.5, 8.2):
        c = f.at(u, 0, -15)[:2]
        b.near.post(('Metal', 'a9adab'), c, c, b.floor+3.5, b.floor+4.5, .28, .28, 8)


def oficinas_grises(ref='w382551100'):
    """Grey office block: car ramp between red columns, open decks, two blue window bands."""
    grey, pale, red = ('Concrete', '9da0a1'), ('Concrete', 'dfe2e2'), ('Concrete', '9f3322')
    P = scene.data[ref]['points']
    b = casa(ref, 'Oficinas grises', [6.2], grey, (-331.5, -1924.5))
    f, notch, inner = borde(b, 6), borde(b, 5), borde(b, 4)
    # The photos show the upper floors reaching over the mapped north-west notch.
    NW = f.at(-6.8, 0, 0)[:2]
    G = muro_en(b, NW, f.at(f.width, 0, 0)[:2])
    W = G.width
    f.muro(('Concrete', '55524c'), b.base, 6.2, [], [(2.6, f.width-.15, .1, 5.7, .5, SHADOW), (.1, 2.5, 1.6, 5.7, 3.0, DARK)])
    f.tienda(2.6, f.width-.15, .1, 2.75, -.5, bays=6, frame=FRAME, glass=('Glass', '2c4a50'))
    with f.on(b.mid):
        f.window(2.6, f.width-.15, 3.75, 5.7, -.45, .05, ('Glass', '59625f'), ('Metal', 'a9aba7'), 6)
    f.rotulo(('Concrete', 'd6d25e'), 2.6, f.width-.15, 2.95, 3.7, -.48, .2)
    for i in range(8):
        # Blue canvas arch under the yellow panel.
        u, v = [2.6+(f.width-2.75)*j/8 for j in (i, i+1)]
        y, z = [2.55+.42*sin(pi*j/8) for j in (i, i+1)]
        f.shape(('Concrete', '2f62a8'), [(v, 2.45), (u, 2.45), (u, y), (v, z)], -.22, b.mid)
    f.fondo(DARK, .1, 2.5, 1.6, 5.7, -3.0)
    f.box(grey, -1.2, 2.45, b.base, 1.6, -.1, .05, b.mid, True)
    f.baranda(FRAME, -1.2, 2.45, 1.6, .75, .0, .35, 1)
    # Ramp mouth in the notch.
    deep = notch.width
    notch.muro(('Concrete', '6d6a64'), b.base, 6.2)
    inner.muro(('Concrete', '3a3836'), b.base, 6.2, [], [(.5, inner.width-.4, .8, 3.3, 3, DARK)])
    inner.fondo(DARK, .5, inner.width-.4, .8, 3.3, -3)
    ramp = ('Concrete', '8f8d87')
    lo, hi = [], []
    for u, d, h in ((.55, .1, -.35), (5.6, .1, -.35), (5.6, -deep, .9), (.55, -deep, .9)):
        x, z, y = G.at(u, 0, d)
        lo.append((x, z, b.floor+b.base))
        hi.append((x, z, y+h))
    b.mid.solid(ramp, lo, hi)
    for u in (.35, 5.65):
        G.box(red, u-.2, u+.2, b.base, 6.0, -.5, -.1, b.mid, True)
        G.box(red, u-.2, u+.2, b.base, 6.0, -9, -8.6, b.mid, True)
    G.box(('Concrete', 'd6d5ce'), .55, 5.45, 3.6, 3.95, -.45, -.15, b.mid, True)
    G.box(('Concrete', 'd6d5ce'), .1, 5.9, 5.75, 6.0, -.6, -.3, b.mid, True)
    side = muro_en(b, G.at(0, 0, -deep)[:2], G.at(0, 0, 0)[:2])
    side.box(('Concrete', 'a9a8a2'), 0, deep, b.base, 1.0, -.2, 0, b.mid, True)
    G.box(('Concrete', 'bfc4c8'), -.1, 1.6, b.base, 1.55, -.1, .1, b.mid, True)
    G.quad(('Concrete', 'b34b43'), .35, .95, .6, 1.25, .113, b.near)
    b.finish(0, units=0)
    # Upper block.
    levels = [2.85, 2.5, 3.3, 3.2, 1.9]
    K = P[3]
    t = Cuerpo(b, 'Oficinas grises alto', [NW, f.at(f.width, 0, 0)[:2], P[1], P[2], K], 6.2, levels, grey, soffit=('Concrete', '7e807f'))
    t.done = set(range(len(t.edges)))
    Q = muro_en(t, NW, f.at(f.width, 0, 0)[:2])
    H, p0, p1 = sum(levels), 1.45, W-.55
    decks = [(p0, 6.0, .08, 2.85, 3.4, DARK), (6.0, p1, .08, 2.85, .5, DARK), (p0, p1, 2.95, 5.3, 3.4, DARK)]
    bands = [(p0, p1, 6.65, 8.6), (p0, p1, 9.45, 11.75)]
    wins = []
    rng = (1, 0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0)
    for a0, a1, y0, y1 in bands:
        cells = 12
        w = (a1-a0)/cells
        wins += Q.vanos([(a0, a1, y0, y1)], cols=cells, glass=('Glass', '243d58'), frame=FRAME, bar=.06)
        for i in range(cells):
            u = a0+i*w
            if rng[(i+round(y0)) % 12]:
                Q.quad(FRAME, u, u+w, y1-.5, y1-.45, -.05, t.near)
                Q.quad(FRAME, u+w/2, u+w/2+.05, y1-.5, y1, -.05, t.near)
            else:
                Q.quad(('Glass', '2f5570'), u+.06, u+w-.02, y0+.05, y1-.05, -.085, t.near)
            if rng[(i+5) % 12]:
                Q.quad(FRAME, u, u+w, y0+.55, y0+.6, -.05, t.near)
    Q.muro(grey, 0, H, wins, decks, jamb=('Concrete', '7e807f'))
    for a0, a1, y0, y1, d, c in decks:
        Q.fondo(c, a0, a1, y0, y1, -d)
    for u in (5.9, 10.4):
        Q.box(('Concrete', '6f7172'), u, u+.45, 0, 5.3, -1.4, -.95, t.mid, True)
    # Spandrels: pale boards, a rail over the first half of the second deck.
    for a0, a1, y0, y1, c, o in ((p0, 6.0, .08, 1.45, ('Concrete', 'b9bcbd'), .0), (p0, 8.9, 2.82, 3.6, pale, .1), (8.9, p1, 2.82, 4.15, pale, .14),
                                 (p0, p1, 5.3, 6.6, ('Concrete', 'bfc2c2'), .06), (p0, p1, 8.62, 9.4, pale, .1), (p0, p1, 11.8, 13.1, ('Concrete', 'bfc2c2'), .06)):
        Q.box(c, a0, a1, y0, y1, -.12, o, t.mid, True)
    Q.baranda(FRAME, p0, 8.9, 3.6, .55, .04, 1.05)
    Q.quad(('Glass', '3f5f78'), p0, 8.9, 3.62, 4.05, -.02, t.near)
    Q.box(('Concrete', '8b9092'), 0, p0, -.05, H+.1, 0, .22, t.core, True)
    Q.box(('Concrete', '6b6f70'), p1, W, -.05, H+.1, 0, .16, t.mid, True)
    # Dark canopy over the shop half.
    Q.prisma(('Concrete', '3a3b3d'), [(0, -.25), (1.5, -.25), (1.5, .1), (1.25, .5), (.8, .85), (.14, 1.1), (0, 1.1)], 6.3, W)
    N = muro_en(t, K, NW)
    ln = N.width
    N.muro(pale, 0, H, N.vanos([(u, u+.9, y+.9, y+1.9) for u in (4, 9.5) for y in (5.35, 8.65)], cols=1, glass=NIGHT))
    e, s2, s1 = (muro_en(t, *q) for q in ((P[2], K), (P[1], P[2]), (f.at(f.width, 0, 0)[:2], P[1])))
    for q in (s1, s2):                                       # no photo shows the south flank
        q.muro(grey, 0, H)
    for q in (e,):
        m = max(1, round(q.width/3.6))
        rows = [(i*q.width/m+.6, (i+1)*q.width/m-.6, .95, 2.2) for i in range(m)]
        ventanas(q, grey, 2.85, levels[1:4], rows, base=0, top=H, cols=3, glass=('Glass', '3b5566'), frame=FRAME)
    t.finish(.35, coping=('Concrete', '85898a'), units=6)
    macizo(t.mid, grey, G.plan((3, -12), (9, -12), (9, -18), (3, -18)), t.floor+H, t.floor+H+2.6)


def escuela(ref='w1348742307'):
    """White school on two open galleries, dark ground floor, stone fountain on the corner terrace."""
    white, cream, red = ('Concrete', 'e6e6df'), ('Concrete', 'e5dba8'), ('Concrete', 'a8402f')
    b = casa(ref, 'Escuela', [3.3], ('Concrete', 'b9b4a4'), (-902, -2128), roof=('Concrete', 'bdb8aa'))
    f, c, l = borde(b, 0), borde(b, 1), borde(b, 2)
    W = f.width
    f.muro(('Concrete', '6a5f52'), b.base, 3.3, [], [(W-13, W-.5, 0, 2.7, 2.4, DARK), (3, 9, 0, 2.6, 2, DARK), (11, 18, 0, 2.6, 2, DARK)])
    for a, d, q in ((W-13, W-.5, 2.4), (3, 9, 2), (11, 18, 2)):
        f.fondo(('Concrete', '3a332e'), a, d, 0, 2.6, -q)
    f.postes(('Concrete', 'd9d5c9'), (W-9, W-5), b.base, 2.7, -.25, .3, b.mid)
    c.muro(('Concrete', '6a5f52'), b.base, 3.3, [], [(.5, c.width-.5, 0, 2.7, 1.5, DARK)])
    c.fondo(('Concrete', '3a332e'), .5, c.width-.5, 0, 2.7, -1.5)
    for h in (f, c):
        h.box(red, 0 if h is c else W-14, h.width, 2.95, 3.32, 0, .25, b.mid, True)
    f.wedge(('Concrete', 'dcdcd6'), W-7, W+.1, 2.95, 2.3, .25, 1.7, .08)
    n = int(l.width//4)
    bays = [(i*l.width/n+.7, (i+1)*l.width/n-.7, .9, 2.5) for i in range(n)]
    l.muro(('Concrete', 'd6d2c2'), b.base, 3.3, l.vanos(bays, cols=3, glass=NIGHT, frame=STEEL))
    b.finish(0, units=0)
    # The corner stays an open terrace. Galleries and roof stop behind it.
    cut = Polygon(f.plan((W-5.2, 4), (W+14, 4), (W+14, -16), (W-5.2, -16)))
    upper = b.shape.difference(cut)
    upper = orient(max(getattr(upper, 'geoms', [upper]), key=lambda p: p.area), 1)
    ring = list(upper.exterior.coords)[:-1]
    body = list(upper.buffer(-2.0, join_style='mitre').simplify(.05).exterior.coords)[:-1]
    t = Cuerpo(b, 'Escuela alto', body, 3.3, [3.6, 3.4], white)
    for i, q in enumerate(t.edges):
        t.done.add(i)
        m = max(1, round(q.width/3.8))
        rows = []
        for y in (0, 3.6):
            for j in range(m if q.width > 2.5 else 0):
                u, v = j*q.width/m, (j+1)*q.width/m
                rows += [(u+.35, u+1.25, y+.05, y+2.15), (u+1.6, v-.35, y+1.0, y+2.3)]
        q.muro(white, 0, 7.0, q.vanos(rows, cols=2, glass=NIGHT, frame=('Metal', 'b9bcb8')))
    t.finish(0, units=0)
    rail = ('Metal', 'd9dbd7')
    macizo(b.core, white, ring, b.floor+6.67, b.floor+6.95)
    for grow, y0, y1, color, part in ((.5, 10.2, 10.4, ('Concrete', '4d4a47'), b.core), (.55, 10.4, 10.5, ('Concrete', '77736d'), b.mid)):
        macizo(part, color, list(upper.buffer(grow, join_style='mitre').exterior.coords)[:-1], b.floor+y0, b.floor+y1)
    for left, right in zip(ring[1:]+ring[:1], ring):
        q = muro_en(b, left, right)
        if (left[0]-right[0])*q.n[1]-(left[1]-right[1])*q.n[0] and not upper.contains(Point(*q.at(q.width/2, 0, -.05)[:2])):
            q = muro_en(b, right, left)
        if q.width < 3:
            continue
        street = Point(*q.at(q.width/2, 0)[:2]).distance(b.shape.exterior) > .2
        for y in (3.3, 6.95):
            if street and y > 4:
                # Solid white balustrade with slots on the terrace side.
                q.box(white, 0, q.width, y, y+.98, -.12, 0, b.mid, True)
                for i in range(int(q.width/.55)):
                    q.quad(('Concrete', '6c706d'), .2+.55*i, .42+.55*i, y+.25, y+.78, .013, b.near)
            elif y > 4 or not street:
                q.baranda(rail, 0, q.width, y, 1.0, -.05, .25)
                q.box(white, 0, q.width, y, y+.28, -.11, 0, b.near, True)
        m = max(1, round(q.width/4.2))
        q.postes(white, [.2+(q.width-.4)*i/m for i in range(m+1)], 3.3, 10.2, -.2, .22, b.mid)
    f.baranda(rail, W-5.2, W, 3.3, .9, -.05, .25)
    c.baranda(rail, 0, c.width, 3.3, .9, -.05, .25)
    # Cream screen wall with a sloping end beside the fountain.
    f.prisma(cream, [(-.3, 3.3), (-.3, 5.2), (-.5, 5.2), (-.5, 3.3)], W-11, W-5.9)
    f.shape(cream, [(W-3.9, 3.3), (W-5.9, 3.3), (W-5.9, 5.2)], -.3, b.mid)
    f.near.tube(FRAME, [f.at(W-7.5, 10.3, .2), f.at(W-5.4, 10.0, .45), f.at(W-5.1, 6.9, .1)], .05, 5)
    # Three-tier fountain.
    x, z = f.at(W-2.2, 0, -2.6)[:2]
    stone, y = ('Concrete', 'd8d6ca'), b.floor+3.3
    for lo, hi, r0, r1 in ((0, .45, .75, .6), (.45, 1.1, .3, .34), (1.1, 1.45, .45, 1.2), (1.45, 2.1, .2, .17), (2.1, 2.4, .25, .8),
                           (2.4, 2.95, .13, .12), (2.95, 3.15, .16, .46), (3.15, 3.5, .1, .03)):
        b.near.post(stone, (x, z), (x, z), y+lo, y+hi, r0, r1, 14)
    c.rotulo(('Concrete', 'df8a2e'), c.width-1.5, c.width-.1, 3.5, 4.9, .05, .12)


def discreto(ref='w1348142753'):
    """Two plain cream storeys. No photo shows this building."""
    b = casa(ref, 'Apartamentos interiores', [2.9, 2.9], ('Concrete', 'ddd6c6'), (-512, -1999))
    for i, f in enumerate(b.edges):
        b.done.add(i)
        m = int(f.width//3.3)
        rows = [(j*f.width/m+.95, (j+1)*f.width/m-.95, 1.0, 2.15) for j in range(m)] if f.width > 3.2 else []
        ventanas(f, b.wall, 0, b.levels, rows, base=b.base, cols=2, glass=NIGHT, frame=STEEL)
        f.box(('Concrete', 'c6bda9'), 0, f.width, 2.8, 2.95, 0, .05, b.near)
    b.finish(.5, units=3)


EDIFICIOS = (macabi, elizabeth, terraza_negra, columnas_pardas, tejas_rojas, oficinas_grises, escuela, discreto)


if __name__ == '__main__':
    for build in EDIFICIOS:
        build()
    scene.build('Otros frentes de Vía Argentina', limit=55000, far_limit=4000)
