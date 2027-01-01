"""Bake a compact quick model for each selected outline, retaining all mapped steps."""
# SPDX-License-Identifier: CC0-1.0
import argparse
from math import hypot

from shapely import Polygon, LineString, constrained_delaunay_triangles, set_precision, union_all
from shapely.ops import orient

from block_landmarks import bridge, build_retail, campus
from block_small import build_small, palette_for, OPEN, roof_rectangle
from block_towers import build_tower
from centro_blender import (Builder, OLD, make_poly, number, pieces, run, surfaces)


def spans(p):
    return zip(p, p[1:])


def ridge(poly, shape, run_height, *, eastern=False):
    """Plane clips keep every crease inside the exact outer ring and courtyards open."""
    rect = roof_rectangle(poly) if eastern else poly.minimum_rotated_rectangle
    a, b = max(spans(rect.exterior.coords), key=lambda pair: hypot(
        pair[0][0] - pair[1][0], pair[0][1] - pair[1][1]))
    u, v = b[0] - a[0], b[1] - a[1]
    width = hypot(u, v)
    if width < 1 or rect.area / width < 1:
        return
    u, v = u / width, v / width
    x, z = rect.centroid.coords[0]
    rx, rz = width / 2, rect.area / width / 2
    height = min(run_height, max(.45, rz * .3))
    hip = min(rx, rz) if shape == "hipped" else 0
    if shape == "pyramidal":
        hip = rx

    def point(i, j):
        return x + i*u - j*v, z + i*v + j*u

    for sign in (-1, 1):
        face = Polygon([point(-rx, sign*rz), point(rx, sign*rz),
                        point(rx-hip, 0), point(-rx+hip, 0)])
        yield face, lambda a, b: height * max(0, 1-abs((b-z)*u - (a-x)*v)/rz)
        if hip:
            end = Polygon([point(sign*rx, rz), point(sign*rx, -rz), point(sign*(rx-hip), 0)])
            yield end, lambda a, b: height * max(0, min(1, (rx-abs((a-x)*u + (b-z)*v))/hip))


class Block(Builder):
    def __init__(self, ref, row):
        super().__init__(ref, row)
        self.precise_ridge = row["district"] in {"Parque Lefevre","Juan Díaz"} or bool(row.get("neighborhood"))
        self.seed = seed = int(ref[1:])
        self.kind = row["tags"]["building"]
        self.business = self.kind in {"bank", "office", "commercial", "retail", "hotel", "government"}
        self.observed = row.get("observed", {})
        if self.business:
            self.palette[3] = (0x487887, 0x597887, 0x527783, 0x4e6c79)[seed % 4]
        if not row["tags"].get("roof:colour"):
            self.palette[1] = (0xadb5b3, 0xcabca5, 0xc0c9c5, 0xb3bec0, 0xd1cec2)[seed % 5]
        self.palette.extend([(0xac7861, 0x85a8ab, 0xb0987b, 0x88a6a1)[seed % 4], 0x374f5b])
        for k, slot in [("color", 0), ("accent", 5), ("glass", 3)]:
            if k in self.observed:
                self.palette[slot] = int(self.observed[k][1:], 16)

        self.palette.append(self.palette[0])  # Solid body, free of the context shader.
        if row.get("neighborhood")=="condado-sur":
            from north_towers import fallback
            fallback(self)

    def pitch(self, poly, shape, eave, peak):
        for section, rise in ridge(poly, shape, peak-eave, eastern=self.precise_ridge):
            for piece in pieces(poly.intersection(section)):
                for tri in pieces(constrained_delaunay_triangles(piece)):
                    pts = list(orient(tri, sign=-1).exterior.coords)[:-1]
                    self.face(1, [(x, z, eave+rise(x, z)) for x, z in pts])
                patch = orient(piece, sign=1)
                for ring in [patch.exterior, *patch.interiors]:
                    for a, b in spans(ring.coords):
                        mid = LineString([a, b]).interpolate(.5, normalized=True)
                        if poly.boundary.distance(mid) > .001:
                            continue
                        h, k = round(rise(*a), 2), round(rise(*b), 2)
                        # Fill only the exposed gable triangles above the level eave.
                        pts = [(*a, eave)]
                        if h:
                            pts.append((*a, eave+h))
                        if k:
                            pts.append((*b, eave+k))
                        if h or k:
                            self.face(2, [*pts, (*b, eave)])

    def roof_profile(self, polys, shape, h, standalone, tags):
        family=self.observed.get("stack")
        if family in ("rokas", "gold", "condado") and h>=25:
            from north_towers import crown
            return crown(self,polys,h,family)
        if standalone and len(polys) == 1 and h >= 5:
            poly = polys[0]
            if shape in ("gabled", "hipped", "pyramidal") and poly.area > 28:
                rect = roof_rectangle(poly) if self.precise_ridge else poly.minimum_rotated_rectangle
                narrow = rect.area / max(hypot(a[0]-b[0], a[1]-b[1])
                                        for a, b in spans(rect.exterior.coords))
                if narrow >= 1:
                    cap = number(tags.get("roof:height")) or min(2.4, .19*h, max(.45, narrow*.15))
                    eave = h - min(cap, max(.45, narrow*.15), h*.32)
                    if self.observed.get("profile") == "gallery":
                        eave = h - min(h*.095, max(.45, narrow*.15))
                    if not tags.get("roof:colour"):
                        self.palette[1] = (0xa96852, 0xbc765b, 0x909e9e, 0xb97663)[self.seed % 4]
                    self.pitch(poly, shape, eave, h)
                    return eave
            # Recess the top floor inside the shell. Keep the peak at the source height.
            if (h >= 18 and not shape) or (h >= 26 and shape == "flat"):
                inset = [p for p in pieces(poly.buffer(-min(3.1, h*.055), join_style="mitre"))
                         if p.area >= 19 and poly.contains(p)]
                if inset:
                    eave = h - min(4.5, h*.09)
                    self.roof(poly.difference(union_all(inset)), eave)
                    for cap in inset:
                        self.roof(cap, h)
                        cap = orient(cap, sign=1)
                        for ring in [cap.exterior, *cap.interiors]:
                            for a, b in spans(ring.coords):
                                self.wall(*a, *b, eave, h, 3)
                    return eave
        for poly in polys:
            self.roof(poly, h)
        return h

    def bay(self, edge, shell, top, floors, reserved):
        """Carve the facade inward, so balconies never bridge two neighboring footprints."""
        x, z, a, b, lo, hi = edge
        length = hypot(a-x, b-z)
        narrow = self.observed.get("stack") in ("rokas","terra","gold","green")
        if length < (3.0 if narrow else 4.6) or top-lo < (2.76 if self.ref=='w1433928611' else 3.5) or hi < top-.01:
            return False
        u, v = (a-x)/length, (b-z)/length
        margin = min(length*.16, .64 if floors else .88)
        span = length-2*margin
        start, end = (x+margin*u, z+margin*v), (a-margin*u, b-margin*v)
        depth = min(1.35 if floors else .56, span*.112)
        if self.business:
            depth *= .81
        if self.observed:
            depth = min(1.88,span*.21) if narrow else min(1.6,span*.14)
        if self.ref == "w1433928611":
            depth = min(2.24,span*.235)
        if self.ref in ("w179141175","w476796714","w1479366224") and self.observed.get("shopping"):
            depth = min(3.28,span*.235)
        # Inspect the entire recess against the top cell, including inner rings.
        while depth >= .21:
            left = (start[0]-v*depth, start[1]+u*depth)
            right = (end[0]-v*depth, end[1]+u*depth)
            carve = Polygon([start, left, right, end])
            if shell.covers(carve) and all(carve.disjoint(prev) for prev in reserved):
                break
            depth *= .55
        else:
            return False
        reserved.append(carve)
        base, soffit = lo+.28, top-.32
        self.wall(x, z, *start, lo, top)
        self.wall(*end, a, b, lo, top)
        self.wall(*start, *end, lo, base, 4)
        self.wall(*start, *end, soffit, top, 2)
        self.wall(*start, *left, base, soffit, 2)
        self.wall(*right, *end, base, soffit, 2)
        contour = (start, left, right, end)
        self.face(4, [(*p, base) for p in contour])
        self.face(4, [(*p, soffit) for p in reversed(contour)])
        back = [*left, *right]
        steps = int(floors or 0)
        tall = steps >= 8
        ground = min(soffit-.3, max(base, (hi/steps if steps else 3.1))) if lo == 0 else base
        if ground > base+.01:
            self.wall(*back, base, ground, 6)
        if self.observed.get("stack") in ("espana", "victoriano"):
            from north_lefevre import housing
            housing(self,back,span,depth,base,soffit,ground,lo,hi)
            return True
        if self.ref=="w1445096383" and top>9:
            # Los Yoses. The pale residential wings project beyond the
            # shaded plinth and repeat vertical window recesses in pairs.
            self.wall(*back,ground,soffit,3)
            rows=max(2,steps)
            count=max(1,round(span/3.8))
            for i in range(1,rows):
                y=hi*i/rows
                if y+.82 < soffit and y-.21>base:
                    self.trim(back,0,span,y-.21,y+.82,depth*.95,7)
            for i in range(count):
                t=span*(i+.5)/count
                self.trim(back,t-.36,t+.36,ground+.02,soffit,depth*.89,7)
            return True
        if self.observed.get("stack"):
            from north_towers import relief
            relief(self, back, span, depth, base, ground, soffit, hi, steps)
            return True
        if self.observed.get("shopping"):
            if self.ref=="w476796714" and not lo and soffit-ground>1.6:
                self.wall(*back,ground,soffit,7)
                n=max(1,round(span/5.2))
                for j in range(n):
                    a,c=j*span/n+.016,(j+1)*span/n-.016
                    level=ground+.29+(j//2%2)*.38
                    self.trim(back,a,c,level,level+.28,depth*.99,7)
                    self.trim(back,a,c,level+.28,level+.47,depth*.91,2)
                    if j:
                        self.trim(back,a-.10,a+.10,base,level,depth*.9,7)
                return True
            if self.ref=="w1351214795" and soffit-ground>1.6:
                self.wall(*back,ground,soffit,3)
                self.trim(back,0,span,ground,ground+.58,depth*.86,7,False)
                self.trim(back,0,span,soffit-.21,soffit,depth*.99,5,False)
                for j in range(1,max(2,round(span/1.7))):
                    t=span*j/max(2,round(span/1.7))
                    self.trim(back,t-.05,t+.05,ground+.58,soffit-.22,depth*.31,2)
            else:
                self.wall(*back,ground,soffit,7)
            # Keep the covered circulation behind the long rail. The
            # widths vary with the visible piece of each roof cell.
            count=max(1,round(span/4.9))
            lintel=min(soffit-.2,ground+.5)
            if self.ref=="w179141175" and not lo:
                lintel=min(soffit-.18,max(4.12,ground+.76))
                self.trim(back,0,span,base,base+.14,depth*.99,7,False)
                self.trim(back,0,span,lintel-.43,lintel-.19,depth*.98,5,False)
            self.trim(back,0,span,lintel-.18,lintel,depth*.99,2,False)
            for i in range(1,count):
                x=i*span/count
                self.trim(back,x-.11,x+.11,base,lintel-.18,depth*.91,2)
            for h in (.44,.92):
                if base+h+.08<lintel-.2:
                    self.trim(back,0,span,base+h,base+h+.065,depth*.96,7,False)
            if soffit>lintel+.9:
                self.trim(back,0,span,soffit-.32,soffit,depth*.93,5,False)
            return True
        if self.observed.get("school"):
            # Broad cream aprons between the classroom windows. The
            # upper dark fascia returns at the corner under the eave.
            self.wall(*back,ground,soffit,3)
            for i in range(1,steps):
                y=hi*i/steps
                if y+.94 < soffit and y-.3 > base:
                    self.trim(back,0,span,y-.30,y+.94,depth*.89,7,False)
                    self.trim(back,0,span,y+.94,y+1.04,depth*.95,2,False)
            self.trim(back,0,span,soffit-.53,soffit,depth*.98,5,False)
            for i in range(1,max(2,round(span/2.6))):
                x=i*span/max(2,round(span/2.6))
                self.trim(back,x-.09,x+.09,base,soffit,depth*.35,7)
            return True
        self.wall(*back, ground, soffit, 3 if (not steps or self.business) else 0)
        # Slabs, reveals, and fins have horizontal faces and solid end returns.
        slab = 5 if self.business or self.seed % 4 == 1 else 2
        if steps:
            for i in range(1, steps):
                h = hi*i/steps
                if h-.14 <= base or h+.16 >= soffit:
                    continue
                if self.business and tall and 1 < i < steps-1 and i % 3:
                    continue
                self.trim(back, 0, span, h-.14, h+.13, depth-.04, slab, False)
        elif ground > base:
            self.trim(back, 0, span, ground-.14, ground+.1, depth-.04, slab, False)
        count = min(6 if tall or self.observed else 3, max(0, round(span/(4.8 if steps else 8.5))-1))
        for i in range(1, count+1):
            at = span*i/(count+1)
            full = self.business or tall or self.seed % 3 == 0 or ground == base
            # Stop the piers just forward of the slab edge. No coplanar faces.
            self.trim(back, at-.17, at+.17, base, soffit if full else ground-.14,
                      depth-.012, 2 if not full or i % 2 else 5)
        if self.observed and steps and not self.business:
            for i in range(1, steps):
                h = hi*i/steps
                if h+.19 <= base or h+.98 >= soffit:
                    continue
                # Stepped rails give a readable outline without adding floors.
                self.trim(back, .16, span-.16, h+.14, h+.79, depth-.14, 5)
        return True

    def perimeter(self, poly, lo, hi, slot):
        poly = orient(poly, sign=1)
        for ring in [poly.exterior, *poly.interiors]:
            for a, b in spans(ring.coords):
                self.wall(*a, *b, lo, hi, slot)

    def frontage(self, poly, lo, hi, floor, last, style):
        """Rhythm only. No inferred window count is stored as evidence."""
        poly = orient(poly, sign=1)
        for ring in [poly.exterior, *poly.interiors]:
            for a, b in spans(ring.coords):
                edge = [*a, *b]
                length = hypot(b[0]-a[0], b[1]-a[1])
                ochre = style == "canopy" and (b[1]-a[1]) < -.66*length
                wall = 5 if ochre else 7
                if length < 1.6:
                    self.wall(*edge, lo, hi, wall)
                    continue
                open_top = last and style in ("gallery", "canopy")
                ribbon = style == "ribbon"
                sill = 0 if floor == 0 or open_top else .22 if ribbon else .66
                head = .16 if open_top else .36 if floor else .24
                self.wall(*edge, lo, lo+sill, wall)
                self.wall(*edge, hi-head, hi, wall)
                self.wall(*edge, lo+sill, hi-head, 6 if open_top or not floor or ribbon else 3)
                count = max(1, round(length/(4.3 if ribbon or open_top else 3.4)))
                step = length/count
                thickness = .18 if not floor or open_top else .08 if ribbon else min(.76, step*.205)
                for j in range(count+1):
                    centre = max(.06+thickness, min(length-.06-thickness, step*j))
                    self.trim(edge, centre-thickness, centre+thickness,
                              lo, hi, .11 if ribbon else .18, 2 if open_top else wall)

    def continuous(self, poly, top, levels, style):
        # Cut the wall behind the slab all around the corner. An overhang
        # never extends into a neighbor, even on narrow irregular parcels.
        n = int(levels)
        depth = {"gallery": 1.05, "canopy": .68, "ribbon": .66,
                 "balconies": 1.5, "shelves": 1.24}[style]
        plate = poly
        if style == "balconies":
            plate = poly.buffer(-.74, join_style="mitre").buffer(.74, quad_segs=3).intersection(poly)
        inner = pieces(plate.buffer(-depth, join_style="mitre").simplify(.06).intersection(poly))
        if not inner or sum(p.area for p in inner) < .3*poly.area:
            raise ValueError((self.ref, "check setback"))
        apron = pieces(plate.difference(union_all(inner)))
        rail = []
        if style in ("gallery", "balconies"):
            edge = plate.buffer(-.07)
            rail = pieces(edge.difference(edge.buffer(-.13)))
        for i in range(n):
            lo, hi = top*i/n, top*(i+1)/n
            thick = .36 if style == "ribbon" else .23
            open_top = i == n-1 and style == "canopy"
            fascia = 6 if open_top else 7 if style == "canopy" else 2
            self.perimeter(plate, hi-thick, hi, fascia)
            for piece in apron:
                self.roof(piece, hi-thick, 4, down=True)
                if i < n-1:
                    self.roof(piece, hi, 2)
            for core in inner:
                self.frontage(core, lo, hi-thick, i, i == n-1, style)
            if i and rail:
                for p in rail:
                    high = lo + (.28 if style == "gallery" else .72)
                    self.perimeter(p, lo, high, 2)
                    self.roof(p, high, 2)
                    if style == "gallery":
                        self.perimeter(p, lo+.86, lo+.95, 2)
                        self.roof(p, lo+.95, 2)
                        self.roof(p, lo+.86, 4, down=True)
                        line = orient(p, sign=1).exterior
                        count = round(line.length/1.75)
                        for j in range(count):
                            x, z = line.interpolate((j+.5)/count, normalized=True).coords[0]
                            self.perimeter(Polygon([(x-.045,z-.045),(x+.045,z-.045),
                                                    (x+.045,z+.045),(x-.045,z+.045)]),
                                           high, lo+.86, 2)

    def build(self):
        sections, method = surfaces(self.ref, self.row)
        if (self.observed.get("region") in {"costa-este","calidonia","bella-vista"}
                and self.observed["profile"] in {"tower","landmark","mall"}):
            from block_studies import build
            return build(self,sections,method)
        sx, sz = self.row["street"]
        for key, h, basis, base, caps, walls in sections:
            tags = self.row["tags"] if key == self.ref else self.row["parts"][key]["tags"]
            floors = OLD["storeys"].get(key) or number(tags.get("building:levels")) or None
            polys = [p for path in caps for p in pieces(make_poly(path))]
            if self.row.get("otherOutlines"):
                if key != self.ref or method != "outline" or self.row["parts"] or base:
                    raise ValueError((key, "Check detached outlines"))
                for path in self.row["otherOutlines"]:
                    polys.extend(pieces(make_poly(path)))
                if len(polys)!=2 or self.observed.get("front")!="twowings" or h>8:
                    raise ValueError((key, "Check both detached shops"))
            style = self.observed.get("profile")
            if self.observed.get("front") in ("twowings","station"):
                from north_transit import shops, station
                build_front = shops if self.observed["front"] == "twowings" else station
                for poly in polys:
                    build_front(self,poly,h)
                self.groups.append([key,h,basis,base,floors,len(self.faces)])
                continue
            if self.observed.get("relief"):
                if len(polys) != 1 or base or (key != self.ref and key not in self.observed.get("wings", {})):
                    raise ValueError((self.ref, "Review the mapped building parts"))
                from district_facades import relief
                if len(self.palette) == 8:
                    self.palette.extend((0x527046, 0x95554b))
                relief(self, polys[0], h, floors, tags, walls, key)
                self.groups.append([key, h, basis, base, floors, len(self.faces)])
                continue
            if self.observed.get("front"):
                if key != self.ref or method != "outline" or len(polys) != 1 or base:
                    raise ValueError((self.ref, "Separate the mapped parts before cutting the frontage"))
                from north_fronts import frontage
                frontage(self, polys[0], h, floors, tags)
                self.groups.append([key, h, basis, base, floors, len(self.faces)])
                continue
            if style in ("tower", "mall") and not (self.observed.get("stack") or self.observed.get("shopping")):
                if key != self.ref or method != "outline" or len(polys) != 1 or base:
                    raise ValueError((self.ref, "review part ownership"))
                if style == "tower":
                    build_tower(self, polys[0])
                    self.groups.append([key, h, basis, base, floors, len(self.faces)])
                else:
                    build_retail(self, polys[0], h, basis, floors)
                continue
            if key in ("w611279182", "w611280635", "w1286594654"):
                assert len(polys)==1 and not base and method=="outline"
                campus(self,polys[0],h)
                self.groups.append([key,h,basis,base,floors,len(self.faces)])
                continue
            if key == "w1315963721":
                base = bridge(self, polys[0], h)
                self.groups.append([key, h, basis, base, floors, len(self.faces)])
                continue
            local = palette_for(self.row)
            if (local and method == "outline" and key == self.ref and not base
                    and not number(tags.get("min_height")) and not number(tags.get("building:min_level"))
                    and (h <= 8 or self.kind in OPEN) and self.kind not in
                    {"church", "mosque", "temple", "synagogue", "ruins", "bridge", "construction"}):
                for poly in polys:
                    build_small(self, poly, h, tags, local)
                self.groups.append([key, h, basis, base, floors, len(self.faces)])
                continue
            if self.observed.get("shelters") and key in self.observed["shelters"]:
                from block_small import shade
                if base or len(polys)!=1 or floors!=1:
                    raise ValueError((key, "Review the separate roof"))
                shade(self,polys[0],h,0,rim=5)
                self.groups.append([key,h,basis,base,floors,len(self.faces)])
                continue
            if key == "w1443265911":
                # The semicircular sanctuary rises out of the lower nave.
                self.palette[1] = 0xdcc9a5
                self.pitch(polys[0], "gabled", h-.96, h)
                top = h-.96
            else:
                top = self.roof_profile(polys, tags.get("roof:shape"), h, method == "outline", tags)
            if key == self.ref and method == "outline":
                low = number(tags.get("min_height")) or round(3.2*number(tags.get("building:min_level")), 2)
                if low:
                    if not low < top:
                        raise ValueError((key, "review raised outline"))
                    base = low
                    for poly in polys:
                        self.roof(poly, base, 4, down=True)
                    walls = [[*e[:4], max(e[4], low), e[5]] for e in walls]
            if style in ("gallery","canopy","ribbon","balconies","shelves") and floors and floors >= 3:
                if base or len(polys) != 1:
                    raise ValueError((self.ref, "check street frontage"))
                self.continuous(polys[0], top, floors, style)
                self.groups.append([key, h, basis, base, floors, len(self.faces)])
                continue
            # The source partition snaps to a 1 cm grid. Clear that precision
            # for the sub-centimetre edge tolerance on oblique street walls.
            shell = set_precision(union_all(polys), 0).buffer(.003)
            occupied = []

            def score(edge):
                x, z, a, b = edge[:4]
                length = hypot(a-x, b-z)
                mx, mz = sx-(x+a)*.5, sz-(z+b)*.5
                distance = hypot(mx, mz)
                aspect = ((b-z)*mx - (a-x)*mz) / max(.01, length*distance)
                return (1+aspect)*min(length, 34)**.65 / (7+distance)

            limit = 3 if self.observed or h > 20 else 2 if floors or h >= 10 else 1
            if self.observed.get("stack"):
                limit = 22 if self.observed["stack"] in ("rokas","gold","green","terra") else 8
            elif self.kind in ("bridge", "ruins", "construction", "church", "synagogue") and style != "hall":
                limit = 0
            for wall in sorted(walls, key=score, reverse=True):
                x, z, a, b, lo, hi = wall
                if (key == "w1443265913" and hi==top and not lo
                        and 23<hypot(a-x,b-z)<26 and (z+b)*.5>-5953):
                    # The parish fence occupies the outside plane. Recess
                    # the solid entrance behind the freestanding red piers.
                    from north_fronts import colonnade
                    if not colonnade(self,((x,z),(a,b)),shell,top,1,"parish"):
                        raise ValueError((key, "Review the parish entry"))
                    continue
                # The raised rear wing of Banco Nacional is its own part.
                # Cut the three arches only in the 16 m street-facing edge.
                if key == "w1482053740" and hypot(x-2250.58,z+4926.54)<.03 and lo==0:
                    from north_fronts import colonnade
                    if (abs(hypot(a-x,b-z)-16.22)>.1 or hi!=top or
                            not colonnade(self, ((x,z),(a,b)), shell, top, floors, "arches")):
                        raise ValueError((key, "Review the bank entrance"))
                    continue
                if len(occupied) < limit and self.bay(wall, shell, top, floors, occupied):
                    continue
                self.wall(x, z, a, b, lo, min(hi, top), 7 if self.kind in ("ruins", "bridge") or self.observed.get("stack") else 0)
            self.groups.append([key, h, basis, base, floors, len(self.faces)])
        if not self.faces:
            raise ValueError(self.ref)
        return method, max(section[1] for section in sections)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    run(args.write, args.save, "blocks/" + args.area, Block)
