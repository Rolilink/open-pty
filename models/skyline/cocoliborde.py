# SPDX-License-Identifier: GPL-3.0-or-later
"""Z3 #1583 · Cocolí bank contacts · quick pass, 2027-01-01.

Original artwork Open PTY / Rolando Perez, CC BY 4.0. Plan © OpenStreetMap
contributors, ODbL 1.0. See cocoliborde.plan.json for the five mapped rings.
Build after cocolipresas and cocolivias with the shared Blender 5.3.1 host.

Local patterns only, from the six cleared views in cocolivias.sources.json.
Terry Ott, Commons 169919238 and 169919323 (CC BY 2.0) show pale service
walls, folded hips, high vents and blue trim. kaart_1, North 0–1 and West
0–1 (CC BY-SA 4.0) show the approach, low outbuildings and grassy slopes.
No media incorporated. No confirmed heights, functions or individual door
locations. Profiles, bearings, lower storey and stair runs are estimates.
"""
import json
from itertools import pairwise
from math import dist
from pathlib import Path

import numpy as np
import shapely as sh
from shapely import Point, Polygon, LineString

from cinta import Part, blend, left, positive, shift, unit
from cinta_host import build, check
from cocoli_site import X, Z

HERE = Path(__file__).resolve().parent
NAME = "cocoliborde"
PLAN = json.loads((HERE / "cocoliborde.plan.json").read_text())
AREA = PLAN["regions"][NAME]
assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
assert AREA["base"] == [X, Z]
CREDIT = (
    "Open PTY / Rolando Perez, CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. "
    "Plan © OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. "
    "Grade from modified Copernicus WorldDEM-30, DLR, Airbus Defence and Space, EU and ESA."
)
GROUPS = ("Sloping foundations", "South return", "West shelters", "Hillside block",
          "Approach piers", "Folded canopy", "Thresholds and steps")
COLORS = {
    "Formwork": ("Concrete", "a9a599"), "Foot": ("Concrete", "87877f"),
    "Cast": ("Concrete", "ccc6b7"), "Tread": ("Concrete", "bcb9ab"),
    "Milk": ("Paint", "f1eee3"), "Shell": ("Paint", "e6e9e3"),
    "Ochre edge": ("Paint", "ecad24"), "Rebate": ("Paint", "8b9999"),
    "Lower wall": ("Paint", "c8cec7"), "Marine": ("Paint", "23668a"),
    "Skylight": ("Glass", "668f9f"), "Smoked": ("Glass", "24414c"),
    "Deep": ("Metal", "334954"), "Alloy": ("Metal", "c3caca"),
    "Blade": ("Metal", "7f939a"), "Mist": ("Metal", "93b5c4"),
    "Lagoon sheet": ("Metal", "5b9fbc"), "Dull zinc": ("Metal", "9daeb3"),
    "Clay sheet": ("Metal", "bf6d5c"), "Standing seam": ("Metal", "c7d7db"),
    "Blue steel": ("Metal", "226687"), "Soffit": ("Metal", "d7dedb"),
    "Door leaf": ("Metal", "567584"), "Stile": ("Metal", "e0e0d5"),
}


def triangles(name, base, sites):
    """Read the shared host's indexed, untransformed GLB in east/north/up."""
    raw = (HERE / (name + ".glb")).read_bytes()
    size = int.from_bytes(raw[12:16], "little")
    doc = json.loads(raw[20:20+size])
    assert len(doc["nodes"]) == 1 and set(doc["nodes"][0]) == {"name", "mesh"}

    def array(index):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        assert "byteStride" not in view
        dtype = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
        n = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        pos = 28 + size + view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(raw, dtype, n*a["count"], pos).reshape(-1, n)

    for prim in doc["meshes"][0]["primitives"]:
        attr = prim["attributes"]
        points = array(attr["POSITION"])[:, [0, 2, 1]] * [1., -1., 1.] + [0, 0, base]
        indices = array(prim["indices"]).reshape(-1, 3)
        faces = points[indices]
        low, high = faces[:, :, :2].min(1), faces[:, :, :2].max(1)
        keep = np.zeros(len(faces), dtype=bool)
        for site in sites:
            x, y, r, s = site.bounds
            keep |= ((low < [r+5, s+5]) & (high > [x-5, y-5])).all(1)
        # Recover the named sRGB finishes from the normalized linear attribute.
        rgb = array(attr["COLOR_0"])[indices[keep, 0], :3] / 65535
        colors = np.where(rgb <= .0031308, 12.92*rgb, 1.055*rgb**(1/2.4)-.055)
        for tri, color in zip(faces[keep], np.rint(colors*255).astype("uint8")):
            yield tri, color.tobytes().hex()


def plane(tri):
    return np.linalg.solve(np.column_stack((tri[:, :2], np.ones(3))), tri[:, 2])


class Bank:
    """Clip the actual upward-facing bank facets, excluding leaves and rails."""
    def __init__(self, e, sites):
        self.ground = e.ground
        self.grades = []
        faces = []
        for tri, color in triangles("cocolipresas", 0, sites):
            if color not in {"929e50", "8d9e52", "87984e", "829851", "809e5e"}:
                continue
            face = Polygon(tri[:, :2])
            if face.exterior.is_ccw:
                faces.append(face)
                self.grades.append(plane(tri))
        self.index = sh.STRtree(faces)
        self.obstacles = []
        self.paving = []
        for tri, color in triangles("cocolivias", 7.93484, sites):
            shape = sh.multipoints(tri[:, :2]).convex_hull
            self.obstacles.append(shape)
            if color in {"716f6b", "f5f0df"} and shape.area > 1e-8:
                self.paving.append((shape, plane(tri)))

    def top(self, p):
        # Allow for the sub-millimetre join of slope and flat apron.
        ids = self.index.query(Point(p), predicate="dwithin", distance=.0001)
        assert len(ids), p
        h = max(float(self.grades[i] @ (*p, 1)) for i in ids)
        assert h > self.ground(p), p
        return h

    def pieces(self, poly):
        for i in sorted(self.index.query(poly, predicate="intersects")):
            yield poly.intersection(self.index.geometries[i])

    def bounds(self, poly):
        samples = [self.top(p) for shape in self.pieces(poly) for p in sh.get_coordinates(shape)]
        return min(samples), max(samples)

    def foundation(self, part, ring, top, finish="Formwork"):
        """Trace all edge crossings. Bury the sole 9 cm into the displayed bank."""
        poly = Polygon(ring)
        assert min(poly.distance(q) for q in self.obstacles) > .05
        patches = list(self.pieces(poly))
        assert abs(sum(q.area for q in patches) - poly.area) < .0001
        for patch in patches:
            if patch.area > 1e-6:
                bottom = positive(list(patch.exterior.coords)[:-1])
                part.face("Foot", *((*p, self.top(p)-.09) for p in reversed(bottom)))
        for a, b in pairwise(ring + ring[:1]):
            edge = LineString([a, b])
            cuts = sorted({edge.project(Point(p)) for q in patches
                           for p in sh.get_coordinates(q) if edge.distance(Point(p)) < 1e-6})
            prev = a
            for d in cuts + [edge.length]:
                point = b if edge.length-d < .0002 else edge.interpolate(d).coords[0]
                if dist(prev, point) < .0002:
                    continue
                lo, hi = self.top(prev)-.09, self.top(point)-.09
                assert max(lo, hi) < top-.09
                part.face(finish, (*prev, lo), (*point, hi), (*point, top), (*prev, top))
                prev = point
        part.face("Tread", *((*p, top) for p in ring))


class Wall:
    """Horizontal station along a CCW wall, positive depth into the room."""
    def __init__(self, a, b):
        self.a, self.width = a, dist(a, b)
        self.along = unit(a, b)
        self.inward = left(self.along)

    def at(self, x, depth=0):
        return shift(shift(self.a, self.along, x), self.inward, depth)

    def rect(self, x, r, d, s):
        return [self.at(x, d), self.at(r, d), self.at(r, s), self.at(x, s)]

    def box(self, part, color, x, r, d, s, low, high):
        part.prism(color, self.rect(x, r, d, s), low, high)

    def panel(self, part, color, x, r, low, high, depth=0):
        if high > low:
            a, b = self.at(x, depth), self.at(r, depth)
            part.face(color, (*a, low), (*b, low), (*b, high), (*a, high))


def facade(wall, parts, paint, floor, eave, openings):
    """Cut actual recesses. Keep their returns, sill and infill even at distance."""
    shell, frames, fittings = parts
    start = 0
    for x, width, sill, head, kind in openings:
        a, b = x-width/2, x+width/2
        low, high = floor+sill, floor+head
        assert start < a < b < wall.width and high < eave
        wall.panel(shell, paint, start, a, floor, eave)
        wall.panel(shell, paint, a, b, floor, low)
        wall.panel(shell, paint, a, b, high, eave)
        start = b
        depth = .21 if kind == "door" else .135
        corners = [(a, low), (b, low), (b, high), (a, high)]
        for (u, h), (v, k) in pairwise(corners + corners[:1]):
            if kind == "door" and h == k == low:
                continue  # The foundation already owns the threshold.
            shell.face("Rebate", (*wall.at(u), h), (*wall.at(v), k),
                       (*wall.at(v, depth), k), (*wall.at(u, depth), h))
        leaf = {"door": "Door leaf", "vent": "Deep", "window": "Smoked"}[kind]
        wall.panel(shell, leaf, a, b, low, high, depth)
        for edge in (a, b-.055):
            wall.box(frames, "Stile", edge, edge+.055, -.02, depth, low, high)
        wall.box(frames, "Alloy", a-.065, b+.065, -.105, .02, high, high+.055)
        if kind == "vent":
            for i in range(1, 6):
                h = low + i*(high-low)/6
                fittings.face("Blade", (*wall.at(a+.04, -.03), h-.03),
                              (*wall.at(b-.04, -.03), h-.03),
                              (*wall.at(b-.04, .133), h+.045),
                              (*wall.at(a+.04, .133), h+.045))
        elif kind == "window":
            wall.box(frames, "Cast", a-.055, b+.055, -.1, .03, low-.07, low)
            wall.box(frames, "Alloy", x-.028, x+.028, .045, depth, low, high)
            wall.box(fittings, "Stile", a, b, .06, depth, high-.34, high-.3)
        else:
            wall.box(frames, "Smoked", a+.15, b-.15, depth-.025, depth+.005, low+1.12, high-.18)
            wall.box(fittings, "Alloy", b-.21, b-.075, depth-.105, depth, low+.96, low+1)
            wall.box(fittings, "Deep", a+.045, b-.045, depth-.035, depth, low+.13, low+.24)
    wall.panel(shell, paint, start, wall.width, floor, eave)


def stairs(bank, wall, key, center, floor, count):
    part = Part(7, "Entry steps " + key)
    detail = Part(7, "Mid Nosing and rails " + key)
    half = .82 if count > 2 else .7
    landing = 1.09 if count > 2 else .94
    run = landing + .32*(count-1)
    # Skew each nosing along the local contour. Keep the door landing level
    # and compare the first rise on both edges as well as on the centreline.
    skew = {"w1072558003": -.20, "w1072558024": -.24,
            "w1072558025": 0., "w1113774806": .51}[key]

    def edge(d):
        return [wall.at(center+x, -d-skew*x) for x in (-half, half)]

    toe = bank.top(wall.at(center, -run))
    rise = (floor-toe)/count
    print(key, "toe", round(toe, 5), "riser", round(rise, 5))
    assert .12 < rise < .2 and all(abs(bank.top(p)-toe) < .015 for p in edge(run))
    for i in range(count):
        front = landing + .32*i
        back = edge(front-.32) if i else [wall.at(center+x) for x in (-half, half)]
        top = floor-i*rise
        bank.foundation(part, edge(front)+back[::-1], top, "Cast")
        detail.prism("Ochre edge", edge(front+.015)+edge(front-.043)[::-1],
                     top-.035, top+.008)
    if count > 2:
        for side in (-1, 1):
            offset = side*(half-.07)
            x = center+offset
            start = landing-.1+skew*offset
            end = run-.1+skew*offset
            foot = floor-rise*(count-1)
            for d, base in ((.13, floor), (start, floor), (end, foot)):
                wall.box(detail, "Alloy", x-.026, x+.026, -d-.026, -d+.026, base, base+.91)
            wall.box(detail, "Alloy", x-.034, x+.034, -start-.02, -.1, floor+.88, floor+.94)
            beam(detail, "Alloy", wall.at(x, -end), wall.at(x, -start), .065,
                 foot+.875, floor+.875, .065)
    part.finish()
    detail.finish()


def beam(part, color, a, b, width, h, k, thickness, omit=None):
    """Beam or folded seam with independent end elevations."""
    normal = left(unit(a, b))
    loop = [(*shift(p, normal, s*width/2), z)
            for p, s, z in ((a, -1, h), (b, -1, k), (b, 1, k), (a, 1, h))]
    plate(part, color, color, loop, thickness, omit)


def plate(part, color, edge, bottom, thickness, omit=None):
    top = [(x, y, z+thickness) for x, y, z in bottom]
    part.face("Soffit", *reversed(bottom))
    part.face(color, *top)
    for i in range(len(top)):
        if i == omit:
            continue
        part.face(edge, bottom[i-1], bottom[i], top[i], top[i-1])


def hip(parts, ring, eave, large):
    """Four sheet pitches up to a raised ventilating lantern."""
    roof, trim, seams = parts
    paint = "Lagoon sheet" if large else "Mist"
    # Keep the common line with the higher open roof flush.
    w = Wall(*ring[:2])
    width, length = w.width, dist(ring[0], ring[3])
    eaves = w.rect(-.46, width+.46, 0 if large else -.46, length+.46)
    roof.prism("Soffit", eaves, eave, eave+.14)
    cap = eave+.14
    rise = 1.42 if large else .93
    ridge = cap + rise
    x, y = width/2, length/2
    a, b = (1.47, 3.86) if large else (2.35, .72)
    crown = w.rect(x-a, x+a, y-b, y+b)
    for i in range(4):
        p, q = eaves[i-1], eaves[i]
        r, s = crown[i-1], crown[i]
        roof.face(paint, (*p, cap), (*q, cap), (*s, ridge), (*r, ridge))
        beam(trim, "Standing seam", p, r, .117, cap-.022, ridge-.022, .061)
        n = round(dist(p, q)/.68)
        for j in range(1, n):
            beam(seams, "Blue steel" if large else "Blade", blend(p, q, j/n),
                 blend(r, s, j/n), .028, cap-.012, ridge-.012, .036)
    height = .84 if large else .54
    roof.prism("Blue steel", crown, ridge, ridge+height)
    for i in range(4):
        wall = Wall(crown[i-1], crown[i])
        if wall.width < 3:
            continue
        wall.box(trim, "Skylight", .13, wall.width-.13, -.022, .005, ridge+.1, ridge+height-.1)
        for j in range(1, round(wall.width/1.22)):
            pos = wall.width*j/round(wall.width/1.22)
            wall.box(seams, "Alloy", pos-.034, pos+.034, -.055, 0, ridge+.095, ridge+height-.095)
    roof.prism(paint, w.rect(x-a-.15, x+a+.15, y-b-.15, y+b+.15),
               ridge+height, ridge+height+.115)


def shelter_roof(parts, ring, eave, gable):
    roof, trim, seams = parts
    w = Wall(*ring[:2])
    end = dist(ring[0], ring[3])
    if gable:
        # Ridge along the long wall, folded end triangles close both returns.
        mid = end/2
        for i, j, k in ((1, 2, 1), (3, 0, 0)):
            roof.face("Milk", (*ring[i], eave), (*ring[j], eave),
                      (*w.at(k*w.width, mid), eave+.42))
        for y0, y1, h, k in [(-.31, mid, -.09, .42), (mid, end+.31, .42, -.09)]:
            pts = w.rect(-.25, w.width+.25, y0, y1)
            plate(roof, "Clay sheet", "Soffit",
                  [(*p, eave+z) for p, z in zip(pts, (h, h, k, k))], .095, omit=3 if y1 == mid else 1)
            for j in range(10):
                x = j*w.width/9
                beam(seams, "Clay sheet", w.at(x, y0), w.at(x, y1), .034,
                     eave+h+.089, eave+k+.089, .029, omit=2 if y1 == mid else 0)
        w.box(trim, "Clay sheet", -.28, w.width+.28, mid-.075, mid+.075, eave+.45, eave+.56)
    else:
        def height(p):
            return eave+.39-.116*sum((u-v)*d for u, v, d in zip(p, w.a, w.inward))
        for p, q in pairwise(ring + ring[:1]):
            roof.face("Shell", (*p, eave), (*q, eave), (*q, height(q)), (*p, height(p)))
        cover = w.rect(-.28, w.width+.28, -.48, end+.18)
        plate(roof, "Dull zinc", "Blue steel", [(*p, height(p)) for p in cover], .125)
        for j in range(6):
            x = w.width*j/5
            a, b = w.at(x, -.48), w.at(x, end+.18)
            beam(seams, "Alloy", a, b, .036, height(a)+.112, height(b)+.112, .037)
        w.box(trim, "Blue steel", -.3, w.width+.3, -.5, -.45, eave+.37, eave+.58)


def downhill(bank, ring, floor, parts):
    """Exposed concrete on the deep return, broken by cast ribs and high vents."""
    shell, trim, detail = parts
    for i, xs in ((1, [2.25, 6.8, 11.35, 15.9]), (2, [2, 6, 10])):
        wall = Wall(ring[i], ring[i+1])
        wall.box(shell, "Marine", 0, wall.width, -.064, .02, floor-.27, floor-.105)
        for x in xs:
            wall.box(shell, "Deep", x-.82, x+.82, -.033, .005, floor-1.59, floor-.86)
            wall.box(trim, "Cast", x-.94, x+.94, -.16, .02, floor-1.68, floor-1.59)
            for j in range(5):
                h = floor-1.49+j*.13
                wall.box(detail, "Blade", x-.82, x+.82, -.087, -.012, h, h+.045)
        for a, b in pairwise(xs):
            x = (a+b)/2
            bottom = bank.top(wall.at(x, -.1))-.18
            wall.box(trim, "Formwork", x-.14, x+.14, -.142, .015, bottom, floor-.27)


# First corner in the source ring, finish floor, exposed wall height, door station,
# stair count, and face openings (metres along each of the four oriented edges).
HOUSES = {
    "w1072558003": (3, 11.56, 3.64, 6.75, 2, [
        [(1.96, 2.2, 1.02, 2.66, "window"), (4.44, 1.38, 2.17, 2.91, "vent"),
         (9.37, 1.64, 1.02, 2.66, "window")],
        [(1.9, 1.45, 2, 2.85, "vent"), (5.78, 1.45, 2, 2.85, "vent")],
        [(3.08, 1.92, 1.35, 2.54, "window"), (8.1, 1.92, 1.35, 2.54, "window")],
        [(3.84, 2.3, 1.88, 2.65, "vent")]]),
    "w1072558024": (0, 24.56, 2.83, 1.24, 2, [
        [(2.97, 1.38, .94, 2.14, "window")], [(1.4, 1.44, 1.05, 2.14, "window")],
        [(2.05, 1.26, 1.88, 2.48, "vent")], [(1.4, .9, 1.6, 2.18, "vent")]]),
    "w1072558025": (3, 28.80, 2.52, 1.38, 2, [
        [], [(1.18, 1.1, 1.12, 1.98, "vent")], [(1.52, .83, 1.54, 2.08, "vent")],
        [(1.18, 1.25, 1.12, 1.98, "vent")]]),
    "w1113774806": (3, 26.15, 4.13, 5.1, 4, [
        [(2.2, 2.25, 1.02, 2.86, "window"), (8.5, 2.21, 1.02, 2.86, "window"),
         (11.63, 2.21, 1.02, 2.86, "window"), (14.33, 1.4, 2.4, 3.16, "vent")],
        [(x, 2.41, 1.28, 2.83, "window") for x in (2.25, 6.8, 11.35, 15.9)],
        [(x, 1.82, 2.27, 3.21, "vent") for x in (2, 6, 10, 14)],
        [(x, 2.7, 1.18, 2.61, "window") for x in (3.05, 9.1, 15.15)]]),
}


def house(bank, key, polygon):
    corner, floor, height, door, count, openings = HOUSES[key]
    points = positive(polygon)
    start = points.index(polygon[corner])
    ring = points[start:] + points[:start]
    large = key == "w1113774806"
    south = key == "w1072558003"
    group = 4 if large else 2 if south else 3
    print(key, "terrain", bank.bounds(Polygon(ring)), "floor", floor)
    foundation = Part(1, "Bank contact " + key)
    bank.foundation(foundation, ring, floor, "Lower wall" if large else "Formwork")
    foundation.finish()
    parts = [Part(group, label + key) for label in ("Walls ", "Mid Frames ", "Near Louvres ")]
    if large:
        downhill(bank, ring, floor, parts)
    eave = floor + height
    for i, (a, b) in enumerate(pairwise(ring + ring[:1])):
        wall = Wall(a, b)
        lights = openings[i]
        if i == 0:
            lights = sorted(lights + [(door, 1.18 if large else 1.02, 0, 2.25, "door")])
            stairs(bank, wall, key, door, floor, count)
            if south or large:
                wall.box(parts[1], "Marine", door-1, door+1, -.79, .05, floor+2.56, floor+2.68)
                for x in (door-.79, door+.79):
                    beam(parts[2], "Alloy", wall.at(x), wall.at(x, -.65), .065,
                         floor+2.16, floor+2.49, .081)
        facade(wall, parts, "Milk" if south or group == 3 else "Shell", floor, eave, lights)
    for part in parts:
        part.finish()
    roof = [Part(group, label + key) for label in ("Roof ", "Mid Folded hips ", "Near Seams ")]
    if south or large:
        hip(roof, ring, eave, large)
    else:
        shelter_roof(roof, ring, eave, key == "w1072558024")
    for part in roof:
        part.finish()


def canopy(bank, key, ring, adjacent):
    """Layer 1. A single tapered shed clears the full width of w837594980."""
    assert PLAN["features"][key]["tags"] == {"building": "roof", "layer": "1"}
    assert ring[1] == adjacent[0] and ring[2] == adjacent[3]
    w = Wall(ring[1], ring[2])
    footprint = Polygon(ring)
    roof = Part(6, "Layer 1 sheet " + key)
    steel = Part(6, "Portal frames " + key)
    seats = Part(5, "Mid Steel shoes " + key)
    trim = Part(6, "Mid Eave returns " + key)
    detail = Part(6, "Near Roof folds " + key)
    bearings = Part(5, "Column bearings " + key)

    def soffit(p):
        return 33.68 + .045*sum((x-y)*n for x, y, n in zip(p, w.a, w.inward))

    plate(roof, "Lagoon sheet", "Blue steel", [(*p, soffit(p)) for p in ring], .24)
    for a, b in pairwise(ring + ring[:1]):
        beam(trim, "Alloy", a, b, .06, soffit(a)+.189, soffit(b)+.189, .067)
    for j in range(1, 21):
        a, b = blend(ring[1], ring[2], j/21), blend(ring[0], ring[3], j/21)
        beam(detail, "Mist", a, b, .04, soffit(a)+.226, soffit(b)+.226, .052)

    # Stations measured outwards from the shared building edge. Keep both
    # footings of each bent clear of the existing drain, shrubs and rail.
    spans = [(1.25, 1.55, 14.72), (14.45, 5.8, 14.05), (20.8, 7.8, 13.65)]
    for d, x, r in spans:
        h = soffit(w.at(x, d))
        w.box(steel, "Blue steel", x-.44, r+.44, d-.19, d+.19, h-.82, h-.35)
        for pos, sign in ((x, 1), (r, -1)):
            center = w.at(pos, d)
            foot = w.rect(pos-.42, pos+.42, d-.42, d+.42)
            assert footprint.contains(Polygon(foot))
            lo, hi = bank.bounds(Polygon(foot))
            seat = hi+.26
            print(key, "pier", (d, pos), "bank", round(bank.top(center), 5),
                  "seat", round(seat, 5), "via gap",
                  round(min(Polygon(foot).distance(q) for q in bank.obstacles), 4))
            bank.foundation(bearings, foot, seat)
            w.box(steel, "Blue steel", pos-.225, pos+.225, d-.18, d+.18, seat, h-.82)
            w.box(seats, "Deep", pos-.335, pos+.335, d-.3, d+.3, seat, seat+.095)
            w.box(seats, "Ochre edge", pos-.233, pos+.233, d-.19, d+.19, seat+.58, seat+.73)
            beam(trim, "Blue steel", center, w.at(pos+sign*1.3, d), .18, h-1.93, h-.91, .17)
            for dx in (-.277, .277):
                for dd in (-.238, .238):
                    w.box(detail, "Alloy", pos+dx-.025, pos+dx+.025, d+dd-.025,
                          d+dd+.025, seat+.095, seat+.15)
    for t in (0, .5, 1):
        for (d, x, r), (f, y, s) in pairwise(spans):
            a, b = w.at(x+(r-x)*t, d), w.at(y+(s-y)*t, f)
            beam(steel, "Deep", a, b, .255, soffit(a)-.35, soffit(b)-.35, .35)
    for d in (3.9, 6.6, 9.25, 11.95, 16.55, 18.7):
        w.box(trim, "Alloy", d*.331+.18, w.width-d*.062-.18, d-.065, d+.065,
              soffit(w.at(0, d))-.162, soffit(w.at(0, d)))
    for part in (roof, steel, bearings, trim, seats, detail):
        part.finish()


def headroom(bank, mesh):
    """Minimum driving clearance at the vertices of every clipped face pair.

    Heights on both triangles are affine, so this also catches extrema between
    road vertices. Include the white edge stripes in the road surface.
    """
    road = sh.STRtree([area for area, _ in bank.paving])
    gap = float("inf")
    for vertices, *_ in mesh:
        tri = np.asarray(vertices)
        face = Polygon(tri[:, :2])
        if face.area < 1e-8:
            continue
        for i in road.query(face, predicate="intersects"):
            patch, level = bank.paving[i]
            delta = plane(tri)-level
            for p in sh.get_coordinates(patch.intersection(face)):
                gap = min(gap, float(delta @ (*p, 1)))
    assert 5.5 < gap < 8, gap
    print("Minimum clearance over approach including paint", round(gap, 5))


def assemble(e):
    check()
    scene = e.kit.bpy.context.scene
    scene["Credit"] = e.kit.CREDIT = CREDIT
    scene["Artwork"] = "Open PTY · CC BY 4.0"
    scene["Survey"] = ("Quick #1583. " + PLAN["estimates"] +
                       " Estimated floor levels over cocolipresas. No surveyed heights or access.")
    scene["Footprints"] = ", ".join(AREA["refs"])
    for screen in e.kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location, view.view_distance = (-360, 254, 18), 72
    rings = {key: e.way(key) for key in AREA["refs"]}
    bank = Bank(e, [Polygon(ring) for ring in rings.values()])
    for key, ring in rings.items():
        if key == AREA["feature"]:
            canopy(bank, key, ring, rings["w1113774806"])
        else:
            house(bank, key, ring)
    headroom(bank, e.kit.geometry())


if __name__ == "__main__":
    build(NAME, PLAN, assemble, COLORS, GROUPS)
