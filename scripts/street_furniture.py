# SPDX-License-Identifier: GPL-3.0-or-later
"""Street furniture shared by the centre's street scenes.

Forms and colours follow open Mapillary captures (CC BY-SA 4.0) of Vía Argentina
and Calle Uruguay: 388455167065128, 885964569877558, 700496268870689,
413208084546842, 867688408488134, 1375379640010036, 1076146523643376,
1074554903866301, 347588044406724, 418112127321244, 270303892746893,
407279198507298, 369114419186170, 417760574025016, 412045491350265,
850846390127928, 886480256604384, 400176759165306. Nothing is measured: every
dimension is estimated by eye against bollards, kerbs and doors.

Each function takes a kit Part, the point (x, z), the finished ground height h
and the unit vector a (east, south) along the street. Local u runs along a, v to
the right of a (south when a is east), w up. Seats, doors and the bin face +v;
lamp and signal arms reach toward +v; signal lenses and sign plates face -u
(traffic moving along a). Only Concrete and Metal are used. Nothing is random.
"""
from math import cos, pi, sin, tau

from street_kit import newell, shift

PALE, CONC, DARKCONC = ('Concrete', 'bdbab0'), ('Concrete', 'a9a69d'), ('Concrete', '6e6b64')
GREY, DARK, BLACK = ('Metal', '767a7d'), ('Metal', '34373a'), ('Metal', '1d1f21')
WHITE, REFLECT, WOOD = ('Metal', 'dcdeda'), ('Metal', 'e4e6e2'), ('Metal', '9c6b3e')
GLASS, HUB = ('Metal', '1d2a33'), ('Metal', 'b4b9bc')
CABINET = dict(red='b52f27', sage='a3ae8a', grey='9c9e9b')


def metal(color):
    return color if isinstance(color, tuple) else ('Metal', color)


class Local:
    """Draws in (u, v, w) around one point. The frame keeps the winding."""
    def __init__(self, part, x, z, h, a=(1, 0)):
        self.part, self.o, self.h, self.a = part, (x, z), h, a

    def p(self, u, v, w):
        return (*shift(self.o, self.a, u, v), self.h+w)

    def face(self, color, *pts):
        self.part.face(color, *[self.p(*q) for q in pts])

    def facing(self, color, n, *pts):
        """A flat detail wound so that it looks toward n."""
        if sum(i*j for i, j in zip(newell(list(pts)), n)) < 0:
            pts = pts[::-1]
        self.face(color, *pts)

    def box(self, color, u0, u1, v0, v1, w0, w1, foot=False, top=True):
        lo = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        if foot:
            self.face(color, *[(*q, w0) for q in reversed(lo)])
        if top:
            self.face(color, *[(*q, w1) for q in lo])
        for i in range(4):
            p, q = lo[i-1], lo[i]
            self.face(color, (*p, w0), (*q, w0), (*q, w1), (*p, w1))

    def panel(self, color, axis, at, s0, s1, w0, w1):
        """Quad on a vertical plane. axis '+u', '-u', '+v' or '-v' is its outward side."""
        sign = -1 if axis[0] == '-' else 1
        if axis[1] == 'u':
            self.facing(color, (sign, 0, 0), (at, s0, w0), (at, s1, w0), (at, s1, w1), (at, s0, w1))
        else:
            self.facing(color, (0, sign, 0), (s0, at, w0), (s1, at, w0), (s1, at, w1), (s0, at, w1))

    def flat(self, color, pts, w):
        """Upward polygon from (u, v) points."""
        self.facing(color, (0, 0, 1), *[(*q, w) for q in pts])

    def ring(self, r, w, sides, u=0, v=0, turn=.5):
        return [(u+r*cos(tau*(i+turn)/sides), v+r*sin(tau*(i+turn)/sides), w) for i in range(sides)]

    def lathe(self, colors, profile, sides, u=0, v=0, cap=True):
        """Stack of (radius, w) rings. colors is one colour or one per band."""
        rings = [self.ring(r, w, sides, u, v) if r else None for r, w in profile]
        bands = colors if isinstance(colors, list) else [colors]*(len(profile)-1)
        for color, lo, hi, (_, w) in zip(bands, rings, rings[1:], profile[1:]):
            for i in range(sides):
                if hi:
                    self.face(color, lo[i-1], lo[i], hi[i], hi[i-1])
                else:
                    self.face(color, lo[i-1], lo[i], (u, v, w))
        if cap and rings[-1]:
            self.face(bands[-1], *rings[-1])

    def prism(self, color, pts, lo, hi, along=True):
        """Extrude a counter-clockwise (s, w) profile. along: s=v, extruded on u.
        Otherwise s=u, extruded on v."""
        if not along:
            pts = pts[::-1]

        def at(s, t, w):
            return (t, s, w) if along else (s, t, w)
        self.face(color, *[at(s, hi, w) for s, w in pts])
        self.face(color, *[at(s, lo, w) for s, w in reversed(pts)])
        for (s, w), (t, y) in zip(pts, pts[1:]+pts[:1]):
            self.face(color, at(s, lo, w), at(t, lo, y), at(t, hi, y), at(s, hi, w))

    def bend(self, color, path, r, sides, plane='v', u=0, v=0):
        """Open pipe through (s, w) points in one vertical plane, s along v or u.
        Part.tube flips its frame on some headings and pinches the bend."""
        radii = r if isinstance(r, list) else [r]*len(path)
        rings = []
        for i, (s, w) in enumerate(path):
            (s0, w0), (s1, w1) = path[max(0, i-1)], path[min(len(path)-1, i+1)]
            size = ((s1-s0)**2+(w1-w0)**2)**.5
            ds, dw = (s1-s0)/size, (w1-w0)/size
            ring = []
            for j in range(sides):
                x, y = radii[i]*cos(tau*(j+.5)/sides), radii[i]*sin(tau*(j+.5)/sides)
                ring.append((u+x, s+y*dw, w-y*ds) if plane == 'v' else (s-y*dw, v+x, w+y*ds))
            rings.append(ring)
        for lo, hi in zip(rings, rings[1:]):
            for j in range(sides):
                self.face(color, lo[j], lo[j-1], hi[j-1], hi[j])


# Bollards ------------------------------------------------------------------
def steel_bollard(part, x, z, h, a=(1, 0)):
    """Vía Argentina steel post, 0.9 m, pale reflective ring. 54 triangles."""
    Local(part, x, z, h, a).lathe([GREY, GREY, REFLECT, GREY, GREY],
                                  [(.09, 0), (.056, .045), (.056, .755), (.059, .825), (.052, .875), (0, .905)],
                                  6, cap=False)


def stone_bollard(part, x, z, h, a=(1, 0), band=False):
    """Weathered concrete median bollard, 0.76 m, rounded top, optional red reflector ring. 47 or 75."""
    f = Local(part, x, z, h, a)
    red = ('Concrete', 'b33a30')
    if band:
        f.lathe([PALE, red, PALE, PALE, PALE], [(.135, 0), (.132, .5), (.132, .59), (.13, .64), (.104, .725), (.04, .76)], 7)
    else:
        f.lathe(PALE, [(.135, 0), (.13, .64), (.104, .725), (.04, .76)], 7)


def domed_bollard(part, x, z, h, a=(1, 0)):
    """Calle Uruguay concrete cylinder, 0.6 m, shallow groove and nearly flat top. 90."""
    f = Local(part, x, z, h, a)
    f.box(PALE, -.17, .17, -.17, .17, -.01, .02)
    f.lathe([CONC, DARKCONC, CONC, CONC], [(.13, .02), (.13, .48), (.122, .5), (.13, .565), (.085, .6)], 9)


# Lighting and services ------------------------------------------------------
def light_pole(part, x, z, h, a=(1, 0), height=8, arms=1):
    """White tapered pole, curved arms reaching +v (and -v) with LED heads. 60 or 102."""
    f = Local(part, x, z, h, a)
    f.box(GREY, -.18, .18, -.18, .18, 0, .045)
    f.lathe(WHITE, [(.115, .045), (.06, height-.35)], 6, cap=arms > 1)
    for s in (1, -1)[:arms]:
        f.bend(WHITE, [(0, height-.4), (s*.22, height-.05), (s*.6, height+.12), (s*1.25, height+.14)], .045, 4)
        v0, v1 = sorted((s*1.18, s*1.8))
        f.box(GREY, -.11, .11, v0, v1, height+.08, height+.19, foot=True)
        f.flat(REFLECT, [(-.07, v0+.22), (.07, v0+.22), (.07, v1-.04), (-.07, v1-.04)], height+.066)


def utility_pole(part, x, z, h, height=10, a=(1, 0)):
    """Thick tapered concrete pole with one crossarm and insulators. 38."""
    f = Local(part, x, z, h, a)
    f.lathe(CONC, [(.19, 0), (.11, height)], 8)
    f.box(DARK, -.05, .05, -.75, .75, height-.42, height-.32, foot=True)
    for v in (-.65, .65):
        f.panel(PALE, '-u', -.051, v-.04, v+.04, height-.32, height-.18)


def wires(part, points, sag=.5, r=.012, color=BLACK):
    """Thin catenary cables through 3D points (x, z, h). 6 triangles per segment."""
    for p, q in zip(points, points[1:]):
        dx, dz = q[0]-p[0], q[1]-p[1]
        size = (dx*dx+dz*dz)**.5 or 1
        sx, sz = -dz/size*r, dx/size*r
        span = max(2, min(8, round(size/3)))
        pts = [[p[k]+(q[k]-p[k])*i/span for k in range(3)] for i in range(span+1)]
        for i, c in enumerate(pts):
            c[2] -= sag*4*(i/span)*(1-i/span)
        rings = [[(c[0]+sx, c[1]+sz, c[2]-r), (c[0]-sx, c[1]-sz, c[2]-r), (c[0], c[1], c[2]+r)] for c in pts]
        for m, n in zip(rings, rings[1:]):
            for j in range(3):
                part.face(color, m[j], m[j-1], n[j-1], n[j])


def transformer(part, x, z, h, a=(1, 0)):
    """Green ribbed cabinet, 1.35 x 0.8 x 1.4 m, doors toward +v. 118."""
    f = Local(part, x, z, h, a)
    green, deep, seam = ('Metal', '4d6a4a'), ('Metal', '45603f'), ('Metal', '1f2b1f')
    f.box(CONC, -.78, .78, -.48, .48, -.01, .17)
    f.box(green, -.66, .66, -.36, .36, .17, 1.28, top=False)
    f.box(deep, -.71, .71, -.41, .41, 1.28, 1.36, foot=True)
    for end in (-1, 1):
        for v in (-.23, 0, .23):
            u0, u1 = sorted((end*.66, end*.715))
            f.box(deep, u0, u1, v-.04, v+.04, .27, 1.18)
    for u0, u1, w0, w1 in ((-.008, .008, .22, 1.24), (-.62, -.605, .22, 1.24), (.605, .62, .22, 1.24)):
        f.panel(seam, '+v', .373, u0, u1, w0, w1)
    for u in (-.33, .33):
        for w in (.98, 1.05, 1.12):
            f.panel(seam, '+v', .373, u-.18, u+.18, w, w+.028)
    for u in (-.59, .59):
        for w in (.4, .95):
            f.panel(HUB, '+v', .376, u-.022, u+.022, w, w+.1)
    f.panel(HUB, '+v', .376, .045, .085, .6, .78)


def cabinet(part, x, z, h, a=(1, 0), color='sage'):
    """Telecom cabinet on a concrete block. color: red, sage, grey or a hex. 60."""
    f = Local(part, x, z, h, a)
    body = metal(color if color not in CABINET else CABINET[color])
    f.box(PALE, -.4, .4, -.31, .31, -.01, .32)
    f.box(body, -.34, .34, -.25, .25, .32, 1.52, top=False)
    f.box(body, -.36, .36, -.27, .27, 1.52, 1.57, foot=True)
    for u0, u1 in ((-.3, -.286), (.286, .3)):
        f.panel(DARK, '+v', .263, u0, u1, .38, 1.47)
    # Handle bar with its grip at the top, and louvres.
    f.box(BLACK, -.18, -.14, .25, .29, .62, 1.38, foot=True)
    f.panel(BLACK, '+v', .267, -.14, -.06, 1.3, 1.37)
    for w in (1.14, 1.2, 1.26):
        f.panel(DARK, '+v', .263, .02, .24, w, w+.022)
    for w in (.55, .9, 1.25):
        f.panel(GREY, '-u', -.353, -.16, -.04, w, w+.11)


# Seats ----------------------------------------------------------------------
def concrete_bench(part, x, z, h, a=(1, 0), style='slab'):
    """'slab': plank on two blocks (28). 'back': cast seat with back (40).
    'wedge': monolithic block with a raked end (12)."""
    f = Local(part, x, z, h, a)
    if style == 'back':
        f.prism(PALE, [(-.31, 0), (-.18, 0), (-.15, .33), (.17, .33), (.19, 0), (.31, 0), (.3, .46),
                       (-.17, .43), (-.25, .9), (-.35, .89), (-.31, .38)], -.3, .3)
    elif style == 'wedge':
        f.prism(CONC, [(-.62, 0), (1.08, 0), (1.08, .47), (-1.1, .47)], -.28, .28, along=False)
    else:
        for u in (-.62, .62):
            f.box(CONC, u-.14, u+.14, -.19, .19, 0, .37, top=False)
        f.box(PALE, -.95, .95, -.25, .25, .37, .46, foot=True)


def slat_bench(part, x, z, h, a=(1, 0)):
    """1.7 m bench with wood-coloured slats, faces +v. 84."""
    f = Local(part, x, z, h, a)
    for v in (-.09, .13):
        f.box(WOOD, -.85, .85, v-.1, v+.1, .42, .46, foot=True)
    for v, w in ((-.265, .55), (-.305, .73)):
        f.box(WOOD, -.85, .85, v-.018, v+.018, w, w+.13)
    for u in (-.68, .68):
        f.box(DARK, u-.03, u+.03, .16, .22, 0, .42, top=False)
        # Rear leg runs on into the raked back support.
        f.prism(DARK, [(-.22, 0), (-.15, 0), (-.305, .85), (-.35, .85)], u-.025, u+.025)


def bin(part, x, z, h, a=(1, 0), color='8e9294'):
    """Litter bin hung on its own post, white liner at the rim. 64."""
    f = Local(part, x, z, h, a)
    f.box(GREY, -.022, .022, -.022, .022, 0, .82)
    body = metal(color)
    f.lathe([body, REFLECT], [(.15, .42), (.182, .9), (.197, .99)], 8, v=.205, cap=False)
    f.face(BLACK, *f.ring(.19, .95, 8, v=.205))
    f.face(body, *reversed(f.ring(.15, .42, 8, v=.205)))
    f.box(GREY, -.03, .03, .02, .05, .6, .66)


# Traffic --------------------------------------------------------------------
def _head(f, v, w):
    """Three-lens signal head with its bottom at w, looking toward -u."""
    f.box(BLACK, -.14, .14, v-.17, v+.17, w, w+.98, foot=True)
    for i, color in enumerate((('Metal', '2fd47a'), ('Metal', 'b07a18'), ('Metal', 'c43028'))):
        c = w+.18+.31*i
        f.facing(color, (-1, 0, 0), *[(-.153, v+.105*cos(tau*k/8), c+.105*sin(tau*k/8)) for k in range(8)])
        f.facing(BLACK, (0, 0, 1), (-.14, v-.12, c+.14), (-.14, v+.12, c+.14),
                 (-.25, v+.1, c+.12), (-.25, v-.1, c+.12))


def traffic_signal(part, x, z, h, a=(1, 0), reach=4):
    """Curved mast arm over the road (+v), one head on the arm and one on the pole. 156."""
    f = Local(part, x, z, h, a)
    pole = ('Metal', 'b9bfbe')
    f.bend(pole, [(0, 0), (0, 3.6), (.14, 4.8), (.55, 5.65), (1.35, 6.2), (reach, 6.4)],
           [.12, .095, .085, .075, .065, .05], 6)
    _head(f, reach+.1, 5.75)
    _head(f, .26, 2.75)
    for w in (2.95, 3.5):
        f.box(DARK, -.04, .04, .05, .11, w, w+.07, foot=True)


def sign_post(part, x, z, h, a=(1, 0), color='c9ccc8', shape='round', height=2.6):
    """Post with a blank plate facing -u. shape: round or square. 16 or 28."""
    f = Local(part, x, z, h, a)
    f.lathe(GREY, [(.032, 0), (.032, height-.02)], 6, cap=False)
    c, r = height-.33, .33
    pts = ([(r*cos(tau*k/10), r*sin(tau*k/10)) for k in range(10)] if shape == 'round'
           else [(-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3)])
    for u, n, col in ((-.05, -1, metal(color)), (-.036, 1, GREY)):
        f.facing(col, (n, 0, 0), *[(u, s, c+t) for s, t in pts])


# Terraces -------------------------------------------------------------------
def umbrella(part, x, z, h, color='e8e4da', r=1.5, open=True, a=(1, 0)):
    """Café parasol, cloth in a Concrete hex. 2.75 m high. Open 54, folded 66."""
    f = Local(part, x, z, h, a)
    cloth = ('Concrete', color)
    f.box(DARK, -.24, .24, -.24, .24, 0, .07)
    f.lathe(GREY, [(.028, .07), (.028, 2.6)], 4, cap=False)
    if open:
        rim, low = f.ring(r, 2.2, 8, turn=0), f.ring(r*.995, 2.08, 8, turn=0)
        for i in range(8):
            f.face(cloth, rim[i-1], rim[i], (0, 0, 2.68))
            f.face(cloth, low[i-1], low[i], rim[i], rim[i-1])
        for du, dv in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            # Four of the ribs, just under the cloth.
            k = r*.92
            f.facing(GREY, (0, 0, -1), (-dv*.015, du*.015, 2.63), (dv*.015, -du*.015, 2.63),
                     (du*k+dv*.012, dv*k-du*.012, 2.17), (du*k-dv*.012, dv*k+du*.012, 2.17))
        f.lathe(DARK, [(.04, 2.66), (0, 2.76)], 4, cap=False)
        return
    # Pleats: alternate radius around eight points, bound near the bottom.
    # (ridge radius, valley radius, ridge height, valley height): a ragged hem.
    levels = [(.17, .07, .95, 1.12), (.14, .08, 1.5, 1.5), (.13, .065, 2.25, 2.25), (.035, .035, 2.72, 2.72)]
    rings = [[((big if i % 2 else small)*cos(tau*i/8), (big if i % 2 else small)*sin(tau*i/8), w if i % 2 else y)
              for i in range(8)] for big, small, w, y in levels]
    for lo, hi in zip(rings, rings[1:]):
        for i in range(8):
            f.face(cloth, lo[i-1], lo[i], hi[i], hi[i-1])


def _chair(part, x, z, h, a, color):
    """Seat faces +v. 24 triangles."""
    f = Local(part, x, z, h, a)
    f.box(color, -.21, .21, -.21, .21, .42, .465)
    for u in (-.18, .18):
        for v in (-.18, .18):
            d = .022 if u*v > 0 else -.022
            f.facing(DARK, (1, 1, 0), (u-.022, v+d, 0), (u+.022, v-d, 0), (u+.022, v-d, .43), (u-.022, v+d, .43))
        f.panel(DARK, '+v', -.2, u-.02, u+.02, .46, .72)
    f.panel(color, '+v', -.205, -.22, .22, .64, .86)


def cafe_table(part, x, z, h, a=(1, 0), seats=4, color='8f9396'):
    """Round pedestal table with up to four chairs turned to it. 40 + 24 a chair."""
    f = Local(part, x, z, h, a)
    f.box(DARK, -.23, .23, -.23, .23, 0, .035)
    f.lathe(GREY, [(.035, .035), (.035, .71)], 4, cap=False)
    f.lathe(metal(color), [(.38, .71), (.38, .75)], 8)
    for i in range(min(seats, 4)):
        d = ((1, 0), (-1, 0), (0, 1), (0, -1))[i]
        du, dv = (d[0]*a[0]-d[1]*a[1], d[0]*a[1]+d[1]*a[0])
        # The chair's +v must point back at the table, so its u axis is (dv', -du').
        _chair(part, x+du*.62, z+dv*.62, h, (-dv, du), metal(color))


def picnic_table(part, x, z, h, a=(1, 0), color=WOOD):
    """1.8 m table with two attached benches on A frames. 96."""
    f = Local(part, x, z, h, a)
    wood = metal(color)
    for v in (-.19, .19):
        f.box(wood, -.9, .9, v-.18, v+.18, .72, .77, foot=True)
    for v in (-.65, .65):
        f.box(wood, -.9, .9, v-.13, v+.13, .42, .47, foot=True)
    for u in (-.65, .65):
        for s in (-1, 1):
            pts = [(s*.48, 0), (s*.57, 0), (s*.27, .72), (s*.18, .72)]
            for at, n in ((u-.03, -1), (u+.03, 1)):
                f.facing(DARK, (n, 0, 0), *[(at, v, w) for v, w in pts])
            f.facing(DARK, (0, s, .4), (u-.03, s*.57, 0), (u+.03, s*.57, 0), (u+.03, s*.27, .72), (u-.03, s*.27, .72))
        f.box(DARK, u-.035, u+.035, -.78, .78, .35, .42, foot=True)


# Small things ---------------------------------------------------------------
def hoop_rack(part, x, z, h, a=(1, 0), color=GREY):
    """Inverted U bike hoop, 0.75 m along a. 40."""
    f = Local(part, x, z, h, a)
    f.bend(metal(color), [(-.37, 0), (-.37, .66), (-.25, .8), (.25, .8), (.37, .66), (.37, 0)], .028, 4, plane='u')


def manhole(part, x, z, h, a=(1, 0), r=.34):
    """Cast cover: rim, lid and two lifting slots. 20."""
    f = Local(part, x, z, h, a)
    for radius, w, color in ((r, .012, ('Metal', '4b4a46')), (r*.82, .025, ('Metal', '605e58'))):
        f.face(color, *f.ring(radius, w, 10))
    for s in (-1, 1):
        f.flat(BLACK, [(-.07, s*.15), (.07, s*.15), (.07, s*.15+.03), (-.07, s*.15+.03)], .038)


def drain(part, x, z, h, a=(1, 0), length=.9, width=.45):
    """Slotted street grate, length along a. 14."""
    f = Local(part, x, z, h, a)
    u, v = length/2, width/2
    f.flat(('Metal', '54534e'), [(-u, -v), (u, -v), (u, v), (-u, v)], .012)
    for i in range(6):
        c = -u+length*(i+.5)/6
        f.flat(BLACK, [(c-length/22, -v+.05), (c+length/22, -v+.05), (c+length/22, v-.05), (c-length/22, v-.05)], .025)


def cone(part, x, z, h, a=(1, 0)):
    """Orange traffic cone, 0.72 m, white collar. 26."""
    f = Local(part, x, z, h, a)
    f.flat(('Concrete', '2b2b2b'), [(-.19, -.19), (.19, -.19), (.19, .19), (-.19, .19)], .035)
    orange = ('Concrete', 'ee5a1c')
    f.lathe([orange, ('Concrete', 'ecebe4'), orange],
            [(.135, .035), (.085, .33), (.058, .49), (.025, .72)], 4, cap=False)


def planter(part, x, z, h, r=.42, height=.55, color='a9a69d', a=(1, 0)):
    """Tapered eight-sided planter with rim and soil; plant it yourself. 38."""
    f = Local(part, x, z, h, a)
    wall = ('Concrete', color)
    f.lathe(wall, [(r*.82, 0), (r, height), (r*.84, height)], 8, cap=False)
    f.face(('Concrete', '4a3b2c'), *f.ring(r*.86, height-.04, 8))
