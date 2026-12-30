"""PH Villa del Mar. Original model of the banded tower beside the hotel."""
# SPDX-License-Identifier: CC0-1.0
from shapely import Polygon

from balboa_kit import PALETTE, Part
from balboa_rectangles import AvenueBlock


class Villa(AvenueBlock):
    def carve_drive(self):
        # The observed barrier is beside the bank at the east end of the
        # dark half. The bay stops at a shadow wall. No route is implied.
        e = self.street_edge
        a, b = e.length*.665, e.length*.891
        pocket = Polygon([e.xy(a,0), e.xy(b,0), e.xy(b,-7.18), e.xy(a,-7.18)])
        self.lobby = self.lobby.difference(pocket)
        assert self.lobby.is_valid
        self.drive = (a, b)

    def parking(self):
        e, h = self.street_edge, self.sill
        a, b = self.drive
        shade = Part(5, 'Entrada vehicular bajo el paño oscuro')
        arm = Part(5, 'Mid Barrera y paso de vehículos')
        trim = Part(5, 'Near Franjas de barrera')
        e.bar(shade, 'Titanio', a-.44, b+.37, .17, -7.08, self.head-.49, self.head)
        e.bar(shade, 'Sombra', a+.03, b-.03, -7.07, -7.17, h, self.head-.49)
        e.bar(shade, 'Rampa', a-.14, b+.14, .27, -7.15, h+.01, h+.065)
        for s in (a+.21, b-.68):
            e.bar(arm, 'Ocre', s, s+.4, -.5, -1.07, h+.045, h+1.43)
            e.bar(trim, 'Titanio', s+.04, s+.36, -.45, -.57, h+.96, h+1.34)
        e.bar(arm, 'Marfil', a+.62, b-.49, -.57, -.72, h+1.15, h+1.29)
        for j in range(5):
            x = a+.8+(b-a-1.32)*j/5
            e.panel(trim, 'Coral', x, x+.39, -.548, h+1.15, h+1.29)
        for s in (a+.12, b-.24):
            e.bar(trim, 'Borde', s, s+.12, .19, -6.78, h+.067, h+.084)
        for obj in (shade, arm, trim):
            obj.finish()

    def low_front(self):
        e = self.street_edge
        w = e.length
        band = Part(2, 'Dos paños del zócalo')
        panes = Part(3, 'Mid Placas azules y amarillas')
        joint = Part(3, 'Near Juntas del frente')
        seam = w*.48
        z = self.head
        for a, b, color, d in ((.06, seam, 'Océano', .35), (seam, w-.06, 'Sombra', .29)):
            e.bar(band, color, a, b, d, 0, z, self.transfer)
        # The dark half has thin horizontal slots. The west half has short
        # warm strips with alternating lengths, next to the cross street.
        pitch = (self.transfer-z)/9
        for i in range(9):
            h = z+i*pitch
            e.bar(panes, 'Acero', seam+.12, w-.14, .32, .29, h, h+.11)
            e.bar(joint, 'Aluminio', seam+.11, w-.15, .42, .30, h+.11, h+.16)
            e.panel(panes, 'Humo', .07, seam-.01, .38, h, h+.069)
            if i in (0, 2, 4, 6):
                e.bar(band, 'Acento', .09, seam*(.72 if i%4 == 2 else .51), .39, .35,
                      h+.072, h+pitch-.055)
        for k in range(1, 8):
            x = .08+k*(seam-.09)/8
            e.panel(joint, 'Humo', x-.022, x+.022, .407, z, self.transfer)
        for obj in (band, panes, joint):
            obj.finish()

    def residential(self):
        e = self.bay
        w = e.length
        z, roof = self.transfer, self.top
        frame = Part(2, 'Marco blanco hacia la bahía')
        core = Part(3, 'Pilastras y mirador central')
        ledges = Part(4, 'Mid Galerías a ambos lados')
        glazing = Part(4, 'Mid Paños y petos')
        detail = Part(4, 'Near Aluminio y remates')
        l, r = w*.31, w*.69
        proj = self.d['facadeProfile']['projectionM']
        for a, b in ((.13, .84), (w-.84, w-.13)):
            e.bar(frame, 'Pintura', a, b, 1.27, -.012, z, roof+.61)
        e.bar(frame, 'Pintura', .12, w-.12, 1.27, 0, roof-.34, roof+.61)
        for a, b in ((.87, l), (r, w-.87)):
            e.bar(core, 'Sombra', a, b, .06, 0, z, roof-.37)
        # Project the central enclosed bay and chamfer its corners back to
        # the two shadowed side galleries. Keep the slab undersides visible.
        e.bar(core, 'Vidrio', l, r, 1.04, 0, z, roof-.36)
        for x, sign in ((l, -1), (r, 1)):
            e.panel(core, 'Retranqueo', x-.17, x+.17, 1.06, z, roof-.33)
            a, b = (e.xy(x, 1.04), e.xy(x+sign*.74, .08))[::sign]
            core.face('Humo', (*a, z), (*b, z), (*b, roof-.36), (*a, roof-.36))
        for n in range(self.podium, self.tall):
            h, up = self.level(n), self.level(n+1)
            e.bar(ledges, 'Pintura', .82, w-.82, proj, 0, h-.14, h+.164)
            e.bar(ledges, 'Lino', l, r, proj-.048, 1.02, h+.164, h+.48)
            e.panel(glazing, ('Azul', 'Vidrio', 'Humo')[n%3], l+.09, r-.09, 1.062,
                    h+.49, up-.16)
            for j in range(1, 5):
                t = l+j*(r-l)/5
                e.bar(detail, 'Aluminio', t-.029, t+.029, 1.115, 1.04, h+.48, up-.15)
            for a, b in ((.86, l-.04), (r+.04, w-.86)):
                e.bar(glazing, 'Humo', a, b, proj-.197, proj-.27, h+.19, h+.96)
                e.bar(glazing, 'Aluminio', a, b, proj-.152, proj-.27, h+.96, h+1.03)
                e.panel(glazing, 'Vidrio', a+.19, b-.28, .083, h+.38, up-.18)
                for k in range(1, 4):
                    t = a+k*(b-a)/4
                    e.bar(detail, 'Acero', t-.028, t+.028, proj-.14, proj-.24, h+.18, h+.96)
                    e.panel(detail, 'Aluminio', t-.046, t+.046, .123, h+.21, up-.17)
        for obj in (frame, core, ledges, glazing, detail):
            obj.finish()


def build():
    t = Villa(__file__)
    PALETTE.update(Océano=('Glass', '3b7792'), Azul=('Glass', '517484'))
    t.setup()
    t.carve_drive()
    t.envelope()
    t.parking()
    t.entrance_gallery(9.5, 18.16, [2.56, 5.42, 8.03])
    t.secondary_walls(False)
    t.low_front()
    t.residential()
    t.plant()
    t.finish()


if __name__ == '__main__':
    build()
