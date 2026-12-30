"""Princesa y Condesa del Mar. Measured outline, estimated architecture."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, pi, sin

from shapely import Polygon

from balboa_kit import PALETTE, Edge, Part, Tower, cap, check, edges, wall


class Princesa(Tower):
    def __init__(self, filename):
        super().__init__(filename)
        # Street coordinates (s, d) run east along the first bay, then
        # inland. Keep the two incisions in the source polygon at every LOD.
        self.axis = Edge(*list(self.lot.exterior.coords)[1:3])
        original = self.tiers[0][2]
        self.base = original.intersection(self.rect(-1, 56, 2.38, 39))
        self.entrance = max((e for e in edges(self.base) if e.u > .95), key=lambda e: e.length)
        self.span = self.d['widthM']
        assert self.base.buffer(.03).covers(self.opening())
        self.step = self.level(self.podium)
        self.roof = self.level(self.tall)
        # Unequal wings. Do not make identical halves of the wider western
        # volume or center the slit in the mapped outline.
        self.wings = [(5.15, 26.89, 4.12, 33.85), (35.82, 51.07, 4.12, 34.34)]
        for bounds in self.wings:
            assert self.lot.covers(self.rect(*bounds))

    def xy(self, s, d):
        return self.axis.xy(s, -d)

    def rect(self, a, b, front, rear):
        return Polygon([self.xy(s, d) for s, d in
                        ((a, front), (b, front), (b, rear), (a, rear))])

    def frame(self, a, b, d):
        return Edge(self.xy(a, d), self.xy(b, d))

    def structure(self):
        part = Part(1, 'Podio común · planta y escotaduras')
        hall = self.base.difference(self.opening())
        soffit = self.level(1)-.48
        cap(part, hall, 0, 'Base', True)
        cap(part, self.base.difference(hall), soffit, 'Cornisa', True)
        for e in edges(hall):
            wall(part, 'Sombra', e.a, e.b, 0, soffit)
        for e in edges(self.base):
            wall(part, 'Vidrio', e.a, e.b, soffit, self.step)
        cap(part, self.base, self.step, 'Cubierta')
        part.finish()

    @staticmethod
    def bow(s):
        # The avenue-facing band bows in plan. The straight entrance below
        # has no chain of semicircular openings. See princesa.sources.json.
        return .13+1.94*((s-27.15)/27.15)**2

    def curved_edge(self, part, color, a, b, lo, hi, setback=0):
        # Give each course a real underside and an end return. The dark
        # window wall is inset continuously behind these projected edges.
        def at(s, n, h):
            return (*self.xy(s, n), h)
        n = 8
        for j in range(n):
            s, t = a+(b-a)*j/n, a+(b-a)*(j+1)/n
            p, q = self.bow(s)+setback, self.bow(t)+setback
            back = 2.41
            wall(part, color, self.xy(s, p), self.xy(t, q), lo, hi)
            part.face(color, at(s, p, hi), at(t, q, hi), at(t, back, hi), at(s, back, hi))
            part.face('Lino', at(s, back, lo), at(t, back, lo), at(t, q, lo), at(s, p, lo))
        wall(part, color, self.xy(a, back), self.xy(a, self.bow(a)+setback), lo, hi)
        wall(part, color, self.xy(b, self.bow(b)+setback), self.xy(b, back), lo, hi)

    def podium_bands(self):
        stripe = Part(2, 'Línea curva de los estacionamientos')
        panes = Part(3, 'Mid Ventanas corridas del acceso')
        trim = Part(3, 'Near Despieces y lamas')
        for i in range(1, self.podium+1):
            h = self.level(i)
            for a, b in ((.49, 27.56), (35.13, 53.82)):
                self.curved_edge(stripe, 'Acento', a, b, h-(.28 if i == 1 else .74), h+.41)
                self.curved_edge(panes, 'Pintura', a, b, h+.41, h+.52, .047)
                if i == self.podium:
                    continue
                e = self.frame(a, b, 2.38)
                count = round((b-a)/5.1)
                pitch = (b-a)/count
                e.bar(panes, 'Pintura', 0, b-a, .11, 0, h+.46, h+.97)
                for j in range(count):
                    x = j*pitch+.14
                    e.bar(panes, 'Pintura', x, x+.43, .13, -.02, h+.91, h+2.44)
                    for k in (1, 2):
                        s = x+.43+k*(pitch-.43)/3
                        e.bar(trim, 'Acero', s-.034, s+.034, .076, .01, h+.96, h+2.44)
                    if j%3 == 1:
                        for k in range(6):
                            z = h+1.04+k*.22
                            e.bar(trim, 'Titanio', x+.46, x+pitch-.1, .1, 0, z, z+.07)
            for e in edges(self.base):
                if e.length < 2 or e.u > .95:
                    continue
                e.bar(stripe, 'Acento', .015, e.length-.015, .33, 0, h-.72, h+.36)
                if i < self.podium:
                    for k in range(1, int(e.length/4)+1):
                        s = k*e.length/(int(e.length/4)+1)
                        e.bar(panes, 'Pintura', s-.145, s+.145, .2, 0, h+.36, h+2.45)
        for obj in (stripe, panes, trim):
            obj.finish()

    def arrival(self):
        # Photographs show the straight blue-grey lintel, dark entrance,
        # white pickets set back under it, palms and a low planter wall.
        e = self.entrance
        stone = Part(5, 'Viga, umbral y acceso')
        doors = Part(5, 'Mid Mampara y muretes')
        grille = Part(5, 'Near Verja, pasamanos y herrajes')
        leaves = Part(5, 'Near Jardineras y palmas')
        a, b = (e.length-self.span)/2, (e.length+self.span)/2
        sill = self.d['frontRiseM']
        head = self.level(1)-.73
        for start, end in ((.5, 27.56), (35.13, 53.81)):
            self.axis.bar(stone, 'Acento', start, end, -1.59, -2.4, 3.33, 4.49)
        e.bar(stone, 'Pintura', a-.6, b+.6, 1.06, -self.depth, head-.91, 3.33)
        for u in (a-.35, b+.06):
            e.bar(stone, 'Lino', u, u+.29, .71, -.33, .1, head-.9)
        e.bar(doors, 'Vidrio', a+.02, b-.02, .08-self.depth, -self.depth, sill, head-.9)
        for k in range(7):
            s = a+.05+(b-a-.1)*k/6
            e.bar(doors, 'Aluminio', s-.033, s+.033, .16-self.depth, .08-self.depth, sill, head-.9)
        for x in (e.length/2-.15, e.length/2+.15):
            e.bar(grille, 'Alero', x-.027, x+.027, .26-self.depth, .1-self.depth, sill+.82, sill+1.38)
        for j in range(4):
            u = a+(b-a)*(j+.5)/4
            e.bar(grille, 'Marfil', u-.28, u+.28, .34, -.35, head-.96, head-.9)
        stone.face('Rampa', *((*e.xy(x, d), h) for x, d, h in
                   ((a, 2.21, .26), (b, 2.21, .26), (b, -self.depth, sill), (a, -self.depth, sill))))
        for u, v in ((.78, a-.45), (b+.45, e.length-.53)):
            e.bar(doors, 'Pintura', u, v, 1.58, -.1, .19, .84)
            e.bar(doors, 'Alero', u, v, 1.38, 1.29, 1.79, 1.88)
            for j in range(1, round((v-u)/.24)):
                s = u+j*(v-u)/round((v-u)/.24)
                e.bar(grille, 'Pintura', s-.027, s+.027, 1.37, 1.3, .81, 2.05)
        for i, u in enumerate((1.98, 4.38, a-1.78, b+2.26, b+4.19, e.length-2.48)):
            rise = .22+.15*cos(i*2.3)
            for j in range(16):
                x = u+.79*cos(j*2.12)
                n = 1.72+.18*sin(j*2.12)
                foot = (*e.xy(x, n), .76)
                mid = (*e.xy(x+.09, n+.24), 1.08)
                tip = (*e.xy(x+.37*cos(j*3), n+.39), 1.29+.25*sin(j*2.5))
                for sign, color in ((1, 'Palma'), (-1, 'Hoja')):
                    edge = (*e.xy(x+sign*.19, n+.21), .99)
                    leaves.face(color, *(foot, mid, edge)[::sign])
                    leaves.face(color, *(edge, mid, tip)[::sign])
            e.bar(doors, 'Cornisa', u-.75, u+.75, 2.15, 1.2, .22, .75)
            e.bar(doors, 'Alero', u-.81, u+.81, 2.19, 1.16, .75, .85)
            e.bar(leaves, 'Base', u-.07, u+.07, 1.76, 1.55, .85, 2.26+rise)
            for j in range(18):
                angle = j*2.4
                size = 1.77 if j%3 else 1.24

                def leaf(t, side, height):
                    # Lean into the shade so the tips stay inside the street boundary.
                    x = u+t*size*cos(angle)+side*sin(angle)
                    n = 1.69+.48*t*sin(angle)-side*cos(angle)
                    return (*e.xy(x, n), height)
                base, tip = leaf(0, 0, 2.14+rise), leaf(1, 0, 1.43+rise+.32*(j%5))
                for side in [-1, 1]:
                    mid = leaf(.47, 0, 2.88+rise+.24*sin(j+u))
                    edge = leaf(.47, side*.27, 2.73+rise+.24*sin(j+u))
                    tone = 'Palma' if j%3 else 'Hoja'
                    leaves.face(tone, *(base, mid, edge)[::side])
                    leaves.face(tone, *(edge, mid, tip)[::side])
        for obj in (stone, doors, grille, leaves):
            obj.finish()

    def sign(self):
        # Small purpose-drawn capitals identify the entrance without
        # distributing photographs, fonts, or a reproduction of the logo.
        glyphs = {
            'P': ('000414232202',), 'R': ('000414232202', '1220'),
            'I': ('041424', '1410', '001020'), 'N': ('00042024',),
            'C': ('241403011020',), 'E': ('24040020', '0222'),
            'S': ('2404030222212000',), 'A': ('0003142320', '0222'),
            'Y': ('041224', '1210'), 'O': ('030424232120000103',),
            'D': ('00041423211000',), 'L': ('040020',),
            'M': ('0004122420',),
        }
        sign = Part(5, 'Near Letras de acceso')
        text = 'PRINCESA Y CONDESA DEL MAR'
        for i, char in enumerate(text):
            for path in glyphs.get(char, ()):
                xy = [(14+(i-len(text)/2)*.37+int(a)*.12, 3.68+int(b)*.115)
                      for a, b in zip(path[::2], path[1::2])]
                for (s, z), (t, h) in zip(xy, xy[1:]):
                    length = ((t-s)**2+(h-z)**2)**.5
                    dx, dz = (t-s)*.023/length, (h-z)*.023/length
                    sign.face('Marfil', *((*self.xy(x, 1.564), y) for x, y in (
                        (s-dx+dz, z-dz-dx), (t+dx+dz, h+dz-dx),
                        (t+dx-dz, h+dz+dx), (s-dx-dz, z-dz+dx))))
        sign.finish()

    def wing(self, index, bounds):
        a, b, front, back = bounds
        color = 'Vidrio'
        side = 'Oeste' if index == 0 else 'Este'
        core = Part(1, side+' · cuerpo retranqueado')
        courses = Part(2, side+' · bandas a la bahía')
        ends = Part(2, 'Mid '+side+' · vuelos laterales')
        glass = Part(3, 'Mid '+side+' · antepechos y reflejos')
        slim = Part(4, 'Near '+side+' · montantes de galería')
        corner = Part(4, side+' · retornos curvos')
        depth = self.d['facadeProfile']['projectionM']
        radius = 1.74
        box = self.rect(a, b, front, back)
        form = box.buffer(-radius, join_style='mitre').buffer(radius, quad_segs=5)
        for e in edges(form):
            wall(core, 'Sombra', e.a, e.b, self.step, self.level(7))
            wall(core, color, e.a, e.b, self.level(7), self.roof)
        cap(core, form, self.roof, 'Cubierta')
        face = self.frame(a+radius, b-radius, front)
        inner = 1 if index == 0 else -1
        # White corner frames stop above the low dark double-height band.
        post = b-radius if index == 0 else a+radius
        self.axis.bar(core, 'Pintura', post-1.08, post+1.08, depth-front+.024, -front,
                      self.level(7)-.27, self.level(13)+.32)
        # Two uninterrupted levels of dark panels between the deck and
        # residential floors. Keep the window divisions very fine.
        floor = self.step+.46
        head = self.level(7)-.28
        face.bar(core, 'Sombra', 0, face.length, depth-.13, 0, floor, head)
        for j in range(1, 13):
            s = j*face.length/13
            face.bar(slim, 'Acero', s-.022, s+.022, depth-.095, depth-.14, floor, head)
        face.bar(slim, 'Acero', 0, face.length, depth-.09, depth-.14,
                 self.level(6), self.level(6)+.044)
        for i in range(self.podium, self.tall+1):
            z = self.level(i)
            if i == self.podium+1:
                continue
            thick = .76 if i in (self.podium, 7, 13, 23, 31, self.tall) else .56
            lo, hi = z-thick*.42, z+thick*.58
            # An uninterrupted horizontal blade. Preserve the entire soffit
            # on the long middle section, with a radius at either end.
            face.bar(courses, 'Pintura', 0, face.length, depth, 0, lo, hi, False)
            if self.podium < i < self.tall:
                face.bar(glass, 'Retranqueo', 0, face.length, depth-.09, depth-.17, hi, hi+.72)
                face.bar(glass, 'Acero', 0, face.length, depth-.055, depth-.19, hi+.72, hi+.79)
                count = round(face.length/1.52)
                for j in range(count):
                    x = j*face.length/count
                    s = (j+1)*face.length/count
                    # Keep divisions aligned in stacks. Vary adjacent bays
                    # subtly so glass is legible behind a continuous rail.
                    finish = ('Azul', 'Humo', 'Vidrio', 'Azul', 'Cielo', 'Vidrio')
                    tone = finish[(j+index+(i//9 if j%3 == 0 else 0))%len(finish)]
                    face.panel(slim, tone, x+.045, s-.045, .03, hi, z+2.88)
                    if j%4 in (1, 2):
                        face.panel(glass, 'Azul', x+.03, s-.03, depth-.078, hi+.02, hi+.69)
                    face.bar(slim, 'Titanio', x-.035, x+.035, .15, -.02, hi, z+2.93)
                    face.bar(slim, 'Acero', x-.023, x+.023, depth-.06, depth-.11, hi, hi+.72)
            for sign in (-1, 1):
                # A wrap returns onto the side for several metres. The
                # return around the inner corner is intentionally tighter.
                cx = a+radius if sign < 0 else b-radius
                curve_depth = .57 if sign == inner else depth

                def bend(theta, r):
                    return self.xy(cx+sign*r*sin(theta), front+radius-r*cos(theta))

                def sweep(obj, paint, lower, upper, inset):
                    for k in range(5):
                        u, v = k*pi/10, (k+1)*pi/10
                        start = bend(u, radius+depth+(curve_depth-depth)*k/5-inset)
                        end = bend(v, radius+depth+(curve_depth-depth)*(k+1)/5-inset)
                        p, q = bend(u, radius), bend(v, radius)
                        if sign < 0:
                            p, q, start, end = q, p, end, start
                        wall(obj, paint, start, end, lower, upper)
                        obj.face(paint, (*start, upper), (*end, upper), (*q, upper), (*p, upper))
                        obj.face(paint, (*p, lower), (*q, lower), (*end, lower), (*start, lower))
                sweep(corner, 'Pintura', lo, hi, 0)
                if i == self.podium:
                    sweep(corner, 'Sombra', floor, head, .13)
                # Only the outer return can project far enough for a gallery.
                x = a if sign < 0 else b
                length = 4.82 if sign != inner else 3.25
                flank = [self.xy(x, front+radius), self.xy(x, front+radius+length)]
                e = Edge(*flank[::sign])
                e.bar(ends, 'Pintura', 0, length, curve_depth, 0, lo, hi)
                if i == self.podium:
                    e.bar(ends, 'Sombra', 0, length, curve_depth-.13, 0, floor, head)
                elif i < self.tall:
                    sweep(slim, 'Retranqueo', hi, hi+.71, .10)
                    e.bar(glass, 'Retranqueo', 0, length, curve_depth-.10, curve_depth-.17, hi, hi+.71)
                tail = [self.xy(x, front+radius+length), self.xy(x, back-radius)]
                f = Edge(*tail[::sign])
                f.bar(ends, 'Acento', 0, f.length, .32, 0, lo, hi-.19)
                if i < self.tall:
                    for k in (1, 4, 7):
                        s = f.length*k/9
                        f.panel(slim, 'Azul', s+.06, s+f.length/9-.06, .03, hi-.18, z+2.88)
                    for k in range(1, 9):
                        x = f.length*k/9
                        f.bar(slim, 'Titanio', x-.055, x+.055, .105, 0, hi-.19, z+2.88)
            rear = self.frame(b-radius, a+radius, back)
            rear.bar(ends, 'Acento', 0, rear.length, .63, 0, lo, hi)
            if i < self.tall:
                for k in range(1, 6):
                    x = rear.length*k/6
                    rear.bar(glass, 'Aluminio', x-.064, x+.064, .165, 0, hi, z+2.86)
        for obj in (core, courses, ends, glass, slim, corner):
            obj.finish()

    def center(self):
        # Leave a deep, shaded central cleft between the paired rooflines.
        # Width, roof equipment and the shadowed inland faces are estimates.
        slot = Part(1, 'Núcleo entre alas')
        crown = Part(7, 'Dos remates y equipos')
        screen = Part(6, 'Mid Pantallas y ventilación')
        trim = Part(6, 'Near Juntas de las pantallas')

        def box(obj, color, a, b, d, rear, z, h, finish=None):
            points = list(self.rect(a, b, d, rear).exterior.coords)[:-1]
            obj.prism(color, points, z, h, finish)
        box(slot, 'Sombra', 26.7, 35.99, 16., 21.96, self.step, self.roof-.83)
        for i in (7, 12, 23, 31):
            z = self.level(i)
            box(slot, 'Pintura', 26.49, 36.12, 15.4, 16.3, z-.31, z+.42)
        peak = self.d['heightM']
        box(crown, 'Acento', 23.13, 37.46, 15.67, 22., self.roof-.86, peak-.26)
        box(crown, 'Lino', 22.95, 37.64, 15.52, 22.14, peak-.26, peak, 'Cubierta')
        for i, (a, b, _, rear) in enumerate(self.wings):
            top = peak-(1.08 if i else .61)
            center = (a+b)/2+(.95 if i == 0 else -.62)
            box(crown, 'Acento', a+.84, b-.84, 7, rear-2, self.roof, self.roof+1.15)
            box(crown, 'Titanio', center-4.5, center+4.5, 13, 24, self.roof+1.15, top-.29)
            box(crown, 'Lino', center-4.72, center+4.72, 12.78, 24.22, top-.29, top, 'Cubierta')
            for j in range(5):
                h = self.roof+1.28+j*(top-self.roof-1.68)/5
                self.axis.bar(screen, 'Acero', center-3.96, center+3.96, -12.88, -13.02, h, h+.105)
            for i in range(5):
                s = center-3.91+i*1.955
                self.axis.bar(trim, 'Aluminio', s-.036, s+.036, -12.84, -13.0, self.roof+1.18, top-.29)
        for obj in (slot, crown, screen, trim):
            obj.finish()


def build():
    t = Princesa(__file__)
    PALETTE.update(Azul=('Glass', '334b5c'), Cielo=('Glass', '516878'))
    t.setup()
    t.structure()
    t.podium_bands()
    t.arrival()
    t.sign()
    t.center()
    for i, wing in enumerate(t.wings):
        check()
        t.wing(i, wing)
    t.finish()


if __name__ == '__main__':
    build()
