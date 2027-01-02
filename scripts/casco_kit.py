# SPDX-License-Identifier: GPL-3.0-or-later
"""Colonial, republican and Caribbean timber details for Casco Antiguo scenes.

Adds arches, French doors, mouldings, galleries and pitched tile or zinc roofs
to the Front and Building of street_fronts.py. Every size is an estimate.
Local axes stay the same: u metres from the left as seen from the street,
y metres over the finished floor, d metres outward from the wall.

Roofs and bare masonry use the Ground family because its finishes draw clay
tile, corrugated sheet and rubble. Fronts scenes therefore use Concrete,
Glass, Ground and Metal. Timber is a brown or painted Concrete colour.
"""
from math import ceil, cos, dist, hypot, pi, sin

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry.polygon import orient

from street_fronts import GLASS, Building as Plain, Front as Wall, shade
from street_kit import polygons

IRON = ('Metal', '23282a')
WHITE = ('Concrete', 'e9e5d9')
TEJA, ZINC, RUST = ('Ground', 'a3583c', 'teja'), ('Ground', '9aa09e', 'zinc'), ('Ground', '8a4a38', 'zinc')
STONE, BRICK = ('Ground', '9a8468', 'stone'), ('Ground', '8f4f3f', 'brick')
WOOD, DARK = ('Concrete', '5c3d28'), ('Glass', '1f282b')


def arc(u0, u1, y, rise, n=12):
    """Points of an arch from left to right. Semicircular when rise is half the width."""
    c, r = (u0+u1)/2, (u1-u0)/2
    return [(c-r*cos(pi*i/n), y+rise*sin(pi*i/n)) for i in range(n+1)]


class Front(Wall):
    # Openings ---------------------------------------------------------------

    def arcade(self, color, u0, u1, y0, y1, holes, d=0, reveal=.3, jamb=None, part=None, n=12):
        """Wall panel with any mix of openings. holes are (u0, u1, y0, spring, rise). rise 0 is square."""
        part = part or self.part
        boxes = [(a, b, lo, sp+r) for a, b, lo, sp, r in holes]
        rows = sorted({y0, y1, *[y for h in boxes for y in h[2:4] if y0 < y < y1]})
        for lo, hi in zip(rows, rows[1:]):
            cuts, u = sorted((h[0], h[1]) for h in boxes if h[2] <= lo+1e-6 and h[3] >= hi-1e-6), u0
            for a, b in cuts+[(u1, u1)]:
                if a-u > .004:
                    self.quad(color, u, a, lo, hi, d, part)
                u = max(u, b)
        side = jamb or color
        for a, b, lo, sp, r in holes:
            if not r:
                self.recess(side, a, b, lo, sp, d-reveal, d, part)
                continue
            curve, top = arc(a, b, sp, r, n), sp+r
            for p, q in zip(curve, curve[1:]):
                if top-min(p[1], q[1]) > 1e-3:
                    pts = [(q[0], q[1]), (p[0], p[1]), (p[0], top), (q[0], top)]
                    pts = [s for i, s in enumerate(pts) if dist(s, pts[i-1]) > 1e-4]
                    if len(pts) > 2:
                        part.face(color, *[self.at(*s, d) for s in pts])
                part.face(side, self.at(*p, d), self.at(*q, d), self.at(*q, d-reveal), self.at(*p, d-reveal))
            for (u, y), (v, w) in (((a, lo), (a, sp)), ((b, sp), (b, lo)), ((b, lo), (a, lo))):
                part.face(side, self.at(u, y, d), self.at(v, w, d), self.at(v, w, d-reveal), self.at(u, y, d-reveal))

    def fill(self, color, u0, u1, y0, spring, rise, d, part=None, n=12):
        """Flat infill for an opening: a leaf, glass or dark interior."""
        pts = [(u1, y0), (u0, y0)]+(arc(u0, u1, spring, rise, n) if rise else [(u0, spring), (u1, spring)])
        pts = [p for i, p in enumerate(pts) if dist(p, pts[i-1]) > 1e-4]
        (part or self.part).face(color, *[self.at(*p, d) for p in pts])

    def fanlight(self, u0, u1, spring, rise, d, bars=IRON, rays=5):
        """Radial bars over a door in an arched head."""
        c, r = (u0+u1)/2, (u1-u0)/2
        for i in range(1, rays+1):
            t = pi*i/(rays+1)
            p, q = (c-r*.16*cos(t), spring+rise*.16*sin(t)), (c-r*.97*cos(t), spring+rise*.97*sin(t))
            nx, ny = -(q[1]-p[1]), q[0]-p[0]
            k = .018/hypot(nx, ny)
            self.near.face(bars, *[self.at(u, y, d) for u, y in
                                   ((p[0]-nx*k, p[1]-ny*k), (p[0]+nx*k, p[1]+ny*k), (q[0]+nx*k, q[1]+ny*k), (q[0]-nx*k, q[1]-ny*k))])
        self.box(bars, u0, u1, spring-.03, spring+.03, d, d+.03, self.near)

    def door(self, u0, u1, y0, y1, d=0, reveal=.3, color=WOOD, leaves=2, style='panel', transom=0, light=DARK, rise=0):
        """Timber doors at the back of an opening.

        style: panel (raised panels), glazed (glass over a panel), louvre (slats),
        plank (boards). transom is the height of a glazed light over the leaves.
        With rise, y1 is the arch spring and the head gets a fanlight.
        """
        e, top = d-reveal, y1-transom
        self.fill(light if style == 'glazed' or transom or rise else color, u0, u1, y0, y1, rise, e)
        if rise:
            self.fanlight(u0, u1, y1, rise, e+.03, color)
        deep, pale = (color[0], shade(color[1], .68)), (color[0], shade(color[1], 1.14))
        self.box(color, u0, u0+.07, y0, y1, e, e+.07, self.near)
        self.box(color, u1-.07, u1, y0, y1, e, e+.07, self.near)
        self.box(color, u0, u1, y1-.07, y1, e, e+.07, self.near)
        if transom:
            self.box(color, u0, u1, top-.04, top+.04, e, e+.08, self.near)
            for i in range(1, leaves*2):
                u = u0+(u1-u0)*i/(leaves*2)
                self.box(color, u-.015, u+.015, top, y1, e, e+.05, self.near)
        w = (u1-u0-.14)/leaves
        for i in range(leaves):
            a, b = u0+.07+i*w+.012, u0+.07+(i+1)*w-.012
            self.quad(color if style != 'glazed' else light, a, b, y0+.02, top-.07, e+.02)
            if style == 'plank':
                m = max(2, round((b-a)/.16))
                for j in range(1, m):
                    u = a+(b-a)*j/m
                    self.quad(deep, u-.008, u+.008, y0+.05, top-.1, e+.026, self.near)
                for y in (y0+.35, (y0+top)/2, top-.4):
                    self.box(deep, a, b, y-.05, y+.05, e+.02, e+.05, self.near)
                continue
            for s, t in ((a, a+.085), (b-.085, b)):
                self.box(color, s, t, y0+.02, top-.07, e+.02, e+.055, self.near)
            h = top-.07-y0-.02
            cuts = (0, .30, .36, 1) if style == 'glazed' else (0, .34, .42, 1)
            for y, z in ((y0+.02, y0+.14), (y0+.02+h*cuts[1], y0+.02+h*cuts[2]), (top-.19, top-.07)):
                self.box(color, a+.085, b-.085, y, z, e+.02, e+.055, self.near)
            low, mid, high = y0+.14, y0+.02+h*cuts[1], y0+.02+h*cuts[2]
            self.panel_(pale, deep, a+.085, b-.085, low, mid, e+.02)
            if style == 'panel':
                self.panel_(pale, deep, a+.085, b-.085, high, top-.19, e+.02)
            elif style == 'louvre':
                self.slats(color, a+.085, b-.085, high, top-.19, e+.022)
            else:
                self.quad(color, a+.085, b-.085, low, mid, e+.024)
                m = max(1, round((top-.19-high)/.42))
                for j in range(1, m):
                    y = high+(top-.19-high)*j/m
                    self.box(color, a+.085, b-.085, y-.014, y+.014, e+.02, e+.045, self.near)
        self.box(('Metal', 'a58a4c'), (u0+u1)/2+.03, (u0+u1)/2+.07, y0+1, y0+1.14, e+.055, e+.1, self.near)

    def panel_(self, pale, deep, a, b, y0, y1, d):
        if b-a < .12 or y1-y0 < .12:
            return
        self.quad(deep, a, b, y0, y1, d+.006, self.near)
        self.box(pale, a+.045, b-.045, y0+.045, y1-.045, d+.006, d+.028, self.near)

    def slats(self, color, a, b, y0, y1, d, pitch=.075):
        """Fixed timber louvres between stiles."""
        self.quad((color[0], shade(color[1], .42)), a, b, y0, y1, d, self.near)
        n = max(2, ceil((y1-y0)/pitch))
        for i in range(n):
            y = y0+(y1-y0)*i/n
            self.near.face(color, self.at(b, y, d+.034), self.at(a, y, d+.034),
                           self.at(a, y+(y1-y0)/n*.9, d+.008), self.at(b, y+(y1-y0)/n*.9, d+.008))

    def shutters(self, u0, u1, y0, y1, d=0, color=WOOD, spread=1, style='louvre'):
        """Pair of leaves folded open flat against the wall on both sides."""
        w = (u1-u0)/2*spread
        for a, b in ((u0-w-.03, u0-.03), (u1+.03, u1+w+.03)):
            self.box(color, a, b, y0, y1, d, d+.045, self.near, True)
            if style == 'louvre':
                for lo, hi in ((y0+.08, (y0+y1)/2-.04), ((y0+y1)/2+.04, y1-.08)):
                    self.slats(color, a+.07, b-.07, lo, hi, d+.046)
            else:
                self.panel_((color[0], shade(color[1], 1.14)), (color[0], shade(color[1], .68)), a+.06, b-.06, y0+.08, y1-.08, d+.046)

    def grille(self, u0, u1, y0, y1, d=0, out=.1, color=IRON, step=.12):
        """Iron window guard standing off the wall."""
        for y in (y0, (y0+y1)/2, y1-.03):
            self.box(color, u0, u1, y, y+.03, d+out-.02, d+out+.01, self.near, True)
        n = max(2, round((u1-u0)/step))
        for i in range(n+1):
            u = u0+(u1-u0-.018)*i/n
            self.box(color, u, u+.018, y0, y1, d+out-.01, d+out+.008, self.near)

    # Masonry trim -----------------------------------------------------------
    def casing(self, color, u0, u1, y0, y1, d=0, w=.16, thick=.05, rise=0, key=False, sill=True, hood=None, n=12):
        """Raised surround. hood: None, 'flat' or 'pediment'."""
        self.box(color, u0-w, u0, y0, y1, d, d+thick)
        self.box(color, u1, u1+w, y0, y1, d, d+thick)
        if rise:
            inner, outer = arc(u0, u1, y1, rise, n), arc(u0-w, u1+w, y1, rise+w, n)
            for p, q, r, s in zip(inner, inner[1:], outer[1:], outer):
                self.part.face(color, *[self.at(*v, d+thick) for v in (q, p, s, r)])
                self.part.face(color, self.at(*s, d), self.at(*r, d), self.at(*r, d+thick), self.at(*s, d+thick))
                self.part.face(color, self.at(*q, d), self.at(*p, d), self.at(*p, d+thick), self.at(*q, d+thick))
        else:
            self.box(color, u0-w, u1+w, y1, y1+w, d, d+thick)
        top, c = y1+rise+w, (u0+u1)/2
        if key:
            self.box(color, c-.11, c+.11, top-w-.04, top+.07, d, d+thick+.05, self.near)
        if sill and y0 > .3:
            self.box(color, u0-w-.04, u1+w+.04, y0-.1, y0, d, d+thick+.07)
        if hood:
            self.box(color, u0-w-.08, u1+w+.08, top+.05, top+.16, d, d+.2)
            if hood == 'pediment':
                a, b, h = u0-w-.08, u1+w+.08, .22*(u1-u0+2*w)
                front = [self.at(u, y, d+.16) for u, y in ((b, top+.16), (a, top+.16), (c, top+.16+h))]
                back = [self.at(u, y, d) for u, y in ((b, top+.16), (a, top+.16), (c, top+.16+h))]
                self.part.face(color, *front)
                self.part.face(color, front[1], back[1], back[2], front[2])
                self.part.face(color, front[2], back[2], back[0], front[0])

    def cornice(self, color, y, u0=0, u1=None, d=0, steps=((.10, .07), (.10, .15), (.08, .24)), dentils=0):
        """Stepped moulding that starts at y and grows upward. steps are (height, projection)."""
        u1 = self.width if u1 is None else u1
        for h, out in steps:
            self.box(color, u0-out*.0, u1, y, y+h, d-.02, d+out)
            y += h
        if dentils:
            base, out = y-sum(h for h, _ in steps)-.11, steps[0][1]+.05
            n = max(1, int((u1-u0)/dentils))
            for i in range(n):
                u = u0+(i+.25)*(u1-u0)/n
                self.box(color, u, u+(u1-u0)/n*.5, base, base+.11, d, d+out, self.near)
        return y

    def band(self, color, y, h=.16, out=.06, u0=0, u1=None, d=0):
        self.box(color, u0, self.width if u1 is None else u1, y, y+h, d-.02, d+out)

    def pilaster(self, color, u, w, y0, y1, d=0, out=.08, cap=True):
        """Flat column centred on u, with plinth and capital."""
        self.box(color, u-w/2, u+w/2, y0, y1, d-.02, d+out)
        if cap:
            self.box(color, u-w/2-.05, u+w/2+.05, y0, y0+.35, d-.02, d+out+.05)
            self.box(color, u-w/2-.04, u+w/2+.04, y1-.3, y1-.2, d-.02, d+out+.04, self.near)
            self.box(color, u-w/2-.08, u+w/2+.08, y1-.13, y1, d-.02, d+out+.08)

    def quoins(self, color, y0, y1, side='both', h=.34, long=.5, short=.32, out=.035, d=0):
        n = max(1, round((y1-y0)/h))
        for i in range(n):
            w, a, b = (long, short)[i % 2], y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n-.025
            if side in ('left', 'both'):
                self.box(color, 0, w, a, b, d-.01, d+out, self.near)
            if side in ('right', 'both'):
                self.box(color, self.width-w, self.width, a, b, d-.01, d+out, self.near)

    def courses(self, color, u0, u1, y0, y1, h=.42, d=0, out=.03):
        """Rusticated ground floor: horizontal blocks with sunk joints."""
        n = max(1, round((y1-y0)/h))
        for i in range(n):
            self.box(color, u0, u1, y0+(y1-y0)*i/n+.02, y0+(y1-y0)*(i+1)/n-.02, d-.01, d+out, self.near)

    def balustrade(self, color, u0, u1, y, height=.95, d=0, thick=.22, step=.24, piers=3.2):
        """Turned masonry balusters between piers, for roof lines and balconies."""
        self.box(color, u0, u1, y, y+.12, d-thick, d, back=True)
        self.box(color, u0, u1, y+height-.13, y+height, d-thick-.03, d+.03, back=True)
        bays = max(1, round((u1-u0)/piers))
        for i in range(bays+1):
            u = min(u1-.28, u0+(u1-u0-.28)*i/bays)
            self.box(color, u, u+.28, y+.12, y+height-.13, d-thick, d, back=True)
        for i in range(bays):
            a, b = u0+(u1-u0-.28)*i/bays+.28, u0+(u1-u0-.28)*(i+1)/bays
            n = max(1, round((b-a)/step))
            for j in range(n):
                u = a+(j+.5)*(b-a)/n
                for w, lo, hi in ((.05, 0, .2), (.085, .2, .5), (.045, .5, 1)):
                    k = height-.25
                    self.box(color, u-w, u+w, y+.12+k*lo, y+.12+k*hi, d-thick/2-w, d-thick/2+w, self.near, True)

    # Balconies --------------------------------------------------------------
    def gallery(self, u0, u1, y, depth=1.0, rail=IRON, floor=WOOD, height=1.0, step=.13, posts=0, roof=None,
                post_h=2.9, pattern='bars', brackets=1.6, thick=.12, drop=.5, fringe=None, d=0, post_w=.09, solid=None):
        """Continuous timber or slab balcony, as wide as the front or one bay.

        posts is the spacing of slim columns to the roof or next floor (0 for none).
        roof is a Ground finish such as TEJA or ZINC for a lean-to over the balcony.
        pattern: bars, cross (diagonals), scroll (bars with a ring band) or slat (flat boards).
        """
        self.box(floor, u0, u1, y-thick, y, d, d+depth)
        edge = (floor[0], shade(floor[1], .8))
        self.box(edge, u0, u1, y-thick-.1, y-thick, d+depth-.08, d+depth, self.near, True)
        if brackets:
            n = max(1, round((u1-u0)/brackets))
            for i in range(n+1):
                u = min(u1-.09, max(u0, u0+(u1-u0)*i/n-.045))
                self.box(edge, u, u+.09, y-thick-.14, y-thick, d, d+depth*.94, self.near)
                lo = [self.at(u, y-thick-.14, d), self.at(u+.09, y-thick-.14, d), self.at(u+.09, y-thick-.6, d), self.at(u, y-thick-.6, d)]
                tip = [self.at(u, y-thick-.14, d+depth*.55), self.at(u+.09, y-thick-.14, d+depth*.55)]
                self.near.face(edge, lo[3], lo[2], tip[1], tip[0])
                self.near.face(edge, lo[0], lo[3], tip[0])
                self.near.face(edge, lo[2], lo[1], tip[1])
        e = d+depth-.07
        self.rail(rail, u0, u1, y, height, e, step, pattern)
        for u in (u0, u1-.05):
            self.box(rail, u, u+.05, y+height-.05, y+height, d, e, self.near, True)
            m = max(1, round(depth/step))
            for i in range(m):
                s = d+(i+.5)*(e-d)/m
                self.box(rail, u+.015, u+.035, y+.08, y+height-.05, s, s+.02, self.near, True)
            self.box(rail, u, u+.05, y+.06, y+.1, d, e, self.near, True)
        if solid:
            self.box(solid, u0, u1, y, y+height-.06, e-.02, e+.02, back=True)
        if posts:
            n = max(1, round((u1-u0)/posts))
            for i in range(n+1):
                u = min(u1-post_w, max(u0, u0+(u1-u0)*i/n-post_w/2))
                self.box(rail if solid is None else floor, u, u+post_w, y, y+post_h, e-post_w/2, e+post_w/2, self.part if i in (0, n) else self.near, True)
            self.box(edge, u0, u1, y+post_h-.14, y+post_h, e-.06, e+.06, back=True)
        if roof:
            self.leanto(roof, u0-.15, u1+.15, y+post_h+drop, y+post_h, d, d+depth+.3)
            if fringe:
                n = max(2, round((u1-u0)/.22))
                for i in range(n):
                    a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
                    self.near.face(fringe, *[self.at(u, v, d+depth+.28) for u, v in ((b, y+post_h-.04), ((a+b)/2, y+post_h-.26), (a, y+post_h-.04))])

    def rail(self, color, u0, u1, y, height, d, step=.13, pattern='bars'):
        self.box(color, u0, u1, y+height-.05, y+height, d, d+.05, self.near, True)
        self.box(color, u0, u1, y+.07, y+.1, d+.01, d+.04, self.near, True)
        # One thin plane keeps the railing visible in the middle distance.
        top = y+height-.05
        if pattern == 'cross':
            n = max(1, round((u1-u0)/(height*1.1)))
            for i in range(n):
                a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
                for p, q in (((a, y+.1), (b, top)), ((a, top), (b, y+.1))):
                    self.near.face(color, *[self.at(u, v, d+.025) for u, v in
                                            ((p[0], p[1]-.018), (p[0], p[1]+.018), (q[0], q[1]+.018), (q[0], q[1]-.018))][::-1 if p[1] < q[1] else 1])
                self.box(color, a, a+.04, y, top, d, d+.04, self.near, True)
            return
        if pattern == 'slat':
            n = max(1, round((u1-u0)/.15))
            for i in range(n):
                a = u0+(u1-u0)*(i+.12)/n
                self.box(color, a, a+(u1-u0)/n*.72, y+.1, top, d+.015, d+.035, self.near, True)
            return
        n = max(1, round((u1-u0)/step))
        for i in range(n+1):
            u = u0+(u1-u0-.02)*i/n
            self.box(color, u, u+.02, y+.1, top, d+.015, d+.035, self.near, True)
        if pattern == 'scroll':
            for v in (y+.24, top-.16):
                self.box(color, u0, u1, v, v+.02, d+.015, d+.035, self.near, True)
            for i in range(0, n, 2):
                c, r, v = u0+(u1-u0)*(i+1)/n, (u1-u0)/n*.8, y+.24+(height-.45)/2
                ring = [(c+r*cos(pi*k/4), v+r*1.5*sin(pi*k/4)) for k in range(8)]
                for p, q in zip(ring, ring[1:]+ring[:1]):
                    m = [(c+(s[0]-c)*.72, v+(s[1]-v)*.8) for s in (p, q)]
                    self.near.face(color, *[self.at(*s, d+.036) for s in (q, p, m[0], m[1])])

    def leanto(self, color, u0, u1, y_wall, y_edge, d0, d1, thick=.07, part=None):
        """Sloping roof sheet with a thin edge. Joints run down the slope."""
        part, run = part or self.part, hypot(d1-d0, y_wall-y_edge)
        part.face(color, self.at(u1, y_edge, d1), self.at(u0, y_edge, d1), self.at(u0, y_wall, d0), self.at(u1, y_wall, d0),
                  uv=[(u1, 0), (u0, 0), (u0, run), (u1, run)])
        under = (('Concrete'), shade(color[1], .55))
        part.face(under, self.at(u0, y_edge-thick, d1), self.at(u1, y_edge-thick, d1), self.at(u1, y_wall-thick, d0), self.at(u0, y_wall-thick, d0))
        part.face(under, self.at(u1, y_edge-thick, d1), self.at(u0, y_edge-thick, d1), self.at(u0, y_edge, d1), self.at(u1, y_edge, d1))
        for u, w in ((u0, 1), (u1, -1)):
            pts = [self.at(u, y_edge-thick, d1), self.at(u, y_wall-thick, d0), self.at(u, y_wall, d0), self.at(u, y_edge, d1)]
            part.face(under, *pts[::-w])

    def steps(self, color, u0, u1, n=2, rise=.16, going=.3, d=0):
        """Door steps down to a lower sidewalk."""
        for i in range(n):
            self.box(color, u0, u1, -(i+1)*rise, -i*rise, d, d+(i+1)*going)

    def lantern(self, u, y, d=0, color=IRON):
        """Wall lantern on a scrolled bracket."""
        self.box(color, u-.015, u+.015, y+.34, y+.37, d, d+.42, self.near, True)
        self.box(color, u-.04, u+.04, y+.1, y+.42, d, d+.02, self.near)
        self.box(('Glass', 'e8d9a8'), u-.085, u+.085, y-.02, y+.2, d+.3, d+.47, self.near, True)
        for s in (-.1, .08):
            for e in (.285, .465):
                self.box(color, u+s, u+s+.02, y-.04, y+.22, d+e, d+e+.02, self.near, True)
        self.box(color, u-.12, u+.12, y+.22, y+.26, d+.26, d+.51, self.near, True)
        self.box(color, u-.06, u+.06, y+.26, y+.33, d+.32, d+.45, self.near, True)

    def plants(self, u0, u1, y, d, rng, colors=('4d7a33', '6b9440', '3c6230'), drop=.5, density=5):
        """Potted or hanging greenery on a rail. Ground family, flat leaves."""
        for _ in range(round((u1-u0)*density)):
            u, v, r = rng.uniform(u0, u1), y+rng.uniform(-drop, .25), rng.uniform(.07, .17)
            t, e = rng.uniform(0, pi), d+rng.uniform(.03, .14)
            pts = [(u+r*cos(t+k*pi/2)*(1 if k % 2 else .5), v+r*sin(t+k*pi/2)*(1 if k % 2 else .5)) for k in range(4)]
            self.near.face(('Ground', rng.choice(colors), 'plain'), *[self.at(*p, e+(.05 if k == 1 else 0)) for k, p in enumerate(pts)])


    # Wear --------------------------------------------------------------------

    def damp(self, wall, u0, u1, rng, height=.45, d=0, foot=None, tint=.86):
        """Rising damp: one low band with a soft uneven top that follows the sidewalk.

        foot(u) gives the lower edge, for example the sidewalk level on a slope.
        """
        foot = foot or (lambda u: 0)
        n = max(2, round((u1-u0)/.35))
        tops, v = [], height*rng.uniform(.7, 1)
        for _ in range(n+1):
            v = min(height*1.25, max(height*.45, v+rng.uniform(-.16, .16)*height))
            tops.append(v)
        for k, part in enumerate((1, .62)):
            color = (wall[0], shade(wall[1], tint**(k+1)), *wall[2:])
            for i in range(n):
                a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
                self.shape(color, [(b, foot(b)-.05), (a, foot(a)-.05), (a, foot(a)+tops[i]*part), (b, foot(b)+tops[i+1]*part)],
                           d+.006+.004*k, self.near)

    def streaks(self, wall, u0, u1, y, rng, n=5, drop=1.1, d=0, tint=.88):
        """Thin rain marks below a sill, slab or cornice at height y."""
        color = (wall[0], shade(wall[1], tint), *wall[2:])
        for _ in range(n):
            u, w, h = rng.uniform(u0, u1), rng.uniform(.025, .07), drop*rng.uniform(.35, 1)
            self.shape(color, [(u+w*.3, y-h), (u-w*.3, y-h), (u-w, y-h*.5), (u-w, y), (u+w, y), (u+w, y-h*.5)], d+.007, self.near)

    def masonry(self, u0, u1, y0, y1, rng, color=('Concrete', '9c5f48'), mortar=('Concrete', 'a99c86'), d=0, brick=(.27, .075)):
        """Lost plaster: a patch of coursed brick with a broken, stepped edge."""
        rows, w = max(2, round((y1-y0)/brick[1])), brick[0]
        for r in range(rows):
            t = (r+.5)/rows*2-1
            reach = (1-abs(t)**3*.55)*(u1-u0)/2
            a, b = (u0+u1)/2-reach+rng.uniform(0, w*.7), (u0+u1)/2+reach-rng.uniform(0, w*.7)
            y, top = y0+r*brick[1], y0+(r+1)*brick[1]
            self.quad(mortar, a-.02, b+.02, y, top, d+.005, self.near)
            u = a-(w/2 if r % 2 else 0)
            while u < b:
                lo, hi = max(a, u+.006), min(b, u+w-.006)
                if hi-lo > .03:
                    self.quad((color[0], shade(color[1], rng.uniform(.84, 1.12))), lo, hi, y+.006, top-.006, d+.011, self.near)
                u += w

    def hanging(self, u0, u1, y, d, rng, colors=('4d7a33', '6b9440', '3c6230'), drop=.7, density=4):
        """Trailing plants with stems and overlapping leaves, rooted at height y."""
        for _ in range(max(1, round((u1-u0)*density))):
            u, v, e, h = rng.uniform(u0, u1), y, d+rng.uniform(.04, .1), drop*rng.uniform(.4, 1)
            n, lean = max(3, round(h/.09)), rng.uniform(-.25, .25)
            self.near.face(('Ground', colors[2], 'plain'), self.at(u-.012, v, e), self.at(u+.012, v, e), self.at(u+lean*h+.008, v-h, e), self.at(u+lean*h-.008, v-h, e))
            for k in range(n):
                s, r = k/n, rng.uniform(.06, .1)
                c, w = u+lean*h*s, v-h*s
                side = (-1)**k*r*.6
                self.near.face(('Ground', rng.choice(colors), 'plain'), self.at(c+side+r*.55, w-r*.4, e+.03), self.at(c+side, w-r, e+.05),
                               self.at(c+side-r*.55, w-r*.4, e+.03), self.at(c+side, w+r*.5, e+.01))


class Building(Plain):
    """Plain building with Casco fronts and pitched roofs."""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        for f in self.edges:
            f.__class__ = Front

    def flat(self, color, y=None, parapet=.6, coping=None, units=0):
        """Flat roof with a parapet. Call finish-style closing yourself with close()."""
        keep, self.height = self.height, self.height if y is None else y
        roof, self.roof = self.roof, color
        self.finish(parapet, coping, units=units)
        self.height, self.roof = keep, roof

    def close(self, windows=True):
        """Draw all walls that no front has composed yet."""
        for i in range(len(self.edges)):
            if i not in self.done:
                self.plain(i, windows)

    def pitched(self, color, eaves, slope=.42, y=None, over=.45, cap=None, gable=None, shape=None, soffit=None, fascia=None):
        """Tile or sheet roof. eaves are edge indices that carry a slope.

        All long edges gives a hip, two opposite edges a gable, one edge a shed.
        Walls rise to meet the roof on the other edges. Height is the lowest of
        the planes that start at the eaves, so the outline must be convex. Split an
        L or U into convex wings and pass each as shape.
        """
        base = self.floor+(self.height if y is None else y)
        body = shape or self.shape
        ring = list(self.shape.exterior.coords)
        planes = []
        for i in eaves:
            (px, pz), (qx, qz) = ring[i], ring[i+1]
            L = dist(ring[i], ring[i+1])
            planes.append(((px, pz), ((qx-px)/L, (qz-pz)/L), (self.edges[i].n)))
        drop = over*slope

        def away(k, x, z):
            (px, pz), _, n = planes[k]
            return -((x-px)*n[0]+(z-pz)*n[1])

        # Grow only past the eaves. Other sides keep a narrow verge.
        outer = body.buffer(.12, join_style='mitre')
        for i in eaves:
            f = self.edges[i]
            a, b = f.at(-over if over else 0, 0), f.at(f.width+(over if over else 0), 0)
            c, e = f.at(f.width+over, 0, over), f.at(-over, 0, over)
            a, b = f.at(-over, 0, -.05), f.at(f.width+over, 0, -.05)
            outer = union_all([outer, Polygon([p[:2] for p in (a, b, c, e)]).buffer(0)])
        # Overhangs must not run into a neighbour.
        others = [s for r, s in self.scene.footprints.items() if r != self.ref and s.distance(body) < 3]
        if others:
            outer = outer.difference(union_all(others).buffer(-.02)).union(body).buffer(0)
        outer = max(polygons(outer), key=lambda g: g.area)
        outer = Polygon(outer.exterior)
        big = 400
        regions = []
        for k in range(len(planes)):
            zone = outer
            for m in range(len(planes)):
                if m == k or zone.is_empty:
                    continue
                # away_k <= away_m is a half plane: g·p <= h
                (pk, _, nk), (pm, _, nm) = planes[k], planes[m]
                g = (-nk[0]+nm[0], -nk[1]+nm[1])
                h = -(pk[0]*nk[0]+pk[1]*nk[1])+(pm[0]*nm[0]+pm[1]*nm[1])
                size = hypot(*g)
                if size < 1e-9:
                    if m < k and h >= -1e-9 or h < -1e-9:
                        zone = Polygon()
                    continue
                g, h = (g[0]/size, g[1]/size), h/size
                c = (g[0]*h, g[1]*h)
                t = (-g[1], g[0])
                zone = zone.intersection(Polygon([(c[0]+t[0]*i*big*9-g[0]*j*big*9, c[1]+t[1]*i*big*9-g[1]*j*big*9)
                                                  for i, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))]))
            regions.append(zone)
        under = soffit or ('Concrete', shade(color[1], .5))
        rise = lambda k, x, z: base+away(k, x, z)*slope
        for k, zone in enumerate(regions):
            (px, pz), t, _ = planes[k]
            stretch = hypot(1, slope)
            for poly in polygons(zone):
                for tri in get_parts(constrained_delaunay_triangles(poly)):
                    p, q, r = tri.exterior.coords[:3]
                    cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                    if abs(cross) < 1e-3:
                        continue
                    pts = (p, q, r) if cross > 0 else (p, r, q)
                    self.core.face(color, *[(x, z, rise(k, x, z)) for x, z in pts],
                                   uv=[((x-px)*t[0]+(z-pz)*t[1], away(k, x, z)*stretch) for x, z in pts])
                # Edge board and the underside of the overhang.
                edge = poly.exterior.coords
                for p, q in zip(edge, edge[1:]):
                    m = Point((p[0]+q[0])/2, (p[1]+q[1])/2)
                    if dist(p, q) > .05 and outer.exterior.distance(m) < 1e-4:
                        a, b = (q, p) if Polygon(edge).exterior.is_ccw is False else (p, q)
                        self.core.face(fascia or under, (*a, rise(k, *a)-.1), (*b, rise(k, *b)-.1), (*b, rise(k, *b)), (*a, rise(k, *a)))
            for poly in polygons(zone.difference(body.buffer(-.05))):
                for tri in get_parts(constrained_delaunay_triangles(poly)):
                    p, q, r = tri.exterior.coords[:3]
                    cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                    if abs(cross) < 1e-3:
                        continue
                    pts = (p, r, q) if cross > 0 else (p, q, r)
                    self.core.face(under, *[(x, z, rise(k, x, z)-.1) for x, z in pts])
        # Gable walls between the wall head and the roof plane.
        wall = gable or self.wall
        for p, q in zip(ring, ring[1:]):
            line = LineString([p, q])
            for k, zone in enumerate(regions):
                for part in get_parts(line.intersection(zone.buffer(1e-6))):
                    if part.geom_type != 'LineString' or part.length < .05:
                        continue
                    a, b = part.coords[0], part.coords[-1]
                    if (b[0]-a[0])*(q[0]-p[0])+(b[1]-a[1])*(q[1]-p[1]) < 0:
                        a, b = b, a
                    ya, yb = rise(k, *a)-.02, rise(k, *b)-.02
                    if max(ya, yb)-base < .06:
                        continue
                    pts = [(*a, base), (*b, base), (*b, max(base, yb)), (*a, max(base, ya))]
                    pts = [v for i, v in enumerate(pts) if dist(v, pts[i-1]) > 1e-3]
                    if len(pts) > 2:
                        self.core.face(wall, *pts)
        # Ridge and hip caps.
        cap = cap or ('Concrete', shade(color[1], .86))
        for k in range(len(planes)):
            for m in range(k+1, len(planes)):
                if regions[k].is_empty or regions[m].is_empty:
                    continue
                for line in get_parts(regions[k].intersection(regions[m].buffer(1e-5)).boundary if False else regions[k].boundary.intersection(regions[m].boundary.buffer(1e-4))):
                    if line.geom_type == 'LineString' and line.length > .4:
                        a, b = line.coords[0], line.coords[-1]
                        ha, hb = rise(k, *a), rise(k, *b)
                        t = ((b[0]-a[0])/line.length, (b[1]-a[1])/line.length)
                        s = (-t[1]*.11, t[0]*.11)
                        for sgn in (1, -1):
                            pts = [(a[0], a[1], ha+.07), (b[0], b[1], hb+.07), (b[0]+s[0]*sgn, b[1]+s[1]*sgn, hb-.01), (a[0]+s[0]*sgn, a[1]+s[1]*sgn, ha-.01)]
                            self.near.face(cap, *(pts if sgn > 0 else pts[::-1]))
        return max((rise(k, *p) for k, z in enumerate(regions) for g in polygons(z) for p in g.exterior.coords), default=base)

    def ruin(self, color=STONE, heights=(4, 7), thick=.55, rng=None):
        """Roofless shell with a broken top. Openings stay with the composed fronts."""
        rng = rng or self.scene.rng
        for i, f in enumerate(self.edges):
            n = max(2, round(f.width/1.3))
            tops = [rng.uniform(*heights) for _ in range(n+1)]
            for k in range(n):
                a, b = f.width*k/n, f.width*(k+1)/n
                pts = [(b, self.base), (a, self.base), (a, tops[k]), (b, tops[k+1])]
                self.core.face(color, *[f.at(*p, 0) for p in pts])
                self.core.face(color, *[f.at(*p, -thick) for p in pts[::-1]])
                self.core.face(color, f.at(b, tops[k+1], 0), f.at(a, tops[k], 0), f.at(a, tops[k], -thick), f.at(b, tops[k+1], -thick))
            self.done.add(i)


__all__ = ['Building', 'Front', 'GLASS', 'IRON', 'WHITE', 'WOOD', 'DARK', 'TEJA', 'ZINC', 'RUST', 'STONE', 'BRICK', 'arc', 'shade']
