# SPDX-License-Identifier: GPL-3.0-or-later
"""Calidonia · Frentes de Avenida Central.

Measured: the 28 building outlines and the storey tags come from OpenStreetMap.
Estimated: every bay, opening, recess, canopy and colour is read by eye from
open Mapillary captures of January 2024, February 2025 and October 2026. Heights
follow the photos where they differ from a tag: w387016196, w387016198,
w387016199, w387016201, w387020788, w366670411 and w1587476431 have a storey more
than tagged, the rear block of w387016203 has three more, w387015243 has two
fewer and w300882163 one fewer, with tall storeys.
Walls that no capture shows are plain. Signs are blank panels and posters are
plain colour fields.

Some outlines hold several bodies, so the low shop front and the taller block
behind it are separate volumes. The outline gap south of w1587476431 is filled
by the sheet-metal shop front that the captures show there.
"""
import json
from math import cos, radians, sin, tau
from pathlib import Path
import sys

from shapely import LineString, Point, Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import ROOT, Scene, axis, polygons, shift
from street_fronts import Building, Front, shade

scene = Scene(__file__, 1603)
azar = scene.rng
OSCURO, VIDRIO = ('Concrete', '35322f'), ('Glass', '33444a')
NEGRO, MARCO, ALUMINIO = ('Metal', '26282b'), ('Metal', 'd9dcda'), ('Metal', '8d9294')
BLANCO, LAMINA, GRIS = ('Concrete', 'ecebe6'), ('Metal', 'dfe1de'), ('Concrete', 'b4b2ab')
VIDRIOS = (VIDRIO, ('Glass', '2b393f'), ('Glass', '3c4f55'), ('Glass', '55656a'))
GENERO = ('7d4a41', '4d6176', '9c8a5c', 'aaa69b', '5d6b58', '6a5a68', '3a4046', '8a6a50', '8f9396')


VECINOS = [(b[0], b[1], scene.footprints[b[0]]) for name in scene.plan['tiles']
           for b in json.loads((ROOT/f'public/city/{name}.json').read_bytes())['buildings'] if b[0] in scene.footprints]


def tapado(ref, f, u):
    """Height of a neighbour that touches the wall at u, so no window is built behind it."""
    p = Point(*f.at(u, 0, .9)[:2])
    return max((h for other, h, shape in VECINOS if other != ref and shape.contains(p)), default=0)


def oscura(color, f=.7):
    return (color[0], shade(color[1], f))


class Casa(Building):
    """Volume on a mapped outline or on part of it. The floor meets the sidewalk at the street edge."""
    def __init__(self, ref, name, levels, wall, frente=0, points=None, floor=None, roof=('Concrete', '8f8b83')):
        mapped = scene.data[ref]
        if points is not None:
            scene.data[ref] = dict(mapped, points=points)
        super().__init__(scene, ref, name, levels, wall, roof)
        scene.data[ref] = mapped
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        ring = list(self.shape.exterior.coords)
        if floor is None:
            floor = max(scene.walk_y(*ring[frente]), scene.walk_y(*ring[frente+1]))+.02
        low = min(scene.walk_y(*p) for p in ring)-.5
        self.floor, self.base = floor, min(-.1, low-floor)
        for edge in self.edges:
            edge.floor, edge.part = floor, self.mid

    def cara(self, bearing):
        """Widest edge that looks to a compass bearing."""
        n = sin(radians(bearing)), -cos(radians(bearing))
        found = [i for i, f in enumerate(self.edges) if f.n[0]*n[0]+f.n[1]*n[1] > .9]
        return max(found, key=lambda i: self.edges[i].width)

    def linea(self, *edges):
        """Plan points of consecutive edges, left to right from the street."""
        self.done.update(edges)
        ring = list(self.shape.exterior.coords)
        return [ring[edges[0]+1]]+[ring[i] for i in edges]

    def liso(self, i, color=None, y0=None, y1=None):
        """Closed wall in the far mesh."""
        f = self.front(i)
        f.quad(color or self.wall, 0, f.width, self.base if y0 is None else y0, y1 or self.height, 0, self.core)
        return f

    def resto(self, color=None, ventanas=0, piso=3, manchado=0):
        """Close the walls nobody describes, with flat service windows if asked."""
        for i, f in enumerate(self.edges):
            if i in self.done:
                continue
            self.liso(i, color)
            if ventanas and f.width > 4:
                n = max(1, int(f.width//ventanas))
                # Every side wall gets its own window proportion.
                r, sill, high = azar.choice(((.35, 1.5, .7), (.6, 1, 1.2), (.8, 1.1, 1), (.5, .9, 1.4)))
                for y0, y1 in self.floors():
                    for k in range(n):
                        u = (k+.5)*f.width/n
                        if y0 >= max(piso, tapado(self.ref, f, u)-.5) and azar.random() < .8:
                            plana(self, f, u-r, u+r, y0+sill, min(y1-.3, y0+sill+high))
                            if azar.random() < .12:
                                f.cooler(u-.4, y0+sill-.75)
            if manchado and f.width > 4:
                manchas(self, f, 0, f.width, self.height, int(f.width*manchado), color=shade((color or self.wall)[1], .84))


def franja(ref, edge, d0, d1, u0=-99, u1=199):
    """Part of an outline between two depths behind one of its edges."""
    shape = orient(Polygon(scene.data[ref]['points']), 1)
    ring = list(shape.exterior.coords)
    f = Front(None, None, ring[edge], ring[edge+1], 0)
    strip = Polygon([f.at(u, 0, -d)[:2] for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    part = max(polygons(shape.intersection(strip)), key=lambda p: p.area)
    return list(orient(part.simplify(.05), 1).exterior.coords)[:-1]


def nivel(ref, edge):
    ring = list(orient(Polygon(scene.data[ref]['points']), 1).exterior.coords)
    return max(scene.walk_y(*ring[edge]), scene.walk_y(*ring[edge+1]))+.02


def desfase(points, d):
    """Mitred offset of a street line that runs left to right. Outward is positive."""
    out = []
    for i, p in enumerate(points):
        near = [axis(a, b) for a, b in zip(points[max(0, i-1):i+1], points[max(0, i-1)+1:i+2])]
        s = -sum(a[1] for a in near), sum(a[0] for a in near)
        k = len(near)*d/(s[0]**2+s[1]**2)
        out.append((p[0]+s[0]*k, p[1]+s[1]*k))
    return out


def tramos(b, points, part=None):
    """One Front per segment of a street line."""
    return [Front(part or b.mid, b.near, q, p, b.floor) for p, q in zip(points, points[1:])]


def plano(part, f, color, u0, u1, d0, d1, y, arriba=True):
    ring = [f.at(u, y, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
    part.face(color, *(ring if arriba else reversed(ring)))


def canto(part, f, color, u, y0, y1, d0, d1, derecha=True):
    """Upright face across the front, looking to the right or to the left."""
    ring = [f.at(u, y0, d0), f.at(u, y0, d1), f.at(u, y1, d1), f.at(u, y1, d0)]
    part.face(color, *(ring if derecha else reversed(ring)))


def losa(part, points, color, h, arriba=True):
    """Level polygon at an absolute height."""
    ring = [(*p, h) for p in list(orient(Polygon(points), 1).exterior.coords)[:-1]]
    part.face(color, *(ring if arriba else reversed(ring)))


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True, bajo=None):
    """Front, top, underside and ends of a projecting band."""
    f.quad(color, u0, u1, y0, y1, d1, part)
    plano(part, f, color, u0, u1, d0, d1, y1)
    plano(part, f, bajo or color, u0, u1, d0, d1, y0, False)
    if lados:
        canto(part, f, color, u0, y0, y1, d0, d1, False)
        canto(part, f, color, u1, y0, y1, d0, d1)


def prisma(part, color, points, lo, hi):
    ring = list(orient(Polygon(points), 1).exterior.coords)[:-1]
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring])


def plana(b, f, u0, u1, y0, y1, d=0, vidrio=None, marco=ALUMINIO):
    """Shallow service window with a raised frame."""
    f.quad(vidrio or azar.choice(VIDRIOS), u0, u1, y0, y1, d+.014, b.mid)
    for a, c, lo, hi in ((u0-.05, u0, y0, y1), (u1, u1+.05, y0, y1), (u0-.05, u1+.05, y1, y1+.05), (u0-.08, u1+.08, y0-.07, y0)):
        f.box(marco, a, c, lo, hi, d, d+.06, b.near)
    f.quad(marco, (u0+u1)/2-.02, (u0+u1)/2+.02, y0, y1, d+.035, b.near)


def piel(b, f, color, u0, u1, y0, y1, huecos=(), reveal=.2, d=0, vidrio=VIDRIOS, marco=MARCO, cols=2, rows=1,
         fondo=None, barra=.045, lejos=True, antepecho=None):
    """Wall with recessed windows. The far mesh keeps one flat back, the near one the reveals and frames."""
    if lejos:
        f.quad(fondo or oscura(color, .88), u0, u1, y0, y1, d-reveal, b.core)
    cortes = sorted({y0, y1, *[y for h in huecos for y in h[2:4] if y0 < y < y1]})
    for lo, hi in zip(cortes, cortes[1:]):
        u = u0
        for a, c in sorted((h[0], h[1]) for h in huecos if h[2] <= lo+1e-6 and h[3] >= hi-1e-6)+[(u1, u1)]:
            if a-u > .004:
                f.quad(color, u, a, lo, hi, d, b.mid)
            u = max(u, c)
    tonos = (vidrio,) if vidrio and isinstance(vidrio[0], str) else vidrio
    for a, c, lo, hi, *own in huecos:
        n = own[0] if own else cols
        # Zero panes marks a void, e.g. a balcony built by another helper.
        if not tonos or not n:
            continue
        f.recess(oscura(color, .9), a, c, lo, hi, d-reveal, d, b.near)
        f.quad(azar.choice(tonos), a, c, lo, hi, d-reveal+.014, b.mid)
        if marco:
            e = d-reveal+.05
            for i in range(n+1):
                u = min(c-barra, max(a, a+(c-a)*i/n-barra/2))
                f.quad(marco, u, u+barra, lo, hi, e, b.near)
            for j in range(rows+1):
                y = min(hi-barra, max(lo, lo+(hi-lo)*j/rows-barra/2))
                f.quad(marco, a, c, y, y+barra, e+.004, b.near)
        if antepecho:
            f.box(antepecho, a-.06, c+.06, lo-.08, lo, d, d+.09, b.near)


def lamina(b, f, color, u0, u1, y0, y1, d=0, paso=.34, alto=.05, vertical=True, lejos=False):
    """Ribbed metal sheet. Real folds near, one flat face farther away."""
    f.quad(color, u0, u1, y0, y1, d, b.core if lejos else b.mid)
    a, c = (u0, u1) if vertical else (y0, y1)
    n = max(1, round((c-a)/paso))
    s, e = (c-a)/n, d+.014
    for i in range(n):
        p, q, r = a+i*s, a+(i+.5)*s, a+(i+1)*s
        for (i0, e0), (i1, e1), tono in (((p, e), (q, e+alto), color), ((q, e+alto), (r, e), oscura(color, .8))):
            b.near.face(tono, *([f.at(i1, y0, e1), f.at(i0, y0, e0), f.at(i0, y1, e0), f.at(i1, y1, e1)] if vertical else
                                 [f.at(u1, i0, e0), f.at(u0, i0, e0), f.at(u0, i1, e1), f.at(u1, i1, e1)]))


def letrero(b, f, color, u0, u1, y0, y1, d=0, t=.14, borde=None):
    """Blank sign panel with thickness. Never add names or marks."""
    banda(b.mid, f, borde or oscura(color), u0, u1, y0, y1, d, d+t)
    f.quad(color, u0+.06, u1-.06, y0+.06, y1-.06, d+t+.014, b.mid)


def manchas(b, f, u0, u1, y1, n, d=0, color='b9b09a', largo=(.5, 2.4)):
    """Run-off stains under an edge, as thin tapering marks."""
    for i in range(n):
        u, w, h = azar.uniform(u0+.1, u1-.4), azar.uniform(.05, .2), azar.uniform(*largo)*1.25
        f.shape(('Concrete', shade(color, azar.choice((.9, .95, 1, 1.05)))), [(u+w*.6, y1-h), (u, y1), (u+w, y1)], d+.022+i % 5*.009, b.near)


def tubo(b, f, u, y0, y1, d=.07, color=('Metal', 'a9a79f'), r=.05):
    p = f.at(u, 0, d)[:2]
    b.near.post(color, p, p, f.floor+y0, f.floor+y1, r, r, 5)


def tirante(part, f, color, a, c, r=.03):
    """Slender member between two (u, y, d) points."""
    part.tube(color, [f.at(*a), f.at(*c)], r, 4)


def foco(b, f, u, y, largo=1.1, d=0, cae=.5):
    """Floodlight on an arm over a sign."""
    tirante(b.near, f, NEGRO, (u, y, d), (u, y-cae, d+largo))
    f.box(('Metal', '5a5f62'), u-.14, u+.14, y-cae-.16, y-cae+.04, d+largo-.06, d+largo+.16, b.near, True)


def interior(b, f, a, c, top, prof):
    """Open shop: dark room, rolled shutter, lamps and shelves with plain goods."""
    f.recess(('Concrete', '4a4640'), a, c, .02, top, -prof+.03, 0, b.near)
    f.box(('Metal', '8b8d89'), a, c, top-.3, top-.02, -.34, -.04, b.near, True)
    k = max(1, int((c-a)/2.6))
    for i in range(k):
        u = a+(i+.5)*(c-a)/k
        f.box(('Glass', 'f2f5f0'), u-.6, u+.6, top-.12, top-.05, -prof*.55, -prof*.55+.12, b.near, True)
    n = max(1, int((c-a)/1.15))
    for i in range(n):
        u, h, w = a+(i+.08)*(c-a)/n, azar.choice((1.3, 1.9, 2.1)), (c-a)/n*.82
        f.box(('Concrete', '8a7f70'), u, u+w, 0, h, -prof+.05, -prof+.45, b.near)
        for j in range(int(h/.45)):
            f.quad(('Concrete', azar.choice(GENERO)), u+.04, u+w-.04, .1+j*.45, .44+j*.45, -prof+.465, b.near)
    if c-a > 2.4:
        u = a+.25+azar.random()*(c-a-2)
        f.box(('Concrete', azar.choice(('a9a69d', '8f8a80', '77716a'))), u, u+1.4, 0, .95, -prof*.45, -prof*.45+.5, b.near, True)


def serie(w, kinds, h, m=.35, gap=.35):
    """Ground-floor openings side by side. kinds: (kind, share[, colour])."""
    total = sum(k[1] for k in kinds)
    size, u, out = w-2*m-gap*(len(kinds)-1), m, []
    for kind, share, *color in kinds:
        long = size*share/total
        out.append((u, u+long, kind, h, *color))
        u += long+gap
    return out


def bajos(b, points, y1, fondo, prof, muro, locales, soffit=('Concrete', 'c9c5bb'), piso='9b958a', columnas=None, luces=0):
    """Ground floor set back under the building along a street line.

    locales has one list per segment: (u0, u1, kind, height[, colour]). Kinds are
    abierto, cortina, vitrina, puerta and cuadro (a blank poster).
    """
    linea, atras = desfase(points, -fondo), desfase(points, -fondo-prof)
    for f in tramos(b, atras):
        f.quad(OSCURO, 0, f.width, b.base, y1, 0, b.core)
    for p, q, r, s in zip(points, points[1:], atras[1:], atras):
        losa(b.core, (p, q, r, s), soffit, b.floor+y1, False)
    if piso:
        for p, q, r, s in zip(points, points[1:], linea[1:], linea):
            losa(b.mid, (p, q, r, s), ('Concrete', piso), b.floor)
        for f in tramos(b, points):
            f.quad(('Concrete', shade(piso, .8)), 0, f.width, b.base, 0, 0, b.mid)
    # Cheeks of the recess.
    for e in (Front(b.mid, b.near, linea[0], points[0], b.floor), Front(b.mid, b.near, points[-1], linea[-1], b.floor)):
        e.quad(muro, 0, e.width, b.base, y1, .08)
    for f, lista in zip(tramos(b, linea), locales):
        f.quad(muro, 0, f.width, b.base, .02, 0, b.mid)
        piel(b, f, muro, 0, f.width, .02, y1, [(a, c, .02, h) for a, c, kind, h, *_ in lista if kind != 'cuadro'], 0, 0, None, None, lejos=False)
        for a, c, kind, h, *color in lista:
            color = color[0] if color else None
            if kind == 'abierto':
                interior(b, f, a, c, h, prof)
            elif kind == 'cuadro':
                letrero(b, f, color, a, c, .7, h, 0, .05)
            else:
                f.recess(oscura(muro, .8), a, c, .02, h, -.16, 0, b.near)
            if kind == 'cortina':
                f.shutter(a, c, 0, h, 0, .15, color or ('Metal', azar.choice(('9a9c98', '8f8f8a', 'a7a6a0'))))
                f.box(('Metal', '6f716e'), a, c, h-.24, h, -.14, .04, b.near)
            elif kind == 'vitrina':
                f.shopfront(a, c, 0, h, 0, .15, max(1, round((c-a)/1.25)), color or ('Metal', '4a4d4e'), glass=('Glass', '40525a'))
            elif kind == 'puerta':
                f.quad(color or ('Metal', '55585a'), a, c, 0, h, -.14, b.mid)
                f.quad(oscura(color or ('Metal', '55585a')), (a+c)/2-.02, (a+c)/2+.02, 0, h, -.12, b.near)
    for f in tramos(b, points):
        if columnas:
            color, lado, d, cada = columnas
            n = max(1, round(f.width/cada))
            for i in range(n+1):
                u = min(f.width-lado/2-.05, max(lado/2+.05, f.width*i/n))
                f.box(color, u-lado/2, u+lado/2, 0, y1, -d-lado, -d, b.mid, True)
        for i in range(luces):
            u = (i+.5)*f.width/luces
            f.box(('Glass', 'f4f6f1'), u-.55, u+.55, y1-.07, y1-.01, -fondo*.5-.07, -fondo*.5+.07, b.near, True)


def corona(b, color, y0, y1, grow, dentro=.3):
    """Roof edge all around, with top, underside and inner face."""
    outer = list(orient(b.shape.buffer(grow, join_style='mitre'), 1).exterior.coords)[:-1]
    inner = list(orient(b.shape.buffer(-dentro, join_style='mitre'), 1).exterior.coords)[:-1]
    b._top(color, Polygon(outer, [inner]), b.floor+y1)
    for p, q in zip(outer, outer[1:]+outer[:1]):
        b.core.face(color, (*p, b.floor+y0), (*q, b.floor+y0), (*q, b.floor+y1), (*p, b.floor+y1))
    for p, q in zip(inner, inner[1:]+inner[:1]):
        b.near.face(color, (*q, b.floor+b.height), (*p, b.floor+b.height), (*p, b.floor+y1), (*q, b.floor+y1))
    for poly in polygons(Polygon(outer).difference(b.shape)):
        b._under(oscura(color, .8), poly, b.floor+y0, b.core)


def cubierta(b, f, h):
    """Seams on sheet roofs. Patches, damp marks and a pipe run on slabs."""
    dentro = b.shape.buffer(-.35)
    west, north, east, south = b.shape.bounds
    c, a = ((west+east)/2, (north+south)/2), (-f.n[0], -f.n[1])
    far = east-west+south-north
    if b.roof[0] == 'Metal':
        paso = max(1.1, min(far/36, 2.2))
        for i in range(-int(far/paso/2), int(far/paso/2)+1):
            line = LineString([shift(c, a, s*far, i*paso) for s in (-1, 1)]).intersection(dentro)
            for g in getattr(line, 'geoms', [line]):
                if g.length > .5:
                    p, q = g.coords[0], g.coords[-1]
                    d = axis(p, q)
                    b.near.face(oscura(b.roof, .82 if i % 2 else 1.1), *[(*shift(e, d, 0, s*.06), h+.02) for e, s in ((p, -1), (q, -1), (q, 1), (p, 1))])
        return
    for i in range(min(22, int(b.shape.area/28))):
        k = h+.025+i % 4*.012
        x, z = azar.uniform(west, east), azar.uniform(north, south)
        l, w = azar.uniform(1, 4.5), azar.uniform(.8, 2.6)
        ring = [shift((x, z), a, i*l, j*w) for i, j in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        if dentro.contains(Polygon(ring)):
            b.near.face(oscura(b.roof, azar.choice((.84, .9, .94, 1.07, 1.13))), *[(*p, k) for p in ring])
    for _ in range(3):
        p = azar.uniform(west, east), azar.uniform(north, south)
        q = shift(p, a, azar.uniform(4, 9))
        if dentro.contains(LineString([p, q])):
            b.near.bar(('Metal', 'b9b7ae'), tuple((i+j)/2 for i, j in zip(p, q)), a, sum((i-j)**2 for i, j in zip(p, q))**.5, .1, h+.1, h+.2)


def azotea(b, f, cosas=(), parapet=.7, coping=None):
    """Roof slab, parapet and equipment. u along the front, d behind it."""
    if parapet:
        b.finish(parapet, coping, False, 0)
    else:
        b._top(b.roof, b.shape, b.floor+b.height)
    h, libre = b.floor+b.height, b.shape.buffer(-.9)
    cubierta(b, f, h)
    for kind, u, d, *extra in cosas:
        p = f.at(u, 0, -d)[:2]
        if not libre.contains(Polygon([(p[0]-.1, p[1]-.1), (p[0]+.1, p[1]-.1), (p[0], p[1]+.1)])):
            continue
        if kind == 'tanque':
            color = ('Metal', extra[0] if extra else '2f3437')
            b.near.bar(('Metal', '77736b'), p, f.a, 1.5, 1.5, h, h+.5)
            b.near.post(color, p, p, h+.5, h+1.9, .75, .75, 12)
            b.near.post(oscura(color, 1.2), p, p, h+1.9, h+2.15, .75, .28, 12)
        elif kind == 'caseta':
            w, l, t = extra
            b.mid.bar(b.wall, p, f.a, w, l, h, h+t)
            b.mid.bar(oscura(b.wall, .8), p, f.a, w+.4, l+.4, h+t, h+t+.16)
            e = Front(b.mid, b.near, f.at(u+w/2, 0, -d+l/2)[:2], f.at(u-w/2, 0, -d+l/2)[:2], h)
            e.quad(('Metal', '5d6164'), w*.3, w*.3+.9, 0, 2, .02, b.near)
        elif kind == 'unidad':
            b.near.bar(('Metal', 'c3c5c0'), p, f.a, 1.1, .8, h+.14, h+1)
            b.near.bar(('Metal', '565b5d'), p, f.a, .8, .55, h+1, h+1.03)
        elif kind == 'antena':
            b.near.post(ALUMINIO, p, p, h, h+1.3, .03, .03, 5)
            tip = f.at(u, 0, -d+.45)[:2]
            b.near.solid(('Metal', 'c8cbca'), [(*shift(p, (cos(t*tau/8), sin(t*tau/8)), .12), h+1.15) for t in range(8)],
                         [(*shift(tip, (cos(t*tau/8), sin(t*tau/8)), .5), h+1.45) for t in range(8)])
        elif kind == 'valla':
            # Billboard frame: legs, rails, braces and maybe a blank face.
            w, lo, hi, color = extra
            e = Front(b.mid, b.near, f.at(u+w/2, 0, -d)[:2], f.at(u-w/2, 0, -d)[:2], h)
            acero = ('Metal', '4b4f52') if color else ('Metal', '8c3a34')
            if color:
                e.box(color, 0, w, lo, hi, 0, .16, b.mid, True)
            n = max(2, round(w/2.2))
            for i in range(n+1):
                v = .06+(w-.12)*i/n
                e.box(acero, v-.05, v+.05, 0, hi, -.14, -.03, b.near, True)
                tirante(b.near, e, acero, (v, 0, -1.8), (v, hi*.8, -.1), .035)
            for y in (lo, (lo+hi)/2, hi-.05):
                e.box(acero, 0, w, y-.05, y+.05, -.21, -.14, b.near, True)


def macetas(b, f, u0, u1, y, d, n):
    """Potted plants on a balcony."""
    for _ in range(n):
        x, z, h = f.at(azar.uniform(u0, u1), y, d)
        s, color = azar.uniform(.4, .65), ('Foliage', azar.choice(('4b7434', '3c6230', '5d8340')), 'leaf')
        for a in (0, 1.6):
            i, j = cos(a)*s/2, sin(a)*s/2
            b.near.face(color, (x+i, z+j, h), (x-i, z-j, h), (x-i, z-j, h+s), (x+i, z+j, h+s), uv=[(s, 0), (0, 0), (0, s), (s, s)])


def ropa(b, f, u0, u1, y, d, n):
    """Laundry over a railing."""
    for i in range(n):
        u, w, h = azar.uniform(u0, u1-.7), azar.uniform(.3, .65), azar.uniform(.4, .8)
        f.quad(('Concrete', azar.choice(('3f66a8', 'c8d2dc', 'a8443c', 'e8e4da', '4b8c86', 'd1a24b'))), u, u+w, y-h, y, d+.03+i*.014, b.near)


def celosia(b, f, color, u0, u1, y0, y1, d=0, paso=.4, alto=.24, fondo=('Concrete', '4a4133')):
    """Block screen with staggered openings in front of a dark room."""
    f.quad(color, u0, u1, y0, y1, d, b.mid)
    rows, n = max(1, round((y1-y0)/alto)), max(1, round((u1-u0)/paso))
    s, w = (y1-y0)/rows, (u1-u0)/n
    for j in range(rows):
        for i in range(n+(j % 2)):
            a = u0+(i-.5*(j % 2)+.16)*w
            a, c = max(u0+.03, a), min(u1-.03, a+w*.68)
            if c-a > .06:
                f.quad(fondo, a, c, y0+(j+.22)*s, y0+(j+.78)*s, d+.014, b.near)


def galeria(b, f, color, u0, u1, y0, y1, fondo, hueco, baranda=None, reja=None, alto=1, techo=None, puertas=2):
    """Recessed balcony: room wall with openings, cheeks, ceiling and a solid or barred front."""
    plano(b.mid, f, oscura(color, .85), u0, u1, -fondo, 0, y0+.02)
    plano(b.mid, f, techo or oscura(color, .9), u0, u1, -fondo, 0, y1, False)
    canto(b.mid, f, oscura(color, .92), u0, y0, y1, -fondo, 0)
    canto(b.mid, f, oscura(color, .92), u1, y0, y1, -fondo, 0, False)
    f.quad(oscura(color, .95), u0, u1, y0, y1, -fondo, b.mid)
    w = (u1-u0)/puertas
    for k in range(puertas):
        a, c = u0+k*w+w*.14, u0+(k+1)*w-w*.1
        plana(b, f, a, c, y0+(.1 if k % 2 == 0 else .95), min(y0+2.45, y1-.25), -fondo, hueco)
    if baranda:
        f.box(baranda, u0, u1, y0, y0+alto, -.1, .02, b.mid, True)
    elif reja:
        f.railing(reja, u0, u1, y0, alto, -.08, .2)


# East side, north to south -------------------------------------------------
def gran_almacen(ref='w300882163'):
    """Cream department store: ribbed metal canopy over a deep arcade, blank walls with long slits."""
    crema, hueco = ('Concrete', 'e6d9b6'), ('Glass', '4b5a60')
    ring = [tuple(p) for p in list(orient(Polygon(scene.data[ref]['points']), 1).exterior.coords)[:-1]]
    calle = [ring[0], ring[5], ring[4], ring[3]]
    dentro = desfase(calle, -1.4)
    b = Casa(ref, 'Gran almacén', [4.3, 4.1, 4, 4.2], crema, points=[dentro[0], ring[1], ring[2], *dentro[:0:-1]], floor=13.95, roof=('Concrete', 'a09b90'))
    H = b.height
    linea = b.linea(5, 4, 3)
    w = [b.edges[i].width for i in (5, 4, 3)]
    locales = [serie(w[0], [('vitrina', 2), ('abierto', 2.4), ('vitrina', 2)], 3.1, .8, .8),
               serie(w[1], [('vitrina', 1.6), ('cuadro', 1, ('Concrete', 'a9b7a2')), ('abierto', 2), ('cuadro', 1, ('Concrete', 'c98f5c')), ('vitrina', 1.4)], 3.1, .8, .8),
               serie(w[2], [('cuadro', 1, ('Concrete', 'c7b98e')), ('puerta', .8, ('Metal', '2f5b3c')), ('cortina', 1.2), ('abierto', 2), ('abierto', 2), ('cortina', 1.2)], 3.1, .8, .8)]
    bajos(b, linea, 4.3, 4.4, 2.6, ('Concrete', 'c9bd9c'), locales, ('Concrete', 'a29e94'), None, (('Concrete', 'bdb195'), .5, 1.6, 7), 4)
    piso = Polygon(calle+desfase(calle, -5.8)[::-1])
    scene.sheet(b.mid, ('Concrete', 'a59f93'), piso, scene.walk_y, offset=.012)
    # Canopy: one folded sheet that follows the street line.
    fuera = desfase(calle, .5)
    for i, f in enumerate(tramos(b, fuera)):
        lamina(b, f, LAMINA, 0, f.width, 4.3, 8.5, 0, .36, .055, lejos=True)
        f.box(('Metal', 'b9bbb6'), 0, f.width, 4.18, 4.32, -.1, .09, b.mid)
        f.box(('Metal', 'b9bbb6'), 0, f.width, 8.48, 8.58, -.1, .09, b.mid)
        manchas(b, f, 0, f.width, 8.45, int(f.width/2.2), .08, 'c9cac4', (.8, 3.4))
        if i == 0:
            letrero(b, f, ('Metal', '2b7f86'), f.width-7.4, f.width-.5, 4.9, 8.3, .08, .2)
        elif i == 1:
            letrero(b, f, ('Metal', '33383a'), .5, 10.5, 4.9, 6.7, .08, .2)
    for p, q, r, s in zip(fuera, fuera[1:], dentro[1:], dentro):
        losa(b.core, (p, q, r, s), ('Metal', 'b4b6b0'), b.floor+8.5)
        losa(b.core, (p, q, r, s), ('Concrete', 'a29e94'), b.floor+4.3, False)
    for a, c in ((dentro[0], fuera[0]), (fuera[-1], dentro[-1])):
        Front(b.core, b.near, c, a, b.floor).quad(LAMINA, 0, 1.95, 4.3, 8.5)
    for i, largos in ((5, ((1, 14.5),)), (4, ((1.5, 19.5),)), (3, ((1.5, 15.2), (16.6, 28.5)))):
        f = b.edges[i]
        huecos = [(a, min(c, f.width-.6), y, y+.55, 7) for a, c in largos for y in (9.8, 11.8, 13.8)]
        piel(b, f, crema, 0, f.width, 8.5, H, huecos, .3, vidrio=hueco, marco=('Metal', '7b8082'), fondo=crema)
        for a, c, y, *_ in huecos:
            f.box(('Concrete', 'd3c6a2'), a-.15, c+.15, y-.2, y-.04, 0, .28, b.mid)
        f.box(('Concrete', 'd7caa6'), f.width-.25, f.width, 8.5, H, 0, .12, b.near)
        manchas(b, f, 0, f.width, H-.1, int(f.width/1.6), color='c9bb95', largo=(.6, 3))
    # South side: two hooded vents near the corner, then long slits over the side street.
    f = b.front(2)
    fajas = [(a, a+13, y, y+.5, 6) for a in (18, 34, 50) for y in (9.6, 11.9)]
    piel(b, f, crema, 0, f.width, b.base, H, fajas, .3, vidrio=hueco, marco=('Metal', '7b8082'), fondo=crema)
    for y in (9.2, 11.4):
        f.box(OSCURO, 6, 10.4, y, y+.62, 0, .05, b.mid)
        for k in range(8):
            f.box(('Concrete', 'd7caa6'), 6+k*.58, 6.1+k*.58, y, y+.62, .05, .34, b.near)
        f.box(('Concrete', 'd7caa6'), 5.8, 10.6, y+.62, y+.78, 0, .5, b.mid)
    f.box(crema, 13.6, 14.4, b.base, H+.4, 0, .5, b.mid)
    f.box(('Metal', 'e8e9e5'), .1, 5.2, 4.3, 8.5, 0, .35, b.mid)
    f.box(('Concrete', '8e8a80'), 15, f.width-2, 3.6, 3.8, 0, 2.2, b.mid)
    for k in range(9):
        u = 17+k*7
        tirante(b.near, f, NEGRO, (u, 5.2, .02), (u, 3.8, 2), .03)
    manchas(b, f, 0, f.width, H-.1, 46, color='c9bb95', largo=(.8, 4))
    # Green steel stand with condensers at the corner.
    verde = ('Metal', '38624a')
    for u in (6.2, 8.7, 11.2):
        for d in (.25, 1.9):
            tubo(b, f, u, b.base, 3.9, d, verde, .06)
    f.box(verde, 6, 11.4, 3.8, 3.95, .1, 2.05, b.mid, True)
    for u in (6.3, 8, 9.7):
        f.box(('Metal', 'b9bdb9'), u, u+1.35, 3.95, 5.1, .4, 1.6, b.near, True)
        f.quad(('Metal', '4d5355'), u+.12, u+1.23, 4.1, 4.95, 1.614, b.near)
    f = b.front(0)
    piel(b, f, crema, 0, f.width, b.base, H, [(f.width-a-14, f.width-a, y, y+.5, 6) for a in (4, 24, 46) for y in (9.6, 11.9)], .3,
         vidrio=hueco, marco=('Metal', '7b8082'), fondo=crema)
    manchas(b, f, 30, f.width, H-.1, 30, color='c9bb95', largo=(.8, 3))
    b.resto()
    f = b.edges[3]
    azotea(b, f, [('caseta', 12, 22, 9, 6, 3.2), ('caseta', 2, 48, 6, 8, 2.8), ('tanque', 22, 20), ('tanque', 24.4, 20)] +
           [('unidad', u, d) for u in (4, 8, 20) for d in (10, 14, 30, 34)], .9, ('Concrete', 'cfc3a2'))


def oficinas_reticula(ref='w387015238'):
    """Grey curtain-wall corner block: yellow frames, brown posts, navy band over the recessed shops."""
    gris, poste, amarillo = ('Concrete', 'b3b2ad'), ('Concrete', '83766a'), ('Metal', 'b3a061')
    b = Casa(ref, 'Oficinas de retícula', [3.9, 3, 3, 3.1], gris, 7, roof=('Concrete', '7f817f'))
    H = b.height
    paneles = VIDRIOS*2+(('Glass', '5c9fb0'), ('Glass', '8d6f6a'), ('Glass', 'cfcbbd'), ('Glass', 'b08f6c'))
    linea = b.linea(0, 7)
    w0, w = b.edges[0].width, b.edges[7].width
    bajos(b, linea, 3.9, 2.4, 2.2, ('Concrete', '8f8b84'),
          [serie(w0, [('cortina', 1), ('vitrina', 1.3), ('cortina', 1), ('vitrina', 1.3)], 2.9, .6, .8),
           serie(w, [('vitrina', 1.6), ('abierto', 1.4), ('vitrina', 1.4), ('abierto', 1.2), ('cortina', 1)], 2.9, .6, .7)],
          gris, '948e84', (poste, .42, .3, 6))
    for f in tramos(b, desfase(linea, -2.4)):
        f.box(('Concrete', '27345c'), .1, f.width-.1, 3.02, 3.86, .02, .1, b.mid)
    for i in (0, 7):
        f = b.edges[i]
        n = round(f.width/5.9)
        x = [1.1+(f.width-2.2)*k/n for k in range(n+1)]
        tramo = list(zip([.12]+[u+.2 for u in x], [u-.2 for u in x]+[f.width-.12]))
        huecos = [(a, c, y+.85, z-.1, 4 if c-a > 2 else 1) for y, z in b.floors()[1:] for a, c in tramo]
        for y, z in b.floors()[1:]:
            # Panes alternate clear glass with boards and curtains, as in the photos.
            for a, c in tramo:
                k = 4 if c-a > 2 else 1
                for j in range(k):
                    f.quad(azar.choice(paneles), a+(c-a)*j/k, a+(c-a)*(j+1)/k, y+.85, z-.72, -.225, b.near)
                f.box(amarillo, a, c, z-.76, z-.68, -.22, -.14, b.near)
        piel(b, f, gris, 0, f.width, 3.9, H, huecos, .25, marco=amarillo, barra=.06)
        for u in x:
            f.box(poste, u-.2, u+.2, 3.9, H, 0, .16, b.mid)
        for y, z in b.floors()[1:]:
            f.box(oscura(gris, 1.06), 0, f.width, y+.72, y+.85, 0, .22, b.near)
        manchas(b, f, 0, f.width, H-.05, 16, .01, '97958f', (.4, 1.2))
    f = b.edges[7]
    f.cooler(8.1, 7.05, .05)
    letrero(b, f, BLANCO, 13.1, 23.6, 4.75, 6.75, .17, .1)
    letrero(b, f, ('Concrete', 'c9cdd0'), 17.4, 21.6, 4.05, 4.7, .17, .1)
    tubo(b, f, f.width-.25, 0, H, .1)
    crema = ('Concrete', 'dccfa6')
    f = b.liso(6, crema)
    manchas(b, f, 0, f.width, H, 24, color='b9ab82', largo=(.8, 4))
    b.resto(ventanas=4)
    corona(b, ('Concrete', 'bdbbb4'), H-.15, H+1, .7, .25)
    azotea(b, b.edges[7], [('caseta', 15, 12, 5, 4, 2.6), ('tanque', 9, 11), ('antena', 20, 5), ('unidad', 6, 7), ('unidad', 8, 7), ('unidad', 5, 25), ('unidad', 12, 30)], 0)


def torre_aletas(ref='w387015240'):
    """Narrow cream tower: glazed end to the avenue, vertical fins on the side, red roof edge and shutters."""
    crema, rojo, pardo = ('Concrete', 'e7dfca'), ('Metal', 'c2312f'), ('Concrete', '7a4a3c')
    b = Casa(ref, 'Torre de aletas', [3.3, 2.2]+[3]*5, crema, 0, roof=('Concrete', 'a39d90'))
    H = b.height
    linea = b.linea(0, 3)
    largo = b.edges[3].width
    teja = ('Metal', 'a23a34')
    bajos(b, linea, 3.3, .5, 1.2, ('Concrete', 'a8a196'),
          [serie(b.edges[0].width, [('cortina', 1, teja)]*2, 2.9, .3, .5), serie(largo, [('cortina', 1, teja)]*8, 2.9, .5, .55)],
          crema, '8f8a80')
    f = b.edges[0]
    w = f.width
    piel(b, f, crema, 0, w, 3.3, H, [(.25, w-.25, y+.75, z-.12, 5) for y, z in b.floors()[2:]], .22, rows=2, marco=('Metal', 'd6d2c4'), barra=.07)
    for y, _ in b.floors()[2:]:
        f.box(('Concrete', 'f0ead9'), 0, w, y-.14, y+.14, 0, .34, b.mid)
        manchas(b, f, 0, w, y+.7, 5, color='b6a88c', largo=(.2, .5))
    f.cooler(5.2, 6.6, .1)
    letrero(b, f, ('Concrete', 'e3e6e2'), .15, w-.15, 3.85, 5.3, .01, .12)
    f.box(('Concrete', 'b5622f'), .05, w-.05, 3.32, 3.72, 0, .16, b.mid)
    f = b.edges[3]
    n = 15
    s = f.width/n
    huecos = [((i+.5)*s-.38, (i+.5)*s+.38, y+1.2, y+2.15) for k, (y, _) in enumerate(b.floors()[2:]) for i in range(n) if (i+k) % 2 == 0]
    piel(b, f, crema, 0, f.width, 3.3, H, huecos, .18, marco=('Metal', '595e60'), cols=1, rows=2)
    for i in range(n+1):
        u = min(f.width-.16, max(.02, i*s-.07))
        f.box(('Concrete', 'efe8d6'), u, u+.14, 5.5, H, 0, .42, b.mid)
    f.box(crema, 0, f.width, 5.3, 5.5, 0, .5, b.mid)
    for i in (0, 1, 2, 4, 6):
        letrero(b, f, ('Concrete', 'dfe3df'), .2+i*4.1, 4.1+i*4.1, 3.85, 5.2, .01, .1)
    f.box(('Concrete', 'b5622f'), 0, f.width, 3.32, 3.72, 0, .16, b.mid)
    for u, y in ((1.6, 7), (8.3, 6.5), (15.2, 12.6), (21.8, 6.6), (19.6, 9.5)):
        f.cooler(u, y, .05)
    # North side: bare grey wall with a tall brown sign field next to the avenue.
    f = b.front(1)
    gris = ('Concrete', 'c9c9c3')
    f.quad(gris, 0, f.width, b.base, H, 0, b.core)
    letrero(b, f, pardo, f.width-5.6, f.width-.2, 5.3, H-.4, 0, .1)
    manchas(b, f, 4, f.width-6, H, 24, color='a5a59d', largo=(1, 5))
    b.resto(ventanas=4.5)
    corona(b, rojo, H-.05, H+.85, .45)
    azotea(b, b.edges[0], [('tanque', 3.8, 9), ('caseta', 4, 18, 4, 3.4, 2.4), ('unidad', 3, 5), ('unidad', 4, 26)], 0)


def residencial_rojo(ref='w387015241'):
    """Red five-storey corner block: white square windows with bars, food-poster band, recessed shop."""
    rojo, blanco = ('Concrete', 'c8452f'), ('Metal', 'f0f0ec')
    b = Casa(ref, 'Residencial rojo', [3.9]+[3]*4, rojo, 0, roof=('Concrete', '8a8580'))
    H = b.height
    linea = b.linea(2, 1, 0)
    fn, fe, fo = b.edges[2], b.edges[1], b.edges[0]
    bajos(b, linea, 3.1, 1.3, 2.2, ('Concrete', 'e2ded3'),
          [serie(fn.width, [('puerta', .6, ('Metal', '6c6f70')), ('cortina', 1), ('cortina', 1), ('abierto', 1.3)], 2.5, .6, .6),
           [(1.1, 3, 'abierto', 2.5)], [(.4, 5.9, 'abierto', 2.5), (6.9, 8.1, 'puerta', 2.2, ('Metal', '4b5256'))]],
          ('Concrete', '8b2c22'), 'a29d92')
    for p in desfase(linea, -.28)[1:]:
        b.mid.post(('Concrete', 'e9e6dd'), p, p, b.floor, b.floor+3.1, .26, .26, 10)
    for f, us in ((fn, (2.2, 5.6, 8.2, 11.2, 14.6, 18.3)), (fe, (2.3,)), (fo, (1.9, 4.5, 7.3))):
        huecos = []
        for k, (y, _) in enumerate(b.floors()[1:]):
            for j, u in enumerate(us):
                r = (.3 if f is fo and j == 1 else .95 if f is fn and j in (1, 4) and k else .5)
                huecos.append((u-r, u+r, y+.95, y+2.35 if r != .95 else y+2.7, {.3: 2, .5: 3, .95: 4}[r]))
        piel(b, f, rojo, 0, f.width, 3.1, H, huecos, .16, marco=blanco, rows=5, barra=.05, vidrio=(VIDRIO, ('Glass', '4a4038'), ('Glass', '2b393f')))
        for a, c, lo, hi, *_ in huecos:
            for p, q, r, s in ((a-.1, a, lo-.1, hi+.1), (c, c+.1, lo-.1, hi+.1), (a, c, hi, hi+.1), (a, c, lo-.1, lo)):
                f.box(blanco, p, q, r, s, 0, .07, b.near)
        manchas(b, f, 0, f.width, H-.1, int(f.width/1.5), color='b23a27', largo=(.4, 1.8))
    for k, (y, _) in enumerate(b.floors()[1:]):
        fo.cooler(6.9, y+.3, .02)
        tirante(b.near, fo, ('Metal', '7b2f24'), (6.55, y+.6, .05), (6.2, y+3, .05), .035)
    tubo(b, fo, 8.75, 0, H, .1, ('Metal', 'a33624'))
    tubo(b, fn, 9.8, 0, H, .1, ('Metal', 'a33624'))
    for f, (p, q) in zip(tramos(b, desfase(linea, .3)), zip(linea, linea[1:])):
        letrero(b, f, ('Concrete', 'b59a78'), 0, f.width, 3.1, 4.35, -.3, .3, ('Concrete', '5a3a2e'))
        for i in range(int(f.width/1.1)):
            u, r = azar.uniform(.3, f.width-.8), azar.uniform(.16, .34)
            c = azar.uniform(3.5, 3.95)
            f.shape(('Concrete', azar.choice(('d9c6a2', '8d6b4d', 'c9ad82', '7d8f6e'))), [(u+r*cos(-t*tau/8), c+r*sin(-t*tau/8)) for t in range(8)], .03+i*.0007, b.near)
    b.resto(ventanas=4)
    corona(b, ('Concrete', '9c2e24'), H, H+.25, .45)
    azotea(b, fo, [('tanque', 5, 9), ('tanque', 5, 11.5, '8f9a9c'), ('caseta', 6, 14, 3.4, 3, 2.3)], 0)


def lamina_y_galerias(ref='w387015242'):
    """Low ribbed sign box with a maroon awning, and behind it a yellow block with teal balcony slabs."""
    floor = nivel(ref, 7)
    amarillo, jade = ('Concrete', 'ead27c'), ('Concrete', '4fa79a')
    t = Casa(ref, 'Galerías amarillas', [4.2]+[3]*4, amarillo, points=franja(ref, 7, 3.6, 99), floor=floor)
    H = t.height
    f = t.front(t.cara(283))
    w = f.width
    u = [0, .18*w, .44*w, .6*w, .86*w, w]
    f.quad(oscura(amarillo, .8), 0, w, t.base, H, -1.6, t.core)
    huecos = [(a, c, y+.02, z-.02, 0) for y, z in t.floors()[1:] for a, c in ((u[1], u[2]), (u[3], u[4]))]
    piel(t, f, amarillo, 0, w, t.base, H, huecos, .2, lejos=False)
    for k, (y, z) in enumerate(t.floors()[1:]):
        for a, c in ((u[1], u[2]), (u[3], u[4])):
            galeria(t, f, amarillo, a, c, y+.02, z-.02, 1.5, ('Glass', '4a4a40'), reja=('Metal', '5d5f5b'), alto=1.05)
            f.box(jade, a-.04, c+.04, y-.14, y+.12, 0, .5, t.mid)
            if (k+a) % 2 < 1.3:
                ropa(t, f, a+.1, c, y+1.05, 0, 2)
    for a, c in ((u[0], u[1]), (u[2], u[3]), (u[4], u[5])):
        f.box(amarillo, a+.05, c-.05, 4, H+.5, 0, .75, t.mid)
    manchas(t, f, 0, w, H, 10, .76, 'c2aa5c', (.8, 3))
    t.resto(ventanas=3.6, manchado=.5)
    azotea(t, f, [('tanque', 4, 6), ('caseta', 6, 12, 4, 4, 2.6), ('unidad', 3, 16), ('tanque', 7, 20, '8f9a9c')], .6)
    s = Casa(ref, 'Caja de lámina', [3.6, 3.9], ('Concrete', 'a9a8a2'), points=franja(ref, 7, 0, 3.6), floor=floor, roof=('Metal', '8f938f'))
    i = s.cara(283)
    f = s.edges[i]
    w = f.width
    bajos(s, s.linea(i), 3.6, .8, 2.2, ('Concrete', 'a39d92'), [serie(w, [('abierto', 1.2), ('abierto', 1), ('vitrina', .8)], 3, .3, .3)],
          columnas=(('Metal', 'c9cac5'), .16, .1, 4))
    f.quad(('Metal', 'bfc2bf'), 0, w, 3.6, 7.5, 0, s.core)
    lamina(s, f, ('Metal', 'bdc0bd'), 0, w, 3.6, 7.5, .05, .3)
    for a, c, lo, hi, tono in ((.8, 4.1, 5, 6.1, '2b4672'), (1, 4.2, 4, 4.7, '8fb2c4'), (4.8, 9.6, 6.3, 7.3, 'a04a38'), (7.6, 10.4, 4, 5.7, 'd9c04c')):
        letrero(s, f, ('Metal', tono), a, c, lo, hi, .11, .12)
    f.wedge(('Metal', '8d4b43'), .1, w-.1, 3.75, 3.2, .06, 1.7, .07, s.mid)
    f.box(('Metal', '77797a'), .1, w-.1, 2.95, 3.15, 1.62, 1.72, s.mid, True)
    for k in range(5):
        v = .3+(w-.6)*k/4
        tirante(s.near, f, NEGRO, (v, 2.95, .02), (v, 3.05, 1.6))
    manchas(s, f, 0, w, 7.45, 12, .11, 'b3b6b2', (.5, 2.6))
    s.resto(('Metal', '9fa29f'))
    azotea(s, f, [('unidad', 3, 1.8), ('unidad', 8, 1.8)], .25)


def supermercado_gris(ref='w387015243'):
    """Grey ribbed box with a yellow field over a deep lit arcade."""
    gris, amarillo = ('Metal', '85888a'), ('Metal', 'ecc930')
    b = Casa(ref, 'Supermercado gris', [3.9, 3.7, 3.7], ('Concrete', 'b5aba4'), 11, roof=('Metal', '9b9f9f'))
    H = b.height
    linea = b.linea(11, 10, 9)
    w = b.edges[11].width
    negro = ('Concrete', '5b5e5f')
    bajos(b, linea, 3.9, 4.2, 2.4, negro, [serie(w, [('abierto', 1.5), ('cuadro', .8, ('Concrete', 'e3c43a')), ('cortina', 1.3, ('Metal', '6d7172')), ('cuadro', .9, ('Concrete', '6a6e70')), ('abierto', 1.3)], 2.9, .8, .9), [], []],
          ('Concrete', 'd9d9d4'), 'a7a196', luces=4)
    f = tramos(b, desfase(linea, -4.2))[0]
    for a, c, lo, hi in ((.55, .8, 0, 3.2), (5.2, 5.45, 0, 3.2), (.55, 5.45, 2.95, 3.2)):
        f.box(('Metal', '3f8f45'), a, c, lo, hi, .02, .16, b.mid)
    f = b.edges[11]
    lamina(b, f, gris, 0, w, 3.9, 6.3, .02, .3, lejos=True)
    lamina(b, f, amarillo, 0, w*.86, 6.3, 9.7, .02, .3, lejos=True)
    lamina(b, f, gris, w*.86, w, 6.3, 9.7, .02, .3, lejos=True)
    lamina(b, f, gris, 0, w, 9.7, H, .02, .3, lejos=True)
    letrero(b, f, ('Concrete', 'f0cb2f'), 3.6, 11.2, 5.9, 10.2, .09, .1)
    f.quad(('Concrete', '3f8f45'), 4.1, 10.7, 6.3, 9.8, .22, b.mid)
    f.quad(('Concrete', 'c94a34'), 4.5, 10.3, 6.6, 9.3, .235, b.mid)
    f.box(('Metal', 'd6d8d4'), 0, w, 3.8, 3.95, 0, .16, b.mid)
    for u in (4.5, 7.4, 10.3):
        foco(b, f, u, H+.3, 1.4, .02, -.1)
    for i in (10, 9):
        f = b.edges[i]
        lamina(b, f, gris, 0, f.width, 3.9, H, .02, .3, lejos=True)
    b.resto(manchado=.5)
    azotea(b, b.edges[11], [('caseta', 5, 16, 6, 5, 2.4), ('unidad', 12, 8), ('unidad', 14, 8), ('unidad', 12, 12), ('unidad', 14, 12), ('tanque', 4, 24), ('unidad', 8, 30)], .5, ('Metal', '6f7375'))


def esquina_cerchas(ref='w387016196'):
    """White ribbed box that oversails the corner on lattice trusses."""
    b = Casa(ref, 'Esquina de cerchas', [4.4, 3.6, 3.6], ('Concrete', 'dcd9d0'), 5, roof=('Metal', 'a8aba8'))
    H = b.height
    linea = b.linea(5, 4)
    w, v = b.edges[5].width, b.edges[4].width
    bajos(b, linea, 4.4, 3.4, 2.2, ('Concrete', 'd6ccb4'),
          [serie(w, [('puerta', .6), ('abierto', 1), ('vitrina', .9), ('cortina', 1.7), ('cortina', 1.2), ('cortina', 1.2)], 3, .5, .6),
           serie(v, [('cortina', 1), ('puerta', .5)], 2.9, 1, .8)], ('Metal', '8d8f8c'), 'a8a093')
    for i in (5, 4):
        f = b.edges[i]
        lamina(b, f, ('Metal', 'eceeeb'), 0, f.width, 4.4, H, .02, .3, lejos=True)
        f.box(('Metal', 'c5c8c4'), 0, f.width, 4.28, 4.46, -.05, .1, b.mid)
        manchas(b, f, 0, f.width, H-.05, int(f.width/1.6), .08, 'd2d4cf', (.8, 4))
    f = b.edges[5]
    letrero(b, f, ('Metal', '2c559b'), 12.5, 21.5, 7.9, 10.9, .09, .22)
    letrero(b, f, ('Metal', 'd9532c'), 12.9, 21.9, 6, 7.8, .09, .22)
    letrero(b, f, ('Metal', 'd4568a'), .5, 3, 4.5, 5.6, .09, .14)
    letrero(b, f, ('Metal', 'e9e6ec'), 3.2, 5.8, 4.6, 5.8, .09, .14)
    f.box(('Concrete', 'f2eee2'), 8.2, 15.2, 3.45, 4.1, -3.3, -.9, b.mid, True)
    g = b.edges[4]
    letrero(b, g, ('Metal', '2c559b'), 2.2, 8.2, 7.9, 10.9, .09, .22)
    letrero(b, g, ('Metal', 'd9532c'), 2.2, 8.2, 6, 7.8, .09, .22)
    acero = ('Metal', 'c9c6bb')
    # Trusses run from the recessed wall to the overhanging edge.
    for e, us in ((f, (6.8, 16.2, 20, 24.2)), (g, (4.5, 7.8))):
        for u in us:
            tirante(b.mid, e, acero, (u, 4.3, -3.4), (u, 4.3, -.15), .05)
            tirante(b.near, e, acero, (u, 3.55, -3.4), (u, 4, -.15), .05)
            for k in range(5):
                a, c = -3.4+k*.65, -3.4+(k+1)*.65
                lo = 3.55+.45*k/5
                tirante(b.near, e, acero, (u, lo if k % 2 else 4.3, a), (u, 4.3 if k % 2 else lo+.09, c), .03)
    b.resto()
    azotea(b, f, [('unidad', 5, 5), ('unidad', 9, 5), ('unidad', 13, 8), ('caseta', 6, 11, 3, 3, 2.2)], .4)


def esquina_pilastras(ref='w701345664'):
    """Corner block in red and black: boxed sign, red pilasters, yellow block screens, dark floating roof."""
    rojo, ocre, negro = ('Concrete', 'bb3a35'), ('Concrete', 'd9b970'), ('Metal', '3a3e42')
    b = Casa(ref, 'Esquina de pilastras', [3.9, 3.5, 3, 3, 3], ocre, 0, roof=('Concrete', '76736d'))
    H = b.height
    linea = b.linea(1, 0)
    fn, fo = b.edges[1], b.edges[0]
    bajos(b, linea, 3.9, 1.5, 2.2, ('Concrete', '9c3a34'),
          [serie(fn.width, [('cortina', 1), ('cuadro', .6, ('Concrete', '4a3a38')), ('vitrina', 1.5), ('cuadro', .4, ('Concrete', '4a3a38')), ('vitrina', 1.5)], 2.9, .5, .5),
           serie(fo.width, [('vitrina', 1.5), ('vitrina', .9), ('abierto', 1.1)], 2.9, .5, .4)], ('Concrete', '54504c'), '9f988c',
          ((rojo[0], '98312d'), .5, .15, 5.4))
    caja = desfase(linea, .7)
    for f, fin in zip(tramos(b, caja), (None, None)):
        banda(b.core, f, negro, 0, f.width, 3.9, 7.4, -.7, 0)
        letrero(b, f, ('Concrete', 'c33d37'), .9, f.width-.9, 4.5, 6.9, .01, .1)
        for k in range(1, int((f.width-1.8)/2.4)+1):
            f.quad(('Concrete', '9f312c'), .9+k*2.4, .94+k*2.4, 4.55, 6.85, .14, b.near)
    def alto(f, pilas, paños):
        f.quad(oscura(ocre, .7), 0, f.width, 7.4, H, -1.35, b.core)
        huecos = [(a, c, y+.02, z-.02, 0) for y, z in b.floors()[2:] for a, c, kind in paños if kind == 'balcon']
        huecos += [(a, c, y+1, z-.45, 3 if c-a > 1.5 else 1) for y, z in b.floors()[2:] for a, c, kind in paños if kind == 'ventana']
        piel(b, f, ocre, 0, f.width, 7.4, H, huecos, .25, lejos=False, antepecho=('Concrete', 'd8cba6'))
        for y, z in b.floors()[2:]:
            for a, c, kind in paños:
                if kind == 'balcon':
                    galeria(b, f, ocre, a, c, y+.02, z-.02, 1.3, VIDRIO, baranda=('Concrete', 'd3b46e'), alto=.85, puertas=1)
                elif kind == 'celosia':
                    celosia(b, f, ocre, a+.1, c-.1, y+.35, z-.3, .05)
                else:
                    f.box(('Concrete', 'd8cba6'), a-.1, c+.1, z-.42, z-.3, 0, .55, b.mid)
                    if azar.random() < .4:
                        f.cooler((a+c)/2-.4, y+.35)
        for a, c in pilas:
            f.box(rojo, a, c, 7.4, H, 0, .5, b.mid)
            # Patches where the red paint is worn.
            for _ in range(7):
                u, y = azar.uniform(a+.08, c-.3), azar.uniform(7.6, H-.9)
                f.quad(('Concrete', 'dcc3bb'), u, u+azar.uniform(.1, .2), y, y+azar.uniform(.3, .7), .515, b.near)
    w = fo.width
    alto(fo, ((0, .9), (3.1, 4.1), (6.4, 7.4), (9.9, w)), ((.9, 3.1, 'balcon'), (4.1, 6.4, 'balcon'), (7.4, 9.9, 'balcon')))
    w = fn.width
    alto(fn, ((3.4, 4.1), (6.9, 7.6), (9.2, 11.2), (14.4, 15.2), (18, 18.8), (w-.7, w)),
         ((.5, 3.2, 'ventana'), (4.1, 6.9, 'celosia'), (7.8, 9, 'ventana'), (11.4, 14.2, 'ventana'), (15.2, 18, 'balcon'), (18.8, w-.7, 'balcon')))
    b.resto(ventanas=4)
    corona(b, negro, H, H+.35, 1)
    azotea(b, fo, [('caseta', 6, 11, 4, 5, 2.4), ('tanque', 4, 16), ('unidad', 3, 5)], 0)


def casa_ocre(ref='w1587476431'):
    """Narrow cream house: worn ochre patch, two small windows, dark concrete mezzanine and broken eave."""
    crema = ('Concrete', 'e5dcc0')
    b = Casa(ref, 'Casa del parche ocre', [3.2, 3, 3.1, 3.3], crema, 3, roof=('Concrete', '9a8f7c'))
    H = b.height
    f = b.edges[3]
    w = f.width
    bajos(b, b.linea(3), 3.2, 1.3, 2.4, ('Concrete', '6f6a60'), [serie(w, [('abierto', 1.3), ('cortina', .9), ('puerta', .4)], 2.6, .3, .3)], ('Concrete', '77736a'), '8f897e')
    vieja = ('Concrete', '7f7c73')
    piel(b, f, vieja, .0, w, 3.2, 6.2, [(.5, 2.4, 4, 5.5, 3), (2.9, 4.8, 4, 5.5, 3), (5.3, 7.4, 4, 5.5, 3)], .3, -.5, VIDRIO, ('Metal', '5b5e5c'))
    plano(b.core, f, crema, 0, w, -.8, 0, 6.2, False)
    f.box(vieja, 0, w, 3, 3.24, -.8, 1, b.mid)
    for k in range(11):
        u = .25+k*(w-.8)/10
        f.box(oscura(vieja, .85), u, u+.3, 2.72+azar.uniform(-.1, .12), 3, .7, .96, b.near, True)
    piel(b, f, crema, 0, w, 6.2, H, [(1.7, 2.35, 8.1, 9.5, 1), (4.9, 5.55, 8.1, 9.5, 1)], .16, 0, VIDRIO, ('Metal', '9b9c98'), rows=2)
    f.shape(('Concrete', 'd3a24f'), [(.8, 7.9), (.7, 10.2), (1.1, 11.8), (3.4, 11.9), (5.9, 11.7), (6.9, 10.9), (6.6, 9), (6.8, 8), (5.7, 7.9), (5.7, 9.7), (4.7, 9.7), (4.7, 7.8), (2.5, 7.9), (2.5, 9.7), (1.5, 9.7), (1.5, 7.9)], .016, b.near)
    f.quad(crema, 3.1, 4, 7.7, 10.4, .03, b.near)
    manchas(b, f, 0, w, H, 9, .032, 'c9bd9a', (.4, 1.6))
    g = b.front(2)
    piel(b, g, crema, 0, g.width, b.base, H, [(u, u+.8, y+1, y+2.2, 1) for y, _ in b.floors()[2:] for u in (4, 9.5, 14.5)], .16, vidrio=VIDRIO, marco=('Metal', '9b9c98'), rows=2, fondo=crema)
    manchas(b, g, 0, g.width, H, 26, color='bfae88', largo=(.5, 3.5))
    b.resto()
    corona(b, ('Concrete', '5b2e2a'), H, H+.22, .25)
    azotea(b, f, [('tanque', 4, 9), ('unidad', 4, 14)], 0)


def relleno_lamina(ref='w1587476431'):
    """Shop with blue-grey sheet panels in the gap of the map between two outlines."""
    a, c = [list(orient(Polygon(scene.data[r]['points']), 1).exterior.coords) for r in ('w1587476431', 'w387016198')]
    norte, sur = (a[3], a[2]), (c[0], c[1])
    pts = [norte[0], sur[0], shift(sur[0], axis(*sur), 15), shift(norte[0], axis(*norte), 15)]
    pts = list(orient(Polygon(pts), 1).exterior.coords)[:-1]
    b = Casa(ref, 'Local de lámina sin huella', [3.6, 3], ('Concrete', 'a8a79f'), points=pts, floor=nivel(ref, 3), roof=('Metal', '8a8479'))
    i = b.cara(284)
    f = b.edges[i]
    w = f.width
    bajos(b, b.linea(i), 3.6, 1.6, 2.8, ('Concrete', '625e57'), [serie(w, [('abierto', 1.2), ('abierto', 1.2)], 3, .25, .3)], ('Concrete', '6a675f'), '8f897e')
    banda(b.core, f, ('Metal', '9fb0be'), .05, w-.05, 3.45, 7.3, 0, .55)
    n = 8
    for k in range(n+1):
        u = .05+(w-.16)*k/n
        f.box(('Metal', '75858f'), u, u+.06, 3.45, 7.3, .55, .6, b.near)
    f.quad(('Metal', 'b4c3cf'), .1, w-.1, 3.5, 4.1, .566, b.mid)
    b.resto()
    azotea(b, f, [('unidad', 3, 4)], 0)


def almacen_marco(ref='w387016198'):
    """Ribbed white front in a blue-grey steel frame, half of it a black sign field."""
    b = Casa(ref, 'Almacén del marco azul', [4.4, 3.2, 3.2], ('Concrete', 'cdc8ba'), 4, roof=('Metal', '7d7a72'))
    H = b.height
    f = b.edges[4]
    w = f.width
    bajos(b, b.linea(4), 4.4, 2.6, 2.4, ('Concrete', '5f5a54'), [serie(w, [('vitrina', 1.2), ('abierto', 1.2), ('abierto', 1.1), ('vitrina', 1)], 3.1, .4, .5)],
          ('Concrete', '6f6b63'), '9d9589', (('Concrete', '5f5a54'), .35, 1.6, 7))
    marco = ('Metal', '51656d')
    lamina(b, f, ('Metal', 'd9dad4'), 0, w, 4.4, H, .02, .32, lejos=True)
    letrero(b, f, ('Metal', '262629'), .6, 7.3, 6, H-.75, .08, .12)
    letrero(b, f, ('Metal', '232325'), .6, 7.3, 4.5, 5.5, .08, .1)
    letrero(b, f, ('Metal', 'd0d2cd'), 8, 10.4, 6.6, 9, .08, .08)
    for a, c, lo, hi in ((0, .45, 4.4, H), (w-.45, w, 4.4, H), (0, w, H-.25, H), (0, w, 4.3, 4.5)):
        f.box(marco, a, c, lo, hi, 0, .3, b.mid)
    for k in range(7):
        u = .7+k*.95
        f.quad(('Metal', 'b9c4c2'), u, u+.7, H-.68, H-.42, .1, b.near)
    f.quad(NEGRO, w-1.5, w-.7, 4.7, 5.9, .11, b.near)
    # Sagging sheet eave.
    n = 9
    for k in range(n):
        u0, u1 = w*k/n, w*(k+1)/n
        y = H+.22+azar.uniform(-.05, .05)
        b.mid.solid(('Metal', '4e4a45'), [f.at(u0, y-.07, -1.2), f.at(u1, y-.07, -1.2), f.at(u1, y-.3, .75), f.at(u0, y-.3, .75)],
                    [f.at(u0, y, -1.2), f.at(u1, y, -1.2), f.at(u1, y-.23, .75), f.at(u0, y-.23, .75)])
    b.resto(manchado=.8)
    azotea(b, f, [('unidad', 4, 8), ('tanque', 9, 14)], .2)


def panel_punta(ref='w387016199'):
    """Projecting box with a white panel cut to a point over red boards."""
    b = Casa(ref, 'Panel en punta', [4.4, 4.2, 4.2], ('Concrete', 'd5d1c6'), 5, roof=('Metal', '6d6a63'))
    H = b.height
    f = b.edges[5]
    w = f.width
    bajos(b, b.linea(5), 4.4, 2.4, 2.6, ('Concrete', '6a655e'), [serie(w, [('abierto', 1.3), ('abierto', 1)], 3, .3, .3)], ('Concrete', '8b877d'), '9d9589')
    d, rojo = 1.6, ('Metal', '8e3a34')
    banda(b.core, f, rojo, 0, w, 4.4, H, 0, d, bajo=('Concrete', '9b968a'))
    for k in range(13):
        y = 4.6+k*.3
        f.box(oscura(rojo, .8), .02, w-.02, y, y+.05, d, d+.03, b.near)
    punta = [(w*.56, 4.45), (w*.4, 4.45), (0, 8.5), (0, H), (w, H), (w, 8.3)]
    blanco = ('Metal', 'e9eae5')
    f.shape(blanco, punta, d+.09, b.mid)
    for (u, y), (v, z) in zip(punta, punta[1:]+punta[:1]):
        b.near.face(oscura(blanco, .8), f.at(u, y, d), f.at(v, z, d), f.at(v, z, d+.09), f.at(u, y, d+.09))
    for u in (w*.33, w*.67):
        f.quad(('Metal', 'a9aaa5'), u, u+.03, 7 if u < w/2 else 7.2, H, d+.104, b.near)
    f.quad(NEGRO, w*.78, w*.985, 4.9, 6.5, d+.05, b.near)
    manchas(b, f, 1, w-1, H-.2, 9, d+.1, '8f8d86', (.8, 2.4))
    # Ribbed south cheek of the box.
    e = Front(b.mid, b.near, f.at(w, 0, 0)[:2], f.at(w, 0, d)[:2], b.floor)
    lamina(b, e, ('Metal', 'dcddd8'), 0, d, 4.45, H-.05, .012, .27, .04)
    e = Front(b.mid, b.near, f.at(0, 0, d)[:2], f.at(0, 0, 0)[:2], b.floor)
    lamina(b, e, ('Metal', 'dcddd8'), 0, d, 4.45, H-.05, .012, .27, .04)
    f.box(('Metal', '55524c'), -.15, w+.15, H, H+.16, -1, d+.35, b.mid, True)
    tirante(b.near, f, ('Metal', '5b4a42'), (w*.62, 9.9, d), (w+1.2, 8.4, d+.9), .09)
    b.resto(manchado=.7)
    azotea(b, f, [('unidad', 3, 6)], 0)


def local_carbon(ref='w387016200'):
    """Charcoal two-storey restaurant with a white frame, a ribbon window and a long white canopy."""
    carbon, blanco = ('Concrete', '3c4043'), ('Concrete', 'e9eae7')
    b = Casa(ref, 'Local carbón', [3.4, 6.4], carbon, 3)
    H = b.height
    f = b.edges[3]
    w = f.width
    bajos(b, b.linea(3), 3.4, .6, 2.6, carbon, [serie(w, [('cortina', .7, ('Metal', '6d7274')), ('vitrina', 2), ('abierto', 1.3), ('puerta', .6, ('Metal', '2f3335'))], 2.8, .3, .3)], blanco, '8d877c')
    piel(b, f, carbon, 0, w, 3.4, H, [(1.7, 9.3, 5.4, 8, 6)], .45, marco=NEGRO, barra=.06, vidrio=('Glass', '42555a'))
    for a, c, lo, hi in ((.9, 1.45, 4.6, 8.75), (.9, w, 8.3, 8.75)):
        f.box(blanco, a, c, lo, hi, 0, .5, b.mid)
    banda(b.mid, f, blanco, -.0, w-.1, 3.4, 4.55, 0, 1.3)
    letrero(b, f, ('Concrete', 'f1efe9'), .2, 7.8, 3.5, 4.45, 1.3, .06)
    for u, tono in ((1, 'd8973a'), (2.6, 'c4473a'), (4, 'b5793f'), (5.8, 'b5793f')):
        f.quad(('Concrete', tono), u, u+.8, 3.68, 4.25, 1.39, b.near)
    f.box(('Metal', 'b8302a'), w-2.6, w-1.2, 3.3, 4.75, .4, 1.55, b.mid, True)
    for u in (1.8, 4.6, 7.6):
        f.box(('Glass', 'f4f6f1'), u, u+.5, 3.33, 3.39, .5, .65, b.near, True)
    b.resto(('Concrete', '9a9790'))
    azotea(b, f, [('unidad', 3, 5), ('unidad', 5, 5), ('unidad', 7, 5), ('unidad', 4, 12), ('tanque', 8, 16)], .35, ('Metal', '5a5f62'))


def tienda_amarilla(ref='w387016203'):
    """Tan shop with a yellow sign box and a row of flags, and an older balconied block on the back corner."""
    floor = nivel(ref, 0)
    canela, amarillo, gris = ('Concrete', 'b08d58'), ('Metal', 'e6c52e'), ('Concrete', 'b9bcbb')
    torre = franja(ref, 3, -1, 13, 0, 5.6)
    resto = Polygon(scene.data[ref]['points']).difference(Polygon(torre).buffer(.001, join_style='mitre'))
    resto = max(polygons(resto), key=lambda p: p.area).simplify(.05)
    b = Casa(ref, 'Tienda amarilla', [3.8, 4.6], canela, points=list(orient(resto, 1).exterior.coords)[:-1], floor=floor, roof=('Metal', '94908a'))
    H = b.height
    i = b.cara(284)
    f = b.edges[i]
    w = f.width
    bajos(b, b.linea(i), 3.8, 1.2, 2.4, oscura(canela, .9), [serie(w, [('cortina', 1.3, ('Metal', '6e7477')), ('abierto', 1.5), ('cuadro', .5, ('Concrete', 'a5493b')), ('abierto', 1.3)], 3, .6, .7)], canela, '9d9589')
    f.quad(canela, 0, w, 3.8, H, 0, b.core)
    banda(b.core, f, amarillo, 1, w, 4.9, 7.3, 0, 1)
    f.quad(('Concrete', 'dfe0d8'), 7.4, 11.6, 5.3, 6.9, 1.03, b.mid)
    f.quad(('Concrete', '6d7d5a'), 7.7, 11.3, 5.5, 6.7, 1.045, b.near)
    letrero(b, f, ('Metal', 'b23a30'), 4.4, 6.4, 3.9, 4.7, .3, .1)
    for k, tono in enumerate(('e0c02c', '4b6fa8', 'c03a3a', '8fa98a', 'c03a3a', '5a7ab5', 'd8b92f')):
        u = 1.4+k*(w-2)/6.4
        tirante(b.near, f, ALUMINIO, (u, 7.3, .8), (u, 9.2, .95), .02)
        b.near.face(('Metal', tono), f.at(u+.55, 8.5, .9), f.at(u+.02, 7.8, .85), f.at(u+.02, 9.2, .95))
    manchas(b, f, 0, w, H, 9, color='8e7043', largo=(.3, 1))
    # Back street: tan wall with shutters under a yellow band.
    i = b.cara(133)
    g = b.front(i)
    v, y = g.width, scene.walk_y(*g.at(g.width/2, 0)[:2])-floor
    piel(b, g, canela, 0, v, b.base, H, [(.6, 3, y, y+2.8, 1), (4.2, 6.8, y, y+2.8, 1)], .15, vidrio=('Metal', '9b9f9f'), marco=None, fondo=canela)
    for a, c in ((.6, 3), (4.2, 6.8)):
        for k in range(1, 9):
            g.quad(('Metal', '7f8383'), a, c, y+k*.3, y+k*.3+.03, -.11, b.near)
    letrero(b, g, amarillo, .2, v-.2, 5.6, 7.4, 0, .2)
    b.resto(manchado=.4)
    azotea(b, f, [('unidad', 4, 9), ('unidad', 7, 9), ('caseta', 10, 20, 3.5, 4, 2.3), ('tanque', 5, 26)], .5, oscura(canela, 1.1))
    t = Casa(ref, 'Bloque de balcones curvos', [4.6, 3, 3, 3, 3], gris, points=torre, floor=scene.walk_y(-2172, 584)+.05)
    i = t.cara(133)
    f = t.front(i)
    w, H = f.width, t.height
    claro, turquesa = ('Concrete', 'd5d8d6'), ('Concrete', '4fc0b4')
    piel(t, f, gris, 0, w, t.base, H, [(.5, 1.7, y+1, y+2.3, 3) for y, _ in t.floors()[1:]]+[(2.5, 3.4, y+.1, y+2.3, 1) for y, _ in t.floors()[1:]], .18, vidrio=(VIDRIO, ('Glass', '35507c')))
    for k, (y, z) in enumerate(t.floors()[1:]):
        f.quad(turquesa if k == 2 else claro, .05, w-.05, y+2.35, z-.15, .016, t.near)
        # Slab with a rounded outer corner and a solid curved parapet.
        arco = [(0, 1.3), (w-1.2, 1.3)]+[(w-1.2+1.2*sin(a*tau/16), .1+1.2*cos(a*tau/16)) for a in range(1, 5)]
        ring = [(0, 0)]+arco
        t.mid.face(claro, *[f.at(u, y-.16, d) for u, d in ring])
        t.mid.face(('Concrete', 'b5b3ab'), *[f.at(u, y+.01, d) for u, d in reversed(ring)])
        for (u, d), (v, e) in zip(arco, arco[1:]):
            t.mid.face(claro, f.at(v, y-.16, e), f.at(u, y-.16, d), f.at(u, y+.85, d), f.at(v, y+.85, e))
            t.near.face(claro, f.at(u, y, d-.02), f.at(v, y, e-.02), f.at(v, y+.85, e-.02), f.at(u, y+.85, d-.02))
        t.mid.face(claro, f.at(0, y-.16, 1.3), f.at(0, y-.16, 0), f.at(0, y+.85, 0), f.at(0, y+.85, 1.3))
        if k in (0, 2):
            f.cooler(.3, y+1.2, .05)
        ropa(t, f, .3, w-1.5, y+.95, 1.28, 2)
        macetas(t, f, .4, w-1.4, y+.7, 1.15, 2)
    f.box(('Concrete', '5b5a57'), .05, w-.05, 2.9, 4.1, 0, .06, t.mid)
    f.quad(('Concrete', 'dfe0db'), .2, w-.3, .1, 2.8, .02, t.mid)
    f.quad(('Concrete', '6d6760'), 3.6, 5, .1, 2.3, .034, t.near)
    t.resto(ventanas=3.5, manchado=.7)
    azotea(t, f, [('tanque', 2.8, 6), ('caseta', 3, 9.5, 3, 2.6, 2.2)], .8)


def marquesina_roja(ref='w387016202'):
    """Grey block over a wide red canopy, with a red and grey rear front on the back street."""
    gris, rojo = ('Concrete', '8b8f90'), ('Metal', 'c4392d')
    frente = nivel(ref, 0)
    b = Casa(ref, 'Marquesina roja', [3.9, 3, 3, 3, 3], gris, points=franja(ref, 0, 0, 42), floor=frente)
    H = b.height
    i = b.cara(284)
    f = b.edges[i]
    w = f.width
    bajos(b, b.linea(i), 3.9, 3.8, 2.4, ('Concrete', '8a6b4d'), [serie(w, [('vitrina', 1.4), ('abierto', 2), ('abierto', 1)], 3, .4, .4)],
          ('Concrete', 'dedbd2'), 'a39b8e', (('Concrete', 'e6e4dc'), .3, 2.3, 3.2), 3)
    banda(b.core, f, rojo, 0, w, 3.7, 5.2, 0, 2.1, bajo=('Concrete', 'dedbd2'))
    letrero(b, f, ('Concrete', 'e6e2da'), 3.1, 5, 3.85, 5.1, 2.1, .06)
    for u in (.6, 6.4):
        f.quad(('Concrete', 'c9a05a'), u, u+1.5, 4, 4.9, 2.116, b.near)
    for u in (1.5, 3.9, 6.3, 8.6):
        for d in (-1.3, .6):
            f.box(('Glass', 'f6f3e2'), u, u+.24, 3.66 if d > 0 else 3.84, 3.69 if d > 0 else 3.89, d, d+.24, b.near, True)
    piel(b, f, gris, 0, w, 5.2, H, [(4.4, 6, y+.9, z-.45) for y, z in b.floors()[2:]]+[(6.9, 9.1, y+.9, z-.45, 3) for y, z in b.floors()[2:]], .2)
    lamina(b, f, ('Metal', 'b9bdba'), .1, 3.9, 5.2, H-.3, .05, .3)
    for k, (y, _) in enumerate(b.floors()[2:]):
        f.cooler(4.7 if k % 2 else 7.4, y+.2, .02)
        f.box(('Concrete', '77706a'), 6.2, 6.7, y, y+3, 0, .25, b.near)
    b.resto(ventanas=4.5, piso=6, manchado=.5)
    e = b.edges[b.cara(140)] if any(q.n[0] > .4 and q.n[1] > .4 for q in b.edges) else b.edges[b.cara(104)]
    for k, (y, z) in enumerate(b.floors()[3:]):
        for u in (1, 4, 7):
            if u+1.6 < e.width:
                plana(b, e, u, u+1.6, y+.9, z-.5, .02)
        e.cooler(min(e.width-1, 2.9), y+.3, .03)
    azotea(b, f, [('tanque', 5, 8), ('caseta', 5, 20, 5, 4, 2.6), ('unidad', 3, 12), ('unidad', 7, 30), ('tanque', 4, 34)], .7)
    piso = scene.walk_y(-2176.5, 589)+.05
    t = Casa(ref, 'Trasera roja', [3.4, 4], ('Concrete', '9c3a36'), points=franja(ref, 0, 42, 99), floor=piso)
    i = t.cara(140)
    f = t.edges[i]
    w = f.width
    negro = ('Concrete', '2f3033')
    bajos(t, t.linea(i), 3.4, .5, 1.6, negro, [serie(w, [('cortina', 1, ('Metal', '3a3c3f')), ('cuadro', 1.6, ('Concrete', 'a52f2c')), ('puerta', .7, ('Metal', '77797a'))], 2.6, .5, .9)], negro, '8f897e')
    banda(t.core, f, t.wall, 0, w, 3.4, t.height, 0, .6)
    huecos = ((1.2, 2, 5.2, 6.5), (4.6, 6.4, 5.2, 6.5))
    for a, c, lo, hi in huecos:
        plana(t, f, a, c, lo, hi, .6, VIDRIO, NEGRO)
    f.box(oscura(t.wall, .85), 0, w, 6.9, 7.05, .6, .72, t.near)
    f.box(('Concrete', '6d7274'), 7.4, 11.6, 4.5, 12.5, -.2, 1.1, t.mid, True)
    f.box(('Metal', 'cf4a2a'), 7.2, 11.8, 3.5, 4.5, -.1, 1.3, t.mid, True)
    t.resto()
    azotea(t, f, [], .3)


def paneles_azules(ref='w387016201'):
    """Blue sheet screen over a boxed white sign, louvred band and shutters under a concrete canopy."""
    azul = ('Metal', '2c55a4')
    b = Casa(ref, 'Paneles azules', [3.7, 3.1, 3, 3], ('Concrete', 'b2aea4'), 4, roof=('Metal', '8a8f92'))
    H = b.height
    f = b.edges[4]
    w = f.width
    bajos(b, b.linea(4), 3.7, 1.7, 1.8, ('Concrete', '8e857b'),
          [serie(w, [('cortina', 1, ('Metal', '5f6365')), ('cortina', 1, ('Metal', '55595b')), ('abierto', .9), ('cortina', 1, ('Metal', '77797a')), ('cuadro', .5, ('Concrete', 'c9c2b4'))], 2.9, .4, .25)],
          ('Concrete', 'b8b4aa'), '9d968a')
    f.quad(('Metal', '22417f'), 0, w, 3.7, H, 0, b.core)
    n = 14
    for k in range(n):
        a, c = w*k/n+.04, w*(k+1)/n-.04
        b.near.solid(azul if k % 3 else ('Metal', '30599f'), [f.at(a, 7.4, .02), f.at(c, 7.4, .02), f.at(c-.08, 7.4, .14), f.at(a+.08, 7.4, .14)],
                     [f.at(a, H+.5, .02), f.at(c, H+.5, .02), f.at(c-.08, H+.5, .14), f.at(a+.08, H+.5, .14)])
    f.quad(azul, 0, w, 7.4, H, .015, b.mid)
    banda(b.core, f, ('Metal', 'eceef0'), 0, w, 6, 9.3, 0, .95)
    f.quad(('Metal', 'f3f4f4'), .15, w-.15, 6.1, 9.2, .966, b.mid)
    f.quad(('Metal', '3a5da8'), 1.2, 8, 6.9, 8.3, .98, b.mid)
    f.quad(('Metal', 'd0452f'), 4, 8.4, 6.5, 6.7, .98, b.near)
    banda(b.mid, f, ('Metal', '46607a'), .6, w-.5, 4.3, 6, 0, .6)
    for k in range(6):
        y = 4.38+k*.27
        b.near.face(('Metal', '5a7691'), f.at(w-.5, y, .68), f.at(.6, y, .68), f.at(.6, y+.22, .61), f.at(w-.5, y+.22, .61))
    banda(b.core, f, ('Concrete', 'bcb8ae'), 0, w, 3.7, 4.3, 0, 1.3)
    tirante(b.near, f, ('Metal', '5b4a42'), (8.4, 12.2, .1), (12.4, 9.4, 1.9), .09)
    b.resto(ventanas=4.5, piso=6)
    azotea(b, f, [('caseta', 9, 9, 5, 4, 2.4), ('unidad', 4, 5), ('unidad', 6, 5), ('tanque', 13, 11)], .5)


def esquina_curva(ref='w701345662'):
    """Apricot corner block with green trim and a curved dark glass bay."""
    naranja, verde, vidrio = ('Concrete', 'e3b878'), ('Concrete', '6fa077'), ('Glass', '2c3c44')
    b = Casa(ref, 'Esquina curva', [3.7, 3.2, 3.2, 3.3], naranja, 0)
    H = b.height
    orden = (0, 6, 5, 4, 3)
    linea = b.linea(*orden)
    gris = ('Metal', '666b6c')
    w = [b.edges[i].width for i in orden]
    bajos(b, linea, 3.7, .7, 1.4, naranja, [serie(w[0], [('cortina', 1.2, gris), ('cortina', 1.2, gris)], 2.8, .5, .5), [(.5, w[1]-.4, 'cortina', 2.8, gris)], [],
          serie(w[3], [('cortina', 1, gris), ('puerta', .8)], 2.8, .9, .6), serie(w[4], [('puerta', .6), ('cortina', 1.3, gris), ('cortina', 1.3, gris)], 2.8, .8, .9)],
          ('Concrete', 'd9c9a4'), 'b3a892')
    # Eave with a light lattice below it.
    alero = desfase(linea, .75)
    for p, q, r, s in zip(alero, alero[1:], linea[1:], linea):
        losa(b.core, (p, q, r, s), verde, b.floor+3.95)
        losa(b.mid, (p, q, r, s), oscura(naranja, .9), b.floor+3.7, False)
    for f in tramos(b, alero):
        f.quad(verde, 0, f.width, 3.7, 3.95, 0, b.mid)
        n = max(1, round(f.width/1))
        for k in range(n):
            u = (k+.5)*f.width/n
            tirante(b.near, f, MARCO, (u, 3.66, -.05), (u, 3.35, -.72), .018)
    for i, (a, c) in {0: (3.6, w[0]), 6: (0, w[1]), 5: (0, w[2]), 4: (0, 2)}.items():
        f = b.edges[i]
        f.quad(vidrio, a, c, 3.95, H-.3, .02, b.core)
        n = max(1, round((c-a)/1.15))
        for k in range(n+1):
            u = a+(c-a)*k/n
            f.box(('Metal', '59696e'), max(a, u-.025), min(c, u+.025), 3.95, H-.3, .02, .07, b.near)
        for y, z in b.floors()[1:]:
            for h in (y+.25, y+1.25, z-.7):
                f.box(('Metal', '59696e'), a, c, h, h+.04, .02, .06, b.near)
        f.quad(vidrio, a, c, 3.7, 3.95, .02, b.core)
        f.box(verde, a, c, H-.3, H, 0, .12, b.mid)
    f = b.edges[6]
    letrero(b, f, ('Concrete', '4f5557'), .2, w[1]-.1, 4.9, 6.3, .08, .05)
    letrero(b, f, ('Concrete', 'b98a86'), .1, w[1]-.1, 4, 4.8, .08, .06)
    for i, a, c, us in ((0, 0, 3.6, ((.5, 3.1),)), (4, 2, w[3], ((2.6, 4.6), (5.2, 7.2))), (3, 0, w[4], ((.9, 2.9), (4.2, 6.2), (7.4, 9.4), (10.5, 12.2)))):
        f = b.edges[i]
        huecos = [(p, q, y+.95, y+2.4) for y, _ in b.floors()[1:] for p, q in us]
        piel(b, f, naranja, a, c, 3.7, H, huecos, .18, marco=('Metal', 'c9ccca'), rows=1, antepecho=verde)
        for y, _ in b.floors()[1:]:
            f.box(verde, a, c, y+2.72, y+2.84, 0, .08, b.near)
            if y > 4:
                f.box(oscura(naranja, .95), a, c, y-.12, y+.1, 0, .32, b.near)
        if i == 4:
            f.cooler(5.6, 4.1, .05)
        manchas(b, f, a, c, H-.3, 5, color='c19860', largo=(.3, 1.2))
    f = b.edges[0]
    f.box(verde, 3.45, 3.62, 3.95, H, 0, .1, b.mid)
    b.resto()
    corona(b, verde, H, H+.55, .12)
    azotea(b, b.edges[4], [('tanque', 5, 3), ('unidad', 2.5, 3)], 0)


# West side, north to south -------------------------------------------------
def reja_ladrillo(ref='w387020789'):
    """Cream brick grid: eight bays of blue glass between grey and yellow posts, billboard frame on the roof."""
    crema, ladrillo, amarillo = ('Concrete', 'ece2c6'), ('Concrete', 'cdb995'), ('Metal', 'b8923f')
    b = Casa(ref, 'Retícula de ladrillo', [3.8, 4.6, 2.9, 2.9, 2.1], crema, 8, roof=('Concrete', 'aaa392'))
    H = b.height
    f = b.edges[8]
    w = f.width
    bajos(b, b.linea(8), 3.8, 2.8, 2.8, ('Concrete', '857c6b'),
          [serie(w, [('abierto', 1.5), ('abierto', 1.5), ('cortina', .9, ('Metal', '3a6b93')), ('vitrina', 1), ('abierto', 1.2), ('puerta', .5)], 3, .4, .4)],
          ('Concrete', '9a958a'), '9f978a', (('Concrete', '94805a'), .36, .9, 6))
    azul = (('Glass', '3a5f7d'), ('Glass', '2f4f6b'), ('Glass', '6a6253'), ('Glass', '44667f'))
    n = 8
    s = w/n
    filas = ((6, 8.3, 2), (9.3, 10.9, 3), (12.2, 13.8, 3))
    huecos = [(k*s+.3, (k+1)*s-.3, lo, hi, m) for k in range(n) for lo, hi, m in filas]
    piel(b, f, ladrillo, 0, w, 3.8, H, huecos, .28, vidrio=azul, marco=amarillo, barra=.07)
    for a, c, lo, hi, _ in huecos:
        f.box(amarillo, a, c, hi-.6, hi-.52, -.27, -.18, b.near)
    for k in range(n+1):
        u = min(w-.32, max(.02, k*s-.15))
        f.box(('Concrete', 'bdb8ab'), u, u+.3, 3.8, H-.02, 0, .3, b.mid)
        v = u+.3 if k < n else u-.08
        f.box(amarillo, v, v+.08, 3.8, 14, 0, .2, b.near)
    # Woven brick relief between the window rows.
    for lo, hi in ((8.4, 9.2), (11, 12.1), (13.9, 15.1)):
        for k in range(n):
            for j in range(int((hi-lo)/.28)):
                f.quad(('Concrete', 'dccaa6' if (j+k) % 2 else 'bda57f'), k*s+.4+(j % 2)*.25, (k+1)*s-.55+(j % 2)*.2, lo+.06+j*.28, lo+.16+j*.28, .016, b.near)
    f.box(crema, 0, w, 15.2, H, 0, .55, b.mid)
    letrero(b, f, ('Metal', '3b4ba0'), .3, 8.8, 3.85, 5.9, .1, .3)
    letrero(b, f, ('Concrete', 'a87f86'), 9.1, 16.4, 3.85, 5.8, .1, .24)
    letrero(b, f, ('Concrete', 'dcdcd6'), 16.7, 23.6, 3.9, 5.6, .1, .22)
    letrero(b, f, ('Concrete', 'ded9a8'), 3, 15.5, 13.9, 15.1, .31, .08)
    f.cooler(5, 9.4, .05)
    for i in (0, 1, 2):
        g = b.liso(i)
        manchas(b, g, 0, g.width, H, int(g.width/1.4), color='d1c5a4', largo=(.8, 5))
    b.resto(ventanas=4, manchado=.5)
    azotea(b, f, [('valla', 17, 4, 11, 1, 7.6, ('Metal', '3b4046')), ('caseta', 6, 12, 5, 5, 2.8), ('antena', 2.4, 3), ('tanque', 12, 14), ('tanque', 14.4, 14), ('unidad', 9, 9), ('unidad', 20, 20), ('unidad', 5, 28)], .8)


def locales_bajos(ref='w387020788'):
    """Two low storeys of phone shops behind a row of blank sign panels."""
    b = Casa(ref, 'Locales bajos', [3.6, 3], ('Concrete', 'aaa698'), 5, roof=('Metal', '8e8a80'))
    H = b.height
    f = b.edges[5]
    w = f.width
    bajos(b, b.linea(5), 3.6, 1.1, 2.6, ('Concrete', '9f6a5c'),
          [serie(w, [('abierto', 1.2), ('puerta', 1, ('Metal', '2f5f9a')), ('vitrina', 1.3), ('abierto', .8), ('cuadro', .5, ('Concrete', 'b296b0'))], 2.9, .3, .25)], ('Concrete', 'b9b5aa'), '9d958a')
    piel(b, f, ('Concrete', 'c6c5bd'), 0, w, 3.6, H, [(w-3.6, w-.5, 5, 6.1, 5)], .25, marco=('Metal', '77706a'))
    letrero(b, f, ('Metal', 'dcb638'), .1, 6.3, 3.45, 6.1, 0, .4)
    f.quad(('Concrete', 'ebe7ee'), .4, 6, 4, 5.1, .426, b.mid)
    letrero(b, f, ('Metal', 'eceeed'), 6.5, 9.9, 3.5, 6, 0, .34)
    f.quad(('Concrete', 'b9423b'), 7.9, 8.5, 4.6, 5.6, .37, b.near)
    f.box(('Concrete', '8f8b80'), 0, w, 6.3, 6.5, 0, .5, b.mid)
    manchas(b, f, 9.9, w, 6.3, 6, color='8f8b80')
    b.resto(manchado=.5)
    azotea(b, f, [('unidad', 4, 4), ('unidad', 9, 5), ('antena', 11, 3), ('caseta', 8, 12, 4, 5, 2.2), ('tanque', 4, 14)], .35)


def paneles_inclinados(ref='w387020787'):
    """Three leaning red and grey panels between black posts, a grey ribbed flank and a deep red side wall."""
    rojo, gris, negro = ('Metal', 'a53a36'), ('Metal', 'bcbfbb'), ('Metal', '2b2c2e')
    muro = ('Concrete', 'a93832')
    b = Casa(ref, 'Paneles inclinados', [3.6, 3.7, 3.7, 3.6], muro, 3, roof=('Concrete', '837a74'))
    H = b.height
    f = b.edges[3]
    w = f.width
    m = 12
    bajos(b, b.linea(3), 3.6, 1.9, 2.8, ('Concrete', '6d665e'),
          [serie(w, [('abierto', 1.5), ('abierto', 1.5), ('abierto', 1.2), ('cortina', 1), ('cortina', 1), ('abierto', .9)], 3, .3, .35)],
          ('Concrete', '7d3a34'), 'a39b8f', (('Concrete', '8d867a'), .36, 1.1, 6.8))
    f.quad(oscura(rojo, .8), 0, w, 3.6, H, 0, b.core)
    for y0, y1, d0, d1 in ((3.5, 7.4, .2, 1.75), (7.4, 11, .1, 1.5), (11, H+.5, -.05, 1.15)):
        def en(u, t, o=0):
            return f.at(u, y0+(y1-y0)*t, d0+(d1-d0)*t+o)
        zonas = ((0, .22, gris), (.22, .76, rojo), (.76, 1, gris))
        for t0, t1, color in zonas:
            b.core.face(color, en(m, t0), en(.3, t0), en(.3, t1), en(m, t1))
            k = max(1, round((t1-t0)*(y1-y0)/.26))
            for j in range(k):
                p, q = t0+(t1-t0)*j/k, t0+(t1-t0)*(j+1)/k
                b.near.face(oscura(color, .96), en(m, p, .012), en(.3, p, .012), en(.3, q, .07), en(m, q, .07))
        b.core.face(negro, *[f.at(u, y1, d) for u, d in ((.3, 0), (m, 0), (m, d1), (.3, d1))])
        b.core.face(oscura(negro, 1.3), *[f.at(u, y0, d) for u, d in ((.3, d0), (m, d0), (m, 0), (.3, 0))])
        for u in (0, m):
            lo = [f.at(u, y0-.1, d0-.35), f.at(u+.34, y0-.1, d0-.35), f.at(u+.34, y0-.1, d0+.22), f.at(u, y0-.1, d0+.22)]
            hi = [f.at(u, y1+.05, d1-.5), f.at(u+.34, y1+.05, d1-.5), f.at(u+.34, y1+.05, d1+.2), f.at(u, y1+.05, d1+.2)]
            b.mid.solid(negro, lo, hi)
            b.mid.face(oscura(rojo, .6), *([f.at(u+.1, y0, 0), f.at(u+.1, y0, d0), f.at(u+.1, y1, d1), f.at(u+.1, y1, 0)] if u else
                                          [f.at(u+.1, y0, d0), f.at(u+.1, y0, 0), f.at(u+.1, y1, 0), f.at(u+.1, y1, d1)]))
    # Blank fields that lean with the panels: grey sign, and a yellow banner over the middle one.
    for color, a, c, lo, hi, dlo, dhi in ((('Metal', '8d8c86'), 2.2, 8.2, 5, 6.3, 1, 1.5), (('Metal', 'e6d233'), 1.2, 17, 8.7, 10.9, 1.55, 1.68)):
        p = [f.at(c, lo, dlo), f.at(a, lo, dlo), f.at(a, hi, dhi), f.at(c, hi, dhi)]
        b.mid.face(color, *p)
        b.mid.face(oscura(color, .7), *[(x, z, h) for x, z, h in [f.at(a, lo, dlo-.03), f.at(c, lo, dlo-.03), f.at(c, hi, dhi-.03), f.at(a, hi, dhi-.03)]])
    banda(b.core, f, gris, m+.34, w, 3.6, 8.2, 0, .5)
    lamina(b, f, gris, m+.34, w, 3.6, 8.2, .515, .26, .04, False)
    lamina(b, f, gris, m+.34, w, 8.2, H+.2, .06, .26, .04, False, lejos=True)
    letrero(b, f, ('Concrete', 'd5e2e4'), w-3.2, w-.1, 3.7, 6.7, .57, .1)
    f.quad(('Concrete', '3d8fb5'), w-3.1, w-.4, 5.1, 6.1, .7, b.near)
    f.box(('Concrete', '7d3a34'), 0, w, 3.3, 3.6, -.3, .1, b.mid)
    g = b.front(2)
    lamina(b, g, rojo, 0, g.width, b.base, H, 0, .42, .04, False, lejos=True)
    # Tall blank sign fin at the north corner.
    f.box(('Metal', '6b2b29'), w+.02, w+.2, 6.6, H+1.8, .1, 1.5, b.mid, True)
    for s in (.006, .214):
        for y in range(7):
            canto(b.near, f, ('Metal', 'c9c9c2'), w+s, 7.1+y*1.2, 7.95+y*1.2, .4, 1.2, s > .1)
    b.resto()
    azotea(b, f, [('valla', 12, 2.6, 15, .6, 3.2, None), ('valla', 12, 6.4, 15, .6, 3.2, None), ('unidad', 5, 12), ('caseta', 6, 18, 4, 3, 2.3)], .5)


def paneles_aluminio(ref='w366670411'):
    """Blank aluminium grid over a white canopy and a long red shutter wall."""
    plata = ('Metal', 'c3c7c8')
    b = Casa(ref, 'Rejilla de aluminio', [3.4, 4, 3.8], ('Concrete', 'bfbab0'), 4, roof=('Metal', '9a9d9b'))
    H = b.height
    f = b.edges[4]
    w = f.width
    rojo = ('Concrete', 'a8332b')
    bajos(b, b.linea(4), 3.4, 2, 1.2, rojo, [[(1, 6.2, 'cuadro', 2.8, ('Concrete', 'b33c32')), (7, 8.2, 'puerta', 2.5, ('Metal', '8d2c26')), (9, 17.6, 'cortina', 2.9, ('Metal', 'a8332b')), (18.2, 19.7, 'puerta', 2.6)]],
          ('Concrete', '8d8a82'), 'a39b8f')
    f.quad(('Concrete', '4b4a47'), 0, w, 3.4, H, 0, b.core)
    cols, rows = 13, 5
    for i in range(cols):
        for j in range(rows):
            a, c = w*i/cols, w*(i+1)/cols
            lo, hi = 5.1+(H+.1-5.1)*j/rows, 5.1+(H+.1-5.1)*(j+1)/rows
            tono = shade('c6cacb', azar.uniform(.93, 1.05))
            # Slightly pillowed sheets catch the light differently.
            k = azar.uniform(.04, .09)
            b.near.solid(('Metal', tono), [f.at(u, y, .36) for u, y in ((c-.03, lo+.03), (a+.03, lo+.03), (a+.03, hi-.03), (c-.03, hi-.03))],
                         [f.at(u, y, .36+k) for u, y in ((c-.1, lo+.1), (a+.1, lo+.1), (a+.1, hi-.1), (c-.1, hi-.1))], False)
    banda(b.core, f, oscura(plata, .75), 0, w, 5.1, H+.1, 0, .35)
    banda(b.core, f, ('Concrete', 'efeee9'), 0, w, 3.4, 4.7, 0, 1.5)
    f.quad(('Concrete', '4b4a47'), 6.1, 7.6, 3.75, 4.6, 1.515, b.near)
    for u in (3, 10.4, 12.9, 16.5):
        tirante(b.near, f, NEGRO, (u, 4.7, 1.4), (u, 5.1, 2.1), .025)
        f.box(('Metal', '5a5f62'), u-.12, u+.12, 5, 5.18, 2.05, 2.25, b.near, True)
    for u in range(8):
        f.box(('Metal', '6b6d6b'), .6+u*2.6, .7+u*2.6, 4.7, 5.1, .05, .2, b.near)
    manchas(b, f, 0, w, 4.68, 14, 1.5, 'c9c6ba', (.2, .7))
    b.resto(manchado=.4)
    azotea(b, f, [('caseta', 5, 13, 4, 5, 2.4), ('unidad', 10, 9), ('unidad', 12, 9), ('unidad', 14, 9), ('tanque', 16, 16), ('unidad', 9, 24)], .5)


def celosias_doradas(ref='w1591748983'):
    """White and purple sign front below golden block screens, rounded balconies and a zig-zag edge."""
    crema, oro, morado = ('Concrete', 'e4ddc8'), ('Concrete', 'dcb24a'), ('Metal', '8c3f78')
    b = Casa(ref, 'Celosías doradas', [3.2, 3, 2.6, 3.4, 3.4], ('Concrete', 'd5c19a'), 1)
    H = b.height
    f = b.edges[1]
    w = f.width
    negro = ('Concrete', '47423d')
    bajos(b, b.linea(1), 3.2, 1.8, 2.6, negro, [serie(w, [('puerta', .5, NEGRO), ('abierto', 1.3), ('vitrina', .9), ('vitrina', .9), ('puerta', .6, NEGRO), ('vitrina', 1)], 2.7, .3, .4)], ('Concrete', 'e2dfd5'), '989286')
    f.quad(oscura(crema, .7), 0, w, 3.2, H, -1.5, b.core)
    n, s = 3, w/3
    pisos = b.floors()[3:]
    piel(b, f, crema, 0, w, 3.2, H, [(k*s+2.5, (k+1)*s-.12, y+.02, z-.05, 0) for k in range(n) for y, z in pisos], .2, lejos=False)
    for k in range(n):
        a = k*s
        for y, z in pisos:
            # Golden ornamental blocks: chains of lozenges on a dark ground.
            f.quad(('Concrete', '94722f'), a+.2, a+2.4, y+.12, z-.12, .014, b.mid)
            for i in range(7):
                u = a+.2+i*2.14/6
                f.box(oro, u, u+.06, y+.12, z-.12, .014, .08, b.near)
            for i in range(6):
                for j in range(6):
                    u, v = a+.2+(i+.5)*2.2/6, y+.12+(j+.5)*(z-y-.24)/6
                    f.shape(oro, [(u, v-.2), (u-.13, v), (u, v+.2), (u+.13, v)], .05, b.near)
            f.box(crema, a+.1, a+2.5, y-.1, y+.12, 0, .12, b.near)
            # Balcony with a bulging solid parapet.
            galeria(b, f, ('Concrete', 'd9d2bd') if k < 2 else ('Concrete', 'b8505c'), a+2.5, a+s-.12, y+.02, z-.05, 1.4, VIDRIO, puertas=2)
            gris = ('Concrete', 'c4c4be')
            perfil = [(0, .1), (.35, .42), (.75, .5), (1.15, .42), (1.2, .3)]
            for (h0, d0), (h1, d1) in zip(perfil, perfil[1:]):
                b.mid.face(gris, f.at(a+s-.05, y+h0, d0), f.at(a+2.45, y+h0, d0), f.at(a+2.45, y+h1, d1), f.at(a+s-.05, y+h1, d1))
            b.near.face(oscura(gris, .85), f.at(a+2.45, y+.02, .08), f.at(a+s-.05, y+.02, .08), f.at(a+s-.05, y+1.2, .28), f.at(a+2.45, y+1.2, .28))
            for u, der in ((a+2.45, False), (a+s-.05, True)):
                ring = [f.at(u, y, 0)]+[f.at(u, y+h, d) for h, d in perfil]+[f.at(u, y+1.2, 0)]
                b.near.face(gris, *(ring if der else ring[::-1]))
    for u in (0, 2*s-.25):
        f.box(('Concrete', 'f0ede3'), u, u+.25, 9.5, H, 0, .3, b.mid)
    # Sign boxes that hide the two lower storeys.
    banda(b.core, f, ('Metal', 'e8e9e6'), .1, 7, 3.2, 9.2, 0, 1.1)
    banda(b.core, f, morado, 7, w-.1, 3.2, 9.5, 0, 1.3)
    f.quad(('Metal', 'f2f2ee'), 7.05, 7.2, 3.3, 9.4, 1.316, b.near)
    f.quad(('Metal', 'e2cb37'), 2.9, 6.8, 3.4, 5.5, 1.116, b.mid)
    f.quad(('Metal', '4d5a63'), 3.2, 6.5, 4.5, 5.2, 1.13, b.near)
    for y in (5.9, 7.1, 8.3):
        f.quad(('Metal', 'c9cac5'), .15, 6.95, y, y+.03, 1.116, b.near)
    for u in (9.4, 11.7, 14):
        f.quad(oscura(morado, .8), u, u+.03, 3.3, 9.4, 1.316, b.near)
    f.quad(('Metal', 'e9e7e4'), 9.3, 14.9, 5.6, 8.4, 1.33, b.mid)
    f.box(('Metal', '7a3357'), 7.2, 7.4, 7, 9.5, 1.35, 3, b.mid, True)
    tirante(b.near, f, NEGRO, (7.3, 10.5, .2), (7.3, 9.9, 2.8), .04)
    # Folded white edge over a maroon line.
    f.box(('Concrete', '6d3230'), -.05, w+.05, H-.08, H+.25, -.5, .7, b.mid, True)
    banda(b.core, f, ('Metal', 'e6e7e2'), 0, w, H+.25, H+1.5, -.3, .62)
    m = 24
    for i in range(m):
        u0, u1 = w*i/m, w*(i+1)/m
        c = (u0+u1)/2
        for p, q, e0, e1 in ((u0, c, .63, .8), (c, u1, .8, .63)):
            b.near.face(('Metal', 'eeefe9'), f.at(q, H+.25, e1), f.at(p, H+.25, e0), f.at(p, H+1.5+(.06 if e0 > .7 else 0), e0), f.at(q, H+1.5+(.06 if e1 > .7 else 0), e1))
    canela = ('Concrete', 'd9c295')
    g = b.liso(0, canela)
    g.quad(('Concrete', '9aa0a4'), 8, 20, 7, 12, .016, b.mid)
    tubo(b, g, g.width-3.4, 9, H, .1, ('Metal', 'e3e1d8'))
    manchas(b, g, 0, g.width, H, 22, color='b79c6b', largo=(.6, 4))
    b.resto(ventanas=4, manchado=.6)
    azotea(b, f, [('tanque', 6, 9), ('caseta', 11, 14, 4, 4, 2.4), ('unidad', 4, 18), ('tanque', 8, 24, '8f9a9c')], .5)


def balcones_crema(ref='w1591748982'):
    """Continuous ribbed fascia, then two cream storeys of deep balconies with worn slabs."""
    crema, losa_ = ('Concrete', 'dcc79c'), ('Concrete', 'a18d6b')
    b = Casa(ref, 'Balcones crema', [3.7, 3, 3, 3], crema, 5, roof=('Concrete', '948872'))
    H = b.height
    f = b.edges[5]
    w = f.width
    bajos(b, b.linea(5), 3.7, 2.4, 2.8, ('Concrete', '6d675f'), [serie(w, [('vitrina', 1), ('abierto', 1.5), ('abierto', 1.4), ('cortina', 1), ('abierto', 1.2)], 3, .4, .45)],
          ('Concrete', '9d988d'), '958e82', (('Concrete', '6f6a61'), .35, 1.5, 6.2))
    f.quad(oscura(crema, .62), 0, w, 3.7, H, -1.9, b.core)
    x0, x1, n = 2.6, w-1.6, 4
    s = (x1-x0)/n
    pisos = b.floors()[2:]
    piel(b, f, crema, 0, w, 3.7, H, [(x0+k*s+.1, x0+(k+1)*s-.1, y+.02, z-.1, 0) for k in range(n) for y, z in pisos]+[(.6, 1.9, y+.9, y+2, 3) for y, _ in pisos], .2, lejos=False)
    for y, z in pisos:
        for k in range(n):
            a, c = x0+k*s+.1, x0+(k+1)*s-.1
            galeria(b, f, ('Concrete', 'd2bf97') if k != 3 else ('Concrete', 'a79d92'), a, c, y+.02, z-.1, 1.8, ('Glass', '3a3833'), baranda=crema, alto=.95)
        f.box(losa_, x0-.2, x1+.3, z-.12, z+.1, -.2, .75, b.mid)
        for k in range(n+1):
            u = x0+k*s
            b.mid.face(crema, f.at(u-.08, y+.1, 0), f.at(u-.08, y+.1, .25), f.at(u-.08, z-.12, .7), f.at(u-.08, z-.12, 0))
            b.mid.face(crema, f.at(u+.08, y+.1, .25), f.at(u+.08, y+.1, 0), f.at(u+.08, z-.12, 0), f.at(u+.08, z-.12, .7))
            b.mid.face(crema, f.at(u+.08, y+.1, .25), f.at(u-.08, y+.1, .25), f.at(u-.08, z-.12, .7), f.at(u+.08, z-.12, .7))
        manchas(b, f, x0, x1, z-.12, 9, .76, '8b7753', (.05, .2))
    for p, q, tono in ((0, 5.4, 'dfe0db'), (5.4, 9.2, 'd3d6d2'), (9.2, 14, 'cfd3d1'), (14, w, 'e2e3de')):
        lamina(b, f, ('Metal', tono), p, q, 3.7, 6.7, .9, .34 if p != 5.4 else .5)
    banda(b.core, f, ('Metal', 'd6d8d3'), 0, w, 3.68, 6.72, 0, .88)
    letrero(b, f, ('Metal', '54405a'), 2.6, 8.4, 4, 5.8, .96, .1)
    f.quad(('Metal', 'd0407c'), 7.6, 8.2, 4.1, 5.7, 1.09, b.near)
    for k in range(9):
        f.quad(('Metal', 'b8423c' if k % 2 else '4f5f74'), 15.1+k*.38, 15.4+k*.38, 3.85, 4.6, .97, b.near)
    for u in (w-1.1,):
        tubo(b, f, u, 6.7, H-.1, .1, ('Metal', 'd9d6cb'))
    f.cooler(w-1.5, 9.2)
    manchas(b, f, 0, 2.5, H, 6, color='8f7c5a', largo=(.6, 2.6))
    b.resto(ventanas=4, manchado=.6)
    azotea(b, f, [('antena', 3.4, 2), ('antena', 5.6, 2.2), ('tanque', 10, 8), ('caseta', 13, 12, 4, 3.6, 2.3), ('unidad', 6, 14)], .25, losa_)


def torre_estrecha(ref='w387020786'):
    """Slim eight-storey slab: strip windows to the avenue, bare grey flank, framed grey sign front."""
    gris, claro = ('Concrete', 'a3a6a8'), ('Concrete', 'dfe1e0')
    b = Casa(ref, 'Torre estrecha', [3.5, 2.6, 2.6]+[2.95]*5, gris, 5, roof=('Concrete', '7b7d7f'))
    H = b.height
    f = b.edges[5]
    w = f.width
    bajos(b, b.linea(5), 3.5, 1.6, 3, ('Concrete', '4f4d4a'), [[(.4, w-.4, 'abierto', 3)]], ('Concrete', '5a5855'), '958e82')
    piel(b, f, claro, 0, w, 3.5, H, [(.15, w-.15, y+.95, z-.25, 5) for y, z in b.floors()[3:]], .22, vidrio=VIDRIOS+(('Glass', '7fa0a0'), ('Glass', '8d7f66')), marco=('Metal', 'c3c6c4'))
    for y, _ in b.floors()[4:]:
        f.box(claro, 0, w, y-.16, y+.14, 0, .14, b.near)
    f.cooler(4.3, 9.1, .05)
    negro = ('Metal', '36393c')
    banda(b.core, f, negro, -.02, w, 3.4, 9.1, 0, .6)
    f.quad(('Metal', 'b9bcbb'), .35, w-.3, 3.95, 8.7, .62, b.mid)
    for u in (1.9, 3.5):
        f.quad(('Metal', '9a9e9d'), u, u+.03, 3.95, 8.7, .634, b.near)
    f.quad(('Metal', 'b23f36'), .9, 5, 6.6, 7.2, .636, b.near)
    f.quad(('Metal', '77789a'), 1.1, 4.9, 5.7, 6.2, .636, b.near)
    for i in (1, 2, 3, 4, 0):
        g = b.liso(i)
        manchas(b, g, 0, g.width, H, int(g.width*1.1), color='87898a', largo=(1, 6))
    g = b.edges[3]
    for y, _ in b.floors()[4:]:
        plana(b, g, 3, 3.9, y+1, y+2)
    b.resto()
    acero = ('Metal', '3a3b3c')
    azotea(b, f, [('tanque', 2.8, 9), ('tanque', 2.8, 11.5)], .8)
    # Open steel roof over the terrace.
    ring = list(b.shape.exterior.coords)[:-1]
    for p in ring:
        q = b.shape.centroid.coords[0]
        p = shift(p, axis(p, q), .35)
        b.near.post(acero, p, p, b.floor+H, b.floor+H+2.5, .06, .06, 5)
    alto = list(orient(b.shape.buffer(.5, join_style='mitre'), 1).exterior.coords)[:-1]
    b.mid.solid(acero, [(*p, b.floor+H+2.5) for p in alto], [(*p, b.floor+H+2.64) for p in alto])


def caja_blanca(ref='w387020783'):
    """Blind white ribbed box with an orange line, cut at the corner by a billboard and a fast-food recess."""
    b = Casa(ref, 'Caja blanca', [3.5, 3.6, 3.6, 3.6], ('Concrete', 'd9d6cc'), 4, roof=('Metal', 'a5a8a5'))
    H = b.height
    f = b.edges[4]
    w = f.width
    rojo, blanca = ('Metal', 'c13a30'), ('Metal', 'dfe2df')
    m = 8.6
    bajos(b, b.linea(4), 3.5, 1.7, 2.6, ('Concrete', '857d6e'),
          [[(.9, 2.9, 'cortina', 2.7), (3.5, 7.9, 'cortina', 2.7), *[(a+m, c+m, k, h, *x) for a, c, k, h, *x in serie(w-m, [('abierto', 1.3), ('abierto', 1.3), ('abierto', 1.2)], 2.9, .4, .5)]]],
          ('Concrete', '8d8a82'), 'aba395', (('Concrete', '7a7469'), .35, 1, 8.3))
    e = tramos(b, desfase(b.linea(4), -1.7))[0]
    for a, c, lo, hi in ((.35, .85, 0, 3.4), (2.95, 3.35, 0, 3.4), (.35, 3.35, 2.75, 3.4)):
        e.box(rojo, a, c, lo, hi, .01, .2, b.mid)
    letrero(b, e, ('Concrete', '4a2f29'), 3.5, 7.9, 2.75, 3.45, .01, .12)
    # Blind sheet over the main part, recess with posters at the corner.
    f.quad(blanca, m, w, 3.5, H, 0, b.core)
    f.quad(blanca, 0, m, 9.9, H, 0, b.core)
    f.quad(('Concrete', '6a3a33'), 0, m, 3.5, 7.2, -1.9, b.core)
    plano(b.mid, f, ('Concrete', 'b9b4a8'), 0, m, -1.9, 0, 3.52)
    plano(b.mid, f, ('Concrete', 'eceae3'), 0, m, -1.9, 0, 7.2, False)
    canto(b.mid, f, blanca, m, 3.5, 7.2, -1.9, 0, False)
    lamina(b, f, blanca, m, w, 3.5, H, .02, .3)
    lamina(b, f, blanca, 0, m, 9.9, H, .02, .3)
    banda(b.core, f, ('Metal', 'd8dbd9'), 0, m, 7.2, 9.95, 0, .5)
    f.quad(('Metal', '2c3f74'), .1, m-.1, 7.25, 8.6, .52, b.mid)
    f.quad(('Metal', 'e7e9ea'), .1, m-.1, 8.6, 9.9, .52, b.mid)
    f.quad(('Metal', 'b7a354'), 4.2, m-.3, 8.75, 9.7, .535, b.near)
    g = Front(b.mid, b.near, f.at(m, 0, -1.9)[:2], f.at(0, 0, -1.9)[:2], b.floor)
    letrero(b, g, ('Concrete', '5a322a'), .2, m-.3, 4, 6.5, .01, .12)
    g.quad(('Concrete', 'c98a4a'), 4.2, 5.8, 4.5, 6, .16, b.near)
    g.quad(('Concrete', '4aa3c9'), .4, 3.4, 4.3, 4.9, .16, b.near)
    f.box(rojo, 0, m, 3.35, 3.5, -.3, .12, b.mid)
    f.box(('Metal', 'd9722d'), m, w, 3.35, 3.75, -.2, .1, b.mid)
    for u, y, v, z in ((12.5, 7.4, 16.8, 9.4), (13.4, 9.4, 15.6, 10.4), (17.2, 6.9, 19, 8.6)):
        f.quad(('Metal', 'c6c9c6'), u, v, y, z, .085, b.near)
    manchas(b, f, m, w, H, 16, .08, 'bfc2bd', (1, 5))
    for u in (10, 13.5, 17, 20.5, 23.5):
        f.box(blanca, u, u+.06, 3.75, H, .05, .1, b.near)
    g = b.front(0)
    piel(b, g, ('Concrete', 'd9d6cc'), 0, g.width, b.base, H, [(4+k*6, 6+k*6, y+1.2, y+2.3, 3) for k in range(4) for y, _ in b.floors()[1:]], .16)
    manchas(b, g, 0, g.width, H, 24, color='b5b1a2', largo=(.6, 4))
    b.resto(manchado=.5)
    azotea(b, f, [('unidad', 6, 6), ('unidad', 8, 6), ('unidad', 10, 6), ('caseta', 16, 12, 5, 4, 2.4), ('tanque', 20, 16)], .5, ('Metal', 'b9bcb9'))


def miradores_manchados(ref='w701347799'):
    """Stained white flats with boxed bay windows over a wide yellow sign."""
    hueso, mayor = ('Concrete', 'dcd8cb'), ('Metal', 'e6d52c')
    b = Casa(ref, 'Miradores manchados', [3.6, 3.1, 3.1, 3.1], hueso, 4, roof=('Concrete', 'a5a299'))
    H = b.height
    f = b.edges[4]
    w = f.width
    verde = ('Concrete', '3c6a5c')
    bajos(b, b.linea(4), 3.6, 1.8, 2.8, verde, [serie(w, [('cortina', .9), ('abierto', 1.6), ('abierto', 1.6)], 2.9, .6, .5)], ('Concrete', 'a9a598'), 'a39b8f')
    s = w/3
    piel(b, f, hueso, 0, w, 3.6, H, [(k*s+.35, k*s+1.15, y+1.5, y+2.3, 2) for k in range(3) for y, _ in b.floors()[1:]], .18, marco=('Metal', '8b8a84'), rows=3)
    for k in range(3):
        a = k*s+1.5
        for y, z in b.floors()[1:]:
            f.box(hueso, a, a+2.7, y+.2, z-.25, 0, .6, b.mid)
            f.box(('Concrete', 'b9b2a0'), a-.12, a+2.82, y+.06, y+.2, 0, .78, b.mid)
            f.box(('Concrete', 'b9b2a0'), a-.12, a+2.82, z-.25, z-.13, 0, .78, b.near)
            f.quad(azar.choice((VIDRIO, ('Glass', '5b4a41'))), a+.15, a+2.55, y+1, z-.4, .615, b.mid)
            f.quad(azar.choice((('Concrete', '9b5347'), ('Concrete', '8a8a84'), ('Concrete', '8d6a55'))), a+.95, a+1.75, y+1, z-.4, .632, b.near)
            for u in (a+.1, a+.9, a+1.72, a+2.52):
                f.box(('Metal', 'b9b6ac'), u, u+.06, y+.95, z-.35, .6, .68, b.near)
            f.box(('Metal', 'b9b6ac'), a+.1, a+2.58, y+.93, y+1, .6, .72, b.near)
            if azar.random() < .35:
                f.cooler(a+.9, y+.3, .6)
    manchas(b, f, 0, w, H-.2, 16, color='b59f80', largo=(.6, 3.5))
    lamina(b, f, LAMINA, 0, 1.5, 3.6, 6.1, .85, .3)
    banda(b.core, f, ('Metal', 'c9cbc6'), 0, w, 3.6, 6.1, 0, .83)
    letrero(b, f, mayor, 1.5, w-.05, 3.6, 6.1, .84, .12)
    f.quad(('Concrete', 'e9eee4'), 1.9, 3.6, 4, 5.7, .99, b.near)
    f.quad(('Concrete', '4a7d4a'), 2.2, 3.3, 4.4, 5.4, 1.005, b.near)
    f.quad(('Concrete', 'c9462f'), 7.2, 8.6, 4.2, 5, .99, b.near)
    f.box(hueso, 0, w, H-.05, H+.15, -.3, .9, b.mid)
    b.resto(ventanas=3.6, piso=3, manchado=.7)
    azotea(b, f, [('tanque', 4, 7), ('caseta', 8, 12, 4, 4, 2.3), ('antena', 2, 2), ('unidad', 6, 18), ('tanque', 5, 30)], .5)


def lamina_blanca(ref='w387017527'):
    """Tall blind ribbed wall lit by arm floodlights over a pink and white sign fascia."""
    blanca = ('Metal', 'e9ebe7')
    b = Casa(ref, 'Lámina blanca', [3.3, 3.2, 3.2, 3.2], ('Concrete', 'd8d3c4'), 5)
    H = b.height
    f = b.edges[5]
    w = f.width
    bajos(b, b.linea(5), 3.3, 2.6, 3, ('Concrete', '7d766a'), [serie(w, [('abierto', 1.6), ('abierto', 1.6), ('cuadro', .5, ('Concrete', 'd6b98c'))], 2.8, .4, .5)],
          ('Concrete', 'd8d6ce'), 'a39b8f', (('Concrete', '8a8478'), .32, 1.6, 7.2), 3)
    lamina(b, f, blanca, 0, w, 6.2, H, .02, .32, lejos=True)
    banda(b.core, f, ('Metal', 'dcdeda'), 0, w, 3.3, 6.3, 0, .8)
    lamina(b, f, blanca, 0, w, 3.3, 6.3, .815, .3, .06)
    letrero(b, f, ('Metal', 'd98aa0'), 1.2, 11.8, 3.75, 5, .88, .16)
    letrero(b, f, ('Metal', '3a3d42'), 4.3, 8.6, 5.25, 6, .88, .14)
    for u in (3.9, 7.4, 10.9):
        foco(b, f, u, 10.4, 1.3, .06, 1.9)
    f.quad(('Metal', 'bcbfba'), 0, w, 7.9, 7.94, .09, b.near)
    manchas(b, f, 0, w, H-.05, 12, .08, 'cfd1cb', (1, 4))
    f.box(('Metal', '9b9e9b'), 0, w, H, H+.14, -.3, .16, b.mid, True)
    b.resto(ventanas=4.5, manchado=.6)
    azotea(b, f, [('antena', 10, 2), ('unidad', 4, 6), ('unidad', 6, 6), ('tanque', 9, 12), ('caseta', 5, 16, 4, 4, 2.3)], .4)


def aletas_balcones(ref='w701347802'):
    """Five-storey flats: tall curved fins between balconies, wrapped corner slabs and a ribbed screen."""
    crema, tono = ('Concrete', 'e5dfc6'), ('Concrete', 'ebe7d6')
    b = Casa(ref, 'Aletas y balcones', [3.7]+[3.1]*4, crema, 3, roof=('Concrete', '9c9787'))
    H = b.height
    f, g = b.edges[3], b.edges[0]
    w, v = f.width, g.width
    bajos(b, b.linea(0, 3), 3.7, 2.4, 2.4, ('Concrete', '7b4a3e'),
          [serie(v, [('cortina', 1), ('puerta', .5), ('cortina', 1.1)], 2.8, .6, 1.2),
           serie(w, [('cuadro', .5, ('Concrete', '4a3a34')), ('cortina', 1.6, ('Metal', '5b5450')), ('abierto', 1.3), ('abierto', 1.3), ('cortina', 1)], 2.8, .5, .5)],
          ('Concrete', 'd5ccb0'), 'a3917f', (('Concrete', '8f6f5f'), .45, 1.5, 7.8))
    for e in (f, g):
        e.box(crema, 0, e.width, 3, 3.9, -.25, .05, b.mid)
    letrero(b, f, ('Concrete', '4f3229'), 2.6, 6.4, 3, 3.9, .06, .07)
    # Bays on the avenue: a corner gallery, then four bays between fins.
    f.quad(oscura(crema, .7), 0, w, 3.9, H, -1.7, b.core)
    aleta, c0 = 1.15, 3.1
    s = (w-c0)/4
    bahias = [(0, c0)]+[(c0+k*s+aleta, c0+(k+1)*s) for k in range(4)]
    pisos = b.floors()[1:]
    piel(b, f, crema, 0, w, 3.9, H, [(a+(.02 if a else 0), c-.02, max(3.92, y+.02), z-.02, 0) for a, c in bahias for y, z in pisos], .2, lejos=False)
    verde, hierro = ('Metal', '3f7d68'), ('Metal', '6d6f6c')
    for k, (a, c) in enumerate(bahias):
        for j, (y, z) in enumerate(pisos):
            lo = max(3.92, y+.02)
            galeria(b, f, crema, a+.02, c-.02, lo, z-.02, 1.6, azar.choice(VIDRIOS), puertas=2)
            f.box(('Concrete', 'd9d2b6'), a+.02 if a else -1, c-.02, lo-.16, lo+.06, 0, 1, b.mid)
            f.railing(verde if (j+k) % 3 == 0 else hierro, a+.05 if a else -.95, c-.05, lo+.06, .95, .9, .21)
            if azar.random() < .6:
                ropa(b, f, a+.1, c, lo+1, .93, 2)
            if azar.random() < .45:
                macetas(b, f, a+.3, c-.3, lo+.06, .7, 4)
    for k in range(4):
        u = c0+k*s
        # Fins swell outward and curl back under at the first floor.
        perfil = [(3.3, .05), (3.7, .55), (4.3, .95), (5.2, 1.15), (H+.5, 1.15)]
        for (y0, d0), (y1, d1) in zip(perfil, perfil[1:]):
            b.mid.face(tono, f.at(u+aleta, y0, d0), f.at(u, y0, d0), f.at(u, y1, d1), f.at(u+aleta, y1, d1))
        for x, der in ((u, False), (u+aleta, True)):
            ring = [f.at(x, 3.3, 0)]+[f.at(x, y, d) for y, d in perfil]+[f.at(x, H+.5, 0)]
            b.mid.face(oscura(tono, .93), *(ring if der else ring[::-1]))
        plano(b.mid, f, tono, u, u+aleta, 0, 1.15, H+.5)
        f.quad(tono, u, u+aleta, 3.9, H+.5, .3, b.core)
        manchas(b, f, u, u+aleta, H+.3, 5, 1.16, 'bdb391', (1, 5))
    # Ribbed grey screen over the first floor at the north end.
    banda(b.mid, f, ('Metal', '9fa5a5'), w-8.2, w, 3.5, 6.4, 1.25, 1.4)
    lamina(b, f, ('Metal', 'a9afaf'), w-8.2, w, 3.5, 6.4, 1.415, .32, .05, False)
    letrero(b, f, ('Metal', '2c4f8c'), w-4, w-.3, 3.3, 4.3, 1.47, .08)
    # Side street: strip windows, louvres and the slabs of the corner gallery.
    huecos = [(u, u+1.3, y+1, y+2.3, 2) for y, _ in pisos for u in (1.5, 4.1, 6.6, 9.2)]
    piel(b, g, crema, 0, v, 3.9, H, huecos+[(v-4.2, v-.05, max(3.92, y+.02), z-.02, 0) for y, z in pisos], .2, antepecho=('Concrete', 'd0c8ac'), lejos=False)
    g.quad(oscura(crema, .85), 0, v-4.2, 3.9, H, -.21, b.core)
    g.quad(oscura(crema, .7), v-4.2, v, 3.9, H, -1.7, b.core)
    for y, z in pisos:
        lo = max(3.92, y+.02)
        galeria(b, g, crema, v-4.2, v-1.7, lo, z-.02, 1.6, VIDRIO, puertas=1)
        g.box(('Concrete', 'd9d2b6'), v-4.3, v, lo-.16, lo+.06, 0, 1, b.mid)
        g.railing(hierro, v-4.25, v+.95, lo+.06, .95, .9, .21)
        g.box(('Concrete', 'd0c8ac'), 0, v-4.3, y-.1, y+.08, 0, .14, b.near)
    b.resto(ventanas=4, manchado=.6)
    f.box(crema, -1, w, H, H+.16, -.2, 1, b.mid, True)
    azotea(b, f, [('tanque', 6, 6), ('caseta', 12, 9, 5, 4, 2.5), ('tanque', 18, 7, '8f9a9c'), ('antena', 9, 3), ('antena', 15, 3)], .5)


def torre_celosia(ref='w387017524'):
    """Slender yellow block: block screen, ribbed red panel with tiny windows, stacked balconies."""
    amarillo, rojo = ('Concrete', 'dfb84c'), ('Concrete', 'a84a3c')
    b = Casa(ref, 'Torre de celosía', [3.6, 3.2]+[3.05]*4, amarillo, 3, roof=('Concrete', '8b8474'))
    H = b.height
    f = b.edges[3]
    w = f.width
    bajos(b, b.linea(3), 3.3, 1.9, 2.4, ('Concrete', 'b0583c'), [serie(w, [('abierto', 1), ('puerta', .8, ('Metal', '4f7f86')), ('abierto', .9)], 2.7, .3, .4)], amarillo, 'a39b8f',
          (('Concrete', 'bf5a3a'), .42, .1, 2.6))
    f.quad(oscura(amarillo, .7), 0, w, 3.3, H, -1.35, b.core)
    pisos = b.floors()[2:]
    f.quad(oscura(amarillo, .9), 0, 5, 3.3, H, -.22, b.core)
    piel(b, f, amarillo, 0, w, 3.3, H, [(1.1, 7, 4.7, 6.68, 6)]+[(4.9, w-.35, y+.02, z-.02, 0) for y, z in pisos[:-1]]+[(1.2, 3.6, pisos[-1][0]+1, pisos[-1][0]+2.3, 3), (4.9, 7, pisos[-1][0]+1, pisos[-1][0]+2.3, 3)], .2,
         lejos=False, marco=('Metal', 'c3c4be'), vidrio=('Glass', '3c4240'))
    for k in range(7):
        f.quad(('Metal', '6f7270'), 1.15, 6.95, 4.88+k*.16, 4.91+k*.16, -.17, b.near)
    f.box(('Concrete', '4a3c33'), 1.3, 5.2, 3.75, 4.15, 0, .1, b.mid)
    banda(b.mid, f, amarillo, 0, w, 3.2, 3.5, 0, .7)
    y0, y1 = pisos[0][0], pisos[-1][0]+.3
    celosia(b, f, ('Concrete', 'e3c25e'), .1, 1.2, y0+.1, H-.3, .03, .36, .3, ('Concrete', '5f4a22'))
    banda(b.mid, f, rojo, 1.25, 4.85, y0-.1, y1, 0, .35)
    for k in range(5):
        u = 1.25+k*.86
        f.box(oscura(rojo, .88), u, u+.14, y0-.1, y1, .35, .55, b.near)
    for y, _ in pisos[:-1]:
        for k in range(3):
            u = 1.55+k*.95
            f.quad(VIDRIO, u, u+.55, y+1.35, y+1.75, .366, b.mid)
            f.box(('Metal', '8b8a84'), u, u+.55, y+1.29, y+1.35, .35, .42, b.near)
    for k, (y, z) in enumerate(pisos[:-1]):
        galeria(b, f, ('Concrete', 'e0c463'), 4.9, w-.35, y+.02, z-.02, 1.2, ('Glass', '8d7a3c'), puertas=1)
        f.box(rojo, 4.85, w, y-.2, y+.06, 0, .6, b.mid)
        f.railing(('Metal', '4a4a46'), 4.9, w-.05, y+.06, 1, .5, .13)
    b.near.post(('Metal', 'c8cbca'), f.at(4.3, 0, .6)[:2], f.at(4.3, 0, .9)[:2], b.floor+11.2, b.floor+11.35, .1, .42, 8)
    manchas(b, f, 0, w, 4.6, 8, color='c09a38', largo=(.3, 1))
    b.resto(manchado=.5)
    corona(b, ('Concrete', 'd9b552'), H, H+.4, .3)
    azotea(b, f, [('tanque', 3.8, 5), ('caseta', 4, 10, 4, 3.4, 2.4), ('unidad', 3, 15)], 0)


for modelar in (gran_almacen, oficinas_reticula, torre_aletas, residencial_rojo, lamina_y_galerias, supermercado_gris, esquina_cerchas,
                esquina_pilastras, casa_ocre, relleno_lamina, almacen_marco, panel_punta, local_carbon, tienda_amarilla, marquesina_roja,
                paneles_azules, esquina_curva, reja_ladrillo, locales_bajos, paneles_inclinados, paneles_aluminio, celosias_doradas,
                balcones_crema, torre_estrecha, caja_blanca, miradores_manchados, lamina_blanca, aletas_balcones, torre_celosia):
    modelar()
scene.build('shop buildings along Avenida Central', limit=90000, far_limit=5800, distant=6)
