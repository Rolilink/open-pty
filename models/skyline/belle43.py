"""PH Belle View · projected OSM footprint and original, editable detail."""
# SPDX-License-Identifier: CC0-1.0
from balboa_kit import Tower


def frontage(tower):
    from balboa_kit import Part

    tower.street()
    e = tower.entrance
    left = (e.length - tower.span) / 2 + .54
    right = e.length - left
    z = tower.level(1) - 1.41
    assert z - .11 > tower.d['frontRiseM'] + 2.25
    p = Part(5, 'Near Celosía de acceso')
    count = max(1, round((right-left)/.16))
    for i in range(count):
        x = left + (i+.5)*(right-left)/count
        e.bar(p, 'Titanio', x-.024,x+.024,.37,-.65,z-.11,z-.04)
    for front in (-.57,.29):
        e.bar(p, 'Titanio',left,right,front,front-.03,z-.04,z-.02)
    p.finish()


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
