"""Torre Davivienda. Faceted blue curtain and oblique screened podium."""
# SPDX-License-Identifier: CC0-1.0
from balboa_kit import PALETTE, Part
from balboa_rectangles import AvenueBlock


class Bank(AvenueBlock):
    def screens(self):
        e = self.street_edge
        w, low, high = e.length, self.head, self.transfer
        skin = Part(2, 'Vidrio del zócalo y plano oblicuo')
        baffles = Part(3, 'Mid Filas de viseras')
        frame = Part(3, 'Mid Borde inclinado de la pantalla')
        detail = Part(3, 'Near Juntas y rejillas de ventilación')

        def right(z):
            return w*(.616-.126*(z-low)/(high-low))

        def p(s, depth, z):
            return (*e.xy(s, depth), z)

        e.bar(skin, 'Azul', .09, w-.09, .055, 0, low, high)
        for j in range(1, 17):
            x = w*j/17
            e.bar(detail, 'Acero', x-.024, x+.024, .073, .055, low, high)
        for j in range(1, 9):
            z = low+j*(high-low)/9
            e.panel(detail, 'Humo', .15, w-.15, .076, z-.025, z+.018)
        start = low+2.49
        # The white entrance turns into a perforated, sloping screen. Its
        # outline and shade are visible. Panel sizes are an approximation.
        e.bar(skin, 'Acento', .22, right(low), .29, .06, low, start)
        e.bar(frame, 'Humo', 1.06, right(start)-.66, .31, .21, low+.88, start-.29)
        for j in range(10):
            x = 1.11+j*(right(start)-1.82)/9
            e.bar(detail, 'Lino', x-.064, x+.064, .35, .31, low+.83, start-.26)
        skin.face('Pintura', p(.29, .163, start), p(right(start), .163, start),
                  p(right(high), .163, high), p(.29, .163, high))
        for k in range(7):
            a = start+(high-start)*k/7
            b = start+(high-start)*(k+1)/7
            for j in range(6):
                # A pale web separates adjacent openings at every row.
                u = lambda z: .86+j*(right(z)-1.12)/6
                v = lambda z: .21+(j+1)*(right(z)-1.12)/6
                # The vent opening is behind a pitched lip. Avoid a
                # repeated black stripe across the full width of the bank.
                baffles.face('Titanio', p(u(a), .178, a), p(v(a), .178, a),
                             p(v(a+.67), .178, a+.67), p(u(a+.67), .178, a+.67))
                baffles.face('Plata', p(u(a), .483, a+.51), p(v(a), .483, a+.51),
                             p(v(b), .207, b-.03), p(u(b), .207, b-.03))
                baffles.face('Acero', p(u(a), .171, a+.51), p(v(a), .171, a+.51),
                             p(v(a), .483, a+.51), p(u(a), .483, a+.51))
                e.bar(detail, 'Aluminio', u(a), v(a), .47, .28, a+.525, a+.647)
                for x in (u, v):
                    detail.face('Aluminio', p(x(a), .172, a+.51), p(x(a), .483, a+.51),
                                p(x(b), .207, b-.03), p(x(b), .17, b-.03))
                start_edge = u(a)-.325
                end_edge = u(b)-.325
                baffles.face('Pintura', p(start_edge, .471, a), p(start_edge+.325, .471, a),
                             p(end_edge+.325, .239, b), p(end_edge, .239, b))
                baffles.face('Pintura', p(v(a), .471, a), p(v(a)+.324, .471, a),
                             p(v(b)+.324, .239, b), p(v(b), .239, b))
        frame.face('Acento', p(right(low)-.34, .46, low), p(right(low)+.14, .46, low),
                   p(right(high)+.14, .46, high), p(right(high)-.34, .46, high))
        frame.face('Lino', p(right(low)+.14, .46, low), p(right(low)+.14, .046, low),
                   p(right(high)+.14, .046, high), p(right(high)+.14, .46, high))
        e.bar(frame, 'Acento', .03, .61, .47, .015, low, high)
        e.bar(frame, 'Acento', .03, right(high)+.14, .47, .05, high-.31, high+.05)
        for obj in (skin, baffles, frame, detail):
            obj.finish()

    def glass_entry(self):
        e = self.street_edge
        canopy = Part(5, 'Vestíbulo oriental de vidrio')
        mullions = Part(5, 'Near Marcos de la entrada oriental')
        a, b = e.length*.62, e.length-.1
        e.bar(canopy, 'Azul', a, b, .035, -2.63, 0, self.head)
        for j in range(1, 7):
            x = a+j*(b-a)/7
            e.bar(mullions, 'Titanio', x-.032, x+.032, .076, .033, self.sill, self.head)
        e.bar(mullions, 'Humo', a, b, .061, .037, 2.93, 2.99)
        canopy.finish()
        mullions.finish()

    def folded_glass(self):
        e = self.bay
        w = e.length
        bottom, top = self.transfer, self.top
        sheets = Part(2, 'Dos planos de vidrio hacia la bahía')
        frame = Part(3, 'Mid Diagonal y canto de vidrio')
        mullions = Part(3, 'Mid Montantes oscuros')
        vents = Part(3, 'Near Perfiles y travesaños')
        d = self.d['facadeProfile']['projectionM']

        def seam(h):
            return w*(.441+.272*(h-bottom)/(top-bottom))

        def point(t, h, right, out=0):
            # The fold changes width with height. Both sides have returns,
            # physically separated from the recessed diagonal mullion.
            s = seam(h)
            x = s+.24+(w-s-.36)*t if right else .12+(s-.36)*t
            project = (.14+.18*(1-t)) if right else (.23+.91*t)
            return (*e.xy(x, project+out), h)
        for i in range(self.podium, self.tall):
            a, b = self.level(i), self.level(i+1)
            for side in (False, True):
                tone = 'Azul' if side else 'Vidrio'
                for j in range(10):
                    s, t = j/10, (j+1)/10
                    p = lambda u,h,offset=0: point(u, h, side, offset)
                    tint = 'AceroAzul' if (j in (2, 3, 7) and not side) else tone
                    sheets.face(tint, p(s,a), p(t,a), p(t,b), p(s,b))
                    mullions.face('Humo', p(s,a,.035), p(s+.021,a,.035),
                                  p(s+.021,b,.035), p(s,b,.035))
                    vents.face('Acero', p(s,b-.04,.05), p(t,b-.04,.05),
                               p(t,b,.05), p(s,b,.05))
                # Short returns at both sides of the inclined shadow line.
                u = 0 if side else 1
                x, y = seam(a)+(.24 if side else -.24), seam(b)+(.24 if side else -.24)
                flap = (p(u,a), (*e.xy(x, .005),a), (*e.xy(y, .005),b), p(u,b))
                frame.face('Sombra', *flap[::-1 if side else 1])
                u, x = (1, w-.12) if side else (0, .12)
                edge = (p(u,a), (*e.xy(x, 0),a), (*e.xy(x, 0),b), p(u,b))
                frame.face(tone, *edge[::1 if side else -1])
            for f, g, color, proj in ((-.42, -.21, 'Plata', 1.09), (.19, .36, 'Titanio', .37)):
                frame.face(color, (*e.xy(seam(a)+f, proj),a), (*e.xy(seam(a)+g, proj),a),
                           (*e.xy(seam(b)+g, proj),b), (*e.xy(seam(b)+f, proj),b))
        # A flat parapet closes the folded glass against the roof.
        e.bar(sheets, 'Titanio', .11, w-.11, 1.12, 0, top-.47, top+.22)
        for h in (self.level(self.podium+1), self.level(self.tall-2)):
            e.bar(frame, 'Humo', .1, w-.1, d, 0, h-.085, h+.067)
        for obj in (sheets, frame, mullions, vents):
            obj.finish()


def build():
    t = Bank(__file__)
    PALETTE.update(Azul=('Glass','426486'), Plata=('Metal','aab4bb'), AceroAzul=('Glass','324b64'))
    t.setup()
    t.envelope()
    t.entrance_gallery(.51, t.street_edge.length*.613, [3.16, 7.4, 15.84, 19.8])
    t.screens()
    t.glass_entry()
    t.folded_glass()
    t.secondary_walls(True)
    t.plant()
    t.finish()


if __name__ == '__main__':
    build()
