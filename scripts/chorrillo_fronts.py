# SPDX-License-Identifier: GPL-3.0-or-later
"""El Chorrillo #1609 · quick street context, 2027-01-01.

The nine cleared Mapillary views in the area brief show attached balconies,
painted apartment bays, small window hoods, screens and shaded shop returns.
These are local patterns only. All placements, dimensions of openings,
untagged roofs and finishes are estimates. No frame identifies a specific lot.
"""

from math import hypot

from shapely import Point, constrained_delaunay_triangles, set_precision, union_all
from shapely.ops import orient

from block_small import HOMES, OPEN, edges, roof_rectangle
from centro_blender import make_poly, number, pieces, surfaces
from pacific_fronts import Pacific


# Body and lower band are paired independently of the roof and glazing.
PAINT = (
    (0xB6D7BB, 0x327762), (0xEDC4AE, 0xAD614D), (0xABCBDE, 0x446A96),
    (0xF0DFB5, 0xAA7647), (0xE7D6CB, 0x81514A), (0xABDAD0, 0x338681),
    (0xE9E4D5, 0x707D80), (0xE6B6B0, 0x80545A),
)


class ChorrilloFront(Pacific):
    areas = ["el-chorrillo"]
    campus_areas = []  # Keep flat parapets alongside the short pitched rows.

    def __init__(self, ref, row):
        super().__init__(ref, row)
        tags = row["tags"]
        body, band = PAINT[(self.variant >> 9) % len(PAINT)]
        if not tags.get("building:colour") and not tags.get("building:material"):
            self.palette[0] = self.palette[7] = body
        self.palette[2] = 0xF0E7D5
        self.palette[5] = band
        self.palette[6] = (0x3D4144, 0x533737, 0x33484A)[self.variant % 3]
        self.has_entry = False

    def _family(self):
        # These keys select cuts in Pacific. A name alone never implies retail.
        if self.kind in OPEN or self.kind in {"grandstand", "yes;roof"}:
            return "open"
        if self.kind in {"retail", "commercial"}:
            return "shop"
        levels = self.row["levels"] or 0
        if self.kind == "apartments" or (self.kind in HOMES and levels >= 3):
            return "gallery" if levels <= 6 and self.seed % 3 else "loggia"
        small = levels <= 2 and 40 <= self.outer.area <= 380
        if self.kind in HOMES or (self.kind == "yes" and small):
            return "house"
        if self.kind == "school" or (self.kind == "yes" and levels >= 3):
            return "gallery"
        return "screen"

    def _top(self, poly, height, levels):
        tags = self.row["tags"]
        shape = tags.get("roof:shape")
        short_row = self.family == "house" and levels <= 2
        if not shape and short_row and self.variant % 4:
            shape = "gabled"
        if shape in {"hipped", "gabled"}:
            rect = roof_rectangle(poly)
            span = rect.area / max(hypot(b[0]-a[0], b[1]-a[1]) for a, b in edges(rect))
            rise = min(span * .12, 1.65, height - 2.7 * levels)
            regular = not poly.interiors and poly.area > .96 * rect.area
            if rise >= .25 and (tags.get("roof:shape") or regular):
                if not tags.get("roof:colour") and not tags.get("roof:material"):
                    self.palette[1] = (0xA75D4B, 0x967169, 0x8D9693)[self.variant % 3]
                if shape == "gabled" and regular and len(poly.exterior.coords) == 5:
                    return self._gable(poly, height, rise)
                if shape == "hipped" and poly.interiors:
                    return self._hip(poly, height, rise)
                self.pitch(poly, shape, height-rise, height)
                return height-rise
        self.roof(poly, height)
        return height

    def _hip(self, poly, height, rise, slot=1):
        # A single central ridge can fall inside a courtyard. Give each wing
        # a high cap and slope down to both the street and the inner eaves.
        inset = rise * 2
        cap = poly.buffer(-inset, join_style="mitre")
        while cap.is_empty and inset > .05:
            inset *= .5
            cap = poly.buffer(-inset, join_style="mitre")
        if cap.is_empty:
            self.roof(poly, height, slot)
            return height
        for p in pieces(cap):
            self.roof(p, height, slot)
        for rim in pieces(poly.difference(cap)):
            for tri in pieces(constrained_delaunay_triangles(rim)):
                ring = orient(tri, sign=-1).exterior.coords
                self.face(slot, [(x, z, height if cap.distance(Point(x, z)) < .001 else height-rise)
                                 for x, z in ring[:-1]])
        return height-rise

    def build(self):
        # The school has a separately coloured hip on just one mapped part.
        # Repartition walls at the eaves to expose the short return where
        # the adjacent flat roof meets the hip. Keep the original pick groups.
        parts = self.row["parts"]
        hips = {k for k, part in parts.items() if part["tags"].get("roof:shape") == "hipped"}
        if not hips:
            return super().build()
        sections, method = surfaces(self.ref, self.row)
        if method != "stepped":
            raise ValueError((self.ref, "review pitched part ownership"))
        eaves = parts.copy()
        for key, height, _, base, _, _ in sections:
            if key in hips:
                eave = round(height - min(1.35, (height-base)*.12), 2)
                eaves[key] = dict(parts[key], tags=dict(parts[key]["tags"], height=eave))
        lowered, _ = surfaces(self.ref, dict(self.row, parts=eaves))
        walls = {key: (top, spans) for key, top, _, _, _, spans in lowered}
        for key, height, basis, base, caps, _ in sections:
            tags = parts.get(key, self.row)["tags"]
            floors = number(tags.get("building:levels")) or None
            top, spans = walls[key]
            polys = [set_precision(p, 0) for cap in caps for p in pieces(make_poly(cap))]
            slot = 1
            if key in hips and tags.get("roof:colour"):
                slot = len(self.palette)
                self.palette.append(int(tags["roof:colour"].removeprefix("#"), 16))
            for poly in polys:
                if key in hips:
                    self._hip(poly, height, height-top, slot)
                else:
                    self.roof(poly, height)
                if base:
                    self.roof(poly, base, 4, down=True)
            shell = union_all(polys).buffer(.002)
            occupied = []
            count = int(floors or 0) - int(number(tags.get("building:min_level")))
            levels = count if count > 0 else max(1, round((height-base)/3.55))
            for edge in sorted(spans, key=self._score, reverse=True):
                if len(occupied) < 2 and self._front(edge, top, levels, shell, occupied,
                                                     flank=bool(occupied)):
                    continue
                self.wall(*edge, 7)
            self.groups.append([key, height, basis, base, floors, len(self.faces)])
        return method, max(g[1] for g in self.groups)

    def _return_windows(self, point, width, depth, bottom, ceiling, last):
        if self.family == "shop" and bottom == 0:
            # Continue the awning onto clear returns, without a second door.
            self._storey(point, width, depth, bottom, ceiling, False, last)
        else:
            super()._return_windows(point, width, depth, bottom, ceiling, last)

    def _storey(self, point, width, depth, bottom, ceiling, main, last):
        """Work entirely inside the party-wall and clearance checks in _front."""
        v = self.variant
        ground = bottom == 0
        shop = self.family == "shop" and ground
        row = self.family == "house"
        gallery = self.family == "gallery"
        if not ground and gallery and depth > .85 and v % 2:
            # Alternate continuous plaster aprons with open metal railings.
            return super()._storey(point, width, depth, bottom, ceiling, main, last)
        balcony = not ground and depth > .78 and (gallery or (row and v % 3 != 0))
        if not ground and not balcony and (not main or self.row["height"] > 22):
            return super()._return_windows(point, width, depth, bottom, ceiling, last)

        # A single estimated entry per parent, including split rows and parts.
        entry = (ground and main and not self.has_entry and width >= 2
                 and self.family != "screen" and ceiling >= 2.4)
        if entry:
            self.has_entry = True
        sill = bottom + (.05 if entry or shop else .15 if balcony else .76)
        head = min(ceiling-.24, bottom + (2.84 if shop else 2.65))
        back = depth - min(.21, depth*.24) if entry else depth

        def wall(l, r, low, high, slot, d=back):
            self.wall(*point(l, d), *point(r, d), low, high, slot)

        def ledge(l, r, front, rear, y, slot):
            self.face(slot, [(*point(t, d), y) for t, d in
                             ((l, front), (l, rear), (r, rear), (r, front))])

        wall(0, width, bottom, sill, 5 if ground or balcony else 7, 0)
        wall(0, width, head, ceiling, 2 if last else 7, 0)
        self.wall(*point(0), *point(0, back), sill, head, 7)
        self.wall(*point(width, back), *point(width), sill, head, 7)
        ledge(0, width, 0, back, sill, 4)
        ledge(0, width, back, 0, head, 4)

        if balcony:
            # Rails seat in both jambs. Posts span from slab to soffit.
            for y in (sill+.45, sill+.91):
                wall(0, width, y, y+.08, 6, .06)
                wall(width, 0, y, y+.08, 6, .13)
                ledge(0, width, .06, .13, y+.08, 6)
                ledge(0, width, .13, .06, y, 4)

        pitch = 3.5 if row or shop else 5.2 + ((v >> 4) % 3)*.45
        bays = max(1, min(12, round(width/pitch)))
        step = width / bays
        door = (v >> 15) % bays if row else (bays-1)//2
        for j in range(bays):
            l, r = j*step, (j+1)*step
            if balcony and j:
                post = [point(l+t, d) for t, d in
                        ((-.06, .13), (.06, .13), (.06, .25), (-.06, .25))]
                for a, b in zip(post, post[1:] + post[:1]):
                    self.wall(*a, *b, sill, head, 6)

            if entry and j == door:
                # Offset the leaf to make room for a tall narrow sidelight.
                light = min(.48, step*.16)
                opening = min(step*.62, 1.15 if row else 1.9)
                a = l + (step-opening-light)/2
                b = a + opening
                lintel = min(head, sill+2.22)
                wall(l, a, sill, lintel, 7)
                wall(b, b+.08, sill, lintel, 2)
                wall(b+.08, b+light, sill, lintel, 3)
                wall(b+light, r, sill, lintel, 7)
                wall(l, r, lintel, head, 3 if row or shop else 2)
                self.wall(*point(a, back), *point(a, depth), sill, lintel, 2)
                wall(a, b, sill, lintel, 6, depth)
                self.wall(*point(b, depth), *point(b, back), sill, lintel, 2)
                ledge(a, b, back, depth, sill, 2)
                ledge(a, b, depth, back, lintel, 4)
            elif shop:
                wall(l, l+.19, sill, head, 5)
                wall(l+.19, r, sill, head-.3, 3 if (j+v) % 3 else 4)
                wall(l+.19, r, head-.3, head, 6)
            else:
                pad = step * (.15 + .03*((j+v) % 4))
                a, b = l+pad, r-pad
                low = sill + (.73 if ground and entry else .51 if balcony else 0)
                wall(l, r, sill, low, 5 if ground else 7)
                wall(l, a, low, head, 7)
                wall(b, r, low, head, 7)
                if j == 0 and step > 3 and (v >> 5) % 3 == 0 and main:
                    self._screen(point, a, b, back, low, head)
                elif not balcony and (j+v) % 2:
                    # Project glass and its shade from the return wall, never
                    # past the surveyed edge. The hood bears on the bay head.
                    glass = back - min(.32, back*.51)
                    hood = back - min(.63, back*.88)
                    wall(a, b, low, head-.12, 3, glass)
                    self.wall(*point(a, back), *point(a, glass), low, head-.12, 2)
                    self.wall(*point(b, glass), *point(b, back), low, head-.12, 2)
                    if low > sill:
                        ledge(a, b, back, glass, low, 4)
                    wall(a, b, head-.12, head, 5, hood)
                    self.wall(*point(a, back), *point(a, hood), head-.12, head, 5)
                    self.wall(*point(b, hood), *point(b, back), head-.12, head, 5)
                    ledge(a, b, glass, hood, head-.12, 4)
                else:
                    wall(a, b, low, head, 3)

            if shop or (entry and j == door):
                self._awning(point, l, r, back, head, shop)

    def _awning(self, point, l, r, back, head, shop):
        """Fold each shade down into the recess, above a clear approach."""
        if head < 2.43:
            return
        l, r = l+.07, r-.07
        run = min(back-.03, 1.12 if shop else .84)
        a, b = point(l, back), point(r, back)
        c, d = point(r, back-run), point(l, back-run)
        lip = head - (.22 if shop else .15)
        self.face(5, [(*d, lip), (*a, head), (*b, head), (*c, lip)])
        self.wall(*d, *c, lip-.08, lip, 2)
        self.face(4, [(*a, head-.08), (*d, lip-.08), (*c, lip-.08), (*b, head-.08)])
        for start, end, y, z in ((a, d, head, lip), (c, b, lip, head)):
            self.face(5, [(*start, y-.08), (*start, y), (*end, z), (*end, z-.08)])

    def _screen(self, point, a, b, back, low, head):
        """Two rows of recessed vents with painted webs and dark reveals."""
        top = head-.08
        base = max(low, top-.74)
        self.wall(*point(a, back), *point(b, back), low, base, 7)
        self.wall(*point(a, back), *point(b, back), base, head, 6)
        edge = (*point(a, back), *point(b, back))
        for y in (base, (base+top)/2, top):
            self.trim(edge, 0, b-a, y, y+.08, .12, 2)
        for x in (0, (b-a-.10)/2, b-a-.10):
            self.trim(edge, x, x+.10, base, head, .08, 2)
