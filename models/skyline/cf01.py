# SPDX-License-Identifier: GPL-3.0-or-later
"""San Felipe · Calle 7a Oeste y Avenida Central.

Mapped: the ten outlines, storey counts and names come from OpenStreetMap. The
terrain is the map grade. It falls about three metres from Avenida Central to
Avenida A, so bases run below the lowest sidewalk and each door meets its own
stretch of sidewalk.
Observed: street fronts are read by eye from open Mapillary captures of 2015,
2020, 2024 and 2026, and the newest usable state wins. Storey heights, depths
and colours are estimates from those captures.
The roof of Casa Dawson is a front range with its ridge along Av. Central and two
lower rear wings round a patio that is open to the sky. The gable and the stepped
wall behind it are observed in 2015 and 2026. OpenStreetMap also draws a small inner
court, about 7 by 5.5 metres, just north of that patio. It is not modelled: the rear
slope of the front range covers it.
Inferred: patio and courtyard walls with their door steps, the tiled courtyard gallery
of Casa Washington, most rear roof slopes, the upper doors
behind the deep balconies of Casa Galo Martinez and Casa Cattan, and the door
rhythm of Casa Washington after its restoration.
Signs are blank panels. Lamp posts, hydrants and the playground fence stand on
the sidewalk and belong to the floor scene.

The wall, roof and balcony tools are adapted from cf02.py (GPL-3.0-or-later).
"""
from math import cos, dist, hypot, pi, sin, sqrt
from pathlib import Path
from random import Random
import sys

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, blend, polygons, shift
from casco_kit import DARK, IRON, WHITE, WOOD, Building, Front, arc, shade

scene = Scene(__file__, 1598)
rng, lluvia = Random(1598), Random(41)
FONDO = .46          # depth of the composed front skin over the plain core
NEGRO, HUECO = ('Concrete', '1f2022'), ('Glass', '161b1d')
TEJAS = ('Ground', 'a9593c', 'teja')


def hx(code, finish=None):
    return ('Ground', code, finish) if finish else ('Concrete', code)


def tono(c, f):
    return (c[0], shade(c[1], f), *c[2:])


class Muro(Front):
    """Casco front that remembers its openings until the wall is closed."""
    def listo(self, casa, i):
        self.casa, self.i, self.vanos = casa, i, []
        return self

    def acera(self, u, d=.5):
        x, z, _ = self.at(u, 0, d)
        return scene.walk_y(x, z)-self.floor

    def pie(self, a, b, alza=.05):
        return max(self.acera(a), self.acera(b))+alza

    def abrir(self, u0, u1, y0, spring, rise=0, margen=0, lejos=True):
        self.vanos.append((u0, u1, y0, spring, rise, margen))
        if lejos:
            # Dark field on the core. Only the distant meshes show it.
            self.quad(('Glass', '2a3134'), u0, u1, y0, spring+rise*.7, -FONDO+.012, self.casa.core)

    def puerta(self, c, w, spring, rise=0, y0=None, hoja=WOOD, estilo='panel', hojas=2, transom=0, hueco=.3,
               marco=None, mw=.16, mt=.05, clave=False, hood=None, luz=DARK, fan=IRON, rays=5, abierta=None,
               umbral=('Concrete', '8b877f'), alza=.05, n=10):
        a, b, calle = c-w/2, c+w/2, y0 is None
        if calle:
            y0 = self.pie(a, b, alza)
        self.abrir(a, b, y0, spring, rise, mw if marco else 0)
        if abierta is None:
            self.door(a, b, y0, spring, 0, hueco, hoja, hojas, estilo, transom, luz)
        else:
            m = (a+b)/2
            self.quad(HUECO, a, b, y0, spring, -hueco)
            if transom:
                self.quad(luz, a, b, spring-transom, spring, -hueco+.02)
                self.box(hoja, a, b, spring-transom-.05, spring-transom+.03, -hueco, -hueco+.07, self.near)
                for k in range(1, 4):
                    u = a+(b-a)*k/4
                    self.box(hoja, u-.018, u+.018, spring-transom, spring, -hueco, -hueco+.06, self.near)
            p, q = (m, b) if abierta == 0 else (a, m)
            self.door(p, q, y0, spring-transom, 0, hueco, hoja, 1, estilo, 0, luz)
            u = a if abierta == 0 else b-.05
            self.box(hoja, u, u+.05, y0+.02, spring-transom-.05, -hueco, -hueco+w/2*.9, self.near, True)
        if rise:
            self.fill(luz, a, b, spring, spring, rise, -hueco, n=n)
            self.fanlight(a, b, spring, rise, -hueco+.05, fan, rays)
            c0, r = (a+b)/2, (b-a)/2
            medio = [(c0-r*.55*cos(pi*i/8), spring+rise*.55*sin(pi*i/8)) for i in range(9)]
            cinta(self, fan, medio, .022, -hueco+.055)
        if marco:
            bajo = min(self.acera(a-mw), self.acera(b+mw))-.1 if calle else y0
            self.casing(marco, a, b, bajo, spring, 0, mw, mt, rise, clave, not calle and hood is not None, hood, n)
        if calle and umbral:
            lo, d = min(self.acera(a), self.acera(b))-.15, .04
            alto = y0-min(self.acera(a), self.acera(b))
            self.box(umbral, a-.04, b+.04, lo, y0, -hueco, d, self.near)
            if alto > .2:
                self.box(umbral, a-.08, b+.08, lo, y0-.16, 0, .34, self.near)
            if alto > .38:
                self.box(umbral, a-.12, b+.12, lo, y0-.32, 0, .64, self.near)
        return a, b, y0

    def cerrar(self, color, y1, u0=0, u1=None, y0=None, hueco=.3, jamba=None, tope=True):
        u1 = self.width if u1 is None else u1
        y0 = self.casa.base if y0 is None else y0
        holes = [v[:5] for v in self.vanos if v[0] >= u0-.01 and v[1] <= u1+.01 and v[2] >= y0-.01 and v[3]+v[4] <= y1+.01]
        self.arcade(color, u0, u1, y0, y1, holes, 0, hueco, jamba, n=10)
        if tope:
            self.casa.tope[self.i] = y1

    def libres(self, u0, u1, y0, y1, extra=0):
        """Wall intervals that no opening or surround interrupts."""
        cortes = sorted((v[0]-v[5]-extra, v[1]+v[5]+extra) for v in self.vanos if v[2]-.05 < y1 and v[3]+v[4]+v[5] > y0+.02)
        u, out = u0, []
        for a, b in cortes+[(u1, u1)]:
            if min(a, u1)-u > .03:
                out.append((u, min(a, u1)))
            u = max(u, b)
        return out

    def zocalo(self, color, y1, y0=None, u0=0, u1=None, grueso=.016, part=None):
        """Painted or raised base. Rows split at openings, so no strip stays bare above or below one."""
        y0, u1 = self.casa.base if y0 is None else y0, self.width if u1 is None else u1
        cerca = [v for v in self.vanos if v[1] > u0 and v[0] < u1]
        filas = sorted({y0, y1, *[y for v in cerca for y in (v[2], v[3]+v[4]+v[5]) if y0+.03 < y < y1-.03]})
        filas = [y for i, y in enumerate(filas) if i == 0 or y-filas[i-1] > .03 or y == y1]
        for lo, hi in zip(filas, filas[1:]):
            for a, b in self.libres(u0, u1, lo+.06, hi-.03):
                self.box(color, a, b, lo, hi, -.01, grueso, part)

    def juntas(self, color, y0, y1, h=.45, largo=0, u0=0, u1=None, ancho=.022, d=.012):
        """Scored ashlar joints that stop at every opening."""
        u1 = self.width if u1 is None else u1
        n = max(1, round((y1-y0)/h))
        for i in range(n):
            y = y0+(y1-y0)*i/n
            for a, b in self.libres(u0, u1, y-.02, y+.02):
                self.quad(color, a, b, y-ancho/2, y+ancho/2, d, self.near)
            if largo:
                lo, hi = y, y0+(y1-y0)*(i+1)/n
                u = u0+largo*(.5 if i % 2 else 1)
                while u < u1-.1:
                    if any(a+.05 < u < b-.05 for a, b in self.libres(u0, u1, lo, hi)):
                        self.quad(color, u-ancho/2, u+ancho/2, lo, hi, d, self.near)
                    u += largo

    def chorro(self, u, y, largo, ancho, color, d=.006):
        """One rain mark: uneven width, blunt foot."""
        n, izq, der = 4, [], []
        for k in range(n+1):
            t = k/n
            w, m = ancho*lluvia.uniform(.32, .6)*(1-.35*t), ancho*lluvia.uniform(-.15, .15)*t
            izq.append((max(.01, u+m-w), y-largo*t+(ancho*lluvia.uniform(-.25, .25) if k == n else 0)))
            der.append((min(self.width-.01, u+m+w), y-largo*t+(ancho*lluvia.uniform(-.25, .25) if k == n else 0)))
        pie_ = ((izq[-1][0]+der[-1][0])/2, y-largo-ancho*.3)
        self.near.face(color, *[self.at(*p, d) for p in [*izq, pie_, *der[::-1]][::-1]])

    def mancha(self, u, y, alto, ancho, color, d=.006, fuerza=.5, pared=None):
        """A few faint marks in the wall paint, each with its own length and width."""
        tinte = (color[0], blend((pared or self.casa.wall)[1], color[1], fuerza*.3))
        n = max(2, round(ancho/.34))
        for k in range(n):
            self.chorro(u-ancho/2+ancho*(k+lluvia.uniform(.15, .85))/n, y, alto*lluvia.choice((.3, .45, .6, 1))*lluvia.uniform(.8, 1),
                        lluvia.uniform(.05, .15), tinte, d+.0006*k)

    def humedad(self, wall, u0, u1, r, height, d=0, tint=.93):
        """Rising damp that runs on below the sidewalk line, so no clean strip shows at the foot."""
        self.damp(wall, u0, u1, r, height+.3, d, lambda u: self.acera(u)-.3, tint)

    def perfil(self, color, u0, u1, pts, part=None):
        """Bracket: a (d, y) outline extruded from u0 to u1."""
        part = part or self.near
        a, b = [self.at(u0, y, d) for d, y in pts], [self.at(u1, y, d) for d, y in pts]
        part.face(color, *a)
        part.face(color, *b[::-1])
        for i in range(len(pts)):
            part.face(color, a[i-1], b[i-1], b[i], a[i])

    def fleje(self, color, u, pts, ancho=.03):
        """Flat iron bent in the plane across the wall. pts are (d, y)."""
        for p, q in zip(pts, pts[1:]):
            L = dist(p, q) or 1
            n = (-(q[1]-p[1])/L*ancho/2, (q[0]-p[0])/L*ancho/2)
            self.near.face(color, *[self.at(u, y, d) for d, y in ((p[0]-n[0], p[1]-n[1]), (p[0]+n[0], p[1]+n[1]), (q[0]+n[0], q[1]+n[1]), (q[0]-n[0], q[1]-n[1]))])
            self.near.face(color, self.at(u-.016, p[1], p[0]), self.at(u+.016, p[1], p[0]), self.at(u+.016, q[1], q[0]), self.at(u-.016, q[1], q[0]))


class Tira(Muro):
    """Front bent along an outline, for railings that turn corners."""
    def __init__(self, casa, line, part=None):
        pts = list(line.coords)
        self.casa, self.floor, self.vanos = casa, casa.floor, []
        self.part, self.near = part or casa.near, casa.near
        self.cortes = [0]
        for p, q in zip(pts, pts[1:]):
            self.cortes.append(self.cortes[-1]+dist(p, q))
        self.pts, self.width = pts, self.cortes[-1]
        self.ejes = [axis(p, q) for p, q in zip(pts, pts[1:])]

    def at(self, u, y, d=0):
        k = 0
        while k < len(self.ejes)-1 and u > self.cortes[k+1]+1e-9:
            k += 1
        a, s = self.ejes[k], u-self.cortes[k]
        x, z = shift(self.pts[k], a, s)
        return x-a[1]*d, z+a[0]*d, self.floor+y

    def box(self, color, u0, u1, y0, y1, d0, d1, part=None, back=False):
        stops = [u0]+[c for c in self.cortes if u0+.01 < c < u1-.01]+[u1]
        for a, b in zip(stops, stops[1:]):
            super().box(color, a+(1e-6 if a != u0 else 0), b, y0, y1, d0, d1, part, back)


def cinta(f, color, pts, ancho, d, part=None):
    """Flat ribbon through (u, y) points in front of a wall."""
    for p, q in zip(pts, pts[1:]):
        L = dist(p, q)
        if L < 1e-4:
            continue
        n = -(q[1]-p[1])/L*ancho/2, (q[0]-p[0])/L*ancho/2
        (part or f.near).face(color, *[f.at(u, y, d) for u, y in
                                       ((p[0]+n[0], p[1]+n[1]), (p[0]-n[0], p[1]-n[1]), (q[0]-n[0], q[1]-n[1]), (q[0]+n[0], q[1]+n[1]))][::-1])


class Casa(Building):
    """Mapped outline with a plain core, composed fronts in front of it and free roofs."""
    def __init__(self, ref, name, alto, pared, cero, quita=(), sink=.7):
        dato = scene.data[ref]
        scene.data[ref] = dict(dato, points=[p for p in dato['points'] if tuple(p) not in quita])
        super().__init__(scene, ref, name, [alto], pared, sink=sink)
        scene.data[ref] = dato
        self.muro = scene.part('Edificios', f'Near Muros {name} · {ref}')
        f = self.edges[cero[0]]
        x, z, _ = f.at(f.width*cero[1], 0, .5)
        nuevo = scene.walk_y(x, z)
        self.base += self.floor-nuevo
        self.floor, self.vistos, self.tope = nuevo, set(), {}
        for i, f in enumerate(self.edges):
            f.__class__, f.part, f.floor = Muro, self.muro, nuevo
            f.listo(self, i)
        # Shared walls step back a hair, so two houses never fight for one plane.
        otros = union_all([g for r, g in scene.footprints.items() if r != ref and g.distance(self.shape) < 3])
        self.nucleo = max(polygons(self.shape.difference(otros.buffer(.045, join_style='mitre'))), key=lambda g: g.area)
        for f in self.edges:
            linea = LineString([f.at(0, 0)[:2], f.at(f.width, 0)[:2]])
            if linea.intersection(otros.buffer(.1)).length > .5*f.width:
                f.p = f.at(0, 0, -.045)[:2]

    def cara(self, i):
        self.vistos.add(i)
        return self.front(i)

    def zona(self, f, *pts):
        """Plan polygon from (u, d) pairs on a front."""
        return Polygon([f.at(u, 0, d)[:2] for u, d in pts])

    def ala(self, f, u0, u1, d0, d1):
        """Wing of the outline behind a front, from depth d0 to d1."""
        return max(polygons(self.shape.intersection(self.zona(f, (u0, -d0), (u1, -d0), (u1, -d1), (u0, -d1)))), key=lambda g: g.area)

    def prisma(self, part, color, shape, y0, y1, arriba=None, abajo=True):
        for poly in polygons(shape):
            poly = orient(poly.simplify(.004), 1)
            self._top(arriba or color, poly, self.floor+y1, part)
            if abajo:
                self._under(color, poly, self.floor+y0, part)
            for ring in [poly.exterior, *poly.interiors]:
                c = list(ring.coords)
                for a, b in zip(c, c[1:]):
                    part.face(color, (*a, self.floor+y0), (*b, self.floor+y0), (*b, self.floor+y1), (*a, self.floor+y1))

    def cuerpo(self, y1, shape=None, y0=None, tapa=None, color=None, lados=None):
        """Plain core. It steps back behind each composed front and closes the skin's ends."""
        y0 = self.base if y0 is None else y0
        shape = (shape or self.shape).intersection(self.nucleo)
        franjas = [self.zona(self.edges[i], (-.01, .5), (self.edges[i].width+.01, .5), (self.edges[i].width+.01, -FONDO), (-.01, -FONDO)) for i in self.vistos]
        solido = shape.difference(union_all(franjas)) if franjas else shape
        for poly in polygons(solido):
            if poly.area < .2:
                continue
            poly = orient(poly, 1)
            c = list(poly.exterior.coords)
            for a, b in zip(c, c[1:]):
                if dist(a, b) < .02:
                    continue
                tinte = color or self.wall
                for i, otro in (lados or {}).items():
                    f = self.edges[i]
                    linea = LineString([f.at(0, 0)[:2], f.at(f.width, 0)[:2]])
                    if linea.buffer(FONDO+.03).covers(LineString([a, b])) and abs((b[0]-a[0])*f.a[1]-(b[1]-a[1])*f.a[0]) < .15*dist(a, b):
                        tinte = otro
                self.core.face(tinte, (*a, self.floor+y0), (*b, self.floor+y0), (*b, self.floor+y1), (*a, self.floor+y1))
            if tapa:
                self._top(tapa, poly, self.floor+y1, self.core)
        n = len(self.edges)
        for i in self.vistos:
            f = self.edges[i]
            for u, vecino in ((0, (i+1) % n), (f.width, (i-1) % n)):
                x, z = f.at(u, 0)[:2]
                if vecino in self.vistos or not shape.buffer(.05).contains(Point(x, z)):
                    continue
                alto = self.tope.get(i, y1)
                pts = [f.at(u, y0, -FONDO), f.at(u, y0, 0), f.at(u, alto, 0), f.at(u, alto, -FONDO)]
                self.muro.face((lados or {}).get(vecino, color or self.wall), *(pts if u == 0 else pts[::-1]))

    # Balconies -------------------------------------------------------------
    def vuelo(self, tramos, fondo, radio=0):
        """Plan of a balcony along (edge, u0, u1) runs. Runs that reach a shared corner join there."""
        piezas = []
        for i, u0, u1 in tramos:
            f = self.edges[i]
            a = u0-fondo if u0 < .01 and len(tramos) > 1 else u0
            b = u1+fondo if u1 > f.width-.01 and len(tramos) > 1 else u1
            piezas.append(self.zona(f, (a, -.001), (b, -.001), (b, fondo), (a, fondo)))
        todo = union_all(piezas)
        if radio:
            macizo = union_all([todo, self.shape.buffer(.002, join_style='mitre')])
            todo = macizo.buffer(-radio, quad_segs=5).buffer(radio, quad_segs=5).intersection(todo.buffer(.02))
        return max(polygons(todo.difference(self.shape)), key=lambda g: g.area)

    def borde(self, plan, dentro=.07):
        """Railing path along the open edge of a balcony plan, left to right."""
        anillo = plan.buffer(-dentro, join_style='mitre')
        linea = anillo.exterior.difference(self.shape.buffer(dentro+.03, join_style='mitre'))
        from shapely import line_merge
        linea = max(get_parts(line_merge(linea)), key=lambda g: g.length).simplify(.006)
        p, a = linea.interpolate(linea.length/2), None
        q = linea.interpolate(linea.length/2+.05)
        a = axis(p.coords[0], q.coords[0])
        fuera = Point(p.x-a[1]*.3, p.y+a[0]*.3)
        if fuera.distance(self.shape) < p.distance(self.shape):
            linea = LineString(list(linea.coords)[::-1])
        return Tira(self, linea)

    # Roofs -----------------------------------------------------------------
    def cubierta(self, color, shape, aguas, over=.4, cap=None, soffit=None, fascia=None, gable=None, pared=None, grueso=.1, orilla=.1, lados=None, tras=None):
        """Roof as the lowest of several planes, adapted from Building.pitched.

        aguas are (front, height at the wall line, slope, overhang). Different
        heights move the ridge. Gable walls close from the wall head upward.
        tras is a taller neighbouring volume: the roof stops at its wall, with no overhang or fascia there.
        """
        planos = []
        outer = shape.buffer(orilla, join_style='mitre')
        for f, y, s, vuela in aguas:
            px, pz, _ = f.at(0, 0)
            us = [(x-px)*f.a[0]+(z-pz)*f.a[1] for x, z in shape.exterior.coords]
            a, b = min(us), max(us)
            planos.append((-f.n[0]*s, -f.n[1]*s, self.floor+y+s*(px*f.n[0]+pz*f.n[1]), f, s))
            if vuela:
                ext = vuela if len(aguas) > 1 else .1
                outer = union_all([outer, self.zona(f, (a-orilla, -.05), (b+orilla, -.05), (b+orilla, vuela), (a-orilla, vuela))])
                for g, _, _, otro in aguas:
                    if g is not f and otro and abs(f.n[0]*g.n[0]+f.n[1]*g.n[1]) < .5:
                        outer = union_all([outer, self.zona(f, (a-ext, 0), (b+ext, 0), (b+ext, vuela), (a-ext, vuela)).intersection(
                            self.zona(g, (-99, -.1), (199, -.1), (199, otro), (-99, otro)))])
        otros = [s for r, s in scene.footprints.items() if r != self.ref and s.distance(shape) < 3]
        if otros:
            outer = outer.difference(union_all(otros).buffer(-.02)).union(shape).buffer(0)
        if tras:
            outer = outer.difference(tras)
        outer = Polygon(max(polygons(outer), key=lambda g: g.area).exterior)
        h = lambda k, x, z: planos[k][0]*x+planos[k][1]*z+planos[k][2]
        zonas, big = [], 400
        for k, (gx, gz, c, *_) in enumerate(planos):
            zona = outer
            for m, (ex, ez, e, *_) in enumerate(planos):
                if m == k or zona.is_empty:
                    continue
                g, lim = (gx-ex, gz-ez), e-c
                size = hypot(*g)
                if size < 1e-9:
                    if lim < 0 or lim == 0 and m < k:
                        zona = Polygon()
                    continue
                g, lim = (g[0]/size, g[1]/size), lim/size
                o, t = (g[0]*lim, g[1]*lim), (-g[1], g[0])
                # Work near the building so the cutting square stays precise.
                cx, cz = shape.centroid.coords[0]
                s = (cx-o[0])*t[0]+(cz-o[1])*t[1]
                o = (o[0]+t[0]*s, o[1]+t[1]*s)
                zona = zona.intersection(Polygon([(o[0]+t[0]*i*big-g[0]*j*big, o[1]+t[1]*i*big-g[1]*j*big) for i, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))]))
            zonas.append(zona)
        under = soffit or ('Concrete', shade(color[1], .5))
        for k, zona in enumerate(zonas):
            f, s = planos[k][3:]
            px, pz, _ = f.at(0, 0)
            largo = hypot(1, s)
            for poly in polygons(zona):
                for tri in get_parts(constrained_delaunay_triangles(poly)):
                    p, q, r = tri.exterior.coords[:3]
                    cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                    if abs(cross) < 1e-3:
                        continue
                    pts = (p, q, r) if cross > 0 else (p, r, q)
                    self.core.face(color, *[(x, z, h(k, x, z)) for x, z in pts],
                                   uv=[((x-px)*f.a[0]+(z-pz)*f.a[1], -((x-px)*f.n[0]+(z-pz)*f.n[1])*largo) for x, z in pts])
                edge = orient(poly, 1).exterior.coords
                for a, b in zip(edge, edge[1:]):
                    m = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
                    if dist(a, b) > .05 and outer.exterior.distance(m) < 1e-4 and not (tras and tras.distance(m) < .02):
                        self.core.face(fascia or under, (*a, h(k, *a)-grueso), (*b, h(k, *b)-grueso), (*b, h(k, *b)), (*a, h(k, *a)))
            for poly in polygons(zona.difference(shape.buffer(-.05))):
                for tri in get_parts(constrained_delaunay_triangles(poly)):
                    p, q, r = tri.exterior.coords[:3]
                    cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                    if abs(cross) < 1e-3:
                        continue
                    pts = (p, r, q) if cross > 0 else (p, q, r)
                    self.core.face(under, *[(x, z, h(k, x, z)-grueso) for x, z in pts])
        # Walls between the wall head and the roof.
        ring = list(orient(max(polygons(shape.intersection(self.nucleo)), key=lambda g: g.area), 1).exterior.coords)
        for p, q in zip(ring, ring[1:]):
            linea, lleva, tinte = LineString([p, q]), None, gable or self.wall
            if tras and linea.within(tras.buffer(.06)):
                # The taller volume closes this side with its own wall.
                continue
            for i in range(len(self.edges)):
                f = self.edges[i]
                if LineString([f.at(0, 0)[:2], f.at(f.width, 0)[:2]]).buffer(.08).covers(linea):
                    lleva, tinte = self.tope.get(i), (lados or {}).get(i, tinte)
            desde = self.floor+(pared if lleva is None else lleva)
            for k, zona in enumerate(zonas):
                for parte in get_parts(linea.intersection(zona.buffer(1e-6))):
                    if parte.geom_type != 'LineString' or parte.length < .05:
                        continue
                    a, b = parte.coords[0], parte.coords[-1]
                    if (b[0]-a[0])*(q[0]-p[0])+(b[1]-a[1])*(q[1]-p[1]) < 0:
                        a, b = b, a
                    ya, yb = h(k, *a)-.02, h(k, *b)-.02
                    if max(ya, yb)-desde < .05:
                        continue
                    pts = [(*a, desde), (*b, desde), (*b, max(desde, yb)), (*a, max(desde, ya))]
                    pts = [v for i, v in enumerate(pts) if dist(v, pts[i-1]) > 1e-3]
                    if len(pts) > 2:
                        self.core.face(tinte, *pts)
        cap = cap or ('Concrete', shade(color[1], .86))
        for k in range(len(planos)):
            for m in range(k+1, len(planos)):
                if zonas[k].is_empty or zonas[m].is_empty:
                    continue
                for linea in get_parts(zonas[k].boundary.intersection(zonas[m].boundary.buffer(1e-4))):
                    if linea.geom_type == 'LineString' and linea.length > .4:
                        a, b = linea.coords[0], linea.coords[-1]
                        t = axis(a, b)
                        for lado in (1, -1):
                            s = (-t[1]*.13*lado, t[0]*.13*lado)
                            pts = [(*a, h(k, *a)+.08), (*b, h(k, *b)+.08), (b[0]+s[0], b[1]+s[1], h(k, *b)-.01), (a[0]+s[0], a[1]+s[1], h(k, *a)-.01)]
                            self.near.face(cap, *(pts if lado > 0 else pts[::-1]))
        return lambda x, z: min(h(k, x, z) for k in range(len(planos)))-self.floor

    def parapeto(self, color, y0, y1, grueso=.22, coping=None, edges=None):
        """Upstand round the roof, inside face included."""
        inner = self.shape.buffer(-grueso, join_style='mitre')
        anillo = self.shape.difference(inner)
        part = self.core
        for poly in polygons(anillo):
            self._top(coping or color, poly, self.floor+y1, part)
            for ring, signo in ((poly.exterior, 1), *[(r, -1) for r in poly.interiors]):
                c = list(ring.coords)
                if (ring.is_ccw) != (signo > 0):
                    c = c[::-1]
                for a, b in zip(c, c[1:]):
                    part.face(color, (*a, self.floor+y0), (*b, self.floor+y0), (*b, self.floor+y1), (*a, self.floor+y1))

    # Roof furniture ---------------------------------------------------------
    def tanque(self, f, u, d, y, r=.55, alto=1.25, color=('Metal', '2f3a42'), part=None):
        x, z, h = f.at(u, y, -d)
        self.near.post(('Metal', '7d8081'), (x, z), (x, z), h-.1, h+.35, r*.9, r*.9, 8)
        (part or self.near).post(color, (x, z), (x, z), h+.35, h+.35+alto, r, r, 12)
        self.near.post(color, (x, z), (x, z), h+.35+alto, h+.55+alto, r, r*.3, 12)

    def equipo(self, f, u, d, y, w=.95, p=.7, alto=.8):
        x, z, h = f.at(u, y, -d)
        self.near.bar(('Metal', 'c3c5c0'), (x, z), f.a, w, p, h+.08, h+.08+alto)
        self.near.bar(('Metal', '4d5355'), (x, z), f.a, w*.55, p+.02, h+.2, h+alto-.04)


def pasamanos(g, color, y, h, d=0, grueso=.04, bajo=.07, u0=0, u1=None):
    u1 = g.width if u1 is None else u1
    g.box(color, u0, u1, y+h-grueso, y+h, d-grueso/2, d+grueso/2, g.near, True)
    g.box(color, u0, u1, y+bajo, y+bajo+.025, d-.012, d+.012, g.near, True)


def reparto(a, b, paso):
    n = max(1, round((b-a)/paso))
    return [a+(b-a)*i/n for i in range(n+1)]


def canes(f, u0, u1, y, pend, fondo, color, paso=.55, w=.09, h=.13, d0=0):
    """Rafters under an eave that falls outward."""
    for u in reparto(u0+w/2, u1-w/2, paso):
        pts = [(d0, y-d0*pend), (d0, y-d0*pend-h), (fondo, y-fondo*pend-h), (fondo, y-fondo*pend)]
        f.perfil(color, u-w/2, u+w/2, pts)


def maceta(f, u, y, d, color=('Concrete', '9a5b3c'), hojas=('4d7a33', '6b9440', '3c6230'), alto=.5, r=.14):
    x, z, h = f.at(u, y, d)
    f.near.post(color, (x, z), (x, z), h, h+.24, r*.72, r, 6)
    for k in range(7):
        t, a = rng.uniform(0, 2*pi), rng.uniform(.5, 1)*alto
        p, q = (x+cos(t)*a*.55, z+sin(t)*a*.55), (-sin(t)*.06, cos(t)*.06)
        f.near.face(hx(rng.choice(hojas), 'plain'), (x+q[0], z+q[1], h+.22), (x-q[0], z-q[1], h+.22), (p[0], p[1], h+.25+a))


def placa(f, u, y, w, h, color, d=.03):
    f.box(color, u-w/2, u+w/2, y-h/2, y+h/2, 0, d, f.near)


def disco(f, u, y, r, color, aro=None, d=.06, n=14):
    pts = [(u+r*cos(2*pi*i/n), y+r*sin(2*pi*i/n)) for i in range(n)]
    f.near.face(color, *[f.at(*p, d) for p in pts[::-1]])
    for p, q in zip(pts, pts[1:]+pts[:1]):
        f.near.face(aro or color, f.at(*p, 0), f.at(*q, 0), f.at(*q, d), f.at(*p, d))
    if aro:
        cinta(f, aro, [(u+r*.9*cos(2*pi*i/n), y+r*.9*sin(2*pi*i/n)) for i in range(n+1)], .035, d+.008)


def virtual(b, f, lado, u0, u1, d0, d1):
    """Front on an inner line of the plan, for roof planes of wings."""
    q, p = {'atras': ((u1, d1), (u0, d1)), 'izquierda': ((u0, d1), (u0, d0)), 'derecha': ((u1, d0), (u1, d1)), 'frente': ((u0, d0), (u1, d0))}[lado]
    g = Muro(b.muro, b.near, f.at(p[0], 0, -p[1])[:2], f.at(q[0], 0, -q[1])[:2], b.floor)
    return g.listo(b, -1)


def cornisa(b, tramos, y, pasos, color, part=None):
    """Stepped moulding that turns the corner. pasos are (height, projection)."""
    for alto, sale in pasos:
        b.prisma(part or b.muro, color, b.vuelo(tramos, sale), y, y+alto)
        y += alto
    return y


def alero(b, tramos, y, y1, fondo, color, under=None, grueso=.05, part=None, rincon=False):
    """Lean-to sheet along one or more fronts, mitred at the corners. rincon is for inside corners."""
    part, run, giro = part or b.core, hypot(fondo, y-y1), -fondo if rincon else fondo
    for i, u0, u1 in tramos:
        f = b.edges[i]
        a = u0-giro if u0 < .01 and len(tramos) > 1 else u0
        c = u1+giro if u1 > f.width-.01 and len(tramos) > 1 else u1
        part.face(color, f.at(c, y1, fondo), f.at(a, y1, fondo), f.at(u0, y, 0), f.at(u1, y, 0), uv=[(c, 0), (a, 0), (u0, run), (u1, run)])
        tinte = under or ('Concrete', shade(color[1], .55))
        b.near.face(tinte, f.at(a, y1-grueso, fondo), f.at(c, y1-grueso, fondo), f.at(u1, y-grueso, 0), f.at(u0, y-grueso, 0))
        b.near.face(tinte, f.at(c, y1-grueso, fondo), f.at(a, y1-grueso, fondo), f.at(a, y1, fondo), f.at(c, y1, fondo))


def balcon(b, f, plan, y, losa, grueso=.16, moldura=.1, canto=None, part=None):
    """Slab with a smaller moulding below. Returns the railing path."""
    b.prisma(part or b.muro, losa, plan, y-grueso, y)
    if moldura:
        menor = plan.buffer(-.09, join_style='mitre')
        menor = union_all([menor, plan.intersection(b.shape.buffer(.12, join_style='mitre')).intersection(menor.buffer(.12))])
        b.prisma(b.muro, canto or tono(losa, .9), max(polygons(menor), key=lambda g: g.area), y-grueso-moldura, y-grueso)
    return b.borde(plan)

# Joinery ------------------------------------------------------------------------
def bloque(f, color, pts, d0, d1, part=None):
    """Raised plate with any (u, y) outline."""
    part = part or f.near
    if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1])) > 0:
        pts = pts[::-1]
    part.face(color, *[f.at(*p, d1) for p in pts])
    for p, q in zip(pts, pts[1:]+pts[:1]):
        part.face(color, f.at(*p, d0), f.at(*q, d0), f.at(*q, d1), f.at(*p, d1))


def liston(f, color, u0, u1, y0, y1, d0, d1):
    """Slim batten: front face and its two long sides."""
    f.quad(color, u0, u1, y0, y1, d1, f.near)
    if y1-y0 > u1-u0:
        for u, v, w in ((u0, d0, d1), (u1, d1, d0)):
            f.near.face(color, f.at(u, y0, v), f.at(u, y0, w), f.at(u, y1, w), f.at(u, y1, v))
    else:
        for y, v, w in ((y1, d1, d0), (y0, d0, d1)):
            f.near.face(color, f.at(u1, y, v), f.at(u0, y, v), f.at(u0, y, w), f.at(u1, y, w))


def hoja(f, a, b, y0, y1, d, color, luz=DARK, cols=1, rows=3, bajo=.28, m=.085, curva=0, tablero=True):
    """One door leaf: stiles, glass in panes over a solid panel. curva arches the glass head."""
    claro = tono(color, 1.12)
    p = y0+(y1-y0)*bajo
    f.quad(luz if bajo < .98 else color, a+m, b-m, p, y1-m, d+.004, f.near)
    for s, t in ((a, a+m), (b-m, b)):
        liston(f, color, s, t, y0, y1, d, d+.045)
    liston(f, color, a+m, b-m, y1-m, y1, d, d+.045)
    liston(f, color, a+m, b-m, y0, y0+m*1.4, d, d+.045)
    if bajo < .98:
        liston(f, color, a+m, b-m, p-m*.6, p+m*.5, d, d+.045)
        for i in range(1, cols):
            u = a+m+(b-a-2*m)*i/cols
            f.quad(color, u-.013, u+.013, p, y1-m, d+.03, f.near)
        for j in range(1, rows):
            y = p+(y1-m-p)*j/rows
            f.quad(color, a+m, b-m, y-.013, y+.013, d+.031, f.near)
        if curva:
            # Spandrels close the corners of a pane with an arched head.
            lado, c0, c1 = curva, a+m, b-m
            pts = [(c0+(c1-c0)*t, y1-m-.26*((1-t) if lado > 0 else t)**2) for t in (0, .25, .5, .75, 1)]
            f.near.face(color, *[f.at(*q, d+.033) for q in [(c1, y1-m), (c0, y1-m)]+[q for i, q in enumerate(pts) if dist(q, (c0, y1-m)) > .01 and dist(q, (c1, y1-m)) > .01]])
    if tablero and bajo > .05:
        alto = p-m*.6 if bajo < .98 else y1-m
        f.quad(tono(color, .7), a+m, b-m, y0+m*1.4, alto, d+.006, f.near)
        if b-a > .35:
            liston(f, claro, a+m+.04, b-m-.04, y0+m*1.4+.05, alto-.05, d+.006, d+.026)


def alto_arco(a, b, sp, rise, u):
    c, r = (a+b)/2, (b-a)/2
    return sp+rise*sqrt(max(0, 1-((u-c)/r)**2)) if rise else sp


def umbral(f, a, b, y, hueco, color=('Concrete', '8b877f')):
    """Threshold, with one or two steps where the sidewalk falls away."""
    bajo = min(f.acera(a), f.acera(b))
    f.box(color, a-.04, b+.04, bajo-.15, y, -hueco, .05, f.near)
    for k in range(1, 4):
        if y-bajo > .17*k+.04:
            f.box(color, a-.06*k, b+.06*k, bajo-.15, y-.16*k, 0, .05+.26*k, f.near)


def vano(f, c, w, sp, rise=0, y0=None, color=WOOD, luz=DARK, cols=1, rows=3, bajo=.28, tr=0, mont=0, rayos=0, hueco=.3,
         hojas=2, margen=0, n=10, lat=.06, fan=None, abierta=False, curva=False, alza=.05, escalon=('Concrete', '8b877f'), m=.085):
    """Door in a recess. tr is the height of the transom under the spring, mont its upright bars, rayos its fan."""
    a, b, calle = c-w/2, c+w/2, y0 is None
    y = f.pie(a, b, alza) if calle else y0
    f.abrir(a, b, y, sp, rise, margen)
    f.fill(HUECO if abierta else luz, a, b, y, sp, rise, -hueco, n=n)
    top = sp-tr
    for s, t in ((a, a+lat), (b-lat, b)):
        liston(f, color, s, t, y, sp, -hueco, -hueco+.07)
    if rise or tr:
        liston(f, color, a+lat, b-lat, top-.045, top+.045, -hueco, -hueco+.08)
    if not rise:
        liston(f, color, a+lat, b-lat, sp-.06, sp, -hueco, -hueco+.07)
    if rise:
        pts = arc(a+.03, b-.03, sp, rise-.03, n)
        cinta(f, color, pts, .07, -hueco+.05)
    for i in range(1, mont+1):
        u = a+(b-a)*i/(mont+1)
        f.quad(color, u-.018, u+.018, top, alto_arco(a, b, sp, rise, u), -hueco+.05, f.near)
    if rayos:
        f.fanlight(a, b, sp, rise, -hueco+.055, fan or IRON, rayos)
        r = (b-a)/2
        cinta(f, fan or IRON, [(c-r*.55*cos(pi*i/7), sp+rise*.55*sin(pi*i/7)) for i in range(8)], .022, -hueco+.06)
    L = (b-a-2*lat)/hojas
    for i in range(hojas):
        s = a+lat+i*L
        if abierta:
            u = a+lat if i < hojas/2 else b-lat-.05
            f.box(color, u, u+.05, y+.02, top-.05, -hueco+.02, -.02, f.near, True)
        else:
            hoja(f, s+.008, s+L-.008, y+.02, top-.05, -hueco+.01, color, luz, cols, rows, bajo, m, (1 if i == 0 else -1) if curva else 0)
    if not abierta and hojas > 1:
        f.box(('Metal', '9a8450'), c+.03, c+.06, y+1, y+1.16, -hueco+.055, -hueco+.1, f.near)
    if calle and escalon:
        umbral(f, a, b, y, hueco, escalon)
    return a, b, y


def arquivolta(f, a, b, sp, rise, pasos, color, y0=None, n=10):
    """Stepped mouldings round an arched head. pasos are (inner, outer, thickness)."""
    for j, (w0, w1, t) in enumerate(pasos):
        tinte = tono(color, (.94, 1.06, 1.0)[j % 3]) if len(pasos) > 1 else color
        dentro, fuera = arc(a-w0, b+w0, sp, rise+w0, n), arc(a-w1, b+w1, sp, rise+w1, n)
        for p, q, r, s in zip(dentro, dentro[1:], fuera[1:], fuera):
            f.near.face(tinte, *[f.at(*v, t) for v in (q, p, s, r)])
            f.near.face(tinte, f.at(*s, 0), f.at(*r, 0), f.at(*r, t), f.at(*s, t))
        if y0 is not None:
            for s, e in ((a-w1, a-w0), (b+w0, b+w1)):
                f.box(tinte, s, e, y0, sp, 0, t, f.near)


def sillares(f, a, b, y0, sp, rise, color, d=.045, h=.34):
    """Toothed stone quoins round a jamb and arch."""
    n = max(1, round((sp-y0)/h))
    for i in range(n):
        w, lo, hi = (.34, .2)[i % 2], y0+(sp-y0)*i/n, y0+(sp-y0)*(i+1)/n-.018
        f.box(color, a-w, a, lo, hi, 0, d, f.near)
        f.box(color, b, b+w, lo, hi, 0, d, f.near)
    if rise:
        c, r, k = (a+b)/2, (b-a)/2, 9
        for i in range(k):
            t0, t1, w = pi*i/k+.015, pi*(i+1)/k-.015, .32 if i == k//2 else .27
            q = [(c-(r+e)*cos(t), sp+(rise+e)*sin(t)) for e, t in ((0, t0), (w, t0), (w, (t0+t1)/2), (w, t1), (0, t1), (0, (t0+t1)/2))]
            bloque(f, color, q, 0, d+(.02 if i == k//2 else 0))


def aro(f, color, c, m, dentro, fuera, d, n=24):
    """Flat ring with an outer edge. dentro and fuera are (rx, ry)."""
    for k in range(n):
        p, q = [(cos(2*pi*j/n), sin(2*pi*j/n)) for j in (k, k+1)]
        i0, i1, o0, o1 = [(c+e[0]*t[0], m+e[1]*t[1]) for e in (dentro, fuera) for t in (p, q)]
        f.near.face(color, *[f.at(*v, d) for v in (i0, i1, o1, o0)])
        f.near.face(color, f.at(*o0, 0), f.at(*o1, 0), f.at(*o1, d), f.at(*o0, d))
        f.near.face(color, f.at(*i1, 0), f.at(*i0, 0), f.at(*i0, d), f.at(*i1, d))


def parche(f, color, u, y, a, b, semilla, d=.003, n=26):
    """Soft patch of older plaster with a slow, uneven outline."""
    g = Random(semilla)
    ondas = [(k, g.uniform(.03, .16)/k**.5, g.uniform(0, 6.28)) for k in (2, 3, 5, 7)]
    pts = []
    for i in range(n):
        t = 2*pi*i/n
        q = 1+sum(h*sin(k*t+e) for k, h, e in ondas)
        pts.append((min(f.width-.02, max(.02, u+a*q*cos(t))), y+b*q*sin(t)))
    f.near.face(color, *[f.at(*v, d) for v in pts[::-1]])


def ruido(u, v, paso, semilla, memo={}):
    """Smooth value noise between 0 and 1."""
    i, j = int(u//paso), int(v//paso)
    a, b = [t*t*(3-2*t) for t in (u/paso-i, v/paso-j)]
    q = []
    for c in ((i, j), (i+1, j), (i, j+1), (i+1, j+1)):
        c = (*c, paso, semilla)
        if c not in memo:
            memo[c] = Random(repr(c)).random()
        q.append(memo[c])
    return (q[0]*(1-a)+q[1]*a)*(1-b)+(q[2]*(1-a)+q[3]*a)*b


def manto(campo, nivel, u0, u1, y0, y1, paso=.14, minimo=.05, fino=.03):
    """Plan, in wall coordinates, of the area where a field rises above a level."""
    nu, ny = round((u1-u0)/paso), round((y1-y0)/paso)
    us, ys = [u0+(u1-u0)*i/nu for i in range(nu+1)], [y0+(y1-y0)*j/ny for j in range(ny+1)]
    v = [[campo(u, y)-nivel for y in ys] for u in us]
    piezas = []
    for i in range(nu):
        for j in range(ny):
            c = [(us[i], ys[j], v[i][j]), (us[i+1], ys[j], v[i+1][j]), (us[i+1], ys[j+1], v[i+1][j+1]), (us[i], ys[j+1], v[i][j+1])]
            pts = []
            for p, q in zip(c, c[1:]+c[:1]):
                if p[2] > 0:
                    pts.append(p[:2])
                if (p[2] > 0) != (q[2] > 0):
                    t = p[2]/(p[2]-q[2])
                    pts.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
            if len(pts) > 2:
                piezas.append(Polygon(pts).buffer(1e-5))
    todo = union_all(piezas).simplify(fino).buffer(0)
    return union_all([Polygon(g.exterior, [r for r in g.interiors if Polygon(r).area > minimo]) for g in polygons(todo) if g.area > minimo])


def pintar(f, color, zona, d):
    """Flat skin over any outline on a wall."""
    for g in polygons(zona):
        for tri in get_parts(constrained_delaunay_triangles(g)):
            q = orient(tri, -1).exterior.coords[:3]
            if tri.area > 1e-5:
                f.near.face(color, *[f.at(*v, d) for v in q])


def hiladas(f, zona, r, colores, d, w=.27, h=.085):
    """Coursed brick clipped to an outline."""
    x0, y0, x1, y1 = zona.bounds
    for k in range(int((y1-y0)/h)):
        y = y0+k*h
        for tramo in get_parts(zona.intersection(LineString([(x0-1, y+h/2), (x1+1, y+h/2)]))):
            if tramo.geom_type != 'LineString' or tramo.length < .1:
                continue
            a, b = sorted((tramo.coords[0][0], tramo.coords[-1][0]))
            u = (a//w)*w-(w/2 if k % 2 else 0)
            while u < b:
                p, q = max(a, u+.008), min(b, u+w-.008)
                if q-p > .05 and r.random() > .06:
                    f.quad(tono(r.choice(colores), r.uniform(.92, 1.08)), p, q, y+.008, y+h-.008, d, f.near)
                u += w


def mata(f, u, y, d, r, alto=.4):
    """Weed rooted at one point of a ledge."""
    for k in range(7):
        s, a = (k-3)/3, alto*r.uniform(.55, 1)
        q, e = u+s*a*.7, d+r.uniform(-.05, .16)
        f.near.face(hx(r.choice(('4d6b33', '64823f', '3c5a30')), 'plain'), f.at(u+s*.03+.014, y-.02, d), f.at(u+s*.03-.014, y-.02, d),
                    f.at((u+q)/2-.03, y+a*.62, (d+e)/2), f.at(q, y+a*(1-.35*abs(s)), e), f.at((u+q)/2+.03, y+a*.56, (d+e)/2))


def follaje(f, color, u0, u1, y0, y1, d, r):
    """Carved scroll of curling leaves on a waving stem."""
    def talla(u, y, t, l, w, tinte, giro):
        # Leaf on a bent spine. Two lobes a side fall away from a low rib.
        eje, x, z = [], u, y
        for k, (q, e, rib) in enumerate(((.12, .004, .012), (.46, .007, .03), (.27, .01, .032), (.36, .01, .03), (0, .012, .014))):
            g = t+giro*k*.33
            eje.append(((x, z), (-sin(g)*w*q, cos(g)*w*q), e, rib))
            x, z = x+cos(g)*l/4, z+sin(g)*l/4
        en = lambda p, e: f.at(min(u1, max(u0, p[0])), min(y1, max(y0, p[1])), d+e)
        for (p, n, e, a), (q, m, h, c) in zip(eje, eje[1:]):
            punta = m == (0, 0) or hypot(*m) < 1e-6
            for s in (1, -1):
                v = [en(p, a), en(q, c)]+([] if punta else [en((q[0]-s*m[0], q[1]-s*m[1]), h)])+[en((p[0]-s*n[0], p[1]-s*n[1]), e)]
                f.near.face(tinte, *(v if s > 0 else v[::-1]))
    tonos = [tono(color, k) for k in (.93, 1.0, 1.06, 1.12)]
    alto = y1-y0 > u1-u0
    largo, m = (y1-y0, (u0+u1)/2) if alto else ((u1-u0)/2, (y0+y1)/2)
    w = (u1-u0 if alto else y1-y0)/2
    paso = .3
    for lado in ((1,) if alto else (1, -1)):
        def punto(a, e):
            # a runs along the stem, e across it.
            return (m+e, y0+a) if alto else ((u0+u1)/2+lado*a, m+e)

        def pon(a, e, t, l, ancho, tinte, giro):
            if not alto:
                t, giro = pi/2-t if lado > 0 else pi/2+t, -giro if lado > 0 else giro
            talla(*punto(a, e), t, l, ancho, tinte, giro)
        n = max(2, round(largo/paso))
        L = largo/n
        tallo = [punto(largo*k/(6*n), w*.42*sin(pi*k/6)) for k in range(6*n+1)]
        cinta(f, tonos[0], tallo, .03, d+.02)
        for k in range(n):
            a, q = L*(k+.5), 1 if k % 2 == 0 else -1
            # A large leaf curls back into every bend, with smaller ones on both sides.
            pon(a-L*.45, q*w*.1, pi/2+q*.9, L*1.15, .17, tonos[2], -q*1.1)
            pon(a-L*.1, q*w*.4, pi/2-q*1.0, L*.95, .14, tonos[3], -q*.9)
            pon(a+L*.1, -q*w*.28, pi/2+q*(1.1+r.uniform(-.1, .1)), L*.62, .1, tonos[1], q*.8)
            pon(a-L*.42, -q*w*.55, pi/2-q*(.25+r.uniform(-.1, .1)), L*.6, .09, tonos[1], q*.7)
            pon(a+L*.2, q*w*.72, pi/2-q*.1, L*.45, .07, tonos[0], q*.6)


# Ironwork -----------------------------------------------------------------------
def rizo(cx, cy, r, t0, t1, n=7, fin=.3, rx=1):
    """Spiral from radius r to r*fin, angles in turns."""
    return [(cx+rx*r*(1-(1-fin)*i/n)*cos(2*pi*(t0+(t1-t0)*i/n)), cy+r*(1-(1-fin)*i/n)*sin(2*pi*(t0+(t1-t0)*i/n))) for i in range(n+1)]


def barra(g, color, u, y0, y1, d=0, e=.018):
    g.quad(color, u-e/2, u+e/2, y0, y1, d+e/2, g.near)
    g.near.face(color, g.at(u, y0, d-e/2), g.at(u, y0, d+e/2), g.at(u, y1, d+e/2), g.at(u, y1, d-e/2))


def reja(g, color, y, h, celda, trazos=(), rectas=(), d=0, ancho=.02, poste=0, pomo=False, alto=None):
    """Railing of repeated cells. trazos are lists of (x, v): x in metres from the cell centre, v a share of the height.

    trazos may be a tuple of alternating motifs. rectas are upright bars as shares of the cell width.
    """
    pasamanos(g, color, y, h, d, .045, .06)
    n = max(1, round(g.width/celda))
    w, lo, k = g.width/n, y+.08, h-.12
    motivos = trazos if trazos and isinstance(trazos[0], tuple) else (trazos,)
    for i in range(n):
        c = (i+.5)*w
        for x in rectas:
            barra(g, color, i*w+x*w, lo, lo+k, d)
            if pomo:
                g.box(color, i*w+x*w-.022, i*w+x*w+.022, lo+k*.48, lo+k*.48+.05, d-.02, d+.02, g.near)
        for j, linea in enumerate(motivos[i % len(motivos)]):
            cinta(g, color, [(c+x*w/celda, lo+v*k) for x, v in linea], ancho, d+.003*(j % 3))
    if poste:
        m = max(1, round(g.width/poste))
        for i in range(m+1):
            u = min(g.width-.03, max(.03, g.width*i/m))
            g.box(color, u-.025, u+.025, y, y+h+.03, d-.025, d+.025, g.near, True)


def espejo(lineas):
    return [*lineas, *[[(-x, v) for x, v in q] for q in lineas]]


def farol(f, u, y, color=IRON, brazo=.42, alto=.5, modo='cuello', luz=('Glass', 'e3dcc2')):
    """Wall lanterns. cuello hangs from a gooseneck, doble stands between two scrolls, jaula is a caged cylinder, caja a plain box."""
    def farolillo(d, y0, h, r, lados=6):
        x, z, s = f.at(u, y0, d)
        f.near.post(luz, (x, z), (x, z), s+h*.12, s+h*.66, r*.62, r, lados, False)
        f.near.post(color, (x, z), (x, z), s+h*.66, s+h*.92, r*1.15, r*.25, lados)
        f.near.post(color, (x, z), (x, z), s, s+h*.14, r*.2, r*.66, lados)
        for k in range(3):
            t = 2*pi*k/3
            f.near.face(color, (x+r*.64*cos(t), z+r*.64*sin(t), s+h*.12), (x+r*.64*cos(t+.25), z+r*.64*sin(t+.25), s+h*.12),
                        (x+r*1.03*cos(t+.25), z+r*1.03*sin(t+.25), s+h*.67), (x+r*1.03*cos(t), z+r*1.03*sin(t), s+h*.67))
    if modo == 'cuello':
        f.box(color, u-.035, u+.035, y-.12, y+.16, 0, .025, f.near)
        f.fleje(color, u, [(.02, y+.05), (.1, y+.3), (brazo*.55, y+alto*.95), (brazo*.9, y+alto*.9), (brazo, y+alto*.7)], .03)
        f.fleje(color, u, [(.02, y-.05), (.12, y-.12), (.2, y-.02), (.13, y+.07)], .022)
        farolillo(brazo, y-alto*.35, alto*1.1, alto*.28)
    elif modo == 'doble':
        f.box(color, u-.03, u+.03, y-.2, y+.2, 0, .025, f.near)
        for s in (1, -1):
            f.fleje(color, u, [(.02, y+s*.12), (.05, y+s*.34), (.17, y+s*.48), (.29, y+s*.42), (.3, y+s*.3), (.22, y+s*.28)], .028)
        farolillo(.22, y-.26, .56, .125)
    elif modo == 'grande':
        # Full six-sided cage under a tall wall scroll.
        f.box(color, u-.035, u+.035, y-.3, y+.42, 0, .03, f.near)
        f.fleje(color, u, [(.03, y+.3), (.06, y+.52), (.17, y+.68), (.31, y+.66), (.37, y+.52), (.33, y+.4)], .04)
        f.fleje(color, u, [(.03, y+.1), (.14, y+.2), (.22, y+.34), (.16, y+.44), (.1, y+.36)], .03)
        f.fleje(color, u, [(.03, y-.28), (.13, y-.42), (.22, y-.34), (.17, y-.26)], .03)
        x, z, s = f.at(u, y-.36, .32)
        f.near.post(luz, (x, z), (x, z), s+.1, s+.52, .1, .15, 6, False)
        for h0, h1, r0, r1 in ((.52, .57, .2, .2), (.57, .7, .18, .06), (.7, .78, .035, .035), (.04, .1, .07, .115), (-.05, .04, .015, .05)):
            f.near.post(color, (x, z), (x, z), s+h0, s+h1, r0, r1, 6)
        for k in range(6):
            t = 2*pi*k/6
            p, q = [[(x+r*cos(t+e), z+r*sin(t+e)) for e in (-.12, .12)] for r in (.112, .168)]
            f.near.face(color, (*p[0], s+.1), (*p[1], s+.1), (*q[1], s+.52), (*q[0], s+.52))
        for h, r in ((.24, .13), (.4, .15)):
            f.near.post(color, (x, z), (x, z), s+h, s+h+.022, r, r, 6, False)
    elif modo == 'jaula':
        x, z, s = f.at(u, y, .17)
        f.near.post(('Glass', '8d8f84'), (x, z), (x, z), s-alto*.36, s+alto*.3, .07, .07, 6, False)
        for h0, h1, r0, r1 in ((.3, .5, .125, .02), (-.36, -.32, .12, .12), (-.5, -.36, .02, .11)):
            f.near.post(color, (x, z), (x, z), s+alto*h0, s+alto*h1, r0, r1, 6)
        for k in range(6):
            t = 2*pi*k/6+.3
            p, q = (x+.11*cos(t), z+.11*sin(t)), (x+.11*cos(t+.2), z+.11*sin(t+.2))
            f.near.face(color, (*p, s-alto*.34), (*q, s-alto*.34), (*q, s+alto*.31), (*p, s+alto*.31))
        for v in (-.28, .26):
            f.box(color, u-.012, u+.012, y+alto*v, y+alto*v+.025, 0, .1, f.near)
    else:
        f.box(color, u-.07, u+.07, y-.02, y+.02, 0, .1, f.near)
        f.box(luz, u-.075, u+.075, y-.18, y+.08, .1, .25, f.near, True)
        for v, w in ((.08, .095), (-.21, .09)):
            f.box(color, u-w, u+w, y+v, y+v+.035, .08, .27, f.near, True)
        for s in (-.085, .065):
            f.box(color, u+s, u+s+.02, y-.18, y+.08, .235, .255, f.near)


def helecho(f, u, y, d, n=14, r=.42, colores=('4f7a35', '66903f', '3e6430')):
    """Drooping fern: curved fronds round a pot."""
    x, z, h = f.at(u, y, d)
    f.near.post(('Concrete', '4a3a30'), (x, z), (x, z), h-.12, h+.06, .07, .11, 5)
    n = round(n*1.5)
    for k in range(n):
        t, e = 2*pi*(k+rng.uniform(-.4, .4))/n, r*rng.uniform(.45, 1.15)
        c, s, w = cos(t), sin(t), .034
        pts = [(0, .05), (e*.5, .3*rng.uniform(.5, 1.3)), (e, rng.uniform(-.32, .05))]
        tinte = hx(rng.choice(colores), 'plain')
        for (p, q), (m, o), a, b in ((pts[0], pts[1], w*.5, w*1.4), (pts[1], pts[2], w*1.4, w*.2)):
            f.near.face(tinte, (x+c*p-s*a, z+s*p+c*a, h+q), (x+c*p+s*a, z+s*p-c*a, h+q), (x+c*m+s*b, z+s*m-c*b, h+o), (x+c*m-s*b, z+s*m+c*b, h+o))


def corona(f, u, y, d, r=.3):
    for k in range(10):
        a, b = 2*pi*k/10, 2*pi*(k+1)/10
        for w, e in ((.1, 0), (.06, .05)):
            p = [(u+(r+s*w)*cos(t), y+(r+s*w)*sin(t)) for s, t in ((-1, a), (1, a), (1, b), (-1, b))]
            f.near.face(hx(rng.choice(('2c3d28', '354a2f', '26341f')), 'plain'), *[f.at(*q, d+e) for q in p])


def patio(f, color, alto, pisos, us, w, h, hojas_, marco=None, luz=DARK, rows=3, bajo=.3, jamba=.1, rise=0, salto=(), ventanas=(), gradas=True):
    """Inferred courtyard wall on its own door axes."""
    for j, y in enumerate(pisos):
        for k, u in enumerate(us):
            if (j, k) in salto:
                continue
            base = None if j == 0 else y
            if (j, k) in ventanas:
                f.abrir(u-w/2, u+w/2, y+1, y+h, 0, jamba if marco else 0)
                f.window(u-w/2, u+w/2, y+1, y+h, 0, .2, luz, hojas_, 2, 2, .05, marco)
                if marco:
                    f.casing(marco, u-w/2, u+w/2, y+1, y+h, 0, jamba, .035, sill=False)
                continue
            a, b, p = vano(f, u, w, y+h, rise, base, hojas_, luz, 1, rows, bajo, hueco=.26, margen=jamba if marco else 0, n=8, escalon=('Concrete', '9a958a'))
            if gradas and j == 0:
                # The courtyard lies at the plain grade, below sidewalk level: three steps lead down to it.
                bajo = min(f.acera(a), f.acera(b))-.72
                for q in range(1, 4):
                    f.box(('Concrete', ('a09b90', '989388')[q % 2]), a-.06-.1*q, b+.06+.1*q, bajo, p-.165*q, 0, .04+.28*q, f.near)
            if marco:
                f.casing(marco, a, b, p, y+h, 0, jamba, .035, rise, sill=False, n=8)
    f.cerrar(color, alto)


def pies(b, g, us, y0, y1, color, w=.13, d=0, zapata=.22):
    """Timber posts along a gallery path, with a short capital."""
    for u in us:
        g.box(color, u-w/2, u+w/2, y0, y1, d-w/2, d+w/2, g.near, True)
        if zapata:
            g.box(color, u-zapata, u+zapata, y1-.1, y1, d-w*.45, d+w*.45, g.near, True)


def suelo(f, u, d=.5):
    return f.acera(u, d)


# Avenida Central -----------------------------------------------------------------
def casa_dawson():
    """r19098990: seven arches, six white pilasters and two long grey balconies."""
    b = Casa('r19098990', 'Casa Dawson', 14.3, hx('ebcf9f'), (1, .5))
    f, muro, blanco = b.cara(1), b.wall, hx('ecebe6')
    W, gris, pardo, hierro = f.width, hx('4a4543'), hx('2e1b16'), ('Metal', '26282a')
    huecos = ((.9, 2.6, 3.2, .8), (3.9, 6.3, 3.35, .82), (7.6, 9.2, 3.35, .55), (10.2, 12.7, 3.35, .82), (13.7, 15.3, 3.35, .55), (16.6, 19.0, 3.35, .82), (20.3, 22.0, 3.2, .8))
    molde = ((0, .1, .035), (.1, .2, .06), (.2, .3, .085))
    for k, (s, t, sp, r) in enumerate(huecos):
        ancho = t-s > 2
        a, c, y = vano(f, (s+t)/2, t-s, sp, r, None, pardo, ('Glass', '27231f'), 2, 1, .33, .45 if ancho else .3, 5 if ancho else 3, hueco=.42,
                       margen=.3, n=12, abierta=k == 3, lat=.07)
        arquivolta(f, a, c, sp, r, molde, muro, n=12)
        for p, q in ((a-.36, a), (c, c+.36)):
            f.box(tono(muro, 1.03), p, q, sp-.12, sp, 0, .1, f.near)
            f.box(muro, p+.03, q-.0, sp-.2, sp-.12, 0, .06, f.near)
        if k == 5:
            # One leaf folded out with its dark green glass.
            f.box(pardo, a+.02, a+.07, y+.05, 2.85, -.4, .55, f.near, True)
            f.near.face(('Glass', '1e2c27'), *[f.at(a+.075, v, d) for d, v in ((-.3, 1.0), (.45, 1.0), (.45, 2.7), (-.3, 2.7))])
    pilas = ((0, .7), (2.75, 3.75), (9.3, 10.1), (12.8, 13.6), (19.15, 20.15), (22.2, W))
    llanos = ((6.4, 7.5), (15.4, 16.5))
    rojo = hx('5a352b')
    for s, t in pilas:
        f.box(blanco, s, t, .5, 5.2, -.5, .07, b.core)
        f.box(blanco, s-.0, t, 4.9, 5.2, .07, .13, f.near)
    for s, t in pilas+llanos:
        bajo = min(f.acera(s), f.acera(t))
        f.box(rojo, s, t, bajo-.2, bajo+.68, 0, .13)
    libres = [(.7, 2.75), (3.75, 9.3), (10.1, 12.8), (13.6, 19.15), (20.15, 22.2)]
    for s, t in libres:
        for k, v in enumerate((4.42, 4.52, 4.6)):
            f.box(tono(muro, 1.04 if k % 2 else .96), s, t, v, v+.05, 0, .035+.02*k, f.near)
    # First floor: round arches between white pilasters with leafy capitals.
    for piso, sp, rise, w0, w1, techo in ((5.5, 8.15, .72, 1.35, 1.85, 10.2), (10.5, 12.8, .68, 1.25, 1.55, 15)):
        for s, t, *_ in huecos:
            ancho = t-s > 2
            w = w1 if ancho else w0
            a, c, y = vano(f, (s+t)/2, w, sp, rise, piso, pardo, DARK, 2, 2, .3, rayos=7 if ancho else 5, hueco=.34, margen=.24, n=10, fan=pardo)
            arquivolta(f, a, c, sp, rise, ((0, .13, .035), (.13, .26, .075)) if piso < 9 else ((0, .2, .05),), muro, piso, 9)
        if piso < 9:
            for s, t in pilas:
                m, w = (s+t)/2, min(.56, t-s)
                f.box(blanco, m-w/2, m+w/2, piso, techo, 0, .07)
                for k, (h, e) in enumerate(((9.05, .03), (9.25, .06), (9.45, .1), (9.62, .14))):
                    f.box(blanco, m-w/2-e, m+w/2+e, h, h+.15, .07, .09+e, f.near)
                for q in (-.16, 0, .16):
                    for v in (9.05, 9.28):
                        bloque(f, tono(blanco, .9), [(m+q-.06, v), (m+q+.06, v), (m+q+.085, v+.16), (m+q, v+.22), (m+q-.085, v+.16)], .09, .19)
    f.cerrar(muro, 15.05, hueco=.34)
    for u in (3.25, 9.7, 13.2, 19.65):
        farol(f, u, 3.0, hierro, .5, .62)
    placa(f, 19.65, 1.75, .42, .58, NEGRO, .09)
    for u in (3.2, 7.0, 13.2, 19.6):
        farol(f, u, 8.3, hierro, .34, .46, 'doble')
        farol(f, u, 12.9, hierro, .34, .46, 'doble')
    for y in (5.5, 10.5):
        plan = b.vuelo([(1, .03, W-.03)], .95)
        b.prisma(b.core, gris, plan, y-.22, y)
        b.prisma(b.muro, tono(gris, .9), plan.buffer(-.06, join_style='mitre'), y-.3, y-.22)
        g = b.borde(plan)
        for v in (y-.06, y-.15):
            g.box(hx('8b8782'), 0, g.width, v, v+.02, .07, .085, b.near)
        rizos = espejo([rizo(.06, .89, .05, .25, -.5, 4)])
        reja(g, hierro, y, 1.0, .25, rizos, (.0, .5), poste=2.75, ancho=.014)
        for s, t in pilas+llanos:
            m = min(W-.2, max(.2, (s+t)/2))
            f.perfil(tono(gris, .86), m-.15, m+.15, [(0, y-.3), (0, y-.78), (.5, y-.72), (.74, y-.6), (.74, y-.3)])
            f.perfil(tono(gris, 1.3), m-.12, m+.12, [(.74, y-.3), (.74, y-.58), (.82, y-.64), (.9, y-.56), (.88, y-.44), (.92, y-.3)])
    eave = hx('4b3a3c')
    e2, N5 = b.edges[2], b.edges[5]
    cal, crema = hx('dcdad2'), hx('ead7b2')
    # Front range up to the north wall of the patio, with its ridge along Av. Central.
    # Two lower wings behind it fall into the patio, which stays open to the sky.
    corte = b.zona(N5, (-40, 0), (40, 0), (40, -40), (-40, -40))
    frente = max(polygons(b.shape.intersection(corte)), key=lambda g: g.area)
    aro_ = []
    c = list(frente.exterior.coords)
    for p, q in zip(c, c[1:]):
        aro_.append(p)
        medio = [v for v in (N5.at(0, 0)[:2], N5.at(N5.width, 0)[:2]) if LineString([p, q]).distance(Point(v)) < .02 and min(dist(p, v), dist(q, v)) > .05]
        aro_ += sorted(medio, key=lambda v: dist(p, v))
    frente = Polygon(aro_)
    # Cut the wings with the exact wall line: the corners added to frente would leave a sliver beside Casa Galo Martinez.
    # Opening the outline by 2 cm drops the zero-width spike that the cut leaves along the patio wall.
    limpio = b.shape.difference(corte).buffer(-.02, join_style='mitre').buffer(.02, join_style='mitre')
    alas = sorted((g for g in polygons(limpio) if g.area > 5), key=lambda g: -g.centroid.x)
    assert all(len(g.exterior.coords) == 5 for g in alas)
    b.tope[5] = 16.5
    b.cubierta(TEJAS, frente, [(f, 15.1, .42, 1.0), (N5, 16.6, .42, .35)], pared=14.3, soffit=eave, fascia=tono(eave, .8), gable=crema, lados={1: muro, 2: cal, 0: cal, 5: crema})
    canes(f, .1, W-.1, 14.98, .42, .96, tono(eave, .8), .62, .08, .12)
    # Patio, open to the south behind a low garden wall.
    madera = hx('5b4231')
    este, norte, oeste = b.cara(4), b.cara(5), b.cara(6)
    for u in (1.7, 5.1):
        norte.abrir(u-.42, u+.42, 14.5, 15.5, 0, .1, False)
        norte.window(u-.42, u+.42, 14.5, 15.5, 0, .2, DARK, pardo, 2, 1, .06)
        norte.casing(hx('f0e6d2'), u-.42, u+.42, 14.5, 15.5, 0, .1, .035)
    for p, us in ((este, (2.2, 5.9, 9.6)), (norte, (1.7, 5.1)), (oeste, (2.1, 5.8, 9.5))):
        patio(p, crema, 16.5 if p is norte else 14.3, (0, 5.5, 10.4), us, 1.15, 2.5, pardo, hx('f0e6d2'), rise=.35, jamba=.12, rows=2, ventanas=((2, 0), (2, 2)), gradas=False)
    fin = b.cara(7)
    patio(fin, crema, 14.3, (0, 5.5, 10.4), (1.8, 5.0), 1.1, 2.5, pardo, hx('f0e6d2'), rise=.3, jamba=.12, rows=2, ventanas=((0, 0), (1, 0), (1, 1), (2, 0), (2, 1)))
    plan = b.vuelo([(4, 0, este.width-.02), (5, 0, norte.width), (6, .02, oeste.width)], 1.15)
    g = balcon(b, norte, plan, 5.4, madera, .14, .12, tono(madera, .8))
    reja(g, tono(madera, .9), 5.4, .95, .5, espejo([[(-.22, .05), (.22, .95)]]), (0,), ancho=.035, poste=2.4)
    pies(b, g, reparto(.1, g.width-.1, 2.9), 6.3, 8.9, madera)
    pies(b, g, reparto(.1, g.width-.1, 2.9), -.9, 5.15, madera, .16)
    alero(b, [(4, 0, este.width-.02), (5, 0, norte.width), (6, .02, oeste.width)], 9.35, 8.85, 1.35, TEJAS, hx('6b5040'), rincon=True)
    for u in (2.5, 8.5):
        este.mancha(u, 14.2, 1.5, .8, hx('8f7d5c'))
    o, p = b.edges[7].at(b.edges[7].width, 0), b.edges[3].at(0, 0)
    tapia = Muro(b.core, b.near, p[:2], o[:2], b.floor).listo(b, -1)
    tapia.box(hx('d8cdb4'), 0, tapia.width, -1.2, 2.1, -.22, 0, b.core, True)
    tapia.box(TEJAS, -.02, tapia.width+.02, 2.1, 2.2, -.32, .1, b.core, True)
    tapia.box(pardo, tapia.width/2-.55, tapia.width/2+.55, -.75, 1.6, 0, .05, b.near)
    cola = b.edges[3]
    for u in (2.4, 6.3):
        cola.quad(HUECO, u-.4, u+.4, 11.6, 12.6, .014, b.near)
        cola.casing(hx('c3beb0'), u-.4, u+.4, 11.6, 12.6, 0, .09, .05)
        cola.mancha(u, 11.4, 1.5, .8, hx('6c675c'), pared=cal)
    b.cuerpo(14.3, frente, color=cal, lados={5: crema})
    for ala_, lado, s_ in zip(alas, (este, oeste), (.2, .24)):
        b.cuerpo(14.3, ala_, color=cal, lados={4: crema, 5: crema, 6: crema, 7: crema})
        b.cubierta(TEJAS, ala_, [(lado, 14.4, s_, .35)], pared=14.3, soffit=eave, fascia=tono(eave, .8), gable=cal, lados={4: crema, 6: crema, 7: crema}, tras=corte)
    suelo_ = Polygon([p_.at(u, 0)[:2] for p_, u in ((este, 0), (este, este.width), (oeste, 0), (oeste, oeste.width))]).convex_hull
    b._top(('Ground', 'a8785c', 'brick'), orient(suelo_, 1), b.floor+max(este.acera(u, .6) for u in (0, 6, 11.9))+.02, b.core)
    # Stepped parapet of the rear wing over Casa Preciado, as in the 2015 capture.
    for u0, u1, alto in ((.05, 8.2, 16.45), (8.2, 11.25, 17.05)):
        e2.box(cal, u0, u1, 15.9, alto, -.3, -.06, b.core, True)
        e2.box(hx('8f8c84'), u0, u1, alto, alto+.06, -.34, -.03, b.near, True)
    for v in (17.45, 17.85):
        e2.box(hierro, 8.4, 11.1, v, v+.03, -.2, -.17, b.near, True)
    for u in reparto(8.4, 11.07, .9):
        e2.box(hierro, u, u+.03, 17.05, 17.85, -.2, -.17, b.near, True)
    # Gable over Casa Preciado: lime wash, stains, two small windows and bare rubble by the street.
    E = e2.width
    ripio = [(E-.02, 7.6), (E-13.4, 7.6), (E-13.1, 9.5), (E-11.6, 10.6), (E-8.2, 10.95), (E-4.1, 10.8), (E-.02, 10.95)]
    e2.near.face(hx('635b4d'), *[e2.at(u, y, .014) for u, y in ripio])
    # Rough grey-brown courses, each stone with its own size and tone. They start below the parapet of Casa Preciado.
    cantera, lecho, fila = Random(51), Polygon(ripio).buffer(-.05), 8.35
    while fila < 10.9:
        alto, u = cantera.uniform(.16, .27), E-13.4-cantera.uniform(0, .3)
        while u < E:
            ancho = cantera.uniform(.32, .85)
            g = lambda t=.035: cantera.uniform(-t, t)
            piedra = Polygon([(u+.02+g(.015), fila+.02+g()), (u+ancho-.02+g(.015), fila+.02+g()), (u+ancho-.02+g(.015), fila+alto-.01+g()), (u+.02+g(.015), fila+alto-.01+g())])
            if lecho.covers(piedra) and cantera.random() > .05:
                pts = orient(piedra, -1).exterior.coords[:4]
                e2.near.face(tono(hx(cantera.choice(('7d7361', '6e6656', '8a7e69', '585247', '958a77', '786c57'))), cantera.uniform(.92, 1.08)), *[e2.at(*v, .022) for v in pts])
            u += ancho
        fila += alto
    # Grey weathering over the lime wash, strongest under the coping and along the rear slope.
    remate = lambda u: min(15.1+.42*(E-u), 16.6+.42*(17.4-E+u))
    hastial = Polygon([(E-.05, 10.95), (E-.05, 15.0), (E-10.49, remate(E-10.49)-.12), (E-17.3, 16.5), (E-17.3, 9), (E-13.1, 9.5), (E-11.6, 10.6), (E-8.2, 10.95), (E-4.1, 10.8)])
    lavado = lambda u, y: .6*ruido(u+70, y*.45+70, 1.2, 54)+.4*ruido(u+70, y*.45+70, .35, 55)+.3*max(0, 1-(remate(u)-y)/2.2)
    for nivel, mezcla, d in ((.6, .035, .003), (.72, .075, .0045), (.84, .13, .006)):
        pintar(e2, hx(blend(cal[1], '4a4a46', mezcla)), manto(lavado, nivel, E-17.3, E-.05, 9, 19.6, .34, .25, .11).intersection(hastial), d)
    for u, y in ((E-9.9, 12.3), (E-17.5, 11.5)):
        e2.quad(HUECO, u-.38, u+.38, y, y+1.1, .016, b.near)
        e2.casing(hx('b9b6ab'), u-.38, u+.38, y, y+1.1, 0, .07, .05)
        e2.quad(pardo, u-.02, u+.02, y, y+1.1, .03, b.near)
    # Dark runs start at the coping and thin out downward.
    for k in range(54):
        d_ = .5+16.5*(k+lluvia.uniform(-.9, .9))/54 if k % 4 else lluvia.choice((4.6, 8.9, 10.4, 13.2, 15.8))+lluvia.uniform(-.5, .5)
        d_ = max(.4, d_)
        cima = min(15.1+.42*d_, 16.6+.42*(17.4-d_))-.1
        tinte = hx(blend(cal[1], '4a4a46', lluvia.choice((.1, .17, .26))))
        e2.chorro(E-d_, cima, lluvia.choice((.25, .5, .9, 1.8)), lluvia.uniform(.07, .24), tinte, .008+.0004*k)
    previo = lluvia.getstate()
    for k in range(22):
        d_ = lluvia.uniform(.5, 17)
        tinte = hx(blend(cal[1], '3c3d3a', lluvia.choice((.3, .42, .55))))
        e2.chorro(E-d_, remate(E-d_)-.1, lluvia.choice((.3, .5, .8, 1.5, 2.4)), lluvia.uniform(.05, .17), tinte, .03+.0003*k)
    lluvia.setstate(previo)
    for k in range(12):
        u = lluvia.uniform(.4, 11)
        e2.chorro(u, 16.0, lluvia.uniform(.5, 1.8), lluvia.uniform(.08, .26), hx(blend(cal[1], '4a4a46', lluvia.choice((.18, .3)))), .008+.0005*k)
    b.near.bar(hx('b3aca0'), f.at(6, 0, -8.5)[:2], f.a, .8, .6, b.floor+17.8, b.floor+20.0)
    b.near.bar(hx('7a746a'), f.at(6, 0, -8.5)[:2], f.a, .95, .75, b.floor+20.0, b.floor+20.1)


def casa_preciado():
    """w1272583931: rebuilt two-storey corner with sage stone quoins and a bowed balcony."""
    b = Casa('w1272583931', 'Casa Preciado', 7.95, hx('f1efe2'), (0, .5))
    n, ch, e = b.cara(0), b.cara(1), b.cara(2)
    salvia, caoba, crema, hierro = hx('b8b5a2'), hx('8a3a22'), hx('d9d6c6'), ('Metal', '20242a')
    vidrio = ('Glass', '35424a')
    # Narrow panels: a spear, a centre rosette and four pairs of scrolls.
    motivo = [*espejo([rizo(-.072, .64, .062, .0, 1.1, 6), rizo(-.072, .36, .062, .0, -1.1, 6), rizo(-.08, .84, .05, .25, -.7, 5), rizo(-.08, .16, .05, -.25, .7, 5),
                       [(0, .43), (-.05, .5), (0, .57)], rizo(-.27, .93, .045, -.25, .6, 4)]), [(0, .02), (0, .98)]]

    def puerta(f, c, w=1.32):
        a, d, y = vano(f, c, w, 3.1, w/2, None, caoba, vidrio, 1, 2, .2, rayos=7, hueco=.34, margen=.3, n=12, m=.11)
        sillares(f, a, d, y, 3.1, w/2, salvia)

    def nicho(f, c, w, ranura=False):
        f.abrir(c-w/2, c+w/2, 4.8, 7.45, 0, 0, False)
        f.quad(tono(b.wall, .97), c-w/2, c+w/2, 4.8, 7.45, -.09)
        if ranura:
            f.quad(HUECO, c-w/2+.06, c+w/2-.06, 7.14, 7.4, -.08, b.near)

    def losa(f, plan, y=4.7):
        b.prisma(b.core, crema, plan, y-.13, y)
        b.prisma(b.muro, tono(crema, .95), plan.buffer(-.06, join_style='mitre'), y-.25, y-.13)
        g = b.borde(plan, .06)
        reja(g, hierro, y, 1.02, .8, motivo, (.0, .14, .28, .72, .86), poste=2.6, ancho=.016)
        return g

    def mensula(f, u, y=4.45, fondo=.85, w=.3, k=1):
        f.perfil(crema, u-w/2, u+w/2, [(d, y-k*v) for d, v in ((0, 0), (0, .62), (.1, .68), (.2, .58), (.2, .42), (fondo*.55, .36), (fondo*.8, .3), (fondo*.95, .18), (fondo*.9, 0))])
    W = n.width
    for t in (.28, .72):
        puerta(n, t*W)
        nicho(n, t*W, 1.3)
    for u in (.07*W, .5*W, .95*W):
        farol(n, u, 2.95, hierro, modo='caja', luz=('Glass', '3a4247'))
    losa(n, b.vuelo([(0, .35, W-.12)], 1.0))
    for u in reparto(.75, W-.5, 1.75):
        mensula(n, u)
    # Chamfer: one wide glazed door under a balcony that swells in plan.
    C = ch.width
    a, c = C/2-2.0, C/2+2.0
    y = ch.pie(a, c, .08)
    # Side light, two leaves, side light. Only the two posts cross into the transom.
    H, T, lado = 4.25, 3.38, 1.0
    ch.abrir(a, c, y, H)
    ch.quad(vidrio, a, c, y, H, -.34)
    postes = (a+lado, c-lado)
    for u in (a+.05, *postes, c-.05):
        ch.box(caoba, u-.07 if u > a+.1 else a, u+.07 if u < c-.1 else c, y, H, -.34, -.2, b.near)
    ch.box(caoba, a, c, T, T+.15, -.34, -.19, b.near)
    ch.box(caoba, a, c, H-.1, H, -.34, -.2, b.near)
    barrote = ('Metal', '2a3033')
    for s, t in ((a+.12, postes[0]-.07), (postes[0]+.07, C/2-.005), (C/2+.005, postes[1]-.07), (postes[1]+.07, c-.12)):
        for p, q in ((s, s+.1), (t-.1, t)):
            ch.box(caoba, p, q, y, T, -.34, -.25, b.near)
        for v, w in ((y, .2), (1.28, .13), (T-.11, .11)):
            ch.box(caoba, s+.1, t-.1, v, v+w, -.34, -.26, b.near)
        m = 2 if t-s < .7 else 3
        for k in range(1, m):
            u = s+.1+(t-s-.2)*k/m
            ch.quad(barrote, u-.011, u+.011, y+.2, T-.1, -.325, b.near)
        for lo, hi, m in ((y+.2, 1.28, 3), (1.41, T-.11, 5)):
            for k in range(1, m):
                v = lo+(hi-lo)*k/m
                ch.quad(barrote, s+.1, t-.1, v-.011, v+.011, -.326, b.near)
    for u in (C/2-.07, C/2+.04):
        ch.box(('Metal', '9a8450'), u, u+.03, 1.0, 1.2, -.25, -.2, b.near)
    umbral(ch, a, c, y, .34, hx('a8a698'))
    sillares(ch, a, c, y, 3.94, 0, salvia)
    nicho(ch, C/2, 1.9)
    for u in (a-.62, c+.62):
        farol(ch, u, 2.6, hierro, modo='caja', luz=('Glass', '3a4247'))
    panza = Polygon([ch.at(u, 0, d)[:2] for u, d in [(.45, -.001)]+[(.45+(C-.9)*k/10, .5+.72*sin(pi*k/10)) for k in range(11)]+[(C-.45, -.001)]])
    losa(ch, panza.difference(b.shape))
    for u in (C/2-2.2, C/2+2.2):
        mensula(ch, u, 4.45, .9, .36, .72)
    # Calle 7a: five arches, two balconies and the white props of the works.
    L = e.width
    ejes = [t*L for t in (.10, .29, .50, .68, .87)]
    for u in ejes:
        puerta(e, u)
        nicho(e, u, 1.25, True)
    for s, t in ((ejes[0]-1.3, ejes[1]+1.3), (ejes[2]-1.3, L-.25)):
        losa(e, b.vuelo([(2, s, t)], .95))
        for u in reparto(s+.4, t-.4, 2.1):
            mensula(e, u, fondo=.8)
    for u in (ejes[0]+1.5, ejes[1]+2.0, ejes[2]+1.65, ejes[3]+1.75):
        farol(e, u, 2.85, hierro, modo='caja', luz=('Glass', '3a4247'))
    acero = ('Metal', 'e4e5e0')
    for u in (1.0, 4.9, 9.8, 14.7, 19.3, 23.6):
        e.box(acero, u-.06, u+.06, e.acera(u, 1)-.1, 4.15, .98, 1.1, b.near, True)
        e.box(hx('a8a698'), u-.16, u+.16, e.acera(u, 1)-.1, e.acera(u, 1)+.03, .88, 1.2, b.near)
    e.box(acero, .6, 24.2, 4.05, 4.18, .98, 1.1, b.near, True)
    for u in (4.9, 14.7):
        e.box(acero, u-.05, u+.05, 4.05, 4.15, 0, 1.0, b.near)
    for p, q in (((24.1, e.acera(24, 1)-.1, 1.05), (24.1, 7.1, .9)), ((24.1, 7.1, .9), (23.3, 4.15, 1.04)), ((24.1, 7.0, .9), (21.0, 6.5, .06))):
        b.near.tube(acero, [e.at(*p), e.at(*q)], .07, 4)
    for f in (n, ch, e):
        f.cerrar(b.wall, 7.95, hueco=.34)
        # The plinth runs behind the toothed stones, right up to each jamb.
        guarda, f.vanos = f.vanos, [(*v[:5], 0) for v in f.vanos]
        f.zocalo(salvia, .55, grueso=.032)
        f.vanos = guarda
        for v in (4.58, 4.7):
            for s, t in f.libres(0, f.width, v, v+.05):
                f.box(tono(b.wall, .96), s, t, v, v+.05, 0, .035, b.near)
    b.cuerpo(7.95, tapa=hx('a5a49c'))
    b.parapeto(b.wall, 7.95, 8.55, .22, hx('c9cabf'))
    # Inferred roof: pale membrane, a raised patio light and quiet plant.
    b.near.bar(hx('cfd0c8'), e.at(12, 0, -6)[:2], e.a, 4.2, 2.6, b.floor+7.95, b.floor+8.4)
    b.near.bar(('Glass', '5d7178'), e.at(12, 0, -6)[:2], e.a, 3.9, 2.3, b.floor+8.4, b.floor+8.5)
    for u, d in ((6.0, 7.2), (7.6, 7.2), (18.2, 7.4)):
        b.equipo(e, u, d, 7.9)
    b.near.bar(b.wall, e.at(3.4, 0, -8.6)[:2], e.a, 2.4, 2.2, b.floor+7.95, b.floor+10.3)
    b.near.bar(hx('b2b2a8'), e.at(3.4, 0, -8.6)[:2], e.a, 2.7, 2.5, b.floor+10.3, b.floor+10.42)


def casa_galo():
    """w1591810824: low flat openings under two deep white balconies and a boarded eave."""
    b = Casa('w1591810824', 'Casa Galo Martinez', 8.6, hx('e0dbc6'), (0, .5))
    f = b.cara(0)
    W, blanco, negro, hierro = f.width, hx('e6e3da'), hx('1f1d1b'), ('Metal', '1c2226')
    for s, t in ((.3, 2.7), (4.2, 6.8), (8.6, 11.1)):
        y, c = f.pie(s, t, .04), (s+t)/2
        f.abrir(s, t, y, 2.62)
        f.quad(tono(b.wall, .8), s, t, y, 2.62, -.44)
        umbral(f, s, t, y, .44, hx('a39f94'))
        f.box(negro, c-.86, c+.86, y, 2.6, -.44, -.36, b.near)
        for k in (0, 1):
            hoja(f, c-.78+k*.79, c-.01+k*.79, y+.03, 2.5, -.355, negro, ('Glass', '2b2f2c'), 1, 3, .34)
    for u in (.55*.3, 3.45, 7.7, 11.75):
        farol(f, max(.2, u), 2.5, hierro, modo='grande')
    placa(f, 7.1, 1.7, .5, .42, NEGRO, .05)
    # Large street lantern on a long arm at the east end.
    f.box(hierro, .03, .1, 2.9, 3.65, 0, .04, b.near)
    f.fleje(hierro, .07, [(.03, 3.0), (.35, 3.12), (.7, 3.02), (.98, 3.16)], .05)
    f.fleje(hierro, .07, [(.03, 3.5), (.3, 3.42), (.5, 3.2), (.4, 3.08), (.28, 3.16)], .03)
    farol(f, .07, 2.95, hierro, .98, .62)
    for piso, sp in ((4.15, 7.0), (8.75, 11.3)):
        for c, w in ((1.5, 1.35), (5.5, 1.5), (9.9, 1.35)):
            a, d, y = vano(f, c, w, sp, 0, piso, hx('e4e4de'), ('Glass', '3a4446'), 2, 3, .26, .5, 3, hueco=.28, margen=.16)
            f.casing(blanco, a, d, piso, sp, 0, .16, .05, sill=False, hood='flat')
        for u in (3.5, 7.7):
            farol(f, u, piso+2.1, hierro, modo='grande')
    f.cerrar(b.wall, 12.95, hueco=.28)
    eses_ = espejo([[(-.03, .05), (-.2, .18), (-.24, .38), (-.08, .5), (-.05, .66), (-.16, .82), (-.27, .74), (-.24, .62)],
                    rizo(-.13, .28, .07, .25, -.7, 6), [(0, .05), (0, .95)], rizo(-.07, .9, .045, 0, 1, 5)])
    barrotes = espejo([[(-.07, 0), (-.07, 1)], [(-.21, 0), (-.21, 1)], [(-.25, .5), (-.17, .5)], [(-.11, .5), (-.03, .5)]])
    for y in (4.15, 8.75):
        plan = b.vuelo([(0, .04, W-.04)], 1.25)
        # Soft plaster scroll: a roll at the wall, a slim neck and a fuller roll in front.
        consola = [(0, y-.35), (0, y-.7)]+[(.13+.12*cos(t), y-.68+.13*sin(t)) for t in (-2.2, -1.5, -.8, 0, .8)]+[(.34, y-.5), (.5, y-.47), (.62, y-.5)]
        consola += [(.82+.15*cos(t), y-.5+.13*sin(t)) for t in (-2.3, -1.6, -.9, -.2, .5)]+[(.96, y-.35)]
        for h0, h1, e in ((0, .13, 0), (.13, .24, .06), (.24, .35, .13)):
            b.prisma(b.muro, tono(blanco, 1-.03*h0), plan.buffer(-e, join_style='mitre') if e else plan, y-h1, y-h0)
        g = b.borde(plan)
        reja(g, hierro, y, 1.0, .58, (tuple(eses_), tuple(barrotes)), (0,), poste=3.1, ancho=.018)
        for u in (.35, 1.9, 2.25, 4.0, 5.6, 7.1, 7.45, 9.2, 10.7, 12.0):
            f.perfil(tono(blanco, .97), u-.1, u+.1, consola)
        for u in (.08, 6.3, W-.08):
            f.fleje(hierro, u, [(1.16, y+1.0), (1.14, y+1.5), (.98, y+1.72), (.8, y+1.66), (.74, y+1.5)], .026)
        for u in (.5, 3.4, 8.0, 11.6):
            helecho(f, u, y+.25, .95, 9, .4)
    frente = b.ala(f, -1, W+1, -1, 15.2)
    fondo = b.shape.difference(frente)
    fondo = max(polygons(fondo), key=lambda g: g.area)
    atras, corte = virtual(b, f, 'atras', 0, W, 0, 15.2), b.edges[4]
    pardo = hx('5b473e')
    b.cubierta(TEJAS, frente, [(f, 13.0, .38, 1.0), (atras, 12.5, .3, .3)], pared=12.5, soffit=hx('6d4a38'), fascia=pardo, gable=hx('d2d0c2'), lados={0: b.wall})
    canes(f, .1, W-.1, 12.88, .38, .96, pardo, .8, .08, .1)
    for u in reparto(.5, W-.5, 1.9):
        f.fleje(hierro, u, [(.02, 11.95), (.35, 12.1), (.94, 12.46)], .03)
    sur = b.cara(4)
    crema = hx('e2dcc4')
    patio(sur, crema, 8.5, (0, 4.15), (2.0, 6.2, 10.4), 1.3, 2.55, hx('4a3a2e'), blanco, rows=4)
    plan = b.vuelo([(4, .05, sur.width-.05)], 1.1)
    g = balcon(b, sur, plan, 4.1, blanco, .16, .1)
    reja(g, hierro, 4.1, 1.0, .58, barrotes, (0,), poste=3)
    for u in reparto(.4, sur.width-.4, 2.3):
        sur.perfil(blanco, u-.1, u+.1, [(0, 3.84), (0, 3.4), (.15, 3.4), (.9, 3.74), (.9, 3.84)])
    for u in (1.0, 4.1, 8.4):
        helecho(sur, u, 4.35, .9, 9, .42)
    b.cubierta(TEJAS, fondo, [(sur, 8.6, .22, .7)], pared=8.5, gable=crema, soffit=hx('6d4a38'), fascia=pardo)
    b.cuerpo(12.5, frente, color=hx('d2d0c2'))
    b.cuerpo(8.5, fondo, color=crema)
    for u in (3, 9):
        b.edges[4].mancha(u, 8.4, .9, .6, hx('a59d80'))


def casa_cattan():
    """w301268866: marble shopfront, one huge half-round window and a heavy pink balcony."""
    b = Casa('w301268866', 'Casa Cattan', 10.5, hx('d3b3aa'), (6, .5))
    f = b.cara(6)
    W, rosa, marmol, negro, hierro = f.width, b.wall, hx('e2d2b6'), ('Metal', '1f2326'), ('Metal', '1c2023')
    gris, fuerte, cremoso, verde = hx('8d9497'), hx('c99f97'), hx('e5dcc9'), hx('5d6660')
    luna = ('Glass', '4b5d66')
    # Folding shopfront, one leaf open.
    s, t = 1.35, 7.3
    y = f.pie(s, t, .04)
    f.abrir(s, t, y, 4.2)
    f.quad(('Glass', '20282a'), s, t, y, 4.2, -.4)
    umbral(f, s, t, y, .4, hx('b9ad97'))
    f.box(negro, s, t, 2.95, 3.12, -.4, -.22, b.near)
    f.box(negro, s, t, 4.1, 4.2, -.4, -.26, b.near)
    f.quad(luna, s, t, 3.12, 4.1, -.36, b.near)
    for k in range(5):
        u = s+(t-s)*k/4
        f.box(negro, min(t-.09, max(s, u-.045)), min(t, max(s+.09, u+.045)), y, 4.2, -.4, -.24, b.near)
    w = (t-s)/8
    for k in range(8):
        if k in (3, 4):
            continue
        hoja(f, s+k*w+.02, s+(k+1)*w-.02, y+.03, 2.94, -.33, negro, ('Glass', '3a4a4f'), 1, 2, .17, .06)
    for u in (s+3*w, s+5*w-.06):
        f.box(negro, u, u+.06, y+.03, 2.94, -.35, .22, b.near, True)
    # Marble piers on dark feet, pink panel with a blank plaque.
    for p, q in ((0, 1.3), (8.0, 9.0)):
        f.box(marmol, p, q, y-.3, 4.3, 0, .07)
        f.box(verde, p, q, min(f.acera(p), f.acera(q))-.2, .5, 0, .1)
        for v in (1.35, 2.2, 3.05, 3.75):
            f.quad(tono(marmol, .82), p+.01, q-.01, v, v+.015, .075, b.near)
        f.quad(tono(marmol, .9), (p+q)/2-.01, (p+q)/2+.01, .5, 4.3, .075, b.near)
    placa(f, 7.65, 3.2, .26, .5, NEGRO, .05)
    # Projecting pink pier with its dark twin fire outlet.
    pilar, bronce = tono(rosa, 1.04), ('Metal', '4a2d28')
    f.box(pilar, 7.38, 7.94, min(f.acera(7.3), f.acera(8))-.2, 1.24, 0, .4)
    f.box(tono(rosa, .94), 7.36, 7.96, 1.24, 1.3, 0, .43, b.near)
    b.near.tube(bronce, [f.at(7.72, 1.0, .4), f.at(7.72, 1.0, .52)], .05, 6)
    b.near.tube(bronce, [f.at(7.72, 1.0, .4), f.at(7.72, 1.0, .415)], .1, 8)
    for q in (-.1, .1):
        b.near.tube(bronce, [f.at(7.72, 1.0, .5), f.at(7.72+q, 1.0, .6)], .038, 6)
        b.near.tube(bronce, [f.at(7.72+q*.9, 1.0, .59), f.at(7.72+q*1.25, 1.0, .635)], .055, 6)
    # Blank grey fascia, rosettes, cornice and gooseneck lamps.
    f.box(gris, 0, 9.0, 4.3, 5.1, -.5, .12, b.core)
    for v in (4.34, 5.02):
        f.box(tono(gris, 1.18), .05, 8.95, v, v+.035, .12, .145, b.near)
    for u in (.75, 8.35):
        disco(f, u, 4.7, .17, hx('c9c4b4'), hx('a9a595'), .17, 10)
    for v, h, e in ((5.1, .1, .16), (5.2, .1, .26), (5.3, .1, .34)):
        f.box(cremoso, 0, 9.0, v, v+h, 0, e)
    for u in reparto(1.5, 7.4, 1.2):
        f.fleje(hierro, u, [(.34, 5.42), (.42, 5.85), (.62, 6.05), (.86, 5.98), (.95, 5.75)], .035)
        x, z, h = f.at(u, 5.5, .97)
        b.near.post(('Metal', '6d7274'), (x, z), (x, z), h, h+.24, .15, .03, 7)
    # Half-round window.
    a, c, sp, r = 1.35, 7.3, 5.42, 2.95
    f.abrir(a, c, sp, sp+.05, r, .5)
    f.fill(luna, a, c, sp, sp+.05, r, -.34, n=20)
    for k in range(21):
        u = a+.06+(c-a-.12)*k/20
        f.box(negro, u-.018, u+.018, sp, alto_arco(a, c, sp+.05, r, u)-.02, -.34, -.3, b.near)
    for v in (sp, sp+1.95):
        m = (c-a)/2*sqrt(max(0, 1-((v-sp)/r)**2))
        f.box(negro, (a+c)/2-m+.02, (a+c)/2+m-.02, v, v+.08, -.34, -.27, b.near)
    cinta(f, negro, arc(a+.04, c-.04, sp+.05, r-.04, 20), .08, -.28)
    arquivolta(f, a, c, sp+.05, r, ((0, .5, .035),), tono(rosa, 1.05), n=20)
    for k in range(1, 20):
        q = pi*k/20
        m, e = (a+c)/2, (c-a)/2
        cinta(f, tono(rosa, .87), [(m-(e+o)*cos(q), sp+.05+(r+o)*sin(q)) for o in (.02, .5)], .018, .04)
    # West bay: carved door, pediment, slim arched window between two scroll corbels.
    f.box(marmol, 9.0, 9.35, y-.3, 4.9, 0, .09)
    f.box(marmol, 12.5, W, y-.3, 4.9, 0, .09)
    for p, q in ((9.0, 9.35), (12.5, W)):
        f.box(verde, p, q, min(f.acera(p), f.acera(q))-.2, .5, 0, .12)
    a, c, y = vano(f, 10.6, 1.25, 3.3, 0, None, hx('3a2620'), DARK, 1, 1, .99, .5, 2, hueco=.36, hojas=1, margen=.42)
    talla = Random(12)
    for p, q in ((a-.42, a), (c, c+.42)):
        f.box(fuerte, p, q, y, 3.3, 0, .1)
        follaje(f, fuerte, p+.03, q-.03, y+.3, 3.3, .1, talla)
    f.box(fuerte, a-.42, c+.42, 3.3, 3.75, 0, .1)
    follaje(f, fuerte, a-.39, c+.39, 3.32, 3.73, .1, talla)
    m = (a+c)/2
    bloque(f, rosa, [(a-.5, 3.86), (c+.5, 3.86), (m, 4.5)], 0, .16)
    f.box(cremoso, a-.56, c+.56, 3.75, 3.87, 0, .26, b.near)
    for q in (1, -1):
        cinta(f, cremoso, [(m, 4.56), (m+q*((c-a)/2+.56), 3.9)], .09, .22)
        bloque(f, cremoso, [(m, 4.52), (m, 4.62), (m+q*((c-a)/2+.56), 3.97), (m+q*((c-a)/2+.56), 3.87)], .1, .26)
    for v, h, e, col in ((4.9, .2, .1, cremoso), (5.1, .12, .16, gris), (5.22, .2, .22, cremoso)):
        f.box(col, 9.0, W, v, v+h, 0, e)
    a, c = 10.4, 11.4
    f.abrir(a, c, 5.75, 8.1, .5, .16)
    f.fill(luna, a, c, 5.75, 8.1, .5, -.3, n=10)
    for u in (a+.02, (a+c)/2, c-.02):
        f.box(negro, u-.025, u+.025, 5.75, alto_arco(a, c, 8.1, .48, min(c-.05, max(a+.05, u))), -.3, -.25, b.near)
    for v in (5.75, 6.55, 7.35, 8.1):
        f.box(negro, a, c, v, v+.05, -.3, -.24, b.near)
    arquivolta(f, a, c, 8.1, .5, ((0, .16, .07),), tono(rosa, 1.05), 5.75, 10)
    voluta = [(0, 6.2), (.14, 6.24), (.24, 6.5), (.2, 6.95), (.3, 7.6), (.55, 8.15), (.85, 8.5), (.98, 9.0), (.86, 9.5), (1.0, 9.9), (1.12, 10.3), (0, 10.3)]
    for u in (9.75, 12.05):
        f.perfil(fuerte, u-.24, u+.24, voluta)
        for q0, v, rr, e in ((.55, 8.95, .44, .3), (.16, 6.55, .2, .28), (.72, 9.85, .26, .28)):
            f.perfil(tono(fuerte, 1.06), u-e, u+e, [(q0+rr*cos(2*pi*k/12), v+rr*sin(2*pi*k/12)) for k in range(12)])
        for q in (-1, 1):
            cinta_lado = [(.55+p, 8.95+v) for p, v in rizo(0, 0, .36, 0, 1.6, 12, .2)]
            for p0, p1 in zip(cinta_lado, cinta_lado[1:]):
                b.near.face(tono(fuerte, .82), *[f.at(u+q*.306, v, d) for d, v in (p0, p1, (p1[0]*.9+.055, p1[1]*.9+.895), (p0[0]*.9+.055, p0[1]*.9+.895))])
    # Ashlar joints over the pink plaster.
    f.vanos.append((.0, 9.02, 0, 5.4, 0, 0))
    f.vanos.append((9.5, 10.02, 6.1, 10.3, 0, 0))
    f.vanos.append((11.8, 12.3, 6.1, 10.3, 0, 0))
    f.vanos.append((9.0, W, 0, 5.4, 0, 0))
    f.juntas(tono(rosa, .84), 5.5, 10.2, .52, 0, 0, W)
    del f.vanos[-4:]
    # Third floor behind the balcony (inferred doors).
    for u in (1.7, 4.9, 8.1, 11.0):
        a, c, y = vano(f, u, 1.25, 12.75, .35, 10.7, hx('3a2a24'), DARK, 2, 3, .28, 0, 3, hueco=.3, margen=.2, n=8)
        f.casing(fuerte, a, c, 10.7, 12.75, 0, .2, .06, .35, True, False, n=8)
    for u in (3.3, 6.5, 9.6):
        farol(f, u, 12.3, hierro, modo='doble')
    f.cerrar(rosa, 14.45, hueco=.34)
    plan = union_all([b.vuelo([(6, .04, W-.04)], 1.2), b.zona(f, (9.15, 0), (W-.04, 0), (W-.04, 1.42), (9.15, 1.42)).difference(b.shape)])
    plan = max(polygons(plan.buffer(.001)), key=lambda g: g.area)
    for h0, h1, e in ((0, .12, 0), (.12, .24, .06), (.24, .4, .12)):
        b.prisma(b.muro, cremoso if e else tono(cremoso, .97), plan.buffer(-e, join_style='mitre') if e else plan, 10.7-h1, 10.7-h0)
    for p, q in zip((.4, 1.85, 3.35, 4.85, 6.35, 7.85), (1.85, 3.35, 4.85, 6.35, 7.85, 9.2)):
        for e, col in ((.25, tono(cremoso, .86)), (.36, tono(cremoso, 1.04))):
            b.near.face(col, *[f.at(u, 10.29-(.36-e)*.05, d) for u, d in ((p+e, .2+e-.25), (q-e, .2+e-.25), (q-e, 1.2-e+.05), (p+e, 1.2-e+.05))])
    for u in (.4, 1.85, 3.35, 4.85, 6.35, 7.85):
        f.perfil(fuerte, u-.17, u+.17, [(0, 10.3), (0, 9.72), (.12, 9.66), (.3, 9.78), (.75, 9.88), (.98, 9.98), (1.05, 10.12), (1.0, 10.3)])
    g = b.borde(plan)
    flor = espejo([[(-.04, .04), (-.2, .12), (-.28, .32), (-.2, .5), (-.06, .46), (-.1, .32), (-.17, .34)],
                   [(-.03, .5), (-.18, .58), (-.25, .76), (-.15, .9), (-.05, .8), (-.11, .7)], [(0, .03), (0, .97)]])
    flor += [rizo(0, .52, .075, 0, 1, 8, 1)]
    reja(g, hierro, 10.7, 1.0, .68, flor, (0, .1, .9), poste=2.9, ancho=.02)
    for u, d in ((.7, .9), (3.1, .95), (6.6, .9), (9.9, 1.1), (12.3, 1.1)):
        helecho(f, u, 11.0, d, 10, .46)
    # Roofs and blind side wall toward the playground.
    frente = b.ala(f, -2, W+2, -1, 19.35)
    fondo = max(polygons(b.shape.difference(frente)), key=lambda g: g.area)
    crema, pardo = hx('e2d8c4'), hx('6a5250')
    atras = virtual(b, f, 'atras', 0, W, 0, 19.35)
    b.cubierta(TEJAS, frente, [(f, 14.5, .36, 1.3), (atras, 14.0, .26, .35)], pared=14, soffit=hx('77605c'), fascia=pardo, gable=crema, lados={6: rosa, 5: crema})
    canes(f, .1, W-.1, 14.4, .36, 1.24, pardo, .7, .09, .11)
    o = b.edges[5]
    o.quad(rosa, .0, 2.0, b.base, 14.0, .012, b.core)
    o.box(tono(crema, .9), 2.0, 2.12, -.6, 14.3, 0, .1, b.near)
    for u in (6.5, 11.8):
        o.quad(HUECO, u-.35, u+.35, 11.6, 12.3, .014, b.near)
        o.casing(tono(crema, .9), u-.35, u+.35, 11.6, 12.3, 0, .07, .04)
    for u, y in ((4, 15.6), (9, 16.4), (14, 15.2), (17, 14.6)):
        o.mancha(u, y, 1.4, 1.1, hx('9a917f'), pared=crema, fuerza=.45)
    # Plain pilaster over the joint between the four-storey and the three-storey part.
    o.box(crema, o.width-.32, o.width+.05, b.base, 13.95, -.05, .05, b.core, True)
    o.box(('Metal', '8d8f8a'), 15.4, 15.5, -.6, 14.2, .01, .11, b.near)
    sur1, sur2 = b.cara(2), b.cara(3)
    for p, us in ((sur1, (1.35, 3.5)), (sur2, (1.5, 4.1, 6.6))):
        patio(p, crema, 10.35, (0, 3.9, 7.2), us, 1.1, 2.4, hx('3f5a50'), hx('efe7d6'), rows=3, ventanas=((0, 1),))
    plan1 = b.vuelo([(2, .02, sur1.width-.02)], 1.0)
    plan2 = b.vuelo([(3, .02, sur2.width-.02)], 1.0)
    for y in (3.8, 7.1):
        for p, q in ((sur1, plan1), (sur2, plan2)):
            g = balcon(b, p, q, y, hx('cfc3ae'), .14, .08)
            reja(g, hierro, y, .95, .42, espejo([rizo(-.1, .75, .08, 0, .9, 6)]), (0, .5), poste=2.5)
    b.cubierta(TEJAS, fondo, [(sur2, 10.5, .2, .6)], pared=10.35, gable=crema, soffit=hx('77605c'), fascia=pardo)
    b.cuerpo(14, frente, color=crema, lados={5: crema})
    b.cuerpo(10.35, fondo, color=crema)


# Calle 8a and Avenida A ------------------------------------------------------------
def casa_washington():
    """w1590509524: two dark timber verandas under a tiled lean-to, blind north gable."""
    b = Casa('w1590509524', 'Casa Washington', 11.9, hx('e6dcc8'), (0, .5))
    f = b.cara(0)
    W, palo, puerta = f.width, hx('3b2a26'), hx('4a3329')
    ejes = (1.8, 5.9, 10.1, 14.3, 18.6, 22.9, 27.3, 31.6)
    for k, u in enumerate(ejes):
        w = (.95, 1.6, 1.55, 1.3, 1.6, 1.55, 1.6, 1.5)[k]
        if k in (0, 3):
            vano(f, u, w, min(3.15, f.acera(u)+2.85), 0, None, puerta, DARK, 1, 2, .99, .5, 3, hueco=.34, hojas=1 if k == 0 else 2)
        else:
            vano(f, u, w, min(3.15, f.acera(u)+3.0), 0, f.acera(u)+.32, puerta, DARK, 2, 3, .3, .45 if k % 2 else 0, 3 if k % 2 else 0, hueco=.34)
            f.box(hx('b9b09c'), u-w/2-.06, u+w/2+.06, f.acera(u)+.22, f.acera(u)+.32, -.02, .07, b.near)
            f.box(hx('a39a87'), u-w/2, u+w/2, f.acera(u)-.35, f.acera(u)+.22, -.02, .04, b.near)
        if k in (0, 3):
            f.grille(u-w/2+.04, u+w/2-.04, min(3.15, f.acera(u)+2.85)-.5, min(3.1, f.acera(u)+2.8), -.2, .02, IRON, .1)
    for piso in (3.85, 6.75):
        for k, u in enumerate(ejes):
            a, c, y = vano(f, u, 1.1, piso+2.3, 0, piso, puerta, DARK, 1, 3, (.3, .99)[k % 3 == 1], 0, 0, hueco=.3, margen=.09)
            f.casing(palo, a, c, piso, piso+2.3, 0, .09, .03, sill=False)
        for u in (3.9, 12.2, 20.7, 29.4):
            farol(f, u, piso+1.9, IRON, .3, .4)
    f.cerrar(b.wall, 11.9, hueco=.34)
    medios = [.12]+[(p+q)/2 for p, q in zip(ejes, ejes[1:])]+[W-.12]
    for j, piso in enumerate((3.85, 6.75)):
        d = 1.08
        f.box(palo, 0, W, piso-.07, piso, 0, d, b.core)
        f.box(tono(palo, .85), 0, W, piso-.25, piso-.07, d-.14, d, b.near, True)
        for u in reparto(.1, W-.1, 1.07):
            f.box(tono(palo, .9), u-.06, u+.06, piso-.22, piso-.07, 0, d+.14, b.near)
        arriba = (6.5, 8.05)[j]
        for u in medios:
            f.box(palo, u-.07, u+.07, piso, arriba, d-.14, d, b.near, True)
            for s in (-1, 1):
                if 0 < u+s*.5 < W:
                    f.near.face(palo, *[f.at(q, v, d-.07) for q, v in ((u+s*.07, arriba-.5), (u+s*.07, arriba-.38), (u+s*.45, arriba), (u+s*.55, arriba))])
            if not j:
                f.perfil(palo, u-.07, u+.07, [(0, piso-.22), (0, piso-.95), (.12, piso-.95), (.85, piso-.22)])
        f.box(palo, 0, W, arriba-.14, arriba, d-.13, d, b.near, True)
        f.box(palo, 0, W, piso+.93, piso+1.0, d-.12, d-.01, b.near, True)
        f.box(palo, 0, W, piso+.1, piso+.16, d-.1, d-.03, b.near, True)
        n = round(W/.17)
        for i in range(n):
            barra(f, palo, (i+.5)*W/n, piso+.14, piso+.95, d-.06, .032)
        for u0 in (.06, W-.06):
            f.box(palo, u0-.05, u0+.05, piso+.93, piso+1.0, 0, d, b.near, True)
            for q in (.25, .5, .75):
                f.box(palo, u0-.018, u0+.018, piso, piso+.95, d*q-.018, d*q+.018, b.near, True)
        for u in rng.sample(list(reparto(1.2, W-1.2, 1.35)), 15):
            v = rng.choice((1.05, .75, 2.0))
            if j:
                # Under the lean-to the pots stay on the rail, clear of the tiles.
                v = {1.05: .72, .75: .5, 2.0: .62}[v]
            elif v == 2.0:
                f.box(IRON, u-.007, u+.007, piso+v, arriba-.13, d-.057, d-.043, b.near, True)
            helecho(f, u, piso+v, d-.05, 9, .4 if j else .46)
            if rng.random() < .5:
                f.hanging(u-.5, u+.5, piso+.85, d, rng, drop=.8, density=4)
    f.leanto(('Ground', 'c4563a', 'teja'), -.08, W+.08, 9.3, 8.0, 0, 1.38, part=b.core)
    for u in reparto(.15, W-.15, 1.07):
        f.perfil(tono(palo, .9), u-.04, u+.04, [(0, 9.2), (0, 9.08), (1.3, 7.86), (1.3, 7.98)])
    for s, t in f.libres(0, W, -.8, .9):
        f.humedad(b.wall, s+.02, t-.02, rng, .35, 0, .92)
    for u in (4.0, 8.2, 16.4, 25.1, 33):
        f.mancha(u, 11.85, 1.0, .7, hx('a59c88'), fuerza=.4)
    # Steep slope behind the street wall, then a long low one. The north gable shows both.
    atras = virtual(b, f, 'atras', 0, W, 0, 16.28)
    teja = ('Ground', 'b5573b', 'teja')
    perfil = b.cubierta(teja, b.shape, [(f, 11.95, .52, .22), (f, 13.1, .05, 0), (atras, 11.7, .3, .45)], pared=11.65, soffit=hx('6b5142'), fascia=hx('7d5a46'))
    g = b.edges[1]
    N = g.width
    for p, q in zip(reparto(.02, N-.02, 1.6), reparto(.02, N-.02, 1.6)[1:]):
        # Thin coping that rides over the tiles.
        hp, hq = [perfil(*g.at(u, 0, -.05)[:2]) for u in (p, q)]
        b.core.face(hx('cfc5b0'), g.at(q, hq+.17, .05), g.at(p, hp+.17, .05), g.at(p, hp+.17, -.25), g.at(q, hq+.17, -.25))
        for d in (.05, -.25):
            b.core.face(b.wall, g.at(q, hq-.12, d), g.at(p, hp-.12, d), g.at(p, hp+.17, d), g.at(q, hq+.17, d))
    g.box(hx('a9a18f'), N-5.0, N-4.6, 11.9, 12.2, 0, .04, b.near)
    g.quad(HUECO, N-4.95, N-4.65, 11.94, 12.16, .05, b.near)
    for u in (3, 8, 13):
        g.mancha(u, 12.4, 1.1, 1.2, hx('b5aa94'), fuerza=.4)
    # Courtyard side (inferred): the same timber galleries, one bay shorter.
    e1, e2 = b.cara(2), b.cara(3)
    patio(e1, hx('e9dfca'), 11.65, (0, 3.85, 7.2), (2.1, 6.0, 9.9, 13.8, 17.6), 1.15, 2.45, puerta, palo, rows=3, jamba=.08, ventanas=((0, 1), (0, 3)))
    patio(e2, hx('e9dfca'), 11.65, (0, 3.85, 7.2), (2.0, 5.6, 9.3, 13.0), 1.15, 2.45, puerta, palo, rows=3, jamba=.08, ventanas=((0, 2),))
    # One gallery along both walls. Both ends stay clear of the balconies of the hotel and of Casa Cattan.
    largo = Muro(b.muro, b.near, e1.at(e1.width, 0)[:2], e2.at(0, 0)[:2], b.floor).listo(b, -1)
    fin, d, ini = largo.width-1.2, 1.13, 1.12
    plan = max(polygons(b.zona(largo, (ini, -.1), (fin, -.1), (fin, 1.2), (ini, 1.2)).difference(b.shape)), key=lambda q: q.area)
    postes = [ini+.1, 3.8, 7.45, 11.15, 15.05, 19.05, 22.95, 26.85, 30.7, fin-.1]
    for piso, alto in ((3.8, 6.93), (7.15, 10.5)):
        reja(balcon(b, largo, plan, piso, palo, .1, .14, tono(palo, .85)), palo, piso, .95, .36, (), (0, .5), poste=40, ancho=.03)
        pies(b, largo, postes, piso, alto, palo, d=d)
        for u in postes:
            largo.perfil(palo, u-.07, u+.07, [(0, piso-.24), (0, piso-.95), (.12, piso-.95), (.9, piso-.24)])
    # Tiled lean-to over the upper level: every post carries the beam, and boarded cheeks close the ends.
    largo.box(palo, ini, fin, 10.5, 10.665, d-.07, d+.07, b.near, True)
    for u in postes:
        largo.box(palo, u-.05, u+.05, 10.5, 10.62, 0, d, b.near, True)
    for u in (ini, fin-.04):
        largo.perfil(tono(palo, 1.1), u, u+.04, [(0, 10.6), (0, 11.24), (1.16, 10.66), (1.16, 10.6)])
    for u in reparto(ini+.3, fin-.3, 1.07):
        largo.perfil(tono(palo, .9), u-.035, u+.035, [(0, 11.22), (0, 11.1), (1.38, 10.41), (1.38, 10.53)])
    largo.leanto(teja, ini-.06, fin+.06, 11.3, 10.575, 0, 1.45, part=b.core)
    b.cuerpo(11.65, lados={0: b.wall, 1: b.wall, 2: hx('e9dfca'), 3: hx('e9dfca')})


def ruina():
    """w1592932986: roofless shell with three rows of empty openings."""
    b = Casa('w1592932986', 'Ruina de Calle 7a', 11.4, hx('aeaaa0'), (4, .5), sink=.9)
    f = b.cara(4)
    W, cal, G, rng2 = f.width, b.wall, .55, Random(7)
    mampuesto, ladrillo = ('Ground', '8a7259', 'stone'), hx('8a5f4b')
    ejes = [t*W for t in (.17, .50, .83)]
    y0, y1, y2 = f.pie(ejes[0]-.5, ejes[0]+.5, .05), f.pie(ejes[1]-.8, ejes[1]+.8, .36), f.pie(ejes[2]-1, ejes[2]+1, .4)
    huecos = [(ejes[0]-.5, ejes[0]+.5, y0, y0+2.2, 0), (ejes[1]-.8, ejes[1]+.8, y1, y1+3.0, 0), (ejes[2]-1.05, ejes[2]+1.05, y2, y2+3.0, 0)]
    for lo, hi in ((5.0, 7.7), (8.5, 11.0)):
        huecos += [(u-.75, u+.75, lo, hi, 0) for u in ejes]
    f.arcade(cal, 0, W, b.base, 11.4, huecos, 0, G, hx('8d8578'), b.core)
    f.wall(mampuesto, 0, W, b.base, 11.4, [(p, q, r, s) for p, q, r, s, _ in huecos], -G, .001, part=b.core)
    for h in huecos:
        f.vanos.append((*h, 0))

    def corona_rota(g, bajo, alturas, color, d=0, dentro=mampuesto, parte=b.core):
        """Broken wall head, with its thickness."""
        n = len(alturas)-1
        for k in range(n):
            u, v, p, q = g.width*k/n, g.width*(k+1)/n, alturas[k], alturas[k+1]
            parte.face(color, g.at(v, bajo, d), g.at(u, bajo, d), g.at(u, p, d), g.at(v, q, d))
            parte.face(dentro, g.at(u, bajo, d-G), g.at(v, bajo, d-G), g.at(v, q, d-G), g.at(u, p, d-G))
            parte.face(mampuesto, g.at(v, q, d), g.at(u, p, d), g.at(u, p, d-G), g.at(v, q, d-G))
    corona_rota(f, 11.4, [11.7, 11.75, 11.95, 11.8, 12.15, 12.1, 11.75, 11.9, 12.4, 12.35, 12.0, 12.5, 12.75, 12.6, 12.9, 12.7], cal)
    for s, t in ((.1, 3.6), (4.4, 6.3), (8.6, 12.1)):
        for v, h, e in ((11.32, .14, .1), (11.46, .12, .2)):
            f.box(hx('d5d2c8'), s, t, v, v+h, 0, e, b.near)
    # Doors and barred gates.
    a, c = huecos[0][:2]
    f.door(a, c, y0, y0+2.2, 0, .2, hx('4a2a20'), 1, 'plank')
    umbral(f, a, c, y0, .2)
    oxido = hx('3a2b24')
    for a, c, lo, hi, _ in huecos[1:3]:
        n = round((c-a)/.17)
        for i in range(n+1):
            u = a+.03+(c-a-.09)*i/n
            f.box(oxido, u, u+.05, lo, hi, -.22, -.18, b.near, True)
        for v in (lo+.1, (lo+hi)/2+.1, hi-.12):
            f.box(oxido, a, c, v, v+.08, -.24, -.16, b.near, True)
        f.box(hx('463a31'), a-.12, c+.12, hi, hi+.2, -.3, .04, b.near)
        suelo_ = min(f.acera(a), f.acera(c))
        f.box(hx('8f887b'), a-.15, c+.15, suelo_-.2, lo-.17, 0, .62, b.near)
        f.box(hx('9b9486'), a-.08, c+.08, suelo_-.2, lo, -.3, .32, b.near)
    for a, c, lo, hi, _ in huecos[3:]:
        f.box(hx('5a4534'), a-.15, c+.15, hi-.02, hi+.14, -.4, .01, b.near)
        for k in range(3):
            # Short dark marks from the sill, never a full row.
            f.chorro(a+(c-a)*(k+rng2.uniform(.2, .8))/3, lo-.01, rng2.choice((.18, .3, .55)), rng2.uniform(.2, .42), hx(rng2.choice(('a09a8e', 'a39d91', '9a9386'))), .0095+.0005*k)
    # Mottled plaster: joined stains in close tones, dense up to three metres and round the gates.
    bocas = union_all([Polygon([(a, lo), (c, lo), (c, hi), (a, hi)]) for a, c, lo, hi, _ in huecos])
    rejas = union_all([Polygon([(a, lo), (c, lo), (c, hi), (a, hi)]) for a, c, lo, hi, _ in huecos[1:3]])
    lienzo = Polygon([(.01, b.base), (W-.01, b.base), (W-.01, 11.3), (.01, 11.3)]).difference(bocas)

    def sucio(u, y):
        h = y-f.acera(u)
        v = .5*ruido(u+30, y+30, 1.9, 1)+.3*ruido(u+30, y+30, .7, 2)+.2*ruido(u+30, y+30, .28, 3)
        v += .24*max(0, 1-max(0, h-.6)/3.2)-.07*max(0, min(1, (h-4)/2))+.13*max(0, 1-rejas.distance(Point(u, y))/1.3)
        return v+sum(.13*max(0, 1-abs(u-m)/1.1)*max(0, 1-(lo-y)/1.5) for m in ejes for lo in (5.0, 8.5) if 0 < lo-y < 1.5)

    def caida(u, y):
        v = .46*ruido(u+60, y+60, 1.1, 4)+.36*ruido(u+60, y+60, .36, 5)+.18*ruido(u+60, y+60, .17, 9)
        return v+max(.5*max(0, 1-hypot((u-m)/p, (y-n)/q)) for m, n, p, q in ((9.6, 3.9, 1.9, 1.5), (5.6, 3.7, 1.2, 1.5), (10.6, 1.5, .9, 1.5), (14.1, 2.1, .8, 2.0), (.9, 3.7, 1.0, 1.3), (5.9, .9, .7, .9)))
    # Five close tones, so that no stain ends in a hard edge.
    tonos = [(manto(sucio, nivel, 0, W, b.base, 11.3).intersection(lienzo), tinte, d)
             for nivel, tinte, d in ((.47, 'a9a398', .002), (.53, 'a39b8e', .0035), (.59, '9c9182', .005), (.65, '958877', .0065), (.71, '8e7f6c', .008))]
    for zona, tinte, d in tonos:
        pintar(f, hx(tinte), zona, d)
    claro = manto(lambda u, y: .6*ruido(u+90, y+90, 1.5, 6)+.4*ruido(u+90, y+90, .5, 7)+(0 if y > 4.5 else -.3), .58, 0, W, 4, 11.3)
    pintar(f, hx('b3afa5'), claro.intersection(lienzo).difference(tonos[0][0]), .002)
    # Lost plaster: a pale broken rim, and brick courses that stay inside it.
    # A patch without brick inside would read as an empty ring, so only patches that show their courses stay.
    campo = manto(lambda u, y: ruido(u+20, y+20, 1.1, 8), .16, 0, W, b.base, 6.5, .2)
    roto = manto(caida, .78, 0, W, b.base, 6.5, .1, .04, .026).intersection(lienzo)
    roto = union_all([g for g in polygons(roto) if g.area > .45 and g.buffer(-.06).intersection(campo).area > .4*g.area])
    pintar(f, hx('83755f'), roto, .0095)
    fondo_ = roto.buffer(-.03)
    pintar(f, hx('917f6a'), fondo_.simplify(.03), .0105)
    visto = campo.intersection(fondo_.buffer(-.03))
    hiladas(f, visto, rng2, [hx(v) for v in ('8f7a66', '97846f', '867260', '9c8c78')], .0135)
    for s, t in f.libres(.05, W-.05, -.9, .5, .03):
        f.humedad(hx('9c9384'), s, t, rng2, .4, .0095)
    for u in (1.0, 3.9, 9.9, 14.2):
        f.chorro(u, 11.3, rng2.uniform(.9, 2.0), rng2.uniform(.25, .5), hx('9a948a'), .0092)
    placa(f, 4.9, 1.45, .34, .44, hx('2f4f86'))
    for u, y in ((2.1, 5.0), (2.5, 5.0), (7.9, 8.5), (12.7, 5.0), (5.1, 12.0), (10.3, 12.0)):
        mata(f, u, y, -.14, Random(int(u*10)), .34)
    def remiendo(g, u, y, a, c, semilla, d):
        r = Random(semilla)
        ondas = [(k, r.uniform(.08, .22)/k**.5, r.uniform(0, 6.28)) for k in (2, 3, 5)]
        radio = [1+sum(h*sin(2*pi*i/22*k+e) for k, h, e in ondas) for i in range(22)]
        zona = Polygon([(u+a*q*cos(2*pi*i/22), y+c*q*sin(2*pi*i/22)) for i, q in enumerate(radio)]).buffer(0)
        pintar(g, hx('8f8068'), zona, d+.005)
        hiladas(g, zona.buffer(-.02), r, [hx(v) for v in ('8a5f4b', '7d5644', '93695a')], d+.011)
    remiendos = {0: ((.16, .5, 1.5, .55), (.47, 1.3, .55, .95), (.79, .4, .9, .4)), 2: ((.24, .45, 1.15, .38), (.71, 1.1, .5, .8)), 3: ((.33, .9, .7, .9), (.8, .5, 1.2, .35))}
    # Other walls: rubble and brick, lower toward the courtyard. Set back a hair from the neighbours.
    for i, hondo, tramo in ((0, -.04, (10.6, 11.4)), (2, -.04, (8.2, 10.4)), (3, -.04, (11.0, 12.1))):
        g = b.edges[i]
        b.done.add(i)
        n = max(4, round(g.width/1.1))
        alt = [rng2.uniform(*tramo) for _ in range(n+1)]
        corona_rota(g, b.base, alt, ('Ground', '7b6a55', 'stone'), hondo, ('Ground', '92795f', 'stone'))
        # Brick repairs stay below the broken head, on both faces of the wall. Each has its own outline.
        dentro_ = virtual(b, g, 'atras', 0, g.width, 0, G-hondo)
        for k, (t, baja, a, c) in enumerate(remiendos[i]):
            u = t*g.width
            tope_ = min(alt[max(0, int((u-a)/g.width*n))], alt[int(u/g.width*n)], alt[min(n, int((u+a)/g.width*n)+1)])
            remiendo(g, u, tope_-baja-c, a, c, 10*i+k, hondo)
            remiendo(dentro_, g.width-u, tope_-baja-c, a*.8, c*1.15, 10*i+k+5, 0)
    g = b.edges[1]
    b.done.add(1)
    L = g.width
    hs = [(t*L-.75, t*L+.75, lo, hi, 0) for t in (.17, .5, .83) for lo, hi in ((g.acera(t*L)+.05, 3.0), (4.8, 6.9))]
    g.arcade(mampuesto, 0, L, b.base, 7.0, hs, 0, G, ladrillo, b.core)
    g.wall(mampuesto, 0, L, b.base, 7.0, [h[:4] for h in hs], -G, .001, part=b.core)
    corona_rota(g, 7.0, [7.3, 7.9, 8.3, 7.6, 7.2, 7.5, 8.6, 9.0, 8.2, 7.4, 7.15, 7.6], mampuesto)
    # Earth floor, fallen stone, weeds and the last joists.
    piso = max(f.acera(0), f.acera(W), g.acera(0), g.acera(L))+.02
    b._top(('Ground', '6e644f', 'soil'), b.shape.buffer(-.3), b.floor+piso, b.core)
    dentro = b.shape.buffer(-1.6)
    w0, n0, e0, s0 = dentro.bounds
    for k in range(26):
        x, z = rng2.uniform(w0, e0), rng2.uniform(n0, s0)
        if dentro.contains(Point(x, z)):
            r = rng2.uniform(.15, .5)
            b.near.post(mampuesto if k % 3 else ladrillo, (x, z), (x+.1, z), b.floor+piso-.02, b.floor+piso+r*.8, r, r*.35, 5, False)
            for _ in range(4):
                t, q = rng2.uniform(0, 6.28), rng2.uniform(.5, 1.5)
                p = (x+cos(t)*.6, z+sin(t)*.6)
                b.near.face(('Ground', rng2.choice(('55702f', '6f8a3d', '40592a')), 'plain'), (p[0]-.16, p[1], b.floor+piso), (p[0]+.16, p[1], b.floor+piso), (p[0]+.3*cos(t), p[1]+.3*sin(t), b.floor+piso+q))
    for u in (3.4, 5.2, 9.2, 10.4):
        f.box(hx('4b3b2e'), u-.1, u+.1, 4.6, 4.82, -2.6-.3*(u % 2), -.5, b.near, True)


def miles_hueco(f, c, y0, tope, marco, tipo, blanco, celosia=False, suelto=False):
    """Hotel bay: slate surround, white lattice transom, two leaves with arched panes."""
    w, calle = 1.56, y0 is None
    a, d = c-w/2, c+w/2
    y = f.pie(a, d, .05) if calle else y0
    f.abrir(a, d, y, tope, 0, .36)
    f.quad(('Glass', '2c3638'), a, d, y, tope, -.34)
    lo = tope-.72
    liston(f, blanco, a, a+.07, y, tope, -.34, -.24)
    liston(f, blanco, d-.07, d, y, tope, -.34, -.24)
    liston(f, blanco, a, d, tope-.06, tope, -.34, -.24)
    if celosia:
        for k in range(4):
            p, q = y+(tope-y)*k/4, y+(tope-y)*(k+1)/4
            liston(f, blanco, a, d, p, p+.07, -.34, -.27)
            for s, t in ((a, (a+d)/2), ((a+d)/2, d)):
                cinta(f, blanco, [(s, p), (t, q)], .06, -.29)
                cinta(f, blanco, [(s, q), (t, p)], .06, -.287)
        f.quad(blanco, c-.04, c+.04, y, tope, -.28, f.near)
    else:
        liston(f, blanco, a, d, lo-.1, lo, -.34, -.22)
        n = 4
        for k in range(n):
            u, r = a+.07+(w-.14)*(k+.5)/n, (w-.14)/n/2
            for v in (lo+.18, lo+.5):
                cinta(f, blanco, [(u+r*cos(pi*i/3), v+.155*sin(pi*i/3)) for i in range(7)], .036, -.3)
                if y > 9:
                    continue
                cinta(f, blanco, [(u-r, v-.16), (u+r, v+.16)], .028, -.302)
                cinta(f, blanco, [(u-r, v+.16), (u+r, v-.16)], .028, -.301)
        for k in (0, 1):
            s = a+.075+k*(w-.15)/2
            hoja(f, s, s+(w-.15)/2-.01, y+.02, lo-.1, -.33, blanco, ('Glass', '333f42'), 2, 4, .33, .1, 1 if k == 0 else -1)
        for s in (-1, 1) if y < 9 else ():
            liston(f, ('Metal', '2b2f31'), c+s*.055-.018, c+s*.055+.018, y+.55, y+1.75, -.26, -.21)
    if calle:
        umbral(f, a, d, y, .34, hx('9b9a93'))
    if suelto:
        return
    marco_miles(f, a, d, y, tope, marco, tipo, calle)


def marco_miles(f, a, d, y, tope, marco, tipo, calle=False):
    """Three kinds of eared slate surround."""
    m, e, c = .34, .085, (a+d)/2
    pie_ = min(f.acera(a-m), f.acera(d+m))-.15 if calle else y
    for s, t in ((a-m, a), (d, d+m)):
        f.box(marco, s, t, pie_, tope, 0, e)
        f.box(tono(marco, 1.25), s+.05, t-.05, max(y, pie_)+.1, tope, e, e+.018, f.near)
    if tipo == 'onda':
        # Baroque head: scrolled ears, two shallow waves and a low crest.
        L = (d-a)/2+m
        media = [(1.08, 0), (1.13, .1), (1.07, .2), (1.13, .34), (1.05, .46), (.93, .42), (.8, .33), (.62, .32), (.45, .42), (.25, .5), (0, .47)]
        q = [(c+x*L, tope+v) for x, v in media]+[(c-x*L, tope+v) for x, v in media[-2::-1]]
        bloque(f, marco, q, 0, e+.02, f.part)
        cinta(f, tono(marco, 1.3), [(p[0], p[1]-.07) for p in q[3:-3]], .03, e+.03)
        for s in (1, -1):
            disco(f, c+s*L*1.05, tope+.3, .09, tono(marco, 1.15), None, e+.07, 8)
    elif tipo == 'clave':
        f.box(marco, a-m-.08, d+m+.08, tope, tope+.3, 0, e+.02)
        f.box(marco, a-m-.16, d+m+.16, tope+.3, tope+.4, 0, e+.1)
        bloque(f, marco, [(c-.1, tope-.02), (c+.1, tope-.02), (c+.15, tope+.5), (c-.15, tope+.5)], 0, e+.14)
        for s in (a-m-.16, d+m):
            f.box(marco, s, s+.16, tope-.16, tope, 0, e, f.near)
    else:
        L = (d-a)/2+m+.1
        q = [(c-L, tope), (c-L, tope+.3), (c-L*.5, tope+.38), (c, tope+.41), (c+L*.5, tope+.38), (c+L, tope+.3), (c+L, tope)]
        bloque(f, marco, q, 0, e+.03, f.part)
        f.box(marco, c-L-.05, c+L+.05, tope+.27, tope+.33, 0, e+.1, f.near)


def casa_miles():
    """w1590509523: long cream hotel front with fifteen slate-framed bays and hanging ferns."""
    b = Casa('w1590509523', 'Miles de Arias', 14, hx('d8cbb0'), (5, .5))
    f, o, e = b.cara(5), b.cara(6), b.cara(4)
    W, pizarra, blanco, canto, sofito, hierro = f.width, hx('3d4245'), hx('e8e8e4'), hx('3a4440'), hx('c9c9c4'), ('Metal', '24282a')
    A1, A2 = 5.25, 10.08
    bahias = ((2.95, 'onda'), (7.04, 'onda'), (11.14, 'onda'), (16.92, 'clave'), (20.41, 'clave'), (24.60, 'clave'), (28.31, 'clave'), (32.71, 'capa'),
              (35.92, 'capa'), (38.84, 'capa'), (41.74, 'capa'), (44.96, 'capa'), (49.18, 'capa'), (52.19, 'capa'), (54.88, 'capa'))
    dobles = {2.95: (1.75, 4.15), 11.14: (9.9, 12.4)}
    for c, tipo in bahias:
        for y, tope in ((None, 3.66), (A1, 8.28), (A2, 12.95)):
            if y is None and c in (20.41, 24.60):
                continue
            if c in dobles:
                for u in dobles[c]:
                    miles_hueco(f, u, y, tope, pizarra, tipo, blanco, suelto=True)
                p, q = dobles[c]
                marco_miles(f, p-.78, q+.78, f.pie(p, q) if y is None else y, tope, pizarra, 'onda', y is None)
                bajo = f.acera(c)-.1 if y is None else y
                f.box(pizarra, p+.78, q-.78, bajo, tope, 0, .085)
            else:
                miles_hueco(f, c, y, tope, pizarra, tipo, blanco, celosia=y is None and c == 38.84)
    # Restaurant entrance: one dark wide recess under a charcoal awning.
    s, t = 19.4, 25.4
    y = f.pie(s, t, .03)
    f.abrir(s, t, y, 3.55, 0, .3)
    f.quad(HUECO, s, t, y, 3.55, -.44)
    f.box(pizarra, s-.3, s, y-.2, 3.55, 0, .09)
    f.box(pizarra, t, t+.3, y-.2, 3.55, 0, .09)
    f.box(pizarra, s-.38, t+.38, 3.55, 3.95, 0, .11)
    for u in (s+.02, t-.84):
        hoja(f, u, u+.82, y+.02, 2.75, -.4, blanco, ('Glass', '333f42'), 2, 4, .33, .1)
    for u in (s+2.0, t-2.0):
        f.box(pizarra, u-.11, u+.11, y, 3.55, -.42, -.2, b.near)
    for u in (s+1.4, (s+t)/2, t-1.4):
        disco(f, u, 2.9, .09, ('Glass', 'f0cf8a'), None, -.38, 8)
    umbral(f, s, t, y, .44, hx('9b9a93'))
    lona = hx('33363a')
    f.wedge(lona, 19.0, 29.0, 5.0, 3.78, .02, 1.75, .04)
    f.box(('Metal', 'b9bcbb'), 19.0, 29.0, 3.68, 3.78, 1.72, 1.8, b.near, True)
    for u in (19.05, 24, 28.95):
        b.near.tube(('Metal', '4a4e50'), [f.at(u, 3.1, .03), f.at(u, 3.72, 1.7)], .022, 4)
    # Calle 8a side.
    for t in (.13, .40, .74):
        for y, tope in ((None, 3.66), (A1, 8.28), (A2, 12.95)):
            miles_hueco(o, t*o.width, y, tope, pizarra, 'onda', blanco)
    # East return beside the church forecourt.
    a, c = 2.25, 3.75
    y = e.pie(a, c, .05)
    e.abrir(a, c, y, 4.2, .75, .3)
    e.fill(('Glass', '2c3638'), a, c, y, 4.2, .75, -.34, n=12)
    for k in range(3):
        p, q, m = y+(4.2-y)*k/3, y+(4.2-y)*(k+1)/3, (a+c)/2
        e.box(blanco, a, c, q-.05, q+.05, -.34, -.26, b.near)
        for s, t in ((a, m), (m, c)):
            for u, v in (((s, p), (t, q)), ((s, q), (t, p))):
                cinta(e, blanco, [u, v], .07, -.29 if v[1] > u[1] else -.286)
        e.quad(blanco, a, c, (p+q)/2-.025, (p+q)/2+.025, -.285, b.near)
    for u in (a+.04, (a+c)/2, c-.04):
        e.quad(blanco, u-.04, u+.04, y, alto_arco(a, c, 4.2, .74, min(c-.1, max(a+.1, u))), -.28, b.near)
    cinta(e, blanco, arc(a+.03, c-.03, 4.2, .72, 12), .08, -.28)
    for p in ((a, 4.3), (c, 4.3)):
        cinta(e, blanco, [((a+c)/2, 4.22), (p[0]+(.2 if p[0] == a else -.2), 4.62)], .06, -.29)
    arquivolta(e, a, c, 4.2, .75, ((0, .32, .09),), pizarra, None, 12)
    for p, q in ((a-.32, a), (c, c+.32)):
        e.box(pizarra, p, q, y-.3, 4.2, 0, .09)
        e.box(pizarra, p-.07, q+.07, 4.1, 4.26, 0, .15, b.near)
        e.box(pizarra, p-.07, q+.07, y-.3, .75, 0, .15, b.near)
    for v in (6.5, 6.95):
        e.box(pizarra, .55, e.width, v, v+.17, 0, .06, b.near)
    a, c = 2.3, 3.45
    e.abrir(a, c, 10.5, 12.5, 0, .2)
    e.window(a, c, 10.5, 12.5, 0, .24, DARK, blanco, 2, 4, .06)
    e.casing(pizarra, a, c, 10.5, 12.5, 0, .2, .06, sill=True)
    for p in (a-.3, c+.2):
        e.box(pizarra, p, p+.1, 12.35, 12.7, 0, .06, b.near)
    for g in (f, o, e):
        g.cerrar(b.wall, 14.15, hueco=.34)
    # Plinths, rough quoins.
    f.zocalo(pizarra, 1.0, u1=.36, grueso=.05)
    o.zocalo(pizarra, 1.0, grueso=.05)
    f.zocalo(tono(b.wall, 1.05), 1.0, u0=14.4, grueso=.07)
    f.zocalo(tono(b.wall, 1.12), 1.06, .98, u0=14.4, grueso=.1, part=b.near)
    rocas, r = [hx(v) for v in ('cdbfa3', 'c4b598', 'd2c6ad', 'bcae94')], Random(3)
    for k in range(17):
        v, h = .1+k*.41, .39
        f.box(rocas[(k*3+1) % 4], W-(.62 if k % 2 else .36)-r.uniform(0, .08), W, v, v+h, 0, .05+r.uniform(0, .03), b.near)
        e.box(rocas[(k*5) % 4], 0, (.36 if k % 2 else .62)+r.uniform(0, .08), v, v+h, 0, .05+r.uniform(0, .03), b.near)
    # Balconies with lyre panels, tapered dark brackets, ferns and wreaths.
    lira = espejo([[(-.02, .04), (-.2, .16), (-.22, .38), (-.03, .62), (-.09, .88), (-.22, .84), (-.18, .7)], rizo(-.1, .3, .055, .5, -.3, 3)])
    lira += [[(0, .62), (0, .97)]]
    vuelos = ((.4, 13.9), (14.7, 22.2), (22.6, 29.5), (30.2, 47.1), (47.2, 56.35))
    for y in (A1, A2):
        for j, (s, t) in enumerate((*vuelos, (.35, o.width-.35))):
            g0, i = (f, 5) if j < 5 else (o, 6)
            plan = b.vuelo([(i, s, t)], 1.0)
            b.prisma(b.core, canto, plan, y-.13, y)
            b.prisma(b.muro, sofito, plan.buffer(-.07, join_style='mitre'), y-.16, y-.13)
            g = b.borde(plan, .05)
            reja(g, hierro, y, 1.0, .54, lira, (0,), poste=2.4, ancho=.017)
            n = max(2, round((t-s)/2.1))
            for k, u in enumerate(reparto(s+.45, t-.45, 2.1)):
                for m in ((u-.2, u+.2) if k in (0, n//2, n) else (u,)):
                    if j < 5 and y == A1 and 18.8 < m < 29.2:
                        continue
                    g0.perfil(hx('34393b'), m-.12, m+.12, [(0, y-.16), (0, y-.72), (.22, y-.72), (.86, y-.3), (.86, y-.16)])
            if j in (1, 3):
                # Arched iron dividers.
                for u in ((18.7,) if j == 1 else (37.4, 43.3)):
                    g0.fleje(hierro, u, [(.02, y+1.75), (.35, y+1.68), (.7, y+1.4), (.94, y+1.0)], .035)
                    for d in (.2, .4, .6, .8):
                        g0.fleje(hierro, u, [(d, y+.05), (d, y+1.72-.75*d*d)], .018)
        for c, _ in bahias:
            for u in dobles.get(c, (c,)):
                helecho(f, u+rng.uniform(-.35, .35), y+1.1, .93, 11, .66)
                if rng.random() < .75:
                    corona(f, u+rng.choice((-.5, .5)), y+.52, 1.02)
        for t in (.13, .40, .74):
            helecho(o, t*o.width+.4, y+1.1, .93, 11, .66)
        if y == A1:
            for u in (8.6, 17.9, 34.3, 45.9, 51):
                f.box(hierro, u-.22, u+.22, y+.42, y+.47, .25, .68, b.near, True)
                f.box(hierro, u-.22, u+.22, y+.47, y+.9, .22, .26, b.near, True)
                for p in (-.2, .17):
                    for d in (.27, .62):
                        f.box(hierro, u+p, u+p+.03, y, y+.42, d, d+.03, b.near, True)
    for u in (5.55, 8.55, 14.2, 18.65, 30.3, 34.3, 37.4, 40.3, 43.35, 47.1, 50.7, 53.5):
        for y, alto in ((2.55, .9), (A1+2.1, .9), (A2+2.1, .66)):
            farol(f, u, y, hierro, alto=alto, modo='jaula')
    for t in (.27, .58):
        for y in (2.55, A1+2.1, A2+2.1):
            farol(o, t*o.width, y, hierro, alto=.9, modo='jaula')
    placa(f, 47.1, 1.85, .5, .22, tono(b.wall, .82))
    disco(f, 37.4, 1.75, .13, hx('6c6a60'), None, .03, 8)
    # Courtyard side (inferred): plain slate frames and continuous galleries.
    crema = hx('ddd1b8')
    for i, us in ((0, (1.8, 4.7, 7.6)), (1, (2.2, 6.0, 9.8, 13.7, 17.5, 21.3)), (2, (1.8, 5.2))):
        g = b.cara(i)
        patio(g, crema, 13.9, (0, A1, A2), us, 1.3, 2.75, blanco, pizarra, ('Glass', '333f42'), 3, .33, .14)
        for y in (A1, A2):
            # The run beside Casa Washington ends early, clear of that gallery's last post.
            fin = g.width-(.55 if i == 0 else .03)
            r = balcon(b, g, b.vuelo([(i, .03, fin)], .95), y-.02, canto, .13, 0)
            reja(r, hierro, y-.02, 1.0, .5, (), (0, .33, .66), poste=3)
            for u in reparto(.5, fin-.45, 2.9):
                g.perfil(hx('34393b'), u-.1, u+.1, [(0, y-.15), (0, y-.6), (.2, y-.6), (.8, y-.15)])
    sofito2 = hx('5a636b')
    b.cubierta(('Ground', 'a85f43', 'teja'), b.shape, [(f, 14.25, .3, 1.05), (o, 14.25, .3, 1.05), (b.edges[1], 14.0, .3, .45)], pared=13.9,
               soffit=sofito2, fascia=hx('474e54'), gable=b.wall)
    for g in (f, o):
        canes(g, .2, g.width-.2, 14.12, .3, 1.0, tono(sofito2, .85), 1.15, .09, .09)
    b.cuerpo(13.9, lados={0: crema, 1: crema, 2: crema})
    for u, d in ((12.5, 9.5), (33, 10.5)):
        x, z, h = f.at(u, 0, -d)
        b.near.bar(crema, (x, z), f.a, .9, .7, h+15.5, h+17.4)
        b.near.bar(('Ground', 'a85f43', 'teja'), (x, z), f.a, 1.15, .95, h+17.4, h+17.5)


# Calle 7a and Calle 6a -----------------------------------------------------------------
def casa_frambuesa():
    """w301268795: cream front ruled by raspberry bands, an oval window and hanging timber balconies."""
    b = Casa('w301268795', 'Casa frambuesa', 9.2, hx('e6ddc4'), (0, .5))
    f = b.cara(0)
    W, rojo, oscuro, hierro = f.width, hx('8e3a4a'), ('Metal', '2f2b29'), ('Metal', '1f2224')
    barniz = hx('5a3220')
    # Steel garage front.
    s, t = .5, 5.9
    y = f.pie(s, t, .02)
    f.abrir(s, t, y, 2.6, 0, .02)
    f.quad(oscuro, s, t, y, 2.6, -.2)
    for k in range(5):
        u = s+(t-s)*k/4
        f.box(('Metal', '24211f'), max(s, u-.03), min(t, u+.03), y, 2.6, -.2, -.15, b.near)
    for v in (y+.02, 1.3, 2.5):
        f.box(('Metal', '3a3532'), s, t, v, v+.06, -.2, -.16, b.near)
    f.box(('Metal', '55504b'), 3.2, 3.32, 1.15, 1.4, -.2, -.1, b.near)
    umbral(f, s, t, y, .2)
    # House door in its stepped frame.
    c = 7.75
    a, d, y = vano(f, c, 1.35, 2.9, 0, None, barniz, DARK, 1, 1, .99, .55, 1, hueco=.32, margen=.38)
    f.box(barniz, a+.06, d-.06, 2.4, 2.84, -.31, -.26, b.near)
    for m, e in ((.4, .04), (.27, .075), (.13, .11)):
        bajo = min(f.acera(a), f.acera(d))-.1
        f.box(rojo, a-m, a-m+.14, bajo, 2.9+m, 0, e)
        f.box(rojo, d+m-.14, d+m, bajo, 2.9+m, 0, e)
        f.box(rojo, a-m, d+m, 2.9+m-.14, 2.9+m, 0, e)
    f.box(rojo, a-.5, d+.5, 3.3, 3.42, 0, .17, b.near)
    for u in (a-.27, d+.27):
        f.box(rojo, u-.19, u+.19, min(f.acera(a), f.acera(d))-.1, .42, 0, .13, b.near)
    for k in (0, 1):
        m = c-.3+k*.6
        for lo, hi in ((.55, 1.15), (1.3, 2.05)):
            f.box(tono(barniz, 1.25), m-.17, m+.17, lo, hi, -.285, -.25, b.near)
    placa(f, c, 3.72, .26, .14, hx('8b8d86'))
    # South double door with rounded corners in a raspberry field.
    s, t = 10.5, 14.4
    y = f.pie(11.3, 13.6, .03)
    f.abrir(11.3, 13.6, y, 2.35, .2, .05)
    f.fill(oscuro, 11.3, 13.6, y, 2.35, .2, -.16, n=8)
    f.box(('Metal', '24211f'), 12.42, 12.48, y, 2.5, -.16, -.11, b.near)
    for u in (11.45, 12.6):
        bloque(f, ('Metal', '3a3532'), [(u, y+.15), (u+.85, y+.15), (u+.85, 2.15), (u+.7, 2.3), (u+.15, 2.3), (u, 2.15)], -.16, -.13)
    f.box(('Metal', '8d8f8a'), 12.3, 12.36, 1.05, 1.25, -.16, -.08, b.near)
    umbral(f, 11.3, 13.6, y, .16)
    # First floor: French windows with bellied Juliet balconies.
    for c in (.21*W, .80*W):
        a, d, _ = vano(f, c, 1.15, 5.75, 0, 3.35, hx('6e2c3a'), DARK, 1, 3, .22, .0, 0, hueco=.3, margen=.16)
        f.casing(rojo, a, d, 3.35, 5.75, 0, .14, .05, sill=False)
        f.box(rojo, a-.3, d+.3, 3.18, 3.33, 0, .48)
        f.box(tono(rojo, .8), a-.22, d+.22, 3.05, 3.18, 0, .36, b.near)
        vientre = [(0, .30), (.18, .46), (.42, .5), (.66, .38), (1.0, .36)]
        n = 13
        for i in range(n+1):
            u = a-.24+(d-a+.48)*i/n
            f.fleje(hierro, u, [(e, 3.33+v*.98) for v, e in vientre], .02)
        for v, e in ((.02, .31), (.5, .47), (.97, .37)):
            f.box(hierro, a-.26, d+.26, 3.33+v, 3.36+v, e-.015, e+.015, b.near, True)
            for u in (a-.26, d+.23):
                f.box(hierro, u, u+.03, 3.33+v, 3.36+v, 0, e, b.near, True)
        for i in range(4):
            cinta(f, hierro, rizo(a+.06+i*.34, 3.82, .11, 0, 1.3, 8, .3), .016, .52)
        for u, e in ((a-.1, .25), (c, .28), (d+.08, .25), (c+.3, .5)):
            maceta(f, u, 3.34, e)
        f.hanging(a-.2, d+.2, 3.95, .5, rng, drop=.7, density=5)
        f.plants(a-.2, d+.2, 3.95, .36, rng, drop=.2, density=12)
        f.box(tono(rojo, .9), a-.5, d+.5, 5.98, 6.1, 0, .06, b.near)
    # Oval window with a thick ring.
    c, m = 7.75, 5.4
    f.near.face(HUECO, *[f.at(c+.45*cos(2*pi*k/20), m-.6*sin(2*pi*k/20), .012) for k in range(20)])
    aro(f, rojo, c, m, (.45, .6), (.68, .83), .09)
    aro(f, tono(rojo, 1.12), c, m, (.45, .6), (.54, .69), .13)
    for s in (1, -1):
        cinta(f, rojo, [(c-.32, m-s*.42), (c+.32, m+s*.42)], .05, .05)
    # Second floor: hanging timber balconies under corrugated sheet.
    for s, t in ((.35, 6.0), (9.55, 15.15)):
        d = .9
        f.box(hx('efe6cf'), s, t, 6.36, 6.42, 0, d-.06)
        f.box(rojo, s-.06, t+.06, 6.22, 6.5, d-.1, d, b.near, True)
        f.box(rojo, s-.06, t+.06, 6.25, 6.42, 0, .1, b.near)
        for u in reparto(s, t, 1.42):
            f.box(rojo, u-.07, u+.07, 6.2, 6.4, 0, d, b.near)
            f.perfil(rojo, u-.06, u+.06, [(0, 6.2), (0, 5.75), (.12, 5.75), (.55, 6.2)])
        for u in reparto(s+.06, t-.06, 1.42):
            f.box(rojo, u-.05, u+.05, 6.5, 8.55, d-.1, d, b.near, True)
        for v in (7.35, 6.62):
            f.box(hierro, s, t, v, v+.035, d-.07, d-.035, b.near, True)
        n = round((t-s)/.14)
        for i in range(n+1):
            barra(f, hierro, s+(t-s)*i/n, 6.5, 7.37, d-.05, .016)
        for u in (s, t-.03):
            f.box(hierro, u, u+.03, 7.35, 7.385, 0, d-.05, b.near, True)
            for q in (.2, .4, .6):
                barra(f, hierro, u+.015, 6.5, 7.37, q, .016)
        for u in ((s+t)/2-1.5, (s+t)/2+1.5):
            a, e, _ = vano(f, u, 1.0, 8.5, 0, 6.45, hx('6e2c3a'), DARK, 1, 3, .3, 0, 0, hueco=.28, margen=.12)
            f.casing(rojo, a, e, 6.45, 8.5, 0, .1, .04, sill=False)
        f.leanto(('Ground', '9aa09e', 'zinc'), s-.2, t+.2, 9.05, 8.6, 0, 1.15, part=b.core)
        f.box(rojo, s-.06, t+.06, 8.45, 8.58, d-.1, d, b.near, True)
        for u in (s+.5, s+2.2, t-1.9, t-.6):
            helecho(f, u, 7.45, d-.05, 8, .36)
    a, d, _ = vano(f, 7.75, .9, 8.2, 0, 7.1, hx('6e2c3a'), DARK, 1, 2, .05, 0, 0, hueco=.24, margen=.12)
    f.casing(rojo, a, d, 7.1, 8.2, 0, .1, .04)
    f.cerrar(b.wall, 9.25, hueco=.3, jamba=rojo)
    # Ruled paint: four strips, ground-floor bands.
    for c in (.225, 6.3, 9.2, W-.225):
        f.box(rojo, c-.225, c+.225, f.acera(c)-.3, 9.25, -.5, .07, b.core)
    for s, t in ((.45, 6.08), (9.42, W-.45)):
        f.box(rojo, s, t, 2.6, 3.0, -.5, .055, b.core)
    f.box(rojo, 9.42, 11.25, f.acera(10)-.3, 2.6, 0, .03)
    f.box(rojo, 13.65, W-.45, f.acera(14)-.3, 2.6, 0, .03)
    f.box(rojo, 6.52, 8.98, 6.15, 6.3, 0, .06)
    sur = b.edges[3]
    cal = hx('dad8d0')
    for u, y in ((1.5, 9.4), (4, 9.6), (6.5, 9.7), (9, 9.9)):
        sur.mancha(u, y, 2.6, 1.3, hx('55524a'), pared=cal, fuerza=.6)
    b.cubierta(('Ground', '8d8f8c', 'zinc'), b.shape, [(f, 9.3, .11, .35)], pared=9.2, soffit=hx('77403f'), fascia=rojo, gable=cal)
    b.cuerpo(9.2, color=cal)
    # Red dish on the roof edge, as in the 2015 frame.
    x, z, h = f.at(W-1.2, 9.5, -.8)
    b.near.post(('Metal', '7c7f80'), (x, z), (x, z), h-.2, h+.7, .03, .03, 5)
    b.near.post(('Metal', '9a3340'), (x, z), (x-.16, z+.05), h+.55, h+.75, .4, .06, 12)
    b.tanque(f, 4.0, 6.5, 9.95, .5, 1.0)


def casa_cerrada():
    """w301268913: ashlar ground floor, green louvres and two tiers of protective sheet."""
    b = Casa('w301268913', 'Casa de las persianas verdes', 12, hx('d9d3c0'), (1, .5))
    f = b.cara(1)
    W, verde, teal, hierro, arriba = f.width, hx('2f6b4a'), hx('3f8a78'), ('Metal', '24282a'), hx('ddd6bd')
    ejes = [t*W for t in (.13, .32, .50, .69, .87)]

    def persiana(c, w, y0, y1, bajo, tr, hueco=.22):
        """Louvred pair over a solid panel, with a small transom."""
        a, d = c-w/2, c+w/2
        f.abrir(a, d, y0, y1, 0, .03)
        f.quad(tono(verde, .55), a, d, y0, y1, -hueco)
        f.box(tono(verde, .8), a, a+.06, y0, y1, -hueco, -hueco+.08, b.near)
        f.box(tono(verde, .8), d-.06, d, y0, y1, -hueco, -hueco+.08, b.near)
        f.box(verde, a, d, y1-tr-.05, y1-tr+.02, -hueco, -hueco+.09, b.near)
        m, top = (a+d)/2, y1-tr-.05
        for s, t in ((a+.06, m-.005), (m+.005, d-.06)):
            for p, q in ((s, s+.07), (t-.07, t)):
                f.box(verde, p, q, y0+.02, top, -hueco+.01, -hueco+.055, b.near)
            for p, q in ((y0+.02, y0+.1), (y0+bajo-.05, y0+bajo+.05), (top-.08, top)):
                f.box(verde, s+.07, t-.07, p, q, -hueco+.01, -hueco+.055, b.near)
            f.box(tono(verde, 1.1), s+.1, t-.1, y0+.14, y0+bajo-.1, -hueco+.01, -hueco+.035, b.near)
            f.slats(verde, s+.07, t-.07, y0+bajo+.05, top-.08, -hueco+.014, .095)
    for k, u in enumerate(ejes):
        if k == 2:
            vano(f, u, 1.3, 3.5, 0, None, hx('2a2c2b'), ('Glass', '2b3230'), 1, 1, .99, .6, 5, hueco=.3, alza=.1)
            for s in (-.31, .31):
                for lo, hi in ((.5, 1.2), (1.35, 2.6)):
                    f.box(hx('383b39'), u+s-.2, u+s+.2, lo, hi, -.27, -.235, b.near)
        else:
            persiana(u, 1.08, 1.17, 3.42, .78, .3)
    # Upper floors: a balcony over each pair of doors, a smaller one in the middle.
    flor = espejo([rizo(-.11, .32, .12, .25, -.9, 9, .25), rizo(-.11, .7, .1, -.25, .9, 8, .25)])
    flor += [rizo(0, .5, .05, 0, 1, 6, 1)]
    losa_, canto = hx('cfc8b2'), hx('5f6a5c')
    for piso, tope in ((5.0, 7.75), (9.1, 11.55)):
        for k, u in enumerate(ejes):
            persiana(u, 1.12, piso-(.12 if k == 2 else 0), tope-(.12 if k == 2 else 0), .72, .42)
            f.casing(arriba, u-.56, u+.56, piso, tope-(.12 if k == 2 else 0), 0, .14, .04, sill=False)
        for s, t, d, y in ((.4, ejes[1]+1.05, 1.0, piso), (ejes[2]-1.1, ejes[2]+1.1, .75, piso-.15), (ejes[3]-1.05, W-.4, 1.0, piso)):
            plan = b.vuelo([(1, s, t)], d)
            b.prisma(b.core, losa_, plan, y-.16, y)
            g = b.borde(plan)
            g.box(canto, 0, g.width, y-.15, y-.02, .062, .078, b.near)
            reja(g, hierro, y, .98, .5, flor, (0,), poste=2.2, ancho=.018)
            for u in reparto(s+.35, t-.35, 1.9):
                f.perfil(losa_, u-.11, u+.11, [(0, y-.16), (0, y-.62), (.1, y-.7), (.2, y-.6), (.2, y-.45), (d*.7, y-.32), (d*.78, y-.16)])
            f.hanging(s+.1, s+1.1, y+.05, d-.02, rng, drop=.6, density=5)
            f.hanging(t-.9, t-.1, y+.05, d-.02, rng, drop=.8, density=5)
            for u in (s+.5, (s+t)/2, t-.5):
                f.mancha(u, y-.17, .32, .5, hx('5a5548'), .014, fuerza=.22)
    f.cerrar(b.wall, 4.55, hueco=.24, tope=False)
    f.cerrar(arriba, 12.35, y0=4.55, hueco=.24)
    f.zocalo(teal, 1.02, grueso=.06)
    for s, t in f.libres(0, W, .9, 1.1):
        # Projecting sill band, on a smaller moulding.
        f.box(tono(teal, .86), s, t, .95, 1.03, 0, .1, b.near)
        f.box(tono(teal, 1.12), s, t, 1.03, 1.16, 0, .17, b.near)
    # Brown wash and wear over the ashlar, as in the 2026 capture.
    bocas = union_all([Polygon([(v[0]-.04, v[2]-.04), (v[1]+.04, v[2]-.04), (v[1]+.04, v[3]+.04), (v[0]-.04, v[3]+.04)]) for v in f.vanos])
    sillar = Polygon([(.02, 1.17), (W-.02, 1.17), (W-.02, 4.49), (.02, 4.49)]).difference(bocas)
    gasto = lambda u, y: .5*ruido(u+10, y+50, 1.7, 21)+.32*ruido(u+10, y+50, .6, 22)+.18*ruido(u+10, y+50, .25, 23)+.1*max(0, 1-(y-1.1)/1.1)+.08*max(0, 1-(4.5-y)/.8)
    for nivel, tinte, d in ((.42, 'd4cdb9', .002), (.5, 'cec6b1', .004), (.58, 'c8bfa9', .006), (.66, 'c1b7a0', .008)):
        pintar(f, hx(tinte), manto(gasto, nivel, 0, W, 1.15, 4.5, .17).intersection(sillar), d)
    f.juntas(hx('a39b87'), 1.14, 4.5, .48, 1.15, 0, W, .022)
    f.box(arriba, 0, W, 4.5, 4.66, 0, .09)
    for v, e in ((11.95, .08), (12.08, .16)):
        f.box(arriba, 0, W, v, v+.13, 0, e)
    for s, t in f.libres(.05, W-.05, -.9, .6, .04):
        f.humedad(teal, s, t, rng, .3, .062)
    for u in (1.2, 4.6, 8.3, 11.6, 15.3, 18.9):
        f.mancha(u, 4.5, .55, .6, hx('5d5647'), .014, fuerza=.2)
        f.mancha(u+.6, 11.9, 1.3, .7, hx('6b6350'), fuerza=.35)
    # Works shelter of 2026: a deck on brown posts and two outward fans of grey sheet.
    oxido, chapa = ('Metal', '7a4a38'), ('Ground', '8d9496', 'zinc')
    claro = ('Metal', 'b4b9ba')
    d0, d1 = 1.28, 2.55
    for u in reparto(.35, W-.35, 2.7):
        x = f.acera(u, d0)
        f.box(oxido, u-.04, u+.04, x-.15, 8.0, d0-.04, d0+.04, b.near, True)
        f.box(oxido, u-.032, u+.032, 3.17, 3.24, 0, d0, b.near, True)
        f.box(oxido, u-.032, u+.032, 4.3, 4.38, 0, d0+.1, b.near, True)
    f.box(hx('6d6a64'), .1, W-.1, 4.38, 4.43, 1.02, d0+.1, b.near, True)
    for y0, y1 in ((4.5, 6.35), (7.75, 9.75)):
        L = hypot(d1-d0, y1-y0)
        b.core.face(chapa, f.at(W-.15, y0, d0), f.at(.15, y0, d0), f.at(.15, y1, d1), f.at(W-.15, y1, d1), uv=[(W, 0), (0, 0), (0, L), (W, L)])
        for k in range(4):
            q = k/3
            y, d = y0+(y1-y0)*q, d0+(d1-d0)*q
            f.box(claro, .12, W-.12, y-.035, y+.035, d+.01, d+.07, b.near, True)
        for u in reparto(.18, W-.18, 2.7):
            f.fleje(claro, u, [(d0+.06, y0), (d1+.06, y1)], .07)
            f.fleje(oxido, u, [(d0, y0+1.2), (d0+(d1-d0)*.62, y0+(y1-y0)*.62)], .05)
    # Roof: tiled, falling to the street behind exposed rafters (inferred beyond the eave).
    atras, pardo = b.edges[3], hx('4a3c32')
    teja = ('Ground', '8d5340', 'teja')
    r = b.cubierta(teja, b.shape, [(f, 12.45, .3, 1.0), (atras, 12.2, .28, 0)], pared=12, soffit=hx('5d4c3e'), fascia=pardo, gable=arriba)
    canes(f, .1, W-.1, 12.34, .3, .96, pardo, .5, .07, .12)
    b.cuerpo(12, color=arriba)
    for i, us in ((2, (2, 5, 9, 13)), (3, (3, 8, 12))):
        for u in us:
            b.edges[i].mancha(u, 12.3, 2.2, 1.0, hx('6b6555'), pared=arriba, fuerza=.5)
    sur = b.edges[2]
    for u in (4.2, 9.6):
        sur.quad(HUECO, u-.4, u+.4, 11.0, 11.8, .014, b.near)
        sur.casing(tono(arriba, .85), u-.4, u+.4, 11.0, 11.8, 0, .08, .05)


def buhardilla(b, f, techo, u, d0, ancho, muro, teja, perfil, h=1.12, r=.5):
    """Gabled dormer that dies into the roof slope."""
    x, z, _ = f.at(u, 0, -d0)
    y0 = techo(x, z)
    x, z, _ = f.at(u, 0, -d0-1)
    s = techo(x, z)-y0
    w, v = ancho/2, .22
    f.near.face(muro, *[f.at(*p, -d0) for p in ((u+w, y0-.1), (u-w, y0-.1), (u-w, y0+h), (u, y0+h+r), (u+w, y0+h))])
    for q in (-1, 1):
        f.near.face(muro, f.at(u+q*w, y0-.1, -d0), f.at(u+q*w, y0+h, -d0), f.at(u+q*w, y0+h, -d0-h/s))
        # Tiled slope with a small front overhang.
        e = r/w
        baja, alta = y0+h-v*e, y0+h+r+.05
        pts = [f.at(u+q*(w+v), baja, -d0+.28), f.at(u, alta, -d0+.28), f.at(u, alta, -d0-(h+r)/s), f.at(u+q*(w+v), baja, -d0-(h-v*e)/s)]
        L = (h+r)/s
        uv = [(0, 0), (0, .8), (L, .8), (L, 0)]
        b.core.face(teja, *(pts if q < 0 else pts[::-1]), uv=uv if q < 0 else uv[::-1])
        f.near.face(tono(hx('6b4a3a'), 1), *[f.at(p, y, -d0+.285) for p, y in ((u+q*(w+v), baja-.09), (u, alta-.1), (u, alta), (u+q*(w+v), baja))])
    f.near.face(DARK, *[f.at(p, y, -d0+.015) for p, y in ((u+w*.62, y0+.18), (u-w*.62, y0+.18), (u-w*.62, y0+1.02), (u+w*.62, y0+1.02))])
    for p, q, y, t in ((-.66, -.56, .14, 1.06), (-.05, .05, .14, 1.06), (.56, .66, .14, 1.06), (-.66, .66, .14, .21), (-.66, .66, .99, 1.06), (-.66, .66, .6, .65)):
        f.box(perfil, u+w*p, u+w*q, y0+y, y0+t, -d0+.015, -d0+.05, f.near)


def casa_testa():
    """w301268921: olive corner house with a white balustrade, tiled canopy and dormers."""
    b = Casa('w301268921', 'Casa Testa', 10.5, hx('6f7a5a'), (2, .5))
    f, e, o = b.cara(2), b.cara(1), b.cara(3)
    W, E, O = f.width, e.width, o.width
    olivo, blanco, miel, hierro = b.wall, hx('dcdcd6'), hx('8f5a30'), ('Metal', '1f2224')
    vidrio = ('Glass', '2e383a')

    def arco(g, c, w, sp, abierta=False, hojas=2):
        return vano(g, c, w, sp, w/2, None, miel, vidrio, 1, 3, .24, rayos=7 if w > 1 else 3, hueco=.36, n=12, fan=hierro, abierta=abierta, hojas=hojas, escalon=hx('8f8d82'))

    def alta(g, c, w=1.25, y=5.75, sp=8.25):
        a, d, _ = vano(g, c, w, sp, w/2, y, miel, vidrio, 1, 3, .26, rayos=5, hueco=.26, n=10, fan=miel, margen=.1)
        arquivolta(g, a, d, sp, w/2, ((0, .09, .025),), hx('cfcab4'), y, 10)
    for k, u in enumerate((4.7, 10.2, 15.5, 20.9)):
        a, d, y = arco(f, u, 1.75, 4.02, k == 0)
        if k == 0:
            # Open shop: blank garments and goods as plain colour fields in the dark.
            for p, v, w, h, col in ((a+.25, 1.5, .34, .6, 'c9c5b8'), (a+.7, 1.6, .3, .5, '7c6a8a'), (a+1.15, 1.45, .36, .62, 'b98a4a'), (a+.5, .5, .6, .5, '6a4a34')):
                f.box(hx(col), p, p+w, y+v-.3, y+v-.3+h, -.35, -.3, b.near)
    for u in (4.8, 9.95, 13.0, 15.5, 20.8):
        alta(f, u)
    for t in (.20, .43, .66):
        arco(e, t*E, 1.6, 4.05)
        alta(e, t*E)
    e.abrir(.87*E-.55, .87*E+.55, 1.6, 2.9, 0, 0, False)
    e.quad(tono(olivo, .92), .87*E-.55, .87*E+.55, 1.6, 2.9, -.06)
    arco(o, .14*O, .85, 2.95, hojas=1)
    arco(o, .43*O, 1.5, 3.55)
    arco(o, .75*O, 1.75, 4.02)
    for t, w in ((.40, 1.25), (.71, 1.35)):
        alta(o, t*O, w)
    for g, alto in ((f, 9.85), (e, 9.85), (o, 9.85)):
        g.cerrar(olivo, alto, hueco=.34)
    # Long balcony: straight on Avenida A, a quarter turn and on along Calle 6a.
    B = 1.2
    y = 5.75
    esq = Point(f.at(W, 0)[:2])
    plan = union_all([b.zona(f, (.9, 0), (W, 0), (W, B), (.9, B)), b.zona(e, (0, 0), (E-1.05, 0), (E-1.05, B), (0, B)), esq.buffer(B, quad_segs=6)])
    plan = max(polygons(plan.buffer(.002).difference(b.shape)), key=lambda q: q.area)
    b.prisma(b.core, blanco, plan, y-.2, y)
    b.prisma(b.muro, tono(blanco, .93), plan.buffer(-.09), y-.32, y-.2)

    def balaustrada(g, alto=1.05, pilar=3.0):
        """Turned white balusters between capped square piers."""
        n = max(1, round(g.width/pilar))
        g.box(blanco, 0, g.width, y, y+.13, -.11, .1, b.near, True)
        g.box(blanco, 0, g.width, y+alto-.13, y+alto, -.13, .11, b.near, True)
        for i in range(n+1):
            u = min(g.width-.12, max(.12, g.width*i/n))
            g.box(blanco, u-.12, u+.12, y, y+alto+.06, -.12, .12, b.muro, True)
            g.box(blanco, u-.16, u+.16, y+alto+.06, y+alto+.13, -.16, .16, b.near, True)
        for i in range(n):
            s, t = g.width*i/n+.12, g.width*(i+1)/n-.12
            m = max(1, round((t-s)/.225))
            for j in range(m):
                x, z, h = g.at(s+(j+.5)*(t-s)/m, y+.13)
                k = alto-.26
                for lo, hi, r0, r1 in ((0, .36, .04, .078), (.36, .8, .078, .038), (.8, 1, .038, .06)):
                    b.near.post(blanco, (x, z), (x, z), h+k*lo, h+k*hi, r0, r1, 5, False)
    balaustrada(b.borde(plan, .14))

    def mensula(g, u, fondo=B):
        g.perfil(blanco, u-.16, u+.16, [(0, y-.32), (0, y-.95), (.1, y-1.02), (.24, y-.92), (.24, y-.76), (fondo*.45, y-.68), (fondo*.62, y-.74), (fondo*.82, y-.62), (fondo*.84, y-.32)])
    for u in reparto(1.5, W-.8, 3.05):
        mensula(f, u)
    for u in reparto(.9, E-1.6, 3.0):
        mensula(e, u)
    for u in reparto(2.2, W-1.5, 1.52):
        f.box(hx('f1ead0'), u-.05, u+.05, y-.13, y-.08, B, B+.03, b.near)
    for u, r in ((1.35, .85), (1.9, .6), (8.1, .4), (12.0, .42), (18.4, .4), (23.2, .45)):
        helecho(f, u, y+(1.0 if r > .5 else 1.15), .8 if r > .5 else 1.05, 12 if r > .5 else 9, r)
    # Calle 7a: two small balconies, each with a tiled hood.
    teja = ('Ground', 'b5623f', 'teja')
    for t in (.40, .71):
        c = t*O
        p = b.vuelo([(3, c-1.72, c+1.72)], .95)
        b.prisma(b.muro, blanco, p, y-.2, y)
        b.prisma(b.muro, tono(blanco, .93), p.buffer(-.08, join_style='mitre'), y-.3, y-.2)
        balaustrada(b.borde(p, .14), 1.0, 3.3)
        for u in (c-1.3, c+1.3):
            o.perfil(blanco, u-.13, u+.13, [(0, y-.3), (0, y-.75), (.12, y-.78), (.2, y-.64), (.7, y-.5), (.75, y-.3)])
        o.leanto(teja, c-1.8, c+1.8, 9.75, 9.12, 0, 1.0, part=b.core)
        for u in (c-1.45, c+1.45):
            # Small brackets tucked under the hood.
            o.perfil(blanco, u-.05, u+.05, [(0, 9.58), (0, 9.25), (.07, 9.2), (.16, 9.26), (.48, 9.2), (.56, 9.24), (.54, 9.32)])
        o.box(hx('6b4a3a'), c-1.75, c+1.75, 9.03, 9.13, .82, .92, b.near, True)
    for u in (.29*O, .59*O):
        disco(o, u, 2.55, .13, ('Glass', 'e9dfb8'), hx('b9b39c'), .11, 10)
    # Tiled canopy over the long balcony on carved white beams.
    D = 1.45
    f.part, guard = b.core, f.part
    alero(b, [(2, .03, W), (1, 0, E-.55)], 10.0, 9.38, D, teja, hx('5b473a'))
    f.part = guard
    for g, us in ((f, reparto(1.0, W-.9, 2.95)), (e, reparto(1.1, E-1.2, 2.8))):
        for u in us:
            g.perfil(blanco, u-.085, u+.085, [(0, 9.34), (0, 9.0), (.1, 8.96), (.24, 9.02), (.34, 9.12), (1.06, 9.06), (1.18, 8.99), (1.31, 9.04), (1.35, 9.15), (1.3, 9.24)])
        for u in reparto(.3, g.width-.7, .72):
            g.perfil(hx('4d3b30'), u-.035, u+.035, [(0, 9.94), (0, 9.84), (D-.08, 9.22), (D-.08, 9.33)])
        k = round(g.width/.27)
        for i in range(k):
            # Rounded tile ends along the canopy lip.
            u = (i+.5)*g.width/k
            if g is e and u > E-.6:
                continue
            x, z, h = g.at(u, 9.4, D+.01)
            cinta(g, tono(hx('b5623f'), .8), [(u-.1, 9.33), (u-.06, 9.43), (u+.06, 9.43), (u+.1, 9.33)], .05, D+.02)
    for u in (7.4, 12.85, 18.2, 23.5):
        farol(f, u, 3.35, hierro, .34, .5)
    for u in (7.3, 11.5, 14.25, 18.1, 23.2):
        farol(f, u, 8.15, hierro, .2, .32)
    for t in (.315, .545, .78):
        farol(e, t*E, 3.35, hierro, .34, .5)
    for g, u, v, w, h, col in ((f, 2.6, 2.2, .8, .3, 'd9dad4'), (f, 12.9, 2.25, .75, .26, '2c2a26'), (f, 24.1, 2.2, 1.9, .24, '8d4a38'), (f, 2.6, 1.86, .62, .28, '3f6f8f'),
                               (o, O-1.05, 2.5, .64, .34, '2c2a26'), (o, O-.45, 2.5, .3, .15, '2c2a26'), (o, O-.45, 2.82, .26, .2, 'd9dad4'), (o, O-.5, 3.2, .3, .15, 'c9c5b4')):
        placa(g, u, v, w, h, hx(col), .045)
    # Low wall band, then the main roof with its dormers.
    for g in (f, e, o):
        b.tope.pop(g.i, None)
    N = b.edges[0]
    nucleo = b.shape
    techo = b.cubierta(teja, nucleo, [(f, 10.55, .36, .3), (e, 10.55, .36, .3), (N, 12.35, .14, 0)], pared=9.8, soffit=hx('5b473a'), fascia=hx('7d4630'), gable=olivo)
    b.cuerpo(9.8, color=olivo)
    for t in (.38, .55, .64, .81):
        buhardilla(b, f, techo, t*W, .35, 1.75, olivo, teja, blanco, *((1.28, .58) if t < .8 else (1.16, .54)))
    buhardilla(b, e, techo, .55*E, .6, 1.5, olivo, teja, blanco)
    x, z, h = f.at(W-7.0, 0, -6.6)
    y9 = b.floor+techo(x, z)
    b.near.bar(blanco, (x, z), f.a, .6, .5, y9-.4, y9+1.0)
    b.near.bar(hx('6b4a3a'), (x, z), f.a, .78, .66, y9+1.0, y9+1.1)
    b.near.post(('Metal', '55595a'), f.at(W-3, 0, -3.4)[:2], f.at(W-3, 0, -3.4)[:2], b.floor+11.2, b.floor+13.6, .09, .09, 7)


for modelar in (casa_dawson, casa_preciado, casa_galo, casa_cattan, casa_washington, ruina, casa_miles, casa_frambuesa, casa_cerrada, casa_testa):
    modelar()
assert set(scene.plan['replaces']) == {p.name.rsplit(' · ', 1)[1] for p in scene.parts if p.collection == 'Edificios' and p.faces}
if __name__ == '__main__':
    scene.build('street fronts', 190000, 9000, 18)
