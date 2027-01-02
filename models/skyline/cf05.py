# SPDX-License-Identifier: GPL-3.0-or-later
"""San Felipe · Fifteen houses between Calle 5a Oeste, Avenida B, Calle 3a Este and Avenida Central.

Mapped: outlines, storey counts, names and the terrain under every wall come from OpenStreetMap and the
shared grade. Observed: street fronts, bays, joinery, balconies, eaves and colours are read by eye from open
Mapillary captures of 2015, 2020, 2024 and 2026 and from Commons views of the corner of Casas de San Francisco.
Inferred: party walls, patios, rear galleries, terraces and most roof surfaces follow the block's character.
So do the later states of Amarla, Casa Rosada and the two houses of Calle 3a last seen in 2015.

Storey heights are the tall ones of the photos, not the map's 3.2 m per level. The mapped terrain falls 3.7 m
along Avenida B where the photos show about one, so Casas de San Francisco steps down at its two real seams.
Signs are blank panels. No lettering, people or vehicles.
"""
from contextlib import contextmanager
from math import cos, dist, hypot, pi, radians, sin
from pathlib import Path
from random import Random
import sys

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from casco_kit import Building, Front, arc, shade
from street_kit import Scene, axis, blend, polygons, shift

scene = Scene(__file__, 1598)
rng = scene.rng
azar = Random(405)
# Random words once drawn by two reworked pieces. Skipping exactly as many keeps the wear of every later house in place.
PLANTAS, MODERNO = 8756, 917


@contextmanager
def aparte(words):
    """Let a piece draw freely, then set the shared generator as far on as it always was."""
    state = rng.getstate()
    yield
    rng.setstate(state)
    rng.getrandbits(32*words)


def C(code):
    return 'Concrete', code


def M(code):
    return 'Metal', code


def G(code, finish='plain'):
    return 'Ground', code, finish


NEGRO, HIERRO, HUECO, VIDRIO = M('1f2122'), M('2a2b2b'), ('Glass', '171c1e'), ('Glass', '33444a')
BLANCO, MENTA, ROSA = C('e6e3e0'), C('7fd8bd'), C('d9a898')
TEJA, TEJAVIEJA, TEJAOSCURA = G('9c5036', 'teja'), G('8c5242', 'teja'), G('6e4238', 'teja')
LAMINA, LADRILLO, PIEDRA = G('4a4d50', 'zinc'), G('a0573f', 'brick'), G('9a8468', 'stone')
HOJAS = ('4d7a33', '6b9440', '3c6230', '7d9a45')


# Front helpers --------------------------------------------------------------
# Eaves over patios, where no street view reaches, go without tile ends and rafters.
TRASEROS = {184, 274, 97, 93.5, 94.4, 275}


class Fachada(Front):
    """Front whose walls stay at every distance, mouldings up to the middle one and fittings only close up."""
    core = None
    tono = None

    def libre(self, u0, u1, y0, y1):
        """True where no opening interrupts the wall."""
        return not any(a < u1 and b > u0 and lo < y1 and hi > y0 for a, b, lo, hi in self.__dict__.get('huecos', ()))

    def slats(self, color, a, b, y0, y1, d, pitch=.105):
        super().slats(color, a, b, y0, y1, d, pitch)

    def cota(self, u, d=.3):
        """Sidewalk height at u over the shared floor."""
        return scene.walk_y(*self.at(u, 0, d)[:2])-self.floor

    def pared(self, color, y0, y1, vanos=(), reveal=.3, jamb=None, d=0, u0=0, u1=None, n=10):
        """Wall strip of one storey. vanos: (u0, u1, y0, spring, rise[, far colour]). They may not overlap in u."""
        u1, u = self.width if u1 is None else u1, u0
        side, self.tono = jamb or color, color[1]
        self.__dict__.setdefault('huecos', []).extend((v[0], v[1], v[2], v[3]+v[4]) for v in vanos)
        for a, b, lo, sp, r, *far in sorted(vanos):
            top, e = sp+r, d-reveal
            if a-u > .004:
                self.quad(color, u, a, y0, y1, d, self.core)
            if lo-y0 > .004:
                self.quad(color, a, b, y0, lo, d, self.core)
            if y1-top > .004:
                self.quad(color, a, b, top, y1, d, self.core)
            u = b
            # A plain back keeps the far mesh closed.
            self.quad(far[0] if far else HUECO, a, b, lo, top, e-.03, self.core)
            curve = arc(a, b, sp, r, n) if r else [(a, sp), (b, sp)]
            for p, q in zip(curve, curve[1:]):
                if r:
                    pts = [(q[0], q[1]), (p[0], p[1]), (p[0], top), (q[0], top)]
                    pts = [s for i, s in enumerate(pts) if dist(s, pts[i-1]) > 1e-4]
                    if len(pts) > 2:
                        self.part.face(color, *[self.at(*s, d) for s in pts])
                self.part.face(side, self.at(*p, d), self.at(*q, d), self.at(*q, e), self.at(*p, e))
            for (s, y), (v, w) in (((a, lo), (a, sp)), ((b, sp), (b, lo)), ((b, lo), (a, lo))):
                self.part.face(side, self.at(s, y, d), self.at(v, w, d), self.at(v, w, e), self.at(s, y, e))
        if u1-u > .004:
            self.quad(color, u, u1, y0, y1, d, self.core)

    def perfil(self, color, u0, u1, pts, part=None, ends=True):
        """Section of (d, y) points, anticlockwise with d to the right, run along the wall."""
        part = part or self.part
        area = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1]))
        pts = pts if area > 0 else pts[::-1]
        for p, q in zip(pts, pts[1:]+pts[:1]):
            if max(p[0], q[0]) < .002:
                continue
            part.face(color, self.at(u1, p[1], p[0]), self.at(u0, p[1], p[0]), self.at(u0, q[1], q[0]), self.at(u1, q[1], q[0]))
        if ends:
            part.face(color, *[self.at(u0, y, d) for d, y in pts[::-1]])
            part.face(color, *[self.at(u1, y, d) for d, y in pts])

    def cinta(self, color, pts, w, u, t=.03):
        """Flat iron bent in the vertical plane across the wall. pts are (d, y)."""
        rows = []
        for i, p in enumerate(pts):
            a, b = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
            s = hypot(b[0]-a[0], b[1]-a[1]) or 1
            n = -(b[1]-a[1])/s*w/2, (b[0]-a[0])/s*w/2
            rows.append(((p[0]+n[0], p[1]+n[1]), (p[0]-n[0], p[1]-n[1])))
        for (a, b), (c, e) in zip(rows, rows[1:]):
            for v, q in ((u, (a, b, e, c)), (u+t, (c, e, b, a))):
                self.near.face(color, *[self.at(v, y, d) for d, y in q])

    def rizo(self, u, y, depth=.95, h=.62, color=HIERRO):
        """Wrought scroll bracket under a balcony."""
        self.box(color, u, u+.035, y-.04, y, 0, depth, self.near, True)
        self.box(color, u, u+.035, y-h, y-.04, 0, .03, self.near)
        r, k = h*.34, [1-.055*i for i in range(13)]
        big = [(.05+r+r*k[i]*cos(pi*(1.25-i*.2)), y-.06-r+r*k[i]*sin(pi*(1.25-i*.2))) for i in range(13)]
        self.cinta(color, [(.03, y-h)]+[(.04+depth*.3*t, y-h+h*.25*t) for t in (.5, 1)]+[(depth*.6, y-h*.46), (depth*.94, y-.05)], .035, u)
        self.cinta(color, big, .028, u)
        s = h*.17
        self.cinta(color, [(depth*.74+s*(1-.07*i)*cos(pi*(.9+i*.24)), y-.07-s+s*(1-.07*i)*sin(pi*(.9+i*.24))) for i in range(9)], .024, u)

    def mensula(self, u, y, depth, w=.28, h=.6, color=BLANCO, part=None):
        """S-curved masonry corbel, centred on u."""
        pts = [(0, y-h), (depth*.16, y-h), (depth*.30, y-h*.88), (depth*.36, y-h*.66), (depth*.46, y-h*.5), (depth*.66, y-h*.46),
               (depth*.86, y-h*.34), (depth*.94, y-h*.16), (depth*.94, y), (0, y)]
        self.perfil(color, u-w/2, u+w/2, pts, part)

    def moldura(self, color, y, out, u0=0, u1=None, d=0, h=.3, part=None):
        """Moulded edge: fillet, cove and crown, grown upward from y."""
        k = out-d
        self.perfil(color, u0, self.width if u1 is None else u1,
                    [(d, y), (d+k*.35, y), (d+k*.4, y+h*.25), (d+k*.75, y+h*.45), (d+k*.8, y+h*.62), (d+k, y+h*.68), (d+k, y+h), (d, y+h)], part)

    # Dirt and decay, drawn as thin flat patches
    def mancha(self, color, u, y, ru, ry, d=.012, n=20, capas=2):
        """Worn patch of old paint, cement or grime: a faint coat and a smaller stronger one, both with an uneven rim."""
        if not self.libre(u-ru*.7, u+ru*.7, y-ry*.7, y+ry*.7):
            return
        if color == LADRILLO:
            return self.desconchado(u-ru, u+ru, y-ry, y+ry)
        mix = color[0] == 'Concrete' and self.tono and d < .03
        a = [rng.uniform(0, 2*pi) for _ in range(4)]
        for c in range(capas):
            tone = C(blend(self.tono, color[1], .2+.18*c if capas > 1 else .38)) if mix else color
            size, pts = 1-.38*c, []
            for i in range(n):
                t = -2*pi*i/n
                k = size*(.74+.15*sin(2*t+a[0])+.13*sin(3*t+a[1]+c)+.1*sin(5*t+a[2]-c)+.06*sin(8*t+a[3]))
                pts.append((min(self.width-.01, max(.01, u+ru*(k*cos(t)+.12*c*sin(a[0])))), y+ry*(k*sin(t)+.12*c*cos(a[1]))))
            self.near.face(tone, *[self.at(p, v, d+.002*c) for p, v in pts])

    def desconchado(self, u0, u1, y0, y1, pega=False, pieza=(.27, .075), tono='93604c'):
        """Lost plaster: real brick courses inside an older coat with a broken edge. pega: flush with a jamb on the left."""
        u0, u1 = max(.05, u0), min(self.width-.05, u1)
        (w, h), W = pieza, u1-u0
        rows = max(4, round((y1-y0)/h))
        l, r, side = .25, .8, []
        for i in range(rows):
            l, r = min(.4, max(0, l+rng.uniform(-.17, .17))), min(1, max(.55, r+rng.uniform(-.2, .2)))
            e = .22*max(0, 1-min(i, rows-1-i)/2)
            side.append((u0+W*(0 if pega else l+e), u0+W*(r-e*1.4)))
        rim = lambda k, j: side[min(rows-1, max(0, k))][j]
        left = [(rim(i, 0)-(0 if pega else rng.uniform(.03, .1)), y0+h*(i+.5)) for i in range(0, rows, 2)]
        right = [(rim(i, 1)+rng.uniform(.04, .14), y0+h*(i+.5)) for i in range(0, rows, 2)]
        ring = [(rim(0, 1), y0-.05), (rim(0, 0), y0-.04)]+left+[(rim(rows, 0), y1+.05), (rim(rows, 1), y1+.07)]+right[::-1]
        clip = lambda u: min(self.width-.01, max(.01, u))
        self.near.face(C(blend(self.tono or 'd8d2c6', 'b7a48f', .5)), *[self.at(clip(a), b, .004) for a, b in ring])
        for i, (a, b) in enumerate(side):
            y = y0+i*h
            self.quad(C('a99c86'), a, b, y, y+h, .007, self.near)
            u = u0-(w/2 if i % 2 else 0)
            while u < b:
                p, q = max(a, u+.006), min(b, u+w-.006)
                if q-p > .03:
                    self.quad(C(shade(tono, rng.uniform(.86, 1.1))), p, q, y+.006, y+h-.006, .012, self.near)
                u += w

    def lasca(self, color, u, y, ru, ry, d=.014, n=11, suave=False):
        """Flake with a broken rim in one full tone: lost paint, mould or bare render. suave: rounder, for damp."""
        if not self.libre(u-ru*.8, u+ru*.8, y-ry*.8, y+ry*.8):
            return
        pts = []
        for i in range(n):
            t, k = -2*pi*(i+azar.uniform(-.3, .3))/n, azar.uniform(.5, 1.08)
            k = .45+k*.6 if suave else k
            pts.append((min(self.width-.01, max(.01, u+ru*k*cos(t))), y+ry*k*sin(t)))
        self.near.face(color, *[self.at(a, b, d) for a, b in pts])

    def nube(self, color, u0, u1, y0, y1, n, r=.1, d=.014, alto=1.5, nucleos=0, suave=False):
        """Cloud of flakes: a few large ragged ones that run into each other, then small ones that thin out round them."""
        for i in range(nucleos):
            a, b = .5+azar.uniform(-.35, .35), (i+azar.uniform(.1, .9))/nucleos
            a, b = (a, b) if y1-y0 > u1-u0 else (b, a)
            k = r*azar.uniform(.8, 1.9)
            self.lasca(color, u0+(u1-u0)*a, y0+(y1-y0)*b, k, k*alto*azar.uniform(.75, 1.25), d, 20, suave)
        for _ in range(n):
            a, b = azar.betavariate(1.6, 1.6), azar.betavariate(1.6, 1.6)
            k = r*azar.uniform(.25, .7) if nucleos else r*(1.25-abs(a-.5)-abs(b-.5))*azar.uniform(.55, 1.2)
            self.lasca(C(shade(color[1], 1.18)) if nucleos else color, u0+(u1-u0)*a, y0+(y1-y0)*b, k, k*alto, d-.0015 if nucleos else d, 8, suave)

    def rosca(self, h, t0, t1, w=.2):
        """Brick ring laid bare beside an arch trim between two fractions of the arch, left to right."""
        a, b, _, sp, r = h[:5]
        c, r0 = (a+b)/2, r+w-.02
        n = max(3, round(pi*(t1-t0)*(r0+.12)/.088))
        P = lambda t, k: (c-k*cos(pi*t), sp+k*sin(pi*t))
        fade = [.1+.9*sin(pi*(i+.5)/n)**.5 for i in range(n)]
        # Ragged edge of the old plaster, longer than the bare bricks at both ends
        m, e0, e1 = 15, t0-.09, t1+.09
        rim = [r0+.05+(.13+.28*sin(pi*i/m)**.6)*azar.uniform(.72, 1.2)*(0 < i < m) for i in range(m+1)]
        tt = [e0+(e1-e0)*(i+(azar.uniform(-.3, .3) if 0 < i < m else 0))/m for i in range(m+1)]
        for i in range(m):
            self.near.face(C(blend(self.tono, 'a08f7c', .5)), *[self.at(*z, .004) for z in (P(tt[i+1], r0-.01), P(tt[i], r0-.01), P(tt[i], rim[i]), P(tt[i+1], rim[i+1]))])
        for i in range(n):
            p, q = t0+(t1-t0)*i/n, t0+(t1-t0)*(i+1)/n
            e = .3*fade[i]
            self.near.face(C(blend(self.tono, 'b7a48f', .55)), *[self.at(*z, .008) for z in (P(q, r0), P(p, r0), P(p, r0+e+.08), P(q, r0+e+.08))])
            g, k = (q-p)*.07, e*rng.uniform(.72, 1.05)
            self.near.face(C(shade('8f5f4c', rng.uniform(.84, 1.12))), *[self.at(*z, .013) for z in (P(q-g, r0), P(p+g, r0), P(p+g, r0+k), P(q-g, r0+k))])

    def sucio(self, color, u0, u1, h, d=.009, low=None, capas=2, corta=True, muere=True):
        """Damp band with a soft uneven top. It starts under the sidewalk at every point and stops only at the openings."""
        low = low or self.cota
        spans = [(u0, u1)]
        for a, b, lo, hi in self.__dict__.get('huecos', ()) if corta else ():
            m = low((a+b)/2)
            if lo < m+h and hi > m:
                spans = [s for p, q in spans for s in ((p, min(q, a)), (max(p, b), q)) if s[1]-s[0] > .03]
        for p, q in spans:
            n = max(1, round((q-p)/.35))
            walk, k = [], rng.uniform(.6, .9)
            for _ in range(n+3):
                k = min(1, max(.45, k+rng.uniform(-.22, .22)))
                walk.append(k)
            tops = [h*(walk[i]+walk[i+1]*2+walk[i+2])/4 for i in range(n+1)]
            # A free end dies away over a metre and a half of open wall.
            if corta and muere:
                for i in range(n+1):
                    x = p+(q-p)*i/n
                    for edge, free in ((u0, u0 > .05), (u1, u1 < self.width-.05)):
                        if free:
                            tops[i] *= min(1, .05+abs(x-edge)/1.5)
            for c in range(capas):
                tone = color if not c else (color[0], shade(color[1], .91), *color[2:])
                part = 1-.45*c
                for i in range(n):
                    a, b = p+(q-p)*i/n, p+(q-p)*(i+1)/n
                    la, lb = low(a), low(b)
                    self.near.face(tone, self.at(b, lb-.6, d+.002*c), self.at(a, la-.6, d+.002*c),
                                   self.at(a, la+tops[i]*part, d+.002*c), self.at(b, lb+tops[i+1]*part, d+.002*c))

    def chorreo(self, color, u, y, h, w=.12, d=.007):
        """Soft streak of rain dirt below an edge, in two widths."""
        if not self.libre(u-w, u+w, y-h, y):
            return
        color = C(blend(self.tono, color[1], .4)) if self.tono else color
        m = y-h*rng.uniform(.35, .6)
        self.near.face(color, *[self.at(u+w*a, v, d) for a, v in ((.5, y), (.44, m), (.32, y-h*.9), (.1, y-h), (-.14, y-h*.99), (-.32, y-h*.88), (-.42, m-h*.1), (-.5, y))][::-1])

    def chorreos(self, color, u0, u1, y, h, n, w=.16):
        for _ in range(n):
            self.chorreo(color, rng.uniform(u0, u1), y, h*rng.uniform(.3, 1), w*rng.uniform(.5, 1.4))

    def letrero(self, color, u0, u1, y0, y1, d=0, edge=None):
        self.panel(color, u0, u1, y0, y1, d, .03, edge)

    def bajante(self, u, y0, y1, color=C('d8d6d0'), r=.05):
        self.near.tube(color, [self.at(u, y0, .07), self.at(u, y1, .07)], r, 6)

    def umbral(self, u0, u1, y, color=C('8f8b84'), out=.16, h=.12):
        """Stone threshold from the sidewalk to y."""
        self.box(color, u0-.05, u1+.05, min(self.cota(u0), self.cota(u1))-.65, y+.012, -.3, out)

    def plants(self, u0, u1, y, d, rng, colors=('4d7a33', '6b9440', '3c6230'), drop=.5, density=5):
        """Trailing plants with stems. density counts leaves, as many as the loose ones of the kit."""
        drop = max(.35, drop*1.3)
        self.hanging(u0, u1, y+.1, d, rng, colors, drop, density*.16/(drop*.7))

    def cortina(self, u0, u1, y, d, colors, drop, tallos):
        """Dense trailing clump: stems from one rim, broad overlapping leaves above and smaller ones below."""
        for i in range(tallos):
            u, h, lean = u0+(u1-u0)*(i+rng.random())/tallos, drop*rng.uniform(.55, 1), rng.uniform(-.28, .28)
            e, n = d+rng.uniform(.06, .17), max(4, round(h/.105))
            self.near.face(G(shade(colors[2], .7)), self.at(u-.01, y, e), self.at(u+.01, y, e), self.at(u+lean*h+.006, y-h, e), self.at(u+lean*h-.006, y-h, e))
            for k in range(n):
                t, r = k/n, rng.uniform(.13, .19)*(1-.5*k/n)
                c, v, s = u+lean*h*t+(-1)**k*r*.4, y+.04-h*t, rng.uniform(-.35, .35)
                self.near.face(G(shade(rng.choice(colors), rng.uniform(.85, 1.1))), self.at(c+r*.75, v-r*(.35-s), e+.03), self.at(c-r*s, v-r, e+.06),
                               self.at(c-r*.75, v-r*(.35+s), e+.03), self.at(c+r*s*.5, v+r*.55, e+.005))

    def trepadora(self, u0, u1, top, d, tallos=5, colors=('4d7a33', '6b9440', '3c6230')):
        """Climber rooted in the sidewalk: bent stems up the wall with overlapping leaves."""
        for i in range(tallos):
            u, y, h = rng.uniform(u0, u1), 0, top*(1 if not i else rng.uniform(.45, .95))
            base = self.cota(u)-.05
            n, pts = max(4, round(h/.45)), []
            for j in range(n+1):
                pts.append((u, base+h*j/n))
                u = min(u1, max(u0, u+rng.uniform(-.14, .14)))
            for (a, v), (b, w) in zip(pts, pts[1:]):
                self.near.face(G('5a4a36'), self.at(a+.012, v, d), self.at(a-.012, v, d), self.at(b-.01, w, d), self.at(b+.01, w, d))
                for j in range(4):
                    t, r, side = (j+.5)/4, rng.uniform(.09, .17), (-1)**j
                    c, e = a+(b-a)*t+side*rng.uniform(.01, .11), v+(w-v)*t+rng.uniform(-.05, .05)
                    self.near.face(G(rng.choice(colors)), self.at(c+r*.8, e-r*.3, d+.03), self.at(c+side*r*.3, e-r, d+.05),
                                   self.at(c-r*.8, e-r*.3, d+.03), self.at(c-side*r*.2, e+r*.8, d+.01))

    def maceta(self, u, y, d, color=G('a9593a'), r=.14, h=.24, leaf=7, hang=.0, flor=None, hojas=HOJAS):
        p = self.at(u, y, d)
        self.near.post(color, p[:2], p[:2], p[2], p[2]+h, r*.7, r, 6)
        mata(p[0], p[1], p[2]+h, r*1.5, leaf, hang, flor, hojas)


def mata(x, z, h, r, n=8, hang=0, flor=None, colors=HOJAS):
    """Tuft of leaves as crossed blades."""
    near = MATAS
    for i in range(n):
        t, v = rng.uniform(0, 2*pi), rng.uniform(.5, 1.2)
        tip = x+cos(t)*r*v, z+sin(t)*r*v, h+r*rng.uniform(.3, 1.5)-hang*rng.random()
        s, w = (-sin(t), cos(t)), r*.32
        mid = [(a*.55+b*.45) for a, b in zip((x, z, h+r*.5), tip)]
        near.face(G(rng.choice(colors)), (x, z, h), (mid[0]+s[0]*w, mid[1]+s[1]*w, mid[2]), tip, (mid[0]-s[0]*w, mid[1]-s[1]*w, mid[2]))
        if flor and i % 3 == 0:
            near.face(G(flor), tip, (tip[0]+.06, tip[1], tip[2]+.05), (tip[0], tip[1]+.05, tip[2]+.08))


def globo(part, color, p, r, n=12, m=8):
    """Round lamp globe centred on p (x, z, height)."""
    rings = [[(p[0]+r*sin(pi*j/m)*cos(2*pi*i/n), p[1]+r*sin(pi*j/m)*sin(2*pi*i/n), p[2]-r*cos(pi*j/m)) for i in range(n)] for j in range(1, m)]
    lo, hi = (p[0], p[1], p[2]-r), (p[0], p[1], p[2]+r)
    for i in range(n):
        part.face(color, rings[0][i], rings[0][i-1], lo)
        part.face(color, rings[-1][i-1], rings[-1][i], hi)
        for a, b in zip(rings, rings[1:]):
            part.face(color, a[i-1], a[i], b[i], b[i-1])


MATAS = scene.part('Plantas', 'Near Plantas')


# Building --------------------------------------------------------------------
class Casa(Building):
    """A house, or one volume of it, with its own floor level."""
    def __init__(self, ref, name, floor, height, wall, points=None):
        mapped = scene.data[ref]
        if points is not None:
            scene.data[ref] = dict(mapped, points=points)
        super().__init__(scene, ref, name, [height], wall)
        scene.data[ref] = mapped
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        self.floor = floor
        ring = list(self.shape.exterior.coords)
        self.base = min(scene.walk_y(p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t) for p, q in zip(ring, ring[1:]) for t in (0, .5, 1))-.6-floor
        for f in self.edges:
            self.viste(f)

    def viste(self, f):
        f.__class__, f.part, f.core, f.near, f.floor = Fachada, self.mid, self.core, self.near, self.floor
        return f

    def cara(self, bearing, width=None):
        """Undescribed front that looks to a bearing, the widest or the one nearest a width."""
        n = sin(radians(bearing)), -cos(radians(bearing))
        found = [i for i, f in enumerate(self.edges) if f.n[0]*n[0]+f.n[1]*n[1] > .9 and i not in self.done]
        i = max(found, key=lambda i: self.edges[i].width) if width is None else min(found, key=lambda i: abs(self.edges[i].width-width))
        return self.front(i)

    def ciegos(self, color=None, dirt=None, lluvia=True):
        """Blind party walls, stained at the top and where rain runs."""
        color = color or self.wall
        dirt = dirt or C(shade(color[1], .92))
        for i, f in enumerate(self.edges):
            if i in self.done:
                continue
            self.done.add(i)
            # Two centimetres in, so a neighbour's wall on the same line never flickers.
            f.quad(color, 0, f.width, self.base, self.height, -.02, self.core)
            f.tono = color[1]
            if f.width > 3 and lluvia:
                f.chorreos(dirt, .4, f.width-.4, self.height-.02, min(3.5, self.height*.4), int(f.width*.7), .3)

    def franja(self, f, d0, d1):
        """Part of the outline between two depths behind a front."""
        a, b, c, d = f.at(-30, 0, -d0), f.at(f.width+30, 0, -d0), f.at(f.width+30, 0, -d1), f.at(-30, 0, -d1)
        return max(polygons(self.shape.intersection(Polygon([p[:2] for p in (a, b, c, d)]))), key=lambda g: g.area)

    def zona(self, f, *points):
        return Polygon([f.at(u, 0, d)[:2] for u, d in points])

    # Roofs
    def cubre(self, color, shape, y, part=None, uv=None):
        part = part or self.core
        for poly in polygons(shape):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                k = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                if abs(k) > 1e-3:
                    part.face(color, *[(*v, self.floor+y) for v in ((p, q, r) if k > 0 else (p, r, q))])

    def prisma(self, color, shape, y0, y1, part=None):
        part = part or self.mid
        ring = list(orient(shape, 1).exterior.coords)[:-1]
        part.solid(color, [(*p, self.floor+y0) for p in ring], [(*p, self.floor+y1) for p in ring])

    def azotea(self, shape, y, parapet=.7, color=C('a39c90'), wall=None, cap=None, t=.2):
        """Flat roof with a parapet round it."""
        wall = wall or self.wall
        self.cubre(color, shape, y)
        if not parapet:
            return
        for poly in polygons(shape):
            for line, sign in [(poly.exterior, 1)]+[(r, -1) for r in poly.interiors]:
                ring = list(orient(Polygon(line), 1).exterior.coords)[:-1]
                inner = Polygon(ring).buffer(-t*sign, join_style='mitre')
                if inner.is_empty or inner.geom_type != 'Polygon' or len(inner.exterior.coords) != len(ring)+1:
                    continue
                other = list(orient(inner, 1).exterior.coords)[:-1]
                k = min(range(len(ring)), key=lambda j: dist(other[j], ring[0]))
                other = other[k:]+other[:k]
                lo, hi = self.floor+y, self.floor+y+parapet
                for a, b, c, d in zip(ring, ring[1:]+ring[:1], other[1:]+other[:1], other):
                    if sign < 0:
                        a, b, c, d = b, a, d, c
                    self.core.face(wall, (*a, lo), (*b, lo), (*b, hi), (*a, hi))
                    self.mid.face(wall, (*c, lo), (*d, lo), (*d, hi), (*c, hi))
                    self.core.face(cap or C(shade(wall[1], .9)), (*a, hi), (*b, hi), (*c, hi), (*d, hi))

    def tejado(self, color, shape, aleros, y=None, slope=.4, soffit=C('7a5c44'), fascia=None, pares=.65, tejas=True,
               gable=None, cumbrera=None, roto=0, tope=None, minimo=.95, corte={}):
        """Pitched roof over a convex piece. aleros: {compass bearing of the eave: overhang}.

        The height is the lowest of the planes that rise from the eaves. Other sides
        get walls up to the roof, flush with the outline, so nothing hangs over a neighbour.
        corte: {bearing: (left, right)} slants the ends of an eave back by so much, for a valley with the next roof.
        """
        y = self.height if y is None else y
        base = self.floor+y
        ring = list(orient(shape, 1).exterior.coords)[:-1]
        edges = [self.viste(Front(self.mid, self.near, p, q, self.floor)) for p, q in zip(ring, ring[1:]+ring[:1])]
        eaves, atras, cortes = {}, set(), {}
        for b, over in aleros.items():
            n = sin(radians(b)), -cos(radians(b))
            for i, f in enumerate(edges):
                if f.n[0]*n[0]+f.n[1]*n[1] > minimo and i not in eaves:
                    eaves[i] = over
                    if b in TRASEROS:
                        atras.add(i)
                    if b in corte:
                        cortes[i] = corte[b]
        planes, skirts = [], []
        for i, over in eaves.items():
            f = edges[i]
            # Height = c + gx·x + gz·z, zero at the wall.
            gx, gz = -f.n[0]*slope, -f.n[1]*slope
            planes.append((gx, gz, base-gx*ring[i][0]-gz*ring[i][1], f))
            if over < .02:
                continue
            ends = []
            for j, u in (((i+1) % len(ring), 0), ((i-1) % len(ring), f.width)):
                g = edges[j]
                turn = f.n[0]*g.n[0]+f.n[1]*g.n[1]
                e = 0
                if j in eaves and eaves[j] > .02 and turn < .97:
                    side = abs(f.a[0]*g.n[0]+f.a[1]*g.n[1])
                    e = (eaves[j]-over*turn)/side
                ends.append(u-e if not u else u+e)
            if i in cortes:
                ends = [ends[0]+cortes[i][0], ends[1]-cortes[i][1]]
            skirts.append((f, ends[0], ends[1], over, ends[0] > -.01, ends[1] < f.width+.01, i in atras))
        whole = union_all([shape]+[Polygon([f.at(u, 0, d)[:2] for u, d in ((0, -.02), (f.width, -.02), (b, o), (a, o))]).buffer(.001, join_style='mitre')
                                   for f, a, b, o, *_ in skirts])
        whole = max(polygons(whole.buffer(0)), key=lambda g: g.area)
        height = lambda x, z: min(g[0]*x+g[1]*z+g[2] for g in planes)
        zones = []
        for k, (ax, az, c, f) in enumerate(planes):
            zone = whole
            for m, (bx, bz, e, _) in enumerate(planes):
                if m == k or zone.is_empty:
                    continue
                g, h = (ax-bx, az-bz), e-c
                size = hypot(*g)
                if size < 1e-9:
                    if c > e+1e-9 or (abs(c-e) < 1e-9 and m < k):
                        zone = Polygon()
                    continue
                g, h = (g[0]/size, g[1]/size), h/size
                p, t = (g[0]*h, g[1]*h), (-g[1], g[0])
                zone = zone.intersection(Polygon([(p[0]+t[0]*i*9000-g[0]*j*9000, p[1]+t[1]*i*9000-g[1]*j*9000)
                                                  for i, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))]))
            zones.append(zone)
            at = lambda q: (*q, ax*q[0]+az*q[1]+c)
            for poly in polygons(zone.simplify(.002)):
                for tri in get_parts(constrained_delaunay_triangles(poly)):
                    p, q, r = tri.exterior.coords[:3]
                    s = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                    if abs(s) < 2e-3:
                        continue
                    pts = (p, q, r) if s > 0 else (p, r, q)
                    self.core.face(color, *[at(v) for v in pts],
                                   uv=[((v[0]-f.p[0])*f.a[0]+(v[1]-f.p[1])*f.a[1], -((v[0]-f.p[0])*f.n[0]+(v[1]-f.p[1])*f.n[1])*hypot(1, slope)) for v in pts])
        # Boarded soffit, fascia, rafters and the scalloped tile edge.
        fascia = fascia or C(shade(soffit[1], .72))
        for f, a, b, over, openl, openr, calmo in skirts:
            low, t = y-over*slope, .09
            self.mid.face(soffit, *[f.at(u, v, d) for u, v, d in ((b, low-t, over), (a, low-t, over), (0, y-t, 0), (f.width, y-t, 0))][::-1])
            self.core.face(fascia, *[f.at(u, v, over) for u, v in ((b, low-t-.06), (a, low-t-.06), (a, low), (b, low))])
            for u, free in ((a, openl), (b, openr)):
                if free:
                    # A slanted end still starts from the corner of the wall.
                    w = f.width if u > 1 and u < f.width-.5 else 0 if .5 < u < 1 else u
                    pts = [f.at(u, low-t, over), f.at(w, y-t, 0), f.at(w, y, 0), f.at(u, low, over)]
                    self.mid.face(fascia, *(pts if u < 1 else pts[::-1]))
            if over > .25 and pares and not calmo:
                n = max(1, round((f.width-.2)/pares))
                for i in range(n+1):
                    u = .06+(f.width-.2)*i/n
                    if roto and rng.random() < roto:
                        continue
                    f.perfil(C(shade(soffit[1], .8)), u, u+.07, [(0, y-t-.13), (over-.05, low-t-.11), (over-.05, low-t), (0, y-t)], self.near)
            if over > .25 and tejas and not calmo:
                n = max(2, round((b-a)/.27))
                w = (b-a)/n
                for i in range(n):
                    u, r = a+(i+.5)*w, w*.42
                    if roto and rng.random() < roto*.5:
                        continue
                    lift, back = (rng.uniform(-.05, .05) if roto else 0), .5
                    prof = [(-r, 0), (-r*.6, r*.75), (r*.6, r*.75), (r, 0)]
                    fore = [f.at(u+s, low+v+lift, over+.05) for s, v in prof]
                    rear = [f.at(u+s, low+v+(over+.05-(over-back))*slope, over-back) for s, v in prof]
                    tone = G(shade(color[1], rng.uniform(.82, 1.15)))
                    for k in range(3):
                        self.near.face(tone, fore[k+1], fore[k], rear[k], rear[k+1])
                    self.near.face(C('3a2a24'), *fore[::-1])
        # Walls that rise to the roof on sides without an eave.
        wall = gable or self.wall
        for i, f in enumerate(edges):
            if i in eaves:
                continue
            p, q = ring[i], ring[(i+1) % len(ring)]
            vals = [(g[0]*p[0]+g[1]*p[1]+g[2], g[0]*q[0]+g[1]*q[1]+g[2]) for g in planes]
            ts = {0., 1.}
            for k, (a0, a1) in enumerate(vals):
                for b0, b1 in vals[:k]:
                    s = (a1-a0)-(b1-b0)
                    if abs(s) > 1e-9 and 0 < (b0-a0)/s < 1:
                        ts.add((b0-a0)/s)
            ts = sorted(ts)
            level = [min(a0+(a1-a0)*t for a0, a1 in vals) for t in ts]
            for t, v, h, k in zip(ts, ts[1:], level, level[1:]):
                a, b = [(p[0]+(q[0]-p[0])*s, p[1]+(q[1]-p[1])*s) for s in (t, v)]
                if max(h, k)-base > .05 and dist(a, b) > .05:
                    pts = [(*a, base), (*b, base), (*b, max(base, k)), (*a, max(base, h))]
                    pts = [w for j, w in enumerate(pts) if dist(w, pts[j-1]) > 1e-3]
                    self.core.face(wall, *pts)
                    # Mortar verge that closes the tiles against the gable.
                    n = f.n
                    self.near.face(C(shade(wall[1], .86)), (a[0], a[1], h+.1), (a[0]-n[0]*.24, a[1]-n[1]*.24, h+.1), (b[0]-n[0]*.24, b[1]-n[1]*.24, k+.1), (b[0], b[1], k+.1))
                    self.near.face(C(shade(wall[1], .86)), (*a, h-.02), (*b, k-.02), (*b, k+.1), (*a, h+.1))
        cap = cumbrera or G(shade(color[1], .86))
        for k in range(len(planes)):
            for m in range(k+1, len(planes)):
                if zones[k].is_empty or zones[m].is_empty:
                    continue
                for line in get_parts(zones[k].boundary.intersection(zones[m].boundary.buffer(1e-3))):
                    if line.geom_type == 'LineString' and line.length > .5:
                        a, b = line.coords[0], line.coords[-1]
                        n = max(1, round(line.length/2.4))
                        t = axis(a, b)
                        for i in range(n):
                            p, q = [(a[0]+(b[0]-a[0])*s, a[1]+(b[1]-a[1])*s) for s in (i/n, (i+1)/n)]
                            for s in (1, -1):
                                o = -t[1]*.14*s, t[0]*.14*s
                                pts = [(*p, height(*p)+.11), (*q, height(*q)+.11), (q[0]+o[0], q[1]+o[1], height(*q)-.02), (p[0]+o[0], p[1]+o[1], height(*p)-.02)]
                                self.near.face(cap, *(pts if s > 0 else pts[::-1]))
        return max(height(*p) for z in zones for g in polygons(z) for p in g.exterior.coords)-self.floor

    # Ironwork on plan points
    def barra(self, color, p, a, t, y0, y1):
        c = [shift(p, a, i*t/2, j*t/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        lo, hi = [(*q, self.floor+y0) for q in c], [(*q, self.floor+y1) for q in c]
        for i in range(4):
            self.near.face(color, lo[i-1], lo[i], hi[i], hi[i-1])

    def liston(self, color, p, q, y0, y1, t=.04, part=None):
        if dist(p, q) > .03:
            (part or self.near).bar(color, ((p[0]+q[0])/2, (p[1]+q[1])/2), axis(p, q), dist(p, q), t, self.floor+y0, self.floor+y1)

    def dibujo(self, color, p, a, curves, w=.022):
        """Flat ironwork in the plane of a rail. curves hold (along, height) points from p."""
        for pts in curves:
            rows = []
            for i, c in enumerate(pts):
                s, t = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
                k = hypot(t[0]-s[0], t[1]-s[1]) or 1
                n = -(t[1]-s[1])/k*w/2, (t[0]-s[0])/k*w/2
                rows.append([(*shift(p, a, c[0]+n[0]*e), self.floor+c[1]+n[1]*e) for e in (1, -1)])
            for (s, t), (u, v) in zip(rows, rows[1:]):
                self.near.face(color, s, t, v, u)

    def baranda(self, color, pts, y, h=1.0, paso=.13, estilo='liso', mano=None, t=.018, poste=2.2):
        """Rail along plan points, left to right as seen from the street."""
        top = y+h
        for p, q in zip(pts, pts[1:]):
            L = dist(p, q)
            if L < .06:
                continue
            a = axis(p, q)
            self.liston(mano or color, p, q, top-.05, top, .055 if not mano else .08)
            self.liston(color, p, q, y+.07, y+.1, .035)
            n = max(1, round(L/paso))
            at = [shift(p, a, L*i/n) for i in range(n+1)]
            if estilo == 'reja':
                k = max(1, round(L/.3))
                self.dibujo(color, p, a, [[(L*i/k, y+.1+(h-.15)*j/2), (L*(i+1)/k, y+.1+(h-.15)*(j+1)/2)] for i in range(k) for j in range(2)]
                            + [[(L*i/k, y+.1+(h-.15)*(j+1)/2), (L*(i+1)/k, y+.1+(h-.15)*j/2)] for i in range(k) for j in range(2)], .02)
                at = at[::max(1, round(1.2/paso))]
            for i, c in enumerate(at):
                if estilo == 'panza' and i not in (0, len(at)-1):
                    o = a[1], -a[0]
                    s = [(0, top-.05), (.02, y+h*.62), (.13, y+h*.36), (.12, y+h*.2), (0, y+.1)]
                    for (d, v), (e, w) in zip(s, s[1:]):
                        u = [shift(c, a, k) for k in (-.009, .009)]
                        self.near.face(color, *[(x+o[0]*f, z+o[1]*f, self.floor+r) for (x, z), f, r in ((u[1], e, w), (u[0], e, w), (u[0], d, v), (u[1], d, v))])
                    continue
                self.barra(color, c, a, t, y+.02 if i % 8 == 0 else y+.1, top-.05)
                if estilo in ('nudo', 'encaje') and 0 < i < len(at):
                    # Forged knot, two crossed plates
                    for v in ((a[0]*.026, a[1]*.026), (-a[1]*.026, a[0]*.026)):
                        self.near.face(color, *[(c[0]+v[0]*i, c[1]+v[1]*i, self.floor+y+h*j) for i, j in ((1, .5), (-1, .5), (-1, .57), (1, .57))])
            if estilo == 'nudo':
                w = L/n
                self.dibujo(color, p, a, [[(w*i+w*.5*(1-cos(pi*j/3)), top-.24+.13*sin(pi*j/3)) for j in range(4)] for i in range(n)], .014)
            if estilo == 'encaje':
                self.liston(color, p, q, top-.24, top-.215, .03)
                self.liston(color, p, q, y+.26, y+.285, .03)
                k = max(1, round(L/.34))
                self.dibujo(color, p, a, [[(L*(i+.5)/k+.11*cos(pi*j/3), y+h*.53+.17*sin(pi*j/3)) for j in range(7)] for i in range(k)], .02)
            m = max(1, round(L/poste))
            for i in range(m+1):
                self.barra(color, shift(p, a, .02+(L-.04)*i/m), a, .04, y, top)

    def baranda_onda(self, color, pts, y, h=1.0, panel=1.6, poste=M('7f4a40')):
        """Thin Art Nouveau rail that follows a bent edge: per panel one wide fan between interlaced circles."""
        pts = [p for i, p in enumerate(pts) if not i or dist(p, pts[i-1]) > .03]
        cum = [0]
        for p, q in zip(pts, pts[1:]):
            cum.append(cum[-1]+dist(p, q))
            self.liston(poste, p, q, y+h-.03, y+h, .035)
            self.liston(color, p, q, y+.07, y+.09, .02)
        S = cum[-1]

        def en(s):
            s = min(S, max(0, s))
            i = max(0, min(len(pts)-2, sum(c <= s for c in cum)-1))
            t = (s-cum[i])/(cum[i+1]-cum[i])
            return tuple(pts[i][j]+(pts[i+1][j]-pts[i][j])*t for j in (0, 1))

        def trazo(line, w=.018):
            rows = []
            for i, c in enumerate(line):
                a, b = line[max(0, i-1)], line[min(len(line)-1, i+1)]
                k = hypot(b[0]-a[0], b[1]-a[1]) or 1
                n = -(b[1]-a[1])/k*w/2, (b[0]-a[0])/k*w/2
                rows.append([(*en(c[0]+n[0]*e), self.floor+y+c[1]+n[1]*e) for e in (1, -1)])
            for (a, b), (c, e) in zip(rows, rows[1:]):
                self.near.face(color, a, b, e, c)
        n = max(1, round(S/panel))
        w = S/n
        for i in range(n+1):
            s = min(S-.02, max(.02, i*w))
            self.barra(poste, en(s), axis(en(s-.05), en(s+.05)), .035, y, y+h)
        for i in range(n):
            m = (i+.5)*w
            # Loops that share one foot and open like a fan
            for a, b in ((.07, .84), (.17, .81), (.28, .74), (.39, .63), (.5, .48)):
                trazo([(m+a*sin(2*pi*j/14), .09+b*(1-cos(2*pi*j/14))/2) for j in range(15)])
            # Two large circles lace with each other round the post, a third ties them to the fan
            for c, v, r in ((m-w/2+.27, .5, .27), (m+w/2-.27, .5, .27), (m-w/2+.38, .62, .33), (m+w/2-.38, .62, .33)):
                trazo([(c+r*cos(2*pi*j/14), v+r*sin(2*pi*j/14)) for j in range(15)])

    def balcon(self, f, u0, u1, y, depth=1.0, losa=C('6e5a48'), grosor=.12, canto=None, hierro=HIERRO, estilo='liso', h=1.0,
               paso=.13, mano=None, tablas=True, lados=(True, True)):
        """Straight balcony: floor at every distance, rail close up."""
        f.box(losa, u0, u1, y-grosor, y, 0, depth, self.core)
        if canto:
            f.box(canto, u0-.02, u1+.02, y-grosor-.06, y+.02, depth-.03, depth+.04)
        if tablas:
            n = round((u1-u0)/.24)
            for i in range(1, n):
                u = u0+(u1-u0)*i/n
                self.near.face(C(shade(losa[1], .6)), *[f.at(s, y-grosor-.004, d) for s, d in ((u-.012, .02), (u+.012, .02), (u+.012, depth-.04), (u-.012, depth-.04))][::-1])
        e = depth-.05
        path = ([(u0+.03, .02)] if lados[0] else [])+[(u0+.03, e), (u1-.03, e)]+([(u1-.03, .02)] if lados[1] else [])
        self.baranda(hierro, [f.at(u, 0, d)[:2] for u, d in path], y, h, paso, estilo, mano)

    def antena(self, x, z, y, h=2.2):
        p = (x, z)
        b = self.floor+y
        self.near.post(M('8c8f90'), p, p, b, b+h, .025, .02, 5)
        for i in range(4):
            self.near.bar(M('a9acad'), p, (.8, .6), .9-.16*i, .015, b+h-.1-.16*i, b+h-.085-.16*i)

    def equipo(self, x, z, y, a=(1, 0)):
        """Roof condenser on its feet."""
        b = self.floor+y
        self.near.bar(M('cfd0cb'), (x, z), a, .9, .36, b+.12, b+.78)
        self.near.bar(M('8f9293'), (x, z), a, .8, .42, b, b+.12)
        for s in (.19, -.19):
            self.near.bar(M('555b5d'), shift((x, z), a, -.12, s), a, .46, .02, b+.2, b+.7)

    def tanque(self, x, z, y, color=C('d9d6c8'), r=.55, h=1.3):
        b = self.floor+y
        self.near.post(C('8d8a84'), (x, z), (x, z), b, b+.3, r*.9, r*.9, 8)
        self.near.post(color, (x, z), (x, z), b+.3, b+.3+h, r, r, 12)
        self.near.post(C(shade(color[1], .9)), (x, z), (x, z), b+.3+h, b+.5+h, r, r*.3, 12)

    def patio(self, shape, y, niveles, wall, puerta, piso=C('9c8a78'), baranda=C('5f4a38'), suelo=.1, teja=None, gal=.9):
        """Light court: real void with walls, doors and timber galleries that look into it."""
        ring = list(orient(shape, -1).exterior.coords)[:-1]
        self.cubre(piso, shape, suelo)
        for p, q in zip(ring, ring[1:]+ring[:1]):
            f = self.viste(Front(self.mid, self.near, p, q, self.floor))
            f.core = self.core
            lo = suelo
            for k, nivel in enumerate(niveles+[y]):
                if nivel <= lo:
                    continue
                n = max(1, int(f.width//2.6))
                v = [(f.width*(i+.5)/n-.5, f.width*(i+.5)/n+.5, lo+.05, lo+2.45, 0) for i in range(n)] if f.width > 2 else []
                f.pared(wall, lo, nivel, v, .16)
                for a, b, c, e, _ in v:
                    hoja(f, (a, b, c, e), puerta, .16)
                if k and f.width > 2.6:
                    f.box(C(shade(baranda[1], .85)), 0, f.width, lo-.12, lo, 0, gal)
                    self.baranda(baranda, [f.at(u, 0, gal-.05)[:2] for u in (gal-.05, f.width-gal+.05)], lo, .95, .27, t=.03)
                lo = nivel


def retira(ref, calle, t=.05):
    """Mapped outline with every wall set back by t, except the street one that looks to the bearing calle."""
    ring = list(orient(Polygon(scene.data[ref]['points']), 1).exterior.coords)[:-1]
    n = len(ring)
    out = []
    s = sin(radians(calle)), -cos(radians(calle))
    for p, q in zip(ring, ring[1:]+ring[:1]):
        f = Front(None, None, p, q, 0)
        out.append((f.n, 0 if f.n[0]*s[0]+f.n[1]*s[1] > .95 else t))
    pts = []
    for i, p in enumerate(ring):
        (a, r), (b, k) = out[i-1], out[i]
        det = a[0]*b[1]-a[1]*b[0]
        if abs(det) < .3:
            pts.append((p[0]-b[0]*max(r, k), p[1]-b[1]*max(r, k)))
        else:
            # Shift v with v·a = -r and v·b = -k
            pts.append((p[0]+(-r*b[1]+k*a[1])/det, p[1]+(-k*a[0]+r*b[0])/det))
    return pts


def vano(c, w, lo, crown, arco=True, far=HUECO):
    """Opening centred on c. Returns (u0, u1, sill, spring, rise, far colour)."""
    return (c-w/2, c+w/2, lo, crown-w/2, w/2, far) if arco else (c-w/2, c+w/2, lo, crown, 0, far)


def hoja(f, h, tono, reveal=.18):
    """Light two-leaf door for patios and other walls far from the street."""
    a, b, lo, hi = h[:4]
    e, m, dark = -reveal, (a+b)/2, C(shade(tono[1], .62))
    f.quad(tono, a, b, lo, hi, e)
    for p, q in ((a, a+.07), (m-.03, m+.03), (b-.07, b)):
        f.box(tono, p, q, lo, hi, e, e+.05, f.near)
    for p, q in ((a+.13, m-.09), (m+.09, b-.13)):
        f.quad(C(shade(tono[1], .8)), p, q, lo+.15, lo+.8, e+.008, f.near)
        for i in range(8):
            v = lo+.98+(hi-lo-1.15)*i/8
            f.quad(dark, p, q, v, v+.07, e+.008, f.near)


def sol(f, h, d, color=NEGRO, rays=9):
    """Sunburst fanlight with its dark glass."""
    a, b, _, sp, r = h[:5]
    f.fill(('Glass', '55605f'), a, b, sp, sp, r, d)
    f.fanlight(a, b, sp, r, d+.025, color, rays)


def tapiado(f, h, color, reveal=.18, abanico=True, hoja=None):
    """Arch closed with render, with or without its old fanlight."""
    a, b, lo, sp, r = h[:5]
    if abanico:
        f.quad(color, a, b, lo, sp, -reveal)
        sol(f, h, -reveal-.01)
        f.box(C(shade(color[1], .93)), a, b, sp-.06, sp+.06, -reveal, -reveal+.05)
    else:
        f.fill(color, a, b, lo, sp, r, -reveal)


def puerta(f, h, color, reveal=.28, style='panel', leaves=2, transom=0, light=HUECO, rayos=9):
    a, b, lo, sp, r = h[:5]
    f.door(a, b, lo, sp, 0, reveal, color, leaves, style, transom, light, 0)
    if r:
        sol(f, h, -reveal, rays=rayos)
        f.box(color, a, b, sp-.07, sp+.07, -reveal, -reveal+.1)


def reja(f, a, b, y0, y1, color=HIERRO, out=.07, step=.13):
    f.grille(a, b, y0, y1, 0, out, color, step)


def malla(x0, x1, y0, y1, dx, dy):
    """Crossed diagonals of a lattice with cells dx by dy, clipped to a rectangle."""
    rect, out = Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), []
    n = int((x1-x0)/dx+(y1-y0)/dy)+2
    for s in (1, -1):
        for i in range(-n, n+1):
            x = (x0 if s > 0 else x1)+s*i*dx
            cut = rect.intersection(LineString([(x, y0), (x+s*dx*n, y0+dy*n)]))
            if cut.geom_type == 'LineString' and cut.length > .03:
                out.append(list(cut.coords))
    return out


def ropa(f, u0, u1, y, d, n=6):
    """Washing on a line."""
    f.near.tube(M('b9b9b5'), [f.at(u0, y, d), f.at(u1, y, d)], .008, 3)
    for i in range(n):
        u, w, h = u0+(u1-u0)*(i+.5)/n, rng.uniform(.3, .5), rng.uniform(.45, .85)
        f.near.face(G(rng.choice(('d8d5cf', '4f6f94', 'b04a48', '39424f', 'd9c27a', '8fb0a8'))), f.at(u+w/2, y-h, d+.03), f.at(u-w/2, y-h*.95, d+.02), f.at(u-w/2, y, d), f.at(u+w/2, y, d))


def postes(f, us, w, d0, d1, top, slope, color, fin):
    """Gallery posts up to a plate that carries the eave. Everything stays below the tiles."""
    y = top-.085-d0*slope
    for u in us:
        f.box(color, u, u+w, f.cota(u, 1)-.3, y-.11, d0, d1)
    f.box(C(shade(color[1], .88)), .1, fin, y-.12, y, d0, d1, None, True)


# Casas de San Francisco --------------------------------------------------------
def san_francisco():
    """Three houses of one row, each level in itself, stepping down Avenida B at the two real seams."""
    ref = 'w301269013'
    nw, w0, sw, se, k1, k2, es, en = scene.data[ref]['points'][:8]
    cut = [tuple(en[i]+(nw[i]-en[i])*t for i in (0, 1)) for t in (1/3, 2/3)]
    a = Casa(ref, 'San Francisco este', 7.52, 9.53, BLANCO, [cut[0], k2, es, en])
    b = Casa(ref, 'San Francisco medio', 9.84, 8.31, BLANCO, [cut[1], k1, k2, cut[0]])
    c = Casa(ref, 'San Francisco oeste', 11.4, 8.15, BLANCO, [nw, w0, sw, se, k1, cut[1]])
    scene.counts['edificios'] -= 2
    dirt, moho = C('cfccc5'), C('8b8b82')

    def alto(k, f, bays, y, modes, u0, u1, trim=ROSA, n=5):
        """Upper storey: French doors, one balcony on scroll brackets."""
        v = [vano(u, 1.3, y+.03, y+2.72, False, C('d8d5d0') if m == 'blanca' else C('7fb8a4')) for u, m in zip(bays, modes)]
        f.pared(BLANCO, y-.02, k.height, v, .2)
        for h, m in zip(v, modes):
            f.casing(trim, h[0], h[1], h[2], h[3], 0, .15, .035, sill=False)
            tono = {'blanca': C('dcd9d4'), 'menta': C('6fb9a2'), 'verde': C('3f6a58'), 'parda': C('6d4a3e')}[m.split()[0]]
            if 'abierta' in m:
                f.quad(HUECO, h[0], h[1], h[2], h[3], -.19)
                for s in (h[0]-.64, h[1]+.03):
                    f.box(tono, s, s+.61, h[2]+.02, h[3]-.04, .05, .09, f.near, True)
                    for lo, hi in ((.15, 1.1), (1.25, 2.55)):
                        f.slats(tono, s+.07, s+.54, h[2]+lo, h[2]+hi, .092)
            else:
                f.door(h[0], h[1], h[2], h[3], 0, .2, tono, 2, 'panel' if m == 'blanca' else 'louvre')
        k.balcon(f, u0, u1, y, 1.0, C('7d756b'), .09, C('c9c5bd'), C('8f8a80') if modes[0].startswith('blanca') else C('4f6f64'), 'nudo', .98, .135)
        for i in range(n):
            f.rizo(u0+.08+(u1-u0-.2)*i/(n-1), y-.1, .95, .66)
        for _ in range(round((u1-u0)/1.7)):
            u = rng.uniform(u0, u1)
            f.chorreo(moho if rng.random() < .35 else dirt, u, y-.1, rng.uniform(.4, 1.5), rng.uniform(.1, .3))
        # Loose cable along the balcony line.
        pts = [f.at(f.width*i/8, y-.28-.09*sin(pi*i), .05) for i in range(9)]
        f.near.tube(M('2b2b2b'), pts, .014, 3)

    def bajo(k, f, arcos, y1, top):
        v = [h for h, *_ in arcos]
        f.pared(BLANCO, k.base, y1, v, .24)
        for h, modo, *rest in arcos:
            a0, a1, lo, sp, r = h[:5]
            ventana = lo > f.cota((a0+a1)/2)+.3
            f.casing(MENTA, a0, a1, lo if ventana else min(f.cota(a0), f.cota(a1))-.5, sp, 0, .2, .05, r, sill=False, n=10)
            if ventana:
                f.box(C('8f8d86'), a0-.24, a1+.24, lo-.07, lo, -.2, .1)
            if modo == 'tapiado':
                tapiado(f, h, BLANCO, .16)
            elif modo == 'ciego':
                tapiado(f, h, BLANCO, .06, False)
            elif modo == 'abierta':
                sol(f, h, -.24)
                f.quad(HUECO, a0, a1, lo, sp, -.235)
                f.box(C('6fb9a2'), a0, a0+.07, lo, sp, -.24, -.14, f.near)
                f.box(C('6fb9a2'), a1-.07, a1, lo, sp, -.24, -.14, f.near)
                f.box(C('6fb9a2'), a0, a1, sp-.07, sp+.06, -.24, -.12)
                f.box(C('5fa58f'), a0+.07, a0+.13, lo, sp-.1, -.24, .0, f.near)
                # First steps of the stair behind the door.
                for i in range(4):
                    f.box(C('8a7a68'), a0+.14, a1-.08, lo+i*.18, lo+(i+1)*.18, -.235, -.2+(.0 if i else .05), f.near)
            elif modo == 'celosia':
                puerta(f, h, rest[0], .2, 'louvre')
                if ventana:
                    k.baranda(C('b9c6bd'), [f.at(u, 0, .05)[:2] for u in (a0-.06, a1+.06)], lo+.02, 1.02, .15, 'nudo')
            elif modo == 'reja':
                puerta(f, h, rest[0], .24, 'glazed')
                reja(f, a0, a1, lo+.02, sp, NEGRO, .02)
            elif modo == 'porton':
                puerta(f, h, rest[0], .26, 'plank')
            elif modo == 'estacas':
                puerta(f, h, rest[0], .28, 'panel')
                n = 8
                for i in range(n):
                    u = a0+.05+(a1-a0-.1)*(i+.5)/n
                    f.box(C('2f2420'), u-.045, u+.045, lo+.05, lo+2.15+.06*(i % 2), .0, .03, f.near, True)
                for y in (lo+.4, lo+1.7):
                    f.box(C('2f2420'), a0+.02, a1-.02, y, y+.09, .03, .06, f.near, True)
            if not ventana:
                f.umbral(a0, a1, lo, C('a5a29a'), .2 if modo == 'tapiado' else .08)
                if modo == 'tapiado':
                    f.sucio(C('bdbab2'), a0, a1, .3, -.154, lambda u: lo, 1, False)
        f.sucio(C('c6c3bb'), 0, f.width, .5)

    # East house: blind arches, white joinery
    y = 5.73
    f = a.cara(5)
    sill, top = 2.35, 5.18
    V = lambda u: vano(u, 1.45, sill, top, True, C('d8d6d2'))
    bajo(a, f, [(V(2.18), 'tapiado'), (V(5.81), 'ciego'), (V(9.44), 'tapiado')], y-.02, top)
    alto(a, f, (2.18, 5.81, 9.44), y, ('blanca',)*3, .85, 11.75)
    f.letrero(C('7a2230'), 7.15, 7.75, 3.1, 4.0)
    f.letrero(C('dedcd6'), 7.82, 8.15, 3.35, 3.75)
    for u in (1.1, 4.0, 7.6):
        f.box(HUECO, u, u+.34, 1.55, 1.85, -.01, .012, f.near)
    f.box(C('c9c5bd'), 11.93, 12.07, a.base, a.height-.3, 0, .04)
    f.bajante(11.84, .6, a.height-.4, C('9b9a92'))
    g = a.cara(95)
    V = lambda u: vano(u, 1.5, sill, top, True, C('d8d6d2'))
    d = g.cota(1.85)
    bajo(a, g, [((1.85-.75, 1.85+.75, d+.05, top-.75, .75, C('d8d6d2')), 'celosia', C('dcd9d4')),
                (V(6.75), 'tapiado'), (V(11.66), 'tapiado'), (V(16.47), 'tapiado')], y-.02, top)
    alto(a, g, (1.85, 6.75, 11.66, 16.47), y, ('blanca',)*4, .7, 17.5, n=7)
    g.letrero(C('b9a58a'), 13.5, 14.15, 2.75, 3.5)
    g.letrero(C('a6a49c'), 12.95, 13.3, 2.9, 3.5)
    g.letrero(C('8d8d8a'), 17.75, 18.2, 2.85, 3.0)
    g.letrero(C('d9d7d2'), 17.75, 18.2, 3.05, 3.35)
    for u, h in ((3.6, 1.2), (14.6, 1.3)):
        g.box(HUECO, u, u+.45, h, h+.3, -.01, .012, g.near)
    # Crack and lost render at the sea corner
    for q, u in ((g, g.width-.35), (f, .3)):
        for yy, s in ((8.6, .35), (7.6, .25), (6.3, .3), (5.2, .5), (4.5, .42)):
            q.mancha(LADRILLO if yy < 6 else C('77716a'), u+rng.uniform(-.1, .1), yy, s*.8, s)
    g.near.tube(C('3c3a37'), [g.at(u, v, .01) for u, v in ((17.6, 9.3), (17.45, 8.5), (17.7, 7.8), (17.5, 6.9), (17.75, 6.1), (17.6, 5.2))], .025, 3)
    for q, u in ((f, .12), (g, g.width-.12)):
        q.box(C('d6d3cd'), u-.11, u+.11, .2, a.height-.25, 0, .07)

    # Middle house: mint joinery, the open stair door
    y = 4.56
    f = b.cara(5)
    top, sill = 4.01, 1.1
    V = lambda u: vano(u, 1.45, sill, top, True, C('5d8f80'))
    d = f.cota(6.05)
    bajo(b, f, [(V(2.06), 'celosia', C('74bfa9')), (vano(6.05, 1.5, d+.06, top), 'abierta'), (V(9.86), 'celosia', C('74bfa9'))], y-.02, top)
    alto(b, f, (2.06, 6.05, 9.86), y, ('menta abierta', 'menta', 'menta abierta'), .35, 11.7)
    f.box(C('b9c0a8'), 9.3, 10.42, sill+.02, sill+.95, -.17, -.14)
    f.bajante(11.9, -.9, b.height-.4, C('8f8d86'))
    for u in (4.0, 7.6, 8.1):
        f.mancha(C('cbb9ab'), u, rng.uniform(.9, 2.6), .3, .22)
    for u in (1.2, 3.1, 7.3, 8.8, 10.8):
        f.maceta(u, y+.02, .8, G('a9593a'), .13, .2, 9)
    b.antena(*f.at(10.6, 0, -.5)[:2], b.height+.2, 2.6)

    # West house: the worst render, brick showing, grille and blank sale panels
    y = 4.5
    f = c.cara(5)
    top, sill = 3.95, 1.0
    V = lambda u, k=C('cfccc6'): vano(u, 1.45, sill, top, True, k)
    d = f.cota(5.78)
    bajo(c, f, [(V(2.12), 'celosia', C('e0ddd8')), ((5.05, 6.51, d+.1, top-.73, .73, C('d8d6d2')), 'tapiado'), (V(9.74, HUECO), 'reja', C('5fa58f'))], y-.02, top)
    f.letrero(C('e4e6e4'), 1.5, 2.06, 2.6, 3.15, .02)
    f.letrero(C('2f7a4a'), 2.1, 2.74, 2.55, 3.18, .02)
    f.letrero(C('7a2230'), 9.35, 10.12, 2.45, 3.2, .1)
    alto(c, f, (2.12, 5.78, 9.74), y, ('blanca cel', 'blanca cel', 'blanca cel'), .4, 11.3)
    # Right of the sale window, as in 2024: bricks along the jamb, a cement repair in brown render, bare bricks higher up,
    # black mould beside the blank door and sharp remains of maroon paint over a dark foot
    f.sucio(C('85827a'), 3.0, 4.95, .62, .0085)
    f.desconchado(3.05, 3.5, 1.02, 2.25, True)
    tierra = C('a58a6e')
    for u, yy, ru, ry in ((3.78, 2.16, .42, .15), (3.62, 2.95, .2, .46), (3.95, 2.3, .22, .13)):
        f.lasca(C('d3cabd'), u, yy, ru*1.25, ry*1.3, .0025, 17, True)
        f.lasca(tierra, u, yy, ru, ry, .0035, 17, True)
    f.desconchado(3.5, 3.86, 2.9, 3.28)
    f.desconchado(3.76, 4.14, 2.02, 2.36)
    f.lasca(C('a29e92'), 3.52, 1.86, .27, .2, .017, 13, True)
    f.nube(C('cfcdc8'), 4.1, 4.85, 2.4, 3.9, 14, .13, nucleos=6, suave=True)
    f.nube(C('d6d4cf'), 4.0, 4.85, 1.95, 3.5, 7, .09, .011, suave=True)
    f.nube(C('8e3a46'), 3.1, 4.8, .2, .78, 14, .085, .014, .9, 7)
    f.nube(C('8f8c84'), 3.3, 5.0, -.75, -.25, 12, .15, .0145, .55, 7, True)
    # Right of the blank door: bricks at its trim, a long crack of bare render, mould under the balcony
    f.nube(C('9a6450'), 6.74, 6.9, 1.3, 2.35, 5, .09)
    f.nube(tierra, 6.95, 7.7, 1.7, 2.0, 4, .1, .014, .6, 3)
    f.nube(C('cbc9c4'), 7.5, 8.5, 2.5, 3.95, 9, .12, nucleos=4, suave=True)
    for u, yy, ru, ry, k in ((7.35, 2.1, .36, .3, C('a59a8c')),
                             (7.95, 2.75, .26, .42, C('85857e')), (8.45, 1.2, .34, .26, C('a59a8c')), (11.0, .9, .3, .34, C('a59a8c')),
                             (7.2, .5, .3, .16, C('a8505a'))):
        f.mancha(k, u, yy, ru, ry)
    f.sucio(C('b3b0a8'), 2.2, 9.6, .8, .0075, capas=1)
    f.plants(8.2, 11, y-.1, .98, rng, drop=.5, density=14)
    f.plants(2.5, 5, y-.1, .98, rng, drop=.3, density=5)
    q = c.cara(323)
    q.pared(BLANCO, c.base, c.height)
    q.sucio(C('c6c3bb'), 0, q.width, .55)
    for u, yy, ru, ry, k in ((.6, 1.5, .25, .2, C('cbb9ab')), (1.5, 2.4, .4, .3, C('cfc8be')), (1.2, .9, .34, .3, C('a8505a')), (1.9, 3.4, .25, .3, C('cbb9ab'))):
        q.mancha(k, u, yy, ru, ry)
    # The cables of both streets run on round the corner
    e = c.cara_de(276)
    g = c.edges[e]
    for v0, v1, v2, t, o in ((4.22, 4.15, 4.2, .014, .06), (4.22, 4.02, 4.01, .012, .05)):
        q.near.tube(M('2b2b2b'), [f.at(f.width-.02, v0, .05), q.at(.03, v0, .055), q.at(q.width*.5, v1, .05), q.at(q.width-.03, v2, .055), g.at(.02, v2, o)], t, 3)
    # Weed rooted in the trim of the last arch on Avenida B
    f.plants(10.55, 10.85, 2.75, .04, rng, drop=.3, density=16)
    q.letrero(C('d9d7d2'), 1.7, 2.3, 3.0, 3.3)

    # Calle 4a return: seven arches, two balconies
    f = c.cara(276)
    L = f.width
    u = [L*t for t in (.08, .22, .36, .50, .645, .785, .925)]
    lo = [f.cota(x)+.07 for x in u]
    w = [1.6]+[1.5]*6
    far = [HUECO]+[C('d8d6d2')]*3+[HUECO, HUECO, C('7a2b2b')]
    H = [vano(x, k, l, top, True, z) for x, k, l, z in zip(u, w, lo, far)]
    bajo(c, f, [(H[0], 'porton', C('26302d')), (H[1], 'tapiado'), (H[2], 'tapiado'), (H[3], 'tapiado'),
                (H[4], 'reja', C('33443f')), (H[5], 'reja', C('3a5a4e')), (H[6], 'estacas', C('7a2b2b'))], y-.02, top)
    v = [vano(x, 1.25, y+.03, y+2.72, False, C('4b6c5e')) for x in u]
    f.pared(BLANCO, y-.02, c.height, v, .2)
    for i, h in enumerate(v):
        f.casing(C('b9a79c'), h[0], h[1], h[2], h[3], 0, .14, .035, sill=False)
        tono = (C('7a5a4c'), C('6f5347'), C('3f5f52'), C('456a5a'), C('3f5f52'), C('6a4f45'), C('456a5a'))[i]
        if i in (2, 4, 5):
            f.quad(HUECO, h[0], h[1], h[2], h[3], -.19)
            for s in (h[0]-.62, h[1]+.03):
                f.box(tono, s, s+.59, h[2]+.02, h[3]-.04, .05, .09, f.near, True)
                f.slats(tono, s+.07, s+.52, h[2]+.15, h[2]+1.1, .092)
                f.slats(tono, s+.07, s+.52, h[2]+1.25, h[2]+2.55, .092)
        else:
            f.door(h[0], h[1], h[2], h[3], 0, .2, tono, 2, 'louvre')
    for p, q, n in ((.7, L*.565, 8), (L*.585, L-.3, 6)):
        c.balcon(f, p, q, y, 1.0, C('7d756b'), .09, C('8f8a80'), C('33554a'), 'nudo', .98, .135)
        for i in range(n):
            f.rizo(p+.08+(q-p-.2)*i/(n-1), y-.1, .95, .66)
        f.chorreos(moho, p, q, y-.1, 1.2, 7, .24)
    f.bajante(L*.575, -.1, c.height-.5, C('8f8d86'))
    f.plants(L*.6, L*.9, y+.85, .96, rng, drop=1.1, density=20)
    f.plants(1, 6, y+.1, .9, rng, drop=.4, density=4)
    ropa(f, L*.62, L*.76, y+2.1, .7)
    f.box(M('8b8f8e'), L*.70, L*.70+.4, 1.3, 1.85, 0, .14, f.near)
    f.near.tube(M('2b2b2b'), [f.at(L*i/14, y-.3-.1*abs(sin(i*1.3)), .06) for i in range(15)], .016, 3)
    f.near.tube(M('2b2b2b'), [f.at(L*i/14, y-.42-.07*abs(cos(i*1.1)), .05) for i in range(15)], .012, 3)
    for x in (4.0, 9.6, 14.8, 19.6):
        f.mancha(C('cbb9ab'), x, rng.uniform(.6, 2.4), .35, .3)
        f.mancha(C('9b958b'), x+.8, rng.uniform(.7, 1.3), .25, .3)

    # Patio side: timber galleries on posts behind the middle and west houses (inferred). The floors differ by 1.5 m,
    # so the west one stops short of the corner, clear of the eave and the gallery of the middle house. The middle one
    # stops short of the other corner, clear of the gallery of w387441875.
    for k, f, y, fin in ((b, b.cara(184), 4.56, 1.45), (c, c.cara(94, 10.5), 4.5, 1.45)):
        top, fin = k.height, f.width-fin
        n = max(2, round(fin/2.8))
        us = [.05+(fin-.05)*(i+.5)/n for i in range(n)]
        for lo, hi, s in ((k.base, y, 'panel'), (y, top, 'louvre')):
            v = [vano(u, 1.1, max(lo, f.cota(u)+.05 if s == 'panel' else lo+.03), (lo if s != 'panel' else 0)+2.5, False, C('5a7d70')) for u in us]
            f.pared(C('dcd8d0'), lo, hi, v, .18)
            for h in v:
                hoja(f, h, C('5f9482'))
        k.balcon(f, .1, fin-.1, y, 1.1, C('6e5a48'), .12, C('5a4636'), C('5f4a38'), 'liso', .95, .24)
        postes(f, [.16+(fin-.44)*i/n for i in range(n+1)], .12, .95, 1.07, top, .4, C('5a4636'), fin-.1)
        f.sucio(C('8c8a80'), 0, f.width, .7)
    for k in (a, b, c):
        k.ciegos(C('d6d2ca'))

    alero = dict(slope=.4, soffit=C('5f4436'), fascia=C('6b2f2a'), pares=.6, roto=.14)
    a.tejado(TEJAVIEJA, a.shape, {5: .85, 95: .85, 184: .06}, **alero)
    b.tejado(TEJAVIEJA, b.shape, {5: .85, 184: 1.15}, corte={184: (0, 1.05)}, **alero)
    c.tejado(TEJAVIEJA, c.shape, {5: .85, 323: .85, 276: .9, 94.4: 1.15, 82: .06}, minimo=.99, **alero)
    for k, f in ((a, a.edges[a.cara_de(5)]), (c, c.edges[c.cara_de(276)])):
        for _ in range(7):
            p = f.at(rng.uniform(.5, f.width-.5), 0, .5)
            mata(p[0], p[1], k.floor+k.height-.15, .22, 6)
    # Patched sheets on the old tiles
    for k, f, u, d in ((a, a.edges[a.cara_de(95)], 7, 1.2), (a, a.edges[a.cara_de(95)], 12.5, 2.2), (c, c.edges[c.cara_de(276)], 15, 1.0), (c, c.edges[c.cara_de(276)], 7, 2.6)):
        y = lambda s: k.height+s*.4+.05
        k.near.face(G('8a5a4a', 'zinc'), *[f.at(x, y(s), -s) for x, s in ((u+1.6, d-.9), (u, d-.9), (u, d+.9), (u+1.6, d+.9))])


def cara_de(self, bearing):
    """Index of the widest edge that looks to a bearing, described or not."""
    n = sin(radians(bearing)), -cos(radians(bearing))
    return max((i for i, f in enumerate(self.edges) if f.n[0]*n[0]+f.n[1]*n[1] > .9), key=lambda i: self.edges[i].width)


Casa.cara_de = cara_de


def trasera(k, f, niveles, top, wall, tono, rail=C('5f4a38'), depth=.95, w=1.05, slope=.4):
    """Patio wall with doors, a timber gallery per upper floor and posts. Inferred."""
    n = max(1, round(f.width/2.9))
    rows = [k.base]+list(niveles)+[top]
    for j, (lo, hi) in enumerate(zip(rows, rows[1:])):
        v = []
        for i in range(n):
            u = f.width*(i+.5)/n
            s = f.cota(u)+.06 if not j else lo+.03
            v.append(vano(u, w, s, s+2.45, False, C(shade(tono[1], .8))))
        f.pared(wall, lo, hi, v, .18)
        for h in v:
            hoja(f, h, tono)
        if j:
            k.balcon(f, .12, f.width-.12, lo, depth, C(shade(rail[1], 1.15)), .12, rail, rail, 'liso', .95, .25)
    postes(f, [.16+(f.width-.44)*i/n for i in range(n+1)], .11, depth-.14, depth-.03, top, slope, rail, f.width-.1)
    f.sucio(C(shade(wall[1], .72)), 0, f.width, .6)


# Calle 4a Este, east side -------------------------------------------------------
def casa_arcos():
    """w1272613861: three taupe arches, natural doors, pots on the outside of the rail."""
    k = Casa('w1272613861', 'Casa de los arcos pardos', 12.24, 8.45, C('eceadf'))
    f, W, taupe, wood = k.cara(277), k.wall, C('b3a58c'), C('a5662f')
    L, y = f.width, 4.6
    u = [L*t for t in (.155, .505, .855)]
    lo = .1
    H = [vano(x, 1.5, lo, 4.15, True, C('8a5a30')) for x in u]
    f.pared(W, k.base, y-.02, H, .3)
    s = 0
    for h in H+[(L+.2, 0)]:
        f.box(taupe, s, h[0]-.2, k.base, 1.5, -.02, .035)
        s = h[1]+.2
    for h in H:
        a, b, _, sp, r = h[:5]
        f.casing(taupe, a, b, k.base, sp, 0, .2, .07, r, sill=False, n=12)
        sol(f, h, -.3, rays=11)
        f.box(wood, a, b, sp-.14, sp+.02, -.3, -.14)
        f.box(C(shade(wood[1], .8)), a, b, sp+.02, sp+.07, -.3, -.1, f.near)
        # Two leaves with one long frosted light each
        f.quad(wood, a, b, lo, sp-.14, -.28)
        m = (a+b)/2
        for p, q in ((a+.04, m-.01), (m+.01, b-.04)):
            for s, t, v, w in ((p, p+.11, lo, sp-.14), (q-.11, q, lo, sp-.14), (p, q, lo, lo+.2), (p, q, lo+.72, lo+.88), (p, q, sp-.3, sp-.14)):
                f.box(wood, s, t, v, w, -.28, -.23, f.near)
            f.quad(('Glass', 'c9ccc4'), p+.11, q-.11, lo+.88, sp-.3, -.262)
            f.box(C(shade(wood[1], 1.12)), p+.15, q-.15, lo+.26, lo+.66, -.28, -.245, f.near)
        f.box(NEGRO, m+.03, m+.06, lo+1.0, lo+1.3, -.23, -.17, f.near)
        f.umbral(a, b, lo, C('a39d90'), .2)
    # Stacked globe lamps and a row of blank plates
    for x in (L*.33, L*.68):
        f.box(NEGRO, x-.04, x+.04, 2.35, 3.0, 0, .05, f.near)
        for v in (2.49, 2.84):
            globo(f.near, ('Glass', 'f4ecd2'), f.at(x, v, .18), .125)
            f.box(NEGRO, x-.02, x+.02, v-.02, v+.02, .05, .08, f.near)
    # The plates hang under the north lamp, as in the photo, far from both arch trims
    for i in range(7):
        f.box(NEGRO, L*.33-.35+i*.1, L*.33-.29+i*.1, 1.94, 2.07, 0, .025, f.near)
    f.box(M('b9bcb8'), L*.765, L*.765+.14, 1.55, 1.85, 0, .05, f.near)
    f.box(C('f2f0e8'), .0, .32, k.base, k.height-.1, 0, .05)
    f.bajante(.17, .1, k.height-.4, C('f2f0e8'), .06)
    # Upper floor
    V = [vano(x, 1.3, y+.03, y+2.65, False, C('5a3a2a')) for x in u]
    f.pared(W, y-.02, k.height, V, .22)
    brown = C('7d4a33')
    for i, h in enumerate(V):
        f.casing(C('e3ddcb'), *h[:4], 0, .13, .04, sill=False)
        f.door(h[0], h[1], h[2], h[3], 0, .22, C('e0d8c4') if i != 1 else brown, 2, 'glazed' if i != 1 else 'louvre', .4)
        for s in (h[0]-.72, h[1]+.1):
            f.box(brown, s, s+.62, h[2]+.02, h[3]-.02, .05, .095, f.near, True)
            for p, q in ((.12, 1.15), (1.28, 2.5)):
                f.slats(brown, s+.07, s+.55, h[2]+p, h[2]+q, .097)
    k.balcon(f, .4, L-.25, y, 1.05, C('8a6547'), .1, C('6b4a33'), C('e4dfd0'), 'nudo', 1.0, .13)
    for i in range(6):
        x = .48+(L-.95)*i/5
        f.rizo(x, y-.1, 1.0, .66, C('d9d2c0'))
        f.box(C('6b4a33'), x-.03, x+.06, y-.17, y-.1, 0, 1.0, f.near)
    verdes = ('8fa23f', 'a9ab4a', '6b8f3a')
    # Nine separate pots at uneven steps, bushy over the rail and trailing to its middle, with bare rail between them
    with aparte(PLANTAS):
        for t, v, n in ((.02, .5, 5), (.13, .62, 7), (.235, .4, 4), (.37, .6, 7), (.47, .46, 5), (.61, .55, 6), (.72, .38, 4), (.85, .62, 7), (.965, .48, 5)):
            x = .75+(L-1.5)*t
            f.maceta(x, y+.42, 1.16, G('b0603c'), .15, .24, 13, .2, hojas=verdes)
            k.dibujo(HIERRO, f.at(x-.17, 0, 1.17)[:2], f.a, [[(0, y+.5), (.34, y+.5)]], .025)
            p = f.at(x, 0, 1.14)
            mata(p[0], p[1], k.floor+y+.72, .17+v*.14, 12, .15, None, verdes)
            f.cortina(x-.27, x+.27, y+.84, 1.14, verdes, v, n+3)
    trasera(k, k.cara(94), (4.6,), k.height, C('e2ddd0'), C('7d4a33'))
    g = k.cara(187, 7.1)
    v = [vano(g.width*t, 1.0, 5.6, 6.9, False) for t in (.25, .7)]
    g.pared(C('e2ddd0'), k.base, k.height, v, .16)
    for h in v:
        g.window(h[0], h[1], h[2], h[3], sill=C('cfc8b6'), cols=2, rows=2, frame=C('7d4a33'))
    k.ciegos(C('dcd6c8'))
    k.tejado(TEJA, k.shape, {277: 1.15, 93.5: 1.0}, slope=.4, soffit=C('e9e2cd'), fascia=C('efe9d8'), pares=.55)


def casa_galeria():
    """w1272613859: peach wall, bottle-green doors, green timber gallery under the roof."""
    k = Casa('w1272613859', 'Casa de la galería verde', 12.28, 7.15, C('d9a066'))
    f, W, verde = k.cara(277), k.wall, C('1f3d30')
    L, y = f.width, 3.55
    a = vano(L*.31, 1.5, .17, 3.05, False, C('162b22'))
    b = vano(L*.79, 2.2, .17, 3.05, False, C('162b22'))
    f.pared(W, k.base, y-.02, (a, b), .26, jamb=verde)
    f.casing(verde, *a[:4], 0, .11, .035, sill=False)
    f.casing(verde, *b[:4], 0, .11, .035, sill=False)
    f.door(a[0], a[1], a[2], a[3], 0, .26, verde, 2, 'louvre', .5)
    # Wide door: two leaves with small lights, side lights and a radial pattern in the transom
    p, q, lo, hi = b[:4]
    f.quad(HUECO, p, q, lo, hi, -.26)
    for s in (p+.34, q-.42):
        f.box(verde, s, s+.08, lo, hi, -.26, -.18, f.near)
    f.door(p+.42, q-.42, lo, hi-.62, 0, .25, verde, 2, 'glazed')
    for s, t in ((p, p+.34), (q-.34, q)):
        f.box(verde, s, t, lo, lo+.9, -.26, -.2, f.near)
        for v in (lo+1.3, lo+1.75):
            f.box(verde, s, t, v, v+.04, -.26, -.21, f.near)
    f.box(verde, p, q, hi-.66, hi-.58, -.26, -.17, f.near)
    m = (p+q)/2
    for i in range(1, 12):
        t = pi*i/12
        r = min(1.02/max(.05, abs(cos(t))), .55/max(.05, sin(t)))
        x, v = m+r*cos(t), hi-.58+r*sin(t)
        n = (-sin(t)*.012, cos(t)*.012)
        f.near.face(verde, *[f.at(s, w, -.235) for s, w in ((m-n[0], hi-.58-n[1]), (x-n[0], v-n[1]), (x+n[0], v+n[1]), (m+n[0], hi-.58+n[1]))])
    for h in (a, b):
        f.umbral(h[0], h[1], h[2], C('a8a296'), .36)
    f.box(M('2b2d2e'), L*.525, L*.525+.12, 1.45, 1.65, 0, .04, f.near)
    # Balcony slab on three square beams
    k.balcon(f, .1, L-.1, y, 1.1, C('ecebe4'), .16, C('2c5a4c'), C('2c5a4c'), 'liso', 1.0, .105, tablas=False)
    for x in (.35, L/2, L-.35):
        f.box(C('ecebe4'), x-.11, x+.11, y-.4, y-.16, 0, 1.0)
    V = [vano(L*t, 1.25, y+.03, y+2.55, False, C('26443a')) for t in (.3, .74)]
    f.pared(W, y-.02, k.height, V, .2)
    for h in V:
        f.casing(C('efece2'), *h[:4], 0, .12, .04, sill=False)
        f.door(h[0], h[1], h[2], h[3], 0, .2, C('27493d'), 2, 'louvre')
        for s in (h[0]-.7, h[1]+.13):
            f.box(C('27493d'), s, s+.55, h[2]+.05, h[3]-.05, .04, .08, f.near, True)
            for i in range(5):
                f.box(C('e9e6da'), s+.07, s+.48, h[2]+.22+i*.44, h[2]+.5+i*.44, .08, .09, f.near)
    for x in (.16, L/2-.04, L-.24):
        f.box(C('2a5245'), x, x+.08, y, k.height-.42, .97, 1.05)
        for s in ((-1,) if x > L/2 else (1,)) if x != L/2-.04 else (1, -1):
            c = x+.04
            f.near.tube(C('2a5245'), [f.at(c, k.height-1.0, 1.01), f.at(c+s*.1, k.height-.72, 1.01), f.at(c+s*.34, k.height-.5, 1.01)], .022, 4)
    f.box(C('2a5245'), .1, L-.1, k.height-.56, k.height-.44, .96, 1.06)
    for x in (.7, 2.0, 5.6, 6.7):
        f.maceta(x, y+.01, .78, G('a9593a'), .15, .24, 9, flor='c04a5a')
    f.near.post(('Glass', 'f1e6c2'), *[f.at(L/2, 0, .7)[:2]]*2, k.floor+k.height-1.0, k.floor+k.height-.72, .08, .1, 6)
    f.sucio(C('b98752'), 0, L, .45)
    trasera(k, k.cara(97), (3.55,), k.height, C('e0cdb0'), C('2c5a4c'), slope=.38)
    k.ciegos(C('d8c4a6'))
    k.tejado(TEJAOSCURA, k.shape, {277: 1.25, 97: 1.0}, slope=.38, soffit=C('ecebe4'), fascia=C('3a3f3c'), pares=.5)


OLIVA = C('6b6a3c')


def oliva_hoja(k, f, a, b, lo, hi, celosia=False, rizos=True, d=-.26):
    """Olive leaf: tall light over a raised panel, with a louvre or scroll ironwork."""
    f.quad(OLIVA, a, b, lo, hi, d+.01)
    for p, q, v, w in ((a, a+.1, lo, hi), (b-.1, b, lo, hi), (a, b, lo, lo+.18), (a, b, lo+.78, lo+.95), (a, b, hi-.13, hi)):
        f.box(OLIVA, p, q, v, w, d, d+.06, f.near)
    f.box(C('7a7946'), a+.15, b-.15, lo+.26, lo+.7, d, d+.045, f.near)
    f.quad(('Glass', '3a4544'), a+.1, b-.1, lo+.95, hi-.13, d+.018)
    if celosia:
        f.slats(('Glass', '8f9a92'), a+.1, b-.1, lo+.97, hi-.15, d+.02, .07)
    elif rizos:
        m, v = (a+b)/2, hi-.5
        for y0, y1 in ((lo+.95, hi-.13),):
            for s in (-.07, .07):
                f.box(NEGRO, m+s-.01, m+s+.01, y0, y1, d+.05, d+.065, f.near)
        p = f.at(a, 0, d+.066)[:2]
        r = (b-a-.24)/4
        k.dibujo(NEGRO, p, f.a, [[((b-a)/2+e*(r+r*(1-j*.07)*cos(pi*j*.25)), y+r*1.1*(1-j*.07)*sin(pi*j*.25)) for j in range(9)] for e in (1, -1) for y in (v, lo+1.22)], .018)
    f.box(M('b9a46a'), b-.07, b-.04, lo+.98, lo+1.1, d+.06, d+.1, f.near)


def par_blanco(ref, name, floor, sur):
    """w1272613860 and w301268659: a white pair with olive joinery and moulded slabs."""
    dy = .15 if sur else 0
    k = Casa(ref, name, floor, 10.7+(.05 if sur else 0), C('e9edf0'))
    f, W, gris = k.cara(276), k.wall, C('cdd1d2')
    L, y1, y2 = f.width, 3.95+dy*.3, 7.35+dy*.3
    crown = 3.0
    if sur:
        doors = [(.07*L, .50*L, 4), (.85*L-.75, .85*L+.75, 2)]
    else:
        doors = [(.385*L-.87, .385*L+.87, 2), (.77*L-.56, .77*L+.56, 2)]
    H = [(a, b, .1, crown, 0, C('55552f')) for a, b, _ in doors]
    f.pared(W, k.base, y1-.02, H, .26)
    s = 0
    for a, b, *_ in H+[(L, 0)]:
        f.box(gris, s, a-(.07 if a < L else 0), k.base, .48, -.02, .03)
        s = b+.07
    for (a, b, n), h in zip(doors, H):
        for p, q, v, w in ((a, a+.07, .1, crown), (b-.07, b, .1, crown), (a, b, crown-.08, crown)):
            f.box(OLIVA, p, q, v, w, -.26, -.14, f.near)
        f.box(C(shade(W[1], .95)), a-.1, b+.1, crown, crown+.08, 0, .05, f.near)
        w = (b-a-.14)/n
        for i in range(n):
            oliva_hoja(k, f, a+.07+i*w+.008, a+.07+(i+1)*w-.008, .12, crown-.09, sur and n == 4, n == 2 and b-a > 1.3)
        if not sur and n == 2 and b-a < 1.3:
            # Two slim bars per leaf with a pair of cross pieces
            for i in range(2):
                p = a+.07+i*w+.108
                q = p+w-.216
                for t in (.27, .73):
                    x = p+(q-p)*t
                    f.box(NEGRO, x-.007, x+.007, 1.09, crown-.24, -.2, -.186, f.near)
                for v in (1.35, crown-.52):
                    f.box(NEGRO, p-.02, q+.02, v, v+.016, -.202, -.184, f.near)
        f.umbral(a, b, .1, C('cfccc4'), .14)
    if sur:
        f.near.post(G('5c4532'), *[f.at(L*.56, 0, .12)[:2]]*2, k.floor+1.75, k.floor+2.35, .03, .17, 7)
        mata(*f.at(L*.56, 0, .14)[:2], k.floor+2.3, .2, 9)
        f.letrero(C('d4d8da'), L*.62, L*.62+.34, 1.75, 1.98)
        f.box(M('c3c7c8'), L*.715, L*.715+.11, 1.3, 1.75, 0, .04, f.near)
        f.bajante(.1, .1, k.height-.4, C('dfe3e5'), .05)
        f.lantern(L*.68, 2.5)
    else:
        f.lantern(L*.60, 2.45)
        f.box(C('f1f4f6'), 0, .22, k.base, k.height-.1, 0, .06)
    # First floor
    bays = [L*t for t in ((.2, .52, .84) if sur else (.30, .73))]
    if sur:
        V = [vano(x, 1.25, y1+.03, y1+2.6, False) for x in bays]
    else:
        V = [vano(x, 1.3, y1+.03, y1+2.8, True) for x in bays]
    f.pared(W, y1-.02, y2-.02, V, .24)
    for h in V:
        a, b, lo, sp, r = h[:5]
        f.casing(C('f4f6f7'), a, b, lo, sp, 0, .12, .035, r, sill=False)
        puerta(f, h, M('26282a'), .24, 'glazed', rayos=7)
        if sur:
            m = (a+b)/2
            k.dibujo(NEGRO, f.at(a, 0, -.12)[:2], f.a, [[((b-a)*t+.2*(1-j*.07)*cos(pi*j*.25+e), lo+v+.2*(1-j*.07)*sin(pi*j*.25+e)) for j in range(9)]
                                                       for t, e in ((.27, 0), (.73, pi)) for v in (.5, 1.3, 2.1)], .02)
            for i in range(7):
                x = a+(b-a)*i/6
                f.box(NEGRO, x-.008, x+.008, lo, sp, -.13, -.115, f.near)
    for x in ((bays[0]+bays[1])/2, *(((bays[1]+bays[2])/2,) if sur else ())):
        f.lantern(x, y1+1.75)
    def losa(y, depth):
        f.box(C('f1f4f6'), .1, L-.1, y-.14, y, 0, depth, k.core)
        f.moldura(C('f1f4f6'), y-.36, depth-.02, .1, L-.1, 0, .24)
    losa(y1, 1.0)
    k.baranda(HIERRO, [f.at(u, 0, d)[:2] for u, d in ((.14, .02), (.14, .93), (L-.14, .93), (L-.14, .02))], y1, 1.0, .115 if sur else .125, 'panza' if sur else 'encaje')
    # Second floor
    V = [vano(x, 1.2, y2+.03, y2+2.45, False) for x in bays]
    f.pared(W, y2-.02, k.height, V, .22)
    for h in V:
        f.casing(C('f4f6f7'), *h[:4], 0, .11, .03, sill=False)
        puerta(f, h, M('26282a'), .22, 'glazed', transom=.45)
    losa(y2, .8)
    k.baranda(HIERRO, [f.at(u, 0, d)[:2] for u, d in ((.14, .02), (.14, .73), (L-.14, .73), (L-.14, .02))], y2, .95, .13, 'liso')
    if sur:
        for i in range(11):
            x = .4+(L-.8)*i/10
            f.maceta(x, y2+.02, .62, G('a9593a'), .13, .22, 9, .4, 'c23a4a' if i % 2 else None)
        f.cortina(.3, L-.3, y2+.06, .74, ('6b9440', '4d7a33', '3c6230'), 1.35, 30)
        for x in (.2, L/2, L-.28):
            f.box(HIERRO, x, x+.06, y2, k.height-.35, .68, .74, f.near, True)
        top = .95
    else:
        f.maceta(L*.5, y2+.02, .5, leaf=10)
        top = .55
    dark = G('5d3329', 'teja')
    front = k.franja(f, 0, 7.2)
    k.tejado(dark, front, {276: top, 96: .05}, slope=.4, soffit=C('7c5f49'), fascia=C('4a2f28'), pares=.6)
    rest = k.shape.difference(front.buffer(.001, join_style='mitre')).buffer(0)
    rest = max(polygons(rest), key=lambda g: g.area)
    k.azotea(rest, k.height, .75, C('b3aba0'))
    if not sur:
        # White penthouse with a flat roof behind the street slope
        box = k.zona(f, (.7, -8.2), (L-.5, -8.2), (L-.5, -13.2), (.7, -13.2))
        k.prisma(C('f0f3f4'), box, k.height, k.height+2.7, k.core)
        k.prisma(C('dfe3e5'), k.zona(f, (.4, -7.9), (L-.2, -7.9), (L-.2, -13.5), (.4, -13.5)), k.height+2.7, k.height+2.9, k.core)
        g = k.viste(Front(k.mid, k.near, f.at(L-.5, 0, -8.2)[:2], f.at(.7, 0, -8.2)[:2], k.floor+k.height))
        g.floor = k.floor+k.height
        g.window(.6, 2.0, .9, 2.2, .03, .02, rows=1, cols=2, frame=NEGRO)
        g.window(2.7, 4.2, .15, 2.25, .03, .02, rows=1, cols=2, frame=NEGRO)
        p = f.at(1.1, 0, -7.6)
        k.near.post(G('a9593a'), p[:2], p[:2], k.floor+k.height+1.3, k.floor+k.height+1.9, .2, .28, 7)
        mata(p[0], p[1], k.floor+k.height+1.9, .5, 12)
    else:
        for u, d in ((1.3, -9), (2.6, -9)):
            k.equipo(*f.at(u, 0, d)[:2], k.height, f.a)
        k.tanque(*f.at(5.4, 0, -12.5)[:2], k.height)
        box = k.zona(f, (3.9, -7.9), (6.3, -7.9), (6.3, -10.4), (3.9, -10.4))
        k.prisma(C('e3e7e9'), box, k.height, k.height+2.3)
    # Patio walls
    for i, g in enumerate(k.edges):
        if i not in k.done and g.width > 4.9 and (abs(g.n[1]) > .9 and g.n[1] < 0 if not sur else g.n[0] > .9) and g.width < 8:
            k.done.add(i)
            v = {lo: [vano(g.width*t, .95, lo+1.0, lo+2.3, False) for t in (.28, .72)] for lo in (y1, y2)}
            g.pared(W, k.base, y1, (), .15)
            g.pared(W, y1, y2, v[y1], .15)
            g.pared(W, y2, k.height, v[y2], .15)
            for h in v[y1]+v[y2]:
                g.window(*h[:4], cols=2, rows=2, frame=C('6b6a3c'), sill=W)
            g.cooler(g.width*.45, y1+.3)
            g.bajante(.3, 0, k.height)
    k.ciegos(C('dfe2e2'))


# Calle 4a Este, west side --------------------------------------------------------
def rizada(k, f, h, verde, reveal, pie):
    """Two green leaves whose lights are filled from rail to rail with symmetrical black scrollwork."""
    a, b, lo, sp, r = h[:5]
    e, m = -reveal, (a+b)/2
    f.quad(verde, a, b, lo, sp, e)
    sol(f, h, e)
    f.box(verde, a, b, sp-.07, sp+.07, e, e+.1)
    for p, q in ((a, m-.008), (m+.008, b)):
        for s, t, v, w in ((p, p+.1, lo, sp-.07), (q-.1, q, lo, sp-.07), (p+.1, q-.1, lo, pie), (p+.1, q-.1, sp-.19, sp-.07)):
            f.box(verde, s, t, v, w, e, e+.07, f.near)
        if pie-lo > .6:
            f.box(C(shade(verde[1], 1.12)), p+.17, q-.17, lo+.16, pie-.14, e+.07, e+.09, f.near)
        p, q, top = p+.1, q-.1, sp-.19
        f.quad(('Glass', '7d8b88'), p, q, pie, top, e+.02)
        c, w = (q-p)/2, q-p
        n = max(1, round((top-pie)/.5))
        T = (top-pie)/n
        lines = [[(t, pie), (t, top)] for t in (.012, w-.012, c)]
        for i in range(n):
            y = pie+i*T
            lines.append([(0, y+.008), (w, y+.008)])
            # Palmette in the middle
            lines += [[(c, y+.05), (c+.43*w*cos(t), y+.05+.4*T*sin(t))] for t in (pi*.17, pi*.34, pi*.66, pi*.83)]
            lines.append([(c+.45*w*cos(pi*j/6), y+.05+.45*T*sin(pi*j/6)) for j in range(7)])
            # A pair of scrolls back to back above it
            for s in (1, -1):
                lines.append([(c+s*(.245*w+.225*w*(1-.075*j)*cos(pi*(1+j*.25))), y+.75*T+.235*T*(1-.075*j)*sin(pi*(1+j*.25))) for j in range(11)])
        k.dibujo(NEGRO, f.at(p, 0, e+.05)[:2], f.a, lines, .021)
    for x in (m-.06, m+.04):
        f.box(M('c9ccca'), x, x+.02, lo+1.0, lo+1.16, e+.07, e+.1, f.near)


def casa_corbeles():
    """w301268829: green dado, arched doors, balcony on five painted corbels."""
    k = Casa('w301268829', 'Casa de las ménsulas verdes', 12.45, 8.05, C('ecd3b0'), retira('w301268829', 96))
    f, W, verde, trim, osc = k.cara(96), k.wall, C('1f7a55'), C('3f8f80'), C('3d7565')
    L, y = f.width, 4.5
    u = [L*.19, L*.53, L*.86]
    w = [1.45, 1.5, 1.85]
    st = [.2, .22, .36]
    H = [vano(x, b, f.cota(x)+s, 3.78 if b < 1.8 else 3.9, True, C('1c4a3a')) for x, b, s in zip(u, w, st)]
    f.pared(W, k.base, y-.02, H, .28, jamb=trim)
    s = 0
    for h in H+[(L+.04, 0)]:
        f.box(C('4f9d8a'), s, h[0]-.25, k.base, 1.2, -.02, .05)
        # Rough cast: an uneven skin of small facets in two close tones under a smooth lip
        u0, u1 = s+.02, h[0]-.27
        if u1-u0 > .2:
            n, m = max(2, round((u1-u0)/.08)), 19
            foot = [f.cota(u0+(u1-u0)*i/n)-.35 for i in range(n+1)]
            rel = [[(u0+(u1-u0)*i/n+(rng.uniform(-.03, .03) if 0 < i < n else 0), foot[i]+(1.13-foot[i])*(j+(rng.uniform(-.28, .28) if 0 < j < m else 0))/m,
                     .052 if i in (0, n) or j in (0, m) else rng.uniform(.054, .08)) for j in range(m+1)] for i in range(n+1)]
            for i in range(n):
                for j in range(m):
                    a, b, c, e = rel[i+1][j], rel[i][j], rel[i][j+1], rel[i+1][j+1]
                    for tri in ((a, b, c), (a, c, e)) if (i+j) % 2 else ((a, b, e), (b, c, e)):
                        f.near.face(C(('4f9d8a', '4c9986')[rng.randrange(2)]), *[f.at(*z) for z in tri])
        f.box(C('57a592'), s, h[0]-.25, 1.14, 1.2, .05, .085, f.near)
        s = h[1]+.25
    for i, h in enumerate(H):
        a, b, lo, sp, r = h[:5]
        f.casing(trim, a, b, k.base, sp, 0, .25, .06, r, sill=False, n=12)
        if i == 2:
            puerta(f, h, verde, .26, 'louvre')
            f.box(C('20302c'), a+.25, b-.25, sp+.12, sp+.66, -.2, -.1, f.near)
        else:
            rizada(k, f, h, verde, .26, lo+(.3 if i else .95))
        base = min(f.cota(a), f.cota(b))-.25
        # The upper step stands in front of the damp band, down to the lower one
        f.box(C('a9a498'), a-.06, b+.06, base-.4, lo+.012, -.28, .11)
        f.box(C('a9a498'), a-.06, b+.06, base-.4, lo-.17, .11, .36)
    f.lantern(L*.36, 2.55)
    f.lantern(L*.69, 2.55)
    pier = (H[1][1]+H[2][0])/2
    f.letrero(C('23282a'), pier-.3, pier+.3, 1.72, 2.08)
    f.letrero(C('8a6a48'), .35, .7, 1.7, 1.95)
    f.box(M('c3c7c8'), L*.33, L*.33+.1, 1.35, 1.6, 0, .04, f.near)
    # Balcony
    f.box(C('efe2c8'), .15, L-.15, y-.16, y, 0, 1.0, k.core)
    f.moldura(C('efe2c8'), y-.34, 1.04, .15, L-.15, .6, .2)
    for i in range(5):
        f.mensula(.55+(L-1.1)*i/4, y-.16, 1.0, .34, .62, osc)
    k.baranda(C('e2ded4'), [f.at(a, 0, d)[:2] for a, d in ((.2, .02), (.2, .95), (L-.2, .95), (L-.2, .02))], y, .98, .125, 'encaje', C('7a4a30'))
    V = [vano(x, 1.4, y+.03, y+2.95, True, C('1c4a3a')) for x in u]
    f.pared(W, y-.02, k.height, V, .24, jamb=trim)
    for h in V:
        f.casing(trim, h[0], h[1], h[2], h[3], 0, .16, .05, h[4], sill=False)
        puerta(f, h, verde, .22, 'louvre', rayos=7)
    for i in range(8):
        x = .8+(L-1.6)*i/7
        f.maceta(x, y+.45, 1.08, G('b0603c'), .15, .26, 11, .45)
        f.cortina(x-.13, x+.13, y+.72, 1.08, ('6b9440', '4d7a33', '3c6230'), 1.15, 4)
        p = f.at(x, 0, 1.08)[:2]
        k.dibujo(HIERRO, shift(p, f.a, -.16), f.a, [[(0, y+.52), (.32, y+.52)]], .03)
    f.letrero(C('e9edf2'), L-1.35, L-.35, y+.35, y+.95, .98, C('2f5fa0'))
    f.bajante(L-.12, -.6, k.height-.5, C('eae6dc'), .06)
    for x in (L*.36, L*.70):
        f.lantern(x, y+1.7)
    f.sucio(C('458b7a'), 0, L-.21, .22, .09, capas=1)
    front = k.franja(f, 0, 10.5)
    k.tejado(G('7d3d30', 'teja'), front, {96: 1.2, 276: .05}, slope=.42, soffit=C('b5683a'), fascia=C('7d4526'), pares=.55)
    rest = max(polygons(k.shape.difference(front.buffer(.001, join_style='mitre')).buffer(0)), key=lambda g: g.area)
    hueco = k.zona(f, (2.6, -12.6), (L-2.2, -12.6), (L-2.2, -18.6), (2.6, -18.6))
    k.azotea(rest.difference(hueco), k.height, .7, C('a89f92'))
    k.patio(hueco, k.height, [4.5], C('ead8bc'), C('3f8f80'), baranda=C('3d7565'), piso=G('9a6a52', 'brick'))
    for v in (1.2, 2.5):
        k.equipo(*f.at(v, 0, -21.5)[:2], k.height, f.a)
    k.tanque(*f.at(L-2.2, 0, -21.6)[:2], k.height)
    k.ciegos(C('e0cfb4'), lluvia=False)


# Calle 3a Este --------------------------------------------------------------------
def casa_arze():
    """w1272613858: restored corner house, two wrap-round balconies, tiled hip roof, dormer."""
    k = Casa('w1272613858', 'Casa Arze', 10.85, 12.3, C('e4e0d8'))
    W, marron, e, s = k.wall, C('6b4a3c'), k.cara(95), k.cara(185)
    y1, y2 = 4.3, 8.3
    L = e.width
    bays = [L*t for t in (.15, .33, .54, .71, .88)]
    sb = [s.width*t for t in (.2, .48, .76)]
    for f, us in ((e, bays), (s, sb)):
        H = []
        for i, x in enumerate(us):
            lo = f.cota(x)+.1
            H.append(vano(x, 1.4, lo, 3.85, not (f is e and i == 2), C('4a352c')))
        f.pared(W, k.base, y1-.02, H, .3)
        for i, h in enumerate(H):
            a, b, lo, sp, r = h[:5]
            f.casing(C('cfc9be'), a, b, lo, sp, 0, .13, .03, r, sill=False, n=12)
            if r:
                puerta(f, h, C('4f382e'), .28, 'glazed')
            else:
                puerta(f, h, C('4f382e'), .28, 'panel', transom=.55)
            f.umbral(a, b, lo, C('a39f96'), .1)
        f.box(C('d3cec4'), 0, f.width, k.base, .32, -.02, .025)
        f.sucio(C('cbc6bc'), 0, f.width, .2, .027, capas=1)
        ups = us if f is e else [s.width*t for t in (.13, .37, .61, .85)]
        for lo, hi in ((y1, y2), (y2, k.height)):
            V = [vano(x, 1.2, lo+.03, lo+2.8, False, marron) for x in ups]
            f.pared(W, lo-.02, hi-.02 if hi < 12 else hi, V, .2)
            for h in V:
                f.door(h[0], h[1], h[2], h[3], 0, .2, marron, 2, 'panel', .42, ('Glass', '2b211d'))
                f.casing(C('d8d3c8'), *h[:4], 0, .09, .02, sill=False)
            for x in ((ups[i]+ups[i+1])/2 for i in range(0, len(ups)-1, 2)):
                f.lantern(x, lo+2.0)
    # Balconies run round the corner. Right end of the south front is the corner, left end of the east one.
    def vuelta(t, o0=0, o1=0):
        c = s.at(s.width, 0, t)[:2]
        corner = (c[0]+e.n[0]*t, c[1]+e.n[1]*t)
        return [s.at(.15, 0, o0)[:2], s.at(.15, 0, t)[:2], corner, e.at(L-.15, 0, t)[:2], e.at(L-.15, 0, o1)[:2]]
    for y in (y1, y2):
        ring = vuelta(1.0)+[s.at(s.width, 0, 0)[:2]]
        k.prisma(C('a8a39a'), Polygon(ring), y-.13, y, k.core)
        k.prisma(C('55504b'), Polygon(vuelta(1.03, .95, .95)+vuelta(.95, .95, .95)[1:4][::-1]).buffer(0), y-.15, y+.015)
        k.baranda(C('b9b5ac'), vuelta(.94, .03, .03), y, 1.0, .14, 'liso', C('4a4540'), .014)
        for f, n in ((e, 7), (s, 4)):
            for i in range(n):
                x = .45+(f.width-.9)*i/(n-1)
                f.perfil(W, x-.1, x+.1, [(0, y-.55), (.16, y-.5), (.4, y-.3), (.82, y-.22), (.82, y-.13), (0, y-.13)])
        # Blue cloth on the rail at the west end, on both tiers
        s.box(C('2f4f8f'), .2, 3.1, y+.1, y+.95, .99, 1.01, s.near, True)
        # Tables, chairs and pots
        for x in (4.6, 8.4, 11.2):
            m = e.at(x, y, .5)
            k.near.post(C('4a4540'), m[:2], m[:2], m[2], m[2]+.7, .03, .03, 5)
            k.near.post(C('5c5048'), m[:2], m[:2], m[2]+.7, m[2]+.74, .28, .28, 8)
            for t in (-.55, .55):
                e.box(C('4a4540'), x+t-.2, x+t+.2, y+.4, y+.45, .3, .7, k.near, True)
                e.box(C('4a4540'), x+t-.2, x+t+.2, y+.45, y+.9, .3, .34, k.near, True)
                for p in (-.19, .16):
                    for q in (.31, .66):
                        e.box(C('4a4540'), x+t+p, x+t+p+.03, y, y+.4, q, q+.03, k.near, True)
        for x in (1.0, 13.6, 14.3):
            e.maceta(x, y, .7, C('8c8780'), .2, .36, 14)
    roof = G('c07a5e', 'teja')
    top = k.tejado(roof, k.shape, {95: 1.25, 185: 1.25, 275: .04}, slope=.42, soffit=C('aaa69e'), fascia=C('eeeae2'), pares=0)
    # White-framed dormer over the north bays
    yd = k.height+1.1*.42
    g = k.viste(Front(k.mid, k.near, e.at(L*.86, 0, -1.1)[:2], e.at(L*.70, 0, -1.1)[:2], k.floor))
    w = g.width
    g.quad(C('efece4'), 0, w, yd-.3, yd+1.35, 0, k.core)
    for i in range(3):
        a = .2+(w-.4)*i/3
        g.quad(VIDRIO, a+.07, a+(w-.4)/3-.07, yd+.2, yd+1.1, .02)
        g.box(C('f6f4ee'), a, a+.07, yd+.1, yd+1.2, 0, .05, k.near)
    for v in (.1, 1.13):
        g.box(C('f6f4ee'), .15, w-.15, yd+v, yd+v+.07, 0, .05, k.near)
    for x, t in ((0, 1), (w, -1)):
        pts = [g.at(x, yd-.3, 0), g.at(x, yd+1.35, 0), g.at(x, yd+1.35, -3.3)]
        k.core.face(C('e9e5dc'), *(pts if t > 0 else pts[::-1]))
    techo = [(w+.15, yd+1.3, .25), (-.15, yd+1.3, .25), (-.15, yd+1.5, -3.5), (w+.15, yd+1.5, -3.5)]
    k.core.face(roof, *[g.at(*q) for q in techo], uv=[(w+.3, 0), (0, 0), (0, 3.76), (w+.3, 3.76)])
    k.mid.face(C('aaa69e'), *[g.at(x, v-.1, d) for x, v, d in techo[::-1]])
    for x in (-.15, w+.15):
        edge = [g.at(x, v, d) for v, d in ((yd+1.16, .25), (yd+1.36, -3.5), (yd+1.5, -3.5), (yd+1.3, .25))]
        k.mid.face(C('f6f4ee'), *(edge if x > 0 else edge[::-1]))
    k.mid.face(C('f6f4ee'), *[g.at(x, v, .25) for x, v in ((w+.15, yd+1.16, ), (-.15, yd+1.16), (-.15, yd+1.3), (w+.15, yd+1.3))])
    # Cross roof behind the ridge (depth inferred): white gable to the street, side walls down to the main slope
    c, r, d0, d1 = L*.52, 3.9, -5.85, -9.45
    eave, peak, low = top-.75, top+1.25, top-2.5
    blanco, g = C('e9e7e2'), (peak-eave)/r
    gable = [(c+r, low), (c-r, low), (c-r, eave), (c, peak), (c+r, eave)]
    k.core.face(blanco, *[e.at(u, v, d0) for u, v in gable])
    k.core.face(blanco, *[e.at(u, v, d1) for u, v in gable[::-1]])
    for u, sg in ((c-r, 1), (c+r, -1)):
        pts = [e.at(u, low, d1), e.at(u, low, d0), e.at(u, eave, d0), e.at(u, eave, d1)]
        k.core.face(blanco, *(pts if sg < 0 else pts[::-1]))
        # Tiled slope with a small eave over the side wall
        o, z = u-sg*.3, .07
        run = (r+.3)*hypot(1, g)
        sl = [(o, eave-.3*g+z, d0-.12, (0, 0)), (c, peak+z, d0-.12, (0, run)), (c, peak+z, d1-.15, (d0-d1, run)), (o, eave-.3*g+z, d1-.15, (d0-d1, 0))]
        sl = sl if sg < 0 else sl[::-1]
        k.core.face(roof, *[e.at(*q[:3]) for q in sl], uv=[q[3] for q in sl])
        k.mid.face(C('aaa69e'), *[e.at(a, v-.08, d) for a, v, d, _ in sl[::-1]])
        edge = [e.at(o, eave-.3*g+z+t, d) for t, d in ((-.1, d1-.15), (-.1, d0-.12), (0, d0-.12), (0, d1-.15))]
        k.mid.face(C('eeeae2'), *(edge if sg < 0 else edge[::-1]))
        # Grey coping on both gables, as a closed strip
        for p, q in ((d0+.06, d0-.14), (d1+.14, d1-.17)):
            a, b = (o, eave-.3*g), (c, peak)
            if sg < 0:
                a, b = b, a
            quad = [[e.at(x, v+t, d) for x, v in (b, a)] for t, d in ((-.06, p), (.17, p), (.17, q), (-.06, q))]
            for i in range(4):
                (s1, t1), (s2, t2) = quad[i-1], quad[i]
                k.mid.face(C('8f8e8a'), s1, t1, t2, s2)
    k.near.tube(C('b06d54'), [e.at(c, peak+.09, d0-.14), e.at(c, peak+.09, d1+.14)], .1, 6)
    k.ciegos(C('dad6cd'))


def casa_sillares():
    """w1272613857: pink stone arches with imposts, plain wall to the north, ruined balconies made good."""
    k = Casa('w1272613857', 'Casa de los arcos de piedra', 10.35, 12.2, C('e0ddd6'))
    f, W, rosa = k.cara(95), k.wall, C('a8837c')
    L, y1, y2 = f.width, 4.75, 8.6
    u = [L*t for t in (.14, .42, .70)]
    H = []
    for i, x in enumerate(u):
        H.append(vano(x, 1.45, f.cota(x)+.1 if i == 0 else 1.05, 3.95, True, C('5a4436')))
    f.pared(W, k.base, y1-.02, H, .32, jamb=rosa, n=14)
    s = 0
    for a, b, *_ in H+[(L+.3, 0)]:
        if a-.28 > s:
            f.box(C('8d6a66'), s, a-.28, k.base, 1.0, -.02, .05)
            for _ in range(int((a-s)*9)):
                x, v = rng.uniform(s, max(s+.01, a-.4)), rng.uniform(.05, .92)
                f.near.face(C(shade('8d6a66', rng.choice((.85, 1.1, 1.2)))), f.at(x+.1, v, .053), f.at(x, v+.01, .053), f.at(x+.01, v+.08, .068), f.at(x+.09, v+.07, .068))
        s = b+.28
    for a, b, *_ in H[1:]:
        f.box(C('b9a59c'), a-.01, b+.01, k.base, 1.0, -.1, .03)
    for i, h in enumerate(H):
        a, b, lo, sp, r = h[:5]
        for p, q in ((a-.28, a), (b, b+.28)):
            f.box(rosa, p, q, k.base, sp-.06, -.02, .08)
            f.box(C('ece9e0'), p-.05, q+.05, sp-.06, sp+.02, 0, .15)
            f.box(C('ece9e0'), p-.02, q+.02, sp-.16, sp-.06, 0, .12, f.near)
        # Trim and wall share one arc, so no pale wall shows inside the ring
        f.casing(rosa, a, b, sp, sp, 0, .28, .08, r, sill=False, n=14)
        outer = [arc(a-t, b+t, sp, r+t, 14) for t in (.24, .33)]
        for p, q, v, w in zip(outer[0], outer[0][1:], outer[1][1:], outer[1]):
            f.part.face(C('bb9a90'), *[f.at(*z, .12) for z in (q, p, w, v)])
        sol(f, h, -.3, rays=11)
        if i == 0:
            f.door(a, b, lo, sp, 0, .3, C('5d4331'), 2, 'panel')
            reja(f, a, b, lo, sp, NEGRO, .0, .15)
            f.umbral(a, b, lo, C('a39b92'), .12)
        else:
            f.box(rosa, a-.02, b+.02, 1.0, 1.06, -.3, .1)
            f.door(a, b, lo, sp, 0, .3, C('5d4331'), 2, 'louvre')
            k.baranda(NEGRO, [f.at(x, 0, .02)[:2] for x in (a, b)], lo+.02, .95, .13)
    f.letrero(C('d9b43c'), L*.855, L*.855+.3, 1.9, 2.25)
    f.letrero(C('d9b43c'), L*.855, L*.855+.3, 2.32, 2.6)
    for lo, hi in ((y1, y2), (y2, k.height)):
        V = [vano(x, 1.25, lo+.03, lo+2.7, False, C('4f392c')) for x in u]
        f.pared(W, lo-.02, hi-(.02 if hi < 12 else 0), V, .24)
        for h in V:
            f.casing(C('cbb8ae'), *h[:4], 0, .13, .04, sill=False)
            f.door(h[0], h[1], h[2], h[3], 0, .24, C('5d4331'), 2, 'louvre' if lo < 6 else 'glazed', .4)
        dep = 1.05 if lo < 6 else .95
        f.box(C('b5b0a6'), .15, L-.15, lo-.16, lo, 0, dep, k.core)
        f.box(C('a39e94'), .13, L-.13, lo-.2, lo-.02, dep-.02, dep+.05)
        for i in range(7):
            x = .4+(L-.8)*i/6
            f.perfil(C('b9b3a8'), x-.12, x+.12, [(0, lo-.62), (.14, lo-.58), (dep*.9, lo-.3), (dep*.9, lo-.16), (0, lo-.16)])
        k.baranda(C('4a2f28') if lo < 6 else NEGRO, [f.at(a, 0, d)[:2] for a, d in ((.2, .02), (.2, dep-.05), (L-.2, dep-.05), (L-.2, .02))], lo, .98, .14, 'encaje' if lo < 6 else 'liso')
        f.chorreos(C('b0aba1'), .2, L-.2, lo-.2, 1.4, 9, .22)
        for _ in range(4):
            f.mancha(C('cdc8be'), rng.uniform(.5, L-.5), lo-rng.uniform(.9, 1.8), .35, .25)
    f.mancha(C('77716a'), L*.9, 4.1, .3, .18)
    f.mancha(C('7c766e'), L*.97, 3.7, .2, .35)
    f.maceta(L*.28, y1, .7, leaf=12)
    f.maceta(L*.56, y2, .6, leaf=12)
    f.sucio(C('6f5552'), 0, L, .3, .056)
    k.tejado(G('5b4038', 'teja'), k.shape, {95: 1.2, 275: .05}, slope=.38, soffit=C('5a463a'), fascia=C('3a2d27'), pares=.6)
    k.ciegos(C('d2cec5'))


def edificio_moderno():
    """w301268770: grooved ground floor, rounded balcony, iron gate at the top of red steps."""
    k = Casa('w301268770', 'Edificio de Calle 3a', 9.75, 12.3, C('ece8dc'))
    f, W, teal, rojo = k.cara(95), k.wall, C('3f7f78'), C('8a3f33')
    L, y1, y2 = f.width, 5.3, 8.8
    groups = [(.075, .15), (.22, .345), (.41, .47), (.775, .83), (.855, .93), (.948, .985)]
    c = L*.626
    ow, piso = .675, .62
    H = [(L*a, L*b, 1.8, 4.2, 0) for a, b in groups]
    door = (c-.975, c+.975, f.cota(c)+.02, 4.42, 0, rojo)
    f.pared(W, k.base, y1-.02, H+[door], .22)
    # Shallow grooves between the openings
    for i in range(1, 12):
        y = .55+i*.38
        u = 0
        if y > y1-.3:
            break
        for h in sorted(H+[door])+[(L, 0, 0, 9)]:
            if h[2] < y < h[3]+.05:
                if h[0]-u > .1:
                    f.quad(C('c9c4b6'), u, h[0], y-.014, y+.014, .004, f.near)
                u = h[1]
            elif h[0] == L:
                f.quad(C('c9c4b6'), u, L, y-.014, y+.014, .004, f.near)
    f.box(C('e2ddd0'), 0, door[0], k.base, 1.05, -.02, .05)
    f.box(C('e2ddd0'), door[1], L, k.base, 1.05, -.02, .05)
    for i, h in enumerate(H):
        a, b, lo, hi, _ = h
        f.box(C('f3f0e6'), a-.12, b+.12, lo-.14, lo, -.2, .12)
        f.casing(C('f3f0e6'), a, b, lo, hi, 0, .09, .03, sill=False)
        if i < 3:
            tono = (C('b5563c'), C('8c9148'), C('b5563c'))[i]
            f.box(C('7a3a2c'), a, b, lo, hi, -.2, -.14)
            f.quad(C('e8e6df'), a+.05, b-.05, lo+.05, hi-.05, -.135, f.near)
            f.quad(tono, a+.05, b-.05, hi-(.75 if i == 1 else .4), hi-.05, -.13, f.near)
            if i == 1:
                f.quad(HUECO, a+.2, b-.2, lo+.2, lo+.75, -.13, f.near)
        else:
            # The window fills the foot of a tall sunk panel
            f.quad(C('e4dfd1'), a, b, lo+1.45, hi, -.13)
            f.box(C('f3f0e6'), a, b, lo+1.4, lo+1.5, -.22, -.08)
            hi = lo+1.4
            f.window(a, b, lo, hi, cols=2, rows=2, frame=C('dcd8cc'))
            # Geometric grille in two tiers: close lozenges, and in the wide bay a lattice between two scrolled side bands
            p, w = f.at(a, 0, .05)[:2], b-a
            mid, lines = (lo+hi)/2, []
            for g0, g1 in ((lo+.015, mid-.015), (mid+.015, hi-.015)):
                if w < .9:
                    c0 = max(2, round(w/.2))
                    lines += malla(0, w, g0, g1, w/c0, (g1-g0)/3)
                    lines += [[(w*j/c0+.05*cos(pi*q/2), g0+(g1-g0)*(i2+.5)/3+.05*sin(pi*q/2)) for q in range(5)] for j in range(1, c0) for i2 in range(3)]
                else:
                    o = .19
                    lines += malla(o, w-o, g0, g1, .135, .135)
                    for x, sg in ((o, -1), (w-o, 1)):
                        lines.append([(x, g0), (x, g1)])
                        for v0, t in ((g0+.11, -1), (g1-.11, 1)):
                            lines.append([(x+sg*(.095+.08*(1-.08*j)*cos(pi*(1+j*.28))), v0+t*.08*(1-.08*j)*sin(pi*(1+j*.28))) for j in range(8)])
            k.dibujo(teal, p, f.a, lines, .02)
            for x in (a, b-.03):
                f.box(teal, x, x+.03, lo-.03, hi+.03, .03, .06, f.near, True)
            for y in (lo, (lo+hi)/2, hi):
                f.box(teal, a-.05, b+.05, y-.015, y+.015, .03, .06, f.near, True)
    # Door recess: steps, rounded inner arch, scroll gate
    lo = door[2]
    n = 4
    for i in range(n):
        f.box(rojo, door[0], door[1], lo-.3, lo+(piso-lo)*(i+1)/n, -1.5+.0, .1-.28*i)
    f.quad(C('e0dbcd'), door[0], door[0]+.3, piso, 4.42, -.2)
    f.quad(C('e0dbcd'), door[1]-.3, door[1], piso, 4.42, -.2)
    a, b, sp = c-ow, c+ow, 4.1-ow
    for p, q in zip(arc(a, b, sp, ow, 12), arc(a, b, sp, ow, 12)[1:]):
        f.part.face(C('e0dbcd'), *[f.at(x, y, -.2) for x, y in ((q[0], q[1]), (p[0], p[1]), (p[0], 4.42), (q[0], 4.42))])
    # Dark hall behind an open gate: two folded leaves at the jambs and a scrolled overthrow
    f.fill(('Glass', '14181a'), a, b, piso, sp, ow, -.215)
    f.quad(('Glass', '2c3232'), c-.28, c+.3, piso, piso+2.0, -.212, f.near)
    f.quad(C('5f2f27'), a, b, piso, piso+.16, -.208, f.near)
    hierro = M('6f7f7b')
    p = f.at(c, 0, -.17)[:2]
    lines = []
    for s in (1, -1):
        for t in (.985, .66):
            lines.append([(s*ow*t, piso), (s*ow*t, sp-.02)])
        for v in range(4):
            y = piso+.1+(sp-piso-.2)*(v+.5)/4
            lines.append([(s*(ow*.82+.095*(1-.06*j)*cos(pi*(1+j*.25))), y+.25*(1-.06*j)*sin(pi*(1+j*.25))) for j in range(11)])
        lines.append([(s*(.33+.2*(1-.075*j)*cos(pi*j*.25)), sp+.24+.2*(1-.075*j)*sin(pi*j*.25)) for j in range(12)])
        lines.append([(s*(.14+.11*(1-.075*j)*cos(pi*(1-j*.25))), sp+.46+.11*(1-.075*j)*sin(pi*(1-j*.25))) for j in range(10)])
    lines += [[(-ow, sp+.0), (ow, sp+.0)], [(-ow, sp-.1), (ow, sp-.1)], [((ow-.03)*cos(pi*j/12), sp+(ow-.03)*sin(pi*j/12)) for j in range(13)]]
    k.dibujo(hierro, p, f.a, lines, .024)
    f.letrero(C('b08a5c'), L*.50, L*.50+.33, 1.75, 2.7)
    f.letrero(C('e4e4e0'), L*.50, L*.50+.33, 2.75, 3.25)
    f.letrero(C('2a2a2c'), L*.718, L*.718+.42, 2.3, 2.55)
    f.letrero(C('dce4ec'), L*.718, L*.718+.42, 1.95, 2.22)
    # First balcony with round ends, and two separate ones above
    def redondo(u0, u1, d, r=.55, m=5):
        t = [pi/2*i/m for i in range(m+1)]
        return [(u0, 0)]+[(u0+r-r*cos(x), d-r+r*sin(x)) for x in t]+[(u1-r+r*sin(x), d-r+r*cos(x)) for x in t]+[(u1, 0)]
    for y, tramos in ((y1, ((.15, L-.15),)), (y2, ((.7, 5.6), (L-5.5, L-.6)))):
        dep = 1.15 if y == y1 else 1.0
        for u0, u1 in tramos:
            line = redondo(u0, u1, dep)
            k.prisma(C('f0ede3'), Polygon([f.at(a, 0, d)[:2] for a, d in line]), y-.18, y, k.core)
            path = [f.at(a, 0, d)[:2] for a, d in redondo(u0+.06, u1-.06, dep-.06)]
            k.baranda(NEGRO, path, y+.16, .74, .115, 'liso')
            for p, q in zip(path, path[1:]):
                k.liston(C('f0ede3'), p, q, y, y+.18, .12, k.mid)
                k.liston(C('f0ede3'), p, q, y+.9, y+1.0, .12, k.mid)
            n = max(2, round((u1-u0)/2.4))
            for i in range(n+1):
                x = u0+.55+(u1-u0-1.1)*i/n
                f.box(C('f0ede3'), x-.11, x+.11, y, y+1.02, dep-.18, dep, None, True)
            for x in ((u0+.9, (u0+u1)/2, u1-.9) if y == y1 else (u0+.8, u1-.8)):
                f.perfil(C('ece8dc'), x-.16, x+.16, [(0, y-.7), (.25, y-.7), (.25, y-.52), (.55, y-.52), (.55, y-.35), (.85, y-.35), (.85, y-.18), (0, y-.18)])
    for i in range(6):
        # Globes hang on short rods from the soffit, clear of the window heads, with one slack cable between them
        p = f.at(1.0+(L-2)*i/5, y1-.62, .95)
        globo(k.near, ('Glass', 'cfe3d6'), p, .16, 18, 11)
        k.near.post(M('5b5f5e'), p[:2], p[:2], p[2]+.13, p[2]+.45, .012, .012, 5)
        k.near.post(M('5b5f5e'), p[:2], p[:2], p[2]+.13, p[2]+.19, .04, .04, 6)
        if i:
            u = 1.0+(L-2)*(i-1)/5
            k.near.tube(M('5b5f5e'), [f.at(u+(L-2)/5*t, y1-.2-.24*t*(1-t), .95) for t in (0, .25, .5, .75, 1)], .008, 3)
    for lo, hi in ((y1, y2), (y2, k.height)):
        V = [(L*a, L*b, lo+(.03 if t else .95), lo+2.55, 0) for a, b, t in ((.08, .17, 0), (.22, .34, 1), (.40, .48, 0), (.56, .64, 0), (.70, .82, 1), (.87, .95, 0))]
        f.pared(W, lo-.02, hi-(.02 if hi < 12 else 0), V, .2)
        for h, t in zip(V, (0, 1, 0, 0, 1, 0)):
            if t:
                f.door(h[0], h[1], h[2], h[3], 0, .2, C('4a4a44'), 2, 'glazed', .45)
            else:
                f.window(h[0], h[1], h[2], h[2]+.75, cols=2, rows=1, frame=C('3c3c38'))
                f.louvres(h[0], h[1], h[2]+.78, h[3], 0, .16, ('Glass', '8a9694'), .12)
                f.box(C('f3f0e6'), h[0]-.08, h[1]+.08, h[2]-.1, h[2], -.15, .08)
        f.box(C('f3f0e6'), 0, L, lo+2.62, lo+2.72, 0, .07)
    f.cooler(L*.50, y2+.35)
    f.chorreos(C('cfcabc'), .3, L-.3, y1-.2, 1.1, 8, .2)
    for x in (2.0, 3.4, 11.4):
        f.maceta(x, y1+.02, .7, leaf=11, hang=.3)
    f.plants(8.3, 9.6, y2+.5, .95, rng, drop=.8, density=14)
    # Patio sides
    for g in (k.cara(275, 7.5), k.cara(5, 9.3)):
        for lo, hi in ((k.base, y1), (y1, y2), (y2, k.height)):
            s = max(lo, 0)+1.0
            V = [(g.width*t-.6, g.width*t+.6, s, s+1.25, 0) for t in (.25, .7)]
            g.pared(C('ddd8ca'), lo, hi, V, .15)
            for h in V:
                g.louvres(h[0], h[1], h[2], h[3], 0, .12, ('Glass', '8a9694'))
        g.cooler(g.width*.45, y1+1)
        g.cooler(g.width*.45, y2+.9)
        g.bajante(g.width*.5-.5, 0, k.height-.2)
        g.sucio(C('b3ae9f'), 0, g.width, .6)
    k.tejado(G('5e4238', 'teja'), k.shape, {95: 1.15, 275: .5, 4.5: .05, 185: .05}, slope=.36, soffit=C('4a382f'), fascia=C('33271f'), pares=.7)
    k.ciegos(C('d9d4c6'))


def casas_mellizas():
    """w387441875: cream pair, white arch trims, black joinery and two timber balconies."""
    k = Casa('w387441875', 'Casas mellizas', 9.3, 8.75, C('f5e6c4'))
    f, W, baja, neg = k.cara(94), k.wall, C('ecdbb6'), C('2b2422')
    L, y = f.width, 5.0
    bays = [(.075, 0), (.245, 1), (.415, 0), (.585, 0), (.755, 1), (.925, 0)]
    H = []
    for t, d in bays:
        x = L*t
        H.append(vano(x, 1.55 if d else 1.4, f.cota(x)+.06 if d else 1.6, 4.55, True, C('231d1b')))
    f.pared(W, k.base, y-.02, H, .28, jamb=C('f2f0e8'))
    s = 0
    for h in H+[(L+.2, 0)]:
        f.quad(baja, s, h[0]-.19, k.base, 2.7, .006, k.mid)
        s = h[1]+.19
    for (t, d), h in zip(bays, H):
        a, b, lo, sp, r = h[:5]
        f.casing(C('f2f0e8'), a, b, lo, sp, 0, .2, .06, r, sill=False, n=12)
        if d:
            puerta(f, h, neg, .28, 'glazed' if t < .5 else 'panel', rayos=11)
            f.umbral(a, b, lo, C('a39f96'), .1)
        else:
            f.quad(baja, a-.19, b+.19, k.base, 1.53, .006, k.mid)
            f.box(C('3a322e'), a-.27, b+.27, lo-.07, lo, -.25, .13)
            puerta(f, h, neg, .26, 'louvre' if t < .1 else 'glazed', rayos=11)
            k.baranda(NEGRO, [f.at(x, 0, .03)[:2] for x in (a-.02, b+.02)], lo+.02, 1.05, .12, 'encaje')
            m = (a+b)/2
            v = max(f.cota(m)+.2, .3)
            f.box(C('2b2422'), m-.5, m+.5, v, v+.34, -.02, .012, f.near)
            for i in range(9):
                f.box(M('57534e'), m-.46+i*.11, m-.44+i*.11, v+.03, v+.31, .012, .025, f.near)
    V = [vano(L*t, 1.25, y+.03, y+2.7, False, C('231d1b')) for t, _ in bays]
    f.pared(W, y-.02, k.height, V, .22)
    for h in V:
        f.casing(C('f2f0e8'), *h[:4], 0, .14, .04, sill=False)
        f.door(h[0], h[1], h[2], h[3], 0, .22, neg, 2, 'louvre')
    for p, q in ((.3, L*.5-.12), (L*.5+.12, L-.3)):
        k.balcon(f, p, q, y, 1.05, C('4a382c'), .1, C('33271f'), NEGRO, 'encaje', 1.0, .125)
        for i in range(6):
            x = p+.1+(q-p-.25)*i/5
            f.rizo(x, y-.1, 1.0, .64, NEGRO)
            f.box(C('33271f'), x-.03, x+.07, y-.18, y-.1, 0, 1.0, f.near)
    f.box(C('e2d3ab'), L*.5-.03, L*.5+.03, k.base, k.height-.1, 0, .02)
    f.letrero(C('e6e8ea'), L*.245+1.15, L*.245+1.65, 1.75, 2.5)
    f.letrero(C('2c2a28'), L*.685, L*.685+.55, 1.9, 2.25)
    f.box(M('2b2c2e'), L*.81, L*.81+.2, 1.7, 2.1, 0, .06, f.near)
    f.box(M('c9ccca'), L*.81+.02, L*.81+.17, 1.3, 1.6, 0, .05, f.near)
    f.box(C('b02a34'), L*.868, L*.868+.03, 2.4, 4.3, .1, .62, f.near, True)
    f.box(NEGRO, L*.868, L*.868+.03, 4.3, 4.35, 0, .65, f.near, True)
    p = f.at(L*.69, 1.0, 0)
    k.near.tube(M('8a7a50'), [f.at(L*.715, .95, .0), f.at(L*.715, .95, .12)], .11, 8)
    # Vine at the north seam
    f.trepadora(L-.66, L-.16, 3.5, .02, 7)
    for x in (1.6, 5.0, 8.6, 14.5, 18.6, 21.4):
        f.maceta(x, y+.02, .8, leaf=10, hang=.2)
    trasera(k, k.cara(274), (5.0,), k.height, C('e8dfbe'), C('3a2f29'), C('3f3027'), slope=.42)
    k.ciegos(C('e2d5b6'))
    k.tejado(TEJAOSCURA, k.shape, {94: 1.2, 274: 1.0}, slope=.42, soffit=C('4a342a'), fascia=C('33241d'), pares=.55)


# Avenida Central ----------------------------------------------------------------------
def amarla():
    """w1174762550: carved surround, two arches, timber balcony on paired corbels. Restored state inferred."""
    k = Casa('w1174762550', 'Amarla', 12.12, 8.3, C('d8c298'))
    f, W, caoba = k.cara(185), k.wall, C('8a5a4a')
    L, y = f.width, 4.45
    a = vano(L*.20, 1.5, f.cota(L*.2)+.14, 3.2, False, C('3a2620'))
    b = vano(L*.48, 1.35, f.cota(L*.48)+.1, 3.6, True, C('3a2620'))
    c = vano(L*.80, 2.0, f.cota(L*.8)+.08, 3.75, True, C('3a2620'))
    f.pared(W, k.base, y-.02, (a, b, c), .32)
    f.box(C('b39a72'), 0, a[0]-.42, k.base, .55, -.02, .04)
    f.box(C('b39a72'), a[1]+.42, b[0]-.2, k.base, .55, -.02, .04)
    f.box(C('b39a72'), b[1]+.2, c[0]-.22, k.base, .55, -.02, .04)
    f.box(C('b39a72'), c[1]+.22, L, k.base, .55, -.02, .04)
    # Classical surround: fluted pilasters, capitals, entablature with bosses, spindle transom
    for s in (a[0]-.2, a[1]+.2):
        f.box(caoba, s-.24, s+.24, k.base, .62, 0, .22)
        f.box(C(shade(caoba[1], .85)), s-.19, s+.19, .1, .5, .22, .25, f.near)
        p = f.at(s, 0, .222)
        f.near.post(C('b0846c'), (p[0], p[1]), (p[0]+f.n[0]*.05, p[1]+f.n[1]*.05), p[2]+.28, p[2]+.34, .09, .09, 6)
        f.box(caoba, s-.17, s+.17, .62, 3.15, 0, .14)
        for i in range(4):
            f.box(C(shade(caoba[1], 1.2)), s-.14+i*.08, s-.105+i*.08, .75, 3.0, .14, .165, f.near)
        f.box(caoba, s-.21, s+.21, 3.05, 3.15, 0, .19)
        f.box(caoba, s-.24, s+.24, 3.15, 3.27, 0, .23)
    f.box(caoba, a[0]-.44, a[1]+.44, 3.27, 3.45, 0, .2)
    f.box(C(shade(caoba[1], 1.1)), a[0]-.44, a[1]+.44, 3.45, 3.8, 0, .16)
    f.perfil(caoba, a[0]-.56, a[1]+.56, [(0, 3.8), (.2, 3.8), (.24, 3.88), (.36, 3.95), (.36, 4.05), (0, 4.05)])
    for i in range(5):
        p = f.at(a[0]-.2+(a[1]-a[0]+.4)*i/4, 3.62, .16)
        f.near.tube(C('a06e5a'), [p, (p[0]+f.n[0]*.06, p[1]+f.n[1]*.06, p[2])], .09, 8)
    f.door(a[0], a[1], a[2], 2.55, 0, .32, C('4f3226'), 2, 'panel')
    f.quad(HUECO, a[0], a[1], 2.55, 3.2, -.3)
    f.box(caoba, a[0], a[1], 2.52, 2.62, -.3, -.12)
    for i in range(9):
        p = f.at(a[0]+.08+(a[1]-a[0]-.16)*i/8, 0, -.18)[:2]
        for q, r, s, t in ((2.62, 2.9, .02, .045), (2.9, 3.18, .045, .02)):
            f.near.post(caoba, p, p, k.floor+q, k.floor+r, s, t, 5, False)
    for h, w in ((b, .18), (c, .22)):
        f.casing(C('c9ac7c'), h[0], h[1], k.base, h[3], 0, w, .05, h[4], sill=False, n=12)
        puerta(f, h, C('5f3a2a'), .3, 'panel' if h is b else 'glazed')
    for h in (a, b, c):
        f.umbral(h[0], h[1], h[2], C('9f978a'), .14)
    # Two windows of old masonry left bare
    for x, v, ru, ry, m in ((L*.345, 1.7, .22, .75, PIEDRA), (L*.625, 2.55, .26, .48, LADRILLO), (L*.34, 2.9, .2, .35, LADRILLO)):
        if m == PIEDRA:
            f.desconchado(x-ru, x+ru, v-ry, v+ry, pieza=(.3, .15), tono='a08c70')
        else:
            f.mancha(m, x, v, ru, ry)
    f.lantern(L*.345, 3.2)
    f.letrero(C('3a3028'), L*.61, L*.61+.42, 1.45, 1.75)
    V = [vano(L*t, 1.25, y+.03, y+2.7, False, C('6f8f78')) for t in (.18, .5, .82)]
    f.pared(W, y-.02, k.height, V, .22)
    for i, h in enumerate(V):
        f.casing(C('efe6cf'), *h[:4], 0, .13, .04, sill=False)
        f.door(h[0], h[1], h[2], h[3], 0, .22, C('a9c2a6') if i != 1 else C('e9e6da'), 2, 'louvre', .4)
    k.balcon(f, .15, L-.15, y, 1.15, C('6b4a33'), .12, C('4f3626'), NEGRO, 'liso', 1.0, .12)
    for i in range(4):
        x = .75+(L-1.5)*i/3
        for s in (-.2, .2):
            f.mensula(x+s, y-.14, 1.05, .16, .55, C('d8c298'))
    for i in range(4):
        x = .2+(L-.45)*i/3
        f.box(NEGRO, x, x+.05, y, k.height-.45, 1.05, 1.1, None, True)
    for x in (1.2, 3.0, 5.9, 7.7):
        f.maceta(x, y+.02, .85, leaf=11, hang=.3)
    front = k.franja(f, 0, 9)
    k.tejado(TEJAOSCURA, front, {185: 1.35, 5: .05}, slope=.42, soffit=C('5a4232'), fascia=C('38291f'), pares=.55)
    # Behind: a court with galleries and a roof terrace with a pergola
    rest = max(polygons(k.shape.difference(front.buffer(.001, join_style='mitre')).buffer(0)), key=lambda g: g.area)
    hueco = k.zona(f, (1.6, -10.4), (6.6, -10.4), (6.6, -15.6), (1.6, -15.6))
    k.azotea(rest.difference(hueco), k.height, .9, G('a8614a', 'brick'), C('dcc9a4'))
    k.patio(hueco, k.height, [4.45], C('e2d3b0'), C('6f8f78'), baranda=C('3a2c22'), piso=G('a07a5e', 'brick'))
    for u in (2, 4.5, 7):
        for d in (-17.2, -21.4):
            p = f.at(u, 0, d)[:2]
            k.near.bar(C('5a4232'), p, f.a, .12, .12, k.floor+k.height, k.floor+k.height+2.4)
    for i in range(13):
        k.near.bar(C('6b4f3a'), f.at(4.5, 0, -17+-4.6*i/12)[:2], f.a, 5.8, .07, k.floor+k.height+2.5, k.floor+k.height+2.64)
    for d in (-17.2, -21.4):
        k.mid.bar(C('5a4232'), f.at(4.5, 0, d)[:2], f.a, 5.6, .1, k.floor+k.height+2.38, k.floor+k.height+2.5)
    k.equipo(*f.at(1.2, 0, -16.6)[:2], k.height, f.n)
    k.ciegos(C('cfbd98'))


def casa_rosada():
    """w301269022: terracotta wall, cream arches, two tiers of teal timber galleries, white pediments."""
    k = Casa('w301269022', 'Casa Rosada', 11.7, 12.0, C('c98a80'))
    f, barro, crema, teal = k.cara(185), C('b85c40'), C('d8c9a5'), C('4c7f74')
    L, y1, y2 = f.width, 4.4, 8.3
    u = [L*t for t in (.235, .515, .79)]
    H = [vano(x, 1.45, f.cota(x)+.1, 3.95, True, C('1c3530')) for x in u]
    f.pared(barro, k.base, y1-.02, H, .32, jamb=crema)
    for h in H:
        a, b, lo, sp, r = h[:5]
        base = f.cota((a+b)/2)
        f.casing(crema, a, b, k.base, sp, 0, .3, .08, r, sill=False, n=14)
        for p, q in ((a-.36, a-.02), (b+.02, b+.36)):
            f.box(C('cdbd98'), p, q, k.base, base+.85, 0, .15)
            f.box(C('e0d2b0'), p-.02, q+.02, sp-.08, sp+.06, 0, .13)
        f.box(C('e0d2b0'), (a+b)/2-.12, (a+b)/2+.12, sp+r-.02, sp+r+.36, 0, .15)
        puerta(f, h, C('24453c'), .32, 'panel', rayos=11)
        for s in (-.16, .16):
            f.near.tube(M('8a7a50'), [f.at((a+b)/2+s+.045*cos(pi*i/3), lo+1.15+.06*sin(pi*i/3), -.24) for i in range(7)], .009, 4)
        f.umbral(a, b, lo, C('b5a88c'), .2)
    for x, v, ru, ry in ((L*.37, 2.9, .2, .3), (L*.38, .7, .25, .3), (L*.655, 1.2, .2, .4), (L*.93, 2.6, .35, .5), (L*.05, 1.8, .2, .5), (L*.93, .6, .3, .3)):
        f.mancha(C(rng.choice(('c9835f', 'd8b48c', 'a9502f'))), x, v, ru, ry)
    f.letrero(C('dcd8cc'), L*.925, L*.925+.3, 1.75, 2.05)
    f.box(HUECO, L*.93, L*.93+.28, 1.2, 1.3, -.01, .014, f.near)
    f.sucio(C('8a4a36'), 0, L, .5)
    for lo, hi in ((y1, y2), (y2, k.height)):
        V = [vano(x, 1.15, lo+.03, lo+2.45, False, C('5f6f78')) for x in u]
        f.pared(k.wall, lo-.02, hi-(.02 if hi < 11.9 else 0), V, .2)
        for h in V:
            f.casing(C('efece4'), *h[:4], 0, .15, .05, sill=False, hood='pediment')
            f.door(h[0], h[1], h[2], h[3], 0, .2, C('74858e'), 2, 'louvre', .38)
        # Gallery: deck on joists, double moulded beam, square posts
        dep = 1.55
        f.box(C('7a6248'), .12, L-.12, lo-.1, lo, 0, dep, k.core)
        for i in range(round(L/.6)):
            x = .3+(L-.7)*i/(round(L/.6)-1)
            f.box(C('5f4a38'), x, x+.09, lo-.26, lo-.1, 0, dep-.1, f.near)
        f.box(teal, .1, L-.1, lo-.3, lo+.03, dep-.1, dep, None, True)
        f.box(C('5d9084'), .08, L-.08, lo-.06, lo+.05, dep, dep+.05, f.near)
        f.box(C('3f6d63'), .08, L-.08, lo-.32, lo-.25, dep, dep+.03, f.near)
        k.baranda(HIERRO, [f.at(a, 0, d)[:2] for a, d in ((.17, .02), (.17, dep-.07), (L-.17, dep-.07), (L-.17, .02))], lo, .98, .12, 'liso', poste=9)
        for i in range(4):
            x = .12+(L-.38)*i/3
            f.box(teal, x, x+.14, lo, hi-.3, dep-.14, dep, None, True)
            f.box(C('5d9084'), x-.03, x+.17, hi-.55, hi-.48, dep-.17, dep+.03, f.near, True)
            for s in ((1,) if not i else (-1,) if i == 3 else (1, -1)):
                c = x+.07
                f.near.tube(teal, [f.at(c, hi-.95, dep-.07), f.at(c+s*.14, hi-.62, dep-.07), f.at(c+s*.42, hi-.38, dep-.07)], .03, 4)
        f.box(teal, .1, L-.1, hi-.44, hi-.3, dep-.12, dep-.02, None, True)
    for x in (1.3, 2.2, 6.4, 8.4):
        f.maceta(x, y1, 1.2, leaf=12, hang=.2)
        f.maceta(x+.4, y2, 1.2, leaf=10, hang=.2)
    front = k.franja(f, 0, 10)
    k.tejado(TEJAVIEJA, front, {185: 1.9, 5: .05}, slope=.36, soffit=C('9a5a46'), fascia=teal, pares=.6)
    p = f.at(.5, 0, 1.5)
    mata(p[0], p[1], k.floor+k.height-.45, .55, 16)
    rest = max(polygons(k.shape.difference(front.buffer(.001, join_style='mitre')).buffer(0)), key=lambda g: g.area)
    hueco = k.zona(f, (2.4, -12), (7.2, -12), (7.2, -17.5), (2.4, -17.5))
    k.azotea(rest.difference(hueco), k.height, .6, C('a1988b'), C('c79a8e'))
    k.patio(hueco, k.height, [4.4, 8.3], C('d3a196'), C('4c7f74'), baranda=C('3f6d63'), piso=C('9c8a78'))
    g = k.cara(275, 5.0)
    for lo, hi in ((k.base, y1), (y1, y2), (y2, k.height)):
        s = max(lo, 0)+1
        V = [(g.width*t-.5, g.width*t+.5, s, s+1.3, 0) for t in (.28, .72)]
        g.pared(C('cf9a8e'), lo, hi, V, .15)
        for h in V:
            g.window(*h[:4], rows=2, frame=teal, sill=C('e5e0d2'))
    for u in (1.4, 2.7):
        k.equipo(*f.at(u, 0, -20.5)[:2], k.height, f.a)
    k.tanque(*f.at(6.8, 0, -21)[:2], k.height, C('4f6f94'))
    k.ciegos(C('c4988c'))


# Avenida B and Calle 5a -----------------------------------------------------------------
def casa_artesanias():
    """w301269026: corner house with a sheet canopy, blue dado and wrap-round white balcony."""
    k = Casa('w301269026', 'Casa de las artesanías', 13.35, 11.9, C('eceae6'))
    W, azul, wood, puertas = k.wall, C('4f7f95'), C('b0702f'), C('3f6f95')
    b, c = k.cara(5), k.cara(276)
    y1, y2 = 4.35, 8.2
    B = [(.13, 2.9, 'ancha'), (.31, 1.9, 'doble'), (.44, 1.5, 'doble'), (.57, 1.5, 'doble'), (.71, 1.4, 'tienda'), (.93, 1.8, 'tienda')]
    K = [(.25, 1.7, 'tienda'), (.60, 1.5, 'tienda')]
    telas = ('a84a5f', 'c9ad62', '4f6a8c', '5f8a70', 'b9774a', '6d5577', 'e0d9c8', '2b2d32', 'd8cdb8', '8c4038')
    for f, spec in ((b, B), (c, K)):
        H = []
        for t, w, m in spec:
            x = f.width*t
            H.append(vano(x, w, f.cota(x)+(.16 if m == 'doble' else .05), 3.3, False, C('5a3a1c') if m != 'tienda' else HUECO))
        f.pared(W, k.base, y1-.02, H, .32)
        s = 0
        for h in H+[(f.width, 0)]:
            # Both dados meet at the street corner
            f.box(azul, s if s or f is b else -.012, h[0] if h[1] or f is c else h[0]+.012, k.base, 1.35, -.02, .012)
            s = h[1]
        for (t, w, m), h in zip(spec, H):
            a, e, lo, hi, _ = h[:5]
            base = min(f.cota(a), f.cota(e))-.25
            f.box(C('9a958c'), a-.08, e+.08, base-.4, lo+.012, -.32, .32 if m == 'doble' else .05)
            if m == 'ancha':
                # Plank leaves with Z and X bracing
                f.door(a, e, lo, hi, 0, .3, wood, 2, 'plank')
                mid = (a+e)/2
                for p, q, r in ((a+.14, mid-.06, 1), (mid+.06, e-.14, 0)):
                    for (x0, v0), (x1, v1) in (((p, lo+.45), (q, hi-1.7)), ((p, hi-1.7), (q, hi-.5)))+((((p, hi-1.7), (q, lo+.45)),) if r else ()):
                        f.near.face(C('8f5a26'), *[f.at(x, v, -.24) for x, v in ((x1, v1-.06), (x0, v0-.06), (x0, v0+.06), (x1, v1+.06))])
            elif m == 'doble':
                f.door(a, e, lo, hi, 0, .28, wood, 2, 'panel', .6, HUECO)
                for i in range(9):
                    x = a+.1+(e-a-.2)*i/8
                    f.box(C(shade(wood[1], .8)), x-.015, x+.015, hi-.58, hi-.06, -.24, -.2, f.near)
            else:
                # Open shop: dark room, barred transom, leaves folded out with textiles on them
                f.quad(HUECO, a, e, lo, hi, -.3)
                f.box(wood, a, e, hi-.68, hi-.58, -.3, -.12)
                for i in range(9):
                    x = a+.06+(e-a-.12)*i/8
                    f.box(wood, x-.018, x+.018, hi-.58, hi, -.25, -.21, f.near)
                for x in (a, e-.07):
                    f.box(wood, x, x+.07, lo, hi, -.3, -.12, f.near)
                for s, sg in ((a, -1), (e, 1)):
                    g = (e-a)/2*.92
                    p, q = (s-g, s) if sg < 0 else (s, s+g)
                    f.box(wood, p, q, lo+.02, hi-.62, .06, .11, f.near, True)
                    for i in range(3):
                        for j in range(2):
                            z = rng.choice(telas)
                            x0, v0 = p+.05+j*(q-p-.1)/2, lo+.2+i*.78
                            f.quad(G(z), x0, x0+(q-p-.1)/2-.04, v0, v0+.68, .116, f.near)
                            f.quad(G(rng.choice(telas)), x0+.06, x0+(q-p-.1)/2-.1, v0+.2, v0+.42, .121, f.near)
                # Shelves with goods
                for v in (lo+.7, lo+1.3, lo+1.9):
                    f.box(C('7a6a55'), a+.12, e-.12, v, v+.03, -.295, -.14, f.near)
                    n = round((e-a)/.2)
                    for i in range(n):
                        x = a+.16+(e-a-.36)*i/n
                        f.box(G(rng.choice(telas)), x, x+.12, v+.03, v+rng.uniform(.14, .34), -.28, -.18, f.near)
        # A few white chips at the foot
        for _ in range(round(f.width*.55)):
            x = azar.uniform(.4, f.width-.6)
            f.lasca(C('dfe2e2'), x, f.cota(x)+azar.uniform(.03, .1), azar.uniform(.06, .24), azar.uniform(.02, .045), .016, 9)
    b.letrero(C('e8e8e6'), b.width*.625, b.width*.625+1.5, 1.95, 2.75)
    b.letrero(C('b03a36'), b.width*.625+.08, b.width*.625+1.42, 2.4, 2.68, .03)
    b.letrero(C('3a3d40'), b.width*.505, b.width*.505+.45, 2.3, 2.75)
    b.letrero(C('3a3d40'), b.width*.815, b.width*.815+.7, 2.2, 2.7)
    # Flaked paint at the street corner: one strip that bends over the edge, wide on Calle 5a and thin on Avenida B
    blanca, gastada, m = C('d3dadb'), C('8fa9b4'), 17
    g0 = min(b.cota(b.width-.05), c.cota(.05))-.25
    vs = [g0+(1.33-g0)*(i+(azar.uniform(-.3, .3) if 0 < i < m else 0))/m for i in range(m+1)]
    ancho = [.03, .1, .2, .24, .17, .12, .2, .27, .31, .22, .1, .05, .13, .2, .16, .09, .06, .02]
    for i in range(m):
        (v, w), (p, q) = vs[i:i+2], ancho[i:i+2]
        p, q = p*.62, q*.62
        for tono, e, d in ((gastada, .045, .0145), (blanca, 0, .016)):
            c.near.face(tono, *[c.at(x, y, d) for x, y in ((q+e, w), (p+e, v), (-d, v), (-d, w))])
        p, q = [.012+.2*max(0, t-.08)*(1+.4*(-1)**j) for j, t in ((i, p), (i+1, q))]
        for tono, e, d in ((gastada, .02, .0145), (blanca, 0, .016)):
            b.near.face(tono, *[b.at(b.width-x, y, d) for x, y in ((q+e, w), (p+e, v), (-d, v), (-d, w))][::-1])
    for x, v, ru, ry in ((.3, .62, .035, .1), (.27, 1.12, .03, .05), (.25, .2, .04, .04), (.34, .9, .02, .035)):
        c.lasca(gastada, x, v, ru, ry, .016, suave=True)
    b.lasca(gastada, b.width-.12, .3, .025, .05, .016, suave=True)
    # Corrugated canopy on slim posts round the corner
    o, hi, lo = 2.35, 4.05, 3.2
    for f, p, q in ((b, (.15, 0), (b.width, o)), (c, (0, o), (c.width-.1, 0))):
        a0, a1 = p[0]-p[1], q[0]+q[1]
        run = hypot(o, hi-lo)
        k.core.face(G('3f4245', 'zinc'), f.at(a1, lo, o), f.at(a0, lo, o), f.at(p[0], hi, .02), f.at(q[0], hi, .02), uv=[(a1, 0), (a0, 0), (p[0], run), (q[0], run)])
        k.mid.face(G('33363a', 'zinc'), f.at(a0, lo-.04, o), f.at(a1, lo-.04, o), f.at(q[0], hi-.04, .02), f.at(p[0], hi-.04, .02), uv=[(a0, 0), (a1, 0), (q[0], run), (p[0], run)])
        f.quad(M('2c2f32'), a0, a1, lo-.05, lo+.01, o)
        for t in (.25, .5, .75, .97):
            d, v = o*t, hi+(lo-hi)*t-.06
            f.box(M('6a6e70'), p[0]-p[1]*t, q[0]+q[1]*t, v-.07, v, d-.03, d+.03, f.near, True)
        n = round(f.width/3)
        for i in range(n+1):
            x = .3+(f.width-.6)*i/n
            g = scene.walk_y(*f.at(x, 0, 1.25)[:2])-k.floor
            f.box(M('83888a'), x-.035, x+.035, g-.2, hi+(lo-hi)*1.25/o-.1, 1.21, 1.28, None, True)
            f.near.face(M('6a6e70'), f.at(x-.025, hi-.18, .03), f.at(x-.025, lo-.12, o-.05), f.at(x-.025, lo-.06, o-.05), f.at(x-.025, hi-.1, .03))
            f.near.face(M('6a6e70'), f.at(x+.025, hi-.1, .03), f.at(x+.025, lo-.06, o-.05), f.at(x+.025, lo-.12, o-.05), f.at(x+.025, hi-.18, .03))
        for i in range(n):
            x = .9+(f.width-3)*i/max(1, n-1)
            f.box(('Glass', 'eef2ee'), x, x+1.2, hi-.5, hi-.43, .55, .62, f.near, True)
    corner = b.at(b.width, 0, 1.25)[:2]
    corner = corner[0]+c.n[0]*1.25, corner[1]+c.n[1]*1.25
    k.near.tube(M('83888a'), [(*corner, scene.walk_y(*corner)-.1), (*corner, k.floor+3.35)], .045, 6)
    for f, u, t in ((b, b.width, -1), (c, 0, 1)):
        k.near.tube(M('83888a'), [(*corner, k.floor+2.5), f.at(u+t*1.3, 3.38, 1.25)], .025, 4)
    # Upper floors
    ub = [b.width*t for t, _, _ in B]
    uc = [c.width*t for t in (.17, .46, .76)]
    for f, us in ((b, ub), (c, uc)):
        for lo2, h2 in ((y1, y2), (y2, k.height)):
            V = [vano(x, 1.15, lo2+.05, lo2+2.65, False, C('2f5573')) for x in us]
            f.pared(W, lo2-.02, h2-(.02 if h2 < 11.8 else 0), V, .2)
            for h in V:
                f.casing(C('dfe3e4'), *h[:4], 0, .1, .03, sill=False)
                f.door(h[0], h[1], h[2], h[3], 0, .2, puertas, 2, 'louvre', .5)
                for i in range(6):
                    x = h[0]+.1+(h[1]-h[0]-.2)*i/5
                    f.box(puertas, x-.012, x+.012, h[3]-.47, h[3]-.06, -.16, -.13, f.near)

    def vuelta(t, u0, u1, o0=.03, o1=.03):
        x = b.at(b.width, 0, t)[:2]
        return [b.at(u0, 0, o0)[:2], b.at(u0, 0, t)[:2], (x[0]+c.n[0]*t, x[1]+c.n[1]*t), c.at(u1, 0, t)[:2], c.at(u1, 0, o1)[:2]]
    for y, d, u0, u1, hierro, estilo in ((y1, .7, b.width-4.2, 4.4, NEGRO, 'liso'), (y2, 1.0, .15, c.width-.15, C('f0efea'), 'reja')):
        k.prisma(C('e4e2dc'), Polygon(vuelta(d, u0, u1, 0, 0)+[b.at(b.width, 0, 0)[:2]]), y-.16, y, k.core)
        pts = vuelta(d-.07, u0, u1)
        k.baranda(hierro, pts, y, .95, .13, estilo)
        for p, q in zip(pts[1:], pts[2:4]):
            n = max(1, round(dist(p, q)/2.5))
            for i in range(n+1):
                z = p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n
                k.mid.bar(C('eceae6'), z, axis(p, q), .2, .2, k.floor+y, k.floor+y+1.05)
        for f, e0, e1 in ((b, u0, b.width), (c, 0, u1)):
            n = max(1, round((e1-e0)/2.5))
            for i in range(n+1):
                x = e0+.2+(e1-e0-.4)*i/n
                f.perfil(C('e4e2dc'), x-.09, x+.09, [(0, y-.55), (.15, y-.5), (d*.5, y-.3), (d*.85, y-.24), (d*.85, y-.16), (0, y-.16)])
    b.box(C('e9e9e7'), b.width-2.3, b.width+.2, y2+.15, y2+.9, 1.0, 1.03, k.near, True)
    b.quad(C('b03a36'), b.width-2.2, b.width+.1, y2+.45, y2+.82, 1.036, k.near)
    for x in (4.2, 9.0, 14.0, 19.5, 24.5):
        b.maceta(x, y2, .6, leaf=10, hang=.2)
    b.cooler(b.width*.37, y1+.5)
    b.cooler(b.width*.64, y1+.5)
    for f in (b, c):
        f.chorreos(C('cfcdc8'), .3, f.width-.3, y2-.2, 1.5, int(f.width*.7), .22)
    # Long hip over the street half, sheet lean-to behind
    k.tejado(G('4b3b36', 'teja'), k.shape, {5: 1.45, 276: 1.45, 185: .05}, slope=.36, soffit=C('7a4a38'), fascia=C('2f2826'), pares=.7)
    k.ciegos(C('d8d6d0'))


def voladizo(k, f, y, color, fondo, hierro, dep, u0, u1, n=36, grosor=.14):
    """Slab and rail with a changing depth dep(u)."""
    us = [u0+(u1-u0)*i/n for i in range(n+1)]
    for a, b in zip(us, us[1:]):
        p, q = dep(a), dep(b)
        k.core.face(color, *[f.at(u, y, d) for u, d in ((a, 0), (b, 0), (b, q), (a, p))]) if n < 3 else k.mid.face(color, *[f.at(u, y, d) for u, d in ((a, 0), (b, 0), (b, q), (a, p))])
        k.mid.face(fondo, *[f.at(u, y-grosor, d) for u, d in ((a, p), (b, q), (b, 0), (a, 0))])
        k.mid.face(color, f.at(b, y-grosor, q), f.at(a, y-grosor, p), f.at(a, y, p), f.at(b, y, q))
    for u, s in ((u0, 1), (u1, -1)):
        pts = [f.at(u, y-grosor, dep(u)), f.at(u, y-grosor, 0), f.at(u, y, 0), f.at(u, y, dep(u))]
        k.mid.face(color, *(pts if s > 0 else pts[::-1]))
    k.baranda_onda(hierro, [f.at(u0+.03, 0, .03)[:2]]+[f.at(min(u1-.03, max(u0+.03, u)), 0, dep(u)-.05)[:2] for u in us]+[f.at(u1-.03, 0, .03)[:2]], y, 1.0)


def puntal(k, p, q, color=M('3a3a3a'), r=.04):
    k.near.tube(color, [p, q], r, 5)


def ruina_cinco():
    """w1272613851: four arches, two arched floors, straight red rail, slatted debris screen, white top floor."""
    k = Casa('w1272613851', 'Ruina apuntalada norte', 13.7, 12.5, C('c9c2b0'))
    f, W, rojo, sucia = k.cara(276), k.wall, M('7d3b38'), C('8f8878')
    L, y1, y2 = f.width, 4.6, 8.8
    spec = [(.22, 1.7), (.43, 2.6), (.64, 1.7), (.84, 1.7)]
    H = [vano(L*t, w, f.cota(L*t)+.08, 3.5 if w < 2 else 3.75, True, C('4a4844')) for t, w in spec]
    f.pared(W, k.base, y1-.02, H, .3)
    # The paint of the corner shop runs on round the first arch
    f.pared(C('eceae6'), k.base, y1-.5, [(H[0][0], H[0][1], k.base+.01, H[0][3], H[0][4])], .012, d=.014, u1=H[0][1]+.45) if False else None
    for a, b in ((0, H[0][0]-.2), (H[0][1]+.2, H[0][1]+.55)):
        f.box(C('eceae6'), a, b, 1.35, 3.9, -.01, .012)
        f.box(C('4f7f95'), a, b, k.base, 1.35, -.01, .014)
    for i, h in enumerate(H):
        a, b, lo, sp, r = h[:5]
        f.casing(C('eceae6') if not i else C('b3ab99'), a, b, k.base, sp, 0, .2, .06, r, sill=False, n=12)
        f.fill(HUECO, a, b, lo, sp, r, -.3)
        if i == 0:
            puerta(f, h, C('6b4526'), .28, 'plank')
        elif i == 1:
            f.shutter(a, b, lo, sp, 0, .26, M('8d9192'))
            f.fanlight(a, b, sp, r, -.27, NEGRO, 9)
        elif i == 2:
            f.fanlight(a, b, sp, r, -.27, NEGRO, 7)
            f.box(C('5d4a3a'), a, b, lo, lo+1.9, -.28, -.24)
            for j in range(6):
                f.quad(C('463629'), a+(b-a)*(j+1)/7-.01, a+(b-a)*(j+1)/7+.01, lo, lo+1.9, -.235, f.near)
        else:
            f.quad(G('8f9492', 'zinc'), a, b, lo, sp+.2, -.2)
        f.box(C('77726a'), a-.1, b+.1, min(f.cota(a), f.cota(b))-.65, lo+.012, -.3, .08)
    for x, v, ru, ry, m in ((L*.325, 2.6, .5, .8, C('a19b8e')), (L*.74, 2.3, .4, .9, C('8f897b')), (L*.535, 2.0, .28, .7, C('a19b8e')), (L*.945, 2.2, .35, .8, C('8f897b'))):
        f.mancha(m, x, v, ru, ry)
    # Bare brick follows part of two arch rings, where the plaster has come away
    f.rosca(H[1], .58, .88)
    f.rosca(H[3], .1, .46)
    # Long neglect: a tall faint band, a darker foot, flaked coats and mould below the slab
    f.sucio(C('b5ad9c'), H[0][1]+.56, L, 2.3, .005, capas=1, muere=False)
    f.sucio(C('989080'), H[0][1]+.56, L, 1.15, muere=False)
    desgaste(f, H[0][1]+.7, L, 15, ('a3937d', '8c8577', 'aa9f8c', '9b8a74'))
    f.nube(C('7b7567'), L*.5, L*.58, 3.3, 4.2, 9, .17, .0135, 1.3)
    f.nube(C('7b7567'), L*.9, L-.1, 3.0, 4.2, 9, .17, .0135, 1.3)
    for i in range(11):
        f.chorreo(C('7f796b'), H[0][1]+.8+i*1.13+rng.uniform(-.2, .2), y1-.36, rng.uniform(.5, 1.5), rng.uniform(.07, .16))
    # First floor
    V = [vano(L*t, 1.45, y1+.03, 7.3, True, HUECO) for t, _ in spec]
    f.pared(W, y1-.02, y2-.02, V, .32)
    for i, h in enumerate(V):
        a, b, lo, sp, r = h[:5]
        f.casing(C('bdb5a3'), a, b, lo, sp, 0, .17, .05, r, sill=False, n=12)
        outer = [arc(a-t, b+t, sp, r+t, 12) for t in (.15, .22)]
        for p, q, v, w in zip(outer[0], outer[0][1:], outer[1][1:], outer[1]):
            f.near.face(C('a59d8b'), *[f.at(*z, .08) for z in (q, p, w, v)])
        f.fill(HUECO, a, b, lo, sp, r, -.32)
        if i in (0, 2):
            f.fanlight(a, b, sp, r, -.28, C('5a4636'), 6)
    f.box(C('7a5f46'), L*.53, L*.53+1.1, y1+.05, y1+2.1, .1, .15, f.near, True)
    f.box(C('3f4244'), .35, 2.4, y1+.05, y1+2.2, .25, .9, None, True)
    for s, t in ((L*.73, .06), (L*.80, .1)):
        f.box(C('6b5644'), s, s+t, y1+.05, y1+1.9, .3, .36, f.near, True)
    f.chorreos(C('8f8777'), .3, L-.3, y2-.2, 2.2, 16, .35)
    for _ in range(7):
        f.mancha(C(rng.choice(('a59d8c', 'b3ab9a', '8d8575'))), rng.uniform(.5, L-.5), rng.uniform(5, 8), .45, .5)
    # Slabs on close square beams
    for y, d in ((y1, 1.05), (y2, 1.05)):
        f.box(C('6f6a60'), .15, L-.15, y-.14, y, 0, d, k.core)
        n = 17
        for i in range(n):
            x = .35+(L-.7)*i/(n-1)
            f.box(C('7d776b'), x-.1, x+.1, y-.36, y-.14, 0, d*.92)
    k.baranda(rojo, [f.at(a, 0, d)[:2] for a, d in ((.2, .02), (.2, 1.0), (L-.2, 1.0), (L-.2, .02))], y1, 1.0, .105, 'liso')
    # Top floor: plain white wall with a small louvred vent
    vent = (L*.47, L*.47+.75, y2+1.7, y2+2.4, 0, C('6b6b66'))
    f.pared(C('e3dfd4'), y2-.02, k.height, [vent], .15)
    f.louvres(*vent[:4], 0, .12, C('c9c5ba'), .1)
    f.chorreos(C('b5b0a3'), .3, L-.3, k.height-.1, 2.4, 14, .35)
    # Corrugated debris screen on brackets, with thin poles through it
    for a, b in ((.3, L*.5), (L*.5+.02, L-.3)):
        pts = [(b, y2-.15, 1.05), (a, y2-.15, 1.05), (a, y2+1.25, 2.25), (b, y2+1.25, 2.25)]
        run = hypot(1.2, 1.4)
        k.core.face(G('4a4d50', 'zinc'), *[f.at(*p) for p in pts], uv=[(b*.36, 0), (a*.36, 0), (a*.36, run), (b*.36, run)])
        k.mid.face(G('6a3f3a', 'zinc'), *[f.at(u, v+.04, d) for u, v, d in pts[::-1]], uv=[(b*.36, run), (a*.36, run), (a*.36, 0), (b*.36, 0)])
    for i in range(7):
        x = .5+(L-1)*i/6
        puntal(k, f.at(x, y2-.1, 1.0), f.at(x, y2+1.35, 2.3), M('4b4b49'), .03)
        puntal(k, f.at(x, y2+.9, 1.95), f.at(x, y2+1.6, .0), M('4b4b49'), .018)
    for x, t in ((3, 1), (8.2, 1.2), (13, .8)):
        puntal(k, f.at(x, y2+.6, 1.7), f.at(x+.2, y2+2.1+t, 3.1+t*.4), M('6b6b68'), .014)
    for x in (4.4, 10.9, 15.9):
        puntal(k, f.at(x, f.cota(x, .9)-.05, .9), f.at(x, y1-.36, .9), M('45423e'), .05)
    for x in (5.2, 11.7):
        mata(*f.at(x, 0, .8)[:2], k.floor+y2, .35, 10)
    chapa = G('5a5552', 'zinc')
    k.tejado(chapa, k.franja(f, 0, 14), {276: 1.3, 96: .05}, slope=.3, soffit=C('e0dcd0'), fascia=C('cfcabd'), pares=0, tejas=False, cumbrera=M('6a6460'))
    ruinoso(k, f, 14, [4.6, 8.8])


def desgaste(f, u0, u1, n, tonos):
    """Lost paint on the lowest two metres and a half of a ruin: brown render and grey cement, dense near the foot."""
    for i in range(n):
        u, r = u0+(u1-u0)*(i+azar.random())/n, azar.uniform(.12, .3)
        y = f.cota(min(u, f.width-.02))+.2+2.3*azar.random()**1.5
        f.lasca(C(blend(f.tono, azar.choice(tonos), .75)), u, y, r, r*azar.uniform(.8, 2), .0125, 13)
        if i % 3 == 0:
            f.lasca(C(azar.choice(('6f695d', '7f6a55'))), u+r*.3, y-r*.4, r*.35, r*.4, .0145, 9)


def ruinoso(k, f, d0, pisos):
    """Roofless rear of a shell: bare walls inside, a fallen floor, scrub. Inferred."""
    rest = max(polygons(k.shape.difference(k.franja(f, 0, d0).buffer(.001, join_style='mitre')).buffer(0)), key=lambda g: g.area)
    hueco = rest.buffer(-.45, join_style='mitre')
    inner = list(orient(hueco, -1).exterior.coords)[:-1]
    k.cubre(C('8f8878'), rest.difference(hueco), k.height-.02)
    k.cubre(G('6f6552', 'plain'), hueco, .15)
    for p, q in zip(inner, inner[1:]+inner[:1]):
        g = k.viste(Front(k.mid, k.near, p, q, k.floor))
        g.core = k.core
        g.quad(C('a89f8d'), 0, g.width, .15, k.height-.02, 0, k.core)
        g.tono = 'a89f8d'
        for v in pisos:
            g.box(C('7d6a55'), 0, g.width, v-.2, v, 0, .12)
            for i in range(int(g.width/.9)):
                g.box(C('5a4636'), .4+i*.9, .5+i*.9, v-.18, v-.04, .1, rng.uniform(.25, .9), g.near, True)
        for _ in range(int(g.width*.35)):
            g.mancha(rng.choice((PIEDRA, C('857d6e'), C('b9b1a0'))), rng.uniform(.5, g.width-.5), rng.uniform(1, k.height-1), rng.uniform(.3, .9), rng.uniform(.3, .8), n=12, capas=1)
    west, north, east, south = hueco.bounds
    for _ in range(20):
        x, z = rng.uniform(west, east), rng.uniform(north, south)
        if hueco.buffer(-.4).contains(Point(x, z)):
            mata(x, z, k.floor+.15, rng.uniform(.4, 1.1), 9)
    k.ciegos(C('b3ab9b'), C('a39b8b'))


def ruina_ornada():
    """w1272613850: moulded arches, wavy balcony with an Art Nouveau rail, rubble chute and props."""
    k = Casa('w1272613850', 'Ruina apuntalada sur', 13.83, 12.5, C('cfc9bb'))
    f, W, rojo, baja = k.cara(275), k.wall, M('70483f'), C('b8b1a4')
    L, y1, y2 = f.width, 4.6, 9.0
    u = [L*t for t in (.10, .35, .62, .90)]
    H = [vano(x, 1.5, f.cota(x)+.08, 3.5, True, C('4a4844')) for x in u]
    f.pared(baja, k.base, 2.3, [h[:3]+(2.3, 0)+(h[5],) for h in H], .32)
    # The arches themselves start above the peeled zone
    f.pared(W, 2.3, y1-.02, [(h[0], h[1], 2.3, h[3], h[4], h[5]) for h in H], .32)
    for i, h in enumerate(H):
        a, b, lo, sp, r = h[:5]
        f.casing(C('cfc4ae'), a, b, k.base, sp, 0, .17, .06, r, sill=False, n=12)
        for t, d, c in ((.17, .1, 'b5a992'), (.26, .07, 'd8cdb6')):
            o = [arc(a-e, b+e, sp, r+e, 12) for e in (t, t+.07)]
            for p, q, v, w in zip(o[0], o[0][1:], o[1][1:], o[1]):
                f.near.face(C(c), *[f.at(*z, d) for z in (q, p, w, v)])
        f.fill(HUECO, a, b, lo, sp, r, -.32)
        f.fanlight(a, b, sp, r, -.27, NEGRO, 9)
        if i in (1, 3):
            f.quad(G('9aa09e', 'zinc'), a, b, lo, sp+(.25 if i == 1 else .1), -.16)
            f.box(C('5a4636'), a, b, sp-.4, sp-.3, -.16, -.1, f.near)
        if i == 2:
            n = 8
            for j in range(n):
                x = a+(b-a)*j/n
                f.box(C(rng.choice(('e9e7e0', 'dedbd2', 'f0eee8'))), x+.008, x+(b-a)/n-.008, lo, sp+rng.uniform(-.05, .12), -.2, -.16)
        f.box(C('7b756b'), a-.1, b+.1, min(f.cota(a), f.cota(b))-.65, lo+.012, -.32, .08)
    # The peeled lower zone ends in an uneven line, with a few cement repairs and one pink coat
    f.sucio(baja, 0, L, .5, .006, lambda x: 2.3, 1)
    for x, v, ru, ry, m in ((L*.225, 1.5, .42, .6, C('8f8f8a')), (L*.485, 2.9, .45, .55, C('8f8f8a')), (L*.48, 1.3, .36, .45, C('a8837c')),
                            (L*.76, 1.6, .5, .6, C('8a8a86')), (L*.765, 3.3, .36, .4, C('9a958b')), (L*.985, 2.6, .14, .7, C('8f8f8a'))):
        # Cement follows the tone of the coat it lies on, in one layer, so it has no pale rim
        f.tono = (baja if v < 2.3 else W)[1]
        f.mancha(C(shade(m[1], .8)), x, v, ru, ry, capas=1)
    f.tono = baja[1]
    f.sucio(C('a59d8e'), 0, L, 1.9, .008, capas=1)
    f.sucio(C('8d8576'), 0, L, 1.1)
    desgaste(f, .2, L, 15, ('99876f', '857e70', 'a59a86', '8f7c66'))
    f.tono = W[1]
    f.nube(C('77715f'), L*.66, L*.8, 3.2, 4.25, 10, .17, .0135, 1.3)
    f.nube(C('77715f'), L*.19, L*.27, 3.3, 4.25, 8, .15, .0135, 1.3)
    f.chorreos(C('77715f'), .3, L-.3, y1-.16, 2.2, 11, .18)
    V = [vano(x, 1.45, y1+.03, 7.35, True, HUECO) for x in u]
    f.pared(W, y1-.02, y2-.02, V, .32)
    for i, h in enumerate(V):
        a, b, lo, sp, r = h[:5]
        f.casing(C('d3c8b2'), a, b, lo, sp, 0, .17, .06, r, sill=False, n=12)
        o = [arc(a-e, b+e, sp, r+e, 12) for e in (.17, .25)]
        for p, q, v, w in zip(o[0], o[0][1:], o[1][1:], o[1]):
            f.near.face(C('b5a992'), *[f.at(*z, .1) for z in (q, p, w, v)])
        f.fill(HUECO, a, b, lo, sp, r, -.32)
        f.fanlight(a, b, sp, r, -.26, C('b9b3a4') if i != 2 else C('6b4a3a'), 7)
        f.box(C('6b4a3a'), a, b, sp-.1, sp+.04, -.3, -.2)
        if i != 1:
            f.box(C('5b4033'), a, a+.55, lo, sp-.1, -.3, -.25)
            f.slats(C('5b4033'), a+.06, a+.49, lo+.2, sp-.3, -.248)
    f.chorreos(C('9a9486'), .3, L-.3, y2-.36, 3.4, 10, .34)
    f.chorreos(C('7c7668'), .3, L-.3, y2-.36, 2.6, 12, .1)
    for _ in range(5):
        f.mancha(C(rng.choice(('a3a29c', 'a59a86', '8f8f8a'))), rng.uniform(.5, L-.5), rng.uniform(5.2, 8.4), .4, .5)
    # Wavy first balcony: swells between the bays and narrows at the north end
    def dep(x):
        return .62+.5*min(1, x/2.2)+.24*max(0, sin(pi*(x-1.6)/3.05))**2
    voladizo(k, f, y1, C('a69c89'), C('7f7868'), rojo, dep, .15, L-.15, 26)
    f.box(C('a69c89'), .15, L-.15, y1-.1, y1-.01, 0, .6, k.core)
    for x in (L*.225, L*.485, L*.76, L*.97):
        f.perfil(C('b3a894'), x-.13, x+.13, [(0, y1-.75), (.14, y1-.72), (.34, y1-.5), (.7, y1-.3), (.95, y1-.14), (0, y1-.14)])
    # Second balcony, broken, on concrete beams, one of them teal
    f.box(C('8a8272'), .2, L-.2, y2-.13, y2, 0, 1.0, k.core)
    for i in range(9):
        x = .5+(L-1)*i/8
        f.box(C('3f7f78') if i == 5 else C('857d6e'), x-.1, x+.1, y2-.36, y2-.13, 0, .95 if i % 3 else 1.1)
    for x in (1.2, 4.0, 6.3, 9.6, 11.1):
        mata(*f.at(x, 0, .8)[:2], k.floor+y2, rng.uniform(.25, .5), 9)
    V = [vano(x, 1.2, y2+.05, y2+2.5, False, HUECO) for x in u]
    f.pared(W, y2-.02, k.height, V, .3)
    for h in V:
        f.casing(C('cfc4ae'), *h[:4], 0, .12, .04, sill=False)
        f.quad(HUECO, h[0], h[1], h[2], h[3], -.3)
    # One run of ribbed sheets tilted up and out on struts from the slab edge. Sheets lap, their tops step like a saw
    n, x0, x1, fondo = 8, .3, L-.3, y2+.04
    # All sheets lie in one plane and differ in length, so no sky shows between them
    P = lambda x, q, alto, out=0: f.at(x, fondo+alto*q-.56*out, 1.05+1.35*q*alto/2.06+.83*out)
    alturas = [1.98, 2.12, 2.0, 2.16, 2.04, 2.1, 1.96, 2.14]
    for i, alto in enumerate(alturas):
        a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
        la, lb = alto+.07, alto-.07
        # Each sheet laps the next by 7 cm, one over and one under
        o, g = .022*(i % 2), .035
        ga, gb, ha, hb = a-g, b+g, la+g*.14/(b-a), lb-g*.14/(b-a)
        k.core.face(M('676c6e'), P(gb, 0, hb, o), P(ga, 0, ha, o), P(ga, 1, ha, o), P(gb, 1, hb, o))
        k.mid.face(M('7c8183'), P(gb, 1, hb, o-.02), P(ga, 1, ha, o-.02), P(ga, 0, ha, o-.02), P(gb, 0, hb, o-.02))
        m = 7
        for j in range(m):
            t, e = (j+.5)/m, .028
            x, v = a+(b-a)*t, la+(lb-la)*t
            crest = P(x, 0, v, o+.03), P(x, 1, v, o+.03)
            for s, tono in ((-1, '75797b'), (1, '54595b')):
                foot = P(x+s*e, 0, v, o+.002), P(x+s*e, 1, v, o+.002)
                k.near.face(M(tono), *((crest[0], foot[0], foot[1], crest[1]) if s < 0 else (foot[0], crest[0], crest[1], foot[1])))
        for q in (.06, .5, .95):
            k.near.face(M('4b5052'), P(b, q-.014, lb, o+.045), P(a, q-.014, la, o+.045), P(a, q+.014, la, o+.045), P(b, q+.014, lb, o+.045))
    for i in range(n+1):
        x = x0+.05+(x1-x0-.1)*i/n
        puntal(k, f.at(x, y2-.05, 1.0), P(x, .62, 2.0, .05), M('4b5052'), .025)
        puntal(k, P(x, .8, 2.0, -.04), f.at(x, y2+2.5, .02), M('4b5052'), .018)
    # Props from sidewalk to slab, with a long X, and pairs between the slabs
    g = lambda x, d: f.cota(x, d)-.05
    for x in (L*.20, L*.47, L*.73, L*.97):
        puntal(k, f.at(x, g(x, .95), .95), f.at(x, y1-.14, .95), M('34302d'), .05)
        s = -.7 if x+.7 > L-.2 else .7
        puntal(k, f.at(x, y1-1.1, .95), f.at(x+s, y1-.16, .95), M('34302d'), .03)
        for s in (-.35, .35):
            puntal(k, f.at(x+s, y1+.02, .8), f.at(x+s, y2-.3, .8), M('3f3b37'), .03)
        puntal(k, f.at(x-.5, y1+2.5, .8), f.at(x+.5, y1+2.5, .8), M('3f3b37'), .025)
    puntal(k, f.at(L*.49, g(L*.49, .95)+.2, .97), f.at(L*.96, y1-.3, .97), M('34302d'), .035)
    puntal(k, f.at(L*.96, g(L*.96, .95)+.2, .99), f.at(L*.49, y1-.3, .99), M('34302d'), .035)
    # Rubble chute: three stacked drums on a wall bracket
    x, d = L*.225, 1.55
    p = f.at(x, 0, d)[:2]
    for lo, hi, r0, r1, c in ((y1+.15, y1+1.55, .36, .52, 'e8a94a'), (y1-.95, y1+.15, .36, .38, '4f8fae'), (y1-2.05, y1-.95, .35, .37, 'a9c4ae')):
        k.near.post(C(c), p, p, k.floor+lo, k.floor+hi, r0, r1, 14)
        k.near.post(C(shade(c, .7)), p, p, k.floor+lo, k.floor+lo+.05, r0+.015, r0+.015, 14)
    for v in (y1-.95, y1+.12):
        puntal(k, f.at(x-.45, v, 0), f.at(x-.2, v, d+.1), M('2f2d2b'), .03)
        puntal(k, f.at(x+.45, v, 0), f.at(x+.2, v, d+.1), M('2f2d2b'), .03)
    k.near.tube(C('e6e5e0'), [f.at(t, f.cota(t)+.25, .12) for t in (L*.80, L*.99)], .06, 6)
    k.near.tube(C('e6e5e0'), [f.at(L*.80, f.cota(L*.8)+.25, .12), f.at(L*.80, 1.1, .12)], .05, 6)
    for dx in (-.35, 0, .35):
        mata(*f.at(L*.87+dx, 0, .45)[:2], k.floor+f.cota(L*.87), .75, 16, 0, 'e0b040')
    k.tejado(G('55504c', 'zinc'), k.franja(f, 0, 10), {275: .9, 95: .05}, slope=.3, soffit=C('6b5f50'), fascia=C('4f463c'), pares=.6, tejas=False, cumbrera=M('6a6460'))
    ruinoso(k, f, 10, [4.6, 9.0])


san_francisco()
casa_arcos()
casa_galeria()
par_blanco('w1272613860', 'Casa blanca norte', 12.36, False)
par_blanco('w301268659', 'Casa blanca sur', 12.44, True)
casa_corbeles()
casa_arze()
casa_sillares()
with aparte(MODERNO):
    edificio_moderno()
casas_mellizas()
amarla()
casa_rosada()
casa_artesanias()
ruina_cinco()
ruina_ornada()

# The distant mesh keeps the eaves and the top storey of each house, not every moulding below.
for part in [p for p in scene.parts if p.name.startswith('Mid Cuerpo ')]:
    top = max(q[2] for f in part.faces for q in f[1])
    low = min(q[2] for f in part.faces for q in f[1])
    name, faces, part.faces = part.name[11:], part.faces, []
    bands = {}
    for face in faces:
        h = top-max(q[2] for q in face[1])
        bands.setdefault(0 if h < 1.1 else 1+int((h-1.1)/2.2), []).append(face)
    for i, k in enumerate(sorted(bands)):
        scene.part('Edificios', f'Mid {"Alero" if not k else f"Tramo {k}"} {name}').faces = bands[k]

scene.build('Street fronts, balconies and roofs read from open photos; party walls, patios and rear roofs inferred', 190000, 9000, 18)
