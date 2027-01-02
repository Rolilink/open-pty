# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared pieces for the San Miguelito street scenes.

Built on street_kit, street_section and street_fronts. Coordinates are east,
south and up in metres. Every dimension here is an estimate read from open
street photos: sheet roofs, grilles, water tanks, block walls, public stairs,
retaining walls, open drains and round viaduct piers.
"""
from math import ceil, dist, hypot

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry.polygon import orient

from street_fronts import Building, Front, shade  # noqa: F401
from street_kit import ROAD, WALK, Frame, Scene, axis, lines, polygons, shift, smooth  # noqa: F401

ASPHALT = ('Ground', '55575a', 'asphalt')
CONCRETE = ('Ground', 'a29e94', 'slab')
WALKWAY = ('Ground', 'aaa59a', 'broom')
LAWN = ('Ground', '6f8a3e', 'grass')
DRY = ('Ground', '8a8a52', 'grass')
SOIL = ('Ground', '8a6f52', 'soil')
PAINT_W, PAINT_Y = ('Ground', 'e4e1d6', 'plain'), ('Ground', 'd6a62e', 'plain')


class HillScene(Scene):
    """Scene with edited grades. plan['terraces'] lists raised strips that the
    30 m surface model smooths away. They are estimates and leave the terrain
    itself unchanged. Neighbouring scenes read the same list."""
    def __init__(self, file, seed):
        super().__init__(file, seed)
        self.terraces = []
        for t in self.plan.get('terraces', []):
            self.terraces.append((LineString(t['edge']), t))
        self.clip = Polygon(self.plan['clip']) if self.plan.get('clip') else None
        # Floors owned by neighbouring scenes of the same area.
        self.beside = union_all([Polygon(r) for r in self.plan.get('beside', {}).values()])
        self.banks = union_all([e.buffer(t['bank']+1) for e, t in self.terraces]) if self.terraces else None

    def lift(self, x, z):
        """Edited rise over the terrain. edge runs so that the raised side is on its right.
        Optional: lead, metres before the start over which the rise fades in; climb,
        [from, to, extra, until]: across the strip the hillside keeps rising by extra
        metres, fading out over the 20 m before `until` along the edge."""
        total = 0
        for edge, t in self.terraces:
            p = Point(x, z)
            s = edge.project(p)
            lead = t.get('lead', 0)
            if (s <= 0 and not lead) or s >= edge.length:
                continue
            q, r = edge.interpolate(max(0, s-1)), edge.interpolate(min(edge.length, s+1))
            a = axis((q.x, q.y), (r.x, r.y))
            c = edge.interpolate(s)
            across = (x-c.x)*-a[1]+(z-c.y)*a[0]
            if across <= -t['bank'] or across >= t['depth']+t['back']:
                continue
            h = interp(t['profile'], s)
            if s <= 0:
                before = -((x-c.x)*a[0]+(z-c.y)*a[1])
                h *= max(0, 1-before/lead)
            if t.get('climb'):
                c0, c1, extra, until = t['climb']
                h += extra*smooth((across-c0)/(c1-c0))*smooth((until-s)/20)*min(1, h/2)
            total = max(total, h*smooth((across+t['bank'])/t['bank'])*(1-smooth((across-t['depth'])/t['back'])))
        return total

    def terrain(self, x, z):
        return Scene.ground(self, x, z)

    def ground(self, x, z):
        return Scene.ground(self, x, z)+(self.lift(x, z) if self.terraces else 0)

    def lanes(self, name):
        """Shared carriageway of the area (plan['section']), as a polygon along its axis."""
        sec = self.plan['section']
        line = self.line(sec['axis']).intersection(self.frame.buffer(60))
        a, b = sec[name]
        sides = [max(lines(line.offset_curve(d, join_style='mitre')), key=lambda g: g.length) for d in (a, b)]
        return Polygon([*sides[0].coords, *reversed(sides[1].coords)]).buffer(0)

    def run(self, ref):
        """The stretch of a street that this scene owns."""
        return LineString(self.plan['runs'][ref])

    def line(self, ref):
        return LineString(self.data[ref]['points'])

    def outline(self, ref):
        return Polygon(self.data[ref]['points']).buffer(0)

    def spot(self, ref):
        return tuple(self.data[ref]['points'][0])

    def sheet(self, part, color, shape, height, along=None, fine=None, offset=0, size=5):
        if self.banks is not None and size == 5:
            fine = self.banks if fine is None else union_all([fine, self.banks])
        super().sheet(part, color, shape, height, along, fine, offset, size)

    def underlay(self, layers, size=10, drop=-.25):
        """Coarse copy of the floors for the far mesh. layers: [(colour, shape, height)]."""
        part = self.part('Base lejana', 'Base lejana del suelo')
        for color, shape, height in layers:
            if not shape.is_empty:
                self.sheet(part, ('Concrete', color[1]), shape.simplify(.4).buffer(-.02), height, offset=drop, size=size)
        return part

    def build(self, scope, limit=90000, far_limit=7000, distant=0):
        """Save the scene, then check that the far mesh keeps the outline seen from above."""
        cells = {'far': set(), 'all': set()}
        pts = [q for part in self.parts for _, face, _ in part.faces for q in face]
        x0, z0 = min(q[0] for q in pts), min(q[1] for q in pts)
        sx, sz = 24/(max(q[0] for q in pts)-x0), 24/(max(q[1] for q in pts)-z0)
        for part in self.parts:
            far = not part.name.startswith(('Near ', 'Mid '))
            for _, face, _ in part.faces:
                for i in range(1, len(face)-1):
                    (ax, az, _), (bx, bz, _), (cx, cz, _) = face[0], face[i], face[i+1]
                    d = (bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
                    if abs(d) < 1e-6:
                        continue
                    for x in range(max(0, ceil((min(ax, bx, cx)-x0)*sx-.5)), min(23, int((max(ax, bx, cx)-x0)*sx-.5))+1):
                        for z in range(max(0, ceil((min(az, bz, cz)-z0)*sz-.5)), min(23, int((max(az, bz, cz)-z0)*sz-.5))+1):
                            px, pz = x0+(x+.5)/sx, z0+(z+.5)/sz
                            u = ((bz-cz)*(px-cx)+(cx-bx)*(pz-cz))/d
                            v = ((cz-az)*(px-cx)+(ax-cx)*(pz-cz))/d
                            if u >= 0 and v >= 0 and u+v <= 1:
                                cells['all'].add((x, z))
                                if far and d > 0:
                                    cells['far'].add((x, z))
        share = len(cells['far'])/max(1, len(cells['all']))
        print(f'far cover {share:.2f}')
        assert share > .72, 'Floors and roofs belong in parts without a Near or Mid prefix, wound upward, or in underlay()'
        assert sum(1 for p in self.parts if p.faces) > 5 and len({p.collection for p in self.parts if p.faces}) > 1
        return super().build(scope, limit, far_limit, distant)

    def skirt(self, part, shape, height, color=('Ground', '857f73', 'plain'), keep=None):
        """Close the outer edge of a raised floor down into the terrain."""
        edge = shape.boundary if keep is None else shape.boundary.intersection(keep)
        self.riser(part, color, edge, lambda x, z: self.terrain(x, z)-.2, height)


def interp(table, s):
    if s <= table[0][0]:
        return table[0][1]
    for (a, u), (b, v) in zip(table, table[1:]):
        if s <= b:
            return u+(v-u)*(s-a)/(b-a)
    return table[-1][1]


def cap(part, color, shape, h, down=False):
    """Flat polygon at height h, or h(x, z)."""
    f = h if callable(h) else (lambda x, z: h)
    for poly in polygons(shape):
        for tri in get_parts(constrained_delaunay_triangles(poly)):
            p, q, r = tri.exterior.coords[:3]
            cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(cross) < 4e-4:
                continue
            if (cross < 0) != down:
                q, r = r, q
            part.face(color, *[(x, z, f(x, z)) for x, z in (p, q, r)])


def prism(part, color, shape, lo, hi, top=None, bottom=False):
    """Extrude a polygon. lo and hi are heights or functions of (x, z)."""
    f = lo if callable(lo) else (lambda x, z: lo)
    g = hi if callable(hi) else (lambda x, z: hi)
    for poly in polygons(shape):
        poly = orient(poly, 1)
        for ring in (poly.exterior, *poly.interiors):
            pts = list(ring.coords)
            for p, q in zip(pts, pts[1:]):
                if dist(p, q) > .01:
                    part.face(color, (*p, f(*p)), (*q, f(*q)), (*q, g(*q)), (*p, g(*p)))
        cap(part, top or color, poly, g)
        if bottom:
            cap(part, color, poly, f, True)


def beam(part, color, p, q, w, h=None):
    """Square member between two 3D points."""
    h = h or w
    d = [b-a for a, b in zip(p, q)]
    n = hypot(*d)
    if n < .01:
        return
    d = [v/n for v in d]
    side = (-d[1], d[0], 0) if hypot(d[0], d[1]) > .05 else (1, 0, 0)
    m = hypot(*side)
    side = [v/m for v in side]
    up = (side[1]*d[2]-side[2]*d[1], side[2]*d[0]-side[0]*d[2], side[0]*d[1]-side[1]*d[0])

    def ring(c):
        return [tuple(c[k]+side[k]*i*w/2+up[k]*j*h/2 for k in range(3)) for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    a, b = ring(p), ring(q)
    for i in range(4):
        part.face(color, a[i-1], a[i], b[i], b[i-1])


def samples(line, step):
    n = max(1, ceil(line.length/step))
    return [line.interpolate(line.length*i/n).coords[0] for i in range(n+1)]


# Walls, fences, stairs and drains -------------------------------------------
def wall(part, pts, ground, height, color=('Concrete', 'b5b0a5'), thick=.18, step=3, top=None, sink=.3):
    """Wall that follows the ground. height is metres or a function of the share 0..1."""
    line = LineString(pts)
    run = samples(line, step)
    for i, (p, q) in enumerate(zip(run, run[1:])):
        if dist(p, q) < .02:
            continue
        a = axis(p, q)
        hp = height(i/(len(run)-1)) if callable(height) else height
        hq = height((i+1)/(len(run)-1)) if callable(height) else height
        gp, gq = ground(*p), ground(*q)
        c = [shift(p, a, -.02, -thick/2), shift(q, a, .02, -thick/2), shift(q, a, .02, thick/2), shift(p, a, -.02, thick/2)]
        lo = [(*c[0], gp-sink), (*c[1], gq-sink), (*c[2], gq-sink), (*c[3], gp-sink)]
        hi = [(*c[0], gp+hp), (*c[1], gq+hq), (*c[2], gq+hq), (*c[3], gp+hp)]
        part.face(top or color, *hi)
        for k in range(4):
            part.face(color, lo[k-1], lo[k], hi[k], hi[k-1])


def rail(part, pts, ground, height=1.0, color=('Metal', '8d9294'), every=2.0, bars=(.5, 1.0), r=.05):
    """Pipe railing along a line. ground gives the level of its feet."""
    run = samples(LineString(pts), every)
    feet = [(*p, ground(*p)) for p in run]
    for x, z, y in feet:
        beam(part, color, (x, z, y-.05), (x, z, y+height), r)
    for p, q in zip(feet, feet[1:]):
        for b in bars:
            beam(part, color, (p[0], p[1], p[2]+height*b), (q[0], q[1], q[2]+height*b), r*.8)


def grille_fence(part, pts, ground, height=1.8, color=('Metal', '3a3d3f'), pitch=.16, base=0, plinth=None):
    """Barred fence or gate. base lifts the bars over a low wall."""
    if base and plinth:
        wall(part, pts, ground, base, plinth)
    line = LineString(pts)
    n = max(1, round(line.length/pitch))
    for i in range(n+1):
        s = line.length*i/n
        p = line.interpolate(s).coords[0]
        q = line.interpolate(min(line.length, s+.03) if i < n else s-.03).coords[0]
        y = ground(*p)
        part.face(color, (*p, y+base), (*q, y+base), (*q, y+height), (*p, y+height))
    run = samples(line, 2.5)
    for p, q in zip(run, run[1:]):
        for h in (base+.08, height):
            beam(part, color, (*p, ground(*p)+h), (*q, ground(*q)+h), .05)
    for p in run:
        y = ground(*p)
        beam(part, color, (*p, y+base-.05), (*p, y+height+.03), .07)


def mesh_fence(part, pts, ground, height=2.0, color=('Metal', '8a8f8c'), every=3.0):
    """Chain-link fence drawn as posts, a top rail and a few wires."""
    rail(part, pts, ground, height, color, every, (.1, .35, .6, .8, 1.0), .04)


def stairs(part, p, q, y0, y1, width=1.5, color=('Concrete', 'a8a498'), rise=.17, solid=True, ground=None, rails=None, near=None):
    """Straight flight from p at y0 to q at y1. solid fills down to the ground."""
    n = max(1, round(abs(y1-y0)/rise))
    a, L = axis(p, q), dist(p, q)
    for i in range(n):
        u0, u1 = L*i/n, L*(i+1)/n
        top = y0+(y1-y0)*(i+1 if y1 > y0 else i)/n
        c = [shift(p, a, u, v) for u, v in ((u0, -width/2), (u1, -width/2), (u1, width/2), (u0, width/2))]
        low = [((ground(*k) if ground else min(y0, y1))-.25) if solid else top-.22 for k in c]
        low = [min(v, top-.05) for v in low]
        part.solid(color, [(*k, v) for k, v in zip(c, low)], [(*k, top) for k in c], foot=not solid)
    if rails:
        for s in (-1, 1):
            e0, e1 = shift(p, a, 0, s*(width/2-.05)), shift(p, a, L, s*(width/2-.05))
            target = near or part
            beam(target, rails, (*e0, y0+.95), (*e1, y1+.95), .05)
            k = max(1, round(L/1.8))
            for i in range(k+1):
                e = shift(p, a, L*i/k, s*(width/2-.05))
                y = y0+(y1-y0)*i/k
                beam(target, rails, (*e, y), (*e, y+.95), .045)


def ditch(scene, part, pts, height, width=.6, depth=.3, color=('Ground', '8f8b80', 'plain')):
    """Open concrete drain along a line. Returns its outline so floors can skip it."""
    line = LineString(pts)
    outer = line.buffer(width/2, cap_style='flat', join_style='mitre')
    inner = line.buffer(width/2-.1, cap_style='flat', join_style='mitre')
    low = lambda x, z: height(x, z)-depth
    scene.sheet(part, color, outer.difference(inner), height)
    scene.sheet(part, ('Ground', '5d5a50', 'soil'), inner, low)
    scene.riser(part, color, inner.boundary, low, height)
    return outer


def paint(scene, part, line, offset, color=PAINT_W, width=.12, dash=3, gap=5, start=0, stop=None, keep=None, height=None):
    """Lane paint that follows bends. gap=0 is continuous. keep clips it to the asphalt."""
    from shapely.ops import substring
    side = line.offset_curve(offset) if offset else line
    for piece in lines(side):
        s, end = start, piece.length if stop is None else min(stop, piece.length)
        shapes = []
        while s < end-.2:
            e = min(end, s+(dash if gap else end))
            shapes.append(substring(piece, s, e).buffer(width/2, cap_style='flat'))
            s = e+gap if gap else end
        shape = union_all(shapes) if shapes else Polygon()
        if keep is not None:
            shape = shape.intersection(keep)
        scene.sheet(part, color, shape, height or scene.road_y, offset=.015)


# Viaduct -------------------------------------------------------------------
def rail_at(scene, x, z):
    """Nearest point of each track: [(distance, (x, z, y), direction)]."""
    out = []
    for t in scene.plan.get('rails', {}).get('tracks', []):
        pts = t['points']
        line = LineString([p[:2] for p in pts])
        s = line.project(Point(x, z))
        acc = 0
        for p, q in zip(pts, pts[1:]):
            L = dist(p[:2], q[:2])
            if acc+L >= s and L > 0:
                f = (s-acc)/L
                c = tuple(p[k]+(q[k]-p[k])*f for k in range(3))
                out.append((dist(c[:2], (x, z)), c, axis(p[:2], q[:2])))
                break
            acc += L
    return sorted(out)


def pier(part, x, z, foot, top, across, half=4.2, r=.95, color=('Concrete', 'b9b6ad')):
    """Round viaduct pier with a tapered hammerhead. top is the underside of the girders."""
    part.post(color, (x, z), (x, z), foot-.5, top-1.5, r, r, 14, foot=False)
    neck = top-2.3

    def ring(h, l, w):
        return [(*shift((x, z), across, i*l, j*w), h) for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    a, b, c = ring(neck, r*1.1, .8), ring(top-.7, half, .9), ring(top, half, .9)
    part.solid(color, a, b)
    for i in range(4):
        part.face(color, b[i-1], b[i], c[i], c[i-1])
    part.face(color, *c)


# Houses --------------------------------------------------------------------
def frame_of(shape):
    """Centre, long axis, length and width of the smallest rectangle around a shape."""
    ring = list(orient(shape.minimum_rotated_rectangle, 1).exterior.coords)[:4]
    if dist(ring[0], ring[1]) < dist(ring[1], ring[2]):
        ring = ring[1:]+ring[:1]
    c = shape.minimum_rotated_rectangle.centroid
    return (c.x, c.y), axis(ring[0], ring[1]), dist(ring[0], ring[1]), dist(ring[1], ring[2])


def roof(part, shape, y, color=('Ground', '9a9c98', 'zinc'), kind='gable', rise=1.2, eave=.5, along=None,
         gable=('Concrete', 'd8d2c4'), under=('Concrete', '6f6a60'), thick=.06):
    """Pitched roof over the rectangle around shape. kind: gable, shed, hip, flat.
    along sets the ridge direction. For shed the high side is to the left of along."""
    c, a, L, W = frame_of(shape)
    if along is not None:
        if abs(along[0]*a[0]+along[1]*a[1]) < .7:
            L, W = W, L
            a = (-a[1], a[0])
        if along[0]*a[0]+along[1]*a[1] < 0:
            a = (-a[0], -a[1])
    hl, hw = L/2+eave, W/2+eave
    P = lambda u, v, h: (*shift(c, a, u, v), y+h)

    def slope(pts, uvs):
        part.face(color, *pts, uv=uvs)
        part.face(under, *[(p[0], p[1], p[2]-thick) for p in reversed(pts)])
        for p, q in zip(pts, pts[1:]+pts[:1]):
            part.face(under, (q[0], q[1], q[2]-thick), (p[0], p[1], p[2]-thick), p, q)
    drop = rise*eave/max(W/2, .5) if kind != 'shed' else rise*eave/max(W, .5)
    if kind == 'gable':
        for s in (1, -1):
            q = [(-hl, s*hw, -drop), (hl, s*hw, -drop), (hl, 0, rise), (-hl, 0, rise)]
            if s > 0:
                q = q[::-1]
            slope([P(*k) for k in q], [(k[0], abs(k[1])) for k in q])
        for s in (1, -1):
            t = [P(s*L/2, -W/2, -.02), P(s*L/2, W/2, -.02), P(s*L/2, 0, rise-thick)]
            part.face(gable, *(t if s > 0 else t[::-1]))
    elif kind == 'shed':
        q = [(-hl, hw, -drop), (hl, hw, -drop), (hl, -hw, rise+drop), (-hl, -hw, rise+drop)][::-1]
        slope([P(*k) for k in q], [(k[0], k[1]) for k in q])
        part.face(gable, P(-L/2, -W/2, -.02), P(L/2, -W/2, -.02), P(L/2, -W/2, rise-thick), P(-L/2, -W/2, rise-thick))
        for s in (1, -1):
            t = [P(s*L/2, -W/2, -.02), P(s*L/2, W/2, -.02), P(s*L/2, -W/2, rise-thick)]
            part.face(gable, *(t if s > 0 else t[::-1]))
    elif kind == 'hip':
        r = max(0, hl-hw)
        e = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
        for i in range(4):
            (u0, v0), (u1, v1) = e[i], e[(i+1) % 4]
            t0, t1 = (r if u0 > 0 else -r), (r if u1 > 0 else -r)
            q = [(u0, v0, -drop), (u1, v1, -drop), (t1, 0, rise)]+([(t0, 0, rise)] if t0 != t1 and r > .01 else [])
            slope([P(*k) for k in q], [((k[0] if i % 2 == 0 else k[1]), k[2]*2) for k in q])
    else:
        prism(part, under, shape.buffer(eave, join_style='mitre') if eave else shape, y-thick, y+.12, top=color, bottom=True)
    return y+(rise if kind != 'flat' else .12)


def grille(f, u0, u1, y0, y1, d=.06, color=('Metal', '2f3234'), pitch=.13, cross=True):
    """Security bars in front of an opening."""
    n = max(2, round((u1-u0)/pitch))
    for i in range(n+1):
        u = u0+(u1-u0-.025)*i/n
        f.quad(color, u, u+.025, y0, y1, d, f.near)
    for y in ((y0, (y0+y1)/2, y1-.03) if cross else (y0, y1-.03)):
        f.quad(color, u0, u1, y, y+.03, d+.005, f.near)


def door(f, u, y0=0, w=.95, h=2.1, color=('Metal', '6b4a35'), bars=None, d=0):
    """Door leaf in an opening. Returns the opening for Front.wall."""
    f.quad(color, u, u+w, y0, y0+h, d-.12)
    f.box(('Metal', 'b9b6a8'), u+w-.16, u+w-.1, y0+.95, y0+1.05, d-.12, d-.06, f.near)
    if bars:
        grille(f, u, u+w, y0, y0+h, d+.03, bars)
    return (u, u+w, y0, y0+h)


def opening(f, u0, u1, y0, y1, bars=None, kind='window', d=0, frame=('Metal', 'c9ccc8')):
    """Window, louvre or shutter with optional bars. Returns the opening."""
    if kind == 'louvre':
        f.louvres(u0, u1, y0, y1, d)
    elif kind == 'shutter':
        f.shutter(u0, u1, y0, y1, d)
    elif kind == 'dark':
        f.quad(('Concrete', '2a2a28'), u0, u1, y0, y1, d-.16)
    else:
        f.window(u0, u1, y0, y1, d, frame=frame, cols=max(1, round((u1-u0)/.8)))
    if bars:
        grille(f, u0, u1, y0, y1, d+.05, bars)
    return (u0, u1, y0, y1)


def tank(part, x, z, y, r=.6, h=1.3, color=('Concrete', '2c2e30'), stand=0):
    """Plastic water tank, optionally on a steel stand."""
    if stand:
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            beam(part, ('Metal', '55585a'), (x+i*r*.7, z+j*r*.7, y), (x+i*r*.7, z+j*r*.7, y+stand), .07)
        part.bar(('Metal', '55585a'), (x, z), (1, 0), r*1.8, r*1.8, y+stand-.06, y+stand)
        y += stand
    part.post(color, (x, z), (x, z), y, y+h*.85, r, r*.95, 10)
    part.post(color, (x, z), (x, z), y+h*.85, y+h, r*.95, r*.35, 10, foot=False)


def porch(f, u0, u1, depth, y=2.6, color=('Ground', '9a9c98', 'zinc'), post=('Metal', '4a4d4f'), posts=None, floor=None, fall=.35):
    """Lean-to roof on posts in front of a wall."""
    f.wedge(color, u0, u1, y+fall, y, 0, depth, .06)
    n = posts or max(2, round((u1-u0)/3.5)+1)
    for i in range(n):
        u = u0+.1+(u1-u0-.2)*i/(n-1)
        f.box(post, u-.06, u+.06, -.6, y-.05, depth-.2, depth-.08, back=True)
    if floor:
        f.box(floor, u0, u1, -1.2, 0, 0, depth, back=False)


class House(Building):
    """Building whose floor meets the ground in front of its street wall. Unseen walls stay plain.
    toward is a point or a street LineString. self.main is the index of the street wall."""
    def __init__(self, scene, ref, name, levels, wall, toward=None, lift=0, sink=.6):
        super().__init__(scene, ref, name, levels, wall, sink=sink, lift=lift)
        ring = list(self.shape.exterior.coords)[:-1]
        if toward is not None:
            i = self.street(toward)
            if i is not None:
                f = self.edges[i]
                x, z, _ = f.at(f.width/2, 0, .5)
                self.floor = scene.walk_y(x, z)+lift
                low = min(scene.terrain(*p) if hasattr(scene, 'terrain') else scene.ground(*p) for p in ring)
                self.base = min(-.3, low-sink-self.floor)
                for e in self.edges:
                    e.floor = self.floor
        self.mid = scene.part('Remates', f'Mid Remates {name} · {ref}')
        self.main = self.street(toward) if toward is not None else 0

    def street(self, toward):
        """Index of the wall that faces a point or a street line most squarely."""
        best = None
        for i, f in enumerate(self.edges):
            x, z, _ = f.at(f.width/2, 0)
            if hasattr(toward, 'interpolate'):
                q = toward.interpolate(toward.project(Point(x, z)))
                tx, tz = q.x, q.y
            else:
                tx, tz = toward
            d = max(.1, dist((x, z), (tx, tz)))
            facing = ((tx-x)*f.n[0]+(tz-z)*f.n[1])/d
            if facing > .3:
                score = f.width*facing*facing/(1+d/10)
                if best is None or score > best[0]:
                    best = score, i
        return best[1] if best else None

    def side(self, dx, dz):
        """Walls whose outside looks toward the direction (dx, dz), longest first."""
        return [i for i in sorted(range(len(self.edges)), key=lambda i: -self.edges[i].width)
                if self.edges[i].n[0]*dx+self.edges[i].n[1]*dz > .6]

    def close(self, color=None):
        """Plain walls on every side that was not composed."""
        for i, f in enumerate(self.edges):
            if i not in self.done:
                self.front(i).wall(color or self.wall, 0, f.width, self.base, self.height)

    def cover(self, color=('Ground', '9a9c98', 'zinc'), kind='gable', **kw):
        self.close()
        kw.setdefault('gable', self.wall)
        if kind != 'flat':
            cap(self.core, ('Concrete', '8e8a82'), self.shape, self.floor+self.height-.01)
        return roof(self.core, kw.pop('shape', self.shape), self.floor+self.height, color, kind, **kw)
