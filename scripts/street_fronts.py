# SPDX-License-Identifier: GPL-3.0-or-later
"""Individually composed low-rise fronts for the centre's street scenes.

A Building follows its mapped outline. Each mapped edge is a Front with local
coordinates: u metres from the left end seen from the street, y metres over
the finished floor, d metres outward from the wall. Openings are real recesses.
Storey heights, bays, colours and depths are read by eye from street photos.
"""
from math import ceil, dist

from shapely import Polygon
from shapely.geometry.polygon import orient

from street_kit import axis, polygons, shift, tone

GLASS = ('Glass', '33444a')


def shade(code, f):
    """Darker or lighter version of a hex colour."""
    return ''.join(f'{min(255, max(0, round(int(code[i:i+2], 16)*f))):02x}' for i in (0, 2, 4))


class Front:
    """One straight wall. Faces wind outward."""
    def __init__(self, part, near, p, q, floor):
        self.part, self.near, self.floor = part, near, floor
        # Left and right as seen by someone facing the wall.
        self.a, self.p, self.width = axis(q, p), q, dist(p, q)
        self.n = self.a[1]*-1, self.a[0]
        self.bearing = None

    def at(self, u, y, d=0):
        x, z = shift(self.p, self.a, u)
        return x+self.n[0]*d, z+self.n[1]*d, self.floor+y

    def quad(self, color, u0, u1, y0, y1, d=0, part=None):
        (part or self.part).face(color, *[self.at(u, y, d) for u, y in
                                         ((u1, y0), (u0, y0), (u0, y1), (u1, y1))])

    def shape(self, color, points, d=0, part=None):
        """Flat polygon from (u, y) points, clockwise as seen from the street."""
        (part or self.part).face(color, *[self.at(u, y, d) for u, y in points])

    def box(self, color, u0, u1, y0, y1, d0, d1, part=None, back=False):
        """Block projecting from depth d0 to d1."""
        part = part or self.part
        lo = [self.at(u, y0, d)for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
        hi = [self.at(u, y1, d)for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
        part.face(color, *reversed(lo))
        part.face(color, *hi)
        for i in range(4):
            if i != 1 or back:
                part.face(color, lo[i-1], lo[i], hi[i], hi[i-1])

    def wedge(self, color, u0, u1, y_wall, y_edge, d0, d1, thick=.08, part=None):
        """Sloping awning or canopy from the wall to its outer edge."""
        part = part or self.part
        lo = [self.at(u0, y_wall-thick, d0), self.at(u1, y_wall-thick, d0),
              self.at(u1, y_edge-thick, d1), self.at(u0, y_edge-thick, d1)]
        hi = [self.at(u0, y_wall, d0), self.at(u1, y_wall, d0),
              self.at(u1, y_edge, d1), self.at(u0, y_edge, d1)]
        part.solid(color, lo, hi)

    def wall(self, color, u0, u1, y0, y1, holes=(), d=0, reveal=.16, jamb=None, part=None):
        """Wall with rectangular openings (u0, u1, y0, y1) and their reveals."""
        rows = sorted({y0, y1, *[y for h in holes for y in h[2:4] if y0 < y < y1]})
        for lo, hi in zip(rows, rows[1:]):
            cuts = sorted((h[0], h[1]) for h in holes if h[2] <= lo+1e-6 and h[3] >= hi-1e-6)
            u = u0
            for a, b in cuts + [(u1, u1)]:
                if a-u > .004:
                    self.quad(color, u, a, lo, hi, d, part)
                u = max(u, b)
        side = jamb or color
        for a, b, lo, hi in [h[:4] for h in holes]:
            self.recess(side, a, b, lo, hi, d-reveal, d, part)

    def recess(self, color, a, b, lo, hi, back, d, part=None):
        part = part or self.part
        for points in (((a, lo), (a, hi)), ((b, hi), (b, lo)), ((a, hi), (b, hi)), ((b, lo), (a, lo))):
            (u, y), (v, w) = points
            part.face(color, self.at(u, y, d), self.at(v, w, d), self.at(v, w, back), self.at(u, y, back))

    def window(self, u0, u1, y0, y1, d=0, reveal=.16, glass=GLASS, frame=('Metal', '8d9294'),
               cols=2, rows=1, bar=.045, sill=None):
        """Glass at the back of an opening, with frame bars in the near part."""
        self.quad(glass, u0, u1, y0, y1, d-reveal)
        if frame:
            e = d-reveal+.035
            for i in range(cols+1):
                u = min(u1-bar, max(u0, u0+(u1-u0)*i/cols-bar/2))
                self.quad(frame, u, u+bar, y0, y1, e, self.near)
            for j in range(rows+1):
                y = min(y1-bar, max(y0, y0+(y1-y0)*j/rows-bar/2))
                self.quad(frame, u0, u1, y, y+bar, e+.004, self.near)
        if sill:
            self.box(sill, u0-.05, u1+.05, y0-.08, y0, d-.02, d+.07, self.near)

    def louvres(self, u0, u1, y0, y1, d=0, reveal=.12, color=('Glass', '6c7d80'), pitch=.14, slats=True):
        """Glass or metal jalousie. Overlapping tilted slats in front of a dark back."""
        self.quad(('Glass', '20282a'), u0, u1, y0, y1, d-reveal)
        n = max(2, ceil((y1-y0)/pitch))
        s = (y1-y0)/n
        for i in range(n if slats else 0):
            y = y0+i*s
            self.near.face(color, self.at(u1, y, d-.01), self.at(u0, y, d-.01),
                           self.at(u0, y+s*.92, d-reveal+.03), self.at(u1, y+s*.92, d-reveal+.03))

    def balcony(self, u0, u1, y, depth, slab, rail, height=1.0, solid=False, thick=.16, d=0, step=.14):
        """Projecting slab and a solid or barred parapet. Bars stay in near."""
        self.box(slab, u0, u1, y-thick, y, d, d+depth)
        if solid:
            self.box(rail, u0, u1, y, y+height, d+depth-.1, d+depth, back=True)
            for a, b in ((u0, u0+.1), (u1-.1, u1)):
                self.box(rail, a, b, y, y+height, d, d+depth-.1, back=True)
            return
        self.railing(rail, u0, u1, y, height, d+depth-.05, step)
        for u in (u0+.02, u1-.05):
            self.box(rail, u, u+.03, y+height-.04, y+height, d, d+depth-.05, self.near)
            n = max(1, round(depth/step))
            for i in range(n):
                e = d+(i+.5)*depth/n
                self.near.face(rail, self.at(u, y, e), self.at(u, y+height, e),
                               self.at(u, y+height, e+.02), self.at(u, y, e+.02))

    def railing(self, color, u0, u1, y, height, d, step=.14):
        self.box(color, u0, u1, y+height-.05, y+height, d, d+.05, self.near, True)
        self.box(color, u0, u1, y+.07, y+.1, d+.01, d+.04, self.near, True)
        n = max(1, round((u1-u0)/step))
        for i in range(n+1):
            u = u0+(u1-u0-.02)*i/n
            self.quad(color, u, u+.02, y+.1, y+height-.05, d+.025, self.near)

    def shopfront(self, u0, u1, y0, y1, d=0, reveal=.25, bays=3, frame=('Metal', '3b3f41'),
                  plinth=('Concrete', '77736b'), glass=('Glass', '2b3a40')):
        """Glazed ground floor with plinth, transom and one door per three bays."""
        self.quad(glass, u0, u1, y0, y1, d-reveal)
        w = (u1-u0)/bays
        for i in range(bays+1):
            u = min(u1-.07, max(u0, u0+i*w-.035))
            self.box(frame, u, u+.07, y0, y1, d-reveal, d-reveal+.07, self.near)
        self.box(frame, u0, u1, y0+2.2, y0+2.28, d-reveal, d-reveal+.07, self.near)
        for i in range(bays):
            if i % 3 == 1 or bays < 2:
                h = u0+(i+.5)*w
                self.box(frame, h-.02, h+.02, y0, y0+2.2, d-reveal, d-reveal+.06, self.near)
                self.box(('Metal', 'c9ccca'), h+.07, h+.1, y0+.9, y0+1.35, d-reveal+.06, d-reveal+.11, self.near)
            else:
                self.box(plinth, u0+i*w, u0+(i+1)*w, y0, y0+.35, d-reveal, d-reveal+.1, self.near)

    def shutter(self, u0, u1, y0, y1, d=0, reveal=.14, color=('Metal', '9a9c98')):
        """Rolling shutter with raised ribs."""
        self.quad(color, u0, u1, y0, y1, d-reveal)
        n = ceil((y1-y0)/.22)
        rib = (color[0], shade(color[1], .82))
        for i in range(1, n):
            y = y0+(y1-y0)*i/n
            self.quad(rib, u0, u1, y-.03, y, d-reveal+.015, self.near)

    def panel(self, color, u0, u1, y0, y1, d=0, thick=.1, edge=None):
        """Blank sign panel. Never add names or marks."""
        self.box(edge or (color[0], shade(color[1], .7)), u0, u1, y0, y1, d, d+thick, self.near)
        self.quad(color, u0+.05, u1-.05, y0+.05, y1-.05, d+thick+.012, self.near)

    def cooler(self, u, y, d=0, color=('Metal', 'd3d4cf')):
        """Wall-mounted condenser with its fan shroud and bracket."""
        self.box(color, u, u+.82, y, y+.56, d+.08, d+.4, self.near, True)
        self.quad(('Metal', '4d5355'), u+.08, u+.52, y+.06, y+.5, d+.412, self.near)
        self.box(('Metal', '6b6f70'), u+.05, u+.77, y-.05, y, d, d+.4, self.near)


class Building:
    """Mapped footprint with one composed wall per edge.

    levels is a list of storey heights. fronts(i) gives edge i in the mapped
    order reported by `edges`. Undescribed walls get plain paint and sparse
    service windows, so party walls stay quiet.
    """
    def __init__(self, scene, ref, name, levels, wall, roof=('Concrete', '8e8a82'), sink=.5, lift=0):
        self.scene, self.ref, self.levels = scene, ref, levels
        self.shape = orient(Polygon(scene.data[ref]['points']), 1)
        self.core = scene.part('Edificios', f'{name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near Detalle {name} · {ref}')
        ring = list(self.shape.exterior.coords)[:-1]
        heights = [scene.walk_y(*p) for p in ring]
        # Floor meets the higher sidewalk edge. Walls continue below the lower one.
        self.floor = (min(heights)+max(heights))/2+lift
        self.base = min(heights)-sink-self.floor
        self.height, self.wall, self.roof = sum(levels), wall, roof
        self.edges = [Front(self.core, self.near, p, q, self.floor)
                      for p, q in zip(ring, ring[1:]+ring[:1])]
        self.done = set()
        scene.counts['edificios'] += 1

    def facing(self, x, z):
        """Edges with their outside towards a street point, longest first."""
        found = []
        for i, f in enumerate(self.edges):
            mx, mz, _ = f.at(f.width/2, 0)
            if (x-mx)*f.n[0]+(z-mz)*f.n[1] > 0:
                found.append((round(f.width, 2), i))
        return [i for _, i in sorted(found, reverse=True)]

    def front(self, i):
        self.done.add(i)
        return self.edges[i]

    def floors(self):
        """(y0, y1) for each storey."""
        y, rows = 0, []
        for h in self.levels:
            rows.append((y, y+h))
            y += h
        return rows

    def plain(self, i, windows=True, color=None):
        """Quiet side wall with small service windows."""
        f = self.front(i)
        color = color or self.wall
        holes = []
        if windows and f.width > 5:
            n = int(f.width//4.2)
            for y0, y1 in self.floors()[1:]:
                for k in range(n):
                    u = (k+.5)*f.width/n
                    holes.append((u-.55, u+.55, y0+1.05, min(y1-.35, y0+2.15)))
        f.wall(color, 0, f.width, self.base, self.height, holes)
        for h in holes:
            f.window(*h, cols=2)

    def finish(self, parapet=.7, coping=None, windows=True, units=2):
        """Close remaining walls, roof slab, parapet and roof equipment."""
        for i in range(len(self.edges)):
            if i not in self.done:
                self.plain(i, windows)
        h = self.floor+self.height
        ring = list(self.shape.exterior.coords)[:-1]
        inner = self.shape.buffer(-.18, join_style='mitre')
        self._top(self.roof, self.shape, h)
        if parapet and inner.geom_type == 'Polygon' and len(inner.exterior.coords) == len(ring)+1:
            cap = coping or self.wall
            inside = list(orient(inner, 1).exterior.coords)[:-1]
            k = min(range(len(ring)), key=lambda j: dist(inside[j], ring[0]))
            inside = inside[k:]+inside[:k]
            for a, b, c, d in zip(ring, ring[1:]+ring[:1], inside[1:]+inside[:1], inside):
                self.core.face(self.wall, (*a, h), (*b, h), (*b, h+parapet), (*a, h+parapet))
                self.core.face(cap, (*a, h+parapet), (*b, h+parapet), (*c, h+parapet), (*d, h+parapet))
                self.near.face(self.wall, (*c, h), (*d, h), (*d, h+parapet), (*c, h+parapet))
        spot = self.shape.buffer(-2.2)
        for _ in range(units if not spot.is_empty else 0):
            west, north, east, south = spot.bounds
            for _ in range(20):
                x, z = self.scene.rng.uniform(west, east), self.scene.rng.uniform(north, south)
                if spot.contains(Polygon([(x-.1, z-.1), (x+.1, z-.1), (x, z+.1)])):
                    self.near.bar(('Metal', 'c3c5c0'), (x, z), self.edges[0].a, 1.1, .8, h+.12, h+1)
                    break

    def _top(self, color, shape, h, part=None):
        from shapely import constrained_delaunay_triangles, get_parts
        for poly in polygons(shape):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                if (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) < 0:
                    q, r = r, q
                (part or self.core).face(color, (*p, h), (*q, h), (*r, h))

    def slab(self, color, y, grow, thick=.18, part=None):
        """Continuous floor band or eave around the outline."""
        ring = list(orient(self.shape.buffer(grow, join_style='mitre'), 1).exterior.coords)[:-1]
        part = part or self.core
        self._top(color, Polygon(ring), self.floor+y, part)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            lo, hi = self.floor+y-thick, self.floor+y
            part.face(color, (*a, lo), (*b, lo), (*b, hi), (*a, hi))
        for poly in polygons(Polygon(ring).difference(self.shape)):
            self._under(color, poly, self.floor+y-thick, part)

    def _under(self, color, shape, h, part):
        before = len(part.faces)
        self._top(color, shape, h, part)
        part.faces[before:] = [(c, tuple(reversed(p)), uv) for c, p, uv in part.faces[before:]]

    def hip(self, color, y, eave=.6, rise=1.8, part=None):
        """Low hipped or pavilion tile roof over the minimum rectangle."""
        part = part or self.core
        ring = list(orient(self.shape.minimum_rotated_rectangle.buffer(eave, join_style='mitre'), 1).exterior.coords)[:-1]
        if dist(ring[0], ring[1]) < dist(ring[1], ring[2]):
            ring = ring[1:]+ring[:1]
        long, short = dist(ring[0], ring[1]), dist(ring[1], ring[2])
        a = axis(ring[0], ring[1])
        middle = [tuple((p+q)/2 for p, q in zip(ring[i], ring[j])) for i, j in ((0, 3), (1, 2))]
        r = [shift(middle[0], a, short/2), shift(middle[1], a, -short/2)] if long > short*1.02 else \
            [tuple((p+q)/2 for p, q in zip(*middle))]*2
        lo, hi = self.floor+y, self.floor+y+rise
        for i, tops in enumerate(((r[1], r[0]), (r[1],), (r[0], r[1]), (r[0],))):
            crest = tops[:1] if r[0] == r[1] else tops
            part.face(color, (*ring[i], lo), (*ring[(i+1) % 4], lo), *[(*p, hi) for p in crest])
        part.face((color[0], shade(color[1], .6)), *[(*p, lo) for p in reversed(ring)])


__all__ = ['Building', 'Front', 'GLASS', 'shade', 'tone']
