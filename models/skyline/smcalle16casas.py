# SPDX-License-Identifier: GPL-3.0-or-later
"""Monte Oscuro · Houses on the north side of Calle 16, with the church and the window workshop.

Mapped (OpenStreetMap): the 23 building outlines, their tagged storeys, the centre line of
Calle 16 that every front faces, the church's south-east part w1390207907 and the fence
w1351207538 beside the pink house.
Observed (Mapillary, January 2024): for each building its own storeys, roof form and colour,
wall paint, openings, grilles, porch or carport, and the front wall, fence or gate. The peach
church has a taller west block, a stepped parapet with a blank blue panel, a recessed entrance
reached by a railed flight and three arched windows under a tiled canopy. The workshop stands under a tall
open gable behind a white wall. w1351207509 shows two storeys with a glazed upper floor.
Estimated: every height, width, recess depth, fence position and colour, the depth of carports
and porches inside the outlines, and the fronts hidden by trees. Unseen sides stay plain.
Signs are blank panels. No lettering, logos, vehicles or water tanks (none was seen).
"""
from math import ceil, cos, dist, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, union_all  # noqa: E402
from shapely.geometry.polygon import orient  # noqa: E402

from miguelito_kit import (Front, HillScene, House, beam, cap, grille, grille_fence, mesh_fence,  # noqa: E402
                           polygons, prism, rail, roof, shade, stairs, wall)

scene = HillScene(__file__, 1617)
STREET = scene.line('w623142754')
REF = {r[-5:]: r for r in scene.plan['refs']}
fences = scene.part('Cercas', 'Mid Muros y cercas de frente')
bars_near = scene.part('Cercas', 'Near Rejas y mallas')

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


def steps(f, u, w, lift, color, part, d=0):
    """Flight in front of a raised floor, from the ground up to it."""
    if lift < .12:
        return
    run = max(.3, round(lift/.17)*.3)
    p, q = f.at(u, 0, d+run)[:2], f.at(u, 0, d)[:2]
    stairs(part, p, q, min(f.floor, scene.walk_y(*p)), f.floor+lift, w, C(color), ground=scene.ground)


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


def shed_over(part, color, shape, f, y, grad, wallc, under, eave=.5, cut=None):
    """Single slope that follows an irregular outline, rising toward the back."""
    H = lambda x, z: y+grad*-local(f, (x, z))[1]
    out = shape.buffer(eave, join_style='mitre')
    if cut is not None:
        out = biggest(out.difference(cut))
    cap(part, color, out, lambda x, z: H(x, z)+.08)
    cap(part, under, out, H, down=True)
    for e in ring(f, out, part):
        a, b = e.at(e.width, 0)[:2], e.p
        part.face(under, (*a, H(*a)), (*b, H(*b)), (*b, H(*b)+.08), (*a, H(*a)+.08))
    for e in ring(f, shape, part):
        a, b = e.at(e.width, 0)[:2], e.p
        if max(H(*a), H(*b)) > y+.02:
            part.face(wallc, (*a, y-.01), (*b, y-.01), (*b, max(y, H(*b))+.02), (*a, max(y, H(*a))+.02))


def ramp(part, color, p, q, w, y0, y1, lo):
    a = ((q[0]-p[0])/dist(p, q), (q[1]-p[1])/dist(p, q))
    L = dist(p, q)
    s = (-a[1]*w/2, a[0]*w/2)
    shape = Polygon([(p[0]+s[0], p[1]+s[1]), (q[0]+s[0], q[1]+s[1]), (q[0]-s[0], q[1]-s[1]), (p[0]-s[0], p[1]-s[1])])
    prism(part, color, shape, lo, lambda x, z: y0+(y1-y0)*max(0, min(1, ((x-p[0])*a[0]+(z-p[1])*a[1])/L)))
    return s


# Front fences -----------------------------------------------------------------
def lot_line(f, u, off):
    """Point in front of u at `off` metres from the centre line, never nearer than 6.2 m."""
    x, z, _ = f.at(u, 0)
    q = STREET.interpolate(STREET.project(Point(x, z)))
    dd = dist((x, z), (q.x, q.y))
    off = max(6.2, off)
    return q.x+(x-q.x)/dd*off, q.y+(z-q.y)/dd*off


def fence(f, off, spec, wallc='b5b0a5', metal='8a8f8c', back=None):
    """spec items 'kind u0 u1 h'. m mesh, c mesh on kerb, G mesh gate, r bars, w wall, b breeze wall, g barred gate, p pipe, l low wall+bars, s sheet gate."""
    ends = []
    for item in spec.split(';'):
        k, *v = item.split()
        u0, u1, h = map(float, v)
        p, q = lot_line(f, u0, off), lot_line(f, u1, off)
        ends += [(u0, p), (u1, q)]
        run(k, [p, q], h, wallc, metal)
    for side, k, h in back or []:
        u, p = min(ends) if side == 'L' else max(ends)
        run(k, [p, f.at(u, 0, -.3)[:2]], h, wallc, metal)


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


# Table-driven house -------------------------------------------------------------
def house(key, name, levels, wallc, rf, ops='', inset=0, lift=0, **st):
    """One building. inset: depth of the porch or carport kept inside the outline."""
    ref = REF[key]
    h = House(scene, ref, name, levels, C(wallc), toward=STREET)
    f = h.edges[h.main]
    st['mid'] = h.mid
    W, top = f.width, h.height+lift
    kind, rcol, rise = rf[:3]
    eave = rf[3] if len(rf) > 3 else .4
    shape = h.shape
    body_shape = st.get('body', shape)
    if 'push' in st:  # front measured nearer the street than the mapped outline
        body_shape = orient(biggest(shape.union(rect(f, 0, W, -1, st['push'])).simplify(.02)), 1)
        f = plane(f, st['push'])
    depth = max(-local(f, p)[1] for p in shape.exterior.coords)
    # Wall plane of the enclosed body.
    cut = rect(f, -30, W+30, -inset, 30) if inset else Polygon()
    if 'notch' in st:
        cut = union_all([cut, *[n if isinstance(n, Polygon) else rect(f, *n) for n in st['notch']]])
    body = biggest(body_shape.difference(cut)) if not cut.is_empty else body_shape
    open_ = body_shape.difference(body)
    inner = plane(f, -inset, dy=lift)
    # Raised rear block where the slope would bury a deep house.
    rear_rise = max(scene.ground(*p) for p in shape.exterior.coords)-h.floor
    split = None
    if rear_rise > .7 and depth > 17 and len(levels) == 1 and not st.get('whole'):
        split = -max(inset+6, depth*.5)
        front_body = biggest(body.intersection(rect(f, -30, W+30, split, 30)))
        rear = biggest(body.difference(rect(f, -30, W+30, split, 30)))
        up = min(1.4, rear_rise-.2)
        for e in ring(f, rear):
            e.wall(h.wall, 0, e.width, h.base, top+up)
        cover(h.core, rear, f, h.floor+top+up, 's' if kind in 'sS' else kind, rcol, rise*.8, .3, h.wall)
        body = front_body
    sides = st.get('sides', {})
    for e in ring(f, body):
        facing = e.n[0]*f.n[0]+e.n[1]*f.n[1]
        mid_u, mid_d = local(f, e.at(e.width/2, 0))
        if facing > .9 and (abs(mid_d+inset) < .3 or 'notch' in st and mid_d > -6):
            a, _ = local(f, e.p)
            g = Front(h.core, h.near, e.at(e.width, 0)[:2], e.p, f.floor+lift)
            shifted = ';'.join(' '.join([t[0], f'{float(t[1])-a:.2f}', *t[2:]]) for t in (s.split() for s in ops.split(';'))
                               if t and a-.1 <= float(t[1]) < a+g.width-.3)
            facade(g, C(st['back']) if 'back' in st else h.wall, shifted, h.base-lift, h.height, st)
            if st.get('dado'):
                c, hh = st['dado']
                dado(g, C(c), h.base-lift, hh, parse(shifted, g.width, h.height))
            continue
        cross = e.n[0]*f.a[0]+e.n[1]*f.a[1]
        side = 'E' if cross > .9 else 'W' if cross < -.9 else 'S' if facing > .9 else 'N'
        col, spec = sides.get(side, (wallc, ''))
        col = col if isinstance(col, tuple) else C(col)
        if spec and e.width > 4:
            facade(e, col, spec, h.base, top, st)
        else:
            e.wall(col, 0, e.width, h.base, top)
    # Floor of the open part: the street floor leaves the outline empty.
    if open_.area > .2:
        fc, pc = st.get('floor', 'a29e94'), st.get('plinth', shade(wallc, .85))
        pc = pc if isinstance(pc, tuple) else C(pc)
        if lift > .05 and 'low' in st:  # part of the porch stays at ground level
            low = rect(f, st['low'], W+30, -30, 30)
            prism(h.core, pc, open_.difference(low), h.floor+h.base, h.floor+lift, top=Z(fc, 'slab'))
            prism(h.core, C('8f897c'), open_.intersection(low), h.floor+h.base, lambda x, z: scene.walk_y(x, z)+.01,
                  top=Z(fc, 'slab'))
        elif lift > .05:
            prism(h.core, pc, open_, h.floor+h.base, h.floor+lift, top=Z(fc, 'slab'))
        elif 'push' not in st:
            prism(h.core, C('8f897c'), open_, h.floor+h.base, lambda x, z: scene.walk_y(x, z)+.01, top=Z(fc, 'slab'))
        if not st.get('nocap'):
            cap(h.core, C(st.get('ceil', '8a847a')), open_, h.floor+top-.02, down=True)
    rshape = st.get('rshape', body_shape)
    if split is not None:
        rshape = biggest(rshape.intersection(rect(f, -30, W+30, split, 30)))
    gable = st.get('gable', wallc)
    gable = gable if isinstance(gable, tuple) else C(gable)
    if kind != 'n':
        if kind in 'gsSx' and not st.get('nocap'):
            cap(h.core, C('8e8a82'), body, h.floor+top-.01)
        h.top = cover(h.core, rshape, f, h.floor+top, kind, rcol, rise, eave, gable, st.get('under', '6f6a60'))
    o = plane(f, 0, dy=lift)  # outer plane at the raised floor
    if 'screen' in st:
        sc, spec, *rest = st['screen']
        a, b = rest[:2] if rest else (0, W)
        facade(o, C(sc), spec, -lift+h.base if lift < .05 else 0, h.height, st, thick=.22, u0=a, u1=b)
    if 'cols' in st:
        us, c, w, *kw = st['cols']
        for u in us:
            u = min(W-w/2, max(w/2, W*u))
            columns(o, [u], -lift-.9 if lift < .05 or u > st.get('low', 99)-w else 0, h.height, c, h.mid, w,
                    **(kw[0] if kw else {}))
        if w >= .16 or st.get('beam'):
            o.box(C(st.get('beam', c)), 0, W, h.height-.25, h.height, -.28, -.02, h.mid, True)
    for k, a, b, c, *hh in st.get('par', []):
        parapet(o, k, a, min(b, W), 0, c, h.mid, *hh)
    for a, b, y0, y1, c, *dd in st.get('cagef', []):
        d = dd[0] if dd else -.1
        o.box(M(c), a, b, y1-.06, y1, d-.04, d+.04, h.mid, True)
        o.box(M(c), a, b, y0, y0+.06, d-.04, d+.04, h.mid, True)
        n = max(1, round((b-a)/3))
        for i in range(n+1):
            u = a+(b-a-.08)*i/n
            o.box(M(c), u, u+.08, y0, y1, d-.04, d+.04, h.mid, True)
        grille(o, a, b, y0, y1, d, M(c), st.get('pitch', .16))
        if st.get('dense'):
            grille(o, a+.03, b, y0, y1, d+.01, M(c), st.get('pitch', .16))
        if st.get('kick'):
            o.box(M(shade(c, .8)), a, b, y0, y0+st['kick'], d-.02, d+.02, h.mid, True)
    for u, w in st.get('steps', []):
        steps(f, u, w, lift, st.get('stepc', 'a8a498'), h.mid)
    if 'fence' in st:
        fence(f, *st['fence'])
    h.f, h.o, h.inner, h.W, h.st, h.lift, h.depth = f, o, inner, W, st, lift, depth
    if 'extra' in st:
        st['extra'](h)
    return h


def dado(f, color, lo, hi, ops):
    cuts = sorted((a, b) for _, a, b, y0, _ in ops if y0 < hi)
    u = 0
    for a, b in cuts+[(f.width, f.width)]:
        if a-u > .05:
            f.quad(color, u, a, lo, hi, .012)
        u = max(u, b)


def footprint(key):
    """Temporary frame of a house before it is built."""
    shape = orient(Polygon(scene.data[REF[key]]['points']), 1)
    pts = list(shape.exterior.coords)[:-1]
    es = [Front(None, None, p, q, 0) for p, q in zip(pts, pts[1:]+pts[:1])]
    return shape, max((e for e in es if e.n[1] > .6), key=lambda e: e.width)


# Church -------------------------------------------------------------------------
def church():
    peach = 'e0a06c'
    col, dim = C(peach), C('b97c52')
    h = House(scene, REF['07906'], 'Iglesia de Calle 16', [4.4], col, toward=STREET)
    f = h.edges[h.main]
    st = dict(mid=h.mid, frame='f0eee8', bars=None, trim='c4845a', glass='26333c', pane=1.2, mull=.07)
    lift, eave, high = .9, 4.5, 5.7
    # West block with the taller roof, recessed entrance, long east wing.
    west = biggest(h.shape.intersection(rect(f, -20, 0, -8.5, 10)))
    entry = rect(f, 0, 4.4, -2.0, 5)
    hall = biggest(h.shape.difference(rect(f, -20, 0, -8.5, 10)).difference(entry))
    porch_ = h.shape.intersection(entry)
    for e in ring(f, west):
        g = Front(h.core, h.near, e.at(e.width, 0)[:2], e.p, f.floor+lift)
        face = e.n[0]*f.n[0]+e.n[1]*f.n[1]
        spec = 'a 1.35 1.05 1.1 2.5; a 3.05 1.05 1.1 2.5' if face > .9 else ''
        facade(g, col, spec, h.base-lift, high, st)
        if face > .9:
            g.box(C('c98a5c'), .2, g.width-.2, 4.2, 4.4, 0, .06, h.mid)
    for e in ring(f, hall):
        g = Front(h.core, h.near, e.at(e.width, 0)[:2], e.p, f.floor+lift)
        face = e.n[0]*f.n[0]+e.n[1]*f.n[1]
        u, d = local(f, e.at(e.width/2, 0))
        spec, c = '', col
        if face > .9 and d > -1:
            spec = 'v .9 1.0 2.75 .45; v 2.3 1.0 2.75 .45; a 3.9 1.05 1.6 1.7; a 5.5 1.05 1.6 1.7; a 7.1 1.05 1.6 1.7'
            for a in (.9, 2.3):
                g.box(C('c4845a'), a-.08, a+1.08, 2.67, 2.75, 0, .06, h.mid)
                g.quad(C('c4845a'), a-.08, a+1.08, 3.2, 3.28, .02, h.mid)
        elif face > .9 and d > -3:
            spec, c = 'k .6 1.7 0 2.5; a 2.75 1.2 .4 2.2', dim
        elif e.width < 2.5 and u < 5 and d > -2.5:
            c = dim
        elif e.n[0] > .9 and e.width > 10:
            spec = 'a 1.5 1.05 1.6 1.7'
        facade(g, c, spec, h.base-lift, eave, st)
    prism(h.core, C(shade(peach, .9)), porch_, h.floor+h.base, h.floor+lift, top=Z('b8a48c', 'slab'))
    # Roofs: a low slope over the hall, a raised roof behind the parapet and over the west block.
    Y = h.floor+lift
    # The hall eave stops behind the stepped parapet.
    shed_over(h.core, Z('a8a6a0'), biggest(h.shape.difference(rect(f, -20, 0, -8.5, 10))), f, Y+eave, .04, col, C('8a6a54'), .6,
              cut=rect(f, -1.2, 5.0, -.65, 5))
    cap(h.core, col, rect(f, 4.4, 5.0, -.5, 0), Y+eave)
    up = rect(f, -1.0, 6.0, -14, -2.5)
    cover(h.core, up, f, Y+eave+1.8, 'g', 'a09e98', .9, .6, col, '6a5040')
    prism(h.core, col, up, Y+eave-.1, Y+eave+1.8)
    cover(h.core, rect(f, -5.5, 0, -8.5, 3.0), f, Y+high, 'S', '8f8d88', .8, 1.0, col, '5e4636')
    w = plane(f, 3.0, -5.5, 0, dy=lift)
    for u in (.4, 1.9, 3.6, 5.1):
        beam(h.near, C('7a5a44'), w.at(u, high+.72, -.1), w.at(u, high+.8, .95), .1, .14)
    # Stepped parapet over the entrance with a blank blue panel.
    o = plane(f, -.5, dy=lift)
    o.box(col, -1.2, 5.0, eave-.1, 5.9, -.3, 0, back=True)
    o.box(col, 1.2, 4.4, 5.9, 7.3, -.3, 0, back=True)
    o.box(col, 0, 4.4, 3.6, eave, -.3, 0, back=True)
    sign(o, -.6, 3.6, 4.75, 5.75, '2a78c8', h.mid, edge='f0f0ec')
    o.quad(C('f0f0ec'), 1.2, 1.8, 4.9, 5.6, .1, h.near)
    # Tiled canopy across entrance and wing.
    c = plane(f, 0, dy=lift)
    tiles(c, 0, 14.3, 1.4, 3.5, 'b8684a', .45)
    cap(h.core, C('7a5a44'), porch_, Y+3.9, down=True)
    for u in (1.2, 3.4, 6.0, 9.5, 12.8):
        beam(h.near, C('7a5a44'), c.at(u, 3.3 if u > 4 else 3.5), c.at(u, 3.45, 1.2), .08)
    # One railed flight rising straight from the forecourt to the door.
    p, q = f.at(1.45, 0, 2.6)[:2], f.at(1.45, 0, 0)[:2]
    y0 = min(h.floor, scene.walk_y(*p))
    stairs(h.mid, p, q, y0, Y, 1.6, C(shade(peach, .95)), ground=scene.ground, rails=M('7a4a30'), near=h.near)
    for u in (.7, 2.2):
        beam(h.near, M('7a4a30'), f.at(u, y0-h.floor+.55, 2.6), f.at(u, lift+.55, 0), .04)
    # Low wall on the east edge of the forecourt.
    a = f.at(f.width, 0)[:2]
    wall(fences, [a, (a[0]-.3, a[1]+6.5)], scene.walk_y, lambda t: 1.1-.4*t, col, .2, sink=1.0)
    return h


church()


# Houses west of Calle 2 -----------------------------------------------------------
def terrace(h):
    # 07912: stair with balustrade in the middle bay; the red handrail belongs to the street scene.
    for s in (-.8, .8):
        beam(h.mid, C('e4e0d4'), h.f.at(5.9+s, .9, 2.4), h.f.at(5.9+s, h.lift+.9, 0), .14, .2)
        for i in range(6):
            t = (i+.5)/6
            y = h.lift*t
            h.f.box(C('e4e0d4'), 5.9+s-.04, 5.9+s+.04, y, y+.85, 2.4*(1-t)-.04, 2.4*(1-t)+.04, h.near, True)
    g = Front(h.core, h.near, h.f.at(.1, 0)[:2], h.f.at(.1, 0, -3.6)[:2], h.f.floor+h.lift)
    balustrade(g, .2, 3.5, 0, 'e6e2d8', h.mid, d=0)


house('07912', 'Casa con terraza de balaustrada', [3.0], 'c8bca6', ('g', '5e524a', 1.2, .8),
      'w 1.0 1.6; w 3.2 1.2; d 5.4 1.0; w 7.6 1.6; w 9.8 1.2', inset=3.6, lift=1.4, back='9a8c78', under='4e443a',
      cols=([.02, .34, .66, .98], 'e6e2d8', .3, dict(cap_=True, brace='e6e2d8')),
      par=[('bal', .3, 5.0, 'e6e2d8'), ('bal', 6.8, 11.5, 'e6e2d8')], plinth='ddd8cc', floor='a89e8c',
      steps=[(5.9, 1.6)], stepc='cfc9bc', gable='6a5c4e', ceil='4e443a', bars='3a3a38', extra=terrace)


def corner(h):
    # 55770: counter of the food stall, dark front of the barber shop, breeze-block porch between.
    f, W = h.f, h.W
    f.box(C('e8e4da'), .1, 4.5, -.9, 1.05, 0, .45, h.mid)
    f.box(C('f2f0ea'), 0, 4.6, 1.05, 1.14, 0, .6, h.mid)
    f.quad(C('a8403a'), .5, 3.6, .72, .9, .46, h.near)
    f.quad(C('b8a070'), .1, 4.5, -.2, .3, .46, h.mid)
    f.quad(C('26272a'), 7.6, W, h.base, h.height, .02)
    f.quad(C('e4e1d8'), 7.7, 9.0, 1.0, 1.9, .03, h.mid)
    f.quad(C('e4e1d8'), 8.4, 10.4, .7, 1.05, .03, h.mid)
    f.shape(C('d8d4c8'), [(9.6+.6*cos(pi*2*i/12), 1.5-.6*sin(pi*2*i/12)) for i in range(12)], .04, h.mid)
    f.shape(C('26272a'), [(9.6+.52*cos(pi*2*i/12), 1.5-.52*sin(pi*2*i/12)) for i in range(12)], .05, h.mid)
    f.window(10.5, W-.3, 1.0, 2.3, d=.2, cols=2, frame=M('eeeeea'))
    f.recess(C('26272a'), 10.5, W-.3, 1.0, 2.3, .02, .2, h.mid)
    grille(f, 10.5, W-.3, 1.0, 2.3, .22, M('eeeeea'), .25)
    for y in (1.3, 1.95):
        f.quad(M('eeeeea'), 10.5, W-.3, y, y+.03, .225, h.near)
    f.wedge(Z('5f5a54'), 4.5, 7.7, 3.0, 2.75, -2.2, .5, .06)
    for u in (4.8, 7.4):
        f.box(C('4a3a2e'), u-.06, u+.06, -.9, 2.75, .2, .32, h.mid, True)
    f.box(C('8a847a'), 4.6, 7.6, -.9, .35, -2.2, -.9, h.mid)
    f.box(C('cfcac0'), 4.7, 6.3, .35, .7, -1.2, -1.0, h.mid, True)
    breeze(f, 4.7, 6.3, .7, 1.6, 'd8d4ca', -1.05, .25, part=h.mid)
    steps(f, 6.95, 1.2, .35, '9a958a', h.mid, -.9)
    rafters(f, .4, 4.2, h.height+.05, '4a3a2e', .6, 1.3)
    # Open porch on the west side behind a breeze-block parapet.
    g = Front(h.core, h.near, *WEST, f.floor)
    prism(h.core, C('9a968c'), WESTCUT.intersection(h.shape), h.floor+h.base, h.floor+.3, top=Z('8a847a', 'slab'))
    parapet(g, 'breeze', .2, 7.8, .3, 'cfcac0', h.mid, 1.0)
    columns(g, [.12, 2.7, 5.3, 7.88], .3, h.height, 'cfcac0', h.mid, .22, -.12)
    g.box(C('cfcac0'), 0, 8, h.height-.25, h.height, -.24, 0, h.mid, True)
    g.quad(C('6e6a62'), 0, 8, .3, h.height, -2.48)
    for a, b, y0, y1 in ((1.0, 2.6, 1.3, 2.4), (3.5, 4.5, .3, 2.4), (5.4, 7.0, 1.3, 2.4)):
        g.quad(DARK if y0 < 1 else GLASS, a, b, y0, y1, -2.46, h.mid)
        grille(g, a, b, y0, y1, -2.43, M('b8bcba'), .2)


shape, fr = footprint('55770')
back = min(shape.exterior.coords, key=lambda p: local(fr, p)[0])
WEST = (fr.p, (fr.p[0]+(back[0]-fr.p[0])*8/dist(fr.p, back), fr.p[1]+(back[1]-fr.p[1])*8/dist(fr.p, back)))
WESTCUT = rect(Front(None, None, *WEST, 0), 0, 8, -2.5, 2)
house('55770', 'Casa esquinera con dos locales', [3.0], '9aa6aa', ('s', '6e665e', .7, .6),
      'w .5 2.4 1.2 1.2; d 6.4 1.0 .35 2.1; w 5.0 1.0 1.3 1.1', notch=[(4.6, 7.6, -2.2, 5), WESTCUT], push=5.0, ceil='4a443c',
      sides={'E': ('8fb8d6', ''), 'W': ('b0aca2', '')}, bars='b8bcba', extra=corner)

house('55769', 'Casa azul', [3.0], '3a8ee0', ('x', '7c7a76', .8, .8),
      'w 2.0 .8 1.0 1.25; d 2.95 1.0 0 2.25; w 5.2 1.5 1.0 1.25; w 8.2 .7 1.0 1.25', lift=.5,
      trim='f2f2ee', bars='f2f2ee', frame='f2f2ee', door='e8e6e0', steps=[(3.45, 1.3)],
      sides={'W': ('3a8ee0', 'w 3 1.2 1.5 1.2')},
      fence=(7.0, 'c 0 3.3 1.9; G 3.3 6.4 1.9; c 6.4 10 1.9', 'a9a59c', 'a4a8a6', [('L', 'm', 1.8)]))


def billboard(h):
    # 55768: yellow wall carrying a large blank panel at the front of the lot.
    p, q = lot_line(h.f, -2.2, 6.6), lot_line(h.f, 3.0, 6.6)
    g = Front(fences, bars_near, q, p, scene.walk_y(*p))
    g.box(C('d8c27a'), 0, g.width, -1, 1.3, -.12, .12, back=True)
    sign(g, -.1, g.width+.1, 1.2, 4.2, 'ecd23a', fences, -.04, 'c9b040')
    for u in (.8, g.width-.8):
        g.box(M('6f7376'), u-.05, u+.05, -1, 4.0, -.2, -.1, back=True)


house('55768', 'Casa con portal y plantas', [2.9], 'c9bfa8', ('g', '6f5a4c', 1.1, .5),
      'w 1.2 1.8; d 4.2 1.0; k 6.2 2.2 .9 1.3', inset=2.8, lift=.3,
      cols=([.03, .5, .97], 'b3a892', .25), par=[('wall', .2, 3.8, 'b8ae98', .8), ('wall', 5.6, 9.5, 'b8ae98', .8)],
      gable='b9ae98', steps=[(4.7, 1.4)], back='9a907c', fence=(6.6, 'm 3.0 6.6 1.7; G 6.6 9.5 1.7'), extra=billboard)

house('55763', 'Casa con frente de piedra', [2.9], 'a89a86', ('x', '7a7c7a', .8, .5),
      'w .8 1.3 1.0 1.2; D 2.8 1.1 0 2.2; w 5.2 1.8 1.0 1.2', lift=.3, door='3c3a36', bars='2a2a2a',
      sides={'S': ('a89a86', '')}, steps=[(3.35, 1.4)],
      fence=(6.6, 'G 1.2 4.8 1.8; m 4.8 9.2 1.8'),
      extra=lambda h: [h.inner.quad(Z('9a8670', 'stone'), a, b, y0, y1, .015, h.mid) for a, b, y0, y1 in
                       ((0, .8, -.5, 2.9), (2.1, 2.8, -.5, 2.9), (3.9, 5.2, -.5, 2.9), (7.0, h.W, -.5, 2.9),
                        (.8, 2.1, -.5, 1.0), (5.2, 7.0, -.5, 1.0), (.8, 2.1, 2.2, 2.9), (2.8, 3.9, 2.2, 2.9), (5.2, 7.0, 2.2, 2.9))])

house('55762', 'Casa blanca con balaustrada', [3.0], 'dfe2e4', ('x', '8e9294', .8, .5),
      'w 1.2 1.5; w 3.6 1.4; d 5.8 1.0; k 7.2 1.8 .6 1.8', inset=2.6, lift=.7,
      cols=([.03, .5, .97], 'eceeee', .22), par=[('bal', .2, 5.2, 'eeeeec'), ('bal', 7.0, 9.3, 'eeeeec')],
      plinth='c9ccce', bars='e8e8e8', steps=[(6.2, 1.4)],
      back='a8acae', fence=(6.6, 'm 0 5.4 1.7; G 5.4 8.4 1.7; m 8.4 9.6 1.7'))


def carport(h):
    # 55764: deep open carport under one gable, cream half wall and maroon bars.
    f, W = h.f, h.W
    for u in (0, W-.15):
        f.box(C('8e8c86'), u, u+.15, h.base, h.height, -9, -1, h.core, True)
    f.box(C('e8e0c4'), 0, 3.6, -.9, 1.1, -.95, -.75, h.core, True)
    f.box(C('d9d6cc'), 0, W, h.height-.45, h.height, -.95, -.75, h.core, True)
    f.box(C('d9d6cc'), W-.2, W, -.9, h.height, -.95, -.75, h.core, True)
    # West lean-to over the side path.
    f.wedge(Z('7a7c7a'), -3.2, 0, 2.9, 2.7, -6, -.6, .06, h.mid)
    f.box(M('6a4038'), -3.1, -3.0, -.9, 2.7, -.9, -.8, h.mid, True)
    # Red sheet panels on the east side.
    f.box(M('8a4038'), W, W+.06, 0, 2.6, -6.5, -1.5, h.mid, True)
    for i in range(5):
        beam(h.near, M('3e4042'), f.at(.2, h.height-.3, -1.5-i*1.6), f.at(W-.2, h.height-.3, -1.5-i*1.6), .08)


shape, fr = footprint('55764')
house('55764', 'Casa con cochera techada', [3.3], 'd6d4cc', ('g', 'a3a6a6', 1.3, .7),
      'w 1.2 1.6; d 4.2 1.0; w 6.2 1.6', inset=9, nocap=True, gable='dcdad2', under='6a6c6c', floor='7a766c', back='5e5c58',
      rshape=biggest(shape.intersection(rect(fr, -5, 20, -40, -.85))),
      cagef=[(.05, 3.6, 1.1, 2.85, '5e302c', -.85), (3.6, 9.25, 0, 2.85, '5e302c', -.85)], pitch=.15, dense=True,
      bars='5e302c', extra=carport)

house('55765', 'Casa bajo el árbol', [2.9], 'a8a596', ('x', '6c6a64', .7, .5),
      'w 1.0 1.5; d 3.6 1.0; w 5.8 1.8', inset=2.5, cols=([.03, .5, .97], '5a5c5a', .1), beam='8a887c', back='6e6c62', ceil='4a4844',
      fence=(7.5, 'g .3 3.3 2.2; r 3.3 5.0 2.0', 'a8a596', '2e2e2c'))


def ochre(h):
    o = h.o
    for i in range(14):
        u, y = .4+(i*1.37) % 6.2, .15+(i*.29) % .6
        o.quad(C('e8dcc0'), u, u+.14, y, y+.12, .012, h.near)
    o.quad(G('4e7a78'), 8.3, 9.2, 1.1, 2.4, -.2, h.mid)
    grille(o, 8.3, 9.2, 1.1, 2.4, .03, M('2a2622'), .13)


house('55766', 'Casa ocre con ventana octogonal', [2.9], 'c99a5e', ('g', '7c6e62', .8, .5),
      'w .9 .95; w 2.9 .95; k 4.8 1.6 .5 1.9; k 6.9 1.0 0 2.3; w 8.2 .9', inset=1.8, lift=.5, back='8a6a44', ceil='5a4a3a',
      screen=('c99a5e', 'w .9 .95 .95 1.4; w 2.9 .95 .95 1.4; o 4.6 1.9 .5 2.0; A 6.9 1.05 0 2.4; b 8.3 .9 .3 .7; O 8.3 .9 1.1 1.3'),
      cage='3a3028', pitch=.22, bars='3a3632', block='c99a5e', plinth='b98c55', steps=[(7.4, 1.4)], stepc='c4a078', extra=ochre)


def white(h):
    f, W = h.f, h.W
    rafters(f, .5, W-.5, h.height+.1, 'd8d6d0', .5, 2.2)
    sign(f, 9.6, 11.4, 2.0, 2.6, 'e8e8e4', h.mid, .02, '55585a')
    f.quad(C('cfcdc6'), 0, W, h.base, .9, .012)


house('55767', 'Casa blanca esquinera', [3.1], 'e6e4de', ('g', '8a8c88', 1.0, .6),
      'l 3.2 1.7 1.45 1.15; l 6.3 1.7 1.45 1.15; k 9.7 1.6 .9 1.1; k 11.7 1.5 .9 1.6', slat='4e5558',
      sides={'E': ('e2e0da', 'l 2.5 1.4 1.5 1.0; l 7 1.4 1.5 1.0')}, extra=white)


# Houses east of Calle 2 -------------------------------------------------------------
def grey(h):
    # 07503: long open carport, low grey wall along Calle 2 and a yellow wall at the back.
    f, W = h.f, h.W
    f.box(C('8e8c86'), 0, .18, -.9, 1.3, -12, -3, h.mid, True)
    f.box(C('c9c2a8'), -.9, .2, -.9, 1.6, -3.2, -3.0, h.mid, True)
    f.box(C('c9c2a8'), W-.2, W+1.0, -.9, 1.5, -3.2, -3.0, h.mid, True)
    f.box(C('d8b030'), .2, W-.2, -.9, 1.2, -7.2, -7.0, h.mid, True)
    f.box(C('d8b030'), W-.24, W-.18, -.9, 1.1, -7.2, -3.2, h.mid, True)
    f.box(C('8e8c86'), W-.18, W, -.9, 1.2, -12, -3, h.mid, True)
    for d in (-4, -8):
        for u in (.1, W-.1):
            f.box(M('b8bab6'), u-.05, u+.05, -.9, h.height, d-.05, d+.05, h.mid, True)


house('07503', 'Casa gris con cochera larga', [2.8], '9a9a96', ('s', '8e8e8a', .6, .3),
      'd 1.0 1.0; w 3.0 2.0', inset=12, nocap=True, under='5a5a56', floor='7a746a', back='5e5e5a',
      cols=([.02, .98], 'b8bab6', .1), bars='d0d0cc', extra=grey)


def brick(h):
    f, W = h.f, h.W
    B = Z('a06a50', 'brick')
    for u in (0, W-.55):
        f.box(B, u, u+.55, -.9, h.height, -.55, 0, h.core, True)
    f.box(B, 0, W, h.height-.3, h.height, -.4, 0, h.core, True)
    f.box(M('3e4042'), .55, W*.62, -.3, .85, -.25, -.2, h.mid, True)
    grille(f, .55, W-.55, .85, h.height-.3, -.22, M('26282a'), .16)
    grille(f, W*.62, W-.55, 0, .85, -.22, M('26282a'), .16)
    for i in range(1, 4):
        f.box(M('26282a'), i*W/4, i*W/4+.07, 0, h.height-.3, -.26, -.18, h.mid, True)
    f.box(M('26282a'), .55, W-.55, .85, .91, -.26, -.18, h.mid, True)
    tiles(f, -.15, W+.15, 1.0, h.height-.3, 'b06a4a', .35)
    # Blue wall with white pierced blocks east of the carport, split by a bar gate.
    at = lambda u: f.at(W+u, 0, -1.5)[:2]
    run('b', [at(.2), at(7.2)], 1.9, '78b4e4', IRON)
    run('g', [at(7.2), at(11.7)], 1.9, '78b4e4', 'b4b8b6')
    run('b', [at(11.7), at(17.7)], 1.9, '78b4e4', IRON)


house('07502', 'Casa con cochera de ladrillo', [3.0], 'b98a6a', ('g', Z('a8603f', 'teja'), .9, .4),
      'w 1.2 1.8; d 4.2 1.0; w 6.2 1.8', inset=8, gable=Z('a06a50', 'brick'), ceil='3a3632', floor='8a867c',
      back='5a4a40', extra=brick)


def shop(h):
    f, W = h.f, h.W
    sign(f, 1.6, 4.6, 1.95, 2.5, 'e8e8e0', h.mid, -.1, '3a6a4a')
    f.box(C('e2e0d8'), -1.7, -.2, -.9, 2.6, -3.9, -3.7, h.mid, True)
    f.box(C('cfcac0'), 5.5, 7.5, -.9, 1.0, -2.6, -2.0, h.mid, True)


house('07505', 'Local bajo con techo abierto', [2.7], 'dcdad2', ('s', '7e807e', .5, .4),
      'k 1.2 1.0; w 3.0 2.2 1.0 1.1; k 6.2 1.4', inset=4.2, nocap=True, under='55554f', floor='7a7468', back='a8a69e',
      cols=([.02, .5, .98], '8a8c8a', .1), sides={'W': ('dcdad2', '')}, extra=shop)


def two(h):
    # 07506: two storeys behind a ground-floor carport that projects toward the street.
    f, W, m = h.f, h.W, h.mid
    y = h.levels[0]
    sign(f, 6.2, 11.0, y+.05, y+1.15, 'f0eee8', m, .08, 'c8c4bc')
    f.quad(C('c8703a'), 6.3, 8.0, y+.15, y+.7, .18, h.near)
    f.quad(C('d8a040'), 8.2, 10.8, y+.15, y+.3, .18, h.near)
    f.cooler(.3, y+2.05)
    f.cooler(1.5, y+.3)
    for u in (1.0, 3.2, 5.4, 8.5, 10.7, 12.9):
        t = 1-abs(u-W/2)/(W/2)
        f.box(C('5a4a3e'), u-.05, u+.05, h.height+1.1*t-.2, h.height+1.1*t-.08, 0, .7, h.near)
    D = 5.0
    canopy(f, -.3, W+2.2, D, 2.9, '6e7274', .45, edge='4a4e50')
    f.quad(C('6e665a'), 0, W, -.3, 3.2, .01)
    # West half: sheet valance over a recessed wall.
    f.box(C('8e8a80'), -.3, -.1, -.9, 2.9, 0, D-.3, m, True)
    f.box(C('7a766e'), -.1, 5.4, -.9, 3.0, 1.6, 1.8, m, True)
    f.box(M('6a7074'), -.3, 5.4, 2.1, 2.85, D-.15, D-.1, m, True)
    for yy in (2.25, 2.45, 2.65):
        f.quad(M('585e62'), -.3, 5.4, yy, yy+.04, D-.09, h.near)
    f.box(M('6a7074'), -.3, -.2, -.9, 2.85, D-.25, D-.15, m, True)
    c = '9a5a44'
    a, b = 5.4, W+2.1
    for yy in (.05, .9, 1.2, 2.75):
        f.box(M(c), a, b, yy, yy+.06, D-.24, D-.18, m, True)
    for i in range(4):
        u = a+(b-a-.1)*i/3
        f.box(M(c), u, u+.1, -.9, 2.85, D-.26, D-.16, m, True)
    grille(f, a, b, .05, 2.8, D-.2, M(c), .14)
    grille(f, a+.03, b, .05, 2.8, D-.19, M(c), .14)
    f.box(M(c), b-.08, b, -.9, 3.0, 2.4, 2.48, m, True)
    run('r', [f.at(b, 0, D-.2)[:2], f.at(b, 0, 0)[:2]], 2.7, 'b9b4a8', c)
    run('w', [f.at(W, 0, 0)[:2], f.at(b, 0, 0)[:2]], 2.8, 'b9b4a8', c)


house('07506', 'Casa de dos plantas con cochera', [3.4, 3.0], 'dccaa8', ('g', 'a0a2a2', 1.1, .8),
      'w 1.6 2.2 4.6 1.15; v 5.0 .6 5.25 .5; w 6.3 4.6 4.5 1.25; w 11.6 1.7 4.6 1.15',
      bars='5e4032', sides={'W': ('a0a09c', '')}, extra=two)


def shaded(h):
    o = h.o
    o.box(C('8a5a48'), 0, h.W, -h.lift-.5, -h.lift+.25, 0, .05, h.mid)


house('07507', 'Casa crema con portal', [2.9], 'cdbf9c', ('g', '6e6a64', .9, .5),
      'w 1.0 1.6; d 4.0 1.0; w 6.0 1.6', inset=2.6, lift=.5, back='8a8068', ceil='5a5448',
      cols=([.03, .35, .65], 'c4b48e', .25), par=[('wall', .2, 3.6, 'c4b48e', .8)],
      screen=('cdbf9c', 'A 7.6 1.3 0 2.4', 7.0, 9.67), cage='4a3a30', steps=[(4.5, 1.4)], plinth='b0a080',
      bars='5a4a3a', extra=shaded)


def arcade(h):
    # 07508: six arches over a stone plinth, side stair and a lower garage in the west notch.
    f, o, W = h.f, h.o, h.W
    side_steps(f, .8, 3.3, h.lift, 'b08a70', h.mid, .02, 1.1)
    f.box(Z('c0a088', 'stone'), 3.3, 4.6, -1, h.lift, 0, 1.12, h.mid)
    beam(h.near, M('a8aaaa'), f.at(.8, .95, 1.08), f.at(3.3, h.lift+.95, 1.08), .04)
    for u, y in ((.9, .1), (2.1, .6), (3.2, h.lift)):
        beam(h.near, M('a8aaaa'), f.at(u, y, 1.08), f.at(u, y+.95, 1.08), .04)
    tiles(o, -.3, W+.3, .7, h.height-.2, 'a85a3c', .3)
    for u in (4.7, 6.17, 7.64):
        o.quad(C('d8d0c0'), u, u+1.25, .5, 2.6, -.3, h.mid)
    cover(h.core, rect(f, -2.7, .2, -21, -7), f, h.floor+h.lift+h.height-.05, 's', Z('a85a3c', 'teja'), .6, .3, h.wall)
    # Garage in the notch with a narrow arched door beside it.
    g = plane(f, -2.6, -3.3, 0)
    facade(g, C('b06444'), 'O .2 2.05 0 2.3; A 2.45 .68 0 2.2', -.9, 2.55, dict(mid=h.mid), thick=.2)
    g.box(M('7a3e2c'), .2, 2.25, -.9, 1.5, -.14, -.08, h.mid, True)
    grille(g, .2, 2.25, 1.5, 2.3, -.1, M('5a2e22'), .14)
    g.quad(DARK, 2.45, 3.13, -.5, 2.2, -.4, h.mid)
    tiles(g, -.1, 3.3, 4.8, 2.6, 'a85a3c', .5, d0=-4.4)
    g.box(C('a89888'), 0, .15, -.9, 2.6, -4.4, -.2, h.mid, True)
    prism(h.core, C('8f897c'), rect(f, -2.9, 0, -7, -2.6).intersection(h.shape), h.floor+h.base,
          lambda x, z: scene.walk_y(x, z)+.01, top=Z('8f897c', 'slab'))


shape, fr = footprint('07508')
main8 = biggest(shape.intersection(rect(fr, 0, 20, -6.95, 5)).union(shape.intersection(rect(fr, -10, 20, -40, -6.95))))
house('07508', 'Casa con arquería', [2.9], 'c8a088', ('h', Z('a85a3c', 'teja'), 1.3, .4),
      'w .6 1.2; d 3.3 1.0; w 5.2 1.2; w 6.8 1.2', inset=2.0, lift=1.1, body=main8, whole=True, back='5e4a40', ceil='4a3a32',
      rshape=rect(fr, 0, fr.width, -21, 0),
      screen=('b06444', ';'.join(f'A {.29+i*1.47:.2f} 1.25 {.0 if i == 2 else .5} {2.6 if i == 2 else 2.1}' for i in range(6))),
      cage='3e2822', plinth=Z('c0a088', 'stone'), floor='a88a70', extra=arcade)


def modern(h):
    # 07509: glazed upper floor between striped piers under a deep projecting slab.
    f, W, m = h.f, h.W, h.mid
    y0, y1 = h.levels[0], h.height
    for u in (0, W-.8):
        for i in range(6):
            f.box(C('5e4a40' if i % 2 == 0 else 'b8b6b0'), u, u+.8, (-.9 if i == 0 else i*1.2), (i+1)*1.2, 0, .5, h.core)
    f.box(C('5e4a40'), -.1, W+.1, y1-.1, y1+.45, -1, 1.4, h.core, True)
    f.box(C('d4d4d0'), -.1, W+.1, y1+.45, y1+1.7, 1.1, 1.4, h.core, True)
    for u in (-.1, W-.2):
        f.box(C('d4d4d0'), u, u+.3, y1, y1+1.7, -6, 1.1, h.core, True)
    for i in range(5):
        f.box(C('f4f0e0'), 1.5+i*2, 1.7+i*2, y1-.13, y1-.1, .8, 1.0, h.near)
    sign(f, 8.0, 10.0, 2.7, 3.4, '2c2e32', m)
    sign(f, 8.6, 10.0, 1.9, 2.3, 'e8e8e4', m)
    f.quad(C('6a5446'), 7.6, 8.5, 2.0, 2.3, .015, m)
    f.box(C('3e3a38'), W+.3, W+.9, 1.4, 2.6, .6, 1.0, m, True)
    f.box(M('3e3a38'), W+.55, W+.65, -.9, 1.4, .75, .85, m, True)


house('07509', 'Local de dos plantas con vidriera', [3.7, 3.5], 'c4c6c2', ('f', '9a9a96', 0, 0),
      's 1.1 4.6 0 3.0; d 6.2 1.0 0 2.4; c 1.0 9.3 4.0 3.0', shutter='b4b6b4', door='2e3034', glass='56687a',
      sides={'W': ('d0d0cc', ''), 'E': ('c4c6c2', '')}, extra=modern)


def raised(h):
    # 07510: raised porch with a ramp and handrail, patterned gate on the east.
    f, o, W = h.f, h.o, h.W
    o.box(C('b4aaa4'), 0, 2.6, -h.lift-.5, .9, -.2, .02, h.mid, True)
    o.box(C('b4aaa4'), 3.8, 6.6, -h.lift-.5, .9, -.2, .02, h.mid, True)
    for i in range(16):
        u, y = .15+(i*.83) % 6.1, -1.0+(i*.37) % 1.6
        if not 2.2 < u < 3.9:
            o.quad(C('9c908a' if i % 2 else 'c4bab2'), u, u+.35, y, y+.2, .03, h.near)
    p0, p1 = 6.6, 3.8
    y0 = scene.walk_y(*f.at(p0, 0, .6)[:2])
    ramp(h.mid, C('a8a49c'), f.at(p0, 0, .6)[:2], f.at(p1, 0, .6)[:2], 1.2, y0, f.floor+h.lift, h.floor+h.base)
    f.box(C('a8a49c'), 2.6, p1, -1, h.lift, 0, 1.2, h.mid)
    beam(h.near, M('4a4c4e'), f.at(p0, y0-f.floor+.9, 1.15), f.at(p1, h.lift+.9, 1.15), .05)
    beam(h.near, M('4a4c4e'), f.at(p0, y0-f.floor+.5, 1.15), f.at(p1, h.lift+.5, 1.15), .04)
    beam(h.near, M('4a4c4e'), f.at(p1, h.lift+.9, 1.15), f.at(2.6, h.lift+.9, 1.15), .05)
    for t in (0, .5, 1):
        u, y = p0+(p1-p0)*t, (y0-f.floor)*(1-t)+h.lift*t
        beam(h.near, M('4a4c4e'), f.at(u, y, 1.15), f.at(u, y+.9, 1.15), .05)
    beam(h.near, M('4a4c4e'), f.at(2.6, h.lift, 1.15), f.at(2.6, h.lift+.9, 1.15), .05)
    f.box(M('8a8480'), 6.7, W-.1, -.9, 2.2, -.15, -.1, h.mid, True)
    for i in range(4):
        for j in range(3):
            u, y = 6.9+i*.6, .25+j*.62
            f.quad(M('b8b4ac'), u, u+.4, y, y+.4, -.09, h.near)
            f.quad(M('8a8480'), u+.1, u+.3, y+.1, y+.3, -.08, h.near)
    f.box(C('d8d8d2'), W-.15, W+.15, -.9, 2.4, -.25, .05, h.mid, True)


house('07510', 'Casa con portal elevado', [3.0], 'c8c8c4', ('g', '9a9c9c', .9, .8),
      'w .8 2.0 .8 1.6; k 3.2 1.2 0 2.4; w 4.9 3.8 .8 1.6', inset=3.0, lift=1.2, low=6.6, bars='2a2c2e', glass='262c2e',
      back='9a9a96', ceil='6a6a66', frame='3a3c3e',
      cols=([.03, .3, .7, .97], 'd4d4d0', .3), plinth='8e948c', gable='c0c0bc', extra=raised)


def workshop(h):
    # 07511: tall open gable on red posts over a smaller enclosed workshop.
    f, W, m = h.f, h.W, h.mid
    eave, rise, a, b = 4.6, 1.2, .3, W-.3
    cover(h.core, rect(f, a, b, -h.depth+.3, -.6), f, h.floor+eave, 'o', 'a8aaaa', rise, .6, under='6a6c6e')
    mid = (a+b)/2
    slope = rise/((b-a)/2)
    for s, u in ((-1, a-.6), (1, b+.6)):
        beam(h.core, C('d8d8d4'), f.at(u, eave-.6*slope-.06, .02), f.at(mid, eave+rise-.06, .02), .05, .16)
    for d in (-.9, -5, -10, -15):
        for u in (.6, W-.6):
            f.box(M('9a4a3a'), u-.08, u+.08, -.9, eave+.05, d-.08, d+.08, m, True)
        beam(m, M('5a5c5e'), f.at(.6, eave-.05, d), f.at(W-.6, eave-.05, d), .08)
        beam(h.near, M('5a5c5e'), f.at(mid, eave-.05, d), f.at(mid, eave+rise-.1, d), .07)
        for s in (-1, 1):
            beam(h.near, M('5a5c5e'), f.at(.6 if s < 0 else W-.6, eave, d), f.at(mid, eave+rise-.12, d), .08)
            beam(h.near, M('5a5c5e'), f.at(mid, eave, d), f.at(mid+s*2, eave+rise-2*slope-.12, d), .06)
    for k in (-3, -1.5, 0, 1.5, 3):
        y = eave+rise-abs(k)*slope-.14
        beam(h.near, M('5a5c5e'), f.at(mid+k, y, -.3), f.at(mid+k, y, -12), .07)
    for u in (.6, W-.6):
        f.box(M('9a4a3a'), u-.06, u+.06, eave-.2, eave, -h.depth+.5, -.8, m, True)
    g = h.inner
    sign(g, .8, 4.4, 2.55, 3.45, 'eeeeea', m, 0, 'b03a34')
    g.quad(C('b03a34'), 1.2, 4.0, 2.85, 3.15, .1, h.near)
    # Front wall with a pierced course, gate on the west and a framed board above.
    f.box(C('dcdcd4'), 2.0, W, -.9, 1.75, -.25, -.05, h.core, True)
    breeze(f, 5.2, W-.1, 1.75, 2.1, 'e8e8e0', -.08, .3, m)
    f.box(C('dcdcd4'), 5.2, W, 2.1, 2.18, -.25, -.05, m, True)
    for u in (-1.5, 2.0, 5.0):
        f.box(C('dcdcd4'), u, u+.35, -.9 if u < 0 else 1.75, 2.05, -.27, -.03, m, True)
    f.box(M('5a5048'), -1.15, 2.0, .3, 1.9, -.18, -.12, m, True)
    grille(f, -1.15, 2.0, .3, 2.0, -.1, M('3a3430'), .15)
    sign(f, -1.1, 1.9, 1.95, 2.35, 'e8e4e0', m, -.12)
    sign(f, 5.5, 8.0, 2.5, 3.7, 'ecebe6', m, -1.0, '8a8c8c')
    f.quad(C('a83a34'), 5.8, 7.7, 3.2, 3.45, -.9, h.near)
    for u in (5.3, 8.15):
        f.box(M('e4e4e0'), u, u+.08, 1.0, 3.9, -.95, -.87, m, True)
    f.box(M('e4e4e0'), 5.3, 8.23, 3.85, 3.93, -.95, -.87, m, True)
    steps(f, .4, 2.6, .35, 'a8a49a', m, -.2)


house('07511', 'Taller de ventanas', [3.6], 'dcdcd6', ('n', '', 0),
      's 1.0 2.6 0 2.4; w 4.4 3.0 1.0 1.4', inset=5, lift=.5, whole=True, nocap=True, bars='3a3c3e',
      shutter='8e9294', extra=workshop)


def setback(h):
    # 07512: salmon piers and a white barred gate in front of the set-back house.
    f = h.f
    d = 5.0
    for u in (-3.5, .2, 4.4):
        f.box(C('d8a088'), u, u+.45, -1.2, 2.3, d-.22, d+.22, h.mid, True)
    f.box(C('d8a088'), 4.85, 5.3, -1.2, 1.2, d-.1, d+.1, h.mid, True)
    run('g', [f.at(.65, 0, d)[:2], f.at(4.4, 0, d)[:2]], 2.1, 'd8a088', 'e4e2da')
    run('r', [f.at(-3.05, 0, d)[:2], f.at(.2, 0, d)[:2]], 2.0, 'd8a088', 'e4e2da')
    run('r', [f.at(-4.9, 0, d)[:2], f.at(-3.5, 0, d)[:2]], 2.0, 'd8a088', 'e4e2da')
    for u in (-.1, 1.6, 3.6, 5.0):
        f.box(C('d8a088'), u, u+.3, -.9, 2.6, -.1, .12, h.mid)


house('07512', 'Casa crema retirada', [3.1], 'e2d2a8', ('x', '8a8680', .8, .5),
      'w .3 1.1 1.0 1.3; D 2.0 1.2 0 2.3; w 3.95 .9 1.0 1.3', bars='eeeeea', door='8a5a44', dado=('d8a088', .9),
      sides={'S': ('b8b6b0', 'w 1.0 1.2; d 3.0 1.0')}, extra=setback)


def pink(h):
    # 07513: tall bare block wall on the east side and a low wall with a gate beyond it.
    f, W = h.f, h.W
    f.box(Z('8e8c86', 'block'), W, W+.22, h.base, 5.0, -22, -1.0, h.core, True)
    f.box(C('7e7c76'), W-.03, W+.25, 5.0, 5.1, -22, -1.0, h.mid, True)
    f.quad(C('8a3a3a'), .5, 3.2, 0, 1.1, -3.9, h.mid)
    a, b = scene.data['w1351207538']['points']
    run('w', [tuple(b), (b[0]+2.2, b[1]+.3)], 1.3, 'b0aca0', IRON)
    run('g', [(b[0]+2.2, b[1]+.3), (b[0]+5.6, b[1]+.6)], 1.8, 'b0aca0', '5a4a40')
    run('w', [(b[0]+5.6, b[1]+.6), (b[0]+7.8, b[1]+.8)], 1.1, 'b0aca0', IRON)


house('07513', 'Casa rosada con arcos', [3.3], 'e0b8c0', ('g', '8a5a58', .7, .5),
      'w .8 1.6 1.2 1.1; d 3.9 1.0; w 5.8 2.4', inset=4.0, floor='8a867c', back='5a4a4c', ceil='4a3e40',
      screen=('e2b8c2', 'A .3 3.0 0 3.0; A 3.75 1.3 0 3.0; A 5.5 3.1 0 3.05; A 8.9 .45 1.0 1.8'),
      cage='e8e0e0', pitch=.16, bw=.035, sides={'E': ('8e8c86', '')}, extra=pink)


def long_(h):
    # 07514: long low front with breeze blocks, planters, a small tiled hood and a sheet gate.
    f, W = h.f, h.W
    for a, b in ((.2, 2.6), (4.2, 7.6)):
        parapet(f, 'breeze', a, b, 0, 'b8946e', h.mid, 1.5, -.1)
        f.box(C('b8946e'), a, b, -.9, 0, -.19, -.01, h.mid, True)
    f.box(C('a88a6a'), 7.6, 10.6, -.9, .5, -.19, -.01, h.mid, True)
    grille(f, 7.6, 10.6, .5, 2.4, -.1, M('5a4a3e'), .14)
    grille(f, 2.6, 4.2, 0, 2.3, -.1, M('4a4038'), .14)
    grille(f, 4.2, 7.6, 1.5, 2.4, -.1, M('5a4a3e'), .14)
    f.box(M('5a4a3e'), 2.6, 10.6, 2.35, 2.42, -.13, -.07, h.mid, True)
    f.wedge(Z('b0603c', 'teja'), 2.4, 4.4, 2.55, 2.25, -.1, .8, .06, h.mid)
    f.box(M('8e9498'), 10.7, W-.2, -.3, 1.3, -.14, -.08, h.mid, True)
    for a in (4.4, 6.2, 8.0):
        f.box(C('b08a66'), a, a+1.5, -.9, .45, .1, .6, h.mid, True)
    run('b', [f.at(-5, 0, -.1)[:2], f.at(0, 0, -.1)[:2]], 1.7, 'b8946e', IRON)


house('07514', 'Casa alargada con bloques calados', [2.7], 'b8a088', ('s', 'a09a92', .6, .6),
      'w .8 1.6; d 2.9 1.0; w 5.0 2.0; w 8.2 1.8; k 11.4 1.6', inset=3.0, floor='8a847a', ceil='4e4840', back='7a6a5a',
      cols=([.01, .53, .75, .99], 'a88a6a', .2), beam='b8b2a8', sides={'E': ('d8d8d2', '')}, bars='5a4a3a', extra=long_)

assert {p.name.split(' · ')[-1] for p in scene.parts if p.collection == 'Edificios'} == set(scene.plan['refs'])

if __name__ == '__main__':
    scene.build('Houses on the north side of Calle 16 in Monte Oscuro: 21 houses and shops, a church and a window '
                'workshop, each with its own roof, front, porch and fence after open street photos. Heights are estimates.')
