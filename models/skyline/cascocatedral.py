# SPDX-License-Identifier: GPL-3.0-or-later
"""San Felipe #184 · Basílica Metropolitana Santa María la Antigua, 2027-01-01.

.venv-blender/bin/python -B models/skyline/cascocatedral.py
Original geometry © Open PTY contributors, CC BY 4.0. See SOURCES.md.
Plan © OpenStreetMap contributors, ODbL 1.0. Geofabrik Panama 2026-12-26.
Display grade from adjusted Copernicus GLO-30, metres EGM2008.

Only the plan, two levels and roof colour are mapped. The three Commons
views (21882054, 21882010 and 54069181) inform the stone screen, openings,
clock and white tower stages. All dimensions above ground are visual
estimates scaled against the 20.21 m span between the tower returns.
2027-01-01 correction from 827835778133228, 1526386432518274 and
1509218057608266: short pale walls and moulded side portals. Their
extents, bay positions and use, side articulation, rear walls,
roof pitches, hip lines, materials, details behind the bells, steps and
foundation depths are inferred. Sculptures are symbolic. Clock hands,
stone distribution and hardware are illustrative. No image textures.
2027-01-01 revision from the same views: belfry returns, choir spacing,
portal orders, stepped keystone frame, louvre mouldings and shelf relief.
The projections and tonal grouping of stones are visual estimates.
Neither public access nor a continuous
step-free route from the plaza is established by the plan or grade.
"""
import json
from math import cos, dist, pi, sin, sqrt, tau
from pathlib import Path
from random import Random
import subprocess

from shapely import Polygon, box, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

import point as kit
from mathutils.bvhtree import BVHTree

FILE = Path(__file__).resolve()
ROOT = FILE.parents[2]
PLAN = json.loads(FILE.with_suffix('.plan.json').read_text())
SITE = PLAN['regions']['cascocatedral']
X, Z = SITE['base']
OWNER = PLAN['features'][SITE['feature']]
PTS = OWNER['points']
assert OWNER['v'] == 19 and OWNER['tags']['building:levels'] == '2'
# u increases to the viewer's right from the plaza, d into the nave.
A, B = PTS[5], PTS[7]
FX, FZ = [(a+b)/2 for a, b in zip(A, B)]
S, C = (B[0]-A[0])/dist(A, B), (A[1]-B[1])/dist(A, B)
RING = Polygon([((x-FX)*S-(z-FZ)*C, -(x-FX)*C-(z-FZ)*S) for x, z in PTS])
# Embed the plinth about 16 cm under the lowest perimeter sample. This
# origin is below the displayed street, not a survey elevation at X,Z.
BASE = 12.80
LANDING = .87
GROUPS = ('Foundation and thresholds', 'Nave and rear returns', 'Portals and ashlar',
          'Choir and niches', 'Crest and rose', 'South clock tower', 'North bell tower')
COLORS = {
    'Concrete': dict(Lime='f4f3ed', Ivory='fffdf5', Pearl='d9d9d4', Sill='b1b5b4',
                     Skirt='828e95', Mortar='c8b391', Umber='71583e', Soot='483a2e',
                     Russet='ae8466', Ochre='b08b57', Straw='d2b27d', Honey='c29f70',
                     Ash='a18d74', Limestone='e1c99c', Earth='886346', Buff='a7865e',
                     Soffit='73736f', Reveal='9e9d96', Sand='b89667',
                     BronzeStone='9e7c65', Tile=OWNER['tags']['roof:colour'][1:],
                     Ridge='d37a51', Eave='773e2b'),
    'Paint': dict(Oak='683720', Walnut='4a261a', Cedar='80432b', Rebate='301d19',
                  Shadow='211e1b', Niche='41332a', Ink='252627'),
    'Metal': dict(Brass='ce9d4e', Copper='8c734f', Lead='41433d', Bell='756343',
                  Patina='51645a', Gilt='f3c866'),
    'Glass': dict(Sea='386071', Slate='294553')
}


def world(u, d):
    return FX+S*u-C*d, FZ-C*u-S*d


def grade(points):
    js = """import { grade } from './scripts/display_grade.mjs'
    import {readFileSync} from 'node:fs'
    console.log(JSON.stringify(JSON.parse(readFileSync(0)).map(p=>grade(...p))))"""
    return json.loads(subprocess.check_output(['node', '--input-type=module', '-e', js],
                                              input=json.dumps(points).encode(), cwd=ROOT))


class Part(kit.Part):
    """Local axes of a façade, with positive depth always inward."""
    def __init__(self, group, label, center=(0, 0), turn=0):
        super().__init__(group, label)
        self.center = center
        self.cs, self.sn = round(cos(turn*pi/2)), round(sin(turn*pi/2))

    def face(self, color, *vertices):
        def local(u, d, h):
            x, z = world(self.center[0]+u*self.cs-d*self.sn,
                         self.center[1]+d*self.cs+u*self.sn)
            return (x-X, Z-z, h)
        super().face(color, *(local(*p) for p in vertices))

    def panel(self, color, outline, front, back=None, lining=None):
        """Extrude an elevation, preserving through holes and reveal surfaces."""
        poly = orient(outline if isinstance(outline, Polygon) else Polygon(outline))
        assert poly.is_valid and poly.area > 1e-6, self.name
        if not poly.interiors and poly.equals(poly.convex_hull):
            pieces = [poly]
        else:
            pieces = constrained_delaunay_triangles(poly).geoms
        for tri in pieces:
            loop = list(orient(tri).exterior.coords)[:-1]
            self.face(color, *((x, front, z) for x, z in loop))
            if back is not None:
                self.face(lining or color, *((x, back, z) for x, z in reversed(loop)))
        if back is not None:
            assert front < back
            for edge in [poly.exterior, *poly.interiors]:
                for (x, z), (y, w) in zip(edge.coords, edge.coords[1:]):
                    self.face(lining or color, (x, front, z), (x, back, z), (y, back, w), (y, front, w))

    def stroke(self, color, a, b, width, depth, back=None):
        dx, dz = [(j-i)*width/(2*dist(a, b)) for i, j in zip(a, b)]
        x, z = a
        y, w = b
        self.panel(color, [(x+dz, z-dx), (y+dz, w-dx), (y-dz, w+dx), (x-dz, z+dx)], depth, back)

    def turnwork(self, color, u, d, profile, n=10, phase=0, alternate=None):
        rings = [[(u+r*cos(phase+tau*i/n), d+r*sin(phase+tau*i/n), z)
                  for i in range(n)] for z, r in profile]
        self.face(color, *reversed(rings[0]))
        for j, (bottom, top) in enumerate(zip(rings, rings[1:])):
            for i in range(n):
                self.face(alternate if alternate and j%2 else color, bottom[i-1], bottom[i], top[i], top[i-1])
        self.face(color, *rings[-1])


def arc(x, z, r, n=12, span=pi, start=0):
    return [(x+r*cos(start+span*i/n), z+r*sin(start+span*i/n)) for i in range(n+1)]


def opening(x, bottom, spring, r, n=12):
    return Polygon([(x-r, bottom), (x+r, bottom), *arc(x, spring, r, n)])


def band(p, color, x, z, r, width, front, back=None, n=12, span=pi, start=0):
    inside = arc(x, z, r, n, span, start)
    outside = arc(x, z, r+width, n, span, start)
    for i in range(n):
        j = i+1
        a, b, c, e = inside[i], outside[i], outside[j], inside[j]
        p.face(color, *((u, front, h) for u, h in (a, b, c, e)))
        if back is not None:
            for v, w in [(e, a), (b, c)]:
                p.face(color, (v[0], front, v[1]), (v[0], back, v[1]),
                       (w[0], back, w[1]), (w[0], front, w[1]))


def surround(p, color, x, bottom, spring, r, width, front, back):
    band(p, color, x, spring, r, width, front, back)
    for s in (-1, 1):
        u = x+s*(r+width/2)
        p.box(color, u-width/2, u+width/2, front, back, bottom, spring)


def cross(p, x, d, z, h, t, color):
    p.box(color, x-t, x+t, d-t, d+t, z, z+h)
    p.box(color, x-h*.31, x+h*.31, d-t*1.1, d+t*1.1, z+h*.65-t, z+h*.65+t)


def tiers(p, x, d, z, layers):
    for color, width, depth, height in layers:
        p.box(color, x-width/2, x+width/2, d-depth/2, d+depth/2, z, z+height)
        z += height


DOORS = [(-7.55, 4.72, 1.52), (0, 5.09, 2.06), (7.55, 4.72, 1.52)]
# The flanking choir pairs sit outboard of the timber portal axes.
CHOIR = (-8.08, 0, 8.08)
LIGHTS = [(x+offset, 10.22, .61) for x in CHOIR for offset in (-.81, .81)]
NICHE_AXES = (2.19, 4.03, 5.81)
SOUTH_AISLE = (5.09, 59.68, 16.84)
SIDE_SILL = .405
NORTH_SILL = .99


def thresholds():
    p = Part(1, 'Mapped plinth and plaza treads')
    p.prism('Skirt', list(orient(RING).exterior.coords)[:-1], 0, .12)
    for x, _, r in DOORS:
        w = r+.16
        edges = [x-w, x, x+w]
        samples = [y-BASE for y in grade([world(u, .04) for u in edges])]
        # A short, cross-falling toe follows the actual plaza. Even risers
        # diminish the crossfall on each tread until the shared door sill.
        count = 2 if x > 0 else 3
        for i in range(count+1):
            d = .04+.33*i
            end = 1.75 if i == count else d+.33
            heights = [LANDING+(y+.032-LANDING)*(1-i/count) for y in samples]
            for j in range(2):
                a, b = edges[j:j+2]
                h, k = heights[j:j+2]
                p.face('Limestone', (a,d,h), (b,d,k), (b,end,k), (a,end,h))
                p.face('Buff', (a,d,.1), (b,d,.1), (b,d,k), (a,d,h))
            for u, h, s in [(x+w, heights[2], 1), (x-w, heights[0], -1)]:
                vertices = [(u,d,.1), (u,end,.1), (u,end,h), (u,d,h)]
                p.face('Ash', *vertices[::s])
        print('Sill', x, 'grade', [round(y+BASE, 3) for y in samples],
              'risers', count, 'landing', BASE+LANDING)
    p.finish()


def forecourt():
    # Short returns only. Keep the plaza steps and both side bays open.
    # Follow the street grid, letting the tight faces meet the tower skirts.
    for name, east, south, sign in [('South', -1657.0, 1941.16, 1),
                                    ('North', -1656.015, 1905.74, -1)]:
        center = (S*(east-FX)-C*(south-FZ), -C*(east-FX)-S*(south-FZ))
        wall = Part(1, name+' forecourt and capped piers', center)
        detail = Part(1, 'Near '+name+' forecourt relief', center)
        # In these parts u runs north and d west.
        wall.cs = detail.cs = C
        wall.sn = detail.sn = S
        front = 6.32 if sign > 0 else 7.95
        side = 8.72 if sign > 0 else 7.09
        points = [(sign*front*i/3,0) for i in range(3,-1,-1)]
        points += [(0,side*i/3) for i in range(1,4)]
        levels = grade([(east-d,south-u) for u,d in points])
        print(name, 'forecourt grades', [round(g,3) for g in levels])
        for (u,d),g in zip(points,levels):
            z = g-BASE
            wall.box('Lime', u-.19,u+.19,d-.19,d+.19,z-.09,z+1.14)
            rim = [(u+x,d+y,z+1.14) for x,y in
                   [(-.19,-.19),(.19,-.19),(.19,.19),(-.19,.19)]]
            for i in range(4):
                wall.face('Ivory', rim[i-1], rim[i], (u,d,z+1.29))
        for (u,d),(v,e),g,h in zip(points,points[1:],levels,levels[1:]):
            # Sloped shoulders run into the wider piers at each end.
            dx,dy = (0,-1) if d == e else (-sign,0)
            def section(x,y,z):
                return [(x+dx*r,y+dy*r,z-BASE+t) for r,t in
                        [(.17,-.095),(.17,.98),(.105,1.08),
                         (-.105,1.08),(-.17,.98),(-.17,-.095)]]
            a,b = section(u,d,g),section(v,e,h)
            for i in range(6):
                face = [a[i-1],b[i-1],b[i],a[i]]
                wall.face('Pearl' if i in (0,1,5) else 'Ivory', *face[::-sign])
            # Small recessed-looking slots with a raised U-shaped lip.
            x,y,z = (u+v)/2,(d+e)/2,(g+h)/2-BASE+.69
            if d == e:
                detail.box('Reveal', x-.065,x+.065,y-.18,y-.165,z-.06,z+.06)
                band(detail,'Lime',x,z,.069,.044,y-.195,y-.165,8,pi,pi)
            else:
                detail.box('Reveal', x-.18,x+.18,y-.065,y+.065,z-.06,z+.06)
        wall.finish()
        detail.finish()


def timber(p, trim, x, spring, r):
    p.panel('Walnut', opening(x, LANDING-.02, spring, r+.015), 1.69)
    n = 16 if x == 0 else 12
    for i in range(n):
        a, b = x-r+2*r*i/n+.009, x-r+2*r*(i+1)/n-.009
        top = lambda u: spring+sqrt(r*r-(u-x)**2)
        trim.panel(('Oak', 'Cedar', 'Oak', 'Walnut', 'Oak')[i%5],
                   [(a, LANDING), (b, LANDING), (b, top(b)), (a, top(a))], 1.663)
        for z in (1.29, 2.61, 3.94, 5.16):
            if z < min(top(a), top(b))-.08:
                trim.panel('Copper', arc((a+b)/2, z, .034, 6, tau)[:-1], 1.636)
    trim.box('Rebate', x-.033, x+.033, 1.59, 1.67, LANDING, spring+r)
    for s in (-1, 1):
        band(trim, 'Brass', x+s*.17, 2.26, .078, .033, 1.565, 1.65, 10, tau)
        trim.box('Copper', x+s*.17-.04, x+s*.17+.04, 1.54, 1.67, 2.31, 2.4)


def masonry(p, wall, start, count, step, dark=False):
    rng = Random(184+count)
    # Group adjacent stones into uneven runs, with occasional contrasting
    # inclusions. The weathered crest has a separate, darker range.
    stone = ('Umber', 'Earth', 'Earth', 'Umber', 'Buff', 'Umber') if dark else (
        'Buff', 'Limestone', 'Honey', 'Straw', 'Earth', 'Russet', 'Ochre', 'Honey')
    tones = Random(140348509+count)
    field = ('Earth', 'Umber') if dark else ('Honey', 'Sand', 'Buff', 'Ochre')
    for i in range(count):
        h = start+i*step
        a = -11-rng.random()
        tone = tones.choice(field)
        while a < 10.5:
            if tones.random() < .31:
                tone = tones.choice(field)
            b = a+rng.uniform(.57, 1.21)
            block = box(a+.012, h+.012, b-.012, h+step-.012)
            for piece in get_parts(wall.intersection(block)):
                if piece.area > .009 and piece.geom_type == 'Polygon':
                    accent = rng.choice(stone)
                    p.panel(accent if tones.random() < .27 else tone,
                            piece.simplify(.007), 1.016+rng.random()*.023)
            a = b


def central_key(mid, trim, y):
    # 21882010 shows a rectangular head returning down over the arch.
    # Splay the feet along the extrados and step each order toward the plaza.
    for part, color, w, top, front, back in [
            (mid, 'Umber', .98, .84, .435, 1.08),
            (mid, 'Honey', .87, .76, .315, .48),
            (trim, 'Buff', .78, .69, .246, .35),
            (trim, 'Straw', .70, .62, .192, .28)]:
        # The lower ends turn inward where the arch meets the key.
        lip = .30 + (w-.70)*.24
        part.panel(color, [(-w,y+top), (w,y+top), (w,y+.4), (w-.22,y+.22),
                           (lip,y+.34), (lip,y+.20+lip), (-lip,y+.20+lip),
                           (-lip,y+.34), (.22-w,y+.22), (-w,y+.4)], front, back)
    mid.panel('Ochre', [(-.19,y), (.19,y), (.34,y+.54), (-.34,y+.54)], .16, 1.08)
    trim.panel('Honey', [(-.115,y+.055), (.115,y+.055), (.23,y+.41),
                         (-.23,y+.41)], .118, .19)


def frontage():
    p = Part(3, 'Two storeys with cut-through portal and choir reveals')
    mid = Part(3, 'Mid Archivolts and alternating voussoirs')
    trim = Part(3, 'Near Clavos, door boards and archivolt beads')
    stone = Part(3, 'Near Dressed courses around openings')
    wall = box(-10.79, .11, 10.79, 13.08)
    for x, h, r in DOORS:
        wall = wall.difference(opening(x, -.1, h, r))
        timber(p, trim, x, h, r)
        surround(mid, 'Umber', x, .13, h, r, .19, .72, 1.065)
        surround(trim, 'Straw', x, .14, h, r+.19, .22, .79, 1.07)
        for j in range(15):
            ang = j*pi/15+.005
            band(trim, ('Ochre', 'Straw', 'Honey')[j%3], x, h, r+.20, .20,
                 .766, n=2, span=pi/15-.01, start=ang)
        for k, color in enumerate(('Limestone', 'Soot', 'Buff')):
            surround(trim, color, x, .18, h, r+.04+.061*k, .045, .65-.035*k, .73)
        for s in (-1, 1):
            u = x+s*(r+.195)
            mid.box('Earth', u-.27, u+.27, .52, 1.06, h-.12, h+.025)
            mid.box('Buff', u-.24, u+.24, .56, 1.04, .19, 1.21)
        y = h+r
        if x == 0:
            # A stepped outer order returns to the jambs. Keep its inner
            # arris outside the whole timber opening, including the arch.
            surround(mid, 'Buff', x, 1.21, h, r+.41, .092, .635, 1.08)
            surround(trim, 'Honey', x, 1.21, h, r+.41, .046, .575, .66)
            for sign in (-1, 1):
                tiers(trim, sign*(r+.26), .756, h+.025,
                      [('Honey',.48,.55,.07), ('Buff',.56,.62,.063)])
            central_key(mid, trim, y)
            continue
        mid.panel('Ochre', [(x-.14,y-.03), (x+.14,y-.03), (x+.30,y+.56),
                            (x-.30,y+.56)], .53, 1.04)
        trim.panel('Limestone', [(x-.08,y+.1), (x+.08,y+.1), (x+.15,y+.45),
                                 (x-.15,y+.45)], .49)
    for x, h, r in LIGHTS:
        wall = wall.difference(opening(x, 8.29, h, r))
        p.panel('Sea' if x < 0 else 'Slate', opening(x, 8.26, h, r+.018), 1.61)
        surround(mid, 'Earth', x, 8.28, h, r, .106, .812, 1.07)
        band(trim, 'Straw', x, h, r+.106, .066, .748, 1.06)
        for k in range(1, 6):
            y = 8.29+k*.412
            trim.box('Lead', x-r, x+r, 1.49, 1.62, y-.026, y+.026)
        for u in (x-.22, x+.22):
            trim.box('Copper', u-.024, u+.024, 1.50, 1.61, 8.29, 10.76)
    for x in CHOIR:
        mid.turnwork('Buff', x, .79, [(8.22,.19), (8.48,.137), (10.05,.137),
                                       (10.12,.184), (10.23,.196)], 10)
        mid.box('Umber', x-1.55, x+1.55, .49, 1.11, 8.11, 8.30)
        mid.box('Straw', x-1.66, x+1.66, .57, 1.07, 7.96, 8.11)
    p.panel('Mortar', wall, 1.06, 1.89)
    masonry(stone, wall, .1, 31, .42)
    for part in (p, mid, trim, stone):
        part.finish()


def niche(mid, fine, x, y, r, statue=True):
    h = y+3.27*r
    mid.panel('Niche', opening(x, y, h, r), .899)
    surround(fine, 'Buff', x, y, h, r, .089, .677, 1.05)
    band(mid, 'Umber', x, h+.155, r*.98, .083, .45, 1.07)
    band(fine, 'Honey', x, h+.155, r*.98+.043, .066, .365, .49)
    for sign in (-1, 1):
        u = x+sign*(r+.045)
        mid.box('Buff', u-.082, u+.082, .408, 1.07, h+.045, h+.155)
        fine.box('Honey', u-.105, u+.105, .32, .47, h+.103, h+.155)
    # A tapered corbel bears the two lips of the shelf.
    mid.panel('Ochre', [(x-r,y-.19), (x-r*.34,y-.51), (x+r*.34,y-.51),
                         (x+r,y-.19)], .46, 1.07)
    tiers(mid, x, .69, y-.20, [('Buff',2*r+.12,.62,.08), ('Umber',2*r+.23,.74,.12)])
    fine.box('Sand', x-r-.108,x+r+.108,.297,.34,y-.067,y-.021)
    fine.box('Earth', x-.15,x+.15,.42,1.065,y-.555,y-.49)
    if not statue:
        return
    # Symbolic drapery and poses only, without attributing identities.
    d = .65
    pose = (round(abs(x)) + int(x < 0) + int(y)) % 3
    lean = (pose-1)*.115*r
    fine.turnwork('BronzeStone', x, d, [(y,(.54+.045*pose)*r), (y+.56*r,.49*r), (y+1.58*r,.36*r),
                  (y+2.31*r,.52*r), (y+2.56*r,.31*r), (y+2.64*r,.14*r)], 7)
    fine.turnwork('Buff', x+lean, d, [(y+2.57*r,.13*r), (y+2.91*r,.31*r),
                  (y+3.21*r,.27*r), (y+3.34*r,.09*r)], 7)
    for s in (-1, 1):
        elbow = (x+s*r*.48, y+1.83*r)
        fine.stroke('Buff', (x+s*r*.39,y+2.35*r), elbow, r*.22, d-.36*r, d)
        fine.stroke('Sand', elbow, (x+lean,y+2.08*r+s*lean*3),
                    r*.21, d-r*(.55+s*.05), d-.25*r)
        fine.stroke('Earth', (x+s*r*.38,y+.06*r), (x+s*r*.13+lean,y+1.65*r),
                    .034, d-.49*r, d-.15*r)


def colonnade():
    p = Part(4, 'Stone string courses and projecting cornice')
    mid = Part(4, 'Mid Paired orders and corbelled niches')
    fine = Part(4, 'Near Robes, fluting and diamond carving')
    for z, wide, color, depth, size in [
            (7.69, 10.4, 'Earth', .69, .17), (7.86, 10.42, 'Umber', .49, .14),
            (11.58, 10.4, 'Honey', .65, .31), (11.89, 10.45, 'Earth', .46, .17),
            (12.06, 10.46, 'Soot', .28, .24), (12.3, 10.4, 'Umber', .47, .16),
            (12.46, 9.95, 'Buff', .72, .48), (12.94, 9.97, 'Umber', .49, .24)]:
        (p if color in ('Soot','Umber') else mid).box(color, -wide, wide, depth, 1.54, z, z+size)
    for s in (-1, 1):
        for x in (3.05*s, 5.03*s, 9.87*s):
            mid.box('Earth', x-.32, x+.32, .63, 1.12, .16, 7.77)
            tiers(mid, x, .56, .15, [('Umber',.91,.89,.45), ('Buff',.8,.86,1.32),
                  ('Earth',.9,.94,.22), ('Limestone',.82,.8,.14)])
            shaft = [(2.28+i*.42, .313-i*.004) for i in range(12)]
            mid.turnwork('Buff', x, .53, shaft, 10, alternate='Honey')
            mid.turnwork('Sand', x, .53, [(6.85,.274), (6.93,.321), (7.01,.30),
                                          (7.16,.398), (7.21,.398)], 12)
            tiers(mid, x, .54, 7.21, [('Buff',.86,.88,.12), ('Earth',1.02,1.07,.14),
                  ('Buff',.8,.83,.34), ('Umber',1.04,1.06,.29), ('Sand',.87,.91,.11)])
            for z, w, depth in [(7.17,.83,.92), (7.32,1.09,1.18), (8.02,1.14,1.21)]:
                fine.box('Sand', x-w/2,x+w/2,.54-depth/2,.54+depth/2,z,z+.056)
            for h in (1.22, 7.65):
                w = .29 if h < 2 else .15
                fine.panel('Earth', [(x-w,h), (x,h-w), (x+w,h), (x,h+w)], .11)
                fine.panel('Honey', [(x-w*.6,h), (x,h-w*.6), (x+w*.6,h), (x,h+w*.6)], .09)
            if abs(x) > 9:
                continue
            mid.turnwork('Ochre', x, .56, [(8.2,.32), (8.43,.235), (11.29,.205),
                                            (11.42,.32)], 12)
            for i in range(5):
                ang = -pi/2+(i-2)*.52
                dx, dy = .22*cos(ang), .22*sin(ang)
                fine.turnwork('Straw', x+dx, .56+dy, [(8.53,.029), (11.27,.028)], 5)
            tiers(mid, x, .55, 11.42, [('Buff',.79,.84,.15), ('Umber',.96,1.08,.23),
                  ('Ochre',.82,.9,.28), ('Earth',1.02,1.09,.24), ('Soot',1.12,1.2,.18)])
        niche(mid, fine, s*4.03, 3.13, .438)
        for x in NICHE_AXES:
            niche(mid, fine, s*x, 8.86, .365)
        # Broken centre cornice drops down on either side of the key.
        for i, color in enumerate(('Earth','Honey','Umber')):
            x, y = 1.56+.125*i, 7.25-.125*i
            depth = .25+.115*i
            part = mid if i < 2 else fine
            part.box(color, min(s*x,s*2.69), max(s*x,s*2.69), depth,1.08,y,y+.125)
            part.box(color, s*x-.061,s*x+.061,depth-.017,1.09,y,8.035)
        for j in range(5):
            x, y = s*(6.19+j*.681), 7.191
            if j%2:
                fine.panel('Buff', [(x-.296,y),(x,y-.218),(x+.296,y),(x,y+.218)], .845,1.08)
                fine.panel('Straw', [(x-.204,y),(x,y-.125),(x+.204,y),(x,y+.125)], .816)
            else:
                band(fine, 'Ochre', x,y,.142,.089,.81,1.052,10,tau)
                for a in (0,pi/3,2*pi/3):
                    dx, dz = .157*cos(a), .157*sin(a)
                    fine.stroke('Umber',(x-dx,y-dz),(x+dx,y+dz),.032,.864)
    for j in range(-18, 19):
        x = j*.532
        fine.panel('Earth', [(x-.21,11.735), (x,11.609), (x+.21,11.735), (x,11.861)], .62)
        fine.panel('Straw', arc(x, 11.735, .075, 6, tau)[:-1], .61)
    for part in (p, mid, fine):
        part.finish()


def crest():
    p = Part(5, 'Scalloped pediment and summit cross')
    mid = Part(5, 'Mid Broken coping, oculus and crest niches')
    fine = Part(5, 'Near Rose tracery, finials and weathered blocks')
    side = [(6.3,13.04), (6.94,13.28), (7.28,13.76), (7.38,14.42),
            (7.28,15.07), (6.94,15.54), (6.33,15.83), (5.54,15.97),
            (4.99,16.11), (4.18,16.68), (3.48,17.57), (2.91,17.62),
            (2.34,17.54), (1.77,17.58), (1.18,17.84), (.76,18.28), (0,18.64)]
    outline = side+[(-u,h) for u,h in side[-2::-1]]
    rose = Polygon(arc(0, 14.51, .86, 24, tau)[:-1])
    wall = Polygon(outline).difference(rose)
    p.panel('Earth', wall, 1.06, 2.05)
    masonry(fine, wall, 13.04, 14, .406, True)
    for a, b in zip(outline, outline[1:]):
        mid.stroke('Soot', a, b, .145, .81, 2.13)
    p.panel('Shadow', rose, 1.58)
    band(mid, 'Buff', 0, 14.51, .855, .16, .73, 1.08, 24, tau)
    band(fine, 'Umber', 0, 14.51, 1.015, .089, .64, 1.04, 24, tau)
    fine.panel('Ash', arc(0,14.51,.23,16,tau)[:-1], .77, 1.60)
    for i in range(24):
        a = i*tau/24
        fine.stroke('Sill', (.2*cos(a),14.51+.2*sin(a)), (.88*cos(a),14.51+.88*sin(a)),
                    .036, .88, 1.0)
    for s in (-1, 1):
        for u, h in [(2.92,17.61), (5.51,15.98)]:
            mid.turnwork('Umber', s*u, 1.48, [(h-.13,.21), (h+.18,.12),
                         (h+.37,.224), (h+.56,.13), (h+.69,.045)], 8)
        niche(mid, fine, s*2.13, 13.51, .407)
        niche(mid, fine, s*4.01, 13.51, .397, s > 0)
    niche(mid, fine, 0, 16.26, .444, False)
    cross(p, 0, 1.37, 18.51, 1.05, .077, 'Gilt')
    for part in (p, mid, fine):
        part.finish()


def side_portal(p, trim, u, lo, h, r, cut):
    # The dark leaves sit inside the cut aisle, ahead of the solid nave.
    # Keep the sill exposed all the way across the first order of mouldings.
    mid = Part(2, 'Mid '+p.name+' side portal', p.center)
    mid.cs,mid.sn = p.cs,p.sn
    p.panel('Ink', cut, .242)
    p.box('Ivory', u-r-.17,u+r+.17,-.154,.25,.20,lo)
    surround(p,'Pearl',u,lo,h,r,.17,-.11,.10)
    surround(mid,'Lime',u,lo,h,r+.17,.24,-.18,.06)
    band(trim,'Ivory',u,h,r+.27,.093,-.255,-.16)
    band(trim,'Pearl',u,h,r+.41,.07,-.095,.03)
    for s in (-1,1):
        x = u+s*(r+.49)
        mid.box('Lime',x-.15,x+.15,-.205,.035,.18,h+r+.65)
        mid.box('Pearl',x-.21,x+.21,-.246,.02,.17,lo+.43)
        tiers(trim,x,-.116,h+r+.33,[
            ('Pearl',.36,.31,.11),('Ivory',.45,.365,.095)])
        tiers(mid,u+s*(r+.305),-.121,h-.14,[
            ('Pearl',.71,.34,.093),('Ivory',.76,.41,.098),
            ('Lime',.72,.37,.084)])
    tiers(mid,u,-.14,h+r+.58,[
        ('Pearl',3.74,.36,.12),('Lime',3.88,.44,.16),
        ('Ivory',4.04,.52,.107)])
    trim.box('Shadow',u-.028,u+.028,.201,.25,lo,h+r)
    for z in (lo+.63,lo+1.91,h-.12):
        trim.box('Lead',u-r,u+r,.214,.246,z-.033,z+.033)
    mid.finish()


def nave():
    body = Part(2, 'Nave and stepped north return')
    # The two re-entrant corners are retained all the way to the eaves.
    footprint = Polygon([(-16.52,5.06),(16.81,5.06),(16.81,33.09),
                         (19.74,33.09),(19.74,49.99),(21.43,49.99),
                         (21.43,59.68),(-16.52,59.68)])
    body.prism('Lime', list(orient(footprint).exterior.coords)[:-1], .09, 9.04, 'Tile')
    body.box('Lime', -10.82, 10.82, 1.85, 5.15, .14, 11.95)
    body.box('Lime', -9.39, 9.39, 5.14, 54.72, 8.76, 11.94)
    hip = Part(2, 'Terracotta hips, aisle slopes and eaves')
    tile = Part(2, 'Near Courses of fired roof tile')
    for s in (-1, 1):
        # The stepped north edge breaks the aisle slope in three places.
        spans = [(5.08,59.69,17.0)] if s < 0 else [
            (5.08,33.09,17.30), (33.09,49.99,20.21), (49.99,59.69,21.91)]
        for a, b, w in spans:
            quad = [(s*9.33,a,10.94),(s*w,a,9.23),(s*w,b,9.23),(s*9.33,b,10.94)]
            hip.face('Tile', *quad[::s])
            hip.face('Eave', *[(s*w,a,9.01), (s*w,b,9.01), quad[2], quad[1]][::s])
            hip.face('Pearl', *[(s*9.33,a,9.01),(s*9.33,b,9.01),
                                (s*w,b,9.01),(s*w,a,9.01)][::s])
            for d, sign in ((a,s),(b,-s)):
                if d == 59.69 or sign == s:
                    hip.face('Pearl', *[(s*9.33,d,9.02), (s*w,d,9.02),
                                        (s*w,d,9.23), (s*9.33,d,10.94)][::sign])
            rows = round((w-9.33)/.42)
            for j in range(1, rows):
                u = s*(9.33+(w-9.33)*j/rows)
                h = 10.94-1.71*j/rows
                tile.face('Ridge', *[(u,a,h+.012),(u+s*.037,a,h+.012),
                                     (u+s*.037,b,h+.012),(u,b,h+.012)][::s])
        for j in range(1,23):
            t = j/23
            u, a, b, h = s*9.48*t, 10-8.09*t, 46.7+8.09*t, 14.59-2.57*t
            tile.face('Ridge', *[(u,a,h+.014),(u+s*.044,a,h+.014),
                                 (u+s*.044,b,h+.014),(u,b,h+.014)][::s])
        hip.face('Tile', *[(0,10,14.59),(s*9.48,1.91,12.02),
                          (s*9.48,54.79,12.02),(0,46.7,14.59)][::s])
        u = s*9.39
        hip.box('Eave', u-.10,u+.10, 1.91,54.79, 11.79,12.02)
    hip.face('Tile', (-9.48,1.91,12.02),(9.48,1.91,12.02),(0,10,14.59))
    hip.face('Tile', (9.48,54.79,12.02),(-9.48,54.79,12.02),(0,46.7,14.59))
    hip.box('Ridge', -.14,.14,9.99,46.71,14.51,14.71)
    hip.face('Tile', (-9.35,54.70,10.94), (9.35,54.70,10.94),
             (9.35,59.69,9.23), (-9.35,59.69,9.23))
    hip.box('Eave', -9.35,9.35,59.51,59.69,9.01,9.23)
    for s in (-1, 1):
        hip.face('Pearl', *[(s*9.33,54.70,10.94), (s*9.33,59.69,9.23),
                            (s*9.33,59.69,10.94)][::-s])
    hip.box('Eave', -9.48,9.48,54.58,54.8,11.81,12.04)
    body.finish()
    hip.finish()
    tile.finish()
    for s, name, spans in [(-1, 'South', [SOUTH_AISLE]),
                           (1, 'North', [(5.09,33.09,17.14),(33.09,49.99,20.05),
                                         (49.99,59.68,21.74)])]:
        for i,(a,b,w) in enumerate(spans):
            center = (s*w, (a+b)/2)
            p = Part(2, f'{name} aisle {i+1}', center, s)
            trim = Part(2, f'Near {name} drip moulds {i+1}', center, s)
            v = (b-a)/2
            wall = box(-v,.14,v,9.035)
            skirt = box(-v,.13,v,1.89)
            trim.box('Pearl', -v,v,-.086,.11,8.66,8.89)
            trim.box('Ivory', -v,v,-.146,.12,8.89,9.03)
            n = round((b-a)/7)
            for j in range(n):
                u = s*(-v+(j+.5)*2*v/n)
                door = i == 0 and j == 0
                sill = SIDE_SILL if s < 0 else NORTH_SILL
                lo, h, r = (sill,4.31+sill-SIDE_SILL,1.19) if door else (4.92,6.84,.69)
                cut = opening(u,lo,h,r,12 if door else 8)
                wall = wall.difference(cut)
                if door:
                    skirt = skirt.difference(cut)
                    side_portal(p,trim,u,lo,h,r,cut)
                    continue
                p.panel('Slate', cut, .242)
                surround(trim, 'Pearl', u, lo, h, r, .143, -.114, .12)
                trim.box('Ivory', u-r-.16, u+r+.16, -.154,.25,lo-.125,lo)
                for k in (-1,0,1):
                    x = u+k*r*.47
                    trim.box('Lead', x-.026,x+.026,.168,.254,lo,h+.82*r)
            p.panel('Lime', wall, 0, .379)
            p.panel('Skirt', skirt, -.045, .117)
            p.finish()
            trim.finish()
    rear = Part(2, 'Mid Rear wall plinth and drip edge', (0,59.68), 2)
    rear.box('Skirt', -21.72,16.82,-.022,.2,.14,2.09)
    rear.box('Pearl', -21.74,16.84,-.026,.27,8.84,9.04)
    rear.finish()


def dial(mid, fine, clock):
    z = 18.45
    mid.panel('Ivory' if clock else 'Pearl', arc(0,z,1.055,24,tau)[:-1], -3.012)
    band(mid, 'Ivory', 0, z, 1.05, .118, -3.168, -2.96, 24, tau)
    if not clock:
        return
    band(fine, 'Sill', 0, z, .956, .022, -3.036, n=36, span=tau)
    numerals = ('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')
    for i, text in enumerate(numerals):
        a = i*tau/12
        def radial(t, r):
            return t*cos(a)+r*sin(a), z-t*sin(a)+r*cos(a)
        for j, letter in enumerate(text):
            t = (j-(len(text)-1)/2)*.126
            offsets = {'I':[(0,0)], 'V':[(0,-.055),(0,.055)],
                       'X':[(-.05,.05),(.05,-.05)]}[letter]
            for low, high in offsets:
                fine.stroke('Ink', radial(t+low,.633), radial(t+high,.862), .033, -3.053)
        fine.stroke('Ink', radial(0,.894), radial(0,.945), .025, -3.055)
    for a, length, width in [(1.21,.86,.05), (1.96,.58,.089)]:
        mid.stroke('Ink', (-.13*sin(a), z-.13*cos(a)),
                   (length*sin(a), z+length*cos(a)), width, -3.113-width, -3.03)
    mid.panel('Brass', arc(0,z,.091,10,tau)[:-1], -3.22, -3.11)


def louvre_frame(mid, fine, z, top, r, d, upper):
    # The narrow vertical strips and returned sill sit outside the vent.
    # The second stage carries the broader projecting head below the dial.
    extent = r+.37
    for sign in (-1, 1):
        x = sign*extent
        mid.box('Ivory', x-.11,x+.11,d-.146,d+.051,z-.84,top+.47)
        u = x+sign*.085
        fine.box('Pearl', u-.036,u+.036,d-.215,d-.12,z-.72,top+.24)
        for h in (z-.83,top+.21):
            fine.box('Pearl', x-.16,x+.16,d-.243,d+.03,h,h+.127)
            fine.box('Ivory', x-.19,x+.19,d-.29,d+.03,h+.127,h+.181)
    overhang = .43 if upper else .23
    for part, color, width, depth, lo, hi in [
            (mid, 'Pearl', .09, .195, .39, .608),
            (fine, 'Sill', overhang-.07, .267, .55, .608),
            (mid, 'Ivory', overhang, .342, .608, .718),
            (fine, 'Ivory', overhang+.062, .374, .718, .779)]:
        w = extent+width
        part.box(color, -w,w,d-depth,d+.045,top+lo,top+hi)
    if upper:
        fine.box('Ivory', -.082,.082,d-.228,d+.04,top+.13,top+.42)
    mid.box('Pearl', -extent-.18,extent+.18,d-.243,d+.04,z-.98,z-.83)
    fine.box('Ivory', -extent-.26,extent+.26,d-.36,d+.045,z-.901,z-.824)
    fine.box('Sill', -extent-.12,extent+.12,d-.29,d+.04,z-1.045,z-.98)
    mid.panel('Pearl', [(-.92,z-.98), (-.71,z-1.19), (-.43,z-1.24),
                        (-.34,z-1.33), (.34,z-1.33), (.43,z-1.24),
                        (.71,z-1.19), (.92,z-.98)], d-.174, d+.04)


def tower_face(group, center, side, name):
    p = Part(group, name+' open bell arch', center, side)
    mid = Part(group, 'Mid '+name+' pilasters and bell', center, side)
    fine = Part(group, 'Near '+name+' mouldings and louvres', center, side)
    if side != 2:
        clock = group == 6 and side == 0
        dial(mid, fine, clock)
        lower = -3.42 if group == 7 and side != 0 else -3.268
        for z, r, d, arched in [(6.47,.743,lower,False), (14.15,.82 if clock else .44,-3.005,not clock)]:
            top = z+1.56
            mid.panel('Shadow', opening(0,z,top,r) if arched else box(-r,z,r,top), d)
            if arched:
                band(fine, 'Ivory', 0, top, r, .11, d-.134, d+.05)
            for i in range(10):
                h = z+.07+.152*i
                fine.box('Lead', -r,r,d-.077,d+.02,h,h+.041)
            louvre_frame(mid, fine, z, top, r, d, z > 11)
    for sign in (-1, 1):
        x = sign*2.655
        mid.box('Ivory', x-.219,x+.219,-3.127,-2.91,11.41,20.42)
        for z in (11.82,14.15,16.14,20.07):
            fine.box('Pearl', x-.282,x+.282,-3.228,-2.925,z,z+.167)
            fine.box('Ivory', x-.3,x+.3,-3.264,-2.939,z+.167,z+.228)
    # The four wall sections meet chamfer piers. Keep daylight across the
    # complete octagon, including the arch soffit, even in the far mesh.
    shape = box(-1.73,21.03,1.73,27.36).difference(opening(0,22.14,24.92,.899))
    # Shadowed inner returns and ceiling stay behind the open arch.
    p.panel('Lime', shape, -2.657, -2.062, lining='Reveal')
    mid.box('Sill', -1.06,1.06,-3.042,-2.05,21.95,22.15)
    surround(mid, 'Ivory', 0,22.15,24.92,.899,.145,-2.954,-2.657)
    surround(fine, 'Pearl', 0,22.15,24.92,1.044,.112,-2.835,-2.642)
    mid.panel('Sill', arc(0,26.41,.302,16,tau)[:-1], -2.679)
    band(fine, 'Ivory', 0,26.41,.30,.127,-2.798,-2.63,16,tau)
    for sign in (-1, 1):
        x = sign*1.472
        mid.box('Pearl', x-.222,x+.222,-2.854,-2.611,21.18,26.83)
        mid.box('Ivory', x-.157,x+.157,-3.009,-2.812,21.28,26.74)
        fine.box('Ivory', x-.25,x+.25,-3.069,-2.61,21.52,21.702)
        fine.box('Pearl', x-.25,x+.25,-3.054,-2.602,25.66,25.782)
        fine.box('Ivory', x-.27,x+.27,-3.115,-2.61,25.782,25.842)
    mid.box('Oak', -1.04,1.04,-2.31,-1.63,24.59,24.86)
    mid.turnwork('Bell', 0,-1.775,[(23.69,.269),(23.16,.426),(22.91,.564),
                 (22.91,.64),(23.05,.68),(23.22,.537),(23.81,.39),
                 (24.017,.266),(24.127,.103),(24.626,.095)], 10)
    fine.turnwork('Patina', 0,-1.775,[(22.965,.676),(23.063,.704),(23.126,.638)], 12)
    fine.turnwork('Lead', 0,-1.775,[(22.59,.088),(22.7,.162),(22.8,.074),(23.71,.061)], 8)
    for i in range(-6, 7):
        x = i*.237
        fine.box('Ivory', x-.063,x+.063,-2.93,-2.655,26.967,27.177)
    for part in (p, mid, fine):
        part.finish()


def octagon(a, b):
    return [(-b,-a), (b,-a), (a,-b), (a,b), (b,a), (-b,a), (-a,b), (-a,-b)]


def tower(group, u, name):
    center = (u, 1.855)
    p = Part(group, name+' stepped limewashed base', center)
    mid = Part(group, 'Mid '+name+' dentil ledges and pinnacles', center)
    trim = Part(group, 'Near '+name+' cornice fillets', center)
    # Slightly unequal OSM tower bases share a common upper section.
    width = 3.44 if u < 0 else 3.59
    for color, w, d, lo, hi in [
            ('Skirt',width,3.69,.1,1.64), ('Lime',width-.192,3.244,1.61,11.08),
            ('Ivory',width-.011,3.53,11.06,11.53), ('Lime',2.99,2.99,11.5,20.69),
            ('Ivory',3.32,3.32,20.62,21.13)]:
        p.box(color,-w,w,-d,d,lo,hi)
    for z, w, d, h, color in [
            (1.62,width-.115,3.47,.141,'Sill'), (10.87,width-.09,3.391,.195,'Pearl'),
            (11.51,width-.022,3.52,.113,'Pearl'), (20.393,3.167,3.167,.245,'Pearl'),
            (21.09,3.44,3.44,.09,'Ivory')]:
        mid.box(color,-w,w,-d,d,z,z+h)
    for z,w in [(10.72,3.30),(11.165,3.448),(20.269,3.14),(20.746,3.37)]:
        trim.box('Ivory',-w,w,-w,w,z,z+.086)
    for side, direction in enumerate(('Plaza','Right','Nave','Left')):
        tower_face(group, center, side, name+' '+direction)
        pier = Part(group, name+' cut corner '+direction, center, side)
        pier.prism('Pearl', [(1.73,-2.657),(2.657,-1.73),(2.13,-1.59),(1.59,-2.13)],
                   21.116,27.35)
        pier.finish()
        # Continue the paired pilasters onto both edges of each bevel.
        # Width along chamfer, projection normal to the 45-degree face.
        corner = Part(group, 'Mid '+name+' chamfer orders '+direction, center, side)
        for sign in (-1,1):
            for color, half, projection, lo, hi in [
                    ('Lime',.164,.125,21.23,26.84), ('Ivory',.106,.217,21.37,26.84),
                    ('Ivory',.21,.258,21.52,21.702), ('Ivory',.24,.302,25.66,25.842)]:
                ring = [(2.1935+(t+q)/sqrt(2), -2.1935+(t-q)/sqrt(2))
                        for t,q in [(sign*.434-half,projection),(sign*.434+half,projection),
                                    (sign*.434+half,-.04),(sign*.434-half,-.04)]]
                corner.prism(color, ring, lo, hi)
        corner.finish()
    # Line the underside of the lowest continuous cornice (26.833 m).
    p.face('Soffit', *((x,y,26.81) for x,y in reversed(octagon(2.24,1.62))))
    for color, a, b, lo, hi in [('Ivory',2.962,1.89,27.16,27.53), ('Pearl',2.647,1.68,27.49,28.57),
                                ('Ivory',2.781,1.74,28.54,28.73)]:
        p.prism(color, octagon(a,b), lo,hi)
    for z,a,b in [(21.22,2.806,1.86),(26.833,2.798,1.81),(27.29,3.063,1.89),
                  (27.621,2.896,1.789),(28.414,2.736,1.766)]:
        mid.prism('Ivory', octagon(a,b), z,z+.115)
    for x,y in octagon(2.382,1.47):
        mid.box('Lime', x-.231,x+.231,y-.231,y+.231,28.69,29.23)
        mid.turnwork('Pearl', x,y,[(29.18,.379),(29.759,.037)],4,pi/4)
        trim.box('Ivory', x-.29,x+.29,y-.29,y+.29,29.183,29.285)
    p.turnwork('Lime', 0,0,[(28.68,2.72),(32.605,.311)],8,pi/8)
    mid.turnwork('Pearl', 0,0,[(32.45,.47),(32.61,.49),(32.76,.176)],8,pi/8)
    cross(p, 0,0,32.50,1.90,.059,'Lead')
    for part in (p, mid, trim):
        part.finish()


def verify_levels(triangles):
    """Probe the same sight lines after the distance bake's cm rounding."""
    perimeter = [world(*RING.exterior.interpolate(i).coords[0]) for i in range(int(RING.length))]
    probes = [(x+offset, .06) for x, _, r in DOORS for offset in (.12-r, 0, r-.12)]
    heights = grade([world(*point) for point in probes]+perimeter)
    assert BASE+.12 < min(heights) and max(heights) < BASE+1.91
    print('Grade range', round(min(heights),3), round(max(heights),3))
    a,b,w = SOUTH_AISLE
    side_d = a+(b-a)/(2*round((b-a)/7))
    side = [side_d+delta for delta in (-1.33,-1.08,0,1.08,1.33)]
    ground_side = grade([world(-w-.154,d) for d in side])
    corners = (-25,25)
    eyes = [(u,-32,g+1.65-BASE) for u,g in
            zip(corners,grade([world(u,-32) for u in corners]))]
    print('South sill', BASE+SIDE_SILL, 'above display grade',
          [round(BASE+SIDE_SILL-g,3) for g in ground_side])
    previous = 0
    for lod, label in enumerate(('far','mid','near')):
        vertices, faces = {}, []
        for tri, _, _, level in triangles:
            if level > lod:
                continue
            pts = [tuple(round(a*100)/100 for a in v) for v in tri] if lod < 2 else tri
            assert len(set(pts)) == 3
            faces.append([vertices.setdefault(v,len(vertices)) for v in pts])
        local = []
        for x,y,h in vertices:
            east, north = x+X-FX, y+FZ-Z
            local.append((S*east+C*north,-C*east+S*north,h))
        tree = BVHTree.FromPolygons(local, faces, all_triangles=True)
        def forward(x, h):
            return tree.ray_cast((x,-5,h), (0,1,0))[0]
        for x, _, _ in DOORS:
            assert 1.57 < forward(x,3).y < 1.71
        if lod:
            # Both obliques must reach the stepped head and the keystone
            # below it. Check the louvre face remains behind both lintels.
            for eye in eyes:
                for u,h,d in [(0,7.38,.118 if lod == 2 else .16),
                              (.56,7.71,.192 if lod == 2 else .315)]:
                    hit = tree.ray_cast(eye,(u-eye[0],d-eye[1],h-eye[2]))[0]
                    assert abs(hit.y-d) < .012
            for x in (-13.56,13.73):
                for z in (6.47,14.15):
                    face = forward(x,z+.8).y
                    assert face-forward(x,z+2.22).y > .24
                    assert face-forward(x,z-.93).y > .14
        for x, h, _ in LIGHTS:
            assert 1.59 < forward(x,9.7).y < 1.63
            # Look up past each projecting niche into both halves of the pair.
            for sign in (-1,1):
                hit = tree.ray_cast((x-sign*.4, .41, h-.16), (sign*.4,1,.38))[0]
                assert 1.59 < hit.y < 1.63
        for sign in (-1,1):
            for gap in (1.625,6.405):
                assert 1 < forward(sign*gap,10.22).y < 1.08
        for x in (-13.56,13.73):
            assert forward(x,22.43) is None and forward(x,25.15) is None
            # Both plaza corners must see over the beam, through the full
            # reveal to the chamber wall or (nearer tower) the ceiling.
            for eye in eyes:
                ray = (x-eye[0],31.2,24.95-eye[2])
                head = tree.ray_cast(eye,ray)[0]
                assert head.y > .7 and head.z > 26
                if x*eye[0] > 0:
                    assert abs(head.z-26.81) < .01
            assert tree.ray_cast((x-4,1.855,25.48),(1,0,0))[0] is None
            if lod:
                assert -.4 < forward(x,23.8).y < -.2
        for i, ((u,d), ground) in enumerate(zip(probes, heights)):
            toe = tree.ray_cast((u,d,3), (0,0,-1))[0]
            sill = tree.ray_cast((u,1.38,3), (0,0,-1))[0]
            assert .02 < BASE+toe.z-ground < .045 and abs(sill.z-LANDING) < .001
            count = 2 if DOORS[i//3][0] > 0 else 3
            for j in range(1,count+1):
                tread = tree.ray_cast((u,d+.33*j,3), (0,0,-1))[0]
                assert abs(tread.z-(toe.z+(LANDING-toe.z)*j/count)) < .012
            assert 1.57 < forward(u,2.9).y < 1.71
        for d,g in zip(side,ground_side):
            edge = tree.ray_cast((-w-.13,d,1.5),(0,0,-1))[0]
            assert abs(edge.z-SIDE_SILL) < .006 and BASE+.20 < g < BASE+edge.z
            if abs(d-side_d) < 1.19:
                inside = tree.ray_cast((-w+.10,d,1.5),(0,0,-1))[0]
                door = tree.ray_cast((-w-2,d,2),(1,0,0))[0]
                assert abs(inside.z-edge.z) < .006 and .15 < door.x+w < .26
        height = max(p[2] for p in local)
        assert min(p[2] for p in local) == 0 and abs(height-34.4) < .0001
        assert previous < len(faces)
        previous = len(faces)
        print(label, previous, 'triangles')
    print('Placement', X, Z, BASE, round(height,4))


def build():
    kit.active()
    assert kit.bpy.app.background and kit.bpy.app.version[:3] == (5,3,1)
    kit.LAT, kit.LON, kit.ANGLE = 8.97-Z/110601, -79.52+X/109967, 0
    kit.BLEND, kit.GLB = FILE.with_suffix('.blend'), FILE.with_suffix('.glb')
    assert not kit.BLEND.is_symlink() and not kit.GLB.is_symlink()
    kit.TITLE = SITE['title']
    kit.CREDIT = ('Original geometry © Open PTY contributors, CC BY 4.0. Plan © OpenStreetMap '
                  'contributors, ODbL 1.0. Grade from modified Copernicus GLO-30. See SOURCES.md.')
    kit.PALETTE = {k:(group, v) for group, values in COLORS.items() for k, v in values.items()}
    kit.setup()
    scene = kit.bpy.context.scene
    scene['Survey'] = __doc__
    scene['Origin'] = f'{BASE} m EGM2008 | X east | Y north | Z up'
    scene['BaseMetres'] = BASE
    scene['Primary OSM feature'] = SITE['feature']
    for i, title in enumerate(GROUPS, 1):
        kit.COLS[i].name = f'{i:02} {title}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location, view.view_distance = (0,0,13), 84
    thresholds()
    forecourt()
    nave()
    frontage()
    colonnade()
    crest()
    tower(6,-13.56,'South')
    tower(7,13.73,'North')
    kit.save_reopen()
    triangles = list(kit.geometry())
    verify_levels(triangles)
    kit.export(triangles)


if __name__ == '__main__':
    build()
