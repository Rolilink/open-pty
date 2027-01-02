# SPDX-License-Identifier: GPL-3.0-or-later
"""Calidonia · Más frentes de Avenida Central y Plaza 5 de Mayo.

Measured: the 17 building outlines and the storey tags come from OpenStreetMap.
Estimated: every bay, opening, recess, canopy, height and colour is read by eye
from open Mapillary captures. Walls that no capture shows are plain. Signs are
blank panels, murals are plain colour fields and posters are single colours.
Roofs are not visible in any capture, so their equipment is a guess.
"""
import json
from math import cos, pi, radians, sin, tau
from pathlib import Path
import sys

from shapely import LineString, Point, Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
import street_flora as flora  # noqa: E402
from street_kit import ROOT, Scene, axis, polygons, shift  # noqa: E402
from street_fronts import Building, Front, shade  # noqa: E402

scene = Scene(__file__, 1603)
azar = scene.rng
OSCURO, VIDRIO = ('Concrete', '35322f'), ('Glass', '33444a')
NEGRO, MARCO, ALUMINIO = ('Metal', '26282b'), ('Metal', 'd9dcda'), ('Metal', '8d9294')
BLANCO, LAMINA, GRIS = ('Concrete', 'ecebe6'), ('Metal', 'dfe1de'), ('Concrete', 'b4b2ab')
VIDRIOS = (VIDRIO, ('Glass', '2b393f'), ('Glass', '3c4f55'), ('Glass', '55656a'))
LATA = ('Metal', 'a3a7a8')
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

    def calle(self, linea):
        """Claim the edges that lie along a street line given left to right."""
        ring = list(self.shape.exterior.coords)
        for p, q in zip(linea, linea[1:]):
            self.done.add(min(range(len(self.edges)), key=lambda i: sum((a-b)**2 for a, b in zip((*ring[i+1], *ring[i]), (*p, *q)))))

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


def serie(w, kinds, h, m=.35, gap=.35, ini=0, fin=0):
    """Ground-floor openings side by side. kinds: (kind, share[, colour]).

    ini and fin keep the recesses of two fronts from meeting behind a corner.
    """
    total = sum(k[1] for k in kinds)
    size, u, out = w-ini-fin-2*m-gap*(len(kinds)-1), m+ini, []
    for kind, share, *color in kinds:
        long = size*share/total
        out.append((u, u+long, kind, h, *color))
        u += long+gap
    return out


def bajos(b, points, y1, fondo, prof, muro, locales, soffit=('Concrete', 'c9c5bb'), piso='9b958a', columnas=None, luces=0):
    """Ground floor set back under the building along a street line.

    locales has one list per segment: (u0, u1, kind, height[, colour]). Kinds are
    abierto, cortina, vitrina, puerta, hueco, mural (a plain field) and cuadro (a blank poster).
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
        piel(b, f, muro, 0, f.width, .02, y1, [(a, c, .02, h) for a, c, kind, h, *_ in lista if kind not in ('cuadro', 'mural')], 0, 0, None, None, lejos=False)
        for a, c, kind, h, *color in lista:
            color = color[0] if color else None
            if kind == 'abierto':
                interior(b, f, a, c, h, prof)
            elif kind == 'hueco':
                # Driveway or dark doorway without goods.
                f.recess(('Concrete', '3b3936'), a, c, .02, h, -prof+.03, 0, b.near)
            elif kind == 'mural':
                f.quad(color, a, c, .03, h, .016, b.mid)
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


def contorno(ref):
    return [tuple(p) for p in orient(Polygon(scene.data[ref]['points']), 1).exterior.coords[:-1]]


def cruce(a, b, c, d):
    """Meeting point of two wall lines."""
    (px, pz), (qx, qz) = axis(a, b), axis(c, d)
    t = ((c[0]-a[0])*qz-(c[1]-a[1])*qx)/(px*qz-pz*qx)
    return a[0]+px*t, a[1]+pz*t


def arco(p, v, q, r, n=5):
    """Rounded corner at v, on the way from p to q."""
    i, j = shift(v, axis(v, p), r), shift(v, axis(v, q), r)
    return [tuple(a*(1-t)**2+2*b*t*(1-t)+c*t*t for a, b, c in zip(i, v, j)) for t in (k/n for k in range(n+1))]


def extruir(part, color, lo, hi):
    """Closed prism between two matching rings, wound outward whatever their order."""
    way = [b-a for a, b in zip(lo[0], hi[0])]
    n = [0, 0, 0]
    for p, q in zip(hi, hi[1:]+hi[:1]):
        for k in range(3):
            i, j = (k+1) % 3, (k+2) % 3
            n[k] += (p[i]-q[i])*(p[j]+q[j])
    if sum(a*b for a, b in zip(n, way)) < 0:
        lo, hi = lo[::-1], hi[::-1]
    part.solid(color, lo, hi)


def bandera(part, f, color, u0, u1, perfil):
    """Board that stands out from the wall. perfil is a list of (y, depth)."""
    extruir(part, color, [f.at(u0, y, d) for y, d in perfil], [f.at(u1, y, d) for y, d in perfil])


def rejilla(b, f, color, u0, u1, y0, y1, d, paso=.3):
    """Security grille of flat bars."""
    for i in range(round((u1-u0)/paso)+1):
        u = min(u1-.04, u0+i*(u1-u0)/round((u1-u0)/paso))
        f.quad(color, u, u+.04, y0, y1, d, b.near)
    n = max(2, round((y1-y0)/paso))
    for j in range(n+1):
        y = min(y1-.04, y0+j*(y1-y0)/n)
        f.quad(color, u0, u1, y, y+.04, d+.013, b.near)


# Plaza 5 de Mayo -----------------------------------------------------------
def esquina_ribeteada(ref='w384042717'):
    """Rounded grey office corner: strip windows over a ribbed grey and red metal box."""
    gris, rojo, pardo = ('Concrete', 'b4b4af'), ('Metal', '9f3a34'), ('Metal', '5f4a42')
    ring = contorno(ref)
    curva = arco(ring[0], cruce(ring[7], ring[0], ring[3], ring[4]), ring[3], 6, 6)
    linea = [ring[0], *curva, ring[3]]
    b = Casa(ref, 'Esquina ribeteada', [4.6, 3.3, 3.2, 3.2, 3.2], gris, 3, points=[*ring[:4], *curva[::-1]], floor=12.05, roof=('Concrete', '86847f'))
    H = b.height
    b.calle(linea)
    frentes = tramos(b, linea)
    largo, corto = frentes[-1], frentes[0]
    w = largo.width
    # Solid bays are one dirty concrete between dark shutters. Murals are left as two muted patches.
    campos = ('88847b', '928d83', '847f76')
    locales = []
    u = .5
    for k in range(20):
        ancho = (2.7, 1.5, 2.9, 1.9)[k % 4]
        if u+ancho > w-.4:
            break
        tono = pardo if k % 4 == 1 else ('Metal', '5d5a55')
        locales.append((u, u+ancho, 'mural', 3.3, ('Concrete', campos[(k//2) % 3])) if k % 2 == 0 else (u, u+ancho, 'cortina', 3.45, tono))
        u += ancho+.3
    bajos(b, linea, 4, .3, 2.4, ('Concrete', '7d7a72'),
          [serie(corto.width, [('vitrina', 1.4), ('abierto', 1.2), ('cortina', 1, pardo), ('vitrina', 1.2)], 3, .5, .5, fin=2), *[[(.06, f.width-.06, 'vitrina', 3)] for f in frentes[1:-1]], locales],
          ('Concrete', '8d8b86'), '8f8a82')
    muro = tramos(b, desfase(linea, -.3))[-1]
    for k, (a, c, kind, h, *_) in enumerate(locales):
        if kind != 'mural':
            continue
        # Damp rises unevenly from the sidewalk and runs down from the lintel. No two bays repeat.
        pasos = 7
        alto = [azar.uniform(.12, .5) for _ in range(pasos+1)]
        for i in range(pasos):
            x0, x1 = a+(c-a)*i/pasos, a+(c-a)*(i+1)/pasos
            muro.shape(('Concrete', '716d65'), [(x0, .03), (x0, alto[i]), (x1, alto[i+1]), (x1, .03)], .05, b.near)
        for _ in range(2):
            x, y, r, t = azar.uniform(a+.3, c-.9), azar.uniform(.8, 2.4), azar.uniform(.3, .6), azar.uniform(.12, .5)
            muro.shape(('Concrete', azar.choice(('989389', '7b766d'))), [(x, y), (x+r*.2, y+t), (x+r*.9, y+t*.7), (x+r, y+t*.2), (x+r*.6, y-t*.3)], .05, b.near)
        manchas(b, muro, a, c, h, 4, .05, '6a665e', (.3, 1.3))
    for k, tono, u0, u1, base in ((0, '666b78', .1, .62, 2.5), (10, '93795a', .04, .97, 2)):
        a, c = locales[k][:2]
        a, c, pasos = a+(c-a)*u0, a+(c-a)*u1, 8
        alto = [base+azar.uniform(-.35, .3) for _ in range(pasos+1)]
        for i in range(pasos):
            x0, x1 = a+(c-a)*i/pasos, a+(c-a)*(i+1)/pasos
            muro.shape(('Concrete', tono), [(x0, .3), (x0, alto[i]), (x1, alto[i+1]), (x1, .3)], .034, b.mid)
    fin = 23.2
    for f in frentes:
        n = max(1, round(f.width/1.42))
        s = f.width/n
        filas = [(k, y) for y, _ in b.floors()[1:] for k in range(n) if y > 5 or (f is largo and k*s > fin+.3)]
        piel(b, f, gris, 0, f.width, 4, H, [(k*s+.2, (k+1)*s-.2, y+1.25, y+2.75, 1 if (k+int(y)) % 3 else 2) for k, y in filas], .24,
             marco=('Metal', '8a8e8c'), vidrio=VIDRIOS+(('Glass', '4f7f8c'), ('Glass', 'a39f92'), ('Glass', '1f2628')))
        for k, y in filas:
            # Spandrel panels weather one by one between dark joints.
            f.quad(('Concrete', azar.choice(('a6a7a2', 'bdbdb8', '9b9c97', 'b0b0ab'))), k*s+.03, (k+1)*s-.03, y+.06, y+1.08, .016, b.near)
            f.quad(('Concrete', '6d6c67'), k*s-.018, k*s+.018, y-.4, y+1.08, .03, b.near)
            f.quad(('Concrete', 'dbdad4'), k*s-.14, k*s+.14, y+1.25, y+2.75, .03, b.near)
            if azar.random() < .1 and f.width > 5:
                f.cooler(k*s+.3, y+1.3, .05)
        for y, _ in b.floors()[1:]:
            a = fin if y < 5 and f is largo else 0
            if y > 5 or f is largo:
                f.box(('Concrete', 'a3a29c'), a, f.width, y+1.1, y+1.22, 0, .14, b.near)
                f.box(('Concrete', 'a3a29c'), a, f.width, y+2.78, y+2.88, 0, .1, b.near)
        if f.width > 5:
            for y in (7.9, 11.1, 14.3):
                manchas(b, f, 0, f.width, y+1.05, int(f.width/1.5), .01, '77756f', (.3, .9))
            manchas(b, f, 0, f.width, H+.9, int(f.width/1.6), .17, '8f8d87', (.4, 1.1))
    # Ribbed box that follows the curve and stops halfway along Calle 22B.
    corta = [*linea[:-1], largo.at(fin, 0)[:2]]
    fuera = desfase(corta, 1)
    for i, f in enumerate(tramos(b, fuera)):
        for lo, hi, color in ((4, 5.3, LATA), (5.3, 7.3, rojo), (7.3, 8.8, LATA)):
            lamina(b, f, color, 0, f.width, lo, hi, 0, .2, .04, False, True)
        f.box(('Metal', '85898a'), 0, f.width, 3.94, 4.04, -.1, .07, b.mid)
        f.box(('Metal', '85898a'), 0, f.width, 8.78, 8.88, -.1, .07, b.mid)
    for p, q, r, s in zip(fuera, fuera[1:], corta[1:], corta):
        losa(b.core, (p, q, r, s), LATA, b.floor+8.8)
        losa(b.core, (p, q, r, s), ('Concrete', '6f6e6a'), b.floor+4, False)
    Front(b.core, b.near, fuera[0], corta[0], b.floor).quad(LATA, 0, 1, 4, 8.8)
    Front(b.core, b.near, corta[-1], fuera[-1], b.floor).quad(LATA, 0, 1, 4, 8.8)
    e, g = tramos(b, fuera)[-1], tramos(b, fuera)[0]
    claro, barra = ('Concrete', 'dddcd5'), ('Metal', '4a3f3b')
    letrero(b, e, claro, 1, 3.3, 5.35, 7.25, .06, .16)
    letrero(b, e, claro, 8.8, 16.8, 5.6, 6.9, .06, .16)
    letrero(b, g, claro, 4, 11.5, 5.6, 6.9, .06, .16)
    for a, c, q in ((3.9, 8.2, e), (17.4, 22.3, e), (12.2, 16.6, g)):
        for y in (6.05, 6.5):
            q.box(barra, a, c, y, y+.2, .06, .22, b.near)
    for a, c, lo, hi in ((17.2, 19.4, 6.8, 7.25), (19.8, 22.8, 5.4, 5.9), (20.4, 23, 6.75, 7.2), (18, 19.2, 5.35, 5.7)):
        e.quad(('Metal', 'b98c85'), a, c, lo, hi, .07, b.near)
    b.resto(ventanas=3.4, piso=5, manchado=.7)
    corona(b, gris, H-.25, H+1, .15)
    azotea(b, largo, [('valla', 7.5, 3.2, 14, 2, 6.6, ('Metal', '33383c')), ('tanque', 20, 8), ('tanque', 22.4, 8), ('caseta', 15, 9, 5, 4, 2.6), ('unidad', 27, 6), ('unidad', 12, 12), ('antena', 24, 5)], 0)


def casa_azul(ref='w385149611'):
    """Pale blue old house: arched windows over tall ones, dark shop band below."""
    azul, marco = ('Concrete', 'aebfcb'), ('Concrete', 'dfe6e8')
    b = Casa(ref, 'Casa azul de arcos', [3.8, 3.3, 3.5], azul, 7, roof=('Concrete', '8f8a84'))
    H = b.height
    linea = b.linea(7)
    f = b.edges[7]
    negro = ('Concrete', '45413d')
    bajos(b, linea, 3.5, 1.5, 2.4, negro, [serie(f.width, [('abierto', 1.3), ('cortina', 1), ('abierto', 1.3), ('cortina', .8)], 2.7, .5, .5)],
          ('Concrete', '77736d'), '8d877c', (('Concrete', '8996a0'), .35, .2, 4.4))
    f.box(negro, 0, f.width, 3, 3.75, 0, .5, b.mid)
    arcos = {7: (1.3, 4, 6.1, 8.2, 11.4), 0: [1.6+k*2.3 for k in range(12)], 5: [1.8+k*2.6 for k in range(9)], 8: (2.3,), 4: (3,)}
    bajas = {7: (1.3, 3.5, 5.4, 7.5, 9.6, 12), 0: [1.6+k*2.3 for k in range(12)], 5: [1.8+k*2.6 for k in range(9)], 8: (2.3,), 4: (3,)}
    for i, centros in arcos.items():
        g = b.front(i)
        y, z = b.floors()[2]
        pie = 3.5 if i == 7 else b.base
        huecos = [(u-.56, u+.56, y+.7, y+1.95, 2) for u in centros]+[(u-.56, u+.56, 4.5, 6.2, 2) for u in bajas[i]]
        if i != 7:
            huecos += [(u-.6, u+.6, .9, 2.4, 2) for u in bajas[i][1::3]]
        piel(b, g, azul, 0, g.width, pie, H, huecos, .18, marco=('Metal', 'e4e8e8'), rows=3, barra=.05, antepecho=marco)
        for u in centros:
            # Half-round head with a raised pale trim.
            t = [pi*k/6 for k in range(7)]
            g.shape(VIDRIO, [(u-.56*cos(a), y+1.95+.56*sin(a)) for a in t], .016, b.near)
            for a, c in zip(t, t[1:]):
                g.shape(marco, [(u-.56*cos(a), y+1.95+.56*sin(a)), (u-.7*cos(a), y+1.95+.7*sin(a)), (u-.7*cos(c), y+1.95+.7*sin(c)), (u-.56*cos(c), y+1.95+.56*sin(c))], .04, b.near)
            g.quad(marco, u-.02, u+.02, y+1.95, y+2.4, .03, b.near)
        manchas(b, g, 0, g.width, H-.1, int(g.width/1.4), color='93a3ae', largo=(.4, 1.6))
        g.box(marco, 0, g.width, y-.12, y+.02, 0, .1, b.near)
    # Boxed first-floor room at the west corner.
    g = b.edges[6]
    b.front(6)
    g.quad(azul, 0, g.width, b.base, H, 0, b.core)
    g.box(azul, .1, g.width-.1, 3.5, 7.2, 0, 1.5, b.mid)
    plana(b, g, 1.2, 2.5, 4.7, 6.2, 1.5)
    b.resto(manchado=.6)
    corona(b, ('Concrete', 'b8b5ab'), H-.05, H+.32, .45)
    azotea(b, f, [('tanque', 5, 8), ('caseta', 7, 18, 4, 5, 2.5), ('unidad', 9, 9), ('antena', 4, 5)], 0)


def quioscos():
    """Two market huts in one row: red and green boards under corrugated lean-to roofs."""
    rojo, verde, lata = ('Concrete', '8f3a34'), ('Concrete', '7f9a3e'), ('Metal', 'a9aba6')
    for ref, nombre, abre, tablas in (('w384071186', 'Quiosco rojo y verde', (5.3, 7.9, 1, 2.15), ((.2, 1.9, 0, 2.2), (2.9, 3.7, 0, 2.2), (3.8, 4.9, 0, .95))),
                                      ('w1383572857', 'Fonda de lámina', (1.2, 5.4, .95, 2.2), ())):
        b = Casa(ref, nombre, [2.7], rojo, 0, roof=lata)
        H = b.height
        f = b.front(b.cara(56))
        w = f.width
        huecos = [(*abre, 0)]+([(6.1, 6.95, .03, 2.05, 0)] if not tablas else [])
        f.quad(OSCURO, 0, w, b.base, H, -1.2, b.core)
        piel(b, f, rojo, 0, w, b.base, H, huecos, .1, lejos=False)
        for a, c, lo, hi, _ in huecos:
            f.recess(('Concrete', '4d3c38'), a, c, lo, hi, -1.17, 0, b.near)
            if lo > .5:
                f.box(('Concrete', '8a6a48'), a-.1, c+.1, lo-.08, lo, 0, .4, b.near, True)
                # Mesh in front of the counter and shelves behind it.
                rejilla(b, f, ('Metal', '5b5d5c'), a, (a+c)/2, lo, hi, -.03, .28)
                for k in range(3):
                    f.box(('Concrete', azar.choice(('7d6a4c', '8d3f38', '4f6a5c'))), a+.3+k*.8, a+.9+k*.8, lo, lo+.5+.2*(k % 2), -1.1, -.8, b.near)
        for a, c, lo, hi in tablas:
            f.quad(verde, a, c, lo, hi, .016, b.near)
            for k in range(1, int((c-a)/.3)):
                f.quad(oscura(verde, .8), a+k*.3, a+k*.3+.02, lo, hi, .03, b.near)
        if not tablas:
            lamina(b, f, ('Metal', '7d332f'), 0, 1.1, 0, H, .016, .2, .04, False)
        f.quad(oscura(rojo, .7), 0, w, b.base, 0, .016, b.near)
        f.wedge(lata, -.3, w+.3, H+.14, H-.4, .02, 1.5, .05, b.mid)
        for j in range(round(w/.45)):
            u = -.15+j*.45
            b.near.face(oscura(lata, .8 if (j//4) % 2 else .65), f.at(u+.1, H-.38, 1.5), f.at(u, H-.38, 1.5), f.at(u, H+.16, .02), f.at(u+.1, H+.16, .02))
        for u in (.1, w/2, w-.15):
            f.box(('Concrete', '6a5a4c'), u, u+.07, b.base, H-.42, 1.35, 1.42, b.near, True)
        b.resto()
        corona(b, lata, H, H+.14, .18)
        azotea(b, f, [], 0)


def aletas_ocres(ref='w384100582'):
    """Ochre block with brown brick fins over a red ribbed sign band that turns a round corner."""
    ocre, rojo, fleje = ('Concrete', 'd2ab45'), ('Metal', '8f3434'), ('Concrete', '8a6245')
    ring = contorno(ref)
    curva = arco(ring[5], cruce(ring[4], ring[5], ring[2], ring[3]), ring[2], 4, 8)
    linea = [ring[5], *curva, ring[2]]
    b = Casa(ref, 'Aletas ocres', [5.8, 3.1, 3.1], ocre, 2, points=[ring[0], ring[1], ring[2], *curva[::-1], ring[5]], roof=('Concrete', '8a8377'))
    H = b.height
    b.calle(linea)
    frentes = tramos(b, linea)
    largo = frentes[0]
    bajos(b, linea, 3.3, 1.5, 2.4, ('Concrete', '7c3a35'),
          [serie(largo.width, [('cortina', 1, ('Metal', '8c8d88')), ('abierto', 1.1), ('cortina', 1, ('Metal', '8c8d88')), ('vitrina', 1.1, ('Metal', '6f8f4a')), ('cortina', .9, ('Metal', '7a2f2e')), ('abierto', 1)], 2.6, .4, .4, fin=1.6),
           *[[(.05, f.width-.05, 'cortina', 2.6, ('Metal', '7a2f2e'))] for f in frentes[1:-1]], [(.5, 2.9, 'cortina', 2.6, ('Metal', '7a2f2e'))]], ('Concrete', '6d6862'), '8f887c')
    # The side wall leaves at an angle, so its inner face closes the end of the arcade.
    Front(b.mid, b.near, ring[2], shift(ring[2], axis(ring[2], ring[1]), 2.2), b.floor).quad(('Concrete', '7c3a35'), 0, 2.2, b.base, 3.3, .03)
    banda_roja = desfase(linea, .5)
    for f in tramos(b, banda_roja):
        lamina(b, f, rojo, 0, f.width, 3.3, 5.5, 0, .3, .05, lejos=True)
        f.box(('Concrete', '55504a'), 0, f.width, 3.2, 3.32, -.1, .08, b.mid)
    cornisa = desfase(linea, .8)
    for (p, q), (r, s), (u, v) in zip(zip(banda_roja, banda_roja[1:]), zip(linea, linea[1:]), zip(cornisa, cornisa[1:])):
        losa(b.mid, (p, q, s, r), oscura(rojo), b.floor+3.3, False)
        prisma(b.mid, ('Concrete', 'c3b893'), (u, v, s, r), b.floor+5.5, b.floor+5.84)
    e = tramos(b, banda_roja)[0]
    for a, c, tono in ((8.4, 12.2, 'c9c7c0'), (12.5, 15.7, 'a9a8a2'), (16, 19.8, 'e0d6c4'), (20.1, 24, 'c5d2d6')):
        letrero(b, e, ('Concrete', tono), a, c, 3.5, 5.3, .07, .08)
    # Painted lettering of the corner becomes one worn ochre field that follows the curve.
    for f in tramos(b, desfase(linea, .58))[1:-1]:
        f.quad(('Metal', 'a87f38'), 0, f.width, 3.7, 5.15, 0, b.mid)
    for f in frentes:
        n = max(1, round(f.width/1.25))
        s = f.width/n
        huecos = [(k*s+.24, (k+1)*s-.1, y+.9, y+2.35, 1) for y, _ in b.floors()[1:] for k in range(n) if (k+int(y)) % 3 == 1]
        piel(b, f, ocre, 0, f.width, 5.8, H, huecos, .2, marco=('Metal', '6f6a5c'))
        for k in range(n):
            # Each fin is a slender brick pier with pale joints.
            u = k*s
            f.box(fleje, u, u+.2, 5.84, H-.1, 0, .42, b.mid)
            for j in range(14):
                y = 6+j*.43
                f.quad(('Concrete', 'bd9d7c'), u+.02, u+.18, y, y+.16, .434, b.near)
        for y in (8.9,):
            f.box(('Concrete', 'b8943c'), 0, f.width, y-.12, y+.06, 0, .2, b.near)
    b.resto(ventanas=3.6, piso=5, manchado=.6)
    corona(b, ('Concrete', 'bfae7d'), H-.1, H+.35, .55)
    azotea(b, largo, [('tanque', 8, 8), ('caseta', 15, 9, 4, 4, 2.5), ('unidad', 20, 6), ('unidad', 5, 12)], 0)


def hotel_terraza(ref='w384100574'):
    """Long pink hotel: ochre roof terrace with planting, scattered small windows, stone base and a steel gate."""
    rosa, ocre, piedra, acero = ('Concrete', 'd9c2b6'), ('Concrete', 'd6b35a'), ('Concrete', 'e4d6b6'), ('Metal', 'aab0b3')
    b = Casa(ref, 'Hotel de la terraza', [4, 3.2, 3.3], rosa, 5, roof=('Concrete', 'a39a8c'))
    H = b.height
    orden = (8, 7, 6, 5, 4, 3, 2, 1, 0, 10, 9)
    linea = b.linea(*orden)
    locales = {5: [(6, 9, 'cortina', 2.7), (14, 17, 'cortina', 2.7), (23, 24.2, 'puerta', 2.3), (30, 33, 'cortina', 2.7),
                   (41.4, 47.4, 'hueco', 2.9), (49.2, 54, 'hueco', 2.6), (60.2, 61.2, 'puerta', 2.5, ('Metal', '9a9d98'))],
               1: [(4+k*8, 7+k*8, 'cortina', 2.7) for k in range(6)],
               9: serie(b.edges[9].width, [('abierto', 1), ('cortina', 1), ('vitrina', 1), ('cortina', 1), ('abierto', 1), ('cortina', 1), ('vitrina', 1), ('cortina', 1)], 2.8, 2, 2)}
    bajos(b, linea, 4, .6, 2.6, piedra, [locales.get(i, []) for i in orden], ('Concrete', '9c8f86'), 'd2c5a8')
    f = b.edges[5]
    chicas = [(u, 5.1) for u in (3, 11, 12.2, 19, 27, 28.1, 35, 52.6, 55, 56, 60, 64.4, 65.5)]+[(u, 7.6) for u in (7, 15, 16.1, 22, 31, 38.8, 40.2, 43, 45.8, 52, 57, 58.1, 59.2, 62.5, 64, 69)]
    grandes = [(u, 7.4) for u in (2, 10, 25, 35, 67)]
    piel(b, f, rosa, 0, f.width, 4, H, [(u, u+.62, y, y+.8, 2) for u, y in chicas]+[(u, u+1.3, y, y+1.05, 2) for u, y in grandes if not any(abs(u+.4-v) < 1.2 and z == 7.6 for v, z in chicas)],
         .16, marco=('Metal', '6b6f70'))
    for u in (7.5, 21, 33.5, 47.8, 62, 71):
        f.box(oscura(rosa, .95), u, u+.22, 4, H, 0, .05, b.near)
    f.box(('Concrete', '4a443f'), 0, f.width, 3.98, 4.12, .0, .06, b.near)
    f.cooler(54.6, 4.5, .02)
    f.cooler(56.4, 4.5, .02)
    manchas(b, f, 0, f.width, H, 26, color='baa79d', largo=(.5, 2.5))
    # Gate: hanging quilted steel panel between two flared piers.
    e = tramos(b, desfase(linea, -.6))[3]
    letrero(b, e, acero, 41.2, 47.6, 2.9, 4.9, .62, .16, NEGRO)
    for k in range(5):
        a = 41.35+k*1.24
        for p, q, lo, hi in ((a, a+.62, 3, 3.9), (a+.62, a+1.24, 3.9, 4.8), (a, a+.62, 3.9, 4.8), (a+.62, a+1.24, 3, 3.9)):
            m = [(p, lo), (p, hi), (q, hi)] if (p == a) == (lo == 3) else [(p, hi), (q, hi), (q, lo)]
            e.shape(oscura(acero, .84), m, .81, b.near)
        e.quad(NEGRO, a-.03, a+.03, 2.95, 4.85, .83, b.near)
    for u in (40.5, 48.2):
        perfil = [(b.base, 1.4), (.6, 1.25), (1.6, .95), (3, .8), (4.4, .95), (5.3, 1.3), (5.3, .6), (b.base, .6)]
        bandera(b.mid, e, acero, u-.28, u+.28, perfil)
    for u in (37.8, 59.4, 61.9, 69.4):
        p = e.at(u, 0, .35)[:2]
        b.mid.post(acero, p, p, b.floor+b.base, b.floor+4.6, .3, .36, 10)
    # Dark oval board held out from the wall.
    ovalo = [(7.1+1.15*sin(tau*k/12), 1.7+1.35*cos(tau*k/12)) for k in range(12)]
    bandera(b.mid, f, ('Metal', '2b2d30'), 50.2, 50.55, ovalo)
    bandera(b.near, f, ('Metal', '8b8f8c'), 50.17, 50.58, [(7.1+.72*sin(tau*k/12), 1.7+.9*cos(tau*k/12)) for k in range(12)])
    for y in (6.9, 7.4):
        tirante(b.near, f, NEGRO, (50.38, y, 0), (50.38, y, .5), .04)
    # Brick-filled portholes over a planted strip with a low fence.
    for u in (64.3, 67.9, 71.1):
        e.shape(('Concrete', '77746d'), [(u+.7*cos(-t*tau/16), 1.5+.7*sin(-t*tau/16)) for t in range(16)], .016, b.mid)
        for j in range(-2, 3):
            ancho = (.48-(j*.255)**2)**.5
            n = max(1, int(ancho*2/.4))
            for k in range(n):
                a = u-ancho+(k+.06+.1*(j % 2))*ancho*2/n
                e.quad(('Concrete', 'c9c6bd'), a, min(u+ancho, a+ancho*2/n*.8), 1.5+j*.255-.094, 1.5+j*.255+.094, .03, b.near)
    for y in (.7, 2.6):
        e.quad(oscura(piedra, .88), 62.2, e.width, y, y+.03, .018, b.near)
    e.railing(NEGRO, 62.4, e.width-.3, 0, .5, .5, .22)
    # Terrace slab, rail and hedge.
    corona(b, ocre, 10.45, 12, 1.7, .5)
    orilla = list(orient(b.shape.buffer(1.55, join_style='mitre'), 1).exterior.coords)
    for p, q in zip(orilla, orilla[1:]):
        g = Front(b.mid, b.near, p, q, b.floor)
        g.railing(('Metal', '6d7274'), 0, g.width, 12, 1, 0, 1.6)
    seto = scene.part('Edificios', f'Near Jardín de la azotea · {ref}')
    ring = contorno(ref)
    borde = [f.at(30, 0, 1.0)[:2], *[shift(p, axis(b.shape.centroid.coords[0], p), .9) for p in (ring[6], ring[7], ring[8], ring[9], ring[10], ring[0], ring[1])], b.edges[1].at(26, 0, 1.0)[:2]]
    flora.hedge(scene, seto, borde, lambda x, z: b.floor+11.95, .9, 1.1, True)
    flora.hedge(scene, seto, [f.at(36, 0, 1.0)[:2], f.at(44, 0, 1.0)[:2]], lambda x, z: b.floor+11.95, .8, .9, True)
    # Palms in red tubs by the door.
    for k, u in enumerate((36.3, 52, 54.6, 56.6, 58.4)):
        x, z = f.at(u, 0, .55)[:2]
        h = scene.walk_y(x, z)
        b.mid.post(('Concrete', '9a4f45'), (x, z), (x, z), h-.05, h+.75, .3, .42, 10)
        flora.palm(scene, scene.part('Edificios', f'Near Palma {k+1}'), scene.part('Edificios', f'Mid Tronco de palma {k+1}'), x, z, h+.7, height=azar.uniform(1.7, 2.3), fronds=9, reach=1.3)
    g = b.edges[9]
    ventanal = [(1.6+k*3.7, 4.2+k*3.7, 4.7, 9.6, 3) for k in range(8)]
    piel(b, g, ('Concrete', 'a88f86'), 0, g.width, 4, H, ventanal+[(u, u+.7, 7.6, 8.4, 2) for u in (34, 38, 42, 46, 50, 54)], .25, marco=NEGRO, rows=3)
    g = b.edges[1]
    piel(b, g, ('Concrete', 'b39d93'), 0, g.width, 4, H, [(1.5+k*2.9, 2.2+k*2.9, 7.7, 8.5, 1) for k in range(17)]+[(3+k*5.8, 3.7+k*5.8, 5.2, 6, 1) for k in range(8)], .15, marco=('Metal', '6b6f70'))
    manchas(b, g, 0, g.width, H, 18, color='97837a', largo=(.5, 2.5))
    for i in (0, 2, 3, 4, 6, 7, 8, 10):
        g = b.edges[i]
        piel(b, g, ('Concrete', 'a88f86') if i in (0, 10, 8) else rosa, 0, g.width, 4, H, [(.5, g.width-.5, 4.7, 9.6, 2)] if i == 10 else [], .2, rows=3, marco=NEGRO)
    azotea(b, f, [('caseta', 50, 9, 6, 5, 2.8), ('tanque', 56, 8), ('tanque', 22, 12), ('unidad', 40, 10), ('unidad', 30, 14), ('unidad', 18, 16), ('unidad', 42, 10), ('caseta', 14, 18, 7, 6, 2.8), ('unidad', 52, 20), ('unidad', 54, 20), ('tanque', 38, 20), ('tanque', 40.4, 20), ('unidad', 26, 9), ('antena', 51, 12)], 0)
    for k, (e, u) in enumerate(((0, .5), (9, 6), (9, 15), (9, 26))):
        x, z = b.edges[e].at(u, 0, -1.3)[:2]
        flora.palm(scene, scene.part('Edificios', f'Near Palma de azotea {k+1}'), scene.part('Edificios', f'Mid Tronco de azotea {k+1}'), x, z, b.floor+H, height=azar.uniform(2, 2.8), fronds=9, reach=1.4)


def mini_super(ref='w384100575'):
    """Low grey shop: two-tone sign box on two sides over dark shutters."""
    gris, humo = ('Concrete', 'a9acae'), ('Metal', '5a5e62')
    b = Casa(ref, 'Mini súper', [4.6], gris, 0, roof=('Metal', '989b9b'))
    H = b.height
    linea = b.linea(0, 3)
    f, g = b.edges[0], b.edges[3]
    b.done.update((0, 3))
    linea = b.linea(0, 3)
    bajos(b, linea, 3.2, .25, 2.2, ('Concrete', '6c6f72'),
          [serie(f.width, [('cortina', 1, humo), ('cortina', 1, humo), ('puerta', .35, humo)], 2.5, .3, .15),
           serie(g.width, [('abierto', .5), ('cortina', 1, humo), ('cortina', 1, humo), ('cortina', 1, humo)], 2.5, .4, .5)], ('Concrete', '8f9294'), '8f8b84')
    for e in (f, g):
        lamina(b, e, ('Metal', '7b7f82'), 0, e.width, 2.55, 3.2, -.2, .3, .05)
        e.quad(humo, 0, e.width, 3.2, H, 0, b.core)
    fuera = desfase(linea, 1.2)
    ef, eg = tramos(b, fuera)
    for e in (ef, eg):
        e.quad(humo, 0, e.width, 3.15, 4.75, 0, b.core)
        e.box(('Metal', 'cfd1d0'), 0, e.width, 4.7, 4.8, -.1, .05, b.near)
    for p, q, r, s in zip(fuera, fuera[1:], linea[1:], linea):
        losa(b.core, (p, q, r, s), humo, b.floor+4.75)
        losa(b.mid, (p, q, r, s), ('Concrete', '9a9d9e'), b.floor+3.15, False)
    for e in (Front(b.core, b.near, fuera[0], linea[0], b.floor), Front(b.core, b.near, linea[-1], fuera[-1], b.floor)):
        e.quad(humo, 0, e.width, 3.15, 4.75)
    m = ef.width
    ef.quad(('Concrete', 'd0685f'), .05, m*.38, 3.2, 4.68, .016, b.mid)
    ef.quad(('Concrete', '9c6f9c'), m*.38, m*.6, 3.2, 4.68, .016, b.mid)
    ef.quad(('Concrete', 'cbc8d2'), m*.6, m-.05, 3.2, 4.68, .016, b.mid)
    for k in range(3):
        u = 1+k*m/3
        ef.box(('Glass', 'f2f5f0'), u, u+1.5, 3.07, 3.14, -.3, -.2, b.near, True)
    b.resto(manchado=.8)
    azotea(b, f, [('unidad', 3, 4), ('unidad', 5, 4), ('tanque', 4, 12), ('antena', 7, 3)], .3)


def san_jose(ref='w384094537'):
    """Pale pink slab of flats: gridded window bays, terracotta stair bays and angular balconies."""
    rosa, teja, blanco = ('Concrete', 'e6d5c9'), ('Concrete', 'a9573f'), ('Concrete', 'eee6df')
    b = Casa(ref, 'Edificio San José', [3.5]+[2.9]*4, rosa, 7, roof=('Metal', '7f7168'))
    H = b.height
    f, e = b.front(7), b.front(6)
    w, v = f.width, e.width
    pisos = b.floors()[1:]
    f.quad(oscura(rosa, .7), 0, w, b.base, H, -1.5, b.core)
    e.quad(oscura(rosa, .7), 0, v, b.base, H, -1.5, b.core)
    # Bays from the east end: two window bays, a stair bay, then balconies and paired windows.
    tipos, u, trazo = (('v', 3.9), ('v', 3.7), ('t', 2), ('b', 3.1), ('p', 2.4), ('b', 3.1), ('p', 2.4)), w, []
    k = 0
    while u > 2:
        t, ancho = tipos[k % len(tipos)]
        a = max(0, u-ancho)
        trazo.append((t, a, u))
        u, k = a, k+1
    huecos = []
    for t, a, c in trazo:
        for j, (y, z) in enumerate(pisos):
            if t == 'v' and c-a > 2:
                huecos.append((a+.5, c-.5, y+.95, z-.4, 3) if j < 3 else (a+.9, c-1.1, y+1.1, z-.5, 2))
            elif t == 'p' and c-a > 2:
                huecos += [(a+.35, a+.95, y+1.1, z-.55, 1), (a+1.3, a+1.9, y+1.1, z-.55, 1)]
            elif t == 'b' and c-a > 2.4:
                huecos.append((a+.1, c-.1, y+.02, z-.1, 0))
    bajo = [(1.5+k*5.1, 4.6+k*5.1, 0, 2.6, 0) for k in range(12)]
    piel(b, f, rosa, 0, w, b.base, H, huecos+bajo, .2, lejos=False)
    for a, c, lo, hi, _ in bajo:
        f.recess(oscura(rosa, .7), a, c, .02, hi, -.16, 0, b.near)
        f.shutter(a, c, lo, hi, 0, .15, ('Metal', azar.choice(('9a9c98', '6f8d94', '8f8f8a'))))
    for a, c, tono in ((0, 24, '5fa6ad'), (24, 46, '9cc3c4'), (46, w, 'b9b6ae')):
        for (p, *_), (_, q, *_) in zip([(a,)]+[h for h in bajo if a < h[1] < c], [h for h in bajo if a < h[0] < c]+[(0, c)]):
            pass
        f.quad(('Concrete', tono), a, c, 2.65, 3.35, .016, b.mid)
    for a, c, *_ in bajo:
        f.quad(('Concrete', '7fb0b3' if a < 46 else 'b9b6ae'), c+.1, min(w, c+1.9), 0, 2.64, .016, b.near)
    for t, a, c in trazo:
        f.box(blanco, a-.1 if a else 0, a+.12, 3.5, H, 0, .2, b.mid)
        for j, (y, z) in enumerate(pisos):
            if t == 't':
                f.quad(teja, a+.14, c-.12, y+.1, z-.1, .03, b.mid)
                plana(b, f, a+.7, c-.8, y+1.1, z-.5, .03, VIDRIO, blanco)
            elif t == 'b' and c-a > 2.4:
                galeria(b, f, rosa, a+.1, c-.1, y+.02, z-.1, 1.45, azar.choice(VIDRIOS), puertas=2)
                # Parapet folds out to a point.
                m = (a+c)/2+.5
                for p, q, r, s in ((a+.12, .02, m, .85), (m, .85, c-.1, .02)):
                    b.mid.face(blanco, f.at(r, y-.1, s), f.at(p, y-.1, q), f.at(p, y+.95, q), f.at(r, y+.95, s))
                    b.near.face(oscura(blanco, .85), f.at(p, y+.02, q-.1), f.at(r, y+.02, s-.1), f.at(r, y+.95, s-.1), f.at(p, y+.95, q-.1))
                    b.near.face(blanco, f.at(r, y+.95, s), f.at(p, y+.95, q), f.at(p, y+.95, q-.1), f.at(r, y+.95, s-.1))
                b.mid.face(oscura(blanco, .8), f.at(a+.12, y-.1, .02), f.at(m, y-.1, .85), f.at(c-.1, y-.1, .02))
                b.near.face(oscura(blanco, .9), f.at(c-.1, y+.02, .02), f.at(m, y+.02, .8), f.at(a+.12, y+.02, .02))
                if azar.random() < .5:
                    ropa(b, f, a+.5, c-.3, y+1.9, -.2, 3)
            if t == 'v' and azar.random() < .35:
                f.cooler(c-1.5, y+.35, .02)
    for y, _ in pisos[1:]:
        f.box(blanco, 0, w, y-.08, y+.06, 0, .12, b.near)
    # East end: corner balcony, small paired windows and two stacks of balconies.
    huecos = [(.1, 2.3, y+.02, z-.1, 0) for y, z in pisos]+[(5.6, 7.8, y+.02, z-.1, 0) for y, z in pisos]+[(9.9, v-.15, y+.02, z-.1, 0) for y, z in pisos]
    huecos += [(u, u+.6, y+1.15, z-.6, 1) for y, z in pisos for u in (3, 3.85, 8.3, 9.05)]+[(4.9, 5.2, y+.8, z-.5, 1) for y, z in pisos]
    piel(b, e, rosa, 0, v, b.base, H, huecos+[(1, 4, 0, 2.6, 0), (5.5, 8.6, 0, 2.6, 0)], .2, lejos=False)
    interior(b, e, 1, 4, 2.6, 1.45)
    e.recess(oscura(rosa, .7), 5.5, 8.6, .02, 2.6, -.16, 0, b.near)
    e.shutter(5.5, 8.6, 0, 2.6, 0, .15)
    e.wedge(('Metal', '4f8a63'), 4.8, 9.6, 3.3, 2.8, .02, 1.4, .05, b.mid)
    letrero(b, e, ('Metal', '5f8f6c'), 5, 8.4, 3.35, 4.2, .02, .15)
    for y, z in pisos:
        for a, c in ((.1, 2.3), (5.6, 7.8), (9.9, v-.15)):
            galeria(b, e, rosa, a, c, y+.02, z-.1, 1.45, azar.choice(VIDRIOS), puertas=1)
            sale = 1 if a < 1 else .12
            e.box(blanco, a-.1, c+.1, y-.12, y+.06, -.1, sale, b.mid)
            e.box(blanco, a-.1, c+.1, y+.06, y+.95, sale-.1, sale, b.mid, True)
            if a < 1:
                for p, q in ((a-.1, a), (c, c+.1)):
                    e.box(blanco, p, q, y+.06, y+.95, 0, sale-.1, b.near, True)
            if azar.random() < .4:
                ropa(b, e, a+.2, c, y+1, sale, 2)
    b.resto(ventanas=3.2, manchado=.6)
    manchas(b, f, 0, w, H, 30, color='bfa99c', largo=(.4, 2))
    corona(b, ('Metal', '6a564c'), H, H+.16, .75)
    azotea(b, f, [('tanque', 52, 6), ('tanque', 30, 6), ('tanque', 12, 6), ('antena', 57, 5)], 0)


def dosel_rojo(ref='w701345641'):
    """Long stained block: concrete ledges with grille windows over a red canopy and a row of shop signs."""
    gris, losa_, rojo = ('Concrete', 'bcc0c8'), ('Concrete', 'a39b8c'), ('Concrete', '873833')
    b = Casa(ref, 'Dosel rojo', [3.6, 3.6]+[3.1]*4, gris, 0, roof=('Concrete', '7f7c76'))
    H = b.height
    f = b.edges[0]
    w = f.width
    bajos(b, b.linea(0), 3.4, 3, 3, ('Concrete', '66605a'),
          [serie(w, [('cortina', 1), ('abierto', 1.3), ('vitrina', 1), ('abierto', 1.4), ('vitrina', .9), ('abierto', 1.5), ('abierto', 1), ('cortina', 1)], 2.8, .6, .5)],
          ('Concrete', '85817a'), '8a847a', (('Concrete', '77706a'), .4, .25, 6.6), 6)
    piel(b, f, ('Concrete', '8f8e8a'), 0, w, 3.4, 7.3, [(1+k*4.8, 4.2+k*4.8, 6.55, 7.2, 3) for k in range(8)], .2)
    u = .2
    for ancho, tono, lat in ((5.6, 'a8aaaa', 1), (7.4, '7f3a35', 0), (.9, 'b7bab9', 1), (7.6, '2f3033', 0), (1.2, 'b7bab9', 1), (8.2, 'a63b35', 0), (2.8, '2b2a2b', 0), (5.1, 'b9bbba', 1)):
        if lat:
            f.quad(('Metal', tono), u, u+ancho, 3.35, 6.3, .2, b.mid)
            lamina(b, f, ('Metal', tono), u, u+ancho, 3.35, 6.3, .2, .3)
        else:
            letrero(b, f, ('Metal', tono), u, u+ancho, 3.35, 6.35, .02, .3, ('Metal', '77797a'))
        u += ancho+.03
    f.quad(('Concrete', 'ddd8d0'), 7.4, 11.4, 4, 5.2, .35, b.near)
    f.quad(('Concrete', 'd6d3ce'), 24.6, 27, 3.9, 5.9, .35, b.near)
    f.quad(('Concrete', 'c98a4f'), 27.6, 31, 3.7, 4.7, .35, b.near)
    f.box(('Metal', '6f7274'), 0, w, 6.35, 6.47, 0, .34, b.near)
    banda(b.core, f, rojo, .4, w-1.2, 7.3, 8.6, 0, 2.3, bajo=('Concrete', '7d7872'))
    for k in range(8):
        tirante(b.near, f, ('Metal', '5d5a57'), (2+k*4.9, 6.4, .3), (2+k*4.9, 7.3, 1.9), .03)
    manchas(b, f, .6, w-1.4, 8.55, 22, 2.31, '7a332f', (.2, .8))
    huecos = []
    for j, (y, z) in enumerate(b.floors()[2:]):
        huecos += [(u, u+1.2, max(y, 7.9)+.72, z-.42, 4) for u in [1.5+(j % 2)*2.3+k*4.75 for k in range(9)] if u+1.2 < w-.3]
    piel(b, f, gris, 0, w, 7.3, H, huecos, .18, marco=('Concrete', 'a6a29a'), rows=6, barra=.06, vidrio=(('Glass', '2b2f31'), VIDRIO))
    for k in range(1, 9):
        f.quad(('Concrete', '9ea2a9'), k*4.75-.85, k*4.75-.8, 8.7, H-.3, .016, b.near)
    for y in (10.3, 13.4, 16.5, H):
        f.box(losa_, 0, w, y-.34, y+.02, 0, .55, b.mid)
        f.quad(oscura(losa_, .8), 0, w, y-.34, y-.28, .564, b.near)
        manchas(b, f, 0, w, y-.02, 26, .55, '6f685c', (.08, .22))
        manchas(b, f, 0, w, y-.36, 16, .0, '8b8c90', (.3, 1.2))
    b.resto(ventanas=3.6, piso=3, manchado=.6)
    azotea(b, f, [('tanque', 8, 8), ('tanque', 10.5, 8), ('caseta', 20, 12, 6, 5, 2.7), ('antena', 33, 3), ('antena', 27, 4), ('unidad', 30, 9), ('tanque', 34, 13, '8f9a9c')], .6)


def esquina_balcones(ref='w701345640'):
    """Cream corner flats: open corner stacked with balconies, strip windows over grey panels."""
    crema, panel = ('Concrete', 'd9d0bf'), ('Concrete', 'a5a39e')
    ring = contorno(ref)
    o, n = Front(None, None, ring[0], ring[1], 0), Front(None, None, ring[1], ring[2], 0)
    hueco = Polygon([o.at(-2, 0, 2)[:2], o.at(2.6, 0, 2)[:2], o.at(2.6, 0, -4.4)[:2], o.at(-2, 0, -4.4)[:2]])
    todo = Polygon(ring)
    cuerpo = max(polygons(todo.difference(hueco)), key=lambda p: p.area).simplify(.02)
    b = Casa(ref, 'Esquina de balcones', [3.9]+[3.1]*4, crema, 0, points=list(cuerpo.exterior.coords)[:-1], floor=nivel(ref, 0), roof=('Concrete', '8f8b82'))
    H = b.height
    pisos = b.floors()[1:]
    i, j = b.cara(280), b.cara(10)
    b.done.add(j)
    f, g = b.edges[i], b.edges[j]
    w, v = f.width, g.width
    bajos(b, b.linea(i), 3.5, 2.2, 2.6, ('Concrete', '6c645b'), [serie(w, [('abierto', 1.3), ('cortina', .9, ('Metal', '3f7f92')), ('abierto', .8)], 2.7, .3, .3)],
          ('Concrete', '9a948a'), '8d877c', (crema, .35, .05, 5))
    f.box(crema, 0, w, 3.47, 4, -.2, .06, b.mid)
    huecos = [h for y, z in pisos for h in ((.35, 5.3, y+1, z-.3, 4), (6.1, 7.3, y+1.05, z-.45, 2))]
    piel(b, f, crema, 0, w, 3.5, H, huecos, .22, marco=('Metal', '8f9493'), vidrio=VIDRIOS+(('Glass', '5d4640'),))
    for k, (y, z) in enumerate(pisos):
        f.box(panel, .2, 5.45, y+.1, y+.94, 0, .07, b.near)
        f.box(crema, 0, w, y-.14, y+.06, 0, .12, b.near)
        f.cooler((.5, 6.2, 3, 6.3)[k], y+(.95 if k == 0 else .3), .08)
    for u in (0, 5.55, w-.22):
        f.box(crema, u, u+.22, 3.5, H, 0, .14, b.mid)
    letrero(b, f, ('Metal', 'b5463c'), 2.6, 5.9, 4, 4.85, .15, .14)
    bandera(b.mid, f, ('Metal', '8a3b38'), 6.6, 6.72, [(5, .3), (6.1, .3), (6.1, 3.2), (5, 3.2)])
    for u in (6.63, 6.69):
        tirante(b.near, f, NEGRO, (u, 6.9, .05), (u, 6.1, 2.6), .02)
    manchas(b, f, 0, w, H, 9, .02, 'b3a893', (.5, 2.5))
    # Calle side: paired windows between pale piers, shutters below.
    m = round(v/3.5)
    s = v/m
    huecos = [(k*s+.45, (k+1)*s-.6, y+1, z-.45, 3 if k % 3 else 2) for y, z in pisos for k in range(m)]
    bajo = [(k*s+.5, (k+1)*s-.5, 0, 2.7, 0) for k in range(m) if k % 4 != 3]
    piel(b, g, crema, 0, v, b.base, H, huecos+bajo, .2, marco=('Metal', '8f9493'))
    for a, c, lo, hi, _ in bajo:
        g.recess(oscura(crema, .7), a, c, .02, hi, -.16, 0, b.near)
        g.shutter(a, c, 0, hi, 0, .15, ('Metal', azar.choice(('9a9c98', '7f8a8c', 'a79d8b'))))
    g.box(crema, 0, v, 3.4, 3.7, 0, .9, b.mid)
    for y, _ in pisos:
        g.box(crema, 0, v, y-.12, y+.05, 0, .1, b.near)
        for k in range(m):
            if azar.random() < .25:
                g.cooler(k*s+.6, y+.3, .02)
    manchas(b, g, 0, v, H, 20, color='b3a893', largo=(.5, 3))
    # Rooms behind the open corner.
    for k, e in enumerate(b.edges):
        if k not in b.done and min(hueco.distance(Point(e.at(q, 0)[:2])) for q in (e.width/2,)) < .05:
            b.liso(k, oscura(crema, .93))
            for y, z in pisos:
                plana(b, e, e.width/2-.5, e.width/2+.5, y+.08, y+2.2)
            e.quad(('Concrete', '6c645b'), 0, e.width, b.base, 3.45, .016, b.mid)
            e.quad(OSCURO, .35, e.width-.35, .05, 2.7, .03, b.mid)
            e.box(('Concrete', '8d7350'), .5, e.width-.5, .05, 1, .03, .5, b.near)
            e.box(('Metal', '7f3a35'), .3, e.width-.3, 2.75, 3.35, .03, .12, b.near)
    hierro = ('Metal', '5d605e')
    esquina = max(polygons(todo.intersection(hueco)), key=lambda p: p.area)
    oo, nn = Front(b.mid, b.near, ring[0], ring[1], b.floor), Front(b.mid, b.near, ring[1], ring[2], b.floor)
    vuelo = Polygon([oo.at(.0, 0, .5)[:2], oo.at(2.6, 0, .5)[:2], oo.at(2.6, 0, 0)[:2], oo.at(0, 0, 0)[:2]])
    largo = nn.width
    vuelo = vuelo.union(Polygon([nn.at(largo-4.4, 0, 0)[:2], nn.at(largo+.5, 0, 0)[:2], nn.at(largo+.5, 0, .5)[:2], nn.at(largo-4.4, 0, .5)[:2]])).union(esquina).buffer(.01, join_style='mitre')
    placa = list(max(polygons(vuelo), key=lambda p: p.area).difference(cuerpo.buffer(.005)).simplify(.03).exterior.coords)[:-1]
    losa(b.mid, esquina.exterior.coords[:-1], ('Concrete', '8d877c'), b.floor)
    for e, a, c in ((oo, 0, 2.6), (nn, largo-4.4, largo)):
        e.quad(('Concrete', '77736d'), a, c, b.base, 0, 0, b.mid)
    for k, (y, z) in enumerate([*pisos, (H, H+1)]):
        prisma(b.core if k in (0, 4) else b.mid, crema, placa, b.floor+y-.18, b.floor+y+.02)
        if k < 4:
            oo.railing(hierro, -.45, 2.6, y+.02, 1, .42, .17)
            nn.railing(hierro, largo-4.4, largo+.45, y+.02, 1, .42, .17)
            if k % 2 == 0:
                ropa(b, nn, largo-4, largo, y+1.02, .46, 4)
            macetas(b, oo, .1, 2, y+.02, .1, 2)
    b.resto(ventanas=3.5, manchado=.6)
    azotea(b, f, [('tanque', 4, 12), ('tanque', 4, 14.5), ('caseta', 5, 20, 3.6, 4, 2.5), ('antena', 3, 5), ('unidad', 5, 28)], .45)


def balcones_celestes(ref='w609252616'):
    """Yellow flats with pale blue balcony bands over a deep ribbed mustard sign front."""
    amarillo, azul, blanco, mostaza = ('Concrete', 'dcc283'), ('Concrete', 'a9b9cc'), ('Concrete', 'dfdfdb'), ('Metal', 'b5a35a')
    b = Casa(ref, 'Balcones celestes', [3.8, 4]+[3]*3, amarillo, 2, roof=('Concrete', '7e7a72'))
    H = b.height
    f = b.edges[2]
    w = f.width
    negro = ('Concrete', '4f4a44')
    bajos(b, b.linea(2), 3.7, 2.2, 2.8, negro,
          [serie(w, [('abierto', 1.2), ('vitrina', 1), ('abierto', 1), ('vitrina', .8), ('abierto', 1.3), ('cortina', .8), ('abierto', 1)], 2.9, .4, .4)], ('Concrete', '7d7971'), '938d82', (('Concrete', '8a8478'), .35, .2, 5.9), 7)
    f.quad(oscura(amarillo, .7), 0, w, 3.7, H, -1.7, b.core)
    bahias = (('s', 0, 2.4), ('l', 2.4, 6.4), ('l', 6.4, 9.9), ('s', 9.9, 11.7), ('v', 11.7, 14.6), ('s', 14.6, 16.3), ('l', 16.3, 20.4), ('l', 20.4, w))
    pisos = b.floors()[2:]
    huecos = []
    for t, a, c in bahias:
        for y, z in pisos:
            if t == 's':
                huecos.append(((a+c)/2-.4, (a+c)/2+.4, y+1.35, y+2.15, 1))
            elif t == 'v':
                huecos.append((a+.25, c-.25, y+1, z-.3, 3))
            else:
                huecos.append((a+.06, c-.06, y+.02, z-.14, 0))
    piel(b, f, amarillo, 0, w, 3.7, H, huecos, .2, lejos=False)
    hongo = '6f6a5e'
    for j, (y, z) in enumerate(pisos):
        for k, (t, a, c) in enumerate(bahias):
            if t == 'l':
                galeria(b, f, amarillo if (j+k) % 3 else ('Concrete', 'c9cfd2'), a+.06, c-.06, y+.02, z-.14, 1.6, azar.choice(VIDRIOS+(('Glass', '3f6f80'),)), puertas=2)
                if (j, k) in ((0, 2), (0, 7), (2, 1)):
                    rejilla(b, f, ('Metal', 'd8cfc8'), a+.1, c-.1, y+.95, z-.16, .06, .3)
                elif azar.random() < .6:
                    ropa(b, f, a+.3, c-.2, y+1.02, .46, 4)
        for a, c, tono in ((0, 6.4, azul), (6.4, 9.9, blanco), (9.9, w, azul)):
            f.box(tono, a, c, y-.16, y+.95, .0, .45, b.mid)
        f.box(('Concrete', '8b867b'), 0, w, y-.24, y-.16, 0, .55, b.near)
        manchas(b, f, 0, w, y+.94, 22, .45, '8a93a0', (.15, .6))
        manchas(b, f, 0, w, y-.16, 14, .55, hongo, (.03, .05))
    banda(b.core, f, ('Concrete', '8f8a7e'), -.1, w+.1, H, H+.2, -.4, 1.05)
    manchas(b, f, 0, w, H+.19, 20, 1.05, hongo, (.06, .13))
    # Mustard box, coping, blank panels and a thin red lower trim.
    banda(b.core, f, mostaza, 0, w, 3.65, 7.9, 0, 1.6, bajo=('Concrete', '6d6a62'))
    lamina(b, f, mostaza, 0, w, 3.72, 7.9, 1.6, .24, .045)
    banda(b.mid, f, ('Concrete', '5f5a50'), -.1, w+.1, 7.9, 8.05, 0, 1.85)
    f.box(('Metal', '9a4a36'), 0, w, 3.56, 3.7, 1.5, 1.68, b.near, True)
    letrero(b, f, ('Concrete', 'd5d6d2'), 11, 20.2, 4.9, 6.9, 1.68, .3, ('Metal', '55585a'))
    letrero(b, f, ('Metal', '2f4f86'), 20.9, w-.1, 4.4, 6.2, 1.68, .1)
    letrero(b, f, ('Concrete', 'c9a29c'), 5.4, 7.5, 4.5, 5.5, 1.68, .04)
    f.quad(('Metal', 'a08f4e'), 2, 9.5, 5.6, 7.4, 1.67, b.near)
    manchas(b, f, 0, w, 7.85, 26, 1.68, '8d7f48', (.4, 2.2))
    b.near.solid(('Metal', 'b9bcba'), [f.at(17+.5*cos(t*tau/10), 8.5+.5*sin(t*tau/10), 1.2) for t in range(10)], [f.at(17+.5*cos(t*tau/10), 8.5+.5*sin(t*tau/10), 1.24) for t in range(10)])
    tirante(b.near, f, NEGRO, (17, 8.05, 1), (17, 8.5, 1.18), .03)
    # Side street.
    g = b.front(1)
    v = g.width
    n = round(v/3.3)
    s = v/n
    piel(b, g, ('Concrete', 'cdb984'), 0, v, b.base, H, [(k*s+.7, (k+1)*s-.7, y+1, y+2.3, 2) for y, _ in b.floors()[1:] for k in range(n)]+[(k*s+.5, (k+1)*s-.5, 0, 2.6, 0) for k in range(1, n, 2)], .2)
    for k in range(1, n, 2):
        g.recess(OSCURO, k*s+.5, (k+1)*s-.5, .02, 2.6, -.16, 0, b.near)
        g.shutter(k*s+.5, (k+1)*s-.5, 0, 2.6, 0, .15)
    for y, _ in pisos:
        g.box(azul, 0, v, y-.12, y+.12, 0, .1, b.near)
    manchas(b, g, 0, v, H, 22, color='a3946c', largo=(.5, 3))
    b.resto(ventanas=3.3, manchado=.6)
    azotea(b, f, [('tanque', 6, 7), ('tanque', 8.4, 7), ('caseta', 14, 12, 5, 4, 2.6), ('antena', 18, 3), ('unidad', 10, 16)], 0)


def barberia(ref='w384118429'):
    """One-storey shops: long pale ribbed fascia, two panels at the corner, white curved shopfront, roof terrace."""
    lata, blanco = ('Metal', 'bdbdb6'), ('Concrete', 'e7e4da')
    b = Casa(ref, 'Locales de la barbería', [5.2], ('Concrete', 'bab3a5'), 1, roof=('Metal', '94928c'))
    H = b.height
    linea = b.linea(2, 1)
    o, f = b.edges[2], b.edges[1]
    w = f.width
    bajos(b, linea, 3.2, 1.6, 2.6, ('Concrete', 'a9a49a'),
          [serie(o.width, [('cortina', 1), ('cuadro', .8, ('Concrete', '4d4a47')), ('abierto', 1)], 2.7, .4, .5, fin=3.4),
           [(.4, 3.4, 'abierto', 2.7), (4, 6.2, 'puerta', 2.6, ('Metal', '6b6257')), (6.6, 8.3, 'cuadro', 2.8, ('Concrete', 'b9a79a')), (8.8, 15.6, 'vitrina', 2.7, ('Metal', 'e6e4dc')), (17, 21.4, 'cortina', 2.7)]],
          ('Concrete', 'a8a399'), 'a8a196', (('Concrete', '9a958b'), .35, .1, 7.5), 4)
    # White frames that bow outward around the shop door.
    e = tramos(b, desfase(linea, -1.6))[1]
    for u in (8.7, 10.2, 11.5, 13.1, 14.3, 15.6):
        pts = [(u+.22*sin(pi*k/4)*(1 if u > 12 else -1), 2.7*k/4) for k in range(5)]
        for (p, y), (q, z) in zip(pts, pts[1:]):
            tirante(b.near, e, blanco, (p, y, .1), (q, z, .1), .07)
    letrero(b, e, ('Concrete', '3d3f3f'), 8.4, 16, 2.72, 3.18, .02, .12)
    fuera = desfase(linea, .25)
    for k, g in enumerate(tramos(b, fuera)):
        lamina(b, g, lata, 0, g.width, 3.2, 5.3, 0, .3, .05, lejos=True)
        g.box(oscura(lata, .85), 0, g.width, 3.12, 3.22, -.1, .08, b.mid)
        g.box(oscura(lata, .85), 0, g.width, 5.28, 5.36, -.1, .08, b.mid)
        manchas(b, g, 0, g.width, 5.25, int(g.width/1.2), .08, 'a09c90', (.3, 1.6))
    for p, q, r, s in zip(fuera, fuera[1:], linea[1:], linea):
        losa(b.core, (p, q, r, s), lata, b.floor+5.3)
        losa(b.core, (p, q, r, s), oscura(lata), b.floor+3.2, False)
    for e in (Front(b.core, b.near, fuera[0], linea[0], b.floor), Front(b.core, b.near, linea[-1], fuera[-1], b.floor)):
        e.quad(lata, 0, e.width, 3.2, 5.3)
    g = tramos(b, fuera)[1]
    letrero(b, g, ('Concrete', '9d9680'), .6, 5.2, 3.4, 5.15, .1, .12, NEGRO)
    letrero(b, g, ('Concrete', 'e3dedd'), 5.4, 9, 3.4, 5.15, .1, .1, ('Metal', 'a04440'))
    g.quad(('Concrete', 'a9484a'), 5.5, 7.6, 4.5, 5.05, .24, b.near)
    g.quad(('Concrete', '5a5556'), 7.9, 8.8, 3.5, 5, .24, b.near)
    b.resto(manchado=.8)
    azotea(b, f, [('unidad', 17, 4), ('unidad', 19, 4), ('tanque', 16, 9)], .3)
    # Roof room with a curved sheet canopy.
    h = b.floor+H
    cuarto = [f.at(u, 0, -d)[:2] for u, d in ((6, 1.6), (14.5, 1.6), (14.5, 8.5), (6, 8.5))]
    prisma(b.mid, ('Concrete', 'e9e6de'), cuarto, h, h+2.3)
    for (p, y), (q, z) in zip(CURVA, CURVA[1:]):
        ring = [(f.at(5.4+p*10, 0, -1)[:2], y), (f.at(5.4+q*10, 0, -1)[:2], z), (f.at(5.4+q*10, 0, -9)[:2], z), (f.at(5.4+p*10, 0, -9)[:2], y)]
        extruir(b.mid, ('Metal', '7f7f7b'), [(*c, h+k) for c, k in ring], [(*c, h+k+.07) for c, k in ring])
    for u in (6.2, 9, 12, 14.3):
        t = (u-5.4)/10
        y = max(lo+(hi-lo)*(t-p)/(q-p) for (p, lo), (q, hi) in zip(CURVA, CURVA[1:]) if p <= t <= q)
        for d in (1.75, 8.3):
            p = f.at(u, 0, -d)[:2]
            b.near.post(('Metal', '6b6d6c'), p, p, h+2.3, h+y+.02, .05, .05, 5)


CURVA = [(0, 2.5), (.2, 2.95), (.45, 3.3), (.7, 3.45), (1, 3.5)]


def pension_deco(ref='w1591717118'):
    """Tan three-storey front with paired pilasters, a stepped crest and a diamond."""
    tostado, claro = ('Concrete', 'd0bb94'), ('Concrete', 'dac8a4')
    b = Casa(ref, 'Frente del rombo', [4.5, 3.1, 3.1], tostado, 0, roof=('Concrete', '938c7e'))
    H = b.height
    f = b.edges[0]
    w = f.width
    rojo = ('Metal', 'a8392f')
    bajos(b, b.linea(0), 3.3, 1.2, 2.6, ('Concrete', 'b9ad8e'),
          [[(.3, 1.9, 'vitrina', 2.8, rojo), (2.2, 3.7, 'abierto', 2.8), (4, 5.4, 'vitrina', 2.8, rojo), (6, 9.2, 'vitrina', 2.8, ('Metal', 'c9ccca')), (10.6, 11.7, 'puerta', 2.3, NEGRO)]],
          claro, 'a68f83', (('Concrete', 'a8392f'), .25, .1, 6.8))
    huecos = []
    for y, _ in b.floors()[1:]:
        huecos += [(.6, 2.7, y+.8, y+2.5, 4), (4.9, 7.2, y+.8, y+2.5, 4), (9.9, 12.3, y+.8, y+2.5, 4), (3.38, 3.98, y+1.5, y+2.3, 1), (8.16, 8.78, y+1.5, y+2.3, 1)]
    piel(b, f, tostado, 0, w, 3.3, H, huecos, .24, marco=('Metal', '3f4244'), rows=3, vidrio=(VIDRIO, ('Glass', '4a4038'), VIDRIOS[1]))
    for a, c, lo, hi, n in huecos:
        if n == 4:
            # Condenser shelf: a small bowed box under each window.
            m = (a+c)/2
            extruir(b.near, tostado, [f.at(u, lo-.55, d) for u, d in ((m-.35, 0), (m+.35, 0), (m+.35, .35), (m-.35, .35))],
                    [f.at(u, lo-.08, d) for u, d in ((m-.55, 0), (m+.55, 0), (m+.55, .55), (m-.55, .55))])
            f.box(('Metal', '6f7472'), m-.4, m+.4, lo-.08, lo+.34, .05, .45, b.near, True)
            f.box(claro, a-.08, c+.08, hi, hi+.1, 0, .12, b.near)
    for u, top in ((3.02, 1.05), (4.1, 1.55), (7.78, 1.55), (8.9, 1.05)):
        f.box(claro, u, u+.24, 4.7, H+top+.2, 0, .24, b.mid, True)
    for u in (0, w-.22):
        f.box(claro, u, u+.22, 4.5, H+.6, 0, .1, b.mid)
    f.box(claro, 0, w, 7.3, 7.44, 0, .07, b.near)
    # Crest steps up to the centre and carries the diamond.
    for a, c, top in ((0, 3.1, .6), (3.1, 4.2, 1.05), (4.2, 7.9, 1.55), (7.9, 9, 1.05), (9, w, .6)):
        f.box(tostado, a, c, H, H+top, -.22, .012, b.core, True)
        f.box(claro, a, c, H+top, H+top+.09, -.26, .07, b.mid, True)
    rombo = [(6.05, H+2.15), (6.68, H+1.4), (6.05, H+.65), (5.42, H+1.4)]
    extruir(b.mid, ('Concrete', 'efe6cd'), [f.at(u, y, .02) for u, y in rombo], [f.at(u, y, .24) for u, y in rombo])
    letrero(b, f, ('Concrete', 'd9693c'), .2, 5.5, 3.25, 4.6, .03, .2)
    letrero(b, f, ('Concrete', 'dfe0da'), 5.8, 10.4, 3.3, 4.3, .03, .2)
    f.quad(('Concrete', 'bf4a3e'), 6.8, 8.6, 3.6, 4.05, .27, b.near)
    f.quad(('Concrete', '4f9a62'), 8.7, 10.1, 3.6, 4.05, .27, b.near)
    f.quad(('Concrete', 'e6dfd6'), 4, 5.2, 3.5, 4.3, .27, b.near)
    bandera(b.mid, f, ('Concrete', '9fb9c6'), 9.7, 9.85, [(4.9, .4), (8.4, .4), (8.4, 1.4), (4.9, 1.4)])
    for y in (5.3, 8):
        tirante(b.near, f, NEGRO, (9.78, y, .1), (9.78, y, .5), .03)
    manchas(b, f, 0, w, H, 12, color='ab9e7d', largo=(.4, 2))
    for i in (1, 2, 3, 4, 5):
        g = b.liso(i, ('Concrete', 'c9c6bd'))
        manchas(b, g, .1, g.width, H, int(g.width/1.3), color='a5a299', largo=(.6, 4)) if g.width > 2 else None
    azotea(b, f, [('tanque', 4, 7), ('caseta', 9, 8, 3.6, 3.6, 2.4), ('unidad', 6, 4), ('antena', 11, 3)], .4)


def esquina_teja(ref='w1591717119'):
    """Slim end block: terracotta bands around corner balconies, sheet-clad flank, glazed middle floor."""
    crema, teja, lata = ('Concrete', 'd9cfb2'), ('Concrete', 'a8674f'), ('Metal', 'b3c0bf')
    b = Casa(ref, 'Esquina de bandas teja', [3.4, 3, 3.1, 3.1], crema, 2, roof=('Concrete', '8c867b'))
    H = b.height
    f = b.edges[2]
    w = f.width
    oscuro = ('Concrete', '3f4a44')
    bajos(b, b.linea(2), 3.3, .8, 2.4, oscuro, [serie(w, [('vitrina', 1), ('abierto', 1), ('cortina', .9, ('Metal', '5f6a66'))], 2.6, .3, .3)], ('Concrete', '8a8780'), '8f897e')
    piel(b, f, crema, 0, w, 3.3, 6.4, [(.3+k*1.24, 1.44+k*1.24, 4.5, 6.2, 1) for k in range(6)], .12, marco=NEGRO, vidrio=(('Glass', '8b9492'), ('Glass', '9a9f99'), ('Glass', '7c8785')))
    letrero(b, f, ('Concrete', '35403a'), .1, w-.1, 3.2, 4.3, .02, .16, ('Metal', '6f9a3f'))
    f.quad(('Concrete', 'b9a58c'), .4, 2, 3.4, 4.1, .22, b.near)
    f.quad(oscura(crema, .7), 0, w, 6.4, H, -1.9, b.core)
    pisos = b.floors()[2:]
    piel(b, f, crema, 0, w, 6.4, H, [h for y, z in pisos for h in ((.02, 2.2, y+.02, z-.3, 0), (4.9, w-.1, y+.02, z-.3, 0))], .2, lejos=False)
    for y, z in pisos:
        for a, c in ((.02, 2.2), (4.9, w-.1)):
            galeria(b, f, crema, a, c, y+.02, z-.3, 1.8, azar.choice(VIDRIOS), puertas=1)
            f.railing(NEGRO, a, c, y+.5, .6, .1, .2)
            macetas(b, f, a+.2, c-.2, y+.5, .0, 3)
        for a, c in ((-.05, 2.3), (4.8, w+.05)):
            f.box(teja, a, c, y-.2, y+.5, -.05, .3, b.mid, True)
        f.box(teja, 2.3, 4.8, y-.2, y+.06, 0, .12, b.mid)
    f.box(teja, -.05, w+.05, H-.34, H+.45, -.3, .42, b.mid, True)
    ropa(b, f, 5.2, 7.4, 8, .32, 3)
    # North flank above the low neighbours: pale sheet with braces over plain block.
    g = b.front(1)
    v = g.width
    g.quad(crema, 0, v, b.base, H, 0, b.core)
    lamina(b, g, lata, .2, 14, 7.6, H+.3, .05, .6, .04)
    for p, q in (((.3, 7.7, .14), (6, H+.2, .14)), ((6, 7.7, .14), (6, H+.2, .14)), ((6, H+.2, .14), (13.8, 7.7, .14))):
        tirante(b.near, g, ('Metal', '6a706f'), p, q, .05)
    g.box(('Metal', '8a908f'), .15, 14.05, 7.5, 7.62, 0, .16, b.near)
    for k in range(10):
        plana(b, g, .4+k*1.35, 1.6+k*1.35, 4.55, 6.15, 0, ('Glass', ('8b9492', '9a9f99', '7c8785')[k % 3]), NEGRO)
    for k in range(5):
        plana(b, g, 16+k*2.8, 17.1+k*2.8, 7.4, 8.6)
        plana(b, g, 16+k*2.8, 17.1+k*2.8, 10.5, 11.7)
    for y in (4.6, 6):
        g.quad(oscura(crema, .88), 14.3, v, y, y+.03, .016, b.near)
    b.resto(ventanas=3.5, manchado=.6)
    azotea(b, f, [('tanque', 4, 7), ('unidad', 3, 12), ('caseta', 4, 22, 4, 5, 2.4), ('tanque', 4, 32), ('antena', 5, 4)], .4)


def caja_ocre(ref='w605386925'):
    """Corner shops in a dark glass box: ochre frame with a blank billboard, orange band and maroon awning."""
    gris, ocre, naranja = ('Concrete', 'b3aea4'), ('Metal', 'b08a4c'), ('Metal', 'b5583a')
    b = Casa(ref, 'Caja del marco ocre', [4.2, 3.4, 3.3], gris, 3, roof=('Concrete', '87837b'))
    H = b.height
    linea = b.linea(3, 2)
    f, g = b.edges[3], b.edges[2]
    w, v = f.width, g.width
    bajos(b, linea, 3.5, 1.4, 2.6, ('Concrete', '8c5a46'),
          [serie(w, [('abierto', 1.2), ('vitrina', 1), ('abierto', 1.2), ('vitrina', 1), ('abierto', 1)], 2.8, .4, .4, fin=1.2),
           serie(v, [('abierto', 1), ('cuadro', .8, ('Concrete', 'c9743c')), ('cortina', .9)], 2.8, .4, .4, ini=3)], ('Concrete', '9b968c'), '8f897e', (('Concrete', '7f6a5c'), .35, .1, 5.6))
    for e in (f, g):
        e.quad(('Metal', '55595b'), 0, e.width, 3.5, H, 0, b.core)
    fuera = desfase(linea, .5)
    ef, eg = tramos(b, fuera)
    for e in (ef, eg):
        e.quad(naranja, 0, e.width, 3.4, 4.7, 0, b.core)
        e.quad(NEGRO, 0, e.width, 4.7, H+.5, 0, b.core)
    for p, q, r, s in zip(fuera, fuera[1:], linea[1:], linea):
        losa(b.core, (p, q, r, s), NEGRO, b.floor+H+.5)
        losa(b.core, (p, q, r, s), ('Concrete', '77716a'), b.floor+3.4, False)
    for e in (Front(b.core, b.near, fuera[0], linea[0], b.floor), Front(b.core, b.near, linea[-1], fuera[-1], b.floor)):
        e.quad(NEGRO, 0, e.width, 3.4, H+.5)
    # Avenue side: tall blank glazed sheets in a thin steel frame.
    n, m = 6, ef.width-1.1
    for k in range(n):
        a = .1+k*(m-.1)/n
        for lo, hi in ((4.85, 7.9), (7.95, H+.35)):
            ef.quad(('Glass', azar.choice(('8fa6b2', '9db2bb', '86a0ae'))), a+.05, a+(m-.1)/n-.05, lo, hi, .016, b.mid)
        ef.box(('Metal', '4d5254'), a-.04, a+.04, 4.7, H+.45, 0, .1, b.near)
    for y in (4.75, 7.9, H+.38):
        ef.box(('Metal', '4d5254'), 0, m, y, y+.08, 0, .1, b.near)
    ef.box(NEGRO, ef.width-.95, ef.width, 3.4, H+1, -.4, .16, b.mid, True)
    # Side street: ochre surround, black field and a blank picture.
    marco = 1.15
    for a, c, lo, hi in ((marco, eg.width+.03, 4.3, 5.3), (marco, eg.width+.03, H-.2, H+.9), (eg.width-1.6, eg.width+.03, 5.3, H-.2)):
        eg.box(ocre, a, c, lo, hi, -.3, .35, b.mid, True)
    letrero(b, eg, ('Concrete', 'd9c3c2'), 2.2, eg.width-2, 5.75, H-.7, .03, .12)
    eg.quad(('Concrete', 'ebe7e2'), 3.4, 6.6, 6.5, 9.3, .2, b.near)
    eg.wedge(('Metal', '7c3a38'), 1, eg.width-.4, 4.1, 3.2, .02, 1.6, .07, b.mid)
    for u in (1.4, 4.6, 8.6):
        tirante(b.near, eg, NEGRO, (u, 2.9, -.4), (u, 3.15, 1.5), .03)
    # Long rear wing with narrow window strips.
    for i in (0, 1):
        e = b.front(i)
        huecos = [(3+k*4.6, 4.1+k*4.6, y+.5, y+2.8, 1) for y, _ in b.floors()[1:] for k in range(12)] if i == 0 else []
        piel(b, e, gris, 0, e.width, b.base, H, huecos, .18, marco=('Metal', '5d6264'), rows=3, lejos=True)
        manchas(b, e, 0, e.width, H, int(e.width/1.6), color='8d887d', largo=(.6, 4))
    b.resto(manchado=.5)
    azotea(b, f, [('tanque', 5, 8), ('unidad', 9, 6), ('unidad', 11, 6), ('unidad', 9, 10), ('antena', 13, 3), ('antena', 14, 3.4), ('caseta', 8, 22, 5, 5, 2.5), ('unidad', 8, 34), ('tanque', 8, 44)], .5)


def miradores_centavo(ref='w1582452698'):
    """Ochre flats with boxed bays on brown skirts over a row of shops with many coloured fronts."""
    ocre, gris, pardo = ('Concrete', 'd2b566'), ('Concrete', 'bfa893'), ('Concrete', '8a4f3d')
    b = Casa(ref, 'Miradores de la calle', [3.9]+[2.9]*3, ocre, 3, roof=('Metal', '8a6a5e'))
    H = b.height
    f = b.edges[3]
    w = f.width
    tonos = ('9a8f84', 'b0a89b', '55585a', '8d9a9c', '4b4e50', '3f8f58')
    n = 12
    s = w/n
    locales = [(k*s+.45, (k+1)*s-.45, ('cortina', 'abierto', 'vitrina', 'cortina', 'abierto', 'cortina')[k % 6], 2.7, *([('Metal', '4f9a66')] if k > 9 else [])) for k in range(n)]
    bajos(b, b.linea(3), 3.4, .9, 2.5, ('Concrete', '77736d'), [locales], ('Concrete', 'd2b566'), '9a948a')
    e = tramos(b, desfase(b.linea(3), -.9))[0]
    for k in range(6):
        e.quad(('Concrete', tonos[k]), k*2*s, (k+1)*2*s, 2.75, 3.38, .02, b.mid)
        for u in (k*2*s, (k*2+1)*s):
            e.quad(('Concrete', tonos[k]), max(0, u-.42), u+.42, 0, 2.74, .02, b.near)
    pisos = b.floors()[1:]
    bahias = [2.2+k*9.7 for k in range(6)]
    huecos = [(u+5.3, u+7.6, y+1, y+2.2, 3) for u in bahias for y, _ in pisos]+[(u+4.1, u+4.7, y+1.2, y+2.1, 1) for u in bahias for y, _ in pisos]
    piel(b, f, ocre, 0, w, 3.4, H, [h for h in huecos if h[1] < w-.3], .2, marco=('Metal', '6f7472'), vidrio=(('Glass', '3d6650'), VIDRIO, VIDRIOS[1]))
    for u in bahias:
        a, c = u, u+3.6
        banda(b.core, f, gris, a, c, 4.4, H-.15, 0, 1.25, bajo=pardo)
        for y, _ in pisos:
            for p, q in ((a+.5, a+1.2), (c-1.2, c-.5)):
                f.quad(azar.choice(VIDRIOS), p, q, y+1.1, y+2.2, 1.28, b.mid)
                for x0, x1, y0, y1 in ((p-.05, p, y+1.1, y+2.2), (q, q+.05, y+1.1, y+2.2), (p-.05, q+.05, y+2.2, y+2.25), (p-.08, q+.08, y+1.02, y+1.1)):
                    f.box(('Metal', '55595a'), x0, x1, y0, y1, 1.25, 1.33, b.near)
            # Side windows of the bay.
            for x, der in ((a-.03, False), (c+.03, True)):
                canto(b.near, f, VIDRIOS[1], x, y+1.1, y+2.2, .3, .95, der)
            f.box(oscura(gris, .9), a-.02, c+.02, y-.08, y+.05, 0, 1.29, b.near)
        f.box(pardo, a-.06, c+.06, 4.05, 4.45, 0, 1.33, b.mid)
        for p in (a+.3, c-.4):
            tirante(b.near, f, pardo, (p, 3.45, .03), (p, 4.05, 1.1), .07)
        f.box(('Metal', '77574c'), a-.15, c+.15, H-.15, H+.02, -.1, 1.5, b.mid)
    # Blank sign panels and one tall flag sign.
    for a, c, lo, hi, tono in ((52.2, 58.6, 3.1, 4.2, 'dfe2c6'), (44, 49.6, 3.05, 3.9, 'd6d4cf'), (30, 35, 3, 3.8, '4d5052'), (14, 19, 3, 3.9, 'b9676c'), (4, 9, 3.05, 3.8, 'c9cbc6')):
        letrero(b, f, ('Concrete', tono), a, c, lo, hi, .03, .3)
    f.quad(('Concrete', '6fa26b'), 54.4, 57.4, 3.3, 4, .37, b.near)
    bandera(b.mid, f, ('Concrete', 'e2e0d6'), 50.6, 50.8, [(4.3, 1.5), (9.3, 1.5), (9.3, 2.7), (4.3, 2.7)])
    for lo, hi, tono in ((8, 9, 'c6b94c'), (4.4, 5, 'b5463c')):
        for x, der in ((50.584, False), (50.816, True)):
            canto(b.near, f, ('Concrete', tono), x, lo, hi, 1.6, 2.6, der)
    for y in (5, 8.6):
        tirante(b.near, f, NEGRO, (50.7, y, 0), (50.7, y, 1.6), .035)
    for k in range(9):
        f.cooler(3+k*6.3, 3.95 if k % 2 else 7.3, .02) if not any(u-1 < 3+k*6.3 < u+3.7 for u in bahias) else None
    manchas(b, f, 0, w, H-.1, 26, color='a8904f', largo=(.4, 1.8))
    b.resto(ventanas=3.4, manchado=.5)
    corona(b, ('Metal', '77574c'), H, H+.16, .6)
    azotea(b, f, [('tanque', 10, 3.4), ('tanque', 30, 3.4), ('tanque', 50, 3.4), ('antena', 22, 3), ('antena', 41, 3)], 0)


def esquina_pilono(ref='w605386922'):
    """Worn two-storey corner: folded concrete canopy, red shops and a tall striped pylon."""
    crema, hormigon, rojo = ('Concrete', 'd3cbb8'), ('Concrete', 'bdbab1'), ('Concrete', 'b2402f')
    b = Casa(ref, 'Esquina del pilono', [4.2, 3.8], crema, 1, roof=('Metal', '7d6a5e'))
    H = b.height
    linea = b.linea(1)
    f, g = b.edges[1], b.front(0)
    w, v = f.width, g.width
    bajos(b, linea, 3.9, 1.6, 2.6, rojo,
          [serie(w, [('cortina', 1), ('abierto', 1.1), ('vitrina', 1), ('cortina', .9), ('abierto', 1.2)], 2.6, .5, .5)], ('Concrete', 'a8a49a'), 'a09a8f', (rojo, .4, .1, 6))
    e = tramos(b, desfase(linea, -1.6))[0]
    letrero(b, e, ('Concrete', 'bd5040'), .6, 8.4, 2.75, 3.5, .03, .12)
    letrero(b, e, ('Concrete', 'd0553f'), 14, 22.6, 2.75, 3.6, .03, .12)
    e.quad(('Concrete', '3f6a4b'), 8.8, 13.6, 2.8, 3.5, .03, b.near)
    f.quad(crema, 0, w, 3.9, H-.2, 0, b.core)
    f.quad(crema, 0, w-5.2, H-.2, H+.5, 0, b.core)
    f.box(oscura(crema, .9), 0, w-5.2, H+.5, H+.62, -.3, .1, b.mid, True)
    plano(b.mid, f, crema, 0, w-5.2, -.3, 0, H+.5)
    f.box(hormigon, 0, w, 5.3, 6.4, 0, .5, b.mid)
    for u, t in ((3, 1.6), (8, 1.2), (13, 1.6)):
        plana(b, f, u, u+t, 6.7, 7.7)
    # Canopy folds like a fan and wraps the corner.
    codo = [f.at(0, 0, 0)[:2], f.at(w, 0, 0)[:2], g.at(9, 0, 0)[:2]]
    fuera = desfase(codo, 2.5)
    for p, q, r, s in zip(codo, codo[1:], fuera[1:], fuera):
        largo = sum((i-j)**2 for i, j in zip(s, r))**.5
        n = max(2, round(largo/1.1))
        for k in range(n):
            pares = [(tuple(a+(c-a)*t for a, c in zip(p, q)), tuple(a+(c-a)*t for a, c in zip(s, r))) for t in (k/n, (k+.5)/n, (k+1)/n)]
            alto = (5.4, 5.5, 5.4), (4.55, 4.72, 4.55)
            for m in (0, 1):
                (a, c), (d, h) = pares[m], pares[m+1]
                arriba = [(*a, b.floor+alto[0][m]), (*d, b.floor+alto[0][m+1]), (*h, b.floor+alto[1][m+1]), (*c, b.floor+alto[1][m])]
                extruir(b.near, hormigon if m else oscura(hormigon, .92), [(x, z, y-.3) for x, z, y in arriba], arriba)
        # The flat slab stops short of the folds at both ends.
        p, s = ((*shift(c, axis(p, q), .04),) for c in (p, s)) if p == codo[0] else (p, s)
        q, r = ((*shift(c, axis(q, p), .04),) for c in (q, r)) if q == codo[2] else (q, r)
        plato = [(*p, b.floor+5.3), (*q, b.floor+5.3), (*r, b.floor+4.5), (*s, b.floor+4.5)]
        extruir(b.core, hormigon, [(x, z, y-.28) for x, z, y in plato], [(x, z, y-.03) for x, z, y in plato])
    # Pylon: fins with dark blue fields between them, on both corner sides.
    alto, a0 = 13.2, w-5.2
    torre = [f.at(a0, 0, .02)[:2], f.at(w+.02, 0, .02)[:2], f.at(w+.02, 0, -3.2)[:2], f.at(a0, 0, -3.2)[:2]]
    prisma(b.core, ('Concrete', 'c9c7bf'), torre, b.floor+H-.2, b.floor+alto)
    for k in range(6):
        u = a0+k*(5.2-.22)/5
        f.box(('Concrete', 'd6d4cc'), u, u+.22, 6.4, alto+.15, 0, .5, b.mid)
        if k < 5:
            f.quad(('Concrete', '8b95a5'), u+.22, u+5.2/5-.03, 6.6, alto-.25, .036, b.mid)
            manchas(b, f, u+.24, u+1, alto-.3, 3, .034, ('c3c5c6', '5f6b80', 'b5b8bb')[k % 3], (1.5, 5))
    f.box(('Concrete', 'd6d4cc'), a0, w, alto-.2, alto+.15, 0, .52, b.mid)
    f.box(('Concrete', 'd6d4cc'), a0, w, 6.25, 6.55, 0, .52, b.mid)
    # Side street: stained wall, lean-to sheets and eaves on brackets.
    muro = ('Concrete', '9a9486')
    huecos = [(v-3-k*5.2, v-1.2-k*5.2, 5.4, 6.9, 2) for k in range(7) if k != 3]+[(v-4-k*6.2, v-1-k*6.2, 0, 2.6, 0) for k in range(6)]
    huecos = [h for h in huecos if h[0] > .3]
    piel(b, g, muro, 0, v, b.base, H, huecos, .2, marco=('Metal', '55595a'), vidrio=(VIDRIOS[1], OSCURO, ('Glass', '5a5f5c')))
    for k, (a, c, lo, hi, n) in enumerate(huecos):
        if not n:
            g.recess(OSCURO, a, c, .02, hi, -.18, 0, b.near)
            g.shutter(a, c, 0, hi, 0, .17, ('Metal', azar.choice(('7c7f7c', '8a8275', '5f7f88'))))
    for a, c, tono in ((0, 9, '5f8796'), (17, 25, 'b9a95f')):
        for p, q, lo, hi in [(a, c, 2.7, 3.7)]:
            g.quad(('Concrete', tono), p, q, lo, hi, .016, b.near)
    # Bare patches where the render has come off, and soot under the eaves.
    for a, c, lo, hi, tono in ((9.5, 13.2, 5, 6.6, 'c2bba9'), (14, 16.8, 4.7, 5.8, '6f695f'), (20, 23.6, 5.9, 7.2, 'bdb5a2'), (26.5, 31, 4.9, 6.2, '726b60'), (32.5, 36, 5.7, 7, 'c0b8a6'), (3, 6.5, 6.9, 7.6, '6f695f')):
        m = (a+c)/2
        if not any(p < c and q > a and x < hi and y > lo for p, q, x, y, _ in huecos):
            g.shape(('Concrete', tono), [(a, lo+.3), (a+.3, hi-.2), (m, hi), (c-.2, hi-.4), (c, lo+.5), (m+.4, lo), (a+.6, lo+.1)], .016, b.near)
    lata = ('Metal', '8d8f8c')
    for a, c in ((1, 15), (16, 30.5)):
        g.wedge(lata, a, c, 4.5, 3.95, .02, 1.5, .05, b.mid)
        for k in range(int((c-a)/.7)):
            u = a+.2+k*.7
            b.near.face(oscura(lata, .82), g.at(u+.1, 3.97, 1.5), g.at(u, 3.97, 1.5), g.at(u, 4.52, .02), g.at(u+.1, 4.52, .02))
        for k in range(5):
            u = a+.3+k*(c-a-.6)/4
            tirante(b.near, g, NEGRO, (u, 3.2, .02), (u, 3.9, 1.4), .03)
    g.wedge(('Metal', '6b5a50'), 0, v-4, H+.5, H+.05, -.4, 1, .06, b.mid)
    for k in range(13):
        tirante(b.near, g, ('Concrete', '5f5148'), (1+k*2.8, H-.7, .02), (1+k*2.8, H-.02, .85), .05)
    for k, u in enumerate((6, 13.5, 21, 27)):
        g.cooler(u, 5.1, .02)
        tubo(b, g, u+1.6, 0, H, .09, ('Metal', '8f8a80'), .045)
    manchas(b, g, 0, v, H, 60, color='7d786c', largo=(.6, 3.6))
    b.resto(('Concrete', 'b3ada0'), ventanas=4, manchado=.8)
    azotea(b, f, [('unidad', 6, 6), ('unidad', 9, 9), ('tanque', 5, 14), ('antena', 12, 5), ('unidad', 15, 20)], .5)


for construir in (esquina_ribeteada, casa_azul, quioscos, aletas_ocres, hotel_terraza, mini_super, san_jose, dosel_rojo, esquina_balcones,
                  balcones_celestes, barberia, pension_deco, esquina_teja, caja_ocre, miradores_centavo, esquina_pilono):
    construir()
scene.build('more fronts along Avenida Central and Plaza 5 de Mayo', limit=85000, far_limit=6000, distant=6)
