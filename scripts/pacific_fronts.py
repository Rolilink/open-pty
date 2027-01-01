"""Quick, provisional street context for Ciudad del Saber and Santa María.

Only the plan supplies individual facts. Roofs without tags, finishes, bay
spacing, entrances and any uncounted floor divisions are visual estimates.
No photo is assigned to an individual outline. Keep all site reviews open.
"""
# SPDX-License-Identifier: GPL-3.0-or-later
# 2027-01-01 · Estimated shade, openings and returns for #1253 and #911.
# 2027-01-01 · Deepen provisional campus galleries and boulevard setbacks.
import json
from functools import lru_cache
from math import hypot

from shapely import LineString, Polygon, STRtree, set_precision, union_all

from block_small import HOMES, edges, roof_rectangle
from blocks_blender import Block
from centro_blender import PIN, ROOT, make_poly, number, pieces, surfaces

__all__ = ["Pacific"]


@lru_cache(maxsize=2)
def _neighbors(area):
    # Include both sides of a tile seam. The builder receives just one row.
    plan = json.loads((ROOT / ".cache/blocks" / f"{area}-plan.json").read_text())
    if plan["pin"] != PIN or plan["area"] != area:
        raise ValueError("Check Pacific plan and source pin")
    rows = plan["buildings"]
    return list(rows), STRtree([make_poly(row["outline"]) for row in rows.values()])


class Pacific(Block):
    """Provisional families only. Use the ordinary Block constructor and bake."""

    areas = ("saber", "santa-maria")
    campus_areas = ("saber",)

    def __init__(self, ref, row):
        if row["neighborhood"] not in self.areas:
            raise ValueError((ref, "outside Pacific plans"))
        super().__init__(ref, row)
        self.campus = row["neighborhood"] in self.campus_areas
        self.ids, self.neighbors = _neighbors(row["neighborhood"])
        self.outer = set_precision(make_poly(row["outline"]), 0)
        self.exterior = self.outer.exterior.buffer(.015)
        self.family = self._family()
        # Mix nearby numeric IDs before choosing independent design parameters.
        self.variant = v = (self.seed * 2654435761) & 0xffffffff
        tags = row["tags"]
        # Keep this review local even if other districts adopt the builder.
        self.relief = (row["neighborhood"] in ("saber", "santa-maria")
                       and not row["parts"] and self.outer.area >= 110
                       and self.family in ("gallery", "loggia", "shop", "house"))
        # A low glazed pavilion is one estimate for simple, uncounted halls.
        # Do not assign a particular photograph or change the picked levels.
        self.pavilion = (self.relief and self.campus and self.family == "gallery"
                         and row["basis"] == "type" and not row["levels"]
                         and not tags.get("roof:shape") and row["height"] <= 6
                         and 180 <= self.outer.area <= 650 and v % 4 == 0
                         and len(self.outer.exterior.coords) == 5)
        if not tags.get("building:colour"):
            walls = ((0xf0eadc, 0xe5e2d6, 0xf2ede2, 0xdddcd2) if self.campus else
                     (0xe3ded3, 0xd8d7d0, 0xede8df, 0xd5cfc5, 0xe2e4df))
            self.palette[0] = self.palette[7] = walls[(v >> 7) % len(walls)]
        if not tags.get("roof:colour"):
            roofs = ((0x974d41, 0xab5745, 0x8b423a, 0xb6624a) if self.campus else
                     (0x9f8f80, 0xada49b, 0x95867e, 0xb2b5b1))
            self.palette[1] = roofs[(v >> 13) % len(roofs)]
        self.palette[2] = 0xf4efe3 if self.campus else 0xefece5
        self.palette[3] = (0x698389, 0x789092, 0x657d7b, 0x839394)[(v >> 20) % 4]
        self.palette[5] = ((0x81473b, 0x975543, 0x78463d) if self.campus else
                           (0x74675c, 0x93887d, 0x666e70))[(v >> 17) % 3]
        self.palette[6] = 0x273a40

    def _family(self):
        kind = self.kind
        if kind in {"roof", "yes;roof", "grandstand", "carport"}:
            return "open"
        if kind in HOMES:
            return "house"
        if kind in {"apartments", "hotel"}:
            return "loggia"
        if kind in {"warehouse", "industrial", "service", "garage", "parking", "boathouse"}:
            return "screen"
        if kind in {"commercial", "retail", "bank"}:
            return "shop"
        if self.outer.area < 110:
            return "screen"
        if self.campus:
            if self.outer.interiors:
                return "shop"
            if kind == "yes" and self.outer.area > 1500 and not self.row["levels"]:
                return "screen"
            return "gallery"
        return "shop" if self.business or self.row["name"] else "screen"

    def _top(self, poly, height, levels):
        tags = self.row["tags"]
        shape = tags.get("roof:shape")
        rect = roof_rectangle(poly)
        if not shape and not poly.interiors and poly.area > .78 * rect.area:
            if self.campus and self.family in ("gallery", "house", "screen", "loggia"):
                hip = self.pavilion or self.family == "house" or self.variant % 3 == 0
                shape = "hipped" if hip else "gabled"
            elif self.family == "house" and self.variant % 4 == 0:
                shape = "hipped"
            elif self.kind in ("warehouse", "industrial"):
                shape = "gabled"
        # Keep the ridge inside the footprint and leave headroom even for
        # one-storey gables. Irregular wings retain the mapped flat cap.
        if shape in ("hipped", "gabled") and poly.contains(rect.centroid):
            narrow = rect.area / max(hypot(b[0]-a[0], b[1]-a[1]) for a, b in edges(rect))
            rise = min(2.15, narrow * .14, height * .20, height - 2.68 * levels)
            if self.relief and self.campus and not tags.get("roof:shape"):
                # Fit a fuller fold under the same peak, including the gable lip.
                reserve = .24 if shape == "gabled" else 0
                rise = min(3.05, narrow * .15, height * .32, height - 2.48 * levels - reserve)
            if rise >= .25:
                if (shape == "gabled" and self.campus and len(poly.exterior.coords) == 5
                        and not poly.interiors and poly.area > rect.area*.96):
                    return self._gable(poly, height, rise)
                self.pitch(poly, shape, height-rise, height)
                return height-rise
        if self.campus and not tags.get("roof:colour"):
            self.palette[1] = (0xc5bcb0, 0xbabbb4, 0xbab0a0)[self.variant % 3]
        # Step the cap down around an inset upper volume on clear boulevard
        # blocks. Keep mapped parts, shared edges and specified roofs intact.
        if (self.relief and not self.campus and not shape and height >= 10
                and self.family in ("loggia", "shop") and not poly.interiors
                and self._clear(poly)):
            step = min(1.85, height - levels*2.65)
            core = poly.buffer(-1.2 - .35*(self.variant % 4), join_style="mitre")
            if (step >= .65 and isinstance(core, Polygon) and core.area > .32*poly.area
                    and poly.contains_properly(core)):
                self.roof(poly.difference(core), height-step, 2)
                self.perimeter(core, height-step, height, 7)
                self.roof(core, height)
                return height-step
        self.roof(poly, height)
        return height

    def _gable(self, poly, height, rise):
        """A thin folded roof above two recessed end triangles, all in plan."""
        corners = [a for a, b in edges(poly)]
        a, b, c, d = corners
        if hypot(b[0]-a[0], b[1]-a[1]) > hypot(c[0]-b[0], c[1]-b[1]):
            a, b, c, d = b, c, d, a
        eave = height-rise
        thick = min(.24, rise*.36)
        top = eave-thick

        def section(l, r):
            mid = ((l[0]+r[0])/2, (l[1]+r[1])/2)
            return [(*l, eave), (*mid, height), (*r, eave)]

        front, rear = section(a, b), section(d, c)
        for i in (0, 1):
            self.face(1, [front[i], rear[i], rear[i+1], front[i+1]])
        self.wall(*b, *c, top, eave, 5)
        self.wall(*d, *a, top, eave, 5)
        for near, far in ((front, rear), (rear[::-1], front[::-1])):
            end = LineString([near[0][:2], near[2][:2]])
            length = hypot(far[1][0]-near[1][0], far[1][1]-near[1][1])
            inset = min(.14, 1.15/length) if self._clear(end) else 0
            lip = [(x, z, y-thick) for x, z, y in near]
            back = [(x+(u-x)*inset, z+(v-z)*inset, y)
                    for (x,z,y), (u,v,_) in zip(lip, far)]
            for i in (0, 1):
                self.face(5, [lip[i], near[i], near[i+1], lip[i+1]])
                if inset:
                    self.face(4, [lip[i], lip[i+1], back[i+1], back[i]])
            if inset:
                self.face(2, [lip[0], back[0], back[2], lip[2]])
            self.face(4 if inset else 7, back)
        return top

    def _clear(self, shape):
        nearby = self.neighbors.query(shape, predicate="dwithin", distance=.16)
        return all(self.ids[i] == self.ref for i in nearby)

    def _canopy(self, poly, height):
        # A mapped canopy can overlap a taller wall. Preserve the roof ring,
        # but place supports only on clear ground under the exposed span.
        # A narrow lip over a deeper recessed beam. Offset the whole polygon
        # so the soffit follows re-entrant corners and any holes in the roof.
        lip = height - .21
        underside = height - .53
        core = poly.buffer(-.23, join_style="mitre")
        self.roof(poly, height)
        self.perimeter(poly, lip, height, 5)
        for p in pieces(poly.difference(core)):
            self.roof(p, lip, 2, down=True)
        for p in pieces(core):
            self.perimeter(p, underside, lip, 2)
            self.roof(p, underside, 4, down=True)
        free = poly
        for i in self.neighbors.query(poly, predicate="intersects"):
            if self.ids[i] != self.ref:
                free = free.difference(self.neighbors.geometries[i])

        def square(x, z, half):
            return [(x-half, z-half), (x+half, z-half), (x+half, z+half), (x-half, z+half)]

        placed = []
        for inset in pieces(free.buffer(-.69, join_style="mitre")):
            for a, b in edges(inset.simplify(.32)):
                length = hypot(b[0]-a[0], b[1]-a[1])
                n = max(1, round(length/max(7, poly.length/18)))
                for i in range(n):
                    x, z = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n
                    if any(hypot(x-u, z-v) < 2.5 for u, v in placed):
                        continue
                    cap = Polygon(square(x, z, .26))
                    if not core.covers(cap) or not self._clear(cap):
                        continue
                    pier = Polygon(square(x, z, .16))
                    bearing = underside-.22
                    self.perimeter(pier, 0, bearing, 2)
                    # Splay the shaft into its bearing with four faces.
                    for (p, q), (a1, b1) in zip(edges(pier), edges(cap)):
                        self.face(5, [(*p, bearing), (*a1, underside),
                                      (*b1, underside), (*q, bearing)])
                    placed.append((x, z))

    def _score(self, edge):
        x, z, a, b = edge[:4]
        dx, dz = a-x, b-z
        length = hypot(dx, dz)
        sx, sz = self.row["street"]
        along = ((sx-x)*dx + (sz-z)*dz) / length
        out = ((sx-x)*dz - (sz-z)*dx) / length
        distance = hypot(out, max(-along, along-length, 0))
        # A road point can fall inside the outline. Still prefer its nearest
        # substantial wall over a short bevel at a corner.
        return min(length, 32)**.6 / (5 + distance + max(0, -out)*3)

    def _front(self, edge, top, levels, shell, occupied, *, flank=False):
        x, z, a, b, lo, hi = edge
        length = hypot(a-x, b-z)
        if length < 3.2 or hi < top or (top-lo)/levels < 2.1:
            return False
        u, v = (a-x)/length, (b-z)/length
        variant = self.variant
        house = self.family == "house"
        margin = min(length*.14, .45 + (variant >> 8) % 5 * .16)
        # Leave masonry at the ends of secondary cuts for the full depth
        # of the entrance around the corner. Never cut through a party wall.
        if occupied:
            margin = max(margin, min(length*.23, 1.95))
        width = min(length-2*margin, 19 if house else 84)
        if flank:
            width = min(width, length*.77, 56)
            if width < 2.4:
                return False
        offset = margin + (length-2*margin-width)*(.34 + .16*(variant % 3))

        def point(t, d=0):
            return x+u*(offset+t)-v*d, z+v*(offset+t)+u*d

        left, right = point(0), point(width)
        line = LineString([left, right])
        if not self.exterior.covers(line) or not self._clear(line):
            return False
        depth = min(width*.23, {"gallery": 1.84, "shop": 1.32, "screen": .86,
                               "house": 1.17, "loggia": 1.62}[self.family])
        depth *= .83 + .05*((variant >> 11) % 4)
        if self.relief and width >= 5:
            depth = min(width*.26, depth * (1.55 if self.family == "shop" else 1.38))
        if flank:
            depth = min(depth, (.82 if self.relief else .38) + .08*(variant % 4))
        while depth >= .28:
            cut = Polygon([left, right, point(width, depth), point(0, depth)])
            if (shell.covers(cut) and self._clear(cut)
                    and all(cut.distance(p) > .04 for p in occupied)):
                break
            depth *= .6
        else:
            return False
        main = not occupied
        occupied.append(cut)
        # Keep the entrance in place on long blocks. Treat the ends as
        # separate shallow groups using the same corner and clearance checks.
        for p, q in (((x, z), left), (right, (a, b))):
            if not flank and not house and hypot(q[0]-p[0], q[1]-p[1]) >= 7:
                if self._front((*p, *q, lo, hi), top, levels, shell, occupied, flank=True):
                    continue
            self.wall(*p, *q, lo, top, 7)
        # Break some house fronts into a deep entrance and a separate,
        # shallower window behind a broad pier. Vary the entrance side.
        split = house and width >= 5.6 and (not self.campus or variant % 2)
        entry = min(width*.42, 2.2 + (variant >> 9) % 5 * .31)
        pier = min(width*.14, 1.15)
        for i in range(levels):
            bottom = lo + (top-lo)*i/levels
            ceiling = lo + (top-lo)*(i+1)/levels
            last = i == levels-1
            if flank:
                self._return_windows(point, width, depth, bottom, ceiling, last)
            elif split and (i == 0 or variant % 3 == 0):
                first = bool(variant & 1)
                start = entry if first else width-entry-pier
                end = start+pier
                self.wall(*point(start), *point(end), bottom, ceiling, 7)
                self._storey(point, start, depth if first else depth*.54,
                             bottom, ceiling, first, last)
                self._storey(lambda t, d=0: point(t+end, d), width-end,
                             depth*.54 if first else depth, bottom, ceiling, not first, last)
            else:
                self._storey(point, width, depth, bottom, ceiling, main, last)
        return True

    def _return_windows(self, point, width, depth, bottom, ceiling, last):
        """Shallow window groups on exposed returns, high vents on service walls."""
        service = self.family == "screen"
        floor = ceiling-bottom
        sill = bottom + (floor*.61 if service else min(.96, floor*.32))
        head = min(ceiling-(.4 if last else .29), sill+(1.04 if service else 1.55))
        if bottom == 0:
            self.wall(*point(0), *point(width), 0, .3, 5 if self.campus else 2)
            bottom = .3
        self.wall(*point(0), *point(width), bottom, sill, 7)
        fascia = max(head, ceiling-.24) if last and self.campus else ceiling
        self.wall(*point(0), *point(width), head, fascia, 7)
        self.wall(*point(0), *point(width), fascia, ceiling, 5)
        self.wall(*point(0), *point(0, depth), sill, head, 2)
        self.wall(*point(width, depth), *point(width), sill, head, 2)
        rim = [point(0), point(0, depth), point(width, depth), point(width)]
        self.face(2, [(*p, sill) for p in rim])
        self.face(4, [(*p, head) for p in reversed(rim)])

        bays = max(1, min(10, round(width/(6 if service else 4.5))))
        gap = width/bays*(.24 + .04*((self.variant >> 6) % 4))
        pitch = (width+gap)/bays
        # Bring the intermediate masonry forward so the end elevation reads
        # as individual deep openings when seen along the street.
        pier = depth*.26 if self.relief and depth >= .55 else depth
        for j in range(bays):
            start = j*pitch
            end = start+pitch-gap
            self.wall(*point(start, depth), *point(end, depth), sill, head, 3)
            if j+1 < bays:
                nxt = (j+1)*pitch
                if pier < depth:
                    self.wall(*point(end, depth), *point(end, pier), sill, head, 2)
                    self.wall(*point(nxt, pier), *point(nxt, depth), sill, head, 2)
                self.wall(*point(end, pier), *point(nxt, pier), sill, head, 7)

    def _storey(self, point, width, depth, bottom, ceiling, main, last):
        """Build the exposed faces of a recess, without an underlying wall."""
        family, v = self.family, self.variant
        ground = bottom == 0
        gallery = family == "gallery"
        home = family == "house"
        screened = family == "screen"
        shop = family == "shop" or self.pavilion
        deep = self.relief and width >= 5 and depth >= 1.1
        balcony = not ground and (gallery or family == "loggia" or (home and v % 3 == 1))
        sill = bottom + (.05 if ground else .13 if balcony else .68)
        head = ceiling - min(.44 if last else .34, (ceiling-bottom)*.15)
        if ground:
            # Some tagged levels allow barely 2.3 m per floor. Thin the
            # shade there without changing either the levels or the peak.
            head = max(head, min(ceiling-.12, sill+2.08))
        if home and not balcony:
            head = min(head, bottom+2.74)
        if not main and ground and home:
            sill += .74
        if home and not balcony and not ground:
            depth *= .43
        # Reserve the back of the checked cut for door and window reveals.
        back_plane = depth
        reveal = deep and main and not shop and depth >= 1.1
        if ground and main:
            depth -= min(.42 if deep else .19, depth*.18)
        elif reveal:
            depth -= .18

        def horizontal(start, end, y, slot):
            self.face(slot, [(*p, y) for p in (point(0, start), point(0, end),
                                              point(width, end), point(width, start))])

        def jambs(start, end, low, high):
            self.wall(*point(0, start), *point(0, end), low, high, 7)
            self.wall(*point(width, end), *point(width, start), low, high, 7)

        def panel(start, end, low, high, slot):
            self.wall(*point(start, depth), *point(end, depth), low, high, slot)

        def opening(start, end, low, high, slot, inset):
            if not inset:
                panel(start, end, low, high, slot)
                return
            a, b = point(start, depth), point(start, depth+inset)
            c, d = point(end, depth+inset), point(end, depth)
            self.wall(*a, *b, low, high, 2)
            self.wall(*b, *c, low, high, slot)
            self.wall(*c, *d, low, high, 2)
            self.face(4, [(*p, high) for p in (d, c, b, a)])
            self.face(2, [(*p, low) for p in (a, b, c, d)])

        # A solid gallery apron has a coping, an inner face and a walkable
        # ledge. Keep the floor and side returns out of the apron itself.
        setback = .22 if deep and balcony else 0
        lip = min(depth*.48, .28 + setback) if balcony else 0
        handrail = balcony and lip >= .23 and width > 4 and (not gallery or v % 3 != 0)
        rail = sill + (.58 if handrail else .83) if balcony else sill
        if setback:
            # Expose the slab nose and both short returns below the apron.
            self.wall(*point(0), *point(width), bottom, sill, 2)
            horizontal(0, setback, sill, 2)
            jambs(0, setback, sill, rail)
        self.wall(*point(0, setback), *point(width, setback),
                  sill if setback else bottom, rail, 7 if balcony else 2)
        if balcony:
            horizontal(setback, lip, rail, 2)
            self.wall(*point(width, lip), *point(0, lip), sill, rail, 2)
            jambs(0, lip, rail, head)
            if handrail:
                # The rail bears against the jambs and the back of each post.
                front, back = lip-.10, lip-.02
                low, high = rail+.27, rail+.35
                self.wall(*point(0, front), *point(width, front), low, high, 5)
                self.wall(*point(width, back), *point(0, back), low, high, 5)
                horizontal(front, back, high, 5)
                horizontal(back, front, low, 4)
        horizontal(lip, depth, sill, 4)
        jambs(lip, depth, sill, head)
        horizontal(depth, 0, head, 4)
        # Fold the shade back into the validated recess. The sloping top,
        # fascia and underside stay inside the footprint even at tight corners.
        shade = 5 if gallery or screened or self.campus else 2
        if ceiling-head >= .3 and depth >= .48:
            run = min(depth*.72, 1.32) if deep else min(depth*.64, .64)
            self.wall(*point(0), *point(width), head, head+.14, shade)
            self.face(1 if self.campus else 5, [
                (*point(0), head+.14), (*point(0, run), head+.27),
                (*point(width, run), head+.27), (*point(width), head+.14)])
            self.wall(*point(0, run), *point(width, run), head+.27, ceiling, 7)
            horizontal(run, 0, ceiling, 4)
            for t in (0, width):
                side = [(*point(t), head+.14), (*point(t, run), head+.27),
                        (*point(t, run), ceiling), (*point(t), ceiling)]
                self.face(7, side[::-1] if t == 0 else side)
        else:
            self.wall(*point(0), *point(width), head, ceiling, shade if ceiling-head < .6 else 7)

        step = {"house": 3.6, "gallery": 4.35, "screen": 6.4, "shop": 3.3, "loggia": 4.9}[family]
        bays = min(15 if main else 8, max(1, round(width/(step + ((v >> 4) % 4)*.38))))
        pitch = width/bays
        door = (bays-1)//2 if not home else (v >> 16) % bays
        for j in range(bays):
            l, r = j*pitch, (j+1)*pitch
            if ground and main and j == door:
                half = min(pitch*.4, 1.8 if screened else .62 if home else 1.16)
                mid = (l+r)/2
                lintel = min(head, sill+(3.6 if screened else 2.27))
                side = 3 if shop else 7
                panel(l, mid-half, sill, lintel, side)
                panel(mid+half, r, sill, lintel, side)
                panel(l, r, lintel, head, 7 if home or screened else 3)
                opening(mid-half, mid+half, sill, lintel, 5 if home else 6, back_plane-depth)
            elif screened:
                split = sill + (head-sill)*.68
                panel(l, r, sill, split, 7 if self.kind != "parking" else 4)
                panel(l, r, split, head, 3)
            elif shop:
                panel(l, r, sill, head-.21, 3)
                panel(l, r, head-.21, head, 4)
            else:
                # Leave broad plaster piers around smaller window groups.
                low = sill
                if balcony or ground and (main or not home):
                    low += .74 if ground else .45
                pad = pitch*(.14 + .03*((v >> 3) % 4))
                if (j + (v >> 9)) % 4 == 0:
                    pad *= 1.28
                panel(l, r, sill, low, 2 if ground else 7)
                panel(l, l+pad, low, head, 7)
                inset = .18 if reveal else 0
                if r-l-2*pad > 3.6:
                    mid = (l+r)/2
                    opening(l+pad, mid-.24, low, head, 3, inset)
                    panel(mid-.24, mid+.24, low, head, 7)
                    opening(mid+.24, r-pad, low, head, 3, inset)
                else:
                    opening(l+pad, r-pad, low, head, 3, inset)
                panel(r-pad, r, low, head, 7)
            # Keep short house windows free of a second set of uprights.
            # Space storefront columns over pairs of narrow glass panels.
            if home and not balcony and depth < .72:
                continue
            if j and (not (screened or shop) or j % 2 or pitch > 5):
                # Free-standing posts stop at the soffit. On upper galleries
                # their feet fit entirely on the coping.
                half = .08 if shop else .16 if gallery else .2
                end = lip-.10 if handrail else lip-.02 if balcony else min(.39, depth*.7)
                front = setback+.02
                post = [point(l-half, front), point(l+half, front),
                        point(l+half, end), point(l-half, end)]
                bearing = head
                if deep and head-rail > 1.25:
                    # Flare into the soffit behind the fascia, clear of glass.
                    bearing -= .3
                    back = min(depth-.08, end+.54)
                    cap = [point(l-half-.12, front), point(l+half+.12, front),
                           point(l+half+.12, back), point(l-half-.12, back)]
                    for k in range(4):
                        self.face(2, [(*post[k-1], bearing), (*cap[k-1], head),
                                      (*cap[k], head), (*post[k], bearing)])
                for p, q in zip(post, post[1:] + post[:1]):
                    self.wall(*p, *q, rail, bearing, 5 if screened else 2)

    def build(self):
        row = self.row
        if row["parts"]:
            sections, method = surfaces(self.ref, row)
            if method != "stepped":
                raise ValueError((self.ref, "review part ownership"))
        else:
            walls = [[*a, *b, 0, row["height"]] for a, b in edges(self.outer)]
            sections = [(self.ref, row["height"], row["basis"], 0, [row["outline"]], walls)]
            method = "outline"
        for key, height, basis, base, caps, walls in sections:
            tags = row["tags"] if key == self.ref else row["parts"][key]["tags"]
            floors = number(tags.get("building:levels")) or None
            # Only geometry uses the estimated divisions. Preserve unknown
            # levels in the pick groups and account for raised dormitory wings.
            count = int(floors or 0) - int(number(tags.get("building:min_level")))
            if count <= 0:
                single = self.pavilion or (self.family == "screen" and height <= 8)
                count = 1 if single else max(1, round(height/3.55))
            polys = [set_precision(p, 0) for cap in caps for p in pieces(make_poly(cap))]
            top = height
            if self.family == "open" and method == "outline":
                self._canopy(polys[0], height)
            else:
                if method == "outline":
                    top = self._top(polys[0], height, count)
                else:
                    for poly in polys:
                        self.roof(poly, height)
                        if base:
                            self.roof(poly, base, 4, down=True)
                shell = union_all(polys).buffer(.002)
                occupied = []
                limit = 2 if method == "outline" and self.family in ("gallery", "loggia") else 1
                returns = 1 if self.family == "house" or method == "stepped" else 2
                treated = 0
                for edge in sorted(walls, key=self._score, reverse=True):
                    if treated < limit + returns and self._front(
                            edge, top, count, shell, occupied, flank=treated >= limit):
                        treated += 1
                        continue
                    x, z, a, b, low, high = edge
                    # Slot zero invokes procedural windows in the viewer.
                    line = LineString([(x, z), (a, b)])
                    plain = (line.length < 3 or not self._clear(line) or self.family == "screen"
                             or method == "stepped" or not self.exterior.covers(line))
                    self.wall(x, z, a, b, low, min(high, top), 7 if plain else 0)
            self.groups.append([key, height, basis, base, floors, len(self.faces)])
        return method, max(g[1] for g in self.groups)

    def bake(self, ground, toe):
        mesh, method = super().bake(ground, toe)
        mesh["provisional"] = True
        return mesh, method
