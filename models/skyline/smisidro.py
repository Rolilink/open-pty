# SPDX-License-Identifier: GPL-3.0-or-later
"""San Miguelito · Estación San Isidro of Metro Line 1 over the Transístmica.

Mapped (OpenStreetMap): the station outline w684889038, both side platforms
w684889030 and w684889031, the covered footbridges w684889036 and w684889037
with their footways, the stair enclosures w1324835892 and w1324835893 with
their steps, the entrances n6417126124 and n6417126127 and the two stairs
w1324835884 and w1324835887 that descend from the west end into the median.
The rails and girders are drawn by the viewer; rail top 102.25 m comes from
plan['rails']. The structure is centred on the two tracks.
Observed (Mapillary, January 2024, and three Commons photos): a clad concourse
box with grey bands and louvres over a ribbed deck, carried by concrete
crossbeams on close pairs of round columns. The crossbeams project on both
sides and carry pairs of round columns up to side galleries. A barrel-vaulted
steel truss canopy with a central skylight and two lower translucent bands
covers the side platforms, which have louvred side screens and small cabins
near their ends. Both footbridges have louvred sides and a curved roof; the
access stairs climb under curved canopies; a braced glazed lift tower stands
beside the south one and the north bridge head rests on a single column. A
long curved canopy on slender posts continues west over the median.
Estimated: every height, width and depth, the number and spacing of the
crossbeams, the extent of the side galleries and the unmapped median canopy,
which is cut off at the west edge of the scene. The temporary sheeting around
the median stairs is left out.
"""
from math import ceil, cos, hypot, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, STRtree, union_all
from shapely.prepared import prep  # noqa: E402

from miguelito_kit import HillScene, axis, beam, prism, rail_at, shift  # noqa: E402
from street_kit import newell  # noqa: E402

scene = HillScene(__file__, 1669)
C = lambda c: ('Concrete', c)
M = lambda c: ('Metal', c)
V = lambda c: ('Glass', c)
F = lambda c, f='plain': ('Ground', c, f)

# Station frame: u along the tracks toward the east, v across them to the south.
A = axis((600.12, -10522.885), (699.735, -10481.85))
O = shift((650.0, -10502.3), A, 0, -.05)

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
CONC, CONC_D = C('a9a59b'), C('8b877f')
CLAD, CLAD_D, JOINT, RECESS = C('c9cccb'), C('8f9396'), C('a9acae'), C('808487')
BAND, LIGHT, INNER, SOFF = C('8e9396'), C('d6d7d4'), C('3f4142'), M('3e3d3a')
STEEL, STEEL_D, RIB = M('8a8f92'), M('44474a'), M('5a5853')
ROOF, ROOF_IN, CANOPY, CANOPY_IN = M('a4a9ac'), M('5f5d58'), M('b4b6b4'), M('55585a')
SKY, SKY_IN = V('9fb4bb'), V('c3d3d8')
GLASS, SCREEN, DARK = V('3c4a51'), V('6f9294'), C('2b2d2e')
LOUVRE, LOUVRE_FAR, FRAME = M('74797c'), M('3f4245'), M('8b9093')
WHITE, WARM = M('a8a8a2'), M('b3a68c')
FLOOR_C, PLAT_C, STEP_C = F('a9a69e', 'paver'), F('a8a8a4', 'paver'), F('a7a49c', 'broom')

# Levels ---------------------------------------------------------------------------
RAIL = rail_at(scene, *O)[0][1][2]
GIRDER = RAIL-1.6
PLAT = RAIL+1.1
FLOOR = 97.55              # concourse and bridge floor
SOFFIT = FLOOR-.25
CLEAR = 4.5                # half width kept free around both tracks
BOX = 8.2                  # half width of the concourse box
OUT = 11.3                 # outer edge of the side galleries
HALF = 12.8                # half width of the canopy
BAY = 13.0
XS = [-49.3+BAY*i for i in range(8)]
U0, U1 = -53.2, 49.0       # ends of the concourse box
CROWN, SHOULDER = RAIL+12.2, PLAT+2.6
BR = (-52.3, -46.3)        # footbridges
BH = 2.6                   # eave of the bridge roof over its floor

core = scene.part('Edificios', 'Estación San Isidro · w684889038')
supports = scene.part('Estructura', 'Columnas y cabezales')
deck = scene.part('Estructura', 'Mid Nervios y vigas del tablero')
shell = scene.part('Cubierta', 'Cubierta arqueada')
truss = scene.part('Cubierta', 'Mid Cerchas y correas')
skin = scene.part('Cubierta', 'Near Ondas y diagonales de la cubierta')
fit = scene.part('Estación', 'Mid Pantallas y remates')
fine = scene.part('Estación', 'Near Juntas, barandas y lamas')
lanes = union_all([scene.lanes('eastbound'), scene.lanes('westbound')])


def louvres(part, near, p, q, y0, y1, h, out, back=True, step=.2, frame=1.6):
    """Band of horizontal louvres from p to q; its base runs from y0 to y1."""
    n = max(1, round(hypot(q[0]-p[0], q[1]-p[1])/frame))
    pt = lambda t, z, d=0: (p[0]+(q[0]-p[0])*t+out[0]*d, p[1]+(q[1]-p[1])*t+out[1]*d, y0+(y1-y0)*t+z)
    if back:
        sheet2(part, LOUVRE_FAR, [pt(0, 0), pt(1, 0), pt(1, h), pt(0, h)], (*out, 0), t=.03)
    m = max(2, round(h/step))
    for k in range(m):
        z = h*k/m
        face(near, LOUVRE, [pt(0, z, .1), pt(1, z, .1), pt(1, z+h/m*.9, .01), pt(0, z+h/m*.9, .01)], (*out, .6))
    for k in range(n+1):
        bar(near if k % 3 else part, FRAME, pt(k/n, 0, .06), pt(k/n, h, .06), .07)
    for z in (0, h):
        bar(part, FRAME, pt(0, z, .05), pt(1, z, .05), .08)


def handrail(part, pts, bars=(.5, 1.0), color=FRAME):
    for p, q in zip(pts, pts[1:]):
        for h in bars:
            bar(part, color, (p[0], p[1], p[2]+h), (q[0], q[1], q[2]+h), .05)
        n = max(1, ceil(hypot(q[0]-p[0], q[1]-p[1])/1.8))
        for k in range(n+1):
            c = [p[i]+(q[i]-p[i])*k/n for i in range(3)]
            bar(part, color, (c[0], c[1], c[2]-.05), (c[0], c[1], c[2]+max(bars)), .05)


def vault(part, col, back, axis_pts, half, rise, n=8, ribs=None, rib=STEEL, every=3.0, t=.06):
    """Curved canopy along a path of (u, v, eave height) points."""
    def ring(i, k=0):
        a, b = axis_pts[max(0, i-1)], axis_pts[min(len(axis_pts)-1, i+1)]
        d = hypot(b[0]-a[0], b[1]-a[1])
        nx, ny = -(b[1]-a[1])/d, (b[0]-a[0])/d
        c = axis_pts[i]
        out = []
        for j in range(n+1):
            s = -1+2*j/n
            out.append((c[0]+nx*s*half, c[1]+ny*s*half, c[2]+rise*(1-s*s)**.7-k))
        return out
    rings = [ring(i) for i in range(len(axis_pts))]
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(n):
            sheet2(part, col, [r0[j], r1[j], r1[j+1], r0[j+1]], (0, 0, 1), back, t)
    if ribs:
        for i, (a, b) in enumerate(zip(axis_pts, axis_pts[1:])):
            m = max(1, round(hypot(b[0]-a[0], b[1]-a[1])/every))
            for k in range(m+(i == len(axis_pts)-2)):
                f = k/m
                r = [tuple(p[c]+(q[c]-p[c])*f-(.14 if c == 2 else 0) for c in range(3)) for p, q in zip(rings[i], rings[i+1])]
                for p, q in zip(r, r[1:]):
                    bar(ribs, rib, p, q, .1, .14)
        for j in (0, n):
            for r0, r1 in zip(rings, rings[1:]):
                bar(ribs, rib, r0[j], r1[j], .12, .18)
    return rings


def flights(part, u0, u1, v0, v1, y0, y1, n=2, land=1.4, slab=None):
    """Stair along u with landings between n flights. Returns the profile."""
    prof = [(u0, y0)]
    run = (abs(u1-u0)-land*(n-1))/n
    d = 1 if u1 > u0 else -1
    u = u0
    for f in range(n):
        ya, yb = y0+(y1-y0)*f/n, y0+(y1-y0)*(f+1)/n
        k = max(1, round((yb-ya)/.17))
        for i in range(k):
            a, b = u+d*run*i/k, u+d*run*(i+1)/k
            y = ya+(yb-ya)*(i+1)/k
            box(part, CONC, a, b, v0, v1, y-.42, y, top=STEP_C)
        if slab:
            ramp(slab, CONC_D, u, u+d*run, v0, v1, ya-.6, yb-.6, ya-.25, yb-.25)
        u += d*run
        prof.append((u, yb))
        if f < n-1:
            box(slab or part, CONC, u, u+d*land, v0, v1, yb-.5, yb, top=STEP_C)
            u += d*land
            prof.append((u, yb))
    return prof


# Supports -------------------------------------------------------------------------
for i, u in enumerate(XS):
    top = SOFFIT-.3
    e, tip = (BOX, 1.5) if i == 0 else (OUT+.5, 1.5)
    if i == 7:          # tapered beam flush with the east face
        u, e, tip = U1-1.5, BOX, .5
    st = [(-e, tip), (-3.0, 1.8), (3.0, 1.8), (e, tip)]
    for (a, da), (b, db) in zip(st, st[1:]):
        lo = [(u-1.2, a, top-da), (u+1.2, a, top-da), (u+1.2, b, top-db), (u-1.2, b, top-db)]
        hexa(supports, CONC, lo, [(p, q, top) for p, q, _ in lo])
    box(supports, CONC_D, u-.9, u+.9, -BOX, BOX, top, SOFFIT)
    for v in (-1.25, 1.25):
        assert Point(G(u, v)).distance(lanes) > 1.6
        post(supports, CONC, u, v, foot(u, v), top-1.7, .85, 12)
        for k in range(1, 6):
            y = walk(u, v)+k*1.2
            if y < top-2:
                post(fine, CONC_D, u, v, y, y+.03, .812, 16)
    for s in (-1, 1):
        if i in (0, 7):     # footbridges at the west end, plain beam at the east end
            continue
        for v in (9.0, 10.7):
            post(supports, CONC, u, s*v, top, PLAT-.4, .42, 8)


# Deck -----------------------------------------------------------------------------
box(core, SOFF, U0, U1, -BOX, BOX, SOFFIT, FLOOR, top=FLOOR_C)
n = 22
for k in range(n+1):
    v = -BOX+.2+(2*BOX-.4)*k/n
    box(deck if k % 2 else fine, RIB, U0+.2, U1-.2, v-.08, v+.08, SOFFIT-.42, SOFFIT)
    box(fine, STEEL_D, U0+.2, U1-.2, v-.16, v+.16, SOFFIT-.46, SOFFIT-.42)
for a, b in zip(XS, XS[1:]):
    for k in (1, 2, 3):
        u = a+BAY*k/4
        box(deck, STEEL_D, u-.12, u+.12, -BOX, BOX, SOFFIT-.5, SOFFIT)
# The gap between the two girders stays closed above the concourse.
box(core, CONC_D, U0, U1, -1.2, 1.2, GIRDER+.5, GIRDER+1.0)
for s in (-1, 1):
    box(core, CONC_D, U0, U1, s*4.1, s*CLEAR, GIRDER+.95, RAIL-.2)


# Platforms ------------------------------------------------------------------------
for s, ref, name in ((1, 'w684889030', 'Andén sur'), (-1, 'w684889031', 'Andén norte')):
    plat = scene.part('Estación', f'{name} · {ref}')
    box(plat, CONC_D, U0, U1, s*CLEAR, s*BOX, PLAT-.35, PLAT, top=PLAT_C)
    box(fine, F('dcb02e', 'tactile'), U0+.5, U1-.5, s*(CLEAR+.35), s*(CLEAR+.95), PLAT, PLAT+.015)
    box(core, CLAD_D, U0, U1, s*CLEAR, s*(CLEAR+.25), FLOOR, PLAT-.35)


# Concourse box --------------------------------------------------------------------
def clad(w, y0, y1, holes=(), s0=0, s1=None, bands=(1.3, 2.3, 3.6, 4.5)):
    """Wall in alternating light and grey horizontal bands."""
    cuts = [y0]+[y0+b for b in bands if y0+b < y1-.1]+[y1]
    for k, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
        col = BAND if k % 2 else CLAD
        part = [(a, b, max(lo, c), min(hi, d)) for a, b, c, d, *_ in holes if c < hi and d > lo]
        rows = sorted({lo, hi, *[y for h in part for y in h[2:]]})
        end = w.w if s1 is None else s1
        for r0, r1 in zip(rows, rows[1:]):
            s = s0
            for a, b in sorted((h[0], h[1]) for h in part if h[2] <= r0+1e-6 and h[3] >= r1-1e-6)+[(end, end)]:
                if a-s > .01:
                    w.quad(col, s, a, r0, r1)
                s = max(s, b)
    for a, b, lo, hi, depth, kind in holes:
        w.reveal(CLAD_D, a, b, lo, hi, 0, -depth, floor=kind != 'open')
        w.inset(kind, a, b, lo, hi, 0, -depth)
    for y in cuts[1:-1]:
        s = s0
        for a, b in sorted((h[0], h[1]) for h in holes if h[2] < y < h[3])+[(w.w if s1 is None else s1,)*2]:
            if a-s > .05:
                w.quad(JOINT, s, a, y-.02, y+.02, .012, w.near)
            s = max(s, b)


GAL = {-1: [(XS[1]+1.5, XS[3]-1.5), (XS[4]+1.5, XS[6]+1.0)], 1: [(XS[1]+1.5, XS[3]+1.0), (XS[4]+1.5, XS[6]-1.5)]}
for s in (-1, 1):
    w = Wall(core, fit, fine, (U0, s*BOX), (U1, s*BOX), (0, s))
    holes = [(BR[0]-U0+.25, BR[1]-U0-.25, FLOOR, FLOOR+BH-.1, .3, 'open')]
    for a, b in zip(XS[1:], XS[2:]):
        c = (a+b)/2-U0
        if any(g0 < (a+b)/2 < g1 for g0, g1 in GAL[s]):
            holes.append((c-2.5, c+2.5, FLOOR+1.0, FLOOR+2.6, .3, 'glass'))
        else:
            holes.append((c-1.6, c+1.6, FLOOR+2.6, FLOOR+4.2, .3, 'louvre'))
    clad(w, FLOOR, PLAT, holes)
    box(core, CONC, U0, U1, s*(BOX-.4), s*(BOX+.1), FLOOR-.75, FLOOR+.05)

for e, o in ((U0, -1), (U1, 1)):
    w = Wall(core, fit, fine, (e, -BOX), (e, BOX), (o, 0))
    if o > 0:
        holes = [(BOX-5.6, BOX-3.8, FLOOR+1.3, FLOOR+3.1, .3, 'louvre'), (BOX+3.8, BOX+5.6, FLOOR+1.3, FLOOR+3.1, .3, 'louvre')]
    else:
        holes = [(BOX-1.5, BOX+1.5, FLOOR+1.0, FLOOR+2.5, .3, 'louvre'),
                 (BOX-7.2, BOX-5.0, FLOOR, FLOOR+2.5, .8, 'lobby'), (BOX+5.0, BOX+7.2, FLOOR, FLOOR+2.5, .8, 'lobby')]
    clad(w, FLOOR, GIRDER-.05, holes)
    for s0, s1 in ((0, BOX-CLEAR), (BOX+CLEAR, 2*BOX)):
        clad(w, GIRDER-.05, PLAT, (), s0, s1, bands=(.5, 1.4))
    tv = sorted(L(c)[1] for _, c, _ in rail_at(scene, *G(e-o*3, 0))[:2])
    for s0, s1 in ((-CLEAR, tv[0]-1.7), (tv[0]+1.7, tv[1]-1.7), (tv[1]+1.7, CLEAR)):
        w.fill(CLAD, GIRDER-.05, RAIL-.2, (), BOX+s0, BOX+s1, thick=.25, inner=CLAD_D)
    for c in tv:
        for k in (-1, 1):
            q = [(e, c+k*1.7, GIRDER-.05), (e, c+k*1.08, GIRDER-.05), (e, c+k*1.08, GIRDER), (e, c+k*1.7, RAIL-.66)]
            sheet2(core, CLAD, q, (o, 0, 0), CLAD_D, .2)
    for s in (-1, 1):     # softened corner pilaster
        post(fit, CLAD, e-o*.35, s*(BOX-.35), FLOOR-.3, PLAT, .5, 10)


# Side galleries on the projecting crossbeams ---------------------------------------
for s in (-1, 1):
    for g0, g1 in GAL[s]:
        box(core, SOFF, g0, g1, s*BOX, s*OUT, PLAT-.4, PLAT, top=PLAT_C)
        box(core, CLAD, g0, g1, s*(OUT-.15), s*(OUT+.05), PLAT-.9, PLAT+.9)
        box(core, CLAD, g0, g1, s*(OUT-.15), s*(OUT+.05), PLAT+2.3, PLAT+2.8)
        box(core, GLASS, g0+.3, g1-.3, s*(OUT-.4), s*(OUT-.3), PLAT+.9, PLAT+2.3)
        k = round((g1-g0)/1.5)
        for i in range(k+1):
            u = g0+.1+(g1-g0-.2)*i/k
            box(fit, FRAME, u-.06, u+.06, s*(OUT-.3), s*(OUT-.05), PLAT+.9, PLAT+2.3)
        box(fine, FRAME, g0, g1, s*(OUT-.3), s*(OUT-.1), PLAT+1.9, PLAT+1.98)
        for e, o in ((g0, -1), (g1, 1)):
            w = Wall(core, fit, fine, (e, s*BOX), (e, s*OUT), (o, 0))
            w.fill(CLAD, PLAT-.9, PLAT+2.8, [(.4, w.w-.4, PLAT+.9, PLAT+2.3, .3, 'glass')], jamb=CLAD_D, thick=.2, inner=CLAD_D)
        mid = s*(BOX+OUT)/2
        vault(core, ROOF, ROOF_IN, [(g0-.2, mid, PLAT+2.8), (g1+.2, mid, PLAT+2.8)], (OUT-BOX)/2+.2, .5, 6, fit, every=4)
        for e, o in ((g0, -1), (g1, 1)):
            pts = [(e, mid+(-1+2*j/6)*(OUT-BOX)/2, PLAT+2.8+.5*(1-(-1+2*j/6)**2)**.7) for j in range(7)]
            face(fit, CLAD_D, pts, (o, 0, 0))
        for i in range(1, 10):
            u = g0+(g1-g0)*i/10
            box(fine, RIB, u-.1, u+.1, s*BOX, s*(OUT-.15), PLAT-.75, PLAT-.4)
    # open balconies over the remaining crossbeam ends
    for u in XS[1:7]:
        if any(g0-1.3 < u < g1+1.3 for g0, g1 in GAL[s]):
            continue
        box(core, CONC, u-1.2, u+1.2, s*BOX, s*(OUT+.4), PLAT-1.3, PLAT, top=PLAT_C)
        handrail(fine, [(u-1.0, s*BOX, PLAT), (u-1.0, s*(OUT+.2), PLAT), (u+1.0, s*(OUT+.2), PLAT), (u+1.0, s*BOX, PLAT)])


# Platform cabins and side screens --------------------------------------------------
CAB = {-1: [(U1-9.5, U1-.6), (U0+8.5, U0+15)], 1: [(U1-8.6, U1-.6), (U0+8.5, U0+15)]}
for s in (-1, 1):
    for c0, c1 in CAB[s]:
        v0, v1 = s*5.6, s*(BOX-.05)
        box(core, CLAD_D, c0, c1, v0, v1, PLAT+3.0, PLAT+3.25, top=ROOF)
        for p, q, o in (((c0, v1), (c1, v1), (0, s)), ((c0, v0), (c1, v0), (0, -s)), ((c0, v0), (c0, v1), (-1, 0)), ((c1, v0), (c1, v1), (1, 0))):
            w = Wall(core, fit, fine, p, q, o)
            w.fill(CLAD, PLAT, PLAT+3.0, [(.25, w.w-.25, PLAT+1.1, PLAT+2.2, .2, 'glass')], jamb=CLAD_D)
            for k in range(5):
                w.quad(JOINT, 0, w.w, PLAT+2.35+k*.13, PLAT+2.39+k*.13, .012, fine)
    edges = sorted([U0, U1, *[c for g in GAL[s] for c in g]])
    for a, b in zip(edges[::2], edges[1::2]):
        v = s*(BOX-.08)
        louvres(fit, fine, (a, v), (b, v), PLAT+.1, PLAT+.1, 1.1, (0, s), step=.18)
        louvres(fit, fine, (a, v), (b, v), PLAT+2.6, PLAT+2.6, 1.3, (0, s), step=.18)
        k = max(1, round((b-a)/1.6))
        for i in range(k+1):
            u = a+(b-a)*i/k
            bar(fit if i % 2 == 0 else fine, WHITE, (u, v-s*.08, PLAT), (u, v-s*.08, PLAT+4.0), .1)
            if i < k and i % 2 == 0:
                bar(fine, WHITE, (u, v-s*.08, PLAT+1.2), (u+(b-a)/k, v-s*.08, PLAT+2.6), .06)
    for e in (U0+.1, U1-.1):
        handrail(fine, [(e, s*(CLEAR+.1), PLAT), (e, s*(BOX-.1), PLAT)], (.15, .6, 1.1), WHITE)
    for a in XS[1:6]:
        box(fine, M('f2f0e6'), a+3, a+9, s*6.6, s*6.75, PLAT+3.6, PLAT+3.68)


# Canopy ---------------------------------------------------------------------------
def arch(v):
    t = min(1, abs(v)/HALF)
    return SHOULDER+(CROWN-SHOULDER)*(1-t**2.2)**.55


def normal(v):
    e = .05
    a, b = max(-HALF, v-e), min(HALF, v+e)
    g = (arch(b)-arch(a))/(b-a)
    n = hypot(g, 1)
    return (0, -g/n, 1/n)


W0, W1 = -55.5, 54.5       # tips of the crown
NV = 24
vs = [-HALF*cos(pi*i/NV) for i in range(NV+1)]
cut = lambda v: 8.0*(abs(v)/HALF)**2.6       # the eaves stop short of the crown
west = lambda v: W0+cut(v)
east = lambda v: W1-cut(v)
inner = [XS[2], XS[5]]


def glazed(vm):
    return abs(vm) < 2.0 or 9.8 < abs(vm) < 11.8


for i in range(NV):
    a, b = vs[i], vs[i+1]
    vm = (a+b)/2
    g = glazed(vm)
    sa = [west(a)]+[u for u in inner if west(a)+1 < u < east(a)-1]+[east(a)]
    sb = [west(b)]+[u for u in inner if west(a)+1 < u < east(a)-1]+[east(b)]
    for k in range(len(sa)-1):
        q = [(sa[k], a, arch(a)), (sa[k+1], a, arch(a)), (sb[k+1], b, arch(b)), (sb[k], b, arch(b))]
        sheet2(shell, SKY if g else ROOF, q, normal(vm), SKY_IN if g else ROOF_IN, .08)
for end in (west, east):
    pts = [(end(v), v, arch(v)) for v in vs]
    for p, q in zip(pts, pts[1:]):
        bar(truss, STEEL, p, q, .2, .35)
for s in (-1, 1):
    bar(truss, STEEL, (west(HALF), s*HALF, SHOULDER), (east(HALF), s*HALF, SHOULDER), .2, .35)
u = W0+1
while u < W1-1:
    for i in range(0, NV, 2):
        a, b = vs[i], vs[i+2]
        if max(west(a), west(b)) < u < min(east(a), east(b)):
            na, nb = normal(a), normal(b)
            pa, pb = (a+na[1]*.04, arch(a)+na[2]*.04), (b+nb[1]*.04, arch(b)+nb[2]*.04)
            face(skin, M('90959a'), [(u-.06, *pa), (u+.06, *pa), (u+.06, *pb), (u-.06, *pb)], (0, na[1]+nb[1], 1))
    u += 1.3


def chord(v, depth=0):
    n = normal(v)
    return v-n[1]*(.25+depth), arch(v)-n[2]*(.25+depth)


def truss_at(u, part, depth=1.3, reach=HALF-.6, n=14):
    top = [chord(-reach+2*reach*k/n) for k in range(n+1)]
    bot = [chord(-reach+2*reach*(k+.5)/n, depth*(1-.5*abs((k+.5)/n*2-1)**3)) for k in range(n)]
    for p, q in zip(top, top[1:]):
        bar(part, WHITE, (u, *p), (u, *q), .2)
    for p, q in zip(bot, bot[1:]):
        bar(part, WHITE, (u, *p), (u, *q), .2)
    for k in range(n):
        web = skin if part is truss else part
        bar(web, WHITE, (u, *top[k]), (u, *bot[k]), .1)
        bar(web, WHITE, (u, *bot[k]), (u, *top[k+1]), .1)


CV = 7.7
for i, u in enumerate(XS):
    reach = HALF-.6 if west(HALF) < u < east(HALF) else 10.0
    truss_at(u, truss, 1.3, reach)
    for s in (-1, 1):
        head = PLAT+4.3
        box(truss, WHITE, u-.3, u+.3, s*CV-.3, s*CV+.3, PLAT, head)
        for dv, du in ((-3.6, 0), (0, 0), (min(3.4, reach-CV), 0), (0, -3.2), (0, 3.2)):
            v, y = chord(s*(CV+dv), 1.0 if du == 0 else .2)
            if west(v) < u+du < east(v):
                bar(truss, WHITE, (u, s*CV, head-.1), (u+du, v, y), .24)
    if i < 7:
        um = u+BAY/2
        truss_at(um, skin, 1.0, HALF-.7 if west(HALF) < um < east(HALF) else 10.5, 12)
        for k in range(-3, 3):      # plan bracing
            a, b = chord(k*3.2, .1), chord(k*3.2+3.2, .1)
            if west(a[0]) < u and west(b[0]) < u and east(a[0]) > u+BAY and east(b[0]) > u+BAY:
                bar(skin, WHITE, (u, *a), (um, *b), .07)
                bar(skin, WHITE, (um, *b), (u+BAY, *a), .07)
truss_at(W0+1.5, truss, 1.1, 6.3, 8)
truss_at(W1-1.5, truss, 1.1, 6.3, 8)
for i in range(1, NV):
    v, y = chord(vs[i], -.08)
    bar(truss if i % 2 else skin, STEEL, (west(vs[i])+.1, v, y), (east(vs[i])-.1, v, y), .1, .16)
for s in (-1, 1):
    v, y = chord(s*CV, 1.1)
    bar(truss, WHITE, (XS[0], v, y), (XS[7], v, y), .25, .4)
    bar(truss, WHITE, (XS[0], s*CV, PLAT+4.1), (XS[7], s*CV, PLAT+4.1), .2, .3)


# Footbridges ----------------------------------------------------------------------
def bridge(ref, name, s, v1, pier_v):
    part = scene.part('Edificios', f'{name} · {ref}')
    mid = scene.part('Accesos', f'Mid Remates {name}')
    near = scene.part('Accesos', f'Near Detalles {name}')
    u0, u1 = BR
    a, b = sorted((s*BOX, s*v1))
    box(part, SOFF, u0, u1, a, b, SOFFIT, FLOOR, top=FLOOR_C)
    for u in (u0+.15, (u0+u1)/2, u1-.15):
        box(part, STEEL, u-.15, u+.15, a, b, SOFFIT-.7, SOFFIT)
    k = round((b-a)/1.4)
    for i in range(k):
        v = a+(b-a)*(i+.5)/k
        box(mid, RIB, u0+.3, u1-.3, v-.08, v+.08, SOFFIT-.35, SOFFIT)
    for u, o in ((u0+.1, -1), (u1-.1, 1)):
        box(part, STEEL, u-.1, u+.1, a, b, FLOOR, FLOOR+.3)
        louvres(mid, near, (u, a), (u, b), FLOOR+.3, FLOOR+.3, 1.2, (o, 0), back=False, step=.15, frame=2.2)
        # open upper band: slats cover 45% and leave a clear gap for daylight
        for z0, z1, m in ((FLOOR+1.5, FLOOR+1.7, 1), (FLOOR+2.1, FLOOR+BH, 3)):
            for j in range(m):
                z, dz = z0+(z1-z0)*j/m, (z1-z0)/m*.45
                sheet2(mid, LOUVRE, [(u+o*.1, a, z), (u+o*.1, b, z), (u+o*.01, b, z+dz), (u+o*.01, a, z+dz)], (o, 0, .6), t=.01)
            box(mid, FRAME, u-.04, u+.04, a, b, z1-.04, z1+.04)
        nf = max(1, round((b-a)/2.2))
        for j in range(nf+1):
            v = a+(b-a)*j/nf
            bar(near if j % 3 else mid, FRAME, (u+o*.06, v, FLOOR+1.5), (u+o*.06, v, FLOOR+BH), .07)
        box(part, LOUVRE_FAR, u-o*.12, u-o*.08, a, b, FLOOR+.3, FLOOR+1.5)
        for i in range(0, k, 2):
            v = a+(b-a)*i/k
            bar(mid, STEEL_D, (u-o*.15, v, FLOOR), (u-o*.15, v, FLOOR+BH), .14)
    um = (u0+u1)/2
    vault(part, M('9a9ea0'), CANOPY_IN, [(um, a, FLOOR+BH), (um, b, FLOOR+BH)], 3.15, 1.3, 10, mid, every=2.6)
    box(near, M('f2f0e6'), um-.1, um+.1, a+1, b-1, FLOOR+BH+.6, FLOOR+BH+.68)
    # pier at the outer kerb
    pv = s*pier_v
    assert Point(G(um, pv)).distance(lanes) > 1.3
    if s < 0:           # one slender column with a tapered head
        post(part, CONC, um, pv, foot(um, pv), SOFFIT-1.6, .55, 14)
        ring = lambda d, w, y: [(um-d, pv-w, y), (um+d, pv-w, y), (um+d, pv+w, y), (um-d, pv+w, y)]
        hexa(part, CONC, ring(.6, .6, SOFFIT-1.9), ring(2.6, .7, SOFFIT-.7))
        return part, mid, near
    post(part, CONC, um, pv, foot(um, pv), SOFFIT-1.4, .65, 14)
    box(part, CONC, u0, u1, pv-.7, pv+.7, SOFFIT-1.5, SOFFIT-.7)
    return part, mid, near


# Access stairs and lift towers ----------------------------------------------------
def lift(part, mid, near, u0, u1, v0, v1, door, over=1.5):
    """Glazed lift tower with braced faces. door: index of the face with the ground door."""
    u0, u1, v0, v1 = min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1)
    ring = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    g = max(walk(*p) for p in ring)
    low = min(foot(*p) for p in ring)
    top = FLOOR+BH+over-1.0     # solid cap over the glazing
    box(part, CLAD, u0-.15, u1+.15, v0-.15, v1+.15, top, top+1.3, top=CANOPY)
    pale = M('c4c8c6')
    box(part, CONC_D, u0-.15, u1+.15, v0-.15, v1+.15, low, g+.05, top=STEP_C, under=False)
    box(part, SCREEN, u0+.25, u1-.25, v0+.25, v1-.25, g, top, top=CANOPY)
    for p in ring:
        box(part, pale, p[0]-.12, p[0]+.12, p[1]-.12, p[1]+.12, g, top)
    n = round((top-g)/2.4)
    for i in range(4):
        p, q = ring[i], ring[(i+1) % 4]
        for k in range(n):
            ya, yb = g+(top-g)*k/n, g+(top-g)*(k+1)/n
            bar(mid, pale, (*p, yb), (*q, yb), .14)
            if k == 0 and i == door:
                m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
                d = axis(p, q)
                c = ((u0+u1)/2, (v0+v1)/2)
                o = (m[0]-c[0], m[1]-c[1])
                ln = hypot(*o)
                o = (o[0]/ln, o[1]/ln)
                w = Wall(part, mid, near, (m[0]-d[0]*.7, m[1]-d[1]*.7), (m[0]+d[0]*.7, m[1]+d[1]*.7), o)
                w.block(pale, -.15, 1.55, g, g+2.35, -.3, .1)
                w.quad(M('8d9497'), .1, 1.3, g+.05, g+2.15, .12)
                w.quad(STEEL_D, .69, .71, g+.05, g+2.15, .13, near)
                w.block(pale, -.5, 1.9, g+2.45, g+2.6, -.2, 1.0, mid)
                continue
            bar(mid, pale, (*p, ya), (*q, yb), .1)
            bar(near, pale, (*q, ya), (*p, yb), .1)
    return top


def access(ref, name, ent, head, s, front, back, flights_n):
    """Stair from the entrance toward the bridge head, under a curved canopy."""
    part = scene.part('Edificios', f'{name} · {ref}')
    mid = scene.part('Accesos', f'Mid Remates {name}')
    near = scene.part('Accesos', f'Near Detalles {name}')
    eu, ev = L(scene.spot(ent))
    g = scene.walk_y(*scene.spot(ent))
    d = 1 if head > eu else -1
    low = min(foot(u, v) for u in (eu, head) for v in (front, back))
    va, vb = sorted((front+.5, back-.5))
    vm = (va+vb)/2
    # slab inside the mapped outline, which the street scene leaves open
    prism(part, CONC_D, scene.outline(ref).buffer(.05, join_style='mitre'), low, lambda x, z: scene.walk_y(x, z)-.02, top=STEP_C)
    # threshold flush with the sidewalk at the mapped entrance
    box(part, CONC_D, eu-d*.3, eu+d*1.0, va, vb, low, g, top=STEP_C, under=False)
    k0, k1 = eu+d*1.0, head-d*.8
    prof = flights(mid, k0, k1, va, vb, g, FLOOR, flights_n, 1.6, part)
    box(part, CONC_D, k1, head, va, vb, FLOOR-.5, FLOOR, top=STEP_C)
    full = [(eu, g)]+prof+[(head, FLOOR)]
    # recessed wall under the upper flights
    for (a, ya), (b, yb) in zip(full[2:], full[3:]):
        ramp(part, C('7d7b76'), a, b, va+1.0, vb-1.0, low, low, ya-.55, yb-.55, under=False)
    for (a, ya), (b, yb) in zip(full[1:], full[2:]):
        for v in (va, vb):
            ramp(mid, CONC, a, b, v-.12, v+.12, ya-.65, yb-.65, ya+.15, yb+.15)
    for v in (va+.1, vm, vb-.1):
        handrail(near, [(u, v, y) for u, y in prof], (.35, .65, 1.0))
    H = 2.8
    path = [(eu-d*.4, vm, g+H), (k0, vm, g+H), (k1, vm, FLOOR+H), (head, vm, FLOOR+H)]
    half = (vb-va)/2+.35
    vault(part, WARM if s > 0 else M('c4b48a'), CANOPY_IN if s > 0 else M('8f8468'), path, half, .8, 8, mid, every=3.5)
    for v, o in ((va-.05, -1), (vb+.05, 1)):
        seen = o == -s
        line = [(k0, g), (k1, FLOOR), (head, FLOOR)]
        for (a, ya), (b, yb) in zip(line, line[1:]):
            if seen:
                louvres(mid, near, (a, v), (b, v), ya-.3, yb-.3, 1.7, (0, o), step=.15, frame=2.4)
            else:
                ramp(part, CLAD_D, a, b, v-.06, v+.06, ya-.3, yb-.3, ya+1.3, yb+1.3)
            k = max(1, round(abs(b-a)/3))
            for i in range(k+1):
                u, y = a+(b-a)*i/k, ya+(yb-ya)*i/k
                if i < k or b == head:
                    bar(mid, STEEL_D, (u, v, y), (u, v, y+H+.15), .14)
                if i < k and seen:
                    bar(near, STEEL_D, (u, v, y+1.4), (u+(b-a)/k, v, y+(yb-ya)/k+H), .07)
            bar(mid, STEEL_D, (a, v, ya+H), (b, v, yb+H), .14, .2)
    return part, mid, near


def head_room(part, mid, near, s, front, back, side):
    """Landing at the outer end of a bridge. side: direction of the stair."""
    u0, u1 = BR
    a, b = sorted((front, back))
    box(part, SOFF, u0, u1, a, b, SOFFIT-.3, FLOOR, top=FLOOR_C)
    um = (u0+u1)/2
    vault(part, M('9a9ea0'), CANOPY_IN, [(um, a, FLOOR+BH), (um, b, FLOOR+BH)], 3.15, 1.3, 10, mid, every=2.6)
    closed = u0 if side > 0 else u1
    o = -side
    louvres(mid, near, (closed-o*.1, a), (closed-o*.1, b), FLOOR+.1, FLOOR+.1, BH-.2, (o, 0), step=.2, frame=2)
    for u in (u0+.1, u1-.1):
        for v in (a+.1, b-.1):
            bar(part, STEEL, (u, v, FLOOR), (u, v, FLOOR+BH), .2)
    box(part, CLAD_D, u0, u1, back-s*.2, back, FLOOR, FLOOR+BH)
    pts = [(um+(-1+2*j/8)*3.1, back, FLOOR+BH+1.28*(1-(-1+2*j/8)**2)**.7) for j in range(9)]
    sheet2(part, CLAD_D, pts, (0, s, 0))
    for u in (u0+.6, u1-.6) if s > 0 else ():
        post(part, CONC, u, back-s*.6, foot(u, back-s*.6), SOFFIT-.3, .4, 12)


# North side: the stair climbs west to a bridge head on one column.
p, m, n_ = bridge('w684889036', 'Puente norte', -1, 22.5, 26.0)
head_room(p, m, n_, -1, -22.5, -28.3, 1)
ap, am, an = access('w1324835892', 'Acceso norte', 'n6417126127', BR[1], -1, -22.7, -28.3, 3)

# South side: the stair climbs east; the lift stands east of the bridge head.
p, m, n_ = bridge('w684889037', 'Puente sur', 1, 22.9, 23.3)
head_room(p, m, n_, 1, 22.9, 28.1, -1)
ap, am, an = access('w1324835893', 'Acceso sur', 'n6417126124', BR[0], 1, 22.9, 28.1, 2)
lift(ap, am, an, -45.9, -42.7, 24.9, 28.1, 0)
box(p, SOFF, -46.4, -45.8, 25.3, 27.7, SOFFIT, FLOOR, top=FLOOR_C)
box(p, CLAD_D, -46.4, -45.6, 25.3, 27.7, FLOOR, FLOOR+2.7)


# Stairs into the median -----------------------------------------------------------
for s, ref, name in ((-1, 'w1324835884', 'Escalera norte de la isleta'), (1, 'w1324835887', 'Escalera sur de la isleta')):
    part = scene.part('Accesos', f'{name} · {ref}')
    mid = scene.part('Accesos', f'Mid Peldaños {name}')
    near = scene.part('Accesos', f'Near Barandas {name}')
    vm = s*6.1
    va, vb = vm-1.2, vm+1.2
    k1, k0 = U0-1.4, U0-14.6
    g = walk(k0, vm)
    box(part, CONC_D, k1, U0, va, vb, FLOOR-.5, FLOOR, top=STEP_C)
    prof = flights(mid, k0, k1, va, vb, g, FLOOR, 2, 1.5, part)
    box(part, CONC_D, k0-1.2, k0, va, vb, foot(k0, vm), g, top=STEP_C, under=False)
    for v in (va, vb):
        for (a, ya), (b, yb) in zip(prof, prof[1:]):
            ramp(mid, CONC, a, b, v-.1, v+.1, ya-.6, yb-.6, ya+.2, yb+.2)
        handrail(near, [(u, v, y) for u, y in prof]+[(U0, v, FLOOR)], (.4, .7, 1.05))
    handrail(near, [(u, vm, y) for u, y in prof], (1.0,))
    for u, y in (prof[1], prof[2], (k1+.3, FLOOR)):
        post(part, CONC, u, vm, foot(u, vm), y-.5, .3, 10)
    H = 2.9
    vc = s*6.8          # broad canopy overhanging toward the road
    path = [(k0-2.0, vc, g+H), (k0-.5, vc, g+H), (k0+.8, vc, g+H+.3), (k1-.8, vc, FLOOR+H-.2), (k1+.4, vc, FLOOR+H), (U0, vc, FLOOR+H)]
    vault(part, M('cfd2d2'), CANOPY_IN, path, 2.3, .35, 6, mid, WHITE, every=2.4)
    for (a, _, ya), (b, _, yb) in zip(path, path[1:]):
        k = max(1, round((b-a)/4.5)) if b-a > 1.4 else 0
        for i in range(k):
            u, y = a+(b-a)*i/k, ya+(yb-ya)*i/k
            for v in (va-.15, vb+.15):
                base = foot(u, v) if u < k0+4 else y-H-.6
                bar(mid, WHITE, (u, v, base), (u, v, y-1.0), .14)
                bar(mid, WHITE, (u, v, y-1.0), (u, v, y+.12), .12)
                bar(near, WHITE, (u, v, y-1.0), (u+1.0, v, y+(yb-ya)/(b-a)+.1), .09)
                bar(near, WHITE, (u, v, y-1.0), (u, vc, y+.25), .09)
            bar(near, WHITE, (u, s*7.45, y-1.0), (u, s*8.8, y), .09)
        for v in (va-.15, vb+.15):
            bar(mid, WHITE, (a, v, ya+.1), (b, v, yb+.1), .12, .16)


# Unmapped canopy over the median west of the stairs, cut off at the scene edge ------
def spine(u):
    # Midpoint of the two outer tracks and the lowest rail there.
    hits = [(L(c)[1], c[2]) for d, c, _ in rail_at(scene, *G(u, 0)) if d < 5]
    return (min(hits)[0]+max(hits)[0])/2, min(h[1] for h in hits)


cover = scene.part('Accesos', 'Cubierta de la isleta')
frame = scene.part('Accesos', 'Mid Postes de la cubierta de la isleta')
brace = scene.part('Accesos', 'Near Riostras de la cubierta de la isleta')
CW, RISE = 7.2, 1.3
us = [-113.5, -106, -98.5, -91, -83.5, -77.5, -73.5, -69.8]
hs = [4.4, 4.4, 4.4, 4.4, 4.4, 4.0, 3.4, 3.0]
path = [(u, spine(u)[0], walk(u, 0)+h) for u, h in zip(us, hs)]
assert all(y+RISE < spine(u)[1]-4.2 for u, _, y in path)
vault(cover, M('cfd2d2'), CANOPY_IN, path, CW, RISE, 10, frame, WHITE, every=4)
lift_at = lambda d: RISE*(1-(d/CW)**2)**.7
for i, (u, c, y) in enumerate(path):
    u = max(u, us[0]+.6) if i else u+4.5       # clear of the viaduct pier near the west end
    for d in (-6.4, -2.8, 2.8, 6.4):
        if i == len(path)-1 and abs(d) > 6:
            continue
        v, top = c+d, y+lift_at(d)-.1
        bar(frame, WHITE, (u, v, foot(u, v)), (u, v, top), .16)
        for du, dv in ((1.2, 0), (-1.2, 0), (0, .7), (0, -.7)):
            bar(brace, WHITE, (u, v, top-1.2), (u+du, v+dv, y+lift_at(d+dv)-.15), .08)
for (a, ca, ya), (b, cb, yb) in zip(path, path[1:]):
    for d in (-6.4, -2.8, 2.8, 6.4):
        bar(frame, WHITE, (a, ca+d, ya+lift_at(d)-.15), (b, cb+d, yb+lift_at(d)-.15), .12, .16)


# Clearances -----------------------------------------------------------------------
def check():
    tracks = [LineString([p[:2] for p in t['points']]) for t in scene.plan['rails']['tracks']]
    keep = lanes.buffer(.6)
    seen = set()
    zone = prep(keep)
    for part in scene.parts:
        for _, f, _ in part.faces:
            for x, z, y in f:
                key = (round(x, 1), round(z, 1), round(y, 1))
                if key in seen:
                    continue
                seen.add(key)
                if RAIL-.01 <= y <= RAIL+5.8 and abs(L((x, z))[1]) < 5:
                    p = Point(x, z)
                    near = min(range(len(tracks)), key=lambda i: tracks[i].distance(p))
                    if tracks[near].distance(p) <= 1.8:
                        r = rail_at(scene, x, z)[0][1][2]
                        assert not r-.01 <= y <= r+5.3, (part.name, L((x, z)), y)
                if y < 98 and zone.contains(Point(x, z)):
                    assert y-scene.road_y(x, z) >= 5, (part.name, L((x, z)), y)
    roofs = []
    for part in scene.parts:
        for _, f, _ in part.faces:
            if min(q[2] for q in f) > 94:
                poly = Polygon([q[:2] for q in f])
                if poly.area > .05:
                    roofs.append(poly)
    tree = STRtree(roofs)
    for ref in scene.plan['replaces']:
        w, n, e, s = scene.outline(ref).bounds
        w, n, e, s = w-.5, n-.5, e+.5, s+.5
        hits = sum(1 for i in range(1, 8) for j in range(1, 8)
                   if len(tree.query(Point(w+(e-w)*i/8, n+(s-n)*j/8), predicate='intersects')))
        print(ref, 'roof hits', hits)
        assert hits >= 8


if __name__ == '__main__':
    check()
    scene.build('Elevated San Isidro station of Metro Line 1 in San Miguelito: barrel-vaulted steel truss canopy, '
                'side screens, clad concourse box on a ribbed deck over paired round columns, two covered footbridges, '
                'two access stairs with curved canopies, a glazed lift tower, two stairs into the median and a canopy over the median. '
                'Heights and widths are estimates.')
