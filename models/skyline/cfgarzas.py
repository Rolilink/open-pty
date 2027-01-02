# SPDX-License-Identifier: GPL-3.0-or-later
"""Casco Antiguo · Palacio de las Garzas, the presidential palace between Calle 5a and Calle 6ta.

Mapped: outline, name, three levels and the terrain come from OpenStreetMap and the shared grade.
Observed in open Commons views of 2009 to 2015: the north front with its arcade, portico, five French doors,
long balustraded balcony, tiled lean-to and two corner towers; the first 10 m of both side streets; the west
wall with its oval windows up to 30 m; the eaves and the west roof.
Inferred: the south end of both side walls, the blind south wall, the court side of the roofs and the east
ridge. They repeat the rhythm of the observed bays.

The walls stand 1.35 m inside the mapped outline, which follows the edge of the wrap-around balcony. Heights
are solved from photos, not from the map's 3.2 m per level. Floors stay level while the mapped side streets
climb about 4.5 m, so the ground-floor openings get shorter towards the south and the side balconies end
where a walker would no longer pass under them. Beyond that point a string course and a shallow guard in
front of each French door stand in for the balcony, which in reality runs on to the south end.
The shield over the portico is an abstract colour relief. No lettering, flags, people or vehicles.
"""
from math import asin, cos, dist, hypot, pi, sin, tau
from pathlib import Path
import sys

from shapely import LineString, Point, Polygon, box, constrained_delaunay_triangles, get_parts, union_all
from shapely.affinity import scale
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from casco_kit import Building, Front, arc
from street_kit import Scene, axis, newell, polygons

scene = Scene(__file__, 1598)
rng = scene.rng

C = lambda code: ('Concrete', code)
SOFITO, CUENCO = C('cbc6ba'), C('efede7')
CAL, SOMBRA, JUNTA, JUNTA2 = C('f1efe9'), C('e2dfd7'), C('bdb9ae'), C('d6d3ca')
SURCO, SURCO2 = C('cbc8bf'), C('dcd9d1')
RELIEVE, MARMOL, VETA = C('f3f1eb'), C('c9c9c6'), C('a9abab')
BLANCO, CAOBA, CAOBA2, TECHO = C('eeede6'), C('9f5d2f'), C('5c3315'), C('2a211c')
NEGRO, GRIS, EQUIPO = ('Metal', '1f2122'), ('Metal', '8d9294'), ('Metal', 'd3d4cf')
PANO, OSCURO, AMBAR, GLOBO = ('Glass', '7f8a86'), ('Glass', '1b2123'), ('Glass', '6b4a22'), ('Glass', 'efece0')
FAROL, CABLE = ('Glass', 'cdbf94'), ('Metal', '565b5d')
TEJA, TEJA2, TEJA3, TEJAN = [('Ground', c, 'teja') for c in ('a14c34', '843c29', '5d372c', '96432f')]
MUSGO, CLARA = ('Ground', '43302a', 'teja'), ('Ground', 'b0603f', 'teja')
ACERA = C('a19e95')
HOJAS = [('Ground', c, 'plain') for c in ('4d7a33', '6b9440', '3c6230')]


# Small tools -----------------------------------------------------------------
def out(part, color, pts, n, uv=None):
    """Add a face that looks along n = (x, z, h)."""
    m = newell(list(pts))
    if sum(a*b for a, b in zip(m, n)) < 0:
        pts, uv = pts[::-1], uv and uv[::-1]
    part.face(color, *pts, uv=uv)


def sub(f, u0, d0, u1, d1, part=None):
    """Front of its own between two plan points of f, left to right as seen from outside."""
    g = Front(part or f.part, f.near, f.at(u1, 0, d1)[:2], f.at(u0, 0, d0)[:2], f.floor)
    return g


def tris(shape):
    for g in polygons(shape):
        for t in get_parts(constrained_delaunay_triangles(g)):
            p, q, r = t.exterior.coords[:3]
            k = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(k) > 2e-5:
                yield (p, r, q) if k > 0 else (p, q, r)


def plate(f, color, shape, d0, d1, part=None, back=False, side=True, edge=None):
    """Flat piece of any outline between depths d0 and d1."""
    part = part or f.near
    for t in tris(shape):
        part.face(color, *[f.at(*p, d1) for p in t])
        if back:
            part.face(color, *[f.at(*p, d0) for p in t[::-1]])
    if side:
        for g in polygons(shape):
            g = orient(g, 1)
            for ring in (g.exterior, *g.interiors):
                for p, q in zip(ring.coords, ring.coords[1:]):
                    if dist(p, q) > .004:
                        part.face(edge or color, f.at(*p, d1), f.at(*q, d1), f.at(*q, d0), f.at(*p, d0))


def muro(f, color, shape, holes=(), d=0, reveal=.22, part=None, jamb=None):
    """Wall with openings of any outline and their reveals. holes are polygons or (polygon, reveal)."""
    part = part or f.part
    pairs = [h if isinstance(h, tuple) else (h, reveal) for h in holes]
    plate(f, color, shape.difference(union_all([h for h, _ in pairs])) if pairs else shape, d, d, part, side=False)
    for h, r in pairs:
        ring = orient(h, 1).exterior.coords
        for p, q in zip(ring, ring[1:]):
            part.face(jamb or color, f.at(*q, d), f.at(*p, d), f.at(*p, d-r), f.at(*q, d-r))


def vano(u0, u1, y0, y1, rise=0, n=16):
    """Square or arched opening. y1 is the spring of an arch."""
    return Polygon([(u0, y0), (u1, y0)]+arc(u0, u1, y1, rise, n)[::-1]) if rise else box(u0, y0, u1, y1)


def ovalo(u, y, a, b, n=28):
    return Polygon([(u+a*cos(tau*i/n), y+b*sin(tau*i/n)) for i in range(n)])


def cinta(f, color, pts, w, d, part=None):
    """Flat ribbon along a line in the plane of the wall."""
    for p, q in zip(pts, pts[1:]):
        L = dist(p, q)
        if L < .01:
            continue
        m = (-(q[1]-p[1])/L*w/2, (q[0]-p[0])/L*w/2)
        (part or f.near).face(color, *[f.at(*s, d) for s in ((p[0]+m[0], p[1]+m[1]), (q[0]+m[0], q[1]+m[1]),
                                                           (q[0]-m[0], q[1]-m[1]), (p[0]-m[0], p[1]-m[1]))])


def cordon(f, color, pts, w, d, h, part=None):
    """Raised moulding along a line: two sloping faces that meet in a ridge h above the wall."""
    off = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
        L = dist(a, b) or 1
        off.append((-(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2))
    for (p, m), (q, n) in zip(zip(pts, off), zip(pts[1:], off[1:])):
        if dist(p, q) > .004:
            for k in (1, -1):
                out(part or f.near, color, [f.at(*p, d+h), f.at(*q, d+h), f.at(q[0]+k*n[0], q[1]+k*n[1], d), f.at(p[0]+k*m[0], p[1]+k*m[1], d)], (*f.n, 0))


def bulto(f, color, pts, d, h, k=.62, part=None):
    """Low relief with sloping sides, so plaster ornament reads by its shading and not by its colour."""
    c = [sum(p[i] for p in pts)/len(pts) for i in (0, 1)]
    top = [(c[0]+(p[0]-c[0])*k, c[1]+(p[1]-c[1])*k) for p in pts]
    for t in tris(Polygon(top)):
        out(part or f.near, color, [f.at(*q, d+h) for q in t], (*f.n, 0))
    for i in range(len(pts)):
        out(part or f.near, color, [f.at(*pts[i-1], d), f.at(*pts[i], d), f.at(*top[i], d+h), f.at(*top[i-1], d+h)], (*f.n, 0))


def chorreras(f, u0, u1, y, n, drop, avoid=(), d=0):
    """A few faint rain marks with round ends. They keep clear of every opening in avoid, given as bounds."""
    for _ in range(n):
        for _ in range(12):
            u, w, h = rng.uniform(u0, u1), rng.uniform(.03, .075), drop*rng.uniform(.4, 1)
            if not any(a-w-.05 < u < b+w+.05 and lo < y and hi > y-h-.05 for a, lo, b, hi in avoid):
                break
        else:
            continue
        for k, tone, e in ((1, 'eae8e1', .006), (.55, 'e4e1d9', .009)):
            r, low = w*k, y-h*(.55+.45*k)
            f.shape(C(tone), [(u+r*cos(t), low+r-r*sin(t)) for t in [pi*i/6 for i in range(7)]]+[(u-r, y), (u+r, y)], d+e, f.near)


def humedad(f, u0, u1, foot, door=None):
    """Very faint low damp band along the sidewalk, in two runs where a door stands between them."""
    for a, b in ((u0, door[0]-.16), (door[1]+.16, u1)) if door else ((u0, u1),):
        f.damp(CAL, a, b, rng, .2, foot=foot, tint=.972)


def espiral(u, y, r, turns=1.25, start=0., n=10, hand=1):
    return [(u+hand*r*(1-.72*i/n)*cos(start+tau*turns*i/n), y+r*(1-.72*i/n)*sin(start+tau*turns*i/n)) for i in range(n+1)]


def mensula(f, color, u, w, pts, part=None):
    """Bracket: a side profile in (d, y) carried across a width w."""
    part, poly = part or f.near, Polygon(pts)
    a = (*f.a, 0)
    for t in tris(poly):
        out(part, color, [f.at(u-w/2, y, d) for d, y in t], [-v for v in a])
        out(part, color, [f.at(u+w/2, y, d) for d, y in t], a)
    ring = orient(poly, 1).exterior.coords
    for (d, y), (e, z) in zip(ring, ring[1:]):
        if min(d, e) > .01:
            n = (z-y), (d-e)
            out(part, color, [f.at(u-w/2, y, d), f.at(u+w/2, y, d), f.at(u+w/2, z, e), f.at(u-w/2, z, e)],
                (f.n[0]*n[0], f.n[1]*n[0], n[1]))


def voluta(f, u, w, y, o, h, part=None, carved=True):
    """Carved scroll bracket with a rolled foot and a leaf on its face."""
    mensula(f, CAL, u, w, [(0, y), (o, y), (o, y-h*.24), (o*.93, y-h*.42), (o*.70, y-h*.50), (o*.52, y-h*.62),
                           (o*.42, y-h*.86), (o*.28, y-h), (0, y-h)], part)
    if carved:
        f.box(SOMBRA, u-w*.3, u+w*.3, y-h*.33, y-h*.1, o-.01, o+.025, f.near)
        f.box(CAL, u-w/2-.03, u+w/2+.03, y-h*.1, y, 0, o+.03, f.near)


def torno(part, color, c, profile, sides=8):
    """Turned piece at c = (x, z, h). profile is (radius, height) from the bottom."""
    x, z, h = c
    ring = lambda r, y: [(x+r*cos(tau*i/sides), z+r*sin(tau*i/sides), h+y) for i in range(sides)]
    for (r, y), (s, w) in zip(profile, profile[1:]):
        a, b = ring(r, y), ring(s, w)
        for i in range(sides):
            if r < 1e-3:
                part.face(color, (x, z, h+y), b[i], b[i-1])
            elif s < 1e-3:
                part.face(color, a[i-1], a[i], (x, z, h+w))
            else:
                part.face(color, a[i-1], a[i], b[i], b[i-1])


def salomonica(part, near, c, y0, y1, r=.088, turns=1.5, steps=18):
    """Barley-sugar column: a lobed section that turns as it rises. A plain shaft stands for it far away."""
    x, z, h = c
    rings = []
    for k in range(steps+1):
        t, y = tau*turns*k/steps, y0+(y1-y0)*k/steps
        rings.append([(x+(r if i % 2 else r*.7)*cos(t+tau*i/8), z+(r if i % 2 else r*.7)*sin(t+tau*i/8), h+y) for i in range(8)])
    for a, b in zip(rings, rings[1:]):
        for i in range(8):
            near.face(C('f8f7f2') if i % 2 else CAL, a[i-1], a[i], b[i], b[i-1])
    part.post(CAL, (x, z), (x, z), h+y0, h+y1, r*.66, r*.66, 4, False)


def sillares(f, u0, u1, y0, y1, course, block, holes=(), d=0, color=SURCO, w=.022, soil=None):
    """Sunk joint lines of scored stucco, cut round openings. block 0 draws level grooves only."""
    hs = [h.bounds for h in holes]
    n = max(1, round((y1-y0)/course))
    for i in range(n+1):
        y = y0+(y1-y0)*i/n
        u = u0
        for a, _, b, _ in sorted(h for h in hs if h[1]-.02 < y < h[3]+.02)+[(u1, 0, u1, 0)]:
            if a-u > .05:
                v = u
                if soil and y < max(soil(u), soil(a)):
                    span = [u+(a-u)*k/30 for k in range(31)]
                    dry = [s for s in span if soil(s) < y]
                    a_, v = (max(dry), min(dry)) if dry else (v, v)
                else:
                    a_ = a
                if a_-v > .05:
                    f.quad(color, v, a_, y-w/2, y+w/2, d+.012, f.near)
            u = max(u, b)
        if block and i < n:
            top, k = y0+(y1-y0)*(i+1)/n, 0
            while (s := u0+(k+.5+(i % 2)/2)*block) < u1-.12:
                k += 1
                if (soil and soil(s) > top) or any(a-.03 < s < b+.03 and lo < top-.01 and hi > y+.01 for a, lo, b, hi in hs):
                    continue
                f.quad(color, s-w/2, s+w/2, y, top, d+.012, f.near)


def barra(f, color, u, y0, y1, d, r=.011):
    """Thin upright square bar with four faces."""
    c = [(u-r, d-r), (u+r, d-r), (u+r, d+r), (u-r, d+r)]
    for (a, e), (b, g) in zip(c, c[1:]+c[:1]):
        f.near.face(color, f.at(a, y0, e), f.at(b, y0, g), f.at(b, y1, g), f.at(a, y1, e))


def dentado(f, u0, u1, y, h, d, step=.17):
    """Dentil course as a light band with dark gaps."""
    f.box(CAL, u0, u1, y, y+h, d-.02, d+.05, f.near)
    n = max(2, round((u1-u0)/step))
    for i in range(n):
        u = u0+(u1-u0)*(i+.3)/n
        f.quad(JUNTA, u, u+(u1-u0)/n*.4, y+.01, y+h-.01, d+.062, f.near)


def guirnalda(f, u0, u1, y, h, d, color=RELIEVE):
    """Low plaster garland on a frieze: rosettes joined by drooping leaves."""
    n = max(2, round((u1-u0)/(h*1.7)))
    k = (u1-u0)/n
    for i in range(n):
        c = u0+k*(i+.5)
        bulto(f, color, list(ovalo(c, y+h*.5, h*.38, h*.38, 8).exterior.coords)[:-1], d, .032, .55)
        if i < n-1:
            cordon(f, color, [(c+k*.27, y+h*.6), (c+k*.38, y+h*.26), (c+k*.5, y+h*.14), (c+k*.62, y+h*.26), (c+k*.73, y+h*.6)], h*.26, d, .028)


def palma(part, x, z, h, r=.9, n=17):
    """Small palm: arched fronds with leaflets."""
    for i in range(n):
        t, s = tau*i/n+rng.uniform(-.2, .2), r*rng.uniform(.75, 1.1)
        up = rng.uniform(.5, 1.0)
        pts = [(x+cos(t)*s*k, z+sin(t)*s*k, h+up*s*(2.3*k-1.55*k*k)*1.25) for k in (0, .35, .7, 1)]
        side, leaf = (-sin(t), cos(t)), HOJAS[i % 3]
        for (a, b), w in zip(zip(pts, pts[1:]), (.05, .09, .05)):
            part.face(leaf, a, b, (b[0]+side[0]*w, b[1]+side[1]*w, b[2]-.02), (a[0]+side[0]*w, a[1]+side[1]*w, a[2]-.02))
        for k in range(1, 11):
            q = k/11*2.999
            j = int(q)
            m = [pts[j][e]+(pts[j+1][e]-pts[j][e])*(q-j) for e in range(3)]
            L = .34*r*(1-.5*abs(k-5)/6)
            for g in (1, -1):
                tip = (m[0]+side[0]*L*g+cos(t)*L*.6, m[1]+side[1]*L*g+sin(t)*L*.6, m[2]-L*.35)
                part.face(leaf, tuple(m), (m[0]+cos(t)*.06, m[1]+sin(t)*.06, m[2]), tip)


# Joinery and trim --------------------------------------------------------------
def puerta(f, u0, u1, y0, y1, d=0, reveal=.24, leaves=4, rows=8, transom=.6, blank=False, glass=PANO):
    """White French door: narrow leaves one pane wide, solid foot, transom of two lights."""
    e, top = d-reveal, y1-transom
    f.quad(glass, u0, u1, y0, top, e)
    f.quad(BLANCO if blank else glass, u0, u1, top, y1, e)
    f.quad(BLANCO, u0, u1, y0, y0+.42, e+.03)
    f.quad(BLANCO, u0, u1, top-.05, top+.09, e+.03)
    f.box(BLANCO, u0, u1, top-.04, top+.1, e, e+.09, f.near)
    w = (u1-u0)/leaves
    for i in range(leaves+1):
        u = min(u1-.07, max(u0, u0+i*w-.06))
        k = .12 if 0 < i < leaves else .07
        f.box(BLANCO, u, u+k, y0, top, e, e+.06, f.near)
        if 0 < i < leaves:
            f.quad(JUNTA, u+k/2-.006, u+k/2+.006, y0, top, e+.072, f.near)
    for a, b, lo, hi in ((u0, u0+.07, top, y1), (u1-.07, u1, top, y1), ((u0+u1)/2-.03, (u0+u1)/2+.03, top, y1), (u0, u1, y1-.07, y1)):
        f.quad(BLANCO, a, b, lo, hi, e+.05, f.near)
    for j in range(1, rows):
        y = y0+.42+(top-y0-.5)*j/rows
        f.box(BLANCO, u0, u1, y-.017, y+.017, e, e+.045, f.near)


def puerta_arco(f, u0, u1, y0, spring, rise, d=0, reveal=.28, leaves=2, rows=5, foot=.5):
    """Arched white door or window with a fanlight of radiating bars."""
    e = d-reveal
    f.fill(PANO, u0, u1, y0, spring, rise, e, n=16)
    f.quad(BLANCO, u0, u1, spring-.06, spring+.06, e+.03)
    if foot:
        f.quad(BLANCO, u0, u1, y0, y0+foot, e+.03)
    c, r, w = (u0+u1)/2, (u1-u0)/2, (u1-u0)/leaves
    for i in range(leaves+1):
        k = .11 if 0 < i < leaves else .07
        u = min(u1-.07, max(u0, u0+i*w-k/2))
        f.box(BLANCO, u, u+k, y0, spring, e, e+.06, f.near)
        if i < leaves:
            m = u0+(i+.5)*w
            f.quad(BLANCO, m-.014, m+.014, y0+foot, spring, e+.045, f.near)
    for j in range(1, rows):
        y = y0+foot+(spring-y0-foot)*j/rows
        f.box(BLANCO, u0, u1, y-.015, y+.015, e, e+.042, f.near)
    cinta(f, BLANCO, arc(u0+.03, u1-.03, spring, rise-.03, 16), .07, e+.05)
    cinta(f, BLANCO, arc(c-r*.38, c+r*.38, spring, rise*.38, 6), .035, e+.05)
    for i in range(1, 6):
        t = pi*i/6
        cinta(f, BLANCO, [(c-r*.38*cos(t), spring+rise*.38*sin(t)), (c-r*.97*cos(t), spring+rise*.97*sin(t))], .032, e+.048)


def puerta_madera(f, u0, u1, y0, spring, rise, d=0, reveal=.28):
    """Varnished double door with a star lattice over amber glass."""
    e, c, r = d-reveal, (u0+u1)/2, (u1-u0)/2
    f.fill(CAOBA, u0, u1, y0, spring, rise, e, n=16)
    for a, b, g in ((u0+.1, c-.06, 1), (c+.06, u1-.1, -1)):
        pane = vano(u0+.1, u1-.1, y0+.5, spring, rise-.1, 12).intersection(box(a, 0, b, 99))
        plate(f, AMBAR, pane, e, e+.02, side=False)
        m, k = (a+b)/2, (b-a)/2
        for j in range(4):
            y = y0+.78+j*.56
            for s in (0, 1):
                p = [(m+k*.92*cos(tau*i/6+s*pi/6), y+.27*sin(tau*i/6+s*pi/6)) for i in range(7)]
                p = [(min(b, max(a, u)), v) for u, v in p]
                if y < spring+.1:
                    cinta(f, CAOBA if s else CAOBA2, p, .035, e+.035+s*.006)
        f.quad(CAOBA2, a, b, y0+.08, y0+.4, e+.02, f.near)
        f.box(CAOBA, a+.06, b-.06, y0+.14, y0+.34, e+.02, e+.045, f.near)
    f.box(CAOBA2, c-.05, c+.05, y0, spring+rise-.06, e, e+.07, f.near)
    cinta(f, CAOBA2, [(u0+.04, y0)]+arc(u0+.04, u1-.04, spring, rise-.04, 10)+[(u1-.04, y0)], .09, e+.06)


def portada(f, u0, u1, y0, y1, d=0, fronton=False, top=None):
    """Surround of a first-floor door: pilasters on tall bases, garland frieze, dentils and cornice."""
    a, b, mid = u0-.14, u1+.14, f.mid
    for p, q in ((a-.36, a), (b, b+.36)):
        f.box(CAL, p, q, y0, y1+.02, d-.01, d+.1, mid)
        f.box(CAL, p-.04, q+.04, y0, y0+.95, d-.01, d+.15, f.near)
        f.box(CAL, p-.06, q+.06, y0+.95, y0+1.03, d-.01, d+.18, f.near)
        field = box(p+.06, y0+1.18, q-.06, y1-.36)
        plate(f, CAL, field.difference(field.buffer(-.028, join_style='mitre')), d+.1, d+.122)
        f.box(CAL, p-.05, q+.05, y1+.02, y1+.1, d-.01, d+.16, f.near)
        bulto(f, RELIEVE, [(p+.1, y1-.3), (q-.1, y1-.3), (q-.03, y1-.04), (p+.03, y1-.04)], d+.1, .035, .7)
        for k in (p+.07, q-.07):
            bulto(f, CAL, list(ovalo(k, y1-.06, .07, .07, 8).exterior.coords)[:-1], d+.12, .045, .6)
    f.box(CAL, a, u0, y0, y1+.1, d-.01, d+.035, f.near)
    f.box(CAL, u1, b, y0, y1+.1, d-.01, d+.035, f.near)
    f.box(CAL, a-.36, b+.36, y1+.1, y1+.44, d-.01, d+.1, mid)
    guirnalda(f, a+.05, b-.05, y1+.15, .24, d+.112)
    dentado(f, a-.36, b+.36, y1+.44, .1, d+.1)
    f.box(CAL, a-.46, b+.46, y1+.54, y1+.66, d-.01, d+.26, mid)
    if fronton:
        # Swept pediment: a bold moulding climbs in an S from each end and rolls into a pair of thick volutes.
        c, w, y = (u0+u1)/2, (b-a)/2+.4, y1+.66
        # The foot flares for a hand's width, then a full round arch climbs to the volutes.
        def half(i):
            if i < 4:
                t = i/4
                return w*(.84-.12*t), y+.05+.05*t*t
            t = (i-4)/14
            return .16+(w*.72-.16)*cos(pi/2*t), y+.10+.41*sin(pi/2*t)
        for g in (1, -1):
            sweep = [(c+g*u, v) for u, v in map(half, range(19))]
            plate(f, CAL, Polygon([(c, y-.01), (c+g*w*.84, y-.01)]+sweep+[(c, sweep[-1][1])]).buffer(0), d-.01, d+.05, mid)
            rail = lambda r, e: LineString([(u, v-e) for u, v in sweep]).buffer(r, cap_style='flat', join_style='mitre')
            plate(f, CAL, rail(.072, 0), d+.04, d+.2, mid, edge=SOMBRA)
            plate(f, CAL, rail(.026, -.035), d+.19, d+.24, edge=SOMBRA)
            plate(f, CAL, rail(.02, .085), d+.04, d+.1, edge=SOMBRA)
            m = c+g*.185, y+.36
            plate(f, CAL, ovalo(*m, .18, .18, 18), d+.04, d+.25, edge=SOMBRA)
            cordon(f, CAL, espiral(*m, .15, 1.4, pi/2, 20, -g), .05, d+.25, .035)
            bulto(f, CAL, list(ovalo(*m, .05, .05, 8).exterior.coords)[:-1], d+.25, .05, .5)


def reja(f, u0, u1, y0, y1, d=0, o=.06, step=.155, color=NEGRO, rosette=True):
    """Straight iron guard: nine or so bars, three rails and small scrolls in the middle."""
    n = max(3, round((u1-u0)/step))
    for y in (y0+.03, (y0+y1)/2-.12, (y0+y1)/2+.12, y1-.06):
        f.box(color, u0, u1, y-.015, y+.015, d+o-.02, d+o+.012, f.near, True)
    for i in range(n+1):
        u = u0+.01+(u1-u0-.02)*i/n
        barra(f, color, u, y0, y1, d+o, .014)
    if rosette:
        c, y = (u0+u1)/2, (y0+y1)/2
        for g in (1, -1):
            cinta(f, color, espiral(c+g*.12, y, .09, 1.1, 0, 7, g), .02, d+o+.016)


def reja_arco(f, u0, u1, y0, spring, rise, d=0, o=.15, color=NEGRO, spears=True):
    """Arched guard that bulges from the wall, with spear tips round its head."""
    c, r, n = (u0+u1)/2, (u1-u0)/2, max(5, round((u1-u0)/.14))
    top = lambda u: spring+rise*(max(0, 1-((u-c)/r)**2))**.5
    for i in range(n+1):
        u = u0+.02+(u1-u0-.04)*i/n
        h = top(u)
        barra(f, color, u, y0, h, d+o, .014)
        if spears:
            f.near.face(color, *[f.at(*p, d+o) for p in ((u+.035, h), (u-.035, h), (u, h+.15))])
    for y in (y0+.05, y0+(spring-y0)*.5, spring):
        f.box(color, u0, u1, y-.016, y+.016, d+o-.02, d+o+.012, f.near, True)
        for u in (u0, u1-.02):
            f.box(color, u, u+.02, y-.012, y+.012, d-.02, d+o, f.near)
    cinta(f, color, arc(u0, u1, spring, rise, 12), .035, d+o+.014)


def repisa(f, u0, u1, y, d=0, h=.45):
    """Bowl-shaped corbel under a sill: a moulded shelf, a wide round bowl and a small drop ball."""
    c, w, n = (u0+u1)/2, (u1-u0)/2, 16
    f.box(CAL, c-w, c+w, y-.05, y, d, d+.27, f.mid)
    f.box(CAL, c-w+.025, c+w-.025, y-.09, y-.05, d, d+.25, f.near)
    rows = []
    for a, t in ((1, 0), (.985, .1), (.95, .2), (.88, .31), (.77, .42), (.62, .52), (.45, .61), (.3, .7), (.18, .8), (.1, .9), (.05, 1)):
        rows.append([f.at(c-(w-.05)*a*cos(pi*i/n), y-.09-h*t, d+.24*a**.8*sin(pi*i/n)) for i in range(n+1)])
    for p, q in zip(rows, rows[1:]):
        for i in range(n):
            out(f.near, CUENCO, [p[i], p[i+1], q[i+1], q[i]], (*f.n, -.2))
    torno(f.near, CUENCO, f.at(c, y-.09-h, d+.05), [(0, -.11), (.035, -.095), (.05, -.06), (.035, -.02), (.02, .02)], 8)


def guardapolvo(f, u0, u1, y, d=0):
    """Flat hood with an ogee crest: one closed raised piece with a moulded upper edge."""
    f.box(CAL, u0-.15, u1+.15, y, y+.06, d-.01, d+.08, f.near)
    f.box(CAL, u0-.2, u1+.2, y+.06, y+.16, d-.01, d+.15, f.mid)
    c, w = (u0+u1)/2, (u1-u0)/2
    side = [(w*.95, .0), (w*.8, .02), (w*.64, .06), (w*.5, .13), (w*.4, .22), (w*.35, .3), (w*.24, .31), (w*.12, .345), (.0, .42)]
    line = [(c-u, y+.16+v) for u, v in side]+[(c+u, y+.16+v) for u, v in side[-2::-1]]
    plate(f, CAL, Polygon(line), d, d+.04)
    cordon(f, CAL, line, .06, d+.035, .035)


def farol_globo(f, u, y, d=0):
    """Large globe lantern on a scrolled iron wall bracket."""
    side = sub(f, u, d, u, d+1)
    cinta(side, NEGRO, [(0, y-.25), (.1, y-.12), (.3, y-.1), (.5, y-.16), (.62, y-.05)], .05, 0)
    cinta(side, NEGRO, espiral(.2, y-.24, .11, 1.2, 1.2, 8), .03, 0)
    cinta(side, NEGRO, espiral(.43, y-.27, .08, 1.2, 1.2, 7), .025, 0)
    f.box(NEGRO, u-.05, u+.05, y-.45, y+.05, d, d+.03, f.near)
    f.box(NEGRO, u-.02, u+.02, y-.12, y-.08, d, d+.62, f.near, True)
    globo(f.near, f.at(u, y-.05, d+.62), .2)


def globo(part, c, r=.2):
    ball = [(r*sin(t), .1+r-r*cos(t)) for t in [pi*(.2+.62*i/8) for i in range(9)]]
    torno(part, NEGRO, c, [(.03, 0), (.1, .06), (r*.72, .12)], 14)
    torno(part, GLOBO, c, ball, 16)
    torno(part, NEGRO, c, [(r*.62, .08+r*1.9), (r*.42, .13+r*1.9), (r*.58, .22+r*1.9), (0, .3+r*1.9)], 12)


def farolito(f, u, y, d, h=.34, chain=0):
    """Small black lantern, on the wall or hanging from a chain."""
    c = f.at(u, y, d)
    torno(f.near, NEGRO, c, [(0, -.06), (.06, 0)], 6)
    torno(f.near, FAROL, c, [(.06, 0), (.11, h*.75)], 6)
    torno(f.near, NEGRO, c, [(.15, h*.75), (.05, h), (0, h+.08)], 6)
    if chain:
        f.near.post(NEGRO, c[:2], c[:2], c[2]+h, c[2]+h+chain, .012, .012, 3)


def aire(f, u, y, d=0, w=.85, h=.62):
    f.box(EQUIPO, u, u+w, y, y+h, d+.05, d+.4, f.near, True)
    plate(f, ('Metal', '4d5355'), ovalo(u+w*.36, y+h/2, h*.4, h*.4, 10), d+.4, d+.412, side=False)
    f.quad(GRIS, u+w*.74, u+w*.95, y+h*.15, y+h*.85, d+.412, f.near)
    for k in (.1, w-.14):
        f.box(NEGRO, u+k, u+k+.04, y-.05, y, d, d+.42, f.near)


def baranda(f, y, h=.95, u0=0, u1=None, scroll=True, step=.14):
    """Wrought-iron railing: slim bars, twisted posts and square scroll panels."""
    u1 = f.width if u1 is None else u1
    L = u1-u0
    f.box(NEGRO, u0, u1, y+h-.035, y+h, -.02, .02, f.near, True)
    for v in (y+.08, y+h-.15):
        f.box(NEGRO, u0, u1, v, v+.014, -.007, .007, f.near, True)
    cells = [u0+L*(i+.5)/k for k in [max(1, round(L/1.75))] for i in range(k)] if scroll and L > 1.2 else []
    n = max(1, round(L/step))
    for i in range(n+1):
        u = u0+L*i/n
        if not any(abs(u-c) < .26 for c in cells):
            barra(f, NEGRO, u, y+.02, y+h-.14, 0, .0085)
    for c in cells:
        for m in (c-.25, c, c+.25):
            barra(f, NEGRO, m, y, y+h-.02, 0, .0085)
        # Four rows of paired curls on a stem fill each half of the panel.
        for m in (c-.125, c+.125):
            f.quad(NEGRO, m-.006, m+.006, y+.09, y+h-.15, 0, f.near)
            for j in range(4):
                v = y+.18+(h-.33)*(j+.3)/4
                for q in (1, -1):
                    curl = [(m+q*(.055-.055*(1-.62*k/9)*cos(.9*k)), v+.072*(1-.62*k/9)*sin(.9*k)) for k in range(10)]
                    cinta(f, NEGRO, curl, .013, .003*q)
    for k in [max(1, round(L/1.75))] if L > 1.2 else []:
        for i in range(k+1):
            u = u0+L*i/k
            barra(f, NEGRO, u, y, y+h+.01, 0, .0135)
            for j in range(1, 6):
                f.box(NEGRO, u-.018, u+.018, y+h*j/7-.01, y+h*j/7+.01, -.018, .018, f.near, True)


def antepecho(f, u0, u1, y, h=.95):
    """Shallow guard in front of a French door, 13 cm from the wall, held by its two returns."""
    f.box(CAL, u0-.05, u1+.05, y-.07, y+.01, -.01, .17, f.near)
    for g in (sub(f, u0, .13, u1, .13), sub(f, u0, 0, u0, .13), sub(f, u1, .13, u1, 0)):
        baranda(g, y, h, scroll=g.width > 1)


def panel_ciego(f, u0, u1, y0, y1):
    """Blind panel where the climbing street leaves no room for a grille."""
    shape = box(u0, y0, u1, y1)
    plate(f, CAL, shape.difference(shape.buffer(-.09, join_style='mitre')), 0, .045, edge=SOMBRA)
    inner = shape.buffer(-.16, join_style='mitre')
    plate(f, CAL, inner, 0, .025, edge=SOMBRA)


def remate(f, a, b, end, service):
    """String course that carries the line of the balcony on to the south end, cut at the service door."""
    lo, hi = min(service[0], service[1])-.16, max(service[0], service[1])+.16
    for p, q in ((a, lo), (hi, b)):
        if q-p > .1:
            f.box(CAL, p, q, 5.3, 5.5, -.01, .07)
            f.box(CAL, p, q, 5.24, 5.3, -.01, .04, f.near)


def biombo(f, u, d=0):
    """Swan-neck iron screen across the balcony, falling from the wall to the railing."""
    s = sub(f, u, d, u, d+1.28)
    crest = [(.02, 8.1), (.1, 8.16), (.2, 8.02), (.32, 7.72), (.52, 7.45), (.78, 7.3), (1.02, 7.1), (1.16, 6.8), (1.25, 6.5)]
    cinta(s, NEGRO, crest, .05, 0)
    cinta(s, NEGRO, espiral(.16, 8.14, .12, 1.2, .5, 8), .035, .004)
    cinta(s, NEGRO, espiral(1.05, 7.2, .1, 1.2, 2, 8), .03, .004)
    cinta(s, NEGRO, [(.02, 5.55), (.02, 8.1)], .05, 0)
    for a, b in zip(crest, crest[1:]):
        m = (a[0]+b[0])/2, (a[1]+b[1])/2
        cinta(s, NEGRO, [(m[0], 5.6), m], .022, 0)
    for a, y, r in ((.28, 7.2, .16), (.62, 6.95, .17), (.3, 6.7, .16), (.9, 6.6, .15), (.6, 6.3, .15)):
        cinta(s, NEGRO, espiral(a, y, r, 1.3, a*5, 9), .028, .006)
    for y in (5.65, 6.45):
        cinta(s, NEGRO, [(0, y), (1.25, y)], .03, .002)


# Large pieces ------------------------------------------------------------------
def arcos(f, part, width, piers, y0, spring, top, rise, thick):
    """Arched screen carried by columns. piers are pairs of opening edges."""
    body = box(0, spring, width, top)
    holes = union_all([vano(a, b, spring-.2, spring, rise, 14) for a, b in piers])
    plate(f, CAL, body.difference(holes), -thick, 0, part, back=True)
    for a, b in piers:
        cinta(f, SOMBRA, arc(a-.05, b+.05, spring, rise+.05, 14), .03, .012)


def loggia(f, c, name, madera=False):
    """Projecting loggia: carved brackets, key-pattern parapet, twisted columns, two arches and a broken cornice."""
    part = scene.part('Loggias', f'Mid Loggia {name}')
    w, o = 1.8, 1.2
    f.box(CAL, c-w+.12, c+w-.12, 10.16, 10.26, 0, o-.12, part)
    f.box(CAL, c-w+.05, c+w-.05, 10.26, 10.38, 0, o-.05, part)
    f.box(CAL, c-w, c+w, 10.38, 10.5, 0, o, part)
    for u in (-1.55, -.78, 0, .78, 1.55):
        voluta(f, c+u, .28, 10.17, o-.14, .74, part)
    k, e = 1.7, 1.12
    F = sub(f, c-k, e, c+k, e, part)
    sides = [sub(f, c-k, 0, c-k, e, part), sub(f, c+k, e, c+k, 0, part)]
    for g, panels in ((F, ((.14, 1.58), (1.82, 3.26))), (sides[0], ((.1, 1.0),)), (sides[1], ((.12, 1.02),))):
        g.box(CAL, 0, g.width, 10.5, 11.3, -.1, 0, part, True)
        g.box(CAL, -.03 if g is F else 0, g.width+(.03 if g is F else 0), 11.3, 11.4, -.14, .05, part, True)
        for a, b in panels:
            m, h, q = (a+b)/2, (b-a)/2, (b-a)*.5
            lines = [(m-.03, m+.03, 10.62, 11.2), (m-h*.5, m+h*.5, 10.88, 10.94), (a+.02, m-h*.28, 11.1, 11.15), (m+h*.28, b-.02, 11.1, 11.15),
                     (a+.02, m-h*.28, 10.67, 10.72), (m+h*.28, b-.02, 10.67, 10.72), (a+.02, a+.07, 10.8, 11.02), (b-.07, b-.02, 10.8, 11.02)]
            for u0, u1, y0, y1 in lines:
                g.box(CAL, u0, u1, y0, y1, 0, .028, g.near)
                g.quad(JUNTA2, u0, u1, y0-.028, y0, .01, g.near)
    for u in (.0, k, 2*k):
        F.box(CAL, max(-.03, u-.12), min(2*k+.03, u+.12), 10.5, 11.46, -.16, .07, part)
    posts = [(F, u, -.07) for u in (.07, k, 2*k-.07)]+[(sides[0], .1, -.07), (sides[1], sides[1].width-.1, -.07)]
    for i, (g, u, d) in enumerate(posts):
        x, z, h = g.at(u, 0, d)
        salomonica(part, f.near, (x, z, h), 11.46, 12.92)
        torno(f.near, CAL, (x, z, h), [(.13, 11.46), (.13, 11.52), (.1, 11.56)], 6)
        g.box(CAL, u-.1, u+.1, 12.92, 12.98, d-.1, d+.1, g.near, True)
        g.box(CAL, u-.14, u+.14, 12.98, 13.1, d-.12, d+.13, part, True)
        for s in (-.11, .11):
            plate(g, CAL, Point(u+s, 12.99).buffer(.055, quad_segs=2), d+.1, d+.16)
    arcos(F, part, 2*k, ((.17, k-.1), (k+.1, 2*k-.17)), 11.4, 13.1, 14.42, .62, .2)
    for g in sides:
        arcos(g, part, e, ((.17, e-.17),), 11.4, 13.1, 14.42, .46, .2)
    # Plaster leaves over the arches and the post lines up to the cornice.
    for m in (.17+.72, k+.1+.72):
        for s in (1, -1):
            cordon(F, RELIEVE, espiral(m+s*.5, 14.0, .15, 1.2, 4.2, 10, s), .055, .002, .03)
            bulto(F, RELIEVE, [(m+s*.3, 13.94), (m+s*.05, 14.02), (m+s*.05, 14.1), (m+s*.34, 14.1)], .002, .03)
    guirnalda(F, .2, 2*k-.2, 14.16, .2, .012)
    for u in (.07, k, 2*k-.07):
        F.box(CAL, u-.1, u+.1, 13.75, 14.42, -.02, .07, part)
        F.box(CAL, u-.13, u+.13, 13.66, 13.78, -.02, .11, F.near)
    f.quad(SOMBRA, c-k, c+k, 14.3, 14.3001+.1, .02, f.near)
    part.face(SOMBRA, *[f.at(u, 14.22, d) for u, d in ((c-k, 0), (c+k, 0), (c+k, e-.1), (c-k, e-.1))])
    for y0, y1, g in ((14.42, 14.54, .0), (14.54, 14.68, .07), (14.68, 14.82, .16)):
        f.box(CAL, c-k-.05-g, c+k+.05+g, y0, y1, 0, e+.04+g, part)
        for u in (-k+.07, 0, k-.07):
            f.box(CAL, c+u-.17-g*.6, c+u+.17+g*.6, y0+.004, y1+.012, e, e+.15+g*.9, part)
    for u, h in ((-k+.07, 1), (0, 1), (k-.07, 1), (-k/2, .62), (k/2, .62)):
        x, z, y = f.at(c+u, 14.83, e-.08)
        f.box(CAL, c+u-.13*h, c+u+.13*h, 14.82, 14.82+.14*h, e-.08-.13*h, e-.08+.13*h, f.near, True)
        torno(f.near, CAL, (x, z, y+.13*h), [(.07*h, 0), (.06*h, .08*h), (.15*h, .24*h), (.13*h, .34*h), (.05*h, .42*h), (.06*h, .52*h), (0, .78*h)], 9)
    f.box(CAL, c+k-.2, c+k+.2, 14.82, 14.84, 0, .1, f.near)
    farolito(f, c, 13.4, .62, chain=.5)
    a, b = c-.66, c+.66
    (puerta_madera if madera else puerta_arco)(f, a, b, 10.5, 12.55, .66)
    cinta(f, SOMBRA, [(a-.07, 10.5)]+arc(a-.07, b+.07, 12.55, .73, 10)+[(b+.07, 10.5)], .06, .014)
    return vano(a, b, 10.5, 12.55, .66)


def perfil(w, foot, top):
    """Half-curves of the baroque gable, as (u, y) from left to right."""
    half = [(0, 0), (.10, 0), (.14, .06), (.24, .12), (.33, .27), (.37, .36), (.45, .37), (.455, .47), (.54, .50), (.62, .60),
            (.69, .76), (.77, .91), (.88, .98), (1, 1)]
    left = [(w/2*t, foot+(top-foot)*h) for t, h in half]
    return left+[(w-u, y) for u, y in left[-2::-1]]


def cuatrifolio(u, y, r):
    return union_all([Point(u+a*r*.52, y+b*r*.52).buffer(r*.5, quad_segs=3) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]+[box(u-r*.45, y-r*.45, u+r*.45, y+r*.45)]).simplify(.01)


def hastial(f, part, u0, u1, hueco=False, thick=.3):
    """Curved tower gable between two capped corner piers, with volutes and a quatrefoil."""
    w = u1-u0-1.2
    line = [(u+u0+.6, y) for u, y in perfil(w, 15.55, 17.0)]
    c = (u0+u1)/2
    hole = cuatrifolio(c, 15.95, .4)
    body = Polygon([(u0+.6, 15.3)]+line+[(u1-.6, 15.3)])
    plate(f, CAL, body.difference(hole) if hueco else body, -thick, 0, part, back=True)
    plate(f, CAL, hole.buffer(.13, quad_segs=2).simplify(.012).difference(hole), 0, .07, f.near, edge=JUNTA)
    if not hueco:
        plate(f, SOMBRA, hole, 0, .012, f.near, side=False)
    for p, q in zip(line, line[1:]):
        L = hypot(q[0]-p[0], q[1]-p[1])
        steep = abs(q[1]-p[1]) > 4*abs(q[0]-p[0])
        h = .13
        pts = [(p[0], p[1]), (p[0], p[1]+h), (q[0], q[1]+h), (q[0], q[1])]
        if steep:
            s = h if (q[1] > p[1]) else -h
            pts = [(p[0], p[1]), (p[0]-s, p[1]), (p[0]-s, max(p[1], q[1])+h), (q[0], max(p[1], q[1])+h), (q[0], q[1])] if q[1] > p[1] else \
                  [(p[0], p[1]), (p[0], p[1]+h), (q[0]-s, p[1]+h), (q[0]-s, q[1]), (q[0], q[1])]
        shape = Polygon(pts).buffer(0)
        if shape.area > 1e-3:
            plate(f, CAL, shape, -thick-.07, .1, part, back=True)
    for g in (1, -1):
        m = Point(c+g*.2, 16.86)
        plate(f, CAL, m.buffer(.19, quad_segs=3), 0, .13, f.near, edge=SOMBRA)
        cinta(f, JUNTA2, espiral(c+g*.2, 16.86, .15, 1.1, 0, 10, g), .04, .142)


def torre(name, outer, side, su, back_u):
    """Corner tower: parapet piers, four gables or walls, an inner face, and a low pyramid roof.

    outer is the street front (north) with its u range, side the lateral front with its range su.
    """
    f, (u0, u1) = outer
    g, (v0, v1) = side
    part = scene.part('Torres', f'Mid Torre {name}')
    depth = v1-v0 if v1-v0 > 0 else v0-v1
    hastial(f, part, u0, u1)
    hastial(g, part, *su)
    # Inner gable towards the centre, open quatrefoil, and the plain south side.
    inner = sub(f, u1, 0, u1, -depth, part) if back_u else sub(f, u0, -depth, u0, 0, part)
    muro(inner, CAL, box(0, 12.3, depth, 15.35))
    hastial(inner, part, 0, depth, True)
    south = sub(f, u1, -depth, u0, -depth, part)
    muro(south, CAL, box(0, 12.6, south.width, 15.9))
    south.box(CAL, .5, south.width-.5, 15.9, 16.0, -.3, .06, part, True)
    south.quad(SOMBRA, .3, south.width-.3, 15.3, 15.9, -.25, part)
    for u, d in ((u0, 0), (u1-.6, 0), (u0, -depth+.6), (u1-.6, -depth+.6)):
        f.box(CAL, u, u+.6, 15.3, 15.88, d-.6, d, part, True)
        f.box(CAL, u-.1, u+.7, 15.88, 16.02, d-.7, d+.1, part, True)
    ring = [(u0+.35, -.35), (u1-.35, -.35), (u1-.35, -depth+.35), (u0+.35, -depth+.35)]
    tip = f.at((u0+u1)/2, 16.75, -depth/2)
    for p, q in zip(ring, ring[1:]+ring[:1]):
        a, b = f.at(p[0], 15.45, p[1]), f.at(q[0], 15.45, q[1])
        out(part, C('8a8984'), [a, b, tip], (0, 0, 1))
    # String line, fine joints of the top storey.
    for h, r in ((f, (u0, u1)), (g, su)):
        m = sum(r)/2
        for a, b in ((r[0], m-1.85), (m+1.85, r[1])):
            if b-a > .15:
                h.box(CAL, a, b, 10.3, 10.4, -.01, .05, part)


def taper(g, shape):
    """Panel outline that leans with the tapered shaft of a portico column."""
    for t in tris(shape):
        g.near.face(SOMBRA, *[g.at(u, y, -.017-.04*(y-.82)/3.18) for u, y in t])


def portico(f, mid):
    """Porte-cochere on two square columns, with a balcony, two lamp posts and an abstract colour relief."""
    part = scene.part('Portico', 'Mid Portico')
    near, cols, a, b, D = f.near, (9.74, 13.85), 9.31, 14.28, 4.3
    for u in cols:
        x, z, _ = f.at(u, 0, 3.9)
        ground = min(scene.road_y(*f.at(u+i, 0, 3.9+j)[:2]) for i in (-.65, .65) for j in (-.65, .65))-f.floor
        f.box(CAL, u-.65, u+.65, ground-.25, ground+.22, 3.25, 4.55, part, True)
        f.box(CAL, u-.52, u+.52, ground+.22, ground+.32, 3.38, 4.42, part, True)
        f.box(CAL, u-.42, u+.42, ground+.32, .72, 3.48, 4.32, part, True)
        f.box(CAL, u-.46, u+.46, .72, .82, 3.44, 4.36, part, True)
        quad = lambda r, y: [f.at(u+i*r, y, 3.9+j*r) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        part.solid(CAL, quad(.325, .82), quad(.285, 4.0), False)
        for r, y0, y1 in ((.33, 4.0, 4.07), (.295, 4.07, 4.19), (.37, 4.19, 4.29), (.45, 4.29, 4.42)):
            f.box(CAL, u-r, u+r, y0, y1, 3.9-r, 3.9+r, part, True)
        # Sunken panels with notched corners on every face of the shaft and the pedestal.
        for g in (*(Front(part, near, f.at(u+x1, .0, e1)[:2], f.at(u+x0, .0, e0)[:2], f.floor) for x0, e0, x1, e1 in
                    ((-.4, 4.25, .4, 4.25), (.35, 4.3, .35, 3.5), (-.35, 3.5, -.35, 4.3), (.4, 3.55, -.4, 3.55))),):
            frame = Polygon([(.2, 1.05), (.6, 1.05), (.6, 3.62), (.54, 3.62), (.51, 3.7), (.29, 3.7), (.26, 3.62), (.2, 3.62)])
            taper(g, frame.difference(frame.buffer(-.02, join_style='mitre')))
            base = box(.16, ground+.42, .64, .62)
            if base.area > .1:
                plate(g, SOMBRA, base.difference(base.buffer(-.02, join_style='mitre')), .07, .082, side=False)
    # Ring beams, a raised ceiling and the stepped cornice.
    f.box(CAL, a, b, 4.42, 5.14, D-.62, D, part, True)
    for u0, u1 in ((a, a+.55), (b-.55, b)):
        f.box(CAL, u0, u1, 4.42, 5.14, -.12, D-.62, part, True)
    f.box(CAL, a, b, 5.0, 5.14, -.12, D-.6, part)
    c, r = (a+b)/2, 1.5
    f.box(CAL, a-.05, b+.05, 4.42, 4.52, D-.02, D+.05, part)
    for y0, y1, o in ((5.14, 5.25, .08), (5.25, 5.37, .17), (5.37, 5.5, .26)):
        for g in (sub(f, a, 1.2, a, D), sub(f, b, D, b, 1.2)):
            g.box(CAL, -.0, g.width, y0, y1, -.3, o, part)
        for u0, u1 in ((a-o, c-r), (c+r, b+o)):
            f.box(CAL, u0, u1, y0, y1, D-.3, D+o, part)
    f.box(CAL, a+.2, b-.2, 5.14, 5.5, -.12, D-.28, part)
    # The cornice itself sweeps up at each side in a cove and runs over the emblem as a low arch, open at the crown.
    def onda(e):
        foot, rise = .9+.55*e, .29
        R = (foot*foot+rise*rise)/2/rise
        t0 = asin(foot/R)
        left = [(c-r, 5.14+e)]+[(c-foot-.13+.13*sin(pi/2*i/5), 5.27+e-.13*cos(pi/2*i/5)) for i in range(6)]
        return left+[(c+R*sin(t), 5.27+e+rise-R*(1-cos(t))) for t in [t0*(i/8-1) for i in range(1, 16)]]+[(2*c-u, v) for u, v in left[::-1]]
    gap = box(c-.3, 5, c+.3, 7)
    plate(f, CAL, Polygon(onda(0)+[(c+r, 5.13), (c-r, 5.13)]).buffer(0), D-.3, D, part, back=True)
    for e0, e1, o in ((0, .11, .08), (.11, .23, .17), (.23, .36, .26)):
        plate(f, CAL, Polygon(onda(e0)+onda(e1)[::-1]).buffer(0).difference(gap), D-.3, D+o, part, back=True)
    # Field that leans out through the gap, and the egg row under the cornice.
    side = [(D-.3, 5.3), (D, 5.3), (D+.02, 5.52), (D+.16, 5.97), (D-.3, 5.97)]
    mensula(f, CAL, c, .6, side, part)
    line = LineString([(a+.05, 5.14)]+onda(0)+[(b-.05, 5.14)])
    for i in range(n := round(line.length/.095)):
        p = line.interpolate((i+.5)/n, normalized=True)
        if abs(p.x-c) > .33:
            f.shape(SOMBRA, list(ovalo(p.x, p.y+.055, .03, .042, 6).exterior.coords)[:-1], D+.086, f.near)
    escudo(f, c, 4.62, D)
    for i in range(9):
        t = pi*(i+.5)/9
        y = 5.56+.1*sin(t)
        bulto(f, C('c9a23a'), list(ovalo(c-.24*cos(t), y, .024, .024, 5).exterior.coords)[:-1], D+.02+(y+.024-5.52)*.311, .03)
    # Balcony over the portico.
    for u in cols:
        for lo, hi, k in ((5.5, 5.72, .41), (5.72, 6.2, .35), (6.2, 6.32, .42)):
            f.box(CAL, u-k, u+k, lo, hi, 3.9-k, 3.9+k, part, True)
        plate(f, JUNTA2, box(u-.24, 5.78, u+.24, 6.13).difference(box(u-.21, 5.81, u+.21, 6.1)), 4.25, 4.262, side=False)
        pt = f.at(u, 6.32, 3.9)
        torno(near, NEGRO, pt, [(.2, 0), (.2, .07), (.13, .12), (.15, .22), (.09, .34), (.12, .42), (.075, .5)], 8)
        torno(part, NEGRO, pt, [(.072, .5), (.055, 1.5)], 6)
        torno(near, NEGRO, pt, [(.055, 1.1), (.085, 1.14), (.055, 1.2)], 8)
        torno(near, NEGRO, pt, [(.055, 1.5), (.11, 1.56), (.05, 1.64), (.06, 1.7)], 8)
        globo(near, (pt[0], pt[1], pt[2]+1.68), .23)
    for g in (sub(f, cols[0]+.35, 3.95, cols[1]-.35, 3.95), sub(f, a+.18, 1.24, a+.18, 3.55), sub(f, b-.18, 3.55, b-.18, 1.24)):
        baranda(g, 5.5, .95)
    x, z, h = f.at(12.9, 5.5, 3.1)
    torno(near, CAL, (x, z, h), [(.16, 0), (.24, .42), (.2, .42)], 8)
    palma(near, x, z, h+.5, .7, 13)
    # Crown-shaped iron chandelier.
    x, z, h = f.at(c, 0, 2.3)
    near.post(NEGRO, (x, z), (x, z), h+4.1, h+5, .015, .015, 4)
    hoop = lambda r, y: [(x+r*cos(tau*i/10), z+r*sin(tau*i/10), h+y) for i in range(11)]
    near.tube(NEGRO, hoop(.42, 3.72), .018, 4)
    near.tube(NEGRO, hoop(.26, 3.45), .016, 4)
    for i in range(10):
        t = tau*i/10
        p = lambda r, y: (x+r*cos(t), z+r*sin(t), h+y)
        near.tube(NEGRO, [p(.26, 3.45), p(.42, 3.72), p(.5, 3.9)], .012, 3)
        if i % 2:
            near.tube(NEGRO, [p(.42, 3.72), p(.2, 3.98), p(.02, 4.12)], .011, 3)
    torno(near, AMBAR, (x, z, h), [(0, 3.42), (.14, 3.5), (.16, 3.74), (.05, 3.8)], 6)


def escudo(f, c, y, d):
    """Abstract colour relief: a small quartered field under a brown winged arc, drapes, wide green sprays."""
    y += .12
    shield = Polygon([(c-.2, y+.44), (c+.2, y+.44), (c+.2, y+.2), (c+.12, y+.05), (c, y-.02), (c-.12, y+.05), (c-.2, y+.2)])
    for g in (1, -1):
        plate(f, C('2f4f8f'), Polygon([(c+g*.2, y+.4), (c+g*.29, y+.36), (c+g*.31, y+.16), (c+g*.2, y+.1)]), d, d+.03)
        plate(f, C('f1efe9'), Polygon([(c+g*.31, y+.16), (c+g*.3, y+.07), (c+g*.14, y-.02), (c+g*.1, y+.05), (c+g*.2, y+.12)]), d, d+.035)
        plate(f, C('a8232c'), Polygon([(c+g*.3, y+.07), (c+g*.25, y-.05), (c+g*.05, y-.12), (c+g*.04, y-.03), (c+g*.14, y-.02)]), d, d+.03)
        # Sprays: long leaves that fan out from the foot of the field.
        for k in range(8):
            t, r = pi*(.03+.062*k), .5-.022*k
            p, q = (c+g*.2, y-.07+.012*k), (c+g*(.2+r*cos(t)), y-.09+r*.72*sin(t)+.012*k)
            n = (-(q[1]-p[1])*.1, (q[0]-p[0])*.1)
            m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
            bulto(f, C(('2f6b45', '3b7d4c')[k % 2]), [p, (m[0]+n[0], m[1]+n[1]), q, (m[0]-n[0], m[1]-n[1])], d+.002*k, .03, .5)
        # Winged arc, in three steps of feathers.
        for k, (r, tone) in enumerate(((.44, '4a3020'), (.35, '6b4226'), (.25, '8a6242'))):
            plate(f, C(tone), Polygon([(c+g*.02, y+.5+.02*k), (c+g*r*.5, y+.5+.03*k), (c+g*r, y+.56+.025*k), (c+g*r*.86, y+.67), (c+g*r*.55, y+.7), (c+g*r*.3, y+.6+.01*k), (c+g*.02, y+.585)]), d, d+.03+.014*k)
    plate(f, C('6b4226'), ovalo(c, y+.585, .045, .115, 10), d, d+.085)
    plate(f, C('c9a23a'), shield.buffer(.028, join_style='mitre'), d, d+.05)
    for color, cell in (('f1efe9', box(c-1, y+.28, c, y+1)), ('a8232c', box(c, y+.28, c+1, y+1)), ('6f9a8e', box(c-1, y+.17, c+1, y+.28)),
                        ('2f4f8f', box(c-1, y-1, c, y+.17)), ('f1efe9', box(c, y-1, c+1, y+.17))):
        plate(f, C(color), shield.intersection(cell), d+.05, d+.06, side=False)


def arcada(f, d):
    """Triple arcade with piers, iron gates, marble steps and a real hall behind it."""
    part = scene.part('Arcada', 'Mid Arcada y zaguan')
    spans, spring, rise, y0 = ((6.54, 9.64), (10.41, 13.61), (14.38, 17.51)), 3.05, 1.48, .63
    thick = .6
    for i, (a, b) in enumerate(spans):
        band = vano(a-.25, b+.25, spring, spring, rise+.25, 28).difference(vano(a, b, spring-.1, spring, rise, 28))
        plate(f, CAL, band, d, d+.018, part)
        cordon(f, CAL, arc(a-.27, b+.27, spring, rise+.27, 28), .05, d, .04)
        for k in range(1, 12):
            t = pi*k/12
            r0, r1 = (b-a)/2+.02, (b-a)/2+.24
            c = (a+b)/2
            cinta(f, JUNTA2, [(c-r0*cos(t), spring+rise*r0/((b-a)/2)*sin(t)), (c-r1*cos(t), spring+(rise+.24)*sin(t))], .012, d+.022)
        porton(f, a, b, d-.5, i == 1)
        if i != 1:
            f.box(MARMOL, a, b, -.8, y0, d-thick, d-.02, part)
            for k in range(4):
                u = a+(b-a)*(k+.3+rng.random()*.3)/4
                cinta(f, VETA, [(u, .05), (u+.12, .25), (u+.05, .42), (u+.22, .6)], .012, d-.008)
                f.quad(JUNTA, a+(b-a)*(k+1)/4-.008, a+(b-a)*(k+1)/4+.008, 0, y0, d-.007, f.near)
    a, b = spans[1]
    for i in range(5):
        y = y0*(1-(i+1)/4.0)
        f.box(MARMOL, a-.12, b+.12, y-.2 if i < 4 else -1.0, y+y0/4-.005, d-thick if not i else d-.05, d+.02+.33*(i+.15), part)
        f.box(C('dcdcd8'), a-.13, b+.13, y+y0/4-.035, y+y0/4, d-.05, d+.05+.33*(i+.15), f.near)
    # Piers: imposts, stepped bases and sunken panels.
    for a, b in ((6.1, 6.54), (9.64, 10.41), (13.61, 14.38), (17.51, 17.95)):
        f.box(CAL, a-.03, b+.03, -.8, .92, d-thick, d+.06, part)
        f.box(CAL, a-.015, b+.015, .92, 1.02, d-thick, d+.04, f.near)
        for lo, hi, k in ((2.68, 2.76, .03), (2.76, 2.9, .06), (2.9, 3.05, .1)):
            f.box(CAL, a-k, b+k, lo, hi, d-thick-k, d+k, part, True)
        if b-a > .6:
            frame = box(a+.15, 1.2, b-.15, 2.5)
            plate(f, JUNTA2, frame.difference(frame.buffer(-.03, join_style='mitre')), d, d+.012, side=False)
            plate(f, JUNTA2, box(a+.15, .3, b-.15, .8).difference(box(a+.18, .33, b-.18, .77)), d+.06, d+.072, side=False)
    # Hall: floor, side walls, back wall with a central arch, dark timber ceiling.
    u0, u1, back = 6.2, 17.85, d-4.1
    front = d-thick
    part.face(C('8f8c84'), *[f.at(u, y0, e) for u, e in ((u0, d-.1), (u0, back), (u1, back), (u1, d-.1))])
    part.face(TECHO, *[f.at(u, 4.75, e) for u, e in ((u0, d), (u1, d), (u1, back), (u0, back))])
    wall = sub(f, u0, back, u1, back, part)
    door = vano(4.75, 6.95, y0, 3.5)
    muro(wall, C('736f67'), box(0, y0, wall.width, 4.75), [(door, .5)])
    wall.quad(OSCURO, 4.75, 6.95, y0, 3.5, -.5)
    arch = vano(5.0, 6.7, y0, 2.5, .8, 10)
    plate(wall, C('5d584d'), box(4.75, y0, 6.95, 3.5).difference(arch), -.5, -.42, side=False)
    wall.casing(C('a5a198'), 4.75, 6.95, y0, 3.5, w=.2, thick=.06, sill=False)
    wall.box(C('96928a'), 0, wall.width, 3.95, 4.2, 0, .08, part)
    guirnalda(wall, .1, wall.width-.1, 3.98, .18, .09, C('a5a198'))
    for k in range(1, 9):
        part.bar(C('3a2c22'), f.at(u0+(u1-u0)*k/9, 0, (front+back)/2)[:2], f.n, 3.4, .14, f.floor+4.58, f.floor+4.75)
    for g in (sub(f, u0, front+.5, u0, back, part), sub(f, u1, back, u1, front+.5, part)):
        g.quad(C('8f8b82'), 0, g.width, y0, 4.75)
        m = 2.1
        g.quad(OSCURO, m-.8, m+.8, y0, 3.15, .02)
        g.casing(C('a5a198'), m-.8, m+.8, y0, 3.15, w=.16, thick=.05, sill=False)
        g.door(m-.8, m+.8, y0, 3.15, .05, .02, C('2b2019'), 2)
    for u in (8.1, 16.0):
        x, z, h = f.at(u, y0, d-2.2)
        torno(f.near, C('b9b2a2'), (x, z, h), [(.24, 0), (.27, .1), (.34, .6), (.38, .66), (.3, .66)], 8)
        palma(f.near, x, z, h+.68, 1.0, 18)
    for a, b in spans:
        farolito(f, (a+b)/2, 3.5, d-1.6, .45, .75)


def porton(f, a, b, d, central):
    """Iron gate: spear-topped bars under a rising curve, a middle rail and low spears."""
    n, c, y0 = round((b-a)/.13), (a+b)/2, .66
    top = lambda u: 2.3+1.12*(1-abs((u-c)/((b-a)/2))**2)**.8
    for i in range(1, n):
        u = a+(b-a)*i/n
        h = top(u)
        f.quad(NEGRO, u-.012, u+.012, y0, h, d, f.near)
        f.near.face(NEGRO, f.at(u, y0, d-.012), f.at(u, y0, d+.012), f.at(u, h, d+.012), f.at(u, h, d-.012))
        f.near.face(NEGRO, *[f.at(*p, d) for p in ((u+.03, h), (u-.03, h), (u, h+.17))])
        v = u+(b-a)/n/2
        if central and i < n-1:
            f.quad(NEGRO, v-.01, v+.01, y0, 1.35, d, f.near)
            f.near.face(NEGRO, *[f.at(*p, d) for p in ((v+.028, 1.33), (v-.028, 1.33), (v, 1.47))])
    for y in (y0+.06, 1.25, 2.2) if central else (y0+.06, 2.2):
        f.box(NEGRO, a, b, y-.018, y+.018, d-.02, d+.02, f.near, True)
    if central:
        cinta(f, NEGRO, [(a+(b-a)*i/14, top(a+(b-a)*i/14)) for i in range(15)], .045, d+.014)
        f.box(NEGRO, c-.03, c+.03, y0, top(c)+.1, d-.03, d+.03, f.near, True)
        f.box(NEGRO, c+.05, c+.2, 1.6, 1.8, d-.03, d+.05, f.near, True)
    else:
        for u in (a+.7, c, b-.7):
            cinta(f, NEGRO, [(u+.07*cos(tau*i/8), .71+.07*sin(tau*i/8)) for i in range(9)], .02, d+.03)


def balcon_largo(f, d, T, W):
    """Balustraded balcony of the second floor on twelve carved brackets, with the glazed wall and its clerestory."""
    part = scene.part('Balcon', 'Mid Balcon de balaustres')
    pairs = ((6.37, 7.12), (8.56, 9.33), (10.41, 11.23), (12.72, 13.47), (14.57, 15.32), (16.84, 17.56))
    a, b, o = T, W-T, d+1.2
    f.box(CAL, a, b, 10.2, 10.34, d-1, o-.1, part)
    f.box(CAL, a, b, 10.34, 10.5, d-1, o, part)
    for p, q in pairs:
        f.box(CAL, max(a, p-.24), min(b, q+.24), 10.2, 10.345, o-.11, o, part)
        f.box(CAL, max(a, p-.24), min(b, q+.24), 10.34, 10.505, o-.01, o+.1, part)
        for u in (p, q):
            g = sub(f, u-1, d, u+1, d)
            voluta(g, 1, .3, 10.21, 1.05, .78, part)
    posts = [u for p in pairs for u in p]
    f.box(CAL, a, b, 10.5, 10.62, o-.26, o-.04, part, True)
    f.box(CAL, a, b, 11.36, 11.5, o-.29, o-.01, part, True)
    for u in posts:
        f.box(CAL, u-.17, u+.17, 10.5, 11.54, o-.3, o+.05, part, True)
    turned = [(.05, 0), (.06, .1), (.088, .2), (.08, .32), (.04, .5), (.06, .62), (.05, .76)]
    for u0, u1 in zip(posts, posts[1:]):
        n = max(2, round((u1-u0-.34)/.2))
        for i in range(n):
            u = u0+.17+(u1-u0-.34)*(i+.5)/n
            torno(f.near, CAL, f.at(u, 10.61, o-.15), turned, 8)
    # Glazed wall set back behind it: sixteen white leaves under dark clerestory panes.
    e = d-.4
    g = sub(f, a, e, b, e, part)
    u0, u1 = .5, g.width-.5
    g.quad(CAL, 0, g.width, 10.5, 14.02)
    g.quad(PANO, u0, u1, 11.0, 12.94, .03)
    g.box(CAL, u0-.1, u1+.1, 13.6, 13.66, 0, .08, g.near)
    n = 18
    for i in range(n+1):
        u = u0+(u1-u0)*i/n
        g.box(BLANCO, u-.05, u+.05, 10.5, 13.6, 0, .07, g.near)
        if i < n:
            w = (u1-u0)/n
            g.quad(OSCURO, u+.065, u+w/2-.03, 13.08, 13.57, .035)
            g.quad(OSCURO, u+w/2+.03, u+w-.065, 13.08, 13.57, .035)
            g.quad(BLANCO, u+w/2-.02, u+w/2+.02, 11, 12.94, .055, g.near)
    for j in range(1, 4):
        g.quad(BLANCO, u0, u1, 11+1.94*j/4-.015, 11+1.94*j/4+.015, .05, g.near)
    for i in range(1, int(g.width/.3)):
        g.quad(JUNTA2, i*.3-.006, i*.3+.006, 13.67, 13.96, .012, g.near)
    for u in (8.18-T, 12.02-T, 15.87-T):
        g.box(NEGRO, u-.015, u+.015, 13.9, 13.93, 0, .2, g.near)
        farolito(g, u, 13.64, .2, .24)
    for s, u in ((1, a), (-1, b)):
        inner = sub(f, a, d+.05, a, e, part) if s > 0 else sub(f, b, e, b, d+.05, part)
        inner.quad(CAL, 0, inner.width, 10.5, 14.02)
        k = sub(f, a, d+.9, a, d, part) if s > 0 else sub(f, b, d, b, d+.9, part)
        m = f.at(u+s*.45, 12.55, d+.1)
        f.near.tube(NEGRO, [f.at(u, 12.2, .0), f.at(u+s*.2, 12.15, .1), f.at(u+s*.42, 12.35, .2)], .02, 4)
        globo(f.near, f.at(u+s*.42, 12.33, .2), .17)


def alero_centro(f, d, T, W):
    """Tiled lean-to over the long balcony: deep boarded soffit, white fascia, tile ends, and its back slope."""
    part = scene.part('Cubiertas', 'Mid Alero central')
    a, b, o = T-.3, W-T+.3, d+1.95
    back = d-3.2
    # Roof plane, wider only where it clears the towers.
    top = lambda e: 13.12+(o-e)*.40
    def sheet(u0, u1, e0, e1):
        part.face(TEJAN, f.at(u1, top(e1), e1), f.at(u0, top(e1), e1), f.at(u0, top(e0), e0), f.at(u1, top(e0), e0),
                  uv=[(u1, 0), (u0, 0), (u0, (e1-e0)*1.08), (u1, (e1-e0)*1.08)])
    sheet(a, b, .01, o)
    sheet(T, W-T, back, .01)
    r = top(back)
    g = sub(f, W-T, d-5.6, T, d-5.6, part)
    g.leanto(TEJAN, 0, g.width, r, r-1.0, -2.4, 0)
    f.box(('Ground', '7f3524', 'teja'), T, W-T, r-.03, r+.09, back-.12, back+.12, f.near)
    f.box(CAL, a, b, 12.82, 13.1, o-.06, o, part, True)
    e = d-.4
    # The boards climb with the roof, so the dark clerestory shows over the handrail from the street.
    low = lambda v: 12.84+(o-.05-v)*.49
    part.face(C('e9e7e0'), f.at(a, 12.84, o-.05), f.at(b, 12.84, o-.05), f.at(b, low(.01), .01), f.at(a, low(.01), .01))
    part.face(C('e9e7e0'), f.at(T, low(.01), .01), f.at(W-T, low(.01), .01), f.at(W-T, low(e), e), f.at(T, low(e), e))
    n = round((b-a)/.24)
    for i in range(1, n):
        u = a+(b-a)*i/n
        f.near.face(JUNTA2, f.at(u-.007, 12.83, o-.07), f.at(u+.007, 12.83, o-.07), f.at(u+.007, low(.02)-.012, .02), f.at(u-.007, low(.02)-.012, .02))
    for u, k in ((a, -1), (b, 1)):
        pts = [f.at(u, 12.82, o), f.at(u, 13.1, o), f.at(u, top(.01), .01), f.at(u, low(.01), .01)]
        out(part, CAL, pts, (f.a[0]*k, f.a[1]*k, 0))
        out(f.near, TEJAN, [f.at(u+k*.03, 13.02, o+.03), f.at(u+k*.03, 13.14, o+.03), f.at(u+k*.03, top(.01)+.02, .01), f.at(u+k*.03, top(.01)-.1, .01)], (f.a[0]*k, f.a[1]*k, 0))
    n = round((b-a)/.25)
    for i in range(n):
        u = a+(b-a)*(i+.5)/n
        x = [(u-.085, 13.1), (u-.05, 13.18), (u+.05, 13.18), (u+.085, 13.1)]
        f.shape(TEJA3, [(u+.085, 13.06), (u-.085, 13.06)]+x, o+.06, f.near)
        for p, q in zip(x, x[1:]):
            f.near.face(TEJAN, f.at(*q, o+.06), f.at(*p, o+.06), f.at(*p, o-.2), f.at(*q, o-.2))


def alero(f, span, y, o, name, pitch):
    """Side eave: gutter fascia, coffered soffit, paired carved brackets and a dentil frieze."""
    part = scene.part('Aleros', f'Mid Alero {name}')
    a, b = span
    f.box(CAL, a, b, y-.27, y, -.02, o, part)
    f.box(SOMBRA, a, b, y-.06, y+.02, o, o+.05, f.near)
    dentado(f, a, b, y-.72, .13, .04, .42)
    f.box(CAL, a, b, y-.42, y-.27, -.01, .16, part)
    f.box(CAL, a, b, y-.8, y-.72, -.01, .06, f.near)
    n = round((b-a)/pitch)
    for i in range(n+1):
        c = a+.45+(b-a-.9)*i/n
        for s in (-.28, .28):
            voluta(f, c+s, .22, y-.27, o*.72, .46, part)
        if i < n:
            d = (b-a-.9)/n
            for k in range(2):
                u0, u1 = c+.5+(d-1)*k/2+.04, c+.5+(d-1)*(k+1)/2-.04
                f.near.face(C('b5afa2'), *[f.at(u, y-.283, e) for u, e in ((u0, .24), (u1, .24), (u1, o-.14), (u0, o-.14))])
    for _ in range(9):
        u = rng.uniform(a+1, b-1)
        w = rng.uniform(.4, 1.1)
        f.near.face(C('b3ab9c'), *[f.at(s, y-.276, e) for s, e in ((u, .1), (u+w, .22), (u+w*.8, o-.05), (u+.1, o-.1))])


def tejado(f, name, a, b, y, o, slope, ridge, color, south):
    """Wing with two clay-tile slopes, its ridge parallel to the street, stained tiles and a vent lantern."""
    part = scene.part('Cubiertas', f'Mid Tejado {name}')
    top = y+slope*(ridge+o)
    f.leanto(color, a, b, top, y, -ridge, o+.06, .07, part)
    g = sub(f, b, -2*ridge, a, -2*ridge, part)
    g.leanto(color, 0, g.width, top, top-slope*(ridge+.3), -ridge, .3, .07, part)
    dark = ('Ground', '7c3522', 'teja')
    for s in (1, -1):
        part.face(dark, *[f.at(u, h, e) for u, h, e in ((a, top+.1, -ridge), (b, top+.1, -ridge), (b, top-.06, -ridge+s*.2), (a, top-.06, -ridge+s*.2))][::s])
    for h, (c0, c1) in ((f, (a, b)), (g, (0, g.width))):
        # Lichen and replaced tiles: small scattered spots, one or two barrels wide, gathered in loose groups.
        run = ridge+(o if h is f else .3)
        edge = o if h is f else .3
        for _ in range(120 if h is f else 40):
            cu, ct = rng.uniform(c0+.4, c1-.6), rng.uniform(.04, .93)
            for _ in range(rng.randint(2, 9)):
                u, t = cu+rng.gauss(0, .55), ct+rng.gauss(0, .07)
                w, L = rng.choice((.12, .12, .24)), rng.uniform(.14, .42)
                if not (c0+.1 < u < c1-.3 and .02 < t < .97-L/run):
                    continue
                e0, e1 = edge-t*run, edge-t*run-L
                z = lambda e: (top-slope*(ridge+e))+.022
                h.near.face(rng.choice((TEJA2, TEJA2, TEJA3, MUSGO, MUSGO, CLARA)), h.at(u+w, z(e0), e0), h.at(u, z(e0), e0), h.at(u, z(e1), e1), h.at(u+w, z(e1), e1),
                            uv=[(u+w, 0), (u, 0), (u, L), (u+w, L)])
    # Vent lantern astride the ridge.
    c0, c1 = a+5.4, a+8.9
    f.box(BLANCO, c0, c1, top-.5, top-.02, -ridge-.8, -ridge+.8, part, True)
    f.box(('Concrete', '2b2523'), c0+.08, c1-.08, top-.02, top+.3, -ridge-.72, -ridge+.72, part)
    for side in (.73, -.77):
        for k in range(3):
            f.box(C('8f8a80'), c0+.06, c1-.06, top+.03+k*.08, top+.055+k*.08, -ridge+side, -ridge+side+.04, f.near)
    for u in (c0, (c0+c1)/2-.05, c1-.1):
        for side in (.68, -.78):
            f.box(BLANCO, u, u+.1, top-.02, top+.3, -ridge+side, -ridge+side+.1, f.near, True)
    r, lo, hi = .5, top+.27, top+.9
    p = [(c0-r, -ridge+1.3), (c1+r, -ridge+1.3), (c1+r, -ridge-1.3), (c0-r, -ridge-1.3)]
    k = [f.at(c0+.8, hi, -ridge), f.at(c1-.8, hi, -ridge)]
    q = [f.at(u, lo, e) for u, e in p]
    for pts in ((q[0], q[1], k[1], k[0]), (q[1], q[2], k[1]), (q[2], q[3], k[0], k[1]), (q[3], q[0], k[0])):
        out(part, color, list(pts), (0, 0, 1))
    out(part, C('6b4a3c'), [(x, z, h-.02) for x, z, h in q], (0, 0, -1))
    f.near.tube(dark, [(x, z, h+.03) for x, z, h in k], .09, 5)
    return top


def camara(f, u, y, aim):
    """Long camera on a short curved arm, turned sideways along the wall."""
    f.near.tube(EQUIPO, [f.at(u, y-.22, .02), f.at(u+aim*.06, y-.2, .16), f.at(u+aim*.1, y-.03, .2)], .026, 6)
    f.box(EQUIPO, u-.06, u+.06, y-.3, y-.14, 0, .03, f.near)
    axis_ = lambda k, h: f.at(u+aim*k, y+.05-.12*k+h, .2+.35*k)
    f.near.tube(C('b9b6ac'), [axis_(-.18, 0), axis_(.38, 0)], .065, 8)
    f.near.tube(C('dad7cd'), [axis_(-.18, .05), axis_(.5, .05)], .05, 6)


def frente_norte(f, T):
    """North front on Avenida Eloy Alfaro, symmetrical about the arcade."""
    W, d = f.width, -.12
    vent = [(2.41, 3.82, 1.58, 3.66), (20.35, 21.86, 1.5, 3.56)]
    puertas = [(2.33, 3.70), (7.26, 8.63), (11.23, 12.75), (15.34, 16.91), (20.37, 21.91)]
    low = -1.2
    for k, (a, b) in enumerate(((0, T), (W-T, W))):
        w, p = vent[k], puertas[0 if not k else 4]
        c = (3.0, 21.04)[k]
        upper = loggia(f, c, ('noreste', 'noroeste')[k])
        holes = [box(w[0], w[2], w[1], w[3]), box(p[0], 5.6, p[1], 9.2), (upper, .3)]
        muro(f, CAL, box(a, low, b, 15.35), holes)
        sillares(f, a, b, .02, 5.1, .4, 1.15, [box(w[0]-.2, w[2]-.5, w[1]+.2, w[3]+.45)])
        sillares(f, a, b, 5.7, 10.1, .4, 0, [box(p[0]-.62, 5.5, p[1]+.62, 9.9), box(c-1.75, 9.4, c+1.75, 10.5)])
        sillares(f, a, b, 10.6, 15.4, .4, 1.0, [box(c-1.8, 10.4, c+1.8, 15.2)], color=SURCO2, w=.016)
        puerta(f, *p, 5.6, 9.2, blank=bool(k))
        portada(f, *p, 5.52, 9.2)
    # Centre, set back a hand from the towers.
    spans = [vano(a, b, .63, 3.05, 1.48, 24) for a, b in ((6.54, 9.64), (10.41, 13.61), (14.38, 17.51))]
    mid = puertas[1:4]
    muro(f, CAL, box(T, low, W-T, 10.3), [(s, .6) for s in spans]+[(box(a, 5.6, b, 9.2), .22) for a, b in mid], d)
    for a, b in mid:
        puerta(f, a, b, 5.6, 9.2, d, blank=a > 15)
        portada(f, a, b, 5.52, 9.2, d)
    sillares(f, T, W-T, 5.9, 9.9, .8, 1.9, [box(a-.62, 5.5, b+.62, 9.95) for a, b in mid], d, SURCO2, .014)
    for g in (sub(f, T, 0, T, d), sub(f, W-T, d, W-T, 0)):
        g.quad(CAL, 0, g.width, low, 14.02)
    # Barred windows.
    for k, (a, b, lo, hi) in enumerate(vent):
        f.quad(PANO if not k else OSCURO, a, b, lo, hi, -.22)
        if not k:
            for i in range(5):
                u = min(b-.06, max(a, a+(b-a)*i/4-.04))
                f.box(BLANCO, u, u+.08, lo, hi, -.22, -.17, f.near)
            for i in range(4):
                f.slats(BLANCO, a+(b-a)*i/4+.06, a+(b-a)*(i+1)/4-.06, lo+.1, lo+.95, -.2)
            for y in (lo+1.0, lo+1.35, lo+1.7):
                f.quad(BLANCO, a, b, y-.02, y+.02, -.168, f.near)
        else:
            f.quad(NEGRO, a, b, lo, lo+1.0, -.15, f.near)
            f.window(a, b, lo+1, hi, reveal=.2, glass=OSCURO, frame=('Metal', '3a3d3e'), cols=3, rows=2)
        reja(f, a, b, lo, hi)
        guardapolvo(f, a, b, hi+.02)
        repisa(f, a-.15, b+.15, lo-.22)
        f.box(CAL, a-.05, b+.05, lo-.08, lo, -.02, .07)
    foot = lambda u: scene.walk_y(*f.at(u, 0, .3)[:2])-f.floor
    for a, b in ((0, T), (W-T, W)):
        humedad(f, a+.02, b-.02, foot)
    for (a, b), w in zip(((.3, 5.9), (18.2, 23.8)), vent):
        chorreras(f, a, b, 5.2, 3, .6, [(w[0]-.3, 0, w[1]+.3, w[3]+.7)])
    arcada(f, d)
    portico(f, d)
    balcon_largo(f, d, T, W)
    alero_centro(f, d, T, W)
    biombo(f, 6.75, d)
    # Cameras on their conduit and a blank plaque at the west corner.
    camara(f, 23.05, 3.95, -1)
    dome = f.at(W-.12, 3.62, .3)
    torno(f.near, C('e2dfd6'), dome, [(.11, -.02), (.13, .02), (.13, .16), (.08, .25), (.03, .32)], 12)
    torno(f.near, OSCURO, dome, [(0, -.12), (.07, -.09), (.1, -.02)], 12)
    f.box(EQUIPO, W-.16, W-.08, 3.78, 3.86, 0, .3, f.near, True)
    f.near.tube(CABLE, [f.at(W-.12-.9+u, y, e) for u, y, e in ((.0, 3.98, .2), (.06, 3.72, .14), (.2, 3.5, .1), (.42, 3.42, .1), (.64, 3.47, .12), (.8, 3.6, .2))], .018, 5)
    torno(f.near, EQUIPO, f.at(.35, 8.25, .3), [(.05, -.12), (.12, -.05), (.13, .1), (0, .16)], 8)
    f.near.tube(EQUIPO, [f.at(.35, 8.4, .3), f.at(.35, 8.45, .02)], .025, 4)
    for u in (1.3, 4.9, 7.6, 16.3, 18.6, 20.6):
        f.box(NEGRO, u-.1, u+.1, 5.52, 5.7, 1.0, 1.15, f.near, True)
    for u, e in ((6.75, 1.18), (8.95, 1.18), (10.82, 1.18), (13.1, 1.18), (14.95, 1.18), (17.2, 1.18), (1.5, 1.2), (4.5, 1.2), (19.6, 1.2), (22.5, 1.2)):
        f.box(NEGRO, u-.04, u+.04, 10.42, 10.52, e, e+.1, f.near, True)


def suelo(f, flip, L):
    """Sidewalk height over the finished level, by distance s from the north wall."""
    return lambda u: scene.walk_y(*f.at(u, 0, 1.3)[:2])-f.floor


def frente_oeste(f, T, end):
    """West wall on Calle 6ta Este. u runs south from the north corner."""
    L, soil = f.width, suelo(f, False, 0)
    ciegos = []
    upper = loggia(f, 2.85, 'oeste', True)
    doors = [(2.08, 3.57), (7.33, 8.81), (12.66, 14.14), (17.96, 19.44), (23.26, 24.74), (28.26, 29.74), (33.5, 34.98)]
    ovals = [8.07, 13.4, 18.7, 24.0, 29.0, 34.3]
    arches = []
    for c, w in ((8.38, 1.9), (13.7, 1.9), (19.0, 1.9), (24.3, 1.8), (29.6, 1.6)):
        sill = max(.95, soil(c)+.5)
        crown = min(4.95, max(4.48, sill+2.0))
        w = min(w, (crown-sill)*1.02)
        rise = min(w/2*1.1, (crown-sill)*.5)
        if crown-sill < 1.2:
            ciegos.append((c-w/2, c+w/2, soil(c+w/2)+.3, crown))
        else:
            arches.append((c-w/2, c+w/2, sill, crown-rise, rise))
    win = (2.12, 3.61, 1.5, 3.47)
    sl = soil(41.65)+.05
    service = (40.5, 41.5, sl, sl+2.3)
    paso = box(service[0]-.2, 0, service[1]+.2, service[3]+.3)
    holes = [box(win[0], win[2], win[1], win[3])]+[(vano(*a), .3) for a in arches]
    holes += [box(a, 5.6, b, 9.2) for a, b in doors]+[(ovalo(c, 11.33, .7, .6), .2) for c in ovals]+[(upper, .3), box(service[0], service[2], service[1], service[3])]
    muro(f, CAL, unary_wall(L, T, 12.95), holes)
    f.box(CAL, 0, 1.3, -1.2, 5.2, -.01, .05)
    sillares(f, 0, 1.3, .02, 5.1, .4, 1.1, (), .05, soil=soil)
    block = [box(a-.45, lo-.1, b+.45, sp+r+.45) for a, b, lo, sp, r in arches]+[box(a, lo, b, hi) for a, b, lo, hi in ciegos]
    sillares(f, 1.3, L, .02, 5.1, .4, 1.25, [box(1.9, 1.0, 3.85, 3.95), *block, paso], color=SURCO2, w=.018, soil=soil)
    surround = [box(a-.75, 5.5, b+.75, 10.45) for a, b in doors]
    sillares(f, 0, T, 5.7, 10.1, .4, 0, [surround[0], box(1.1, 9.4, 4.6, 10.5)])
    sillares(f, T, L, 5.9, 12.1, .78, 1.9, surround+[box(c-1.1, 10.4, c+1.1, 12.2) for c in ovals]+[paso], color=SURCO2, w=.016, soil=soil)
    sillares(f, 0, T, 10.6, 15.4, .4, 1.0, [box(1.0, 10.4, 4.7, 15.2)], color=SURCO2, w=.016)
    # Ground floor.
    a, b, lo, hi = win
    f.quad(OSCURO, a, b, lo, hi, -.22)
    f.window(a, b, lo, hi, reveal=.2, glass=OSCURO, frame=('Metal', '33373a'), cols=3, rows=3)
    reja(f, a, b, lo, hi)
    guardapolvo(f, a, b, hi+.02)
    repisa(f, a-.1, b+.1, 1.28)
    for i, (a, b, lo, sp, r) in enumerate(arches):
        f.fill(OSCURO, a, b, lo, sp, r, -.3, n=16)
        plate(f, NEGRO, vano(a, b, sp-.12, sp, r), -.12, -.1, f.mid, side=False)
        reja_arco(f, a, b, lo, sp-.1, .02, 0, .05, spears=False)
        cinta(f, NEGRO, espiral((a+b)/2, (lo+sp)/2, .14, 1.6, 0, 9), .025, .07)
        cinta(f, NEGRO, arc(a+.02, b-.02, sp, r-.02, 10), .05, -.09)
        plate(f, CAL, vano(a-.32, b+.32, sp, sp, r+.3, 12).difference(vano(a-.22, b+.22, sp-.1, sp, r+.2, 12)), 0, .05, edge=JUNTA)
        f.box(CAL, a-.5, a-.02, sp-.08, sp+.02, 0, .05, f.near)
        f.box(CAL, b+.02, b+.5, sp-.08, sp+.02, 0, .05, f.near)
        f.box(CAL, a-.06, b+.06, lo-.1, lo, -.02, .08)
    for p in ciegos:
        panel_ciego(f, *p)
    for u in (4.3, 5.7, 11.2, 16.4, 21.7, 27.0, 32.2, 37.4):
        f.box(CAL, u-.2, u+.2, max(-1, soil(u)-.3), 5.2, -.01, .05)
    f.near.tube(CAL, [f.at(4.62, soil(4.6)+.1, .08), f.at(4.62, 5.15, .08)], .05, 5)
    aire(f, 11.6, 3.9)
    f.box(NEGRO, 10.2, 10.5, 4.55, 4.75, .05, .2, f.near, True)
    # Service door beyond the end of the balcony, at sidewalk level.
    a, b, lo, hi = service
    f.door(a, b, lo, hi, 0, .22, C('e3e0d6'), 1)
    f.box(C('b4b0a5'), a-.1, b+.1, lo-.6, lo+.02, -.22, .22, f.near, True)
    f.casing(CAL, a, b, lo, hi, w=.14, thick=.05, sill=False)
    f.quoins(CAL, soil(L)-.2, 9.0, 'right', h=.4, long=.55, short=.35)
    # First floor.
    for i, (a, b) in enumerate(doors):
        puerta(f, a, b, 5.6, 9.2, blank=i == 4)
        portada(f, a, b, 5.52, 9.2, 0, i > 0)
        if a > end:
            antepecho(f, a-.08, b+.08, 5.56)
    remate(f, end, L, end, service)
    for u in (5.1, 10.9, 16.3, 21.6, 26.9, 32.2, 37.0):
        farol_globo(f, u, 9.0)
    # Oval windows with an eared frame.
    for c in ovals:
        y = 11.33
        f.quad(PANO, c-.72, c+.72, y-.62, y+.62, -.19)
        frame = union_all([ovalo(c, y, .86, .76), box(c-.3, y+.5, c+.3, y+.86), box(c-.34, y-.84, c+.34, y-.5), box(c-.95, y-.22, c-.6, y+.22), box(c+.6, y-.22, c+.95, y+.22)])
        plate(f, CAL, frame.difference(ovalo(c, y, .7, .6)), 0, .07, f.mid, edge=JUNTA2)
        cinta(f, GRIS, [(c+.3*cos(tau*i/14), y+.26*sin(tau*i/14)) for i in range(15)], .035, -.17)
        cinta(f, GRIS, [(c+.68*cos(tau*i/16), y+.58*sin(tau*i/16)) for i in range(17)], .05, -.165)
        for i in range(8):
            t = tau*(i+.5)/8
            cinta(f, GRIS, [(c+.3*cos(t), y+.26*sin(t)), (c+.69*cos(t), y+.59*sin(t))], .03, -.168)
        cordon(f, CAL, [(c+.78*cos(tau*i/28), y+.68*sin(tau*i/28)) for i in range(29)], .09, .068, .035)
        cordon(f, RELIEVE, [(c-.52, y-.72), (c-.4, y-.85), (c-.24, y-.9), (c-.08, y-.84), (c, y-.8), (c+.08, y-.84), (c+.24, y-.9), (c+.4, y-.85), (c+.52, y-.72)], .09, .07, .035)
    humedad(f, 1.35, L-.1, soil, service)
    libre = [h.bounds for h in surround]+[(c-1.05, 10.3, c+1.05, 12.3) for c in ovals]
    chorreras(f, T+.3, L-1, 12.18, 8, 1.0, libre)
    chorreras(f, 1.5, end-.3, 5.2, 6, .55, [b.bounds for b in block]+[(1.9, 1, 3.9, 4.4)])
    # Camera and blank plaque on this side of the corner.
    camara(f, 1.0, 3.95, 1)
    f.near.tube(CABLE, [f.at(u, y, e) for u, y, e in ((.05, 3.6, .2), (.2, 3.47, .12), (.42, 3.44, .1), (.64, 3.55, .1), (.8, 3.75, .14), (.86, 3.98, .2))], .018, 5)
    f.near.tube(CABLE, [f.at(u, y, e) for u, y, e in ((-.02, 3.5, .2), (.25, 3.28, .1), (.6, 3.26, .08), (.95, 3.4, .08), (1.2, 3.58, .08))], .018, 5)
    f.box(EQUIPO, 1.14, 1.28, 3.55, 3.72, .05, .13, f.near)
    f.panel(C('b9d3e0'), .2, .55, 2.55, 2.92, .05, .03, C('e8e8e4'))
    alero(f, (T, L-.03), 13.0, 1.0, 'oeste', 2.7)
    # Equipment on the balcony floor.
    for u in (.75, 7.9):
        f.box(EQUIPO, u, u+.9, 5.56, 6.5, .45, .85, f.near, True)
        plate(f, NEGRO, ovalo(u+.4, 6.28, .2, .2, 9), .85, .862, side=False)
        plate(f, NEGRO, ovalo(u+.4, 5.82, .2, .2, 9), .85, .862, side=False)
    return [(a-.33, b+.33) for a, b, _, sp, r in arches if sp+r+.3 > 4.8]


def unary_wall(L, T, top):
    """Side wall: the eave height, with the tower standing above it."""
    return Polygon([(0, -1.2), (L, -1.2), (L, top), (T, top), (T, 15.35), (0, 15.35)])


def frente_este(f, T, end):
    """East wall on Calle 5a Oeste. Written by distance s south of the north corner, so u = L - s."""
    L = f.width
    S = lambda s0, s1: (L-s1, L-s0)
    soil = suelo(f, True, L)
    upper = loggia(f, L-2.7, 'este')
    doors = [S(1.86, 2.98), S(6.2, 7.55), S(9.44, 10.5), S(15.0, 16.35), S(20.3, 21.65), S(25.4, 26.75), S(30.6, 31.95), S(35.6, 36.95)]
    arches, ciegos = [], []
    for s0, s1 in ((6.15, 8.03), (13.5, 15.45), (15.85, 17.8), (19.4, 21.3), (24.4, 26.3)):
        sill = max(1.79, soil(L-(s0+s1)/2)+(.98 if s1 < 18 else .62))
        crown = min(4.5 if s1 < 18 else 4.95, max(4.0, sill+1.9))
        if crown-sill < 1.2:
            ciegos.append((*S(s0, s1), soil(L-s1)+.3, crown))
            continue
        m, w = (s0+s1)/2, min(s1-s0, (crown-sill)*1.02)/2
        arches.append((*S(m-w, m+w), sill, crown-min(.9, w*1.1, (crown-sill)*.5), min(.9, w*1.1, (crown-sill)*.5)))
    win = (*S(1.83, 3.11), 2.49, 3.6)
    high = [(*S(5.9, 7.2), 11.0, 12.45, .65), (*S(9.2, 10.1), 11.8, 12.68, .42)]+[(*S(s-.5, s+.5), 11.2, 12.5, .5) for s in (29.6, 33.6, 37.6)]
    tall = [(*S(s-.5, s+.5), 10.05, 12.3, .5) for s in (12.6, 14.5, 16.4, 21.2, 23.2, 25.3)]
    sl = soil(L-41.65)+.05
    service = (*S(40.5, 41.5), sl, sl+2.3)
    slit = (*S(10.75, 11.05), 12.2, 12.9)
    paso = box(service[0]-.2, 0, service[1]+.2, service[3]+.3)
    rect = lambda h: box(h[0], h[2], h[1], h[3])
    holes = [rect(win), rect(service), rect(slit)]+[(vano(*a), .3) for a in arches]+[box(a, 5.6, b, 9.2) for a, b in doors]
    holes += [(vano(*h), .26) for h in high+tall]+[(upper, .3)]
    body = Polygon([(0, -1.2), (L, -1.2), (L, 15.35), (L-T, 15.35), (L-T, 14.45), (0, 14.45)])
    muro(f, CAL, body, holes)
    f.box(CAL, L-1.3, L, -1.2, 5.2, -.01, .05)
    sillares(f, L-1.3, L, .02, 5.1, .4, 1.1, (), .05, soil=soil)
    block = [box(a-.4, lo-.2, b+.4, sp+r+.4) for a, b, lo, sp, r in arches]+[box(a, lo, b, hi) for a, b, lo, hi in ciegos]
    sillares(f, 0, L-1.3, .02, 5.1, .4, 1.25, [box(win[0]-.25, 2.3, win[1]+.25, 4.1), *block, paso], color=SURCO2, w=.018, soil=soil)
    surround = [box(a-.7, 5.5, b+.7, 10.45) for a, b in doors]
    sillares(f, L-T, L, 5.7, 10.1, .4, 0, [surround[0], box(L-4.5, 9.4, L-.9, 10.5)])
    upholes = [vano(*h).buffer(.2) for h in high+tall]
    sillares(f, 0, L-T, 5.9, 13.6, .55, 1.6, surround+upholes+[rect(slit), paso], color=SURCO2, w=.016, soil=soil)
    sillares(f, L-T, L, 10.6, 15.4, .4, 1.0, [box(L-4.6, 10.4, L-.8, 15.2)], color=SURCO2, w=.016)
    a, b, lo, hi = win
    f.quad(OSCURO, a, b, lo, hi, -.22)
    for i in range(5):
        u = min(b-.06, max(a, a+(b-a)*i/4-.03))
        f.box(BLANCO, u, u+.06, lo, hi, -.22, -.17, f.near)
    reja(f, a, b, lo, hi, rosette=False)
    guardapolvo(f, a, b, hi+.02)
    repisa(f, a-.15, b+.15, 1.2)
    f.box(NEGRO, a-.1, a+.7, 1.68, 1.76, .0, .14, f.near)
    for y, h in ((.5, .32), (.9, .22)):
        f.box(EQUIPO, L-1.18, L-.92, y, y+h, .04, .16, f.near)
    for i, (a, b, lo, sp, r) in enumerate(arches):
        f.fill(OSCURO, a, b, lo, sp, r, -.3, n=16)
        reja_arco(f, a, b, lo, sp, r)
        f.box(CAL, a-.08, b+.08, lo-.1, lo, -.02, .17)
        if i < 3:
            repisa(f, a, b, lo-.1, 0, min(.42, lo-.33-soil((a+b)/2)))
        plate(f, CAL, vano(a-.3, b+.3, sp, sp, r+.28, 12).difference(vano(a-.2, b+.2, sp-.1, sp, r+.18, 12)), 0, .04, edge=JUNTA)
    for p in ciegos:
        panel_ciego(f, *p)
    for s in (4.25, 12.4, 18.6, 23.0, 28.2, 33.4, 38.4):
        f.box(CAL, L-s-.3, L-s+.3, max(-1, soil(L-s)-.3), 5.2, -.01, .06)
    for s, y in ((9.6, 3.95), (10.8, 3.95), (21.85, 4.35)):
        aire(f, L-s-.85, y)
    f.box(NEGRO, L-11.6, L-11.35, 4.5, 4.7, .05, .2, f.near, True)
    f.near.tube(GRIS, [f.at(L-s, y, .05) for s, y in ((1.5, 5.0), (4.0, 4.75), (8.3, 4.85), (11.2, 4.6), (12.9, 5.08), (18.5, 5.1), (23.3, 5.14))], .016, 3)
    f.near.tube(GRIS, [f.at(L-s, y, .04) for s, y in ((9.1, soil(L-9.1)), (9.1, 3.4), (9.3, 4.6))], .016, 3)
    a, b, lo, hi = service
    f.door(a, b, lo, hi, 0, .22, C('e3e0d6'), 1)
    f.box(C('b4b0a5'), a-.1, b+.1, lo-.6, lo+.02, -.22, .22, f.near, True)
    f.casing(CAL, a, b, lo, hi, w=.14, thick=.05, sill=False)
    for i, (a, b) in enumerate(doors):
        puerta(f, a, b, 5.6, 9.2, leaves=4 if b-a > 1.2 else 3)
        portada(f, a, b, 5.52, 9.2, 0, i in (1, 2, 6, 7))
        if b < L-end:
            antepecho(f, a-.08, b+.08, 5.56)
    remate(f, 0, L-end, end, service)
    for s in (5.0, 13.0, 18.5, 23.5, 28.5, 33.8):
        farol_globo(f, L-s, 9.0)
    biombo(f, L-8.95)
    for i, (a, b, lo, sp, r) in enumerate(high):
        if i == 1:
            f.fill(CAL, a, b, lo, sp, r, -.1, n=10)
            f.quad(PANO, a+.08, b-.08, lo+.06, lo+.45, -.09)
            f.window(a+.08, b-.08, lo+.06, lo+.45, reveal=.08, glass=PANO, frame=BLANCO, cols=2)
        else:
            puerta_arco(f, a, b, lo, sp, r, reveal=.26, rows=4, foot=0)
        f.box(CAL, a-.14, b+.14, lo-.1, lo, -.02, .12)
    for a, b, lo, sp, r in tall:
        puerta_arco(f, a, b, lo, sp, r, reveal=.26)
    a, b, lo, hi = slit
    f.quad(OSCURO, a, b, lo, hi, -.22)
    # Two iron balconies under the eave.
    for s0, s1 in ((11.45, 17.5), (20.05, 26.5)):
        a, b = S(s0, s1)
        f.box(CAL, a, b, 9.93, 10.05, 0, .72)
        f.box(CAL, a+.05, b-.05, 9.85, 9.93, 0, .66, f.near)
        n = round((b-a)/1.5)
        for i in range(n+1):
            voluta(f, a+.2+(b-a-.4)*i/n, .18, 9.86, .55, .32, f.near, False)
        for g in (sub(f, a+.03, .68, b-.03, .68), sub(f, a+.03, 0, a+.03, .68), sub(f, b-.03, .68, b-.03, 0)):
            baranda(g, 10.05, 1.0, scroll=False)
    f.near.tube(EQUIPO, [f.at(L-s, y, .05) for s, y in ((7.9, 10.75), (8.9, 10.6), (10.2, 10.85), (11.3, 10.7))], .02, 3)
    f.near.tube(EQUIPO, [f.at(L-8.75, y, .05) for y in (10.6, 13.5)], .025, 4)
    humedad(f, .1, L-1.35, soil, service)
    libre = [h.buffer(.2).bounds for h in upholes]+[(slit[0]-.2, 12, slit[1]+.2, 13)]
    chorreras(f, 1, L-T-.4, 13.68, 7, 1.1, libre)
    chorreras(f, L-end+.3, L-1.5, 5.2, 6, .55, [b.bounds for b in block]+[(win[0]-.3, 1, win[1]+.3, 4.4)])
    alero(f, (.03, L-T), 14.5, 1.1, 'este', 2.2)
    return [(a-.31, b+.31) for a, b, _, sp, r in arches if sp+r+.28 > 4.8]


def balcon_corrido(b, N, E, W, ends, free):
    """Wrap-around first-floor balcony with two rounded corners, its brackets and its railing."""
    part = scene.part('Balcon', 'Mid Balcon corrido')
    wall, (ee, ew) = b.shape, ends
    keep = Polygon([E.at(E.width-ee, 0, 9)[:2], E.at(E.width+12, 0, 9)[:2], W.at(-12, 0, 9)[:2], W.at(ew, 0, 9)[:2], W.at(ew, 0, -3)[:2], E.at(E.width-ee, 0, -3)[:2]])
    for lo, hi, g in ((5.24, 5.36, 1.24), (5.36, 5.5, 1.35)):
        slab = wall.buffer(g, quad_segs=5).intersection(keep).difference(wall)
        slab = max(polygons(slab), key=lambda s: s.area)
        b._top(C('d9d7cf') if hi == 5.5 else CAL, slab, b.floor+hi, part)
        b._under(CAL, slab, b.floor+lo, part)
        ring = list(orient(slab, 1).exterior.coords)
        for p, q in zip(ring, ring[1:]):
            if dist(p, q) > .01 and wall.distance(Point((p[0]+q[0])/2, (p[1]+q[1])/2)) > .05:
                part.face(CAL, (*p, b.floor+lo), (*q, b.floor+lo), (*q, b.floor+hi), (*p, b.floor+hi))
    # Long, low brackets: a square tip, then an S that runs back to the wall.
    foot = [(0, 5.25), (1.04, 5.25), (1.04, 5.1), (.9, 5.09), (.85, 5.06), (.74, 5.075), (.6, 5.05), (.46, 4.985), (.34, 4.91), (.2, 4.85), (0, 4.82)]
    for u in (1.15, 3.1, 4.88, 6.22, 17.8, 19.1, 21.1, 22.9):
        mensula(N, CAL, u, .28, foot, part)
    for g, sign, end, start, heads in ((E, -1, ee, 1.0, free[0]), (W, 1, ew, 1.1, free[1])):
        n = round((end-.35-start)/1.86)
        even = [start+(end-.35-start)*i/n for i in range(n+1)]
        place = lambda s: s if sign > 0 else g.width-s
        clear = lambda s: .9 < s < end-.16 and not any(p-.17 < place(s) < q+.17 for p, q in heads)
        # A bracket never stands in front of the moulding of an arched grille: it steps aside, and its neighbours even out.
        at = [min((s+.06*k for k in range(-20, 21) if clear(s+.06*k)), key=lambda v: abs(v-s)) for s in even]
        for i in range(1, n):
            m = (at[i-1]+at[i+1])/2
            if at[i] == even[i] and clear(m):
                at[i] = m
        for s in at:
            mensula(g, CAL, place(s), .28, foot, part)
    # The photos show no bracket on the corner itself: the wall pier rises to the slab behind a plain cap.
    for k in (0, N.width):
        for lo, hi, e in ((4.8, 4.87, .13), (4.87, 5.25, .09)):
            N.box(CAL, k-(e if not k else .62), k+(.62 if not k else e), lo, hi, -.62, e, part, True)
        p, m = N.at(k, 0)[:2], E if not k else W
        e = [N.n[i]+m.n[i] for i in (0, 1)]
        x, z, h = p[0]+.72*e[0]/hypot(*e), p[1]+.72*e[1]/hypot(*e), b.floor+5.5
        torno(b.near, CAL, (x, z, h), [(.24, 0), (.34, .5), (.28, .5)], 10)
        palma(b.near, x, z, h+.52, .95, 20)
    o = 1.29
    corner = lambda f, g, p: [(p[0]+o*(f.n[0]*cos(t)+g.n[0]*sin(t)), p[1]+o*(f.n[1]*cos(t)+g.n[1]*sin(t))) for t in [pi/2*i/5 for i in range(6)]]
    runs = [[E.at(E.width-ee+.03, 0, 0)[:2], E.at(E.width-ee+.03, 0, o)[:2], *corner(E, N, N.at(0, 0)[:2]), N.at(9.49, 0, o)[:2]],
            [N.at(14.1, 0, o)[:2], *corner(N, W, N.at(N.width, 0)[:2]), W.at(ew-.03, 0, o)[:2], W.at(ew-.03, 0, 0)[:2]]]
    for run in runs:
        for p, q in zip(run, run[1:]):
            baranda(Front(b.core, b.near, q, p, b.floor), 5.5)


def cubierta_interior(N, E, W, T, S):
    """Roofs between the wings: glazed court, tiled cross wing, service roofs and a white roof room."""
    part = scene.part('Cubiertas', 'Mid Patio cubierto')
    wn, L = N.width, W.width
    plano = lambda u, s, y: N.at(u, y, -s)
    def sheet(color, pts, n=(0, 0, 1)):
        out(part, color, [plano(*p) for p in pts], n)
    w0, w1 = 8.6, wn-8.6
    sheet(C('9c9a92'), [(w0, T-.2, 13.2), (w1, T-.2, 13.2), (w1, L, 13.2), (w0, L, 13.2)])
    # Inner wall heads under both eaves.
    for g, hi in ((sub(W, L, -8.9, T, -8.9, part), 13.62), (sub(E, E.width-T, -8.9, 0, -8.9, part), 14.95)):
        g.quad(CAL, 0, g.width, 13.1, hi)
    # Eight grey glazed panels over the court.
    for i in range(8):
        a, b = 6.3+i*.95, 6.3+(i+1)*.95-.06
        sheet(('Glass', '8d979a'), [(w0+.1, a, 14.9), (w1-.1, a, 14.05), (w1-.1, b, 14.05), (w0+.1, b, 14.9)])
        p, q = plano(w0+.1, b+.03, 14.95), plano(w1-.1, b+.03, 14.1)
        N.near.tube(GRIS, [p, q], .04, 4)
    for u, y in ((w0+.12, 14.88), (w1-.12, 14.03)):
        g = sub(N, u, -6.3, u, -13.9, part)
        g.quad(C('c9c7bf'), 0, g.width, 13.2, y)
    # Cross wing: white gable to the west with one small dark window, ridge across the building.
    g = sub(W, 16.2, -5.2, 22.8, -5.2, part)
    gable = Polygon([(0, 14.0), (6.6, 14.0), (6.6, 15.7), (3.3, 17.3), (0, 15.7)])
    hole = box(2.9, 15.6, 3.7, 16.4)
    muro(g, CAL, gable, [hole], reveal=.15)
    g.quad(OSCURO, 2.9, 3.7, 15.6, 16.4, -.15)
    k = sub(W, 22.8, -18.2, 16.2, -18.2, part)
    muro(k, CAL, Polygon([(0, 13.2), (6.6, 13.2), (6.6, 15.7), (3.3, 17.3), (0, 15.7)]))
    for s0, s1, flip in ((16.2, 19.5, -1), (22.8, 19.5, 1)):
        h = sub(W, s0, -5.2-13, s0, -5.2, part) if flip < 0 else sub(W, s0, -5.2, s0, -18.2, part)
        h.quad(CAL, 0, 13, 13.2, 15.7)
        h.leanto(TEJA2 if flip > 0 else TEJA, -.3, 13.3, 17.38, 15.5, -3.3, .45, .07, part)
    N.near.tube(('Ground', '7c3522', 'teja'), [W.at(19.5, 17.42, -4.9), W.at(19.5, 17.42, -18.5)], .1, 5)
    # Lower shed roofs and the roof room near the south end.
    r = sub(N, w1, -28.2, w0, -28.2, part)
    r.leanto(TEJA, 0, r.width, 14.9, 13.6, -4.6, .2, .07, part)
    room = (9.6, 14.2, 31.2, 36.4)
    u0, u1, s0, s1 = room
    faces = [sub(N, u0, -s0, u1, -s0, part), sub(N, u1, -s1, u0, -s1, part), sub(N, u0, -s1, u0, -s0, part), sub(N, u1, -s0, u1, -s1, part)]
    for i, g in enumerate(faces):
        n = 2 if i < 2 else 3
        hs = [box(g.width*(j+.5)/n-.45, 14.5, g.width*(j+.5)/n+.45, 15.5) for j in range(n)]
        muro(g, CAL, box(0, 13.2, g.width, 16.3), hs, reveal=.12)
        for h in hs:
            a, lo, b, hi = h.bounds
            g.window(a, b, lo, hi, reveal=.12, glass=PANO, frame=BLANCO, sill=CAL)
    N.box(SOMBRA, u0-.25, u1+.25, 16.3, 16.45, -s1-.25, -s0+.25, part, True)
    for u, s in ((10.2, 24.6), (11.6, 24.6), (13.0, 24.6), (10.6, 39), (12.2, 39)):
        N.box(EQUIPO, u, u+.95, 13.3, 14.1, -s-.4, -s, N.near, True)
        plate(N, ('Metal', '4d5355'), ovalo(u+.4, 13.7, .28, .28, 9), -s, -s+.012, side=False)
    torno(part, ('Metal', '33373a'), plano(13.6, 39.6, 13.2), [(.75, 0), (.78, 1.3), (.45, 1.55), (0, 1.58)], 10)


def muro_sur(b, f, tw, te, yw, ye):
    """Blind party wall to the south, closed up to both gables and the middle roof."""
    L = f.width
    top = [(0, 13.45), (4.5, tw-.04), (8.9, 13.5), (8.9, 13.9), (L-8.9, 13.9), (L-8.9, 14.85), (L-4.5, te-.04), (L, 14.85)]
    muro(f, CAL, Polygon([(0, -1.2), (L, -1.2)]+top[::-1]))
    for (u, y), (v, w) in ((top[0], top[1]), (top[1], top[2]), (top[5], top[6]), (top[6], top[7])):
        cinta(f, TEJA2, [(u, y+.07), (v, w+.07)], .16, .07)


def palacio():
    """Palacio de las Garzas. One white block with two towers, three streets and a south party wall."""
    b = Building(scene, 'w301268776', 'Palacio de las Garzas', [5.5, 4.8, 2.7], CAL)
    b.near.name = 'Near Detalle Palacio de las Garzas · w301268776'
    ne, nw, sw, se = (-1577.83, 1770.19), (-1601.81, 1768.29), (-1605.196, 1810.31), (-1581.216, 1812.20)
    b.floor = scene.walk_y(-1589.9, 1767.9)+.03
    mapped = b.shape
    b.shape = orient(Polygon([ne, nw, sw, se]), 1)
    def make(p, q, name):
        f = Front(b.core, b.near, q, p, b.floor)
        f.mid = scene.part('Molduras', 'Mid Molduras '+name)
        return f

    # Left to right as seen from each side.
    N, W, E, S = make(ne, nw, 'norte'), make(nw, sw, 'oeste'), make(se, ne, 'este'), make(sw, se, 'sur')
    T, D = 6.18, 5.6
    frente_norte(N, T)
    # The balcony stops at a free pier where the climbing sidewalk still leaves head room under the slab.
    free = lambda f, u: 5.24-suelo(f, False, 0)(u)
    le = max(s/10 for s in range(50, 400) if free(E, E.width-s/10) > 2.2)
    lw = max(s/10 for s in range(50, 400) if free(W, s/10) > 2.2)
    ends = min(23.6, le), min(26.0, lw)
    heads_w = frente_oeste(W, D, ends[1])
    heads_e = frente_este(E, D, ends[0])
    torre('noreste', (N, (0, T)), (E, (0, D)), (E.width-D, E.width), True)
    torre('noroeste', (N, (N.width-T, N.width)), (W, (0, D)), (0, D), False)
    balcon_corrido(b, N, E, W, ends, (heads_e, heads_w))
    tw = tejado(W, 'oeste', D, W.width, 13.02, 1.0, .47, 4.5, TEJA, None)
    te = tejado_este(E, D)
    cubierta_interior(N, E, W, D, S)
    muro_sur(b, S, tw, te, 13.02, 14.52)
    # Sidewalk under the balcony, between the mapped outline and the wall.
    strip = scene.part('Aceras', 'Mid Acera bajo el balcon')
    scene.sheet(strip, ACERA, mapped.buffer(.02).difference(b.shape), scene.walk_y)


def tejado_este(E, D):
    """East wing roof, a little higher than the west one."""
    return tejado(E, 'este', 0, E.width-D, 14.52, 1.1, .38, 4.5, TEJA, None)


def repartir():
    """Split the middle parts: broad faces stay in the distant silhouette, small ones go into height bands."""
    for part in [p for p in scene.parts if p.name.startswith('Mid ')]:
        name, faces, part.faces = part.name[4:], part.faces, []
        broad, bands = [], {}
        for face in faces:
            pts = face[1]
            low, high = [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]
            size = sorted((hypot(high[0]-low[0], high[1]-low[1]), high[2]-low[2]))
            plan = (high[0]-low[0])*(high[1]-low[1])
            if size[0]*size[1] > .7 or plan > 1.2:
                broad.append(face)
            else:
                bands.setdefault(int((high[2]-4)/.5), []).append(face)
        part.name, part.faces = name, broad
        for k in sorted(bands):
            scene.part(part.collection, f'Mid {name} tramo {k}').faces = bands[k]


def sombrear():
    """Plaster that looks down is one tone darker, so slabs and mouldings read on a white building in shade."""
    pale = {CAL: SOFITO, SOMBRA: SOFITO, C('d9d7cf'): SOFITO}
    for part in scene.parts:
        part.faces = [(pale[c], p, uv) if c in pale and newell(list(p))[2] < -.5 else (c, p, uv) for c, p, uv in part.faces]


palacio()
sombrear()
repartir()
scene.build('Presidential palace with arcade, portico, towers, loggias and wrap-around balcony read from open photos; south end, party wall and court roofs inferred', 190000, 9000, 18)
