# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · eight residential towers of the west side composed one by one.

Mapped: positions, lot outlines, names and storey tags from OpenStreetMap; ground
level from the shared terrain. No height is mapped. All eight shafts follow their
mapped building parts, and the podiums follow the mapped lots.
Measured on open street photos with solved camera poses, using mapped corners as
rulers: roof height (3 to 5 m), slab spacing, podium levels, window columns,
balconies and blank walls (about 1 m along a face). Three street photos without a
solved pose were set by eye.
Photos disagree with the map on three lengths; the map was kept and the bays are
spread over it: the street front of Miró measures about 25 m (35.8 mapped), the long
face of Solaris about 27 m (31.5), the west side of Velure about 27 m (34.6).
Estimated: recess depths, planting, the walk, ramp and planted strip in front of
Van Gogh and its two northern shop bays, the podium height of Velure, Del Rey garage
levels, roof boxes, soffit (1 m) and service bay width of San Marino, window columns
on the back of Van Gogh. Faces without a photo stay plain.
No names, signs or marks are modelled.

All heights below are metres of the shared terrain, not metres over the lot.
"""
from math import cos, dist, pi, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Point, Polygon
from shapely.geometry.polygon import orient

from street_fronts import Front, shade
from street_kit import Scene, polygons

scene = Scene(__file__, 657)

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
                self.near.face(wall, self.at(u0, lo, d-r), self.at(u1, lo, d-r), self.at(u1, lo, d), self.at(u0, lo, d))
            if i < len(ys)-1 and sills:
                self.near.face(wall, self.at(u1, hi, d-r), self.at(u0, hi, d-r), self.at(u0, hi, d), self.at(u1, hi, d))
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
                self.mid.face(back, self.at(u0, y-under, -depth), self.at(u1, y-under, -depth),
                              self.at(u1, y-under, out), self.at(u0, y-under, out))
            if i < len(ys)-1:
                self.near.face(back, self.at(u1, y, -depth), self.at(u0, y, -depth), self.at(u0, y, out), self.at(u1, y, out))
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
        self.part.face(wall, self.at(u0, y1, -r), self.at(u1, y1, -r), self.at(u1, y1, 0), self.at(u0, y1, 0))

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
    """One wall with its columns. bays as (kind, u0, u1, options); kinds as in Lado."""
    low = ys[0] if y0 is None else y0
    cut = [b for b in bays if b[0] in 'vhn']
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


def palma(part, p, y, h, rng=Random(6), color='57753c', crown=1.5):
    """Palm: thin trunk and drooping fronds of two blades each."""
    part.post(('Concrete', '8d8778'), p, p, y, y+h, .13, .09, 7, False)
    top = y+h
    for k in range(11):
        a = k*2*pi/11+rng.random()*.3
        c = crown*rng.uniform(.8, 1.1)
        up = rng.uniform(.25, .75)
        o = (*p, top)
        mid = (p[0]+cos(a)*c*.55, p[1]+sin(a)*c*.55, top+up)
        end = (p[0]+cos(a)*c, p[1]+sin(a)*c, top+up-.75)
        green = ('Foliage', shade(color, rng.uniform(.8, 1.2)))
        for s in (-1, 1):
            side = (mid[0]-sin(a)*.28*s, mid[1]+cos(a)*.28*s, mid[2]-.18)
            for f in ((o, mid, side), (side, mid, end)):
                part.face(green, *f)
                part.face(green, *f[::-1])


def remate(t, ring, y, color, h=1.0, top=ROOF):
    """Roof slab with a parapet whose top lies h over it."""
    t.plano(top, ring, y)
    t.pretil(color, ring, y, h)


def curva(f, color, pts, back, ys, **o):
    """Balcony with a bent or rounded front. pts as (u, out), back is the depth of the wall behind."""
    line = pts[::-1] if f.flip else pts
    for y in ys:
        f.t.onda(color, [f.xz(u, d) for u, d in line], [f.xz(u, back) for u, _ in line], y, **o)


def lamas(f, color, u0, u1, y0, y1, d, step=.24, fill=.6, part=None):
    """Horizontal slats as flat strips just in front of a darker panel."""
    n = max(1, round((y1-y0)/step))
    for i in range(n):
        y = y0+(y1-y0)*i/n
        f.quad(color, u0, u1, y+.02, y+(y1-y0)/n*fill, d, part or f.near)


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


def van_gogh():
    """Garage podium with offset louvre screens; slab tower with a regular window grid."""
    t = Torre('w1348830918', 'Van Gogh', 1, 2)          # u from the south-east lot corner along Vía Argentina
    W, D, F0 = t.w, 33.48, 0                            # the podium front is the mapped lot line
    white, mauve = ('Concrete', 'e9ebec'), ('Concrete', '938d95')
    slate, dark = ('Metal', '4f657a'), ('Concrete', '4a4b4c')
    deck, top = 50.0, 51.0
    f = t.cara((0, F0), (W, F0))
    t.plano(ROOF, t.rect(0, W, F0, D), deck)
    for a, b in (((0, F0), (0, D)), ((0, D), (W, D)), ((W, D), (W, F0))):
        g = t.cara(a, b)
        g.quad(white, 0, g.width, t.base, top)
        g.quad(white, 0, g.width, deck, top, -.25, t.near)
    # Parking decks: real openings between white slab bands.
    rows = {1: (46.3, 48.5), 2: (43.6, 45.9), 3: (40.1, 42.3), 4: (37.2, 39.4), 5: (34.2, 36.4)}
    open_ = {1: [(21.5, 24)], 2: [(4, 9.8), (39.2, 47), (47.5, 55)], 3: [(18.9, 22.7), (23.2, 27.6), (28.1, 32.3)],
             4: [(4, 9.6), (10.2, 15.7), (16.3, 19.8), (38.5, 46.5), (47, 55)], 5: [(20.6, 23), (23.4, 27.3), (27.8, 32)]}
    holes = [(a, b, *rows[k]) for k, v in open_.items() for a, b in v]
    f.wall(white, 4, 55, 34.0, top, holes, reveal=.4)
    f.quad(white, 4, 55, deck, top, -.25, t.near)
    inner = ('Concrete', '5d5d5b')
    for k, run in open_.items():                        # neighbouring openings share one closed parking deck
        lo, hi = rows[k]
        rooms = [[run[0][0], run[0][1]]]
        for a, b in run[1:]:
            if a-rooms[-1][1] < 1:
                rooms[-1][1] = b
            else:
                rooms.append([a, b])
        for a, b in rooms:
            f.quad(dark, a, b, lo, hi, -6)
            ring = [f.xz(u, d) for u, d in ((a, -.4), (b, -.4), (b, -6), (a, -6))]
            t.plano(inner, ring, hi, False)             # so no sky shows through from afar
            t.plano(('Concrete', '77756f'), ring, lo, True)
            f.jambas(inner, a, b, lo, hi, 5.6, -.4)
    for a, b, lo, hi in holes:
        for k in range(2):                              # fluorescent tubes under the slab
            u = a+(b-a)*(.28+.44*k)
            f.box(('Metal', 'f1f3ee'), u, u+.12, hi-.16, hi-.08, -3.4, -1.6, f.near, True)
    # Louvre screens hang in front of the white bands, each module at its own distance.
    screens = {1: [(5.5, 13.5), (13.5, 21.5), (24, 31), (31, 38), (38, 46.5), (46.5, 55)],
               2: [(9.8, 19.6), (19.6, 29.4), (29.4, 39.2)], 3: [(4.5, 12.2), (12.2, 19.8), (38.5, 46.7), (46.7, 55)],
               4: [(19.8, 25.9), (25.9, 32)], 5: [(4.5, 13.2), (13.2, 22.1), (38.5, 46.7), (46.7, 55)]}
    for k, mods in screens.items():
        lo, hi = rows[k][0]-.25, rows[k][1]+.25
        for i, (a, b) in enumerate(mods):
            out, body = (.42, .75)[(i+k) % 2], slate
            under = (body[0], shade(body[1], .62))
            f.box(under, a, b-.06, lo, hi, out-.08, out, f.part, True)
            lamas(f, body, a+.05, b-.11, lo+.05, hi-.05, out+.05, .2, .62, f.mid)
            for y in (lo, hi-.07):
                f.box(body, a, b-.06, y, y+.07, out, out+.08, f.near, True)
            for j in range(4):                          # brackets back to the slab edge
                u = a+.4+(b-a-.9)*j/3
                f.box(slate, u, u+.07, lo-.09, lo, 0, out, f.near, True)
    f.box(white, 32.3, 38.5, 34.3, 42.4, 0, .3, f.part, True)
    for u0, u1, y0, out in ((0, 4, t.base, .45), (55, W, 31.5, .45)):   # full-height louvred ends
        f.box((slate[0], shade(slate[1], .8)), u0, u1, y0, top+.3, -.3, out, f.part, True)
        lamas(f, slate, u0+.06, u1-.06, y0+.1, top+.2, out+.04, .32, .62)
        for u in (u0, u1-.08):
            f.box(slate, u, u+.08, y0, top+.3, out, out+.09, f.near, True)
    f.quad(white, 55, W, t.base, 31.5)
    # Street level: mauve wall, garage mouth, café and glazed bays on a raised walk.
    floor, head = 28.8, 32.9
    bays = [(4.4, 9.4, 28.5, 33.0), (11.3, 17.7, floor, head), (21.4, 30.3, floor, head), (31.3, 38.6, floor, head),
            (39.6, 46.4, floor, head), (47.4, 54.2, floor, head)]      # the last two stand behind palms: widths are estimates
    f.wall(mauve, 4, 55, t.base, 34.0, bays, reveal=.6)
    f.quad(('Concrete', '35373a'), 4.4, 9.4, 28.5, 33.0, -11)
    f.jambas(('Concrete', '55575a'), 4.4, 9.4, 28.5, 33, 10.4, -.6)
    for y, c in ((28.5, '8a8b8a'), (33.0, '606263')):
        t.plano(('Concrete', c), [f.xz(u, d) for u, d in ((4.4, -.6), (9.4, -.6), (9.4, -11), (4.4, -11))], y, y < 30)
    d = t.cara((4.45, F0+3), (4.45, F0+8), (0, 5))      # side door inside the mouth
    d.quad(('Metal', '3c4650'), .6, 1.6, 28.5, 30.6, .03, d.mid)
    d.box(('Metal', '8e9498'), .52, .6, 28.5, 30.68, 0, .08, d.near, True)
    d.box(('Metal', '8e9498'), 1.6, 1.68, 28.5, 30.68, 0, .08, d.near, True)
    vidriera(f, 11.3, 17.7, floor, head, -.6, step=1.05)
    f.box(('Concrete', '3a3c40'), 11.2, 17.8, 31.95, 32.75, -.55, .2, f.mid, True)
    for a, b in ((21.4, 30.3), (31.3, 38.6), (39.6, 46.4), (47.4, 54.2)):
        vidriera(f, a, b, floor, head, -.6, step=1.5, rows=(2.4,))
        f.box(('Concrete', '6b6f74'), a, b, 31.9, 32.4, -.55, -.3, f.near, True)
    walk = ('Concrete', 'a7a49d')
    t.prisma(mauve, t.rect(10.4, 55, -1.9, F0), t.base, floor, walk)
    for k in range(4):
        y = floor-(k+1)*.3
        t.prisma(walk, t.rect(18.4, 21, -1.9-(k+1)*.32, -1.9-k*.32), t.base, y, walk, t.mid)
    r = t.cara((0, -1.9), (W, -1.9))
    baranda(r, 10.5, 18.3, floor, 0)
    baranda(r, 21.1, 38.5, floor, 0)
    g0 = t.suelo(7, -4)
    q = [(*t.m(u, v), h) for u, v, h in ((4.2, -4, g0), (10.3, -4, g0), (10.3, F0, 28.5), (4.2, F0, 28.5))]
    t.far.face(('Concrete', '8f8f8d'), *(q if area([p[:2] for p in q]) < 0 else q[::-1]))
    w = t.cara((10.3, -4), (10.3, -1.9), (30, -2))
    w.quad(mauve, 0, 2.1, t.base, floor)
    rng = Random(918)
    h = t.suelo(14, -2.5)                               # clipped hedge under the railing
    t.prisma(('Foliage', '54763a'), t.rect(10.7, 18.1, -2.9, -2.0), h-.3, h+.85, ('Foliage', '64883f'), t.mid)
    for i in range(22):
        mata(t.near, t.m(10.9+i*.33, -2.9+.3*(i % 3)), h+.55, .28, .45, '5f8540', rng)
    for i in range(14):                                 # palms and agaves of the planted strip before the forecourt, position estimated
        u = 22.6+i*2.4
        palma(t.near, t.m(u, -6.2), t.suelo(u, -6.2), 2.5+rng.random()*.8, rng, '6b8a3e', 1.6)
        mata(t.near, t.m(u+1.2, -6.2), t.suelo(u+1.2, -6.2), .6, .9, '5e7b45', rng)
    t.prisma(('Concrete', '8d8b85'), t.rect(21.4, 54.8, -6.85, -5.55), t.base, t.suelo(38, -6.2)+.2, ('Foliage', '55723a'), t.mid)
    for i in range(9):                                  # terrace planting over the parapet
        mata(t.near, t.m(6+i*5.6, F0+.8), deck, .6, 1.7, '5f7d40', rng)
    baranda(f, 4, 55, top, -.15, h=.5, lines=2, step=3)

    # Shaft on the outline mapped as w1348830917: 23 storeys, long faces of two mirrored flats.
    P, roof = t.parte('w1348830917'), 131.4
    ys = pisos(deck, roof, 23)
    blue, tan = ('Glass', '5b7388'), ('Concrete', 'b3a599')
    balcony = dict(depth=1.5, back=tan, solid=False, h=1.0, rail=('Metal', 'c6c9c9'))
    wide = dict(cols=3, glass=blue, sill=.85, head=.5, r=.25, trans=2.1)
    g = t.lado(P, 14)
    thin = dict(cols=1, glass=blue, sill=.85, head=.5, r=.25, part=g.mid)
    half = [('h', .5, 3.1, balcony), ('v', 3.9, 4.9, thin), ('v', 5.9, 8.4, wide), ('v', 9.3, 11.8, wide), ('v', 12.8, 13.8, thin), ('h', 14.7, 17.8, balcony)]
    bays = half+[(k, g.width-b, g.width-a, o) for k, a, b, o in reversed(half)]
    pano(g, ys, roof, white, bays)
    gaps = [(3.1, 3.9), (4.9, 5.9), (8.4, 9.3), (11.8, 12.8), (13.8, 14.7)]
    for y in ys[1:-1]:                                  # slab edge drawn as a fine shadow
        for p, q in gaps+[(g.width-b, g.width-a) for a, b in gaps]:
            g.quad(('Concrete', 'c9cccd'), p, q, y-.5, y-.45, .01, g.near)
    # Both ends: blank flank, open corner balcony, window strip on the same plane as its back wall, long blank side.
    top = ys[-2]-.5                                     # blank under the roof
    for side, strip, end, back in ((12, 10, 9, False), (16, 18, 19, True)):
        g = t.lado(P, side, not back)                   # from the flank outwards
        flank, corner = (P[13], P[12]) if side == 12 else (P[16], P[17])
        inner = P[11] if side == 12 else P[18]
        heel = (flank[0], inner[1])
        g.quad(white, 0, g.width, top, roof)
        h = t.cara(corner, inner, (30, 10))
        h.quad(white, 0, h.width, top, roof)
        t.plano(tan, [t.m(*p) for p in (flank, corner, inner, heel)], top, False)
        w = t.cara(heel, inner, (30, 20))
        w.quad(tan, 0, w.width, deck, top)
        w.quad(blue, .6, w.width-.9, deck, top-.3, .04, w.mid)
        for k in range(4):
            u = .6+(w.width-1.56)*k/3
            w.quad(FRAME, u, u+.06, deck, top-.3, .08, w.near)
        w = t.cara(flank, heel, (30, 10))
        w.quad(white, 0, w.width, deck, top)
        n = corner[0]+(1.4 if side == 12 else -1.4), inner[1]
        line, rear = [flank, corner, inner], [heel, n, (inner[0]+(.1 if side == 12 else -.1), inner[1])]
        cut = Polygon([t.m(*p) for p in line+[heel]]).exterior.is_ccw
        if cut:
            line, rear = line[::-1], rear[::-1]
        for y in ys[1:-2]:
            t.onda(white, [t.m(*p) for p in line], [t.m(*p) for p in rear], y, h=.95, rail=False, ends=(False, False), part=t.mid)
        g = t.lado(P, strip)
        w = g.width
        pano(g, ys, roof, white, [('v', .3, w-.3, dict(cols=2, glass=blue, sill=.75, head=.45, r=.15, wall=tan))])
        g = t.lado(P, end, not back)
        g.quad(white, 0, g.width, deck, roof)
        for c in (7.0, 9.6):
            g.puntos(c-.25, c+.25, ys[:-1], 1.4, 1.9)
    # Rear, seen in one blurred photo: blank core, small windows and a window strip beside it, flat grid to the north-west.
    t.cuerpo(white, P, deck, roof, (9, 10, 11, 12, 14, 16, 17, 18, 19))
    g = t.lado(P, 7)
    g.puntos(1.1, 1.7, ys[:-1], 1.2, 1.9)
    g = t.lado(P, 6, True)                              # from the outer corner towards the core
    for y in ys[:-1]:
        g.quad(NIGHT, 6.9, 8.3, y+.8, y+2.4, .04, g.mid)
        g.quad(FRAME, 7.57, 7.63, y+.8, y+2.4, .06, g.near)
    for k, cols in ((4, (9.2, 12.2, 15.2)), (2, (.9, 4.1, 7.3))):
        g = t.lado(P, k, True)                          # windows drawn flat, their number is estimated
        for u in cols:
            for y in ys[:-1]:
                g.quad(blue, u, u+1.9, y+.9, y+2.5, .03, g.mid)
                for j in range(3):
                    g.quad(FRAME, u+j*.92, u+j*.92+.06, y+.9, y+2.5, .05, g.near)
    remate(t, [t.m(*p) for p in P], roof, white)
    x0, x1, z0, z1 = P[10][0]+.02, P[10][0]+6, P[10][1]+.02, P[10][1]+9         # framed plant box over the block, its depth estimated
    t.prisma(('Concrete', '8f9497'), t.rect(x0+.7, x1-.7, z0+.7, z1-.7), roof, roof+2.9, ROOF)
    t.prisma(white, t.rect(x0, x1, z0, z1), roof+2.8, roof+3.5, ROOF, foot=True)
    for p, q in (((x0, z0), (x0, z1)), ((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x0, z1), (x1, z1))):
        c = t.cara(p, q, (x0+3, z0+4))
        c.box(white, 0, c.width, roof, roof+1.2, -.3, 0, c.part, True)
        n = max(2, round(c.width/1.5))
        for k in range(n+1):
            wide = .8 if k in (0, n) else .22
            u = (c.width-wide)*k/n
            c.box(white, u, u+wide, roof+1.2, roof+2.8, -.28, -.02, c.part if k in (0, n) else c.mid, True)


def vitro_loft():
    """Ribbed podium with a wrapped white box and portal frames; loft tower with a blue curtain wall."""
    t = Torre('w499545869', 'Vitro Loft', 5, 0)         # u from the north-east along the side street to the corner
    W, D = t.w, 36.2
    white, light, rib = ('Concrete', 'e6e9ea'), ('Concrete', 'b4bbbf'), ('Concrete', '8d8d8f')
    ink, grey, steel = ('Concrete', '484c54'), ('Concrete', '5b5e62'), ('Concrete', '717b8a')
    sof, deck = 33.0, 47.0
    f, s = t.cara((0, 0), (W, 0)), t.cara((W, 0), (W, D))
    t.plano(light, t.rect(0, W, 0, D), sof, False)
    t.plano(ROOF, t.rect(0, W, 0, D), deck)
    for a, b in (((0, 0), (0, D)), ((0, D), (W, D))):   # sides without a photo
        g = t.cara(a, b)
        g.quad(white, 0, g.width, t.base, deck+.9)
    # Ribbed cladding: a flat grey field with a raised rib every 22 cm.
    f.quad(rib, 19, 42.5, 36, 46.4)
    f.quad(rib, 19, W, sof, 36)
    f.box(rib, 19, 42.5, 46.4, deck+.3, -.4, 0, f.part, True)
    s.quad(rib, 0, D, sof, 36)
    hi = ('Concrete', 'aeb0b2')
    lamas(f, hi, 19, 42.5, 36.05, 46.4, .05, .25, .5, f.mid)
    lamas(f, hi, 19, W, sof+.05, 36, .05, .25, .5, f.mid)
    lamas(s, hi, 0, D, sof+.05, 36, .05, .25, .5, s.mid)
    s.quad(NIGHT, .2, 2.1, 34.0, 34.5, .08, s.mid)      # short slot in the band at the corner
    # White frame at the north-east end over the garage mouth.
    f.wall(white, 0, 19, 33.6, 49.2, [(5.5, 18, 41.2, 48.2)], reveal=.5)
    f.quad(rib, 5.5, 18, 41.2, 48.2, -.5)
    lamas(f, hi, 5.5, 18, 41.25, 48.2, -.45, .25, .5, f.mid)
    f.box(white, 0, 19, deck, 49.2, -.5, -.02, f.mid, True)
    f.quad(white, 0, 19, sof, 33.6)
    # White box that turns the corner, three long slots.
    t.prisma(light, t.rect(42.5, W+.6, -.6, 4.6), 36, 50, ROOF, foot=True)
    b, c = t.cara((42.5, -.6), (W+.6, -.6)), t.cara((W+.6, -.6), (W+.6, 4.6), (40, 2))
    for y in (39.1, 41.9, 44.8):
        for g, u0, u1 in ((b, 1.9, b.width), (c, 0, 3.6)):
            g.quad(NIGHT, u0, u1, y, y+.5, .03, g.mid)
            g.quad(('Concrete', '8f979c'), u0, u1, y-.05, y, .06, g.near)
            g.quad(('Concrete', '8f979c'), u0, u1, y+.5, y+.55, .06, g.near)
    for y in (37.4, 40.5, 43.4, 46.4, 48.3):            # panel joints
        for g in (b, c):
            g.quad(('Concrete', '9aa2a6'), 0, g.width, y, y+.04, .02, g.near)
    # Dark panel and louvred wall on the street face.
    s.quad(white, 0, D, 36, deck+.9)
    s.box(ink, 4.7, 5.5, 35.2, 50.4, 0, .9, s.part, True)
    s.box(grey, 5.5, 20.8, 35.2, 48.6, 0, .55, s.part, True)
    for y in (37.4, 40.2, 43.0, 45.8):
        s.quad(('Concrete', '4c4f53'), 5.5, 20.8, y, y+.05, .57, s.near)
    s.quad(rib, 20.8, D, 36, deck+.9, .01)              # louvres over the full height, a dark seam at mid height
    lamas(s, hi, 20.8, 30.4, 36.05, 40.9, .05, .25, .5, s.mid)
    lamas(s, hi, 20.8, 30.4, 41.15, deck+.85, .05, .25, .5, s.mid)
    s.quad(NIGHT, 20.8, 30.4, 40.9, 41.1, .06, s.mid)
    s.box(white, 30.4, D, 35.7, 49.2, -.3, .9, s.part, True)            # white box at the Miró end
    for y in (38.6, 43.4):
        s.quad(('Concrete', 'b9bfc2'), 30.4, D, y, y+.05, .92, s.near)
    for y in (40.2, 45.0):                              # small square vents
        s.quad(NIGHT, 34.2, 34.7, y, y+.5, .93, s.mid)
    # Ground floor set back between square columns on both streets.
    fl, fs = 27.3, 26.4                                 # glazing foot on the side street and on the main street
    piso(t, ('Concrete', '9c9a94'), 0, W, 0, D)
    f.part.face(('Concrete', '8b8882'), *[s.at(u, y) for u, y in ((D, t.base), (0, t.base), (0, t.suelo(W, 0)+.05), (D, t.suelo(W, D)+.05))])
    g = t.cara((0, 4.3), (W-4, 4.3))
    vidriera(g, 15, W-4, fl, sof, 0, step=1.25, rows=(1.0, 2.1, 3.1, 4.1, 5.0))
    g.quad(('Concrete', '3c3d3f'), 0, 15, fl, sof, -6)
    t.muro(grey, *((t.m(15, 4.3), t.m(15, 10.3)) if g.flip else (t.m(15, 10.3), t.m(15, 4.3))), fl, sof, t.mid)
    h = t.cara((W-4, 4.3), (W-4, D))
    vidriera(h, 0, h.width-6, fs, sof, 0, step=1.25, rows=(1.0, 2.1, 3.2, 4.3, 5.4))
    h.quad(white, h.width-6, h.width, fs, sof)
    for u in (19.5, 25.3, 31.1, 36.9, 42.4, W-.9):
        t.far.bar(ink, t.m(u, .9), t.e, .78, .78, t.base, sof)
        t.mid.bar(ink, t.m(u, 4.1), t.e, 1.4, .7, t.base, sof)
    for v in (7.3, 13.8, 20.3, 26.8, 33.3):
        t.far.bar(ink, t.m(W-.9, v), t.e, .78, .78, t.base, sof)
        t.mid.bar(ink, t.m(W-3.9, v), t.n, 1.4, .7, t.base, sof)
    rng = Random(5458)
    for i in range(8):                                  # low hedge by the corner columns
        mata(t.near, t.m(36+i*1.3, .35), t.suelo(36+i*1.3, .35), .45, .6, '587a3a', rng)

    # Shaft on w1348853112. Two storeys per loft, 24 slabs over the podium.
    P, roof = t.parte('w1348853112'), 118.2              # mapped as a plain rectangle
    a0, a1, d0, d1 = (P[2][0]+P[3][0])/2, (P[0][0]+P[1][0])/2, (P[0][1]+P[3][1])/2, (P[1][1]+P[2][1])/2
    t.dentro = (25, 13)
    ys = pisos(deck, roof, 25)
    n = t.cara((a0, d0), (a1, d0))
    brown, blue = ('Glass', '5b5960'), ('Glass', '74acc9')
    span = 32.0
    zones = [(0, 8, 0, 22.5, brown), (0, 8, 22.5, span, blue), (8, 12, 0, span, blue), (12, 13, 0, span, brown), (13, 17, 0, span, blue),
             (17, 18, 0, span, brown), (18, 23, 0, span, blue), (23, 25, 0, span, brown)]
    for k0, k1, u0, u1, c in zones:
        n.quad(c, u0, u1, ys[k0], ys[k1], -.05)
    for k in range(25):
        y = ys[k]
        n.quad(white, 0, span, y-.16, y+.16, .06)
        if k % 2:
            n.box(white, 0, span, y-.1, y+.1, .06, .22, n.near)
        for i in range(26):
            if rng.random() < .34:
                u = span*i/26
                base = brown if any(z[0] <= k < z[1] and z[2] <= u < z[3] and z[4] is brown for z in zones) else blue
                n.quad(('Glass', shade(base[1], rng.choice((.72, .85, 1.15, 1.3)))), u+.05, u+1.17, y+.17, ys[k+1]-.17, 0, n.near)
    for i in range(27):
        u = (span-.06)*i/26
        n.quad(('Metal', 'cfd6d9'), u, u+.06, ys[0], roof, .08, n.near)
    for i in range(6):
        u = (span-.25)*i/5
        n.quad(('Metal', 'cfd6d9'), u, u+.2, ys[0], roof, .1, n.mid)
    for u, y, c in ((17, 50.4, '8fb54a'), (21, 60.2, 'd9c94a'), (30.2, 50.2, 'b8434b'), (9, 56, '5b8fc4'), (14, 73, '8fb54a'), (26, 79, 'b8434b')):
        n.box(('Metal', c), u-.9, u+.9, y, y+1.5, 0, .9, n.mid, True)
        n.quad(NIGHT, u-.7, u+.7, y+.2, y+1.3, .92, n.near)
    pano(t.cara((a0+span, d0), (a1, d0)), ys, roof, white, [('v', .9, 2.5, dict(cols=1, glass=blue, sill=.9, head=.4))])
    # Portal frames in front of the podium edge.
    for u0, u1, lo, top, out, back, w in ((32, 41.5, 41.7, 49.0, 1.0, -d0, .95), (26.2, 42.2, 45.4, 54.6, -1.6, -d0, .8)):
        f.box(ink, u0, u1, top-w, top, back, out, f.part, True)
        for u in (u0, u1-w):
            f.box(ink, u, u+w, lo, top-w, back if lo > 45 else -.05, out, f.part, True)
            if lo < 45:
                f.box(ink, u, u+w, 46.4, top-w, back, -.05, f.mid, True)
    # Street end: blank strip with two dark fields, paired openings, tall windows, projecting fin.
    g = t.cara((a1, d0), (a1, d1))
    pano(g, ys, roof, white, [])
    for lo, hi in ((109.5, roof), (87.5, 94), (64.5, 71)):
        g.box(('Concrete', '6a6f75'), .05, 6.4, lo, hi, 0, .12, g.part, True)
    for k in range(1, 25, 2):
        y = ys[k]
        for u in (7.3, 9.3):
            g.quad(NIGHT, u, u+.75, y+.9, y+1.9, .05, g.mid)
            g.box(('Metal', 'c9cccb'), u+.05, u+.7, y+.1, y+.5, 0, .32, g.near, True)
        g.quad(('Concrete', '9ba1a5'), 6.6, 11.2, y-.1, y, .03, g.mid)
        g.quad(NIGHT, 11.9, 13.5, y+.2, ys[k+1]-.3, .05, g.mid)         # wide window, then a slit one storey higher
        g.quad(FRAME, 12.66, 12.73, y+.2, ys[k+1]-.3, .07, g.near)
        g.box(white, 11.8, 13.6, y+.05, y+.2, 0, .3, g.near, True)
        if k < 24:
            g.quad(NIGHT, 11.55, 11.9, ys[k+1]+.15, ys[min(k+2, 25)]-.35, .05, g.mid)
    g.box(steel, 13.8, g.width, deck, 123.0, -.6, 1.1, g.part, True)
    for k in range(1, 25):
        g.quad(('Concrete', '6a747e'), 13.8, g.width, ys[k]-.03, ys[k]+.03, 1.12, g.near)
    # South-east side: glass balconies next to the fin, pier, second stack.
    g = t.cara((a1, d1), (a0, d1))
    aqua, pane = ('Glass', 'b4d3df'), ('Glass', '8fbccf')
    pano(g, ys, roof, white, [('h', .1, 5.5, dict(depth=1.5, back=aqua, front=aqua, glass=pane, under=.3, door=(.02, .98))),
                              ('h', 5.9, 11.3, dict(depth=1.5, back=aqua, front=aqua, glass=pane, under=.3, door=(.02, .98))),
                              ('n', 11.6, 14.2, dict(color=('Concrete', '9a9794'), r=.6)),
                              ('v', 24.1, 29.2, dict(cols=4, glass=pane, sill=.5, head=.35)), ('v', 29.7, 34.8, dict(cols=4, glass=pane, sill=.5, head=.35))])
    g.box(white, 14.5, 22.6, deck, roof+1, 0, .7, g.part, True)
    g = t.cara((a0, d0), (a0, d1))                      # north-east end: dark edge, paired openings, grey field
    g.quad(white, 0, 7.8, deck, roof)
    g.quad(('Concrete', 'bcc4c8'), 7.8, g.width, deck, roof)
    g.box(('Concrete', '6a6f75'), 0, 1.3, deck, roof+1, 0, .5, g.part, True)
    for k in range(1, 25, 2):
        y = ys[k]
        for u in (3.0, 5.6):
            g.quad(NIGHT, u, u+.75, y+.9, y+1.9, .05, g.mid)
        g.box(('Concrete', '9ba1a5'), 1.5, 7.6, y-.1, y+.05, 0, .25, g.near, True)
    g.quad(('Concrete', '8e979d'), 7.8, 7.95, deck, roof, .03, g.mid)
    remate(t, t.rect(a0, a1, d0, d1), roof, white, .9)
    # Roof trellis on the north-east half.
    t.prisma(light, t.rect(a0+3, a0+14, 8, 20), roof, roof+2.6, ROOF)
    for d in (d0+.5, 13.2, d1-.7):
        t.far.bar(ink, t.m(a0+9.1, d), t.e, 17.8, .25, 122.0, 122.5)
        for i in range(5):
            (t.mid if i in (1, 3) else t.far).bar(ink, t.m(a0+.35+17.5*i/4, d), t.e, .3, .28, roof, 122.0)
    for i in range(19):
        u = a0+.4+i*.94
        t.near.bar(ink, t.m(u, 13.2), t.n, 19, .12, 122.5, 122.7)


def miro():
    """Blue-grey frames around white balconies; ribbed south-east flank."""
    t = Torre('w1348853110', 'Miró', 7, 4)              # u from the west corner along the street
    W, D = t.w, 48.0
    white, ink, trim = ('Concrete', 'eceded'), ('Concrete', '606b7c'), ('Concrete', '4d5768')
    teal, clear, rail = ('Glass', '4c7a92'), ('Glass', 'b9c9ca'), ('Metal', 'eef0ee')
    sof, deck = 29.3, 43.3
    f = t.cara((0, 0), (W, 0))
    t.plano(ROOF, t.rect(0, W, 0, D), deck)
    for a, b in (((0, 0), (0, D)), ((0, D), (W, D)), ((W, D), (W, 0))):
        g = t.cara(a, b)
        g.quad(white, 0, g.width, t.base, deck+1)
        g.quad(white, 0, g.width, deck, deck+1, -.25, g.near)
    # Four balcony storeys over the soffit, in two framed panels.
    ys = pisos(30.4, deck, 4)
    t.plano(('Concrete', 'd9dad7'), t.rect(0, W, 0, 7), sof, False)
    f.box(ink, 0, 29.0, sof, 30.8, -.3, .1, f.part, True)
    f.box(ink, 29.0, W, sof-.3, 30.9, -.3, .5, f.part, True)
    for u0, u1, out in ((0, 1.1, .2), (28.9, 30.2, .6), (W-1.3, W, .6)):
        f.box(ink, u0, u1, sof, deck+1, -.3, out, f.part, True)
    top = deck+.2
    glazed = dict(cols=3, glass=teal, sill=.12, head=.35, r=.3, trans=1.3)
    open_ = dict(depth=1.9, back=('Concrete', 'dfe0dd'), front=clear, glass=teal, door=(.2, .8))
    g = t.cara((1.1, 0), (28.9, 0))
    left = [('v', 1.0, 4.7), ('h', 5.1, 9.6), ('v', 10.1, 13.8), ('h', 14.2, 18.6), ('v', 19.1, 22.8), ('h', 23.2, 27.6)]
    pano(g, ys, top, white, [(k, a, b, open_ if k == 'h' else glazed) for k, a, b in left], y0=30.4)
    g2 = t.cara((30.2, 0), (W-1.3, 0))
    right = [('h', .2, 6.3), ('v', 6.5, 8.5)]
    pano(g2, ys, top, white, [(k, a, b, dict(open_, depth=2.4) if k == 'h' else glazed) for k, a, b in right], y0=30.4)
    for p, bays in ((g, left), (g2, right)):
        for k, a, b in bays:
            for y in ys[:-1]:
                if k == 'h':                            # white slab edge, handrail and posts of the glass guards
                    if y > ys[0]:
                        p.box(white, a-.1, b+.1, y-.28, y+.08, 0, .55 if p is g else .25, p.mid, True)
                    p.box(rail, a, b, y+1.0, y+1.07, 0, .09, p.near, True)
                    for i in range(6):
                        u = a+(b-a-.07)*i/5
                        p.box(rail, u, u+.07, y, y+1.05, .02, .08, p.near, True)
                elif p is g:                            # slatted guard on one half of the stacked glazing
                    for i in range(5):
                        p.box(rail, a-.5, a+1.7, y+.15+i*.18, y+.22+i*.18, .3, .36, p.near, True)
                    if y > ys[0]:
                        p.box(white, a-.5, a+1.7, y-.15, y+.05, 0, .4, p.near, True)
                else:                                   # the glazed corner box stands out
                    if y > ys[0]:
                        p.box(white, a-.05, b, y-.25, y+.1, 0, .5, p.near, True)
    f.box(white, 0, W, deck, deck+1, -.25, -.02, f.mid, True)
    # Ground floor set back behind square columns; dark lobby wall and garage mouth.
    piso(t, ('Concrete', 'a9a7a2'), 0, 33.6, .2, 9, .32)
    piso(t, ('Concrete', '9a9994'), 33.6, W, .2, 9, .02)
    for k, (u0, u1) in enumerate(((3, 12), (12, 21), (21, 33.4))):       # one step, stacked along the slope
        f.box(('Concrete', 'bdbbb6'), u0, u1, t.base, t.suelo(u1, 0)+.17, -.2, .2, f.mid, True)
    fl = t.suelo(38, 4)
    g = t.cara((0, 4), (W, 4))
    g.quad(white, 0, W, sof-.3, sof)
    g.quad(white, 0, 3, t.base, sof-.3)
    for a, b in ((3, 8.4), (9.2, 13.8), (14.6, 19.2), (20, 24.6), (25.4, 29.6)):
        vidriera(g, a, b, t.suelo((a+b)/2, 4)+.3, sof-.3, 0, step=1.45, rows=(1.2, 2.1) if a < 18 else (2.3,), frame=('Metal', 'd9dcda'))
        g.quad(white, a, b, t.base, t.suelo((a+b)/2, 4)+.3)
        g.quad(white, b, 30.0 if b > 29 else b+.8, t.base, sof-.3)
    lobby = ('Concrete', '5a4d45')
    g.quad(lobby, 30.0, 33.6, fl, sof-.3)
    for i in range(1, 5):
        g.quad(('Concrete', '473c36'), 30.0, 33.6, fl+i*.75, fl+i*.75+.03, .02, g.near)
    for i in range(1, 4):
        g.quad(('Concrete', '473c36'), 30+i*.9, 30.03+i*.9, fl, sof-.3, .02, g.near)
    g.quad(('Concrete', '2e2f31'), 33.6, W-.8, fl, sof, -5)
    t.plano(('Concrete', '3a3b3d'), t.rect(33.6, W-.8, .5, 9), sof-.05, False, t.mid)
    g.jambas(('Concrete', '77787a'), 33.6, W-.8, fl, sof, 5)
    for u in (3.4, 8.8, 14.2, 19.6, 25, 33.8, W-.9):
        t.far.bar(white, t.m(u, .8), t.e, .85, .85, t.base, sof)

    # Shaft on the outline mapped as w1348853111, flush with the podium front: 19 storeys, the right half higher.
    P, roof, crown = t.parte('w1348853111'), 98.5, 101.8
    ys = pisos(deck, roof, 19)
    f = t.lado(P, 9, True)
    w = f.width
    slab = dict(depth=1.6, back=('Concrete', '9aa3a8'), glass=teal, h=.95)
    pano(f, ys, roof, white, [('h', 1.9, 5.7, dict(depth=.9, front=white, back=teal, glass=blue_of(teal), h=.9)),
                              ('h', 7.3, 10.2, dict(slab, solid=False, rail=rail)),
                              ('h', 11.1, 15.2, dict(slab, solid=False, rail=rail)),
                              ('h', 16.4, 21.5, slab), ('v', 22.4, 26.8, dict(cols=3, glass=blue_of(teal), sill=.12, head=.2, r=.2)),
                              ('h', 27.5, 31.5, slab), ('v', 32.0, 33.8, dict(cols=1, glass=teal, sill=1.0, r=.5))])
    for u0, u1, out, hi in ((0, 1.7, .5, roof+1), (w-1.9, w, .5, roof+1), (10.3, 11.0, .35, roof), (15.3, 16.2, .8, crown), (21.6, 22.2, .6, crown), (26.9, 27.4, .6, crown)):
        f.box(ink if u0 in (0, w-1.9) else white, u0, u1, deck, hi, -.3, out, f.part, True)
    f.box(ink, 1.7, 15.3, roof-.1, roof+1, -.3, .5, f.part, True)
    f.box(ink, 31.5, w-1.9, roof-.1, roof+1, -.3, .5, f.part, True)
    for y in ys[1:-1]:
        f.box(white, 7.3, 15.2, y-.25, y+.1, 0, .2, f.near, True)           # one slab edge runs past both open balconies
    for y in ys[1:-1]:                                  # balcony slabs of the right half stand forward
        for u0, u1 in ((16.4, 21.5), (27.5, 31.5)):
            f.box(white, u0, u1, y-.25, y+.15, 0, .7, f.near, True)
            f.box(rail, u0, u1, y+.85, y+.92, .62, .68, f.near, True)
            for k in range(6):
                u = u0+(u1-u0-.05)*k/5
                f.quad(rail, u, u+.05, y+.15, y+.85, .66, f.near)
    t.prisma(white, t.rect(P[10][0]+15.3, P[10][0]+31.5, .05, 13.4), roof, crown, ROOF)
    c = t.cara((P[10][0]+15.3, .05), (P[10][0]+31.5, .05), (20, 5))
    c.box(ink, 0, c.width, roof-.1, crown, 0, .8, c.part, True)          # solid band, no glass
    # North-west flank: dark piers by the street, then white wall with small windows, one strip inside the notch.
    pane = dict(cols=1, glass=NIGHT, sill=1.0, head=.5, r=.2)
    g = t.lado(P, 10)
    pano(g, ys, roof, white, [('v', 1.5, 2.6, dict(pane, sill=.3, part=g.mid))])
    for u0, u1 in ((0, 1.4), (2.7, g.width)):
        g.box(ink, u0, u1, deck, roof+1, 0, .35, g.part, True)
    g = t.lado(P, 12)
    pano(g, ys, roof, white, [('v', 4.4, 5.4, dict(pane, part=g.mid))])
    g.box(ink, 0, 3.2, deck, roof+1, 0, .35, g.part, True)
    for k, a in ((14, 1.1), (16, 1.1)):
        pano(t.lado(P, k), ys, roof, white, [('v', a, a+1.4, dict(pane, cols=2))])
    # South-east flank: dark pier with a window strip, then vertical ribs.
    g = t.lado(P, 8, True)
    pano(g, ys, roof, white, [('v', .5, 1.5, dict(pane, sill=.5, wall=trim, part=g.mid))])
    g.box(trim, 1.6, g.width, deck, roof+1, 0, .3, g.part, True)
    for k, n in ((6, 3), (4, 2), (2, 2), (0, 2)):
        g = t.lado(P, k, True)
        ribs = [.55+(g.width-1.1-1.0)*i/(n-1) for i in range(n)]
        pano(g, ys, roof, white, [('n', u, u+1.0, dict(color=('Concrete', '8b8a88'), r=.35)) for u in ribs])
        for u in ribs:
            for y in ys[1:-1]:
                g.quad(('Concrete', '767574'), u, u+1.0, y-.06, y+.06, -.32, g.near)
    t.cuerpo(white, P, deck, roof, (0, 2, 4, 6, 8, 9, 10, 12, 14, 16))
    remate(t, [t.m(*p) for p in P], roof, white)


def blue_of(c):
    return c[0], shade(c[1], .8)


def del_rey():
    """Cream twin-winged tower with condensers on window ledges over a tan garage."""
    t = Torre('w383889969', 'Del Rey', 3, 0)            # u from the north corner along the street
    W, D = t.w, 36.8
    tan, cream, butter = ('Concrete', 'b7a679'), ('Concrete', 'dfd09c'), ('Concrete', 'e9ddb2')
    deep = ('Concrete', 'b5a882')
    deck = 38.2
    t.plano(ROOF, t.rect(0, W, 0, D), deck)
    f = t.cara((0, 0), (W, 0))
    slots = [(1.2, W-1.2, lo, lo+1.05) for lo in (32.9, 35.9)]
    mouth = (3, 38, t.base, 30.4)
    f.wall(tan, 0, W, t.base, deck+1, [*slots, mouth], reveal=.5)
    for a, b, lo, hi in slots:
        f.quad(('Concrete', '34322d'), a, b, lo, hi, -3)
        t.plano(('Concrete', '6b6558'), [f.xz(u, d) for u, d in ((a, -.5), (b, -.5), (b, -3), (a, -3))], hi, False)
        t.plano(('Concrete', '7d7665'), [f.xz(u, d) for u, d in ((a, -.5), (b, -.5), (b, -3), (a, -3))], lo, True)
        for i in range(1, 6):
            f.box(('Concrete', '8d8264'), a+(b-a)*i/6, a+(b-a)*i/6+.5, lo, hi, -1.2, -.7, f.near, True)
    f.quad(('Concrete', '2f2e2b'), 3, 38, t.base, 30.4, -7)
    gl = t.suelo(25, 0)
    for y, c, up in ((30.4, '6f6a5c', False), (gl, '8b8983', True)):
        t.plano(('Concrete', c), [f.xz(u, d) for u, d in ((3, 0), (38, 0), (38, -7), (3, -7))], y, up)
    f.quad(('Concrete', '8b8983'), 3, 38, t.base, gl)                     # kerb up to the garage floor
    for a, b, lo, hi, d in ((3, 38, gl, 30.4, -7), *((*q, -3) for q in slots)):
        f.jambas(deep, a, b, lo, hi, -.5-d, -.5)        # side walls of the openings
    for u in (11.5, 20.5, 29):
        t.mid.bar(tan, t.m(u, .9), t.e, .6, .6, t.base, 30.4)
    for a, b in (((0, 0), (0, D)), ((0, D), (W, D)), ((W, D), (W, 0))):
        g = t.cara(a, b)
        g.quad(tan, 0, g.width, t.base, deck+1)
        g.quad(tan, 0, g.width, deck, deck+1, -.25, g.near)
    f.quad(tan, 0, W, deck, deck+1, -.25, f.near)
    rng = Random(3838)
    for i in range(6):
        mata(t.near, t.m(1.2+i*1.9, .5), t.suelo(5, .5), .6, 1.3, '55703a', rng)

    # Shaft on the outline mapped as w1348830931: two wings of two window columns, blank shoulders, a deep slot at each end.
    P, roof = t.parte('w1348830931'), 93.3
    ys = pisos(deck, roof, 20)
    pane = dict(cols=2, glass=NIGHT, sill=.8, head=.42, r=.25)
    cols = [(.9, 2.8), (3.8, 5.7)]
    for k, back in ((12, True), (0, False), (14, False), (26, True)):
        g = t.lado(P, k, back)                          # measured from the outer corner
        pano(g, ys, roof, cream, [('v', a, b, pane) for a, b in cols])
        for a, b in cols:
            for y in ys[:-1]:                           # ledge with side cheeks under every window
                g.box(butter, a-.15, b+.15, y+.12, y+.28, 0, .62, g.near, True)
                g.box(butter, a-.15, b+.15, y+.28, y+.5, .5, .62, g.near, True)
            aires(g, a+.5, [y+.28 for y in ys[:-1]], .02, .62)
    for k in (11, 1, 15, 25):                           # small balcony boxes where the shoulder steps forward
        g = t.lado(P, k)
        g.quad(cream, 0, g.width, deck, roof)
        a = (g.width-1.0)/2
        g.volado(butter, a, a+1.0, ys[:-1], out=.8, h=.85, door=False, part=g.mid)
        g.quad(NIGHT, a+.1, a+.9, ys[0], roof-.5, .03, g.mid)
    for k in (6, 20):                                   # back wall of the slot
        g = t.lado(P, k)
        g.quad(deep, 0, g.width, deck, roof)
        for y in ys[:-1]:
            g.quad(NIGHT, g.width/2-.55, g.width/2+.55, y+.9, y+2.3, .04, g.mid)
            for a in (.8, g.width-1.25):
                g.quad(NIGHT, a, a+.45, y+1.5, y+2.0, .04, g.near)
    for k in (3, 23):                                   # slot wall that faces the street
        g = t.lado(P, k)
        g.quad(deep, 0, g.width, deck, roof)
        if k == 3:
            g.puntos(1.6, 2.2, ys[:-1], 1.1, 2.1)
        else:
            g.volado(butter, 1.3, 2.5, ys[:-3], out=.7, h=.85, door=False, part=g.mid)
            g.quad(NIGHT, 1.4, 2.4, ys[0], ys[-3], .03, g.mid)
    t.cuerpo(deep, P, deck, roof, [k for k in range(28) if k not in (4, 5, 7, 8, 9, 17, 18, 19, 21, 22)])
    t.cuerpo(cream, P, deck, roof, (0, 1, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 25, 26))
    # Street side: staggered balconies with solid fronts. The garden side stays plain.
    g = t.lado(P, 13)
    bays, feet = [], [.6, 6.1, 11.9, 17.4]
    for a in feet:
        bays += [('v', a+.1, a+1.7, pane), ('h', a+2.2, a+4.2, dict(depth=1.4, back=deep, front=butter, h=.9))]
    pano(g, ys, roof, cream, bays)
    for i, a in enumerate(feet):
        for k, y in enumerate(ys[:-1]):
            p = a+(0 if (k+i) % 2 else 2.2)             # the projecting box changes side on every storey
            g.box(butter, p, p+2.1, y-.15, y+.85, 0, 1.15, g.mid, True)
            g.quad(('Concrete', shade(butter[1], .8)), p+.1, p+2.0, y+.85, y+.87, 1.0, g.near)
        aires(g, a+.6, [y+.1 for y in ys[:-1]], .02, .3)
    # Stepped caps over the shoulders; the slot is open to the sky at the north-west end and bridged at the other.
    remate(t, [t.m(*p) for p in P], roof, cream, .9)
    for lo, hi, step in ((P[11][1], P[10][1], -3.2), (P[3][1], P[2][1], 3.2)):
        t.prisma(cream, t.rect(P[11][0]+.04, P[11][0]+6.6, lo+.02, hi-.02), roof, roof+3.6, ROOF)
        t.prisma(cream, t.rect(P[12][0]+.02, P[11][0]+8, min(lo, lo+step), max(hi, hi+step)), roof, roof+2.3, ROOF)
    a1 = P[16][0]
    t.prisma(butter, t.rect(a1-8.5, a1-.02, P[17][1]-.02, P[24][1]+2.2), roof-5, roof+4.4, ROOF, foot=True)
    t.prisma(butter, t.rect(a1-7, a1-.03, P[16][1]+.02, P[17][1]-.02), roof, roof+3.2, ROOF)


def velure():
    """Only the upper part of the west side is photographed: floating dark bays and a blue glass box."""
    t = Torre('w1072762581', 'Velure', 0, 1)            # u from the south corner along the west side
    white, pale, ink = ('Concrete', 'dfe2e3'), ('Concrete', 'c3cacf'), ('Concrete', '9ba4ab')
    smoke, navy, blue = ('Glass', '5a666e'), ('Glass', '3a5570'), ('Glass', '3f74ad')
    deck = 41.0
    t.prisma(white, t.foot, t.base, deck, ROOF)
    t.pretil(white, t.foot, deck, 1)
    # Shaft on the outline mapped as w1348830911. The photos fit its north-west corner within 1 m.
    P = t.parte('w1348830911')
    a0, a1, d0 = P[1][0], P[0][0], P[0][1]
    wing, main, end, crown, tip = 88.2, 95.5, 92.6, 100.6, 104.3
    ys = pisos(deck, main, 17)
    low = [y for y in ys if y < wing-1.5]+[wing]
    # A photo from the west shows this side about 27 m long. The bays are spread over the 34.6 m of the map.
    k = 1.147
    cut, tail = a1-4.1*k, a1-27.3*k                     # the north wing stops two storeys lower, the south strip one
    zone = lambda u0, u1, d1=60: Polygon([(u0, 0), (u1, 0), (u1, d1), (u0, d1)])
    body = Polygon(P)
    strip = body.intersection(zone(-9, tail, 21))
    parts = [(body.intersection(zone(cut, 60)), wing), (strip, end), (body.difference(zone(cut, 60)).difference(strip), main)]
    parts = [(list(q.exterior.coords)[:-1], top) for shape, top in parts for q in polygons(shape)]
    south = next(ring for ring, top in parts if top == main)
    for ring, top in parts:
        for n, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
            g = t.lado(ring, n)
            if max(p[1], q[1]) < d0+.3:                 # the west side is composed below
                continue
            c = Point((p[0]+q[0])/2, (p[1]+q[1])/2).buffer(.1)
            y0 = max([h for other, h in parts if other is not ring and Polygon(other).intersection(c).area > .005], default=deck)
            if y0 < top:
                g.quad(white, 0, g.width, y0, top)
        t.plano(ROOF, [t.m(*p) for p in ring], top)
    # West side, measured from its north end.
    t.dentro = (20, 14)
    f = t.cara((a1, d0), (cut, d0))
    pano(f, low, wing, pale, [('n', 1.9, 4.0, dict(color=smoke, r=.35, hasta=-1))])
    for y in low[1:-2]:                                 # continuous dark strip with thin dark transoms
        f.quad(('Metal', '4b5459'), 1.9, 4.0, y, y+.08, -.3, f.near)
    f.quad(('Metal', '4b5459'), 2.92, 2.98, deck, low[-2], -.3, f.near)
    f.box(pale, 0, f.width, wing, wing+1, -.25, .35, f.part, True)
    g = t.cara((cut, d0), (tail, d0))
    deep = dict(depth=1.7, back=('Concrete', 'a9a19c'), glass=smoke, h=.95, door=(.08, .85))
    pano(g, ys, main, white, [('h', .6, 4.0, dict(deep, hasta=15)), ('h', 5.0, 8.9, dict(deep, hasta=15)),
                              ('h', 10.8, 14.5, deep), ('h', 15.5, 18.2, dict(deep, desde=15)),
                              ('h', 19.1, 23.0, deep), ('v', 24.0, 25.3, dict(cols=1, glass=navy, sill=.6, head=.4, r=.3))])
    g.quad(navy, 15.6, 18.1, deck, ys[15]-.35, .04)     # blue strip, balconies over its last two storeys
    for y in ys[1:15]:
        g.quad(('Metal', '2d4154'), 15.6, 18.1, y, y+.07, .06, g.near)
    g.quad(('Metal', '2d4154'), 16.82, 16.88, deck, ys[15]-.35, .06, g.near)
    bay, low_bay = ('Metal', '6d777d'), main-2*(ys[1]-ys[0])+.3
    for u0, u1 in ((.05, 4.5), (4.8, 9.5)):             # two glazed bays, two storeys each, hung from the top
        g.box(bay, u0, u1, low_bay, main+.4, 0, 1.3, g.part, True)
        g.quad(smoke, u0+.1, u1-.1, low_bay+.1, main+.3, 1.33, g.mid)
        for n in range(5):
            u = u0+.1+(u1-u0-.26)*n/4
            g.quad(('Metal', '78848a'), u, u+.06, low_bay+.1, main+.3, 1.36, g.near)
        for y in (low_bay+1.5, low_bay+2.8, low_bay+4.4):
            g.quad(('Metal', '78848a'), u0+.1, u1-.1, y, y+.06, 1.37, g.near)
    for u0, u1, out in ((9.6, 10.7, .5), (14.6, 15.4, .35), (18.3, 19.0, .35), (23.1, 23.9, .35), (25.4, g.width, .35)):
        g.box(white, u0, u1, deck, main+.8, 0, out, g.part, True)
    for y in ys[1:-1]:
        for u0, u1 in ((10.8, 14.5), (19.1, 23.0)):
            g.box(('Metal', 'aeb6ba'), u0, u1, y+1.0, y+1.06, -.06, 0, g.near, True)
    g = t.cara((tail, d0), (a0, d0))                    # lower strip at the south end with one narrow dark window line
    pano(g, [y for y in ys if y < end-1.5]+[end], end, pale, [('n', .2, 1.1, dict(color=navy, r=.3, hasta=-1))])
    t.pretil(white, [t.m(*p) for p in south], main, 1)
    # Crown: white block, glass box towards the south and a light roof trellis.
    n0, n1, b0, b1 = a1-10.2*k, a1-19.8*k, a1-20.7*k, a1-27.3*k     # measured from the north end
    t.prisma(white, t.rect(n1, n0, d0+1.5, d0+15), main, crown, ROOF)
    t.prisma(blue, t.rect(b1, b0, d0+.5, d0+9.9), main, tip-1.2, ('Concrete', 'b9c0c4'))
    c = t.cara((b0, d0+.5), (b1, d0+.5))
    for i in range(6):
        c.quad(('Metal', 'b4c3d0'), (c.width-.07)*i/5, (c.width-.07)*i/5+.07, main, tip-1.2, .03, c.near)
    for n in range(1, 6):
        c.quad(('Metal', 'b4c3d0'), 0, c.width, main+n*1.2, main+n*1.2+.06, .035, c.near)
    mid = (n0+n1)/2
    for d in (d0+.6, d0+15):
        t.far.bar(ink, t.m(mid, d), t.e, n0-n1, .25, tip-.3, tip)
    for u in (n1, n0):
        t.far.bar(ink, t.m(u, d0+7.8), t.n, 14.5, .25, tip-.3, tip)
        for d in (d0+.6, d0+15):
            t.far.bar(ink, t.m(u, d), t.e, .25, .25, main, tip-.3)
    for i in range(13):
        t.near.bar(ink, t.m(n1+.7+i*.8, d0+7.8), t.n, 14.4, .1, tip-.25, tip-.05)


def solaris():
    """Cream and white tower with a central crown slab over a blank white podium."""
    t = Torre('w1349030394', 'Solaris', 0, 2)           # u from the west corner; d from the south-west side
    W, D = t.w, 40.4
    white, cream, grey = ('Concrete', 'f0f1ef'), ('Concrete', 'ece5d2'), ('Concrete', 'bfc9cc')
    ochre, teal, sky = ('Concrete', 'd59a4a'), ('Glass', '8fb9b6'), ('Glass', 'a9cdd4')
    deck = 44.6
    E0 = W
    f, s = t.cara((E0, 0), (E0, D)), t.cara((0, 0), (E0, 0))
    L = t.parte('w1349030412')                          # podium outline, its north-west side is slanted
    t.plano(ROOF, [t.m(*p) for p in L], deck)
    for g in (t.lado(L, 5), t.cara(L[0], (E0, L[0][1]))):
        g.quad(white, 0, g.width, t.base, deck+1)
    # South-west podium wall: two bands of three ventilation fields. The left end of the third one is hidden, its width is an estimate.
    vents = [(a, b, y, y+1.6) for y in (38.6, 42.0) for a, b in ((15.5, 20.4), (21.1, 26.0), (26.7, 31.6))]
    s.wall(white, 0, E0, t.base, deck+1, vents, reveal=.25)
    for a, b, lo, hi in vents:
        s.quad(('Concrete', '8f9596'), a, b, lo, hi, -.25)
        for i in range(round((b-a)/.42)+1):
            u = a+(b-a-.1)*i/round((b-a)/.42)
            s.quad(white, u, u+.1, lo, hi, -.1, s.near)
        for k in range(5):
            s.quad(white, a, b, lo+(hi-lo-.08)*k/4, lo+(hi-lo-.08)*k/4+.08, -.09, s.near)
    for y in (37.4, 41.0, 44.4):
        s.quad(('Concrete', 'd5d8d8'), 0, E0, y, y+.05, .02, s.near)
    # Street side: blank wall over a set-back ground floor, narrow slits, louvred windows at the north end.
    g0 = max(t.suelo(E0, d) for d in (2, 18, 30))
    sof, end = 37.0, 33.0
    f.quad(white, 0, end, sof, deck+1)
    f.quad(white, end, D, sof, deck+1, -2.2)
    f.box(white, 24, end, deck+1, 48.2, -.3, 0, f.part, True)           # the wall rises north of the glass
    f.quad(white, 37.6, D, t.base, deck+1, -.02)
    f.quad(sky, end, 37.6, deck+1.5, deck+2.7, -2.1)    # glass rail over the louvred bays
    n = t.cara((E0, end), (E0-2.2, end), (E0-1, 20))
    n.quad(white, 0, 2.2, sof, deck+1)
    n = t.cara((E0-2.2, 37.6), (E0, 37.6), (E0-1, 39))
    n.quad(white, 0, 2.2, t.base, deck+1)
    t.plano(('Concrete', 'dfe0dd'), t.rect(E0-9, E0, 0, D), sof, False)
    for d, lo in ((9, 39.5), (17, 39.5), (26.5, 40.6)):
        f.quad(('Concrete', '70777a'), d, d+.28, lo, lo+5.2, .03, f.mid)
    for i in range(4):
        y = sof+.5+i*2.35
        f.quad(NIGHT, end+.5, 37.3, y, y+1.9, -2.15, f.mid)
        for k in range(7):
            f.quad(('Metal', 'd7dbda'), end+.5, 37.3, y+.1+k*.26, y+.2+k*.26, -2.1, f.near)
        for u in (end+.5, end+2, 37.2):
            f.quad(FRAME, u, u+.08, y, y+1.9, -2.08, f.near)
    f.box(('Concrete', 'dfe5e5'), end-1, 37.6, sof-.9, sof-.3, -2.2, -.1, f.mid, True)
    back = t.cara((E0-6, 0), (E0-6, D))
    back.quad(('Concrete', '8d9393'), 0, D, g0, sof)
    back.quad(('Glass', '4a5a5f'), 12, 28, g0+.2, sof-.9, .04, back.mid)
    for i in range(9):
        back.quad(FRAME, 12+i*1.99, 12.08+i*1.99, g0+.2, sof-.9, .07, back.near)
    t.plano(('Concrete', 'b2b1ab'), t.rect(E0-6, E0, 0, D), g0)
    f.quad(white, 0, D, t.base, g0)
    f.box(white, 20, 33, g0, g0+1.0, -.5, -.1, f.mid, True)   # low planter wall
    for d in (.5, 19.3):
        t.mid.bar(white, t.m(E0-.8, d), t.e, .5, .8, t.base, sof)
    rng = Random(4903)
    for i in range(6):
        mata(t.near, t.m(E0-.7, 21+i*2), g0+.6, .55, .9, ('4c6b33', '5f2f38')[i % 2], rng)
    # Glazed terrace screen on the street side, its lower edge curves down to the north.
    for i in range(12):
        a, b = 1+i*1.9, 1+(i+1)*1.9
        h0, h1 = (deck+1-1.1*sin(pi*min(1, max(0, (x-1)/22.8))) for x in (a, b))
        f.part.face(sky, f.at(b, h1, .06), f.at(a, h0, .06), f.at(a, deck+2.6, .06), f.at(b, deck+2.6, .06))
        f.box(FRAME, a, a+.06, h0, deck+2.6, .06, .12, f.near, True)
    f.box(FRAME, 1, 23.8, deck+2.6, deck+2.68, .0, .12, f.near, True)
    f.quad(white, 0, D, deck, deck+1, -.25, f.near)
    s.quad(white, 0, E0, deck, deck+1, -.25, s.near)

    # Shaft on the outline mapped as w1349030411.
    P, roof, fin = t.parte('w1349030411'), 116.8, 121.6
    ys = pisos(48.0, roof, 23)                          # one more storey below, down to the podium deck
    # Street face, spread over the mapped length: corner boxes, balconies, glass strip, grooved centre, and the same again in mirror.
    g = t.lado(P, 1, True)                              # from the corner by the vents
    w = g.width
    bal = dict(depth=1.4, back=('Concrete', '7c8485'), front=white, h=.95, glass=NIGHT, door=(.03, .97))
    strip = dict(cols=2, glass=teal, sill=.28, head=.28, r=.18, wall=grey)
    pano(g, ys, roof, white, [('h', 7.9, 12.3, bal), ('v', 12.8, 15.7, strip), ('v', 19.2, 22.2, strip), ('h', 22.7, 27.6, bal)], deck)
    for a, b in ((3.9, 6.7), (24.3, 27.5)):             # openings of the storey behind the glass rail
        g.quad(NIGHT, a, b, 45.7, 47.3, .04, g.mid)
        for k in range(5):
            g.quad(FRAME, a+(b-a-.07)*k/4, a+(b-a-.07)*k/4+.07, 45.7, 47.3, .06, g.near)
        g.quad(FRAME, a, b, 46.45, 46.52, .065, g.near)
    g.box(white, 15.9, 19.0, deck, fin, 0, .9, g.part, True)
    side = t.cara(*[(P[2][0]+(P[1][0]-P[2][0])*15.88/w+x, P[2][1]+15.88) for x in (0, .9)], (P[2][0], P[2][1]+17.5))
    side.quad(ochre, 0, .9, deck, roof+1, .03)          # the return of the centre pier that faces the vents is ochre
    for i in range(6):
        g.quad(('Concrete', 'c9cfcf'), 16.2+i*.48, 16.3+i*.48, deck, fin, .92, g.near)
    g.quad(('Glass', '5f7c7a'), .3, 5.05, ys[0], roof-.6, .03, g.mid)   # glass between the boxes
    for y in ys[:-1]:
        g.box(white, .15, 5.2, y+.7, y+2.35, 0, .75, g.mid, True)           # closed box at the corner with a dark window
        g.quad(NIGHT, 2.7, 4.9, y+1.0, y+2.0, .77, g.mid)
        g.quad(FRAME, 3.77, 3.83, y+1.0, y+2.0, .79, g.near)
        g.box(white, 28.2, w-.15, y+.3, y+2.35, 0, .75, g.mid, True)        # the same box at the north corner, its window in the side
        q = [g.at(28.18, h, d) for h, d in ((y+1.0, .15), (y+2.0, .15), (y+2.0, .65), (y+1.0, .65))]
        g.near.face(NIGHT, *q)
        g.near.face(NIGHT, *q[::-1])
        for a, b in ((7.9, 12.3), (22.7, 27.6)):
            g.box(white, a, b, y-.25, y+.95, 0, .6, g.near, True)
            g.box(('Metal', 'd7dbda'), a, b, y+1.1, y+1.15, .5, .55, g.near, True)
    blue = ('Metal', '2f4f9a')                          # one blue awning over the lowest balcony
    g.near.face(blue, g.at(27.6, ys[1]-.3, .6), g.at(22.7, ys[1]-.3, .6), g.at(22.7, ys[1]-1.2, 1.5), g.at(27.6, ys[1]-1.2, 1.5))
    g.near.face(blue, g.at(22.7, ys[1]-.3, .6), g.at(27.6, ys[1]-.3, .6), g.at(27.6, ys[1]-1.2, 1.5), g.at(22.7, ys[1]-1.2, 1.5))
    # Side over the vents: cream wall with fine joints, seen only near the street corner. The other sides have no photo.
    g = t.lado(P, 2, True)
    g.quad(cream, 0, g.width, deck, roof)
    for y in ys[2::3]:
        g.quad(('Concrete', 'cfc8b6'), 0, g.width, y, y+.05, .02, g.near)
    t.cuerpo(white, P, deck, roof, (1, 2))
    remate(t, [t.m(*p) for p in P], roof, white)
    a1, c0, c1 = P[1][0]-.1, P[2][1]+15.9, P[2][1]+19.0
    t.prisma(white, t.rect(a1-9, a1-.02, c0, c1), roof, fin, white)
    for a, b in ((c0-5.3, c0), (c1, c1+5.3)):           # orange-brown slab on each side of the crown
        t.prisma(('Concrete', 'b9763f'), t.rect(a1-8, a1-.6, a, b), roof+2.9, roof+3.35, None, foot=True)
        t.mid.bar(white, t.m(a1-4.3, a+.3 if a < c0 else b-.3), t.e, 6.5, .3, roof, roof+2.9)


def san_marino():
    """Cream shaft with a recessed street end over a lilac podium with tall slits."""
    t = Torre('w383895744', 'San Marino', 0, 1)         # u from the west corner along the street
    W = t.w
    lilac, white, cream = ('Concrete', 'b9b8c2'), ('Concrete', 'eff0ee'), ('Concrete', 'ebe4cd')
    glass, beige, brick = ('Glass', '5c6f70'), ('Concrete', 'c9c4ae'), ('Concrete', '7a4e3b')
    sof, shop, deck = 32.5, 33.0, 40.6                   # the two photos differ by about 1 m on the soffit
    ring = [tuple(p) for p in t.foot]
    f = t.cara((0, 0), (W, 0))
    fl = t.suelo(7, 0)+.1
    t.plano(ROOF, ring, deck)
    a, b = t.m(0, 0), t.m(W, 0)
    for p, q in zip(ring, ring[1:]+ring[:1]):
        if {p, q} != {min(ring, key=lambda r: dist(r, a)), min(ring, key=lambda r: dist(r, b))}:
            t.muro(lilac, p, q, t.base, deck+1)
    slits = [(u, u+.42, 33.9, 40.5) for u in (1.7, 3.75, 5.75, 7.8, 9.75)]
    f.wall(lilac, 0, 10.6, sof, deck+1, [*slits, (7.0, 9.3, sof, shop)], reveal=.16)
    # Right of the shop: a dark service bay under a projecting beam. Only its first metre is in the photos, so the width is an estimate.
    b = t.cara((10.6, .35), (W, .35))
    bay = (.25, 3.8, fl, 33.4)
    b.wall(lilac, 0, b.width, t.base, deck+1, [bay], reveal=.2)
    b.quad(('Concrete', '2c2d30'), *bay, -5)
    b.jambas(('Concrete', '85858d'), *bay, 4.8, -.2)
    for y, up in ((fl, True), (33.4, False)):
        t.plano(('Concrete', '6c6c73'), [b.xz(u, d) for u, d in ((.25, 0), (3.8, 0), (3.8, -5), (.25, -5))], y, up)
    b.box(lilac, 0, 4.2, 33.4, 35.35, 0, .6, f.mid, True)
    f.mid.face(lilac, *[f.at(u, y, .25) for u, y in ((11.5, 35.35), (10.6, 35.35), (10.6, 35.95))])    # its top edge slopes down
    for y in (30.9, 32.2):
        b.quad(('Concrete', '9a99a4'), 0, .25, y, y+.04, .01, f.near)
    f.part.face(('Concrete', shade(lilac[1], .8)), *[f.at(10.6, y, d) for y, d in ((33.9, 0), (deck+1, 0), (deck+1, -.35), (33.9, -.35))])
    f.part.face(lilac, f.at(10.6, deck+1, -.35), f.at(W, deck+1, -.35), f.at(W, deck+1, -.6), f.at(10.6, deck+1, -.6))
    f.quad(lilac, 0, W, deck, deck+1, -.6, f.near)
    for u0, u1, lo, hi in slits:
        f.quad(NIGHT, u0, u1, lo, hi, -.16)
        for y in (35.5, 37.5, 39.5):                    # three parking storeys: lintel, slats above it, dark opening
            f.box(lilac, u0, u1, y-.1, y+.05, -.16, -.02, f.mid, True)
            for k in range(4):
                f.box(('Metal', 'b9bcc0'), u0, u1, y+.16+k*.22, y+.22+k*.22, -.14, .0, f.near, True)
    for y in (35.4, 37.4, 39.4):
        f.quad(('Concrete', 'a3a2ad'), 0, 10.6, y, y+.04, .02, f.near)
    r = t.cara((0, 1.6), (W, 1.6))
    t.plano(('Concrete', 'a9a8b0'), [t.m(0, 0), t.m(10.6, 0), t.m(10.6, 1.6), t.m(-.15, 1.6)], shop, False)
    r.quad(brick, -.15, 10.2, t.base, shop)              # the side walls of the lot splay outwards
    for i in range(1, 5):
        r.quad(('Concrete', '664131'), 0, 5.2, fl+i*.7, fl+i*.7+.03, .02, r.near)
    for i in range(1, 8):
        r.quad(('Concrete', '664131'), i*.72, i*.72+.03, fl, shop, .02, r.near)
    vidriera(r, .6, 3.4, fl+.9, sof-.5, .03, step=.95, rows=(1.3,))
    vidriera(r, 4.9, 9.3, fl, 32.0, .03, step=1.1, rows=(1.6,), frame=('Metal', 'e5e7e6'))
    r.box(('Concrete', '8fa9bd'), 4.8, 9.3, 32.0, 32.85, 0, .3, r.mid, True)
    f.box(lilac, 7.0, 9.3, shop, 33.9, 0, .25, f.mid, True)
    f.box(lilac, 9.3, 10.6, t.base, 33.9, -1.6, .25, f.part, True)
    for u in (10.8, 12.7):                              # transformer cabinets
        f.box(('Metal', '5d6f4b'), u, u+1.7, fl-.1, fl+1.7, -1.1, -.1, f.mid, True)
        f.quad(('Metal', '435238'), u+.83, u+.86, fl, fl+1.65, -.08, f.near)
        f.box(('Concrete', '9d9b95'), u-.1, u+1.8, t.base, fl-.05, -1.2, 0, f.near, True)
    rng = Random(3895)
    for i in range(4):
        mata(t.near, t.m(1+i*1.1, .5), fl-.1, .5, 1.2, ('57783a', '6a7a3a')[i % 2], rng)

    # Shaft on the outline mapped as w1349413148. Seen: the street end and the first metres of the west flank.
    P = [(2.8, 4.8), (1.9, 12.8), (.5, 24.2), (-.5, 31.6), (12.8, 33.3), (13.1, 30.9), (14.5, 31.1), (15.1, 25.9),
         (16.6, 26.1), (18, 14.8), (16.5, 14.6), (17.5, 6.7)]
    ys = pisos(41.4, 77.4, 12)
    roof = 78.2
    t.dentro = (8, 19)
    g = t.cara(P[1], P[0])                              # west flank by the street: one window column
    pano(g, ys, roof, cream, [('v', 3.8, 5.3, dict(cols=2, glass=NIGHT, sill=1.0, head=.5, r=.2))], deck)
    g = t.cara(P[2], P[1])                              # curved solid balconies on the mapped bulge
    g.quad(cream, 0, g.width, deck, roof)
    for y in ys[:-1]:
        g.quad(NIGHT, 1.2, 10.4, y+.1, y+2.35, .04, g.mid)
        for k in range(7):
            g.quad(FRAME, 1.2+k*1.52, 1.26+k*1.52, y+.1, y+2.35, .06, g.near)
    curva(g, white, [(.05, .05), (.1, 1.3), (3.3, 2.4), (7.75, 2.45), (11.35, 1.3), (11.4, .05)], 0, ys[:-1], h=.95, under=.25, rail=False)
    for p, q in zip(P[2:], P[3:]+P[:1]):                # back and south-east side: no photo, plain
        if p != P[-1]:
            g = t.cara(p, q)
            g.quad(cream, 0, g.width, deck, roof)
    g = t.cara(P[0], P[-1])                             # street end: two piers and a recessed middle
    pano(g, ys, roof, cream, [('n', 3.5, 12.1, dict(color=beige, r=1.2))], deck)
    g.quad(white, 5.2, 10.2, ys[0], ys[-1], -1.15)
    for y in ys[:-1]:
        for a, b in ((5.4, 7.3), (7.9, 10.0)):
            g.quad(glass, a, b, y+.95, y+2.4, -1.1, g.mid)
            for k in range(3):
                u = a+(b-a-.06)*k/2
                g.quad(FRAME, u, u+.06, y+.95, y+2.4, -1.07, g.near)
            g.quad(FRAME, a, b, y+1.9, y+1.96, -1.07, g.near)
            g.box(white, a-.1, b+.1, y+.82, y+.95, -1.15, -.95, g.near, True)
            g.quad(NIGHT, b-.35, b-.15, y+.4, y+.6, -1.12, g.near)
        for u in (3.75, 11.6):                          # narrow windows beside the piers
            g.quad(NIGHT, u, u+.3, y+1.1, y+2.1, -1.16, g.mid)
        for u in (4.35, 10.6):                          # small paired vents
            for k in (0, .42):
                g.quad(NIGHT, u+k, u+k+.3, y+2.05, y+2.35, -1.16, g.near)
    remate(t, [t.m(*p) for p in P], roof, cream, .9)
    t.prisma(cream, t.rect(4.5, 9, 13, 19), roof, 84, ROOF)
    t.prisma(PLASTER, t.rect(5.5, 7.6, 14, 16.5), 84, 85.4, ROOF)


def redondo(p, c, q, r, n=5):
    """Corner c between p and q replaced by a bend that starts r metres before it."""
    a, b = mover(c, p, r), mover(c, q, r)
    return [tuple((1-k/n)**2*a[i]+2*(k/n)*(1-k/n)*c[i]+(k/n)**2*b[i] for i in (0, 1)) for k in range(n+1)]


def del_caribe():
    """Rounded balconies between brown bands over a cream podium with red rails."""
    t = Torre('w1348788288', 'Del Caribe', 3, 2)        # u from the west corner along the street
    D = 37.5
    E = 32.1                                            # mapped line of the side street
    cream, brown, maroon = ('Concrete', 'e5dcc4'), ('Concrete', '96614a'), ('Concrete', '4d1f22')
    tan = ('Concrete', 'd3bd9c')                        # daylight tone of the ribbon bands; only their edges are brown
    red, terra, smoke = ('Metal', '8d2a33'), ('Concrete', 'a9623f'), ('Glass', '66757f')
    sof, deck = 34.3, 39.0
    A, B, E1 = t.m(0, 0), t.m(E, 0), D-.5
    rear = redondo(B, t.m(E, E1), t.m(0, D), 3.2)     # second rounded corner at the garage
    C = rear[0]
    arc = redondo(A, B, C, 4.2, 3)                      # three convex flutes on the corner
    flutes = [arc[0]]
    for p, q in zip(arc, arc[1:]):
        k = .6/max(dist(((p[0]+q[0])/2, (p[1]+q[1])/2), B), .1)
        for x in (.2, .8):
            o = p[0]+(q[0]-p[0])*x, p[1]+(q[1]-p[1])*x
            flutes.append((o[0]+(B[0]-o[0])*k, o[1]+(B[1]-o[1])*k))
        flutes.append(q)
    bend = [A, *flutes, t.m(E, 20.5), C]
    whole = [*bend, *rear[1:], t.m(0, D)]
    t.plano(ROOF, whole, deck)
    t.plano(('Concrete', 'cfc7b2'), whole, sof, False)
    rng = Random(7882)
    order = (lambda p, q: (p, q)) if (bend[1][0]-A[0])*-t.n[1]+(bend[1][1]-A[1])*t.n[0] < 0 else (lambda p, q: (q, p))
    faces = [Lado(t, *order(p, q)) for p, q in zip(bend, bend[1:])]
    if -(faces[0].n[0]*t.n[0]+faces[0].n[1]*t.n[1]) < 0:
        faces = [Lado(t, *order(q, p)) for p, q in zip(bend, bend[1:])]
    for f in faces:
        w = f.width
        f.quad(cream, 0, w, sof, 35.8)
        if f is faces[-1]:                              # the slot ends before the garage
            f.quad(cream, 0, w, 35.8, 37.1)
        else:
            f.quad(maroon, 0, w, 35.8, 37.1, -.45)
        f.quad(cream, 0, w, 37.1, deck+.7)
        f.quad(cream, 0, w, deck, deck+.7, -.22, t.near)
        for y, up in ((35.8, True), (37.1, False)):
            ps = [f.xz(0), f.xz(w), f.xz(w, -.45), f.xz(0, -.45)]
            t.plano(cream, ps, y, up, t.mid)
        t.plano(cream, [f.xz(0), f.xz(w), f.xz(w, -.22), f.xz(0, -.22)], deck+.7, True, t.mid)
        for k in range(4 if f is not faces[-1] else 0): # bundle of red tubes in the slot
            f.box(red, 0, w, 35.95+k*.29, 36.07+k*.29, -.16, -.02, t.mid if k % 2 else t.near, True)
        f.box(('Concrete', '9c5a45'), 0, w, sof-.05, sof+.12, 0, .07, t.near, True)
        if f is not faces[-1]:
            f.box(('Concrete', '9c5a45'), 0, w, 35.72, 35.84, 0, .06, t.near, True)
        for h in (.95, 1.25):
            f.box(red, 0, w, deck+h, deck+h+.06, -.14, -.08, t.near, True)
        for i in range(max(1, round(w/1.8))):
            u = (w-.05)*i/max(1, round(w/1.8))
            f.box(red, u, u+.05, deck+.7, deck+1.25, -.14, -.08, t.near, True)
    for u, d in ((20, 1.3), (22, 1.5), (28.6, 2.2), (29.2, 3.6)):       # terrace plants behind the rail
        mata(t.near, t.m(u, d), deck, .8, 1.9, '6f9a3c', rng)
    g = t.cara((0, 0), (0, D))
    g.quad(cream, 0, g.width, t.base, deck+.7)
    g.quad(cream, 0, g.width, deck, deck+.7, -.22, g.near)
    for p, q in zip(rear, [*rear[1:], t.m(0, D)]):      # plain cream band over the garage side
        g = Lado(t, p, q)
        if (g.n[0]*t.n[0]+g.n[1]*t.n[1]) < -.01 or (abs(g.n[0]*t.n[0]+g.n[1]*t.n[1]) <= .01 and g.n[0]*t.e[0]+g.n[1]*t.e[1] < 0):
            g = Lado(t, q, p)
        w = g.width
        g.quad(cream, 0, w, sof, deck+.7)
        g.quad(cream, 0, w, deck, deck+.7, -.22, t.near)
        t.plano(cream, [g.xz(0), g.xz(w), g.xz(w, -.22), g.xz(0, -.22)], deck+.7, True, t.mid)
        g.box(('Concrete', '9c5a45'), 0, w, sof-.05, sof+.12, 0, .07, t.near, True)
        g.box(red, 0, w, deck+1.05, deck+1.12, -.14, -.08, t.near, True)
        for i in range(max(1, round(w/2.2))):
            u = (w-.05)*i/max(1, round(w/2.2))
            g.box(red, u, u+.05, deck+.7, deck+1.1, -.14, -.08, t.near, True)
    t.cara((E-2.5, D-2.6), (0, D-1.0)).quad(cream, 0, E-2.5, t.base, sof)
    # Shops set back under the soffit.
    fl = 30.4                                           # a low step over the walk at the street corner
    t.plano(('Concrete', '9b938a'), [*bend[:-1], t.m(0, 20.5)], fl)
    for f in faces[:-1]:
        f.quad(('Concrete', '8a837a'), 0, f.width, t.base, fl)
    g = t.cara((0, 2.6), (E-2.5, 2.6))
    g.quad(('Concrete', 'b07a55'), 0, 15.6, fl, sof)
    for i in range(1, 8):
        g.quad(('Concrete', '94633f'), 0, 15.6, fl+i*.42, fl+i*.42+.03, .02, g.near)
    vidriera(g, 15.8, 20.3, fl, sof-.5, 0, step=1.5, glass=('Glass', '5f8d8c'))
    vidriera(g, 20.5, E-2.5, fl, sof-.7, 0, step=1.25, frame=('Metal', '9a9fa0'))
    g.quad(('Concrete', '4a4f52'), 15.6, E-2.5, sof-.7, sof, .01)
    g.quad(terra, 15.55, 15.85, fl, sof, .04, g.mid)
    h = t.cara((E-2.5, 2.6), (E-2.5, D-2.6))
    vidriera(h, 0, 7.5, fl, sof-.7, 0, step=1.25, frame=('Metal', '9a9fa0'))
    h.quad(('Concrete', '4a4f52'), 0, 7.5, sof-.7, sof, .01)
    h.quad(terra, 7.5, 19.6, fl, sof)
    gar = (21.0, 28.6)                                  # garage mouth on the side street near the rear corner
    for a, b in ((19.6, gar[0]), (gar[1], h.width)):
        h.quad(cream, a, b, t.base, sof)
    h.quad(('Concrete', '2e2d2c'), *gar, t.base, sof, -6)
    h.jambas(('Concrete', '8c857a'), *gar, t.base, sof, 6)
    for u, d in ((15.6, .8), (23.2, .8), (E-1.9, 1.2), (E-1.2, 9.6)):
        t.far.bar(terra, t.m(u, d), t.e, .5, .5, fl, sof)
    k = t.cara((E, 0), (E, D-4.4))
    k.box(terra, 15.5, 21, t.base, 31.8, -.9, .1, k.mid, True)     # brick planter and teal awning by the side entrance
    for i in range(5):
        mata(t.near, t.m(E-.5, 16.1+i*1.05), 31.6, .5, .7, '557839', rng)
    dome = [(.1, 33.9), (.75, 33.6), (1.2, 33.1), (1.4, 32.5)]
    for (o0, y0), (o1, y1) in zip(dome, dome[1:]):
        k.mid.face(('Metal', '2f7f7c'), k.at(14.5, y1, o1), k.at(11, y1, o1), k.at(11, y0, o0), k.at(14.5, y0, o0))
    k.quad(NIGHT, 11.6, 13.9, fl, 33.2, -2.45, k.mid)

    # Shaft on the outline mapped as w1348788297: front slab, link and lower rear volume, both with five rounded bays.
    P, roof = t.parte('w1348788297'), 78.5
    void, grey = ('Concrete', '8f8471'), ('Concrete', '77777a')
    levels = pisos(deck, 76.0, 13)

    def frente(f, ys, top, left, right, curves=None):
        """Brown ribbon bay, curved balconies, grey windows, curved balconies, brown ribbon bay.

        left and right: (out, back) of the slanted corner beyond each end, so the bands turn with it."""
        hi, L = ys[-1], f.width
        q = L/23.5
        f.quad(cream, 0, L, hi, top)
        for a, b in ((0, .2), (4.1*q, 4.3*q), (L-5.0*q, L-4.9*q)):
            f.quad(cream, a, b, deck, hi)
        for u0, u1 in ((.2, 4.1*q), (L-4.9*q, L)):
            f.quad(smoke, u0, u1, deck, hi, .25)
            for i in range(6):
                u = u0+(u1-u0-.06)*i/5
                f.quad(FRAME, u, u+.06, deck, hi, .3, f.near)
            for u in (u0, u1):
                f.part.face(cream, f.at(u, deck, 0), f.at(u, hi, 0), f.at(u, hi, .25), f.at(u, deck, .25))
        bands = dict(part=curves, h=.72, under=.42, rail=False, soffit=('Concrete', '4f392e'), ends=(False, False))
        (lo_, lb), (ro, rb) = left, right
        west = [(-.95*lo_, -.95*lb+.3), (-.45*lo_, -.3*lb+.3), (.3, .8), (3.6*q, .8), (4.1*q, .1)]
        wall = [(-.85*lo_, -.85*lb), (-.3*lo_, -.3*lb), (.3, 0), (3.6*q, 0), (4.1*q, 0)]
        east = [(L-4.95*q, .1), (L-4.4*q, .8), (L-.3, .8), (L+.45*ro, -.3*rb+.3), (L+.95*ro, -.95*rb+.3)]
        rest = [(L-4.95*q, 0), (L-4.4*q, 0), (L-.3, 0), (L+.3*ro, -.3*rb), (L+.85*ro, -.85*rb)]
        for pts, back in ((west, wall), (east, rest)):
            for (u0, o0), (u1, o1) in zip(pts, pts[1:]):        # brown edge at the foot and the top of every band
                for y in ys[:-1]:
                    for lo, hi_ in ((-.44, -.26), (.56, .74)):
                        f.near.face(brown, f.at(u1, y+lo, o1+.06), f.at(u0, y+lo, o0+.06), f.at(u0, y+hi_, o0+.06), f.at(u1, y+hi_, o1+.06))
            a, b = (pts[::-1], back[::-1]) if f.flip else (pts, back)
            for y in ys[:-1]:
                t.onda(tan, [f.xz(*p) for p in a], [f.xz(*p) for p in b], y, **bands)
        for u0, u1 in ((4.3*q, 9.0*q), (13.2*q, L-5.0*q)):      # curved solid balconies before a recess
            f.nicho(void, u0, u1, deck, hi, 1.5, cream)
            f.quad(NIGHT, u0+.5, u1-.9, deck, hi-.4, -1.44, f.mid)
            for k in range(4):
                u = u0+.5+(u1-u0-1.46)*k/3
                f.quad(FRAME, u, u+.06, deck, hi-.4, -1.4, f.near)
            arc = [(u0+.05, 0), (u0+.35, .85), (u0+1.3, 1.25), (u1-1.3, 1.25), (u1-.35, .85), (u1-.05, 0)]
            curva(f, cream, arc, -1.5, ys[:-1], h=.92, under=.3, rail=False, part=curves)
        f.quad(grey, 9.0*q, 9.3*q, ys[0], ys[-1])
        f.quad(grey, 12.9*q, 13.2*q, ys[0], ys[-1])
        f.vanos(9.3*q, 12.9*q, ys, grey, cols=4, glass=smoke, sill=.85, head=.25, r=.15)

    def esquinas(ring, pair, hi, top):
        """Slanted corners beside a ribbon front: glass next to the front, then blank."""
        for k in pair:
            g = t.lado(ring, k, k == pair[0])
            g.quad(smoke, 0, g.width*.8, deck, hi, .03)
            g.quad(cream, g.width*.8, g.width, deck, hi)
            g.quad(cream, 0, g.width, hi, top)

    def paso(a, b):
        return abs(a[0]-b[0]), abs(a[1]-b[1])

    # Front slab. Its corners are slanted; the ribbon glass turns round them.
    front, link, rear_ = P[5:25], [P[5], P[4], P[3], P[2], P[27], P[26], P[25], P[24]], [P[0], P[1], P[28], P[29], P[30], P[31]]
    f = t.lado(front, 9)
    frente(f, levels, roof, paso(P[13], P[14]), paso(P[15], P[16]))
    f.box(('Concrete', '8a5a48'), 0, f.width, roof-.12, roof, 0, .12, f.mid, True)
    esquinas(front, (8, 10), levels[-1], roof)
    t.cuerpo(cream, front, deck, roof, (8, 9, 10))
    g = t.lado(front, 11)                               # shallow vertical ribs of the blank side
    for v in (1.0, 3.1):
        g.box(cream, v, v+.35, deck, roof, 0, .16, g.part, True)
    remate(t, [t.m(*p) for p in front], roof-.9, cream, .9)
    t.prisma(cream, t.rect(12, 21, 7, 13), roof-.9, roof+1.6, ROOF)
    t.cuerpo(cream, link, deck, 77.4, (3, 7))
    t.plano(ROOF, [t.m(*p) for p in link], 77.4)
    t.pretil(cream, [t.m(*p) for p in link], 77.4, .6)
    # Rear volume.
    top = 77.4
    g = t.lado(rear_, 4)
    high = [y for y in levels if y < top-1.5]
    frente(g, high, top, paso(P[29], P[30]), paso(P[31], P[0]), t.mid)
    esquinas(rear_, (3, 5), high[-1], top)
    t.cuerpo(cream, rear_, deck, top, (3, 4, 5))
    e = t.lado(rear_, 2)
    for v in (1.2, 3.2):
        e.box(cream, v, v+.35, deck, top, 0, .16, e.part, True)
    for y in [y for y in levels[:-1] if y < top-2.6]:
        e.quad(NIGHT, 6.0, 6.8, y+1.1, y+1.9, .04, e.mid)
        e.box(('Concrete', 'bdb39a'), 5.9, 6.9, y+.95, y+1.1, 0, .35, e.near, True)
    t.plano(ROOF, [t.m(*p) for p in rear_], top)
    t.pretil(cream, [t.m(*p) for p in rear_], top, .6)


van_gogh()
vitro_loft()
miro()
del_rey()
velure()
solaris()
san_marino()
del_caribe()

scene.build('Eight residential towers of western El Cangrejo with podium, shaft and crown', limit=95000, far_limit=7000)
