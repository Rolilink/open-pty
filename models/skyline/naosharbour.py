# SPDX-License-Identifier: GPL-3.0-or-later
"""Z1 · Isla Naos #1592 · Residencias de Naos, quick pass, 2027-01-01.

Original art © Open PTY contributors, CC BY 4.0. Plan © OpenStreetMap
contributors, ODbL 1.0, Geofabrik Panama 2026-12-26. Heights in metres
EGM2008 on the project's adjusted Copernicus GLO-30 display triangles.

w580974600 v3 fixes the perimeter and four levels only. The supplied
Naos views establish local shade, light coloured render, deep eaves and
dark metalwork. Tree cover and distance preclude a building match.
All sections, split levels, fronts, roof plant and the inset uphill
threshold are estimates. No inference of access or external paths.
See SOURCES.md and naosharbour.sources.json for the layer credits.
"""
import json
from math import ceil, dist, floor
from pathlib import Path

from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, union_all
from shapely.geometry.polygon import orient

from cinta import Part, blend, disk, left, shift, unit
from cinta_host import build, check


NAME = "naosharbour"
KEY = "w580974600"
PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
PITCH = 3.24
LEVELS = int(PLAN["features"][KEY]["tags"]["building:levels"])
GROUPS = ["Grade | perimeter and thresholds", "Envelope | stepped wings",
          "Shore | loggias", "Hill | galleries and windows",
          "Arrival | recessed hall", "Roof | parapets and headhouses",
          "Services | screens and condenser banks"]
PAINT = {
    "Oyster": ("Paint", "f2ecdb"), "Linen": ("Paint", "e3d7ba"),
    "Aloe": ("Paint", "b6c7b4"), "Fennel": ("Paint", "879f94"),
    "Straw": ("Paint", "dfbf88"), "Reed": ("Paint", "af8054"),
    "Cypress": ("Paint", "87583c"), "Whitewash": ("Paint", "fff5dc"),
    "Sea mist": ("Glass", "557e83"), "Bottle": ("Glass", "27484d"),
    "Inlet": ("Glass", "376168"), "Blue dusk": ("Glass", "405963"),
    "Smoked": ("Glass", "33494c"), "Foam": ("Glass", "649096"),
    "Graphite": ("Metal", "334445"), "Bronzed": ("Metal", "65513d"),
    "Anodised": ("Metal", "c7ccc1"), "Vent": ("Metal", "697878"),
    "Louvre shade": ("Metal", "34434b"), "Brass": ("Metal", "d1ab65"),
    "Wet stone": ("Concrete", "746f63"), "Facing": ("Concrete", "a4967d"),
    "Coquina": ("Concrete", "c2b194"), "Limestone": ("Concrete", "dfd3bf"),
    "Travertine": ("Concrete", "ccbfaa"), "Ecru": ("Concrete", "d9c6aa"),
    "Cool shade": ("Concrete", "a4a999"), "Membrane": ("Concrete", "bcbcb1"),
    "Gravel": ("Concrete", "b2aea1"), "Top light": ("Paint", "fff3ba"),
}

# Walking counterclockwise in Blender. Indices 0..18 are the plan in
# source order. Only the artificial party lines inside this ring are new.
# (name, finished floor Y, parapet above roof, render, perimeter)
WINGS = (
    ("West point", 4.58, .46, "Linen", (6, 5, 4, 3, 2, 19, 26, 25)),
    ("North turn", 7.49, .54, "Aloe", (7, 6, 25, 10, 9, 8)),
    ("Lower court", 9.43, .38, "Oyster", (10, 25, 26, 24, 11)),
    ("Hall", 9.85, .65, "Linen", (24, 26, 27, 14, 13, 12)),
    ("Upper court", 11.13, .49, "Oyster", (14, 27, 28, 17, 16, 15)),
    ("Shore west", 5.57, .40, "Aloe", (19, 20, 27, 26)),
    ("Shore centre", 5.98, .60, "Oyster", (20, 1, 28, 27)),
    ("Shore east", 6.04, .37, "Linen", (1, 0, 21, 29, 28)),
    ("East stair", 7.39, .63, "Aloe", (21, 22, 30, 29)),
    ("East head", 9.72, .44, "Oyster", (22, 18, 23, 30)),
    ("Forest shoulder", 10.87, .39, "Aloe", (23, 17, 28, 29, 30)),
)

# Bay schedule read from the left when facing the elevation. Paired wide
# loggias (L), single loggias (B), screened slots (S), punched windows
# (W), shaded picture windows (P), stair hall (H). Blank short returns
# keep openings clear of the adjoining wing.
FRONTS = {
    (6, 5): "WP", (5, 4): "", (4, 3): "B", (3, 2): "WB",
    (2, 19): "LBW", (7, 6): "BS", (8, 7): "PW", (9, 8): "",
    (10, 9): "WBP", (11, 10): "", (24, 11): "BPW", (12, 24): "PB",
    (13, 12): "", (14, 13): "SHS", (15, 14): "", (16, 15): "WBPSPBW",
    (17, 16): "", (19, 20): "SBW", (20, 1): "BLWPBLB",
    (1, 0): "LPBSBLP", (0, 21): "PB", (21, 22): "WS",
    (22, 18): "B", (18, 23): "PBLW", (23, 17): "WBPSB",
}
# Depths are kept inside the plan, including the diagonal nose.
BAYS = {"L": (9.2, 2.12), "B": (6.4, 1.73), "S": (3.1, .72),
        "W": (4.1, .26), "P": (5.6, .59), "H": (6.3, 3.76)}


def perimeter(env):
    pts = env.way(KEY)
    assert len(pts) == 19 and LEVELS == 4
    def along(a, b, u, v=0):
        vec = unit(pts[a], pts[b])
        return shift(shift(pts[a], vec, u), left(vec), v)
    pts += [along(2, 1, 21), along(2, 1, 36), along(0, 18, 15.5),
            along(0, 18, 26), along(18, 17, 27), along(12, 11, 15)]
    pts += [along(2, 1, u, v) for u, v in
            ((4, 17), (21, 17), (36, 17), (82, 17), (110, 11), (110, 21))]
    return pts


def pairs(seq):
    return zip(seq, seq[1:] + seq[:1])


def wall(part, color, a, b, low, high):
    part.face(color, (*a, low), (*b, low), (*b, high), (*a, high))


def fold(part, x, r, start, *section):
    """Sweep a section from left to right. Up the front, back over the top."""
    y, z = start
    for color, v, h in section:
        part.face(color, (x, y, z), (r, y, z), (r, v, h), (x, v, h))
        y, z = v, h


def reveal(part, mat, x, r, front, back, low, high):
    # Return normals point into the void, away from the solid piers.
    wall(part, mat, (x, front), (x, back), low, high)
    wall(part, mat, (r, back), (r, front), low, high)


def channel(part, mat, x, r, front, back, low, high):
    """Three exposed sides of a vertical extrusion, fixed against a wall."""
    wall(part, mat, (x, front), (r, front), low, high)
    reveal(part, mat, x, r, back, front, low, high)


def beam(part, mat, x, r, y, back, low, high):
    fold(part, x, r, (back, low), (mat, y, low), (mat, y, high),
         (mat, back, high), (mat, back, low))


class Elevation:
    def __init__(self, env, a, b, name, group):
        self.env, self.a, self.length = env, a, dist(a, b)
        self.u = unit(a, b)
        self.v = left(self.u)
        self.name, self.group, self.parts = name, group, []

    def world(self, x, y):
        return shift(shift(self.a, self.u, x), self.v, y)

    def part(self, label, group=None):
        p = Part(group or self.group, label + " | " + self.name)
        self.parts.append(p)
        return p

    def finish(self):
        for part in self.parts:
            if part.faces:
                part.points = [(*self.world(x, y), z) for x, y, z in part.points]
                part.finish()

    def foundation(self, part, x, r, top):
        # The preset origin and terrain lattice are both on 5 m multiples.
        # Intersect the bottom edge with rows, columns AND cell diagonals.
        def grid(u):
            a, b = self.world(u, 0)
            return a/5, b/5, (a-b)/5

        breaks = {x, r}
        for a, b in zip(grid(x), grid(r)):
            for k in range(floor(min(a, b))+1, ceil(max(a, b))):
                breaks.add(x + (r-x)*(k-a)/(b-a))
        # Long runs of neighbouring triangles have exactly the same slope.
        # Keep every break in that slope, elide collinear samples only.
        section = LineString([(u, self.env.ground(self.world(u, 0))-.045)
                              for u in sorted(breaks)]).simplify(1e-8)
        for (a, h), (b, k) in zip(section.coords, section.coords[1:]):
            assert max(h, k) < top
            part.face("Facing", (a, 0, h), (b, 0, k), (b, 0, top), (a, 0, top))


def balustrade(near, x, r, h, high):
    # Masonry upstand below a bronze guard. The solid sill is continuous
    # with the front edge of the slab. Its ends die into the return walls.
    beam(near, "Graphite", x, r, .071, .147, h+1.005, h+1.071)
    n = ceil((r-x)/1.35)
    for j in range(n):
        u = x + (j+.5)*(r-x)/n
        # Open ends meet sill and underside of the top rail.
        ring = [(u-.025, .086), (u+.025, .086), (u+.025, .132), (u-.025, .132)]
        for a, b in pairs(ring):
            wall(near, "Bronzed", a, b, h+high, h+1.005)
    for j in range(1, 1 + (2 if high > .6 else 3)):
        z = h + high + j*(1.005-high)/(3 if high > .6 else 4)
        beam(near, "Graphite", x, r, .06, .091, z-.013, z+.013)


def joinery(part, x, r, d, lo, hi, panels, shade):
    """Sliding panels and a fixed transom under the lintel."""
    for j in range(1, panels):
        u = x + (r-x)*j/panels
        channel(part, "Anodised" if j % 2 else "Graphite",
                u-.034, u+.034, d-.072, d, lo, hi)
    if shade:
        fold(part, x, r, (d, hi-.34), ("Graphite", d-.079, hi-.34),
             ("Bronzed", d-.079, hi-.28), ("Graphite", d, hi-.28))


def apartment(f, shell, mid, near, style, x, r, d, base, seed):
    """One actual opening through all four floors, split by solid shelves."""
    loggia = style in "BL"
    top = base + PITCH*LEVELS - .25
    back = ("Inlet", "Blue dusk", "Sea mist", "Bottle", "Foam", "Smoked")[seed % 6]
    wall(shell, back, (x, d), (r, d), base, top)
    reveal(shell, "Ecru" if loggia else "Cool shade", x, r, 0, d, base, top)
    fold(shell, x, r, (d, top), ("Limestone", 0, top))

    for k in range(LEVELS):
        z = base + PITCH*k
        if loggia:
            guard = .68 if (seed+k//2) % 3 else .51
            # One folded skin. No duplicate floor top under the guard.
            if k:
                fold(shell, x, r, (d, z-.25), ("Limestone", 0, z-.25))
            fold(shell, x, r, (0, z-.25 if k else z),
                 ("Oyster", 0, z+guard), ("Limestone", .205, z+guard),
                 ("Travertine", .205, z), ("Coquina", d, z))
            balustrade(near, x, r, z, guard)
            joinery(near, x, r, d, z, z+PITCH-.25, ceil((r-x)/1.48), True)
            if style == "L":
                # Double span with a deep shared shear blade.
                u = x + (r-x)*.54
                channel(mid, "Linen", u-.16, u+.16, .24, d, z, z+PITCH-.25)
            # Sliding slat screen parked to one side, varied by storey.
            if (seed+2*k) % 4 <= 1:
                for j in range(6):
                    off = .12+j*.17
                    u = x+off if (k+seed) % 2 else r-off
                    channel(near, "Reed" if seed % 2 else "Cypress",
                            u-.051, u+.051, d-.38, d-.13, z, z+PITCH-.25)
                    wall(near, "Cypress", (u+.051, d-.13), (u-.051, d-.13), z, z+PITCH-.25)
        else:
            sill = {"P": .67, "S": .39, "W": .92}[style]
            lintel = .51 if style == "S" else .65
            # Recessed sill and projecting head, open at the back.
            lip = .075 if style == "W" else .12
            proj = .033
            if k == 0:
                fold(shell, x, r, (0, z), ("Limestone", d, z))
            fold(mid, x, r, (lip, z), ("Aloe" if style == "P" else "Linen", lip, z+sill),
                 ("Coquina", d, z+sill))
            head = z+PITCH-lintel
            fold(mid, x, r, (d, head), ("Limestone", proj, head),
                 ("Oyster", proj, z+PITCH-(.25 if k == LEVELS-1 else 0)))
            if k < LEVELS-1:
                fold(mid, x, r, (proj, z+PITCH), ("Travertine", lip, z+PITCH))
            joinery(near, x, r, d, z+sill, head, ceil((r-x)/1.45), style == "P")
            if style == "S":
                for j in range(5):
                    h = head-.24-j*.28
                    beam(near, "Reed", x, r, .095, .32, h-.055, h+.025)
            elif style == "P":
                u = x+.33 if seed % 2 else r-.33
                channel(near, "Straw", u-.086, u+.086, .14, d, z+sill, head)


def handrail(part, u, base):
    # Continuous sloping rail with parallel cheeks, horizontal returns
    # and posts bedded on the first tread and landing.
    y0, y1 = .155, 1.175
    z0, z1 = base+.43, base+.91
    path = [(.04, z0), (y0, z0), (y1, z1), (1.53, z1)]
    section = [(y, z-.057) for y, z in path] + path[::-1]
    a, b = u-.034, u+.034
    for (v, z), (w, h) in pairs(section[::-1]):
        fold(part, a, b, (v, z), ("Graphite", w, h))
    part.face("Graphite", *((a, y, z) for y, z in reversed(section)))
    part.face("Graphite", *((b, y, z) for y, z in section))
    for y, z in ((.098, z0), (1.39, z1)):
        ring = [(u-.026, y-.026), (u+.026, y-.026),
                (u+.026, y+.026), (u-.026, y+.026)]
        for i, j in pairs(ring):
            wall(part, "Bronzed", i, j, z-.91, z-.057)


def entrance(f, x, r, d, base):
    steps = f.part("Arrival | four risers and covered landing", 5)
    hall = f.part("Arrival | stair light and soffit", 5)
    metal = f.part("Mid Arrival | jambs and returns", 5)
    trim = f.part("Near Arrival | rails, pulls and lighting", 5)
    center = (x+r)/2
    first = base-.48
    f.foundation(steps, x, r, first)
    for u in (x, center, r):
        rise = first - f.env.ground(f.world(u, 0))
        assert .085 < rise < .20, rise
    for i in range(3):
        v, z = i*.34, first+i*.16
        fold(steps, x, r, (v, z), ("Travertine", v+.34, z),
             ("Coquina", v+.34, z+.16))
    fold(steps, x, r, (1.02, base), ("Limestone", d, base))
    for u in (x+.21, r-.21):
        handrail(trim, u, base)

    h = base+2.89
    reveal(hall, "Coquina", x, r, 0, d, first, h)
    wall(hall, "Bottle", (x, d), (r, d), base, h)
    fold(hall, x, r, (d, h), ("Cypress", 0, h),
         ("Whitewash", 0, base+PITCH), ("Coquina", .92, base+PITCH))
    # Recessed glazed pair and narrower side lights.
    for offset in (-1.75, -1.06, 0, 1.06, 1.75):
        u = center+offset
        channel(metal, "Bronzed", u-.046, u+.046, d-.13, d, base, h)
    fold(metal, x, r, (d, base+2.32), ("Bronzed", d-.15, base+2.32),
         ("Brass", d-.15, base+2.41), ("Bronzed", d, base+2.41))
    for s in (-1, 1):
        u = center+s*.17
        trim.box("Brass", u-.021, u+.021, d-.174, d-.133, base+.82, base+1.41)
        for z in (base+.89, base+1.34):
            trim.box("Brass", u-.018, u+.018, d-.139, d+.012, z-.016, z+.016)
        # Slim tiled jambs rest beyond the top nosing.
        a = center+s*((r-x)/2-.19)
        channel(metal, "Fennel", a-.149, a+.149, 1.61, d, base, h)
        for v in (.68, 2.80):
            ring = disk((center+s*1.19, v), .109, 10)
            trim.face("Top light", *((i, j, h-.028) for i, j in reversed(ring)))
            for a, b in pairs(ring):
                wall(trim, "Brass", a, b, h-.028, h)
    for j in range(10):
        v = .16+j*.35
        # Soffit ribs with their upper faces omitted.
        fold(trim, x, r, (v+.04, h), ("Reed", v+.04, h-.041),
             ("Reed", v, h-.041), ("Reed", v, h))
    top = base+PITCH*LEVELS-.25
    wall(hall, "Blue dusk", (x, .92), (r, .92), base+PITCH, top)
    reveal(hall, "Ecru", x, r, 0, .92, base+PITCH, top)
    fold(hall, x, r, (.92, top), ("Limestone", 0, top))
    for k in range(1, LEVELS):
        z = base+k*PITCH
        if k > 1:
            fold(metal, x, r, (.92, z-.34), ("Coquina", .08, z-.34),
                 ("Straw", .08, z), ("Coquina", .92, z))
        for j in range(-4, 5):
            a = center+j*.435
            channel(metal, "Reed" if j % 3 else "Oyster",
                    a-.055, a+.055, .21, .92, z,
                    z+PITCH-(.25 if k == LEVELS-1 else .34))


def frontage(env, pts, edge, name, base, cap, color, area):
    i, j = edge
    group = 3 if i in (6, 5, 4, 3, 2, 19, 20, 1, 0) else 4
    f = Elevation(env, pts[i], pts[j], f"{name} {i}-{j}", group)
    shell = f.part("Piers and voids")
    plinth = f.part("Fitted footing", 1)
    mid = f.part("Mid Sills and guards")
    near = f.part("Near Sliding frames and screens")
    length = f.length
    schedule = FRONTS[edge]
    end = min(1.24, length*.105) if schedule else 0
    total = sum(BAYS[c][0] for c in schedule)
    at, prev = end, 0
    top = base + LEVELS*PITCH - .25
    wall(shell, color, (0, 0), (length, 0), top, cap)
    for n, style in enumerate(schedule):
        weight, depth = BAYS[style]
        width = (length-2*end)*weight/total
        margin = {"L": .32, "B": .36, "P": .59, "S": .42, "W": .60, "H": .98}[style]
        x, r = at+margin, at+width-margin
        assert r-x > 1
        if style == "H":
            x, r = length/2-2.16, length/2+2.16
        assert x > prev
        recess = Polygon([f.world(a, b) for a, b in
                          ((x, 0), (r, 0), (r, depth), (x, depth))])
        assert area.buffer(.0001).covers(recess), (edge, style)
        wall(shell, color, (prev, 0), (x, 0), base, top)
        if style == "H":
            f.foundation(plinth, 0, x, base-.18)
            wall(shell, "Wet stone", (0, 0), (x, 0), base-.18, base)
            entrance(f, x, r, depth, base)
            f.foundation(plinth, r, length, base-.18)
            wall(shell, "Wet stone", (r, 0), (length, 0), base-.18, base)
        else:
            apartment(f, shell, mid, near, style, x, r, depth, base, i*7+n*5)
        at, prev = at+width, r
    wall(shell, color, (prev, 0), (length, 0), base, top)
    if "H" not in schedule:
        f.foundation(plinth, 0, length, base-.18)
        wall(shell, "Wet stone", (0, 0), (length, 0), base-.18, base)
    f.finish()


def casing(part, finish, top, a, b, c, d, low, high):
    """Open bottom on the supporting surface."""
    ring = [(a, c), (b, c), (b, d), (a, d)]
    for p, q in pairs(ring):
        wall(part, finish, p, q, low, high)
    part.face(top, *((x, y, high) for x, y in ring))


def plant(env, polygon, axis, name, z, number):
    """Low banks flank a small stair overrun on selected roof terraces."""
    u = unit(*axis)
    a = tuple(polygon.centroid.coords[0])
    f = Elevation(env, a, shift(a, u), name, 7)
    bulk = f.part("Stair overrun", 6)
    units = f.part("Mid Ventilation")
    grilles = f.part("Near Louvres and impellers")
    h = z+1.84+.16*(number % 3)
    # Sloped rain cap with a narrow overhang beyond the four walls.
    roof = [(-2.92, -2.13), (2.92, -2.13), (2.92, 2.03), (-2.92, 2.03)]
    curb = [(-2.6, -1.78), (2.6, -1.78), (2.6, 1.78), (-2.6, 1.78)]

    def lid(p, t):
        return (*p, h+.055*(p[1]-1.78)+t)

    bulk.face("Anodised", *(lid(p, .19) for p in roof))
    for (p, q), (a, b) in zip(pairs(roof), pairs(curb)):
        bulk.face("Linen", (*a, z), (*b, z), lid(b, 0), lid(a, 0))
        bulk.face("Ecru", lid(q, 0), lid(p, 0), lid(a, 0), lid(b, 0))
        bulk.face("Vent", lid(p, 0), lid(q, 0), lid(q, .19), lid(p, .19))
    for x in (-2.21, -.59, 1.03):
        units.box("Louvre shade", x, x+1.21, -1.85, -1.77, z+.41, h-.35)
        for j in range(5):
            low = z+.51+j*.21
            fold(grilles, x+.05, x+1.16, (-1.85, low),
                 ("Vent", -1.94, low+.044), ("Anodised", -1.85, low+.093))
    for side in (-1, 1):
        x = side*4.52
        if not all(polygon.buffer(-.53).covers(Point(f.world(i, j)))
                   for i in (x-.81, x+.81) for j in (-2, 2)):
            continue
        casing(units, "Cool shade", "Coquina", x-.81, x+.81, -2, 2, z, z+.22)
        for y in (-.98, .98):
            hh = z+.98+side*.09
            casing(units, "Anodised", "Vent", x-.68, x+.68, y-.77, y+.77, z+.22, hh)
            ring = disk((x, y), .51, 12)
            grilles.face("Louvre shade", *((i, j, hh+.086) for i, j in ring))
            for p, q in pairs(ring):
                wall(grilles, "Graphite", p, q, hh, hh+.086)
            grilles.prism("Vent", disk((x, y), .125, 8), hh+.075, hh+.14)
            for j in range(0, 12, 3):
                a1, b1, c1 = ring[j:j+3]
                grilles.face("Vent", (x, y, hh+.11), (*blend((x, y), a1, .82), hh+.102),
                             (*blend((x, y), b1, .89), hh+.102),
                             (*blend((x, y), c1, .48), hh+.106))
    assert all(polygon.covers(Point(f.world(x, y))) for p in f.parts for x, y, _ in p.points)
    f.finish()


def terrace(env, name, number, shape, axis, deck, cap):
    # Top of coping is one continuous annulus, even at the stepped returns.
    part = Part(6, "Roof and coping | " + name)
    inside = orient(shape.buffer(-.24, join_style="mitre"))
    ring = list(inside.exterior.coords)[:-1]
    part.face("Gravel" if number % 3 == 0 else "Membrane", *((*p, deck) for p in ring))
    for a, b in pairs(ring):
        wall(part, "Travertine", b, a, deck, cap)
    for tri in constrained_delaunay_triangles(shape.difference(inside)).geoms:
        part.face("Whitewash", *((*p, cap) for p in list(orient(tri).exterior.coords)[:-1]))
    part.finish()
    if number in (0, 3, 4, 6, 7, 10):
        plant(env, inside, axis, name, deck, number)


def model(env):
    check()
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    assert env.features[KEY]["v"] == 3 and env.area["refs"] == [KEY]
    scene = env.kit.bpy.context.scene
    env.kit.CREDIT += " Original art © Open PTY contributors, CC BY 4.0."
    scene["Credit"] = env.kit.CREDIT
    scene["Survey"] = ("Z1 #1592 | quick | Naos Harbour Island w580974600 v3 | "
                       "4 tagged levels | estimated 3.24 m spacing, split grades, "
                       "recesses, entry, finishes and roof plant. No access implied.")
    scene["City base E S"] = env.area["base"]
    pts = perimeter(env)
    footprint = Polygon(pts[:19])
    cells = [Polygon([pts[i] for i in ids]) for *_, ids in WINGS]
    assert all(c.is_valid and c.exterior.is_ccw for c in cells)
    assert sum(c.area for c in cells)-footprint.area < 1e-6
    assert union_all(cells).symmetric_difference(footprint).area < 1e-6
    caps = {(i, j): base+PITCH*LEVELS+lip
            for _, base, lip, _, ids in WINGS for i, j in pairs(ids)}
    exterior = {e for e in caps if e[::-1] not in caps}
    assert exterior == set(FRONTS)
    for n, (name, base, lip, color, ids) in enumerate(WINGS):
        deck = base+PITCH*LEVELS
        cap = deck+lip
        steps = Part(2, "Party wall | " + name)
        for i, j in pairs(ids):
            other = caps.get((j, i))
            if other is None:
                frontage(env, pts, (i, j), name, base, cap, color, cells[n])
            elif other < cap:
                wall(steps, "Ecru", pts[i], pts[j], other, cap)
        if steps.faces:
            steps.finish()
        axis = (pts[1], pts[0]) if n in (7, 10) else (pts[2], pts[1])
        terrace(env, name, n, cells[n], axis, deck, cap)

    # Assert the entire asset stays within the centimetre plan.
    safe = footprint.buffer(.0001)
    safe_vertices = {tuple(v.co[:2]) for obj in scene.objects for v in obj.data.vertices}
    assert all(safe.covers(Point(p)) for p in safe_vertices)
    for key in ("w1547757462", "w699787091"):
        margin = footprint.distance(LineString(env.way(key))) - PLAN["widths"][key]/2
        assert margin > .7
        print("EDGE CLEARANCE", key, round(margin, 4))
    print("PLAN", Polygon(env.features[KEY]["points"]).bounds, round(footprint.area, 4))


if __name__ == "__main__":
    build(NAME, PLAN, model, PAINT, GROUPS)
