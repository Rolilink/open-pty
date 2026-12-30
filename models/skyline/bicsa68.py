"""BICSA · offset waterfront slab, shoulder and bronze crown.
All sections above the podium are interpretive. See bicsa68.sources.json.
"""
# SPDX-License-Identifier: CC0-1.0
from shapely import box, union_all

from balboa_kit import Tower, Part, check, cap, edges, wall


def podium(tower):
    shape = tower.tiers[0][2]
    shell = shape.difference(tower.opening())
    top = tower.level(tower.podium)
    lobby = tower.level(1) - .48
    base = Part(1, 'Basamento y vestíbulo')
    cap(base, shell, 0, 'Base', True)
    cap(base, shape.difference(shell), lobby, 'Cornisa', True)
    for e in edges(shell):
        wall(base, 'Lino', e.a, e.b, 0, lobby)
    for e in edges(shape):
        wall(base, 'Humo', e.a, e.b, lobby, top)
    blocks = [box(*section['rect']) for section in tower.d['masses']]
    cap(base, shape.difference(union_all(blocks)), top, 'Cubierta')
    base.finish()
    rails = Part(2, 'Mid Bandejas de estacionamiento')
    head = Part(2, 'Marcos del ático del basamento')
    for e in edges(shape):
        if e.length < 2:
            continue
        for i in range(1, tower.podium + 1):
            z = tower.level(i)
            e.bar(rails, 'Lino', .1, e.length-.1, .39, .02, z-.48, z+.05)
        for n in range(1, round(e.length/5)):
            x = n*e.length/round(e.length/5)
            e.bar(head, 'Marfil', x-.24, x+.24, .43, .03, tower.level(8), top)
    rails.finish()
    head.finish()
    tower.street()


def wing(tower, section):
    """Build one contiguous section with its own roof and articulated faces."""
    check()
    x0, y0, x1, y1 = section['rect']
    role, last = section['role'], section['levels']
    base, end = tower.level(tower.podium), tower.level(last)
    footprint = box(x0, y0, x1, y1)
    assert tower.lot.covers(footprint.buffer(1.47, join_style='mitre'))
    mass = Part(1, 'Volumen · '+role)
    mass.box(section['glass'], x0, x1, y0, y1, base, end, 'Cubierta')
    frame = Part(2, 'Marcos · '+role)
    spandrel = Part(3, 'Mid Antepechos y sombra · '+role)
    grid = Part(3, 'Near Montantes · '+role)
    bronze = role == 'corona'
    face = role == 'frente'
    for e in edges(footprint):
        w = e.length
        front = e.u > .9
        # Deep, continuous white jambs belong to the low waterfront slab.
        # The bronze finish is concentrated on the recessed high volume.
        if front and face:
            target = tower.level(42)
            for a in (.04, w-1.16):
                e.bar(frame, 'Marfil', a, a+1.12, 1.41, .03, base, target)
            e.bar(frame, 'Marfil', .04, w-.04, 1.41, .03, target-1.12, target)
            e.bar(frame, 'Acento', w*.38, w*.62, .16, .015, base, tower.level(27))
            e.bar(frame, 'Titanio', w*.49, w*.51, .22, .02, tower.level(27), end)
        if role == 'hombro':
            for a in (.12, w-.78):
                e.bar(frame, 'Lino', a, a+.66, .93, .02, base, end)
            if front or abs(e.v)>.9:
                for i in range(1, 4):
                    x = w*i/4
                    e.bar(frame, 'Aluminio', x-.17, x+.17, .56, .05, base, end-.23)
        if bronze:
            tint = 'Acento' if front or e.v>.9 else 'Titanio'
            e.bar(frame, tint, .04, w-.04, .12, .025, base, end)
            e.bar(frame, 'Titanio', .04, .53, .63, .10, base, end)
        for n in range(tower.podium+1, last+1):
            z = tower.level(n)
            color = 'Acento' if bronze and n%4==0 else 'Sombra'
            e.panel(spandrel, color, .06, w-.06, .18 if bronze else .105, z-.12, z+.02)
        count = max(2, round(w/1.92))
        for i in range(1, count):
            x = w*i/count
            e.panel(grid, 'Titanio' if bronze else 'Aluminio', x-.025, x+.025,
                    .19 if bronze else .117, base+.22, end-.21)
        e.bar(frame, 'Acento' if bronze else 'Aluminio', .05, w-.05, .31, .02, end-.35, end)
    if bronze:
        # Roof screen and blade share a datum, without a copied logo.
        height = tower.d['heightM']
        mass.box('Acento', x0+.04, x1-.04, y0+.04, y1-.04, end, height-.5, 'Titanio')
        frame.box('Acero', x0-.75, x0+.22, y0-.6, y1-.15, base, height)
        frame.box('Titanio', x0+.6, x1-.7, y0+.85, y1-1.2, height-.5, height-.18)
    else:
        frame.box('Titanio', x0+2, x1-2, y0+2.5, y1-2.5, end, end+1.6, 'Cubierta')
        if face:
            frame.box('Aluminio', x0+(x1-x0)*.48, x0+(x1-x0)*.48+.46, y0-.38, y0+.33, end, end+5.6)
    for part in (mass, frame, spandrel, grid):
        part.finish()


def build():
    tower = Tower(__file__)
    tower.setup()
    podium(tower)
    for section in tower.d['masses']:
        wing(tower, section)
    tower.finish()


if __name__ == '__main__':
    build()
