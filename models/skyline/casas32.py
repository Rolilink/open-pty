"""Two low buildings on Calle 32 Este, C1.

© OpenStreetMap contributors, ODbL 1.0. Projected footprint and tagged
levels from calle32.plan.json, Geofabrik Panama 2026-12-26.
https://www.openstreetmap.org/way/1093272141/history/2
https://www.openstreetmap.org/way/1093272142/history/2
Both versions dated 2026-11-24.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/

Original schematic architecture. Height, doors and the 6.08 m project
ground datum are estimates. No assumptions about occupancy or use.
"""
import json
from math import dist
from pathlib import Path

import bpy
from shapely.geometry import Polygon

from calle32 import Part, ring, build, wall, outward, mix, edges

SITE = 'casas32'
GROUND = 6.08
PALETTE = {
    'Clay render': ('Paint', 'ac674f'),
    'Chalk render': ('Paint', 'e6dfcd'),
    'Teal returns': ('Paint', '567d75'),
    'Sand trim': ('Concrete', 'ceb199'),
    'Pale trim': ('Concrete', 'd2c8ad'),
    'Clay plinth': ('Concrete', '776356'),
    'Teal plinth': ('Concrete', '586a63'),
    'Roof deck': ('Concrete', 'a69d8b'),
    'Roof flashing': ('Concrete', '9a9484'),
    'Shaded glass': ('Glass', '486365'),
    'Doors': ('Metal', '354845'),
    'Bronze frame': ('Metal', '6b4b37'),
    'Window surround': ('Metal', '958771'),
    'Drain metal': ('Metal', '5e6259'),
    'Satin pull': ('Metal', 'cbb18b'),
}
COLLECTIONS = ('Foundations', 'Walls and opening returns', 'Roof decks and coping',
               'Recessed glazing', 'Entrance frames and hardware',
               'Breeze-block screens', 'Window details')


class Facade:
    def __init__(self, a, b, plot):
        self.a, self.b = a, b
        self.width = dist(a, b)
        self.plot = plot

    def point(self, t, depth=0):
        return mix(*outward(self.a, self.b, -depth), t)

    def face(self, part, finish, left, right, depth, low, high):
        wall(part, finish, self.point(left, depth), self.point(right, depth), low, high)

    def box(self, part, finish, left, right, front, back, low, high):
        corners = [self.point(left, front), self.point(right, front),
                   self.point(right, back), self.point(left, back)]
        assert self.plot.covers(Polygon(corners))
        part.prism(finish, corners, low, high)

    def screen(self, part, finish, left, right, low, high):
        # Four columns by three rows of through-open square-ish cells.
        front, back = .10, .22
        xs = [mix((left,), (right,), t/4)[0] for t in range(5)]
        zs = [low+(high-low)*i/3 for i in range(4)]
        rim = .05/self.width
        for x, y in zip(xs, xs[1:]):
            for u, v in zip(zs, zs[1:]):
                outer = [(x,u), (y,u), (y,v), (x,v)]
                inner = [(x+rim,u+.043), (y-rim,u+.043),
                         (y-rim,v-.043), (x+rim,v-.043)]
                def pts(coords, depth):
                    return [(*self.point(t, depth), z) for t, z in coords]
                pf, pb = pts(outer, front), pts(outer, back)
                hf, hb = pts(inner, front), pts(inner, back)
                border = (u == low, y == right, v == high, x == left)
                for i in range(4):
                    j = (i+1)%4
                    part.face(finish, pf[i], pf[j], hf[j], hf[i])
                    part.face(finish, pb[j], pb[i], hb[i], hb[j])
                    part.face(finish, hf[i], hf[j], hb[j], hb[i])
                    if border[i]:
                        part.face(finish, pf[j], pf[i], pb[i], pb[j])


def cap(part, material, border, centre, z, top):
    for _, (p, q) in edges(border):
        if not top:
            p, q = q, p
        part.face(material, (*centre, z), (*p, z), (*q, z))


def spans_for(front, party, level, width, door_width):
    if party:
        return []
    if front and level == 0:
        half = door_width / (2*width)
        return [(.09,.34,'screen'), (.5-half,.5+half,'door'), (.66,.91,'window')]
    if front:
        return [(.10,.33,'window'), (.385,.615,'window'), (.67,.90,'window')]
    return [(.23,.33,'window'), (.66,.76,'window')] if width > 20 else [
        (.13,.40,'window'), (.60,.87,'window')]


def building(plan, door, outline, shared):
    footprint = plan['footprints'][door['way']]
    levels = int(footprint['t']['building:levels'])
    tall = levels == 2
    height = levels * 3.2
    name = door['way']
    plot = Polygon(outline)
    inset = list(plot.buffer(-.27, join_style='mitre').exterior.coords)[:-1]
    inset = [min(inset, key=lambda p: dist(p, q)) for q in outline]
    assert len(set(inset)) == 4
    source = footprint['p']
    i, j = door['indices']
    assert dist(mix(source[i], source[j], .5), door['centreXZ']) < 1e-9
    front_edge = 3 if tall else 0
    sill = round(door['sillM'] - GROUND, 2)
    assert sill == .49

    render, reveal, trim, plinth = (
        ('Clay render', 'Clay render', 'Sand trim', 'Clay plinth') if tall else
        ('Chalk render', 'Teal returns', 'Pale trim', 'Teal plinth'))
    base = Part(1, name+' foundation')
    shell = Part(2, name+' walls')
    roof = Part(3, name+' recessed roof')
    glazing = Part(4, name+' sealed glazing and doors')
    entry = Part(5, name+' entrance')
    screens = Part(6, 'Mid '+name+' breeze blocks')
    detail = Part(7, 'Near '+name+' window frames')
    drainage = Part(3, 'Mid '+name+' parapet joints and drainage')
    base_border, deck_border = [], []

    for edge, (a, b) in edges(outline):
        facade = Facade(a, b, plot.buffer(1e-8))
        party = frozenset((a, b)) == shared
        front = edge == front_edge
        face_spans = [spans_for(front, party, floor, facade.width, door['openingM'])
                      for floor in range(levels)]
        cuts = sorted({0, 1} | {t for spans in face_spans for left, right, _ in spans
                                for t in (left, right)})
        ia, ib = inset[edge], inset[(edge+1)%len(inset)]
        inner = Facade(ia, ib, facade.plot)
        if not party:
            half = .018/inner.width
            for t in (.24, .50, .76):
                inner.box(drainage, 'Roof flashing', t-half, t+half,
                          .003, .034, height-.132, height-.015)
        if edge == (1 if tall else 2):
            deck = height-.33
            drain = .29 if tall else .71
            half = .23/inner.width
            inner.box(drainage, 'Roof flashing', drain-half, drain+half,
                      .003, .30, deck+.004, deck+.048)
            half = .157/inner.width
            inner.box(drainage, 'Drain metal', drain-half, drain+half,
                      .004, .029, deck+.058, deck+.172)
            for delta in (-.12, -.06, 0, .06, .12):
                t = drain+delta/inner.width
                half = .012/inner.width
                inner.box(drainage, 'Drain metal', t-half, t+half,
                          .040, .26, deck+.044, deck+.073)
        for left, right in zip(cuts, cuts[1:]):
            p, q = facade.point(left), facade.point(right)
            sp, sq = mix(ia, ib, left), mix(ia, ib, right)
            base_border.append(p)
            deck_border.append(sp)
            if not party:
                wall(base, plinth, p, q, 0, .30)
            for floor, spans in enumerate(face_spans):
                # The shared wall begins at the low building's cap. Below
                # that cap the two volumes form one closed exterior skin.
                if party and floor == 0:
                    continue
                lo = .3 if floor == 0 else 3.2
                bottom = 1.06 if floor == 0 else 4.02
                head = 2.80 if floor == 0 else 5.94
                hi = (floor+1)*3.2
                zs = ([lo, sill, bottom, head, 2.97, 3.08, hi] if floor == 0 else
                      [lo, 3.37, bottom, head, 6.17, 6.28, hi])
                span = next((s for s in spans if s[0]<=left and right<=s[1]), None)
                for z1, z2 in zip(zs, zs[1:]):
                    is_door = span and span[2] == 'door'
                    threshold = sill if is_door else bottom
                    if not span or z1 < threshold or z2 > head:
                        finish = trim if z1 in (2.97, 3.08, 3.2, 6.17, 6.28) else render
                        facade.face(shell, finish, left, right, 0, z1, z2)
                        continue
                    depth = .66 if is_door else (.45 if front else .28)
                    s, t = facade.point(left, depth), facade.point(right, depth)
                    assert facade.plot.covers(Polygon((p,q,t,s)))
                    if left == span[0]:
                        wall(shell, reveal, p, s, z1, z2)
                    if right == span[1]:
                        wall(shell, reveal, t, q, z1, z2)
                    if z1 == threshold:
                        shell.face(trim, (*p,z1), (*q,z1), (*t,z1), (*s,z1))
                    if z2 == head:
                        shell.face(trim, (*p,z2), (*s,z2), (*t,z2), (*q,z2))
                    wall(glazing, 'Doors' if is_door else 'Shaded glass', s, t, z1, z2)
            roof.face(trim, (*p,height), (*q,height), (*sq,height), (*sp,height))
            wall(roof, trim, sq, sp, height-.33, height)

        for floor, spans in enumerate(face_spans):
            bottom, head = (4.02,5.94) if floor else (1.06,2.80)
            for left, right, kind in spans:
                centre = (left+right)/2
                if kind == 'door':
                    frame = 'Bronze frame' if tall else 'Teal returns'
                    jamb = .07/facade.width
                    for u, v in ((left+.002/facade.width,left+jamb),
                                 (right-jamb,right-.002/facade.width)):
                        facade.box(entry, frame, u, v, .10, .63, sill+.014, head-.009)
                    facade.box(entry, frame, left+jamb+.002/facade.width,
                               right-jamb-.002/facade.width, .104, .62, head-.075, head-.009)
                    pull = centre+.38/facade.width
                    facade.box(entry, 'Satin pull', pull-.018/facade.width,
                               pull+.018/facade.width, .585, .667, 1.30, 1.62)
                elif kind == 'screen':
                    # Keep the screen within the recess at every tier.
                    facade.screen(screens, trim, left+.04/facade.width,
                                  right-.04/facade.width, bottom+.08, head-.08)
                else:
                    depth = .45 if front else .28
                    half = .023/facade.width
                    facade.box(detail, 'Window surround', centre-half, centre+half,
                               depth-.07, depth-.015, bottom+.03, head-.03)
                    trim_part = screens if front else detail
                    frame = 'Window surround' if front else 'Bronze frame'
                    for pos in (left+2*half, right-2*half):
                        facade.box(trim_part, frame, pos-half, pos+half,
                                   depth-.077, depth-.018, bottom+.03, head-.03)
                    if front:
                        facade.box(trim_part, frame, left+3*half, right-3*half,
                                   depth-.085, depth-.020, head-.085, head-.04)

    cap(base, plinth, base_border, plot.centroid.coords[0], 0, False)
    cap(roof, 'Roof deck', deck_border, Polygon(inset).centroid.coords[0], height-.33, True)
    for part in (base, shell, roof, glazing, entry, screens, detail, drainage):
        part.finish()


def model():
    plan = json.loads(Path(__file__).with_name('calle32.plan.json').read_text())['sites'][SITE]
    outlines = [ring(SITE, int(door['way'][1:])) for door in plan['doors']]
    shared, = ({frozenset(pair) for _, pair in edges(outlines[0])} &
               {frozenset(pair) for _, pair in edges(outlines[1])})
    for door, outline in zip(plan['doors'], outlines):
        building(plan, door, outline, shared)
    scene = bpy.context.scene
    scene['Origin'] = 'Calle 32 plan | +X NW | -Y street | Z up in authoring coordinates'
    scene['Ground datum m'] = GROUND
    scene['Entrances'] = 'Estimated 1.60 m openings | sill 0.49 m local / 6.57 m project'
    scene['Evidence'] = 'OSM w1093272141 v2 and w1093272142 v2 | Geofabrik Panama 2026-12-26 | ODbL 1.0'


if __name__ == '__main__':
    build(SITE, PALETTE, COLLECTIONS, model)
