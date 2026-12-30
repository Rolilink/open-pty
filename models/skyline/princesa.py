"""Princesa y Condesa del Mar · projected OSM footprint and original, editable detail."""
# SPDX-License-Identifier: CC0-1.0
from waterfront_kit import Waterfront

from math import cos, pi, sin
from balboa_kit import Part, edges


def shared_arcade(tower):
    """One podium under both wings. Arch spacing and rise are estimates."""
    stone = Part(5, 'Pórtico común · arcos y pilares')
    returns = Part(5, 'Mid Intradós y retornos del pórtico')
    for e in edges(tower.tiers[0][2]):
        if e.u < .68 or e.length < 6:
            continue
        count = max(1, round(e.length/5.6))
        if count % 2 == 0:
            count += 1
        step = (e.length-.64)/count
        for j in range(count+1):
            x = .32+j*step
            e.bar(stone, 'Marfil', x-.20, x+.20, .507, -.01, .14, 2.54)
            e.bar(stone, 'Lino', x-.28, x+.28, .51, .02, 2.36, 2.59)
        for j in range(count):
            center = .32+(j+.5)*step
            def p(k, outer, depth):
                angle = pi*k/16
                x = center+(step*.5-.2+outer*.20)*cos(angle)
                return (*e.xy(x, depth), 2.54+(1.36+.36*outer)*sin(angle))
            for i in range(16):
                stone.face('Marfil', p(i,0,.505), p(i,1,.505), p(i+1,1,.505), p(i+1,0,.505))
                returns.face('Lino', p(i,0,.005), p(i,0,.505), p(i+1,0,.505), p(i+1,0,.005))
                returns.face('Marfil', p(i,1,.505), p(i,1,0), p(i+1,1,0), p(i+1,1,.505))
    assert stone.faces and returns.faces
    stone.finish()
    returns.finish()


def frontage(tower):
    tower.street()
    shared_arcade(tower)
    tower.balconies()


def build():
    tower = Waterfront(__file__)
    tower.setup()
    tower.structure()
    tower.facade()
    frontage(tower)
    tower.plant()
    tower.finish()


if __name__ == '__main__':
    build()
