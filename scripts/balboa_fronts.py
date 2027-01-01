# SPDX-License-Identifier: GPL-3.0-or-later
"""Quick context for Balboa and nearby yards, and approaches toward Gamboa.

See evidence/blocks/{balboa-puerto,gamboa-sur}.json (#1612, #1613).
The area views show low eaves, shaded porches and, in Balboa, a deep
civic arcade. Family assignments, cuts, finishes and untagged pitches
are estimates. No frame identifies a particular entrance or footprint.
"""
from math import hypot

from shapely import LineString, set_precision
from shapely.ops import split

from block_small import HOMES, edges, roof_rectangle
from centro_blender import make_poly, number, surfaces
from pacific_fronts import Pacific


class BalboaFront(Pacific):
    areas = ["balboa-puerto", "gamboa-sur"]
    campus_areas = ["balboa-puerto"]

    def _family(self):
        if self.kind in HOMES:
            return "house"
        if self.kind in {"hangar", "train_station", "ruins"}:
            return "screen"
        if self.kind in {"civic", "college", "school", "university", "police"}:
            return "gallery" if self.outer.area >= 200 else "screen"
        if self.kind != "yes":
            return super()._family()

        name = self.row["name"].casefold()
        if name:
            if name.startswith(("car wash", "estación de bomberos")):
                return "screen"
            if (name.startswith(("direcci", "departamento", "autoridad", "ministerio",
                                 "edificio", "parlamento", "teatro", "iglesia", "capilla",
                                 "primera iglesia", "parroquia", "union church"))
                    or "school" in name or "oficinas" in name):
                return "gallery"
            return "shop"

        # All Gamboa rows lack a specific use. Keep small auxiliary roofs
        # and elongated sheds distinct from compact, low porch candidates.
        area = self.outer.area
        if self.row["height"] > 6.4:
            return "gallery" if self.campus else "screen"
        if (85 <= area <= (380 if self.campus else 310)
                and self.row["tags"].get("roof:shape") != "gabled"
                and not self.outer.interiors):
            rect = roof_rectangle(self.outer)
            span = max(hypot(b[0]-a[0], b[1]-a[1]) for a, b in edges(rect))
            if span**2 < 2.25 * rect.area:
                return "house"
        return "screen"

    def __init__(self, ref, row):
        super().__init__(ref, row)
        tags = row["tags"]
        if not tags.get("roof:colour"):
            material = tags.get("roof:material")
            if material == "roof_tiles":
                self.palette[1] = 0x9e5040
            elif self.family in {"screen", "open"} or material == "metal":
                self.palette[1] = (0xa9afac, 0x888f90, 0xb8b5ab)[self.variant % 3]
            elif self.family == "house" and self.variant % 4 == 1:
                self.palette[1] = 0xb7b9af if self.campus else 0x99513f

    def build(self):
        # Pacific caps stepped rows flat. This pair has a mapped gable on
        # one wing and a hip on the parent, both at the same two-level peak.
        if self.ref != "w1343029007":
            return super().build()
        sections, method = surfaces(self.ref, self.row)
        parts = self.row["parts"]
        if len(sections) != 2 or any(base or h != self.row["height"]
                                     for _, h, _, base, _, _ in sections):
            raise ValueError((self.ref, "review shared roof eave"))
        footprints = {key: set_precision(make_poly(part["shapes"][0]), 0)
                      for key, part in parts.items()}
        # The shared edge ends a few millimetres inside the outer wall.
        # Extend it across that rounding gap so a sliver cannot skew the hip.
        first, second = footprints.values()
        seam = first.boundary.intersection(second.boundary)
        a, b = seam.coords
        cut = LineString([(x + .01*(x-u), y + .01*(y-v))
                          for (x, y), (u, v) in ((a, b), (b, a))])
        wings = split(self.outer, cut).geoms
        if len(wings) != 2:
            raise ValueError((self.ref, "review wing boundary"))
        for key, height, basis, base, _, _ in sections:
            tags = parts[key]["tags"]
            levels = number(tags["building:levels"])
            wing = next(p for p in wings if p.contains(footprints[key].representative_point()))
            shape = tags.get("roof:shape", self.row["tags"]["roof:shape"])
            eave = height-.65
            self.pitch(wing, shape, eave, height)
            walls = [(*p, *q, base, eave) for p, q in edges(wing)
                     if self.exterior.covers(LineString([p, q]))]
            occupied = []
            shell = wing.buffer(.002)
            for edge in sorted(walls, key=self._score, reverse=True):
                if len(occupied) < 2 and self._front(edge, eave, int(levels), shell, occupied,
                                                     flank=bool(occupied)):
                    continue
                self.wall(*edge, 7)
            self.groups.append([key, height, basis, base, levels, len(self.faces)])
        return method, self.row["height"]

    def _top(self, poly, height, levels):
        shape = self.row["tags"].get("roof:shape")
        rect = roof_rectangle(poly)
        if not shape and not poly.interiors and poly.area > .78 * rect.area:
            if self.family == "house":
                shape = "hipped" if self.variant % 5 else "gabled"
            elif self.family == "screen" and self.kind != "ruins":
                shape = "gabled"
            elif self.family == "gallery":
                shape = "hipped"
        if shape in {"hipped", "gabled"} and poly.contains(rect.centroid):
            span = max(hypot(b[0]-a[0], b[1]-a[1]) for a, b in edges(rect))
            rise = min(rect.area / span * .12, height * .19, 2.1, height - 2.65*levels)
            if rise >= .25:
                if (shape == "gabled" and len(poly.exterior.coords) == 5
                        and not poly.interiors and poly.area > .96 * rect.area):
                    return self._gable(poly, height, rise)
                eave = height - rise
                self.pitch(poly, shape, eave, height)
                # Keep the drip edge on the surveyed ring. The shade projects
                # over the inset porch, leaving the approach outside untouched.
                self.perimeter(poly, eave-.13, eave, 2)
                return eave-.13
        self.roof(poly, height)
        return height

    def _front(self, edge, top, levels, shell, occupied, *, flank=False):
        if self.kind == "ruins" or (flank and self.outer.area < 85):
            return False
        return super()._front(edge, top, levels, shell, occupied, flank=flank)

    def _storey(self, point, width, depth, bottom, ceiling, main, last):
        if bottom == 0 and main:
            if self.family == "house" and 2.2 <= width <= 4 and depth >= .8 and ceiling >= 2.5:
                return self._porch(point, width, depth, ceiling)
            if self.kind == "civic" and width >= 9 and depth >= 1.25 and ceiling >= 2.85:
                return self._arcade(point, width, depth, ceiling)
            if self.family == "screen" and width >= 3.6 and ceiling >= 2.45:
                return self._shed(point, width, depth, ceiling)
        super()._storey(point, width, depth, bottom, ceiling, main, last)

    def _porch(self, point, width, depth, ceiling):
        """A side porch with one slender post opposite the door jamb."""
        sill = .05
        head = min(ceiling-.21, 2.67)
        rim = [point(0), point(0, depth), point(width, depth), point(width)]
        self.wall(*rim[0], *rim[3], 0, sill, 2)
        self.face(4, [(*p, sill) for p in rim])
        self.wall(*rim[0], *rim[1], sill, head, 7)
        self.wall(*rim[2], *rim[3], sill, head, 7)
        self.face(2, [(*p, head) for p in reversed(rim)])
        self.wall(*rim[0], *rim[3], head, head+.15, 5)
        self.wall(*rim[0], *rim[3], head+.15, ceiling, 7)

        left_post = bool(self.variant & 1)
        t = .42 if left_post else width-.42
        post = [point(t-.07, .08), point(t+.07, .08), point(t+.07, .22), point(t-.07, .22)]
        for a, b in zip(post, post[1:] + post[:1]):
            self.wall(*a, *b, sill, head, 2)
        door = width-1.33 if left_post else .31
        a, b = point(door, depth), point(door+1.02, depth)
        self.wall(*rim[1], *a, sill, head, 7)
        self.wall(*b, *rim[2], sill, head, 7)
        self.wall(*a, *b, sill, 2.16, 6)
        self.wall(*a, *b, 2.16, head, 3)

    def _shed(self, point, width, depth, ceiling):
        """One small shutter or a run of loading bays under a folded hood."""
        small = self.outer.area < 140
        bays = 1 if small else min(7, max(1, round(width / (8 + self.variant % 3))))
        pitch = width / bays
        half = min(pitch*.37, 1.05 if small else 1.95 + .23*((self.variant >> 5) % 4))
        head = min(ceiling-.30, 2.3 if small else 3.55 + .2*((self.variant >> 8) % 4))
        sill = .05
        # Omit the transom where a low gable barely clears the shutter.
        lintel = max(head-.32, sill+2.1) if head >= 2.25 else head
        self.wall(*point(0), *point(width), 0, sill, 2)
        self.wall(*point(0), *point(0, depth), sill, ceiling, 7)
        self.wall(*point(width, depth), *point(width), sill, ceiling, 7)
        rim = [point(0), point(0, depth), point(width, depth), point(width)]
        self.face(4, [(*p, sill) for p in rim])
        self.face(4, [(*p, head) for p in reversed(rim)])
        self.wall(*point(0), *point(width), head, head+.13, 5)
        self.face(1, [(*rim[0], head+.13), (*rim[1], head+.26),
                      (*rim[2], head+.26), (*rim[3], head+.13)])
        self.wall(*rim[1], *rim[2], head+.26, ceiling, 7)
        self.face(4, [(*p, ceiling) for p in reversed(rim)])
        for i in range(bays):
            mid = (i+.5)*pitch
            left, right = mid-half, mid+half
            self.wall(*point(i*pitch, depth), *point(left, depth), sill, head, 7)
            self.wall(*point(right, depth), *point((i+1)*pitch, depth), sill, head, 7)
            self.wall(*point(left, depth), *point(right, depth), sill, lintel, 6)
            self.wall(*point(left, depth), *point(right, depth), lintel, head, 3)
            if i:
                # Short dividing piers end well before each shutter.
                t = i*pitch
                pier = [point(t-.16), point(t+.16), point(t+.16, depth), point(t-.16, depth)]
                for a, b in zip(pier, pier[1:]):
                    self.wall(*a, *b, sill, head, 2)

    def _arcade(self, point, width, depth, ceiling):
        """A single civic frontage with a continuous passage behind the piers."""
        bays = min(9, max(3, round(width/4.4)))
        pitch = width/bays
        sill, thick = .05, .38
        spring = ceiling-.79
        rim = [point(0), point(0, depth), point(width, depth), point(width)]
        self.wall(*point(0), *point(width), 0, sill, 2)
        self.face(4, [(*p, sill) for p in rim])
        self.face(2, [(*p, ceiling) for p in
                      (point(0, depth), point(0, thick), point(width, thick), point(width, depth))])
        self.wall(*point(0, thick), *point(0, depth), sill, ceiling, 7)
        self.wall(*point(width, depth), *point(width, thick), sill, ceiling, 7)
        for i in range(bays):
            l, r = i*pitch, (i+1)*pitch
            a, b = l+.26, r-.26
            for start, end in ((l, a), (b, r)):
                self.wall(*point(start), *point(end), sill, ceiling, 2)
                self.wall(*point(end, thick), *point(start, thick), sill, ceiling, 2)
            self.wall(*point(a), *point(a, thick), sill, spring, 2)
            self.wall(*point(b, thick), *point(b), sill, spring, 2)
            curve = [(a+(b-a)*t, spring+.62*y) for t, y in
                     ((0, 0), (.07, .5), (.25, .87), (.5, 1), (.75, .87), (.93, .5), (1, 0))]
            for (x, h), (z, k) in zip(curve, curve[1:]):
                for d in (0, thick):
                    face = [(*point(x, d), h), (*point(x, d), ceiling),
                            (*point(z, d), ceiling), (*point(z, d), k)]
                    self.face(2, face[::-1] if d else face)
                self.face(4, [(*point(x), h), (*point(z), k),
                              (*point(z, thick), k), (*point(x, thick), h)])
            door = i == bays//2
            low = sill if door else .86
            high = ceiling-.41
            self.wall(*point(l, depth), *point(r, depth), sill, low, 7)
            self.wall(*point(l, depth), *point(l+.62, depth), low, high, 7)
            self.wall(*point(l+.62, depth), *point(r-.62, depth), low, high, 6 if door else 3)
            self.wall(*point(r-.62, depth), *point(r, depth), low, high, 7)
            self.wall(*point(l, depth), *point(r, depth), high, ceiling, 7)
