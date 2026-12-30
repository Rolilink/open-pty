"""Torre BAC · projected OSM footprint and original, editable detail."""
# SPDX-License-Identifier: CC0-1.0
from balboa_kit import Tower


def frontage(tower):
    from balboa_kit import Part, edges, cos, sin, pi, wall

    tower.street(bank=True)
    e = tower.entrance
    a,b = (e.length-tower.span)/2, (e.length+tower.span)/2
    top = tower.level(1)-.44
    p = Part(5, 'Mid Frente curvo del autocajero')
    # A return on each wing and a thin trim under the red face.
    for side,base in ((-1,a+.26),(1,b-.26)):
        q = [e.xy(base+side*.66*sin(i*pi/16),-.19+.66*cos(i*pi/16)) for i in range(9)]
        for i in range(8):
            u,v = (q[i],q[i+1]) if side>0 else (q[i+1],q[i])
            wall(p,'Acento',u,v,top-.98,top+.04)
            wall(p,'Marfil',u,v,top-.99,top-.94)
        for j in range(2):
            x = base-side*(.53+j*.36)
            e.bar(p,'Marfil',x-.054,x+.054,.46,.43,top-.77,top-.22)
    p.finish()
    # White slab returns bound the dark parking openings at the low podium.
    fascia = Part(4, 'Mid Franjas continuas del podio')
    for start,end,shape in tower.tiers:
        if start == 0 or start >= 3:
            continue
        for edge in edges(shape):
            if edge.length > 1.6:
                edge.bar(fascia,'Marfil',.08,edge.length-.08,.37,.02,
                         tower.level(end)-.61,tower.level(end)-.14,False)
    fascia.finish()


def build():
    tower = Tower(__file__)
    tower.setup()
    tower.structure()
    tower.facade()
    frontage(tower)
    tower.plant()
    tower.finish()


if __name__ == '__main__':
    build()
