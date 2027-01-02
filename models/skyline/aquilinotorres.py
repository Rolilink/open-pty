# SPDX-License-Identifier: GPL-3.0-or-later
"""Calle Aquilino de la Guardia y Calle 52 · Siete torres.

Measured: every ground outline, the mapped podium and tower outlines of The
Seawaves, the four mapped shaft volumes of Torre Banco General and the two
wings of Condominio Marbella come from OpenStreetMap. Heights come from cameras
of open Mapillary captures fitted to mapped corners together with the visible
storey count, good to about 5 %. The shaft of Coral Reef stands back from the
west edge of its plot by about 12 m: four captures agree on that only.

Estimated: bays, windows, balconies, depths and colours are read by eye. The
Hyatt entrance and its canopy are drawn on the mapped outline; the captures put
them on a lower front about 5 m further out that is not mapped. Each long Hyatt
front repeats one half on both sides of a set-back middle: the north-east front
shows both halves, the south-west front only the first and the middle. The
podium and the 91 m roof of Torre Banco General come from seven captures solved
together and checked against people on the pavement. Its glass box stands 3.6 m in front of the garage wall, and its blue
corner panel closes a small notch of the map above the ground floor.

The second hotel wing has one mapped outline and no tagged height. Seventeen
views from eleven captures were solved together on the known turrets of the first
wing and the mapped north wall. They give its tower, podium and portico, and
the low arched front, white wall and link that join both wings and stand partly
outside the mapped outlines. Pinnacle tips and window depths are read by eye.
The plain cream block beside the Hyatt canopy has no mapped outline. Two
captures give its width and its height of about 16 m; its depth is assumed.
The lowest loop on the south face of The Seawaves is hidden in every capture
and follows the north face.

Not photographed, so plain: the ground floor of Coral Reef, the north half of
its east garage front and its north side; the base of w146827047; the back of
Marbella; the north-west base and north-east side of Marinn Place; the lower
half of the Hyatt south-east end; the south and west podium walls of The
Seawaves beyond their white surface; the south end of the second hotel wing,
its east podium wall and the back of the link; the east podium of Torre Banco General,
which the next building covers. The east end of w146827047 and the south-east
end of the Hyatt go on with the windows beside them. Sign panels are blank.
"""
from math import atan2, cos, dist, hypot, pi, sin
from pathlib import Path
import sys

from shapely import Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, shift
from street_fronts import Building, Front, shade

scene = Scene(__file__, 1604)
VIDRIO, HUECO = ('Glass', '33444a'), ('Glass', '1d2325')
MARCO, ALUMINIO = ('Metal', 'd9dcda'), ('Metal', '8d9294')
HOJA = ('44692d', '365a28', '567c36')


class Planta:
    """Local plan axes. u runs along the north side from its west end, v towards the south side."""
    def __init__(self, o, e):
        size = hypot(*e)
        self.o, self.e = o, (e[0]/size, e[1]/size)

    def w(self, u, v):
        return self.o[0]+self.e[0]*u-self.e[1]*v, self.o[1]+self.e[1]*u+self.e[0]*v

    def ring(self, *points):
        return [self.w(*p) for p in points]

    def cara(self, b, u, v):
        """Front of a block whose middle is nearest to a local point."""
        x, z = self.w(u, v)
        return b.front(min(range(len(b.edges)), key=lambda i: dist(b.edges[i].at(b.edges[i].width/2, 0)[:2], (x, z))))


class Cara(Front):
    """Front whose shallow reveals keep only their sides in the far mesh. Heads and sills start at mid."""
    def recess(self, color, a, b, lo, hi, back, d, part=None):
        if part is not None or abs(d-back) > .36:
            return super().recess(color, a, b, lo, hi, back, d, part)
        for where, pairs in ((self.part, (((a, lo), (a, hi)), ((b, hi), (b, lo)))), (self.mid, (((a, hi), (b, hi)), ((b, lo), (a, lo))))):
            for (u, y), (v, w) in pairs:
                where.face(color, self.at(u, y, d), self.at(v, w, d), self.at(v, w, back), self.at(u, y, back))


class Bloque(Building):
    """One volume of a tower between two heights over the shared floor. Every front counts y from that floor."""
    def __init__(self, ref, name, y0, y1, wall, points=None, floor=None, roof=('Concrete', '9a978f'), soffit=None):
        mapped = scene.data[ref]
        if points is not None:
            scene.data[ref] = dict(mapped, points=points)
        super().__init__(scene, ref, name, [y1], wall, roof)
        scene.data[ref] = mapped
        self.mid = scene.part('Edificios', f'Mid Cuerpo {name} · {ref}')
        floor = self.floor if floor is None else floor
        self.base = y0 if y0 else self.base+self.floor-floor
        self.floor = floor
        for edge in self.edges:
            edge.floor, edge.mid, edge.__class__ = floor, self.mid, Cara
        if y0:
            self._under(soffit or wall, self.shape, floor+y0, self.core)

    def cara_de(self, p, q):
        """The mapped edge between two plan points, in either order."""
        i = min(range(len(self.edges)), key=lambda k: min(dist(self.edges[k].p, a)+dist(self.edges[k].at(self.edges[k].width, 0)[:2], c) for a, c in ((p, q), (q, p))))
        return self.front(i)


def nivel(ref):
    heights = [scene.walk_y(*p) for p in scene.data[ref]['points']]
    return (min(heights)+max(heights))/2


def zona(f, *points):
    return [f.at(u, 0, d)[:2] for u, d in points]


def cota(f, u, d=0):
    """Sidewalk height under a point of a front, over its floor."""
    return scene.walk_y(*f.at(u, 0, d)[:2])-f.floor


def prisma(part, color, points, lo, hi, foot=True):
    ring = list(orient(Polygon(points).simplify(.002), 1).exterior.coords)[:-1]
    part.solid(color, [(*p, lo) for p in ring], [(*p, hi) for p in ring], foot)


def pisos(y0, high, n):
    return [(y0+i*high, y0+(i+1)*high) for i in range(n)]


def curvo(u0, u1, depth, r, left=True, right=True, n=3):
    """Balcony outline with rounded outer corners, as (u, d) pairs."""
    arc = [(sin(pi/2*i/n), cos(pi/2*i/n)) for i in range(n+1)]
    line = ([(u0, 0)]+([(u0+r-r*c, depth-r+r*s) for s, c in arc] if left else [(u0, depth)]) +
            ([(u1-r+r*s, depth-r+r*c) for s, c in arc] if right else [(u1, depth)])+[(u1, 0)])
    return line[:1]+[q for p, q in zip(line, line[1:]) if dist(p, q) > .005]


def cinta(part, f, color, line, y0, y1):
    """Upright strip along (u, d) points, left to right."""
    for (a, b), (c, d) in zip(line, line[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(c, y0, d), f.at(a, y0, b), f.at(a, y1, b), f.at(c, y1, d))


def paralela(line, t):
    """The same (u, d) line moved t metres to its left, seen from above with the street in front."""
    out = []
    for i, (u, d) in enumerate(line):
        p = line[max(0, i-1)]
        q = line[min(len(line)-1, i+1)]
        a, b = [(y[0]-x[0], y[1]-x[1]) for x, y in ((p, (u, d)), ((u, d), q))]
        a, b = [(v[0]/hypot(*v), v[1]/hypot(*v)) if hypot(*v) > 1e-6 else None for v in (a, b)]
        a, b = a or b, b or a
        k = t/max(.5, 1+a[0]*b[0]+a[1]*b[1])
        out.append((u-(a[1]+b[1])*k, d+(a[0]+b[0])*k))
    return out


def faja(part, f, color, line, y0, y1, t=.12):
    """Solid band along a (u, d) line with its top, back and underside, t thick."""
    inner = paralela(line, -t)
    cinta(part, f, color, line, y0, y1)
    for (a, b), (c, d), (e, g), (h, i) in zip(line, line[1:], inner, inner[1:]):
        if hypot(c-a, d-b) > .01:
            part.face(color, f.at(a, y1, b), f.at(e, y1, g), f.at(h, y1, i), f.at(c, y1, d))
            part.face(color, f.at(c, y0, d), f.at(h, y0, i), f.at(e, y0, g), f.at(a, y0, b))
            part.face(color, f.at(e, y0, g), f.at(h, y0, i), f.at(h, y1, i), f.at(e, y1, g))


def placa(part, f, color, line, y0, y1):
    """Slab whose outline is a (u, d) line that starts and ends on the wall."""
    part.face(color, *[f.at(u, y0, d) for u, d in line])
    part.face(color, *[f.at(u, y1, d) for u, d in reversed(line)])
    cinta(part, f, color, line, y0, y1)


def baranda(b, f, color, line, y, high=1, paso=.3, pie=.2, ancho=.11, tope=.13, t=.14):
    """Balustrade: curb, thick handrail and balusters along a (u, d) line."""
    faja(b.mid, f, color, line, y, y+pie, t)
    faja(b.mid, f, color, line, y+high-tope, y+high, t)
    for (a, p), (c, q) in zip(line, line[1:]):
        size = hypot(c-a, q-p)
        n = round(size/paso)
        for i in range(n):
            s, e = [(i+.5)/n+k*ancho/2/size for k in (-1, 1)]
            cinta(b.near, f, color, [(a+(c-a)*s, p+(q-p)*s), (a+(c-a)*e, p+(q-p)*e)], y+pie, y+high-tope)


def balcon(b, f, color, u0, u1, y, depth, high=1, losa=.18, line=None, **kw):
    line = line or [(u0, 0), (u0, depth), (u1, depth), (u1, 0)]
    placa(b.mid, f, color, line, y-losa, y)
    baranda(b, f, color, line, y, high, **kw)


def banda(part, f, color, u0, u1, y0, y1, d0, d1, lados=True):
    """Front, top, underside and ends of a projecting band."""
    part.face(color, *[f.at(u, y1, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))])
    part.face(color, *[f.at(u, y0, d) for u, d in ((u0, d1), (u1, d1), (u1, d0), (u0, d0))])
    f.quad(color, u0, u1, y0, y1, d1, part)
    if lados:
        part.face(color, f.at(u0, y0, d1), f.at(u0, y0, d0), f.at(u0, y1, d0), f.at(u0, y1, d1))
        part.face(color, f.at(u1, y0, d0), f.at(u1, y0, d1), f.at(u1, y1, d1), f.at(u1, y1, d0))


def marcos(b, f, h, d, cols=3, marco=MARCO, ancho=.06, rows=1):
    """Frame bars over a glazed rectangle."""
    for i in range(cols+1):
        u = min(h[1]-ancho, max(h[0], h[0]+(h[1]-h[0])*i/cols-ancho/2))
        f.quad(marco, u, u+ancho, h[2], h[3], d, b.near)
    for j in range(rows+1):
        y = min(h[3]-ancho, max(h[2], h[2]+(h[3]-h[2])*j/rows-ancho/2))
        f.quad(marco, h[0], h[1], y, y+ancho, d+.012, b.near)


def pilas(b, f, color, y0, y1, filas, cols, reveal=.2, d=0, marco=MARCO, u0=0, u1=None, huecos=(), vidrio=VIDRIO, tonos=(), antepecho=None, alfeizar=None):
    """Wall with window stacks. Each stack is one tall recess in the far mesh and
    Mid spandrels close it between the storeys. cols: (u0, u1, sill, head[, panes[, glass rows]])."""
    u1 = f.width if u1 is None else u1
    tall = [(c[0], c[1], filas[0][0]+c[2], filas[-1][0]+c[3]) for c in cols]
    f.wall(color, u0, u1, y0, y1, tall+list(huecos), d, reveal)
    for c, h in zip(cols, tall):
        panes, rows = (list(c[4:])+[2, 1][len(c)-4:])[:2]
        f.quad(vidrio, *h, d-reveal)
        for (a, _), (z, _) in zip(filas, filas[1:]):
            banda(b.mid, f, antepecho or color, h[0], h[1], a+c[3], z+c[2], d-reveal, d, False)
        for k, (a, _) in enumerate(filas):
            hole = h[0], h[1], a+c[2], a+c[3]
            if tonos and scene.rng.random() < .62:
                f.quad(('Glass', scene.rng.choice(tonos)), *hole, d-reveal+.025, b.mid if k % 2 else b.near)
            if marco:
                marcos(b, f, hole, d-reveal+.055, panes, marco, rows=rows)
            if alfeizar and c[2] > .5:
                f.box(alfeizar, h[0]-.1, h[1]+.1, a+c[2]-.1, a+c[2], d, d+.1, b.near)
                f.box(alfeizar, h[0]-.1, h[1]+.1, a+c[3], a+c[3]+.12, d, d+.06, b.near)


def esquinas(part, f, color, u0, u1, y1, r, d=0, n=3):
    """Arched head: wall-coloured corners over a rectangular opening."""
    arc = [(r-r*cos(pi/2*i/n), r-r*sin(pi/2*i/n)) for i in range(n+1)]
    f.shape(color, [(u0+a, y1-c) for a, c in arc[:1]]+[(u0, y1)]+[(u0+a, y1-c) for a, c in reversed(arc[1:])], d, part)
    f.shape(color, [(u1, y1)]+[(u1-a, y1-c) for a, c in arc], d, part)


def frente(b, izq, der):
    """Front between two plan points, left to right as seen from outside."""
    return Front(b.core, b.near, der, izq, b.floor)


def cortina(b, f, vidrio, h, d, rows, paso, junta=ALUMINIO, tonos=(), color=ALUMINIO, ancho=.07):
    """Curtain wall: glass sheet, storey joints, mullions and some lighter panes."""
    u0, u1, y0, y1 = h
    f.quad(vidrio, u0, u1, y0, y1, d)
    ys = rows if isinstance(rows, list) else [y0+(y1-y0)*i/rows for i in range(1, rows)]
    n = max(1, round((u1-u0)/paso))
    edges = [y0]+ys+[y1]
    for y in ys:
        f.quad(junta, u0, u1, y-ancho, y+ancho, d+.08, b.mid)
    for i in range(1, n):
        u = u0+(u1-u0)*i/n
        f.quad(color, u-.03, u+.03, y0, y1, d+.1, b.near)
    for lo, hi in zip(edges, edges[1:]):
        for i in range(n if tonos else 0):
            if scene.rng.random() < .3:
                a, c = [u0+(u1-u0)*k/n for k in (i, i+1)]
                f.quad(('Glass', scene.rng.choice(tonos)), a+.03, c-.03, lo+ancho, hi-ancho, d+.03, b.near)


def redonda(part, f, color, u0, u1, y0, y1, d, r, izq=True, der=True, n=3):
    """Panel with rounded ends, clockwise as seen from the street."""
    q = [(cos(pi/2*i/n), sin(pi/2*i/n)) for i in range(n+1)]
    a = [(u0+r-r*c, y1-r+r*s) for c, s in q] if izq else [(u0, y1)]
    b = [(u1-r+r*s, y1-r+r*c) for c, s in q] if der else [(u1, y1)]
    c = [(u1-r+r*k, y0+r-r*s) for k, s in q] if der else [(u1, y0)]
    e = [(u0+r-r*s, y0+r-r*k) for k, s in q] if izq else [(u0, y0)]
    pts = a+b+c+e
    f.shape(color, pts, d, part)
    return pts


def lazo(b, f, u0, u1, y0, y1, vanos, izq, der):
    """Two-storey window band in a white rounded loop that stands in front of the wall.
    vanos: (u0, u1, panes, tone). Blue belongs to the end bays; the others are dark, divided windows."""
    blanco = ('Concrete', 'eef0f0')
    o = redonda(b.mid, f, blanco, u0, u1, y0, y1, .3, 2.2, izq, der)
    for (a, p), (c, q) in zip(o, o[1:]+o[:1]):
        b.mid.face(blanco, f.at(a, p, .3), f.at(a, p, 0), f.at(c, q, 0), f.at(c, q, .3))
    lo, hi, m = y0+.75, y1-.75, (y0+y1)/2
    f.quad(('Glass', '45656c'), vanos[0][0], vanos[-1][1], lo, hi, .2, b.core)
    tonos = {'azul': ('2f6a98', '2f6a98', '3d83ba', '285d88'), 'oscuro': ('3a4b50', '435a5c', '506a66', '34454c'), 'claro': ('5f8fae', '6d9cb8', '4f7f9f', '84a9bd')}
    marco = ('Metal', 'dfe4e4')
    for k, (a, c, n, tono) in enumerate(vanos):
        for j, (p, q) in enumerate(((lo, m-.18), (m+.18, hi))):
            clave = ('azul' if j else 'oscuro') if tono == 'mixto' else tono
            f.quad(('Glass', tonos[clave][(k+j) % 2]), a, c, p, q, .36, b.mid)
            corte = p+(q-p)*.6
            for i in range(n):
                s, e = a+(c-a)*i/n, a+(c-a)*(i+1)/n
                for v, w in ((p, corte), (corte, q)):
                    if scene.rng.random() < .55:
                        f.quad(('Glass', scene.rng.choice(tonos[clave][1:])), s, e, v, w, .385, b.near)
                if i:
                    f.quad(marco, s-.035, s+.035, p, q, .41, b.near)
            f.quad(marco, a, c, corte-.03, corte+.03, .415, b.near)
            for s, e, v, w in ((a, a+.05, p, q), (c-.05, c, p, q), (a, c, p, p+.05), (a, c, q-.05, q)):
                f.quad(('Metal', '9aa4a6'), s, e, v, w, .42, b.near)
    for fin, u, a in ((izq, vanos[0][0], 1), (der, vanos[-1][1], -1)):
        if fin:
            for y, c in ((lo, 1), (hi, -1)):
                rincon(b.near, f, blanco, u, y, a, c, .8, .44)


def rincon(part, f, color, u, y, a, c, r, d, n=4):
    """Rounded inner corner of an opening at (u, y); a and c point into the opening."""
    arc = [(u+a*(r-r*sin(pi/2*i/n)), y+c*(r-r*cos(pi/2*i/n))) for i in range(n+1)]
    pts = [(u, y), *arc]
    f.shape(color, pts if a*c < 0 else pts[:1]+pts[:0:-1], d, part)


def anillo(part, color, ring, y0, y1):
    """Upright strip round a closed plan ring."""
    for a, c in zip(ring, ring[1:]+ring[:1]):
        part.face(color, (*a, y0), (*c, y0), (*c, y1), (*a, y1))


def lomo(part, color, f, u0, u1, d0, d1, y0, y1, r=1.3, izq=False, der=False):
    """Roof edge with rounded ends, run from the front line back over the roof."""
    q = [(cos(pi/2*i/4), sin(pi/2*i/4)) for i in range(5)]
    top = ([(u0+r-r*c, y1-r+r*s) for c, s in q] if izq else [(u0, y1)])+([(u1-r+r*s, y1-r+r*c) for c, s in q] if der else [(u1, y1)])
    f.shape(color, [(u0, y0), *top, (u1, y0)], d1, part)
    f.shape(color, [(u1, y0), *reversed(top), (u0, y0)], d0, part)
    for (a, y), (c, z) in zip([(u0, y0), *top], [*top, (u1, y0)]):
        if abs(a-c)+abs(y-z) > .01:
            part.face(color, f.at(a, y, d1), f.at(c, z, d1), f.at(c, z, d0), f.at(a, y, d0))


def cota_de(point, floor):
    return scene.walk_y(*point)-floor


def bandas(b, f, color, line, ys, y0=-.35, y1=.4, t=.12):
    """Storey bands that follow a broken plan line."""
    for y in ys:
        faja(b.mid, f, color, line, y+y0, y+y1, t)


def seto(path, ancho=.8, alto=.75, paso=1.1, tono=0):
    """Clipped hedge along a plan line, with a slightly uneven top."""
    near, mid = [scene.part('Jardines', f'{n} Seto {len(scene.parts)}') for n in ('Near', 'Mid')]
    pts = [path[0]]
    for p, q in zip(path, path[1:]):
        n = max(1, round(dist(p, q)/paso))
        pts += [tuple(a+(c-a)*i/n for a, c in zip(p, q)) for i in range(1, n+1)]
    rings = []
    for i, p in enumerate(pts):
        a, c = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
        e = [(v-u)/dist(a, c) for u, v in zip(a, c)]
        y, w = scene.walk_y(*p), ancho/2*scene.rng.uniform(.92, 1.06)
        h = alto*scene.rng.uniform(.93, 1.07)
        rings.append([(p[0]-e[1]*s*w, p[1]+e[0]*s*w, y+k*h) for s, k in ((1, -.1), (1.04, .8), (.72, 1), (-.72, 1), (-1.04, .8), (-1, -.1))])
    for i, (r, s) in enumerate(zip(rings, rings[1:])):
        for j in range(5):
            (mid if j in (0, 2, 4) else near).face(('Foliage', HOJA[(i+j+tono) % 3]), r[j], s[j], s[j+1], r[j+1])
    for r, flip in ((rings[0], 1), (rings[-1], 0)):
        mid.face(('Foliage', HOJA[tono % 3]), *(r if flip else reversed(r)))


def bola(part, p, y, r, lados=8):
    """Clipped shrub ball."""
    last = None
    for a, c in ((-.95, .3), (-.5, .87), (.1, 1), (.65, .76), (1, .05)):
        ring = [(p[0]+r*c*cos(2*pi*i/lados), p[1]+r*c*sin(2*pi*i/lados), y+r*a) for i in range(lados)]
        for i in range(lados):
            if last:
                part.face(('Foliage', HOJA[i % 3]), last[i-1], last[i], ring[i], ring[i-1])
        last = ring


def losetas(b, f, color, h, paso, alto, d=.03, ancho=.02):
    """Joint grid of a stone wall."""
    u0, u1, y0, y1 = h
    for i in range(1, round((y1-y0)/alto)):
        y = y0+(y1-y0)*i/round((y1-y0)/alto)
        f.quad(color, u0, u1, y-ancho, y+ancho, d, b.near)
    for i in range(1, round((u1-u0)/paso)):
        u = u0+(u1-u0)*i/round((u1-u0)/paso)
        f.quad(color, u-ancho, u+ancho, y0, y1, d+.012, b.near)


# P.H. Torre Banco General ---------------------------------------------------
def general(ref='w383665954'):
    """Dark glass office shaft of three slabs around a grey core, over a stone-framed glass podium."""
    piedra, gris, blanco = ('Concrete', '55565a'), ('Concrete', 'b9bcbd'), ('Concrete', 'eceeee')
    azul, hondo, tonos = ('Glass', '1f5f8c'), ('Glass', '17475a'), ('1b5066', '143f50', '1f5a70')
    claros = ('24678f', '1b5780', '2a7099')
    floor = nivel(ref)
    P, G, Q, S, H, N = 4.5, 17, 22.4, 23, 3.4, 20
    T = S+N*H
    sitio = [tuple(q) for q in scene.data[ref]['points']]
    plot = orient(Polygon(sitio), 1)
    S0, W0, N0, NE, E1, SE = (-237.28, -752.88), (-260.68, -785.61), (-247.98, -797.58), (-208.77, -812.72), (-195.14, -788.28), (-186.16, -772.19)
    PS, PN, NW = (-256.71, -790.41), (-257.94, -793.84), (-257.59, -795.7)
    k, l, piso = dist(N0, NE), dist(S0, W0), 3.6

    def n(u, d=0):
        """North front: metres east of its bend, metres out from the outline."""
        x, z = (NE[0]-N0[0])/k, (NE[1]-N0[1])/k
        return N0[0]+x*u+z*d, N0[1]+z*u-x*d

    def o(u, d=0):
        """South-west front: metres from its north corner."""
        x, z = (S0[0]-W0[0])/l, (S0[1]-W0[1])/l
        return W0[0]+x*u-z*d, W0[1]+z*u+x*d

    caja = 13.6
    junta, hierro, negro = ('Concrete', '45464a'), ('Metal', '23292c'), ('Glass', '1a2225')
    verde, pared = ('Glass', '2c7f84'), ('Concrete', 'e3e4e2')
    # One warm grey stone, in wide courses, for the corner pier from the sidewalk to the roof.
    losa, curso = ('Concrete', 'b1aba1'), ('Concrete', '948e85')
    # Ground floor: set back under the glass box, with the lobby, the passage and the corner door cut in.
    planta = Polygon([n(70, -piso), n(24.7, -piso), n(20.5, -7), n(9, -7), n(3.5, -4), n(-5.2, -4), PN, PS, (-254.2, -788.7), o(1.2, -3.5), o(36, -3.5), o(37, -17),
                      o(40.6, -17), o(41.5, 0), o(60, 0), o(90, -60), n(70, -60)]).buffer(0).intersection(plot)
    b = Bloque(ref, 'Planta baja General', 0, P, pared, list(planta.exterior.coords)[:-1], floor)
    b.cara_de(PS, PN)  # drawn by the stone pier below
    def vitrina(f, u0, u1, cols, y1=4.1, verdes=True, medio=2.25):
        """Black-framed glazing: dark panes over translucent teal ones."""
        f.quad(negro, u0, u1, .08, y1, .06)
        if verdes:
            f.quad(verde, u0, u1, .08, medio, .09, b.mid)
        for u in [u0+(u1-u0)*i/cols for i in range(cols+1)]:
            f.box(hierro, u-.05, u+.05, .08, y1, .06, .19, b.near)
        for y in (.1, medio, 3.35, y1-.05):
            f.quad(hierro, u0, u1, y-.05, y+.05, .2, b.near)
    f = frente(b, n(.9, -4), n(-5.2, -4))
    vitrina(f, .1, f.width, 5)
    f = frente(b, n(-5.2, -4), PN)
    f.quad(losa, 0, f.width, -.4, P, .05, b.mid)
    losetas(b, f, curso, (0, f.width, 0, P), 1.8, .9, .065)
    # Lobby: round dark columns in front of a black glazed screen with double doors.
    f = frente(b, n(20.5, -7), n(9, -7))
    vitrina(f, .15, f.width-.15, 9, 3, False, 2.2)
    for u in (4.55, 6.95):
        f.box(('Metal', 'b9bdbd'), u-.04, u+.04, .9, 1.5, .2, .3, b.near)
    f = frente(b, n(24.7, -piso), n(20.5, -7))
    f.quad(negro, .9, 2.1, 0, 2.5, .06)
    marcos(b, f, (.9, 2.1, 0, 2.5), .09, 2, hierro, .07)
    f.box(hierro, 2.9, 4.3, .9, 2.4, 0, .08, b.near)
    for u in (12.9, 21.5):
        b.mid.post(('Concrete', '35393a'), n(u, -3.9), n(u, -3.9), floor-.4, floor+2.75, .3, .3, 12)
    f = frente(b, n(22.9), n(10.8))
    blanca = ('Concrete', 'f0f1ef')
    lo, hi = [[f.at(u, y+e*(d > -2), d) for u, d in ((0, -piso), (f.width, -piso), (f.width-.9, 1.1), (.5, 1.1))] for y, e in ((2.65, .1), (3.1, -.05))]
    b.core.solid(blanca, lo, hi)
    b.near.face(('Metal', 'c9cccb'), *[f.at(u, 2.62+.1*(d > -2), d) for u, d in ((.9, .7), (f.width-1.3, .7), (f.width-.7, -3.3), (.5, -3.3))])
    # South-west ground floor, from the pale wall at the corner to the passage.
    f = frente(b, o(1.2, -3.5), o(36, -3.5))
    f.quad(losa, 0, 2.1, -.4, P, .05, b.mid)
    losetas(b, f, curso, (0, 2.1, 0, P), 1.8, .9, .065)
    vitrina(f, 2.2, 11.3, 6, verdes=False)
    vitrina(f, 12.3, 21.9, 6, verdes=False)
    vitrina(f, 23, 31.5, 5)
    f.quad(verde, 4, 5.2, .1, 2.2, .1, b.mid)
    for u in (11.8, 22.4, 32):
        b.mid.post(('Concrete', '4f6a62'), f.at(u, 0, .35)[:2], f.at(u, 0, .35)[:2], floor-.4, floor+P, .3, .3, 12)
    f = frente(b, o(40, -3.9), o(36.2, -3.9))
    b.mid.solid(pared, [(*o(u, d), floor+3.5) for u, d in ((36.1, -4.4), (36.1, -3.9), (40.6, -3.9), (40.6, -4.4))], [(*o(u, d), floor+P) for u, d in ((36.1, -4.4), (36.1, -3.9), (40.6, -3.9), (40.6, -4.4))])
    f = frente(b, o(37, -17), o(40.6, -17))
    f.quad(HUECO, .05, f.width-.05, 0, 3.6, .06)
    # Corner door: dark glazing in the recess between the stone pier and the south-west wall.
    for p, q in ((PS, (-254.2, -788.7)), ((-254.2, -788.7), o(1.2, -3.5))):
        f = frente(b, p, q)
        vitrina(f, .1, f.width-.1, 3 if f.width > 3 else 2, verdes=False)
    b.finish(0, windows=False, units=0)
    # Stone corner pier that carries on up into the core.
    c = Bloque(ref, 'Pilar de piedra General', 0, P, losa, [PS, PN, (-255.9, -793.3), (-254.9, -790.9)], floor)
    f = c.cara_de(PS, PN)
    losetas(c, f, curso, (0, f.width, 0, P), 1.8, .9)
    c.finish(0, windows=False, units=0)
    # Podium: two glass boxes in a stone frame, a blue panel between them and a white garage set back behind.
    caja_sur = Polygon([W0, PS, (-255, -786)]).buffer(.01, join_style=2).intersection(Polygon([W0, PS, (-250, -782)]))
    forma = orient(plot.difference(Polygon([n(caja, 9), n(70, 9), n(70, -piso), n(caja, -piso)])).union(caja_sur).buffer(0), 1).simplify(.02)
    b = Bloque(ref, 'Podio General', P, Q, piedra, list(forma.exterior.coords)[:-1], floor, roof=('Concrete', 'a4a5a3'), soffit=('Concrete', '4c4e4f'))
    alto = (G-P-.25)/4
    filas = [P+.25+alto*i+e for i in range(1, 4) for e in (-.24, .24)]
    marco, filo = ('Metal', '2b4352'), ('Metal', 'e4e6e5')
    def vidriera(f, u0, u1, colores=claros, vidrio=azul, paso=1.5):
        f.wall(piedra, 0, f.width, P, Q, [(u0, u1, P+.25, G)], reveal=.2)
        cortina(b, f, vidrio, (u0, u1, P+.25, G), -.2, filas, paso, marco, colores, marco, .045)
        f.box(filo, 0, f.width, P, P+.13, 0, .1, b.mid)
        losetas(b, f, junta, (0, f.width, G, Q), 1.6, .83, .015)
    oscuros = ('1c5d78', '22708a', '1a4f74', '2a7d92')
    f = b.cara_de(S0, W0)
    vidriera(f, .1, f.width-.1, oscuros, ('Glass', '174e69'), 1.35)
    vidriera(b.cara_de(n(caja), N0), .1, caja-.05, paso=1.05)
    for p, q in ((NW, (-249.95, -798.44)), ((-249.95, -798.44), N0), (PN, NW)):
        f = b.cara_de(p, q)
        vidriera(f, .05, f.width-.05, paso=1.05)
    f = b.cara_de(PS, W0)
    vidriera(f, .1, f.width-.1, ('2f86bd', '2877ac', '3590c4'), ('Glass', '2a7cb4'), 1.2)
    # Cylindrical lights under both boxes.
    for p in [n(2.2-3.3*i, -1.3) for i in range(-3, 4)]+[o(3+3.75*i, -1.2) for i in range(10)]:
        b.mid.post(('Metal', 'd8d6cb'), p, p, floor+P-.62, floor+P+.02, .2, .2, 10)
    f = b.cara_de(PS, PN)
    f.quad(losa, 0, f.width, P, Q)
    losetas(b, f, curso, (0, f.width, P, Q), 1.8, .9)
    # The stone side of the north box stands out from the garage wall.
    f = b.cara_de(n(caja), n(caja, -piso))
    f.quad(piedra, 0, f.width, P, Q)
    losetas(b, f, junta, (0, f.width, P, Q), 1.2, .83)
    # The south-west box turns its glass round the corner next to the bank.
    f = b.cara_de(S0, SE)
    w = f.width-2.6 if dist(f.at(f.width, 0)[:2], S0) < .2 else 0
    f.wall(('Concrete', 'c9cbca'), 0, f.width, P, Q, [(w, w+2.5, P+.25, G)], reveal=.2)
    cortina(b, f, ('Glass', '174e69'), (w, w+2.5, P+.25, G), -.2, filas, 1.25, marco, oscuros, marco, .045)
    # Garage: one stack of open slots, one of louvred slots over the way in, a joint and two vents between.
    f = b.cara_de(n(caja, -piso), n(k, -piso))
    x = lambda u: f.width-(u-caja)
    abiertas = [(x(20.3), x(caja+.3), y, y+1) for y in (5.7, 9.1, 12.5, 15.9, 19.3)]
    rejas = [(x(35), x(29.8), y, y+1.15) for y in (4.6, 8.1, 11.6, 15.1, 18.5)]
    f.wall(blanco, 0, f.width, P, Q, abiertas+rejas, reveal=.4)
    for h in abiertas+rejas:
        f.quad(('Glass', '1b2022'), *h, -.4)
    for h in rejas:
        for i in range(5):
            f.box(('Metal', 'dfe1e0'), h[0], h[1], h[2]+.06+.21*i, h[2]+.15+.21*i, -.25, -.08, b.near)
    for u in (28.5, 29.2):
        f.quad(('Concrete', 'b4b7b7'), x(u)-.03, x(u)+.03, .1, Q, .02, b.near)
    f.quad(HUECO, x(35.6), x(29.9), -.3, 2.6, .06)
    f.box(blanco, x(35.9), x(29.6), 2.6, 2.85, 0, .14, b.mid)
    for u in (26.3, 27):
        b.near.post(('Metal', '3a3e40'), f.at(x(u), 0, .25)[:2], f.at(x(u), 0, .25)[:2], floor+2.9, floor+3.35, .28, .28, 10)
    for p, q in ((NE, E1), (E1, SE)):
        f = b.cara_de(p, q)
        f.quad(('Concrete', 'c9cbca'), 0, f.width, P, Q)
    b.finish(.5, windows=False, units=0)
    # Clipped hedges in two steps round the corner, and the shaped shrub beside the pier. The outer one stops short of
    # the south-west front, where the sidewalk passes between it and the planted strip at the kerb.
    seto([n(-1.2, -1.5), n(-8.7, -1.3)], .9, 1, tono=1)
    seto([n(-.6, .2), n(-8.2, 1.15), (-258.9, -795.2), (-259.75, -793.9), (-259.9, -790.9), (-259.3, -788.1)], .8, .65, .7)
    for r, y in ((.75, .7), (.55, 1.7), (.34, 2.4)):
        bola(scene.part('Jardines', f'Mid Arbusto {y} General'), (-258.1, -789.6), scene.walk_y(-258.1, -789.6)+y, r)
    # Shaft: the grey core first, then the three glass slabs of the map.
    nucleo = [(-254.91, -785.42), (-233.01, -774.93), (-229.72, -776.29), (-224.7, -778.35), (-225.66, -780.67), (-227.86, -785.92), (-231.27, -787.48), (-232.15, -790.17),
              (-233.67, -794.8), (-239.21, -797.64), (-243.93, -795.56), (-246.36, -794.49), (-250.15, -796.55), (-256.98, -794.17), (-257.94, -793.84), (-256.71, -790.41)]
    b = Bloque(ref, 'Núcleo General', Q, T+.9, gris, nucleo, floor)
    f = b.cara_de((-256.71, -790.41), (-257.94, -793.84))
    f.wall(losa, 0, f.width, Q, T+.9, [(1.3, 2.4, S+.9, S+(N-1)*H+2.1)], reveal=.25)
    for i in range(round((T-Q)/.9)+1):
        for u0, u1 in ((0, 1.3), (2.4, f.width)):
            f.quad(curso, u0, u1, Q+.9*i-.01, Q+.9*i+.01, .02, b.near)
    f.quad(HUECO, 1.3, 2.4, S+.9, S+(N-1)*H+2.1, -.25)
    for i in range(N-1):
        banda(b.mid, f, losa, 1.3, 2.4, S+i*H+2.1, S+(i+1)*H+.9, -.25, 0, False)
    f = b.cara_de((-256.98, -794.17), (-257.94, -793.84))
    f.quad(losa, 0, f.width, Q, T+.9)
    claro = ('Concrete', 'd3d4d1')
    f = b.cara_de((-229.72, -776.29), (-224.7, -778.35))
    f.quad(claro, 0, f.width, Q, T+.9)
    a = 0 if dist(f.at(0, 0)[:2], (-229.72, -776.29)) < .1 else f.width-3.3
    cortina(b, f, hondo, (a, a+3.3, S, T-1), .12, [S+H*i for i in range(1, N)], 1.1, ('Metal', '9fb0b5'), tonos, ('Metal', '3d5a63'), .045)
    # North-east: the white wall runs on unbroken beside the slots.
    f = b.cara_de((-239.21, -797.64), (-243.93, -795.56))
    f.quad(blanco, 0, f.width, Q, T+.9)
    for i in range(N):
        f.quad(('Concrete', 'd5d9da'), 0, f.width, S+i*H-.02, S+i*H+.02, .015, b.near)
    # White walls with one column of slots, and a blue glass strip in the corner between them.
    f = b.cara_de((-233.67, -794.8), (-239.21, -797.64))
    f.quad(blanco, 0, f.width, Q, T+.9)
    a = .9 if dist(f.at(0, 0)[:2], (-233.67, -794.8)) < .1 else f.width-1.9
    for i in range(N):
        f.box(('Glass', '24292c'), a, a+1, S+i*H+1.5, S+i*H+1.95, 0, .04, b.mid)
        f.box(gris, a-.08, a+1.08, S+i*H+1.97, S+i*H+2.05, 0, .12, b.near)
        f.quad(('Concrete', 'd5d9da'), 0, f.width, S+i*H-.02, S+i*H+.02, .015, b.near)
    f = b.cara_de((-232.15, -790.17), (-233.67, -794.8))
    a = f.width-2.5 if dist(f.at(f.width, 0)[:2], (-233.67, -794.8)) < .1 else .1
    f.wall(blanco, 0, f.width, Q, T+.9, [(a, a+2.4, S, T-.6)], reveal=.25)
    cortina(b, f, ('Glass', '2a6a96'), (a, a+2.4, S, T-.6), -.25, [S+H*i for i in range(1, N)], 1.2, ('Metal', '3d5a63'), ('3579a6', '235a82'), ('Metal', '3d5a63'), .05)
    b.finish(.3, windows=False, units=0)
    losas = [S+H*i for i in range(1, N)]
    poniente = [(-233.01, -774.93), (-254.91, -785.42), (-256.71, -790.41), (-258.25, -789.95), (-257.15, -786.92), (-255.22, -781.64), (-234.55, -771.82), (-228.76, -774.1), (-229.72, -776.29)]
    naciente = [(-227.86, -785.92), (-225.66, -780.67), (-223.45, -781.45), (-225.52, -786.83), (-232.15, -790.17), (-231.27, -787.48)]
    norte = [(-246.36, -794.49), (-243.93, -795.56), (-247.98, -797.58), (-249.95, -798.44), (-257.59, -795.7), (-256.98, -794.17), (-250.15, -796.55)]
    for nombre, ring, top, vistas in (
            ('Losa poniente', poniente, T, (((-234.55, -771.82), (-255.22, -781.64)), ((-255.22, -781.64), (-257.15, -786.92)), ((-257.15, -786.92), (-258.25, -789.95)), ((-234.55, -771.82), (-228.76, -774.1)), ((-228.76, -774.1), (-229.72, -776.29)), ((-256.71, -790.41), (-258.25, -789.95)))),
            ('Losa naciente', naciente, T-H, (((-223.45, -781.45), (-225.52, -786.83)), ((-225.66, -780.67), (-223.45, -781.45)), ((-232.15, -790.17), (-231.27, -787.48)))),
            ('Losa norte', norte, T, (((-249.95, -798.44), (-257.59, -795.7)), ((-247.98, -797.58), (-249.95, -798.44)), ((-256.98, -794.17), (-257.59, -795.7))))):
        b = Bloque(ref, nombre+' General', S, top, ('Concrete', '3b4a50'), ring, floor, soffit=('Concrete', '5b6a70'))
        for p, q in vistas:
            f = b.cara_de(p, q)
            claro = (p, q) == ((-234.55, -771.82), (-228.76, -774.1))
            cortina(b, f, ('Glass', '4a90ad') if claro else hondo, (0, f.width, S, top), 0, [y for y in losas if y < top-.1], 1.25, ('Metal', '9fb0b5'), ('5aa3bf', '3f86a4') if claro else tonos, ('Metal', '3d5a63'), .045)
            if f.width > 2.5:
                for y in [S]+[y for y in losas if y < top-1]:
                    f.quad(('Glass', scene.rng.choice(('2b7486', '256b80', '34808f'))), 0, f.width, y+.1, y+.85, .05, b.mid)
            if claro:
                f.shape(blanco, [(0, T-1), (0, T+.9), (f.width, T+.9), (f.width, T-3.2), (f.width-.9, T-3.2), (f.width-.9, T-1.9)], .1, b.mid)
        for p, q in (((-225.52, -786.83), (-232.15, -790.17)), ((-243.93, -795.56), (-247.98, -797.58))):
            if p in ring and q in ring:
                f = b.cara_de(p, q)
                f.quad(blanco, 0, f.width, S, top)
                for y in losas:
                    f.quad(('Concrete', 'd5d9da'), 0, f.width, y-.02, y+.02, .015, b.near)
        b.finish(.6, ('Metal', 'c9cdcd'), False, 0)


# Edificio Coral Reef --------------------------------------------------------
def coral(ref='w146804521'):
    """Turquoise-banded glass front between cream end walls, set back on a turquoise parking podium."""
    crema, sombra, agua = ('Concrete', 'e9dcc6'), ('Concrete', 'cdbfa8'), ('Metal', '3a8c98')
    vidrio, tonos = ('Glass', '27444a'), ('34504f', '1d2e34', '42554f', '2c454c')
    p = Planta((-205.39, -761.51), (.4089, .9126))
    floor = nivel(ref)
    G, D, H = 5, 27.5, 2.88
    C, T = D+30*H+.3, D+32*H+.3
    L, A = 42.1, 23.8
    plot = [tuple(q) for q in scene.data[ref]['points']]
    # Podium: turquoise bands on the south side and the south end of the west side; a cream garage front on the
    # east, photographed along its south half. The rest is plain.
    b = Bloque(ref, 'Planta baja Coral Reef', 0, G, crema, list(orient(Polygon(p.ring((2.2, -2.2), (L-2.2, -2.2), (L-2.2, 1-A), (L, 1-A), (L, -A), (2.2, -A))), 1).exterior.coords)[:-1], floor)
    b.finish(0, windows=False, units=0)
    b = Bloque(ref, 'Podio Coral Reef', G, D, crema, plot, floor, roof=('Concrete', 'b2ab9c'), soffit=sombra)
    for izq, der in (((0, 0), (L, 0)), ((L, 0), (L, -A))):
        f = b.cara_de(p.w(*izq), p.w(*der))
        W = f.width
        pisos_ = [(G+i*3.75, G+i*3.75+2.85) for i in range(6)]
        f.wall(agua, 0, W, G, D, [(.3, W-.3, hi, hi+.9) for _, hi in pisos_[:-1]], reveal=1.1, jamb=('Glass', '20282a'))
        for lo, hi in pisos_:
            f.quad(agua, 0, W, lo, hi, .1, b.mid)
            b.mid.face(agua, f.at(0, hi, 0), f.at(W, hi, 0), f.at(W, hi, .1), f.at(0, hi, .1))
            for i in range(1, round(W/3)):
                f.quad(('Metal', '2f8495'), i*W/round(W/3)-.03, i*W/round(W/3)+.03, lo, hi, .12, b.near)
            if hi < D-1:
                f.quad(('Glass', '15191a'), .3, W-.3, hi, hi+.9, -1.1)
        for y in (.5, 1):
            f.quad(ALUMINIO, 0, W, D+y-.03, D+y+.03, -.1, b.near)
        for i in range(round(W/1.6)+1):
            f.quad(ALUMINIO, min(W-.05, i*1.6), min(W-.05, i*1.6)+.05, D, D+1, -.1, b.near)
    # East garage front: six open decks in two bays beside the corner pier, with planting on the terrace above.
    f = b.cara_de(p.w(L, -A), p.w(0, -A))
    cubiertas = [(u0, u1, D-2.9-3.45*i-2.3, D-2.9-3.45*i) for i in range(6) for u0, u1 in ((4.2, 12.7), (14, 21.3))]
    f.wall(crema, 0, f.width, G, D, cubiertas, reveal=.9, jamb=sombra)
    for h in cubiertas:
        f.quad(('Glass', '1a1c1c'), *h, -.9)
        f.box(crema, h[0], h[1], h[2]-.02, h[2]+.12, -.12, .08, b.mid)
        f.quad(sombra, h[0], h[1], h[2]-.06, h[2]-.02, .02, b.near)
        b.near.face(('Concrete', '8f8778'), *[f.at(u, h[2]+.95, d) for u, d in ((h[0], -.5), (h[1], -.5), (h[1], -.42), (h[0], -.42))])
        f.box(('Metal', '8d9294'), h[0], h[1], h[2]+.9, h[2]+.95, -.5, -.44, b.near)
    for u in (3.9, 13.35):
        f.quad(sombra, u-.02, u+.02, G, D, .02, b.near)
    f.box(crema, 0, f.width, D, D+.9, -.25, .06, b.mid, True)
    for i in range(9):
        x, z = f.at(5.5+1.9*i, 0, -.9)[:2]
        bola(b.mid if i % 2 else b.near, (x, z), floor+D+1.1+.3*(i*7 % 3), .75+.12*(i*5 % 4), 7)
    b.finish(0, windows=False, units=0)
    f = b.cara_de(p.w(0, 0), p.w(L, 0))
    # Shaft below the crown: side bays stand 1.2 m behind the middle one.
    linea = [(3, -14.4), (4.2, -13.2), (10.6, -13.2), (11.8, -12), (30.3, -12), (31.5, -13.2), (37.9, -13.2), (39.1, -14.4)]
    cuerpo = [(0, -A), (0, -16.9), *linea, (L, -16.9), (L, -A)]
    b = Bloque(ref, 'Torre Coral Reef', D, C, crema, p.ring(*cuerpo), floor)
    ys = [D+.3+i*H for i in range(31)]
    o = frente(b, p.w(0, -12), p.w(L, -12))
    lin = [(u, v+12) for u, v in linea]
    for (a, c), (e, g) in zip(linea, linea[1:]):
        f = b.cara_de(p.w(a, c), p.w(e, g))
        f.quad(vidrio, 0, f.width, D, C)
        n = max(1, round(f.width/1.35))
        for y in ys[:30]:
            for i in range(n):
                if scene.rng.random() < .5:
                    f.quad(('Glass', scene.rng.choice(tonos)), f.width*i/n+.05, f.width*(i+1)/n-.05, y+.45, y+H-.4, .03, b.near)
                if i:
                    f.quad(('Metal', '5d7173'), f.width*i/n-.03, f.width*i/n+.03, y+.4, y+H-.35, .07, b.near)
            if y < D+17*H and f.width > 5:
                f.quad(('Metal', 'b9c0ba'), .2, f.width-.2, y+.95, y+1, .08, b.near)
    bandas(b, o, agua, lin, ys[:30], -.3, .38, .2)
    for y in ys[:30]:
        # Darker glass lip under each band.
        cinta(b.near, o, ('Metal', '236e7c'), paralela(lin, .02), y-.3, y-.2)
    for u, d in ((7.3, -1.2), (21, 0), (34.8, -1.2)):
        o.box(crema, u-.38, u+.38, D, C, d, d+.32, b.core)
    # Cream end walls: splayed edge with one slot under the roof, then the flat wall.
    for izq, der in (((0, -A), (0, -16.9)), ((0, -16.9), (3, -14.4)), ((39.1, -14.4), (L, -16.9)), ((L, -16.9), (L, -A))):
        f = b.cara_de(p.w(*izq), p.w(*der))
        f.quad(crema, 0, f.width, D, C)
    # East side, north to south as measured in two captures; the far south end repeats its north end.
    f = b.cara_de(p.w(L, -A), p.w(0, -A))
    W = f.width
    filas = pisos(D+.3, H, 30)
    m = lambda u0, u1: (W-u1, W-u0)
    cols = [(*m(u0, u1), s, h, n) for u0, u1, s, h, n in ((15.5, 17.6, .7, 2.45, 2), (17.75, 19.9, .7, 2.45, 2), (28.5, 30.5, .7, 2.45, 2), (30.65, 32.7, .7, 2.45, 2), (38.2, 41.2, .7, 2.45, 3))]
    balc = [(*m(u0, u1), D, C) for u0, u1 in ((1.9, 5.1), (5.9, 9.8), (10.7, 15), (33.4, 37.4))]
    ranura = (*m(22.8, 24.1), D, C-.4)
    pilas(b, f, crema, D, C, filas, cols, .25, marco=ALUMINIO, vidrio=('Glass', '2b2d30'), tonos=('3c4043', '55504a', '4a4f52'), huecos=[*balc, ranura])
    f.recess(('Concrete', '8d8373'), *ranura, -.9, 0)
    f.quad(HUECO, *ranura, -.9)
    for k, h in enumerate(balc):
        f.recess(sombra, *h, -1.5, 0)
        f.quad(HUECO, *h, -1.5)
        for y, _ in filas:
            if k > 1:
                faja(b.mid, f, crema, curvo(h[0], h[1], .75, .7, n=2), y-.2, y+.85, .12)
                placa(b.mid, f, sombra, curvo(h[0], h[1], .75, .7, n=2), y-.2, y-.05)
            else:
                banda(b.mid, f, crema, h[0], h[1], y-.2, y+.85, -.2, .05)
            banda(b.mid, f, sombra, h[0], h[1], y-.2, y, -1.5, -.2, False)
            marcos(b, f, (h[0], h[1], y+.1, y+2.3), -1.42, 3, ALUMINIO)
    for y, _ in filas:
        for u0 in (.15, 40.6):
            f.box(crema, *m(u0, u0+1.3), y+.5, y+2.3, 0, .35, b.near)
    # Crown: two storeys brought forward to one straight front.
    linea = [(3, -14.4), (4.2, -12), (37.9, -12), (39.1, -14.4)]
    c = Bloque(ref, 'Corona Coral Reef', C, T, crema, p.ring((0, -A), (0, -16.9), *linea, (L, -16.9), (L, -A)), floor, soffit=sombra)
    for (a, q), (e, g) in zip(linea, linea[1:]):
        f = c.cara_de(p.w(a, q), p.w(e, g))
        f.quad(vidrio, 0, f.width, C, T)
        marcos(c, f, (0, f.width, C+.4, T-.2), .07, max(2, round(f.width/1.35)), ('Metal', '5d7173'))
    bandas(c, o, agua, [(u, v+12) for u, v in linea], (C+.1, C+H, T-.05), -.25, .25, .2)
    for u in (8.7, 13, 18, 20.9, 23.6, 28.6, 33.2):
        o.box(crema, u-.33, u+.33, C+(H if u in (18, 23.6) else .3), T, 0, .28, c.mid)
    for izq, der in (((0, -16.9), (3, -14.4)), ((39.1, -14.4), (L, -16.9))):
        f = c.cara_de(p.w(*izq), p.w(*der))
        h = (1, 3.1, C+.3, C+.95)
        f.wall(crema, 0, f.width, C, T, [h], reveal=.5)
        f.quad(HUECO, *h, -.5)
    f = c.cara_de(p.w(L, -A), p.w(0, -A))
    hon = (*m(6.2, 14.6), C+.1, T)
    filas = pisos(C, H, 2)
    pilas(c, f, crema, C, T, filas, cols+[(*m(1.9, 5.1), .7, 2.45, 3)], .25, marco=ALUMINIO, vidrio=('Glass', '2b2d30'), huecos=[hon])
    f.recess(sombra, *hon, -2, 0)
    f.quad(HUECO, *hon, -2)
    for y, _ in filas:
        # Large solid balconies; their corners are only slightly rounded in the photo.
        linea_ = curvo(*m(9.8, 14.9), 1.35, .35, n=2)
        placa(c.mid, f, sombra, linea_, y-.2, y-.02)
        faja(c.mid, f, crema, linea_, y-.2, y+1.1, .14)
        f.box(crema, *m(6.2, 9.8), y-.1, y+1, -.2, .05, c.mid)
    # The roof edge comes forward over them with the same outline.
    placa(c.mid, f, sombra, linea_, T-.45, T-.3)
    faja(c.mid, f, crema, linea_, T-.45, T+.95, .14)
    c.finish(1, crema, False, 0)
    b.finish(0, windows=False, units=0)
    # Stair and lift head over the blank strip of the east side.
    k = Bloque(ref, 'Caja de escalera Coral Reef', T, T+8.2, crema, p.ring((18, -A), (18, -18.5), (26.3, -18.5), (26.3, -A)), floor)
    k.finish(.3, crema, False, 0)


# Unnamed tower beside Coral Reef --------------------------------------------
def celeste(ref='w146827047'):
    """White-banded tower of three wings with rounded dark window bays."""
    blanco, gris, sombra = ('Concrete', 'eeeeec'), ('Concrete', 'd5d6d5'), ('Concrete', 'bdbfbf')
    vidrio, tonos = ('Glass', '2a2a2c'), ('3d3b3a', '4c4742', '1c1e21', '36434c', '55504a')
    a, b_, c_, d_, e_, f_, g_, h_, i_, j_ = ((-191.45, -682.6), (-177.6, -681.76), (-173.78, -686.42), (-170.81, -692.26), (-165.03, -691.72), (-163.94, -703.23),
                                          (-202.2, -706.41), (-203.14, -697.01), (-194.86, -696.19), (-195.6, -688.87))
    floor = nivel(ref)
    H, B = 2.74, 13.7
    E = B+26*H

    def mirador(b, f, u0, u1, filas, r0=True, r1=True, d=.45, panes=4):
        """Projecting bay: dark glass wrapped by white parapet bands with rounded corners."""
        linea = curvo(u0, u1, d, min(d, .45), r0, r1, 2)
        f.quad(vidrio, u0+.1, u1-.1, filas[0][0], filas[-1][1], .1, b.core)
        cinta(b.mid, f, vidrio, paralela(linea, -.06), filas[0][0], filas[-1][1])
        for y, _ in filas:
            faja(b.mid, f, blanco, linea, y-.3, y+.5, .1)
            n = panes
            for i in range(n):
                s, t = u0+.5+(u1-u0-1)*i/n, u0+.5+(u1-u0-1)*(i+1)/n
                if scene.rng.random() < .6:
                    f.quad(('Glass', scene.rng.choice(tonos)), s+.04, t-.04, y+.54, y+H-.34, d-.04, b.near)
                f.quad(('Metal', '55585a'), s-.025, s+.025, y+.5, y+H-.3, d-.02, b.near)

    def fachadas(b, y0, filas, tramos):
        """The faces of one wing: v windows, m bays, l loggias, r slots."""
        y1 = filas[-1][1]
        for izq, der, piezas in tramos:
            f = b.cara_de(izq, der)
            W = f.width
            cols = [q[1:] for q in piezas if q[0] == 'v']
            hoyos = [q for q in piezas if q[0] == 'l']
            if cols:
                pilas(b, f, blanco, y0, y1, filas, cols, .22, marco=('Metal', '55585a'), vidrio=vidrio, tonos=tonos, huecos=[(q[1], q[2], filas[0][0]+.1, y1-.1) for q in hoyos])
            else:
                f.wall(blanco, 0, W, y0, y1, [(q[1], q[2], filas[0][0]+.1, y1-.1) for q in hoyos])
            for q in hoyos:
                h = q[1], q[2], filas[0][0]+.1, y1-.1
                f.recess(gris, *h, -1.2, 0)
                f.quad(HUECO, *h, -1.2)
                for y, _ in filas:
                    faja(b.mid, f, blanco, curvo(h[0], h[1], .5, .5, n=2), y-.2, y+.75, .1)
                    banda(b.mid, f, gris, h[0], h[1], y-.2, y, -1.2, .35, False)
            for q in piezas:
                if q[0] == 'm':
                    mirador(b, f, q[1], q[2], filas)
                if q[0] == 'r':
                    for y, _ in filas:
                        f.quad(('Glass', '1d1f21'), q[1], q[2], y+1.75, y+2.1, .02, b.near)
                        f.box(gris, q[1]-.05, q[2]+.05, y+2.1, y+2.16, 0, .1, b.near)

    sur = (a, b_, [('m', .05, 3.3), ('v', 4.05, 7.35, .3, 2.42, 4), ('v', 7.95, 10.7, .3, 2.42, 3), ('m', 10.75, 13.8)])
    tramos = [sur, (j_, a, [('m', .1, 3.6), ('l', 4, 7.3)]), (b_, c_, [('l', .3, 3.2), ('m', 3.4, 5.95)]), (c_, d_, [('m', .1, 3.2), ('v', 4.2, 5.8, .8, 2.3, 2)]),
              (i_, j_, [('m', .05, 2.7), ('v', 3.6, 4.5, 1.1, 2.1, 1)]), (h_, i_, [('l', .3, 2.3), ('m', 4.4, 8.2)]), (g_, h_, [('r', .4, 2.9), ('m', 3.5, 9.3)]),
              (d_, e_, [('v', 1, 2.9, .8, 2.3, 2), ('v', 3.5, 5.3, .8, 2.3, 2)]), (e_, f_, [('v', 1, 2.9, .8, 2.3, 2), ('m', 3.9, 7.7), ('v', 8.6, 10, .8, 2.3, 2)])]
    b = Bloque(ref, 'Base w146827047', 0, B, blanco, floor=floor)
    b.finish(0, windows=False, units=0)
    b = Bloque(ref, 'Torre w146827047', B, E, blanco, floor=floor, roof=sombra)
    filas = pisos(B, H, 26)
    fachadas(b, B, filas, tramos)
    # North side from one capture to the north-west: slots, windows and a loggia in the low east wing,
    # then blank walls that step up, and one rounded bay beside the blank west pier.
    f = b.cara_de(f_, g_)
    W = f.width
    h = 5.7, 8.5, B+.1, E-.1
    pilas(b, f, blanco, B, E, filas, [(2.6, 4.8, .75, 2.3, 3)], .22, marco=('Metal', '55585a'), vidrio=vidrio, tonos=tonos, huecos=[h])
    f.recess(gris, *h, -1.3, 0)
    f.quad(HUECO, *h, -1.3)
    for y, _ in filas:
        banda(b.mid, f, blanco, h[0], h[1], y-.25, y+.85, -.25, .04, False)
        f.quad(('Glass', '1d1f21'), .6, 1.9, y+1.75, y+2.15, .05, b.near)
    mirador(b, f, W-7.1, W-3.3, filas)
    b.finish(0, windows=False, units=0)
    f = b.cara_de(d_, e_)
    faja(b.mid, f, blanco, [(0, .05), (f.width, .05)], E-.3, E+.9, .15)
    f = b.cara_de(e_, f_)
    faja(b.mid, f, blanco, [(0, .05), (f.width, .05)], E-.3, E+.9, .15)
    for nombre, lo, hi, alto in (('bajo', 8.6, 10.6, 1), ('medio', 10.6, 13.4, 2)):
        q = b.cara_de(f_, g_)
        c = Bloque(ref, f'Escalón {nombre} w146827047', E, E+alto, blanco, [q.at(hi, 0)[:2], q.at(lo, 0)[:2], q.at(lo, 0, -7)[:2], q.at(hi, 0, -7)[:2]], floor, roof=sombra)
        c.finish(0, windows=False, units=0)
    # West wing: one storey more than the east wing.
    c = Bloque(ref, 'Ala oeste w146827047', E, E+H, blanco, [g_, h_, i_, q.at(13.4, 0, -9)[:2], q.at(13.4, 0)[:2]], floor, roof=sombra)
    uno = pisos(E, H, 1)
    fachadas(c, E, uno, [(g_, h_, [('r', .4, 2.9), ('m', 3.5, 9.3)])])
    f = c.cara_de(q.at(13.4, 0)[:2], g_)
    f.quad(blanco, 0, f.width, E, E+H)
    mirador(c, f, f.width-7.1, f.width-3.3, uno)
    c.finish(1.2, blanco, False, 0)
    # Crowns: two storeys that overhang the walls and step along the slanted corners.
    def corona(nombre, points, escalones, y0, oculto):
        """Overhanging top with rounded, stepped corners. No glass on the side named by `oculto`."""
        forma = Polygon(points)
        for t in escalones:
            forma = forma.union(Polygon(t).buffer(.01))
        forma = forma.buffer(.65, join_style='mitre').buffer(-.45).buffer(.45, quad_segs=2).simplify(.02)
        ring = list(orient(forma, 1).exterior.coords)[:-1]
        y1 = y0+2*H
        c = Bloque(ref, f'{nombre} w146827047', y0, y1, blanco, ring, floor, roof=sombra, soffit=('Concrete', 'c9cac9'))
        c.finish(1.15, blanco, False, 0)
        fuera = list(orient(forma.buffer(.06, join_style='mitre'), 1).exterior.coords)[:-1]
        for p, q in zip(fuera, fuera[1:]+fuera[:1]):
            m = (p[0]+q[0])/2, (p[1]+q[1])/2
            if min(dist(m, tuple(u+(v-u)*t/30 for u, v in zip(*oculto))) for t in range(-4, 35)) < 1.6 or dist(p, q) < .02:
                continue
            g = Front(c.core, c.near, p, q, floor)
            for k in (0, 1):
                y = y0+k*H+(.75 if k == 0 else .65)
                g.quad(vidrio, 0, g.width, y, y+1.45, 0, c.mid)
                n = round(g.width/1.3)
                for t in range(1, n):
                    g.quad(('Metal', '55585a'), g.width*t/n-.025, g.width*t/n+.025, y, y+1.45, .03, c.near)
                    if scene.rng.random() < .5:
                        g.quad(('Glass', scene.rng.choice(tonos)), g.width*(t-1)/n+.05, g.width*t/n-.05, y+.05, y+1.4, .015, c.near)
    x, z = (.99817, .0605), (-.0605, .99817)
    en = lambda p: (p[0]*x[0]+p[1]*x[1], p[0]*z[0]+p[1]*z[1])
    de = lambda u, v: (u*x[0]+v*z[0], u*x[1]+v*z[1])
    mitad = lambda p, q: tuple((u+v)/2 for u, v in zip(p, q))
    tercios = [(b_, mitad(b_, c_)), (mitad(b_, c_), c_), (c_, mitad(c_, d_)), (mitad(c_, d_), d_)]
    esc = [(p, de(en(p)[0], en(q)[1]), q) for p, q in ((j_, mitad(j_, a)), (mitad(j_, a), a))]+[(p, de(en(q)[0], en(p)[1]), q) for p, q in tercios]
    corona('Corona central', [i_, j_, a, b_, c_, d_], esc, E, (i_, d_))
    f = frente(b, h_, i_)
    tapa = lambda u, d: f.at(u, 0, d)[:2]
    corona('Corona oeste', [tapa(-.1, -5), tapa(8.3, -5), tapa(8.3, .5), tapa(4.9, .5), tapa(4.9, 0), tapa(2.4, 0), tapa(2.4, -.5), tapa(-.1, -.5)], [], E-H, (tapa(-.1, -5), tapa(8.3, -5)))


# Condominio Marbella --------------------------------------------------------
def marbella(ref='w383689287'):
    """Two equal slab wings with balconies to the south, corner bays and a penthouse under flat eaves."""
    claro, beige, marfil, sombra = ('Concrete', 'ece7dd'), ('Concrete', 'dccba9'), ('Concrete', 'f5f2ea'), ('Concrete', 'c6bda9')
    vidrio, tonos = ('Glass', '3a4247'), ('54646a', '2b3236', '66767a', '7d8a8b')
    floor = nivel(ref)
    G, H = 4.24, 2.935
    C = G+15*H
    T = C+3.7
    L, A = 21.6, 12.87
    filas = pisos(G, H, 15)
    for k, (o, s) in enumerate((((-226.5, -854.33), (-219.2, -833.99)), ((-205.76, -861.67), (-198.48, -841.31)))):
        p = Planta(o, (s[0]-o[0], s[1]-o[1]))
        nombre = ('poniente', 'naciente')[k]
        b = Bloque(ref, f'Planta baja {nombre} Marbella', 0, G, sombra, p.ring((.6, -.6), (.6, -A+.6), (18.4, -A+.6), (18.4, -.6)), floor)
        b.finish(0, windows=False, units=0)
        # Body with the south wall 2.7 m behind the balcony line.
        ring = [(0, 0), (0, -A), (L-4.4, -A), (L-2.9, -A), (18.9, -4.4), (L-.9, -4.4), (L-.9, -3.1), (L, -3.1), (L, 0)]
        ring = [(0, 0), (0, -A), (18.9, -A), (18.9, -4.4), (20.7, -4.4), (20.7, -3.1), (L, -3.1), (L, 0)]
        b = Bloque(ref, f'Ala {nombre} Marbella', G, C, claro, p.ring(*ring), floor)
        # West face, from its north end.
        f = b.cara_de(p.w(0, 0), p.w(L, 0))
        nicho = (4.3, 7.95, G+.3, C-.1)
        nicho2 = (10.35, 13.2, G+.3, C-.1)
        f.wall(claro, 0, L, G, C, [nicho, nicho2, (17.1, 17.95, G+.55, C-.45), (20.05, L, G, C)], reveal=.5)
        f.quad(('Glass', '262b2d'), 17.1, 17.95, G+.55, C-.45, -.5)
        for h, v0 in ((nicho, 5.3), (nicho2, 10.4)):
            f.quad(beige, *h, -.5)
            for y, _ in filas:
                w = (v0, h[1]-.1, y+1.05, y+2.45)
                f.quad(vidrio, *w, -.44, b.mid)
                if scene.rng.random() < .6:
                    f.quad(('Glass', scene.rng.choice(tonos)), *w, -.42, b.near)
                marcos(b, f, w, -.38, 3, ALUMINIO)
                f.box(marfil, h[0], h[1], y-.12, y+.1, -.5, -.05, b.mid)
                if scene.rng.random() < .35:
                    f.cooler(v0+.2+scene.rng.random()*1.2, y+.3, -.45)
            if h is nicho:
                f.box(marfil, 5.1, 5.25, h[2], h[3], -.5, -.02, b.mid)
                for y, _ in filas:
                    f.quad(('Concrete', '9f968a'), 4.35, 5.05, y+.3, y+2.6, -.45, b.near)
        for y, _ in filas:
            banda(b.mid, f, beige, 17.1, 17.95, y-.35, y+.55, -.5, -.05, False)
            marcos(b, f, (17.1, 17.95, y+.55, y+H-.35), -.42, 1, ALUMINIO)
            f.quad(('Concrete', 'bdb5a6'), 13.3, 17, y-.03, y+.03, .015, b.near)
            f.quad(('Concrete', 'bdb5a6'), 18, 19.6, y-.03, y+.03, .015, b.near)
        f.box(marfil, 19.65, 20, G, C, 0, .12, b.mid)
        # Corner bay: beige panels under a strip of high windows, on both streets.
        g = b.cara_de(p.w(L, 0), p.w(L, -3.1))
        for q, u0, u1, d in ((f, 20.05, L, -.02), (g, 0, 3.1, 0)):
            q.quad(beige, u0, u1, G, C, d)
            for y, _ in filas:
                w = (u0+.15, u1-.12, y+2.05, y+2.68)
                q.quad(('Glass', '24292b'), *w, d+.05, b.mid)
                marcos(b, q, w, d+.1, 3, ALUMINIO)
                q.box(marfil, u0-(.25 if q is g else 0), u1+(.25 if q is f else 0), y-.12, y+.1, d, .3, b.mid)
        g = b.cara_de(p.w(20.7, -3.1), p.w(20.7, -4.4))
        g.quad(marfil, 0, g.width, G, C)
        # South balconies: they alternate glazed and open storeys.
        g = b.cara_de(p.w(18.9, -4.4), p.w(18.9, -A))
        W = g.width
        g.wall(claro, 0, W, G, C, [(.6, W-.5, G+.05, C-.2)], reveal=.3)
        g.quad(('Glass', '30383b'), .6, W-.5, G+.05, C-.2, -.3)
        for i, (y, _) in enumerate(filas):
            g.box(marfil, .25, W, y-.18, y, 0, 2.45, b.mid, True)
            g.box(beige, .3, 2.6, y, y+.95, 2.2, 2.45, b.mid, True)
            g.box(claro, 3.05, W-.05, y, y+.95, 2.3, 2.5, b.mid, True)
            g.box(beige, .25, .4, y, y+.95, 0, 2.3, b.mid, True)
            g.box(beige, W-.15, W, y, y+.95, .9, 2.35, b.mid, True)
            for s in (2.68, 2.82, 2.95):
                g.quad(ALUMINIO, s, s+.03, y, y+.95, 2.3, b.near)
            if (i+k) % 5 in (0, 1, 3):
                hoja = (.4, W-.15, y+.95, y+H-.2)
                g.quad(('Glass', scene.rng.choice(('5f7076', '74858a', '48565b'))), *hoja, 2.3, b.mid)
                marcos(b, g, hoja, 2.36, 6, ALUMINIO)
                s = b.cara_de(p.w(18.9, -A), p.w(0, -A))
                x = frente(b, p.w(21.2, -A+.1), p.w(18.9, -A+.1))
                x.quad(('Glass', '3d494e'), 0, x.width, y+.95, y+H-.2, 0, b.mid)
                marcos(b, x, (0, x.width, y+.95, y+H-.2), .05, 2, ALUMINIO)
        # East face, from its south end: corner windows, blind panel, recessed kitchens, blind panel.
        f = b.cara_de(p.w(18.9, -A), p.w(0, -A))
        W = f.width
        z = L-W
        nicho = (8.5-z, 16-z, G+.3, C-.1)
        pilas(b, f, claro, G, C, filas, [(3.2-z, 4.35-z, .95, 2.6, 1)], .2, marco=ALUMINIO, vidrio=vidrio, tonos=tonos, antepecho=beige, huecos=[nicho])
        f.recess(claro, *nicho, -1, 0)
        f.quad(beige, *nicho, -1)
        f.box(marfil, 4.5-z, 4.75-z, G, C, 0, .15, b.mid)
        f.box(marfil, 16.05-z, 16.35-z, G, C, 0, .15, b.mid)
        for y, _ in filas:
            f.box(marfil, .1, 4.4-z, y-.12, y+.1, 0, .3, b.mid)
            f.box(marfil, nicho[0], nicho[1], y-.12, y+.1, -1, -.1, b.mid)
            f.quad(('Metal', '8f9492'), 8.6-z, 9.85-z, y+1, y+2.75, -.93, b.mid)
            for i in range(6):
                f.quad(('Metal', 'b9bcb8'), 8.6-z, 9.85-z, y+1.05+.28*i, y+1.2+.28*i, -.9, b.near)
            w = (10.15-z, 12.45-z, y+1, y+2.6)
            f.quad(vidrio, *w, -.93, b.mid)
            marcos(b, f, w, -.87, 3, ALUMINIO)
            # Folded corner window of the last kitchen bay.
            linea = [(12.85-z, -.95), (14.4-z, -.95), (15.9-z, -.12)]
            cinta(b.mid, f, beige, paralela(linea, .05), y+.1, y+1)
            cinta(b.mid, f, vidrio, linea, y+1, y+2.6)
            for (u, d), (v, e) in zip(linea, linea[1:]):
                for t in (.33, .66, .97):
                    cinta(b.near, f, ALUMINIO, [(u+(v-u)*t, d+(e-d)*t+.05), (u+(v-u)*t+.05, d+(e-d)*t+.05)], y+1, y+2.6)
        f.box(marfil, 9.95-z, 10.1-z, G+.3, C-.1, -1, -.1, b.mid)
        f.box(marfil, 12.5-z, 12.8-z, G+.3, C-.1, -1, -.1, b.mid)
        b.finish(0, windows=False, units=0)
        # Penthouse between two flat eaves.
        vuelo = p.ring((-.5, .8), (-.5, -A-.8), (L+.8, -A-.8), (L+.8, .8))
        prisma(b.core, marfil, vuelo, floor+C, floor+C+.95)
        c = Bloque(ref, f'Ático {nombre} Marbella', C+.95, T-.55, beige, p.ring((0, -.1), (0, -A+.1), (19.2, -A+.1), (19.2, -.1)), floor)
        f = c.cara_de(p.w(0, -.1), p.w(19.2, -.1))
        ven = [(5, 7.9, C+1.5, C+2.9), (10.3, 13.1, C+1.5, C+2.9), (16.6, 18, C+1.5, C+2.9)]
        f.wall(beige, 0, f.width, C+.95, T-.55, ven)
        for h in ven:
            f.window(*h, cols=4)
        f = c.cara_de(p.w(19.2, -A+.1), p.w(0, -A+.1))
        ven = [(.3, 6.4, C+1.05, T-.65), (6.8, 10.3, C+1.5, C+2.9), (10.8, 15, C+1.05, T-.65)]
        f.wall(beige, 0, f.width, C+.95, T-.55, ven, reveal=.5)
        for h, n in zip(ven, (8, 4, 1)):
            f.window(*h, reveal=.5, cols=n, glass=('Glass', '5d6c6c') if n > 1 else HUECO)
        f = c.cara_de(p.w(19.2, -.1), p.w(19.2, -A+.1))
        h = .3, f.width-.3, C+1.05, T-.65
        f.wall(beige, 0, f.width, C+.95, T-.55, [h])
        f.window(*h, cols=9, glass=('Glass', '5d6c6c'))
        c.finish(0, windows=False, units=0)
        if k:
            # The east wing leaves the south-west corner of its roof open between beams.
            V = -A*.45
            prisma(c.core, marfil, p.ring((-.5, .8), (-.5, -A-.8), (L+.8, -A-.8), (L+.8, V), (16.4, V), (16.4, .8)), floor+T-.55, floor+T)
            c.mid.bar(marfil, p.w((16.4+L+.8)/2, .6), p.e, L+.8-16.4, .4, floor+T-.55, floor+T-.02)
            c.mid.bar(marfil, p.w(L+.6, (V+.4)/2), (-p.e[1], p.e[0]), .4-V, .4, floor+T-.53, floor+T)
            c.mid.bar(marfil, p.w(L+.5, .6), p.e, .4, .4, floor+C+.95, floor+T-.55)
        else:
            prisma(c.core, marfil, vuelo, floor+T-.55, floor+T)
    for nombre, q in (('poniente', ((-220.77, -833.43), (-219.2, -833.99), (-223.82, -846.89), (-225.39, -846.34))), ('central', ((-211.7, -851.16), (-207.07, -838.29), (-198.48, -841.31), (-203.1, -854.2)))):
        b = Bloque(ref, f'Enlace {nombre} Marbella', 0, 3.4, claro, list(q), floor)
        if nombre == 'central':
            # Lobby between the wings: dark glazing with two doors.
            f = b.cara_de((-207.07, -838.29), (-198.48, -841.31))
            h = .4, f.width-.4, .05, 2.85
            f.wall(claro, 0, f.width, b.base, 3.4, [h], reveal=.3)
            f.quad(('Glass', '20272a'), *h, -.3)
            marcos(b, f, h, -.24, 7, ('Metal', '3a3f41'), .07, 1)
            f.box(('Metal', '3a3f41'), h[0], h[1], 2.15, 2.22, -.3, -.2, b.near)
            for u in (4.1, 4.5):
                f.box(ALUMINIO, u-.03, u+.03, .9, 1.5, -.2, -.14, b.near)
        b.finish(.3, marfil, False, 0)
    # Street side: a flat canopy on slim posts over the open parking porch of the west wing, then the blank
    # beam over the way in, and hedges before the glazed ground floor of the east wing.
    q = Planta((-226.5, -854.33), (7.3, 20.34))
    b = Bloque(ref, 'Pórtico Marbella', 2.72, 2.95, marfil, q.ring((18.2, 1.9), (26, 1.9), (26, -16.6), (18.2, -16.6)), floor)
    b.finish(0, windows=False, units=0)
    suelo = lambda u, v: scene.walk_y(*q.w(u, v))
    for v in (1.5, -4.6, -10.6, -16.2):
        b.mid.post(marfil, q.w(25.6, v), q.w(25.6, v), suelo(25.6, v)-.1, floor+2.74, .07, .07, 8)
    for v in (-2, -8, -13.6):
        b.near.bar(marfil, q.w(22.1, v), q.e, 7.6, .1, floor+2.56, floor+2.72)
    for u, v, largo, ancho, alto, color in ((21.9, 1.7, 7, .18, 1.65, marfil), (26, 1.6, .4, .3, 1.75, beige), (22.3, -5, 1.5, .5, 2.1, beige), (22.3, -12.9, 1.5, .35, 2.1, beige)):
        b.mid.bar(color, q.w(u, v), q.e, largo, ancho, suelo(u, v)-.2, suelo(u, v)+alto)
    f = frente(b, q.w(18.4, -.6), q.w(18.4, -12.2))
    for u0, u1 in ((.3, 4.1), (4.7, 7.9), (8.3, 11.4)):
        f.quad(HUECO, u0, u1, -.3, 2.6, .06, b.mid)
    f = frente(b, q.w(18.75, -22.6), q.w(18.75, -34.3))
    h = .5, f.width-.5, .1, 2.9
    f.quad(('Glass', '232a2d'), *h, .06, b.mid)
    marcos(b, f, h, .1, 8, ('Metal', '3a3f41'), .07, 1)
    viga = [q.w(u, v) for u, v in ((21.7, -13.4), (24.6, -13.4), (24.6, -21.6), (21.7, -21.6))]
    prisma(b.mid, marfil, viga, floor+2.98, floor+3.62)
    for v in (-13.8, -21.2):
        b.mid.post(marfil, q.w(24.4, v), q.w(24.4, v), suelo(24.4, v)-.1, floor+3, .08, .08, 8)
    seto([q.w(23.4, -23), q.w(23.4, -27.2)], .9, .7)
    seto([q.w(23.4, -29.4), q.w(23.4, -34.6), q.w(21, -35.2)], .9, .8, tono=1)
# Marinn Place ---------------------------------------------------------------
def marinn(ref='w382328026'):
    """White tower whose teal south-west front carries a stepped sandy screen and a slanted glazed crown."""
    blanco, arena, linea = ('Concrete', 'eef0ee'), ('Concrete', 'd9c6a2'), ('Metal', 'dfe9e6')
    teal, tonos, azul = ('Glass', '2f7d80'), ('3f9392', '256a70', '4ba39f', '1f5a62'), ('Glass', '3d6f86')
    E_, S_, W_, X_, N_ = (-639.41, -1314.26), (-658.57, -1291.19), (-680.76, -1309.37), (-679.79, -1310.54), (-661.61, -1332.44)
    floor = nivel(ref)
    H, D = 3.2, 15
    T = D+15*H
    # The teal front runs on down three more storeys than the windows of the other sides.
    Ds = D-3*H
    b = Bloque(ref, 'Base Marinn Place', 0, D, blanco, floor=floor)
    f = b.cara_de(W_, S_)
    f.wall(blanco, 0, f.width, b.base, D, [(1.3, 4.3, Ds+.2, D-.05)], reveal=.3)
    f.quad(azul, 1.3, 4.3, Ds+.2, D-.05, -.3)
    b.finish(0, windows=False, units=0)
    b = Bloque(ref, 'Torre Marinn Place', D, T, blanco, floor=floor, roof=('Concrete', 'bfc2c0'))
    filas = pisos(D, H, 15)
    # South-west: blue corner stack, stepped screen of nine windows, full-height teal strip, white pier.
    f = b.cara_de(W_, S_)
    W = f.width
    tira = 1.3, 4.3, D+.02, T-.4
    filas_ = pisos(Ds, H, 18)
    f.wall(blanco, 0, W, D, T, [tira], reveal=.3)
    f.quad(azul, *tira, -.3)
    for y, _ in filas_:
        f.box(blanco, 1.3, 4.3, y-.25, y+.3, -.3, .1, b.mid)
        marcos(b, f, (1.5, 4.1, y+.5, y+H-.45), -.22, 2, MARCO)
    # The teal wall bows out in plan: five chords, the first three behind the stepped sandy screen.
    nodos = [(5.2, .12), (10.6, .75), (15.9, .95), (21.1, .72), (23.4, .45), (25.5, .12)]
    planta = lambda u, d: f.at(u, 0, d)[:2]
    for color, y0, y1, t in ((linea, Ds-.02, Ds+.2, .12), (blanco, T-.15, T+.1, .12)):
        prisma(b.mid, color, [planta(u, d+t) for u, d in nodos]+[planta(25.5, -.1), planta(5.2, -.1)], floor+y0, floor+y1)
    for k, ((u0, d0), (u1, d1)) in enumerate(zip(nodos, nodos[1:])):
        g = frente(b, planta(u0, d0), planta(u1, d1))
        g.core, L_ = b.core, g.width
        g.quad(teal, 0, L_, Ds, T)
        m = max(1, round(L_/1.45))
        for y, _ in filas_:
            g.box(linea, 0, L_, y-.1, y+.16, 0, .12, b.mid, False)
            for i in range(m):
                u = L_*i/m
                g.quad(('Metal', 'a8c4c0'), u-.025, u+.025, y+.16, y+H-.1, .06, b.near)
                g.quad(('Metal', 'a8c4c0'), u+.03, u+L_/m-.03, y+1.05, y+1.09, .06, b.near)
                if scene.rng.random() < .4:
                    g.quad(('Glass', scene.rng.choice(tonos)), u+.04, u+L_/m-.04, y+.18, y+H-.12, .03, b.near)
        g.quad(('Glass', '8cc4be'), 0, L_, T+.1, T+1.15, .05, b.mid)
        g.box(linea, 0, L_, T+1.15, T+1.22, 0, .1, b.near)
        if k > 2:
            continue
        n = 16-k
        y1 = Ds+n*H-.35
        paso = L_/3
        hoyos = [(paso*i+.5, paso*i+1.28, Ds+1, Ds+(n-1)*H+2.6) for i in range(3)]
        g.wall(arena, 0, L_, Ds, y1, hoyos, .42, .36, part=b.core)
        for h in hoyos:
            g.quad(('Glass', '35494b'), *h, .06, b.mid)
            for i in range(n-1):
                banda(b.mid, g, arena, h[0], h[1], Ds+i*H+2.6, Ds+(i+1)*H+1, .06, .42, False)
            for i in range(n):
                g.quad(MARCO, h[0]+.36, h[0]+.41, Ds+i*H+1, Ds+i*H+2.6, .12, b.near)
                g.box(linea, h[0]-.08, h[1]+.08, Ds+i*H+.9, Ds+i*H+1, .42, .5, b.near)
        for i in range(1, n):
            g.quad(('Concrete', 'bfae8b'), 0, L_, Ds+i*H-.03, Ds+i*H+.03, .435, b.near)
        b.mid.face(arena, g.at(0, y1, 0), g.at(L_, y1, 0), g.at(L_, y1, .42), g.at(0, y1, .42))
        for u, lo in ((L_, Ds), (0, Ds)):
            q = [g.at(u, lo, .42), g.at(u, lo, 0), g.at(u, y1, 0), g.at(u, y1, .42)]
            b.mid.face(arena, *(q if u else reversed(q)))
    # South-east: two stacks beside the corner, the first with small rounded balconies, then three green glass strips.
    # The map splits this side in two along one line, so it is drawn as one front.
    f = frente(b, S_, E_)
    for i, edge in enumerate(b.edges):
        if all(abs((x-S_[0])*(E_[1]-S_[1])-(z-S_[1])*(E_[0]-S_[0]))/dist(S_, E_) < .1 for x, z, _ in (edge.at(0, 0), edge.at(edge.width, 0))):
            b.done.add(i)
    cols = [(2.2, 5.1, .25, 2.6, 2), (6.6, 8.7, .5, 2.75, 2)]
    franjas = [(u0, u1, D+2*H+.2, T-1.6) for u0, u1 in ((12.9, 15.5), (16.2, 18.4), (22.9, 27.2))]
    alto = filas[2:]
    pilas(b, f, blanco, D, T, alto, cols, .25, marco=('Metal', '8fb3a8'), vidrio=('Glass', '4f7f74'), tonos=('6ba08f', '33524e', '85b3a2', '27393a'), huecos=franjas)
    for h in franjas:
        cortina(b, f, ('Glass', '78a48d'), h, -.25, [y+e for y, _ in alto[1:] for e in (-.35, .55)], .9, ('Metal', 'a9c2b4'), ('8fb8a0', '5f8f7c', 'a3c7b0', '4d7a6c'), ('Metal', '6f9485'), .05)
    for y, _ in alto:
        balcon(b, f, blanco, 2, 5.3, y+.15, .8, .9, line=curvo(2, 5.3, .8, .5), paso=.6)
        f.box(blanco, 6.6, 8.8, y+.72, y+.84, 0, .12, b.near)
    # North-west: paired stacks beside the corner, then single ones, through trees in one capture.
    f = b.cara_de(N_, X_)
    W = f.width
    cols = [(W-26, W-23.6, .8, 2.6, 2), (W-20.8, W-18.4, .8, 2.6, 2), (W-13.8, W-12, .8, 2.6, 2), (W-9.3, W-7, .6, 2.6, 2), (W-5.4, W-3.1, .6, 2.6, 2)]
    pilas(b, f, blanco, D, T, filas, cols, .25, marco=MARCO, vidrio=azul, tonos=('5a8499', '355a6c', '7e9aa5'))
    for u in (W-6.5, W-10.2):
        f.box(blanco, u, u+.5, D, T, 0, .25, b.mid)
    b.finish(1, blanco, False, 0)
    # Crown: glazed screen under a falling white edge, with the plain lift block behind it.
    g = b.cara_de(W_, S_)
    y0, y1, y2 = T, T+7.4, T+5.3
    for d, back in ((-.15, False), (-.55, True)):
        pts = [(1, y0), (1, y1), (11.4, y2), (11.4, y0)]
        g.shape(blanco, list(reversed(pts)) if back else pts, d, b.core)
    b.core.face(blanco, g.at(1, y1, -.55), g.at(11.4, y2, -.55), g.at(11.4, y2, -.15), g.at(1, y1, -.15))
    b.core.face(blanco, g.at(1, y0, -.55), g.at(1, y1, -.55), g.at(1, y1, -.15), g.at(1, y0, -.15))
    b.core.face(blanco, g.at(11.4, y0, -.15), g.at(11.4, y2, -.15), g.at(11.4, y2, -.55), g.at(11.4, y0, -.55))
    g.shape(teal, [(2.4, y0+.9), (2.4, y1-1.3), (10.9, y2-.9), (10.9, y0+.9)], -.06, b.mid)
    for i in range(10):
        u = 2.4+8.5*i/9
        g.quad(MARCO, u-.04, u+.04, y0+.9, y1-1.3-(y1-y2-.4)*(u-2.4)/8.5, 0, b.near)
    for i in range(1, 6):
        y = y0+.9+i*.85
        g.quad(MARCO, 2.4, min(10.9, 2.4+8.5*max(.1, (y1-1.3-y)/(y1-y2-.4))) if y > y2-.9 else 10.9, y-.04, y+.04, .02, b.near)
    a, c = [g.at(u, 0, -3)[:2] for u in (10.9, 19.2)]
    k = Bloque(ref, 'Caja de ascensores Marinn Place', T, T+7.8, ('Concrete', 'e0ddd4'), [a, c, g.at(19.2, 0, -9.5)[:2], g.at(10.9, 0, -9.5)[:2]], floor)
    k.finish(.3, windows=False, units=0)
    a, c = [g.at(u, 0, -9.6)[:2] for u in (16.5, 27)]
    k = Bloque(ref, 'Cuarto de azotea Marinn Place', T, T+3.9, ('Concrete', 'e8e5dd'), [a, c, g.at(27, 0, -25)[:2], g.at(16.5, 0, -25)[:2]], floor)
    k.finish(.3, windows=False, units=0)


# Hyatt ----------------------------------------------------------------------
def hyatt(ref='w382328037'):
    """Pale hotel slab with corner turrets, tall window strips under the roof and arched double-height windows."""
    crema, marfil, sombra = ('Concrete', 'efeae0'), ('Concrete', 'f8f5ee'), ('Concrete', 'cfc8ba')
    vidrio, tonos = ('Glass', '35696a'), ('43807c', '2c5659', '4a8a86', '356a75', '28494d')
    hueso = ('Concrete', 'ddd2ba')
    p = Planta((-503.35, -1290.78), (40.18, 42.98))
    floor = nivel(ref)
    H, B = 3.1, 6.5
    R = B+11*H
    K, T = R+2.95, 54.6
    L, A = 58.84, 18.83
    verde, cafe = ('Metal', '86a98c'), ('Concrete', '9a8570')
    marco = ('Metal', '9fb0ac')
    # Each long front repeats the same half on both sides of a set-back middle with two glazed strips.
    C0, C1, F = 27.3, 32.2, 1.3
    planta = p.ring((0, 0), (C0, 0), (C0, -F), (C1, -F), (C1, 0), (L, 0), (L, -A), (C1, -A), (C1, F-A), (C0, F-A), (C0, -A), (0, -A))
    b = Bloque(ref, 'Torre Hyatt', 0, T, crema, planta, floor, roof=('Concrete', 'b5b0a5'))
    filas = pisos(B, H, 12)

    def tramo(f, u0, u1, cols, altas=True, arcos=False, hasta=T, cols_altas=None):
        """Part of a front: windows by storey, arches on two storeys and tall strips above."""
        cols_altas = cols if cols_altas is None else cols_altas
        filas_ = filas if not arcos else filas[:9]
        holes = [(a, c, K+.9, hasta-.9) for a, c in cols_altas] if altas else []
        if arcos:
            pares = [(cols[i][0], cols[i+1][1]) for i in range(0, len(cols), 2)]
            holes += [(a, c, filas[9][0]+.45, filas[10][1]-.15) for a, c in pares]
            holes += [(a, c, R+.8, R+2.5) for a, c in cols]
        pilas(b, f, crema, b.base if f in b.edges else B, hasta, filas_, [(a, c, .65, 2.62, 2) for a, c in cols], .22, 0, marco, u0, u1, holes, vidrio, tonos)
        for h in holes:
            tall = h[3]-h[2] > 6
            f.quad(vidrio, *h, -.22)
            if tall:
                n = round((h[3]-h[2])/1.55)
                marcos(b, f, h, -.15, 2, marco, rows=n)
                for i in range(n):
                    if scene.rng.random() < .4:
                        f.quad(('Glass', scene.rng.choice(tonos)), h[0]+.05, h[1]-.05, h[2]+(h[3]-h[2])*i/n+.05, h[2]+(h[3]-h[2])*(i+1)/n-.05, -.19, b.near)
            elif h[3]-h[2] > 3:
                marcos(b, f, h, -.15, 4, marco, rows=4)
                # Flat segmental head.
                n = 8
                arco = [(h[0]+(h[1]-h[0])*i/n, h[3]-.75*(2*i/n-1)**2) for i in range(n+1)]
                for (u, y), (v, z) in zip(arco, arco[1:]):
                    f.shape(crema, [(u, y), (u, h[3]), (v, h[3]), (v, z)] if u > h[0] and v < h[1] else [(u, y), (u, h[3]), (v, h[3]), (v, z)], .03, b.mid)
            else:
                marcos(b, f, h, -.15, 2, marco)

    torre = [(1.9, 3.35), (4.05, 5.5)]
    medio = [(7.95+1.97*i, 7.95+1.97*i+1.5) for i in range(6)]

    def mitad(f):
        """Turret bay, arched middle and second turret bay."""
        e = f.width/27.3
        tramo(f, 0, 7.6*e, [(a*e, c*e) for a, c in torre])
        tramo(f, 7.6*e, 19.7*e, [(a*e, c*e) for a, c in medio], True, True)
        tramo(f, 19.7*e, f.width, [((a+19.8)*e, (c+19.8)*e) for a, c in torre])
        for i in range(7):
            u = (7.72+1.97*i)*e
            f.box(marfil, u-.17, u+.17, K+.5, T+1, 0, .22, b.mid)
        # Small arched heads over the paired strips of the turrets.
        for a, c in [(a*e, c*e) for a, c in torre]+[((a+19.8)*e, (c+19.8)*e) for a, c in torre]:
            m, w = (a+c)/2, (c-a)/2
            f.shape(crema, [(a, T-.9), (c, T-.9), *[(m+w*cos(pi*i/6), T-1.55+.62*sin(pi*i/6)) for i in range(7)]], .03, b.near)
        f.box(marfil, 0, f.width, T-.15, T+.1, 0, .18, b.mid)

    # South-west: the glass neighbour hides most of the second half. North-east: both halves are photographed.
    for v in (0, -A):
        mitad(b.cara_de(p.w(0, v), p.w(C0, v)))
        mitad(b.cara_de(p.w(C1, v), p.w(L, v)))
        d = -F if v == 0 else F
        f = b.cara_de(p.w(C0, v+d), p.w(C1, v+d))
        W = f.width
        tiras = [(a, a+1.15, y0, y1) for a in (1.05, 2.7) for y0, y1 in ((B+.8, R+2), (R+2.7, T-2.2))]
        f.wall(hueso, 0, W, b.base, T, tiras, reveal=.2)
        for h in tiras:
            f.quad(('Glass', '3d7f86'), *h, -.2)
            marcos(b, f, h, -.13, 2, marco, .05, round((h[3]-h[2])/1.55))
        for a, c in ((C0, C0), (C1, C1)):
            b.cara_de(p.w(a, v), p.w(c, v+d)).quad(hueso, 0, F, b.base, T)
    # North-west end: window pairs on both sides of a tall glass strip over the entrance.
    f = b.cara_de(p.w(0, -A), p.w(0, 0))
    M = A/2
    pares = [(M-7.3, M-5.9), (M-5.15, M-3.75), (M+3.75, M+5.15), (M+5.9, M+7.3)]
    centro = (M-1.45, M+1.45, 11, T-1)
    hondo = [(a, c, K+.9, T-.9) for a, c in pares]
    pilas(b, f, crema, b.base, T, filas[2:], [(a, c, .8, 2.55, 2) for a, c in pares], .22, 0, marco, huecos=[centro, *hondo], vidrio=vidrio, tonos=tonos)
    for h in [centro, *hondo]:
        f.quad(('Glass', '2e6f8a') if h is centro else vidrio, *h, -.22)
        marcos(b, f, h, -.15, 3 if h is centro else 2, marco, rows=round((h[3]-h[2])/1.55))
    f.shape(marfil, [(M-2.6, T), (M, T+2.2), (M+2.6, T)], .05, b.mid)
    f.shape(marfil, [(M+2.6, T), (M, T+2.2), (M-2.6, T)], -.25, b.mid)
    # Entrance: a polished dark stone arch that stands out from the wall, pale capitals and two open door leaves.
    marmol, fondo = ('Concrete', '23282a'), ('Glass', '141a1c')
    arco = [(M+3.8*cos(pi-pi*i/16), 3.7+2.6*sin(pi*i/16)) for i in range(17)]
    dentro = [(M+2.35*cos(pi-pi*i/16), 3.3+1.75*sin(pi*i/16)) for i in range(17)]
    fuera, hueco = [(M-3.8, -.2), *arco, (M+3.8, -.2)], [(M-2.35, -.2), *dentro, (M+2.35, -.2)]
    f.shape(fondo, [(u, y) for u, y in hueco], .05, b.mid)
    for (a, y), (c, z), (e, w), (g, x) in zip(fuera, fuera[1:], hueco, hueco[1:]):
        b.mid.face(marmol, f.at(e, w, .4), f.at(a, y, .4), f.at(c, z, .4), f.at(g, x, .4))
        b.mid.face(marmol, f.at(a, y, .4), f.at(a, y, 0), f.at(c, z, 0), f.at(c, z, .4))
        b.mid.face(('Concrete', '343a3c'), f.at(e, w, .05), f.at(e, w, .4), f.at(g, x, .4), f.at(g, x, .05))
    arcada = [(M+3.05*cos(pi-pi*i/16), 3.5+2.15*sin(pi*i/16)) for i in range(17)]
    for (a, y), (c, z) in zip(arcada, arcada[1:]):
        b.near.face(('Concrete', '4d5557'), f.at(a, y-.04, .42), f.at(a, y+.04, .42), f.at(c, z+.04, .42), f.at(c, z-.04, .42))
    bronce = ('Metal', '8f8d7f')
    for e in (-1, 1):
        u = M+e*2.3
        b.near.solid(bronce, [f.at(u, .05, .1), f.at(u, .05, 1.3), f.at(u-e*.07, .05, 1.3), f.at(u-e*.07, .05, .1)], [f.at(u, .13, .1), f.at(u, .13, 1.3), f.at(u-e*.07, .13, 1.3), f.at(u-e*.07, .13, .1)])
        for d in (.1, 1.24):
            f.box(bronce, min(u, u-e*.07), max(u, u-e*.07), .05, 2.7, d, d+.07, b.near)
        f.box(bronce, min(u, u-e*.07), max(u, u-e*.07), 2.63, 2.7, .1, 1.3, b.near)
    f.box(bronce, M-2.3, M+2.3, 2.7, 2.8, .06, .16, b.near)
    for u in (M-3.95, M+2.2):
        f.box(marfil, u, u+1.75, 3.45, 3.72, .1, .52, b.mid)
    # Black window left of the door under a wall block that stands forward, and the joint lines.
    f.quad(VIDRIO, .4, 2.9, .8, 3.1, .06, b.mid)
    marcos(b, f, (.4, 2.9, .8, 3.1), .09, 1, ('Metal', '2b2f30'), .09)
    f.box(crema, -.05, 4.4, 5.1, 12.3, 0, .9, b.mid)
    for y in (1.9, 2.9, 3.9, 4.8):
        for u0, u1 in ((3, M-3.9), (M+3.9, A-.2)):
            f.quad(sombra, u0, u1, y-.025, y+.025, .02, b.near)
    q = [(M+7.1-1.7*cos(pi*i/8), 3.85+1.7*sin(pi*i/8)) for i in range(9)]
    for (a, y), (c, z) in zip(q, q[1:]):
        b.mid.face(('Concrete', '2c2f31'), f.at(a, y, .02), f.at(c, z, .02), f.at(c, z-.1, 1.3), f.at(a, y-.1, 1.3))
    f.shape(('Concrete', '2c2f31'), [(u, y-.1) for u, y in q], 1.3, b.mid)
    f.quad(('Concrete', 'd8cfbd'), M+6.2, M+8, .1, 2.6, .04, b.mid)
    # Green rail of the small terrace beside the awning.
    y = cota(f, M+7.5, 1.5)
    f.box(('Concrete', 'd8d0c0'), M+6, A-.1, y-.3, y+.3, 0, 1.6, b.mid)
    for u in [M+6+(A-.15-M-6)*i/3 for i in range(4)]:
        f.box(verde, u-.04, u+.04, y+.3, y+1.3, 1.45, 1.53, b.near)
    for h in (.45, 1.25):
        f.box(verde, M+6, A-.1, y+h-.03, y+h+.04, 1.46, 1.52, b.near)
    for i in range(3):
        u, w = M+6+(A-.15-M-6)*i/3, (A-.15-M-6)/3
        for g, h in ((y+.48, y+1.22), (y+1.22, y+.48)):
            f.shape(verde, [(u, g-.03), (u, g+.03), (u+w, h+.03), (u+w, h-.03)], 1.49, b.near)
    u0, u1, z0 = 2.2, M+6.6, 8
    f.box(crema, u0, u1, 6.8, 10.1, 0, z0, b.core, True)
    f.box(cafe, u0-.35, u1+.35, 10.1, 10.5, 0, z0+.35, b.mid, True)
    f.box(cafe, u0-.18, u1+.18, 9.8, 10.1, 0, z0+.18, b.mid, True)
    lados = [frente(b, f.at(u1, 0, z0)[:2], f.at(u1, 0, 0)[:2]), frente(b, f.at(u0, 0, z0)[:2], f.at(u1, 0, z0)[:2]), frente(b, f.at(u0, 0, 0)[:2], f.at(u0, 0, z0)[:2])]
    # The lattice runs on past the far end as an open cage.
    jaula = 1.8
    lados += [frente(b, f.at(u1, 0, z0)[:2], f.at(u1+jaula, 0, z0)[:2]), frente(b, f.at(u1+jaula, 0, z0)[:2], f.at(u1+jaula, 0, 1)[:2]), frente(b, f.at(u1, 0, 1)[:2], f.at(u1+jaula, 0, 1)[:2])]
    for k, s in enumerate(lados):
        W = s.width
        if k < 3:
            s.quad(('Concrete', '6f6a60'), 0, W, 6.82, 8.55, .06, b.mid)
        for y in (6.82, 8.45):
            s.box(verde, 0, W, y, y+.14, .06, .2, b.mid)
        n = round(W/2.2)
        for i in range(n):
            a, c = W*i/n, W*(i+1)/n
            s.box(verde, a, a+.14, 6.96, 8.45, .06, .18, b.near)
            m, y_0, y_1 = (a+c+.14)/2, 7.1, 8.32
            for x0, x1, lo, hi in ((a+.3, c-.16, y_0, y_0+.07), (a+.3, c-.16, y_1-.07, y_1), (a+.3, a+.37, y_0, y_1), (c-.23, c-.16, y_0, y_1), (m-.035, m+.035, y_0, y_1), (a+.3, c-.16, 7.675, 7.745)):
                s.quad(verde, x0, x1, lo, hi, .13, b.near)
            for s0, s1 in ((y_0+.05, y_1-.05), (y_1-.05, y_0+.05)):
                s.shape(verde, [(a+.3, s0-.045), (a+.3, s0+.045), (c-.16, s1+.045), (c-.16, s1-.045)], .15, b.near)
    # Coffered underside with two hanging bowl lamps.
    for a, c, d0, d1 in ((u0+.9, u1-.9, .9, 1.25), (u0+.9, u1-.9, z0-1.25, z0-.9), (u0+.9, u0+1.25, 1.25, z0-1.25), (u1-1.25, u1-.9, 1.25, z0-1.25)):
        f.box(('Concrete', 'b9a88c'), a, c, 6.66, 6.79, d0, d1, b.mid)
    for u in (M-2.6, M+3.6):
        x, z = f.at(u, 0, 4.4)[:2]
        b.near.post(('Metal', '3c3a36'), (x, z), (x, z), floor+5.45, floor+6.8, .025, .025, 5)
        b.mid.post(('Concrete', 'e9e2cf'), (x, z), (x, z), floor+4.05, floor+4.5, .22, .78, 12)
        b.near.post(('Metal', '2f2d2a'), (x, z), (x, z), floor+4.5, floor+4.57, .81, .81, 12)
        b.near.post(('Metal', '2f2d2a'), (x, z), (x, z), floor+3.97, floor+4.05, .1, .2, 8)
        for i in range(4):
            q = x+.78*cos(pi*i/2+.4), z+.78*sin(pi*i/2+.4)
            b.near.post(('Metal', '3c3a36'), q, (x, z), floor+4.55, floor+5.5, .018, .018, 4)
            b.near.tube(('Metal', '2f2d2a'), [(x+.24*cos(pi*i/2+.4), z+.24*sin(pi*i/2+.4), floor+4.05), (*q, floor+4.52)], .04, 4)
    # Plain cream wall beside the canopy, flush with the entrance. The map has no outline for this lower block: its width and
    # height come from two photos, its depth is an estimate.
    c = Bloque(ref, 'Cuerpo bajo Hyatt', 0, 16, crema, p.ring((0, 0), (0, 7.3), (11, 7.3), (11, 0)), floor)
    f = c.cara_de(p.w(0, 0), p.w(0, 7.3))
    f.quad(crema, 0, f.width, c.base, 16)
    for y in (1.9, 2.9, 3.9, 4.8):
        f.quad(sombra, 0, f.width, y-.025, y+.025, .02, c.near)
    c.finish(.4, windows=False, units=0)
    # South-east end: not photographed. The windows of the other end go on without the strip.
    f = b.cara_de(p.w(L, 0), p.w(L, -A))
    pilas(b, f, crema, b.base, T, filas, [(a, c, .8, 2.55, 2) for a, c in pares], .22, 0, marco, vidrio=vidrio, tonos=tonos)
    b.finish(1, marfil, False, 0)
    # Turrets with stepped shoulders and end posts.
    for nombre, u0, u1, v0, v1, y1 in (('esquina', 0, 7.6, -7, 0, 57.6), ('media', 19.7, 27.3, -6, 0, 56.5), ('media sur', 32.2, 39.6, -6, 0, 56.5), ('sur', L-7.4, L, -6.5, 0, 57.6),
                                            ('norte', 0, 7.6, -A, -A+6.5, 57.6), ('norte media', 19.7, 27.3, -A, -A+6, 56.5), ('naciente media', 32.2, 39.6, -A, -A+6, 56.5), ('naciente', L-7.4, L, -A, -A+6.5, 57.6)):
        t = Bloque(ref, f'Torrecilla {nombre} Hyatt', T, y1, crema, p.ring((u0+.9, v0), (u1-.9, v0), (u1-.9, v1), (u0+.9, v1)), floor)
        for c, d in (((u0, v1), (u1, v1)) if v1 == 0 else ((u1, v0), (u0, v0)),):
            g = t.cara_de(p.w((c[0]+d[0])/2-1, c[1]), p.w((c[0]+d[0])/2+1, c[1]))
            hs = [(g.width/2-1.75, g.width/2-.35, T+.6, T+1.9), (g.width/2+.35, g.width/2+1.75, T+.6, T+1.9)]
            g.wall(crema, 0, g.width, T, y1, hs)
            for h in hs:
                g.window(*h, glass=('Glass', '27474f'), frame=marco)
        t.finish(.3, marfil, False, 0)
        for u in (u0+1.6, u1-1.6):
            for v in (v0+.7, v1-.7):
                t.mid.bar(marfil, p.w(u, v), p.e, 1.3, 1.3, floor+y1, floor+y1+1.7)
        g = frente(t, p.w(u0+2.3, v1-.15), p.w(u1-2.3, v1-.15)) if v1 == 0 else frente(t, p.w(u1-2.3, v0+.15), p.w(u0+2.3, v0+.15))
        g.railing(ALUMINIO, 0, g.width, y1+.3, 1, 0, .5)
        for a in (u0, u1-.9):
            prisma(t.mid, crema, p.ring((a, v0), (a+.9, v0), (a+.9, v1), (a, v1)), floor+T, floor+T+(y1-T)*.55, False)




# Second wing of the Hyatt with its podium ------------------------------------
def tramo_de(b, p, q):
    """Front between two plan points, with a map from metres counted from p to its own left and right."""
    f = b.cara_de(p, q)
    flip = dist(f.at(0, 0)[:2], p) > dist(f.at(f.width, 0)[:2], p)
    return f, lambda a, c: (f.width-c, f.width-a) if flip else (a, c)


def moldura(part, f, color, path, lo, hi, d):
    """Cornice band along plan points, left to right as seen from the street, standing d metres out."""
    line = []
    for x, z in path:
        ox, oz = x-f.p[0], z-f.p[1]
        line.append((ox*f.a[0]+oz*f.a[1], ox*f.n[0]+oz*f.n[1]))
    faja(part, f, color, paralela(line, d), lo, hi, d)


def cornisa(b, f, path, top, k=1, claro=('Concrete', 'e6ddd0'), sombra=('Concrete', 'bdb2a5')):
    """Stepped cornice with a double groove line below it."""
    moldura(b.core, f, claro, path, top-.45*k, top, .85*k)
    moldura(b.mid, f, claro, path, top-.95*k, top-.45*k, .6*k)
    moldura(b.mid, f, sombra, path, top-1.5*k, top-.95*k, .32*k)
    for y in (2.05, 2.4) if k > .8 else (1.7,):
        moldura(b.near, f, sombra, path, top-y*k-.08, top-y*k, .1)


def arco(part, f, color, u0, u1, y0, y1, d=.0, n=10):
    """Wall-coloured filling between a low arch and the top of its rectangular opening."""
    pts = [(u0+(u1-u0)*i/n, y1-(y1-y0)*(2*i/n-1)**2) for i in range(n+1)]
    for (a, y), (c, z) in zip(pts, pts[1:]):
        top = [(a, y), (a, y1), (c, y1), (c, z)]
        f.shape(color, [q for i, q in enumerate(top) if dist(q, top[i-1]) > 1e-6], d, part)


def reja(b, f, verde, u0, u1, y0, y1, d, paso=1.05):
    """Terrace rail of square panels with crossed bars."""
    for lo, hi in ((y0, y0+.05), (y1-.06, y1)):
        f.box(verde, u0, u1, lo, hi, d-.05, d, b.mid, True)
    n = max(1, round((u1-u0)/paso))
    for i in range(n):
        a, c = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        m, lo, hi = (a+c)/2, y0+.1, y1-.1
        for g in (a+.03, m-.015, c-.06):
            f.quad(verde, g, g+.03, y0, y1, d-.02, b.near)
        f.quad(verde, a, c, (lo+hi)/2-.015, (lo+hi)/2+.015, d-.008, b.near)
        for s, e in ((lo, hi), (hi, lo)):
            f.shape(verde, [(a+.05, s-.02), (a+.05, s+.02), (c-.05, e+.02), (c-.05, e-.02)], d+.006, b.near)


def mata(b, points, y, r=.45):
    """Loose planting on a ledge: tufts of bent leaves, visible from both sides."""
    for i, p in enumerate(points):
        p = p[0]+scene.rng.uniform(-.25, .25)*r, p[1]+scene.rng.uniform(-.25, .25)*r
        r_, r = r, r*scene.rng.uniform(.75, 1.35)
        h = r*scene.rng.uniform(1.2, 2)
        for j in range(7):
            t = 2*pi*(j+scene.rng.uniform(-.3, .3))/7
            k = scene.rng.uniform(.55, 1.1)*r
            o, n = (cos(t), sin(t)), (-sin(t)*.13*r, cos(t)*.13*r)
            q = [(p[0]+o[0]*a*k, p[1]+o[1]*a*k, y+c*h) for a, c in ((.05, 0), (.55, .75), (1.15, .6+.35*(j % 2)))]
            left = [(x+n[0]*g, z+n[1]*g, v) for (x, z, v), g in zip(q, (.8, 1.5, 0))]
            right = [(x-n[0]*g, z-n[1]*g, v) for (x, z, v), g in zip(q, (.8, 1.5, 0))]
            hoja = ('Foliage', HOJA[(i+j) % 3])
            for side in ((left[0], left[1], right[1], right[0]), (left[1], left[2], right[1])):
                b.near.face(hoja, *side)
                b.near.face(hoja, *reversed(side))
        r = r_


def segunda(ref='w382352199', primera='w382328037'):
    """Second hotel wing: a slab over a corniced podium, its corner portico, the low arched front and the link to the first wing."""
    crema, marfil, hueso = ('Concrete', 'ece6db'), ('Concrete', 'f5f1e8'), ('Concrete', 'e4dccd')
    muro, bajo, sombra, blanco = ('Concrete', 'dfd6ca'), ('Concrete', 'c6bcb1'), ('Concrete', 'b0a59a'), ('Concrete', 'ebe7e0')
    vidrio, tonos, marco = ('Glass', '35706f'), ('5a9a90', '2c5b63', '4a8f86', '347c93', '3f8581'), ('Metal', 'a5b2ae')
    verde, jardinera = ('Metal', '86a98c'), ('Concrete', 'd8d0c4')
    p = Planta((-483.7, -1324.31), (53.31, -12.3))
    h = Planta((-503.35, -1290.78), (40.18, 42.98))
    # Heights were solved over the floor of the first wing. The map ground here lies 1 m higher than in the photos.
    floor = nivel(primera)+1
    PO, P1, TE, L = 21.7, 51.2, 40.6, 34.5
    PT, T, H, F0 = 16.05, 41.35, 2.75, 16.75  # T is the roof; the parapet ends .9 higher
    B_, C_ = (-424.82, -1334.85), (-410.76, -1318.05)
    e = ((C_[0]-B_[0])/21.91, (C_[1]-B_[1])/21.91)
    ch = lambda s, d=0: (B_[0]+e[0]*s+e[1]*d, B_[1]+e[1]*s-e[0]*d)
    w = p.w
    E0, R1, R2, D_ = ch(1.45), w(56.5, 6.7), w(52.3, 4.3), (-441.04, -1289.66)

    # Podium ------------------------------------------------------------------
    ring = [w(PO, 0), w(P1, 0), R2, R1, E0, C_, D_, w(PO, 38.5)]
    # The ground floor opens in a deep porch under the whole canopy. The storeys above keep a shallow recess.
    S1, S2 = w(47.4, 5.4), w(58.3, 9.6)
    b = Bloque(ref, 'Planta baja segunda torre Hyatt', 0, 5.3, muro, [w(PO, 0), w(P1, 0), S1, S2, E0, C_, D_, w(PO, 38.5)], floor)
    suelo = max(cota_de(q, floor) for q in (w(P1, 0), E0))+.03
    prisma(b.mid, ('Concrete', 'b9aea2'), [w(P1, 0), S1, S2, E0], floor+suelo-.4, floor+suelo-.02, False)
    f = b.cara_de(S1, S2)
    W = f.width
    fondo = (.15, W-.15, suelo, 4.95)
    f.wall(muro, 0, W, b.base, 5.3, [fondo], reveal=.15)
    f.quad(('Glass', '22292c'), *fondo, -.15)
    bronce = ('Metal', '4b4540')
    for i in range(12):
        u = fondo[0]+(fondo[1]-fondo[0])*i/11
        f.box(bronce, u-.04, u+.04, suelo, 4.95, -.15, -.05, b.near)
    f.box(('Concrete', '5a3f38'), fondo[0], fondo[1], suelo+2.35, suelo+3.3, -.15, .02, b.mid)
    for i in (5, 6):
        u, a = fondo[0]+(fondo[1]-fondo[0])*i/11, (fondo[1]-fondo[0])/11
        f.quad(('Glass', '55666b'), u+.08, u+a-.08, suelo+.1, suelo+2.25, -.12, b.mid)
        for lo, hi in ((suelo+.06, suelo+.14), (suelo+2.2, suelo+2.28)):
            f.quad(('Metal', 'c9ccca'), u+.05, u+a-.05, lo, hi, -.1, b.near)
        s = u+(a-.16 if i == 5 else .12)
        f.box(('Metal', 'c9ccca'), s, s+.04, suelo+.85, suelo+1.35, -.06, 0, b.near)
    b.finish(0, windows=False, units=0)
    b = Bloque(ref, 'Podio segunda torre Hyatt', 5.3, PT-.02, muro, ring, floor, roof=('Concrete', 'b5b0a5'), soffit=('Concrete', 'bdb2a5'))
    f, r = tramo_de(b, w(PO, 0), w(P1, 0))
    norte = f
    f.quad(muro, 0, f.width, b.base, PT-.02)
    for y in (10.1, 12.6):
        f.quad(sombra, 0, f.width, y-.02, y+.02, .02, b.near)
    # Flat raised frame round the wall between the two cornices.
    for a, c, y0, y1 in ((0, 1.9, 7, 13.6), (f.width-1.9, f.width, 7, 13.6)):
        f.box(muro, a, c, y0, y1, 0, .14, b.mid)
    cornisa(b, norte, [C_, E0, R1, R2, w(P1, 0), w(PO, 0), w(PO, 26)], PT)
    # Recess behind the portico: dark glass on the upper storey and a tan awning over the terrace.
    f, r = tramo_de(b, R2, R1)
    W = f.width
    f.wall(muro, 0, W, b.base, PT-.02, [(.35, W-.35, 7.9, 10.6)], reveal=.2)
    for hole, cols in (((.35, W-.35, 7.9, 10.6), 4),):
        f.quad(('Glass', '1f2c31'), *hole, -.2)
        marcos(b, f, hole, -.14, cols, ('Metal', '5b5148'), .07)
    for a, c in ((P1, R2), (R1, E0)):
        f2, _ = tramo_de(b, w(P1, 0) if a == P1 else a, c)
        alta = (.35, f2.width-.35, 7.9, 10.6)
        f2.wall(muro, 0, f2.width, b.base, PT-.02, [alta], reveal=.2)
        f2.quad(('Glass', '1f2c31'), *alta, -.2)
        marcos(b, f2, alta, -.14, 4, ('Metal', '5b5148'), .07)
    f, r = tramo_de(b, E0, C_)
    f.quad(muro, 0, f.width, b.base, PT-.02)
    a, c = r(.0, 3.7)
    f.box(muro, a, c, 6.9, PT-.5, 0, .3, b.mid, True)
    for y in (10.1, 12.6):
        f.quad(sombra, 0, f.width, y-.02, y+.02, .02, b.near)
    b.finish(0, windows=False, units=0)
    # Flared blocks on the two cornice corners beside the portico.
    for q in (w(P1-.9, .9), ch(2.6, -.9)):
        b.mid.bar(muro, q, p.e, 2, 2, floor+PT, floor+PT+.45)
        b.mid.post(muro, q, q, floor+PT+.45, floor+PT+1.75, .62, 1.15, 4)

    # Lower front with arched planting niches, along both streets.
    def nichos(nombre, ring_, p0, q0, nichos_, otros, flecha=.8, alto=5.3):
        c = Bloque(ref, nombre, 0, 5.9, bajo, ring_, floor)
        f, r = tramo_de(c, p0, q0)
        holes, suelo = [], []
        for a, d in nichos_+otros:
            u0, u1 = r(a, d)
            y = cota(f, (u0+u1)/2, .4)
            holes.append((u0, u1, y+.02, alto))
            suelo.append(y)
        f.wall(bajo, 0, f.width, c.base, 5.9, holes, reveal=.7)
        for i, (hole, y) in enumerate(zip(holes, suelo)):
            arco(c.mid, f, bajo, hole[0], hole[1], alto-flecha, alto, .012)
            if i < len(nichos_):
                f.quad(muro, *hole, -.7)
                f.box(jardinera, hole[0], hole[1], y-.3, y+.95, -.68, -.06, c.mid)
                n = round((hole[1]-hole[0])/.42)
                mata(c, [f.at(hole[0]+.3+(hole[1]-hole[0]-.6)*k/(n-1), 0, -.36)[:2] for k in range(n)], floor+y+.93, .3)
        c.finish(0, windows=False, units=0)
        return c, f, r, holes[len(nichos_):], suelo[len(nichos_):]
    c, f, r, (roja, garaje), (y, yg) = nichos('Arcada norte segunda torre Hyatt', p.ring((20.4, -.84), (49.6, -.84), (49.6, .1), (20.4, .1)), w(20.4, -.84), w(49.6, -.84), [(20.7, 24.4), (14.1, 19.3)], [(7.2, 13.5), (2.3, 6.8)])
    moldura(c.core, f, muro, [w(49.6, .1), w(49.6, -.84), w(20.4, -.84), w(20.4, 2)], 6.45, 6.87, .55)
    moldura(c.mid, f, bajo, [w(49.6, .1), w(49.6, -.84), w(20.4, -.84), w(20.4, 2)], 5.9, 6.45, .28)
    moldura(c.near, f, sombra, [w(49.6, .1), w(49.6, -.84), w(20.4, -.84), w(20.4, 2)], 5.55, 5.63, .06)
    f.quad(HUECO, *garaje, -.7)
    f.quad(sombra, garaje[0], garaje[1], yg+2.5, 5.3, -.66, c.mid)
    # Side entrance: pale double door, planters, red drum awning under a gilded arch. No lettering.
    f.quad(muro, *roja, -.7)
    u0, u1 = roja[:2]
    m = (u0+u1)/2
    oro, rojo = ('Metal', 'c9a24a'), ('Concrete', '8e2f2a')
    for s in (-1, 1):
        a, d = sorted((m, m+s*1.05))
        f.box(('Metal', 'e8e4da'), a, d, y+.05, y+2.5, -.7, -.58, c.mid)
        for lo, hi in ((y+.2, y+1.1), (y+1.2, y+2.35)):
            f.quad(('Glass', '262b2d'), a+.16, d-.16, lo, hi, -.56, c.near)
        a, d = sorted((m+s*1.5, m+s*3.05))
        f.box(jardinera, a, d, y-.3, y+.75, -.65, .1, c.mid)
        mata(c, [f.at(a+.35+.42*k, 0, -.25)[:2] for k in range(3)], floor+y+.72, .38)
    n = 10
    curva = [(m-3.1+6.2*i/n, 1.5-1.1*(2*i/n-1)**2) for i in range(n+1)]
    for (a, d), (s, t) in zip(curva, curva[1:]):
        za, zs = [3.95+.75*(1-(2*(v-m)/6.2)**2) for v in (a, s)]
        c.mid.face(rojo, f.at(s, 3.35, t), f.at(a, 3.35, d), f.at(a, za, d), f.at(s, zs, t))
        c.mid.face(oro, f.at(s, zs, t+.06), f.at(a, za, d+.06), f.at(a, za+.75, d+.06), f.at(s, zs+.75, t+.06))
        c.mid.face(('Metal', '9d7f77'), f.at(s, zs+.18, t+.08), f.at(a, za+.18, d+.08), f.at(a, za+.57, d+.08), f.at(s, zs+.57, t+.08))
        c.mid.face(oro, f.at(a, za+.75, d+.06), f.at(a, za+.75, 0), f.at(s, zs+.75, 0), f.at(s, zs+.75, t+.06))
        c.mid.face(('Concrete', '6e2522'), f.at(a, 3.35, d), f.at(s, 3.35, t), f.at(s, 3.35, 0), f.at(a, 3.35, 0))
    for s in (-1, 1):
        a, d = sorted((m+s*3.1, m+s*3.5))
        f.box(oro, a, d, 3, 4.7, 0, .46, c.mid, True)
    a, d = r(25.4, 28.3)
    f.panel(('Concrete', '3f86b8'), a, d, 2.6, 5.1)
    c, f, r, _, _ = nichos('Arcada este segunda torre Hyatt', [ch(7.4), ch(21.9), ch(21.9, 1.5), ch(7.4, 1.5)], ch(7.4, 1.5), ch(21.9, 1.5), [(1.2, 5.7), (6.7, 12.2)], [])
    line = [ch(21.9), ch(21.9, 1.5), ch(7.4, 1.5), ch(7.4)]
    moldura(c.core, f, muro, line, 6.45, 6.87, .55)
    moldura(c.mid, f, bajo, line, 5.9, 6.45, .28)
    moldura(c.near, f, sombra, line, 5.55, 5.63, .06)

    # Corner portico: canopy with a gilded edge and plain bands of orange and ochre, no lettering.
    K = [w(61, 4.6), w(60, 1.2), w(53.7, -1.5), w(50.25, .05)]
    tapa = [*K, w(51.3, .4), R2, R1, E0]
    k = scene.part('Edificios', f'Pórtico segunda torre Hyatt · {ref}')
    km, kn = [scene.part('Detalle de fachadas', f'{n_} Pórtico segunda torre Hyatt · {ref}') for n_ in ('Mid', 'Near')]
    prisma(k, ('Concrete', 'a89c8e'), tapa, floor+5.32, floor+7.3)
    naranja, ocre = ('Concrete', 'd58a55'), ('Concrete', 'e3b765')
    for a, d in zip(K, K[1:]):
        f = Front(k, kn, d, a, floor)
        f = f if (f.n[0]*(a[0]-w(56, 4)[0])+f.n[1]*(a[1]-w(56, 4)[1])) > 0 else Front(k, kn, a, d, floor)
        W = f.width
        f.box(oro, 0, W, 5.25, 5.95, 0, .1, km, True)
        f.box(marfil, 0, W, 5.95, 6.05, 0, .16, km, True)
        f.box(naranja, 0, W, 6.05, 7.62, 0, .07, km, True)
        f.box(marfil, 0, W, 7.62, 7.74, 0, .14, km, True)
        f.quad(ocre, 0, W, 6.05, 6.5, .09, km)
        f.quad(marfil, 0, W, 6.5, 6.56, .1, kn)
        f.quad(('Concrete', 'b9603f'), 0, W, 7.3, 7.36, .09, kn)
    for a, d in zip(K, K[1:]):
        km.bar(('Metal', '4b4540'), tuple((s+t)/2 for s, t in zip(a, d)), tuple((t-s)/dist(a, d) for s, t in zip(a, d)), dist(a, d)-.2, .05, floor+8.55, floor+8.61)
    # Terrace awning over the whole canopy: dark frame, pale underside.
    toldo, claro = ('Concrete', '57504a'), ('Concrete', 'd3b27c')
    alto = [(*w(52.9, 3.7), floor+11.6), (*w(56.2, 5.9), floor+11.6)]
    borde = [(*q, floor+10.45) for q in (w(60.3, 4.3), w(59.5, 1.7), w(54, -.8), w(51, .45))]
    for cara in ((alto[1], borde[0], borde[1]), (alto[0], alto[1], borde[1], borde[2]), (alto[0], borde[2], borde[3])):
        u, v = [[t-s_ for s_, t in zip(cara[0], cara[i])] for i in (1, 2)]
        sube = u[1]*v[0]-u[0]*v[1] < 0
        techo = cara if sube else tuple(reversed(cara))
        km.face(toldo, *techo)
        km.face(claro, *[(x, z, y-.06) for x, z, y in reversed(techo)])
    for a, d in zip(borde, borde[1:]):
        km.tube(toldo, [a, d], .07, 4)
        for i in range(4):
            x, z = [s_+(t-s_)*i/3 for s_, t in zip(a[:2], d[:2])]
            fin = min(alto, key=lambda q_: dist(q_[:2], (x, z)))
            kn.tube(toldo, [(x, z, a[2]-.1), (*fin[:2], fin[2]-.1)], .035, 4)
    for q in borde:
        km.post(toldo, q[:2], q[:2], floor+7.3, q[2], .05, .05, 5)
    # Pale wall block with a door on the east side, and a round ceiling light panel.
    c = Bloque(ref, 'Pórtico lado este segunda torre Hyatt', 0, 5.3, muro, p.ring((58.5, 1.75), (60.3, 2.45), (60.9, 4.6), (58.9, 9.4), (56.4, 8.6)), floor)
    f = c.cara_de(w(58.5, 1.75), w(60.3, 2.45))
    u = f.width/2
    f.quad(('Concrete', 'd2c8ba'), u-.5, u+.5, suelo, suelo+2.1, .02, c.mid)
    f.box(sombra, u-.56, u+.56, suelo+2.1, suelo+2.17, 0, .05, c.near)
    f.quad(('Glass', '2b3336'), u-.8, u+.8, suelo+2.6, suelo+3.7, .03, c.mid)
    c.finish(0, windows=False, units=0)
    q = w(56.2, 2.6)
    km.bar(('Concrete', 'e9dfc2'), q, p.e, 1.6, 1.1, floor+5.24, floor+5.31)

    # Tower -------------------------------------------------------------------
    A, M0, M1 = TE-PO, 26, 33.1
    F = 1.3
    planta = [w(PO, 0), w(TE, 0), w(TE, L), w(PO+F, L), w(PO+F, M0), w(PO, M0)]
    b = Bloque(ref, 'Segunda torre Hyatt', PT, T, crema, planta, floor, roof=('Concrete', 'b5b0a5'))
    filas = pisos(F0, H, 8)
    ALTO, BAJO = .45, 2.1
    G0, G1 = F0+5*H+1.05, T-.25

    def cabeza(f, tiras):
        """Three-storey glazing of an end bay with its sill rail."""
        for a, c in tiras:
            hole = (a, c, G0, G1)
            f.quad(vidrio, *hole, -.3)
            marcos(b, f, hole, -.22, 2, marco, .05, 6)
            for i in range(6):
                if scene.rng.random() < .5:
                    f.quad(('Glass', scene.rng.choice(tonos)), a+.05, c-.05, G0+(G1-G0)*i/6+.05, G0+(G1-G0)*(i+1)/6-.05, -.27, b.near)
        f.box(marfil, tiras[0][0]-.25, tiras[-1][1]+.25, G0-.3, G0-.05, 0, .16, b.mid)

    def costado(f, r, largo, extremos):
        """Long front: end bays with two windows and tall glazing, bays between projecting piers."""
        cols, altas, tramos = [], [], []
        for s in extremos:
            g_ = (lambda a, c: (a, c)) if s == 0 else (lambda a, c: (largo-c, largo-a))
            cols.append([tuple(r(*g_(a, c))) for a, c in ((1.6, 4.7), (5.3, 8.9))])
            altas.append(sorted(r(*g_(a, c)) for a, c in ((1.9, 3.35), (3.75, 5.2), (5.55, 7), (7.4, 8.85))))
            tramos.append(r(*g_(0, 9.85)))
        for c_, t_, (u0, u1) in zip(cols, altas, tramos):
            pilas(b, f, crema, PT, T, filas[:5], [(a, c, ALTO, BAJO, 3) for a, c in c_], .3, 0, marco, u0, u1, [(a, c, G0, G1) for a, c in t_], vidrio, tonos)
            cabeza(f, t_)
        u0, u1 = r(9.85, 24.65)
        vanos = [r(a+1.2, a+4.84) for a in (9.85, 14.78, 19.72)]
        # Sunken bays: the wall between the ribs lies .4 m back, and the glass runs from rib to rib.
        pilas(b, f, crema, PT, T, filas, [(a, c, .4, 2.4, 3) for a, c in vanos], .15, -.4, marco, u0, u1, (), vidrio, tonos)
        f.box(crema, u0, u1, T-.4, T, -.4, 0, b.core)
        for s in (9.85, 14.78, 19.72, 24.65):
            a, c = r(s-.05, s+1.15)
            f.box(crema, a, c, PT, T+.92, -.4, .42, b.core if s in (9.85, 24.65) else b.mid)
            f.box(sombra, (a+c)/2-.35, (a+c)/2+.35, PT+.1, PT+.75, .42, .62, b.near, True)
        for s in (.05, 9.9, 24.7):
            a, c = r(s+.05, s+1.15)
            m = (a+c)/2
            f.box(crema, m-.5, m+.5, T, T+2, -.75, .3, b.mid, True)
            f.box(marfil, m-.62, m+.62, T+1.65, T+1.85, -.87, .42, b.near, True)
            q = f.at(m, 0, -.225)[:2]
            b.mid.post(crema, q, q, floor+T+2, floor+T+2.85, .6, .1, 4)
        f.box(marfil, 0, f.width, T+.5, T+.7, 0, .1, b.near)

    f, r = tramo_de(b, w(TE, 0), w(TE, L))
    costado(f, r, L, (0, 1))
    f, r = tramo_de(b, w(PO, 0), w(PO, M0))
    costado(f, r, L, (0,))
    f.quad(crema, *r(24.65, M0), PT, T)
    for a, c in ((1.6, 4.7), (5.3, 8.8)):
        f.louvres(*r(a, c), 16.18, 16.95, .05, .03, ('Metal', 'b9b2a6'), .2)
    f, r = tramo_de(b, w(PO, M0), w(PO+F, M0))
    f.quad(crema, 0, f.width, PT, T)
    # Set-back end beside the link, with a glazed strip at each side.
    f, r = tramo_de(b, w(PO+F, M0), w(PO+F, L))
    tiras = [(*r(a, c), F0+.4, T-3.2) for a, c in ((.6, 1.8), (5.7, 6.9))]
    f.wall(hueso, 0, f.width, PT, T, tiras, reveal=.2)
    for t_ in tiras:
        f.quad(('Glass', '3d7f86'), *t_, -.2)
        marcos(b, f, t_, -.13, 2, marco, .05, 14)
    # North end: two narrow window stacks on both sides of an overhanging shaft with one blue strip.
    f, r = tramo_de(b, w(PO, 0), w(TE, 0))
    a0, a1 = A/2-3.15, A/2+3.15
    for s0, s1, c_ in ((0, a0, ((1.9, 3), (3.9, 5))), (a1, A, ((A-5, A-3.9), (A-3, A-1.9)))):
        c_ = sorted(r(*q) for q in c_)
        pilas(b, f, crema, PT, T, filas[:5], [(a, c, ALTO, BAJO, 1) for a, c in c_], .25, 0, marco, *r(s0, s1), [(a-.15, c+.15, G0, G1) for a, c in c_], vidrio, tonos)
        cabeza(f, [(a-.15, c+.15) for a, c in c_])
    u0, u1 = r(a0, a1)
    f.quad(crema, u0, u1, PT, T)
    m, Y0, Y1 = (u0+u1)/2, 16.35, T+1.55
    franja = (m-1.05, m+1.05, 18.3, 41.1)
    f.wall(crema, u0, u1, Y0, Y1, [franja], 1.25, .15)
    f.quad(('Glass', '3a86ae'), *franja, 1.1)
    for i in range(9):
        y = franja[2]+(franja[3]-franja[2])*i/8
        for d in (-.09, .09):
            if franja[2] < y+d < franja[3]:
                f.quad(('Metal', '2f5f78'), franja[0], franja[1], y+d-.025, y+d+.025, 1.13, b.near)
        if i < 8 and i % 3 == 1:
            f.quad(('Glass', '5aa3c6'), franja[0]+.04, franja[1]-.04, y+.12, y+2.7, 1.12, b.near)
    for s, o in ((u0, 1), (u1, 0)):
        q = [f.at(s, Y0, 0), f.at(s, Y0, 1.25), f.at(s, Y1, 1.25), f.at(s, Y1, 0)]
        b.core.face(crema, *(reversed(q) if o else q))
    b.core.face(crema, *[f.at(u, Y1, d) for u, d in ((u0, -.3), (u1, -.3), (u1, 1.25), (u0, 1.25))])
    b.core.face(sombra, *[f.at(u, Y0, d) for u, d in ((u0, 1.25), (u1, 1.25), (u1, 0), (u0, 0))])
    f.quad(crema, u0, u1, T, Y1, -.3)
    b.finish(.9, marfil, False, 0)
    c = Bloque(ref, 'Cuarto de techo segunda torre Hyatt', T, T+2, hueso, p.ring((PO+5, 7), (TE-5, 7), (TE-5, 20), (PO+5, 20)), floor)
    c.finish(.2, marfil, False, 0)

    # Link to the set-back middle of the first wing, and the white terrace wall between both wings -------------
    torre = Polygon(planta)
    primera_ = Polygon([h.w(u, v) for u, v in ((0, 0), (58.84, 0), (58.84, -18.83), (0, -18.83))])
    enlace = Polygon([w(PO+F, L-1.1), h.w(32.3, -18.7), h.w(38.3, -18.7), w(PO+10, L-.05), w(PO+10, L-1.1)]).difference(torre)
    enlace = max(getattr(enlace, 'geoms', [enlace]), key=lambda s: s.area)
    b = Bloque(ref, 'Enlace torres Hyatt', 0, 35.3, hueso, list(enlace.exterior.coords)[:-1], floor, roof=('Concrete', 'b5b0a5'))
    b.finish(.35, hueso, False, 0)
    X2, X3 = (7, 8.2), (-10.72, 18.2)
    TW = 11.3
    terraza = Polygon([*p.ring((PO+.3, 6.2), (17, 6.9), (17, 7.5), X2, X3), h.w(.05, -18.7), h.w(33.5, -18.7), w(PO+3, L-.6), w(PO+.3, L-.6)])
    terraza = terraza.difference(Polygon(ring)).difference(enlace.buffer(.01))
    terraza = max(getattr(terraza, 'geoms', [terraza]), key=lambda s: s.area)
    anillo_ = [q for q in list(terraza.exterior.coords)[:-1]]
    b = Bloque(ref, 'Terraza entre torres Hyatt', 0, TW-.5, blanco, anillo_, floor, roof=('Concrete', 'a9a294'))
    f = b.cara_de(w(PO, 6.2+.7*.3/5), w(17, 6.9))
    f.quad(blanco, 0, f.width, b.base, TW-.5)
    f.box(blanco, 0, f.width, 6.6, 9.2, 0, .3, b.mid, True)
    f.box(sombra, 0, f.width, 9.2, 9.27, 0, .36, b.near)
    n = 12
    mata(b, [f.at(.5+(f.width-1)*i/(n-1), 0, -.7-.5*(i % 2))[:2] for i in range(n)], floor+TW-.3, 1)
    b.finish(.5, blanco, False, 0)
    g_ = frente(b, w(*X2), w(*X3))
    mata(b, [g_.at(u, 0, -.6 if g_.n[0]*(w(-5, 0)[0]-w(5, 20)[0]) > 0 else .6)[:2] for u in (1, 1.7, 6.5, 12.4, 13)], floor+TW-.55, .45)

    # Low arched restaurant front with a railed terrace on its roof ------------------------------------------------
    gris, cristal = ('Concrete', 'beb4a9'), ('Glass', '24494a')
    a_, b_, c_ = (18.3, -1.9), (9.4, -1.3), (-4.45, 11.6)
    pie = (-4.45+1.72, 11.6+2.75)
    TR = 5.65
    planta_r = Polygon(p.ring(a_, b_, c_, pie, X2, (17, 7.5), (17, 6.9), (20.9, 6.33))).difference(terraza.buffer(.005))
    planta_r = max(getattr(planta_r, 'geoms', [planta_r]), key=lambda s: s.area)
    b = Bloque(ref, 'Frente de arcos Hyatt', 0, TR, bajo, list(planta_r.exterior.coords)[:-1], floor, roof=('Concrete', '9d958b'))

    def pilar(f, u, ancho=.75, sale=.28):
        y = cota(f, min(f.width, max(0, u)), .2)
        f.box(gris, u-ancho/2, u+ancho/2, y-.4, TR+.95, -.25, sale, b.mid, True)
        f.box(gris, u-ancho/2-.07, u+ancho/2+.07, y-.4, y+.95, -.1, sale+.07, b.mid)

    def arcos(f, r, vanos, puerta=None):
        """Arched windows over a low wall, with a pale frame line and shrubs in the sills."""
        holes = []
        for a, c in vanos:
            u0, u1 = r(a, c)
            y = cota(f, (u0+u1)/2, .2)
            holes.append((u0, u1, y+1.25, y+3.4))
        if puerta:
            u0, u1 = r(*puerta)
            y = cota(f, (u0+u1)/2, .2)
            holes.append((u0, u1, y+.05, y+3.1))
        f.wall(bajo, 0, f.width, b.base, TR, holes, reveal=.55)
        for i, hole in enumerate(holes):
            es = puerta and i == len(holes)-1
            f.quad(HUECO if es else cristal, *hole, -.55)
            arco(b.mid, f, bajo, hole[0], hole[1], hole[3]-.45, hole[3], .012, 8)
            marcos(b, f, hole, -.48, 2 if es else 4, ('Metal', '39504c'), .05)
            if not es:
                f.box(jardinera, hole[0]-.05, hole[1]+.05, hole[2]-.1, hole[2], -.5, .08, b.mid)
                k_ = max(4, round((hole[1]-hole[0])/.38))
                mata(b, [f.at(hole[0]+.3+(hole[1]-hole[0]-.6)*j/(k_-1), 0, -.24)[:2] for j in range(k_)], floor+hole[2], .46)

    def barandal(f, us):
        for u0, u1 in zip(us, us[1:]):
            reja(b, f, verde, u0+.38, u1-.38, TR+.05, TR+.75, .06)

    f, r = tramo_de(b, w(*a_), w(*b_))
    W = f.width
    arcos(f, r, [(.7+2.75*i+.62, .7+2.75*i+2.35) for i in range(3)])
    us = sorted(r(s, s)[0] for s in (.35, .35+2.86, .35+5.72))
    for u in us:
        pilar(f, u, .6)
    esquina = r(W, W)[0]
    barandal(f, sorted([*us, esquina]))
    f, r = tramo_de(b, w(*b_), w(*c_))
    W = f.width
    paso = (W-1.3)/5
    arcos(f, r, [(.75+paso*i+.75, .75+paso*(i+1)-.55) for i in range(4)], (.75+paso*4+.6, W-.95))
    us = sorted(r(s, s)[0] for s in [.75+paso*i for i in range(1, 5)]+[W-.35])
    for u in us:
        pilar(f, u, .6)
    barandal(f, sorted([*us, r(0, 0)[0]]))
    a, c = r(1.9, .75+paso*4+.2)
    f.box(('Concrete', '5f5650'), a, c, 4.2, 5.35, .1, .42, b.mid, True)
    f.quad(('Concrete', 'a3978e'), a+.08, c-.08, 4.28, 5.27, .435, b.mid)
    for i in range(5):
        u = a+(c-a)*(i+.5)/5
        b.near.tube(('Metal', '2b2b2b'), [f.at(u, 5.35, .3), f.at(u, 5.75, .45), f.at(u, 5.8, .75), f.at(u, 5.6, .85)], .025, 4)
    # Thick pier on the street corner.
    x, z = w(*b_)
    g = scene.walk_y(x, z)
    b.core.bar(gris, w(b_[0]-.05, b_[1]+.25), p.e, 1.15, 1.15, g-.4, floor+TR+1.05)
    # Hotel side: open arched porch beside the entrance.
    f, r = tramo_de(b, w(*c_), w(*pie))
    W = f.width
    y = cota(f, W/2, .3)
    hole = (.5, W-.45, y+.05, y+3.1)
    f.wall(bajo, 0, W, b.base, TR, [hole], reveal=.6)
    f.quad(('Glass', '2a3032'), *hole, -.6)
    arco(b.mid, f, bajo, hole[0], hole[1], hole[3]-.5, hole[3], .012, 8)
    reja(b, f, verde, .3, W-.1, TR+.05, TR+.75, .06)
    # Garage side.
    f, r = tramo_de(b, w(*a_), w(20.9, 6.33))
    W = f.width
    y = cota(f, W/2, .3)
    a, c = r(1.2, 5.6)
    hole = (a, c, y+.05, y+3)
    f.wall(bajo, 0, W, b.base, TR, [hole], reveal=.5)
    f.quad(HUECO, *hole, -.5)
    arco(b.mid, f, bajo, a, c, y+2.3, y+3, .012, 8)
    reja(b, f, verde, .2, W-.2, TR+.05, TR+.75, .06)
    b.finish(0, windows=False, units=0)
# P.H. The Seawaves ----------------------------------------------------------
def seawaves(ref='r17960491'):
    """Slim white tower with green glass and looping blue windows over a two-volume podium."""
    blanco, sombra = ('Concrete', 'eef0f0'), ('Concrete', 'c9cdce')
    verde, tonos, azul = ('Glass', '64867a'), ('7fa594', '55736a', '8fb5a2', '47605a', '6f9586'), ('Glass', '2f6a98')
    PW, PSW, PSE, PE = (-791.92, -1160.58), (-785.68, -1131.06), (-719.99, -1144.75), (-726.21, -1174.26)
    p = Planta((-785.76, -1157.44), (24.43, -5.24))
    q = Planta(PW, (PE[0]-PW[0], PE[1]-PW[1]))
    L, A = 24.98, 22.35
    floor = nivel(ref)
    H, B, G = 2.86, 22.8, 4.4
    Y = B+34*H
    F, FA = dist(PW, PE), dist(PW, PSW)
    frente_n = lambda b, u0, u1, v: frente(b, q.w(u1, v), q.w(u0, v))
    # Recessed shops with white columns under the podium.
    b = Bloque(ref, 'Planta baja Seawaves', 0, G, ('Concrete', 'd9dcdc'), q.ring((.5, 3), (F-2.6, 3), (F-2.6, FA-.5), (.5, FA-.5)), floor)
    f = b.cara_de(q.w(F-2.6, 3), q.w(.5, 3))
    W = f.width
    garaje = (W-7.6, W-2.6, cota(f, W-5)+.03, 3.2)
    # Shop bays between the columns: full-height glazing at the east end, then doors under blank sign bands.
    tiendas = [(1.3+5*i, 5.6+5*i, cota(f, 3.4+5*i)+.08, 4.2 if i < 4 else 2.85) for i in range(12) if 5.6+5*i < W-8]
    f.wall(('Concrete', 'd9dcdc'), 0, W, b.base, G, [garaje, *tiendas], reveal=.25)
    f.quad(('Glass', '16191a'), *garaje, -.25)
    claro = ('Metal', 'd5d9d9')
    for i, h in enumerate(tiendas):
        a, c, y0, y1 = h
        f.quad(('Glass', '33474e' if i % 2 else '3d5257'), *h, -.25)
        medio = y0+2.25 if i < 4 else y1-.1
        for u in [a+(c-a)*k/4 for k in range(5)]:
            f.box(claro, u-.045, u+.045, y0, y1, -.25, -.12, b.near)
        for y in sorted({y0+.08, medio, y1-.05}):
            f.box(claro, a, c, y-.05, y+.05, -.25, -.13, b.near)
        m = (a+c)/2
        for e in (-1, 1):
            f.box(('Metal', '8d9294'), m+e*.14-.03, m+e*.14+.03, y0+.9, y0+1.5, -.1, -.04, b.near)
        f.quad(('Glass', '22333a'), a+(c-a)/4+.06, c-(c-a)/4-.06, y0+.13, medio-.05, -.22, b.near)
        if i >= 4:
            f.box(('Concrete', '4f8a45' if i == 6 else ('e8e8e4', 'c9ccca', 'd8dad8')[i % 3]), a, c, 2.95, 3.75, 0, .12, b.mid, True)
        if i == 6:
            for u0, u1 in ((a-.35, a), (c, c+.35)):
                f.box(('Concrete', '4f8a45'), u0, u1, y0, 3.75, 0, .1, b.mid)
    b.finish(0, windows=False, units=0)
    for i in range(13):
        x = F-3.6-5*i
        if x > 8:
            y = cota_de(q.w(x, .75), floor)
            b.mid.bar(blanco, q.w(x, .75), q.e, .55, .55, floor+y-.3, floor+G+.02)
            b.near.bar(sombra, q.w(x, .75), q.e, .6, .6, floor+y-.3, floor+y+.16)
    # Podium: two rounded volumes with a slot between them where the tower comes down.
    def redondo(points, r):
        s = Polygon(points).buffer(-r).buffer(r, quad_segs=3)
        return s
    def anclas(s):
        return list(orient(s.simplify(.03), 1).exterior.coords)[:-1]
    V, O, E = 4.3, 19.8, 31.7  # slot: set-back front, west and east ends
    fondo = Polygon(q.ring((0, V), (F, V), (F, FA), (0, FA)))
    este = redondo(q.ring((E, 0), (F, 0), (F, 12), (E, 12)), 3).union(Polygon(q.ring((45, 0), (F, 0), (F, 12), (45, 12))))
    oeste = redondo(q.ring((0, 0), (O, 0), (O, 12), (0, 12)), 3).union(Polygon(q.ring((0, 0), (15, 0), (15, 12), (0, 12))))
    bajo = fondo.union(este).union(oeste)
    hueco = Polygon(q.ring((18, V-.1), (E, V-.1), (E, 13), (18, 13)))
    alto = fondo.union(este).difference(hueco)
    bloques = []
    for nombre, ring, y0, y1 in (('bajo', bajo, G, 17.8), ('alto', alto, 17.8, 21)):
        b = Bloque(ref, f'Podio {nombre} Seawaves', y0, y1, blanco, anclas(ring), floor, roof=sombra, soffit=('Concrete', 'dfe2e2'))
        bloques.append(b)
    b, c = bloques
    claros = ('3d83ba', '24547d', '1f4666', '4584b0')
    plano = lambda g, d: [((x-PW[0])*q.e[0]+(z-PW[1])*q.e[1], -(x-PW[0])*q.e[1]+(z-PW[1])*q.e[0]) for x, z, _ in (g.at(0, 0), g.at(g.width, 0))][d]
    def vidriera(c_, u0, u1, y0, y1, lo, hi, arcos=(0, 0)):
        """Blue glass along every edge of the street side between two plan stations, curves included."""
        for g in c_.edges:
            (a, v), (d, w) = plano(g, 0), plano(g, 1)
            if max(v, w) > V+.05 or min(v, w) > V-.1 or min(a, d) < u0-3 or max(a, d) > u1+3 or c_.edges.index(g) in c_.done:
                continue
            h = (max(0, a-u1), g.width-max(0, u0-d)) if g.width > 5 else (0, g.width)
            c_.done.add(c_.edges.index(g))
            h = (*h, y0, y1)
            g.wall(blanco, 0, g.width, lo, hi, [h], reveal=.3) if g.width > 5 else [g.quad(blanco, 0, g.width, *t) for t in ((lo, y0), (y1, hi))]
            cortina(c_, g, azul, h, -.3 if g.width > 5 else -.02, max(1, round((y1-y0)/1.5)), 1.5, MARCO, claros, MARCO, .06)
            if g.width < 5:
                for u in (0, g.width/2-.03):
                    g.quad(MARCO, u, u+.06, y0, y1, .09, c_.near)
            # The white frame rounds the corners of the opening; arcos says at which heights.
            if g.width > 5:
                for y, e in zip((y0, y1), arcos):
                    if e and h[0] > .5:
                        rincon(c_.mid, g, blanco, h[0], y, 1, 1 if y == y0 else -1, 1.3, .02)
                    if e and h[1] < g.width-.5:
                        rincon(c_.mid, g, blanco, h[1], y, -1, 1 if y == y0 else -1, 1.3, .02)
    vidriera(b, 3, O, 5.9, 15.9, G, 17.8, (1, 1))
    vidriera(b, E, F-1.9, 7.2, 17.72, G, 17.8)
    vidriera(c, E, F-1.9, 17.88, 19.7, 17.8, 21, (0, 1))
    # Plain east wall with one faint, slightly wavy joint.
    f = b.cara_de(q.w(F, 0), q.w(F, FA))
    f.quad(blanco, 0, f.width, G, 17.8)
    onda = [(f.width*i/14, 11.6+.35*sin(i*.8)+.05*i) for i in range(15)]
    for (u, y), (v, z_) in zip(onda, onda[1:]):
        f.shape(sombra, [(u, y-.05), (u, y+.05), (v, z_+.05), (v, z_-.05)], .02, b.near)
    # Central slot: glazed storeys of two panes each between the two volumes, then a narrow dark strip with a rounded foot.
    f = frente_n(b, O, E, V)
    t = E-30.4  # the same metres as on the shaft above
    cortina(b, f, azul, (t+.3, t+8.35, 5.6, 17.78), .1, [7.15, 10.3, 13.5, 17.1], 1.15, MARCO, claros, MARCO, .035)
    f.quad(('Glass', '24404d'), t+8.55, t+9.9, 5.6, 17.78, .04)
    for y in (8.7, 11.9, 15.1):
        f.box(blanco, t+.3, t+9.9, y-.18, y+.18, 0, .24, b.mid)
    f.box(blanco, t+8.35, t+8.55, 5.6, 17.78, 0, .24, b.mid)
    f.box(blanco, t+9.9, f.width, 4.4, 17.78, 0, .2, b.mid)
    rincon(b.mid, f, blanco, t+9.9, 5.6, -1, 1, 1.3, .25)
    rincon(b.near, f, blanco, t+.3, 5.6, 1, 1, .6, .25)
    b.finish(0, windows=False, units=0)
    c.finish(.6, blanco, False, 0)
    # Shaft: two white slabs joined by recessed cores on the short sides.
    N, S, R = 9.2, A-8.1, 3
    b = Bloque(ref, 'Torre Seawaves', 17.75, Y+.1, blanco, p.ring((0, 0), (L, 0), (L, N), (L-R, N), (L-R, S), (L, S), (L, A), (0, A), (0, S), (R, S), (R, N), (0, N)), floor, roof=sombra)
    filas = pisos(B, H, 34)
    techo = Y+.1
    def piso(k):
        return Y-(k-1)*H
    vent = lambda *c: [(u0, u1, .32, 2.72, n) for u0, u1, n in c]
    def balcones(f, h):
        """Column of balconies: white slab edges, glass rails and dark doors in one deep recess."""
        f.quad(('Glass', '35423f'), *h, -1.5)
        for y, _ in filas:
            if h[2]-.1 < y < h[3]:
                banda(b.mid, f, blanco, h[0], h[1], y-.22, y+.12, -1.5, 0, False)
                f.quad(('Glass', '8fb0a4'), h[0], h[1], y+.12, y+1.05, -.06, b.mid)
                f.box(ALUMINIO, h[0], h[1], y+1.05, y+1.11, -.1, -.02, b.near)
                marcos(b, f, (h[0], h[1], y+.12, y+2.64), -1.42, 3 if h[1]-h[0] > 2 else 2, ALUMINIO)
    def larga(f):
        """North face: two window columns on both sides of a pair of balconies, and three loops."""
        for u0, u1, cols in ((0, 8.45, ((1.7, 4.8, 3), (5.1, 8.25, 3))), (15.5, L, ((15.7, 18.8, 3), (19.3, 22.5, 3)))):
            pilas(b, f, blanco, b.base, techo, filas, vent(*cols), .2, marco=ALUMINIO, u0=u0, u1=u1, vidrio=verde, tonos=tonos)
        balc = [(8.6, 12.1, B+.05, Y-.1), (12.7, 15.35, B+.05, Y-.1)]
        f.wall(blanco, 8.45, 15.5, b.base, techo, balc, reveal=1.5, jamb=sombra)
        for h in balc:
            balcones(f, h)
        lazo(b, f, 15.2, L, piso(9)-H-.5, piso(8)+.5, ((16.9, 18.4, 2, 'azul'), (18.8, 24.3, 6, 'mixto')), True, False)
        lazo(b, f, 0, 16.2, piso(17)-H-.5, piso(16)+.5, ((.15, 4.6, 5, 'azul'), (5.2, 8.1, 2, 'oscuro'), (8.5, 11.4, 2, 'oscuro'), (11.8, 14.5, 2, 'oscuro')), False, True)
        lazo(b, f, 6.4, L, piso(26)-H-.5, piso(25)+.5, ((8.8, 11.6, 2, 'oscuro'), (12.3, 15.1, 2, 'oscuro'), (15.5, 18.7, 2, 'oscuro'), (19.1, 24.3, 6, 'azul')), True, False)
    def larga_sur(f):
        """South face: a solid pier in the middle, and a glazed bay with a narrow balcony stack on each side of it."""
        for u0, u1, cols in ((0, 5.85, ((1.7, 5, 3),)), (7.68, 16.97, ((7.7, 11.5, 3), (13.1, 16.95, 3))), (18.75, L, ((19.15, 22.5, 3),))):
            pilas(b, f, blanco, b.base, techo, filas, [(a, c, .12 if 7 < a < 14 else .32, 2.72, n) for a, c, n in cols], .2, marco=ALUMINIO, u0=u0, u1=u1, vidrio=verde, tonos=tonos)
        for u0, u1, h in ((5.85, 7.68, (6, 7.6, B+.05, Y-.1)), (16.97, 18.75, (17.05, 18.6, B+.05, Y-.1))):
            f.wall(blanco, u0, u1, b.base, techo, [h], reveal=1.5, jamb=sombra)
            balcones(f, h)
        lazo(b, f, 14.9, L, piso(9)-H-.5, piso(8)+.5, ((17, 24.4, 8, 'azul'),), True, False)
        lazo(b, f, 0, 16, piso(17)-H-.5, piso(16)+.5, ((.6, 12.2, 11, 'claro'), (12.7, 13.9, 1, 'oscuro')), False, True)
        # The lowest loop is hidden in every photo of this side. It follows the north face.
        lazo(b, f, 6.4, L, piso(26)-H-.5, piso(25)+.5, ((8.8, 12.2, 3, 'oscuro'), (12.9, 16.8, 3, 'oscuro'), (17.3, 24.3, 8, 'azul')), True, False)
    larga(b.cara_de(p.w(L, 0), p.w(0, 0)))
    # The podium glass runs on up the shaft beside its dark strip, and a fin wall with a small window closes it.
    f = b.cara_de(p.w(L, 0), p.w(0, 0))
    cortina(b, f, ('Glass', '4f8a95'), (.3, 8.35, 17.8, 22.95), .05, [21.1], 1.1, MARCO, ('5f9a94', '3d83ba', '7fb0a4'), MARCO, .035)
    f.quad(('Glass', '24404d'), 8.55, 9.9, 17.8, 22.95, .05, b.mid)
    f.box(blanco, .3, 9.9, 19.1, 19.46, 0, .2, b.mid)
    f.box(blanco, 8.35, 8.55, 17.8, 22.95, 0, .2, b.mid)
    f.shape(blanco, [(10.05, 17.8), (10.05, 22.5), (10.15, 22.95), (10.45, 23.25), (10.9, 23.35), (15.45, 23.35), (15.45, 17.8)], .16, b.mid)
    f.box(blanco, 9.9, 10.05, 17.8, 22.5, 0, .16, b.near)
    f.quad(verde, 11.5, 13, 20.5, 22.3, .18, b.mid)
    marcos(b, f, (11.5, 13, 20.5, 22.3), .2, 2, ALUMINIO)
    larga_sur(b.cara_de(p.w(0, A), p.w(L, A)))
    def corta(f, cols, estrechas, pisos_azules):
        """White end of a slab: one window stack and tall blue windows at the height of the loops."""
        pilas(b, f, blanco, b.base, techo, filas, vent(*cols), .2, marco=ALUMINIO, vidrio=verde, tonos=tonos)
        for k in pisos_azules:
            for u0, u1 in estrechas:
                h = u0, u1, piso(k+1)-H+.25, piso(k)-.25
                f.box(blanco, u0-.2, u1+.2, h[2]-.2, h[3]+.2, 0, .1, b.mid)
                f.quad(azul, *h, .16, b.mid)
                n = max(1, round((u1-u0)/.8))
                marcos(b, f, h, .2, n, MARCO, rows=2)
    V = A-S
    corta(b.cara_de(p.w(L, N), p.w(L, 0)), ((1.7, 4.3, 3),), ((5.3, 6.3), (8.1, 8.8)), (16,))
    corta(b.cara_de(p.w(L, A), p.w(L, S)), ((5.5, 6.7, 2),), ((1.4, 5.1),), (8, 25))
    corta(b.cara_de(p.w(0, 0), p.w(0, N)), ((4.9, 7.5, 3),), ((.4, 1.1), (2.9, 3.9)), (8,))
    corta(b.cara_de(p.w(0, S), p.w(0, A)), ((V-6.7, V-5.5, 2),), ((V-5.1, V-1.4),), (16,))
    for izq, der in (((L-R, S), (L-R, N)), ((R, N), (R, S))):
        f = b.cara_de(p.w(*izq), p.w(*der))
        pilas(b, f, ('Concrete', 'dfe2e2'), b.base, techo, filas, [(1, 1.7, 1.1, 2, 1), (3.3, 4, 1.1, 2, 1)], .15, marco=ALUMINIO, vidrio=verde)
    b.finish(0, windows=False, units=0)
    # Roof of the low halves: a parapet with rounded corners that steps up towards the taller half.
    norte, sur = b.cara_de(p.w(L, 0), p.w(0, 0)), b.cara_de(p.w(0, A), p.w(L, A))
    for f in (norte, sur):
        for u0, u1, alto, d in ((0, 3.2, 1.2, .0), (3.2, 7.3, 3, .0), (7.3, 9.6, 4.6, .0)):
            lomo(b.core, blanco, f, u0, u1, -N+1.1, d, Y+.1, Y+alto, .9, True, False)
    # Five more storeys on opposite halves, joined by the lift core.
    Z = Y+5*H+.95
    c = Bloque(ref, 'Torre alta Seawaves', techo, Z-1.3, blanco, p.ring((0, 0), (15.4, 0), (15.4, N), (17.3, N), (17.3, 13.15), (L, 13.15), (L, A), (9.58, A), (9.58, 13.15), (7.7, 13.15), (7.7, N), (0, N)), floor, roof=sombra)
    filas = [(Y+i*H, Y+(i+1)*H) for i in range(5)]
    def ventanas(f, cols, ciegas=()):
        holes = [(a, d, y+.32, y+2.72) for a, d, _ in cols for i, (y, _) in enumerate(filas) if (i, a) not in ciegas]
        f.wall(blanco, 0, f.width, techo, Z-1.3, holes, reveal=.2)
        for h in holes:
            f.window(*h, reveal=.2, glass=('Glass', scene.rng.choice(('64867a', '7fa594', '55736a'))), frame=ALUMINIO, cols=3)
    f = c.cara_de(p.w(15.4, 0), p.w(0, 0))
    o = L-f.width
    cols = [(12.8-o, 15.35-o, 2), (15.7-o, 18.8-o, 3), (19.3-o, 22.5-o, 3)]
    ventanas(f, cols, [(1, a) for a, _, _ in cols[1:]])
    redonda(c.mid, f, ('Glass', 'c3d3cb'), 15.7-o, 22.5-o, filas[1][0]+.5, filas[1][0]+2.6, .06, .5)
    lomo(c.core, blanco, f, 0, f.width, -N, 0, Z-1.3, Z, 1.2, False, True)
    # South half: one wide column of balconies and one window column, both with rounded heads.
    f = c.cara_de(p.w(9.58, A), p.w(L, A))
    o = L-f.width
    h = 13.1-o, 18.5-o, Y+.35, Z-1.65
    f.wall(blanco, 0, 18.8-o, techo, Z-1.3, [h], reveal=1.5, jamb=sombra)
    f.quad(('Glass', '35423f'), *h, -1.5)
    for y, _ in filas:
        banda(c.mid, f, blanco, h[0], h[1], max(h[2], y-.22), max(h[2], y)+.12, -1.5, 0, False)
        f.quad(('Glass', '8fb0a4'), h[0], h[1], y+.12, y+1.05, -.06, c.mid)
        f.box(ALUMINIO, h[0], h[1], y+1.05, y+1.11, -.1, -.02, c.near)
        marcos(c, f, (h[0], h[1], y+.12, min(h[3], y+2.64)), -1.42, 4, ALUMINIO)
    pilas(c, f, blanco, techo, Z-1.3, filas, [(19.15-o, 22.5-o, .32, 2.45, 3)], .2, marco=ALUMINIO, u0=18.8-o, u1=f.width, vidrio=verde, tonos=tonos)
    for u, y, a in ((h[0], h[3], 1), (h[1], h[3], -1), (19.15-o, filas[-1][0]+2.45, 1), (22.5-o, filas[-1][0]+2.45, -1)):
        rincon(c.mid, f, blanco, u, y, a, -1, .9, .02)
    lomo(c.core, blanco, f, 0, f.width, 13.15-A, 0, Z-1.3, Z, 1.2, False, True)
    for izq, der, cols in (((0, 0), (0, N), ((4.9, 7.5, 3),)), ((L, A), (L, 13.15), ((5.5, 6.7, 2),))):
        ventanas(c.cara_de(p.w(*izq), p.w(*der)), cols)
    c.finish(0, windows=False, units=0)
    k = Bloque(ref, 'Núcleo Seawaves', Z-1.3, Z+3.9, blanco, p.ring((7.7, 0), (15.4, 0), (15.4, 6), (17.3, 6), (17.3, A), (9.58, A), (9.58, 16.35), (7.7, 16.35)), floor, roof=sombra)
    k.finish(.3, blanco, False, 0)


TORRES = dict(general=general, coral=coral, celeste=celeste, marbella=marbella, marinn=marinn, hyatt=hyatt, segunda=segunda, seawaves=seawaves)
for modelar in TORRES.values():
    modelar()
scene.build('seven high-rises', limit=170000, far_limit=8000)
