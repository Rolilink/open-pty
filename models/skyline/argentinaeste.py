# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · Vía Argentina, tramo este. Twenty-four buildings composed one by one.

Mapped: outlines, positions and storey tags from OpenStreetMap, sidewalk level
from the shared terrain. Measured by eye on open street photos warped onto the
mapped frontages: bays, openings, slab heights, awnings, colours (about ±0.4 m).
Estimated: recess depths, side and rear walls, tower floors above the photos,
roofs seen only from below and everything hidden by trees. Signs are blank on purpose.
"""
from contextlib import contextmanager
from math import cos, dist, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import LineString, Polygon
from shapely.geometry.polygon import orient

from street_flora import banyan, hedge
from street_fronts import GLASS, Building, Front, shade
from street_kit import Scene

scene = Scene(__file__, 2207)

WHITE, CREAM, GREY = ('Concrete', 'e8e7e1'), ('Concrete', 'e6dcc2'), ('Concrete', 'b4b3ae')
DARK, SHADOW = ('Concrete', '2c2b2b'), ('Concrete', '4a4845')
NIGHT, TEAL, BLUE = ('Glass', '1d2529'), ('Glass', '4f8d88'), ('Glass', '5d7c8c')
FRAME, BLACK, STEEL = ('Metal', 'dfe1de'), ('Metal', '2a2c2e'), ('Metal', '8f9496')
WOOD, TILE = ('Concrete', '7a4a2b'), ('Concrete', 'b06f52')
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

    def persiana(self, u0, u1, y0, y1, d=0, r=.1, color=('Glass', '6c7d80'), pitch=.17):
        with self.on(self.mid):
            self.louvres(u0, u1, y0, y1, d, r, color, pitch)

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

    def balcon(self, u0, u1, y, depth, slab, rail, h=1.0, solid=False, thick=.18, step=.2, mids=0, d=0):
        """Projecting slab with a railing or a solid parapet."""
        self.box(slab, u0, u1, y-thick, y, d, d+depth, self.mid)
        if solid:
            self.box(rail, u0, u1, y, y+h, d+depth-.1, d+depth, self.mid, True)
            for a, b in ((u0, u0+.1), (u1-.1, u1)):
                self.box(rail, a, b, y, y+h, d, d+depth-.1, self.mid, True)
            return
        self.baranda(rail, u0, u1, y, h, d+depth-.04, step, mids)
        for u in (u0+.02, u1-.02):
            self.rieles(rail, u, y, h, d, d+depth-.05, max(step, .2))

    def rotulo(self, color, u0, u1, y0, y1, d=0, thick=.1, edge=None):
        """Blank sign panel, also kept in the middle distance."""
        self.box(edge or (color[0], shade(color[1], .7)), u0, u1, y0, y1, d, d+thick, self.mid, True)
        self.quad(color, u0+.06, u1-.06, y0+.06, y1-.06, d+thick+.013, self.mid)

    def postes(self, color, us, y0, y1, d, size=.1, part=None):
        for u in us:
            self.box(color, u-size/2, u+size/2, y0, y1, d-size/2, d+size/2, part or self.near, True)

    def columna(self, color, u, y0, y1, d, r=.25, sides=10, part=None):
        p = self.at(u, 0, d)[:2]
        (part or self.mid).post(color, p, p, self.floor+y0, self.floor+y1, r, r, sides, False)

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

    def tejas(self, color, u0, u1, y_wall, y_edge, d0, d1, paso=.42, thick=.1):
        """Clay-tile lean-to: plate in the middle part, rolls in the near part."""
        self.wedge(color, u0, u1, y_wall, y_edge, d0, d1, thick)
        n = max(1, round((u1-u0)/paso))
        w = (u1-u0)/n
        for i in range(n):
            a, c = u0+(i+.2)*w, u0+(i+.8)*w
            m = (a+c)/2
            for p, q, v, x, tint in ((a, m, .012, .07, color), (m, c, .07, .012, (color[0], shade(color[1], .82)))):
                self.near.face(tint, self.at(q, y_edge+x, d1), self.at(p, y_edge+v, d1),
                               self.at(p, y_wall+v, d0), self.at(q, y_wall+x, d0))

    def toldo(self, color, u0, u1, y_wall, y_edge, out, drop=.3, d=0, thick=.03):
        """Canvas awning with a hanging valance."""
        self.wedge(color, u0, u1, y_wall, y_edge, d, d+out, thick)
        low = color[0], shade(color[1], .84)
        self.box(low, u0, u1, y_edge-drop, y_edge-.01, d+out-.02, d+out, self.mid, True)
        for u in (u0, u1):
            self.mid.face(low, self.at(u, y_edge-thick, d+out), self.at(u, y_wall-thick, d), self.at(u, y_edge-drop, d+out))

    def seto(self, u0, u1, y, d, width=.6, height=.6):
        h = self.floor+y
        hedge(scene, self.near, [self.at(u0, 0, d)[:2], self.at(u1, 0, d)[:2]], lambda x, z: h, width, height)

    def plan(self, *points):
        """Plan points from (u, d) pairs."""
        return [self.at(u, 0, d)[:2] for u, d in points]

    def mesa(self, u, d, color=('Concrete', '9a5a30'), long=1.5, y=0):
        """Timber table with two benches, parallel to the street."""
        self.box(color, u-long/2, u+long/2, y+.72, y+.78, d-.32, d+.32, self.near)
        for e in (-.6, .6):
            self.box(color, u-long/2, u+long/2, y+.42, y+.47, d+e-.13, d+e+.13, self.near)
        for v in (u-long/2+.15, u+long/2-.15):
            self.box(BLACK, v-.03, v+.03, y-.3, y+.72, d-.05, d+.05, self.near)
            self.box(BLACK, v-.03, v+.03, y+.36, y+.42, d-.6, d+.6, self.near)


def dress(b, name):
    b.mid = scene.part('Edificios', f'Mid Vanos {name} · {b.ref}')
    for f in b.edges:
        f.__class__, f.mid = Wall, b.mid
    return b


def casa(ref, name, levels, wall, **kw):
    return dress(Building(scene, ref, name, levels, wall, **kw), name)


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


def cara(b, n):
    """Longest edge facing a plan direction."""
    i = max(range(len(b.edges)), key=lambda i: b.edges[i].width*(b.edges[i].n[0]*n[0]+b.edges[i].n[1]*n[1] > .85))
    return b.front(i)


def caras(b, f):
    """Front, left, right and back of a volume aligned with front f."""
    a, n = f.a, f.n
    return [cara(b, v) for v in (n, (-a[0], -a[1]), a, (-n[0], -n[1]))]


def lado(b, f, n, color=None, w=1.3, h=1.25, sill=1.0, cols=2, coolers=0, slab=None, desde=1, **kw):
    """Apartment side: n evenly spaced windows per storey."""
    if isinstance(f, int):
        f = b.front(f)
    color, holes = color or b.wall, []
    for k, (y0, y1) in enumerate(b.floors()):
        if k < desde:
            continue
        holes += [((j+.5)*f.width/n-w/2, (j+.5)*f.width/n+w/2, y0+sill, min(y1-.2, y0+sill+h)) for j in range(n)]
        if slab:
            f.box(slab, 0, f.width, y0-.1, y0+.08, 0, .06, b.mid)
        for j in range(coolers if k % 2 else 0):
            f.cooler(min(f.width-1, (j+.5)*f.width/n+w/2+.15), y0+.35)
    f.muro(color, b.base, b.height, f.vanos(holes, cols=cols, **kw))
    return f


def macizo(part, color, points, lo, hi):
    """Solid over plan points, any winding."""
    ring = list(orient(Polygon(points), 1).exterior.coords)[:-1]
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def pretil(part, color, line, lo, hi, thick=.12):
    """Parapet along an open plan line."""
    shape = LineString(line).buffer(thick/2, cap_style='flat', join_style='mitre').simplify(.003)
    macizo(part, color, list(shape.exterior.coords)[:-1], lo, hi)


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


def piedra(f, u0, u1, y0, y1, d0, d1, color, n, big=.4, tones=(.76, .87, 1.1, 1.18)):
    """Rubble wall with stones of other tones standing out."""
    f.box(color, u0, u1, y0, y1, d0, d1, f.mid, True)
    for _ in range(n):
        w, h = scene.rng.uniform(big*.5, big), scene.rng.uniform(big*.35, big*.7)
        u, y = scene.rng.uniform(u0+.04, u1-w-.04), scene.rng.uniform(y0+.04, max(y0+.05, y1-h-.04))
        tint = color[0], shade(color[1], scene.rng.choice(tones))
        f.shape(tint, [(u+w, y+h*.2), (u+w*.45, y), (u, y+h*.35), (u+w*.2, y+h), (u+w*.85, y+h*.9)], d1+.013, f.near)


def celosia(f, color, u0, u1, y0, y1, d, step=.28, w=.05):
    """Diagonal lattice."""
    h = y1-y0
    for sign in (1, -1):
        k = u0-h if sign > 0 else u0
        while k < (u1 if sign > 0 else u1+h):
            a, b = max(u0, min(u1, k)), max(u0, min(u1, k+sign*h))
            ya, yb = y0+abs(a-k), y0+abs(b-k)
            if abs(b-a) > .1:
                lo, hi = sorted(((a, ya), (b, yb)))
                f.shape(color, [(hi[0], hi[1]), (lo[0], lo[1]), (lo[0], lo[1]+w*1.4), (hi[0], hi[1]+w*1.4)], d+sign*.008, f.near)
            k += step


def sombrilla(f, u, d, y, color=('Concrete', '3a3b3e'), size=1.25, rise=.55):
    """Square canvas umbrella."""
    x, z = f.at(u, 0, d)[:2]
    f.near.post(BLACK, (x, z), (x, z), f.floor-.2, f.floor+y+rise, .03, .03, 5, False)
    ring = [f.at(u+i*size, y, d+j*size) for i, j in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    top = (x, z, f.floor+y+rise)
    for p, q, tone in zip(ring, ring[1:]+ring[:1], (1, 1.15, .92, 1.05)):
        f.mid.face((color[0], shade(color[1], tone)), p, q, top)
    for p, q in zip(ring, ring[1:]+ring[:1]):
        f.near.face(color, (p[0], p[1], p[2]-.16), (q[0], q[1], q[2]-.16), q, p)


def balcones_blancos(ref='w383872365'):
    """Seven white storeys with angular balconies over a bar with dark canvas."""
    b = casa(ref, 'Balcones blancos', [3.0, 3.0], WHITE, lift=-.3)
    f, sw, w = b.front(5), b.front(7), b.front(9)
    # Ground floor bar set back under the first slab.
    bays = [(.3, 4.0, 0, 2.75, 1.4, SHADOW), (4.45, 9.4, 0, 2.75, 1.4, SHADOW), (9.85, 14.5, 0, 2.75, 1.4, SHADOW)]
    f.muro(WHITE, b.base, 6.0, [(4.6, 9.2, 4.4, 5.6)], bays, jamb=WHITE)
    f.vanos([(4.6, 9.2, 4.4, 5.6)], cols=4, glass=TEAL)
    f.tienda(.3, 4.0, 0, 2.75, -1.4, bays=3, frame=FRAME, glass=NIGHT)
    f.tienda(4.45, 9.4, 0, 2.75, -1.4, bays=4, frame=BLACK, glass=NIGHT)
    f.fondo(DARK, 9.85, 14.5, 0, 2.75, -1.4)
    for u in (10.4, 12.2):
        f.box(WOOD, u, u+1.4, 0, 1.05, -1.3, -.9, b.mid, True)
        f.box(('Concrete', '9a5a30'), u-.1, u+1.5, 1.05, 1.12, -1.35, -.8, b.near)
    f.rotulo(('Concrete', 'd8a02c'), 4.7, 7.2, 3.1, 4.1, .05)
    f.rotulo(('Concrete', '9c2f26'), 7.25, 9.2, 3.1, 4.1, .05)
    f.tejas(TILE, 9.8, 14.6, 3.35, 2.95, .02, .8)
    for u, d, s in ((2, 1.25, 1.2), (8, 1.25, 1.2), (12.4, 1.3, 1.15)):
        sombrilla(f, u, d, 2.35, size=s)
    for u in (1.8, 5.1, 7.7):
        f.mesa(u, 1.3, y=-.3)
    timber = ('Concrete', '8a4a26')
    for u in (10.9, 12.5):
        c = [f.at(u+.55*cos(a), .62+.55*sin(a), .22) for a in [tau*i/12 for i in range(13)]]
        f.near.tube(timber, c, .035, 4)
        for i in range(6):
            a = tau*i/6
            f.near.tube(timber, [f.at(u, .62, .22), f.at(u+.53*cos(a), .62+.53*sin(a), .22)], .018, 3)
    f.box(timber, 10.1, 13.3, 1.18, 1.26, .16, .28, b.near, True)
    # Tiled low wall, kiosk and blank wall on the corner side.
    sw.muro(WHITE, b.base, 6.0, [], [(5.6, 9.4, .1, 2.7, 1.2, SHADOW)])
    sw.fondo(NIGHT, 5.6, 9.4, .1, 2.7, -1.2)
    sw.box(('Concrete', 'c9c9a8'), .2, 5.4, 0, 1.05, 0, .25, b.mid)
    for i in range(20):
        for j in range(3):
            tint = scene.rng.choice(('c6b23c', '5d8f45', 'd9d6c6', '3f7a4a', 'c77f2f'))
            sw.quad(('Concrete', tint), .25+i*.255, .48+i*.255, .1+j*.32, .38+j*.32, .263, b.near)
    sw.rotulo(('Concrete', 'd8a02c'), 1, 4.2, 2.5, 3.3, .05)
    w.muro(WHITE, b.base, 6.0, [(5.2, 7.4, .9, 2.3)])
    w.vanos([(5.2, 7.4, .9, 2.3)], cols=2, glass=NIGHT)
    w.box(('Concrete', 'b5673c'), 1, 3.6, 0, 2.5, 0, 1.5, b.mid)
    w.box(GREY, .6, 4.2, 2.5, 2.68, 0, 2, b.mid)
    # Apartments behind the balcony strip.
    strip = 1.9
    hull = b.shape.exterior.coords
    cut = Polygon([*f.plan((-1, 1), (15.2, 1), (15.2, -strip), (2.2, -strip))]).union(
        Polygon([*sw.plan((-.5, 3), (11, 3), (12.5, -strip), (-.5, -strip))]))
    rest = max(getattr(Polygon(hull).difference(cut), 'geoms', [Polygon(hull).difference(cut)]), key=lambda g: g.area)
    levels = [3.3]*5
    t = Cuerpo(b, 'Balcones blancos alto', list(rest.simplify(.05).exterior.coords)[:-1], 6, levels, WHITE)
    for e in t.edges:
        i = t.edges.index(e)
        if e.n[0]*f.n[0]+e.n[1]*f.n[1] > .5 or e.n[0]*sw.n[0]+e.n[1]*sw.n[1] > .5:
            t.done.add(i)
            if e.width < 1.5:
                e.muro(WHITE, 0, 16.5)
                continue
            n = max(1, round(e.width/3.1))
            wins = [(j*e.width/n+.3, (j+1)*e.width/n-.3, 3.3*k+.15, 3.3*k+2.5) for k in range(5) for j in range(n)]
            e.muro(WHITE, 0, 16.5, e.vanos(wins, cols=3, glass=TEAL if i % 2 else ('Glass', '43605c'), frame=FRAME))
            for k in range(5):
                u = ((k*2) % n)*e.width/n
                e.box(('Concrete', 'd9b25a'), u+.35, u+1.2, 3.3*k+.15, 3.3*k+2.5, -.06, .03, t.mid)
    lado(t, cara(t, b.edges[4].n), 3, desde=0, glass=TEAL)
    t.finish(0, units=2)
    line = [b.edges[8].at(1.6, 0, .1)[:2], sw.at(.2, 0, .55)[:2], sw.at(5, 0, .9)[:2], f.at(-.4, 0, .9)[:2]]
    for k in range(6):
        y, sway = b.floor+6+3.3*k, (-.25, .35, 0, .3, -.1, .2)[k]
        tail = [f.at(3.4, 0, .5+sway)[:2], f.at(9.6, 0, .75-sway)[:2], f.at(10.6, 0, -.4)[:2]]
        edge = line+tail
        back = [f.at(10.6, 0, -strip-.1)[:2], f.at(1.5, 0, -strip-.1)[:2], sw.at(5, 0, -strip-.1)[:2], b.edges[8].at(1.6, 0, -1.6)[:2]]
        macizo(b.core if k in (1, 3, 5) else b.mid, WHITE, edge+back, y-.3, y)
        if k < 5:
            pretil(b.mid, WHITE, edge if k else line, y, y+(.85 if k else .25))
        if not k:
            f.box(WHITE, 10.6, 14.8, 5.6, 6.9, 0, .35, b.mid, True)
            f.baranda(FRAME, .2, 9.6, 6, 1.05, .6, 1.3, 1)
        elif k < 5 and k != 2:
            p, q = f.at(4, 0, .35)[:2], f.at(8.6, 0, .4)[:2]
            for _ in range(16):
                s = scene.rng.random()
                hoja(b.near, (p[0]+(q[0]-p[0])*s, p[1]+(q[1]-p[1])*s, y+.85+scene.rng.uniform(0, .3)), scene.rng.uniform(.4, .8))
    # Blind stair block with a notched top, roof canopy and antennas.
    s0 = b.floor+5.95
    macizo(b.core, WHITE, f.plan((10.6, .1), (14.85, .1), (14.85, -4.4), (10.6, -4.4)), s0, b.floor+23.6)
    macizo(b.mid, WHITE, f.plan((12.6, .1), (14.85, .1), (14.85, -4.4), (12.6, -4.4)), b.floor+23.6, b.floor+25)
    f.fondo(('Glass', '3a4a50'), 11.3, 11.9, 7.4, 22.4, .115)
    roof = b.floor+24.6
    macizo(b.mid, ('Concrete', 'd5d3cb'), [sw.at(1, 0, .4)[:2], f.at(0, 0, .6)[:2], f.at(8.5, 0, .2)[:2], f.at(8.5, 0, -5.5)[:2], sw.at(1, 0, -5)[:2]], roof, roof+.18)
    for u, d in ((1.5, -.6), (7.8, -.6), (1.5, -4.8), (7.8, -4.8)):
        f.columna(FRAME, u, 22.5, 24.6, d, .07, 5)
    for u in (4.5, 5.4, 6.2):
        f.columna(FRAME, u, 24.7, 27.2, -2.5, .09, 5, b.near)
    b.front(6).muro(WHITE, b.base, 6.0)
    b.finish(0, units=0)


def cornisas(ref='w383884521'):
    """Tan corner block: cornices step out over a raised terrace bar."""
    tan, edge, brown = ('Concrete', 'd9c08c'), ('Concrete', 'b08f58'), ('Concrete', '5a4130')
    b = casa(ref, 'Cornisas', [3.5, 3.3]+[2.95]*6, tan)
    f, e, w = b.front(4), b.front(0), b.front(3)
    f.muro(tan, b.base, 6.8, [(9.6, 13.2, 4.0, 6.0)], [(.3, 8.9, 2.0, 5.6, 2.6, SHADOW), (9.5, 13.75, b.base, 3.6, 1.1, tan)])
    f.vanos([(9.6, 13.2, 4.0, 6.0)], cols=3, glass=NIGHT)
    with f.on(b.mid):
        f.quad(tan, 9.5, 13.75, b.base, 1.2, -1.1)
        f.window(9.5, 13.75, 1.2, 3.6, -1.0, .1, NIGHT, ('Metal', '4b4d4c'), 7, 5, .04)
    f.box(('Concrete', '9b8553'), .1, 9.1, b.base, 1.9, .01, .12, b.mid)
    f.box(WHITE, .1, 9.1, 1.9, 3.0, -.02, .16, b.mid, True)
    for i in range(44):
        f.quad(('Concrete', 'b9b6ab'), .3+i*.145, .36+i*.145, 2.1+(i % 3)*.25, 2.3+(i % 3)*.25, .173, b.near)
    f.rotulo(('Concrete', '262626'), 6.8, 9.0, 1.95, 3.0, .17, .05)
    f.fondo(('Concrete', '6b5a45'), .3, 8.9, 2, 5.6, -2.6)
    for u in (.9, 2.6):
        f.persiana(u, u+1.3, 2.05, 4.3, -2.5, .05, ('Metal', '5a4a3c'), .2)
    f.tienda(4.4, 8.6, 2.05, 4.9, -2.58, bays=3)
    f.postes(DARK, (.5, 3.2, 6, 8.6), 3, 5.6, -.05, .12)
    for k in range(5):
        a, c = pi/2*k/5, pi/2*(k+1)/5
        f.wedge(brown, .05, 9.1, 5.75+.45*cos(a), 5.75+.45*cos(c), .95*sin(a), .95*sin(c), .05)
    f.rotulo(('Concrete', 'dfae3a'), .2, 4.6, 5.95, 6.75, .02, .12)
    f.rotulo(WHITE, 4.65, 9.0, 5.95, 6.75, .02, .12)
    f.tejas(TILE, 9.4, 13.9, 6.95, 6.65, .02, .55)
    f.box(('Concrete', 'a58e5c'), 9.2, 14.0, b.base, .75, -.18, .03, b.mid, True)
    f.box(('Concrete', '4d3c2a'), 9.5, 13.75, .3, .62, -1.08, -.18, b.mid)
    matas(f, 9.7, 13.6, .8, -.95, -.15, 34)
    # Upper floors: front bays project beyond the base.
    for k, (y, _) in enumerate(b.floors()[2:]):
        wins = [(1, 3, y+.9, y+2.2), (3.7, 4.3, y+1.3, y+2), (5.2, 7.4, y+.9, y+2.2), (9.2, 11.1, y+.8, y+2.3)]
        out = .75
        f.box(tan, .2, 8.4, y-.05, y+2.95, 0, out, b.core)
        for h in wins[:3]:
            f.vanos([h], out+.03, .02, cols=2, glass=NIGHT, frame=('Metal', '6f675a'))
        f.box(edge, .05, 8.6, y-.2, y+.06, 0, out+.35, b.mid, True)
        f.box(edge, .05, 8.6, y+2.25, y+2.42, out, out+.28, b.mid)
        f.balcon(8.6, 13.8, y, .95, edge, BLUE if k % 2 else ('Glass', '6b8088'), .95, True)
        f.muro(tan, y-.15 if k else 6.8, y+2.95, [], [(9.2, 13.2, y+.1, y+2.4, .5)], 8.4)
        f.tienda(9.2, 13.2, y+.1, y+2.4, -.5, bays=3, glass=NIGHT, plinth=tan)
    f.cooler(3.2, 9.9, .76)
    f.cooler(7.5, 15.7, .76)
    lado(b, e, 6, slab=edge, coolers=2, glass=NIGHT, desde=2)
    lado(b, w, 4, slab=edge, glass=NIGHT, desde=2)
    for k, (y, _) in enumerate(b.floors()[2:]):
        w.balcon(.3, 6.6, y, .9, edge, ('Glass', '6b8088'), .95, True)
    w.vanos([(.5, 3.6, 4.0, 6.0), (.5, 2.9, 1.3, 3.5), (5.5, 7.5, 4.3, 5.8), (9.5, 11.5, 4.3, 5.8)], .03, .015, cols=3, glass=NIGHT, frame=('Metal', '4b4d4c'))
    w.box(('Concrete', 'a58e5c'), 1.4, 7.5, b.base, .75, 1.0, 1.2, b.mid, True)
    w.box(('Concrete', '4d3c2a'), 1.4, 7.4, .3, .62, .02, 1, b.mid)
    matas(w, 1.6, 7.2, .8, .3, .95, 30)
    w.tejas(TILE, 0, 4.2, 6.95, 6.65, .02, .55)
    lado(b, 2, 4, slab=edge, glass=NIGHT, desde=2)
    b.finish(.9, edge, units=3)
    b.slab(edge, b.height-.03, .5, .2)


def cristal(ref='w315407474'):
    """Ten-storey teal curtain wall over an open terrace and a red awning."""
    red, band, glass = ('Concrete', 'c8322a'), ('Concrete', '8b8b8a'), ('Glass', '3f9587')
    b = casa(ref, 'Torre de cristal verde', [4.1, 3.7], ('Concrete', 'c9c8c2'), lift=.3)
    f, s, e, w = b.front(2), b.front(1), b.front(0), b.front(3)
    W, S = f.width, s.width
    f.muro(WHITE, b.base, 7.8, [], [(.3, W-.15, 0, 3.15, .9, SHADOW), (.1, W-.1, 4.4, 7.1, 2.8, SHADOW)])
    s.muro(GREY, b.base, 7.8, [], [(.5, 9.5, 0, 3.15, 1.6, SHADOW), (10, 18, 0, 3.15, 2.2, DARK), (.1, 24, 4.4, 7.1, 2.8, SHADOW)])
    s.vanos([(19.5, 22, 1, 2.6), (24, 26.5, 1, 2.6)], .02, 0, glass=NIGHT, cols=2)
    f.fondo(('Glass', '2a3034'), .1, W-.1, 4.4, 7.1, -2.8)
    s.fondo(('Glass', '2a3034'), .1, 24, 4.4, 7.1, -2.8)
    for front, us in ((f, (2.5, 6.6, 10.7, 14.6)), (s, (4, 8.5, 13, 17.5, 22))):
        for u in us:
            front.columna(('Concrete', '9d9c98'), u, 4.4, 7.1, -1.5, .28)
    # Red-trimmed diner.
    f.fondo(DARK, .3, W-.15, 0, 3.15, -.9)
    for i in range(7):
        u = .35+i*(W-.9)/6
        f.box(FRAME, u, u+.22, 0, 3.15, -.3, -.05, b.mid, True)
        if i < 6 and i != 3:
            g = u+(W-.9)/6
            f.box(FRAME, u+.22, g, .95, 1.1, -.25, -.1, b.mid)
            f.box(FRAME, u+.22, g, 0, .12, -.25, -.1, b.near)
            f.quad(('Glass', '6b3b33' if i % 2 else '40484b'), u+.22, g, .12, .95, -.16, b.mid)
            f.quad(NIGHT, u+.22, g, 1.1, 3.15, -.22, b.mid)
    f.toldo(red, .2, W+.25, 4.25, 3.55, .95, .45)
    f.box(('Concrete', '3a3a3a'), .3, W, 3.1, 3.3, .02, .12, b.near)
    s.box(red, -.2, .5, 3.15, 4.25, .02, .9, b.mid, True)
    # Grey set-back glazing and a timber bar counter on the cross street.
    s.tienda(.5, 9.5, 0, 3.15, -1.6, bays=5, frame=('Metal', 'b9bcbb'), glass=('Glass', '39464a'))
    s.tienda(10, 18, 0, 3.15, -2.2, bays=3, glass=NIGHT)
    s.box(band, .5, 27.5, 3.2, 4.45, .02, .5, b.mid, True)
    f.box(band, .1, W, 4.2, 4.5, .02, .35, b.mid)
    s.box(('Concrete', '9b9a95'), .4, 18, b.base, -.02, 0, 1.5, b.mid)
    s.box(('Concrete', '8b8a85'), .4, 18, b.base, -.2, 1.5, 1.85, b.mid)
    bar = ('Concrete', 'b97a35')
    for u0, u1 in ((.8, 6), (7.2, 9.2)):
        s.box(bar, u0, u1, 1.02, 1.1, .7, 1.15, b.mid, True)
        n = round((u1-u0)/1.3)
        s.postes(bar, [u0+.08+(u1-u0-.16)*i/n for i in range(n+1)], 0, 1.02, .93, .1)
        for i in range(n):
            u = u0+(i+.5)*(u1-u0)/n
            s.box(('Concrete', 'c07a2c'), u-.17, u+.17, .68, .73, .2, .54, b.near)
            s.postes(bar, (u-.13, u+.13), 0, .68, .37, .05)
    for front, u1 in ((f, W-.05), (s, 24)):
        front.baranda(FRAME, .05, u1, 4.45, 1.1, .3, 1.45, 2)
        # Dark slatted brise-soleil under the tower.
        front.box(('Concrete', '3b3c3e'), 0, u1, 7.2, 7.45, .02, 1.25, b.mid, True)
        front.box(('Concrete', '55575a'), 0, u1, 7.45, 7.85, 1.05, 1.25, b.mid, True)
        for i in range(int(u1/.75)):
            front.box(STEEL, .2+i*.75, .32+i*.75, 7.05, 7.2, .1, 1.2, b.near)
    f.rotulo(('Concrete', 'e8e6df'), 9.2, 12.4, 4.6, 5.5, .33, .04)
    for i, x in ((e, 2), (w, 3)):
        lado(b, i, x, desde=1, glass=NIGHT)
    b.finish(0, units=0)
    hull = list(b.shape.buffer(-.9, join_style='mitre').exterior.coords)[:-1]
    t = Cuerpo(b, 'Torre de cristal', hull, 7.8, [3.5]*8, glass, soffit=('Concrete', 'bdbcb6'))
    H = t.height
    seen = {id(cara(t, q.n)): q for q in (f, s, e)}
    for i, g in enumerate(t.edges):
        t.done.add(i)
        if id(g) in seen or g.width > 7 and (g.n[1] > 0 or g.n[0] > .8):
            g.quad(glass, 0, g.width, 0, H)
            n = max(1, round(g.width/2.6))
            for k in range(8):
                y = k*3.5
                g.quad(('Glass', '2f7568'), 0, g.width, y+.05, y+.75, .012, t.mid)
                for j in range(n):
                    if scene.rng.random() < .34:
                        tone = scene.rng.choice(('5fb39f', '34806f', '6f8f45', '2b6a60'))
                        g.quad(('Glass', tone), j*g.width/n+.05, (j+1)*g.width/n-.05, y+.8, y+3.45, .016, t.near)
                g.box(FRAME, 0, g.width, y-.05, y+.05, 0, .06, t.mid)
            for j in range(n+1):
                u = min(g.width-.07, j*g.width/n)
                g.box(FRAME, u, u+.07, 0, H, 0, .07, t.near)
        else:
            m = int(g.width//4)
            wins = [(u*g.width/m+1, u*g.width/m+2.4, k*3.5+1, k*3.5+2.3) for u in range(m) for k in range(8)] if m and g.width > 9 else []
            g.muro(WHITE, 0, H, g.vanos(wins, glass=BLUE))
    t.finish(0, units=3)
    t.slab(('Concrete', 'd2d2cd'), H+.9, .35, 1.0)


def chalet(ref='w383860909'):
    """Low restaurant under a wide gabled roof, with a rubble base."""
    stone, brick, roof, dark = ('Concrete', 'cfc0a0'), ('Concrete', '9a5b42'), ('Metal', '6f7376'), ('Concrete', '4a3022')
    b = casa(ref, 'Chalet', [3.3, 1.4], WHITE)
    f = b.front(0)
    W, D = f.width, b.edges[1].width
    f.muro(WHITE, b.base, 4.7, [], [(13.1, 15.6, 0, 2.8, 1.3, DARK)])
    f.fondo(('Concrete', '3a241a'), 13.1, 15.6, 0, 2.8, -1.3)
    f.box(('Metal', 'b08a4a'), 14.3, 14.4, .9, 1.4, -1.29, -1.24, b.near)
    piedra(f, .05, 11.3, b.base, 1.5, 0, .22, stone, 90, .55, (.84, .92, 1.07, 1.12))
    piedra(f, 11.3, 12.8, b.base, 1.7, 0, .5, stone, 16, .5, (.84, .92, 1.07, 1.12))
    piedra(f, 15.75, 16.35, b.base, 1.5, 0, .22, stone, 5, .4, (.84, .92, 1.07, 1.12))
    f.box(brick, 11.45, 12.65, 1.7, 5.2, 0, .4, b.mid)
    for j in range(16):
        f.quad(('Concrete', '86492f'), 11.45, 12.65, 1.82+j*.2, 1.85+j*.2, .413, b.near)
    f.rotulo(('Concrete', 'efeee9'), 3.6, 9.8, 2.0, 3.9, .03, .06, ('Concrete', 'dad8d1'))
    # Gable wall, timber balcony and flared roof plates.
    mid, eave, ridge = W/2, 4.4, 9.0
    f.shape(WHITE, [(W, 4.7), (0, 4.7), (mid, ridge-.25)], 0)
    f.shape(('Concrete', '3d2a1e'), [(mid+2, 4.9), (mid-2, 4.9), (mid-2, 6.3), (mid, 7.6), (mid+2, 6.3)], .02, b.mid)
    f.vanos([(mid-1.8, mid-.1, 5, 6.3), (mid+.1, mid+1.8, 5, 6.3)], .05, .01, cols=2, rows=2, glass=NIGHT, frame=('Metal', '6b4326'))
    f.balcon(mid-2.6, mid+2.6, 4.8, .9, dark, dark, .95, step=.16)
    chain = [(-1.0, eave-.15), (1.6, 5.55), (mid, ridge), (W-1.6, 5.55), (W+1.0, eave-.15)]
    for (u0, y0), (u1, y1) in zip(chain, chain[1:]):
        ring = [f.at(u1, y1, 1.5), f.at(u0, y0, 1.5), f.at(u0, y0, -D-.4), f.at(u1, y1, -D-.4)]
        b.core.solid(roof, [(x, z, h-.14) for x, z, h in ring], ring)
        n = max(1, round(dist((u0, y0), (u1, y1))/1.1))
        for i in range(n):
            u, y = u0+(u1-u0)*i/n, y0+(y1-y0)*i/n
            b.near.tube(('Metal', '575b5e'), [f.at(u, y+.03, 1.5), f.at(u, y+.03, -D-.4)], .03, 3)
        f.near.tube(dark, [f.at(u0, y0-.2, 1.42), f.at(u1, y1-.2, 1.42)], .1, 4)
    for i in range(9):
        u = .2+i*(W-.4)/8
        y = 5.55+(ridge-5.55)*(1-abs(u-mid)/(mid-1.6)) if abs(u-mid) < mid-1.6 else 4.55
        f.box(dark, u-.06, u+.06, y-.42, y-.24, .02, 1.45, b.near)
    for i, k in ((1, 5), (3, 5)):
        lado(b, i, k, desde=0, glass=NIGHT, h=1.1, sill=1.2)
    f.shape(WHITE, [(W, 4.7), (0, 4.7), (mid, ridge-.25)], -D+.1)
    f.seto(.6, 5.2, -.1, .95, .8, .9)
    f.seto(6, 10.8, -.1, .8, .6, .6)
    b.finish(0, units=0)


def torre_balcones(ref='w383857335'):
    """Twenty-two storeys: white parking bands on columns, pub front, coral stripe."""
    coral, green = ('Concrete', 'd4603a'), ('Concrete', '2f5c41')
    b = casa(ref, 'Torre de bandas', [6.6]+[3.15]*4+[1.2], WHITE, lift=-.1)
    f, e, w = b.front(0), b.front(1), b.front(4)
    W = f.width
    # Double-height colonnade with the pub, a garage lane and one shop.
    f.muro(WHITE, b.base, 6.6, [], [(.6, W-.35, 0, 6.3, 2.0, WHITE)])
    f.fondo(('Concrete', 'd8d5cb'), .6, W-.35, 0, 6.3, -2.0)
    f.fondo(DARK, .7, 2.7, 0, 3.2, -1.97)
    f.fondo(('Concrete', '4a3426'), 3.15, 4.05, 0, 2.3, -1.96)
    f.shape(('Concrete', '4a3426'), [(3.15+.9*(1+cos(pi*i/8))/2, 2.3+.45*sin(pi*i/8)) for i in range(8, -1, -1)][::-1], -1.96, b.mid)
    f.tienda(4.4, 6.7, 0, 2.9, -1.97, bays=2, frame=BLACK)
    f.tienda(7.8, W-.5, 0, 3.0, -1.97, bays=7, frame=('Metal', '4d3423'), plinth=('Concrete', '3b4a3a'), glass=NIGHT)
    f.vanos([(.8, 2.6, 3.5, 5.3), (4.4, 6.7, 3.6, 5.3), (7.9, 12.7, 4.5, 5.9), (13.1, W-.5, 4.5, 5.9)], -1.98, -.02, cols=3, glass=('Glass', '3a4c50'))
    for u in (2.95, 6.95, 10.95, 14.95):
        f.columna(WHITE, u, b.base, 6.3, -.45, .27, 12)
    for u0, u1, tint in ((7.5, 8.2, green), (8.2, 8.9, WHITE), (8.9, 9.6, ('Concrete', 'd9772e')), (9.6, 13.2, green), (13.2, 13.9, ('Concrete', '3a8a52')),
                         (13.9, 14.6, WHITE), (14.6, 15.3, ('Concrete', 'd9772e')), (15.3, 18.1, green)):
        f.toldo(tint, u0, u1, 4.15, 3.45, 2.6, .35, -1.9)
    f.postes(WOOD, (7.7, 10.2, 12.8, 15.4, 17.9), b.base, 3.3, .62, .12)
    f.box(('Concrete', '2b2b2d'), 15.9, 17.6, 0, 2.3, -.1, .6, b.mid)
    for u in (8, 10.6, 13.2):
        f.box(('Concrete', '3c5a3e'), u, u+2, -.3, .45, .25, .62, b.mid)
        matas(f, u+.1, u+1.9, .5, .25, .6, 10, (.35, .6), .2)
    # Timber balustrade around the shaded tables.
    timber = ('Concrete', 'a5652f')
    f.box(timber, 7.7, 15.7, .86, .97, .66, .76, b.mid, True)
    f.box(timber, 7.7, 15.7, .02, .12, .68, .74, b.near, True)
    for i in range(33):
        f.box(timber, 7.7+i*.2475, 7.78+i*.2475, .12, .86, .685, .735, b.near)
    for u in (8.6, 11.3, 14):
        f.box(WOOD, u, u+.9, .72, .78, -1.3, -.6, b.near)
        f.postes(BLACK, (u+.45,), 0, .72, -.95, .07)
    f.box(('Concrete', '2c4d45'), 4.7, 6.5, 0, 1.6, .3, 1.1, b.mid, True)
    f.quad(('Concrete', 'b5563a'), 5.0, 5.9, .3, 1.2, 1.113, b.near)
    # Parking decks: solid bands, dark voids, round columns behind.
    deck, rise = 6.6, 3.15
    for front in (f, e, w):
        L = front.width
        for k in range(4):
            y = deck+rise*k
            if front is f:
                front.muro(WHITE, y, y+rise, [], [(.35, L-.35, y+(.35 if k else 0), y+rise-.05, 1.3, ('Concrete', '8d8b85'))])
                front.fondo(('Concrete', '35373a'), .35, L-.35, y, y+rise, -1.3)
                front.box(WHITE, 0, L, y+2.5, y+4.4, 0, .35, b.core, True)
                for u in (1.2, 5.9, 9.9, 14, 17.6):
                    front.columna(('Concrete', 'bdbab0'), u, y, y+rise, -.7, .24, 8)
            else:
                front.quad(WHITE, 0, L, y, y+rise)
                for j in range(9):
                    for s in (.9, 1.9):
                        front.quad(NIGHT, j*L/9+.6, (j+1)*L/9-.6, y+s, y+s+.38, .012, b.mid)
        front.quad(WHITE, 0, L, deck+rise*4, b.height)
    f.box(WHITE, 0, W, deck-.3, deck, 0, .35, b.mid, True)
    f.baranda(STEEL, .1, W-.1, deck, 1.05, .3, .22)
    f.box(coral, 2.4, 5.5, deck, 11.6, .05, .5, b.core, True)
    f.box(coral, 10.3, 13.6, 15.4, 20.5, .05, .5, b.core, True)
    for k in (1, 2):
        for i in range(7):
            f.box(FRAME, .6, 2.3, deck+rise*k+1.25+i*.19, deck+rise*k+1.35+i*.19, -.1, .2, b.near)
    f.columna(STEEL, .35, b.base, 20.4, .2, .06, 5, b.near)
    b.finish(1.0, units=0)
    # Tower floors.
    H, n = 2.78, 16
    t = Cuerpo(b, 'Torre de bandas alta', f.plan((1.1, -2.6), (W-1.1, -2.6), (W-1.1, -37), (1.1, -37)), b.height, [H]*n, CREAM)
    v, l, r, back = caras(t, f)
    L = v.width
    glass = ('Glass', '5b9a95')
    v.quad(CREAM, 0, L, 0, n*H, -.16)
    for k in range(n):
        y = k*H
        with v.on(t.core):
            v.quad(glass, .5, 10.1, y+.45, y+2.45, -.1)
            v.quad(glass, 12.2, L-.5, y+.45, y+2.45, -.1)
        for u0, u1, m in ((.3, 10.1, 5), (12.2, L-.3, 2)):
            v.box(WHITE if k % 2 else CREAM, u0, u1, y-.18, y+.5, -.1, .95, t.mid, True)
            v.quad(WHITE, u0, u1, y+2.45, y+H-.18, .0, t.mid)
            for j in range(m+1):
                u = u0+(u1-u0-.08)*j/m
                v.quad(FRAME, u, u+.08, y+.5, y+2.45, -.06, t.near)
        v.quad(NIGHT, 10.5, 11.1, y+.7, y+2.1, .52, t.near)
    v.box(coral, 10.1, 12.2, 0, n*H+1.6, -.1, .5, t.core, True)
    for g, flip in ((r, 0), (l, 1)):
        D = g.width
        def at(u0, u1):
            return (D-u1, D-u0) if flip else (u0, u1)
        wins, strip = [], []
        for k in range(n):
            y = k*H
            for a, c, lo, hi in ((.8, 4.2, 1.2, 2.3), (7.2, 7.9, 1.2, 1.9), (11.2, 12.6, .8, 2.2), (13.2, 14.6, .8, 2.2),
                                 (18.6, 19.9, .9, 2.1), (25.2, 26.6, .8, 2.2), (27.2, 28.6, .8, 2.2), (31.4, 32.6, .9, 2.1)):
                wins.append((*at(a, c), y+lo, y+hi))
            for a, c in ((10.8, 15), (24.8, 29)):
                strip.append((*at(a, c), y+.55))
        g.quad(CREAM, 0, D, 0, n*H)
        for h in wins:
            g.quad(NIGHT if h[1]-h[0] > 3 else BLUE, *h, .012, t.mid)
            g.box(('Concrete', 'd6cbb0'), h[0]-.04, h[1]+.04, h[2]-.1, h[2], 0, .07, t.near)
        for u0, u1, y in strip:
            g.box(WHITE, u0, u1, y, y+.16, 0, .35, t.near)
        g.box(('Concrete', '9b8f83'), *at(6.2, 9), 0, n*H+.9, 0, .06, t.mid)
        g.box(WHITE, *at(15.6, 23.8), 0, n*H+.9, 0, .05, t.mid)
        for k in range(n):
            g.quad(NIGHT, *at(7.2, 7.9), k*H+1.2, k*H+1.9, .075, t.mid)
            g.quad(BLUE, *at(18.6, 19.9), k*H+.9, k*H+2.1, .065, t.mid)
    back.quad(CREAM, 0, back.width, 0, n*H)
    for k in range(n):
        for u in (1.2, 5.2, 9.6, 13.6):
            back.quad(BLUE, u, u+1.9, k*H+.9, k*H+2.2, .012, t.mid)
    back.box(WHITE, 7.6, 9.1, 0, n*H+.9, 0, .12, t.mid)
    t.finish(1.0, WHITE, units=3)
    c = t.shape.centroid
    t.core.bar(WHITE, (c.x, c.y), v.a, 7, 9, t.floor+n*H, t.floor+n*H+4.2)


def casa_parque(ref='w1136063116'):
    """One-storey park building with a thin sloping roof behind a planter."""
    wall, roof = ('Concrete', 'dcdcd8'), ('Concrete', '4b4b4d')
    b = casa(ref, 'Casa del parque', [3.1], wall, lift=.1)
    f, e = b.front(8), b.front(7)
    wins = [(4.9, 6.2, .95, 2.15)]
    f.muro(wall, b.base, 3.1, f.vanos(wins, cols=2, glass=NIGHT), [(.35, 1.45, 0, 2.3, .25, ('Concrete', '5f6f7c'))])
    f.fondo(('Concrete', '4d6273'), .35, 1.45, 0, 2.3, -.25)
    f.box(WHITE, 6.6, 8.9, b.base, 3.1, .012, .04, b.mid)
    e.muro(wall, b.base, 3.1, e.vanos([(1.4, 3.2, 1, 2.1)], cols=3, glass=NIGHT))
    lado(b, 5, 2, desde=0, glass=NIGHT)
    b.finish(0, units=0)
    b.slab(roof, 3.35, .85, .24)
    f.prisma(roof, [(1.5, 3.95), (1.5, 4.12), (-4.2, 3.5), (-4.2, 3.34), (0, 3.34)], -.6, 5.4, b.core)
    f.postes(WHITE, (-.35, 5.1), b.base, 3.95, 1.25, .16, b.mid)
    f.wedge(('Concrete', '8f8e8a'), -.5, 5.3, 3.9, 3.9, .1, 1.4, .03)
    # Retaining planter and the blue collection kiosk beside it.
    f.box(('Concrete', '9f9c94'), 3.4, 9.1, -.6, .95, 1.5, 1.75, b.mid, True)
    f.box(('Concrete', '9f9c94'), 8.9, 9.1, -.6, .95, .3, 1.5, b.mid, True)
    f.box(('Concrete', '4d3c2a'), 3.4, 8.9, -.3, .8, .35, 1.5, b.mid)
    matas(f, 3.6, 8.8, .9, .45, 1.45, 44, (.45, .85), .45, ('5a3346', '6b3d4e', '4a6b35', '7a8c45'))
    blue = ('Concrete', '2f7fb8')
    for i, tint in enumerate(('4f9a55', '3f78ad', '8f9a3a', 'c98a34')):
        f.box(('Concrete', tint), .1+i*.72, .76+i*.72, -.15, 1.45, .95, 1.6, b.mid, True)
        f.quad(BLACK, .28+i*.72, .58+i*.72, 1.02, 1.2, 1.613, b.near)
    f.postes(FRAME, (.05, 3.0), -.15, 2.25, 1.7, .07)
    f.wedge(blue, -.1, 3.15, 2.5, 2.2, .7, 1.95, .1)


def bandas_rojas(ref='w1315836341'):
    """Seven storeys: cream window bays, salmon-red balcony bands between them."""
    cream, red, black = ('Concrete', 'e9dfc8'), ('Concrete', 'c8705c'), ('Concrete', '2a2829')
    b = casa(ref, 'Bandas rojas', [4.3]+[2.7]*6, cream, lift=-.1)
    f, e, w = b.front(2), b.front(3), b.front(1)
    W = f.width
    f.muro(('Concrete', '77706a'), b.base, 4.3, [], [(.3, 4.6, 0, 3.0, .9, DARK), (5.0, 8.4, 0, 3.0, .6, DARK), (8.9, 12.6, 0, 3.1, 3, SHADOW), (13.1, W-.2, 0, 3.2, .5, black)])
    f.tienda(.3, 4.6, 0, 3.0, -.9, bays=4, frame=BLACK, glass=NIGHT)
    f.cortina(5.0, 8.4, 0, 3.0, -.6, ('Metal', '6d6f70'))
    f.fondo(('Concrete', '1f1f20'), 8.9, 12.6, 0, 3.1, -3)
    f.tienda(13.1, W-.2, 0, 3.2, -.5, bays=3, frame=BLACK, glass=NIGHT)
    f.box(black, -.05, 8.5, 3.05, 4.05, .02, 1.5, b.mid, True)
    f.box(black, 12.8, W+.1, 3.2, 3.85, .02, 1.3, b.mid, True)
    f.box(black, 13.1, W-.1, b.base, .95, .9, 1.2, b.mid, True)
    f.rotulo(('Concrete', '4a4a4a'), 13.3, 15.0, -.1, .8, 1.2, .03)
    f.rotulo(('Concrete', 'ccccc8'), 9, 12.5, 3.3, 3.95, .02, .08)
    f.box(red, 0, W, 4.15, 4.35, 0, .5, b.mid)
    for k in range(6):
        y = 4.3+2.7*k
        bay = [(.5, 2.7, y+.85, y+2.1), (13.6, 16.3, y+.85, y+2.1)]
        f.muro(cream, y, y+2.7, f.vanos(bay, cols=3, glass=BLUE), [(3.2, 12.9, y+.12, y+2.5, 1.5, ('Concrete', 'c9a08c'))])
        f.fondo(('Concrete', 'c8917b'), 3.2, 12.9, y+.12, y+2.5, -1.5)
        with f.on(b.mid):
            f.window(3.7, 7.4, y+.15, y+2.25, -1.46, .02, NIGHT, STEEL, 3)
            f.window(8.9, 12.3, y+.15, y+2.25, -1.46, .02, NIGHT, STEEL, 3)
        f.box(red, 3.05, 13.05, y-.16, y+.12, 0, .55, b.core, True)
        f.box(red, 3.05, 9.8, y+.12, y+.98, .43, .55, b.mid, True)
        f.box(red, 3.05, 3.17, y+.12, y+.98, 0, .43, b.mid, True)
        f.baranda(BLACK, 9.8, 13.0, y+.12, .88, .52, .16)
        f.box(('Concrete', 'd9cdb2'), 7.9, 8.4, y+.12, y+2.6, -1.5, -.05, b.near)
        f.box(red, 0, 3.05, y-.1, y+.08, 0, .12, b.mid)
        f.box(red, 13.05, W, y-.1, y+.08, 0, .12, b.mid)
        if k in (1, 4):
            f.cooler(11.2, y+.2, -1.2)
        if k in (0, 2, 3):
            f.cooler(1.9, y+.15, .05)
    for g in (e, w):
        L = g.width
        m = 5
        wins = [(j*L/m+.35, (j+1)*L/m-.35, 4.3+2.7*k+.9, 4.3+2.7*k+2.15) for k in range(6) for j in range(m)]
        g.muro(cream, b.base, b.height, g.vanos(wins, cols=4, glass=TEAL))
        for k in range(6):
            g.box(red, 0, L, 4.2+2.7*k, 4.4+2.7*k, 0, .1, b.mid)
        for k in range(0, 6, 2):
            g.cooler(6+k, 4.5+2.7*k, .02)
    b.finish(0, units=3)
    b.slab(('Concrete', '3a3637'), b.height+.3, .5, .3)


def mostaza(ref='w907789642'):
    """Seven mustard storeys with two balcony wings and a recessed centre."""
    ocre, brown = ('Concrete', 'dcb75c'), ('Concrete', '6d4a3a')
    b = casa(ref, 'Mostaza', [3.7]+[2.9]*6, ocre, lift=.15)
    west, wing, mid, e1, e2, side = (b.front(i) for i in (0, 26, 24, 22, 21, 20))
    H = b.height
    # West part and wing share one plane.
    west.muro(ocre, b.base, 3.7, [], [(.5, 11.6, 0, 2.8, .9, DARK)])
    west.tienda(.5, 11.6, 0, 2.8, -.9, bays=7, frame=('Metal', '5b4a3c'), glass=NIGHT)
    west.toldo(('Concrete', 'dad7ca'), .2, 6.2, 3.3, 2.75, 1.7, .3)
    west.wedge(('Concrete', '6a4b3a'), 6.2, 11.9, 3.35, 2.95, 0, 2.0, .14)
    west.postes(BLACK, (.4, 3.2, 6.1), b.base, 2.75, 1.6, .07)
    wing.muro(ocre, b.base, 3.7, [], [(.2, 10.3, 0, 3.1, 1.2, DARK)])
    wing.fondo(('Concrete', '26221f'), .2, 10.3, 0, 3.1, -1.2)
    wing.wedge(('Metal', '2f6446'), -.1, 10.5, 3.55, 2.95, 0, 2.1, .1)
    wing.box(('Metal', '28573c'), -.1, 10.5, 2.68, 2.95, 2.04, 2.1, b.mid, True)
    for u in (-.1, 10.44):
        wing.box(('Metal', '28573c'), u, u+.06, 2.72, 2.95, 0, 2.1, b.near, True)
    for i in range(27):
        wing.near.tube(('Metal', '35694b'), [wing.at(.1+i*.4, 3.57, .02), wing.at(.1+i*.4, 2.97, 2.1)], .035, 3)
    wing.postes(('Metal', '3f7a58'), (.1, 3.5, 7, 10.3), b.base, 2.95, 1.95, .08)
    green = ('Metal', '2e7d5e')
    wing.baranda(green, .1, 10.3, -.05, 1.0, 1.95, .16)
    for u in (2.2, 3, 3.8, 4.6):
        wing.columna(green, u, -.05, .85, 1.5, .29, 10, b.near)
    for k in range(1, 7):
        y = 3.7+2.9*(k-1)
        wins = [(1.2, 3.4, y+.9, y+2.2), (5, 7.2, y+.9, y+2.2), (8.8, 11, y+.9, y+2.2)]
        west.muro(ocre, y, y+2.9, west.vanos(wins, cols=3, glass=NIGHT, frame=STEEL))
        west.box(brown, 0, 11.9, y-.12, y+.12, 0, .1, b.mid)
        wing.muro(ocre, y, y+2.9, [], [(.4, 10.2, y+.05, y+2.6, .9, ocre)])
        wing.fondo(('Concrete', 'b98a38'), .4, 10.2, y+.05, y+2.6, -.9)
        with wing.on(b.mid):
            wing.window(1.2, 4.2, y+.1, y+2.3, -.86, .02, NIGHT, BLACK, 3)
            wing.window(6.2, 9.2, y+.1, y+2.3, -.86, .02, NIGHT, BLACK, 3)
        for g, L in ((wing, 10.6),):
            g.box(ocre, 0, L, y-.28, y-.06, 0, 1.15, b.mid, True)
            g.box(brown, 0, L, y-.06, y+.1, 0, 1.2, b.mid, True)
            g.baranda(BLACK, .05, L-.05, y+.1, .9, 1.15, .18)
            for u in (.03, L-.03):
                g.rieles(BLACK, u, y+.1, .9, 0, 1.15)
        if k % 2:
            matas(wing, 1, 9.5, y+.9, .9, 1.15, 12, (.4, .7), .25)
        # Recessed centre.
        m = [(.5, 2.9, y+.75, y+2.3), (3.7, 5.3, y+.55, y+2.3)]
        mid.muro(ocre, y, y+2.9, mid.vanos(m, cols=3, glass=NIGHT, frame=STEEL))
        mid.box(brown, 0, 6.1, y-.12, y+.1, 0, .35, b.mid)
        if k in (2, 3, 5):
            mid.cooler(2.9, y+.3, .02)
            mid.cooler(2.9, y+.95, .02)
    mid.muro(ocre, b.base, 3.7, [], [(.5, 5.6, 0, 3.0, 1.5, DARK)])
    mid.fondo(('Concrete', '2a2522'), .5, 5.6, 0, 3.0, -1.5)
    mid.rotulo(WHITE, 1.3, 3.5, 3.15, 4.15, .1, .05)
    # East wing: ribbon window over the cafe, corner balconies above.
    E = e1.width+e2.width
    for g, u0 in ((e1, 0), (e2, e1.width)):
        L = g.width
        g.muro(ocre, b.base, 3.7, [], [(.25, L-.2, 0, 2.75, 1.1, DARK)])
        g.tienda(.25, L-.2, 0, 2.75, -1.1, bays=4, frame=('Metal', 'c9c6bd'), plinth=('Concrete', 'a8352c'), glass=NIGHT)
        g.muro(ocre, 3.7, 6.6, g.vanos([(.3, L/2-.1, 4.5, 6.1), (L/2+.1, L-.3, 4.5, 6.1)], cols=3, glass=('Glass', '30424a'), frame=FRAME))
        for k in range(2, 7):
            y = 3.7+2.9*(k-1)
            wins = [(.6, 2.2, y+.5, y+2.3), (3.3, 5.6, y+.9, y+2.3)] if g is e1 else [(1.2, 3.8, y+.1, y+2.3)]
            g.muro(ocre, y, y+2.9, g.vanos(wins, cols=3, glass=NIGHT, frame=STEEL))
            g.box(brown, 0, L, y-.1, y+.1, 0, .12, b.mid)
    for g in (e1, e2):
        g.toldo(('Concrete', '39536e'), 0, g.width, 3.35, 2.8, 1.3, .35)
        g.rotulo(('Concrete', 'd9d6cd'), .1, g.width-.1, 3.42, 4.1, .03, .1)
        g.box(('Concrete', 'b23a30'), .1, g.width-.1, 3.42, 3.6, .13, .16, b.near)
    for k in range(2, 7):
        y = 3.7+2.9*(k-1)
        line = [e1.at(3.1, 0, 1.45), e2.at(e2.width+1.2, 0, 1.45), side.at(3.4, 0, 1.2), side.at(3.4, 0, 0), e2.at(e2.width, 0, 0), e1.at(3.1, 0, 0)]
        macizo(b.mid, ocre, [p[:2] for p in line], b.floor+y-.28, b.floor+y-.04)
        macizo(b.mid, brown, [p[:2] for p in line], b.floor+y-.04, b.floor+y+.1)
        pretil(b.mid, ocre, [e2.at(2.6, 0, 1.38)[:2], e2.at(e2.width+1.1, 0, 1.38)[:2], side.at(1.2, 0, 1.1)[:2]], b.floor+y+.1, b.floor+y+.8)
        e1.baranda(BLACK, 3.15, e1.width, y+.1, 1, 1.42, .18)
        e2.baranda(BLACK, 0, 2.6, y+.1, 1, 1.42, .18)
        e2.box(BLACK, 2.6, e2.width+1.1, y+1.05, y+1.1, 1.34, 1.38, b.near, True)
        side.baranda(BLACK, 1.2, 3.4, y+.1, 1, 1.15, .18)
        e1.rieles(BLACK, 3.15, y+.1, 1, 0, 1.4)
    lado(b, side, 3, slab=brown, glass=NIGHT, w=1.5)
    side.tienda(.4, 5.0, .1, 2.75, .02, bays=3, frame=('Metal', 'c9c6bd'), plinth=('Concrete', 'a8352c'), glass=NIGHT)
    side.rotulo(('Concrete', 'd9d6cd'), .1, 5.4, 3.42, 4.1, .07, .08)
    side.toldo(('Concrete', '39536e'), 0, 5.5, 3.35, 2.8, 1.1, .35)
    w = lado(b, 2, 4, slab=brown, glass=NIGHT, w=1.5, h=.55, sill=1.3, coolers=2)
    w.columna(('Concrete', '5b3a2c'), 5.6, b.base, H, .12, .09, 6)
    # Blank pole sign.
    for y, s, tint in ((6.3, .95, 'b02a2c'), (4.9, .48, 'c0392f')):
        c = wing.at(11.1, y, 1.55)
        a, n = wing.a, wing.n
        for d, r, col in ((-.11, 1, tint), (.11, 1, tint)):
            ring = [(c[0]+n[0]*s*cos(q)*.8+a[0]*d, c[1]+n[1]*s*cos(q)*.8+a[1]*d, c[2]+s*sin(q)) for q in [tau*i/16 for i in range(16)]]
            b.mid.face(('Concrete', tint), *(ring if d > 0 else ring[::-1]))
            ring = [(c[0]+n[0]*s*cos(q)*.66+a[0]*d*1.15, c[1]+n[1]*s*cos(q)*.66+a[1]*d*1.15, c[2]+s*.83*sin(q)) for q in [tau*i/16 for i in range(16)]]
            b.mid.face(('Concrete', 'e6e3da' if s > .5 else 'cf5046'), *(ring if d > 0 else ring[::-1]))
        rim = [(c[0]+n[0]*s*cos(q)*.8, c[1]+n[1]*s*cos(q)*.8, c[2]+s*sin(q)) for q in [tau*i/16 for i in range(16)]]
        for p, q in zip(rim, rim[1:]+rim[:1]):
            b.mid.face(('Concrete', shade(tint, .75)), *[(x+a[0]*d, z+a[1]*d, h) for (x, z, h), d in ((p, -.11), (q, -.11), (q, .11), (p, .11))])
    wing.columna(STEEL, 11.1, b.base, 5.5, 1.55, .07, 6)
    b.finish(.6, brown, units=3)
    b.slab(brown, H-.03, .5, .18)


def azul_blanco(ref='w383857326'):
    """Eight white storeys with blue window ledges and a stack of glass balconies."""
    blue, grey = ('Concrete', '3f6fc0'), ('Concrete', 'd3d3cf')
    b = casa(ref, 'Cornisas azules', [3.6]+[2.9]*7, WHITE)
    e, m, w = b.front(5), b.front(3), b.front(1)
    floors = b.floors()[1:]
    e.muro(WHITE, b.base, 3.6, [], [(.3, 6.2, 0, 3.0, 1.2, DARK)])
    e.tienda(.3, 6.2, 0, 3.0, -1.2, bays=4, glass=NIGHT, frame=STEEL)
    m.muro(WHITE, b.base, 3.6, [], [(.3, 5.6, 0, 3.0, .8, SHADOW)])
    m.tienda(.3, 5.6, 0, 3.0, -.8, bays=4, glass=('Glass', '55707a'), frame=FRAME)
    w.muro(WHITE, b.base, 3.6, [], [(.2, 4.9, 0, 2.8, .7, SHADOW)])
    w.tienda(.2, 4.9, 0, 2.8, -.7, bays=4, glass=('Glass', '55707a'), frame=FRAME)
    for k, (y, _) in enumerate(floors):
        wins = [(.5, 2.6, y+.8, y+2.2), (3.3, 5.9, y+.1, y+2.3)]
        e.muro(WHITE, y, y+2.9, e.vanos(wins, cols=3, glass=BLUE, frame=STEEL))
        e.box(blue, .1, 3.0, y+2.28, y+2.42, 0, .32, b.mid, True)
        m.muro(WHITE, y, y+2.9, m.vanos([(.5, 4.7, y+.1, y+2.3)], cols=4, glass=BLUE, frame=STEEL))
        w.muro(WHITE, y, y+2.9, w.vanos([(.5, 1.2, y+.9, y+2.2), (2.6, 4.2, y+.8, y+2.2)], cols=2, glass=('Glass', '4a6a7d'), frame=FRAME))
        w.box(blue, .2, 5.1, y+2.28, y+2.44, 0, .36, b.mid, True)
        # Balcony stack across the projecting bay.
        m.box(WHITE, -1.95, 5.5, y-.28, y, 0, 1.5, b.core, True)
        m.box(blue, -1.95, 5.5, y-.05, y+.07, 1.5, 1.53, b.near)
        m.box(('Glass', '9fb4b4'), -1.9, 5.4, y+.14, y+.86, 1.42, 1.45, b.mid, True)
        m.box(FRAME, -1.92, 5.45, y+.92, y+.98, 1.38, 1.47, b.near, True)
        m.postes(FRAME, [-1.88+i*7.28/6 for i in range(7)], y, y+.95, 1.42, .05)
        for u in (-1.9, 5.45):
            m.near.face(('Glass', '9fb4b4'), *[m.at(u, v, d) for v, d in ((y+.14, .1), (y+.14, 1.4), (y+.86, 1.4), (y+.86, .1))])
        if k % 3 == 1:
            m.cooler(-1.7, y+.05, .9)
    f = lado(b, 6, 2, slab=None, glass=BLUE, coolers=1)
    lado(b, 0, 3, glass=BLUE)
    lado(b, 7, 2, glass=BLUE, slab=blue)
    # Street additions under dark sheet roofs, white picket rails.
    roof = ('Metal', '4a4c4f')
    e.wedge(roof, -.1, 7.0, 3.45, 3.0, 0, 2.5, .08)
    m.wedge(('Concrete', '4a3f3c'), .6, 5.9, 3.45, 3.05, 0, 2.4, .1)
    w.wedge(roof, -.3, 5.9, 3.35, 2.95, 0, 2.4, .08)
    for i in range(16):
        w.near.tube(('Metal', '35373a'), [w.at(-.2+i*.4, 3.37, .02), w.at(-.2+i*.4, 2.97, 2.4)], .03, 3)
    w.baranda(FRAME, .2, 2.3, 0, 1.0, 2.25, .15)
    for g, us in ((e, (.1, 3.4, 6.8)), (m, (.8, 5.7)), (w, (-.1, 2.8, 5.7))):
        g.postes(FRAME, us, b.base, 2.95, 2.25, .09)
    for i in range(18):
        e.near.tube(('Metal', '35373a'), [e.at(i*.4, 3.47, .02), e.at(i*.4, 3.02, 2.5)], .03, 3)
    e.baranda(FRAME, .1, 5.2, -.1, 1.0, 2.35, .15)
    m.baranda(FRAME, 1.2, 5.6, 0, 1.0, 2.3, .15)
    b.finish(.9, WHITE, units=2)
    h = b.floor+b.height
    for u in (0, 2.6, 5.2):
        for d in (-.3, -4.2):
            m.columna(FRAME, u, b.height+.9, b.height+3.2, d, .06, 5)
        b.near.tube(FRAME, [m.at(u, b.height+3.2, -.1), m.at(u, b.height+3.2, -4.4)], .05, 4)
    for d in (-.3, -2.2, -4.2):
        b.near.tube(FRAME, [m.at(-.3, b.height+3.25, d), m.at(5.5, b.height+3.25, d)], .05, 4)


def salon_oscuro(ref='w1348142728'):
    """Long dark restaurant: royal-blue fascia, string lights and raised floor."""
    grey, blue, roof = ('Concrete', '57565a'), ('Concrete', '2c55b8'), ('Metal', '3b3d41')
    b = casa(ref, 'Salón oscuro', [3.7], ('Concrete', '77756f'), roof=('Metal', '55585b'))
    f = b.front(0)
    W = f.width
    f.muro(grey, b.base, 3.7, [], [(3.4, 10.4, .95, 3.0, 1.6, DARK), (10.9, 16.4, .95, 3.0, 1.6, DARK), (.5, 2.9, b.base, 2.7, 1.9, DARK), (16.9, 19.5, .1, 2.8, .5, DARK)])
    f.fondo(('Concrete', '3a2a22'), 3.4, 10.4, .95, 3, -1.6)
    f.fondo(('Concrete', 'b9b6ae'), 3.9, 7.1, 1.2, 2.9, -1.57)
    f.box(('Concrete', '9a978f'), 3.2, W, b.base, .9, .012, .08, b.mid, True)
    f.baranda(STEEL, 3.3, 16.6, .9, .85, .07, .9, 1)
    f.tienda(10.9, 16.4, .95, 3.0, -1.6, bays=4, glass=NIGHT, frame=WOOD)
    f.fondo(('Concrete', '4a2e22'), .5, 2.9, 0, 2.7, -1.9)
    f.cortina(16.9, 19.5, .1, 2.8, -.5, ('Metal', '4f5254'))
    for u0, u1 in ((3.4, 10.4), (10.9, 16.4)):
        f.box(WOOD, u0, u1, .95, 1.03, -.3, .12, b.near)
        n = round((u1-u0)/1.75)
        f.postes(WOOD, [u0+(u1-u0)*i/n for i in range(1, n)], .95, 3, -.1, .1)
    for u0, u1, y0, y1, tint in ((3.6, 5.2, -.1, .6, '8a7f3a'), (5.5, 7.6, 0, .7, '6f8fa0'), (8, 9.9, -.1, .55, 'b9a63d'), (11.3, 13.6, 0, .6, '93877d')):
        f.shape(('Concrete', tint), [(u1, y0+.1), (u0+.3, y0), (u0, y1-.15), (u0+.7, y1), (u1-.4, y1-.05)], .093, b.near)
    f.wedge(blue, -.2, W+.2, 3.95, 3.55, 0, 1.5, .1)
    f.box(blue, -.2, W+.2, 3.05, 3.5, 1.42, 1.5, b.mid, True)
    f.gradas(('Concrete', '8f8d88'), .5, 2.9, 0, 3, .17, -1.9, -.75)
    lamps = ('Concrete', 'f3e2a8')
    for k in range(26):
        u = .6+k*(W-1.2)/25
        f.box(lamps, u-.04, u+.04, 2.86-.1*sin(pi*((k % 5)/5)), 2.94-.1*sin(pi*((k % 5)/5)), 1.25, 1.33, b.near)
    # Long sheet roof behind the fascia.
    D = b.edges[1].width
    f.prisma(roof, [(1.5, 4.05), (1.5, 4.2), (-9, 5.3), (-18, 4.2), (-18, 3.75), (0, 3.75)], -.25, W+.25, b.core)
    for i in range(30):
        u = i*W/29
        b.near.tube(('Metal', '2f3134'), [f.at(u, 4.22, 1.5), f.at(u, 5.32, -9)], .03, 3)
    for i in (1, 5):
        g = b.front(i)
        n = 6
        g.muro(('Concrete', '77756f'), b.base, 3.7, g.vanos([((j+.3)*g.width/n, (j+.55)*g.width/n, 1.2, 2.4) for j in range(n)], cols=3, glass=NIGHT))
    b.finish(0, units=0)


def salmon(ref='w383857319'):
    """Seven salmon storeys over two tile lean-tos and a white entrance."""
    salmon, orange = ('Concrete', 'dfa78c'), ('Concrete', 'd0906c')
    b = casa(ref, 'Salmón', [3.9]+[3.0]*6, salmon, lift=.25)
    f, e, w = b.front(3), b.front(2), b.front(0)
    W = f.width
    f.muro(('Concrete', 'd8d2c6'), b.base, 3.9, [], [(.6, 8.6, 0, 3.1, .6, DARK), (9.4, 24.9, 0, 3.0, 2.2, SHADOW), (25.4, 27.7, 0, 2.7, .7, WHITE), (28.6, W-.3, 0, 2.9, .9, DARK)])
    f.cortina(.6, 4.4, 0, 3.1, -.6, ('Metal', '8d8f8a'))
    f.tienda(4.6, 8.6, 0, 3.1, -.6, bays=3, glass=NIGHT, frame=STEEL)
    f.fondo(('Concrete', '4b3a30'), 9.4, 24.9, 0, 3.0, -2.2)
    f.vanos([(11, 14, .2, 2.5), (16, 19, .9, 2.4), (20.5, 24, .2, 2.5)], -2.18, -.02, cols=3, glass=NIGHT, frame=('Metal', '5a3c28'))
    f.tienda(25.4, 27.7, 0, 2.7, -.7, bays=1, glass=('Glass', '4a565a'), frame=FRAME)
    f.gradas(('Concrete', 'cfcac0'), 25.3, 27.8, -.02, 3, .15, 0, .5)
    f.tienda(28.6, W-.3, 0, 2.9, -.9, bays=6, glass=NIGHT, frame=BLACK, plinth=('Concrete', '3b3b3d'))
    f.tejas(TILE, 9.1, 25.2, 4.1, 3.15, .02, 1.7, .5)
    f.postes(('Concrete', '6b4530'), (9.4, 13.2, 17.1, 21, 24.9), b.base, 3.15, 1.3, .16, b.mid)
    f.tejas(('Concrete', 'b05a45'), 28.1, W+.1, 3.95, 3.25, .02, 1.5, .5)
    f.postes(BLACK, (28.3, 32.4, 36.7), b.base, 3.2, 1.4, .1)
    f.rotulo(WHITE, 25.0, 28.0, 3.95, 4.95, .02, .1)
    piedra(f, 9.6, 20.4, b.base, .75, 1.45, 1.62, ('Concrete', 'e4e2da'), 60, .5, (.9, .95, 1.04))
    piedra(f, 21.6, 25.2, b.base, .75, 1.45, 1.62, ('Concrete', 'e4e2da'), 20, .5, (.9, .95, 1.04))
    f.baranda(('Metal', '4b3327'), 9.6, 20.4, .75, .4, 1.56, .4)
    f.box(('Concrete', 'e4e2da'), 27.9, 29.8, b.base, .7, 1.2, 1.32, b.mid, True)
    f.baranda(FRAME, 27.9, 29.8, .7, 1.4, 1.3, .13)
    f.box(('Concrete', '45474a'), 30.1, W, b.base, .95, 1.2, 1.35, b.mid, True)
    for u in (11.5, 14.6, 18.2, 22.8):
        f.box(WOOD, u-.5, u+.5, .7, .76, -1.2, -.4, b.near)
        f.postes(BLACK, (u,), 0, .7, -.8, .07)
    for k in range(6):
        y = 3.9+3*k
        wins = [(a, a+2.7, y+.8, y+2.35) for a in (3.5, 6.5, 15.7, 18.8, 28.3, 31.3)]
        bays = [(.25, 3.0, y+.1, y+2.6, 1.2), (9.6, 15.3, y+.1, y+2.6, 1.2), (21.9, 27.8, y+.1, y+2.6, 1.2), (34.5, W-.2, y+.1, y+2.6, 1.2)]
        f.muro(salmon, y, y+3.0, f.vanos(wins, cols=3, glass=BLUE, frame=STEEL), bays, jamb=('Concrete', 'c98a6c'))
        f.box(orange, 0, W, y-.16, y+.1, 0, .14, b.mid, True)
        for a, c, lo, hi, _ in bays:
            f.fondo(('Concrete', 'b5765a'), a, c, lo, hi, -1.2)
            m = a+(c-a)*(.15 if k % 2 else .35)
            f.fondo(NIGHT, m, min(c-.3, m+2.6), lo, lo+2.1, -1.18)
            f.baranda(FRAME, a, c, y+.1, 1.0, .02, .32 if k > 2 else .2)
            f.quad(('Glass', 'a9b3ae'), a, c, y+.25, y+1.0, -.05, b.near)
        for u in ((6.1, 18.5) if k % 2 else (30.9, 9.15)):
            f.cooler(u, y+.15, .02)
        for u in (9.45, 21.75, 27.95, 34.35):
            f.box(orange, u-.08, u+.08, y+.1, y+2.84, 0, .1, b.near)
    lado(b, e, 6, slab=orange, glass=BLUE, coolers=2)
    lado(b, w, 2, ('Concrete', 'b7b1a8'), glass=NIGHT, w=1.0)
    w.tejas(TILE, 8.5, 16.3, 3.6, 2.9, .02, 1.3, .5)
    b.finish(.8, orange, units=3)


def franjas_pardas(ref='w383857330'):
    """Four beige storeys: dark ribbon windows, brown piers, covered top balcony."""
    beige, brown = ('Concrete', 'd9bf94'), ('Concrete', '7b5a45')
    b = casa(ref, 'Franjas pardas', [3.9]+[3.1]*3, beige)
    f, w, e = b.front(0), b.front(7), b.front(1)
    W = f.width
    f.muro(('Concrete', 'e2d9c6'), b.base, 3.9, [], [(.5, 5.6, .5, 2.9, .2, WHITE), (6.4, 11.4, 0, 2.9, .7, DARK), (12.4, 14.4, b.base, 2.9, 2.6, DARK)])
    f.tienda(.5, 5.6, .5, 2.9, -.2, bays=4, glass=('Glass', '6f8c93'), frame=FRAME, plinth=WHITE)
    f.rotulo(('Concrete', 'd4c7ae'), .4, 5.8, 3.05, 3.75, .02, .08)
    f.tienda(6.4, 11.4, 0, 2.9, -.7, bays=4, glass=NIGHT, frame=BLACK)
    f.rotulo(WHITE, 6.4, 9.0, 3.45, 4.65, .05, .12)
    f.rotulo(('Concrete', '2f5fa8'), 9.05, 10.0, 3.45, 4.65, .05, .12)
    f.box(('Concrete', '2c2a2a'), 10.1, 12.0, 3.1, 3.8, .02, .1, b.mid)
    f.fondo(('Concrete', '3d2e27'), 12.4, 14.4, .75, 2.9, -2.6)
    f.gradas(('Concrete', '8d8a82'), 12.4, 14.4, .75, 5, .17, -2.6, -1.4, .32)
    for k in range(3):
        y = 3.9+3.1*k
        if k < 2:
            wins = [(4.9, 9.3, y+.85, y+2.25), (9.9, 14.5, y+.85, y+2.25)]
            f.muro(beige, y, y+3.1, f.vanos(wins, cols=4, glass=NIGHT, frame=('Metal', '6c5b4b')), [(.3, 4.3, y+.1, y+2.6, 1.3)])
            f.fondo(('Concrete', 'b59b75'), .3, 4.3, y+.1, y+2.6, -1.3)
            f.fondo(NIGHT, 1, 3.6, y+.1, y+2.2, -1.28)
            f.box(('Concrete', 'e6dfd0'), -.1, 4.5, y-.16, y+.1, 0, .9, b.mid, True)
            f.baranda(FRAME, -.05, 4.45, y+.1, 1, .86, .18)
            f.rieles(FRAME, 4.45, y+.1, 1, 0, .86)
        else:
            f.muro(beige, y, y+3.1, [], [(.3, W-.3, y+.1, y+2.75, 1.6)])
            f.fondo(('Concrete', 'bda47e'), .3, W-.3, y+.1, y+2.75, -1.6)
            f.vanos([(1, 4, y+.1, y+2.2), (6, 9, y+.1, y+2.2), (11, 14, y+.1, y+2.2)], -1.58, -.02, cols=3, glass=NIGHT, frame=STEEL)
            f.baranda(BLACK, .3, W-.3, y+.1, 1, .02, .16)
            f.postes(brown, (4.9, 10.1), y+.1, y+2.75, -.15, .25, b.mid)
            matas(f, 1, 9, y+1.0, -.3, 0, 12, (.4, .7), .2)
        f.box(brown, 0, W, y-.14, y+.1, 0, .12, b.mid)
    for g, n in ((w, 5), (e, 5)):
        L = g.width
        wins = [(j*L/n+.55, (j+1)*L/n-.25, 3.9+3.1*k+.85, 3.9+3.1*k+2.2) for k in range(3) for j in range(n)]
        g.muro(beige, b.base, b.height, g.vanos(wins, cols=4, glass=NIGHT, frame=('Metal', '6c5b4b')))
        for j in range(n+1):
            u = min(L-.35, max(0, j*L/n-.1))
            g.box(brown, u, u+.35, 3.8, b.height, 0, .14, b.mid)
        for k in range(3):
            g.box(('Concrete', 'e3cfa9'), 0, L, 3.75+3.1*k, 4.0+3.1*k, 0, .2, b.mid)
    b.finish(.25, ('Concrete', '8c735b'), units=3)
    b.slab(('Concrete', '8c735b'), b.height-.03, .8, .22)


def torre_gris(ref='w383857313'):
    """Nine pale storeys set back over a stone-clad podium with two shops."""
    pale, stone, slate = ('Concrete', 'd9dadb'), ('Concrete', '8d8078'), ('Concrete', '6f7f98')
    b = casa(ref, 'Zócalo de piedra', [5.3], stone, roof=('Concrete', '9a968e'))
    f = b.front(11)
    W = f.width
    f.muro(stone, b.base, 5.3, [], [(1.2, 9.0, 0, 3.1, .5, DARK), (9.5, 14.8, 0, 3.1, .5, DARK), (15.2, 17.5, 0, 3.0, 4, SHADOW)])
    f.tienda(1.2, 9.0, 0, 3.1, -.5, bays=6, glass=NIGHT, frame=BLACK)
    f.tienda(9.5, 14.8, 0, 3.1, -.5, bays=5, glass=('Glass', '3c4a4f'), frame=STEEL)
    f.fondo(('Concrete', '2c2826'), 15.2, 17.5, 0, 3.0, -4)
    f.rotulo(('Concrete', '232427'), 1.1, 9.1, 3.15, 4.3, .02, .14)
    f.rotulo(WHITE, 9.4, 14.9, 3.15, 4.3, .02, .14)
    f.box(('Concrete', 'd59a2e'), 9.7, 10.6, 3.35, 4.1, .165, .175, b.near)
    for i in range(1, 9):
        f.quad(('Concrete', '7b6f68'), i*W/9, i*W/9+.03, 4.35, 5.25, .012, b.near)
    f.box(('Concrete', 'a59c94'), 0, W, 5.2, 5.42, 0, .12, b.mid, True)
    for i in (0, 10):
        b.front(i).muro(('Concrete', 'bcb6ae'), b.base, 5.3)
    b.finish(0, units=0)
    back = 3.6
    hull = Polygon(b.shape.exterior.coords).difference(Polygon(f.plan((-3, 3), (W+3, 3), (W+3, -back), (-3, -back))))
    hull = max(getattr(hull, 'geoms', [hull]), key=lambda g: g.area)
    H, n = 3.05, 7
    t = Cuerpo(b, 'Torre gris', list(hull.exterior.coords)[:-1], 5.3, [3.0]+[H]*n, pale)
    v = cara(t, f.n)
    L = v.width
    v.muro(pale, 0, 3.0, [], [(.4, L-.4, .05, 2.8, 2.2, SHADOW)])
    v.fondo(DARK, .4, L-.4, .05, 2.8, -2.2)
    v.vanos([(1, 4, .1, 2.3), (6, 10, .1, 2.3), (11.5, 15, .1, 2.3)], -2.17, -.02, cols=4, glass=NIGHT, frame=STEEL)
    v.box(('Concrete', 'ecebe6'), 4.9, 10.3, 2.85, 3.85, 0, .7, t.mid, True)
    for k in range(n):
        y = 3.0+H*k
        wins = [(5.1, 7.2, y+.9, y+2.3), (8.0, 10.1, y+.9, y+2.3)]
        v.muro(pale, y, y+H, v.vanos(wins, cols=2, glass=BLUE, frame=STEEL), [(.25, 4.0, y+.1, y+2.65, 1.3), (10.4, 15.4, y+.1, y+2.65, 1.3)])
        for a, c in ((.25, 4.0), (10.4, 15.4)):
            v.fondo(('Concrete', 'bcbab4'), a, c, y+.1, y+2.65, -1.3)
            v.fondo(NIGHT, a+.5, c-.7, y+.1, y+2.3, -1.28)
            v.box(('Concrete', 'e4e3de'), a-.15, c+.15, y-.14, y+.1, 0, .9, b.mid if k else t.mid, True)
            v.baranda(BLACK, a-.1, c+.1, y+.1, 1, .85, .2 if k < 4 else .3)
            for u in (a-.1, c+.1):
                v.rieles(BLACK, u, y+.1, 1, 0, .85, .3)
        if k % 2:
            v.cooler(7.3, y+.2, .02)
    for u0, u1 in ((4.1, 4.9), (15.5, L)):
        v.box(slate if u0 > 9 else ('Concrete', 'a7abb0'), u0, u1, 0, t.height, 0, .35, t.core, True)
    for m in ((-f.a[0], -f.a[1]), f.a):
        g = cara(t, m)
        lado(t, g, 4, slab=('Concrete', 'bfc0c0'), glass=BLUE, w=1.9, h=1.5, sill=.8)
    t.finish(.9, units=3)
    c = t.shape.centroid
    t.core.bar(pale, (c.x, c.y), v.a, 5, 4, t.floor+t.height, t.floor+t.height+3)


def naranja_rosa(ref='w383857317'):
    """Thirteen storeys: pink walls, orange box fins, white canopy, stone planters."""
    pink, orange, beige = ('Concrete', 'dbb6a8'), ('Concrete', 'd9774a'), ('Concrete', 'ddd2bb')
    grey, cream = ('Concrete', 'a8a19a'), ('Concrete', 'e5dcc8')
    H, n = 2.95, 12
    b = casa(ref, 'Rosa y naranja', [4.5]+[H]*n, pink, lift=.1)
    f, e, w = b.front(0), b.front(3), b.front(1)
    W, T = f.width, b.height
    f.muro(beige, b.base, 4.5, [(7.7, 9.0, .9, 2.9)], [(.2, 4.6, 0, 3.4, 3, DARK), (9.6, 12.6, .55, 3.4, .7, SHADOW), (13.4, 15.4, .55, 3.2, 1.3, DARK), (16.4, 19.6, .55, 3.2, .7, SHADOW), (20.4, 23.2, .55, 3.2, .4, SHADOW)])
    f.vanos([(7.7, 9.0, .9, 2.9)], cols=1, rows=2, glass=('Glass', '8a9a9c'))
    f.fondo(('Concrete', '2f2c2a'), .2, 4.6, 0, 3.4, -3)
    f.tienda(9.6, 12.6, .55, 3.4, -.7, bays=3, glass=NIGHT, frame=WOOD)
    f.tienda(13.4, 15.4, .55, 3.2, -1.3, bays=1, glass=NIGHT, frame=STEEL)
    f.tienda(16.4, 19.6, .55, 3.2, -.7, bays=3, glass=NIGHT, frame=BLACK)
    f.tienda(20.4, 23.2, .55, 3.2, -.4, bays=3, glass=('Glass', '4b5d62'), frame=FRAME)
    f.rotulo(('Concrete', '5c5f5d'), 9.7, 12.5, 2.75, 3.35, -.3, .08)
    for i in range(2):
        for j in range(3):
            f.cooler(.6+j*1.0, .5+i*.75, -2.2)
    f.box(('Concrete', 'efece3'), -.1, W+.1, 4.3, 5.75, 0, 1.5, b.core, True)
    f.postes(beige, (5.4, 9.2, 13, 16, 20), b.base, 4.3, .8, .42, b.mid)
    rough = ('Concrete', 'd6cfc0')
    for u0, u1 in ((5.2, 12.7), (15.9, 23.6)):
        piedra(f, u0, u1, b.base, .95, 1.55, 1.77, rough, 60, .5, (.93, .97, 1.03))
        f.box(rough, u0, u0+.22, b.base, .95, .2, 1.55, b.mid, True)
        f.box(rough, u1-.22, u1, b.base, .95, .2, 1.55, b.mid, True)
        f.box(('Concrete', '4d3c2a'), u0+.2, u1-.2, .5, .8, .1, 1.55, b.mid)
        matas(f, u0+.4, u1-.4, .9, .3, 1.4, 34, (.5, .95), .4)
        f.seto(u0+.4, u1-.4, .8, 1.28, .5, .35)
    f.gradas(cream, 12.7, 15.9, .5, 5, .15, 0, .4, .33)
    fins = ((1.6, 3.5), (8.6, 10.6), (13.1, 15.1), (20.2, 22.1))
    gaps = ((.15, 1.6), (3.5, 8.6), (10.6, 13.1), (15.1, 20.2), (22.1, W-.15))
    f.quad(pink, 0, W, 4.5, T, -.16)
    for k in range(n):
        y = 4.5+H*k
        wins = [(a+.15, c-.15, y+.85, y+2.25) for a, c in gaps]
        with f.on(b.mid):
            f.wall(pink if k % 2 else ('Concrete', 'd5aea0'), 0, W, y, y+H, wins, reveal=.1)
            for h in wins:
                f.quad(BLUE, *h, -.1)
        for h in wins:
            c = max(1, round((h[1]-h[0])/1.3))
            for j in range(1, c):
                u = h[0]+(h[1]-h[0])*j/c
                f.quad(FRAME, u-.03, u+.03, h[2], h[3], -.08, b.near)
        f.box(('Concrete', 'c0705a'), 3.5, 8.6, y+2.5, y+2.6, 0, .1, b.near)
        f.box(('Concrete', 'c0705a'), 15.1, 20.2, y+2.5, y+2.6, 0, .1, b.near)
    for u0, u1 in fins:
        f.box(orange, u0, u1, 6.2, T+.9, 0, .95, b.core, True)
        for k in range(1, n):
            f.box(('Concrete', '8d4c34'), u0-.01, u1+.01, 4.5+H*k+.3, 4.5+H*k+.38, .9, .965, b.near)
    for g, flip in ((w, 1), (e, 0)):
        L = g.width
        def at(a, c):
            return (L-c, L-a) if flip else (a, c)
        wins = []
        for k in range(n):
            y = 4.5+H*k
            wins += [(*at(.5, 1.5), y+.9, y+2.2), (*at(11.6, 13.6), y+.9, y+2.2), (*at(15, 17), y+.9, y+2.2)]
            if k > 2:
                wins.append((*at(5.4, 8.4), y+.8, y+2.2))
        with g.on(b.mid):
            g.quad(pink, 0, L, b.base, T)
            for h in wins:
                g.quad(BLUE, *h, .012)
        g.quad(pink, 0, L, b.base, T, -.16)
        for h in wins:
            m = (h[0]+h[1])/2
            g.quad(FRAME, m-.03, m+.03, h[2], h[3], .024, b.near)
        for k in range(1, n):
            g.quad(('Concrete', 'b58d80'), *at(0, L), 4.5+H*k-.03, 4.5+H*k+.03, .014, b.near)
        for k in range(3):
            g.quad(('Concrete', '5f5450'), *at(6.2, 8.6), 4.6+H*k, 4.85+H*k, .016, b.near)
        g.box(orange, *at(2.2, 3.1), 6, T+.9, 0, .8, b.core, True)
        g.box(grey, *at(0, 1.9), 4.5, T, .004, .02, b.near)
    b.finish(1.0, orange, units=3)
    c = b.shape.centroid
    b.core.bar(pink, (c.x, c.y), f.a, 8, 5, b.floor+T, b.floor+T+3.4)


def banco_gris(ref='w383851993'):
    """Five-level bank: grey-blue fascia, white frames, cream bay with blue pipes."""
    slate, white, cream = ('Concrete', '72808f'), ('Concrete', 'dfe0de'), ('Concrete', 'e3dcc4')
    glass, pipe = ('Glass', '2c373d'), ('Metal', '86b4d2')
    b = casa(ref, 'Banco gris', [5.5]+[3.15]*4, white)
    f, e, w = b.front(1), b.front(2), b.front(0)
    W, H = f.width, b.height
    f.muro(('Concrete', '8b8d8d'), b.base, 5.5, [], [(.3, 11.6, 0, 3.8, 1.9, SHADOW), (12.2, 18.6, 0, 3.8, 1.9, SHADOW), (19, W-.3, 0, 3.8, .8, SHADOW)])
    f.tienda(.3, 11.6, 0, 3.8, -1.9, bays=7, glass=NIGHT, frame=STEEL)
    f.tienda(12.2, 18.6, 0, 3.8, -1.9, bays=4, glass=('Glass', '26333b'), frame=STEEL)
    f.fondo(white, 19, W-.3, 0, 3.8, -.8)
    f.fondo(('Concrete', '2f63ae'), 19.9, 21.2, .05, 2.4, -.78)
    f.vanos([(21.5, 22.7, 1.1, 2.3)], -.78, -.02, cols=2, glass=NIGHT)
    for u in (2.6, 7.2, 11.9, 15.4, 18.8):
        f.box(('Concrete', '65686a'), u-.3, u+.3, 0, 3.8, -.7, -.1, b.mid, True)
    f.box(slate, -.15, W+.15, 3.75, 5.5, 0, 1.15, b.core, True)
    for i in range(1, 16):
        f.quad(('Concrete', '64717f'), i*W/16, i*W/16+.03, 3.8, 5.45, 1.163, b.near)
    f.rotulo(('Concrete', '3a5d93'), 11.9, 16.6, 4.3, 5.0, 1.15, .05)
    f.gradas(('Concrete', 'b9b5ab'), .3, W-.3, -.02, 2, .14, 0, 1.6)
    f.box(('Concrete', 'd9a92c'), .3, W-.3, -.06, 0, 1.6, 1.64, b.near, True)
    for k in range(4):
        y = 5.5+3.15*k
        left, right = (.5, 11.0), (17.4, W-.5)
        mid = [(13.7, 14.9, y+.5, y+2.5), (15.3, 16.5, y+.5, y+2.5)]
        for a, c in (left, right):
            f.muro(white, y, y+3.15, f.vanos([(a, c, y+.35, y+2.85)], cols=6 if a < 9 else 3, rows=2, glass=glass, frame=BLACK), u0=a-.5, u1=c+.5)
            f.box(white, a-.5, c+.5, y-.12, y+.16, 0, .25, b.mid)
        f.muro(cream, y, y+3.15, f.vanos(mid, cols=1, rows=2, glass=BLUE, frame=STEEL), [(11.9, 13.1, y+.3, y+2.4, .5, cream)], 11.5, 16.9)
        f.fondo(NIGHT, 11.9, 13.1, y+1.4, y+2.4, -.5)
        f.cooler(12.1, y+.45, -.45)
    for a in (0, 11.0, 16.9, W-.5):
        f.box(white, a, a+.5, 5.5, H+.5, 0, .35, b.mid, True)
    for u in (13.4, 15.1):
        f.columna(pipe, u, 5.5, H+.3, .16, .1, 7)
    for g in (e, w):
        L = g.width
        wins = [(j*L/5+.35, (j+1)*L/5-.35, 5.5+3.15*k+.7, 5.5+3.15*k+2.5) for k in range(4) for j in range(5)]
        g.muro(white, b.base, H, g.vanos(wins, cols=3, glass=glass, frame=STEEL))
        for k in range(4):
            g.box(('Concrete', 'c7c9c8'), 0, L, 5.4+3.15*k, 5.65+3.15*k, 0, .2, b.mid)
    b.finish(.7, white, units=5)


def ladrillo(ref='w1349413090'):
    """One-storey dark brick front with a clay-tile edge and a cream side wall."""
    brick, cream = ('Concrete', '6f4438'), ('Concrete', 'ddd6c2')
    b = casa(ref, 'Ladrillo oscuro', [3.5], cream)
    f = b.front(7)
    W = f.width
    f.muro(brick, b.base, 4.1, [], [(1.2, 2.6, 0, 2.3, .35, DARK), (4.2, 6.6, 1.1, 2.3, .2, DARK)])
    f.fondo(('Concrete', '3a2a22'), 1.2, 2.6, 0, 2.3, -.35)
    f.persiana(4.2, 6.6, 1.1, 2.3, -.12, .08, ('Metal', '4a3a30'), .15)
    for j in range(20):
        f.quad(('Concrete', '5d382d'), 0, W, .1+j*.2, .125+j*.2, .012, b.near) if j > 11 else None
    for i in range(90):
        u, y = scene.rng.uniform(.05, W-.35), .1+.2*scene.rng.randrange(20)
        if not (1 < u+.3 and u < 2.7 and y < 2.4) and not (3.9 < u < 6.7 and .9 < y < 2.4):
            f.quad(('Concrete', scene.rng.choice(('84503f', '5c372d', '7a4a3c'))), u, u+.26, y+.02, y+.17, .014, b.near)
    f.tejas(TILE, -.1, W+.1, 4.6, 4.1, -.5, .55, .36)
    f.box(brick, 0, W, 4.0, 4.5, -.5, -.02, b.mid, True)
    g = b.front(6)
    g.muro(cream, b.base, 3.5, g.vanos([(14, 15.2, 1.6, 2.4), (17.5, 18.7, 1.6, 2.4)], cols=2, glass=NIGHT))
    g.box(('Concrete', 'c9c1ab'), 0, g.width, 3.4, 3.6, 0, .12, b.mid)
    b.finish(0, units=2)
    solar()


def solar(fence='w1349106591', lot='w1349413091'):
    """Chain-link fence along its mapped line and the banyan inside the lot."""
    steel, kerb = ('Metal', '9ba09f'), ('Concrete', 'b3aea2')
    mid, near = scene.part('Edificios', 'Mid Cerca de malla'), scene.part('Edificios', 'Near Cerca de malla')
    line = LineString(scene.data[fence]['points'])
    n = max(1, round(line.length/2.4))
    spots = [line.interpolate(i/n, True) for i in range(n+1)]
    for i, p in enumerate(spots):
        h = scene.walk_y(p.x, p.y)
        mid.tube(steel, [(p.x, p.y, h-.2), (p.x, p.y, h+1.85)], .04, 5)
        if not i:
            continue
        q = spots[i-1]
        g = Front(near, near, (q.x, q.y), (p.x, p.y), 0)
        lo = min(h, scene.walk_y(q.x, q.y))
        g.box(kerb, 0, g.width, lo-.3, lo+.22, -.09, .09, mid, True)
        for y in (.3, 1.8):
            g.box(steel, 0, g.width, lo+y-.02, lo+y+.02, -.02, .02, mid if y > 1 else near, True)
        celosia(g, steel, 0, g.width, lo+.3, lo+1.8, 0, .3, .012)
    yard = Polygon(scene.data[lot]['points']).buffer(-3.2)
    spot = yard.exterior.interpolate(yard.exterior.project(line.interpolate(.55, True)))
    banyan(scene, scene.part('Vegetación', 'Near Higuerón'), scene.part('Vegetación', 'Mid Ramas del higuerón'),
           scene.part('Vegetación', 'Higuerón'),
           spot.x, spot.y, scene.walk_y(spot.x, spot.y))


def altillo_negro(ref='w1349106594'):
    """White wall with a red glazed corner under a black, tile-edged upper floor."""
    black, red = ('Concrete', '2d2c2e'), ('Concrete', 'b3322b')
    b = casa(ref, 'Altillo negro', [3.45], WHITE)
    f, e = b.front(0), b.front(1)
    W = f.width
    f.muro(WHITE, b.base, 3.45, [], [(.25, 2.5, .25, 3.0, .15, WHITE), (2.75, 5.0, .25, 3.0, .15, WHITE), (6.9, 8.0, 0, 2.4, .2, GREY)])
    for u in (.25, 2.75):
        f.fondo(red, u, u+2.25, .25, 3.0, -.14)
        f.fondo(('Glass', '7d2a2a'), u+.15, u+2.1, .45, 2.8, -.12)
        f.box(FRAME, u+1.1, u+1.16, .25, 3.0, -.12, -.06, b.near)
    f.fondo(('Concrete', 'c9c8c2'), 6.9, 8.0, 0, 2.4, -.2)
    f.box(GREY, 0, W, b.base, .3, .01, .05, b.near)
    e.muro(WHITE, b.base, 3.45, [], [(2.6, 4.9, .1, 2.7, .3, red)])
    e.fondo(red, 2.6, 4.9, .1, 2.7, -.3)
    e.fondo(('Glass', '7d2a2a'), 2.75, 4.75, .3, 2.5, -.28)
    b.finish(0, units=0)
    t = Cuerpo(b, 'Altillo', f.plan((.1, -.15), (W-.1, -.15), (W-.1, -4.9), (.1, -4.9)), 3.45, [2.7], black)
    v, l, r, back = caras(t, f)
    for g in (v, l):
        wins = [(j*g.width/3+.4, (j+1)*g.width/3-.4, .9, 1.9) for j in range(3)]
        g.muro(black, 0, 2.7, g.vanos(wins, cols=2, glass=NIGHT, frame=STEEL))
    t.finish(0, units=1)
    f.tejas(TILE, -.1, W+.1, 3.95, 3.5, -.12, .6, .36)
    t.slab(('Metal', '3c3e42'), 2.85, .35, .16)


def celosias(ref='w1349106593'):
    """White lattice screens between posts under a dark sheet roof."""
    roof = ('Metal', '33363a')
    b = casa(ref, 'Celosías blancas', [3.4], WHITE, roof=roof)
    f, w = b.front(3), b.front(2)
    W = f.width
    bays = [(.3, 4.0), (4.3, 8.0), (8.3, 12.0)]
    f.muro(WHITE, b.base, 3.4, [], [(a, c, .12, 3.05, 1.8, SHADOW) for a, c in bays])
    for a, c in bays:
        f.fondo(('Concrete', '3b3530'), a, c, .12, 3.05, -1.8)
        f.quad(('Concrete', 'a5a39c'), a, c, .12, 2.0, -.16, b.mid)
        celosia(f, FRAME, a, c, .15, 1.95, -.06, .3)
        f.box(FRAME, a, c, 1.95, 2.07, -.12, 0, b.mid, True)
        f.postes(WHITE, ((a+c)/2,), 2.05, 3.05, -.06, .07)
    for a in (1.1, 5.2, 9.3):
        f.box(('Concrete', 'c79a45'), a, a+.5, 2.5, 2.62, -1.2, -.7, b.near)
    f.box(('Concrete', 'd5d3cb'), 12.3, W, b.base, .35, .012, .05, b.near)
    f.wedge(roof, -.1, W+.15, 3.95, 3.35, -2.2, .55, .1)
    f.box(BLACK, -.1, W+.15, 3.15, 3.35, .48, .55, b.near, True)
    for i in range(20):
        u = i*W/19
        b.near.tube(('Metal', '25272a'), [f.at(u, 3.38, .55), f.at(u, 3.97, -2.2)], .028, 3)
    w.muro(WHITE, b.base, 3.4)
    c, a, n = w.at(2.4, 1.9, .02), w.a, w.n
    for r, d, tint in ((.95, .0, '4a4a47'), (.82, .015, 'd9d3c2')):
        b.mid.face(('Concrete', tint), *[(c[0]+a[0]*r*cos(q)+n[0]*d, c[1]+a[1]*r*cos(q)+n[1]*d, c[2]+r*sin(q)) for q in [tau*i/20 for i in range(20)]][::-1])
    w.baranda(BLACK, 4.2, 10.8, -.1, 1.7, .05, .2)
    b.finish(0, units=2)
    f.prisma(roof, [(-2.2, 3.95), (-11.1, 3.5), (-11.1, 3.3), (-2.2, 3.3)], 0, W, b.core)


def verde_lima(ref='w1349106592'):
    """Grill with a lime fascia, yellow stripe, brick corner and open dark front."""
    lime, yellow, brick = ('Concrete', '66c648'), ('Concrete', 'e2cc4c'), ('Concrete', 'a4543a')
    b = casa(ref, 'Parrilla verde', [3.3], ('Concrete', '8f8b82'), roof=('Metal', '7d8385'))
    f, e = b.front(1), b.front(2)
    W = f.width
    f.muro(brick, b.base, 3.3, [], [(.55, 3.0, 1.45, 2.4, .25, DARK), (3.7, 7.6, 0, 3.0, 2.4, DARK), (8.1, W-.2, 0, 2.9, .3, SHADOW)])
    f.vanos([(.55, 3.0, 1.45, 2.4)], -.1, .1, cols=3, glass=NIGHT)
    f.box(FRAME, .5, 3.05, 1.36, 1.45, 0, .22, b.near)
    f.fondo(('Concrete', '40312a'), 3.7, 7.6, 0, 3.0, -2.4)
    f.box(('Concrete', '9a5a30'), 4.3, 7.0, 0, 1.1, -2.2, -1.6, b.mid, True)
    f.cortina(8.1, W-.2, 0, 2.9, -.3, ('Metal', 'a8a79f'))
    for j in range(12):
        f.quad(('Concrete', '8c452f'), 0, .55 if 5 < j < 10 else 3.6, .1+j*.24, .125+j*.24, .012, b.near)
    f.postes(('Metal', 'd8a53a'), (3.65,), b.base, 3.3, .06, .14, b.mid)
    f.box(lime, 0, W+.1, 3.25, 4.85, .02, .75, b.core, True)
    f.box(yellow, .9, W+.11, 3.75, 4.15, .7, .765, b.mid, True)
    f.rotulo(WHITE, -.05, .95, 3.2, 5.1, .74, .05)
    f.rotulo(('Concrete', '3d6f5c'), 8.0, 10.6, 3.7, 4.75, .76, .07)
    f.box(('Concrete', 'c23a2c'), 4.6, 6.6, 2.72, 2.95, -.4, -.34, b.near)
    e.muro(('Concrete', 'b9ad95'), b.base, 3.3, e.vanos([(6.4, 9.4, 1.2, 2.5)], cols=3, glass=NIGHT))
    e.box(brick, 9.6, e.width, b.base, 3.3, .012, .06, b.mid)
    e.wedge(('Metal', '8f9496'), 0, 7.5, 3.7, 3.2, 0, 1.4, .06)
    e.box(lime, 9.9, e.width+.02, 3.25, 4.85, .02, .3, b.mid, True)
    e.rotulo(WHITE, 9.9, e.width+.7, 3.2, 5.1, .3, .05)
    b.finish(.4, units=3)


def puesto_mural(ref='w1349413087'):
    """Small painted stall, sheet awning, yellow steel canopy over the driveway."""
    teal, yellow = ('Concrete', '3f8b93'), ('Metal', 'e0b62c')
    b = casa(ref, 'Puesto pintado', [3.5], ('Concrete', '9fb3a4'), roof=('Metal', '8b9194'))
    f, w = b.front(3), b.front(2)
    W = f.width
    f.muro(('Concrete', 'cfd6cf'), b.base, 3.5, [], [(.4, 2.5, 1.4, 2.9, .12, SHADOW), (3.2, 5.8, 1.4, 2.9, .12, SHADOW)])
    f.cortina(.4, 2.5, 1.4, 2.9, -.1, ('Metal', '6fa0ae'))
    f.cortina(3.2, 5.8, 1.4, 2.9, -.1, ('Metal', 'd3d5d1'))
    # Mural as plain colour fields, no drawing copied.
    for pts, tint in (([(3.1, 1.35), (0, 1.35), (0, 2.1), (.35, 3.0), (3.1, 3.0)], '4f9aa5'), ([(3.15, .1), (2.55, .1), (2.55, 3.0), (3.15, 3.0)], 'e2b63a'),
                      ([(W, -.05), (0, -.05), (0, .9), (1.4, 1.3), (3.2, .8), (4.8, 1.25), (W, .7)], '5f8f4a'),
                      ([(2.2, .1), (.7, .1), (1.1, .95), (1.9, 1.0)], 'c9703c'), ([(5.3, .15), (3.9, .15), (4.3, .8), (5.0, .9)], '8a5a3a'),
                      ([(W, 1.35), (5.85, 1.35), (5.85, 3.0), (W, 3.0)], '4f9aa5')):
        ring = [(u, y) for u, y in pts]
        f.shape(('Concrete', tint), ring, .012+.004*len(tint)+.002*len(pts), b.mid)
    f.rotulo(teal, 0, W, 2.98, 3.75, .05, .1)
    for u0, u1, tint in ((3.6, 4.5, 'b06a3c'), (4.7, 5.4, 'c8483f'), (1, 1.9, 'd9b848')):
        f.shape(('Concrete', tint), [(u1, 3.25), ((u0+u1)/2, 3.1), (u0, 3.3), (u0+.15, 3.55), ((u0+u1)/2, 3.64), (u1-.1, 3.5)], .175, b.near)
    f.wedge(('Metal', 'a4abae'), -.15, W+.2, 4.35, 3.85, -1.2, 1.2, .05)
    for i in range(22):
        u = -.1+i*(W+.25)/21
        b.near.tube(('Metal', '8b9295'), [f.at(u, 3.87, 1.2), f.at(u, 4.37, -1.2)], .03, 3)
    w.muro(teal, b.base, 3.5)
    # Frame stays within 2.5 m of the mapped wall; the lane beyond is open.
    for u in (.6, 5, 9.5):
        w.postes(yellow, (u,), 0, 5.6, .15, .12, b.mid)
        w.box(yellow, u-.05, u+.05, 5.5, 5.65, 0, 2.45, b.mid, True)
    for d in (.1, 1.25, 2.4):
        w.box(yellow, .5, 9.6, 5.62, 5.72, d-.04, d+.04, b.near, True)
    w.wedge(('Metal', 'c9ced0'), -.1, 9.8, 5.9, 5.78, 0, 2.5, .04)
    b.finish(.3, units=1)


def cafe_tejas(ref='w1349413086'):
    """Coffee terrace behind white bars, tile lean-to, sheet roof and white wing."""
    red, white = ('Concrete', '7e3a2b'), ('Concrete', 'e9e8e2')
    b = casa(ref, 'Café de tejas', [3.1], white, roof=('Metal', '85807a'))
    f, e, w = b.front(1), b.front(2), b.front(0)
    W = f.width
    f.muro(white, b.base, 3.28, [(1.9, 2.7, 1.55, 2.3)], [(4.7, 16.6, .35, 2.9, 3, DARK), (16.8, 18.2, .35, 2.7, 1.6, DARK), (19.1, 20.1, .1, 2.3, .12, white)])
    f.persiana(1.9, 2.7, 1.55, 2.3, 0, .1, ('Metal', 'dcdcd6'), .12)
    f.fondo(('Concrete', '4b3628'), 4.7, 16.6, .35, 2.9, -3)
    f.vanos([(5.5, 8.5, .9, 2.4), (10, 13, .9, 2.4), (14, 15.4, .4, 2.5)], -2.98, -.02, cols=3, glass=NIGHT, frame=WOOD)
    f.fondo(('Concrete', '2b2320'), 16.8, 18.2, .35, 2.7, -1.6)
    f.fondo(('Concrete', '2e5a93'), 19.1, 20.1, .1, 2.3, -.1)
    piedra(f, 18.35, 19.0, b.base, 1.0, .01, .07, ('Concrete', '8b8a88'), 5, .3)
    f.box(('Concrete', '8f8b84'), 4.6, 18.3, b.base, .35, -.2, .04, b.mid, True)
    f.box(('Concrete', 'b98a55'), .5, 3.6, b.base, .18, .01, .04, b.near)
    n = 62
    for i in range(n+1):
        u = 4.75+i*(16.5-4.75)/n
        f.quad(FRAME, u, u+.035, .4, 2.6, -.04, b.near)
    for y in (.95, 1.25, 2.55):
        f.box(FRAME, 4.7, 16.6, y, y+.05, -.07, -.02, b.near)
    f.postes(white, (4.65, 8.6, 12.6, 16.7, 18.3), .35, 3.0, -.03, .14, b.mid)
    f.tejas(TILE, -.15, W+.1, 3.65, 3.0, -.55, .85, .36)
    for i in range(14):
        f.box(('Concrete', 'f0dca0'), 5+i*.85, 5.07+i*.85, 2.72, 2.8, -.6, -.53, b.near)
    f.box(red, 4.6, W, 3.5, 4.35, -.65, -.5, b.mid, True)
    roof = ('Metal', '6b5d54')
    f.prisma(roof, [(.35, 4.35), (.35, 4.43), (-9, 5.1), (-9, 3.3), (-.6, 4.3)], 4.4, W+.1, b.core)
    for i in range(38):
        u = 4.45+i*(W-4.4)/37
        b.near.tube(('Metal', '544841'), [f.at(u, 4.45, .35), f.at(u, 5.1, -9)], .03, 3)
    f.rotulo(('Concrete', 'dfc48b'), 10.5, 13.9, 3.55, 4.55, .2, .08, ('Concrete', '9a7440'))
    e.muro(white, b.base, 3.1)
    b.front(3).muro(('Concrete', 'cfcac0'), b.base, 3.1)
    w.muro(('Concrete', 'b9b3a6'), b.base, 3.1)
    b.finish(0, units=2)


def amarillo_azul(ref='w383851992'):
    """Six ochre storeys with royal-blue bands and waving balconies over shops."""
    ochre, blue, tan = ('Concrete', 'e0cb92'), ('Concrete', '2468d6'), ('Concrete', 'cfaa5c')
    b = casa(ref, 'Amarillo y azul', [4.2, 3.6]+[3.0]*4, ochre, lift=.15)
    f, c, w = b.front(6), b.front(5), b.front(7)
    W = f.width
    door, shut = ('Concrete', '4a2f24'), ('Metal', '6b4a3c')
    shops = [(.8, 4.6, 'v'), (5.4, 8.2, 's'), (9, 12.6, 'v'), (13.3, 14.9, 'd'), (15.7, 19.3, 'n'), (20, 22.3, 's'), (22.8, 24.6, 'b'),
             (25.4, 28.6, 'n'), (29.3, 31.8, 'm'), (32.6, 35.6, 'n'), (36.5, 39.2, 's'), (39.8, 41.6, 'b'), (42.3, 45.2, 'v'), (46, 50.6, 'g')]
    f.muro(tan, b.base, 4.2, [], [(a, z, 0, 3.0, .6 if k != 'g' else 2.5, DARK) for a, z, k in shops])
    for a, z, k in shops:
        d = -.6
        if k == 'v':
            f.tienda(a, z, 0, 3.0, d, bays=3, frame=STEEL)
        elif k == 'b':
            f.tienda(a, z, 0, 3.0, d, bays=2, frame=FRAME, plinth=WHITE, glass=('Glass', '4b5a5c'))
        elif k == 's':
            f.cortina(a, z, 0, 3.0, d, shut)
        elif k == 'd':
            f.fondo(door, a, z, 0, 3.0, d)
        elif k == 'm':
            f.fondo(('Concrete', 'cbb98f'), a, z, 0, 3.0, d)
            f.rotulo(('Concrete', 'e2e0d8'), a+.3, z-.3, .9, 2.5, d+.02, .05)
        else:
            f.fondo(('Concrete', '231f1d'), a, z, 0, 3.0, d if k == 'n' else -2.5)
            if k == 'n':
                f.box(('Concrete', 'd9d7cf'), z-1.1, z-.3, .8, 2.3, d+.02, d+.06, b.near)
    for a, z, tint in ((15.7, 19.3, '2b2a28'), (32.6, 35.6, '8d2f28'), (.8, 4.6, 'd8d6cf'), (42.3, 45.2, '3b5f8d')):
        f.rotulo(('Concrete', tint), a, z, 3.1, 3.75, .02, .08)
    f.box(('Concrete', 'd7c9a8'), 0, W, b.base, -.02, 0, .9, b.mid)
    # First floor: blue box bays with white windows between ochre bays.
    y = 4.2
    boxes = [(4.5, 9.5), (19.5, 24.5), (31.5, 37.5), (43.5, 50.5)]
    flat = [(.3, 4.35), (9.65, 14.45), (14.6, 19.35), (24.65, 28), (28.15, 31.35), (37.65, 43.35)]
    f.muro(ochre, y, y+3.6, f.vanos([(a, z, y+.9, y+3.1) for a, z in flat], cols=5, rows=3, glass=BLUE, frame=('Metal', 'c4c8c8'), bar=.07), [])
    for i, (a, z) in enumerate(boxes):
        f.box(blue, a, z, y-.1, y+3.5, 0, .9, b.core, True)
        if i % 2:
            f.vanos([(a+.25, z-.25, y+.55, y+3.0)], .93, .02, cols=5, rows=3, glass=('Glass', '6c7f88'), bar=.07)
        else:
            f.vanos([(a+.25, a+2.3, y+2.1, y+3.0)], .93, .02, cols=2, glass=('Glass', '6c7f88'))
    f.box(blue, 0, W, y-.22, y+.05, 0, .35, b.mid, True)
    f.box(blue, 0, W, y+3.35, y+3.9, 0, 1.0, b.core, True)
    # Waving balconies with black rails and ribbed soffits.
    bays = [(.4, 12.6), (13.4, 25.4), (26.2, 38.2), (39, 51.1)]
    for k in range(4):
        y = 7.8+3*k
        wins = [(a+u, a+u+1.9, y+.15, y+2.2) for a, _ in bays for u in (1, 4.9, 8.8)]
        f.muro(ochre, y, y+3.0, f.vanos(wins, cols=3, rows=2, glass=('Glass', '55666d'), frame=FRAME))
        for a, z in bays:
            m = 10
            edge = [(a+(z-a)*i/m, .75+.5*sin(pi*i/m)*(1 if k % 2 else .75)) for i in range(m+1)]
            lo = b.floor+y
            pts = f.plan(*edge)
            if not k:
                for j in range(4):
                    u0, u1 = a-.1+(z-a+.2)*j/4, a-.1+(z-a+.2)*(j+1)/4
                    f.box(blue, u0, u1, y-.45, y+.95, .7 if j % 2 else .45, 1.25 if j % 2 else 1.0, b.mid, True)
                continue
            if k:
                macizo(b.mid, blue, [*f.plan((z, 0), (a, 0)), *pts], lo-.3, lo+.08)
                for i in range(18):
                    u = a+.3+i*(z-a-.6)/17
                    f.box(('Concrete', 'd9c48e'), u, u+.08, y-.46, y-.3, .05, .72, b.near)
            for (u0, d0), (u1, d1) in zip(edge, edge[1:]):
                p, q = f.at(u0, y+1.05, d0-.04), f.at(u1, y+1.05, d1-.04)
                b.near.face(BLACK, q, p, (p[0], p[1], p[2]+.05), (q[0], q[1], q[2]+.05))
                b.near.face(BLACK, (q[0], q[1], q[2]-.9), (p[0], p[1], p[2]-.9), (p[0], p[1], p[2]-.86), (q[0], q[1], q[2]-.86))
                for s in (0, .2, .4, .6, .8):
                    x, v = u0+(u1-u0)*s, d0+(d1-d0)*s-.04
                    f.quad(BLACK, x, x+.025, y+.12, y+1.06, v, b.near)
            f.box(blue if k % 2 else ochre, a-.35, a-.12, y-.3, y+2.72, 0, .8, b.mid, True)
        f.box(ochre, W-.3, W, y-.3, y+2.72, 0, .8, b.mid, True)
    # Corner wing towards the cross lane.
    c.muro(tan, b.base, 4.2, [], [(.8, 4.4, 0, 3.0, .5, DARK), (5.4, 9.8, 0, 3.0, 2.5, DARK)])
    c.cortina(.8, 4.4, 0, 3.0, -.5, shut)
    c.fondo(DARK, 5.4, 9.8, 0, 3.0, -2.5)
    wins = [(u, u+2.2, y+.9, y+2.3) for y in (4.2, 7.8, 10.8, 13.8, 16.8) for u in (1.2, 4.4, 7.4)]
    c.muro(ochre, 4.2, b.height, c.vanos(wins, cols=3, glass=BLUE))
    for y in (4.2, 7.8, 10.8, 13.8, 16.8):
        c.box(blue, 0, c.width, y-.25, y+.1, 0, .3, b.mid, True)
    lado(b, w, 4, slab=blue, glass=BLUE, coolers=2)
    lado(b, 3, 5, slab=blue, glass=BLUE, coolers=1)
    lado(b, 2, 3, slab=blue, glass=BLUE)
    b.finish(.9, blue, units=5)


def salon_blanco(ref='w382553056'):
    """White hall: grey shutters, moulded arches, cornice and a light canopy."""
    white, grey = ('Concrete', 'dedfdb'), ('Concrete', 'b9bfc0')
    b = casa(ref, 'Salón blanco', [3.5, 3.1], white, roof=('Metal', '8d9294'))
    f = b.front(3)
    W = f.width
    f.muro(white, b.base, 3.5, [], [(.3, 2.9, 0, 3.0, .25, GREY), (3.3, 6.0, 0, 3.0, .25, GREY), (6.4, 9.1, 0, 3.0, .25, GREY), (12.6, 13.9, .1, 2.5, .6, DARK)])
    for a, z in ((.3, 2.9), (3.3, 6.0), (6.4, 9.1)):
        f.cortina(a, z, 0, 3.0, -.25, ('Metal', '85898a'))
    f.fondo(('Concrete', '2e2d2d'), 12.6, 13.9, .1, 2.5, -.6)
    f.box(WHITE, 9.5, 12.4, b.base, 3.0, .012, .06, b.mid)
    f.box(('Concrete', '4b4d4f'), 14.0, W, 1.2, 2.2, .02, .2, b.near)
    f.quad(('Concrete', '9da2a3'), 0, W, 3.0, 3.2, .013, b.near)
    f.muro(white, 3.5, 6.6)
    for c in (2.1, 4.9, 7.7, 10.5, 13.0):
        for r, d in ((1.15, .12), (.85, .07)):
            ring = [(c+r*cos(pi*i/8), 4.25+r*.62*sin(pi*i/8)) for i in range(9)]
            for (u0, y0), (u1, y1) in zip(ring, ring[1:]):
                f.shape(WHITE, [(u0, y0), (u1, y1), (u1, y1+.13), (u0, y0+.13)], d, b.near)
                b.near.face(white, f.at(u0, y0+.13, d), f.at(u1, y1+.13, d), f.at(u1, y1+.13, 0), f.at(u0, y0+.13, 0))
        f.box(WHITE, c-1.25, c+1.25, 4.1, 4.24, 0, .12, b.near)
    f.box(WHITE, -.1, W+.1, 5.5, 5.7, 0, .2, b.mid, True)
    f.box(WHITE, -.15, W+.15, 5.7, 5.95, 0, .36, b.mid, True)
    f.box(grey, 0, W, 6.0, 7.9, -.3, .02, b.core, True)
    f.box(WHITE, 8.9, W, 3.2, 3.45, 0, 2.3, b.mid, True)
    navy, s = ('Metal', '2b3550'), .45
    for c in (2.4, 7.6):
        legs = [(c-s, 1.0), (c+s, 1.0), (c+s, 1.9), (c-s, 1.9)]
        for u, d in legs:
            f.box(navy, u-.06, u+.06, -.2, 10.4, d-.06, d+.06, b.mid, True)
        for (u0, d0), (u1, d1) in zip(legs, legs[1:]+legs[:1]):
            for j in range(7):
                y = .1+j*1.47
                b.near.tube(navy, [f.at(u0, y, d0), f.at(u1, y+1.47, d1)], .03, 3)
                b.near.tube(navy, [f.at(u1, y, d1), f.at(u0, y+1.47, d0)], .03, 3)
    f.box(navy, 0, 10, 10.4, 10.62, .9, 2.0, b.mid, True)
    f.postes(FRAME, (9.1, 12.3), b.base, 3.2, 2.15, .12, b.mid)
    f.box(('Concrete', 'c9a99c'), 9, 12.5, b.base, .02, 0, 2.3, b.mid)
    for g in (b.front(0), b.front(2)):
        g.muro(('Concrete', 'd0d1cd'), b.base, 6.6, g.vanos([(4, 5.5, 4.4, 5.3), (9, 10.5, 4.4, 5.3)], cols=2, glass=NIGHT))
    b.finish(.9, grey, units=3)


def torre_blanca(ref='w382553062'):
    """Fifteen storeys: raised glazed shop, billboards, louvred parking, white tower."""
    white, slat, teal = ('Concrete', 'e9eae8'), ('Concrete', '55595b'), ('Glass', '22464e')
    b = casa(ref, 'Torre blanca', [5.3, 3.9]+[3.3]*3, white, roof=('Concrete', '9b9a94'))
    f, c, e, w = b.front(5), b.front(4), b.front(3), b.front(0)
    W, H = f.width, b.height
    # Raised base: shop glazing behind a stepped terrace.
    f.muro(white, b.base, 9.2, [], [(18.8, W-.1, 1.15, 4.0, 1.6, SHADOW), (2, 6.5, 0, 3.4, 1.2, DARK), (8.2, 9, 1.2, 8.4, .5, SHADOW), (12.6, 13.4, 1.2, 8.4, .5, SHADOW)])
    f.tienda(18.8, W-.1, 1.15, 4.0, -1.6, bays=7, glass=teal, frame=('Metal', '3a4b50'))
    f.fondo(('Concrete', '3a3c3d'), 2, 6.5, 0, 3.4, -1.2)
    for u in (8.2, 12.6):
        f.fondo(('Glass', '3f6a74'), u, u+.8, 1.2, 8.4, -.5)
    for k in range(6):
        f.box(('Concrete', '9c9c97' if k % 2 else '8d8d88'), 18.5, W+.4, b.base if k == 5 else 1.15-.19*(k+1), 1.15-.19*k, 0, .6+k*.34, b.mid)
    f.box(('Concrete', '9c9c97'), 18.3, 18.5, b.base, 1.5, 0, 2.3, b.mid, True)
    f.baranda(FRAME, 24.9, 25.0, .4, .9, 1.5, 0)
    f.box(WHITE, 18.5, W, 4.0, 5.3, .02, .3, b.mid, True)
    f.rotulo(('Concrete', 'd99a2b'), 21.2, W-.1, 5.4, 8.75, .05, .22)
    f.rotulo(('Concrete', 'd8cbb8'), 18.6, 21.1, 5.4, 8.75, .05, .22)
    f.shape(('Concrete', 'c4573f'), [(21.0, 5.6), (19.2, 5.6), (18.9, 7.2), (19.9, 8.5), (21.0, 7.9)], .29, b.mid)
    c.muro(white, b.base, 9.2, [], [(.2, 4.6, 1.15, 4.0, .8, SHADOW)])
    c.tienda(.2, 4.6, 1.15, 4.0, -.8, bays=3, glass=teal, frame=('Metal', '3a4b50'))
    c.rotulo(('Concrete', 'b04a4c'), .1, 4.7, 5.4, 8.75, .05, .2)
    macizo(b.mid, ('Concrete', '9c9c97'), [f.at(W+.4, 0, 2.3)[:2], c.at(1.6, 0, 1.9)[:2], c.at(5, 0, 1.9)[:2], c.at(5, 0, 0)[:2], f.at(W, 0, 0)[:2], f.at(W+.4, 0, .1)[:2]], b.floor+b.base, b.floor+1.1)
    c.columna(white, 2.6, b.base, 9.3, 1.5, .55, 16)
    macizo(b.core, white, [f.at(W-9, 0, .3)[:2], f.at(W+1.2, 0, 1.3)[:2], c.at(4.9, 0, 2.2)[:2], e.at(4, 0, .6)[:2], e.at(4, 0, -1)[:2], f.at(W-9, 0, -1)[:2]], b.floor+9.2, b.floor+9.65)
    # Parking decks: louvres behind slanted white slabs, west half blank with slots.
    for k in range(3):
        y = 9.2+3.3*k
        f.muro(white, y, y+3.3, [], [(18.8, W-.1, y+.5, y+3.0, .7, slat)] + [(u, u+.7, y, y+3.3, .4, SHADOW) for u in (4.2, 8.2, 12.6, 15.6)])
        f.fondo(slat, 18.8, W-.1, y+.5, y+3.0, -.7)
        for u in (4.2, 8.2, 12.6, 15.6):
            f.fondo(('Glass', '3f6a74'), u, u+.7, y, y+3.3, -.4)
        for i in range(8):
            f.box(('Metal', '6d7274'), 18.9, W-.2, y+.6+i*.3, y+.68+i*.3, -.4, -.28, b.near)
        b.mid.solid(WHITE, [f.at(u, v-.18, d) for u, v, d in ((W+.3, y+.45, 1.35), (18.2, y+.45, .5), (18.2, y+.45, -.1), (W+.3, y+.45, -.1))],
                    [f.at(u, v, d) for u, v, d in ((W+.3, y+.45, 1.35), (18.2, y+.45, .5), (18.2, y+.45, -.1), (W+.3, y+.45, -.1))])
        f.postes(('Concrete', 'c9cac7'), (23.5, 28.3), y+.5, y+3.0, -.3, .5, b.near)
        c.muro(white, y, y+3.3, [], [(.2, 4.6, y+.5, y+3.0, .6, slat)])
        c.fondo(slat, .2, 4.6, y+.5, y+3.0, -.6)
        c.box(WHITE, -.2, 5, y+.27, y+.45, 0, 1.2, b.mid, True)
    # East side: white wall with glazed slots and a lane opening. West side blank.
    L = e.width
    slots = [(u, u+.9, 9.8, 18.4) for u in (7, 11.5, 16, 20.5, 25)]
    e.muro(white, b.base, H, e.vanos(slots, cols=1, rows=6, glass=('Glass', '3f6a74')), [(9, 15, 0, 3.6, 2.5, DARK)])
    e.fondo(DARK, 9, 15, 0, 3.6, -2.5)
    e.box(('Concrete', 'c9cac7'), 2, 8, b.base, .9, .5, .7, b.mid, True)
    L = w.width
    slots = [(u, u+.55, 6, 18) for u in (6, 14, 22, 30, 37)]
    w.muro(white, b.base, H, w.vanos(slots, cols=1, rows=4, glass=('Glass', '3f6a74')))
    b.finish(1.0, units=2)
    # Ten tower storeys: glazed street face between blank white blades.
    n, S = 10, 3.15
    t = Cuerpo(b, 'Torre blanca alta', f.plan((1, -3), (W-3.5, -3), (W-3.5, -31), (1, -31)), H, [S]*n, white)
    v, l, r, back = caras(t, f)
    M = v.width
    for g, blade in ((v, 5.5), (back, 3)):
        g.quad(white, 0, blade, 0, n*S)
        g.quad(white, g.width-1.2, g.width, 0, n*S)
        g.quad(('Glass', '6f9fb3'), blade, g.width-1.2, 0, n*S, -.35)
        for k in range(n):
            g.box(white, blade, g.width-1.2, k*S-.1, k*S+.35, -.35, -.02 if k % 3 else .25, t.mid)
        g.box(white, blade, g.width-1.2, n*S-.3, n*S, -.35, 0, t.core)
        for side_u, p, q in ((blade, -.35, 0), (g.width-1.2, 0, -.35)):
            t.mid.face(white, g.at(side_u, 0, p), g.at(side_u, 0, q), g.at(side_u, n*S, q), g.at(side_u, n*S, p))
        m = 12
        for j in range(1, m):
            u = blade+(g.width-1.2-blade)*j/m
            g.box(FRAME, u-.035, u+.035, 0, n*S, -.35, -.27, t.near)
    v.quad(('Glass', '3f6a74'), 2.4, 3.1, 1, n*S-1.5, .012, t.core)
    for g in (l, r):
        g.quad(white, 0, g.width, 0, n*S)
        for u in (3.5, 9.5, 18, 24):
            g.quad(('Glass', '47626a'), u, u+.7, 1, n*S-1.5, .012, t.core)
            for k in range(1, n):
                g.box(white, u-.02, u+.72, k*S-.1, k*S+.25, .012, .05, t.near)
        for k in range(n):
            g.quad(('Glass', '47626a'), 13, 15.2, k*S+.9, k*S+2.3, .012, t.mid)
            g.quad(FRAME, 14.07, 14.13, k*S+.9, k*S+2.3, .024, t.near)
    t.finish(1.2, units=3)
    c0 = t.shape.centroid
    t.core.bar(white, (c0.x, c0.y), v.a, 9, 7, t.floor+n*S, t.floor+n*S+4)


FRENTES = (balcones_blancos, cornisas, cristal, chalet, torre_balcones, casa_parque, bandas_rojas, mostaza, azul_blanco,
           salon_oscuro, salmon, franjas_pardas, torre_gris, naranja_rosa, banco_gris, ladrillo, altillo_negro, celosias,
           verde_lima, puesto_mural, cafe_tejas, amarillo_azul, salon_blanco, torre_blanca)


if __name__ == '__main__':
    for build in FRENTES:
        build()
    scene.build('Frentes de Vía Argentina, tramo este', limit=95000)
