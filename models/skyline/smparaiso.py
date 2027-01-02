# SPDX-License-Identifier: GPL-3.0-or-later
"""San Miguelito · Estación Paraíso of Metro Line 2 over Avenida Domingo Díaz.

Mapped (OpenStreetMap): the station outline w684868253, both side platforms
w684887077 and w684887078, the covered footbridges w1324840697 and w1324840698
with their footways, the two stair enclosures w1324840696 and w1324840699 with
their covered steps, and the entrances n12259341074 and n12259341099. The rails
and girders are drawn by the viewer; rail top 41.13 m comes from plan['rails'].
Observed (Mapillary, January 2024, and one Commons photo): seven concrete
crossbeams on pairs of round columns, a ribbed steel deck, closed service boxes
in the two bays at each end and an open concourse with blue glass screens in
the two middle bays. Escalators climb outward along the boxes to landings at
platform level. An arched steel truss canopy carries a corrugated skirt that
drops low over the concourse and is cut back over the escalators. Long
transverse skylights cross its north half, small patches mark the south half
and one broad longitudinal band runs near the crown over the two western bays. Both stair enclosures have a sloped clad tube over a recessed wall,
a portal with a cantilevered canopy and a tower with recessed openings.
Estimated: every height, width and depth. All levels hang from the rail top,
with the concourse floor 5.75 m below it. The south side of the station repeats the north side,
as the Commons photo suggests. Back walls of the stair enclosures are plain.
"""
from math import ceil, cos, hypot, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, union_all  # noqa: E402

from miguelito_kit import HillScene, axis, beam, cap, interp, prism, rail_at, shift  # noqa: E402
from street_kit import newell  # noqa: E402

scene = HillScene(__file__, 1662)
C = lambda c: ('Concrete', c)
M = lambda c: ('Metal', c)
V = lambda c: ('Glass', c)
F = lambda c, f='plain': ('Ground', c, f)

# Station frame: u along the tracks toward the east, v across them to the south.
O = (2337.6, -6627.4)
A = axis((2288.05, -6643.77), (2381.49, -6607.32))


def G(u, v):
    return shift(O, A, u, v)


def L(p):
    dx, dz = p[0]-O[0], p[1]-O[1]
    return dx*A[0]+dz*A[1], -dx*A[1]+dz*A[0]


def P(u, v, y):
    return (*G(u, v), y)


def walk(u, v):
    return scene.walk_y(*G(u, v))


def foot(u, v):
    return scene.terrain(*G(u, v))-.5


# Geometry in the station frame ------------------------------------------------
def face(part, color, pts, out):
    """Polygon wound so that it looks toward the local direction out."""
    n = newell(list(pts))
    if sum(a*b for a, b in zip(n, out)) < 0:
        pts = pts[::-1]
    part.face(color, *[P(*p) for p in pts])


def hexa(part, color, lo, hi, top=None, under=True, skip=()):
    """Closed six-sided solid between two rings of four points."""
    c = [sum(p[k] for p in (*lo, *hi))/8 for k in range(3)]
    sides = [(hi, top or color)]+([(lo, color)] if under else [])
    sides += [((lo[i-1], lo[i], hi[i], hi[i-1]), color) for i in range(4) if i not in skip]
    for ring, col in sides:
        m = [sum(p[k] for p in ring)/4-c[k] for k in range(3)]
        face(part, col, list(ring), m)


def box(part, color, u0, u1, v0, v1, y0, y1, **kw):
    u0, u1, v0, v1 = min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1)
    ring = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    hexa(part, color, [(u, v, y0) for u, v in ring], [(u, v, y1) for u, v in ring], **kw)


def ramp(part, color, u0, u1, v0, v1, lo0, lo1, hi0, hi1, **kw):
    """Solid along u whose bottom and top change from u0 to u1."""
    v0, v1 = min(v0, v1), max(v0, v1)
    lo = [(u0, v0, lo0), (u1, v0, lo1), (u1, v1, lo1), (u0, v1, lo0)]
    hi = [(u0, v0, hi0), (u1, v0, hi1), (u1, v1, hi1), (u0, v1, hi0)]
    hexa(part, color, lo, hi, **kw)


def bar(part, color, p, q, w, h=None):
    beam(part, color, P(*p), P(*q), w, h)


def post(part, color, u, v, y0, y1, r, sides=14, tip=None):
    part.post(color, G(u, v), G(u, v), y0, y1, r, tip or r, sides, foot=False)


def sheet2(part, color, pts, out, back=None, t=.03):
    """Thin panel seen from both sides."""
    face(part, color, pts, out)
    n = hypot(*out)
    face(part, back or color, [tuple(p[k]-out[k]/n*t for k in range(3)) for p in pts], [-o for o in out])


class Wall:
    """Vertical wall from p to q in the station frame, looking toward out."""
    def __init__(self, part, mid, near, p, q, out):
        self.part, self.mid, self.near = part, mid, near
        self.p, self.out = p, out
        self.w = hypot(q[0]-p[0], q[1]-p[1])
        self.a = ((q[0]-p[0])/self.w, (q[1]-p[1])/self.w)

    def at(self, s, y, d=0):
        return (self.p[0]+self.a[0]*s+self.out[0]*d, self.p[1]+self.a[1]*s+self.out[1]*d, y)

    def quad(self, color, s0, s1, y0, y1, d=0, part=None, inward=False):
        k = -1 if inward else 1
        face(part or self.part, color, [self.at(s0, y0, d), self.at(s1, y0, d), self.at(s1, y1, d), self.at(s0, y1, d)],
             (self.out[0]*k, self.out[1]*k, 0))

    def block(self, color, s0, s1, y0, y1, d0, d1, part=None, **kw):
        ring = ((s0, d0), (s1, d0), (s1, d1), (s0, d1))
        hexa(part or self.part, color, [self.at(s, y0, d) for s, d in ring], [self.at(s, y1, d) for s, d in ring], **kw)

    def reveal(self, color, s0, s1, y0, y1, d, back, floor=True):
        ax, ay = self.a
        for s, k in ((s0, 1), (s1, -1)):
            face(self.part, color, [self.at(s, y0, d), self.at(s, y1, d), self.at(s, y1, back), self.at(s, y0, back)], (ax*k, ay*k, 0))
        face(self.part, color, [self.at(s0, y1, d), self.at(s1, y1, d), self.at(s1, y1, back), self.at(s0, y1, back)], (0, 0, -1))
        if floor:
            face(self.part, color, [self.at(s0, y0, d), self.at(s1, y0, d), self.at(s1, y0, back), self.at(s0, y0, back)], (0, 0, 1))

    def fill(self, color, y0, y1, holes=(), s0=0, s1=None, d=0, jamb=None, thick=0, inner=None):
        """Wall face with openings (s0, s1, y0, y1, depth, kind)."""
        s1 = self.w if s1 is None else s1
        rows = sorted({y0, y1, *[y for h in holes for y in h[2:4] if y0 < y < y1]})
        for lo, hi in zip(rows, rows[1:]):
            s = s0
            for a, b in sorted((h[0], h[1]) for h in holes if h[2] <= lo+1e-6 and h[3] >= hi-1e-6)+[(s1, s1)]:
                if a-s > .01:
                    self.quad(color, s, a, lo, hi, d)
                    if thick:
                        self.quad(inner or color, s, a, lo, hi, d-thick, inward=True)
                s = max(s, b)
        for a, b, lo, hi, depth, kind in holes:
            self.reveal(jamb or color, a, b, lo, hi, d, d-depth, floor=kind != 'open')
            self.inset(kind, a, b, lo, hi, d, d-depth)

    def inset(self, kind, a, b, lo, hi, d, back):
        if kind == 'open':
            return
        if kind == 'louvre':
            self.quad(DARK, a, b, lo, hi, back)
            n = max(3, round((hi-lo)/.16))
            for i in range(n):
                y = lo+(hi-lo)*i/n
                face(self.near, LOUVRE, [self.at(a, y, d-.04), self.at(b, y, d-.04),
                                         self.at(b, y+(hi-lo)/n, back+.03), self.at(a, y+(hi-lo)/n, back+.03)], (*self.out, 1))
            self.quad(LOUVRE_FAR, a, b, lo, hi, back+.02, self.mid)
            k = max(1, round((b-a)/2.2))
            for i in range(1, k):
                s = a+(b-a)*i/k
                self.block(FRAME, s-.04, s+.04, lo, hi, back, d-.02, self.mid)
        elif kind == 'glass':
            self.quad(GLASS, a, b, lo, hi, back)
            k = max(1, round((b-a)/1.3))
            for i in range(k+1):
                s = min(b-.04, max(a+.04, a+(b-a)*i/k))
                self.block(FRAME, s-.04, s+.04, lo, hi, back, back+.08, self.near)
            for y in (lo+.04, hi-.04):
                self.block(FRAME, a, b, y-.04, y+.04, back, back+.09, self.near)
        elif kind == 'panel':
            self.quad(RECESS, a, b, lo, hi, back)
        elif kind == 'door':
            self.quad(M('d9dad6'), a, b, lo, hi, back)
        elif kind == 'lobby':
            self.quad(C('3a3c3c'), a, b, lo, hi, back)
            m = (a+b)/2
            self.quad(V('5d6a6e'), m-1.1, m+1.1, lo, lo+2.3, back+.03)
            self.block(FRAME, m-.04, m+.04, lo, lo+2.3, back+.03, back+.1, self.near)
            for s in (m-1.1, m+1.1):
                self.block(FRAME, s-.05, s+.05, lo, lo+2.35, back+.03, back+.1, self.near)
            self.block(C('d6d6d0'), a+.3, b-.3, hi-.45, hi-.1, d-.25, d-.15, self.mid)   # blank sign band

    def joints(self, y0, y1, step=1.5, rows=1.2, holes=(), color=None):
        """Fine joints of the cladding panels."""
        color = color or JOINT
        free = lambda a, b, lo, hi: not any(a < h[1] and b > h[0] and lo < h[3] and hi > h[2] for h in holes)
        n, m = max(1, round(self.w/step)), max(1, round((y1-y0)/rows))
        for i in range(1, n):
            s = self.w*i/n
            for j in range(m):
                lo, hi = y0+(y1-y0)*j/m, y0+(y1-y0)*(j+1)/m
                if free(s-.02, s+.02, lo, hi):
                    self.quad(color, s-.015, s+.015, lo, hi, .012, self.near)
        for j in range(1, m):
            y = y0+(y1-y0)*j/m
            for i in range(n):
                a, b = self.w*i/n, self.w*(i+1)/n
                if free(a, b, y-.02, y+.02):
                    self.quad(color, a, b, y-.015, y+.015, .014, self.near)


# Palette ------------------------------------------------------------------------
CONC, CONC_D = C('b3b0a8'), C('9a978f')
CLAD, CLAD_D, JOINT, RECESS = C('c6c9ca'), C('a9adaf'), C('b9bcbe'), C('aeb1b2')
LIGHT, INNER, SOFF = C('dcdedc'), C('4b4d4e'), M('4f4d49')
STEEL, STEEL_D, RIB = M('aeb3b5'), M('5c5f60'), M('6e6b65')
ROOF, ROOF_IN, SKIRT, SKIRT_IN = M('c3c7c9'), M('7a7e80'), M('b0b4b7'), M('74787a')
SKY, SKY_IN = V('7fb5b3'), V('6cc4bd')
VEIL = V('9fbdbd')
GLASS, SCREEN, DARK = V('4a5a61'), V('5a7f93'), C('2b2d2e')
LOUVRE, LOUVRE_FAR, FRAME = M('7c8083'), M('55595b'), M('9aa0a3')
WHITE = M('d4d6d4')
FLOOR_C, PLAT_C = F('a9a69e', 'paver'), F('b3b0a8', 'paver')

# Levels ---------------------------------------------------------------------------
RAIL = rail_at(scene, *O)[0][1][2]
GIRDER = RAIL-1.6
PLAT = RAIL+1.2
FLOOR = RAIL-5.75          # concourse and bridge floor
SOFFIT = FLOOR-.25
CLEAR = 5.4                # half width kept free around both tracks
BOX = 8.7                  # half width of the service boxes
WIDE = 12.6                # half width of the concourse deck
HALF = 13.8                # half width of the canopy
BAY = 14.2
XS = [-47.2+BAY*i for i in range(7)]
MID = XS[3]
U0, U1 = -55.5, 47.7       # canopy tips on the mapped outline
CROWN, SHOULDER = RAIL+12.2, RAIL+5.4

core = scene.part('Edificios', 'Estación Paraíso · w684868253')
supports = scene.part('Estructura', 'Columnas y cabezales')
deck = scene.part('Estructura', 'Mid Nervios y vigas del tablero')
shell = scene.part('Cubierta', 'Cubierta arqueada')
truss = scene.part('Cubierta', 'Mid Cerchas y correas')
skin = scene.part('Cubierta', 'Near Ondas de la cubierta')
fit = scene.part('Estación', 'Mid Escaleras mecánicas y pantallas')
fine = scene.part('Estación', 'Near Juntas, barandas y lamas')

lanes = union_all([scene.lanes('eastbound'), scene.lanes('westbound')])
streets = union_all([lanes, *[line.buffer(w/2+.8) for ref, w, line in scene.roads if w >= 5 and ref not in ('w29425444', 'w81816512')],
                     Point(G(38.5, 9.2)).buffer(4.8)])


# Supports -------------------------------------------------------------------------
def crossbeam(u, half, deep=1.45, end=.7, w=1.25, south=None):
    top = FLOOR-.02
    st = [(-half, end), (-3.5, deep), (2.5, deep), (south or half, end if not south else .4)]
    for (a, da), (b, db) in zip(st, st[1:]):
        lo = [(u-w, a, top-da), (u+w, a, top-da), (u+w, b, top-db), (u-w, b, top-db)]
        hexa(supports, CONC, lo, [(p, q, top) for p, q, _ in lo])


def column(u, v, top, r=.85):
    """Round column, moved to the nearest free ground beside the roads."""
    for du in (0, -.5, -1, -1.5, -2, -2.5, -3, -3.5, -4, -4.5):
        for dv in (0, -.4, .4, -.8, -1.2):
            c = Point(G(u+du, v+dv))
            if c.distance(streets) > r+.1 and c.distance(lanes) > r+.7:
                post(supports, CONC, u+du, v+dv, foot(u+du, v+dv), top, r, 16)
                post(fine, CONC_D, u+du, v+dv, top-.5, top, r+.04, 16)
                for k in range(1, 9):
                    y = walk(u+du, v+dv)+k*1.2
                    if y < top-.8:
                        post(fine, CONC_D, u+du, v+dv, y, y+.03, r+.012, 16)
                return u+du, v+dv
    raise AssertionError(f'no room for a column at {u}, {v}')


for i, u in enumerate(XS):
    half = BOX+.9 if i in (0, 6) else WIDE+.9
    crossbeam(u, half, south=5.0 if i == 0 else None)   # headroom over Calle Progreso
    for v in (-3.6, 1.7):
        cu, cv = column(u, v, FLOOR-1.3)
        if cu != u:      # carry the last pair on a short corbel clear of the link road
            box(supports, CONC, cu-1.1, u, cv-1.1, cv+1.1, FLOOR-1.45, FLOOR-.05)


# Deck -----------------------------------------------------------------------------
def deck_bay(a, b, half, outer=None):
    box(core, SOFF, a, b, -half, half, SOFFIT, FLOOR, top=FLOOR_C)
    n = round(2*half/.95)
    for k in range(n+1):
        v = -half+.15+(2*half-.3)*k/n
        box(deck, RIB, a+1.25, b-1.25, v-.09, v+.09, SOFFIT-.42, SOFFIT)
        box(fine, STEEL_D, a+1.25, b-1.25, v-.17, v+.17, SOFFIT-.46, SOFFIT-.42)
    if outer:
        for s in (-1, 1):
            box(core, SOFF, a, b, s*half, s*outer, SOFFIT, FLOOR, top=FLOOR_C)
            box(core, STEEL, a, b, s*(outer-.3), s*outer, SOFFIT-.5, FLOOR+.12)
            for k in range(1, 5):
                u = a+BAY*k/5
                box(deck, RIB, u-.1, u+.1, s*half, s*(outer-.3), SOFFIT-.4, SOFFIT)
            box(deck, RIB, a+1.25, b-1.25, s*(half+outer)/2-.1, s*(half+outer)/2+.1, SOFFIT-.4, SOFFIT)


for i in range(6):
    deck_bay(XS[i], XS[i+1], BOX, WIDE if i in (2, 3) else None)
for s in (-1, 1):
    for i in (0, 1, 4, 5):
        box(core, STEEL, XS[i], XS[i+1], s*(BOX-.2), s*(BOX+.06), SOFFIT-.45, FLOOR+.05)
# The gap between the two girders stays closed above the concourse.
box(core, CONC_D, XS[0], XS[6], -1.6, 1.6, GIRDER+.3, GIRDER+.9)


# Platforms ------------------------------------------------------------------------
for s in (-1, 1):
    box(core, SOFF, XS[0], XS[6], s*CLEAR, s*BOX, PLAT-.35, PLAT, top=PLAT_C)
    box(core, STEEL, XS[2], XS[4], s*CLEAR, s*(CLEAR+.25), PLAT-.9, PLAT-.35)
    box(fit, STEEL, XS[2], XS[4], s*(BOX-.25), s*BOX, PLAT-.9, PLAT-.35)
    for k in range(1, 10):
        u = XS[2]+2*BAY*k/10
        box(deck, RIB, u-.1, u+.1, s*CLEAR, s*BOX, PLAT-.8, PLAT-.35)
    box(fine, F('d8b13a', 'tactile'), XS[0]+.5, XS[6]-.5, s*(CLEAR+.4), s*(CLEAR+.8), PLAT, PLAT+.015)


def screen(u0, v0, u1, v1, y, h=1.3, color=SCREEN, part=None, step=1.8):
    """Glass balustrade with posts and a handrail."""
    part = part or fit
    n = max(1, round(hypot(u1-u0, v1-v0)/step))
    out = (-(v1-v0), u1-u0, 0)
    pt = lambda t, z: (u0+(u1-u0)*t, v0+(v1-v0)*t, z)
    for k in range(n):
        sheet2(part, color, [pt((k+.03)/n, y+.12), pt((k+.97)/n, y+.12), pt((k+.97)/n, y+h-.08), pt((k+.03)/n, y+h-.08)], out, t=.02)
    for k in range(n+1):
        bar(fine, FRAME, pt(k/n, y), pt(k/n, y+h), .06)
    bar(fine, FRAME, pt(0, y+h), pt(1, y+h), .07)
    bar(part, STEEL, pt(0, y+.06), pt(1, y+.06), .1, .14)


def slope_screen(u0, y0, u1, y1, v, h=1.0, color=V('7d939c')):
    n = max(1, round(abs(u1-u0)/2))
    pt = lambda t, z: (u0+(u1-u0)*t, v, y0+(y1-y0)*t+z)
    for k in range(n):
        a, b = k/n, (k+1)/n
        sheet2(fit, color, [pt(a, 0), pt(b, 0), pt(b, h), pt(a, h)], (0, 1, 0), t=.02)
    bar(fine, M('2e3133'), pt(0, h), pt(1, h), .09)


# Service boxes --------------------------------------------------------------------
BR = {'n': (29.3, 36.2), 's': (28.9, 35.9)}
BH = 3.8                   # bridge height over its floor


def service_box(a, b, outer_end):
    for s in (-1, 1):
        # inner wall beside the tracks
        box(core, CLAD_D, a, b, s*CLEAR, s*(CLEAR+.25), FLOOR, PLAT-.35)
        w = Wall(core, fit, fine, (a, s*BOX), (b, s*BOX), (0, s))
        holes = []
        for k in range(2):
            c = BAY*(k+.5)
            far_bay = (k == 0) == (outer_end < 0)
            if far_bay and outer_end > 0:
                u0, u1 = BR['n' if s < 0 else 's']
                holes.append((u0-a+.3, u1-a-.3, FLOOR, FLOOR+BH-.3, .3, 'open'))
            elif far_bay:
                holes.append((c-2.0, c+2.0, PLAT-3.2, PLAT-1.8, .3, 'louvre'))
            else:
                c2 = c+outer_end*2.2
                holes.append((c2-2.4, c2+2.4, PLAT-3.1, PLAT-1.8, .3, 'louvre'))
        w.fill(CLAD, FLOOR, PLAT, holes, jamb=CLAD_D, thick=.25, inner=CLAD_D)
        w.joints(FLOOR+.1, PLAT, 1.6, 1.35, holes)
    e = a if outer_end < 0 else b
    w = Wall(core, fit, fine, (e, -BOX), (e, BOX), (outer_end, 0))
    holes = [(BOX+6.6, BOX+7.7, FLOOR+2.4, FLOOR+3.5, .25, 'louvre')] if outer_end < 0 else []
    w.fill(CLAD, FLOOR, GIRDER-.05, holes, jamb=CLAD_D, thick=.25, inner=CLAD_D)
    for s0, s1 in ((0, BOX-CLEAR), (BOX+CLEAR, 2*BOX)):
        w.fill(CLAD, GIRDER-.05, PLAT, (), s0, s1, thick=.25, inner=CLAD_D)
    # close the wall around the girders, under the rail
    tv = sorted(L(c)[1] for _, c, _ in rail_at(scene, *G(e, 0)))
    for s0, s1 in ((-CLEAR, tv[0]-1.7), (tv[0]+1.7, tv[1]-1.7), (tv[1]+1.7, CLEAR)):
        w.fill(CLAD, GIRDER-.05, RAIL-.2, (), BOX+s0, BOX+s1, thick=.25, inner=CLAD_D)
    for c in tv:
        for k in (-1, 1):
            q = [(e, c+k*1.7, GIRDER-.05), (e, c+k*1.08, GIRDER-.05), (e, c+k*1.08, GIRDER), (e, c+k*1.7, RAIL-.66)]
            sheet2(core, CLAD, q, (outer_end, 0, 0), CLAD_D, .2)
    w.joints(FLOOR+.1, GIRDER-.1, 1.6, 1.4, holes)
    # face toward the concourse
    e = b if outer_end < 0 else a
    w = Wall(core, fit, fine, (e, -BOX), (e, BOX), (-outer_end, 0))
    holes = [(BOX-3.5, BOX+3.5, FLOOR, min(GIRDER-.3, FLOOR+BH-.3), .3, 'open' if outer_end > 0 else 'door'),
             (BOX-6.5, BOX-4.5, FLOOR, FLOOR+2.3, .2, 'door'), (BOX+4.5, BOX+6.5, FLOOR, FLOOR+2.3, .2, 'door')]
    w.fill(CLAD_D, FLOOR, GIRDER-.05, holes, thick=.25)
    for s0, s1 in ((0, BOX-CLEAR), (BOX+CLEAR, 2*BOX)):
        w.fill(CLAD_D, GIRDER-.05, PLAT-.35, (), s0, s1, thick=.25)


service_box(XS[0], XS[2], -1)
service_box(XS[4], XS[6], 1)


# Escalators and screens -----------------------------------------------------------
def escalator(s, base, top):
    """Pair of runs outside the box wall, from the concourse up to a landing."""
    d = 1 if top > base else -1
    v0, v1 = s*(BOX+.15), s*(WIDE-.2)
    knee = top-d*2.6
    end = top+d*3.2
    ramp(core, STEEL, base, knee, v0, v1, FLOOR-.75, PLAT-.95, FLOOR, PLAT, top=M('5b5f62'))
    box(core, STEEL, knee, end, s*BOX, v1, PLAT-.95, PLAT, top=PLAT_C)
    box(fit, STEEL_D, knee, end, s*(BOX+1), s*(WIDE-1.2), PLAT-1.25, PLAT-.95)
    for v in (v0+s*.5, v1-s*.5):
        ramp(fit, STEEL_D, base+1.0*d, knee, v-.12, v+.12, FLOOR-.75+(PLAT-FLOOR-.2)/abs(knee-base)-.25, PLAT-1.2,
             FLOOR-.75+(PLAT-FLOOR-.2)/abs(knee-base), PLAT-.95)
    for k in range(1, 4):
        u = knee+(end-knee)*k/4
        box(fine, STEEL_D, u-.08, u+.08, s*BOX, v1, PLAT-1.1, PLAT-.95)
    mid = (v0+v1)/2
    for v in (v0+s*.1, mid, v1-s*.1):
        slope_screen(base, FLOOR, knee, PLAT, v)
    slope_screen(knee, PLAT, end, PLAT, v1-s*.1)
    screen(end, s*BOX, end, v1-s*.1, PLAT, 1.1)
    # treads
    n = 36
    for k in range(n):
        t = (k+.5)/n
        u, y = base+(knee-base)*t, FLOOR+(PLAT-FLOOR)*t
        box(fine, M('8a8e90'), u-.12, u+.12, v0+s*.3, v1-s*.3, y-.05, y+.08)
    # post under the landing
    box(core, WHITE, top-.3, top+.3, s*(BOX+.05), s*(BOX+.65), FLOOR, PLAT-.95)
    return end


for s in (-1, 1):
    e0 = escalator(s, XS[2], XS[1])
    e1 = escalator(s, XS[4], XS[5])
    screen(XS[2], s*(WIDE-.8), XS[4], s*(WIDE-.8), FLOOR, 1.8, step=2.4)
    screen(XS[2]+.2, s*(BOX-.1), XS[4]-.2, s*(BOX-.1), PLAT, 1.2)
    screen(XS[0]+.1, s*(BOX-.1), e0, s*(BOX-.1), PLAT, 1.15)
    screen(e1, s*(BOX-.1), XS[6]-.1, s*(BOX-.1), PLAT, 1.15)
    for u in (XS[0]+.1, XS[6]-.1):
        screen(u, s*CLEAR, u, s*(BOX-.1), PLAT, 1.15)
    # columns under the concourse platforms
    for u in (XS[2]+7, XS[3], XS[3]+7):
        post(fit, WHITE, u, s*(BOX-.6), FLOOR, PLAT-.35, .3, 10)
    # light strips under the platforms
    for a in (XS[2]+2, XS[3]+2):
        box(fine, M('f2f0e6'), a, a+9, s*(BOX-1.2), s*(BOX-1.05), PLAT-.86, PLAT-.8)


# Canopy ---------------------------------------------------------------------------
def arch(v):
    t = min(1, abs(v)/HALF)
    return SHOULDER+(CROWN-SHOULDER)*(1-t**2.3)**.62


LOW = FLOOR+3.0


def skirt_v(y):
    """The skirt curls inward below the shoulder."""
    t = max(0, (SHOULDER-y)/(SHOULDER-LOW))
    return HALF+.2*sin(pi*min(1, t*1.8))-1.0*t**2


# Lower edge of the skirt, as distance from the middle crossbeam.
HEM = [(0, LOW), (BAY-2.0, LOW), (2*BAY-4.0, PLAT+2.6), (3*BAY, PLAT+2.8)]
profile = sorted([(MID-d, h) for d, h in HEM[1:]]+[(MID+d, h) for d, h in HEM]+[(U0, SHOULDER), (U1, SHOULDER)])
hem = lambda u: interp(profile, u)

NV = 20
vs = [-HALF+2*HALF*i/NV for i in range(NV+1)]
vs[15:17] = [7.0, 9.0]     # edges of the small skylights on the south half
# Stations along the canopy, with one skylight strip in every half bay.
knees = [u for u, _ in profile]
strips = [(XS[0]+2.6+7.1*k, XS[0]+4.4+7.1*k) for k in range(12)]
cuts = sorted({U0, U1, *[c for t in strips for c in t]})
skylit = lambda u: any(a < u < b for a, b in strips)


def roof_pt(u, i):
    v = vs[i]
    y, h = arch(v), hem(u)
    if y < h:       # trimmed end of the arch
        a, b = v, 0
        for _ in range(24):
            m = (a+b)/2
            a, b = (m, b) if arch(m) < h else (a, m)
        return (u, b, arch(b))
    return (u, v, y)


def normal(v):
    e = .05
    g = (arch(v+e)-arch(v-e))/(2*e)
    n = hypot(g, 1)
    return (0, -g/n, 1/n)


def panel(part, col, back, q, out, t=.08):
    pts = []
    for p in q:
        if all(hypot(*(p[k]-r[k] for k in range(3))) > .05 for r in pts):
            pts.append(p)
    if len(pts) >= 3:
        sheet2(part, col, pts, out, back, t)


for a, b in zip(cuts, cuts[1:]):
    lit = skylit((a+b)/2)
    for i in range(NV):
        vm = (vs[i]+vs[i+1])/2
        q = [roof_pt(a, i), roof_pt(b, i), roof_pt(b, i+1), roof_pt(a, i+1)]
        # long strips on the north half, 2 m patches on the south half
        glass = lit and (-11.2 < vm < -1.3 or 7.0 < vm < 9.0)
        # broad band near the crown over the two western bays, narrow beyond them
        if strips[0][0] <= a < XS[2]:
            glass = glass or -5.6 < vm < -1.3
        elif XS[2] <= a < XS[4]:
            glass = glass or -5.6 < vm < -4.1
        panel(shell, SKY if glass else ROOF, SKY_IN if glass else ROOF_IN, q, normal(vm))

# Skirt in horizontal bands; two of them are translucent over the concourse.
bands = [SHOULDER-(SHOULDER-LOW)*t for t in (0, .16, .32, .46, .58, .7, .82, 1)]
scuts = knees
for s in (-1, 1):
    for a, b in zip(scuts, scuts[1:]):
        ha, hb = hem(a), hem(b)
        for k, (hi, lo) in enumerate(zip(bands, bands[1:])):
            if ha >= hi and hb >= hi:
                continue
            # clip the band where the hem crosses it
            ts = [0, 1]
            for y in (hi, lo):
                if (ha-y)*(hb-y) < 0:
                    ts.append((y-ha)/(hb-ha))
            ts.sort()
            for t0, t1 in zip(ts, ts[1:]):
                ua, ub = a+(b-a)*t0, a+(b-a)*t1
                la, lb = max(lo, ha+(hb-ha)*t0), max(lo, ha+(hb-ha)*t1)
                if min(la, lb) >= hi-.02:
                    continue
                la, lb = min(la, hi), min(lb, hi)
                q = [(ua, s*skirt_v(hi), hi), (ub, s*skirt_v(hi), hi), (ub, s*skirt_v(lb), lb), (ua, s*skirt_v(la), la)]
                glass = k in (3, 5) and abs((a+b)/2-MID) < BAY
                panel(shell, VEIL if glass else SKIRT, SKY_IN if glass else SKIRT_IN, q, (0, s, 0), t=.06)
        if min(ha, hb) < SHOULDER:
            n = max(1, ceil(abs(hb-ha)/1.5))
            pts = [(a+(b-a)*j/n, min(SHOULDER, ha+(hb-ha)*j/n)) for j in range(n+1)]
            for (ua, ya), (ub, yb) in zip(pts, pts[1:]):
                bar(truss, STEEL, (ua, s*(skirt_v(ya)-.1), ya+.05), (ub, s*(skirt_v(yb)-.1), yb+.05), .16)
# edge trim at both tips
for u in (U0, U1):
    pts = [roof_pt(u, i) for i in range(NV+1)]
    for p, q in zip(pts, pts[1:]):
        bar(truss, STEEL, p, q, .18, .3)

# corrugation
u = U0+.3
while u < U1-.2:
    h = hem(u)
    for s in (-1, 1):
        ys = [y for y in bands if y > h]+([h] if h < SHOULDER else [])
        for hi, lo in zip(ys, ys[1:]):
            if hi-lo < .05:
                continue
            for du in (-.14, .14):
                q = [(u+du, s*(skirt_v(hi)+.01), hi), (u, s*(skirt_v(hi)+.09), hi),
                     (u, s*(skirt_v(lo)+.09), lo), (u+du, s*(skirt_v(lo)+.01), lo)]
                face(skin, SKIRT, q, (du*3, s, 0))
    u += .5
u = U0+.6
while u < U1-.3:
    for i in range(0, NV, 2):
        p, q = roof_pt(u, i), roof_pt(u, i+2)
        if abs(p[1]-q[1]) > .3:
            face(skin, M('aeb3b6'), [(u-.06, p[1], p[2]+.03), (u+.06, p[1], p[2]+.03), (u+.06, q[1], q[2]+.03), (u-.06, q[1], q[2]+.03)], (0, 0, 1))
    u += 1.2


# Trusses --------------------------------------------------------------------------
def chord(v, depth=0):
    n = normal(v)
    return v-n[1]*(.25+depth), arch(v)-n[2]*(.25+depth)


def truss_at(u, part, depth=1.5, reach=HALF-.7):
    n = 12
    top = [chord(-reach+2*reach*k/n) for k in range(n+1)]
    bot = [chord(-reach+2*reach*(k+.5)/n, depth*(1-.45*abs((k+.5)/n*2-1)**3)) for k in range(n)]
    for p, q in zip(top, top[1:]):
        bar(part, WHITE, (u, *p), (u, *q), .22)
    for p, q in zip(bot, bot[1:]):
        bar(part, WHITE, (u, *p), (u, *q), .22)
    for k in range(n):
        bar(part, WHITE, (u, *top[k]), (u, *bot[k]), .12)
        bar(part, WHITE, (u, *bot[k]), (u, *top[k+1]), .12)
    return bot


for i, u in enumerate(XS):
    bot = truss_at(u, truss)
    for s in (-1, 1):
        cv = s*7.6
        head = arch(cv)-2.9
        post(core, WHITE, u, cv, PLAT, head, .45, 12)
        for dv in (-3.4, 0, 3.2):
            v, y = chord(cv+s*dv, 1.3)
            bar(truss, WHITE, (u, cv, head-.1), (u, v, y), .3)
        for du in (-3.5, 3.5):
            v, y = chord(cv, .3)
            bar(truss, WHITE, (u, cv, head-.1), (u+du, v, y), .22)
        h = hem(u)
        if h < SHOULDER-.5:
            ys = [y for y in bands if y > h]+[h]
            for hi, lo in zip(ys, ys[1:]):
                bar(truss, WHITE, (u, s*(skirt_v(hi)-.3), hi), (u, s*(skirt_v(lo)-.3), lo), .2)
            bar(truss, WHITE, (u, s*(skirt_v(h)-.3), h+.2), (u, cv, head-.1), .18)
for u in (U0+1.2, U1-1.2):
    truss_at(u, truss, 1.3, 12.4)
for i in range(6):
    u = XS[i]+BAY/2
    pts = [chord(v) for v in vs[1:-1:2]]
    for p, q in zip(pts, pts[1:]):
        bar(truss, STEEL, (u, *p), (u, *q), .18, .3)
    h = hem(u)
    if h < SHOULDER-.5:
        for s in (-1, 1):
            ys = [y for y in bands if y > h]+[h]
            for hi, lo in zip(ys, ys[1:]):
                bar(truss, STEEL, (u, s*(skirt_v(hi)-.25), hi), (u, s*(skirt_v(lo)-.25), lo), .16)
# purlins
for i in range(1, NV):
    v, y = chord(vs[i], -.08)
    a = U0 if arch(vs[i]) > hem(U0)+.2 else next(c for c in cuts if hem(c) < arch(vs[i])-.2)
    b = U1 if arch(vs[i]) > hem(U1)+.2 else next(c for c in reversed(cuts) if hem(c) < arch(vs[i])-.2)
    bar(truss if i % 2 else fine, STEEL, (a+.1, v, y), (b-.1, v, y), .1, .16)
for s in (-1, 1):
    for y in bands[1:-1]:
        inside = [c for c in cuts if hem(c) < y-.2 and abs(c-MID) < 2*BAY]
        if len(inside) > 1:
            bar(truss, STEEL, (inside[0], s*(skirt_v(y)-.2), y), (inside[-1], s*(skirt_v(y)-.2), y), .12)
    # longitudinal girder over the roof columns
    v, y = chord(s*7.6, 1.4)
    bar(truss, WHITE, (XS[0], v, y), (XS[6], v, y), .25, .4)


# Footbridges ----------------------------------------------------------------------
def bridge(ref, name, u0, u1, v0, v1):
    part = scene.part('Edificios', f'{name} · {ref}')
    mid = scene.part('Accesos', f'Mid Remates {name}')
    near = scene.part('Accesos', f'Near Detalles {name}')
    a, b = min(v0, v1), max(v0, v1)
    box(part, SOFF, u0, u1, a, b, SOFFIT, FLOOR, top=FLOOR_C)
    box(part, LIGHT, u0, u1, a, b, FLOOR+BH-.3, FLOOR+BH, top=M('a9adae'))
    n = round((b-a)/1.3)
    for k in range(n):
        v = a+(b-a)*(k+.5)/n
        box(mid, RIB, u0+.3, u1-.3, v-.08, v+.08, SOFFIT-.35, SOFFIT)
    for u, o in ((u0, -1), (u1, 1)):
        box(part, CLAD_D, u, u-o*.3, a, b, SOFFIT-.4, FLOOR)
        w = Wall(part, mid, near, (u, a), (u, b), (o, 0))
        w.fill(CLAD, FLOOR, FLOOR+2.3, thick=.25, inner=CLAD_D)
        w.reveal(CLAD_D, 0, w.w, FLOOR+2.3, FLOOR+2.5, 0, -.12)
        w.fill(CLAD_D, FLOOR+2.3, FLOOR+2.5, d=-.12, thick=.13)
        w.fill(LIGHT, FLOOR+2.5, FLOOR+BH-.3, thick=.25, inner=CLAD_D)
        w.joints(FLOOR, FLOOR+2.3, 1.5, 1.15)
    for u in (u0+1.8, u1-1.8):
        box(near, M('f2f0e6'), u-.1, u+.1, a+1, b-1, FLOOR+BH-.36, FLOOR+BH-.3)
    return part


# Stair enclosures -----------------------------------------------------------------
def steps(part, u0, u1, v0, v1, y0, y1, along='u', low=None):
    """Solid flight rising from (u0 or v0) at y0 to the far end at y1."""
    n = max(1, round((y1-y0)/.165))
    for k in range(n):
        y = y0+(y1-y0)*(k+1)/n
        if along == 'u':
            a, b = u0+(u1-u0)*k/n, u0+(u1-u0)*(k+1)/n
            box(part, CONC, a, b, v0, v1, low if low is not None else y-.4, y, top=F('a7a49c', 'broom'), under=low is None)
        else:
            a, b = v0+(v1-v0)*k/n, v0+(v1-v0)*(k+1)/n
            box(part, CONC, u0, u1, a, b, low if low is not None else y-.4, y, top=F('a7a49c', 'broom'), under=low is None)


def handrail(part, pts):
    for p, q in zip(pts, pts[1:]):
        for h in (.5, .95):
            bar(part, FRAME, (p[0], p[1], p[2]+h), (q[0], q[1], q[2]+h), .05)
        n = max(1, ceil(hypot(q[0]-p[0], q[1]-p[1])/1.8))
        for k in range(n+1):
            c = [p[i]+(q[i]-p[i])*k/n for i in range(3)]
            bar(part, FRAME, (c[0], c[1], c[2]-.05), (c[0], c[1], c[2]+.95), .05)


def enclosure(ref, name, ent, side, front, back, west, east, t0, portal, br, shaft, glazed):
    """side: +1 when the face toward the station looks south (north enclosure)."""
    part = scene.part('Edificios', f'{name} · {ref}')
    mid = scene.part('Accesos', f'Mid Remates {name}')
    near = scene.part('Accesos', f'Near Detalles {name}')
    eu, ev = L(scene.spot(ent))
    g = scene.walk_y(*scene.spot(ent))
    shape = scene.outline(ref)
    low = min(scene.terrain(*p) for p in shape.exterior.coords)-.5
    # floor inside the outline, flush with the sidewalk at the entrance
    prism(part, CONC_D, shape.buffer(-.02, join_style='mitre'), low, lambda x, z: scene.walk_y(x, z)-.01, top=F('aaa59a', 'broom'))
    pad = Polygon([G(eu+du, ev+dv) for du, dv in ((-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6))])
    prism(part, CONC_D, pad, low, scene.walk_y, top=F('aaa59a', 'broom'))
    assert abs(walk(eu, ev)-g) < .01 and low < g-1
    land = g+.66
    o = -side                      # direction from the front face into the building
    V_ = lambda d: front+o*d       # depth behind the front face
    W = abs(back-front)
    top = FLOOR+BH+.5
    H = BH

    # approach steps and raised landing
    if side > 0:
        s0 = eu+.5
        steps(part, s0, s0+1.4, V_(.9), V_(W-.9), g, land, 'u', low)
        box(part, CONC, s0+1.4, portal, V_(.5), V_(W-.5), low, land, top=F('a7a49c', 'broom'), under=False)
        for d in (.6, W/2, W-.6):
            handrail(near, [(s0, V_(max(.95, min(W-.95, d))), g), (s0+1.4, V_(max(.95, min(W-.95, d))), land)])
        for d in (.6, W-.6):
            handrail(near, [(s0+1.4, V_(d), land), (portal, V_(d), land)])
    else:
        s0 = max(ev, front)+.15
        steps(part, west+.3, portal-.2, s0, s0+1.3, g, land, 'v', low)
        box(part, CONC, west+.3, portal, s0+1.3, V_(W-.3), low, land, top=F('a7a49c', 'broom'), under=False)
        handrail(near, [(west+.4, s0, g), (west+.4, s0+1.3, land), (west+.4, V_(W-.4), land), (portal, V_(W-.4), land)])
        handrail(near, [((west+portal)/2+1.2, s0, g), ((west+portal)/2+1.2, s0+1.3, land)])

    # profile of the stair line
    k0, k1 = portal+3.0, t0-1.6
    line = [(portal, land), (k0, land), (k1, FLOOR), (t0, FLOOR)]
    box(part, CONC, portal, k0, V_(.3), V_(W-.3), low, land, top=F('77756f', 'paver'), under=False)
    nfl = 4
    run = (k1-k0)/nfl
    for f in range(nfl):
        a, ya = k0+run*f, land+(FLOOR-land)*f/nfl
        yb = land+(FLOOR-land)*(f+1)/nfl
        steps(mid, a, a+run-1.2, V_(.4), V_(W-.4), ya, yb, 'u')
        box(mid, CONC, a+run-1.2, a+run, V_(.4), V_(W-.4), yb-.3, yb, top=FLOOR_C)
    ramp(part, CONC_D, k0, k1, V_(.3), V_(W-.3), land-.9, FLOOR-.9, land-.45, FLOOR-.45)
    box(part, CONC_D, k1, t0, V_(.3), V_(W-.3), FLOOR-.9, FLOOR, top=FLOOR_C)
    for d in (.55, W/2, W-.55):
        handrail(near, [(k0, V_(d), land), (k1, V_(d), FLOOR)])

    # clad tube
    for (a, ya), (b, yb) in zip(line, line[1:]):
        ramp(part, CLAD, a, b, V_(0), V_(W), ya+H-.3, yb+H-.3, ya+H, yb+H, top=M('a9adae'))
        for d0, d1, seen in ((0, .3, True), (W-.3, W, False)):
            lo0, lo1 = (ya-.8, yb-.8) if a >= k0 else (low, low)
            if seen and glazed and a == k0:
                ramp(part, CLAD, a, b, V_(d0), V_(d1), lo0, lo1, ya+1.5, yb+1.5)
                ramp(part, CLAD, a, b, V_(d0), V_(d1), ya+2.6, yb+2.6, ya+H-.3, yb+H-.3)
                ramp(part, GLASS, a, b, V_(.18), V_(.24), ya+1.5, yb+1.5, ya+2.6, yb+2.6)
                for k in range(9):
                    t = k/8
                    u, y = a+(b-a)*t, ya+(yb-ya)*t
                    box(mid, FRAME, u-.06, u+.06, V_(.05), V_(.2), y+1.45, y+2.65)
            else:
                ramp(part, CLAD, a, b, V_(d0), V_(d1), lo0, lo1, ya+H-.3, yb+H-.3)
                di = d1+.02 if seen else d0-.02
                face(mid, INNER, [(a, V_(di), ya), (b, V_(di), yb), (b, V_(di), yb+H-.3), (a, V_(di), ya+H-.3)], (0, o if seen else side, 0))
            if seen:
                n = max(1, round((b-a)/1.5))
                for k in range(1, n):
                    t = k/n
                    u, y = a+(b-a)*t, ya+(yb-ya)*t
                    face(near, JOINT, [(u-.015, V_(-.012), y-.8), (u+.015, V_(-.012), y-.8), (u+.015, V_(-.012), y+H), (u-.015, V_(-.012), y+H)], (0, side, 0))
                ramp(mid, CLAD_D, a, b, V_(-.04), V_(0), ya+H-.75, yb+H-.75, ya+H-.68, yb+H-.68)
        face(mid, INNER, [(a, V_(.3), ya+H-.32), (b, V_(.3), yb+H-.32), (b, V_(W-.3), yb+H-.32), (a, V_(W-.3), ya+H-.32)], (0, 0, -1))
        if a >= k0:
            # recessed infill under the tube
            ramp(part, C('a3a5a4'), a, b, V_(1.0), V_(W), low, low, ya-.8, yb-.8, under=False)
            ramp(mid, C('6f7172'), a, b, V_(.05), V_(1.0), ya-.84, yb-.84, ya-.8, yb-.8)
    if side > 0:
        du = k1-4.5
        gd = walk(du, V_(1.0))
        box(mid, M('dcdcd6'), du, du+1.0, V_(.94), V_(1.0), gd-.1, gd+2.1)

    # portal and cantilevered canopy
    for d0, d1 in ((-.15, .8), (W-.8, W+.15)):
        box(part, CLAD, portal-.7, portal+.1, V_(d0), V_(d1), low, land+H+1.1, under=False)
        box(mid, CONC_D, portal-.75, portal+.15, V_(d0-.05), V_(d1+.05), low, land+.5, under=False)
    box(part, CLAD, portal-.5, portal+.1, V_(.8), V_(W-.8), land+H-.9, land+H+.6)
    box(mid, C('e2e2dc'), portal-.56, portal-.5, V_(1.6), V_(W-1.6), land+H-.75, land+H-.25)   # blank sign
    box(near, M('6d7173'), portal+.1, portal+.5, V_(.8), V_(W-.8), land+H-.9, land+H-.5)       # shutter box
    tip = max(west-.3, portal-4.2)
    y_in, y_out = land+H+.2, land+H+1.0
    ramp(part, CLAD, tip, portal-.4, V_(.2), V_(W-.2), y_out-.75, y_in-.55, y_out, y_in, top=M('b3b7b8'))
    ramp(mid, C('6e7173'), tip+.3, portal-.6, V_(.5), V_(W-.5), y_out-.8, y_in-.62, y_out-.7, y_in-.5)
    for d in (W*.33, W*.67):
        for t in (.3, .7):
            u, y = tip+(portal-.4-tip)*t, y_out-.8+(y_in-.62-y_out+.8)*t
            box(near, M('f4f2e8'), u-.4, u+.4, V_(d)-.1, V_(d)+.1, y-.06, y+.02)

    # tower
    gt = walk((t0+east)/2, front)
    box(part, CLAD, t0, east, V_(0), V_(W), top-.3, top, top=M('a9adae'))
    box(part, CONC_D, t0, east, V_(.2), V_(W-.2), FLOOR-.4, FLOOR, top=FLOOR_C)
    box(part, C('4a4c4c'), t0+3.0, t0+3.2, V_(.3), V_(W-.3), FLOOR, top-.3)
    # front face
    w = Wall(part, mid, near, (t0, front), (east, front), (0, side))
    holes = [(br[0]-t0+.3, br[1]-t0-.3, FLOOR, FLOOR+BH-.3, .4, 'open'),
             (1.0, w.w-1.0, gt, gt+2.9, 2.2, 'lobby'),
             (1.0, w.w-1.0, gt+4.2, FLOOR-1.0, .35, 'glass' if glazed else 'panel')]
    w.fill(CLAD, low, top-.3, holes, jamb=CLAD_D)
    w.joints(gt, FLOOR-.4, 1.4, 1.3, holes)
    # east face
    w = Wall(part, mid, near, (east, V_(0)), (east, V_(W)), (1, 0))
    holes = [(1.0, W-1.0, gt+1.0+k*(top-gt-1.6)/3, gt+1.0+(k+1)*(top-gt-1.6)/3-.9, .4, 'panel') for k in range(3)]
    w.fill(CLAD, low, top-.3, holes, jamb=CLAD_D)
    # back face, unseen
    w = Wall(part, mid, near, (t0, V_(W)), (east, V_(W)), (0, o))
    w.fill(CLAD, low, top-.3)
    # west face of the tower around the tube
    box(part, CLAD, t0, t0+.3, V_(0), V_(W), low, FLOOR-.4, under=False)
    box(part, CLAD, t0, t0+.3, V_(0), V_(W), FLOOR+H, top-.3)
    for u in (t0, east-.9):
        box(part, CLAD, u, u+.9, V_(-.12), V_(.3), low, FLOOR-.4, under=False)
        box(mid, CONC_D, u-.05, u+.95, V_(-.17), V_(.3), low, gt+.7, under=False)
    # plain shaft in the mapped notch
    box(part, CLAD, shaft[0], shaft[1], V_(W), shaft[2], low, top, top=M('a9adae'), under=False)
    return part


enclosure('w1324840696', 'Acceso norte', 'n12259341074', 1, -32.15, -39.1, -.7, 36.65, 28.9, 4.6, BR['n'], (31.25, 34.4, -41.3), False)
enclosure('w1324840699', 'Acceso sur', 'n12259341099', -1, 24.95, 31.7, -.45, 36.2, 28.4, 5.6, BR['s'], (30.65, 33.9, 33.95), True)
bridge('w1324840697', 'Puente norte', *BR['n'], -32.15, -BOX)
bridge('w1324840698', 'Puente sur', *BR['s'], BOX, 24.95)


# Clearances -----------------------------------------------------------------------
def check():
    tracks = [LineString([p[:2] for p in t['points']]) for t in scene.plan['rails']['tracks']]
    keep = lanes.buffer(.6)
    seen = set()
    for part in scene.parts:
        for _, f, _ in part.faces:
            for x, z, y in f:
                key = (round(x, 1), round(z, 1), round(y, 1))
                if key in seen:
                    continue
                seen.add(key)
                p = Point(x, z)
                if RAIL-.01 <= y <= RAIL+5.3:
                    assert min(t.distance(p) for t in tracks) > 1.8, (part.name, L(p.coords[0]), y)
                if y < FLOOR+1 and keep.contains(p):
                    assert y-scene.road_y(x, z) >= 5, (part.name, L((x, z)), y)


if __name__ == '__main__':
    check()
    scene.build('Elevated Paraíso station of Metro Line 2 in San Miguelito: arched steel truss canopy, side screens, '
                'concourse and service boxes on a ribbed deck over round columns, two covered footbridges and two '
                'enclosed stairs. Heights and widths are estimates fitted to the viewer rail level of 41.13 m.')
