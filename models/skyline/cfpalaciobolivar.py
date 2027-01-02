# SPDX-License-Identifier: GPL-3.0-or-later
"""Casco Antiguo · Palacio Bolívar (r17595349).

Mapped: the outline, the patio hole, three levels, street lines and terrain.
Observed in open photos: the whole west front on Calle 3ra with its bays, two
portals, gate and gables; the free 5.7 m of the south front; the north
return and the sea wing with its awnings, eaves and two piers; the white east
end, the open loggias of the east wing from across the bay; the west and south
sides of the patio.
Inferred: walls to the service yard and to the church, the stair block, the
north and east sides of the patio, the light frame over it, and all sizes that
no photo scales. The mapped terrain falls 2.6 m along the west front, the real
street about 0.6 m, so the low zone steps down bay by bay while string course,
arcade and cornice stay level. The bays on both sides of the free north-west
corner share one level, so plinth, band and window sills run round it in line.

Heights called y are metres over the plinth top at the south-west corner.
"""
from copy import copy
from math import cos, dist, hypot, pi, sin, tau
from pathlib import Path
import sys

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, union_all

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
from casco_kit import Building, Front, arc, shade  # noqa: E402
from street_kit import Scene, polygons  # noqa: E402

REF = 'r17595349'
WALL, WARM, CREAM, PALE = (('Concrete', c) for c in ('ead0a0', 'd8a75c', 'e6d3a4', 'ece5d2'))
WHITE, DIRTY, GREY, WET = (('Concrete', c) for c in ('ebe7dc', 'd3cdbf', '787a7d', '646a72'))
MINT, BLUE, CAST, CARVED, LICHEN = (('Concrete', c) for c in ('b9d8ce', '77828a', 'd2c7b0', 'efe8d9', '9d9a90'))
PIEDRA, TALLA = (('Concrete', c) for c in ('d3c8b3', 'f1ebde'))
IRON, STEEL, BROWN = ('Metal', '1f2326'), ('Metal', '636975'), ('Concrete', '4a2b1c')
MADERA, VIDRIO = ('Metal', '4d3626'), ('Glass', '59605a')         # south front: one glass tone, brown frames
FRAME, NIGHT, PANE, BLIND = ('Metal', '3a302b'), ('Glass', '14191b'), ('Glass', '2c383c'), ('Glass', '8b8a7c')
CRIMSON, ORANGE, TILE = ('Ground', 'a9474f', 'zinc'), ('Ground', 'b5503f', 'zinc'), ('Ground', 'b8603f', 'teja')
SHEET, RUBBLE = ('Ground', '3a3432', 'zinc'), ('Ground', '8f8069', 'stone')
TAN, MARBLE = ('Ground', 'c49c6c', 'paver'), ('Ground', 'd9d4c6', 'slab')

s = Scene(__file__, 1903)
b = Building(s, REF, 'Palacio Bolívar', [5.8, 2.44, .7], WALL)
CORNER = s.walk_y(-1459.59, 1836.37)
Y0 = CORNER+1.45                      # plinth top at the south-west corner
BASE = min(s.ground(*p) for p in b.shape.exterior.coords)-.7-Y0
core = b.core
seen = {}


def parte(name, group='Detalle de fachadas'):
    if name not in seen:
        seen[name] = s.part(group, name)
    return seen[name]


def en(f, part, near=None):
    """The same wall with its faces sent to another part."""
    g = copy(f)
    g.part, g.near = part, near or part
    return g


def muro(p, q, toward=None, away=None):
    """Front along p and q that looks towards a point, or away from it."""
    f = Front(core, b.near, p, q, Y0)
    m, t = f.at(f.width/2, 0), toward or away
    side = (t[0]-m[0])*f.n[0]+(t[1]-m[1])*f.n[1]
    if (side < 0) == (toward is not None):
        f = Front(core, b.near, q, p, Y0)
    return f


def nivel(height):
    return height-Y0


for e in b.edges:
    e.floor = Y0
b.floor = Y0


# Relief, turned pieces and mouldings ---------------------------------------
def prisma(f, color, pts, d0, d1, back=None, side=None):
    """Plate with any outline. Points run clockwise as seen from the street."""
    pts = [p for i, p in enumerate(pts) if dist(p, pts[i-1]) > 2e-3]
    f.part.face(color, *[f.at(*p, d1) for p in pts])
    for p, q in zip(pts, pts[1:]+pts[:1]):
        f.part.face(side or color, f.at(*p, d0), f.at(*q, d0), f.at(*q, d1), f.at(*p, d1))
    if back:
        f.part.face(back, *[f.at(*p, d0) for p in reversed(pts)])


def doble(half, c, y=0, k=1):
    """Mirror a half outline given from the foot to the top as (offset, height)."""
    left = [(c-u*k, y+v) for u, v in half]
    right = [(c+u*k, y+v) for u, v in reversed(half)]
    return left+right


def cinta(f, color, path, w, d0, d1, ends=True):
    """Moulding of height w that grows outward from a path drawn left to right."""
    out = []
    for i, p in enumerate(path):
        a, c = path[max(0, i-1)], path[min(len(path)-1, i+1)]
        k = hypot(c[0]-a[0], c[1]-a[1])
        out.append((p[0]-(c[1]-a[1])/k*w, p[1]+(c[0]-a[0])/k*w))
    for p, q, r, t in zip(path, path[1:], out[1:], out):
        f.part.face(color, *[f.at(*v, d1) for v in (q, p, t, r)])
        f.part.face(color, f.at(*t, d0), f.at(*r, d0), f.at(*r, d1), f.at(*t, d1))
        f.part.face(color, f.at(*q, d0), f.at(*p, d0), f.at(*p, d1), f.at(*q, d1))
    if ends:
        for p, t, flip in ((path[0], out[0], 1), (path[-1], out[-1], -1)):
            f.part.face(color, *[f.at(*v) for v in ((*p, d0), (*t, d0), (*t, d1), (*p, d1))][::flip])


def torno(part, color, f, u, d, rows, sides=8, flute=0, phase=0, top=True):
    """Turned piece standing at (u, d). rows are (radius, height)."""
    rings = []
    for r, y in rows:
        rings.append([f.at(u+r*(1-flute*(i % 2))*cos(tau*i/sides+phase), y, d-r*(1-flute*(i % 2))*sin(tau*i/sides+phase))
                      for i in range(sides)])
    probe = (rings[0][1][0]-rings[0][0][0])*(rings[0][2][1]-rings[0][0][1])-(rings[0][1][1]-rings[0][0][1])*(rings[0][2][0]-rings[0][0][0])
    turn = 1 if probe > 0 else -1
    for lo, hi in zip(rings, rings[1:]):
        for i in range(sides):
            part.face(color, *[lo[i-1], lo[i], hi[i], hi[i-1]][::turn])
    if top and rows[-1][0] > .015:
        part.face(color, *rings[-1][::turn])


def cuadro(part, color, f, u, d, rows, top=True):
    """Square stepped piece. rows are (width, height)."""
    torno(part, color, f, u, d, [(w/2*2**.5, y) for w, y in rows], 4, 0, pi/4, top)


def rizo(f, color, u, y, r, d, turn=1, start=0, w=.26, arc_=1.45, n=7, thick=0):
    """Flat cast curl."""
    pts = []
    for i in range(n+1):
        t, k = start+turn*pi*arc_*i/n, r*(1-.55*i/n)
        pts.append(((u+k*cos(t), y+k*sin(t)), (u+(k-r*w)*cos(t), y+(k-r*w)*sin(t))))
    for (a, c), (e, g) in zip(pts, pts[1:]):
        f.near.face(color, *[f.at(*p, d) for p in ((a, e, g, c) if turn < 0 else (e, a, c, g))])
        if thick:
            f.near.face(color, *[f.at(*p, z) for p, z in ((a, d-thick), (e, d-thick), (e, d), (a, d))][::turn])


def suave(pts, k=2):
    """Smooth curve through control points, k pieces for each step."""
    out = []
    for i in range(len(pts)-1):
        a, b_, c, e = pts[max(0, i-1)], pts[i], pts[i+1], pts[min(len(pts)-1, i+2)]
        for j in range(k):
            t = j/k
            out.append(tuple(.5*(2*b_[m]+(c[m]-a[m])*t+(2*a[m]-5*b_[m]+4*c[m]-e[m])*t*t+(3*b_[m]-a[m]-3*c[m]+e[m])*t**3) for m in (0, 1)))
    return out+[pts[-1]]


def rebajado(u0, u1, y, rise, n=16, flat=.07):
    """Flat segmental arch between two short level shoulders."""
    c, r = (u0+u1)/2, (u1-u0)/2-flat
    R = (r*r+rise*rise)/(2*rise)
    return [(u0, y)]+[(c-r+2*r*i/n, y+rise-R+(R*R-(2*r*i/n-r)**2)**.5) for i in range(n+1)]+[(u1, y)]


def mensula(n, u, w, top, h, depth):
    """Thick console: a large scroll under the shelf edge and a smaller one against the wall."""
    pts = [(0, 0), (1, 0), (1.05, .1), (1.07, .25), (1.03, .4), (.93, .5), (.8, .5), (.7, .41), (.58, .4), (.47, .5),
           (.44, .68), (.4, .85), (.3, .97), (.16, 1), (.05, .93), (0, .8)]
    pts = [(d*depth, top-v*h) for d, v in pts]
    a, e = u-w/2, u+w/2
    n.part.face(WHITE, *[n.at(a, y, d) for d, y in pts])
    n.part.face(WHITE, *[n.at(e, y, d) for d, y in pts[::-1]])
    for p, q in zip(pts, pts[1:]):
        n.part.face(WHITE, n.at(a, p[1], p[0]), n.at(e, p[1], p[0]), n.at(e, q[1], q[0]), n.at(a, q[1], q[0]))
    for d, v, k in ((.9, .25, .17), (.22, .76, .15)):
        for g, z in ((1, a-.006), (-1, e+.006)):
            for rad, col in ((k, DIRTY), (k*.5, LICHEN)):
                n.part.face(col, *[n.at(z-g*(.004 if rad < k else 0), top-v*h+rad*h*cos(tau*i/10), d*depth+rad*h*sin(tau*i/10)) for i in range(10)][::g])
    # Leaf on the front of the large scroll.
    n.box(CARVED, u-w*.28, u+w*.28, top-h*.42, top-h*.08, depth*1.04, depth*1.1)


def roseta(f, u, y, k):
    """Symmetric flower in an oval field: eight leaves round a boss. It stands for no letter."""
    for i in range(8):
        a = tau*i/8
        s_, c_ = sin(a), cos(a)
        pts = [(s_*v+c_*w, (c_*v-s_*w)*1.45) for v, w in ((.16, 0), (.5, -.16), (.92, 0), (.5, .16))]
        f.near.face(LICHEN, *[f.at(u+p*k, y+q*k, .042) for p, q in pts][::-1 if newell_(pts) else 1])
    torno_plano(f, DIRTY, u, y, k*.17, .046, 10, 1.2)


def newell_(pts):
    return sum(a[0]*c[1]-c[0]*a[1] for a, c in zip(pts, pts[1:]+pts[:1])) > 0


def gota(f, color, u, y, w, h, d=.006):
    """Blunt soft rain mark that hangs from a moulding."""
    f.near.face(color, *[f.at(u+a*w, y-v*h, d) for a, v in ((1, 0), (.97, .55), (.86, .88), (.62, 1), (.34, .97), (.1, .8), (.02, .45), (0, 0))])


def rombo(f, color, u, y, w, h, d, n=4):
    f.near.face(color, *[f.at(u+w/2*sin(tau*i/n), y+h/2*cos(tau*i/n), d) for i in range(n)][::-1])


def escudo(f, color, u, y, w, h, d0, d1):
    """Blank shield."""
    prisma(f, color, doble([(0, 0), (.3, .14), (.47, .4), (.5, .8), (.42, 1), (.2, .93)], 0, 0, 1) and
           [(u+a*w, y+v*h) for a, v in [(0, 0), (-.3, .14), (-.47, .4), (-.5, .8), (-.42, 1), (-.2, .92), (0, 1), (.2, .92), (.42, 1), (.5, .8), (.47, .4), (.3, .14)]], d0, d1)


def arabesco(f, u0, u1, y0, y1, d, arched=0, medal=None, n=None):
    """Cast relief panel with mirrored curls and buds. No emblem is copied."""
    w, c = u1-u0, (u0+u1)/2
    pts = [(u1, y0), (u0, y0), (u0, y1)]+([(c+(u-c), v) for u, v in arc(u0, u1, y1, arched, 6)[1:-1]] if arched else [])+[(u1, y1)]
    prisma(en(f, f.near), PIEDRA, pts, d-.01, d+.045)
    step = n or max(.2, min(.34, w*.66))
    m = max(1, round((y1-y0-.06)/step))
    h = (y1-y0-.06)/m
    if h > .12:                                 # raised edge of the slab
        for a, c_ in ((u0, u0+.025), (u1-.025, u1)):
            f.near.face(TALLA, *[f.at(*p, d+.056) for p in ((c_, y0), (a, y0), (a, y1), (c_, y1))])
    for i in range(m):
        y, r = y0+.03+h*(i+.5), min(w*.235, h*.45)
        if medal is not None and abs(y-medal) < h*.55:
            torno_plano(f, TALLA, c, medal, min(w, .5)*.4, d+.075, 14)
            torno_plano(f, PIEDRA, c, medal, min(w, .5)*.28, d+.09, 14)
            continue
        flip = 1 if i % 2 else -1
        for sg in (-1, 1):
            rizo(f, TALLA, c+sg*w*.255, y, r, d+.07, turn=sg*flip, start=pi/2*(1-flip) if sg > 0 else pi/2*(1+flip), n=7, w=.34, thick=.025)
            rombo(f, TALLA, c+sg*w*.43, y-h*.3*flip, w*.1, h*.34, d+.07)
            rombo(f, TALLA, c+sg*w*.43, y+h*.28*flip, w*.08, h*.26, d+.07)
            rombo(f, TALLA, c+sg*w*.24, y+h*.02*flip, w*.13, h*.2, d+.076)
            rombo(f, TALLA, c+sg*w*.13, y-h*.42*flip, w*.12, h*.16, d+.072)
        rombo(f, TALLA, c, y+h*.26*flip, w*.16, h*.46, d+.074)
        rombo(f, TALLA, c, y-h*.3*flip, w*.1, h*.2, d+.072)


def torno_plano(f, color, u, y, r, d, n=10, tall=1):
    f.near.face(color, *[f.at(u-r*sin(tau*i/n), y+r*tall*cos(tau*i/n), d) for i in range(n)][::-1])


def aro(f, color, u, y, r, d, w=.02, n=8, tall=1):
    """Flat iron or plaster ring."""
    p = [(sin(tau*i/n), cos(tau*i/n)*tall) for i in range(n+1)]
    for a, c in zip(p, p[1:]):
        f.near.face(color, *[f.at(u+v[0]*k, y+v[1]*k, d) for v, k in ((c, r), (a, r), (a, r-w), (c, r-w))][::-1])


def pinaculo(part, f, u, d, y, k=1, color=CAST):
    """Square double dish with a small flame."""
    cuadro(part, color, f, u, d, [(.34*k, y), (.22*k, y+.06*k), (.56*k, y+.2*k), (.56*k, y+.26*k), (.25*k, y+.35*k), (.15*k, y+.43*k),
                                  (.13*k, y+.58*k), (.21*k, y+.64*k), (.18*k, y+.74*k), (.03*k, y+.94*k)])


def bolita(part, f, u, d, y, k=1):
    cuadro(part, CAST, f, u, d, [(.26*k, y), (.24*k, y+.05*k), (.09*k, y+.09*k), (.14*k, y+.15*k), (.04*k, y+.22*k)])


def urna(part, f, u, d, y, k=1):
    """Fluted cast urn."""
    torno(part, CAST, f, u, d, [(.13*k, y), (.07*k, y+.12*k), (.13*k, y+.2*k), (.31*k, y+.42*k), (.33*k, y+.5*k), (.12*k, y+.58*k)], 12, .13)
    torno(part, CAST, f, u, d, [(.06*k, y+.58*k), (.05*k, y+.76*k), (.1*k, y+.8*k), (.1*k, y+.85*k), (.02*k, y+1.04*k)], 6)


def farol(f, u, y):
    """Black hexagonal wall lantern on a curved arm."""
    n, e = f.near, .30
    f.box(IRON, u-.05, u+.05, y+.3, y+.62, 0, .03, n)
    f.box(IRON, u-.018, u+.018, y+.56, y+.6, .03, e+.02, n, True)
    torno(n, ('Glass', 'cfc9ae'), f, u, e, [(.085, y+.08), (.135, y+.4)], 6, top=False)
    for i in range(6):
        t = tau*i/6
        p, q = (u+.09*cos(t), y+.08, e-.09*sin(t)), (u+.142*cos(t), y+.41, e-.142*sin(t))
        w = .012
        n.face(IRON, f.at(p[0]-w, p[1], p[2]), f.at(p[0]+w, p[1], p[2]), f.at(q[0]+w, q[1], q[2]), f.at(q[0]-w, q[1], q[2]))
    torno(n, IRON, f, u, e, [(.16, y+.40), (.16, y+.43), (.06, y+.54), (.02, y+.64)], 6)
    torno(n, IRON, f, u, e, [(.015, y-.06), (.05, y-.01), (.1, y+.08)], 6)


def manchas(f, u0, u1, y, n, long=.5, color=None, d=.008):
    """A few soft damp streaks that start under a moulding."""
    r = s.rng
    for _ in range(n):
        u, w, h = r.uniform(u0, u1), r.uniform(.05, .13), r.uniform(.3, 1)*long
        gota(f, color or ('Concrete', 'ddc396'), u, y, w, h, d)


def hueco(f, a, c, lo, sp, rise, d, glass=NIGHT, n=8):
    f.fill(glass, a, c, lo, sp, rise, d, f.part, n)


def reja(f, u0, u1, y0, y1, d=-.06, n=9, rise=0, curls=True):
    """Flush grille of vertical bars with small curls at its foot."""
    for i in range(n):
        u = u0+(u1-u0)*(i+.5)/n
        t = (u-(u0+u1)/2)/((u1-u0)/2)
        top = y1+rise*max(0, 1-t*t)**.5
        f.box(IRON, u-.011, u+.011, y0, top, d-.022, d, f.near)
    for v in (.06, .5, .93):
        y = y0+(y1-y0)*v
        f.quad(IRON, u0, u1, y-.012, y+.012, d+.004, f.near)
    if curls:
        m = max(2, n//3)
        for i in range(m):
            aro(f, IRON, u0+(u1-u0)*(i+.5)/m, y0+(y1-y0)*.13, (u1-u0)/m*.4, d+.008, .016, 11)


def copete(f, c, y, w=1.1, h=.47, d=0):
    """Scrolled cast crest round a small blank shield."""
    k = w/1.1
    half = [(.55, 0), (.55, .07), (.49, .15), (.40, .16), (.37, .24), (.28, .25), (.25, .35), (.15, .36), (.11, .43), (0, .47)]
    prisma(f, CAST, [(c-u*k, y+v*h/.47) for u, v in half]+[(c+u*k, y+v*h/.47) for u, v in half[-2::-1]], d, d+.11)
    n = en(f, f.near)
    escudo(n, CARVED, c, y+.06, .2*k, .26*h/.47, d+.11, d+.15)
    for g in (-1, 1):
        rizo(f, CARVED, c+g*.22*k, y+.12, .085*k, d+.125, turn=g, start=0 if g > 0 else pi)
        rizo(f, CARVED, c+g*.41*k, y+.08, .065*k, d+.125, turn=-g, start=0 if g > 0 else pi)
    f.box(LICHEN, c-.06*k, c+.06*k, y+h-.05, y+h+.02, d+.01, d+.10, f.near)


def ventana(f, c, y=0, w=.9, round_sill=False, slim=False):
    """Trim of a low window: jambs, sill, consoles, cornice, crest and pyramids. y moves it down the street."""
    lo, hi, j = 1.41+y, 2.66+y, .2 if not slim else .13
    a, e = c-w/2, c+w/2
    hueco(f, a, e, lo, hi, 0, -.25)
    reja(f, a, e, lo, hi, n=max(5, round(w*10)))
    for p, q in ((a-j, a), (e, e+j)):
        f.box(WHITE, p, q, lo, hi, 0, .05)
    f.box(WHITE, a-j, e+j, hi, hi+.12, 0, .05)
    f.box(WHITE, a-j-.1, e+j+.1, lo-.08, lo, 0, .14)
    f.box(WHITE, a-j-.05, e+j+.05, lo-.17, lo-.08, 0, .10)
    if round_sill:
        for g in (a-j+.05, e+j-.05):
            f.box(WHITE, g-.07, g+.07, lo-.32, lo-.17, 0, .08, f.near)
    else:
        f.box(WHITE, a-j, e+j, lo-.23, lo-.17, 0, .06, f.near)
    for g in (a-j*.5-.02, e+j*.5+.02):
        f.box(CAST, g-.09, g+.09, hi-.06, hi+.12, .05, .22, f.near)
        f.box(CAST, g-.075, g+.075, hi-.15, hi-.06, .05, .16, f.near)
        f.box(CAST, g-.05, g+.05, hi-.23, hi-.15, .05, .11, f.near)
    out = j+.14
    f.box(WHITE, a-out+.06, e+out-.06, hi+.12, hi+.2, 0, .2)
    f.box(DIRTY, a-out, e+out, hi+.2, hi+.32, 0, .28)
    top = hi+.32
    copete(f, c, top, min(1.1, w*1.22), .47 if not slim else .36, .08)
    for g in (a-out+.13, e+out-.13):
        cuadro(f.near, CAST, f, g, .15, [(.24, top), (.18, top+.08), (.11, top+.13), (.13, top+.18), (.02, top+.29)])


# Repeated bay of the ornate wrapper ------------------------------------------
SILL, SPRING, CROWN, HEAD = 6.34, 7.50, .30, 8.24
HONDO = .17                            # reveal of the arcade windows


def arquitos(f, a, e):
    """Openings of the top arcade between two pilasters."""
    n = max(1, round((e-a)/.80))
    pitch = (e-a)/n
    return [(a+pitch*(i+.5)-.3, a+pitch*(i+.5)+.3) for i in range(n)]


def arcada(f, a, e, blinds=0):
    """Trim of four round-headed windows: pillarets, wavy moulding, dark frames."""
    row, n = arquitos(f, a, e), f.near
    for i, (p, q) in enumerate(row):
        c = (p+q)/2
        hueco(en(f, core), p, q, SILL, SPRING, CROWN, -HONDO, BLIND if (i*7+blinds) % 5 == 0 else PANE)
        for u in (p, q-.05, c-.03):
            f.quad(FRAME, u, u+(.06 if u == c-.03 else .05), SILL, SPRING+(CROWN-.02 if u == c-.03 else .05), .03-HONDO, n)
        for v in (SILL, SILL+.37, SILL+.75, SPRING-.05):
            f.quad(FRAME, p, q, v, v+.05, .034-HONDO, n)
        path = arc(p-.095, q+.095, SPRING+.04, CROWN+.095, 10)
        cinta(en(f, n), WHITE, path[1:-1], .05, 0, .05, False)
    stops = [a]+[(row[i][1]+row[i+1][0])/2 for i in range(len(row)-1)]+[e]
    for i, u in enumerate(stops):
        l, r = (u if i == 0 else u-.097), (u if i == len(stops)-1 else u+.097)
        l, r = (l, r) if r-l > .15 else ((u, u+.097) if i == 0 else (u-.097, u))
        f.box(WHITE, l, r, SILL-.09, SPRING, 0, .05)
        f.box(WHITE, l-.03, r+.03, SPRING-.02, SPRING+.08, 0, .08, n)
        f.box(WHITE, l-.02, r+.02, SILL-.1, SILL+.07, 0, .09, n)


def cordon(f, a, e, jump=0, y=5.8):
    """String course in two fillets and a flat."""
    f.box(WHITE, a, e, y, y+.12, -.01, .08+jump)
    f.box(WHITE, a, e, y+.12, y+.33, -.01, .05+jump)
    f.box(DIRTY, a, e, y+.33, y+.45, -.01, .13+jump)


def cornisa(f, a, e, jump=0, y=8.24):
    f.box(WHITE, a, e, y, y+.2, -.01, .09+jump)
    f.box(WHITE, a, e, y+.2, y+.45, -.01, .15+jump)
    f.box(DIRTY, a, e, y+.45, y+.71, -.01, .25+jump)


def cresta(f, a, e):
    """Bracket blocks, balls and low cast scrolls over the cornice of one bay."""
    n = f.near
    for i in range(3):
        u = a+(e-a)*(i+.5)/3
        f.box(CAST, u-.16, u+.16, 8.52, 8.97, .1, .33)
        f.box(CAST, u-.12, u+.12, 8.24, 8.52, .05, .24, n)
        f.box(CAST, u-.07, u+.07, 8.06, 8.24, 0, .14, n)
        bolita(n, f, u, .18, 8.97)
    for i in range(4):
        p, q = a+(e-a)*(i-.5)/3+.2, a+(e-a)*(i+.5)/3-.2
        p, q = max(a+.1, p), min(e-.1, q)
        c, w = (p+q)/2, (q-p)/2
        prisma(en(f, n), CAST, [(c-w, 8.95), (c-w, 9.02), (c-w*.6, 9.1), (c-w*.25, 9.07), (c, 9.17), (c+w*.25, 9.07), (c+w*.6, 9.1), (c+w, 9.02), (c+w, 8.95)], .02, .12)


def pilastra(f, u, w=.38, foot=0, name=None, top=True, strings=True):
    en(f, core).box(WHITE, u-w/2, u+w/2, foot, 8.3, -.01, .1)
    if strings:
        cordon(f, u-w/2-.03, u+w/2+.03, .1)
    f.box(WHITE, u-w/2-.03, u+w/2+.03, 7.98, 8.06, 0, .14, f.near)
    cornisa(f, u-w/2-.03, u+w/2+.03, .1)
    if top:
        f.box(WHITE, u-.24, u+.24, 8.95, 9.18, -.22, .26)
        pinaculo(parte(f'Mid Pináculo {name}', 'Remates'), f, u, .02, 9.18)


def zocalo(f, a, e, top, foot=BASE):
    """Smooth grey plinth with its white band. top is the level of the band."""
    en(f, core).quad(GREY, a, e, foot, top-.1)
    f.box(WHITE, a, e, top-.1, top+.05, -.01, .05)
    r = s.rng
    for _ in range(round((e-a)*.8)):
        u, h = r.uniform(a+.1, e-.3), r.uniform(.25, .8)
        gota(f, ('Concrete', '70747a'), u, top-.1, r.uniform(.08, .2), h)


# West front ----------------------------------------------------------------
W = b.front(0)
W_MID, W_NEAR = parte('Mid Calle 3ra · molduras'), parte('Near Calle 3ra · detalle')
WF = en(W, W_MID, W_NEAR)
PIL = [.3, 3.75, 7.45, 10.85, 14.4, 17.9, 21.5, 25.1, 28.7, 32.25, 35.8, 39.3, 42.9, 46.5, 50.1, 53.6, 57.15, 60.55, 64.25, 67.7]
WIDE = {0, 2, 3, 16, 17, 19}


def acera(f, u, d=.6):
    return s.walk_y(*f.at(u, 0, d)[:2])-Y0


def baja(u, f=W):
    """Drop of the low zone: plinth stands 1.45 m high in the south and 2.0 m in the north."""
    return acera(f, u)+1.45+.55*(1-u/68)


ESQUINA = -2.2                        # one plinth top for both fronts at the free north-west corner


def inglete(part, color, y0, y1, d, stop):
    """Mitred block that closes a moulding of depth d round the north-west corner.
    stop is where the moulding of each front ends, in metres from the corner."""
    N = b.edges[1]
    w, n = en(W, part), en(N, part)

    def cruce(f, g, u):                # where the outer line of f meets that of g
        x, z = f.at(u, 0, d)[:2]
        return u+(d-(x-g.p[0])*g.n[0]-(z-g.p[1])*g.n[1])/(f.a[0]*g.n[0]+f.a[1]*g.n[1])
    wu, nu, ne = cruce(W, N, 0), cruce(N, W, N.width), N.width-stop[1]
    w.quad(color, wu, stop[0], y0, y1, d)
    n.quad(color, ne, nu, y0, y1, d)
    for y, turn in ((y1, 1), (y0, -1)):
        ring = [W.at(0, y, 0)]+[W.at(stop[0], y, 0)]*(stop[0] > 0)+[W.at(stop[0], y, d), W.at(wu, y, d), N.at(ne, y, d)]
        part.face(color, *ring[::turn])


def portal(f, c, name):
    """Mint portal of 3.4 m with blue-grey columns, balcony shelf and free-standing gable."""
    go = parte(f'Near Portal {name}')
    f = en(f, parte(f'Mid Portal {name}'), go)
    C, n = en(f, core), en(f, go)
    low = acera(f, c)+1.45
    lift = -low

    def Y(y):
        return y-lift if y <= .9 else y if y >= 5.5 else .9-lift+(y-.9)*(4.6+lift)/4.6
    a, e, foot = c-1.7+.275, c+1.7-.275, Y(-1.45)
    # Field with the real openings: door, barred light and upper window.
    C.arcade(MINT, a, e, foot-.02, Y(1.4), [(c-.81, c+.81, foot, Y(.53), .36)], reveal=.5, jamb=WHITE, n=6)
    C.arcade(MINT, a, e, Y(1.4), Y(3.0), [(c-.37, c+.37, Y(1.80), Y(2.50), .16)], reveal=.3, n=4)
    C.quad(MINT, a, e, Y(3.0), 5.8)
    C.arcade(MINT, a, e, 5.8, 8.95, [(c-.37, c+.37, 6.18, 7.5, .15)], reveal=.28, n=4)
    C.quad(GREY, a, e, BASE, foot-.02)
    hueco(C, c-.81, c+.81, foot, Y(.53), .36, -.5, n=6)
    hueco(C, c-.37, c+.37, Y(1.8), Y(2.5), .16, -.3, n=4)
    hueco(C, c-.37, c+.37, 6.18, 7.5, .15, -.28, n=4)
    # Steel door, two fixed side lights and the arched head.
    n.box(DIRTY, c-.95, c+.95, foot-.16, foot+.02, -.5, .1)
    d = -.36
    for u0, u1 in ((-.81, -.75), (-.52, -.45), (.45, .52), (.75, .81)):
        n.box(STEEL, c+u0, c+u1, foot+.02, Y(.53), d-.05, d+.03)
    for y0, y1 in ((-1.43, -1.31), (-.36, -.26), (.47, .56)):
        n.box(STEEL, c-.81, c+.81, Y(y0), Y(y1), d-.05, d+.035)
    for i in range(17):
        u = c-.76+1.52*i/16
        t = (u-c)/.81
        n.quad(IRON, u-.009, u+.009, foot+.1, Y(.53)+.34*(1-t*t)**.5, d)
    for y in (-1.22, -.46, -.17, .37):
        for i in range(9):
            aro(n, STEEL, c-.68+1.36*i/8, Y(y), .062, d+.02, .016, 12)
    n.box(IRON, c+.36, c+.40, Y(-.5), Y(-.15), d+.03, d+.09)
    # Stepped carved stone head.
    for g in (-1, 1):
        for x0, x1, y0, y1 in ((.62, .95, .42, .62), (.70, .95, .28, .42), (.50, .95, .62, .78), (.34, .95, .78, .92)):
            p, q = sorted((c+g*x0, c+g*x1))
            n.box(CARVED, p, q, Y(y0), Y(y1), 0, .09)
        rizo(n, CAST, c+g*.8, Y(.66), .09, .1, g, 0 if g > 0 else pi)
        # Pedestal, inset panel, mint cap and two thin carved colonnettes.
        p, q = sorted((c+g*.86, c+g*1.5))
        f.box(WHITE, p, q, foot-.3, Y(-.68), 0, .16)
        n.quad(GREY, p+.14, q-.14, foot+.14, Y(-.82), .168)
        n.box(MINT, p-.03, q+.03, Y(-.68), Y(-.58), 0, .2)
        for x in (1.03, 1.36):
            torno(go, BLUE, f, c+g*x, .09, [(.11, Y(-.58)), (.11, Y(-.48)), (.07, Y(-.42)), (.085, Y(-.12)), (.12, Y(-.08)), (.06, Y(-.02)), (.085, Y(.24)),
                                            (.12, Y(.28)), (.06, Y(.34)), (.08, Y(.52)), (.12, Y(.6)), (.12, Y(.68))], 6)
        n.box(WHITE, p-.02, q+.02, Y(.68), Y(.78), 0, .2)
    f.box(CARVED, a, e, Y(.94), Y(1.1), 0, .1)
    arabesco(n, a+.05, e-.05, Y(.96), Y(1.08), .1, n=.2)
    # Shelf on four carved corbels.
    for y0, y1, o in ((1.1, 1.15, .12), (1.15, 1.2, .17)):
        f.box(WHITE, a, e, Y(y0), Y(y1), 0, o)
    f.box(('Concrete', 'a39883'), c-1.62, c+1.62, Y(1.30), Y(1.38), 0, .5)
    f.box(WHITE, c-1.7, c+1.7, Y(1.38), Y(1.5), 0, .6)
    f.box(DIRTY, c-1.74, c+1.74, Y(1.5), Y(1.57), 0, .65)
    for x in (-1.48, -.72, .72, 1.48):
        mensula(n, c+x, .24, Y(1.38), Y(1.38)-Y(1.06), .56)
        f.box(WHITE, c+x-.16, c+x+.16, Y(1.40), Y(1.55), 0, .69)
    copete(f, c, Y(1.57), .98, .44, .42)
    for g in (-1, 1):
        copete(f, c+g*1.12, Y(1.57), .46, .26, .44)
    torno_plano(n, CARVED, c, Y(1.57)+.26, .1, .58, 8)
    # Two tiers of banded columns.
    def columna(x, y0, y1, bands):
        rows, h = [(.17, y0), (.17, y0+.1), (.12, y0+.14)], (y1-y0-.34)/bands
        for i in range(bands):
            y = y0+.16+h*i
            rows += [(.095, y+.02), (.115, y+h*.6), (.10, y+h*.82), (.155, y+h*.93), (.155, y+h)]
        torno(go, BLUE, f, c+x, .22, rows+[(.11, y1-.14), (.16, y1-.05), (.16, y1)], 6)
        for i in range(bands):
            rombo(n, shade_(BLUE, 1.16), c+x, y0+.16+h*(i+.4), .13, h*.5, .345)
    for x in (-1.48, -.72, .72, 1.48):
        columna(x, Y(1.57), Y(2.85), 2)
        columna(x, Y(3.19), Y(5.23), 3)
        for y0, y1, o in ((2.85, 2.95, .36), (2.95, 3.08, .4), (3.08, 3.19, .46)):
            f.box(WHITE, c+x-.17, c+x+.17, Y(y0), Y(y1), 0, o)
        for y0, y1, o in ((5.23, 5.33, .38), (5.33, 5.49, .46)):
            f.box(WHITE, c+x-.18, c+x+.18, Y(y0), Y(y1), 0, o)
    f.box(WHITE, a, e, Y(2.85), Y(3.08), 0, .12)
    f.box(WHITE, a, e, Y(3.08), Y(3.19), 0, .2)
    reja(n, c-.37, c+.37, Y(1.8), Y(2.5), -.08, 7, .15)
    for x in (-1, 1):
        arabesco(n, c+x*1.1-.17, c+x*1.1+.17, Y(1.72), Y(2.72), .02)
        arabesco(n, c+x*1.1-.18, c+x*1.1+.18, Y(3.32), Y(5.1), .02, medal=Y(4.15))
        copete(f, c+x*1.1, Y(5.49), .36, .24, .02)
        f.box(WHITE, c+x*1.1-.21, c+x*1.1+.21, Y(5.23), Y(5.4), 0, .12)
    arabesco(n, c-.46, c+.46, Y(3.28), Y(5.2), .03, .36)
    escudo(n, CARVED, c, Y(4.0), .5, .62, .09, .14)
    escudo(n, CAST, c, Y(4.1), .3, .38, .14, .17)
    lobes = [(-.44+.2*cos(pi*k/180), 5.42+.2*sin(pi*k/180)) for k in (180, 163, 146, 129, 112, 95, 79, 65)]
    lobes += [(.36*cos(pi*k/180), 5.64+.34*sin(pi*k/180)) for k in (168, 155, 142, 129, 116, 103, 90)]
    lobes += [(-u, v) for u, v in lobes[-2::-1]]
    lobes = [(-.64, 5.28)]+lobes+[(.64, 5.28)]
    cinta(f, BLUE, [(c+u, Y(v) if v < 5.5 else v) for u, v in lobes], .11, 0, .34)
    cinta(f, shade_(BLUE, 1.12), [(c+u*.9, (Y(v) if v < 5.5 else v)-.05) for u, v in lobes], .07, 0, .2)
    # Arcade level: window, niches with cast strips, two slim white half columns.
    for x in (-1, 1):
        p, q = sorted((c+x*.66, c+x*1.4))
        for u in (p+.05, q-.05):
            f.box(WHITE, u-.05, u+.05, 6.25, 7.55, 0, .09)
            n.box(WHITE, u-.08, u+.08, 7.42, 7.5, 0, .13)
            n.box(WHITE, u-.08, u+.08, 6.25, 6.4, 0, .12)
        cinta(f, WHITE, arc(p+.03, q-.03, 7.55, .32, 8), .08, 0, .09)
        arabesco(n, c+x*1.03-.15, c+x*1.03+.15, 6.42, 7.5, .01, .15)
        f.box(WHITE, c+x*.58-.1, c+x*.58+.1, 7.85, 8.3, 0, .14)
    for u in (-.37, .31):
        n.quad(FRAME, c+u, c+u+.06, 6.18, 7.5, -.24)
    for u0, u1, v in ((-.37, .37, 6.2), (-.37, .37, 7.02), (-.03, .03, 7.0)):
        n.quad(FRAME, c+u0, c+u1, v, v+.07 if u0 < -.1 else 7.6, -.236)
    f.box(CAST, c-.47, c+.47, 7.68, 7.78, 0, .1)
    arabesco(n, c-.42, c+.42, 7.78, 8.62, .04, .3, medal=8.42)
    cordon(f, a, e, .02)
    for g in (-1, 1):
        p, q = sorted((c+g*.5, c+g*1.43))
        cornisa(f, p, q, .02)
        cornisa(f, *sorted((c+g*.5, c+g*.8)), .12)
    # Attic with the segmental blue arch and the raised white cornice.
    C.quad(MINT, c-1.3, c+1.3, 8.95, 10.0)
    top = [(0, 12.9), (.3, 12.84), (.52, 12.66), (.62, 12.47), (.62, 12.3), (.55, 12.25), (.55, 11.8)]
    sweep = [(.55+.68*(1-cos(pi/2*t/6)), 11.75-1.33*sin(pi/2*t/6)) for t in range(7)]
    half = [(1.45, 10.0), (1.45, 10.42)]+[(u, v) for u, v in sweep[::-1]]+top[::-1]
    prisma(C, MINT, [(c-u, v) for u, v in half]+[(c+u, v) for u, v in half[-2::-1]], -.45, 0, WHITE, WHITE)
    prisma(C, WHITE, [(c-1.72, 8.9), (c-1.72, 10.02), (c+1.72, 10.02), (c+1.72, 8.9)], -.45, -.01, WHITE)
    for g in (-1, 1):
        p, q = sorted((c+g*1.24, c+g*1.7))
        C.box(WHITE, p, q, 8.95, 10.6, -.45, .1, back=True)
        for y0, y1, o in ((9.52, 9.66, .16), (9.66, 9.8, .22), (9.8, 9.95, .3)):
            f.box(WHITE if o < .3 else DIRTY, p-.04, q+.04, y0, y1, -.47, o, back=True)
        n.quad(DIRTY, p+.16, q-.16, 10.08, 10.45, .106)
        urna(f.near, f, (p+q)/2, -.17, 10.6)
        prisma(n, CAST, [(c+g*u, v) for u, v in ((1.18, 9.02), (.78, 9.02), (.8, 9.16), (.6, 9.5), (.72, 9.6), (.98, 9.44), (1.18, 9.4))][::1 if g < 0 else 1][::-g], 0, .06)
        rizo(n, CARVED, c+g*.95, 9.22, .12, .075, g, 0)
        rizo(n, CARVED, c+g*.75, 9.5, .07, .075, -g, 0)
        cinta(f, WHITE, [(c-u, v) for u, v in sweep[::-1]] if g < 0 else [(c+u, v) for u, v in sweep], .07, -.45, .03)
        f.box(WHITE, *sorted((c+g*.38, c+g*.56)), 11.78, 12.28, -.02, .07)
        f.box(WHITE, *sorted((c+g*.34, c+g*.64)), 12.28, 12.47, -.48, .14, back=True)
        for i in range(5):
            t = i/4
            u, v = .5-.5*t, 11.95-.95*sin(pi/2*t)
            torno_plano(n, CAST, c+g*u, v, .075, .05, 6)
            rombo(n, CARVED, c+g*u, v, .07, .1, .062)
    for w, o0, o1 in ((.15, 0, .2), (.15, .15, .27), (.16, .3, .36)):
        cinta(f, WHITE if o0 < .3 else DIRTY, [(u, v+o0) for u, v in arc(c-1.22, c+1.22, 9.42, .36, 10)], w, -.02, o1)
    cinta(f, BLUE, arc(c-.62, c+.62, 8.86, .42, 16), .15, 0, .2)
    f.box(BLUE, c-.09, c+.09, 9.28, 9.56, 0, .25)
    escudo(f, BLUE, c, 9.42, .62, .85, .2, .42)
    escudo(n, CAST, c, 9.56, .4, .55, .42, .47)
    for g in (-1, 1):
        rizo(n, BLUE, c+g*.3, 10.24, .12, .43, g, 0 if g > 0 else pi)
        rizo(n, BLUE, c+g*.24, 9.46, .1, .43, -g, 0 if g > 0 else pi)
    cinta(f, BLUE, arc(c-.6, c+.6, 12.47, .36, 8), .11, -.48, .14)
    n.box(WHITE, c-.2, c+.2, 12.0, 12.11, 0, .12)
    n.box(WHITE, c-.045, c+.045, 12.11, 12.48, 0, .09)
    n.box(WHITE, c-.15, c+.15, 12.26, 12.35, 0, .09)
    torno_plano(n, CAST, c, 11.1, .13, .06, 8)
    C.box(CAST, c-.17, c+.17, 12.88, 13.12, -.3, .0, back=True)
    torno(C.part, LICHEN, f, c, -.15, [(.08, 13.12), (.07, 13.2), (.24, 13.32), (.22, 13.4), (.06, 13.48)] if name == 'norte'
          else [(.12, 13.12), (.07, 13.18), (.17, 13.32), (.15, 13.46), (.02, 13.66)], 8)
    manchas(n, c-1.15, c+1.15, 9.0, 3, .5, ('Concrete', 'a3c0b6'))
    # Mosaic mat in front of the threshold.
    mat = Polygon([f.at(u, 0, d)[:2] for u, d in ((c-.95, .2), (c+.95, .2), (c+.95, 1.35), (c-.95, 1.35))])
    s.sheet(go, ('Ground', 'cdc8ba', 'paver'), mat, s.walk_y, offset=.016)
    s.sheet(go, ('Ground', '8b8f92', 'plain'), mat.buffer(-.16), s.walk_y, offset=.024)
    x, z, _ = f.at(c, 0, .78)
    star = Polygon([(x+r*sin(pi*i/4), z+r*cos(pi*i/4)) for i, r in enumerate([.38, .15]*4)])
    s.sheet(go, ('Ground', '59636c', 'plain'), star, s.walk_y, offset=.032)


def shade_(c, k):
    return (c[0], shade(c[1], k))


def verja(n, a, e, foot, top, d, leaves, rise):
    """Steel gate with rings, spear points and half-ring handles."""
    w = (e-a)/leaves
    for i in range(leaves):
        p, q = a+w*i+.01, a+w*(i+1)-.01
        mid = foot+(top-foot)*.5
        for u in (p, q-.075):
            n.box(STEEL, u, u+.075, foot+.06, top+(.34 if leaves > 1 and ((i == 0) == (u > p+.1)) else .03), d-.03, d+.04, back=True)
        for y0, y1 in ((foot+.06, foot+.16), (mid-.05, mid+.05), (top-.08, top)):
            n.box(STEEL, p+.07, q-.07, y0, y1, d-.025, d+.035, back=True)
        m = max(3, round((q-p)/.125))
        for j in range(1, m):
            u = p+(q-p)*j/m
            k = ((u-a)/(e-a)) if leaves > 1 else .1
            y = top+rise*(1-abs(2*k-1))+.06
            n.quad(('Metal', '8b8f98'), u-.009, u+.009, foot+.12, y, d)
            n.part.face(('Metal', '8b8f98'), n.at(u+.028, y, d), n.at(u-.028, y, d), n.at(u, y+.11, d))
        for y in (foot+.32, mid-.17, mid+.17, top-.2):
            g = max(2, round((q-p)/.2))
            for j in range(g):
                aro(n, ('Metal', '8b8f98'), p+.08+(q-p-.16)*(j+.5)/g, y, .067, d+.012, .016, 12)
    if leaves > 1:
        c = (a+e)/2
        for g in (-1, 1):
            aro(n, STEEL, c+g*.14, foot+(top-foot)*.5-.02, .15, d+.05, .035, 16)


def umbral(u):
    """Sidewalk level right at the west wall."""
    return acera(W, u, .05)+.012


def puerta_cochera(f):
    """Drive-through gate, side doors, long entablature, relief arch and the yellow gable."""
    f = en(f, parte('Mid Puerta cochera'), parte('Near Puerta cochera'))
    C, n = en(f, core), en(f, f.near)
    l, r = PIL[9], PIL[10]
    c, a, e = (l+r)/2, l+.19, r-.19
    drop = -(acera(f, c)+1.82)
    foot, head, hi = -1.82-drop, .72-drop, 5.8
    Y = lambda y: y-drop
    C.wall(WALL, l, r, foot-.3, hi, [(a, e, foot-.3, head)], reveal=.02, jamb=WHITE)
    for u in (l, r):
        C.box(WHITE, u-.19, u+.19, foot-.5, 8.3, -.3, .1)
    verja(n, a+.04, e-.04, max(umbral(a), umbral(e))-.02, Y(.28), -.28, 2, .2)
    # Entablature with a chipped top edge.
    b0, b1 = l-1.19, r+1.19
    f.box(WHITE, b0, b1, Y(1.5), Y(1.62), -.01, .09)
    f.box(WHITE, b0, b1, Y(1.62), Y(1.75), -.01, .16)
    f.box(DIRTY, b0-.05, b1+.05, Y(1.75), Y(1.86), -.01, .26)
    for u in (l, r):
        f.box(WHITE, u-.24, u+.24, Y(1.48), Y(1.72), 0, .24)
        f.box(DIRTY, u-.28, u+.28, Y(1.72), Y(1.88), 0, .34)
    for _ in range(14):
        u = s.rng.uniform(b0, b1)
        n.quad(('Concrete', 'bfb7a8'), u, u+s.rng.uniform(.05, .2), Y(1.835), Y(1.863), .345 if min(abs(u-l), abs(u-r)) < .4 else .266)
    # Relief arch with fret brackets and a scrolled blank crest.
    for g in (-1, 1):
        z = lambda p, q: sorted((c+g*p, c+g*q))
        f.box(WHITE, *z(1.12, 1.6), Y(2.25), Y(2.36), 0, .08)
        f.box(WHITE, *z(1.05, 1.6), Y(2.36), Y(2.48), 0, .14)
        for p, q, y0, y1 in ((1.14, 1.3, 2.02, 2.25), (1.3, 1.42, 1.94, 2.06), (1.42, 1.6, 1.87, 1.97)):
            n.box(WHITE, *z(p, q), Y(y0), Y(y1), 0, .06)
        f.box(WHITE, *z(1.08, 1.24), Y(2.48), Y(2.62), 0, .1)
        rizo(n, WHITE, c+g*.56, Y(3.0), .15, .09, g, 0 if g > 0 else pi)
        rizo(n, WHITE, c+g*.86, Y(2.87), .11, .09, -g, 0 if g > 0 else pi)
        n.box(WHITE, *z(.3, .42), Y(2.9), Y(3.38), 0, .1)
        pts = [(c+g*u, Y(v)) for u, v in ((.42, 2.86), (.42, 3.1), (.66, 3.06), (.98, 2.86), (1.02, 2.76), (.7, 2.82))]
        prisma(n, WHITE, pts if g > 0 else pts[::-1], 0, .05)
        bolita(n.part, f, c+g*.36, .05, Y(3.38), .7)
    cinta(f, WHITE, arc(c-1.2, c+1.2, Y(2.56), .24, 10), .07, 0, .13)
    cinta(f, WHITE, [(u, v+.07) for u, v in arc(c-1.2, c+1.2, Y(2.56), .24, 10)], .07, 0, .07)
    prisma(n, WHITE, [(c-.3, Y(2.88)), (c-.3, Y(3.3)), (c+.3, Y(3.3)), (c+.3, Y(2.88))], 0, .05)
    escudo(n, DIRTY, c, Y(2.9), .42, .36, .05, .09)
    copete(n, c, Y(3.3), .5, .2, 0)
    # Alarm lamp, camera and jamb box.
    n.box(('Concrete', 'd9b020'), r-.1, r+.06, Y(.72), Y(.9), .1, .22)
    n.box(WHITE, r-.5, r-.24, Y(.5), Y(.58), -.1, .03, back=True)
    n.box(DIRTY, l-.05, l+.05, Y(-.7), Y(-.55), .1, .12)
    # Gable over the parapet.
    C.quad(WALL, l, r, 8.9, 9.05)
    sweep = [(.5+.36*(1-cos(pi/2*t/6)), 10.75-1.1*sin(pi/2*t/6)) for t in range(7)]
    half = [(1.15, 8.9), (1.15, 9.62)]+sweep[::-1]+[(.42, 10.86), (.2, 11.0), (0, 11.04)]
    prisma(C, WALL, [(c-u, v) for u, v in half]+[(c+u, v) for u, v in half[-2::-1]], -.4, 0, WHITE, WHITE)
    cinta(f, WHITE, [(c-.5, 10.72), (c-.42, 10.86), (c-.2, 11.0), (c, 11.04), (c+.2, 11.0), (c+.42, 10.86), (c+.5, 10.72)], .1, -.42, .1)
    for g in (-1, 1):
        cinta(f, WHITE, [(c-u, v) for u, v in sweep[::-1]] if g < 0 else [(c+u, v) for u, v in sweep], .09, -.4, .05)
        p, q = sorted((c+g*1.12, c+g*1.52))
        C.box(WHITE, p, q, 8.95, 10.05, -.4, .08, back=True)
        for y0, y1, o in ((9.45, 9.55, .13), (9.95, 10.07, .16)):
            f.box(WHITE, p-.05, q+.05, y0, y1, -.44, o, back=True)
        pinaculo(f.near, f, (p+q)/2, -.16, 10.07, 1.25)
        rizo(n, WHITE, c+g*.17, 11.32, .15, -.1, g, 0 if g > 0 else pi)
    prisma(C, WHITE, [(c-.24, 11.12), (c-.1, 11.2), (c-.17, 11.45), (c, 11.62), (c+.17, 11.45), (c+.1, 11.2), (c+.24, 11.12)], -.3, -.12, WHITE)
    # The cornice lifts in an ogee and carries a large cast cartouche.
    for g in (-1, 1):
        cornisa(f, *sorted((c+g*1.0, c+g*1.6)), 0)
    for o0, o, col in ((0, .09, WHITE), (.2, .15, WHITE), (.45, .25, DIRTY)):
        pts = [(-1.0, 8.24), (-.8, 8.27), (-.6, 8.42), (-.35, 8.56), (0, 8.6), (.35, 8.56), (.6, 8.42), (.8, 8.27), (1.0, 8.24)]
        cinta(f, col, [(c+u, v+o0) for u, v in pts], .23, -.02, o)
    prisma(f, CAST, [(c+u, v) for u, v in ((0, 8.28), (-.22, 8.36), (-.42, 8.62), (-.46, 8.95), (-.6, 9.25), (-.42, 9.5), (-.2, 9.42), (0, 9.56),
                                           (.2, 9.42), (.42, 9.5), (.6, 9.25), (.46, 8.95), (.42, 8.62), (.22, 8.36))], .2, .42)
    escudo(n, CARVED, c, 8.45, .55, .75, .42, .48)
    for g in (-1, 1):
        rizo(n, CARVED, c+g*.42, 9.3, .15, .44, g, 0 if g > 0 else pi)
        rizo(n, CARVED, c+g*.33, 8.6, .12, .44, -g, 0 if g > 0 else pi)
    n.box(DIRTY, c-.1, c+.1, 10.05, 10.13, 0, .14)
    cuadro(n.part, CAST, f, c, .08, [(.05, 9.85), (.14, 10.05)])


def calle_tercera():
    """68 m of wall: 16 bays, two portals, the gate."""
    C = en(W, core)
    C.quad(WALL, 0, W.width, 5.8, SILL)
    holes = []
    for i in range(19):
        if i in (2, 16):
            continue
        a, e = PIL[i]+(.275 if i in WIDE else .19), PIL[i+1]-(.275 if i+1 in WIDE else .19)
        holes += [(*h, SILL, SPRING, CROWN) for h in arquitos(W, a, e)]
    portals = [(PIL[2], PIL[3]), (PIL[16], PIL[17])]
    u = 0
    for a, e in portals+[(W.width, W.width)]:
        C.arcade(WALL, u, a, SILL, HEAD+.1, [h for h in holes if u < h[0] < a], reveal=HONDO, n=8)
        C.box(WHITE, u, a, HEAD+.1, 8.95, -.3, .05, back=True)
        u = e
    windows = {0, 1, 3, 4, 7, 11, 14, 15, 17, 18}
    drops = {i: -baja((PIL[i]+PIL[i+1])/2) for i in range(19)}
    drops[0] = -ESQUINA                 # level round the corner; the rest is taken up at the pilaster and the portal
    drops[1] = (drops[1]-ESQUINA)/2
    for i in range(19):
        a, e, c = PIL[i], PIL[i+1], (PIL[i]+PIL[i+1])/2
        ia, ie = a+(.275 if i in WIDE else .19), e-(.275 if i+1 in WIDE else .19)
        if i in (2, 16):
            portal(W, c, 'norte' if i == 2 else 'sur')
            continue
        f = en(W, parte(f'Mid Calle 3ra · tramo {i+1:02}'), W_NEAR)
        cordon(f, ia, ie)
        arcada(f, ia, ie, i)
        if i != 9:
            cornisa(f, ia, ie)
            cresta(f, ia, ie)
        manchas(f, ia, ie, 5.8, 3, .45)
        if i == 9:
            puerta_cochera(W)
            continue
        drop = drops[i]
        y, top, x0, x1 = -.86*drop, -drop, a, e
        doors = []
        if i in (8, 10):                       # side doors cut into the bays next to the gate
            g = 1 if i == 8 else -1
            edge = e-.19 if i == 8 else a+.19
            p, q = sorted((edge, edge-g*.55))
            gate = acera(W, (PIL[9]+PIL[10])/2)+1.82
            d0, d1 = umbral((p+q)/2)+.03, gate+.28
            doors = [(p, q, d0, d1)]
            C.wall(WALL, p, q, d0, 3.6, [(p, q, d0, d1)], reveal=.55, jamb=WHITE)
            C.quad(NIGHT, p, q, d0, d1, -.55)
            f.box(('Concrete', 'b3ac9d'), p, q, d0-.5, d0+.015, -.54, .06)     # stone threshold down to the sidewalk
            n = en(W, parte('Near Puerta cochera'))
            verja(n, p+.02, q-.02, d0, d1-.18, -.12, 1, .03)
            m = (q+.15) if g < 0 else (p-.15)
            f.box(WHITE, m-.15, m+.15, d0-.5, gate+1.5, -.01, .09)
            x0, x1 = (q, e) if g < 0 else (a, p)
        hole = []
        if i in windows:
            cw = {17: 62.45, 18: 66.1, 15: 55.25}.get(i, c)
            hole = [(cw-.45, cw+.45, 1.41+y, 2.66+y, 0)]
            ventana(f, cw, y)
            manchas(f, cw-.7, cw+.7, 1.18+y, 3, .7)
        C.arcade(WALL, x0, x1, top-.1, 3.6, hole, reveal=.25, jamb=WHITE)
        C.quad(WALL, a, e, 3.6, 5.8)
        zocalo(f, x0 if i else 0, x1, top)
        # Lanterns, blank plates and service fittings as listed bay by bay.
        lamp = {1: 7.0, 3: 11.3, 5: c, 6: c, 8: 29.95, 10: 38.1, 12: c, 13: c, 15: 56.6, 17: 61.0}.get(i)
        if lamp:
            farol(f, lamp, .96-drop)
        if i == 10:
            f.panel(('Concrete', 'dccda6'), 37.3, 39.0, .3-drop, .62-drop, 0, .03)
        if i == 17:
            f.panel(('Concrete', 'dccda6'), 61.6, 63.4, .28-drop, .6-drop, 0, .03)
        if i == 11:
            f.box(('Metal', 'c9cac4'), 41.5, 42.0, .1-drop, .65-drop, 0, .18, W_NEAR)
            f.quad(('Metal', 'a4a7a4'), 41.55, 41.95, .15-drop, .6-drop, .187, W_NEAR)
            f.box(('Metal', 'b9bab4'), 41.72, 41.78, -.1-drop, .1-drop, 0, .05, W_NEAR)
        if i == 8:
            torno(W_NEAR, IRON, f, 29.3, .12, [(.06, -.66-drop), (.1, -.62-drop), (.1, -.5-drop), (.04, -.44-drop)], 8)
        if i == 14:                             # dome camera on its arm
            f.box(WHITE, 51.02, 51.06, 2.25-drop, 2.29-drop, .0, .5, W_NEAR, True)
            torno(W_NEAR, WHITE, f, 51.04, .5, [(.03, 1.98-drop), (.11, 2.08-drop), (.11, 2.2-drop), (.04, 2.28-drop)], 8)
        if i == 0:
            f.panel(('Concrete', 'd7d5cd'), .72, 1.25, .7-drop, .9-drop, 0, .03)
        if i == 15:
            f.panel(('Concrete', 'd7d5cd'), 53.85, 54.3, .95-drop, 1.1-drop, 0, .03)
    for i, u in enumerate(PIL):
        if i in (9, 10):
            pilastra(WF, u, .38, 5.0, f'calle {i+1:02}', strings=True)
            continue
        wide = i in WIDE
        near_drops = [drops[j] for j in (i-1, i) if 0 <= j < 19 and j not in (2, 16)]
        foot = BASE if wide and i else -max(near_drops)-.1
        pilastra(WF, u, .55 if wide else .38, foot, f'calle {i+1:02}', top=i not in (2, 3, 16, 17))
    # White pipe-like floodlights under the cornice and weeds on it.
    for u in (53.85, 57.5, 64.5, 10.5):
        W.box(WHITE, u-.04, u+.04, 8.02, 8.1, .1, .38, W_NEAR, True)
    WF.plants(53.0, 53.9, 9.0, .2, s.rng, drop=.08, density=5)
    WF.plants(57.0, 57.5, 6.3, .16, s.rng, drop=.08, density=8)


# South front ----------------------------------------------------------------
def frente_sur():
    """Free 5.7 metres beside the church: arched light, tall windows, attic and star gable."""
    S = b.front(14)
    F = 5.7
    f = en(S, parte('Mid Fachada sur'), parte('Near Fachada sur'))
    C, n = en(f, core), en(f, f.near)
    X = lambda t: t*F
    bays = [(X(.08), X(.22)), (X(.73), X(.90))]
    a, e = X(.30), X(.65)
    c, w = (a+e)/2, e-a
    lights = [(a+.08+i*(w-.16)/3+.075, a+.08+(i+1)*(w-.16)/3-.075) for i in range(3)]
    C.quad(GREY, 0, F, BASE, -.1)
    f.box(WHITE, 0, F, -.1, .05, -.01, .05)
    # Centre: two rows of barred lights, lunettes, then three tall arched windows.
    C.arcade(WHITE, a, e, -.1, 2.78, [(p, q, y0, y1, 0) for p, q in lights for y0, y1 in ((.15, 1.2), (1.4, 2.6))], reveal=.22)
    half = arc(a+.08, e-.08, 2.9, .95, 12)
    C.quad(WALL, a, e, 2.78, 4.85)
    for g, (p, q) in ((-1, lights[0]), (1, lights[2])):
        pts = [v for v in half if p-.01 <= v[0] <= q+.01]
        inner = p if g > 0 else q
        ring = ([(p, 2.9)] if g < 0 else [(p, 2.9)])+[(u, v-.1) for u, v in pts]+[(q, 2.9)]
        ring = [v for v in ring if v[1] >= 2.9]
        if g < 0:
            ring = [(p, 2.9), (p+.02, 3.1), (p+.2, 3.33), (q, 3.5), (q, 2.9)]
        else:
            ring = [(p, 2.9), (p, 3.5), (q-.2, 3.33), (q-.02, 3.1), (q, 2.9)]
        prisma(f, WHITE, [(u+(-.06 if u < inner else .06 if u > inner else 0), v+(.07 if v > 2.95 else 0)) for u, v in ring], 0, .05)
        prisma(n, NIGHT, ring, .03, .058)
        for i in range(1, 6):
            u = p+(q-p)*i/6
            k = abs(u-inner)/(q-p)
            n.quad(IRON, u-.01, u+.01, 2.9, 3.5-.42*k**1.7, .068)
        aro(n, IRON, (p+q)/2, 3.08, .09, .072, .016, 8)
    cinta(f, WHITE, arc(a+.02, e-.02, 2.9, .98, 12), .14, 0, .07)
    for u in (lights[0][1]+.075, lights[2][0]-.075):
        f.box(WHITE, u-.07, u+.07, 2.9, 3.62, 0, .09)
    cinta(f, WHITE, arc(lights[1][0], lights[1][1], 3.55, .2, 6), .06, 0, .06)
    hood = [(a-.06, 2.95), (a+.0, 3.33), (a+.24, 3.62), (a+.44, 3.74), (c-.36, 3.94), (c-.13, 4.06)]
    hood = suave(hood+[(2*c-u, v) for u, v in hood[::-1]], 2)
    cinta(f, BLUE, hood, .13, 0, .16)
    f.box(BLUE, c-.1, c+.1, 3.78, 4.2, 0, .21)
    for p, q in lights:
        for y0, y1 in ((.15, 1.2), (1.4, 2.6)):
            hueco(C, p, q, y0, y1, 0, -.22, VIDRIO)
            for u in (p, (p+q)/2-.025, q-.05):
                n.quad(MADERA, u, u+.05, y0, y1, -.19)
            for k in range(4):
                n.quad(MADERA, p, q, y0+(y1-y0-.05)*k/3, y0+(y1-y0-.05)*k/3+.05, -.186)
            reja(n, p, q, y0, y1, -.04, 5)
    for u in (a+.05, lights[0][1]+.075, lights[1][1]+.075, e-.05):
        n.box(WHITE, u-.1, u+.1, 2.52, 2.62, 0, .07)
        n.box(WHITE, u-.1, u+.1, .05, .2, 0, .06)
    f.box(WHITE, a, e, 1.2, 1.3, 0, .05)
    f.box(WHITE, a, e, 2.62, 2.74, 0, .06)
    f.box(DIRTY, a-.03, e+.03, 2.74, 2.88, 0, .12)
    # Blank name plate in place of the letters.
    n.box(('Concrete', 'd2ba8c'), a+.12, e-.12, 4.45, 4.7, 0, .02)
    f.box(WHITE, a-.04, e+.04, 4.85, 5.0, 0, .12)
    f.box(DIRTY, a-.06, e+.06, 5.0, 5.15, 0, .2)
    for u in (a+.06, lights[0][1]+.075, lights[1][1]+.075, e-.06):
        f.box(WHITE, u-.11, u+.11, 4.83, 5.17, 0, .25)
        f.box(WHITE, u-.075, u+.075, 5.17, 7.42, 0, .06)
        n.box(WHITE, u-.11, u+.11, 7.4, 7.52, 0, .11)
        n.box(WHITE, u-.1, u+.1, 5.17, 5.42, 0, .09)
    tall = [(p, q, 5.2, 7.5+(.35 if i == 1 else 0), (q-p)/2) for i, (p, q) in enumerate(lights)]
    C.arcade(WALL, a, e, 4.85, 8.3, tall, reveal=.24, n=8)
    for p, q, y0, sp, r in tall:
        hueco(C, p, q, y0, sp, r, -.24, VIDRIO)
        for u in (p, q-.06, (p+q)/2-.03):
            n.quad(MADERA, u, u+.06, y0, sp+(r-.02 if abs(u-(p+q)/2) < .1 else 0), -.2)
        for k in range(7):
            y = y0+(sp-y0-.05)*k/6
            n.quad(MADERA, p, q, y, y+.055, -.196)
        cinta(n, WHITE, arc(p-.09, q+.09, sp+.04, r+.1, 8)[1:-1], .05, 0, .05, False)
    # Side bays: barred window, oval medallion, one arched window.
    for p, q in bays:
        m, h = (p+q)/2, min(.5, q-p-.2)
        C.arcade(WALL, p, q, -.1, 2.9, [(m-h/2, m+h/2, 1.45, 2.6, 0)], reveal=.22, jamb=WHITE)
        C.quad(WALL, p, q, 2.9, SILL)
        C.arcade(WALL, p, q, SILL, 8.3, [(m-h/2, m+h/2, SILL, SPRING, h/2)], reveal=.22, n=8)
        hueco(C, m-h/2, m+h/2, 1.45, 2.6, 0, -.22)
        hueco(C, m-h/2, m+h/2, SILL, SPRING, h/2, -.22, VIDRIO)
        reja(n, m-h/2, m+h/2, 1.45, 2.6, -.04, 5)
        f.box(WHITE, p, q, 1.2, 1.32, 0, .07)
        f.box(WHITE, p, q, 1.32, 1.43, 0, .12)
        for u0, u1 in ((p, m-h/2), (m+h/2, q)):
            f.box(WHITE, u0, u1, 1.43, 2.7, 0, .04)
            n.box(CAST, (u0+u1)/2-.06, (u0+u1)/2+.06, 2.3, 2.72, .04, .18)
            f.box(WHITE, u0, u1, SILL, SPRING, 0, .05)
            n.box(WHITE, u0, u1, SPRING-.02, SPRING+.08, 0, .1)
        f.box(WHITE, p-.06, q+.06, 2.72, 2.85, 0, .22)
        f.box(DIRTY, p-.1, q+.1, 2.85, 2.98, 0, .3)
        copete(f, m, 2.98, .46, .3, .1)
        for u in (p+.04, q-.04):
            cuadro(n.part, CAST, f, u, .17, [(.2, 2.98), (.15, 3.06), (.09, 3.1), (.11, 3.15), (.02, 3.25)])
        torno_plano(n, GREY, m, 4.78, .2, .03, 20, 1.5)
        roseta(n, m, 4.78, .17)
        aro(n, WHITE, m, 4.78, .28, .05, .075, 20, 1.45)
        for g in (-1, 1):
            n.box(WHITE, m+g*.27-.05, m+g*.27+.05, 4.72, 4.84, 0, .07)
        n.box(WHITE, m-.05, m+.05, 5.14, 5.28, 0, .08)
        cinta(n, WHITE, arc(m-h/2-.1, m+h/2+.1, SPRING+.04, h/2+.1, 8)[1:-1], .05, 0, .05, False)
        for u in (m-h/2, m+h/2-.045, m-.02):
            n.quad(MADERA, u, u+.045, SILL, SPRING+.06, -.19)
        for k in range(4):
            n.quad(MADERA, m-h/2, m+h/2, SILL+k*.37, SILL+k*.37+.045, -.186)
        cordon(f, p, q)
    for t0, t1 in ((0, .08), (.22, .30), (.65, .73), (.90, 1.0)):
        u0, u1 = X(t0), X(t1)
        C.box(WHITE, u0, u1, -.1, 8.3, -.01, .1)
        cordon(f, u0-(.03 if t0 else 0), u1+(.03 if t1 < 1 else 0), .1)
        cornisa(f, u0-(.03 if t0 else 0), u1+(.03 if t1 < 1 else 0), .1)
    C.box(WHITE, 0, .28, BASE, -.1, -.01, .1)
    for p, q in bays:
        cornisa(f, p, q)
    for u0, u1 in ((0, a), (e, F)):
        C.box(WHITE, u0, u1, 8.3, 8.95, -.3, .04, back=True)
    # Low arch over the middle: the cornice lifts 30 cm, with yellow wall under it.
    C.box(WALL, a, e, 8.3, 8.9, -.3, 0, back=True)
    for o0, w_, o, col in ((0, .2, .1, WHITE), (.2, .25, .17, WHITE), (.45, .26, .27, DIRTY)):
        cinta(f, col, [(u, v+o0) for u, v in rebajado(a-.02, e+.02, 8.24, .3)], w_, -.02, o)
    f.box(WHITE, c-.09, c+.09, 9.16, 9.28, 0, .29)
    bolita(n.part, f, c, .17, 9.28, .6)
    # Attic with two blind discs.
    g0, g1 = X(.22), X(.73)
    prisma(C, WALL, [(g0, 8.9), (g0, 10.05), (g1, 10.05), (g1, 8.9)], -.45, 0, WALL, WALL)
    for u0, u1 in ((g0, X(.30)), (X(.65), g1)):
        C.box(WHITE, u0, u1, 8.95, 10.5, -.45, .08, back=True)
    for t in (.355, .595):
        torno_plano(n, ('Concrete', 'a9a697'), X(t), 9.67, .19, .03, 20)
        aro(n, WHITE, X(t), 9.67, .245, .05, .06, 20)
    for y0, y1, o, col in ((10.02, 10.16, .14, WHITE), (10.16, 10.32, .2, WHITE), (10.32, 10.5, .28, DIRTY)):
        f.box(col, g0-.04, g1+.04, y0, y1, -.47, o, back=True)
        for u0, u1 in ((g0, X(.30)), (X(.65), g1)):
            f.box(col, u0-.05, u1+.05, y0, y1, -.47, o+.08, back=True)
    for t in (.43, .52):
        f.box(CAST, X(t)-.13, X(t)+.13, 10.22, 10.53, .1, .36)
        n.box(CAST, X(t)-.09, X(t)+.09, 9.95, 10.22, .05, .24)
        n.box(CAST, X(t)-.05, X(t)+.05, 9.78, 9.95, 0, .13)
    for u in (X(.26), X(.69)):
        pinaculo(parte(f'Mid Pináculo sur ático {u:.1f}', 'Remates'), f, u, -.15, 10.5, .85)
    for u in (X(.95),):
        f.box(WHITE, u-.22, u+.22, 8.95, 9.05, -.2, .24)
        pinaculo(parte(f'Mid Pináculo sur {u:.1f}', 'Remates'), f, u, 0, 9.05, .9)
    # Stepped fret scrolls down to the side bays.
    for g, u0 in ((-1, g0), (1, g1)):
        pts = [(0, 8.95), (0, 9.95), (.16, 9.95), (.16, 9.62), (.28, 9.62), (.28, 9.35), (.46, 9.3), (.46, 9.12), (.62, 9.08), (.62, 8.95)]
        pts = [(u0+g*u, v) for u, v in pts]
        prisma(f, WALL, pts if g > 0 else pts[::-1], -.3, .02, WALL)
        for r0, yy in ((.14, 9.75), (.3, 9.3)):
            aro(n, shade_(WALL, .9), u0+g*r0*.55, yy-.25, .07, .026, .02, 4)
    # Crown: stepped yellow gable, star shield, ribbon, semicircular cap and cross.
    half = [(.98, 10.5), (.98, 10.95), (.78, 10.95), (.78, 11.2), (.6, 11.2), (.6, 11.55), (.5, 11.62), (.62, 11.68), (.62, 12.05), (.46, 12.1), (.46, 12.3), (.5, 12.42)]
    head = [(.5*cos(pi/2*i/6), 12.42+.4*sin(pi/2*i/6)) for i in range(1, 7)]
    full = half+head
    prisma(C, WALL, [(c-u, v) for u, v in full]+[(c+u, v) for u, v in full[-2::-1]], -.4, 0, WALL, shade_(WALL, .94))
    for g in (-1, 1):
        f.box(WHITE, *sorted((c+g*.3, c+g*.46)), 10.5, 12.25, 0, .08)
        f.box(WHITE, *sorted((c+g*.26, c+g*.54)), 12.25, 12.42, -.42, .13, back=True)
        for u, y, r in ((.86, 10.74, .1), (.68, 11.02, .09), (.54, 11.86, .09)):
            aro(n, shade_(WALL, .88), c+g*u, y, r, .012, .025, 4)
        rizo(n, BLUE, c+g*.5, 10.98, .11, .15, g, 0 if g > 0 else pi)
    cinta(f, BLUE, [(c-.5*cos(pi*i/10), 12.42+.34*sin(pi*i/10)) for i in range(11)], .13, -.44, .1)
    cinta(f, BLUE, [(c-.58, 10.98), (c-.4, 10.9), (c-.2, 11.0), (c, 10.92), (c+.2, 11.0), (c+.4, 10.9), (c+.58, 10.98)], .14, .06, .14)
    prisma(f, WHITE, [(c+u, v) for u, v in ((0, 11.14), (-.18, 11.26), (-.2, 11.5), (-.27, 11.72), (-.13, 11.72), (0, 11.84), (.13, 11.72), (.27, 11.72), (.2, 11.5), (.18, 11.26))], 0, .07)
    torno_plano(n, DIRTY, c, 11.5, .13, .078, 10, 1.15)
    n.part.face(WHITE, *[f.at(c-r*sin(pi*i/5), 11.5+r*cos(pi*i/5), .09) for i, r in enumerate([.12, .05]*5)][::-1])
    C.box(WHITE, c-.15, c+.15, 12.86, 12.98, -.35, -.02, back=True)
    C.box(WHITE, c-.05, c+.05, 12.98, 13.42, -.24, -.13, back=True)
    C.box(WHITE, c-.17, c+.17, 13.16, 13.26, -.24, -.13, back=True)
    manchas(f, .5, 5.1, 8.24, 5, .4)
    # Wall behind the church block, drain pipes and the wire at the corner.
    C.quad(WALL, F, S.width, BASE, nivel(SUR))
    C.part.face(WALL, S.at(F, 8.9, 0), S.at(F, BASE, 0), S.at(F, BASE, -.3), S.at(F, 8.9, -.3))
    f.box(CREAM, F-.12, F-.02, .05, 7.4, .1, .2, n.part, True)
    f.box(WET, F-.12, F-.02, BASE, .05, .1, .2, n.part, True)
    for y in (1.0, 3.2, 5.4):
        n.box(DIRTY, F-.14, F, y, y+.05, .1, .215)
    f.box(CREAM, F-.5, F-.02, 7.3, 7.4, .1, .2, n.part, True)
    f.box(CREAM, F-.5, F-.4, 7.4, 8.2, .1, .2, n.part, True)


# North return and sea wing ---------------------------------------------------
PLINTH, SOFFIT, EAVE = nivel(3.2), nivel(13.75), nivel(13.95)
SUR = 14.35


def esquina_norte():
    """Two ornate bays and the narrow yellow bay with its small gable."""
    N = b.front(1)
    f = en(N, parte('Mid Retorno norte'), parte('Near Retorno norte'))
    C, n = en(f, core), en(f, f.near)
    P = [(.1, .2), (3.4, .38), (6.9, .38), (N.width-.275, .55)]
    drop = -ESQUINA
    for (u0, w0), (u1, w1) in zip(P[1:], P[2:]):
        a, e = u0+w0/2, u1-w1/2
        c, y = (a+e)/2, -.86*drop
        C.quad(WALL, a, e, 3.2, SILL)
        C.arcade(WALL, a, e, -drop-.1, 3.2, [(c-.45, c+.45, 1.41+y, 2.66+y, 0)], reveal=.25, jamb=WHITE)
        C.arcade(WALL, a, e, SILL, HEAD+.1, [(*h, SILL, SPRING, CROWN) for h in arquitos(N, a, e)], reveal=HONDO, n=8)
        C.box(WHITE, a, e, HEAD+.1, 8.95, -.3, .05, back=True)
        ventana(f, c, y, round_sill=True)
        arcada(f, a, e, 3)
        cordon(f, a, e)
        cornisa(f, a, e)
        cresta(f, a, e)
        zocalo(f, a-.19, e+(.19 if w1 < .5 else .55), -drop)
        manchas(f, a, e, 5.8, 3, .5)
    # The plinth steps behind this pilaster: closed grey wall up to the higher of the two levels.
    C.quad(GREY, P[1][0]-.19, P[1][0], BASE, max(PLINTH, -drop)-.1)
    pilastra(f, P[1][0], .38, PLINTH-.1, 'norte 1', strings=False)
    pilastra(f, P[2][0], .38, -drop-.1, 'norte 2')
    pilastra(f, P[3][0], .55, -drop-.1, 'norte 3', top=False)
    # Corner blocks: pilaster, string course and cornice of both fronts meet in one arris.
    inglete(core, WHITE, -drop-.1, 8.3, .1, (.025, 0))
    for y0, y1, d, col in ((5.8, 5.92, .18, WHITE), (5.92, 6.13, .15, WHITE), (6.13, 6.25, .23, DIRTY), (7.98, 8.06, .14, WHITE),
                           (8.24, 8.44, .19, WHITE), (8.44, 8.69, .25, WHITE), (8.69, 8.95, .35, DIRTY)):
        inglete(f.part, col, y0, y1, d, (-.005, -.03))
    n.box(WHITE, N.width-.42, N.width-.2, 3.1, 3.5, .1, .2)
    # Narrow bay.
    a, e = 0, P[1][0]-.19
    c, y = 1.75, -.86*drop
    C.arcade(WALL, a, e, PLINTH-.1, 4.2, [(c-.25, c+.25, 1.41+y, 2.66+y, 0)], reveal=.22, jamb=WHITE)
    C.arcade(WALL, a, e, 4.2, 9.0, [(c-.25, c+.25, 6.5, 7.7, 0)], reveal=.22, jamb=WHITE)
    C.box(WALL, a, e, 8.6, 9.0, -.4, 0, back=True)
    ventana(f, c, y, .5, True, True)
    ventana(f, c, 5.07, .5, True, True)
    zocalo(f, a, e, PLINTH)
    C.box(WHITE, 0, .26, PLINTH, 8.9, -.01, .08)
    farol(f, 2.85, PLINTH+1.0)
    n.box(WHITE, .9, 1.35, PLINTH-.05, PLINTH+.62, 0, .12)
    n.quad(DIRTY, .95, 1.3, PLINTH, PLINTH+.57, .127)
    f.box(WHITE, 3.1, 3.18, PLINTH+.05, 8.4, .01, .09, n.part, True)
    f.box(WET, 3.1, 3.18, BASE, PLINTH+.05, .01, .09, n.part, True)
    sweep = [(.34+.66*(1-cos(pi/2*t/6)), 11.0-1.35*sin(pi/2*t/6)) for t in range(7)]
    half = [(1.25, 8.95), (1.25, 9.6)]+sweep[::-1]+[(.44, 11.08), (.44, 11.18), (.26, 11.3), (.14, 11.42), (0, 11.46)]
    prisma(C, WALL, [(c-u, v) for u, v in half]+[(c+u, v) for u, v in half[-2::-1]], -.4, 0, WHITE, WHITE)
    for g in (-1, 1):
        p, q = sorted((c+g*1.0, c+g*1.36))
        C.box(WHITE, p, q, 8.95, 10.1, -.4, .1, back=True)
        for y0, y1, o in ((9.5, 9.6, .16), (10.0, 10.12, .2)):
            f.box(WHITE, p-.05, q+.05, y0, y1, -.44, o, back=True)
        urna(n.part, f, (p+q)/2, -.15, 10.12, .85)
        cinta(f, WHITE, [(c-u, v) for u, v in sweep[::-1]] if g < 0 else [(c+u, v) for u, v in sweep], .09, -.4, .06)
        rizo(n, WHITE, c+g*.28, 11.1, .14, .07, g, 0 if g > 0 else pi)
    f.box(WHITE, c-1.4, c+1.4, 8.9, 9.02, -.02, .16)
    pinaculo(n.part, f, c, -.2, 11.44, .8)


def ala_mar():
    """Sea wing: twenty bays in groups of 6, 6 and 8, two piers, awnings, wide eaves."""
    m = b.front(3)
    b.front(2)
    p, q = m.at(m.width, 0, -2.05)[:2], m.at(.6, 0, -2.05)[:2]
    M = Front(core, b.near, p, q, Y0)
    L = M.width
    f = en(M, parte('Mid Ala del mar'), parte('Near Ala del mar'))
    C, n = en(f, core), en(f, f.near)
    K = 10.55/9.2
    H = lambda h: PLINTH+(h-1.3)*K
    bay = (L-6.0)/20
    stops, u = [], 0
    for size in (6, 6, 8):
        stops.append((u, size))
        u += size*bay+3.0
    C.quad(GREY, 0, L, BASE, PLINTH-.1)
    f.box(WHITE, 0, L, PLINTH-.1, PLINTH+.05, -.01, .05)
    CASE = ('Metal', '2b2725')
    r = s.rng
    for g, (start, size) in enumerate(stops):
        end = start+size*bay
        hole1, hole2, hole3 = [], [], []
        for i in range(size):
            c = start+(i+.5)*bay
            hole1 += [(c-.98, c-.23, H(1.58), H(3.72)), (c+.23, c+.98, H(1.58), H(3.72))]
            hole2 += [(c-.98, c-.1, H(5.2), H(6.85)), (c+.1, c+.98, H(5.2), H(6.85))]
            hole3.append((c-1.62, c+1.62, H(8.8), H(10.08)))
        C.wall(CREAM, start, end, PLINTH-.1, H(4.4), hole1, reveal=.2, jamb=WHITE)
        C.wall(CREAM, start, end, H(4.4), H(8.0), hole2, reveal=.16, jamb=WHITE)
        C.wall(CREAM, start, end, H(8.0), SOFFIT, hole3, reveal=.12, jamb=WHITE)
        f.box(WHITE, start, end, H(8.55), H(8.78), 0, .07)
        f.box(WHITE, start, end, H(10.2), SOFFIT, 0, .05)
        # One dark sheet over the whole low row, cut only at the piers.
        f.leanto(SHEET, start+.05, end-.05, H(4.45), H(3.98), .02, 1.05, .05)
        for i in range(size+1):
            u = min(end-.13, max(start+.13, start+i*bay))
            C.box(WHITE, u-.125, u+.125, PLINTH, SOFFIT, -.01, .08)
        for i in range(size):
            c = start+(i+.5)*bay
            for x in (c-.605, c+.605):
                C.quad(NIGHT if (i+g) % 4 else PANE, x-.375, x+.375, H(1.58), H(3.72), -.2)
                for z0, z1 in ((x-.47, x-.375), (x+.375, x+.47)):
                    f.box(WHITE, z0, z1, H(1.58), H(3.72)+.1, 0, .05, n.part)
                n.box(WHITE, x-.375, x+.375, H(3.72), H(3.72)+.1, 0, .05)
                for z in (x-.375, x+.285):
                    n.box(WHITE, z, z+.09, H(3.72)-.3, H(3.72), -.1, .04)
                for z in (x-.2, x-.01, x+.18):
                    n.quad(WHITE, z, z+.02, H(1.58), H(3.72), -.1)
                for k in range(1, 6):
                    y = H(1.58)+(H(3.72)-H(1.58))*k/6
                    n.quad(WHITE, x-.375, x+.375, y-.01, y+.01, -.096)
                n.box(WHITE, x-.5, x+.5, H(1.5), H(1.58), 0, .12)
                for z in (x-.36, x+.36):
                    n.box(WHITE, z-.06, z+.06, H(1.5)-.16, H(1.5), 0, .08)
            n.box(WHITE, c-1.1, c+1.1, H(5.2)-.1, H(5.2), 0, .12)
            n.box(WHITE, c-.7, c+.7, H(5.2)-.2, H(5.2)-.1, 0, .07)
            for z in (c-.9, c, c+.9):
                n.box(WHITE, z-.07, z+.07, H(5.2)-.3, H(5.2)-.1, 0, .09)
            for x in (c-.54, c+.54):
                C.quad(PANE if (i*3+g) % 5 else BLIND, x-.44, x+.44, H(5.2), H(6.85), -.16)
                open_ = (i*5+g*3+(x > c)) % 7 == 0
                if not open_:
                    for z in (x-.44, x-.03, x+.38):
                        n.quad(CASE, z, z+.06, H(5.2), H(6.85), -.12)
                    for k in range(5):
                        y = H(5.2)+(H(6.85)-H(5.2)-.05)*k/4
                        n.quad(CASE, x-.44, x+.44, y, y+.05, -.116)
                else:
                    hoja(n, x-.44 if x < c else x+.44, H(5.2), H(6.85), .44, CASE, -1 if x < c else 1)
            f.leanto(SHEET, c-1.3, c+1.3, H(7.55), H(7.12), .02, .95, .05)
            for z in (c-1.2, c, c+1.2):
                brazo(n, z, H(7.47), H(7.1), .9)
            for z in (c-bay/2+.2, c, c+bay/2-.25):
                brazo(n, z, H(4.38), H(3.95), .98)
            C.quad(PANE, c-1.62, c+1.62, H(8.8), H(10.08), -.12)
            for k in range(4):
                x = c-1.215+.81*k
                n.box(CREAM, x+.365, x+.445, H(8.8), H(10.08), -.12, 0) if k < 3 else None
                if (i*4+k+g) % 9 == 0:
                    hoja(n, x-.36, H(8.8), H(10.08), .5, CASE, -1, 3)
                    continue
                for z in (x-.36, x-.02, x+.31):
                    n.quad(CASE, z, z+.05, H(8.8), H(10.08), -.08)
                for j in range(4):
                    y = H(8.8)+(H(10.08)-H(8.8)-.05)*j/3
                    n.quad(CASE, x-.36, x+.36, y, y+.05, -.076)
            # Small dark vent in the soffit of each bay.
            v = [M.at(c+a, SOFFIT-.012, 1.0+d) for a, d in ((-.16, -.12), (-.16, .12), (.16, .12), (.16, -.12))]
            n.part.face(NIGHT, *v)
        manchas(f, start, end, H(8.55), size, .7, ('Concrete', 'd2bf90'))
        if g < 2:
            pier(f, end, end+3.0, H)
    # The eaves: flat soffit, dark edge, white board at the west end.
    core.face(('Concrete', 'e9e0c6'), M.at(0, SOFFIT, 0), M.at(L, SOFFIT, 0), M.at(L, SOFFIT, 2.1), M.at(0, SOFFIT, 2.1))
    w = L
    prisma(en(f, core), WHITE, [(w-.02, SOFFIT-.02), (w-.02, EAVE+.1), (w, EAVE+.1), (w, SOFFIT-.02)], .0, 2.12)
    # Paved strip between this wall and the mapped line.
    strip = Polygon([M.at(u, 0, d)[:2] for u, d in ((0, 0), (L, 0), (L, 2.05), (0, 2.05))]).buffer(0)
    s.sheet(core, ('Ground', '8c8b85', 'slab'), strip, s.walk_y, offset=-.01)
    # White east end with nine square windows, standing on a dark open frame.
    E = b.front(4)
    f = en(E, parte('Mid Testero del mar'), parte('Near Testero del mar'))
    C, n = en(f, core), en(f, f.near)
    top, slab = nivel(14.25), nivel(3.0)
    rows = [nivel(y) for y in (3.7, 7.6, 11.4)]
    w = E.width
    holes = [(w*t-.95, w*t+.95, y, y+1.95) for t in (.17, .5, .83) for y in rows]
    C.wall(PALE, 0, w, slab, top, holes, reveal=.3)
    for h in holes:
        C.quad(PANE, *h, -.3)
        for i in range(4):
            u = h[0]+(h[1]-h[0]-.05)*i/3
            n.quad(CASE, u, u+.05, h[2], h[3], -.26)
        for y in (h[2], h[2]+.9, h[3]-.06):
            n.quad(CASE, h[0], h[1], y, y+.06, -.256)
        for a, c in ((h[0]-.1, h[0]), (h[1], h[1]+.1)):
            n.box(WHITE, a, c, h[2]-.1, h[3]+.1, 0, .06)
        n.box(WHITE, h[0], h[1], h[2]-.1, h[2], 0, .1)
        n.box(WHITE, h[0], h[1], h[3], h[3]+.1, 0, .06)
    for t in (0, .333, .667, 1):
        u = min(w-.35, max(0, w*t-.175))
        f.box(WHITE, u, u+.35, slab, top, 0, .1)
    for y in (rows[1]-.75, rows[2]-.75):
        f.box(WHITE, 0, w, y, y+.28, 0, .07)
    f.box(WHITE, -.05, w+.05, top, top+.14, -.65, .18, back=True)
    f.box(WHITE, -.1, w+.1, slab-.3, slab, -.6, .35)
    dark, back_ = ('Concrete', '35393a'), w-2.05       # the wing wall stands 2.05 m behind the mapped corner
    C.box(dark, 0, back_, slab-.3, slab-.2, -1.25, -.6)  # soffit from the slab edge to the dark back panel
    C.quad(dark, 0, back_, BASE, slab-.3, -1.2)
    C.box(dark, back_-.03, back_, BASE, slab-.3, -1.2, -.58, back=True)
    C.quad(dark, back_-.03, w, BASE, slab-.3, -.58)
    for t in (0, .333, .667, 1):
        u = min(w-.3, max(0, w*t-.15))
        C.box(('Concrete', 'b9b3a4'), u, u+.3, BASE, slab-.3, -.35, 0)
    f.box(('Concrete', 'aaa596'), 0, w, nivel(1.35), nivel(1.6), -.3, -.02)
    # Short returns of the end block, flush with the mapped corner.
    for face, a, c in ((m, 0, .6), (b.edges[5], b.edges[5].width-.6, b.edges[5].width)):
        g = en(face, core)
        g.quad(PALE, a, c, slab, top, 0)
        g.quad(('Concrete', '55595a'), a, c, BASE, slab, 0)
    back = [m.at(.6, y, d) for y, d in ((slab, 0), (slab, -2.05), (top, -2.05), (top, 0))]
    core.face(PALE, *back)
    core.face(GREY, *[m.at(.6, y, d) for y, d in ((BASE, 0), (BASE, -2.05), (slab, -2.05), (slab, 0))])
    g = b.edges[5]
    core.face(PALE, *[g.at(u, y, d) for u, y, d in ((g.width-.6, EAVE-.2, .0), (g.width-.6, EAVE-.2, -12), (g.width-.6, top, -12), (g.width-.6, top, 0))])


def hoja(n, u, y0, y1, w, color, side, rows=4):
    """Casement leaf standing open at a right angle."""
    d = -.05
    for z in (d, d+w-.05):
        n.box(color, u-.02, u+.02, y0, y1, z, z+.05, back=True)
    for k in range(rows+1):
        y = y0+(y1-y0-.05)*k/rows
        n.box(color, u-.018, u+.018, y, y+.05, d+.05, d+w-.05, back=True)
    for g in ((d+.05, d+w-.05),):
        n.part.face(('Glass', '5d6e70'), n.at(u, y0, g[0]), n.at(u, y0, g[1]), n.at(u, y1, g[1]), n.at(u, y1, g[0]))


def brazo(n, u, y_wall, y_edge, depth):
    """White timber arm with its strut under an awning."""
    n.box(WHITE, u-.035, u+.035, y_edge-.1, y_edge-.02, 0, depth, back=True)
    for w in (-.03, .03):
        n.part.face(WHITE, n.at(u+w, y_edge-.55, .0), n.at(u+w, y_edge-.1, depth*.62), n.at(u+w, y_edge-.02, depth*.62), n.at(u+w, y_edge-.42, 0))
    n.part.face(WHITE, n.at(u-.03, y_edge-.55, 0), n.at(u+.03, y_edge-.55, 0), n.at(u+.03, y_edge-.1, depth*.62), n.at(u-.03, y_edge-.1, depth*.62))


def pier(f, a, e, H):
    """Plain cream pier that breaks through the eaves as a stepped gable."""
    C, n = en(f, core), en(f, f.near)
    c = (a+e)/2
    lo = BASE
    holes = [(c-.2, c+.2, H(5.1), H(6.9)), (c-.2, c+.2, H(8.5), H(10.0))]
    C.wall(CREAM, a, e, PLINTH-.1, H(10.4), holes, d=.22, reveal=.25)
    C.quad(GREY, a, e, lo, PLINTH-.1, .22)
    for u, k in ((a, 1), (e, 0)):
        for col, v0, v1 in ((GREY, lo, PLINTH-.1), (CREAM, PLINTH-.1, H(10.4))):
            pts = [f.at(u, v0, 0), f.at(u, v0, .22), f.at(u, v1, .22), f.at(u, v1, 0)]
            core.face(col, *(pts if k else pts[::-1]))
    for h in holes:
        C.quad(NIGHT, *h, .22-.25)
        n.box(WHITE, h[0]-.14, h[1]+.14, h[2]-.12, h[2], .22, .34)
        n.box(WHITE, h[0]-.1, h[1]+.1, h[3], h[3]+.1, .22, .3)
        n.quad(IRON, c-.01, c+.01, h[2], h[3], .1)
    y = H(10.4)
    half = [(1.5, y-.02), (1.5, EAVE+.5), (1.1, EAVE+.55), (1.1, EAVE+.95), (.7, EAVE+1.05), (.66, EAVE+1.45), (.3, EAVE+1.6), (.24, EAVE+1.8), (0, EAVE+1.84)]
    prisma(C, CREAM, [(c-u, v) for u, v in half]+[(c+u, v) for u, v in half[-2::-1]], 1.7, 2.18, CREAM, CREAM)
    prisma(C, CREAM, [(a, y), (a, EAVE), (e, EAVE), (e, y)], 0, 1.7, None)
    for k in (-1, 1):
        f.box(WHITE, *sorted((c+k*1.06, c+k*1.54)), EAVE+.5, EAVE+.6, 1.65, 2.25, back=True)
        f.box(WHITE, *sorted((c+k*.64, c+k*1.14)), EAVE+.95, EAVE+1.05, 1.65, 2.25, back=True)
    f.box(WHITE, a-.05, e+.05, y-.06, y+.1, 1.68, 2.26)
    n.box(WHITE, c-.3, c+.3, EAVE+.45, EAVE+.55, 2.18, 2.26)
    bolita(f.part, f, c, 1.94, EAVE+1.84, 1.7)


# Service walls, stair block and east wing ------------------------------------
G, N2, N3 = 4.22, 7.85, 11.15      # patio gallery levels, absolute metres
AXIS = W.at((PIL[9]+PIL[10])/2, 0)[:2]


def servicio():
    """Walls that no photo shows, in the manner of the wing they close."""
    f0 = b.front(5)
    f = en(f0, parte('Mid Patio de servicio'), parte('Near Patio de servicio'))
    C, n = en(f, core), en(f, f.near)
    L = f.width-.6
    # Over the water the plinth opens into the dark concrete frame seen under the east end.
    under = [(7.9+i*(L-7.9)/8+.35, 7.9+(i+1)*(L-7.9)/8-.35, BASE, nivel(2.3)) for i in range(3, 8)]
    C.wall(GREY, 0, L, BASE, PLINTH-.1, under, reveal=.9)
    for h in under:
        C.quad(('Concrete', '2d3132'), *h, -.9)
        f.box(('Concrete', 'aaa596'), h[0], h[1], nivel(1.05), nivel(1.3), -.3, -.05)
    f.box(WHITE, 0, L, PLINTH-.1, PLINTH+.05, -.01, .05)
    rows = [(nivel(4.3), nivel(6.0)), (nivel(7.9), nivel(9.7)), (nivel(11.7), nivel(13.1))]
    first = 7.9                                    # the stair block covers the first metres
    bays = 8
    w = (L-first)/bays
    holes = []
    for k, (y0, y1) in enumerate(rows):
        for i in range(bays):
            c = first+(i+.5)*w
            holes += [(c-.95, c-.1, y0, y1), (c+.1, c+.95, y0, y1)]
    for (y0, y1), lo, hi in zip(rows, (PLINTH-.1, nivel(7.0), nivel(11.0)), (nivel(7.0), nivel(11.0), EAVE-.2)):
        C.wall(CREAM, 0, L, lo, hi, [h for h in holes if h[3] == y1], reveal=.2, jamb=WHITE)
    for a, e, y0, y1 in holes:
        C.quad(PANE, a, e, y0, y1, -.2)
        for z in (a, (a+e)/2-.025, e-.05):
            n.quad(('Metal', '6f5f50'), z, z+.05, y0, y1, -.16)
        for k in range(4):
            y = y0+(y1-y0-.05)*k/3
            n.quad(('Metal', '6f5f50'), a, e, y, y+.05, -.156)
        n.box(WHITE, a-.06, e+.06, y0-.1, y0, 0, .1)
    for y in (nivel(6.85), nivel(10.85)):
        f.box(WHITE, 0, L, y, y+.18, 0, .06)
    for i in range(bays+1):
        u = min(L-.15, first+i*w)
        C.box(WHITE, u-.12, u+.12, PLINTH, EAVE-.2, -.01, .07)
    for i, y in ((1, 6.25), (3, 9.95), (4, 6.25), (5, 9.95), (7, 6.25)):
        f.cooler(first+(i+.5)*w-.4, nivel(y), 0)
    for i in (2, 5):
        u = first+i*w+.22
        n.box(CREAM, u, u+.1, PLINTH+.05, EAVE-.25, .02, .12, back=True)
        n.box(WET, u, u+.1, BASE, PLINTH+.05, .02, .12, back=True)
    manchas(f, first, L, nivel(6.85), 8, .8, ('Concrete', 'd2bf90'))
    # Stair block in the inner corner.
    top = nivel(12.9)
    for i in (6, 7, 8, 9):
        g0 = b.front(i)
        g = en(g0, f.part, f.near)
        D = en(g, core)
        holes = []
        if g.width > 5:
            c = g.width*.5
            holes = [(c-.45, c+.45, nivel(y), nivel(y+1.2)) for y in (5.4, 8.9, 11.2)] if i != 7 else []
            if i == 8:
                holes.append((1.0, 2.0, nivel(3.35), nivel(5.5)))
        D.wall(PALE, 0, g.width, PLINTH-.1 if i != 8 else nivel(3.3), top, holes, reveal=.18)
        D.quad(GREY, 0, g.width, BASE, PLINTH-.1 if i != 8 else nivel(3.3))
        for h in holes:
            if h[0] == 1.0:
                g.door(*h, 0, .18, ('Metal', '767c80'), 1, 'plank')
                g.box(('Concrete', '9a968c'), .8, 2.2, BASE, nivel(3.3), 0, 1.1)
                for k in range(18):
                    x, z, _ = g.at(2.2+(k+.5)*.28, 0, .55)
                    y = nivel(3.3)-(k+1)*.17
                    if Y0+y < s.ground(x, z)+.1:
                        break
                    g.box(('Concrete', '9a968c'), 2.2+k*.28, 2.48+k*.28, nivel(s.ground(x, z)-.4), y, 0, 1.1, back=True)
                g.rail(IRON, .8, 2.2, nivel(3.3), 1.0, 1.0)
                continue
            D.quad(PANE, *h, -.18)
            g.grille(h[0], h[1], h[2], h[3], 0, .06, step=.15)
            g.box(WHITE, h[0]-.1, h[1]+.1, h[2]-.1, h[2], 0, .1, g.near)
        g.box(WHITE, 0, g.width, top, top+.16, -.25, .1, back=True)
    box_ = Polygon([b.edges[9].at(0, 0)[:2], b.edges[9].at(b.edges[9].width, 0)[:2], b.edges[7].at(b.edges[7].width, 0)[:2], b.edges[7].at(0, 0)[:2]]).convex_hull
    b._top(('Concrete', 'a3a098'), box_, Y0+top+.02)
    x, z = box_.centroid.coords[0]
    for dx, dz in ((-1.6, -1.2), (.9, .8)):
        n.part.bar(('Metal', 'c3c5c0'), (x+dx, z+dz), (1, 0), 1.3, .95, Y0+top+.14, Y0+top+1.05)
        n.part.bar(('Metal', '55595b'), (x+dx, z+dz), (1, 0), .7, .7, Y0+top+1.05, Y0+top+1.09)
    # Wall to the church: plain plaster and a narrow light well.
    for i in (11, 12, 13):
        g0 = b.front(i)
        g = en(g0, f.part, f.near)
        D = en(g, core)
        holes = []
        if i == 13:
            for k in range(7):
                u = (k+.5)*g.width/7
                holes += [(u-.3, u+.3, nivel(y), nivel(y+.9)) for y in (6.0, 9.4, 12.6) if not (k == 3 and y < 7)]
        D.wall(CREAM if i != 11 else PALE, 0, g.width, BASE, nivel(SUR), holes, reveal=.14)
        for h in holes:
            D.quad(PANE, *h, -.14)
            g.louvres(*h, 0, .12, ('Glass', '8b9a9a'), .18)
        if i == 13:
            for k in (1, 3, 5, 6):
                u = k*g.width/7
                g.box(CREAM, u, u+.11, nivel(4.3), nivel(SUR-.2), .02, .13, g.near, True)
            g.box(('Concrete', 'c9b58a'), 0, g.width, nivel(4.4), nivel(4.6), 0, .04)


def ala_este():
    """Loggias over the rough sea wall, and the yellow south end with its window strips."""
    f0 = b.front(10)
    f = en(f0, parte('Mid Ala este'), parte('Near Ala este'))
    C, n = en(f, core), en(f, f.near)
    L, cut, top = f.width, 10.2, nivel(13.55)
    lev = [nivel(y) for y in (G, N2, N3)]
    C.quad(RUBBLE, 0, L, BASE, lev[0]-.25)
    C.box(WHITE, 0, L, lev[0]-.25, lev[0], -.3, .12)
    # South end.
    strips = [(1.15+k*2.2, 1.9+k*2.2) for k in range(4)]
    C.wall(WALL, 0, cut, lev[0], top, [(a, e, lev[0]+1.0, top-1.0) for a, e in strips], reveal=.25)
    for a, e in strips:
        C.quad(NIGHT, a, e, lev[0]+1.0, top-1.0, -.25)
        for k in range(12):
            y = lev[0]+1.0+(top-2.0-lev[0])*k/12
            n.box(WHITE if k % 4 == 0 else FRAME, a, e, y, y+(.3 if k % 4 == 0 else .05), -.25, -.17)
        n.box(FRAME, (a+e)/2-.025, (a+e)/2+.025, lev[0]+1.0, top-1.0, -.25, -.18)
        n.box(WHITE, a-.08, e+.08, lev[0]+.9, lev[0]+1.0, 0, .12)
    for k in range(5):
        u = .5+k*2.2
        C.box(CREAM, u-.16, u+.16, lev[0], top-.5, -.01, .12)
    f.box(PALE, 0, cut, top-.5, top, 0, .16)
    # Three open levels on slim posts.
    posts = 12
    w = (L-cut)/posts
    wall = WARM
    for k, y in enumerate(lev):
        hi = lev[k+1]-.3 if k < 2 else top
        a, e = cut, L
        if k == 0:                                  # the ground floor is open through to the patio
            a0, e0 = ABIERTO
            C.quad(wall, a, a0, y, hi, -3)
            C.quad(wall, e0, e, y, hi, -3)
        elif k == 1:
            C.quad(wall, a, e, y, hi, -3)
        else:
            C.quad(wall, a, e, y, hi, -.5)
        C.box(WHITE, a, e, hi, hi+.3 if k < 2 else hi+.02, -3.05, .15)
        for i in range(posts+1):
            u = min(L-.25, cut+i*w)
            C.box(WHITE, u, u+.25, y, hi, -.28, 0, back=True)
        for i in range(posts):
            u = cut+(i+.5)*w
            if k == 2:
                C.quad(PANE, u-w/2+.3, u+w/2-.05, y+.95, hi-.15, -.49)
                for j in range(5):
                    z = u-w/2+.3+(w-.4)*j/4
                    n.box(WHITE, z, z+.05, y+.95, hi-.15, -.5, -.42)
                f.box(PALE, u-w/2+.25, u+w/2, y, y+.95, -.5, -.06)
                continue
            n.rail(WHITE, u-w/2+.25, u+w/2, y, 1.0, -.16, .2)
            inside = k or not ABIERTO[0] < u < ABIERTO[1]
            if inside and i % 3 != 1:
                C.quad(NIGHT, u-.7, u+.7, y+.9, y+2.3, -2.98)
                n.box(FRAME, u-.03, u+.03, y+.9, y+2.3, -2.98, -2.93)
                n.box(WHITE, u-.8, u+.8, y+.8, y+.9, -3, -2.9)
            elif inside:
                n.quad(BROWN, u-.55, u+.55, y+.02, y+2.3, -2.97)
                n.box(WHITE, u-.02, u+.02, y+.02, y+2.3, -2.97, -2.95)
        if k < 2:                                   # floors of the loggia
            C.part.face(('Concrete', 'b9a98c'), C.at(e, y, -3), C.at(a, y, -3), C.at(a, y, 0), C.at(e, y, 0))
    for u, d in ((cut, 1), (L, -1)):
        pts = [f.at(u, lev[0], 0), f.at(u, lev[0], -3), f.at(u, top, -3), f.at(u, top, 0)]
        core.face(WALL, *pts[::d])


# Patio --------------------------------------------------------------------------
HOLE = Polygon(Polygon(s.footprints[REF].interiors[0]).exterior)
INNER = list(HOLE.exterior.coords)[:-1]
MIDDLE = HOLE.centroid.coords[0]
SW, NW, NE, SE = (min(INNER, key=lambda p: abs(p[0]-x)+abs(p[1]-z)) for x, z in ((-1451, 1827), (-1447, 1777), (-1413, 1780), (-1418, 1830)))
DEEP = 2.6


def paso(f, q=AXIS):
    """Where the gate axis crosses a wall, in metres from its left end."""
    d = W.n
    k = ((f.p[0]-q[0])*f.n[0]+(f.p[1]-q[1])*f.n[1])/(d[0]*f.n[0]+d[1]*f.n[1])
    x, z = q[0]+d[0]*k, q[1]+d[1]*k
    return (x-f.p[0])*f.a[0]+(z-f.p[1])*f.a[1], abs(k)


_east = muro(NE, SE, toward=MIDDLE)
_u, _ = paso(_east)
_x, _z, _ = _east.at(_u, 0)
_e10 = b.edges[10]
_c = (_x-_e10.p[0])*_e10.a[0]+(_z-_e10.p[1])*_e10.a[1]
ABIERTO = (_c-7.5, _c+7.5)          # open hall between patio and sea, in metres along edge 10


def baranda(f, u0, u1, y, d=0, height=1.0, n=None):
    """White balustrade with slim turned balusters."""
    f.box(WHITE, u0, u1, y+height-.12, y+height, d-.13, d+.05, f.part, True)
    f.box(WHITE, u0, u1, y+.02, y+.12, d-.1, d+.02, f.near, True)
    n = n or max(2, round((u1-u0)/.27))
    for i in range(n):
        u = u0+(u1-u0)*(i+.5)/n
        f.box(WHITE, u-.045, u+.045, y+.12, y+.5, d-.085, d+.005, f.near)
        f.box(WHITE, u-.028, u+.028, y+.5, y+height-.12, d-.068, d-.012, f.near)


def galeria(p, q, name, levels, eave, color, gate=None, open_=None, stairs=False):
    """One side of the patio: arcades in front, warm wall with brown doors behind."""
    f0 = muro(p, q, toward=MIDDLE)
    f = en(f0, parte(f'Mid Patio {name}', 'Patio'), parte(f'Near Patio {name}', 'Patio'))
    L = f.width
    n = max(3, round(L/3.32))
    w = L/n
    if gate is not None:                 # centre one bay on the gate axis
        k = round(gate/w-.5)
        first = gate-(k+.5)*w
        cuts = [0]+[first+i*w for i in range(-1, n+2) if .9 < first+i*w < L-.9]+[L]
    else:
        cuts = [i*w for i in range(n+1)]
    tops = levels[1:]+[eave]
    for k, (y, hi) in enumerate(zip(levels, tops)):
        pier_ = .36 if k == 0 else .28
        spring = y+2.75 if hi-y > 3.9 else y+2.35
        holes = [(a+pier_/2, e-pier_/2, y, spring, min(.55, hi-.5-spring)) for a, e in zip(cuts, cuts[1:])]
        en(f, f.part).arcade(WHITE, 0, L, y, hi, holes, reveal=.34, n=6)
        f.box(('Concrete', 'd9a94e'), 0, L, hi-.2, hi-.08, 0, .07)
        for u in cuts:
            l, r = max(0, u-pier_/2), min(L, u+pier_/2)
            f.box(WHITE, l, r, y, y+.4 if k == 0 else y+1.05, 0, .05, f.near)
            f.box(WHITE, max(0, l-.05), min(L, r+.05), spring-.16, spring, 0, .08, f.near)
            f.box(WHITE, max(0, l-.03), min(L, r+.03), spring-.42, spring-.36, 0, .05, f.near)
        if k:
            for a, e in zip(cuts, cuts[1:]):
                if gate is not None and k == 1 and a < gate < e:
                    continue
                baranda(f, a+pier_/2, e-pier_/2, y, -.06)
        # Ceiling and floor of the gallery.
        for yy, col, up in ((hi-.02 if k == len(levels)-1 else hi-.16, ('Concrete', 'ece2c8'), 0), (y, ('Ground', 'b98a5c', 'paver'), 1)):
            if k == 0 and up:
                continue
            quad = [f.at(u, yy, d) for u, d in ((-DEEP if up == 0 else 0, -DEEP), (-0 if up else -DEEP, -.02), (L if up else L+DEEP, -.02), (L if up else L+DEEP, -DEEP))]
            f.part.face(col, *(quad if not up else quad[::-1]))
    # Cornice with square dentils.
    f.box(WHITE, 0, L, eave, eave+.14, -.3, .1)
    f.box(WHITE, 0, L, eave+.14, eave+.34, -.3, .22)
    for i in range(round(L/.42)):
        u = (i+.25)*L/round(L/.42)
        f.box(WHITE, u, u+.18, eave-.14, eave, 0, .12, f.near)
    # Back wall with its doors and windows.
    R = Front(f.part, f.near, *[f.at(u, 0, -DEEP)[:2] for u in (L+DEEP, -DEEP)], Y0)
    for k, (y, hi) in enumerate(zip(levels, tops)):
        holes = []
        for i, (a, e) in enumerate(zip(cuts, cuts[1:])):
            c = (a+e)/2+DEEP
            if open_ and k == 0 and open_[0] < c-DEEP < open_[1]:
                continue
            if gate is not None and k == 0 and a < gate < e and not open_:
                holes.append((c-GATE/2, c+GATE/2, y-.15, nivel(6.75), 'paso'))
                continue
            if e-a < 2:
                continue
            if k == 0:
                if (i+len(name)) % 3 == 1:
                    holes.append((c-.5, c+.5, y, y+2.3, 'puerta'))
                else:
                    holes.append((c-.45, c+.45, y+.95, y+2.25, 'ventana'))
            else:
                holes.append((c-.95, c-.05, y+(0 if (i+k) % 2 else .75), y+2.95, 'balcon'))
                holes.append((c+.3, c+1.1, y+.75, y+2.95, 'balcon'))
        top = hi if k == len(levels)-1 else hi-.1
        pieces = [(0, R.width)]
        if open_ and k == 0:
            pieces = [(0, open_[0]+DEEP), (open_[1]+DEEP, R.width)]
        for p0, p1 in pieces:
            en(R, f.part).arcade(color, p0, p1, y-.2, top, [(*h[:4], 0) for h in holes if p0 <= h[0] < p1], reveal=.16, jamb=BROWN)
        for a, e, y0, y1, kind in holes:
            if kind == 'paso':
                continue
            glass = y1-.62 if kind == 'balcon' else y1
            R.quad(BROWN if kind == 'puerta' else ('Glass', 'a9b6ae'), a, e, y0, y1, -.16)
            if kind == 'balcon':
                R.quad(('Glass', '69746c'), a+.05, e-.05, glass+.08, y1-.06, -.13, R.near)
                R.box(color, a, e, glass-.03, glass+.1, -.16, .0, R.near)
            m = (a+e)/2
            for z in (a, m-.045, e-.06):
                R.box(BROWN, z, z+(.09 if z == m-.045 else .06), y0, glass, -.16, -.1, R.near)
            for v in (.0, .33, .66, .96):
                v0 = y0+(glass-y0)*v
                R.box(BROWN, a, e, v0, v0+(.05 if v else .1), -.16, -.11, R.near)
            if kind != 'balcon':
                R.box(('Concrete', 'a8a593'), a+.04, e-.04, y1+.35, y1+.85, 0, .03, R.near)
            else:
                cinta(en(R, R.near), WHITE, arc(a-.05, e+.05, y1+.05, .14, 4), .06, 0, .04)
    # The two ends of each gallery, where the next wing begins.
    return f


def escalera(f, c, side, floor, upper, color=WHITE):
    """Two flights beside the gate bay: out to a landing at mid height, then back to the bridge."""
    n = 12
    half = (upper-floor)/2
    run, near_edge = 3.5, 1.72
    X = lambda t: c+side*(near_edge+t)
    for j, (d0, d1, lo, way) in enumerate(((.12, 1.12, floor, 1), (1.22, 2.22, floor+half, -1))):
        for i in range(n):
            t0 = run*i/n if way > 0 else run-run*i/n
            t1 = t0+way*run/n
            y = lo+half*(i+1)/n
            a, e = sorted((X(t0), X(t1)))
            f.box(('Concrete', 'd9d2c2'), a, e, y-half/n-.16, y, d0, d1, f.part, True)
            z = (a+e)/2
            f.box(WHITE, z-.035, z+.035, y, y+.78, d1-.1, d1-.03, f.near, True)
        # Sloping hand rail and string.
        t0, t1 = (0, run) if way > 0 else (run, 0)
        for off, h, d in ((.78, .12, d1-.15), (-.28, .2, d1-.04)):
            p, q = (X(t0), lo+off), (X(t1), lo+half+off)
            if p[0] > q[0]:
                p, q = q, p
            prisma(f, color, [(q[0], q[1]), (p[0], p[1]), (p[0], p[1]+h), (q[0], q[1]+h)], d, d+.14, color)
    a, e = sorted((X(run), X(run+1.1)))
    y = floor+half
    f.box(color, a, e, y-.22, y, .1, 2.24, back=True)
    baranda(f, a, e, y, 2.2, .9)
    f.box(color, (a+e)/2-.18, (a+e)/2+.18, floor, y-.5, .9, 1.3, back=True)
    f.box(color, (a+e)/2-.3, (a+e)/2+.3, y-.5, y-.22, .6, 1.8, f.near, True)


GATE = PIL[10]-PIL[9]-.38


def patio():
    lev = [nivel(y) for y in (G, N2, N3)]
    oeste = muro(SW, NW, toward=MIDDLE)
    gw, depth = paso(oeste)
    upper = nivel(8.65)
    o = galeria(SW, NW, 'oeste', [lev[0], upper], nivel(13.2), WARM, gate=gw)
    galeria(SW, SE, 'sur', [lev[0], lev[1], nivel(11.35)], nivel(15.15), WARM)
    galeria(NW, NE, 'norte', lev, nivel(13.55), WARM)
    este = muro(NE, SE, toward=MIDDLE)
    ge, _ = paso(este)
    e = galeria(NE, SE, 'este', lev, nivel(13.55), WARM, gate=ge, open_=(ge-7.5, ge+7.5))
    # Bridges and paired stairs at both ends of the gate axis.
    for f, c, up in ((o, gw, upper), (e, ge, lev[1])):
        f.box(WHITE, c-1.72, c+1.72, up-.28, up, 0, 2.26, back=True)
        baranda(f, c-1.72, c-.8, up, 2.22)
        baranda(f, c+.8, c+1.72, up, 2.22)
        f.box(WHITE, c-.8, c+.8, up, up+1.12, 2.08, 2.26, back=True)
        arabesco(f, c-.45, c+.45, up+.14, up+1.0, 2.26, medal=up+.57)
        for g in (-1, 1):
            escalera(f, c, g, lev[0]-.1, up)
            f.box(WHITE, c+g*1.5-.15, c+g*1.5+.15, lev[0]-.1, up-.28, 1.9, 2.2, back=True)
        f.plants(c-1.6, c+1.6, up+1.1, 2.2, s.rng, drop=.45, density=14)
    # Gate passage through the west wing.
    f = en(W, parte('Mid Pasaje de la puerta', 'Patio'), parte('Near Pasaje de la puerta', 'Patio'))
    c, h = (PIL[9]+PIL[10])/2, GATE/2
    y0, y1, top = acera(W, c), nivel(4.1), nivel(6.75)
    D = depth-DEEP+.3
    for g in (-1, 1):
        u = c+g*h
        pts = [f.at(u, y0-.5, -.3), f.at(u, y1-.3, -D), f.at(u, top, -D), f.at(u, top, -.3)]
        f.part.face(WARM, *(pts if g > 0 else pts[::-1]))
        n = f.near
        for k in range(1, 3):
            f.box(WHITE, *sorted((u, u-g*.1)), y0, top, -D*k/3-.2, -D*k/3+.2, n, True)
        f.box(BROWN, *sorted((u, u-g*.05)), y1, y1+2.05, -D*.55-.5, -D*.55+.5, n, True)
    f.part.face(('Concrete', 'd8c7a0'), f.at(c-h, top, 0), f.at(c+h, top, 0), f.at(c+h, top, -D), f.at(c-h, top, -D))
    # Pavement runs in at street level on both jambs; the tile starts behind the gate and climbs to the patio.
    p, q = c-h-.1, c+h+.1
    yp, yq = umbral(p), umbral(q)
    for col, rows in ((('Ground', 'b3ac9d', 'slab'), ((.05, yp, yq), (-.34, yp, yq))),
                      (('Ground', 'a77a52', 'paver'), ((-.34, yp, yq), (-D-.1, y1, y1)))):
        for (d0, lp, lq), (d1, mp, mq) in zip(rows, rows[1:]):
            f.part.face(col, f.at(q, lq, d0), f.at(p, lp, d0), f.at(p, mp, d1))
            f.part.face(col, f.at(q, lq, d0), f.at(p, mp, d1), f.at(q, mq, d1))
    # Its outer edge dips below the sidewalk along gate and side doors, so no upstand can show.
    stops = [PIL[9]-1.04+(PIL[10]-PIL[9]+2.08)*i/6 for i in range(7)]
    slab_ = ('Ground', 'b3ac9d', 'slab')
    for p, q in zip(stops, stops[1:]):
        rim, toe = (lambda u: f.at(u, umbral(u), .05)), (lambda u: f.at(u, umbral(u)-.34, .8))
        f.part.face(slab_, rim(q), rim(p), toe(p))
        f.part.face(slab_, rim(q), toe(p), toe(q))
    for u, k in ((stops[0], 1), (stops[-1], -1)):
        f.part.face(slab_, *[f.at(u, umbral(u)+v, d) for v, d in ((0, .05), (-.34, .8), (-.5, .05))][::k])
    f.part.face(WARM, f.at(c+h, y0+2.58, -.02), f.at(c-h, y0+2.58, -.02), f.at(c-h, top, -.02), f.at(c+h, top, -.02))
    piso(ge, este)
    # Smooth round columns with planter collars and the light frame they carry.
    part, near = parte('Mid Columnas del patio', 'Patio'), parte('Near Columnas del patio', 'Patio')
    along = lambda t, k: tuple((1-k)*((1-t)*SW[i]+t*SE[i])+k*((1-t)*NW[i]+t*NE[i]) for i in (0, 1))
    frame = nivel(15.5)
    for t in (.17, .6):
        for k in (.1, .9):
            x, z = along(t, k)
            g = Front(part, near, (x+1, z), (x-1, z), Y0)
            g = g if g.width else g
            u, d = 1, 0
            y = nivel(4.1)
            torno(part, PALE, g, u, d, [(.66, y), (.66, y+.42), (.46, y+.45), (.46, frame)], 14)
            torno(part, PALE, g, u, d, [(.46, y+3.0), (1.0, y+3.35), (1.12, y+3.4), (1.12, y+3.8), (.95, y+3.8)], 12)
            for i in range(64):
                a, r = s.rng.uniform(0, tau), s.rng.uniform(.9, 1.3)
                p = (x+cos(a)*.8, z+sin(a)*.8, Y0+y+3.8)
                q = (x+cos(a)*r, z+sin(a)*r, Y0+y+3.8+s.rng.uniform(.05, .5))
                w = (-sin(a)*.09, cos(a)*.09)
                tip = (x+cos(a)*(r+.22), z+sin(a)*(r+.22), q[2]-s.rng.uniform(.2, .5))
                col = ('Ground', s.rng.choice(('4d7a33', '6b9440', '3c6230')), 'plain')
                near.face(col, p, (q[0]+w[0], q[1]+w[1], q[2]), tip, (q[0]-w[0], q[1]-w[1], q[2]))
        p, q = along(t, .015), along(t, .985)
        m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
        L = dist(p, q)
        part.bar(PALE, m, ((q[0]-p[0])/L, (q[1]-p[1])/L), L+.2, .22, Y0+frame, Y0+frame+.36)
    for i in range(12):
        k = (i+.5)/12
        p, q = along(.02, k), along(.98, k)
        L = dist(p, q)
        part.bar(PALE, ((p[0]+q[0])/2, (p[1]+q[1])/2), ((q[0]-p[0])/L, (q[1]-p[1])/L), L+.2, .09, Y0+frame+.36, Y0+frame+.52)
    # Edge beam all round, so that no bar ends in the air.
    for p, q, more in ((along(.02, .015), along(.98, .015), .24), (along(.02, .985), along(.98, .985), .24),
                       (along(.02, .015), along(.02, .985), -.24), (along(.98, .015), along(.98, .985), -.24)):
        L = dist(p, q)
        part.bar(PALE, ((p[0]+q[0])/2, (p[1]+q[1])/2), ((q[0]-p[0])/L, (q[1]-p[1])/L), L+more, .24, Y0+frame+.3, Y0+frame+.56)


def plano(part, color, shape, h, centre=None):
    """Level floor. With a centre the joints run in rings round it."""
    for poly in polygons(shape):
        for tri in get_parts(constrained_delaunay_triangles(poly)):
            p, q, r = tri.exterior.coords[:3]
            k = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(k) < 1e-3:
                continue
            pts = (p, q, r) if k > 0 else (p, r, q)
            uv = None
            if centre:
                from math import atan2
                m = tri.centroid
                a0 = atan2(m.y-centre[1], m.x-centre[0])
                R = round(hypot(m.x-centre[0], m.y-centre[1])/2)*2+1
                uv = []
                for x, z in pts:
                    a = atan2(z-centre[1], x-centre[0])-a0
                    a = (a+pi) % tau-pi
                    uv.append(((a+a0)*R, hypot(x-centre[0], z-centre[1])))
            part.face(color, *[(x, z, h) for x, z in pts], uv=uv)


def piso(ge, este):
    """Patio floor in rings of tan tile, pale margin one step up and the compass medallion."""
    part, near = parte('Mid Piso del patio', 'Patio'), parte('Near Piso del patio', 'Patio')
    low, high = 4.1, G
    margin = 2.3
    field = HOLE.buffer(-margin, join_style='mitre')
    ux, uz = (SE[0]-SW[0])/dist(SE, SW), (SE[1]-SW[1])/dist(SE, SW)
    gx, gz, _ = este.at(ge, 0)
    c = (gx-ux*14.5, gz-uz*14.5)
    disc = Polygon([(c[0]+3.5*cos(tau*i/32), c[1]+3.5*sin(tau*i/32)) for i in range(32)])
    rings = [Polygon([(c[0]+r*cos(tau*i/32), c[1]+r*sin(tau*i/32)) for i in range(32)]) for r in range(3, 48, 4)]
    # The gate axis stays level with the passage, so the margin opens there.
    f = muro(SW, NW, toward=MIDDLE)
    gw, _ = paso(f)
    way = Polygon([f.at(u, 0, d)[:2] for u, d in ((gw-1.55, -DEEP-.1), (gw+1.55, -DEEP-.1), (gw+1.55, margin+.2), (gw-1.55, margin+.2))])
    full = union_all([field, way, disc])
    inner = disc
    for ring in rings+[None]:
        zone = (full if ring is None else full.intersection(ring)).difference(inner)
        cells = zone if ring is None else None
        if ring is not None:
            for i in range(16):
                fan = Polygon([c]+[(c[0]+70*cos(tau*(i+k)/16), c[1]+70*sin(tau*(i+k)/16)) for k in (0, .5, 1)])
                plano(part, TAN, zone.intersection(fan), low, c)
            inner = inner.union(ring)
        else:
            plano(part, TAN, cells, low, c)
    hall = Polygon([este.at(u, 0, d)[:2] for u, d in ((ge-7.5, 0), (ge+7.5, 0), (ge+7.5, -11.5), (ge-7.5, -11.5))])
    ring = HOLE.buffer(DEEP, join_style='mitre')
    step = ring.difference(field.union(way))
    plano(part, MARBLE, HOLE.difference(field.union(way)), high)
    plano(part, ('Ground', 'b98a5c', 'paver'), ring.difference(HOLE).difference(way), high)
    plano(part, ('Ground', 'b98a5c', 'paver'), hall.difference(ring).intersection(b.shape), high)
    s.riser(part, ('Concrete', 'b9b3a4'), field.union(way).boundary, lambda x, z: low, lambda x, z: high, 60)
    # Dark drain line along the margin.
    plano(near, ('Ground', '4e5350', 'grate'), HOLE.buffer(-.35).difference(HOLE.buffer(-.6)).difference(way), high+.012)
    # Medallion: pale disc, grey ring, dark star. No letters.
    plano(near, ('Ground', 'efece2', 'plain'), disc, low+.0)
    plano(part, ('Ground', 'e7e3d8', 'slab'), disc, low-.004)
    def circle(r):
        return Polygon([(c[0]+r*cos(tau*i/24), c[1]+r*sin(tau*i/24)) for i in range(24)])
    plano(near, ('Ground', 'cfcdc6', 'plain'), circle(1.9), low+.01)
    plano(near, ('Ground', '8a7d7b', 'plain'), circle(.95), low+.02)
    for off, lengths, col in ((0, (2.9, 1.5, 2.9, 1.5), '3b3c3e'), (pi/4, (.9, .9, .9, .9), '4b4648')):
        for i, r in enumerate(lengths):
            a = pi/2*i+off+.087+pi/2
            p = [(c[0]+r*cos(a), c[1]+r*sin(a)), (c[0]+.22*cos(a+pi/4), c[1]+.22*sin(a+pi/4)), c, (c[0]+.22*cos(a-pi/4), c[1]+.22*sin(a-pi/4))]
            plano(near, ('Ground', col, 'plain'), Polygon(p), low+.03+off*.008)
    plano(near, ('Ground', 'efece2', 'plain'), circle(.42), low+.045)
    # Ramp rail along the foot of the south side.
    g = en(muro(SW, SE, toward=MIDDLE), part, near)
    g.rail(IRON, 3.0, 9.0, nivel(high), .95, margin-.1, .16)
    g.rail(IRON, 12.5, g.width-6, nivel(high), .95, margin-.1, .16)
    for a, e in ((3.0, 9.0), (12.5, g.width-6)):
        g.box(BROWN, a, e, nivel(high)+.95, nivel(high)+1.02, margin-.12, margin-.03, near, True)
    # Open hall between patio and sea: ceiling, end walls and two rows of posts.
    ceiling = nivel(N2-.3)
    E = en(este, part, near)
    E.part.face(('Concrete', 'ded2b2'), *[E.at(u, ceiling, d) for u, d in ((ge-7.5, -DEEP), (ge+7.5, -DEEP), (ge+7.5, -11.4), (ge-7.5, -11.4))])
    for u, k in ((ge-7.5, 1), (ge+7.5, -1)):
        pts = [E.at(u, nivel(high-.1), -DEEP), E.at(u, nivel(high-.1), -11), E.at(u, ceiling, -11), E.at(u, ceiling, -DEEP)]
        part.face(WARM, *pts[::k])
    for u in (ge-3.6, ge+3.6):
        for d in (-4.8, -8):
            E.box(WHITE, u-.2, u+.2, nivel(high), ceiling, d-.2, d+.2, back=True)


# Roofs ---------------------------------------------------------------------------
def cubierta(name, left, right, ridge, hl, hr, hk, color, start='hip', stop='hip', wall=CREAM, thick=.16, other=None):
    """Roof over a strip: eave lines left and right, ridge between, same number of stations."""
    part = core
    n = len(ridge)
    L, R = ([(*p[:2], h) for p in pts] for pts, h in ((left, hl), (right, hr)))
    K = [(*p[:2], h) for p, h in zip(ridge, hk if isinstance(hk, list) else [hk]*n)]
    def plane(pts, a, e, col):
        """Sheet with ribs that run down the slope from the eave a to e."""
        t = ((e[0]-a[0]), (e[1]-a[1]))
        k = hypot(*t)
        t = (t[0]/k, t[1]/k)
        uv = []
        for p in pts:
            du, dv = p[0]-a[0], p[1]-a[1]
            s_ = du*t[0]+dv*t[1]
            o = abs(-du*t[1]+dv*t[0])
            uv.append((s_, hypot(o, p[2]-a[2])))
        nx = sum((p[0]-q[0])*(p[1]+q[1]) for p, q in zip(pts, pts[1:]+pts[:1]))
        if nx > 0:
            pts, uv = pts[::-1], uv[::-1]
        part.face(col, *pts, uv=uv)
    for i in range(n-1):
        col = other if other and i >= n//2 else color
        plane([L[i], L[i+1], K[i+1], K[i]], L[i], L[i+1], col)
        plane([R[i], R[i+1], K[i+1], K[i]], R[i], R[i+1], col)
    for kind, i in ((start, 0), (stop, n-1)):
        if kind == 'hip':
            plane([L[i], R[i], K[i]], L[i], R[i], other if other and i else color)
        elif kind == 'gable':
            part.face(wall, L[i], R[i], K[i])
    dark = ('Concrete', '5a5450' if name == 'mar' else shade(color[1], .55))
    rims = list(zip(L, L[1:]))+list(zip(R, R[1:]))+([(L[0], R[0])] if start == 'hip' else [])+([(L[-1], R[-1])] if stop == 'hip' else [])
    for p, q in rims:
        part.face(dark, (*p[:2], p[2]-thick), (*q[:2], q[2]-thick), q, p)
    under = [(*p[:2], p[2]-thick) for p in L+R[::-1]]
    part.face(('Concrete', 'd9cdb0'), *under)
    # Ridge and hip caps.
    cap = ('Concrete', shade(color[1], .84))
    lines = list(zip(K, K[1:]))
    for kind, i in ((start, 0), (stop, n-1)):
        if kind == 'hip':
            lines += [(L[i], K[i]), (R[i], K[i])]
    near = parte('Near Caballetes', 'Cubiertas')
    for p, q in lines:
        k = dist(p[:2], q[:2])
        t = (-(q[1]-p[1])/k*.16, (q[0]-p[0])/k*.16)
        for g in (1, -1):
            a = [(p[0], p[1], p[2]+.08), (q[0], q[1], q[2]+.08), (q[0]+t[0]*g, q[1]+t[1]*g, q[2]-.07), (p[0]+t[0]*g, p[1]+t[1]*g, p[2]-.07)]
            near.face(cap, *(a if g > 0 else a[::-1]))


def medio(p, q, t=.5):
    return tuple(p[i]*(1-t)+q[i]*t for i in (0, 1))


def cubiertas():
    m, e5 = b.edges[3], b.edges[5]
    # Sea wing, hipped at both ends. The south line follows the patio and the service yard.
    nl = [m.at(.6, 0, .02), m.at(30, 0, .02), m.at(m.width-29.6, 0, .02), m.at(m.width, 0, .02)]
    sr = [e5.at(e5.width-.6, 0, .5), e5.at(e5.width-30, 0, .5), (-1413.4, 1780.55), (-1446.8, 1777.75)]
    k0 = medio(nl[0], sr[0])
    kd = (medio(nl[1], sr[1])[0]-k0[0], medio(nl[1], sr[1])[1]-k0[1])
    z = hypot(*kd)
    w0, w1 = medio(nl[3], sr[3]), medio(nl[2], sr[2])
    v = dist(w0, w1)
    ridge = [(k0[0]+kd[0]/z*6, k0[1]+kd[1]/z*6), medio(nl[1], sr[1]), w1, medio(w0, w1, 6/v)]
    cubierta('mar', nl, sr, ridge, Y0+EAVE, Y0+EAVE, 17.65, ORANGE)
    # West wing behind its parapet: ridge parallel to Calle 3ra, hip at the south end.
    n1, s14 = b.edges[1], b.edges[14]
    o = muro(SW, NW, toward=MIDDLE)
    L = W.width
    street = [W.at(.6, 0, -.55), W.at(L-.6, 0, -.55)]
    yard = [o.at(o.width+7.2, 0, .35), o.at(-8.6, 0, .35)]
    cubierta('oeste', street, yard, [W.at(4.6, 0, -4.5), W.at(L-7.5, 0, -4.5)], Y0+8.62, 13.62, Y0+11.7, CRIMSON)
    b._top(('Concrete', '9b958a'), Polygon([W.at(u, 0, d)[:2] for u, d in ((.3, -.3), (L-.3, -.3), (L-.3, -6.5), (.3, -6.5))]), Y0+8.5)
    b._top(('Concrete', '9b958a'), Polygon([W.at(u, 0, d)[:2] for u, d in ((.3, -.3), (8.4, -.3), (8.4, -10.3), (.3, -10.3))]), 13.72)
    # South wing: higher, its ridge near the patio side. The west end is a dark red sheet gable behind the portal.
    q, e13 = muro(SW, SE, toward=MIDDLE), b.edges[13]
    west_first = e13.at(0, 0)[0] < e13.at(e13.width, 0)[0]
    E13 = lambda m: e13.at(m if west_first else e13.width-m, 0, .12)
    qw = q.at(0, 0)[0] < q.at(q.width, 0)[0]
    Q = lambda m: q.at(m if qw else q.width-m, 0, .35)
    far = [W.at(L-.5, 0, -5.3), s14.at(6.2, 0, -.05), E13(0), E13(e13.width+2.5)]
    x0 = W.at(60, 0, -5.3)[0]
    out = (Q(0)[0]-x0)
    inner = [Q(-out), Q(-3), Q(4.2), Q(q.width+3)]
    top = [medio(i, f, .36) for i, f in zip(inner, far)]
    top[-1] = medio(top[2], top[3], .84)
    low = 14.5
    cubierta('sur', far, inner, top, low, 15.6, [Y0+h for h in (13.0, 12.5, 11.8, 11.7)], CRIMSON, start='none', stop='hip')
    rust = ('Ground', '8a353c', 'zinc')
    g = [(*far[0][:2], Y0+8.5), (*inner[0][:2], Y0+8.5), (*inner[0][:2], 15.55), (*top[0][:2], Y0+12.92), (*far[0][:2], low-.05)]
    core.face(rust, *g)
    # Steep cross roof behind the south portal: ridge towards the patio, dark sheet walls under it.
    u_, d0, d1, h = 58.8, 1.3, 5.25, 12.05                  # ridge, front, back, ridge height
    ends = [(61.3, 9.95), (53.9, 7.95)]
    cubierta('cruz', *([W.at(u, 0, -d) for d in (d0, d1)] for u, _ in ends), [W.at(u_, 0, -d) for d in (d0, d1)],
             Y0+ends[0][1], Y0+ends[1][1], Y0+h, CRIMSON, start='none', stop='none')
    for d, turn in ((d0+.06, 1), (d1-.03, -1)):
        pts = [(61.2, 7.7), (54.0, 7.7), (54.0, 7.95), (u_, h-.05), (61.2, 9.95)]
        core.face(rust, *[W.at(u, y, -d) for u, y in pts][::turn])
    core.face(rust, *[W.at(61.2, y, -d) for d, y in ((d1, 7.7), (d0+.06, 7.7), (d0+.06, 9.9), (d1, 9.9))])
    # White scroll on the end of the ridge, seen behind the crown of the south front.
    k = dist(top[0][:2], top[1][:2])
    ux, uz = (top[1][0]-top[0][0])/k, (top[1][1]-top[0][1])/k
    scroll = [(-.06, -.12), (-.06, .3), (.02, .52), (.16, .66), (.32, .68), (.44, .58), (.47, .42), (.62, .36), (.82, .26), (1.02, .1), (1.15, -.12)]
    horn = parte('Mid Remate de la cumbrera sur', 'Remates')
    for side in (1, -1):
        pts = [(top[0][0]+ux*u-uz*.19*side, top[0][1]+uz*u+ux*.19*side, Y0+13.0+v) for u, v in scroll]
        horn.face(WHITE, *pts[::side])
    for (u, v), (w, h) in zip(scroll, scroll[1:]):
        a, c = ([(top[0][0]+ux*m-uz*.19*g, top[0][1]+uz*m+ux*.19*g, Y0+13.0+y) for g in (1, -1)] for m, y in ((u, v), (w, h)))
        horn.face(WHITE, a[0], c[0], c[1], a[1])
    for u0, u1 in ((-out, 0), (q.width, q.width+3)):
        p, r = Q(u0), Q(u1)
        core.face(WARM if u0 < 0 else CREAM, (*r[:2], 13.0), (*p[:2], 13.0), (*p[:2], 15.5), (*r[:2], 15.5))
    # East wing: clay tile in the south, sheet in the north.
    e10, es = b.edges[10], muro(NE, SE, toward=MIDDLE)
    near_ = [e10.at(-.12, 0, .6), e10.at(14, 0, .6), e10.at(15, 0, .6), e10.at(e10.width+7.6, 0, .6)]
    west = [(-1417.15, 1843.45), es.at(0 if dist(es.at(0, 0)[:2], SE) < 1 else es.width, 0, .35), None, None]
    a, c = (es.at(0, 0, .35), es.at(es.width, 0, .35))
    a, c = (a, c) if a[1] > c[1] else (c, a)
    west = [(-1417.15, 1843.45), medio(a, c, .0), medio(a, c, .02), medio(a, c, 1.0)]
    mid = [medio(p, r) for p, r in zip(near_, west)]
    mid[0] = medio(mid[0], mid[1], .42)
    cubierta('este', near_, west, mid, 13.75, 13.75, 17.6, TILE, stop='none', other=ORANGE)
    f = en(e10, parte('Mid Ala este'))
    f.box(PALE, 0, e10.width, nivel(13.5), nivel(13.62), 0, .62)


calle_tercera()
frente_sur()
esquina_norte()
ala_mar()
servicio()
ala_este()
patio()
cubiertas()



def area(points):
    """Area of a flat face in square metres."""
    n = [0, 0, 0]
    for p, q in zip(points, points[1:]+points[:1]):
        for k in range(3):
            i, j = (k+1) % 3, (k+2) % 3
            n[k] += (p[i]-q[i])*(p[j]+q[j])
    return hypot(*n)/2


def distancias():
    """Keep the distant mesh light: reveals and small faces wait for the middle
    distance, and only crowns over the cornice stay in the tallest middle parts."""
    fine = parte('Mid Vanos y cantos', 'Edificios')
    keep = [f for f in core.faces if area(f[1]) >= .13]
    fine.faces += [f for f in core.faces if area(f[1]) < .13]
    core.faces = keep
    line = Y0+9.6
    for part in list(s.parts):
        if part.name.startswith('Mid ') and 'Pináculo' not in part.name:
            high = [f for f in part.faces if max(p[2] for p in f[1]) > line]
            if high:
                part.faces = [f for f in part.faces if max(p[2] for p in f[1]) <= line]
                crown = s.part('Remates', 'Mid Remate '+part.name[4:])
                crown.faces = [f for f in high if area(f[1]) >= .1]
                extra = s.part('Remates', 'Near Remate '+part.name[4:])
                extra.faces = [f for f in high if area(f[1]) < .1]


distancias()
s.build('Palacio Bolívar with its west, south and north street fronts, sea wing, east loggias, service walls, roofs and arcaded patio',
        190000, 9000, 18)
