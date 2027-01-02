# SPDX-License-Identifier: GPL-3.0-or-later
"""Punta Paitilla - Diez torres altas.

Mapped: the ten outlines and the storey tags come from OpenStreetMap;
w385055675 has an outline but no storeys or height there. Counted
and measured: window rows, bay order and relative bay widths of every face that
an open Mapillary capture shows; camera tilt and storey pitch from the even
spacing of the rows in the same picture (about 8 % uncertain). The storeys of
The Landmark (3.2 m) and of the white tower on w385055675 (2.7 m, 22 rows over
the deck, 17 or 18 of them seen) follow from the ratio of their rows in one
picture (1.20) and a joint fit of four pictures that show both towers. The roof
of The Landmark is uncertain by 9 m; its lowest rows are hidden. Estimated: the
depth of recesses, the plan of podiums outside the mapped outlines, colours in
shade. Roof boxes, the crown of w342631457, the west bow of w342631436 and the
pool deck of The Landmark follow one drone panorama from Wikimedia Commons. The
south wing of w342631434 stands outside its mapped outline, because photos show
it there. Faces without a picture stay plain: only the window rhythm of the next
seen face goes on. Heights count from the floor of each building.
"""
from math import cos, dist, hypot, pi, radians, sin
from pathlib import Path
import sys

from shapely import Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, polygons
from street_fronts import Front, shade

scene = Scene(__file__, 2207)
ALTO = 3.1
ESTRECHO = 5.3
HUECO, NEGRO = ('Glass', '272d31'), ('Metal', '2f3234')
MARCO, BARRA = ('Metal', '3d4244'), ('Metal', 'd9dad6')
BLANCO, SUELO = ('Concrete', 'e6e4dd'), ('Concrete', 'a5a198')
CORTINAS = [('Glass', c) for c in ('4a4f4e', '5b5a52', '3b4a50', '6a675d')]
HOJA = ('44692d', '365a28', '567c36')


def ccw(points):
    return [tuple(p) for p in orient(Polygon(points), 1).exterior.coords][:-1]


class Torre:
    """One building: three detail levels, a floor and its mapped outline."""
    def __init__(self, ref, name):
        self.core = scene.part('Torres', f'{name} · {ref}')
        self.mid = scene.part('Torres', f'Mid Relieve {name} · {ref}')
        self.near = scene.part('Detalle de torres', f'Near Detalle {name} · {ref}')
        self.ring = ccw(scene.data[ref]['points'])
        levels = [scene.walk_y(*p) for p in self.ring]
        self.floor = (min(levels)+max(levels))/2
        self.pie = min(levels)-.6-self.floor
        scene.counts['edificios'] += 1

    def frentes(self, ring=None):
        ring = ccw(ring or self.ring)
        return [Front(self.core, self.near, p, q, self.floor) for p, q in zip(ring, ring[1:]+ring[:1])]

    def cara(self, p, q):
        """Front between two plan points, p on its right as seen from the street."""
        return Front(self.core, self.near, p, q, self.floor)

    def plano(self, part, color, ring, y, up=True):
        for poly in polygons(Polygon(ring)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                if ((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) < 0) == up:
                    q, r = r, q
                part.face(color, *[(*c, self.floor+y) for c in (p, q, r)])

    def masa(self, ring, y0, y1, pared, abiertas=(), pretil=1.1, techo=SUELO, bajo=None, tope=None):
        """Volume with quiet walls, except the edges listed in abiertas, with roof and parapet."""
        assert list(ring) == ccw(ring), ccw(ring)
        caras = self.frentes(ring)
        for i, f in enumerate(caras):
            if i not in abiertas:
                f.quad(pared, 0, f.width, y0, y1)
        if bajo:
            self.plano(self.core, bajo, ring, y0+.07, False)
        if techo:
            self.plano(self.core, techo, ring, y1-pretil)
        dentro = list(Polygon(ring).buffer(-.25, join_style='mitre').exterior.coords)[:-1]
        if pretil and techo and len(dentro) == len(ring):
            dentro = ccw(dentro)
            k = min(range(len(ring)), key=lambda j: dist(dentro[j], ring[0]))
            dentro, a = dentro[k:]+dentro[:k], self.floor+y1
            for p, q, r, s in zip(ring, ring[1:]+ring[:1], dentro[1:]+dentro[:1], dentro):
                self.core.face(tope or pared, (*p, a), (*q, a), (*r, a), (*s, a))
                self.mid.face(pared, (*r, a-pretil), (*s, a-pretil), (*s, a), (*r, a))
        return caras


# Shared pieces. (u, d) pairs are metres along a front and outward from it. ---
def zona(f, *points):
    return [f.at(u, 0, d)[:2] for u, d in points]


def rect(f, u0, u1, d0, d1):
    return zona(f, (u0, d0), (u1, d0), (u1, d1), (u0, d1))


def prisma(part, color, points, lo, hi):
    ring = ccw(points)
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def cinta(part, f, color, line, y0, y1):
    """Upright strip along (u, d) points, left to right."""
    for (a, b), (c, d) in zip(line, line[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(c, y0, d), f.at(a, y0, b), f.at(a, y1, b), f.at(c, y1, d))


def losa(part, f, color, line, y0, y1):
    """Slab with an outline of (u, d) points, left to right, closed by the wall."""
    cinta(part, f, color, line, y0, y1)
    part.face(color, *[f.at(u, y0, d) for u, d in line])
    part.face(color, *[f.at(u, y1, d) for u, d in reversed(line)])


def lado(part, f, color, u, y0, y1, d0, d1, izq=True):
    """Side face of something that projects, seen from the left or the right."""
    pts = [f.at(u, y0, d1), f.at(u, y0, d0), f.at(u, y1, d0), f.at(u, y1, d1)]
    part.face(color, *(pts if izq else reversed(pts)))


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True):
    """Front, top, underside and ends of a projecting band."""
    part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    f.quad(color, u0, u1, y0, y1, d1, part)
    if lados:
        lado(part, f, color, u0, y0, y1, d0, d1)
        lado(part, f, color, u1, y0, y1, d0, d1, False)


def rayas(part, f, color, us, y0, y1, d, w=.06):
    """Flat upright lines."""
    for u in us:
        f.quad(color, u-w/2, u+w/2, y0, y1, d, part)


def pasos(a, b, paso, ends=True):
    """Even stations between two limits."""
    n = max(1, round((b-a)/paso))
    return [a+(b-a)*i/n for i in range(0 if ends else 1, n+1 if ends else n)]


def techo(part, f, color, u0, u1, d0, d1, y, up=False):
    """Level face under a canopy, or on top of one."""
    pts = [f.at(u, y, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
    part.face(color, *(pts if up else reversed(pts)))


def arco(u0, u1, flecha, n=8, d=0):
    """(u, d) points of a shallow bow, left to right."""
    return [(u0+(u1-u0)*i/n, d+flecha*(1-(2*i/n-1)**2)**.5 if flecha else d) for i in range(n+1)]


def baranda(part, f, color, line, y, high=1.0, paso=.16, pie=.1):
    """Metal railing along (u, d) points."""
    for (a, b), (c, d) in zip(line, line[1:]):
        size = hypot(c-a, d-b)
        cinta(part, f, color, [(a, b), (c, d)], y+high-.06, y+high)
        cinta(part, f, color, [(a, b), (c, d)], y+pie, y+pie+.04)
        n = max(1, round(size/paso))
        for i in range(n+1):
            t, w = min(i/n, 1-.025/size), .025/size
            cinta(part, f, color, [(a+(c-a)*t, b+(d-b)*t), (a+(c-a)*(t+w), b+(d-b)*(t+w))], y+pie+.04, y+high-.06)


def muro(o, f, color, y0, y1, huecos=(), u0=0, u1=None, d=0):
    """Wall around tall openings (u0, u1, y0, y1, depth), with their reveals."""
    u1 = f.width if u1 is None else u1
    filas = sorted({y0, y1, *[y for h in huecos for y in h[2:4] if y0 < y < y1]})
    for lo, hi in zip(filas, filas[1:]):
        u = u0
        for a, b in sorted((h[0], h[1]) for h in huecos if h[2] <= lo+1e-6 and h[3] >= hi-1e-6)+[(u1, u1)]:
            if a-u > .004:
                f.quad(color, u, a, lo, hi, d)
            u = max(u, b)
    for a, b, lo, hi, r in huecos:
        part = o.core if r > .35 else o.mid  # shallow reveals do not show from afar
        lado(part, f, color, a, lo, hi, d-r, d, False)
        lado(part, f, color, b, lo, hi, d-r, d)
        for y, up in ((lo, True), (hi, False)):
            techo(part, f, color, a, b, d-r, d, y, up)


def pisos(y, n, alto=ALTO):
    """Floor levels of n storeys."""
    return [y+alto*i for i in range(n)]


def lamina(o, f, vidrio, color, u0, u1, y0, y1, g, ancha):
    """Sheet of glass behind a stack. Narrow stacks get a blended tone in the far mesh instead of their slabs."""
    if ancha:
        f.quad(vidrio, u0, u1, y0, y1, g)
    else:
        a, b = (int(c[1], 16) for c in (vidrio, color))
        f.quad((vidrio[0], ''.join(f'{((a >> s & 255)+(b >> s & 255))//2:02x}' for s in (16, 8, 0))), u0, u1, y0, y1, g-.06)
        f.quad(vidrio, u0, u1, y0, y1, g, o.mid)


def franja(o, f, u0, u1, P, alf, dintel, color, cols=2, vuelo=0, hondo=.18, d=0, vidrio=HUECO, marco=MARCO, parte=.14, medio=False, lejos=True):
    """Stack of windows over the floors P: one tall sheet of glass in a recess,
    spandrels (flush, or bands that project by vuelo), frames and a few curtains."""
    g, alto = d-hondo, (P[1]-P[0] if len(P) > 1 else ALTO)
    lejos = lejos and u1-u0 > ESTRECHO
    lamina(o, f, vidrio, color, u0, u1, P[0]+alf, P[-1]+dintel, g, lejos)
    for a, c in zip(P, P[1:]):
        if lejos:
            f.quad(color, u0, u1, a+dintel, c+alf, d+vuelo-.06 if vuelo else d-.06)
        banda(o.mid, f, color, u0, u1, a+dintel, c+alf, g, d+vuelo, bool(vuelo))
    us = pasos(u0, u1, (u1-u0)/cols)
    for y in P:
        rayas(o.near, f, marco, [u0+.04, *us[1:-1], u1-.04], y+alf, y+dintel, g+.06, .07)
        for h in [y+alf+.04, y+dintel-.04]+([y+alf+(dintel-alf)*.32] if medio else []):
            f.quad(marco, u0, u1, h-.035, h+.035, g+.075, o.near)
        for a, b in zip(us, us[1:]):
            if scene.rng.random() < parte:
                f.quad(scene.rng.choice(CORTINAS), a, b, y+alf, y+dintel, g+.025, o.near)
    return u0, u1, P[0]+alf, P[-1]+dintel, hondo


def antepecho(o, f, color, linea, y, alto, grueso=.12, bajo=.22, losa_c=None, pies=0):
    """Slab edge and solid parapet along a line of (u, d) points that starts and ends at pies."""
    fuera = [(linea[0][0], pies), *linea, (linea[-1][0], pies)]
    losa(o.mid, f, losa_c or color, fuera, y-bajo, y)
    if alto:
        a, b = linea[0][0], linea[-1][0]
        dentro = [(min(max(u, a+grueso), b-grueso), d-grueso) for u, d in linea]
        cinta(o.mid, f, color, fuera, y, y+alto)
        for (p, q), (r, s) in zip(zip(linea, linea[1:]), zip(dentro, dentro[1:])):
            o.near.face(color, *[f.at(u, y+alto, d) for u, d in (r, s, q, p)])


def shade_c(color, k):
    return color[0], shade(color[1], k)


def logia(o, f, u0, u1, P, color, prof=1.3, vuelo=.5, alto=.95, linea=None, tope=2.75, puertas=3, d=0, vidrio=HUECO, losa_c=None, reja=None, cerradas=0, abre=None):
    """Stack of recessed balconies with slab edges and parapets. linea: front edge in (u, d).
    reja: railing colour instead of a solid parapet. cerradas: share glazed in by their owners."""
    piso = P[1]-P[0]
    L = linea or [(u0+.02, d+vuelo), (u1-.02, d+vuelo)]
    ancha = u1-u0 > 5.5
    lamina(o, f, vidrio, color, u0, u1, P[0], P[-1]+tope, d-prof, ancha)
    k = sum(e for _, e in L)/len(L)-.06
    lejos = [(L[0][0], k), (L[-1][0], k)]
    for y in P:
        if ancha:
            cinta(o.core, f, losa_c or color, lejos, y-.2, y+(0 if reja else alto))
        antepecho(o, f, color, L, y, 0 if reja else alto, losa_c=losa_c, pies=d-prof+.01)
        if reja:
            for h in (.35, .6, .85, 1.05):
                cinta(o.near, f, reja, [(u, e-.05) for u, e in L], y+h-.05, y+h+.03)
            rayas(o.near, f, reja, [u0+.06, (u0+u1)/2, u1-.06], y, y+1.05, L[0][1]-.04, .06)
        us = pasos(u0, u1, (u1-u0)/puertas)
        rayas(o.near, f, MARCO, us[1:-1], y, y+tope-.1, d-prof+.05, .08)
        f.quad(MARCO, u0, u1, y+2.25, y+2.32, d-prof+.06, o.near)
        f.quad(shade_c(color, .86), u0, u1, y+tope-.05, y+piso-.21, d-prof+.03, o.mid)
        if scene.rng.random() < cerradas:
            a = [(u, e-.14) for u, e in L]
            cinta(o.mid, f, scene.rng.choice(CORTINAS), a, y+alto, y+piso-.22)
    return u0, u1, P[0]-.05, P[-1]+tope, prof


def balcon(o, f, u0, u1, P, color, vuelo=1.1, alto=.95, n=6, w=1.5, d=0):
    """Small bowed balconies in front of a wall, each with a dark door behind."""
    L = [(u0+(u1-u0)*i/n, d+vuelo*(1-abs(2*i/n-1)**2.6)+.02) for i in range(n+1)]
    for y in P:
        f.quad(HUECO, (u0+u1-w)/2, (u0+u1+w)/2, y, y+2.25, d+.06, o.mid)
        f.quad(color, u0+.2, u1-.2, y-.18, y+alto-.03, d+vuelo*.6, o.mid)
        antepecho(o, f, color, L, y, alto, .1, .2, pies=d+.01)


def aparte(linea, e):
    """Line of (u, d) points moved e metres outward, with mitred corners."""
    normales = [((b-g)/dist((a, b), (c, g)), (c-a)/dist((a, b), (c, g))) for (a, b), (c, g) in zip(linea, linea[1:])]
    out = []
    for i, (u, d) in enumerate(linea):
        (a, b), (c, g) = normales[max(0, i-1)], normales[min(len(normales)-1, i)]
        k = e*min(1.6, 2/max(.4, 1+a*c+b*g))/2
        out.append((u+(a+c)*k, d+(b+g)*k))
    return out


def faja(o, f, color, linea, y0, y1, vuelo=.2, part=None):
    """Plain band along a line of (u, d) points."""
    losa(part or o.core, f, color, [linea[0], *aparte(linea, vuelo), linea[-1]], y0, y1)


def curva(o, f, linea, P, alf, dintel, color, vidrio, vuelo=.18, marco=BARRA, cortinas=CORTINAS, parte=.12, ranura=True, lejos=None):
    """Curved window bays along (u, d) points: glass, slab bands with a groove and mullions.
    The far mesh keeps a few chords (lejos: point numbers) a little behind the curve."""
    n = len(linea)-1
    gruesa = [linea[i] for i in (lejos or sorted({0, n//2, n}))]
    cinta(o.core, f, vidrio, aparte(gruesa, -.14), P[0]+alf, P[-1]+dintel)
    cinta(o.mid, f, vidrio, linea, P[0]+alf, P[-1]+dintel)
    lejana, borde, cerca, hoja = (aparte(linea if i else gruesa, e) for i, e in enumerate((-.06, vuelo, .05, .025)))
    for a, c in zip(P, P[1:]):
        cinta(o.core, f, color, lejana, a+dintel, c+alf)
        losa(o.mid, f, color, [linea[0], *borde, linea[-1]], a+dintel, c+alf)
        if ranura:
            cinta(o.near, f, shade_c(color, .6), aparte(linea, vuelo+.02), (a+dintel+c+alf)/2-.05, (a+dintel+c+alf)/2+.05)
    for y in P:
        for (a, b), (c, g) in zip(cerca, cerca[1:]):
            k = .07/hypot(c-a, g-b)
            cinta(o.near, f, marco, [(a, b), (a+(c-a)*k, b+(g-b)*k)], y+alf, y+dintel)
        for (a, b), (c, g) in zip(hoja, hoja[1:]):
            if scene.rng.random() < parte:
                cinta(o.near, f, scene.rng.choice(cortinas), [(a, b), (c, g)], y+alf, y+dintel)


def callada(o, f, P, color, y0, y1, n, ancho, alf=.95, dintel=2.4, u0=0, u1=None, vidrio=HUECO, cols=2):
    """Quiet wall with n even window stacks, for faces that no picture shows."""
    u1 = f.width if u1 is None else u1
    g = (u1-u0-n*ancho)/(n+1)
    a, b = u0+g, u1-g
    franja(o, f, a, b, P, alf, dintel, color, round((b-a)/ancho*cols), d=-.06, parte=.04, vidrio=vidrio, lejos=False)
    muro(o, f, color, y0, y1, [(a, b, P[0]+alf, P[-1]+dintel, .24)], u0, u1)
    for i in range(1, n):
        banda(o.core, f, color, a+i*(ancho+g)-g, a+i*(ancho+g), P[0]+alf, P[-1]+dintel, -.24, 0, False)
    return a, b


def suelo(o, f, u, d):
    """Ground under a point of a front, above the floor of the building."""
    return scene.walk_y(*f.at(u, 0, d)[:2])-o.floor


def ventanitas(o, f, us, P, y, w=.5, h=.6, d=0, marco=None):
    """Small square windows that the far wall leaves out."""
    for p in P:
        for u in us:
            f.quad(HUECO, u-w/2, u+w/2, p+y, p+y+h, d+.06, o.mid)
            if marco:
                for a, b, c, e in ((u-w/2-.06, u+w/2+.06, p+y-.07, p+y), (u-w/2-.06, u+w/2+.06, p+y+h, p+y+h+.07)):
                    f.quad(marco, a, b, c, e, d+.08, o.near)


def palma(t, x, z, h, high, r):
    """Small palm: a thin trunk and eight arched fronds."""
    t.near.post(('Concrete', '8a8071'), (x, z), (x, z), h, h+high, .1, .07, 5)
    y = h+high
    for k in range(8):
        a = pi*k/4+scene.rng.uniform(-.2, .2)
        c, s, up = cos(a), sin(a), scene.rng.uniform(.35, .7)*r
        rib = [(0, 0), (.45*r, up), (.85*r, up*.7), (r*1.1, 0)]
        for (d, h0), (e, g) in zip(rib, rib[1:]):
            w = .16*r
            for m in (-1, 1):
                pts = [(x+c*d, z+s*d, y+h0), (x+c*e, z+s*e, y+g), (x+c*e-s*w*m, z+s*e+c*w*m, y+g-.14*r), (x+c*d-s*w*m, z+s*d+c*w*m, y+h0-.14*r)]
                t.near.face(('Foliage', HOJA[k % 3], 'leaf'), *(pts if m > 0 else pts[::-1]), uv=[(0, 0), (.5, 0), (.5, .4), (0, .4)])


def seto(t, f, u0, u1, d0, d1, y, h=.8, cae=.0):
    """Planter green on top of a parapet; cae hangs over the edge."""
    for a, b in zip(pasos(u0, u1, 1.6), pasos(u0, u1, 1.6)[1:]):
        k = scene.rng.uniform(.6, 1.15)
        f.box(('Foliage', scene.rng.choice(HOJA), 'leaf'), a, b, y-cae, y+h*k, d0, d1, t.near)


def redondo(a, c, b, t, n=5):
    """Circular rounding of corner c between a and b, starting t metres before it."""
    u, v = [[(q[i]-c[i])/dist(q, c) for i in (0, 1)] for q in (a, b)]
    w = ((1-(u[0]*v[0]+u[1]*v[1]))/2)**.5
    p, q = [(c[0]+e[0]*t, c[1]+e[1]*t) for e in (u, v)]
    out = []
    for i in range(n+1):
        s = i/n
        k = (1-s)**2, 2*s*(1-s)*w, s*s
        out.append(tuple(sum(m*x[j] for m, x in zip(k, (p, c, q)))/sum(k) for j in (0, 1)))
    return out


def comba(a, b, flecha, n=8):
    """Plan points of a bow from a to b that swells to the left of the walk, out of a ccw ring."""
    size = dist(a, b)
    m = (b[1]-a[1])/size, -(b[0]-a[0])/size
    out = []
    for i in range(n+1):
        s, k = i/n, flecha*(1-(2*i/n-1)**2)
        out.append((a[0]+(b[0]-a[0])*s+m[0]*k, a[1]+(b[1]-a[1])*s+m[1]*k))
    return out


def plan(f, puntos):
    """Plan points as (u, d) on a front, left to right."""
    out = [((x-f.p[0])*f.a[0]+(z-f.p[1])*f.a[1], (x-f.p[0])*f.n[0]+(z-f.p[1])*f.n[1]) for x, z in puntos]
    return out if out[0][0] < out[-1][0] else out[::-1]


def sin_muro(ring, *tramos):
    """Edge numbers of a ring that belong to the given chains of plan points."""
    pares = {frozenset((tuple(p), tuple(q))) for t in tramos for p, q in zip(t, t[1:])}
    return {i for i, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])) if frozenset((p, q)) in pares}


# w342631441: four rounded glass corners between grey piers ------------------
o = Torre('w342631441', 'Torre de esquinas curvas')
GRIS, TEAL, CLARO = ('Concrete', 'b4b6c3'), ('Glass', '4d7f84'), ('Concrete', 'e4e5e6')
so, no, ne, se = (326.53, -267.44), (322.49, -282.86), (351.15, -292.64), (353.2, -265.0)
nn = (343.79, -292.74)
A1, A2 = redondo(nn, ne, se, 5.2), redondo(ne, se, so, 4.8)
A3 = redondo(se, so, no, 3.0, 4)
R = ccw([no, nn, *A1, *A2, *A3])
PB = 8.8
P, techo_y = pisos(PB, 30), PB+30*ALTO
E1, S1 = o.cara(ne, se), o.cara(se, so)
ub = plan(E1, A1)[0][0]
e0, e1, s0, s1 = plan(E1, A2)[-1][0], ub, plan(S1, A3)[-1][0], plan(S1, A2)[0][0]
abre = sin_muro(R, A1, A2, A3, [A1[-1], A2[0]], [A2[-1], A3[0]])
caras = o.masa(R, PB, techo_y+1.4, CLARO, abre, 1.4, bajo=('Concrete', '8d8f98'), tope=GRIS)
# East face: glass corner, balcony, grey pier, service slot, large glass bay.
h = [logia(o, E1, e0+.9, e0+6.1, P, CLARO, 1.5, .12, reja=None, tope=2.7, vidrio=('Glass', '3c5a60'), cerradas=.06),
     franja(o, E1, e0+9.5, e0+10.3, P, 1.9, 2.5, CLARO, 1, hondo=.3, parte=0, lejos=False)]
muro(o, E1, CLARO, PB, techo_y+1.4, h, e0, e0+10.7)
# South face: windows, balcony, white panels with a slot, grey pier.
h = [franja(o, S1, s0+2.3, s0+7.6, P, .95, 2.45, CLARO, 4, hondo=.5),
     logia(o, S1, s0+8.0, s0+12.2, P, CLARO, 1.5, .9, tope=2.7, cerradas=.04),
     franja(o, S1, s0+14.9, s0+15.5, P, 1.9, 2.5, CLARO, 1, hondo=.3, parte=0, lejos=False)]
muro(o, S1, CLARO, PB, techo_y+1.4, h, s0, s0+15.6)
for f, a, b in ((E1, e0, e0+.75), (E1, e0+6.25, e0+9.3), (S1, s0, s0+2.1), (S1, s0+15.6, s1)):
    banda(o.core, f, GRIS, a, b, PB, techo_y+1.4, 0, .3)
for y in P[1:]:
    banda(o.mid, S1, CLARO, s0+12.4, s0+15.5, y-.22, y-.04, 0, .14)
# Glass corners. The north one starts on the east face.
for f, linea in ((E1, [(e0+10.7, 0), ((e0+10.7+ub)/2, 0), *plan(E1, A1)]), (S1, plan(S1, A2)), (S1, plan(S1, A3))):
    curva(o, f, linea, P, .55, 2.55, CLARO, TEAL, cortinas=[('Glass', c) for c in ('7f8f6a', '93a08a', '5f9aa6', '34585e')], parte=.3, lejos=(0, 4, 7) if f is E1 else None if linea[0][0] > 9 else (0, len(linea)-1))
    faja(o, f, GRIS, linea, PB, P[0]+.55)
    faja(o, f, GRIS, linea, P[-1]+2.55, techo_y+1.4)
# North and west: the window rhythm goes on, nothing else.
for f, n, u1 in ((o.cara(no, nn), 4, None), (o.cara(so, no), 2, dist(so, no)-3)):
    callada(o, f, P, CLARO, PB, techo_y+1.4, n, 3.4, u1=u1)
# Crown: set back stair box with a thin rod.
q = rect(E1, 9, 17, -12, -5)
prisma(o.core, CLARO, q, o.floor+techo_y, o.floor+techo_y+4.6)
x, z = E1.at(13, 0, -8)[:2]
o.core.post(BARRA, (x, z), (x, z), o.floor+techo_y+4.6, o.floor+techo_y+5.5, .08, .04, 5)
# Ground: lobby glass behind round columns, stone pier, canopy that rises to the street, planted stone wall.
B = ccw(Polygon(R).buffer(-1.2, join_style='mitre').difference(Polygon(rect(E1, -9, 40, -4.2, 9))).exterior.coords)
PIEDRA, LOBBY = ('Concrete', '858582'), 3.3
for f in o.frentes(B):
    este = abs(f.n[0]*E1.n[0]+f.n[1]*E1.n[1]) > .98 and f.n[0] > 0
    f.quad(CLARO if este else GRIS, 0, f.width, 6.9 if este else o.pie, PB)
    if este:
        f.quad(PIEDRA, 0, f.width, o.pie, LOBBY)
        f.quad(HUECO, 0, f.width, LOBBY, 6.9)
        rayas(o.near, f, MARCO, pasos(.1, f.width-.1, 2.0), LOBBY, 6.9, .06, .08)
        for h in (4.5, 5.7, 6.82):
            f.quad(MARCO, 0, f.width, h-.04, h+.04, .07, o.near)
for f, u, d in ((E1, 3.9, -.75), (E1, 17.5, -2.4), (E1, ub-1, -1.6), (E1, ub+2.6, -3.2), (S1, s1+1, -1.8)):
    c = f.at(u, 0, d)[:2]
    o.mid.post(('Concrete', 'bcc3d2'), c, c, o.floor+o.pie, o.floor+PB-.06, .5, .5, 12, False)
S1.quad(GRIS, 0, s0+19, o.pie, PB, -1.1)
# White side block with a dark window beside the corner.
S1.box(CLARO, s1-8.5, s1-1.6, o.pie, 8.2, -1.05, -.25, back=True)
S1.quad(HUECO, s1-6.4, s1-2.2, 3.4, 6.6, -.2)
rayas(o.near, S1, MARCO, pasos(s1-6.35, s1-2.25, 1.35), 3.4, 6.6, -.17, .07)
S1.quad(MARCO, s1-6.4, s1-2.2, 5.0, 5.08, -.16, o.near)
# Stone pier that widens upward.
pie = [E1.at(u, 1.0, d) for u, d in ((7.4, -2.6), (8.3, -2.6), (8.3, -.6), (7.4, -.6))]
alto_p = [E1.at(u, PB-.12, d) for u, d in ((7.0, -2.8), (8.9, -2.8), (8.9, .5), (7.0, .5))]
o.core.solid(PIEDRA, pie, alto_p)
# Canopy: a light slab that climbs towards the street, two rows of cube lights under it.
def cub(u, d, e=0):
    return E1.at(u, 6.35-.03*d+e, d)
ca = [(9.3, -1), (16.2, -1), (16.2, 7.0), (9.3, 7.0)]
o.core.solid(('Concrete', 'c9ccd6'), [cub(u, d) for u, d in ca], [cub(u, d, .55) for u, d in ca])
for i, d in enumerate(pasos(.6, 6.6, 1.0)):
    for u in (10.2, 11.8, 13.4):
        v = u+.35*(i % 2)
        o.mid.solid(('Concrete', 'f0f1f2'), [cub(a, b, -.3) for a, b in ((v, d-.3), (v+.6, d-.3), (v+.6, d+.3), (v, d+.3))], [cub(a, b, -.02) for a, b in ((v, d-.3), (v+.6, d-.3), (v+.6, d+.3), (v, d+.3))])
# Dark stairs up to the lobby with two hand rails.
g = lambda u, d: suelo(o, E1, u, d)
abajo = g(14, 4.5)
n_e = max(4, round((LOBBY-abajo)/.17))
for i in range(n_e):
    E1.box(('Concrete', '5c5d60'), 10.4, 16.4, o.pie, LOBBY-(LOBBY-abajo)*i/n_e, -3+.01*i, .2+.32*i, back=True, part=o.mid if i != n_e-1 else o.core)
for u in (12.2, 14.6):
    for h in (.5, .95):
        o.near.tube(BARRA, [E1.at(u, LOBBY+h, 0), E1.at(u, abajo+h, .2+.32*n_e)], .03, 5)
    for k in range(4):
        s = k/3
        y = LOBBY+(abajo-LOBBY)*s
        o.near.tube(BARRA, [E1.at(u, y-.1, (.2+.32*n_e)*s), E1.at(u, y+.95, (.2+.32*n_e)*s)], .03, 5)
# Stone planter with greenery that hangs over its face.
for a, b, d in ((-1.6, 4.4, 1.5), (4.4, 10.3, 2.3)):
    alto_j = 4.5
    E1.box(PIEDRA, a, b, o.pie, alto_j, -1.0, d, back=True)
    for y in pasos(alto_j-1.75, alto_j-.35, .46):
        E1.quad(shade_c(PIEDRA, .7), a, b, y-.02, y+.02, d+.02, o.near)
    for u in pasos(a, b, .75)[:-1]:
        k = scene.rng.uniform(.5, .95)
        E1.box(('Foliage', scene.rng.choice(('6c8a34', '7d9a3a', '567c36')), 'leaf'), u+.04, u+.71, alto_j-k, alto_j+.35, d-.9, d+.22, o.near)
# Black gates of slanted slats in front of it, white gate towards the north.
for a, b, d in ((3.0, 5.4, 3.3), (5.6, 8.0, 3.5)):
    y = g((a+b)/2, d)
    for u in (a, b):
        E1.box(MARCO, u-.05, u+.05, y-.3, y+2.1, d-.05, d+.05, o.near, back=True)
    for h in pasos(.2, 1.9, .24):
        o.near.face(MARCO, *[E1.at(u, y+v, d) for u, v in ((a, h-.05), (b, h+.1), (b, h+.2), (a, h+.05))])
b0 = g(21, 4)
for u in (18.9, 21.7, 24.6):
    E1.box(BLANCO, u-.15, u+.15, b0-.6, b0+2.5, 3.5, 3.8, back=True)
E1.box(BLANCO, 18.9, 24.6, b0+2.3, b0+2.5, 3.55, 3.75, back=True)
for a, b in ((19.1, 21.5), (21.9, 24.4)):
    E1.quad(('Metal', 'c5c6c4'), a, b, b0, b0+2.3, 3.6)
    for h in pasos(.15, 2.15, .18):
        E1.quad(('Metal', '9a9c9b'), a, b, b0+h-.02, b0+h+.02, 3.63, o.near)
# Cream garden wall and the small red awning on the south side.
TIERRA = ('Concrete', 'd9c6a0')
S1.box(TIERRA, s0+3, s0+17, o.pie, suelo(o, S1, s0+10, 3)+1.3, 2.4, 2.7)
seto(o, S1, s0+3.2, s0+16.8, 1.2, 2.35, suelo(o, S1, s0+10, 3)+.7, .9)
S1.quad(HUECO, s0+1.5, s0+3.8, 1.4, 2.7, -1.06)
o.core.face(('Concrete', '7c4a34'), *[S1.at(u, y, d) for u, y, d in ((s0+1.1, 2.6, -.2), (s0+4.2, 2.6, -.2), (s0+4.2, 3.5, -1.08), (s0+1.1, 3.5, -1.08))])
for u, d in ((18.6, 6.6), (21.0, 6.2), (23.8, 5.6), (17.9, 2.2), (-2.4, .6)):
    x, z = E1.at(u, 0, d)[:2]
    palma(o, x, z, o.floor+g(u, d)-.1, 2.6+.3*(u % 3), 1.7)


# w342631455: white slab tower with a tan balcony panel, on a six level podium
o = Torre('w342631455', 'Torre del panel ocre')
B, OCRE, MALLA = ('Concrete', 'e3e0d8'), ('Concrete', 'c9a97c'), ('Glass', '8d9a98')
w, n, e, s = (342.0, -316.4), (361.7, -332.8), (382.3, -315.4), (362.9, -298.8)
P0 = 21.7
P, alta, baja = pisos(P0, 31), P0+31*ALTO+1.2, P0+30*ALTO-.3
NO, NE, SE, SO = o.frentes([w, n, e, s])
# Two heights: the blank west strip and the east end stop short of the main roof.
cs, ce = SO.at(7.9, 0)[:2], SE.at(20.2, 0)[:2]
cn, co = NE.at(5.2, 0)[:2], NO.at(18, 0)[:2]
centro = ccw([co, n, cn, ce, s, cs])
o.masa(centro, P0, alta, B, {i for i in range(6) if i not in {ccw(centro).index(cs), ccw(centro).index(cn)}}, 1.2)
for ring in (ccw([w, co, cs]), ccw([cn, e, ce])):
    o.masa(ring, P0, baja, B, set(range(3)), 1.0)
# South west: tan strip, angled balconies, loggias with side lights, two part windows.
L = [(8.1, 1.0), (10.8, 1.25), (14.4, .35)]
h = [logia(o, SO, 8.1, 14.4, P, B, 1.5, linea=L, losa_c=B, cerradas=.06),
     logia(o, SO, 15.3, 18.2, P[:-1], B, 1.6, .05, .8, puertas=2, cerradas=.12),
     franja(o, SO, 18.7, 20.0, P[:-1], .9, 2.4, B, 1),
     franja(o, SO, 20.9, 26.6, P[:-1], .85, 2.45, B, 4, vuelo=.14, hondo=.35),
     (15.3, 20.0, P[-1]+.3, P[-1]+2.9, 1.6), (20.9, 26.6, P[-1]+.3, P[-1]+2.9, 1.6)]
muro(o, SO, B, P0, alta, h, 7.9)
for a, b in ((15.3, 20.0), (20.9, 26.6)):
    SO.quad(HUECO, a, b, P[-1]+.3, P[-1]+2.9, -1.55)
muro(o, SO, B, P0, baja, (), 0, 7.9)
banda(o.core, SO, OCRE, 2.6, 7.7, P0, P[28]+.4, 0, .1)
for u in (15.0, 20.45, 26.95):
    banda(o.mid, SO, B, u-.16, u+.16, P0, alta-.4, 0, .3)
# South east: pale beige panel with square windows and twin round balconies above open galleries.
k = 11
SE.quad(B, 0, SE.width-5.3, P[27], alta)
muro(o, SE, B, P0, P[k]-.5, [logia(o, SE, 11.6, 17.4, P[:k], B, 1.6, .12, 1.0, puertas=2, tope=2.6)], 0, 20.2)
SE.quad(B, 0, 20.2, P[k]-.5, P[27])
muro(o, SE, B, P0, baja, [franja(o, SE, 21.1, 24.9, P[:24], .8, 2.2, B, 2, vuelo=.35, hondo=.5)], 20.2)
ventanitas(o, SE, [23.0], P[24:30], .95, .95, 1.3)
for y in P[:k]:
    for u in (13.3, 14.5, 15.7):
        SE.quad(NEGRO, u-.11, u+.11, y+.42, y+.64, .135, o.near)
for lo, hi, d, a, b in ((P[k]-.5, P[k]-.1, .25, 7.6, 18.4), (P[k]-.1, P[27]+.3, .5, 7.2, 18.8)):
    banda(o.core, SE, ('Concrete', 'c6bfb2'), a, b, lo, hi, 0, d)      # paler than the strip round the corner
for y in P[k:27]:
    SE.quad(HUECO, 8.3, 9.4, y+.9, y+2.1, .56, o.mid)
    SE.quad(B, 8.2, 9.5, y+.8, y+.88, .58, o.near)
for a in (11.0, 14.6):
    balcon(o, SE, a, a+3.1, P[k:27], B, 1.15, .95, 6, 1.5, .5)
for y in P[27:30]:
    SE.quad(HUECO, 11.6, 17.4, y+.9, y+2.6, .06, o.mid)
    banda(o.mid, SE, B, 11.5, 17.5, y+.1, y+.9, 0, .58)
SE.quad(HUECO, 14.2, 18.6, P[30]+.5, P[30]+2.7, .06, o.mid)
rayas(o.near, SE, MARCO, pasos(14.25, 18.55, .85), P[30]+.5, P[30]+2.7, .08, .07)
# North east: bowed balconies, tan rib with a slot, white pier, angled balconies.
muro(o, NE, B, P0, baja, [logia(o, NE, 1.3, 7.3, P[:-1], B, 1.5, linea=arco(1.3, 7.3, 1.2, 6, .1), cerradas=.1),
                       franja(o, NE, 10.2, 11.6, P[:-1], .3, 2.7, B, 1, hondo=1.0, vidrio=HUECO),
                       franja(o, NE, 13.0, 15.8, P[:-1], .9, 2.3, OCRE, 2, vuelo=.12),
                       logia(o, NE, 17.0, 21.2, P[:-1], B, 1.4, linea=[(17.0, .3), (19.4, 1.15), (21.2, .5)], puertas=2, cerradas=.05)], 0, NE.width-5.2)
NE.quad(B, NE.width-5.2, NE.width, P0, alta)
banda(o.core, NE, OCRE, 7.6, 10.0, P0, baja-1, 0, .25)
ventanitas(o, NE, [NE.width-3.3], P[:-1], 1.0, .9, 1.3, 0, BARRA)
# North west: bowed bay half glazed, pier with small windows, recess, angled balconies.
muro(o, NO, B, P0, alta, [logia(o, NO, 1.0, 7.2, P, B, 1.4, linea=arco(1.0, 7.2, .9, 6, .12), cerradas=.25),
                          franja(o, NO, 7.5, 11.4, P, .7, 2.6, B, 2, vuelo=.12, hondo=.3),
                          franja(o, NO, 14.6, 17.7, P, .4, 2.6, B, 2, hondo=1.1)], 0, 18)
muro(o, NO, B, P0, baja, [logia(o, NO, 18.9, 25.2, P[:-1], B, 1.5, linea=[(18.9, .15), (20.8, 1.2), (25.2, 1.0)], cerradas=.05)], 18)
ventanitas(o, NO, [13.1], P, 1.0, .9, 1.2, 0, BARRA)
banda(o.core, NO, OCRE, 11.7, 12.3, P0, alta-.5, 0, .14)
# Podium on the mapped outline: white street front, tan sides. Positions from a joint fit of three pictures.
pod = ccw([w, n, e, s])
o.masa(pod, o.pie-1.5, P0, B, {0, 1, 2, 3}, 1.0, SUELO)
NO.quad(B, 0, NO.width, o.pie-1.5, P0)
F, S2 = SE, SO
W_, PISO = F.width, 3.7
# The street scene paitillacalles lays a nearly level floor before this front. Garage mouth and steps start from it.
BOCA, ATRIO = (3.7, 8.4, 2.0, 5.6), 3.3
muro(o, F, B, o.pie-1.5, P0, [(2.4, 7.0, 10.5, 18.2, .25), (9.7, 15.8, 10.5, 12.9, 3), (*BOCA, 4), (16.8, 21.6, PISO, 6.9, 4)])
PALIDO = ('Glass', 'a9b4b6')
F.quad(PALIDO, 2.4, 7.0, 10.5, 18.2, -.24)
rayas(o.near, F, BARRA, pasos(2.4, 7.0, .29), 10.5, 18.2, -.2, .035)
for y in pasos(10.5, 18.2, .29):
    F.quad(BARRA, 2.4, 7.0, y-.018, y+.018, -.18, o.near)
for a, b, c, g, r in ((9.7, 15.8, 10.5, 12.9, 2.9), (*BOCA, 3.9), (16.8, 21.6, PISO, 6.9, 3.9)):
    F.quad(NEGRO, a, b, c, g, -r)
lado(o.core, F, OCRE, 16.84, PISO, 6.9, -3.9, .03, False)
lado(o.core, F, OCRE, 21.56, PISO, 6.9, -3.9, .03)
techo(o.core, F, shade_c(OCRE, .7), 16.84, 21.56, -3.9, .03, 6.87)
F.quad(('Metal', '6a6d6c'), 17.2, 21.2, 6.2, 6.9, -3.8, o.mid)
c = F.at(6.9, 0, -.6)[:2]
o.mid.post(B, c, c, o.floor+BOCA[2], o.floor+BOCA[3], .32, .32, 10, False)
for y in (8.4, 13.6, 17.6):
    for a, b in ((0, 2.4), (7.0, W_)) if 10.5 < y < 18.2 else ((0, W_),):
        F.quad(shade_c(B, .8), a, b, y-.02, y+.02, .02, o.near)
F.box(OCRE, 2.65, 6.65, 10.5, 15.05, 0, 1.0)
for u in pasos(2.9, 6.4, .7):
    F.quad(shade_c(OCRE, .8), u-.05, u+.05, 12.2+(u*7 % 1.5), 15.0, 1.015, o.near)
# Raised tan volume, turned from the wall, that ends at the line of the north east side.
d = dist(n, e)
c1 = (e[0]+(e[0]-n[0])/d*2.9, e[1]+(e[1]-n[1])/d*2.9)
uc, dc = [v for v in plan(F, [c1, n]) if v[1] > 0][0]
giro = [(15.8, .12), (uc, dc), (W_, .01)]
alas = [(15.8, 10.65, 14.0), (uc, 11.25, 15.05), (W_, 11.25, 15.05)]
for k in (0, 1):
    (a, b), (c, g) = giro[k], giro[k+1]
    (_, l0, h0), (_, l1, h1) = alas[k], alas[k+1]
    o.core.face(OCRE, F.at(c, l1, g), F.at(a, l0, b), F.at(a, h0, b), F.at(c, h1, g))
lado(o.core, F, OCRE, 15.8, 10.65, 14.0, 0, .12)
o.core.face(OCRE, *[F.at(u, y, v) for (u, v), y in zip(giro, (14.0, 15.05, 15.05))][::-1])
o.core.face(shade_c(OCRE, .7), *[F.at(u, y, v) for (u, v), y in zip(giro, (10.65, 11.25, 11.25))])
F.quad(OCRE, 16.9, W_, 6.9, 11.3, .035)
F.quad(OCRE, 21.6, W_, o.pie-1.5, 6.9, .035)
# Round tan entrance: five square windows over dark doors, planting at its foot.
def tambor(u):
    return 3.4*max(0, 1-((u-12.9)/4.3)**2)**.5
def piel(part, color, a, b, y0, y1, e=0, m=3):
    cinta(part, F, color, [(a+(b-a)*i/m, tambor(a+(b-a)*i/m)+e) for i in range(m+1)], y0, y1)
piel(o.core, OCRE, 8.6, 17.2, PISO-1.5, 10.9, 0, 12)
o.core.face(SUELO, *[F.at(8.6+8.6*i/12, 10.9, tambor(8.6+8.6*i/12)) for i in range(12, -1, -1)])
for a, b in ((8.75, 9.05), (10.1, 10.95), (12.45, 13.35), (14.85, 15.7), (16.75, 17.05)):
    piel(o.mid, HUECO, a, b, 7.5, 8.75, .06, 2)
    piel(o.near, shade_c(OCRE, .75), a-.04, b+.04, 7.42, 7.5, .09, 2)
for a, b in ((10.1, 13.3), (14.6, 16.9)):
    piel(o.core, HUECO, a, b, PISO+.35, 6.75, .06, 4)
    for u in pasos(a, b, .8):
        piel(o.near, MARCO, u-.04, u+.04, PISO+.35, 6.75, .09, 1)
    piel(o.near, MARCO, a, b, 5.9, 5.98, .09, 4)
for y in (6.95, 9.4):
    piel(o.near, shade_c(OCRE, .8), 8.7, 17.1, y, y+.04, .03, 12)
for a, b in ((9.6, 11.2), (11.4, 13.8), (14.6, 16.4)):
    for u in pasos(a, b, .8)[:-1]:
        F.box(('Foliage', scene.rng.choice(HOJA), 'leaf'), u, u+.75, ATRIO-.1, PISO+.45, tambor(u+.4)+.15, tambor(u+.4)+.8, o.near)
# Forecourt: paved platform, four low wide steps, two ringed columns with a metal crown, planter at the corner.
CLARA = ('Concrete', 'cbbd9f')
F.box(CLARA, 8.6, 16.6, o.pie-1.5, ATRIO, 0, 5.6)
n_e = 4
for i in range(n_e):
    F.box(CLARA, 8.6-.15*i, 16.6+.15*i, o.pie-1.52-.02*i, ATRIO-.01-.17*(i+1), 5.6, 6.0+.36*i, o.core if i == n_e-1 else o.mid)
# Driveways that slope from the garage doors to the street.
for a, b, h, alto in ((BOCA[0], BOCA[1]-.3, 4.0, BOCA[2]), (16.7, 22.4, 7.5, PISO)):
    fin = suelo(o, F, (a+b)/2, h)
    o.core.solid(('Concrete', 'a9a59b'), [F.at(u, o.pie-1.5, d) for u, d in ((a, 0), (b, 0), (b, h), (a, h))], [F.at(u, y, d) for u, y, d in ((a, alto-.01, 0), (b, alto-.01, 0), (b, fin+.03, h), (a, fin+.03, h))])
for u, v in ((9.0, 4.9), (13.6, 4.9)):
    c = F.at(u, 0, v)[:2]
    o.mid.post(OCRE, c, c, o.floor+ATRIO, o.floor+8.0, .27, .27, 8, False)
    for y in pasos(4.4, 7.4, .6):
        o.near.post(MARCO, c, c, o.floor+y, o.floor+y+.05, .285, .285, 8, False)
    o.near.post(BARRA, c, c, o.floor+8.0, o.floor+8.25, .1, .1, 6)
    for r, y in ((.55, 8.55), (.3, 8.3)):
        giros = [(u+r*cos(radians(a)), v+r*sin(radians(a))) for a in range(0, 361, 45)]
        for (a, b), (g, h) in zip(giros, giros[1:]):
            o.near.tube(BARRA, [F.at(a, y, b), F.at(g, y, h)], .025, 4)
    for a in range(0, 360, 60):
        o.near.tube(BARRA, [F.at(u, 8.05, v), F.at(u+.55*cos(radians(a)), 8.55, v+.55*sin(radians(a)))], .02, 3)
F.box(CLARA, .6, 3.4, o.pie-1.5, PISO+.7, 0, 1.7)
seto(o, F, .8, 3.2, .2, 1.55, PISO+.6, .6)
for u, v, h in ((1.0, .9, 3.4), (2.2, 1.0, 2.6), (1.6, .8, 4.2)):
    palma(o, *F.at(u, 0, v)[:2], o.floor+PISO+.6, h, 1.3)
# North east side: tan wall with two slots near its far end. South west side: tan wall.
NE.quad(OCRE, 0, NE.width, o.pie-1.5, P0)
far_end = 0 if dist(NE.at(0, 0)[:2], n) > 1 else 1
for lo, hi in ((16.1, 19.6), (12.1, 13.8)):
    u = NE.width-1.6 if far_end == 0 else 1.6
    NE.quad(HUECO, u-.28, u+.28, lo, hi, .06, o.mid)
o.core.face(OCRE, *[(*q, o.floor+y) for q, y in ((c1, 11.25), (e, 11.25), (e, 15.05), (c1, 15.05))])
# South west side: the tan wall covers the street half, open decks run down beside it.
S2.quad(OCRE, 10.6, S2.width, o.pie-1.5, P0)
muro(o, S2, B, o.pie-1.5, P0, [(.6, 10.0, 3.2, P0-.5, 3)], 0, 10.6)
S2.quad(NEGRO, .6, 10.0, 3.2, P0-.5, -2.95)
for y in pisos(3.2, 6):
    banda(o.mid, S2, B, .6, 10.0, y+(.9 if y < 4 else 0), y+1.05+(.9 if y < 4 else 0), -2.9, -.02, False)
for u in (3.7, 6.9):
    S2.box(B, u-.2, u+.2, 3.2, P0-.5, -.7, -.3, o.mid, back=True)
# Planting that hangs over the roof edge.
seto(o, F, .2, 9.5, -1.3, .12, P0-.2, .9, .35)
seto(o, F, 21.5, 25.3, -1.3, .12, P0-.2, 1.1, .3)
seto(o, S2, S2.width-9, S2.width-.3, -1.3, .1, P0-.2, 1.08, .25)
for i, u in enumerate(pasos(1.6, 24, 4.4)):
    palma(o, *F.at(u, 0, -1.1)[:2], o.floor+P0-1, 1.6+.5*(i % 3), 1.9)
for i, u in enumerate(pasos(13, 26, 4.1)):
    palma(o, *S2.at(u, 0, -1.0)[:2], o.floor+P0-1, 2.0+.4*(i % 2), 1.9)


# w342631457 and w336197252: cream twins that share planted parking decks ------
CREMA, CREMA2, VERDE = ('Concrete', 'e3d8c3'), ('Concrete', 'e7e3d9'), ('Concrete', '7f9c94')
GRISV, P5 = ('Glass', '343b42'), 16.5


def cubiertas(o, f, u0, u1, color, hondo=3.0):
    """Five open parking levels between the ground and the shaft."""
    f.quad(NEGRO, u0, u1, o.pie, P5, -hondo)
    for i in range(5):
        y = 3.3*i+1.95
        banda(o.core, f, color, u0, u1, y, y+1.25, -hondo, 0, False)
    for u in pasos(u0, u1, 7):
        f.box(color, max(u0, min(u-.3, u1-.6)), max(u0+.6, min(u+.3, u1)), o.pie, P5-.3, -.9, -.3)


o = Torre('w336197252', 'Torre crema del frente curvo')
R = [(342.4, -328.5), (331.6, -321.6), (336.3, -318.1), (328.2, -311.6), (323.7, -314.8), (309.2, -304.1), (290.2, -320.3), (321.7, -347.0)]
R = ccw(o.ring)
P = pisos(P5, 32)
alto = P5+32*ALTO
k0 = min(range(8), key=lambda i: dist(R[i], (342.4, -328.5)))
R = R[k0:]+R[:k0]
E = o.frentes(R)
# Six metres of sky separate the shafts, above the podium that joins them.
corte1, corte2 = E[6].at(35.4, 0)[:2], E[4].at(6, 0)[:2]
Rt = ccw(R[:5]+[corte2, corte1]+R[7:])
Rt = Rt[Rt.index(R[0]):]+Rt[:Rt.index(R[0])]
o.masa(Rt, P5, alto+1.0, CREMA2, {0, 2, 4, 6, 7} | sin_muro(Rt, [corte1, corte2]), 1.0, bajo=CREMA2)
o.plano(o.core, SUELO, R, P5-.14)
f = E[6]
huecos = [franja(o, f, a, b, P, .6, 2.55, CREMA2, 4, vuelo=.22, hondo=.3, vidrio=GRISV) for a, b in ((.4, 6.6), (28.8, 35.0))]
muro(o, f, CREMA2, P5, alto+1.0, huecos[:1], 0, 7.9)
muro(o, f, CREMA2, P5, alto+1.0, huecos[1:], 27.5, 35.4)
bow = arco(7.9, 27.5, 2.6, 8, 0)
curva(o, f, bow, P, .55, 2.6, CREMA2, GRISV, .16, MARCO, ranura=False, lejos=(0, 4, 8))
cinta(o.core, f, CREMA2, bow, P5-.4, P5+.55)
faja(o, f, CREMA2, bow, P[-1]+2.6, alto+1.9, .2)
o.plano(o.core, SUELO, [f.at(u, 0, d)[:2] for u, d in bow], alto+.3)
# Heavy ribs only at both edges of the bow, a projecting cornice over it and over the bays beside it.
for a in (6.75, 27.55):
    banda(o.core, f, CREMA2, a, a+1.1, P5-.4, alto+1.5, 0, .75)
for a, b in ((.05, 6.75), (28.65, 35.35)):
    banda(o.mid, f, CREMA2, a, b, alto+.45, alto+1.0, 0, .6)
faja(o, f, CREMA2, bow, alto+.9, alto+1.35, .65, o.mid)
# Beige south west end with its columns of small windows (seen from the air).
e = o.cara(corte2, corte1)
muro(o, e, CREMA, P5, alto+1.0)
ventanitas(o, e, [2.2, e.width-2.4], P, 1.0, .7, .9)
ventanitas(o, e, [e.width/2], P, 1.3, .6, .6)
for a, b, h, d in ((9, 15, 3.4, -9), (18, 22.5, 2.4, -8), (25, 29, 4.2, -10)):
    f.box(CREMA, a, b, alto, alto+h, d-3.5, d, back=True)
for u in (10, 13, 26.5):
    c = f.at(u, 0, -10.5)[:2]
    o.near.post(BARRA, c, c, o.floor+alto+2, o.floor+alto+5.6, .05, .04, 5)
# North east: round balconies, deep openings, small windows, balconies, corner glass.
f = E[7]
muro(o, f, CREMA2, P5, alto+1.0, [franja(o, f, 6.0, 9.4, P, .5, 2.5, CREMA2, 2, hondo=.9),
                                franja(o, f, 22.4, 27.3, P, .6, 2.55, CREMA2, 3, vuelo=.22, hondo=.3, vidrio=GRISV)])
balcon(o, f, 2.9, 5.5, P, CREMA2, 1.1, .95, 5, 1.3)
balcon(o, f, 17.6, 20.8, P, CREMA2, 1.0, .9, 5, 1.9)
ventanitas(o, f, [1.4], P, .9, 1.0, 1.4)
ventanitas(o, f, [13.2], P[:26]+P[29:30], 1.1, .8, .8)
for y in (*P[26:29], *P[30:]):
    f.quad(HUECO, 11.6, 14.9, y+1.0, y+2.3, .06, o.mid)
    f.quad(MARCO, 13.2, 13.3, y+1.0, y+2.3, .08, o.near)
f.box(CREMA2, 10.4, 16.4, alto+1.0, alto+2.6, -4, 0)
f.box(CREMA2, 17.2, 19.2, alto+1.0, alto+3.6, -4, 0)
# South east: wide grey windows, wing end with small windows, recess, balconies.
f = E[4]
muro(o, f, CREMA, P5, alto+1.0, [franja(o, f, 7.4, 13.4, P, .8, 2.35, CREMA, 3, hondo=.2, vidrio=GRISV)], 6)
ventanitas(o, f, [6.7, 14.6], P, 1.1, .6, .7)
f = E[2]
muro(o, f, CREMA2, P5, alto+1.0)
ventanitas(o, f, [1.5], P, .7, .9, 1.6)
ventanitas(o, f, [5.3], P[::2], .9, .65, .7)
ventanitas(o, f, [6.5], P[::2], 1.5, .65, .7)
ventanitas(o, f, [5.0], P[1::2], .9, .65, .7)
ventanitas(o, f, [6.9], P[1::2], 1.5, .65, .7)
ventanitas(o, f, [9.6], P, .6, .8, 1.5)
f = E[0]
muro(o, f, CREMA2, P5, alto+1.0, [franja(o, f, 4.1, 8.6, P, .7, 2.4, CREMA2, 3, vuelo=.12, hondo=.2, vidrio=GRISV),
                                logia(o, f, 9.2, 12.4, P, CREMA2, 1.3, linea=[(9.2, .2), (11.0, 1.1), (12.4, .6)], puertas=2)])
balcon(o, f, .5, 3.6, P, CREMA2, 1.1, .95, 5, 1.6)
# Podium of this half: open decks to the north west, quiet wall elsewhere.
cubiertas(o, E[6], 0, E[6].width, CREMA2)
for i in (5, 7, 0, 1):
    E[i].quad(CREMA2, 0, E[i].width, o.pie, P5)

o = Torre('w342631457', 'Torre crema de la esquina curva')
R = ccw(o.ring)
k0 = min(range(9), key=lambda i: dist(R[i], (290.2, -320.3)))
R = R[k0:]+R[:k0]
P = pisos(P5, 37)
alto = P5+37*ALTO
esquina = redondo(R[7], R[8], R[0], 8.5, 6)
Rc = ccw(R[:8]+esquina)
Rc = Rc[Rc.index(R[0]):]+Rc[:Rc.index(R[0])]
o.masa(Rc, P5, alto+1.1, CREMA, set(range(1, len(Rc)))-{2, 4}, 1.1, bajo=CREMA)
NO, OE, SU, E5, E3, E1 = [o.cara(R[i], R[(i+1) % 9]) for i in (8, 7, 6, 5, 3, 1)]
g = plan(NO, esquina)
muro(o, NO, CREMA, P5, alto+1.1, [logia(o, NO, .7, 3.6, P, CREMA, 1.5, .1, .9, puertas=2),
                                franja(o, NO, 4.6, 10.4, P, .6, 2.5, CREMA2, 3, vuelo=.2, hondo=.3, vidrio=GRISV),
                                logia(o, NO, 11.0, 15.2, P, CREMA, 1.2, linea=arco(11.0, 15.2, .8, 4, .25), puertas=2, cerradas=.1),
                                logia(o, NO, 16.8, 21.0, P, CREMA, 1.2, linea=arco(16.8, 21.0, .8, 4, .25), puertas=2, cerradas=.1)], 0, g[0][0])
banda(o.core, NO, CREMA, 15.5, 16.5, P5, alto+1.6, 0, .9)
curva(o, NO, g, P, .55, 2.6, CREMA2, GRISV, .2, MARCO)
cinta(o.core, NO, CREMA2, g, P5-.4, P5+.55)
faja(o, NO, CREMA2, g, P[-1]+2.6, alto+2.0, .25)
# West and south: only the rhythm goes on.
v = plan(OE, esquina)
callada(o, OE, P, CREMA, P5, alto+1.1, 2, 4.4, u0=v[-1][0], vidrio=GRISV)
callada(o, SU, P, CREMA, P5, alto+1.1, 3, 4.4, vidrio=GRISV)
# East: trapezoid glass bays and round balconies, then the wing with angled balconies.
muro(o, E5, CREMA, P5, alto+1.1)
bahia = [(.5, .03), (1.3, .9), (3.1, .9), (3.9, .03)]
curva(o, E5, bahia, P[:34], .7, 2.3, CREMA, GRISV, .1, MARCO, ranura=False, lejos=(1, 2))
o.core.face(CREMA, *[E5.at(u, P[33]+2.3, d) for u, d in bahia[::-1]])
balcon(o, E5, 4.6, 8.3, P[:34], CREMA2, 1.2, .95, 6, 2.0)
muro(o, E3, CREMA, P5, alto+1.1, [logia(o, E3, 4.2, 10.6, P, CREMA, 1.5, linea=[(4.2, .3), (6.2, 1.2), (7.6, .7), (9.4, 1.3), (10.6, .7)], puertas=4, tope=2.6)])
banda(o.mid, E3, VERDE, 7.3, 7.9, P5, P[25]-.3, -1.4, .55)
banda(o.core, E3, CREMA, 3.9, 11.0, alto-.5, alto+.7, 0, 1.5)
banda(o.mid, E3, CREMA, 4.0, 10.9, alto-.9, alto-.5, 0, 1.1)
muro(o, E1, CREMA, P5, alto+1.1)
for y in P:
    E1.quad(HUECO, 1.5, 3.3, y+.9, y+2.0, .06, o.mid)
    losa(o.mid, E1, CREMA2, [(1.2, .02), (1.6, .45), (2.4, .62), (3.2, .45), (3.6, .02)], y+.35, y+.95)
    techo(o.near, E1, CREMA2, 1.2, 3.6, .03, .5, y+2.05)
ventanitas(o, E1, [5.9, 8.4], P, 1.2, .6, .7)
for u, d, h in ((8, -7, 2.4), (13, -9, 1.9)):
    NO.box(CREMA, u, u+3.2, alto, alto+h, d-3, d)
# Crown seen from the air: dark glass storey, window row, white cap, beige plant house with pipes.
corona = [(.3, .02), (g[0][0], .02), *g[1:-1]]
faja(o, NO, GRISV, corona, alto+1.15, alto+3.6, -.35)
faja(o, NO, CREMA2, corona, alto+3.6, alto+4.3, .3)
faja(o, NO, GRISV, corona, alto+4.3, alto+5.5, -.1)
for i, (a, b) in enumerate(aparte(corona, -.02)):
    NO.box(CREMA2, a-.15, a+.15, alto+4.32, alto+5.48, b-.3, b+.02, o.mid, back=True)
faja(o, NO, CREMA2, corona, alto+5.5, alto+6.2, .25)
NO.box(CREMA, 7, 17, alto, alto+9.6, -11, -4.5, back=True)
NO.box(CREMA, 10, 14, alto+9.6, alto+11.6, -10, -6, back=True)
for u in (8, 9, 15.5, 16.3):
    c = NO.at(u, 0, -5.5)[:2]
    o.near.post(BARRA, c, c, o.floor+alto+9.6, o.floor+alto+11.2, .12, .12, 6)
cubiertas(o, NO, 0, g[0][0], CREMA2)
for f in (SU, E5, E3):
    f.quad(CREMA, 0, f.width, o.pie, P5)
# The decks go round the curved corner.
cinta(o.core, NO, NEGRO, aparte([g[i] for i in (0, 2, 4, 6)], -1.6), o.pie, P5-.4)
for i in range(5):
    y = 3.3*i+1.95
    cinta(o.core, NO, CREMA2, aparte([g[i] for i in (0, 3, 6)], .6), y, y+1.25)
    losa(o.mid, NO, CREMA2, [g[0], *aparte(g, .9)[1:-1], g[-1]], y, y+1.25)
OE.quad(CREMA, v[-1][0], OE.width, o.pie, P5)
# Curved decks towards the access road, with planters that hang over the edge.
tramos = [[(341.3, -327.4), (341.0, -314)], comba((340.5, -306.5), (326, -302.2), 1.6, 5), comba((324.6, -302.9), (310.2, -294.9), 2.1, 5), comba((308.6, -295.2), (300.2, -287.6), .8, 4)]
frente = [p for t in tramos for p in t]
cubierta = ccw(frente+[(299.0, -287.4), (306.2, -294.6), (300.8, -298.0), (309.2, -304.1), (323.7, -314.8), (328.2, -311.6), (336.0, -318.1), (331.6, -321.6)])
V = o.cara(frente[0], frente[-1])
linea = plan(V, frente)
o.plano(o.core, ('Concrete', '6f7a52'), cubierta, P5-.5)
fondo = [(u, d-4.2) for u, d in linea]
cinta(o.core, V, NEGRO, [fondo[0], fondo[5], fondo[9], fondo[-1]], o.pie, P5-.6)
for y, alto_b in ((5.4, 1.2), (8.6, 1.2), (11.8, 1.2), (14.7, 1.9)):
    cinta(o.core, V, CREMA2, linea, y, y+alto_b)
    o.plano(o.mid, CREMA, cubierta, y+.02, False)
    adentro = aparte(linea, -.18)
    cinta(o.mid, V, CREMA2, adentro[::-1], y+.25, y+alto_b)
    for (p, q), (r, s) in zip(zip(linea, linea[1:]), zip(adentro, adentro[1:])):
        o.near.face(CREMA2, *[V.at(u, y+alto_b, d) for u, d in (r, s, q, p)])
    if y < 14:
        for (a, b), (c, e) in zip(linea[6:11], linea[7:12]):
            for k in range(3):
                s0, s1 = k/3, (k+1)/3
                h = scene.rng.uniform(.35, .7)
                pts = [(a+(c-a)*s0, b+(e-b)*s0), (a+(c-a)*s1, b+(e-b)*s1)]
                cinta(o.near, V, ('Foliage', scene.rng.choice(('7d9a3a', '6c8a34', '8aa540')), 'leaf'), [(u, d+.07) for u, d in pts], y+alto_b-h, y+alto_b+.3)
for u, d in (linea[3], linea[8], linea[13]):
    c = V.at(u, 0, d-.7)[:2]
    o.mid.post(CREMA2, c, c, o.floor+o.pie, o.floor+14.7, .38, .38, 10, False)
# Brown glazed lobby behind a canopy band, left without its name.
T = o.cara(frente[8], frente[13])
T.box(CREMA2, 1, T.width-1, 3.5, 4.7, -2.4, .0)
T.quad(('Glass', '54463a'), 1, T.width-1, o.pie, 3.5, -2.0)
rayas(o.near, T, ('Metal', 'a98b62'), pasos(1.1, T.width-1.1, 1.3), o.pie, 3.5, -1.97, .16)
# Dense shrubs on the top deck.
for (a, b), (c, e) in zip(linea[2:], linea[3:]):
    for k in range(2):
        u, d, h = a+(c-a)*(k+.5)/2, b+(e-b)*(k+.5)/2-1.1, scene.rng.uniform(1.06, 2.6)
        x, z = V.at(u, 0, d)[:2]
        r0 = scene.rng.uniform(.7, 1.1)
        tono = ('Foliage', scene.rng.choice(HOJA), 'leaf')
        o.near.post(tono, (x, z), (x, z), o.floor+P5-.1-r0*.8, o.floor+P5+h*.6, r0*.7, r0, 6)
        o.near.post(tono, (x, z), (x, z), o.floor+P5+h*.6, o.floor+P5+h, r0, r0*.35, 6)
for i in range(18):
    (a, b), (c, e) = linea[i % 13], linea[i % 13+1]
    u, d = (a+c)/2+scene.rng.uniform(-.6, .6), (b+e)/2-.9-1.6*(i > 12)
    palma(o, *V.at(u, 0, d)[:2], o.floor+P5-.5, scene.rng.uniform(1.0, 2.8), 1.9)


# w342631434: yellow window stripe, glazed bay that steps out, twin blank north panels
o = Torre('w342631434', 'Torre de la franja amarilla')
B, AMAR, BEIS, CR = ('Concrete', 'e9e7e0'), ('Concrete', 'e2d196'), ('Concrete', 'b9a887'), ('Concrete', 'd8cfba')
R = ccw(o.ring)
k0 = min(range(4), key=lambda i: dist(R[i], (364.8, -153.9)))
R = R[k0:]+R[:k0]
OE, NO, ES, SU = o.frentes(R)
P0 = 11.2
P, alto = pisos(P0, 28), P0+28*ALTO
m1, m2 = ES.at(5.7, 0)[:2], OE.at(OE.width-5.7, 0)[:2]
t1, t2 = ES.at(22.5, 0)[:2], OE.at(OE.width-22.5, 0)[:2]
# The south end stops one storey lower; the middle carries the stair tower.
norte, sur = ccw([m2, R[1], R[2], t1, m1]), ccw([R[0], m2, m1, R[3]])
o.masa(norte, P0, alto+.9, B, sin_muro(norte, [m2, R[1]], [R[1], R[2]], [R[2], t1], [t1, m1]), .9)
o.masa(sur, P0, alto-ALTO+.9, B, sin_muro(sur, [R[0], m2], [m1, R[3]], [R[3], R[0]], [m2, m1]), .9)
sub = P0-3.5
muro(o, ES, B, P0, alto-ALTO+.9, [franja(o, ES, .5, 5.0, P[:-1], .6, 2.4, B, 3, hondo=.2)], 0, 5.7)
q = 13
huecos = [logia(o, ES, 6.0, 12.3, P[:q], B, .8, .65, .8, puertas=4, tope=2.6),
          franja(o, ES, 13.0, 15.1, P[:q+3], .8, 2.4, AMAR, 2, hondo=.25),
          franja(o, ES, 15.9, 17.9, P, .9, 2.3, B, 2, hondo=.15),
          logia(o, ES, 18.2, 19.4, P, B, .9, .75, .95, puertas=1, tope=2.5),
          (19.6, 22.3, P0, alto-.6, 1.3),
          franja(o, ES, 23.7, 27.4, P, .7, 2.4, B, 4, vuelo=.4, hondo=.2),
          franja(o, ES, 27.8, 29.3, P, .5, 2.5, ('Concrete', '8f8f8b'), 1, hondo=.5)]
huecos[1] = (13.0, 15.1, *huecos[1][2:])
alta = franja(o, ES, 13.0, 15.1, P[q+3:], .8, 2.4, AMAR, 2, hondo=.25)
banda(o.mid, ES, AMAR, 13.0, 15.1, P[q+2]+2.4, P[q+3]+.8, -.25, 0, False)
ES.quad(AMAR, 13.0, 15.1, P[q+2]+2.4, P[q+3]+.8, -.06)
huecos[1] = (13.0, 15.1, P0+.8, alta[3], .25)
muro(o, ES, B, P0, alto+.9, huecos, 5.7)
ES.quad(BEIS, 19.6, 22.3, P0, alto-.6, -1.3)
for y in P:
    ES.quad(HUECO, 20.5, 21.3, y+1.0, y+1.7, -1.26, o.mid)
    banda(o.near, ES, B, 20.3, 21.5, y+1.75, y+1.87, -1.3, -1.0)
bahia = [(5.84, .02), (5.88, 1.35), (12.34, 1.35), (12.38, .02)]
curva(o, ES, bahia, P[q:], .75, 2.45, B, HUECO, .12, MARCO, ranura=False, lejos=(1, 2))
faja(o, ES, B, bahia, P[q]-.35, P[q]+.75, .12)
faja(o, ES, B, bahia, P[-1]+2.45, alto+.9, .12)
o.core.face(B, *[ES.at(u, P[q]-.35, d) for u, d in bahia])
o.core.face(SUELO, *[ES.at(u, alto+.3, d) for u, d in bahia[::-1]])
for u in (12.7, 15.4):
    banda(o.core, ES, B, u-.14, u+.14, P0, alto+1.6, 0, .55)
f = ES
f.box(B, 12.56, 19.5, alto+.9, alto+4.0, -6.5, .0, back=True)
# North: two blank cream panels about a recessed window column, balconies at the edges.
w = NO.width
n = pisos(P0, 28)
muro(o, NO, B, P0, alto+.9, [(0, 1.7, P0, alto-.2, 1.2), franja(o, NO, 8.2, 12.9, n, .2, 2.95, B, 4, vuelo=.14, hondo=1.0, parte=.08), (w-1.7, w, P0, alto-.2, 1.2)])
for a, b in ((0, 1.7), (w-1.7, w)):
    NO.quad(B, a, b, P0, alto-.2, -1.2)
    for y in n:
        NO.quad(HUECO, a+.3, b-.3, y+.1, y+2.3, -1.17, o.mid)
        banda(o.mid, NO, B, a+.02, b-.02, y-.15, y+.85, -1.15, .35)
for a, b in ((1.75, 8.0), (13.1, w-1.75)):
    banda(o.core, NO, CR, a, b, P0, alto+.9, 0, .3)
# South and west are not seen.
callada(o, SU, P[20:-1], B, P[20], alto-ALTO+.9, 2, 4.0)
callada(o, OE, P, B, P0, alto+.9, 3, 4.0, u0=0, u1=OE.width-5.7)
callada(o, OE, P[:-1], B, P0, alto-ALTO+.9, 1, 4.0, u0=OE.width-5.7)
# South wing, eight storeys lower: it stands beyond the mapped outline on the same podium. Ribbon windows
# round its street corner, then angled balconies and a window stack. Its depth is estimated.
xy = lambda u, d: ES.at(u, 0, d)[:2]
# The street corner is a round bay that swells out of both walls: an arc of 4.2 m radius.
rv = [(-10.2+4.2*cos(a), -2.8+4.2*sin(a)) for a in (radians(228.1-(228.1-41.8)*i/9) for i in range(10))]
redonda = [xy(*v) for v in rv[::-1]]
ala_s = ccw([xy(-.02, 0), *redonda, xy(-13, -12), xy(-.02, -12)])
Ps, alto_s = P[:20], P[20]
o.masa(ala_s, P0, alto_s+.9, B, sin_muro(ala_s, redonda, [xy(-.02, 0), redonda[0]], [xy(-.02, 0), xy(-.02, -12)]), .9)
muro(o, ES, B, P0, alto_s+.9, [logia(o, ES, -5.9, -3.3, Ps, B, 1.1, linea=[(-5.9, .2), (-4.0, 1.0), (-3.3, .5)], puertas=2),
                               franja(o, ES, -2.9, -.5, Ps, .7, 2.4, B, 2, hondo=.2)], -7, 0)
curva(o, ES, rv, Ps, .75, 2.3, B, HUECO, .5, MARCO, parte=.2, ranura=False, lejos=(0, 4, 9))
faja(o, ES, B, rv, P0-.3, P0+.75, .5)
faja(o, ES, B, rv, Ps[-1]+2.3, alto_s+1.6, .6)
# Podium: terrace with a rail, a blank box at the corner, windows and open parking below.
for f in (OE, SU):
    f.quad(B, 0, f.width, o.pie, P0)
muro(o, ES, B, 7.4, P0, [(a, b, 8.1, 9.9, .25) for a, b in ((.6, 4.8), (6.2, 8.8), (9.4, 12.0), (13.0, 15.0))], 0, 17)
for a, b in ((.6, 4.8), (6.2, 8.8), (9.4, 12.0), (13.0, 15.0)):
    ES.quad(HUECO, a, b, 8.1, 9.9, -.24)
    rayas(o.near, ES, MARCO, pasos(a+.05, b-.05, 1.3), 8.1, 9.9, -.2, .07)
banda(o.core, ES, B, 8.3, 17, 6.2, 7.45, 0, 3.1)
baranda(o.near, ES, BARRA, [(8.4, 2.95), (16.9, 2.95)], 7.45, .95, .22, .1)
suelta = [(9.2, 12.5, 3.4, 5.2, .25), (13.6, 16.2, 3.4, 5.2, .25), (19, 24.2, 3.4, 5.3, .25), (26.6, 29.4, 3.4, 5.3, .25),
          (13.4, 17.4, 1.3, 2.9, 2.4), (18.6, 25.6, 1.3, 2.9, 2.4), (26.8, 29.6, 1.3, 2.9, 2.4)]
muro(o, ES, B, o.pie, 6.2, suelta, 8.3, 31, 2.6)
for a, b, c, e, r in suelta:
    ES.quad(HUECO if r < 1 else NEGRO, a, b, c, e, 2.61-r)
    if r < 1:
        rayas(o.near, ES, MARCO, pasos(a+.05, b-.05, 1.2), c, e, 2.66-r, .07)
lado(o.core, ES, B, 31, o.pie, 6.2, -4, 2.6, False)
ES.box(B, 17, 31.0, 6.2, 11.6, -4, 3.2, back=True)
for u in (19.3, 20.6, 24.0, 25.1):
    ES.quad(HUECO, u-.45, u+.45, 9.3, 9.95, 3.23, o.mid)
# Curved south end: two white parapets that overhang, bars between them, beams below the upper deck.
curvo = [(-13.5, -12), (-15.3, -7), (-14.8, -2.2), (-12.2, 1.4), (-8, 3.0), (-3, 3.2), (8.3, 3.2)]
CS = ccw([xy(*v) for v in curvo]+[xy(8.3, 0), xy(0, 0), xy(0, -12)])
tras = lambda e: aparte(curvo, e)
cinta(o.core, ES, B, tras(-1.0), o.pie-2, 4.5)
cinta(o.core, ES, NEGRO, tras(-2.6), 4.5, 8.0)
for y0, y1, e in ((4.4, 6.0, 0), (7.9, 9.3, .6)):
    linea = tras(e)
    cinta(o.core, ES, B, linea, y0, y1)
    cinta(o.mid, ES, B, aparte(linea, -.2)[::-1], y0+.3, y1)
    o.plano(o.core, B, CS, y0+.02, False)
o.plano(o.core, SUELO, CS, 8.3)
lado(o.core, ES, B, 8.3, 4.4, 6.0, 0, 3.2, False)
lado(o.core, ES, B, 8.3, 7.9, 9.3, 0, 3.8, False)
baranda(o.near, ES, BARRA, tras(-.35), 6.0, 1.75, .3, .1)
baranda(o.near, ES, BARRA, tras(.4)[2:], 9.3, .8, .3, .1)
for (u, d), (v, e) in zip(tras(.3)[1:], tras(-2.2)[1:]):
    o.mid.tube(B, [ES.at(u, 7.8, d), ES.at(v, 7.8, e)], .18, 4)
for u, d in tras(-1.4)[1:]:
    c = xy(u, d)
    o.mid.post(B, c, c, o.floor+5.9, o.floor+7.9, .3, .3, 8, False)
# Street wall of that end: shutter, louvre strips, drain pipe, block screen and slatted gate.
s = suelo(o, ES, 5, 3)
ES.box(B, 3.0, 8.3, 4.1, 4.5, 2.1, 3.1, back=True)
ES.quad(('Metal', 'c9b98f'), 3.4, 7.9, s, s+2.9, 2.3)
for h in pasos(.1, 2.8, .14):
    ES.quad(('Metal', 'a8986f'), 3.4, 7.9, s+h-.015, s+h+.015, 2.32, o.near)
ES.quad(B, 2.9, 3.4, s-.5, 4.4, 2.32)
ES.quad(B, 7.9, 8.3, s-.5, 4.4, 2.32)
s = suelo(o, ES, -1.5, 3)
for a, b, y in ((-4.6, 1.6, s+.35), (-7.6, -3.2, 3.2)):
    ES.quad(NEGRO, a, b, y, y+.8, 2.27)
    for h in (.15, .4, .65):
        ES.quad(B, a, b, y+h-.05, y+h+.05, 2.29, o.near)
o.near.tube(MARCO, [ES.at(u, y, 2.42) for u, y in ((1.6, 4.2), (2.3, 4.0), (2.3, s+.2))], .09, 6)
s = suelo(o, ES, 9.8, 3.4)
ES.box(B, 8.6, 10.7, s-.5, s+.25, 3.3, 3.5, back=True)
ES.box(B, 8.6, 10.7, s+2.0, s+2.2, 3.3, 3.5, back=True)
for i in range(7):
    for a in pasos(8.6, 10.5, .38)[:-1]:
        a += .19*(i % 2)
        ES.box(B, a, a+.24, s+.27+.25*i, s+.43+.25*i, 3.34, 3.46, o.near)
for u in (10.9, 12.3):
    ES.box(B, u-.1, u+.1, s-.5, s+2.3, 3.3, 3.5, o.mid, back=True)
rayas(o.near, ES, BARRA, pasos(11.05, 12.15, .16), s+.1, s+2.1, 3.4, .06)
ES.quad(B, 8.6, 10.7, s+.25, s+2.0, 3.31, o.mid)
# Lower louvre strip round the curved end, garden wall and hedge at its foot.
bajo = tras(-1.0)[1:5]
pie_c = min(scene.walk_y(*xy(u, d)) for u, d in bajo)-o.floor
cinta(o.mid, ES, NEGRO, aparte(bajo, .05), 2.3, 3.8)
for h in pasos(2.45, 3.7, .25):
    cinta(o.near, ES, B, aparte(bajo, .09), h-.04, h+.04)
for k in range(4):
    (a, b), (c, d) = bajo[min(k, 2)], bajo[min(k, 2)+1]
    u, v = (a, b) if k < 3 else (c, d)
    x = xy(u, v)
    o.mid.post(B, x, x, o.floor+2.2, o.floor+3.9, .2, .2, 6, False)
jardin = aparte(bajo, .95)
losa(o.mid, ES, B, [bajo[0], *jardin, bajo[-1]], pie_c-1.2, pie_c+1.25)
for (a, b), (c, d) in zip(jardin, jardin[1:]):
    for q in range(3):
        u, v = a+(c-a)*(q+.5)/3, b+(d-b)*(q+.5)/3
        x = xy(*aparte([(a, b), (u, v), (c, d)], -.45)[1])
        y = o.floor+pie_c+1.2
        o.near.post(('Foliage', HOJA[q], 'leaf'), x, x, y, y+.85, .62, .5, 6)
# Planted bed beside the entrance drive.
s = suelo(o, ES, 24, 4.5)
ES.box(B, 19.5, 30, s-.8, s+.45, 3.4, 5.6, back=True)
seto(o, ES, 19.7, 29.8, 3.6, 5.4, s+.4, .7)
for u in (20.6, 22.4):
    palma(o, *ES.at(u, 0, 4.4)[:2], o.floor+s+.4, 1.9, 1.3)
# Entry porch to the north: a glazed storey with a prow on columns with flared heads.
NO.quad(NEGRO, 0, w, o.pie, P0-.01)
proa = [(-3.2, 0), (-3.2, 1.0), (6.5, 6.0), (17.2, 2.2), (17.2, 0)]
for a, b in ((6.2, 7.5), (9.9, 11.6)):
    losa(o.core, NO, B, proa, a, b)
vid = aparte(proa, -.12)
cinta(o.core, NO, B, proa[:2], 7.5, 9.9)
cinta(o.core, NO, HUECO, vid[1:4], 7.5, 9.9)
cinta(o.core, NO, B, proa[3:], 7.5, 9.9)
(a, b), (c, d) = proa[1], proa[2]
cinta(o.core, NO, B, [proa[1], (a+(c-a)*.14, b+(d-b)*.14)], 7.5, 9.9)
for (a, b), (c, d) in zip(vid[1:3], vid[2:4]):
    for s in pasos(.02, .98, .12):
        u, e = a+(c-a)*s, b+(d-b)*s
        NO.box(MARCO, u-.045, u+.045, 7.5, 9.9, e-.02, e+.05, o.near)
suelo_n = o.pie
for u, d in ((6.0, 4.4), (14.6, 2.2), (-1.8, .6)):
    c = NO.at(u, 0, d)[:2]
    o.mid.post(B, c, c, o.floor+suelo_n, o.floor+5.0, .42, .42, 8, False)
    o.mid.post(B, c, c, o.floor+5.0, o.floor+5.75, .42, 1.0, 8, False)
    o.mid.post(B, c, c, o.floor+5.75, o.floor+6.2, 1.0, 1.0, 8, False)
e0 = suelo(o, NO, 8, 1)
for a, b in ((5.2, 8.8), (10.2, 12.6)):
    NO.quad(HUECO, a, b, e0, e0+2.8, .06)
    rayas(o.near, NO, BARRA, pasos(a, b, 1.2), e0, e0+2.8, .09, .08)
    NO.quad(BARRA, a, b, e0+2.76, e0+2.86, .1, o.near)
pts = [NO.at(u, y, 4.7) for u, y in ((w-3.4, o.pie), (w+6.5, o.pie), (w+6.5, 10.5), (w-3.4, 16.0))]
trs = [NO.at(u, y, 4.0) for u, y in ((w-3.4, o.pie), (w+6.5, o.pie), (w+6.5, 10.5), (w-3.4, 16.0))]
o.core.solid(('Concrete', '6a5f50'), trs, pts)
NO.box(CR, w-4.0, w-3.0, o.pie, 16.6, 3.8, 5.0)


# w342631436: folded window front between white piers, blank end wall with paired windows
o = Torre('w342631436', 'Torre del frente plegado')
CR, B = ('Concrete', 'd9d0bc'), ('Concrete', 'e6e3da')
R = ccw(o.ring)
k0 = min(range(10), key=lambda i: dist(R[i], (326.5, -206.3)))
R = R[k0:]+R[:k0]
E = o.frentes(R)
P0 = 12.4
P, alto = pisos(P0, 36), P0+36*ALTO
o.masa(R, P0, alto+1.1, CR, set(range(10)), 1.1)
muro(o, E[0], CR, P0, alto+1.1)
ventanitas(o, E[0], [8.3, 10.2], P[:-1], 1.1, .75, .75)
# The folded front: two groups of windows that meet at the inner corner.
muro(o, E[1], CR, P0, alto+1.1, [franja(o, E[1], .12, 4.3, P, .85, 2.5, CR, 4, vuelo=.08, hondo=.15)])
muro(o, E[2], CR, P0, alto+1.1, [franja(o, E[2], .35, 2.7, P, .85, 2.5, CR, 2, vuelo=.08, hondo=.15)])
banda(o.core, E[1], B, 4.45, 5.0, P0, alto+1.3, 0, .35)
# White pier and the strip with dark windows; the last five storeys step out over it.
muro(o, E[3], B, P0, alto+1.1, [franja(o, E[3], 1.2, 3.5, P[:-5], .8, 2.5, CR, 2, hondo=.5)])
banda(o.core, E[3], B, 3.8, 4.33, P0, P[-5]-.2, 0, .55)
caja = [(.0, .02), (.05, 1.2), (4.35, 1.2), (4.4, .02)]
curva(o, E[3], caja, P[-5:], .85, 2.5, CR, HUECO, .08, MARCO, ranura=False, lejos=(1, 2))
faja(o, E[3], CR, caja, P[-5]-.3, P[-5]+.85, .08)
faja(o, E[3], CR, caja, P[-1]+2.5, alto+1.1, .08)
o.core.face(CR, *[E[3].at(u, P[-5]-.3, d) for u, d in caja])
o.core.face(SUELO, *[E[3].at(u, alto+.3, d) for u, d in caja[::-1]])
# The bowed south east side and the faces behind: the same bands, nothing added.
for i in (4, 5, 6, 7):
    callada(o, E[i], P, CR, P0, alto+1.1, 1, E[i].width-1.6, .85, 2.5, cols=4)
callada(o, E[8], P, CR, P0, alto+1.1, 2, 4.2)
# West, seen from the air: one wide dark bow in three bays between pale fins.
f = E[9]
w = f.width
muro(o, f, CR, P0, alto+1.1, [(.8, w-.8, P0+.2, alto+.2, .05)])
bow = arco(.7, w-.7, 1.5, 9, .05)
curva(o, f, bow, P, .75, 2.6, CR, HUECO, .14, MARCO, parte=.15, ranura=False, lejos=(0, 4, 9))
faja(o, f, CR, bow, P0-.3, P0+.75, .14)
faja(o, f, CR, bow, P[-1]+2.6, alto+1.1, .14)
for i in (0, 3, 6, 9):
    (a, _), (b, d) = bow[i], aparte(bow, .5)[i]
    f.box(B, a-.2, a+.2, P0-.35, alto+1.3, -.02, d, back=True)
c = E[1].at(2.8, 0, -4)[:2]
o.near.post(BARRA, c, c, o.floor+alto+3.8, o.floor+alto+8.6, .09, .03, 5)
baranda(o.near, E[0], BARRA, [(.3, -.3), (E[0].width-.3, -.3)], alto+1.1, .9, .6, .1)
E[1].box(B, 1, 4.6, alto, alto+3.8, -6.5, -2.2, back=True)
# Base: dark open porch under a rounded slab, round columns, slanted beams on the north wall.
for i in (0, 8, 9):
    E[i].quad(CR, 0, E[i].width, o.pie, P0)
V = o.cara(R[1], R[8])
curvo = [(u, d+2.2) for u, d in plan(V, R[1:5])]
curvo[0], curvo[-1] = (curvo[0][0], curvo[0][1]-2.1), (curvo[-1][0], curvo[-1][1]-2.1)
for y0, y1 in ((4.4, 5.3), (8.6, 9.7)):
    losa(o.core, V, B, curvo, y0, y1)
for i in range(1, 8):  # the podium under the unseen faces stays blank
    E[i].quad(NEGRO if i < 4 else CR, 0, E[i].width, o.pie, P0)
for u, d in curvo[1:-1]:
    c = V.at(u, 0, d-.6)[:2]
    o.mid.post(B, c, c, o.floor+o.pie, o.floor+8.6, .4, .4, 10, False)
# Two white piers on the end wall, a thin ledge over them and the braces between.
for u0, u1, d in ((.5, 2.3, .7), (11.7, 13.9, 1.1)):
    E[0].box(B, u0, u1, o.pie, 10.6, 0, d, o.core)
banda(o.mid, E[0], B, 0, E[0].width, 10.75, 11.0, 0, .3)
for y0, y1 in ((4.2, 7.3), (7.4, 10.4)):
    a, b = E[0].at(2.3, 0, .35)[:2], E[0].at(11.7, 0, .35)[:2]
    o.mid.post(B, a, b, o.floor+y0, o.floor+y1, .16, .16, 4, False)

# Broad flat canopy over the drive, a round fountain basin before it and a cream wall beside it.
y = o.floor
prisma(o.core, CR, [(360, -191), (352, -202.5), (346.8, -199), (346.4, -187.5)], y+6.6, y+7.8)
c = (364.0, -199.4)
y = scene.walk_y(*c)
o.mid.post(('Concrete', '8b8a83'), c, c, y-.6, y+.55, 2.1, 2.1, 14)
o.mid.post(('Glass', '5f8f96'), c, c, y+.56, y+.6, 1.85, 1.85, 14, False)
a, b = (348, -208.0), (365, -208.9)
g = [scene.walk_y(*q) for q in (a, b)]
prisma(o.mid, ('Concrete', 'e3d2a0'), [a, b, (b[0], b[1]-.25), (a[0], a[1]-.25)], min(g)-.4, max(g)+1.3)


# w297756012: cross plan, mauve end walls and white window frames, last nine storeys stepped out.
# The photos show the tower on the north east part of the mapped outline and an open parking deck on the rest.
o = Torre('w297756012', 'Torre de las ventanas enmarcadas')
MALVA, B = ('Concrete', 'bdb0a8'), ('Concrete', 'ebe8e1')
PALIDA = ('Concrete', 'd3d4d5')  # end walls: pale grey in sun and in shade
W, N = (540.6, -237.1), (567.0, -268.3)
F = o.cara(W, N)
P0, filas = 9.0, 31
P, alto = pisos(P0, filas), P0+filas*ALTO
q = 22
a0, a1, ancho_t, d0, fondo, cuerpo = 9.6, 19.6, 28.9, -6.0, 2.8, 15.2
xz = lambda u, d: F.at(u, 0, d+d0)[:2]
planta = [xz(*v) for v in ((.3, -fondo), (a0, -fondo), (a0, 0), (a1, 0), (a1, -fondo), (ancho_t, -fondo), (ancho_t, -cuerpo), (a1, -cuerpo), (a1, -cuerpo-fondo), (a0, -cuerpo-fondo), (a0, -cuerpo), (.3, -cuerpo))]
R = ccw(planta)
bajo_t = o.pie
o.masa(R, bajo_t, alto+1.2, B, set(range(12)), 1.2, tope=B)
frente = lambda i: o.cara(planta[i+1 if i < 11 else 0], planta[i])


def ala(f, espejo):
    """Recessed wing: slatted balconies, a small window, wide windows with white spandrels."""
    w = f.width
    def x(a, b):
        return (w-b, w-a) if espejo else (a, b)
    h = [logia(o, f, *x(.25, 3.5), P[:q], MALVA, 1.3, .1, reja=BARRA, puertas=3),
         franja(o, f, *x(4.95, 8.05), P[:q], .75, 2.35, B, 3, vuelo=.1, hondo=.2),
         franja(o, f, *x(.25, 8.05), P[q:], .8, 2.5, B, 6, vuelo=.25, hondo=.35)]
    muro(o, f, MALVA, bajo_t, alto+1.2, h)
    ventanitas(o, f, [sum(x(4.0, 4.5))/2], P[:q], 1.0, .6, .75, 0, B)
    banda(o.core, f, B, *x(w-.85, w-.02), bajo_t, alto+1.5, 0, .3)
    for lo, hi in ((4.7, 4.93), (8.07, 8.3)):
        banda(o.mid, f, B, *x(lo, hi), P0, P[q]-.1, 0, .2)


ala(frente(4), False)
ala(frente(0), True)
# Side walls of the middle block: blank below, open balconies in the last nine storeys.
for i in (1, 3):
    f = frente(i)
    muro(o, f, B, bajo_t, alto+1.2, [logia(o, f, .4, f.width-.2, P[q:], B, 1.0, .3, .95, puertas=2)])
# Middle block: two stacks of paired windows in white frames about a mauve strip.
f = frente(2)
g = [(.4, 1.9), (2.15, 3.5), (6.5, 7.85), (8.1, 9.6)]
muro(o, f, MALVA, bajo_t, alto+1.2, [franja(o, f, a, b, P[:q], .8, 2.55, B, 1, hondo=.45) for a, b in g])
for a, b in ((.1, 3.75), (6.25, 9.9)):
    for y in [P0+.15]+P[:q]:
        banda(o.mid, f, B, a, b, y+.45, y+.8, 0, .4)
    for u in (a, b-.24, (g[0][1]+g[1][0])/2-.12 if a < 1 else (g[2][1]+g[3][0])/2-.12):
        banda(o.core, f, B, u, u+.24, P0+.5, P[q]+.1, 0, .32)
    # White stacked panels that step out above.
    f.box(B, a-.05, b+.05, P[q]+.1, alto+1.2, .0, .75)
    for y in P[q:]:
        for lo, hi in ((a+.12, (a+b)/2-.1), ((a+b)/2+.1, b-.12)):
            banda(o.mid, f, B, lo, hi, y+.35, y+ALTO-.2, .75, .87)
# End walls: one column of small windows, ledges at both edges.
for i in (5, 11):
    f = frente(i)
    sur = i == 5
    w = f.width
    h = [logia(o, f, 2.1, 6.6, P[q:-1], B, 1.5, .25, .95, puertas=3), logia(o, f, 6.9, 10.7, P[q:-1], B, 1.5, linea=[(6.9, .25), (9.3, .25), (10.7, .9)], puertas=3),
         (2.3, 10.5, P[-1]+.5, P[-1]+2.5, .5)] if sur else []
    muro(o, f, PALIDA, bajo_t, alto+1.2, h)
    if sur:
        f.quad(HUECO, 2.3, 10.5, P[-1]+.5, P[-1]+2.5, -.45)
        for u in pasos(2.7, 10.1, 1.05):
            f.quad(B, u-.12, u+.12, P[-1]+.5, P[-1]+2.5, -.3, o.mid)
    e = 2.5 if sur else w-2.5
    ventanitas(o, f, [e], P[:q] if sur else P, 1.0, .6, .8, 0, B)
    for a, b in ((0, 1.7), (w-1.3, w)):
        banda(o.core, f, B, a+.01, b-.01, bajo_t, alto+1.3, 0, .2)
        for y in P:
            banda(o.near, f, B, a+.1, b-.1, y-.06, y+.1, .2, .5)
    for y in P[1:q:2]:
        for u in (5.2, 7.6):
            f.quad(('Concrete', 'f2f0ea'), u-.09, u+.09, y, y+.18, .03, o.near)
# South east: not seen, only the window rhythm.
for i in (6, 8, 10):
    callada(o, frente(i), P, MALVA, bajo_t, alto+1.2, 2, 2.9)
for i in (7, 9):
    f = frente(i)
    f.quad(B, 0, f.width, bajo_t, alto+1.2)
# Entrance: dark recess under a long concrete beam on slanted piers.
PIEDRA = ('Concrete', 'c6c1b5')
s = suelo(o, F, 14, -3)
F.box(PIEDRA, 1.5, 22, s+3.8, s+4.8, -5.9, -.6, back=True)
for u in (3.0, 11.5, 20.6):
    F.box(PIEDRA, u-.45, u+.45, o.pie-.05, s+3.8, -2.2, -1.2, back=True)
f = frente(2)
f.quad(HUECO, .5, 9.5, s, s+3.7, .03)
rayas(o.near, f, MARCO, pasos(.6, 9.4, 1.45), s, s+3.7, .06, .1)
# Street wall that steps with the slope, guard house with a long window, two slatted gates.
for a, b, h in ((.4, 5.6, 1.9), (5.6, 11.2, 2.3), (11.2, 17.0, 2.6)):
    F.box(B, a, b, o.pie, suelo(o, F, (a+b)/2, 0)+h, -.35, -.05, back=True)
s = suelo(o, F, 23, 0)
F.box(B, 20.9, 25.4, o.pie, s+2.9, -2.6, -.1, back=True)
F.box(B, 20.6, 25.7, s+2.9, s+3.15, -2.8, .15, back=True)
F.quad(HUECO, 21.3, 25.0, s+1.0, s+2.2, -.04, o.mid)
rayas(o.near, F, BARRA, pasos(21.35, 24.95, .9), s+1.0, s+2.2, -.02, .06)
for a, b in ((17.1, 20.8), (25.8, 30.2)):
    s = suelo(o, F, (a+b)/2, 0)
    for h in (.15, 1.15, 2.35):
        F.quad(BARRA, a, b, s+h, s+h+.1, -.2, o.near)
    rayas(o.near, F, BARRA, pasos(a+.05, b-.05, .24), s+.15, s+2.45, -.22, .09)
# Parking deck: lower wall, dark open level, upper deck that hangs over it with a fenced court on top.
D0, D1, H = 29.6, F.width, 30.5
s = suelo(o, F, 40, -1)
baja = ccw(rect(F, D0+.4, D1-1.5, -H+1, -1.5))
esq, fin = (F.at(D1-1.5, 0, d)[:2] for d in (-1.5, -H+1))
o.masa(baja, o.pie-1.5, s+4.6, B, sin_muro(baja, [esq, fin]), .9)
prisma(o.core, NEGRO, rect(F, D0+1.2, D1-2.6, -H+2, -2.6), o.floor+s+3.6, o.floor+s+5.9)
arriba = [F.at(u, 0, d)[:2] for u, d in ((D0, 0), (D1, 0), (D1, -H), (D0, -H))]
AR = ccw(arriba)
o.masa(AR, s+5.9, s+7.3, B, (), .9, techo=('Concrete', '9aa39a'), bajo=B)
L = o.cara(arriba[2], arriba[1])
VERDEMAR = ('Metal', '5ad8d2')
# North west edge: tall solid parapet with two mesh panels let into it.
F.box(B, D0, D1, s+7.3, s+8.2, -.25, 0, back=True)
for a, b in ((D0+1.3, D1-3.3),):
    F.box(B, a, b, s+8.2, s+9.7, -.25, 0, back=True)
for a, b in ((D0+.1, D0+1.3), (D1-3.3, D1-.1)):
    F.quad(VERDEMAR, a, b, s+8.25, s+9.7, -.12)
    for h in (8.25, 9.65):
        F.quad(MARCO, a, b, s+h, s+h+.07, -.09, o.near)
# South west edge: posts, rails and green mesh over a low parapet.
L.quad(VERDEMAR, .1, H-.1, s+7.35, s+9.7, -.12)
for h in (7.4, 9.7, 10.15):
    L.box(MARCO, .1, H-.1, s+h, s+h+.07, -.1, -.04, o.near, back=True)
for u in pasos(.15, H-.15, 2.5):
    L.box(MARCO, u-.05, u+.05, s+7.3, s+10.2, -.11, -.02, o.near, back=True)
for u in pasos(1.2, H-1.2, 3.5):
    L.box(B, u-.2, u+.2, s+5.4, s+5.95, -3.6, -.3, o.mid, back=True)
for u in (4.5, 14, 23.5):
    c = L.at(u, 0, -.9)[:2]
    o.near.post(BARRA, c, c, o.floor+s+6.5, o.floor+s+12.4, .09, .06, 6)
    L.box(BARRA, u-.14, u+.14, s+12.35, s+12.5, -.95, -.2, o.near, back=True)
# Lowest level: a low wall, an open garage between slim pillars and the parapet above. The first bay by the street has
# a block screen, with the planter and the palms before it.
f = o.cara(fin, esq)
b = f.width-.4
muro(o, f, B, o.pie-1.5, s+4.6, [(5.8, b, s+1.1, s+2.9, .6)])
f.quad(NEGRO, 5.8, b, s+1.1, s+2.9, -.55)
for u in pasos(5.8, b, 5.5)[1:-1]:
    f.box(B, u-.16, u+.16, s+1.1, s+2.9, -.5, -.05)
f.quad(NEGRO, .5, 5.2, s+1.9, s+2.8, .06)
for h in (2.05, 2.3, 2.55):
    f.quad(shade_c(B, .8), .5, 5.2, s+h, s+h+.12, .09, o.near)
F.box(B, D1-6.5, D1-.3, o.pie, s+1.5, -1.3, -.3, back=True)
seto(o, F, D1-6.4, D1-.4, -1.2, -.4, s+1.4, .7)
for u, d, h in ((26.0, -1.2, 3.2), (4.5, -1.0, 2.6), (9.5, -1.2, 3.0), (15.0, -1.0, 2.8)):
    palma(o, *F.at(u, 0, d)[:2], o.floor+suelo(o, F, u, d)-.1, h, 1.8)


# w342631475 Edificio Bayshore: bowed front that flares at the top, long parking podium
o = Torre('w342631475', 'Edificio Bayshore')
B = ('Concrete', 'e5e3dd')
R = ccw(o.ring)
k0 = min(range(7), key=lambda i: dist(R[i], (439.6, -282.4)))
R = R[k0:]+R[:k0]
E = o.frentes(R)
P0, filas = 14.9, 26
P, alto = pisos(P0, filas), P0+filas*ALTO
q = filas-5
o.masa(R, P0, alto+1.2, B, {0, 1, 3, 4, 5, 6}, 1.2)
# West: curved bay, wide bow with a post, curved bay, dark slots between them; the last five storeys step out with deeper bands.
f = E[4]
w = f.width
muro(o, f, B, P0, alto+1.2, [(6.1, 6.85, P0, P[q]-.2, .8), (w-7.2, w-6.5, P0, P[q]-.2, .8)])
for a, b in ((6.1, 6.85), (w-7.2, w-6.5)):
    f.quad(NEGRO, a, b, P0, P[q]-.2, -.79)
for a, b in ((.6, 6.0), (w-6.4, w-.8)):
    bahia = arco(a, b, .7, 4, .05)
    curva(o, f, bahia, P[:q], .8, 2.5, B, HUECO, .16, MARCO, parte=.2, lejos=(0, 2, 4))
    faja(o, f, B, bahia, P0-.3, P0+.8, .16)
bow = arco(6.9, w-7.3, 3.0, 8, .05)
curva(o, f, bow, P[:q], .95, 2.5, B, HUECO, .22, MARCO, parte=.18, lejos=(0, 4, 8))
faja(o, f, B, bow, P0-.3, P0+.95, .22)
cinta(o.mid, f, BLANCO, [(6.9+(w-14.2)*.62, 2.95), (6.9+(w-14.2)*.62+.35, 2.93)], P0, P[q]-.2)
ancho = [(.3, .05), (.5, 1.1), *arco(.5, w-.5, 2.9, 8, 1.1)[1:-1], (w-.5, 1.1), (w-.3, .05)]
curva(o, f, ancho, P[q:], 1.15, 2.45, B, HUECO, .3, MARCO, lejos=(0, 3, 7, 10))
faja(o, f, B, ancho, P[q]-.25, P[q]+1.15, .3)
faja(o, f, B, ancho, P[-1]+2.45, alto+1.2, .3)
o.core.face(B, *[f.at(u, P[q]-.25, d) for u, d in ancho])
o.core.face(SUELO, *[f.at(u, alto+.2, d) for u, d in ancho[::-1]])
# North: white wall with two columns of small windows near its east edge.
f = E[5]
muro(o, f, B, P0, alto+1.2)
ventanitas(o, f, [2.2, 5.0], P, 1.0, .6, .9, 0, None)
banda(o.core, f, B, 15.3, f.width-.02, P0, alto+1.6, 0, .25)
# South: corbelled pier, paired slots, balcony recess, pier, angled balconies.
f = E[3]
muro(o, f, B, P0, alto+1.2)
banda(o.core, f, B, .02, 2.9, P0, P[q-1], 0, .35)
banda(o.core, f, B, .02, 3.3, P[q-1], alto+1.2, 0, 1.1)
for y in P[:q]:
    for u in (4.6, 5.9):
        f.quad(HUECO, u-.24, u+.24, y+.9, y+2.0, .06, o.mid)
for y in P[q:-1]:
    f.quad(HUECO, 4.5, 6.5, y+.9, y+2.2, .06, o.mid)
    f.quad(BARRA, 5.47, 5.53, y+.9, y+2.2, .08, o.near)
ventanitas(o, f, [4.9, 6.1], P[-1:], 1.0, .35, 1.1)
f = E[1]
muro(o, f, B, P0, alto+1.2, [logia(o, f, .3, 5.2, P[:q], B, 1.5, .55, .95, puertas=3, cerradas=.12),
                           franja(o, f, .5, 5.0, P[q:], .7, 2.4, B, 3, vuelo=.2, hondo=.4)])
banda(o.core, f, B, 5.5, f.width-.02, P0, P[q], 0, .35)
banda(o.core, f, B, 5.3, f.width-.02, P[q], alto-2.6, 0, 1.0)
f = E[0]
muro(o, f, B, P0, alto+1.2, [logia(o, f, 1.2, 5.2, P[:q], B, 1.2, linea=[(1.2, .25), (3.6, 1.15), (5.2, .4)], puertas=2),
                           logia(o, f, 7.4, 11.4, P[:q], B, 1.2, linea=[(7.4, .25), (9.8, 1.15), (11.4, .4)], puertas=2),
                           franja(o, f, 1.2, 11.4, P[q:], .8, 2.4, B, 6, hondo=.3)])
# East: a wide stack of brown windows beside the north corner, then only the rhythm.
f = E[6]
w = f.width
callada(o, f, P, B, P0, alto+1.2, 2, 3.8, u1=w-12)
muro(o, f, B, P0, alto+1.2, [franja(o, f, w-10.4, w-3.4, P, .55, 2.55, B, 5, vuelo=.18, hondo=.5, vidrio=('Glass', '453f3a'), parte=.2)], w-12)
f = E[5]
f.box(B, 5, 11, alto+.1, alto+4.1, -14, -8, back=True)
# Podium along the street: dark ramp level, four white bands, stair and closed block.
V = lambda u, v: (376+.734*u+.68*v, -290-.679*u+.734*v)
pod = ccw([V(11, 12), V(80, 12), V(80, 36), V(45, 36), V(45, 24), V(11, 24)])
fr = [V(11, 12), V(80, 12)]
F = o.cara(*fr)
L = F.width
hondo = -4.5
o.masa(pod, o.pie-5, P0, B, sin_muro(pod, fr, [V(80, 12), V(80, 36)]), .9, ('Concrete', '77805c'))
# North east end: blank wall with two tiny openings and a stack of open bays with rails at the street corner.
K = o.cara(V(80, 12), V(80, 36))
kw = K.width
niveles = [3.6, 6.1, 8.6, 11.1]
muro(o, K, B, o.pie-5, P0, [(kw-3.3, kw-.55, 2.6, 13.4, 2.2)])
K.quad(NEGRO, kw-3.3, kw-.55, 2.6, 13.4, -2.15)
K.quad(shade_c(B, .8), kw-3.3, kw-.55, 11.5, 13.4, -1.2)
for y in niveles:
    banda(o.mid, K, B, kw-3.3, kw-.55, y-.55, y, -2.1, -.1, False)
    for h in (.35, .7, 1.05):
        K.quad(BARRA, kw-3.3, kw-.55, y+h-.03, y+h+.03, -.15, o.near)
    rayas(o.near, K, BARRA, pasos(kw-3.25, kw-.6, .88), y, y+1.05, -.17, .05)
banda(o.mid, K, B, kw-3.6, kw-.25, 13.4, 13.65, 0, .1)
for y in (5.2, 8.0):
    K.quad(HUECO, 4.6, 5.3, y, y+.45, .06, o.mid)
    K.quad(MARCO, 4.5, 5.4, y-.08, y, .08, o.near)
F.quad(NEGRO, 0, L, o.pie-5, P0-1, hondo)
bandas = ((4.5, 6.4), (6.9, 8.8), (9.3, 11.2), (11.7, P0))
for y0, y1 in bandas:
    banda(o.core, F, B, 20.4, L, y0, y1, hondo, 0)
    banda(o.mid, F, B, 20.4, L, y0, y0+.18, 0, .16)
    banda(o.mid, F, B, 20.4, L, y1-.18, y1, 0, .1)
muros = [(u, -.5+2.7*(u-20.4)/(L-20.4)) for u in pasos(20.4, L, 6)]
for (a, ya), (b, yb) in zip(muros, muros[1:]):
    o.core.face(('Concrete', 'b9b6ac'), *[F.at(u, y, -.5) for u, y in ((a, -9), (b, -9), (b, yb), (a, ya))][::-1])
    o.near.tube(BARRA, [F.at(a+.1, ya, -.5), F.at(a+.1, ya+.9, -.5)], .03, 4)
    o.near.tube(BARRA, [F.at((a+b)/2+1, (ya+yb)/2, -.5), F.at((a+b)/2+1, (ya+yb)/2+1, -.5)], .03, 4)
    s = suelo(o, F, (a+b)/2, 0)
    o.mid.face(('Concrete', 'c3b9a2'), *[F.at(u, y, -.3) for u, y in ((a, s-.5), (b, s-.5), (b, s+1.1), (a, s+1.1))][::-1])
    o.mid.face(('Concrete', 'c3b9a2'), *[F.at(u, s+1.1, d) for u, d in ((a, -.5), (b, -.5), (b, -.3), (a, -.3))])
    F.box(('Foliage', HOJA[int(a) % 3], 'leaf'), a+.2, b-.3, s-.1, s+.75+.15*(int(b) % 2), -.25, .45, o.near)
    for h in (.45, .9):
        o.near.tube(BARRA, [F.at(a, ya+h, -.5), F.at(b, yb+h, -.5)], .035, 4)
    c = F.at((a+b)/2, 0, -.45)[:2]
    o.mid.post(('Concrete', 'a9a69c'), c, c, o.floor-9, o.floor+4.5, .45, .45, 10, False)
# Spiral emergency stair with round white landings.
c = F.at(18.7, 0, .1)[:2]
o.mid.post(('Concrete', 'cfccc3'), c, c, o.floor-4, o.floor+P0+1.2, .3, .3, 8, False)
for i in range(6):
    y = 1.2+2.55*i
    o.mid.post(B, c, c, o.floor+y, o.floor+y+.2, 1.45, 1.45, 12)
    linea = [(18.7+1.42*cos(radians(a)), .1+1.42*sin(radians(a))) for a in range(-30, 211, 30)][::-1]
    for h in (.5, .72, .95):
        cinta(o.near, F, BARRA, linea, y+.2+h-.03, y+.2+h+.03)
    cinta(o.mid, F, B, linea, y-.15, y+.5)
    for k in range(7):
        a, b = radians(200+k*26), radians(226+k*26)
        pts = [(18.7+.3*cos(a), .1+.3*sin(a)), (18.7+1.3*cos(a), .1+1.3*sin(a)), (18.7+1.3*cos(b), .1+1.3*sin(b)), (18.7+.3*cos(b), .1+.3*sin(b))]
        o.near.face(SUELO, *[F.at(u, y+.2+2.55*(k+.5)/7, d) for u, d in pts])
# Its foot is a closed white drum that stands on a square base.
tambor = [(18.7+1.5*cos(radians(a)), .1+1.5*sin(radians(a))) for a in range(210, -31, -30)]
losa(o.mid, F, B, tambor, 1.0, 4.3)
F.box(B, 17.6, 19.8, o.pie-3, 1.0, -1.2, .9, back=True)
# Closed block: panelled wall, square opening with a round balcony, louvres.
g = [(8.6, 12.0, 8.2, 11.9, 2.2), (13.2, 16.8, 6.6, 12.4, .3)]
muro(o, F, B, 5.4, P0, g, 0, 17.1)
F.quad(NEGRO, 8.6, 12.0, 8.2, 11.9, -2.19)
F.quad(NEGRO, 13.2, 16.8, 6.6, 12.4, -.29)
techo(o.core, F, B, 0, 17.1, hondo, 0, 5.4)
lado(o.core, F, B, 17.1, 5.4, P0, hondo, 0, False)
for i in range(18):
    y = 6.75+i*.32
    o.near.face(B, *[F.at(u, v, d) for u, v, d in ((13.2, y, .02), (16.8, y, .02), (16.8, y+.2, -.2), (13.2, y+.2, -.2))])
for y in (7.4, 10.1, 13.0):
    for a, b in ((0, 8.6), (12.0, 13.2)) if y < 12.4 else ((0, 17.1),):
        F.quad(shade_c(B, .78), a, b, y-.02, y+.02, .02, o.near)
redonda = [(11.0+1.2*cos(radians(a)), .1+1.2*sin(radians(a))) for a in range(180, -1, -30)]
losa(o.mid, F, B, [(9.8, 0), *redonda[1:-1], (12.2, 0)], 9.1, 9.7)
for h in (.3, .55, .8, 1.05):
    cinta(o.near, F, BARRA, redonda, 9.7+h-.03, 9.7+h+.03)
    F.quad(BARRA, 8.6, 9.8, 9.7+h-.03, 9.7+h+.03, -.05, o.near)
# Street level: round columns, curved glass lobby, flat canopy and a gate house with a blank front.
s0 = suelo(o, F, 10, 1)
for u in (2.0, 9.0, 16.4):
    c = F.at(u, 0, -1.4)[:2]
    o.mid.post(('Concrete', 'bdbab0'), c, c, o.floor-4, o.floor+5.4, .42, .42, 10, False)
vest = [(11.6, -4), (11.6, -1.2), (12.2, -.3), (13.3, 0), (14.4, -.3), (15.0, -1.2), (15.0, -4)]
cinta(o.core, F, ('Glass', '3a464a'), vest, s0-.4, s0+4.0)
losa(o.mid, F, B, aparte(vest, .15), s0+4.0, 5.0)
for u, d in vest[1:-1]:
    F.box(MARCO, u-.05, u+.05, s0, s0+4.0, d-.02, d+.08, o.near)
losa(o.core, F, B, [(14.9, -2), (14.9, 3.2), (20.6, 2.4), (20.6, -2)], s0+3.0, s0+3.45)
for u in (16.0, 19.8):
    F.box(SUELO, u-.2, u+.2, s0-1, s0+3.0, 1.2, 1.6)
F.box(B, 7.0, 9.4, s0-.5, s0+3.5, -1.8, .4, back=True)
for a, b in ((7.3, 8.0), (8.3, 9.1)):
    F.quad(HUECO, a, b, s0+1.0, s0+2.3, .43, o.mid)
seto(o, F, .5, 17, -1.4, -.3, P0-.3, 1.3)
for u in (21.9, 23.1, 24.6):
    palma(o, *F.at(u, 0, .35)[:2], o.floor+suelo(o, F, u, .35)-.1, 2.3+.4*(u % 2), 1.6)
seto(o, F, 21, L-.5, -1.2, -.35, P0-.3, .9)
for i, u in enumerate(pasos(23, L-3, 5.2)):
    palma(o, *F.at(u, 0, -2.4)[:2], o.floor+P0-.8, 1.4+.5*(i % 3), 1.8)
for f in E:
    f.quad(B, 0, f.width, o.pie, P0)


# w385056903 The Landmark: ribbon glass, west balconies, two storey glass crown under a flat roof
o = Torre('w385056903', 'The Landmark')
B, CR, AZUL = ('Concrete', 'e9e7e1'), ('Concrete', 'ece8e0'), ('Glass', '446c92')
A, N, S, D = (397.5, -486.5), (418.2, -497.2), (436.2, -462.3), (404.3, -468.2)
P0, filas, piso = 14.5, 33, 3.2  # its rows are 1.2 times as high as those of the white tower in front
P, alto = pisos(P0, filas, piso), P0+filas*piso
NO, ES, SU, OE = o.cara(A, N), o.cara(N, S), o.cara(S, D), o.cara(D, A)
R = ccw([A, N, S, D])
o.masa(R, P0, alto+.9, CR, {0, 1, 2, 3}, .9)
w = NO.width
# North: blank cream strip, then ribbons of blue glass between projecting slabs.
muro(o, NO, CR, P0, alto+.9, [franja(o, NO, 5.0, w-.05, P, .62, 2.7, B, 12, vuelo=.32, hondo=.12, vidrio=AZUL, marco=BARRA, parte=.2)])
# West: the slabs turn the corner. Some storeys are glazed, others are open balconies.
abiertos = {1, 2, 4, 7, 9, 10, 15, 16, 20, 23, 27, 30, 32}
k = OE.width
muro(o, OE, B, P0, alto+.9, [(.05, k-.35, P0+.0, alto-.35, 2.2)])
OE.quad(HUECO, .05, k-.35, P0, alto-.35, -2.2)
for i, y in enumerate(P):
    OE.quad(B, .05, k-.35, y-.3, y+.59, .26)
    banda(o.mid, OE, B, -.3, k-.05, y-.3, y+.59, -2.2, .32)
    if i not in abiertos:
        OE.quad(AZUL, .05, k-.35, y+.62, y+2.9, -.1)
        rayas(o.near, OE, BARRA, pasos(.1, k-.4, 1.6), y+.62, y+2.9, -.06, .07)
    else:
        rayas(o.near, OE, MARCO, pasos(.1, k-.4, 2.2), y+.62, y+2.9, -2.15, .08)
banda(o.core, OE, B, k-.33, k-.02, P0, alto+.9, 0, .3)
# South: balcony tips, two glazed bays, punched windows, two slots with small balconies.
z = SU.width
r = filas-2
SU_h = [logia(o, SU, .1, 2.4, P, B, 1.5, .3, .6, tope=2.8, puertas=1),
        franja(o, SU, 2.9, 5.9, P, .7, 2.6, B, 2, vuelo=.18, hondo=.2, vidrio=AZUL, marco=BARRA),
        franja(o, SU, 6.3, 9.5, P, .7, 2.6, B, 2, vuelo=.18, hondo=.2, vidrio=AZUL, marco=BARRA),
        logia(o, SU, 17.3, 19.4, P[:r], CR, 1.4, .35, .9, tope=2.85, puertas=1),
        logia(o, SU, 24.0, 26.0, P[:r], CR, 1.4, .35, .9, tope=2.85, puertas=1)]
muro(o, SU, CR, P0, alto+.9, SU_h)
for y in P:
    # The east end is a near white wall: tiny paired windows above, one small and one wide window a storey lower down.
    for a, b in ((10.9, 13.1), (14.6, 15.8), *(((21.2, 22.3), (29.0, 31.0)) if y < P[filas-7] else ())):
        SU.quad(HUECO, a, b, y+.95, y+2.3, .06, o.mid)
        SU.quad(BARRA, (a+b)/2-.03, (a+b)/2+.03, y+.95, y+2.3, .08, o.near)
        banda(o.near, SU, CR, a-.1, b+.1, y+.82, y+.93, 0, .08)
ventanitas(o, SU, [21.4, 22.1], P[filas-7:r:2], 1.2, .32, .6)
ventanitas(o, SU, [28.0, 28.7], P[r-1:r], 1.2, .32, .6)
# The last two storeys step out over the slots at the east end.
SU.box(CR, 16.9, z-.02, P[r]-.1, alto+.9, .0, .8)
for y, us in zip(P[r:], ((18.0, 18.9, 19.8, 21.4, 22.3, 23.2, 24.1), (22.0, 22.9, 23.8))):
    for u in us:
        SU.quad(HUECO, u-.28, u+.28, y+1.2, y+2.1, .86, o.mid)
callada(o, ES, P, CR, P0, alto+.9, 4, 3.4, .95, 2.5)
# Crown: two storeys of glass that overhang to the north, flat roof with slats in the eaves.
caja = [(-.4, 1.1), (w+1.0, 1.1), (w+1.0, -9), (-.4, -9)]
xy = lambda q: [NO.at(u, 0, d)[:2] for u, d in q]
c0, c1 = alto-.56, alto+6.4
C = ccw(xy(caja))
o.plano(o.core, B, C, c0, False)
cara_c = o.frentes(C)
for f in cara_c:
    f.quad(AZUL, 0, f.width, c0+.5, c1)
    banda(o.core, f, B, 0, f.width, c0, c0+.5, 0, .04, False)
    banda(o.mid, f, B, 0, f.width, c0+3.3, c0+3.75, 0, .1, False)
    rayas(o.near, f, BARRA, pasos(.1, f.width-.1, 1.5), c0+.5, c1, .05, .07)
alero = [(-2.2, 3.0), (w+3.0, 3.0), (w+3.0, -10.4), (-2.2, -10.4)]
T = ccw(xy(alero))
lo, hi = o.floor+c1, o.floor+c1+.75
o.core.solid(B, [(*p, lo) for p in T], [(*p, hi) for p in T])
for u in pasos(-1.6, w+2.4, .9):
    techo(o.near, NO, SUELO, u-.22, u+.22, 1.3, 2.7, c1-.02)
# Beige stair box behind, and sloping glass over the west balconies.
SU.box(('Concrete', 'd9c79f'), 11.5, 20.5, alto, alto+5.2, -9.5, -2.5, back=True)
o.core.face(('Glass', '5c7486'), *[SU.at(u, y, d) for u, y, d in ((.4, alto+.95, -6), (9, alto+.95, -6), (9, alto+2.7, -11), (.4, alto+2.7, -11))])
# Podium, five levels: louvres over a dark gate and a cream pillar on the narrow west end, three light strips
# on the north wall. The south side stands against the neighbour and stays plain.
p = ccw(o.ring)
W0, W1 = (379.2, -471.1), (379.3, -477.0)
PW, PN = o.cara(W0, W1), o.cara(W1, (418.2, -497.2))
fuera = [i for i, f in enumerate(o.frentes(p)) if f.n[0] < -.9]
o.masa(p, o.pie, P0-.07, CR, set(fuera), 1.0)
muro(o, PW, CR, o.pie, P0-.07, [(.5, 4.7, o.pie, 1.6, 1.5), (.25, 4.85, 4.6, 8.7, .5), (.25, 4.85, 9.3, 13.6, .5)])
PW.quad(NEGRO, .5, 4.7, o.pie, 1.6, -1.45)
for a, b in ((4.6, 8.7), (9.3, 13.6)):
    PW.quad(NEGRO, .25, 4.85, a, b, -.45)
    for y in pasos(a+.12, b-.12, .3):
        banda(o.near, PW, ('Metal', '8d8c88'), .25, 4.85, y-.06, y+.06, -.3, -.1, False)
        PW.quad(('Metal', '8d8c88'), .25, 4.85, y-.06, y+.06, -.2, o.mid)
PW.box(CR, 4.95, 5.85, o.pie, P0+.5, 0, .7)
for y in (5.4, 6.6, 7.8):
    PN.quad(('Glass', '8ea5b3'), 1.0, PN.width-1.0, y, y+.5, .06, o.mid)

# Pool deck on the podium roof beside the tower, seen from the air.
for a, b, color, y in (((1.5, 15.5), (-7.5, -1.2), ('Concrete', 'cfc3a6'), .09), ((3.5, 13.0), (-5.6, -2.6), ('Glass', '49b3bd'), .16)):
    techo(o.core if y > .1 else o.mid, PN, color, PN.width-a[1], PN.width-a[0], b[0], b[1], P0-1.07+y, True)

cima_v = o.floor+P0-.07  # top of this podium, where the neighbour joins


# w385055675: curved podium of charcoal parking bands in front of The Landmark, with a white balconied tower
o = Torre('w385055675', 'Torre blanca de las bandas grises')
B, CR, GR = ('Concrete', 'efeeea'), ('Concrete', 'd8d0bf'), ('Concrete', '71767c')
OSC, GRIS, LUZ = ('Concrete', '3c4044'), ('Concrete', 'a9afb9'), ('Glass', 'fff4d6')
ESM, TIENDA = ('Glass', 'b7cbcf'), ('Glass', '2a3033')
Y = lambda a: a-o.floor  # heights below are metres over the sea
W, E1, E2, E3 = (376.12, -463.92), (433.84, -425.58), (437.14, -451.85), (437.53, -458.31)
NW, SW, SE = (377.24, -469.68), (379.18, -471.12), (436.23, -462.31)
V = o.cara(E1, W)
# The mapped front has three points. The photos show one even curve, so a parabola joins them.
frente = [tuple((1-s)**2*a+2*s*(1-s)*b+s*s*c for a, b, c in zip(W, (403.3, -434.4), E1)) for s in (i/10 for i in range(11))]
L0 = plan(V, frente)


def cruce(p, q, r, s):
    """Where line p-q meets line r-s."""
    (a, b), (c, d) = (q[0]-p[0], q[1]-p[1]), (s[0]-r[0], s[1]-r[1])
    k = ((r[0]-p[0])*d-(r[1]-p[1])*c)/(a*d-b*c)
    return p[0]+a*k, p[1]+b*k


LADO_O, LADO_E = plan(V, [W, NW]), [(u+.06, d) for u, d in plan(V, [E1, E2])]
# The west corner of the two lower slabs is cut off; the shop and the balcony glass stand RETRO behind their edge.
CORTE, RETRO = 1.4, 1.5
s = CORTE/dist(W, NW)
PW = (W[0]+(NW[0]-W[0])*s, W[1]+(NW[1]-W[1])*s)
pw = plan(V, [PW])[0]
LADO_R = [(u+RETRO, d) for u, d in LADO_O]


def al(linea, e):
    """Parallel line that ends on the side walls of the building."""
    out = aparte(linea, e)
    if abs(linea[0][0]) < .01:
        out[0] = cruce(out[0], out[1], *LADO_O)
    if abs(linea[-1][0]-L0[-1][0]) < .01:
        out[-1] = cruce(out[-2], out[-1], *LADO_E)
    return out


def dentro(linea):
    """The same line, cut at the recessed west wall."""
    return [cruce(linea[0], linea[1], *LADO_R), *linea[1:]]


def corte(linea, a, b):
    """Part of a line between two stations u."""
    def en(u):
        for (p, q), (r, s) in zip(linea, linea[1:]):
            if u <= r+1e-6:
                return u, q+(s-q)*(u-p)/(r-p)
        return linea[-1]
    return [en(a), *[c for c in linea if a+.3 < c[0] < b-.3], en(b)]


def hondura(linea, u):
    """Depth of a line at station u."""
    return corte(linea, max(u, linea[0][0]), linea[-1][0])[0][1]


def en_x(x):
    """Station of the front at map coordinate x."""
    for (a, b), (p, q) in zip(zip(frente, L0), list(zip(frente, L0))[1:]):
        if x <= p[0]:
            return b[0]+(q[0]-b[0])*(x-a[0])/(p[0]-a[0])
    return L0[-1][0]


def tira(part, color, linea, ya, e0, yb, e1):
    """Ribbon between two offsets of a line, level or sloping."""
    a, b = al(linea, e0), al(linea, e1)
    for i in range(len(linea)-1):
        part.face(color, V.at(a[i+1][0], ya, a[i+1][1]), V.at(a[i][0], ya, a[i][1]), V.at(b[i][0], yb, b[i][1]), V.at(b[i+1][0], yb, b[i+1][1]))


def en_linea(u, e):
    """Station and depth of a point e metres outside the curve."""
    if not 1 < u < L0[-1][0]-1:
        return u, e
    antes = corte(L0, u-1, u)
    return aparte(antes+corte(L0, u, u+1)[1:], e)[len(antes)-1]


u_fin = L0[-1][0]
u_caja, u_alta, u_lob, u_tie, u_gar = (en_x(x) for x in (388.5, 385.0, 413.8, 420.5, 430.0))
FONDO = -3.2
TERRAZA, BAJO_T, TECHO_T = Y(18.4), Y(17.6), Y(21.6)
# Bands: underside over the sea, offset of the edge, first and last station.
bandas = ((21.6, -.35, CORTE, u_gar), (24.5, .0, u_alta, u_fin), (27.4, -.35, u_alta, u_fin), (30.3, .0, u_alta, u_fin))
cinta(o.core, V, TIENDA, dentro(al(corte(L0, 0, u_lob), FONDO)), o.pie, TECHO_T)
cinta(o.core, V, TIENDA, al(corte(L0, u_tie, u_gar), FONDO), o.pie, TECHO_T)
cinta(o.core, V, OSC, al(corte(L0, u_alta, u_fin), FONDO), TECHO_T, Y(24.5))
cinta(o.core, V, OSC, al(corte(L0, u_alta, u_fin), FONDO), Y(24.5), Y(30.3))
for n, (y, e, a, b) in enumerate(bandas):
    y, L = Y(y), corte(L0, a, b)
    fuera = al(L, e)
    cinta(o.core, V, GR, fuera, y+.4, y+1.45)
    tira(o.mid, OSC, L, y, e-.35, y+.4, e)
    tira(o.mid, B if n < 1 else ('Concrete', 'c9c5b8'), L, y+.01, FONDO, y+.01, e-.33)
    tira(o.mid, SUELO, L, y+.3, FONDO, y+.3, e-.15)
    cinta(o.mid, V, shade_c(GR, .8), al(L, e-.15), y+.3, y+1.45)
    tira(o.near, GR, L, y+1.45, e-.15, y+1.45, e)
    for k, ((u, d), (v, g)) in enumerate(((fuera[0], al(L, FONDO)[0] if n else pw), (fuera[-1], al(L, FONDO)[-1]))):
        part = o.core if n > 0 and k or n+k == 0 else o.mid
        part.face(GR, V.at(u, y, d), V.at(v, y, g), V.at(v, y+1.45, g), V.at(u, y+1.45, d))
    if n < 1:  # lamps in the white soffits
        for u in pasos(a+1.5, b-1.5, 3.2):
            for k in (-.9, -2.2):
                c = V.at(*en_linea(u, e+k)[:1], 0, en_linea(u, e+k)[1])[:2]
                o.near.post(LUZ, c, c, o.floor+y-.03, o.floor+y+.005, .11, .11, 6)
    else:  # ribs of the bare concrete soffits
        for u in pasos(a+1.2, b-1.2, 1.5):
            p, q = en_linea(u, FONDO+.1), en_linea(u, e-.5)
            cinta(o.near, V, ('Concrete', 'b9b4a6'), [p, (q[0]+.01, q[1])], y-.28, y)
            cinta(o.near, V, ('Concrete', 'b9b4a6'), [(p[0]+.16, p[1]), (q[0]+.17, q[1])], y-.28, y)
    if n < 3:  # posts of the open parking levels
        for u in pasos(max(a, u_alta)+2, b-1.5, 6.5):
            c = V.at(en_linea(u, -1.7)[0], 0, en_linea(u, -1.7)[1])[:2]
            o.mid.post(('Concrete', 'd2cfc6'), c, c, o.floor+y+.3, o.floor+y+2.9, .3, .3, 4, False)
# Decks: a lower one over the west end, the main one under the tower. Both end at The Landmark.
d_bajo, d_alto = Y(21.85), Y(30.47)
borde = [PW]+[V.at(u, 0, d)[:2] for u, d in al(corte(L0, CORTE, u_fin), -.45)[:3]+al(L0, -.15)[3:]]
cu = V.at(*en_linea(u_alta, -.15)[:1], 0, en_linea(u_alta, -.15)[1])[:2]
s = (cu[0]-SW[0])/(SE[0]-SW[0])
cn = (SW[0]+(SE[0]-SW[0])*s, SW[1]+(SE[1]-SW[1])*s)
i = next(k for k, c in enumerate(borde) if c[0] > cu[0]+.3)
o.plano(o.core, SUELO, ccw([*borde[:i], cu, cn, SW, NW]), d_bajo)
o.plano(o.core, SUELO, ccw([cu, *borde[i:], E2, E3, SE, cn]), d_alto)
# West side of the three upper decks: the bands turn the corner and run back to The Landmark.
f = o.cara(cu, cn)
f.quad(OSC, 0, f.width, d_bajo, Y(31.6), -3.2)
for y in (24.5, 27.4, 30.3):
    banda(o.core, f, GR, 0, f.width, Y(y)+.04, Y(y)+1.45, -3.1, 0, False)
    f.quad(OSC, 0, f.width, Y(y)+.04, Y(y)+.4, .03, o.mid)
f = o.cara(cn, SE)
f.quad(CR, 0, f.width, cima_v-o.floor, Y(31.75))
for p, q in ((E2, E1), (E3, E2), (SE, E3)):
    f = o.cara(p, q)
    f.quad(CR, 0, f.width, o.pie, Y(31.75))

# West end: cream pier beside The Landmark, then a white frame with frosted glass over two storeys, under the slab edges.
a, b = (V.at(u, 0, d)[:2] for u, d in (cruce(*LADO_R, *plan(V, [NW, SW])), cruce(*LADO_R, *al(corte(L0, 0, u_caja), -1.9)[:2])))
f = o.cara(a, SW)
f.quad(CR, 0, f.width, o.pie, TECHO_T)
f = o.cara(NW, SW)
f.quad(GR, 0, f.width, BAJO_T, TERRAZA+.1, .03)
f.quad(GR, 0, f.width, TECHO_T, d_bajo+1.2)
f = o.cara(PW, NW)
f.quad(GR, 0, f.width, BAJO_T, TERRAZA+.1)
f.quad(GR, 0, f.width, TECHO_T, d_bajo+1.2)
c = al(corte(L0, CORTE, u_caja), -.45)[0]
o.core.face(GR, V.at(c[0], BAJO_T, c[1]), V.at(pw[0], BAJO_T, pw[1]), V.at(pw[0], TERRAZA+.1, pw[1]), V.at(c[0], TERRAZA+.1, c[1]))
c = al(corte(L0, CORTE, u_caja), FONDO)[0]
c = V.at(c[0], 0, c[1])[:2]
for color, y in ((B, BAJO_T+.015), (SUELO, TERRAZA), (B, TECHO_T+.015)):
    e = V.at(*al(corte(L0, CORTE, u_caja), -.45)[0][:1], 0, al(corte(L0, CORTE, u_caja), -.45)[0][1])[:2]
    o.plano(o.mid, color, ccw([NW, PW, e, c, a]), y)
f = o.cara(b, a)
f.quad(TIENDA, 0, f.width, TERRAZA, TECHO_T)
k = f.width
e = o.cara(V.at(*al(corte(L0, CORTE, u_caja), -.45)[0][:1], 0, al(corte(L0, CORTE, u_caja), -.45)[0][1])[:2], PW)
for g in (o.cara(PW, NW), e):  # the dark lower lip turns the corner
    for y in (BAJO_T, TECHO_T):
        g.quad(OSC, 0, g.width, y, y+.4, .025, o.mid)
muro(o, f, B, o.pie, BAJO_T, [(.9, k-.6, Y(15.3), Y(17.2), .12), (1.1, 3.1, Y(12.1), Y(14.5), .25)])
f.quad(ESM, .9, k-.6, Y(15.3), Y(17.2), -.12)
f.quad(TIENDA, 1.1, 3.1, Y(12.1), Y(14.5), -.25)
f.quad(MARCO, 2.07, 2.13, Y(12.1), Y(14.5), -.18, o.near)
for n in range(5):  # steps up to the west door
    y, d = Y(12.0)-.16*n, .3+.28*n
    o.mid.face(('Concrete', 'bfbcb4'), f.at(k, y, d), f.at(.5, y, d), f.at(.5, y, d-.28 if n else .01), f.at(k, y, d-.28 if n else .01))
    f.quad(('Concrete', 'b5b2aa'), .5, k, y-.16, y, d, o.mid)
caja = dentro(al(corte(L0, 0, u_caja), -1.9))
cinta(o.core, V, ESM, caja, o.pie, BAJO_T)
u, d = caja[-1]
lado(o.core, V, B, u, o.pie, BAJO_T, d-1.5, d, False)
largo = [(u, d+.1) for u, d in caja]
for a, b in ((o.pie, Y(12.0)), (Y(14.6), Y(15.2)), (Y(17.3), BAJO_T)):
    cinta(o.mid, V, B, largo, a, b)
U = pasos(caja[0][0]+.2, caja[-1][0]-.2, 2.3)
for k, u in enumerate(U):
    d = hondura(largo, u)
    w = .2 if k in (0, len(U)-1) else .05
    V.quad(B if w > .1 else BARRA, u-w, u+w, Y(12.0), BAJO_T, d+.04, o.mid if w > .1 else o.near)
for k in (3, 4):  # clear doors between the frosted panes
    a, b = U[k]+.08, U[k+1]-.08
    d = max(hondura(largo, a), hondura(largo, b))
    V.quad(TIENDA, a, b, Y(12.0), Y(14.5), d+.08, o.mid)
    V.quad(BARRA, (a+b)/2-.03, (a+b)/2+.03, Y(12.0), Y(14.5), d+.11, o.near)


def jardinera(a, b, e0, e1, alto, flor=None):
    """Charcoal planter with a sloping front, along the curve."""
    L = corte(L0, a, b)
    g = min(scene.walk_y(*V.at(*q[:1], 0, q[1])[:2]) for q in al(L, e1))-o.floor-.3
    tira(o.mid, OSC, L, g, e1, alto-.3, e1-.25)
    tira(o.mid, ('Concrete', 'c4c2bc'), L, alto-.3, e1-.1, alto, e1-.1)
    tira(o.mid, ('Concrete', 'c4c2bc'), L, alto, e0, alto, e1-.1)
    A, C = al(L, e0), al(L, e1-.1)
    for p, q in ((A[0], C[0]), (A[-1], C[-1])):
        o.mid.face(OSC, V.at(p[0], g, p[1]), V.at(q[0], g, q[1]), V.at(q[0], alto, q[1]), V.at(p[0], alto, p[1]))
    for u in pasos(a+.5, b-.5, .8):
        c = en_linea(u, (e0+e1)/2)
        c = V.at(c[0], 0, c[1])[:2]
        o.near.post(('Foliage', flor if flor and scene.rng.random() < .7 else scene.rng.choice(HOJA), 'leaf'), c, c, o.floor+alto-.05, o.floor+alto+scene.rng.uniform(.35, .6), .45, .28, 5)


def escalera(a, b, e0, e1, arriba, n):
    """Steps along the curve, from e1 up to e0."""
    L = corte(L0, a, b)
    for k in range(n):
        y, e = arriba-.16*(k+1), e0+(e1-e0)*(k+1)/n
        tira(o.mid, ('Concrete', 'b5b2aa'), L, y-.16, e, y, e)
        tira(o.mid, ('Concrete', 'bfbcb4'), L, y, e-(e1-e0)/n, y, e)


escalera(1.7, 4.2, -1.9, -.3, Y(12.0), 6)
jardinera(4.6, 10.6, -1.7, -.35, Y(12.5), 'b0333a')
escalera(11, 13.6, -1.9, -.4, Y(12.2), 4)
jardinera(14, u_caja-.3, -1.7, -.35, Y(12.9), 'b0333a')
for u, h in ((6.5, 3.0), (10.0, 2.6), (15.5, 2.8)):
    c = en_linea(u, -.9)
    palma(o, *V.at(c[0], 0, c[1])[:2], scene.walk_y(*V.at(c[0], 0, c[1])[:2])-.1, h, 1.7)

# Middle: lower shops between white piers, a terrace with a rail above them and its sloping stair.
T = corte(L0, CORTE, u_lob-3.4)
terraza = al(T, -.45)
cinta(o.core, V, GR, terraza, TERRAZA-.5, TERRAZA+.1)
tira(o.mid, OSC, T, BAJO_T, -.75, TERRAZA-.5, -.45)
tira(o.mid, B, T, BAJO_T+.01, FONDO, BAJO_T+.01, -.73)
tira(o.mid, SUELO, T, TERRAZA, FONDO, TERRAZA, -.46)
baranda(o.near, V, MARCO, [(c[0]+.12, c[1]) for c in plan(V, [NW, PW])]+al(T, -.6), TERRAZA+.1, .95, 1.3, .5)
cinta(o.mid, V, B, al(corte(L0, u_caja+.3, u_lob-3.4), FONDO+.45), BAJO_T-.5, BAJO_T)
U = pasos(u_caja+.5, T[-1][0]-.5, 4.4)
for u in U:
    q = en_linea(u, FONDO+.05)
    V.box(B, u-.4, u+.4, o.pie, BAJO_T, q[1], q[1]+.45, o.mid)
    V.quad(NEGRO, u-.08, u+.08, TERRAZA, TECHO_T, q[1]+.03, o.mid)
for a, b in zip(U, U[1:]):
    q = max(en_linea(u, FONDO)[1] for u in (a+.5, (a+b)/2, b-.5))
    for u in ((a+b)/2-.9, (a+b)/2+.9):
        V.quad(MARCO, u-.04, u+.04, o.pie, BAJO_T-.5, q+.06, o.near)
        V.quad(MARCO, u-.04, u+.04, TERRAZA, TECHO_T, q+.06, o.near)
    V.quad(MARCO, a+.1, b-.1, TERRAZA+2.5, TERRAZA+2.58, q+.06, o.near)
q = U[-1]
for a, b, c in ((q-3.2, q-.3, OSC), (U[2]+.2, U[3]-.2, NEGRO)):  # blank dark panels where the shops have signs
    V.quad(c, a, b, TERRAZA+.1, TECHO_T-.1, max(en_linea(a, FONDO)[1], en_linea(b, FONDO)[1])+.1, o.mid)
a, b = terraza[-1], en_linea(u_lob+.6, -.45)
g = [scene.walk_y(*V.at(u, 0, d)[:2])-o.floor for u, d in (a, b)]
for c, y0, y1, d in ((GR, -.55, .1, 0), (OSC, -4.0, -.5, -.05)):
    o.mid.face(c, V.at(b[0], g[1]-.3, b[1]+d), V.at(a[0], max(g[0]-.3, TERRAZA+y0), a[1]+d), V.at(a[0], TERRAZA+y1, a[1]+d), V.at(b[0], g[1]+.2+max(y1, -.3), b[1]+d))
for h in (.5, 1.0):
    o.near.face(MARCO, V.at(b[0], g[1]+.3+h-.05, b[1]-.1), V.at(a[0], TERRAZA+.1+h-.05, a[1]-.1), V.at(a[0], TERRAZA+.1+h, a[1]-.1), V.at(b[0], g[1]+.3+h, b[1]-.1))
n = 9
for k in range(n):
    u0, u1 = (a[0]+(b[0]-a[0])*(k+j)/n for j in (0, 1))
    y = TERRAZA-(TERRAZA-g[1]-.15)*(k+1)/n
    d = a[1]+(b[1]-a[1])*(k+.5)/n
    techo(o.mid, V, ('Concrete', 'bfbcb4'), u0, u1, d-1.5, d-.1, y, True)
    lado(o.mid, V, ('Concrete', 'b5b2aa'), u0, y, y+(TERRAZA-g[1]-.15)/n, d-1.5, d-.1, False)
jardinera(u_caja+2.5, u_caja+9, -1.3, -.35, scene.walk_y(*V.at(*en_linea(u_caja+5, -.5)[:1], 0, en_linea(u_caja+5, -.5)[1])[:2])-o.floor+.55)
c = en_linea(u_caja+1.4, -.9)
palma(o, *V.at(c[0], 0, c[1])[:2], scene.walk_y(*V.at(c[0], 0, c[1])[:2])-.1, 2.8, 1.6)

# Entrance: a deep lobby with dark glass doors, steps across its width, black stone left and a white pier right.
a, b = en_linea(u_lob, FONDO), en_linea(u_tie, FONDO)
h = max(a[1], b[1])-4.2
V.quad(('Glass', '1f2426'), a[0], b[0], o.pie, TECHO_T, h)
lado(o.core, V, OSC, a[0], o.pie, TECHO_T, h, a[1], False)
lado(o.core, V, B, b[0], o.pie, TECHO_T, h, b[1])
piso_l = Y(16.1)
o.mid.face(('Concrete', '8f8d88'), *[V.at(u, piso_l, d) for u, d in ((a[0], h), (b[0], h), en_linea(u_tie, -2.3), en_linea(u_lob, -2.3))])
o.mid.face(B, *[V.at(u, TECHO_T, d) for u, d in (b, (b[0], h), (a[0], h), a)])
escalera(u_lob, u_tie, -2.3, -.5, piso_l, 6)
for u in pasos(a[0]+.6, b[0]-.6, 1.35):
    V.quad(BARRA, u-.035, u+.035, piso_l, piso_l+2.6, h+.06, o.near)
V.quad(BARRA, a[0]+.6, b[0]-.6, piso_l+2.55, piso_l+2.65, h+.07, o.near)
V.quad(('Concrete', '4a4c4e'), a[0], b[0], piso_l+2.9, TECHO_T, h+.05, o.mid)
for u in pasos(a[0]+1, b[0]-1, 1.9):
    for d in (h+1.2, h+2.9):
        c = V.at(u, 0, d)[:2]
        o.near.post(LUZ, c, c, o.floor+TECHO_T-.05, o.floor+TECHO_T-.01, .13, .13, 6)
q = en_linea(u_tie+.45, -1.0)
V.box(B, u_tie, u_tie+.9, o.pie, TECHO_T, q[1]-2.1, q[1], o.core)
q = en_linea(u_lob-.5, FONDO)
V.box(OSC, u_lob-3.0, a[0]+.03, o.pie, TECHO_T, q[1]-.3, q[1]+.5, o.core)

# East shop: clear glass behind dark columns, steps between two planters.
G = corte(L0, u_tie+.9, u_gar)
cinta(o.mid, V, ('Glass', '3b474a'), al(G, FONDO+.5), o.pie, TECHO_T)
for u in pasos(G[0][0]+.5, G[-1][0]-.3, 2.9):
    q = en_linea(u, FONDO+.5)
    V.box(NEGRO, u-.2, u+.2, o.pie, TECHO_T, q[1], q[1]+.5, o.mid)
for u in pasos(G[0][0]+.5, G[-1][0]-.3, 1.45):
    V.quad(BARRA, u-.025, u+.025, Y(16.9), TECHO_T, en_linea(u, FONDO+.5)[1]+.05, o.near)
u0, u1 = G[0][0], G[-1][0]
y = scene.walk_y(*V.at(*en_linea((u0+u1)/2, -.4)[:1], 0, en_linea((u0+u1)/2, -.4)[1])[:2])-o.floor
jardinera(u0+.6, u0+2.8, -2.0, -.4, y+.9)
escalera(u0+2.9, u1-3.2, -2.2, -.4, y+.65, 4)
jardinera(u1-3.0, u1-.4, -2.0, -.4, y+.9)

# Garage mouth at the east end, two levels high, with a white pier at the corner.
a, b = en_linea(u_gar, FONDO), L0[-1]
V.quad(NEGRO, a[0], b[0]-.5*(3.5-a[1])-.4, o.pie, Y(24.5), a[1]-3.5)
lado(o.core, V, CR, a[0], TECHO_T, Y(24.5), a[1]-3.5, a[1]+2.8, False)
V.box(CR, a[0]-.9, a[0], o.pie, TECHO_T-.01, a[1]-3.5, a[1]+2.7, o.core)
V.box(B, b[0]-.8, b[0]-.05, o.pie, Y(24.5), b[1]-1.2, b[1]-.1, o.core)
for y in pasos(Y(17.6), Y(20.2), .3):
    V.quad(('Metal', '6b6e70'), a[0]+.5, b[0]-5, y-.05, y+.05, a[1]-3.4, o.near)

# Roof edge: round lamps on posts and planting.
for k, u in enumerate(pasos(u_alta+1.5, u_fin-1.5, 5.5)):
    q = en_linea(u, -.5)
    c = V.at(q[0], 0, q[1])[:2]
    o.near.post(BARRA, c, c, o.floor+d_alto, o.floor+Y(32.5), .06, .05, 5)
    o.near.post(B, c, c, o.floor+Y(32.5), o.floor+Y(32.72), .1, .2, 6)
    o.near.post(B, c, c, o.floor+Y(32.72), o.floor+Y(32.94), .2, .1, 6)
    if k % 2:
        q = en_linea(u+2, -.9)
        palma(o, *V.at(q[0], 0, q[1])[:2], o.floor+d_alto, 1.3, 1.1)

# Tower. 22 storeys over the deck (17 or 18 visible from the south, the rest from the height), one more in the east bay.
# The south and west strips at the west end stop one storey lower.
TO, TE = (410.4, -448.4), (434.9, -437.1)
NO_, NE_ = (416.75, -462.2), (436.6, -453.0)
piso = 2.7
base, filas = Y(30.6), 22
P = pisos(base, filas, piso)
alto = base+filas*piso
S_, O_, E_, N_ = o.cara(TE, TO), o.cara(TO, NO_), o.cara(NE_, TE), o.cara(NO_, NE_)
w, wn = O_.width, N_.width
corto, k = alto-piso+.35, 6.8
pt = lambda f, u, d=0: f.at(u, 0, d)[:2]
a, b, c = pt(S_, k), pt(S_, k, -2.4), pt(O_, w-2.4)
d, e, g = pt(O_, 3.9), pt(O_, 3.9, -6), pt(N_, wn-6)
for anillo, alta, libres in ((ccw([a, TE, NE_, g, e, d, c, b]), alto+.9, ([a, TE], [TE, NE_], [NE_, g], [d, c])),
                             (ccw([TO, a, b, c]), corto, ([TO, a], [c, TO])), (ccw([NO_, d, e, g]), corto, ([NO_, d], [NO_, g]))):
    o.masa(anillo, d_alto, alta, B, sin_muro(anillo, *libres), .5 if alta < alto else .9)
muro(o, S_, B, d_alto, corto, [logia(o, S_, 4.5, 6.6, P[:-1], B, 1.1, .45, .8, tope=2.35, puertas=1)], 0, k)
muro(o, S_, B, d_alto, alto+.9, [
    franja(o, S_, 7.9, 9.9, P, .85, 2.25, B, 2, hondo=.2),
    franja(o, S_, 13.2, 15.3, P, 1.3, 2.15, GRIS, 2, hondo=.14),
    franja(o, S_, 15.9, 22.6, P, .85, 2.25, B, 6, vuelo=.8, hondo=.16),
    franja(o, S_, 23.5, 26.7, P, .85, 2.25, B, 3, vuelo=.9, hondo=.2)], k)
o.mid.face(GRIS, *[S_.at(u, y, .03) for u, y in ((15.45, d_alto+.3), (13.05, d_alto+.3), (13.05, P[0]+1.3), (15.45, P[0]+1.3))])
for a, b in ((13.05, 13.2), (15.3, 15.45)):
    S_.quad(GRIS, a, b, d_alto+.3, alto+.2, .05, o.mid)
for a, b in ((16.9, 17.5), (19.9, 20.5)):
    for y in P:
        S_.quad(B, a, b, y+.85, y+2.25, .02, o.mid)
S_.box(B, 22.65, 23.0, d_alto, alto+.9, 0, .95, o.core)
for y in P:  # chunky boxes with slanted sides under the windows
    faja(o, S_, B, [(7.0, .03), (7.01, .05), (10.3, .05), (10.31, .03)], y-.25, y+.72, .95, o.mid)
    S_.quad(BARRA, 16.2, 16.8, y+.9, y+.94, .03, o.near)
for y in P[:-1]:
    faja(o, O_, B, [(w-2.1, .03), (w-1.5, .85), (w-.7, .85), (w-.13, .03)], y-.3, y+.7, .25, o.mid)
# West: a grey strip with a dark slot, two wide windows a storey between deep white slabs, a blank strip with
# pointed balcony ends at the south corner.
muro(o, O_, B, d_alto, corto, [franja(o, O_, 2.1, 3.6, P[:-1], .7, 2.3, GRIS, 1, hondo=.9)], 0, 3.9)
muro(o, O_, B, d_alto, alto+.9, [franja(o, O_, 4.3, w-2.5, P, .85, 2.25, B, 6, vuelo=.8, hondo=.2)], 3.9, w-2.4)
muro(o, O_, B, d_alto, corto, (), w-2.4, w)
m = (4.3+w-2.5)/2
for y in P:
    for a, b in ((4.3, 4.8), (m-.18, m+.18), (w-3.1, w-2.5)):
        O_.quad(B, a, b, y+.85, y+2.25, .02, o.mid)
# East: plain with one column of slots. North: no photo, so the same rhythm and a flat wall.
muro(o, E_, B, d_alto, alto+.9, [franja(o, E_, 5.8, 9.5, P, .9, 2.2, B, 2, vuelo=.35, hondo=.2)])
callada(o, N_, P[:-1], B, d_alto, corto, 4, 3.0, .9, 2.2)
N_.quad(B, 0, wn-6, corto, alto+.9)
# Roof: the east bay goes one storey higher. A pale penthouse with a dark slab stands flush over the middle bays;
# a taller box with a dark slab stands behind it, as the west view shows.
S_.box(B, 23.0, 26.95, alto+.02, alto+3.4, -6, -.02, back=True)
S_.quad(HUECO, 23.5, 26.7, alto+.95, alto+2.35, .04, o.mid)
banda(o.mid, S_, B, 23.4, 26.9, alto+2.5, alto+3.3, 0, .6)
S_.box(B, 7.2, 18.6, alto+.5, alto+3.1, -5, .03, back=True)
S_.box(HUECO, 18.6, 21.4, alto+.5, alto+3.1, -5, -1.4, back=True)
S_.box(OSC, 6.9, 21.7, alto+3.1, alto+3.55, -5.2, .35, o.core, back=True)
S_.box(B, 9.0, 16.0, alto+.1, alto+5.0, -10.6, -5.3, back=True)
S_.box(OSC, 8.2, 16.8, alto+5.02, alto+5.5, -11.2, -4.7, o.core, back=True)


scene.build('Diez torres de Punta Paitilla', limit=131000, far_limit=8000)
