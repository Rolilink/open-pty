# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio · Frentes de Calle 50: bloque azul, sala de ventas, tienda larga, torre del banco, Soho y Banco Aliado.

Mapped in OpenStreetMap: the six outlines. One of them is corrected here. The
mapped mall ends about 15 m short of Calle 54 Este. Photos from more than ten
cameras show its west wall in one line with the west side of the bank, so the
north-west corner moves from world (-49.8, -1541.8) to (-62.7, -1533.5), give
or take 2 m, and the north wall is extended to meet it.
Measured by sight lines from open Mapillary captures: the 20.6 m blue block,
the 12 m showroom, the 11 m shop with its 13 m glass entrance, and the mall
over its floor at 12.55 m: bank podium 12.8 m, shop slab 10.9 to 13.1 m, upper
box 30.6 m, roof 32.5 m in the west and 43.5 m in the east. Each is give or
take 1 m. Banco Aliado ends 23.5 m over that floor (1.5). Where the roof steps between those two levels is less certain (3 m).
Tower tops are estimates. F&F Tower, mapped at 243 m, is the ruler: 225 m for
the bank tower (give or take 15), 155 m for the western mall tower and 125 m
for the eastern one (give or take 12). No shaft is mapped as built. They are
fitted from sight lines, and each narrows with height.
Estimated too: the property line on Calle 50 (from the foot of the stairs),
bay widths, depths, colours, planting, roof plant, and every wall that no
photo shows. Sign panels are blank, the brown wall has a neutral weave, and the
garages and the drive are empty on purpose. The bank front carries a large mural.
Only the place and height of its band are taken from the photos: the drawing here is
a new pattern of triangles that copies nothing of the real work.
"""
from math import cos, dist, pi, radians, sin, tau
from pathlib import Path
from random import Random
import sys

from shapely import LineString, Point, Polygon, box, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, shift, smooth
from street_fronts import Building, Front, shade
from street_flora import heliconia, palm

scene = Scene(__file__, 1604)
rng = scene.rng
BLANCO, CREMA, NEGRO = ('Concrete', 'e9ebea'), ('Concrete', 'cfc8bb'), ('Metal', '26282b')
AZUL, GRIS = ('Concrete', '4ba0e8'), ('Concrete', '77767a')
VIDRIO, HUECO, ALUMINIO = ('Glass', '33444a'), ('Glass', '1d2325'), ('Metal', 'b9bebf')


class Cuerpo(Building):
    """Building with a middle-distance part and fronts found by bearing."""
    def __init__(self, ref, name, levels, wall, **options):
        super().__init__(scene, ref, name, levels, wall, **options)
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')

    def caras(self, bearing):
        """Fronts that look to a compass bearing, widest first."""
        n = sin(radians(bearing)), -cos(radians(bearing))
        found = [i for i, f in enumerate(self.edges) if f.n[0]*n[0]+f.n[1]*n[1] > .94]
        return [self.front(i) for i in sorted(found, key=lambda i: -self.edges[i].width)]


def banda(part, f, color, u0, u1, y0, y1, d0, d1, ends=True):
    """Front, top, underside and ends of a projecting band."""
    part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    f.quad(color, u0, u1, y0, y1, d1, part)
    if ends:
        part.face(color, f.at(u0, y0, d1), f.at(u0, y0, d0), f.at(u0, y1, d0), f.at(u0, y1, d1))
        part.face(color, f.at(u1, y0, d0), f.at(u1, y0, d1), f.at(u1, y1, d1), f.at(u1, y1, d0))


def paños(part, f, tones, u0, u1, y0, y1, d, n, keep=1.):
    """Panes in slightly different tones, as sky and street reflect on them."""
    w = (u1-u0)/n
    for i in range(n):
        if rng.random() < keep:
            f.quad(('Glass', rng.choice(tones)), u0+i*w, u0+(i+1)*w, y0, y1, d, part)


def montantes(b, f, color, u0, u1, y0, y1, d, n, rows=(), t=.06, part=None):
    """Mullions and transoms of a glazed wall."""
    for i in range(n+1):
        u = min(u1-t, max(u0, u0+(u1-u0)*i/n-t/2))
        f.box(color, u, u+t, y0, y1, d, d+.06, part or b.near)
    for y in rows:
        f.box(color, u0, u1, y, y+t, d, d+.05, part or b.near)


def bloque_azul():
    """Six-storey block: two bays of blue galleries and a black glazed grid between them."""
    b = Cuerpo('w383679713', 'Bloque azul', [4.5, 2.2, 3.4, 3.4, 3.4, 3.7], ('Concrete', 'd9d6cd'))
    f, top = b.caras(330)[0], b.height
    W, hondo, c0, c1 = f.width, 1.35, 9, 17.7
    # Ground floor: shutters in shade under a long flat canopy, strip windows above it.
    n = 7
    bays = [(1.1+i*(W-1.6)/n, .5+(i+1)*(W-1.6)/n, 0, 3.5) for i in range(n)]
    strip = [(1+i*(W-1.4)/6, .55+(i+1)*(W-1.4)/6, 4.95, 5.85) for i in range(6)]
    f.wall(GRIS, 0, W, b.base, 6, [*bays, *strip], 0, .3, ('Concrete', '55555a'))
    for i, h in enumerate(bays):
        if i in (2, 5):
            f.shopfront(*h, 0, .3, 2)
        else:
            f.shutter(*h, 0, .3, ('Metal', rng.choice(('a7a49b', 'b4b0a5', '9a9a95'))))
    for h in strip:
        f.window(*h, 0, .3, VIDRIO, ('Metal', '3b3f41'), 4)
    banda(b.core, f, ('Concrete', 'aeb0ae'), -1.5, W+1.5, 4.28, 4.62, .01, 3.3)
    f.box(('Metal', '6f7375'), -1.5, W+1.5, 4.56, 4.7, 3.3, 3.36, b.near)
    for i in range(8):                                       # ribs below the canopy
        u = -.9+i*(W+1.8)/7
        f.box(('Concrete', '8f908d'), u-.09, u+.09, 4.02, 4.28, .02, 2.9, b.near)
    # Galleries: blue floor bands in front of a dark recessed wall.
    levels = [6.05+3.42*k for k in range(5)]
    for u0, u1, outer in ((0, c0, 0), (c1, W, 1)):
        f.quad(('Concrete', '3b3a3d'), u0, u1, 6, top, -hondo)
        b.core.face(('Concrete', '55555a'), f.at(u0, 6, -hondo), f.at(u0, 6, 0), f.at(u0, top, 0), f.at(u0, top, -hondo))
        b.core.face(('Concrete', '55555a'), f.at(u1, 6, 0), f.at(u1, 6, -hondo), f.at(u1, top, -hondo), f.at(u1, top, 0))
        for k, y in enumerate(levels):
            high = .95 if k < 4 else top-y
            banda(b.core, f, AZUL, u0, u1, y, y+high, -hondo, .06, False)
        f.box(AZUL, *((u0, u0+.62) if not outer else (u1-.62, u1)), 6, top, -.5, .1, b.mid, True)
        f.box(AZUL, *((u1-.34, u1-.1) if not outer else (u0+.1, u0+.34)), 6, top, -.1, .12, b.mid, True)
        for y in levels[:4]:
            lo, hi = y+.95, y+3.42
            a, c = (u0+.75, u1-.5) if not outer else (u0+.5, u1-.75)
            w = c-a
            for p, q in ((.02, .27), (.72, .99)) if not outer else ((.03, .22), (.52, .97)):
                h = (a+w*p, a+w*q, lo+.35, hi-.3)
                f.box(('Concrete', 'c9c2b4'), h[0]-.1, h[1]+.1, lo, lo+.35, -hondo, -hondo+.1, b.mid)
                f.quad(VIDRIO, *h, -hondo+.05, b.mid)
                paños(b.near, f, ('7fa0ad', '5f7f8c', '40555e', 'a9bfc6'), *h, -hondo+.07, 3, .7)
                montantes(b, f, ALUMINIO, *h, -hondo+.08, 3, (h[2], h[3]-.06))
            m = (.3, .44) if not outer else (.25, .33)
            f.box(CREMA, a+w*m[0], a+w*m[1], lo, hi, -hondo, -hondo+.16, b.mid)
            if outer:                                        # pale parapet panels behind the band
                f.box(('Concrete', 'c9c2b4'), a+w*.55, a+w*.97, lo, lo+.5, -.35, -.25, b.mid, True)
    # Black grid, half a metre proud. Window strips alternate with a checker of panels.
    d, rows = .55, [(6.95, 8.35), (10.2, 11.85), (13.6, 15.25), (17, 18.6), (20.05, 21.25)]
    f.wall(NEGRO, c0, c1, 6, top+1, [(c0+.25, c1-.25, *r) for r in rows], d, .2)
    for u, v in ((c0, 1), (c1, 0)):
        p, q = ((u, -hondo), (u, d)) if v else ((u, d), (u, -hondo))
        b.core.face(NEGRO, *[f.at(s, y, e) for (s, e), y in ((p, 6), (q, 6), (q, top+1), (p, top+1))])
    b.core.face(NEGRO, *[f.at(u, 6, e) for u, e in ((c0, d), (c1, d), (c1, 0), (c0, 0))])
    b.core.face(NEGRO, *[f.at(u, top+1, e) for u, e in ((c0, -1.5), (c1, -1.5), (c1, d), (c0, d))])
    f.box(NEGRO, c0, c1, top, top+1, -1.6, -1.5, b.mid, True)
    w = (c1-c0-.5)/4
    for k, (y0, y1) in enumerate(rows):
        f.quad(('Glass', '4b6674'), c0+.25, c1-.25, y0, y1, d-.2)
        paños(b.near, f, ('6d96ab', '86aab9', '54788a', 'b3c6cb'), c0+.25, c1-.25, y0, y1, d-.185, 8, .8)
        montantes(b, f, ('Metal', '1b1d1f'), c0+.25, c1-.25, y0, y1, d-.18, 8, (y0+(y1-y0)*.5,))
        for i in range(4 if k < 4 else 0):
            lo, hi, u = y1+.22, rows[k+1][0]-.22, c0+.25+i*w
            if (i+k) % 4 != 2:
                f.box(('Concrete', rng.choice(('b9ad9c', 'c4b9a8', 'aba090'))), u+.18, u+w-.18, lo, hi, d, d+.07, b.mid)
            else:
                f.box(('Metal', '3a3c40'), u+.18, u+w-.18, lo, hi, d, d+.03, b.mid)
                f.quad(('Glass', 'c6d0d2'), u+w*.55, u+w*.78, lo+.25, lo+.72, d+.045, b.near)
    # Wall over the showroom: sloping sunshades near the street corner.
    e = b.caras(60)[0]
    holes = [(e.width-3.6, e.width-1.2, y+1.3, y+2.6) for y in levels[:4]]
    holes += [(u, u+1.2, y+1.3, y+2.5) for y in levels[:4] for u in (6, 12.5, 19)]
    e.wall(b.wall, 0, e.width, b.base, top, holes)
    for i, h in enumerate(holes):
        e.window(*h, cols=3 if i < 4 else 2)
        if i < 4:
            e.wedge(('Metal', '2f3134'), h[0]-.3, h[1]+.3, h[3]+.75, h[3]-.15, .01, 1.35, .09, b.mid)
    e.box(('Concrete', '37373a'), e.width-9, e.width-.4, b.base, 4.4, 0, .1, b.mid)
    b.finish(.5, ('Concrete', 'a5a6a4'), units=4)


def sala_ventas():
    """White showroom with a deep fascia, tall glazing and a covered drive at its west end."""
    b = Cuerpo('w383703893', 'Sala de ventas', [8.3, 3.9], BLANCO)
    f, top = b.caras(330)[0], b.height
    W = f.width
    fondo, paso = 1.1, 9.5
    glass, drive = (.5, W-5), (W-4.6, W-.45)
    f.wall(BLANCO, 0, W, b.base, top, [(*glass, .12, 8.3), (*drive, 0, 7.9)], 0, .5)
    f.box(('Concrete', 'd5d8d8'), 0, W, 8.16, 8.34, .0, .1, b.near)
    f.box(('Concrete', 'd5d8d8'), 0, W, top+.45, top+.62, -.1, .12, b.near)
    for u0, u1 in ((3, 8.6), (13.2, 19.6)):                  # blank fascia panels
        f.panel(('Metal', 'dfe2e2'), u0, u1, 9.5, 10.9, 0, .08, ('Metal', 'c2c7c8'))
    # Sill and head run back to a dark glass wall.
    for (a, c), deep, hi, lo in ((glass, fondo, 8.3, .12), (drive, paso, 7.9, 0)):
        f.recess(('Concrete', 'bfc2c1' if deep == fondo else '7d8082'), a, c, lo, hi, -deep, -.5)
    f.quad(('Glass', '2c3d45'), *glass, .12, 8.3, -fondo)
    n = 9
    for y0, y1 in ((.12, 2.9), (3.02, 5.05), (5.4, 8.3)):
        paños(b.near, f, ('314751', '2b3e47', '385059', '344a54'), *glass, y0, y1, -fondo+.02, n, .75)
    montantes(b, f, ('Metal', '9fb0b3'), *glass, .12, 8.3, -fondo+.03, n, (2.9,), .05)
    f.box(('Metal', 'd9dddc'), *glass, 5.05, 5.4, -fondo, -fondo+.16, b.mid)
    for i in range(4):                                       # slender white columns
        u = glass[0]+.15+i*(glass[1]-glass[0]-.3)/3
        p = f.at(u, 0, -.55)[:2]
        b.mid.post(BLANCO, p, p, f.floor+.1, f.floor+8.3, .15, .15, 8, False)
    u = (glass[0]+glass[1])/2-1.6                            # sliding door with its header
    f.box(('Metal', 'cfd4d4'), u, u+3.4, 2.55, 2.95, -fondo, -fondo+.35, b.near)
    for t in (0, 1.1, 2.24, 3.32):
        f.box(('Metal', 'aab3b4'), u+t, u+t+.08, .12, 2.55, -fondo, -fondo+.12, b.near)
    # Covered drive.
    f.quad(('Concrete', '5f6264'), *drive, 4.3, 7.9, -paso)
    f.shutter(*drive, 0, 4.3, -paso, .02, ('Metal', 'b6b09f'))
    f.box(('Concrete', '4a4c4e'), *drive, 4.2, 4.8, -paso, -paso+.35, b.mid)
    for d in (-3, -6):
        f.box(('Metal', 'f0efe4'), drive[0]+1.2, drive[1]-1.2, 7.7, 7.78, d-.12, d+.12, b.near)
    for side, n in ((60, 5), (240, 5)):
        e = b.caras(side)[0]
        e.wall(BLANCO, 0, e.width, b.base, top)
        for i in range(1, n):                                # panel joints
            e.quad(('Concrete', 'c3c6c5'), i*e.width/n-.03, i*e.width/n+.03, 0, top, .012, b.near)
    b.finish(.6, ('Concrete', 'dfe2e1'), units=5)


def tienda_larga():
    """Long shop: brown portal, green wall, blue and white panels, red canopy and a glass entrance."""
    b = Cuerpo('w1230748389', 'Tienda larga', [5.9, 5.1], ('Concrete', 'dfe1df'))
    top = b.height
    wings = b.caras(150)
    left, right, door = wings[0], *sorted(wings[1:3], key=lambda f: -f.width)
    ROJO, PANEL, BLOQUE = ('Metal', 'bd3f33'), ('Metal', '2d68cf'), ('Concrete', 'dadddd')
    # Left wing: portal with its own glazing.
    x0, x1, x2 = 9, 15.5, 28
    W = left.width
    marron = ('Concrete', '6b3a30')
    left.wall(marron, 0, x0, b.base, top, [(1.9, 7.5, 0, 8.5)], .25, 1.3)
    left.quad(HUECO, 1.9, 7.5, 0, 8.5, -1.05)
    paños(b.near, left, ('33454b', '46606a', '587680', '2a393f'), 1.9, 7.5, 0, 8.5, -1.03, 4)
    montantes(b, left, ('Metal', '2b2c2e'), 1.9, 7.5, 0, 8.5, -1.02, 4, (2.6, 5.4), .09)
    left.box(('Metal', '3a3c3e'), 1.9, 7.5, 2.5, 2.8, -1.05, -.2, b.near)
    left.panel(('Metal', '4a2620'), 2.4, 7.3, 9, 10.3, .25, .08, ('Metal', '3a1e1a'))
    for y in (2.2, 4.4, 6.6, 8.8):                           # cladding joints
        for u0, u1 in ((0, 1.9), (7.5, x0)):
            left.quad(('Concrete', '43221d'), u0, u1, y-.025, y+.025, .262, b.near)
    b.core.face(marron, left.at(x0, b.base, 0), left.at(x0, b.base, .25), left.at(x0, top, .25), left.at(x0, top, 0))
    # Green wall.
    left.wall(('Concrete', '54493f'), x0, x1, b.base, top)
    left.box(('Foliage', '2c4423'), x0+.3, x1-.5, .1, top-.1, 0, .35, b.mid, True)
    for _ in range(330):
        u, y = rng.uniform(x0+.3, x1-.4), rng.uniform(.3, top+.5)
        s, a, d = rng.uniform(.5, 1), rng.uniform(-.5, .5), rng.uniform(.36, .6)
        b.near.face(('Foliage', rng.choice(('3f6a2a', '4d7c33', '5d8c3c', '33571f')), 'leaf'),
                    *[left.at(u+i*s/2, y+j*s/2, d+i*a*.3-j*.12) for i, j in ((1, -1), (-1, -1), (-1, 1), (1, 1))],
                    uv=[(s, 0), (0, 0), (0, s), (s, s)])
    # Painted wall below the canopy, smooth panels above it.
    for f, parts in ((left, ((x1, x2, ('Concrete', '2f5fb8'), PANEL), (x2, W, BLOQUE, ('Metal', 'd3d6d8')))),
                     (right, ((0, right.width, BLOQUE, ('Metal', 'd3d6d8')),))):
        for u0, u1, low, high in parts:
            f.quad(low, u0, u1, b.base, 5.9)
            f.quad(high, u0, u1, 5.9, top)
            n = max(2, round((u1-u0)/3.1))
            for i in range(1, n):
                u = u0+(u1-u0)*i/n
                f.quad((high[0], shade(high[1], .86)), u-.02, u+.02, 6.9, top, .012, b.near)
            f.quad((high[0], shade(high[1], .86)), u0, u1, 8.9, 8.94, .013, b.near)
            if low == BLOQUE:                                # pierced blocks as rows of dark dots
                for y in range(9):
                    for i in range(int((u1-u0-.4)/.42)):
                        u = u0+.3+i*.42
                        f.quad(('Concrete', '8d9292'), u, u+.16, 2.5+y*.36, 2.66+y*.36, .012, b.near)
        a = x1 if f is left else 0
        banda(b.core, f, ROJO, a, f.width, 5.85, 6.75, 0, 2.1)
        f.box(('Metal', '8e2b24'), a, f.width, 5.8, 5.87, 1.95, 2.13, b.near)
        for i in range(int((f.width-a)/3)):
            u = a+1.5+i*3
            f.quad(('Metal', 'f1ecd8'), u-.15, u+.15, 6.1, 6.16, 2.115, b.near)
        for u in ((18, 21.5, 29.5, 32) if f is left else (4, 10, 16)):
            f.panel(PANEL, u, u+1.3, 3.1, 3.9, .02, .05)
        for u in ((24.5,) if f is left else (19.5,)):        # service door
            f.box(('Metal', '8b9092'), u, u+1.1, 0, 2.2, 0, .06, b.near)
    # Glass entrance, taller than the shop, with a canopy around it.
    D, H = door.width, top+2.2
    for f in [door, *[e for i, e in enumerate(b.edges) if 2 < e.width < 3.2 and i not in b.done]]:
        b.done.add(b.edges.index(f))
        n = 5 if f is door else 2
        f.quad(('Concrete', '8b8e8c'), 0, f.width, b.base, .05)
        f.quad(('Glass', '2f6f84'), 0, f.width, .05, H)
        for y0, y1 in ((.05, 2.7), (2.7, 5.8), (6.8, 8.9), (8.9, 11), (11, H)):
            paños(b.near, f, ('3d8ba0', '4f9fb2', '2c6679', '6fb2c0'), 0, f.width, y0, y1, .015, n, .8)
        montantes(b, f, ('Metal', 'cdd6d8'), 0, f.width, .05, H, .02, n, (2.7, 5.75, 8.9, 11, H-.08), .07)
    banda(b.core, door, ROJO, -1.4, D+1.4, 5.85, 6.95, -2.4, 2.6)
    door.box(('Metal', '2458b4'), .1, D-.1, 1.1, 1.35, .08, .1, b.near)
    door.panel(ROJO, .5, D-.5, H-1.75, H-.35, .1, .12)
    door.box(('Metal', '2b2c2e'), D/2-1.3, D/2+1.3, .05, 2.45, .06, .1, b.near)
    for u in (D/2-1.2, D/2+.06):
        door.quad(('Glass', '8fb4bd'), u, u+1.14, .12, 2.35, .115, b.near)
    # Body of the entrance above the roof line.
    a = [door.at(u, 0, d)[:2] for u, d in ((0, 0), (D, 0), (D, -4), (0, -4))]
    ring = list(orient(Polygon(a), 1).exterior.coords)[:-1]
    b.core.solid(('Glass', '2f6f84'), [(*p, b.floor+top) for p in ring], [(*p, b.floor+H) for p in ring], False)
    b.finish(.5, ('Concrete', 'c9cccb'), units=9)


# Conjunto de torres ----------------------------------------------------------
# Local metres of the tower block: a across it (bearing 61), b away from Calle 50 (bearing 331).
ESTE, NORTE, CERO = (.8746, -.4848), (-.4848, -.8746), (700.1, 1224.)
TEJA, TECHO, OSCURO = ('Metal', 'bdab92'), ('Concrete', '9a968d'), ('Metal', '2b2d30')
ACERO, PARDO = ('Metal', '34373b'), ('Concrete', '5f5a55')
GRISM, CLARO = ('Metal', '88837b'), ('Metal', 'b8a791')


def lugar(a, b):
    a, b = a+CERO[0], b+CERO[1]
    return ESTE[0]*a+NORTE[0]*b, ESTE[1]*a+NORTE[1]*b


def anillo(points):
    """Local corners as a ring that winds outward."""
    return list(orient(Polygon([lugar(*p) for p in points]), 1).exterior.coords)[:-1]


def cubo(part, color, a0, a1, b0, b1, h0, h1, foot=True):
    ring = anillo([(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
    part.solid(color, [(*p, h0) for p in ring], [(*p, h1) for p in ring], foot)


def cara(b, left, right):
    """Front between two local corners, named as seen from outside."""
    return Front(b.core, b.near, lugar(*right), lugar(*left), b.floor)


def triangulos(part, color, shape, height):
    for tri in get_parts(constrained_delaunay_triangles(shape)):
        p, q, r = tri.exterior.coords[:3]
        if (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) < 0:
            q, r = r, q
        part.face(color, *[(*t, height(t)) for t in (p, q, r)])


class Vela:
    """Tower of two curved glass sails. Each end folds: pale corner, dark recess, wide plane.

    u runs across the tower and v along it. base and cima are (u0, u1, v0, v1) at
    the foot and at the crown. heights are foot, notch, broad corners, two spikes.
    """
    CAPAS = 9

    def __init__(self, b, place, base, cima, heights, chaflan=3.9, fondo=3.2, tono=('2f6079', '558ba2'), banco=False, espejo=False):
        self.espejo = espejo                                 # the wide plane of the far end lies on the u1 side
        self.b, self.place, self.base, self.cima, self.c, self.fondo, self.tono, self.banco = b, place, base, cima, chaflan, fondo, tono, banco
        self.foot, self.notch, self.corner, self.spikes = heights[0], heights[1], heights[2], heights[3:]
        self.top = self.notch-3
        self.rows = [self.foot+(self.top-self.foot)*i/self.CAPAS for i in range(self.CAPAS+1)]
        self.rings = [self._ring(h) for h in self.rows]
        world = [place(*p) for p in self.rings[0]]
        self.turn = 1 if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(world, world[1:]+world[:1])) > 0 else -1

    def _ring(self, h):
        t = (h-self.foot)/(self.top-self.foot)
        # The far end and the eastern sail bend more the higher they get.
        k = [t**p for p in (1.5, 1.5, 1.6, 2.2)]
        u0, u1, v0, v1 = [lo+(hi-lo)*s for lo, hi, s in zip(self.base, self.cima, k)]
        w, c, d = u1-u0, self.c*(1-.25*t), self.fondo
        a, e, k, g = .25, .5, 5.5*(1-.35*t), 2.5            # the wide plane turns outwards: its inner edge leads by k
        cerca = [(u0, v0+g+c), (u0+c, v0+g), (u0+a*w, v0+g), (u0+a*w, v0+g+d), (u0+e*w, v0+g+d), (u0+e*w, v0), (u1-c, v0+k), (u1, v0+k+c)]
        if self.espejo:
            return [*cerca, (u1, v1-k-c), (u1-c, v1-k), (u1-e*w, v1), (u1-e*w, v1-g-d), (u0+a*w, v1-g-d), (u0+a*w, v1-g), (u0+c, v1-g), (u0, v1-g-c)]
        return [*cerca, (u1, v1-g-c), (u1-c, v1-g), (u1-a*w, v1-g), (u1-a*w, v1-g-d), (u1-e*w, v1-g-d), (u1-e*w, v1), (u0+c, v1-k), (u0, v1-k-c)]

    def corner_at(self, i, h):
        """Plan position of ring corner i at a height."""
        k = min(self.CAPAS-1, max(0, int((h-self.foot)/(self.top-self.foot)*self.CAPAS)))
        t = min(1, (h-self.rows[k])/(self.rows[k+1]-self.rows[k]))
        return tuple(p+(q-p)*t for p, q in zip(self.rings[k][i], self.rings[k+1][i]))

    def spot(self, i, s, h, d=0, meters=None):
        """Point on wall i, at share s of its width or at a fixed position along it, d metres out."""
        p, q = self.corner_at(i, h), self.corner_at((i+1) % 16, h)
        if meters is not None:
            k = 0 if abs(q[0]-p[0]) > abs(q[1]-p[1]) else 1
            s = (meters-p[k])/(q[k]-p[k])
        x, z = self.place(p[0]+(q[0]-p[0])*s, p[1]+(q[1]-p[1])*s)
        a = axis(self.place(*p), self.place(*q))
        return (x+a[1]*d*self.turn, z-a[0]*d*self.turn, h), s

    def face(self, part, color, *points):
        part.face(color, *(points if self.turn > 0 else reversed(points)))

    def strip(self, part, color, i, s0, s1, h0, h1, d):
        a, b, c, e = [self.spot(i, s, h, d)[0] for s, h in ((s0, h0), (s1, h0), (s1, h1), (s0, h1))]
        self.face(part, color, a, b, c, e)

    def rib(self, part, color, i, at, width, h0, h1, d0, d1):
        """Square rib that follows the lean of the wall."""
        cuts = [h0, *[h for h in self.rows if h0+.5 < h < min(h1, self.top)-.5], h1]
        for lo, hi in zip(cuts, cuts[1:]):
            a, b = [[self.spot(i, 0, h, d, at+e)[0] for d, e in ((d0, -width/2), (d0, width/2), (d1, width/2), (d1, -width/2))] for h in (lo, hi)]
            ring = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(a, a[1:]+a[:1]))
            if ring < 0:
                a, b = a[::-1], b[::-1]
            part.solid(color, a, b, lo == h0)

    def crown(self):
        """Height of each corner of the crown: folded ends rise, the middle dips."""
        c, (s, n) = self.corner, self.spikes
        norte = [c, c, c+2, c+2, n-3, n, c+(n-c)*.35, c]
        return [c, c, c+2, c+2, s-3, s, c+(s-c)*.35, c, *(reversed(norte) if self.espejo else norte)]

    def build(self, fins=30, marcos=True):
        core, mid, near, rng = self.b.core, self.b.mid, self.b.near, scene.rng
        broad, wide = (15, 7), (5, 9 if self.espejo else 13)
        color = {i: ('Glass', self.tono[0]) for i in broad} | {i: ('Glass', self.tono[1]) for i in wide}
        color |= {i: ('Metal', 'b3bec3') for i in (0, 6, 8, 14)}
        if self.espejo:                                      # dark glass at the north-west corner too
            del color[14]
        color[0] = ('Glass', '7b8b94')                       # the south-west corners are glass, not pale metal
        high = self.crown()
        for i in range(16):
            tone_ = color.get(i, ('Glass', '24363f' if i in (2, 3, 4, 10, 11) else ('3f6173' if i == 12 else '31515f')))
            for lo, hi in zip(self.rows, self.rows[1:]):
                self.strip(core, tone_, i, 0, 1, lo, hi, 0)
            p, q = [self.place(*self.rings[-1][k]) for k in (i, (i+1) % 16)]
            if i in broad:
                m = tuple((u+v)/2 for u, v in zip(p, q))
                self.face(core, tone_, (*p, self.top), (*m, self.top), (*m, self.notch), (*p, high[i]))
                self.face(core, tone_, (*m, self.top), (*q, self.top), (*q, high[(i+1) % 16]), (*m, self.notch))
            else:
                self.face(core, tone_, (*p, self.top), (*q, self.top), (*q, high[(i+1) % 16]), (*p, high[i]))
        # Roof: two folded planes that meet in the notch.
        ring = [self.place(*p) for p in self.rings[-1]]
        known = {tuple(round(v, 2) for v in p): h for p, h in zip(ring, high)}
        half = [tuple((u+v)/2 for u, v in zip(ring[i], ring[(i+1) % 16])) for i in broad]
        a = axis(*half)
        cut = LineString([shift(half[0], a, -5), shift(half[1], a, 5)])
        for piece in split(orient(Polygon(ring), 1), cut).geoms:
            triangulos(core, ('Metal', '5a6a73'), piece, lambda t: known.get(tuple(round(v, 2) for v in t), self.notch))
        self.skin(color, high, mid, near, rng)
        for i in range(16):                                  # metal coping along the folded edge
            p, q = [(*ring[k], high[k]+.05) for k in (i, (i+1) % 16)]
            m = [(*half[broad.index(i)], self.notch+.05)] if i in broad else []
            near.tube(('Metal', 'aab6bb'), [p, *m, q], .16, 4)
        # Long pale fin that hangs from each notch.
        for i in broad:
            p, q = self.rings[-1][i], self.rings[-1][(i+1) % 16]
            at = (p[1]+q[1])/2
            self.rib(mid, ('Metal', 'e9e1d6'), i, at, 1.15, self.notch-fins, self.top, .02, .62)
            a, b = [[self.spot(i, 0, self.top, d, at+e)[0] for d, e in ((.02, -.575), (.02, .575), (.62, .575), (.62, -.575))]]*2
            if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(a, a[1:]+a[:1])) < 0:
                a = a[::-1]
            mid.solid(('Metal', 'e9e1d6'), a, [(*p[:2], self.notch+1.6) for p in a], False)
        # Spine in each recess: a grey panel between two open metal ladders.
        for i, tip in ((3, high[4]), (11, max(high[11:13]) if not self.espejo else high[11])):
            fina = (.42, .56, ('Metal', 'b9ad98'), .86)
            for s0, s1, tone_, out in ((.3, .54, ('Metal', 'd3d8d8'), .5),) if self.banco else (fina,) if i == 3 else ((.1, .22, *fina[2:]), (.22, .66, ('Metal', '8f9ea6'), .62), (.66, .78, *fina[2:])):
                for lo, hi in zip(self.rows, [*self.rows[1:-1], tip-1]):
                    a, b = [[self.spot(i, s, h, d)[0] for d, s in ((.02, s0), (.02, s1), (self.fondo*out, s1), (self.fondo*out, s0))] for h in (lo, hi)]
                    if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(a, a[1:]+a[:1])) < 0:
                        a, b = a[::-1], b[::-1]
                    (core if tone_[1] == '8f9ea6' else mid).solid(tone_, a, b, False)
                if self.banco:
                    for k in range(int((self.top-self.foot)/4.05)):
                        h = self.foot+2+k*4.05
                        self.strip(near, ('Metal', '97a0a2'), i, s0, s1, h, h+.1, self.fondo*out+.015)
                if out > .8:
                    for k in range(int((self.top-self.foot)/1.35)):
                        h = self.foot+.6+k*1.35
                        self.strip(near, ('Metal', '4a4843'), i, s0+.02, s1-.02, h, h+.62, self.fondo*out+.015)

    def skin(self, color, high, mid, near, rng):
        """Floor joints, mullions and loose panes that catch another sky tone."""
        floor_h = 4.05
        n = int((self.top-self.foot)/floor_h)
        for i in range(16):
            j = (i+1) % 16
            dark = ('Metal', '9aa2a5') if i in (0, 6, 8, 14) and i in color else ('Metal', '27454f')
            for k in range(1, n+1):
                h = self.foot+k*floor_h
                if h < self.top-.2:
                    self.strip(mid if k % 3 == 0 else near, dark, i, 0, 1, h-.08, h+.08, .03)
            k = n+1
            while self.foot+k*floor_h < max(high[i], high[j])-.6 and i not in (15, 7):       # joints that run out at the sloping crown
                h, lo, hi = self.foot+k*floor_h+.1, high[i], high[j]
                s = (h-lo)/(hi-lo) if hi != lo else 0
                a, b = (0, 1) if min(lo, hi) > h else ((max(0, s), 1) if hi > lo else (0, min(1, s)))
                if b-a > .05:
                    self.strip(near, dark, i, a, b, h-.18, h-.02, .03)
                k += 1
            if i not in color:
                continue
            p, q = self.rings[0][i], self.rings[0][j]
            axis_ = 0 if abs(q[0]-p[0]) > abs(q[1]-p[1]) else 1
            if i in (0, 6, 8, 14):                           # panel joints of the pale corners
                for s in (.33, .67):
                    for lo, hi in zip(self.rows, self.rows[1:]):
                        self.strip(near, ('Metal', '8b9498'), i, s-.006, s+.006, lo, hi, .035)
                continue
            lo_, hi_ = sorted((p[axis_], q[axis_]))
            inside = lambda at, h: (lambda s: .004 < s < .996)(self.spot(i, 0, h, 0, at)[1])
            count = int((hi_-lo_)/1.5)
            for m in range(1, count):
                at = lo_+m*(hi_-lo_)/count
                for lo, hi in zip(self.rows, self.rows[1:]):
                    if inside(at-.04, lo) and inside(at+.04, lo) and inside(at-.04, hi) and inside(at+.04, hi):
                        pts = [self.spot(i, 0, h, .036, at+e)[0] for e, h in ((-.03, lo), (.03, lo), (.03, hi), (-.03, hi))]
                        flip = (q[axis_]-p[axis_]) < 0
                        self.face(near, ('Metal', '30525f'), *(pts[::-1] if flip else pts))
            if i in color:                                   # mullions go on up to the sloping edge of the crown
                e0, e1 = self.rings[-1][i][axis_], self.rings[-1][j][axis_]
                for m in range(1, count):
                    at = lo_+m*(hi_-lo_)/count
                    share = (at-e0)/(e1-e0)
                    if .01 < share < .99:
                        lo = self.top
                        hi = high[i]+(high[j]-high[i])*share if i in (5, 9, 13) else self.notch+(self.corner-self.notch)*abs(share-.5)*2
                        x, z = self.spot(i, share, self.top, .036)[0][:2]
                        a = axis(self.place(*self.rings[-1][i]), self.place(*self.rings[-1][j]))
                        p_, q_ = shift((x, z), a, -.03), shift((x, z), a, .03)
                        self.face(near, ('Metal', '30525f'), (*p_, lo), (*q_, lo), (*q_, hi-.05), (*p_, hi-.05))
            tones = (shade(self.tono[0], 1.07), shade(self.tono[0], 1.13), shade(self.tono[0], .95)) if i in (15, 7) else (shade(self.tono[1], 1.06), shade(self.tono[1], 1.12), shade(self.tono[1], .95))
            for _ in range(int((hi_-lo_)*n/9)):
                m, k, w = rng.randrange(count), rng.randrange(n), rng.randint(1, 3)
                a, b = [lo_+min(count, v)*(hi_-lo_)/count for v in (m, m+w)]
                lo, hi = self.foot+k*floor_h+.1, self.foot+(k+1)*floor_h-.1
                if hi < self.top and all(inside(v, h) for v in (a, b) for h in (lo, hi)):
                    pts = [self.spot(i, 0, h, .018, v)[0] for v, h in ((a, lo), (b, lo), (b, hi), (a, hi))]
                    self.face(near, ('Glass', rng.choice(tones)), *(pts[::-1] if q[axis_] < p[axis_] else pts))


def nervios(f, color, u0, u1, y0, y1, step=1.05, d=0, deep=.07, part=None):
    """Standing ribs of a metal wall."""
    n = max(1, round((u1-u0)/step))
    for i in range(n+1):
        u = min(u1-.05, max(u0+.05, u0+(u1-u0)*i/n))
        a, b, c = (u-.05, d), (u, d+deep), (u+.05, d)
        for (p, e), (q, g) in ((a, b), (b, c)):
            f.near.face(color, f.at(q, y0, g), f.at(p, y0, e), f.at(p, y1, e), f.at(q, y1, g))


def hoja(part, a, q, h, s, tones=('3f6a2a', '5b8a38', '74983f', '4a7a31')):
    """Leaf card at a local spot."""
    x, z = lugar(a, q)
    t, lean = rng.uniform(0, pi), rng.uniform(-.3, .3)
    dx, dz = cos(t)*s/2, sin(t)*s/2
    pts = [(x+dx, z+dz, h-s/2), (x-dx, z-dz, h-s/2), (x-dx-dz*lean, z-dz+dx*lean, h+s/2), (x+dx-dz*lean, z+dz+dx*lean, h+s/2)]
    part.face(('Foliage', rng.choice(tones), 'leaf'), *pts, uv=[(s, 0), (0, 0), (0, s), (s, s)])


def piso():
    """Floor datum of the mall: midway between its lowest and highest mapped corner."""
    hs = [scene.walk_y(*p) for p in scene.data['w521926466']['points']]
    return (min(hs)+max(hs))/2


PISO, ALTO, BAJO, PODIO, CINTA = piso(), 43.5, 32.5, 12.8, 13.5   # east and west roofs, podium roof, top of the glass ribbon
MEDIO = 21.8                                                 # low end of the wall on Calle 54 Este
QUIEBRE = 49.5                                               # the roof steps down west of this line
NO, NE, SE, RINCON = (-11.5, 148), (153, 155.3), (156.7, 62.5), (114.5, 61)
MARCO = ('Concrete', 'd0cec6')
PIEDRA, LAJA, ACERO_G = ('Concrete', 'bfb19c'), ('Concrete', '6b625a'), ('Metal', '8f8a83')
BLANCA, LUZ, JUNTA = ('Concrete', 'e6e5df'), ('Metal', 'f6ecc9'), ('Metal', '8d7f6d')


def poniente(b):
    """Wall on Calle 54 Este: one line from the fitted mall corner to the bank podium."""
    return NO[0]+(NO[1]-b)*.0634


def suelo(a, b):
    """Public sidewalk level at a local spot, over the mall floor."""
    return scene.walk_y(*lugar(a, b))-PISO


def prisma(part, color, points, lo, hi, top=True, foot=False):
    """Upright block on local corners. lo and hi are heights over PISO, or functions of (a, b)."""
    world = [lugar(*p) for p in points]
    if Polygon(world).exterior.is_ccw is False:
        points, world = points[::-1], world[::-1]
    f, g = [(lambda a, b, v=v: v) if not callable(v) else v for v in (lo, hi)]
    for i in range(len(points)):
        (p, q), (x, z) = (points[i-1], points[i]), (world[i-1], world[i])
        part.face(color, (*x, PISO+f(*p)), (*z, PISO+f(*q)), (*z, PISO+g(*q)), (*x, PISO+g(*p)))
    for on, fn, turn in ((top, g, False), (foot, f, True)):
        for tri in get_parts(constrained_delaunay_triangles(Polygon(points))) if on else ():
            pts = [(*lugar(*p), PISO+fn(*p)) for p in tri.exterior.coords[:3]]
            if ((pts[1][0]-pts[0][0])*(pts[2][1]-pts[0][1])-(pts[1][1]-pts[0][1])*(pts[2][0]-pts[0][0]) < 0) != turn:
                pts.reverse()
            part.face(color, *pts)


def superficie(part, color, shape, h, d=0., paso=2.5):
    """Paved or planted ground that follows h(a, b)."""
    for g in get_parts(shape):
        if g.geom_type != 'Polygon' or g.area < .01:
            continue
        a0, b0, a1, b1 = g.bounds
        for i in range(int(a0//paso), int(a1//paso)+1):
            for j in range(int(b0//paso), int(b1//paso)+1):
                for piece in get_parts(g.intersection(box(i*paso, j*paso, (i+1)*paso, (j+1)*paso))):
                    if piece.geom_type == 'Polygon' and piece.area > 1e-4:
                        for tri in get_parts(constrained_delaunay_triangles(piece)):
                            pts = [(*lugar(*p), PISO+h(*p)+d) for p in tri.exterior.coords[:3]]
                            if (pts[1][0]-pts[0][0])*(pts[2][1]-pts[0][1])-(pts[1][1]-pts[0][1])*(pts[2][0]-pts[0][0]) < 0:
                                pts.reverse()
                            part.face(color, *pts)


def chapa(f, tones, u0, u1, y0, y1, ancho=1.25, alto=3.6, skip=(), rib=True):
    """Metal cladding: panels in slightly different tones, standing seams and level joints."""
    n, m = max(1, round((u1-u0)/ancho)), max(1, round((y1-y0)/alto))
    w, h = (u1-u0)/n, (y1-y0)/m
    free = lambda a, c, lo, hi: not any(a < s[1]-.01 and c > s[0]+.01 and lo < s[3]-.01 and hi > s[2]+.01 for s in skip)
    sheen = [rng.choice((.965, .98, 1, 1, 1.015, 1.03)) for _ in range(n)] if rib else [1]*n
    for j in range(m):
        for i in range(n):
            if not rib:
                sheen[i] = rng.choice((.96, .98, 1, 1, 1.02, 1.04))
            a, c, lo, hi = u0+i*w, u0+(i+1)*w, y0+j*h, y0+(j+1)*h
            if free(a, c, lo, hi):
                if sheen[i] and rng.random() < .93:
                    f.quad(('Metal', shade(tones[0], sheen[i]*rng.choice((.985, 1, 1.015)))), a, c, lo, hi, .013, f.near)
                f.quad(('Metal', shade(tones[0], .78)), a, c, lo, lo+.035, .018, f.near)
                if rib:
                    nervios(f, ('Metal', shade(tones[0], 1.05)), a+.05, a+.06, lo, hi, 9, .013, .07)


def chapa_lisa(f, u0, u1, y0, y1, color='c9b79e'):
    """Even beige cladding: one tone, fine upright ribs and faint level joints."""
    f.quad(('Metal', color), u0, u1, y0, y1, .013, f.near)
    nervios(f, ('Metal', shade(color, .96)), u0+.3, u1-.1, y0, y1, .62, .014, .035)
    m = max(1, round((y1-y0)/3.9))
    for j in range(1, m):
        y = y0+(y1-y0)*j/m
        f.quad(('Metal', shade(color, .93)), u0, u1, y-.012, y+.012, .02, f.near)


def banda_piedra(b, f, u0, u1, y0, y1, d=.36, ends=True):
    """Stone fascia over the glass, with joints and a dark shadow gap below."""
    banda(b.core, f, PIEDRA, u0, u1, y0, y1, 0, d, ends)
    n = max(1, round((u1-u0)/1.5))
    for i in range(1, n):
        u = u0+(u1-u0)*i/n
        f.quad(('Concrete', '9d9181'), u-.015, u+.015, y0+.02, y1-.02, d+.012, b.near)
    f.box(OSCURO, u0, u1, y0-.14, y0, .0, d-.12, b.near)


def mancha(f, color, shape, d):
    """Flat colour field on a glazed wall, from a shapely shape in (u, y)."""
    for g in get_parts(shape):
        if g.geom_type == 'Polygon' and g.area > .01:
            for tri in get_parts(constrained_delaunay_triangles(g.simplify(.035))):
                p = list(tri.exterior.coords[:3])
                if (p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0]) > 0:
                    p.reverse()
                f.shape(('Metal', color), p, d, f.near)


def olas(f, u0, u1, y0, y1, d, seed, tones, curls):
    """Abstract band of flowing stripes with wave crests riding on them. Own pattern: only colours, size and the flowing
    character follow the photos. A fixed seed keeps it the same in every build."""
    dado, alto, largo = Random(seed), y1-y0, u1-u0
    frios, calidos = tones[:5], tones[5:]
    n, pasos = 8, max(30, round(largo/.36))
    fases = [dado.uniform(-.5, .5) for _ in range(n+1)]

    def borde(k, t):
        """Edge k of the stripes at share t of the length. Neighbours run nearly in step, so stripes swell and thin out."""
        x = tau*t*largo/alto
        ola = .1*sin(x*.3+k*.28)+.055*sin(x*.71+k*.55+fases[k])
        ancho = (.7+.2*sin(x*.17+1.1))*(.25+.75*smooth(min(t, 1-t)/.07))
        return u0+largo*t, y0+alto*min(1, max(0, .5+(k/n-.5)*ancho+ola))

    def raya(a, c, lo, hi, m=9):
        """Field between two edges. Its ends lean forward."""
        fila = lambda k, lean: [borde(k, min(1, max(0, a+(c-a)*i/m+lean))) for i in range(m+1)]
        return Polygon([*fila(lo, 0), *reversed(fila(hi, .5*alto/largo*(hi-lo)/n*4 if 0 < a and c < 1 else 0))]).buffer(0)
    campo = raya(0, 1, 0, n, pasos)
    last, hecho, rizos = None, Polygon(), Polygon()          # fields and crests already laid, so that none share a plane
    for k in range(n):
        cortes = [0, *sorted(dado.uniform(.06, .94) for _ in range(max(2, round(largo/4.5)))), 1]
        mancha(f, frios[k % 5], raya(0, 1, k, k+1, pasos), d)
        for a, c in zip(cortes, cortes[1:]):                 # long fields of a second colour, cool below and warm above
            if c-a > .03:
                last = dado.choice([t for t in (frios*2+calidos if k < 4 else frios+calidos*2) if t != last])
                campito = raya(a, c, k, k+1, max(4, round((c-a)*pasos))).intersection(campo).difference(hecho)
                mancha(f, last, campito, d+.013)
                hecho = hecho.union(campito)
    for i in range(curls):                                   # crests: nested sickles that lean with the flow
        t = (i+.5+dado.uniform(-.22, .22))/curls
        x, y = borde(dado.choice((2, 3, 5, 6)), t)
        big, lado = alto*dado.uniform(.2, .34), dado.choice((-1, 1))
        tonos = [dado.choice(frios), dado.choice(calidos), dado.choice(frios), 'f1e6d6']
        entero = Polygon([(x+lado*big*(cos(q)+.35*sin(q)**2), y+big*1.05*sin(q)) for q in (pi*m/14 for m in range(15))]).buffer(.02)
        for j, w in enumerate((1, .78, .56, .36)):           # each sickle is a tall arch less a shifted one
            arco = [(x+lado*big*w*(cos(q)+.35*sin(q)**2), y+big*w*(1.05*sin(q))) for q in (pi*m/14 for m in range(15))]
            hueco = [(x+lado*big*w*(.72*cos(q)-.2), y-.02+big*w*.62*sin(q)) for q in (pi*m/10 for m in range(11))]
            mancha(f, tonos[j], Polygon(arco).buffer(0).difference(Polygon(hueco).buffer(0)).intersection(campo).difference(rizos), d+.013*(j+2))
        rizos = rizos.union(entero)


TONOS = ('1f7fd0', '35a8ee', '17ab9d', '25a062', '7cc28a', 'f4775a', 'e88f3f', 'f0c14b', '7450bb', 'e9a7b4', 'f1e6d6')


def costado(b, torre):
    """Glass plane beside the east sail, from the pale corner of the tower to the tall block.
    It runs unbroken to the crown, whose slope is an estimate."""
    rows = torre.rows
    def plan(k):
        ring = torre.rings[k]
        u, v, w, back = *ring[7], 5.3-2*k/len(rows), ring[8][1]-9
        return [(u-.25, v-.25), (u+w, v+.1), (u+w, back), (u-1.5, back)]
    tones = [('Glass', '4a7f9a'), ('Glass', '2f6079'), ('Glass', '2f6079')]
    for k, (lo, hi) in enumerate(zip(rows, rows[1:])):
        p, q = plan(k), plan(k+1)
        for i, tone in enumerate(tones):
            torre.face(b.core, tone, (*lugar(*p[i]), lo), (*lugar(*p[i+1]), lo), (*lugar(*q[i+1]), hi), (*lugar(*q[i]), hi))
        for i in (0, 1):                                     # floor joints and mullions
            at = lambda s, t: tuple((p[i][c]*(1-s)+p[i+1][c]*s)*(1-t)+(q[i][c]*(1-s)+q[i+1][c]*s)*t for c in (0, 1))
            a = axis(lugar(*p[i]), lugar(*p[i+1]))
            out = lambda s, t: shift(lugar(*at(s, t)), (a[1]*torre.turn, -a[0]*torre.turn), .03)
            n = max(2, round(dist(p[i], p[i+1])/1.5))
            line = ('Metal', '27454f')
            floors = round((hi-lo)/4.05)
            for j in range(floors):
                h = lo+(j+.5)*(hi-lo)/floors
                t = (h-lo)/(hi-lo)
                e = .07/(hi-lo)
                torre.face(b.near, line, (*out(0, t-e), h-.07), (*out(1, t-e), h-.07), (*out(1, t+e), h+.07), (*out(0, t+e), h+.07))
            for j in range(1, n):
                e = .03/dist(p[i], p[i+1])
                torre.face(b.near, line, (*out(j/n-e, 0), lo), (*out(j/n+e, 0), lo), (*out(j/n+e, 1), hi), (*out(j/n-e, 1), hi))
    c, ring = torre.corner, plan(len(rows)-1)
    world, tops = [lugar(*p) for p in ring], [c-.3, c-1.5, c-2.5, c-2.5]
    for i, tone in enumerate([*tones, tones[-1]]):
        j = (i+1) % 4
        torre.face(b.core, tone, (*world[i], rows[-1]), (*world[j], rows[-1]), (*world[j], tops[j]), (*world[i], tops[i]))
        b.near.tube(('Metal', 'aab6bb'), [(*world[i], tops[i]+.05), (*world[j], tops[j]+.05)], .16, 4)
    triangulos(b.core, ('Metal', '5a6a73'), Polygon(world), lambda t: min(zip(world, tops), key=lambda w: dist(w[0], t))[1])


def torre_banco():
    """Bank tower: dark stone base, glazed podium with a mural, stone fascia and a curved glass tower."""
    b = Cuerpo('w385324950', 'Torre del banco', [5.4, 12.4, 3.7], LAJA)
    b.done.update(range(len(b.edges)))
    b.floor, b.base = PISO, -2.6
    A0, A1, P, fin = poniente(-1.8), 31.8, -1.8, 64           # measured front of the podium
    sur, oeste = cara(b, (A0, P), (A1, P)), cara(b, (poniente(fin), fin), (A0, P))
    W, V, y0, y1, top = sur.width, oeste.width, 3.1, 10.4, PODIO    # on the corner the photos show a stone base of 0.55 times the glass
    oscuro = ('Concrete', '3b3734')
    doors = [(5.6, 8.9, -1.15, 2, 'garaje'), (11, 14.4, -1.1, 1.75, 'cortina'), (15.2, 17.4, -1.05, 1.5, 'puerta'), (17.9, 19.6, .4, 2.4, 'reja')]
    q = lambda n: (fin-n)*V/(fin-P)                           # place on the west side, in metres from the avenue
    vidriera = q(18.5)
    sur.wall(LAJA, 0, W, b.base, y0, [d[:4] for d in doors], 0, .5, oscuro)
    for u, v, lo, hi, kind in doors:
        if kind == 'garaje':                                 # empty bay with a lit ceiling strip
            sur.recess(oscuro, u, v, lo, hi, -7, -.5)
            sur.quad(('Concrete', '1f1f20'), u, v, lo, hi, -7)
            sur.box(LUZ, u+.7, v-.7, hi-.1, hi-.04, -3, -2.8, b.near)
        elif kind == 'cortina':
            sur.shutter(u, v, lo, hi, 0, .45, ('Metal', '8f9697'))
        elif kind == 'puerta':
            sur.quad(('Metal', '1d1f20'), u, v, lo, hi, -.5)
        else:
            sur.louvres(u, v, lo, hi, 0, .25, ('Metal', '77797a'), .2)
        if kind != 'garaje':
            for a, c, e, g in ((u-.07, u, lo, hi), (v, v+.07, lo, hi), (u-.07, v+.07, hi, hi+.07)):
                sur.box(('Metal', '4a4a4a'), a, c, e, g, 0, .04, b.near)
    for u in (6.1, 11.6):                                    # blank panels over the doors
        sur.panel(('Metal', 'dfe1de'), u, u+2.3, 2.16, 2.8, 0, .1)
    oeste.wall(LAJA, vidriera, V, b.base, y0, [(V-5.4, V-4.3, -.3, 2.2)], 0, .5, oscuro)
    oeste.window(V-5.4, V-4.3, -.3, 2.2, 0, .3, HUECO, ('Metal', '3a3d3f'), 1, 3)
    for f, w, u0 in ((sur, W, 0), (oeste, V, vidriera)):
        for y in (-.4, .75, 1.9):                             # stone joints
            cuts = sorted((d[0]-.1, d[1]+.1) for d in (doors if f is sur else [(V-5.4, V-4.3, -.3, 2.2)]) if d[2] < y < d[3])
            u = u0
            for a, c in [*cuts, (w, w)]:
                if a > u:
                    f.quad(('Concrete', '544d47'), u, a, y-.012, y+.012, .012, b.near)
                u = c
        # Clear green-grey glass, slim mullions, a visible floor line and a few drawn blinds.
        f.quad(('Glass', '62756d'), u0, w, y0, y1)
        n = round((w-u0)/1.42)
        m = (w-u0)/n
        for lo, hi in ((y0, 5.3), (5.3, 7.8), (7.8, y1)):
            for i in range(n):
                s = i/n if f is sur else .1
                tones = ('7f9588', '8da395', '71877b', '97ab9b') if s < .42 else (('748a9c', '8399ab', '6b8193', '8b9aa8') if s < .74 else ('8c8aa8', '9a97b3', '8795ab', 'a7a4bd'))
                if rng.random() < .85:
                    f.quad(('Glass', 'c3ba6e' if f is oeste and i < 2 else rng.choice(tones)), u0+i*m, u0+(i+1)*m, lo, hi, .014, b.near)
        f.quad(('Glass', 'b9c4ba'), u0, w, 6.1, 6.36, .02, b.near)
        for i in range(1, n, 3):
            if rng.random() < .6:
                f.quad(('Glass', 'cfd3cb'), u0+i*m, u0+(i+1)*m, rng.uniform(8, 9.3), y1, .022, b.near)
        montantes(b, f, ('Metal', '2d3433'), u0, w, y0, y1, .03, n, (y0, 5.3, 7.8, y1-.05), .055)
        for k in range(0, n+1, 2):                           # slim glass fins
            u = min(w-.05, u0+k*m)
            f.box(('Metal', 'a9b9b0'), u, u+.04, y0, y1, .09, .3, b.near)
        banda_piedra(b, f, -.36 if f is sur else 0, w+(.36 if f is oeste else 0), y1, top)
    # North of the green glass: dark panes down to the ground, a deep entrance with a pale canopy, dark panes again. Past
    # b = 46 no photo shows the wall, and dark stone is an estimate. The beige band runs over all of it.
    suela, e0, e1 = -.35, q(35), q(25.7)
    oeste.wall(LAJA, 0, vidriera, b.base, y1, [(q(45.5), e0, suela, y1), (e0, e1, suela, y1), (q(25), vidriera, suela, y1)], 0, .4, oscuro)
    for u0, u1, tones in ((q(45.5), e0, ('3a4344', '454f4f', '2f3738', '525b58')), (q(25), vidriera, ('5d6263', '6b6f70', '54595b', '777a79'))):
        n = round((u1-u0)/1.3)
        oeste.quad(('Glass', '30383a'), u0, u1, suela, y1, -.3)
        for lo, hi in ((suela, 2.6), (2.6, 5.4), (5.4, 7.9), (7.9, y1)):
            paños(b.near, oeste, tones, u0, u1, lo, hi, -.285, n, .85)
        montantes(b, oeste, ('Metal', '2a2f30'), u0, u1, suela, y1, -.27, n, (2.6, 5.4, 7.9), .06)
    for u in (q(25.7)+.02, q(25.3)):
        oeste.box(('Concrete', 'b9b3a6'), u, u+.28, suela, y1, -.05, .12, b.mid)
    oeste.recess(oscuro, e0, e1, suela, y1, -3.4, -.4)
    oeste.quad(('Glass', '262b2b'), e0, e1, suela, y1, -3.4)
    for lo, hi, tones in ((suela, 2.7, ('6e6a52', '4c5048', '3a403c')), (2.7, 5.2, ('353c3a', '40473f')), (5.9, 8.4, ('4b524a', '5d5c48', '353c3a')), (8.4, y1, ('2f3533', '3b413d'))):
        paños(b.near, oeste, tones, e0, e1, lo, hi, -3.38, 7, .85)
    montantes(b, oeste, ('Metal', '565a58'), e0, e1, suela, y1, -3.36, 7, (2.7, 5.2, 8.4), .06)
    banda(b.mid, oeste, ('Concrete', '4a4641'), e0, e1, 5.3, 5.8, -3.35, -1, False)    # upper floor with its rail
    oeste.railing(('Metal', 'a5a9a8'), e0+.1, e1-.1, 5.8, 1, -1.1, .6)
    for u in (e0+2.9, e0+6.1):
        oeste.box(('Concrete', '8d8678'), u, u+.45, suela, y1, -1.1, -.65, b.mid, True)
    for u in (e0+1.2, e0+4.4, e0+7.2):
        oeste.box(LUZ, u, u+.9, 5.2, 5.28, -2.4, -2.25, b.near)
    banda(b.core, oeste, ('Concrete', 'c4bcab'), q(38), q(25.5), 5.2, 5.75, .13, 2.3)   # pale canopy
    oeste.box(('Concrete', '9c9484'), q(38), q(25.5), 5.1, 5.2, .13, 2.2, b.near)
    olas(sur, 1.6, W-1, 3.2, 8, .36, 54, TONOS, 9)
    sur.panel(('Metal', 'e9ebea'), 12.2, 20.4, 8.75, 9.85, .52, .16)
    oeste.panel(('Metal', 'e9ebea'), V-15, V-6, 8.75, 9.85, .4, .16)
    for u0, u1, s in ((19.8, 26, .15), (24.5, 33.4, 1.25)):  # wall rails that follow the rising ground
        for k in range(4):
            y = s+.35*k
            sur.box(('Metal', 'a5a9a8'), u0, u1, y, y+.035, .1, .14, b.near, True)
        for i in range(int((u1-u0)/1.5)+1):
            u = u0+i*1.5
            sur.box(('Metal', '8f9493'), u, u+.045, s-.5, s+1.1, .03, .1, b.near, True)
    # Glazed bay, then a tall dark opening and the long white panel.
    lados = [cara(b, (A1, P), (A1, 3.9)), cara(b, (A1, 3.9), (37.7, 3.9)), cara(b, (37.7, 3.9), (37.7, 7.2))]
    for f in lados:
        w = f.width
        f.quad(LAJA, 0, w, b.base, 1.7)
        f.quad(('Glass', '64776d'), 0, w, 1.7, y1)
        n = max(2, round(w/1.15))
        for lo, hi in ((1.7, 4.4), (4.4, 7.1), (7.1, y1)):
            paños(b.near, f, ('8fa89a', 'a4b8a6', '7d968a', 'b7c6b2', 'c9cfae'), 0, w, lo, hi, .014, n, .85)
        montantes(b, f, ('Metal', '3a4340'), 0, w, 1.7, y1, .03, n, (1.7, 4.4, 7.1, y1-.05), .055)
        banda_piedra(b, f, -.36 if f is lados[1] else 0, w+(.36 if f is not lados[2] else 0), y1, top)
    olas(lados[1], .2, 4.9, 3.1, 4.3, .1, 7, TONOS, 3)   # small band on the bay
    hueco = cara(b, (37.7, 7.2), (41.9, 7.2))
    hueco.wall(PIEDRA, 0, 4.2, b.base, 9.8, [(.5, 4.2, 1.9, 9.6)], 0, 1.3, ('Metal', '33302d'))
    hueco.quad(('Metal', '4b443d'), .5, 4.2, 1.9, 9.6, -1.3)
    for u in (1.4, 2.35, 3.3):
        hueco.box(('Metal', '2f2b28'), u, u+.05, 1.9, 9.6, -1.3, -1.25, b.near)
    for y in (4.2, 6.9):
        hueco.box(('Metal', '2f2b28'), .5, 4.2, y, y+.05, -1.3, -1.26, b.near)
    blanco = cara(b, (41.9, 7.2), (58.4, 7.2))
    blanco.quad(LAJA, 0, 16.5, b.base, 2.2)
    blanco.quad(BLANCA, 0, 16.5, 2.2, 9.8)
    for i in range(1, 14):
        blanco.quad(('Concrete', 'd3d2cb'), i*1.18-.01, i*1.18+.01, 2.2, 9.8, .012, b.near)
    for y in (4.1, 6, 7.9):
        blanco.quad(('Concrete', 'd3d2cb'), 0, 16.5, y-.01, y+.01, .014, b.near)
    for f, w in ((hueco, 4.2), (blanco, 16.5)):
        banda_piedra(b, f, 0, w, 9.8, top, .4, f is blanco)
    # Small steel canopy with open slats over the dark opening.
    vuelo = cara(b, (35.6, 6.8), (43.2, 6.8))
    for u0, u1, d0, d1 in ((0, 7.6, 3, 3.15), (0, .14, 0, 3), (7.46, 7.6, 0, 3)):
        vuelo.box(ACERO, u0, u1, 10.5, 10.9, d0, d1, b.mid, True)
    for i in range(12):
        vuelo.box(('Metal', '4b4d4e'), .55+i*.58, .62+i*.58, 10.55, 10.82, .02, 3, b.near)
    # Roof of the podium, up to the tall blocks of the mall.
    b._top(TECHO, Polygon([lugar(*p) for p in ((A0, P), (A1, P), (A1, 3.9), (37.7, 3.9), (37.7, 7.2), (58.4, 7.2), (58.4, 8.6), (44.4, 8.6), (44.4, 62.8), (poniente(64), 64))]), PISO+top)
    for f, w in ((sur, W), (oeste, V), *[(g, g.width) for g in lados]):
        f.box(PIEDRA, 0, w, top, top+.5, -.05, .3, b.mid, True)
    f0 = PISO-1.21
    torre = Vela(b, lugar, (1, 39, 6.6, 56), (7, 27.5, 9, 48), (PISO+top, f0+196, f0+203, f0+225, f0+223), banco=True)
    torre.build()
    costado(b, torre)


VERDES = ('2b3632', '33403a', '252e2c', '3d4a43', '45503f')


def vitral(b, f, u0, u1, n, sill, low=True, tinte=None):
    """Glass wall of the north front: tall shop glass, pale green spandrel and the violet ribbon.

    tinte maps a place along the wall to the ribbon tone: navy, violet, then pale lilac.
    """
    sp0, sp1, w = 8.2, 9.4, (u1-u0)/n
    if low:
        f.quad(LAJA, u0, u1, b.base, sill)
    rows = [(sill, 5.3, VERDES), (5.3, sp0, VERDES)] if low else []
    f.quad(('Glass', '26302d'), u0, u1, sill if low else sp0, sp0) if low else None
    f.quad(('Glass', '8fb0a0'), u0, u1, sp0, sp1)
    f.quad(('Glass', '3c3a66'), u0, u1, sp1, CINTA)
    for lo, hi, tones in rows:
        for i in range(n):
            r = rng.random()
            c = rng.choice(('a89a55', '8f8a52', 'b9aa63')) if lo == sill and r < .16 else rng.choice(tones)
            f.quad(('Glass', c), u0+i*w, u0+(i+1)*w, lo, hi, .014, b.near)
    for i in range(n):
        u = u0+(i+.5)*w
        f.quad(('Glass', rng.choice(('9dbdac', 'a9c6b5', '8fb09f', 'b6d0c0'))), u0+i*w, u0+(i+1)*w, sp0, sp1, .014, b.near)
        base = tinte(u) if tinte else '45426f'
        for lo, hi in ((sp1, 11.5), (11.5, CINTA)):
            f.quad(('Glass', shade(base, rng.uniform(.93, 1.07))), u0+i*w, u0+(i+1)*w, lo, hi, .014, b.near)
    rails = (sill, 5.3, sp0, sp1, 11.5, CINTA-.06) if low else (sp0, sp1, 11.5, CINTA-.06)
    montantes(b, f, ('Metal', '6b7b74'), u0, u1, rails[0], CINTA, .03, n, rails, .05)


def mirador(b, f, u0, u1, n):
    """High corner window, set into the ribbed wall."""
    f.quad(('Glass', 'a9bcc0'), u0, u1, 26.2, 31.3, -.35)
    for lo, hi, tones in ((26.2, 28.7, ('a7b5a8', 'b3c0b2', '9dada4')), (28.7, 31.3, ('b9cacd', 'c6d3d4', 'a8bcc2'))):
        paños(b.near, f, tones, u0, u1, lo, hi, -.33, n, .9)
    montantes(b, f, ALUMINIO, u0, u1, 26.2, 31.3, -.31, n, (28.7,), .06)


def frente_norte(b, H):
    """North front: violet ribbon at the corner, display windows, deep entrance, second glass bay, grey garage wall."""
    f = cara(b, NE, NO)
    W, sill = f.width, 2.9
    u = lambda a: (NE[0]-a)*W/(NE[0]-NO[0])
    lob, e1, e2, bahia, calle = u(11.2), u(37.9), u(50.7), u(62.9), suelo(43, 151)+.06
    # Ribbon: navy by the entrance, violet, then lilac; deep violet again at the corner. Dark blocks are reflections.
    gama = ('2b3f7a', '35407c', '4b4288', '7a62ab', 'a085c2', 'b598cc', '9a7cbc', '5d4c9a', '43388a', '3b3275')
    def tinte(v):
        s = (v-e1)/(W-e1)
        k = s*(len(gama)-1)
        color = gama[min(len(gama)-1, max(0, round(k+rng.uniform(-.3, .3))))]
        if any(p < s < q for p, q in ((.08, .13), (.19, .23), (.33, .36), (.47, .49), (.78, .85))):
            return rng.choice(('25242f', '2b2836', '322b38'))
        return color
    vitral(b, f, lob, W-1.7, 16, sill, True, tinte)
    vitral(b, f, W-1.7, W, 2, sill, True, lambda v: 'c0c78c')
    vitral(b, f, e1, lob, 19, sill, False, tinte)
    for lo, hi in ((sill, 8.2),):                            # warm light behind the corner panes
        for v in (lob+3.2, lob+8.9, lob+14.8):
            f.quad(('Glass', 'c2bd86'), v, v+.55, lo+.05, hi, .02, b.near)
    # Display windows: a light pane 2.3 times as wide as high in a deep black frame, over a dark plinth.
    show = [(u(a)-2.05, u(a)+2.05, 2.2, 4.25) for a in (34.1, 27.3, 20.7, 14.1)]
    f.quad(LAJA, e1, lob, b.base, 1.75)
    f.wall(('Metal', 'b2977b'), e1, lob, 1.75, 8.2, show, 0, .25, OSCURO)
    f.box(('Metal', 'c6ab86'), lob-.1, lob+.02, 1.75, 8.2, 0, .1, b.near)
    for h in show:
        f.quad(('Glass', 'cdd9d3'), *h, -.08)
        for a, c, lo, hi in ((h[0]-.35, h[1]+.35, h[3], h[3]+.38), (h[0]-.35, h[1]+.35, h[2]-.35, h[2]), (h[0]-.35, h[0], h[2], h[3]), (h[1], h[1]+.35, h[2], h[3])):
            f.box(OSCURO, a, c, lo, hi, 0, .5, b.mid)
        for a, c, lo, hi in ((h[0], h[1], h[3]-.06, h[3]), (h[0], h[1], h[2], h[2]+.06), (h[0], h[0]+.06, h[2], h[3]), (h[1]-.06, h[1], h[2], h[3])):
            f.box(('Metal', '55585a'), a, c, lo, hi, -.07, -.02, b.near)
    for i in range(1, 11):                                   # upright joints of the tan wall
        v = e1+(lob-e1)*i/11
        if not any(h[0]-.6 < v < h[1]+.6 for h in show):
            f.quad(('Metal', '94795f'), v-.015, v+.015, 1.75, 8.2, .013, b.near)
    # Deep entrance: dark ceiling, glazed back, one dark column and a canopy on deep beams.
    PASO = -3                                                # the walk runs in to a low step (depth within 1 m)
    f.recess(('Metal', '242322'), e2, e1, calle, CINTA, -8.4, PASO), f.recess(('Metal', '242322'), e2, e1, b.base, CINTA, PASO, 0)
    piso = lambda v, d, h=0: f.at(v, calle+.015+h, d)
    fuera = lambda v, d, h=0: f.at(v, min(calle, suelo(*(p+(q-p)*v/W for p, q in zip(NE, NO))))+.015+h, d)
    b.mid.face(('Concrete', 'bba893'), piso(e1, PASO), piso(e1, -8.38), piso(e2, -8.38), piso(e2, PASO))
    for i in range(6):
        v, w = e2+i*(e1-e2)/6, e2+(i+1)*(e1-e2)/6
        b.mid.face(('Concrete', 'bba893'), fuera(w, 0), fuera(w, PASO), fuera(v, PASO), fuera(v, 0))
        b.mid.face(('Concrete', 'a69a88'), fuera(w, PASO, -.05), fuera(v, PASO, -.05), piso(v, PASO), piso(w, PASO))
    for d in (-4.2, -6.3):
        b.near.face(('Concrete', '9d8b78'), piso(e1, d, .012), piso(e1, d-.03, .012), piso(e2, d-.03, .012), piso(e2, d, .012))
    for i in range(1, 6):
        v = e2+i*(e1-e2)/6
        b.near.face(('Concrete', '9d8b78'), piso(v+.03, PASO, .012), piso(v+.03, -8.3, .012), piso(v, -8.3, .012), piso(v, PASO, .012))
    f.quad(('Glass', '20282a'), e2, e1, calle, CINTA, -8.4)
    for lo, hi, tones in ((calle, 3.3, ('34423f', '3e4a42', '2c3837')), (3.3, 6.4, ('2c3837', '3d4a45', '5b5a3e')), (6.4, 8.5, ('27302f', '313c3c')), (8.5, 9.7, ('2b3534', '36413e'))):
        paños(b.near, f, tones, e2, e1, lo, hi, -8.38, 8, .8)
    montantes(b, f, ('Metal', '6a6c69'), e2, e1, calle, 9.7, -8.36, 8, (3.3, 6.4, 8.5), .07)
    for v in (e2+3.9, e2+6.55):                              # handles of the double doors
        for s in (-.12, .1):
            f.box(('Metal', 'd5d7d4'), v+s, v+s+.03, calle+.8, calle+1.6, -8.3, -8.24, b.near)
    for v in (e2+1, e2+5.2, e2+8.4):
        f.box(LUZ, v, v+1.3, 5.6, 5.68, -6.4, -6.3, b.near)
    # The canopy lies level with the violet glass. It fills the recess, stands 2.3 m out (1 m) and runs on before the blue bay.
    c0, c1, VIGA = e2+.02, e1-.05, ('Metal', '4d4843')
    banda(b.core, f, ACERO_G, c0, c1, 9.7, 10.85, -8.3, 2.3)
    banda(b.core, f, ACERO_G, e2-2.5, c0, 9.7, 10.85, .12, 2.3)
    for i in range(5):
        v = e2-2.1+i*(c1-e2+1.5)/4
        f.box(VIGA, v, v+.34, 9.15, 9.7, .14 if v < e2 else -8.2, 2.1, b.mid, True)
        for d in (1.2, -1.5, -4, -6.5):
            if (v > e2 or d > 0) and v+1.2 < c1:
                f.box(LUZ, v+1, v+1.18, 9.62, 9.66, d, d+.18, b.near)
    for i in range(7):
        d = 1.9-i*1.5
        f.box(VIGA, (e2-2.4) if d > .4 else c0+.1, c1-.1, 9.46, 9.7, d, d+.12, b.near, True)
    f.box(('Concrete', 'b8b0a4'), e2+6.7, e2+7.4, calle-.7, 9.15, -1.2, -.5, b.mid, True)
    lado = Front(b.core, b.near, f.at(e2, 0, -8.4)[:2], f.at(e2, 0, 0)[:2], b.floor)    # the blue bay returns into the recess
    for lo, hi, tones in ((calle+.02, 3.2, ('a48f62', '9a865a')), (3.2, 5.8, ('5f7f73', '6b8c7e')), (5.8, 8.2, ('66877a', '587a6e')), (8.2, 9.7, ('4f6d66', '5b7a72'))):
        paños(b.near, lado, tones, 0, 8.4, lo, hi, .03, 7, 1)
    montantes(b, lado, ('Metal', '3a4440'), 0, 8.4, calle+.02, 9.7, .045, 7, (3.2, 5.8, 8.2), .05)
    # Second bay: blue top, pale spandrel, clear green panes, papered panes below. Thirteen panes
    # show in one photo and its left end lies at a = 62 to 63 from two.
    n = 13
    f.quad(LAJA, bahia, e2, b.base, calle+.02)
    f.quad(('Glass', '55706a'), bahia, e2, calle+.02, CINTA)
    for lo, hi, tones in ((calle+.02, 3.2, ('a48f62', '9a865a', 'ae9a6c')), (3.2, 5.8, ('7fa597', '8fb3a2', '6f968a')), (5.8, 8.2, ('8cb3a4', '9cc0ae', '7ea596')),
                          (8.2, 9.4, ('9cc2b4', 'aacdbd')), (9.4, 11.5, ('5f8fc0', '4f7fb4', '6f9cc6')), (11.5, CINTA, ('5582b8', '4a76ad', '6a98c8'))):
        paños(b.near, f, tones, bahia, e2, lo, hi, .014, n, 1)
    montantes(b, f, ('Metal', '44504c'), bahia, e2, calle+.02, CINTA, .03, n, (calle+.02, 3.2, 5.8, 8.2, 9.4, 11.5, CINTA-.06), .05)
    f.box(('Metal', 'b59a76'), bahia-.12, bahia, calle, CINTA, 0, .1, b.near)
    # Grey wall: garage, service doors, loading canopy behind a low pale wall.
    GT = 12.3                                                # the grey field stops short of the bay
    f.quad(TEJA, 0, bahia, GT, CINTA)
    nervios(f, CLARO, 0, bahia, GT, CINTA, 1.3)
    gar, carga = (u(81.8), u(74)), (u(97.4), u(92))
    gf, cf = suelo(78, 152.4)+.03, suelo(94, 153)+.03
    puertas = [(u(a)-.55*k, u(a)+.55*k, suelo(a, 152.6)+.05, suelo(a, 152.6)+2.55) for a, k in ((64.5, 2.1), (67.2, 1), (72.6, 1.9), (83.7, 2.1), (89.3, 1))]
    persiana = [(u(a)-w/2, u(a)+w/2, suelo(a, 153.6)+.35, suelo(a, 153.6)+.35+h) for a, w, h in ((111.5, 4.6, 3.4), (126.5, 3.6, 3.2))]
    f.wall(GRISM, 0, bahia, b.base, GT, [(*gar, gf, gf+4), (*carga, cf, cf+4.9), *persiana], 0, .6, OSCURO)
    chapa(f, ('928c82', '928c82'), 0, bahia, .9, GT, 2.4, 4.3, [(*gar, gf-1, gf+4), (*carga, cf-1, cf+4.9), *puertas, *persiana], False)
    for i in range(1, int(bahia/2.4)):
        v = i*bahia/round(bahia/2.4)
        if not any(h[0]-.1 < v < h[1]+.1 for h in (gar, carga, *persiana, *puertas)):
            f.quad(('Metal', '55585b'), v-.018, v+.018, b.base, GT, .02, b.near)
    for h in persiana:
        f.shutter(*h, 0, .5, ('Metal', '8a8f92'))
        f.box(('Concrete', 'a8a59c'), h[0]-.4, h[1]+.4, b.base, h[2], .0, 1.1, b.mid)
    for a, c, lo, hi in puertas:
        f.box(('Metal', '85898b'), a, c, lo, hi, .0, .06, b.near)
        for v in (a, c-.05):
            f.box(('Metal', '5a5d60'), v, v+.05, lo, hi, .06, .09, b.near)
        f.box(('Metal', '5a5d60'), a, c, hi-.05, hi, .06, .09, b.near)
        f.box(('Metal', 'd0d2d0'), c-.25, c-.13, lo+1, lo+1.04, .06, .14, b.near)
        if c-a > 1.5:
            f.box(('Metal', '4d5053'), (a+c)/2-.015, (a+c)/2+.015, lo, hi, .06, .075, b.near)
    f.recess(('Concrete', '3a3a3b'), *gar, gf, gf+4, -11, -.6)
    f.quad(('Concrete', '18191a'), *gar, gf, gf+4, -11)
    for v in gar:                                            # white jambs and a low header bar
        f.box(('Concrete', 'dcddd9'), v-.18, v+.18, gf, gf+4, -.6, .3, b.mid)
    for y in (gf+3.3, gf+3.55):
        f.box(('Metal', 'd5d7d4'), gar[0]+.2, gar[1]-.2, y, y+.07, -.3, -.22, b.near)
    for v in (gar[0]+.9, gar[1]-3.3):
        f.panel(('Metal', 'e3e5e2'), v, v+2.4, gf+2.65, gf+3.45, -.2, .05)
    for v in (gar[0]+1.6, gar[0]+4.9):
        f.box(LUZ, v, v+1.2, gf+3.9, gf+3.95, -5, -4.8, b.near)
    f.quad(('Concrete', '1e1f20'), *carga, cf, cf+4.9, -.6)
    q0, q1 = u(98), u(91.2)
    banda(b.core, f, ('Metal', 'a3947d'), q0, q1, cf+5, cf+6, .01, 3.4)
    for v in (q0+1.2, q0+3.3, q1-1.4):
        f.box(('Metal', '6d6558'), v, v+.25, cf+4.75, cf+5, .01, 3.2, b.near)
    f.box(('Concrete', 'd6d4cc'), q0-.3, q1+.1, b.base, cf+2.75, 3.5, 3.7, b.mid, True)
    f.box(('Concrete', 'd6d4cc'), q1-.1, q1+.1, b.base, cf+2.75, .01, 3.5, b.mid, True)
    for i in range(1, 6):
        v = q0-.3+i*(q1-q0+.3)/6
        f.quad(('Concrete', 'b9b7ae'), v-.015, v+.015, b.base, cf+2.75, 3.713, b.near)
    # Ribbed beige wall above, with a greyer field and a narrow slot.
    gris = (u(112), u(75), 20.9, 31.7)
    paso = u(QUIEBRE)
    f.wall(TEJA, 0, paso, CINTA, H, [(u(87.3), u(86.7), 27, 31)], 0, .35, OSCURO)
    f.wall(TEJA, paso, W, CINTA, BAJO, [(u(4.7), W, 26.2, 31.3)], 0, .35, OSCURO)
    f.quad(OSCURO, u(87.3), u(86.7), 27, 31, -.35)
    mirador(b, f, u(4.7), W, 12)
    chapa(f, ('c6b49b', 'c6b49b'), 0, paso, CINTA, H, 1.3, 3.55, [gris])
    chapa(f, ('c6b49b', 'c6b49b'), paso, W, CINTA, BAJO, 1.3, 3.55, [(u(4.7), W, 26.2, 31.3)])
    chapa(f, ('a39a8c', 'a39a8c'), *gris, 1.3, 3.6, [(u(87.3), u(86.7), 27, 31)])
    f.panel(('Metal', 'cfd2d0'), u(18), u(12), 28.3, 30.3, .09, .15)


def frente_oeste(b):
    """Side street: the corner glass returns, then a pale pier, open parking bays with slabs, low pale walls."""
    f = cara(b, NO, (poniente(64), 64))
    W = f.width
    u = lambda q: (NO[1]-q)*W/84
    g0, g1, g2, o1 = u(139.2), u(130.3), u(104), u(70)
    bays = [(g1, u(117.6), 2.6, 8.5), (u(116.2), g2, 2.6, 8.5), (g1, u(117.6), 9.3, 13.2), (u(116.2), g2, 9.3, 13.2)]
    vitral(b, f, 0, 1.7, 1, 2.9, True, lambda v: 'c0c78c')
    vitral(b, f, 1.7, g0, 5, 2.9, True, lambda v: rng.choice(('3a3350', '4a3f6e', '2c2a3c', '5f4f8a')))
    f.wall(('Metal', 'aaa298'), g0, g2, b.base, CINTA, bays, 0, .5, ('Concrete', 'b0aa9c'))
    f.quad(('Metal', '9d968c'), g0, g0+.05, 1, CINTA, .013, b.near)
    f.box(('Metal', '85837f'), g0+2, g0+4.2, 4.2, 7.4, 0, .05, b.near)
    for k in range(7):
        f.box(('Metal', '6f6d6a'), g0+2.1, g0+4.1, 4.4+k*.42, 4.5+k*.42, .05, .08, b.near)
    f.quad(('Concrete', '232324'), g1, g2, 2.6, 13.2, -8.5)
    for y0, y1 in ((8.5, 9.3), (2.3, 2.6)):
        banda(b.core, f, ('Concrete', '6d6960'), g1, g2, y0, y1, -8.5, -.02, False)
    banda(b.mid, f, ('Concrete', 'bdb5a5'), g1+.6, g2+1, 8.6, 9.25, .01, 2.6)
    for v in (g1+4, g1+8.4, u(116.9)+4.2, u(116.9)+8.4):
        f.box(('Concrete', 'b7ad98'), v, v+.55, 2.6, 13.2, -3, -2.4, b.mid, True)
    for a, c, hi in ((g1-.2, g1+7.2, 5.3), (u(115.9), u(107), 5.1)):   # low pale walls
        f.box(('Concrete', 'd5cfbd'), a, c, b.base, hi, .3, .5, b.mid, True)
        for i in range(1, int((c-a)/1.4)+1):
            f.quad(('Concrete', 'bbb5a4'), a+i*1.4-.012, a+i*1.4+.012, b.base, hi, .512, b.near)
    f.railing(('Metal', '9a9d9c'), g1+7.4, u(116.2), 2.6, 1, .1, .5)
    f.wall(GRISM, g2, o1+2, b.base, CINTA, [(u(95.5), o1, 2.8, 12.8)], 0, .3, OSCURO)
    f.quad(('Glass', '242b2d'), u(95.5), o1, 2.8, 12.8, -.3)
    for lo, hi in ((2.8, 5.6), (5.6, 9.2), (9.2, 12.8)):
        paños(b.near, f, ('2f3a3c', '37454a', '283133', '41525a'), u(95.5), o1, lo, hi, -.285, 12, .8)
    montantes(b, f, ('Metal', '4b5253'), u(95.5), o1, 2.8, 12.8, -.27, 12, (5.6, 9.2), .06)
    for i in range(1, 4):
        f.quad(('Metal', '55585b'), g2+i*2.1, g2+i*2.1+.03, b.base, CINTA, .013, b.near)
    f.quad(TEJA, o1+2, W, b.base, CINTA)
    f.wall(TEJA, 0, u(90), CINTA, BAJO, [(0, u(138.2), 26.2, 31.3)], 0, .35, OSCURO)
    f.quad(TEJA, u(90), u(70), CINTA, MEDIO)
    mirador(b, f, 0, u(138.2), 6)
    chapa(f, ('c6b49b', 'c6b49b'), 0, u(90), CINTA, BAJO, 1.3, 3.55, [(0, u(138.2), 26.2, 31.3)])
    chapa(f, ('c6b49b', 'c6b49b'), u(90), u(70), CINTA, MEDIO, 1.3, 3.55)


def frente_este(b, H):
    """East wall: open concrete parking frame, two block bays, then grey panels in three tones on a pale base."""
    f = cara(b, SE, NE)
    W, park, block = f.width, 21.5, 33.5
    HORMIGON, BLOQUE = ('Concrete', '9b988f'), ('Concrete', '87857e')
    back, viga, peto = ('Concrete', '3c3a36'), 7.4, 10       # one tall opening, a deck with its parapet, one more opening
    f.quad(('Concrete', '151617'), .5, park, b.base, CINTA, -9)
    banda(b.core, f, back, .5, park, viga, viga+.9, -9, -.05, False)
    f.box(HORMIGON, 0, park, viga, viga+.65, -.05, .08, b.mid)
    f.box(('Concrete', 'a39f95'), 0, park, viga+.65, peto, -.2, 0, b.mid, True)
    banda(b.core, f, back, .5, park, CINTA-.5, CINTA-.05, -9, -.05, False)
    for i in range(1, 9):                                    # formwork joints of the parapet
        f.quad(('Concrete', '86827a'), i*2.4-.012, i*2.4+.012, viga+.65, peto, .012, b.near)
    for v in (0, 9.3, park-.8):
        f.box(HORMIGON, v, v+.8, b.base, CINTA, -.8, .2, b.mid, True)
        f.box(back, max(v, .6), max(v, .6)+.6, b.base, CINTA, -6, -5.4, b.near, True)
    for (u0, h0), (u1, h1) in (((.8, 10.6), (9.3, 11.5)), ((10.1, 11.6), (park-.8, 12.9))):    # beam of the ramp inside the upper opening
        for lo, hi, d in ((0, .75, -.5),):
            b.mid.face(HORMIGON, f.at(u0, h0+lo, d), f.at(u1, h1+lo, d), f.at(u1, h1+hi, d), f.at(u0, h0+hi, d))
            b.mid.face(back, f.at(u0, h0, d-1.5), f.at(u1, h1, d-1.5), f.at(u1, h1, d), f.at(u0, h0, d))
    b.core.face(back, f.at(.5, b.base, -9), f.at(.5, b.base, 0), f.at(.5, CINTA, 0), f.at(.5, CINTA, -9))
    b.core.face(back, f.at(park, b.base, 0), f.at(park, b.base, -9), f.at(park, CINTA, -9), f.at(park, CINTA, 0))
    pie = suelo(157, 70)
    for i in range(int(park/.5)):                            # corrugated hoarding
        f.quad(('Metal', ('8f979c', '7f888d', '99a0a3')[i*7 % 3]), i*.5, i*.5+.5, b.base, pie+2.5, .5+.03*(i % 2), b.near)
    f.box(('Metal', '6c7376'), 0, park, pie+2.5, pie+2.56, .47, .56, b.near, True)
    f.quad(BLOQUE, park, block, b.base, 10.4, -.35)
    for i in range(1, 30):                                   # block courses, half of them staggered
        y = b.base+.4+i*.42
        if y < 10.3:
            f.quad(('Concrete', '75736c'), park, block, y, y+.02, -.335, b.near)
            for k in range(13):
                v = park+.3+k*.95+(i % 2)*.47
                if v < block:
                    f.quad(('Concrete', '75736c'), v, v+.02, y, y+.42, -.334, b.near)
    for v in (park, (park+block)/2-.3, block-.6):
        f.box(HORMIGON, v, v+.6, b.base, 10.4, -.35, .06, b.mid)
    for v in (4.2, 9.8):
        f.box(HORMIGON, park, block, v, v+.4, -.35, -.08, b.mid)
    for i in range(9):                                       # bare brackets left for the missing panels
        v = park+.9+i*(block-park-1.8)/8
        f.box(('Metal', 'b4b8ba'), v, v+.07, 7.4, 10.3, -.3, -.02, b.near)
    for i in range(24):                                      # crumbling concrete ledge at its foot
        v, d = park+i*.5, .44+.05*rng.random()
        y = suelo(*(p+(q-p)*v/W for p, q in zip(SE, NE)))
        f.box(('Concrete', rng.choice(('8f8b80', '86827a', '99958a'))), v, v+.5, y-.6, y+.44+.07*rng.random(), -.35, d, b.near, True)
    f.box(HORMIGON, block-.5, block+.15, b.base, y+.8, 0, .62, b.near, True)
    f.quad(GRISM, park, block, 10.4, CINTA)
    b.core.face(GRISM, *[f.at(v, 10.4, d) for v, d in ((park, 0), (block, 0), (block, -.35), (park, -.35))][::-1])
    pale, v0 = pie+1.6, 44                             # one bare concrete patch with a barred opening
    f.wall(GRISM, block, W, b.base, CINTA, [(v0, v0+1.9, pale, pale+3.6)], 0, .12, HORMIGON)
    f.quad(HORMIGON, v0, v0+1.9, pale, pale+3.6, -.12)
    f.quad(('Concrete', '1f2021'), v0+.25, v0+1.65, pale+1, pale+2.9, -.1, b.near)
    for i in range(6):
        f.box(('Metal', '5d4c40'), v0+.3+i*.25, v0+.33+i*.25, pale+1, pale+2.9, -.09, -.06, b.near)
    f.box(('Concrete', 'b9bdc1'), block, W, b.base, pale, 0, .14, b.mid)
    chapa(f, ('8b8a88', '7d7d7c', '9a9a98', 'a9aaa8', '747473'), block, W, pale, CINTA, 1.6, 3.9, [(v0, v0+1.9, pale, pale+3.6)], False)
    for i in range(1, int((W-block)/1.6)+1):
        v = block+i*(W-block)/round((W-block)/1.6)
        if not v0-.1 < v < v0+2:
            f.quad(('Metal', '4f5255'), v-.018, v+.018, pale, CINTA, .02, b.near)
    f.quad(TEJA, 0, W, CINTA, H)
    chapa_lisa(f, 0, W, CINTA, H)


def plaza_soho():
    """Mall: ribbed metal walls, stepped front terraces, and the two towers that stand on it."""
    b = Cuerpo('w521926466', 'Centro comercial y torres', [33], TEJA, sink=.6)
    b.done.update(range(len(b.edges)))
    b.floor, H = PISO, ALTO
    b.base = min(suelo(*p) for p in (NO, NE, SE, RINCON, (114.5, 30)))-.7
    frente_norte(b, H)
    frente_oeste(b)
    frente_este(b, H)
    # South side over the neighbour: grey to the height of the ribbon, beige above, one dark opening by the corner.
    f = cara(b, RINCON, SE)
    W, hole = f.width, (6.5, 14, 10.2, 12.9)
    f.wall(GRISM, 0, W, b.base, CINTA, [hole], 0, .5, OSCURO)
    f.quad(OSCURO, *hole, -.5)
    chapa(f, ('8a867e', '8a867e'), 0, W, 1, CINTA, 2.4, 4.2, [hole], False)
    f.quad(TEJA, 0, W, CINTA, H)
    chapa_lisa(f, 0, W, CINTA, H)
    k = 64-3*(QUIEBRE-poniente(64))/(RINCON[0]-poniente(64))
    f = cara(b, (QUIEBRE, k), RINCON)
    f.quad(TEJA, 0, f.width, PODIO-.2, H)
    nervios(f, CLARO, 0, f.width, PODIO, H, 2.1)
    f = cara(b, (poniente(64), 64), (QUIEBRE, k))
    f.quad(TEJA, 0, f.width, PODIO-.2, CINTA)
    fila = 148+(QUIEBRE-NO[0])*(NE[1]-NO[1])/(NE[0]-NO[0])
    for q0, q1, lo in ((fila, 90, BAJO), (90, 70, MEDIO), (70, k, CINTA)):     # the high block, seen over the lower roofs
        f = cara(b, (QUIEBRE, q0), (QUIEBRE, q1))
        f.quad(TEJA, 0, f.width, lo, H)
        nervios(f, CLARO, 0, f.width, lo, H, 1.3)
    for q, lo, hi in ((90, MEDIO, BAJO), (70, CINTA, MEDIO)):                  # two drops toward the bank
        f = cara(b, (poniente(q), q), (QUIEBRE, q))
        f.quad(TEJA, 0, f.width, lo, hi)
        nervios(f, CLARO, 0, f.width, lo, hi, 1.3)
    for alto, hi in (([(QUIEBRE, fila), NE, SE, RINCON, (QUIEBRE, k)], H), ([NO, (QUIEBRE, fila), (QUIEBRE, 90), (poniente(90), 90)], BAJO),
                     ([(poniente(90), 90), (QUIEBRE, 90), (QUIEBRE, 70), (poniente(70), 70)], MEDIO), ([(poniente(70), 70), (QUIEBRE, 70), (QUIEBRE, k), (poniente(64), 64)], CINTA)):
        b._top(TECHO, Polygon([lugar(*p) for p in alto]), PISO+hi)
        for p, q in zip(alto, alto[1:]+alto[:1]):
            if hi != CINTA and (hi == H or (p[0] != q[0] and not (hi == MEDIO and p[1] == q[1] == 90))):
                g = cara(b, q, p)
                g.box(CLARO, 0, g.width, hi, hi+.9, -.35, .06, b.mid, True)
    for i in range(34):                                      # roof plant, estimated
        a, q, H = (rng.uniform(-3, 44), rng.uniform(72, 86), MEDIO) if i % 4 == 0 else (rng.choice((rng.uniform(53, 65), rng.uniform(130, 146))), rng.uniform(70, 142), ALTO)
        long, deep, tall = rng.uniform(1.6, 3.8), rng.uniform(1.2, 2.2), rng.uniform(1, 2)
        cubo(b.near, ('Metal', rng.choice(('b7bab6', 'a3a7a5', 'c6c8c3'))), a, a+long, q, q+deep, PISO+H+.25, PISO+H+tall)
        cubo(b.near, ('Metal', '55595a'), a+.25, a+long-.25, q+.25, q+deep-.25, PISO+H+tall, PISO+H+tall+.06, False)
    cubo(b.mid, ('Concrete', 'a49e93'), 126, 138, 104, 112, PISO+ALTO, PISO+ALTO+3.4, False)
    frente_soho(b)
    # Towers. Their shafts are not mapped: both are fitted from sight lines and kept inside the mall.
    f0, y = PISO+ALTO, PISO
    Vela(b, lugar, (-2, 36, 96.5, 148.5), (3, 23, 100.5, 138.5), (PISO+BAJO, y+131, y+138, y+155, y+153), espejo=True).build(24)
    girada = lambda u, v: lugar(126-v, 101-u)                # the eastern tower is turned a quarter and mirrored
    Vela(b, girada, (0, 38.5, -1, 50), (4, 24, 2, 44), (f0, y+114, y+119, y+125, y+124), tono=('316680', '6596a6')).build(22)
    # Bare frame for a roof sign, left empty.
    for i in range(9):
        p = girada(6+i*1.6, 9)
        b.near.post(('Metal', '8a6a5c'), p, p, y+116, y+127, .1, .1, 4, False)
    for k in range(5):
        p, q = girada(6, 9), girada(18.8, 9)
        b.near.tube(('Metal', '8a6a5c'), [(*p, y+119+k*2), (*q, y+119+k*2)], .09, 4)


def frente_soho(b):
    """Front on Calle 50: pale tall block, white-posted glass, entrance court, shops, planted slab, fascia, pergola."""
    S, V = 30.6, 27.6
    # Tall ribbed block over the white panel.
    f, lado, otro = cara(b, (44.4, 8.6), (57, 8.6)), cara(b, (57, 8.6), (57, 14.1)), cara(b, (44.4, 62), (44.4, 8.6))
    for g, lo in ((f, PODIO-.1), (lado, PODIO-.1), (otro, PODIO-.1)):
        g.quad(TEJA, 0, g.width, lo, S)
        chapa(g, ('cab89f', 'cab89f'), 0, g.width, PODIO, S, 1.2, 4.6, (), g is not otro)
        g.box(CLARO, 0, g.width, S, S+.5, -.3, .05, b.mid, True)
    f.panel(('Metal', 'c9c6bc'), 2.4, 6.2, 16.2, 19.3, .08, .14)
    # Glass between white posts.
    f = cara(b, (57, 12), (74.5, 12))
    f.quad(('Glass', '8aa29b'), 0, 17.5, 9.1, V)
    for k in range(6):
        for i in range(12):
            lo, hi = 9.1+k*(V-9.1)/6, 9.1+(k+1)*(V-9.1)/6
            sheet = i > 4
            f.quad(('Glass', rng.choice(('dfe3de', 'd5dad5', 'e6e8e3') if sheet else ('93aaa3', '9db3aa', '859d96', 'a7bab1'))), i*17.5/12, (i+1)*17.5/12, lo, hi, .014, b.near)
    montantes(b, f, ('Metal', '5d6b67'), 0, 17.5, 9.1, V, .02, 12, [9.1+k*(V-9.1)/6 for k in range(1, 6)], .05)
    for v in (.2, 4.5, 14.8):
        f.box(('Metal', 'eceeec'), v-.15, v+.15, 9.1, V+.3, .05, .45, b.mid, True)
    f.box(('Metal', 'eceeec'), 0, 17.5, V-.05, V+.3, -.1, .45, b.mid, True)
    b._top(TECHO, Polygon([lugar(*p) for p in ((44.4, 14.1), (57, 14.1), (57, 12), (90.9, 12.5), (90.9, 62), (44.4, 63))]), PISO+V)
    b._top(TECHO, Polygon([lugar(*p) for p in ((44.4, 8.6), (57, 8.6), (57, 14.1), (44.4, 14.1))]), PISO+S)
    cara(b, (57, 14.1), (44.4, 14.1)).quad(TEJA, 0, 12.6, V, S)
    # Entrance court: dark ceiling, glazed back with doors, white wall at the left, shop end at the right.
    suelo_, cielo = 2.12, 9.1
    f = cara(b, (58.4, 16.4), (74.4, 16.4))
    f.quad(('Glass', '20282a'), 0, 16, suelo_, cielo)
    for lo, hi, tones in ((suelo_, 4.6, ('3c4a4d', '2f3c40', '4a5a5c', '55604f')), (4.6, 6.9, ('2d383b', '3a464a', '59604a')), (6.9, cielo, ('262f31', '303b3e'))):
        paños(b.near, f, tones, 0, 16, lo, hi, .014, 10, .85)
    montantes(b, f, ('Metal', '77736a'), 0, 16, suelo_, cielo, .03, 10, (4.6, 6.9), .08)
    for v in (4.8, 9.6):                                     # two double doors with steel handles
        f.box(('Metal', 'a8a59c'), v-1.65, v-1.55, suelo_, 4.65, .03, .16, b.near)
        f.box(('Metal', 'a8a59c'), v+1.55, v+1.65, suelo_, 4.65, .03, .16, b.near)
        f.box(('Metal', 'a8a59c'), v-1.65, v+1.65, 4.6, 4.72, .03, .16, b.near)
        for s in (-.14, .1):
            f.box(('Metal', 'dcdedb'), v+s, v+s+.035, suelo_+.7, suelo_+1.75, .1, .16, b.near)
    for v in (1.5, 7, 12):
        f.box(LUZ, v, v+1.8, 5.9, 5.98, .2, .26, b.near)
    f = cara(b, (58.4, 7.2), (58.4, 16.4))
    f.quad(BLANCA, 0, 9.2, 1.2, cielo)
    for i in range(1, 8):
        f.quad(('Concrete', 'cfcec7'), i*1.15-.01, i*1.15+.01, suelo_, cielo, .012, b.near)
    f = cara(b, (74.4, 16.4), (74.4, 8.36))
    f.quad(TEJA, 0, 8.04, 1.2, cielo)
    f.box(('Metal', '55524c'), 2.2, 4.4, 2.6, 6.4, 0, .08, b.near)
    f.quad(('Glass', 'a07a45'), 2.35, 4.25, 2.75, 6.25, .095, b.near)
    b.core.face(('Metal', '33312f'), *[(*lugar(*p), PISO+cielo) for p in ((58.4, 7.2), (74.4, 7.2), (74.4, 16.4), (58.4, 16.4))])
    b.core.face(('Metal', '33312f'), *[(*lugar(*p), PISO+cielo) for p in ((58.4, 16.4), (74.4, 16.4), (74.4, 7.2), (58.4, 7.2))])
    marquesina(b)
    tiendas(b)
    terrazas(b, S, V)
    patio(b)


def marquesina(b):
    """Long steel canopy of the entrance: front fascia, deep beams toward Calle 50, pale panes between them."""
    a0, a1, q0, q1, lo, hi = 57.4, 73.6, -6.1, 11.9, 8.4, 9.4
    prisma(b.core, ACERO_G, [(a0, q0), (a1, q0), (a1, q0+.35), (a0, q0+.35)], lo, hi, True, True)
    for a in (a0, a1-.3):
        prisma(b.mid, ACERO_G, [(a, q0+.35), (a+.3, q0+.35), (a+.3, q1), (a, q1)], lo, hi, True, True)
    prisma(b.core, ('Glass', 'aeb5ad'), [(a0+.3, q0+.35), (a1-.3, q0+.35), (a1-.3, q1), (a0+.3, q1)], hi-.16, hi-.1, True, True)
    n = 7
    for i in range(n):                                       # beams get deeper toward the building
        a = a0+.9+i*(a1-a0-2.1)/(n-1)
        prisma(b.mid, ACERO, [(a, q0+.35), (a+.3, q0+.35), (a+.3, q1), (a, q1)], lambda _, q: lo-.05-.55*(q-q0)/(q1-q0), hi-.18, False, True)
    for k in range(3):
        q = q0+4.4+k*4.6
        prisma(b.near, ('Metal', '4a4d4e'), [(a0+.3, q), (a1-.3, q), (a1-.3, q+.14), (a0+.3, q+.14)], hi-.5, hi-.17, False, True)
    for i in range(n-1):
        a = a0+2.1+i*(a1-a0-2.1)/(n-1)
        for q in (-3, 3.9):
            prisma(b.near, LUZ, [(a, q), (a+.22, q), (a+.22, q+.22), (a, q+.22)], hi-.56, hi-.5, False, True)
    g = cara(b, (a0, q0), (a1, q0))
    for i in range(1, 7):
        g.quad(('Metal', '77726b'), i*2.3, i*2.3+.03, lo+.03, hi-.03, .012, b.near)
    g.panel(('Metal', 'b4b0a6'), 11.4, 15, lo+.2, hi-.15, .01, .07)
    for a, q in ((61.3, .2), (69.6, .2), (61.3, 8.3), (69.6, 8.3)):
        for s in (-.28, .1):                                 # paired steel columns on a plate
            prisma(b.mid, ACERO, [(a+s, q-.16), (a+s+.18, q-.16), (a+s+.18, q+.16), (a+s, q+.16)], 1.4, lo-.2)
        prisma(b.near, ('Metal', '55585a'), [(a-.45, q-.35), (a+.45, q-.35), (a+.45, q+.35), (a-.45, q+.35)], 1.4, 1.85)


def tiendas(b):
    """Shop wing: woven brown wall in a white frame, dark reflecting glass, raised walk with a rail."""
    f = cara(b, (74.4, 8.36), (116.2, 9.78))
    W, F, T = f.width, 2.6, 10.95
    marco = (0, 24.4, F, 10.2)
    f.quad(LAJA, 0, W, -1.5, F)
    f.wall(BLANCA, 0, 24.4, F, 10.3, [(.65, 23.75, F+.12, 9.9)], 0, .32)
    f.quad(OSCURO, 0, 24.4, 10.3, T)
    huecos = [(2.9, 6.9, F+.12, 6.2), (14.6, 20.2, F+.12, 6.2)]
    f.wall(('Concrete', '6a4230'), .65, 23.75, F+.12, 9.9, huecos, -.32, .5, ('Metal', '3b2a22'))
    paso = .44                                               # neutral basket weave in raised strips
    nu, ny = round(23.1/paso), round(7.18/paso)
    for i in range(nu):
        for j in range(ny):
            a, lo = .65+i*23.1/nu, F+.12+j*7.18/ny
            c, hi = a+23.1/nu, lo+7.18/ny
            if any(a < h[1]+.3 and c > h[0]-.3 and lo < h[3]+.3 and hi > h[2]-.3 for h in huecos):
                continue
            tone = rng.choice(('7c4d38', '6f4431', '875843', '764835'))
            strips = [(a+.03, c-.03, lo+k*(hi-lo)/3+.02, lo+(k+1)*(hi-lo)/3-.02) for k in range(3)] if (i+j) % 2 else [(a+k*(c-a)/3+.02, a+(k+1)*(c-a)/3-.02, lo+.03, hi-.03) for k in range(3)]
            for k, s in enumerate(strips):
                f.quad(('Concrete', shade(tone, 1+.08*(k-1))), *s, -.32+(.035 if (i+j) % 2 else .02), b.near)
    for h in huecos:
        f.quad(('Glass', '4b4338'), *h, -.82)
        n = 1 if h[1]-h[0] < 4.5 else 3
        for i in range(n):
            w = (h[1]-h[0])/n
            f.quad(('Glass', ('8f7740', '5b6a6c', '7a5f45')[i]), h[0]+i*w, h[0]+(i+1)*w, h[2], h[3], -.805, b.near)
            if i:
                f.box(('Metal', '2f2c2a'), h[0]+i*w-.04, h[0]+i*w+.04, h[2], h[3], -.8, -.72, b.near)
        f.box(('Metal', '2b2826'), h[0], h[1], h[3]-.75, h[3]-.55, -.8, -.7, b.near)
        for a, c, lo, hi in ((h[0]-.28, h[0], h[2], h[3]+.28), (h[1], h[1]+.28, h[2], h[3]+.28), (h[0], h[1], h[3], h[3]+.28)):
            f.box(BLANCA, a, c, lo, hi, -.32, .05, b.mid, True)
    for s in (-.1, .07):
        f.box(('Metal', 'cfc9b8'), 18.3+s, 18.33+s, F+.9, F+2.2, -.74, -.68, b.near)
    f.panel(('Metal', '6b4636'), 1.8, 9.2, 7.9, 8.7, -.27, .07, ('Metal', '4a2f25'))
    g0 = 24.9                                                # shop glass: dark, with sky and towers in it
    f.quad(BLANCA, 24.4, g0, F, T)
    f.quad(('Glass', '2c3b44'), g0, W, F, T)
    for lo, hi in ((F, 5.3), (5.3, 8.2), (8.2, T)):
        for i in range(11):
            dark = (i in (2, 3, 7) and hi < 11) or (i in (5, 6) and hi < 7)
            f.quad(('Glass', rng.choice(('26323a', '2b3840') if dark else ('456074', '527086', '3c5567', '5e7c92'))), g0+i*(W-g0)/11, g0+(i+1)*(W-g0)/11, lo, hi, .014, b.near)
    montantes(b, f, ('Metal', '23282b'), g0, W, F, T, .03, 11, (F, 5.3, 8.2), .06)
    for v in (g0+5.4, g0+10.2):                              # pale doors
        f.box(('Metal', 'dcdeda'), v, v+1.5, F, F+2.4, .03, .09, b.near)
        f.box(('Metal', '8d9190'), v+1.25, v+1.29, F+.9, F+1.4, .09, .14, b.near)
    f = cara(b, (116.2, 9.78), (116.2, 20))
    f.quad(LAJA, 0, 10.2, -1.5, F)
    f.quad(('Glass', '2c3b44'), 0, 10.2, F, T)
    montantes(b, f, ('Metal', '23282b'), 0, 10.2, F, T, .03, 7, (5.3, 8.2), .06)
    # Raised walk, its dark wall and the rail.
    andén = [(83, 5.4), (117.5, 6.6), (117.5, 9.9), (83, 8.6)]
    alto = lambda a, q: 1.9+(F-.05-1.9)*min(1, max(0, (a-83)/8))
    prisma(b.core, LAJA, [(83, 5.4), (91, 5.68), (91, 8.9), (83, 8.6)], -.5, alto)
    prisma(b.core, LAJA, [(91, 5.68), (117.5, 6.6), (117.5, 9.9), (91, 8.9)], -.5, alto)
    for p, q in (((83, 5.4), (91, 5.68)), ((91, 5.68), (117.5, 6.6))):
        n = max(2, round(dist(p, q)/1.7))
        at = lambda k: (p[0]+(q[0]-p[0])*k/n, p[1]+.12+(q[1]-p[1])*k/n)
        for h, r in ((1.05, .035), (.72, .022), (.4, .022)):
            b.near.tube(('Metal', 'c9cccb'), [(*lugar(*at(k)), PISO+alto(*at(k))+h) for k in (0, n)], r, 5)
        for k in range(n+1):
            x = lugar(*at(k))
            b.near.post(('Metal', 'b9bdbc'), x, x, PISO+alto(*at(k)), PISO+alto(*at(k))+1.05, .025, .025, 5, False)
    prisma(b.core, TECHO, [(74.4, 8.36), (116.2, 9.78), (116.2, 17), (74.4, 17)], T, 12.98)
    prisma(b.mid, ('Concrete', 'e2e1db'), [(116.5, 12), (126.5, 12.3), (126.5, 12.6), (116.5, 12.3)], .2, 5)


def terrazas(b, S, V):
    """Terraces: pale planted slab with a sharp end on steel legs, grey box fascia, ribbed upper box, tilted pergola."""
    LOSA, VISERA = ('Metal', 'a99f90'), ('Metal', '7b7b7b')
    frente = lambda a: 6.95+(a-64.5)*.0159                   # front edge of the slab in plan
    bajo = lambda a, q=0: 10.9+max(0, 69.5-a)*.38+max(0, a-117)*.24
    for p, q in ((64.5, 69.5), (69.5, 117), (117, 124.4)):
        tras = lambda a: 9.2 if a <= 117 else 9.2+(a-117)*.35
        prisma(b.core, LOSA, [(p, frente(p)), (q, frente(q)), (q, max(frente(q)+.6, 14.5 if q > 117 else 9.9)), (p, max(frente(p)+.6, 9.9 if p < 117 else 14.5))], bajo, 13.1, True, True)
    g = cara(b, (64.5, frente(64.5)), (124.4, frente(124.4)))
    for i in range(1, 38):
        u = i*59.9/38
        g.quad(('Metal', '8f8678'), u-.014, u+.014, bajo(64.5+u)+.03, 13.07, .013, b.near)
    g.box(('Metal', 'bdb3a3'), 0, 59.9, 13.1, 13.16, -.1, .05, b.near, True)
    for i in range(13):                                      # soffit lights
        a = 76+i*3.1
        prisma(b.near, LUZ, [(a, 8.05), (a+.24, 8.05), (a+.24, 8.25), (a, 8.25)], 10.85, 10.89, False, True)
    prisma(b.mid, ('Foliage', '35502a'), [(74, 7.9), (116, 8.5), (116, 9.9), (74, 9.3)], 13.1, 13.55)
    for _ in range(760):                                     # loose ferns that hang over the edge
        a = rng.uniform(73.8, 117)
        hoja(b.near, a, rng.uniform(7.4, 9.6)+(a-74)*.014, PISO+13.1+rng.uniform(.15, .95), rng.uniform(.45, .95))
    # Dark level under the fascia.
    f = cara(b, (74.5, 13.5), (115.3, 13.5))
    f.quad(('Glass', '1d2426'), 0, 40.8, 12.98, 17.4)
    paños(b.near, f, ('2a3436', '333f41', '4a4636', '232b2d'), 0, 40.8, 13, 17.3, .014, 22, .7)
    montantes(b, f, ('Metal', '3d4344'), 0, 40.8, 13, 17.3, .03, 22, (15.3,), .06)
    # Fascia: a box that juts out over the planted level, its east end cut at an angle.
    prisma(b.core, VISERA, [(73.6, 9.5), (116.6, 9.5), (113.6, 16.2), (73.6, 16.2)], lambda a, q: 17.15-(q-9.5)*.07, 19.7, True, True)
    g = cara(b, (73.6, 9.5), (116.6, 9.5))
    for i in range(43):
        g.quad(('Metal', rng.choice(('a5a29c', '9c9993', 'aca9a2') if i < 17 else ('85837f', '8c8a85', '7e7c79'))), i, i+1, 17.18, 19.67, .013, b.near)
        g.quad(('Metal', '6a6865'), i-.012, i+.012, 17.18, 19.67, .02, b.near)
    for u, w in ((5, 5.2), (19, 6.4), (30, 5)):
        g.panel(('Metal', 'a4a6a5'), u, u+w, 17.9, 19, .03, .1, ('Metal', '7b7e80'))
    for u in range(3, 42, 5):
        prisma(b.near, LUZ, [(73.6+u, 11), (73.9+u, 11), (73.9+u, 11.2), (73.6+u, 11.2)], 16.94, 17, False, True)
    # Upper box with fine ribs, over a dark slot.
    a0, a1, q = 90.9, 115.3, 14
    f = cara(b, (a0, q), (a1, q))
    f.quad(OSCURO, 0, f.width, 19.7, 20.3)
    f.quad(('Metal', '938c80'), 0, f.width, 20.3, S)
    nervios(f, ('Metal', '837c71'), 0, f.width, 20.3, S, .42, 0, .09)
    f.box(('Metal', '857d71'), 0, f.width, S, S+.35, -.3, .1, b.mid, True)
    f.panel(('Metal', 'd6d8d5'), 15.8, 22, 25.5, 27.8, .12, .14)
    f.panel(('Metal', 'c9c9c3'), 6.4, 12.4, 24.6, 25.8, .12, .1)
    for g in (cara(b, (a1, q), (a1, 61)), cara(b, (a0, 62), (a0, q))):
        lo = 12.98 if g.width < 47.5 else 19.7
        g.quad(TEJA, 0, g.width, -1.5 if lo < 15 else lo, S)
    este = cara(b, (a1, q), (a1, 61))
    chapa_lisa(este, 0, 47, 4, S)
    b._top(TECHO, Polygon([lugar(*p) for p in ((a0, q), (a1, q), (a1, 61.5), (a0, 62))]), PISO+S)
    for q0, hi in ((18.6, S+.9), (23.6, S+1.9)):               # parapet climbs toward the back in two steps
        g = cara(b, (a1+.02, q0), (a1+.02, 61))
        g.box(TEJA, 0, g.width, S-.1 if q0 < 20 else S+.9, hi, -.4, 0, b.mid, True)
        nervios(g, CLARO, 0, g.width, S if q0 < 20 else S+.9, hi, 1.3)
    # Terrace behind the fascia: dark glazing under the pergola.
    f = cara(b, (74.5, 15.9), (a0, 15.9))
    f.quad(('Glass', '252e30'), 0, 16.4, 19.7, V)
    paños(b.near, f, ('33403f', '3d4a48', '2b3535'), 0, 16.4, 19.7, 22.9, .014, 10, .7)
    montantes(b, f, ('Metal', '454b4b'), 0, 16.4, 19.7, 22.9, .03, 10, (21.9,), .07)
    f = cara(b, (74.5, 12), (74.5, 15.9))
    f.quad(TEJA, 0, 3.9, 19.7, V)
    cara(b, (73.7, 10.1), (90.5, 10.1)).railing(('Metal', '8b8f91'), 0, 16.8, 19.7, 1, 0, .5)
    # Tilted pergola: steel frame, grid and pale panes.
    sube = lambda a, q: 24.4-(q-8.5)*.3
    viga = lambda part, p, c, q0, q1, h: prisma(part, ACERO, [(p, q0), (c, q0), (c, q1), (p, q1)], sube, lambda a, q: sube(a, q)+h, True, True)
    for p, c, q0, q1 in ((74.5, 90.3, 8.5, 8.85), (74.5, 90.3, 15.4, 15.75), (74.5, 74.85, 8.85, 15.4), (89.95, 90.3, 8.85, 15.4)):
        prisma(b.mid, ('Metal', '8d8b88') if q0 == 8.5 else ACERO, [(p, q0), (c, q0), (c, q1), (p, q1)], sube, lambda a, q: sube(a, q)+.75, True, True)
    for i in range(1, 8):
        viga(b.mid, 74.5+i*1.95, 74.72+i*1.95, 8.85, 15.4, .5)
    for k in range(1, 4):
        viga(b.near, 74.85, 89.95, 8.85+k*1.64, 9+k*1.64, .32)
    prisma(b.mid, ('Glass', 'c3cbc3'), [(74.85, 8.85), (89.95, 8.85), (89.95, 15.4), (74.85, 15.4)], lambda a, q: sube(a, q)+.52, lambda a, q: sube(a, q)+.57, True, True)
    for a in (76.2, 82.4, 88.6):
        for q in (10.6, 15.2):
            x = lugar(a, q)
            b.mid.post(ACERO, x, x, PISO+19.7, PISO+sube(a, q)+.1, .14, .14, 6, False)
    for i in range(6):                                       # empty terrace tables
        x = lugar(77+i*2.2, 11.6+(i % 2)*1.9)
        b.near.post(('Metal', '3a3d3f'), x, x, PISO+19.7, PISO+20.4, .05, .05, 5, False)
        b.near.post(('Metal', '9d8f7c'), x, x, PISO+20.38, PISO+20.44, .42, .42, 8)
    # V-shaped steel legs under the sharp end of the slab.
    for q in (9.4, 13):
        for c in (116.9, 123.2):
            b.mid.tube(ACERO, [(*lugar(120, q), PISO+.1), (*lugar(c, q), PISO+bajo(c)+.15)], .2, 6)


def banco_aliado():
    """Blue glass box in a pale frame: cut corners, a sloping crown, a glass strip over a white band, a recessed ground floor.

    Four photos solved together on its mapped corners put the foot of the glass at 4.7 m over the mall floor, the white band
    at 17.8, the crown at 21.6 to 23.5. Give or take 1.5 m. The mall's upper box, at 30.6, agrees from three more.
    """
    b = Cuerpo('w385324951', 'Banco Aliado', [23.5], MARCO)
    b.done.update(range(len(b.edges)))
    b.floor, b.base = PISO, -1.4
    SO, SE_, NE_, NO_ = (129.83, 2.37), (157.41, 2.99), (156.81, 24.27), (129.22, 23.63)
    AZULES, SOMBRA = ('3f7c9f', '447fa3', '3b7798', '4985a8'), ('20353a', '24393d', '1d3034', '284044')
    VANO, BLANCO_, F1, B0, B1, T, R, c = 4.7, ('Concrete', 'dad9d4'), 5.3, 17.5, 18.1, 21.6, 23.5, .95
    centro = (143.3, 13.3)
    def hacia(p, q, m):
        k = m/dist(p, q)
        return p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k
    esquinas = [SO, SE_, NE_, NO_]
    anillo_ = []
    for i, p in enumerate(esquinas):
        anillo_ += [hacia(p, esquinas[i-1], c), hacia(p, esquinas[(i+1) % 4], c)]
    dentro = [(p[0]+(centro[0]-p[0])*.1, p[1]+(centro[1]-p[1])*.12) for p in anillo_]
    nombres = ('chaflan', 'sur', 'chaflan', 'este', 'chaflan', 'norte', 'chaflan', 'oeste')
    for i, lado in enumerate(nombres):
        p, q = anillo_[i], anillo_[(i+1) % 8]
        f = cara(b, p, q)
        w = f.width
        b.core.face(MARCO, *[(*lugar(*m), PISO+h) for m, h in ((q, T), (p, T), (dentro[i], R), (dentro[(i+1) % 8], R))])
        if lado == 'chaflan':
            f.quad(MARCO, 0, w, F1-.6, T)
            for y in (8.5, 13, B0, B1):
                f.quad(('Concrete', 'b5b4ae'), 0, w, y, y+.03, .012, b.near)
            if i in (0, 4):
                f.panel(('Metal', 'c9c6c0'), .2, w-.2, 15, 17, .02, .08)
            continue
        m = .75
        f.wall(MARCO, 0, w, F1, T, [(m, w-m, F1+.05, B0), (m, w-m, B1, T-.25)], 0, .22, ('Concrete', 'b9b8b2'))
        f.quad(('Glass', '2e5f7c' if lado in ('sur', 'este') else '1d3033'), m, w-m, F1+.05, T-.25, -.22)
        n, tones = round((w-2*m)/1.45), AZULES if lado in ('sur', 'este') else SOMBRA
        filas = [F1+.05, 8.4, 11.45, 14.5, B0]
        for lo, hi in [*zip(filas, filas[1:]), (B1, T-.25)]:
            paños(b.near, f, tones, m, w-m, lo, hi, -.2, n, .8)
        montantes(b, f, ('Metal', '2b4a5a' if lado in ('sur', 'este') else '16262a'), m, w-m, F1+.05, B0, -.19, n, filas[1:-1], .035)
        montantes(b, f, ('Metal', '2b4a5a'), m, w-m, B1, T-.25, -.19, n, (), .035)
        banda(b.mid, f, BLANCO_, 0, w, B0, B1, -.2, .14)
        b.near.tube(('Metal', 'b9bab6'), [(*lugar(*p), PISO+T), (*lugar(*q), PISO+T)], .05, 4)
    b._top(TECHO, Polygon([lugar(*p) for p in dentro]), PISO+R-.45)
    for p, q in zip(dentro, dentro[1:]+dentro[:1]):
        b.core.face(MARCO, *[(*lugar(*m), PISO+h) for m, h in ((p, R-.45), (q, R-.45), (q, R), (p, R))])
    for a0, a1, q0, q1, h in ((136, 143, 10, 17, 2), (147, 150, 9, 12, 1.3), (147, 149.4, 15, 18, 1.1)):
        cubo(b.mid, ('Metal', 'a9adad'), a0, a1, q0, q1, PISO+R-.5, PISO+R+h)
    # White band between the glass and the ground floor, a wide soffit, and the recessed ground floor behind it.
    vuelo = lambda m: [(p[0]+(1 if p[0] > 143 else -1)*m, p[1]+(1 if p[1] > 13 else -1)*m) for p in anillo_]
    fuera = vuelo(.35)
    for i in range(8):
        p, q = [lugar(*t) for t in (fuera[i], fuera[(i+1) % 8])]
        u, v = [lugar(*t) for t in (anillo_[i], anillo_[(i+1) % 8])]
        b.core.face(BLANCO_, (*q, PISO+VANO), (*p, PISO+VANO), (*p, PISO+F1), (*q, PISO+F1))
        b.core.face(BLANCO_, (*u, PISO+F1+.05), (*v, PISO+F1+.05), (*q, PISO+F1), (*p, PISO+F1))
    n = len(b.core.faces)
    triangulos(b.core, ('Concrete', '8f8e89'), Polygon([lugar(*p) for p in fuera]), lambda t: PISO+VANO)
    b.core.faces[n:] = [(color, pts[::-1], uv) for color, pts, uv in b.core.faces[n:]]    # the soffit looks down
    prisma(b.core, ('Concrete', '9b978d'), anillo_, b.base, lambda a, q: suelo(a, q)-.1)
    bajo = [(131.6, 5.2), (153.6, 5.7), (153.2, 22), (131.2, 21.5)]
    puerta = {0: [(8.6, 11.2, 1.6, 4.05)], 1: [(6.6, 8.8, 1.5, 3.9)]}
    for i in range(4):
        f = cara(b, bajo[i], bajo[(i+1) % 4])
        w = f.width
        f.quad(('Concrete', '77746d'), 0, w, b.base, 1.5)
        f.quad(('Glass', '262d2e'), 0, w, 1.5, VANO)
        if i in (0, 1):
            n = round(w/1.7)
            paños(b.near, f, ('313b3c', '3d4746', '2b3334', '4a5450'), 0, w, 1.5, 3.7, .014, n, .9)
            montantes(b, f, ('Metal', 'a9acab'), 0, w, 1.5, VANO, .03, n, (1.5, 3.7), .05)
            for u0, u1, lo, hi in puerta[i]:
                f.box(('Metal', '1c2022'), u0, u1, lo, hi, .05, .1, b.mid)
                for v in (u0, (u0+u1)/2-.03, u1-.07):
                    f.box(('Metal', 'c3c6c5'), v, v+.07, lo, hi, .1, .15, b.near)
                f.box(('Metal', 'c3c6c5'), u0, u1, hi-.07, hi, .1, .15, b.near)
    f = cara(b, SO, SE_)                                     # avenue side: bay window, entrance canopy, brick beds and steps
    suelo_ = suelo(143, 1)-.14
    for u in (.3, 9.1, 18.2, f.width-.75):
        f.box(BLANCO_, u, u+.45, b.base, VANO, -.7, -.25, b.mid)
    f.box(BLANCO_, 5.6, 7.9, 1.6, 3.9, -2.7, -1.5, b.mid, True)
    for u0, u1 in ((5.75, 6.4), (6.5, 7.1), (7.2, 7.75)):
        f.quad(('Glass', '20282a'), u0, u1, 2.1, 3.5, -1.485, b.near)
    banda(b.mid, f, BLANCO_, 6.4, 15.2, 4.95, 5.25, .36, 2.1)
    LADRILLO = ('Concrete', '8a4a3d')
    for u0, u1, hi in ((1.2, 8, .5), (11.6, f.width-.6, .75)):
        f.box(LADRILLO, u0, u1, b.base, suelo_+hi, -.5, .35, b.mid)
        for y in range(1, int(hi/.12)):
            f.quad(('Concrete', '9f6455'), u0, u1, suelo_+y*.12, suelo_+y*.12+.012, .362, b.near)
        seto(b, *[(SO[0]+(u+.4*k)*.9997, SO[1]+.1+u*.0225) for u, k in ((u0, 1), (u1, -1))], suelo_+hi-.05, .35, .6)
    for k in range(3):
        f.box(('Concrete', 'a8a69f'), 8.6, 11.2, b.base, suelo_+.15*(3-k), -2.6, -.9+.35*k, b.mid, False)
    for d in (-.2, -1.3):
        b.near.tube(('Metal', 'b9bdbd'), [f.at(4.6, suelo_+.95, d), f.at(8.3, suelo_+1.35, d)], .025, 5)
    f = cara(b, SE_, NE_)                                    # side street: sloping soffit and a thin canopy at the back
    for u in (.3, 7, 14, f.width-.75):
        f.box(BLANCO_, u, u+.45, b.base, VANO, -.7, -.25, b.mid)
    f = cara(b, NE_, NO_)
    for u in (.3, 9.1, 18.2, f.width-.75):
        f.box(BLANCO_, u, u+.45, b.base, VANO, -.7, -.25, b.mid)
    banda(b.mid, f, ('Metal', '9a9d9c'), .6, 7.2, 4.15, 4.35, .36, 3.6)
    f = cara(b, NO_, SO)
    f.quad(('Concrete', '8b8880'), 0, f.width, b.base, VANO, -.3)


LINDE = -12.6                                                # property line along Calle 50, fitted from the foot of the stairs


def relieve_():
    """Smooth forecourt surface through levels read from fitted photos. It meets the sidewalk at the property line."""
    import numpy as np
    P = [(-2, -1.9, -.8), (3, -1.8, -.9), (7, -1.8, -.95), (11, -1.8, -1), (15, -1.8, -1), (20, -2, -.55), (26, -2, .15), (31.8, -2, 1), (36, 3, 1.5), (22, -9.5, -.8),
         (29, -8, -.3), (36, -4, .7), (42, -1, 1.25), (45, 1.5, 1.5), (56, 2.5, 1.7), (66, 1.5, 1.7), (76, -1, 1.55), (84, -3.5, .95), (90, -7, .3), (40, 7, 1.9), (57, 7, 2.05),
         (59, 16, 2.1), (74, 16, 2.1), (66, 9, 2), (58, -5, 1.65), (73, -5, 1.6), (80, 7, 1.9), (88, 4, 1.6), (97, 3, 1.5), (106, 4, 1.5), (118, 6, 1.6), (126, 9, 1.7), (100, -4, 1),
         (112, -5, 1.15), (121, -7, 1.3)]
    P += [(a, LINDE, suelo(a, LINDE)) for a in range(-2, 118, 8)]
    A = np.array(P, float)
    def nucleo(p, q):
        r = ((p[:, None, :]-q[None])**2).sum(-1)
        return r*np.log(r+1e-9)
    n = len(A)
    M = np.zeros((n+3, n+3))
    M[:n, :n], M[:n, n], M[:n, n+1:] = nucleo(A[:, :2], A[:, :2])+np.eye(n)*3, 1, A[:, :2]
    M[n:, :n] = M[:n, n:].T
    w = np.linalg.solve(M, np.r_[A[:, 2], 0, 0, 0])
    memo = {}
    def h(a, b):
        key = round(a, 3), round(b, 3)
        if key not in memo:
            v = float(nucleo(np.array([key]), A[:, :2])[0]@w[:n]+w[n]+w[n+1]*a+w[n+2]*b)
            llano = min(1, max(0, min(a-36, 88-a)/3, min(a-97, 125-a)/3))    # level paving in front of the planters
            t = min(1, max(0, (b-LINDE-2.2*llano)/2))
            t = t*t*(3-2*t)
            v = (1-t)*(suelo(a, b)+.012)+t*v
            # West edge: the level of the public walk beside the bank, which climbs with the drive.
            orilla, sube = np.interp(b, (LINDE, -7.5, -1.8), (19.6, 22, 24.8)), np.interp(b, (LINDE, -10, -7.5, -5, -1.85), (.012, .06, .26, .6, 1.1))
            t = min(1, max(0, (a-orilla)/4))
            t = t*t*(3-2*t)
            memo[key] = (1-t)*(suelo(a, b)+sube)+t*v
        return memo[key]
    return h


relieve = relieve_()


def escalera(b, a0, a1, tramos, barandas=()):
    """Stone stairs: tramos are (b foot, b head, level foot, level head, risers)."""
    for q0, q1, h0, h1, n in tramos:
        for i in range(n):
            p, q, h = q0+(q1-q0)*i/n, q0+(q1-q0)*(i+1)/n, h0+(h1-h0)*(i+1)/n
            f = cara(b, (a0, p), (a1, p))
            f.quad(('Concrete', 'b5aa97'), 0, a1-a0, h0+(h1-h0)*i/n-(.5 if not i else 0), h, 0, b.mid)
            f.box(('Concrete', 'd8cebb'), 0, a1-a0, h-.045, h, 0, .035, b.near)
            prisma(b.mid, ('Concrete', 'cdc3b0'), [(a0, p), (a1, p), (a1, q), (a0, q)], h-.01, h)
    for a in barandas:                                       # twin steel handrails on slim posts
        for q0, q1, h0, h1, n in tramos:
            for s in (-.16, .16):
                for r in (.92, .62):
                    b.near.tube(('Metal', 'aeb2b1'), [(*lugar(a+s, q0-.3), PISO+h0+r), (*lugar(a+s, q0), PISO+h0+r), (*lugar(a+s, q1), PISO+h1+r), (*lugar(a+s, q1+.3), PISO+h1+r)], .022, 5)
                for t in (.04, .5, .96):
                    x = lugar(a+s, q0+(q1-q0)*t)
                    b.near.post(('Metal', '9a9e9d'), x, x, PISO+h0+(h1-h0)*t-.05, PISO+h0+(h1-h0)*t+.92, .022, .022, 5, False)


def muro(b, points, lo, hi, grueso=.35, tone=('Concrete', '7d736a'), albardilla=True):
    """Low wall along a line with a slightly wider coping."""
    for p, q in zip(points, points[1:]):
        shape = LineString([p, q]).buffer(grueso/2, cap_style='square')
        prisma(b.mid, tone, list(shape.exterior.coords)[:-1], lo, hi)
        if albardilla:
            shape = LineString([p, q]).buffer(grueso/2+.04, cap_style='square')
            prisma(b.near, ('Concrete', '91877d'), list(shape.exterior.coords)[:-1], hi, (lambda a, q: hi(a, q)+.06) if callable(hi) else hi+.06, True, True)


def seto(b, p, q, h, alto=.6, ancho=.8):
    """Clipped yellow-green hedge between two local spots."""
    shape = LineString([p, q]).buffer(ancho/2-.06, cap_style='flat')
    prisma(b.mid, ('Foliage', '7a9630'), list(shape.exterior.coords)[:-1], h-.05, h+alto*.93)
    long = dist(p, q)
    k = (q[1]-p[1])/long, -(q[0]-p[0])/long
    for _ in range(int((long+1.2)*(alto*2+ancho)*27)):
        if rng.random() < 1.2/(long+1.2):                    # the two ends
            e, side = rng.choice((p, q)), rng.uniform(-ancho/2, ancho/2)
            hoja(b.near, e[0]+k[0]*side, e[1]+k[1]*side, PISO+h+rng.uniform(.02, alto), rng.uniform(.16, .27), ('8fae35', '7c9c2e', '6b8a2a', '87a636'))
            continue
        t, cara_ = rng.random(), rng.random()*(alto*2+ancho)
        side, z = (ancho/2, rng.uniform(.02, alto)) if cara_ < alto else (-ancho/2, rng.uniform(.02, alto)) if cara_ < 2*alto else (rng.uniform(-ancho/2, ancho/2), alto)
        hoja(b.near, p[0]+(q[0]-p[0])*t+k[0]*side, p[1]+(q[1]-p[1])*t+k[1]*side, PISO+h+z, rng.uniform(.16, .27), ('8fae35', '7c9c2e', 'a3bd48', '6b8a2a', '87a636'))


def arbolito(b, a, q, h, alto, copa, tones, hojas=190, tallos=3, size=.55):
    """Small forecourt tree on slim stems. Its crown is a few loose clumps, not one ball."""
    c, grupos = PISO+h, 7
    corteza = ('Foliage', 'a39a8a', 'bark') if tallos > 2 else ('Foliage', '7c7061', 'bark')
    giro = rng.uniform(0, 6)
    for g in range(grupos):
        t = giro+g*2.4
        d, z = copa*(.25+.5*(g % 3)/2), c+alto*(.5+.4*g/(grupos-1))
        x, y = a+d*cos(t), q+d*sin(t)
        if g < max(3, tallos):
            e = .1 if tallos > 1 else .02
            b.near.tube(corteza, [(*lugar(a+e*cos(t), q+e*sin(t)), c-.1), (*lugar(a+d*.35*cos(t), q+d*.35*sin(t)), c+alto*.42), (*lugar(x, y), z)], [.07, .05, .02], 5)
        r = copa*rng.uniform(.42, .62)
        for _ in range(int(hojas*2.7/grupos)):
            v, w = rng.uniform(0, 2*pi), rng.uniform(-1, 1)
            n = r*(1-w*w)**.5*rng.uniform(.5, 1.1)
            hoja(b.near, x+n*cos(v), y+n*sin(v), z+w*r*.85, rng.uniform(.45, .8)*size, tones)


def patio(b):
    """Forecourt inside the property line: drive, stairs, stepped walls, planters, hedges, trees. No vehicles."""
    L, CABEZA = LINDE, 1.62
    zona = lambda *pts: Polygon(pts)
    todo = zona((19.6, L), (114.5, L), (114.2, 0), (114.2, 9.64), (74.4, 8.3), (74.4, 16.4), (58.4, 16.4), (58.4, 7.2), (37.7, 7.2), (37.7, 3.9), (31.8, 3.9), (31.8, -1.8), (24.8, -1.8), (22, -7.5))
    via = zona((19.6, L), (36.2, L), (40.8, -7.4), (44.6, -3.6), (50, -1.9), (66, -2.2), (75, -2.6), (80.8, -3.4), (86.5, -6.8), (88.6, L), (98.5, L), (96.8, -10.6), (94.2, -7.8), (97.4, -6.5), (102, -4.6), (114.2, -5.8), (114.2, 5.4), (84, 5.6), (56, 6), (38, 6), (31.8, 3.9), (31.8, -1.8), (24.8, -1.8), (22, -7.5))
    gradas = zona((56.9, L), (73.4, L), (73.4, -5), (56.9, -5))
    jardin = zona((38.6, -10.6), (56.9, -10.6), (56.9, -3.6), (47.2, -3.6), (42.4, -7.2))
    este = zona((73.4, -10.2), (85.4, -9.2), (85.8, -6.8), (80.4, -3.5), (73.4, -2.8))
    lejos = zona((100, -9.4), (113.8, -10.7), (113.8, -5.8), (102, -4.6))
    fuera = gradas.union(jardin).union(este).union(lejos)
    via, paseo = via.difference(fuera), todo.difference(via).difference(fuera)
    superficie(b.core, ('Concrete', '928f87'), via, relieve, 0, 2)
    superficie(b.core, ('Concrete', 'b4a08c', 'broom'), paseo, relieve, .04, 2)
    borde = via.boundary.difference(todo.boundary.buffer(.05)).difference(fuera.buffer(.05))
    lados = [(line, lo) for lo, hi in ((0, 77), (77, 120)) for line in get_parts(borde.intersection(box(lo, -20, hi, 20)))]
    for line, lo in lados:                                   # pale lip between drive and paving. East of the stairs both lie flush, and the lip only closes the joint
        if line.length > .5:
            n = max(2, int(line.length/1.5))
            p = [line.interpolate(k/n, True).coords[0] for k in range(n+1)]
            for u, v in zip(p, p[1:]):
                b.near.tube(('Concrete', 'b4a08c' if lo else 'c9c0b0'), [(*lugar(*k), PISO+relieve(*k)+(.008 if lo else .03)) for k in (u, v)], .035 if lo else .07, 4)
    for i in range(38):                                      # closes the joint with the public walk
        a0, a1 = 19.6+i*2.5, min(114.5, 22.1+i*2.5)
        tira = paseo.intersection(box(a0, L, a1, L+.1)).area > .12*(a1-a0)*.5
        prisma(b.near, ('Concrete', 'b4a08c' if tira else '928f87'), [(a0, L+.005), (a1, L+.005), (a1, L+.1), (a0, L+.1)], lambda a, q: relieve(a, q)-.3, lambda a, q, d=.028 if tira else -.012: relieve(a, q)+d)
    # Kerbs of the east mouth. The east one has a free end, and the west one stops at a yellow cube by the planter wall.
    for tono, puntos in (('d9a520', ((98.5, L), (96.8, -10.6), (94.2, -7.8))), ('3a66a0', ((88.6, L), (87.85, -10.6)))):
        for p, q in zip(puntos, puntos[1:]):
            prisma(b.near, ('Concrete', tono), list(LineString([p, q]).buffer(.08, cap_style='square').exterior.coords)[:-1], -.5, lambda a, q: relieve(a, q)+.16)
    prisma(b.near, ('Concrete', 'd9a520'), list(box(87.3, -10.6, 87.9, -10).exterior.coords)[:-1], -.3, relieve(87.6, -10.3)+.52)
    for p, q in (((114.5, L), (114.2, 0)), ((114.2, 0), (114.2, 9.64))):    # edge beside the ramp of the next plot
        n = 6
        for i in range(n):
            u, v = [(p[0]+(q[0]-p[0])*k/n, p[1]+(q[1]-p[1])*k/n) for k in (i, i+1)]
            (x0, z0), (x1, z1) = lugar(*u), lugar(*v)
            b.core.face(('Concrete', '8c8177'), (x1, z1, PISO+suelo(*v)-.8), (x0, z0, PISO+suelo(*u)-.8), (x0, z0, PISO+relieve(*u)+.04), (x1, z1, PISO+relieve(*v)+.04))
    filo = LineString([(19.6, L), (22, -7.5), (24.8, -1.8)])    # flush kerb between the public walk and the drive
    superficie(b.near, ('Concrete', 'c9c0b0'), filo.buffer(.09, cap_style='flat').intersection(via), relieve, .014, 2)
    for k in range(50):                                      # joints of the paving and of the drive slabs
        a = -1+k*2.5
        superficie(b.near, ('Concrete', '968473'), paseo.intersection(box(a, LINDE, a+.035, -7.5)), relieve, .052, 1.2)
        if k % 2:
            superficie(b.near, ('Concrete', '7d7a73'), via.intersection(box(a, LINDE, a+.04, 6)), relieve, .012, 1.2)
    for k in range(1, 13):                                   # joints of the court paving
        a = 42+k*2.5
        superficie(b.near, ('Concrete', 'a39680'), zona((a, 6.1), (a+.04, 6.1), (a+.04, 7.1), (a, 7.1)).intersection(paseo), relieve, .052, 3)
    # Stairs: a narrow flight, a wall, the wide flight with rails, a wall, a short side flight.
    for a0, a1, rails in ((57.7, 60, ()), (60.7, 70.5, (63.2, 65.8, 68.4)), (71.2, 73.3, ())):
        pie = suelo((a0+a1)/2, L)+.01
        medio = pie+(CABEZA-pie)*5/11
        escalera(b, a0, a1, [(L+.1, -10.9, pie, medio, 5), (-9.9, -7.8, medio, CABEZA, 6)], rails)
        prisma(b.mid, ('Concrete', 'cdc3b0'), [(a0, -10.9), (a1, -10.9), (a1, -9.9), (a0, -9.9)], medio-.1, medio)
    superficie(b.core, ('Concrete', 'cbc0ad'), zona((56.9, -7.8), (73.4, -7.8), (73.4, -5), (56.9, -5)), lambda a, q: CABEZA+(relieve(a, -5)+.04-CABEZA)*(q+7.8)/2.8, 0, 2)
    prisma(b.mid, ('Concrete', 'a2968a'), [(56.9, -5.3), (74.2, -5.3), (74.2, -4.7), (56.9, -4.7)], -1, lambda a, q: relieve(a, q)-.04)    # closes the seam at the head of the stairs
    superficie(b.core, ('Concrete', 'c3b299'), zona((56.9, L), (73.4, L), (73.4, L+.12), (56.9, L+.12)), relieve, .04, 4)
    for a0, a1, pasos in ((56.9, 57.7, ((L-.2, -11.2, .15), (-11.2, -9.6, .95), (-9.6, -5, 1.95))), (60, 60.7, ((L-.1, -8.8, .95), (-8.8, -7.2, 1.66))),
                          (70.5, 71.2, ((L-.1, -8.8, .95), (-8.8, -7.2, 1.66))), (73.3, 73.9, ((L-.1, -10.2, .5), (-10.2, -5, 1.95)))):
        for q0, q1, hi in pasos:
            prisma(b.mid, ('Concrete', 'a2968a'), [(a0, q0), (a1, q0), (a1, q1), (a0, q1)], -1.2, hi)
            prisma(b.near, ('Concrete', 'b0a497'), [(a0-.03, q0-.03), (a1+.03, q0-.03), (a1+.03, q1), (a0-.03, q1)], hi, hi+.06, True, True)
    # West planter: a low wall, lawn, clipped hedges in two rows, and the retaining wall of the court behind.
    prado = ('Foliage', '6f8a3a')
    nivel = lambda a, q: -.22+(q+10.6)*.05
    superficie(b.core, prado, jardin, nivel, 0, 4)
    muro(b, [(38.6, -10.5), (56.8, -10.5)], -1.4, -.1, .3)
    muro(b, [(38.6, -10.5), (42.4, -7.2), (47.2, -3.7)], -.8, .55, .3)
    muro(b, [(47.2, -3.7), (57.3, -3.7)], -.6, 1.72)
    for i, (p, q) in enumerate((((32.2, L-1.6), (35, -11.4)), ((35, -11.4), (37.8, -8.8)), ((37.8, -8.8), (40.8, -6.4)), ((40.8, -6.4), (44, -4.1)))):
        muro(b, [p, q], -1.5, -.2+i*.5, .6, ('Concrete', '8c8177'))     # stepped blocks beside the climbing drive
    for p, q in (((39.8, -9.7), (43.4, -9.7)), ((44, -9.7), (45.2, -9.7)), ((49.6, -9.7), (50.8, -9.7)), ((51.4, -9.7), (52.6, -9.7)), ((54, -9.7), (56.2, -9.7)), ((45.6, -6.4), (49, -6.4)), ((52, -6.2), (56, -6.2))):
        seto(b, p, q, nivel((p[0]+q[0])/2, p[1]), .5, .85)
    seto(b, (48.5, -3), (56, -3), 1.55, .4, .6)
    verde, claro = ('4b6f33', '5d8240', '3d5f2a', '769a4c'), ('6d8a4a', '82a058', '58773c', '94ad68')
    for a, q, alto, copa in ((49.3, -5, 6.6, 1.5), (52.4, -4.8, 5.6, 1), (55.6, -7.4, 5.2, .95)):
        arbolito(b, a, q, nivel(a, q), alto, copa, claro, 170, 2, .42)
    arbolito(b, 47.6, -8, nivel(47, -8), 2.5, 1.45, ('e58f80', 'd97868', 'f0a796', 'c9645a', '6f8a3f'), 260, 4, .42)
    for a, q in ((50.6, -8), (53.4, -8.4), (75, -7.6), (79.6, -7.8)):
        heliconia(scene, b.near, *lugar(a, q), PISO+nivel(a, q), 1.3)
    # East planter in two tiers, with the palm.
    nivel2 = lambda a, q: -.2+(a-73)*.008
    superficie(b.core, prado, este, nivel2, 0, 4)
    muro(b, [(73.9, -10.1), (85.3, -9.2)], -.9, nivel2(80, 0)+.12, .3)
    muro(b, [(85.3, -9.2), (85.8, -6.8)], -.8, .75, .3)
    for p, q in (((85.8, -6.8), (80.4, -3.5)), ((80.4, -3.5), (73.6, -2.8))):
        muro(b, [p, q], -.8, lambda a, q: max(.75, relieve(a, q)+.16), .36)
    muro(b, [(73.9, -5.9), (80, -5.9)], -.4, 1.1, .3)
    muro(b, [(80, -5.9), (80.2, -3.7)], -.4, 1.1, .3)
    prisma(b.mid, prado, [(73.9, -5.8), (80, -5.8), (80, -3.5), (73.9, -2.9)], -.3, 1)
    prisma(b.mid, ('Concrete', 'a2968a'), [(73.3, -5), (73.95, -5), (73.95, -2.8), (73.3, -2.8)], -.3, lambda a, q: relieve(a, q)+.1)    # retains the landing beside the planter
    seto(b, (74.3, -5.3), (79.6, -5.3), 1, .5, .7)
    for p, q in (((74.2, -9.3), (75.6, -9.2)), ((78.1, -9), (79.4, -8.9)), ((80.4, -8.8), (84.4, -8.4))):
        seto(b, p, q, nivel2(80, 0), .45, .75)
    for a, q, alto, copa in ((75.8, -4, 4.8, 1.25), (78.4, -4.4, 4.4, 1.15)):
        arbolito(b, a, q, 1, alto, copa, verde, 200, 1, .45)
    arbolito(b, 82.6, -7, nivel2(83, 0), 3, .95, ('e58f80', '5d8240', '4b6f33', 'd97868'), 190, 4, .4)
    a, q = 78.4, -11.3                                       # the palm stands in a grass square in the walk, its foot painted white
    cesped = box(a-.75, q-.75, a+.75, q+.75)
    superficie(b.core, prado, cesped, relieve, .1, 4)
    for p_, q_ in zip(cesped.exterior.coords, cesped.exterior.coords[1:]):
        b.near.tube(('Foliage', '5f7a34'), [(*lugar(*t), PISO+relieve(*t)+.06) for t in (p_, q_)], .07, 4)
    x, z = lugar(a, q)
    palm(scene, b.near, b.mid, x, z, PISO+relieve(a, q)+.08, 8, 17, 3.3)
    b.mid.post(('Concrete', 'eeede8'), (x, z), (x, z), PISO+relieve(a, q)+.06, PISO+relieve(a, q)+1.75, .27, .2, 9, False)
    # Far planter: long hedge behind a dark wall, beside the raised walk.
    alto = suelo(116, -10)+.95
    prisma(b.core, prado, [(100, -9.4), (113.8, -10.7), (113.8, -5.8), (102, -4.6)], -.5, alto-.1)
    muro(b, [(100.1, -9.3), (113.8, -10.6)], -.5, alto)
    muro(b, [(100.1, -9.3), (102, -4.7), (113.8, -5.9), (113.8, -10.6)], -.5, alto)
    for p, q in (((102, -8.8), (109, -9.5)), ((109.7, -9.6), (113.2, -9.95))):
        seto(b, p, q, alto-.08, .7, 1)
    for a, q in ((103.6, -6.4), (107.4, -7)):
        arbolito(b, a, q, alto-.1, 3.4, 1.15, verde, 150, 1, .45)
    x, z = lugar(111.8, -7.4)
    palm(scene, b.near, b.mid, x, z, PISO+alto-.1, 1.5, 12, 1.5)


for modelar in (bloque_azul, sala_ventas, tienda_larga, torre_banco, plaza_soho, banco_aliado):
    modelar()
scene.build('Calle 50 fronts and the Soho block. Outlines are mapped except the mall front on Calle 54 Este, which is corrected from photos; heights and the three tower shafts are fitted from photos.', 110000, 6000)
