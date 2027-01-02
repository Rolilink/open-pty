# SPDX-License-Identifier: GPL-3.0-or-later
"""Arnulfo Arias · Houses on both sides of Avenida 4ta, San Miguelito.

Mapped (OpenStreetMap): the 22 building outlines and the centre line of Avenida 4ta
(w179981183) that every front faces. The side streets w877281970, w180608023 and w878235711
are kept clear.
Observed (Mapillary, January 2024): for each house its own storeys, roof form and colour,
wall paint, openings, grilles, porch or carport, and the front wall, fence or gate. Most are
single-storey houses under sheet roofs. w874429724 has a tiled front, a barred garage gate
and a small block room above. w874436992 steps down the slope under a street-level carport.
w874427497 carries a caged water tank on a concrete stand.
Estimated: every height, width, floor level, setback inside the outline, porch depth, fence
position and colour, the rear wings of deep outlines, and the fronts hidden by trees
(w874436988, w883917508, w874427504). Unseen sides stay plain. Signs are blank panels.
"""
from math import cos, dist, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, union_all  # noqa: E402
from shapely.geometry.polygon import orient  # noqa: E402

from miguelito_kit import (Front, HillScene, House, beam, cap, grille, grille_fence, lines, mesh_fence,  # noqa: E402
                           polygons, prism, rail, roof, shade, stairs, wall)

scene = HillScene(__file__, 404)
STREET = scene.line('w179981183')
REF = {r[-5:]: r for r in scene.plan['refs']}
fences = scene.part('Cercas', 'Mid Muros y cercas de frente')
bars_near = scene.part('Cercas', 'Near Rejas y mallas')
# Fences keep 5 m off the centre line and stay out of the side streets.
KEEP = union_all([STREET.buffer(5.15), *[scene.line(r).buffer(w) for r, w in
                                          (('w877281970', 3.8), ('w180608023', 3.8), ('w878235711', 3.0))]])

C = lambda c: ('Concrete', c)
M = lambda c: ('Metal', c)
G = lambda c: ('Glass', c)
Z = lambda c, k='zinc': ('Ground', c, k)
DARK, GLASS, WHITE, IRON = C('2b2a28'), G('33444a'), 'e6e3da', '2f3234'


# Frames ---------------------------------------------------------------------
def plane(f, d=0, u0=0, u1=None, part=None, dy=0):
    """Front parallel to f, moved d outward, spanning u0..u1 of f."""
    u1 = f.width if u1 is None else u1
    return Front(part or f.part, f.near, f.at(u1, 0, d)[:2], f.at(u0, 0, d)[:2], f.floor+dy)


def rect(f, u0, u1, d0, d1):
    return Polygon([f.at(u, 0, d)[:2] for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])


def local(f, p):
    x, z = p[0]-f.p[0], p[1]-f.p[1]
    return x*f.a[0]+z*f.a[1], x*f.n[0]+z*f.n[1]


def ring(f, shape, part=None):
    pts = list(orient(shape, 1).exterior.coords)[:-1]
    return [Front(part or f.part, f.near, p, q, f.floor) for p, q in zip(pts, pts[1:]+pts[:1]) if dist(p, q) > .05]


def biggest(shape):
    return max(polygons(shape.buffer(0)), key=lambda g: g.area)


def street_off(p):
    return STREET.distance(Point(p[:2]))


# Openings -------------------------------------------------------------------
def arch_pts(u0, u1, y1, rise=None, n=8):
    r = (u1-u0)/2
    rise = min(r, rise or r)
    return [((u0+u1)/2-r*cos(pi*i/n), y1-rise+rise*sin(pi*i/n)) for i in range(n+1)]


def spandrel(f, color, pts, top, d=0, part=None, both=0):
    """Fill between a head curve (left to right) and a straight top."""
    for (a, y), (b, z) in zip(pts, pts[1:]):
        q = [(a, y), (a, top), (b, top), (b, z)]
        q = [p for i, p in enumerate(q) if dist(p, q[i-1]) > .004]
        if len(q) > 2:
            f.shape(color, q, d, part)
            if both:
                f.shape(color, q[::-1], d-both, part)
        if both:
            (part or f.part).face(color, f.at(a, y, d), f.at(b, z, d), f.at(b, z, d-both), f.at(a, y, d-both))


def bars(f, u0, u1, y0, y1, color, d=.05, pitch=.14, head=None, w=.028):
    if head is None:
        grille(f, u0, u1, y0, y1, d, M(color), pitch)
        return
    n = max(2, round((u1-u0)/pitch))
    for i in range(1, n):
        u = u0+(u1-u0)*i/n
        k = max(j for j in range(len(head)-1) if head[j][0] <= u)
        (p, y), (q, z) = head[k], head[k+1]
        f.quad(M(color), u-w/2, u+w/2, y0, y+(z-y)*(u-p)/(q-p), d, f.near)
    for y in (y0+.05, (y0+head[0][1])/2, head[0][1]-.03):
        f.quad(M(color), u0, u1, y, y+.04, d+.005, f.near)


def arch_trim(f, color, a, b, y0, head, e=.1, d=.02, part=None):
    """Band around an arched opening."""
    for (p, y), (q, z) in zip(head, head[1:]):
        f.shape(color, [(p, y), (p, y+e), (q, z+e), (q, z)], d, part)
    for u in (a-e, b):
        f.quad(color, u, u+e, y0, head[0][1], d, part)
    f.box(color, a-e-.04, b+e+.04, y0-.08, y0, 0, .07, part)


def breeze(f, u0, u1, y0, y1, color=WHITE, d=0, cell=.3, part=None):
    """Pierced block panel: a grid of webs over a dark back."""
    f.quad(C('4a4740'), u0, u1, y0, y1, d-.1, part)
    nx, ny = max(1, round((u1-u0)/cell)), max(1, round((y1-y0)/cell))
    for i in range(nx+1):
        u = min(u1-.07, u0+(u1-u0)*i/nx)
        f.quad(C(color), u, u+.07, y0, y1, d-.03, f.near)
    for j in range(ny+1):
        y = min(y1-.07, y0+(y1-y0)*j/ny)
        f.quad(C(color), u0, u1, y, y+.07, d-.025, f.near)
    for i in range(nx):
        for j in range(ny):
            u, y = u0+(i+.5)*(u1-u0)/nx, y0+(j+.5)*(y1-y0)/ny
            f.shape(C(color), [(u-.06, y), (u, y+.06), (u+.06, y), (u, y-.06)], d-.04, f.near)


DEFAULT = dict(w=(.95, 1.2), g=(.95, 1.2), l=(1.0, 1.1), d=(0, 2.1), D=(0, 2.1), k=(0, 2.2), s=(0, 2.6),
               a=(1.0, 1.5), A=(0, 2.4), O=(0, 2.4), o=(.7, 1.7), b=(.3, .8), t=(0, 2.2), c=(0, 2.4), v=(2.0, .4))


def parse(spec, width, top):
    out = []
    for item in filter(None, (s.split() for s in spec.split(';'))):
        k, v = item[0], [float(x) for x in item[1:]]
        u0, w = v[0], v[1] if len(v) > 1 else .95
        y0, h = DEFAULT[k]
        if len(v) > 2:
            y0 = v[2]
        if len(v) > 3:
            h = v[3]
        u0, u1 = max(.15, u0), min(width-.15, u0+w)
        out.append((k, u0, u1, y0, round(min(top-.12, y0+h), 3)))
    return out


def facade(f, color, spec, lo, hi, st, thick=0, u0=0, u1=None):
    """Wall with openings. thick > 0 makes a free-standing screen with open backs."""
    u1 = f.width if u1 is None else u1
    ops = parse(spec, f.width, hi)
    holes = [o[1:] for o in ops]
    rev = thick or .16
    f.wall(color, u0, u1, lo, hi, holes, reveal=rev)
    if thick:
        back = Front(f.part, f.near, f.at(u0, 0, -thick)[:2], f.at(u1, 0, -thick)[:2], f.floor)
        back.recess = lambda *a: None
        back.wall(color, 0, back.width, lo, hi, [(u1-b, u1-a, y, z) for a, b, y, z in holes])
        for u in (u0, u1):
            f.box(color, u-.01, u+.01, lo, hi, -thick, 0)
    bar, trim = st.get('bars', IRON), st.get('trim')
    for k, a, b, y0, y1 in ops:
        head = None
        if k in 'aA':
            head = arch_pts(a, b, y1, st.get('rise'))
            spandrel(f, color, head, y1, both=thick)
            if not thick:
                for (p, y), (q, z) in zip(head, head[1:]):
                    f.part.face(color, f.at(p, y), f.at(q, z), f.at(q, z, -rev), f.at(p, y, -rev))
        if k == 'o':
            c = (b-a)*.3
            for q in ([(a, y1-c), (a, y1), (a+c, y1)], [(b-c, y1), (b, y1), (b, y1-c)],
                      [(a, y0), (a, y0+c), (a+c, y0)], [(b, y0), (b-c, y0), (b, y0+c)]):
                f.shape(color, q)
                if thick:
                    f.shape(color, q[::-1], -thick)
        if k in 'wga':
            f.window(a, b, y0, y1, reveal=rev, frame=M(st.get('frame', 'c9ccc8')), cols=max(1, round((b-a)/st.get('pane', .8))),
                     glass=G(st.get('glass', '33444a')), bar=st.get('mull', .045))
            if k != 'g' and bar:
                bars(f, a, b, y0, y1, bar, head=head)
        elif k == 'l':
            f.louvres(a, b, y0, y1, color=G(st.get('slat', '6c7d80')))
            f.quad(M('8d9294'), (a+b)/2-.03, (a+b)/2+.03, y0, y1, .01, f.near)
        elif k in 'dD':
            f.quad(M(st.get('door', '6b4a35')), a, b, y0, y1, -.12)
            f.box(M('b9b6a8'), b-.16, b-.1, y0+.95, y0+1.05, -.12, -.06, f.near)
            if k == 'D':
                bars(f, a, b, y0, y1, bar or IRON)
        elif k in 'kv':
            f.quad(DARK if k == 'k' else G('262c2e'), a, b, y0, y1, -rev)
        elif k == 's':
            f.shutter(a, b, y0, y1, color=M(st.get('shutter', 'a9aba8')))
        elif k == 't':
            col = st.get('gate', '6e3b2a')
            f.quad(M(col), a, b, y0, y1, -.1)
            for i in range(1, int((b-a)/.2)):
                f.quad(M(shade(col, .75)), a+i*.2, a+i*.2+.03, y0, y1, -.09, f.near)
        elif k == 'b':
            breeze(f, a, b, y0, y1, st.get('block', WHITE))
        elif k == 'c':
            f.window(a, b, y0, y1, reveal=rev, glass=G(st.get('glass', '5d6f7c')), frame=M('3b3f41'),
                     cols=max(2, round((b-a)/1.6)), bar=.06)
        elif k in 'AOo' and st.get('cage'):
            bars(f, a, b, y0, y1, st['cage'], d=-.08, pitch=st.get('pitch', .15), head=head, w=st.get('bw', .028))
        if trim and k == 'a':
            arch_trim(f, C(trim), a, b, y0, head, .09, .02, st.get('mid'))
            f.quad(M(st.get('frame', 'c9ccc8')), a, b, head[0][1]-.03, head[0][1]+.03, -rev+.04, f.near)
        elif trim and k in 'wgdl':
            e = .1
            for q in ((a-e, a, y0-e, y1+e), (b, b+e, y0-e, y1+e), (a, b, y1, y1+e)):
                f.quad(C(trim), *q, .015, st.get('mid'))
            if y0 > .2:
                f.box(C(trim), a-e, b+e, y0-.08, y0, 0, .06, st.get('mid'))
    return ops


# Porch pieces -----------------------------------------------------------------
def balustrade(f, u0, u1, y0, color, part, h=.95, d=-.1, solid=.15):
    f.box(C(color), u0, u1, y0, y0+solid, d-.1, d+.1, part, True)
    f.box(C(color), u0, u1, y0+h-.1, y0+h, d-.11, d+.11, part, True)
    n = max(1, round((u1-u0)/.22))
    for i in range(n):
        u = u0+(i+.5)*(u1-u0)/n
        f.box(C(color), u-.045, u+.045, y0+solid, y0+h-.1, d-.045, d+.045, f.near, True)


def parapet(f, kind, u0, u1, y0, color, part, h=.9, d=-.1):
    if kind == 'bal':
        balustrade(f, u0, u1, y0, color, part, h, d)
    elif kind == 'wall':
        f.box(C(color), u0, u1, y0, y0+h, d-.09, d+.09, part, True)
    elif kind == 'bars':
        f.box(M(color), u0, u1, y0+h-.05, y0+h, d-.03, d+.03, part, True)
        grille(f, u0, u1, y0, y0+h, d, M(color), .14)
    elif kind == 'breeze':
        f.box(C(color), u0, u1, y0, y0+.3, d-.09, d+.09, part, True)
        f.box(C(color), u0, u1, y0+h-.1, y0+h, d-.1, d+.1, part, True)
        breeze(f, u0, u1, y0+.3, y0+h-.1, WHITE, d+.06, part=part)


def columns(f, us, y0, y1, color, part, w=.25, d=-.15, cap_=False, brace=None):
    col = M(color) if w < .16 else C(color)
    for u in us:
        f.box(col, u-w/2, u+w/2, y0, y1, d-w/2, d+w/2, part, True)
        if cap_:
            f.box(col, u-w*.8, u+w*.8, y1-.2, y1, d-w*.8, d+w*.8, part, True)
            f.box(col, u-w*.75, u+w*.75, y0, y0+.3, d-w*.75, d+w*.75, part, True)
        if brace:
            for s in (-1, 1):
                if .3 < u+s*.8 < f.width-.3:
                    beam(f.near, C(brace), f.at(u, y1-.9, d), f.at(u+s*.8, y1-.25, d), .08)

def side_steps(f, u0, u1, lift, color, part, d0=.05, d1=1.1):
    """Flight running along the wall, rising from u0 to u1."""
    m = (d0+d1)/2
    p, q = f.at(u0, 0, m)[:2], f.at(u1, 0, m)[:2]
    stairs(part, p, q, scene.walk_y(*p), f.floor+lift, d1-d0, C(color), ground=scene.ground)


def sign(f, u0, u1, y0, y1, color, part, d=0, edge=None):
    """Blank sign panel."""
    f.box(C(edge or shade(color, .8)), u0, u1, y0, y1, d, d+.08, part, True)
    f.quad(C(color), u0+.06, u1-.06, y0+.06, y1-.06, d+.09, part)


def canopy(f, u0, u1, depth, y, color, fall=.3, d0=0, part=None, kind='zinc', edge=None):
    f.wedge(Z(color, kind), u0, u1, y+fall, y, d0, d0+depth, .07, part)
    if edge:
        f.box(C(edge), u0, u1, y-.14, y+.01, d0+depth, d0+depth+.03, f.near)


def tiles(f, u0, u1, depth, y, color, fall, d0=0):
    """Clay-tile canopy with ribs along the slope and a scalloped edge."""
    f.wedge(Z(color, 'teja'), u0, u1, y+fall, y, d0, d0+depth, .09)
    n = round((u1-u0)/.28)
    for i in range(n):
        u = u0+(i+.5)*(u1-u0)/n
        beam(f.near, Z(shade(color, 1.08 if i % 2 else .92), 'teja'), f.at(u, y+fall+.02, d0), f.at(u, y+.02, d0+depth+.04), .13, .08)


def rafters(f, u0, u1, y, color, depth=.5, every=1.6):
    n = max(2, round((u1-u0)/every))
    for i in range(n+1):
        u = u0+(u1-u0)*i/n
        f.box(C(color), u-.05, u+.05, y-.16, y-.04, 0, depth, f.near)


def cover(part, shape, f, y, kind, color, rise, eave=.4, gable=None, under='6f6a60'):
    """g gable to the street, x ridge along the street, s shed high at the back, S high in front, h hip, f flat."""
    col = color if isinstance(color, tuple) else Z(color)
    gable = gable or C('d8d2c4')
    if kind == 'o':  # open gable without infill
        n = len(part.faces)
        top = roof(part, shape, y, col, 'gable', rise, eave, f.n, None, C(under))
        part.faces[n:] = [q for q in part.faces[n:] if q[0] is not None]
        return top
    if kind == 'f':
        prism(part, C(under) if under != '6f6a60' else gable, shape.buffer(eave, join_style='mitre') if eave else shape,
              y-.15, y+.1, top=col, bottom=True)
        return y+.1
    along = {'g': f.n, 'x': f.a, 's': f.a, 'S': (-f.a[0], -f.a[1]), 'h': None}[kind]
    return roof(part, shape, y, col, dict(g='gable', x='gable', s='shed', S='shed', h='hip')[kind], rise, eave,
                along, gable, C(under))


def run(k, pts, h, wallc, metal):
    g = scene.walk_y
    if k in 'mcG':
        base = .4 if k == 'c' else 0
        if base:
            wall(fences, pts, g, base, C(wallc), .2, sink=1.0)
        if k == 'G':
            rail(fences, pts, g, h, M(metal), 9, (1.0, .5, .08), .06)
            for p in pts:
                fences.bar(M(metal), p, (1, 0), .1, .1, g(*p)-.9, g(*p)+h+.05)
        else:
            mesh_fence(fences, pts, lambda x, z: g(x, z)+base, h-base, M(metal), 2.5)
        line = LineString(pts)
        n = max(1, round(line.length/.35))
        s = line.length/n
        for i in range(n):
            p, q = line.interpolate(i*s).coords[0], line.interpolate((i+1)*s).coords[0]
            yp, yq = g(*p), g(*q)
            m = (base+h)/2
            for lo, hi in ((base+.1, m), (m, h-.03)):
                bars_near.face(M(metal), (*p, yp+lo), (*p, yp+lo+.04), (*q, yq+hi), (*q, yq+hi-.04))
                bars_near.face(M(metal), (*q, yq+lo), (*q, yq+lo+.04), (*p, yp+hi), (*p, yp+hi-.04))
    elif k == 'r':
        grille_fence(bars_near, pts, g, h, M(metal), .16)
        rail(fences, pts, g, h, M(metal), 2.5, (1.0, .1), .06)
    elif k == 'g':
        grille_fence(bars_near, pts, g, h, M(metal), .12)
        rail(fences, pts, g, h, M(metal), 9, (1.0, .5, .08), .07)
        for p in pts:
            fences.bar(M(metal), p, (1, 0), .1, .1, g(*p)-.9, g(*p)+h+.05)
    elif k == 'w':
        wall(fences, pts, g, h, C(wallc), .2, sink=1.0)
    elif k == 's':
        wall(fences, pts, g, h, M(metal), .06, sink=.05)
    elif k == 'p':
        rail(fences, pts, g, h, M(metal), 2.2, (.5, 1.0), .06)
    elif k == 'l':
        wall(fences, pts, g, .5, C(wallc), .2, sink=1.0)
        grille_fence(bars_near, pts, g, h, M(metal), .16, base=.5)
        rail(fences, pts, lambda x, z: g(x, z)+.5, h-.5, M(metal), 2.5, (1.0,), .06)
    elif k == 'b':
        p, q = pts
        if p[0] > q[0]:
            p, q = q, p
        y = min(g(*p), g(*q))
        f = Front(fences, bars_near, q, p, y)
        lo = h*.35
        f.box(C(wallc), 0, f.width, -1.0, lo, -.1, .1, back=True)
        f.box(C(wallc), 0, f.width, h-.12, h, -.11, .11, back=True)
        n = max(1, round(f.width/3))
        for i in range(n+1):
            u = min(f.width-.25, i*f.width/n)
            f.box(C(wallc), u, u+.25, lo, h-.12, -.12, .12, back=True)
        breeze(f, .25, f.width-.25, lo, h-.12, WHITE, .08, .25)
def dado(f, color, lo, hi, ops):
    cuts = sorted((a, b) for _, a, b, y0, _ in ops if y0 < hi)
    u = 0
    for a, b in cuts+[(f.width, f.width)]:
        if a-u > .05:
            f.quad(color, u, a, lo, hi, .012)
        u = max(u, b)


def lot_line(f, u, off):
    """Point in front of u at `off` metres from the centre line, never nearer than 5.3 m."""
    x, z, _ = f.at(u, 0)
    q = STREET.interpolate(STREET.project(Point(x, z)))
    dd = dist((x, z), (q.x, q.y))
    off = max(5.3, off)
    return q.x+(x-q.x)/dd*off, q.y+(z-q.y)/dd*off


def guard(k, pts, h, wallc='b5b0a5', metal='8a8f8c'):
    """Fence run trimmed clear of the carriageway and the side streets."""
    for seg in lines(LineString(pts).difference(KEEP)):
        if seg.length > .4:
            run(k, [seg.coords[0], seg.coords[-1]], h, wallc, metal)


def fence(f, off, spec, wallc='b5b0a5', metal='8a8f8c', back=()):
    """spec items 'kind u0 u1 h': m mesh, c mesh on kerb, G mesh gate, r bars, w wall, b breeze wall,
    g barred gate, p pipe rail, l low wall with bars, s sheet."""
    ends = []
    for item in spec.split(';'):
        k, *v = item.split()
        u0, u1, h = map(float, v)
        p, q = lot_line(f, u0, off), lot_line(f, u1, off)
        ends += [(u0, p), (u1, q)]
        guard(k, [p, q], h, wallc, metal)
    for side, k, h in back:
        u, p = min(ends) if side == 'L' else max(ends)
        guard(k, [p, f.at(u, 0, -.2)[:2]], h, wallc, metal)


def steps(f, u, w, part, color='a8a498', d=0, rails=None):
    """Flight between the ground in front and the floor, rising or falling."""
    q = f.at(u, 0, d)[:2]
    y0 = scene.walk_y(*f.at(u, 0, d+.8)[:2])
    rise = f.floor-y0
    if abs(rise) < .12:
        return
    run_ = max(.6, round(abs(rise)/.17)*.3)
    p = f.at(u, 0, d+run_)[:2]
    stairs(part, p, q, scene.walk_y(*p), f.floor, w, C(color), ground=scene.ground,
           rails=M(rails) if rails else None, near=f.near)


def ribs(f, u0, u1, d0, d1, y0, y1, color, every=1.4):
    """Purlins under an open sheet roof."""
    n = max(1, round((d1-d0)/every))
    for i in range(n+1):
        t = i/n
        d, y = d0+(d1-d0)*t, y0+(y1-y0)*t-.12
        beam(f.near, M(color), f.at(u0, y, d), f.at(u1, y, d), .07)


def shed(h, u0, u1, d0, d1, y0, y1, color, post='8a8c8a', posts=2, part=None, w=.1, foot=None):
    """Open sheet roof on posts between depths d0 (y0) and d1 (y1)."""
    f = h.f
    f.wedge(Z(color), u0, u1, y0, y1, d0, d1, .06, part or h.core)
    ribs(f, u0+.1, u1-.1, d0+.2, d1-.2, y0, y1, shade(post, .7))
    for i in range(posts):
        u = u0+.15+(u1-u0-.3)*i/max(1, posts-1)
        g = scene.ground(*f.at(u, 0, d1-.2)[:2])-f.floor-.4 if foot is None else foot
        f.box(M(post), u-w/2, u+w/2, g, y1-.05, d1-.25, d1-.25+w, h.mid, True)
    f.box(M(shade(post, .8)), u0, u1, y1-.16, y1-.06, d1-.25, d1-.15, h.mid, True)


def grid(f, u0, u1, y0, y1, color, d=.06, cell=.25):
    """Square-mesh security grille."""
    nx, ny = max(2, round((u1-u0)/cell)), max(2, round((y1-y0)/cell))
    for i in range(nx+1):
        u = min(u1-.03, u0+(u1-u0)*i/nx)
        f.quad(M(color), u, u+.03, y0, y1, d, f.near)
    for j in range(ny+1):
        y = min(y1-.03, y0+(y1-y0)*j/ny)
        f.quad(M(color), u0, u1, y, y+.03, d+.005, f.near)


def stripes(h, shape, f, y, rise, colors, eave):
    """Alternating sheet bands on a shed roof that rises toward the back."""
    us = [local(f, p) for p in shape.minimum_rotated_rectangle.exterior.coords]
    a, b = min(u for u, _ in us)-eave, max(u for u, _ in us)+eave
    d0, d1 = min(d for _, d in us), max(d for _, d in us)
    H = lambda d: y-f.floor+rise*(d1-d)/(d1-d0)+.02
    n = max(3, round((d1-d0)/1.6))
    for i in range(n):
        p, q = d0-eave+(d1-d0+2*eave)*i/n, d0-eave+(d1-d0+2*eave)*(i+1)/n
        if i % 2 == 0:
            f.wedge(Z(colors), a, b, H(p), H(q), p, q, .02, h.mid)


def block(h, f, body, y, top, rf, wallc, eave):
    """Plain wing whose walls run down into the terrain."""
    for e in ring(f, body):
        e.wall(wallc, 0, e.width, h.base, y+top)
    cap(h.core, C('8e8a82'), body, h.floor+y+top-.01)
    return cover(h.core, body, f, h.floor+y+top, rf[0], rf[1], rf[2], eave, wallc)


# Table-driven house -------------------------------------------------------------
def house(key, name, levels, wallc, rf, ops='', inset=0, lift=0, back=0, **st):
    """One building. back: setback of the whole front inside the outline. inset: porch depth behind it."""
    ref = REF[key]
    h = House(scene, ref, name, levels, C(wallc), toward=scene.line('w179981183'), lift=lift, sink=.8)
    f0 = h.edges[h.main]
    st['mid'] = h.mid
    W, top = f0.width, h.height
    kind, rcol, rise = rf[:3]
    gap = min(o.distance(h.shape) for k, o in scene.footprints.items() if k != ref)
    eave = min(rf[3] if len(rf) > 3 else .4, max(.12, gap*.6))
    depth = max(-local(f0, p)[1] for p in h.shape.exterior.coords)
    yard = biggest(h.shape.intersection(rect(f0, -30, W+30, -back, 30))) if back else Polygon()
    shape = biggest(h.shape.intersection(rect(f0, -30, W+30, -200, -back))) if back else h.shape
    f = plane(f0, -back)
    # Floor inside the outline only: the street scene leaves the outline open.
    if back:
        prism(h.core, C('8f897c'), yard, h.floor+h.base, lambda x, z: scene.walk_y(x, z), top=st.get('yard', Z('958c7d', 'slab')))
    cut = rect(f, -30, W+30, -inset, 30) if inset else Polygon()
    if 'notch' in st:
        cut = union_all([cut, *[rect(f, *n) for n in st['notch']]])
    body = biggest(shape.difference(cut)) if not cut.is_empty else shape
    open_ = shape.difference(body)
    rshape = shape
    # Deep outlines on falling ground: step the rear wing down the slope.
    wings = st.get('wings')
    fall = scene.walk_y(*f.at(W/2, 0, -(depth-back))[:2])-h.floor
    if wings is None and depth-back > 16 and fall < -.8:
        wings = [(max(inset+6, (depth-back)*.55), fall*.6, (kind if kind in 'sSx' else 'x', rcol, rise*.8))]
    for split, dy, wrf, *wc in reversed(wings or []):
        rear = biggest(body.intersection(rect(f, -30, W+30, -60, -split)))
        body = biggest(body.intersection(rect(f, -30, W+30, -split, 30)))
        rshape = biggest(rshape.intersection(rect(f, -30, W+30, -split, 30)))
        block(h, f, rear, dy, wc[1] if len(wc) > 1 else top, wrf, C(wc[0]) if wc else h.wall, min(eave, .3))
    # roofs: rectangles (u0, u1, d0, d1) that replace the single roof, leaving recesses open to the sky.
    extra_roofs = []
    if 'roofs' in st:
        rshape, *extra_roofs = [biggest(rshape.intersection(rect(f, *r))) for r in st['roofs']]
    assert max(local(f, q)[1] for q in rshape.exterior.coords) < .05 or not back, key
    assert max(local(f, q)[1] for q in body.exterior.coords) < .05 or not back, key
    sides = st.get('sides', {})
    for e in ring(f, body):
        facing = e.n[0]*f.n[0]+e.n[1]*f.n[1]
        _, mid_d = local(f, e.at(e.width/2, 0))
        if facing > .9 and (abs(mid_d+inset) < .4 or 'notch' in st and mid_d > -8):
            a, _ = local(f, e.p)
            shifted = ';'.join(' '.join([t[0], f'{float(t[1])-a:.2f}', *t[2:]]) for t in (s.split() for s in ops.split(';'))
                               if t and a-.1 <= float(t[1]) < a+e.width-.4)
            ops_ = facade(e, C(st['inner']) if 'inner' in st else h.wall, shifted, h.base, top, st)
            if st.get('dado'):
                dado(e, C(st['dado'][0]), h.base, st['dado'][1], ops_)
            if st.get('grid'):
                for k, p, q, y0, y1 in ops_:
                    if k == 'g':
                        grid(e, p, q, y0, y1, st['grid'])
            continue
        cross = e.n[0]*f.a[0]+e.n[1]*f.a[1]
        side = 'R' if cross > .9 else 'L' if cross < -.9 else 'F' if facing > .9 else 'B'
        col, spec = sides.get(side, (wallc, ''))
        if spec and e.width > 4:
            facade(e, C(col), spec, h.base, top, st)
        else:
            e.wall(C(col), 0, e.width, h.base, top)
        if st.get('dado') and e.width > .3:
            e.quad(C(st['dado'][0]), 0, e.width, h.base, st['dado'][1], .012)
    if open_.area > .2:
        fc, pc = st.get('floor', 'a29e94'), st.get('plinth', shade(wallc, .85))
        if lift > .1:
            prism(h.core, C(pc), open_, h.floor+h.base, h.floor, top=Z(fc, 'slab'))
        else:
            prism(h.core, C('8f897c'), open_, h.floor+h.base, lambda x, z: max(h.floor, scene.walk_y(x, z)), top=Z(fc, 'slab'))
        if not st.get('nocap') and kind != 'n':
            cap(h.core, C(st.get('ceil', '7a746a')), open_, h.floor+top-.02, down=True)
    gable = C(st.get('gable', wallc))
    h.top = h.floor+top
    if kind != 'n':
        cap(h.core, C('8e8a82'), body, h.floor+top-.01)
        h.top = cover(h.core, rshape, f, h.floor+top, kind, rcol, rise, eave, gable, st.get('under', '6f6a60'))
        for r in extra_roofs:
            cover(h.core, r, f, h.floor+top, kind, rcol, rise*.6, min(eave, .15), gable, st.get('under', '6f6a60'))
        if 'stripes' in st:
            stripes(h, rshape, f, h.floor+top, rise, st['stripes'], eave)
    if 'screen' in st:
        sc, spec, *rest = st['screen']
        a, b = rest[:2] if rest else (0, W)
        facade(f, C(sc), spec, h.base if lift < .1 else 0, top, st, thick=.2, u0=a, u1=b)
    if 'cols' in st:
        us, c, w, *kw = st['cols']
        columns(f, [min(W-w/2, max(w/2, W*u)) for u in us], h.base if lift < .1 else 0, top, c, h.mid, w, **(kw[0] if kw else {}))
        if w >= .16 or st.get('beam'):
            f.box(C(st.get('beam', c)), 0, W, top-.25, top, -.28, -.02, h.mid, True)
    for k, a, b, c, *hh in st.get('par', []):
        parapet(f, k, a, min(b, W), 0, c, h.mid, *hh)
        if lift < .1 and k in ('wall', 'bal', 'breeze'):
            f.box(C(c), a, min(b, W), -.8, 0, -.19, -.01, h.mid, True)
    for a, b, y0, y1, c, *dd in st.get('cagef', []):
        d = dd[0] if dd else -.1
        b = min(b, W)
        for y in (y0, y1-.06):
            f.box(M(c), a, b, y, y+.06, d-.04, d+.04, h.mid, True)
        n = max(1, round((b-a)/2.5))
        for i in range(n+1):
            u = a+(b-a-.08)*i/n
            f.box(M(c), u, u+.08, y0, y1, d-.04, d+.04, h.mid, True)
        grille(f, a, b, y0, y1, d, M(c), st.get('pitch', .16))
        if st.get('kick'):
            f.box(M(shade(c, .85)), a, b, y0, y0+st['kick'], d-.02, d+.02, h.mid, True)
    for u, w, *r in st.get('steps', []):
        steps(f, u, w, h.mid, st.get('stepc', 'a8a498'), rails=r[0] if r else None)
    if 'fence' in st:
        fence(f, *st['fence'])
    h.f, h.inner, h.W, h.st, h.depth, h.inset = f, plane(f, -inset), W, st, depth-back, inset
    if 'extra' in st:
        st['extra'](h)
    return h


GRASS, DIRT = Z('6a7c38', 'grass'), Z('8a7258', 'soil')

# Southeast stretch, northeast side ------------------------------------------------
house('81972', 'Casa con portal elevado bajo el mango', [2.9], 'b98c86', ('g', '6e625a', .9, .6),
      'w 1.0 1.4; d 3.4 1.0; w 5.6 1.6', inset=2.6, lift=.9, back=.8, inner='8a6a66', ceil='4e4844', gable='8e8480',
      cols=([.03, .36, .68, .97], 'd8d4cc', .24, dict(brace='d8d4cc')),
      par=[('wall', .2, 3.0, 'a8a49c', .8), ('wall', 4.8, 8.9, 'a8a49c', .8)], plinth='9a968e',
      steps=[(3.9, 1.6)], yard=Z('a29e94', 'slab'), bars='3a3a38', sides={'L': ('a8847e', 'w 4 1.2')})

house('38917', 'Casa con portal de bloques calados', [2.8], 'cbbfae', ('x', '8a5446', .8, .5),
      'w .8 1.4; d 3.0 1.0; w 5.0 1.6', inset=2.4, lift=.3, back=1.2, inner='7a6a5c', ceil='4e443c', yard=DIRT,
      cols=([.03, .35, .55, .97], 'b8ac9c', .22), par=[('breeze', .2, 2.8, 'b8ac9c'), ('breeze', 4.2, 7.6, 'b8ac9c')],
      cagef=[(.2, 2.8, .95, 2.5, '5a3a2e'), (4.2, 7.6, .95, 2.5, '5a3a2e')], steps=[(3.5, 1.3)], bars='5a3a2e')

house('38911', 'Casa crema con portal cerrado', [2.7], 'dcc4a8', ('g', '8a6e62', .9, .4),
      'w .8 1.4; d 2.6 1.0; w 5.0 1.8', inset=2.4, lift=.15, back=.8, inner='6e6458', ceil='5a5248', yard=GRASS,
      screen=('dcc4a8', 'O .4 1.8 1.1 1.2; O 2.55 1.1 0 2.3; O 4.0 1.7 1.1 1.2; O 6.0 1.7 1.1 1.2'),
      cage='4a3a30', pitch=.2, steps=[(3.1, 1.3)], bars='4a3a30')

house('38910', 'Casa verde claro con cochera', [2.8], 'a8b47e', ('g', '8a5a4a', .8, .4),
      'w .6 1.6; d 2.8 1.0; w 5.6 1.8', inset=4.0, back=1.0, inner='8a9468', ceil='5a5a50', gable='b0ba8a',
      cols=([.02, .42, .98], 'ecebe4', .22), par=[('bal', .2, 3.8, 'ecebe4')], plinth='a8b47e', bars='eeeeea', floor='a8a090')


def green(h):
    # 38909: steps up to the recessed entry beside the projecting bay.
    steps(h.f, 2.6, 1.1, h.mid, 'b0aca2')


house('38909', 'Casa verde con verjas blancas', [2.9], '5c9a5e', ('s', 'a0a4a2', .5, .4),
      'w .4 1.3 .9 1.4; D 2.1 1.0 0 2.3; w 3.5 1.5 .9 1.4; w 5.9 1.6 .9 1.4', notch=[(-1, 5.4, -1.5, 5)],
      lift=.35, back=1.6, bars='f0f0ec', frame='f0f0ec', door='d8d8d2',
      glass='8a9090', sides={'L': ('5c9a5e', 'w 3 1.2; w 8 1.2')}, extra=green)

# Southwest side ---------------------------------------------------------------------
house('36988', 'Casa baja entre árboles', [2.7], 'b8b4aa', ('x', '8e908c', .7, .4),
      'w 2.0 1.4; d 5.0 1.0', lift=-.6, steps=[(5.5, 1.3, '6a5a4a')],
      fence=(5.6, 'p 0 4.6 1.0; g 4.6 6.4 1.2; p 6.4 11 1.0', 'a8a498', '6a5c50'))


def stepped(h):
    # 36992: street-level carport over the front of the outline, gate and block piers.
    f, W = h.f, h.W
    g = scene.walk_y(*f.at(W/2, 0, -2)[:2])-f.floor
    deck = rect(f, 3.0, W, -5.5, 0).intersection(h.shape)
    prism(h.core, C('8e8a80'), deck, h.floor+h.base, h.floor+g, top=Z('9a9488', 'slab'))
    prism(h.core, C('8f897c'), rect(f, 0, 3.0, -5.5, 0).intersection(h.shape), h.floor+h.base,
          lambda x, z: scene.walk_y(x, z), top=Z('8b8375', 'slab'))
    shed(h, 3.0, W, -5.5, -.1, g+3.0, g+2.8, 'a4a8aa', '5a5c5e', 3, foot=g)
    for u in (.2, 2.8):
        f.box(C('8a8478'), u-.2, u+.2, h.base, g+2.0, -.5, -.1, h.mid, True)
    f.box(M('8e9294'), .4, 2.6, g, g+1.8, -.33, -.27, h.mid, True)
    for i in range(10):
        f.quad(M('707476'), .5+i*.21, .53+i*.21, g, g+1.8, -.26, h.near)
    for u in (4.5, 7.5):
        f.box(M('5a5c5e'), u, u+.1, g, g+3.0, -5.3, -5.2, h.mid, True)


house('36992', 'Casa escalonada con cochera alta', [3.0], '9a5a52', ('S', '8a8c8e', .8, .3),
      'w 1.0 1.6 1.4 1.1; w 3.6 1.4 1.4 1.1; d 6.0 1.0; w 8.4 1.6 1.4 1.1', back=0, inset=5.5, lift=-1.0, nocap=True, roofs=[(-30, 40, -200, -5.5)],
      wings=[(15, -1.6, ('x', '8e4a40', 1.0), '8a5a4c'), (24, -3.2, ('s', '7e8284', .7), '9a9488')],
      dado=('8e8a82', 1.0), bars='3a3430', sides={'L': ('9a5a52', 'w 2 1.4 1.4 1.1; w 6 1.4 1.4 1.1')}, extra=stepped)

# Middle stretch, northeast side -------------------------------------------------------
house('61240', 'Casa melocotón de esquina', [2.9], 'd8b48e', ('S', '8a847a', .5, .5),
      'k 1.2 1.0 0 2.2; w 3.0 1.4 1.0 1.1', notch=[(-1, 5.5, -5.5, 5)], roofs=[(5.5, 40, -200, 5), (-30, 5.5, -200, -5.5)], back=1.4, nocap=True, under='5a544c',
      fence=(5.3, 'G .3 3.6 1.6; s 3.8 7.5 .9; m 7.5 12.5 1.5', 'b5b0a5', '9a9e9c'),
      extra=lambda h: [h.f.box(C('6a645c'), u, u+.12, h.height-.1, h.height+.05, -.2, .45, h.near) for u in (6.5, 8, 9.5, 11, 12.3)])


def yellow(h):
    # 38905: lean-to carport on the right and a painted low wall in front of it.
    f, W = h.f, h.W
    shed(h, 6.4, W, -6, -1.5, 2.7, 2.5, 'b0b2ae', '6a6c6a', 2)
    f.box(C('6a4a36'), -.02, .05, -.3, 2.2, -3, -.5, h.mid, True)
    for u, c in ((7.4, 'c86a50'), (8.6, '5a9a8a'), (9.3, 'c8a050')):
        p = lot_line(f, u, 5.3)
        q = lot_line(f, u+.5, 5.3)
        wall(bars_near, [p, q], lambda x, z: scene.walk_y(x, z)+.5, .4, C(c), .24, sink=0)


house('38905', 'Casa amarilla con muro pintado', [2.8], 'd2b45e', ('g', '9a9a94', .6, .5),
      'g .8 1.6; k 3.2 1.0 0 2.2; g 4.6 1.4; d 7.6 1.0', notch=[(6.4, 12, -6, 5)], roofs=[(-30, 6.4, -200, 5), (6.4, 40, -200, -6)], back=4.0, nocap=True,
      grid='2e2e2c', trim='ece6d0', door='7a4a30', fence=(5.3, 'w 6.6 10 1.4', 'a8c4bc'), extra=yellow)


def tiled(h):
    # 29724: tiled canopy over a barred garage, block room and steel frame above, shop at the right.
    f, W, m = h.f, h.W, h.mid
    y = h.height
    tiles(f, -.1, 6.4, .9, y-.15, 'b0603e', .4)
    f.box(M('c8c8c4'), 1.2, 4.6, 0, .9, .0, .04, m)
    grille(f, 1.2, 4.6, 0, 2.5, .06, M('e0e0dc'), .12)
    f.box(M('3a3c3e'), 1.2, 4.6, 1.25, 1.4, .04, .09, m)
    for a, b in ((.1, 1.1), (5.9, 6.4)):
        f.box(C('d8c8a4'), a, b, -.8, .55, 0, .45, m)
    f.box(C('a8a49a'), -.6, .1, .9, 1.0, -.2, .6, m, True)
    room = rect(f, 4.5, W, -11, -4.5)
    prism(h.core, Z('8e8c86', 'block'), room, h.floor+y, h.floor+y+2.4, top=Z('6e6a66'))
    r = plane(f, -4.5, 4.5, W, dy=y)
    sign(r, .6, 3.2, .6, 2.0, 'd8a8a8', m, .02, 'b88a8a')
    for u in (1.0, 5.5):
        for d in (-1.5, -4.3):
            f.box(M('7a3e2e'), u, u+.12, y, y+1.6, d, d+.12, m, True)
        f.box(M('7a3e2e'), u, u+.12, y+1.5, y+1.62, -4.3, -1.4, m, True)
    f.box(M('7a3e2e'), 1.0, 5.6, y+1.5, y+1.62, -1.5, -1.38, m, True)
    # Shop front: maroon counter under a sheet canopy.
    f.box(C('7a2e26'), 6.3, W, -.8, 1.1, 0, .5, m)
    f.box(C('8a3a30'), 6.25, W, 1.1, 1.18, 0, .7, m)
    f.wedge(Z('8e9496'), 6.2, W+.1, 2.75, 2.45, 0, 1.2, .06, m)
    f.quad(C('8a3a30'), 6.3, W, 2.3, 2.45, .02, m)


house('29724', 'Casa con tejas y local', [2.9], 'dccca8', ('f', '8e8a82', 0, .1),
      't 1.2 3.4 0 2.5; D 5.0 .85 0 2.3; w 6.6 1.8 1.2 1.0', back=1.8, gate='3a3c3e', bars='d8d8d4', door='4a4c4e',
      under='cfc0a0', wings=[(13, 0, ('x', '8a6a5a', .8))], sides={'R': ('e4e0d6', '')}, extra=tiled)


def garage(h):
    # 29317: deep open carport, barred porch on the left, tiled ramp.
    f, W = h.f, h.W
    f.box(C('b8b6ae'), 0, .2, h.base, h.height, -6, 0, h.core, True)
    f.box(C('b8b6ae'), W-.2, W, h.base, h.height, -6, 0, h.core, True)
    f.box(C('c4c2ba'), 5.4, 5.65, h.base, h.height, -.3, -.05, h.mid, True)
    f.box(C('9a948a'), .2, 5.4, h.base, .35, -.25, -.05, h.mid, True)
    f.box(Z('a07a64', 'brick'), .2, 5.4, -.6, .02, 0, 1.4, h.mid)
    h.inner.quad(C('3a7a8a'), .6, 1.6, 0, 2.1, .02, h.mid)
    ribs(f, .3, W-.3, -5.8, -.3, h.height, h.height, '5a5c5e')


house('29317', 'Casa con cochera profunda', [2.7], 'b8b6ae', ('s', 'a8aaa8', .7, .3),
      'w 2.2 2.2; d 6.6 1.0', inset=6, back=1.6, nocap=True, under='5e5e5a', inner='8e8c86', floor='8a8478',
      cagef=[(.2, 5.4, .35, 2.6, '6a5a50')], pitch=.2, bars='4a4a48', extra=garage)

house('36993', 'Casa rosada bajo la calle', [2.7], 'b07a74', ('x', 'b8605a', 1.0, .5),
      'w 1.5 1.3; d 6.8 1.0; w 8.4 1.2', lift=-.9, bars='3a3434', door='3a3030', steps=[(7.3, 1.3, '8a8a84')],
      sides={'R': ('b07a74', 'w 3 1.2')}, fence=(6.0, 'p 0 6.4 .9; p 8.2 10.5 .9', 'a8a498', '8a8478'))

house('29318', 'Casa blanca con bloques naranja', [2.7], 'e4e2da', ('s', '9a9c9a', .5, .4),
      'w .5 1.3; D 2.2 1.1 0 2.2; b 3.6 1.5 .6 1.6; b 5.6 .9 .9 1.4; b 7.2 .9 .9 1.4', back=2.0, lift=.15,
      block='c8784a', bars='6a4a3a', door='4a3a30', steps=[(2.75, 1.4)],
      extra=lambda h: h.f.box(C('c8c6c0'), h.W-1.2, h.W, -.6, .45, 0, .5, h.mid))

house('81955', 'Casa naranja', [2.7], 'cc9468', ('s', '7e6a60', .5, .4),
      'w .8 1.5; w 3.4 1.6; D 5.8 1.0', back=3.5, bars='f0f0ea', frame='f0f0ea', door='6a4a3a', trim='f0ece4',
      sides={'L': ('cc9468', 'w 2 1.3')},
      extra=lambda h: shed(h, 5.4, 8.0, -1.5, .0, 2.95, 2.8, '6e5a50', '4a4a48', 2, h.mid))


def carport(h):
    # 81956: tall open gable carport in front of the blue house, block retaining wall.
    f, W = h.f, h.W
    y = 3.6
    cover(h.core, rect(f, 0, W, -4, 3.6), f, h.floor+y, 'o', 'b4b8ba', .7, .3, under='8a8c8e')
    for d in (3.3, -.5):
        for u in (.2, W-.2):
            f.box(M('d8d8d4'), u-.07, u+.07, h.base, y, d-.07, d+.07, h.mid, True)
        beam(h.mid, M('5a5c5e'), f.at(.2, y-.05, d), f.at(W-.2, y-.05, d), .08)
        for u in (.2, W-.2):
            beam(h.near, M('5a5c5e'), f.at(u, y, d), f.at(W/2, y+.62, d), .07)
    for k in (1.5, 3.45, 5.4):
        yy = y+.7*(1-abs(k-W/2)/(W/2))-.15
        beam(h.near, M('5a5c5e'), f.at(k, yy, 3.8), f.at(k, yy, -4), .07)
    wall(fences, [f.at(W, 0, 3.4)[:2], f.at(W, 0, -1)[:2]], scene.walk_y, .7, Z('8e8c86', 'block'), .2, sink=1.0)
    wall(fences, [f.at(W-.1, 0, 3.4)[:2], f.at(W-2, 0, 3.4)[:2]], scene.walk_y, .7, Z('8e8c86', 'block'), .2, sink=1.0)
    run('p', [f.at(W, 0, 3.4)[:2], f.at(W, 0, .5)[:2]], 1.6, 'b5b0a5', '5a4a40')


house('81956', 'Casa azul con cochera alta', [2.8], '5c94b0', ('s', '9a9c9c', .5, .4),
      'g .8 1.5; d 3.0 1.0; g 4.6 1.4', back=1.0, lift=.3, grid='f0f0ea', door='e8e8e4', frame='f0f0ea', extra=carport)


def pink(h):
    # 29319: white canvas awning on the left, rust sheet lean-to and gate on the right.
    f, W = h.f, h.W
    f.wedge(C('e8e6e0'), .1, 2.0, 2.6, 2.2, 0, 1.3, .04, h.mid)
    f.box(C('e8e6e0'), .1, 2.0, 1.95, 2.2, 1.27, 1.3, h.mid, True)
    for u in (.2, 1.9):
        f.box(M('6a6a68'), u-.03, u+.03, h.base, 2.2, 1.2, 1.26, h.mid, True)
    shed(h, 7.6, W, -1.5, 1.2, 3.0, 2.6, '6e4a40', '6a3a30', 2)
    f.box(M('9a9a96'), 8.4, W-.1, h.base, 2.0, .9, .95, h.mid, True)
    for y in (.3, 1.1, 1.9):
        f.box(M('8a3a2e'), 8.4, W-.1, y, y+.06, .95, 1.0, h.near)
    f.box(C('d8d4cc'), 5.0, 7.4, h.base, .35, .3, .6, h.mid, True)


house('29319', 'Casa rosada con arco', [2.9], 'd2a6bc', ('g', '8a4a48', .9, .5),
      'w .4 1.4; a 3.6 1.0 0 2.4; w 5.0 2.3', back=.6, lift=.2, bars='5a4a50', glass='2e2a2c', gable='d8b2c4',
      steps=[(4.1, 1.3)], extra=pink)

house('29321', 'Casa verde limón', [2.8], 'a0b46c', ('x', '7a7c78', .7, .5),
      'b 1.0 1.3 1.1 1.1; k 3.3 1.0 0 2.2; b 5.2 1.3 1.1 1.1; v 7.0 .9 2.1 .35', lift=.5, block='e8e8e0',
      steps=[(3.8, 1.3)], stepc='8ea062', fence=(5.5, 'm 0 2.8 1.6; G 2.8 5.0 1.6', 'a8a498', '6e6a60', [('L', 'm', 1.6)]))

house('29322', 'Casa blanca con techo rojo', [2.8], 'e2ded6', ('x', 'a8504a', 1.0, .6),
      'D .5 1.1 0 2.2; l 5.6 1.4 1.2 1.1', back=.6, bars='d8d8d4', door='5a5a58', slat='8a8e8e', dado=('8e8a84', .3),
      extra=lambda h: h.f.box(C('e2ded6'), .1, .35, h.base, h.height, 0, .4, h.mid))

# Northwest end -------------------------------------------------------------------------


def blue(h):
    # 29325: striped sheet roof, open lean-to and a sloping block wall.
    f = h.f
    shed(h, 0, 5.5, -3, .5, 2.9, 2.6, 'a0a2a0', '7a6a58', 3)
    wall(fences, [f.at(5.6, 0, 1.8)[:2], f.at(5.6, 0, -2.5)[:2]], scene.walk_y, lambda t: .4+.8*t,
         Z('6e6c66', 'block'), .2, sink=1.0)


house('29325', 'Casa azul con techo a franjas', [2.7], '4c7aa6', ('s', 'a4a6a6', .8, .4),
      'd 6.2 1.0; w 8.6 1.6; w 2.0 1.5', notch=[(0, 5.5, -3, 5)], back=1.0, nocap=True, stripes='7a3a34',
      bars='c8b890', door='6a4a3a', sides={'L': ('4c7aa6', 'w 2 1.2')}, extra=blue)

house('17508', 'Casa oculta tras la vegetación', [2.7], 'c4bca8', ('g', '8a8a84', .8, .3),
      'w 1.2 1.3; d 3.6 1.0', lift=-.5, bars='4a4a48', door='6a5a4a')

house('27504', 'Casa pequeña entre plantas', [2.6], 'a8a090', ('s', '7e6e66', .5, .3),
      'w .7 1.3; d 3.4 .95', bars='5a4a40', door='5a4a3a')


def stand(h):
    # 27497: caged water tank on a concrete stand at the right end, carport on the left.
    f, W = h.f, h.W
    a, b, y = W-2.6, W-.2, 2.9
    for u in (a, b-.35):
        for d in (-2.6, -.6):
            f.box(C('a8a69e'), u, u+.35, h.base, y, d, d+.35, h.core, True)
    f.box(C('a8a69e'), a-.1, b+.1, y, y+.2, -2.7, -.15, h.core, True)
    f.box(C('dcdcd4'), a+.5, b-.5, y+.25, y+1.45, -2.0, -.9, h.core, True)
    for i in range(6):
        u = a+.5+(b-a-1.0)*i/5
        f.box(M('6a6c6e'), u-.02, u+.02, y+.2, y+1.5, -2.03, -.87, h.near, True)
    for j in range(5):
        yy = y+.3+j*.27
        f.box(M('6a6c6e'), a+.47, b-.47, yy, yy+.03, -2.03, -.87, h.near, True)
    shed(h, 0, 3.2, -4, .3, 2.8, 2.6, 'b8b8b4', '8a8c8a', 2)
    f.box(M('e8e8e4'), 3.2, 9.3, h.height-.15, h.height+.05, .3, .36, h.mid, True)


house('27497', 'Casa blanca con tanque', [2.8], 'e8e6e0', ('s', 'b8b8b4', .4, .35),
      'g 4.2 1.4 1.1 1.1; v 6.4 .5 1.9 .35; v 7.6 .3 1.9 .35; d 1.2 1.0', notch=[(0, 3.2, -4, 5), (9.3, 14, -20, 5)], roofs=[(-30, 9.3, -200, 5)],
      back=.5, nocap=True, grid='3a3c3e', glass='6a7074', extra=stand)

assert {p.name.split(' · ')[-1] for p in scene.parts if p.collection == 'Edificios'} == set(scene.plan['refs'])

if __name__ == '__main__':
    scene.build('22 houses on both sides of Avenida 4ta in Arnulfo Arias, each with its own roof, front, porch '
                'and fence after open street photos. Heights are estimates.')
