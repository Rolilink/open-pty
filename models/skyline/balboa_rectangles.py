"""Shared construction tools for the two neighboring rectangular OSM outlines."""
# SPDX-License-Identifier: CC0-1.0
from balboa_kit import Part, cap, edges, wall
from waterfront_kit import Waterfront
from balboa_planters import planter


class AvenueBlock(Waterfront):
    def __init__(self, filename):
        super().__init__(filename)
        self.base, self.upper = [s for _, _, s in self.tiers]
        self.lobby = self.base.buffer(-2.61, join_style='mitre')
        self.street_edge = max(edges(self.base), key=lambda e: e.u)
        self.bay = max(edges(self.upper), key=lambda e: e.u)
        self.sill = self.d['frontRiseM']
        self.head = self.level(1)-.42
        self.transfer = self.level(self.podium)
        self.top = self.level(self.tall)

    def envelope(self):
        for label, p, lo, hi, material in [
            ('Acceso retirado', self.lobby, 0, self.head, 'Retranqueo'),
            ('Zócalo sobre el vestíbulo', self.base, self.head, self.transfer, 'Sombra'),
            ('Volumen de la torre', self.upper, self.transfer, self.top, 'Vidrio'),
        ]:
            shell = Part(1, label)
            for e in edges(p):
                wall(shell, material, e.a, e.b, lo, hi)
            if p is self.lobby:
                cap(shell, p, 0, 'Base', True)
                cap(shell, self.base.difference(p), self.sill, 'Rampa')
            if p is self.base:
                cap(shell, p.difference(self.lobby), lo, 'Lino', True)
                cap(shell, p.difference(self.upper), hi, 'Cubierta')
            if p is self.upper:
                cap(shell, p, hi, 'Cubierta')
            shell.finish()

    def entrance_gallery(self, start, finish, trees):
        e, z, h = self.street_edge, self.sill, self.head
        canopy = Part(5, 'Marquesina y soportes')
        door = Part(5, 'Mid Cancelería y umbral')
        detail = Part(5, 'Near Macetas y herrajes')
        c = (start+finish)*.5
        e.bar(canopy, 'Pintura', start, finish, .431, -2.78, h-.76, h+.39)
        e.bar(door, 'Cornisa', start, finish, .37, -2.82, h-.85, h-.76)
        for x in (start+.37, finish-.37):
            e.bar(canopy, 'Titanio', x-.17, x+.17, -.09, -.52, 0, h-.83)
        e.bar(door, 'Vidrio', c-2.51, c+2.51, -2.52, -2.7, z, h-.85)
        for j in range(5):
            x = c+(j-2)*1.24
            e.bar(door, 'Aluminio', x-.038, x+.038, -2.45, -2.62, z, h-.85)
        e.bar(door, 'Aluminio', c-2.52, c+2.52, -2.42, -2.55, z+2.33, z+2.42)
        for x in (c-.115, c+.115):
            e.bar(detail, 'Marfil', x-.022, x+.022, -2.36, -2.45, z+.68, z+1.51)
        for corner in edges(self.lobby):
            n = max(2, round(corner.length/1.72))
            for j in range(n):
                x = (j+.5)*corner.length/n
                corner.bar(detail, 'Acero', x-.041, x+.041, .065, -.01, z, h)
        for j, x in enumerate(trees):
            planter(detail, e, x, -.96, z, height=3.47+.27*(j%3), radius=1.33, phase=x)
            for s in (-.58, .58):
                planter(detail, e, x+s, -.31, z, height=1.12, radius=.6, phase=x+s)
        for part in (canopy, door, detail):
            part.finish()

    def secondary_walls(self, office):
        """Side and rear elevations are estimates. Leave the front unobstructed."""
        edge = Part(2, 'Fajas laterales')
        fins = Part(3, 'Mid Retornos y paños secundarios')
        frames = Part(4, 'Near Marcos secundarios')
        for k, (_, n, p) in enumerate(self.tiers):
            for e in edges(p):
                if e.u > .8:
                    continue
                w = e.length
                start = self.podium if k else 1
                bays = max(2, round(w/(1.69 if office else 2.88)))
                for j in range(bays):
                    s = (j+.5)*w/bays
                    e.bar(fins, 'Acero' if office else 'Titanio', s-.042, s+.042, .135, 0,
                          self.level(start), self.level(n))
                for i in range(start, n):
                    h = self.level(i)
                    projection = .21 if office else .37
                    if not k or (i-start)%5 == 0:
                        e.bar(edge, 'Acero' if office else 'Pintura', .025, w-.025, projection, 0,
                              h-.09, h+.23, False)
                    else:
                        e.bar(fins, 'Titanio' if office else 'Lino', .025, w-.025, projection, 0,
                              h-.09, h+.11, False)
                    if k:
                        for j in range(0, bays-1, 3):
                            a = (j+.5)*w/bays
                            e.panel(frames, 'Humo', a+.07, a+w/bays-.07, .02, h+.23, self.level(i+1)-.19)
        for obj in (edge, fins, frames):
            obj.finish()
