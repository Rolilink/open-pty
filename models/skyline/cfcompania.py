# SPDX-License-Identifier: GPL-3.0-or-later
"""Casco Antiguo: ruins of La Compañía de Jesús, Arco Chato and the former chapel of Santo Domingo.

Mapped: the three outlines, their neighbours and the terrain.
Observed in open photos: both church fronts, the bell tower, the long wall on
Calle 7a, the inner west wall of La Compañía, the flat arch and nave of Santo
Domingo, the yard wall on Calle 3a, the sanctuary wall, and the gable, south
side and patio gallery of the whitewashed chapel.
Inferred: north wall and outer west wall of La Compañía, inside and north face of its tower,
north-east annexe of Santo Domingo with its closed doorway, most of the patio wings, the small
north-east room and every wall top and roof seen from above.
Sizes are read by eye from photos. The mapped heights of the three are wrong.

Walls are cut from polygons in the plane of each front: u metres from the left
as seen from outside, y metres over a datum, d metres outward. Lime, soot and
plaster are contour lines of a seeded wear field, denser where photos show them.
Flags and cobbles close the strip between the street floors and both fronts.
"""
from contextlib import contextmanager
from math import asin, atan2, ceil, cos, dist, floor, hypot, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import (LineString, Point, Polygon, box, constrained_delaunay_triangles, get_parts,
                     set_precision, union_all)
from shapely.affinity import scale
from shapely.geometry.polygon import orient
from shapely.prepared import prep

from casco_kit import Building, Front, arc, shade
from street_kit import Scene, axis, blend, planar, polygons, shift

scene = Scene(__file__, 1538)
rng = scene.rng


@contextmanager
def aside(seed, skip=0):
    """Random numbers of its own for one detail. The masonry that follows keeps its pattern.

    skip steps over that many words of the common stream, where a detail used to draw from it.
    """
    state = rng.getstate()
    rng.seed(seed)
    yield
    rng.setstate(state)
    for _ in range(skip):
        rng.getrandbits(32)


def G(code, finish='plain'):
    return 'Ground', code, finish


def tint(color, other, t):
    return (color[0], blend(color[1], other, t), *color[2:])


# Masonry ---------------------------------------------------------------------
RUBBLE, DARKRUB = G('927e6b', 'stone'), G('776a5b', 'stone')
ASHLAR, BRICK, OLDBRICK = G('867868', 'paver'), G('a17b67', 'block'), G('8f5f4d', 'block')
PLAIN_BRICK, PALE_BRICK, MORTAR = G('96604d'), G('b98a72'), G('b3a088')
LIME, WHITE, SHADEWHITE = ('Concrete', 'e7e8e4'), ('Concrete', 'eeeeea'), ('Concrete', 'd3d6d4')
GATE, GREEN = ('Metal', '26332e'), ('Metal', '2f6146')
DOOR, LEAFDOOR = ('Concrete', '1d4a37'), ('Concrete', '265640')
TILE, TEJA = G('a5573f', 'paver'), G('b9603f', 'teja')
BLACK = '39342d'
TIMBER = ('Concrete', '5f3121')
STONES = ('6f6a57', 'a78c66', '80594a', '9a8a76', '7c8070', 'b39a78', '66594e')
# Metres of wall per finish unit. Colonial brick is long and thin, ashlar is large.
UNITS = dict(block=(.78, 1.42), paver=(.74, .52), stone=(1.25, 1.25))


def laid(color, s, t):
    a, b = UNITS.get(color[2] if len(color) > 2 else '', (1, 1))
    return s*a, t*b


def head(u0, u1, y0, spring, rise, n=10):
    """Opening with an arched or square head."""
    top = arc(u0, u1, spring, rise, n)[::-1] if rise else [(u1, spring), (u0, spring)]
    return Polygon([(u0, y0), (u1, y0), *top])


def rect(u0, u1, y0, y1):
    return Polygon([(u0, y0), (u1, y0), (u1, y1), (u0, y1)])


def disc(u, y, ru, ry, n=16):
    return Polygon([(u+ru*cos(tau*i/n), y+ry*sin(tau*i/n)) for i in range(n)])


def skin(f, color, shape, d, part=None, back=False):
    """Flat piece of wall of any outline."""
    part = part or f.part
    for poly in polygons(set_precision(shape, 1e-3)):
        for t in get_parts(constrained_delaunay_triangles(poly)):
            p, q, r = t.exterior.coords[:3]
            cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(cross) < 2e-5:
                continue
            pts = (p, r, q) if (cross > 0) != back else (p, q, r)
            part.face(color, *[f.at(u, y, d) for u, y in pts], uv=[laid(color, u, y) for u, y in pts])


def rim(f, color, ring, d0, d1, part=None, skip=None):
    """Faces square to the wall along a ring that keeps the body on its left."""
    part, run = part or f.part, 0
    for p, q in zip(ring, ring[1:]):
        size = dist(p, q)
        if size > 2e-3 and not (skip and skip(p, q)):
            part.face(color, f.at(*p, d1), f.at(*q, d1), f.at(*q, d0), f.at(*p, d0),
                      uv=[laid(color, *v) for v in ((d1, run), (d1, run+size), (d0, run+size), (d0, run))])
        run += size


def body(f, color, shape, d0, d1, through=(), blind=(), back=None, jamb=None, edge=None, paint=(), part=None,
         skip=None, ends=True, soft=True):
    """Masonry from depth d0 to d1. through are openings, blind are recesses drawn by others.

    Without a part the full wall is a close-up mesh, with a plain core hidden
    inside it that stands in for it from further away.
    """
    if part is None:
        part = f.near
        core(f, color, shape, d0, d1, through, blind, back)
    solid = shape.difference(union_all(list(through))) if through else shape
    solid = set_precision(solid, 1e-3)
    front = solid.difference(union_all(list(blind))) if blind else solid
    fade = [(zone.buffer(k, quad_segs=1), (*tone_[:1], blend(color[1], tone_[1], t), *tone_[2:]))
            for k, t in ((.13, .66), (.3, .33)) for zone, tone_ in paint] if soft else []
    for patch_, tone_ in [*paint, *fade]:
        skin(f, tone_, front.intersection(patch_), d1, part)
        front = front.difference(patch_)
    skin(f, color, front, d1, part)
    if back:
        skin(f, back, solid, d0, part, True)
    lo, _, hi, _ = shape.bounds
    hide = (lambda p, q: (skip and skip(p, q)) or (not ends and (p[0] == q[0] and p[0] in (round(lo, 3), round(hi, 3)))))
    for poly in polygons(solid):
        poly = orient(poly, 1)
        outer = [tuple(round(v, 3) for v in p) for p in poly.exterior.coords]
        # Openings that reach the foot of the wall belong to the outer ring.
        holes = union_all(list(through)).boundary if through else None
        inner = lambda p, q: holes is not None and holes.distance(Point((p[0]+q[0])/2, (p[1]+q[1])/2)) < .004
        rim(f, edge or color, outer, d0, d1, part, lambda p, q: inner(p, q) or hide(p, q))
        rim(f, jamb or color, outer, d0, d1, part, lambda p, q: not inner(p, q))
        for ring in poly.interiors:
            rim(f, jamb or color, list(ring.coords), d0, d1, part)


def core(f, color, shape, d0, d1, through, blind, back):
    """Plain wall just inside the detailed one, with the same openings."""
    wide = lambda holes: [h.buffer(.05, join_style='mitre').simplify(.04) for h in holes]
    solid = shape.buffer(-.05, join_style='mitre').simplify(.045)
    if solid.is_empty or d1-d0 < .2:
        skin(f, color, shape.simplify(.1), d1-.03)
        return
    solid = solid.difference(union_all(wide(through))) if through else solid
    front = solid.difference(union_all(wide(blind))) if blind else solid
    skin(f, color, front, d1-.045)
    if back:
        skin(f, back, solid, d0+.03, back=True)
    for poly in polygons(solid):
        poly = orient(poly, 1)
        for ring in (poly.exterior, *poly.interiors):
            # The foot of a wall is under the ground.
            rim(f, color, list(ring.coords), d0+.03, d1-.045, skip=lambda p, q: abs(p[1]-q[1]) < .02 and p[1] < shape.bounds[1]+.3)


def sunk(f, color, shape, d, depth, jamb, part=None):
    """Flat recess: a door, a shutter or a blind arch."""
    skin(f, color, shape, d-depth, part)
    rim(f, jamb, list(orient(shape, 1).exterior.coords)[::-1], d-depth, d, part)


def apse(f, color, u0, u1, y0, spring, d, depth, part=None, shell=None, n=8, m=4, foot=None, rise=None, dome=None):
    """Round-backed niche with a half dome. shell gives alternate flutes another colour."""
    part = part or f.near
    c, r = (u0+u1)/2, (u1-u0)/2
    rise = r if rise is None else rise
    plan = lambda t, k: (c-r*k*cos(t), d-depth*k*sin(t))
    for i in range(n):
        s, t = pi*i/n, pi*(i+1)/n
        (a, da), (b, db) = plan(s, 1), plan(t, 1)
        w = (i*r*pi/n, (i+1)*r*pi/n)
        part.face(color, f.at(b, y0, db), f.at(a, y0, da), f.at(a, spring, da), f.at(b, spring, db),
                  uv=[laid(color, *v) for v in ((w[1], y0), (w[0], y0), (w[0], spring), (w[1], spring))])
        for j in range(m):
            lo, hi = pi/2*j/m, pi/2*(j+1)/m
            tone_ = shell if shell and i % 2 else dome or color
            pts = []
            for (g, k) in ((t, lo), (s, lo), (s, hi), (t, hi)):
                u, e = plan(g, cos(k))
                pts.append(((u, spring+rise*sin(k), e), (r*g, spring+rise*k)))
            if j == m-1:
                pts = pts[:3]
            part.face(tone_, *[f.at(*p) for p, _ in pts], uv=[laid(color, *v) for _, v in pts])
    ring = [plan(pi*i/n, 1) for i in range(n+1)]
    for p, q in zip(ring, ring[1:]):
        if dist(p, (c, d)) > 1e-6:
            part.face(foot or color, f.at(c, y0, d), f.at(p[0], y0, p[1]), f.at(q[0], y0, q[1]))


def plate(f, color, shape, y0, y1, part=None, under=True):
    """Level slab of any outline in (u, d). Cornices keep clean mitres this way."""
    part = part or f.part
    for poly in polygons(set_precision(shape, 1e-3)):
        poly = orient(poly, 1)
        for t in get_parts(constrained_delaunay_triangles(poly)):
            p, q, r = t.exterior.coords[:3]
            cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(cross) < 2e-5:
                continue
            pts = (p, q, r) if cross > 0 else (p, r, q)
            part.face(color, *[f.at(u, y1, d) for u, d in pts], uv=[laid(color, *v) for v in pts])
            if under:
                part.face(color, *[f.at(u, y0, d) for u, d in pts[::-1]], uv=[laid(color, *v) for v in pts[::-1]])
        for ring in (poly.exterior, *poly.interiors):
            run = 0
            for p, q in zip(ring.coords, ring.coords[1:]):
                size = dist(p, q)
                part.face(color, f.at(p[0], y0, p[1]), f.at(q[0], y0, q[1]), f.at(q[0], y1, q[1]), f.at(p[0], y1, p[1]),
                          uv=[laid(color, *v) for v in ((run, y0), (run+size, y0), (run+size, y1), (run, y1))])
                run += size


def entablature(f, u0, u1, y, steps, d=0, breaks=(), half=.34, extra=.3, part=None, ends=0):
    """Stepped moulding that breaks forward over the given axes. steps are (height, projection, colour)."""
    if part is None:
        wide, rise = max(s[1] for s in steps), sum(s[0] for s in steps)
        f.box(steps[-2][2], u0, u1, y+rise*.72, y+rise-.03, d-.1, d+wide*.7)
        part = f.near
    for h, out, color in steps:
        shape = [box(u0-out*ends, d-.1, u1+out*ends, d+out)]
        shape += [box(c-half-out*.5, d-.1, c+half+out*.5, d+out+extra) for c in breaks]
        plate(f, color, union_all(shape).intersection(box(u0-out*ends, -99, u1+out*ends, 99)), y, y+h, part)
        y += h
    return y


def band(f, color, c, spring, r0, r1, d, out, rise=1., n=12, part=None, legs=0):
    """Raised half ring round an arch, with optional legs below the spring."""
    outer = [(c-r1*cos(pi*i/n), spring+r1*rise*sin(pi*i/n)) for i in range(n+1)]
    inner = [(c-r0*cos(pi*i/n), spring+r0*rise*sin(pi*i/n)) for i in range(n+1)]
    if legs:
        outer = [(c-r1, spring-legs), *outer, (c+r1, spring-legs)]
        inner = [(c-r0, spring-legs), *inner, (c+r0, spring-legs)]
    body(f, color, Polygon(outer+inner[::-1]).buffer(0), d-.02, d+out, part=part or f.near)


def voussoirs(f, curve, width, colors, d, count, gap=.16, part=None, flip=False):
    """Bricks on edge along any curve. curve(t) gives a point and the unit normal."""
    for i in range(count):
        a, b = (i+gap/2)/count, (i+1-gap/2)/count
        (p, n), (q, m) = curve(a), curve(b)
        pts = [q, p, (p[0]+n[0]*width, p[1]+n[1]*width), (q[0]+m[0]*width, q[1]+m[1]*width)]
        (part or f.near).face(rng.choice(colors), *[f.at(*v, d) for v in (pts[::-1] if flip else pts)])


def ringcurve(c, y, r, rise=1., a=0., b=pi):
    def at(t):
        g = a+(b-a)*t
        x, v = -cos(g), sin(g)
        size = hypot(x*rise, v)
        return (c+r*x, y+r*rise*v), (x*rise/size, v/size)
    return at


def brickarch(f, c, spring, r, w=.28, d=0, rise=1., out=.03, n=None, mortar=MORTAR, colors=None, segments=12):
    """Mortar ring with bricks standing round an opening."""
    band(f, mortar, c, spring, r, r+w, d, out, rise, segments)
    colors = colors or [G('8f4c38'), G('a55f47'), G('7c4636'), G('b17458')]
    voussoirs(f, ringcurve(c, spring, r+.015, rise), w-.03, colors, d+out+.012, n or round(pi*r*(1+rise)/2/.085))


def column(f, color, u, d, y0, y1, r, tip=None, sides=10, part=None, drums=()):
    """Round shaft. drums are alternating colours, one band each. Tall ones keep a plain core."""
    part = part or f.near
    (x, z, lo), (_, _, hi) = f.at(u, y0, d), f.at(u, y1, d)
    tip = r*.88 if tip is None else tip
    if y1-y0 > 2:
        f.part.post(color or drums[2], (x, z), (x, z), lo, hi, r*.9, tip*.9, 5, False)
    if not drums:
        part.post(color, (x, z), (x, z), lo, hi, r, tip, sides)
        return
    n = len(drums)
    for i, tone_ in enumerate(drums):
        a, b = i/n, (i+1)/n
        bulge = 1.04 if i % 2 else 1
        part.post(tone_, (x, z), (x, z), lo+(hi-lo)*a, lo+(hi-lo)*b, (r+(tip-r)*a)*bulge, (r+(tip-r)*b)*bulge, sides, i == 0)


def block(f, color, u, d, w, y0, y1, part=None, depth=None):
    depth = depth or w
    f.box(color, u-w/2, u+w/2, y0, y1, d-depth/2, d+depth/2, part or f.near, True)


def spire(f, color, u, d, w, y0, y1, part=None, ball=0):
    part = part or f.near
    base = [f.at(u+i*w/2, y0, d+j*w/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    k = .12 if ball else .02
    top = [f.at(u+i*w*k, y1, d+j*w*k) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    part.solid(color, base, top)
    if ball:
        x, z, h = f.at(u, y1, d)
        part.post(color, (x, z), (x, z), h, h+ball, ball*.35, ball*.6, 6)
        part.post(color, (x, z), (x, z), h+ball, h+ball*1.9, ball*.6, ball*.12, 6)


def boss(f, color, u0, u1, y0, y1, d0, d1, inset=.05, part=None):
    """Rough block whose face is smaller than its bed."""
    j = lambda: rng.uniform(.3, 1.6)*inset
    lo = [(u0, y0), (u0, y1), (u1, y1), (u1, y0)]
    hi = [(u0+j(), y0+j()), (u0+j(), y1-j()), (u1-j(), y1-j()), (u1-j(), y0+j())]
    part = part or f.near
    # Clockwise as seen from the street.
    part.face(color, *[f.at(*p, d1) for p in hi])
    for i in range(4):
        part.face(color, f.at(*lo[i-1], d0), f.at(*lo[i], d0), f.at(*hi[i], d1), f.at(*hi[i-1], d1))


def boulder(f, color, u0, u1, y0, y1, d0, d1, part=None, plain=False, seen=True):
    """Large worn block: a soft outline that bulges towards the middle."""
    part, c, m, a, b = part or f.near, (u0+u1)/2, (y0+y1)/2, (u1-u0)/2, (y1-y0)/2
    wear_ = [rng.uniform(.3, 1.6) for _ in range(8)]
    lean = (wear_[0]-wear_[3])*.02
    def ring(k, lose):
        out = []
        for (x, y), j in zip(CORNERS, wear_):
            s = 1-lose*j
            # The short side loses less, so long blocks keep their ends.
            out.append((c+x*(a-(1-k)*b*1.3)*s, m+lean+y*b*k*s))
        return out
    if not seen:
        return
    deep = d1-d0
    rows = [(ring(1.03, .05), d0), (ring(.97, .06), d0+deep*.7), (ring(.72, .07), d1)]
    if plain:
        rows = [rows[0], (ring(.82, .07), d1)]
    for (lo, e), (hi, g) in zip(rows, rows[1:]):
        for i in range(8):
            part.face(color, f.at(*lo[i-1], e), f.at(*lo[i], e), f.at(*hi[i], g), f.at(*hi[i-1], g))
    part.face(color, *[f.at(*p, d1) for p in rows[-1][0]])


CORNERS = ((1, -.55), (.8, -1), (-.78, -1), (-1, -.58), (-1, .55), (-.82, 1), (.78, 1), (1, .6))


def flare(f, color, near_, far_, d1, d0, part=None):
    """Sides of an opening that widens from one ring at depth d1 to another at d0. Both run clockwise."""
    for (p, q), (v, w) in zip(zip(near_, near_[1:]), zip(far_, far_[1:])):
        (part or f.near).face(color, f.at(*p, d1), f.at(*q, d1), f.at(*w, d0), f.at(*v, d0))


def stones(f, region, d, colors, density=.3, course=(.2, .33), size=(.24, .5), part=None, out=.018, back=False, calm=.45, keep=None):
    """Single stones picked out in courses, a little proud of the finish.

    keep is the real outline of a broken wall: no stone may leave it.
    """
    keep = keep and prep(keep)
    part, (west, low, east, high) = part or f.near, region.bounds
    fits, y = prep(region.buffer(-.02)), low
    while y < high:
        h, u = rng.uniform(*course), west+rng.uniform(-.3, 0)
        while u < east:
            w = rng.uniform(*size)
            if rng.random() < density:
                e, g = (w*.5-.014, h*.5-.012) if density >= 1 else (w*.5-.025, h*.5-.02)
                n, pts = rng.choice((5, 6, 6, 7)), []
                turn = rng.uniform(0, tau)
                for i in range(n):
                    t = turn-tau*i/n+rng.uniform(-.2, .2)
                    s = (abs(cos(t))**3+abs(sin(t))**3)**(-1/3)*rng.uniform(.82, 1)
                    pts.append((u+w/2+e*s*cos(t), y+h/2+g*s*sin(t)))
                if density >= 1:
                    # Full masonry: every stone fills its bed up to a dark joint.
                    pts = []
                    for i in range(8):
                        t = .2-tau*i/8+rng.uniform(-.14, .14)
                        s = (abs(cos(t))**9+abs(sin(t))**9)**(-1/9)*rng.uniform(.86, 1.1)
                        pts.append((u+w/2+max(-e, min(e, e*s*cos(t))), y+h/2+max(-g, min(g, g*s*sin(t)))))
                shape = Polygon(pts)
                if density >= 1 and shape.is_valid:
                    # Beds follow the level, the wall follows the street, so edge stones are cut.
                    shape = max(polygons(shape.intersection(region)), key=lambda g: g.area, default=None)
                    if shape is None or shape.area < .012:
                        u += w
                        continue
                    pts = list(orient(shape.simplify(.014), -1).exterior.coords)[:-1]
                if density >= 1 or fits.contains(shape):
                    tone_ = blend(rng.choice(colors), '857665', calm)
                    lift = d+rng.uniform(.6, 1.2)*out
                    if keep and not keep.contains(shape):
                        u += w
                        continue
                    part.face(G(tone_, 'asphalt'), *[f.at(*p, lift) for p in pts], uv=pts)
            u += w
        y += h


def ragged(points, step=.45, amp=.16):
    """Broken top through the given points, from right to left for a wall outline."""
    out = []
    for (a, h), (b, k) in zip(points, points[1:]):
        n = max(1, round(abs(b-a)/step))
        for i in range(n):
            t = (i+(rng.uniform(-.25, .25) if i else 0))/n
            out.append((a+(b-a)*t, h+(k-h)*t+(rng.uniform(-amp, amp) if 0 < i else 0)))
    return out+[points[-1]]


def wallshape(u0, u1, low, top, step=.45, amp=.14):
    """Outline from a foot level and a list of (u, height), left to right."""
    return Polygon([(u0, low), (u1, low), *ragged(top, step, amp)[::-1]]).buffer(0)


def streak(u, y, w, length, wave=.13):
    """Damp run below a ledge, soft and uneven."""
    n = 6
    left = [(u-w/2*(1-.55*i/n)+rng.uniform(-wave, wave)*w, y-length*i/n) for i in range(n+1)]
    right = [(u+w/2*(1-.55*i/n)+rng.uniform(-wave, wave)*w, y-length*i/n) for i in range(n+1)]
    return Polygon(left+right[::-1]).buffer(0)


def patch(u, y, ru, ry, n=11):
    return Polygon([(u+ru*cos(tau*i/n)*rng.uniform(.6, 1.1), y+ry*sin(tau*i/n)*rng.uniform(.6, 1.1)) for i in range(n)]).buffer(0)


def weather(color, zone, dark=6, pale=5, tones=(BLACK, 'cdb49c'), reach=(1.2, 3.5), top=None):
    """A few soft runs from the wall head and some patches where lime survives."""
    a, low, b, high = zone.bounds
    high = top or high
    marks = []
    for i in range(dark):
        u = a+(b-a)*(i+rng.uniform(.1, .9))/max(1, dark)
        marks.append((streak(u, high+.1, rng.uniform(.5, 1.7), rng.uniform(*reach)), tint(color, tones[0], rng.uniform(.3, .55))))
    for i in range(pale):
        u = a+(b-a)*(i+rng.uniform(.1, .9))/max(1, pale)
        marks.append((patch(u, rng.uniform(low+1, high-1), rng.uniform(.6, 1.8), rng.uniform(.5, 1.5)), tint(color, tones[1], rng.uniform(.25, .5))))
    return marks


def quoins(f, side, y0, y1, colors, d=0, long=.62, short=.42, h=.42, out=.05, width=None, part=None):
    width, n = width or f.width, max(1, round((y1-y0)/h))
    for i in range(n):
        w, a, b = (long, short)[i % 2], y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n
        u = (0, w) if side == 'left' else (width-w, width)
        boss(f, G(blend(rng.choice(colors), '97857a', .35)), *u, a+.012, b-.012, d-.02, d+out, .022, part)


# Wear ------------------------------------------------------------------------

def hashed(i, j, k):
    v = sin(i*127.1+j*311.7+k*74.7)*43758.5453
    return v-floor(v)


def noise(u, y, scale=1., k=0):
    """Smooth value noise between 0 and 1."""
    u, y = u/scale, y/scale
    i, j = floor(u), floor(y)
    a, b = u-i, y-j
    a, b = a*a*(3-2*a), b*b*(3-2*b)
    top = hashed(i, j, k)*(1-a)+hashed(i+1, j, k)*a
    return top*(1-b)+(hashed(i, j+1, k)*(1-a)+hashed(i+1, j+1, k)*a)*b


def rough(u, y, k=0, size=1.4):
    """Three octaves, about -.5 to .5, a little stretched downwards like rain wear."""
    return (noise(u, y*.7, size, k)-.5)*.62+(noise(u, y*.85, size*.42, k+9)-.5)*.5+(noise(u, y, size*.17, k+21)-.5)*.34


def bump(u, y, cu, cy, ru, ry):
    """Soft hill of height 1 used to place lime or damp where photos show it."""
    q = ((u-cu)/ru)**2+((y-cy)/ry)**2
    return max(0., 1-q*.5)**2 if q < 2 else 0.


def contours(zone, value, levels, cell=.24):
    """Ragged regions where a wear field passes each level, nested and sorted from the highest."""
    a, low, b, high = zone.bounds
    n, m = ceil((b-a)/cell), ceil((high-low)/cell)
    grid = [[value(a+i*cell, low+j*cell) for j in range(m+1)] for i in range(n+1)]
    out = []
    for level in sorted(levels, reverse=True):
        tris = []
        for i in range(n):
            for j in range(m):
                for ids in (((i, j), (i+1, j), (i+1, j+1)), ((i, j), (i+1, j+1), (i, j+1))):
                    pts = [(a+p*cell, low+q*cell, grid[p][q]-level) for p, q in ids]
                    if max(p[2] for p in pts) <= 0:
                        continue
                    ring = []
                    for p, q in zip(pts, pts[1:]+pts[:1]):
                        if p[2] >= 0:
                            ring.append(p[:2])
                        if p[2]*q[2] < 0:
                            t = p[2]/(p[2]-q[2])
                            ring.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
                    if len(ring) > 2:
                        tris.append(Polygon(ring))
        region = union_all([t for t in tris if t.area > 1e-7])
        region = union_all([g for g in polygons(region.buffer(0).simplify(.035)) if g.area > .012]).intersection(zone)
        out.append((level, region))
    return out


def wear(zone, value, ramp, cell=.24):
    """Paint list for body(): ramp gives (level, colour) pairs, the base colour shows below the lowest."""
    tones = dict(ramp)
    return [(region, tones[level]) for level, region in contours(zone, value, tones, cell) if not region.is_empty]


def washed(f, zone, d, color, paint, part=None):
    """Flat piece of wall at any depth that takes the same stains as the wall behind it."""
    for region, tone_ in paint:
        skin(f, tone_, zone.intersection(region), d, part or f.near)
        zone = zone.difference(region)
    skin(f, color, zone, d, part or f.near)


def strip(f, color, a, e, y0, y1, d0, d1, paint, side=None):
    """Pilaster strip that carries the stains of the wall. It keeps a plain core for distance."""
    f.box(color, a+.03, e-.03, y0, y1, d0, d1-.03)
    washed(f, rect(a, e, y0, y1), d1, color, paint)
    for u, hand in ((a, -1), (e, 1)):
        pts = [(y0, d0), (y0, d1), (y1, d1), (y1, d0)]
        f.near.face(side or color, *[f.at(u, y, d) for y, d in pts[::hand]], uv=[laid(side or color, d, y) for y, d in pts[::hand]])


def joints(f, zone, d, colors, share=.5, pitch=.1/1.42, run=(.18, .85), thick=.016, tone_at=None, part=None, hidden=None):
    """Pale mortar lines that follow the brick courses of the finish and break off at random.

    colors run from dark to light. Where tone_at gives much lime the lines are denser and lighter.
    Lines inside hidden lie behind a relief and are left out.
    """
    part, (a, low, b, high) = part or f.near, zone.bounds
    fits, hidden = prep(zone), hidden and prep(hidden)
    for k in range(ceil(low/pitch), floor(high/pitch)):
        u, y = a+rng.uniform(-.5, 0), k*pitch
        while u < b:
            w = rng.uniform(*run)
            chance = share if tone_at is None else tone_at(u+w/2, y)
            if rng.random() < chance:
                p, q = max(a, u), min(b, u+w)
                t = thick*rng.uniform(.6, 1.15)
                line = rect(p, q, y-t/2, y+t/2) if q-p > .08 else None
                if line is not None:
                    pieces = [line] if fits.contains(line) else polygons(line.intersection(zone))
                    for g in pieces:
                        c0, c1, c2, c3 = g.bounds
                        if c2-c0 > .06:
                            n = len(colors)-1
                            color = colors[max(0, min(n, round((chance-.3)*n*1.5+rng.uniform(-.7, .7))))]
                            if not (hidden and hidden.contains(g)):
                                part.face(color, *[f.at(*v, d) for v in ((c0, c1), (c0, c3), (c2, c3), (c2, c1))])
            u += w+rng.uniform(0, .18)


def wrap(f, plan, zone, color, part=None, proud=0., scale_=None):
    """Lay a flat region on a bent surface. plan gives (u, d) points, the region uses metres along them."""
    part, run = part or f.near, 0
    for p, q in zip(plan, plan[1:]):
        size = dist(p, q)
        nu, nd = (p[1]-q[1])/size, (q[0]-p[0])/size
        def place(w, y):
            t = (w-run)/size
            u, d = p[0]+(q[0]-p[0])*t+nu*proud, p[1]+(q[1]-p[1])*t+nd*proud
            if scale_:
                c, e, k = scale_(y)
                u, d = c+(u-c)*k, e+(d-e)*k
            return f.at(u, y, d)
        for g in polygons(set_precision(zone.intersection(box(run, -99, run+size, 99)), 1e-3)):
            for t in get_parts(constrained_delaunay_triangles(g)):
                a, b, c_ = t.exterior.coords[:3]
                cross = (b[0]-a[0])*(c_[1]-a[1])-(b[1]-a[1])*(c_[0]-a[0])
                if abs(cross) < 2e-5:
                    continue
                pts = (a, c_, b) if cross > 0 else (a, b, c_)
                part.face(color, *[place(*v) for v in pts], uv=[laid(color, *v) for v in pts])
        run += size


def worn(f, u, d, y0, y1, r, tip, color, ramp, value, sides=20, cell=.1, pits=0, part=None):
    """Round shaft with ragged stains that wrap round it. Nothing is drawn on the side towards the wall."""
    (x, z, lo), (_, _, hi) = f.at(u, y0, d), f.at(u, y1, d)
    f.part.post(color, (x, z), (x, z), lo, hi, r*.9, tip*.9, 6, False)
    n = round(sides*.68)
    plan = [(u-r*cos(g), d+r*sin(g)) for g in (-.18*pi+1.36*pi*i/n for i in range(n+1))]
    size = sum(dist(p, q) for p, q in zip(plan, plan[1:]))
    zone = rect(0, size, y0, y1)
    narrow = lambda y: (u, d, 1+(tip/r-1)*(y-y0)/(y1-y0))
    for _ in range(pits):
        g = patch(rng.uniform(.1, size-.1), rng.uniform(y0+.2, y1-.2), rng.uniform(.018, .045), rng.uniform(.018, .05), 6)
        wrap(f, plan, g.intersection(zone), tint(color, '453f37', .72), part, 0, narrow)
        zone = zone.difference(g)
    for region, tone_ in wear(rect(0, size, y0, y1), value, ramp, cell):
        wrap(f, plan, zone.intersection(region), tone_, part, 0, narrow)
        zone = zone.difference(region)
    wrap(f, plan, zone, color, part, 0, narrow)


def rock(part, color, p, rx, rz, ry, turn=0., n=6, buried=False):
    """Irregular boulder round a centre (x, z, height). A buried one has no underside."""
    k = [rng.uniform(.8, 1.12) for _ in range(n)]
    def ring(h, s):
        out = []
        for i in range(n):
            g = tau*i/n
            a, b = rx*s*k[i]*cos(g), rz*s*k[i]*sin(g)
            out.append((p[0]+a*cos(turn)-b*sin(turn), p[1]+a*sin(turn)+b*cos(turn), p[2]+h*ry+rng.uniform(-.08, .08)*ry))
        return out
    rows = ring(-.95, .62), ring(-.35, 1.), ring(.45, .97), ring(1., .55)
    for a, b in list(zip(rows, rows[1:]))[buried:]:
        for i in range(n):
            part.face(color, a[i-1], a[i], b[i], b[i-1])
    part.face(color, *rows[-1])


def segment(c, half, spring, rise):
    """Circular segment: curve for voussoirs() with its normal."""
    R = (half*half+rise*rise)/(2*rise)
    g = asin(half/R)
    def at(t):
        q = -g+2*g*t
        return (c+R*sin(q), spring+rise-R+R*cos(q)), (sin(q), cos(q))
    return at


def ashlar(f, zone, d, colors, rows=(.27, .5), runs=(.32, .95), gap=.016, calm=('96806a', .35), part=None):
    """Irregular dressed blocks laid over the joint colour of the wall."""
    a, low, b, high = zone.bounds
    y, whole = low, prep(zone)
    while y < high-.05:
        h = min(rng.uniform(*rows), high-y)
        u = a-rng.uniform(0, .4)
        while u < b:
            w = rng.uniform(*runs)*(.8+h*.6)
            j = lambda: rng.uniform(-.009, .009)
            g = gap/2
            piece = Polygon([(u+g+j(), y+g+j()), (u+w-g+j(), y+g+j()), (u+w-g+j(), y+h-g+j()), (u+g+j(), y+h-g+j())])
            u += w
            if whole.intersects(piece):
                skin(f, G(blend(rng.choice(colors), calm[0], calm[1]), 'asphalt'), piece if whole.contains(piece) else piece.intersection(zone), d, part or f.near)
        y += h


def toothed(u, y0, y1, far, step=.42, reach=.34):
    """Zone from a quoined edge near u to the line far, used where brick bonds into rubble."""
    side, pts, y, k = (1 if far > u else -1), [], y0, 0
    while y < y1:
        h = step*rng.uniform(.7, 1.3)
        x = u-side*(reach*rng.uniform(.5, 1.) if k % 2 else rng.uniform(0, .08))
        pts += [(x, y), (x, min(y1, y+h))]
        y += h
        k += 1
    return Polygon([(far, y0), *pts, (far, y1)]).buffer(0)


def pier_zone(u0, u1, y0=-2, y1=20):
    m = (u0+u1)/2
    return union_all([toothed(u0, y0, y1, m), toothed(u1, y0, y1, m)])


def rain(f, color, drips, d=.006, part=None):
    """Thin streaks from a ledge: (u, top, width, length, strength)."""
    for u, y, w, length, t in drips:
        n, lean = 3, rng.uniform(-.02, .02)
        tone_ = (color[0], blend(color[1], '8f9896', t), *color[2:])
        pts = [(u+lean*k+rng.uniform(-.012, .012), y-length*k/n, w/2*(1-.8*(k/n)**1.5)) for k in range(n+1)]
        for (a, h, r), (b, e, q) in zip(pts, pts[1:]):
            (part or f.near).face(tone_, f.at(b+q, e, d), f.at(b-q, e, d), f.at(a-r, h, d), f.at(a+r, h, d))


def drips(line, n, width=(.05, .15), length=(.4, 2.2), t=(.1, .24)):
    """Random rain marks below a ledge given as (u, y) points."""
    out = []
    for _ in range(n):
        k = rng.randrange(len(line)-1)
        (a, h), (b, e) = line[k], line[k+1]
        s = rng.random()
        out.append((a+(b-a)*s, h+(e-h)*s, rng.uniform(*width), length[0]+(length[1]-length[0])*rng.random()**2, rng.uniform(*t)))
    return out


def flags(part, shape, height, o, a, tones, rows, runs, gap=.011):
    """Split stone in courses over dark mortar, cut and toned like the plaza floor beside it."""
    scene.sheet(part, G('5f5c56'), shape.buffer(.06).difference(scene.buildings), height, along=LineString([o, shift(o, a, 1)]), offset=-.006)
    corners = [(p[0]-o[0], p[1]-o[1]) for g in polygons(shape) for p in g.exterior.coords]
    us, vs = [x*a[0]+z*a[1] for x, z in corners], [z*a[0]-x*a[1] for x, z in corners]
    v, whole = min(vs), prep(shape)
    line = LineString([o, shift(o, a, 1)])
    while v < max(vs):
        h, u = rng.uniform(*rows), min(us)-rng.random()
        while u < max(us):
            w = rng.uniform(*runs)
            stone = Polygon([shift(o, a, p, q) for p, q in ((u+gap, v+gap), (u+w-gap, v+gap), (u+w-gap, v+h-gap), (u+gap, v+h-gap))])
            u += w
            if whole.intersects(stone):
                piece = stone if whole.contains(stone) else stone.intersection(shape)
                if piece.area > .012:
                    scene.sheet(part, rng.choice(tones), piece, height, along=line, offset=.009)
        v += h


def gate(f, color, c, w, y0, spring, rise, d, rails, xband, part=None, mesh=None, step=.125, top=None, spears=False, leaves=2):
    """Iron gate with vertical bars, rails and a band of crosses and rings."""
    part = part or f.near
    a, b = c-w/2, c+w/2
    limit = lambda u: top if top else spring+rise*max(0, 1-((u-c)/(w/2))**2)**.5
    n = round(w/step)
    for i in range(1, n):
        u = a+w*i/n
        high = limit(u)-.01
        f.box(color, u-.011, u+.011, y0+.06, high, d-.011, d+.011, part, True)
        if spears:
            x, z, h = f.at(u, high, d)
            part.post(color, (x, z), (x, z), h, h+.16, .026, .004, 4)
    for u, t in [(a+.03, .05), (b-.03, .05)]+([(c-.035, .05), (c+.035, .05)] if leaves == 2 else []):
        f.box(color, u-t/2, u+t/2, y0+.03, limit(u)+(.06 if spears else -.02), d-.03, d+.03, part, True)
    for y in (y0+.08, *rails, xband, xband+.34):
        f.box(color, a, b, y-.022, y+.022, d-.022, d+.022, part, True)
    m = round(w/.38)
    for i in range(m):
        s, t = a+w*i/m, a+w*(i+1)/m
        for p, q in (((s, xband), (t, xband+.34)), ((s, xband+.34), (t, xband))):
            k = axis(p, q)
            v = (-k[1]*.013, k[0]*.013)
            part.face(color, *[f.at(*r, d+.03) for r in ((p[0]+v[0], p[1]+v[1]), (q[0]+v[0], q[1]+v[1]), (q[0]-v[0], q[1]-v[1]), (p[0]-v[0], p[1]-v[1]))])
        ring = [((s+t)/2+.085*cos(tau*k/8), xband+.17+.085*sin(tau*k/8)) for k in range(8)]
        for p, q in zip(ring, ring[1:]+ring[:1]):
            e = lambda r: ((s+t)/2+(r[0]-(s+t)/2)*.68, xband+.17+(r[1]-xband-.17)*.68)
            part.face(color, *[f.at(*r, d+.036) for r in (q, p, e(p), e(q))])
    if mesh:
        # Expanded metal behind the upper bars, as a sparse lattice.
        zone = head(a, b, mesh, spring, rise).buffer(-.02)
        for k in range(-30, 60):
            for g in (1, -1):
                u = a+k*.17
                line = LineString([(u, mesh), (u+g*4, mesh+4*1.2)]).intersection(zone)
                for piece in get_parts(line):
                    if piece.geom_type == 'LineString' and piece.length > .1:
                        p, q = piece.coords[0], piece.coords[-1]
                        part.face(color, *[f.at(*r, d-.03) for r in ((p[0]-.005, p[1]), (p[0]+.005, p[1]), (q[0]+.005, q[1]), (q[0]-.005, q[1]))])


# Plants ------------------------------------------------------------------------
LEAVES = ('4f7a35', '6a9440', '3f6430', '86a64c')


def frond(part, x, z, y, heading, length, lift, color, pairs=7, leaf=.34, droop=1.0):
    a = polar = cos(heading), sin(heading)
    at = lambda t: (x+a[0]*length*t*(1-.12*t), z+a[1]*length*t*(1-.12*t), y+lift*(t*1.9-t*t*(.9+droop)))
    rib = [at(i/4) for i in range(5)]
    for p, q in zip(rib, rib[1:]):
        part.face(color, (p[0]-a[1]*.014, p[1]+a[0]*.014, p[2]), (p[0]+a[1]*.014, p[1]-a[0]*.014, p[2]), (q[0]+a[1]*.01, q[1]-a[0]*.01, q[2]), (q[0]-a[1]*.01, q[1]+a[0]*.01, q[2]))
    for i in range(pairs):
        t = .26+.72*i/(pairs-1)
        p, q = at(t), at(min(1.06, t+.085))
        size = leaf*(1-.55*abs(t-.5)*1.4)
        for s in (1, -1):
            tip = (p[0]+a[0]*size*.55-a[1]*s*size, p[1]+a[1]*size*.55+a[0]*s*size, p[2]-size*.32)
            part.face(color, p, q, tip)


def areca(part, x, z, y, height=1.6, fronds=10, pot=True, spread=1.):
    """Potted areca: several arching feathers from one clump."""
    if pot:
        clay = G(rng.choice(('a4573c', '9a4f38', 'b0654a')))
        part.post(clay, (x, z), (x, z), y, y+.46, .2, .3, 9)
        part.post(tint(clay, '5a3020', .25), (x, z), (x, z), y+.46, y+.54, .33, .33, 9)
        y += .5
    for i in range(3):
        g = rng.uniform(0, tau)
        part.post(G('7c8a45'), (x+cos(g)*.07, z+sin(g)*.07), (x+cos(g)*.16, z+sin(g)*.16), y-.05, y+height*.35, .025, .018, 5)
    for i in range(fronds):
        g = tau*(i+rng.uniform(-.3, .3))/fronds
        k = rng.uniform(.75, 1.1)
        frond(part, x+cos(g)*.06, z+sin(g)*.06, y+height*.1, g, height*.62*k*spread, height*.95*k, G(rng.choice(LEAVES)), leaf=.2*height**.6, droop=rng.uniform(.1, .7))


def palm(part, x, z, y, height, lean=(.4, .2), fronds=15, color='8d8272'):
    """Tall palm with a ringed trunk. Coconut when it leans, royal when straight."""
    path = [(x+lean[0]*t*t, z+lean[1]*t*t, y+height*t) for t in (0, .15, .35, .6, .85, 1)]
    part.tube(G(color), path, [.2, .15, .13, .12, .1, .1], 7)
    tx, tz, ty = path[-1]
    for i in range(fronds):
        g, k = tau*i/fronds+rng.uniform(-.15, .15), rng.choice((.5, 1.1, 1.5))
        frond(part, tx, tz, ty-.05, g, rng.uniform(2.5, 3.1), 1.25*k, G(rng.choice(LEAVES[:3])), pairs=9, leaf=.72, droop=1.5-.35*k)


def weeds(part, x, z, y, r=.3, n=14, h=.35):
    for _ in range(n):
        g, k = rng.uniform(0, tau), rng.uniform(.2, 1)*r
        px, pz = x+cos(g)*k, z+sin(g)*k
        s, e = rng.uniform(.03, .08), rng.uniform(.5, 1.1)*h
        part.face(G(rng.choice(LEAVES)), (px-s, pz, y-.04), (px+s, pz+s, y-.04), (px+cos(g)*e*.5, pz+sin(g)*e*.5, y+e))


def sprout(f, u, y, d, **kw):
    weeds(f.near, *f.at(u, y, d), **kw)


# Frames --------------------------------------------------------------------------

def facing(b, left, right):
    """Front between two plan points, as seen by someone with left on the left hand."""
    f = Front(b.core, b.near, right, left, b.floor)
    return f


def inner(b, f, depth):
    """The other side of a wall. u starts from the opposite end."""
    return facing(b, f.at(f.width, 0, -depth)[:2], f.at(0, 0, -depth)[:2])


def start(ref, name, datum, wall):
    b = Building(scene, ref, name, [1], wall)
    b.floor = datum
    for f in b.edges:
        f.floor = datum
    return b


def foot(f, u, d=0):
    """Sidewalk level in local metres at a point of the front."""
    x, z, _ = f.at(u, 0, d)
    return scene.ground(x, z)+.61-f.floor


def footing(f, u0, u1, d, colors, h=(.12, .28), out=(.05, .14), part=None, calm='6a5f53', mix=.6):
    """Loose ledge of rough stones, one tone, that follows the sloping sidewalk."""
    u, turn = u0, atan2(f.a[1], f.a[0])
    while u < u1-.1:
        w = min(rng.uniform(.26, .7), u1-u)
        y, high, deep = foot(f, u+w/2, d), rng.uniform(*h), rng.uniform(*out)
        x, z, v = f.at(u+w/2, y, d)
        tone_ = G(blend(rng.choice(colors), calm, mix), 'asphalt')
        rock(part or f.near, tone_, (x, z, v+high*.25-.06), w*.56, deep+.1, high*.75+.08, turn+rng.uniform(-.12, .12), buried=True)
        if rng.random() < .4:
            x, z, v = f.at(u+w*rng.uniform(.2, .9), y+high*.9, d)
            rock(part or f.near, tone_, (x, z, v), w*.25, deep*.6+.03, high*.4, turn, buried=True)
        u += w*rng.uniform(.8, 1.05)


# =================================================================================
# 1. La Compañía de Jesús
# =================================================================================

def compania():
    b = start('w666335620', 'Iglesia de la Compañía de Jesús', 11.05, RUBBLE)
    low = -1.3
    nave = b.near
    front = facing(b, (-1684.41, 2027.44), (-1670.43, 2028.67))
    compania_front(b, front, low)
    compania_tower(b, low)
    compania_long(b, low)
    compania_nave(b, low)
    # Gravel inside climbs gently from the main door to the sanctuary end.
    scene.sheet(b.core, G('c3b596'), b.shape.buffer(-.55, join_style='mitre').intersection(box(-1700, 1980, -1600, 2028.2)), compania_floor)
    return b


def compania_floor(x, z):
    return max(11.5+min(.65, max(0, 2027.6-z)*.042), scene.ground(x, z)+.22)


def compania_front(b, f, low):
    near, c, w = b.near, 9.2, f.width
    LICHEN = G('564a40')
    # Plain rubble bay with one big empty window.
    bay = Polygon([(0, low), (4.3, low), (4.3, 12.5), *ragged([(4.3, 12.5), (2, 12.1), (.62, 11.9)], .5, .08)[1:], (.62, 13.1), (0, 13.2)])
    hole = head(2.5, 3.8, 8.2, 9.9, .32, 8)
    damp = [(rect(0, 4.3, low, .7), tint(RUBBLE, BLACK, .35)), *weather(RUBBLE, bay, 3, 2, top=12)]
    body(f, RUBBLE, bay, -1.1, 0, [hole], back=RUBBLE, jamb=BRICK, paint=damp)
    brickarch(f, 3.15, 9.9, .65, .3, 0, .49, .06)
    for s in (2.28, 3.8):
        f.box(BRICK, s, s+.22, 8.2, 9.9, -.05, .03, near)
    f.box(OLDBRICK, 2.3, 4.0, 8.05, 8.2, -.1, .07, near)
    stones(f, bay.difference(union_all([hole.buffer(.35)])).intersection(box(0, .1, 4.3, 12)), 0, STONES, .34)
    for y in (2.9, 5.1, 6.9):
        f.box(PLAIN_BRICK, rng.uniform(.3, 1.2), rng.uniform(1.9, 2.8), y, y+.06, -.02, .02, near)
    f.box(G('2c2824'), 1.9, 2.15, .15, .35, -.02, .012, near)
    for u, y in ((.4, 13.1), (1.1, 12), (2.2, 12.1), (3.6, 12.3)):
        sprout(f, u, y, -.4, r=.35, n=12, h=.45)

    # Lower order in dressed stone.
    door = head(c-1.5, c+1.5, .3, 4.4, 1.5, 14)
    lower = rect(4.3, w, low, 7.0)
    JOINT = G('a89778', 'asphalt')
    OCHRES = ('8e7c6a', 'a98a58', '9a8163', '85705f', 'a58c6c', '977c62', '7c6c5f', 'ad9268', '8f7568')
    body(f, JOINT, lower, -1.1, .1, [door], back=RUBBLE, jamb=JOINT, soft=False, skip=lambda p, q: p[1] == q[1] == 7.0)
    ashlar(f, rect(4.3, w, low+.9, 6.98).difference(door.buffer(.34)), .113, OCHRES)
    # Archivolt and jamb pilasters with a thin impost.
    band(f, G('a8926f'), c, 4.4, 1.5, 1.72, .1, .12, 1, 14, b.core)
    band(f, G('8b7861'), c, 4.4, 1.72, 1.86, .1, .2, 1, 14)
    for s in (c-1.95, c+1.5):
        f.box(JOINT, s, s+.45, .3, 4.25, 0, .2)
        ashlar(f, rect(s, s+.45, .62, 4.25), .212, OCHRES, (.36, .52), (.6, .9))
        f.box(G('84725c'), s-.05, s+.5, 4.25, 4.42, 0, .28, near)
        f.box(G('84725c'), s-.05, s+.5, .3, .62, 0, .27, near)
    f.box(G('8d7a62'), 6.5, 11.5, 6.36, 6.52, 0, .2)
    f.box(LICHEN, 6.45, 11.55, 6.52, 6.58, 0, .25, near)
    # Pedestals, drums, capitals and pyramids.
    for a, e, axes in ((4.34, 6.66, (4.85, 6.12)), (11.4, 13.95, (11.95, 13.4))):
        f.box(G('81705c'), a, e, low, .1, 0, .88)
        for u in axes:
            half = .52
            boss(f, G('8a785f'), u-half-.08, u+half+.08, .1, .36, 0, .92, .03)
            f.box(G('8f7c66'), u-half, u+half, .36, 1.75, 0, .8)
            f.box(G('74665a'), u-.33, u+.33, .62, 1.5, .8, .808, near)
            for (p, q, r, s) in ((-.4, .4, .5, .6), (-.4, .4, 1.52, 1.62), (-.42, -.33, .5, 1.62), (.33, .42, .5, 1.62)):
                f.box(G('8f7d68'), u+p, u+q, r, s, .78, .85, near)
            # Rosettes, each worn in its own way. A few have gone.
            for s in (-.16, .16):
                for y in (.86, 1.24):
                    left = rng.random()
                    if left < .28:
                        skin(f, G('7a6b5c'), patch(u+s, y, .1, .09, 8), .815, near)
                        continue
                    r = rng.uniform(.085, .115)
                    flower = disc(u+s, y, r, r*rng.uniform(.9, 1.05), 10)
                    if left < .62:
                        flower = flower.difference(patch(u+s+rng.uniform(-.1, .1), y+rng.uniform(-.1, .1), .07, .06, 7))
                    body(f, G(blend('85735f', '9d8768', rng.random()*.5)), flower, .8, .826, part=near)
                    if left > .5:
                        skin(f, G('6f5f4d'), disc(u+s, y, r*.42, r*.42, 7), .832, near)
        y = entablature(f, a, e, 1.75, ((.1, .83, G('857360')), (.12, 1.0, G('7a6a58')), (.08, 1.08, LICHEN)))
        for i, u in enumerate(axes):
            d = .44
            block(f, G('83725d'), u, d, .72, y, y+.14, near)
            column(f, G('937f66'), u, d, y+.14, y+.27, .34, .3, 20)
            # Drums of nearly one stone with thin swollen joints.
            lows, h = [y+.27], y+.27
            while h < 5.1:
                h = min(5.5, h+rng.uniform(.38, .62))
                lows.append(h if h < 5.25 else 5.5)
            if lows[-1] < 5.5:
                lows.append(5.5)
            r = lambda h: .25-.03*(h-2.3)/3.2
            for p, q in zip(lows, lows[1:]):
                base = G(blend(rng.choice(('a08661', '97805f', '9c8468', '8f7a5f')), '988069', .5), 'asphalt')
                worn(f, u, d, p, q, r(p), r(q), base, [(.06, tint(base, '6f604c', .3)), (.2, tint(base, '5d5140', .5))], lambda w, v: rough(w+u*3, v, 95, .7), 20, .13)
                if q < 5.45:
                    column(f, G(blend('a38a66', '8a765a', rng.random()), 'asphalt'), u, d, q-.022, q+.022, r(q)*1.055, r(q)*1.055, 20)
            b.core.post(G('98815f'), f.at(u, 0, d)[:2], f.at(u, 0, d)[:2], f.floor+y+.2, f.floor+5.5, .2, .18, 6, False)
            column(f, G('8a785f'), u, d, 5.5, 5.66, .23, .32, 20)
            block(f, G('7d6c58'), u, d, .68, 5.66, 5.8, near)
            block(f, G('94805f'), u, d-.1, .5, 5.8, 6.15, near, .7)
            block(f, LICHEN, u, d-.05, .66, 6.15, 6.25, near, .76)
            spire(f, G('8f7d64'), u, d, .46, 6.25, 6.95)
    axes = (4.85, 6.12, 11.95, 13.4)
    steps = ((.14, .12, G('8f7c62')), (.12, .22, OLDBRICK), (.14, .32, G('83705a')), (.12, .42, OLDBRICK), (.1, .5, LICHEN))
    top = entablature(f, 4.25, w, 6.98, steps, .1, axes, .3, .32)

    # Upper order in brick with white shafts and four shell niches.
    window = head(8.5, 9.9, 8.0, 9.88, .14, 6)
    cells = [(5.42, .7), (7.15, .7), (11.25, .7), (12.68, .62)]
    niches = [head(u-v/2, u+v/2, 8.3, 9.9, v/2, 10) for u, v in cells]
    upper = rect(4.3, w, 7.0, 12.4)
    plaster = [(patch(u, y, r, s), tint(BRICK, 'd3bd9c', t)) for u, y, r, s, t in
               ((6.6, 10.9, 1.3, .4, .45), (10.6, 11, 1, .35, .4), (7.9, 9.2, .5, 1, .35), (12, 8.2, 1.2, .3, .4), (5.2, 8.1, .8, .3, .5))]
    body(f, BRICK, upper, -1.1, .1, [window], niches, back=RUBBLE, jamb=BRICK, paint=plaster, skip=lambda p, q: p[1] == q[1])
    for (u, v) in cells:
        apse(f, G('b3946f', 'asphalt'), u-v/2, u+v/2, 8.3, 9.9, .1, .46, shell=G('7a5a45'), n=14, m=4, dome=G('c7a882'))
        # Scalloped lip of the shell.
        lip = Polygon([(u-v/2, 9.9), *[(u-v/2*cos(pi*i/42)*(1-.15*abs(sin(7*pi*i/42))), 9.9+v/2*sin(pi*i/42)*(1-.15*abs(sin(7*pi*i/42)))) for i in range(43)], (u+v/2, 9.9), *[(u+v/2*cos(pi*i/20), 9.9+v/2*sin(pi*i/20)) for i in range(21)]]).buffer(0)
        skin(f, G('b99870'), lip, .09, near)
        brickarch(f, u, 9.9, v/2, .15, .1, 1, .05, 13, segments=10)
        f.box(G('8b5a45'), u-v/2-.1, u+v/2+.1, 8.16, 8.3, 0, .24, near)
        for y in (8.04, 10.62):
            skin(f, G('c0a57f'), disc(u, y, .12, .12, 8), .125, near)
    for u in (8.16, 9.9):
        f.box(G('98553f', 'block'), u, u+.34, 7.85, 10.9, 0, .2)
        for k in range(8):
            f.box(G('b57e62'), u-.03, u+.37, 8.05+k*.36, 8.14+k*.36, .1, .222, near)
    brickarch(f, c, 9.88, .7, .28, .1, .2, .08, 15)
    for i, u in enumerate(axes):
        d = .42
        block(f, LICHEN, u, d-.06, .74, top, top+.14, near, .8)
        block(f, G('9b7a60'), u, d, .56, top+.14, 7.98, near)
        WHITED = G('cbbda3', 'asphalt')
        column(f, G('bfb095'), u, d, 7.98, 8.1, .25, .22, 20)
        worn(f, u, d, 8.1, 10.72, .185, .16, WHITED, [(-.02, tint(WHITED, 'a8987f', .4)), (.1, tint(WHITED, '8d7f6a', .6)), (.24, tint(WHITED, '6e6353', .7))],
             lambda w, v, i=i: rough(w*1.3+i*2.1, v*.5, 100+i, .7), 20, .1, 8)
        column(f, G('b9a98d'), u, d, 10.72, 10.86, .17, .25, 20)
        block(f, G('a47560'), u, d-.08, .5, 10.86, 11.02, near, .62)
        f.box(BRICK, u-.22, u+.22, 11.02, 11.42, 0, d+.18)
    for u in (4.42, 13.72):
        f.box(G('a86a4f', 'block'), u-.12, u+.14, 7.75, 11.4, 0, .17, near)
    steps = ((.16, .12, OLDBRICK), (.14, .2, BRICK), (.3, .15, G('a67c68', 'block')), (.14, .3, OLDBRICK), (.14, .4, OLDBRICK), (.1, .48, LICHEN))
    crown = entablature(f, 4.3, w, 11.4, steps, .1, axes, .26, .3)

    # Curved gable with its oculus.
    half = [(4.9, 12.38), *[(2.9+1.9*sin(pi/2*i/6), 12.5+1.42*cos(pi/2*i/6)) for i in range(6, -1, -1)], (2.72, 13.92), (2.72, 14.25),
            *[(1.18+1.54*(1-sin(pi/2*i/5)), 15.6-1.35*cos(pi/2*i/5)) for i in range(0, 6)]]
    outline = [(c-u, y) for u, y in half]+[(8.9, 15.62), (8.9, 16.0), (9.5, 15.97), (9.5, 15.6)]+[(c+u, y) for u, y in half[::-1]]
    gable = Polygon(outline).buffer(0).intersection(box(0, 12.38, w, 20))
    eye = disc(c, 13.72, .5, .5, 16)
    blind = [head(u-.375, u+.375, 12.85, 14.05, .375, 8) for u in (7.4, 11.0)]
    gray = [(patch(u, y, r, s), tint(RUBBLE, t, .4)) for u, y, r, s, t in ((6, 13.2, .6, .5, BLACK), (12.3, 13.3, .7, .5, BLACK), (9.2, 15.1, 1, .3, 'b06a50'))]
    # The wall is thin at the round opening, which widens towards the nave so that sky shows from the forecourt.
    wide = disc(c, 13.72, .98, .98, 16)
    body(f, G('9d6a53', 'stone'), gable, -1.05, -.38, [wide], back=RUBBLE, jamb=BRICK, edge=OLDBRICK)
    body(f, G('9d6a53', 'stone'), gable, -.38, .1, [eye], blind, jamb=BRICK, edge=OLDBRICK, paint=gray)
    flare(f, G('a06a52', 'block'), *[list(orient(g, -1).exterior.coords) for g in (eye, wide)], -.38, -1.05)
    rimmed = gable.difference(gable.buffer(-.19)).intersection(box(0, 12.62, w, 20))
    body(f, OLDBRICK, rimmed, -.3, .22, part=near)
    stones(f, gable.difference(union_all([eye.buffer(.5), *[g.buffer(.3) for g in blind]])).buffer(-.2), .1, ('8f4c38', 'a8907a', '7d6a58', 'b17458'), .28, (.16, .26), (.25, .45))
    for k, (r0, r1, out, tone_) in enumerate(((.5, .68, .05, 'b07a60'), (.68, .86, .13, '9c5843'), (.86, .97, .2, '7f4a39'))):
        body(f, G(tone_), disc(c, 13.72, r1, r1).difference(disc(c, 13.72, r0, r0)), .08, .1+out, part=near)
    voussoirs(f, ringcurve(c, 13.72, .7, 1, 0, tau), .15, [G('8f4c38'), G('a55f47'), G('c08a6c')], .245, 34)
    for u in (7.4, 11.0):
        apse(f, G('9a6650', 'block'), u-.375, u+.375, 12.85, 14.05, .1, .32, n=8, m=3)
        brickarch(f, u, 14.05, .375, .16, .1, 1, .1, 14, segments=10)
        for s in (u-.53, u+.375):
            f.box(OLDBRICK, s, s+.155, 12.85, 14.05, 0, .17, near)
    for u in (8.3, 10.1):
        x, z, h = f.at(u, crown, .36)
        block(f, G('a88f6b'), u, .36, .34, crown, crown+.14)
        for lo, hi, r, t in ((.14, .34, .07, .16), (.34, .5, .16, .06), (.5, .72, .09, .02)):
            near.post(G('b29a74'), (x, z), (x, z), h+lo, h+hi, r, t, 7)
    for u, y in ((5, 13), (5.6, 13.6), (4.7, 12.6), (6.6, 14.2), (13.6, 12.6)):
        sprout(f, u, y, -.3, r=.45, n=16, h=.55)

    # Three worn steps and the iron gate.
    for k in range(3):
        y = .135+k*.1625
        f.box(G(('6f665b', '83796b', '978c7b')[k]), c-2.3+k*.12, c+2.3-k*.12, low, y, -.1, 1.75-k*.46)
    plate(f, G('8d8070'), box(c-1.5, -1.1, c+1.5, .2), .3, .46)
    gate(f, GATE, c, 2.98, .46, 4.4, 1.49, -.35, (1.3, 4.25), 2.6, mesh=4.3)
    f.box(('Metal', '35523a'), c-1.45, c+1.45, .5, 1.25, -.55, -.52, near, True)
    # Back of the front: rubble with brick rims.
    g = inner(b, f, 1.1)
    L = g.width
    brickarch(g, L-c, 4.4, 1.5, .42, 0, 1, .03, 32)
    brickarch(g, L-c, 9.88, .7, .28, 0, .2, .03, 15)
    brickarch(g, L-3.15, 9.9, .65, .28, 0, .49, .03, 15)
    with aside(301, 69):
        voussoirs(g, ringcurve(L-c, 13.72, 1.03, 1, 0, tau), .24, [G('8f4c38'), G('a55f47')], .015, 54)
    stones(g, rect(.3, L-.2, .8, 11.5).difference(union_all([head(L-c-2, L-c+2, 0, 4.4, 2), rect(L-c-1.1, L-c+1.1, 7.7, 10.6), rect(L-4.3, L-2.1, 7.9, 10.8)])), 0, STONES, .12)
    # Potted palm of the forecourt.
    x, z, _ = f.at(1.4, 0, .75)
    areca(near, x, z, scene.walk_y(x, z)-.01, 1.5)
    # Cobbles run on from the street floor to the wall and under the steps.
    court = Polygon([(-1684.86, 2032.0), (-1670.85, 2033.52), (-1670.4, 2028.6), (-1684.45, 2027.38)]).difference(scene.buildings)
    lawn = [Polygon([f.at(p, 0, d)[:2] for p, d in patch(u, v, r, k, 12).exterior.coords]) for u, v, r, k in ((2.6, .8, 1.3, .6), (4.0, 1.5, .9, .5), (.5, 1.4, .5, .8), (13.1, 1.5, .8, .4))]
    forecourt(near, f, court, union_all([g.buffer(0) for g in lawn]))
    for _ in range(34):
        u = rng.choice((rng.uniform(.2, 4.2), rng.uniform(.2, 4.2), rng.uniform(12, 13.8)))
        x, z, _y = f.at(u, 0, rng.uniform(.1, 1.6) if u < 5 else rng.uniform(1.0, 1.8))
        weeds(near, x, z, scene.walk_y(x, z), .2, 7, .16)


def forecourt(near, f, court, lawn):
    """Dark pebbles set one by one in pale lime, with grass that spreads from the left bay."""
    with aside(302):
        plan = lambda g: Polygon([f.at(u, 0, d)[:2] for u, d in g.exterior.coords], [[f.at(u, 0, d)[:2] for u, d in q.coords] for q in g.interiors]).buffer(0)
        zone = rect(-.6, 14.4, -.1, 5.2)
        green = contours(zone, lambda u, d: rough(u, d*1.5, 140, 1.5)*1.1-.3+.75*bump(u, d, 1.6, 1.0, 2.6, 1.5)+.5*bump(u, d, 4.6, 2.3, 3.4, .55), (0,), .16)[0][1]
        green = union_all([plan(g) for g in polygons(green)]+[lawn]).intersection(court.buffer(-.02))
        # A ragged strip along the seam repeats the cobbles of the street floor.
        dusty = union_all([plan(g) for g in polygons(contours(zone, lambda u, d: d-3.95+rough(u, d, 141, 1.2)*1.6, (0,), .16)[0][1])]).intersection(court)
        LIMED = G('9c968a', 'asphalt')
        scene.sheet(near, LIMED, court.difference(dusty), scene.walk_y)
        first = len(near.faces)
        scene.sheet(near, G('7c766e', 'stone'), dusty, scene.walk_y)
        near.faces[first:] = [(c_, q, [(3.2*p, 3.2*v) for p, v in uv]) for c_, q, uv in near.faces[first:]]
        scene.sheet(near, G('66763f', 'grass'), green, scene.walk_y, offset=.016)
        solid = union_all([box(c-2.35, -1, c+2.35, 1.78) for c in (9.2,)]+[box(4.3, -1, 6.7, .9), box(11.38, -1, 14, .9)])
        inside, grass, built = prep(court.difference(dusty).buffer(-.06)), prep(green), prep(solid)
        TONES = [G(k) for k in ('66665f', '5b5c59', '716e67', '7b766d', '6a645b', '807a72', '5f625f')]
        for j in range(39):
            for i in range(78):
                u, d = -.55+i*.19+(j % 2)*.095+rng.uniform(-.055, .055), .05+j*.13+rng.uniform(-.035, .035)
                x, z, _ = f.at(u, 0, d)
                p = Point(x, z)
                if built.contains(Point(u, d)) or not inside.contains(p) or grass.contains(p) and rng.random() < .85:
                    continue
                # The stones turn in slow swirls.
                t, a, b = (noise(u, d, 1.7, 142)-.5)*3.4+rng.uniform(-.35, .35), rng.uniform(.066, .088), rng.uniform(.044, .058)
                pts = [(x+a*cos(g)*cos(t)-b*sin(g)*sin(t), z+a*cos(g)*sin(t)+b*sin(g)*cos(t)) for g in (tau*k/5 for k in range(5))]
                y = scene.walk_y(x, z)+rng.uniform(.009, .014)
                near.face(rng.choice(TONES), *[(*q, y) for q in pts])
        for _ in range(45):
            u, d = rng.uniform(-.2, 5.5), rng.uniform(.1, 2.8)
            x, z, _ = f.at(u, 0, d)
            if grass.contains(Point(x, z)) and not built.contains(Point(u, d)):
                weeds(near, x, z, scene.walk_y(x, z), .2, 5, .13)


TOWER_TOP = 13.3


def compania_tower(b, low):
    near, south, east, west = b.near, b.edges[2], b.edges[1], b.edges[3]
    depth = 6.6
    # North side of the tower, towards the nave.
    north = facing(b, east.at(depth, 0)[:2], south.at(0, 0, -depth)[:2])
    INK, PINK = G('3f3830'), G('b7a192', 'asphalt')
    ROUGH, STAGE = G('9a8873', 'stone'), G('b0a185', 'stone')
    SPOTS = (.98, 1.85, 4.5, 5.6)
    sets = [(south, 6.22, .012), (east, depth, 0), (west, west.width+1.2, 0), (north, north.width, .012)]
    for f, w, lift in sets:
        face, shift_ = f, 0
        if f is west:
            # The west face runs on behind the front, so it starts at the nave side.
            face = facing(b, south.at(0, 0, -depth)[:2], south.at(0, 0)[:2])
            w, shift_ = face.width, face.width-west.width
        holes, blind, doors = [], [], []
        if f in (south, east):
            doors = [(w/2-.6, w/2+.6)]
            holes = [rect(w/2-.6, w/2+.6, 3.8, 5.8)]
            blind = [(.65, 1.55), (w-1.6, w-.75)]
        elif f is west:
            blind = [(shift_+1.12, shift_+1.88), (shift_+2.92, shift_+3.87)]
        else:
            holes = [head(w/2-.8, w/2+.8, .3, 2.6, .8, 10)]
            blind = []
        arches = [head(p, q, 3.8, 5.6-(q-p)/2, (q-p)/2, 10) for p, q in blind]
        stage = rect(0, w, low, 8.0+lift)
        pale = [(rect(0, w, 3.6, 7.1), PINK), (rect(0, w, 7.1, 8.1), tint(ROUGH, BLACK, .3))]
        if f is not north:
            runs = union_all([streak(rng.uniform(.5, w-.5), 7.1, rng.uniform(.3, .8), rng.uniform(.6, 1.8)) for _ in range(3)])
            # Damp spreads from a few runs under the cornice and fades into the render without an edge.
            wet = lambda u, y, k=130+int(w*9): .24-.95*runs.distance(Point(u, y))+rough(u*1.5, y*.75, k, .8)*.95+.25*max(0, y-6.75)
            pale = [*wear(rect(0, w, 4.6, 7.1), wet, [(.1, tint(PINK, BLACK, .07)), (.24, tint(PINK, BLACK, .16)), (.4, tint(PINK, BLACK, .26))], .2),
                    (patch(rng.uniform(1, w-1), 6.4, 1, .4), tint(PINK, 'd9c6b2', .5)), *pale]
        if f is north:
            # Towards the nave: bare rubble with a few rags of plaster, a blocked arch and a brick string.
            arches = [head(w/2-.65, w/2+.65, 4.0, 5.1, .65, 10)]
            rags = contours(rect(0, w, 3.2, 7.1).difference(arches[0].buffer(.3)), lambda u, y: rough(u, y, 110, 1.3)-.27, (0,), .2)[0][1]
            pale = [(rags, tint(PINK, '8d7c6c', .65)), (rect(0, w, 7.1, 8.1), tint(ROUGH, BLACK, .3))]
        skin(face, DARKRUB, rect(.92, w-.92, low, 7.9).difference(union_all([h.buffer(.02) for h in holes])), -.9, near, True)
        body(face, ROUGH, stage, -.9, 0, holes, arches, jamb=BRICK, paint=pale, ends=False)
        for p, q in blind:
            c, r = (p+q)/2, (q-p)/2
            apse(face, G('ad9584'), p, q, 3.8, 5.6-r, 0, .35, shell=G('9a7f6e'), n=10, m=3)
            brickarch(face, c, 5.6-r, r, .16, 0, 1, .06, 15, segments=10)
            for s in (p-.16, q):
                face.box(OLDBRICK, s, s+.16, 3.8, 5.6-r, -.02, .05, near)
            # Cusped plaster lip, one piece with the head of the niche.
            lip = Polygon([(c-r*cos(pi*i/40)*(1-.16*abs(sin(5*pi*i/40))**.6*1.0), 5.6-r+r*sin(pi*i/40)*(1-.16*abs(sin(5*pi*i/40))**.6)) for i in range(41)]
                          +[(c+r*cos(pi*i/20), 5.6-r+r*sin(pi*i/20)) for i in range(21)]).buffer(0)
            skin(face, G('b09a89', 'asphalt'), lip, .012, near)
        if f is not north:
            # Base of very large rough blocks, leaning out a little.
            y = low
            for k, h in enumerate((1.5, .42, .4, .44, .38, .42)):
                u, out = 0, .16-.025*k
                while u < w-.05:
                    s = min(w-u, rng.uniform(.5, .95))
                    if w-u-s < .3:
                        s = w-u
                    # Courses wander, and the lowest stones lie half under the cobbles.
                    sway = (noise(u*1.7, k*3.1, 1, 145)-.5)*.13
                    grow = (noise(u*2.3, k*5.3, 1, 146)-.5)*.1
                    boulder(face, G(blend(rng.choice(('8f8069', '737b6d', 'b79d75', '83735f', '9c8c74', '6c6a58')), '85786a', .3), 'asphalt'),
                            u, u+s-.01, max(y, -.28)+sway-grow, y+h-.01+sway+grow, -.06, out+.05+rng.uniform(-.02, .03), near, k in (0, 4, 5), u+s > shift_-.2)
                    u += s
                y += h
            stones(face, rect(.5, w-.5, 1.5, 3.45), 0, ('b79d75', '737b6d', '8f5f4c', 'a58e77', '665a4c', 'c2ab8a'), .62, (.22, .34), (.25, .55), out=.05)
            stones(face, rect(.7, w-.7, 3.75, 7.0).difference(union_all([h.buffer(.3) for h in [*holes, *arches]])), 0, ('a5674f', '8a7868', '96806a', 'cbb6a2'), .16, (.14, .2), (.2, .36))
            for lo, hi, out, tone_ in ((3.5, 3.62, .08, '8d4c3a'), (3.62, 3.72, .15, '8f6655'), (3.72, 3.8, .2, '6c4335')):
                face.box(G(tone_), .45 if not shift_ else shift_+.6, w-.45, lo, hi, -.02, out, near if out > .18 or out < .1 else b.core)
            for side in ('left', 'right'):
                if not (f is west and side == 'left'):
                    quoins(face, side, .95, 7.1, ('b6a688', '8f6d5f', 'a8957a', '7f6a5c'), 0, .6, .42, .48, .045, w)
        if f is north:
            sunk(face, G('8a6858', 'block'), arches[0], 0, .16, BRICK, near)
            brickarch(face, w/2, 5.1, .65, .26, 0, 1, .04, 24)
            brickarch(face, w/2, 2.6, .8, .3, 0, 1, .04, 30)
            for p, y0, y1, k in ((.65, 4.0, 5.1, .26), (.8, .4, 2.6, .3)):
                for u in (w/2-p-k, w/2+p):
                    face.box(BRICK, u, u+k, y0, y1, -.02, .035, near)
            for y, e in ((6.7, .1), (6.82, .17)):
                face.box(OLDBRICK, 0, w, y, y+.12, -.02, e, near)
            skin(face, G('2b2621'), head(w/2-.85, w/2+.85, .2, 2.6, .85, 10), -.86, near)
            stones(face, rect(.3, w-.3, .6, 6.6).difference(union_all([rags.buffer(.05), *[g.buffer(.4) for g in (*holes, *arches)]])), 0, ('b79d75', '737b6d', '8f5f4c', 'a58e77', '665a4c'), .4, (.2, .32), (.24, .5), out=.04)
        for p, q in doors:
            # The room behind is dark.
            skin(face, G('2b2621'), rect(p-.05, q+.05, 3.75, 5.85), -.86, near)
            for s in (p-.24, q):
                face.box(BRICK, s, s+.24, 3.8, 5.95, -.02, .1, near)
            face.box(G('a47560', 'block'), p-.34, q+.34, 5.8, 6.08, -.02, .14)
            face.box(OLDBRICK, p-.42, q+.42, 6.08, 6.18, -.02, .2, near)
            # Corbel under the opening.
            for k in range(4):
                face.box(G(('7c5040', '9a7560')[k % 2]), p+.05+k*.13, q-.05-k*.13, 3.38-k*.14, 3.5-k*.14, -.02, .15-k*.03, near)
        # Belfry stage.
        c = w/2 if f is not west else shift_+1.55
        half = .6 if f is not west else .55
        opening = head(c-half, c+half, 8.3, 9.8, half, 10)
        upper = rect(.15, w-.15, 8.0, 12.9+lift)
        skin(face, DARKRUB, rect(.98, w-.98, 8.0, 12.8).difference(opening), -.95, near, True)
        seed = 120+7*sets.index(next(k for k in sets if k[0] is f))
        smudge = wear(upper, lambda u, y: rough(u*1.3, y*.7, seed)+.34*max(0, y-11.2)-.2, [(.03, tint(STAGE, BLACK, .2)), (.16, tint(STAGE, BLACK, .38))])
        smudge += wear(upper, lambda u, y: rough(u, y, seed+3, 1.1)-.14, [(0, tint(STAGE, 'd6c6a6', .45)), (.12, G('a8735c', 'block'))])
        low_ = [head(shift_+u-.175, shift_+u+.175, 9.2, 9.62, .175, 6) for u in (3.05, 3.55)] if f is west else []
        body(face, STAGE, upper, -.95, -.15, [opening], low_, jamb=BRICK, paint=smudge, soft=False, ends=False)
        for g in low_:
            sunk(face, G('7a5343'), g, -.15, .2, OLDBRICK, near)
        brickarch(face, c, 9.8, half, .28, -.15, 1, .06, 22, segments=10)
        for p, q in (((c-half-.35, 10.55), (c, 11.28)), ((c, 11.28), (c+half+.35, 10.55))):
            body(face, OLDBRICK, Polygon([p, q, (q[0], q[1]+.15), (p[0], p[1]+.15)]), -.17, 0, part=near)
        spots = SPOTS if f is south else (.62, 1.72, w-1.72, w-.62) if f is east else ()
        for u in spots:
            face.box(G('9c6a56', 'block'), u-.23, u+.23, 8.2, 11.5, -.17, .0)
            for y, e in ((11.3, .05), (11.5, .1), (11.68, .16)):
                face.box(OLDBRICK, u-.23-e, u+.23+e, y, y+(.1 if y < 11.5 else .18), -.17, .0+e, near)
            for k in range(7):
                face.box(G('b98469'), u-.235, u+.235, 8.6+k*.37, 8.65+k*.37, -.17, .008, near)
        clear = union_all([opening.buffer(.35), *[g.buffer(.1) for g in low_], *[box(u-.25, 8, u+.25, 12) for u in spots]])
        stones(face, rect(.3, w-.3, 8.3, 11.8).difference(clear), -.15, ('c2ab84', '8d9480', '7b8370', 'b39a70', 'a58e77', 'd0bd98', '93604c'), .52, (.17, .33), (.2, .55), out=.05, calm=.15)
        for _ in range(16):
            # Chips and short courses of brick between the stones.
            u, y, n = rng.uniform(.5, w-1.2), rng.uniform(8.5, 11.7), rng.randint(1, 4)
            for k in range(n):
                g = rect(u+k*.25, u+k*.25+.23, y, y+.055)
                if not clear.intersects(g) and u+k*.25+.3 < w:
                    face.box(G(rng.choice(('96604d', 'a86f58', '834f3f'))), u+k*.25, u+k*.25+.23, y, y+.055, -.17, rng.uniform(-.125, -.1), near, True)
        for side in {id(south): ('left',), id(west): ('right',), id(north): ('left', 'right')}.get(id(f), ()):
            # Large squared stones close the corner.
            a_, e_ = (.15, w-.15)
            y = 8.2
            for k in range(9):
                h, t = rng.uniform(.34, .46), (.66, .42)[k % 2]*rng.uniform(.9, 1.1)
                if y+h > 11.86:
                    h = 11.86-y
                if h > .1:
                    boss(face, G(blend(rng.choice(('b9a887', '8e9483', 'a8957a', 'c4b391', '97937d')), 'a89a80', .2), 'asphalt'), *((a_, a_+t) if side == 'left' else (e_-t, e_)), y+.01, y+h-.01, -.17, -.09, .03, near)
                y += h
    # Cornices run round the whole tower and break over the pilasters.
    plan = box(0, -depth, 6.22, 0)
    hollow = plan.buffer(-.55, join_style='mitre')
    ring = lambda out: plan.buffer(out, join_style='mitre').difference(hollow)
    piers = union_all([box(u-.3, -3, u+.3, .1) for u in SPOTS]+[box(3, -v-.3, 6.32, -v+.3) for v in (.62, 1.72, 4.88, 5.98)])
    def course(y, steps, breaks=0, chips=0):
        # Pieces have fallen from the edge, more of them from the upper bricks.
        edge = plan.buffer(steps[-1][1]).exterior
        bites = [(edge.interpolate(rng.uniform(0, edge.length)), rng.uniform(.12, .42), rng.uniform(.08, .2)) for _ in range(chips)]
        for i, (h, out, tone_, far) in enumerate(steps):
            shape = ring(out)
            if breaks:
                shape = union_all([shape, piers.buffer(out+breaks, join_style='mitre').difference(hollow)])
            lost = [box(p.x-a-j, p.y-a+j, p.x+a-j, p.y+a+j).intersection(plan.buffer(9).difference(plan.buffer(steps[-1][1]-k-.05*(len(steps)-1-i), join_style='mitre')))
                    for p, a, k in bites if rng.random() < .35+.65*i/len(steps) for j in (rng.uniform(-.06, .06),)]
            if lost:
                shape = union_all([g for g in polygons(shape.difference(union_all(lost))) if g.intersects(plan.buffer(-.2))])
            plate(south, tone_, shape, y, y+h, near)
            if far and out == max(s[1] for s in steps if s[3]):
                plate(south, tone_, ring(out-.06), y+.02, y+h-.02, b.core)
            y += h
    course(7.05, ((.1, .12, G('a8977c'), 0),))
    course(7.62, ((.14, .14, G('95846c'), 0), (.14, .27, G('82725e'), 1), (.16, .4, G('6d6051'), 1), (.1, .46, INK, 0)), 0, 12)
    course(11.86, ((.12, .0, OLDBRICK, 0), (.14, .1, BRICK, 1), (.26, .0, STAGE, 0), (.12, .14, OLDBRICK, 1), (.1, .2, INK, 0)), .06, 16)
    course(12.6, ((.3, -.06, STAGE, 1), (.14, .06, OLDBRICK, 1), (.14, .16, OLDBRICK, 1), (.12, .22, INK, 0)), .08, 16)
    # Loose masonry along the broken top line.
    crown = plan.buffer(-.12).exterior
    for _ in range(46):
        p = crown.interpolate(rng.uniform(0, crown.length))
        x, z, y = south.at(p.x+rng.uniform(-.15, .15), 13.3, p.y+rng.uniform(-.15, .15))
        rock(near, G(rng.choice(('8f7f6a', '7a6f5f', '935f4d', 'a4937a', '6f6a5b')), 'asphalt'), (x, z, y+rng.uniform(-.06, .05)), rng.uniform(.12, .3), rng.uniform(.1, .2), rng.uniform(.06, .17), rng.uniform(0, 3))
    plate(south, DARKRUB, box(.5, -depth+.5, 5.7, -.5), 7.75, 8.0)
    for u, d, y in ((.3, -.3, 13.3), (5.6, -.4, 13.3), (3, -.2, 13.3), (1, .2, 8.2), (5.9, .2, 8.2), (-.2, -3, 8.2), (2, -6.3, 13.3)):
        sprout(south, u, y, d, r=.4, n=16, h=.5)
    x, z, y = south.at(4.7, 13.3, -.5)
    near.tube(G('6b5a45'), [(x, z, y-.1), (x+.1, z, y+.9), (x-.1, z+.1, y+1.7)], [.025, .015, .006], 4)
    # Blank street plate.
    south.box(('Metal', '2d3b50'), 2.79, 3.41, 2.22, 2.79, 0, .07, near)
    south.quad(('Metal', 'f1f1ec'), 2.82, 3.38, 2.25, 2.76, .083, near)
    for u in (.5, 1.6, 2.9, 4.4, 5.7):
        sprout(south, u, foot(south, u, .2), .22, r=.3, n=12, h=.22)
    # Grey service cabinet beside the tower foot.
    x, z, _ = west.at(west.width-.75, 0, .5)
    y = scene.walk_y(x, z)
    near.bar(('Metal', '8b9192'), (x, z), west.a, .8, .4, y-.1, y+1.3)
    near.bar(('Metal', '6f7576'), (x, z), west.a, .86, .46, y+1.3, y+1.35)


WINDOWS = (8.3, 13.1, 17.7, 22.3, 27.0, 31.7)


def compania_long(b, low):
    """Long wall on Calle 7a with six empty windows and the side portal."""
    f, near, d = b.edges[1], b.near, -.35
    WALL = G('947c68', 'stone')
    c, w = 22.1, f.width
    holes = [head(u-.55, u+.55, 7.5, 9.15, .55, 8) for u in WINDOWS]
    door = head(c-1.3, c+1.3, 1.0, 4.6, 1.3, 12)
    shape = Polygon([(6.5, low), (w, low), (w, 11.3), (34.5, 11.35), (34.4, 10.72), (6.5, 10.72)])
    marks = []
    for u in (7.3, 9.6, 11.4, 14.6, 16.1, 19.4, 24.3, 25.6, 28.9, 30.2, 33.4):
        marks.append((streak(u, 10.8, rng.uniform(.8, 1.9), rng.uniform(3.5, 8.5), .18), tint(WALL, BLACK, rng.uniform(.42, .68))))
    for u, y, r, s in ((10.2, 3.8, 1.4, 1.9), (15.2, 5.2, 1.2, 1.7), (12.5, 6.6, .9, .7), (17.5, 3.1, 1.3, 1.2), (26.5, 4.6, 1.2, 2.2), (29.7, 3.6, 1.0, 1.5), (32.4, 5.8, 1.1, 1.9), (20, 8.3, .8, .8)):
        marks.append((patch(u, y, r, s), tint(WALL, 'd0a991', .5)))
    marks.append((Polygon([(6.5, low), (w, low), (w, 2.2), (30, 2.0), (24, 1.7), (15, 1.2), (6.5, .7)]), tint(WALL, BLACK, .32)))
    body(f, WALL, shape, -1.3, d, [*holes, door], back=RUBBLE, jamb=BRICK, paint=marks)
    f.box(G('5b473c'), 6.5, 34.4, 10.72, 10.84, -1.4, d+.12)
    for u in WINDOWS:
        brickarch(f, u, 9.15, .55, .24, d, 1, .03, 20, segments=8)
        for s in (u-.79, u+.55):
            f.box(BRICK, s, s+.24, 7.5, 9.15, d-.02, d+.025, near)
        f.box(OLDBRICK, u-.72, u+.72, 7.38, 7.5, d-.1, d+.07, near)
        skin(f, tint(WALL, BLACK, .6), streak(u, 7.38, .7, 1.5), d+.014, near)
    clear = union_all([h.buffer(.35) for h in holes]+[box(c-2.8, -2, c+2.8, 7.4)])
    stones(f, Polygon([(6.9, .5), (w-.1, 1.9), (w-.1, 10.5), (6.9, 10.5)]).difference(clear), d,
           ('a77f5f', '6d6f5c', '8a5140', 'b89a7c', '5b5147', 'c1a58c', '7d7a68'), .22, (.2, .34), (.24, .52), out=.024, calm=.55)
    for k in range(13):
        u, y = rng.uniform(7.5, 32), rng.uniform(2.2, 7.0)
        if abs(u-c) > 3.6:
            f.box(PLAIN_BRICK, u, u+rng.uniform(.9, 2.2), y, y+.055, d-.02, d+.02, near)
    footing(f, 6.7, c-2.7, d, STONES)
    footing(f, c+2.7, w-.05, d, STONES)
    for u, y in ((9, 10.85), (15, 10.85), (19.7, 10.85), (25, 10.85), (30, 10.85), (34.9, 11.3)):
        sprout(f, u, y, d-.4, r=.4, n=11, h=.4)
    # Side portal: coupled brick pilasters, stepped archivolt and raking pediment.
    for s in (-1, 1):
        for off, out in ((1.72, .2), (2.3, .3)):
            u = c+s*off
            base = foot(f, u, 0)
            f.box(G('85735f', 'paver'), u-.34, u+.34, low, base+.85, d-.02, d+out+.14)
            f.box(G('9c8569'), u-.38, u+.38, base+.85, base+1.0, d-.02, d+out+.2, near)
            f.box(G('935f4d', 'block'), u-.25, u+.25, base+1.0, 5.3, d-.02, d+out)
            f.box(G('a5674f', 'block'), u-.14, u+.14, base+1.15, 5.1, d+out-.02, d+out+.05, near)
            for y, e in ((5.25, .05), (5.36, .11), (5.47, .17)):
                f.box(OLDBRICK, u-.25-e, u+.25+e, y, y+.11, d-.02, d+out+e, near)
            f.box(BRICK, u-.25, u+.25, 5.58, 6.0, d-.02, d+out)
    y = 6.0
    for h, out, tone_ in ((.1, .32, OLDBRICK), (.1, .42, BRICK), (.08, .5, G('4f4038'))):
        for a, e in ((c-2.75, c-1.35), (c+1.35, c+2.75)):
            f.box(tone_, a-out*.15, e+out*.15, y, y+h, d-.02, d+out, b.core if h == .1 else near)
        y += h
    for p, q in (((c-2.8, 6.25), (c, 7.05)), ((c, 7.05), (c+2.8, 6.25))):
        for h0, h1, out, tone_ in ((0, .16, .25, BRICK), (.16, .28, .38, OLDBRICK), (.28, .36, .45, G('4f4038'))):
            body(f, tone_, Polygon([(p[0], p[1]+h0), (q[0], q[1]+h0), (q[0], q[1]+h1), (p[0], p[1]+h1)]), d-.02, d+out, part=b.core if h0 == .16 else near)
    skin(f, G('93604c', 'block'), Polygon([(c-2.6, 6.2), (c+2.6, 6.2), (c, 7.05)]).union(rect(c-1.35, c+1.35, 5.95, 6.3)), d+.06)
    for r0, r1, out in ((1.3, 1.45, .08), (1.45, 1.6, .16), (1.6, 1.74, .24)):
        band(f, G(('a5674f', '935f4d', '7f4939')[int((out-.05)/.08)], 'block'), c, 4.6, r0, r1, d, out, 1, 14, b.core if out == .16 else near)
    voussoirs(f, ringcurve(c, 4.6, 1.31), .13, [G('b17458'), G('8f4c38'), G('a55f47')], d+.092, 40)
    for s in (c-1.45, c+1.3):
        f.box(OLDBRICK, s-.06, s+.21, 4.45, 4.6, d-.02, d+.26, near)
    gate(f, GATE, c, 2.58, 1.2, 4.6, 1.29, -.75, (2.0, 3.0), 3.9, mesh=4.35)
    near.tube(('Concrete', 'ded9cd'), [f.at(c+2.72, v, d+.1) for v in (1.2, 3, 5, 7.3)], .035, 5)
    k = foot(f, c, .6)
    f.box(G('8b8072'), c-1.45, c+1.45, low, k+.15, -.5, .62)
    f.box(G('978b7a'), c-1.35, c+1.35, low, k+.3, -1.3, .28)


def compania_nave(b, low):
    near, core = b.near, b.core
    thick = .95
    # West wall. Its inner face is the one seen through the side gate.
    south, north = (-1684.41, 2027.44), (-1681.7, 1997.01)
    outer = facing(b, north, south)
    f = inner(b, outer, thick)
    w = f.width
    bays = (4.1, 8.8, 13.5, 18.2, 22.8, 27.3)
    holes = [head(u-.55, u+.55, 7.5, 9.1, .55, 8) for u in bays]
    door = Polygon([(bays[2]-1.35, .4), (bays[2]+1.35, .4), *arc(bays[2]-1.35, bays[2]+1.35, 4.5, .45, 8)[::-1]])
    arches = [head(u-1.6, u+1.6, .5, 4.85, 1.6, 12) for i, u in enumerate(bays) if i != 2]
    WALL = G('8a7c67', 'stone')
    shape = Polygon([(0, low), (w, low), (w, 10.9), *ragged([(w, 10.9), (20, 10.75), (8, 10.7), (0, 11.2)], 2, .06)[1:]])
    marks = weather(WALL, shape, 5, 4, (BLACK, 'c7a789'), (1, 2.4), 10.7)
    body(f, WALL, shape, -thick, 0, [*holes, door], arches, back=RUBBLE, jamb=BRICK, paint=marks)
    f.box(OLDBRICK, 0, w, 10.35, 10.47, -.02, .12)
    f.box(G('6b4a3d'), 0, w, 10.47, 10.56, -.02, .2, near)
    for i, u in enumerate(bays):
        brickarch(f, u, 9.1, .55, .26, 0, 1, .03, 20, segments=8)
        for s in (u-.81, u+.55):
            f.box(BRICK, s, s+.26, 7.4, 9.1, -.02, .03, near)
        if i == 2:
            brickarch(f, u, 4.5, 1.35, .42, 0, .34, .04, 26)
            f.box(('Concrete', '5b4531'), u-1.35, u+1.35, 4.28, 4.5, -.6, -.2, near)
            for s in (u-1.75, u+1.35):
                f.box(BRICK, s, s+.4, .4, 4.6, -.02, .05, near)
            gate(f, GREEN, u, 2.68, 1.0, 4.28, .01, -.5, (1.9,), 3.3)
            continue
        apse(f, G('90735c', 'block'), u-1.6, u+1.6, .5, 4.85, 0, .55, near, n=10, m=4)
        brickarch(f, u, 4.85, 1.6, .45, 0, 1, .04, 48)
    for u in (1.75, 6.45, 11.15, 15.85, 20.5, 25.05, 29.2):
        f.box(G('9a6a56', 'block'), u-.35, u+.35, .3, 10.3, -.02, .2)
        for y, e in ((6.7, .06), (6.82, .12), (10.05, .07), (10.18, .14)):
            f.box(OLDBRICK, u-.35-e, u+.35+e, y, y+.12, -.02, .2+e, near)
        boss(f, G('85735f'), u-.5, u+.5, .3, 1.35, 0, .45, .08)
    clear = union_all([h.buffer(.3) for h in holes]+[h.buffer(.5) for h in arches]+[door.buffer(.5)]+[box(u-.4, 0, u+.4, 11) for u in (1.75, 6.45, 11.15, 15.85, 20.5, 25.05, 29.2)])
    stones(f, rect(.2, w-.2, 1.1, 10.2).difference(clear), 0, STONES, .3)
    # Inner face of the street wall: the same bays as shallow relief.
    e = b.edges[1]
    g = inner(b, e, 1.3)
    L = g.width
    for u in WINDOWS:
        brickarch(g, L-u, 9.15, .55, .26, 0, 1, .03, 18, segments=8)
    for u in (10.7, 15.4, 24.75, 29.35):
        g.box(G('9a6a56', 'block'), L-u-.35, L-u+.35, .3, 10.3, -.02, .18)
        g.box(OLDBRICK, L-u-.45, L-u+.45, 10.1, 10.28, -.02, .3, near)
    for u in (8.3, 13.1, 17.7, 27, 31.7):
        brickarch(g, L-u, 4.85, 1.55, .4, 0, 1, .03, 40)
        skin(g, G('85715e', 'block'), head(L-u-1.55, L-u+1.55, .5, 4.85, 1.55, 12), .015, near)
    brickarch(g, L-22.1, 4.6, 1.3, .42, 0, 1, .04, 36)
    # Timber prop behind the north leaf of the side gate.
    near.tube(('Concrete', '43362c'), [g.at(L-23.1, 1.1, .9), g.at(L-23.2, 5.2, .05)], .07, 4)
    # North end wall with one wide blind arch.
    n = facing(b, b.edges[0].at(b.edges[0].width, 0, -1.0)[:2], b.edges[0].at(0, 0, -1.0)[:2])
    w = n.width
    top = ragged([(w, 11.35), (15, 11.6), (11, 12.1), (6, 11.5), (0, 11.3)], .9, .16)
    shape = Polygon([(0, low), (w, low), *top])
    chancel = head(w/2-4, w/2+4, .8, 5.6, 4, 18)
    body(n, RUBBLE, shape, -1.0, 0, blind=[chancel], back=RUBBLE, paint=weather(RUBBLE, shape, 4, 3, top=11.3))
    sunk(n, G('857461', 'stone'), chancel, 0, .5, BRICK)
    brickarch(n, w/2, 5.6, 4, .6, 0, 1, .06, 96, segments=18)
    for s in (w/2-4.75, w/2+4):
        n.box(G('9a6a56', 'block'), s, s+.75, .6, 5.6, -.02, .16)
        n.box(OLDBRICK, s-.08, s+.83, 5.35, 5.6, -.02, .28, near)
    stones(n, rect(1, w-1, 1.6, 11).difference(chancel.buffer(.8)), 0, STONES, .2)
    # Interior planting: pots along the walls and one tall coconut palm.
    def level(x, z):
        return compania_floor(x, z)
    for u, d, h in ((5.5, 1.3, 1.7), (9.5, 1.4, 2.0), (16.6, 1.2, 1.5), (21, 1.5, 2.1), (25.6, 1.4, 1.7)):
        x, z, _ = f.at(u, 0, d)
        areca(near, x, z, level(x, z), h)
    for u, d, h in ((9.9, 1.5, 1.6), (17.5, 1.5, 1.9), (26.5, 1.5, 1.6)):
        x, z, _ = g.at(L-u, 0, d)
        areca(near, x, z, level(x, z), h)
    x, z, _ = f.at(18.6, 0, 3.4)
    palm(near, x, z, level(x, z)-.1, 12.6, (-.7, -.5))
    # Low remains at the wall feet.
    for u in (2.5, 7.2, 19.8, 23.5, 28):
        x, z, y = f.at(u, 0, .75)
        boss(f, G(rng.choice(STONES)), u-.9, u+.9, .2, 1.45, .2, .75, .15)


# =================================================================================
# 2. Arco Chato, ruin of Santo Domingo
# =================================================================================
CHATO = 7.75
RED, BLOOM = G('8c7063', 'block'), 'd3c6b8'


def chato_floor(x, z):
    f = scene.front
    s = -((x-f.p[0])*f.n[0]+(z-f.p[1])*f.n[1])
    base = 8.2+max(0, s)*.028
    if s > 30:
        base = 9.02+min(3, int((s-30)/.35)+1)*.15
    return max(base, scene.ground(x, z)+.2)


def chato():
    b = start('w301268840', 'Arco Chato', CHATO, RED)
    f = scene.front = b.edges[0]
    chato_front(b, f)
    chato_sides(b)
    chato_arch(b, f)
    chato_north(b)
    near = b.near
    # Terracotta floor, three steps up to the old sanctuary.
    ring = b.shape.buffer(-.1)
    east = b.edges[8]
    annexe = Polygon([(-1461.05, 2022.3), (-1455.5, 2022.8), (-1454.0, 2007.4), (-1461.4, 2006.7)])
    strip = lambda s0, s1: Polygon([f.at(u, 0, -s)[:2] for u, s in ((-8, s0), (30, s0), (30, s1), (-8, s1))])
    flat = ring.difference(annexe)
    plain = lambda x, z: max(8.2+max(0, -((x-f.p[0])*f.n[0]+(z-f.p[1])*f.n[1]))*.028, scene.ground(x, z)+.2)
    scene.sheet(b.core, TILE, flat.intersection(strip(-1, 30)), plain)
    for k in range(3):
        lift = lambda x, z, k=k: max(9.19+k*.15, scene.ground(x, z)+.2)
        shape = flat.intersection(strip(30+.35*k, 30+.35*(k+1) if k < 2 else 60))
        scene.sheet(b.core if k == 2 else near, TILE, shape, lift)
        edge = LineString([f.at(u, 0, -30-.35*k)[:2] for u in (-.9, 16.6)]).intersection(flat)
        scene.riser(near, PLAIN_BRICK, edge, lambda x, z, k=k: 9.0+k*.15, lambda x, z, k=k: 9.19+k*.15)
    scene.sheet(b.core, G('8a7458', 'soil'), annexe, lambda x, z: scene.ground(x, z)+.3)
    for _ in range(7):
        x, z = rng.uniform(-1460, -1455.4), rng.uniform(2008.5, 2021)
        weeds(near, x, z, scene.ground(x, z)+.3, .7, 26, .9)
    palm(near, -1457.3, 2012.5, scene.ground(-1457.3, 2012.5)+.25, 9.5, (.1, .1), 13, 'a9a597')
    # Plaza flags run on from the street floor to the front and under its steps.
    strip_ = Polygon([(-1478.44, 2047.6), (-1478.53, 2049.0), (-1477.37, 2049.6), (-1477.02, 2050.77), (-1477.6, 2051.86), (-1478.88, 2052.24),
                      (-1478.94, 2053.4), (-1464.03, 2054.94), (-1463.5, 2049.1)]).difference(union_all([b.shape, scene.footprints['w301268554']]))
    flags(near, strip_, scene.walk_y, (-1476, 2055), (.0975, -.9952), [G(k, 'asphalt') for k in ('97989a', '8b8c8c', 'a2a29e', '7f807e', '72736f', '9a978f', '686a66')], (.24, .33), (.5, 1.2))
    for _ in range(16):
        u = rng.uniform(.2, f.width-.3)
        if abs(u-9.3) > 3:
            x, z, _y = f.at(u, 0, rng.uniform(.25, .4))
            weeds(near, x, z, scene.walk_y(x, z), .12, 6, .14)
    # Outlines of vanished walls, two fallen lumps with their posts, a blank board.
    def spot(u, s):
        x, z, _ = f.at(u, 0, -s)
        return x, z, chato_floor(x, z)
    for u0, s0, u1, s1 in ((3.5, 20.5, 7, 20.7), (9.5, 24, 13.5, 24.2), (3.2, 20.5, 3.3, 25)):
        m = max(2, round(dist((u0, s0), (u1, s1))/.45))
        for i in range(m):
            t = (i+.5)/m
            x, z, y = spot(u0+(u1-u0)*t+rng.uniform(-.08, .08), s0+(s1-s0)*t)
            near.post(G(rng.choice(STONES)), (x, z), (x, z), y-.05, y+rng.uniform(.12, .26), .3, .2, 6)
    for u in (6.6, 11.4):
        x, z, y = spot(u, 5.6)
        for dx, dz, h, r in ((0, 0, .2, .3), (.2, .12, .17, .2), (-.2, .1, .18, .22), (.02, -.1, .5, .22), (-.06, .08, .66, .15)):
            rock(near, G(rng.choice(('8b6a55', '93806a', '7d6c5b')), 'asphalt'), (x+dx, z+dz, y+h), r, r*.9, .22, rng.uniform(0, 3), 7)
        ends = []
        for i, j in ((-.8, -.6), (.8, -.6), (.8, .6), (-.8, .6)):
            px, pz = shift((x, z), f.a, i, j)
            near.post(('Metal', '74797a'), (px, pz), (px, pz), y, y+.95, .03, .03, 10)
            near.post(('Metal', '74797a'), (px, pz), (px, pz), y, y+.04, .14, .14, 12)
            ends.append((px, pz))
        for p, q in zip(ends, ends[1:]+ends[:1]):
            near.tube(('Metal', '5d6162'), [(p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t, y+.88-.9*t*(1-t)) for t in (0, .17, .34, .5, .66, .83, 1)], .011, 4)
    x, z, y = spot(12.9, 5.2)
    for i in (-.35, .35):
        near.post(('Metal', '4d4238'), shift((x, z), f.a, i), shift((x, z), f.a, i), y, y+1.9, .03, .03, 5)
    near.bar(('Concrete', 'e5ddcd'), (x, z), f.a, .78, .05, y+.75, y+1.9)
    near.bar(('Concrete', '7c4e34'), (x, z), f.a, .8, .055, y+1.6, y+1.92)
    for u, s, h in ((3.3, 9.0, 2.0), (3.2, 12.5, 1.7), (13.4, 12.5, 1.8), (13.2, 9.0, 1.6), (4.5, 31.6, 1.3), (7.5, 31.8, 1.4), (10.5, 31.6, 1.3), (13.2, 31.8, 1.5)):
        areca(near, *spot(u, s), h)
    return b


def lime_low(u, y):
    """Lime left on the ground order of the front."""
    v = rough(u, y, 1)*.95+.03
    for cu, cy, ru, ry, k in ((.6, 6.3, 1.5, 1.9, .5), (3.5, 5.7, 1.3, 1.6, .34), (6.9, 5.4, 1.1, 2.8, .36), (9.3, 6.5, 2.6, .9, .3),
                              (12.2, 4.9, 1.2, 2.9, .5), (14.6, 5.2, 2.1, 2.6, .28), (3.3, 7.6, 1.5, .5, .2), (2.9, 2.9, 1.9, .9, -.16)):
        v += k*bump(u, y, cu, cy, ru, ry)
    return v-.12*max(0, 2.2-y)


def soot_low(u, y):
    """Black growth: top left corner, between the shafts, under the cornice and at the foot."""
    v = rough(u*1.5, y*.55, 4)*.9-.2
    for cu, cy, ru, ry, k in ((1.1, 7.9, 1.9, 1.1, .62), (2.0, 4.9, .7, 2.4, .36), (4.9, 7.0, 1.2, .8, .2), (16.2, 7.6, .7, 1.1, .25)):
        v += k*bump(u, y, cu, cy, ru, ry)
    return v+.34*max(0, 1-abs(y-8.1)/.55)+.3*max(0, 1-abs(y-2.55)/.35)+.3*max(0, 1-y/.7)


def lime_high(u, y):
    v = rough(u, y, 2)*.9+.05+.3*bump(u, y, 4.4, 10.6, 1.7, 2)+.22*bump(u, y, 7.6, 10.6, 1.3, 2.2)+.2*bump(u, y, 13.9, 10.2, 1.5, 2)
    return v-.5*max(0, 9.1-y)-.3*max(0, y-12.9)


TOPS = (3.1, 7.7, 10.9, 14.85)


def rust_high(u, y):
    """Redder brick below the upper cornice, at the strip heads, and just over the main cornice."""
    return rough(u, y, 6, 1.1)*.85-.3+.55*max(0, 1-abs(y-13.9)/.8)+.34*max(0, 1-abs(y-8.7)/.55)+max(.42*bump(u, y, c, 13.1, .75, 1.3) for c in TOPS)


def chato_front(b, f):
    near, w, c, low = b.near, f.width, 9.3, -1.5
    INK, CORN = G('41372f'), G('8c5a4a', 'block')
    door = head(c-1.45, c+1.45, .35, 4.2, 1.45, 14)
    niches = [head(u-.325, u+.325, 4.8, 6.15, .325, 8) for u in (3.5, 15.0)]
    wall = rect(0, w, low, 8.45)
    # Thin dark brick under broad lime, black at the top left, redder repairs near the door.
    LOW = [(.0, .16), (.07, .3), (.14, .44), (.22, .58), (.33, .74)]
    marks = [(rect(c+2.55, 14.6, .4, 2.0).difference(union_all([rect(p, p+.4, 1.7, 2) for p in (12.2, 13.5)])), tint(RED, 'a5452f', .4))]
    # Damp deepens in small steps and the lime thins out before it, so no stain has a hard edge.
    marks += wear(wall, soot_low, [(k, tint(RED, BLACK, t)) for k, t in ((-.02, .1), (.04, .21), (.1, .33), (.18, .47), (.28, .62))], .24)
    marks += wear(wall, lambda u, y: min(lime_low(u, y), -2.4*(soot_low(u, y)+.03)), [(k, tint(RED, BLOOM, t)) for k, t in LOW])
    # Behind the door the wall is cut back as a deep square recess under a flat brick arch.
    bow = [segment(c, 2.05, 5.72, .6)(i/12)[0] for i in range(13)]
    wide = Polygon([(c-2.05, .35), (c+2.05, .35), *bow[::-1]])
    DARKRED = G('6f4c3f', 'block')
    body(f, G('8b7868', 'stone'), wall, -1.7, -.8, [wide], back=G('8b7868', 'stone'), jamb=G('7d5b4c', 'block'))
    TAR = ('Concrete', '2e2622')
    f.box(TAR, c-1.66, c+1.66, 5.5, 5.72, -1.24, -1.02, near, True)
    for v in (c-1.66, c+1.5):
        f.box(TAR, v, v+.16, .4, 5.5, -1.22, -1.04, near, True)
    for p, q in ((c-2.06, c-1.66), (c+1.66, c+2.06)):
        f.box(G('84695a', 'block'), p, q, .3, 5.72, -1.3, -.78, near)
    body(f, RED, wall, -.8, 0, [door], niches, back=DARKRED, jamb=G('b09a80'), paint=marks, soft=False, edge=RED, skip=lambda p, q: p[1] == q[1] == 8.45 and min(p[0], q[0]) > 2.7)
    cols = union_all([box(u-.55, 2.3, u+.55, 7.1) for u in PAIRS])
    PALE = [G(k) for k in ('95857a', 'a69688', 'b6a798', 'c6b9aa', 'd0c5b8')]
    bricks = rect(.05, w, 2.35, 8.1).difference(union_all([door.buffer(.5), *[g.buffer(.2) for g in niches], cols]))
    joints(f, bricks, .005, PALE, tone_at=lambda u, y: .6+1.0*lime_low(u, y)-.9*max(0, soot_low(u, y)), hidden=union_all([rect(3.5-.8, 3.5+.8, 4.9, 7.0), rect(15-.52, 15+.52, 4.9, 7.0), rect(c-2.55, c-1.85, .1, 6.5), rect(c+1.85, c+2.55, .1, 6.5)]))
    # Stone footing, plinth and its black moulding.
    for a, e in ((0, c-2.3), (c+2.3, w)):
        footing(f, a, e, .08, ('8b8272', '77705f', 'a39580', '6b5f52'), (.1, .26), (.1, .2), mix=.35)
        f.box(tint(RED, BLACK, .2), a, e, -.6, 2.0, -.02, .07)
        washed(f, rect(a, e, -.6, 2.0), .1, tint(RED, BLACK, .08), marks)
        joints(f, rect(a+.02, e, .35, 1.95), .105, PALE, .42, hidden=union_all([rect(u-.58, u+.58, 0, 2) for u in PAIRS]))
        for h, lo, out, tone_ in ((.1, 2.0, .16, CORN), (.1, 2.1, .25, CORN), (.1, 2.2, .3, INK)):
            shape = [box(a, -.1, e, out)]+[box(u-.62, -.1, u+.62, out+.3) for u in PAIRS if a < u < e]
            plate(f, tone_, union_all(shape).intersection(box(0, -1, w, 2)), lo, lo+h, b.core if lo == 2.1 else near)
        for u in PAIRS:
            if a < u < e:
                f.box(tint(RED, BLACK, .12), max(0, u-.58), min(w, u+.58), -.6, 2.0, 0, .42)
                joints(f, rect(max(0, u-.57), min(w, u+.57), .35, 1.95), .425, PALE, .4)
    # Four pairs of round columns. The west pairs keep their plaster.
    LIMED, BARE = G('bdb3a2', 'asphalt'), G('9a7763', 'block')
    SOOT = [(k, tint(LIMED, t, m)) for k, t, m in ((-.06, '857d71', .3), (.03, '857d71', .7), (.11, '6b6459', .8), (.2, '4b453d', .8), (.3, '38332d', .9))]
    MILKY = [(k, tint(BARE, 'cbb9a6', m)) for k, m in ((-.1, .22), (.02, .42), (.14, .62))]
    sooty = lambda seed: lambda w, y: rough(w*1.5+seed*2.3, y*.5, 30+seed, .7)*1.05-(.02, .0, .1, .07)[seed % 4]+.2*max(0, 1-abs(y-2.7)/.5)+.12*max(0, 1-abs(y-6.1)/.5)
    milky = lambda seed: lambda w, y: rough(w*1.2+seed*1.7, y*.8, 50+seed, .8)
    for k, u in enumerate(PAIRS):
        old = k < 2
        d = .3
        for j, s in enumerate((-.29, .29)):
            v = min(w-.24, u+s)
            block(f, CORN, v, d, .5, 2.3, 2.45)
            worn(f, v, d, 2.45, 6.25, .215, .19, LIMED if old else BARE, SOOT if old else MILKY, (sooty if old else milky)(k*2+j), 20, .1 if old else .16, 26 if old else 0)
            if not old:
                # The bare drums bulge at every other course.
                x, z, h = f.at(v, 0, d)
                for i in range(9):
                    y = h+2.6+i*.41+rng.uniform(-.06, .06)
                    near.post(G(rng.choice(('b79f8b', '8f6c5a', 'a5846f'))), (x, z), (x, z), y, y+.045, .222, .222, 20, False)
            head_ = G(('968c7e', '857b6e')[j]) if old else G('8a6454', 'block')
            for y0, y1, r in ((6.25, 6.37, .46), (6.37, 6.47, .56), (6.47, 6.72, .4), (6.72, 6.84, .5), (6.84, 6.95, .6), (6.95, 7.03, .66)):
                block(f, INK if y0 == 6.95 else head_, v, d-.04, r, y0, y1, near, r+.08)
            spire(f, G('8f8475') if old else G('9a7361'), v, d, .36, 7.03, 7.85, ball=.1)
    # Niches with side strips, hood and a carved bracket.
    for k, u in enumerate((3.5, 15.0)):
        apse(f, G('b59c80'), u-.325, u+.325, 4.8, 6.15, 0, .34, n=8, m=3)
        with aside(310+k, 64 if k else 0):
            chato_side_niche(f, u, *((.56, .71, .28) if k == 0 else (.44, .5, .12)), pale=k == 0)
        f.box(G('8f7f69'), u-.5, u+.5, 4.64, 4.8, -.02, .3, near)
        for i, (v, out) in enumerate(((.36, .25), (.25, .18), (.14, .1))):
            f.box(G(('9f8d73', '857661', '9f8d73')[i]), u-v, u+v, 4.64-.15*(i+1), 4.64-.15*i, -.02, out, near)
    # Door: pilasters, onion finials, low pediment and two nested arches.
    for u in (c-2.2, c+2.2):
        strip(f, RED, u-.35, u+.35, .1, 6.45, -.02, .24, marks[1:])
        joints(f, rect(u-.34, u+.34, .4, 6.4), .245, PALE, .6, run=(.2, .7))
        for y, e in ((6.45, .06), (6.6, .13), (6.74, .2), (6.88, .24)):
            f.box(INK if y > 6.8 else CORN, u-.35-e, u+.35+e, y, y+.14, -.02, .24+e, near if y != 6.74 else b.core)
        x, z, h = f.at(u, 7.02, .2)
        for lo, hi, r, t in ((0, .14, .2, .26), (.14, .42, .26, .34), (.42, .7, .34, .2), (.7, .92, .2, .07), (.92, 1.08, .07, .02)):
            near.post(G('826c5f', 'asphalt'), (x, z), (x, z), h+lo, h+hi, r, t, 14)
    for p, q in (((c-2.2, 6.95), (c, 7.62)), ((c, 7.62), (c+2.2, 6.95))):
        for h0, h1, out, tone_ in ((-.16, 0, .14, RED), (0, .12, .24, CORN), (.12, .2, .32, INK)):
            body(f, tone_, Polygon([(p[0], p[1]+h0), (q[0], q[1]+h0), (q[0], q[1]+h1), (p[0], p[1]+h1)]), -.02, out, part=b.core if h0 == 0 else near)
    band(f, G('b9a78f'), c, 4.2, 1.45, 1.66, 0, .1, 1, 16)
    band(f, G('a8937d'), c, 4.2, 1.66, 1.92, 0, .2, 1, 16, b.core)
    voussoirs(f, ringcurve(c, 4.2, 1.68), .22, [G('c2b29c'), G('a08672'), G('b39d88')], .215, 44)
    f.box(G('b9a68d'), c-.17, c+.17, 5.55, 6.3, 0, .3, near)
    column(f, G('a8926f'), c, .3, 5.62, 5.8, .1, .1, 6, near)
    for s in (c-1.9, c+1.45):
        f.box(G('b19d87', 'asphalt'), s, s+.45, .35, 4.05, -.02, .12)
        f.box(G('8d755e'), s-.05, s+.5, 4.05, 4.22, -.02, .22, near)
    body(f, G('8f6655', 'block'), head(c-1.45, c+1.45, .35, 4.2, 1.45, 14), -.95, -.55, [head(c-1.2, c+1.2, .3, 3.9, 1.2, 12)], back=DARKRED, jamb=G('8a6858', 'block'), part=near)
    voussoirs(f, ringcurve(c, 3.9, 1.22), .22, [G('8f4c38'), G('a55f47'), G('b17458')], -.535, 34)
    f.box(CORN, c-1.5, c-1.12, 3.78, 3.92, -.97, -.5, near)
    f.box(CORN, c+1.12, c+1.5, 3.78, 3.92, -.97, -.5, near)
    for k in range(3):
        f.box(G(('6b6459', '837b6d', '9a9080')[k]), c-2.6+k*.14, c+2.6-k*.14, low, .005+k*.155, -.3, 1.75-k*.47)
    plate(f, TILE, box(c-1.45, -1.7, c+1.45, .3), .3, .47)
    gate(f, GREEN, c, 2.38, .47, 9, 0, -.75, (1.3,), 2.75, top=3.3, spears=True)
    # Main cornice along the whole front, returning at the west end.
    for h, lo, out, tone_ in ((.12, 8.12, .1, CORN), (.12, 8.24, .22, CORN), (.1, 8.36, .32, INK)):
        plate(f, tone_, box(-out, -1.7, w, out).difference(box(c-.7, 0, c+.7, 1)), lo, lo+h, b.core if lo == 8.24 else near)
    plate(f, G('7d6a59', 'stone'), box(0, -1.7, 2.9, 0), 8.4, 8.5)

    # Upper body: paired strips, exposed rubble panels and three empty windows.
    windows = [rect(5.3, 6.3, 9.4, 11.3), rect(c-.7, c+.7, 9.6, 12.0), rect(11.95, 13.0, 9.4, 11.2)]
    upper = rect(2.8, 15.6, 8.45, 14.25)
    RAW, HIGH_ = G('c6baa6', 'stone'), G('ab8f7f', 'block')
    panels = [(pier_zone(4.5, 7.1, 11.75, 14.25).intersection(box(4.2, 11.75+g, 7.2, 14.25)), RAW) for g in (0,)]
    panels += [(pier_zone(8.3, 10.3, 12.35, 14.25), RAW), (pier_zone(11.45, 14.05, 11.65, 14.25), RAW)]
    marks = wear(upper, rust_high, [(.03, tint(HIGH_, 'a5593c', .35)), (.16, tint(HIGH_, 'a5593c', .6)), (.3, tint(HIGH_, 'a5593c', .85))])
    marks += wear(upper, lime_high, [(k, tint(HIGH_, 'dcd1c4', t)) for k, t in ((-.12, .2), (-.02, .36), (.08, .52), (.2, .68), (.32, .82))])
    BACK = G('8b7868', 'stone')
    # Between two thick side piers the wall is thin, and the windows open wide towards the nave.
    splay = [Polygon([(a-SPLAY, lo-.2), (e+SPLAY, lo-.2), *arc(a-SPLAY, e+SPLAY, hi+.2, .28, 8)[::-1]]) for a, lo, e, hi in (q.bounds for q in windows)]
    for piece, deep, open_ in [(upper.intersection(THIN), THICK, splay)]+[(*q, []) for q in side_piers(upper)]:
        body(f, BACK, piece, -deep, -REVEAL, open_, back=BACK, jamb=G('8f8071'), edge=G('8d7a66', 'stone'), skip=lambda p, q: p[1] == q[1])
    plate(f, BACK, box(3.95, -.85, 15.2, -.6), 8.4, 8.45, near)
    body(f, HIGH_, upper, -REVEAL, 0, windows, back=G('96867a', 'asphalt'), jamb=G('b0a08f'), edge=G('8d7a66', 'stone'), paint=panels+marks, soft=False, skip=lambda p, q: p[1] == q[1])
    field = upper.difference(union_all([*[g.buffer(.04) for g, _ in panels], *[g.buffer(.3) for g in windows]]))
    WHITISH = [G(k) for k in ('bba999', 'cabcae', 'd6cbbe', 'dfd6ca')]
    STRIPS = ((2.85, 3.4), (3.62, 4.12), (7.2, 7.7), (7.85, 8.25), (10.35, 10.75), (10.9, 11.4), (14.1, 14.6), (14.85, 15.5))
    joints(f, field, .005, WHITISH, tone_at=lambda u, y: .72+.6*lime_high(u, y), hidden=union_all([rect(a, e, 8.4, 13.9) for a, e in STRIPS]))
    stones(f, union_all([g for g, _ in panels]), 0, ('cfc6b6', '8f8b7c', 'b9a78c', 'd9d3c6', '9d9787', 'a8735c'), .55, (.2, .32), (.22, .45), out=.03)
    for a, e in STRIPS:
        strip(f, HIGH_, a, e, 8.45, 13.9, -.02, .14, marks)
        joints(f, rect(a+.01, e-.01, 8.75, 13.7), .145, WHITISH, .75, run=(.2, .6))
        f.box(CORN, a-.05, e+.05, 13.75, 13.9, -.02, .2, near)
        f.box(CORN, a-.05, e+.05, 8.46, 8.7, -.02, .2, near)
    for g in windows:
        a, lo, e, hi = g.bounds
        skin(f, MORTAR, rect(a-.25, e+.25, hi, hi+.34), .02, near)
        m = round((e-a+.5)/.085)
        for i in range(m):
            u = a-.25+(e-a+.5)*i/m
            lean = (i/m-.5)*.16
            near.face(G(rng.choice(('b39c8a', 'a5806c', 'c3b1a0', 'b0745a'))), *[f.at(*p, .034) for p in ((u+.07, hi+.01), (u, hi+.01), (u+lean, hi+.33), (u+.07+lean, hi+.33))])
        f.box(G('8b8272'), a-.08, e+.08, lo-.1, lo, -.3, .08, near)
    for k, (a, e) in enumerate(((5.25, 6.35), (11.9, 13.05))):
        with aside(320+k):
            chato_panel(f, a, e, k)
    # Worn sandstone niche between the window sill and the door pediment.
    with aside(325, 120):
        chato_niche(f, c)
    # Redder upper cornice under a ragged crest.
    for h, lo, out, tone_ in ((.12, 13.98, .1, G('a8563c')), (.12, 14.1, .22, G('b0603f')), (.1, 14.22, .32, G('8b4733')), (.1, 14.32, .36, INK)):
        f.box(tone_, 2.75, 15.65, lo, lo+h, -.1, out, b.core if lo == 14.1 else near)
    eye, ring = disc(c, 15.9, .9, .76, 20), disc(c, 15.92, 1.36, 1.2, 20)
    top = [(15.6, 14.8), (14.2, 14.9), (13.1, 15.2), (12.2, 15.5), (11.4, 15.75), (10.75, 16.1), (10.5, 16.2), (c, 15.9), (8.1, 16.2), (7.85, 16.1), (7.1, 15.75), (6.1, 15.5), (5.1, 15.6), (4, 15.35), (3.3, 15.55), (2.8, 15.25)]
    crest = Polygon([(2.8, 14.25), (15.6, 14.25), *ragged(top, .4, .12)]).buffer(0).difference(ring)
    CREST = G('9c8d79', 'stone')
    crust = weather(CREST, crest, 4, 2, (BLACK, 'cfc0a8'), (.5, 1))
    for piece, deep in [(g, THICK) for g in polygons(crest.intersection(THIN))]+[(g, deep-.05) for g, deep in side_piers(crest)]:
        body(f, CREST, piece, -deep, -.04, back=G('93806e', 'stone'), paint=crust)
    stones(f, crest.buffer(-.06), -.04, ('b7ab96', '8a8272', 'a5674f', 'c9bda8'), .5, (.18, .3), (.22, .42), out=.05)
    body(f, G('8b6252', 'block'), ring.difference(eye), -THICK-.1, .06, back=G('8b5240', 'block'), jamb=G('a06a50', 'block'))
    for r0, d, n in ((.03, .075, 46), (.24, .078, 52)):
        voussoirs(f, lambda t, r0=r0: ((c-(.9+r0)*cos(tau*t), 15.9+(.76+r0)*sin(tau*t)), (-cos(tau*t), sin(tau*t))), .18, [G('8f4c38'), G('b17458'), G('a55f47'), G('7c4636')], d, n)
    # Broken buttress that steps down to the chapel.
    stub = Polygon([(15.55, 8.45), (w, 8.45), (w, 11.9), (16.25, 12.3), (16.2, 13.1), (15.95, 13.3), (15.9, 14.1), (15.55, 14.5)])
    body(f, CREST, stub, -1.6, -.05, back=CREST, paint=weather(CREST, stub, 1, 1))
    stones(f, stub.buffer(-.05), -.05, ('b7ab96', '8a8272', 'a5674f'), .5, (.2, .3), (.2, .36), out=.06)
    # Raw rubble where the upper body was torn off on the west.
    tear = facing(b, f.at(2.8, 0, -1.7)[:2], f.at(2.8, 0, 0)[:2])
    stones(tear, rect(.05, 1.65, 8.5, 15), 0, ('a89a85', '77705f', '8f5f4c', 'c0b29c', '5f574b'), .75, (.22, .36), (.24, .5), out=.03, keep=rect(.18, 1.68, 8.5, 14.95))
    for _ in range(64):
        u, y = rng.uniform(.1, 1.6), rng.uniform(8.6, 14.9)
        rock(near, G(rng.choice(('a89a85', '8b7f70', '8f5f4c', 'b5a792', '776a5b', '9b6a55')), 'asphalt'), tear.at(max(u, .25), y, rng.uniform(-.02, .1)),
             rng.uniform(.1, .22), rng.uniform(.12, .2), rng.uniform(.07, .15), rng.uniform(0, 3))
    for u, y, d in ((1, 8.5, -.6), (2.2, 8.5, -.3), (3, 15.5, -.5), (5.1, 15.6, -.6), (12, 15.5, -.5), (15.2, 14.8, -.4), (16.1, 13.2, -.5), (4.5, 14.4, .15), (13.4, 14.4, .15), (.3, 8.5, -1.2), (7, 8.5, .2)):
        sprout(f, u, y, d, r=.35, n=13, h=.45)

    # Back of the front, seen from the nave.
    g = inner(b, f, 1.7)
    L = g.width
    h = inner(b, f, THICK)
    k, deep = SPLAY, REVEAL-THICK
    with aside(330, 139):
        for q in windows:
            a, lo, e, hi = q.bounds
            a, e = L-e, L-a
            # Plastered splays from the narrow window to the wide opening inside.
            top = arc(a-k, e+k, hi+.2, .28, 8)
            m = (a+e)/2
            near.face(G('a89888', 'asphalt'), h.at(a-k, lo-.2, 0), h.at(a-k, hi+.2, 0), h.at(a, hi, deep), h.at(a, lo, deep))
            near.face(G('9c8c7d', 'asphalt'), h.at(e, lo, deep), h.at(e, hi, deep), h.at(e+k, hi+.2, 0), h.at(e+k, lo-.2, 0))
            near.face(G('85776a', 'asphalt'), h.at(a, lo, deep), h.at(e, lo, deep), h.at(e+k, lo-.2, 0), h.at(a-k, lo-.2, 0))
            slim = lambda v: a+(v-a+k)/(e-a+2*k)*(e-a)
            for (p, y), (r, t) in zip(top, top[1:]):
                near.face(G('7d5a4b', 'block'), h.at(p, y, 0), h.at(r, t, 0), h.at(slim(r), hi, deep), h.at(slim(p), hi, deep))
            voussoirs(h, segment(m, (e-a)/2+k+.04, hi+.23, .29), .28, [G(c_) for c_ in ('a58a79', '8f6250', 'b59f8d', '7f5646')], .034, round((e-a+2*k)/.085))
            for s in (a-k-.2, e+k):
                washed(h, rect(s, s+.2, lo-.3, hi+.2), .03, G('a5806e', 'block'), [])
    for a, e in ((L-THIN.bounds[2], L-c-1.35), (L-c+1.35, L-THIN.bounds[0])):
        h.box(CORN, a, e, 12.3, 12.42, -.02, .12, near)
    lower_ring = segment(L-c, 2.05, 5.72, .6)
    upper_ring = [(p[0]+n[0]*.44, p[1]+n[1]*.44) for p, n in (lower_ring(i/12) for i in range(13))]
    skin(g, MORTAR, Polygon([*[lower_ring(i/12)[0] for i in range(13)], *upper_ring[::-1]]), .02, near)
    voussoirs(g, lower_ring, .43, [G(k) for k in ('a08574', '8f6250', 'b19a88', '7f5646', 'a5735d')], .035, 50)
    chato_back(g, h, L, c, windows, wide, upper.union(crest))


END = 13.2
# The upper front: depth of the window reveal, of the wall between its side piers, and the splay on each side.
REVEAL, THICK, SPLAY, THIN = .28, .72, .38, box(3.95, 8, 14.4, 20)


def side_piers(shape):
    """The thick ends of the upper front with their depth. The inner half of the east pier is shallower."""
    return [(g, deep) for zone, deep in ((box(0, 0, 3.95, 20), 1.7), (box(14.4, 0, 15.2, 20), 1.2), (box(15.2, 0, 17, 20), 1.7)) for g in polygons(shape.intersection(zone))]


PAIRS = (2.0, 4.95, 13.35, 15.95)


def chato_back(g, h, L, c, windows, wide, whole):
    """Inner face of the front: rubble, brick remains and one ragged field of dark and pale plaster.

    g is the thick wall with its side piers, h the thin wall between them.
    """
    near = g.near
    mirror = lambda shape: scale(shape, -1, 1, origin=(L/2, 0))
    holes = union_all([box(L-q.bounds[2]-SPLAY-.22, q.bounds[1]-.35, L-q.bounds[0]+SPLAY+.22, q.bounds[3]+.78) for q in windows])
    thin, whole = mirror(THIN), mirror(whole).buffer(-.12)
    c = L-c
    field = rect(1.7, L-3.5, 8.5, 12.3).intersection(thin.buffer(-.03)).difference(holes)
    def kept(u, y):
        # Solid between the windows, in rags towards the edges of the wall.
        edge = min(1, (u-1.6)/1.5, (L-3.4-u)/1.5, (y-7.6)/1.2)
        return rough(u, y, 12, 1.3)*1.15+.30*edge-.10-.3*bump(u, y, c-3.9, 11.9, 1.2, .5)-.3*bump(u, y, c+1.8, 11.9, .8, .4)
    def tar(u, y):
        return rough(u, y, 15, 1.2)*.9+.44*max(0, 1-abs(y-10.2)/1.4)-.14
    with aside(331, 21552):
        upper_back(g, h, field, kept, tar, thin, whole, holes)
    # Ground storey: worn brick facing beside the arch, rubble with holes further out.
    skirt = rect(2.0, L-2.0, .5, 7.4).difference(mirror(wide).buffer(.5))
    facing_ = contours(skirt, lambda u, y: rough(u, y, 18, 1.5)*1.1+.55*max(0, 1-(abs(u-c)-2.4)/2.2)-.16, (0,), .2)[0][1]
    BR = G('8d6b5c', 'block')
    washed(g, facing_, .018, BR, wear(skirt, lambda u, y: rough(u, y, 19, 1.1), [(.0, tint(BR, 'c4b2a2', .3)), (.12, tint(BR, 'c4b2a2', .55))], .2))
    joints(g, facing_, .022, [G('8f8176'), G('a29387'), G('b0a194')], .5)
    stones(g, skirt.difference(facing_.buffer(.03)), 0, ('8a7868', '6d665b', 'a5674f', '9a8a76', '5d5852'), .45, (.16, .28), (.2, .42), out=.04)
    for u, y in ((c-3.6, 4.4), (c-3.2, 2.9), (c+3.0, 3.4), (c+3.9, 4.6), (c+2.9, 1.9), (c-4.1, 1.8)):
        skin(g, G('2b2521'), patch(u, y, .14, .16, 7), .03, near)


def upper_back(g, h, field, kept, tar, thin, whole, holes):
    plaster = contours(field, kept, (0,), .17)[0][1]
    PL = G('a39384', 'asphalt')
    dark = [(k, tint(PL, '4f4944', t)) for k, t in ((-.12, .22), (-.02, .42), (.08, .62), (.18, .8), (.3, .95))]
    washed(h, plaster, .02, PL, wear(field, tar, dark, .19))
    TONES = ('8a7868', '6d665b', 'a5674f', '9a8a76', 'b39c84', '5d5852')
    stones(h, field.difference(plaster.buffer(.03)), 0, TONES, .5, (.16, .28), (.2, .42), out=.04)
    head_ = thin.intersection(whole).intersection(box(-9, 12.5, 99, 99)).difference(holes)
    stones(h, head_.buffer(-.04), 0, TONES, .45, (.16, .28), (.2, .42), out=.04)
    half = scale(box(14.4, 0, 15.2, 20), -1, 1, origin=(g.width/2, 0))
    step = Front(g.part, g.near, g.at(g.width, 0, -.5)[:2], g.at(0, 0, -.5)[:2], g.floor)
    for pier in polygons(whole.intersection(box(-9, 8.6, 99, 99)).difference(thin.union(half))):
        stones(g, pier, 0, TONES, .45, (.16, .28), (.2, .42), out=.04)
    for pier in polygons(whole.intersection(half.buffer(-.03)).intersection(box(-9, 8.6, 99, 99))):
        stones(step, pier, 0, TONES, .45, (.16, .28), (.2, .42), out=.04)


def chato_side_niche(f, u, ring, mid, wide, pale):
    """Surround of a small niche: lime ring with a thin brick hood, two plastered pilasters and a low brick gable."""
    near, r = f.near, .325
    LIMED = G('c2b5a5' if pale else 'b39a88', 'asphalt')
    grime = lambda w, y: rough(w*1.6+u*3, y, 150, .6)+.25*max(0, y-6.5)
    stain = [(-.02, tint(LIMED, '6f6558', .25)), (.1, tint(LIMED, '5d544a', .5)), (.22, tint(LIMED, '8a4f3b', .55))]
    hole = head(u-r, u+r, 4.8, 6.15, r, 10)
    zone = head(u-ring, u+ring, 4.8, 6.15, ring, 14).difference(hole)
    body(f, LIMED, zone, -.02, .06, paint=wear(zone, grime, stain, .12), soft=False, part=near)
    # Bricks show through the lime over the head and down the sides.
    for i in range(15):
        if rng.random() < .8:
            t = pi*(i+.5)/15
            a, e = r+.02, r+min(ring-r-.03, rng.uniform(.07, .16))
            pts = [(u-q*cos(t+k), 6.15+q*sin(t+k)) for q, k in ((a, -.045), (e, -.035), (e, .035), (a, .045))]
            near.face(G(rng.choice(('8f4c38', '9f5b45', '7c4636'))), *[f.at(*p, .068) for p in pts])
    for s in (-1, 1):
        y = 4.9
        while y < 6.1:
            a = u+s*(r+ring)/2
            w = rng.uniform(.05, .5*(ring-r))
            if rng.random() < .6:
                skin(f, G(rng.choice(('8f5a48', '9f6550', '7f4f40'))), rect(a-w, a+w, y, y+.045), .067, near)
            y += .085
        # Pilaster on its own corbel, with a moulded head.
        m = u+s*mid
        a, e = m-wide/2, m+wide/2
        shaft = rect(a, e, 5.06, 6.86)
        f.box(LIMED, a+.01, e-.01, 5.06, 6.86, -.02, .125, near)
        washed(f, shaft, .13, LIMED, wear(shaft, grime, stain, .12))
        for v, hand in ((a, -1), (e, 1)):
            pts = [(5.06, -.02), (5.06, .13), (6.86, .13), (6.86, -.02)]
            near.face(LIMED, *[f.at(v, y, d) for y, d in pts[::hand]])
        for y in (5.25, 5.34, 5.43, 5.6, 5.78, 5.87, 6.1, 6.5, 6.6):
            if rng.random() < .75:
                k = rng.uniform(0, wide*.3)
                skin(f, G(rng.choice(('8f5a48', '9f6550', '7f4f40'))), rect(a+k, e-rng.uniform(0, wide*.3), y, y+.045), .136, near)
        for y0, y1, o, tone_ in ((4.98, 5.06, .05, '8a5645'), (4.86, 4.98, .0, '8f7768'), (6.86, 6.93, .03, '8a5645'), (6.93, 7.0, .06, '7c4c3d'), (7.0, 7.06, .09, '4b3d34')):
            f.box(G(tone_), a-o, e+o, y0, y1, -.02, .13+o, near)
    band(f, G('83503f'), u, 6.15, ring, ring+.05, 0, .11, 1, 14, near)
    # Low gable of two raking courses.
    half = mid+wide/2+.07
    for p, q in (((u-half, 7.06), (u, 7.42)), ((u, 7.42), (u+half, 7.06))):
        for lo, hi, out, tone_ in ((0, .06, .12, '93594a'), (.06, .12, .17, '6a453a')):
            body(f, G(tone_), Polygon([(p[0], p[1]+lo), (q[0], q[1]+lo), (q[0], q[1]+hi), (p[0], p[1]+hi)]), -.02, out, part=near)


def chipped(pts, step=.13, bite=.03):
    """Outline of a broken stone: small chips along every side."""
    out = []
    for p, q in zip(pts, pts[1:]+pts[:1]):
        n = max(1, round(dist(p, q)/step))
        for i in range(n):
            t = (i+(rng.uniform(-.3, .3) if i else 0))/n
            out.append((p[0]+(q[0]-p[0])*t+rng.uniform(-bite, bite), p[1]+(q[1]-p[1])*t+rng.uniform(-bite, bite)))
    return Polygon(out).buffer(0)


def chato_panel(f, a, e, k):
    """Rough grey-green slab under a side window, broken wider at its head and cracked down the middle."""
    near, m = f.near, (a+e)/2
    SLAB = G('7f8470', 'asphalt')
    low = (a+.1, e-.24) if k == 0 else (a+.22, e-.16)
    shape = chipped([(low[0], 8.5), (low[1], 8.48), (low[1]+.03, 8.98), (e-.04, 9.0), (e-.1, 9.24), (m+.1, 9.3), (a+.02, 9.33), (a+.0, 9.06), (low[0]+.02, 9.02)])
    grime = lambda u, y: rough(u*1.2, y, 155+k, .6)+.3*bump(u, y, m+.15, 9.1, .35, .14)+.22*max(0, (y-9.0)*2)
    tones = [(.0, tint(SLAB, '6b6a5c', .35)), (.1, tint(SLAB, '5f5a4b', .6)), (.22, tint(SLAB, '4b453a', .75))]
    body(f, SLAB, shape, -.02, .035, paint=wear(shape.envelope.buffer(.02), grime, tones, .09), soft=False, part=near)
    lump = chipped([(a+.08, 9.02), (e-.12, 9.0), (e-.16, 9.2), (m, 9.26), (a+.1, 9.27)], .12, .035)
    body(f, tint(SLAB, '77705f', .5), lump, .02, .085, paint=wear(lump.envelope.buffer(.02), grime, tones, .09), soft=False, part=near)
    # Cracks with a little lime in them.
    for u, y0, y1, w, tone_ in ((m-.03, 8.5, 8.98, .012, 'aaa793'), (m-.22, 8.6, 8.86, .009, '4a483c'), (m+.2, 8.56, 8.8, .008, '4a483c')):
        pts = [(u+rng.uniform(-.03, .03), y0+(y1-y0)*i/5) for i in range(6)]
        for p, q in zip(pts, pts[1:]):
            near.face(G(tone_), *[f.at(*v, .041) for v in ((p[0]+w/2, p[1]), (p[0]-w/2, p[1]), (q[0]-w/2, q[1]), (q[0]+w/2, q[1]))])


def chato_niche(f, c):
    """Tall eroded niche of yellow sandstone: two upright pilasters, a deep arched recess and a broken mossy head."""
    near = f.near
    STONE_ = G('b8a47c', 'asphalt')
    def grey(u, y):
        return rough(u*1.4, y*.8, 70, .8)+.3*bump(u, y, c+.1, 9.72, .9, .2)+.25*bump(u, y, c-.1, 7.95, .6, .22)
    tones = [(.02, tint(STONE_, '8d8475', .4)), (.13, tint(STONE_, '7c7868', .6)), (.25, tint(STONE_, '5f5b50', .7))]
    # Square slab that the pilasters stand on. Only its foot narrows, in broken steps.
    slab = chipped([(c-.2, 7.72), (c+.3, 7.71), (c+.38, 7.95), (c+.7, 8.06), (c+.77, 8.22), (c+.76, 9.56), (c-.76, 9.6), (c-.77, 8.2), (c-.52, 8.08), (c-.42, 7.9)], .16, .02)
    hollow = head(c-.27, c+.27, 8.24, 9.1, .27, 12)
    stains = wear(slab.envelope.buffer(.02), grey, tones, .1)
    f.box(STONE_, c-.7, c-.34, 8.3, 9.5, -.02, .12)
    f.box(STONE_, c+.34, c+.7, 8.3, 9.5, -.02, .12)
    body(f, STONE_, slab, -.02, .2, blind=[hollow], paint=stains, soft=False, part=near)
    # The recess is round at the back and cuts into the wall behind the slab.
    apse(f, G('a8956f', 'asphalt'), c-.27, c+.27, 8.24, 9.1, .2, .19, n=8, m=3, dome=G('7a6c52', 'asphalt'), foot=G('9a8a68', 'asphalt'))
    band(f, tint(STONE_, '8d8475', .25), c, 9.1, .27, .33, .19, .05, 1, 12, near)
    for y in (8.56, 8.92):
        for i in range(8):
            g, h = pi*i/8, pi*(i+1)/8
            p, q = [(c-.262*cos(t), .2-.183*sin(t)) for t in (g, h)]
            near.face(G('c9c0a4'), f.at(q[0], y, q[1]), f.at(p[0], y, p[1]), f.at(p[0], y+.014, p[1]), f.at(q[0], y+.014, q[1]))
    # Left pilaster stands free of the slab edge, the right one is stepped. Both are upright and lose their foot.
    for pts, out in ((((c-.68, 8.36), (c-.42, 8.34), (c-.42, 9.44), (c-.68, 9.46)), .36),
                     (((c+.36, 8.06), (c+.53, 8.04), (c+.53, 9.42), (c+.36, 9.42)), .3),
                     (((c+.51, 8.22), (c+.72, 8.24), (c+.72, 9.42), (c+.51, 9.42)), .38)):
        piece = chipped(list(pts), .22, .012)
        body(f, tint(STONE_, 'c9a866', .35), piece, .1, out, paint=stains, soft=False, part=near)
    # Broken cornice, grey and mossy, higher on the left.
    for pts, out, tone_ in ((((c-.8, 9.44), (c+.8, 9.4), (c+.82, 9.58), (c+.5, 9.63), (c+.2, 9.68), (c-.05, 9.7), (c-.3, 9.76), (c-.55, 9.86), (c-.8, 9.84)), .3, '8d8768'),
                            (((c-.84, 9.53), (c+.3, 9.5), (c+.34, 9.62), (c-.28, 9.68), (c-.56, 9.79), (c-.83, 9.77)), .37, '857e62'),
                            (((c+.3, 9.4), (c+.84, 9.38), (c+.8, 9.52), (c+.34, 9.55)), .35, '7f7a5f')):
        piece = chipped(list(pts), .11, .022)
        body(f, G(tone_, 'asphalt'), piece, .0, out, paint=wear(piece.envelope.buffer(.02), lambda u, y: rough(u, y, 76, .5), [(.0, G('77745c', 'asphalt')), (.13, G('5d6045', 'asphalt'))], .1), soft=False, part=near)
    for a, e, y0, y1, out in ((c-.74, c-.38, 8.1, 8.36, .3), (c-.5, c-.1, 7.92, 8.22, .26), (c-.14, c+.36, 7.84, 8.2, .3), (c+.4, c+.78, 8.0, 8.24, .32), (c-.3, c+.24, 7.68, 7.9, .24)):
        boulder(f, G(rng.choice(('a89a72', '9c8f6c', '8d826a')), 'asphalt'), a, e, y0, y1, .0, out)


def chato_sides(b):
    """Side chapels between brick piers on both sides of the nave."""
    near, core = b.near, b.core
    west, east = b.edges[1], b.edges[8]
    W, low, deep = west.width, -1.5, 2.3
    STONE_, FACE = G('927c69', 'stone'), G('8f6b57', 'stone')
    wi = inner(b, west, deep)
    ei = inner(b, east, deep)
    E = ei.width
    bays = ((2.45, 5.35, 4.25), (8.5, 11.7, 4.7), (13.0, 18.0, 4.1))
    portal, dw = 10.1, (9.15, 11.05)

    # West side. It breaks off in the third bay.
    end = END
    top = [(1.6, 9.2), (5.4, 8.9), (6.6, 9.6), (8.2, 9.5), (8.3, 8.3), (11, 8.1), (12.4, 7.9), (end, 7.5)]
    stop = end-.55
    inside = Polygon([(1.6, low), (stop, low), (stop, 7.55), *ragged([*top[:-1], (stop, 7.6)], .5, .12)[::-1][1:]]).buffer(0)
    arches = [head(a, c, .3, s, (c-a)/2, 14) for a, c, s in bays]
    bricked = [(pier_zone(5.3, 8.6), G('a0725e', 'block')), (pier_zone(1.3, 2.5), G('a0725e', 'block')), (toothed(11.95, -2, 20, 11.5), G('a0725e', 'block'))]
    body(wi, FACE, inside, -1.7, 0, arches[1:2], arches[:1], back=FACE, jamb=G('8d7763', 'stone'), paint=bricked, soft=False, edge=STONE_)
    # Outer wall on Calle 3a with the ochre portal. u runs from the north there.
    u = lambda s: W-s
    hole = head(u(portal)-1.3, u(portal)+1.3, .5, 4.9, 1.3, 12)
    shape = Polygon([(u(stop), low), (W-4, low), (W-4, 8.35), *ragged([(W-4, 8.35), (18.5, 7.85), (u(stop), 7.5)], .5, .12)[1:]]).buffer(0)
    PURPLE = G('86705f', 'stone')
    body(west, PURPLE, shape, -.6, 0, [hole], back=FACE, jamb=G('9f8764'), edge=STONE_, paint=weather(PURPLE, shape, 3, 2, (BLACK, 'cdb49c'), (1, 2.5)))
    stones(west, rect(u(portal)+2.05, W-4.05, 1.0, 7.7), 0, ('7a5148', 'a78c66', '6f6a57', '8f4c38', 'b7a68c'), .5, out=.03)
    stones(west, rect(u(end)+.2, u(portal)-2.05, 1.3, 7.3), 0, ('7a5148', 'b39a6c', '6f6a57', '9a8a76'), .55, out=.05, keep=shape.buffer(-.1))
    chato_break(b, west, u(stop), deep)
    # Brick return of the façade.
    back = rect(W-4, W, low, 8.45)
    bloom = wear(back, lambda q, y: soot_low(q-W+9.6, y)+.2*bump(q, y, W-1.9, 6.8, .5, 1.6), [(.08, tint(RED, BLACK, .3)), (.2, tint(RED, BLACK, .5)), (.32, tint(RED, BLACK, .66))])
    limed = lambda q, y: rough(q, y, 23)*.95+.02+.5*bump(q, y, W-3, 7.3, 1.0, .9)+.42*bump(q, y, W-1.0, 6.9, 1.0, 1.3)-.12*max(0, 2.4-y)
    bloom += wear(back, limed, [(k, tint(RED, BLOOM, t)) for k, t in ((0, .16), (.07, .3), (.14, .46), (.24, .62), (.36, .8))])
    body(west, RED, back, -.9, 0, paint=bloom, soft=False, ends=False, back=FACE)
    joints(west, rect(W-3.98, W-.02, 2.35, 8.1), .005, [G(k) for k in ('95857a', 'a69688', 'b6a798', 'c6b9aa', 'd0c5b8')], tone_at=lambda q, y: .6+limed(q, y))
    west.box(tint(RED, BLACK, .12), W-4.1, W, -.6, 2.0, -.02, .1)
    for h, lo, out, tone_ in ((.1, 2.0, .16, OLDBRICK), (.1, 2.1, .25, OLDBRICK), (.1, 2.2, .3, G('41372f'))):
        west.box(tone_, W-4.15, W+out, lo, lo+h, -.02, out, near)
    for h, lo, out, tone_ in ((.12, 8.12, .1, OLDBRICK), (.12, 8.24, .22, OLDBRICK), (.1, 8.36, .32, G('41372f'))):
        west.box(tone_, W-4.1, W-.0, lo, lo+h, -.5, out, near)
    plate(west, G('7d6a59', 'stone'), box(W-4, -2.3, W-1.7, -.0), 8.3, 8.46)
    footing(west, W-4, W, .08, ('8b8272', '77705f', 'a39580', '6b5f52'), (.1, .24), (.1, .18), mix=.35)
    footing(west, u(end), u(portal)-2.1, 0, STONES, (.12, .3), (.06, .16))
    footing(west, u(portal)+2.1, W-4, 0, STONES, (.12, .28), (.06, .16))
    # Ochre side portal.
    c, OCHRE = u(portal), ('a38c68', '96805f', 'ad9773', '86735a', '9f8763')
    zone = rect(c-2.0, c+2.0, low, 6.35).difference(hole)
    body(west, G('9a8565', 'paver'), zone, -.02, .07, part=near, jamb=G('9f8764'))
    for s in (-1, 1):
        m = c+s*1.72
        west.box(G('8d7960'), m-.265, m+.265, low, 5.72, -.02, .2)
        y = .3
        while y < 5.7:
            h = rng.uniform(.34, .5)
            boss(west, G(rng.choice(OCHRE)), m-.27, m+.27, y, y+h-.02, 0, .26 if y > 1.9 else .36, .03, near)
            y += h
        west.box(G('7f6a48'), m-.38, m+.38, 1.92, 2.08, 0, .44, near)
        west.box(G('8f7a55'), m-.36, m+.36, 5.72, 5.9, 0, .4, near)
        west.box(G('5b4d3b'), m-.42, m+.42, 5.9, 6.05, 0, .46, near)
        west.box(G('978162'), m-.26, m+.26, 6.05, 6.3, 0, .36, near)
        spire(west, G('8e7a5c'), m, .2, .36, 6.3, 6.95)
    band(west, G('a48d6a'), c, 4.9, 1.3, 1.5, 0, .16, 1, 14)
    band(west, G('857253'), c, 4.9, 1.5, 1.64, 0, .24, 1, 14, core)
    west.box(G('5b4d3b'), c-1.3, c+1.3, 6.5, 6.62, -.02, .2, near)
    gate(west, GREEN, c, 2.56, .82, 9, 0, -.4, (1.7,), 3.0, top=3.9)
    for s in (c-1.27, c+1.2):
        west.box(GREEN, s, s+.07, .8, 4.9, -.43, -.36, near, True)
    chato_ramp(west, c)

    # East side, whole as far as the third bay, then a plain rubble wall.
    far = 19.3
    v = lambda s: E-s
    top = [(v(far), 7.2), (v(17), 7.6), (v(15), 7.9), (v(12.9), 7.5), (v(11.7), 7.8), (v(8.4), 7.9), (v(8.2), 9.5), (v(6.6), 9.6), (v(5.4), 9.0), (v(1.6), 9.4)]
    shape = nave_east = wallshape(v(far), v(1.6), low, top, .5, .13)
    arches = [head(v(c), v(a), .3, s, (c-a)/2, 14) for a, c, s in bays]
    bricked = [(pier_zone(v(8.6), v(5.3)), G('a0725e', 'block')), (pier_zone(v(2.5), v(1.3)), G('a0725e', 'block')), (pier_zone(v(13.1), v(11.6)), G('a0725e', 'block')), (toothed(v(18.45), -2, 20, v(17.9)), G('a0725e', 'block'))]
    body(ei, FACE, shape, -1.7, 0, arches[1:2], [arches[0], arches[2]], jamb=G('8d7763', 'stone'), paint=bricked, soft=False, edge=STONE_)
    hole = rect(dw[0], dw[1], .75, 4.35)
    TAN = G('9f8a6e', 'stone')
    shape = wallshape(1.6, 27.1, low-.3, [(1.6, 9.6), (2.4, 9.3), (3.6, 8.4), (5, 8.0), (9, 7.5), (12, 7.35), (18, 7.25), (23, 7.2), (27.1, 7.15)], .5, .07)
    marks = weather(TAN, shape, 6, 5, (BLACK, 'c9ab80'), (.8, 1.8), 7.1)
    body(east, TAN, shape, -.6, 0, [hole], back=FACE, jamb=G('a0725e', 'block'), paint=marks)
    stones(east, rect(2, 27, 4.4, 7.0), 0, ('b5713f', 'a78c66', '8a7a64', '6f6a57', 'c0a070'), .5, (.2, .34), (.25, .55), out=.03, keep=shape.buffer(-.15))
    stones(east, rect(1.8, 27, 1, 4.3).difference(hole.buffer(.9)), 0, ('b5713f', 'a78c66', '8a7a64', '6f6a57'), .22, out=.03)
    # Brick doorway to the museum patio, in line with the other portal.
    for s in (dw[0]-.8, dw[1]):
        east.box(G('a0725e', 'block'), s, s+.8, -.6, 4.4, -.02, .3)
    east.box(G('8c5a4a', 'block'), dw[0]-.85, dw[1]+.85, 4.35, 4.85, -.02, .3)
    voussoirs(east, lambda t: ((dw[0]-.1+(dw[1]-dw[0]+.2)*t, 4.37), ((t-.5)*.5, 1)), .42, [G('8f4c38'), G('b17458'), G('a55f47')], .315, 26)
    for y, e in ((4.85, .1), (4.97, .0), (5.09, -.15)):
        east.box(OLDBRICK if e else G('6d4a3c'), dw[0]-.85-e, dw[1]+.85+e, y, y+.12, -.02, .3+e*.8, near)
    gate(east, GREEN, portal, 1.88, .78, 9, 0, .1, (1.7,), 3.3, top=4.3)
    # Plain wall north of the third bay: thickness, arch stumps and a blocked niche.
    add = inner(b, east, .6)
    A = add.width
    v = lambda s: A-s
    rest = wallshape(v(27.1), v(far-.1), low, [(v(27.1), 7.15), (v(23), 7.2), (v(far-.1), 7.25)], .6, .07)
    niche = head(v(22.4)-.6, v(22.4)+.6, 1.85, 3.4, .6, 12)
    body(add, FACE, rest, -.02, .35, blind=[niche], paint=weather(FACE, rest, 2, 3, (BLACK, 'c9b39a'), (1, 2)), edge=STONE_)
    for s in (20.2, 24.6):
        add.box(G('99695a', 'block'), v(s)-.4, v(s)+.4, .3, 5.2, .3, .62)
        brickarch(add, v(s)-1.5, 5.0, 1.3, .3, .35, 1, .05, 30)
        add.box(G('9f7864', 'block'), v(s)-.75, v(s)+.75, .3, 1.35, .3, .95, near)
    with aside(340, 1):
        nave_niche(add, v(22.4), niche)
    # A second stump and toothed stones cover the seam with the half fallen wall further north.
    heap = [(v(27.75), -1.0), (v(26.5), -1.0), (v(26.5), 3.4), (v(26.75), 3.4), (v(26.75), 4.3), (v(27.0), 4.3), (v(27.0), 4.9), (v(27.3), 4.9), (v(27.3), 3.9), (v(27.55), 3.9), (v(27.55), 2.6), (v(27.75), 2.6)]
    body(add, G('9a6b57', 'block'), Polygon(heap), .0, .72, paint=wear(Polygon(heap), lambda u, y: rough(u, y, 66, 1.0), [(.02, G('8d7763', 'stone')), (.2, G('a99682', 'asphalt'))]), soft=False, part=near)
    for k in range(40):
        y, side = 2.4+k*.105, (-1, 1)[k % 2]
        rock(near, G(rng.choice(('8f7a64', '97836d', '7d7363', '9a6a55', 'a5917a')), 'asphalt'), add.at(v(27.1)+side*rng.uniform(.02, .2), y, rng.uniform(.3, .42)), rng.uniform(.14, .24), .14, rng.uniform(.08, .13), atan2(add.a[1], add.a[0]))
    # Brick pier stump where the thick side wall ends and the plain one begins.
    heap = [(v(20.25), -1.0), (v(19.05), -1.0), (v(19.05), 6.6), (v(19.45), 6.6), (v(19.45), 5.7), (v(19.7), 5.7), (v(19.7), 4.6), (v(19.95), 4.6), (v(19.95), 3.2), (v(20.25), 3.2)]
    body(add, G('9a6b57', 'block'), Polygon(heap), .3, 1.5, paint=wear(Polygon(heap), lambda u, y: rough(u, y, 64, 1.0), [(.02, G('8d7763', 'stone')), (.2, G('a99682', 'asphalt'))]), soft=False, part=near)
    for s, y in ((19.2, 6.65), (19.35, 6.6), (19.57, 5.75), (19.8, 4.65), (20.1, 3.25), (20.3, .5), (19.9, .5)):
        for d in (.5, .85, 1.2):
            rock(near, G(rng.choice(('8a6a58', '97836d', '7d7363', 'a5917a')), 'asphalt'), add.at(v(s), y+rng.uniform(-.03, .08), d+rng.uniform(-.1, .1)), .2, .17, .13, rng.uniform(0, 3))
    stones(add, rest.intersection(box(-9, 1.4, 99, 6.6)).difference(box(v(23.3), 0, v(21.5), 4.3)), .35, ('a78c66', '8a7a64', '6f6a57', 'a5674f', 'c0ae92'), .4, out=.03, keep=rest.buffer(-.15).difference(niche.buffer(.5)))

    # Broken upper walls that lean on the back of the front and step down northwards.
    for f, at, d0, d1 in ((wi, lambda s: s, -.9, .5), (ei, lambda s: E-s, -2.25, -.85)):
        high = [(1.65, 14.0), (2.2, 13.9), (2.3, 13.0), (3.0, 12.7), (3.1, 11.9), (3.9, 11.3), (4.0, 10.5), (4.9, 10.0), (5.5, 9.3), (5.9, 8.9)]
        pts = [(1.65, 8.4), (5.9, 8.4), *ragged(high, .4, .1)[::-1]]
        shape = Polygon([(at(s), y) for s, y in pts]).buffer(0)
        bed, crown = shape.buffer(-.1), lambda s: 99
        if f is ei:
            # On the chapel side it is much lower: sky shows through the east window from the plaza.
            steps = [(1.6, 12.9), (1.75, 12.4), (1.8, 11.1), (2.15, 10.8), (2.2, 10.1), (3.1, 9.8), (3.2, 9.3), (6, 8.9)]
            with aside(350):
                shape = shape.intersection(Polygon([(at(1.6), 8), (at(6), 8), *[(at(s), y) for s, y in ragged(steps, .4, .08)[::-1]]]).buffer(0))
            crown = lambda s: next(y+(k-y)*(s-a)/(e-a) for (a, y), (e, k) in zip(steps, steps[1:]) if s <= e)
        UP = G('927d69', 'stone')
        body(f, UP, shape, d0, d1, back=UP, paint=weather(UP, shape, 1, 1, (BLACK, 'c9b39a'), (.6, 1.4)))
        stones(f, bed, d1, ('a78c66', '8a7a64', '6f6a57', 'a5674f', 'b7a68c'), .5, out=.05, keep=shape.buffer(-.08))
        for s, y in ((2.1, 13.9), (3.5, 11.6), (4.6, 10.2)):
            sprout(f, at(s), min(y, crown(s)), d1-.5, r=.35, n=11, h=.4)

    # Relief shared by both sides.
    for f, at, sides in ((wi, lambda s: s, 0), (ei, lambda s: E-s, 1)):
        for k, (a, c, s) in enumerate(bays):
            r, m = (c-a)/2, at((a+c)/2)
            if k == 2 and not sides:
                continue
            brickarch(f, m, s, r, .42, 0, 1, .06, round(r*34))
            if k != 1:
                apse(f, G('8f7a66', 'stone'), m-r, m+r, .3, s, 0, 1.55, near, n=12, m=5, dome=G('86604e', 'block'))
                # Plaster survives in rags on the rubble lining.
                plan = [(m-r*cos(pi*i/12), -1.55*sin(pi*i/12)) for i in range(13)]
                size = sum(dist(p, q) for p, q in zip(plan, plan[1:]))
                rag = contours(rect(0, size, .5, s), lambda w, y: rough(w+k*7+sides*3, y, 60+k, 1.5)*1.1-.1+.1*max(0, y-2.5), (0,), .2)[0][1]
                wrap(f, plan, rag, G('a9967f', 'asphalt'), near, .03)
                wrap(f, plan, rag.buffer(-.16), G('9a8771', 'asphalt'), near, .035)
                f.box(OLDBRICK, m-r-.5, m-r, s-.12, s+.02, -.02, .14, near)
                f.box(OLDBRICK, m+r, m+r+.5, s-.12, s+.02, -.02, .14, near)
        # Little arched recesses at floor level on the pier flanks.
        for s in (6.1, 12.35):
            g = head(at(s)-.3, at(s)+.3, .6, 1.5, .3, 8)
            skin(f, G('5b4438'), g, .014, near)
            brickarch(f, at(s), 1.5, .3, .15, 0, 1, .03, 12, segments=8)
        # Stepped pier that carries the flat arch.
        m = at(7.8)
        f.box(G('9a6b57', 'block'), m-.62, m+.62, .2, 7.6, -.02, .12)
        f.box(G('a3725e', 'block'), m-.45, m+.45, .2, 7.6, .1, .25)
        for y, e in ((4.5, .05), (4.62, .12), (4.74, .06)):
            f.box(OLDBRICK, m-.62-e, m+.62+e, y, y+.12, -.02, .12+e, near)
        for s in (1.95, 12.35):
            if s:
                f.box(G('a3725e', 'block'), at(s)-.22, at(s)+.22, .2, 7.2, -.02, .12, near)
        stones(f, rect(at(13.4) if sides else 1.7, at(1.7) if sides else END-.7, 6.3, 7.7).difference(box(m-1, 0, m+1, 20)).difference(union_all([head(at((a+c)/2)-(c-a)/2-.5, at((a+c)/2)+(c-a)/2+.5, 0, s, (c-a)/2+.5) for a, c, s in bays])),
               0, ('a78c66', '8a7a64', '6f6a57', 'a5674f'), .5, out=.03, keep=(nave_east if sides else inside).buffer(-.15))
        for s, y in ((2.5, 8.8), (4, 8.6), (6.2, 9.4), (9.5, 8.0), (12, 8.0)):
            sprout(f, at(s), y, -.8, r=.45, n=12, h=.4)


def nave_niche(f, c, shape):
    """Old niche in the nave wall, bricked up a hand deep, with brick on the right and worn plaster over the crown."""
    near, d, back, r, y0, spring = f.near, .35, .22, .6, 1.85, 3.4
    INFILL, ROUGH = G('c39f8b', 'block'), G('b18a73', 'block')
    upper = contours(shape.envelope.buffer(.02), lambda u, y: (y-2.95)*.8+rough(u, y, 160, .7)*.7, (0, .55), .1)
    washed(f, shape, back, INFILL, [(upper[0][1], tint(ROUGH, '8f7a66', .45)), (upper[1][1], ROUGH)])
    joints(f, shape.buffer(-.03).intersection(box(-99, 0, 99, 2.95)), back+.005, [G('cdb8a5'), G('d8c8b6'), G('e0d3c4')], .85, run=(.3, .9))
    stones(f, shape.buffer(-.06).intersection(box(-99, 3.0, 99, 9)), back, ('a98a6c', 'b79a7c', '94674f', 'c2ab90'), .45, (.13, .2), (.18, .32), out=.015, calm=.15)
    rim(f, G('8d6a58', 'block'), list(orient(shape, 1).exterior.coords)[::-1], back, d, near)
    REDS = ('9a5b46', 'a76a52', '8a5140', 'b07a60')
    # Jamb of whole and half bricks on the right, a few on the left.
    y, k = y0, 0
    while y < spring-.03:
        w = (.24, .13)[k % 2]+rng.uniform(-.02, .03)
        f.box(G(rng.choice(REDS)), c+r, c+r+w, y+.006, y+.062, d-.03, d+.03+rng.uniform(-.008, .012), near, True)
        if y < 2.9 and rng.random() < .55:
            f.box(G(rng.choice(REDS)), c-r-rng.uniform(.1, .24), c-r, y+.006, y+.062, d-.03, d+.022, near, True)
        y, k = y+.075, k+1
    # Arch bricks from the right springing up to where the plaster begins.
    skin(f, MORTAR, Polygon([(c+q*cos(t), spring+q*sin(t)) for q, run in ((r, range(13)), (r+.24, range(12, -1, -1))) for t in (i*1.2/12 for i in run)]), d+.012, near)
    voussoirs(f, ringcurve(c, spring, r+.01, 1, pi-1.2, pi), .225, [G(k) for k in REDS], d+.03, 11)
    # Worn plaster over the crown and down the left shoulder, of uneven width.
    turn = [1.0+(pi+.0-1.0)*i/16 for i in range(17)]
    inner_ = [(c+(r-.005)*cos(t), spring+(r-.005)*sin(t)) for t in turn]+[(c-r+.005, 3.18), (c-r+.01, 3.02)]
    outer = [(c-r-.1, 2.95), (c-r-.24, 3.08), (c-r-.31, 3.3)]
    for i, t in enumerate(turn[::-1]):
        q = r+.16+.17*sin(min(1, (16-i)/5)*pi/2)*(.75+.5*noise(i*.9, 3, 1, 161))+rng.uniform(-.025, .025)
        if i == 16:
            q = r+.06
        outer.append((c+q*cos(t), spring+q*sin(t)))
    rag = Polygon(inner_+outer).buffer(0)
    PLASTER = G('a99e8f', 'asphalt')
    worn_ = wear(rag.envelope.buffer(.02), lambda u, y: rough(u, y, 162, .7), [(.02, tint(PLASTER, '7f776b', .35)), (.14, tint(PLASTER, '625b50', .5))], .1)
    body(f, PLASTER, rag, d-.02, d+.045, paint=worn_, soft=False, part=near)
    f.box(G('8f5f4c'), c-r-.05, c+r+.12, y0-.07, y0, d-.05, d+.025, near)


def chato_break(b, f, root, deep):
    """Torn end of the wall on Calle 3a: six slices, each with its own steps, and loose masonry between them."""
    near, low, n = b.near, -1.5, 6
    bodies = ('8d7763', '7f6c5b', '947c69', '86705f', '8a7460', '927d69')
    for i in range(n):
        d1, d0 = -deep*i/n, -deep*(i+1)/n
        pts, y = [], low
        while y < 7.45:
            h = rng.uniform(.2, .5)
            # It leans back towards the top and is thickest near the middle of the wall.
            reach = .72-.085*max(0, y)+.16*sin(pi*(i+.5)/n)+1.25*rough(i*.9, y*1.3, 80, 1.4)
            x = root-max(.08, min(1.25, reach))
            pts += [(x, y), (x+rng.uniform(-.03, .05), min(7.5, y+h))]
            if i % 2 == 0 or rng.random() < .45:
                z_ = f.at(x+rng.uniform(.0, .1), y+h*.5, (d0+d1)/2+rng.uniform(-.1, .1))
                rock(near, G(rng.choice(('a8937b', '8b7a68', '6f6558', '8f5f4c', 'b7a68c', '7c7767')), 'asphalt'), z_, rng.uniform(.13, .24), rng.uniform(.13, .22), h*rng.uniform(.3, .5), rng.uniform(0, 3))
            if rng.random() < .2:
                # Short runs of levelling brick stick out of the break.
                f.box(G('93604c'), x-.1, x+.25, y+h-.06, y+h-.01, d0+.03, d1-.03, near, True)
            y += h
        top = 7.5+rng.uniform(-.35, .2)
        shape = Polygon([(root+.06, low), *pts, (root+.06, max(pts[-1][1]+.02, top))]).buffer(0)
        body(f, G(bodies[i], 'stone'), shape, d0-.01, d1, back=G(bodies[i], 'stone'), part=near)
    f.box(G('86705f', 'stone'), root-.35, root+.1, low, 6.6, -deep+.1, -.1)
    for s in (.1, .3, .5):
        x, z, y = f.at(root-s, 7.3-s*.6, -.7-s)
        weeds(near, x, z, y, .25, 9, .35)


def chato_ramp(f, c):
    """Board ramp at the ochre portal. It meets the rising sidewalk on the north and stands on legs at the south."""
    near, out = f.near, 2.05
    a, e, high = c-2.35, c+1.75, .84
    level = lambda u: foot(f, a, 1.1)+.03+(high-foot(f, a, 1.1)-.03)*min(1, max(0, (u-a)/1.5))
    TONES = [('Concrete', k) for k in ('7d7263', '877c6d', '726858', '8f8474', '7a6e5e')]
    n = round((e-a)/.19)
    def board(color, u0, u1, d0, d1, drop0, drop1):
        lo = [f.at(u, level(u)+drop0, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
        hi = [f.at(u, level(u)+drop1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
        near.solid(color, lo, hi)
    for i in range(n):
        u0, u1 = a+(e-a)*i/n, a+(e-a)*(i+1)/n
        board(rng.choice(TONES), u0+.004, u1-.004, -.05, out+rng.uniform(-.015, .015), -.028, rng.uniform(-.002, .003))
    for d in (.3, 1.15, out-.07):
        board(TONES[2], a+.75, a+1.5, d-.025, d+.025, -.1, -.03)
        board(TONES[2], a+1.5, e-.03, d-.025, d+.025, -.13, -.03)
    # Low side boards on the street side and round the raised end.
    for u0, u1 in ((a+.45, a+1.5), (a+1.5, c+.35), (c+.36, e)):
        board(TONES[rng.randrange(5)], u0, u1, out, out+.03, -.06, .08)
    f.box(TONES[1], e, e+.03, high-.06, high+.08, .5, out+.03, near, True)
    for u in (a+1.95, c+.3, e-.06):
        for d in (.55, out-.05):
            f.box(TONES[2], u-.04, u+.04, foot(f, u, d)-.03, high-.03, d-.04, d+.04, near, True)


def chato_arch(b, f):
    """The famous flat arch, parallel to the front."""
    near, core = b.near, b.core
    a, e = f.at(2.3, 0, -7.35)[:2], f.at(f.width-2.3, 0, -7.35)[:2]
    g = facing(b, a, e)
    w, d = g.width, .9
    spring, crown, p = 3.9, 6.2, 2.5
    half = w/2-.25

    def soffit(t, grow=0.):
        """Nearly flat curve, t from 0 to 1, left to right."""
        q = pi*(1-t)
        x, y = cos(q), sin(q)
        return w/2+(half+grow)*(abs(x)**(2/p))*(1 if x > 0 else -1), spring+(crown-spring+grow)*(y**(2/p) if y > 1e-9 else 0)
    n = 28
    lower = [soffit(i/n) for i in range(n+1)]
    upper = [soffit(i/n, .74) for i in range(n+1)]
    band_ = Polygon(lower+upper[::-1]).buffer(0).intersection(box(0, 0, w, 9))
    RINGS, FILL = G('8b5140', 'block'), G('7f6f5e', 'stone')
    over = Polygon([(0, spring), *[q for q in upper if 0 < q[0] < w], (w, spring), (w, 7.45), (0, 7.45)]).buffer(0).difference(band_)
    body(g, RINGS, band_, -d, 0, back=RINGS, edge=G('a8704f', 'block'), skip=lambda p, q: min(p[1], q[1]) > 6.4 or p[0] in (0, round(w, 3)) and q[0] == p[0])
    body(g, FILL, over, -d, 0, back=FILL, ends=False, skip=lambda p, q: p[1] < 7.3 or q[1] < 7.3)
    plate(g, G('5a4a3f', 'block'), box(0, -d-.05, w, .05), 7.45, 7.56)
    # Bricks on edge, two rings deep, on both faces.
    pts = [soffit(i/400) for i in range(401)]
    run = [0]
    for q, r in zip(pts, pts[1:]):
        run.append(run[-1]+dist(q, r))

    def along(t, grow=0.):
        s = t*run[-1]
        i = min(len(run)-2, max(0, next((k for k, v in enumerate(run) if v > s), len(run)-1)-1))
        q, r = pts[i], pts[i+1]
        k = (s-run[i])/max(1e-9, run[i+1]-run[i])
        a = axis(q, r)
        m = (-a[1], a[0])
        return (q[0]+(r[0]-q[0])*k+m[0]*grow, q[1]+(r[1]-q[1])*k+m[1]*grow), m
    other = inner(b, g, d)
    tones = [G('8e4b3a'), G('6f453c'), G('a5674f'), G('7c5245'), G('b47d63')]
    mirror = lambda grow: (lambda t: ((w-along(t, grow)[0][0], along(t, grow)[0][1]), (-along(t, grow)[1][0], along(t, grow)[1][1])))
    for face, curve, flip in ((g, lambda grow: (lambda t: along(t, grow)), False), (other, mirror, True)):
        voussoirs(face, curve(.02), .33, tones, .02, 132, flip=flip)
        voussoirs(face, curve(.38), .31, tones, .02, 126, flip=flip)
        line = [soffit(i/n, .74) for i in range(n+1)]
        line = [q for q in line if .05 < q[0] < w-.05]
        if flip:
            line = [(w-u, y) for u, y in line][::-1]
        for q, r in zip(line, line[1:]):
            body(face, G('6b4236'), Polygon([q, r, (r[0], r[1]+.08), (q[0], q[1]+.08)]), -.02, .09, part=near)
        zone = over.buffer(-.08) if not flip else scale(over, -1, 1, origin=(w/2, 0)).buffer(-.08)
        stones(face, zone, 0, ('a3937c', '8a7a66', '7c5a4b', 'b7a68c', '5f5549'), .7, (.17, .26), (.2, .42), out=.04)
    for u in (1, 3.3, 5.6, 8.2, 10.6):
        sprout(g, u, 7.55, -.4, r=.3, n=8, h=.2)


def yardwall(b, f, u0, u1, height, thick=.6, ends=True):
    """Rebuilt rubble yard wall with a rounded top. It climbs with the sidewalk."""
    near, n = b.near, max(2, round((u1-u0)/1.1))
    top = [(u0+(u1-u0)*i/n, foot(f, u0+(u1-u0)*i/n)+height+rng.uniform(-.07, .07)) for i in range(n+1)]
    WALL = G('5b4c41', 'asphalt')
    low = min(foot(f, u0), foot(f, u1))-.9
    shape = Polygon([(u0, low), (u1, low), *top[::-1]]).buffer(0)
    body(f, WALL, shape, -thick, 0, back=WALL, ends=ends)
    HUES = ('7d6650', '6f7262', 'a39b8a', '745a4e', '85694f', '615950', '9c896c', '857d70', 'c6c1b3', '6a5f5a', 'd0cbbd', '5f4a45', 'b5ad9c')
    zone = Polygon([(u0, foot(f, u0)-.4), (u1, foot(f, u1)-.4), *[(u, y-.01) for u, y in top[::-1]]]).buffer(0)
    stones(f, zone, 0, HUES, 1, (.15, .4), (.17, .56), out=.05, calm=.12)
    g = inner(b, f, thick)
    stones(g, scale(zone, -1, 1, origin=(f.width/2, 0)), 0, HUES, 1, (.17, .4), (.18, .55), out=.04, calm=.12)
    for _ in range(round((u1-u0)*1.5)):
        # Short levelling courses, one brick after the other.
        u = rng.uniform(u0, max(u0+.1, u1-1.1))
        y = foot(f, u)+rng.uniform(.3, height-.3)
        for i in range(rng.randint(2, 5)):
            if u+.25 < u1:
                f.box(G(rng.choice(('96604d', 'a86f58', '834f3f'))), u, u+.22, y, y+.05, -.02, rng.uniform(.045, .065), near, True)
            u += .24
    u = u0
    while u < u1-.1:
        w = min(u1-u, rng.uniform(.35, .65))
        y = foot(f, u+w/2)+height-.06
        mid = [f.at(u+w*i, y+rng.uniform(.08, .16), -thick*j) for i, j in ((.2, .25), (.8, .25), (.8, .75), (.2, .75))]
        rim_ = [f.at(u+w*i, y-.03, -thick*j) for i, j in ((.02, -.04), (.98, -.04), (.98, 1.04), (.02, 1.04))]
        near.solid(G(rng.choice(HUES)), rim_[::-1], mid[::-1], False)
        u += w


def chato_north(b):
    near, core = b.near, b.core
    west, step, kerb, north = b.edges[1:5]
    yardwall(b, west, 0, west.width-END+.05, 2.1)
    yardwall(b, step, 0, step.width, 2.1)
    yardwall(b, kerb, 0, kerb.width, 2.1)
    # Raised planting bed along the kerb wall, higher than the street beside it.
    bed = [kerb.at(u, 0, -d)[:2] for u, d in ((.3, .5), (kerb.width+.1, .5), (kerb.width+.1, 3.0), (.3, 3.0))]
    rich = lambda x, z: scene.ground(x, z)+.68
    scene.sheet(core, G('6d553c', 'soil'), Polygon(bed).buffer(0).intersection(b.shape), rich)
    scene.riser(near, G('8a5f4e', 'block'), LineString(bed[2:]), lambda x, z: scene.ground(x, z)-.1, lambda x, z: rich(x, z)+.07)
    for i in range(34):
        x, z, _ = kerb.at(rng.uniform(.8, kerb.width-.5), 0, -rng.uniform(.9, 2.8))
        weeds(near, x, z, rich(x, z), .35, 8, .35)
    for s in (1.5, 3.4, 5.2, 7.3, 9.4, 11.6):
        x, z, _ = kerb.at(s, 0, -2.3)
        areca(near, x, z, rich(x, z), rng.uniform(2.4, 3.1), 9, False, .8)
    # Old sanctuary end: tall rubble with a row of slits and notches in its head.
    f = inner(b, north, 1.0)
    w = f.width
    HIGH = G('857468', 'stone')
    a, e = 6.5, w-.05
    top = [(a, 9.9), (8, 10.1), (11, 9.9), (14, 10.15), (16, 10.0), (e, 9.8)]
    shape = wallshape(a, e, .8, top, .6, .1)
    notches = [rect(u, u+.2, 9.25, 12) for u in (7.9, 10.6, 13.3, 16.0)]
    slits = [rect(u-.125, u+.125, 4.0, 4.9) for u in (7.8, 9.9, 12.1, 14.3, 16.5)]
    body(f, HIGH, shape, -1.0, 0, [*notches, *slits], back=HIGH, jamb=G('5d5249', 'stone'), paint=weather(HIGH, shape, 5, 4, (BLACK, 'bba892'), (1, 3), 9.9))
    stones(f, rect(a+.6, e-.1, 2, 9.6).difference(union_all([g.buffer(.1) for g in [*slits, *notches]])), 0, ('8f8073', 'a5927c', '6d665b', '8f5a48', 'b3a28c'), .42, (.18, .3), (.22, .46), out=.03)
    y = 1.6
    while y < 9.5:
        k = rng.uniform(.5, .8)
        boss(f, G(rng.choice(('a5977f', '8d7f6c', 'b3a48b'))), a-.02, a+k, y, y+.42, -.05, .05, .03)
        y += .44
    for u in (7, 9.4, 12, 15, 17.5):
        sprout(f, u, 10, -.5, r=.4, n=12, h=.4)
    # Low stub where the neighbour's white gable closes the yard.
    yard = facing(b, f.at(.1, 0, -.5)[:2], f.at(a, 0, -.5)[:2])
    body(yard, HIGH, rect(0, yard.width, .8, 2.9), -.4, 0, back=HIGH)
    # Roofless annexe to the north-east, drawn from the character of the ruin.
    for i, (lo, hi) in ((5, (4.3, 5.0)), (6, (3.9, 4.9)), (7, (4.1, 4.7))):
        g = b.edges[i]
        y = lambda u: foot(g, u, -.3)
        hole = []
        if i == 7:
            hole = [head(1.9, 3.1, y(2.5)-.2, y(2.5)+1.9, .6, 8)]
        n = max(3, round(g.width/1.6))
        shape = wallshape(0, g.width, min(y(0), y(g.width))-.9, [(g.width*k/n, y(g.width*k/n)+rng.uniform(lo, hi)) for k in range(n+1)], .5, .12)
        ANX = G(('95836e', '8c7b69', '998770')[i-5], 'stone')
        body(g, ANX, shape, -.6, 0, hole, back=ANX, jamb=G('8d6a58', 'block'), paint=weather(ANX, shape, 2, 2, (BLACK, 'c9b596'), (.8, 1.8)), ends=i != 6)
        stones(g, shape.buffer(-.25).difference(union_all([q.buffer(.3) for q in hole])), 0, STONES, .24, out=.03)
        if hole:
            # An old doorway, closed long ago with coursed masonry a hand behind both faces.
            k, sill, top = inner(b, g, .6), y(2.5)-.2, y(2.5)+1.9
            m = k.width-2.5
            fill = hole[0].buffer(.03)
            body(g, G('a08470', 'block'), fill, -.47, -.13, back=G('a08470', 'block'), part=core)
            brickarch(k, m, top, .6, .24, 0, 1, .04, 20)
            for s in (m-.84, m+.6):
                k.box(BRICK, s, s+.24, sill, top, -.02, .04, near)
            with aside(345):
                face = scale(hole[0], -1, 1, origin=(k.width/2, 0))
                ashlar(k, face.buffer(-.02), -.122, ('8f7d68', 'a08a6e', '7d7363', '93684f', 'aa957a'), (.17, .27), (.24, .46), .03, ('8d7a66', .3))
                upper = face.intersection(box(-9, top+.1, 99, 99)).buffer(-.02)
                joints(k, upper, -.118, [G('b3a08c'), G('c2b19e')], .7)
    # The nave wall goes on north, half fallen near the sanctuary.
    h = facing(b, (-1460.9, 2022.5), (-1461.28, 2007.9))
    w = h.width
    shape = wallshape(0, w, -.5, [(0, 7.0), (3, 6.7), (5.2, 6.2), (6, 4.6), (7.4, 3.9), (9, 3.6), (12, 3.9), (w, 3.7)], .5, .16)
    REST = G('907260', 'stone')
    body(h, REST, shape, -.8, 0, back=REST, paint=weather(REST, shape, 3, 3, (BLACK, 'c9b596'), (.8, 1.8)))
    k = inner(b, h, .8)
    stones(k, rect(9.5, w-.2, 1.5, 6), 0, STONES, .35, out=.03, keep=scale(shape, -1, 1, origin=(w/2, 0)).buffer(-.15))
    stones(h, rect(.2, 5, 1.5, 6), 0, STONES, .25, out=.03, keep=shape.buffer(-.15))


# =================================================================================
# 3. Former chapel of Santo Domingo, museum of religious art
# =================================================================================
CHAPEL = 7.0


def chapel():
    b = start('w301268554', 'Museo de Arte Religioso Colonial', CHAPEL, LIME)
    gable, south = b.edges[0], b.edges[10]
    L, w = 20.84, gable.width
    north = facing(b, (-1442.72, 2051.66), (-1463.53, 2049.58))
    chapel_gable(b, gable)
    chapel_south(b, south)
    chapel_back(b, north, gable)
    chapel_roof(b, gable, south, north)
    chapel_patio(b, north)
    return b


def leafdoor(f, a, e, y0, spring, color, depth=.28, near=None):
    """Closed two-leaf door with sunk panels up into its round head."""
    near, c, r = f.near, (a+e)/2, (e-a)/2
    shape = head(a, e, y0, spring, r, 12)
    sunk(f, color, shape, 0, depth, WHITE, near)
    deep, pale = (color[0], shade(color[1], .62)), (color[0], shade(color[1], 1.2))
    d = -depth
    f.box(deep, c-.018, c+.018, y0, spring+r-.03, d, d+.012, near)
    for s in (-1, 1):
        lo, hi = sorted((c+s*.06, c+s*(r-.1)))
        h = (spring-.05-y0-.1)/3
        for k in range(3):
            y = y0+.1+k*h
            f.box(deep, lo, hi, y, y+h-.1, d, d+.008, near)
            f.box(pale, lo+.07, hi-.07, y+.07, y+h-.17, d+.008, d+.035, near)
        # Shaped panel in the head.
        quarter = head(a+.1, e-.1, spring+.02, spring+.02, r-.1, 12).intersection(box(lo, 0, hi, 99))
        skin(f, deep, quarter, d+.01, near)
        skin(f, pale, quarter.buffer(-.07), d+.03, near)
    f.box(('Metal', '2a2d2c'), c+.06, c+.1, y0+1.1, y0+1.3, d+.03, d+.08, near)


def chapel_gable(b, f):
    near, w, low = b.near, f.width, -1.3
    t = .65
    peak = 4.6
    shape = Polygon([(0, low), (w, low), (w, 8.15), (peak, 11.4), (0, 8.72)])
    doors = ((.6, 2.2, t+2.6), (3.6, 5.8, t+2.65), (7.0, 8.7, t+2.65))
    holes = [head(a, e, t, s, (e-a)/2, 12) for a, e, s in doors]
    window = rect(4.0, 5.2, 5.75, 8.2)
    eye = disc(4.6, 9.6, .5, .45, 16)
    verge = [(2.4, 10.06), (peak, 11.38), (w, 8.16)]
    under = lambda k: Polygon([*verge, *[(u, y-k) for u, y in verge[::-1]]])
    grime = [(rect(0, w, low, .75), tint(LIME, '9da19a', .35)), (under(.14), tint(LIME, '9aa19f', .16)), (under(.34), tint(LIME, '9aa19f', .08))]
    body(f, LIME, shape, -.5, 0, blind=[*holes, window, eye], paint=grime, soft=False, ends=False, skip=lambda p, q: True)
    marks = drips(verge, 34)+drips([(3.95, 5.66), (5.25, 5.66)], 6, (.04, .09), (.2, .7))+drips([(3.0, 4.5), (6.4, 4.5)], 4, (.04, .08), (.2, .5))
    marks += drips([(8.98, 2.9), (w, 2.9)], 4, (.04, .09), (.3, 1.3))+drips([(0, 8.3), (2.3, 8.3)], 5)+drips([(4.2, 9.2), (5, 9.2)], 3, (.04, .08), (.3, .8))
    block_ = union_all([g.buffer(.3) for g in (*holes, window, eye)])
    for m in marks:
        # A streak ends where it meets a frame.
        path_ = LineString([(m[0], m[1]-.02), (m[0], m[1]-m[3])]).difference(block_)
        first = max((g for g in get_parts(path_) if g.length > .12), key=lambda g: g.bounds[3], default=None)
        if first is not None:
            rain(f, LIME, [(m[0], first.bounds[3], m[2], first.length, m[4])])
    for a, e, s in doors:
        leafdoor(f, a, e, t, s, DOOR)
        c, r = (a+e)/2, (e-a)/2
        band(f, WHITE, c, s, r, r+.24, 0, .07, 1, 14, b.core if r > 1 else near)
        for p in (a-.24, e):
            f.box(WHITE, p, p+.24, t, s, -.01, .05, near)
            f.box(SHADEWHITE, p-.04, p+.28, s-.1, s+.03, -.01, .12, near)
    # Mannerist frame of the middle door.
    c = 4.7
    for u in (3.12, 6.28):
        f.box(WHITE, u-.225, u+.225, t, t+3.95, -.01, .14)
        f.box(WHITE, u-.29, u+.29, t, t+.32, -.01, .2, near)
        f.box(SHADEWHITE, u-.26, u+.26, t+.32, t+.4, -.01, .18, near)
        for y in (t+2.55, t+2.95, t+3.75):
            f.box(WHITE, u-.3, u+.3, y, y+.1, -.01, .22, near)
            f.box(SHADEWHITE, u-.26, u+.26, y-.07, y, -.01, .18, near)
        f.box(WHITE, u-.3, u+.3, t+4.1, t+4.5, -.01, .24, near)
        f.box(WHITE, u-.22, u+.22, t+4.5, t+4.78, -.01, .2, near)
        f.box(SHADEWHITE, u-.26, u+.26, t+4.5, t+4.57, -.01, .23, near)
        f.box(WHITE, u-.16, u+.16, t+4.78, t+4.92, -.01, .2, near)
        f.box(SHADEWHITE, u-.19, u+.19, t+4.78, t+4.83, -.01, .22, near)
        x, z, h = f.at(u, t+4.92, .1)
        for lo, hi, r, q in ((0, .05, .07, .07), (.05, .1, .08, .115), (.1, .18, .115, .115), (.18, .24, .115, .05)):
            near.post(WHITE, (x, z), (x, z), h+lo, h+hi, r, q, 12)
    f.box(WHITE, 2.8, 6.6, t+3.95, t+4.12, -.01, .26)
    f.box(SHADEWHITE, 2.86, 6.54, t+3.87, t+3.95, -.01, .2, near)
    skin(f, LIME, Polygon([(3.1, t+4.1), (6.3, t+4.1), (c, t+4.85)]), .06, near)
    for p, q in (((3.0, t+4.12), (c, t+4.95)), ((c, t+4.95), (6.4, t+4.12))):
        body(f, WHITE, Polygon([p, q, (q[0], q[1]+.16), (p[0], p[1]+.16)]), -.01, .26)
        body(f, SHADEWHITE, Polygon([(p[0], p[1]-.07), (q[0], q[1]-.07), q, p]), -.01, .17, part=near)
    # Impost fragment towards the corner.
    f.box(WHITE, 8.98, w+.12, t+2.35, t+2.47, -.01, .16, near)
    f.box(SHADEWHITE, 8.98, w+.08, t+2.25, t+2.35, -.01, .1, near)
    # Shuttered window and louvred oval.
    sunk(f, LEAFDOOR, window, 0, .22, WHITE)
    for a, e in ((4.03, 4.585), (4.615, 5.17)):
        f.slats(LEAFDOOR, a+.07, e-.07, 5.85, 6.9, -.21, .1)
        f.slats(LEAFDOOR, a+.07, e-.07, 7.02, 8.1, -.21, .1)
        for p, q in ((a, a+.07), (e-.07, e)):
            f.box(LEAFDOOR, p, q, 5.77, 8.18, -.22, -.16, near)
    f.box(WHITE, 3.9, 5.3, 8.2, 8.28, -.01, .05, near)
    f.box(WHITE, 3.9, 5.3, 5.66, 5.75, -.01, .07, near)
    sunk(f, ('Concrete', '2b3a33'), eye, 0, .3, SHADEWHITE)
    for k in range(7):
        y = 9.22+k*.11
        half = .5*max(.05, 1-((y+.05-9.6)/.45)**2)**.5
        f.box(('Concrete', '40584c'), 4.6-half, 4.6+half, y, y+.06, -.29, -.24, near)
    # Blank plates.
    f.box(('Metal', '30363a'), 2.52, 2.88, t+1.35, t+1.75, 0, .03, near)
    # The yellow notice hangs on the pilaster itself.
    f.box(('Concrete', 'e3d9a4'), 6.1, 6.46, t+1.3, t+1.98, .13, .165, near)
    f.box(('Metal', '4a5563'), 9.07, 9.62, 3.27, 3.73, 0, .03, near)
    f.quad(('Metal', 'cfd4d2'), 9.085, 9.605, 3.285, 3.715, .036, near)
    # Plain mortar verge over both slopes.
    for p, q in (((2.35, 10.09), (peak, 11.4)), ((peak, 11.4), (w+.1, 8.09))):
        body(f, SHADEWHITE, Polygon([p, q, (q[0], q[1]+.14), (p[0], p[1]+.14)]), -.45, .07)
    # Belfry flush with the gable.
    side = 2.4
    plan = box(0, -side, side, 0)
    FR = {0: f, 1: facing(b, f.at(side, 0, 0)[:2], f.at(side, 0, -side)[:2]),
          2: facing(b, f.at(side, 0, -side)[:2], f.at(0, 0, -side)[:2]), 3: facing(b, f.at(0, 0, -side)[:2], f.at(0, 0, 0)[:2])}
    for k, g in FR.items():
        hole = head(side/2-.375, side/2+.375, 9.9, 11.1, .375, 10)
        wall = rect(0, side, 8.3, 12.15)
        body(g, LIME, wall, -.32, .004 if k in (0, 2) else 0, [hole], back=SHADEWHITE, jamb=WHITE, ends=False)
        rain(g, LIME, [m for m in drips([(.05, 11.94), (2.35, 11.94)], 7, (.04, .1), (.3, 1.2)) if abs(m[0]-1.2) > .55], .012)
        g.box(WHITE, side/2-.5, side/2+.5, 9.8, 9.9, -.05, .07, near)
        band(g, WHITE, side/2, 11.1, .375, .5, 0, .04, 1, 10)
    plate(f, SHADEWHITE, box(.3, -side+.3, side-.3, -.3), 9.4, 9.55)
    for lo, h, out in ((11.95, .1, .08), (12.05, .12, .17)):
        plate(f, WHITE, plan.buffer(out, join_style='mitre'), lo, lo+h)
    rows = [(12.17, 1.3), (12.24, 1.02), (12.38, .78), (12.6, .55), (12.88, .36), (13.2, .215), (13.52, .11), (13.9, .02)]
    for (y0, r0), (y1, r1) in zip(rows, rows[1:]):
        lo = [f.at(1.2+i*r0, y0, -1.2+j*r0) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [f.at(1.2+i*r1, y1, -1.2+j*r1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b.core.solid(WHITE, lo, hi, False)
    # Red terrace with its white retaining wall, steps and rail.
    for a, e in ((0, w),):
        plate(f, ('Concrete', 'd9dad5'), box(a, 0, e, 2.05), low, t-.02)
        plate(f, TILE, box(a+.02, 0, e-.05, 1.98), t-.02, t+.0)
    rain(f, ('Concrete', 'd9dad5'), drips([(5.2, t-.04), (w, t-.04)], 14, (.04, .1), (.15, .8)), 2.056)
    skin(f, ('Concrete', 'ccceca'), rect(5.1, w, t-.1, t-.02), 2.054, near)
    for k in range(3):
        y = t-.16*(k+1)
        f.box(G(('8f8d84', '9a988e', '858379')[k]), 1.5-.08*k, 5.0+.08*k, low, y, 2.05, 2.05+.34*(k+1))
    RAIL = ('Metal', '1c3a30')
    path = [(0.1, 1.95), (1.35, 1.95)], [(5.15, 1.95), (w-.1, 1.95), (w-.1, .1)]
    for line in path:
        for y in (.5, 1.0):
            near.tube(RAIL, [f.at(u, t+y, d) for u, d in line], .025, 6)
        for (u0, d0), (u1, d1) in zip(line, line[1:]):
            n = max(1, round(dist((u0, d0), (u1, d1))/1.25))
            for i in range(n+1):
                x, z, h = f.at(u0+(u1-u0)*i/n, t, d0+(d1-d0)*i/n)
                near.post(RAIL, (x, z), (x, z), h, h+1.0, .022, .022, 6)


def chapel_south(b, f):
    near, w, low = b.near, f.width, -1.9
    # Sidewalk falls to the east, so the openings follow one level line.
    y0 = -.55
    high = [head(u-.5, u+.5, y0+2.45, y0+4.15, .5, 10) for u in (6.0, 10.6, 14.9, 19.1)]
    ovals = [disc(u, y0+7.1, .475, .4, 14) for u in (3.7, 8.3, 12.6, 17.0)]
    shape = rect(0, w, low, 8.15)
    SUNNY = ('Concrete', 'e2e6e6')
    marks = [(rect(0, w, low, y0+.85), tint(SUNNY, '8b9089', .45)), (rect(0, w, y0+.85, y0+1.35), tint(SUNNY, 'a9aeab', .3))]
    marks += wear(rect(0, w, y0+1.3, 8.0), lambda u, y: rough(u, y, 140, 2.6), [(.05, tint(SUNNY, 'c3cacb', .04)), (.2, tint(SUNNY, 'c3cacb', .08))], .45)
    body(f, SUNNY, shape, -.5, 0, blind=[*high, *ovals], paint=marks, soft=False, skip=lambda p, q: True)
    sills = [[(u-.5, y0+2.45), (u+.5, y0+2.45)] for u in (6.0, 10.6, 14.9, 19.1)]+[[(u-.3, y0+6.75), (u+.3, y0+6.75)] for u in (3.7, 8.3, 12.6, 17.0)]
    rain(f, SUNNY, [m for line in sills for m in drips(line, 3, (.04, .1), (.2, .9), (.08, .2))]+[m for m in drips([(0, 7.95), (w, 7.95)], 20, length=(.2, 1.3), t=(.08, .18)) if all(abs(m[0]-u) > .6 for u in (3.7, 8.3, 12.6, 17.0))])
    LOUVRE, DEEP = ('Concrete', '2f4138'), ('Concrete', '1b2421')
    for u in (6.0, 10.6, 14.9, 19.1):
        sunk(f, DEEP, head(u-.5, u+.5, y0+2.45, y0+4.15, .5, 10), 0, .3, WHITE, near)
        for k in range(21):
            y = y0+2.5+k*.1
            half = .47 if y < y0+4.1 else .47*max(.02, 1-((y+.04-y0-4.15)/.5)**2)**.5
            near.face(LOUVRE, *[f.at(*p) for p in ((u+half, y, -.25), (u-half, y, -.25), (u-half, y+.075, -.285), (u+half, y+.075, -.285))])
        f.box(GREEN, u-.025, u+.025, y0+2.46, y0+4.62, -.3, -.22, near)
        for s in (u-.5, u+.45):
            f.box(LOUVRE, s, s+.05, y0+2.45, y0+4.15, -.3, -.22, near)
    for u, g in zip((3.7, 8.3, 12.6, 17.0), ovals):
        sunk(f, DEEP, g, 0, .28, WHITE, near)
        for k in range(6):
            y = y0+6.75+k*.115
            half = .46*max(.03, 1-((y+.03-y0-7.1)/.4)**2)**.5
            f.box(LOUVRE, u-half, u+half, y, y+.06, -.27, -.23, near)
    # Two blocked arches left as bare brick horseshoes.
    for u in (12.2, 17.1):
        band(f, G('a07a66', 'block'), u, y0+5.35, .65, .95, 0, .012, 1, 14, near, legs=.65)
        voussoirs(f, ringcurve(u, y0+5.35, .67), .26, [G('8d6450'), G('a3765f'), G('7d5746'), G('b9937c')], .022, 26)
        for s in (u-.94, u+.66):
            for k in range(8):
                f.box(G(rng.choice(('8d6450', 'a3765f', '7d5746'))), s, s+.28, y0+4.71+k*.08, y0+4.77+k*.08, -.01, .02, near)
    # Rough cement ledge that follows the sidewalk.
    n, LEDGE = 14, ('Concrete', '83817a')
    for i in range(n):
        a, e = w*i/n, w*(i+1)/n
        y = min(foot(f, a, .2), foot(f, e, .2))
        lo = [f.at(a, low, -.05), f.at(e, low, -.05), f.at(e, low, .27), f.at(a, low, .27)]
        hi = [f.at(a, foot(f, a, .2)+.56, -.05), f.at(e, foot(f, e, .2)+.56, -.05), f.at(e, foot(f, e, .2)+.47, .2), f.at(a, foot(f, a, .2)+.47, .2)]
        b.core.solid(LEDGE, lo, hi, False)
    chapel_ledge(f, LEDGE)
    for k in range(7):
        u, y = rng.uniform(1, w-1), rng.uniform(1.5, 5)
        f.box(('Concrete', '9a6a4c'), u, u+.05, y, y+.07, -.01, .006, near)
    f.box(('Metal', '4b4d4c'), 9.6, 9.66, 5.1, 5.4, 0, .18, near)


def chapel_ledge(f, color):
    """One continuous worn skin over the ledge, with soft moss and grime that ignore the bays."""
    n = ceil(f.width/.52)
    size = f.width/n
    def place(u, t):
        """t runs up the face to 1 and over the rounded top to 1.6 at the wall."""
        i = min(n-1, max(0, int(u/size+1e-6)))
        k = u/size-i
        level = lambda j: (foot(f, j*size, .2), .015*(noise(j*.9, 1, 1, 171)-.5)*2, .03*(noise(j*.7, 2, 1, 172)-.5)*2)
        (a, p, q), (b_, v, w) = level(i), level(i+1)
        base, bulge, lift = a+(b_-a)*k, p+(v-p)*k, q+(w-q)*k
        rows = (0, -.25, .292), (.8, .44+lift, .262+bulge), (1, .515+lift, .205+bulge), (1.6, .6+lift*.5, -.01)
        for (s, h, d), (s1, h1, d1) in zip(rows, rows[1:]):
            if t <= s1+1e-6:
                g = (t-s)/(s1-s)
                return f.at(u, base+h+(h1-h)*g, d+(d1-d)*g)
    zone = rect(0, f.width, 0, 1.6)
    # Moss sits along the edge and thins out downwards. Neighbouring tones stay close, so no patch stands out.
    moss = lambda u, t: rough(u*.9, t*1.1, 173, .8)-.1+.3*max(0, 1-abs(t-1.0)/.45)
    marks = wear(zone, moss, [(.0, tint(color, '66694f', .17)), (.12, tint(color, '5f6450', .32)), (.25, tint(color, '4d5340', .5))], .2)
    left = zone
    for region, tone_ in [*marks, (zone, color)]:
        piece, left = left.intersection(region), left.difference(region)
        for i in range(n):
            for lo, hi in ((0, .8), (.8, 1), (1, 1.6)):
                for g in polygons(set_precision(piece.intersection(box(i*size, lo, (i+1)*size, hi)), 1e-3)):
                    for t in get_parts(constrained_delaunay_triangles(g)):
                        p, q, r = t.exterior.coords[:3]
                        cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                        if abs(cross) > 2e-5:
                            f.near.face(tone_, *[place(*v) for v in ((p, r, q) if cross > 0 else (p, q, r))])


def chapel_back(b, f, gable):
    """North wall over the gallery and the east end against the neighbour."""
    near, w, low = b.near, f.width, -1.0
    eyes = [(w-3.6), (w-8.6), (w-13.6), (w-18.4)]
    ovals = [disc(u, 6.9, .45, .42, 14) for u in eyes]
    door = rect(w-10.3, w-8.9, .3, 2.95)
    marks = [(rect(0, w, 8.35, 8.72), tint(LIME, '9da5a5', .12)), (rect(0, w, 5.0, 5.35), tint(LIME, '9da5a5', .12)), (rect(0, w, low, 1.0), tint(LIME, '9da5a5', .2))]
    rain(f, LIME, [m for m in drips([(.2, 8.35), (w-.2, 8.35)], 30, length=(.4, 2.4)) if all(abs(m[0]-u) > .6 for u in eyes)]+[m for u in eyes for m in drips([(u-.25, 6.46), (u+.25, 6.46)], 2, (.04, .09), (.2, .7))])
    body(f, LIME, rect(0, w, low, 8.72), -.5, 0, blind=[*ovals, door], paint=marks, soft=False, skip=lambda p, q: True)
    for u, g in zip(eyes, ovals):
        sunk(f, ('Concrete', '1f2b26'), g, 0, .28, WHITE, near)
        for k in range(6):
            y = 6.54+k*.12
            half = .44*max(.03, 1-((y+.03-6.9)/.42)**2)**.5
            f.box(('Concrete', '35493f'), u-half, u+half, y, y+.06, -.27, -.23, near)
    sunk(f, DOOR, door, 0, .25, WHITE, near)
    f.door(w-10.3, w-8.9, .35, 2.95, 0, .24, DOOR, 2, 'plank')
    east = facing(b, f.at(0, 0)[:2] and (-1443.73, 2061.55), f.at(0, 0)[:2])
    e = east.width
    body(east, SHADEWHITE, Polygon([(0, low-.9), (e, low-.9), (e, 8.72), (e-4.6, 11.4), (0, 8.15)]), -.4, 0, skip=lambda p, q: True)


def chapel_roof(b, gable, south, north):
    """Gable roof with an off-centre ridge running east to west."""
    near, core = b.near, b.core
    e = facing(b, (-1443.73, 2061.55), (-1442.72, 2051.66))
    W, E = gable.width, e.width
    ridge = gable.at(4.6, 11.45, -.3), e.at(E-4.6, 11.45, 0)
    OLD = G('aa5c41', 'teja')
    for f, over, y, t0, t1 in ((south, .85, 8.2, .25, .0), (north, .6, 8.77, .0, .25)):
        w = f.width
        slope = (11.45-y)/((W-4.6) if f is south else 4.6)
        # Ridge end over each end of this eave.
        left, right = (ridge[0], ridge[1]) if f is south else (ridge[1], ridge[0])
        y1 = y-over*slope*.75
        lo = (f.at(t0, y1, over), f.at(w-t1, y1, over))
        run = hypot(over+(W-4.6 if f is south else 4.6), 11.45-y1)
        uv = [(w-t1, 0), (t0, 0), (t0, run), (w-t1, run)]
        core.face(OLD, lo[1], lo[0], left, right, uv=uv)
        under = ('Concrete', '4a403b')
        core.face(under, f.at(t0, y1-.1, over), f.at(w-t1, y1-.1, over), f.at(w-t1, y-.12, -.05), f.at(t0, y-.12, -.05))
        core.face(('Concrete', '3c332e'), f.at(w-t1, y1-.1, over), f.at(t0, y1-.1, over), f.at(t0, y1, over), f.at(w-t1, y1, over))
        # Raised covers over the joints, and dark spots of age.
        n = int((w-t0-t1)/.42)
        for i in range(n):
            s = (i+.5)/n
            a = [f.at(t0+(w-t0-t1)*s, y1, over)[k] for k in range(3)]
            z = [left[k]+(right[k]-left[k])*s for k in range(3)]
            q = (f.a[0]*.085, f.a[1]*.085)
            tone_ = G(rng.choice(('b5623f', 'c06a46', 'a5563c', '96503b', 'bd7350')))
            c0, c1 = (a[0], a[1], a[2]+.085), (z[0], z[1], z[2]+.085)
            near.face(tone_, (a[0]-q[0], a[1]-q[1], a[2]+.01), c0, c1, (z[0]-q[0], z[1]-q[1], z[2]+.01))
            near.face(tone_, c0, (a[0]+q[0], a[1]+q[1], a[2]+.01), (z[0]+q[0], z[1]+q[1], z[2]+.01), c1)
            near.face(tone_, (a[0]+q[0], a[1]+q[1], a[2]+.01), c0, (a[0]-q[0], a[1]-q[1], a[2]+.01))
            near.face(G('5a3225'), (a[0]-q[0], a[1]-q[1], a[2]-.03), c0, (a[0]+q[0], a[1]+q[1], a[2]-.03))
        # Rafters of the eave.
        m = round(w/.75)
        for i in range(m):
            u = t0+.1+(w-t0-t1-.25)*i/m
            pts = [(u, 0, y-.13), (u+.09, 0, y-.13), (u+.09, over-.04, y1-.11), (u, over-.04, y1-.11)]
            hi = [f.at(a, v, d) for a, d, v in pts]
            low_ = [(x, z, h-.1) for x, z, h in hi]
            near.solid(('Concrete', '55483f'), low_, hi, True)
    a, z = ridge
    near.tube(G('b0603f'), [(a[0], a[1], a[2]+.03), ((a[0]+z[0])/2, (a[1]+z[1])/2, a[2]+.01), (z[0], z[1], z[2]+.03)], .13, 6)


def patio_level(x, z):
    return scene.ground(x, z)+.38


def gallery_level(x, z):
    return scene.ground(x, z)+.64


def barrel(part, p, q, side, r, tones, course=.95):
    """One row of round cover tiles from the eave p up to q, lapped, with an open end at the eave."""
    n = max(1, round(dist(p, q)/course))
    at = lambda t: [p[k]+(q[k]-p[k])*t for k in range(3)]
    arc_ = [(-1, 0.), (-.6, .8), (.6, .8), (1, 0.)]
    for i in range(n):
        a, e = at(i/n), at((i+1)/n)
        tone_ = G(rng.choice(tones))
        ring = lambda c, k, up: [(c[0]+side[0]*r*s*k, c[1]+side[1]*r*s*k, c[2]+r*h*k+up) for s, h in arc_]
        # The lower end rides on the tile below it.
        lo, hi = ring(a, 1.08, .024 if i else .01), ring(e, .9, .004)
        for (u, v), (w, x) in zip(zip(lo, lo[1:]), zip(hi, hi[1:])):
            part.face(tone_, v, u, w, x)
        if i == 0:
            part.face(G('4f2a1e'), lo[0], lo[1], lo[2], lo[3])


def chapel_patio(b, north):
    """Open tile gallery round the cobbled patio, and the small north-east room."""
    near, core = b.near, b.core
    wing, arm = b.edges[6], b.edges[7]
    church = [(-1463.53, 2049.58), (-1460.88, 2022.53)]
    wall, eave = 4.75, 3.3
    FLASH = ('Concrete', 'a68a7d')
    w6, w7 = wing.width, arm.width
    # Floors. The west floor stops at the brick steps of the church door.
    west_floor = Polygon([(-1463.53, 2049.58), (-1457.91, 2044.16), (-1456.22, 2027.42), (-1461.35, 2027.3)])
    south_floor = Polygon([(-1463.53, 2049.58), (-1442.72, 2051.66), (-1442.06, 2045.75), (-1457.91, 2044.16)])
    scene.sheet(core, TILE, west_floor, gallery_level)
    scene.sheet(core, TILE, south_floor, gallery_level)
    rim_ = LineString([(-1456.22, 2027.42), (-1457.91, 2044.16), (-1442.06, 2045.75)])
    scene.riser(core, G('8f6a55', 'block'), rim_, lambda x, z: patio_level(x, z)-.5, gallery_level)
    # Roof planes: each one falls from its wall to the eave beside the patio.
    def point(p, h):
        return (*p, CHAPEL+h)

    def tiles(a, e, c, d, rows, cut=None):
        """Eave from a to e, wall line from d to c, as seen from the patio."""
        size = dist(a, e)
        run = hypot(dist(a, d), wall-eave)
        axis_ = axis(a, e)
        along = lambda p: (p[0]-a[0])*axis_[0]+(p[1]-a[1])*axis_[1]
        away = lambda p: hypot(-(p[0]-a[0])*axis_[1]+(p[1]-a[1])*axis_[0], p[2]-CHAPEL-eave)
        core.face(G('c0643f', 'teja'), *[v for v in (e, a, d, c)], uv=[(along(v), away(v)) for v in (e, a, d, c)])
        core.face(('Concrete', '3f2c22'), *[(x, z, h-.09) for x, z, h in (a, e, c, d)])
        core.face(('Concrete', '4a2a1e'), (e[0], e[1], e[2]-.14), (a[0], a[1], a[2]-.14), a, e)
        n = int(size/.252)
        for i in range(n):
            s = (i+.5)/n
            p = tuple(a[k]+(e[k]-a[k])*s for k in range(3))
            q = tuple(d[k]+(c[k]-d[k])*s for k in range(3))
            tones = ('c86c46', 'c0643f', 'be6344', 'b05a3d', 'cf7850', '9c5038', '6a4032') if rng.random() < .93 else ('5f3c30', '7a4936', '8a4a35')
            barrel(near, (p[0], p[1], p[2]+.012), (q[0], q[1], q[2]+.012), axis_, .07, tones)

    def wallpoint(t):
        """Foot of the church wall, t metres from the plaza."""
        k = t/dist(*church)
        return tuple(church[0][i]+(church[1][i]-church[0][i])*k for i in (0, 1))
    over = .45
    # Seen from the patio the eave of the west wing runs from south to north.
    edge = lambda u: wing.at(u, 0, over)[:2]
    corner = (wing.at(0, 0, over)[0]-.04, arm.at(w7, 0, over)[1]-.0)
    corner = (-1457.91+.45, 2044.16-.45)
    gap = (8.15, 12.05)
    # u on edge 6 starts at the south end.
    south_u = lambda t: t-5.55
    tiles(point(corner, eave), point(edge(south_u(gap[0])), eave), point(wallpoint(gap[0]), wall), point(church[0], wall), 0)
    tiles(point(edge(south_u(gap[1])), eave), point(edge(w6), eave), point(wallpoint(22.35), wall), point(wallpoint(gap[1]), wall), 0)
    tiles(point(arm.at(0, 0, over)[:2], eave), point(corner, eave), point(church[0], wall), point((-1442.72, 2051.66), wall), 0)
    # Flashing along both walls.
    east = b.edges
    chato_ = facing(b, church[0], church[1])
    for a, e in ((.1, gap[0]), (gap[1], 22.3)):
        chato_.box(FLASH, a, e, wall-.05, wall+.16, -.0, .2, near)
    north.box(FLASH, 0, north.width-.1, wall-.05, wall+.16, -.0, .2, near)
    # Posts with cushion brackets on white pads, and dark rafters.
    def post(x, z, a):
        y = gallery_level(x, z)
        near.bar(('Concrete', 'dcdad2'), (x, z), a, .3, .3, y-.02, y+.2)
        core.bar(TIMBER, (x, z), a, .16, .16, y+.2, CHAPEL+eave-.02)
        near.bar(TIMBER, (x, z), a, .62, .14, CHAPEL+eave-.16, CHAPEL+eave-.04)
        near.bar(TIMBER, (x, z), a, .36, .15, CHAPEL+eave-.26, CHAPEL+eave-.16)
    for u in (.15, 2.05, 6.3, 9.3, 12.5, w6-.15):
        post(*wing.at(u, 0, -.1)[:2], wing.a)
    for i in range(1, 6):
        post(*arm.at(w7-i*(w7-.3)/5-.1, 0, -.1)[:2], arm.a)
    for f, spans in ((wing, ((-.4, 2.25), (6.1, w6))), (arm, ((0, w7),))):
        for a, e in spans:
            f.box(TIMBER, a, e, eave-.03, eave+.13, -.18, -.02, near, True)
    for i in range(24):
        t = .8+i*.9
        if gap[0]-.1 < t < gap[1]+.1 or t > 22.3 or t < 5:
            continue
        p, q = wallpoint(t), edge(min(w6, max(0, south_u(t))))
        near.tube(('Concrete', '4a2a1e'), [point(p, wall-.17), point(q, eave-.15)], .05, 4)
    for i in range(15):
        u = .4+i*w7/15
        x, z = arm.at(u, 0, over)[:2]
        q = north.at(u*1.02, 0, 0)[:2]
        near.tube(('Concrete', '4a2a1e'), [point(q, wall-.17), (x, z, CHAPEL+eave-.15)], .05, 4)
    # White end wall against the neighbour.
    party = facing(b, (-1442.72, 2051.5), (-1442.06, 2045.75))
    body(party, SHADEWHITE, Polygon([(0, -1), (party.width, -1), (party.width, 3.35), (0, 4.9)]), -.0, .25)
    # Three terracotta steps from the church door across the gallery.
    s, hi = 10.1, CHATO+.75
    x, z = wallpoint(s)
    lo = gallery_level(*chato_.at(s, 0, 1.5)[:2])
    for k in range(4):
        top = hi-(hi-lo)*k/4
        chato_.box(TILE, s-1.5-.15*k, s+1.5+.15*k, lo-CHAPEL-.6, top-CHAPEL, .3 if k else 0, .75+.38*k, core if k == 0 else near)
    # Small white room at the north-east end.
    A, B, C = b.edges[3], b.edges[4], b.edges[5]
    north_ = b.edges[2]
    h = 4.6
    f = facing(b, (-1461.35, 2027.9), (-1452.62, 2027.77))
    x = f.width
    drop = [f.at(0, h-.95, .5), f.at(x+.22, h-.95, .5)]
    high = [(-1460.88, 2022.4, CHAPEL+h+.75), (-1451.88, 2022.95, CHAPEL+h+.75)]

    def underside(g, u, d=0):
        """Height of the roof soffit over a point of a wall, so no wall passes through the tiles."""
        px, pz, _h = g.at(u, 0, d)
        ax, rise_ = axis(drop[0], drop[1]), high[0][2]-drop[0][2]
        far_ = lambda q: -(q[0]-drop[0][0])*ax[1]+(q[1]-drop[0][1])*ax[0]
        return min(h+.75, h-.95+rise_*max(0, far_((px, pz))/far_(high[0])))-.11

    for g in (north_, A, B):
        n = 6
        line = [(g.width*i/n, min(underside(g, g.width*i/n), underside(g, g.width*i/n, -.3))) for i in range(n+1)]
        shape = Polygon([(0, -1), (g.width, -1), *line[::-1]])
        foot_ = tint(LIME, '9da19a', .3)
        body(g, LIME, shape, -.3, 0, back=LIME, paint=[(rect(0, g.width, -1, 1.6), foot_)], soft=False, skip=lambda p, q: p[0] == q[0], part=core)
        rain(g, LIME, [m for m in drips(line, 6, (.04, .1), (.3, 1.2), (.08, .2))], .008)
    window = rect(1.4, 2.5, 2.3, 3.5)
    body(C, LIME, rect(0, C.width, -1, h-.9), -.3, 0, blind=[window], skip=lambda p, q: True)
    sunk(C, LEAFDOOR, window, 0, .15, WHITE, near)
    C.slats(LEAFDOOR, 1.45, 2.45, 2.35, 3.45, -.14, .1)
    inner_ = facing(b, (-1461.4, 2027.45), (-1456.22, 2027.42))
    gy = gallery_level(-1458.5, 2027.4)-CHAPEL
    body(inner_, LIME, rect(0, inner_.width, -1, h-.95), -.3, 0, skip=lambda p, q: True)
    inner_.door(2.1, 3.05, gy, gy+2.1, .06, .02, LEAFDOOR, 1, 'plank')
    run = dist(drop[0], high[0])
    core.face(G('b25e40', 'teja'), drop[1], drop[0], high[0], high[1], uv=[(x, 0), (0, 0), (0, run), (x, run)])
    core.face(('Concrete', '3f2c22'), *[(p[0], p[1], p[2]-.1) for p in (drop[0], drop[1], high[1], high[0])])
    for p, q in zip(drop+high[::-1], drop[1:]+high[::-1]+drop[:1]):
        # Dark board round the edge of the roof.
        core.face(('Concrete', '4a2a1e'), (p[0], p[1], p[2]-.1), (q[0], q[1], q[2]-.1), q, p)
    m = int(dist(drop[0], drop[1])/.252)
    way = axis(drop[0], drop[1])
    for i in range(m):
        s = (i+.5)/m
        p, q = (tuple(k[0][j]+(k[1][j]-k[0][j])*s for j in range(3)) for k in (drop, high))
        barrel(near, (p[0], p[1], p[2]+.012), (q[0], q[1], q[2]+.012), way, .07, ('c86c46', 'b05a3d', '9c5038', 'c0643f', '8a4a35', '6a4032'))
    # Patio: dark pebbles with circles drawn in pale shells.
    court = Polygon([(-1457.91, 2044.16), (-1456.22, 2027.42), (-1452.62, 2027.77), (-1442.9, 2028.7), (-1442.06, 2045.75)])
    others = union_all([s_ for r, s_ in scene.footprints.items() if r != b.ref]).buffer(.02)
    court = max(polygons(court.difference(others)), key=lambda g: g.area)
    before = len(core.faces)
    scene.sheet(core, G('696b65', 'stone'), court, patio_level)
    # Dark river pebbles of about three centimetres: the rubble finish at a tenth of its size.
    core.faces[before:] = [(c, q, [(10.5*u, 10.5*v) for u, v in uv]) for c, q, uv in core.faces[before:]]
    cx, cz = court.centroid.x, court.centroid.y
    # Circles of pale shells, set one by one and broken in many places.
    safe = prep(court.buffer(-.3))
    for dx, dz, r in ((0, 0, 2.5), (0, 0, 2.38), (-3.8, -4.4, 1.6), (-3.8, -4.4, 1.5), (3.9, -4.2, 1.6), (-3.9, 4.2, 1.6), (-3.9, 4.2, 1.48), (3.8, 4.4, 1.6), (0, 0, 1.2), (-.2, -5.4, 1.1), (.2, 5.4, 1.1), (3.8, 4.4, .8), (-3.8, -4.4, .7)):
        n, seed = round(tau*r/.06), rng.uniform(0, 99)
        for i in range(n):
            g = tau*i/n
            if noise(cos(g)*2.2+seed, sin(g)*2.2+seed, .9, 7) < .42 or rng.random() < .22:
                continue
            x, z = cx+dx+(r+rng.uniform(-.03, .03))*cos(g), cz+dz+(r+rng.uniform(-.03, .03))*sin(g)
            if safe.contains(Point(x, z)):
                t, a_, e_ = g+pi/2+rng.uniform(-.6, .6), rng.uniform(.018, .034), rng.uniform(.009, .016)
                near.face(G(rng.choice(('c9c6b8', 'b3b0a3', 'd6d3c6'))), *[(x+a_*i_*cos(t)-e_*j_*sin(t), z+a_*i_*sin(t)+e_*j_*cos(t), patio_level(x, z)+.022) for i_, j_ in ((-1, 0), (0, -1), (1, 0), (0, 1))])
    for _ in range(26):
        p = court.exterior.interpolate(rng.uniform(0, court.length))
        q = (p.x+(cx-p.x)*.03, p.y+(cz-p.y)*.03)
        weeds(near, *q, patio_level(*q), .3, 7, .2)
    # Pots and an iron bench in the gallery.
    for u, d, h_ in ((1, -.55, 1.1), (6.9, -.5, .9), (8.1, -.5, 1.0), (10.5, -.6, 1.5), (11.9, -.5, .9), (14.5, -.6, 1.1)):
        x, z, _ = wing.at(u, 0, d)
        areca(near, x, z, gallery_level(x, z), h_, 8)
    for u in (2.5, 7.4, 12.2):
        x, z, _ = arm.at(u, 0, -.6)
        areca(near, x, z, gallery_level(x, z), 1.0, 8)
    x, z = north.at(north.width-2.2, 0, .5)[:2]
    y = gallery_level(x, z)
    for i in range(4):
        near.bar(('Metal', '2b2f2e'), shift((x, z), north.a, 0, .12*i-.1), north.a, 1.5, .08, y+.42, y+.45)
    for i in (-.68, .68):
        near.bar(('Metal', '2b2f2e'), shift((x, z), north.a, i, .1), north.a, .05, .45, y, y+.44)
    near.bar(('Metal', '2b2f2e'), shift((x, z), north.a, 0, -.14), north.a, 1.5, .03, y+.6, y+.95)



def even():
    """Give boxes and posts the same brick and block size as the cut walls."""
    for part in scene.parts:
        for i, (color, points, uv) in enumerate(part.faces):
            if uv is None and color[0] == 'Ground' and len(color) > 2 and color[2] in (*UNITS, 'asphalt'):
                near0 = [(x-scene.east, z-scene.south, h) for x, z, h in points]
                part.faces[i] = color, points, [laid(color, *v) for v in planar(near0)]


compania()
chato()
chapel()
even()
scene.build('Ruins of La Compañía de Jesús, Arco Chato and the former chapel of Santo Domingo, composed from open photos', 190000, 9000, 18)
