# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · Frentes de Vía Argentina. Fourteen buildings composed one by one.

Mapped: outlines, positions and storey tags from OpenStreetMap, sidewalk level
from the shared terrain. Measured by eye on open street photos scaled to each
mapped frontage: bays, openings, slab heights, awnings, colours (about ±0.3 m).
Estimated: recess depths, side and rear walls, roofs seen only from below and
everything hidden by trees. Sign panels are blank on purpose.
"""
from contextlib import contextmanager
from math import ceil, cos, dist, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Polygon
from shapely.affinity import translate
from shapely.geometry.polygon import orient

from street_flora import hedge
from street_fronts import GLASS, Building, Front, shade
from street_kit import Scene

scene = Scene(__file__, 1604)

SHADE = ('Concrete', '5f5c55')
WHITE, PALE = ('Concrete', 'e6e4dc'), ('Concrete', 'd6d3c9')
DARK, NIGHT = ('Concrete', '2b2a2a'), ('Glass', '1b2226')
FRAME, BLACK, RAIL = ('Metal', 'd9dbd8'), ('Metal', '2a2c2e'), ('Metal', 'e4e5e1')
TEAL = ('Glass', '4d6c70')


class Wall(Front):
    """Front with a depth per opening. Reveals and back walls skip the far model."""
    quiet = False

    def recess(self, color, a, b, lo, hi, back, d, part=None):
        if not self.quiet:
            super().recess(color, a, b, lo, hi, back, d, part or self.mid)

    def steps(self, color, u0, u1, top, n, rise, d0, d1, run):
        """Flight of n stacked treads, the last one down to the foundation."""
        for k in range(n):
            self.box(color, u0, u1, top-(k+1)*rise if k < n-1 else -.9, top-k*rise, d0, d1+k*run, self.mid)

    def open(self, color, y0, y1, holes, u0=0, u1=None, d=0, jamb=None, part=None):
        """Wall with openings (u0, u1, y0, y1[, depth[, lining]])."""
        self.quiet = True
        self.wall(color, u0, self.width if u1 is None else u1, y0, y1, holes, d, part=part)
        self.quiet = False
        for h in holes:
            self.recess(h[5] if len(h) > 5 else jamb or color, *h[:4], d-(h[4] if len(h) > 4 else .16), d)

    @contextmanager
    def on(self, part):
        old, self.part = self.part, part
        yield self
        self.part = old

    def applied(self, u0, u1, y0, y1, d, cols=2, rows=1, glass=GLASS, frame=FRAME, bar=.05):
        """Window fixed to a back wall, for loggias and setbacks."""
        with self.on(self.mid):
            self.window(u0, u1, y0, y1, d, -.02, glass, frame, cols, rows, bar)

    def prism(self, color, section, u0, u1, part=None):
        """Extrude a (d, y) outline along the wall."""
        part = part or self.part
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(section, section[1:]+section[:1])) < 0:
            section = section[::-1]
        for (d, y), (e, w) in zip(section, section[1:]+section[:1]):
            part.face(color, self.at(u1, y, d), self.at(u0, y, d), self.at(u0, w, e), self.at(u1, w, e))
        part.face(color, *[self.at(u1, y, d) for d, y in section])
        part.face(color, *[self.at(u0, y, d) for d, y in reversed(section)])

    def slope(self, color, near, far, thick, part=None):
        """Plate between two edges (u0, u1, y0, y1, d): y0 at u0 and y1 at u1."""
        (a, b, p, q, d), (e, f, r, s, g) = near, far
        ring = [(f, s, g), (e, r, g), (a, p, d), (b, q, d)]
        (part or self.part).solid(color, [self.at(u, y-thick, t) for u, y, t in ring],
                                  [self.at(u, y, t) for u, y, t in ring])

    def ground(self, u):
        """Sidewalk level at u over the finished floor."""
        return scene.walk_y(*self.at(u, 0)[:2])-self.floor

    def posts(self, color, us, y0, y1, d, size=.1, part=None):
        for u in us:
            self.box(color, u-size/2, u+size/2, y0, y1, d-size/2, d+size/2, part or self.near, True)

    def glass_rail(self, u0, u1, y, h, d, glass=('Glass', '7f9a92'), step=1.4):
        self.box(glass, u0, u1, y+.08, y+h-.06, d, d+.02, self.near, True)
        self.box(BLACK, u0, u1, y+h-.05, y+h, d-.02, d+.04, self.near, True)
        n = max(1, round((u1-u0)/step))
        self.posts(BLACK, [u0+.03+(u1-u0-.06)*i/n for i in range(n+1)], y, y+h, d+.01, .05)

    def hedge(self, u0, u1, y, d, width=.6, height=.6):
        h = self.floor+y
        hedge(scene, self.near, [self.at(u0, 0, d)[:2], self.at(u1, 0, d)[:2]], lambda x, z: h, width, height)


def dress(b, name):
    b.mid = scene.part('Edificios', f'Mid Vanos {name} · {b.ref}')
    for f in b.edges:
        f.__class__, f.mid = Wall, b.mid
    return b


def house(ref, name, levels, wall, **kw):
    return dress(Building(scene, ref, name, levels, wall, **kw), name)


class Volume(Building):
    """Part of a building on its own outline, sharing the parent's floor."""
    def __init__(self, parent, name, points, y0, levels, wall, roof=('Concrete', '8e8a82')):
        self.scene, self.ref, self.levels = scene, parent.ref, levels
        self.shape = orient(Polygon(points), 1)
        self.core = scene.part('Edificios', f'{name} · {self.ref}')
        self.near = scene.part('Edificios', f'Near Detalle {name} · {self.ref}')
        self.floor, self.base = parent.floor+y0, 0
        self.height, self.wall, self.roof, self.done = sum(levels), wall, roof, set()
        ring = list(self.shape.exterior.coords)[:-1]
        self.edges = [Front(self.core, self.near, p, q, self.floor) for p, q in zip(ring, ring[1:]+ring[:1])]
        dress(self, name)


def band(f, color, us, y0, y1, **kw):
    """Openings and glazing for a row of equal windows. Returns the holes."""
    holes = [(a, b, y0, y1) for a, b in us]
    for h in holes:
        f.window(*h, **kw)
    return holes


def side(b, i, n, color=None, w=1.3, h=1.3, sill=1.0, cols=2, coolers=0, slab=None, **kw):
    """Apartment side: n evenly spaced windows per upper storey."""
    f = b.front(i)
    color, holes = color or b.wall, []
    for k, (y0, _) in enumerate(b.floors()):
        if k:
            us = [((j+.5)*f.width/n-w/2, (j+.5)*f.width/n+w/2) for j in range(n)]
            with f.on(b.mid):
                holes += [(*q, .1) for q in band(f, color, us, y0+sill, y0+sill+h, cols=cols, reveal=.1, **kw)]
            if slab:
                f.box(slab, 0, f.width, y0-.1, y0+.06, 0, .05, b.mid)
            for j in range(coolers):
                f.cooler((j+.5)*f.width/coolers+w/2+.15, y0+.35)
    with f.on(b.mid):
        f.open(color, b.base, b.height, holes)
    # The far model keeps one plain face behind the detailed wall.
    f.quad(color, 0, f.width, b.base, b.height, -.13)
    return f


def skirt(f, color, chain, y_wall, y_edge, out, drop=.3, tops=None):
    """Fabric awning along a chain of wall points, left to right from the street."""
    dirs = [((q[0]-p[0])/dist(p, q), (q[1]-p[1])/dist(p, q)) for p, q in zip(chain, chain[1:])]
    outer = []
    for k, p in enumerate(chain):
        a, b = dirs[max(0, k-1)], dirs[min(k, len(dirs)-1)]
        m = -(a[1]+b[1]), a[0]+b[0]
        s = out*2/(m[0]**2+m[1]**2)
        outer.append((p[0]+m[0]*s, p[1]+m[1]*s))
    w, e = f.floor+y_wall, f.floor+y_edge
    low = (color[0], shade(color[1], .78))
    for p, q, r, s, tint in zip(chain, chain[1:], outer, outer[1:], tops or [color]*len(outer)):
        top = (*s, e), (*r, e), (*p, w), (*q, w)
        f.part.face(tint, *top)
        f.part.face(low, *[(x, z, h-.03) for x, z, h in reversed(top)])
        f.part.face(low, (*s, e-drop), (*r, e-drop), (*r, e), (*s, e))
        f.near.face(low, (*r, e-drop), (*s, e-drop), (*s, e-.01), (*r, e-.01))
    for p, r, flip in ((chain[0], outer[0], 1), (chain[-1], outer[-1], -1)):
        f.part.face(color, *[(*p, w), (*r, e), (*r, e-drop), (*p, e-drop)][::flip])
    return outer


def saba(ref='w383860907'):
    """Four storeys of staggered white panels over slate cladding."""
    slate, groove = ('Concrete', '474b5a'), ('Concrete', 'a9adb3')
    stone, glass = ('Concrete', 'd2c1a0'), ('Glass', '6fa894')
    b = house(ref, 'Saba', [3.8, 3.1, 3.1, 3.1], ('Concrete', 'd3d6da'))
    f = b.front(b.facing(-735, -2105)[0])
    wins = [(2.2, 4.1, 11.2, 12.3), (7.8, 10, 10.72, 11.95), (12.9, 15.05, 10.92, 12.2),
            (1.2, 2.9, 7.95, 9.05), (5.7, 7.2, 7.9, 9), (9.8, 11.5, 7.85, 9), (13.8, 15.6, 7.9, 9.1),
            (2, 3.6, 5.1, 6.35), (5.6, 7.2, 5.1, 6.35), (9.3, 11.4, 5.2, 6.4), (13.68, 15.45, 5.2, 6.4)]
    passage = 13.45, 16.5, f.ground(15), 3.45, 11, SHADE
    f.open(slate, 3.8, b.height, wins)
    for w in wins:
        f.window(*w, glass=glass, frame=('Metal', 'e9ebea'), cols=2, bar=.07)
    shell = [(u0, u1, y0, y1, t) for u0, u1, y0, y1, t in (
        (-.1, 4.5, 12.35, 14.45, .34), (7.4, 15.1, 12.25, 14.45, .36), (15.1, 16.85, 9.3, 14.3, .28),
        (11.35, 12.85, 9.15, 12.25, .16), (4.05, 6.6, 9.1, 12.1, .42), (6.6, 11.35, 9.05, 10.7, .2),
        (-.05, 3.1, 9.15, 11.1, .36), (-.05, 1.2, 6.5, 9.15, .16), (2.9, 3.6, 6.5, 9.15, .16),
        (1.2, 2.9, 6.5, 7.93, .16), (3.6, 5.66, 7.95, 9.08, .16), (7.24, 9.76, 7.95, 9.03, .16),
        (3.6, 10.6, 6.45, 7.86, .36), (11.5, 13.42, 7, 9.2, .42), (13.82, 15.6, 6.45, 7.86, .18),
        (15.64, 16.72, 6.45, 9.28, .2), (11.5, 13.64, 3.8, 6.98, .3), (15.49, 16.5, 3.8, 6.43, .32),
        (-.05, 1.96, 3.8, 6.48, .2), (3.64, 5.56, 3.8, 6.43, .2), (1.96, 3.64, 3.8, 5.06, .2),
        (5.56, 7.24, 3.8, 5.06, .24), (7.24, 9.26, 3.8, 6.43, .2), (9.26, 11.1, 3.8, 5.16, .28))]
    for u0, u1, y0, y1, t in shell:
        t += .1               # the forward panels cast clear shadow lines
        f.box(b.wall, u0, u1, y0, y1, .012, t, back=y1 > 14)
        for k in range(1, ceil((y1-y0)/1.15)):
            y = y0+(y1-y0)*k/ceil((y1-y0)/1.15)
            f.quad(groove, u0, u1, y-.012, y+.012, t+.013, f.near)
        n = ceil((u1-u0)/2.6)
        for k in range(1, n):
            u = u0+(u1-u0)*k/n
            f.quad(groove, u-.012, u+.012, y0, y1, t+.014, f.near)
    for a, c, lo, hi in ((4.5, 7.4, 12.15, 14.1), (12.87, 15.08, 9.32, 10.88), (13.68, 15.45, 3.85, 5.15)):
        for k in range(int((hi-lo)/.16)):
            f.box(('Concrete', '383b48'), a, c, lo+k*.16, lo+k*.16+.05, 0, .05, f.near)
    f.box(slate, 4.5, 7.4, b.height+.02, 14.2, -.3, .014, back=True)
    # Ground floor: raised terrace, set back glazing, drive-through on the right.
    f.open(b.wall, b.base, 3.8, [(.35, 11.15, .95, 3.05, 2.4), (11.6, 12.8, .95, 3.05, 1.2), passage], jamb=('Concrete', 'c6bda9'))
    with f.on(f.mid):
        f.shopfront(.35, 11.15, .95, 3.05, reveal=2.4, bays=7, glass=NIGHT, frame=BLACK)
        f.window(11.6, 12.8, .95, 3.05, reveal=1.2, glass=NIGHT, frame=BLACK)
        f.quad(('Concrete', '55524c'), *passage[:4], -11)
    f.quad(('Glass', 'b9c4bd'), 14.1, 15.9, 1.4, 2.9, -10.95, f.near)
    f.box(('Concrete', 'dedfda'), 3.6, 12.95, 3.12, 3.78, .012, .95)
    f.box(('Concrete', 'dedfda'), 12.95, 16.7, 3.5, 3.78, .012, .7)
    f.box(stone, 0, 11.15, b.base, .95, 0, 1.7)
    f.glass_rail(.05, 11.1, .95, .95, 1.6)
    for u in (3.9, 7.5):
        f.box(('Concrete', 'c9bda4'), u, u+.28, .95, 3.05, -.5, -.2, f.mid, True)
    f.steps(('Concrete', 'd9d3c4'), 11.2, 12.9, .95, 5, .27, .0, .2, .32)
    f.box(stone, 12.95, 13.4, b.base, 1.15, 0, 1.6, f.mid)
    f.box(stone, 16.95, 18.4, b.base, 1.45, -.4, 1.7)
    f.hedge(17.05, 18.3, 1.43, .65, 1.2, .45)
    side(b, 1, 6, w=1.2, slab=('Concrete', 'bfc2c6'))
    side(b, 3, 7, w=1.2, slab=('Concrete', 'bfc2c6'), coolers=2)
    b.finish(parapet=.9)


def yolanda(ref='w383860906'):
    """Dark curtain wall, pale grid, recessed attic and a broad flat roof."""
    grid, beam, pier = ('Metal', 'd5d8d6'), ('Concrete', 'a3a39e'), ('Concrete', 'bdb7a5')
    glass, attic = ('Glass', '26323a'), ('Glass', '33454f')
    b = house(ref, 'Yolanda', [3.7, 2.85, 2.85, 2.85], pier)
    f = b.front(b.facing(-715, -2106)[0])
    W = f.width
    half = [(0, 1, 1, 1), (1, 3.85, 4, 2), (3.85, 4.25, 1, 1), (4.25, 7.5, 4, 2), (7.5, 7.9, 1, 1), (7.9, W/2-.16, 1, 1)]
    bays = half+[(W-b1, W-a, n, m) for a, b1, n, m in half]

    def storey(g, y0, y1, tint, width, rows, d):
        g.quad(tint, 0, width, y0+.14, y1-.1, d)
        for a, c, n, m in rows:
            for lo, hi, k in ((y0+.14, y0+1, m), (y0+1, y1-.1, n)):
                for j in range(a > 0, k+1):
                    u = min(width-.07, a+(c-a)*j/k)
                    g.box(grid, u, u+(.07 if j in (0, k) else .045), lo, hi, d, d+.07, g.near)
        for y in (y0+.14, y0+1, y1-.16):
            g.box(grid, 0, width, y-.03, y+.03, d+.005, d+.075, g.near)
    for k, (y0, y1) in enumerate(b.floors()[1:]):
        storey(f, y0, y1, glass if k < 2 else attic, W, bays, -.05)
        f.box(beam, 0, W, y0-.16, y0+.12, -.05, .14)
    f.box(beam, 0, W, b.height-.12, b.height+.2, -.05, .2)
    f.box(pier, W/2-.15, W/2+.15, 3.7, b.height, -.05, .1)
    # Glazing turns the corner for one pane before the plastered side starts.
    for i, flip in ((1, True), (7, False)):
        g = b.front(i)
        cut = (g.width-1.2, g.width) if flip else (0, 1.2)
        n, holes = 4, []
        rest = (0, g.width-1.2) if flip else (1.2, g.width)
        for y0, y1 in b.floors()[1:]:
            us = [(rest[0]+(j+.5)*(rest[1]-rest[0])/n-.75, rest[0]+(j+.5)*(rest[1]-rest[0])/n+.75) for j in range(n)]
            holes += band(g, pier, us, y0+.95, y0+2.2, glass=TEAL, cols=2)
            g.quad(glass, *cut, y0+.14, y1-.1, -.02)
            g.box(beam, *cut, y0-.16, y0+.12, -.05, .14)
            for y in (y0+1, y1-.13):
                g.box(grid, *cut, y-.03, y+.03, -.02, .05, g.near)
            g.box(grid, cut[0] if flip else cut[1]-.07, cut[0]+.07 if flip else cut[1], y0+.1, y1-.1, -.02, .06, g.near)
            g.cooler(rest[0]+(rest[1]-rest[0])*.5, y0+.3)
        g.open(pier, 3.7, b.height, holes, *rest)
        g.wall(pier, 0, g.width, b.base, 3.7)
    # Attic behind a narrow ledge, under the wide eaves.
    x, z = f.n
    top = Volume(b, 'Ático Yolanda', list(translate(b.shape.buffer(-.55, join_style='mitre'), -x*.25, -z*.25).exterior.coords)[:-1],
                 b.height, [2.75], pier)
    g = top.front(top.facing(-715, -2106)[0])
    k = g.width/W
    storey(g, 0, 2.75, attic, g.width, [(a*k, c*k, n, m) for a, c, n, m in bays], -.02)
    g.box(pier, g.width/2-.15, g.width/2+.15, 0, 2.75, -.02, .1)
    top.finish(parapet=0, units=0)
    b.slab(('Concrete', '8b8a86'), b.height+2.95, .85, .2)
    b.slab(('Metal', '6b6d6c'), b.height+3.06, .92, .1)
    # Ground floor.
    red, yellow = ('Concrete', 'c5422f'), ('Concrete', 'e3c22e')
    gate = .7, 3.95, f.ground(2), 3.15, 9, SHADE
    holes = [gate, (4.25, 9, -.1, 3.2, 1.7), (9.35, 14.1, 0, 3.2, 1.5), (14.4, 18.3, .1, 3.2, 1.5)]
    f.open(('Concrete', '9b9a94'), b.base, 3.7, holes, jamb=('Concrete', '8f8b82'))
    with f.on(f.mid):
        f.quad(('Concrete', '4a4843'), *gate[:4], -9)
        f.quad(('Concrete', '9b3b2c'), 4.25, 9, -.1, 3.2, -1.7)
        f.shopfront(9.35, 14.1, 0, 3.2, reveal=1.5, bays=4, glass=NIGHT, frame=BLACK)
        f.shopfront(14.4, 18.3, .1, 3.2, reveal=1.5, bays=3, glass=NIGHT, frame=BLACK)
    for u in (1.1, 1.5, 1.9, 2.3, 2.7, 3.1, 3.5):
        f.box(BLACK, u, u+.05, gate[2], 2.7, -6, -5.95, f.near)
    f.box(('Concrete', 'd8d2c2'), 4.5, 7.3, .0, 1, -1.65, -1.1, f.near)
    f.quad(('Glass', 'e0c48a'), 4.6, 7, 1.5, 2.5, -1.66, f.near)
    f.panel(yellow, 4.3, 5.85, 2.95, 3.62, .15)
    f.panel(red, 5.85, 7.3, 2.95, 3.62, .15)
    f.panel(('Concrete', 'a88a2c'), 7.3, 8.9, 2.95, 3.62, .15)
    f.panel(('Concrete', '8b4a6c'), 9.5, 13.2, 2.7, 3.4, .5)
    f.panel(('Concrete', 'cfd6d2'), 13.6, 18, 2.75, 3.5, .9)
    f.wedge(('Metal', 'b9beba'), 13.5, 18.2, 3.66, 3.55, 0, 1.3)
    # Cut-out screen in front of the café.
    for u in (8.4, 9.05, 9.7, 10.35, 11):
        f.box(('Concrete', 'a9b09f'), u-.07, u+.07, f.ground(u), 2, 1.75, 1.85, f.near, True)
    for a in (8.4, 9.7):
        for u in (a+.3, a+.43, a+.9):
            f.box(('Concrete', 'a9b09f'), u, u+.06, f.ground(u), 1.95, 1.77, 1.83, f.near, True)
    f.box(('Concrete', 'a9b09f'), 8.33, 11.07, 1.95, 2.08, 1.74, 1.86, f.near, True)
    f.box(('Concrete', 'd9ccb0'), -1.3, .35, b.base, 1.95, 1.1, 1.75, f.mid, True)
    b.finish(parapet=0, units=0)


def park_view(ref='w383860905'):
    """Grey three storey block: window ribbons between two open balconies."""
    grey, deep, inner = ('Concrete', '8d979e'), ('Concrete', '7a838a'), ('Concrete', 'cbc8b4')
    b = house(ref, 'Park View', [3.95, 3.05, 3.05], grey)
    f = b.front(b.facing(-695, -2106)[0])
    W = f.width
    rows = b.floors()[1:]
    ribbons = [(u0, u1, y0+1.1, y0+2.7) for y0, _ in rows for u0, u1 in ((4.85, 9.35), (9.75, 13.35))]
    decks = [(u0, u1, y0+.02, y0+2.72, 1.7) for y0, _ in rows for u0, u1 in ((.16, 4.7), (13.55, W-.16))]
    f.open(deep, 3.95, b.height-.35, ribbons+decks, jamb=inner)
    for h in ribbons:
        f.window(*h, glass=('Glass', '3f5a72'), frame=('Metal', 'e6e8e6'), cols=5 if h[0] < 6 else 4, bar=.06)
        f.box(FRAME, h[0]-.05, h[1]+.05, h[2]-.1, h[2], 0, .09, f.near)
    f.box(grey, 0, W, b.height-.35, 11.2, .012, .2)
    f.wall(grey, 0, W, b.height-.35, b.height)
    f.box(('Concrete', '6c757b'), -.05, W+.05, 11.2, 11.28, -.3, .26, back=True)
    for u0, u1, y0, y1, r in decks:
        f.quad(inner, u0, u1, y0, y1, -r)
        left = u0 < 1
        a = u0+1.0 if left else u0+.95
        f.applied(a, a+2.7, y0+.75, y0+2.15, -r, 3, glass=('Glass', '39464a'))
        f.box(deep, u0-.16, u1+.1, y0-.2, y0+.02, 0, .32)
        solid = (u0+.05, u0+1.15) if left else (u1-1.15, u1-.05)
        bars = (solid[1], u1) if left else (u0, solid[0])
        f.box(WHITE, *solid, y0+.05, y0+.98, .2, .26, f.mid, True)
        f.railing(RAIL, *bars, y0, .98, .2, .12)
    f.box(('Concrete', 'd7dad8'), 4.75, 13.5, 3.93, 4.06, 0, .12)
    for u in (4.77, 9.55, 13.45):
        f.box(('Concrete', 'd7dad8'), u-.06, u+.06, 4.06, b.height-.35, 0, .07, f.mid)
    # Open ground floor on columns, planted wall with a gap for the door.
    under = [(.3, 4.5, f.ground(2.4), 3.55, 7, ('Concrete', '3f3e3b')), (4.9, 11, .1, 3.3, 2.8), (11.3, W-.3, .1, 3.3, 2.8)]
    f.open(('Concrete', '5f6265'), b.base, 3.95, under, jamb=('Concrete', '4b4a47'))
    with f.on(f.mid):
        f.quad(('Concrete', '33322f'), *under[0][:4], -7)
        f.shopfront(4.9, 11, .1, 3.3, reveal=2.8, bays=5, glass=NIGHT, frame=BLACK)
        f.shopfront(11.3, W-.3, .1, 3.3, reveal=2.8, bays=5, glass=NIGHT, frame=BLACK)
    f.wedge(('Concrete', '4a3530'), 9.7, W+.5, 3.75, 3.3, .02, 1.5)
    f.box(('Concrete', '3c2b27'), 9.7, W+.5, 3, 3.24, 1.44, 1.48, f.near, True)
    mural = ('Concrete', 'a3a78f'), ('Concrete', '6f8d84'), ('Concrete', 'c9bf9a')
    for a, c in ((5, 10.9), (12.1, W-.1)):
        f.box(mural[0], a, c, b.base, 1.25, 1.9, 2.15, f.mid, True)
        u = a+.2
        while u < c-.5:
            w = scene.rng.uniform(.25, .5)
            y = scene.rng.uniform(.5, 1.05)
            f.shape(mural[1+scene.rng.randrange(2)], [(u, f.ground(u)+.1), (u-.1, y*.7), (u+w/2, y), (u+w, y*.6), (u+w*.6, f.ground(u)+.1)], 2.165, f.near)
            u += w+scene.rng.uniform(.15, .5)
        f.hedge(a, c, 1.2, 1.7, .7, .75)
    f.box(('Metal', 'eceeec'), .3, 4.4, .75, .85, .9, .96, f.near, True)
    for i in (1, 4, 6, 10, 0):
        side(b, i, max(1, round(b.edges[i].width/3.4)), w=1.5, slab=deep, glass=TEAL, coolers=1)
    b.finish(parapet=.4, units=3)


def naranja(ref='w383860908'):
    """Orange shop block: plum panel, porthole, struts and yellow canopy."""
    orange, rib, plum = ('Concrete', 'd0724a'), ('Concrete', 'b85a36'), ('Concrete', '625054')
    yellow, glass = ('Concrete', 'e6a81c'), ('Glass', '557078')
    b = house(ref, 'Naranja', [4.1, 3, 2.9], orange)
    f = b.front(b.facing(-676, -2104)[0])
    W = f.width
    top = [(.95, 2.95), (3.45, 5.6), (6.9, 9), (9.4, 11.35), (13.85, 16.65)]
    wins = [(u0, u1, y0, y1) for y0, y1 in ((4.78, 6.62), (7.5, 9.62)) for u0, u1 in top]
    f.open(orange, 4.1, b.height, wins)
    for h in wins:
        plain = h[0] != 9.4 or h[2] > 7
        f.window(*h, glass=glass if plain else ('Glass', '7a4a42'), frame=BLACK, cols=2 if h[1] < 13 else 4)
        if h[0] in (3.45, 6.9) and h[2] > 7:
            f.quad(('Concrete', 'd8cfae'), h[0]+.08, h[0]+.6, h[2]+.06, h[3]-.06, -.14, f.near)
    for k, (y, d) in enumerate(((9.98, .1), (10.22, .2), (10.46, .32))):
        f.box(orange if k % 2 else rib, -.05, W+.05, y, y+.24, -.2, d, back=True)
    f.box(('Concrete', '55453f'), -.08, W+.08, 10.71, 10.8, -.25, .38, back=True)
    for u0, u1 in ((0, .7), (16.9, W)):
        f.box(rib, u0, u1, b.base, 9.98, 0, .1)
    f.box(plum, 11.55, 13.6, 4.1, 9.97, .012, .14)
    f.louvres(12.05, 12.95, 8.75, 9.6, .17, .012, ('Metal', '93a0a0'), .17)
    ring = [(12.42+.56*cos(tau*i/20), 5.78+.56*sin(tau*i/20)) for i in range(20)]
    hub = [(12.42+.36*cos(tau*i/20), 5.78+.36*sin(tau*i/20)) for i in range(20)]
    f.shape(('Glass', '31424a'), hub[::-1], .16, f.near)
    for a, c, p, q in zip(ring, ring[1:]+ring[:1], hub, hub[1:]+hub[:1]):
        f.near.face(orange, f.at(*c, .3), f.at(*a, .3), f.at(*p, .3), f.at(*q, .3))
        f.near.face(rib, f.at(*a, .14), f.at(*a, .3), f.at(*c, .3), f.at(*c, .14))
        f.near.face(rib, f.at(*q, .14), f.at(*q, .3), f.at(*p, .3), f.at(*p, .14))
    for u in (9.15, 13.4):
        f.near.tube(('Concrete', 'c9c4c6'), [f.at(u, 7, .05), f.at(u-.95, 4.6, 1.5)], .11, 8)
    # The fascia swells outwards from the passage to the shop door.
    plan = [(3.95, .5), (5.5, 1), (7.5, 1.4), (10, 1.65), (13, 1.7), (17.9, 1.7)]
    for (u, d), (v, e) in zip(plan, plan[1:]):
        f.part.face(yellow, f.at(v, 3.6, e), f.at(u, 3.6, d), f.at(u, 4.7, d), f.at(v, 4.7, e))
        f.part.face(yellow, f.at(v, 4.7, e), f.at(u, 4.7, d), f.at(u, 4.7, 0), f.at(v, 4.7, 0))
        f.part.face(('Concrete', 'd9d6cc'), f.at(v, 3.6, 0), f.at(u, 3.6, 0), f.at(u, 3.6, d), f.at(v, 3.6, e))
        for s in (.3, .7):
            m, t = u+(v-u)*s, (d+(e-d)*s)*.6
            f.near.face(('Metal', 'f4f2e4'), f.at(m+.12, 3.585, t-.12), f.at(m-.12, 3.585, t-.12), f.at(m-.12, 3.585, t+.12), f.at(m+.12, 3.585, t+.12))
    f.part.face(yellow, f.at(17.9, 3.6, 0), f.at(17.9, 3.6, 2.1), f.at(17.9, 4.7, 2.1), f.at(17.9, 4.7, 0))
    f.part.face(yellow, f.at(3.95, 3.6, .5), f.at(3.95, 3.6, 0), f.at(3.95, 4.7, 0), f.at(3.95, 4.7, .5))
    f.box(yellow, .5, 3.95, 3.55, 4.5, .012, .42)
    gate = .75, 4, f.ground(2.3), 3.5, 10, SHADE
    shop = 4.6, 16.6, .1, 3.58, .9
    f.open(orange, b.base, 4.1, [gate, shop], jamb=('Concrete', '8d5a46'))
    with f.on(f.mid):
        f.quad(('Concrete', '4f4642'), *gate[:4], -10)
        f.shopfront(*shop[:4], reveal=.9, bays=9, frame=('Metal', 'd7d9d6'), glass=('Glass', '3c4a4c'), plinth=('Concrete', 'b9b4aa'))
    f.quad(('Glass', 'c9cfc8'), 1.4, 3.4, 1, 2.7, -9.95, f.near)
    f.glass_rail(4.7, 15.5, f.ground(10)+.02, 1, 1.9)
    # Blue ramp beside the driveway.
    f.box(('Concrete', '2c62b4'), 4.15, 5.35, b.base, f.ground(4.7)+.06, 0, 1.75, f.mid, True)
    side(b, 1, 4, plum, glass=TEAL)
    for i in (3, 7):
        b.front(i).wall(('Concrete', '7d6768'), 0, b.edges[i].width, b.base, b.height)
    b.finish(parapet=.55, units=4)


def wing(f, W, y, out, rise, ridge, back=11, side=.35, ribs=14):
    """Light metal roof: a shallow gable whose front flares up over the street."""
    sheet, under = ('Metal', '8b857a'), ('Metal', '4f4c47')
    for a, c, p, q in ((-side, W/2, y, y+ridge), (W/2, W+side, y+ridge, y)):
        f.slope(sheet, (a, c, p, q, -back), (a, c, p, q, .05), .1)
        f.slope(sheet, (a, c, p, q, .05), (a, c, p+rise, q+rise, out), .1)
    for i in range(ribs+1):
        u = -side+.08+(W+2*side-.16)*i/ribs
        h = y+ridge*(1-abs(u-W/2)/(W/2+side))-.1
        f.slope(under, (u-.04, u+.04, h, h, -.3), (u-.04, u+.04, h+rise, h+rise, out-.05), .12, f.near)
    f.posts(under, [.4, W/4, W/2, 3*W/4, W-.4], y-.45, y, -.3, .1)


def alero(ref='w383860910'):
    """White block under an upturned roof, shops raised behind a planted wall."""
    b = house(ref, 'Alero', [4.3, 3, 3, 3.1], WHITE)
    f = b.front(b.facing(-775, -2108)[0])
    W, cols = f.width, [3, 6.8, 10.8, 14.6]
    y2, y3, y4 = 4.3, 7.3, 10.3
    blue = dict(glass=('Glass', '5f8794'), frame=('Metal', 'e9eae6'), cols=4, bar=.06)
    ribbon = [(.25, 2.8, y4+1.3, y4+2.5), (3.15, 6.6, y4+1.3, y4+2.5), (14.8, 17.25, y4+1.3, y4+2.5)]
    teal = [(7, 10.65, y2+1.15, y2+2.5), (11, 14.45, y2+1.15, y2+2.5), (14.8, 17.25, y2+1.15, y2+2.5)]
    loggias = [(6.95, 10.65, y4+.1, y4+2.75, 1.6), (11, 14.45, y4+.1, y4+2.75, 1.6),
               (.2, 2.85, y3+.1, y3+2.8, 1.8), (3.15, 6.65, y3+.1, y3+2.8, 1.8), (6.95, 10.65, y3+.1, y3+2.8, 1.8),
               (11, 14.45, y3+.1, y3+2.8, 1.8), (14.75, 17.3, y3+.1, y3+2.8, 1.8),
               (.2, 2.85, y2+.1, y2+2.8, 1.8), (3.15, 6.65, y2+.1, y2+2.8, 1.8)]
    f.open(WHITE, y2, b.height, ribbon+teal+loggias)
    for h in ribbon:
        f.window(*h, **blue)
    for h in teal:
        f.window(*h, **(blue | dict(glass=('Glass', '4f8f86'))))
    for u0, u1, y0, y1, r in loggias:
        f.quad(('Concrete', 'a29f95'), u0, u1, y0, y1, -r)
        f.applied(u0+.35, u1-.35, y0+.1, y0+2.2, -r, 3, glass=NIGHT, frame=('Metal', 'a9aca8'))
        f.railing(BLACK if y0 < 7 else ('Metal', '8d908d'), u0, u1, y0, 1, -.12, .15)
    for u in cols:
        f.box(PALE, u-.1, u+.12, y2, y4, 0, .14)
    for y in (y2, y3, y4):
        f.box(PALE, 0, W, y-.16, y+.06, 0, .2)
    wing(f, W, 14.4, 2.1, .8, .12)
    # Ground floor: two raised shops, entrance steps and the ramp to the rear.
    gate = 11.7, 16.9, f.ground(14), 3.6, 12, SHADE
    holes = [(.35, 2.85, .95, 3.1, 1.5), (3.15, 6.6, .95, 3.1, 1.5), (7, 10.5, .7, 3.1, 1.3), gate]
    f.open(('Concrete', 'cfcbc0'), b.base, y2, holes, jamb=('Concrete', 'a6a299'))
    with f.on(f.mid):
        f.shopfront(.35, 2.85, .95, 3.1, reveal=1.5, bays=2, glass=NIGHT, frame=BLACK)
        f.shopfront(3.15, 6.6, .95, 3.1, reveal=1.5, bays=3, glass=NIGHT, frame=BLACK)
        f.shopfront(7, 10.5, .7, 3.1, reveal=1.3, bays=3, glass=NIGHT, frame=BLACK)
        f.quad(('Concrete', '8a857b'), *gate[:4], -12)
    f.quad(('Glass', 'd5d6cc'), 12.4, 16.2, 1.5, 3.3, -11.95, f.near)
    f.panel(('Concrete', '262626'), .3, 6.6, 3.15, 3.95, .05)
    f.panel(('Concrete', '4a2f4f'), 7, 10.5, 3.15, 3.85, .05)
    f.box(('Concrete', 'c9bda2'), 0, 6.7, b.base, .9, 0, 1.5)
    f.hedge(.2, 6.5, .88, 1.1, .7, .65)
    f.steps(PALE, 7.2, 10.3, .7, 4, .24, 0, .35, .33)
    f.railing(BLACK, 7.2, 10.3, .7, .95, .3, .16)
    f.box(WHITE, 10.9, 11.5, b.base, .85, 0, 2.2, f.mid)
    for u in (16.95,):
        f.box(WHITE, u, u+.4, b.base, y2, 0, .18)
    for i, n in ((5, 8), (3, 4), (1, 5)):
        side(b, i, n, w=1.5, h=1.2, slab=PALE, glass=TEAL, coolers=2)
    b.finish(parapet=.8, units=0)


def twin(b, f, flip, glass, rail, parapet):
    """Shared order of the two sibling blocks: bay, two loggias, bay."""
    W, top = f.width, b.height+parapet
    grey = ('Concrete', 'b9b2a8')
    U = (lambda a, c: (W-c, W-a)) if flip else (lambda a, c: (a, c))
    ends, decks = [U(.62, 3.12), U(12.95, 15.6)], [U(3.8, 7.92), U(8.14, 12.3)]
    wins = [(a, c, y0+1.05, y0+2.58) for y0, _ in b.floors()[1:] for a, c in ends]
    logs = [(a, c, y0+.12, y0+2.72, 1.75) for y0, _ in b.floors()[1:] for a, c in decks]
    f.open(WHITE, b.levels[0], b.height, wins+logs)
    for h in wins:
        f.window(*h, glass=glass, frame=('Metal', 'dfe1dd'), cols=3, bar=.06)
    for a, c in (U(0, 3.7), U(12.4, W)):
        for y0, _ in b.floors()[1:]:
            # Each end bay stands slightly proud, with a shadow ledge on top.
            f.box(WHITE, a, c, y0-.12, y0+1.0, .012, .22, f.mid)
            f.box(grey, a, c, y0+2.68, y0+2.78, 0, .3)
    for k, (u0, u1, y0, y1, r) in enumerate(logs):
        f.quad(('Concrete', 'cfccc2'), u0, u1, y0, y1, -r)
        f.applied(u0+.5, u1-.7, y0+.05, y0+2.05, -r, 3, 2, NIGHT)
        level = k//2
        if rail[level] == 'panel':
            for a, c in ((u0, u0+1.5), (u1-1.5, u1)):
                f.box(('Concrete', 'a0968b'), a, c, y0, y0+.82, -.1, -.03, f.mid, True)
            f.railing(('Metal', 'b9b5ab'), u0+1.5, u1-1.5, y0, .82, -.08, .16)
        elif rail[level] == 'glass':
            f.glass_rail(u0, u1, y0, .95, -.1, ('Glass', '3d4c4c'), 1.1)
        else:
            f.railing(('Metal', '4b4f50'), u0, u1, y0, .95, -.1, .13)
    for y0, _ in b.floors()[1:]:
        f.box(grey, *U(3.7, 12.4), y0-.14, y0+.12, 0, .1)
    f.box(WHITE, 0, W, b.height-.12, top+.02, .012, .24)
    for u in (1, 3, W-3, W-1):
        f.box(('Metal', '5b5b58'), u, u+.05, top-.45, top-.4, .24, .75, f.near)


def gemelo_este(ref='w1348092065'):
    """Eastern sibling: raised shops and a garage mouth on the right."""
    b = house(ref, 'Gemelo Este', [3.6, 3, 3, 3], WHITE)
    f = b.front(b.facing(-797, -2106)[0])
    W = f.width
    twin(b, f, True, ('Glass', '52676e'), ('panel', 'bars', 'glass'), .8)
    f.cooler(W-7.95, 11.3, -.9)
    f.cooler(1.2, 6.05, .22)
    wing(f, W, 13.75, 1.7, .6, .4)
    gate = 12.95, W-.25, f.ground(14.6), 3.35, 13.5, SHADE
    shops = [(.45, 4.3, .75, 3.15, .25), (4.75, 8.3, .75, 3.15, .6), (8.75, 12.35, .75, 3.15, .25)]
    f.open(('Concrete', 'dcdad0'), b.base, 3.6, shops+[gate], jamb=('Concrete', 'b2b0a6'))
    with f.on(f.mid):
        f.shopfront(*shops[0][:4], bays=3, glass=('Glass', '2e6f86'), frame=('Metal', 'e9ebe8'))
        f.shopfront(*shops[1][:4], reveal=.6, bays=3, glass=NIGHT, frame=BLACK)
        f.shopfront(*shops[2][:4], bays=2, glass=('Glass', '45585a'), frame=('Metal', 'e9ebe8'))
        f.quad(('Concrete', '39372f'), *gate[:4], -13.5)
    f.quad(('Glass', '5aa6c0'), .6, 1.9, 1, 2.9, -.2, f.near)
    f.quad(('Concrete', 'd9cf2e'), 4.95, 6, .8, 1.35, -.48, f.near)
    f.quad(('Concrete', 'd9cf2e'), 7, 8.1, .8, 1.35, -.48, f.near)
    f.railing(BLACK, 4.8, 8.25, .75, 2.3, -.2, .2)
    f.panel(('Concrete', '2f5d93'), 8.8, 10.4, 2.72, 3.12, .0, .05)
    f.panel(('Concrete', 'c43a35'), 10.4, 12.3, 2.72, 3.12, .0, .05)
    f.quad(('Concrete', 'c43a35'), 9, 11.6, 1.25, 1.75, -.2, f.near)
    f.box(('Concrete', 'a9a69b'), .2, 12.5, b.base, .7, 0, 1.1)
    f.box(('Concrete', 'c4c2b8'), .1, 12.6, .66, .78, 0, 1.2)
    f.prism(('Concrete', 'b9c0b0'), [(0, 3.3), (0, b.base), (1.5, b.base), (1.3, .2)], 12.62, 12.85, f.mid)
    f.steps(PALE, 13, 14.1, .1, 3, .18, 0, .5, .35)
    f.near.post(('Concrete', '4a4038'), *[f.at(W-.12, 0, .42)[:2]]*2, b.floor+1, b.floor+b.height, .09, .09)
    f.near.post(('Concrete', 'd9a92e'), *[f.at(W-.12, 0, .42)[:2]]*2, b.floor+b.base, b.floor+1, .11, .11)
    side(b, 1, 9, ('Concrete', 'dcd6cc'), w=1.5, h=1.15, slab=('Concrete', 'b5aea4'), glass=TEAL, coolers=4)
    side(b, 5, 3, w=1.4, glass=TEAL, slab=('Concrete', 'b5aea4'), coolers=1)
    side(b, 3, 6, w=1.4, glass=TEAL, coolers=2)
    b.finish(parapet=.8, units=3)


def gemelo_oeste(ref='w383860915'):
    """Western sibling: dark glazed shop behind the trees, planted balconies."""
    b = house(ref, 'Gemelo Oeste', [3.7, 3.05, 3.05, 3.05], WHITE)
    f = b.front(b.facing(-815, -2108)[0])
    W = f.width
    twin(b, f, False, ('Glass', '47666c'), ('bars', 'bars', 'glass'), .9)
    for u in (8.6, 9.6, 10.9, 11.7):
        f.near.solid(('Foliage', '43602f', 'leaf'), *[[f.at(u+a*s, y, d) for a, d in ((.45, -.95), (-.45, -.95), (-.45, -.3), (.45, -.3))]
                                                       for y, s in ((9.9, .6), (10.95, 1))])
    f.cooler(12.45, 7.1, .22)
    wing(f, W, 14.05, 1.7, .45, .55)
    shop = 3.6, 10.9, .3, 3.35, 1.4
    small = 13.1, 15.3, .9, 2.9, .9
    f.open(('Concrete', 'd5cfc3'), b.base, 3.7, [(.6, 3.3, f.ground(1.5), 3.2, 1.4), shop, small], jamb=('Concrete', 'a8a49a'))
    with f.on(f.mid):
        f.shopfront(*shop[:4], reveal=1.4, bays=6, glass=('Glass', '2b3a3c'), frame=BLACK)
        f.quad(('Concrete', '3e3b37'), .6, 3.3, f.ground(1.5), 3.2, -1.4)
        f.window(*small[:4], reveal=.9, glass=NIGHT, frame=BLACK)
    f.box(('Concrete', 'b49c82'), 11.2, W, b.base, 3.45, .012, .16, f.mid)
    f.box(DARK, 13.1, 15.3, .9, 2.9, .0, .18, f.near)
    f.box(('Concrete', '8f8a80'), 3.5, 11, b.base, .28, 0, 1.2)
    f.box(('Concrete', '3c3a38'), 3.5, 11, 3.05, 3.35, .02, .1, f.near)
    side(b, 4, 4, w=1.6, h=1.25, slab=('Concrete', 'c9c4b9'), glass=TEAL, coolers=2)
    side(b, 2, 7, w=1.4, h=1.2, slab=('Concrete', 'c9c4b9'), glass=TEAL, coolers=3)
    side(b, 0, 9, ('Concrete', 'd9d6cc'), w=1.4, h=1.15, glass=TEAL, coolers=3)
    b.finish(parapet=.9, units=3)


def vicky(ref='w383884518'):
    """White corner house over a fruit shop: blue awnings and a boxed right bay."""
    brown, stone, dado = ('Concrete', '4a3a35'), ('Concrete', 'dccda8'), ('Concrete', '2f5a55')
    sash = dict(glass=('Glass', '3a403f'), frame=('Metal', 'cfd1cc'), cols=3, bar=.06)
    b = house(ref, 'Vicky', [3, 3.5, 3.45], WHITE)
    f = b.front(b.facing(-888, -2082)[0])
    W = f.width
    deck = [(2.25, 9.85, 3.1, 6.3, 1), (2.25, 9.85, 6.55, 9.7, 1.3)]
    left = [(.6, 1.95, 7.9, 9.45), (.4, 1.75, 4.55, 6.1)]
    f.open(WHITE, 3, b.height, deck+left, u1=9.95)
    f.wall(WHITE, 9.95, W, 3, b.height)
    f.window(*left[0], **(sash | dict(cols=2)))
    f.louvres(*left[1], color=('Glass', '6f8f92'))
    f.railing(BLACK, .55, 2, 7.85, 1.6, .04, .13)
    f.cooler(1.35, 5.3)
    for u0, u1, y0, y1, r in deck:
        f.quad(('Concrete', 'd3cdbd'), u0, u1, y0, y1, -r)
    for a in (2.5, 4.9, 7.5):
        f.applied(a+.9, a+2.1, 7.4, 9.1, -1.3, 2, glass=GLASS)
        f.applied(a, a+.8, 6.6, 9.1, -1.3, 1, glass=('Glass', '5b3b32'), frame=('Metal', '6a4a3e'))
        f.applied(a, a+2, 4.5, 5.9, -1, 2, glass=GLASS)
    f.box(brown, 2.2, 9.9, 6.45, 7.45, -.02, .08)
    f.box(WHITE, 0, 2.2, 6.35, 7.7, .012, .22, f.mid)
    for a, c in ((2.3, 5.9), (6.2, 9.8)):
        f.wedge(('Metal', '2b3c70'), a, c, 6.2, 5.35, .05, .95)
        f.box(('Metal', '223060'), a, c, 5.08, 5.27, .9, .93, f.near, True)
    f.panel(('Concrete', '4f9a86'), 1.9, 10, 3.75, 4.6, .12)
    f.panel(('Concrete', 'd8c3ac'), 1.9, 10, 3.05, 3.75, .12)
    # Boxed bay on the right with its own little eaves.
    bay = [(11, 14.1, 7.65, 9.35), (10.8, 13.9, 4.1, 5.8)]
    f.open(WHITE, 2.75, b.height, bay, 9.95, W, .55)
    for h in bay:
        f.window(*h, d=.55, **sash)
        f.wedge(brown, h[0]-.3, h[1]+.35, h[3]+.34, h[3]+.2, .55, 1)
    f.part.face(WHITE, *[f.at(u, 2.75, d) for u, d in ((W, 0), (9.95, 0), (9.95, .55), (W, .55))])
    for u, flip in ((9.95, 1), (W, -1)):
        f.part.face(WHITE, *[f.at(u, y, d) for d, y in ((0, b.height), (.55, b.height), (.55, 2.75), (0, 2.75))][::flip])
    f.box(('Concrete', 'cfc9bb'), -.65, 9.95, 2.95, 3.1, 0, .65)
    door = 5.55, 8.5, .05, 2.55, .5
    f.open(stone, b.base, 3, [door], jamb=DARK)
    with f.on(f.mid):
        f.window(5.55, 8.5, .05, 2.25, reveal=.5, glass=('Glass', '3b4440'), frame=('Metal', 'e8e9e5'), cols=3, bar=.1)
        f.quad(('Metal', '55595a'), 5.55, 8.5, 2.25, 2.55, -.45)
    for a, c in ((0, 5.5), (8.55, W)):
        f.box(dado, a, c, b.base, 1.02, .0, .05, f.mid)
        for y in (1.55, 2.1, 2.65):
            f.quad(('Concrete', 'c6b690'), a, c, y-.01, y+.01, .013, f.near)
    f.box(PALE, 4.6, 9.4, -.16, .03, .06, .4, f.mid)
    f.box(PALE, 4.4, 9.6, b.base, -.16, .06, .8, f.mid)
    # Service wing in the alley, seen past the right corner.
    f.box(('Concrete', 'd8cfb9'), W+.014, W+1.95, b.base, 5.2, -5, -.5)
    f.louvres(W+.2, W+1.75, 3.4, 5.05, -.48, .0, ('Metal', 'b9b7ad'), .17)
    f.box(('Concrete', '4a4a48'), W, W+2, 5.2, 5.28, -5, -.4, back=True)
    # Cross street side.
    g = b.front(1)
    n, holes = 7, []
    for y0 in (3.05, 6.55):
        for j in range(n):
            u = (j+.5)*g.width/n
            h = u-1.1, u+1.1, y0+1.05, y0+2.6
            g.window(*h, **(sash | dict(cols=2)))
            holes.append(h)
            if j % 3 == 1:
                g.cooler(u+1.25, y0+.5)
    low = [(3, 5.2, -.1, 2.3, .3), (12, 14.5, .9, 2.3, .2), (21, 24, -.2, 2.4, .3), (28.6, 30.4, .9, 2.3, .2)]
    g.open(WHITE, 3, b.height, holes)
    g.open(stone, b.base, 3, low)
    for u0, u1, y0, y1, r in low:
        (g.shutter if y0 < .5 else g.window)(u0, u1, y0, y1, reveal=r)
    g.box(('Concrete', 'cfc9bb'), 0, g.width, 2.95, 3.1, 0, .65)
    g.box(dado, 30.6, g.width, b.base, 1.02, 0, .05, f.mid)
    for i, n in ((9, 2), (5, 4)):
        side(b, i, n, glass=GLASS)
    b.slab(brown, b.height+.22, .45, .14)
    b.finish(parapet=0, units=2)


def carienda(ref='w383872369'):
    """White five storey slab: ribbon windows, stair tower and yellow shop."""
    cold = ('Concrete', 'e3e8ec')
    red, pale = ('Glass', '96443c'), ('Glass', 'b9c6c9')
    b = house(ref, 'Carienda', [3.45, 3.1, 3.1, 3.1, 3.1], cold)
    f = b.front(0)
    W = f.width
    left = [(.15, 7.2, 4.75, 5.8, 6, NIGHT), (.15, 7.1, 7.95, 9.05, 5, red), (.15, 6.95, 11, 12.2, 6, pale), (.15, 6.1, 14, 15.2, 5, pale)]
    right = [(8.8, 13.2, 4.95, 6.2, 4, NIGHT), (8.45, 12.95, 7.9, 9.15, 3, red), (8.1, 12.7, 11, 12.2, 3, pale), (8.05, 12.5, 14, 15.2, 4, NIGHT)]
    f.open(cold, 3.45, b.height, right, 7.45, W)
    f.open(cold, 3.3, b.height, left, 0, 7.45, .45)
    f.part.face(cold, *[f.at(u, 3.3, d) for u, d in ((7.45, 0), (0, 0), (0, .45), (7.45, .45))])
    for u, flip in ((0, 1), (7.45, -1)):
        f.part.face(cold, *[f.at(u, y, d) for d, y in ((0, b.height), (.45, b.height), (.45, 3.3), (0, 3.3))][::flip])
    for group, d in ((left, .45), (right, 0)):
        for k, (u0, u1, y0, y1, n, glass) in enumerate(group):
            f.window(u0, u1, y0, y1, d, glass=glass, frame=('Metal', 'eef0ee'), cols=n, bar=.06)
            f.box(('Concrete', 'd3d9dd'), u0-.15, u1+(.25 if d else .6), y1+.03, y1+.14, d, d+.26)
            if k == 0:   # White grilles on the first upper storey.
                for j in range(1, 4):
                    y = y0+(y1-y0)*j/4
                    f.quad(RAIL, u0, u1, y-.012, y+.012, d+.02, f.near)
                for j in range(1, 3*n):
                    u = u0+(u1-u0)*j/(3*n)
                    f.quad(RAIL, u-.012, u+.012, y0, y1, d+.022, f.near)
    f.quad(('Glass', '5d686d'), 2.95, 4.2, 8, 9, .32, f.near)
    for u, y, d in ((5.35, 13.35, .45), (7.6, 10.35, 0), (8.5, 10.35, 0), (9.1, 3.75, 0)):
        f.cooler(u, y, d)
    f.prism(('Concrete', 'eceeec'), [(-.3, b.height+.25), (-.3, b.height-.05), (.45, b.height-.05), (1.6, b.height+.12), (1.6, b.height+.3)], -.15, W+.2)
    f.prism(('Metal', '43484b'), [(-.3, b.height+.45), (-.3, b.height+.26), (1.72, b.height+.31), (1.72, b.height+.42)], -.2, W+.25)
    for u in (.3, 3.7, 7.1, 10.5, 13.3):
        f.near.tube(('Concrete', 'd3d9dd'), [f.at(u, b.height-.45, .45 if u < 7.4 else .02), f.at(u, b.height+.1, 1.45)], .05, 5)
    # Yellow shopfront below the projecting body.
    yellow = ('Concrete', 'ecb81f')
    shop, door, annex = (.95, 7.6, .35, 2.55, .2), (10.9, 11.9, -.35, 1.9, .3), (8.7, 10.5, .3, 2.4, .15)
    f.open(yellow, b.base, 3.45, [shop], 0, 8.4)
    f.open(('Concrete', 'e2dcc4'), b.base, 3.45, [annex, door], 8.4, W)
    f.window(*shop[:4], reveal=.2, glass=('Glass', '3d4a52'), frame=BLACK, cols=4)
    f.quad(('Concrete', '7fa3ad'), 1.1, 5.2, .5, 2.3, -.16, f.near)
    f.quad(('Concrete', 'd9825a'), 2.4, 4, .5, 1.5, -.145, f.near)
    f.quad(('Concrete', '4d5f6b'), 5.95, 7.4, .5, 2.3, -.16, f.near)
    f.window(*annex[:4], glass=('Glass', 'a9b8a8'), frame=FRAME)
    f.window(*door[:4], reveal=.3, glass=NIGHT, frame=('Metal', '6b5b4a'), cols=1)
    f.box(('Concrete', 'd5ceb4'), 12.2, 13.2, b.base, .15, 0, .9, f.mid)
    # Stair tower set back on the left.
    g = b.front(2)
    jal = [(.55, 2, y, y+1.6) for y in (4.3, 7.4, 10.5, 13.1)]
    entry = .4, 2.75, -.1, 2.35, .25
    top = b.height-.55
    g.open(cold, b.base, top, jal+[entry])
    for h in jal:
        g.louvres(*h, color=('Glass', '8a9a9e'), pitch=.2)
        g.railing(('Metal', '9ba1a2'), h[0]-.03, h[1]+.03, h[2]-.05, 1.65, .03, .24)
    g.window(*entry[:4], reveal=.25, glass=NIGHT, frame=BLACK)
    g.panel(('Concrete', 'e9ebea'), .02, 2.98, 2.5, 3.3, .05, .3)
    g.box(('Concrete', '3e3a39'), -.25, 3.01, top, top+.6, -.58, .6, back=True)
    g.wall(cold, 0, g.width, top, b.height, d=-.6)
    b.front(1).wall(cold, 0, b.edges[1].width, b.base, b.height)
    for i, n in ((9, 6), (3, 4), (7, 2)):
        side(b, i, n, w=1.3, glass=TEAL, slab=('Concrete', 'd3d9dd'), coolers=2)
    b.finish(parapet=0, units=3)


def turquesa(ref='w1347899667'):
    """White corner block with green slab lines over a wrapped turquoise awning."""
    green, plaster = ('Concrete', '4aa37e'), ('Concrete', 'eceae2')
    ochre, brick, plum = ('Concrete', 'bf7c31'), ('Concrete', 'a9482f'), ('Concrete', '5b2230')
    awning, rail = ('Metal', '21a3c9'), ('Metal', '4f8a74')
    b = house(ref, 'Turquesa', [3.6, 2.75, 2.75, 2.75], plaster)
    ups = [y for y, _ in b.floors()[1:]]
    top = b.height

    def slabs(f, a=0, c=None):
        for y in (*ups, top):
            f.box(green, a, f.width if c is None else c, y-.14, y+.12, 0, .14)

    def terrace(i, groups, color=rail, glass=NIGHT, depth=1.3):
        """Balcony bays with slim posts, green railing and dark openings."""
        f = b.front(i)
        holes = [(a, c, y+.14, y+2.55, depth) for y in ups for a, c in groups]
        f.open(plaster, 3.6, top+.35, holes)
        for u0, u1, y0, y1, r in holes:
            f.quad(('Concrete', 'd9d3c2'), u0, u1, y0, y1, -r)
            f.applied(u0+.3, u1-.3, y0+.05, y0+2.1, -r, max(2, round((u1-u0)/1.1)), glass=glass)
            f.railing(color, u0, u1, y0, .95, -.06, .12)
            n = max(2, round((u1-u0)/1.3))
            f.posts(FRAME, [u0+(u1-u0)*j/n for j in range(1, n)], y0+.95, y1, -.05, .05)
        slabs(f)
        return f
    slats, mesh = ('Concrete', '7c9a8b'), ('Concrete', '94a69d')
    dark = dict(glass=('Glass', '39434a'), frame=('Metal', 'e6e8e4'), bar=.06)

    def glazed(f, u0, u1, y, cols, color):
        """Balcony closed with tall panes over a barred railing."""
        f.window(u0, u1, y+1.02, y+2.55, d=.02, reveal=.12, cols=cols, **dark)
        f.quad(color, u0, u1, y+.12, y+1.02, .0, f.mid)
        for k in range(1, int((u1-u0)/.11)):
            f.quad(('Metal', '47524c'), u0+k*.11-.018, u0+k*.11+.018, y+.14, y+1, .02, f.near)
    f6, f5, f4, f7 = (b.front(i) for i in (6, 5, 4, 7))
    porch = .3, f6.width-.15, ups[0]+.14, ups[0]+2.55, 1.3
    f6.open(plaster, 3.6, top+.35, [(.15, f6.width-.12, y+.12, y+2.55) for y in ups[1:]]+[porch])
    f6.quad(('Concrete', 'd9d3c2'), *porch[:4], -1.3)
    for a in (.7, 2.2):
        f6.applied(a, a+1.1, porch[2], porch[2]+2, -1.3, 1, glass=('Glass', 'a8b0a4'), frame=('Concrete', 'd99a2e'), bar=.16)
    f6.railing(FRAME, *porch[:3], .95, -.06, .12)
    f6.posts(FRAME, (1.3, 2.5), porch[2]+.95, porch[3], -.05, .06)
    low, mid, high = ups
    f5.open(plaster, 3.6, top+.35, [(.12, 1.35, y+.12, y+2.55) for y in (mid, high)]+[
        (2.1, 3.3, mid+1, mid+2.3), (2.1, 3.3, high+1, high+2.3), (5, 7, high+1, high+2.3), (5, 7, mid+1, mid+2.3),
        (.6, 1.9, low+.9, low+2.4), (2.3, 8.3, low+.9, low+2.4), (8.8, 12.6, mid+1.15, mid+2.5)])
    for y in (mid, high):
        glazed(f6, .15, f6.width-.12, y, 4, slats)
        glazed(f5, .12, 1.35, y, 2, mesh)
        f5.window(2.1, 3.3, y+1, y+2.3, cols=2, **dark)
        f5.window(5, 7, y+1, y+2.3, cols=3, **dark)
    f5.window(.6, 1.9, low+.9, low+2.4, cols=2, **dark)
    f5.window(2.3, 8.3, low+.9, low+2.4, cols=6, **(dark | dict(glass=('Glass', '5b3a3c'))))
    f5.window(8.8, 12.6, mid+1.15, mid+2.5, cols=5, **(dark | dict(frame=BLACK)))
    f5.wedge(('Metal', 'd8dad4'), 8.5, 13, mid+2.95, mid+2.45, .15, 1.5)
    f5.cooler(10.2, mid+.3)
    f5.box(('Concrete', '4bb3b5'), 12.2, 12.9, low+.1, low+2.4, .0, .08, f5.near)
    # Far wing: solid white parapets below a dark ribbon, a downpipe between bays.
    bays = [(a, c, y+1.4, y+2.45) for y in ups for a, c in ((.3, 2.9), (3.35, f4.width-.2))]
    f4.open(plaster, 3.6, top+.35, bays)
    for h in bays:
        f4.window(*h, cols=3, **(dark | dict(frame=BLACK)))
    f4.box(('Concrete', 'dfe3dd'), 3.05, 3.2, 3.6, top, 0, .22, b.mid)
    # Jalousie pair on the blank wall between the two balconies.
    pair = [(.75, 2.95, y+1.05, y+2.25) for y in ups]
    f7.open(plaster, 3.6, top+.35, pair)
    for h in pair:
        f7.window(*h, cols=2, glass=('Glass', '93a49c'), frame=('Metal', 'eef0ec'), bar=.07)
        for k in range(1, 8):
            f7.quad(FRAME, h[0], h[1], h[2]+k*.15-.01, h[2]+k*.15+.01, -.13, f7.near)
    for f in (f4, f5, f6, f7):
        slabs(f)
    f8 = terrace(8, [(.35, 3), (3.5, 6.5)], ('Metal', '3f9a78'))
    for y in (mid, high, top):   # Cantilevered gallery on the west face.
        f8.box(green, 0, f8.width, y-.14, y+.12, .14, 1.05)
        if y < top:
            f8.railing(('Metal', '3f9a78'), 0, f8.width, y+.12, .9, .98, .14)
    for i, n in ((3, 2), (1, 3), (9, 2), (11, 1), (13, 5), (15, 2), (0, 3), (2, 2)):
        f = b.front(i)
        us = [((j+.5)*f.width/n-.75, (j+.5)*f.width/n+.75) for j in range(n)]
        with f.on(b.mid if i != 9 else b.core):
            holes = [h for y in ups for h in band(f, plaster, us, y+1, y+2.2, glass=TEAL, cols=3)]
            f.open(plaster, 3.6 if i in (9, 3) else b.base, top+.35, holes)
        if i != 9:
            f.quad(plaster, 0, f.width, 3.6 if i == 3 else b.base, top+.35, -.2)
        slabs(f)
    # Red-brown sheet over the first terrace, left of the corner.
    f8.wedge(('Metal', '8d4a3a'), -.3, 5.2, 6.1, 5.3, .15, 2.3)
    f8.posts(FRAME, (.1, 2.6, 5), 4.1, 5.35, 2.15, .06)
    f8.cooler(5.6, 4.15, .1)
    # Ground floor squares off the small recess and edges past the long wall.
    L, C, A, K = (-784.79, -2129.73), (-778.86, -2126.27), (-773.54, -2127.49), (-766.02, -2138.44)
    inner = b.edges[4].at(0, 0)[:2], b.edges[5].at(b.edges[5].width, 0)[:2]
    podium = Volume(b, 'Zócalo Turquesa', [A, K, inner[0], C], 0, [3.6], ochre)
    podium.edges, podium.shape = [], Polygon([A, K, b.edges[5].at(b.edges[5].width, 0)[:2]])

    def front(p, q):
        f = Wall(b.core, b.near, p, q, b.floor)
        f.mid = b.mid
        return f
    wall8, wallC, wallA = front(C, L), front(A, C), front(K, A)
    wallK = front(b.edges[4].at(b.edges[4].width, 0)[:2], K)
    arch = ('Metal', 'd8cfb8')
    for f, holes in ((wall8, [(.5, 2.9, 1, 2.9, 1), (3.4, 6.3, 1, 2.9, 1)]), (wallC, [(.6, 3.9, 1, 2.9, 1)]),
                     (wallA, [(1.2, 4.9, 1.05, 2.85, .25), (6, 9, 1.05, 2.85, .25), (10.4, 11.3, -.05, 2.3, .25)]),
                     (wallK, [(.8, 4.4, wallK.ground(2), 2.6, 2.5, SHADE)])):
        f.open(ochre, b.base, 3.6, holes, jamb=brick)
        for u0, u1, y0, y1, r, *_ in holes:
            f.quad(NIGHT, u0, u1, y0, y1, -r)
            f.box(('Concrete', '5a3a28'), u0-.1, u1+.1, y1, y1+.12, 0, .06, f.near)
            f.box(('Concrete', '5a3a28'), u0-.1, u1+.1, y0-.1, y0, 0, .08, f.near)
            if r < 1 and u1-u0 > 2:   # Arched lattice inside the openings.
                n = round((u1-u0)/.45)
                for j in range(n):
                    a, w = u0+(u1-u0)*j/n, (u1-u0)/n
                    f.box(arch, a, a+.05, y0, y0+1, -.2, -.15, f.near)
                    for p, q in (((a, y0+1), (a+w/2, y0+1.3)), ((a+w/2, y0+1.3), (a+w, y0+1))):
                        f.near.tube(arch, [f.at(*p, -.17), f.at(*q, -.17)], .025, 4)
        door = [h[:2] for h in holes if h[2] < .5]
        cuts = [0, *(u for h in door for u in h), f.width]
        for a, c in zip(cuts[::2], cuts[1::2]):
            f.box(brick, a, c, b.base, .85, .0, .06, b.mid)
    b._top(('Concrete', '9c978c'), podium.shape, b.floor+3.6)
    for p in (A, C):
        b.mid.bar(plum, p, b.edges[5].a, .55, .55, b.floor+b.base, b.floor+3.6)
    half = tuple((p+q)/2 for p, q in zip(A, K))
    skirt(wallA, awning, [L, C, A, half, K], 4.15, 3.35, 1.6, .38, [awning]*3+[('Metal', 'b9c6bd')])
    wallA.prism(brick, [(0, 3.3), (0, b.base), (1.5, b.base), (.7, .7), (.35, 2)], wallA.width-.28, wallA.width, b.mid)
    g = front(L, b.edges[9].at(0, 0)[:2])
    skirt(g, awning, [b.edges[9].at(0, 0)[:2], L], 4.15, 3.35, 1.6, .38)
    g = b.edges[9]
    g.wall(ochre, 0, g.width, b.base, 3.6)
    # Bar counter along the sidewalk.
    wallA.box(('Concrete', '8f8678'), 1, 9.6, .98, 1.08, .95, 1.5, b.near, True)
    for j in range(7):
        u = 1.2+j*1.36
        wallA.posts(BLACK, [u], wallA.ground(u), .98, 1.35, .06)
        if j < 6:
            wallA.near.tube(BLACK, [wallA.at(u, wallA.ground(u)+.1, 1.35), wallA.at(u+1.36, .9, 1.35)], .018, 4)
            wallA.near.tube(BLACK, [wallA.at(u, .9, 1.35), wallA.at(u+1.36, wallA.ground(u)+.1, 1.35)], .018, 4)
    b.edges[3].wall(ochre, 0, b.edges[3].width, b.base, 3.6)
    b.finish(parapet=0, units=3)
    scene.parts.remove(podium.core)
    scene.parts.remove(podium.near)
    scene.parts.remove(podium.mid)


def ocre(ref='w383872362'):
    """Ochre house turned restaurant: layered eaves, sails and a timber deck."""
    ochre, trim, tile = ('Concrete', 'e9b43c'), ('Concrete', 'd39a2c'), ('Metal', '4a4038')
    timber, pale = ('Concrete', '7a6450'), ('Concrete', 'b6a78f')
    sash = dict(glass=('Glass', '59666a'), frame=('Metal', 'c8c6b8'), cols=3, bar=.06)
    b = house(ref, 'Ocre', [3.4, 3.1, 3.3], ochre)
    f, a = b.front(8), b.front(10)
    W, H = f.width, b.height

    def eave(g, u0, u1, y, out, back=3):
        """Exposed yellow rafters below a dark tile edge."""
        g.slope(tile, (u0, u1, y+back*.16, y+back*.16, -back), (u0, u1, y-out*.16, y-out*.16, out), .09)
        g.slope(trim, (u0+.04, u1-.04, y-.1, y-.1, .0), (u0+.04, u1-.04, y-.1-out*.16, y-.1-out*.16, out-.04), .05, b.mid)
        n = round((u1-u0)/.62)
        for j in range(n+1):
            u = u0+.1+(u1-u0-.28)*j/n
            g.slope(ochre, (u, u+.08, y-.15, y-.15, 0), (u, u+.08, y-.15-out*.16, y-.15-out*.16, out-.06), .13, g.near)
    # Central body with the taller roof, then the sign bay and the covered balcony.
    wide = [(2, 5.1, 7.55, 9.25), (.6, 5.9, 3.75, 6.1, 1.4)]
    f.open(ochre, 3.4, H+.55, wide, 0, 6.9)
    f.window(*wide[0], **sash)
    with f.on(f.mid):
        f.shopfront(.6, 5.9, 3.75, 6.1, reveal=1.4, bays=4, glass=NIGHT, frame=('Metal', '8a7a62'))
    f.open(ochre, 3.4, H, [], 6.9, 10.3)
    f.box(('Concrete', '2f2a33'), 7.15, 10.15, 5.9, 9.35, .0, .1)
    f.panel(('Concrete', 'dcdad6'), 7.65, 9.9, 5.95, 9.1, .11, .06)
    f.box(ochre, 6.75, 7, 3.4, H+.4, 0, .18)
    balcony = (10.5, W-.15, 6.75, 9.25, 2.2), (10.5, W-.15, 3.7, 6, .5)
    f.open(ochre, 3.4, H, balcony, 10.3, W, jamb=('Concrete', 'c9952e'))
    f.quad(('Concrete', '8c6a34'), *balcony[0][:4], -2.2)
    f.applied(11, 12.6, 6.85, 8.9, -2.2, 2, glass=NIGHT)
    f.applied(13.1, 15, 7.5, 8.9, -2.2, 2, glass=NIGHT)
    f.quad(NIGHT, *balcony[1][:4], -.5)
    for u in (11.8, 13.1, 14.4):
        f.box(('Concrete', '3a302a'), u, u+.08, 3.7, 6, -.5, -.42, f.near)
    f.box(ochre, 10.3, W+.1, 6.5, 7.6, .012, .55)
    f.box(trim, 10.25, W+.15, 6.35, 6.5, 0, .62)
    f.posts(('Concrete', '3a302a'), (10.55, 13, W-.05), 7.6, 9.35, .45, .14, f.mid)
    eave(f, -.9, 7.3, H+.62, 1.3)
    eave(f, 6.9, 10.5, H-.1, .95)
    eave(f, 10.2, W+.9, H-.15, 1.35)
    hole = [(1.2, 4.2, 7.35, 8.95), (.5, 4.6, 3.75, 6.1, 1)]
    a.open(ochre, b.base, H, hole)
    a.window(*hole[0], **sash)
    a.quad(NIGHT, *hole[1][:4], -1)
    eave(a, -.3, a.width+.1, H+.05, 1.2)
    f.near.tube(ochre, [f.at(.05, H-.1, .1), f.at(.05, 3.5, .1)], .05, 5)
    # Timber deck over the planted wall, steps between two posts.
    deep = [(.3, 6.6, .1, 3, 2.5), (7.1, 9.9, .9, 3.2, 1.2), (10.5, W-.2, -.1, 3, 2.5)]
    f.open(trim, b.base, 3.4, deep, jamb=('Concrete', '5b4a38'))
    with f.on(f.mid):
        f.quad(('Concrete', '2d2723'), *deep[0][:4], -2.5)
        f.quad(('Concrete', 'cfc6b2'), *deep[1][:4], -1.2)
        f.shopfront(*deep[2][:4], reveal=2.5, bays=4, glass=NIGHT, frame=('Metal', '3f2f2a'))
    f.box(('Concrete', 'ece6d8'), 7.9, 9, .9, 3, -1.18, -1.1, f.near)
    # The deck steps back with the wall on the left, two metres behind the rest.
    for u0, u1, s, n in ((-5, -.05, -2.05, 3), (0, 6.7, 0, 4)):
        f.box(timber, u0, u1, 3.28, 3.44, s, 2.45+s)
        f.box(pale, u0-.1, u1+.05, 3.02, 3.28, 2.3+s, 2.42+s, f.mid, True)
        for j in range(n):
            u, v = u0+(u1-u0)*j/n, u0+(u1-u0)*(j+1)/n
            f.box(pale, u, u+.1, 3.44, 4.5, 2.3+s, 2.4+s, f.near, True)
            for y in (3.55, 4.4):
                f.box(pale, u+.1, v, y, y+.1, 2.33+s, 2.39+s, f.near, True)
            for p, q in ((3.62, 4.42), (4.42, 3.62)):
                f.near.tube(pale, [f.at(u+.08, p, 2.36+s), f.at(v, q, 2.36+s)], .04, 4)
        for u in (u0+.4, (u0+u1)/2, u1-.8):
            f.box(pale, u, u+.16, b.base, 3.02, 2.1+s, 2.26+s, f.mid, True)
            for t in (-.7, .7):
                f.near.tube(pale, [f.at(u+.08, 2.3, 2.2+s), f.at(u+.08+t, 3.02, 2.2+s)], .05, 4)
        f.box(ochre, u0, u1, b.base, .95, 1.6+s, 1.9+s, f.mid, True)
        f.hedge(u0+.4, u1-.3, .9, 1.25+s, .7, .55)
    for y in (3.55, 4.4):
        f.box(pale, .02, .08, y, y+.1, .42, 2.3, f.near, True)
    f.box(ochre, -5.1, -4.8, b.base, 3.02, -2.05, .3, f.mid, True)
    for u in (6.75, 10.1):
        f.box(ochre, u, u+.32, b.base, 3.4, 1.2, 1.52, f.mid, True)
    f.steps(('Concrete', '9a958a'), 7.12, 10.05, .9, 5, .25, 0, .35, .3)
    f.box(('Concrete', '2c2a2b'), 10.35, W+.6, 2.35, 3.35, 1.5, 1.6, f.mid, True)
    f.wedge(('Concrete', '3a3637'), 10.35, W+.6, 3.5, 3.36, .0, 1.55)
    f.posts(('Concrete', '3a302a'), (10.5, 13.1, W+.45), b.base, 3.35, 1.4, .14)
    for u0, u1 in ((10.6, 13), (13.2, W+.4)):
        f.railing(('Concrete', '3a302a'), u0, u1, f.ground(13), .95, 1.35, .28)
    # Tensioned sails: four corners and a raised peak.
    for u0, u1, peak, s in ((-5.75, -.2, 8.6, -2.05), (.1, 6.6, 8.75, 0)):
        corner = [(u0, 7.05, 2.38+s), (u1, 7.05, 2.38+s), (u1, 7.35, .25+s), (u0, 7.35, .25+s)]
        m = (u0+u1)/2
        tip, mids = (m, peak, .95+s), [(m, 7.4, 2.15+s), (u1-.45, 7.5, 1.3+s), (m, 7.75, .22+s), (u0+.45, 7.5, 1.3+s)]
        loop = [v for pair in zip(corner, mids) for v in pair]
        for p, q in zip(loop, loop[1:]+loop[:1]):
            f.mid.face(('Concrete', '7d796e'), f.at(*q), f.at(*p), f.at(*tip))
            f.mid.face(('Concrete', '5c5950'), f.at(p[0], p[1]-.02, p[2]), f.at(q[0], q[1]-.02, q[2]), f.at(tip[0], tip[1]-.02, tip[2]))
        f.posts(('Metal', '6a655c'), (u0, u1), 3.44, 7.05, 2.36+s, .08)
    for i in (11, 7, 1, 3, 5):
        side(b, i, max(1, round(b.edges[i].width/3.5)), w=1.4, glass=GLASS)
    b.slab(tile, H+.12, .2, .12)
    b.finish(parapet=0, units=2)


def moderno(ref='w383857314'):
    """White modernist shops: framed dark ribbons, slots and a louvred stair."""
    white, lip = ('Concrete', 'e4e9e7'), ('Concrete', 'cfd6d4')
    dark = dict(glass=('Glass', '2c3338'), frame=('Metal', '4c5154'), bar=.05)
    b = house(ref, 'Moderno', [3.9, 3.5], white)
    i = b.facing(-506, -2045)[0]
    f = b.front(i)
    W = f.width
    nx, nz = b.edges[0].n
    upper = b.shape.intersection(translate(b.shape, -nx*5.3, -nz*5.3))
    t = Volume(b, 'Moderno alto', list(orient(upper, 1).exterior.coords)[:-1], 7.4, [3.5], white)
    g = t.front(t.facing(-506, -2045)[0])
    s = W-g.width   # The upper floor starts here.
    low = [(1.95, 6.15, 5.2, 6.75), (6.45, 9.75, 5.25, 7.2), (11.45, 14.6, 5.25, 7.2), (17, 19.7, 5.6, 7.2), (21, 25.5, 5.6, 7.2)]
    slots = [(.25, 1.6, 4.5, 6.7, .9), (10.05, 11.15, 4.5, 7.25, .9), (19.85, 20.85, 4.5, 7.25, .9)]
    f.open(white, 3.9, 7.4, low+slots)
    high = [(6.4-s, 9.85-s, 1.15, 2.85), (11.45-s, 14.75-s, 1.15, 2.85), (17-s, 19.7-s, 1.15, 2.85), (21-s, 25.55-s, 1.15, 2.85)]
    top = [(10.05-s, 11.15-s, .3, 3.05, .9), (19.85-s, 20.85-s, .3, 3.05, .9)]
    g.open(white, 0, 3.5, high+top)
    for w, rows in ((f, low), (g, high)):
        for h in rows:
            w.window(*h, cols=4 if h[1]-h[0] < 4 else 5, **dark)
            # Raised frame around each ribbon.
            for box in ((h[0]-.12, h[1]+.12, h[3], h[3]+.1), (h[0]-.12, h[1]+.12, h[2]-.1, h[2]),
                        (h[0]-.12, h[0], h[2], h[3]), (h[1], h[1]+.12, h[2], h[3])):
                w.box(lip, *box, 0, .07, b.mid)
    for w, rows in ((f, slots), (g, top)):
        for u0, u1, y0, y1, r in rows:
            w.quad(('Concrete', '8f979a'), u0, u1, y0, y1, -r)
            w.applied(u0+.15, u1-.15, y0+.1, y0+2, -r, 1, glass=NIGHT, frame=BLACK)
            w.railing(BLACK, u0, u1, y0, 1, -.08, .12)
    # Louvred stair tower through all floors.
    f.quad(('Glass', '3a4245'), 14.95, 16.75, 3.3, 7.4, .02, b.mid)
    g.quad(('Glass', '3a4245'), 14.95-s, 16.75-s, 0, 3.1, .02, b.mid)
    for k in range(38):
        y = 3.35+k*.19
        f.box(('Concrete', 'bfc7c8'), 14.95, 16.75, y, y+.07, .02, .16, b.near)
    for u in (15.35, 15.8, 16.25):
        f.box(('Concrete', 'bfc7c8'), u, u+.06, 3.35, 10.5, .02, .13, b.near)
    for u in (14.85, 16.75):
        f.box(white, u, u+.12, 3.2, 10.6, 0, .2, b.mid)
    f.box(white, 0, s, 7.4, 8.45, -.2, .0, back=True)
    # Ribbed sheet canopy on the left, tall folded fascia on the right.
    sheet = ('Metal', 'e1e2de')
    f.wedge(sheet, -.4, 14.8, 4.35, 3.3, 0, 1.7, .07)
    for k in range(50):
        u = -.3+k*.305
        c = ('Metal', 'c3c5c1') if k % 7 else ('Metal', 'b3a195')
        f.near.face(c, f.at(u+.15, 3.345, 1.72), f.at(u, 3.345, 1.72), f.at(u, 4.395, .01), f.at(u+.15, 4.395, .01))
    f.panel(('Concrete', '2a8f8f'), 5.2, 8, 3.2, 3.75, 1.72, .06)
    f.panel(('Concrete', '35363a'), 8.15, 10.2, 3.2, 3.75, 1.72, .06)
    e = b.front(2)
    E = e.width   # The street corner is at u = 0 on this side.
    # Both arms of the fascia meet in a mitre at the street corner.
    k = 1.3/(1+f.n[0]*e.n[0]+f.n[1]*e.n[1])
    corner = f.at(W, 0)[:2]
    tip = corner[0]+k*(f.n[0]+e.n[0]), corner[1]+k*(f.n[1]+e.n[1])
    for ring in ([f.at(16.9, 0)[:2], f.at(16.9, 0, 1.3)[:2], tip, corner], [corner, tip, e.at(16, 0, 1.3)[:2], e.at(16, 0)[:2]]):
        ring = list(orient(Polygon(ring), 1).exterior.coords)[:-1]
        b.core.solid(lip, [(*q, b.floor+3.25) for q in ring], [(*q, b.floor+5.4) for q in ring])
    for k in range(41):
        f.prism(('Concrete', 'eef1ee'), [(1.3, 3.25), (1.44, 3.3), (1.44, 5.35), (1.3, 5.4)], 16.95+k*.3, 17.03+k*.3, b.near)
    for k in range(17, 39):
        e.prism(('Concrete', 'eef1ee'), [(1.3, 3.25), (1.44, 3.3), (1.44, 5.35), (1.3, 5.4)], -1+k*.43, -.92+k*.43, b.near)
    e.box(('Concrete', 'f0f2f0'), -.5, 6, 5.41, 6.3, .012, 1.3)
    e.box(('Concrete', 'f0f2f0'), -.5, 6, 3.25, 6.3, 1.312, 1.46)
    for k in range(1, 5):
        e.quad(('Concrete', 'b9c1be'), -.5+k*1.3, -.47+k*1.3, 3.25, 6.3, 1.472, b.near)
    f.panel(('Concrete', '3d73b8'), 21.5, 24, 4.1, 4.45, 1.46, .05)
    holes = [(.7, 7, .1, 3.15, 1.6), (7.4, 14.6, .1, 3.15, 1.6), (17.2, 27.3, .7, 3, 1.2)]
    f.open(('Concrete', 'c9cbc4'), b.base, 3.9, holes, jamb=('Concrete', '6d6a64'))
    with f.on(b.mid):
        f.shopfront(*holes[0][:4], reveal=1.6, bays=5, glass=NIGHT, frame=BLACK)
        f.shopfront(*holes[1][:4], reveal=1.6, bays=6, glass=NIGHT, frame=BLACK)
        f.shopfront(*holes[2][:4], reveal=1.2, bays=8, glass=('Glass', '27343a'), frame=BLACK)
    f.box(('Concrete', 'd6d5cb'), 17, W, b.base, .68, 0, .9, b.mid)
    f.box(('Concrete', 'bdb9ae'), 14.9, 16.7, b.base, 3.2, .0, .08, b.mid)
    # Cross street side: same ribbons, long glazed ground floor.
    rows, attic = [(2+k*6.1, 6.4+k*6.1, 5.25, 7) for k in range(7)], t.front([j for j, w in enumerate(t.edges) if w.n[0] > .9][0])
    e.open(white, 3.9, 7.4, rows[1:])
    attic.open(white, 0, 3.5, [(u0, u1, 1.15, 2.85) for u0, u1, *_ in rows])
    for u0, u1, *_ in rows:
        if u0 > 6:   # The corner panel covers the first one.
            e.window(u0, u1, 5.25, 7, cols=5, **dark)
        attic.window(u0, u1, 1.15, 2.85, cols=5, **dark)
    shop = 1.4, 15.5, .7, 3, .9
    e.open(('Concrete', 'c9cbc4'), b.base, 3.9, [shop, (E-8, E-3, -.2, 3, .3), (E-22, E-13, .8, 2.9, .2)])
    with e.on(b.mid):
        e.shopfront(*shop[:4], reveal=.9, bays=9, glass=('Glass', '27343a'), frame=BLACK)
    e.shutter(E-8, E-3, -.2, 3, reveal=.3)
    e.window(E-22, E-13, .8, 2.9, cols=6, reveal=.2, **dark)
    side(b, 0, 7, w=1.8, h=1.3, glass=GLASS, coolers=3)
    b.finish(parapet=0, units=0)
    t.finish(parapet=.4, units=5)


def basilak(ref='w1315836340'):
    """Cream walk-up: window ribbons, one open loggia and access galleries."""
    cream, inner, line = ('Concrete', 'd9d4bd'), ('Concrete', 'ded6b0'), ('Concrete', 'c3bfae')
    door = ('Concrete', '74382c')
    glass = dict(glass=('Glass', '46565c'), frame=('Metal', 'e4e5df'), cols=4, bar=.06)
    b = house(ref, 'Basilak', [3.5, 3.1, 3.1, 3], cream)
    f = b.front(b.facing(-612, -2092)[0])
    W = f.width
    y = [q for q, _ in b.floors()[1:]]
    wins = [(3.45, 7.7, q+1.1, q+2.6) for q in y]+[(8.15, 12.3, q+1.1, q+2.6) for q in (y[0], y[2])]
    deep = [(.15, 2.95, q+.15, q+2.75, 1.1) for q in y]+[(8.05, 12.4, y[1]+.15, y[1]+2.75, 1.9)]
    deep += [(12.75, W-.15, q+.15, q+2.75, 1.25) for q in y]
    f.open(cream, 3.5, b.height, wins+deep, jamb=inner)
    for h in wins:
        f.window(*h, **glass)
        f.box(('Metal', 'e4e5df'), h[0]-.05, h[1]+.05, h[2]-.09, h[2], 0, .07, f.near)
    for u0, u1, y0, y1, r in deep:
        f.quad(inner, u0, u1, y0, y1, -r)
        f.railing(('Metal', 'b9b6a6'), u0, u1, y0, .92, -.06, .16)
        if u0 > 12:
            f.box(door, u0+.15, u0+1, y0, y0+2.15, -r, -r+.05, f.mid)
            f.applied(u0+1.5, u0+3.9, y0+.75, y0+2.3, -r, 3, glass=('Glass', '5f6a66'))
            f.box(DARK, u0+1.14, u0+1.26, y0+1.75, y0+1.95, -r, -r+.1, f.near)
        elif u0 > 8:          # the open loggia sits in deep shade
            f.quad(('Concrete', '6d685a'), u0+.05, u1-.05, y0, y1-.05, -r+.02)
            f.applied(u0+.5, u1-.5, y0+.05, y0+2.2, -r+.03, 4, glass=NIGHT)
            f.box(('Concrete', 'd5d3cb'), u0+1.6, u0+3.4, y0+.45, y0+.52, -1.2, -.6, f.near, True)
        else:
            f.applied(u0+.6, u1-.4, y0+.85, y0+2.3, -r, 2, glass=('Glass', '5f6a66'))
    for q in y:
        f.box(line, 0, W, q-.13, q+.13, 0, .13)
    for u in (3.1, 7.92, 12.58):
        f.box(line, u-.1, u+.1, 3.5, b.height, 0, .09)
    f.box(('Metal', 'b9b6a6'), 3.18, 3.26, 3.5, b.height, .09, .17, f.near)
    f.slope(('Concrete', 'd5cfbd'), (-.1, W+.1, b.height+.22, b.height+.22, -4), (-.1, W+.1, b.height+.05, b.height+.05, .75), .12)
    f.box(('Concrete', '9a5a44'), -.12, W+.12, b.height-.04, b.height+.12, .72, .84, back=True)
    # Ground floor: shops left, passage in the middle, black canopy right.
    holes = [(.4, 3.6, .1, 3, 1.6), (3.9, 7.7, .1, 3, 1.6), (8.5, 12.2, f.ground(10), 3.1, 9, SHADE), (12.6, W-.3, .1, 2.8, .5)]
    f.open(('Concrete', '8f8a7e'), b.base, 3.5, holes, jamb=('Concrete', '5c5850'))
    with f.on(f.mid):
        f.shopfront(*holes[0][:4], reveal=1.6, bays=3, glass=NIGHT, frame=BLACK)
        f.shopfront(*holes[1][:4], reveal=1.6, bays=3, glass=NIGHT, frame=BLACK)
        f.quad(('Concrete', '2f2d2a'), *holes[2][:4], -9)
        f.quad(('Concrete', '6b4436'), *holes[3][:4], -.5)
    f.applied(13, 15, .15, 2.4, -.5, 2, glass=NIGHT, frame=BLACK)
    f.box(('Concrete', '222224'), 12.5, W+.3, 2.95, 3.85, .012, 1.1)
    f.panel(('Concrete', '62bcd0'), 15.2, 15.9, 3.02, 3.78, 1.1, .05)
    f.posts(BLACK, (12.65, W+.1), b.base, 2.95, 1, .1)
    for i, n in ((9, 3), (11, 3), (1, 3), (15, 3), (5, 2)):
        side(b, i, n, w=1.4, glass=TEAL, slab=line, coolers=1)
    b.finish(parapet=0, units=3)


def esquina_naranja(ref='w383857332'):
    """Orange corner walk-up: louvred stair, long white balconies, blue eaves."""
    orange, deep, soffit = ('Concrete', 'e3a468'), ('Concrete', 'cd8c50'), ('Concrete', 'e4e0d6')
    sash = dict(glass=('Glass', '4f5c60'), frame=('Metal', 'd0d2ce'), bar=.05)
    b = house(ref, 'Esquina naranja', [3.15, 2.7, 2.7, 2.65], orange)
    f, g = b.front(1), b.front(0)
    W, V = f.width, g.width
    y2, y3, y4 = 3.15, 5.85, 8.55
    decks = [(.0, 4.15, y2+.1, y2+2.15, 1.35), (.0, 4.15, y3+.1, y3+2.4, 1.35), (5, W, y4+.05, y4+2.45, 1.5)]
    attic = 1.9, 4.3, y4+1.05, y4+2.2
    f.open(orange, 3.15, b.height, [attic]+decks, jamb=deep)
    f.window(*attic, cols=4, **sash)
    for u0, u1, y0, y1, r in decks[:2]:
        f.quad(orange, u0, u1, y0, y1, -r)
        f.applied(1.75, 4, y0+.8, y0+1.85, -r, 4, glass=sash['glass'])
        f.railing(RAIL, u0, u1, y0, .9, -.02, .14)
        f.box(soffit, u0-.05, u1, y0-.14, y0+.04, 0, .1)
    f.quad(orange, *decks[2][:4], -1.5)
    f.applied(5.3, 7, y4+.15, y4+2.05, -1.5, 3, glass=sash['glass'])
    f.applied(7.6, 8.3, y4+.1, y4+2.05, -1.5, 1, glass=('Glass', 'c9cdc8'))
    f.box(soffit, 4.9, W+.02, y4-.16, y4+.04, 0, .85)
    f.railing(RAIL, 4.95, W, y4+.04, .92, .78, .14)
    # Stair louvres between the two orange piers.
    f.quad(('Glass', '2d3336'), 5.6, 7.6, 3.4, y4-.2, .014, f.mid)
    for k in range(24):
        f.box(('Concrete', 'dfe0db'), 5.58, 7.62, 3.42+k*.205, 3.54+k*.205, .014, .13, f.near)
    f.panel(('Concrete', 'c94f5c'), 6.1, 7.1, 7.1, 8.05, .14, .03)
    f.panel(('Concrete', 'd9b4bd'), 6.15, 7.1, 5.3, 6.9, .14, .03)
    f.panel(('Concrete', 'd8cfcd'), 6.05, 7.15, 4.35, 4.85, .14, .03)
    # Right half: three open storeys of balconies.
    rows = [(.12, V-.1, q+.05, q+2.42, 1.5) for q in (y2, y3, y4)]
    g.open(orange, 3.15, b.height, rows, jamb=deep)
    for k, (u0, u1, y0, y1, r) in enumerate(rows):
        g.quad(orange, u0, u1, y0, y1, -r)
        for a, w, n in ((.5, 1.6, 2), (2.6, 1, 1), (4.1, 1.9, 2), (6.6, 1.4, 2)):
            tall = n == 1
            g.applied(a, a+w, y0+(.05 if tall else .75), y0+2.05, -r, n, glass=sash['glass'])
        g.box(soffit, 0, V+.1, y0-.19, y0, 0, .85)
        g.railing(RAIL, .02, V+.05, y0, .92, .78, .14)
    b.slab(soffit, b.height+.1, 1.35, .14)
    b.slab(('Metal', '35508f'), b.height+.2, 1.42, .1)
    # Shop with a rolled canvas awning, then the black café.
    canvas = ('Concrete', 'e3ddd0')
    f.open(('Concrete', 'd9d6cb'), b.base, 3.15, [(.3, W-.25, .0, 2.5, .25)])
    with f.on(f.mid):
        f.shopfront(.3, W-.25, 0, 2.5, bays=6, glass=NIGHT, frame=('Metal', 'd9dad4'), plinth=('Concrete', '2b4f7c'))
    f.railing(('Metal', 'dcdcd4'), .4, 3, .7, 1.5, -.1, .16)
    f.railing(('Metal', 'dcdcd4'), 5.9, 8.2, .7, 1.5, -.1, .16)
    f.prism(canvas, [(.0, 3.1), (.7, 3.12), (1.3, 3), (1.62, 2.78), (1.7, 2.5), (1.62, 2.5), (1.2, 2.72), (.0, 2.85)], .15, W+.05)
    f.posts(('Metal', 'e4e4de'), (.3, W-.1), b.base, 2.55, 1.6, .08)
    g.open(('Concrete', '2b2a2c'), b.base, 3.15, [(.4, V-.3, .0, 2.5, 1.2)])
    with g.on(g.mid):
        g.shopfront(.4, V-.3, 0, 2.5, reveal=1.2, bays=6, glass=NIGHT, frame=BLACK)
    g.box(('Concrete', '1f1f21'), 0, V, 2.5, 3.1, .012, .95)
    for u in (1, 2.6, 4.4, 6.2, 7.6):
        x, z, _ = g.at(u, 0, 1.35)
        h = b.floor+g.ground(u)
        g.near.post(('Concrete', 'a8563c'), (x, z), (x, z), h, h+.34, .15, .2, 8)
        for turn in range(3):
            dx, dz = cos(turn*tau/6)*.42, sin(turn*tau/6)*.42
            g.near.face(('Foliage', '4d7037', 'leaf'), (x-dx, z-dz, h+.28), (x+dx, z+dz, h+.28), (x+dx, z+dz, h+1.05), (x-dx, z-dz, h+1.05),
                        uv=[(0, 0), (.84, 0), (.84, .77), (0, .77)])
    side(b, 2, 4, w=1.9, h=1.15, slab=soffit, cols=4, glass=sash['glass'])
    side(b, 3, 1, w=1.9, h=1.15, slab=soffit, glass=sash['glass'])
    side(b, 7, 4, w=1.4, glass=TEAL)
    b.finish(parapet=0, units=2)


for compose in (saba, yolanda, park_view, naranja, alero, gemelo_este, gemelo_oeste, vicky,
                carienda, turquesa, ocre, moderno, basilak, esquina_naranja):
    compose()

if __name__ == '__main__':
    scene.build('Fourteen individually composed fronts of Vía Argentina. Outlines mapped, façades read from open '
                'street photos, hidden walls and depths estimated.')
