# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo norte · nine residential towers of upper Vía Argentina, one by one.

Mapped: positions, lot outlines, names and storey tags from OpenStreetMap, and the
outline of every podium, shaft and wing (building parts inside the lots). Each block
stands on its own mapped outline. Ground level comes from the shared terrain. No
height is mapped.
Measured on open street photos with solved camera poses, using mapped corners as
rulers and the tilt read from upright edges: roof and crown heights (1 to 3 m for
Mont Royale, Astoria, Terranova, Portanova, Argentina Tower and Torre El Cangrejo;
minus 3 to plus 10 m for Terrazas del Cangrejo, 2 m for Cristal Park and 5 m for
Vistanova, which is provisional),
storey pitch, window columns, balconies, bands, recesses and blank walls.
Estimated: depths of recesses, balconies, trays and slabs (their presence is seen, their
size is read from shadows), the lower shoulders of Astoria, podium heights of
Terranova, Portanova, Terrazas and the two lower Vistanova blocks, which storeys carry
an air conditioner, and the depth of the crowns. Four south-east sides are known from
one distant photo that shows only their upper storeys; the window and balcony columns
are continued down to the podium. Faces without a photo stay plain.
No names, signs or marks are modelled.

All heights below are metres of the shared terrain, not metres over the lot.
"""
from math import cos, dist, exp, pi, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Point, Polygon
from shapely.geometry.polygon import orient

from street_fronts import Front, shade
from street_kit import Scene, polygons

scene = Scene(__file__, 771)

WHITE, PLASTER = ('Concrete', 'efeee8'), ('Concrete', 'aca59d')
SLATE, ROOF, SOFFIT = ('Concrete', '6d727b'), ('Concrete', 'a5a29a'), ('Concrete', 'a89f95')
GLASS, NIGHT = ('Glass', '45525a'), ('Glass', '2c353b')
FRAME, RAIL, STEEL = ('Metal', 'e4e6e2'), ('Metal', '55595a'), ('Metal', '9aa0a1')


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

    def rect(self, u0, u1, d0, d1):
        return [self.m(u0, d0), self.m(u1, d0), self.m(u1, d1), self.m(u0, d1)]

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
        from shapely import constrained_delaunay_triangles, get_parts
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

    def xz(self, u, d=0):
        return self.at(u, 0, d)[:2]

    def jambas(self, color, u0, u1, y0, y1, r, d=0):
        part = self.part if r > .6 else self.mid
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

    def volado(self, color, u0, u1, ys, out=1.1, h=1.0, under=.2, part=None, glass=NIGHT, door=True):
        """Projecting balcony box per storey with a dark door behind."""
        for y in ys:
            self.box(color, u0, u1, y-under, y+h, out-.12, out, part or self.mid, True)
            self.box(color, u0, u1, y-under, y, 0, out-.12, self.mid)
            for a, b in ((u0, u0+.1), (u1-.1, u1)):
                self.box(color, a, b, y, y+h, 0, out-.12, self.near, True)
        if door:
            self.quad(glass, u0+.25, u1-.25, ys[0], ys[-1]+2.3, .05, self.mid)
            self.quad(FRAME, (u0+u1)/2-.04, (u0+u1)/2+.04, ys[0], ys[-1]+2.3, .09, self.near)

    def fachada(self, y0, y1, wall, bays=()):
        """Full-height wall with the tall openings (u0, u1) left free."""
        u = 0
        for a, b in [*sorted(b[:2] for b in bays), (self.width, self.width)]:
            if a-u > .01:
                self.quad(wall, u, a, y0, y1)
            u = b

    def nicho(self, color, u0, u1, y0, y1, r=.5, wall=WHITE):
        self.quad(color, u0, u1, y0, y1, -r)
        self.jambas(wall, u0, u1, y0, y1, r)
        self.part.face(wall, self.at(u1, y1, -r), self.at(u0, y1, -r), self.at(u0, y1, 0), self.at(u1, y1, 0))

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
    """One wall with its columns. bays as (kind, u0, u1, options); kinds as in Lado, c only leaves the wall open."""
    low = ys[0] if y0 is None else y0
    cut = [b for b in bays if b[0] in 'vhnc']
    f.fachada(low, top, color, [b[1:3] for b in cut])
    for kind, a, b, *o in bays:
        o = dict(o[0]) if o else {}
        use = ys[slice(o.pop('desde', 0), o.pop('hasta', len(ys)))]
        if kind == 'v':
            f.vanos(a, b, use, o.pop('wall', color), **o)
        elif kind == 'h':
            f.hueco(a, b, use, o.pop('depth', 1.5), o.pop('wall', color), **o)
        elif kind == 'n':
            f.nicho(o.get('color', SLATE), a, b, use[0], use[-1], o.get('r', .5), color)
        elif kind == 'p':
            f.puntos(a, b, use[:-1], **o)
        elif kind == 'b':
            f.volado(o.pop('color', WHITE), a, b, use[:-1], **o)
        if kind in 'vhn':
            for lo, hi in ((low, use[0]), (use[-1], top)):
                if hi-lo > .01:
                    f.quad(color, a, b, lo, hi)


def pisos(y0, y1, n):
    return [y0+(y1-y0)*k/n for k in range(n+1)]


def mata(part, p, y, r=.5, h=.8, color='5f7a3c', rng=Random(5)):
    """Shrub: overlapping rounded clumps with short shoots at the edge."""
    tone = lambda: ('Foliage', shade(color, rng.uniform(.75, 1.25)))
    for k in range(4):
        a, c = k*2.09+rng.random(), .45*r if k else 0
        q, top = (p[0]+cos(a)*c, p[1]+sin(a)*c), h*(rng.uniform(.55, .85) if k else 1)
        size = r*(.62 if k else .7)
        part.post(tone(), q, q, y, y+top*.55, size*.55, size, 6, False)
        part.post(tone(), q, (q[0]+cos(a)*.1*r, q[1]+sin(a)*.1*r), y+top*.55, y+top, size, size*.25, 6, False)
        part.face(tone(), *[(q[0]+cos(i*1.047)*size*.3, q[1]+sin(i*1.047)*size*.3, y+top-.01) for i in range(6, 0, -1)])
    for k in range(6):
        a = k*1.05+rng.random()*.5
        part.post(tone(), (p[0]+cos(a)*r*.6, p[1]+sin(a)*r*.6), (p[0]+cos(a)*r*1.15, p[1]+sin(a)*r*1.15), y+h*.35, y+h*rng.uniform(.5, .75), r*.16, .03, 4, False)


def remate(t, ring, y, color, h=1.0, top=ROOF):
    """Roof slab with a parapet whose top lies h over it."""
    t.plano(top, ring, y)
    t.pretil(color, ring, y, h)


def curva(f, color, pts, back, ys, **o):
    """Balcony with a bent or rounded front. pts as (u, out), back is the depth of the wall behind."""
    line = pts[::-1] if f.flip else pts
    for y in ys:
        f.t.onda(color, [f.xz(u, d) for u, d in line], [f.xz(u, back) for u, _ in line], y, **o)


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


def baranda(f, u0, u1, y, d, color=STEEL, h=1.0, lines=4, step=1.5):
    """Railing of horizontal tubes on posts."""
    for i in range(lines):
        v = y+h*(i+1)/lines
        f.box(color, u0, u1, v-.04, v, d-.04, d, f.near, True)
    n = max(1, round((u1-u0)/step))
    for i in range(n+1):
        u = u0+(u1-u0-.05)*i/n
        f.box(color, u, u+.05, y, y+h, d-.05, d, f.near, True)


def piso(t, color, u0, u1, d0, d1, lift=.05, part=None):
    """Open ground floor that follows the street grade between its four corners."""
    q = [(*t.m(u, d), t.suelo(u, d)+lift) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
    (part or t.far).face(color, *(q if area([p[:2] for p in q]) > 0 else q[::-1]))
    f = t.cara((u0, d0), (u1, d0))
    f.part.face(color, *[f.at(u, y) for u, y in ((f.width, t.base), (0, t.base), (0, t.suelo(u0, d0)+lift), (f.width, t.suelo(u1, d0)+lift))])


WALL = ('Concrete', 'e9e8e3')


def union(*rings):
    """Outer outline of several mapped parts that touch."""
    from shapely import union_all
    shape = union_all([Polygon(r).buffer(.06, join_style='mitre') for r in rings]).buffer(-.06, join_style='mitre')
    return list(orient(max(polygons(shape), key=lambda g: g.area), -1).exterior.coords)[:-1]


def dentro(ring, r):
    """Ring moved inwards by r metres, outwards when negative."""
    shape = max(polygons(Polygon(ring).buffer(-r, join_style='mitre')), key=lambda g: g.area)
    return list(orient(shape, -1).exterior.coords)[:-1]


def ocho(c, r, n=8, turn=.5):
    return [(c[0]+r*cos(2*pi*(k+turn)/n), c[1]+r*sin(2*pi*(k+turn)/n)) for k in range(n)]


def caja(c, a, b):
    return [(c[0]-a, c[1]-b), (c[0]+a, c[1]-b), (c[0]+a, c[1]+b), (c[0]-a, c[1]+b)]


def centro(ring):
    return Polygon(ring).centroid.coords[0]


def bloque(t, color, ring, y0, y1, top=ROOF, part=None, foot=False):
    t.prisma(color, [t.m(*p) for p in ring], y0, y1, top, part, foot)


def tronco(t, color, low, y0, high, y1, part=None):
    """Tapering tier between two rings with as many corners, lower ring first."""
    a, b = [t.m(*p) for p in low], [t.m(*p) for p in high]
    if area(a) > 0:
        a, b = a[::-1], b[::-1]
    for i in range(len(a)):
        p, q, r, s = a[i-1], a[i], b[i], b[i-1]
        (part or t.far).face(color, (*q, y0), (*p, y0), (*s, y1), (*r, y1))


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


def viseras(f, color, u0, u1, ys, y=2.42, out=.5, h=.24):
    """Solid hood over each window of a column."""
    for v in ys:
        f.box(color, u0-.15, u1+.15, v+y, v+y+h, 0, out, f.mid)


def linea(f, color, u0, u1, ys, h=.1, out=.05, part=None):
    for y in ys:
        f.quad(color, u0, u1, y-h/2, y+h/2, out, part or f.near)


def bandas(f, color, u0, u1, ys, h=.4, out=.42):
    """Floor slab that stands out from the wall and shades the windows below."""
    for y in ys:
        f.box(color, u0, u1, y-h/2, y+h/2, 0, out, f.mid)


def cuna(f, color, u0, u1, y, h, out, part):
    """Wedge-shaped hood: sloping top, flat underside, two cheeks."""
    part.face(color, f.at(u0, y+h, 0), f.at(u1, y+h, 0), f.at(u1, y, out), f.at(u0, y, out))
    part.face(color, f.at(u0, y, out), f.at(u1, y, out), f.at(u1, y, 0), f.at(u0, y, 0))
    part.face(color, f.at(u0, y, out), f.at(u0, y+h, 0), f.at(u0, y, 0))
    part.face(color, f.at(u1, y, 0), f.at(u1, y+h, 0), f.at(u1, y, out))


def sobre(ring, k, u0, u1, d0, d1):
    """Rectangle on the roof, measured along edge k and inwards from it."""
    p, q, o = ring[k], ring[(k+1) % len(ring)], centro(ring)
    w = dist(p, q)
    e = ((q[0]-p[0])/w, (q[1]-p[1])/w)
    n = (-e[1], e[0]) if (o[0]-p[0])*-e[1]+(o[1]-p[1])*e[0] > 0 else (e[1], -e[0])
    return [(p[0]+e[0]*u+n[0]*d, p[1]+e[1]*u+n[1]*d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]


def toldo(f, color, u0, u1, y0, y1, d0, d1, part):
    """Sloping awning from the wall to its lower outer edge, seen from both sides."""
    for h, up in ((0, 1), (-.08, 0)):
        q = [f.at(u0, y0+h, d0), f.at(u1, y0+h, d0), f.at(u1, y1+h, d1), f.at(u0, y1+h, d1)]
        part.face(color, *(q if up else q[::-1]))
    f.box(color, u0, u1, y1-.3, y1, d1-.05, d1, part, True)


def pretiles(t, ring, y, color, h=.9):
    t.pretil(color, [t.m(*p) for p in ring], y, h)


def aguja(t, c, y0, y1, r, color=('Metal', '6f5a50'), part=None):
    """Thin finial that ends in a point."""
    p = t.m(*c)
    (part or t.far).post(color, p, p, y0, y1, r, .03, 6, False)


def mont_royale():
    """Two mirrored white shafts over one blank podium, stepped crowns of unequal height."""
    t = Torre('w1348408661', 'Mont Royale', 4, 3)
    S, N, pod = (t.parte(r) for r in ('w1348408677', 'w1348408678', 'w1348408679'))
    white, grey, stone = ('Concrete', 'efeee9'), ('Concrete', 'b9b5ab'), ('Concrete', 'c9c5ba')
    dark, blue = ('Concrete', '77797c'), ('Glass', '55697a')
    deck = 56.2
    base = union(pod, S, N)
    bloque(t, white, base, t.base, deck)
    pretiles(t, base, deck, white, .9)
    west = max(range(len(base)), key=lambda k: dist(base[k], base[(k+1) % len(base)]))
    f = t.lado(base, west)
    for a, b in ((5.9, 8.9), (9.9, 13.0)):              # two slots side by side under the deck
        f.quad(('Concrete', '3c3e40'), a, b, 55.3, 55.85, .04, f.mid)
        f.box(white, a-.1, b+.1, 55.16, 55.3, 0, .16, f.near)
        f.box(white, a-.1, b+.1, 55.85, 55.97, 0, .16, f.near)
    win = dict(cols=2, sill=.95, head=.5, r=.22, glass=NIGHT)
    for ring, n, roof, side in ((N, 18, 111.1, 1), (S, 17, 107.3, 0)):
        ys = pisos(60.0, roof, n)
        top = roof+.5
        slats = dict(depth=1.3, back=dark, solid=False, rail=('Metal', '77797b'), h=1.05, under=.3, front=('Concrete', 'c3c3c2'), door=(.06, .94), glass=('Glass', '4b555d'))
        # Edge numbers of the two parts run in opposite senses, so each side lists its own.
        plan = ((9, True, [('p', 1.75, 2.3, dict(lo=1.35, hi=1.95, desde=3, hasta=-2))]), (7, True, [('v', 1.1, 3.3, dict(win, glass=GLASS))]),
                (5, False, [('v', .45, 2.4, win)]), (4, False, [('v', .45, 2.3, win)]),
                (2, False, [('h', .3, 3.8, slats)]), (0, True, [('v', .75, 2.9, win)])) if side else \
               ((0, False, [('v', 2.3, 4.5, win)]), (2, False, [('h', .3, 3.9, slats)]), (4, False, [('v', .45, 2.3, win)]),
                (5, False, [('v', .4, 2.3, win)]), (7, False, [('v', 1.0, 3.3, dict(win, glass=GLASS))]),
                (9, False, [('p', 1.3, 1.85, dict(lo=1.35, hi=1.95, desde=3, hasta=-2))]))
        done = []
        for k, back, bays in plan:
            f = cara(t, ring, k, ys, top, white, bays, deck, back)
            done.append(k)
            if bays[0][0] == 'h':
                for y in ys[1:-1]:                      # slatted screens beside the glass
                    for i in range(7):
                        f.quad(('Metal', '8d8f90'), .5+i*.45, .62+i*.45, y+1.1, y+2.45, -.9, f.near)
                f.box(white, 0, f.width, top-.9, top, 0, .25, f.mid)
            if k in (4, 5):
                aires(f, 2.0 if k == 5 else .1, [y+.1 for y in ys[1:-2]], 0, .45)
            if k == 9:
                # Flat panel over the lowest storeys, with a moulding on top and one line of small slots.
                w, b0 = f.width, 69.5 if side else 65.6
                f.box(white, 0, w, deck, b0, 0, 1.1, f.part)
                f.box(white, -.1, w+.1, b0, b0+.3, 0, 1.3, f.mid)
                f.box(white, -.1, w+.1, deck, deck+.5, 0, 1.2, f.near)
                u = w/2
                f.quad(('Concrete', '8b8c8c'), u-.28, u+.28, b0-8.5, b0-.6, 1.13, f.mid)
                for y in pisos(b0-8.5, b0-.6, 6)[:-1]:
                    f.quad(NIGHT, u-.17, u+.17, y+.2, y+1.1, 1.16, f.near)
                    f.box(white, u-.28, u+.28, y-.06, y+.06, 1.1, 1.24, f.near)
                for y in ys[-3:-1]:                     # wider windows in the two top storeys
                    f.quad(GLASS, .8, 2.2, y+.9, y+2.2, .07, f.mid)
            if k in (0, 7):
                f.box(grey, 3.9 if k == 7 else 4.9, 4.2 if k == 7 else 5.2, ys[1], top, 0, .18, f.mid)
        if side:
            # North front: bowed balconies between two glazed columns, belt across the front, three plain storeys under it.
            f = t.lado(ring, 10)
            hi, belt = [y for y in ys if y > 71], (69.9, 71.1)
            lo = [y for y in ys if y < 69.5]
            glass = dict(cols=3, sill=.8, head=.45, r=.35, glass=blue, part=f.mid)
            pano(f, ys, top, white, [('v', 1.0, 3.7, glass), ('c', 5.4, 16.4), ('v', 19.0, 21.6, glass)], deck)
            f.vanos(5.4, 16.4, lo, white, **dict(glass, cols=6, glass=NIGHT, trans=1.5))
            f.quad(white, 5.4, 16.4, deck, lo[0])
            f.quad(white, 5.4, 16.4, lo[-1], belt[0])
            f.nicho(dark, 5.4, 16.4, belt[1], top-.5, 1.4, white)
            f.quad(white, 5.4, 16.4, top-.5, top)
            f.quad(NIGHT, 5.7, 16.1, hi[0], hi[-1]-.2, -1.34, f.mid)
            for i in range(9):
                u = 5.7+i*10.3/8
                f.box(FRAME, u, u+.1, hi[0], hi[-1], -1.34, -1.22, f.near, True)
            for a, b in ((1.0, 3.7), (19.0, 21.6)):     # no window in the storey behind the belt
                f.quad(white, a, b, lo[-1], belt[0], .02, f.mid)
            f.box(white, -.1, f.width+.1, *belt, 0, .55, f.part)
            f.box(white, -.1, f.width+.1, belt[1], belt[1]+.16, 0, .7, f.mid)
            pts = [(5.3+11.2*i/10, .1+1.5*sin(pi*i/10)) for i in range(11)]
            pale = ('Concrete', 'b9bcbe')
            curva(f, pale, pts, 0, hi[:-1], h=.8, under=.28, rail=True)
            for y in hi[:-1]:                           # floor of each balcony inside the recess
                f.near.face(PLASTER, f.at(5.4, y, -1.4), f.at(16.4, y, -1.4), f.at(16.4, y, 0), f.at(5.4, y, 0))
                f.mid.face(SOFFIT, f.at(16.4, y-.28, -1.4), f.at(5.4, y-.28, -1.4), f.at(5.4, y-.28, 0), f.at(16.4, y-.28, 0))
            f.box(white, 10.75, 11.05, belt[1], hi[-1], 1.5, 1.72, f.mid, True)
            done.append(10)
        else:
            # South front, seen only from the south-east: arched bay of balconies between three window columns.
            hi = top-1.5
            f = cara(t, ring, 10, ys, top, white, [('v', 1.2, 3.6, win), ('c', 5.6, 14.6), ('v', 16.6, 18.0, dict(win, cols=1)), ('v', 19.3, 21.3, win)], deck)
            f.quad(white, 5.6, 14.6, hi, top)
            f.jambas(white, 5.6, 14.6, deck, hi, 1.1)
            f.quad(NIGHT, 5.6, 14.6, deck, ys[-3], -1.1)
            f.quad(('Glass', '8199a6'), 5.6, 14.6, ys[-3], hi, -1.1)
            f.part.face(SOFFIT, *[f.at(u, hi, d) for u, d in ((14.6, -1.1), (5.6, -1.1), (5.6, 0), (14.6, 0))])
            f.quad(white, 5.6, 14.6, deck, ys[0]-.25, 0, f.part)
            for y in ys[:-2]:
                f.box(white, 5.6, 14.6, y-.25, y+.85, -.25, 0, f.mid, True)
                f.mid.face(white, *[f.at(u, y, d) for u, d in ((5.6, -1.1), (14.6, -1.1), (14.6, -.25), (5.6, -.25))])
            f.box(white, 10.7, 11.3, deck, hi, -1.1, .05, f.part, True)
            bow = [(5.6+1.9*(1-cos(pi/2*i/5)), hi-1.9+1.9*sin(pi/2*i/5)) for i in range(6)]
            for (u, y), (v, z) in zip(bow, bow[1:]):    # rounded west corner of the bay
                f.part.face(white, f.at(u, y), f.at(v, z), f.at(5.6, hi))
            f.box(white, 5.3, 17.5, hi, hi+.3, 0, .4, f.mid)
            done.append(10)
        t.cuerpo(white, ring, deck, top, done)
        t.plano(ROOF, [t.m(*p) for p in ring], top)
        pretiles(t, ring, top, white, .7)
        # Crown: two plinths, a sloping storey with a framed grey panel, cap slab and mast.
        c = centro(dentro(ring, .4))
        a, b, cap, tip = (7.0, 5.8, 124.5, 129.3) if side else (5.8, 4.8, 119.6, 122.0)
        bloque(t, white, caja(c, a+1, b+1), top, top+1.6)
        bloque(t, stone, caja(c, a+.5, b+.5), top+1.6, top+2.8)
        y0, h = top+2.8, cap-.7-top-2.8
        tiers = [(0, 0, 0), (1.5, 1.2, .34), (2.7, 2.0, .72), (3.1, 2.3, 1)]
        for (a0, b0, u), (a1, b1, v) in zip(tiers, tiers[1:]):   # sloping shoulders that end upright
            tronco(t, white, caja(c, a-a0, b-b0), y0+h*u, caja(c, a-a1, b-b1), y0+h*v)
        bloque(t, white, caja(c, a-2.6, b-1.8), cap-.7, cap, ROOF, None, True)
        for k in range(4):                              # grey panel in a white frame on each slope
            low, mid_, high = (caja(c, a-p+.05, b-q+.05) for p, q, _ in tiers[:3])
            edge = lambda ring, s: mover(ring[k], ring[(k+1) % 4], s*dist(ring[k], ring[(k+1) % 4]))
            for lo, hi, u, v in ((low, mid_, .04, .34), (mid_, high, .34, .72)):
                q = [(*t.m(*edge(lo, .16)), y0+h*u), (*t.m(*edge(lo, .84)), y0+h*u), (*t.m(*edge(hi, .84)), y0+h*v), (*t.m(*edge(hi, .16)), y0+h*v)]
                turn = area([t.m(*x) for x in low]) < 0
                t.mid.face(grey, *(q[::-1] if turn else q))
        m = (c[0]+a-3.6, c[1]-b+3.0)
        bloque(t, white, caja(m, .8, .8), cap, cap+(tip-cap)*.45, white)
        aguja(t, m, cap+(tip-cap)*.45, tip, .22, ('Metal', 'd9d9d4'))


def astoria():
    """White shaft with one blue glass front, shouldered roof and a tall framed crown."""
    t = Torre('w1348568210', 'Astoria', 5, 6)
    A, B, pod = (t.parte(r) for r in ('w1348568211', 'w1348568212', 'w1348568213'))
    white, sand, cream = ('Concrete', 'ebeae6'), ('Concrete', 'c6bfb2'), ('Concrete', 'e6ddcb')
    blue, black = ('Glass', '2f5f96'), ('Glass', '20262c')
    deck, roof, step, neck = 66.0, 128.5, 135.5, 149.6
    base = union(pod, A, B)
    bloque(t, white, base, t.base, deck)
    pretiles(t, base, deck, white, 1.0)
    ys = pisos(deck, 128.2, 19)
    win = dict(cols=2, sill=.95, head=.5, r=.25, glass=NIGHT)
    # South-west face: photos show two window columns in the gaps between the towers in front. The rest stays plain.
    f = cara(t, A, 9, ys, roof, white, [('v', 3.2, 5.6, win), ('v', 9.0, 10.9, win)], deck)
    f.box(sand, 6.6, 7.35, deck, roof-4, 0, .28, f.mid)
    strip, open_ = dict(cols=4, sill=.5, head=.3, r=.3, glass=('Glass', '56645f')), dict(depth=1.7, back=('Concrete', '6c6f70'), h=.75, under=.3, door=(.1, .9), front=white)
    # North face beside the blue sheet: glazed strip, three storeys of curved balconies, open corners under the roof.
    at = lambda f, u: f.width-u
    for k, east in ((6, True), (8, False)):
        back = not east
        a, b = ys.index(min(ys, key=lambda y: abs(y-109.5))), ys.index(min(ys, key=lambda y: abs(y-119.0)))
        corner = ('v', .7, 2.7, win)
        for low, zs, top, bays in ((deck, ys[:a+1], ys[a], [corner]), (ys[a], ys[a:b+1], ys[b], [corner]), (ys[b], ys[b:17], ys[16], [corner]), (ys[16], ys[16:], roof, [('h', .4, 3.0, open_)])):
            w = t.lado(A, k).width
            if east:
                bays = [*bays, ('h', 4.1, w-.25, dict(open_, h=0, depth=1.5)) if zs[0] == ys[a] and top == ys[b] else ('v', 4.1, w-.25, strip)]
            f = cara(t, A, k, zs, top, white, bays, low, back)
        if east:
            pts = [(4.1+(w-4.35)*i/8, .05+1.15*sin(pi*i/8)**.8) for i in range(9)]
            curva(f, white, pts, 0, ys[a:b], h=.7, under=.3, rail=False)
            f.box(white, 3.45, 3.85, deck, roof, 0, .45, f.part)
    t.cuerpo(white, A, deck, roof, (6, 7, 8, 9))
    # Blue front: one sheet from the deck to the crown, mullions and white lines over it.
    h = t.lado(A, 7)
    h.quad(blue, 0, h.width, deck, 155.0)
    for i in range(9):
        u = (h.width-.1)*i/8
        h.box(('Metal', '3d5d84'), u, u+.1, deck, 155, 0, .07, h.near)
    for y in pisos(deck, 155, 27)[1:-1]:
        h.quad(('Glass', shade(blue[1], .78)), 0, h.width, y-.55, y+.35, .03, h.mid)
        h.box(('Metal', '3d5d84'), 0, h.width, y-.6, y-.53, 0, .08, h.near)
    for u in (1.9, h.width-2.15):
        h.box(white, u, u+.25, deck, 150, 0, .2, h.mid)
    for y in (80, 96.3, 112.5, 128.8, 145):
        h.box(white, 1.9, h.width-1.9, y, y+.25, 0, .18, h.mid)
    t.plano(ROOF, [t.m(*p) for p in A], roof)
    pretiles(t, A, roof, white, .8)
    # Second shoulder, set in from both ends. Its corners are open to the north.
    p, q, L, o = A[7], A[8], dist(A[7], A[8]), centro(A)
    e = ((q[0]-p[0])/L, (q[1]-p[1])/L)
    n = (-e[1], e[0]) if (o[0]-p[0])*-e[1]+(o[1]-p[1])*e[0] > 0 else (e[1], -e[0])
    local = lambda r: ((r[0]-p[0])*e[0]+(r[1]-p[1])*e[1], (r[0]-p[0])*n[0]+(r[1]-p[1])*n[1])
    ends = [local(r)[0] for r in A]
    lo, hi = min(ends)+2.6, max(ends)-2.6
    clip = Polygon([(p[0]+e[0]*a+n[0]*b, p[1]+e[1]*a+n[1]*b) for a, b in ((lo, -9), (hi, -9), (hi, 60), (lo, 60))])
    shoulder = list(orient(max(polygons(Polygon(A).intersection(clip)), key=lambda g: g.area), -1).exterior.coords)[:-1]
    zs = pisos(roof, step-.3, 2)
    for k in range(len(shoulder)):
        g = t.lado(shoulder, k)
        (a, c), (b, d) = local(shoulder[k]), local(shoulder[(k+1) % len(shoulder)])
        north = abs(c) < .6 and abs(d) < .6
        if north and abs((a+b)/2-L/2) > L/2:            # beside the blue sheet
            cara(t, shoulder, k, zs, step, white, [('h', .35, 2.6, open_)], roof, abs(a-L/2) < abs(b-L/2))
        elif not north:
            g.quad(white, 0, g.width, roof, step)
    t.plano(ROOF, [t.m(*p) for p in shoulder], step)
    pretiles(t, shoulder, step, white, .7)
    cap0, cap = 157.0, 160.5
    w = t.lado(B, 11)
    W = w.width
    slot = [(3.4, W-3.4, 133.6, 135.5), (2.6, W-2.6, 142.9, 144.1), (2.6, W-2.6, 145.9, 147.1), (1.9, W-1.9, 149.0, 150.9), (2.1, W-2.1, 151.9, 156.6)]
    w.wall(cream, 0, W, roof, 148.2, slot[:3], reveal=.5)
    w.wall(white, 1.15, W-1.15, 148.2, cap0, slot[3:], reveal=1.2)
    # Dark open corners beside the two posts of the frame.
    g0, g1 = t.lado(B, 0), t.lado(B, 10)
    for g, a, b in ((w, 0, 1.15), (w, W-1.15, W), (g0, 0, 1.15), (g1, g1.width-1.15, g1.width)):
        g.quad(('Concrete', '3b3f45'), a, b, 148.2, cap0, -1.15)
    for a in (0, W-1.15):
        for y, up in ((148.2, True), (cap0, False)):
            t.plano(white, [w.xz(u, d) for u, d in ((a, 0), (a+1.15, 0), (a+1.15, -1.15), (a, -1.15))], y, up)
    for a, b, lo, hi in slot:
        w.quad(black, a, b, lo, hi, -.5 if hi < 148 else -1.2)
        for i in range(1, 4):
            u = a+(b-a)*i/4
            w.box(('Metal', '4a5057'), u, u+.08, lo, hi, -.45 if hi < 148 else -1.15, -.35 if hi < 148 else -1.0, w.near)
    w.box(('Concrete', '9b8f78'), -.3, W+.3, 139.3, 140.1, 0, .5, w.part)
    w.box(cream, -.2, W+.2, 140.1, 141.3, 0, .3, w.part)
    for a, b in ((1.15, 2.05), (W-2.05, W-1.15)):
        w.box(white, a, b, 148.2, cap0, 0, .35, w.part)
    t.cuerpo(white, B, roof, cap0, (0, 2, 4, 5, 8, 10, 11))
    n = t.lado(B, 2)
    n.quad(white, 0, n.width, 155.0, cap0)
    zs = pisos(step, 156.4, 6)
    g = cara(t, B, 4, zs, cap0, white, [('v', .5, 3.9, strip)], roof, True)
    g.box(white, g.width-.35, g.width+.15, roof, cap0, 0, .4, g.part)
    g = cara(t, B, 5, zs, cap0, white, [('h', .5, 3.6, dict(open_, h=.5))], roof)
    g.box(white, 3.9, g.width, roof, neck, 0, .9, g.part)   # the crown steps in over this level
    g.box(white, 0, 3.9, neck-.25, neck, 0, .9, g.mid)
    w.box(white, W-1.9, W, roof, neck, 0, .9, w.part)
    deep = dict(strip, glass=('Glass', '2b3f58'))       # dark glazed north-west corner
    cara(t, B, 0, zs[:4], 148.2, white, [('v', .5, 3.7, deep)], roof)
    g = cara(t, B, 0, zs[4:], cap0, white, [('c', 0, 1.15), ('v', 1.5, 3.7, deep)], 148.2)
    g1.quad(white, 0, g1.width, roof, 148.2)
    g1.quad(white, 0, g1.width-1.15, 148.2, cap0)
    # South-east side of the crown: glazed bay between two columns of small balconies, one tall sheet on top.
    small = dict(open_, h=.9, depth=1.2)
    cara(t, B, 8, zs[:5], zs[4], white, [('h', .4, 2.7, small), ('v', 3.2, 8.4, dict(strip, cols=6, glass=('Glass', '8fa2bd'), part='far')), ('h', 8.8, 10.8, small)], roof)
    g = t.lado(B, 8)
    g.wall(white, 0, g.width, zs[4], cap0, [(1.8, 10.6, zs[4]+.3, 156.5)], reveal=.6)
    g.quad(('Glass', '4a5b7c'), 1.8, 10.6, zs[4]+.3, 156.5, -.6)
    for i in range(1, 5):
        u = 1.8+8.8*i/5
        g.box(('Metal', '5c6270'), u, u+.1, zs[4]+.3, 156.5, -.6, -.48, g.near)
    top = dentro(B, -.5)
    bloque(t, white, top, cap0+.4, cap0+1.2, ROOF, None, True)
    bloque(t, white, dentro(B, .6), cap0, cap0+.4, None, t.mid)
    inner = dentro(B, 1.4)
    bloque(t, white, inner, cap0+1.2, cap-.5)
    bloque(t, ('Concrete', 'd8d6cf'), dentro(B, 1.0), cap-.5, cap, ROOF, None, True)


def techo(t, c, r, y0, y1, tip, tile, drum, turn=.5):
    """Bell-shaped tiled roof over an eight-sided drum, with lantern and mast."""
    h = y1-y0
    bloque(t, drum, ocho(c, r+.45, 8, turn), y0-.5, y0, tile, None, True)
    rings = [(r+.25, 0), (r*.72, .28), (r*.44, .6), (r*.24, 1)]
    for (a, u), (b, v) in zip(rings, rings[1:]):
        tronco(t, tile, ocho(c, a, 8, turn), y0+h*u, ocho(c, b, 8, turn), y0+h*v)
    for i in range(8):                                  # ridge tiles
        a = 2*pi*(i+turn)/8
        for (p, u), (q, v) in zip(rings, rings[1:]):
            A, B = (t.m(c[0]+s*cos(a), c[1]+s*sin(a)) for s in (p, q))
            t.near.tube((tile[0], shade(tile[1], .8)), [(*A, y0+h*u+.05), (*B, y0+h*v+.05)], .09, 4)
    z = r*.24
    bloque(t, ('Concrete', '7b4a38'), ocho(c, z+.3, 8, turn), y1, y1+.35, tile, None, True)
    aguja(t, c, y1+.35, tip, max(.28, z*.55), ('Metal', '7d4b3b'))


def terranova():
    """Cream shaft of three mapped blocks, bright full-height pilasters, bell roof and mast."""
    t = Torre('w1348634165', 'Terranova', 1, 3)
    A, M, C, pod = (t.parte(r) for r in ('w1348634166', 'w1348634167', 'w1348634168', 'w1348634169'))
    cream, pale, tan = ('Concrete', 'd9c4a4'), ('Concrete', 'f0e6d0'), ('Concrete', 'b59c80')
    tile, brown = ('Concrete', 'c9733f'), ('Concrete', '5b463a')
    deck, pitch = 63.3, 3.31
    bloque(t, pale, union(pod, A, M, C), t.base, deck)
    pretiles(t, union(pod, A, M, C), deck, pale, 1.0)
    win = dict(cols=2, sill=1.0, head=.55, r=.25, glass=NIGHT)
    band = dict(depth=1.3, back=tan, under=.35, h=1.0, door=(.08, .92))
    roof = 146.4
    ys = [roof-.9-pitch*k for k in range(25, -1, -1)]
    # Long west face of the tall block.
    f = cara(t, C, 0, ys, roof, cream, [('v', 2.0, 4.3, win), ('v', 7.0, 8.1, dict(win, cols=1)), ('h', 8.9, 17.1, dict(band, depth=1.0, h=.9, under=.45, front=cream)),
                                        ('v', 20.5, 22.3, win)], deck)
    for a, b in ((4.7, 6.1), (18.2, 19.5)):
        f.box(pale, a, b, deck, roof, 0, .4, f.part)
    linea(f, pale, 1.8, 4.5, ys[1:-1], .2, .07)
    # North faces: long dark openings under floor slabs that stand out.
    wide = dict(win, cols=4, sill=.6, head=.4, r=.4, frame=RAIL, part='far')
    g = cara(t, C, 1, ys, roof, cream, [('v', .35, 5.25, wide), ('v', 5.55, 10.45, wide)], deck)
    bandas(g, pale, 0, g.width, ys[1:-1])
    # The south block drops in two steps, seen from the north (1228731741865938) and the south-east (7937277666311734).
    m = lambda p, q, s: (p[0]+(q[0]-p[0])*s, p[1]+(q[1]-p[1])*s)
    near_, far_, cut = 133.0, 140.0, 10.3/22.5
    i, j = m(M[0], M[1], cut), m(M[3], M[2], cut)
    end, rest = [M[0], i, j, M[3]], [i, M[1], M[2], j]
    zs = [y for y in ys if y < far_-.3]
    h = cara(t, rest, 1, zs, far_, cream, [('v', .35, 4.4, wide), ('v', 4.7, 8.75, wide)], deck)
    bandas(h, pale, 0, h.width, zs[1:])
    zs = [y for y in ys if y < near_-.3]
    low = sum(y < 118.5 for y in zs)                    # balconies start five storeys under this roof
    h = cara(t, end, 3, zs, near_, cream, [('h', 2.6, 7.9, dict(band, front=pale, hasta=low))], deck)
    h.box(pale, 8.1, h.width, deck, 118.5, 0, .35, h.part)
    cara(t, C, 3, ys, roof, cream, [('v', .8, 2.4, dict(win, cols=1, hasta=low))], deck)
    t.cuerpo(cream, C, deck, roof, (0, 1, 3))
    t.cuerpo(cream, rest, deck, far_, (0, 1, 3))
    t.cuerpo(cream, end, deck, near_, (0, 1, 3))
    t.lado(rest, 3).quad(cream, 0, dist(j, i), near_, far_)
    for ring, y in ((C, roof), (rest, far_), (end, near_)):
        t.plano(ROOF, [t.m(*p) for p in ring], y)
        pretiles(t, ring, y, pale, .9)
    # Lower west block: the north part stands five storeys over the south part.
    long_ = dist(A[0], A[1])
    s = 14/long_
    low, high = [A[0], m(A[0], A[1], s), m(A[3], A[2], s), A[3]], [m(A[0], A[1], s), A[1], A[2], m(A[3], A[2], s)]
    for ring, top in ((low, 101.0), (high, 116.6)):
        zs = [top-.5-pitch*k for k in range(int((top-.5-deck)/pitch), -1, -1)]
        bays = [('v', 1.6, 4.0, win), ('v', 5.4, 7.6, win), ('h', 9.0, 13.0, dict(band, depth=2.0, solid=False, rail=RAIL))] if ring is low else \
               [('h', .9, 7.2, dict(band, front=pale))]
        e = cara(t, ring, 0, zs, top, cream, bays, deck)
        if ring is high:
            e.quad(NIGHT, .9, 7.2, top-3.1, top-1.5, .05, e.mid)
            e.box(pale, 0, e.width, top-.5, top+.2, 0, .3, e.mid)
            n = cara(t, ring, 1, zs, top, cream, [('v', .35, 4.4, wide), ('v', 4.7, 8.75, wide)], deck)
            bandas(n, pale, 0, n.width, zs[1:-1])
        t.cuerpo(cream, ring, deck, top, (0, 1) if ring is high else (0,))
        t.plano(ROOF, [t.m(*p) for p in ring], top)
        pretiles(t, ring, top, pale, .9)
    # Crown over the tall block. Eight photos put the mast at 12.4 m along and 4.8 m across that block.
    x, y = [((C[k][0]-C[0][0])/dist(C[0], C[k]), (C[k][1]-C[0][1])/dist(C[0], C[k])) for k in (1, 3)]
    at = lambda a, b: (C[0][0]+x[0]*a+y[0]*b, C[0][1]+x[1]*a+y[1]*b)
    def planta(a, b, ca=12.4, cb=4.8, cut=0):
        q = [(-a, -b), (a, -b), (a, b), (-a, b)] if not cut else \
            [(-a, -b+cut), (-a+cut, -b), (a-cut, -b), (a, -b+cut), (a, b-cut), (a-cut, b), (-a+cut, b), (-a, b-cut)]
        return [at(ca+u, cb+v) for u, v in q]
    c = at(12.4, 4.8)
    bloque(t, cream, planta(6.0, 1.25, 14.5, 12.05), near_, 148.0)   # step beside the crown, over the south block
    bloque(t, cream, planta(8.8, 5.1, 12.4, 5.4), roof, 150.2)
    bloque(t, brown, planta(9.0, 5.3, 12.4, 5.4), 149.5, 150.2, ROOF, None, True)
    drum = planta(6.8, 5.8, cb=6.1, cut=2.6)
    bloque(t, pale, drum, 148.0, 157.0)
    for k in range(8):
        e = t.lado(drum, k)
        if e.width > 3:
            e.quad(NIGHT, 1.0, e.width-1.0, 151.6, 153.4, .05, e.mid)
        e.box(cream, 0, e.width, 154.2, 155.0, 0, .2, e.mid)
    for a, b in ((-1, 1.1), (1, 1.1), (1, 9.7), (-1, 9.7)):
        q = at(12.4+a*7.9, b)
        bloque(t, pale, caja(q, .7, .7), 150.2, 152.2, pale, t.mid)
        aguja(t, q, 152.2, 153.6, .4, tile, t.mid)
    techo(t, c, 5.7, 157.2, 164.2, 173.8, tile, pale)


def portanova():
    """Cream shaft with notched plan, set-back top storeys, tiled roof, lantern and mast."""
    t = Torre('w1348714261', 'Portanova', 11, 9)
    P, pod = t.parte('w1348714262'), t.parte('w1348714275')
    cream, pale, tan = ('Concrete', 'd3bfab'), ('Concrete', 'ece1d0'), ('Concrete', 'a8937e')
    tile = ('Concrete', 'c4785a')
    deck, roof = 53.9, 125.0
    base = union(pod, P)
    bloque(t, pale, base, t.base, deck)
    pretiles(t, base, deck, pale, 1.0)
    ys = pisos(deck, roof-.6, 22)
    win = dict(cols=2, sill=1.0, head=.55, r=.25, glass=NIGHT)
    band = dict(depth=1.3, back=tan, under=.35, h=1.0, door=(.08, .92), front=pale)
    wide = dict(win, cols=5, sill=.6, head=.4, r=.4, frame=RAIL, part='far')
    faces = {17: [('h', 2.4, 5.9, band)], 0: [('v', .5, 2.9, win), ('v', 3.9, 4.7, dict(win, cols=1))],
             16: [('v', .5, 7.5, wide), ('v', 7.9, 14.9, wide)], 14: [('v', .4, 6.2, wide)],
             12: [('v', .5, 6.15, wide), ('v', 6.55, 12.2, wide)],
             1: [('h', .6, 4.9, band)], 3: [('v', 1.3, 3.0, win)]}   # south-east end, seen only in 7937277666311734
    for k, bays in faces.items():
        f = cara(t, P, k, ys, roof, cream, bays, deck)
        if k in (12, 14, 16):                           # north faces: floor slabs stand out and shade the openings
            bandas(f, pale, 0, f.width, ys[1:-1])
        else:
            linea(f, pale, .15, f.width-.15, ys[1:-1], .3, .09, f.mid)
    t.cuerpo(cream, P, deck, roof, tuple(faces))
    t.plano(ROOF, [t.m(*p) for p in P], roof)
    pretiles(t, P, roof, pale, .9)
    c = centro(P)
    body = caja(c, 9.2, 9.2)
    from shapely import intersection
    step = list(orient(max(polygons(intersection(Polygon(body), Polygon(dentro(P, .8)))), key=lambda g: g.area), -1).exterior.coords)[:-1]
    bloque(t, cream, step, roof, 130.4)
    for k in range(len(step)):
        e = t.lado(step, k)
        if e.width > 5:
            e.box(pale, 0, e.width, 129.6, 130.5, 0, .25, e.mid)
            e.quad(NIGHT, e.width*.2, e.width*.8, 126.3, 128.2, .05, e.mid)
    drum = ocho(c, 6.6)
    bloque(t, pale, drum, 130.4, 134.6)
    for k in range(8):
        e = t.lado(drum, k)
        e.quad(NIGHT, 1.0, e.width-1.0, 131.4, 133.4, .05, e.mid)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):   # corner finials
        q = (c[0]+a*5.9, c[1]+b*5.9)
        bloque(t, pale, caja(q, .7, .7), 130.4, 133.4, pale, t.mid)
        aguja(t, q, 133.4, 136.0, .4, tile, t.mid)
    techo(t, c, 6.1, 135.0, 143.2, 154.3, tile, pale)
    bloque(t, ('Concrete', '8d5946'), ocho(c, 2.0), 143.2, 144.6, tile, None, True)


def vistanova():
    """Four mapped blocks that step down to the south-west, two of them with a tiled roof and mast."""
    t = Torre('w1348714260', 'Vistanova', 9, 0)
    A, B, C, D = (t.parte(r) for r in ('w1348634171', 'w1348714270', 'w1348714271', 'w1348714272'))
    cream, pale = ('Concrete', 'e0d2b6'), ('Concrete', 'f1e9d6')
    tile = ('Concrete', 'd08a4e')
    win = dict(cols=3, sill=1.0, head=.55, r=.25, glass=NIGHT)
    blocks = ((A, 101.4, 23, {8: [('v', .8, 4.8, win)]}), (D, 98.6, 21, {}), (B, 93.5, 19, {2: [('v', 2.0, 6.2, win)], 3: [('v', 1.5, 5.0, win)]}),
              (C, 88.6, 17, {1: [('v', 2.0, 6.2, win), ('v', 9.2, 13.6, win)], 2: [('v', 1.8, 7.0, win)]}))
    for ring, roof, n, faces in blocks:
        ys = pisos(roof-.5-(n-1)*2.65, roof-.5, n-1)
        for k, bays in faces.items():
            f = cara(t, ring, k, ys, roof, cream, bays, t.base)
            linea(f, pale, .15, f.width-.15, ys[1:-1], .3, .09, f.mid)
        t.cuerpo(cream, ring, t.base, roof, tuple(faces))
        t.plano(ROOF, [t.m(*p) for p in ring], roof)
        pretiles(t, ring, roof, pale, .9)
    a, b = centro(A), centro(C)
    bloque(t, pale, ocho(a, 6.2), 101.4, 107.0)
    techo(t, a, 5.8, 107.4, 116.0, 132.0, tile, pale)
    bloque(t, pale, ocho(b, 3.2), 88.6, 90.2)
    techo(t, b, 3.0, 90.6, 96.8, 101.6, tile, pale)


def terrazas():
    """White tower whose front bows out and back again, with rounded ends and punched openings."""
    t = Torre('w1348568216', 'Terrazas del Cangrejo', 0, 3)
    K, pod = t.parte('w769983077'), t.parte('w1348568217')
    white, grey, shadow = ('Concrete', 'eeeeec'), ('Concrete', 'a9afb8'), ('Concrete', '6d7177')
    glass, pane = ('Glass', '3b4043'), ('Glass', '6c7172')
    deck, pitch, roof = 49.9, 2.7, 118.0
    bloque(t, white, pod, t.base, deck)
    pretiles(t, pod, deck, white, 1.0)
    n = 25
    ys = [roof-.4-pitch*k for k in range(n, -1, -1)]
    # Sideways lean read in 1175125856841389: nothing down to 110, full at 86, straight again from 68.
    sway = [(0, 0), (68, 0), (74.7, -.18), (80, .14), (83.5, .92), (86, 1), (92, .78), (99.8, .4), (110, 0), (999, 0)]
    def bow(y):
        (a, p), (b, q) = next((i, j) for i, j in zip(sway, sway[1:]) if i[0] <= y < j[0])
        return p+(q-p)*(y-a)/(b-a)
    win = dict(cols=2, sill=.95, head=.5, r=.25, glass=NIGHT)
    # Front: glass almost flush with thin slabs.
    A, Z = K[6], K[10]
    f = t.lado([A, Z, K[17], K[0]], 0)
    W = f.width
    at = lambda p: ((p[0]-A[0])*(Z[0]-A[0])+(p[1]-A[1])*(Z[1]-A[1]))/W
    u8, u9 = at(K[8]), at(K[9])
    west, rib, crest = (17.3, u9-1.5), max(y for y in ys if y < 83.5), max(y for y in ys if y < 110.5)
    def frente(y, low=False):
        """Plan line of the glass at one height, from the east end to the white upright."""
        b = bow(y)
        q = [(1.0-1.9*b if y <= crest+.01 else .05, .25+.35*b), (2.6, .45+.4*b), (u8, .7+.45*b), ((u8+west[1])/2, .85+.5*b), (west[0], .85+.45*b), (west[1], .75+.35*b)]
        return q[:-1] if low else q
    def fuera(y, u):
        q = frente(y)
        for (a, c), (b, d) in zip(q, q[1:]):
            if u <= b or b == q[-1][0]:
                return c+(d-c)*max(0, min(1, (u-a)/(b-a)))
    def tira(part, color, pts, qts, y0, y1, out0, out1):
        """Strip between two plan lines at two heights."""
        for (p, q), (v, w) in zip(zip(pts, pts[1:]), zip(qts, qts[1:])):
            face = [(*f.xz(p[0], p[1]+out0), y0), (*f.xz(q[0], q[1]+out0), y0), (*f.xz(w[0], w[1]+out1), y1), (*f.xz(v[0], v[1]+out1), y1)]
            part.face(color, *(face[::-1] if f.flip else face))
    line = [deck, *ys[1:-1], roof-.4]
    for a, b in zip(line, line[1:]):
        low = a < rib-.1
        p, q = frente(a, low), frente(b, low)
        tira(t.far, glass, p, q, a, b, 0, 0)
        for (c, d), (v, w) in zip(zip(p, p[1:]), zip(q, q[1:])):   # panes of different tone and their uprights
            n = max(1, round((d[0]-c[0])/1.9))
            mix = lambda m, k: [m[0][0]+(m[1][0]-m[0][0])*k, m[0][1]+(m[1][1]-m[0][1])*k]
            for i in range(n):
                k0, k1 = i/n, (i+1)/n
                if scene.rng.random() < .5:
                    tira(t.near, (pane[0], shade(pane[1], scene.rng.choice((.7, .9, 1.15, 1.35)))), [mix((c, d), k0+.02), mix((c, d), k1-.02)],
                         [mix((v, w), k0+.02), mix((v, w), k1-.02)], a+.05, b-.25, .04, .04)
                x = mix((c, d), k0)
                f.box(RAIL, x[0], x[0]+.05, a, b, x[1], x[1]+.07, t.near)
    for y in ys:                                        # thin white slab edge per storey
        pts = frente(y, y < rib-.1)
        tira(t.far, white, pts, pts, y-.3, y+.22, .22, .22)
        for (p, q) in zip(pts, pts[1:]):
            quad = [f.xz(p[0], p[1]+.22), f.xz(q[0], q[1]+.22), f.xz(q[0], q[1]-.05), f.xz(p[0], p[1]-.05)]
            t.plano(white, quad, y+.22, True, t.near)
            t.plano(('Concrete', 'b9b8b5'), quad, y-.3, False, t.near)
        if y >= rib-.1 and y < ys[-1]:                  # short white post beside the west panes
            d = fuera(y, west[0])
            f.box(white, west[0], west[0]+.22, y+.16, y+1.2, d, d+.2, t.near)
    # Lower west end: open balconies in a deep recess.
    back = -1.3
    f.quad(grey, *west, deck, rib, back)
    for u, x in ((west[0], .85), (west[1], .75)):
        q = [(*f.xz(u, back), deck), (*f.xz(u, x), deck), (*f.xz(u, x), rib), (*f.xz(u, back), rib)]
        t.far.face(white, *(q if (u == west[0]) != f.flip else q[::-1]))
    f.quad(NIGHT, west[0]+.4, west[1]-.9, deck, rib, back+.05, f.mid)
    for y in [y for y in ys if y <= rib]:
        f.mid.face(white, *[f.at(u, y-.2, d) for u, d in ((west[1], back), (west[0], back), (west[0], .85), (west[1], .75))])
        f.near.face(PLASTER, *[f.at(u, y+.16, d) for u, d in ((west[0], back), (west[1], back), (west[1], .75), (west[0], .85))])
        if y < rib-.1:
            f.box(white, *west, y-.2, y+.16, .7, .95, t.far, True)
            for h in (.55, 1.0):
                f.box(RAIL, *west, y+h, y+h+.05, .86, .92, t.near, True)
        for u in (west[0]+.4, (west[0]+west[1])/2-.3):
            f.box(FRAME, u, u+.08, y+.16, y+pitch-.3, back+.05, back+.13, f.near)
    def nervio(path, lo, hi, w, depth=.5, out=.36):
        """Upright rib that follows path(y) along the front."""
        zs = [lo, *[y for y in ys if lo+.1 < y < hi-.1], hi]
        for a, b in zip(zs, zs[1:]):
            row = []
            for y in (a, b):
                v = path(y)
                d = fuera(y, v+w/2)+out
                row.append([(*f.xz(v, d), y), (*f.xz(v+w, d), y), (*f.xz(v+w, d-depth), y), (*f.xz(v, d-depth), y)])
            for i in range(4):
                face = (row[0][i-1], row[0][i], row[1][i], row[1][i-1])
                t.far.face(white, *(face if f.flip else face[::-1]))
    # Main rib: leans west from the roof to the widest storey, then runs upright below it.
    ramp = lambda y: 8.9+1.55*(roof-y)/(roof-86) if y > 86 else 8.9+1.55*max(0, (y-80.3)/5.7)
    nervio(ramp, deck, roof-.5, .5)
    nervio(lambda y: west[0]-.25, deck, rib+.1, .5)
    end = lambda y: -.1-1.9*bow(y)
    nervio(end, deck, crest, 1.15, .6, .34)            # frame strip of the east end
    for y in [y for y in ys[:-1] if y < crest-1]:
        v = end(y+1.5)+.35
        f.quad(NIGHT, v, v+.4, y+1.0, y+2.0, fuera(y+1.5, end(y+1.5)+.57)+.4, f.mid)
    # White upright with one low slot per storey.
    f.box(white, u9-1.5, u9-1.25, deck, roof, -.4, 1.0, f.part, True)
    f.box(white, u9-.25, u9, deck, roof, -.4, 1.0, f.part, True)
    f.vanos(u9-1.25, u9-.25, ys, white, sill=1.25, head=.8, r=.4, cols=1, d=1.0, glass=NIGHT, part=f.part)
    for lo, hi in ((deck, ys[0]), (ys[-1], roof)):
        f.quad(white, u9-1.25, u9-.25, lo, hi, 1.0)
    top_ = [(.05, .55), (2.6, .75), (u8, 1.0), ((u8+west[1])/2, 1.15), (u9-1.2, 1.1), (u9-.35, .85), (u9, .3)]
    tira(t.far, white, top_, top_, roof-.6, roof+1.0, 0, 0)   # roof band with a rounded west corner
    for y, up in ((roof-.6, False), (roof+1.0, True)):
        for p, q in zip(top_, top_[1:]):
            t.plano(white, [f.xz(*p), f.xz(*q), f.xz(q[0], -.4), f.xz(p[0], -.4)], y, up)
    tira(t.far, white, top_[::-1], top_[::-1], roof, roof+1.0, -.25, -.25)
    # Rounded east end: white shell with two columns of small openings, moving with the bow.
    e = (A[0]-Z[0])/W, (A[1]-Z[1])/W
    shell = [K[k] for k in (0, 1, 2, 3, 4, 5, 6)]
    low = 115.0                                         # east wing of the rear
    for a, b in zip([y for y in ys if y <= crest], [y for y in ys[1:] if y <= crest]):
        a = deck if a == ys[0] else a
        r0, r1 = ([(p[0]+e[0]*1.9*bow(y)*(0 < i < 6), p[1]+e[1]*1.9*bow(y)*(0 < i < 6)) for i, p in enumerate(shell)] for y in (a, b))
        for i in range(6):
            lo, hi = (r0[i], r0[i+1]), (r1[i], r1[i+1])
            g = t.cara(*lo, centro(K))
            part = t.far
            quad = [(*t.m(*lo[0]), a), (*t.m(*lo[1]), a), (*t.m(*hi[1]), b), (*t.m(*hi[0]), b)]
            part.face(white, *(quad if g.flip else quad[::-1]))
            def hueco(color, u0, u1, y0, y1, out=.17):  # opening that follows the lean of the shell
                row = []
                for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1)):
                    v, h = u/g.width, (y-a)/(b-a)
                    x, z = (sum(c*w for c, w in zip(c4, ((1-v)*(1-h), v*(1-h), (1-v)*h, v*h))) for c4 in zip(*lo, *hi))
                    n = ((hi[1][1]-hi[0][1])/g.width, -(hi[1][0]-hi[0][0])/g.width)
                    c = centro(K)
                    sgn = 1 if (x-c[0])*n[0]+(z-c[1])*n[1] > 0 else -1
                    row.append((*t.m(x+n[0]*out*sgn, z+n[1]*out*sgn), y))
                t.mid.face(color, *(row if g.flip else row[::-1]))
            if i in (1, 4) and b < roof:
                hueco(NIGHT, g.width/2-.35, g.width/2+.35, a+1.2, a+2.1)
            if i == 5:
                hueco(NIGHT, .9, 2.5, a+.95, a+2.45)
            if i == 0:
                hueco(grey, 1.6, 2.8, a, b, .15)
    # The rounded end stops three storeys under the roof; over it the end wall is straight.
    t.plano(white, [t.m(*p) for p in shell[1:6]], crest)
    for p, q, top in ((K[0], K[1], low), (K[1], K[5], roof), (K[5], K[6], roof)):
        t.cara(p, q, centro(K)).quad(white, 0, dist(p, q), crest, top)
    # West end and the strip between the front and the rounded corner.
    # Stacked square loggias.
    g = cara(t, K, 10, ys, roof, white, [('h', 1.9, 4.5, dict(depth=1.6, back=grey, h=.55, under=.3, door=(.12, .88)))], deck)
    g = cara(t, K, 9, ys, roof, white, (), deck)
    for k in (11, 12, 13, 14, 15):
        g = cara(t, K, k, ys, roof, white, [('p', .5, 1.15, dict(lo=1.2, hi=2.0))] if k in (12, 14) else (), deck)
    mid_ = 116.0
    g = cara(t, K, 16, [y for y in ys if y < mid_], mid_, white, (), deck)
    # Rear: dark balconies on the west wing, windows on the middle block, lower east wing.
    dark = dict(depth=1.4, back=shadow, h=.95, under=.25, door=(.05, .95), front=grey)
    wide = dict(dark, h=.85, under=.3)
    zs = [y for y in ys if y < mid_]
    cara(t, K, 17, zs, mid_, grey, [('h', .4, 4.0, dark), ('h', 4.7, 6.3, dark)], deck)
    cara(t, K, 18, zs, mid_, grey, (), deck)
    cara(t, K, 19, zs, mid_, grey, (), deck)
    cara(t, K, 20, zs, mid_, white, (), deck)
    g = cara(t, K, 21, zs, mid_, grey, [('v', 2.0, 4.0, win), ('v', 8.6, 10.6, win)], deck, True)
    g.box(white, 11.6, 12.5, deck, mid_, 0, .5, g.part)
    for k in (22, 23, 24):
        cara(t, K, k, zs, mid_, grey, (), deck)
    # East wing: one metre lower, one wide dark balcony per storey (1557827734992079).
    zs = [low-.3-pitch*k for k in range(24, -1, -1)]
    cara(t, K, 25, zs, low, grey, [('h', 2.4, 6.6, wide)], deck)
    # Front body with the full height; the rear blocks are as deep as the straight parts of both ends.
    w_ = dist(K[16], K[1])
    k_ = ((K[25][0]-K[16][0])*(K[1][0]-K[16][0])+(K[25][1]-K[16][1])*(K[1][1]-K[16][1]))/w_/w_
    P = K[16][0]+(K[1][0]-K[16][0])*k_, K[16][1]+(K[1][1]-K[16][1])*k_
    body = K[1:2]+K[5:17]
    t.plano(ROOF, [t.m(*p) for p in body], roof)
    pretiles(t, body, roof, white, .9)
    g = t.cara(K[16], K[1], K[0])
    for a, b, lo in ((0, w_*k_, mid_), (w_*k_, w_, low)):
        g = t.cara(mover(K[16], K[1], a) if a else K[16], mover(K[16], K[1], b), centro(body))
        g.quad(grey, 0, g.width, lo, roof)
    t.cara(K[25], P, K[22]).quad(grey, 0, dist(K[25], P), low, mid_)
    t.plano(ROOF, [t.m(*p) for p in (*K[16:26], P)], mid_)
    t.plano(ROOF, [t.m(*p) for p in (P, K[25], K[0], K[1])], low)
    # Box over the middle block, seen from the north-west. Its size is read there, its depth is estimated.
    p, q = K[21], K[22]
    n_ = dist(p, q)
    e_, o = ((q[0]-p[0])/n_, (q[1]-p[1])/n_), centro(K)
    n_ = (-e_[1], e_[0]) if (o[0]-p[0])*-e_[1]+(o[1]-p[1])*e_[0] > 0 else (e_[1], -e_[0])
    box = [(p[0]+e_[0]*u+n_[0]*d, p[1]+e_[1]*u+n_[1]*d) for u, d in ((3.2, .5), (9.4, .5), (9.4, 4.0), (3.2, 4.0))]
    bloque(t, white, box, mid_, 120.6)
    g = t.lado(box, 0)
    for u in (.6, 3.6):
        g.quad(NIGHT, u, u+1.9, 118.2, 119.9, .06, g.mid)


def cristal_park():
    """Ochre street front with rounded balconies, white flanks, overhanging top and a ribbon-glazed podium."""
    t = Torre('w383872375', 'Cristal Park', 0, 3)
    core, w1, w2, e2, e1, pod = (t.parte(f'w134874{n}') for n in (2294, 2295, 2296, 2297, 2298, 2299))
    white, ochre, orange, beige = ('Concrete', 'f2f1ec'), ('Concrete', 'ebca7e'), ('Concrete', 'eda93a'), ('Concrete', 'cfc3a9')
    deck, soffit, roof, pitch = 53.8, 86.0, 97.3, 2.7
    ys = [soffit-pitch*(12-k) for k in range(13)]
    ys[0] = deck
    all_ = union(core, w1, w2, e1, e2)
    win = dict(cols=2, sill=.75, head=.4, r=.38, glass=NIGHT)
    slim = dict(win, cols=1)
    def bandeja(f, a, b, y):
        f.box(white, a, b, y-.12, y, 0, .85, f.mid)
        f.box(white, a, b, y, y+.14, .75, .85, f.near, True)
    def ventanas(ring, k, bays, back=False):
        f = cara(t, ring, k, ys, soffit, white, bays, deck, back)
        for kind, a, b, *_ in bays:
            if b-a > 1.2:
                for y in ys[1:-1]:                      # deep trays under the windows carry the coolers
                    bandeja(f, a-.1, b+.1, y-.1)
                aires(f, a+.5, [y+.03 for y in ys[1:-1]], .1, .5)
        return f
    ventanas(e1, 3, [('v', 3.75, 5.75, win), ('v', 7.05, 7.7, slim)], False)
    for p, q in ((e1[0], e2[2]), (w1[1], w2[1])):       # bay between the wings, set back behind them
        in_ = .7 if p[0] < 15 else -.7
        edge = t.cara(p, q, centro(core))
        edge.jambas(white, 0, edge.width, deck, soffit, .7)
        g = t.cara((p[0]+in_, p[1]), (q[0]+in_, q[1]), centro(core))
        pano(g, ys, soffit, white, [('v', .2, g.width/2-.12, dict(win, part=g.mid)), ('v', g.width/2+.12, g.width-.2, dict(win, part=g.mid))], deck)
        for y in ys[1:-1]:
            bandeja(g, .1, g.width-.1, y-.1)
    ventanas(e2, 1, [('v', 2.7, 3.35, slim), ('v', 5.1, 7.1, win)], True)
    ventanas(w1, 1, [('v', 3.75, 5.75, win), ('v', 7.05, 7.7, slim)], True)
    ventanas(w2, 1, [('v', 2.7, 3.35, slim), ('v', 5.1, 7.1, win)])
    f = cara(t, e1, 2, ys, soffit, white, [('p', 1.2, 1.7, dict(lo=1.3, hi=1.9))], deck)
    f = cara(t, w1, 2, ys, soffit, white, (), deck)
    t.cuerpo(white, e1, deck, soffit, (0, 1, 2, 3))
    for ring, ks in ((e2, (0, 2)), (w2, (0, 2))):
        for k in ks:
            g = t.lado(ring, k)
            g.quad(white, 0, g.width, deck, soffit)
    g = t.lado(e1, 0); g.quad(white, 0, g.width, deck, soffit)
    g = t.lado(w1, 0); g.quad(white, 0, g.width, deck, soffit)
    # Street front.
    core = [*core[:6], (core[6][0]+.4, core[6][1]), (core[7][0]+.4, core[7][1]), *core[8:]]   # west edge as read in 1394108251137359
    f = t.lado(core, 5)
    # Ochre grid: two deep dark bays between piers, a spandrel beam per storey, and a small
    # bowed balcony that fills only the east part of each opening.
    bays = [(1.9, 6.4), (7.6, 12.0)]
    bay = 97.0                                          # the street bay runs on past the overhang
    front = ys[:-1]+pisos(soffit, bay-.3, 4)
    dim = ('Concrete', '8f857b')
    hole = dict(depth=1.9, back=dim, under=.62, h=.06, front=ochre, door=(.3, .94), part=f.part)
    pano(f, front, bay, ochre, [('h', a, b, hole) for a, b in bays], deck)
    for a, b in bays:
        f.box(white, a+.2, a+.85, deck, front[-1]-.62, -1.9, -1.1, f.mid)
        m = a+.66*(b-a)
        pts = [(a+.06+(m-a)*i/8, .04+1.02*sin(pi*min(1, (i/8)**1.25*.97))**.75) for i in range(9)]
        curva(f, white, pts, -.3, front[1:-1], h=.92, under=.2, rail=False, part=t.mid)
        for y in front[1:-1]:                           # rail in the open part beside the balcony
            for h in (.5, .95):
                f.box(RAIL, m+.06, b, y+h, y+h+.05, -.16, -.11, f.near, True)
    for k, c in ((4, orange), (6, orange)):
        g = t.lado(core, k)
        g.quad(c, 0, g.width, deck, bay)
    # Dark slots between the orange returns and the white wings, with trays and coolers in them.
    for k in (3, 7):
        g = t.lado(core, k)
        g.quad(white, 0, g.width, soffit, bay)
        g.quad(dim, 0, g.width, deck, soffit, -.9)
        g.jambas(white, 0, g.width, deck, soffit, .9)
        g.quad(NIGHT, .3, g.width-.3, deck, soffit, -.86, g.mid)
        for y in ys[1:-1]:
            g.box(white, 0, g.width, y-.16, y, -.9, .3, g.mid)
            g.box(white, 0, g.width, y, y+.3, .2, .3, g.near, True)
            g.box(dim, 0, g.width, y-.5, y-.16, -.9, -.6, g.near)
        aires(g, .5, [y+.02 for y in ys[1:-1]], -.45, .7)
    for k in (12, 13, 14):
        g = t.lado(core, k)
        g.quad(white, 0, g.width, deck, soffit)
    # Four top storeys project over the shaft.
    cap = dentro(dentro(all_, -2.0), 1.55)
    cap = max(polygons(Polygon(cap).intersection(Polygon([(-5, 2.0), (40, 2.0), (40, 40), (-5, 40)]))), key=lambda g: g.area)
    cap = [q for q in orient(cap, -1).exterior.coords][:-1]
    cap = [q for i, q in enumerate(cap) if dist(q, cap[i-1]) > .1]
    t.plano(ROOF, [t.m(*core[k]) for k in range(3, 9)], bay)
    us = [q[0] for q in core[3:9]]
    t.plano(ROOF, t.rect(min(us), max(us), 1.5, 2.0), bay)   # strip up to the overhang
    bloque(t, white, cap, soffit, roof, ROOF)
    t.plano(beige, [t.m(*p) for p in cap], soffit, False)
    pretiles(t, cap, roof, white, .9)
    for k in range(len(cap)):
        g = t.lado(cap, k)
        mid_ = ((cap[k][0]+cap[(k+1) % len(cap)][0])/2, (cap[k][1]+cap[(k+1) % len(cap)][1])/2)
        if mid_[1] > 1.7:                               # no band over the street side
            g.quad(beige, 0, g.width, soffit, soffit+1.1, .03, g.mid)
        if g.width > 5.5 and mid_[0] < 7:
            for y in (soffit+2.8, soffit+5.6, soffit+8.4):
                for u in (3.5, 4.7):                    # measured from the street end
                    v = u if cap[k][1] < cap[(k+1) % len(cap)][1] else g.width-u-.55
                    g.quad(NIGHT, v, v+.55, y, y+1.15, .05, g.mid)
    # Podium: outline of the lot, bowed office ribbons, one flat wing with a pier between.
    lot = [(0, 0), (t.w, 0), *t.parte('w383872375')[4:6]]
    head, top = 40.5, deck+.4
    office = ('Glass', '4b5458')
    f = t.lado(lot, 0)
    L = f.width
    step = 51.5                                         # the flat wing stops a storey lower at the street
    t.plano(ROOF, [t.m(*p) for p in ((0, 0), (19.2, 0), (19.2, 1.2), (L, 1.2), *lot[2:])], deck)
    for k in (1, 2, 3):
        g = t.lado(lot, k)
        g.quad(('Concrete', 'd5cfc2') if k == 1 else white, 0, g.width, t.base, step if k == 1 else top)
        if k == 1:
            g.quad(('Concrete', 'd5cfc2'), 1.2, g.width, step, deck)
        if k == 3:                                      # east flank: blank wall under one strip of windows
            v = lambda u: g.width-u
            for a, b in ((.6, 3.4), (5.0, 7.7), (9.3, 11.8), (12.9, 14.2), (16.0, 19.5)):
                g.quad(NIGHT, v(b), v(a), 52.2, 53.45, .05, g.mid)
                for i in range(1, 3):
                    u = a+(b-a)*i/3
                    g.box(FRAME, v(u)-.03, v(u)+.03, 52.2, 53.45, .05, .11, g.near)
            for a in (20.0, 24.5, 29.0):
                g.quad(('Concrete', '55585a'), v(a+3.6), v(a), 50.4, 51.1, .04, g.mid)
            g.box(('Concrete', '8e9297'), v(20), v(.3), 53.75, 54.0, 0, .75, g.mid, True)
    rows, flat = ((41.8, 43.9), (45.0, 47.0), (48.3, 50.9)), 50.9
    def cinta(pts, glazing, lo, hi, tint=False):
        for i, ((a, c), (b, d)) in enumerate(zip(pts, pts[1:])):
            red = lo > 48 and i in (1, 2, 4)            # red blinds: top ribbon, east end only
            p, q = (f.xz(a, c), f.xz(b, d)) if not f.flip else (f.xz(b, d), f.xz(a, c))
            tone_ = glazing
            t.far.face(tone_, (*p, lo), (*q, lo), (*q, hi), (*p, hi))
            if tint and (red or scene.rng.random() < .5):
                r, s = mover(p, q, .1), mover(q, p, .1)
                n = ((q[1]-p[1])/dist(p, q)*.04, -(q[0]-p[0])/dist(p, q)*.04)
                sgn = 1 if Polygon([t.m(*x) for x in lot]).contains(Point(p[0]-n[0]*40, p[1]-n[1]*40)) else -1
                t.near.face(('Glass', '8a5148' if red else scene.rng.choice(('5a6468', '7f8583', '3d464b'))), *[(x[0]+n[0]*sgn, x[1]+n[1]*sgn, h) for x, h in ((r, lo+.1), (s, lo+.1), (s, hi-.1), (r, hi-.1))])
    u0, u1 = .5, 16.6
    # Ribbons bow out between two corners that lie deep under the straight top storey.
    arc = lambda r, n=14: [(u0+(u1-u0)*i/n, r-1.35+1.35*sin(pi*i/n)) for i in range(n+1)]
    edges = [head, *[y for r in rows for y in r][:-1]]
    shell, panes, lip = arc(0), arc(-.65), arc(.14)
    for lo, hi in zip(edges[::2], edges[1::2]):         # white bands, glass set back behind them
        cinta(shell, white, lo, hi)
        for y, up in ((lo, False), (hi, True)):
            t.plano(white, [f.xz(u, d) for u, d in shell]+[f.xz(u, d) for u, d in panes[::-1]], y, up, t.far if y == head else t.mid)
        cinta(lip, white, hi-.2, hi+.02)                # projecting sill
        for y, up in ((hi-.2, False), (hi+.02, True)):
            t.plano(white, [f.xz(u, d) for u, d in lip]+[f.xz(u, d) for u, d in shell[::-1]], y, up, t.near)
    for lo, hi in rows:
        cinta(panes, office, lo, hi, True)
        for u, d in arc(-.6):
            p = f.xz(u, d)
            t.near.post(('Metal', 'e9eae6'), p, p, lo, hi, .07, .07, 4, False)
    # Straight top storey: wide and narrow windows, coping, deep soffit over the ribbons.
    holes = [(1.2, 3.6, 51.95, 53.35), (6.6, 7.9, 51.95, 53.35), (9.0, 11.5, 51.95, 53.35), (12.0, 14.7, 51.95, 53.35)]
    f.wall(white, 0, u1, flat, top, holes, reveal=.35)
    for a, b, lo, hi in holes:
        f.quad(NIGHT, a, b, lo, hi, -.35)
        n = max(2, round((b-a)/.85))
        for i in range(n+1):
            u = a+(b-a-.07)*i/n
            f.box(FRAME, u, u+.07, lo, hi, -.35, -.27, f.near)
        f.box(FRAME, a, b, lo, lo+.06, -.35, -.27, f.near)
    f.box(('Concrete', '7d7a74'), -.06, u1, top, top+.1, -.25, .08, f.mid, True)
    t.plano(('Concrete', 'b5b1a8'), [f.xz(u, d) for u, d in ((0, 0), (u1, 0), (u1, -2.3), (0, -2.3))], flat, False)
    f.box(white, -.02, u0, t.base, flat, -2.3, 0, f.part, True)
    f.box(white, u1, 19.2, head, top+.2, -2.3, .4, f.part, True)
    edges = [head, *[y for r in rows for y in r], top]
    for lo, hi in zip(edges[::2], edges[1::2]):
        f.box(white, 19.2, L, lo, min(hi, step), -.6, .35, f.part, True)
    f.quad(white, 19.2, L, step, deck, -1.2)
    f.box(ochre, 19.2, 22.8, step, deck+.1, -1.2, 0, f.part, True)
    f.part.face(ROOF, *[f.at(u, step, d) for u, d in ((L, -1.2), (19.2, -1.2), (19.2, -.5), (L, -.5))][::-1])
    for lo, hi in rows:
        f.quad(office, 19.2, L, lo, hi, -.3)
        for i in range(10):
            u = 19.2+(L-19.3)*i/9
            f.box(FRAME, u, u+.09, lo, hi, -.3, -.2, f.near)
            if i < 9 and scene.rng.random() < .5:
                f.quad(('Glass', scene.rng.choice(('6b6058', '7c7468', '3b4347'))), u+.12, u+(L-19.3)/9-.05, lo+.06, hi-.06, -.27, f.near)
    # Recessed ground floor under the offices: shops, gate and a small booth.
    f.quad(beige, .05, L-.05, t.base, head, -3.2)
    t.plano(('Concrete', 'd9d4c6'), [f.xz(u, d) for u, d in ((.05, .2), (L-.05, .2), (L-.05, -3.2), (.05, -3.2))], head, False)
    piso(t, ('Concrete', '9f8f83'), .05, L-.05, -.3, 3.2)
    for u in (1.0, 9.6, 17.0, 20.6, 27.6):
        f.box(white, u, u+.8, t.base, head, -1.0, 0, f.part, True)
    floor = t.suelo(5, 2)+.1
    yellow, rust = ('Metal', 'e8a21c'), ('Concrete', 'b5701f')
    vidriera(f, 3.0, 8.4, floor, floor+3.0, -2.6, step=1.05, rows=(1.9,), frame=yellow, part=f.mid)
    # Orange wall over the shop, sloping awning, dark band between awning and doors. No lettering.
    f.quad(rust, 1.9, 9.5, floor+3.0, head, -3.1, f.mid)
    t.plano(rust, [f.xz(u, d) for u, d in ((1.9, -2.0), (9.5, -2.0), (9.5, -3.15), (1.9, -3.15))], head-.02, False, t.mid)
    f.quad(('Concrete', '2f2d2c'), 3.05, 8.35, floor+2.05, floor+2.95, -2.5, f.mid)
    f.box(yellow, 2.9, 8.5, floor+1.9, floor+2.05, -2.62, -2.42, f.mid, True)
    toldo(f, yellow, 2.9, 8.5, floor+3.25, floor+2.95, -3.0, -1.7, f.mid)
    floor = t.suelo(24, 2)+.1
    vidriera(f, 21.6, 27.2, floor, floor+3.1, -2.4, step=1.4, rows=(1.9,), part=f.mid)
    f.quad(('Concrete', '34363a'), 21.7, 27.1, floor+2.0, floor+3.0, -2.3, f.mid)
    f.quad(('Concrete', '2d2f31'), 28.5, L-.1, floor, head-.3, -3.0, f.mid)
    for i in range(9):
        u = 28.5+(L-28.7)*i/8
        f.box(RAIL, u, u+.05, floor, head-1.0, -2.95, -2.9, f.near, True)
    f.box(beige, 11.4, 15.2, t.base, t.suelo(13, 0)+2.5, -2.6, -.4, f.mid, True)
    f.quad(NIGHT, 12.6, 14.2, t.suelo(13, 0)+1.1, t.suelo(13, 0)+1.9, -.36, f.near)


def argentina_tower():
    """Ochre panels in a pale grid, tiny paired windows, dark service strips, open roof storey and arched porch."""
    t = Torre('w383876263', 'Argentina Tower', 0, 1)
    R = t.parte('w383876263')
    ochre, pale, grey, duct = ('Concrete', 'e6cf9a'), ('Concrete', 'ebe6da'), ('Concrete', '8f969d'), ('Concrete', '6a655f')
    W, D, foot, top, pitch = t.w, dist(R[0], R[3]), 46.0, 82.4, 2.94
    ys = [top-1.5-pitch*k-1.35 for k in range(12, -1, -1)]+[top-.2]
    win = dict(cols=2, sill=.95, head=.5, r=.2, glass=NIGHT)
    def panel(f, a, b, mirror=False, low=foot):
        """Ochre block: service strip and two columns of tiny windows."""
        x = (lambda u, v: (b-(v-a), b-(u-a))) if mirror else (lambda u, v: (u, v))
        slot, small = x(a+2.5, a+3.3), [x(a+s, a+s+.5) for s in (4.0, 5.5)]
        u = a
        for p, q in [*sorted([slot, *small]), (b, b)]:
            f.quad(ochre, u, p, low, top)
            u = q
        for u in (a, b-.28):
            f.quad(pale, u, u+.28, low, top, .03, f.mid)
        p, q = x(a+1.5, a+1.72)
        f.quad(pale, p, q, low, top, .03, f.near)
        for p, q in small:                              # tiny windows cut into the wall, pale surround
            f.vanos(p, q, ys, ochre, sill=1.25, head=1.15, r=.25, glass=NIGHT, cols=1, bar=.05, part=f.mid, blinds=.1)
            f.quad(ochre, p, q, low, ys[0])
            f.quad(ochre, p, q, ys[-1], top)
            for y in ys[:-1]:
                f.quad(pale, p-.1, q+.1, y+1.13, y+1.25, .04, f.near)
                f.quad(pale, p-.1, q+.1, y+1.79, y+1.91, .04, f.near)
        # Service slot: a real recess with a shelf per storey and coolers on most of them.
        p, q = slot
        f.quad(duct, p, q, low, top, -.75)
        f.jambas(ochre, p, q, low, top, .75)
        for y in ys[:-1]:
            f.quad(pale, a, p, y-.1, y+.14, .035, f.mid)
            f.quad(pale, q, b, y-.1, y+.14, .035, f.mid)
            f.box(('Concrete', '9b9284'), p, q, y-.06, y+.08, -.75, .12, f.mid, True)
            if scene.rng.random() < .65:
                f.box(('Metal', 'bdbdb6'), p+.06, q-.08, y+.1, y+.68, -.4, .3, f.mid, True)
                f.quad(('Metal', '565b5c'), p+.14, p+.54, y+.17, y+.6, .31, f.near)
    # East face: two blocks with a deep recess between them.
    f = t.cara((0, 0), (0, D), (5, 10))
    a, b, r = 9.2, 14.9, 2.6
    panel(f, 0, 8.0)
    f.quad(grey, 8.0, a, foot, top)
    for y in ys[:-1]:                                   # glazed bays on slabs beside the recess
        f.box(pale, 7.95, a, y-.1, y+.08, 0, .62, f.mid)
        f.box(('Glass', scene.rng.choice(('6d7f8a', '7c8d97', '5f6f78'))), 8.05, a-.06, y+.08, y+2.72, 0, .5, f.mid)
        f.quad(('Metal', 'd7dad8'), 8.42, 8.78, y+.1, y+2.7, .53, f.near)
        f.box(('Metal', '8d979c'), 8.05, a-.06, y+.95, y+1.02, .5, .55, f.near)
    panel(f, b+1.6, D, True)
    f.quad(pale, b, b+1.6, foot, top)
    for y in ys[:-1]:                                   # hoods on the corner of the rear block
        cuna(f, ('Concrete', 'c9bd9f'), b+.75, b+1.55, y+1.5, .75, .75, f.mid)
    f.jambas(pale, a, b, foot, top, r)
    cols = ((10.0, 11.3), (12.5, 13.9))
    u = a
    for p, q in (*cols, (b, b)):
        f.quad(ochre, u, p, foot, top, -r)
        u = q
    for p, q in cols:
        f.vanos(p, q, ys, ochre, sill=.85, head=.55, r=.25, d=-r, glass=NIGHT, cols=2, part=f.mid)
        f.quad(ochre, p, q, foot, ys[0], -r)
        f.quad(ochre, p, q, ys[-1], top, -r)
    for y in ys[:-1]:
        f.quad(pale, a, b, y-.08, y+.1, -r+.03, f.mid)
    for u in (11.45, 14.0):
        for y in ys[:-1]:
            if scene.rng.random() < .55:
                f.box(('Metal', 'd3d4cf'), u, u+.75, y+.55, y+1.1, -r+.02, -r+.42, f.mid, True)
                f.box(pale, u-.05, u+.8, y+.45, y+.55, -r, -r+.5, f.near)
    side = t.cara((0, b), (r, b), (2, b+4))
    for y in ys[:-1]:
        side.quad(NIGHT, .5, 1.9, y+.85, y+2.25, .05, side.mid)
        side.box(FRAME, 1.16, 1.24, y+.85, y+2.25, .05, .1, side.near)
        side.box(pale, .4, 2.0, y+2.35, y+2.5, 0, .4, side.near)
    # West face: only the part beside the street is clear of the neighbour.
    g = t.cara((W, 0), (W, D), (5, 10))
    panel(g, 0, 8.0)
    g.quad(ochre, 8.0, D, foot, top)
    h = t.cara((0, D), (W, D), (5, 10))
    h.quad(ochre, 0, W, foot, top)
    # Street face: ochre corners, pale bays with hooded windows, shaded middle.
    s = t.cara((0, 0), (W, 0), (8, 10))
    for p, q in ((0, 2.3), (W-2.3, W)):
        s.quad(ochre, p, q, foot, top)
        linea(s, pale, p, q, ys[:-1], .22, .035, s.mid)
    sub = [('v', 3.0, 5.0, dict(win, part=s.mid)), ('v', W-5.0, W-3.0, dict(win, part=s.mid))]
    for (kind, p, q, o), (lo, hi) in zip(sub, ((2.3, 6.3), (W-6.3, W-2.3))):
        s.quad(pale, lo, p, foot, top)
        s.quad(pale, q, hi, foot, top)
        s.vanos(p, q, ys, pale, **{k: v for k, v in o.items()})
        s.quad(pale, p, q, foot, ys[0])
        s.quad(pale, p, q, ys[-1], top)
        viseras(s, pale, p, q, ys[:-1], 2.45, .45, .16)
    s.nicho(grey, 6.3, W-6.3, foot, top, 1.5, pale)
    for y in ys[:-1]:
        s.quad(NIGHT, 7.2, W-7.2, y+.9, y+2.3, -1.44, s.mid)
        s.box(pale, 6.3, W-6.3, y-.1, y+.12, -1.5, -1.3, s.mid)
    # Roof storey: cornice, dark open band behind posts, slab.
    ring = [(0, 0), (W, 0), (W, D), (0, D), (0, b), (r, b), (r, a), (0, a)]   # the cornice follows the recess
    bloque(t, pale, dentro(ring, -.35), top, 83.5, ROOF, None, True)
    bloque(t, ('Glass', '2a2f33'), dentro(ring, .5), 83.5, 84.9, None, t.far)
    for k in range(8):
        e = t.lado(dentro(ring, .1), k)
        n = max(1, round(e.width/3.6))
        for i in range(n+1):
            u = (e.width-.25)*i/n
            e.box(pale, u, u+.25, 83.5, 84.9, -.4, 0, e.mid, True)
        e.box(pale, 0, e.width, 84.1, 84.2, -.3, -.2, e.near, True)
    bloque(t, pale, dentro(ring, -.1), 84.9, 85.3, ROOF, None, True)
    # Porch over the drive: stepped cornice, segmental arch, ochre side block.
    out, head = 1.9, 44.3
    low = t.base
    s2 = t.cara((0, -out), (W, -out), (8, 0))
    A, B, spring, rise = 3.5, W-2.3, 40.4, 2.7          # straight beam with a quarter-round bracket at each pier
    arch = [(A+rise*(1-cos(pi/2*i/6)), spring+rise*sin(pi/2*i/6)) for i in range(7)]
    arch += [(A+B-u, y) for u, y in arch[::-1]]
    s2.quad(pale, 2.6, A, low, head); s2.quad(pale, B, W-1.4, low, head)
    for (u, y), (v, z) in zip(arch, arch[1:]):
        s2.part.face(pale, s2.at(v, z), s2.at(u, y), s2.at(u, head), s2.at(v, head))
        s2.part.face(pale, s2.at(u, y), s2.at(v, z), s2.at(v, z, -.8), s2.at(u, y, -.8))
    for u, flip in ((A, 0), (B, 1)):
        q = [s2.at(u, low, 0), s2.at(u, low, -.8), s2.at(u, spring, -.8), s2.at(u, spring, 0)]
        s2.part.face(pale, *(q if not flip else q[::-1]))
    shade_ = ('Concrete', '5a544b')
    s2.quad(('Concrete', '7c6c51'), 2.65, W-1.45, low, head, -out-1.5-2.0)
    s2.quad(('Concrete', '2c2b2a'), 5.6, 10.6, low, 39.9, -out-3.4, s2.mid)
    s2.box(pale, 2.7, W-1.5, 40.1, 41.0, -out-2.6, -out-2.1, s2.mid, True)
    t.plano(shade_, t.rect(2.6, W-1.4, -out, 3.5), head, False)
    for p, q in ((2.6, 2.6), (W-1.4, W-1.4)):
        e = t.cara((p, -out), (p, 3.5), (8, -1))
        e.quad(pale, 0, out+1.5, low, head)
        e.quad(shade_, 0, out+3.5, low, head, -.05)
    for i, (o, h0, h1) in enumerate(((.25, head, head+.35), (.5, head+.35, head+.7), (.8, head+.7, head+1.05))):
        t.prisma(pale, t.rect(2.6-o, W-1.4+o, -out-o, 0), h0, h1, ROOF, None, True)
    turn = [(-1.6+1.7*(1-cos(pi/2*i/5)), 4.5+1.7*sin(pi/2*i/5)) for i in range(6)]   # rounded far corner
    t.prisma(ochre, [t.m(*p) for p in [(2.55, -out+.5), (-1.6, -out+.5), *turn, (2.55, 6.2)]], low, head+.2, ROOF)
    # Scrolled parapet on the porch, high at the street and swept down along the east side.
    roll = [(-1.5, 45.0), (-1.5, 47.6), (-1.2, 48.0), (-.8, 48.0), (-.4, 47.5), (.2, 46.9), (1.0, 46.45), (1.9, 46.15), (2.6, 46.0), (2.6, 45.0)]
    stone = ('Concrete', 'd5d6d4')
    for u, o in ((-.62, 0), (-.3, 1)):
        q = [(*t.m(u, d), y) for d, y in roll]
        t.mid.face(stone, *(q if o else q[::-1]))
    for (d0, y0), (d1, y1) in zip(roll[:-1], roll[1:]):
        t.mid.face(stone, (*t.m(-.62, d0), y0), (*t.m(-.62, d1), y1), (*t.m(-.3, d1), y1), (*t.m(-.3, d0), y0))
    e = t.cara((-1.6, -out+.5), (-1.6, 4.5), (1, 0))
    e.quad(('Concrete', '4b443b'), .3, 1.9, low, 39.3, .04, e.mid)   # opening at the foot of the block
    e.box(pale, .2, 2.0, 39.3, 39.45, 0, .12, e.near)
    for y in (39.6, 41.2, 42.8):
        e.quad(pale, .2, e.width-.2, y, y+.12, .03, e.mid)
    for u in (1.8, 4.2):
        e.quad(pale, u, u+.12, 39.6, head, .03, e.mid)
    s.quad(ochre, 0, W, head, foot)
    for p, q, c in (((0, 0), (0, D), ochre), ((W, 0), (W, D), ochre), ((0, D), (W, D), ochre)):
        t.cara(p, q, (5, 10)).quad(c, 0, dist(p, q), low, foot)
    t.plano(pale, t.rect(0, r+.1, a, b), foot+.02, True, t.mid)


def torre_el_cangrejo():
    """Pale blue-white tower with hooded windows, grey balcony fronts in the recess and a shaded shop floor."""
    t = Torre('w383876265', 'Torre El Cangrejo', 9, 10)
    R = t.parte('w383876265')
    white, hood, front = ('Concrete', 'e6eaf1'), ('Concrete', '7d8896'), ('Concrete', '66768f')
    roof, head = 78.0, 41.5
    ys = pisos(head, roof, 12)
    win = dict(cols=3, sill=.95, head=.6, r=.2, glass=GLASS)
    small = dict(cols=1, sill=1.15, head=1.05, r=.15, glass=NIGHT)
    f = cara(t, R, 6, ys, roof, white, [('v', 1.1, 3.3, win)], head)
    viseras(f, hood, 1.1, 3.3, ys[:-1], 2.46, .55, .26)
    aires(f, .2, [y+.95 for y in ys[1:-1]], 0, .55)
    g = cara(t, R, 4, ys, roof, white, [('v', .5, 1.5, dict(win, cols=1)), ('v', 1.9, 4.2, win)], head, True)
    for y in ys[1:-1]:
        g.box(front, 1.5, 4.5, y-.25, y+.85, 0, .95, g.part)
        g.box(hood, .3, 1.6, y-.35, y-.1, 0, .5, g.mid)
    aires(g, 4.55, [y+.1 for y in ys[1:-1]], 0, .5)
    e = cara(t, R, 2, ys, roof, white, [('v', .6, 2.6, win)], head, True)
    viseras(e, hood, .6, 2.6, ys[:-1], 2.46, .55, .26)
    aires(e, 2.75, [y+.95 for y in ys[1:-1]], 0, .4)
    w = cara(t, R, 9, ys, roof, white, [('v', .7, 1.6, small), ('v', 4.0, 5.5, dict(win, cols=2))], head)
    viseras(w, ('Concrete', 'c9cfd8'), .7, 1.6, ys[:-1], 2.05, .45, .2)
    aires(w, 4.35, [y+.3 for y in ys[1:-1]], 0, .6)
    for k, a, b in ((13, .4, 2.5), (11, .3, 2.1)):       # paired windows on the north-west wing
        h = cara(t, R, k, ys, roof, white, [('v', a, b, dict(win, cols=2))], head)
        aires(h, .1, [y+.1 for y in ys[1:-1]], 0, .5)
    t.cuerpo(white, R, head, roof, (2, 4, 6, 9, 11, 13))
    t.plano(ROOF, [t.m(*p) for p in R], roof)
    pretiles(t, R, roof, white, .8)
    bloque(t, white, sobre(R, 9, .9, 5.7, .35, 4.2), roof, roof+4.1)   # roof box at the west edge
    # Ground floor: band, set-back shop glazing on the street side, plain walls elsewhere.
    a, b = R[9], R[1]
    s = t.lado([a, b, R[24], R[14]], 0)
    L = s.width
    s.box(white, 0, L, head-.1, head+1.1, -1.5, .15, s.part, True)
    for k in range(9, 28):
        g = t.lado(R, k)
        g.quad(white, 0, g.width, t.base, head)
    s.quad(('Concrete', '8b8f95'), 0, L, t.base, head, -2.8)
    t.plano(('Concrete', 'c9ccd0'), [s.xz(u, d) for u, d in ((0, .1), (L, .1), (L, -2.8), (0, -2.8))], head-.1, False, t.mid)
    floor = t.suelo(*[v for v in (R[6][0], R[6][1]+1.5)])+.1
    vidriera(s, 2.6, 8.4, floor, head-.5, -2.5, step=1.4, rows=(2.5,), part=s.mid)
    s.quad(('Concrete', '4a4f55'), 9.6, 11.4, floor, floor+2.5, -2.72, s.mid)
    for u in (.0, 8.7):
        s.box(white, u, u+.9, t.base, head, -2.0, .0, s.part, True)
    toldo(s, front, 8.6, L+.6, head+.3, head-.15, .15, 2.1, s.part)


mont_royale()
astoria()
terranova()
portanova()
vistanova()
terrazas()
cristal_park()
argentina_tower()
torre_el_cangrejo()

scene.build('Nine residential towers of upper Vía Argentina with podium, shaft and crown', limit=130000, far_limit=7000)
