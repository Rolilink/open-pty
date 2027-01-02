# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo altas · P.H. Vita Bella, P.H. Dali Tower, P.H. Atrium, an unnamed tower, Edificio 71 and P.H. Vía Argentina.

Mapped: positions, outlines, names and storey tags from OpenStreetMap, with the outlines of two shafts
(building parts inside the lots of Vita Bella and of the unnamed tower). Ground level comes from the shared
terrain. No height is mapped.
Measured on open street panoramas with camera poses solved on mapped corners: roof heights (error 1.6 to
2.3 m, 0.5 m at Edificio 71), storey pitch and storey rows, window and balcony columns, which storeys have a
balcony in the north bay of Vita Bella, the wings, concave balconies, roof frames, vent rows and the two grey
strips of Dali, the crown, bowed balconies and stepped south bay of Atrium, the glazed corners and the parking
deck of the unnamed tower, the galleries, corner bays, windows, ledges and awning of Edificio 71, and the
slabs, rails, closures, piers, set back storey and roof terrace of Vía Argentina.
Estimated: depths of recesses, balconies, hoods, ledges and glazing, the glazing in the shade under the
decks, roof boxes behind the parapets, the base of Vita Bella (37.5), the lower walls of Atrium, which trees
and neighbours hide, the entrance canopy of Edificio 71 within a metre, and which storeys carry an air conditioner.
Plain because no photo shows them: the east sides of Vita Bella, Dali, the unnamed tower and Edificio 71, the
east side of Atrium except the slab edges that show in profile, most of the south side of Dali, the north side
and back of the deck of the unnamed tower, the south side of Edificio 71, its ground storey behind the trees,
and the back of Vía Argentina with its rear side walls past the windows.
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


class Tramo(Lado):
    """Part of a face between two distances, measured from its own start."""
    def __init__(self, f, u0, u1):
        self.__dict__.update(f.__dict__)
        self.de, self.off, self.width = f, u0, u1-u0

    def at(self, u, y, d=0):
        return self.de.at(u+self.off, y, d)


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
    wall, stone, slate = ('Concrete', 'ecebe6'), ('Concrete', 'd6d1c7'), ('Concrete', '8d8883')
    blue, dark = ('Glass', '5584b4'), ('Glass', '3a444d')
    low, top = 37.5, 91.6
    ys = pisos(low, 91.0, 18)
    low -= .06                                                 # the base stops just under the first floor
    bloque(t, ('Concrete', 'd3d0c8'), L, t.base, low)          # base: no photo shows it, kept plain

    def rows(f, cols):
        for u, w, a, b in cols:
            outer = (a, b) == tall[1:]
            hoods(f, u-w/2, u+w/2, [y for i, y in enumerate(ys[:-1]) if not (outer and i in (14, 16))], a, b, wall, dark)
            if outer:                                          # smaller plain windows in the second and fourth rows from the top
                f.puntos(u-w/2+.08, u+w/2-.08, (ys[14], ys[16]), a+.35, b-.15, glass=dark, frame=wall)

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
    for k, a, b, tiny, lip in ((7, 1.35, 4.1, 5.95, (.25, 4.5)), (5, 3.0, 5.35, 1.15, (2.85, 7.1))):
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
        for i, y in enumerate(floors[:-1]):
            if k == 5 and i not in (6, 7, 8, 9, 11, 13, 14, 15):   # north bay: only a white band at the floor
                f.box(('Concrete', 'f2f1ec'), a-.05, b+.05, y-.16, y+.1, 0, .07, f.mid)
                continue
            a0, b0 = f.at(lip[0], 0, 0)[:2], f.at(lip[1], 0, 0)[:2]
            pts = [f.at(lip[0]+(lip[1]-lip[0])*v, 0, d)[:2] for v, d in ((0, .55), (.1, .92), (.3, 1.12), (.5, 1.18), (.7, 1.12), (.9, .92), (1, .55))]
            back = [(a0[0]+(b0[0]-a0[0])*v, a0[1]+(b0[1]-a0[1])*v) for v in (0, .1, .3, .5, .7, .9, 1)]
            if f.flip:
                pts, back = pts[::-1], back[::-1]
            if k == 5:                                         # dark solid parapets that reach the step
                t.onda(slate, pts, back, y, .78, .28, True, part=t.mid, soffit=slate)
                continue
            t.onda(stone, pts, back, y, .06, .16, False, part=t.mid, soffit=stone)
            for p_, q_ in zip(pts, pts[1:]):                   # see-through rail on a thin slab
                for lo, hi, part in ((.9, .97, t.mid), (.5, .53, t.near), (.16, .2, t.near)):
                    t.muro(RAIL, p_, q_, y+lo, y+hi, part)
                    t.muro(RAIL, q_, p_, y+lo, y+hi, part)
                for v in (0, .5):
                    c_ = p_[0]+(q_[0]-p_[0])*v, p_[1]+(q_[1]-p_[1])*v
                    t.near.bar(RAIL, c_, ((q_[0]-p_[0])/dist(p_, q_), (q_[1]-p_[1])/dist(p_, q_)), .04, .04, y+.06, y+.9)
            if i in (5, 6, 10, 11, 12):                        # solid screen at the north end
                e = min((0, -1), key=lambda j: pts[j][1])
                m = (back[e], pts[e], pts[1 if e == 0 else -2])
                for p_, q_ in zip(m, m[1:]):
                    t.muro(slate, p_, q_, y+.06, y+.85, t.mid)
                    t.muro(slate, q_, p_, y+.06, y+.85, t.mid)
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
    ys = pisos(47.0, 86.0, 14)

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
    low, d0, d1 = 86.1, -2.2, -4.9                             # underside of the roof slab, front and back of the balconies
    f.quad(pale, 0, 1.45, deck, top)
    f.quad(pale, W-1.45, W, deck, top)
    f.quad(NIGHT, 1.45, W-1.45, deck, low, d1)
    f.jambas(pale, 1.45, W-1.45, deck, top, -d1)
    for v in (1.7, 3.4, W-3.5, W-1.8):
        f.quad(FRAME, v, v+.07, deck, low, d1+.05, f.near)
    f.box(white, W/2-.11, W/2+.11, deck, low, d0-1.4, d0-1.15, f.mid, True)
    levels = [y for y in ys[:-1]]
    for i, y in enumerate(levels):
        for u0 in (.2, W-1.3):                                 # one window on each side of the balconies
            f.quad(teal if scene.rng.random() < (.8 if u0 < 1 else .2) else ('Glass', '557384') if u0 > 1 else dark, u0, u0+1.1, y+.75, y+2.1, .03, f.mid)
            f.quad(FRAME, u0+.53, u0+.58, y+.75, y+2.1, .06, f.near)
            f.box(white, u0-.15, u0+1.25, y+2.12, y+2.24, 0, .5, f.mid)
            f.box(pale, u0-.12, u0+1.22, y+.3, y+.62, 0, .3, f.near)
        n = 6
        pts = [f.at(1.45+(W-2.9)*k/n, 0, d0-.8*sin(pi*k/n))[:2] for k in range(n+1)]
        back = [f.at(1.45+(W-2.9)*k/n, 0, d1+.05)[:2] for k in range(n+1)]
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
    pts = [f.at(1.45+(W-2.9)*k/n, 0, d0+.3-.9*sin(pi*k/n))[:2] for k in range(n+1)]
    for k in range(n):
        p, q = pts[k], pts[k+1]
        c, d = [f.at(1.45+(W-2.9)*(k+j)/n, 0, d1)[:2] for j in (0, 1)]
        t.muro(pale, p, q, low, low+.5)
        t.plano(('Concrete', '7c8082'), (p, q, d, c), low, False, t.mid)
        t.plano(ROOF, (p, q, d, c), low+.5, True)
        t.muro(('Glass', '9fc4c2'), mover(p, q, .03), q, low+.5, low+1.5, t.mid)
    f.box(pale, -.02, 1.3, top, top+.7, -.6, .0, f.mid, True)
    f.box(pale, W-1.3, W+.02, top, top+.7, -.6, .0, f.mid, True)

    # North side: cream panels, grey recesses with windows, air conditioners on ledges, a lower rear part.
    g = t.lado(L, 11)
    g.quad(cream, 0, g.width, deck, top)
    for y in ys[:-1]:                                          # ledges with condensers in the step behind the wing
        g.box(('Concrete', 'd9cba9'), .05, g.width, y+.25, y+.42, 0, .6, g.mid)
        g.quad(NIGHT, .3, g.width-.25, y+.95, y+1.95, .03, g.mid)
    aires(g, .25, [y+.42 for y in ys[:-1]], 0, .8)
    # Long wall: a grey strip near each end with one large and one ordinary window, four ordinary windows at nearly even steps.
    rec = dict(sill=.85, head=.5, r=.35, glass=teal, cols=3, blinds=.55)
    pair = dict(sill=.9, head=.63, r=.16, glass=('Glass', '55615f'), cols=2, blinds=.3)
    low_, edge_ = ys[:-1], 12.5                                # past this point the wall is one storey lower
    f = t.lado(L, 12)
    g = Tramo(f, 0, edge_)
    pano(g, ys, top, cream, [('v', 3.0, 4.95, dict(rec, wall=grey, part=f.part)), ('v', 5.25, 6.5, dict(pair, wall=grey, part=f.part)),
                             ('v', 7.1, 8.35, dict(pair, part=f.part)), ('v', 9.5, 10.75, dict(pair, part=f.part, hasta=14)),
                             ('v', 11.15, 12.4, dict(pair, wall=grey, part=f.part, hasta=14))], deck)
    g = Tramo(f, edge_, f.width)
    pano(g, low_, rear, grey, [('v', .6, 2.55, dict(rec, part=f.part))], deck)
    for a, b, y1 in ((2.4, 3.0, top), (4.95, 5.25, top), (6.5, 7.0, top), (10.95, 11.15, rear), (12.4, 12.5, rear)):
        f.quad(grey, a, b, deck, y1, .05)
    f.puntos(1.5, 2.05, ys[:-1], 1.25, 1.85, frame=cream)
    f.puntos(10.9, 11.4, ys[13:14], 1.25, 1.85, frame=cream)
    for a, n_ in ((2.75, 14), (12.85, 13)):                    # ledge under each large window, one or two condensers on it
        for y in ys[:n_]:
            f.box(('Concrete', 'cfd0cb'), a, a+2.4, y-.17, y-.05, 0, .55, f.near)
        aires(f, a+.15, [y-.05 for y in ys[:n_]], .0, .6)
        aires(f, a+1.2, [y-.05 for y in ys[:n_]], .0, .6)
    t.lado(L, 13).quad(cream, 0, t.lado(L, 13).width, deck, rear)
    f = cara(t, L, 14, low_, rear, cream, (), deck)            # seen for its first 4 m only
    f.puntos(.6, 1.1, low_[:-1], 1.25, 1.8, frame=cream)
    f.puntos(2.25, 2.75, low_[:-1], 1.25, 1.8, frame=cream)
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
    M, mid_ = (L[12][0]+(L[13][0]-L[12][0])*edge_/15.69, 3.14+edge_), 5.0
    step = [M, (mid_, M[1]), (mid_, L[14][1]), L[1]]           # edge of the higher roof
    tail = [L[0], L[1], step[2], step[1], M, L[13], L[14], L[15]]
    notch = [(L[7][0]-1.45, L[7][1]), (L[7][0]-1.45, 6.89), (L[8][0]+1.45, 6.89), (L[8][0]+1.45, L[8][1])]
    t.plano(ROOF, [t.m(*p) for p in [*L[1:8], *notch, *L[8:13], *step[:3]]], top)
    t.plano(ROOF, [t.m(*p) for p in tail], rear)
    for p, q, c in zip(step, step[1:], ((1, 9), (1, 17), (9, 14))):
        t.cara(p, q, c).quad(cream, 0, dist(p, q), rear, top)
    for ring, y, c in ((tail, rear, cream),):
        pretiles(t, ring, y, c, .5)
    for p, q, c in ((L[2], L[3], cream), (L[12], M, cream)):
        g = t.cara(p, q)
        g.box(c, 0, g.width, top, top+.55, -.2, 0, g.mid, True)
    bloque(t, WHITE, [(-.6, 10.6), (4.0, 10.6), (4.0, 14.8), (-.6, 14.8)], top, top+2.3)
    f = t.cara((-.9, 10.3), (-.9, 15.1))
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
    f = cara(t, ring, 7, ys[:-1], bay, wall, [('v', 1.6, 2.4, dict(small, cols=1)), ('v', 3.6, 5.1, small)], low, True)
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
    f = cara(t, ring, 2, ys[:-1], roof, wall, [('v', 1.3, 2.6, small), ('v', 2.85, 4.15, dict(small, hasta=14)), ('v', 6.15, 7.5, dict(small, wall=tan)), ('v', 9.3, 10.75, small)], low, True)
    for u0, u1 in ((5.15, 6.15), (7.5, 8.3)):                  # tan panel around one window column, between two fins
        f.quad(tan, u0, u1, low, roof, .05)
    for u in (5.0, 8.3):
        f.box(tan, u, u+.18, low, roof, 0, .35, f.part, True)
    for u in (.9, 2.3, 3.7):                                   # three round openings in the last storey
        m = [f.at(u+.25*cos(pi*k/4), ys[14]+1.5+.25*sin(pi*k/4), .03) for k in range(8)]
        f.mid.face(NIGHT, *m[::-1])
    f.quad(tan, 6.15, 7.5, ys[14], roof, .05)                  # the strip keeps its colour round the top window
    f.quad(dark, 6.2, 7.45, ys[14]+.95, ys[14]+2.3, .1, f.mid)
    bow = [(u, .12+.95*sin(pi*(u+1.0)/8.6)) for u in (-.3, .7, 1.9, 3.1, 4.3, 5.5, 6.6, 7.3)]
    m = [(-.3, -.1), *bow, (7.3, -.1)]                          # bowed cornice between the stair head and the tan strip
    t.mid.solid(wall, [f.at(u, roof+.1, d) for u, d in m][::-1], [f.at(u, roof+.5, d) for u, d in m][::-1])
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
         (x0, z1-4.4), (x0+s, z1-5.0), (x0+s, z0+4.15), (x0, z0+3.85)]
    low = roof
    ys = pisos(50.3, 87.9, 13)
    top = 89.6
    w = dict(sill=.95, head=.42, r=.12, glass=teal, blinds=.4, part='far', frame=('Metal', 'e2e5e2'))
    bays = {}
    for k in range(len(R)):
        n = dist(R[k], R[(k+1) % len(R)])
        bays[k] = [('v', .1, n-.1, dict(w, cols=max(1, round(n/.85))))]
    small = dict(w, r=.16, cols=2)
    for k, flip in ((13, 1),):                         # middle of the south wall
        n = dist(R[k], R[(k+1) % len(R)])
        bays[k] = [(a, n-d_ if flip else b_, n-b_ if flip else d_, o) for a, b_, d_, o in
                   (('v', 1.9, 3.0, small), ('v', 4.3, 5.4, small))]
        bays[k].sort(key=lambda b: b[1])
    for k in (17, 18):                                         # east side and the chamfer behind: no photo
        bays[k] = []
    for k in (3, 7, 20, 22, 12, 14):
        bays[k] = []
    n = dist(R[0], R[1])                                       # the pane of the north-west corner carries on from the north glazing
    bays[0] = [('v', .06, n-.06, dict(w, cols=1))]
    bays[1] = [('v', .75, dist(R[1], R[2])-.1, dict(w, cols=3))]   # plain pier on the west side of the corner
    n = dist(R[20], R[21])
    bays[20] = [('v', .05, n-.05, dict(w, cols=1))]
    bays[21] = [('v', 3.5, 4.6, dict(w, r=.16, cols=2)), ('v', 5.75, 6.8, dict(w, r=.16, cols=2))]
    for k in range(len(R)):
        f = cara(t, R, k, ys, top, cream, [(a, b, d_, {q: v for q, v in o.items() if v is not None}) for a, b, d_, o in bays[k]], low)
        for y in ys[1:-1]:                                     # thin nosing of each band
            f.box(edge, 0, f.width, y+.87, y+.95, 0, .07, f.near)
        if k in (21, 13):
            a_ = 1.75 if k == 21 else f.width-1.25
            for i, y in enumerate(ys[:-1]):                    # narrow window; wider in the lower storeys
                if i < 7:
                    f.quad(teal, a_-.3, a_+.55, y+.95, y+2.4, .03, f.mid)
                    f.quad(FRAME, a_+.1, a_+.15, y+.95, y+2.4, .06, f.near)
                elif k == 21:                                  # two slits
                    for e in (a_, a_+.32):
                        f.quad(dark, e, e+.2, y+1.45, y+2.1, .03, f.mid)
                else:
                    f.quad(dark, a_, a_+.4, y+1.5, y+2.2, .03, f.mid)
            # steel racks: on the north beside the corner glazing and under the first window, on the south beside the corner
            for y, v in [(y, v) for y in ys[:-1] for v in ((6.75, 3.5) if k == 21 else (1.1,))]:
                for h in (.02, .3, .58):
                    f.box(('Metal', '8d8078'), v-.1, v+1.1, y+.2+h, y+.24+h, .5, .54, f.near, True)
                    for e in (v-.1, v+1.06):
                        f.box(('Metal', '8d8078'), e, e+.04, y+.2+h, y+.24+h, 0, .5, f.near, True)
            aires(f, (6.75 if k == 21 else 1.1), [y+.2 for y in ys[:-1]], 0, .9)
            aires(f, (3.55 if k == 21 else f.width-2.9), [y+.2 for y in ys[:-1]], 0, .55)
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
    soffit, inner, stone = ('Concrete', 'a99d90'), ('Concrete', 'b9a995'), ('Concrete', '968a79')
    dark, grey, milk = ('Glass', '2d343a'), ('Glass', '77868a'), ('Glass', '9fb0b5')
    metal, tan = ('Metal', 'b7bdbd'), ('Concrete', 'd8ccb2')
    s = [round(37.3+3.1*k, 3) for k in range(11)]              # underside of each slab
    crown, clay = 71.2, ('Concrete', 'bf6a42')                 # underside of the roof over the set back storey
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
            elif kind == 'T':                                  # thin grey posts, darker screens well behind the rail
                f.quad(('Glass', '6b7375'), a+.3, b-(.3 if f is F else .05), y+.28, h-.02, -d-.5, f.mid)
                for i in range(n+1):
                    v = a+(b-a-.05)*i/n
                    f.box(('Metal', '9aa0a0'), v, v+.05, y+1.4, h, -d-.14, -d-.09, f.near, True)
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
            ('T', '', 'g', 'b'), ('', 'T', 'b', 'b'), ('', 'T', 'g', 'g'), ('', '', 'g', 'g'), ('K', '', 'g', 'g'))
    # Body of the front block behind the balconies.
    for f, d0 in ((O, e0), (E, W-e1)):
        f.quad(white, 2.65, deep, s[0], s[-1], -d0)
    F.quad(inner, e0, e1, s[0], s[-1], -wall)
    for k in range(10):
        y, h = s[k]+.22, s[k+1]
        bloque(t, lip, [(0, 0), (W, 0), (W, deep), (0, deep)], s[k], y, ('Concrete', 'b5aa9c'), None, True)
        t.plano(soffit, [t.m(*p) for p in ((.12, .12), (W-.12, .12), (W-.12, wall), (.12, wall))], s[k]-.012, False, t.mid)
        F.box(tan, mid0, mid1, y, h, -wall, -fr-.2, F.mid, True)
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
        f.quad(white, deep, slot, t.base, crown, -2.0)
        q = [f.at(deep-.03, t.base, -2), f.at(deep-.03, t.base, -e0), f.at(deep-.03, s[-1], -e0), f.at(deep-.03, s[-1], -2)]
        t.mid.face(white, *q)
        t.mid.face(white, *q[::-1])
    # Rear block on the mapped outline: windows next to the slot, then plain walls that no photo shows.
    back = [(0, slot), (W, slot), (W, D), (0, D)]
    t.prisma(white, [t.m(*p) for p in back], t.base, crown, ROOF)
    for f, groups in ((E, ((11.9, 14.3, 3, 0, 10), (14.85, 15.25, 1, 0, 10), (15.8, 16.6, 2, 0, 10), (13.1, 16.6, 8, 10, 11))), (O, ((13.4, 14.9, 1, 0, 11), (15.3, 16.8, 1, 0, 11), (18.5, 21.4, 2, 10, 11)))):
        for a, b, n, first, last in groups:                          # the second west group only shows over the neighbour's roof
            for k in range(first, last):
                y, h = s[k]+.22, (s[k+1] if k < 10 else crown)
                f.quad((dark, grey)[k % 2] if f is O else dark, a, b, y+1.1, h-.45, .05)
                for i in range(n+1):
                    v = a+(b-a-.06)*i/n
                    f.box(FRAME, v, v+.06, y+1.1, h-.45, 0, .08, f.near, True)
                f.box(lip, a-.1, b+.1, y+1.0, y+1.1, 0, .14, f.near)
    E.quad(clay, 12.8, 16.8, s[10]+.25, s[10]+1.2, .03, E.mid)      # brick panel under the windows of the crown storey
    E.quad(NIGHT, 11.0, 12.1, s[10]+.3, crown-.05, .03, E.mid)
    # First slab: deeper white face with brick coloured drops, and round lamps under the second one.
    for f, a, b, drops in ((F, 0, W, ((0, 1.5), (4.6, 5.5), (8.3, 9.2), (12.0, 12.9), (W-1.5, W))), (O, 0, 2.65, ((0, 1.0),)), (E, 0, 2.65, ((0, 1.0),))):
        f.box(white, a, b, s[0]-.04, s[0]+.5, -.1, .03, f.mid, True)
        for p, q in drops:
            f.box(brick, p, q, s[0]-.06, s[0]+.36, -.08, .07, f.near, True)
    for u in (3.4, 9.6, 14.4):
        t.near.post(('Concrete', '7d756b'), t.m(u, 1.5), t.m(u, 1.5), s[2]-.12, s[2]-.015, .22, .22, 8)
    # Set back storey on the last slab: glazing, a solid white part, brick panels on the east side.
    y = s[-1]
    bloque(t, lip, [(0, 0), (W, 0), (W, deep), (0, deep)], y, y+.22, ('Concrete', 'b5aa9c'), None, True)
    for u0, u1 in ((0, 2.0), (W-2.0, W)):                      # the last slab also covers the service slots
        bloque(t, lip, [(u0, deep), (u1, deep), (u1, slot), (u0, slot)], y, y+.22, ('Concrete', 'b5aa9c'), None, True)
    c0, c1, cd, y = .7, 15.9, .75, y+.22
    F_, O_, E_ = t.cara((c0, cd), (c1, cd)), t.cara((c0, cd), (c0, slot)), t.cara((c1, cd), (c1, slot))
    pale = ('Glass', '9db9c6')
    F_.wall(white, 0, c1-c0, y, crown, [(.1, 4.0, y+.1, crown-.1), (6.5, c1-c0-.1, y+.75, crown-.1)], 0, .12)
    for a, b, lo, n in ((.1, 4.0, y+.1, 5), (6.5, c1-c0-.1, y+.75, 8)):
        F_.quad(pale, a, b, lo, crown-.1, -.12)
        for i in range(n+1):
            v = a+(b-a-.09)*i/n
            F_.box(FRAME, v, v+.09, lo, crown-.1, -.12, .02, F_.near, True)
    O_.wall(white, 0, slot-cd, y, crown, [(.1, 1.75, y+.1, crown-.1), (2.75, 7.2, y+1.0, crown-.1)], 0, .12)
    for a, b, lo, n in ((.1, 1.75, y+.1, 2), (2.75, 7.2, y+1.0, 5)):
        O_.quad(dark, a, b, lo, crown-.1, -.12)
        for i in range(n+1):
            v = a+(b-a-.07)*i/n
            O_.box(FRAME, v, v+.07, lo, crown-.1, -.12, .02, O_.near, True)
    E_.wall(white, 0, slot-cd, y, crown, [(.45, 4.25, y+1.35, crown-.1)], 0, .12)
    E_.quad(clay, .45, 4.25, y, y+1.3, .02)
    E_.quad(dark, .45, 4.25, y+1.35, crown-.1, -.12)
    for i in range(6):
        v = .45+3.73*i/5
        E_.box(FRAME, v, v+.07, y+1.35, crown-.1, -.12, .02, E_.near, True)
    # Roof: slab and orange band flush with the set back storey, blue rail, pergola over the east home.
    y = crown
    a0, a1, ad = c0-.05, c1+.05, cd-.05
    edge = [(a0, ad), (a1, ad), (a1, slot), (W+.02, slot), (W+.02, D), (-.02, D), (-.02, slot), (a0, slot)]
    t.plano(soffit, [t.m(*p) for p in edge], y, False)
    pretiles(t, edge, y, orange, .92)
    t.plano(ROOF, [t.m(*p) for p in edge], y+.24)
    band = y+.92
    R0, R1 = t.cara((a0, ad), (a1, ad)), t.cara((a0, ad), (a0, slot))
    R2, R3 = t.cara((a1, ad), (a1, slot)), t.cara((0, slot), (W, slot), (W/2, D))
    sky = ('Metal', '6fa3ab')
    for f, a, b in ((R0, .05, mid0-a0), (R1, .05, slot-ad), (R2, 7.6, slot-ad), (O, slot+.1, D-.2), (E, slot+.1, D-.2), (R3, .1, a0), (R3, a1, W-.1)):
        n = max(1, round((b-a)/1.5))
        for i in range(n+1):
            v = a+(b-a-.05)*i/n
            f.box(sky, v, v+.05, band, band+(2.7 if i == 0 and f in (R0, R1) else 2.1), -.1, -.05, f.near, True)
        for i in range(5):
            f.box(sky, a, b, band+.3+.43*i, band+.34+.43*i, -.09, -.06, f.near if i < 4 else f.mid, True)
    roofc, low_ = ('Concrete', '5a463b'), band+1.6             # lower second pergola, set back behind the east rail
    bloque(t, roofc, [(W-5.2, 8.2), (W-1.8, 8.2), (W-1.8, 15.6), (W-5.2, 15.6)], low_, low_+.15, ('Concrete', '6b564a'), None, True)
    P_ = t.cara((W-1.95, 8.3), (W-1.95, 15.5), (W-4, 12))
    for i in range(16):
        v = (P_.width-.08)*i/15
        P_.box(('Concrete', '8f7a55'), v, v+.08, y+.24, low_, -.08, 0, P_.near, True)
    f0, e_ = 7.5-a0, 7.6
    cover = band+2.15
    for f, a, b in ((R0, f0, a1-a0-.1), (R2, .1, e_)):
        n = round((b-a)/.42)
        for i in range(n+1):
            v = a+(b-a-.08)*i/n
            f.box(('Concrete', 'c9ae6b'), v, v+.08, band, cover, -.18, -.1, f.near, True)
        f.box(('Concrete', '9b7f55'), a, b, cover-.2, cover, -.24, -.08, f.mid, True)
    for u, d in ((f0+a0+.1, ad+.15), (a1-.15, ad+.15), (a1-.15, e_+.6), (f0+a0+.1, e_+.6)):      # corner posts, also far away
        t.far.bar(('Concrete', '9b7f55'), t.m(u, d), t.e, .12, .12, y+.24, cover)
    bloque(t, ('Concrete', '5a463b'), [(f0+a0-.3, ad-.2), (a1+.2, ad-.2), (a1+.2, e_+1), (f0+a0-.3, e_+1)], cover, cover+.2, ('Concrete', '6b564a'), None, True)

    # Ground floor and mezzanine, set back under the first slab.
    g = t.suelo(W/2, 2.7)
    f = t.cara((.9, 2.7), (W-.5, 2.7), (W/2, 12))
    o = .9
    tile = ('Concrete', 'e4e2dc')
    for a, b in ((2.0, 2.9), (6.1, 6.9), (10.7, 11.4), (14.9, 15.8)):              # stone piers
        f.box(stone, a-o, b-o, t.base, s[0], -.3, .28, f.part, True)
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
    for a, b in ((2.0, 5.2), (6.0, 9.8), (10.5, 14.0)):        # floor edge under the doors
        f.box(tile, a, b, t.base, g+.02, -.35, .05, f.part, True)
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


def edificio():
    """Four storey corner block: corner bays with open galleries to the north, condensers under blue windows to the west."""
    t = Torre('w1348768379', 'Edificio 71', 1, 2)
    L = t.parte(t.ref)
    cream, white, sheet = ('Concrete', 'dadcc1'), ('Concrete', 'e9e9e2'), ('Concrete', 'c9c2a4')
    blue, brown, dark = ('Glass', '5892c0'), ('Glass', '6a5f52'), ('Glass', '3b3f40')
    slab, under, roof = (40.6, 43.5, 46.6), 49.5, 49.68        # floors of the upper storeys and the roof slab
    W, D = t.w, 17.63
    bare = ('Metal', 'dfe2dc')

    # West side.
    f = t.cara((0, 0), (0, D))
    big = [(a, b, y+1.1, y+2.85) for y in slab[1:] for a, b in ((3.7, 6.6), (10.9, 13.7))]
    high = [(8.2, 9.6, y+2.3, y+2.85) for y in slab[1:]]
    tint = [(3.8, 6.9, 41.65, 43.25), (11.3, 13.95, 41.65, 43.25)]
    g0 = t.suelo(0, 6)
    shop = [(3.8, 7.2, g0+.25, 39.5), (7.8, 12.4, g0, 39.3)]
    f.wall(cream, 0, D, t.base, slab[1], tint+shop, 0, .25, part=f.part)
    f.wall(cream, 2.3, D, slab[1], under, big+high, 0, .25, part=f.part)
    for a, b, lo, hi in big:                                   # two pairs of panes with a wider post between them
        f.quad(blue, a, b, lo, hi, -.25)
        m = (a+b)/2
        for v, w in ((a, .07), ((a+m)/2-.03, .06), (m-.08, .16), ((m+b)/2-.03, .06), (b-.07, .07)):
            f.box(FRAME, v, v+w, lo, hi, -.25, -.17, f.near, True)
        for v in (lo, hi-.06):
            f.quad(FRAME, a, b, v, v+.06, -.165, f.near)
    for a, b, lo, hi in high:
        f.quad(dark, a, b, lo, hi, -.25)
        f.box(FRAME, (a+b)/2-.05, (a+b)/2+.05, lo, hi, -.25, -.15, f.near, True)
    for a, b, lo, hi in tint:
        f.quad(brown, a, b, lo, hi, -.25)
        for i in range(4):
            v = a+(b-a-.07)*i/3
            f.box(('Metal', '8f8674'), v, v+.07, lo, hi, -.25, -.18, f.near, True)
    for (a, b, lo, hi), c in zip(shop, (dark, NIGHT)):
        f.quad(c, a, b, lo, hi, -.25)
        for v in (a, (a+b)/2-.04, b-.08):
            f.box(bare, v, v+.08, lo, hi, -.25, -.18, f.near, True)
    for a, b in ((0, .7), (6.95, 7.35), (10.2, 10.7), (14.0, 14.6)):
        f.box(cream, a, b, slab[0], under, 0, .13, f.mid, True)
    f.box(cream, .7, 3.5, slab[0], 48.05, 0, .13, f.mid, True)      # the corner stands proud of the window bays
    f.box(('Metal', '4b4a48'), 7.6, 7.78, slab[1]+.1, under-.15, 0, .16, f.near, True)
    for y in slab[1:]:                                         # two thin ledges per storey, each opening out from its north end
        for a, b in ((2.5, 7.85), (7.95, 15.5)):
            m = [(a, 0), (a, .3), (a+1.2, .85), (b, .85), (b, 0)]
            t.mid.solid(white, [f.at(u, y-.13, d) for u, d in m][::-1], [f.at(u, y, d) for u, d in m][::-1])
        for u in (3.9, 5.7, 11.0, 12.8):
            clima(f, u, y+.62, .1)

    # North side: bays at both ends, galleries between them.
    N = t.cara((0, 0), (W, 0))
    back = t.cara((0, 2.3), (W, 2.3))
    edge = [(0, -.28), (.6, -1.16), (4.2, -1.35), (5.3, -.33), (22.3, -.33), (23.2, -1.3), (27.4, -1.16), (W, -.28)]
    back.quad(cream, .2, W-.2, slab[0], under)
    for y in slab[1:]:
        bloque(t, white, [edge[0], (.03, 0), (.03, 2.3), (W-.03, 2.3), (W-.03, 0), *edge[:0:-1]], y-.2, y, ('Concrete', 'bdb8a8'), None, True)
        for (a, c), (b, d) in zip(edge, edge[1:]):             # bars between two rails
            a0, b0 = (a, c+.09), (b, d+.09)
            spans = [(a0, b0)] if b-a < 10 else [((5.3, -.24), (12.0, -.24)), ((19.5 if y == slab[1] else 15.3, -.24), (22.3, -.24))]
            for p, q in spans:
                g, n = t.cara(p, q), max(1, round(dist(p, q)/.15))
                for lo, hi, part in ((.92, 1.0, t.mid), (.1, .15, t.near)):
                    g.box(bare, 0, g.width, y+lo, y+hi, -.03, .03, g.mid if part is t.mid else g.near, True)
                for i in range(n):
                    v = g.width*(i+.5)/n
                    g.quad(bare, v-.018, v+.018, y+.15, y+.92, .02, g.near)
    for u in (4.7, 8.0, 12.1, 15.2, 19.4, 22.8):
        bloque(t, cream, [(u-.15, -.12), (u+.15, -.12), (u+.15, .2), (u-.15, .2)], t.base if 5 < u < 22 else slab[1], under, None, t.mid)
    for a, b in ((0, .2), (W-.2, W)):                          # end walls of the galleries, one with an opening below the eave
        bloque(t, cream, [(a, 0), (b, 0), (b, 2.3), (a, 2.3)], slab[1], 48.05 if a == 0 else under, cream)
    bloque(t, cream, [(0, 0), (.25, 0), (.25, .7), (0, .7)], 48.05, under)
    wins = ((1.1, 1.9, 1), (2.2, 3.9, 2), (4.3, 5.7, 2), (6.5, 7.2, 1), (8.15, 9.7, 2), (10.15, 12.0, 2), (15.3, 18.1, 3), (18.4, 19.2, 1), (20.0, 21.8, 2))
    for y in slab[1:]:
        for a, b, n in wins:
            if y == slab[1] and 15.2 < a < 19.3:
                continue
            back.quad(dark, a, b, y+1.3, y+2.55, .03, back.mid)
            for i in range(n+1):
                v = a+(b-a-.06)*i/n
                back.box(FRAME, v, v+.06, y+1.3, y+2.55, 0, .07, back.near, True)
            for i in range(7):                                 # louvres
                back.quad(('Glass', '5a5f60'), a+.05, b-.05, y+1.4+.17*i, y+1.44+.17*i, .05, back.near)
        # glazed part of the gallery: panel, two double windows, transom
        g = t.cara((12.1, -.1), (15.2, -.1))
        g.quad(('Concrete', '6f7780'), 0, g.width, y, y+.95, 0, g.mid)
        g.quad(('Glass', '9fb0b0'), 0, g.width, y+.95, y+2.7 if y == slab[1] else under, 0, g.mid)
        for i in range(5):
            v = (g.width-.1)*i/4
            g.box(FRAME, v, v+(.1 if i % 2 == 0 else .06), y+.95, y+2.85, .0, .07, g.near, True)
        for v in (.95, 2.15):
            g.box(FRAME, 0, g.width, y+v, y+v+.07, 0, .065, g.near, True)
    g = t.cara((15.3, -.1), (19.3, -.1))                       # closed part beside it on the lower gallery
    g.quad(sheet, 0, g.width, slab[1], slab[2]-.2, 0, g.mid)
    for i in range(1, 4):
        g.quad(('Concrete', 'a89f80'), i, i+.04, slab[1], slab[2]-.2, .02, g.near)
    # Second storey: both bays closed with brown glazing on a solid parapet, a terrace between them.
    lo, sill, hi = slab[0]-.2, 42.0, slab[1]-.2
    west = [(0, 0), (.6, -1.06), (4.15, -1.22), (5.2, -.1), (5.2, 2.3)]
    east = [(22.4, 2.3), (22.4, -.1), (23.25, -1.18), (27.35, -1.06), (W, 0)]
    for ring, inside in ((west, (2.5, 1)), (east, (25.5, 1))):
        t.plano(cream, [t.m(*p) for p in [*ring, (0, 2.3) if ring is west else (W, 2.3)]], lo, False)
        for k, (p, q) in enumerate(zip(ring, ring[1:])):
            g = t.cara(p, q, inside)
            side = k == (3 if ring is west else 0)
            g.quad(cream, 0, g.width, lo, hi if side else sill)
            if side:
                continue
            g.quad(brown, 0, g.width, sill, hi, -.03)
            n = 4 if g.width > 3 else 1
            for i in range(n+1):
                v = (g.width-.08)*i/n
                g.box(('Metal', 'a59c8b'), v, v+.08, sill, hi, -.03, .05, g.near, True)
            g.box(cream, 0, g.width, sill-.08, sill+.02, 0, .08, g.near, True)
    back.quad(('Concrete', '7d7a6a'), 5.2, 22.4, slab[0], hi, .02, back.mid)
    t.plano(('Concrete', 'bdb8a8'), [t.m(*p) for p in ((5.2, 0), (22.4, 0), (22.4, 2.3), (5.2, 2.3))], slab[0], True)
    g = t.cara((5.2, .05), (22.4, .05))
    g.quad(('Glass', 'a9babb'), 0, g.width, slab[0]+.12, slab[0]+.95, -.06, g.mid)
    g.box(bare, 0, g.width, slab[0]+.95, slab[0]+1.02, -.1, -.02, g.mid, True)
    for i in range(13):
        v = (g.width-.06)*i/12
        g.box(bare, v, v+.06, slab[0], slab[0]+.95, -.1, -.03, g.near, True)
    # Ground storey to the north: glazed shop under the awning; trees hide the rest, which stays plain.
    N.quad(cream, 0, W, t.base, slab[0])
    y0 = t.suelo(2.5, -.5)
    vidriera(N, .5, 5.0, y0, 39.3, .03, NIGHT, 1.1, (2.1,), part=N.mid)
    m = [(u, -1.35*sin(pi*(u-8.5)/8)) for u in (8.5, 9.5, 10.8, 12.5, 14.2, 15.5, 16.5)]
    bloque(t, white, m, 39.6, 40.0, None, t.mid, True)         # bowed entrance canopy, position within a metre

    # Canopy and awning round the street corner.
    can = [(-2.06, .77), (-.2, -1.3), (5.2, -1.3), (5.2, 0), (0, 0), (0, 13.1), (-1.6, 13.1)]
    bloque(t, white, can, 40.42, 40.6, white, None, True)
    for y_, u in ((40.62, 11.2), (40.62, 12.15)):
        clima(f, u, y_, .55)
    hot, pale = ('Concrete', '45423f'), ('Concrete', 'b3afa6')
    path = [((-1.62, 12.2), (-2.5, 12.2)), ((-2.06, .77), (-2.95, 1.0)), ((-.2, -1.3), (-.45, -2.0)), ((5.2, -1.3), (5.2, -2.0))]
    for k, ((a, b), (c, d)) in enumerate(zip(path, path[1:])):
        tone, n = hot if k == 0 else pale, 40 if k == 0 else 10
        m = [(*t.m(*a), 40.43), (*t.m(*c), 40.43), (*t.m(*d), 39.68), (*t.m(*b), 39.68)]
        for q in ((m[0], m[1], m[2]), (m[0], m[2], m[3])):
            t.far.face(tone, *q)
            t.far.face(shade_(tone), *[(x, z, h-.05) for x, z, h in q[::-1]])
        for i in range(1, n if k != 1 else 1):                 # corrugation
            v, e = i/n, .012
            at = lambda p, q, s_, h: (*t.m(p[0]+(q[0]-p[0])*s_, p[1]+(q[1]-p[1])*s_), h)
            m = [at(a, c, v-e, 40.47), at(a, c, v+e, 40.47), at(b, d, v+e, 39.72), at(b, d, v-e, 39.72)]
            t.near.face((tone[0], shade(tone[1], 1.35 if k == 0 else .85)), *m)
    for q in ([path[0][0], path[0][1]],):
        a, b = q
        m = [(*t.m(*a), 40.43), (*t.m(*b), 39.68), (*t.m(*a), 39.68)]
        t.mid.face(hot, *m)
        t.mid.face(hot, *m[::-1])

    # Oversailing roof slab; south and east sides have no photo.
    eave = [(-.5, D), (-.5, 14.8), (-1.03, 14.3), (-1.03, -.2), (.4, -1.46), (4.4, -1.55), (5.5, -.45), (22.1, -.45), (23.1, -1.5), (27.6, -1.46), (W+.3, -.2), (W+.1, D)]
    bloque(t, white, eave, under, roof, ('Concrete', 'b9b6ac'), None, True)
    t.cuerpo(cream, L, t.base, under, (0, 1))


def clima(f, u, y, d):
    """Large condenser with its round fan."""
    f.box(('Metal', 'd9dad4'), u, u+.85, y, y+.68, d, d+.38, f.near, True)
    m = [f.at(u+.36+.26*cos(pi*k/4), y+.34+.26*sin(pi*k/4), d+.4) for k in range(8)]
    f.near.face(('Metal', '55595a'), *(m[::-1] if not getattr(f, 'flip', False) else m[::-1]))


vita()
dali()
atrium()
esquina()
argentina()
edificio()

scene.build('P.H. Vita Bella, P.H. Dali Tower, P.H. Atrium, an unnamed tower, Edificio 71 and P.H. Vía Argentina in El Cangrejo', limit=110000, far_limit=8000)
