"""Pedro Miguel lock companion, Z3 #1584. Provisional (quick) exterior pass.

Build with Python -B and bpy 5.3.1 from the repository root.
Original artwork © Open PTY contributors, CC BY 4.0.
Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
The adjacent plan pins the extract and the individual way versions.
Elevation uses the modified Copernicus WorldDEM-30 surface (EGM2008 metres)
and the existing estimated lock-bank grades. See SOURCES.md and TERRAIN.md
for the original raster versions, terms, attribution and disclaimer.

The supplied observations suggest pale masonry, blue bands, rust-red gables,
flat roofs with dark glazing, corrugated shades and open-sided shelters.
Assignments to ways, heights, layouts, doors and all construction details
are estimates. Geometry is original and uses no image pixels.

2027-01-01 · Fit the estimated turf benches and private service landing
at w854960196 to the displayed bank. Neither is a surveyed access route.
"""
# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
import subprocess
from math import ceil, dist, floor, hypot
from pathlib import Path

from shapely import LineString, Point, Polygon, union_all
from shapely.geometry.polygon import orient
from shapely.ops import split

from cinta import REPO, bar, blend, left, shift, unit
from cinta_host import build

NAME = "pedropatio"
PLAN = json.loads(Path(__file__).with_name("pedromiguel.plan.json").read_text())
EXTRACT = "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
GROUPS = [
    "Terrain fitted foundations", "Masonry and openings", "Open shelters and supports",
    "Roofs and fascias", "Thresholds and entrance shades", "Frames and facade relief",
    "Vent blades and roof seams",
]
COLORS = {
    "Cement": ("Concrete", "a39d8b"), "Step": ("Concrete", "c1bcad"),
    "Ivory": ("Paint", "deddd3"), "Chalk": ("Paint", "edece5"),
    "Stone gray": ("Concrete", "adb5b4"), "Warm gray": ("Paint", "c6bdb1"),
    "Blue band": ("Paint", "2d678a"), "Door steel": ("Metal", "697575"),
    "Shade steel": ("Metal", "45545b"), "Bright trim": ("Metal", "a3aaab"),
    "Vermilion roof": ("Metal", "a65347"), "Galvanized roof": ("Metal", "929b9b"),
    "Navy roof": ("Metal", "3b5361"), "Glazing": ("Glass", "324951"),
    "Louvers": ("Metal", "303b3c"), "Roof membrane": ("Concrete", "b8b8a9"),
    "Bank turf": ("Paint", "819a60"), "Retaining wall": ("Concrete", "918e80"),
    "Coping": ("Concrete", "cac6b8"),
}
# Envelope families are site-level interpretations, with no inferred identities.
# (roof form, wall, trim, roof, eave height, roof rise)
FAMILIES = {
    "gable": ("gable", "Ivory", "Blue band", "Vermilion roof", 4.6, 1.28),
    "flat": ("flat", "Chalk", "Stone gray", "Roof membrane", 3.7, 0),
    "metal": ("shed", "Warm gray", "Shade steel", "Galvanized roof", 3.2, .66),
    "open": ("shed", "Stone gray", "Door steel", "Navy roof", 2.8, .47),
    "utility": ("flat", "Stone gray", "Warm gray", "Roof membrane", 2.8, 0),
}
TREATMENT = {
    "w854960196": "gable", "w854960202": "metal", "w854960205": "flat",
    "w854960211": "gable", "w854960210": "metal", "w1113440696": "flat",
    "w1524319394": "open", "w1524319395": "utility", "w1524319391": "utility",
    "w1524319392": "open", "w1524319393": "metal",
}
COS, SIN = .7460553253, .6658839626
LOCK_X, LOCK_Z = -10173, -5178


def lock_point(u, v):
    return LOCK_X + COS*u + SIN*v, LOCK_Z + SIN*u - COS*v


def lock_coordinates(x, z):
    return COS*(x-LOCK_X) + SIN*(z-LOCK_Z), SIN*(x-LOCK_X) - COS*(z-LOCK_Z)


def bank_sampler(e):
    # Query the project's bank implementation rather than duplicating its deck
    # and lake transitions. Recreate the actual dry strip quad triangulation
    # beside the lock, including the lowered outer lip.
    script = """
import {readFileSync as read} from 'node:fs'
import {makeTerrain} from './src/relief.js'
import {approaches} from './src/banks.js'
import {alongLock} from './src/foundations.js'
const bytes=read('public/relief/heights.bin')
const raw=makeTerrain(JSON.parse(read('public/relief/grid.json')),
  bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
const rows={}
let water=false
approaches({
  tint(value) { water=value===0x417c82 },
  triangle() {},
  quad(...pts) {
    if(water) return
    const [u,v]=alongLock(pts[0][0],pts[0][2])
    if(Math.abs(v)<49.99) return
    rows[[Math.round(u),Math.round(v)]]=pts.map(p=>p[1])
  }
},raw)
console.log(JSON.stringify(rows))
"""
    rows = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", script], cwd=REPO))
    x, z = e.area["base"]

    def height(p):
        u, v = lock_coordinates(x+p[0], z-p[1])
        i, j = 5*floor(u/5), 5*floor(v/5)
        cell = rows.get(f"{i},{j}")
        if cell is None:
            return e.ground(p)
        a, b = (u-i)/5, (v-j)/5
        h00, h10, h11, h01 = cell
        if a >= b:
            bank = h00*(1-a) + h10*(a-b) + h11*b
        else:
            bank = h00*(1-b) + h01*(b-a) + h11*a
        return max(bank, e.ground(p))

    return height


def corridor_masks(e):
    roads = union_all([
        LineString(e.way(ref)).buffer(width/2+.08, join_style=2)
        for ref, width in PLAN["widths"].items()
    ])
    channel = Polygon([e.local(lock_point(u, v))
                       for u, v in ((-195, -50), (220, -50), (220, 50), (-195, 50))])
    # These are pinned viewer rail traces from the same ODbL extract.
    # Keep clear of the entire narrow bed, including the turnout.
    tracks = json.loads((REPO/"public/corridors.json").read_text())
    rail = union_all([
        LineString([e.local(p) for p in pts]).buffer(1.15, join_style=2)
        for tile in ("-6_-3", "-5_-3", "-6_-2", "-5_-2", "-4_-3")
        for kind, _, _, pts, *_ in tracks.get(tile, [])
        if kind == "rail"
    ])
    return roads, channel, rail


def outline(poly):
    return list(orient(poly, sign=1).exterior.coords)[:-1]


def edges(ring):
    return zip(ring, ring[1:]+ring[:1])


def projection(p, axis):
    return p[0]*axis[0] + p[1]*axis[1]


def sample_edges(ring, spacing):
    for a, b in edges(ring):
        n = ceil(dist(a, b)/spacing)
        for i in range(n):
            yield blend(a, b, i/n)


def roof_geometry(part, poly, roof_height, color, split_line):
    # A real underside and full-depth fascia retain the roof profile at far LOD.
    sections = [poly] if split_line is None else split(poly, split_line).geoms
    rings = [outline(section) for section in sections]
    for ring in rings:
        top = [(*p, roof_height(p)) for p in ring]
        bottom = [(x, y, z-.18) for x, y, z in top]
        part.face(color, *top)
        part.face("Shade steel", *reversed(bottom))
        for (a, b), (low_a, low_b) in zip(edges(top), edges(bottom)):
            if split_line is not None and all(split_line.distance(Point(p[:2])) < 1e-6
                                              for p in (a, b)):
                continue
            part.face(color, low_a, low_b, b, a)


def plinth(part, ring, floor_height, ground):
    points = list(sample_edges(ring, .65))
    gaps = []
    for a, b in edges(points):
        lo_a, lo_b = ground(a)-.23, ground(b)-.23
        part.face("Cement", (*a, lo_a), (*b, lo_b), (*b, floor_height(b)),
                  (*a, floor_height(a)))
        for t in (.25, .5, .75):
            gaps.append(blend((lo_a,), (lo_b,), t)[0]-ground(blend(a, b, t)))
    assert max(gaps) < 0, max(gaps)
    part.face("Step", *((*p, floor_height(p)) for p in ring))


class Elevation:
    """One footprint edge, with outward depth measured from the wall face."""
    def __init__(self, a, b, floor_height):
        self.a = a
        self.axis = unit(a, b)
        self.inward = left(self.axis)
        self.length = dist(a, b)
        self.floor = floor_height

    def xy(self, s, out=0):
        return shift(shift(self.a, self.axis, s), self.inward, -out)

    def vertex(self, s, h, out=0):
        x, y = self.xy(s, out)
        # A level bearing can cut across the otherwise sloping floor.
        p = self.xy(s)
        return x, y, h(p) if callable(h) else self.floor(p)+h

    def panel(self, part, mat, s, t, low, high, out=0):
        part.face(mat, self.vertex(s, low, out), self.vertex(t, low, out),
                  self.vertex(t, high, out), self.vertex(s, high, out))

    def surface(self, a, b, start, end):
        return Polygon([self.xy(a, start), self.xy(b, start),
                        self.xy(b, end), self.xy(a, end)])

    def block(self, part, mat, s, t, low, high, start, end):
        p = lambda u, h, d: self.vertex(u, h, d)
        part.face(mat, p(s,high,start), p(s,high,end), p(t,high,end), p(t,high,start))
        part.face(mat, p(t,low,start), p(t,low,end), p(s,low,end), p(s,low,start))
        self.panel(part, mat, s, t, low, high, end)
        part.face(mat, p(s,low,start), p(s,low,end), p(s,high,end), p(s,high,start))
        part.face(mat, p(t,low,end), p(t,low,start), p(t,high,start), p(t,high,end))
        part.face(mat, p(t,low,start), p(s,low,start), p(s,high,start), p(t,high,start))

    def recess(self, part, finish, a, b, sill, head, depth):
        p = self.vertex
        self.panel(part, finish, a, b, sill, head, -depth)
        part.face("Cement", p(a,sill), p(a,sill,-depth), p(a,head,-depth), p(a,head))
        part.face("Cement", p(b,sill,-depth), p(b,sill), p(b,head), p(b,head,-depth))
        part.face("Step", p(a,sill), p(b,sill), p(b,sill,-depth), p(a,sill,-depth))
        part.face("Cement", p(b,head), p(a,head), p(a,head,-depth), p(b,head,-depth))


def hall_bank(part, walls, ground, forbidden):
    # Follow the two gables around the long outer return. Tuck the benches
    # into the rising ground one at a time. Narrow all three near the road.
    upper, _, lower, outer = walls
    assert lower.length > 22 and outer.length > 39 and upper.length > 19

    def section(w, s, tier, drop):
        p = w.xy(s)
        normal = tuple(-v for v in w.inward)
        # Both offsets at a corner share one mitre, including the cap nose.
        if s == 0:
            previous = outer if w is upper else lower
            scale = 1 + projection(previous.inward, w.inward)
            normal = tuple((v-u)/scale for v, u in zip(normal, previous.inward))
        width = .59 + .49*min(1, dist(p, upper.a)/7)
        y = w.floor(p)-drop

        def at(d, h):
            return (*shift(p, normal, d), y+h)

        back, front = tier*width, (tier+1)*width
        foot = shift(p, normal, front)
        bottom = min(ground(foot)-.18, y-.25)
        return [at(back, 0), at(front-.16, -.06), at(front-.16, .025),
                at(front+.055, .025), at(front+.055, -.105), at(front, -.105),
                (*foot, bottom)]

    finishes = ["Bank turf", "Coping", "Coping", "Coping", "Retaining wall",
                "Retaining wall"]
    # Share stations across tiers so the back of each turf shelf meets
    # the face above, even where widths change at the corner.
    stations = []
    for w, stops in ((lower, [3, lower.length]), (outer, [0, 2, 20, outer.length]),
                     (upper, [0, 7, 13, 19])):
        for a, b in zip(stops, stops[1:]):
            count = ceil((b-a)/1.8)
            stations.extend((w, a+(b-a)*i/count) for i in range(count))
    stations.append((upper, 19))
    courses = [(.60, (lower, 3), 19), (1.91, (outer, 2), 13), (3.21, (outer, 20), 7)]
    for tier, (drop, start, end) in enumerate(courses):
        run = stations[stations.index(start):stations.index((upper, end))+1]
        rows = [section(w, s, tier, drop) for w, s in run]
        for a, b in zip(rows, rows[1:]):
            assert not Polygon([p[:2] for p in (a[0], a[3], b[3], b[0])]).intersects(forbidden)
            for i, color in enumerate(finishes):
                part.face(color, a[i], a[i+1], b[i+1], b[i])
            for t in (0, .25, .5, .75, 1):
                x, y, z = blend(a[-1], b[-1], t)
                assert z < ground((x, y))-.05
        # Close exposed returns. Inner skirts meet the continuous foundation
        # or the next retaining face. The toe is buried in the display mesh.
        for row, reverse in ((rows[0], True), (rows[-1], False)):
            foot = (*row[0][:2], min(ground(row[0][:2])-.18, row[0][2]-.25))
            cap = [*row, foot]
            part.face("Retaining wall", *(reversed(cap) if reverse else cap))


def hall_landing(wall, part, ground, forbidden, l, r, head):
    # The floor falls ~32 cm across the opening. Carry one horizontal
    # threshold back to the door, with both jambs and posts on the pad.
    mid = (l+r)/2
    level = max(wall.vertex(s, 0)[2] for s in (l, r))+.024
    pad = Elevation(wall.a, wall.xy(wall.length), lambda p: level)
    front, run, rise = 1.32, .31, .15
    toe = front+3*run
    end = toe+1.60
    a, b = mid-.76, mid+.76
    deck = pad.surface(l-.42, r+.42, 0, front)
    steps = pad.surface(a, b, front, end)
    assert all(not forbidden.intersects(poly) for poly in (deck, steps))
    base = min(ground(p) for poly in (deck, steps) for p in sample_edges(outline(poly), .25))-.16
    part.prism("Retaining wall", outline(deck), base, level, "Step")
    for i in range(3):
        d = front+i*run
        pad.block(part, "Step", a, b, base-level, -(i+1)*rise, d, d+run)

    # Short concrete toe fans back into the crossfall. Stop on the bank,
    # clear of the rail bed. There is no inferred path to a public road.
    def edge(u):
        p = pad.xy(u, end)
        return (*p, ground(p)-.012)

    for i in range(4):
        s, t = a+(b-a)*i/4, a+(b-a)*(i+1)/4
        p, q = edge(s), edge(t)
        u, v = pad.vertex(s, -4*rise, toe), pad.vertex(t, -4*rise, toe)
        assert min(u[2]-ground(u[:2]), v[2]-ground(v[:2])) > .02
        part.face("Step", u, p, q)
        part.face("Step", u, q, v)
        if i == 0:
            part.face("Retaining wall", u, (*u[:2], base), (*p[:2], base), p)
        if i == 3:
            part.face("Retaining wall", v, q, (*q[:2], base), (*v[:2], base))

    shade = 1.10
    wall.block(part, "Navy roof", l-.32, r+.32, head+.11, head+.25, 0, shade)
    for s, rail in ((l-.23, a+.055), (r+.23, b-.055)):
        pad.block(part, "Coping", s-.11, s+.11, 0, .13, .90, 1.12)
        # The post has a level seat and a raked cut against the soffit.
        wall.block(part, "Shade steel", s-.055, s+.055, lambda p: level+.13,
                   head+.11, .955, 1.065)

        # Return both guards to the canopy uprights. The flight ends at
        # the last supported tread before the short apron meets the slope.
        steel = "Shade steel"
        pad.block(part, steel, s-.025, s+.025, 0, 1.0, front-.09, front-.04)
        pad.block(part, steel, rail-.025, rail+.025, 0, 1.0, front-.09, front-.04)
        pad.block(part, steel, rail-.025, rail+.025, -3*rise, 1-3*rise, toe-.09, toe-.04)
        origin = pad.xy(rail, front-.065)
        slope = Elevation(origin, pad.xy(rail, toe-.065),
                          lambda p: level-dist(p, origin)*rise/run)
        for h in (.52, 1.0):
            pad.block(part, steel, s-.022, s+.022, h-.022, h+.022, 0, front-.065)
            pad.block(part, steel, min(s, rail), max(s, rail), h-.022, h+.022,
                      front-.087, front-.043)
            slope.block(part, steel, 0, slope.length, h-.022, h+.022, -.022, .022)
    return pad.floor


def threshold(wall, part, ground, forbidden, a, b):
    # Cut a small solid stepped threshold from the local grade. Leave the
    # mapped corridors clear even when a photo does not resolve the approach.
    mid = (a+b)/2
    rise = wall.floor(wall.xy(mid)) - ground(wall.xy(mid, .45))
    n = min(5, max(1, ceil(rise/.18)))
    if rise > .92:
        return
    run = .28*n
    if forbidden.intersects(wall.surface(a, b, 0, run)):
        return
    for i in range(n):
        d = run-i*.28
        y = -(max(.12, rise)/n)*i
        actual = min(
            ground(wall.xy(s, out))-wall.floor(wall.xy(s))
            for s in (a,(a+b)/2,b) for out in (0,d/2,d)
        )
        wall.block(part, "Step", a, b, min(actual-.12, y-.08), y, d-.28, d)


def facade(wall, parts, family, height, main, ground, forbidden, primary):
    shell, mid, near, trim, entry = parts
    _, color, accent, _, _, _ = FAMILIES[family]
    length = wall.length
    band = .46 if family == "gable" else .23
    cells = max(1, round(length/(3.8 if primary else 4.5)))
    for i in range(cells):
        a, b = length*i/cells, length*(i+1)/cells
        span = b-a
        door = main and i == cells//2
        vent = not door and (family in ("metal", "utility") or (primary and i%3 == 0))
        width = min(span*.70, (2.45 if primary else 1.54) if door else 2.1)
        l, r = (a+b-width)/2, (a+b+width)/2
        sill = 0 if door else (1.48 if vent else .98)
        head = min(height-.28, (3.04 if primary else 2.13) if door else sill+(1.0 if vent else 1.14))
        depth = .31 if door else .18
        fill = "Door steel" if door else ("Louvers" if vent else "Glazing")

        def wall_section(s, t, bottom, top):
            if top <= bottom:
                return
            if bottom < band:
                wall.panel(shell, accent, s, t, bottom, min(band, top))
            if top > band:
                wall.panel(shell, color, s, t, max(bottom, band), top)

        wall_section(a, l, 0, height)
        wall_section(r, b, 0, height)
        wall_section(l, r, 0, sill)
        wall_section(l, r, head, height)
        if primary and door:
            sill = hall_landing(wall, entry, ground, forbidden, l, r, head)
        wall.recess(shell, fill, l, r, sill, head, depth)
        if not door:
            projection_depth = .065
            if forbidden.intersects(wall.surface(l-.055, r+.055, 0, projection_depth)):
                projection_depth = 0
            wall.block(mid, "Step", l-.055, r+.055, sill-.06, sill, -.14, projection_depth)
        for s in (l, r-.049):
            wall.block(mid, accent, s, s+.049, sill, head, -depth, -depth+.046)
        wall.block(mid, accent, l+.05, r-.05, head-.046, head, -depth, -depth+.046)
        if vent:
            for j in range(5 if primary else 4):
                y = sill+.11+j*(head-sill-.18)/5
                wall.block(near, "Bright trim", l+.054, r-.054, y, y+.045, -depth+.012, -.077)
        elif door:
            wall.block(near, "Bright trim", r-.20, r-.16, .91, 1.10, -depth+.015, -depth+.055)
            if not primary:
                threshold(wall, entry, ground, forbidden, l-.055, r+.055)
                if not forbidden.intersects(wall.surface(l-.32, r+.32, 0, .64)):
                    wall.block(entry, "Navy roof", l-.32, r+.32, head+.11, head+.25, 0, .64)
        else:
            for f in ((.33, .67) if family == "flat" else (.50,)):
                s = l+width*f
                wall.block(near, "Bright trim", s-.017, s+.017, sill, head, -depth+.008, -depth+.041)
        if primary and i:
            if not forbidden.intersects(wall.surface(a-.07, a+.07, 0, .087)):
                wall.block(trim, accent, a-.07, a+.07, .46, height-.13, 0, .087)


def terrain_floor(ring, ground, axis, primary):
    samples = list(sample_edges(ring, .5))
    center = sum(projection(p, axis) for p in ring)/len(ring)
    signed = lambda p: projection(p, axis)-center
    if primary:
        # Fit the longitudinal grade of the lock approach. The shallow
        # downhill wing, and the higher bank-facing end, share the same roof.
        start = max(ground(p) for p in samples if signed(p) < -12)
        end = max(ground(p) for p in samples if signed(p) > 12)
        slope = (end-start)/(max(map(signed, ring))-min(map(signed, ring)))
    else:
        slope = 0
    datum = max(ground(p)-slope*signed(p) for p in samples)+.12
    return lambda p: datum+slope*signed(p)


def shelter(parts, walls, floor_height, roof_height, ground, axis):
    slab, posts, mid, near = parts
    # Open perimeter with a short rear windbreak, beams and corner posts.
    back = max(walls, key=lambda w: (w.length, projection(w.a, axis)))
    for w in walls:
        count = max(1, ceil(w.length/4.25))
        for j in range(count):
            s = .22 + (w.length-.44)*j/count
            p = w.xy(s, -.22)
            lower = min(ground(p)-.13, floor_height(p)-.18)
            q = shift(p, w.axis, -.09)
            bar(posts, "Shade steel", q, shift(q, w.axis, .18), .18,
                lower, roof_height(p)-.18)
            bar(mid, "Cement", q, shift(q, w.axis, .18), .21,
                floor_height(p), floor_height(p)+.22)
        a, b = w.xy(.19, -.21), w.xy(w.length-.19, -.21)
        beam = Elevation(a, b, lambda p: roof_height(p)-.18)
        beam.block(posts, "Shade steel", 0, beam.length, -.21, 0, -.088, .088)
    back.block(slab, "Stone gray", .25, back.length-.35, .0, .87, -.19, -.075)
    back.block(near, "Bright trim", .25, back.length-.35, .87, .94, -.22, -.05)


def add_building(e, ref, survey, poly, forbidden, ground):
    primary = ref == "w854960196"
    family = TREATMENT[ref]
    form, wall_color, accent, roof_color, eave, rise = FAMILIES[family]
    is_open = family == "open"
    ring = outline(poly)
    rectangle = outline(survey.minimum_rotated_rectangle)
    a, b = max(edges(rectangle), key=lambda pair: dist(*pair))
    axis = unit(a, b)
    transverse = left(axis)
    datum = terrain_floor(ring, ground, axis, primary)
    across = [projection(p, transverse) for p in rectangle]
    low, high = min(across), max(across)
    ridge = (low+high)/2
    if family == "gable" and not primary:
        eave, rise = 3.48, .84
    if family == "metal" and survey.area > 300:
        eave, rise = 4.15, .87

    def roof_height(p):
        r = (projection(p, transverse)-low)/(high-low)
        shape = 1-abs(2*r-1) if form == "gable" else r if form == "shed" else 0
        return datum(p)+eave+.18+rise*shape

    split_line = None
    if form == "gable":
        center = shift(a, transverse, ridge-projection(a, transverse))
        split_line = LineString([shift(center, axis, -200), shift(center, axis, 200)])
    overshoot = .38 if form == "gable" else .28 if form == "shed" else .12
    roof_poly = poly.buffer(overshoot if poly.equals(survey) else 0, join_style=2)
    # Preserve the surveyed envelope except for eaves. Any overlap uses the
    # already-trimmed wall outline so lipped geometry cannot cross a road.
    if roof_poly.intersects(forbidden):
        roof_poly = poly
    assert roof_poly.intersection(forbidden).area < 1e-6, ref
    assert poly.is_valid and not poly.interiors, ref

    base = e.Part(1, f"{ref} · fitted plinth")
    wall = e.Part(2, f"{ref} · recessed shell")
    support = e.Part(3, f"{ref} · columns, beams and windbreak")
    roof = e.Part(4, f"{ref} · {form} roof, soffit and fascia")
    entry = e.Part(5, f"{ref} · thresholds and supported shades")
    trim = e.Part(6, f"Mid {ref} · facade piers")
    frames = e.Part(6, f"Mid {ref} · sills and frames")
    fine = e.Part(7, f"Near {ref} · vents, mullions and fittings")
    plinth(base, ring, datum, ground)
    roof_geometry(roof, roof_poly, roof_height, roof_color, split_line)
    walls = [Elevation(a, b, datum) for a, b in edges(ring)]
    if primary:
        bank = e.Part(1, f"{ref} · estimated grass terraces and retaining returns")
        hall_bank(bank, walls, ground, forbidden)
        bank.finish()
    if is_open:
        shelter((wall, support, frames, fine), walls, datum, roof_height, ground, axis)
    else:
        def entry_cost(w):
            s = w.length/2
            p = w.xy(s, .4)
            return abs(datum(w.xy(s))-ground(p)) + (3 if w.length < 4 else 0) + (
                6 if forbidden.intersects(Point(p).buffer(.32)) else 0)
        main = min(walls, key=entry_cost)
        for w in walls:
            # Tiny segments at acute locator trims become solid returns.
            if w.length < 1.35:
                w.panel(wall, wall_color, 0, w.length, 0, eave)
            else:
                facade(w, (wall, frames, fine, trim, entry), family, eave, w is main,
                       ground, forbidden, primary)
            # Fill all eave ends up to the pitched underside. Split the gable
            # wall at the exact ridge so no opening appears under the roof.
            stops = [0, w.length]
            if form == "gable":
                hit = split_line.intersection(LineString([w.xy(0), w.xy(w.length)]))
                if hit.geom_type == "Point" and not hit.is_empty:
                    s = dist(w.xy(0), (hit.x, hit.y))
                    if .001 < s < w.length-.001:
                        stops.insert(1, s)
            for s, t in zip(stops, stops[1:]):
                p, q = w.xy(s), w.xy(t)
                a0, b0 = w.vertex(s, eave), w.vertex(t, eave)
                a1, b1 = (*p, roof_height(p)-.18), (*q, roof_height(q)-.18)
                if max(a1[2]-a0[2], b1[2]-b0[2]) > .001:
                    wall.face(wall_color, *dict.fromkeys(
                        (a0, b0, b1 if b1[2]-b0[2]>.001 else b0,
                         a1 if a1[2]-a0[2]>.001 else a0)))
            if form == "flat" and w.length > .52:
                w.block(roof, wall_color, .10, w.length-.10,
                        eave+.125, eave+.47, -.10, .012 if poly.equals(survey) else 0)

    for part in (base, wall, support, roof, entry, trim, frames, fine):
        if part.faces:
            part.finish()
    end_a = min(ring, key=lambda p: projection(p, axis))
    end_b = max(ring, key=lambda p: projection(p, axis))
    print(ref, family, f"area {survey.area:.2f} → {poly.area:.2f} m²",
          f"ground at ends {ground(end_a):.3f}, {ground(end_b):.3f}",
          f"ground range {min(ground(p) for p in sample_edges(ring, .5)):.3f}–"
          f"{max(ground(p) for p in sample_edges(ring, .5)):.3f}")


def assemble(e):
    assert PLAN["pin"] == EXTRACT and set(e.area["refs"]) == TREATMENT.keys()
    scene = e.kit.bpy.context.scene
    e.kit.CREDIT = ("Original artwork © Open PTY contributors, CC BY 4.0 "
                    "(creativecommons.org/licenses/by/4.0/). Plan © OpenStreetMap contributors, "
                    "ODbL 1.0. Modified Copernicus WorldDEM-30; see TERRAIN.md and SOURCES.md.")
    scene["Credit"] = e.kit.CREDIT
    scene["Survey"] = ("Z3 #1584 | quick exterior | Eleven mapped ways. Buildings, grade fits, "
                       "door orientation and relief are illustrative estimates.")
    scene["OSM survey (east, south)"] = json.dumps({
        k: {"version": e.features[k]["v"], "ring": e.features[k]["points"]}
        for k in e.area["refs"]
    })
    scene["Source extract"] = (
        "https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf | "
        + EXTRACT)
    scene["Terrain"] = ("Estimated, modified Copernicus WorldDEM-30 surface, WGS84+EGM2008. "
                        "Project 5 m grade lattice and existing lock bank mesh. See TERRAIN.md.")
    ground = bank_sampler(e)
    roads, channel, rail = corridor_masks(e)
    exclusions = union_all([roads, channel, rail])
    for ref in e.area["refs"]:
        survey = Polygon(e.way(ref))
        poly = survey.difference(exclusions)
        assert poly.geom_type == "Polygon" and poly.area/survey.area > .66, ref
        # Buffer returns through unrelated buildings only if external spacing
        # allows them. The only geometry authored here belongs to the 11 ways.
        context = union_all([
            Polygon(e.way(other)) for other, feature in e.features.items()
            if other != ref and other.startswith("w") and "building" in feature["tags"]
        ])
        add_building(e, ref, survey, poly, exclusions.union(context), ground)


if __name__ == "__main__":
    # The host also checks the optional shared marker during export.
    if Path(os.environ.get("OPEN_PTY_PAUSE", ".cache/PAUSE")).exists():
        raise SystemExit("Project paused")
    build(NAME, PLAN, assemble, COLORS, GROUPS)
