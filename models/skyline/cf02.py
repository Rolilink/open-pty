# SPDX-License-Identifier: GPL-3.0-or-later
"""San Felipe · Calle 5a Oeste y Avenida Central.

Mapped: the fourteen outlines, storey counts and the patio of Casa Art Deco
come from OpenStreetMap. The terrain is the map grade, so bases run below the
lowest sidewalk point and each door meets its own stretch of sidewalk.
Observed: street fronts are read by eye from open Mapillary captures of 2015,
2020, 2024 and 2026, and the newest usable state wins. Storey heights, depths
and colours are estimates from those captures.
Inferred: patio and rear walls, most roof slopes and the window rhythm behind
deep balconies follow the materials and bays of the same block. The roof
scar and old paint on the south wall of w1274701161 are inferred too. The bays of
w301268848 and w1274701162 are seen only at a low angle.
Signs are blank panels. Lamp posts on the sidewalk belong to the floor scene.
"""
from math import cos, dist, hypot, pi, sin
from pathlib import Path
from random import Random
import sys

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from street_kit import Scene, axis, blend, polygons, shift
from casco_kit import BRICK, DARK, IRON, STONE, TEJA, WHITE, WOOD, ZINC, Building, Front, arc, shade

scene = Scene(__file__, 1598)
rng = Random(1598)
FONDO = .46          # depth of the composed front skin over the plain core
NEGRO, HUECO = ('Concrete', '1f2022'), ('Glass', '161b1d')
CAL, GRIS = ('Concrete', 'e6e4e2'), ('Concrete', '8c8d8f')
PIEDRA = ('Concrete', '8f8f8a')
CALLES = {'w1274701161': (0, 1), 'w1274701160': (3,), 'w301268654': (1,), 'w301269025': (0,), 'w301268929': (9, 0), 'w301268848': (5,), 'w1274701162': (7,),
          'w1272613852': (5,), 'w1272613853': (5,), 'w301268657': (1, 2), 'w301268756': (1,), 'r22788850': (3,), 'w301268963': (4, 3), 'w1273363238': (1,)}


def hx(code, finish=None):
    return ('Ground', code, finish) if finish else ('Concrete', code)


def tono(c, f):
    return (c[0], shade(c[1], f), *c[2:])


class Muro(Front):
    """Casco front that remembers its openings until the wall is closed."""
    def listo(self, casa, i):
        self.casa, self.i, self.vanos = casa, i, []
        return self

    patio = False        # rear walls stand on bare terrain, not on a sidewalk

    def acera(self, u, d=.5):
        x, z, _ = self.at(u, 0, d)
        return (scene.ground(x, z) if self.patio else scene.walk_y(x, z))-self.floor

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
        if calle and self.patio:
            # Inside floor where the drop allows it, with a flight down. Otherwise the door follows the yard.
            suelo = max(self.acera(a), self.acera(b), self.acera(c, 1))+.17
            y0 = max(.05, spring-2.4) if suelo > -.65 else suelo
            y0 = max(y0, suelo)
            if not 2 <= spring-y0 <= 2.6:
                spring = y0+2.2
        elif calle:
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
            self.box(hoja, u, u+.05, y0+.02, spring-transom-.05, -hueco, min(.16, -hueco+w/2*.9) if calle else -hueco+w/2*.9, self.near, True)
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
            m = 0 if marco else .04         # between the jambs, never through them
            self.box(umbral, a-m, b+m, lo, y0+.022, -hueco, d, self.near)
            if self.patio:
                n = max(1, round(alto/.18))
                for k in range(1, n):
                    self.box(umbral, a-.1, b+.1, lo-.25, y0-alto*k/n, 0, .1+.28*k, self.near)
            elif alto > .2:
                self.box(umbral, a-.08, b+.08, lo, y0-.16, 0, .34, self.near)
            if alto > .38 and not self.patio:
                self.box(umbral, a-.12, b+.12, lo, y0-.32, 0, .64, self.near)
        return a, b, y0

    def vidriera(self, a, b, y0, y1, plano, hueco, color, n=3, d0=None):
        """Two full-height glass leaves with thin bars and steel pulls."""
        m, z = (a+b)/2, plano-hueco
        self.quad(DARK, a, b, y0, y1, z)
        for p, q in ((a, m-.008), (m+.008, b)):
            for u0, u1, v0, v1 in ((p, p+.085, y0, y1), (q-.085, q, y0, y1), (p, q, y1-.1, y1), (p, q, y0, y0+.16)):
                self.box(color, u0, u1, v0, v1, z, z+.06, self.near)
            for k in range(1, n):
                v = y0+.16+(y1-y0-.26)*k/n
                self.box(('Metal', 'd9d9d4'), p+.085, q-.085, v-.012, v+.012, z, z+.03, self.near)
        for s in (-.07, .045):
            self.box(('Metal', '4a4a48'), m+s, m+s+.025, y0+.85, y0+1.35, z+.06, z+.1, self.near)

    def ventana(self, c, w, y0, y1, cols=2, rows=2, marco=None, mw=.14, mt=.05, vidrio=DARK, perfil=WHITE,
                hueco=.22, hood=None, reja=None, sill=None, bar=.045, rise=0):
        a, b = c-w/2, c+w/2
        if self.patio:
            sube = max(0, max(self.acera(a), self.acera(b))+.95-y0)
            y0, y1 = y0+sube, y1+sube
        self.abrir(a, b, y0, y1, rise, mw if marco else 0)
        self.window(a, b, y0, y1, 0, hueco, vidrio, perfil, cols, rows, bar, sill)
        if marco:
            self.casing(marco, a, b, y0, y1, 0, mw, mt, rise, False, True, hood)
        if reja:
            self.grille(a+.02, b-.02, y0+.03, y1-.03, 0, .04, reja, .12)
        return a, b

    def ciego(self, c, w, y0, spring, rise, color, fondo=.1, marco=None, mw=.16, mt=.05, n=10):
        """Opening walled up with a shallow step."""
        a, b = c-w/2, c+w/2
        self.abrir(a, b, y0, spring, rise, mw if marco else 0, False)
        self.fill(color, a, b, y0, spring, rise, -fondo, n=n)
        if marco:
            self.casing(marco, a, b, y0, spring, 0, mw, mt, rise, False, False, None, n)
        return a, b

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
        for lo, hi in zip(filas, filas[1:]):
            for a, b in self.libres(u0, u1, lo+.06, max(lo+.07, hi-.08)):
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

    def mancha(self, u, y, alto, ancho, color, d=.014, fuerza=.4, pared=None):
        """A few thin blunt rain streaks, mixed with the wall paint."""
        base = (pared or self.casa.wall)[1]
        for k in range(max(2, round(ancho/.2))):
            x, w = u+rng.uniform(-.5, .5)*ancho, rng.uniform(.012, .035)
            largo = alto*rng.uniform(.35, 1)
            tinte = (color[0], blend(base, color[1], fuerza*rng.uniform(.5, 1)))
            self.near.face(tinte, *[self.at(a, b, d) for a, b in ((x-w, y), (x-w*.7, y-largo), (x+w*.5, y-largo), (x+w, y))])

    def huecos(self, extra=0):
        """Openings with their surrounds as one plan in wall coordinates."""
        out = []
        for a, b, y0, spring, rise, m in self.vanos:
            m += extra
            pts = [(b+m, y0-m), (a-m, y0-m)]+(arc(a-m, b+m, spring, rise+m, 10) if rise else [(a-m, spring+m), (b+m, spring+m)])
            out.append(Polygon(pts).buffer(0))
        return union_all(out) if out else Polygon()

    def lamina(self, color, shape, d, part=None):
        """Flat figure of any outline on the wall."""
        for poly in polygons(shape):
            for tri in get_parts(constrained_delaunay_triangles(poly)):
                p, q, r = tri.exterior.coords[:3]
                cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                if abs(cross) > 2e-5:
                    (part or self.near).face(color, *[self.at(*t, d) for t in ((p, r, q) if cross > 0 else (p, q, r))])

    def nube(self, color, u0, u1, y0, y1, n, radio=(.08, .25), d=.01, sesgo=1, alto=1.3, seed=0, dentro=None, libre=True, cubre=None):
        """Mould, damp or faded paint: contours of a smooth random field.

        n and radio set the covered share and the grain. sesgo above 1 gathers the stain at y1.
        """
        r, lo, hi = Random(seed), min(y0, y1), max(y0, y1)
        grano = (radio[0]+radio[1])*.9
        cubre = cubre or min(.8, n*2.2*((radio[0]*2+radio[1])/3)**2*alto/((u1-u0)*(hi-lo)))
        capas = []
        for escala, peso in ((grano*2, 1), (grano*.9, .55), (grano*.45, .28)):
            su, sy = escala, escala*alto
            m, k = int((u1-u0)/su)+3, int((hi-lo)/sy)+3
            capas.append((su, sy, peso, [[r.random() for _ in range(k)] for _ in range(m)]))
        def campo(u, y):
            total = -.9*(sesgo-1)*abs(y-y1)/(hi-lo)
            for su, sy, peso, red in capas:
                a, b = (u-u0)/su, (y-lo)/sy
                i, j = int(a), int(b)
                s, t = a-i, b-j
                s, t = s*s*(3-2*s), t*t*(3-2*t)
                total += peso*((red[i][j]*(1-s)+red[i+1][j]*s)*(1-t)+(red[i][j+1]*(1-s)+red[i+1][j+1]*s)*t)
            return total
        paso = min(.16, max(.05, grano*.42))
        nu, ny = max(2, round((u1-u0)/paso)), max(2, round((hi-lo)/paso))
        us, ys = [u0+(u1-u0)*i/nu for i in range(nu+1)], [lo+(hi-lo)*j/ny for j in range(ny+1)]
        v = [[campo(u, y) for y in ys] for u in us]
        corte = sorted(q for fila in v for q in fila)[int((1-cubre)*(nu+1)*(ny+1))-1]
        trozos = []
        for j in range(ny):
            inicio = None
            for i in range(nu+1):
                lleno = i < nu and min(v[i][j], v[i+1][j], v[i+1][j+1], v[i][j+1]) > corte
                if lleno and inicio is None:
                    inicio = i
                if not lleno and inicio is not None:
                    trozos.append(Polygon([(us[inicio], ys[j]), (us[i], ys[j]), (us[i], ys[j+1]), (us[inicio], ys[j+1])]))
                    inicio = None
                if lleno or i == nu:
                    continue
                e = ((i, j), (i+1, j), (i+1, j+1), (i, j+1))
                pts = []
                for p, q in zip(e, e[1:]+e[:1]):
                    a, b = v[p[0]][p[1]]-corte, v[q[0]][q[1]]-corte
                    if a > 0:
                        pts.append((us[p[0]], ys[p[1]]))
                    if a*b < 0:
                        t = a/(a-b)
                        pts.append((us[p[0]]+(us[q[0]]-us[p[0]])*t, ys[p[1]]+(ys[q[1]]-ys[p[1]])*t))
                if len(pts) > 2:
                    trozos.append(Polygon(pts).buffer(0))
        todo = union_all(trozos).buffer(0)
        if dentro is not None:
            todo = todo.intersection(dentro)
        if libre:
            todo = todo.difference(self.huecos(.01))
        for poly in polygons(todo.simplify(paso*.16)):
            if poly.area > paso*paso*.8:
                self.lamina(color, poly, d)

    def velo(self, u0, u1, y, alto, color, d=.011, fuerza=.3, pared=None, paso=.28, sube=False):
        """Soft damp along one edge: rounded blots that thin out away from it."""
        tinte = (color[0], blend((pared or self.casa.wall)[1], color[1], fuerza))
        y1 = y+alto*.8 if sube else y-alto
        self.nube(tinte, u0, u1, y1, y, round((u1-u0)*4), (.07, .26), d, 2.2, .8, round(u1*31+y*7))

    def parche(self, color, pts, seed=0, d=.018, tonos=(), borde=None, quiebro=.05):
        """Plaster loss with a traced outline, broken edge and slightly uneven ground."""
        r, orla = Random(seed), []
        for p, q in zip(pts, pts[1:]+pts[:1]):
            n = max(1, round(dist(p, q)/.16))
            for i in range(n):
                orla.append((p[0]+(q[0]-p[0])*i/n+(r.uniform(-quiebro, quiebro) if i else 0), p[1]+(q[1]-p[1])*i/n+(r.uniform(-quiebro, quiebro) if i else 0)))
        forma = Polygon(orla).buffer(0).difference(self.huecos(.01))
        if borde:
            self.lamina(borde, forma.buffer(.035), d-.005)
        self.lamina(color, forma, d)
        x0, y0, x1, y1 = forma.bounds
        for k, tono_ in enumerate(tonos):
            self.nube(tono_, x0, x1, y0, y1, round(forma.area*(5 if k else 3))+2, ((.06, .2), (.03, .1))[min(k, 1)], d+.004*(k+1), 1, 1.1, seed+k+1, forma.buffer(-.05))
        return forma

    def mamposteria(self, u0, u1, y0, y1, d, tonos, r, alto=(.13, .25), ancho=(.18, .5), resalte=.03, junta=hx('6f6559')):
        """Irregular rubble laid in rough courses, each stone with its own outline."""
        self.quad(junta, u0, u1, y0, y1, d, self.near)
        y = y0
        while y < y1-.05:
            h, u = min(r.uniform(*alto), y1-y), u0-r.uniform(0, .2)
            while u < u1:
                w = r.uniform(*ancho)
                a, b = max(u0, u)+.012, min(u1, u+w)-.012
                if b-a > .07:
                    c, t = min(.3*(b-a), .09), h-.022
                    v = lambda k=1: r.uniform(0, .035)*k
                    pts = [(a+v(), y+c*.5), (a+c*r.uniform(.4, 1), y+v(.4)), (b-c*r.uniform(.4, 1), y+v(.4)), (b-v(), y+c*.6),
                           (b-v(), y+t-c*.5), (b-c*r.uniform(.4, 1), y+t-v(.5)), (a+c*r.uniform(.4, 1), y+t-v(.5)), (a+v(), y+t-c*.4)]
                    m, n = (a+b)/2, y+t/2
                    color = tono(r.choice(tonos), r.uniform(.88, 1.1))
                    alza = resalte*r.uniform(.6, 1.3)
                    cara = [(m+(p-m)*.86, n+(q-n)*.8) for p, q in pts] if resalte else pts
                    self.near.face(color, *[self.at(*p, d+.006+alza) for p in cara[::-1]])
                    for i in range(8 if resalte else 0):
                        self.near.face(tono(color, .86 if i < 3 else .95), *[self.at(*p, e) for p, e in ((pts[i], d+.004), (cara[i], d+.006+alza), (cara[i-1], d+.006+alza), (pts[i-1], d+.004))])
                u += w
            y += h

    def desconchado(self, u0, u1, y0, y1, colores, d=.02, picos=22, seed=0):
        """Irregular plaster loss. Further colours are smaller patches of bare masonry inside it."""
        r = Random(seed)
        c, m, grande = (u0+u1)/2, (y0+y1)/2, (u1-u0)*(y1-y0) > .5
        def mancha(x, y, a, b, k, hondo, color):
            pts, lento = [], [r.uniform(.72, 1.0) for _ in range(5)]
            for i in range(k):
                t = 2*pi*i/k
                q = lento[i*5//k]*r.uniform(.84, 1.08)/max(abs(cos(t)), abs(sin(t)))**.7
                pts.append((min(u1, max(u0, x+a*cos(t)*q)), min(y1, max(y0, y+b*sin(t)*q))))
            self.near.face(color, *[self.at(*p, hondo) for p in pts[::-1]])
            return pts
        borde = mancha(c, m, (u1-u0)/2, (y1-y0)/2, picos if grande else min(picos, 11), d, colores[0])
        for k, color in enumerate(colores[1:]):
            for j in range(3 if grande else 1):
                a, b = (u1-u0)*r.uniform(.1, .2), (y1-y0)*r.uniform(.07, .16)
                x, y = c+(u1-u0)*r.uniform(-.2, .2), m+(y1-y0)*r.uniform(-.3, .3)
                if color[-1] != 'brick':
                    mancha(x, y, a, b, 9, d+.006*(k+1), color)
                    continue
                # Bare masonry in level courses, each row cut a little differently.
                a, b = a*1.25, b*1.3
                for fila in range(-int(b/.085), int(b/.085)+1):
                    medio = a*(1-(fila*.085/(b+.05))**2)**.5*r.uniform(.8, 1.1)
                    v, t = y+fila*.085, x-medio+r.uniform(0, .06)
                    while t < x+medio:
                        fin = min(t+.21, x+medio)
                        if fin-t > .05 and t > u0+.05 and fin < u1-.05 and y0+.05 < v < y1-.13:
                            self.near.face((color[0], tono(color, r.uniform(.85, 1.12))[1]), *[self.at(*q, d+.012) for q in ((t, v+.07), (t, v), (fin, v), (fin, v+.07))])
                        t += .225
        if grande:
            cinta(self, hx('b9b2a4'), borde+borde[:1], .028, d+.003)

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

    def toldo(self, color, u0, u1, y, y1, fondo, hierro=IRON, caida=0, ondas=True):
        """Small corrugated awning on two scrolled irons. caida bends one end down."""
        pts = [self.at(u1, y1-caida, fondo), self.at(u0, y1, fondo), self.at(u0, y, 0), self.at(u1, y-caida*.3, 0)]
        self.part.face(color, *pts, uv=[(u1, 0), (u0, 0), (u0, fondo), (u1, fondo)])
        self.near.face(tono(('Concrete', color[1]), .6), *[(p[0], p[1], p[2]-.025) for p in pts[::-1]])
        for u, e in ((u0+.12, 0), (u1-.12, caida)):
            self.fleje(hierro, u, [(.02, y-.55), (fondo*.45, y-.38-e*.3), (fondo*.8, y1-.05-e)])
            self.fleje(hierro, u, [(.02, y-.55), (.14, y-.62), (.2, y-.52), (.13, y-.46)])

    def farol_colgante(self, u, y, ancho=.62, alto=.4, color=('Concrete', '4a3226'), d=.75):
        """Blank sign board hung from a scrolled iron, across the sidewalk."""
        self.box(IRON, u-.012, u+.012, y, y+.025, 0, d, self.near, True)
        self.box(IRON, u-.03, u+.03, y-.18, y+.3, 0, .025, self.near)
        self.fleje(IRON, u, [(.02, y+.28), (.2, y+.24), (.3, y+.12), (.2, y+.06), (.14, y+.13)], .025)
        self.box(color, u-.02, u+.02, y-.08-alto, y-.08, d-ancho, d, self.near, True)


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


def arbusto(f, u, y, d, alto, r, n=90, colores=('3d5a2c', '4f7038', '2f4826', '5f8244')):
    """Small shrub: bent stems that carry folded leaves."""
    x, z, h = f.at(u, y, d)
    for k in range(7):
        t, e = 2*pi*k/7+rng.uniform(-.3, .3), rng.uniform(.55, 1)
        tallo = [(x+cos(t)*r*e*q**1.4, z+sin(t)*r*e*q**1.4, h+alto*q*rng.uniform(.9, 1)) for q in (0, .35, .7, 1)]
        for p, q in zip(tallo, tallo[1:]):
            f.near.face(hx('5a4a36', 'plain'), (p[0]-.01, p[1], p[2]), (p[0]+.01, p[1], p[2]), (q[0]+.008, q[1], q[2]), (q[0]-.008, q[1], q[2]))
        for _ in range(n//7):
            i = rng.choice((1, 1, 2, 2, 2))
            q = rng.random()
            c = [a+(b-a)*q for a, b in zip(tallo[i], tallo[i+1])]
            g, L, caida = rng.uniform(0, 2*pi), rng.uniform(.1, .19), rng.uniform(-.06, .07)
            a, b = (cos(g), sin(g)), (-sin(g)*L*.27, cos(g)*L*.27)
            punta = (c[0]+a[0]*L, c[1]+a[1]*L, c[2]+caida)
            color = hx(rng.choice(colores), 'plain')
            for lado in (1, -1):
                f.near.face(color, tuple(c), punta, (c[0]+a[0]*L*.5+b[0]*lado, c[1]+a[1]*L*.5+b[1]*lado, c[2]+.03))


def onda(f, u0, u1, y, pend, d0, d1, color, paso=.15, alza=.035, esquina=None):
    """Loose end of corrugated sheet along an eave. esquina is the end cut by a hip."""
    n = max(1, round((u1-u0)/paso))
    w = (u1-u0)/n
    for i in range(n):
        a = u0+i*w
        ini = d0 if esquina is None else max(d0, -abs(a+w/2-esquina) if u0 <= a+w/2 and min(abs(u0-esquina), abs(u1-esquina)) < 1 else d0)
        if esquina is not None and (a+w/2 < 0 or a+w/2 > f.width):
            ini = max(d0, abs(a+w/2-esquina))
        if d1-ini < .05:
            continue
        h = lambda d, v: y-pend*d+v
        p = [(a, .006), (a+w/2, alza), (a+w, .006)]
        for (ua, va), (ub, vb), t in ((p[0], p[1], 1), (p[1], p[2], .86)):
            f.near.face(tono(color, t), f.at(ub, h(d1, vb), d1), f.at(ua, h(d1, va), d1), f.at(ua, h(ini, va), ini), f.at(ub, h(ini, vb), ini))
        f.near.face(tono(color, .7), f.at(a+w, h(d1, -.02), d1), f.at(a, h(d1, -.02), d1), f.at(a+w/2, h(d1, alza), d1))


def balaustrada(f, color, u0, u1, y, alto=.95, d=0, grueso=.2, paso=.26, pilares=3.6):
    """Masonry balustrade with turned balusters: square foot, belly, thin neck and a small cap."""
    f.box(color, u0, u1, y, y+.12, d-grueso, d, back=True)
    f.box(color, u0, u1, y+alto-.13, y+alto, d-grueso-.03, d+.03, back=True)
    k = max(1, round((u1-u0)/pilares))
    for i in range(k+1):
        u = min(u1-.28, u0+(u1-u0-.28)*i/k)
        f.box(color, u, u+.28, y+.12, y+alto-.13, d-grueso, d, back=True)
    h = alto-.25
    for i in range(k):
        a, b = u0+(u1-u0-.28)*i/k+.28, u0+(u1-u0-.28)*(i+1)/k
        n = max(1, round((b-a)/paso))
        for j in range(n):
            u = a+(j+.5)*(b-a)/n
            f.box(color, u-.06, u+.06, y+.12, y+.12+h*.08, d-grueso/2-.06, d-grueso/2+.06, f.near, True)
            x, z, v = f.at(u, y+.12, d-grueso/2)
            for lo, hi, r0, r1 in ((.08, .17, .035, .062), (.17, .32, .062, .082), (.32, .47, .082, .062), (.47, .66, .062, .032), (.66, .88, .032, .042), (.88, 1, .066, .066)):
                f.near.post(color, (x, z), (x, z), v+h*lo, v+h*hi, r0, r1, 8, False)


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

    def cara(self, i):
        self.vistos.add(i)
        f = self.front(i)
        f.patio = i not in CALLES[self.ref]
        return f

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
        shape = shape or self.shape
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
            for i, u0, u1 in tramos if len(tramos) > 1 else ():
                f = self.edges[i]
                for u, s in ((u0, 1), (u1, -1)):
                    if .01 < u < f.width-.01:
                        todo = union_all([todo, self.zona(f, (u, -.001), (u+s*(radio+.1), -.001), (u+s*(radio+.1), fondo), (u, fondo))])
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
    def cubierta(self, color, shape, aguas, over=.4, cap=None, soffit=None, fascia=None, gable=None, pared=None, grueso=.1, orilla=.1, sin=None, ajuste=None):
        """Roof as the lowest of several planes, adapted from Building.pitched.

        aguas are (front, height at the wall line, slope, overhang). Different
        heights move the ridge. Gable walls close from the wall head upward.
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
        if sin is not None:
            outer = outer.difference(sin)
        if ajuste:
            # Concave wings: the eave follows the real outline and never spans a notch.
            outer = outer.intersection(shape.buffer(ajuste, join_style='mitre'))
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
                    if dist(a, b) > .05 and outer.exterior.distance(m) < 1e-4:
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
        ring = list(orient(shape, 1).exterior.coords)
        for p, q in zip(ring, ring[1:]):
            linea, lleva = LineString([p, q]), None
            for i in self.vistos:
                f = self.edges[i]
                if LineString([f.at(0, 0)[:2], f.at(f.width, 0)[:2]]).buffer(.02).covers(linea):
                    lleva = self.tope.get(i)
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
                        self.core.face(gable or self.wall, *pts)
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

    def chimenea(self, f, u, d, y, alto=1.2, w=.55, color=CAL):
        x, z, h = f.at(u, y, -d)
        self.near.bar(color, (x, z), f.a, w, w*.8, h-.5, h+alto)
        self.near.bar(tono(color, .8), (x, z), f.a, w+.14, w*.8+.14, h+alto, h+alto+.1)
        self.near.bar(NEGRO, (x, z), f.a, w*.6, w*.45, h+alto+.1, h+alto+.13)


# Railings --------------------------------------------------------------------
def pasamanos(g, color, y, h, d=0, grueso=.04, bajo=.07, u0=0, u1=None):
    u1 = g.width if u1 is None else u1
    g.box(color, u0, u1, y+h-grueso, y+h, d-grueso/2, d+grueso/2, g.near, True)
    g.box(color, u0, u1, y+bajo, y+bajo+.025, d-.012, d+.012, g.near, True)


def barras(g, color, y, h, paso=.12, d=0, panza=0, grueso=.018, u0=0, u1=None):
    u1 = g.width if u1 is None else u1
    pasamanos(g, color, y, h, d, u0=u0, u1=u1)
    n = max(1, round((u1-u0)/paso))
    for i in range(n+1):
        u = u0+.01+(u1-u0-.02-grueso)*i/n
        if not panza:
            g.box(color, u, u+grueso, y+.08, y+h-.03, d-grueso/2, d+grueso/2, g.near, True)
            continue
        linea = [(.07, 0), (.14, panza*.8), (.3, panza), (.5, panza*.45), (.72, 0), (1, 0)]
        for (a, p), (b, q) in zip(linea, linea[1:]):
            lo, hi = y+h*a, y+h*b-.03
            g.near.face(color, g.at(u+grueso, lo, d+p), g.at(u, lo, d+p), g.at(u, hi, d+q), g.at(u+grueso, hi, d+q))
            g.near.face(color, g.at(u, lo, d+p), g.at(u, lo, d+p-.02), g.at(u, hi, d+q-.02), g.at(u, hi, d+q))


ESE = ((-.20, .78), (-.12, .86), (-.22, .95), (-.40, .88), (-.37, .70), (0, .5), (.37, .30), (.40, .12), (.22, .05), (.12, .14), (.20, .22))


def eses(g, color, y, h, d=0, paso=.44):
    """Paired S scrolls: diamonds where two meet, hearts between."""
    pasamanos(g, color, y, h, d, .045, .05)
    n = max(1, round(g.width/paso))
    w = g.width/n
    for i in range(n):
        c = (i+.5)*w
        for lado in (1, -1):
            cinta(g, color, [(c+p*w*lado, y+.06+(h-.1)*q) for p, q in ESE], .02, d+.004*lado)
        if i % 4 == 0:
            g.box(color, i*w, i*w+.025, y+.02, y+h-.02, d-.012, d+.012, g.near, True)


def lirios(g, color, y, h, d=0, paso=.56):
    """Lily stems with side scrolls between slim uprights."""
    pasamanos(g, color, y, h, d, .05, .05)
    n = max(1, round(g.width/paso))
    w = g.width/n
    for i in range(n+1):
        u = min(g.width-.024, i*w)
        g.box(color, u, u+.022, y+.05, y+h-.03, d-.011, d+.011, g.near, True)
    for i in range(n):
        c = (i+.5)*w
        cinta(g, color, [(c, y+.07), (c, y+h*.8)], .02, d)
        for s in (1, -1):
            for curva in (((0, .20), (.20, .34), (.38, .58), (.34, .80), (.18, .84), (.14, .70), (.24, .64)),
                          ((0, .30), (.12, .55), (.13, .78), (.02, .95)),
                          ((.03, .2), (.24, .10), (.40, .18), (.34, .30), (.22, .25))):
                cinta(g, color, [(c+s*p*w, y+.03+(h-.05)*q) for p, q in curva], .02, d+.003*s)


def varillas(g, color, y, h, d=0, paso=.13, aspa=None, cada=9):
    """Slim rods with crossed panels at intervals."""
    pasamanos(g, color, y, h, d, .035, .06)
    n = max(1, round(g.width/paso))
    w = g.width/n
    for i in range(n+1):
        u = min(g.width-.016, i*w)
        g.box(color, u, u+.015, y+.07, y+h-.02, d-.008, d+.008, g.near, True)
    for i in range(cada//2, n-2, cada):
        a, b = i*w, (i+2)*w
        for p, q in (((a, y+.1), (b, y+h-.05)), ((a, y+h-.05), (b, y+.1))):
            cinta(g, aspa or color, [p, q], .022, d+.01)


def mensulas(f, us, color, y, fondo, w=.22, tipo='dos'):
    """Cantilever brackets under a slab whose underside is at y."""
    for u in us:
        if tipo == 'dos':
            pts = [(0, y), (0, y-.52), (.1, y-.52), (fondo*.42, y-.36), (fondo*.45, y-.26), (fondo*.86, y-.2), (fondo*.92, y-.12), (fondo*.92, y)]
        elif tipo == 'onda':
            pts = [(0, y), (0, y-.62)]+[(fondo*k/10, y-.6+.5*(k/10)**1.2+.05*sin(k*pi*.62)) for k in range(1, 10)]+[(fondo*.9, y)]
        elif tipo == 'voluta':
            pts = [(0, y), (0, y-.55), (.13, y-.58), (.22, y-.48), (.2, y-.36), (fondo*.55, y-.3), (fondo*.8, y-.2), (fondo*.86, y-.08), (fondo*.8, y)]
        else:
            pts = [(0, y), (0, y-.26), (fondo*.8, y-.14), (fondo*.9, y)]
        f.perfil(color, u-w/2, u+w/2, pts)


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


def trasera(f, color, alto, pisos, paso=3.4, puerta=None, marco=None, perfil=WHITE, w=.95, h=1.3, hoja=WOOD, sucio=None, salto=()):
    """Inferred patio wall: service windows in the building's own rhythm, one door, stains."""
    n = max(1, int(f.width//paso))
    for j, y in enumerate(pisos):
        for k in range(n):
            u = (k+.5)*f.width/n
            if (j, k) in salto:
                continue
            if j == 0 and puerta == k:
                f.puerta(u, .95, 2.25, hoja=hoja, estilo='plank', hojas=1, marco=marco)
            elif (j+k) % 3 == 2:
                f.ventana(u, w*.6, y+1.6, y+1.6+h*.55, 1, 1, marco, .1, perfil=perfil)
            else:
                f.ventana(u, w, y+1.0, y+1.0+h, 2, 2, marco, .1, perfil=perfil)
    f.cerrar(color, alto)
    if sucio:
        for k in range(n+1):
            u = min(f.width-.4, max(.4, k*f.width/n+rng.uniform(-.3, .3)))
            f.mancha(u, alto-.05, rng.uniform(.8, 2.2), rng.uniform(.3, .7), sucio)


def placa(f, u, y, w, h, color, d=.03):
    f.box(color, u-w/2, u+w/2, y-h/2, y+h/2, 0, d, f.near)


def disco(f, u, y, r, color, aro=None, d=.06, n=14):
    pts = [(u+r*cos(2*pi*i/n), y+r*sin(2*pi*i/n)) for i in range(n)]
    f.near.face(color, *[f.at(*p, d) for p in pts[::-1]])
    for p, q in zip(pts, pts[1:]+pts[:1]):
        f.near.face(aro or color, f.at(*p, 0), f.at(*q, 0), f.at(*q, d), f.at(*p, d))
    if aro:
        cinta(f, aro, [(u+r*.9*cos(2*pi*i/n), y+r*.9*sin(2*pi*i/n)) for i in range(n+1)], .035, d+.008)


# Pieces shared by several houses ----------------------------------------------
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


def alero(b, tramos, y, y1, fondo, color, under=None, grueso=.05, part=None):
    """Lean-to sheet along one or two fronts, mitred at the corner."""
    part, run = part or b.core, hypot(fondo, y-y1)
    for i, u0, u1 in tramos:
        f = b.edges[i]
        a = u0-fondo if u0 < .01 and len(tramos) > 1 else u0
        c = u1+fondo if u1 > f.width-.01 and len(tramos) > 1 else u1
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


def balaustres(g, color, y, h, paso=.16, d=0):
    """Turned timber balusters under a broad handrail."""
    g.box(color, 0, g.width, y+h-.06, y+h, d-.05, d+.05, g.near, True)
    g.box(color, 0, g.width, y+.08, y+.14, d-.03, d+.03, g.near, True)
    n = max(1, round(g.width/paso))
    for i in range(n):
        u = (i+.5)*g.width/n
        g.box(color, u-.014, u+.014, y+.14, y+h-.06, d-.014, d+.014, g.near, True)
        g.box(color, u-.028, u+.028, y+.3, y+.3+(h-.5)*.55, d-.028, d+.028, g.near, True)


def feston(f, color, u0, u1, y, d, alto=.22, paso=.24):
    """Scalloped fretwork under an edge."""
    n = max(1, round((u1-u0)/paso))
    w = (u1-u0)/n
    for i in range(n):
        a = u0+i*w
        f.near.face(color, *[f.at(u, v, d) for u, v in ((a, y), (a, y-alto*.55), (a+w*.25, y-alto*.9), (a+w*.5, y-alto), (a+w*.75, y-alto*.9), (a+w, y-alto*.55), (a+w, y))])


def enredadera(f, u0, u1, y0, y1, d, n, colores=('3f5f2c', '55783a', '2f4a24', '6a7f45')):
    for _ in range(n):
        u, y, r = rng.uniform(u0, u1), rng.uniform(y0, y1), rng.uniform(.06, .17)
        t = rng.uniform(0, pi)
        e = d+rng.uniform(.02, .16)
        f.near.face(hx(rng.choice(colores), 'plain'), *[f.at(u+r*cos(t+k*pi/2)*(1 if k % 2 else .55), y+r*sin(t+k*pi/2)*(1 if k % 2 else .55), e+(.05 if k == 1 else 0)) for k in range(4)])


# Avenida Central ----------------------------------------------------------------
def casa_de_los_arcos():
    """w1274701161: arcaded corner with one wrought balcony on both streets."""
    b = Casa('w1274701161', 'Casa de los arcos', 9.3, CAL, (0, .5))
    n, e = b.cara(0), b.cara(1)
    azul, W, E = hx('7fa3c4'), n.width, e.width
    for t, hoja in ((.13, 'b07c58'), (.39, 'a06a45'), (.64, '95603e'), (.88, '7d756c')):
        n.puerta(t*W, 1.5, 2.4, .75, hoja=hx(hoja), estilo='plank', marco=GRIS, mw=.28, mt=.06, hueco=.34, rays=9)
    n.ciego(.13*W, 1.75, 4.95, 7.15, 0, hx('dddcd9'), .05, GRIS, .13, .04)
    for k, t in enumerate((.39, .64, .88)):
        n.puerta(t*W, 1.3, 6.95, y0=4.45, hoja=hx('b9bdbd'), estilo='louvre', marco=GRIS, mw=.14, abierta=(None, 0, None)[k], hood='flat' if k else None)
    n.cerrar(CAL, 8.75)
    for t, hoja, estilo in ((.87, 'a5765a', 'plank'),):
        e.puerta(t*E, 1.5, 2.3, .75, hoja=hx(hoja), estilo=estilo, marco=GRIS, mw=.28, mt=.06, hueco=.34, rays=9)
    a, c = e.ciego(.60*E, 1.45, e.pie(.55*E, .65*E), 2.3, .72, hx('8fa3b0'), .025, GRIS, .28, .06)
    e.louvres((a+c)/2-.2, (a+c)/2+.2, 2.25, 2.62, -.08, .01, ('Metal', '4b5256'), .08)
    # Carved show door (photo 519933466032588): a fixed side light and two leaves. On each leaf the glass
    # sweeps down to the meeting stile and the lower panel sweeps down from the outer one.
    caoba, claro, hondo = hx('6b2a22'), hx('7c342a'), hx('47190f')
    a, c, y = e.puerta(.36*E, 1.6, 2.35, .8, hoja=caoba, marco=GRIS, mw=.28, mt=.06, hueco=.36, rays=9, alza=.2)
    e.box(caoba, a, c, y+.01, 2.31, -.3, -.248, e.near, True)
    def pieza(color, pts, canto):
        e.lamina(color, Polygon(pts).buffer(0), -.242)
        cinta(e, canto, pts+pts[:1], .028, -.236)
    alto, union_ = 2.35-y, a+.95
    vidrio = ('Glass', '20282b')
    pieza(vidrio, [(a+.13, y+.95), (a+.21, y+.95), (a+.21, 2.2), (a+.13, 2.2)], claro)
    pieza(claro, [(a+.12, y+.1), (a+.22, y+.1), (a+.22, y+.85), (a+.12, y+.85)], hondo)
    for u in (a+.285, union_):
        e.quad(hondo, u-.008, u+.008, y+.02, 2.28, -.24, e.near)
    for s in (-1, 1):
        x0 = union_+s*.075
        gota = [(x0+s*.47*(1-(k/9)**2.1), 2.2-(alto-1.0)*k/9) for k in range(10)]+[(x0, 2.2)]
        pieza(vidrio, gota, claro)
        cinta(e, hondo, [(u+s*.035, v-.035) for u, v in gota[1:10]], .014, -.235)
        for h in (.3, .62):
            cinta(e, IRON, [(x0+s*(.17+.1*sin(k*.9))*(1.25-h), 2.14-(alto-1.05)*h*k/7) for k in range(8)], .014, -.238)
        x1 = x0+s*.5
        pieza(claro, [(x1, y+.27)]+[(x1-s*.46*sin(pi*k/16), y+.27+.62*cos(pi*k/16)) for k in range(9)], hondo)
        pieza(claro, [(x0+s*.03, y+.08), (x1, y+.08), (x1, y+.2), (x0+s*.03, y+.2)], hondo)
    e.box(('Metal', 'b9b3a2'), union_+.03, union_+.06, y+.88, y+1.02, -.25, -.19, e.near)
    rosa, j = hx('b9a9a4'), .28*E
    # Garage door under a different paint, south of the joint.
    g0, g1 = .15*E-1.05, .15*E+1.05
    gy = e.pie(g0, g1, .03)
    e.abrir(g0, g1, gy, gy+2.3, 0, .12)
    e.door(g0, g1, gy, gy+2.3, 0, .2, hx('5e2c26'), 4, 'panel', .42)
    e.casing(hx('a39691'), g0, g1, gy-.2, gy+2.3, 0, .12, .03, sill=False)
    e.ventana(.15*E, .8, 2.95, 3.72, 2, 1, perfil=None, reja=IRON, hueco=.2)
    for k, t in enumerate((.14, .36, .60, .87)):
        e.puerta(t*E, 1.3, 6.95, y0=4.45, hoja=hx('b9bdbd'), estilo='louvre', marco=GRIS, mw=.14, hood='flat', abierta=1 if k == 1 else None)
    e.cerrar(rosa, 4.2, 0, j, tope=False)
    e.cerrar(CAL, 4.2, j, E, tope=False)
    e.cerrar(CAL, 8.75, y0=4.2)
    e.zocalo(hx('8d8684'), .55, u0=0, u1=j)
    for f, u0 in ((n, 0), (e, j)):
        f.zocalo(azul, 1.05, u0=u0)
    # Corner grime of photo 532237248042903: a soft dark bloom on the blue and a brown one over it.
    abajo = [(.02, 1.03), (.66, 1.03), (.56, .9), (.6, .72), (.34, .55), (.3, .36), (.12, .2), (.02, .16)]
    arriba = [(.02, 1.06), (.44, 1.06), (.36, 1.22), (.27, 1.42), (.22, 1.75), (.12, 2.05), (.08, 2.3), (.02, 2.4)]
    for pts, y0, tintes, d in ((abajo, 1.03, ('7b9fc0', '769ab9'), .019), (arriba, 1.06, ('e0ddd9', 'd8d4ce'), .012)):
        for k, tinte in enumerate(tintes):
            q = (1, .6)[k]
            n.parche(hx(tinte), [(.02+(u-.02)*q, y0+(v-y0)*(1, .72)[k]) for u, v in pts], 31+k, d+.002*k, (), None, .018)
    for u, v, t in ((.455, .72, .05), (.475, .38, .07), (.49, .82, .035)):
        e.desconchado(u*E-t, u*E+t, v-t*.7, v+t*.7, [hx('6b3a34')], .02, 9, round(u*1000))
    tramos = [(0, 0, W-.06), (1, .7, E)]
    g = balcon(b, n, b.vuelo(tramos, 1.15), 4.4, hx('a9a8a3'), .15, .1, hx('96958f'))
    eses(g, IRON, 4.4, .95)
    mensulas(n, [u for u in reparto(.9, W-.5, 1.62)], hx('8b8a86'), 4.15, 1.05, .25)
    mensulas(e, [u for u in reparto(1.0, E-.9, 1.62)], hx('8b8a86'), 4.15, 1.05, .25)
    x, z, h = n.at(0, 0, 0)
    dx, dz = (n.n[0]+e.n[0])*.72, (n.n[1]+e.n[1])*.72
    L = hypot(dx, dz)
    for y0, y1, t in ((3.88, 4.15, 1.3), (3.62, 3.9, .7)):
        b.near.bar(hx('8b8a86'), (x+dx/L*t/2, z+dz/L*t/2), (dx/L, dz/L), t, .26, h+y0, h+y1)
    chapa = ('Ground', '4b4643', 'zinc')
    alero(b, [(0, 0, W-.06), (1, .1, E)], 7.72, 7.18, 1.3, chapa, hx('5d5753'))
    for f, us in ((n, reparto(1.2, W-.4, 2.6)), (e, reparto(.5, E-1.2, 2.6))):
        f.box(hx('4a443f'), 0, f.width-.1, 7.06, 7.13, 1.18, 1.25, b.near, True)
        for u in us:
            f.fleje(IRON, u, [(.02, 6.95), (.35, 7.04), (.7, 7.16), (1.0, 7.1), (1.24, 7.02)], .035)
            f.fleje(IRON, u, [(.7, 7.16), (.82, 7.04), (.74, 6.95), (.64, 7.02)], .025)
    for f in (n, e):
        for t in (.27, .78):
            disco(f, t*f.width, 8.3, .16, hx('5a5b5b'), GRIS, .03)
            f.box(GRIS, t*f.width-.24, t*f.width+.24, 8.07, 8.13, 0, .06, b.near)
    sur = b.cara(2)
    S = sur.width
    y = cornisa(b, [(0, 0, W-.02), (1, 0, E), (2, S-.9, S)], 8.75, ((.1, .06), (.12, .13), (.12, .22), (.08, .32)), hx('e0deda'))
    b.cuerpo(8.8, lados={1: CAL, 2: hx('dfddd7')})
    b.parapeto(hx('d5d3cf'), 8.7, y+.1, .26, hx('55524e'))
    b.hip(('Ground', '8f948f', 'zinc'), 8.72, -.4, 1.35)
    # South party wall, inferred: scar of the demolished neighbour, bare masonry, service windows.
    s, teja = sur, hx('a5583c')
    for u in (4.3, 11.9):
        s.ventana(u, .62, 7.35, 7.95, 1, 1, perfil=hx('8a857b'), hueco=.2, sill=GRIS)
    s.cerrar(hx('dfddd7'), 8.75)
    huella = [(S-.35, -1.3), (S-.35, 4.75), (S-5.6, 6.75), (2.6, 4.35), (2.6, -1.3)]
    s.parche(hx('d2c8b6'), huella, 5, .008, (hx('c9bda8'), hx('dcd4c6')), None, .02)
    for p, q in ((huella[1], huella[2]), (huella[2], huella[3])):
        cinta(s, hx('8f887c'), [p, q], .17, .03)
        cinta(s, hx('b9b2a5'), [(p[0], p[1]+.14), (q[0], q[1]+.14)], .07, .022)
        for t in (.08, .13, .31, .36, .41, .67, .86):
            u, v = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
            s.box(tono(teja, rng.uniform(.8, 1.05)), u-.12, u+.12, v-.03, v+.05, 0, .09, b.near, True)
    # Old rooms: two faded paints, the line of a partition and the joist pockets of their floor.
    s.parche(hx('b9c2b6'), [(S-.5, -1.3), (S-.5, .75), (9.6, .7), (9.6, -1.3)], 6, .016, (hx('c6cabd'),), None, .03)
    s.parche(hx('cdb49c'), [(9.3, -1.3), (9.3, .95), (2.9, .9), (2.9, -1.3)], 7, .016, (hx('d3c0ab'),), None, .03)
    cinta(s, hx('a59c8d'), [(9.45, -1.2), (9.45, 5.6)], .16, .024)
    for u in reparto(3.3, S-1.0, .78):
        if abs(u-9.45) > .25:
            s.quad(hx('4a433b'), u-.07, u+.07, 2.86, 3.05, .02, b.near)
    for u, v, du, dv, k in ((S-2.4, 2.0, 1.5, .85, 1), (6.3, 4.1, 1.9, .8, 2), (3.9, .7, 1.1, .95, 3), (12.6, 4.6, 1.2, .6, 4), (1.3, 5.9, .9, .75, 5)):
        s.nube(hx('bdb09a'), u-du*.7, u+du*.7, v-dv*.75, v+dv*.75, 16, (.15, .34), .026, 1, 1, 40+k)
        for j in range(3):
            x, y0 = u+du*rng.uniform(-.28, .28), v+dv*(-.45+.3*j)
            s.masonry(x-du*rng.uniform(.25, .45), x+du*rng.uniform(.25, .45), y0, y0+dv*rng.uniform(.34, .48), rng, d=.03+.006*j)
    x = 1.75
    s.box(hx('a8a59c'), x, x+.1, b.base, 8.6, .01, .11, b.near, True)
    for v in (.4, 2.6, 4.8, 7.0):
        s.box(hx('77746d'), x-.05, x+.15, v, v+.05, 0, .12, b.near)
    s.nube(hx('c3bfb5'), .1, S-.1, 7.6, 8.72, 60, (.08, .3), .012, 2, 1.5, 51)
    s.nube(hx('a9a799'), .1, S-.1, -.35, -1.15, 120, (.1, .32), .036, 2, .8, 52)
    s.nube(hx('8c9080'), .1, S-.1, -.7, -1.2, 90, (.06, .2), .04, 1.6, .8, 53)
    for u in (2.9, 7.6, 14.8):
        s.mancha(u, 8.7, 1.5, .4, hx('b9b6b0'), .016)
    s.zocalo(hx('8d8684'), .55, u0=S-.34)
    b.tanque(s, 4, 2.6, 8.9)
    b.equipo(s, 11, 2.2, 8.9)
    # Street furniture fixed to the wall: blank hanging sign, plates, camera and loose cables.
    n.farol_colgante(.13*W+.15, 3.62, .5, .34, hx('7a3a26'), .8)
    placa(n, .55, 2.75, .42, .3, hx('d9d7d0'))
    placa(e, E-.7, 2.95, .5, .16, hx('7a2f2c'))
    placa(e, E-.62, 2.55, .44, .24, NEGRO)
    e.box(('Metal', 'd6d6d2'), E-.3, E-.2, 3.3, 3.4, .05, .35, b.near, True)
    for f in (n, e):
        cinta(f, NEGRO, [(u, 4.02+.05*sin(u*1.9)) for u in reparto(.3, f.width-.3, 1.1)], .022, .03)
        cinta(f, NEGRO, [(u, 3.98+.04*sin(u*1.3+1)) for u in reparto(.3, f.width-.3, 1.3)], .016, .035)
    for u in (1.9, 5.4, 9.6, 14.4):
        n.mancha(u, 8.72, rng.uniform(.5, .95), .4, hx('cfccc5'))


def casa_verde():
    """w1274701160: narrow front, bowed iron balcony, broken timber eave."""
    b = Casa('w1274701160', 'Casa verde', 7.6, hx('e9e8e4'), (3, .5))
    f, W = b.cara(3), b.edges[3].width
    verde, muro = hx('2f7a55'), b.wall
    f.puerta(.14*W, 1.25, 2.2, .62, hoja=hx('5b3a28'), estilo='plank', marco=None, hueco=.32)
    for t in (.47, .80):
        a, c = t*W-.65, t*W+.65
        y = f.pie(a, c, .04)
        f.abrir(a, c, y, 2.2, .65, .02)
        f.shutter(a, c, y+.02, 2.1, 0, .2, ('Metal', '2f7a55'))
        f.fill(DARK, a, c, 2.1, 2.2, .65, -.24)
        f.fanlight(a, c, 2.2, .65, -.2, IRON, 7)
        f.box(tono(verde, .85), a-.08, c+.08, 1.98, 2.36, -.16, .16, b.near)
        f.box(hx('8b877f'), a, c, y-.3, y+.025, -.3, .03, b.near)
    for t in (.14, .47, .80):
        f.puerta(t*W, 1.1, 6.45, y0=4.25, hoja=hx('54463a'), estilo='louvre', abierta=1 if t == .47 else None, marco=hx('d3d1ca'), mw=.1, mt=.03)
    f.cerrar(muro, 7.55)
    f.zocalo(hx('9fd3ae'), 1.1)
    f.zocalo(hx('86b896'), 1.16, 1.1, grueso=.03)
    ch = hx('6b655e')
    plan = b.vuelo([(3, .12, W-.12)], .95, .5)
    b.prisma(b.muro, ('Ground', '6b655e', 'zinc'), plan, 4.12, 4.2)
    barras(b.borde(plan, .05), IRON, 4.2, .95, .105, 0, .13)
    for u in (.35, .305*W, .635*W, W-.35):
        f.box(IRON, u-.02, u+.02, 4.06, 4.12, 0, .9, b.near)
        f.fleje(IRON, u, [(.02, 3.35), (.22, 3.5), (.5, 3.82), (.84, 4.06)], .04)
        f.fleje(IRON, u, [(.02, 4.0), (.16, 3.98), (.26, 3.86), (.2, 3.74), (.1, 3.78), (.12, 3.88)], .028)
        f.fleje(IRON, u, [(.42, 4.04), (.52, 3.98), (.48, 3.9), (.4, 3.95)], .024)
    # Deep boarded eave. Several boards are gone.
    fr = b.ala(f, -1, W+1, -1, 8.6)
    at = virtual(b, f, 'atras', 0, W, 0, 8.6)
    b.cubierta(('Ground', '5c544c', 'teja'), fr, [(f, 7.62, .36, 1.12), (at, 7.62, .36, 0)], soffit=hx('cfc6ae'), fascia=hx('3b3733'), pared=7.5, gable=hx('bdb8ae'))
    for u in reparto(.2, W-.2, .38):
        f.near.face(hx('a79d84'), f.at(u+.012, 7.49, .02), f.at(u, 7.49, .02), f.at(u, 7.105, 1.08), f.at(u+.012, 7.105, 1.08))
    for u, d, w, t in ((1.1, .35, .5, .5), (2.9, .65, .36, .4), (4.2, .2, .75, .34), (6.0, .6, .6, .48)):
        f.near.face(NEGRO, *[f.at(u+x, 7.49-(d+v)*.36, d+v) for x, v in ((0, 0), (w*.7, .05), (w, t*.5), (w*.6, t), (.06, t*.8))])
    for u in (.9, 3.6, 5.2):
        f.box(hx('4a443f'), u, u+.3, 7.02, 7.16, 1.06, 1.16, b.near)
    for u, t in ((.5, .9), (2.3, 1.3), (5.0, 1.1), (7.1, 1.4)):
        f.mancha(u, 7.3, t, .5, hx('b5b0a4'))
    f.farol_colgante(.635*W, 3.2, .75, .42, hx('5b4632'), .9)
    f.lantern(.635*W-.0+.42, 2.62)
    f.lantern(W-.22, 2.62)
    # Long back wing under sheet, with a service wall on the patio.
    p, q = b.cara(0), b.cara(1)
    trasera(p, hx('dad7cf'), 6.1, (.2, 3.5), 3.6, 1, hoja=hx('5b6f63'), sucio=hx('b3ada0'))
    trasera(q, hx('d3cfc5'), 6.1, (.2, 3.5), 3.4, None, sucio=hx('a8a294'))
    atras = b.ala(f, -1, W+1, 8.6, 40)
    este = b.edges[0]
    b.cuerpo(7.5, fr)
    b.cuerpo(6.1, atras)
    b.cubierta(('Ground', '8d918c', 'zinc'), atras, [(este, 6.15, .17, .35)], pared=6.1, gable=hx('cfcbc1'))
    p.cooler(5.2, 3.3)
    p.box(hx('c9c6bd'), 9.3, 9.42, b.base, 6.0, 0, .12, b.near)
    b.tanque(f, 2.1, 12, 7.0)


def apartamentos():
    """w301268654: concrete flats, solid parapets, recessed ground floor."""
    b = Casa('w301268654', 'Apartamentos', 12.8, hx('d9d6cc'), (1, .5))
    f, W = b.cara(1), b.edges[1].width
    blanco, crema, ocre = hx('e9e6de'), hx('e9dcb8'), hx('dcc9a0')
    D = 1.45
    terraza = .32
    # Recessed ground floor on a raised terrace.
    b.prisma(b.muro, hx('a8a39a'), b.zona(f, (0, -2.5), (W, -2.5), (W, .02), (0, .02)), f.acera(W/2)-1.0, terraza, hx('9a938a'))
    f.box(hx('e6e3da'), 0, W, terraza-.1, terraza+.03, -.1, .05, b.near)
    b.prisma(b.muro, hx('a8a39a'), b.zona(f, (.35*W-1, 0), (.35*W+1, 0), (.35*W+1, .32), (.35*W-1, .32)), -.6, .16)
    huecos = [(.3, .27*W, 1.2, 2.45), (.35*W-.75, .35*W+.75, terraza, 2.6), (.48*W-.5, .48*W+.5, 1.3, 2.4)]
    f.wall(crema, 0, W, terraza, 3.0, huecos, -2, .2)
    f.window(*huecos[0], -2, .2, DARK, WHITE, 4, 1)
    f.grille(.34, .27*W-.04, 1.24, 2.41, -2, .05, IRON, .13)
    f.door(.35*W-.75, .35*W+.75, terraza, 2.6, -2, .2, hx('3b2a22'), 2, 'glazed')
    f.window(*huecos[2], -2, .2, DARK, WHITE, 2, 1)
    f.grille(.48*W-.46, .48*W+.46, 1.34, 2.36, -2, .05, IRON, .13)
    for c, r in ((.61, .42),):
        pts = [(c*W+r*cos(2*pi*i/16), 1.85+r*sin(2*pi*i/16)) for i in range(16)]
        b.near.face(NEGRO, *[f.at(*p, -1.94) for p in pts[::-1]])
        cinta(f, hx('6a675f'), pts+pts[:1], .04, -1.93)
    # Cream cupboard under the soffit with its two conduits, then the rubble of the west end.
    f.box(hx('e9e2cb'), .70*W, .765*W, 1.75, 2.9, -2, -1.68, b.near, True)
    for t in (.708, .738):
        f.box(hx('e6e2d4'), t*W, t*W+.07, terraza, 1.75, -1.93, -1.86, b.near, True)
    piedras = [hx(c) for c in ('a8967a', '8f7d64', 'b9ab92', '7d6f5c')]
    f.mamposteria(.775*W, W-.72, terraza, 2.72, -1.98, piedras, rng)
    lado = virtual(b, f, 'izquierda', W-.72, W, 0, 2.0)
    lado.mamposteria(0, 1.72, terraza, 2.72, .01, piedras, rng, (.14, .28), (.22, .6))
# Squared corner stones up to the pipe. The white wedge of photo 967375567367796 is sunlight, not paint.
    r, y, k = Random(654), terraza, 0
    while y < 2.66:
        h = min(r.uniform(.2, .32), 2.72-y)
        lado.box(tono(r.choice(piedras), r.uniform(.9, 1.08)), (1.58, 1.7)[k % 2]+r.uniform(-.03, .03), 1.97, y+.012, y+h-.012, 0, .05+r.uniform(0, .015), b.near)
        y, k = y+h, k+1
    lado.quad(hx('6f6559'), 1.7, 1.99, terraza, 2.72, .012, b.near)
    f.box(hx('4d5b66'), W-.80, W-.73, terraza-.3, 2.95, -.08, -.01, b.near, True)
    # Three floors of open balconies, one party wall between two flats.
    M = .46*W
    for k, y in enumerate((3.2, 6.35, 9.5)):
        b.prisma(b.core if k == 2 else b.muro, blanco, b.zona(f, (0, -2.5), (W, -2.5), (W, .28), (0, .28)), y-.2, y, hx('b5b0a5'))
        puertas = [(M*.18, M*.78, y, y+2.3), (M+.9, M+3.5, y, y+2.3)]
        f.wall(hx('e4e1d8'), 0, M, y, y+2.95, puertas[:1], -D, .15)
        f.wall(ocre, M, W, y, y+2.95, puertas[1:], -D, .15)
        for p in puertas:
            f.window(*p, -D, .15, DARK, ('Metal', '9da1a0'), 3, 1, .06)
        f.box(blanco, M-.08, M+.08, y, y+2.95, -D, .1, b.muro)
        f.box(blanco, 0, W, y-.32, y+1.0, .16, .28, b.muro, True)
        for a, c in ((0, .1), (W-.1, W)):
            f.box(blanco, a, c, y, y+1.0, -D, .16, b.muro, True)
        f.box(IRON, .1, W-.1, y+1.2, y+1.235, .2, .235, b.near, True)
        for u in reparto(.15, W-.2, 1.35):
            f.box(IRON, u, u+.03, y+1.0, y+1.2, .2, .23, b.near, True)
        for u in ((1.9, 7.4), (4.6, 9.3), (.8, 5.3, 8.1))[k]:
            f.mancha(u, y+.93, rng.uniform(.45, .9), .22, hx('77736a'), .288, .35, blanco)
        f.box(hx('a29d90'), 0, W, y+.93, y+1.005, .275, .29, b.near)
        f.box(('Metal', 'd3d4cf'), W-1.6, W-.8, y+.05, y+.62, -D+.1, -D+.42, b.near, True)
        if k:
            f.cooler(W-2.9, y+2.35, -D)
        for u in ((.7, 2.2, 3.9), (1.2, 6.3), (2.9, 5.9, 8.2))[k]:
            maceta(f, u, y, -.05)
        cinta(f, ('Metal', 'b9b6ab'), [(M+1, y+2.25), (W-1, y+2.25)], .015, -.2)
    for u, w, c in ((7.3, .9, '8fa9bb'), (8.6, .5, 'c9c4b6')):
        f.box(hx(c), u, u+w, 4.25, 4.32+.9*.12, .14, .3, b.near, True)
        f.quad(hx(c), u, u+w, 3.62, 4.3, .3, b.near)
    # Sloping canopy over the terrace: sheet top, pale green edge, boarded soffit and lamps.
    u0, u1, borde = .03, W-.5, hx('a7c0ab')         # ends at the pipe, short of the neighbour's lantern
    f.part.face(('Ground', '9aa39a', 'zinc'), f.at(u1, 3.0, 1.5), f.at(u0, 3.0, 1.5), f.at(u0, 3.42, .28), f.at(u1, 3.42, .28), uv=[(u1, 0), (u0, 0), (u0, 1.3), (u1, 1.3)])
    b.near.face(hx('e3dcc4'), f.at(u0, 2.9, 1.46), f.at(u1, 2.9, 1.46), f.at(u1, 2.98, -.1), f.at(u0, 2.98, -.1))
    f.box(borde, u0, u1, 2.8, 3.03, 1.44, 1.52, b.muro, True)
    for u in (u0, u1-.06):
        f.perfil(borde, u, u+.06, [(.28, 3.42), (.28, 2.9), (1.46, 2.82), (1.46, 3.02)])
    for u in reparto(u0+.9, u1-.9, 1.3):
        f.perfil(hx('cfc8b0'), u-.035, u+.035, [(-.1, 2.975), (-.1, 2.88), (1.44, 2.81), (1.44, 2.9)])
    for u in (1.9, 5.3, 8.3):
        f.box(hx('8a6f58'), u-.62, u+.62, 2.8, 2.87, .62, .78, b.near, True)
        f.box(('Glass', 'efe9d2'), u-.56, u+.56, 2.76, 2.8, .66, .74, b.near, True)
    hilo = lambda u: 2.74-.05*abs(sin(u*1.9))
    cinta(f, NEGRO, [(u, hilo(u)) for u in reparto(.2, W-.9, .3)], .015, 1.4)
    for u in reparto(.3, W-1, .9):
        f.box(('Glass', 'e8d9a8'), u-.025, u+.025, hilo(u)-.07, hilo(u), 1.375, 1.425, b.near, True)
    # West pier: whitewashed at the sidewalk, bare rubble with creeper from the first floor up.
    f.box(hx('e4e1d8'), W-.72, W-.03, b.base, 3.3, -2.4, .12, b.muro)
    f.box(hx('85796a'), W-.72, W-.03, 3.3, 12.7, -2.4, .1, b.muro)
    gris = [hx(c) for c in ('a59a88', '8d8272', 'bcb3a3', '75695a')]
    f.mamposteria(W-.72, W-.03, 3.3, 12.62, .102, gris, rng, (.13, .22), (.16, .42), .016)
    for k, (y0, y1, x) in enumerate(((3.3, 4.5, .3), (6.5, 8.1, .2), (10.2, 11.3, .36))):
        f.parche(hx('d9d5c9'), [(W-.04, y0), (W-x, y0), (W-x-.1, (y0+y1)/2), (W-x+.06, y1), (W-.04, y1+.15)], 60+k, .152, (hx('c9c4b6'),), None, .04)
    for y0, y1, n in ((4.3, 6.6, 110), (7.2, 9.0, 80), (10.6, 12.5, 90)):
        enredadera(f, W-.75, W-.04, y0, y1, .13, n)
    f.hanging(W-.68, W-.1, 6.5, .1, rng, drop=1.6, density=7)
    f.hanging(W-.68, W-.1, 12.5, .1, rng, drop=2.2, density=7)
    for p in ((.35, '8a5a3a'),):
        f.box(hx(p[1]), .25, 1.5, terraza, terraza+.55, -.55, -.1, b.near, True)
        f.box(tono(hx(p[1]), .8), .2, 1.55, terraza+.5, terraza+.57, -.6, -.05, b.near, True)
        for u, d, h in ((.55, -.3, .95), (.9, -.36, 1.2), (1.22, -.28, .85)):
            arbusto(f, u, terraza+.5, d, h, .42)
    # Blind flanks over the lower neighbours, with their baths.
    for i in (0, 2):
        g = b.cara(i)
        for y in (6.35, 9.5):
            for u in reparto(4.5, g.width-4, 5.2):
                g.ventana(u, .6, y+1.55, y+2.1, 1, 2, perfil=('Metal', '9da1a0'), hueco=.12)
        g.cerrar(hx('c9c6bc'), 12.55)
        for y in (3.2, 6.35, 9.5):
            g.box(hx('b9b5aa'), 0, g.width, y-.2, y, 0, .03, b.near)
        for u in reparto(1, g.width-1, 1.9):
            g.mancha(u+rng.uniform(-.5, .5), 12.5, rng.uniform(1, 3.4), rng.uniform(.4, .9), rng.choice((hx('aaa598'), hx('98938a'))))
        g.box(('Metal', '8f9391'), g.width*.37, g.width*.37+.11, 2, 12.5, .02, .13, b.near)
    for i in (3, 4, 5):
        g = b.cara(i)
        for y in (.2, 3.2, 6.35, 9.5):
            for k, u in enumerate(reparto(1.1, g.width-1.1, 2.6)):
                if y < 1 and k == 0 and i != 5:
                    g.puerta(u, .9, 2.3, hoja=('Metal', '6b7376'), estilo='plank', hojas=1)
                else:
                    g.ventana(u, 1.1 if k % 2 == 0 else .55, y+1.1, y+2.2, 2, 1, perfil=('Metal', '9da1a0'), hueco=.12)
        g.cerrar(hx('cfccc2'), 12.55)
        g.mancha(1.8, 12.5, 2.6, .8, hx('a5a094'))
    b.cuerpo(12.5, b.shape.difference(b.zona(f, (-.1, 1), (W+.1, 1), (W+.1, -2.45), (-.1, -2.45))))
    techo = union_all([b.shape, b.zona(f, (0, -.1), (W, -.1), (W, .55), (0, .55))])
    for u, lado in ((0, 1), (W, -1)):
        b.core.face(hx('c9c6bc'), *[f.at(u, y, d) for d, y in ((-2.46, b.base), (0, b.base), (0, 12.5), (-2.46, 12.5))][::lado])
    b.prisma(b.core, hx('8c3b38'), techo, 12.5, 12.68, hx('6e6a64'))
    at = virtual(b, f, 'atras', 0, W, 0, 14)
    cub = b.ala(f, .25, W-.25, .3, 13.5)
    b.cubierta(('Ground', '5d5f5c', 'zinc'), cub, [(f, 12.75, .12, .2), (at, 12.75, .12, 0)], pared=12.68)
    b.cubierta(('Ground', '868a86', 'zinc'), b.ala(f, .25, W-.25, 16, 29), [(b.edges[0], 12.95, .1, 0)], pared=12.68)
    b.prisma(b.core, hx('cdc9bf'), b.ala(f, W*.35, W*.75, 13.6, 16), 12.6, 14.9, hx('9a958b'))
    b.tanque(f, 4.4, 14.8, 14.9, .6, 1.3, part=b.core)
    b.tanque(f, 6.6, 14.8, 14.9, .6, 1.3, ('Metal', '3d5a78'))
    for u, d in ((2, 31), (5, 33), (8, 31)):
        b.equipo(f, u, d, 12.7)


def casa_balcon_de_plantas():
    """w301269025: timber floor on thin flat-iron triangles, full of pots."""
    b = Casa('w301269025', 'Casa del balcón de plantas', 7.3, hx('e4e2db'), (0, .5))
    f, W = b.cara(0), b.edges[0].width
    sucio = b.wall
    # Shallow frame round the single door.
    f.box(hx('e9e8e3'), .16*W-.78, .16*W-.58, f.acera(1)-.2, 2.85, 0, .05, b.muro)
    f.box(hx('e9e8e3'), .16*W+.58, .16*W+.78, f.acera(1)-.2, 2.85, 0, .05, b.muro)
    f.box(hx('e9e8e3'), .16*W-.78, .16*W+.78, 2.85, 3.0, 0, .05, b.muro)
    a, c, y = f.puerta(.16*W, .95, 2.2, hoja=hx('cfcbc2'), estilo='panel', hojas=1, hueco=.16)
    f.quad(HUECO, a+.13, c-.13, y+1.05, 2.05, -.085, b.near)
    for k in range(6):
        cinta(f, ('Metal', 'b8b8b2'), [(a+.13, y+1.15+k*.17), (c-.13, y+1.15+k*.17)], .012, -.08)
        cinta(f, ('Metal', 'b8b8b2'), [(a+.16+k*.125, y+1.05), (a+.16+k*.125, 2.05)], .012, -.078)
    a, c = .40*W-.6, .40*W+.6
    y = f.pie(a, c, .04)
    f.abrir(a, c, y, 2.9)
    f.shutter(a, c, y+.02, 2.9, 0, .2, ('Metal', '8b8d89'))
    f.box(hx('8b877f'), a, c, y-.25, y+.025, -.3, .02, b.near)
    f.box(('Glass', 'eef0ea'), a+.15, c-.15, 3.08, 3.14, .05, .13, b.near, True)
    f.ventana(.66*W, 1.2, 1.6, 2.55, 2, 1, hx('e4e2dc'), .07, .03, hueco=.2, reja=WHITE)
    a, c = .90*W-.55, .90*W+.55
    y = f.pie(a, c, .1)
    f.abrir(a, c, y, 2.85)
    f.quad(HUECO, a, c, y, 2.85, -.24)
    f.box(hx('e4e2dc'), a, c, y, y+.25, -.24, -.02, b.near)
    f.grille(a+.02, c-.02, y+.27, 1.9, -.1, .05, WHITE, .1)
    f.box(hx('e4e2dc'), a, c, 1.92, 2.0, -.2, 0, b.near)
    for k in range(9):
        cinta(f, ('Metal', 'a8a8a2'), [(a, 2.05+k*.09), (c, 2.05+k*.09)], .01, -.1)
        cinta(f, ('Metal', 'a8a8a2'), [(a+.06+k*.122, 2.0), (a+.06+k*.122, 2.85)], .01, -.098)
    for k, t in enumerate((.14, .40, .66, .90)):
        f.puerta(t*W, 1.0, 6.25, y0=4.0, hoja=hx(('6d5138', '5f4a38', '7a6248', '665040')[k]), estilo='panel' if k % 2 else 'louvre', marco=hx('a08a6c'), mw=.08, mt=.03, abierta=0 if k == 2 else None)
    f.cerrar(sucio, 7.25)
    # Plain whitewash down to the sidewalk, as in 2020.
    for u, t in ((.25, 2.3), (2.7, 1.2), (5.1, 1.5), (7.6, 1.1)):
        f.mancha(u, 3.75, t, .55, hx('b1aca1'))
    f.lantern(.03*W+.05, 2.75)
    acero = hx('b98a88')
    u0 = .10*W
    f.box(hx('6e655a'), u0, W-.05, 3.9, 3.98, 0, 1.3, b.muro, True)
    for u in reparto(u0+.05, W-.1, .42):
        f.box(hx('544c43'), u, u+.04, 3.85, 3.9, 0, 1.24, b.near)
    f.box(acero, u0, W-.05, 3.82, 3.99, 1.24, 1.32, b.muro, True)
    f.box(acero, u0, u0+.08, 3.82, 3.99, 0, 1.24, b.near, True)
    for u in reparto(u0+.05, W-.12, 1.02):
        for p in ([(.02, 3.1), (1.22, 3.82)], [(.02, 3.1), (.02, 3.82)], [(.5, 3.39), (.5, 3.82)], [(.5, 3.39), (.02, 3.82)], [(.5, 3.82), (.86, 3.6)]):
            f.fleje(('Metal', '3c3835'), u, p, .035)
    g = b.borde(b.zona(f, (u0, 0), (W-.05, 0), (W-.05, 1.3), (u0, 1.3)), .04)
    barras(g, IRON, 3.98, .95, .11)
    for k in range(int(g.width/.34)):
        cinta(g, ('Metal', '5b5f5a'), [(k*.34, 4.05), (k*.34+.34, 4.85)], .01, -.02)
        cinta(g, ('Metal', '5b5f5a'), [(k*.34, 4.85), (k*.34+.34, 4.05)], .01, -.022)
    for u in (u0+.45, u0+1.0, .58*W, W-.7):
        maceta(f, u, 3.98, 1.0, hx(rng.choice(('9a5b3c', '7c4a33', 'b7b2a6'))), alto=rng.uniform(.3, .55))
    f.hanging(u0+.3, u0+1.2, 4.05, 1.28, rng, drop=.5, density=4)
    f.box(acero, u0, u0+.09, 3.98, 6.9, 1.18, 1.27, b.near, True)
    for u in (.55*W, W-.16):
        f.box(hx('5c4a3a'), u, u+.08, 3.98, 6.9, 1.18, 1.26, b.near, True)
    chapa = ('Ground', '55504b', 'zinc')
    fr = b.ala(f, -1, W+1, -1, 10.2)
    at = virtual(b, f, 'atras', 0, W, 0, 10.2)
    b.cubierta(chapa, fr, [(f, 7.35, .38, 1.4), (at, 7.0, .38, .3)], pared=7.0, soffit=hx('463f38'), gable=hx('c5c0b5'))
    canes(f, .1, W-.1, 7.26, .38, 1.36, hx('6a5644'), .62)
    # Patio side: lime plaster, a timber gallery and lean-tos.
    cal = hx('cdc6b6')
    for i in range(1, len(b.edges)):
        g = b.edges[i]
        if i in (2, 3, 4, 7):
            g = b.cara(i)
            n = max(1, int(g.width//2.7))
            for k in range(n):
                u = (k+.5)*g.width/n
                if k == 0:
                    g.puerta(u, 1, 2.3, hoja=hx('5f6f5a'), estilo='plank')
                else:
                    g.ventana(u, .9, 1.1, 2.3, 2, 2, perfil=hx('7a6248'))
                if i in (3, 7):
                    g.puerta(u, 1, 5.8, y0=3.65, hoja=hx('5f6f5a'), estilo='plank')
                else:
                    g.ventana(u, .9, 4.5, 5.6, 2, 2, perfil=hx('7a6248'))
            g.cerrar(cal, 6.5)
            for k in range(2 if i in (3, 7) else 1):
                u = rng.uniform(.5, g.width-.5)
                y = rng.uniform(2.6, 5.9)
                if g.libres(u-.35, u+.35, y-.4, y+.4) == [(u-.35, u+.35)]:
                    g.desconchado(u-.34, u+.34, y-.4, y+.4, [hx('b08f6a'), BRICK], .013, 11, k+i*7)
            if i in (3, 7):
                g.gallery(.3, g.width-.3, 3.6, .95, hx('5f6f5a'), hx('6a5644'), .95, .16, 2.4, None, 2.5, brackets=2.4)
    atras = b.shape.difference(fr)
    b.cuerpo(7.0, fr)
    b.cuerpo(6.5, atras, color=cal)
    este = virtual(b, b.edges[1], 'frente', 0, b.edges[1].width, 0, 0)
    b.cubierta(('Ground', '7f817c', 'zinc'), atras, [(b.edges[7], 6.5, .2, .5)], pared=6.5, gable=cal, ajuste=.5)
    b.tanque(f, 6.5, 22, 7.3, .5, 1.1, ('Metal', '35526b'))


def casa_plaza():
    """w301268929: the decayed lime-washed corner on the cathedral square."""
    cal = hx('dfe0df')
    b = Casa('w301268929', 'Casa de la plaza', 9.3, cal, (9, .45), quita=((-1593.48, 1984.77),))
    f, n = b.cara(9), b.cara(0)
    W, N = f.width, n.width
    assert W > 25 and N > 19
    sombra, ocre, ladrillo = hx('2c2f2e'), hx('c9a37c'), hx('a8694a')
    esquina, lado = 4.25, .82*N
    BAL, AP, CALIZA = hx('a19f97'), ('Ground', '4a4744', 'zinc'), hx('c6c6c0')
    for f_, bays in ((f, ((.11, 0), (.26, 1), (.41, 2), (.57, 3), (.74, 4), (.92, 5))), (n, ((.17, 6), (.43, 7), (.66, 8), (.88, 9)))):
        for t, k in bays:
            c = t*f_.width
            hoja, estilo, abre = {3: (hx('2f4a3c'), 'louvre', 1), 4: (hx('d8dad6'), 'louvre', None), 5: (hx('d3d5d1'), 'plank', None), 7: (sombra, 'louvre', 0)}.get(k, (sombra, 'louvre', None))
            a, e, y = f_.puerta(c, 1.35, 6.72, .34, y0=4.72, hoja=hoja, estilo=estilo, marco=hx('b6b5ae'), mw=.2, mt=.05, abierta=abre, hueco=.34,
                                transom=.5 if k == 4 else 0, rays=3, fan=hoja)
            for u in (a-.24, e):
                f_.box(hx('c0bfb8'), u, u+.24, 6.64, 6.78, 0, .09, b.near)
            if k == 5:
                f_.box(HUECO, c+.05, c+.6, 5.15, 6.3, -.3, -.24, b.near)
            plan = b.zona(f_, (c-1.0, 0), (c+1.0, 0), (c+1.0, .66), (c-1.0, .66))
            g = balcon(b, f_, plan, 4.72, BAL, .15, .09, tono(BAL, .85))
            barras(g, IRON, 4.72, .92, .115, 0, .035)
            mensulas(f_, (c-.68, c+.68), tono(BAL, .95), 4.48, .6, .26, 'voluta')
            caida = {0: .04, 2: .0, 5: -.1, 8: .12}.get(k, .02)
            f_.toldo(AP, c-1.08, c+1.08, 7.72+(.05 if k % 2 else 0), 7.62, .86, IRON, caida)
            bajo = rng.uniform(.5, 1.0)
            f_.mancha(c-.6, 4.3, .6 if k in (0, 9) else bajo, .5, hx('a7a69f'))      # short over the open shop
            if k in (1, 4, 8):
                f_.hanging(c-.6, c-.45, 4.5, .3, rng, drop=.3, density=18)
    # Condenser kept on the second balcony.
    c = .26*W
    f.box(('Metal', 'cfd0ca'), c-.45, c+.45, 4.76, 5.42, .2, .52, b.near, True)
    f.quad(('Metal', '4d5355'), c-.36, c+.1, 4.84, 5.34, .53, b.near)
    # Ground floor on the square.
    a, e = .19*W, .31*W
    y = f.pie(a, e, .32)
    f.abrir(a, e, y, 3.05, 0, .1)
    f.quad(('Glass', '35434a'), a, e, y, 3.05, -.25)
    for u in reparto(a+.03, e-.03, .78):
        f.box(hx('6d4a30'), u-.035, u+.035, y, 3.05, -.25, -.16, b.near)
    for v in (y+.04, 2.45, 3.01):
        f.box(hx('6d4a30'), a, e, v-.04, v+.04, -.25, -.15, b.near)
    f.box(hx('c5c6c2'), a-.1, e+.1, 3.05, 3.3, -.02, .2, b.muro)
    f.box(hx('6d4a30'), a-.06, e+.06, y-.1, y, -.25, .05, b.near)
    arcos = {}
    for t, w in ((.37, 1.5), (.45, 1.45), (.56, 1.5), (.74, 1.5), (.90, 1.55)):
        arcos[t] = (t*W, w, 3.28-w/2+(-.1 if t > .7 else 0), w/2)
    c, w, sp, r = arcos[.37]
    a, e = c-w/2, c+w/2
    y = f.pie(a, e, .05)
    f.abrir(a, e, y, sp, r, .24)
    f.fill(HUECO, a, e, y, sp, r, -.34)
    f.casing(CALIZA, a, e, y-.3, sp, 0, .2, .04, r, False, False, n=10)
    f.grille(a+.02, e-.02, y+.02, sp, -.2, .05, IRON, .11)
    f.fanlight(a, e, sp, r, -.14, IRON, 9)
    for q in (.35, .7):
        cinta(f, IRON, [(c-r*q*cos(pi*i/10), sp+r*q*sin(pi*i/10)) for i in range(11)], .025, -.13)
    cinta(f, IRON, [(c-.45, y+1.35), (c, y+1.9), (c+.45, y+1.35), (c, y+.8), (c-.45, y+1.35)], .03, -.12)
    f.box(hx('8b877f'), a, e, y-.35, y, -.34, .05, b.near)
    for t, bloque in ((.45, True), (.74, False)):
        c, w, sp, r = arcos[t]
        a, e = c-w/2, c+w/2
        y = f.pie(a, e, .02)
        f.abrir(a, e, y, sp, r, .2)
        f.quad(hx('e3e4e2'), a, e, y-.3, sp, -.1)
        f.fill(NEGRO if bloque else DARK, a, e, sp, sp, r, -.1 if bloque else -.3)
        f.casing(CALIZA if not bloque else hx('d3d4d0'), a, e, y-.3, sp, 0, .2, .04, r, False, False, n=10)
        if bloque:
            for k in range(1, 11):
                f.quad(hx('bfc0bc'), a, e, y+k*.21-.008, y+k*.21+.008, -.09, b.near)
                for j in range(4):
                    u = a+(j+(.5 if k % 2 else 1))*.4
                    if u < e-.03:
                        f.quad(hx('bfc0bc'), u-.007, u+.007, y+(k-1)*.21, y+k*.21, -.09, b.near)
        else:
            f.fanlight(a, e, sp, r, -.26, IRON, 11)
            f.box(hx('d0d1cd'), a, e, sp-.06, sp+.05, -.3, .0, b.near)
            for u, v in ((c-.2, 1.4), (c+.35, .9), (c+.1, 1.9)):
                f.desconchado(u-.05, u+.05, v-.05, v+.05, [NEGRO], -.088, 6, int(u*7))
    for t in (.56, .90):
        c, w, sp, r = arcos[t]
        a, e = c-w/2, c+w/2
        y = f.pie(a, e, .05)
        f.abrir(a, e, y, sp, r, .22)
        f.fill(HUECO, a, e, y, sp, r, -.42)
        f.casing(CALIZA, a, e, y-.3, sp, 0, .2, .04, r, False, False, n=10)
        f.box(hx('8b877f'), a, e, y-.35, y, -.42, .05, b.near)
        if t == .56:
            for u in (a+.04, e-.3):
                for v in range(5):
                    f.box(hx(('d8c49a', '8a6a48', 'b5483c', 'e3dccb', '6f8f8a')[v]), u, u+.26, y+.15+v*.36, y+.42+v*.36, -.41, -.3, b.near)
            f.box(hx('e8e9e6'), a, e, sp-.42, sp+.04, -.42, -.02, b.near)
            f.panel(hx('3f9fb0'), a-.05, e+.05, sp-.4, sp+.02, 0, .09, hx('d9a53c'))
            for k, tinte in enumerate(('d9a53c', 'c9503c', '5fae6a', 'e8dfc4')):
                f.quad(hx(tinte), a+.12+k*.36, a+.34+k*.36, sp-.3, sp-.1, .115, b.near)
            f.box(('Glass', 'f0e2b0'), c-.13, c+.13, sp+.3, sp+.42, -.3, -.1, b.near, True)
        else:
            # Open shop, no leaves: pale cloths under the lintel, a rail and stacked goods in the dark.
            for u0, w0, v0, tinte in ((a+.06, .4, .5, 'b86a7c'), (e-.52, .42, .46, 'c98792')):
                f.box(hx(tinte), u0, u0+w0, sp-.08-v0, sp-.08, -.4, -.36, b.near, True)
                f.box(tono(hx(tinte), 1.2), u0+.06, u0+w0-.06, sp-.02-v0, sp-.2, -.37, -.35, b.near)
            f.box(hx('4a3d32'), a, e, sp-.08, sp-.03, -.4, -.34, b.near)
            for v, tinte in enumerate(('6f4a3a', 'c9b48c', '5b6f72', 'b89a6a', '8a4f48')):
                f.box(hx(tinte), e-.3, e-.03, y+.05+v*.36, y+.33+v*.36, -.41, -.24, b.near)
            f.fanlight(a, e, sp, r, -.3, IRON, 7)
    # Wall, above and beside the open corner shop.
    f.cerrar(cal, 3.55, esquina, W, tope=False)
    f.cerrar(cal, 8.55, y0=3.55)
    f.box(cal, 0, .5, b.base, 3.55, -.5, 0, b.muro, True)
    f.box(hx('6a5138'), .3, esquina+.25, 3.3, 3.56, -.35, .06, b.muro, True)
    # Plaster losses traced from the 2026 photos. Brick shows only between bays 3 and 4 and by the last arch.
    orla, tierra = hx('eceae4'), (hx('c6a27b'), hx('d9bb97'))
    f.parche(hx('cfad87'), [(20.24, 4.33), (20.24, 7.55), (19.75, 7.82), (19.3, 8.05), (19.45, 8.5), (22.75, 8.5), (22.7, 7.86), (22.1, 7.65), (21.66, 7.45), (21.6, 7.1), (22.05, 6.8),
                            (22.62, 6.68), (22.74, 6.34), (22.48, 6.08), (22.3, 5.86), (22.7, 5.58), (22.74, 5.35), (22.55, 5.02), (22.3, 4.7), (22.0, 4.33)], 11, .022, tierra, orla)
    f.parche(hx('cfad87'), [(24.7, 8.0), (24.75, 8.5), (26.0, 8.5), (25.9, 8.25), (25.3, 8.02)], 12, .022, tierra[:1], orla)
    f.parche(hx('cfad87'), [(15.88, 4.45), (15.84, 6.0), (16.28, 5.94), (16.5, 5.55), (17.3, 5.6), (17.55, 5.9), (18.36, 5.88), (18.38, 4.36), (17.6, 4.33), (17.0, 4.6), (16.3, 4.5)], 13, .022, tierra, orla)
    f.parche(hx('d3b18c'), [(11.66, 4.72), (11.62, 7.15), (12.86, 7.2), (12.9, 6.5), (12.78, 5.6), (12.84, 5.1), (12.4, 4.72)], 14, .022, tierra, orla)
    f.masonry(11.82, 12.72, 4.98, 6.62, rng, hx('a5694c'), hx('b99a78'), .03, (.25, .08))
    f.parche(hx('cfad87'), [(24.5, 1.98), (24.46, 2.95), (25.35, 2.98), (25.55, 2.5), (25.2, 2.02)], 15, .022, tierra[:1], orla)
    f.masonry(24.52, 25.2, 2.08, 2.84, rng, hx('a05a40'), hx('b99a78'), .03, (.25, .08))
    f.panel(hx('d9cdb6'), .335*W-.62, .335*W+.62, 5.75, 7.0, 0, .05, hx('a89c86'))
    # Mould: a broad pale wash, grey blots that gather under the eave and round the awnings, and dark specks.
    # Nothing may hang in the open shop bay: below its beam the skins start behind the south post.
    muro = Polygon([(.5, 3.6), (esquina+.05, 3.6), (esquina+.05, 0), (W, 0), (W, 4.12), (.5, 4.12)])
    def moho(g, lo, hi, centros, s):
        for k, (tinte, parte) in enumerate((('d5d6d3', .62), ('c9cac6', .40), ('bbbcb7', .22), ('abaca6', .09))):
            g.nube(hx(tinte), lo, hi, 4.34, 8.52, 1, (.1, .27), .008+.002*k, 1.55, 2.5, s, cubre=parte)
        g.nube(hx('94958f'), lo, hi, 7.9, 8.53, 1, (.06, .24), .0165, 1.9, .9, s+3, cubre=.3)
        for k, c in enumerate(centros):
            g.nube(hx('a3a49e'), c-1.3, c+1.3, 6.95, 7.95, 1, (.08, .2), .0175, 1, 1.3, s+10+k, cubre=.26)
        for k, (tinte, parte) in enumerate((('d5d6d3', .4), ('cacbc7', .14)) if g is f else ()):
            g.nube(hx(tinte), lo, hi, .6, 4.1, 1, (.06, .22), .007+.002*k, 1.9, 2.0, s+4, dentro=muro, cubre=parte)
        # Fine rain grime, thin and upright, as on the 2026 photos.
        antes = rng.getstate()
        for k in range(round((hi-lo)*1.5)):
            u = lo+.2+(hi-lo-.4)*(k+rng.uniform(.1, .9))/round((hi-lo)*1.5)
            if not any(abs(u-c) < .95 for c in centros):
                g.mancha(u, 8.5, rng.uniform(.9, 2.6), rng.uniform(.25, .6), hx('8d8e87'), .0172, .5)
        rng.setstate(antes)
    moho(f, .52, W-.52, [t*W for t in (.11, .26, .41, .57, .74, .92)], 200)
    moho(n, .36, N-.52, [t*N for t in (.17, .43, .66, .88)], 300)
    f.nube(hx('cccdc9'), esquina+.3, W-.55, 1.0, -.6, 110, (.06, .2), .010, 1.5, 1.1, 230, cubre=.3)
    for u in (1.9, 5.2, 9.1, 13.2, 18.6, 23.0, 25.3):
        f.mancha(u, 8.5, rng.uniform(.5, 1.2), .3, hx('7f7f78'), .018)
    for t in (.33, .655, .83):
        f.lantern(t*W, 2.95)
    for t in (.62, .665, .84):
        placa(f, t*W, 3.2 if t == .84 else 2.2, .5 if t == .84 else .4, .16 if t == .84 else .75, hx('d8d5cc') if t != .665 else hx('8a8378'))
    # Exposed corner stones: full height to the south, upper floor only over the open shop.
    sillar = hx('9a978f')
    for k in range(20):
        v, w0 = k*.44-.2, .5 if k % 2 else .34
        if v+.4 < 8.5:
            f.box(tono(sillar, .9+(k*7 % 5)*.04), W-w0, W, v, v+.4, -.01, .03, b.near)
        if 4.4 < v and v+.4 < 8.5:
            f.box(tono(sillar, .92+(k*3 % 5)*.04), 0, w0, v, v+.4, -.01, .03, b.near)
            n.box(tono(sillar, .92+(k*3 % 5)*.04), N-(.84-w0), N, v, v+.4, -.01, .03, b.near)
    # North front: white entrance, ochre shop, open corner.
    rojo = hx('74493b')
    a, e, y = n.puerta(.17*N, 1.5, 2.5, .75, hoja=hx('7a4a2c'), estilo='panel', marco=hx('e9e5da'), mw=.12, mt=.03, hueco=.36, rays=7)
    cinta(n, IRON, [(a+.3, 2.9), (a+.5, 3.05), (.17*N, 2.8), (e-.5, 3.05), (e-.3, 2.9)], .03, -.29)
    for s in (-1.35, 1.35):
        n.lantern(.17*N+s, 2.75)
    oc = hx('e3bd84')
    for t in (.44, .68):
        a, e = t*N-.85, t*N+.85
        n.abrir(a, e, .0, 2.35, .85, .1)
        n.fill(tono(oc, .9), a, e, 0, 2.05, 0, -.06)
        n.box(tono(oc, .9), a, e, 1.98, 2.07, -.3, .03, b.near)
        n.fill(DARK, a, e, 2.05, 2.35, .85, -.28)
        n.fanlight(a, e, 2.35, .85, -.22, IRON, 11)
        cinta(n, IRON, [(t*N-.45*cos(pi*i/10), 2.35+.45*sin(pi*i/10)) for i in range(11)], .025, -.2)
        n.casing(hx('ecd2a6'), a, e, 0, 2.35, 0, .1, .04, .85, False, False, n=10)
    n.cerrar(cal, 3.55, 0, .38*N, tope=False)
    n.cerrar(oc, 3.55, .38*N, lado, tope=False)
    n.cerrar(oc, 4.3, .38*N, N, y0=3.55, tope=False)
    n.cerrar(cal, 4.3, 0, .38*N, y0=3.55, tope=False)
    n.cerrar(cal, 8.55, y0=4.3)
    n.box(oc, N-.52, N-.01, b.base, 3.55, -.47, .012, b.muro, True)      # its sides stay clear of the white pier faces
    n.zocalo(rojo, .55, u1=.38*N, grueso=.03)
    n.zocalo(tono(oc, .86), .22, u0=.38*N, u1=lado, grueso=.02)
    # Toothed stones on the joint, brown below and bare grey above, as left by the 2020 whitewash.
    for k in range(21):
        w0, v = (.55 if k % 2 else .34)+.05*sin(k*2.3), k*.41-.2
        n.box(tono(rojo if v < .55 else hx('85695b') if v < 4.1 else hx('8b8278'), .9+.05*(k*7 % 5)), .02, w0, v, v+.33, -.01, .035, b.near)
    n.nube(hx('d5d6d3'), .6, .375*N, .7, 4.1, 1, (.06, .22), .007, 1.9, 1.2, 329, cubre=.3)
    n.nube(hx('ead9b8'), .39*N, lado-.05, 1.3, -.3, 60, (.07, .3), .013, 1.7, .9, 330)
    n.nube(hx('d3a869'), .39*N, lado-.05, 3.3, 4.1, 30, (.05, .2), .015, 1.3, .9, 331)
    for s, pts in ((21, [(.27, 5.0), (.268, 6.7), (.30, 6.9), (.335, 6.5), (.33, 5.6), (.31, 5.0)]), (22, [(.53, 5.7), (.535, 7.8), (.57, 7.9), (.582, 7.0), (.56, 5.8)]), (23, [(.755, 4.5), (.75, 5.7), (.785, 5.9), (.79, 4.8)])):
        n.parche(hx('cfad87'), [(u*N, v) for u, v in pts], s, .022, tierra[:1], orla)
    n.masonry(.54*N, .572*N, 6.3, 7.3, rng, hx('a5694c'), hx('b99a78'), .03, (.25, .08))
    n.fleje(IRON, .8*N, [(.02, 3.1), (.35, 3.35), (.7, 3.2)], .035)
    n.lantern(.8*N, 2.8, .25)
    # Open corner shop: floor, back counter, posts and sloping awning on both streets.
    hueco = b.zona(f, (-.05, .05), (esquina, .05), (esquina, -(N-lado)), (-.05, -(N-lado))).intersection(b.shape)
    # The slab stops inside the corner pier, so their faces never share a plane.
    losa = hueco.difference(b.zona(f, (-.3, .3), (.47, .3), (.47, -.44), (-.3, -.44)))
    b.prisma(b.muro, hx('8d857b'), losa, b.base, f.pie(.5, 4, .03))
    b._under(hx('6f6a62'), hueco, b.floor+3.56, b.muro)      # above the wall foot, so no light shows between them
    for u, d in ((esquina-1.1, -2.6), (1.6, -2.7)):
        f.box(hx('6d543b'), u-.55, u+.55, .1, 1.05, d-.3, d+.3, b.near, True)
        for v in (1.5, 1.95, 2.4):
            f.box(hx('7c6248'), u-.6, u+.6, v, v+.05, d-.42, d-.12, b.near, True)
            for j in range(4):
                f.box(hx(rng.choice(('b5483c', '3f7f8c', 'd0a23f', 'e3dccb', '4f6f4a'))), u-.5+j*.28, u-.3+j*.28, v+.05, v+.27, d-.38, d-.2, b.near, True)
    for u, d in ((2.2, -.12), (esquina-.1, -.12)):
        f.box(hx('6a5138'), u-.07, u+.07, 0, 3.3, d-.07, d+.07, b.muro, True)
    n.box(hx('6a5138'), lado+1.6, lado+1.74, 0, 3.56, -.2, -.06, b.muro, True)
    f.part.face(('Ground', '5d5f5c', 'zinc'), f.at(esquina+.1, 2.95, 1.15), f.at(-.1, 2.95, 1.15), f.at(-.1, 3.5, .03), f.at(esquina+.1, 3.5, .03), uv=[(4, 0), (0, 0), (0, 1.3), (4, 1.3)])
    for u in (.15, 1.5, 2.9, esquina-.05):
        f.fleje(IRON, u, [(.03, 2.7), (.6, 2.95), (1.1, 2.93)], .035)
    f.box(hx('4b4540'), -.1, esquina+.1, 2.9, 2.96, 1.1, 1.17, b.near, True)
    # String course and a plain stained wall head round the corner.
    for g, tr in ((f, (9, esquina+.0, W-.02)), (n, (0, .02, lado))):
        g.box(hx('cfcfca'), tr[1], tr[2], 4.18, 4.3, -.01, .08, b.muro)
        g.box(hx('b5b5af'), tr[1], tr[2], 4.12, 4.18, -.01, .05, b.near)
    for g, p, q in ((f, 0, esquina), (n, lado, N)):
        g.box(hx('cfcfca'), p, q, 4.18, 4.3, -.01, .08, b.near)
        g.box(hx('b5b5af'), p, q, 4.12, 4.18, -.01, .05, b.near)
    y = cornisa(b, [(9, 0, W-.02), (0, .02, N)], 8.55, ((.06, .10), (.42, .06), (.08, .14)), hx('b3aea3'))
    for g, largo, s in ((f, W, 400), (n, N, 420)):
        g.nube(hx('9c968a'), .05, largo-.05, 8.62, 9.02, round(largo*7), (.08, .34), .066, 1.2, .5, s, libre=False)
        g.nube(hx('7f796e'), .05, largo-.05, 8.62, 9.02, round(largo*7), (.04, .2), .070, 1.7, .5, s+1, libre=False)
        g.nube(hx('c6c2b8'), .05, largo-.05, 8.62, 8.95, round(largo*3), (.05, .2), .073, 1, .6, s+2, libre=False)
    # Two rooted plants on the south joint, where the photos show them.
    f.hanging(W-.5, W-.05, 3.75, .04, rng, drop=.75, density=16)
    f.hanging(W-.45, W-.1, 8.6, .1, rng, drop=.3, density=14)
    borde = hx('57504a')
    onda(f, -.46, W, y-.02, .27, -.42, .47, borde, esquina=0)
    onda(n, 0, N+.46, y-.02, .27, -.42, .47, borde, esquina=N)
    # Roofs: three wings round the patio.
    rojo2, zinc = ('Ground', 'b5443f', 'zinc'), ('Ground', '8e6c62', 'zinc')
    sur, este, norte = b.edges[2], b.edges[3], b.edges[4]
    alaN = b.ala(n, -1, N+1, -1, 10.6)
    alaO = b.ala(f, -1, W+1, -1, 9.6)
    alaS = b.ala(f, 22.0, W+1, -1, 30)
    bajo = 7.9
    b.cubierta(rojo2, alaN, [(n, y-.02, .27, .46), (f, y-.02, .27, .46), (sur, bajo, .27, .4)], pared=bajo, sin=b.zona(f, (4.6, -.25), (W+1, -.25), (W+1, 2), (4.6, 2)), cap=hx('93352f'), fascia=hx('3f3a36'), soffit=hx('4a443e'))
    b.cubierta(rojo2, alaO, [(f, y-.02, .27, .46), (este, bajo, .27, .4), (n, y-.02, .27, .46)], pared=bajo, sin=b.zona(n, (-1, -.25), (N-4.6, -.25), (N-4.6, 2), (-1, 2)), cap=hx('93352f'), fascia=hx('3f3a36'), soffit=hx('4a443e'))
    b.cubierta(zinc, alaS, [(f, y-.02, .27, .46), (norte, bajo, .2, .35)], pared=bajo, sin=b.zona(f, (-1, -.25), (W+2, -.25), (W+2, 2), (-1, 2)), cap=hx('7c5a52'), fascia=hx('3f3a36'))
    revoque = hx('cfc8ba')
    for i, paso in ((2, 2.4), (3, 2.6), (4, 2.4), (6, 3.4)):
        g = b.cara(i)
        k = max(1, int(g.width//paso))
        for j in range(k):
            u = (j+.5)*g.width/k
            if (i+j) % 4 == 3:
                g.ciego(u, 1.0, .1, 2.35, 0, hx('b9b2a4'), .07, hx('a79f90'), .1)
            else:
                g.puerta(u, 1.05, 2.4, hoja=hx(('4f5b50', '6a5138', '7b6a55')[j % 3]), estilo='plank')
            g.puerta(u, 1.05, 7.0, y0=4.45, hoja=hx(('3e4f47', '5b4a38')[j % 2]), estilo='louvre')
        g.cerrar(revoque, bajo)
        g.nube(hx('b5ad9c'), .1, g.width-.1, 5.8, bajo-.02, round(g.width*5), (.06, .26), .010, 2, 1.3, 500+i)
        if i in (3, 4):
            # One uneven loss per long wall, none alike.
            u, v, du, dv = ((2.1, 3.3, .8, .5), (6.9, 6.1, .45, .9))[i-3]
            g.parche(hx('b89a74'), [(u-du, v-dv*.6), (u-du*.8, v+dv*.7), (u+du*.1, v+dv), (u+du, v+dv*.3), (u+du*.6, v-dv)], 510+i, .013, (hx('a88a66'),), None)
        if i != 6:
            g.gallery(.05, g.width-.05, 4.4, 1.05, hx('57503f'), hx('63503c'), .95, .17, 2.4, None, 3.0, brackets=2.4)
    b.cuerpo(4.0, b.shape.difference(hueco.buffer(.02)), lados={})
    b.cuerpo(bajo, y0=4.0)
    for g, u, v in ((f, 9, 5.0), (n, 6, 5.2)):
        b.chimenea(g, u, v, 10.2, .9, .5, hx('b9a791'))


# Calle 5a Oeste -----------------------------------------------------------------
def casa_galerias_verdes():
    """w301268848: three tall floors, two dark green galleries under fretwork, high cream gable."""
    crema, ocre = hx('e5d5b0'), hx('e8cf9c')
    G1, G2, ALERO, PEND = 5.1, 9.4, 13.6, .34
    b = Casa('w301268848', 'Casa de las galerías verdes', ALERO, crema, (5, .5))
    f, W = b.cara(5), b.edges[5].width
    verde = hx('1f4f45')
    for k, t in enumerate((.18, .50, .82)):
        c = t*W
        f.puerta(c, 1.7, 2.95, .85, hoja=verde, estilo='panel', marco=hx('d6c39a'), mw=.16, mt=.04, fan=verde, rays=7, umbral=hx('8f8d88'), hueco=.34)
        f.puerta(c, 1.65, G1+2.4, .82, y0=G1+.05, hoja=verde, estilo='glazed', marco=hx('efe3c6'), mw=.13, mt=.04, fan=verde, rays=7, abierta=1 if k == 0 else None)
        f.puerta(c, 1.65, G2+2.3, .82, y0=G2+.05, hoja=verde, estilo='glazed', marco=hx('efe3c6'), mw=.13, mt=.04, fan=verde, rays=7)
    f.cerrar(crema, ALERO-.05)
    f.zocalo(hx('a9a293'), .7, grueso=.03)
    u0, u1, F = .1, W-.1, 1.3
    techo = ALERO-PEND*F-.12
    for y, prox in ((G1, G2), (G2, techo)):
        b.prisma(b.muro, hx('3f5f52'), b.zona(f, (u0, 0), (u1, 0), (u1, F), (u0, F)), y-.14, y, hx('6d5a45'), True)
        f.box(verde, u0, u1, y-.3, y-.02, F-.06, F+.03, b.near, True)
        feston(f, tono(verde, 1.12), u0, u1, y-.3, F+.01, .2, .26)
        for s in (u0, u1):
            f.box(verde, min(s, u1-.05), min(s, u1-.05)+.05, y-.3, y-.02, 0, F, b.near, True)
        for u in reparto(u0+.3, u1-.3, 1.3):
            f.box(tono(verde, .8), u, u+.07, y-.26, y-.14, 0, F-.06, b.near)
        g = b.borde(b.zona(f, (u0, 0), (u1, 0), (u1, F), (u0, F)), .05)
        balaustres(g, verde, y, 1.0, .15)
        alto = prox-(.25 if prox == G2 else 0)
        for u in (u0+.06, .34*W, .66*W, u1-.06):
            f.box(verde, u-.06, u+.06, y, y+1.1, F-.13, F-.01, b.near, True)
            x, z, h = f.at(u, 0, F-.07)
            b.near.post(verde, (x, z), (x, z), h+y+1.1, h+y+1.45, .045, .075, 8)
            b.near.post(verde, (x, z), (x, z), h+y+1.45, h+alto-.85, .075, .05, 8)
            f.box(verde, u-.06, u+.06, alto-.85, alto, F-.13, F-.01, b.near, True)
            for s in (-1, 1):
                if u0 < u+s*.3 < u1:
                    cinta(f, verde, [(u+s*.06, alto-.6), (u+s*.12, alto-.32), (u+s*.3, alto-.18), (u+s*.46, alto-.06)], .05, F-.07)
    f.box(verde, u0, u1, techo-.2, techo+.02, F-.12, F, b.near, True)
    for u in (u0+.15, .34*W, .66*W, u1-.15):
        f.perfil(verde, u-.03, u+.03, [(0, G1-1.15), (0, G1-.98), (.35, G1-.86), (1.05, G1-.3), (1.2, G1-.3), (.45, G1-.99)])
        f.box(verde, u-.035, u+.035, G1-1.25, G1-.3, 0, .05, b.near)
        f.fleje(verde, u, [(.03, G1-.4), (.25, G1-.45), (.38, G1-.62), (.3, G1-.78), (.16, G1-.7)], .04)
    for u in (.34*W+.05, .66*W-.05):
        f.lantern(u, 3.1)
    for u in (1.2, 5.1, 9.3):
        maceta(f, u, G1, F-.3)
    # Rear eave high enough for the steep gable of the photo: ridge about 6.5 m behind the street.
    at, fuera = b.edges[2], 1.72
    TRAS = ALERO-PEND*3
    b.tope[0] = b.tope[1] = 99
    b.vistos.update((0, 1))
    h = b.cubierta(TEJA, b.shape, [(f, ALERO, PEND, fuera), (at, TRAS, PEND, .4)], pared=TRAS-.1, gable=ocre, soffit=hx('7c4438'), fascia=verde, cap=hx('8f4a33'))
    feston(f, tono(verde, 1.12), -.0, W, ALERO-PEND*fuera-.08, fuera-.03, .2, .25)
    # North gable over the plaza house: two small square windows and a lamp, as seen from the square.
    BASE = TRAS-.1
    for i in (0, 1):
        g = b.cara(i)
        g.patio, L = False, g.width
        g.cerrar(ocre, BASE)
        cima = [(u, h(*g.at(u, 0, -.01)[:2])-.03) for u in reparto(0, L, .25)]
        liso = Polygon([(0, BASE), (L, BASE), *cima[::-1]]).buffer(0)
        vent = ((L-4.1, .72, 13.55, 14.4), (L-7.7, .66, 13.6, 14.35)) if i == 0 else ()
        for c, w, y0, y1 in vent:
            a, e = c-w/2, c+w/2
            liso = liso.difference(Polygon([(a, y0), (e, y0), (e, y1), (a, y1)]))
            g.recess(tono(ocre, .92), a, e, y0, y1, -.3, 0, b.core)
            g.quad(DARK, a, e, y0, y1, -.3, b.core)
            for p, q, v0, v1 in ((a, e, y0, y0+.05), (a, e, y1-.05, y1), (a, a+.05, y0, y1), (e-.05, e, y0, y1), (c-.02, c+.02, y0, y1)):
                g.box(hx('5d584c'), p, q, v0, v1, -.3, -.25, b.near, True)
            g.mancha(c, y0, .7, .4, hx('c9b07c'), .012, .5, ocre)
        g.lamina(ocre, liso, 0, b.core)
        if i == 0:
            u = L-4.2
            g.box(('Metal', '6b6a62'), u-.05, u+.05, 12.55, 12.75, 0, .05, b.near)
            g.box(('Metal', '6b6a62'), u-.015, u+.015, 12.68, 12.71, 0, .28, b.near, True)
            g.box(('Metal', 'b9bbb8'), u-.1, u+.1, 12.58, 12.68, .12, .32, b.near, True)
        g.nube(hx('e1c893'), .2, L-.2, 9.6, 13.2, 1, (.2, .5), .006, 1, 1.2, 70+i, cubre=.3)
    for i in (3, 4):
        g = b.cara(i)
        g.patio = False
        g.ventana(g.width*.6, .6, 9.2, 9.8, 1, 1, perfil=hx('5d584c'), hueco=.14)
        g.cerrar(hx('e2ca99'), BASE)
        g.mancha(g.width*.3, BASE-.1, 1.4, .6, hx('c9b58a'))
    a = b.cara(2)
    for j, y in enumerate((.2, G1-.3, G2-.3)):
        for k in range(3):
            u = (k+.5)*a.width/3
            if j == 0 and k == 1:
                a.puerta(u, 1, 2.3, hoja=verde, estilo='glazed')
            else:
                a.ventana(u, 1.0 if k != 1 else .6, y+.95, y+2.2, 2, 2, hx('efe3c6'), .08, .03, perfil=verde, hueco=.16)
    a.cerrar(crema, BASE)
    a.cooler(.5, 7.4)
    a.cooler(a.width-1.5, 3.4)
    b.tope[0] = b.tope[1] = BASE
    b.cuerpo(BASE)
    b.chimenea(f, 7.6, 6.4, ALERO+1.9, .7, .5, hx('e0c894'))


def casa_ancon():
    """w1274701162: long timber balcony with a solid fascia under a lean-to."""
    muro = hx('a4553a')
    b = Casa('w1274701162', 'Casa Ancon', 7.6, muro, (7, .5))
    f, W = b.cara(7), b.edges[7].width
    verde, pardo = hx('23483f'), hx('54362a')
    for k, t in enumerate((.14, .38, .62, .86)):
        f.puerta(t*W, 1.25, 2.95, hoja=pardo if k != 2 else hx('634234'), estilo='panel', transom=.5, marco=hx('bd7355'), mw=.13, mt=.04, hueco=.32, abierta=1 if k == 2 else None)
        f.puerta(t*W, 1.1, 6.7, y0=4.25, hoja=hx('2f5a4d'), estilo='louvre', marco=hx('bd7355'), mw=.1, mt=.03, abierta=0 if k == 1 else None)
    f.cerrar(muro, 7.5)
    f.zocalo(hx('7d4332'), .5, grueso=.025)
    F, u0, u1 = 1.2, .08, W-.08
    plan = b.zona(f, (u0, 0), (u1, 0), (u1, F), (u0, F))
    b.prisma(b.muro, hx('4a4337'), plan, 4.08, 4.2, hx('6d5a45'))
    f.box(verde, u0, u1, 3.72, 4.22, F-.02, F+.05, b.muro, True)
    for s in (u0, u1-.05):
        f.box(verde, s, s+.05, 3.72, 4.22, 0, F, b.near, True)
    for u in reparto(u0+.4, u1-.4, .42):
        f.box(tono(verde, .75), u-.008, u+.008, 3.74, 4.2, F+.05, F+.06, b.near)
    f.box(tono(verde, 1.15), u0-.02, u1+.02, 4.18, 4.26, F-.04, F+.1, b.near, True)
    for u in reparto(u0+.25, u1-.25, 1.45):
        f.perfil(tono(verde, .85), u-.05, u+.05, [(0, 4.08), (0, 3.4), (.1, 3.4), (F*.85, 3.95), (F*.85, 4.08)])
    g = b.borde(plan, .05)
    barras(g, verde, 4.2, .98, .15, grueso=.03)
    g.box(verde, 0, g.width, 5.14, 5.2, -.05, .05, b.near, True)
    for u in reparto(u0+.06, u1-.06, 2.9):
        f.box(verde, u-.055, u+.055, 4.2, 7.0, F-.12, F-.01, b.near, True)
        for s in (-1, 1):
            if u0 < u+s*.3 < u1:
                cinta(f, verde, [(u+s*.05, 6.35), (u+s*.45, 6.85)], .06, F-.06)
    f.box(verde, u0, u1, 6.86, 7.02, F-.12, F, b.near, True)
    for u in (1.1, 2.3, 4.6, 6.0, 7.9, 9.4, 10.6):
        maceta(f, u, 4.2, F-.3, alto=rng.uniform(.4, .7))
    f.plants(u0+.2, u1-.2, 4.35, F+.04, rng, drop=.55, density=5)
    for u in (.26*W, .74*W):
        f.lantern(u, 2.8)
    fr = b.ala(f, -1, W+1, -1, 9.0)
    at = virtual(b, f, 'atras', 0, W, 0, 9.0)
    b.cubierta(('Ground', '7a4a3a', 'teja'), fr, [(f, 7.58, .36, 1.45), (at, 6.9, .36, .3)], pared=6.8, soffit=hx('3d6a5c'), fascia=verde, gable=hx('d4c7ae'))
    canes(f, .15, W-.15, 7.5, .36, 1.4, hx('2b5448'), .75)
    patio = hx('d4c7ae')
    for i in (2, 3, 4, 5):
        g = b.cara(i)
        k = max(1, int(g.width//2.6))
        for j in range(k):
            u = (j+.5)*g.width/k
            if j % 2 == 0:
                g.puerta(u, 1.0, 2.4, hoja=pardo, estilo='panel')
            else:
                g.ventana(u, 1.0, 1.0, 2.3, 2, 2, perfil=verde, reja=IRON)
            g.ventana(u, .95, 4.6, 5.9, 2, 2, perfil=verde)
        g.cerrar(patio, 6.5)
        g.zocalo(muro, .6)
        g.mancha(.7, 6.45, 1.3, .3, hx('b8ab92'), pared=patio)
        if i == 4:
            g.gallery(.1, g.width-.1, 3.7, .9, verde, hx('5d4a38'), .95, .16, 2.7, None, 2.5, brackets=2.7)
    atras = b.shape.difference(fr)
    b.cuerpo(6.8, fr, color=patio)
    b.cuerpo(6.5, atras, color=patio)
    sur = virtual(b, f, 'derecha', 0, W, 9.0, 24)
    b.cubierta(('Ground', '8b8f8a', 'zinc'), atras, [(sur, 6.5, .2, .45)], pared=6.5, gable=patio, ajuste=.35)
    b.chimenea(f, 2.4, 5.6, 9.0, .8, .5, hx('c9bba0'))


def casa_catedral():
    """w1272613852: restored white house, arches on both floors, deep timber eave."""
    blanco, puerta = hx('f0eeea'), hx('7b4630')
    b = Casa('w1272613852', 'Casa Catedral', 8.0, blanco, (5, .5))
    f, W = b.cara(5), b.edges[5].width
    for k, t in enumerate((.18, .50, .82)):
        f.puerta(t*W, 1.4, 2.5, .7, hoja=tono(puerta, .9), estilo='panel', marco=hx('b9ada0'), mw=.15, mt=.05, hueco=.34, rays=5)
        f.puerta(t*W, 1.05, 6.35, .55, y0=4.3, hoja=puerta, estilo='glazed' if k != 1 else 'panel', marco=hx('fbfaf7'), mw=.1, mt=.03, fan=puerta, rays=3, abierta=0 if k == 2 else None)
    f.cerrar(blanco, 7.95)
    f.zocalo(hx('d9d4ca'), .45, grueso=.03)
    plan = b.vuelo([(5, .3, W-.45)], 1.0)
    g = balcon(b, f, plan, 4.25, hx('f3f1ec'), .15, .12, hx('e2dfd8'))
    barras(g, IRON, 4.25, 1.0, .11)
    mensulas(f, reparto(.6, W-.75, 1.55), hx('ebe8e1'), 3.98, .9, .2, 'onda')
    for u in (.34*W, .66*W):
        f.lantern(u, 2.85)
    for u in (2.9, 7.3):
        maceta(f, u, 4.25, .7)
    fr = b.ala(f, -1, W+1, -1, 11.5)
    at = virtual(b, f, 'atras', 0, W, 0, 11.5)
    sur = virtual(b, f, 'derecha', 0, W, 0, 11.5)
    teja = ('Ground', 'c9693f', 'teja')
    b.cubierta(teja, fr, [(f, 8.0, .36, 1.5), (at, 8.0, .36, .3), (sur, 8.75, .5, .0)], pared=7.95, soffit=hx('6a5140'), fascia=hx('4b3a2e'), cap=hx('b0542f'))
    canes(f, .1, W-.1, 7.92, .36, 1.46, hx('7a5a42'), .5, .08, .12)
    # South flank over the low red house: one tall window, as photographed.
    s = b.cara(4)
    u = s.width
    s.ventana(3.1, .9, 5.15, 6.55, 1, 1, hx('e3e0da'), .07, .03, vidrio=('Glass', '6a6f70'), perfil=hx('77716a'), hueco=.14)
    for k in range(4):
        s.ventana(13.2+k*3.3, .9, 4.4, 5.5, 2, 1, perfil=('Metal', 'd9dcda'), hueco=.14)
    s.cerrar(blanco, 7.95, 0, 11.5, tope=False)
    s.cerrar(hx('e9e6e0'), 6.4, 11.5, u, tope=False)
    b.tope[4] = 7.95
    s.mancha(8.2, 7.8, 1.3, .6, hx('dcd8d0'))
    for i in (1, 2, 3):
        g = b.cara(i)
        if i == 2:
            for k in range(4):
                u = (k+.5)*g.width/4
                if k in (0, 2):
                    g.puerta(u, 1.7, 2.4, hoja=('Metal', '4b5052'), estilo='glazed')
                else:
                    g.ventana(u, 1.4, 1.1, 2.4, 2, 1, perfil=('Metal', 'd9dcda'))
                g.ventana(u, 1.1, 4.3, 5.5, 2, 1, perfil=('Metal', 'd9dcda'))
            g.zocalo(hx('d9d4ca'), .45)
            g.leanto(TEJA, .2, g.width-.2, 3.45, 3.0, 0, 1.3)
            for u in (.35, 3.4, 6.85, 10.3, g.width-.35):
                g.perfil(hx('6a5140'), u-.05, u+.05, [(0, 3.3), (0, 2.45), (.1, 2.45), (.16, 2.62), (1.12, 2.86), (1.12, 2.97)])
            g.box(hx('6a5140'), .25, g.width-.25, 2.86, 2.95, 1.08, 1.17, b.near, True)
        else:
            g.ventana(g.width/2, 1.0, 1.2, 2.3, 2, 1, perfil=('Metal', 'd9dcda'))
            g.ventana(g.width/2, 1.0, 4.3, 5.4, 2, 1, perfil=('Metal', 'd9dcda'))
        g.cerrar(blanco, 6.4 if i != 1 else 7.95)
    atras = b.shape.difference(fr)
    b.cuerpo(7.95, fr)
    b.cuerpo(6.4, atras)
    b.cubierta(teja, atras, [(b.edges[2], 6.42, .3, .45), (virtual(b, s, 'frente', 12, s.width, 0, 0), 6.42, .3, .0)], pared=6.4, cap=hx('b0542f'))
    for k, d in enumerate((13.4, 16.2)):
        s.cooler(d, 4.9)


def casa_roja():
    """w1272613853: one tall storey that steps down with the street."""
    rojo, marco = hx('a53a3a'), hx('e6dcc2')
    b = Casa('w1272613853', 'Casa roja', 3.7, rojo, (5, .45))
    f, W = b.cara(5), b.edges[5].width
    ocre, pardo = hx('8a5a36'), hx('7a4a2f')
    f.puerta(.15*W, 1.0, 2.25, hoja=pardo, estilo='panel', marco=marco, mw=.14, mt=.04, alza=.18, hueco=.3, abierta=0)
    f.puerta(.42*W, 1.3, 1.95, .65, hoja=ocre, estilo='panel', marco=marco, mw=.17, mt=.05, alza=.2, hueco=.32, rays=7)
    f.puerta(.75*W, 1.2, 2.3, hoja=pardo, estilo='panel', marco=marco, mw=.16, mt=.05, alza=.36, hueco=.3, abierta=1)
    f.cerrar(rojo, 3.62)
    f.zocalo(hx('b5aa98'), .72, grueso=.03)
    f.zocalo(hx('c9bfae'), .78, .72, grueso=.045)
    f.panel(hx('eceae4'), .58*W-.42, .58*W+.42, 1.35, 2.15, 0, .05, hx('b9b4aa'))
    for t in (.285, .655):
        f.lantern(t*W, 2.5)
    for u, t in ((2.9, .5), (6.1, .4), (9.9, .6)):
        f.mancha(u, 3.55, t, .5, hx('8f3033'))
    teja = ('Ground', 'a3503c', 'teja')
    fr = b.ala(f, -1, W+1, -1, 7.6)
    at = virtual(b, f, 'atras', 0, W, 0, 7.6)
    b.cubierta(teja, fr, [(f, 3.68, .38, .55), (at, 3.68, .38, .35)], pared=3.6, fascia=hx('eceae4'), soffit=hx('cfc9bd'), gable=hx('b9a795'), grueso=.14)
    # Patio behind the front wing, with two sheet-roofed ranges on its sides.
    yeso, N = hx('cbb9a4'), 26
    lar = b.shape.difference(fr)
    norte = lar.intersection(b.zona(f, (-1, -7), (4.0, -7), (4.0, -40), (-1, -40)))
    fondo = lar.difference(norte).intersection(b.zona(f, (-9, -19.5), (20, -19.5), (20, -40), (-9, -40)))
    norte, fondo = (max(polygons(g), key=lambda q: q.area) for g in (norte, fondo))
    b.cuerpo(3.6, fr, color=yeso)
    b.cuerpo(3.2, norte, color=yeso)
    b.cuerpo(3.2, fondo, color=yeso)
    d = virtual(b, f, 'derecha', 0, 4.0, 7.6, 27)
    e = virtual(b, f, 'frente', 4.0, W, 19.5, 27)
    b.cubierta(('Ground', '8d8f8a', 'zinc'), norte, [(d, 2.95, .18, .5)], pared=2.9, gable=yeso)
    b.cubierta(('Ground', '8a5d4c', 'zinc'), fondo, [(e, 2.95, .18, .5)], pared=2.9, gable=yeso)
    for g, us in ((d, (1.6, 4.4, 7.4, 10.3)), (e, (1.4, 3.8, 6.0))):
        for k, u in enumerate(us):
            y = -.15
            if k % 2 == 0:
                g.box(hx('6f7f70'), u-.5, u+.5, y, 2.15, .0, .04, b.near)
                g.box(hx('8f9c8c'), u-.38, u-.04, y+.2, 2.0, .04, .06, b.near)
                g.box(hx('8f9c8c'), u+.04, u+.38, y+.2, 2.0, .04, .06, b.near)
            else:
                g.box(hx('e4ddcf'), u-.62, u+.62, .85, 2.15, 0, .05, b.near)
                g.quad(DARK, u-.52, u+.52, .95, 2.05, .06, b.near)
                g.box(WHITE, u-.02, u+.02, .95, 2.05, .05, .08, b.near)
    # Garden wall closing the patio on the two party lines.
    for g in (b.edges[3], b.edges[4]):
        g.box(hx('b9a795'), 0 if g is b.edges[3] else 7.3, g.width, b.base, 2.9, -.2, 0, b.core, True)
    x, z, h = f.at(7.6, 0, -13.5)
    b.prisma(b.muro, hx('9a8f80'), b.zona(f, (4.0, -7.6), (W, -7.6), (W, -19.5), (4.0, -19.5)).intersection(b.shape), b.base, -.3)
    b.near.post(hx('a05a3c'), (x, z), (x, z), h-.3, h+.35, .5, .55, 10)
    for k in range(26):
        t, r, a = rng.uniform(0, 2*pi), rng.uniform(.3, 1.25), rng.uniform(1.0, 2.4)
        p = (x+cos(t)*r, z+sin(t)*r)
        b.near.face(hx(rng.choice(('4d7a33', '3c6230', '6b9440')), 'plain'), (x, z, h+.9), (p[0]-sin(t)*.28, p[1]+cos(t)*.28, h+a), (x+cos(t)*(r+.5), z+sin(t)*(r+.5), h+a-.25), (p[0]+sin(t)*.28, p[1]-cos(t)*.28, h+a))
    b.near.post(hx('6b5a45'), (x, z), (x, z), h+.3, h+1.3, .05, .04, 6)
    b.tanque(f, 8.2, 22.5, 4.2, .5, 1.0)


# Avenida A ------------------------------------------------------------------------
def casa_007():
    """w301268657: rough stone base, yellow ashlar, balcony and eave round the corner."""
    amarillo, blanco = hx('e9deab'), hx('e9e6da')
    b = Casa('w301268657', 'Casa 007', 8.85, amarillo, (1, .1), quita=((-1598.98, 2041.88),), sink=.8)
    s, o = b.cara(1), b.cara(2)
    assert 10 < s.width < 11.5 and 14 < o.width < 15.5
    junta, piedra, marron = hx('cbbf8c'), hx('77716b'), hx('241f1c')
    # Levels over the low corner. The base halves towards the upper end of the lane.
    BAJA, TAL, LOSA, ALERO = 1.78, 2.12, 5.72, 8.85
    def balconera(f, t, hood=None):
        a, c, y = f.puerta(t*f.width, 1.4, 4.85, y0=TAL+.02, hoja=marron, estilo='glazed', transom=.5, marco=blanco, mw=.19, mt=.06, hood='flat', luz=('Glass', '2a3336'), hueco=.22)
        f.box(IRON, a, c, TAL+.85, TAL+.9, -.1, -.06, b.near, True)
        # Diamond mesh cut to the clear opening.
        for k in range(-3, 10):
            t0, t1 = max(0, -k/3), min(1, (c-a-.02-k*.14)/.42)
            if t1-t0 > .05:
                for lado in (1, -1):
                    x0 = a+.01 if lado > 0 else c-.01
                    cinta(f, ('Metal', '33383a'), [(x0+lado*(k*.14+.42*t), TAL+.05+.8*t) for t in (t0, t1)], .012, -.07)
        f.box(blanco, a-.3, c+.3, 5.06, 5.16, 0, .13, b.near)
    for t in (.21, .50, .78):
        balconera(s, t)
    for t in (.33, .55, .80):
        balconera(o, t)
    a, c, y = s.puerta(.50*s.width, 1.9, BAJA-.03, hoja=hx('332a24'), estilo='plank', abierta=None, hueco=.3)
    m = (a+c)/2
    s.box(HUECO, m+.02, c-.05, y+.05, BAJA-.1, -.3, -.2, b.near)
    for k in range(3):
        for lado in (1, -1):
            cinta(s, IRON, [(m+.48+lado*p*.8, y+.1+k*.55+q*.53) for p, q in ESE], .025, -.19)
    for u in (m+.06, m+.47, c-.1):
        s.box(IRON, u, u+.025, y+.05, BAJA-.1, -.2, -.17, b.near)
    for f, ts in ((s, (.21, .78)), (o, (.33, .55, .80))):
        for t in ts:
            u = t*f.width
            y1 = 1.5
            f.abrir(u-.18, u+.18, y1-.72, y1, 0, .03)
            f.quad(NEGRO, u-.18, u+.18, y1-.72, y1, -.22)
    # Entrance on the lane, in rough voussoirs, with a low window over it.
    u = .10*o.width
    a, c, y = o.puerta(u, 1.15, o.pie(u-.5, u+.5)+2.45, hoja=hx('2c2521'), estilo='panel', hueco=.34)
    alto, puerta = y+2.4, (a, c, y)
    # One set of stones: four courses a side over the dark base, then the five of the lintel.
    cal, h = hx('dcd6bd'), (alto-BAJA-.02)/4
    for k in range(4):
        for lado in (1, -1):
            w0 = (.34, .22)[(k+(lado > 0)) % 2]
            p, q = (a-w0, a) if lado > 0 else (c, c+w0)
            o.box(tono(cal, rng.uniform(.9, 1.02)), p, q, BAJA+.02+k*h, BAJA+.005+(k+1)*h, -.01, .035+.01*(k % 2), b.near)
    for k in range(5):
        p = a-.34+k*(c-a+.68)/5
        o.box(tono(cal, .88+.04*(k*3 % 4)), p+.008, p+(c-a+.68)/5-.008, alto, alto+.46-.04*(k % 2), -.01, .065 if k == 2 else .045, b.near)
    o.ventana(u, 1.05, 4.2, 4.58, 3, 1, blanco, .13, .05, perfil=marron, hood='flat')
    for f, ts in ((s, (.21, .50, .78)), (o, (.10, .33, .55, .80))):
        for k, t in enumerate(ts):
            f.puerta(t*f.width, 1.05, LOSA+2.3, y0=LOSA+.05, hoja=hx('3a322c'), estilo='glazed' if k % 2 else 'panel', transom=.4, marco=blanco, mw=.12, mt=.04)
    for f in (s, o):
        W = f.width
        # Stone-coloured reveals below the band, yellow above. The lane door crosses both.
        corte = .2*W if f is o else 0
        if corte:
            # The dark base meets the door on both sides. Its reveal is stone all the way up.
            p, q, v = puerta
            oscuro, sp = tono(piedra, .8), v+2.45
            for a0, a1 in ((0, p), (q, corte)):
                f.quad(oscuro, a0, a1, b.base, BAJA)
                f.quad(amarillo, a0, a1, BAJA, sp)
            f.quad(oscuro, p, q, b.base, v)
            hueco = [t for t in f.vanos if t[1] < corte and 4 < t[2] < 5]
            f.wall(amarillo, 0, corte, sp, LOSA, [t[:4] for t in hueco], 0, .22)
            for (s0, v0), (s1, v1), tinte in (((p, v), (p, BAJA), oscuro), ((p, BAJA), (p, sp), cal), ((p, sp), (q, sp), cal), ((q, sp), (q, BAJA), cal), ((q, BAJA), (q, v), oscuro)):
                f.part.face(tono(tinte, .94), f.at(s0, v0, 0), f.at(s1, v1, 0), f.at(s1, v1, -.34), f.at(s0, v0, -.34))
        f.cerrar(piedra, TAL, corte, W, tope=False)
        f.cerrar(amarillo, LOSA, corte, W, y0=TAL, tope=False)
        f.cerrar(amarillo, ALERO-.05, y0=LOSA)
        # Rough blocks with a smooth margin, one by one.
        filas = 6
        paso = (BAJA-(-.75))/filas
        for j in range(filas):
            y0, y1 = -.75+j*paso, -.75+(j+1)*paso
            for p, q in f.libres(0, W, y0, y1, .02):
                x = p-(.48 if j % 2 else 0)
                while x < q-.04:
                    a, c = max(p, x), min(q, x+.96)
                    if c-a > .12:
                        f.box(piedra, a+.012, c-.012, y0+.012, y1-.012, -.01, .03, b.near)
                        if c-a > .3:
                            f.box(tono(piedra, rng.uniform(.84, 1.02)), a+.06, c-.06, y0+.06, y1-.06, .02, .05+rng.uniform(0, .02), b.near)
                    x += .96
        f.zocalo(tono(piedra, .8), BAJA)
        for p, q in f.libres(corte, W, BAJA, TAL-.06):
            f.box(hx('dcd8cb'), p, q, BAJA, TAL, -.01, .07, b.muro)
            for k in range(int((q-p)/.3)):
                f.box(tono(hx('dcd8cb'), rng.uniform(.9, 1.04)), p+k*.3+.02, p+k*.3+.28, BAJA+.05, TAL-.05, .06, .085+rng.uniform(0, .02), b.near)
        f.juntas(junta, TAL, LOSA-.25, .42, .88)
        f.juntas(junta, LOSA+.05, ALERO-.3, .42, .88)
        for k in range(8):
            w0, v = (.56 if k % 2 else .36), TAL+.03+k*.41
            if v+.38 < LOSA-.25:
                for a, c in ((0, w0), (W-w0, W)):
                    if not (f is o and a == 0):
                        f.box(tono(blanco, rng.uniform(.9, 1.0)), a, c, v, v+.37, -.01, .055+.015*(k % 2), b.near)
    tramos = [(1, 0, s.width-.06), (2, .06, o.width)]
    plan = b.vuelo(tramos, 1.2)
    g = balcon(b, s, plan, LOSA, hx('d8d4c6'), .15, .08)
    pasamanos(g, IRON, LOSA, .98)
    g.box(IRON, 0, g.width, LOSA+.5, LOSA+.53, -.012, .012, b.near, True)
    n = round(g.width/1.2)
    for k in range(n+1):
        u = min(g.width-.05, k*g.width/n)
        g.box(IRON, u, u+.04, LOSA, LOSA+1, -.02, .02, b.near, True)
        if k < n:
            p, q = u+.16, u+g.width/n-.12
            g.box(hx('e6e4dc'), p, q, LOSA+.12, LOSA+.88, -.008, .008, b.near, True)
            for i in range(5):
                for j in range(3):
                    x, v = p+.1+(q-p-.2)*i/4, LOSA+.24+.25*j
                    g.quad(HUECO, x-.02, x+.02, v-.02, v+.02, .014, b.near)
    mensulas(s, reparto(.5, s.width-.4, 1.2), hx('cfcaba'), LOSA-.23, 1.0, .16, 'recta')
    mensulas(o, reparto(.5, o.width-.5, 1.2), hx('cfcaba'), LOSA-.23, 1.0, .16, 'recta')
    # Tall lattice iron at both ends of the balcony.
    for f, u in ((o, .1), (s, s.width-.1)):
        for d in (.05, .42, .8, 1.14):
            f.box(IRON, u-.015, u+.015, LOSA, LOSA+2.4, d, d+.03, b.near, True)
        for k in range(7):
            for p, q in (((.05, LOSA+k*.34), (1.16, LOSA+.34+k*.34)), ((.05, LOSA+.34+k*.34), (1.16, LOSA+k*.34))):
                f.fleje(IRON, u, [p, q], .025)
    dark = ('Ground', '6b4a3d', 'teja')
    nor, este = b.edges[3], b.edges[0]
    b.cubierta(dark, b.shape, [(s, ALERO, .36, 1.5), (o, ALERO, .36, 1.5), (nor, ALERO, .36, .1), (este, ALERO, .36, 0)], pared=ALERO-.05, soffit=hx('c9c2ad'), fascia=hx('5a4535'))
    canes(s, .1, s.width-.1, ALERO-.1, .36, 1.44, hx('6a5340'), .62)
    canes(o, .1, o.width-.1, ALERO-.1, .36, 1.44, hx('6a5340'), .62)
    for f, us in ((s, (.9, 6.1)), (o, (3.4, 10.2))):
        for u in us:
            f.mancha(u, BAJA-.1, 1.0, .5, hx('3f3b37'), .09, .4, piedra)
    placa(s, .95, 2.6, .45, .32, hx('e3e0d6'), .1)
    placa(o, o.width-1.0, 3.1, .36, 1.1, hx('7a3a30'), .1)
    gr = b.cara(3)
    gr.ventana(gr.width*.35, .7, 6.2, 7.2, 1, 2, blanco, .08, .03)
    gr.ventana(gr.width*.7, .7, 6.2, 7.2, 1, 2, blanco, .08, .03)
    gr.cerrar(amarillo, ALERO-.05)
    gr.mancha(4, 8.7, 1.8, .7, hx('d0c594'))
    b.cuerpo(ALERO-.05)


def casa_balaustradas():
    """w301268756: yellow shops below two long white balustrades."""
    am, bl = hx('e9c56c'), hx('ece9e0')
    b = Casa('w301268756', 'Casa de las balaustradas', 11.5, am, (1, .95))
    f, W = b.cara(1), b.edges[1].width
    def local(t, w, alto, hoja, estilo='panel', abierta=None, capitel=False, caja=True):
        a, c = t*W-w/2, t*W+w/2
        f.puerta(t*W, w, alto, hoja=hoja, estilo=estilo, marco=bl, mw=.2, mt=.07, abierta=abierta, hueco=.34)
        if caja:
            f.box(bl, a-.24, c+.24, alto+.18, alto+.5, 0, .14, b.near)
            f.box(tono(bl, .9), a-.3, c+.3, alto+.5, alto+.58, 0, .2, b.near)
        if capitel:
            for u in (a-.2, c):
                f.box(bl, u-.04, u+.24, alto-.1, alto+.04, 0, .12, b.near)
        return a, c
    a, c = .11*W-.95, .11*W+.95
    y = f.pie(a, c, .04)
    f.abrir(a, c, y, 3.0, 0, .2)
    f.shutter(a, c, y+1.5, 3.0, 0, .22, ('Metal', '3f6fa0'))
    f.quad(HUECO, a, c, y, y+1.5, -.4)
    f.casing(bl, a, c, y-.3, 3.0, 0, .2, .07, sill=False)
    f.box(bl, a-.22, c+.22, 3.18, 3.5, 0, .3, b.near)
    f.box(hx('6e5b45'), a+.1, a+.9, y, y+.9, -.38, -.1, b.near, True)
    for k in range(6):
        f.box(hx(rng.choice(('c9503c', 'd9a53c', '3f7f8c', 'e8dfc4'))), a+.15+k*.28, a+.35+k*.28, y+.95, y+1.3, -.39, -.3, b.near)
    a, c = local(.30, 1.5, 3.0, hx('6d4a30'), abierta=1)
    f.panel(hx('d8c7ae'), a-.1, c+.1, 2.97, 3.5, .07, .08, hx('8a6a48'))
    a, c, y = f.puerta(.48*W, 1.4, 2.45, .7, hoja=hx('241f1d'), estilo='glazed', marco=bl, mw=.17, mt=.07, hueco=.34, rays=9)
    f.grille(a+.03, c-.03, y+.03, 2.42, -.26, .06, IRON, .11)
    # Wide white frame with a narrower door and yellow infill.
    a, c = .67*W-1.3, .67*W+1.3
    y = f.pie(a, c, .04)
    f.abrir(a, c, y, 2.7, 0, .2)
    f.casing(bl, a, c, y-.3, 2.7, 0, .2, .07, sill=False)
    f.wall(am, a, c, y-.02, 2.7, [(.67*W-.55, .67*W+.55, y, 2.5)], -.08, .2)
    f.door(.67*W-.55, .67*W+.55, y, 2.5, -.08, .2, hx('7a3428'), 2, 'panel')
    f.box(hx('8b877f'), .67*W-.65, .67*W+.65, y-.35, y, -.3, .05, b.near)
    f.zocalo(hx('dedacf'), .0)
    f.panel(hx('2f6b46'), .67*W-.55, .67*W+.55, 2.96, 3.68, .0, .06, hx('24543a'))
    a, c = local(.89, 1.45, 2.5, hx('5d3f2b'), 'panel', 0, True, False)
    f.panel(hx('5b3d29'), a-.05, c+.05, 2.22, 2.68, -.02, .12, hx('3f2a1d'))
    f.box(bl, a-.2, c+.2, 2.74, 2.84, 0, .13, b.near)
    for k in range(5):
        disco(f, a+.2+k*.27, 2.02-.1*(k % 2), .1, hx(('e8dcb8', 'd2b98a')[k % 2]), hx('3b2a20'), .05, 10)
    # First floor arches with keystones, second floor square doors.
    for k, t in enumerate((.10, .30, .48, .68, .89)):
        f.puerta(t*W, 1.35, 6.45, .67, y0=4.35, hoja=hx('eeebe2') if k % 2 == 0 else hx('5a4636'), estilo='glazed', marco=bl, mw=.17, mt=.06, clave=True, fan=hx('eeebe2'), rays=5, abierta=1 if k == 3 else None)
        f.puerta(t*W, 1.25, 10.45, y0=8.05, hoja=hx('eeebe2') if k != 2 else hx('5a4636'), estilo='louvre' if k % 2 else 'glazed', transom=.4, marco=bl, mw=.14, mt=.05)
    f.cerrar(am, 11.45)
    f.juntas(hx('b8974c'), .95, 4.15, .45, 0)
    f.juntas(hx('cfab58'), 4.5, 7.8, .47, 0)
    f.juntas(hx('cfab58'), 8.2, 11.2, .47, 0)
    for p, q in f.libres(0, W, b.base, .8):
        f.box(hx('dedacf'), p, q, b.base, .86, -.01, .05, b.muro)
    f.velo(.05, W-.05, min(f.acera(.1), f.acera(W-.1)), .5, hx('a9a497'), .057, .45, bl, sube=True)
    f.zocalo(bl, .93, .85, grueso=.08)
    for k in range(24):
        w0 = .42 if k % 2 else .27
        v = 1.02+k*.42
        if v+.4 < 11.3 and not 3.95 < v < 4.35 and not 7.6 < v < 8.05:
            for p, q in ((.01, w0), (W-w0, W-.01)):
                f.box(tono(bl, rng.uniform(.92, 1.0)), p, q, v, v+.39, -.01, .05, b.near)
    for y in (4.3, 8.0):
        plan = b.zona(f, (.04, 0), (W-.04, 0), (W-.04, 1.3), (.04, 1.3))
        b.prisma(b.muro, hx('d5d1c6') if y > 5 else hx('b9b5a4'), plan, y-.16, y, hx('a9a496'))
        b.prisma(b.muro, hx('c6c1b2'), b.zona(f, (.1, 0), (W-.1, 0), (W-.1, 1.2), (.1, 1.2)), y-.26, y-.16)
        for u in reparto(.25, W-.25, 1.8):
            f.perfil(hx('c9c4b6'), u-.1, u+.1, [(0, y-.26), (0, y-.5), (1.0, y-.38), (1.12, y-.26)])
        balaustrada(f, bl, .06, W-.06, y, .95, 1.27, .2, .26, 3.6)
        for u in reparto(.06, W-.34, 3.57):
            f.box(tono(bl, .94), u+.05, u+.23, y+.24, y+.74, 1.27, 1.295, b.near)
            disco(f, u+.14, y+.49, .07, bl, None, 1.33, 8)
        for u0 in (.06, W-.24):
            f.box(bl, u0, u0+.18, y, y+.12, 0, 1.1, b.near, True)
            f.box(bl, u0-.0, u0+.18, y+.82, y+.95, 0, 1.1, b.near, True)
            for k in range(4):
                f.box(bl, u0+.05, u0+.13, y+.12, y+.82, .15+k*.25, .23+k*.25, b.near, True)
    # Black growth on the first slab: dense by the joints and ends, with a few short drips.
    for k, (u, w0, h0, m) in enumerate(((.5, .45, .15, 16), (3.3, .9, .12, 18), (4.6, .3, .07, 5), (7.3, .7, .16, 18), (10.2, .45, .08, 7), (11.3, .85, .15, 20), (14.6, .6, .1, 10), (17.3, .6, .16, 20))):
        lo, hi = max(.05, u-w0), min(W-.05, u+w0)
        for j, (tinte, parte) in enumerate((('9c9888', .74), ('7d7a6a', .5), ('5a584b', .22))):
            f.nube(hx(tinte), lo, hi, 4.3-h0, 4.3, m, (.04, .12), 1.303+.003*j, 1.7, .8, 600+k, libre=False, cubre=parte)
        f.nube(hx('77745f'), lo, hi, 4.05, 4.14, m//2, (.03, .1), 1.204, 1.5, .8, 640+k, libre=False, cubre=.35)
        for j in range(2+k % 2):
            x = rng.uniform(lo+.05, hi-.05)
            f.near.face(hx('55534a'), *[f.at(x+a, v, 1.311) for a, v in ((.02, 4.29), (-.02, 4.29), (-.007, 4.15), (.007, 4.15))])
    for u in (1.4, 4.9, 10.2, 13.6, 16.3):
        f.mancha(u, 4.0, .6, .5, hx('c7a65a'))
    # Fixed iron and lamps.
    u = .19*W
    f.box(IRON, u-.05, u+.05, 2.2, 3.0, .0, .09, b.near, True)
    f.box(IRON, u-.22, u+.22, 2.6, 2.72, .0, .09, b.near, True)
    for r in (.3, .22, .15):
        cinta(f, IRON, [(.39*W+r*cos(2*pi*i/12), 2.35-r*.5+r*sin(2*pi*i/12)*1.1) for i in range(13)], .03, .05)
    f.lantern(.79*W, 2.45)
    for u in (.41*W, .985*W):
        placa(f, u, 1.9, .24, .32, hx('c4bda9'), .05)
    este, oeste, nor = b.edges[0], b.edges[2], b.edges[3]
    b.cubierta(('Ground', '8f4d37', 'teja'), b.shape, [(f, 11.55, .36, 1.6), (nor, 11.55, .36, .1)], pared=11.45, soffit=hx('cfc6b2'), fascia=hx('4e3d30'), gable=hx('e0bd68'))
    canes(f, .15, W-.15, 11.46, .36, 1.54, hx('a5673c'), .8, .1, .14)
    g = b.cara(3)
    for y in (4.5, 8.2):
        for k in range(5):
            g.ventana((k+.5)*W/5, .9 if k % 2 == 0 else .55, y+.7, y+1.9, 2, 1, bl, .08, .03, perfil=('Metal', 'd9dcda'))
    g.cerrar(hx('e2bf6b'), 11.45)
    for u in (1.2, 5.6, 9.4, 14.6):
        g.mancha(u, 11.3, rng.uniform(1.2, 3), .6, hx('c9a95c'))
    for u, y in ((3.1, 6.0), (10.1, 9.5), (13.7, 6.1)):
        g.cooler(u, y)
    w = b.cara(2)
    w.cerrar(am, 11.45)
    b.cuerpo(11.45, lados={0: hx('e2bf6b')})
    b.tanque(f, 14.5, 12.4, 12.0, .5, 1.1)


def casa_art_deco():
    """r22788850: peach render, stepped stair tower and balconies with faceted ends."""
    dur, bl, sal, terra = hx('e6c6a0'), hx('f1efe9'), hx('d98a6a'), hx('c98d73')
    b = Casa('r22788850', 'Casa Art Deco', 11.8, dur, (3, .5))
    f, W = b.cara(3), b.edges[3].width
    T0, T1, TC = .24*W, .37*W, .305*W
    for c in (.13*W, .54*W):
        a, e = f.ventana(c, 1.5, 1.0, 3.05, 4, 1, bl, .1, .04, hueco=.24, perfil=bl, bar=.07)
        f.box(bl, a, e, 2.42, 2.5, -.24, -.16, b.near)
    for c, w in ((.66*W, 1.05), (.80*W, 1.45)):
        a, e = c-w/2, c+w/2
        y = f.pie(a, e)
        f.abrir(a, e, y, 2.95, 0, .13)
        f.vidriera(a, e, y, 2.95, 0, .24, bl)
        f.casing(bl, a, e, min(f.acera(a), f.acera(e))-.1, 2.95, 0, .13, .05, sill=False)
        f.box(hx('8b877f'), a-.04, e+.04, min(f.acera(a), f.acera(e))-.15, y+.008, -.24, .04, b.near)
        f.box(bl, a-.13, e+.13, 3.08, 3.45, 0, .05, b.near)
        f.box(tono(bl, .93), a+.02, e-.02, 3.14, 3.39, .05, .07, b.near)
    for y, rama in ((4.65, 1), (8.35, 2)):
        for c in (.13*W, .54*W, .66*W, .80*W):
            a, e, _ = f.puerta(c, 1.2, y+2.55, y0=y+.03, hoja=bl, estilo='glazed', transom=.5, marco=bl, mw=.12, mt=.05, hueco=.22)
            for k, (w0, h0) in enumerate(((.78, .12), (.5, .12), (.24, .1))):
                f.box(tono(bl, .97), c-w0, c+w0, y+2.66+sum((.12, .12)[:k]), y+2.66+sum((.12, .12)[:k])+h0, 0, .09-.02*k, b.near)
    f.cerrar(dur, 11.75)
    # Stair tower: real projecting body with stepped shoulders.
    D = .25
    ye = f.pie(TC-.5, TC+.5, .05)
    v1, v2 = (TC-.5, TC+.5, 5.0, 7.05), (TC-.5, TC+.5, 8.35, 9.9)
    f.wall(dur, T0, T1, b.base, 12.55, [(TC-.52, TC+.52, ye, 2.75), v1, v2, (TC-.34, TC+.34, 9.9, 10.5), (TC-.18, TC+.18, 10.5, 11.0)], D, .2)
    f.vidriera(TC-.52, TC+.52, ye, 2.75, D, .2, bl, 4)
    f.box(hx('8b877f'), TC-.9, TC+.9, ye-.4, ye, D-.2, D+.06, b.near)
    b.core.face(dur, f.at(T1, 0, .0), f.at(T0, 0, .0), f.at(T0, 12.5, 0), f.at(T1, 12.5, 0))
    for u, lado in ((T0, 1), (T1, -1)):
        pts = [f.at(u, b.base, -.4), f.at(u, b.base, D), f.at(u, 12.55, D), f.at(u, 12.55, -.4)]
        b.muro.face(dur, *pts[::lado])
    b.prisma(b.core, dur, b.zona(f, (T0, D-.01), (T1, D-.01), (T1, -2.3), (T0, -2.3)), 11.6, 12.55)
    b.prisma(b.core, dur, b.zona(f, (T0+.28, D-.03), (T1-.28, D-.03), (T1-.28, -2.0), (T0+.28, -2.0)), 12.55, 12.95)
    b.prisma(b.muro, bl, b.zona(f, (T0+.55, D-.05), (T1-.55, D-.05), (T1-.55, -1.8), (T0+.55, -1.8)), 12.95, 13.2)
    for u in (T0, T1-.22):
        f.box(tono(dur, 1.04), u, u+.22, 3.9, 12.55, D, D+.07, b.muro)
    f.box(hx('efe9dd'), T0-.02, T1+.02, 12.55, 12.62, D-.02, D+.1, b.near)
    # Stepped fluted surround and the slab canopy with stepped ends.
    for k, w0 in enumerate((.56, .68, .80)):
        for s in (-1, 1):
            u = TC+s*w0
            f.box(bl, min(u, u+s*.12), max(u, u+s*.12), ye-.3, 2.95-.0*k, D, D+.16-.04*k, b.near)
    f.box(bl, TC-.92, TC+.92, 2.76, 3.02, D, D+.08, b.near)
    for w0, d0, y0, y1 in ((1.45, .95, 3.3, 3.5), (1.2, 1.02, 3.24, 3.56), (.9, 1.06, 3.2, 3.6)):
        b.prisma(b.muro, bl, b.zona(f, (TC-w0, D), (TC+w0, D), (TC+w0, d0), (TC-w0, d0)), y0, y1, None)
    for s in (-.85, .75):
        f.box(bl, TC+s, TC+s+.17, 2.98, 3.24, D, .9, b.near, True)
        f.box(bl, TC+s, TC+s+.17, 2.8, 2.98, D, .55, b.near, True)
        f.box(tono(bl, .97), TC+s-.02, TC+s+.19, 3.2, 3.64, 1.02, 1.12, b.near, True)
    for p, q in ((TC-1.12, TC-.88), (TC-.64, TC+.72), (TC+.95, TC+1.15)):
        b.prisma(b.near, terra, b.zona(f, (p, D+.08), (q, D+.08), (q, .9), (p, .9)), 3.185, 3.2)
    f.quad(DARK, v1[0], v1[1], v1[2], v1[3], D-.2)
    for k in range(5):
        f.box(bl if k in (0, 4) else IRON, TC-.5+k*.235, TC-.5+k*.235+.05, v1[2], v1[3], D-.18, D-.1, b.near)
    for v in (5.5, 6.2, 6.7):
        f.box(bl, v1[0], v1[1], v, v+.035, D-.19, D-.15, b.near)
    f.box(bl, v1[0]-.06, v1[1]+.06, v1[2]-.1, v1[2], D-.1, D+.07, b.near)
    f.box(sal, TC-.5, TC+.5, 7.25, 8.15, D, D+.035, b.near)
    for k in range(3):
        cinta(f, tono(sal, 1.2), [(TC-.46+i*.153, 7.42+k*.24+(.13 if i % 2 else 0)) for i in range(7)], .045, D+.045)
    for a, e, y0, y1 in (v2, (TC-.34, TC+.34, 9.9, 10.5), (TC-.18, TC+.18, 10.5, 11.0)):
        f.quad(DARK, a, e, y0, y1, D-.2)
        f.box(bl, a-.05, a, y0, y1, D-.02, D+.05, b.near)
        f.box(bl, e, e+.05, y0, y1, D-.02, D+.05, b.near)
    for k in range(7):
        u = TC-.45+k*.15
        alto = 11.0 if abs(u-TC) < .16 else 10.5 if abs(u-TC) < .33 else 9.9
        f.box(IRON, u-.009, u+.009, 8.35, alto, D-.09, D-.07, b.near)
    for y, r in ((8.75, .2), (9.35, .26), (9.95, .18), (10.5, .12)):
        cinta(f, IRON, [(TC+r*cos(2*pi*i/12), y+r*sin(2*pi*i/12)) for i in range(13)], .024, D-.065)
        cinta(f, IRON, [(TC-r*1.5 if r > .2 else TC-r, y+.3), (TC, y+.42), (TC+r*1.5 if r > .2 else TC+r, y+.3)], .02, D-.06)
    # Balconies: faceted to the west, long with cut corners to the east.
    def redondo(u0, u1, d, r, m=2):
        izq = [(u0+r*(1-cos(pi/2*i/m)), .35+(d-.35)*sin(pi/2*i/m)) for i in range(m+1)]
        return b.zona(f, (u0, 0), *izq, *[(u0+u1-u, e) for u, e in izq[::-1]], (u1, 0))
    oeste = b.zona(f, (.45, 0), (.45, .5), (1.2, 1.15), (3.05, 1.15), (3.75, .5), (3.75, 0))
    R0, R1 = .405*W, .905*W
    for y, rail in ((4.65, IRON), (8.35, bl)):
        for plan, us in ((oeste, (1.35, 2.9)), (redondo(R0, R1, 1.25, 1.5), (R0+.9, R0+3.2, R0+5.4, R1-.9))):
            g = balcon(b, f, plan, y, bl, .14, .1, bl)
            varillas(g, rail if rail is IRON else hx('e4e2dc'), y, .95, 0, .125, None, 9)
            b.prisma(b.near, terra, plan.buffer(-.2, join_style='mitre').buffer(0), y-.262, y-.245)
            x0, x1 = min((p[0]-f.p[0])*f.a[0]+(p[1]-f.p[1])*f.a[1] for p in plan.exterior.coords), max((p[0]-f.p[0])*f.a[0]+(p[1]-f.p[1])*f.a[1] for p in plan.exterior.coords)
            for u in reparto(x0+.35, x1-.35, .56):
                u += rng.uniform(-.07, .07)
                f.box(bl, u-.022, u+.022, y-.315, y-.262, .03, .8 if min(u-x0, x1-u) > .9 else .42, b.near)
            mensulas(f, us, bl, y-.24, .95, .26, 'voluta')
            for u in us:
                for s in (-.135, .131):
                    cinta_l = [(.1, y-.5), (.22, y-.42), (.32, y-.52), (.44, y-.42), (.55, y-.48)]
                    f.fleje(tono(bl, .8), u+s, cinta_l, .03)
    for k, (u, y) in enumerate(((1.7, 4.65), (2.9, 4.65), (2.2, 8.35), (11.2, 8.35))):
        maceta(f, u, y, .7, hx('8a5a42'), alto=.9)
    for plan in (b.zona(f, (.35, 0), (.35, .45), (1.1, 1.25), (3.15, 1.25), (3.85, .45), (3.85, 0)), redondo(R0-.1, R1+.1, 1.5, 1.7)):
        b.prisma(b.muro, bl, plan, 11.35, 11.55, hx('d9d3c6'))
        b.prisma(b.near, terra, plan.buffer(-.14, join_style='mitre'), 11.33, 11.345)
        x = [(p[0]-f.p[0])*f.a[0]+(p[1]-f.p[1])*f.a[1] for p in plan.exterior.coords]
        for u in reparto(min(x)+.3, max(x)-.3, .5):
            f.box(bl, u-.04, u+.04, 11.24, 11.33, .03, 1.1 if min(u-min(x), max(x)-u) > .9 else .5, b.near)
    placa(f, .42*W, 1.65, .42, .32, hx('3a2e2a'), .05)
    disco(f, .875*W+.35, 3.2, .36, NEGRO, hx('3c3c3c'), .1, 16)
    f.box(IRON, .875*W+.33, .875*W+.37, 3.56, 3.62, 0, .1, b.near)
    f.zocalo(tono(dur, .93), .22, grueso=.02)
    for p, q in ((0, T0-.02), (T1+.02, W)):
        f.box(tono(dur, 1.05), p, q, 11.65, 11.78, -.01, .09, b.near)
    # Patio, rear and roof behind the parapet.
    hueco = list(scene.footprints['r22788850'].interiors)
    forma = Polygon(b.shape.exterior, [h.coords for h in hueco]) if hueco else b.shape
    r = b.cara(1)
    for j, y in enumerate((.3, 4.65, 8.35)):
        for k in range(5):
            u = (k+.5)*W/5
            if j == 0 and k in (1, 3):
                r.puerta(u, 1.05, 2.5, hoja=bl, estilo='glazed')
            else:
                r.ventana(u, 1.2 if k % 2 == 0 else .7, y+.9, y+2.2, 3, 2, perfil=('Metal', '8d9294'), marco=tono(dur, 1.06), mw=.08, mt=.03)
    r.cerrar(hx('dfc19d'), 11.75)
    for u in (2, 7.1, 12.8):
        r.mancha(u, 11.6, 1.9, .6, hx('c9ab88'))
    entero, b.shape = b.shape, forma
    b.cuerpo(11.7)
    b._top(hx('b7b0a4'), orient(forma, 1), b.floor+11.25, b.core)
    b.parapeto(dur, 11.25, 12.1, .2, bl)
    b.shape = entero
    for h in hueco:
        c = list(orient(Polygon(h), 1).exterior.coords)
        for p, q in zip(c, c[1:]):
            b.core.face(hx('e0c6a4'), (*q, b.floor+b.base), (*p, b.floor+b.base), (*p, b.floor+12.1), (*q, b.floor+12.1))
            if dist(p, q) > 2.2:
                g = Muro(b.muro, b.near, q, p, b.floor).listo(b, -1)
                for y in (1.0, 5.4, 9.1):
                    for u in reparto(.9, g.width-.9, 2.4):
                        g.box(bl, u-.6, u+.6, y, y+1.45, .01, .05, b.near)
                        g.quad(DARK, u-.5, u+.5, y+.1, y+1.35, .06, b.near)
                        for x in (-.18, .16):
                            g.box(('Metal', '8d9294'), u+x, u+x+.025, y+.1, y+1.35, .05, .08, b.near)
                        g.box(('Metal', '8d9294'), u-.5, u+.5, y+.85, y+.88, .05, .08, b.near)
    b.tanque(f, 3.2, 21, 11.25, .6, 1.3)
    b.tanque(f, 4.8, 21.4, 11.25, .6, 1.3)
    for u, d in ((11, 5), (13.5, 6.5), (12, 20), (14.4, 22)):
        b.equipo(f, u, d, 11.25)


def casa_ruigar():
    """w301268963: two joined houses. The corner one wraps its balconies, the lane one climbs with the street."""
    crema, verde, pardo = hx('efe2bf'), hx('6f8f86'), hx('3a2a20')
    b = Casa('w301268963', 'P.H. Casa Ruigar', 10.5, crema, (4, .5), sink=1.1)
    f, e = b.cara(4), b.cara(3)
    W, E = f.width, e.width
    assert 19 < W < 20 and 25 < E < 27
    J, bl = .57*E, hx('efece4')
    marco, rombo = hx('e4d4ab'), hx('8a5a3a')
    f.puerta(.10*W, 2.3, 2.3, 1.15, hoja=pardo, estilo='plank', hueco=.42, rays=9, alza=.03)
    a, c, y = .10*W-1.15, .10*W+1.15, f.pie(.10*W-1.1, .10*W+1.1)
    f.box(tono(pardo, 1.25), a+.25, a+1.05, y+.08, y+2.0, -.4, -.34, b.near)
    f.box(('Metal', 'c9a86a'), a+1.3, a+1.34, y+.95, y+1.3, -.36, -.3, b.near)
    for g, ts in ((f, (.30, .50, .69, .89)), (e, (.20, .34, .47))):
        for k, t in enumerate(ts):
            bajo = g is f
            p, q, y = g.puerta(t*g.width, 1.5, 2.45, .75, hoja=hx('33231b'), estilo='glazed', hueco=.34, rays=9, abierta=0 if bajo and k == 3 else None, alza=.08)
            if not (bajo and k == 3):
                for s in (.34, 1.16):
                    for v in range(4):
                        cinta(g, IRON, [(p+s-.13, 1.15+v*.3), (p+s, 1.28+v*.3), (p+s+.13, 1.15+v*.3)], .018, -.24)
    for g, ts in ((f, (.10, .30, .50, .69, .89)), (e, (.17, .32, .455))):
        for k, t in enumerate(ts):
            c = t*g.width
            g.puerta(c, 1.15, 6.85, y0=4.35, hoja=hx('40291e'), estilo='glazed', transom=.45, marco=marco, mw=.1, mt=.03, abierta=1 if k == 2 else None)
            g.puerta(c, 1.15, 9.75, y0=7.55, hoja=hx('40291e'), estilo='glazed', transom=.35, marco=marco, mw=.1, mt=.03)
            g.near.face(rombo, *[g.at(c+x, 7.08+v, .05) for x, v in ((0, -.1), (-.17, 0), (0, .1), (.17, 0))])
            g.near.face(HUECO, *[g.at(c+x, 7.08+v, .055) for x, v in ((0, -.05), (-.09, 0), (0, .05), (.09, 0))])
    f.cerrar(crema, 10.45)
    # Lane body: same cream, white flat trim, floors about 0.7 m higher.
    HN1, HN2, AN = 4.98, 8.1, 11.0
    for t, w, sp in ((.645, 1.5, 3.72), (.745, 2.3, 3.3), (.85, 1.5, 3.72), (.935, 1.4, 3.77)):
        e.puerta(t*E, w, sp, w/2, hoja=hx('3a2820'), estilo='panel', hojas=2, marco=bl, mw=.15, mt=.04, hueco=.36, rays=9)
    for t in (.62, .715, .83, .92):
        e.puerta(t*E, 1.1, 7.5, y0=HN1+.05, hoja=hx('40291e'), estilo='glazed', transom=.45, marco=bl, mw=.12, mt=.04)
        e.puerta(t*E, 1.1, 10.4, y0=HN2+.05, hoja=hx('40291e'), estilo='glazed', transom=.35, marco=bl, mw=.12, mt=.04)
    e.cerrar(crema, 10.45, 0, J, tope=False)
    e.cerrar(hx('f1e7cb'), AN, J, E, tope=False)
    b.tope[3] = 10.45
    e.part.face(hx('f1e7cb'), e.at(J, 10.45, 0), e.at(J, 10.45, -FONDO), e.at(J, AN, -FONDO), e.at(J, AN, 0))
    for u in (J+.02, .79*E-.55, E-.26):
        e.box(bl, u, u+.22, b.base, 4.55, -.01, .06, b.muro)
    e.box(hx('6e6558'), J-.02, J+.015, b.base, 10.45, 0, .02, b.near)
    for g, u0, u1 in ((f, 0, W), (e, 0, J)):
        g.zocalo(verde, 1.55, u0=u0, u1=u1)
    blanco = hx('efece4')
    plan = b.vuelo([(4, .05, W), (3, 0, J-.12)], 1.2, .95)
    g = balcon(b, f, plan, 4.3, blanco, .2, .08)
    lirios(g, IRON, 4.3, .98)
    for h_, us in ((f, reparto(.6, W-.9, 1.9)), (e, reparto(.9, J-.6, 1.9))):
        mensulas(h_, us, blanco, 4.02, 1.05, .24, 'onda')
        mensulas(h_, [(p+q)/2 for p, q in zip(us[::2], us[1::2])], blanco, 7.22, .8, .15, 'recta')
    g = balcon(b, f, plan, 7.5, blanco, .2, .08)
    barras(g, ('Metal', '3a3f42'), 7.5, .95, .13)
    for g_, a, c in ((e, .588*E, .752*E), (e, .792*E, .962*E)):
        corto = a > 20
        for y0, rail in ((HN1-(.1 if corto else 0), 0), (HN2-(.1 if corto else 0), 1)):
            p = b.zona(e, (a, 0), (c, 0), (c, 1.1), (a, 1.1))
            g = balcon(b, e, p, y0, blanco, .16, .12)
            if rail:
                barras(g, IRON, y0, .95, .13)
            else:
                lirios(g, IRON, y0, .98, 0, .5)
            mensulas(e, reparto(a+.35, c-.35, 1.6), blanco, y0-.28, .95, .22, 'onda')
    for g, us, y0 in ((f, (11.2, 12.6, 14.1, 15.3, 16.6, 17.8, 18.9), 4.3), (e, (1.0, 2.2, 3.9, 6.4, 7.6), 4.3), (e, (2.0, 6.0, 9.4), 7.5), (e, (16.2, 18.4, 21.4, 23.9), HN2), (e, (22.6,), HN1)):
        for u in us:
            maceta(g, u, y0, .88, alto=rng.uniform(.45, .95))
    for g, us in ((f, (16.0, 17.2, 18.3, 18.7)), (e, (.5, 1.5, 2.8, 3.3))):
        for u in us:
            maceta(g, u, 4.3, .8, alto=rng.uniform(.7, 1.1), r=.17)
    f.hanging(15.4, 18.4, 4.5, 1.2, rng, drop=.55, density=4)
    f.plants(13.5, 19.4, 4.9, 1.16, rng, drop=.5, density=12)
    e.plants(.3, 4.8, 4.9, 1.16, rng, drop=.5, density=9)
    for g, ts, y in ((f, (.20, .59, .78), 2.85), (e, (.12, .27, .405), 2.85), (e, (.695, .80, .895), 3.7)):
        for t in ts:
            g.lantern(t*g.width, y)
    placa(f, .20*W, 2.3, 1.1, .16, hx('b9aa85'))
    placa(f, .59*W+.55, 2.2, .3, .4, hx('5d5a52'))
    disco(e, 1.15, 2.1, .33, hx('e6d9b6'), NEGRO, .03, 22)
    placa(f, .967*W, 2.15, .75, .22, hx('7d7a6c'), .02)
    placa(f, .967*W, 2.62, .3, .16, NEGRO, .1)
    # Two tiled roofs meet in a valley over the joint.
    teja = ('Ground', 'a8503a', 'teja')
    sur = b.ala(e, -.5, J, -.5, 30)
    nor = b.ala(e, J, E+.5, -.5, 30)
    inS, inN = virtual(b, e, 'derecha', 0, J, 0, 20), virtual(b, e, 'izquierda', J, E, 0, 20)
    oes = b.edges[0]
    b.cubierta(teja, sur, [(f, 10.5, .36, 1.45), (e, 10.5, .36, 1.45), (inS, 10.5, .36, .0)], pared=10.45, soffit=hx('d8cfb8'), fascia=hx('7c3b2b'), gable=crema, cap=hx('93452f'))
    b.cubierta(teja, nor, [(e, 11.02, .36, 1.05), (inN, 11.02, .36, 0), (b.edges[1], 11.02, .36, .3)], pared=10.45, soffit=hx('8a6a4c'), fascia=hx('7c3b2b'), gable=crema, cap=hx('93452f'))
    canes(f, .2, W-.1, 10.41, .36, 1.38, hx('c9bfa6'), .9, .09, .1)
    canes(e, J+.1, E-.1, 10.93, .36, 1.0, hx('6a4c36'), .55, .08, .11)
    for i in (1, 2):
        g = b.cara(i)
        k = max(1, int(g.width//2.9))
        for j, y in enumerate((1.5, 5.0, 8.1)):
            for m in range(k):
                u = (m+.5)*g.width/k
                if j == 0 and m == k//2:
                    g.puerta(u, 1, 3.6, hoja=pardo, estilo='panel', hojas=1)
                else:
                    g.ventana(u, 1.1 if (m+j) % 2 else .6, y+1.0, y+2.2, 2, 1, bl, .08, .03, perfil=hx('40291e'))
        g.cerrar(hx('e9dcb9'), AN)
        g.mancha(1.4, AN-.1, 2.2, .6, hx('d2c5a2'))
        g.cooler(g.width-1.4, 4.95)
    b.cuerpo(10.45)
    b.cuerpo(AN, nor, y0=10.44)
    b.tanque(e, 14.9, 15.5, 10.6, .55, 1.2)
    b.equipo(e, 13.4, 16.5, 11.0)


def casa_balcon_negro():
    """w1273363238: slim front across Avenida A with a near-black timber balcony."""
    muro, negro, gris = hx('d5d3d3'), hx('2b3133'), hx('4a4d52')
    b = Casa('w1273363238', 'Casa del balcón negro', 7.5, muro, (1, .5))
    f, W = b.cara(1), b.edges[1].width
    def celosia(a, c, y0, y1, d):
        n = round((c-a)/.14)
        for k in range(-2, n):
            for s in (1, -1):
                p, q = a+k*.14, a+k*.14+(y1-y0)
                p, q = (p, q) if s > 0 else (q, p)
                u0, u1 = min(max(p, a), c), min(max(q, a), c)
                if abs(u1-u0) > .03:
                    r = lambda u: y0+(u-p)/(q-p)*(y1-y0)
                    cinta(f, tono(gris, 1.25), [(u0, r(u0)), (u1, r(u1))], .018, d)
    for t in (.28, .74):
        a, c, y = f.puerta(t*W, 1.05, 2.98, hoja=gris, estilo='glazed', transom=.38, hueco=.26, abierta=None, umbral=hx('dddad2'), luz=('Glass', '2a3236'))
        celosia(a+.05, c-.05, 2.62, 2.96, -.18)
        a, c, y = f.puerta(t*W, .98, 6.55, y0=4.05, hoja=hx('7b7f83'), estilo='glazed', transom=.35, hueco=.24, abierta=1 if t > .5 else None)
        celosia(a+.05, c-.05, 6.22, 6.52, -.16)
    f.cerrar(muro, 7.45)
    f.zocalo(hx('e3c777'), 1.25)
    disco(f, .51*W, 1.85, .3, hx('9a5a33'), hx('6d3d22'), .05, 18)
    f.panel(hx('cfcabd'), .03*W, .03*W+.48, 1.35, 2.1, 0, .05, NEGRO)
    f.box(('Metal', '8f9391'), .93*W-.1, .93*W+.1, 1.35, 1.65, 0, .1, b.near)
    for t in (.07, .505, .93):
        cinta(f, ('Metal', '1f2022'), [(t*W, 3.02), (t*W, 3.1)], .07, .02)
        f.fleje(('Metal', '1f2022'), t*W, [(.01, 3.06), (.1, 3.14), (.22, 3.16), (.31, 3.1), (.33, 3.0)], .022)
        x, z, h = f.at(t*W, 0, .33)
        b.near.post(('Metal', '1f2022'), (x, z), (x, z), h+2.86, h+3.01, .1, .035, 10, True)
    F = 1.15
    plan = b.zona(f, (.04, 0), (W-.04, 0), (W-.04, F), (.04, F))
    b.prisma(b.muro, negro, plan, 3.9, 4.0, hx('4f4a44'))
    f.box(negro, .04, W-.04, 3.66, 4.02, F-.1, F+.03, b.muro, True)
    for u in reparto(.3, W-.3, .5):
        f.box(negro, u-.04, u+.04, 3.76, 3.9, 0, F-.1, b.near)
    for u in (.06, W-.24):
        f.perfil(negro, u, u+.18, [(0, 3.9), (0, 3.02), (.16, 3.02), (F*.9, 3.66), (F*.9, 3.9)])
    g = b.borde(plan, .06)
    for u in reparto(.02, g.width-.05, .115):
        g.box(negro, u, u+.03, 4.05, 4.9, -.015, .015, b.near, True)
    g.box(hx('5a5f60'), 0, g.width, 4.9, 4.97, -.06, .06, b.near, True)
    g.box(negro, 0, g.width, 4.03, 4.09, -.03, .03, b.near, True)
    for u in (.1, W-.1):
        f.box(negro, u-.055, u+.055, 4.0, 7.0, F-.13, F-.02, b.near, True)
    f.box(negro, .04, W-.04, 6.86, 7.0, F-.14, F-.01, b.near, True)
    f.plants(W-1.1, W-.1, 4.95, F, rng, drop=.5, density=12)
    for u in (.6, 1.9, 3.8):
        maceta(f, u, 4.0, F-.35)
    at = b.edges[3]
    teja = ('Ground', '94503a', 'teja')
    fr = b.ala(f, -1, W+1, -1, 8.4)
    med = virtual(b, f, 'atras', 0, W, 0, 8.4)
    b.cubierta(teja, fr, [(f, 7.52, .36, 1.62), (med, 7.52, .36, .2)], pared=7.45, soffit=hx('b9b3a8'), fascia=hx('3a3633'), gable=hx('cfccc6'))
    canes(f, .1, W-.1, 7.43, .36, 1.56, hx('8f887c'), .6, .07, .1)
    r = b.cara(3)
    r.puerta(1.1, .95, 2.3, hoja=gris, estilo='plank', hojas=1)
    r.ventana(3.1, 1.0, 1.1, 2.3, 2, 2, perfil=gris)
    r.ventana(1.2, .9, 4.2, 5.4, 2, 2, perfil=gris)
    r.ventana(3.2, .6, 4.5, 5.3, 1, 1, perfil=gris)
    r.cerrar(hx('c9c6c0'), 6.4)
    r.mancha(2.2, 6.3, 1.6, .5, hx('aeaaa2'))
    atras = b.shape.difference(fr)
    b.cuerpo(7.45, fr, color=hx('cfccc6'))
    b.cuerpo(6.4, atras, color=hx('c9c6c0'))
    b.cubierta(('Ground', '8d8f8a', 'zinc'), atras, [(at, 6.42, .13, .3)], pared=6.4, gable=hx('c9c6c0'))
    b.tanque(f, 3.2, 11.6, 6.9, .45, .95)


for modelar in (casa_de_los_arcos, casa_verde, apartamentos, casa_balcon_de_plantas, casa_plaza, casa_galerias_verdes, casa_ancon,
                casa_catedral, casa_roja, casa_007, casa_balaustradas, casa_art_deco, casa_ruigar, casa_balcon_negro):
    modelar()
assert set(scene.plan['replaces']) == {p.name.rsplit(' · ', 1)[1] for p in scene.parts if p.collection == 'Edificios' and p.faces}
if __name__ == '__main__':
    scene.build('street fronts', 190000, 9000, 18)
