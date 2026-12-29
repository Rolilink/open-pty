"""C1, Edificio Balboa 32, Calle 32 Este.

Outline and five tagged levels: © OpenStreetMap contributors, ODbL 1.0.
https://www.openstreetmap.org/way/1093272143/history/3 (2026-11-24).
Projected outline from calle32.plan.json, Geofabrik Panama 2026-12-26.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/

Original schematic architecture. The outline is map evidence, not a survey.
The 16 m height, 6.08 m ground datum, entrance and facade details are estimates.
"""
import json
from math import dist
from pathlib import Path

import bpy
from shapely.geometry import Polygon

from calle32 import Part, ring, build, wall, outward, mix, edges

SITE = 'balboa32'
WAY = 1093272143
GROUND = 6.08
PALETTE = {
    'Stone plinth': ('Concrete', '938473'),
    'Limestone concrete': ('Concrete', 'cfc0a8'),
    'Dark coping': ('Concrete', '877969'),
    'Roof flashing': ('Concrete', '9d9788'),
    'Warm ivory': ('Paint', 'e6ddc9'),
    'Sand render': ('Paint', 'c7b298'),
    'Muted terracotta': ('Paint', 'a8745c'),
    'Deep blue glass': ('Glass', '45626a'),
    'Lobby glass': ('Glass', '273b40'),
    'Bronze frame': ('Metal', '645144'),
    'Window surround': ('Metal', '948b77'),
    'Drain metal': ('Metal', '635f54'),
    'Satin hardware': ('Metal', 'd3b98c'),
}
COLLECTIONS = ('Foundation', 'Five-storey envelope', 'Eave and recessed roof',
               'Glazing', 'Lobby frame and pull', 'Vertical sun breakers',
               'Guardrails and mullions')
STORIES = (0.30, 3.45, 6.45, 9.45, 12.45, 15.45)


def offset_ring(poly, outline, depth):
    inset = list(poly.buffer(-depth, join_style='mitre').exterior.coords)[:-1]
    assert len(inset) == len(outline)
    matched = [min(inset, key=lambda point: dist(vertex, point)) for vertex in outline]
    assert len(set(matched)) == len(outline)
    return matched


def cap(part, finish, border, z, poly, top):
    # The centre sees every edge of this jogged plot. Preserve every wall split.
    centre = poly.centroid.coords[0]
    for _, (p, q) in edges(border):
        assert poly.buffer(1e-8).covers(Polygon((centre, p, q)))
        if not top:
            p, q = q, p
        part.face(finish, (*centre, z), (*p, z), (*q, z))


def openings(edge, floor, width, door):
    if edge == 4 and floor == 0:
        half = door['openingM'] / (2 * width)
        return [(0.07, 0.27, 'window'), (0.5-half, 0.5+half, 'door'),
                (0.73, 0.93, 'window')]
    spans = {
        0: ((.10, .24), (.32, .46), (.54, .68), (.76, .90)),
        1: ((.18, .27), (.46, .55), (.74, .83)),
        2: ((.11, .44), (.54, .87)),
        4: ((.07, .43), (.54, .90)),
    }
    if floor == 0 and edge in (0, 1):
        return []
    return [(left, right, 'window') for left, right in spans.get(edge, ())]


def model():
    plan = json.loads(Path(__file__).with_name('calle32.plan.json').read_text())['sites'][SITE]
    door, = plan['doors']
    source = plan['footprints'][door['way']]['p']
    i, j = door['indices']
    assert door['way'] == f'w{WAY}' and mix(source[i], source[j], .5) == tuple(door['centreXZ'])
    sill = round(door['sillM'] - GROUND, 2)
    assert sill == .49 and plan['heightM'] == 16
    outline = ring(SITE, WAY)
    assert len(outline) == 6 and 1.04 < dist(outline[3], outline[4]) < 1.06
    plot = Polygon(outline)
    inside = plot.buffer(1e-8)
    eave_inset = offset_ring(plot, outline, .16)
    roof_inset = offset_ring(plot, outline, .30)
    base = Part(1, 'Continuous 300 mm plinth')
    shell = Part(2, 'Apartment walls and deep opening returns')
    roof = Part(3, 'Stepped eave, coping and recessed roof deck')
    glass = Part(4, 'Sealed recessed windows and entrance')
    entry = Part(5, 'Bronze portal and satin pull')
    shades = Part(6, 'Mid Inset vertical sun breakers')
    near = Part(7, 'Near Loggia guards and window divisions')
    drainage = Part(3, 'Mid Parapet joints and drainage')
    base_border, roof_border = [], []

    for edge, (a, b) in edges(outline):
        width = dist(a, b)
        facade = [openings(edge, floor, width, door) for floor in range(5)]
        cuts = sorted({0, 1} | {t for spans in facade for left, right, _ in spans
                                for t in (left, right)})

        def point(t, depth=0):
            return mix(*outward(a, b, -depth), t)

        def bar(part, finish, left, right, front, back, low, high):
            footprint = [point(left, front), point(right, front),
                         point(right, back), point(left, back)]
            assert inside.covers(Polygon(footprint))
            part.prism(finish, footprint, low, high)

        _, (ea, eb) = list(edges(eave_inset))[edge]
        _, (ra, rb) = list(edges(roof_inset))[edge]
        inside_width = dist(ra, rb)

        def roof_bar(finish, centre, size, front, back, low, high):
            left, right = centre-size/(2*inside_width), centre+size/(2*inside_width)
            a1, b1 = outward(ra, rb, -front)
            a2, b2 = outward(ra, rb, -back)
            footprint = [mix(a1,b1,left), mix(a1,b1,right),
                         mix(a2,b2,right), mix(a2,b2,left)]
            assert inside.covers(Polygon(footprint))
            drainage.prism(finish, footprint, low, high)

        if edge in (0, 1, 2, 4, 5):
            for t in (.25, .50, .75):
                roof_bar('Roof flashing', t, .033, .002, .033, 15.81, 15.986)
        if edge in (0, 1):
            # Low scupper surround and a short grated inlet on the deck side.
            t = .70
            roof_bar('Roof flashing', t, .46, .003, .32, 15.324, 15.375)
            roof_bar('Drain metal', t, .33, .004, .029, 15.384, 15.523)
            for delta in (-.12, -.06, 0, .06, .12):
                roof_bar('Drain metal', t+delta/inside_width, .024,
                         .042, .277, 15.371, 15.399)

        for left, right in zip(cuts, cuts[1:]):
            p, q = point(left), point(right)
            base_border.append(p)
            wall(base, 'Stone plinth', p, q, 0, STORIES[0])
            for section in range(5):
                low, high = STORIES[section:section+2]
                bottom = 1.23 if section == 0 else low+.82
                head = 2.78 if section == 0 else high-.39
                zcuts = [low, sill, bottom, head, high] if section == 0 else [
                    low, low+.15, bottom, head, high]
                span = next((item for item in facade[section]
                             if item[0] <= left and right <= item[1]), None)
                kind = span[2] if span else None
                threshold = sill if kind == 'door' else bottom
                depth = .27 if kind == 'door' else (.88 if edge in (2, 4) else .34)
                finish = ('Muted terracotta' if edge == 3 else
                          'Sand render' if edge in (4, 5) else 'Warm ivory')
                for z1, z2 in zip(zcuts, zcuts[1:]):
                    if not kind or z1 < threshold or z2 > head:
                        material = ('Limestone concrete' if section and z1 == low
                                    else finish)
                        wall(shell, material, p, q, z1, z2)
                        continue
                    s, t = point(left, depth), point(right, depth)
                    assert inside.covers(Polygon((p, q, t, s)))
                    if left == span[0]:
                        wall(shell, finish, p, s, z1, z2)
                    if right == span[1]:
                        wall(shell, finish, t, q, z1, z2)
                    if z1 == threshold:
                        shell.face('Limestone concrete', (*p, z1), (*q, z1), (*t, z1), (*s, z1))
                    if z2 == head:
                        shell.face('Limestone concrete', (*p, z2), (*s, z2), (*t, z2), (*q, z2))
                    wall(glass, 'Lobby glass' if kind == 'door' else 'Deep blue glass',
                         s, t, z1, z2)

            ep, eq = mix(ea, eb, left), mix(ea, eb, right)
            rp, rq = mix(ra, rb, left), mix(ra, rb, right)
            roof_border.append(rp)
            roof.face('Limestone concrete', (*p, 15.45), (*q, 15.45), (*eq, 15.52), (*ep, 15.52))
            wall(roof, 'Dark coping', ep, eq, 15.52, 15.68)
            roof.face('Limestone concrete', (*ep, 15.68), (*eq, 15.68), (*q, 15.78), (*p, 15.78))
            wall(roof, 'Limestone concrete', p, q, 15.78, 16)
            roof.face('Dark coping', (*p, 16), (*q, 16), (*rq, 16), (*rp, 16))
            wall(roof, 'Limestone concrete', rq, rp, 15.32, 16)

        for section, spans in enumerate(facade):
            lo, hi = STORIES[section:section+2]
            bottom = 1.23 if section == 0 else lo+.82
            head = 2.78 if section == 0 else hi-.39
            for left, right, kind in spans:
                centre = (left+right)/2
                if kind == 'door':
                    jamb = .065/width
                    for x, y in ((left, left+jamb), (right-jamb, right)):
                        bar(entry, 'Bronze frame', x, y, .085, .265, sill, head-.07)
                    bar(entry, 'Bronze frame', left, right, .085, .265, head-.07, head)
                    bar(entry, 'Bronze frame', centre-.024/width, centre+.024/width,
                        .19, .265, sill, head-.071)
                    pull = centre+.20/width
                    bar(entry, 'Satin hardware', pull-.016/width, pull+.016/width,
                        .15, .215, 1.39, 1.72)
                    continue

                depth = .88 if edge in (2, 4) else .34
                bar(near, 'Window surround', centre-.025/width, centre+.025/width,
                    depth-.055, depth-.006, bottom+.017, head-.017)
                if edge in (2, 4):
                    jamb = .05/width
                    for x, y in ((left+jamb, left+2*jamb), (right-2*jamb, right-jamb)):
                        bar(shades, 'Window surround', x, y, depth-.070, depth-.012,
                            bottom+.026, head-.026)
                    bar(shades, 'Window surround', left+2*jamb, right-2*jamb,
                        depth-.077, depth-.014, head-.089, head-.042)
                if section and edge in (2, 4):
                    # Solid side blades and inset rails leave the plot edge clear.
                    for x in (left+.11/width, right-.20/width):
                        bar(shades, 'Limestone concrete', x, x+.09/width,
                            .075, .66, bottom+.023, head-.023)
                    bar(near, 'Bronze frame', left+.025/width, right-.025/width,
                        .23, .275, lo+1.13, lo+1.185)
                    for x in (left+.34/width, centre, right-.34/width):
                        bar(near, 'Bronze frame', x-.019/width, x+.019/width,
                            .237, .268, bottom+.017, lo+1.129)

    cap(base, 'Stone plinth', base_border, 0, plot, False)
    cap(roof, 'Limestone concrete', roof_border, 15.32, Polygon(roof_inset), True)
    for part in (base, shell, roof, glass, entry, shades, near, drainage):
        part.finish()
    scene = bpy.context.scene
    scene['Origin'] = 'Calle 32 plan | +X NW | -Y street | Z up in authoring coordinates'
    scene['Ground datum m'] = GROUND
    scene['Entrance'] = 'Estimated 1.80 m opening | sill 0.49 m local / 6.57 m project'
    scene['Evidence'] = 'OSM w1093272143 v3 | Geofabrik Panama 2026-12-26 | ODbL 1.0'


if __name__ == '__main__':
    build(SITE, PALETTE, COLLECTIONS, model)
