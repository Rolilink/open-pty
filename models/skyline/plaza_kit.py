"""Common local tools for the two adjacent Plaza Paitilla scenes."""
# SPDX-License-Identifier: CC0-1.0
from shapely import Polygon
from balboa_kit import Tower, cap, edges, wall


class PlazaSite(Tower):
    def __init__(self, filename):
        super().__init__(filename)
        self.profile = self.d['facadeProfile']

    @staticmethod
    def mass(group, p, color, lo, hi, cover='Cubierta'):
        for e in edges(p):
            wall(group,color,e.a,e.b,lo,hi)
        cap(group,p,lo,'Lino',True)
        cap(group,p,hi,cover)

    def footprint(self, row):
        return Polygon([(x-self.x,self.z-z) for x,z in row['p']])

    @staticmethod
    def walk(e, part, x1, x2, d1, d2, z1, z2, y, color):
        """A solid ramp. Edge distances are outward from the base line."""
        ring = [(x1,d1,z1),(x1,d2,z1),(x2,d2,z2),(x2,d1,z2)]
        up = [(*e.xy(s,d),z) for s,d,z in ring]
        low = [(*e.xy(s,d),y) for s,d,z in ring]
        part.face(color,*up)
        part.face('Base',*reversed(low))
        for k in range(4):
            part.face(color,low[k-1],low[k],up[k],up[k-1])

    @staticmethod
    def mullions(edge, frame, z1, z2, depth, spacing, trim='Aluminio'):
        count = max(2,round(edge.length/spacing))
        for j in range(1,count):
            x = edge.length*j/count
            edge.bar(frame,trim,x-.045,x+.045,depth+.11,depth-.04,z1,z2)

    @staticmethod
    def west(p,minimum):
        return [e for e in edges(p) if e.v<-.96 and e.length>minimum]
