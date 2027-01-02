# SPDX-License-Identifier: GPL-3.0-or-later
"""Three churches and a chapel of Casco Antiguo: La Merced, San José, San Felipe Neri, Virgen del Campanario.

Mapped: outlines, the terrace walls and the flights of steps (OpenStreetMap).
Observed in open photos: both street sides of every church, the tower fronts,
portals, windows, colours and the street edge of the roofs. Every height is an
estimate. Inferred: party walls, patio walls, roof planes away from the street,
the two rear faces of the north tower and the exact rhythm of some windows.
Crests, plaques, dates and the clock face stay blank.
"""
from math import ceil, cos, dist, hypot, pi, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Point, Polygon, box as rect_, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry.polygon import orient

from casco_kit import IRON, TEJA, Building, Front, arc, shade
from street_kit import Scene, axis, blend, polygons, shift

BLACK, VOID = ('Metal', '1d2022'), ('Glass', '14181a')
PANE, LEAD = ('Glass', '3a4748'), ('Metal', '4a4038')


# Shapes in the plane of a wall ------------------------------------------------
def box(u0, u1, y0, y1):
    return [(u0, y0), (u0, y1), (u1, y1), (u1, y0)]


def arch(u0, u1, y0, spring, rise, n=10):
    return [(u0, y0)]+arc(u0, u1, spring, rise, n)+[(u1, y0)]


def disc(c, y, r, n=16, squash=1):
    return [(c-r*cos(2*pi*i/n), y+r*squash*sin(2*pi*i/n)) for i in range(n)]


def clockwise(points):
    pts = [p for i, p in enumerate(points) if dist(p, points[i-1]) > 1e-4]
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1]))
    return pts if area < 0 else pts[::-1]


def plate(F, color, shape, d, part=None):
    """Any flat region, holes included."""
    for poly in polygons(shape):
        for tri in get_parts(constrained_delaunay_triangles(poly)):
            if tri.area > 2e-4:
                (part or F.part).face(color, *[F.at(*p, d) for p in clockwise(tri.exterior.coords[:3])])


MARKS = []


def mark(F, color, points, d):
    """Queue a stain or flake. They are cut at the corners and dropped over openings once every wall exists."""
    MARKS.append((F, color, points, d))


def flush():
    for F, color, points, d in MARKS:
        shape = Polygon(points).buffer(0).intersection(rect_(.015, -60, F.width-.015, 60))
        if all(shape.intersection(hole).area < 1e-4 for hole in getattr(F, 'openings', ())):
            for poly in polygons(shape):
                plate(F, color, poly, d, F.near)
    MARKS.clear()


def wall(F, color, outline, holes=(), d=0, part=None, jamb=None):
    """Wall of any outline. holes are (points, reveal). color may be bands [(top, color), ...] from the ground up."""
    shape = Polygon(outline).buffer(0)
    getattr(F, 'openings', []).extend(Polygon(pts).buffer(0) for pts, _ in holes)
    for pts, _ in holes:
        shape = shape.difference(Polygon(pts).buffer(0))
    if isinstance(color, list):
        low = -60
        for top, tint in color:
            plate(F, tint, shape.intersection(rect_(-9, low, 99, top)), d, part)
            low = top
        color = color[-1][1]
    else:
        plate(F, color, shape, d, part)
    for pts, reveal in holes:
        pts = clockwise(pts)
        for p, q in zip(pts, pts[1:]+pts[:1]):
            if reveal:
                (part or F.part).face(jamb or color, F.at(*p, d), F.at(*q, d), F.at(*q, d-reveal), F.at(*p, d-reveal))


def ext(F, color, points, d0, d1, part=None, back=False):
    """Raised block with any outline."""
    pts, part = clockwise(points), part or F.part
    plate(F, color, Polygon(pts).buffer(0), d1, part)
    for p, q in zip(pts, pts[1:]+pts[:1]):
        part.face(color, F.at(*q, d1), F.at(*p, d1), F.at(*p, d0), F.at(*q, d0))
    if back:
        part.face(color, *[F.at(*p, d0) for p in reversed(pts)])


def ribbon(F, color, line, w, d0, d1, part=None):
    """Raised moulding along a (u, y) polyline."""
    for p, q in zip(line, line[1:]):
        L = dist(p, q)
        if L > .01:
            n = (-(q[1]-p[1])/L*w/2, (q[0]-p[0])/L*w/2)
            ext(F, color, [(p[0]+n[0], p[1]+n[1]), (q[0]+n[0], q[1]+n[1]), (q[0]-n[0], q[1]-n[1]), (p[0]-n[0], p[1]-n[1])], d0, d1, part)


def strip(F, color, line, w, d0, d1, part=None):
    """Raised moulding that is cut flush at both corners of its wall, with closed ends."""
    quads = []
    for p, q in zip(line, line[1:]):
        a = axis(p, q)
        p, q = shift(p, a, -.1 if p == line[0] else 0), shift(q, a, .1 if q == line[-1] else 0)
        quads.append(Polygon([shift(p, a, 0, w/2), shift(q, a, 0, w/2), shift(q, a, 0, -w/2), shift(p, a, 0, -w/2)]).buffer(.001, join_style='mitre'))
    for poly in polygons(union_all(quads).intersection(rect_(0, -60, F.width, 60))):
        ext(F, color, list(poly.exterior.coords)[:-1], d0, d1, part)


def batter(F, color, u0, u1, y0, y1, d0, d1, part=None):
    """Block with a leaning face: d0 deep at the foot, d1 at the top."""
    part = part or F.part
    a, b, c, e = F.at(u0, y0, d0), F.at(u1, y0, d0), F.at(u1, y1, d1), F.at(u0, y1, d1)
    part.face(color, b, a, e, c)
    part.face(color, a, F.at(u0, y0, 0), F.at(u0, y1, 0), e)
    part.face(color, F.at(u1, y0, 0), b, c, F.at(u1, y1, 0))
    part.face(color, c, e, F.at(u0, y1, 0), F.at(u1, y1, 0))


def umbral(F, color, u0, u1, y, reveal):
    """One stone threshold, clearly above both the sill of the opening and the step outside."""
    F.box(color, u0, u1, y-.3, y+.025, -reveal, .03)


def leaves(F, points, d, color, cols=4, rows=5, groove=.55, joint=True):
    """Timber leaves that fill any opening: dark joints and raised panels."""
    shape = Polygon(points).buffer(0)
    plate(F, (color[0], shade(color[1], groove)), shape, d)
    a, lo, b, hi = shape.bounds
    inner = shape.buffer(-.05, join_style='mitre')
    for i in range(cols):
        for j in range(rows):
            u0, u1 = a+(b-a)*i/cols, a+(b-a)*(i+1)/cols
            y0, y1 = lo+(hi-lo)*j/rows, lo+(hi-lo)*(j+1)/rows
            cell = rect_(u0+.025, y0+.025, u1-.025, y1-.025).intersection(inner)
            for poly in polygons(cell):
                if poly.area < .01:
                    continue
                plate(F, color, poly, d+.03, F.near)
                small = poly.buffer(-min(u1-u0, y1-y0)*.17, join_style='mitre')
                for s in polygons(small):
                    if len(s.exterior.coords) < 14:
                        ext(F, (color[0], shade(color[1], 1.13 if (i+j) % 2 else 1.06)), list(s.exterior.coords)[:-1], d+.03, d+.055, F.near)
    c = (a+b)/2
    if not joint:
        return
    F.box((color[0], shade(color[1], .8)), c-.045, c+.045, lo, hi-.02, d, d+.075, F.near)


def panes(F, points, d, cols, rows, frame, glass=PANE, bar=.045, rim=.06):
    """Glass and a grid of bars clipped to any opening."""
    shape = Polygon(points).buffer(0)
    plate(F, glass, shape, d)
    a, lo, b, hi = shape.bounds
    plate(F, frame, shape.difference(shape.buffer(-rim, join_style='mitre')), d+.05, F.near)
    grid = [rect_(a+(b-a)*i/cols-bar/2, lo, a+(b-a)*i/cols+bar/2, hi) for i in range(1, cols)]
    grid += [rect_(a, lo+(hi-lo)*j/rows-bar/2, b, lo+(hi-lo)*j/rows+bar/2) for j in range(1, rows)]
    if grid:
        plate(F, frame, union_all(grid).intersection(shape), d+.035, F.near)


def bars(F, points, d, step=.13, color=BLACK, w=.022, rows=3):
    """Flat iron grille clipped to any opening."""
    shape = Polygon(points).buffer(0)
    a, lo, b, hi = shape.bounds
    n = max(2, round((b-a)/step))
    grid = [rect_(a+(b-a)*i/n-w/2, lo, a+(b-a)*i/n+w/2, hi) for i in range(1, n)]
    grid += [rect_(a, lo+(hi-lo)*j/rows-w, b, lo+(hi-lo)*j/rows+w) for j in range(1, rows)]
    plate(F, color, union_all(grid).intersection(shape), d, F.near)


def streaks(F, rng, u0, u1, y, n, color, long=(.4, 1.5), d=.014):
    """Thin damp runs below a ledge, close to the wall colour and blunt at the foot."""
    for _ in range(n):
        u, w, L = rng.uniform(u0, u1), rng.uniform(.015, .055), rng.uniform(*long)
        soft = (color[0], blend(color[1], getattr(F, 'tint', color[1]), rng.uniform(.25, .6)), *color[2:])
        s, t = rng.uniform(.5, .9), rng.uniform(-.02, .02)
        mark(F, soft, clockwise([(u-w, y), (u+w, y), (u+w*s+t, y-L*.6), (u+w*.5+t, y-L), (u-w*.4+t, y-L), (u-w*.8+t, y-L*.7)]), d)


def blot(F, rng, u, y, r, colors, squash=.6, d=.012, base=None):
    """Lost paint or damp: a loose cluster of small ragged flecks, one or two tones from the wall."""
    base = base or getattr(F, 'tint', colors[0][1])
    for k in range(9):
        c = colors[k % len(colors)]
        t, q = rng.uniform(0, 2*pi), r*rng.uniform(0, .95)
        a, b, m = u+q*cos(t), y+q*squash*sin(t), r*rng.uniform(.09, .34)
        n = rng.randint(7, 10)
        pts = [(a+m*v*cos(2*pi*i/n)*1.25, b+m*v*squash*sin(2*pi*i/n)) for i, v in enumerate(rng.uniform(.45, 1.15) for _ in range(n))]
        mark(F, (c[0], blend(c[1], base, rng.uniform(.3, .65)), *c[2:]), clockwise(pts), d+.001*k)


def crack(F, rng, color, u, y, run, d=.004, w=.018, lean=.25):
    """Hairline settlement crack that wanders upwards, with one short branch."""
    line, fork = [(u, y)], None
    while y < line[0][1]+run:
        u, y = u+rng.uniform(-.16, .16)+lean*rng.uniform(0, .3), y+rng.uniform(.14, .34)
        line.append((u, y))
        if fork is None and y > line[0][1]+run*.5:
            fork = [(u, y), (u+.14, y+.1), (u+.2, y+.3), (u+.37, y+.42)]
    if F is None:
        return
    ribbon(F, color, line, w, d-.003, d+.006, F.near)
    if fork:
        ribbon(F, color, fork, w*.7, d-.003, d+.006, F.near)


def grieta(F, own, color, u, y, run, lean=0., w=.011, forks=1):
    """Fine plaster crack: short uneven steps, thinner towards the tip, each one different."""
    line = [(u, y)]
    while y < line[0][1]+run:
        u, y = u+own.gauss(lean*.08, .045), y+own.uniform(.03, .15)
        line.append((u, y))
    n = len(line)-1
    for i, (a, b) in enumerate(zip(line, line[1:])):
        ribbon(F, color, [a, b], w*(1-.65*i/n), .001, .008, F.near)
    for _ in range(forks):
        k, side = own.randint(n//4, n-2), own.choice((-1, 1))
        a = line[k]
        for j in range(own.randint(3, 7)):
            b = a[0]+side*own.uniform(.03, .1), a[1]+own.uniform(.0, .1)
            ribbon(F, color, [a, b], w*(.6-.06*j), .001, .007, F.near)
            a = b


def revoco(F, own, tones, u0, u1, y0, y1, step=.056, out=.03):
    """Coarse rough-cast: small thrown lumps in front of the true wall."""
    m, n = max(2, round((u1-u0)/step)), max(2, round((y1-y0)/step))
    edge = lambda i, j: i in (0, m) or j in (0, n)
    g = [[(u0+(u1-u0)*(i+(0 if edge(i, j) else own.uniform(-.3, .3)))/m, y0+(y1-y0)*(j+(0 if edge(i, j) else own.uniform(-.3, .3)))/n,
           .012 if edge(i, j) else own.choice((.014, .018, out*.8, out))) for i in range(m+1)] for j in range(n+1)]
    for j in range(n):
        for i in range(m):
            a, b, c, e = g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]
            for t in (((b, a, e), (b, e, c)) if (i+j) % 2 else ((b, a, c), (a, e, c))):
                F.near.face(own.choice(tones), *[F.at(*p) for p in t])


def lumpy(F, rng, color, u0, u1, y0, y1, step=.55, out=.05):
    """Hand-thrown lime plaster as a faceted skin in front of the true wall."""
    m, n = max(2, round((u1-u0)/step)), max(2, round((y1-y0)/step))
    g = [[(u0+(u1-u0)*i/m, y0+(y1-y0)*j/n, .012 if i in (0, m) or j in (0, n) else rng.uniform(.012, out))
          for i in range(m+1)] for j in range(n+1)]
    for j in range(n):
        for i in range(m):
            a, b, c, e = g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]
            for t in ((b, a, e), (b, e, c)):
                F.near.face(color, *[F.at(*p) for p in t])


def ashlar(F, rng, region, y0, y1, colors, h=.42, long=(.5, 1.15), d=.02, joint=.018, grime=(), crust=None):
    """Worn stone blocks. Gaps show the darker wall behind."""
    a, _, b, _ = region.bounds
    n = round((y1-y0)/h)
    for j in range(n):
        lo, hi = y0+(y1-y0)*j/n, y0+(y1-y0)*(j+1)/n
        u = a-rng.uniform(0, .6)
        while u < b:
            w = rng.uniform(*long)
            piece = rect_(u+joint, lo+joint, u+w-joint, hi-joint).intersection(region)
            for poly in polygons(piece):
                if poly.area > .012:
                    c = rng.choice(colors)
                    near = max([1-abs(lo-g)/1.1 for g in grime]+[0])
                    if rng.random() < near*.8 or rng.random() < .05*bool(grime):
                        c = (c[0], blend(c[1], '4a3d2e', rng.uniform(.25, .7)), *c[2:])
                    if crust:
                        c = (c[0], blend(c[1], '40372c', crust(u+w/2, (lo+hi)/2)), *c[2:])
                    plate(F, c, poly.simplify(.01), d+rng.uniform(0, .025), F.near)
            u += w


def spiral(F, color, u, y, d, r, side=1, turns=1.3, plane='u', w=.014):
    """Wrought-iron scroll. plane 'd' stands out from the wall."""
    pts, n = [], 14
    for i in range(n+1):
        t, k = side*2*pi*turns*i/n, r*(1-.78*i/n)
        a, b = k*cos(t), k*sin(t)
        pts.append(F.at(u, y+b, d+a) if plane == 'd' else F.at(u+a, y+b, d))
    F.near.tube(color, pts, w, 3)


def smooth(points, n=4):
    """Round curve through every point (Catmull-Rom)."""
    out, pts = [], [points[0], *points, points[-1]]
    for a, b, c, e in zip(pts, pts[1:], pts[2:], pts[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p, q, r, s in zip(a, b, c, e)))
    return out+[points[-1]]


def mensula(F, u, y, face, roof):
    """Wrought-iron canopy bracket in one piece, seen from the side: x runs out from the wall, h up from the foot.
    roof gives the height of the canopy beam over a distance d from the wall."""
    def rod(points, r, sides=4):
        F.near.tube(BLACK, [F.at(u, y+h, face+x) for x, h in points], r, sides)

    under = lambda x: roof(face+x)-y-.04
    tip = 1.24
    # Beam under the edge of the glass, leg that bows off the wall, arm from its foot to the front.
    rod([(-.02, under(-.02)+.01), (1.75-face, under(1.75-face)+.01)], .03)
    rod(smooth([(0, 0), (.1, .07), (.16, .18), (.114, .37), (.04, .56), (0, .79)]), .022)
    heart = (.52, .85)
    rod(smooth([(0, 0), (.04, .2), (.114, .37), (.3, .64), heart, (.72, .98), (.95, 1.06), (tip, under(tip))]), .022)
    F.near.tube(BLACK, [F.at(u, y+under(tip)+.01-k, face+tip+.03) for k in (0, .09)], [.035, .02], 6)
    # Hooked tail below the foot, clamps into the pilaster at foot and collar.
    rod(smooth([(0, .02), (.0, -.1), (.05, -.2), (.13, -.2), (.15, -.14)], 3), .018)
    for h in (0, .79):
        F.box(BLACK, u-.035, u+.035, y+h-.035, y+h+.035, face-.05, face+.03, F.near)
    # Large open scroll: leaves the collar, touches the beam, then winds in to the arm.
    reach = under(heart[0])-heart[1]-.005
    coil = [(0, .79), (.07, 1.04)]
    for i in range(37):
        t = i/36
        g, q = 2*pi*(.37-2.0*t), .05+(reach-.05)*(1-max(0, t-.06)/.94)**.9
        coil.append((heart[0]+q*cos(g), heart[1]+q*sin(g)))
    rod(coil, .016)
    # Three slim stems that curl under the beam and one that curls into the scroll.
    for x, lean in ((.06, .0), (.2, .07), (.33, .15)):
        k = .05
        v = under(x)-k-.012
        rod(smooth([(0, .79), (.02+lean*.4, 1.0), (x+k*.8-.01, v-.12)], 3)[:-1]+[(x+k*(1-.6*i/8)*cos(2*pi*1.15*i/8), v+k*(1-.6*i/8)*sin(2*pi*1.15*i/8)) for i in range(9)], .011, 3)
    rod(smooth([(0, .84), (.08, .97), (.19, 1.0)], 3)[:-1]+[(.22+.08*(1-.6*i/8)*cos(pi/2-2*pi*1.1*i/8), .91+.09*(1-.6*i/8)*sin(pi/2-2*pi*1.1*i/8)) for i in range(9)], .011, 3)


# Solids -----------------------------------------------------------------------
def grow(ring, by):
    """Offset every edge of a convex ring outwards. by is one value or one per edge."""
    n = len(ring)
    by = by if isinstance(by, (list, tuple)) else [by]*n
    ls = []
    for i in range(n):
        p, q = ring[i], ring[(i+1) % n]
        a = axis(p, q)
        ls.append(((p[0]+a[1]*by[i], p[1]-a[0]*by[i]), a))
    out = []
    for i in range(n):
        (p, a), (q, b) = ls[i-1], ls[i]
        k = a[0]*b[1]-a[1]*b[0]
        if abs(k) < 1e-3:
            out.append(q)
            continue
        t = ((q[0]-p[0])*b[1]-(q[1]-p[1])*b[0])/k
        out.append((p[0]+a[0]*t, p[1]+a[1]*t))
    return out


def loft(part, color, rings):
    """Skin between rings of (x, z, h), upwards. colors may change per step."""
    for k, (lo, hi) in enumerate(zip(rings, rings[1:])):
        c = color[k] if isinstance(color, list) else color
        for i in range(len(lo)):
            pts = [lo[i-1], lo[i], hi[i], hi[i-1]]
            pts = [p for j, p in enumerate(pts) if dist(p, pts[j-1]) > 1e-4]
            if len(pts) > 2:
                part.face(c, *pts)


def turned(part, color, c, profile, n=8, phase=0, flute=0):
    """Solid of revolution from (radius, height) pairs."""
    loft(part, color, [[(c[0]+r*(1-flute*(i % 2))*cos(2*pi*(i+phase)/n), c[1]+r*(1-flute*(i % 2))*sin(2*pi*(i+phase)/n), h) for i in range(n)]
                       for r, h in profile])


class Obra(Building):
    """A church: free rings and walls over one fixed floor level."""
    def __init__(self, scene, ref, name, floor, paint):
        super().__init__(scene, ref, name, [10], paint)
        self.floor, self.rng = floor, scene.rng

    def pair(self, left, right, lift=0):
        """Wall from left to right as seen from outside: all distances, and close up."""
        made = (Front(self.core, self.near, right, left, self.floor+lift),
                Front(self.near, self.near, right, left, self.floor+lift))
        shared = []
        for F in made:
            F.tint, F.openings = self.wall[1], shared
        return made

    def sides(self, ring):
        return [self.pair(q, p) for p, q in zip(ring, ring[1:]+ring[:1])]

    def street(self, F, u, d=.25):
        x, z, _ = F.at(u, 0, d)
        return self.scene.walk_y(x, z)-self.floor

    def lid(self, color, shape, y, part=None):
        self._top(color, shape if hasattr(shape, 'area') else Polygon(shape), self.floor+y, part or self.core)

    def collar(self, ring, color, y, steps, part=None):
        """Mitred moulding right round. steps are (height, projection) upwards."""
        part = part or self.core
        for h, out in steps:
            o, n, lo, hi = grow(ring, out), len(ring), self.floor+y, self.floor+y+h
            for i in range(n):
                a, b, c, e = o[i-1], o[i], ring[i], ring[i-1]
                part.face(color, (*a, lo), (*b, lo), (*b, hi), (*a, hi))
                part.face(color, (*a, hi), (*b, hi), (*c, hi), (*e, hi))
                part.face(color, (*b, lo), (*a, lo), (*e, lo), (*c, lo))
            y += h
        return y

    def rings(self, ring, steps):
        """Same outline at other offsets and heights, for loft."""
        return [[(*p, self.floor+y) for p in grow(ring, out)] for out, y in steps]

    def belfry(self, ring, y0, y1, openings, color, inside=('Concrete', '2b2a28'), thick=.55):
        """Open bell stage. openings: {edge: (width, sill, spring)}."""
        inner = grow(ring, -thick)
        for i, (F, N) in enumerate(self.sides(ring)):
            p, q = inner[i], inner[(i+1) % len(ring)]
            G = Front(self.near, self.near, q, p, self.floor)
            G.n = -F.n[0], -F.n[1]
            holes, back = [], []
            if i in openings:
                w, sill, spring = openings[i]
                c = F.width/2
                holes = [(arch(c-w/2, c+w/2, sill, spring, w/2, 8), thick)]
                back = [(arch(G.width/2-w/2, G.width/2+w/2, sill, spring, w/2, 8), 0)]
            wall(F, color, box(0, F.width, y0, y1), holes)
            wall(G, inside, box(0, G.width, y0, y1), back)
        self.lid(inside, inner, y0+.02, self.near)
        self._under(inside, Polygon(inner), self.floor+y1-.02, self.near)

    def bell(self, c, y, r=.38, a=(1, 0), beam=1.6, color='3f423a', n=10):
        h = self.floor+y
        turned(self.near, ('Concrete', color), c, [(r, h), (r*.82, h+r*.35), (r*.62, h+r*1.1), (r*.5, h+r*1.6), (.02, h+r*1.85)], n)
        self.near.bar(('Concrete', '4a3222'), c, a, beam*2, .14, h+r*1.85, h+r*1.85+.16)

    def iron_cross(self, c, y, h, a, part=None, color=BLACK):
        """Wrought cross with pointed ends and small rays."""
        part, y = part or self.core, self.floor+y
        part.bar(color, c, a, .05, .05, y, y+h)
        part.bar(color, c, a, h*.56, .045, y+h*.62, y+h*.62+.05)
        for s, lo in ((-1, .62), (1, .62), (0, 1), (0, .3)):
            p = shift(c, a, s*h*.28)
            turned(self.near, color, p, [(.01, y+h*lo-.06), (.075, y+h*lo+.025), (.01, y+h*lo+.12)], 4)
        for s in (-1, 1):
            for t in (-1, 1):
                p, q = shift(c, a, s*.03), shift(c, a, s*h*.15)
                self.near.tube(color, [(*p, y+h*.65+t*.03), (*q, y+h*.65+t*h*.14)], .014, 3)

    def stone_cross(self, c, y, h, a, color, w=.13):
        y += self.floor
        self.core.bar(color, c, a, w, w*.9, y, y+h)
        self.core.bar(color, c, a, h*.66, w*.9, y+h*.6, y+h*.6+w)

    def tejado(self, ring, y, slope, over, color=TEJA, cap=None, soffit=('Concrete', '46301f'), gable=None, rafters=0, ends=True, lip=.0):
        """Pitched roof over a convex ring. over: overhang per edge, or None where a gable or party wall stands."""
        n, base = len(ring), self.floor+y
        slopes = [i for i in range(n) if over[i] is not None]
        outer = grow(ring, [lip if o is None else o for o in over])
        plane = {}
        for i in slopes:
            p, q = ring[i], ring[(i+1) % n]
            a = axis(p, q)
            plane[i] = p, a, (a[1], -a[0])

        def inward(i, p):
            o, _, m = plane[i]
            return -((p[0]-o[0])*m[0]+(p[1]-o[1])*m[1])

        def clip(poly, f):
            out = []
            for p, q in zip(poly, poly[1:]+poly[:1]):
                s, t = f(p), f(q)
                if s <= 1e-9:
                    out.append(p)
                if (s < -1e-9 and t > 1e-9) or (s > 1e-9 and t < -1e-9):
                    k = s/(s-t)
                    out.append((p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k))
            return out
        cap = cap or ('Concrete', shade(color[1], .9))
        for i in slopes:
            zone = list(outer)
            for j in slopes:
                if j != i and zone:
                    zone = clip(zone, lambda p, j=j: inward(i, p)-inward(j, p))
            zone = [p for k, p in enumerate(zone) if dist(p, zone[k-1]) > 1e-3]
            if len(zone) < 3:
                continue
            high = lambda p, i=i: base+inward(i, p)*slope
            o, a, _ = plane[i]
            self.core.face(color, *[(*p, high(p)) for p in zone],
                           uv=[((p[0]-o[0])*a[0]+(p[1]-o[1])*a[1], inward(i, p)*hypot(1, slope)) for p in zone])
            self.core.face(soffit, *[(*p, high(p)-.11) for p in reversed(zone)])
            for p, q in zip(zone, zone[1:]+zone[:1]):
                hi = inward(i, p)+inward(i, q)
                border = Polygon(outer).exterior
                mid = ((p[0]+q[0])/2, (p[1]+q[1])/2)
                if border.distance(Point(mid)) < 1e-3:
                    self.core.face(soffit, (*p, high(p)-.11), (*q, high(q)-.11), (*q, high(q)), (*p, high(p)))
                elif p < q or hi > 0 and len(slopes) == 1:
                    L = dist(p, q)
                    s = ((q[1]-p[1])/L*.12, -(q[0]-p[0])/L*.12)
                    for g in (1, -1):
                        pts = [(*p, high(p)+.09), (*q, high(q)+.09), (q[0]+s[0]*g, q[1]+s[1]*g, high(q)-.02), (p[0]+s[0]*g, p[1]+s[1]*g, high(p)-.02)]
                        self.near.face(cap, *(pts if g < 0 else pts[::-1]))
            p, q = outer[i], outer[(i+1) % n]
            L, m = dist(p, q), plane[i][2]
            if color[-1] == 'teja' and ends:
                count = int(L/.24)
                step = L/max(1, count)
                for k in range(count):
                    c, e = shift(p, a, k*step+.055), shift(p, a, k*step+.185)
                    c0, e0 = shift(p, a, k*step+.035), shift(p, a, k*step+.205)
                    h = high(p)
                    tone_ = ('Concrete', shade(color[1], self.rng.uniform(.75, 1.15)))
                    self.near.face(tone_, (*c0, h-.03), (*e0, h-.03), (*e, h+.07), (*c, h+.07))
                    # The cover stops short of the hip, where the next slope begins.
                    cover = [c, e, (e[0]-m[0]*.5, e[1]-m[1]*.5), (c[0]-m[0]*.5, c[1]-m[1]*.5)]
                    for j in slopes:
                        if j != i and cover:
                            cover = clip(cover, lambda v, j=j: inward(i, v)-inward(j, v)+.13)
                    cover = [v for x, v in enumerate(cover) if dist(v, cover[x-1]) > 1e-3]
                    if len(cover) > 2:
                        self.near.face(tone_, *[(*v, high(v)+.07) for v in cover])
            if rafters and over[i] > .3:
                for k in range(int(L/rafters)):
                    c = shift(p, a, (k+.5)*rafters)
                    d = min([over[i]]+[inward(j, c)+over[i]-.1 for j in slopes if j != i])
                    if d < .2:
                        continue
                    pts = []
                    for s in (-.05, .05):
                        v = shift(c, a, s)
                        pts.append([(v[0]-m[0]*t, v[1]-m[1]*t, high(p)+t*slope-h) for t, h in ((.06, .12), (.06, .26), (d, .26), (d, .12))])
                    self.near.solid(('Concrete', '3a281b'), pts[0], pts[1])
        # Every outer hip ends in one round tile that lies on both slopes, over a diagonal rafter.
        for i in slopes:
            if color[-1] != 'teja' or not ends or (i-1) % n not in slopes:
                continue
            # With unequal overhangs the hip meets the eave at the smaller one.
            least = min(over[i-1], over[i])
            tip, root = grow(ring, least)[i], ring[i]
            reach, a = dist(tip, root), axis(tip, root)
            fall = least*slope
            lift = lambda t: base-fall+t*fall/reach
            ends_ = []
            for t in (-.05, .62):
                ends_.append([(*shift(tip, a, t, .15*cos(pi*k/6)), lift(t)-.03+.17*sin(pi*k/6)) for k in range(7)])
            clay = ('Concrete', shade(color[1], .98))
            for k in range(6):
                self.near.face(clay, ends_[0][k], ends_[1][k], ends_[1][k+1], ends_[0][k+1])
                self.near.face(clay, ends_[0][k+1], ends_[1][k+1], ends_[1][k], ends_[0][k])
            for cap_ in ends_:
                self.near.face(clay, *cap_)
                self.near.face(clay, *cap_[::-1])
            if rafters and least > .3:
                pts = []
                for side in (-.06, .06):
                    pts.append([(*shift(tip, a, t, side), lift(t)-h) for t, h in ((.08, .12), (.08, .3), (reach, .3), (reach, .12))])
                self.near.solid(('Concrete', '3a281b'), pts[0], pts[1])
        # Gable and party walls up to the planes.
        for i in range(n):
            if over[i] is None and gable is not False:
                p, q = ring[i], ring[(i+1) % n]
                top = lambda v: base+min(inward(j, v) for j in slopes)*slope-.03
                cuts = [0, 1]
                fs = [(inward(j, p), inward(j, q)) for j in slopes]
                for x in range(len(fs)):
                    for z in range(x):
                        k = (fs[x][0]-fs[z][0])-(fs[x][1]-fs[z][1])
                        if abs(k) > 1e-6:
                            t = (fs[x][0]-fs[z][0])/k
                            if .01 < t < .99:
                                cuts.append(t)
                cuts = sorted(cuts)
                for s, t in zip(cuts, cuts[1:]):
                    u, v = [(p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k) for k in (s, t)]
                    pts = [(*u, base), (*v, base), (*v, max(base, top(v))), (*u, max(base, top(u)))]
                    pts = [w for k, w in enumerate(pts) if dist(w, pts[k-1]) > 1e-3]
                    if len(pts) > 2:
                        self.core.face(gable or self.wall, *pts)
        return lambda p: y+min(inward(j, p) for j in slopes)*slope

    def stairs(self, color, low, high, width, y0, y1, n, part=None, foot=.7):
        """Straight flight from a low to a high point."""
        a, going = axis(low, high), dist(low, high)/n
        for i in range(n):
            c = shift(low, a, (i+.5)*going)
            top = self.floor+y0+(y1-y0)*(i+1)/n
            (part or self.near).bar(color, c, a, going, width, self.floor+y0-foot, top)
            nose = shift(low, a, i*going+.02)
            self.near.bar((color[0], shade(color[1], 1.14), *color[2:]), nose, a, .05, width, top-.03, top+.006)


def sash(F, N, u0, u1, y0, y1, wood, reveal=.24, trim=None, sill=None, iron=False, rows=4):
    """Two timber leaves with small panes. Returns the hole for wall()."""
    e = -reveal
    panes(F, box(u0, u1, y0, y1), e, 4, rows, wood, PANE, .035, .07)
    c = (u0+u1)/2
    N.box(wood, c-.05, c+.05, y0, y1, e, e+.08)
    N.box(wood, u0, u1, y0+(y1-y0)*.26, y0+(y1-y0)*.26+.07, e, e+.07)
    if sill:
        N.box(sill, u0-.14, u1+.14, y0-.12, y0, -.02, .1)
    if trim:
        N.casing(trim, u0, u1, y0, y1, w=.1, thick=.03, sill=False)
    if iron:
        free, out = (.06, .2) if iron is True else (0, iron)
        cage(N, u0-free, u1+free, y0-.1, y1+.06, out)
    return box(u0, u1, y0, y1), reveal


def cage(N, u0, u1, y0, y1, out=.2):
    """Projecting window guard with a diamond motif low down."""
    n = max(4, round((u1-u0)/.15))
    for i in range(n+1):
        u = u0+(u1-u0-.02)*i/n
        N.box(BLACK, u, u+.02, y0, y1, out-.02, out)
    for y in (y0+.03, y0+.5, (y0+y1)/2+.1, y1-.06):
        N.box(BLACK, u0-.03, u1+.03, y, y+.03, out-.03, out+.008)
        for u in (u0, u1-.03):
            N.box(BLACK, u, u+.03, y, y+.03, 0, out)
    c, r = (u0+u1)/2, .2
    for p, q in (((c-r, y0+.28), (c, y0+.28+r)), ((c, y0+.28+r), (c+r, y0+.28)), ((c+r, y0+.28), (c, y0+.28-r)), ((c, y0+.28-r), (c-r, y0+.28))):
        ribbon(N, BLACK, [p, q], .025, out, out+.012)


def reja(N, u0, u1, y0, y1, out=.09):
    """Convent guard of 2020: few flat bars and one large diamond with a solid plate in the middle."""
    w, c, hi = .026, (u0+u1)/2, y0+.52
    a, h = min(.3, (u1-u0)*.3), .36
    for u in (u0, u0+(c-a-u0)*.55, c-a-w/2, c+a-w/2, u1-(u1-c-a)*.55-w, u1-w):
        N.box(BLACK, u, u+w, y0, y1, out-.022, out)
    for y in (y0, y0+.12, hi+h+.12, (hi+h+y1)/2+.06, y1-w):
        N.box(BLACK, u0-.02, u1+.02, y, y+w, out-.026, out+.006)
    for y in (y0+.01, y1-.04):
        for u in (u0, u1-w):
            N.box(BLACK, u, u+w, y, y+w, 0, out-.022)
    rim = [(c-a, hi), (c, hi+h), (c+a, hi), (c, hi-h), (c-a, hi)]
    ribbon(N, BLACK, rim, .03, out, out+.014)
    ext(N, ('Metal', '2a2d30'), [(c-a*.55, hi-h*.3), (c-a*.55, hi+h*.3), (c, hi+h*.72), (c+a*.55, hi+h*.3), (c+a*.55, hi-h*.3), (c, hi-h*.72)], out-.012, out+.004, back=True)


def farol(B, F, u, y):
    """Large tapered wall lantern, about 0.6 m, on an S-scroll bracket. y is the middle of the body."""
    f, d, iron = B.floor+y, .36, ('Metal', '2b2c2d')
    F.box(iron, u-.035, u+.035, y-.3, y+.1, 0, .03, F.near)
    F.near.tube(iron, [F.at(u, y+a, b) for a, b in smooth([(.05, .03), (.09, .1), (-.02, .16), (-.2, .15), (-.33, .22), (-.33, .33), (-.24, d)], 4)], .017, 5)
    spiral(F, iron, u, y-.3, .2, .085, -1, 1.2, 'd', .012)
    c = at(F, u, d)
    turned(F.near, iron, c, [(.02, f-.25), (.05, f-.22), (.03, f-.19), (.085, f-.16), (.085, f-.14)], 6)
    turned(F.near, ('Glass', 'd6d2c2'), c, [(.07, f-.14), (.125, f+.14)], 6)
    for k in range(6):
        t = 2*pi*k/6
        F.near.tube(iron, [(c[0]+r*cos(t), c[1]+r*sin(t), h) for r, h in ((.078, f-.15), (.132, f+.14))], .009, 3)
    turned(F.near, iron, c, [(.1, f+.125), (.165, f+.14), (.155, f+.165), (.1, f+.22), (.06, f+.25), (.062, f+.28), (.02, f+.3), (.028, f+.325), (.004, f+.36)], 6)


def hood(F, N, c, w, y, depth=.85, arm=.12):
    """Small clay-tile canopy on iron scrolls."""
    F.leanto(TEJA, c-w/2, c+w/2, y+.42, y, 0, depth, .06, N.part)
    n = round(w/.22)
    for i in range(n):
        u = c-w/2+w*(i+.25)/n
        N.part.face(('Concrete', shade(TEJA[1], .8+.3*(i % 3)/2)), *[F.at(a, b, depth+.012) for a, b in ((u+.11, y-.05), (u, y-.05), (u+.02, y+.05), (u+.09, y+.05))])
    for u in (c-w/2+arm, c+w/2-arm):
        N.part.tube(BLACK, [F.at(u, y-.55, .03), F.at(u, y-.12, depth*.55), F.at(u, y-.07, depth-.05)], .016, 3)
        spiral(F, BLACK, u, y-.24, .2, .12, plane='d')


def finial(B, c, y, h=1.0, color=('Concrete', 'e6e4dc'), r=.2, part=None):
    f = B.floor+y
    turned(part or B.near, color, c, [(r, f), (r, f+h*.18), (r*.62, f+h*.22), (r*.9, f+h*.45), (r*.25, f+h*.8), (r*.42, f+h*.86), (r*.3, f+h*.96), (.01, f+h)], 8)


def at(F, u, d=0):
    return F.at(u, 0, d)[:2]


# San José -----------------------------------------------------------------------
def san_jose(scene):
    B = Obra(scene, 'w157401240', 'Iglesia de San José', 10.0, ('Concrete', 'e6e4dc'))
    rng, W, T = B.rng, ('Concrete', 'e6e4dc'), ('Concrete', 'f1f0eb')
    damp, soot, quoin = ('Concrete', 'c9c7bf'), ('Concrete', '8f8d86'), ('Concrete', '4f3f35')
    NE, NW, SE, SW = (-1748.89, 2041.84), (-1768.52, 2039.91), (-1752.57, 2078.49), (-1772.17, 2076.56)
    F, N = B.pair(NE, NW)
    L, t = F.width, 5.7
    low = -1.2
    # Nave front. u 10.65 is the axis of portal, window, oculus and ridge.
    c, rake = 10.65, lambda u: 16.6-.573*abs(u-10.65)
    door = arch(c-1.6, c+1.6, .12, 4.15, 1.62, 16)
    mid = arch(c-1.05, c+1.05, 9.7, 11.75, .42, 8)
    west = arch(14.95, 16.5, 8.05, 10.35, .3, 6)
    eye = disc(c, 14.2, .88, 20)
    wall(F, W, [(t-.2, low), (t-.2, rake(t-.2)), (c, 16.6), (L, rake(L)), (L, low)], [(door, .5), (mid, .5), (west, .5), (eye, .5)], jamb=T)
    leaves(F, box(c-1.6, c+1.6, .12, 4.1), -.5, ('Concrete', '6b3f2a'), 4, 5)
    half = arch(c-1.6, c+1.6, 4.1, 4.15, 1.62, 16)
    plate(F, ('Concrete', '63392a'), Polygon(half), -.5)
    for s in (-1, 1):
        red = ('Concrete', '7d4a34')
        for line in ([(c+s*.12, 4.3), (c+s*1.35, 4.3)], [(c+s*.15, 4.3), (c+s*.15, 5.5)], [(c+s*.35, 4.6), (c+s*.95, 4.6), (c+s*.35, 5.25), (c+s*.35, 4.6)],
                     [(c+s*1.15, 4.3), (c+s*1.15, 4.85), (c+s*.7, 5.35)]):
            ribbon(N, red, line, .09, -.5, -.44)
        # Stepped geometric relief on the leaves.
        for y in (.75, 2.35):
            ribbon(N, red, [(c+s*.3, y), (c+s*.3, y+1.2), (c+s*.75, y+1.2), (c+s*.75, y+.75), (c+s*1.3, y+.75), (c+s*1.3, y), (c+s*.3, y)], .07, -.45, -.4)
    F.box(('Concrete', '9b968c'), c-2.2, c+2.2, low, .08, 0, .45)
    umbral(F, ('Concrete', 'a8a399'), c-1.6, c+1.6, .12, .5)
    plate(F, VOID, Polygon(mid), -.5)
    for a, b in ((c-.95, c-.05), (c+.05, c+.95)):
        N.louvres(a, b, 9.8, 11.9, d=-.36, reveal=.12, color=('Metal', '4b4a45'), pitch=.2)
    N.casing(T, c-1.05, c+1.05, 9.7, 11.75, w=.16, thick=.05, rise=.42, n=8)
    plate(F, VOID, Polygon(eye), -.5)
    plate(N, T, Polygon(disc(c, 14.2, 1.02, 20)).difference(Polygon(eye)), .03)
    for p in (0, pi/2):
        ribbon(N, LEAD, [(c-.86*cos(p), 14.2-.86*sin(p)), (c+.86*cos(p), 14.2+.86*sin(p))], .05, -.49, -.44)
    plate(F, W, Polygon(west), -.5)
    panes(F, box(15.25, 16.2, 8.35, 9.6), -.47, 2, 2, ('Concrete', '5b5248'), VOID)
    N.box(T, 14.8, 16.65, 7.87, 8.05, -.02, .2)
    N.box(T, 14.9, 16.55, 7.77, 7.87, -.02, .1)
    # Portal order, two cornices and a pediment that breaks for a blank crest.
    for s in (-1, 1):
        u = c+s*1.98
        F.box(T, u-.34, u+.34, low, .95, 0, .34)
        N.box(T, u-.4, u+.4, .95, 1.05, 0, .38)
        F.box(T, u-.28, u+.28, 1.05, 4.0, 0, .24)
        N.casing(T, u-.13, u+.13, 1.4, 3.6, .24, .05, .03, sill=False)
        for k, o in enumerate((.3, .36, .43)):
            N.box(T, u-o, u+o, 3.85+k*.1, 3.95+k*.1, 0, .2+.06*k)
        F.box(T, u-.3, u+.3, 4.15, 6.7, 0, .16)
        ext(F, T, [(c+s*2.62, 7.85), (c+s*2.62, 8.12), (c+s*.72, 9.45), (c+s*.72, 9.12)], 0, .42)
        N.box(T, *sorted((c+s*.72, c+s*.98)), 8.95, 9.55, 0, .5)
        finial(B, at(F, c+s*2.45, .2), 8.1, 1.15, T, .24)
    N.casing(T, c-1.6, c+1.6, .07, 4.15, w=.2, thick=.16, rise=1.62, sill=False, n=16)
    N.casing(T, c-1.82, c+1.82, 4.0, 4.15, w=.12, thick=.24, rise=1.84, sill=False, n=16)
    ext(N, T, [(c-.13, 5.66), (c+.13, 5.66), (c+.22, 6.35), (c-.22, 6.35)], 0, .36)
    F.cornice(T, 6.6, c-2.45, c+2.45, steps=((.1, .2), (.12, .3)))
    F.cornice(T, 7.5, c-2.55, c+2.55, steps=((.1, .24), (.1, .36), (.12, .48)))
    F.box(T, c-.62, c+.62, 7.85, 9.15, 0, .16)
    ext(F, T, [(c-.72, 9.15), (c+.72, 9.15), (c, 9.75)], 0, .24)
    N.box(('Concrete', 'bdb9ae'), c-.5, c+.5, 7.97, 9.02, .16, .2)
    N.box(('Concrete', '8c7b62'), c-.24, c+.24, 8.15, 8.7, .2, .25)
    N.box(('Concrete', '6c7a84'), c-.13, c+.13, 8.3, 8.6, .25, .28)
    ext(N, ('Concrete', 'a08f70'), [(c-.24, 8.72), (c+.24, 8.72), (c+.14, 8.9), (c-.14, 8.9)], .2, .25)
    # Raking cornice, cross, ball at the low end and stone toothing beside the tower.
    for k, o in enumerate((.12, .2)):
        ribbon(F if k else N, T, [(t, rake(t)-.12+k*.14), (c, 16.48+k*.14), (L, rake(L)-.12+k*.14)], .16, -.3*k, o)
    B.stone_cross(at(F, c), 16.65, 1.2, F.a, ('Metal', '3a3d3e'), .08)
    finial(B, at(F, L-.5, -.1), rake(L-.5)+.1, .8, T, .22)
    # Uneven old stones: brown and bare near the ground, almost black above.
    own, y, k = Random(61), .35, 0
    while y < 12.6:
        h = min(own.uniform(.3, .56), 12.95-y)
        tone = own.choice(('8b6a50', '7d5f49', '8f7055', '6f5644') if y < 2.3 else ('332c28', '3d332c', '4f3f35', '5d4a3c', '2f2a27', '6a5241'))
        N.box(('Concrete', shade(tone, own.uniform(.85, 1.15))), t-(.4, .2)[k]-own.uniform(-.06, .16), t+.03,
              y+.004, y+h-own.uniform(.006, .016), .48-(.2, .42)[k]+own.uniform(-.03, .03), .48)
        y += h
        k = 1-k if own.random() < .85 else k
    rng.getrandbits(32*144)  # skips the draws of the older regular stones
    # Whitewashed buffer, a worn leaning stump with black stains, and a thin conduit that rises from it.
    k, f = at(F, t+.36, .29), B.floor
    stump = [(.42, f+low), (.4, f+.1), (.35, f+.75), (.285, f+1.5), (.235, f+1.98), (.15, f+2.07), (.01, f+2.09)]
    turned(B.near, [('Concrete', c_) for c_ in ('b9b7ae', 'd3d1c9', 'dddbd3', 'd3d1c9', '85827a', '6a675f')], k, stump, 20)
    lip = lambda y: next(p[0]+(q[0]-p[0])*(f+y-p[1])/(q[1]-p[1]) for p, q in zip(stump, stump[1:]) if f+y <= q[1])+.008
    for i in range(44):
        y, g, q = own.uniform(1.45, 1.9) if i < 16 else own.uniform(.1, 1.5), own.uniform(-1.5, 1.5), own.uniform(.035, .09)
        m, tone = own.randint(7, 10), own.choice(('a9a69d', 'b8b5ac', '98958c', 'c2c0b7') if i % 5 else ('77746c', '85827a'))
        pts = []
        for j in range(m):
            e, v = 2*pi*j/m, q*own.uniform(.55, 1.2)
            yy = min(1.97, max(.06, y+2.1*v*sin(e)))
            gg = g+v*cos(e)/lip(yy)
            pts.append((lip(yy)*sin(gg), yy, lip(yy)*cos(gg)))
        N.part.face(('Concrete', tone), *[F.at(t+.36+x, yy, .29+d) for x, yy, d in reversed(pts)])
    N.part.tube(T, [F.at(t+.36, 2.0, .05), F.at(t+.36, 9.4, .05)], .02, 4)
    F.box(W, t, c-2.35, low, .34, 0, .09)
    F.box(W, c+2.35, L, low, .34, 0, .09)
    N.box(T, L-.32, L-.2, .2, 9.6, .02, .14)
    for y in (2.3, 4.9, 7.5):
        N.box(('Metal', '8a8d8c'), L-.35, L-.17, y, y+.05, 0, .16)
    N.box(('Metal', '4a4e50'), L-1.15, L-.8, 1.2, 1.75, 0, .16)
    N.box(('Metal', '8d9294'), L-.72, L-.45, 1.3, 1.7, 0, .13)
    N.part.tube(BLACK, [F.at(L-a, y, .045) for a, y in smooth([(.98, 1.75), (.995, 3.0), (.97, 4.2), (.86, 5.1), (.66, 5.75), (.4, 6.2)], 3)], .012, 3)
    N.box(('Metal', '3b3e40'), c+2.75, c+3.0, 1.55, 1.95, 0, .03)
    streaks(N, rng, t+.6, L-.5, rake(L)-.3, 9, damp, (.5, 1.6))
    streaks(N, rng, 14.9, 16.5, 7.75, 5, damp, (.4, 1.3))
    for u, y, r in ((7.6, .5, .7), (17.6, .6, .9), (13.9, .55, .6)):
        blot(N, rng, u, y, r, [damp, ('Concrete', 'b9b8b0')], .45, .1)

    # Tower ------------------------------------------------------------------
    ea, so = F.a, axis(NE, SE)
    P = lambda w, s: (NE[0]+ea[0]*w+so[0]*s, NE[1]+ea[1]*w+so[1]*s)
    ring = orient(Polygon([P(-.08, -.45), P(t, -.45), P(t, 5.3), P(-.08, 5.3)]), 1)
    ring = list(ring.exterior.coords)[:-1]
    faces = B.sides(ring)
    north = max(range(4), key=lambda i: -faces[i][0].n[1])
    east = max(range(4), key=lambda i: faces[i][0].n[0])
    for i, (G, M) in enumerate(faces):
        w, holes = G.width, []
        if i == north:
            hole = arch(2.5, 4.4, 9.25, 10.6, .42, 8)
            holes = [(hole, .45)]
            light = box(3.3, 3.9, 9.84, 10.48)
            back = ('Concrete', 'd5d3ca')
            wall(G, back, hole, [(light, .32)], -.45)
            plate(G, VOID, Polygon(light), -.77)
            M.casing(back, 3.3, 3.9, 9.84, 10.48, -.45, w=.05, thick=.03, sill=False)
            M.part.face(W, M.at(2.5, 9.25, 0), M.at(2.5, 9.8, -.45), M.at(4.4, 9.8, -.45), M.at(4.4, 9.25, 0))  # sloping splay
            M.box(('Concrete', '5d574e'), 3.58, 3.62, 9.84, 10.48, -.68, -.64)
            M.box(W, 2.45, 4.45, 9.1, 9.25, -.02, .06)
        wall(G, W, box(0, w, -3.2, 12.9), holes)
        if i == east:
            lumpy(M, rng, W, .05, w-.55, .4, 8.0, .62, .07)
            lumpy(M, rng, W, .05, w-.05, 8.35, 12.7, .7, .05)
        if i == north:
            lumpy(M, rng, W, .6, w-.05, 2.4, 8.0, .8, .03)
            for u, y, r in ((1.3, 11.3, .4), (4.9, 11.9, .5), (1.9, 1.3, .55), (3.8, .9, .7), (1.0, 2.2, .35)):
                blot(M, rng, u, y, r, [damp, ('Concrete', 'a7a299')], .6, .05)
        if i in (north, east):
            for k in range(20):
                wq, y = (.62, .36)[k % 2], .35+7.7*k/20
                a, b = (0, wq) if i == north else (w-wq, w)
                G.box(T, a, b, y+.015, y+7.7/20-.02, -.02, .07, M.part)
            streaks(M, rng, .3, w-.3, 12.75, 12, damp, (.5, 2))
            streaks(M, rng, .3, w-.3, 8.0, 7, damp, (.4, 1.2))
    B.collar(ring, T, -2.9, ((3.2, .1),))
    B.collar(ring, T, 8.05, ((.1, .1), (.1, .17)))
    y = B.collar(ring, T, 12.85, ((.2, .1), (.2, .22), (.18, .34)))
    B.lid(T, grow(ring, .34), y+.002)
    # Belfry with cut corners, a round shaft on each cut and pilasters beside the arches.
    q = grow(ring, -.16)
    bell = []
    for i in range(4):
        a, b = axis(q[i], q[i-1]), axis(q[i], q[(i+1) % 4])
        bell += [shift(q[i], a, .75), shift(q[i], b, .75)]
    opens = {i: (1.55, 14.5, 16.25) for i in range(1, 8, 2)}
    B.belfry(bell, y, 17.75, opens, W)
    for i, (G, M) in enumerate(B.sides(bell)):
        w, e = G.width, G.width/2
        if i in opens:
            for s in (-1, 1):
                G.pilaster(T, e+s*1.48, .36, y, 17.7, 0, .14)
                G.box(T, *sorted((e+s*.78, e+s*1.14)), y, 16.1, 0, .09, M.part)
                for k, o in enumerate((.1, .16, .22)):
                    M.box(T, *sorted((e+s*(.78-o*.4), e+s*(1.12+o*.3))), 16.05+k*.09, 16.14+k*.09, 0, o)
            M.casing(T, e-.78, e+.78, 16.25, 16.3, w=.26, thick=.11, rise=.79, sill=False, key=True, n=12)
            G.box(T, e-1.2, e+1.2, 14.28, 14.5, 0, .3, M.part)
            M.box(T, e-1.1, e+1.1, 14.12, 14.28, 0, .18)
            streaks(M, rng, e-1, e+1, 14.1, 5, soot, (.2, .5))
            blot(M, rng, e+rng.uniform(-1.6, -1.1), 17.2, .25, [soot], 1.2, .15)
        else:
            turned(B.near, T, at(G, e, .05), [(.34, B.floor+y), (.34, B.floor+y+.3), (.25, B.floor+y+.4), (.23, B.floor+17.2), (.33, B.floor+17.35), (.36, B.floor+17.7)], 10)
    c0 = tuple(sum(p[k] for p in ring)/4 for k in (0, 1))
    B.bell(c0, 15.2, .48, ea, 1.9)
    G = max((B.sides(bell)[i][0] for i in opens), key=lambda G: G.n[0])
    B.bell(at(G, G.width/2, -.42), 15.15, .42, G.a, .82, '5d6157', 18)
    top = B.collar(bell, T, 17.7, ((.14, .24), (.16, .16), (.14, .3), (.12, .42), (.1, .5)))
    for i, (G, M) in enumerate(B.sides(grow(bell, .2))):
        holes = []
        if i in opens:
            o = arch(G.width/2-.38, G.width/2+.38, top+.45, top+.75, .3, 6)
            holes = [(o, .3)]
            plate(G, VOID, Polygon(o), -.3)
            streaks(M, rng, .3, G.width-.3, top+1.3, 7, soot, (.3, 1.1))
        wall(G, W, box(0, G.width, top-.05, top+1.4), holes)
    attic = grow(bell, .2)
    B.collar(attic, T, top+1.3, ((.08, .08), (.08, .15)))
    a0 = top+1.46
    B.lid(('Concrete', 'c5c3bb'), grow(attic, .15), a0+.002)
    spire = [(.84, a0), (.8, a0+.22), (.63, a0+1.05), (.46, a0+2.1), (.3, a0+3.2), (.17, a0+4.15)]
    small = lambda k: [(c0[0]+(p[0]-c0[0])*k, c0[1]+(p[1]-c0[1])*k) for p in attic]
    loft(B.core, W, [[(*p, B.floor+h) for p in small(k)] for k, h in spire])
    lumps = [[(*p, B.floor+h) for p in small(k+.008)] for k, h in spire]
    for lo, hi in zip(lumps[1:], lumps[2:]):
        for i in range(8):
            if rng.random() < .45:
                a, b, d, e = lo[i-1], lo[i], hi[i], hi[i-1]
                mix = lambda p, q, k: tuple(p[j]+(q[j]-p[j])*k for j in range(3))
                wide, tall = dist(a, b), dist(a, e)
                su, sv = rng.uniform(.25, .75), rng.uniform(.35, .65)
                ru, rt = min(.3, rng.uniform(.04, .15)/wide), min(.32, rng.uniform(.14, .42)/tall)
                blob = [(su+ru*v*cos(2*pi*j/10), sv+rt*v*sin(2*pi*j/10)) for j, v in enumerate(rng.uniform(.75, 1.1) for _ in range(10))]
                B.near.face(('Concrete', rng.choice(('d8d6ce', 'cfcdc4', 'c8c6bd'))), *[mix(mix(a, b, u), mix(e, d, u), v) for u, v in blob])
    tip = a0+4.15
    B.core.bar(W, c0, ea, .8, .8, B.floor+tip-.02, B.floor+tip+.18)
    for i in range(0, 8, 2):
        m = ((attic[i][0]+attic[i+1][0])/2, (attic[i][1]+attic[i+1][1])/2)
        p = (m[0]+(c0[0]-m[0])*.07, m[1]+(c0[1]-m[1])*.07)
        f = B.floor+a0
        turned(B.near, T, p, [(.3, f), (.3, f+.16), (.24, f+.2), (.2, f+.42), (.01, f+.56)], 8)
    B.iron_cross(c0, tip+.15, 1.65, ea)
    rod = P(t-1.1, 2.0)
    B.core.tube(('Metal', '3a3f42'), [(*rod, B.floor+a0-.2), (*rod, B.floor+a0+7.2)], .022, 4)
    B.near.tube(('Metal', '3a3f42'), [(*rod, B.floor+a0+1.6), (c0[0], c0[1], B.floor+a0+1.7)], .018, 3)
    for _ in range(22):
        i = rng.randrange(8)
        G = B.sides(grow(bell, .5))[i][0]
        u = rng.uniform(.1, G.width-.1)
        G.plants(u, u+.25, top+.1, -.25, rng, drop=.15, density=9)
    G = faces[north][0]
    G.plants(t-.5, t+.0, 12.9, .1, rng, drop=.5, density=30)
    # Side wall on Calle 8a: u runs from the south end to the tower ------------
    E, K = B.pair(SE, NE)
    eave, end = 10.0, E.width-5.3
    holes = []
    win = (5.5, 10, 17, 25.1, 28.9)
    glass = ('Glass', '55574f')
    for u in win:
        o = arch(u-.66, u+.66, 3.75, 7.75, .66, 10)
        holes.append((o, .5))
        panes(E, o, -.5, 2, 7, ('Concrete', '4a4039'), glass, .05)
        for s in (-1, 1):
            E.box(T, *sorted((u+s*.72, u+s*1.08)), 3.75, 7.75, 0, .09, K.part)
            for k, out in enumerate((.1, .16, .22)):
                K.box(T, *sorted((u+s*.66, u+s*(1.06+out*.5))), 7.62+k*.08, 7.7+k*.08, 0, out)
            for y in (4.35, 5.3, 6.25, 7.2):
                ext(K, T, [(u+s*.9-.1, y), (u+s*.9, y+.17), (u+s*.9+.1, y), (u+s*.9, y-.17)], .09, .13)
            turned(K.part, T, at(E, u+s*.8, .17), [(.03, B.floor+2.9), (.1, B.floor+3.0), (.1, B.floor+3.1), (.16, B.floor+3.2), (.16, B.floor+3.5)], 6)
        K.casing(T, u-.72, u+.72, 7.84, 7.86, w=.3, thick=.12, rise=.74, sill=False, key=True, n=12)
        E.box(T, u-1.25, u+1.25, 3.5, 3.66, 0, .28, K.part)
        K.box(T, u-1.15, u+1.15, 3.66, 3.75, 0, .2)
        K.box(T, u-1.1, u+1.1, 3.4, 3.5, 0, .17)
        streaks(K, rng, u-1, u+1, 3.4, 5, damp, (.4, 1.3))
    g, gb = B.street(E, 1.0), B.street(E, 22)
    side, blind = box(.5, 1.55, g+.02, g+2.75), box(21.45, 22.55, gb+.02, gb+2.6)
    slit = arch(.95, 1.4, 6.6, 8.0, .22, 6)
    niche = arch(.55, 1.45, g+4.75, g+5.85, .45, 8)
    holes += [(side, .35), (blind, .3), (slit, .4), (niche, .3)]
    wall(E, W, box(0, end+.1, -4, eave+.1), holes)
    leaves(E, side, -.35, ('Concrete', '6f3a2c'), 2, 4)
    leaves(E, blind, -.3, ('Concrete', '5a3c2c'), 2, 4)
    plate(E, VOID, Polygon(slit), -.4)
    plate(E, W, Polygon(niche), -.3)
    K.casing(T, .95, 1.4, 6.6, 8.0, w=.1, thick=.05, rise=.22, n=6)
    plate(K, VOID, Polygon(disc(1.0, g+5.65, .24, 10)), -.285)
    K.casing(T, .55, 1.45, g+4.75, g+5.85, w=.12, thick=.07, rise=.45, n=8)
    for u, y, w, h in ((1.02, g, .53, 2.75), (22, gb, .55, 2.6)):
        for s in (-1, 1):
            E.box(T, *sorted((u+s*w, u+s*(w+.3))), y-.4, y+h+.1, 0, .14)
            K.box(T, *sorted((u+s*(w-.0), u+s*(w+.36))), y-.3, y+.4, 0, .19)
            K.box(T, *sorted((u+s*w, u+s*(w+.36))), y+h-.1, y+h+.1, 0, .2)
        a, b = max(.02, u-w-.42), u+w+.42
        E.cornice(T, y+h+.1, a, b, steps=((.16, .14), (.14, .1), (.1, .26), (.1, .36)))
        ext(E, T, [(a, y+h+.6), (b, y+h+.6), (u, y+h+1.3)], 0, .3)
        ribbon(K, T, [(a, y+h+.66), (u, y+h+1.36), (b, y+h+.66)], .12, 0, .42)
    for u in (21.2, 22.8):
        finial(B, at(E, u, .2), gb+3.25, .6, T, .13)
    # Panelled frieze, second moulding with brackets, ragged sheet edge.
    E.band(T, 8.95, .1, .12, 0, end)
    E.cornice(T, 9.62, 0, end, steps=((.1, .1), (.1, .2), (.12, .3)))
    n = int(end/.42)
    for i in range(n):
        u = (i+.5)*end/n
        K.box(T, u-.05, u+.05, 9.08, 9.55, 0, .05)
        if i % 4 == 0:
            K.box(T, u-.09, u+.09, 9.3, 9.62, 0, .17)
    streaks(K, rng, .5, end-.5, 8.9, 24, damp, (.4, 1.9))
    # Foot of the wall: a plinth with a sloping top and a soft damp band, clear of the door and the aedicule.
    for a, b in ((1.95, 21.05), (22.95, end)):
        n = ceil((b-a)/2.4)
        for i in range(n):
            p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n
            ext(E, ('Concrete', 'd6d4cb'), [(p, -4), (p, B.street(E, p)+.32), (q, B.street(E, q)+.32), (q, -4)], 0, .05)
        K.damp(W, a+.1, b-.1, rng, .38, foot=lambda u: B.street(E, u)+.3, tint=.97)
    for u in (3.4, 8.1, 14.2, 19.3, 27.3):
        blot(K, rng, u, B.street(E, u)+rng.uniform(.9, 1.3), rng.uniform(.25, .4), [damp], .5)
    # Cable along the wall to a bracket with an insulator on the corner quoin.
    hooks = (30.75, 6.75), (E.width-.3, 6.4)
    line = []
    for i in range(15):
        k = i/14
        line.append(E.at(hooks[0][0]+(hooks[1][0]-hooks[0][0])*k, hooks[0][1]+(hooks[1][1]-hooks[0][1])*k-1.5*k*(1-k), .36))
    K.part.tube(BLACK, line, .011, 4)
    for u, y in hooks:
        K.box(BLACK, u-.02, u+.02, y-.14, y-.1, 0, .4)
        K.box(BLACK, u-.03, u+.03, y-.26, y+.04, .1, .13)
        turned(K.part, ('Concrete', '5b4a40'), at(E, u, .36), [(.03, B.floor+y-.1), (.045, B.floor+y-.07), (.03, B.floor+y-.03), (.045, B.floor+y), (.02, B.floor+y+.04)], 6)
    K.box(BLACK, 2.2, 2.45, g+3.0, g+3.15, 0, .2)
    # Roof, back and party walls.
    # Sheet planes that meet on the axis of the front.
    zinc = ('Ground', '8f8f8a', 'zinc')
    ax0, ax1 = at(F, c, -.3), shift(SE, axis(SE, SW), c)
    hi = B.floor+16.15
    for street in (True, False):
        if street:
            p, q = at(E, 0, .42), at(E, end+.1, .42)
            lo = hi-.573*(c+.42)
            inner = shift(ax0, axis(ax0, ax1), 5.3)
            quad = [(*q, lo), (*p, lo), (*ax1, hi), (*inner, hi)]
            B.core.face(zinc, *quad, uv=[(q[1], 0), (p[1], 0), (ax1[1], 12.6), (inner[1], 12.6)])
            r = P(t, 0), P(t, 5.3)
            B.core.face(zinc, (*r[1], hi-.573*(c-t)), (*inner, hi), (*ax0, hi), (*r[0], hi-.573*(c-t)),
                        uv=[(0, 0), (0, 5.6), (5, 5.6), (5, 0)])
            under = ('Concrete', '3d3730')
            B.core.face(under, (*p, lo-.05), (*q, lo-.05), (*at(E, end+.1, -.1), lo+.25), (*at(E, 0, -.1), lo+.25))
            # Ragged lower edge.
            G = Front(B.near, B.near, q, p, lo)
            for k in range(int(end/.45)):
                u = k*.45
                G.shape(('Ground', rng.choice(('5d4a3c', '4a4039', '6e6a62')), 'plain'), clockwise([(u, .02), (u+.45, .02), (u+.45, -rng.uniform(.04, .16)), (u, -rng.uniform(.04, .16))]), .01)
        else:
            lo = hi-.573*(L-c)
            B.core.face(zinc, (*SW, lo), (*at(F, L, -.3), lo), (*ax0, hi), (*ax1, hi), uv=[(0, 0), (36, 0), (36, 10.4), (0, 10.4)])
            G, M = B.pair(NW, SW)
            wall(G, ('Concrete', 'd3d0c5'), box(0, G.width, -4, lo-B.floor+.12))
            streaks(M, rng, 1, G.width-1, lo-B.floor, 22, ('Concrete', 'a9a69b'), (.6, 3))
            M.box(T, 0, G.width, lo-B.floor+.1, lo-B.floor+.22, -.2, .06)
    B.near.bar(('Ground', '77776f', 'plain'), ((ax0[0]+ax1[0])/2, (ax0[1]+ax1[1])/2), axis(ax0, ax1), dist(ax0, ax1), .42, hi-.06, hi+.05)
    # One long skylight strip on each slope, known from inside.
    for near_, far_ in ((6.3, 7.7), (2*c-6.3, 2*c-7.7)):
        top = lambda back: hi-.573*abs(c-back)
        line = lambda u0, u1, o: [(*at(E, u, -back), top(back)+o) for u, back in ((u1, near_), (u0, near_), (u0, far_), (u1, far_))][::1 if near_ < c else -1]
        B.near.face(('Glass', 'a9b5b3'), *line(5, 16, .04))
        for k in range(11):
            B.near.face(('Ground', '77776f', 'plain'), *line(5+k*1.09, 5.09+k*1.09, .06))
    G, M = B.pair(SW, SE)
    cc = G.width-c
    wall(G, ('Concrete', 'd3d0c5'), [(0, -4), (0, hi-B.floor-.573*cc+.05), (cc, hi-B.floor+.1), (G.width, hi-B.floor-.573*c+.05), (G.width, -4)], [(disc(cc, 13.6, .5, 10), .3)])
    plate(G, VOID, Polygon(disc(cc, 13.6, .5, 10)), -.3)
    streaks(M, rng, 1, G.width-1, 10, 14, ('Concrete', 'a9a69b'), (.6, 3))


# San Felipe Neri ------------------------------------------------------------------
def san_felipe(scene):
    WALL, DADO, T = ('Concrete', 'e2c9ae'), ('Concrete', '8f8073'), ('Concrete', 'ebe7dd')
    TRIM, CREAM = T, ('Concrete', 'ece2d0')
    B = Obra(scene, 'r18208304', 'Iglesia San Felipe Neri y convento', 11.5, WALL)
    rng, WOOD_ = B.rng, ('Concrete', '4b3022')
    flake, dim = ('Concrete', 'e9e2d4'), ('Concrete', 'c4ab92')
    C = (-1516.19, 1874.42)
    ew, es = axis(C, (-1552.55, 1870.88)), axis(C, (-1520.35, 1916.85))
    P = lambda w, s: (C[0]+ew[0]*w+es[0]*s, C[1]+ew[1]*w+es[1]*s)
    R = lambda w0, w1, s0, s1: list(orient(Polygon([P(w0, s0), P(w1, s0), P(w1, s1), P(w0, s1)]), 1).exterior.coords)[:-1]
    LA, LB = 36.53, 42.63

    def over(ring, **kw):
        """Overhang by compass side: n, e, s, w."""
        out = []
        for p, q in zip(ring, ring[1:]+ring[:1]):
            a = axis(p, q)
            n = a[1], -a[0]
            side = 'we'[n[0] > 0] if abs(n[0]) > abs(n[1]) else 'ns'[n[1] > 0]
            out.append(kw.get(side))
        return out

    # Avenida B. u is metres west of the corner.
    F, N = B.pair(P(0, 0), P(LA, 0))
    g = lambda u: B.street(F, u)
    nave = 26.5
    holes = []
    for u in (1.5, 4.05, 6.75):
        holes.append(sash(F, N, u-.64, u+.64, 2.35, 4.65, WOOD_, trim=None, sill=T, iron=True))
        holes.append(sash(F, N, u-.64, u+.64, 6.15, 8.4, WOOD_, trim=None, sill=T, iron=False))
        bars(N, box(u-.64, u+.64, 6.15, 8.4), -.06, .16)
    c, gp = 11.7, g(11.7)+.42
    door = arch(c-1.2, c+1.2, gp, gp+4.0, 1.2, 14)
    holes.append((door, .55))
    for u in (12.4, 18.3, 24.0):
        o = box(u-1.65, u+1.65, 10.0, 11.05)
        holes.append((o, .25))
        panes(F, o, -.25, 2, 1, ('Concrete', '5a3a28'), ('Glass', '6b7f86'), .1, .09)
        N.box(T, u-1.8, u+1.8, 9.86, 10.0, -.02, .12)
        N.box(T, u-1.72, u+1.72, 9.78, 9.86, -.02, .07)
    dado = [(2.15, DADO), (40, WALL)]
    wall(F, dado, [(0, -1), (0, 9.05), (8.2, 9.05), (8.2, -1)], [h for h in holes if max(p[0] for p in h[0]) < 8.2])
    wall(F, WALL, [(8.2, -1), (8.2, 11.55), (nave, 11.55), (nave, -1)], [h for h in holes if min(p[0] for p in h[0]) > 8.2])
    F.band(T, 5.52, .14, .07, 0, 8.98)
    N.band(T, 2.12, .05, .025, 0, 8.98)
    for y in (4.9, 5.05):
        N.box(T, .45, 1.0, y, y+.11, 0, .03)
    for u, y, r in ((.3, 2.45, .3), (.4, 1.2, .38), (3.1, .8, .18), (6.3, 1.65, .2), (3.3, 4.9, .2)):
        blot(N, rng, u, y, r, [flake, ('Concrete', 'b6a796')], .65, base=DADO[1] if y < 2 else None)
    # Portal: stepped jambs, white marble arch, broken pediment, canopy.
    T = CREAM
    leaves(F, box(c-1.2, c+1.2, gp, gp+3.95), -.55, ('Concrete', '7a4a2c'), 4, 6)
    for s in (-1, 1):
        mid = gp+1.95
        line = [(c+s*.12, mid+1.3), (c+s*.6, mid+.55), (c+s*1.08, mid+1.3)]
        ribbon(N, ('Concrete', '8f5a38'), line, .08, -.5, -.44)
        ribbon(N, ('Concrete', '8f5a38'), [(u, 2*mid-y) for u, y in line], .08, -.5, -.44)
        ribbon(N, ('Concrete', '8f5a38'), [(c+s*.6, mid+.5), (c+s*.95, mid), (c+s*.6, mid-.5), (c+s*.25, mid), (c+s*.6, mid+.5)], .08, -.5, -.44)
    fan = arch(c-1.2, c+1.2, gp+3.95, gp+4.0, 1.2, 14)
    plate(F, VOID, Polygon(fan), -.55)
    rays = ('Metal', '77817b')
    N.fanlight(c-1.2, c+1.2, gp+4.0, 1.2, -.5, rays, 19)
    for r in (.2, .58, .97):
        ribbon(N, rays, arc(c-1.2*r, c+1.2*r, gp+4.0, 1.2*r, 14), .035, -.5, -.48)
    N.box(('Metal', '33302c'), c-1.2, c+1.2, gp+3.93, gp+4.08, -.52, -.42)
    marble = ('Concrete', 'f0eeea')
    F.casing(marble, c-1.2, c+1.2, gp, gp+4.0, w=.34, thick=.1, rise=1.2, sill=False, key=True, n=14)
    for s in (-1, 1):
        N.box(marble, *sorted((c+s*1.17, c+s*1.68)), gp+3.85, gp+4.05, 0, .2)
        N.box(marble, *sorted((c+s*1.17, c+s*1.64)), gp-.05, gp+.45, 0, .18)
        for a, b, d, y in ((1.62, 2.3, .34, 7.05), (2.3, 2.72, .2, 7.05)):
            a = max(a, 1.9)
            F.box(T, *sorted((c+s*a, c+s*b)), 3.3, y, 0, d)
            ext(F, T, [(c+s*a, y), (c+s*a, 9.1-.8*(a-.7)), (c+s*b, 9.1-.8*(b-.7)), (c+s*b, y)], 0, d)
            lo, hi = sorted((c+s*((a if a > 1.95 else 1.62)-.03), c+s*(b+.05)))
            batter(F, T, lo, hi, -1, 3.2, d+.26, d+.1)
            N.box(T, lo, hi, 3.2, 3.32, 0, d+.15)
        # Round shaft between the marble arch and the pilaster, up to the pediment.
        y = 7.02
        F.box(T, *sorted((c+s*1.62, c+s*1.92)), 3.3, y, 0, .07)
        turned(B.near, T, at(F, c+s*1.77, .09), [(.15, B.floor+3.32), (.15, B.floor+3.44), (.105, B.floor+3.5), (.105, B.floor+y-.16), (.15, B.floor+y-.1), (.15, B.floor+y)], 12)
        # Sloping moulded half of the broken pediment, returned at both ends, on the pilaster that climbs to it.
        rake = lambda q: 9.2-.8*(q-.7)
        line = lambda p, q, o: [(c+s*p, rake(p)+o), (c+s*q, rake(q)+o)]
        ext(F, T, [(c+s*2.72, rake(2.72)-.1), (c+s*2.98, rake(2.98)-.1), (c+s*2.9, rake(2.9)-.42), (c+s*2.72, rake(2.72)-.85)], 0, .3)
        ribbon(F, T, line(2.95, .7, 0), .26, 0, .4)
        ribbon(F, T, line(3.0, .7, .17), .12, 0, .49)
        ribbon(N, T, line(3.04, .7, .27), .09, 0, .58)
        for p, q in ((1.02, .64), (3.04, 2.74)):
            ribbon(F, T, line(p, q, .02), .34, 0, .5)
            ribbon(N, T, line(p+.04, q-.04, .27), .11, 0, .66)
        F.box(T, *sorted((c+s*2.2, c+s*2.5)), rake(2.35)+.1, rake(2.35)+.46, .12, .48, back=True)
        finial(B, at(F, c+s*2.35, .28), rake(2.35)+.42, .8, T, .17)
        N.box(('Metal', '3a3a38'), *sorted((c+s*1.85, c+s*2.1)), gp+1.45, gp+1.85, .4, .53)
    N.box(('Concrete', 'd9d6cc'), c+1.82-3.9, c+2.14-3.9, gp+2.0, gp+2.5, .4, .52)
    # Small relief high between the rakes, plain wall below it and a blank plaque over the canopy.
    F.box(T, c-.5, c+.5, 8.98, 9.68, 0, .1)
    N.box(('Concrete', 'bfb8a8'), c-.42, c+.42, 9.05, 9.61, .1, .115)
    for u, y, r in ((c, 9.3, .13), (c-.25, 9.36, .09), (c+.25, 9.36, .09), (c-.24, 9.18, .06), (c+.24, 9.18, .06)):
        ext(N, ('Concrete', '8f877a'), disc(u, y, r, 8), .115, .15)
    N.box(('Concrete', 'd8cfbf'), c+.05, c+.75, gp+5.95, gp+6.3, 0, .04)
    T = TRIM
    for i in range(3):
        F.box(('Concrete', 'a9a397'), c-1.9+.12*i, c+1.9-.12*i, -1, gp-.32+.14*i, 0, 1.0-.3*i)
    umbral(F, ('Concrete', 'b3ada1'), c-1.2, c+1.2, gp, .55)
    top, lip, dd = gp+5.55, gp+5.0, 1.75
    ends = (c-2.0, c+2.0)
    for i in range(9):
        u = ends[0]+4*i/8
        N.part.tube(BLACK, [F.at(u, top, .1), F.at(u, lip, dd)], .018, 3)
    N.part.face(('Glass', '8fa3a6'), *[F.at(*p) for p in ((ends[1], lip+.02, dd), (ends[0], lip+.02, dd), (ends[0], top+.02, .1), (ends[1], top+.02, .1))])
    for t in (.02, .5, .98):
        a, b = F.at(ends[0], top+(lip-top)*t, .1+(dd-.1)*t), F.at(ends[1], top+(lip-top)*t, .1+(dd-.1)*t)
        N.part.tube(BLACK, [a, b], .024, 4)
    for u in ends:
        mensula(F, u, gp+3.95, .362, lambda d: top+(lip-top)*(d-.1)/(dd-.1))
    # Exposed quoins west of the portal, spouts, mouldy ledge.
    for i in range(18):
        w = (.3, .5)[i % 2]
        y = g(14.6)+.9+.31*i
        N.box(('Ground', rng.choice(('8a6d52', '775c45', '9b7c5c')), 'plain'), 14.5, 14.5+w, y, y+.28, 0, .03)
    for u in (16.2, 20.9, 25.5):
        N.box(('Concrete', 'cfc4b2'), u-.1, u+.1, 9.0, 9.14, 0, .45)
        streaks(N, rng, u-.15, u+.15, 8.95, 3, dim, (.6, 2.0))
    for i in range(8):
        a, b = 14.6+(nave-14.6)*i/8, 14.6+(nave-14.6)*(i+1)/8
        y = g((a+b)/2)
        F.box(('Concrete', 'c9b59d'), a, b, -1, y+.72, 0, .2)
        N.box(('Concrete', '8d8475'), a, b, y+.72, y+.77, 0, .24)
        for _ in range(3):
            blot(N, rng, rng.uniform(a+.3, b-.3), y+rng.uniform(.25, .5), rng.uniform(.25, .5), [('Concrete', '6d685c'), ('Concrete', '4a483f')], .5, .212)
    streaks(N, rng, 15, nave-.5, 9.75, 12, dim, (.5, 2.2))
    blot(N, rng, 20, 6.2, .9, [('Concrete', 'd3b99d')], .5)
    blot(N, rng, 23.7, 4.1, .8, [('Concrete', 'e3ceb6')], .5)
    # West part: one-storey front under a row of tiles, church wall set back.
    wf = [(nave, -1), (nave, 4.75), (LA, 4.75), (LA, -1)]
    low = []
    G0 = lambda u: g(u)+.1
    iron = ('Metal', '2c2f30')
    for a, b, style in ((28.0, 29.0, 'd'), (29.7, 31.1, 'w'), (31.9, 33.5, 'd'), (34.9, 35.9, 'd')):
        y = G0((a+b)/2)
        o = box(a, b, y, y+2.25) if style == 'd' else box(a+.12, b-.12, y+1.5, y+1.98)
        low.append((o, .16))
        plate(F, iron if style == 'd' else VOID, Polygon(o), -.16)
        if style == 'w':
            for p, q, h0, h1 in ((a+.12, b-.12, y+1.5, y+1.53), (a+.12, b-.12, y+1.95, y+1.98), (a+.12, a+.15, y+1.53, y+1.95), (b-.15, b-.12, y+1.53, y+1.95)):
                N.box(BLACK, p, q, h0, h1, -.07, -.03)
        else:
            m = 2 if b-a > 1.2 else 1
            for k in range(m):
                p, q = a+(b-a)*k/m, a+(b-a)*(k+1)/m
                N.box(('Metal', '383c3d'), p+.06, q-.06, y+.1, y+1.05, -.16, -.13)
                N.box(('Metal', '383c3d'), p+.06, q-.06, y+1.15, y+2.15, -.16, -.13)
            N.box(('Metal', 'a8a8a0'), b-.16, b-.1, y+1.0, y+1.16, -.13, -.07)
            F.box(('Concrete', '9b958a'), a-.1, b+.1, -1, y-.04, 0, .22)
            umbral(F, ('Concrete', 'a59f94'), a, b, y, .16)
    # Vents cast in the plaster: louvre beside the door, two slots under it, two long rows under the window.
    def slots(u0, u1, y0, rows, cols, h=.055, gap=.06, slope=0.):
        w = (u1-u0)/cols
        for i in range(cols):
            a, b = u0+w*i+.025*(cols > 1), u0+w*(i+1)-.025*(cols > 1)
            for j in range(rows):
                y = y0+slope*(a-u0)+j*(h+gap)
                plate(N, VOID, Polygon(box(a, b, y, y+h)), .005)
                N.part.face(WALL, N.at(b, y, .03), N.at(a, y, .03), N.at(a, y-.022, .0), N.at(b, y-.022, .0))
                N.box(WALL, a-.012, b+.012, y+h, y+h+.02, 0, .03)
                for u in (a-.014, b):
                    N.box(WALL, u, u+.014, y, y+h, 0, .022)
    fall = (g(31.2)-g(29.6))/1.6
    slots(27.0, 27.6, G0(27.3)+1.72, 4, 1, .07, .06)
    slots(27.02, 27.58, g(27.3)+.37, 2, 1)
    slots(29.6, 31.2, g(29.6)+.37, 2, 4, slope=fall)
    N.box(('Metal', '9a9e9c'), 34.0, 34.45, G0(34)+.9, G0(34)+1.55, 0, .16)
    wall(F, WALL, wf, low)
    lean = B.tejado(R(nave, LA, 0, 2.2), 4.75, .35, over(R(nave, LA, 0, 2.2), n=.3), soffit=('Concrete', '5a4030'), lip=0)
    U, V = B.pair(P(nave, 2.2), P(LA, 2.2))
    spl = [(arch(u-.35, u+.35, 7.0, 8.1, .35, 8), .35) for u in (2.9, 6.9)]
    wall(U, WALL, box(0, U.width, 4.6, 10.35), spl)
    for o, _ in spl:
        plate(U, VOID, Polygon(o), -.35)
        V.casing(T, o[0][0], o[-1][0], 7.0, 8.1, w=.1, thick=.04, rise=.35, n=8)
    streaks(V, rng, .5, 9.5, 10.1, 8, dim, (.5, 2))
    # Black mould on the set-back wall where the tiles meet it (2024).
    own = Random(88)
    foot = 4.75+.35*2.2-.06
    for tone, hi, low_, d in (('b8a28a', .8, .45, .008), ('8a7763', .6, .3, .011), ('544a40', .44, .16, .014)):
        m = V.width/170
        h = [max(.02, (low_+hi)/2+(hi-low_)*(.3*sin(i*.11+hi*40)+.2*sin(i*.37)+own.uniform(-.16, .16))) for i in range(171)]
        for i in range(170):
            plate(V, ('Concrete', tone), Polygon([(i*m, foot), (i*m, foot+h[i]), ((i+1)*m, foot+h[i+1]), ((i+1)*m, foot)]), d)
    for u, y, r in ((.6, 6.3, .3), (.75, 6.0, .35), (4.4, 6.1, .3), (8.7, 6.15, .35)):
        blot(V, own, u, y, r, [('Concrete', '9a8670'), ('Concrete', '83725f')], .9, .006)

    # Calle 4a. d is metres south of the corner; the wall reads from the south end.
    E, M = B.pair(P(0, LB), P(0, 0))
    X = lambda d: LB-d
    ge = lambda d: B.street(E, X(d))
    holes = []
    s1 = lambda d, w, y0, y1, iron=False, trim=None: holes.append(sash(E, M, X(d)-w/2, X(d)+w/2, y0, y1, WOOD_, trim=trim, sill=T, iron=iron))
    s1(3.4, 1.28, 2.35, 4.65, True)
    s1(3.4, 1.28, 6.15, 8.4)
    s1(8.5, 1.05, 6.2, 8.2)
    s1(8.5, .85, 3.35, 4.7, True)
    y = ge(8.5)+.14
    o = box(X(8.5)-.5, X(8.5)+.5, y, y+2.35)
    holes.append((o, .3))
    leaves(E, o, -.3, ('Concrete', '5d2f26'), 2, 4)
    # Plain painted jamb of 2020, flush with the wall, and the small round blank plate.
    M.casing(('Concrete', 'd9d4ca'), o[0][0], o[2][0], y-.05, y+2.35, w=.12, thick=.025, sill=False)
    rng.getrandbits(32*21)  # skips the draws of an older surround, so later stains stay put
    E.box(('Concrete', '9b958a'), X(8.5)-.7, X(8.5)+.7, -1, y-.04, 0, .28)
    umbral(E, ('Concrete', 'a59f94'), X(8.5)-.5, X(8.5)+.5, y, .3)
    ext(M, ('Concrete', '35242a'), disc(X(7.72), y+1.55, .12, 16), 0, .025)
    # Three-storey stretch without pilasters.
    s1(14.1, 1.1, 2.45, 4.3, True)
    hood(E, M, X(14.1), 1.9, 4.75)
    s1(14.1, 1.1, 5.55, 7.3)
    hood(E, M, X(14.1), 1.9, 7.6, .8)
    s1(18.5, .65, 5.7, 7.2)
    for d in (14.1, 16.5, 18.8):
        s1(d, .95, 8.85, 10.35)
    # Pilastered convent front. The sidewalk lies about .95 over the floor level here. Measured on the 2020 photos
    # over the sidewalk: rough dado 1.5, peach wall, flat band with its top near 2.8, guards standing on the band.
    DT, B0, B1, UP = 2.45, 3.4, 3.75, 5.62
    for d in (19.5, 23.6, 28.2, 33.0, 34.5, 40.1):
        E.box(T, X(d)-.13, X(d)+.13, ge(d)-.6, 11.1, 0, .08)
    for y, h in ((8.47, .18), (10.85, .18)):
        E.band(T, y, h, .1, 0, X(19.5))
    for p, q in ((42.63, 21.95), (19.93, 19.5)):
        E.band(T, UP, .2, .1, X(p), X(q))
    # The low band stops at the door frame and at the closed hatch (d 20.35 to 21.95).
    for p, q in ((42.63, 27.05), (24.75, 21.95), (20.35, 19.5)):
        E.band(T, B0, B1-B0, .05, X(p), X(q))
    scar = ('Concrete', '8f7a69')
    for line in ([(21.95, 4.4), (21.95, 2.98)], [(21.2, 4.4), (21.2, 2.98)], [(21.97, 2.98), (21.0, 2.97)], [(21.95, B1-.02), (20.35, B1-.01)], [(21.95, B0+.02), (21.2, B0+.01)]):
        ribbon(M, scar, [(X(d), y) for d, y in line], .014, 0, .006)
    M.box(('Metal', '35322f'), X(21.9), X(21.68), 3.5, 3.68, 0, .012)
    def guarded(d, w, y0, y1):
        u0, u1 = X(d)-w/2, X(d)+w/2
        holes.append(sash(E, M, u0, u1, y0, y1, ('Concrete', '6a4029'), reveal=.2))
        reja(M, u0-.02, u1+.02, y0-.02, y1+.03)
    # A pair high in the first bay, cutting the upper band, and one that stands on the low band.
    for a, b, w, y0, y1 in ((20.42, 21.43, .9, 4.6, 6.45), (30.05, 31.3, 1.12, B1, 5.3)):
        for d in (a, b):
            guarded(d, w, y0, y1)
        M.box(T, X(b)+w/2, X(a)-w/2, y0, y1, 0, .03)
        hood(E, M, X((a+b)/2), b-a+w+.4, y1+.14)
    # Main door: two very dark leaves with iron scrolls, tall transom, plain flat frame.
    y = ge(25.9)+.1
    u0, u1, rail, spring, rise = X(26.8), X(25.0), 4.0, 4.58, .42
    o = arch(u0, u1, y, spring, rise, 10)
    holes.append((o, .2))
    DARK_, MID_, LIT = ('Concrete', '3a2822'), ('Concrete', '4a332b'), ('Metal', '62676a')
    plate(E, DARK_, Polygon(o), -.2)
    M.casing(T, u0, u1, y-.05, spring, w=.25, thick=.055, rise=rise, sill=False, n=12)
    c = (u0+u1)/2
    for p, q in ((u0, u0+.06), (u1-.06, u1)):
        M.box(DARK_, p, q, y, spring, -.2, -.1)
    M.box(MID_, u0, u1, rail, rail+.12, -.2, -.09)
    for s in (-1, 1):
        p, q = sorted((c+s*.012, c+s*.835))
        for lo, hi, d in ((y+.03, y+.13, -.15), (y+.72, y+.86, -.15), (rail-.12, rail-.01, -.15)):
            M.box(DARK_, p, q, lo, hi, -.2, d)
        M.box(MID_, p+.15, q-.15, y+.2, y+.65, -.2, -.165)
        for k in (p, q-.1):
            M.box(DARK_, k, k+.1, y+.03, rail-.01, -.2, -.15)
        m = (p+q)/2
        slim = arch(m-.19, m+.19, y+.98, rail-.38, .19, 8)
        plate(M, VOID, Polygon(slim), -.193)
        ribbon(M, MID_, slim+slim[:1], .045, -.2, -.14)
        M.part.tube(LIT, [E.at(m, y+1.0, -.15), E.at(m, rail-.22, -.15)], .011, 4)
        n = 6
        for j in range(n):
            v, t = y+1.14+(rail-.38-y-1.14)*j/(n-1), 1 if j % 2 else -1
            spiral(M, LIT, m+t*.085, v, -.145, .085, t, 1.25, w=.011)
            spiral(M, LIT, m-t*.07, v+.13, -.145, .06, -t, 1.1, w=.009)
        M.part.tube(('Metal', '7a5644'), [E.at(c+s*.075, y+1.0, -.14), E.at(c+s*.085, y+1.08, -.08), E.at(c+s*.085, y+1.3, -.08), E.at(c+s*.075, y+1.38, -.14)], .018, 5)
    M.box(MID_, c-.028, c+.028, y+.03, rail, -.2, -.13)
    light = arch(u0+.07, u1-.07, rail+.14, spring-.02, rise-.06, 10)
    plate(M, VOID, Polygon(light), -.19)
    ribbon(M, MID_, light+light[:1], .05, -.2, -.12)
    for k in (.1, .2):
        ribbon(M, LIT, arc(u0+.09+k*.4, u1-.09-k*.4, spring-.02-k, rise-.06, 10), .016, -.16, -.145)
    for v in (rail+.22, rail+.3):
        M.box(LIT, u0+.1, u1-.1, v, v+.014, -.16, -.145)
    for k, r in ((-.58, .07), (-.36, .1), (-.12, .11), (.12, .11), (.36, .1), (.58, .07)):
        spiral(M, LIT, c+k, rail+.45-.1*abs(k), -.15, r, 1 if k > 0 else -1, 1.3, w=.011)
    hood(E, M, X(25.75), 3.95, 5.36, 1.0, .5)
    for d in (23.98, 27.5):
        farol(B, M, X(d), 4.78)
    M.box(('Concrete', 'd8d5cf'), X(24.52), X(24.3), 3.95, 4.38, 0, .02)
    M.box(('Metal', '3c3d3e'), X(27.28), X(27.16), 2.82, 3.02, 0, .05)
    E.box(('Concrete', '9b958a'), X(26.95), X(24.85), -1, y-.035, 0, .16)
    umbral(E, ('Concrete', 'a59f94'), u0, u1, y, .2)
    for lo, h, sp in ((B1, 1.12, .22), (6.2, 1.5, .22)):
        for d, k in ((36.4, 0), (37.55, .28), (38.7, 0)):
            a, b = X(d)-.44, X(d)+.44
            o = arch(a, b, lo, lo+h+k, sp, 6)
            holes.append((o, .24))
            panes(E, o, -.24, 2, 4, WOOD_, PANE, .04, .07)
            M.casing(T, a, b, lo, lo+h+k, w=.12, thick=.07, rise=sp, key=True, sill=lo > 5, n=6)
            if lo < B1+.1:
                reja(M, a-.05, b+.05, lo, lo+h+k+.05, .11)
    for d in (25.2, 26.5, 30.1, 31.4):
        s1(d, .9, 6.2, 7.85)
    for d in (25.85, 30.75):
        hood(E, M, X(d), 2.7, 8.02, .8)
    for d in (20.8, 22.5, 24.8, 26.8, 29.4, 31.6, 36.0, 37.5, 39.0, 41.4):
        s1(d, .85, 8.95, 10.4)
    s1(41.4, .85, 6.2, 7.85)
    guarded(41.4, .85, B1, 5.3)
    WARM, DADO = ('Concrete', 'e9caae'), ('Concrete', '938272')
    band = [(2.15, DADO), (40, WARM)]
    wall(E, band, [(X(10.5), -1), (X(10.5), 9.05), (LB, 9.05), (LB, -1)], [h for h in holes if min(p[0] for p in h[0]) > X(10.5)])
    wall(E, [(DT, DADO), (40, WARM)], [(0, -1), (0, 11.3), (X(19.5), 11.3), (X(19.5), -1)], [h for h in holes if max(p[0] for p in h[0]) < X(19.5)])
    wall(E, band, [(X(19.5), -1), (X(19.5), 11.3), (X(10.5), 11.3), (X(10.5), -1)], [h for h in holes if X(19.5) < min(p[0] for p in h[0]) < X(10.5)])
    E.band(T, 5.52, .14, .07, X(10.5), LB)
    rng.getrandbits(32*84)  # skips the draws of older patches, so later stains stay put
    # Rough-cast over the whole dado, between pilasters, door frame and downpipe, under a thin moulding.
    own = Random(41)
    tones = [('Concrete', c_) for c_ in ('938272', '8f7e6e', '968576', '8c7b6c')]
    edges = (42.6, 40.23, 39.97, 34.63, 34.37, 33.13, 32.87, 28.33, 28.07, 27.05, 24.75, 23.73, 23.47, 19.63)
    for p, q in zip(edges[::2], edges[1::2]):
        revoco(M, own, tones, X(p), X(q), ge((p+q)/2)-.12, DT-.05)
        M.box(('Concrete', 'a08d7c'), X(p), X(q), DT-.05, DT+.012, 0, .042)
        M.box(('Concrete', 'd8bda4'), X(p), X(q), DT+.012, DT+.04, 0, .022)
    M.box(('Metal', 'cfcac0'), X(42.1), X(42.0), ge(42)+.1, 11.0, .02, .12)
    for d, y, r in ((.35, 1.15, .38), (.3, 2.5, .28), (5.9, 1.5, .17), (12.6, .9, .24), (18.0, 1.6, .18), (20.4, 4.1, .24), (32.3, 3.6, .2)):
        blot(M, rng, X(d), y, r, [flake, ('Concrete', 'b6a796')], .6, .02, base=DADO[1] if y < 2 else None)
    streaks(M, rng, .4, X(11), 8.42, 12, dim, (.3, 1.1))
    streaks(M, rng, X(10), LB-.4, 5.5, 8, dim, (.3, 1.0))
    M.part.tube(BLACK, [E.at(.2, 5.59, .12), E.at(9, 5.55, .13), E.at(15, 5.57, .12), E.at(X(22), 5.59, .12)], .012, 3)

    # Volumes and roofs ---------------------------------------------------------
    def volume(ring, y, **kw):
        sides = [B.pair(q, p)[0] for p, q in zip(ring, ring[1:]+ring[:1])]
        for G in sides:
            wall(G, kw.get('paint', WALL), box(0, G.width, -1, y))
    a = R(0, 8.2, 0, 10.5)
    B.tejado(a, 9.05, .46, over(a, n=.95, e=.95, s=.8), rafters=.62)
    wall(B.pair(P(8.2, 10.5), P(0, 10.5))[0], WALL, box(0, 8.2, 7.5, 9.05))
    bar = R(0, 6.1, 10.5, LB)
    B.tejado(bar, 11.3, .46, over(bar, n=.7, e=.85, w=.6), rafters=.66)
    wall(B.pair(P(0, 10.5), P(6.1, 10.5))[0], WALL, box(0, 6.1, 8.0, 11.3))
    wall(B.pair(P(6.1, LB), P(0, LB))[0], WALL, box(0, 6.1, -1, 11.3))
    n_ = R(8.2, nave, 0, 9.2)
    B.tejado(n_, 11.55, .46, over(n_, n=.9, s=.5), rafters=.66, gable=WALL)
    wall(B.pair(P(nave, 9.2), P(8.2, 9.2))[0], WALL, box(0, nave-8.2, -1, 11.55))
    wall(B.pair(P(nave, 0), P(nave, 9.2))[0], WALL, box(0, 9.2, -1, 11.55))
    r_ = R(nave, LA, 2.2, 9.2)
    B.tejado(r_, 10.35, .46, over(r_, n=.5, s=.4), rafters=.66)
    wall(B.pair(P(LA, 0), P(LA, 9.2))[0], WALL, [(0, -1), (0, 4.75), (2.2, 5.5), (2.2, 10.35), (9.2, 10.35), (9.2, -1)])
    mid = R(6.1, LA, 9.2, 17.9)
    B.tejado(mid, 7.6, .42, over(mid, n=.1, s=.55), rafters=0)
    west = R(22.5, LA, 17.9, LB)
    B.tejado(west, 7.4, .36, over(west, e=.55, w=.0), rafters=0)
    south = R(6.1, 22.5, 32.6, LB)
    B.tejado(south, 7.6, .42, over(south, n=.55, s=.0), rafters=0)
    # Party walls, 1 cm behind the roof edges and gables in the same plane.
    wall(B.pair(P(LA-.012, 9.2), P(LA-.012, LB))[0], ('Concrete', 'd2bca2'), box(0, LB-9.2, -1, 7.5))
    wall(B.pair(P(LA, LB-.012), P(6.1, LB-.012))[0], ('Concrete', 'd2bca2'), box(0, LA-6.1, -1, 7.5))
    # Patio: paved court, plain walls, timber windows, tiled lean-to round three sides.
    court = Polygon([P(6.1, 17.9), P(22.5, 17.9), P(22.5, 32.6), P(6.1, 32.6)])
    pg = max(scene.walk_y(*P(a, b)) for a in (6.1, 10, 14, 18, 22.5) for b in (17.9, 22, 27, 32.6))-B.floor+.06
    B.lid(('Ground', '9c8f7f', 'slab'), court, pg)
    runs = [(P(22.5, 17.9), P(6.1, 17.9), 7.6, 4), (P(22.5, 32.6), P(22.5, 17.9), 7.4, 4), (P(6.1, 32.6), P(22.5, 32.6), 7.6, 4), (P(6.1, 17.9), P(6.1, 32.6), 11.3, 4)]
    for left, right, h, n in runs:
        G, H = B.pair(left, right)
        wall(G, WALL, box(0, G.width, h-.4, h))
        G = H
        hs = []
        for k in range(n):
            u = (k+.5)*G.width/n
            hs.append(sash(G, H, u-.5, u+.5, 5.0, 6.6, WOOD_, sill=T))
            o = arch(u-.6, u+.6, pg, pg+2.3, .3, 6)
            hs.append((o, .3))
            leaves(G, o, -.3, ('Concrete', '5b3826'), 2, 3)
            if h > 9:
                hs.append(sash(G, H, u-.45, u+.45, 8.7, 10.2, WOOD_, sill=T))
        wall(G, WALL, box(0, G.width, pg-1, h-.4), hs)
        if h < 9:
            G.leanto(TEJA, .3, G.width-.3, 4.35, 3.95, 0, 1.3)
            for k in range(n+1):
                u = .4+(G.width-.8)*k/n
                H.box(('Concrete', '4b3022'), u-.07, u+.07, pg, 3.95, 1.05, 1.19)
    for k in range(6):
        p = P(rng.uniform(12, 20), rng.uniform(21, 30))
        turned(B.near, ('Concrete', '9a5a40'), p, [(.16, B.floor+pg), (.24, B.floor+pg+.35)], 7)
        for _ in range(9):
            t, r = rng.uniform(0, 2*pi), rng.uniform(.25, .5)
            h = B.floor+pg+.35
            B.near.face(('Ground', rng.choice(('4d7a33', '6b9440', '3c6230')), 'plain'), (*p, h), (p[0]+r*cos(t-.2), p[1]+r*sin(t-.2), h+r), (p[0]+r*cos(t+.2), p[1]+r*sin(t+.2), h+r*.9))
    # Curved bell gable at the east end of the nave.
    S, Q = B.pair(P(7.95, 8.6), P(7.95, -.0))
    m, w = S.width/2, S.width
    # Square shoulder blocks, steep concave sweep with a small curl, narrow neck for the cross.
    half = [(m+x, y) for x, y in ((4.3, 9.0), (4.3, 13.0), (3.72, 13.0), (3.72, 12.72), (3.2, 12.8), (2.65, 13.0), (2.15, 13.32), (1.7, 13.75),
                                  (1.38, 14.2), (1.2, 14.62), (.98, 14.9), (.62, 15.05), (.46, 15.25), (.4, 15.5))]
    out = half+[(w-u, y) for u, y in reversed(half)]
    ext(S, WALL, out, -.55, 0, back=True)
    for side in (half[3:], [(w-u, y) for u, y in reversed(half[3:])]):
        ribbon(Q, T, side, .15, -.6, .08)
    for s in (-1, 1):
        S.box(T, *sorted((m+s*4.36, m+s*3.66)), 12.98, 13.1, -.61, .08, back=True)
    # Worn relief: paint lost in ragged patches round a small crest.
    for u, y, q in ((0, 14.1, .62), (-.45, 13.6, .4), (.5, 13.75, .36)):
        blot(Q, Random(31+int(q*100)), m+u, y, q, [('Concrete', 'b49c82'), ('Concrete', '9d8870')], 1.1)
    ext(Q, ('Concrete', 'cdb396'), disc(m, 14.25, .36, 10, 1.25), 0, .07)
    ext(Q, ('Concrete', 'a88f74'), disc(m, 14.25, .2, 8, 1.3), .07, .11)
    Q.band(T, 12.1, .14, .12, 0, w)
    blot(Q, rng, m+.7, 14.3, .35, [('Concrete', 'a8937c')], 1.2)
    streaks(Q, rng, .6, w-.6, 12.05, 9, dim, (.5, 1.6))
    k = at(S, m, -.28)
    for x, lo, hi in ((.98, 15.42, 15.54), (.78, 15.54, 15.9), (.94, 15.9, 16.0)):
        B.core.bar(T, k, S.a, x, x*.9, B.floor+lo, B.floor+hi)
    f = B.floor+16.0
    turned(B.core, T, k, [(.3, f), (.34, f+.15), (.12, f+.4), (.02, f+.5)], 6)
    B.iron_cross(k, 16.5, 1.5, S.a)
    k = P(6.3, 10.2)
    B.core.bar(T, k, S.a, .5, .5, B.floor+9.5, B.floor+11.6)
    turned(B.near, T, k, [(.36, B.floor+11.6), (.36, B.floor+11.7), (.05, B.floor+12.2)], 4, .5)
    B.iron_cross(k, 12.1, 1.35, S.a)


# La Merced ----------------------------------------------------------------------
STN = ('Ground', '8a6a42', 'plain')
BLOCKS = [('Ground', c, 'plain') for c in ('a98454', 'b58e58', '9c784b', 'a07e52', 'bd9a66', '8f6e47', '94765a', 'b08a5c')]
CRUST, PALE = ('Ground', '4b4033', 'plain'), ('Ground', 'bd9860', 'plain')


def column(B, F, u, y0, y1, r, d, plinth):
    """Fluted Tuscan shaft on a pedestal. A plain core post shows far away."""
    c, f = at(F, u, d), B.floor
    turned(B.core, PALE, c, [(r*.86, f+y0), (r*.74, f+y1)], 5)
    w = r*1.5
    if plinth is not None:
        F.box(PALE, u-w, u+w, plinth, y0-.18, 0, d+w, back=True)
        N = B.near
        for lo, hi, o in ((plinth, plinth+.22, .07), (y0-.3, y0-.18, .08)):
            F.box(('Ground', 'a5814f', 'plain'), u-w-o, u+w+o, lo, hi, 0, d+w+o, N)
        m, k = (plinth+y0)/2-.05, w*.62
        if y0-plinth > 1:
            F.box(('Ground', '93784f', 'plain'), u-w*.82, u+w*.82, plinth+.34, y0-.42, d+w, d+w+.02, N)
        ext(F, ('Ground', '8d6b43', 'plain'), [(u-k, m), (u, m+k*1.3), (u+k, m), (u, m-k*1.3)], d+w, d+w+.05, N)
    F.box(PALE, u-w, u+w, y0-.18, y0, 0, d+w, B.near)
    turned(B.near, PALE, c, [(r*1.25, f+y0), (r*1.3, f+y0+.1), (r*1.02, f+y0+.18)], 12)
    turned(B.near, PALE, c, [(r, f+y0+.18), (r*1.02, f+y0+(y1-y0)*.35), (r*.84, f+y1-.34)], 18, flute=.13)
    turned(B.near, PALE, c, [(r*.84, f+y1-.34), (r*.95, f+y1-.3), (r*.84, f+y1-.26), (r*.86, f+y1-.16), (r*1.25, f+y1-.08)], 12)
    F.box(PALE, u-r*1.35, u+r*1.35, y1-.08, y1+.04, 0, d+r*1.35, B.near)


def saint(B, F, u, y, h, d, color=('Concrete', 'b9ab92')):
    """Worn niche figure, only a robed shape."""
    c, f = at(F, u, d), B.floor+y
    turned(B.near, color, c, [(h*.17, f), (h*.15, f+h*.3), (h*.12, f+h*.55), (h*.16, f+h*.72), (h*.06, f+h*.82), (h*.08, f+h*.9), (.01, f+h)], 7)


def la_merced(scene):
    W, T, OCH = ('Concrete', 'efede6'), ('Concrete', 'dddbd2'), ('Concrete', 'd6a044')
    B = Obra(scene, 'w301268556', 'Iglesia de La Merced', 16.85, W)
    rng = B.rng
    damp, soot = ('Concrete', 'd0cec6'), ('Concrete', '98958c')
    N0, S0 = (-1840.42, 1902.19), (-1842.62, 1915.32)
    F, N = B.pair(N0, S0)
    F.tint = N.tint = '8a6a42'
    L = F.width
    c = L/2
    # Stone front: the main door, the order, niches and windows ---------------
    door = arch(c-2.05, c+2.05, 0, 4.15, 2.05, 18)
    holes = [(door, .6)]
    # Two leaves of tall narrow panels, with a dark joint between two raised stiles.
    oak = ('Concrete', '6d4630')
    plate(F, ('Concrete', '241812'), Polygon(door), -.62)
    for s in (-1, 1):
        half = Polygon(door).intersection(rect_(*((c-3, -1, c-.02, 9) if s < 0 else (c+.02, -1, c+3, 9))))
        leaves(F, list(half.exterior.coords)[:-1], -.6, oak, 4, 5, joint=False)
        N.box(('Concrete', shade(oak[1], .82)), *sorted((c+s*.02, c+s*.14)), 0, 6.1, -.6, -.52)
        for y in (.55, 2.55, 4.5):
            N.box(('Concrete', shade(oak[1], .82)), *sorted((c+s*.14, c+s*1.95)), y-.05, y+.05, -.58, -.54)
    bays = {'lo': (.13, .27, .74, .89), 'hi': (.14, .27, .71, .85)}
    lows = [arch(u*L-.38, u*L+.38, 1.75, 3.25, .38, 8) for u in (.205, .81)]
    highs = [arch(u*L-.33, u*L+.33, 9.35, 10.75, .33, 8) for u in (.207, .78)]
    center = box(c-1.0, c+1.0, 8.95, 11.35)
    side = [box(.07*L-.5, .07*L+.4, 9.2, 10.55), box(.93*L-.45, .93*L+.5, 9.2, 10.55)]
    for o in lows+highs:
        holes.append((o, .38))
        plate(F, ('Ground', '7c5f3e', 'plain'), Polygon(o), -.38)
    for o in [center]+side:
        holes.append((o, .35))
    glass = ('Glass', '2f3b3c')
    panes(F, center, -.35, 4, 5, ('Concrete', '4a3022'), glass, .05)
    for o in side:
        panes(F, o, -.35, 3, 3, ('Concrete', '4a3022'), glass, .045)
    # Muted coloured panes, abstract.
    for i in range(4):
        for j in range(5):
            if (i+j) % 2:
                a, y = c-1+.5*i, 8.95+.48*j
                N.quad(('Glass', ('34464a', '3d4438', '46423a', '36483f')[(i+2*j) % 4]), a+.05, a+.45, y+.05, y+.43, -.34)
    outline = [(0, -.6), (0, 12.8), (L, 12.8), (L, -.6)]
    wall(F, STN, outline, holes, jamb=('Ground', '9c7a4c', 'plain'))
    free = Polygon(outline)
    for o, _ in holes:
        free = free.difference(Polygon(o).buffer(.02))
    # Black crust: whole blocks darken towards the sides and under the cornices, more on the left.
    stain = Random(53)

    def crust(u, y):
        rim = max(1-u/2.6, (1-(L-u)/2.2)*.8, 0)*min(1, max(0, (y-3.5)/3))
        ledge = max(0, 1-(12.05-y)/.9 if y > 8.3 else 1-(7.1-y)/.8)*.45
        return min(.8, max(0, rim+ledge)*stain.uniform(.45, 1.15))
    ashlar(F, rng, free.intersection(rect_(0, 0, L, 7.1)).difference(Polygon(arch(c-2.5, c+2.5, -1, 4.15, 2.5, 18))), 0, 7.1, BLOCKS, grime=(0, 7), crust=crust)
    ashlar(F, rng, free.intersection(rect_(0, 8.3, L, 12.05)), 8.3, 12.05, BLOCKS, .4, grime=(8.3, 11.9), crust=crust)
    # Door arch in two orders, imposts and keystone.
    N.casing(PALE, c-2.05, c+2.05, 0, 4.15, w=.28, thick=.14, rise=2.05, sill=False, n=18)
    N.casing(('Ground', 'aa8450', 'plain'), c-2.33, c+2.33, 4.15, 4.2, w=.16, thick=.24, rise=2.33, sill=False, n=18)
    ext(N, PALE, [(c-.18, 6.15), (c+.18, 6.15), (c+.28, 7.0), (c-.28, 7.0)], 0, .38)
    for s in (-1, 1):
        for k, o in enumerate((.1, .18, .26)):
            N.box(PALE, *sorted((c+s*2.03, c+s*(2.36+o))), 3.92+k*.08, 4.0+k*.08, 0, .12+o*.6)
        N.box(PALE, *sorted((c+s*2.05, c+s*2.42)), 0, .5, 0, .2)
    for o, y in zip(lows, (1.75, 1.75)):
        a, b = o[0][0], o[-1][0]
        N.casing(PALE, a, b, 1.75, 3.25, w=.12, thick=.1, rise=.38, sill=False, n=8)
        gap = [(bays['lo'][k]*L+.46, bays['lo'][k+1]*L-.46) for k in (0, 2)][a > c]
        N.box(PALE, *gap, 1.57, 1.75, 0, .3)
        N.box(('Ground', 'a5814f', 'plain'), *gap, 1.42, 1.57, 0, .18)
        N.box(('Ground', 'a5814f', 'plain'), *gap, 0, .24, 0, .3)
        ext(N, ('Ground', '97754a', 'plain'), [(a+.08, 1.42), (b-.08, 1.42), ((a+b)/2+.1, 1.05), ((a+b)/2-.1, 1.05)], 0, .24)
        m = (a+b)/2
        for s in (-1, 1):
            ext(N, PALE, [(m+s*.72, 3.98), (m+s*.72, 4.12), (m+s*.25, 4.5), (m+s*.25, 4.32)], 0, .2)
        ext(N, PALE, disc(m, 4.35, .13, 8), 0, .16)
        saint(B, F, m, 1.78, 1.45, -.18)
    for o in highs:
        a, b = o[0][0], o[-1][0]
        N.casing(PALE, a, b, 9.35, 10.75, w=.1, thick=.08, rise=.33, key=True, n=8)
        N.box(PALE, a-.16, b+.16, 11.28, 11.38, 0, .16)
    N.casing(PALE, c-1.0, c+1.0, 8.95, 11.35, w=.2, thick=.1)
    N.casing(('Ground', '9c7a4c', 'plain'), c-1.2, c+1.2, 8.95, 11.55, w=.08, thick=.05, sill=False)
    for o in side:
        N.casing(('Ground', '9c7a4c', 'plain'), o[0][0], o[2][0], 9.2, 10.55, w=.1, thick=.05)
    # Lower order, entablature breaking forward over the columns.
    for u in bays['lo']:
        column(B, F, u*L, 1.75, 7.2, .31, .5, 0)
        F.box(PALE, u*L-.5, u*L+.5, 7.24, 8.0, 0, .92)
        for k, o in enumerate((.06, .16)):
            F.box((PALE, CRUST)[k], u*L-.5-o, u*L+.5+o, 8.0+.1*k, 8.1+.12*k, 0, .92+o, N.part if k == 0 else None)
    F.box(('Ground', 'a88353', 'plain'), 0, L, 7.1, 7.36, 0, .16)
    F.box(('Ground', 'b18c59', 'plain'), 0, L, 7.36, 7.85, 0, .1)
    F.box(PALE, 0, L, 7.85, 8.05, 0, .3)
    F.box(CRUST, 0, L, 8.05, 8.2, 0, .44)
    n = 21
    for i in range(n):
        u = c-3+6*i/(n-1)
        if i % 3 == 1:
            ext(N, PALE, [(u-.1, 7.72), (u+.1, 7.72), (u+.1, 7.52), (u, 7.42), (u-.1, 7.52)], .1, .16)
    for i in range(int(L/.24)):
        N.box(PALE, .05+i*.24, .17+i*.24, 7.85, 7.95, .3, .36)
    # Upper order.
    for u in bays['hi']:
        column(B, F, u*L, 8.85, 12.05, .2, .34, 8.22)
        F.box(PALE, u*L-.34, u*L+.34, 12.1, 12.55, 0, .62)
        F.box(CRUST, u*L-.44, u*L+.44, 12.55, 12.72, 0, .74)
    F.box(('Ground', 'a88353', 'plain'), 0, L, 12.05, 12.5, 0, .1)
    F.box(CRUST, 0, L, 12.5, 12.74, 0, .34)
    ext(N, PALE, [(c-.2, 12.02), (c+.2, 12.02), (c+.46, 12.35), (c+.5, 13.1), (c+.25, 13.36), (c-.25, 13.36), (c-.5, 13.1), (c-.46, 12.35)], 0, .42)
    ext(N, ('Ground', '8d6b43', 'plain'), disc(c, 12.45, .2, 8), .42, .47)
    # Gable: front triangle, then dark concave shoulders behind it.
    # Heights scaled from c13785156 by the door sill and both cornices.
    apex, foot, own = 17.2, 1.1, Random(47)
    tri = [(foot, 12.74), (c, apex), (L-foot, 12.74)]
    nic = arch(c-.45, c+.45, 14.1, 15.2, .45, 8)
    wall(F, STN, tri, [(nic, .4)])
    plate(F, ('Ground', '7c5f3e', 'plain'), Polygon(nic), -.4)
    ashlar(F, own, Polygon(tri).buffer(-.16).difference(Polygon(nic).buffer(.05)), 12.8, 17.1, BLOCKS, .36, (.4, .9), grime=(12.8, 16.7))
    N.casing(PALE, c-.45, c+.45, 14.1, 15.2, w=.15, thick=.12, rise=.45, key=True, n=8)
    N.casing(('Ground', '97754a', 'plain'), c-.66, c+.66, 14.1, 15.2, w=.1, thick=.06, rise=.66, sill=False, n=8)
    # Crusted hood over the niche and a small corbel under it.
    ribbon(N, CRUST, [(c-1.0, 15.62)]+arc(c-.8, c+.8, 15.72, .42, 8)+[(c+1.0, 15.62)], .15, 0, .26)
    ext(N, CRUST, [(c-.5, 14.02), (c+.5, 14.02), (c+.2, 13.7), (c-.2, 13.7)], 0, .2)
    saint(B, F, c, 14.13, 1.35, -.12)
    for s in (-1, 1):
        for q in (1.05, .8):
            ext(N, PALE, disc(c+s*q, 14.35+(1.05-q)*3, .14, 7), 0, .12)
        # Small pinnacle on the cornice, in front of the dark shoulder wall.
        k, f = at(F, c+s*(c-.72), -.06), B.floor
        turned(B.near, ('Ground', '7d6644', 'plain'), k, [(.27, f+12.74), (.27, f+13.18), (.2, f+13.22), (.17, f+13.3), (.06, f+13.9), (.01, f+13.98)], 4, .5)
    ribbon(F, PALE, [(foot, 12.82), (c, apex-.08), (L-foot, 12.82)], .2, 0, .2)
    ribbon(F, CRUST, [(foot-.15, 12.92), (c, apex+.1), (L-foot+.15, 12.92)], .16, -.3, .3)
    curve = [(c*t, y) for t, y in ((0, 14.4), (.12, 14.46), (.23, 14.62), (.34, 14.84), (.455, 15.13), (.57, 15.46), (.68, 15.84), (.83, 16.55))]
    back = curve+[(c, apex+.05)]+[(L-u, y) for u, y in reversed(curve)]
    D = Front(B.core, B.near, S0, N0, B.floor)
    ext(D, ('Ground', '5f4d38', 'plain'), [(0, 12.5)]+back+[(L, 12.5)], -.95, -.3, back=True)
    ribbon(F, CRUST, back, .14, -1.0, -.24, N.part)
    rngb = [('Ground', c_, 'plain') for c_ in ('6a563d', '584834', '76603f', '4d4031')]
    gap = Polygon([(0, 12.6)]+back+[(L, 12.6)]).difference(Polygon(tri).buffer(.2)).buffer(-.05)
    ashlar(F, own, gap, 12.7, 17.2, rngb, .36, (.4, .9), -.29)
    rng.getrandbits(32*1910)  # skips the draws of an older gable, so later stains stay put
    k = at(F, c, -.1)
    F.box(CRUST, c-.3, c+.3, apex, apex+.25, -.4, .2, back=True)
    B.stone_cross(k, apex+.25, 1.2, F.a, ('Concrete', '9a958a'), .14)
    for _ in range(26):
        u = rng.choice((rng.uniform(.1, 2.5), rng.uniform(L-2.4, L-.1), rng.uniform(0, L)))
        for y, d in ((8.22, .2), (12.76, .15)):
            if rng.random() < .5:
                F.plants(u, u+.3, y+.1, d, rng, drop=.15, density=9)
    streaks(N, rng, .2, L-.2, 12.45, 16, ('Ground', '5b4a35', 'plain'), (.3, 1.0), .05)
    streaks(N, rng, .2, L-.2, 7.1, 14, ('Ground', '6b5639', 'plain'), (.3, 1.2), .05)
    own = Random(53)
    streaks(N, own, .1, 2.2, 12.05, 14, ('Ground', '3f372d', 'plain'), (.4, 1.6), .06)
    streaks(N, own, L-2.2, L-.1, 12.05, 12, ('Ground', '3f372d', 'plain'), (.4, 1.5), .06)
    for u in (.35, L-.35):
        N.box(('Ground', '8d7a5c', 'plain'), u-.09, u+.09, 12.2, 12.36, 0, .7)

    # Towers -------------------------------------------------------------------
    def tower(pts, string, sill_h, mid, top, name):
        ring = list(orient(Polygon(pts), 1).exterior.coords)[:-1]
        faces = B.sides(ring)
        w = min(range(4), key=lambda i: faces[i][0].n[0])
        so = max(range(4), key=lambda i: faces[i][0].n[1])
        for i, (G, H) in enumerate(faces):
            hs = []
            if name == 'S' and i == w:
                o = box(3.1, 3.95, 2.9, 4.5)
                hs = [(o, .3)]
                plate(G, VOID, Polygon(o), -.3)
                bars(H, o, -.05, .14)
                H.casing(T, 3.1, 3.95, 2.9, 4.5, w=.15, thick=.05)
                ext(H, ('Concrete', '7d8284'), disc(2.45, mid-1.15, .72, 24), 0, .07)
                ext(H, ('Concrete', 'f2f1ec'), disc(2.45, mid-1.15, .56, 24), .07, .09)
                for a, r in ((.9, .42), (2.6, .3)):
                    ribbon(H, BLACK, [(2.45, mid-1.15), (2.45+r*cos(a), mid-1.15+r*sin(a))], .05, .09, .105)
                for k in range(12):
                    a = 2*pi*k/12
                    ribbon(H, BLACK, [(2.45+.43*cos(a), mid-1.15+.43*sin(a)), (2.45+.51*cos(a), mid-1.15+.51*sin(a))], .03, .09, .1)
            if name == 'N' and i == w:
                o = box(1.75, 2.35, 8.3, 8.9)
                hs = [(o, .3)]
                plate(G, VOID, Polygon(o), -.3)
                H.casing(T, 1.75, 2.35, 8.3, 8.9, w=.12, thick=.05)
            wall(G, W, box(0, G.width, -2.2, mid), hs)
            streaks(H, rng, .2, G.width-.2, mid-.05, 8, damp, (.4, 1.8))
            streaks(H, rng, .2, G.width-.2, string-.05, 7, damp, (.4, 1.6))
            if name == 'N':
                blot(H, rng, rng.uniform(1, 4), 5, .6, [damp], .6)
        B.collar(ring, T, string, ((.1, .07), (.12, .14)))
        y = B.collar(ring, T, mid, ((.12, .1), (.14, .22), (.1, .3)))
        B.lid(T, grow(ring, .3), y+.002)
        shaft = grow(ring, -.1)
        spring = sill_h+1.5
        B.belfry(shaft, y, top, {i: (1.15, sill_h, spring) for i in range(4)}, W, thick=.6)
        for i, (G, H) in enumerate(B.sides(shaft)):
            e = G.width/2
            G.box(T, e-.95, e+.95, sill_h-.24, sill_h, 0, .28, H.part)
            H.box(T, e-.85, e+.85, sill_h-.36, sill_h-.24, 0, .16)
            H.casing(T, e-.575, e+.575, spring, spring+.02, w=.1, thick=.05, rise=.575, sill=False, n=10)
            for s in (-1, 1):
                H.box(T, *sorted((e+s*.55, e+s*.92)), spring-.16, spring, 0, .12)
            streaks(H, rng, e-.9, e+.9, sill_h-.36, 4, damp, (.3, .9))
            if name == 'S' and i == w:  # bell hanging in the arch itself
                B.bell(at(G, e, -.42), sill_h+.7, .33, G.a, .62, '67695c', 16)
            n = round(G.width/.3)
            for k in range(n):
                u = (k+.25)*G.width/n
                H.box(T, u, u+.14, top-.14, top, 0, .12)
        c0 = tuple(sum(p[k] for p in ring)/4 for k in (0, 1))
        B.bell(c0, sill_h+.75, .42, faces[w][0].a, 1.7)
        z = B.collar(shaft, T, top, ((.12, .14), (.14, .28), (.12, .4)))
        deck = grow(shaft, .38)
        f = B.floor+z
        loft(B.core, W, [[(*p, f) for p in deck], [(*(c0[0]+(p[0]-c0[0])*.62, c0[1]+(p[1]-c0[1])*.62), f+.22) for p in deck]])
        r = 1.42
        turned(B.core, W, c0, [(r+.1, f+.05), (r+.1, f+.25), (r, f+.28), (r*.95, f+.62), (r*.78, f+1.02), (r*.48, f+1.3), (.12, f+1.44)], 14)
        turned(B.near, T, c0, [(.16, f+1.38), (.2, f+1.5), (.1, f+1.66), (.02, f+1.72)], 8)
        B.iron_cross(c0, z+1.5, 1.6, faces[w][0].a)
        for p in grow(shaft, .05):
            finial(B, p, z+.02, .78, W, .2)
    tower([(-1844.27, 1915.05), (-1839.47, 1915.87), (-1840.3, 1920.7), (-1845.08, 1919.91)], 7.9, 15.2, 13.8, 19.2, 'S')
    tower([(-1842.21, 1901.89), (-1837.23, 1902.71), (-1836.49, 1898.26), (-1841.46, 1897.44)], 6.9, 11.9, 10.4, 15.1, 'N')
    for _ in range(3):
        G = B.pair((-1841.46, 1897.44), (-1842.21, 1901.89))[0]
        G.plants(4.0, 4.5, 11.0, .25, rng, drop=.3, density=16)

    # South side above Avenida Central -------------------------------------------
    SW, SE, NE = (-1840.04, 1919.29), (-1804.95, 1925.0), (-1802.81, 1905.58)
    G, H = B.pair(SW, SE)
    l, eave = G.width, 12.5
    hs = []
    for u in (.23, .365, .55, .69):
        a, b = u*l-.72, u*l+.72
        o = box(a, b, 7.2, 9.5)
        hs.append((o, .3))
        panes(G, o, -.3, 2, 3, ('Concrete', '5a3c28'), ('Glass', '76878a'), .06, .09)
        H.casing(OCH, a, b, 7.2, 9.5, w=.18, thick=.035, sill=False)
        H.box(OCH, a-.18, b+.18, 7.02, 7.2, 0, .035)  # flat band, the fourth side of the frame
        streaks(H, rng, a, b, 7.0, 3, damp, (.3, 1))
    o = box(.9*l-.62, .9*l+.62, 3.7, 5.05)
    hs.append((o, .3))
    plate(G, VOID, Polygon(o), -.3)
    bars(H, o, -.06, .15, LEAD, .03, 4)
    H.casing(OCH, o[0][0], o[2][0], 3.7, 5.05, w=.18, thick=.035, sill=False)
    H.box(OCH, o[0][0]-.18, o[2][0]+.18, 3.52, 3.7, 0, .035)
    c2 = .55*l
    o = arch(c2-1.05, c2+1.05, .1, 3.65, 1.05, 14)
    hs.append((o, .45))
    leaves(G, o, -.45, ('Concrete', '5b3a2c'), 4, 7)
    for s in (-1, 1):
        ext(H, ('Metal', 'b9bcbb'), disc(c2+s*.5, 1.7, .11, 8), -.4, -.33)
        H.box(('Metal', 'b9bcbb'), c2+s*.5-.05, c2+s*.5+.05, 1.35, 1.62, -.4, -.34)
        G.box(OCH, *sorted((c2+s*1.5, c2+s*2.0)), -.2, 6.1, 0, .12)
        H.box(OCH, *sorted((c2+s*1.44, c2+s*2.06)), -.2, .5, 0, .17)
        H.box(OCH, *sorted((c2+s*1.44, c2+s*2.06)), 5.92, 6.1, 0, .19)
        for k, q in enumerate((.1, .17)):
            H.box(T, *sorted((c2+s*1.02, c2+s*(1.38+q))), 3.45+k*.1, 3.55+k*.1, 0, q)
    G.cornice(OCH, 6.1, c2-2.1, c2+2.1, steps=((.16, .14), (.12, .24), (.12, .36)))
    H.box(('Concrete', 'cfc9bb'), c2-.13, c2+.13, 4.95, 5.15, 0, .12)
    H.box(('Concrete', '8d7a55'), c2-.035, c2+.035, 5.15, 5.85, .02, .08)
    H.box(('Concrete', '8d7a55'), c2-.22, c2+.22, 5.5, 5.57, .02, .08)
    wall(G, W, box(0, l, -2.6, eave), hs)
    G.cornice(('Concrete', 'ddcf9f'), eave-.42, 0, l, steps=((.12, .07), (.14, .15), (.14, .24)))
    H.box(('Concrete', 'd9d6cb'), .945*l, .99*l, 8.0, 8.8, 0, .03)
    streaks(H, rng, 1, l-1, eave-.45, 22, damp, (.5, 2.2))
    for _ in range(10):
        blot(H, rng, rng.uniform(5, l-1), rng.uniform(.3, 1), rng.uniform(.4, .9), [damp, ('Concrete', 'b5b3a9')], .45)
    for u, y, r in ((27, 6.1, .9), (30.5, 2.2, .7), (15, 4.2, .8), (33.5, 6.6, .6)):
        blot(H, rng, u, y, r, [('Concrete', 'e2e0d8')], .6)

    # East end on Calle 9a -------------------------------------------------------
    G, H = B.pair(SE, NE)
    l, m = G.width, 9.0
    big = arch(7.95, 10.05, 7.9, 10.75, .5, 10)
    hs = [(big, .5)]
    plate(G, VOID, Polygon(big), -.5)
    white = ('Metal', 'c9c4b8')
    bars(H, big, -.1, .26, white, .03, 6)
    for p, q in (((8.0, 7.95), (9.0, 9.0)), ((10.0, 7.95), (9.0, 9.0)), ((8.1, 10.2), (9.0, 9.0)), ((9.9, 10.2), (9.0, 9.0))):
        ribbon(H, white, [p, q], .035, -.1, -.07)
    for u, y0, h, w, louv in ((2.9, 3.3, 1.5, .55, True), (2.95, 8.7, 1.1, .45, False), (16.0, 3.6, 1.0, .42, True), (16.0, 8.7, 1.0, .42, False)):
        o = box(u-w, u+w, y0, y0+h)
        hs.append((o, .32))
        plate(G, VOID, Polygon(o), -.32)
        if louv:
            H.louvres(u-w, u+w, y0, y0+h, -.1, .15, ('Concrete', 'b9b7ae'), .16)
        else:
            bars(H, o, -.1, .15, LEAD, .025, 3)
        streaks(H, rng, u-w, u+w, y0, 3, damp, (.4, 1.4))
    gable = [(0, -3), (0, 13.1), (m-.45, 16.55), (m+.35, 16.6), (l, 13.1), (l, -3)]
    wall(G, W, gable, hs)
    ribbon(H, ('Concrete', 'b9b6ac'), gable[1:5], .12, -.5, .03)
    ext(G, W, [(0, 12.0), (0, 13.1), (m-.45, 16.55), (m+.35, 16.6), (l, 13.1), (l, 12.0)], -.5, -.02, back=True)
    cem = ('Concrete', '8f8a7f')
    for i in range(10):
        a, b = l*i/10, l*(i+1)/10
        G.box(cem, a, b, -3, -.25+.03*(i % 3 == 1), 0, .13)
        H.box(('Concrete', 'a39e92'), a, b, -.31, -.215+.03*(i % 3 == 1), .1, .17)
    for _ in range(9):
        u = rng.uniform(.4, l-.4)
        blot(H, rng, u, rng.uniform(-1.2, -.5), rng.uniform(.3, .7), [('Concrete', '7a7469'), ('Concrete', '5f5b50')], .4, .145, base='8f8a7f')
    for u in (1.5, 4.2, 6.6, 8.8, 9.6, 11, 13.5, 17.2):
        y = 13.1+3.4*(1-abs(u-m)/9.4)-.25
        streaks(H, rng, u-.5, u+.5, y, 3, ('Concrete', '8e8b82'), (.3, 1.5))
    for u, y, r in ((8.4, 15.9, .55), (9.7, 15.6, .6), (5, 11, .8), (12.5, 6, 1.0), (3.8, 6.9, .6), (13.9, 12.2, .7), (7, 2.5, .9)):
        blot(H, rng, u, y, r, [damp, ('Concrete', 'b4b2a8')] if y > 15 else [('Concrete', 'dcdad1')], .6)
    G.plants(8.2, 10.2, 16.0, .03, rng, drop=.8, density=9)
    for u, y, run in ((11.2, 5.5, 4.2), (5.2, .6, 3.2), (13.4, .2, 2.6), (8.7, 11.6, 3.5)):
        crack(None, rng, None, u, y, run)  # keeps the draws of the older cracks, so later stains stay put
    for k, (u, y, run, lean, w, forks) in enumerate(((11.2, 5.5, 3.1, .5, .011, 2), (5.2, .6, 2.2, -.7, .009, 0), (13.4, .2, 1.5, .9, .012, 1), (8.7, 11.6, 3.5, -.2, .01, 3))):
        grieta(H, Random(310+k), ('Concrete', ('b0ada3', 'bab7ad')[k % 2]), u, y, run, lean, w, forks)

    # North side: plain wall over the lower neighbours, and the sheet roof ---------
    NW = (-1836.78, 1899.95)
    G, H = B.pair(NE, NW)
    l = G.width
    hs = []
    for u in (5.5, 12.5, 19.5):
        o = box(u-.7, u+.7, 7.6, 9.6)
        hs.append((o, .3))
        panes(G, o, -.3, 2, 3, ('Concrete', '5a3c28'), ('Glass', '76878a'), .06, .09)
        H.box(T, u-.85, u+.85, 7.46, 7.6, 0, .1)
    wall(G, W, box(0, l, -2.6, eave), hs)
    G.cornice(T, eave-.3, 0, l, steps=((.14, .08), (.16, .18)))
    streaks(H, rng, 1, l-1, eave-.35, 18, damp, (.5, 2.5))
    zinc = ('Ground', '8c8f8c', 'zinc')
    ax = lambda p, q: ((p[0]+q[0])/2, (p[1]+q[1])/2)
    Wm, Em = at(F, c, -.9), ax(NE, SE)
    Em = shift(Em, axis(Em, Wm), .45)
    y, h = B.floor+eave+.02, B.floor+15.9
    se, ne = shift(SE, axis(SE, SW), .45), shift(NE, axis(NE, NW), .45)
    o, n_ = B.pair(SW, SE)[0].n, B.pair(NE, NW)[0].n
    sl = (h-y)/9.75
    off = lambda p, n, d: (p[0]+n[0]*d, p[1]+n[1]*d)
    L2 = dist(SW, se)
    B.core.face(zinc, (*off(SW, o, .42), y-.42*sl), (*off(se, o, .42), y-.42*sl), (*Em, h), (*Wm, h), uv=[(0, 0), (L2, 0), (L2, 10.7), (0, 10.7)][::1])
    B.core.face(zinc, (*off(ne, n_, .3), y-.3*sl), (*off(NW, n_, .3), y-.3*sl), (*Wm, h), (*Em, h), uv=[(0, 0), (L2, 0), (L2, 10.7), (0, 10.7)])
    dark = ('Concrete', '4d463d')
    for a, b, n in ((SW, se, o), (ne, NW, n_)):
        p, q = off(a, n, .42), off(b, n, .42)
        low = y-.42*sl
        B.core.face(dark, (*p, low-.09), (*q, low-.09), (*q, low), (*p, low))
        B.core.face(dark, (*q, low-.09), (*p, low-.09), (*a, y-.06), (*b, y-.06))
    B.near.bar(('Ground', '7b7d79', 'plain'), ax(Wm, Em), axis(Wm, Em), dist(Wm, Em), .5, h-.07, h+.05)

    # Terrace, forecourt, retaining walls and the three flights --------------------
    terrace(B, W, T)


def terrace(B, W, T):
    rng, scene = B.rng, B.scene
    GREY, CAP = ('Concrete', '8f897e'), ('Concrete', 'a8a297')
    PAVE, STEP = ('Ground', '8a8479', 'slab'), ('Ground', '7d756c', 'plain')
    church, chapel = B.shape, Polygon(scene.data['w1590457489']['points'])
    south = Polygon([(-1849.29, 1917.07), (-1845.74, 1917.74), (-1846.7, 1922.74), (-1824.06, 1927.27), (-1823.47, 1924.3), (-1819.0, 1925.2),
                     (-1819.58, 1928.2), (-1806.25, 1930.51), (-1807.0, 1930.3), (-1807.9, 1924.2), (-1840, 1918), (-1846, 1913)])
    f = axis((-1847.5, 1907.77), (-1843.61, 1908.41))
    s0, going, half = (-1847.75, 1908.85), .32, 2.325
    y = lambda p: scene.walk_y(*p)-B.floor
    # The lowest sidewalk point over the full width sets the risers; the slope swallows the first one uphill.
    low = min(y(shift(s0, f, -.2, half*k/4)) for k in range(-4, 5))-.02
    n = ceil(-low/.17)
    rise, run = -low/n, n*going
    south = union_all([south.buffer(0), Polygon([(-1824.0, 1926.0), (-1823.4, 1923.0), (-1818.8, 1923.8), (-1818.85, 1926.0)])])
    front = Polygon([(-1846.39, 1901.23), (-1847.4, 1906.52), (-1845.2, 1906.9), (-1845.95, 1911.55), (-1848.23, 1911.17), (-1849.29, 1917.07),
                     (-1844.0, 1917.5), (-1840.0, 1909), (-1839.5, 1902)])
    front = front.difference(Polygon([shift(s0, f, u, v) for u, v in ((-1, -half), (run, -half), (run, half), (-1, half))]))
    w1, w2 = (-1846.7, 1922.74), (-1824.06, 1927.27)
    a = axis((-1822.32, 1929.66), (-1821.22, 1923.98))
    foot, head = shift((-1822.1, 1928.6), a, 0), shift((-1822.1, 1928.6), a, 3.2)
    # The rubble returns stand 2.13 to 2.18 m west and 2.40 to 2.44 m east of this axis: the flight runs into both.
    lat0, lat1 = -2.2, 2.46
    flight = Polygon([shift(foot, a, u, v) for u, v in ((-1, lat0), (3.2, lat0), (3.2, lat1), (-1, lat1))])
    b = axis((-1804.7, 1927.95), (-1807.58, 1927.33))
    e0, e1 = (-1804.95, 1927.75), shift((-1804.95, 1927.75), b, 2.9)
    east = Polygon([shift(e0, b, u, v) for u, v in ((-3, -4), (2.9, -4), (2.9, 4), (-3, 4))])
    floor = union_all([south, front]).difference(union_all([church, chapel, flight, east, Polygon(scene.data['w1590457490']['points'])]))
    for g in polygons(floor.buffer(0)):
        if g.area > .3:
            B.lid(PAVE, g, 0)
    B.stairs(STEP, shift(foot, a, 0, (lat0+lat1)/2), shift(head, a, 0, (lat0+lat1)/2), lat1-lat0, y(foot), 0, 10)
    B.stairs(('Ground', '6f6a5c', 'plain'), e0, e1, 5.3, y(e0), 0, 9)
    # Weeds in low ragged clumps along the back of each tread; some climb a joint in the riser.
    own = Random(83)
    for i in range(1, 9):
        for _ in range(7):
            v = rng.uniform(-2.5, 2.5)
            green, size = rng.choice(('5d7d3a', '47632c', '7a9a4b')), rng.uniform(.06, .16)
            tread, spread = y(e0)*(1-i/9), own.uniform(.5, 2.6)*size
            climb = own.random() < .35
            for _ in range(own.randint(12, 28)):
                up = climb and own.random() < .4
                q = shift(e0, b, i*.322-(.012 if up else .015+abs(own.gauss(0, .035))), v+own.gauss(0, .03 if up else spread))
                h, t, k = B.floor+tread+(own.uniform(.02, .17) if up else .008), own.uniform(0, 2*pi), own.uniform(.025, .07)
                tip = [(q[0]+k*n*cos(t+g), q[1]+k*n*sin(t+g), h+o) for g, n, o in ((0, 1, own.uniform(.01, .045)), (2.2, .8, 0), (3.1, 1, own.uniform(0, .02)), (4.1, .8, 0))]
                B.near.face(('Ground', shade(green, own.uniform(.8, 1.15)), 'plain'), *tip)
    granite = ('Ground', '8b736a', 'plain')
    B.stairs(granite, s0, shift(s0, f, run), 2*half, low, 0, n)
    # The flight goes on for three steps below the finished sidewalk, so it also meets bare map terrain.
    B.stairs(granite, shift(s0, f, -3*going), s0, 2*half, low-3*rise, low, 3, foot=.3)
    # Each wall runs left to right as seen from the street.
    def muro(p, q, tl, tr, color, cap, thick=.35, name=None):
        F, N = B.pair(p, q)
        F.tint = N.tint = color[1]
        lo = min(y(p), y(q))-.6
        ext(F, color, [(0, lo), (0, tl), (F.width, tr), (F.width, lo)], -thick, 0, back=True)
        ribbon(N, cap, [(-.03, tl+.03), (F.width+.03, tr+.03)], .09, -thick-.05, .06)
        return F, N
    F, N = muro(w1, w2, .36, .42, GREY, CAP)
    rough = [('Concrete', '857f74'), ('Concrete', '989286'), ('Concrete', '7c766b')]
    for G, H, tp in ((F, N, .36), muro((-1819.58, 1928.2), (-1806.25, 1930.51), .6, .75, GREY, CAP)+(.6,)):
        for _ in range(int(G.width*.8)):
            u = rng.uniform(.6, G.width-.6)
            blot(H, rng, u, rng.uniform(B.street(G, u)+.3, tp-.35), rng.uniform(.25, .6), [rng.choice(rough)], .5)
        streaks(H, rng, .5, G.width-.5, tp, int(G.width*.7), ('Concrete', '6a655b'), (.3, 1.4))
        for u in (G.width*.17, G.width*.55, G.width*.86):
            H.box(('Concrete', '6d675d'), u-.11, u+.11, -.45, -.25, 0, .22)
            plate(H, VOID, Polygon(disc(u, -.35, .06, 8)), .225)
            streaks(H, rng, u-.1, u+.1, -.45, 2, ('Concrete', '4f4b43'), (.5, 1.1))
        for i in range(10):
            p, q = G.width*i/10, G.width*(i+1)/10
            H.box(('Concrete', '77715f'), p, q, -2.6, B.street(G, (p+q)/2)+.14, 0, .03)
    G, H = B.pair((-1819.58, 1928.2), (-1806.25, 1930.51))
    for u, lean in ((8.6, -.5), (4.2, .3)):
        crack(H, rng, ('Concrete', '4b463e'), u, -1.7, 2.1, .006, .03, lean)
    # Returns beside the side stairs, of old rubble.
    rub = ('Ground', '8a7d68', 'stone')
    # They stand 2 cm proud of the wall ends and 1.5 cm behind the street face, so no two surfaces share a plane.
    muro((-1824.037, 1927.255), (-1823.45, 1924.47), .415, .415, rub, CAP)
    muro((-1819.02, 1925.4), (-1819.597, 1928.185), .595, .595, rub, CAP)
    # White parapets of the forecourt with a blank panel each.
    for p, q in (((-1846.39, 1901.23), (-1847.4, 1906.52)), ((-1848.23, 1911.17), (-1849.29, 1917.07)), ((-1847.4, 1906.52), (-1844.06, 1907.1)), ((-1844.88, 1911.76), (-1848.23, 1911.17))):
        red = q[0] > p[0]+1 or p[0] > q[0]+3.3 or p == (-1844.88, 1911.76)
        if red:
            g = axis(p, q)
            p, q = shift(p, g, .015, .012), shift(q, g, -.015, .012)
        F, N = muro(p, q, .5-.012*red, .5-.012*red, W if not red else ('Ground', '8b736a', 'plain'), T)
        if not red:
            N.box(('Concrete', 'c9c6bb'), .5, 1.9, -.85, .2, 0, .04)
            N.quad(('Concrete', '9fb0ad'), .6, 1.8, -.75, .1, .055)
            N.box(('Concrete', 'bdbab0'), 3.3, 3.5, -.6, -.42, 0, .2)
            N.box(T, 0, F.width, -2, y(p)+.3, 0, .03)
    # Two lamp posts behind the parapets.
    for p in ((-1846.6, 1906.0), (-1847.5, 1912.1)):
        f = B.floor
        turned(B.near, BLACK, p, [(.17, f), (.17, f+.2), (.1, f+.35), (.1, f+.7), (.055, f+.8), (.045, f+2.9), (.09, f+2.95), (.05, f+3.05)], 8)
        turned(B.near, ('Glass', 'd9d3b8'), p, [(.1, f+3.05), (.17, f+3.45)], 6)
        turned(B.near, BLACK, p, [(.21, f+3.45), (.14, f+3.58), (.05, f+3.66), (.01, f+3.8)], 6)
    # Shade-net fence on the west half of the terrace.
    F, N = B.pair(shift(w1, axis(w1, w2), 2.2), shift(w1, axis(w1, w2), 15.2))
    net = ('Metal', '202425')
    n = 7
    for i in range(n+1):
        u = F.width*i/n
        N.box(('Metal', '5b5f5e'), u-.025, u+.025, .2, 1.75, -.45, -.4, back=True)
        if i < n:
            v = F.width*(i+1)/n
            line = [(u, 1.5), ((u+v)/2, 1.4), (v, 1.5)]
            ext(N, net, [(u, .3)]+line+[(v, .3)], -.44, -.42, back=True)
    # Pier and weathered stone urn at the Calle 9a steps.
    F, N = B.pair((-1807.007, 1930.42), (-1806.157, 1930.57))
    F.box(W, 0, F.width, y((-1806.5, 1930.5))-.6, 1.35, -.85, 0, back=True)
    N.box(T, -.06, F.width+.06, 1.35, 1.45, -.91, .06, back=True)
    k, f = at(F, F.width/2, -.42), B.floor+1.45
    turned(B.near, ('Ground', '5d574b', 'plain'), k, [(.2, f), (.2, f+.12), (.13, f+.2), (.3, f+.45), (.34, f+.85), (.27, f+1.05), (.33, f+1.12), (.2, f+1.25), (.12, f+1.4), (.02, f+1.5)], 18)


# Capilla de la Virgen del Campanario ------------------------------------------------
def capilla(scene):
    W, T = ('Concrete', 'efede6'), ('Concrete', 'dedbd1')
    B = Obra(scene, 'w1590457489', 'Capilla de la Virgen del Campanario', 15.12, W)
    rng, damp, WOOD_ = B.rng, ('Concrete', 'd0cec6'), ('Concrete', '6b4226')
    NW, SW, SE, NE = (-1853.33, 1916.32), (-1854.29, 1921.32), (-1846.7, 1922.74), (-1845.74, 1917.74)
    ew, es = axis(NW, NE), axis(NW, SW)
    P = lambda e, s: (NW[0]+ew[0]*e+es[0]*s, NW[1]+ew[1]*e+es[1]*s)
    F, N = B.pair(NW, SW)
    L = F.width
    c = L/2
    o = arch(c-.82, c+.82, .08, 2.35, .82, 14)
    wall(F, W, box(0, L, -1, 4.5), [(o, .4)])
    leaves(F, box(c-.82, c+.82, .08, 2.3), -.4, WOOD_, 2, 3)
    plate(F, VOID, Polygon(arch(c-.82, c+.82, 2.3, 2.35, .82, 14)), -.4)
    N.fanlight(c-.82, c+.82, 2.35, .82, -.36, WOOD_, 7)
    for s in (-1, 1):
        u = c+s*.41
        ext(N, ('Glass', '2b2622'), disc(u, 1.55, .22, 14, 2.0), -.34, -.33)
        ribbon(N, ('Concrete', '7d5233'), disc(u, 1.55, .25, 14, 1.9)+[disc(u, 1.55, .25, 14, 1.9)[0]], .05, -.34, -.3)
        for k in (-.1, 0, .1):
            N.box(BLACK, u+k-.008, u+k+.008, 1.2, 1.9, -.33, -.315)
        # Paired pilasters on block plinths.
        for a, out in ((1.42, .22), (1.98, .32)):
            u = c+s*a
            F.box(W, u-.2, u+.2, .5, 3.55, 0, out)
            F.box(T, u-.28, u+.28, -1, .42, 0, out+.1)
            N.box(T, u-.24, u+.24, .42, .52, 0, out+.05)
            N.box(T, u-.25, u+.25, 3.28, 3.38, 0, out+.06)
            N.box(T, u-.29, u+.29, 3.44, 3.56, 0, out+.1)
        for k, q in enumerate((.06, .12, .18)):
            N.box(T, *sorted((c+s*.8, c+s*(1.16+q))), 2.12+k*.08, 2.2+k*.08, 0, .1+q)
        N.box(T, *sorted((c+s*.84, c+s*1.14)), 0, 2.12, 0, .07)
        # Inverted pyramid shelf on the outer pilaster.
        u, f = c+s*1.98, B.floor
        y = 1.86
        F.box(T, u-.3, u+.3, y+.28, y+.4, .3, .78, N.part)
        N.box(T, u-.25, u+.25, y+.18, y+.28, .3, .72)
        q = lambda w, h, d: [F.at(u-w, h, .3), F.at(u+w, h, .3), F.at(u+w, h, .3+d), F.at(u-w, h, .3+d)]
        lo, hi = q(.05, y-.2, .08), q(.22, y+.18, .38)
        for i in range(4):
            B.near.face(T, lo[i], lo[i-1], hi[i-1], hi[i])
    N.casing(T, c-.84, c+.84, 2.35, 2.37, w=.2, thick=.12, rise=.84, sill=False, key=True, n=14)
    N.casing(T, c-1.04, c+1.04, 2.37, 2.39, w=.1, thick=.2, rise=1.05, sill=False, n=14)
    # Two entablatures, then the heavy stepped pediment.
    F.cornice(T, 3.56, c-2.35, c+2.35, steps=((.1, .36), (.1, .46), (.1, .56)))
    F.box(W, c-2.25, c+2.25, 3.86, 4.12, -.2, .34)
    F.cornice(T, 4.12, c-2.4, c+2.4, steps=((.1, .42), (.11, .54), (.12, .68)))
    lo = 4.45
    tri = [(c-2.55, lo), (c-2.55, lo+.2), (c-1.9, lo+.55), (c-1.2, lo+.72), (c-.95, lo+1.0), (c, lo+1.4), (c+.95, lo+1.0), (c+1.2, lo+.72), (c+1.9, lo+.55), (c+2.55, lo+.2), (c+2.55, lo)]
    # Everything ends flush with the side walls: the corner on Avenida Central is bare.
    tri = [(min(max(u, 0), L), y) for u, y in tri]
    ext(F, W, tri, -.35, .3, back=True)
    edge = tri[1:-1]
    strip(F, T, edge, .16, -.38, .5)
    strip(N, T, [(u, y+.12) for u, y in edge], .09, -.4, .66)
    ext(N, ('Concrete', 'cdc6b4'), [(c-.24, lo+.62), (c+.24, lo+.62), (c+.24, lo+.35), (c, lo+.1), (c-.24, lo+.35)], .3, .38)
    ext(N, ('Concrete', 'bcae8c'), [(c-.2, lo+.66), (c+.2, lo+.66), (c+.25, lo+.9), (c+.08, lo+.8), (c, lo+.95), (c-.08, lo+.8), (c-.25, lo+.9)], .3, .38)
    B.stone_cross(at(F, c, .1), lo+1.45, .75, F.a, T, .11)
    for a, b in ((.3, c-1.25), (c+1.25, L-.3)):
        streaks(N, rng, a, b, 3.52, 3, damp, (.3, 1))
    # South wall on Avenida Central.
    G, H = B.pair(SW, SE)
    l, cut = G.width, 4.1
    d = 2.3
    # The threshold stands 20 cm over the sidewalk, behind one low step.
    walk = B.street(G, d)
    sill = walk+.2
    side = box(d-.48, d+.48, sill, 2.45)
    wall(G, W, [(0, -1), (0, 4.6), (d, 5.3), (cut, 4.5), (cut, -1)], [(side, .25)])
    wall(G, W, box(cut, l, -1, 6.25))
    plate(G, WOOD_, Polygon(side), -.25)
    for s in (-1, 1):
        u = d+s*.24
        H.box(('Concrete', '7c5033'), u-.19, u+.19, sill+.1, 1.05, -.25, -.21)
        # Square panel with cut corners below, glass with cut lower corners above.
        cut8 = lambda w, h: [(u-w+.05, .66-h), (u-w, .71-h), (u-w, .61+h), (u-w+.05, .66+h), (u+w-.05, .66+h), (u+w, .61+h), (u+w, .71-h), (u+w-.05, .66-h)]
        ext(H, ('Concrete', '8a5b3b'), cut8(.16, .25), -.21, -.185)
        ext(H, ('Concrete', '5a361f'), cut8(.12, .21), -.185, -.18)
        pane = lambda o: [(u-.09, 1.22-o), (u-.15-o, 1.3-o), (u-.15-o, 2.3+o), (u+.15+o, 2.3+o), (u+.15+o, 1.3-o), (u+.09, 1.22-o)]
        ext(H, ('Concrete', '8a5b3b'), pane(.03), -.25, -.225)
        ext(H, ('Glass', '241f1c'), pane(0), -.225, -.22)
        G.box(W, *sorted((d+s*.52, d+s*.86)), walk+.46, 3.0, 0, .07)
        G.box(T, *sorted((d+s*.5, d+s*.98)), -1, walk+.4, 0, .15)
        H.box(T, *sorted((d+s*.5, d+s*.94)), walk+.4, walk+.48, 0, .12)
        finial(B, at(G, d+s*.78, .16), 3.28, .62, T, .13)
    G.box(W, d-.86, d+.86, 2.5, 2.95, 0, .07)
    G.cornice(T, 2.98, d-1.0, d+1.0, steps=((.08, .1), (.1, .2), (.1, .3)))
    stone = ('Concrete', 'bdb9ad')
    G.box(stone, d-.5, d+.5, -1, sill-.03, 0, .06)
    umbral(G, stone, d-.48, d+.48, sill, .25)
    # One step, then two more below the finished sidewalk for bare map terrain.
    for k, top in enumerate((walk+.1, walk-.1, walk-.3)):
        G.box(stone, d-.66-.12*k, d+.66+.12*k, -1, top, 0, .42+.3*k, None if k == 0 else H.part)
    H.box(W, d-.24, d+.24, 3.26, 3.95, 0, .2)
    ext(H, ('Concrete', 'bcb9af'), arch(d-.11, d+.11, 3.42, 3.68, .11, 6), .2, .205)
    for s in (-1, 1):
        turned(B.near, T, at(G, d+s*.19, .24), [(.055, B.floor+3.26), (.055, B.floor+3.34), (.035, B.floor+3.38), (.032, B.floor+3.82), (.055, B.floor+3.87), (.055, B.floor+3.95)], 8)
    H.box(T, d-.3, d+.3, 3.95, 4.02, 0, .25)
    ext(H, T, [(d-.34, 4.02), (d+.34, 4.02), (d, 4.42)], 0, .26)
    ribbon(H, W, [(0, 4.63), (d, 5.33), (cut, 4.53)], .08, -.2, .05)
    G.box(W, l-.55, l, -1, 2.3, 0, .22)
    H.box(T, l-.6, l+.05, 2.3, 2.42, 0, .28)
    H.box(T, .62, .72, 4.56, 4.64, 0, .16)
    blot(H, rng, 5.3, 1.1, .8, [damp], .5)
    blot(H, rng, 6.4, 3.2, .6, [('Concrete', 'e3e1d8')], .6)
    streaks(H, rng, 4.3, l-.3, 6.2, 7, damp, (.4, 1.6))
    # North and rear walls.
    G, H = B.pair(NE, NW)
    wall(G, W, [(l-cut, -1), (l-cut, 4.5), (l-d, 5.3), (l, 4.6), (l, -1)])
    wall(G, W, box(0, l-cut, -1, 6.25))
    ribbon(H, W, [(l-cut, 4.53), (l-d, 5.33), (l, 4.63)], .08, -.2, .05)
    streaks(H, rng, .3, l-.3, 4.4, 9, damp, (.4, 1.6))
    wall(B.pair(SE, NE)[0], W, box(0, L, -1, 6.25))
    wall(B.pair(P(cut, 0), P(cut, L))[0], W, box(0, L, 4.4, 6.25))
    # Low plastered gable over the front part, ridge across.
    lime = ('Concrete', 'd9d7cd')
    h = lambda y: B.floor+y
    r0, r1 = P(d, 0), P(d, L)
    B.core.face(lime, (*P(0, L), h(4.6)), (*P(0, 0), h(4.6)), (*r0, h(5.3)), (*r1, h(5.3)))
    B.core.face(lime, (*P(cut, 0), h(4.5)), (*P(cut, L), h(4.5)), (*r1, h(5.3)), (*r0, h(5.3)))
    # Cube, heavy cornice, concave base, four-sided lantern, dome and point.
    ring = list(orient(Polygon([P(cut, 0), P(l, 0), P(l, L), P(cut, L)]), 1).exterior.coords)[:-1]
    y = B.collar(ring, T, 6.15, ((.12, .08), (.14, .18), (.12, .28)))
    m = P((cut+l)/2, c)
    sq = lambda a: [shift(m, ew, i*a, j*a) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    loft(B.core, lime, [[(*p, h(y)) for p in grow(ring, .28)], [(*p, h(y+.12)) for p in sq(1.5)]])
    steps = ((1.5, 0.1), (1.5, .3), (1.42, .34), (1.18, .5), (1.0, .75), (.92, 1.0), (.98, 1.04), (.98, 1.12), (.86, 1.16), (.8, 1.2))
    loft(B.core, [W, T, W, W, W, W, T, T, W], [[(*p, h(y+v)) for p in sq(a)] for a, v in steps])
    b0 = y+1.2
    for A, K in B.sides(sq(.72)):
        e = A.width/2
        o = box(e-.2, e+.2, b0+.22, b0+.9)
        wall(A, W, box(0, A.width, b0-.05, b0+1.3), [(o, .12)])
        plate(A, ('Glass', '5b6a6b'), Polygon(o), -.12)
        K.casing(T, e-.2, e+.2, b0+.22, b0+.9, w=.07, thick=.03)
        brow = [(-.1, b0+1.1)]+arc(e-.45, e+.45, b0+1.14, .3, 8)+[(A.width+.1, b0+1.1)]
        ribbon(A, T, brow, .12, -.05, .14)
        ext(A, W, [(0, b0+1.1)]+arc(e-.45, e+.45, b0+1.14, .28, 8)+[(A.width, b0+1.1)], -.5, .02)
    f = h(b0+1.28)
    turned(B.core, W, m, [(.95, f-.05), (.95, f+.02), (.84, f+.06), (.8, f+.34), (.6, f+.64), (.32, f+.8), (.2, f+.84)], 12)
    turned(B.core, T, m, [(.24, f+.82), (.26, f+.95), (.16, f+1.02), (.01, f+1.6)], 8)


scene = Scene(__file__, 1673)
la_merced(scene)
capilla(scene)
san_jose(scene)
san_felipe(scene)
flush()
scene.build('La Merced with its terrace, Capilla de la Virgen del Campanario, San José and San Felipe Neri. Heights and hidden sides are estimates.',
            190000, 9000, 18)
