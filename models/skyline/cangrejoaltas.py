# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · five more residential towers composed one by one.

Mapped: positions, footprints, storey tags and the outline of all five shafts from
OpenStreetMap (Sky Swiss w1349030405, Aurora w1349098185 to w1349098188, Mirador
w1348568220); ground level from the shared terrain. Measured on open street photos
with solved camera poses, using mapped corners and the neighbouring towers as rulers:
roof and podium heights, slab spacing, window columns, balconies and blank walls
(about 1 m along a face, 1 to 6 m in height, see the notes).
The height of Aurora comes from six captures and a storey count, with the camera pitch
taken from building verticals.
Hold: two photos show the curved front of Mirador about 26 m wide, the map 30 m. The
map is used.
Estimated: recess depths, stain positions, planting, the sloped forecourt of Marquis,
podium walls hidden by trees and lower buildings. Faces without a photo stay plain.
No names, signs or marks are modelled.
"""
import json
from math import cos, dist, pi, radians, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Polygon
from shapely.geometry.polygon import orient

from street_fronts import Front, shade
from street_kit import Scene, polygons

scene = Scene(__file__, 657)
PARTS = json.loads((Path(__file__).resolve().parents[1]/'parts.json').read_bytes())['sites']

WHITE, CREAM, BEIGE = ('Concrete', 'efeee8'), ('Concrete', 'e6e1cf'), ('Concrete', 'd3ccb0')
OLIVE, TAUPE, PLASTER = ('Concrete', 'a09c88'), ('Concrete', 'b9ab98'), ('Concrete', 'aca59d')
SLATE, MAUVE, ORANGE = ('Concrete', '6d727b'), ('Concrete', '8d8593'), ('Concrete', 'c9713f')
BRICK, SHADOW, ROOF = ('Concrete', 'a8695a'), ('Concrete', '6a6661'), ('Concrete', 'a5a29a')
SAND, CAP = ('Concrete', 'd6c7b9'), ('Concrete', 'c4bfac')
GLASS, NIGHT, MIST = ('Glass', '45525a'), ('Glass', '2c353b'), ('Glass', '69777e')
TEAL, BLUE, PALE = ('Glass', '4f8f95'), ('Glass', '5c9dc0'), ('Glass', '9fb3ad')
SOFFIT = ('Concrete', 'a89f95')
FRAME, RAIL, STEEL = ('Metal', 'e4e6e2'), ('Metal', '55595a'), ('Metal', '9aa0a1')


def area(ring):
    return sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(ring, ring[1:]+ring[:1]))


class Torre:
    """Levels, mapped outline and the three distance parts of one tower."""
    def __init__(self, ref, name, ring=None, origin=None):
        foot = scene.data[ref]['points'][:-1]
        self.ref, self.name = ref, name
        self.ring = ring or [tuple(p) for p in max(PARTS[ref], key=lambda r: r[1])[4][0][0]]
        if area(self.ring) > 0:
            self.ring.reverse()
        self.foot = list(orient(Polygon(foot), -1).exterior.coords)[:-1]
        self.far = scene.part('Torres', f'{name} · {ref}')
        self.mid = scene.part('Ritmo de fachadas', f'Mid {name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near {name} · {ref}')
        self.floor = scene.walk_y(*(origin or self.ring[0]))
        self.base = min(scene.walk_y(*p) for p in self.foot)-.5-self.floor
        scene.counts['torres'] += 1

    def lado(self, i, j=None):
        """Front between two outline corners, first corner at the left."""
        return Lado(self, self.ring[i], self.ring[(i+1) % len(self.ring) if j is None else j])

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

    def telon(self, pts, y0, y1, colors, part=None):
        """Wall behind balconies: one colour per stretch, left to right."""
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            self.muro(colors[i % len(colors)], p, q, y0, y1, part)

    def montantes(self, pts, y0, y1, step=1.1, out=.05, color=FRAME, wide=.06):
        """Full-height glazing bars in front of a wall line. Slabs hide the joints."""
        for p, q in zip(pts, pts[1:]):
            f = Lado(self, p, q)
            n = max(1, round(f.width/step))
            for i in range(n):
                u = (i+.5)*f.width/n
                f.quad(color, u-wide/2, u+wide/2, y0, y1, out, self.near)

    def puertas(self, pts, ys, wide=2.1, gap=3.4, high=2.35, glass=NIGHT, start=.6):
        """Sliding doors per storey on the wall behind the balconies."""
        for p, q in zip(pts, pts[1:]):
            f = Lado(self, p, q)
            n = max(1, round(f.width/gap))
            w = min(wide, f.width/n*.72)
            for i in range(n):
                u = (i+.5)*f.width/n-w/2
                for y in ys:
                    f.quad((glass[0], shade(glass[1], scene.rng.choice((.9, 1.2, 1.7)))), u, u+w, y+.05, y+high, .05, self.near)
                    f.quad(FRAME, u-.05, u+w+.05, y+high, y+high+.07, .1, self.near)
                for k in (0, .5, 1):
                    f.quad(FRAME, u+w*k-.035, u+w*k+.035, ys[0], ys[-1]+high, .09, self.near)

    def columna(self, color, p, y0, y1, r=.35, sides=8, part=None):
        (part or self.mid).post(color, p, p, self.floor+y0, self.floor+y1, r, r, sides, False)

    def podio(self, color, ring, y1, levels, cap=None):
        """Plain podium: walls, shadow joints per level, terrace and parapet."""
        self.plano(ROOF, ring, y1)
        for p, q in zip(ring, ring[1:]+ring[:1]):
            f = Lado(self, p, q)
            f.quad(color, 0, f.width, self.base, y1)
            if f.width > 3:
                for i in range(1, levels):
                    y = y1*i/levels
                    f.quad((color[0], shade(color[1], .78)), 0, f.width, y-.05, y+.05, .02, self.near)
        self.pretil(cap or color, ring, y1, 1.0)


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

    def tapa(self, wall, bays, y0, y1):
        for a, b in [b[:2] for b in bays]:
            self.quad(wall, a, b, y0, y1)


def arco(c, r, a0, a1, n):
    """Points on a circle, degrees from east towards south."""
    return [(c[0]+r*cos(radians(a0+(a1-a0)*i/n)), c[1]+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def suave(pts, n):
    """Smooth curve through the points, cut in n equal lengths."""
    fine, ext = [], [pts[0], *pts, pts[-1]]
    for a, b, c, d in zip(ext, ext[1:], ext[2:], ext[3:]):
        for k in range(8):
            t = k/8
            fine.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p, q, r, s in zip(a, b, c, d)))
    fine.append(pts[-1])
    return [tramo(fine, i/n, 1)[0] for i in range(n)]+[pts[-1]]


def tramo(pts, a, b):
    """Part of a polyline between two length fractions."""
    sizes = [dist(p, q) for p, q in zip(pts, pts[1:])]
    total, run, out = sum(sizes), 0, []
    for p, q, s in zip(pts, pts[1:], sizes):
        lo, hi = run/total, (run+s)/total
        for t in ([a] if lo <= a < hi else [])+([hi] if a < hi < b else [])+([b] if lo < b <= hi+1e-9 else []):
            k = (t-lo)/(hi-lo)
            out.append((p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k))
        run += s
    return out


def junto(pts, line):
    """For every point of pts, the point at the same length fraction of line."""
    sizes = [0]
    for p, q in zip(pts, pts[1:]):
        sizes.append(sizes[-1]+dist(p, q))
    out = []
    for s in sizes:
        t = min(s/sizes[-1], 1-1e-9)
        out.append(tramo(line, t, 1)[0])
    return out


def mover(p, q, s):
    """Point s metres from p towards q."""
    k = s/dist(p, q)
    return p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k


def caras(t, ring, ys, top, wall, specs, default=()):
    """Walls of one shaft. specs[i] = (wall colour, top, bays), bays as (kind, u0, u1, options)."""
    for i, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
        color, high, bays = specs.get(i, (wall, top, default if dist(p, q) > 6 else ()))
        f = Lado(t, p, q)
        open_ = [b for b in bays if b[0] in 'vhn']
        f.fachada(ys[0], high, color, [b[1:3] for b in open_])
        for kind, a, b, *o in bays:
            o = dict(o[0]) if o else {}
            cut = o.pop('desde', 0), o.pop('hasta', len(ys))
            use = [y for y in ys[slice(*cut)] if y <= high+.01]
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
            elif kind == 'q':
                f.box(o.get('color', WHITE), a, b, ys[0], o.get('top', high), 0, o.get('out', .3), t.far, True)
            if kind in 'vhn':
                if high-use[-1] > .01 and cut[1] == len(ys):
                    f.quad(color, a, b, use[-1], high)


def marco(ref, i, j):
    """Local frame on a mapped edge: u metres from corner i to corner j, d metres into the lot."""
    p, q = scene.data[ref]['points'][i], scene.data[ref]['points'][j]
    e = (q[0]-p[0])/dist(p, q), (q[1]-p[1])/dist(p, q)
    return lambda u, d: (p[0]+e[0]*u+e[1]*d, p[1]+e[1]*u-e[0]*d)


def parte(ref):
    """Mapped outline of a tower part, in the order of the map."""
    return [tuple(p) for p in scene.data[ref]['points'][:-1]]


def EX(m):
    """Unit vector along the u axis of a local frame."""
    p, q = m(0, 0), m(1, 0)
    return q[0]-p[0], q[1]-p[1]


def basamento(t, color, ring, y1, h=1.0, joints=0, top=ROOF):
    """Podium walls and terrace with its parapet. Joints only where a photo shows them."""
    for p, q in zip(ring, ring[1:]+ring[:1]):
        t.muro(color, p, q, t.base, y1)
        f = Lado(t, p, q)
        for i in range(1, joints):
            f.quad((color[0], shade(color[1], .8)), 0, f.width, y1*i/joints-.05, y1*i/joints+.05, .03, t.near)
    t.plano(top, ring, y1)
    if h:
        t.pretil(color, ring, y1, h)


def azotea(t, ring, y, color, h=1.0, skip=()):
    """Roof slab and a parapet on every edge."""
    t.plano(ROOF, ring, y)
    for i, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
        if i not in skip:
            f = Lado(t, p, q)
            f.box(color, 0, f.width, y, y+h, -.3, 0, t.far, True)


def repisas(f, color, u0, u1, ys, out=.3, thick=.16, part=None, d=0):
    for y in ys:
        f.box(color, u0, u1, y-thick, y, d, d+out, part or f.near)


def manchas(f, rng, u0, u1, y0, y1, n, color, wide=(.05, .22), part=None):
    """Rain streaks that start at y1 and run down towards y0."""
    for k in range(n):
        u, w = u0+(u1-u0)*(k+rng.random()*.7)/n, rng.uniform(*wide)
        f.quad((color[0], shade(color[1], rng.uniform(.84, .95))), u, min(u+w, u1), y1-(y1-y0)*rng.random()**1.6, y1, .035, part or f.mid)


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


def podio_marquis(t, m, cream, amber, wall, grey):
    """Podium of Marquis. Entrance solved from two panoramas: u from the north lot corner, d into the lot."""
    deck, W = 12.5, dist(scene.data[t.ref]['points'][2], scene.data[t.ref]['points'][1])
    crest = deck+1
    k = min(range(len(t.foot)), key=lambda i: dist(t.foot[i], m(0, 0)))
    rest = t.foot[k:]+t.foot[:k]
    assert dist(rest[1], m(W, 0)) < .1, rest
    bend = [(18.4+4.3*sin(radians(a)), 2.5-2.5*cos(radians(a))) for a in range(0, 91, 10)]
    curve = [m(*q) for q in bend]
    ring = [m(0, 3.5), m(4.5, 3.5), m(4.5, .45), m(9.2, .45), m(9.2, 0), *curve, m(22.7, 7), m(37.2, 7), m(37.2, 0), m(W, 0), *rest[2:]]
    rng = Random(3836)
    dull = ('Concrete', shade(cream[1], .78))
    t.plano(ROOF, ring, deck)
    for p, q in zip([m(W, 0), *rest[2:], m(0, 3.5)], [*rest[2:], m(0, 3.5), m(4.5, 3.5)]):
        f = Lado(t, p, q)
        f.quad(cream, 0, f.width, t.base, crest)
        f.box(cream, 0, f.width, deck, crest, -.25, -.02, t.mid, True)
    f = Lado(t, m(W, 0), rest[2])                   # only the first metres are photographed
    manchas(f, rng, 0, 6, 5, 12.6, 16, cream)
    g = Lado(t, m(0, 0), m(W, 0))                   # depths into the lot are negative here
    g.quad(cream, 9.2, 18.4, 5.1, crest)
    g.quad(cream, 4.5, 9.2, 11.55, crest)
    g.box(cream, 4.5, 18.4, deck, crest, -.25, -.02, t.mid, True)
    foot = lambda u: 5.1 if u < 19.1 else 9.5-.5*(u-19.1)/2.9
    for (u0, d0), (u1, d1) in zip(bend, bend[1:]):
        p, q, y0, y1 = m(u0, d0), m(u1, d1), foot(u0), foot(u1 if u0 >= 19.1 else min(u1, 19.09))
        F = t.floor
        t.far.face(cream, (*p, F+y0), (*q, F+y1), (*q, F+crest), (*p, F+crest))
        f = Lado(t, p, q)
        f.box(cream, 0, f.width, deck, crest, -.25, -.02, t.mid, True)
        if d0 < 1.2:
            manchas(f, rng, 0, f.width, 9.6, crest-.1, 3, cream, (.04, .12))
    g.box(cream, 19.0, 19.16, 5.1, 9.5, -1.1, -.02, t.mid, True)
    manchas(g, rng, 12, 18.3, 9, crest-.1, 16, cream, (.04, .16))
    t.muro(cream, m(22.7, 2.5), m(22.7, 7), 12.4, crest)
    t.muro(cream, m(22.7, 7), m(37.2, 7), 12.4, crest)
    t.muro(cream, m(37.2, 7), m(37.2, 0), 12.4, crest)

    # Curtain wall over the entrance, one plane 1.5 m back.
    t.plano(ROOF, [m(19.1, 1.5), m(37.2, 1.5), m(37.2, 7), m(19.1, 7)], 12.4)
    PANES = ('3a5a64', '47717c', '558490', '4a6f80')
    posts = (18.5, 20.5, 22.3, 24.0, 25.85, 27.75, 29.5)
    for (y0, y1), tint in (((5.4, 8.0), .8), ((8.3, 11.6), 1.0)):
        for a, b in zip(posts, posts[1:]):
            g.quad(('Glass', shade(rng.choice(PANES), tint*rng.uniform(.9, 1.1))), a, b, y0, y1, -1.5)
    for a, b in zip((29.5, 31.4, 33.4, 35.3), (31.4, 33.4, 35.3, 37.2)):
        g.quad(('Glass', shade(rng.choice(PANES), rng.uniform(.9, 1.1))), a, b, 10.3, 11.6, -1.5)
    for y0, y1 in ((5.0, 5.4), (8.0, 8.3)):
        g.box(WHITE, 18.5, 29.5, y0, y1, -1.6, -1.36, t.far, True)
    g.box(WHITE, 22.25, 22.5, 5.4, 10.0, -1.5, -1.3, t.mid, True)
    g.box(WHITE, 29.5, 37.9, 10.15, 10.34, -1.6, -1.3, t.mid, True)
    for u in posts:
        g.box(FRAME, u-.05, u+.05, 5.4, 11.6, -1.5, -1.4, t.mid)
    for u in (31.4, 33.4, 35.3):
        g.box(FRAME, u-.05, u+.05, 10.3, 11.6, -1.5, -1.4, t.mid)
    for y in (6.25, 7.0, 8.9, 9.9):
        g.box(('Metal', 'dfe3e2'), 18.5, 29.5, y, y+.06, -1.5, -1.43, t.near, True)
    for a, b in zip(posts, posts[1:]):              # opening lights with their own frame
        if rng.random() < .6:
            for y in (8.95, 9.84):
                g.quad(FRAME, a+.12, b-.12, y, y+.05, -1.42, t.near)
            for u in (a+.12, b-.17):
                g.quad(FRAME, u, u+.05, 8.95, 9.89, -1.42, t.near)
    g.box(('Concrete', 'b3b1aa'), 19.6, 37.2, 11.6, 12.4, -1.8, -1.22, t.far, True)
    manchas(Lado(t, m(0, 1.2), m(W, 1.2)), rng, 22.5, 37, 11.62, 12.38, 30, ('Concrete', 'b3b1aa'), (.04, .2))
    g.quad(('Glass', '8fb9c4'), 21.8, 37.2, 12.45, 13.2, -1.3, t.mid)
    g.box(STEEL, 21.8, 37.2, 13.2, 13.26, -1.33, -1.25, t.near, True)
    for i in range(17):
        g.box(STEEL, 21.8+i*.95, 21.85+i*.95, 12.4, 13.2, -1.32, -1.24, t.near)

    # Louvre screen of the plant room, with the blank cream panel in front of it.
    g.quad(('Concrete', '7d8280'), 29.5, 37.9, 5.0, 10.2, -1.5)
    for i in range(27):
        y = 5.03+i*.19
        g.box(WHITE, 29.5, 37.9, y, y+.1, -1.48, -1.34, t.near, True)
    for u in (29.5, 31.2, 32.9, 34.6, 36.3, 37.8):
        g.box(WHITE, u, u+.09, 5.0, 10.2, -1.45, -1.3, t.mid, True)
    g.box(cream, 29.5, 36.5, 5.55, 7.45, -1.3, -1.1, t.far, True)
    for y in (5.55, 7.39):
        g.quad(dull, 29.5, 36.5, y, y+.06, -1.08, t.near)

    # Corner block with stepped crest and a notch over the garage mouth.
    c = Lado(t, m(37.2, 0), m(W, 0))
    for u0, u1, y0, y1 in ((0, .7, 5.0, 13.95), (.7, .95, 5.15, 13.95), (.95, 2.3, 5.15, 13.35), (2.3, c.width, 4.4, 13.35)):
        c.quad(cream, u0, u1, y0, y1)
    c.box(cream, 0, .95, 12.7, 13.95, -.5, -.02, t.mid, True)
    c.box(cream, .95, c.width, 12.7, 13.35, -.5, -.02, t.mid, True)
    t.muro(cream, m(37.2, 1.7), m(37.2, 0), 5.0, 13.9)
    c.quad(dull, 0, c.width, 7.98, 8.03, .02, t.near)
    manchas(c, rng, .05, c.width-.05, 8.2, 13.2, 16, cream, (.05, .18))
    manchas(c, rng, .05, c.width-.05, 5.3, 7.9, 9, cream, (.05, .14))

    # Solid part: pale end fin, two louvred parking levels set back behind it, amber bands.
    pale = ('Concrete', 'c9cccb')
    t.prisma(pale, [m(4.5, -.1), m(4.5, 1.6), m(4.66, 1.6), m(4.66, -.1)], t.base, 13.2, pale)
    t.muro(pale, m(4.5, 3.5), m(4.5, 1.6), t.base, crest)
    for y0, y1, n in ((5.5, 7.85, 11), (8.15, 11.55, 16)):
        g.quad(('Concrete', '6f726f'), 4.66, 9.2, y0, y1, -.45)
        for i in range(n):
            y = y0+(y1-y0)*i/n
            g.box(WHITE, 4.7, 9.2, y+.04, y+.15, -.38, -.24, t.near, True)
            g.quad(WHITE, 4.7, 9.2, y+.04, y+.15, -.4, t.mid)
        for u in (4.68, 9.12):
            g.box(WHITE, u, u+.08, y0, y1, -.42, -.2, t.mid, True)
    for y in (8.15, 11.55):
        t.plano(('Concrete', 'b9b7a8'), [m(4.66, 0), m(9.2, 0), m(9.2, .45), m(4.66, .45)], y-.02, False)
    t.muro(cream, m(9.2, .45), m(9.2, 0), 5.1, 11.55)
    for y0, y1, u in ((5.1, 5.45, 13.6), (7.8, 8.15, 13.5), (11.55, 11.9, 15.65)):
        g.box(amber, 4.5, u, y0, y1, -.44 if y0 > 6 else -.3, .14, t.far, True)
        if y0 < 11:
            g.quad(dull, u, 18.4, y0+.12, y0+.17, .02, t.near)
            g.quad(dull, u, 18.4, y0+.3, y0+.33, .02, t.near)
    g.quad(('Concrete', '5f5b4c'), 15.56, 15.68, 9.4, 11.5, .025, t.near)
    manchas(g, rng, 4.7, 15.5, 11.95, crest-.05, 40, cream, (.05, .25))

    # Ground floor, set back under the soffit: raised walkway with a yellow kerb, then the shop fronts.
    t.plano(SOFFIT, [m(4.5, 0), *[m(u, d) for u, d in bend if d < 1.4], m(22.3, 1.5), m(37.2, 1.5), m(37.2, 0), m(W, 0), m(W, 9), m(4.5, 9)], 4.95, False)
    t.prisma(('Concrete', '8f8e88'), [m(4.66, 1.7), m(4.66, 9), m(22.2, 9), m(22.2, 1.7)], t.base, 2.2, ('Concrete', 'a3a29b'))
    h0, h1 = t.floor+.36, t.floor+1.92                # forecourt that climbs from the lot line to the kerb
    apron = [(*m(4.7, -1), h0), (*m(22.2, -1), h0), (*m(22.2, 1.72), h1), (*m(4.7, 1.72), h1)]
    t.far.face(('Concrete', '83827c'), *(apron if area([a[:2] for a in apron]) < 0 else apron[::-1]))
    low = t.floor+t.base
    for a, b in ((0, 3), (2, 1)):
        q = [(*apron[a][:2], low), (*apron[b][:2], low), apron[b], apron[a]]
        t.far.face(('Concrete', '83827c'), *q)
        t.far.face(('Concrete', '83827c'), *q[::-1])
    g.box(('Concrete', 'd0a93a'), 4.7, 20.8, 1.9, 2.24, -1.72, -1.5, t.mid, True)
    s = Lado(t, m(4.5, 2.5), m(22.3, 2.5))
    v = lambda u: u-4.5
    s.quad(wall, 0, 17.8, t.base, 4.95)
    t.muro(wall, m(4.66, 2.5), m(4.66, 1.5), t.base, 4.95)
    for a, b, n, door, hood in ((7.1, 9.4, 3, 2, None), (10.05, 13.8, 5, 0, '2f3130'), (18.15, 21.6, 4, 1, '34323c')):
        y1 = 4.65 if hood is None else 3.95
        s.quad(('Glass', '2c363a'), v(a), v(b), 2.3, y1, .03, t.far)
        if hood:                                    # plain fascia above the glass
            s.box(('Concrete', hood), v(a), v(b), y1, 4.62, .02, .12, t.mid, True)
        for i in range(n+1):
            u = v(a)+(b-a-.07)*i/n
            s.box(('Metal', 'b9bdbd'), u, u+.07, 2.3, y1, .03, .1, t.mid, True)
        for y in (2.3, 2.52, y1-.06):
            s.quad(('Metal', 'b9bdbd'), v(a), v(b), y, y+.06, .08, t.near)
        u = v(a)+(b-a)*door/n                       # glazed door with its bar handle
        s.quad(('Metal', 'cfd2d1'), u+.07, u+(b-a)/n, 3.9 if y1 > 4 else 3.82, 3.97 if y1 > 4 else 3.89, .1, t.near)
        s.box(STEEL, u+.16, u+.2, 2.9, 3.45, .1, .17, t.near, True)
        for i in range(n):                          # lighter panes so the glass is not one flat tone
            if i != door and rng.random() < .6:
                s.quad(('Glass', rng.choice(('3c4a4f', '46565c', '56656a'))), v(a)+(b-a)*i/n+.12, v(a)+(b-a)*(i+1)/n-.1, 2.62, y1-.12, .045, t.near)
    for u in (6.75, 9.45, 13.85, 17.75, 21.65):     # piers between the shops
        s.box(wall, v(u), v(u+.5), t.base, 4.95, 0, .25, t.far, True)
    s.box(('Concrete', 'b0573f'), v(14.4), v(17.7), 4.05, 4.6, .02, .14, t.mid, True)
    s.box(('Concrete', '8a6845'), v(14.5), v(15.25), 2.25, 3.98, .0, .07, t.mid, True)
    s.quad(NIGHT, v(15.3), v(16.15), 2.25, 3.98, .03, t.mid)
    for u in (14.44, 15.25, 16.15):
        s.box(WHITE, v(u), v(u+.06), 2.25, 4.02, .0, .1, t.near, True)
    s.box(STEEL, v(15.1), v(15.15), 2.95, 3.25, .07, .13, t.near, True)
    low = Lado(t, m(-1, 1.5), m(4.5, 1.5))          # low white wall that closes the forecourt
    low.box(wall, 0, 5.5, t.base, 2.6, -.15, 0, t.mid, True)
    low.box(WHITE, -.02, 5.5, 2.6, 2.66, -.17, .02, t.near, True)
    dark = Lado(t, m(16, 9), m(W, 9))
    dark.quad(('Concrete', '3b3b39'), 0, W-16, t.base, 4.95)
    t.muro(('Concrete', '77776f'), m(22.3, 2.4), m(22.3, 9), t.base, 4.95)
    # Covered passage with daylight at its far end, between the shops and the columns.
    dark.quad(('Concrete', 'c3ccc4'), 7.3, 11.3, 2.7, 3.5, .05, t.mid)
    for u in (7.3, 8.6, 9.95, 11.2):
        dark.box(('Concrete', '55554f'), u, u+.14, 2.3, 4.1, .05, .2, t.near, True)
    dark.box(('Concrete', '6a6963'), 6.3, 13, 4.3, 4.95, .3, .8, t.mid, True)
    butter = ('Concrete', 'cfae4e')
    for u, a in ((28.65, 1.05), (30.8, .4), (33.7, .4), (35.55, .5)):
        t.far.bar(wall, m(u, 3), EX(m), a, .5, t.floor+t.base, t.floor+4.95)
        t.mid.bar(butter, m(u, 3), EX(m), a+.03, .53, t.floor+t.base, t.floor+2.1)
    # Garage mouth on the right, ramps with yellow kerbs.
    t.muro(('Concrete', '8b8a84'), m(35.8, 3.2), m(35.8, 9), t.base, 4.95)
    t.muro(wall, m(39.5, 9), m(39.5, .4), t.base, 4.95)
    dark.quad(NIGHT, 20, 23.4, t.base, 3.6, .06, t.mid)
    def rampa(u0, u1, d0, d1, y0, y1, kerbs=True):
        F = t.floor
        q = [(*m(u0, d0), F+y0), (*m(u1, d0), F+y0), (*m(u1, d1), F+y1), (*m(u0, d1), F+y1)]
        t.mid.face(('Concrete', '9b9a94'), *(q if area([a[:2] for a in q]) < 0 else q[::-1]))
        for u in (u0, u1) if kerbs else ():
            for j in range(4):
                a, b = d0+(d1-d0)*j/4, d0+(d1-d0)*(j+1)/4
                h = y0+(y1-y0)*(j+.5)/4
                e = EX(m)
                t.near.bar(('Concrete', 'd0a93a'), m(u, (a+b)/2), (-e[1], e[0]), b-a, .18, F+h-.35, F+h+.16)
    rampa(36.1, 39.3, .1, 9, .5, .3, False)
    rampa(23.5, 27.2, .1, 7, .5, 2.3)
    w = Lado(t, m(0, 1.6), m(W, 1.6))
    w.box(wall, 27.5, 29.3, t.base, 3.2, -.2, 0, t.mid, True)
    # Plant enclosure, meter banks and planters between the two ramps.
    x = Lado(t, m(0, .55), m(W, .55))
    x.box(wall, 32.15, 35.5, t.base, 3.68, -1.6, 0, t.far, True)
    x.quad(('Metal', '6e7472'), 35.52, 35.95, 1.6, 3.5, -.05, t.mid)
    for i in range(5):
        x.box(STEEL, 35.52, 35.95, 1.7+i*.38, 1.76+i*.38, -.05, .04, t.near, True)
    for i in range(4):                              # ventilation slots and capping of the enclosure
        x.quad(('Concrete', 'b9b9b4'), 32.4+i*.78, 32.95+i*.78, 3.1, 3.35, .02, t.near)
    x.box(('Concrete', 'd5d4ce'), 32.1, 35.55, 3.68, 3.78, -1.65, .06, t.near, True)
    green = ('Metal', '3c4f43')
    x.box(green, 27.5, 30.0, 1.0, 3.0, -.9, 0, t.mid, True)
    x.box(('Concrete', 'a9a69d'), 27.4, 30.1, t.base, 1.0, -1.0, .05, t.mid, True)
    x.quad(('Metal', '2c3a32'), 28.73, 28.77, 1.1, 2.95, .02, t.near)
    for u in (28.55, 28.9):
        x.box(STEEL, u, u+.05, 1.9, 2.15, 0, .05, t.near, True)
    y = Lado(t, m(39.5, .4), m(W, .4))
    y.quad(wall, 0, y.width, t.base, 4.95)
    side = Lado(t, m(39.5, 2.6), m(39.5, .4))       # meters on the tunnel side of the end wall
    side.box(('Metal', '8d9290'), .3, 1.9, 1.7, 3.5, 0, .14, t.mid, True)
    for i in range(4):
        for j in range(2):
            side.box(('Glass', 'b9c4c4'), .42+i*.37, .68+i*.37, 1.95+j*.8, 2.3+j*.8, .14, .2, t.near, True)
    for u0, u1 in ((30.1, 31.9), (32.1, 33.9)):
        x.box(('Concrete', 'b4b0a6'), u0, u1, t.base, .85, .05, .5, t.mid, True)
        for i in range(5):
            mata(t.near, m(u0+.2+i*.35, .27), t.floor+.8, .26, .6, ('5f7a3c', '9c3f34', '4f6d3a', '8f9440')[(i+int(u0)) % 4], rng)
    palma(t.near, m(27.0, 1.2), t.floor+.5, 4.6, rng, crown=1.3)


def marquis():
    t = Torre('w383829625', 'P.H. Marquis Tower')
    R, base, roof, out = t.ring, 12.2, 92.6, .9
    # Photos show the two north wings .9 m beyond the mapped end, with a wider recess between them.
    o, L = R[4], dist(R[4], R[9])
    e = ((R[9][0]-o[0])/L, (R[9][1]-o[1])/L)
    for i, u, d in ((9, L, out), (8, 9.65, out), (7, 9.65, -3.55), (6, 6.85, -3.55), (5, 6.85, out), (4, 0, out)):
        R[i] = (o[0]+e[0]*u-e[1]*d, o[1]+e[1]*u+e[0]*d)
    ys = [base+(roof-base)/29*k for k in range(30)]
    wall, grey, slate = ('Concrete', 'e4e4e1'), ('Concrete', 'd2d4d5'), ('Concrete', 'adb1b6')
    amber, butter, cream = ('Concrete', 'dca650'), ('Concrete', 'd9d1a9'), ('Concrete', 'e3dcb9')
    ochre = ('Concrete', 'be8a4a')
    tall = dict(sill=.35, head=.4, cols=2, glass=TEAL, r=.35)

    # Long sides: mirror images of each other, the amber column always one window in from the north end.
    # u = 0 is the mapped corner.
    def largo(i, flip):
        f = t.lado(i)
        w = f.width
        west = f.xz(w/2, 1)[0] < f.xz(w/2, 0)[0]
        m = (lambda a, b: (w-out-b, w-out-a)) if flip else (lambda a, b: (a+out, b+out))
        bays = [(*m(-.75, -.03 if west else .04), 'z'), (*m(.55, 1.55), 'a'), (*m(4.6, 5.95), 'b'), (*m(7.7, 15.4), 'c'), (*m(15.4, 17.0), 'd'), (*m(20.1, 21.5), 'e')]
        f.fachada(base, roof, wall, [b[:2] for b in bays])
        for a, b, k in bays:
            if k == 'c':
                continue
            if k == 'z':                            # the bay beside the amber column has ochre walls
                f.vanos(a, b, ys[:-1]+[roof-.35], ochre, **dict(tall, cols=1, sill=.9, head=.5))
            else:
                f.vanos(a, b, ys[:-1]+[roof-.35], butter if k == 'd' else wall, **dict(tall, cols=1 if k in 'zae' else 2))
            f.quad(wall, a, b, roof-.35, roof)
            deep = dict(z=.34, a=.14, b=.22, d=.5, e=.38)[k]
            repisas(f, WHITE, a-.05, b+.05, ys[1:-1], deep, .18, t.mid)
            if k in 'abe':
                for y in ys[1:-1]:                  # railing for the air conditioner on the ledge
                    for h in (.25, .5):
                        f.quad(STEEL, a, b, y+h, y+h+.05, deep-.04, t.near)
        # Two balconies per storey between slate piers.
        a, b = m(7.7, 15.4)
        f.quad(('Concrete', 'aaaeae'), a, b, base, roof, -1.7)
        f.jambas(slate, a, b, base, roof, 1.7)
        half = (a+b)/2
        for u0, u1 in ((a, half), (half, b)):
            f.quad(NIGHT, u0+.3, u1-.4, base, roof, -1.64, t.mid)
            for y in ys[1:-1]:                      # lintel over the sliding doors, curtains differ
                f.quad(('Concrete', 'bfc2c1'), u0+.3, u1-.4, y-.6, y-.3, -1.56, t.near)
                if scene.rng.random() < .35:
                    f.quad(('Glass', '7d8a8c'), u0+.36, (u0+u1)/2-.15, y, y+2.15, -1.6, t.near)
            for u in (u0+.3, (u0+u1)/2-.1, u1-.45):
                f.quad(FRAME, u, u+.05, base, roof, -1.58, t.near)
        f.box(WHITE, half-.1, half+.1, base, roof-2.8, -1.7, .8, t.mid, True)
        for y in ys[1:-1]:
            f.box(WHITE, a, b, y-.3, y+.55, .88, 1.0, t.far, True)
            f.box(WHITE, a, b, y-.3, y, -1.7, .88, t.mid)
            for u in (a, b-.12):
                f.box(WHITE, u, u+.12, y, y+.55, 0, .88, t.near, True)
            for h in (.72, .92):
                f.quad(FRAME, a, b, y+h, y+h+.05, .95, t.near)
            for k in range(7):
                u = a+(b-a-.06)*k/6
                f.quad(FRAME, u, u+.06, y+.55, y+.92, .94, t.near)
        for u0, u1 in (m(5.95, 7.7), m(17.0, 19.7)):
            f.box(slate, u0, u1, base, roof+.9, 0, .55, t.far, True)
        u0, u1 = m(-.02, .5) if west else m(.05, .42)
        f.box(amber, u0, u1, base, roof+.9, -.1, .3, t.far, True)
        for (u0, u1), deep in ((m(-.9, -.76), .15), (m(21.72, 21.86), .4)):  # the blank end walls stand out past the ledges
            f.box(grey, u0, min(u1, w), base, roof+.9, 0, deep, t.far, True)
        for u0, u1 in (m(.5, 5.95), m(7.7, 17.0)):  # crown beams between the piers
            f.box(amber, u0, u1, roof-.1, roof+.9, .1, .5, t.far, True)
        f.puntos(*m(2.9, 3.5), ys[1:-1], 1.2, 1.85)
        f.puntos(*m(19.75, 19.98), ys[1:-1], 1.1, 2.1)
    largo(9, False)
    largo(3, True)

    # South end: two blank wings and a butter recess with three windows per storey.
    caras(t, R, ys, roof, grey, {
        3: (grey, -1, ()), 9: (grey, -1, ()),
        10: (grey, roof, [('p', 6.05, 6.5, dict(lo=1.35, hi=1.85))]),
        0: (butter, roof, [('v', .1, 1.35, dict(sill=.8, head=.45, cols=2, glass=GLASS)), ('v', 2.1, 4.6, dict(sill=.8, head=.45, cols=3, glass=GLASS))]),
        2: (grey, roof, [('p', .6, 1.05, dict(lo=1.35, hi=1.85))]),
        11: (butter, roof, ()), 1: (butter, roof, ()),
        # North end: one window column on each side of the recess, a white pier beside the second.
        4: (grey, roof, [('v', 4.6, 6.1, dict(sill=.9, head=.45, cols=2, glass=GLASS, hasta=28))]),
        8: (grey, roof, [('v', .55, 2.3, dict(sill=.9, head=.45, cols=2, glass=GLASS, hasta=28))]),
        5: (wall, roof, ()), 6: (wall, roof, ()), 7: (wall, roof, ())})
    for i, a, b in ((4, 4.6, 6.1), (8, .55, 2.3)):
        f = t.lado(i)
        f.quad(grey, a, b, ys[27], roof)
        f.puntos(a+.45, b-.45, ys[27:-1], 1.1, 1.75)
        for y in ys[1:28:2]:
            f.box(WHITE, a+.1, a+.9, y+.1, y+.6, 0, .4, t.near, True)
    t.lado(8).box(WHITE, 3.45, 4.5, roof-9, roof+.9, 0, .35, t.far, True)
    t.lado(8).quad(('Concrete', 'dfe1e2'), 2.5, 4.5, base, roof-9, .05, t.mid)
    rng = Random(383)                               # rain streaks under the parapet of the blank walls
    for i, a, b, n, deep in ((4, .1, 4.4, 26, 10), (8, 4.7, 9.1, 34, 13)):
        f = t.lado(i)
        for k in range(n):
            u, w = a+(b-a)*(k+rng.random()*.7)/n, rng.uniform(.06, .3)
            f.quad(('Concrete', rng.choice(('bcbebf', 'c5c7c8', 'cacccd'))), u, min(u+w, b), roof-1-deep*rng.random()**2, roof-.05, .035, t.mid)
    for i in (10, 2, 4, 8):                         # pour joint at every slab of the blank walls
        f = t.lado(i)
        for y in ys[1:-1]:
            f.quad(('Concrete', 'bcbebf'), 0, f.width, y-.02, y+.02, .02, t.near)
    for i in (10, 2, 4, 8):                         # weathering below the joints of the blank walls
        f = t.lado(i)
        for k in range(1, 29):
            if rng.random() < .75:
                for a, b in {10: ((.1, 5.9),), 2: ((1.2, f.width-.1),), 4: ((.1, 4.4),), 8: ((4.7, f.width-.1),)}[i]:
                    manchas(f, rng, a, b, ys[k]-2.7, ys[k]-.03, 9, ('Concrete', rng.choice(('dddfdf', 'dadcdb', 'd9dcdd'))), (.05, .3), t.near)
    azotea(t, R, roof, grey, .9, (3, 9))
    for i in (3, 9):
        f = t.lado(i)
        f.box(wall, 0, f.width, roof, roof+.75, -.3, -.06, t.mid, True)
    m = marco('w383829625', 2, 1)
    a = t.lado(10)
    t.prisma(wall, [a.xz(4.5, -1.5), a.xz(4.5, -12), a.xz(12.2, -12), a.xz(12.2, -1.5)], roof, roof+3.9, ROOF)
    for u in (4.2,):
        Lado(t, a.xz(4.5, -1.5), a.xz(12.2, -1.5)).quad(grey, u, u+.25, roof, roof+3.9, .03, t.near)

    podio_marquis(t, m, cream, amber, wall, grey)
    return t


def cranc():
    t = Torre('w1349030401', 'P.H. Cranc Tower')
    R, roof = t.ring, 96.0
    low = 27.2
    ys = [27.05+3.2*k for k in range(22)]           # window heads measured at 29.6 + 3.2 k
    white, grey, panel = ('Concrete', 'ecebe6'), ('Concrete', 'c9c7c0'), ('Concrete', 'bfbeb6')
    infill, box, dark = ('Concrete', 'a9aaa6'), ('Concrete', 'b0b2b2'), ('Metal', '3b3f41')
    slit = dict(sill=1.5, head=.65, r=.2, glass=NIGHT, sills=False, frame=STEEL, bar=.05)
    caras(t, R, ys, roof, white, {
        # South-west face: two long window groups per storey, grey panels between the windows.
        10: (white, roof, [('v', a, b, dict(sill=1.3, head=.65, cols=1, r=.22, glass=infill, frame=dark, blinds=0)) for a, b in ((4.65, 13.1), (14.25, 20.85))]),
        # South-east face: pier, panels and boxed balconies; beyond the blade windows and balconies.
        11: (panel, roof, [('h', 4.9, 8.2, dict(depth=1.3, back=PLASTER, glass=NIGHT, h=.55, under=.3, front=white, out=1.0))]),
        0: (white, roof, ()),
        1: (white, roof, [('v', .35, 2.9, dict(sill=.25, head=.4, cols=2, r=.2, glass=PALE, trans=1.35)),
                          ('h', 3.0, 6.6, dict(depth=1.6, back=PLASTER, h=.75, under=.35, front=white, out=.35))]),
        # North-east face: one long slit that runs on past the step, a square window, then blank wall.
        2: (grey, roof, [('v', .4, 8.1, dict(slit, cols=7))]), 3: (grey, roof, [('v', .06, 1.0, dict(slit, cols=1))]),
        4: (grey, roof, [('v', .1, 4.9, dict(slit, cols=4)), ('p', 6.3, 7.3, dict(lo=1.5, hi=2.15))]),
        # North-west side: balconies with glass rails, a grey box with a window band, a recess and a glazed bay.
        5: (grey, roof, [('h', .7, 6.4, dict(depth=1.6, back=PLASTER, h=0, under=.28, front=('Concrete', 'd9d8d3'), glass=NIGHT, door=(.1, .8)))]),
        6: (grey, roof, ()), 7: (grey, roof, ()), 8: (grey, roof, ()),
        9: (white, roof, [('v', .5, 5.45, dict(sill=.14, head=.3, cols=4, r=.9, glass=GLASS, trans=1.0, frame=STEEL))])})
    so = t.lado(10)
    for a, b, high in ((4.75, 6.1, 0), (6.35, 7.9, 1), (8.5, 9.75, 0), (9.9, 11.1, 0), (11.35, 13.0, 1), (14.3, 15.8, 1), (16.4, 17.95, 1), (19.05, 20.8, 1)):
        for y in ys[:-1]:
            lo, hi = y+(1.34 if high else 1.95), y+2.53
            pane = scene.rng.choice(('2c353b', '33414a', '4d6068', '8fa6ab') if high else ('2c353b', '4b555a'))
            so.quad(('Glass', pane), a, b, lo, hi, -.17, t.mid)
            for u in (a, b-.06, *(((a+b)/2-.03,) if high else ())):
                so.quad(dark, u, u+.06, lo, hi, -.13, t.near)
            for h in (lo, hi-.05):
                so.quad(dark, a, b, h, h+.05, -.125, t.near)
    rng = Random(401)                               # weathered plaster between the corner and the windows
    for k in range(1, 21):
        if k % 2:
            so.quad(('Concrete', shade(white[1], .93)), 0, so.width, ys[k]-.02, ys[k]+.02, .02, t.near)
        if rng.random() < .6:
            u = rng.uniform(.8, 1.8)
            manchas(so, rng, u, u+rng.uniform(1.6, 2.6), ys[k]+.1, ys[k]+rng.uniform(2.2, 3.1), 12, ('Concrete', rng.choice(('ece6e0', 'ebeae4', 'e9e3dd'))), (.08, .3))
    for k in range(0, 21, 2):
        manchas(so, rng, 4.7, 20.8, ys[k]+.5, ys[k]+1.25, 9, white, (.04, .12), t.near)

    e, n = t.lado(11), t.lado(1)
    e.box(white, 0, 1.6, low, roof+1.5, 0, .3, t.far, True)
    repisas(e, white, 1.6, 4.9, ys[1:], .22, .2, t.mid)
    repisas(e, white, 8.2, 10.0, ys[1:], .22, .2, t.mid)
    for y in ys[1:-1]:                              # dark railing over the boxed balcony
        e.quad(RAIL, 4.95, 8.15, y+.85, y+.91, .94, t.near)
        for k in range(6):
            e.quad(RAIL, 5+k*.62, 5.05+k*.62, y+.55, y+.85, .93, t.near)
    for u in (2.9, 3.0):
        e.quad(('Concrete', shade(panel[1], .86)), u, u+.05, low, roof, .03, t.near)
    # White blade that crosses the roof.
    t.prisma(white, [e.xz(10, .55), e.xz(e.width, .55), e.xz(e.width, -9), e.xz(10, -9)], low, 110.0, ROOF)
    for k in range(10):
        e.quad(('Concrete', shade(white[1], .93)), 10, e.width, ys[2*k+1]-.03, ys[2*k+1]+.03, .58, t.near)
    n.box(white, 6.75, n.width, low, roof+1.7, 0, .4, t.far, True)
    n.box(white, 0, 6.75, roof-1.6, roof+1.5, 0, .4, t.far, True)
    repisas(n, white, .2, 2.95, ys[1:-1], .3, .2, t.mid)

    # North-west side.
    w, v, x = t.lado(9), t.lado(5), t.lado(6)
    w.box(white, 0, w.width, roof-2.9, roof+1.5, 0, .2, t.far, True)
    w.box(white, .2, .5, low, roof-2.9, 0, .22, t.mid, True)
    for y in ys[1:-1]:                              # slab edge in front of the glazed bay
        w.box(white, .5, 5.45, y-.3, y+.1, -.02, .12, t.mid, True)
        w.quad(('Concrete', '77797a'), 2.9, 5.3, y+1.55, y+2.6, -.82, t.near)
    v.box(white, 0, v.width, roof-1.75, roof+1.5, 0, .2, t.far, True)
    v.box(box, 6.45, v.width, low, roof-1.75, 0, .5, t.far, True)
    x.quad(box, 0, 2.6, low, roof, .03, t.far)
    for y in ys[1:]:
        v.box(('Concrete', 'dcdbd6'), 6.35, v.width+.15, y-.12, y+.05, .5, .68, t.mid, True)
        x.box(('Concrete', 'dcdbd6'), -.66, 2.65, y-.12, y+.05, 0, .2, t.mid, True)
        v.quad(NIGHT, 6.6, 9.85, y-.72, y-.14, .53, t.mid)
        x.quad(NIGHT, -.35, .75, y-.72, y-.14, .06, t.mid)
        for k in range(6):
            v.quad(STEEL, 6.6+k*.64, 6.66+k*.64, y-.72, y-.14, .56, t.near)
        for u in (-.35, .69):
            x.quad(dark, u, u+.06, y-.72, y-.14, .09, t.near)
        x.quad(dark, 2.0, 2.15, y+.35, y+.5, .06, t.near)
    for y in ys[1:-1]:                              # glass balustrade in three panes
        v.quad(('Glass', 'a9b8b9'), .75, 6.35, y+.08, y+.95, -.06, t.mid)
        v.quad(STEEL, .72, 6.38, y+.95, y+1.02, -.03, t.near)
        for k in range(4):
            v.quad(STEEL, .75+k*1.85, .8+k*1.85, y, y+.95, -.03, t.near)
        if scene.rng.random() < .4:                 # blinds behind some balconies
            v.quad(('Concrete', '8f8d88'), 4.2, 6.3, y+1.9, y+2.85, -.2, t.near)
    azotea(t, R, roof, white, 1.5, (1,))
    n4 = t.lado(4)
    d = 6.0
    t.prisma(grey, [n4.xz(4.9, -.01), n4.xz(n4.width, -.01), n4.xz(n4.width, -d), n4.xz(4.9, -d)], roof, 103.5, ROOF)
    r = t.lado(2)                                   # light steel frame over the north corner of the roof
    r.box(STEEL, .1, 7.5, roof+2.9, roof+3.05, -.35, -.2, t.near, True)
    for u in (.1, 2.5, 5.0, 7.35):
        r.box(STEEL, u, u+.15, roof, roof+2.9, -.35, -.2, t.near, True)

    # Podium: parking levels behind long slots on the south-west and open decks on the street side.
    ring = t.foot
    west = min(ring, key=lambda q: q[0])
    i = ring.index(west)
    t.plano(ROOF, ring, low)
    t.pretil(white, ring, low, 1.05)
    for j, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
        if west not in (p, q):
            t.muro(white, p, q, t.base, low)
    f = Lado(t, west, ring[(i+1) % len(ring)])      # south-west wall
    f.quad(white, 0, f.width, t.base, low)
    for y in (26.55, 22.3, 19.05, 15.85, 12.65):
        for a, b in ((4.25, 10.0), (10.9, 16.4), (17.25, 22.75), (23.6, 29.1)):
            f.quad(('Glass', '20262a'), a, b, y-.62, y, .05, t.far)
            f.box(white, a-.05, b+.05, y, y+.07, 0, .12, t.near, True)
            f.quad(('Concrete', 'b9b6af'), a, b, y-.68, y-.62, .07, t.near)
            manchas(f, rng, a, b, y-2.6, y-.69, 12, white)
    for y in (26.9, 24.3, 21.1, 17.9, 14.7, 11.4):
        f.quad(('Concrete', shade(white[1], .9)), 0, f.width, y-.02, y+.02, .02, t.near)
    manchas(f, rng, .2, f.width-.2, 25.2, low+1.0, 70, white)
    g = Lado(t, ring[i-1], west)                    # street side with open decks
    W, a, b = g.width, 3.7, 15.1
    decks = [(24.25, 26.95), (21.75, 23.3), (18.5, 20.25), (15.4, 17.05), (12.2, 13.8)]
    for u0, u1 in ((0, a), (b, W)):
        g.quad(white, u0, u1, t.base, low)
    edges = [t.base, *[y for d in decks[::-1] for y in d], low]
    for y0, y1 in zip(edges[::2], edges[1::2]):
        g.quad(white, a, b, y0, y1)
    g.quad(('Concrete', '5c5c59'), a, b, 12, 27, -6.5)
    for u, turn in ((a, 0), (b, 1)):
        p, q = g.xz(u, 0), g.xz(u, -6.5)
        t.muro(('Concrete', '8f8f8a'), *((q, p) if turn else (p, q)), 12, 27)
    for y0, y1 in decks:
        pts = [g.xz(a, 0), g.xz(b, 0), g.xz(b, -6.5), g.xz(a, -6.5)]
        t.plano(('Concrete', '9a9993'), pts, y0-.9, True, t.mid)
        t.plano(('Concrete', '77766f'), pts, y1+.02, False, t.mid)
        g.quad(white, a, b, y0-.9, y0, -.2, t.mid)
        g.box(white, a, b, y0-.02, y0+.06, -.2, .06, t.near, True)
        g.quad(('Concrete', shade(white[1], .88)), a, b, y1+.25, y1+.3, .02, t.near)
        for u in (7.4, 11.2):
            g.box(('Concrete', 'd6d5d0'), u, u+.45, y0-.9, y1+.02, -1.4, -.9, t.mid, True)
        for u in (4.3, 5.4, 9.6, 13.8):
            if rng.random() < .7:
                mata(t.near, g.xz(u, .05), t.floor+y0-.1, .45, .7, rng=rng)
    for u in (8.2, 9.4, 10.5, 11.7, 12.6):          # planting on the terrace edge
        mata(t.near, g.xz(u, -.5), t.floor+low+.6, .7, 1.3, rng=rng)
    manchas(g, rng, .1, a, 24, low+1, 9, white)
    manchas(g, rng, b, W-.1, 24, low+1, 16, white)
    return t


def podio_swiss(t, low):
    """Podium of Sky Swiss. Street side solved from three drive frames: u from the south-west lot line, d into the lot."""
    m0 = marco(t.ref, 0, 3)
    S = lambda u, d: m0(u, -d)
    W = dist(scene.data[t.ref]['points'][0], scene.data[t.ref]['points'][3])
    D = dist(scene.data[t.ref]['points'][0], scene.data[t.ref]['points'][1])
    white, pale, slate = ('Concrete', 'e4e6e7'), ('Concrete', 'b9bbb8'), ('Concrete', '565963')
    stone, soffit, dim = ('Concrete', '90908e'), ('Concrete', '55555a'), ('Concrete', '3c3d41')
    top, side, void = 20.7, 24.5, 12.0
    ring = [S(0, 1.3), S(W, 1.3), S(W, D), S(0, D)]

    # Terrace at the back, higher strip along the south-west lot line and the street blocks.
    t.plano(ROOF, [S(3, 3.5), S(W, 3.5), S(W, D), S(3, D)], low)
    f = Lado(t, S(0, D), S(W, D))
    f.quad(white, 0, W, t.base, low+1)
    f.quad(NIGHT, .4, 5.2, 11.0, 11.35, .04, t.mid)             # slot and window seen past the palms
    f.quad(NIGHT, 1.4, 2.6, 5.8, 7.3, .04, t.mid)
    for h in (4.0, 8.2, 12.4, 16.4):
        f.quad(('Concrete', shade(white[1], .9)), 0, W, h, h+.05, .02, t.near)
    f = Lado(t, S(W, D), S(W, 3.4))
    f.quad(white, 0, D-void, t.base, low+1)
    f.quad(white, D-void, f.width, 5.7, low+1)
    for q0, q1 in ((S(W, D), S(W, 3.4)), (S(0, D), S(W, D))):
        b = Lado(t, q0, q1)
        b.box(white, 0, b.width, low, low+1, -.2, -.01, t.mid, True)

    # South-west wall: paired joints per level, a louvre over the open corner and a stepped groove.
    f = Lado(t, S(0, 1.3), S(0, D))
    gal, fall, rear = 17.4, 22.7, 19.4                # gallery, step and rear wall, from the front wall plane
    f.quad(white, 2.5, gal, t.base, side)
    f.quad(white, gal, fall, t.base, 22.9)
    f.quad(white, fall, f.width, t.base, rear)
    f.quad(white, 0, 2.5, 7.45, side)
    f.quad(('Glass', '20262a'), gal, fall, 22.9, 24.2, -.6)
    f.box(white, gal, fall, 24.15, side, -.6, 0, t.far, True)
    for u in (19.4, 21.0, 22.45):
        f.box(('Concrete', '8d9094'), u, u+.25, 22.9, 24.15, -.3, -.05, t.mid, True)
    joint = ('Concrete', shade(white[1], .84))
    for y in (10.45, 10.7, 13.65, 13.95, 16.9, 17.2, 19.8, 20.05):
        f.quad(joint, 0, 18.8, y-.02, y+.02, .02, t.near)
        f.quad(joint, 18.8, f.width if y < rear else fall, y-.02, y+.02, .02, t.near)
    f.quad(joint, 18.78, 18.84, 7.5, 22.85, .025, t.near)
    for a, b, y in ((2.5, 3.15, 7.45), (3.15, 4.5, 6.2), (4.6, 8.35, 7.45), (10.4, 13.2, 7.45)):
        f.quad(joint, a, b, y-.05, y+.05, .03, t.near)
    f.quad(joint, 3.11, 3.19, 6.2, 7.45, .03, t.near)
    f.quad(NIGHT, 0, 2.5, 6.1, 7.45, -.5)
    for i in range(8):
        f.box(('Metal', '77797c'), 0, 2.5, 6.15+i*.165, 6.22+i*.165, -.3, -.02, t.near, True)
    f.box(('Metal', 'a9abad'), 0, 2.5, 5.95, 6.12, -.3, .03, t.mid, True)
    f.box(('Concrete', '4a4a4d'), 2.0, 2.5, t.base, 6.0, -1.0, .01, t.far, True)
    rng = Random(404)
    manchas(f, rng, 1, gal, side-2.2, side, 18, white)
    manchas(f, rng, fall, f.width-1, rear-2, rear, 20, white)
    step = fall+1.3
    t.plano(ROOF, [S(0, 1.3), S(3, 1.3), S(3, step), S(0, step)], side-.9)
    t.plano(ROOF, [S(0, step), S(3, step), S(3, D), S(0, D)], low)
    t.muro(white, S(0, step), S(3, step), low, side)
    t.muro(white, S(3, step), S(3, 1.3), low, side)
    f.box(white, 0, fall, side-.9, side, -.25, -.02, t.mid, True)
    f.box(white, fall, f.width, low, rear, -.2, -.02, t.mid, True)
    for i in range(8):                              # planting that shows over the rear wall
        mata(t.near, S(.9, 29+i*1.8), t.floor+low+.3, .6, 2.0+.35*(i % 3), ('5f7a3c', '8f9440')[i % 2], rng)
    for d in (38.5, 41.5):
        palma(t.near, S(1.2, d), t.floor+low, 2.1, rng, crown=.9)

    # Street side: body, chamfered box with four glazed storeys, and the louvred box set back beside it.
    back = Lado(t, S(W, 1.3), S(0, 1.3))
    x = lambda u: W-u
    t.prisma(white, [S(0, 3.8), S(10.6, 3.8), S(10.6, 9), S(0, 9)], 6.0, top, ROOF, foot=False)
    t.muro(white, S(10.6, 3.8), S(10.6, 1.3), 6.0, top)
    t.plano(ROOF, [S(0, 1.3), S(10.6, 1.3), S(10.6, 3.8), S(0, 3.8)], top)
    t.prisma(pale, [S(10.6, 3.45), S(W-.06, 3.45), S(W-.06, 9), S(10.6, 9)], 5.7, top, ROOF, foot=False)
    t.plano(soffit, [S(0, 1.3), S(10.6, 1.3), S(10.6, void), S(0, void)], 6.0, False)
    t.plano(soffit, [S(10.6, 3.4), S(W, 3.4), S(W, void), S(10.6, void)], 5.62, False)
    g = Lado(t, S(W, .3), S(0, .3))
    outer = [(-.85, 7.35), (.57, 6.0), (10.55, 6.0), (12.05, 7.35), (12.05, 19.45), (10.7, top), (.5, top), (-.85, 19.45)]
    inner = [(-.3, 7.55), (.85, 6.6), (10.15, 6.6), (11.5, 7.7), (11.5, 19.2), (10.4, 20.2), (.8, 20.2), (-.3, 19.2)]
    P = lambda q, d: (*S(q[0], d), t.floor+q[1])
    for (a, b), (c, e) in zip(zip(outer, outer[1:]+outer[:1]), zip(inner, inner[1:]+inner[:1])):
        t.far.face(slate, P(a, .3), P(b, .3), P(e, .3), P(c, .3))
        t.far.face(slate if a[1] > 7 and b[1] > 7 else soffit, P(b, .3), P(a, .3), P(a, 1.35), P(b, 1.35))
    t.far.face(pale, *[P(q, .32) for q in inner])
    g.quad(stone, x(8.45), x(-.25), 7.55, 19.5, .02, t.mid)
    rows = ((7.5, 9.62), (10.65, 12.7), (13.75, 15.75), (16.5, 18.55))
    for k, (y0, y1) in enumerate(rows):
        g.quad(('Glass', ('39444b', '5d6f79', '8b9ca6', '97a7b0')[k]), x(8.4), x(-.25), y0, y1, .05)
        g.box(('Metal', '33363a'), x(8.5), x(-.28), y1, y1+.14, 0, .2, t.mid, True)
        for u in (8.4, 6.85, 5.43, 3.95, 2.44, .97, -.19):
            g.quad(('Metal', '6f767b'), x(u), x(u)+.06, y0, y1, .09, t.near)
        g.quad(('Metal', '6f767b'), x(8.4), x(-.25), y0, y0+.06, .088, t.near)
        if k < 3:                                   # split-stone courses between the glazed rows
            z = rows[k+1][0]
            for j in range(7):
                h = y1+.2+(z-y1-.25)*j/7
                for i in range(15):
                    u = 8.38-i*.57-rng.random()*.2
                    g.box(('Concrete', shade(stone[1], rng.uniform(.74, 1.2))), x(u), x(max(u-rng.uniform(.35, .6), -.2)), h, h+(z-y1-.25)/7-.02, .02, .04+rng.random()*.06, t.near, True)
    for y in (12.9,):
        g.quad(('Concrete', shade(pale[1], .88)), x(11.5), x(8.5), y, y+.03, .03, t.near)
    v = Lado(t, S(W, 3.4), S(10.5, 3.4))
    w = v.width
    v.box(pale, 0, w, 5.65, 6.15, -.3, .1, t.far, True)
    v.quad(('Concrete', '565c5b'), 0, w, 6.15, top)
    v.box(pale, 0, .3, 6.15, top, 0, .22, t.mid, True)
    n = round((w-.3)/.35)
    for i in range(n):
        u = .32+(w-.35)*i/n
        v.box(('Metal', 'd2d7d3'), u, u+.12, 6.15, top, 0, .2, t.mid, True)
        for k in range(9):
            v.box(('Metal', '5f6664'), u-.06, u+.02, 6.2+k*1.63, 6.34+k*1.63, .02, .15, t.near)
    # Open ground floor under both boxes.
    t.plano(('Concrete', '8d8b86'), [S(0, 1.0), S(W, 1.0), S(W, void), S(0, void)], -.2)
    k = Lado(t, S(W, void), S(0, void))
    k.quad(dim, 0, W, t.base, 6.0)
    k = Lado(t, S(0, void), S(0, 3.8))
    t.muro(dim, S(.02, 3.8), S(.02, void), t.base, 6.0)
    for u, d, a, b in ((10.1, 3.9, .9, .5), (10.3, 9.5, .6, .6), (19.3, 9.2, .7, .9), (19.3, 4.2, .4, .6), (4.5, 9.5, .6, .6)):
        ex = (S(1, 0)[0]-S(0, 0)[0], S(1, 0)[1]-S(0, 0)[1])
        t.far.bar(('Concrete', '5d5e63'), S(u, d), ex, a, b, t.floor+t.base, t.floor+6.0)
    # Kerbed bed with shrubs and two bollard lamps at the entrance.
    ex = (S(1, 0)[0]-S(0, 0)[0], S(1, 0)[1]-S(0, 0)[1])
    for d, a, b in ((.5, 6.4, .2), (2.6, 6.4, .2)):
        t.near.bar(slate, S(15.9, d), ex, a, b, t.floor-.5, t.floor+.15)
    t.near.bar(('Concrete', '6b5a44'), S(15.9, 1.55), ex, 6.2, 1.9, t.floor-.5, t.floor+.02)
    for i in range(7):
        mata(t.near, S(13.2+i*.9, 1.5+.3*(i % 2)), t.floor, .7, 1.1+.5*(i % 3), ('4f6d3a', '5f7a3c', '8f9440')[i % 3], rng)
    for u, d in ((12.3, .8), (10.9, 2.4)):
        t.near.bar(('Concrete', '777b84'), S(u, d), ex, .26, .26, t.floor-.5, t.floor+1.1)
        t.near.bar(('Glass', 'e9e6da'), S(u, d), ex, .2, .2, t.floor+1.1, t.floor+1.28)
        t.near.bar(slate, S(u, d), ex, .27, .27, t.floor+1.28, t.floor+1.34)


def swiss():
    m = marco('w1349030404', 1, 2)
    # Mapped shaft, .2 m inside its outline so that frames and ribs reach it. The rear end has a 1 m step.
    a0, a1, e0, e1 = 3, 17.2, 10.2, 38.3
    t = Torre('w1349030404', 'P.H. Sky Swiss', [m(a0, e0), m(a1, e0), m(a1, e1), m(9.2, e1), m(9.2, e1-1), m(a0, e1-1)],
              scene.data['w1349030404']['points'][0])
    low, first, roof = 17.4, 21.8, 73.0
    ys = [first+(roof-first)/17*k for k in range(18)]
    white, grey, side, sand = ('Concrete', 'efeff0'), ('Concrete', 'a3abb5'), ('Concrete', 'b4bbc4'), ('Concrete', 'd8d3c8')
    podio_swiss(t, low)
    R = t.ring

    # Street end: white frame of four bays over a recessed garden storey.
    f = t.lado(0)
    W = f.width
    s = Lado(t, m(a0+1.3, e0+1.5), m(a1-.9, e0+1.5))
    s.quad(sand, 0, s.width, low, first)
    t.muro(sand, m(a1-.9, e0+1.5), m(a1-.9, e0+2.9), low, first)
    t.plano(SOFFIT, [m(a0, e0), m(a1, e0), m(a1, e0+2.9), m(a0, e0+2.9)], first, False)
    for u in (1.2, 3.6, 9.5):
        s.quad(NIGHT, u, u+1.1, low+2.0, low+2.3, .05, t.mid)
    t.mid.bar(white, m(a1-.5, e0+.5), (1, 0), .9, .9, t.floor+low, t.floor+first)
    t.mid.bar(white, m(a0+.5, e0+.5), (1, 0), .9, .9, t.floor+low, t.floor+first)
    bays = [(.75, 3.15), (3.75, 7.05), (7.95, 10.7), (11.25, 13.6)]
    f.fachada(first, roof, white, bays)
    for i, (a, b) in enumerate(bays):
        if i in (0, 3):
            f.vanos(a, b, ys, white, .3, .35, .35, glass=NIGHT, cols=2, bar=.1)
        else:
            f.hueco(a, b, ys[:-1], 1.25, white, ('Concrete', 'd6cbc4'), .3, .35, door=(.04, .97))
            f.vanos(a, b, ys[-2:], white, .3, .35, .35, glass=NIGHT, cols=2, bar=.1)
            f.quad(sand, a, b, ys[-2], roof, -.5, t.far)
            for y in ys[:-2]:                       # clear guard: the dark glazing shows through it
                f.quad(('Glass', scene.rng.choice(('50595d', '5b6468', '687074'))), a, b, y+.3, y+.95, -.1, t.near)
                if scene.rng.random() < .3:         # curtain on one leaf
                    f.quad(('Glass', '8b8d8e'), a+.2, (a+b)/2-.1, y+.3, ys[1]-ys[0]+y-.35, -1.18, t.near)
                f.quad(STEEL, a, b, y+.95, y+1.01, -.07, t.near)
        f.quad(white, a, b, roof-.35, roof, .02, t.mid)
        for y in ys[:-1]:                           # drawn curtains behind about half of the full windows
            if i in (0, 3) and scene.rng.random() < .45:
                f.quad(('Glass', scene.rng.choice(('96989a', 'a19f9c', '858a8f'))), a+.12, b-.12, y+.34, y+2.7, -.24, t.mid)
            if i in (0, 3):
                for u in (a+.3, b-.38):
                    f.quad(FRAME, u, u+.08, y+.34, y+2.7, -.19, t.near)
    for a, b in ((0, .75), (3.15, 3.75), (7.05, 7.95), (10.7, 11.25), (13.6, W)):
        f.box(white, a, b, first, roof, 0, .18, t.far, True)

    def costado(i, flip, rear):
        """Long side: pale corner ribs, slit windows and the service balcony column."""
        f = t.lado(i)
        w = f.width
        k = w/29.4                                  # layout measured on a side of 29.4 m
        m2 = (lambda a, b: (w-b*k, w-a*k)) if flip else (lambda a, b: (a*k, b*k))
        bal = m2(12.6, 18.4) if not flip else (14.6*k, 20.3*k)
        bottom = low
        f.fachada(bottom, roof, side, [bal])
        f.box(white, *m2(0, .7), first, roof, 0, .18, t.far, True)
        if not rear:
            f.quad(grey, *m2(.7, 2.5), bottom, roof, .03, t.mid)
            f.quad(grey, *m2(3.0, 3.9), bottom, roof, .03, t.mid)
        ribs = [m2(2.5, 3.0), m2(3.9, 5.0)] if not rear else [(1.0, 1.9), (4.4, 5.4)]
        for a, b in ribs:
            f.box(white, a, b, bottom, roof+1, 0, .35, t.far, True)
        for a in (5.4, 6.7, 24.4, 25.9):
            if rear and a > 20:
                continue
            if rear:                                # measured from the street on this side
                a = {5.4: 3.7, 6.7: 6.55}[a]
            f.puntos(*m2(a, a+1.05), [low, *ys[:-2]], 1.3, 1.85, frame=STEEL)
        # Shallow recess: dark window, air conditioner and a short ledge per storey.
        a, b = bal
        f.quad(side, a, b, bottom, roof, -.9)
        f.jambas(grey, a, b, bottom, roof, .9)
        c = (a+b)/2+.4 if not flip else b-1.4
        for y in [low+.5, *ys[:-2]]:
            f.quad(NIGHT, c-1.0, c+1.1, y+.55, y+2.55, -.84, t.mid)
            f.quad(FRAME, c, c+.06, y+.55, y+2.55, -.8, t.near)
            f.box(side, c-1.7, c+1.5, y-.1, y+.1, -.9, .55, t.mid, True)
            f.box(side, c-1.4, c+1.3, y-.3, y-.1, -.9, .3, t.near, True)
            f.box(('Concrete', '747b84'), c-1.1, c+.7, y+.1, y+.75, -.2, .42, t.mid, True)
            f.quad(STEEL, c-.95, c+.55, y+.2, y+.65, .45, t.near)
            f.box(side, a, a+.9, y+.4, y+2.2, -.9, .12, t.near, True)
        if not rear:
            f.quad(grey, 23.05*k, 23.05*k+.1, bottom, roof, .03, t.near)
            f.box(side, 12.2*k, w, roof-2.4, roof+1, 0, .5, t.far, True)
            f.quad(NIGHT, w-5.6, w-3.2, roof-1.5, roof-.9, .55, t.mid)
            f.quad(NIGHT, w-2.4, w-.9, roof-1.5, roof-.9, .55, t.mid)
            f.box(white, 16.9*k, 19*k, roof-3.2, roof+3.0, -3, 1.3, t.far, True)
            f.box(white, 5.2*k, 12.2*k, roof+.1, roof+1, 0, .5, t.mid, True)
            f.quad(NIGHT, 6.3*k, 8.4*k, roof-.9, roof-.1, .05, t.mid)
    costado(1, False, False)
    costado(5, True, True)
    for i in (2, 3, 4):
        t.lado(i).fachada(low, roof, side)
    azotea(t, R, roof, white)
    t.prisma(white, [m(8.7, 13.6), m(11.5, 13.6), m(11.5, 17.1), m(8.7, 17.1)], roof, roof+3.0, ROOF)
    Lado(t, m(8.7, 13.6), m(11.5, 13.6)).quad(NIGHT, 1.7, 2.4, roof+.9, roof+2.2, .05, t.near)
    # Planting behind the podium parapet.
    rng = Random(77)
    for i in range(9):
        mata(t.near, m(18.9, .8+i*.75), t.floor+low+.3, .55, 1.2+.3*(i % 3), ('6f8a45', '5f7a3c')[i % 2], rng)
    return t


def aurora():
    m = marco('w1349030395', 2, 1)
    # The four mapped parts together, .2 m inside their outline. The long north side steps back 1.1 m in the middle.
    t = Torre('w1349030395', 'P.H. Aurora Tower',
              [m(2.6, 5.25), m(17.1, 5.25), m(16.9, 13.2), m(15.8, 13.2), m(15.6, 26.6), m(16.7, 26.6), m(16.5, 34.2), m(2.4, 34)],
              scene.data['w1349030395']['points'][0])
    # Five podium levels, 18 storeys of 2.73 m and the crown storey, read in two captures from top to podium.
    low, roof = 12.0, 64.1
    ys = [roof-2.73*k for k in range(18, -1, -1)]
    centro, este = roof+4.6, roof+3.8               # tops of the green centre and of the east block
    white, green, pale = ('Concrete', 'e9e7db'), ('Concrete', 'b6c8bf'), ('Concrete', 'c3ccc9')
    slate, sky = ('Concrete', '869eac'), ('Concrete', 'a9b8c0')   # lower right part of the street front
    basamento(t, ('Concrete', 'e3e1d6'), t.foot, low, .95)
    R, half = t.ring, 12
    f = t.lado(0)
    W = f.width
    pane = dict(sill=.95, head=.45, cols=3, glass=GLASS, r=.25, trans=1.45)
    bays = [(1.7, 5.3), (6.9, 8.5), (10.8, 14)]
    f.quad(green, 0, W, low, ys[0])
    f.fachada(ys[0], roof, green, bays)
    f.vanos(*bays[0], ys, white, **pane)
    f.vanos(*bays[1], ys, white, **dict(pane, cols=2, trans=None))
    f.vanos(*bays[2], ys[:half], sky, **dict(pane, glass=('Glass', '52656f')))
    f.quad(slate, 8.7, 10.8, low, ys[half-1], .06, t.far)
    f.quad(sky, 14, W, low, ys[half-1], .06, t.far)
    f.quad(sky, 10.8, 14, low, ys[0], .06, t.far)
    f.vanos(*bays[2], ys[half-1:], white, **pane)
    f.quad(white, 0, 1.7, low, roof, .06, t.mid)
    f.quad(white, 14, W, ys[half-1], roof, .06, t.mid)
    for i, y in enumerate(ys[:-1]):
        f.box(white, 1.6, 5.4, y+.28, y+.95, 0, .22, t.near, True)
        f.box(white, 1.6, 5.4, y-.4, y+.08, 0, .22, t.near, True)
        f.quad(SHADOW, 1.8, 5.2, y+.1, y+.26, .03, t.near)
        f.box(white, 6.8, 8.6, y-.4, y+.95, 0, .3, t.mid, True)
        f.quad(SHADOW, 7.5, 7.85, y+.15, y+.45, .33, t.near)
        if i >= half-1:
            f.box(white, 10.7, 14.1, y-.4, y+.95, 0, .22, t.mid, True)
    # Stepped crown: a chamfered shoulder, the green centre and the pale east block.
    a, b, c = 4.0, 10.6, 7.9
    crown = [(0, roof), (0, roof+.7), (a, centro), (b, centro), (b, este), (W, este), (W, roof)]
    f.shape(green, crown, .0)
    f.quad(white, b, W, roof, este, .05, t.mid)
    for (u0, y0), (u1, y1) in zip(crown[1:-1], crown[2:]):
        if u0 != u1:
            t.far.face(ROOF, f.at(u0, y0, 0), f.at(u0, y0, -c), f.at(u1, y1, -c), f.at(u1, y1, 0))
    t.far.face(green, *[f.at(u, y, -c) for u, y in crown[::-1]])
    for u, y in ((0, roof+.7), (W, este)):
        p, q = f.xz(u, 0), f.xz(u, -c)
        t.muro(pale, *((q, p) if u == 0 else (p, q)), roof, y)
    t.muro(green, f.xz(b, 0), f.xz(b, -c), este, centro)
    f.box(white, W-.5, W, este, este+1.9, -.5, .06, t.far, True)    # post on the east corner
    for u0, u1, k in ((1.9, 3.9, 2), (6.9, 8.5, 2), (10.9, 14, 3)):
        f.quad(NIGHT, u0, u1, roof+1.0, roof+2.2, .1, t.mid)
        for i in range(k+1):
            u = u0+(u1-u0-.07)*i/k
            f.quad(FRAME, u, u+.07, roof+1.0, roof+2.2, .15, t.near)
    # Long north side: almost blank, small windows in two columns.
    for i in range(1, 7):
        t.lado(i).fachada(low, roof, pale)
    n = t.lado(3)
    for u in (5.4, 7.9):
        n.puntos(u, u+.9, ys[:-1], 1.2, 2.1, glass=GLASS)
    s = t.lado(7)
    s.fachada(low, roof, pale)
    s.quad(white, s.width-1.2, s.width, low, roof, .06, t.mid)
    s.volado(white, s.width-5.2, s.width-2.2, ys[:13], out=.45, h=.9)
    azotea(t, R, roof, white, .9, (0,))

    # Podium front: pale bands over two rows of framed parking panels.
    g = Lado(t, m(0, 0), m(dist(*scene.data[t.ref]['points'][1:3]), 0))
    for y in (8.55, 10.05, 11.5):
        g.quad(SHADOW, 0, g.width, y-.04, y+.04, .03, t.near)
    n = 8
    for i in range(n):
        a = .5+i*(g.width-1)/n
        b = a+(g.width-1)/n-.3
        for y0, y1 in ((3.8, 5.8), (6.5, 8.45)):
            g.quad(('Glass', '7d8480'), a, b, y0, y1, .03, t.mid)
            for k in range(7):
                g.quad(('Concrete', 'bdb9a9'), a, b, y0+.1+k*.27, y0+.2+k*.27, .07, t.near)
    return t


def mirador():
    p = parte('w1348568220')                        # curved street front between corners 0 and 7, core block at the back
    t = Torre('w769983083', 'Mirador del Cangrejo', [mover(p[0], p[1], .6), mover(p[7], p[6], .6), *p[6:0:-1]],
              scene.data['w769983083']['points'][0])
    low, roof = 9.6, 86.9
    ys = [roof-2.85*k for k in range(27, -1, -1)]
    white, pale = ('Concrete', 'e6e9e8'), ('Concrete', 'd5dadb')
    dark = ('Glass', '39363d')
    basamento(t, pale, t.foot, low)
    f = t.lado(0)
    W = f.width
    k = W/26.2                                      # layout measured on a front of 26.2 m
    f.quad(white, 0, W, low, ys[0])
    bays = [(.35*k, 3.3*k), (4.8*k, 21.4*k), (23.1*k, 25.9*k)]
    f.fachada(ys[0], roof, white, bays)
    for a, b in (bays[0], bays[2]):                 # dark glazed corner columns
        f.vanos(a, b, ys, ('Glass', '504b55'), .2, .15, .3, glass=dark, cols=3, trans=1.2, sills=False, frame=('Metal', '6c6670'))

    # Swelling balconies. Below the sixth storey a dark strip divides them.
    a, b = bays[1]
    f.quad(PLASTER, a, b, ys[0], roof, -1.2)
    f.jambas(white, a, b, ys[0], roof, 1.2)

    def borde(u):
        return .25+1.5*sin(pi*(u-a)/(b-a))

    def onda(v0, v1, n, y, **kw):
        us = [v0+(v1-v0)*i/n for i in range(n+1)]
        t.onda(white, [f.xz(u, borde(u)) for u in us], [f.xz(u, -1.2) for u in us], y, .85, .3, **kw)
    cut, c0, c1 = 21, 11.9*k, 14.7*k
    for i, y in enumerate(ys[:-1]):
        if i >= cut:
            onda(a, b, 10, y)
        else:
            onda(a, c0, 4, y)
            onda(c1, b, 4, y)
    us = [a+(b-a)*i/10 for i in range(11)]          # flat crown over the last balcony
    rim = [f.xz(u, borde(u)) for u in us]
    for p, q in zip(rim, rim[1:]):
        t.muro(white, p, q, roof-.5, roof+1.2)
    t.plano(SOFFIT, [*rim, f.xz(b, -1.2), f.xz(a, -1.2)], roof-.5, False, t.mid)
    t.plano(ROOF, [*rim, f.xz(b, 0), f.xz(a, 0)], roof+.02)
    f.box(dark, c0, c1, ys[0], ys[cut]-.3, -1.2, 1.3, t.far, True)
    for y in ys[1:cut]:
        f.quad(('Glass', '555660'), c0, c1, y-.05, y+.05, 1.34, t.near)
    for u in (12.6*k, 13.3*k, 14*k):
        f.quad(('Glass', '555660'), u, u+.06, ys[0], ys[cut]-.3, 1.36, t.near)
    wall = [f.xz(a, -1.2), f.xz(b, -1.2)]
    t.puertas(wall, ys[:-1], 2.6, 3.8)

    # South side: tall blank panel, then dark columns and paired small windows.
    s = t.lado(1)
    k2 = s.width/13.5
    bays = [(5.1*k2, 5.9*k2), (9.2*k2, 10.4*k2), (11.5*k2, 12.3*k2)]
    s.fachada(low, roof, white, bays)
    s.quad(dark, .05, .55, low, roof, .04, t.far)
    s.box(white, .7, 4.9*k2, low, roof+3.0, 0, .3, t.far, True)
    for b0, b1 in bays:
        s.vanos(b0, b1, [low, *ys[1:]], pale, .12, .12, .3, glass=dark, cols=1, sills=False)
    for u in (6.4*k2, 7.8*k2):
        s.puntos(u, u+.5, ys[:-1], 1.4, 1.95)
    for i in range(2, 8):
        t.lado(i).fachada(low, roof, white)
    azotea(t, t.ring, roof, white, 1.2, (0,))
    for p, q in ((0, a), (b, W)):
        f.box(white, p, q, roof, roof+1.2, -.3, 0, t.far, True)
    t.prisma(('Concrete', 'a9a6a8'), [f.xz(.6, -4.2), f.xz(W-.6, -4.2), f.xz(W-.6, -10), f.xz(.6, -10)], roof, roof+3.2, ROOF)
    tank = f.xz(9.5*k, -7.2)
    t.far.post(('Concrete', '85838a'), tank, tank, t.floor+roof, t.floor+roof+9.6, 1.95, 1.85, 16, False)
    t.far.post(('Concrete', '85838a'), tank, tank, t.floor+roof+9.6, t.floor+roof+11.2, 1.85, .9, 16, False)
    return t


marquis()
cranc()
swiss()
antes = scene.rng.getstate()
aurora()
# Aurora drew 358 words from the shared random stream before its height changed. Skipping as many keeps Mirador as it was.
scene.rng.setstate(antes)
scene.rng.getrandbits(32*358)
mirador()

scene.build('Five residential towers of El Cangrejo with podium, shaft and crown', limit=90000, far_limit=6500)
