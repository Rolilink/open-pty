# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · eight residential towers composed one by one.

Mapped: shaft and podium outlines, positions and storey tags from OpenStreetMap,
ground level from the shared terrain. Measured on open street photos with the
camera positions published beside them: crowns, slab spacing, balcony curves,
window columns, blank walls and colours (about 1 m in height, 0.5 m along a face).
Estimated: podium walls, ground floors, recess depths, rear faces without a photo
and everything hidden by trees or wires. No names, signs or marks are modelled.
"""
import json
from math import cos, dist, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))

from shapely import Polygon
from shapely.geometry.polygon import orient

from street_fronts import Front, shade
from street_kit import Scene, polygons

scene = Scene(__file__, 657)
PARTS = json.loads((Path(__file__).resolve().parents[1]/'parts.json').read_bytes())['sites']

WHITE, CREAM, BEIGE = ('Concrete', 'efeee8'), ('Concrete', 'e6e1cf'), ('Concrete', 'd3ccb0')
OLIVE, TAUPE, PLASTER = ('Concrete', 'a09c88'), ('Concrete', 'b9ab98'), ('Concrete', 'aca59d')
SLATE, MAUVE, ORANGE = ('Concrete', '6d727b'), ('Concrete', '8d8593'), ('Concrete', 'c9713f')
BRICK, SHADOW, ROOF = ('Concrete', 'a8695a'), ('Concrete', '6a6661'), ('Concrete', 'a5a29a')
SAND, CAP = ('Concrete', 'd6c7b9'), ('Concrete', 'c4bfac')
GLASS, NIGHT, MIST = ('Glass', '45525a'), ('Glass', '2c353b'), ('Glass', '69777e')
TEAL, BLUE, PALE = ('Glass', '4f8f95'), ('Glass', '5c9dc0'), ('Glass', '9fb3ad')
SOFFIT = ('Concrete', 'a89f95')
FRAME, RAIL, STEEL = ('Metal', 'e4e6e2'), ('Metal', '55595a'), ('Metal', '9aa0a1')


def area(ring):
    return sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(ring, ring[1:]+ring[:1]))


class Torre:
    """Levels, mapped outline and the three distance parts of one tower."""
    def __init__(self, ref, name, shaft=0):
        rows = sorted(PARTS[ref], key=lambda r: -r[1])
        self.ref, self.name = ref, name
        self.ring = self.outline(rows[shaft][4])
        self.all = [self.outline(r[4]) for r in rows]
        self.foot = list(orient(Polygon(scene.data[ref]['points']), -1).exterior.coords)[:-1]
        self.far = scene.part('Torres', f'{name} · {ref}')
        self.mid = scene.part('Ritmo de fachadas', f'Mid {name} · {ref}')
        self.near = scene.part('Detalle de fachadas', f'Near {name} · {ref}')
        self.floor = scene.walk_y(*self.ring[0])
        self.base = min(scene.walk_y(*p) for p in self.foot)-.5-self.floor
        scene.counts['torres'] += 1

    @staticmethod
    def outline(shape):
        return [tuple(p) for p in list(orient(Polygon(shape[0][0]), -1).exterior.coords)[:-1]]

    def lado(self, i, j=None):
        """Front between two outline corners, first corner at the left."""
        return Lado(self, self.ring[i], self.ring[(i+1) % len(self.ring) if j is None else j])

    def plano(self, color, pts, y, up=True, part=None):
        """Horizontal polygon at one height."""
        pts = list(pts)
        if (area(pts) > 0) != up:
            pts.reverse()
        h = self.floor+y
        if len(pts) < 5:
            (part or self.far).face(color, *[(*p, h) for p in pts])
            return
        from shapely import constrained_delaunay_triangles, get_parts
        for poly in polygons(Polygon(pts).buffer(0)):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                t = list(tri.exterior.coords)[:3]
                if abs(area(t)) < .004:
                    continue
                if (area(t) > 0) != up:
                    t.reverse()
                (part or self.far).face(color, *[(*p, h) for p in t])

    def muro(self, color, p, q, y0, y1, part=None):
        """Plain wall from the left point to the right point."""
        lo, hi = self.floor+y0, self.floor+y1
        (part or self.far).face(color, (*q, lo), (*p, lo), (*p, hi), (*q, hi))

    def prisma(self, color, ring, y0, y1, top=None, part=None, foot=False):
        """Closed block over a ring."""
        ring = [tuple(p) for p in ring]
        if area(ring) > 0:
            ring.reverse()
        for p, q in zip(ring, ring[1:]+ring[:1]):
            self.muro(color, p, q, y0, y1, part)
        self.plano(top or color, ring, y1, True, part)
        if foot:
            self.plano(color, ring, y0, False, part)

    def pretil(self, color, ring, y, h=1.0, thick=.2, part=None):
        """Parapet on a closed ring, with cap and inner face."""
        part = part or self.far
        shape = orient(Polygon(ring), -1)
        ring = list(shape.exterior.coords)[:-1]
        inner = shape.buffer(-thick, join_style='mitre')
        inside = list(orient(inner, -1).exterior.coords)[:-1]
        for p, q in zip(ring, ring[1:]+ring[:1]):
            self.muro(color, p, q, y, y+h, part)
        if len(inside) == len(ring):
            k = min(range(len(ring)), key=lambda j: dist(inside[j], ring[0]))
            inside = inside[k:]+inside[:k]
            for a, b, c, d in zip(ring, ring[1:]+ring[:1], inside[1:]+inside[:1], inside):
                self.plano(color, (a, b, c, d), y+h, True, self.mid)
                self.muro(color, c, d, y, y+h, self.near)

    def onda(self, color, pts, back, y, h=.78, under=.26, rail=True, ends=(True, True), part=None, soffit=None):
        """Curved balcony: solid parapet along pts, slab back to a line with as many points."""
        part = part or self.far
        lip = []
        for p, b in zip(pts, back):
            s = .14/max(dist(p, b), .2)
            lip.append((p[0]+(b[0]-p[0])*s, p[1]+(b[1]-p[1])*s))
        for i in range(len(pts)-1):
            p, q, a, b, c, d = pts[i], pts[i+1], back[i], back[i+1], lip[i], lip[i+1]
            self.muro(color, p, q, y-under, y+h, part)
            self.plano(color, (p, q, d, c), y+h, True, self.near)
            self.muro(color, d, c, y, y+h, self.near)
            self.plano(soffit or SOFFIT, (p, q, b, a), y-under, False, self.mid)
            self.plano(PLASTER, (c, d, b, a), y, True, self.near)
            if rail:
                self.muro(RAIL, c, d, y+h+.2, y+h+.27, self.near)
                self.muro(RAIL, c, mover(c, d, .05), y+h, y+h+.2, self.near)
        for end, p, b, flip in ((ends[0], pts[0], back[0], 1), (ends[1], pts[-1], back[-1], 0)):
            if end and dist(p, b) > .05:
                self.muro(color, *((b, p) if flip else (p, b)), y-under, y+h, self.mid)

    def telon(self, pts, y0, y1, colors, part=None):
        """Wall behind balconies: one colour per stretch, left to right."""
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            self.muro(colors[i % len(colors)], p, q, y0, y1, part)

    def montantes(self, pts, y0, y1, step=1.1, out=.05, color=FRAME, wide=.06):
        """Full-height glazing bars in front of a wall line. Slabs hide the joints."""
        for p, q in zip(pts, pts[1:]):
            f = Lado(self, p, q)
            n = max(1, round(f.width/step))
            for i in range(n):
                u = (i+.5)*f.width/n
                f.quad(color, u-wide/2, u+wide/2, y0, y1, out, self.near)

    def puertas(self, pts, ys, wide=2.1, gap=3.4, high=2.35, glass=NIGHT, start=.6):
        """Sliding doors per storey on the wall behind the balconies."""
        for p, q in zip(pts, pts[1:]):
            f = Lado(self, p, q)
            n = max(1, round(f.width/gap))
            w = min(wide, f.width/n*.72)
            for i in range(n):
                u = (i+.5)*f.width/n-w/2
                for y in ys:
                    f.quad((glass[0], shade(glass[1], scene.rng.choice((.9, 1.2, 1.7)))), u, u+w, y+.05, y+high, .05, self.near)
                    f.quad(FRAME, u-.05, u+w+.05, y+high, y+high+.07, .1, self.near)
                for k in (0, .5, 1):
                    f.quad(FRAME, u+w*k-.035, u+w*k+.035, ys[0], ys[-1]+high, .09, self.near)

    def columna(self, color, p, y0, y1, r=.35, sides=8, part=None):
        (part or self.mid).post(color, p, p, self.floor+y0, self.floor+y1, r, r, sides, False)

    def podio(self, color, ring, y1, levels, cap=None):
        """Plain podium: walls, shadow joints per level, terrace and parapet."""
        self.plano(ROOF, ring, y1)
        for p, q in zip(ring, ring[1:]+ring[:1]):
            f = Lado(self, p, q)
            f.quad(color, 0, f.width, self.base, y1)
            if f.width > 3:
                for i in range(1, levels):
                    y = y1*i/levels
                    f.quad((color[0], shade(color[1], .78)), 0, f.width, y-.05, y+.05, .02, self.near)
        self.pretil(cap or color, ring, y1, 1.0)


class Lado(Front):
    """Straight face from a left to a right corner as seen from outside."""
    def __init__(self, t, left, right):
        super().__init__(t.far, t.near, right, left, t.floor)
        self.t, self.mid = t, t.mid

    def xz(self, u, d=0):
        return self.at(u, 0, d)[:2]

    def jambas(self, color, u0, u1, y0, y1, r, d=0):
        part = self.part if r > .6 else self.mid
        for a, b, c in ((u0, d, d-r), (u1, d-r, d)):
            part.face(color, self.at(a, y0, b), self.at(a, y1, b), self.at(a, y1, c), self.at(a, y0, c))

    def vanos(self, u0, u1, ys, wall=WHITE, sill=.9, head=.45, r=.28, glass=GLASS, cols=3, bar=.07,
              trans=None, d=0, frame=FRAME, part=None, sills=True):
        """Window column: one tall glass recess crossed by a spandrel per storey."""
        y0, y1 = ys[0], ys[-1]
        self.quad(glass, u0, u1, y0, y1, d-r)
        self.jambas(wall, u0, u1, y0, y1, r, d)
        for i, y in enumerate(ys):
            tall = ys[i+1]-y-3.3 if i < len(ys)-1 and ys[i+1]-y > 4 else 0
            lo, hi = y if i == 0 else y-head, y if i == len(ys)-1 else y+sill+tall
            for k in range(cols if i < len(ys)-1 else 0):       # blinds and reflections differ from pane to pane
                if scene.rng.random() < .3:
                    a, b = u0+(u1-u0)*k/cols, u0+(u1-u0)*(k+1)/cols
                    self.quad((glass[0], shade(glass[1], scene.rng.choice((.8, 1.18, 1.36)))), a, b, hi, ys[i+1]-head, d-r+.05, self.near)
            if hi-lo < .02:
                continue
            self.quad(wall, u0, u1, lo, hi, d, part or self.mid)
            if i and sills:
                self.near.face(wall, self.at(u0, lo, d-r), self.at(u1, lo, d-r), self.at(u1, lo, d), self.at(u0, lo, d))
            if i < len(ys)-1 and sills:
                self.near.face(wall, self.at(u1, hi, d-r), self.at(u0, hi, d-r), self.at(u0, hi, d), self.at(u1, hi, d))
        for i in range(cols+1):
            u = min(u1-bar, max(u0, u0+(u1-u0)*i/cols-bar/2))
            self.quad(frame, u, u+bar, y0, y1, d-r+.1, self.near)
        if trans:
            for y in ys[:-1]:
                self.quad(frame, u0, u1, y+trans, y+trans+.05, d-r+.106, self.near)

    def hueco(self, u0, u1, ys, depth=1.6, wall=WHITE, back=PLASTER, h=1.0, under=.25, solid=True, glass=NIGHT,
              door=(.15, .75), out=0, front=None, rail=RAIL, part=None):
        """Recessed balcony column: back wall with a tall glazed part, slab and parapet per storey."""
        y0, y1 = ys[0], ys[-1]
        self.quad(back, u0, u1, y0, y1, -depth)
        self.jambas(back, u0, u1, y0, y1, depth)
        w = u1-u0
        self.quad(glass, u0+w*door[0], u0+w*door[1], y0, y1, -depth+.04, self.mid)
        for k in (0, .5, 1):
            u = u0+w*(door[0]+(door[1]-door[0])*k)
            self.quad(FRAME, u-.04, u+.04, y0, y1, -depth+.08, self.near)
        front = front or wall
        for i, y in enumerate(ys):
            tall = max(0, y-ys[i-1]-3.6) if i else 0
            lo, hi = y if i == 0 else y-under-tall, y+h if solid and i < len(ys)-1 else y
            if hi-lo > .02:
                if out:
                    self.box(front, u0, u1, lo, hi, out-.12, out, part or self.mid, True)
                    for u, v in ((u0, u0+.1), (u1-.1, u1)):
                        self.box(front, u, v, lo, hi, 0, out-.12, self.near, True)
                else:
                    self.quad(front, u0, u1, lo, hi, 0, part or self.mid)
            if i:
                self.mid.face(back, self.at(u0, y-under, -depth), self.at(u1, y-under, -depth),
                              self.at(u1, y-under, out), self.at(u0, y-under, out))
            if i < len(ys)-1:
                self.near.face(back, self.at(u1, y, -depth), self.at(u0, y, -depth), self.at(u0, y, out), self.at(u1, y, out))
                if not solid:
                    self.quad(rail, u0, u1, y+h-.06, y+h, out-.05, self.near)
                    self.quad(rail, u0, u1, y+h*.5, y+h*.5+.04, out-.05, self.near)
                    n = max(2, round(w/.9))
                    for k in range(n+1):
                        u = u0+(w-.05)*k/n
                        self.quad(rail, u, u+.05, y, y+h, out-.045, self.near)

    def puntos(self, u0, u1, ys, lo=1.3, hi=2.1, ledge=None, glass=NIGHT, frame=None, d=0):
        """Small window per storey with its frame or ledge standing proud of the wall."""
        for y in ys:
            self.quad(glass, u0, u1, y+lo, y+hi, d+.06, self.mid)
            if frame:
                for a, b, c, e in ((u0-.08, u1+.08, lo-.08, lo), (u0-.08, u1+.08, hi, hi+.08),
                                   (u0-.08, u0, lo, hi), (u1, u1+.08, lo, hi)):
                    self.quad(frame, a, b, y+c, y+e, d+.09, self.near)
            if ledge:
                self.box(ledge, u0-.1, u1+.1, y+lo-.14, y+lo, d, d+.35, self.near)

    def volado(self, color, u0, u1, ys, out=1.1, h=1.0, under=.2, part=None, glass=NIGHT, door=True):
        """Projecting balcony box per storey with a dark door behind."""
        for y in ys:
            self.box(color, u0, u1, y-under, y+h, out-.12, out, part or self.mid, True)
            self.box(color, u0, u1, y-under, y, 0, out-.12, self.mid)
            for a, b in ((u0, u0+.1), (u1-.1, u1)):
                self.box(color, a, b, y, y+h, 0, out-.12, self.near, True)
        if door:
            self.quad(glass, u0+.25, u1-.25, ys[0], ys[-1]+2.3, .05, self.mid)
            self.quad(FRAME, (u0+u1)/2-.04, (u0+u1)/2+.04, ys[0], ys[-1]+2.3, .09, self.near)

    def fachada(self, y0, y1, wall, bays=()):
        """Full-height wall with the tall openings (u0, u1) left free."""
        u = 0
        for a, b in [*sorted(b[:2] for b in bays), (self.width, self.width)]:
            if a-u > .01:
                self.quad(wall, u, a, y0, y1)
            u = b

    def nicho(self, color, u0, u1, y0, y1, r=.5, wall=WHITE):
        self.quad(color, u0, u1, y0, y1, -r)
        self.jambas(wall, u0, u1, y0, y1, r)
        self.part.face(wall, self.at(u0, y1, -r), self.at(u1, y1, -r), self.at(u1, y1, 0), self.at(u0, y1, 0))

    def tapa(self, wall, bays, y0, y1):
        for a, b in [b[:2] for b in bays]:
            self.quad(wall, a, b, y0, y1)


def arco(c, r, a0, a1, n):
    """Points on a circle, degrees from east towards south."""
    return [(c[0]+r*cos(radians(a0+(a1-a0)*i/n)), c[1]+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def suave(pts, n):
    """Smooth curve through the points, cut in n equal lengths."""
    fine, ext = [], [pts[0], *pts, pts[-1]]
    for a, b, c, d in zip(ext, ext[1:], ext[2:], ext[3:]):
        for k in range(8):
            t = k/8
            fine.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p, q, r, s in zip(a, b, c, d)))
    fine.append(pts[-1])
    return [tramo(fine, i/n, 1)[0] for i in range(n)]+[pts[-1]]


def tramo(pts, a, b):
    """Part of a polyline between two length fractions."""
    sizes = [dist(p, q) for p, q in zip(pts, pts[1:])]
    total, run, out = sum(sizes), 0, []
    for p, q, s in zip(pts, pts[1:], sizes):
        lo, hi = run/total, (run+s)/total
        for t in ([a] if lo <= a < hi else [])+([hi] if a < hi < b else [])+([b] if lo < b <= hi+1e-9 else []):
            k = (t-lo)/(hi-lo)
            out.append((p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k))
        run += s
    return out


def junto(pts, line):
    """For every point of pts, the point at the same length fraction of line."""
    sizes = [0]
    for p, q in zip(pts, pts[1:]):
        sizes.append(sizes[-1]+dist(p, q))
    out = []
    for s in sizes:
        t = min(s/sizes[-1], 1-1e-9)
        out.append(tramo(line, t, 1)[0])
    return out


def mover(p, q, s):
    """Point s metres from p towards q."""
    k = s/dist(p, q)
    return p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k


def luxor400():
    t = Torre('w1024300190', 'Torre 400')
    R = t.ring
    low = [17.2+3.15*n for n in range(1, 31)]       # slabs 1 to 30, the last one under the machine storey
    top = [116.4+3.15*j for j in range(12)]         # slabs over it
    ys = [16, *low, *top]
    deck, pier, north = top[10], 152.5, top[9]
    t.podio(CREAM, t.foot, 16, 5)

    # South face: outer edge of the balconies, west to east, and the wall behind.
    wave = suave([(-796.2, -1968.4), (-795.1, -1966.5), (-793.4, -1965.5), (-791.2, -1965.4), (-788.8, -1966.2), (-786.4, -1967.4),
                  (-784.0, -1968.4), (-781.6, -1968.7), (-779.4, -1968.3), (-777.4, -1967.7), (-775.6, -1967.5)], 16)
    wall = [(-796.0, -1969.9), (-792.4, -1968.5), (-788.4, -1969.3), (-784.5, -1970.8), (-779.5, -1970.9), (-774.9, -1969.9)]
    e = t.lado(7)                                   # window column and pier at the east end
    shore = e.xz(5.9, .45)                          # where the long slabs meet the pier
    long, inner = [*wave[:-1], e.xz(2.4, .45), shore], [*wall, e.xz(5.9, -.1)]
    t.telon(wall, 16, deck, [PLASTER])
    t.puertas(wall, [*low[11:30], *top[:10]])

    def losa(y, a=0, b=1, full=True, **kw):
        pts = tramo(long if full else wave, a, b)
        t.onda(WHITE, pts, junto(pts, tramo(inner if full else wall, a, b)), y, **kw)

    def corte(x):                                   # length fraction of the wave at an easting
        sizes, run = [dist(p, q) for p, q in zip(wave, wave[1:])], 0
        for p, q, s in zip(wave, wave[1:], sizes):
            if p[0] <= x <= q[0]:
                return (run+s*(x-p[0])/(q[0]-p[0]))/sum(sizes)
            run += s
        return 0
    for j, y in enumerate(top[:11]):
        losa(y, full=j < 7)
    for n, y in enumerate(low, 1):
        if n < 12:
            continue
        a = corte(-795.9+(24-n)*.3) if n < 24 else 0
        if n in (27, 28, 29):                       # open void three storeys high
            losa(y, 0, corte(-788.4), False)
            pts = tramo(long, .47, 1)
            t.onda(WHITE, pts, junto(pts, tramo(inner, .47, 1)), y)
        elif n > 20:
            losa(y, a*.72)
        else:
            losa(y, a, 1, False)
    for y in low[6:9]:                              # three short curved balconies over the podium
        losa(y, 0, corte(-787.6), False)
    # Machine storey: beams set back from the slabs, no balcony.
    beam = [(p[0], p[1]-1.0) for p in wave]
    t.telon(beam, low[-1]+1.2, low[-1]+3.7, [BEIGE], t.mid)
    t.plano(BEIGE, beam+junto(beam, wall)[::-1], low[-1]+1.2, False, t.mid)
    # Columns and dividers.
    for p, r, y0, y1, color in (((-784.6, -1969.6), .55, 16, top[11]+1, CREAM), ((-792.5, -1966.6), .32, 16, low[10], CREAM),
                                ((-780.2, -1969.3), .45, 16, low[11], CREAM), ((-786.6, -1969.3), .5, low[26], low[29], BEIGE)):
        t.columna(color, p, y0, y1, r, 10)
    for x, z in ((-788.7, -1967.6), (-779.3, -1969.4)):
        t.near.bar(WHITE, (x, z), (0, 1), 1.5, .22, t.floor+low[11], t.floor+deck)
    t.near.bar(WHITE, (-792.9, -1967.2), (0, 1), 1.2, .18, t.floor+low[13], t.floor+low[29])
    # Windows left free by the shrinking balconies and under them.
    face = [(-796.3, -1968.7), (-795.3, -1967.1), (-792.7, -1966.3)]
    for k, (p, q) in enumerate(zip(face, face[1:])):
        Lado(t, p, q).vanos(0, dist(p, q), ys[:25], OLIVE if k == 0 else BEIGE, .95, .3, .2, cols=1+k, trans=1.3)
    t.plano(BEIGE, [*face, (-792.7, -1969.5), (-796.3, -1970.8)], ys[24], True, t.mid)
    for p, q, c in (((-792.3, -1967.5), (-785.2, -1969.8), 4), ((-783.9, -1970.0), (-780.7, -1970.2), 3), ((-779.7, -1970.1), (-775, -1969.3), 3)):
        Lado(t, p, q).vanos(.2, dist(p, q)-.2, ys[:12], BEIGE, .95, .4, .2, cols=c, trans=1.4)
    t.muro(BEIGE, (-789.6, -1969.4), (-786.2, -1970.4), low[26]+.1, low[29]-.3, t.mid)
    void = Lado(t, (-784.1, -1970.4), (-781.0, -1970.5))
    void.vanos(0, void.width, low[26:30], BEIGE, .9, .3, .2, glass=NIGHT, cols=2)

    # East end of the south face: three-pane column and the tall pier.
    bays = [(2.3, 5.6)]
    e.fachada(16, pier, CREAM, bays)
    e.vanos(*bays[0], ys[:-1]+[pier-1.4], CREAM, .8, .35, .3, cols=3, trans=.95)
    e.tapa(CREAM, bays, pier-1.4, pier)
    t.lado(8).fachada(16, pier, BEIGE)
    t.lado(9).fachada(16, pier, BEIGE)
    t.muro(CREAM, R[6], R[7], 16, deck)

    # East face.
    f = t.lado(10)
    bays = [(1.35, 3.1), (3.3, 6.4), (7.1, 8.0), (8.4, 9.9), (10.1, 12.5)]
    f.fachada(16, north, OLIVE, bays)
    f.vanos(*bays[0], ys[:-2], OLIVE, .55, .35, .25, cols=3)
    f.hueco(*bays[1], ys[:-2], 1.3, OLIVE, PLASTER, 1.0, .25, front=('Concrete', 'bdb9a8'), out=.5)
    f.vanos(*bays[2], ys[:-2], OLIVE, .9, .5, .2, cols=1, glass=NIGHT)
    f.vanos(*bays[3], ys[:-2], OLIVE, .9, .5, .2, cols=2)
    f.hueco(*bays[4], ys[:-2], 1.5, OLIVE, SHADOW, .95, .25, front=OLIVE)
    for y in ys[:-6]:
        f.quad(PALE, .1, 1.2, y+.55, y+2.75, .05, t.mid)
        f.box(BEIGE, .05, 1.25, y-.1, y+.02, 0, .3, t.near)
    f.box(CREAM, 12.8, 16.7, 16, north+1.6, 0, .35, t.far, True)
    for y in top[6:10]:                             # upper storeys: one long window band
        f.box(WHITE, 0, 6.5, y-.3, y+.5, .5, .75, t.mid, True)
        f.quad(NIGHT, 0, 6.5, y+.5, y+2.8, .4, t.near)
        for u in (1.7, 2.3, 4.3, 5.1, 5.8):
            f.quad(FRAME, u-.05, u+.05, y+.5, y+2.8, .46, t.near)
        for u in (.9, 3.3, 6.2):
            f.quad(WHITE, u-.22, u+.22, y+.5, y+2.8, .5, t.near)
    g = t.lado(12)
    bays = [(.1, 1.5)]
    t.lado(11).fachada(16, north, OLIVE)
    g.fachada(16, north+1.2, WHITE, bays)
    g.hueco(*bays[0], ys[:-2], 1.3, WHITE, SHADOW, .95, .25, front=OLIVE)
    g.tapa(WHITE, bays, north, north+1.2)
    g.puntos(2.0, 2.6, ys[1:-3], 1.2, 2.0, OLIVE)
    g.puntos(3.9, 6.5, [y for y in ys[1:-3] if y != low[-1]], 1.55, 1.95)
    for y in [y for y in ys[1:-3] if y != low[-1]]:
        g.box(WHITE, 3.8, 6.6, y+1.95, y+2.03, 0, .12, t.near)

    # North face, from its east end.
    h = t.lado(13)
    bays = [(.7, 6.6), (7.3, 11.8), (20.1, 22.0), (22.4, 29.2)]
    h.fachada(16, north+1.0, WHITE, [(0.0, 30.5)])
    for a, b in ((0, .7), (6.6, 7.3), (22.0, 22.4), (29.2, h.width)):
        h.quad(WHITE, a, b, 16, north+1)
    h.vanos(.7, 6.6, ys[:-2], WHITE, .7, .45, .3, cols=6, trans=1.0)
    h.hueco(7.3, 11.8, ys[:-2], 1.9, WHITE, PLASTER, .9, .3)
    for y in ys[1:-3]:                              # angled slab edges in the recess
        t.mid.face(WHITE, h.at(9.6, y-.3, .9), h.at(7.3, y-.3, .02), h.at(7.3, y+.25, .02), h.at(9.6, y+.25, .9))
        t.mid.face(WHITE, h.at(11.8, y-.3, .02), h.at(9.6, y-.3, .9), h.at(9.6, y+.25, .9), h.at(11.8, y+.25, .02))
        t.mid.face(PLASTER, h.at(7.3, y-.3, .02), h.at(11.8, y-.3, .02), h.at(9.6, y-.3, .9))
    h.hueco(20.1, 22.0, ys[:-2], 1.2, WHITE, PLASTER, .9, .25)
    h.vanos(22.4, 29.2, ys[:-2], WHITE, .7, .45, .3, cols=7, trans=1.0)
    for a, b in bays:
        h.quad(WHITE, a, b, north, north+1)
    # Core: blank shaft over the roof with its pale sloping cap.
    a, b, c, d = h.xz(11.8, .25), h.xz(20.1, .25), h.xz(20.1, -19), h.xz(11.8, -19)
    t.prisma(OLIVE, (a, b, c, d), 16, 155.5)
    cap = [(0, 155.5), (0, 160.2), (-2.2, 163.2), (-5.6, 167), (-19.25, 167), (-19.25, 155.5)]
    for (d0, y0), (d1, y1) in zip(cap[:-1], cap[1:]):
        t.far.face(FRAME, h.at(11.8, y0, .25+d0), h.at(20.1, y0, .25+d0), h.at(20.1, y1, .25+d1), h.at(11.8, y1, .25+d1))
    for u, flip in ((11.8, 0), (20.1, 1)):
        pts = [h.at(u, y, .25+d) for d, y in cap]
        t.far.face(FRAME, *(pts if flip else pts[::-1]))

    # West side, seen only at a slant.
    w = t.lado(14)
    w.fachada(16, north+1, WHITE)
    w.puntos(1.5, 4.2, ys[1:-3], 1.55, 1.95)
    t.lado(15).fachada(16, north+1, WHITE)
    x = Lado(t, R[0], wave[0])
    bays = [(1.2, 3.4), (6.2, 8.4), (11.6, 14.4)]
    x.fachada(16, deck, OLIVE, bays)
    x.vanos(*bays[0], ys[:-1], OLIVE, .9, .5, .25, cols=2)
    x.hueco(*bays[1], ys[:-1], 1.3, OLIVE, SHADOW, .95, .25)
    x.vanos(*bays[2], ys[:-1], OLIVE, .9, .5, .25, cols=3)

    # Roofs, penthouse frame and the wall that ties it to the pier.
    mid = [R[15], R[11]]
    t.plano(ROOF, [R[15], R[11], R[12], R[13], R[14]], north)
    t.pretil(WHITE, [R[15], mover(R[11], R[10], .1), R[12], R[13], R[14]], north, 1.0, part=t.mid)
    south = [R[15], R[0], *wave, R[7], R[8], R[9], R[10], R[11]]
    t.plano(ROOF, south, deck)
    t.muro(CREAM, mid[1], mid[0], north, deck)
    west = [*wall[:2], (-789.4, -1969.9), (-788.6, -1974.5), (-797.1, -1974.9)]
    t.prisma(PLASTER, west, deck, top[11], ROOF)
    t.puertas(wall[:2], [deck])
    n = next(i for i, p in enumerate(wave) if p[0] > -789.2)
    t.onda(WHITE, wave[:n], junto(wave[:n], [(-796.2, -1972), (-789.3, -1972)]), top[11], .7, .3)
    for a, b, y0, y1 in (((-789.0, -1967.4), (-779.2, -1969.7), 152.3, 153.2), ((-789.5, -1966.9), (-778.8, -1969.3), 156.4, 158.4)):
        q = Lado(t, a, b)
        q.box(WHITE, 0, q.width, y0, y1, -.9, 0, t.far, True)
        for u in (.5, q.width/2, q.width-.6):
            if y1 > 156:
                t.columna(WHITE, q.xz(u, -.5), deck, y0, .4, 8, t.far)
    q = Lado(t, (-789.5, -1966.9), (-778.8, -1969.3))
    ring = [q.xz(0, -.9), q.xz(q.width, -.9), q.xz(q.width, -7.5), q.xz(0, -7.5)]
    t.prisma(SHADOW, [q.xz(.6, -3), q.xz(q.width-.4, -3), q.xz(q.width-.4, -7.5), q.xz(.6, -7.5)], deck, 156.4, part=t.mid)
    t.plano(WHITE, ring, 158.4)
    t.plano(WHITE, ring, 156.4, False, t.mid)
    for a, b in ((ring[1], ring[2]), (ring[2], ring[3]), (ring[3], ring[0])):
        t.muro(WHITE, a, b, 156.4, 158.4)
    z = Lado(t, (-779.2, -1969.7), e.xz(2.3, -.3))
    z.quad(BEIGE, 0, z.width, deck, 152.6)
    t.prisma(CREAM, [e.xz(2.7, -.95), e.xz(9.3, -.05), (-768.95, -1972.4), (-769.3, -1974.8), (-775.8, -1974)], deck, pier, ROOF)
    # White terrace frame on the east edge of the roof.
    for y0, y1 in ((147.6, 148.5), (150.9, 151.9)):
        f.box(WHITE, .2, 8.6, y0, y1, -.3, .1, t.mid, True)
    for u in (.3, 3, 5.7, 8.3):
        f.box(WHITE, u-.15, u+.15, north, 150.9, -.25, .05, t.mid, True)
    f.quad(NIGHT, 0, 8.4, north, 150.9, -1.6, t.mid)
    return t


def luxor300():
    t = Torre('w491142674', 'Torre 300')
    low = [16+3.12*n for n in range(1, 34)]         # slab 33 is the setback
    top = [low[-1]+3.5*k for k in range(1, 8)]      # seven taller storeys
    ys, roof, pier = [16, *low, *top], top[-1], 147.7
    drum = [*ys, 147.0, 151.5]
    t.podio(CREAM, t.foot, 16, 5)

    # Round corner. Its upper storeys stand further out.
    c = (-823.8, -1956.2)
    sky, rosy = ('Concrete', 'ded3ba'), ('Concrete', 'c6b5a8')
    for r, y0, y1, n0, n1 in ((7.3, 16, low[30], 0, 31), (8.3, low[30], drum[-1], 31, len(drum)-1)):
        a0, a1 = (214, 27) if r < 8 else (222, 34)
        edge, glass = arco(c, r, a0, a1, 18), arco(c, r-.45, a0, a1, 18)
        t.telon(glass, y0, y1, [MIST])
        t.montantes(glass, y0, y1, .85, .05, WHITE, .2)
        for p, q in zip(glass[::2], glass[1::2]):   # broad white piers between the panes
            f = Lado(t, p, q)
            f.quad(WHITE, -.28, .28, y0, y1, .12, t.mid)
        for n in range(n0, n1+1):
            y = drum[n]
            if n == n0 and n:
                continue
            for p, q, d, e in zip(edge, edge[1:], glass, glass[1:]):
                t.muro(CREAM, p, q, y-.3, y+.32, t.far if n % 2 else t.mid)
                t.plano(CREAM, (p, q, e, d), y+.32, True, t.near)
                t.plano(CREAM, (p, q, e, d), y-.3, False, t.near)
        # White framed bays with a solid sill, two panes each.
        for i in (8, 9) if r < 8 else (11, 12):
            f = Lado(t, edge[i], edge[i+1])
            for y in drum[n0:n1]:
                h = .95 if r < 8 else .6
                f.quad(WHITE, 0, f.width, y+.32, y+h, -.1, t.near)
                for a, b in ((0, .22), (f.width-.22, f.width)):
                    f.quad(WHITE, a, b, y+h, y+2.8, -.1, t.near)
        if r < 8:
            f = Lado(t, edge[17], edge[18])
            for y in drum[n0:n1]:
                f.quad(WHITE, 0, f.width, y+.32, y+.95, -.1, t.near)
    step = [*arco(c, 8.3, 222, 34, 14), *arco(c, 6.8, 27, 214, 14)]
    t.plano(CREAM, step, low[30]-.3, False, t.mid)
    for p, q in zip(edge, edge[1:]):
        t.muro(CREAM, p, q, low[30]-.9, low[30]-.3, t.mid)
    crown = suave([(-830.3, -1961.9), (-832.3, -1956.2), (-829.8, -1950.2), (-823.8, -1947.7), (-818.2, -1949.3), (-815.7, -1952.9),
                   (-815.0, -1957.0), (-815.8, -1960.8)], 18)
    for a, b, y0, y1, k in ((glass[-1], (-817.6, -1958.6), low[30], 151.6, 31), (arco(c, 6.85, 27, 27, 1)[0], (-819.3, -1954.4), 16, low[30], 0)):
        t.telon([a, b], y0, y1, [SAND])             # cheek between the drum and the first balcony
        for y in (drum[31:] if k else drum[:31]):
            t.muro(CREAM, a, b, max(y-.3, y0), y+.3, t.mid)
    for p, q in zip(crown, crown[1:]):
        t.muro(sky, p, q, 151.6, 157.0)
        t.muro(BEIGE, mover(q, c, .3), mover(p, c, .3), 153.5, 157.0, t.near)
        t.plano(sky, (p, q, mover(q, c, .3), mover(p, c, .3)), 157.0, True, t.near)
    t.plano(ROOF, crown, 153.5)
    t.plano(BEIGE, crown, 151.6, False, t.mid)
    t.muro(CREAM, crown[-1], crown[0], roof, 157.0)
    t.telon([(-817.6, -1958.6), (-816.0, -1960.6)], 147, 151.6, [SHADOW])
    t.muro(NIGHT, (-817.2, -1958.9), (-816.1, -1960.3), 147, 149.6, t.mid)

    # Balconies from the round corner to the east end.
    wave = suave([(-817.3, -1952.9), (-816.5, -1955.3), (-815.2, -1957.3), (-813.6, -1958.7), (-811.8, -1959.6),
                  (-810.0, -1960.4), (-808.5, -1961.6), (-807.6, -1963.5)], 12)
    wall = [(-819.3, -1954.4), (-818.3, -1957.0), (-816.6, -1959.2), (-814.3, -1960.9), (-811.6, -1962.1), (-809.6, -1963.2), (-808.2, -1965.3)]
    t.telon(wall, 16, roof, [SAND])
    t.puertas(wall, [*low[13:], *top[:-1]])
    t.puertas([*wall[:2]], low[5:13])
    t.puertas([*wall[-2:]], low[5:13], 1.9, 2.4)
    for y in low[13:]:
        t.onda(CREAM, wave, junto(wave, wall), y, soffit=rosy)
    for y in low[5:13]:                             # short balconies each side of the window columns
        a, b = tramo(wave, 0, .27), tramo(wave, .69, 1)
        mid = [(p[0]+(.35 if 0 < i < len(b)-1 else 0), p[1]+(.35 if 0 < i < len(b)-1 else 0)) for i, p in enumerate(b)]
        t.onda(CREAM, a, junto(a, tramo(wall, 0, .25)), y, soffit=rosy)
        t.onda(CREAM, mid, junto(b, tramo(wall, .7, 1)), y, soffit=rosy)
    sharp = suave([*wave[:7], (-810.6, -1960.9), (-809.4, -1961.5)], 10)
    back = tramo(wall, 0, .8)
    # On six taller storeys the edge runs out to a point and folds sharply back to the window bay.
    punta, seno, fin = (-807.4, -1961.85), (-808.1, -1964.7), (-808.3, -1966.0)
    pico = suave([*wave[:6], (-811.0, -1960.7), (-809.0, -1961.2), punta], 10)
    for y in top[:-1]:
        t.onda(CREAM, pico, junto(pico, back), y, ends=(True, False), soffit=rosy)
        t.onda(CREAM, [punta, seno], [back[-1], fin], y, ends=(False, False), soffit=rosy)
    for y in (roof, 147.0):
        if y == roof:                               # open corner two storeys high under the last slab
            half = tramo(sharp, 0, .6)
            t.onda(CREAM, half, junto(half, tramo(back, 0, .6)), y, soffit=rosy)
            continue
        t.onda(CREAM, sharp, junto(sharp, back), y, ends=(True, False), soffit=rosy)
        t.muro(CREAM, sharp[-1], (-808.3, -1966.0), y-.26, y+.78)
        t.plano(PLASTER, (sharp[-1], (-808.3, -1966.0), back[-1]), y-.26, False, t.mid)
    t.plano(CREAM, [*wave[6:], (-803.6, -1965.4), (-804.2, -1967.4), (-809.5, -1967.0), (-812, -1963.8)], low[32]+.02, True)
    # Two window columns on both sides of a tall pier, under the last full balcony.
    for a, b, k in ((.28, .44, 3), (.49, .68, 3)):
        p, q = tramo(wave, a, b)[0], tramo(wave, a, b)[-1]
        f = Lado(t, mover(p, (-823, -1969), 1.3), mover(q, (-823, -1969), 1.3))
        f.vanos(0, f.width, ys[:14], CREAM, .95, .35, .25, cols=k, trans=1.0)
    p = tramo(wave, .465, 1)[0]
    t.near.bar(TAUPE, mover(p, (-823, -1969), .9), (.75, -.66), .9, .7, t.floor+16, t.floor+low[13])
    t.columna(WHITE, mover(tramo(wave, .36, 1)[0], (-823, -1969), .8), low[13], roof, .36, 8)
    t.telon([back[-1], (-808.3, -1966.0)], low[32], 147, [SAND])
    t.telon(back, roof, 147, [SAND])
    t.plano(ROOF, sharp+[(-808.3, -1966.0)]+back[::-1], 147.0)
    t.muro(SAND, (-808.3, -1966.0), (-808.3, -1970), roof, 147.0)

    # East end of the south side: cream wall with three panes, then the tall pier.
    A, B, C, D = (-807.6, -1963.7), (-803.6, -1965.3), (-802.3, -1966.7), t.ring[16]
    f = Lado(t, A, B)
    w = f.width
    bays = [(.8, 3.5)]
    f.fachada(16, low[32], CREAM, bays)
    f.vanos(*bays[0], ys[:34], CREAM, .95, .55, .22, cols=3, bar=.16, frame=CREAM, glass=NIGHT)
    g = Lado(t, f.xz(.4, -1.5), f.xz(w, -1.5))
    g.vanos(0, g.width, [low[32], *top], CREAM, .5, .35, .25, cols=4, trans=1.1)
    for y in top:
        g.box(CREAM, -.5, g.width, y-.3, y+.5, 0, .35, t.mid, True)
    g.quad(CREAM, 0, g.width, roof, roof+.9)
    t.muro(CREAM, f.xz(w, -1.5), f.xz(w, 0), low[32], roof, t.mid)
    Lado(t, B, C).fachada(16, pier, TAUPE)
    Lado(t, C, D).fachada(16, pier, CREAM)
    f = Lado(t, B, C)
    for y in ys[1:-1]:
        f.box(CREAM, .1, .6, y-.1, y+.1, 0, .3, t.near)

    # East side, seen at a slant: curved white balcony ends, then windows.
    f = t.lado(16)
    bays = [(1.0, 4.0), (5.6, 7.4), (8.6, 10.4), (11.4, 14.0)]
    f.fachada(16, roof, TAUPE, bays)
    f.hueco(*bays[0], ys, 1.3, TAUPE, SHADOW, .85, .25, front=CREAM, out=.45)
    f.vanos(*bays[1], ys, TAUPE, .95, .5, .22, cols=2, glass=NIGHT)
    f.vanos(*bays[2], ys, TAUPE, .95, .5, .22, cols=2, glass=NIGHT)
    f.hueco(*bays[3], ys, 1.3, TAUPE, SHADOW, .85, .25, front=CREAM, out=.45)

    # North face from its east end: framed windows, balcony recess, blank core, west windows.
    f = t.lado(17)
    brown, cut = [ys[36], *ys[37:]], ys[36]
    f.fachada(16, cut, CREAM, [(1.1, 5.2), (6.0, 10.4)])
    f.quad(OLIVE, 0, 5.3, cut, roof)
    f.quad(WHITE, 5.3, 6.0, cut, roof)
    f.vanos(1.1, 5.2, ys[:37], CREAM, .55, .4, .28, cols=6, trans=.85)
    f.quad(CREAM, 3.0, 3.3, 16, cut, .03, t.mid)
    for y in brown[:-1]:
        f.box(CREAM, 1.9, 5.1, y+.35, y+.6, 0, .12, t.near)
        f.quad(GLASS, 2.2, 5.0, y+.6, y+2.9, .05, t.mid)
        for u in (2.2, 3.1, 4.0, 4.92):
            f.quad(CREAM, u, u+.08, y+.6, y+2.9, .09, t.near)
    f.hueco(6.0, 10.4, ys, 1.6, WHITE, PLASTER, .3, .12, front=CREAM, out=.25)
    f.quad(PLASTER, 2.3, 6.0, roof+.3, roof+2.9, .03, t.mid)
    for i in range(9):
        f.quad(SHADOW, 2.4, 5.9, roof+.45+i*.27, roof+.55+i*.27, .07, t.near)
    t.lado(18).fachada(16, 156.5, OLIVE)
    k = t.lado(19)
    k.quad(OLIVE, 0, k.width, 16, 156.5)
    t.lado(20).fachada(16, 156.5, CREAM)
    a, b = k.xz(0, -7.2), k.xz(k.width, -7.2)
    t.muro(OLIVE, k.xz(k.width), b, roof, 156.5)
    t.muro(OLIVE, a, k.xz(0), roof, 156.5)
    t.muro(OLIVE, b, a, roof, 156.5)
    cap = [(0, 156.5), (0, 160.3), (.7, 161.5), (1.9, 162), (k.width, 162), (k.width, 156.5)]
    k.shape(CAP, [(u, y) for u, y in cap])
    t.far.face(CAP, *[k.at(u, y, -7.2) for u, y in cap[::-1]])
    for (u0, y0), (u1, y1) in zip(cap[:-1], cap[1:]):
        t.far.face(CAP, k.at(u0, y0, 0), k.at(u0, y0, -7.2), k.at(u1, y1, -7.2), k.at(u1, y1, 0))
    f = t.lado(21)
    f.fachada(16, roof, TAUPE, [(.3, 6.0)])
    f.vanos(.3, 6.0, ys[:35], CREAM, .75, .35, .25, cols=5, trans=1.0)
    f.quad(TAUPE, .3, 6.0, ys[34], roof)
    for y in ys[1:34]:
        f.box(CREAM, .2, 6.1, y-.12, y+.06, 0, .55, t.mid, True)
        f.box(CREAM, 6.6, 8.0, y-.1, y+.04, 0, .4, t.near)
        f.quad(NIGHT, 6.8, 7.6, y+1.3, y+2.3, .05, t.mid)
    f.box(CREAM, .2, 6.1, ys[34]-.4, ys[34]+.5, 0, .6, t.mid, True)
    for y in top[:-2]:
        for u in (.3, 1.4, 2.5, 3.6, 5.3):
            f.quad(NIGHT, u, u+.8+.3*(u > 5), y+1.2, y+2.3, .05, t.mid)
        f.box(CREAM, .2, 6.5, y+1.02, y+1.14, 0, .12, t.near)
    f.quad(BRICK, 1.5, f.width-.1, top[-2]-.2, roof+.85, .15, t.mid)
    w = t.lado(22)
    w.fachada(16, roof, CREAM, [(3.4, 5.8)])
    w.vanos(3.4, 5.8, ys, CREAM, .95, .5, .22, cols=2)
    w = Lado(t, t.ring[23], (-828.9, -1961.0))
    w.fachada(16, roof, CREAM)
    w.puntos(1.4, 2.4, ys[1:-1], 1.2, 2.2, CREAM)

    # Roof, glass box and flat frames between the drum and the core.
    rim = [*wave, B, C, *t.ring[16:], (-828.9, -1961.0), (-826, -1950.5)]
    t.plano(ROOF, rim, roof)
    for i in (16, 17, 21, 22):
        q = t.lado(i)
        q.box(CREAM, 0, q.width, roof, roof+.9, -.2, 0, t.mid, True)
    t.prisma(CREAM, [B, C, D, (-805.6, -1971.3), (-805.9, -1966.2)], roof, pier, ROOF)
    t.muro(CREAM, (-808.3, -1966.0), (-805.9, -1966.2), roof, roof+3.2)
    t.prisma(('Glass', '76858f'), [(-816.4, -1963.0), (-812.2, -1963.4), (-811.4, -1969.0), (-817.0, -1969.0)], roof, 153.2, ROOF)
    t.montantes([(-816.4, -1963.0), (-812.2, -1963.4)], 147.4, 153.2, 1.1, .05, STEEL)
    t.prisma(CREAM, [(-809.0, -1966.5), (-803.2, -1968.3), (-805.0, -1975.5), (-811.0, -1974.0)], roof, 150.2, ROOF)
    return t


def luxor100():
    """Two shafts on one podium, split by an open slot and joined from the ninth slab up."""
    t = Torre('w491144018', 'Torres 100 y 200')
    Y = [16+3.1*k for k in range(29)]
    t.podio(CREAM, t.foot, 16, 5)
    E = t.lado(1)
    L, join = E.width, Y[9]
    SLOT = (18.3, 21.5)

    def curva(u):                                   # the south shaft swells, the north one is hollow
        return 1.3*sin(pi*u/SLOT[0]) if u < SLOT[0] else -1.1*sin(pi*(u-SLOT[1])/(L-SLOT[1])) if u > SLOT[1] else 0

    def linea(u0, u1, d=0, n=None):
        n = n or max(2, round((u1-u0)/2.6))
        return [E.xz(u0+(u1-u0)*i/n, curva(min(max(u0+(u1-u0)*i/n, 0), L))+d) for i in range(n+1)]

    def corte(u0, u1, d0=-60, d1=5):
        strip = Polygon([E.xz(u0, d0), E.xz(u1, d0), E.xz(u1, d1), E.xz(u0, d1)])
        return max(polygons(Polygon(t.ring).intersection(strip)), key=lambda g: g.area)

    def patio(shape, y1, skip):
        """Side and rear walls: bays by wall length, mostly blank white."""
        ring = list(orient(shape, -1).exterior.coords)[:-1]
        for p, q in zip(ring, ring[1:]+ring[:1]):
            f = Lado(t, p, q)
            w = f.width
            if w < .05 or skip(f.xz(w/2)):
                continue
            ys = [y for y in Y if y <= y1+.01]
            bays = [(w*.1, w*.1+2.4), (w*.5-1.5, w*.5+1.5), (w*.9-2.0, w*.9)] if w > 9 else \
                   [(w*.5-1.5, w*.5+1.5)] if w > 5.5 else [(w*.5-.8, w*.5+.8)] if w > 3 else []
            if 5.5 < w < 9.5:                       # window boxes in two columns on the end walls
                bays = [(w*.12, w*.12+1.9), (w*.88-1.9, w*.88)]
                f.fachada(16, y1, WHITE, bays)
                for b in bays:
                    f.vanos(*b, ys, WHITE, .9, .5, .2, cols=2, trans=1.25)
                    for y in ys[:-1]:
                        f.box(WHITE, b[0]-.12, b[1]+.12, y+.35, y+.95, 0, .55, t.mid, True)
                        f.box(WHITE, b[0]-.12, b[1]+.12, y+2.45, y+2.7, 0, .55, t.near, True)
                        f.quad(GLASS, b[0], b[1], y+.95, y+2.45, .5, t.near)
                        f.quad(WHITE, (b[0]+b[1])/2-.06, (b[0]+b[1])/2+.06, y+.95, y+2.45, .55, t.near)
                continue
            f.fachada(16, y1, WHITE, bays)
            for i, b in enumerate(bays):
                if len(bays) == 3 and i == 1 or len(bays) == 1 and w > 5.5:
                    f.hueco(*b, ys, 1.3, WHITE, PLASTER, .95, .25, door=(.1, .9))
                else:
                    f.vanos(*b, ys, WHITE, .95, .5, .24, cols=2, trans=1.25)

    line = lambda u: lambda p: abs((p[0]-E.p[0])*E.a[0]+(p[1]-E.p[1])*E.a[1]-u) < .03
    front = lambda p: abs((p[0]-E.p[0])*E.n[0]+(p[1]-E.p[1])*E.n[1]) < .05
    south, north = corte(-9, SLOT[0]), corte(SLOT[1], L+9)
    bridge, rest = corte(*SLOT), corte(SLOT[1], 28.5)
    tail = corte(39.6, L+9)
    mass = max(polygons(north.difference(tail.buffer(1e-4))), key=lambda g: g.area)
    for shape, top in ((south, Y[26]), (bridge, Y[23]), (rest, Y[23])):
        t.plano(ROOF, list(shape.exterior.coords)[:-1], top)
    t.plano(ROOF, list(orient(mass.difference(rest.buffer(1e-4)), -1).exterior.coords)[:-1], Y[22])
    t.plano(ROOF, list(tail.exterior.coords)[:-1], Y[19])
    t.plano(SAND, list(bridge.exterior.coords)[:-1], join, False)
    wide = lambda g: [(p, q) for p, q in zip(list(orient(g, -1).exterior.coords), list(orient(g, -1).exterior.coords)[1:])]
    for g, u, lo, hi in ((south, SLOT[0], Y[23], Y[26]), (south, SLOT[0], 16, join), (north, SLOT[1], 16, join),
                         (rest, 28.5, Y[22], Y[23])):
        for p, q in wide(g):                        # walls of the slot and steps of the roofline
            f = Lado(t, p, q)
            if line(u)(f.xz(f.width/2)):
                f.quad(WHITE, 0, f.width, lo, hi)
                if lo == 16:
                    f.puntos(f.width*.3, f.width*.3+.9, Y[:9], 1.2, 2.1)
                    f.puntos(f.width*.65, f.width*.65+.9, Y[:9], 1.2, 2.1)
    for p, q in wide(tail):
        if line(39.6)(((p[0]+q[0])/2, (p[1]+q[1])/2)):
            t.muro(WHITE, q, p, Y[19], Y[22])
    patio(south, Y[26], lambda p: front(p) or line(SLOT[0])(p))
    patio(north, Y[19], lambda p: front(p) or line(SLOT[1])(p))
    for p, q in wide(mass):
        f = Lado(t, p, q)
        m = f.xz(f.width/2)
        if not (front(m) or line(SLOT[1])(m) or line(39.6)(m)):
            f.quad(WHITE, 0, f.width, Y[19], Y[22])
            if f.width > 5:
                f.puntos(f.width*.5-1, f.width*.5+1, Y[19:22], .9, 2.5, WHITE)
    for p, q in wide(rest):
        m = Lado(t, p, q).xz(dist(p, q)/2)
        if not (front(m) or line(SLOT[1])(m) or line(28.5)(m)):
            t.muro(WHITE, p, q, Y[22], Y[23])
    for p, q in wide(bridge):
        f = Lado(t, p, q)
        if f.width > 2 and not (front(f.xz(f.width/2)) or line(SLOT[0])(f.xz(f.width/2)) or line(SLOT[1])(f.xz(f.width/2))):
            f.fachada(join, Y[23], WHITE, [(.8, 2.4)])
            f.vanos(.8, 2.4, Y[9:24], WHITE, .95, .5, .24, cols=2)

    # Joined part: shallow recess with small windows, and the tall white blade in front of it.
    E.quad(SAND, *SLOT, join, Y[23], -1.3)
    E.vanos(18.9, 20.2, Y[9:24], WHITE, .8, .5, .15, cols=2, trans=1.3, d=-1.1)
    for k in range(9, 24):
        E.box(WHITE, SLOT[0], 20.2, Y[k]-.3, Y[k]+.45, -1.1, -.1, t.mid, True)
    E.box(WHITE, 20.3, 21.1, join-.2, Y[24]+1.6, -1.3, .75, t.far, True)

    # East face: curved balconies, round columns, window bays.
    def tramo_este(u0, u1, ks, depth=2.0, **kw):
        out, back = linea(u0, u1), linea(u0, u1, -depth)
        for k in ks:
            t.onda(WHITE, out, back, Y[k], h=.8, under=.3, soffit=SAND, **kw)
    wall = linea(0, SLOT[0], -2.0, 9)
    t.telon(wall, 16, Y[26], [SAND, NIGHT, SAND])
    t.montantes(wall, 16, Y[26], .9)
    t.puertas(wall, Y[1:26])
    tramo_este(0, SLOT[0], range(1, 27))
    wall = linea(SLOT[1], 39.0, -2.0, 7)
    t.telon(wall, 16, Y[22], [NIGHT, NIGHT, SAND, SAND, SAND, SAND, SAND])
    t.montantes(wall, 16, Y[22], .9)
    t.telon(linea(SLOT[1], 28.5, -2.0, 3), Y[22], Y[23], [SAND])
    wall = linea(39.0, L, -2.0, 3)
    t.telon(wall, 16, Y[19], [SAND, NIGHT, SAND])
    t.montantes(wall, 16, Y[19], .9)
    t.telon(linea(39.0, 39.6, -2.0, 1), Y[19], Y[22], [WHITE])
    tramo_este(SLOT[1], L, range(6, 20))
    tramo_este(SLOT[1], 39.6, range(20, 23))
    tramo_este(SLOT[1], 28.5, [23])
    for k in range(1, 6):                           # lower slabs stay behind the columns
        out, back = linea(SLOT[1]+.9, L, -.5), linea(SLOT[1]+.9, L, -2.0)
        t.onda(WHITE, out, back, Y[k], h=.8, under=.3, soffit=SAND)
    for u, top, r, d in ((2.0, 24, .28, -.75), (4.3, 26, .42, -.75), (17.6, 26, .45, -.7), (22.3, 9, .48, -.35), (29.0, 23, .48, -.75),
                         (35.4, 22, .45, -.75), (42.3, 19, .28, -.75)):
        t.columna(WHITE, E.xz(u, curva(u)+d), 16, Y[top], r, 10)
    for u, top in ((3.3, 25), (39.0, 21)):
        f = E.xz(u, curva(u)-.8)
        t.near.bar(WHITE, f, E.n, 1.2, .22, t.floor+16, t.floor+Y[top])
    for k in range(2, 22):                          # second beam between the paired supports
        y = Y[k]+1.45
        t.mid.solid(WHITE, [(*E.xz(u, curva(u)+d), t.floor+y) for u, d in ((38.8, -.55), (35.8, -.55), (35.8, -.8), (38.8, -.8))],
                    [(*E.xz(u, curva(u)+d), t.floor+y+.42) for u, d in ((38.8, -.55), (35.8, -.55), (35.8, -.8), (38.8, -.8))])
    bay = linea(29.6, 35.0, -.85, 3)                # glazed bays with white bars between two columns
    for p, q in zip(bay, bay[1:]):
        f = Lado(t, p, q)
        f.quad(MIST, 0, f.width, 16, Y[22], 0, t.mid)
        for i in range(3):
            f.quad(WHITE, i*f.width/3, i*f.width/3+.14, 16, Y[22], .05, t.near)
        for k in range(1, 22):
            f.quad(WHITE, 0, f.width, Y[k]+1.55, Y[k]+1.66, .06, t.near)

    for u, d0, top, flip in ((0, -2.0, Y[26], 0), (SLOT[0], -2.0, Y[26], 1), (SLOT[1], -2.0, Y[23], 0), (L, -2.0, Y[19], 1)):
        a, b = E.xz(u, 0), E.xz(u, d0)              # cheeks that close the balcony recess
        t.muro(WHITE, *((b, a) if flip else (a, b)), 16, top)

    # Roofline: open frame two storeys high on the south shaft, then steps down to the north.
    for y0, y1, u0, u1 in ((Y[26]-.35, Y[26]+.85, 4.0, 18.4), (Y[27]-.2, Y[27]+.5, -1.2, 6.0), (102.0, 102.9, -1.4, 6.2)):
        E.box(WHITE, u0, u1, y0, y1, -5.5 if u1 > 9 else -4.8, 1.3 if u1 > 9 else .9, t.far, True)
    for u in (-.9, 2.6, 5.6):
        for d in (.55, -4.4):
            p = E.xz(u, d)
            t.far.bar(WHITE, p, E.a, .5, .5, t.floor+Y[26], t.floor+102.0)
    t.prisma(CREAM, [E.xz(3, -7), E.xz(9.5, -7), E.xz(9.5, -13), E.xz(3, -13)], Y[26], Y[26]+4.2, ROOF)
    for y, u0, u1 in ((Y[23]+.9, 28.5, 35.2), (Y[22]+.8, 28.5, 40.4)):
        E.box(WHITE, u0, u1, y-.55, y, -6, curva(32)+.35, t.far, True)
    for u in (29.0, 34.8):
        t.columna(WHITE, E.xz(u, curva(u)-.6), Y[22], Y[23]+.4, .4, 8)
    for i in range(3):                              # ribs beside the last column
        E.box(WHITE, 39.7, 41.4, Y[21]+.1+i*.95, Y[21]+.6+i*.95, -4, -.6, t.mid, True)
    t.prisma(CREAM, [E.xz(35.5, -3.4), E.xz(42, -3.4), E.xz(42, -9), E.xz(35.5, -9)], Y[22], Y[22]+4.6, ROOF)
    # Lift core with its bevelled top.
    a = [E.xz(u, d) for u, d in ((14, -10), (22.5, -10), (22.5, -17.5), (14, -17.5))]
    b = [E.xz(u, d) for u, d in ((15.8, -10), (20.7, -10), (20.7, -17.5), (15.8, -17.5))]
    t.prisma(CREAM, a, Y[23], 105)
    for i in range(4):
        t.far.face(CREAM, (*a[(i+1) % 4], t.floor+105), (*a[i], t.floor+105), (*b[i], t.floor+108), (*b[(i+1) % 4], t.floor+108))
    t.plano(CREAM, b, 108)
    return t


def caras(t, ring, ys, top, wall, specs, default=()):
    """Walls of one shaft. specs[i] = (wall colour, top, bays), bays as (kind, u0, u1, options)."""
    for i, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
        color, high, bays = specs.get(i, (wall, top, default if dist(p, q) > 6 else ()))
        f = Lado(t, p, q)
        open_ = [b for b in bays if b[0] in 'vhn']
        f.fachada(ys[0], high, color, [b[1:3] for b in open_])
        for kind, a, b, *o in bays:
            o = dict(o[0]) if o else {}
            cut = o.pop('desde', 0), o.pop('hasta', len(ys))
            use = [y for y in ys[slice(*cut)] if y <= high+.01]
            if kind == 'v':
                f.vanos(a, b, use, o.pop('wall', color), **o)
            elif kind == 'h':
                f.hueco(a, b, use, o.pop('depth', 1.5), o.pop('wall', color), **o)
            elif kind == 'n':
                f.nicho(o.get('color', SLATE), a, b, use[0], use[-1], o.get('r', .5), color)
            elif kind == 'p':
                f.puntos(a, b, use[:-1], **o)
            elif kind == 'b':
                f.volado(o.pop('color', WHITE), a, b, use[:-1], **o)
            elif kind == 'q':
                f.box(o.get('color', WHITE), a, b, ys[0], o.get('top', high), 0, o.get('out', .3), t.far, True)
            if kind in 'vhn':
                if high-use[-1] > .01 and cut[1] == len(ys):
                    f.quad(color, a, b, use[-1], high)


def kubic():
    t = Torre('w907789645', 'Kubic')
    ys = [12.8+3.2*k for k in range(19)]
    top, north, south = ys[-1], t.all[0], t.all[1]
    grey = ('Concrete', 'b3b8ba')
    t.podio(WHITE, t.all[2], 12.8, 4)
    win = dict(sill=1.35, head=.5, cols=2, r=.22, glass=NIGHT)
    slab = dict(cols=3, sill=.95, head=.45, trans=1.3)
    # South shaft: blank wing, grey recess with one window row per storey, wing with small balconies.
    caras(t, south, ys, top, WHITE, {
        19: (WHITE, top+1.2, ()), 20: (WHITE, top+1.2, ()), 17: (WHITE, top+1.2, ()),
        18: (grey, top+1.2, [('v', 2.6, 4.4, win), ('v', 10.8, 12.6, win)]),
        16: (WHITE, top+1.2, [('h', 2.6, 6.1, dict(back=grey))]),
        0: (grey, top, ()), 1: (grey, top, ()), 2: (grey, top, [('v', .7, 4.3, dict(win, wall=grey, cols=3))]), 3: (SLATE, top, ()),
        4: (WHITE, top, [('b', 1.2, 2.9, dict(out=.9, h=.75))]),
        7: (WHITE, top, [('v', 2.0, 4.0, slab), ('h', 6.0, 9.4, dict(back=grey)), ('v', 11.4, 13.4, slab)]),
        8: (WHITE, top, [('v', 2.6, 4.8, slab)]),
        9: (WHITE, top, [('v', 2.8, 4.8, slab)]), 11: (grey, top, [('v', 1.2, 4.9, dict(win, wall=grey, cols=3))]),
        15: (WHITE, top+1.2, [('v', 3.8, 5.8, slab)])})
    # North shaft: the same plan turned round, seen in no photo.
    caras(t, north, ys, top, WHITE, {
        15: (WHITE, top+1.2, ()), 14: (WHITE, top+1.2, ()), 17: (WHITE, top+1.2, ()),
        16: (grey, top+1.2, [('v', 3.6, 5.4, win), ('v', 11.8, 13.6, win)]),
        18: (WHITE, top+1.2, [('h', 2.6, 6.1, dict(back=grey))]),
        11: (grey, top, [('v', .9, 4.5, dict(win, wall=grey, cols=3))]), 10: (SLATE, top, ()),
        9: (WHITE, top, [('b', 6.4, 8.1, dict(out=.9, h=.75))]),
        6: (WHITE, top, [('v', 1.7, 3.7, slab), ('h', 5.7, 9.1, dict(back=grey)), ('v', 11.1, 13.1, slab)]),
        5: (WHITE, top, [('v', 2.5, 4.7, slab)]),
        4: (WHITE, top, [('v', 2.8, 4.8, slab)]), 2: (grey, top, [('v', 1.2, 4.9, dict(win, wall=grey, cols=3))]),
        19: (WHITE, top+1.2, [('v', 3.8, 5.8, slab)])})
    for ring in (north, south):
        t.plano(ROOF, ring, top)
        for p, q in zip(ring, ring[1:]+ring[:1]):
            f = Lado(t, p, q)
            if f.width > .25:
                f.box(WHITE, 0, f.width, top, top+1.2, -.3, -.06, t.mid, True)
    return t


def cangrejo507():
    t = Torre('w528002434', 'Torre 507')
    ys = [16+3.0*k for k in range(18)]
    roof, W = ys[-1], ('Concrete', 'dcdad3')
    t.podio(W, t.foot, 16, 5)
    teal = dict(cols=2, sill=.75, head=.45, glass=TEAL, trans=1.15)
    small = dict(lo=1.3, hi=2.1, glass=NIGHT)
    caras(t, t.ring, ys, roof, W, {
        0: (W, roof, [('h', .8, 5.3, dict(depth=1.7, back=TEAL, glass=TEAL, door=(.05, .95), h=.7, under=.35, front=WHITE)),
                      ('v', 5.9, 7.5, teal), ('n', 8.6, 10.9, dict(color=MAUVE, r=.45)), ('p', 12.0, 12.5, small),
                      ('q', 0, .75, dict(color=WHITE, out=.2, top=roof-.4))]),
        11: (W, roof, [('b', .7, 2.4, dict(out=.85, h=.8))]),
        10: (W, roof, [('p', 2.2, 3.0, small)]),
        9: (W, roof, [('n', 2.4, 3.9, dict(color=MAUVE, r=.6)), ('v', 5.6, 7.2, teal), ('v', 9.4, 11.0, teal), ('p', 14.3, 15.1, small)]),
        7: (W, roof, [('v', 1.6, 3.2, teal), ('h', 4.6, 7.6, dict(h=.8, front=WHITE, glass=TEAL))]),
        1: (W, roof, [('h', 5.2, 8.9, dict(h=.8, front=WHITE, glass=TEAL)), ('p', 10.2, 11.1, small), ('v', 19.2, 20.8, teal),
                      ('h', 22.4, 26.6, dict(h=.8, front=WHITE, glass=TEAL, door=(.1, .6))), ('p', 30.4, 31.2, small)]),
        2: (W, roof, [('h', .5, 3.0, dict(h=.8, front=WHITE, glass=TEAL))]),
        4: (W, roof, [('h', 1.6, 5.4, dict(h=.8, front=WHITE, glass=TEAL)), ('p', 6.9, 7.7, small)]),
        6: (W, roof, [('v', 1.6, 3.6, teal)])})
    t.plano(ROOF, t.ring, roof)
    S, Ea = t.lado(0), t.lado(1)
    # Terrace slab, glazed penthouse set back, and the tall blocks beside and behind it.
    S.box(W, -.2, 6.2, roof-.45, roof+1.0, -1.2, 1.0, t.far, True)
    t.prisma(TEAL, [S.xz(1.2, -2.4), S.xz(3.4, -2.4), S.xz(3.4, -9), S.xz(1.2, -9)], roof, roof+3.3, ROOF)
    t.montantes([S.xz(1.2, -9), S.xz(1.2, -2.4)], roof, roof+3.3, 1.1, .06, WHITE, .12)
    # Glazed enclosure under the projecting cap: three panes, the last one wide.
    t.prisma(W, [S.xz(3.4, -1.2), S.xz(8.0, -1.2), S.xz(8.0, -9), S.xz(3.4, -9)], roof, roof+4.5)
    f = Lado(t, S.xz(3.4, -1.2), S.xz(8.0, -1.2))
    f.quad(TEAL, .28, 4.6, roof+2.6, roof+4.5, .02)
    for a in (1.4, 2.65):
        f.quad(WHITE, a, a+.22, roof+2.6, roof+4.5, .05, t.mid)
    t.prisma(W, [S.xz(3.2, -1.0), S.xz(8.0, -1.0), S.xz(8.0, -9.5), S.xz(3.2, -9.5)], roof+4.5, roof+5.9, ROOF, foot=True)
    t.prisma(W, [S.xz(8.0, -.1), S.xz(12.55, -.1), Ea.xz(8.8, -.05), Ea.xz(8.8, -4.6)], roof, roof+6.3, ROOF)
    for a, b in ((9.3, 12.0),):
        S.box(W, a, b, roof+4.5, roof+4.65, -.1, .08, t.near, True)
    f = Ea
    f.quad(TEAL, 2.4, 8.5, roof+.7, roof+2.5, .02, t.mid)
    for u in (2.4, 3.9, 5.4, 6.9, 8.42):
        f.quad(WHITE, u, u+.08, roof+.7, roof+2.5, .07, t.near)
    # Lift core: flush with the east wall, about eleven metres over the roof.
    f.box(W, 11.7, 18.6, 16, 79, -7.5, .3, t.far, True)
    f.box(W, 18.6, 20.9, roof, 74.5, -5.5, .05, t.far, True)
    t.muro(W, f.xz(18.6, -7.5), f.xz(11.7, -7.5), roof, 79)
    for i, a, b in ((1, 20.9, 31.9), (2, 0, 3.6), (4, 0, 8.4), (6, 0, 5.4), (7, 0, 9.1), (9, 0, 15.9), (3, 0, 99), (5, 0, 99), (8, 0, 99), (10, 0, 99)):
        q = t.lado(i)
        q.box(W, a, min(b, q.width), roof, roof+.9, -.2, .15 if i == 1 else 0, t.mid, True)
    return t


def mandalay():
    t = Torre('w1315836342', 'Mandalay')
    ys = [16+(57.6-16)/14*k for k in range(15)]
    roof = ys[-1]
    t.podio(WHITE, t.foot, 16, 4)
    win = dict(cols=2, sill=.85, head=.45, trans=1.45, glass=NIGHT)
    open_ = dict(depth=1.9, solid=False, back=SAND, door=(.2, .8), under=.28)
    face = (WHITE, roof, [('v', .9, 2.3, win), ('h', 5.1, 8.35, open_), ('h', 9.15, 12.2, open_), ('v', 14.4, 15.7, win)])
    side = [('v', 2.6, 4.2, win), ('v', 6.0, 7.2, win)]
    caras(t, t.ring, ys, roof, WHITE, {10: face, 4: face, 11: (WHITE, roof, side), 3: (WHITE, roof, side), 5: (WHITE, roof, side), 9: (WHITE, roof, side),
                                       1: (WHITE, roof, [('v', 2.2, 3.6, win), ('v', 6.5, 7.9, win), ('v', 10.8, 12.2, win)]),
                                       7: (WHITE, roof, [('v', 2.2, 3.6, win), ('v', 6.5, 7.9, win), ('v', 10.8, 12.2, win)])})
    t.plano(ROOF, t.ring, roof)
    for i in (10, 4):
        f = t.lado(i)
        for a, b, out, top in ((2.5, 5.05, .7, roof+2.0), (12.25, 14.2, .35, roof+1.3)):
            f.box(WHITE, a, b, 16, top, -.3, out, t.far, True)
        f.box(WHITE, 14.2, f.width, roof, roof+1.3, -.3, 0, t.far, True)
        f.box(WHITE, 0, 2.5, roof, roof+.5, -.3, 0, t.far, True)
        if i == 10:                                 # orange fin and bowed canopy, seen on the south side only
            f.box(ORANGE, 8.35, 9.15, 16, roof-.1, -1.2, .25, t.far, True)
            bow = [(5.05+7.2*k/8, .55+1.3*sin(pi*k/8)) for k in range(9)]
            for (u, d), (v, e) in zip(bow, bow[1:]):
                lo, hi = roof-.1, roof+1.0
                t.far.face(ORANGE, f.at(v, lo, e), f.at(u, lo, d), f.at(u, hi, d), f.at(v, hi, e))
                t.far.face(WHITE, f.at(u, lo, -.2), f.at(v, lo, -.2), f.at(v, lo, e), f.at(u, lo, d))
                t.mid.face(ORANGE, f.at(v, hi, -.2), f.at(u, hi, -.2), f.at(u, hi, d), f.at(v, hi, e))
        else:
            f.box(WHITE, 8.35, 9.15, 16, roof+.6, -1.2, .1, t.far, True)
    f = t.lado(10)
    t.prisma(SHADOW, [f.xz(3, -1.5), f.xz(15.6, -1.5), f.xz(15.6, -9), f.xz(3, -9)], roof, roof+2.1, ROOF)
    f.box(('Concrete', '55524f'), 3.4, 15.9, roof+2.1, roof+2.6, -9.5, -.6, t.far, True)
    for i in (n for n in range(len(t.ring)) if n not in (4, 10)):
        q = t.lado(i)
        q.box(WHITE, 0, q.width, roof, roof+.9, -.2, 0, t.mid, True)
    return t


def zaphiro():
    t = Torre('w907778694', 'Zaphiro')
    ys = [9.6+(60.8-9.6)/18*k for k in range(19)]
    roof = ys[-1]
    t.podio(WHITE, t.foot, 9.6, 3)
    sea = ('Glass', '6a87a3')
    grid = dict(sill=.12, head=.3, r=.35, glass=sea, cols=2, trans=.95)
    small = dict(lo=1.25, hi=1.85)
    rose = dict(sill=.1, head=.3, r=.3, glass=('Glass', '8d8388'), cols=3, trans=.95)
    long = [('p', 1.3, 2.0, small), ('v', 4.4, 8.7, rose), ('v', 9.8, 11.7, dict(cols=2, sill=.5, head=.35, r=.3)),
            ('h', 13.2, 16.2, dict(h=.5, under=.3)), ('n', 18.6, 20.3, dict(color=('Concrete', 'a9abad'), r=.9)),
            ('v', 21.0, 25.2, dict(cols=3, sill=.3, head=.35, r=.35, trans=1.1)), ('p', 27.6, 28.3, small)]
    back = [(k, 33.2-b, 33.2-a, *o) for k, a, b, *o in long]
    caras(t, t.ring, ys, roof, WHITE, {
        1: (WHITE, roof+.9, [('v', .5, 3.8, grid), ('v', 4.3, 7.0, grid), ('v', 7.6, 10.6, grid), ('v', 11.2, 14.1, grid), ('q', 14.5, 16.1, dict(out=.35, top=roof+2))]),
        3: (WHITE, roof+.9, [('v', .4, 4.0, grid), ('v', 4.8, 7.7, grid), ('v', 8.6, 11.9, grid), ('v', 12.7, 16.2, grid)]),
        2: (WHITE, roof+.9, long), 0: (WHITE, roof+.9, back)})
    t.plano(ROOF, t.ring, roof)
    S, Wf = t.lado(2), t.lado(1)
    for i, c in ((0, WHITE), (1, WHITE), (2, WHITE), (3, WHITE)):
        q = t.lado(i)
        q.box(c, 0, q.width, roof, roof+.9, -.3, -.06, t.near, True)
    pink = ('Concrete', 'd9d0cf')
    block = lambda a, b, d0, d1, y, c=WHITE: t.prisma(c, [S.xz(a, d1), S.xz(b, d1), S.xz(b, d0), S.xz(a, d0)], roof, y, ROOF)
    block(.5, 5.5, -13.2, -8.6, 63.0, pink)
    block(.5, 7.5, -8.6, -1.6, 64.4, pink)
    block(7.5, 15.5, -11.5, -1.2, 67.4)
    block(24.5, 31.0, -12, -5, 66.2, CREAM)
    block(27.5, 32.6, -15.8, -12, 64.6)
    f = Lado(t, S.xz(7.5, -11.5), S.xz(7.5, -1.2))
    f.quad(NIGHT, 5.0, 5.9, 65.6, 66.3, .04, t.near)
    t.far.post(STEEL, S.xz(8.3, -8), S.xz(8.3, -8), t.floor+67.4, t.floor+73, .07, .04, 4, False)
    return t


def parkcity():
    t = Torre('w588504054', 'Park City')
    ys = [16+3.2*k for k in range(16)]              # the last slab only over the higher bays
    low, high = ys[14], ys[15]
    t.podio(WHITE, t.foot, 16, 5)
    blue = dict(sill=.25, head=.3, r=.18, glass=BLUE, cols=4, trans=1.0, bar=.1)
    opened = dict(depth=2.0, solid=False, back=SAND, door=(.15, .8), under=.35, h=1.0)
    pair = dict(cols=2, sill=1.15, head=.6, r=.15, glass=GLASS, bar=.1)
    white = dict(h=1.0, front=WHITE, back=PLASTER, glass=TEAL, door=(.1, .85), out=.5)
    def remate(a, b, n):                            # open bay closed with glass in its upper storeys
        return [('h', a, b, dict(opened, hasta=16-n)), ('v', a, b, dict(blue, desde=15-n, sill=.35))]
    flip = lambda w, rows: [(k, w-b, w-a, *o) for k, a, b, *o in rows]
    col3, col5, col7 = [('v', .25, 3.2, blue)], remate(.35, 3.85, 3), [*remate(.35, 4.3, 4), ('v', 4.65, 7.95, blue)]
    caras(t, t.ring, ys, low, WHITE, {
        0: (SLATE, low, [('h', .3, 4.2, white), ('v', 4.6, 5.6, pair), ('v', 7.3, 8.5, pair), ('v', 8.9, 10.1, pair),
                         ('v', 12.6, 14.6, dict(blue, wall=WHITE)), ('b', 18.3, 20.4, dict(out=.8, h=.9)),
                         ('q', 21.3, 22.9, dict(out=.3, top=low+.9)), ('q', 22.9, 24.5, dict(out=.06, top=low+.9, color=('Concrete', 'bfc1c2')))]),
        3: (WHITE, low, col3), 5: (WHITE, high, col5), 7: (WHITE, high, col7), 6: (WHITE, high, ()),
        13: (WHITE, low, flip(3.4, col3)), 11: (WHITE, high, flip(4.1, col5)), 9: (WHITE, high, flip(8.25, col7)), 10: (WHITE, high, ()),
        8: (WHITE, high, [('v', 2.0, 5.0, blue), ('h', 7.0, 10.4, white), ('v', 12.4, 14.0, pair), ('v', 16.0, 17.6, pair), ('v', 21.9, 23.5, pair),
                          ('v', 25.5, 27.1, pair), ('h', 29.1, 32.5, white), ('v', 34.5, 37.5, blue)])})
    R = t.ring
    t.plano(ROOF, R, low)
    t.plano(ROOF, R[5:13], high)
    t.muro(WHITE, R[12], R[5], low, high)
    S = t.lado(0)
    for k in range(1, 15):                          # dark joint per storey on the white pier
        S.quad(SHADOW, 21.3, 22.9, ys[k]-.3, ys[k]-.05, .36, t.mid)
    for i, y in ((0, low), (1, low), (2, low), (3, low), (13, low), (14, low), (5, high), (6, high), (10, high), (7, high), (8, high), (9, high), (11, high)):
        q = t.lado(i)
        q.box(WHITE, 0, q.width if i else 21.3, y, y+.9, -.2, 0, t.mid, True)
    dark = ('Concrete', '7c7f83')
    t.prisma(dark, [S.xz(9, -1.6), S.xz(20.5, -1.6), S.xz(20.5, -9), S.xz(9, -9)], low, 67.6, ROOF)
    t.prisma(SLATE, [S.xz(2.5, -.5), S.xz(9, -.5), S.xz(9, -7), S.xz(2.5, -7)], low, low+3.1, ROOF)
    Lado(t, S.xz(20.5, -1.6), S.xz(20.5, -9)).quad(BLUE, .6, 3.4, low+1, low+2.6, .05, t.mid)
    t.far.post(STEEL, S.xz(17, -4), S.xz(17, -4), t.floor+67.6, t.floor+72, .07, .04, 4, False)
    return t


luxor400()
luxor300()
luxor100()
kubic()
cangrejo507()
mandalay()
zaphiro()
parkcity()

scene.build('Eight residential towers of El Cangrejo with podium, shaft and crown', limit=150000, far_limit=8000)
