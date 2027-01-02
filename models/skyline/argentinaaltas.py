# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo altas · P.H. Vita Bella, P.H. Dali Tower, P.H. Atrium, an unnamed tower and P.H. Vía Argentina.

Mapped: positions, outlines, names and storey tags from OpenStreetMap, with the outlines of two shafts
(building parts inside the lots of Vita Bella and of the unnamed tower). Ground level comes from the shared
terrain. No height is mapped.
Measured on open street panoramas with camera poses solved on mapped corners: roof heights (error 1.6 to
2.3 m), storey pitch and storey rows, window and balcony columns, the core of Vita Bella, the wings, concave
balconies, roof frames and vent rows of Dali, the crown, bowed balconies and stepped south bay of Atrium,
the glazed corners and the parking deck of the unnamed tower, and the slabs, rails, closures, piers and roof
terrace of Vía Argentina (error about 0.1 m along its front).
Estimated: depths of recesses, balconies, hoods, ledges and glazing, the glazing in the shade under the
decks, roof boxes behind the parapets, the base of Vita Bella (37.5) and the lower walls of Atrium, which
trees and neighbours hide, and which storeys carry an air conditioner.
Plain because no photo shows them: the east sides of Vita Bella, Dali and the unnamed tower, the east side
of Atrium except the slab edges that show in profile, most of the south side of Dali, the north side and back of the
deck of the unnamed tower, and the back and rear side walls of Vía Argentina.
The deck of Dali reads 5 to 6 m longer than its outline at both ends; it stops at the outline.
No names, signs or marks are modelled; sign panels are blank.

All heights below are metres of the shared terrain, not metres over the lot.
"""
from math import cos, dist, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Point, Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

from street_fronts import Front, shade
from street_kit import Scene, polygons

scene = Scene(__file__, 1348)

WHITE, PLASTER = ('Concrete', 'e9e6df'), ('Concrete', 'b7b0a5')
ROOF, SOFFIT = ('Concrete', 'a5a29a'), ('Concrete', 'a39b90')
GLASS, NIGHT = ('Glass', '45525a'), ('Glass', '2c353b')
FRAME, RAIL = ('Metal', 'e4e6e2'), ('Metal', '55595a')


def area(ring):
    return sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(ring, ring[1:]+ring[:1]))


class Torre:
    """One lot with its local frame and the three distance parts.

    u runs along the mapped edge i to j, d into the lot. Heights are terrain metres."""
    floor = 0

    def __init__(self, ref, name, i, j):
        foot = scene.data[ref]['points'][:-1]
        self.ref, self.name = ref, name
        self.foot = list(orient(Polygon(foot), -1).exterior.coords)[:-1]
        p, q, c = foot[i], foot[j], Polygon(foot).centroid.coords[0]
        self.w = dist(p, q)
        e = (q[0]-p[0])/self.w, (q[1]-p[1])/self.w
        s = 1 if (c[0]-p[0])*e[1]-(c[1]-p[1])*e[0] > 0 else -1
        self.m = lambda u, d: (p[0]+e[0]*u+e[1]*d*s, p[1]+e[1]*u-e[0]*d*s)
        self.e, self.n = e, (e[1]*s, -e[0]*s)
        self.far = scene.part('Torres', f'{name} · {ref}')
        self.mid = scene.part('Ritmo de fachadas', f'Mid {name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near {name} · {ref}')
        self.base = min(scene.ground(*r) for r in self.foot)-.3
        self.dentro = (self.w/2, 15)
        scene.counts['torres'] += 1

    def cara(self, a, b, dentro=None):
        """Face from a to b in (u, d), in the order the bays were measured."""
        return Cara(self, a, b, dentro or self.dentro)

    def parte(self, ref):
        """Corners of a mapped building part as (u, d) in this frame."""
        (x, z), (ex, ez), (nx, nz) = self.m(0, 0), self.e, self.n
        return [((a-x)*ex+(b-z)*ez, (a-x)*nx+(b-z)*nz) for a, b in scene.data[ref]['points'][:-1]]

    def lado(self, ring, k, back=False):
        """Face over edge k of a ring in (u, d), measured from its first corner, or from the other one."""
        p, q = ring[k], ring[(k+1) % len(ring)]
        w = dist(p, q)
        x, y, n = (p[0]+q[0])/2, (p[1]+q[1])/2, ((q[1]-p[1])/w*.05, (p[0]-q[0])/w*.05)
        inside = (x+n[0], y+n[1])
        if not Polygon(ring).contains(Point(inside)):
            inside = (x-n[0], y-n[1])
        return self.cara(*((q, p) if back else (p, q)), inside)

    def cuerpo(self, color, ring, y0, y1, skip=()):
        """Plain walls over the edges of a ring, except the composed ones."""
        for k in range(len(ring)):
            if k not in skip:
                f = self.lado(ring, k)
                f.quad(color, 0, f.width, y0, y1)

    def suelo(self, u, d):
        return scene.walk_y(*self.m(u, d))

    def plano(self, color, pts, y, up=True, part=None):
        """Horizontal polygon at one height."""
        pts = list(pts)
        if (area(pts) > 0) != up:
            pts.reverse()
        h = self.floor+y
        if len(pts) < 5:
            (part or self.far).face(color, *[(*p, h) for p in pts])
            return
        for poly in polygons(Polygon(pts).buffer(0)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                t = list(tri.exterior.coords)[:3]
                if abs(area(t)) < .004:
                    continue
                if (area(t) > 0) != up:
                    t.reverse()
                (part or self.far).face(color, *[(*p, h) for p in t])

    def muro(self, color, p, q, y0, y1, part=None):
        """Plain wall from the left point to the right point."""
        lo, hi = self.floor+y0, self.floor+y1
        (part or self.far).face(color, (*q, lo), (*p, lo), (*p, hi), (*q, hi))

    def prisma(self, color, ring, y0, y1, top=None, part=None, foot=False):
        """Closed block over a ring."""
        ring = [tuple(p) for p in ring]
        if area(ring) > 0:
            ring.reverse()
        for p, q in zip(ring, ring[1:]+ring[:1]):
            self.muro(color, p, q, y0, y1, part)
        self.plano(top or color, ring, y1, True, part)
        if foot:
            self.plano(color, ring, y0, False, part)

    def pretil(self, color, ring, y, h=1.0, thick=.2, part=None):
        """Parapet on a closed ring, with cap and inner face."""
        part = part or self.far
        shape = orient(Polygon(ring), -1)
        ring = list(shape.exterior.coords)[:-1]
        inner = shape.buffer(-thick, join_style='mitre')
        inside = list(orient(inner, -1).exterior.coords)[:-1]
        for p, q in zip(ring, ring[1:]+ring[:1]):
            self.muro(color, p, q, y, y+h, part)
        if len(inside) == len(ring):
            k = min(range(len(ring)), key=lambda j: dist(inside[j], ring[0]))
            inside = inside[k:]+inside[:k]
            for a, b, c, d in zip(ring, ring[1:]+ring[:1], inside[1:]+inside[:1], inside):
                self.plano(color, (a, b, c, d), y+h, True, self.mid)
                self.muro(color, c, d, y, y+h, self.near)

    def onda(self, color, pts, back, y, h=.78, under=.26, rail=True, ends=(True, True), part=None, soffit=None):
        """Curved balcony: solid parapet along pts, slab back to a line with as many points."""
        part = part or self.far
        lip = []
        for p, b in zip(pts, back):
            s = .14/max(dist(p, b), .2)
            lip.append((p[0]+(b[0]-p[0])*s, p[1]+(b[1]-p[1])*s))
        for i in range(len(pts)-1):
            p, q, a, b, c, d = pts[i], pts[i+1], back[i], back[i+1], lip[i], lip[i+1]
            self.muro(color, p, q, y-under, y+h, part)
            self.plano(color, (p, q, d, c), y+h, True, self.near)
            self.muro(color, d, c, y, y+h, self.near)
            self.plano(soffit or SOFFIT, (p, q, b, a), y-under, False, self.mid)
            self.plano(PLASTER, (c, d, b, a), y, True, self.near)
            if rail:
                self.muro(RAIL, c, d, y+h+.2, y+h+.27, self.near)
                self.muro(RAIL, c, mover(c, d, .05), y+h, y+h+.2, self.near)
        for end, p, b, flip in ((ends[0], pts[0], back[0], 1), (ends[1], pts[-1], back[-1], 0)):
            if end and dist(p, b) > .05:
                self.muro(color, *((b, p) if flip else (p, b)), y-under, y+h, self.mid)


class Lado(Front):
    """Straight face from a left to a right corner as seen from outside."""
    def __init__(self, t, left, right):
        super().__init__(t.far, t.near, right, left, t.floor)
        self.t, self.mid = t, t.mid

    def jambas(self, color, u0, u1, y0, y1, r, d=0):
        part = self.part                                # also far away: a gap here lets the sky through
        for a, b, c in ((u0, d, d-r), (u1, d-r, d)):
            part.face(color, self.at(a, y0, b), self.at(a, y1, b), self.at(a, y1, c), self.at(a, y0, c))

    def vanos(self, u0, u1, ys, wall=WHITE, sill=.9, head=.45, r=.28, glass=GLASS, cols=3, bar=.07,
              trans=None, d=0, frame=FRAME, part=None, sills=True, blinds=.3):
        """Window column: one tall glass recess crossed by a spandrel per storey."""
        y0, y1 = ys[0], ys[-1]
        self.quad(glass, u0, u1, y0, y1, d-r)
        self.jambas(wall, u0, u1, y0, y1, r, d)
        for i, y in enumerate(ys):
            tall = ys[i+1]-y-3.3 if i < len(ys)-1 and ys[i+1]-y > 4 else 0
            lo, hi = y if i == 0 else y-head, y if i == len(ys)-1 else y+sill+tall
            for k in range(cols if i < len(ys)-1 else 0):       # blinds and reflections differ from pane to pane
                if scene.rng.random() < blinds:
                    a, b = u0+(u1-u0)*k/cols, u0+(u1-u0)*(k+1)/cols
                    self.quad((glass[0], shade(glass[1], scene.rng.choice((.8, 1.18, 1.36)))), a, b, hi, ys[i+1]-head, d-r+.05, self.near)
            if hi-lo < .02:
                continue
            self.quad(wall, u0, u1, lo, hi, d, part or self.part)
            if i and sills:
                self.near.face(wall, self.at(u1, lo, d-r), self.at(u0, lo, d-r), self.at(u0, lo, d), self.at(u1, lo, d))
            if i < len(ys)-1 and sills:
                self.near.face(wall, self.at(u0, hi, d-r), self.at(u1, hi, d-r), self.at(u1, hi, d), self.at(u0, hi, d))
        for i in range(cols+1):
            u = min(u1-bar, max(u0, u0+(u1-u0)*i/cols-bar/2))
            self.quad(frame, u, u+bar, y0, y1, d-r+.1, self.near)
        for y in ys[:-1]:                               # bottom and top rail of each window
            self.quad(frame, u0, u1, y+sill, y+sill+.06, d-r+.103, self.near)
        for y in ys[1:]:
            self.quad(frame, u0, u1, y-head-.06, y-head, d-r+.103, self.near)
        if trans:
            for y in ys[:-1]:
                self.quad(frame, u0, u1, y+trans, y+trans+.05, d-r+.106, self.near)

    def hueco(self, u0, u1, ys, depth=1.6, wall=WHITE, back=PLASTER, h=1.0, under=.25, solid=True, glass=NIGHT,
              door=(.15, .75), out=0, front=None, rail=RAIL, part=None):
        """Recessed balcony column: back wall with a tall glazed part, slab and parapet per storey."""
        y0, y1 = ys[0], ys[-1]
        self.quad(back, u0, u1, y0, y1, -depth)
        self.jambas(back, u0, u1, y0, y1, depth)
        w = u1-u0
        self.quad(glass, u0+w*door[0], u0+w*door[1], y0, y1, -depth+.04, self.mid)
        for k in (0, .5, 1):
            u = u0+w*(door[0]+(door[1]-door[0])*k)
            self.quad(FRAME, u-.04, u+.04, y0, y1, -depth+.08, self.near)
        front = front or wall
        for i, y in enumerate(ys):
            tall = max(0, y-ys[i-1]-3.6) if i else 0
            lo, hi = y if i == 0 else y-under-tall, y+h if solid and i < len(ys)-1 else y
            if hi-lo > .02:
                if out:
                    self.box(front, u0, u1, lo, hi, out-.12, out, part or self.part, True)
                    for u, v in ((u0, u0+.1), (u1-.1, u1)):
                        self.box(front, u, v, lo, hi, 0, out-.12, self.near, True)
                else:
                    self.quad(front, u0, u1, lo, hi, 0, part or self.part)
            if i:
                self.mid.face(back, self.at(u1, y-under, -depth), self.at(u0, y-under, -depth),
                              self.at(u0, y-under, out), self.at(u1, y-under, out))
            if i < len(ys)-1:
                self.near.face(back, self.at(u0, y, -depth), self.at(u1, y, -depth), self.at(u1, y, out), self.at(u0, y, out))
                if not solid:
                    self.quad(rail, u0, u1, y+h-.06, y+h, out-.05, self.near)
                    self.quad(rail, u0, u1, y+h*.5, y+h*.5+.04, out-.05, self.near)
                    n = max(2, round(w/.9))
                    for k in range(n+1):
                        u = u0+(w-.05)*k/n
                        self.quad(rail, u, u+.05, y, y+h, out-.045, self.near)

    def puntos(self, u0, u1, ys, lo=1.3, hi=2.1, ledge=None, glass=NIGHT, frame=None, d=0):
        """Small window per storey with its frame or ledge standing proud of the wall."""
        for y in ys:
            self.quad(glass, u0, u1, y+lo, y+hi, d+.06, self.mid)
            if frame:
                for a, b, c, e in ((u0-.08, u1+.08, lo-.08, lo), (u0-.08, u1+.08, hi, hi+.08),
                                   (u0-.08, u0, lo, hi), (u1, u1+.08, lo, hi)):
                    self.quad(frame, a, b, y+c, y+e, d+.09, self.near)
            if ledge:
                self.box(ledge, u0-.1, u1+.1, y+lo-.14, y+lo, d, d+.35, self.near)

    def fachada(self, y0, y1, wall, bays=()):
        """Full-height wall with the tall openings (u0, u1) left free."""
        u = 0
        for a, b in [*sorted(b[:2] for b in bays), (self.width, self.width)]:
            if a-u > .01:
                self.quad(wall, u, a, y0, y1)
            u = b



def mover(p, q, s):
    """Point s metres from p towards q."""
    k = s/dist(p, q)
    return p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k


class Vuelta:
    """Part proxy for a face measured from right to left: keeps the winding outward."""
    def __init__(self, part):
        self.part = part

    def face(self, color, *points, uv=None):
        self.part.face(color, *reversed(points))


class Cara(Lado):
    """Straight face in the order of measurement. u = 0 may be the right end."""
    def __init__(self, t, a, b, dentro):
        p, q, c = t.m(*a), t.m(*b), t.m(*dentro)
        self.flip = -(q[1]-p[1])*(c[0]-p[0])+(q[0]-p[0])*(c[1]-p[1]) > 0
        super().__init__(t, *((q, p) if self.flip else (p, q)))
        if self.flip:
            self.part, self.near, self.mid = Vuelta(t.far), Vuelta(t.near), Vuelta(t.mid)

    def at(self, u, y, d=0):
        return super().at(self.width-u if self.flip else u, y, d)


def pano(f, ys, top, color, bays=(), y0=None):
    """One wall with its columns. bays as (kind, u0, u1, options); v is a window column, h a recess."""
    low = ys[0] if y0 is None else y0
    cut = [b for b in bays if b[0] in 'vh']
    f.fachada(low, top, color, [b[1:3] for b in cut])
    for kind, a, b, *o in bays:
        o = dict(o[0]) if o else {}
        use = ys[slice(o.pop('desde', 0), o.pop('hasta', len(ys)))]
        if kind == 'v':
            f.vanos(a, b, use, o.pop('wall', color), **o)
        elif kind == 'h':
            f.hueco(a, b, use, o.pop('depth', 1.5), o.pop('wall', color), **o)
        if kind in 'vh':
            for lo, hi in ((low, use[0]), (use[-1], top)):
                if hi-lo > .01:
                    f.quad(color, a, b, lo, hi)


def pisos(y0, y1, n):
    return [y0+(y1-y0)*k/n for k in range(n+1)]


def aires(f, u, ys, d=0, rate=1.0):
    """Condensers on their ledges. Which storeys have one is estimated."""
    for y in ys:
        if scene.rng.random() < rate:
            f.box(('Metal', 'd3d4cf'), u, u+.8, y, y+.55, d+.06, d+.42, f.near, True)
            f.quad(('Metal', '565b5c'), u+.1, u+.52, y+.07, y+.48, d+.43, f.near)


def vidriera(f, u0, u1, y0, y1, d, glass=NIGHT, step=1.4, rows=(2.3,), frame=('Metal', 'b4b8b8'), part=None, bar=.07):
    """Shop glazing: one pane plane, uprights and transoms, some lighter panes."""
    f.quad(glass, u0, u1, y0, y1, d, part or f.part)
    n = max(1, round((u1-u0)/step))
    for i in range(n+1):
        u = u0+(u1-u0-bar)*i/n
        f.box(frame, u, u+bar, y0, y1, d, d+.08, f.near)
    for r in (*rows, y1-y0-bar):
        f.box(frame, u0, u1, y0+r, y0+r+bar, d, d+.07, f.near)
    for i in range(n):
        if scene.rng.random() < .5:
            f.quad((glass[0], shade(glass[1], scene.rng.choice((1.25, 1.5, 1.8)))), u0+(u1-u0)*i/n+.09, u0+(u1-u0)*(i+1)/n-.03, y0+.1, y0+rows[0]-.05, d+.02, f.near)


def bloque(t, color, ring, y0, y1, top=ROOF, part=None, foot=False):
    t.prisma(color, [t.m(*p) for p in ring], y0, y1, top, part, foot)


def cara(t, ring, k, ys, top, color, bays=(), low=None, back=False):
    """One mapped edge with its columns; what has no column is plain wall."""
    f = t.lado(ring, k, back)
    full = []
    for kind, a, b, *o in bays:
        o = dict(o[0]) if o else {}
        if kind in 'vh':
            o['part'] = f.part if o.get('part') == 'far' else o.get('part', f.mid)   # 'far': spandrels at every distance
        full.append((kind, a, b, o))
    pano(f, ys, top, color, full, low)
    return f


def pretiles(t, ring, y, color, h=.9):
    t.pretil(color, [t.m(*p) for p in ring], y, h)


def taco(part, color, lo, hi, foot=True):
    """Block between two rings of (x, z, height), wound outwards."""
    if area([p[:2] for p in lo]) < 0:
        lo, hi = lo[::-1], hi[::-1]
    part.solid(color, lo, hi, foot)


def shade_(c):
    return c[0], shade(c[1], .72)


def hoods(f, u0, u1, ys, lo, hi, color, glass=NIGHT, out=.22, sill=True):
    """Plain window per storey under a small concrete hood."""
    for y in ys:
        f.quad(glass, u0, u1, y+lo, y+hi, .05)
        f.quad(shade_(glass), u0-.16, u1+.16, y+hi-.3, y+hi, .065, f.mid)
        f.box(color, u0-.2, u1+.2, y+hi, y+hi+.1, 0, out, f.near)
        f.quad(FRAME, (u0+u1)/2-.025, (u0+u1)/2+.025, y+lo, y+hi, .08, f.near)
        if sill:
            f.box(color, u0-.05, u1+.05, y+lo-.07, y+lo, 0, .09, f.near)


def vita():
    """White slab with two stepped ends: blue glass and rounded balconies on the west, small windows along the sides."""
    t = Torre('w1348382998', 'P.H. Vita Bella', 3, 2)
    L, S = t.parte(t.ref), t.parte('w1348383000')
    wall, stone = ('Concrete', 'ecebe6'), ('Concrete', 'c4bfb7')
    blue, dark = ('Glass', '5584b4'), ('Glass', '3a444d')
    low, top = 37.5, 91.6
    ys = pisos(low, 91.0, 18)
    low -= .06                                                 # the base stops just under the first floor
    bloque(t, ('Concrete', 'd3d0c8'), L, t.base, low)          # base: no photo shows it, kept plain

    def rows(f, cols):
        for u, w, a, b in cols:
            hoods(f, u-w/2, u+w/2, ys[:16], a, b, wall, dark)
            hoods(f, u-w/2, u+w/2, ys[16:17], a+.35, b, wall, dark)      # smaller windows in the last but one storey
            hoods(f, u-w/2, u+w/2, ys[17:18], a, b, wall, dark)

    small, tall = (.75, 1.35, 2.3), (.85, .95, 2.35)
    f = cara(t, S, 0, ys, top, wall, (), low)                  # south side
    rows(f, [(1.35, *tall), (3.9, *tall), (7.1, *small), (19.9, *small), (22.6, *tall), (25.4, *tall)])
    for a, b in ((7.6, 8.2), (15.0, 19.0)):                    # grey joints beside the blank shaft
        f.quad(('Concrete', 'b3b1ab'), a, b, low, top, .02, f.mid)
    for y in ys[:-1]:                                          # narrow dark openings in both joints
        f.quad(NIGHT, 7.72, 8.02, y+.7, y+2.4, .05, f.mid)
        f.quad(NIGHT, 15.1, 15.5, y+.3, y+2.6, .05, f.mid)
    core = [f.at(u, 0, d)[:2] for u, d in ((8.2, 1.5), (15.0, 1.5), (15.0, -7.5), (8.2, -7.5))]
    t.prisma(wall, core, low, 95.0, ROOF)
    for v in pisos(low, 95, 9)[1:-1]:
        f.quad(('Concrete', 'd6d3cb'), 8.25, 14.95, v, v+.04, 1.52, f.near)
    tank = t.lado(S, 0)
    t.prisma(wall, [tank.at(u, 0, d)[:2] for u, d in ((8.2, -7.4), (13.4, -7.4), (13.4, -12.6), (8.2, -12.6))], 91.0, 94.6, ROOF)
    f = cara(t, S, 4, ys, top, wall, [('h', 7.85, 12.45, dict(depth=1.5, h=.62, back=('Concrete', 'aab0b3'), glass=NIGHT, door=(.2, .5), front=('Concrete', 'd6d6d2')))], low)
    rows(f, [(1.3, *tall), (4.2, *tall), (6.95, *small), (13.5, *small), (16.45, *tall), (19.45, *tall)])
    for y in ys[:-1]:                                          # door at the west end of each recess, condenser beside it
        f.quad(NIGHT, 11.3, 12.2, y+.02, y+2.25, -1.44, f.mid)
        f.quad(FRAME, 11.72, 11.77, y+.02, y+2.25, -1.4, f.near)
    aires(f, 10.3, [y+.02 for y in ys[:-1]], -1.45, .6)
    # West ends. Edge 7 runs from the recessed step to the south corner; edge 5 from the north corner to the step.
    for k, a, b, tiny, lip in ((7, 1.35, 4.1, 5.95, (.25, 4.5)), (5, 3.0, 5.35, 1.15, (2.35, 6.3))):
        f = t.lado(S, k)
        floors = [*ys[:15], ys[16], ys[18]]                    # the last four storeys are two double-height homes
        pano(f, ys[:15], ys[14], wall, [('v', a, b, dict(sill=.28, head=.42, r=.16, glass=('Glass', '456488'), cols=4, trans=2.05, blinds=.4, part=f.part))], low)
        tall_ = [(a, b, ys[14]+.28, ys[16]-.45), (a, b, ys[16]+.28, ys[18]-.5)]
        f.wall(wall, 0, f.width, ys[14], top, tall_, 0, .16, part=f.part)
        for _, _, lo, hi in tall_:
            f.quad(blue, a, b, lo, hi, -.16)
            for i in range(5):
                f.quad(FRAME, a+(b-a-.07)*i/4, a+(b-a-.07)*i/4+.07, lo, hi, -.1, f.near)
            for v in (lo, lo+1.05, lo+2.5, hi-.07):
                f.quad(FRAME, a, b, v, v+.07, -.095, f.near)
            f.quad(('Glass', '3f6a98'), a+.1, b-.1, lo+.1, lo+1.0, -.13, f.near)
        for y in ys[:-1]:
            f.quad(dark, tiny-.17, tiny+.17, y+1.0, y+2.4, .03, f.mid)
            f.box(wall, tiny-.27, tiny+.27, y+2.4, y+2.48, 0, .12, f.near)
        w = f.width
        for y in floors[:-1]:
            a0, b0 = f.at(lip[0], 0, 0)[:2], f.at(lip[1], 0, 0)[:2]
            pts = [f.at(lip[0]+(lip[1]-lip[0])*v, 0, d)[:2] for v, d in ((0, .55), (.1, .92), (.3, 1.12), (.5, 1.18), (.7, 1.12), (.9, .92), (1, .55))]
            back = [(a0[0]+(b0[0]-a0[0])*v, a0[1]+(b0[1]-a0[1])*v) for v in (0, .1, .3, .5, .7, .9, 1)]
            if f.flip:
                pts, back = pts[::-1], back[::-1]
            t.onda(stone, pts, back, y, .62, .3, True, part=t.mid, soffit=stone)
    t.cuerpo(wall, S, low, top, (0, 4, 5, 7))
    t.plano(ROOF, [t.m(*p) for p in S], 91.0)
    pretiles(t, S, 91.0, wall, .6)


def dali():
    """Two pale wings with triangular sunshades and a concave stack of balconies, over a blank parking deck."""
    t = Torre('w1348383003', 'P.H. Dali Tower', 10, 5)
    L = t.parte(t.ref)
    pale, cream, grey = ('Concrete', 'c3cbd1'), ('Concrete', 'decfab'), ('Concrete', '9ba1a3')
    deckc, white, teal = ('Concrete', 'bcc8d1'), ('Concrete', 'dcdedd'), ('Glass', '6fa9a4')
    dark = ('Glass', '38444a')
    deck, top, rear = 46.2, 86.3, 83.7
    ys = pisos(47.0, top, 15)

    P = L[:5]+[L[5], L[10]]+L[11:]                             # the deck closes the notch between the wings
    bloque(t, deckc, P, t.base, deck, ('Concrete', 'a9aeb0'))
    w = t.cara(P[6], P[5])
    for i, y in enumerate((43.5, 40.8, 38.1, 35.4)):
        for u in (.6, 4.7, 8.9, 13.1):                         # rows of long vents
            w.quad(('Concrete', '5f676d'), u, u+2.1, y, y+.32, .03, w.mid)
            w.box(deckc, u-.06, u+2.16, y-.07, y, 0, .08, w.near)
            for v in range(1, 5):
                w.quad(deckc, u+2.1*v/5-.03, u+2.1*v/5+.03, y, y+.32, .05, w.near)
    for y in (42.3, 39.6, 36.9, 34.2):
        w.quad(('Concrete', 'a3afb8'), 0, w.width, y, y+.03, .015, w.near)

    # Wings. Distances run from the outer corner of each wing to the middle of the front.
    for k, back in ((9, False), (5, True)):
        a, b = (L[10], L[9]) if k == 9 else (L[5], L[6])
        f = t.cara(a, b)
        pano(f, ys, top, pale, [('v', .12, 1.75, dict(sill=.75, head=.4, r=.16, glass=teal, cols=3, blinds=.45, part=f.part))])
        f.wall(pale, 0, f.width, deck, ys[0], [(.5, f.width-.4, deck+.05, 46.9)], 0, .7, part=f.part)
        f.quad(NIGHT, .5, f.width-.4, deck+.05, 46.9, -.7)
        for y in ys[:-1]:
            f.quad(teal if scene.rng.random() < .6 else dark, 2.35, 3.4, y+.85, y+2.05, .03, f.mid)
            for v in (2.35, 2.85, 3.36):
                f.quad(FRAME, v, v+.045, y+.85, y+2.05, .06, f.near)
            # pointed sunshade over the small window
            lo = [f.at(u, y+2.12, d) for u, d in ((1.45, 0), (4.1, 0), (2.05, 1.0))]
            hi = [f.at(u, y+2.26, d) for u, d in ((1.45, 0), (4.1, 0), (2.05, 1.0))]
            taco(t.mid, white, lo, hi)
        g = t.cara(a, L[11] if k == 9 else L[4])
        g.quad(pale, 0, g.width, deck, top)
        # raised corner, then a glass screen inside an open frame on the roof
        q = [f.at(u, 0, d)[:2] for u, d in ((0, 0), (1.5, 0), (1.5, -2.9), (0, -2.9))]
        t.prisma(pale, q, top, top+.75, ROOF)
        p1, p2, p3 = f.at(1.56, 0, 0)[:2], f.at(4.55, 0, 0)[:2], f.at(1.56, 0, -2.9)[:2]
        for (x0, z0), (x1, z1), n in ((p1, p2, 4), (p1, p3, 3)):
            w, e = dist((x0, z0), (x1, z1)), ((x1-x0)/dist((x0, z0), (x1, z1)), (z1-z0)/dist((x0, z0), (x1, z1)))
            at = lambda v: (x0+e[0]*v, z0+e[1]*v)
            for p_, q_ in ((at(.12), at(w-.12)), (at(w-.12), at(.12))):
                t.muro(('Glass', 'a9cdca'), p_, q_, top+.1, top+1.3)
            for v in (.12, w-.12):
                t.far.bar(white, at(v), e, .24, .24, top, top+2.2)
            t.far.bar(white, at(w/2), e, w, .26, top+1.96, top+2.2)
            t.mid.bar(white, at(w/2), e, w, .1, top+1.3, top+1.4)
            for i in range(1, n):
                t.near.bar(white, at(w*i/n), e, .07, .1, top+.1, top+1.3)
    # Returns of the wings towards the recess, and the recess itself.
    for k, back in ((8, False), (6, False)):
        g = t.lado(L, k)
        g.quad(pale, 0, g.width, deck, top)
    a, b = L[8], L[7]
    f = t.cara(a, b)                                           # u runs from the north wing to the south wing
    W = f.width
    low = 84.0
    f.quad(pale, 0, 1.45, deck, low+.6)
    f.quad(pale, W-1.45, W, deck, low+.6)
    f.quad(NIGHT, 1.45, W-1.45, deck, low+.6, -1.9)
    f.jambas(pale, 1.45, W-1.45, deck, low+.6, 1.9)
    for v in (1.7, 3.4, W-3.5, W-1.8):
        f.quad(FRAME, v, v+.07, deck, low, -1.85, f.near)
    f.box(white, W/2-.11, W/2+.11, deck, low, -.75, -.5, f.mid, True)
    levels = [y for y in ys[:-1]]
    for i, y in enumerate(levels):
        for u0 in (.2, W-1.3):                                 # one window on each side of the balconies
            f.quad(teal if scene.rng.random() < (.8 if u0 < 1 else .2) else ('Glass', '557384') if u0 > 1 else dark, u0, u0+1.1, y+.75, y+2.1, .03, f.mid)
            f.quad(FRAME, u0+.53, u0+.58, y+.75, y+2.1, .06, f.near)
            f.box(white, u0-.15, u0+1.25, y+2.12, y+2.24, 0, .5, f.mid)
            f.box(pale, u0-.12, u0+1.22, y+.3, y+.62, 0, .3, f.near)
        if i == 14:
            continue
        n = 6
        pts = [f.at(1.45+(W-2.9)*k/n, 0, .95-.8*sin(pi*k/n))[:2] for k in range(n+1)]
        back = [f.at(1.45+(W-2.9)*k/n, 0, -1.85)[:2] for k in range(n+1)]
        for k in range(n):
            p, q, c, d = pts[k], pts[k+1], back[k], back[k+1]
            t.muro(white, p, q, y-.22, y+.12)
            t.plano(('Concrete', 'b9bab8'), (p, q, d, c), y-.22, False, t.mid)
            t.plano(PLASTER, (p, q, d, c), y+.02, True, t.near)
            t.muro(('Glass', 'a9bcc4'), p, q, y+.12, y+.95)
            t.muro(white, p, q, y+.93, y+1.03, t.mid)
            for s in (.02,):                                   # white uprights of the parapet
                a_, b_ = mover(p, q, dist(p, q)*s), mover(p, q, dist(p, q)*s+.16)
                t.near.bar(white, ((a_[0]+b_[0])/2, (a_[1]+b_[1])/2), ((q[0]-p[0])/dist(p, q), (q[1]-p[1])/dist(p, q)), .16, .1, y+.1, y+.95)
        for e, s in ((0, 0), (n, 1)):
            q = (back[e], pts[e]) if s == 0 else (pts[e], back[e])
            t.muro(white, *q, y-.22, y+.95, t.near)
    n = 6                                                      # concave roof slab over the balconies
    pts = [f.at(.9+(W-1.8)*k/n, 0, 1.5-1.0*sin(pi*k/n))[:2] for k in range(n+1)]
    for k in range(n):
        p, q = pts[k], pts[k+1]
        c, d = [f.at(.9+(W-1.8)*(k+j)/n, 0, -1.9)[:2] for j in (0, 1)]
        t.muro(pale, p, q, low-.3, low+.6)
        t.plano(('Concrete', '7c8082'), (p, q, d, c), low-.3, False, t.mid)
        t.plano(ROOF, (p, q, d, c), low+.6, True)
        t.muro(('Glass', '9fc4c2'), mover(p, q, .03), q, low+.6, low+1.5, t.mid)
    f.quad(pale, 0, W, low+.6, top, -1.95)
    f.box(pale, -.02, 1.3, low+.6, low+1.7, -.6, .0, f.mid)
    f.box(pale, W-1.3, W+.02, low+.6, low+1.7, -.6, .0, f.mid)

    # North side: cream panels, grey recesses with windows, air conditioners on ledges, a lower rear part.
    g = t.lado(L, 11)
    g.quad(cream, 0, g.width, deck, top)
    for y in ys[:-1]:                                          # ledges with condensers in the step behind the wing
        g.box(('Concrete', 'd9cba9'), .05, g.width, y+.25, y+.42, 0, .6, g.mid)
        g.quad(NIGHT, .3, g.width-.25, y+.95, y+1.95, .03, g.mid)
    aires(g, .25, [y+.42 for y in ys[:-1]], 0, .8)
    rec = dict(sill=.85, head=.5, r=.35, glass=teal, cols=3, blinds=.55)
    f = cara(t, L, 12, ys, top, cream, [('v', 4.3, 7.9, dict(rec, wall=grey))], deck)
    f.puntos(1.3, 1.9, ys[:-1], 1.25, 1.85, frame=cream)
    for u in (8.9, 12.3):
        for v in (0, 1.15):
            f.puntos(u+v, u+v+.85, ys[:-1], .9, 2.1, frame=cream)
    f.box(grey, 4.15, 4.3, deck, top, 0, .06, f.near)
    aires(f, 5.0, [y-.05 for y in ys[:-1]], .0, .8)
    for y in ys[:-1]:
        f.box(grey, 4.7, 6.2, y-.17, y-.05, 0, .55, f.near)
    t.lado(L, 13).quad(cream, 0, t.lado(L, 13).width, deck, top)
    back_ = ys[:-1]
    f = cara(t, L, 14, back_, rear, cream, [('v', .25, 4.2, dict(rec, wall=grey, cols=4, r=.3))], deck)
    f.puntos(5.9, 6.4, back_[:-1], 1.25, 1.8, frame=cream)
    f.puntos(7.7, 8.2, back_[:-1], 1.25, 1.8, frame=cream)
    for y in back_[:-1]:
        f.box(grey, 1.6, 3.0, y-.17, y-.05, 0, .5, f.near)
    aires(f, 1.9, [y-.05 for y in back_[:-1]], .0, .6)
    # East side and most of the south side: no photo, plain.
    f = t.lado(L, 15)
    f.quad(('Concrete', 'd2c5a6'), 0, f.width, deck, rear)
    f = t.lado(L, 0)
    f.quad(cream, 0, f.width, deck, rear)
    t.lado(L, 1).quad(cream, 0, t.lado(L, 1).width, deck, top)
    f = t.lado(L, 2, True)
    f.quad(cream, 0, f.width, deck, top)
    for y in ys[:-1]:
        f.box(('Concrete', 'd0c3a6'), .1, 1.5, y+.3, y+.42, 0, .5, f.near)
    f.puntos(.35, 1.25, ys[:-1], .95, 2.05, frame=cream)
    f.puntos(4.6, 5.3, ys[:-1], 1.1, 2.0, frame=cream)
    aires(f, .4, [y+.42 for y in ys[:-1]], .0, .8)
    t.lado(L, 3).quad(cream, 0, t.lado(L, 3).width, deck, top)
    main = [L[1], L[2], L[3], L[4], L[5], L[6], L[7], L[8], L[9], L[10], L[11], L[12], L[13], L[14]]
    tail = [L[0], L[1], L[14], L[15]]
    roofs = [main[:6]+[t_ for t_ in ((L[7][0]-1.45, 3.9), (L[8][0]+1.45, 3.9))]+main[8:]]
    t.plano(ROOF, [t.m(*p) for p in roofs[0]], top)
    t.plano(ROOF, [t.m(*p) for p in tail], rear)
    t.muro(cream, t.m(*L[1]), t.m(*L[14]), rear, top)
    for ring, y, c in ((tail, rear, cream),):
        pretiles(t, ring, y, c, .5)
    for p, q, c in ((L[2], L[3], cream), (L[12], L[13], cream), (L[1], L[14], cream)):
        g = t.cara(p, q)
        g.box(c, 0, g.width, top, top+.55, -.2, 0, g.mid, True)
    bloque(t, WHITE, [(-.6, 11.0), (4.0, 11.0), (4.0, 15.2), (-.6, 15.2)], top, top+2.3)
    f = t.cara((-.9, 10.7), (-.9, 15.5))
    f.box(WHITE, 0, 4.8, top+2.3, top+2.52, -5.2, 0, f.mid, True)


def atrium():
    """White slab with a bowed west end under a heavy crown, a stepped south bay and a round stair head."""
    t = Torre('w1282249309', 'P.H. Atrium', 0, 1)
    L = t.parte(t.ref)
    wall, beige, tan = ('Concrete', 'ebe9e3'), ('Concrete', 'd0cabf'), ('Concrete', 'cdc2b3')
    dark = ('Glass', '4b5159')
    roof, crown = 82.3, 83.3
    ys = pisos(39.25, roof, 15)
    low = t.base
    q0 = (-.18, 5.95)
    ring = [L[0], L[1], L[2], L[3], L[4], L[5], L[6], L[7], L[8], L[9], (1.35, 9.35), q0]
    R = len(ring)
    big = dict(sill=.45, head=.44, r=.16, glass=dark, cols=1, trans=.95, blinds=.45, part='far', frame=('Metal', '8b9196'))
    small = dict(sill=.95, head=.55, r=.14, glass=dark, cols=2, blinds=.3, frame=('Metal', 'c8cbc9'), part='far')

    f = cara(t, ring, R-1, ys, roof, wall, [('v', 3.3, 5.4, big), ('v', .65, 2.4, big)], low, True)
    # Bowed balconies between the large windows and the south corner.
    a, b = q0, (1.35, 9.35)
    f = t.cara(a, b)
    W = f.width
    f.quad(wall, 0, W, low, ys[0])
    f.quad(('Concrete', '9b948a'), 0, W, ys[0], roof, -1.5)
    f.jambas(wall, 0, W, ys[0], roof, 1.5)
    f.quad(NIGHT, .5, 2.6, ys[0], roof, -1.45, f.mid)
    for v in (.5, 1.5, 2.55):
        f.quad(FRAME, v, v+.06, ys[0], roof, -1.4, f.near)
    n = 6
    for i, y in enumerate(ys[:-1]):
        pts = [f.at(W*k/n, 0, .12+.78*sin(pi*k/n))[:2] for k in range(n+1)]
        back = [f.at(W*k/n, 0, -1.45)[:2] for k in range(n+1)]
        last = i == 14
        if last:                                               # closed up to the crown
            t.onda(beige, pts, back, y, 2.7, .32, False, (True, True), t.far, ('Concrete', 'b3aca0'))
            continue
        t.onda(beige, pts[2:], back[2:], y, 1.0, .32, True, (True, True), t.far, ('Concrete', 'b3aca0'))
        t.onda(beige, pts[:3], back[:3], y, .1, .32, False, (True, False), t.far, ('Concrete', 'b3aca0'))
        for p_, q_ in zip(pts[:2], pts[1:3]):                  # the north third only has a rail
            for v in (.35, .62, .95):
                t.muro(RAIL, p_, q_, y+v, y+v+.05, t.near)
        f.box(('Metal', 'd3d4cf'), .1, .5, y+1.6, y+2.15, -1.4, -.5, f.near, True)
        f.quad(('Metal', '565b5c'), .14, .46, y+1.68, y+2.05, -.48, f.near)
    f = cara(t, ring, 9, ys, roof, wall, [('v', .25, 1.5, dict(big, hasta=15))], low)

    # South side, from the west corner: wall, stepped bay, curved link, long wall.
    f = cara(t, ring, 8, ys, roof, wall, [('v', 5.9, 7.15, small), ('v', 7.35, 8.6, small)], low, True)
    f.quad(('Concrete', 'bdbbb5'), 2.55, 2.58, low, roof, .012, f.near)
    for u, rate in ((3.4, .35), (6.2, .4)):
        aires(f, u, ys[:-1], 0, rate)
    for y in ys[1:-1]:
        f.box(wall, 5.8, 8.7, y-.5, y-.4, 0, .2, f.near)
    bay = 80.3                                                 # the stepped bay ends one storey lower
    f = cara(t, ring, 7, ys[:-1], bay, wall, [('v', 3.6, 5.1, small)], low, True)
    f = cara(t, ring, 6, ys[:-1], bay, wall, [('v', .12, 1.55, small), ('v', 8.15, 9.5, small)], low, True)
    for a_, b_, c in ((3.5, 6.35, tan),):
        f.box(c, a_, b_, low, bay+.25, 0, .3, f.part, True)
        for y in ys[:-2]:                                      # round openings of the stair
            m = [f.at(4.9+.27*cos(pi*k/4), y+1.5+.27*sin(pi*k/4), .32) for k in range(8)]
            f.mid.face(NIGHT, *m[::-1])
            m = [f.at(4.9+.34*cos(pi*k/4), y+1.5+.34*sin(pi*k/4), .31) for k in range(8)]
            f.near.face(('Concrete', '9f9382'), *m[::-1])
    aires(f, 2.2, ys[:-2], 0, .6)
    aires(f, .3, ys[1:-2], 0, .7)
    aires(f, 7.0, ys[:-2], 0, .5)
    for y in ys[1:-2]:                                         # rounded ledge under the corner window
        m = [(8.05, 0), (8.05, .5), (8.4, .75), (9.2, .75), (9.8, .5), (9.8, 0)]
        t.mid.solid(beige, [f.at(u, y+.35, d) for u, d in m][::-1], [f.at(u, y+.5, d) for u, d in m][::-1])
    for k in (5, 4, 3):
        g = t.lado(ring, k, True)
        g.quad(wall, 0, g.width, low, bay if k == 5 else roof)
    f = cara(t, ring, 2, ys[:-1], roof, wall, [('v', 1.3, 2.6, small), ('v', 2.85, 4.15, small), ('v', 6.15, 7.5, dict(small, wall=tan)), ('v', 9.3, 10.75, small)], low, True)
    for u0, u1 in ((5.15, 6.15), (7.5, 8.3)):                  # tan panel around one window column, between two fins
        f.quad(tan, u0, u1, low, roof, .05)
    for u in (5.0, 8.3):
        f.box(tan, u, u+.18, low, roof, 0, .35, f.part, True)
    for u in (.9, 2.3, 3.7):                                   # three round openings in the last storey
        m = [f.at(u+.25*cos(pi*k/4), ys[14]+1.5+.25*sin(pi*k/4), .03) for k in range(8)]
        f.mid.face(NIGHT, *m[::-1])
    f.quad(dark, 6.2, 7.45, ys[14]+.95, ys[14]+2.3, .03, f.mid)
    f.quad(NIGHT, 9.1, 11.4, ys[14]+.5, ys[14]+2.3, .03, f.mid)
    for u, rate in ((1.6, .8), (6.3, .7), (9.0, .65)):
        aires(f, u, [y+.05 for y in ys[:-2]], 0, rate)
    # East end: only the edges of its balconies show, past the south corner.
    f = t.lado(ring, 1, True)
    f.quad(wall, 0, f.width, low, roof)
    for y in ys[1:13]:
        m = [(0.05, 0), (.3, .75), (1.2, 1.05), (2.6, 1.05), (3.3, .7), (3.5, 0)]
        t.mid.solid(wall, [f.at(u, y-.2, d) for u, d in m][::-1], [f.at(u, y+.25, d) for u, d in m][::-1])
        for (a_, c_), (b_, d_) in zip(m, m[1:]):               # open rail on the slab edge
            q = f.at(a_, 0, max(0, c_-.05))[:2], f.at(b_, 0, max(0, d_-.05))[:2]
            t.muro(RAIL, *q, y+.9, y+.95, t.near)
            t.muro(RAIL, *q[::-1], y+.9, y+.95, t.near)
    # North side: one window column by the west corner, a deep slot, a second part with small windows.
    f = cara(t, ring, 0, ys, roof, wall, [('h', 10.6, 12.6, dict(depth=1.6, wall=('Concrete', 'a69d90'), back=('Concrete', '6d675f'), h=.9)),
                                          ], low)
    for u in (1.9, 8.2, 14.2, 18.6):
        hoods(f, u-.4, u+.4, ys[:-1], 1.0, 2.1, wall, NIGHT, .15)

    # Roofs: crown slab, stepped parapets, round stair head.
    south = [(12.1, 12.7), (22.9, 12.7), L[5], L[6], L[7]]     # roof of the lower bay, and the wall above it
    main = list(Polygon(ring).difference(Polygon([(11.9, 12.7), (23.9, 12.7), (23.9, 20), (11.9, 20)])).exterior.coords)[:-1]
    t.plano(ROOF, [t.m(*p) for p in main], roof)
    t.plano(ROOF, [t.m(*p) for p in south], bay-.4)
    t.cara((12.0, 12.7), (23.3, 12.7), (16, 5)).quad(wall, 0, 11.3, bay-.4, roof+.4)
    eave = [(12.6, -.45), (37.1, -.45), (37.1, 11.5), (24.9, 11.3), (24.9, 0), (12.6, 0)]
    t.prisma(beige, [t.m(*p) for p in eave], roof+.02, roof+.22, ROOF, t.mid, True)
    block = [L[0], (9.9, 0), (9.9, 11.45), L[9], (1.35, 9.35), q0]
    wide = list(Polygon(block).buffer(.75, join_style='mitre').exterior.coords)[:-1]
    inner = list(Polygon(block).buffer(.12, join_style='mitre').exterior.coords)[:-1]
    grown = lambda pts: [t.m(*p) for p in pts]
    a_, b_ = grown(inner), grown(wide)
    if area(a_) > 0:
        a_, b_ = a_[::-1], b_[::-1]
    for i in range(len(a_)):                                   # sloping underside and face of the crown
        j = (i+1) % len(a_)
        t.far.face(beige, (*b_[i], roof+.3), (*b_[j], roof+.3), (*a_[j], roof-.35), (*a_[i], roof-.35))
    t.prisma(beige, b_, roof+.3, crown, ROOF)
    for pts, y, h in ((south, bay-.4, .4),
                      ([L[1], L[2], L[3], L[4], L[5], (22.3, 0)], roof, .35)):
        pretiles(t, pts, y, wall, h)
    c, r = (19.9, 13.9), 2.35
    drum = [t.m(c[0]+r*cos(pi*k/8), c[1]+r*sin(pi*k/8)) for k in range(16)]
    t.prisma(wall, drum, bay-.4, 82.9, ROOF)
    f = t.cara((18.4, 16.3), (21.4, 16.3), (19.9, 11))
    m = [f.at(1.5+.25*cos(pi*k/4), 82.0+.25*sin(pi*k/4), .05) for k in range(8)]
    f.near.face(NIGHT, *m[::-1])
    bloque(t, wall, [(21.5, 2.5), (25, 2.5), (25, 7.5), (21.5, 7.5)], roof, 83.9)


def esquina():
    """Cream tower with projecting glazed corners on every storey, over a parking deck with burgundy awnings."""
    t = Torre('w835344383', 'Torre sin nombre', 0, 4)
    L, S = t.parte(t.ref), t.parte('w1348768393')
    cream, edge, wine = ('Concrete', 'ebe6ca'), ('Concrete', 'cfc8a9'), ('Concrete', '7d2433')
    teal, dark = ('Glass', '72a5ad'), ('Glass', '343d42')
    roof, rim = 48.6, 49.4
    W = L[4][0]

    # Deck: closed corners cut at an angle, two rows of long openings, rail over the edge.
    P = [(0, 1.2), (1.2, 0), (W-1.2, 0), (W, 1.2), L[3], L[2], L[1]]
    f = t.lado(P, 1)
    opens = [(2.7, 6.0), (6.5, 10.1), (10.6, 14.2), (14.7, 18.0)]
    rows = ((41.5, 43.7), (44.9, 47.3))
    shop = 39.7
    holes = [(a, b, lo, hi) for a, b in opens for lo, hi in rows]
    panes = [(a, b, lo, hi) for a, b in ((.06, 2.05), (f.width-2.05, f.width-.06)) for lo, hi in rows]
    f.wall(cream, 0, f.width, shop, rim, holes+panes, 0, .35, part=f.part)
    for a, b, lo, hi in holes:
        f.quad(NIGHT, a-.2, b+.2, lo-.2, hi+.2, -3.0, f.mid)
        f.quad(('Concrete', '4a4640'), a, b, lo, hi, -3.3)
        for u in (a, b):                                       # parking bays behind: side and soffit in shade
            f.box(('Concrete', '4f4b43'), u-.1, u+.1, lo, hi, -3.0, -.35, f.near, True)
        m = [f.at(a, hi-.02, -.1), f.at(b, hi-.02, -.1), f.at(b, hi-.85, .32), f.at(a, hi-.85, .32)]
        t.mid.face(wine, *m) if not f.flip else t.mid.face(wine, *m[::-1])
        t.near.face(wine, *m[::-1]) if not f.flip else t.near.face(wine, *m)
        f.box(wine, a, b, hi-1.0, hi-.85, .28, .32, f.near, True)
    for a, b, lo, hi in panes:
        f.quad(dark, a, b, lo, hi, -.2)
        n = 4
        for i in range(n+1):
            v = a+(b-a-.07)*i/n
            f.quad(FRAME, v, v+.07, lo, hi, -.14, f.near)
    for k in (0, 2):                                           # one wide pane on each cut corner, beside the front
        g = t.lado(P, k)
        a, b = (g.width-1.05, g.width-.06) if k == 0 else (.06, 1.05)
        g.wall(cream, 0, g.width, shop, rim, [(a, b, lo, hi) for lo, hi in rows], 0, .2, part=g.part)
        for lo, hi in rows:
            g.quad(dark, a, b, lo, hi, -.2)
            for v in (a, b-.07):
                g.quad(FRAME, v, v+.07, lo, hi, -.15, g.near)
    # Ground floor in deep shade under the front and round the south corner, below one long burgundy awning.
    y0 = t.suelo(W/2, 0)
    shade_wall = ('Concrete', '57534a')
    open_ = [(0, 1.2), (1.2, 0), (W-1.2, 0), (W, 1.2), (W, 4.6), (W-2.4, 4.6), (W-2.4, 2.6), (0, 2.6)]
    for k in (4, 5, 6):
        g = t.cara(open_[k], open_[k+1], (W/2, 12 if k != 5 else 3.5))
        g.quad(shade_wall, 0, g.width, t.base, shop)
    t.plano(('Concrete', '8f8a78'), [t.m(*q) for q in open_], shop, False)
    g = t.cara((0, 2.6), (W-2.4, 2.6))
    vidriera(g, .6, g.width-.4, y0, y0+2.7, .1, dark, 1.5, (2.1,), part=g.mid)
    g = t.cara((0, 1.2), (0, 2.6))
    g.quad(cream, 0, g.width, t.base, shop)
    g = t.cara((0, 1.2), (0, 2.6), (-5, 2))
    g.quad(shade_wall, 0, g.width, t.base, shop)
    up, out = 40.75, 39.55
    for h, flip in ((0, 0), (-.05, 1)):
        prev = None
        for d, y in ((.03, up), (.75, up-.16), (1.25, up-.55), (1.5, out)):
            if prev:
                m = [f.at(.4, prev[1]+h, prev[0]), f.at(f.width+.1, prev[1]+h, prev[0]), f.at(f.width+.1, y+h, d), f.at(.4, y+h, d)]
                f.part.face(wine, *(m[::-1] if flip else m)) if not flip else f.mid.face(wine, *m[::-1])
            prev = d, y
    for u in (.4, f.width+.1):
        m = [f.at(u, y, d) for d, y in ((.03, up), (.75, up-.16), (1.25, up-.55), (1.5, out), (.03, out))]
        for q in (m, m[::-1]):
            f.mid.face(wine, *q)
    for i in range(40):                                        # scalloped hem
        u = .4+(f.width-.3)*i/40
        f.near.face(('Concrete', 'c9b7ae'), f.at(u+.42, out, 1.51), f.at(u, out, 1.51), f.at(u+.21, out-.16, 1.51))
    for k in (3, 4, 5, 6):                                     # other sides: blank where seen, otherwise no photo
        g = t.lado(P, k)
        if k != 3:
            g.quad(cream, 0, g.width, t.base, rim)
            continue
        g.quad(cream, 0, 3.4, shop, rim)                       # open corner beside the shops
        g.quad(cream, 3.4, g.width, t.base, rim)
    t.plano(ROOF, [t.m(*p) for p in P], roof)
    t.pretil(cream, [t.m(*p) for p in P], roof, rim-roof, .22, t.near)
    for k in (0, 1, 2, 3):
        g = t.lado(P, k)
        for v in (.25, .5):
            g.box(RAIL, 0, g.width, rim+v, rim+v+.05, -.14, -.09, g.near, True)
        for i in range(max(2, round(g.width/2.2))+1):
            u = (g.width-.06)*i/max(2, round(g.width/2.2))
            g.box(RAIL, u, u+.06, rim, rim+.5, -.14, -.08, g.near, True)

    # Shaft: one ring for every storey, with glazed corners in front of the set back middle walls.
    A, B, _, E_ = S                                            # north-west, north-east, south-east, south-west
    x0, x1, z0, z1 = A[0]+.0, E_[0], A[1], B[1]
    s, c = .45, .95
    R = [(x0, z0+c), (x0+c, z0), (x0+4.3, z0), (x0+4.8, z0+s), (x0+6.1, z0+s), (x0+6.6, z0), (x1-5.6, z0), (x1-5.1, z0+s), (x1-4.6, z0+s), (x1-4.1, z0), (x1-c, z0), (x1, z0+c),
         (x1, z0+4.4), (x1-s, z0+5.0), (x1-s, z1-5.0), (x1, z1-4.4), (x1, z1-c), (x1-c, z1), (x0+c, z1), (x0, z1-c),
         (x0, z1-4.4), (x0+s, z1-5.0), (x0+s, z0+5.0), (x0, z0+4.4)]
    low = roof
    ys = pisos(50.3, 87.9, 13)
    top = 89.6
    w = dict(sill=.95, head=.42, r=.12, glass=teal, blinds=.4, part='far', frame=('Metal', 'e2e5e2'))
    bays = {}
    for k in range(len(R)):
        n = dist(R[k], R[(k+1) % len(R)])
        bays[k] = [('v', .1, n-.1, dict(w, cols=max(1, round(n/.85))))]
    small = dict(w, r=.16, cols=2)
    for k, flip in ((21, 0), (13, 1)):                         # middle of the north and south walls
        n = dist(R[k], R[(k+1) % len(R)])
        bays[k] = [(a, n-d_ if flip else b_, n-b_ if flip else d_, o) for a, b_, d_, o in
                   (('v', 1.9, 3.0, small), ('v', 4.3, 5.4, small))]
        bays[k].sort(key=lambda b: b[1])
    for k in (17, 18):                                         # east side and the chamfer behind: no photo
        bays[k] = []
    for k in (3, 7, 20, 22, 12, 14):
        bays[k] = []
    for k in range(len(R)):
        f = cara(t, R, k, ys, top, cream, [(a, b, d_, {q: v for q, v in o.items() if v is not None}) for a, b, d_, o in bays[k]], low)
        for y in ys[1:-1]:                                     # thin nosing of each band
            f.box(edge, 0, f.width, y+.87, y+.95, 0, .07, f.near)
        if k in (21, 13):
            a_ = .75 if k == 21 else f.width-1.25
            for i, y in enumerate(ys[:-1]):                    # narrow window; wider in the lower storeys
                if i < 7:
                    f.quad(teal, a_-.3, a_+.55, y+.95, y+2.4, .03, f.mid)
                    f.quad(FRAME, a_+.1, a_+.15, y+.95, y+2.4, .06, f.near)
                else:
                    f.quad(dark, a_, a_+.4, y+1.5, y+2.2, .03, f.mid)
            for y in ys[:-1]:                                  # steel rack under the window beside the corner
                v = 4.0 if k == 21 else 1.1
                for h in (.02, .3, .58):
                    f.box(('Metal', '8d8078'), v-.1, v+1.1, y+.2+h, y+.24+h, .5, .54, f.near, True)
                    for e in (v-.1, v+1.06):
                        f.box(('Metal', '8d8078'), e, e+.04, y+.2+h, y+.24+h, 0, .5, f.near, True)
            aires(f, (4.0 if k == 21 else 1.1), [y+.2 for y in ys[:-1]], 0, .9)
            aires(f, (1.9 if k == 21 else f.width-2.9), [y+.2 for y in ys[:-1]], 0, .55)
        if k in (4,):
            aires(f, .2, [y+.1 for y in ys[:-1]], 0, .7)
        f.box(cream, -.03, f.width+.03, top-.35, top, 0, .14, f.mid)
    flare = [t.m(*p) for p in Polygon(R).buffer(.2, join_style='mitre').exterior.coords[:-1]]
    for y in ys[:-1]:                                          # each band steps out at the slab, so the corners look toothed
        t.prisma(cream, flare, y-.36, y+.2, None, t.mid, True)
    t.plano(ROOF, [t.m(*p) for p in R], 88.5)
    t.pretil(cream, [t.m(*p) for p in R], 88.5, top-88.5, .22, t.near)
    cx = x1-3.8
    cz = (z0+z1)/2-1.0
    bloque(t, cream, [(cx-2.2, cz-2.3), (cx+2.2, cz-2.3), (cx+2.2, cz+2.3), (cx-2.2, cz+2.3)], 88.5, 90.7)
    f = t.cara((cx-2.5, cz-2.6), (cx+2.5, cz-2.6), (cx, cz))
    f.box(edge, 0, 5.0, 90.7, 90.9, -5.2, 0, f.mid, True)


def argentina():
    """White slab block with long balconies under deep slab edges, shops between stone piers and a pergola on the roof."""
    t = Torre('w383872370', 'P.H. Vía Argentina', 0, 1)
    L = t.parte(t.ref)
    W, D = t.w, 24.6
    white, lip, orange = ('Concrete', 'e6e0d5'), ('Concrete', 'd2c0b0'), ('Concrete', 'd09a73')
    brick = ('Concrete', 'c48f76')
    soffit, inner, stone = ('Concrete', 'a99d90'), ('Concrete', 'b9a995'), ('Concrete', '8a7d6c')
    dark, grey, milk = ('Glass', '2d343a'), ('Glass', '77868a'), ('Glass', '9fb0b5')
    metal = ('Metal', 'b7bdbd')
    s = [round(37.3+3.1*k, 3) for k in range(11)]              # underside of each slab
    e0, e1, fr, wall = .65, W-.65, .5, 2.35                     # rail lines and the wall of the rooms
    deep, slot = 8.3, 10.3
    mid0, mid1 = 7.2, 7.6                                      # wall between both homes

    F = t.cara((0, 0), (W, 0))
    E = t.cara((W, 0), (W, D))
    O = t.cara((0, 0), (0, D))

    def frente(kind, rail, u0, u1, y, h, ends):
        """Front of one home: rail on the slab edge, closure behind it, and the return on the side."""
        lines = [(F, u0, u1, fr)]
        if ends[0]:
            lines.append((O, fr, 2.65, e0))
        if ends[1]:
            lines.append((E, fr, 2.65, W-e1))
        for f, a, b, d in lines:
            f.box(white, a, b, y, y+.28, -d-.12, -d, f.mid, True)
            n = max(1, round((b-a)/1.45))
            if rail == 'b':                                    # five flat bars between posts
                for i in range(5):
                    v = y+.42+.235*i
                    f.box(metal, a, b, v, v+(.1 if i == 4 else .06), -d-.05, -d, f.near, True)
                f.quad(metal, a, b, y+1.32, y+1.42, -d-.02, f.mid)
            elif rail == 'g':                                  # translucent panels in a light frame
                f.quad(milk, a, b, y+.34, y+1.34, -d-.03)
                f.box(metal, a, b, y+1.34, y+1.42, -d-.07, -d+.01, f.near, True)
                f.box(metal, a, b, y+.28, y+.36, -d-.07, -d+.01, f.near, True)
            for i in range(n+1):
                v = a+(b-a-.05)*i/n
                for w in ((v,) if i in (0, n) else (v-.09, v+.09)):
                    f.box(metal, w, w+.05, y+.28, y+1.4, -d-.06, -d+.02, f.near, True)
            if kind == 'G':                                    # glazed from rail to ceiling
                f.quad(grey, a, b, y+1.42, h, -d-.1)
                f.quad(('Glass', '5f6e73'), a, b, y+.28, y+1.42, -d-.16, f.mid)
                for i in range(n+1):
                    v = a+(b-a-.06)*i/n
                    f.box(metal, v, v+.06, y+1.42, h, -d-.14, -d-.04, f.near, True)
                f.box(metal, a, b, h-.5, h-.43, -d-.14, -d-.05, f.near, True)
            elif kind == 'K':                                  # black panes in white frames
                f.quad(dark, a, b, y+1.42, h, -d-.1)
                for i in range(n+1):
                    v = a+(b-a-.14)*i/n
                    f.box(FRAME, v, v+.14, y+.28, h, -d-.12, -d+.03, f.near, True)
                for v in (y+1.38, h-.1):
                    f.box(FRAME, a, b, v, v+.1, -d-.12, -d+.03, f.near, True)
            elif kind == 'P':                                  # tall pale screens on thin poles
                f.quad(('Concrete', '9b958b'), a+.35, b-(.35 if f is F else .05), y+.28, h-.25, -d-.35, f.mid)
                for i in range(n+1):
                    v = a+(b-a-.05)*i/n
                    f.box(metal, v, v+.05, y+1.4, h, -d-.3, -d-.24, f.near, True)
            elif kind == 'A':                                  # blue cloth hung behind the rail
                blue = ('Concrete', '1d5fae')
                parts = ((a+1.4, a+4.5), (a+5.6, b-.3)) if f is F else ((a+.3, b),)
                for p, q in parts:
                    f.quad(blue, p, q, y+.3, h-.03, -d-.3)
                    for i in range(int((q-p)/.45)):
                        f.quad(('Concrete', '2a70c2' if i % 2 else '174f94'), p+.45*i+.1, p+.45*i+.28, y+.3, h-.03, -d-.28, f.near)
    plan = (('G', 'G', 'g', 'g'), ('', '', 'b', 'b'), ('K', 'P', 'g', 'g'), ('', 'A', 'b', 'g'), ('', 'P', 'g', 'b'),
            ('K', '', 'g', 'b'), ('', 'K', 'b', 'b'), ('K', 'P', 'g', 'g'), ('', '', 'g', 'g'), ('K', 'P', 'g', 'g'))
    # Body of the front block behind the balconies.
    for f, d0 in ((O, e0), (E, W-e1)):
        f.quad(white, 2.65, deep, s[0], s[-1], -d0)
    F.quad(inner, e0, e1, s[0], s[-1], -wall)
    for k in range(10):
        y, h = s[k]+.22, s[k+1]
        bloque(t, lip, [(0, 0), (W, 0), (W, deep), (0, deep)], s[k], y, ('Concrete', 'b5aa9c'), None, True)
        t.plano(soffit, [t.m(*p) for p in ((.12, .12), (W-.12, .12), (W-.12, wall), (.12, wall))], s[k]-.012, False, t.mid)
        F.box(orange, mid0, mid1, y, h, -wall, -fr-.2, F.mid, True)
        a, b, ra, rb = plan[k]
        frente(a, ra, e0, mid0+.15, y, h, (True, False))
        frente(b, rb, mid1-.15, e1, y, h, (False, True))
        for u0, u1, kind in ((e0+.5, mid0-.5, a), (mid1+.5, e1-.5, b)):
            if kind in ('', 'A'):                              # sliding doors in the shade of an open balcony
                F.quad(dark, u0, u1, y+.05, y+2.35, -wall+.05)
                for i in range(5):
                    v = u0+(u1-u0-.06)*i/4
                    F.quad(metal, v, v+.06, y+.05, y+2.35, -wall+.08, F.near)
                F.quad(metal, u0, u1, y+2.3, y+2.38, -wall+.085, F.near)
        for f, d0, seed in ((O, e0, 0), (E, W-e1, 1)):
            d = -d0
            glass = (dark, grey, ('Glass', '4d5b61'))[(k*2+seed) % 3]
            f.quad(glass, 2.75, 7.45, y+1.18, h-.3, d+.05)       # long window of the side rooms
            n = 5
            for i in range(n+1):
                v = 2.75+4.64*i/n
                f.box(FRAME, v, v+.06, y+1.18, h-.3, d, d+.07, f.near, True)
            f.quad(FRAME, 2.75, 7.45, y+1.14, y+1.2, d+.08, f.near)
            if k in (0, 1):                                    # louvred panes
                for i in range(7):
                    f.quad(('Metal', '7e8788'), 4.6, 7.4, y+1.35+.18*i, y+1.4+.18*i, d+.07, f.near)
            f.near.face(soffit, *(lambda q: q if not f.flip else q[::-1])([f.at(7.45, y+1.2, d), f.at(2.75, y+1.2, d), f.at(2.75, y+1.2, d+.09), f.at(7.45, y+1.2, d+.09)]))
            # service slot: fins, ledge with condenser, dark opening
            f.box(orange, 8.5, 8.66, y+.5, h, -1.35, -d0+.02, f.mid, True)
            f.box(orange, 9.8, 9.96, y+.5, h, -1.35, -d0+.02, f.mid, True)
            f.box(('Concrete', 'bf9a86'), 8.33, 10.35, s[k], s[k]+.2, -2.0, .1, f.mid, True)
            f.quad(NIGHT, 8.85, 9.6, y+.9, y+2.3, -1.95, f.mid)
            aires(f, 8.8, [y+.02], -.75, .65)
    for f in (O, E):
        f.quad(white, deep, slot, t.base, s[-1]+1.5, -2.0)
        q = [f.at(deep-.03, t.base, -2), f.at(deep-.03, t.base, -e0), f.at(deep-.03, s[-1], -e0), f.at(deep-.03, s[-1], -2)]
        t.mid.face(white, *q)
        t.mid.face(white, *q[::-1])
    # Rear block: a window per storey next to the slot, then plain walls that no photo shows.
    back = [(e0, slot), (e1, slot), (e1, D), (e0, D)]
    t.prisma(white, [t.m(*p) for p in back], t.base, s[-1]+.25, ROOF)
    for f, a, b in ((E, 11.3, 13.5), (O, 14.4, 17.2)):
        for k in range(10):
            y, h = s[k]+.22, s[k+1]
            f.quad((dark, grey)[k % 2] if f is O else dark, a, b, y+1.0, h-.45, -e0+.05)
            for i in range(4):
                v = a+(b-a-.06)*i/3
                f.box(FRAME, v, v+.06, y+1.0, h-.45, -e0, -e0+.07, f.near, True)
            f.box(lip, slot, b+.6, s[k]+.02, s[k]+.14, -e0, -e0+.14, f.near)
    # First slab: deeper white face with brick coloured drops, and round lamps under the second one.
    for f, a, b, drops in ((F, 0, W, ((0, 1.5), (4.6, 5.5), (8.3, 9.2), (12.0, 12.9), (W-1.5, W))), (O, 0, 2.65, ((0, 1.0),)), (E, 0, 2.65, ((0, 1.0),))):
        f.box(white, a, b, s[0]-.04, s[0]+.5, -.1, .03, f.mid, True)
        for p, q in drops:
            f.box(brick, p, q, s[0]-.06, s[0]+.36, -.08, .07, f.near, True)
    for u in (3.4, 9.6, 14.4):
        t.near.post(('Concrete', '7d756b'), t.m(u, 1.5), t.m(u, 1.5), s[2]-.12, s[2]-.015, .22, .22, 8)
    # Roof: last slab, orange parapet, blue rail, pergola over the east home.
    y = s[-1]
    bloque(t, lip, [(0, 0), (W, 0), (W, deep), (0, deep)], y, y+.25, ROOF, None, True)
    edge = [(.1, .1), (W-.1, .1), (W-.1, deep), (e1+.02, deep), (e1+.02, D-.02), (e0-.02, D-.02), (e0-.02, deep), (.1, deep)]
    pretiles(t, edge, y+.25, orange, 1.25)
    t.plano(ROOF, [t.m(*p) for p in back], y+.26)
    for u0, u1 in ((e0, 2.0), (W-2.0, e1)):                    # the last slab also covers the service slots
        t.plano(soffit, [t.m(*p) for p in ((u0, deep), (u1, deep), (u1, slot), (u0, slot))], y, False)
    for f, a, b, d in ((O, .15, deep, .3), (O, deep, D-.2, e0+.2), (E, deep, D-.2, W-e1+.2), (F, .15, mid0, .3)):
        sky = ('Metal', '6fa3ab')
        n = round((b-a)/1.5)
        for i in range(n+1):
            v = a+(b-a-.05)*i/n
            f.box(sky, v, v+.05, y+1.5, y+3.3, -d, -d+.05, f.near, True)
        for i in range(5):
            f.box(sky, a, b, y+1.75+.37*i, y+1.79+.37*i, -d+.01, -d+.04, f.near if i < 4 else f.mid, True)
    f0, f1, e_ = 7.5, W-.45, 7.6
    for f, a, b, d in ((F, f0, f1, .45), (E, .45, e_, .45)):
        n = round((b-a)/.42)
        for i in range(n+1):
            v = a+(b-a-.08)*i/n
            f.box(('Concrete', 'c9ae6b'), v, v+.08, y+1.5, 72.1, -d-.08, -d, f.near, True)
        f.box(('Concrete', '9b7f55'), a, b, 71.9, 72.1, -d-.14, -d+.02, f.mid, True)
    bloque(t, ('Concrete', '5a463b'), [(f0-.3, .05), (W-.05, .05), (W-.05, e_+.3), (f0-.3, e_+.3)], 72.1, 72.3, ('Concrete', '6b564a'), None, True)

    # Ground floor and mezzanine, set back under the first slab.
    g = t.suelo(W/2, 2.7)
    f = t.cara((.9, 2.7), (W-.5, 2.7), (W/2, 12))
    o = .9
    tile = ('Concrete', 'e4e2dc')
    for a, b in ((2.0, 2.9), (6.1, 6.9), (10.7, 11.4), (14.9, 15.8)):              # stone piers
        f.box(stone, a-o, b-o, t.base, s[0], -.3, .28, f.part, True)
        for i in range(7):
            v = g+.6+.62*i
            f.quad(('Concrete', '786c5c'), a-o, b-o, v, v+.025, .295, f.near)
    f.quad(NIGHT, 0, f.width, t.base, s[0], -.35)
    for a, b, lo, hi, kind in ((.9, 2.0, 36.35, s[0]-.05, 'r'), (2.9, 6.1, 36.35, s[0]-.05, 'r'), (11.4, 14.9, 36.2, s[0]-.05, 'v'), (15.8, W-.5, 36.0, s[0]-.05, 'v')):
        f.quad(dark if kind == 'r' else grey, a-o, b-o, lo, hi, -.1, f.mid)
        n = round((b-a)/(.3 if kind == 'r' else .9))
        for i in range(n+1):
            v = a-o+(b-a-.05)*i/n
            f.box(FRAME if kind == 'r' else metal, v, v+(.04 if kind == 'r' else .06), lo, hi, -.06, 0, f.near)
        for v in ((lo, lo+(hi-lo)/3, lo+(hi-lo)*2/3, hi-.05) if kind == 'r' else (lo, hi-.06)):
            f.box(FRAME if kind == 'r' else metal, a-o, b-o, v, v+.045, -.055, .01, f.near)
    f.box(tile, 0, 1.1, 34.9, 36.35, -.35, .02, f.part, True)
    f.box(tile, 2.0, 5.2, 34.9, 36.35, -.35, .02, f.part, True)
    f.box(('Concrete', '857867'), 6.0, 9.8, 35.0, s[0], -.35, .1, f.part, True)    # stone wall over the entrance
    f.box(tile, 6.05, 9.75, 34.95, 35.45, .1, .2, f.mid, True)                     # blank sign panel
    f.box(tile, 10.5, 14.0, 35.3, 36.2, -.35, .02, f.part, True)
    f.box(('Concrete', '2b3a7a'), 10.6, 13.95, 34.6, 35.3, -.02, .14, f.mid, True)   # blank blue sign panel
    vidriera(f, 2.0, 5.2, g, 34.9, -.2, dark, 1.55, (1.9,), part=f.mid)
    vidriera(f, 10.5, 14.0, g, 34.6, -.2, dark, 1.2, (1.7,), part=f.mid)
    vidriera(f, 6.1, 9.7, g, 34.95, -.32, NIGHT, .95, (1.95,), part=f.mid)
    f.box(tile, 14.9, f.width, t.base, 36.0, -.35, .02, f.part, True)
    for h, a_, b_, c in ((O, 2.7, 6.6, orange), (E, 2.7, 8.0, tile)):
        d = -.87 if h is O else -.47
        h.quad(c if h is O else tile, a_, 8.3, t.base, s[0], d)
        if h is O:
            h.quad(tile, a_, 3.6, 34.9, 36.35, d+.02, h.mid)
            h.quad(('Concrete', 'a4603c'), a_, 8.3, t.base, 34.9, d+.02, h.mid)
        lo, hi = 36.15, s[0]-.1
        h.quad(dark if h is O else ('Glass', '4a6285'), a_+.1, b_, lo, hi, d+.03, h.mid)
        n = 13 if h is O else 5
        for i in range(n+1):
            v = a_+.1+(b_-a_-.15)*i/n
            h.box(FRAME, v, v+.05, lo, hi, d+.02, d+.09, h.near, True)
        for v in ((lo, lo+.35, lo+.7, hi-.05) if h is O else (lo, hi-.05)):
            h.quad(FRAME, a_+.1, b_, v, v+.05, d+.1, h.near)
        h.quad(tile, deep-.01, slot+.01, t.base, s[0], -1.9, h.mid)
    t.plano(soffit, [t.m(*p) for p in ((0, 0), (W, 0), (W, 2.7), (0, 2.7))], s[0]-.02, False)


vita()
dali()
atrium()
esquina()
argentina()

scene.build('P.H. Vita Bella, P.H. Dali Tower, P.H. Atrium, an unnamed tower and P.H. Vía Argentina in El Cangrejo', limit=110000, far_limit=8000)
