# SPDX-License-Identifier: GPL-3.0-or-later
"""Quick Canal context, 2027-01-01. See the area registers in evidence/blocks.

The supplied street views inform families only. Occupancy, untagged finishes,
roof pitches, openings and their relationship to the street remain estimates.
"""
from math import hypot

from shapely import Polygon, set_precision, union_all

from block_small import OPEN, edges, roof_rectangle
from centro_blender import make_poly, number, pieces
from pacific_fronts import Pacific


class PortFront(Pacific):
    areas = ["perico-flamenco", "amador-sur", "riberas"]
    campus_areas = ("amador-sur", "riberas")

    def _family(self):
        if self.kind in OPEN:
            return "open"
        if self.kind == "ruins":
            return "ruins"
        if self.kind in ("fire_station", "workshop"):
            return "screen"
        if self.kind != "yes":
            return super()._family()

        area = self.outer.area
        neighborhood = self.row["neighborhood"]
        if neighborhood == "perico-flamenco":
            # Broad, regular shed massing. Keep irregular terminal roofs
            # and the long narrow commercial wings out of this family.
            rect = roof_rectangle(self.outer)
            if (not self.row["name"] and area > 2000 and area > .92 * rect.area
                    and rect.length ** 2 < 22 * rect.area and not self.row["levels"]):
                return "screen"
            if self.row["levels"] == 2 or "Resort" in self.row["name"]:
                return "gallery"
            return "shop" if area >= 120 else "house"
        if neighborhood == "amador-sur":
            return "shop" if area > 4000 else "gallery"
        # A small outline on the service road does not establish a use.
        # Vary compact windows and wider shaded bays by span and stable ID.
        if self.row["levels"] or self.row["name"]:
            return "gallery"
        if area < 240 or (area < 420 and self.seed % 3):
            return "house"
        if area > 1000 and area > .94 * roof_rectangle(self.outer).area:
            return "screen"
        return "gallery"

    def __init__(self, ref, row):
        super().__init__(ref, row)
        tags = row["tags"]
        self.shelter = self.family == "open" and self.outer.area < 800
        self.marina_hall = (row["neighborhood"] == "perico-flamenco" and self.family == "screen"
                            and tags.get("building:material", "metal") in ("metal", "steel"))
        metal = self.family == "screen" or self.outer.area > 4000
        if not tags.get("building:colour") and not tags.get("building:material"):
            walls = ((0xc4c9c7, 0xadb6b7, 0xd3d5ce) if metal else
                     (0xf4eee1, 0xe7e2d5, 0xe5c6a8, 0xdadbd6, 0xe9dbc3))
            self.palette[0] = self.palette[7] = walls[(self.variant >> 9) % len(walls)]
        if not tags.get("roof:colour"):
            material = tags.get("roof:material")
            local_tile = self.campus or self.shelter or self.family == "gallery" or row["parts"]
            tile = material in ("tiles", "roof_tiles") or (not material and not metal and local_tile)
            roofs = ((0xad5340, 0x954237, 0xb6654c) if tile else
                     (0x939fa1, 0xc1c5bf, 0xb8baba))
            self.palette[1] = roofs[(self.variant >> 15) % len(roofs)]
        if metal:
            self.palette[5] = 0x647278

    def _top(self, poly, height, levels):
        if self.family == "screen" and not self.row["tags"].get("roof:shape"):
            rect = roof_rectangle(poly)
            if not poly.interiors and poly.area > .9 * rect.area and height >= 4:
                rise = min(height * .14, 1.2, height - levels * 2.65)
                if rise >= .3:
                    if len(poly.exterior.coords) == 5:
                        return self._gable(poly, height, rise)
                    self.pitch(poly, "gabled", height-rise, height)
                    return height-rise
        roof = self.palette[1]
        top = super()._top(poly, height, levels)
        if self.row["tags"].get("roof:material"):
            self.palette[1] = roof
        return top

    def _canopy(self, poly, height):
        """Thin hipped dock cover. Leave the full span between posts open."""
        shape = self.row["tags"].get("roof:shape", "hipped")
        if (not self.shelter or shape not in ("hipped", "gabled") or height < 3
                or len(poly.exterior.coords) != 5 or poly.interiors
                or poly.area < .95 * roof_rectangle(poly).area):
            return super()._canopy(poly, height)
        eave = height - min(height - 2.65, 1.05)
        beam = eave - .16
        self.pitch(poly, shape, eave, height)
        self.perimeter(poly, beam, eave, 2)
        self.roof(poly, beam, 4, down=True)
        for a, b in edges(poly.buffer(-.58, join_style="mitre")):
            length = hypot(b[0]-a[0], b[1]-a[1])
            count = 1 if length < 15 else round(length/8)
            for j in range(count):
                x = a[0] + (b[0]-a[0])*j/count
                z = a[1] + (b[1]-a[1])*j/count
                post = Polygon([(x+dx, z+dz) for dx, dz in
                                ((-.13, -.13), (.13, -.13), (.13, .13), (-.13, .13))])
                if poly.covers(post) and self._clear(post):
                    self.perimeter(post, 0, beam, 7)

    def _sheet_wall(self, point, width, bottom, sill):
        """Fold back the metal between seams without a duplicate wall."""
        panels = min(16, max(1, round(width/2.6)))
        pitch = width/panels
        for i in range(panels):
            left = i*pitch
            right = left+pitch
            a, b = point(left), point(left+.10, .075)
            c, d = point(right-.10, .075), point(right)
            self.wall(*a, *b, bottom, sill, 5)
            self.wall(*b, *c, bottom, sill, 7)
            self.wall(*c, *d, bottom, sill, 7)
            self.face(4, [(*p, sill) for p in (d, c, b, a)])

    def _return_windows(self, point, width, depth, bottom, ceiling, last):
        if self.family != "screen":
            return super()._return_windows(point, width, depth, bottom, ceiling, last)
        # A high dark slot with two folded metal blades, recessed inside
        # the clear wall cut. Maintain a solid lower service wall.
        head = ceiling - .3
        sill = head - min(.96, (ceiling-bottom)*.23)
        depth = min(.42, depth)
        if self.marina_hall and bottom == 0:
            self._sheet_wall(point, width, bottom, sill)
        else:
            self.wall(*point(0), *point(width), bottom, sill, 7)
        self.wall(*point(0), *point(width), head, ceiling, 5)
        self.wall(*point(0), *point(0, depth), sill, head, 2)
        self.wall(*point(width, depth), *point(width), sill, head, 2)
        self.wall(*point(0, depth), *point(width, depth), sill, head, 6)
        for i in range(4):
            low = sill + i*(head-sill)/3
            high = low + (.08 if i in (1, 2) else 0)
            strip = [(*point(0), low), (*point(0, depth), high),
                     (*point(width, depth), high), (*point(width), low)]
            self.face(4 if i == 3 else 5, strip[::-1] if i == 3 else strip)
            if i in (1, 2):
                self.wall(*point(0), *point(width), low-.05, low, 5)
                self.face(4, [(*point(0), low-.05), (*point(width), low-.05),
                              (*point(width, depth), high), (*point(0, depth), high)])

    def _upper(self, point, width, depth, bottom, ceiling):
        """Set paired lights behind a shared lintel and full-depth piers."""
        bays = min(9, max(1, round(width/(3.3 + .3*(self.variant % 4)))))
        pitch = width/bays
        pad = min(.95, pitch*.2)
        recess = min(depth, .36 + .08*((self.variant >> 5) % 4))
        sill = bottom + min(.82, (ceiling-bottom)*.28)
        head = min(ceiling-.36, sill+1.62)
        self.wall(*point(0), *point(width), bottom, sill, 7)
        self.wall(*point(0), *point(width), head, ceiling, 2)
        end = 0
        for i in range(bays):
            left, right = i*pitch+pad, (i+1)*pitch-pad
            self.wall(*point(end), *point(left), sill, head, 7)
            a, b = point(left), point(left, recess)
            c, d = point(right, recess), point(right)
            self.wall(*a, *b, sill, head, 2)
            self.wall(*c, *d, sill, head, 2)
            self.face(2, [(*p, sill) for p in (a, b, c, d)])
            self.face(4, [(*p, head) for p in (d, c, b, a)])
            if right-left > 1.9:
                mid = (left+right)/2
                p, q = point(mid-.05, recess), point(mid+.05, recess)
                self.wall(*b, *p, sill, head, 3)
                self.wall(*p, *q, sill, head, 2)
                self.wall(*q, *c, sill, head, 3)
            else:
                self.wall(*b, *c, sill, head, 3)
            end = right
        self.wall(*point(end), *point(width), sill, head, 7)

    def _storey(self, point, width, depth, bottom, ceiling, main, last):
        if bottom and self.family in ("house", "gallery", "shop"):
            return self._upper(point, width, depth, bottom, ceiling)
        if self.family != "shop" or bottom or ceiling < 2.65:
            return super()._storey(point, width, depth, bottom, ceiling, main, last)

        # Fold the commercial canopy back from a thin outer fascia. All
        # columns and glazing stay within Pacific's checked entrance cut.
        head = min(ceiling-.38, 3.35)
        run = depth*.76
        self.wall(*point(0), *point(width), head, head+.11, 2)
        self.face(2, [(*point(0), head+.11), (*point(0, run), head+.29),
                      (*point(width, run), head+.29), (*point(width), head+.11)])
        self.wall(*point(0, run), *point(width, run), head+.29, ceiling, 7)
        for t in (0, width):
            side = [(*point(t), head+.11), (*point(t, run), head+.29),
                    (*point(t, run), ceiling), (*point(t), ceiling)]
            self.face(7, side[::-1] if t == 0 else side)
        glass = depth*.83
        for y, back in ((head, glass), (ceiling, run)):
            self.face(4, [(*point(0), y), (*point(width), y),
                          (*point(width, back), y), (*point(0, back), y)])
        self.wall(*point(0), *point(0, glass), 0, head, 7)
        self.wall(*point(width, glass), *point(width), 0, head, 7)
        bays = min(13, max(1, round(width/4.4)))
        for i in range(bays):
            left, right = width*i/bays, width*(i+1)/bays
            if main and i == (bays-1)//2:
                center = (left+right)/2
                half = min(1.05, (right-left)*.39)
                a, b = point(center-half, glass), point(center-half, depth)
                c, d = point(center+half, depth), point(center+half, glass)
                self.wall(*point(left, glass), *a, 0, head, 3)
                self.wall(*d, *point(right, glass), 0, head, 3)
                self.wall(*a, *d, 2.22, head, 3)
                self.wall(*a, *b, 0, 2.22, 2)
                self.wall(*b, *c, 0, 2.22, 6)
                self.wall(*c, *d, 0, 2.22, 2)
                self.face(4, [(*p, 2.22) for p in (d, c, b, a)])
            else:
                self.wall(*point(left, glass), *point(right, glass), 0, .56, 7)
                self.wall(*point(left, glass), *point(right, glass), .56, head, 3)
            if i:
                post = Polygon([point(left+dx, d) for dx, d in
                                ((-.09, .04), (.09, .04), (.09, .23), (-.09, .23))])
                self.perimeter(post, 0, head, 2)

    def build(self):
        row = self.row
        height = row["height"]
        if self.family == "ruins":
            # Retain mapped profiles without inferring an active frontage.
            top = self._top(self.outer, height, row["levels"] or 1)
            self.perimeter(self.outer, 0, top, 7)
            self.groups.append([self.ref, height, row["basis"], 0, row["levels"], len(self.faces)])
            return "outline", height

        # The two compounds here have no independently elevated parts.
        # Keep unknown levels null and share the parent peak. Defer any
        # actual height steps or raised parts to the standard partition.
        parts = row["parts"]
        for part in parts.values():
            tags = part["tags"]
            if (any(k in tags for k in ("height", "min_height", "building:min_level"))
                    or number(tags.get("building:levels")) not in (0, row["levels"])):
                return super().build()
        if not parts:
            return super().build()

        # Brisas has alternating hip and gable parts. Miraflores has two
        # uncounted edge strips. Cut each cap once, without a second roof
        # underneath. Only the exterior receives walls or entrances.
        pitched = any(p["tags"].get("roof:shape") in ("hipped", "gabled")
                      for p in parts.values())
        # The narrowest gable spans about 3.6 m. Keep the common rise
        # within the pitch helper's span limit even on those connectors.
        top = height - .50 if pitched else height
        remaining = make_poly(row["outline"])
        for key, part in sorted(parts.items()):
            tags = part["tags"]
            patch = remaining.intersection(union_all([make_poly(s) for s in part["shapes"]]))
            remaining = remaining.difference(patch)
            shape = tags.get("roof:shape")
            levels = number(tags.get("building:levels")) or None
            for cap in pieces(patch):
                poly = set_precision(cap, 0)
                if shape in ("hipped", "gabled"):
                    self.pitch(poly, shape, top, height)
                else:
                    self.roof(poly, height)
                    self.perimeter(poly, top, height, 7)
            self.groups.append([key, height, row["basis"], 0, levels, len(self.faces)])
        for cap in pieces(remaining):
            self.roof(cap, top)
        walls = [(*a, *b, 0, top) for a, b in edges(self.outer)]
        shell = self.outer.buffer(.002)
        occupied = []
        for edge in sorted(walls, key=self._score, reverse=True):
            if len(occupied) < 4 and self._front(edge, top, row["levels"] or 1,
                                                 shell, occupied, flank=bool(occupied)):
                continue
            self.wall(*edge, 7)
        self.groups.append([self.ref, height, row["basis"], 0, row["levels"], len(self.faces)])
        return "stepped", height
