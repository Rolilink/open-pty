# SPDX-License-Identifier: GPL-3.0-or-later
"""Vía España altas · P.H. Metropolis, P.H. Centrum Tower, Hilton Garden Inn and P.H. Molon Tower.

Mapped: positions, lot outlines, names and storey tags from OpenStreetMap, with the
outlines of the shafts and podiums (building parts inside the lots). Metropolis,
Centrum and Molon stand on their own mapped shafts. Ground level comes from the
shared terrain. No height is mapped.
Measured on open street panoramas with camera poses solved together on mapped corners:
roofs and crowns (error about 1.5 m for Metropolis and Centrum, 2.5 to 3 m for the Hilton and Molon;
the service shaft of Molon stands 3.9 m over its glass rim, error 0.8 m), storey pitch, window and
balcony columns, blank walls, the ribbed deck of Metropolis, the office front of Centrum with both fins
and the glazed slots beside them (error about 0.5 m), and the base, porch, canopy, garden wall, hedge
and palms of the Hilton (error about 1 m). The garden is fitted between the mapped drive and avenue;
its plants come from scripts/street_flora.py, their species and sizes are estimated by eye.
Estimated: depths of recesses, balconies, ledges and glazing, the thickness of the Centrum fins, the
columns and shop fronts in the shade under both decks, roof boxes behind the parapets, positions on the
west and north base of the Hilton, and which storeys carry an air conditioner.
The north-west side of Molon is read in one distant photo: blue glass with one tan pier. The pier also
shows edge-on in a second photo; its width and its 1.2 m depth are estimated.
The base of Molon stops at the plane seen in the photos, about 3 m inside its mapped outline; the low
strip outside it, up to 22.6, is estimated and plain because no photo shows it. The cut street corner of
Molon is seen in two photos, its size is estimated. Faces that no photo shows stay plain.
No names, signs or marks are modelled; sign panels are blank.

All heights below are metres of the shared terrain, not metres over the lot.
"""
from math import cos, dist, pi, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Point, Polygon
from shapely.geometry.polygon import orient

import street_flora as flora
from street_fronts import Front, shade
from street_kit import Scene, polygons

scene = Scene(__file__, 1352)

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


def toldo(f, color, u0, u1, y0, y1, d0, d1, part):
    """Sloping awning from the wall to its lower outer edge, seen from both sides."""
    for h, up in ((0, 1), (-.08, 0)):
        q = [f.at(u0, y0+h, d0), f.at(u1, y0+h, d0), f.at(u1, y1+h, d1), f.at(u0, y1+h, d1)]
        part.face(color, *(q if up else q[::-1]))
    f.box(color, u0, u1, y1-.3, y1, d1-.05, d1, part, True)


def pretiles(t, ring, y, color, h=.9):
    t.pretil(color, [t.m(*p) for p in ring], y, h)


def patio(t, color, ring, lift=.06):
    """Paved lot draped on the terrain. Ring in (u, d)."""
    scene.sheet(t.mid, color, Polygon([t.m(*p) for p in ring]).buffer(0), scene.walk_y, offset=lift)


def verde(seed, grow, *args, **options):
    """Shared plants with their own seed, so that planting never changes the buildings."""
    keep, scene.rng = scene.rng, Random(seed)
    grow(scene, *args, **options)
    scene.rng = keep


def arbusto(sc, part, x, z, h, size, tones):
    """Rounded clump of leaf cards in the given tones."""
    c = (x, z, h+size*.45)
    flora.lobe(part, ('Foliage', tones[0], 'leaf'), sc.rng, c, size*.48, size*.42, size*.5, 6, scale=1.7)
    flora.crown(part, sc.rng, [(c, size*.52, size*.5)], tones, 20, size*.6, .25, .6)


def cortina(f, u0, u1, ys, glass, line, step=1.25, d=0, frame=('Metal', '8fa3ad'), sill=.55, head=.35):
    """Curtain wall: glass plane, a tinted spandrel strip per slab, thin mullions and transoms."""
    f.quad(glass, u0, u1, ys[0], ys[-1], d)
    for y in ys[1:-1]:
        f.quad(line, u0, u1, y-head, y+sill, d+.05, f.mid)
    n = max(1, round((u1-u0)/step))
    for i in range(n+1):
        u = u0+(u1-u0-.06)*i/n
        f.box(frame, u, u+.06, ys[0], ys[-1], d, d+.1, f.near)
    for a, b in zip(ys, ys[1:]):
        for y in (a+sill, b-head):
            f.quad(frame, u0, u1, y, y+.05, d+.09, f.near)
        for i in range(n):
            if scene.rng.random() < .33:
                v0, v1 = u0+(u1-u0)*i/n+.07, u0+(u1-u0)*(i+1)/n-.02
                f.quad((glass[0], shade(glass[1], scene.rng.choice((.78, .88, 1.14, 1.28)))), v0, v1, a+sill+.06, b-head-.02, d+.05, f.near)


def juntas(f, color, u0, u1, y0, y1, step, d=.02, h=.03):
    n = max(1, round((y1-y0)/step))
    for i in range(1, n):
        y = y0+(y1-y0)*i/n
        f.quad(color, u0, u1, y-h/2, y+h/2, d, f.near)


def capitel(t, u, d, y, w=2.6, h=1.45, color=('Concrete', 'aaa294')):
    """Column whose head opens like an upturned pyramid under the deck."""
    def square(r):
        return [t.m(u+a*r, d+b*r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    low, high = square(.24), square(w/2)
    if area(low) < 0:
        low, high = low[::-1], high[::-1]
    t.mid.solid(color, [(*p, y-h) for p in low], [(*p, y) for p in high])
    t.mid.solid(color, [(*p, t.suelo(u, d)-.2) for p in low], [(*p, y-h) for p in low], False)


def taco(part, color, lo, hi, foot=True):
    """Block between two rings of (x, z, height), wound outwards."""
    if area([p[:2] for p in lo]) < 0:
        lo, hi = lo[::-1], hi[::-1]
    part.solid(color, lo, hi, foot)


def caseta(t, color, tile, u0, u1, d0, d1, y, h=2.3, rise=.75, eave=.3):
    """Small gabled hut; the gable looks at the street."""
    f = t.cara((u0, d0), (u1, d0), ((u0+u1)/2, d1))
    w, r = u1-u0, d1-d0
    f.box(color, 0, w, y, y+h, -r, 0, f.mid, True)
    f.mid.face(color, f.at(0, y+h), f.at(w/2, y+h+rise), f.at(w, y+h))
    e = -eave*rise/(w/2)
    for a, b in ((-eave, w/2), (w+eave, w/2)):
        q = [f.at(a, y+h+e, eave), f.at(b, y+h+rise, eave), f.at(b, y+h+rise, -r), f.at(a, y+h+e, -r)]
        for dy, flip in ((.1, a < b), (0, a > b)):
            p = [(x, z, v+dy) for x, z, v in q]
            f.mid.face(tile, *(p[::-1] if flip else p))
        edge = [(*q[0][:2], q[0][2]), (*q[0][:2], q[0][2]+.1), (*q[1][:2], q[1][2]+.1), (*q[1][:2], q[1][2])]
        f.mid.face(tile, *(edge if a < b else edge[::-1]))
    f.quad(NIGHT, w/2-.3, w/2+.3, y+h-.75, y+h-.05, .05, f.near)
    f.quad(FRAME, w/2-.03, w/2+.03, y+h-.75, y+h-.05, .08, f.near)


def metropolis():
    """Banded tower with brown strips and a blank core, over a raised deck with concrete ribs."""
    t = Torre('w1352628723', 'P.H. Metropolis', 0, 1)
    L, S = t.parte(t.ref), t.parte('w1352628725')
    band, brown, bare = ('Concrete', 'd6cdc5'), ('Concrete', '8f776e'), ('Concrete', 'c3b8af')
    raw, stain, shadow = ('Concrete', 'aaa08f'), ('Concrete', '8f8677'), NIGHT
    dark = ('Glass', '3c4955')
    low, deck = 28.5, 32.9                             # underside of the deck, top of its beam
    W = t.w
    under, shop = 13.5, 8.0                             # depth of the open ground floor: lane, shop fronts

    # Deck: beam, open parking storey behind the ribs, lower band with the feet of the ribs.
    s = t.lado(L, 0)
    s.box(raw, 0, W, 32.0, deck, -.3, 0, s.part, True)
    s.box(raw, 0, W, low, 30.05, -.3, 0, s.part, True)
    s.quad(shadow, .3, W-.3, 30.05, 32.0, -6)
    t.plano(shadow, [s.xz(u, d) for u, d in ((0, -.3), (W, -.3), (W, -6), (0, -6))], 29.8, True, t.mid)
    t.plano(('Concrete', '5f5950'), [s.xz(u, d) for u, d in ((0, -.3), (W, -.3), (W, -6), (0, -6))], 32.0, False, t.mid)
    for i in range(20):
        u = .35+(W-.98)*i/19
        lo = [s.at(v, 29.0, d) for v, d in ((u, -.05), (u+.28, -.05), (u+.28, .52), (u, .52))]
        hi = [s.at(v, 32.65, d) for v, d in ((u, -.05), (u+.28, -.05), (u+.28, .14), (u, .14))]
        taco(t.mid, raw, lo, hi)
        for _ in range(2):                              # rain marks on both bands
            v, w_ = u+scene.rng.uniform(.35, 1.2), scene.rng.uniform(.06, .22)
            if v+w_ < W:
                s.quad(stain, v, v+w_, 30.05-scene.rng.uniform(.3, 1.3), 30.05, .02, s.near)
                s.quad(stain, v, v+w_*.7, deck-scene.rng.uniform(.25, .8), deck, .02, s.near)
    for i in range(3):                                  # columns of the parking storey
        u = 5+i*11
        s.box(raw, u, u+.5, 29.8, 32.0, -3.4, -2.9, s.near, True)

    # Open ground floor: soffit, columns with pyramid heads, shop fronts, lane at the north-west end.
    t.plano(SOFFIT, [t.m(*p) for p in ((0, 0), (W, 0), (W, under), (0, under))], low+.03, False)
    for i in range(7):                                  # joists under the roof of the parking storey
        g = t.cara((2.3+i*4.7, .3), (2.3+i*4.7, 6), (40, 3))
        g.box(('Concrete', '4d4841'), 0, g.width, 31.72, 31.97, 0, .3, t.near, True)
    for u in (5.2, 10.6, 16.0, 21.5, 27.2, 32.2):
        capitel(t, u, 3.9, low)
    f = t.cara((13.5, shop), (W, shop), (20, 20))
    y = t.suelo(20, shop)+.05
    f.quad(bare, 0, f.width, t.base, low)
    for a, b in ((.5, 5.7), (6.3, 12.7), (13.3, f.width-.4)):
        vidriera(f, a, b, y, low-1.25, .05, step=1.3, rows=(2.2,), part=f.mid, frame=('Metal', '6c6f70'))
    f.box(('Concrete', 'd8d4c8'), 0, f.width, low-1.2, low-.35, 0, .3, f.mid)
    t.muro(bare, t.m(13.5, under), t.m(13.5, shop), t.base, low)
    t.muro(('Concrete', '3a3633'), t.m(0, under), t.m(13.5, under), t.base, low)
    for d in (7.5, 10.5):                               # soffit beams over the lane
        g = t.cara((0, d), (13.5, d), (5, 20))
        g.box(raw, 0, g.width, low-.45, low-.02, -.35, 0, t.near, True)

    # Plain sides. The north-west wall hangs over the lane and meets the ground further back.
    w = t.lado(L, 4, True)
    white = ('Concrete', 'c6c5c0')
    w.quad(white, 0, w.width, low, deck-.25)
    w.quad(white, under, w.width, t.base, low)
    w.part.face(white, *[w.at(u, v) for u, v in ((under-3.2, low), (under, low), (under, t.suelo(0, under)+.6))])
    juntas(w, ('Concrete', 'adaba5'), 0, w.width, low, deck, 1.4)
    for k in (1, 2, 3):
        g = t.lado(L, k)
        g.quad(raw, 0, g.width, low if k == 1 else t.base, deck)
        if k == 1:
            g.quad(raw, 8, g.width, t.base, low)
    t.plano(ROOF, [t.m(*p) for p in L], deck-.25)
    t.pretil(raw, [t.m(*p) for p in L], deck-.25, .25, .3, t.mid)
    caseta(t, WHITE, ('Concrete', '4f4a49'), 15.75, 18.0, 1.9, 5.2, deck-.25, 2.3, .65, .25)

    # Shaft.
    ys, top = pisos(32.25, 86.6, 18), 87.2
    win = dict(cols=3, sill=.95, head=.42, r=.25, glass=dark, blinds=.42, part='far', frame=('Metal', 'b9bcbd'))
    done = []

    def brown_strip(f, a, b, d=.0, up=87.7, y0=deck-.25):
        f.box(brown, a, b, y0, up, -.35, d+.12, f.part, True)
        f.near.face(('Concrete', '7c665e'), *[f.at(u, v, d+.14) for u, v in ((b-.05, y0), (b-.12, y0), (b-.12, up), (b-.05, up))])

    def ledges(f, u0, u1, ac=()):
        for v in ys[1:-1]:
            f.box(band, u0, u1, v-.42, v-.3, 0, .1, f.near)
            f.box(band, u0, u1, v+.87, v+.95, 0, .07, f.near)
            f.quad(('Concrete', 'bdb3ab'), u0, u1, v-.02, v+.01, .02, f.near)
        for u, rate in ac:
            aires(f, u, [v-.28 for v in ys[1:-1]], .1, rate)

    f = cara(t, S, 1, ys, top, band, [('v', .55, 5.0, win)], deck-.25)          # north-east front, bay at the corner
    f.box(brown, -.08, .38, deck-.25, top, -.3, .1, f.part, True)
    brown_strip(f, 5.15, f.width)
    ledges(f, .55, 5.0)
    f = cara(t, S, 3, ys, top, band, [('v', 2.45, 5.95, win)], deck-.25)
    brown_strip(f, -.06, 2.3)
    for v in ys[:-1]:                                   # slots of the service column
        f.quad(NIGHT, .45, 1.15, v+1.9, v+2.5, .17, f.mid)
        f.box(brown, .35, 1.25, v+1.78, v+1.9, .12, .26, f.near)
    ledges(f, 2.45, 5.95)
    f = t.lado(S, 2)                                    # short return between the two brown fins
    f.quad(brown, 0, f.width, deck-.25, top)
    f = cara(t, S, 4, ys, top, band, [('v', .1, 1.55, dict(win, cols=1)), ('v', 3.75, 5.75, dict(win, cols=2, r=.5, sill=1.1))], deck-.25)
    brown_strip(f, 1.65, 3.4, .1)
    ledges(f, .1, 1.55, ((.35, .75),))
    t.near.post(('Concrete', 'a8897a'), f.xz(6.2, .14), f.xz(6.2, .14), deck, top, .09, .09, 6, False)
    f = cara(t, S, 5, ys, top, band, (), deck-.25)
    f.puntos(.3, 1.15, ys[:-1], 1.2, 2.25, frame=('Concrete', 'bdb2a9'))
    for v in ys[:-1]:
        f.quad(NIGHT, .3, 1.15, v+.55, v+.8, .06, f.near)
    f = cara(t, S, 7, ys, top, band, [('v', .25, 5.3, dict(win, cols=4))], deck-.25)
    brown_strip(f, 5.45, f.width)
    ledges(f, .25, 5.3, ((.5, .15),))
    f = cara(t, S, 8, ys, top, band, [('v', .1, 1.55, dict(win, cols=1))], deck-.25)
    brown_strip(f, 1.65, 3.4, .1)
    ledges(f, .1, 1.55, ((.35, .5),))
    done += [1, 2, 3, 4, 5, 7, 8]

    f = cara(t, S, 0, ys, top, band, [('v', .75, 6.0, dict(win, cols=4)), ('c', 8.0, 14.1), ('v', 18.45, 22.6, win)], deck-.25, True)
    f.puntos(6.2, 6.75, ys[:-1], 1.0, 2.1)
    f.puntos(15.0, 15.85, ys[:-1], .9, 2.2, frame=('Concrete', 'bdb2a9'))
    f.puntos(15.1, 15.75, ys[:-1], 2.45, 2.75)
    brown_strip(f, 16.4, 18.3)
    edge = ('Concrete', '66564f')
    for u, v, color, d in ((8.0, 8.55, edge, -.45), (8.55, 9.5, brown, -.12), (9.5, 13.0, bare, .12), (13.0, 13.55, edge, -.45), (13.55, 14.1, brown, .0)):
        f.quad(color, u, v, deck-.25, 91.05, d)
    for u, a_, b_, color in ((8.0, 0, -.45, bare), (8.55, -.12, -.45, brown), (9.5, .12, -.12, bare), (13.0, .12, -.45, bare), (13.55, 0, -.45, brown)):
        q = [f.at(u, deck-.25, a_), f.at(u, deck-.25, b_), f.at(u, 91.05, b_), f.at(u, 91.05, a_)]
        f.part.face(color, *(q[::-1] if u in (8.0, 13.0) else q))
    for v in pisos(deck, 91, 7)[1:-1]:                  # pour lines of the blank wall
        f.quad(('Concrete', 'b2a69d'), 9.55, 12.95, v, v+.05, .14, f.near)
    ledges(f, .75, 6.0)
    ledges(f, 18.45, 22.6)
    done.append(0)
    t.cuerpo(band, S, deck-.25, top, done)
    t.plano(ROOF, [t.m(*p) for p in S], 86.6)
    core = Polygon([f.xz(u, d) for u, d in ((8.0, .5), (14.1, .5), (14.1, -8.9), (8.0, -8.9))])
    rim = Polygon([t.m(*p) for p in S]).difference(core)    # the parapet stops at the core
    t.pretil(band, list(rim.exterior.coords)[:-1], 86.6, .6, .2, t.mid)
    for k in done:                                      # cornice line under the parapet
        g = t.lado(S, k, k == 0)
        for u, v in (((0, 7.9), (14.2, g.width)) if k == 0 else () if k in (2, 5) else ((0, g.width),)):
            g.box(band, u, v, 86.35, 86.6, 0, .18, g.near)

    # Core over the blank wall: a wedge, highest at the north-west wall and falling inwards.
    a, b, hi, back, r = 6.9, 14.5, 91.4, 87.5, 9.0
    f.quad(bare, a, 8.0, top, hi)
    f.quad(bare, 14.1, b, top, hi)
    f.box(bare, 8.0, 14.1, 91.05, hi, -.45, .12, f.part, True)
    for u, flip in ((a, 0), (b, 1)):
        q = [f.at(u, 86.6, 0), f.at(u, hi, 0), f.at(u, back, -r), f.at(u, 86.6, -r)]
        f.part.face(bare, *(q if flip else q[::-1]))
    f.part.face(ROOF, f.at(a, back, -r), f.at(b, back, -r), f.at(b, hi, 0), f.at(a, hi, 0))
    f.part.face(bare, f.at(a, 86.6, -r), f.at(b, 86.6, -r), f.at(b, back, -r), f.at(a, back, -r))
    m = f.xz(21.5, -1.2)
    t.near.post(STEEL, m, m, 86.6, 91.0, .05, .02, 5, False)
    patio(t, ('Concrete', 'a3a097'), [(0, 0), (W, 0), (W, shop), (13.5, shop), (13.5, under), (0, under)])
    for u in (.6, 12.2, 24.5):                          # low yellow-topped kerbs of the parking lane
        g = t.cara((u, .4), (u+1.8, .4), (u, 9))
        g.box(('Concrete', 'c9a23c'), 0, 1.8, t.base, t.suelo(u, .4)+.32, -.3, 0, t.near, True)


def centrum():
    """White stepped tower with blue strips over an office block of raw concrete and glass."""
    t = Torre('w383809414', 'P.H. Centrum Tower', 8, 0)
    L, S = t.parte(t.ref), t.parte('w1352628726')
    white, blue, frame = ('Concrete', 'eeeeea'), ('Concrete', '3f5fa6'), ('Concrete', 'dfe0dc')
    raw, green, worn = ('Concrete', 'a5acae'), ('Concrete', '9db0ae'), ('Concrete', 'b9bfc1')
    dark, tint, bar = ('Glass', '38434b'), ('Glass', '66717c'), ('Metal', '4a5258')
    low, roof = 28.75, 47.6
    rows = [29.75+3.5*i for i in range(6)]              # office storeys

    # Office front: two glazed facets between concrete bands, one pilaster, slot and fin at each end.
    f5, f4 = t.lado(L, 5), t.lado(L, 4, True)           # both measured from the middle corner
    for f, end, tip, (g1, ridge, edge), (out, side) in ((f5, L[6], (-.95, 1.5), (1.6, .7, -.5), (.85, 1.05)), (f4, L[4], (-.35, 26.95), (2.75, 1.9, .85), (.5, .35))):
        g1, ridge, edge = f.width-g1, f.width-ridge, f.width-edge       # pilaster: start, ridge, end at the slot
        f.quad(raw, 0, g1, low, rows[0])
        f.quad(raw, 0, g1, rows[-1]-.7, roof+.5)
        f.quad(tint, .05, g1, rows[0], rows[-1]-.7, -.35)
        f.part.face(raw, *[f.at(g1, v, d) for v, d in ((rows[0], -.35), (rows[0], 0), (rows[-1]-.7, 0), (rows[-1]-.7, -.35))])
        f.part.face(raw, *[f.at(u, rows[0], d) for u, d in ((0, -.35), (g1, -.35), (g1, 0), (0, 0))])
        f.part.face(raw, *[f.at(u, rows[-1]-.7, d) for u, d in ((0, 0), (g1, 0), (g1, -.35), (0, -.35))])
        for i, y in enumerate(rows[:-1]):
            if i:
                f.box(raw, 0, g1, y-.7, y, -.35, 0, f.part)
            n = 7
            for k in range(n+1):
                u = g1*k/n
                f.box(bar, max(.06, u-.025), max(.11, u+.025), y, y+2.8, -.35, -.3, f.near, True)
            for k in range(n):
                if scene.rng.random() < .5:
                    f.quad(('Glass', shade(tint[1], scene.rng.choice((.86, .93, 1.07, 1.14)))), g1*k/n+.12, g1*(k+1)/n-.03, y+.05, y+2.72, -.3, f.near)
            f.quad(bar, .1, g1, y, y+.06, -.28, f.near)
            f.quad(bar, .1, g1, y+2.74, y+2.8, -.28, f.near)
        t.prisma(raw, [f.at(u, 0, d)[:2] for u, d in ((g1, .02), (ridge, out), (edge, side), (edge, -.7), (g1, -.7))], low-.1, roof+1.1, foot=True)
        q = mover(L[5], end, edge)                      # shallow slot between pilaster and fin: dark glass, a blue band per storey
        n = (end[1]-L[5][1])/dist(end, L[5]), (L[5][0]-end[0])/dist(end, L[5])
        n = n if n[0] < 0 else (-n[0], -n[1])
        g = t.cara((q[0]+n[0]*side, q[1]+n[1]*side), tip, (10, 15))
        g.quad(dark, -.1, g.width+.1, low, roof+.5, -.35)
        for y in (low+.05, *[r-.85 for r in rows[1:]]):
            g.box(blue, 0, g.width, y, y+.62, -.35, -.15, g.part)
        for y in rows[:-1]:
            g.quad(('Metal', '30363a'), g.width*.42, g.width*.42+.07, y, y+2.65, -.3, g.near)
            g.quad(('Glass', '5d6a75'), g.width*.42+.12, g.width-.1, y+.05, y+2.6, -.32, g.near)
    # Fins: flat slabs that face the street and pass the side walls. Ends read in two or three photos, thickness estimated.
    slabs = ((green, 1.6, [(-.35, 26.95), (-.85, 30.5), (-.35, 30.5), (.15, 26.95)], [(0, 26.97), (-.35, 29.55), (.87, 29.55), (.87, 26.97)]),
             (raw, 1.1, [(-1.6, -1.5), (-.95, 1.5), (-.45, 1.5), (-1.1, -1.5)], [(-.8, .03), (-.6, 1.48), (.97, 1.48), (.97, .03)]))
    for color, h, slab, fill in slabs:
        bloque(t, color, slab, low-.1, roof+h, foot=True)
        bloque(t, raw, fill, low-.05, roof+.5, foot=True)
        f = t.cara(slab[0], slab[1], (10, 15))
        for y in (33.4, 38.7, 44.0):
            f.quad(('Concrete', '87999a'), .04, f.width-.04, y, y+.04, .02, f.near)
        for _ in range(3):
            u = scene.rng.uniform(.3, 2.8)
            f.quad(('Concrete', 'bccac8'), u, u+.07, roof-scene.rng.uniform(3, 9), roof+1.0, .02, f.near)

    # South-east side: five open bays with coolers, loose windows, slots, then plain.
    e = t.lado(L, 1, True)
    wall = ('Concrete', 'd4d9d8')
    bay, small = (.95, 6.4), [(8.9, 9.9, 41.6, 44.0), (8.9, 9.9, 45.0, 47.1), (11.6, 13.2, 37.9, 39.5), (14.0, 14.9, 37.9, 39.5)]
    slots = [(20.6, 23.6, y, y+.75) for y in (34.4, 36.2, 38.0, 39.8, 41.6)]+[(27, 30.6, y, y+1.2) for y in (39.4, 43.0)]
    holes = [(*bay, r+.25, r+2.85) for r in rows[:-1]]+small+slots
    e.wall(wall, .85, e.width, low, roof+.5, holes, 0, .45, part=e.part)
    e.quad(wall, 8, e.width, t.base, low)
    for a, b, lo, hi in holes[:5]:
        e.quad(('Concrete', '8799a3'), a, b, lo, hi, -.45)
        e.quad(NIGHT, a+.15, a+.85, lo+.7, hi-.15, -.4, e.mid)          # narrow window next to the fin
        e.quad(('Glass', '5b6a72'), a+2.6, a+3.8, lo+.9, hi-.2, -.4, e.mid)
        for u in (a+2.6, a+3.18, a+3.74, a+.15, a+.79):
            e.quad(FRAME, u, u+.06, lo+.7 if u < a+2.5 else lo+.9, hi-.2, -.37, e.near)
        aires(e, a+.3, [lo+.08], -.4, .6)
        aires(e, a+2.7, [lo+.1], -.4, .6)
    for a, b, lo, hi in holes[5:]:
        e.quad(NIGHT, a, b, lo, hi, -.45)
        e.quad(('Metal', '6c7374'), a, b, (lo+hi)/2, (lo+hi)/2+.06, -.4, e.near)
    for _ in range(9):                                  # rain marks under the parapet
        u = scene.rng.uniform(9, 26)
        e.quad(('Concrete', 'bcc2c1'), u, u+scene.rng.uniform(.1, .5), roof-scene.rng.uniform(2, 7), roof+.5, .02, e.near)

    # North-west side over the deck of the neighbour: patched plaster, two slots, a long opening.
    w = t.lado(L, 8)
    cuts = [(1.25, 2.15, 37.2, 39.6), (1.25, 2.15, 41.2, 45.2), (2.9, 5.4, 36.0, 37.7)]
    w.wall(raw, .95, w.width, low, roof+.5, cuts, 0, .4, part=w.part)
    w.quad(raw, 8, w.width, t.base, low)
    for a, b, lo, hi in cuts:
        w.quad(NIGHT, a, b, lo, hi, -.4)
        w.quad(FRAME, a, b, lo+(hi-lo)*.5, lo+(hi-lo)*.5+.06, -.35, w.near)
    w.box(raw, 1.0, 6.4, 38.05, 38.35, 0, .6, w.mid)    # ledge over the long opening
    aires(w, 1.3, [43.3], -.3)
    for a, b, lo, hi in ((6.6, 9.0, 42.8, 45.6), (9.4, 14.2, 40.3, 43.4), (11, 15.6, 44.1, 46.2), (3, 5.2, 43.5, 46.5), (5.6, 8.4, 39.4, 41.7), (17, 22, 45, 47), (21, 24, 41.5, 43.8), (16.5, 20, 41, 44.6), (7, 10.4, 35.4, 38.1)):
        y, m = lo, scene.rng.randint(6, 9)              # lighter repaired plaster: uneven strips that lie on each other
        for i in range(m):
            z = lo+(hi-lo)*(i+1)/m
            w.quad(worn, a+scene.rng.uniform(0, .3)*(b-a), b-scene.rng.uniform(0, .3)*(b-a), y, z, .02, w.near)
            y = z
    r = t.lado(L, 0)
    r.quad(raw, 0, r.width, t.base, roof+.5)

    # Open ground floor.
    p8, p1 = mover(L[8], L[0], 8), mover(L[2], L[1], 8)
    edge = [*L[:3], (-.6, 27.93), *L[4:7], (-.9, 1.59), L[8]]          # outline with the two fins as built
    floor = [edge[8], *edge[3:8][::-1], edge[2], p1, p8]
    t.plano(('Concrete', 'c5bfb0'), [t.m(*p) for p in floor], low, False)
    f = t.cara(p8, p1, (p8[0]+10, 30))
    y = t.suelo(*f_mid(p8, p1))+.05
    f.quad(('Concrete', '6f6761'), 0, f.width, t.base, low)
    n = 6
    for i in range(n):
        a, b = f.width*i/n+.5, f.width*(i+1)/n-.1
        vidriera(f, a, b, y, y+2.7, .05, step=1.2, rows=(2.1,), part=f.mid, frame=('Metal', '7c8080'))
        f.box(('Concrete', '8d4038') if i in (2, 3) else ('Concrete', '5e5853'), a, b, y+2.75, y+3.35, 0, .25, f.near)
    for i in range(n+1):
        u = min(f.width-.5, f.width*i/n)
        f.box(('Concrete', '7d6a62'), u, u+.5, t.base, low, 1.6, 2.1, f.mid, True)
    patio(t, ('Concrete', 'b0aca0'), floor)

    # Podium roof, low slab under the tower, flat cover behind the office parapet.
    t.plano(ROOF, [t.m(*p) for p in edge], roof)
    cover = Polygon([L[6], L[5], L[4]]+[mover(L[4], L[1], 5), mover(L[6], L[0], 5)]).buffer(-1.4, join_style='mitre')
    cover = max(polygons(cover), key=lambda g: g.area)
    bloque(t, ('Concrete', 'b9b09a'), list(cover.exterior.coords)[:-1], roof+1.75, roof+1.95, part=t.mid, foot=True)
    for p in list(cover.exterior.coords)[:-1]:
        q = t.m(*mover(p, cover.centroid.coords[0], .4))
        t.near.post(STEEL, q, q, roof, roof+1.75, .06, .06, 5, False)
    for k, (a, b) in ((2, (0, 10.2)), (4, (0, 7.5))):
        f = t.lado(S, k)
        f.box(raw, a, b, roof, roof+.9, 0, 1.0, f.mid)
        baranda(f, a+.1, b-.1, roof+.9, .95, h=.95, lines=3, step=1.6)

    # Tower.
    ys, top = pisos(48.95, 75.35, 9), 76.15
    y0 = roof
    w3 = dict(cols=3, sill=.85, head=.5, r=.3, glass=dark, frame=FRAME, part='far', blinds=.35)
    w2, w1 = dict(w3, cols=2), dict(w3, cols=1)
    open_ = dict(depth=1.4, back=('Concrete', '85857f'), h=.95, under=.3, door=(.08, .92), glass=dark, part='far')
    done = []

    def face(k, bays, back=False, ac=(), slabs=(), strip=()):
        f = cara(t, S, k, ys, top, white, bays, y0, back)
        for a, b in strip:
            f.quad(blue, a, b, y0, top-.05, .05, f.part)
            f.box(white, a-.06, a, y0, top, 0, .1, f.near)
            f.box(white, b, b+.06, y0, top, 0, .1, f.near)
        for kind, a, b, _ in bays:                      # raised jambs and sills around the window columns
            if kind == 'v':
                for u in (a-.14, b):
                    f.box(white, u, u+.14, ys[0], ys[-1], 0, .12, f.near)
                for v in ys[:-1]:
                    f.box(white, a, b, v+.78, v+.86, 0, .1, f.near)
        for a, b in slabs:                              # thin slab ends under the windows, room for a cooler
            for v in ys[1:-1]:
                f.box(frame, a, b, v-.12, v, 0, .42, f.mid)
        for u, rate in ac:
            aires(f, u, [v+.02 for v in ys[1:-1]], 0, rate)
        done.append(k)
        return f

    for k in (5, 21):
        face(k, (), strip=((.1, 2.2 if k == 5 else 2.7),))
    face(6, [('v', .45, 2.5, w2)], slabs=((.2, 2.9),), ac=((.5, .35),))
    face(20, [('v', .45, 2.5, w2)], slabs=((.2, 2.9),), ac=((.5, .3),))
    face(7, [('v', .4, 3.7, w3)], slabs=((0, 4.0),), ac=((2.6, .35),))
    face(19, [('v', .4, 3.8, w3)], slabs=((0, 4.1),), ac=((2.6, .3),))
    for k in (8, 10, 16, 18):                           # blank walls with fine slab lines
        f = face(k, ())
        juntas(f, ('Concrete', 'd5d6d2'), 0, f.width, ys[0], ys[-1], ys[1]-ys[0])
    face(9, [('v', .6, 2.7, w2)], slabs=((.4, 2.9),), ac=((1.5, .6),))
    face(17, [('v', .5, 2.5, w2)], slabs=((.3, 2.7),), ac=((1.4, .5),))
    # North-west side: open bay and bay with pale parapets, then the set-back half with one more blue strip.
    f = face(4, [('v', .35, 3.0, dict(w2, sill=.35, r=1.2)), ('h', 3.25, 7.2, open_)], True)
    for v in ys[:-1]:
        baranda(f, .4, 2.95, v+.35, -.08, RAIL, .7, 3, .8)
    f = face(2, [('v', 2.95, 4.2, dict(w1, r=.8)), ('v', 4.6, 9.4, dict(w3, cols=4))], True, slabs=((4.5, 9.6),), ac=((5.0, .4), (7.9, .25)), strip=((1.4, 2.7),))
    face(1, ())
    f = face(0, [('v', .6, 3.2, w2), ('v', 4.0, 5.3, w1)], True, slabs=((.5, 5.5),), ac=((1.4, .35), (4.1, .35)))
    # South-east side.
    f = face(22, [('v', .35, 2.85, dict(w2, r=.5)), ('h', 3.15, 7.25, open_)], ac=((.8, .35),))
    f = face(24, [('h', .75, 4.9, dict(open_, h=1.25, depth=1.1, door=(.1, .5)))], strip=((.06, .6),))
    f.puntos(6.4, 7.1, ys[:-1], 1.25, 1.85, ledge=frame)
    for v in ys[1:]:
        f.box(frame, 4.95, 10.1, v-.16, v, 0, .2, f.mid)
    f = face(26, [('h', .45, 5.0, dict(open_, h=1.15)), ('v', 5.7, 8.1, dict(w2, r=.5))], ac=((6.2, .3),))
    t.cuerpo(white, S, y0, top, done)
    t.plano(ROOF, [t.m(*p) for p in S], ys[-1])
    t.pretil(white, [t.m(*p) for p in S], ys[-1], .8, .25, t.mid)

    # Roof box: blank streaked wall whose top rises to the north-east.
    f = t.lado(S, 24)
    a, b, d0, d1, lo, hi = .35, 5.9, -1.0, -4.3, 84.7, 86.0
    f.part.face(white, *[f.at(u, v, d0) for u, v in ((b, ys[-1]), (a, ys[-1]), (a, hi), (b, lo))])
    f.part.face(white, *[f.at(u, v, d1) for u, v in ((a, ys[-1]), (b, ys[-1]), (b, lo), (a, hi))])
    f.part.face(white, f.at(a, ys[-1], d0), f.at(a, ys[-1], d1), f.at(a, hi, d1), f.at(a, hi, d0))
    f.part.face(white, f.at(b, ys[-1], d1), f.at(b, ys[-1], d0), f.at(b, lo, d0), f.at(b, lo, d1))
    f.part.face(ROOF, f.at(a, hi, d1), f.at(b, lo, d1), f.at(b, lo, d0), f.at(a, hi, d0))
    for _ in range(8):
        u = scene.rng.uniform(a+.2, b-.5)
        f.quad(('Concrete', 'cfcabd'), u, u+scene.rng.uniform(.08, .3), lo-scene.rng.uniform(2, 7), lo-.1, d0+.02, f.near)
    f.quad(NIGHT, a+.35, a+.85, hi-1.3, hi-.75, d0+.05, f.near)


def f_mid(p, q):
    return (p[0]+q[0])/2, (p[1]+q[1])/2


def hilton():
    """Hotel slab with two white window panels and a recessed terracotta one, on a three-storey base with a stone porch."""
    t = Torre('w383833366', 'Hilton Garden Inn', 1, 4)
    W, D = t.w, 33.34
    beige, sand, clay, white = ('Concrete', 'd3b58c'), ('Concrete', 'b99a70'), ('Concrete', 'a5553a'), ('Concrete', 'f1efe8')
    cap, stone, mauve, grey = ('Concrete', 'e9e4da'), ('Concrete', 'a8947a'), ('Concrete', '9c7565'), ('Concrete', 'c9c6bf')
    strip, pane, bronze = ('Concrete', 'b8a78f'), ('Glass', '66777f'), ('Concrete', '5d4337')
    base_top, roof = 41.25, 79.65
    ys = pisos(base_top, roof, 12)
    a0, a1, d0, d1 = .5, 21.85, .9, D-.6                # tower body inside the base

    def ventanas(f, u0, u1, rows, wall, d=0, r=.2, cols=2, lo=1.0, hi=2.65, part=None):
        """Single openings drawn as one recess per column; the wall between them comes back at every distance."""
        f.quad(pane, u0, u1, rows[0], rows[-1], d-r)
        f.jambas(wall, u0, u1, rows[0], rows[-1], r, d)
        for i, y in enumerate(rows):
            a = y if i == 0 else y-(ys[1]-ys[0]-hi)
            b = y if i == len(rows)-1 else y+lo
            f.quad(wall, u0, u1, a, b, d, part or f.part)
            if 0 < i:
                f.near.face(wall, f.at(u1, a, d-r), f.at(u0, a, d-r), f.at(u0, a, d), f.at(u1, a, d))
            if i < len(rows)-1:
                f.near.face(wall, f.at(u0, b, d-r), f.at(u1, b, d-r), f.at(u1, b, d), f.at(u0, b, d))
                f.box(grey, u0-.06, u1+.06, b-.08, b, d, d+.07, f.near)
                e = y+hi
                for k in range(cols+1):
                    u = min(u1-.06, max(u0, u0+(u1-u0)*k/cols-.03))
                    f.quad(FRAME, u, u+.06, b, e, d-r+.1, f.near)
                for v in (b, e-.06):
                    f.quad(FRAME, u0, u1, v, v+.06, d-r+.105, f.near)
                if scene.rng.random() < .45:
                    f.quad(('Glass', shade(pane[1], scene.rng.choice((.75, 1.25, 1.55)))), u0+.06, (u0+u1)/2-.03, b+.06, e-.06, d-r+.05, f.near)

    # Tower front.
    f = t.cara((a0, d0), (a1, d0), (10, 15))
    o = a0
    top = roof+.55
    red = (7.35, 13.65)
    cols = [(1.25, 2.75), (3.9, 5.4), (15.7, 17.2), (18.7, 20.2)]
    f.fachada(base_top, top, white, [(u-o, v-o) for u, v in cols]+[(red[0]-o-1.0, red[1]-o+1.15)])
    for u, v in cols:
        ventanas(f, u-o, v-o, ys, white)
        f.quad(white, u-o, v-o, roof, top)
    for u, v in ((a0-.03, 1.0), (6.35, red[0]), (red[1], 14.8), (21.2, a1+.03)):
        f.box(beige, u-o, v-o, base_top, 81.6 if u < 7 else 80.8 if u > 20 else 75.9, -.3 if u < 1 or u > 20 else 0, .16, f.part, True)
    for u, v, h in ((1.0, 6.35, 81.45), (14.8, 21.2, 80.65)):           # tall parapets; the left one is higher
        f.box(white, u-o, v-o, top, h, -.35, 0, f.part)
    bloque(t, beige, [(a0, d0+.3), (1.0, d0+.3), (1.0, d0+.75), (a0, d0+.75)], top, 81.6, beige)
    g = t.cara((red[0], d0+1.3), (red[1], d0+1.3), (10, 15))
    reds = ys
    c2 = [(.65, 2.1), (4.25, 5.7)]
    g.fachada(base_top, 75.9, clay, c2)
    for u, v in c2:
        ventanas(g, u, v, reds[:-1], clay)
        g.quad(clay, u, v, reds[-2], 75.9)
    f.jambas(('Concrete', '7d4331'), red[0]-o, red[1]-o, base_top, 75.9, 1.3)
    # Deep dark hood over the red panel, with a railed terrace on it.
    u0, u1 = 6.95-o, 15.1-o
    f.box(bronze, u0, u1, 75.9, 76.7, -1.3, 2.1, f.part, True)
    f.box(beige, u0-.15, u1+.15, 76.7, 77.45, -1.3, 2.3, f.part, True)
    for k in range(1, 9):
        u = u0+(u1-u0)*k/9
        f.near.face(('Concrete', '4a342b'), *[f.at(v, 75.88, d) for v, d in ((u, 2.1), (u+.08, 2.1), (u+.08, -1.25), (u, -1.25))])
    baranda(f, u0, u1, 77.45, 2.15, FRAME, 1.0, 4, 1.1)
    f.quad(clay, 6.35-o, 14.8-o, 77.45, top, -1.3)
    f.quad(pane, 7.6-o, 13.4-o, 77.6, 79.3, -1.24, f.mid)
    f.jambas(white, 6.35-o, 14.8-o, 77.45, top, 1.3)
    t.plano(ROOF, [t.m(*p) for p in ((6.35, d0), (14.8, d0), (14.8, d0+1.3), (6.35, d0+1.3))], top-.02, True, t.near)

    # West side: tan strips on a pale wall and two window columns.
    w = t.cara((a0, d0), (a0, d1), (10, 15))
    wins = [(13.3, 14.6), (16.5, 17.8)]
    w.fachada(base_top, top, white, wins)
    for u, v in wins:
        ventanas(w, u, v, ys, white)
        w.quad(white, u, v, roof, top)
    for u, v in ((0, .75), (2.9, 3.9), (6.6, 7.6), (10.2, 12.0), (18.9, 20.1), (22.3, 23.3), (25.8, 26.8), (w.width-1.1, w.width)):
        w.box(strip, u, v, base_top, top, 0, .14, w.part, True)
    for u in (4.9, 8.9, 21.2, 24.5, 28.6):
        w.quad(('Concrete', 'd9d6ce'), u, u+.05, base_top, top, .02, w.near)
    # Rear: pale wall with the three window columns seen from the side street; east side next to the neighbour, plain.
    n = t.cara((a0, d1), (a1, d1), (10, 15))
    wins = [(2.2, 3.6), (5.0, 6.4), (8.2, 9.6)]
    n.fachada(base_top, top, white, wins)
    for u, v in wins:
        ventanas(n, u, v, ys, white)
        n.quad(white, u, v, roof, top)
    n.box(strip, 0, 1.2, base_top, top, 0, .14, n.part, True)
    e = t.cara((a1, d0), (a1, d1), (10, 15))
    e.quad(beige, 0, e.width, base_top, roof)
    ring = [(a0, d0), (a1, d0), (a1, d1), (a0, d1)]
    t.plano(ROOF, [t.m(*p) for p in ((a0, d0+1.3), (a1, d0+1.3), (a1, d1), (a0, d1))], roof)
    t.pretil(white, [t.m(*p) for p in ((a0, d0+1.31), (a1, d0+1.31), (a1, d1), (a0, d1))], roof, .55, .2, t.near)

    # Roof box behind the left half, lower box beside it, tanks at the rear.
    bloque(t, white, [(1.2, 6.2), (13.6, 6.2), (13.6, 14.4), (1.2, 14.4)], roof, 84.9)
    pretiles(t, [(1.2, 6.2), (13.6, 6.2), (13.6, 14.4), (1.2, 14.4)], 84.9, white, .35)
    for u, d in ((2.2, 20), (2.4, 22.2), (2.2, 26), (4.5, 25)):
        c = t.m(u, d)
        t.mid.post(('Metal', '4b5152'), c, c, roof, roof+1.7, .75, .75, 9, False)

    # Base: ribbed beige fields between terracotta pilasters, blank sign panel, hooded windows.
    b = t.cara((0, 0), (W, 0), (10, 15))
    piers = ((-.03, .95), (7.25, 8.2), (15.35, 16.3), (W-1.0, W+.03))
    b.quad(beige, 0, W, t.base, base_top)
    for u, v in piers:
        b.box(clay, u, v, t.base, 42.1, -.5, .22, b.part, True)
        b.box(cap, u-.14, v+.14, 42.1, 42.45, -.64, .38, b.mid, True)
    b.box(white, 8.2, 15.35, 36.0, 42.25, -.3, .12, b.part, True)
    for u, v in ((.95, 7.25), (16.3, W-1.0)):
        juntas(b, ('Concrete', 'b8986c'), u, v, 32.0, base_top-.1, .42)
        c = (u+v)/2
        b.quad(('Glass', '85745c'), c-2.1, c+2.1, 33.1, 36.2, .05, b.mid)
        for k in range(5):
            b.quad(('Metal', '8f7f68'), c-2.1+4.14*k/4, c-2.04+4.14*k/4, 33.1, 36.2, .09, b.near)
        b.quad(beige, c-.45, c+.45, 33.1, 36.2, .1, b.mid)
        toldo(b, sand, c-2.35, c+2.35, 37.9, 35.9, .05, 1.1, b.mid)
        for s in (c-2.35, c+2.35):
            q = [b.at(s, 37.9, .05), b.at(s, 35.9, 1.1), b.at(s, 35.6, 1.1), b.at(s, 35.6, .05)]
            b.near.face(sand, *q)
            b.near.face(sand, *q[::-1])
        baranda(b, u, v, base_top, 0, RAIL, 1.0, 2, .28)
    # West base: fields of beige and terracotta, blue awnings over slit windows, service door.
    s = t.cara((0, 0), (0, D), (10, 15))
    s.quad(beige, 0, s.width, t.base, base_top)
    for u, v in ((-.03, .95), (10.2, 11.2), (15.6, 16.6), (D-1.5, D+.03)):
        s.box(beige if u > 30 else clay, u, v, t.base, 42.1, -.5, .22 if u < 30 else .03, s.part, True)
        s.box(cap, u-.14, v+.14, 42.1, 42.45, -.64, .38, s.mid, True)
    s.quad(clay, 11.2, 15.6, t.base, base_top, .05, s.part)
    for u, v in ((.95, 10.2), (16.6, D-1.5)):
        juntas(s, ('Concrete', 'b8986c'), u, v, 29.0, base_top-.1, .42)
        baranda(s, u, v, base_top, 0, RAIL, 1.0, 2, .28)
    for c, y, lo in ((5.5, 35.4, 28.6), (11.9, 36.6, 32.5), (14.4, 36.6, 32.5), (26.8, 35.4, 29.2)):
        s.quad(NIGHT, c-.45, c+.45, lo, y, .08, s.mid)
        s.quad(FRAME, c-.03, c+.03, lo, y, .12, s.near)
        for z in (lo, (lo+y)/2):
            s.quad(FRAME, c-.45, c+.45, z, z+.06, .12, s.near)
        navy = ('Concrete', '35476e')
        toldo(s, navy, c-.95, c+.95, y+1.1, y-1.2, .08, 1.3, s.mid)
        for z in (c-.95, c+.95):                        # closed sides of the awning
            q = [s.at(z, y+1.1, .08), s.at(z, y-1.2, 1.3), s.at(z, y-1.2, .08)]
            s.near.face(navy, *q)
            s.near.face(navy, *q[::-1])
    g = t.suelo(0, 29)
    s.quad(('Metal', '4c4f50'), 27.0, 32.0, t.base, g+3.1, .05, s.mid)
    for k in range(1, 12):
        s.quad(('Metal', '6a6e6f'), 27.0, 32.0, g+.27*k, g+.27*k+.04, .08, s.near)
    # North base: terracotta corner with a slatted vent, beige field with two dark windows over a terracotta foot.
    r = t.cara((0, D), (W, D), (10, 15))
    r.quad(beige, 0, W, t.base, base_top)
    r.box(clay, -.03, 3.3, t.base, base_top+.02, -.3, .3, r.part, True)
    r.box(('Concrete', '8a4a3a'), 3.3, 3.62, t.base, 39.6, 0, .42, r.mid, True)
    r.quad(('Concrete', '8a4a3a'), 3.62, W, t.base, 32.6, .05, r.part)
    for u, v, lo, hi in ((4.6, 6.2, 36.0, 40.2), (4.9, 6.3, 32.7, 34.8)):
        r.quad(NIGHT, u, v, lo, hi, .06, r.mid)
        for a, b, c, d in ((u, u+.07, lo, hi), (v-.07, v, lo, hi), (u, v, lo, lo+.07), (u, v, hi-.07, hi), ((u+v)/2-.03, (u+v)/2+.03, lo, hi)):
            r.box(('Metal', '55504a'), a, b, c, d, .06, .12, r.near, True)
    r.quad(NIGHT, .25, 2.9, 27.6, 31.4, .33, r.mid)
    for k in range(13):
        r.box(('Metal', 'cfcac0'), .25, 2.9, 27.62+.295*k, 27.77+.295*k, .33, .4, r.near)
    for u in (.2, 1.52, 2.85):
        r.box(('Metal', 'b9b4aa'), u, u+.1, 27.55, 31.45, .33, .43, r.near, True)
    x = t.cara((W, 0), (W, D), (10, 15))
    x.quad(beige, 0, x.width, t.base, base_top)
    t.plano(ROOF, [t.m(*p) for p in ((0, 0), (W, 0), (W, D), (0, D))], base_top)

    # Stone porch on its mapped strip, open in the middle under the glazed room.
    P, ph, mid = 6.86, 31.85, (8.1, 16.2)
    for u, v in ((0, mid[0]), (mid[1], W)):
        k = t.cara((u, -P), (v, -P), (u+1, 5))
        w_ = k.width
        opens = [(.9+i*(w_-1.2)/3, .9+i*(w_-1.2)/3+(w_-1.2)/3-.55, 26.0, 29.0) for i in range(3)]
        k.wall(stone, 0, w_, t.base, ph, opens, 0, .3, part=k.part)
        for p, q, lo, hi in opens:
            k.quad(('Glass', '3f4f48'), p, q, lo, hi, -.3)
            for i in range(3):
                z = p+(q-p-.07)*i/2
                k.quad(('Metal', 'd8d2c0'), z, z+.07, lo, hi, -.24, k.near)
            k.quad(('Metal', 'd8d2c0'), p, q, hi-.5, hi-.44, -.235, k.near)
        toldo(k, sand, .7, w_-.3, 30.1, 29.15, .03, .95, k.mid)
        for z in (.7, (.4+w_)/2, w_-.3):
            q = [k.at(z, 30.1, .03), k.at(z, 29.15, .95), k.at(z, 28.9, .95), k.at(z, 28.9, .03)]
            k.near.face(sand, *q)
            k.near.face(sand, *q[::-1])
        rng = Random(31+round(u))
        y = t.suelo(u, -P)
        while y < ph-.25:                               # coursed stone: blocks of two tones
            z = rng.uniform(.05, .5)
            while z < w_-.5:
                q = z+rng.uniform(.35, .85)
                if rng.random() < .42 and not any(p-.05 < q and z < o_+.05 and lo-.25 < y < hi+.05 for p, o_, lo, hi in opens) and q < w_-.03 and not 28.6 < y < 30.2:
                    k.quad(('Concrete', rng.choice(('93806a', 'bba98d', '857662', 'b09a7c'))), z, q, y, y+.19, .02, k.near)
                z = q+.05
            y += .24
        for uu, back in ((u, False), (v, True)):
            c = t.cara((uu, -P), (uu, 0), (u+1 if not back else v-1, -3))
            c.quad(stone, 0, P, t.base, ph)
        t.plano(ROOF, [t.m(*p) for p in ((u, -P), (v, -P), (v, 0), (u, 0))], ph)
    m0, m1 = mid
    d = t.cara((m0, -3.2), (m1, -3.2), (10, 5))         # entrance wall in the shade
    d.quad(mauve, 0, d.width, t.base, 31.0)
    y = t.suelo(12, -3.2)+.1
    vidriera(d, 2.0, 6.1, y, y+3.0, .05, step=1.0, rows=(2.2,), part=d.mid, frame=('Metal', '5d5148'))
    # Glazed room over the entrance, with its wide flat roof; the white canopy reaches over the drive.
    bu0, bu1, bd = 9.2, 15.0, -5.4
    bloque(t, mauve, [(m0, bd), (m1, bd), (m1, 0), (m0, 0)], 30.6, 33.0, foot=True)
    bloque(t, ('Glass', '4d7385'), [(bu0, bd), (bu1, bd), (bu1, 0), (bu0, 0)], 33.0, 35.35)
    for p, q, ref in (((bu0, bd), (bu1, bd), (12, 5)), ((bu0, bd), (bu0, 0), (12, -2)), ((bu1, bd), (bu1, 0), (12, -2))):
        k = t.cara(p, q, ref)
        n_ = round(k.width/1.15)
        for i in range(n_+1):
            z = (k.width-.09)*i/n_
            k.box(('Metal', 'cbb99b'), z, z+.09, 33.0, 35.35, 0, .08, k.near, True)
        for v in (33.0, 34.55, 35.25):
            k.quad(('Metal', 'cbb99b'), 0, k.width, v, v+.09, .09, k.near)
    bloque(t, ('Concrete', 'b59a86'), [(bu0-1.3, bd-1.3), (bu1+1.3, bd-1.3), (bu1+1.3, .0), (bu0-1.3, .0)], 35.35, 36.05, foot=True)
    bloque(t, cap, [(8.4, -12.4), (16.4, -12.4), (16.4, bd+.02), (8.4, bd+.02)], 29.75, 30.45, foot=True)
    for u in (9.0, 15.5):
        for z0 in (-9.5,):
            t.near.tube(FRAME, [(*t.m(u, bd), 32.3), (*t.m(u, z0), 30.45)], .05)
    for u in (8.7, 15.7):                               # piers under the inner edge of the canopy
        k = t.cara((u, bd-.6), (u+.6, bd-.6), (u, 0))
        k.box(mauve, 0, .6, t.base, 29.75, -.6, 0, t.mid, True)

    # Lot in front. The mapped drive (4 m wide, centre line at d -12.3 to -11.5) stays free; the map draws it.
    # Wall, hedge and palms follow the avenue, between the drive and the kerb.
    patio(t, ('Concrete', 'b5ad9f'), [(0, -10.15), (W, -9.35), (W, -P), (m1, -P), (m1, -3.2), (m0, -3.2), (m0, -P), (0, -P)])
    for z in (-9.3, -8.1):
        k = t.cara((1.5, z), (8.0, z), (5, 5))
        baranda(k, 0, k.width, t.suelo(4, z)+.1, 0, FRAME, .95, 2, 1.1)
    slope = .3217                                       # the avenue against the front of the hotel
    line = lambda u, off=0: -14.45+slope*(u-19.6)-off
    a, b = .6, 18.4
    patio(t, ('Foliage', '6f7a4a'), [(a, line(a)+.4), (b, line(b)+.4), (b, -13.98), (a, -14.5)])
    patio(t, ('Foliage', '7b9a4c'), [(4.5, line(4.5, 4.0)), (20.2, line(20.2, 4.0)), (20.2, line(20.2, 2.4)), (4.5, line(4.5, 2.4))])
    k = t.cara((a, line(a)), (b, line(b)), (5, 0))      # low stone wall of the planting bed
    y = min(t.suelo(a, line(a)), t.suelo(b, line(b)))
    k.box(stone, 0, k.width, y-.6, y+.85, -.45, 0, k.mid, True)
    rng = Random(77)
    for i in range(80):
        z, v = rng.uniform(.1, k.width-.8), y+.05+.17*rng.randrange(4)
        k.quad(('Concrete', rng.choice(('93806a', 'bba98d', '857662'))), z, z+rng.uniform(.25, .6), v, v+.14, .02, k.near)
    k = t.cara((a, line(a)+.47), (15.4, line(15.4)+.47), (5, 0))
    k.box(('Foliage', '5c4b38', 'plain'), 0, k.width, y-.6, y+.55, -.9, 0, k.mid, True)     # soil behind the wall
    yellow, green, olive = ('6f6a22', '93892c', 'b5a63c', 'cdbf5a'), ('33551f', '456d27', '5a8530', '74a03a'), ('55601f', '76802c', '97993a', 'b0a848')
    for i in range(19):                                 # mixed plants on the planter: clumps and strap leaves
        u = 1.0+i*.78
        x, z = t.m(u, line(u)+rng.uniform(.75, 1.05))
        if i % 4 == 2:
            verde(300+i, flora.spider, t.near, x, z, y+.53, rng.uniform(.55, .75))
        else:
            verde(300+i, arbusto, t.near, x, z, y+.5, rng.uniform(.6, .95), (green, yellow, olive)[i % 3])
    for i in range(6):                                  # low strap leaves at the foot of the wall, beside the pier
        u = 15.7+i*.5
        verde(340+i, flora.spider, t.near, *t.m(u, line(u, .3)), t.suelo(u, line(u, .3)), rng.uniform(.4, .55))
    ends = [t.m(u, line(u, .6)) for u in (a, 15.2)]
    verde(360, flora.hedge, t.near, ends, scene.walk_y, .8, .8, True)
    k = t.cara((a+.1, line(a+.1, .8)), (15.1, line(15.1, .8)), (5, 0))
    yy = min(t.suelo(a, line(a)), t.suelo(15.1, line(15.1)))
    k.box(('Foliage', '456d27'), 0, k.width, yy, yy+.55, -.4, 0, k.mid, True)              # core seen from afar
    for i, (u, h) in enumerate(((6.0, 2.3), (9.2, 2.6), (12.5, 2.2), (15.7, 2.45), (18.6, 2.3))):
        x, z = t.m(u, line(u, 3.1))
        verde(380+i, flora.palm, t.near, t.mid, x, z, t.suelo(u, line(u, 3.1)), height=h, fronds=38, reach=2.15)
    k = t.cara((18.5, line(18.5)), (19.2, line(19.2)), (18, 0))     # stone gate pier with a white cap
    y = t.suelo(18.8, line(18.8))
    k.box(stone, 0, .7, y-.3, y+1.5, -.7, 0, k.mid, True)
    k.box(cap, -.08, .78, y+1.5, y+1.62, -.78, .08, k.mid, True)


def molon():
    """Blue glass tower with a tall cream service shaft, on a stepped cream base."""
    t = Torre('w1360228298', 'P.H. Molon Tower', 0, 5)
    L, S = t.parte(t.ref), t.parte('w1595681178')
    cream, gold, line = ('Concrete', 'e9dfc0'), ('Concrete', 'dcc08a'), ('Concrete', 'c9b582')
    blue, tint, rim = ('Glass', '6199ad'), ('Glass', '528699'), ('Metal', '7d97a6')
    base_top, roof = 38.3, 76.6
    ys = pisos(base_top, roof, 10)
    flank, bump = S[1][1], S[3][1]                      # depths of the glass side and of the service shaft
    x0, x1 = S[3][0], S[4][0]
    W, D = t.w, max(p[1] for p in L)
    left = bump+1.8                                     # the base steps back to the left of the shaft

    # Base: main body to the plane of the shaft, tiers that climb towards it, low strip outside.
    body = [(0, left), (x0, left), (x0, bump), (W, bump), *[L[k] for k in (4, 3, 2, 1)]]
    shape = max(polygons(Polygon(body).buffer(0)), key=lambda g: g.area)
    body = list(shape.exterior.coords)[:-1]
    sw = max(range(len(body)), key=lambda k: -max(body[k][0], body[(k+1) % len(body)][0]))
    for k in range(len(body)):
        g = t.lado(body, k)
        a, b = body[k], body[(k+1) % len(body)]
        if abs(a[0]-x0)+abs(b[0]-x0) < .02:             # the shaded return of the shaft goes on down the base
            g.quad(gold, 0, g.width, t.base, base_top)
        elif k != sw:
            g.quad(cream, 0, g.width, t.base, base_top)
            near_front = min(body[k][1], body[(k+1) % len(body)][1]) < left+.1
            if near_front:
                juntas(g, ('Concrete', 'd8ceb0'), 0, g.width, 23.0, base_top, 1.28)
    t.plano(ROOF, [t.m(*p) for p in body], base_top)
    for u0, u1, d, h in ((0, 3.3, left, 40.1), (3.3, x0, left, 42.6), (x1, x1+4.4, bump, 44.2), (x1+4.4, W-.02, bump, 40.5)):
        back = flank if u1 < W-1 else flank
        bloque(t, cream, [(u0, d), (u1, d), (u1, back), (u0, back)], base_top, h, cream)
        k = t.cara((u0, d), (u1, d), (u0, 30))
        juntas(k, ('Concrete', 'd8ceb0'), 0, k.width, base_top, h, 1.28)
        k.box(cream, 0, k.width, h, h+.12, -.3, .06, k.near, True)
    bloque(t, gold, [(0, 0), (W, 0), (W, bump-.01), (x0, bump-.01), (x0, left-.01), (0, left-.01)], t.base, 22.6, ROOF)

    # South-west end of the base: arched relief, paired windows, louvred panes and two openings below.
    f = t.lado(body, sw)
    if f.at(0, 0)[0] > f.at(f.width, 0)[0]:             # u runs from the west corner to the street corner
        f = t.lado(body, sw, True)
    w = f.width
    g = t.suelo(0, left)
    wins = [(w-2.9, w-1.3, y, round(y+1.7, 3)) for y in (25.6, 29.9, 34.2)]+[(1.2, 2.8, 34.2, 35.9)]
    f.wall(gold, 0, w, t.base, base_top, wins, 0, .25, part=f.part)
    for a, b, lo, hi in wins:
        f.window(a, b, lo, hi, 0, .25, NIGHT, FRAME, 2, 2, .07)
    a, b, lo, hi = 3.4, w-3.5, 21.6, 37.0
    for p, q, r, v in ((a, a+.14, lo, hi-.8), (b-.14, b, lo, hi-.8), (a+.8, b-.8, hi-.14, hi), (a, b, 30.4, 30.52)):
        f.box(line, p, q, r, v, 0, .1, f.mid, True)
    for s, c in ((1, a), (-1, b)):                      # rounded upper corners of the relief
        arc = [(c+s*(.8-.8*cos(pi/2*i/4)), hi-.8+.8*sin(pi/2*i/4)) for i in range(5)]
        for (u, y), (v, z) in zip(arc, arc[1:]):
            q = [(u, y), (v, z), (v+s*.02, z-.14), (u+s*.14, y-.02)]
            f.shape(line, q if s > 0 else q[::-1], .1, f.near)
    f.quad(NIGHT, 5.6, 9.2, 19.6, 21.0, .05, f.mid)
    for i in range(5):
        f.quad(FRAME, 5.6+.885*i, 5.66+.885*i, 19.6, 21.0, .08, f.near)
    for a, b in ((4.8, 7.8), (w-3.6, w-1.0)):
        f.quad(('Metal', '3f4446'), a, b, t.base, g+2.7, .05, f.mid)
        for i in range(1, 9):
            f.quad(('Metal', '62686a'), a, b, g+.3*i, g+.3*i+.04, .08, f.near)
    f.box(line, 0, w, base_top-.35, base_top, 0, .15, f.mid, True)

    # Glass body.
    back = S[7][1]                                      # the street corner is cut off, and a cream end wall stands behind it
    G = [*S[:6], (25.8, S[6][1]), (27.6, 7.7), (27.6, back)]
    for k in (0, 1, 5, 6):
        g = t.lado(G, k)
        cortina(g, 0, g.width, ys, blue, tint, 1.2, frame=rim)
    for k in (0, 1, 5, 7):
        g = t.lado(S, k)
        g.box(('Glass', '7ba6b6') if k in (0, 7) else cream, 0, g.width, roof, roof+1.915, -.3, .12, g.part, True)
        if k in (1, 5):
            g.box(('Concrete', 'd8ceb0'), 0, g.width, roof+1.8, roof+1.93, -.27, .2, g.near, True)
    for (u, d), (v, e) in ((G[6], G[6]), (G[1], G[1])):     # pale posts on the two glass corners
        t.near.post(('Metal', 'dfe4e2'), t.m(u, d), t.m(v, e), base_top, roof, .11, .11, 6, False)
    t.plano(cream, [t.m(*p) for p in (G[6], S[6], (S[6][0], 7.7), G[7])], roof, False)
    bloque(t, cream, [(27.6, 7.4), (S[6][0], 7.4), (S[7][0], back-.1), (27.6, back-.1)], base_top, roof-.03, cream)
    g = t.cara((S[6][0], S[6][1]), (S[7][0], back), (20, 10))
    g.box(cream, 0, g.width, roof, roof+1.9, -.3, .0, g.part, True)
    bloque(t, blue, [(x0-3.5, left+.25), (x0, left+.25), (x0, flank), (x0-3.5, flank)], 42.6, 45.6, tint)
    g = t.cara((x0-3.5, left+.25), (x0, left+.25), (x0, 20))    # low glass box between the tier and the shaft
    g.quad(NIGHT, .6, 1.5, 43.3, 44.3, .05, g.near)
    for i in range(4):
        g.box(rim, 3.44*i/3, 3.44*i/3+.06, 42.6, 45.6, 0, .07, g.near)
    g.box(rim, 0, 3.5, 45.5, 45.62, 0, .09, g.near)
    f = t.lado(S, 0)
    f.quad(('Glass', '1f2a33'), 2.1, 7.7, 75.0, 76.45, .06, f.mid)        # dark opening under the rim
    for i in range(6):
        u = 2.1+5.45*i/5
        f.quad(rim, u, u+.14, 75.0, 76.45, .09, f.near)
    u = f.width-1.55                                    # blade that rises over the rim
    for _ in (0,):
        q0 = [f.at(v, 76.3, d) for v, d in ((u-.3, -.1), (u+.4, -.1), (u+.4, .45), (u-.3, .45))]
        q1 = [f.at(v, 80.0, d) for v, d in ((u-.1, -.1), (u+.4, -.1), (u+.4, .6), (u-.1, .6))]
        q2 = [f.at(v, 81.2, d) for v, d in ((u+.05, -.1), (u+.35, -.1), (u+.35, .12), (u+.05, .12))]
        taco(t.mid, gold, q0, q1)
        taco(t.mid, gold, q1, q2, False)
    for k, a, b in ((1, 1.0, 2.5),):                    # dark pane in the top storey, seen from the east
        g = t.lado(S, k)
        g.quad(NIGHT, a, b, 74.2, 75.7, .06, g.near)
    f.quad(NIGHT, 5.8, 8.4, 61.9, 63.3, .12, f.mid)     # one dark pane at mid-height
    f.quad(rim, 7.07, 7.13, 61.9, 63.3, .14, f.near)
    g = t.lado(S, 7)                                    # north-west side: glass with one tan strip, seen from far off
    if dist(g.at(0, 0)[:2], t.m(*S[7])) > 1:            # u runs from the north corner
        g = t.lado(S, 7, True)
    a, b = 12.8, 15.7
    cortina(g, 0, a, ys, blue, tint, 1.2, frame=rim)
    cortina(g, b, g.width, ys, blue, tint, 1.2, frame=rim)
    tan, brown = ('Concrete', 'a58870'), ('Concrete', '6b4a40')
    g.box(tan, a, b, base_top, 76.2, 0, 1.2, g.part, True)          # pier; 1.2 m out, from its edge in one photo
    g.quad(brown, a+.05, a+.75, base_top, 76.15, 1.22)
    t.plano(ROOF, [t.m(*p) for p in S], roof)
    t.pretil(cream, [t.m(*p) for k, p in enumerate(S) if k not in (3, 4)], roof, 1.9, .25, t.near)

    # Service shaft: a closed cream box with one window column.
    crown, rear = 82.4, 9.7                             # 3.9 over the glass rim; the rear edge was read in one photo
    box_ = [(x0, bump), (x1, bump), (x1, rear), (x0, rear)]
    f = t.cara((x0, bump), (x1, bump), (x0+1, 20))
    wins = [(.75, 1.75, round(42.5+3.62*i, 3), round(43.55+3.62*i, 3)) for i in range(10)]
    f.wall(cream, 0, f.width, base_top, crown, wins, 0, .25, part=f.part)
    for a, b, lo, hi in wins:
        f.quad(NIGHT, a, b, lo, hi, -.25, f.part)
        f.quad(FRAME, (a+b)/2-.03, (a+b)/2+.03, lo, hi, -.2, f.near)
        f.box(line, a-.06, b+.06, lo-.08, lo, 0, .08, f.near)
    for k in (1, 3):
        g = t.lado(box_, k)
        g.quad(gold if k == 3 else cream, 0, g.width, base_top, crown-.3)
    g = t.lado(box_, 2)
    g.quad(cream, 0, g.width, roof, crown)
    t.plano(ROOF, [t.m(*p) for p in box_], crown-.3)
    t.pretil(cream, [t.m(*p) for p in box_], crown-.3, .3, .2, t.near)
    f.box(line, -.08, f.width+.08, crown-.12, crown+.02, -.1, .1, f.near)


metropolis()
centrum()
hilton()
molon()

scene.build('P.H. Metropolis, P.H. Centrum Tower, Hilton Garden Inn and P.H. Molon Tower on Vía España', limit=110000, far_limit=7000)
