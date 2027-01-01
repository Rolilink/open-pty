"""Quick street families for San Felipe and Santa Ana, in metres.

The supplied street views suggest recurring forms only. Bay counts, finishes,
openings, gallery depths and untagged roof profiles are visual estimates.
The inventory owns the footprint, heights, parts and street target.
"""
# SPDX-License-Identifier: GPL-3.0-or-later
# 2027-01-01: Fit provisional thresholds and covered returns to clear streets.
from functools import lru_cache
import json
from math import ceil, cos, floor, hypot, pi, sin
from random import Random
from re import fullmatch
from subprocess import check_output

from shapely import (LineString, Polygon, STRtree, box, get_parts, line_merge,
                     set_precision, total_bounds, union_all)
from shapely.affinity import affine_transform

from block_small import OPEN, roof_rectangle, shade
from blocks_blender import Block
from centro_blender import OLD, PIN, ROOT, make_poly, number, pieces, surfaces


# Plaster, woodwork, roof. Keep adjacent bays on the same palette.
FELIPE = (
    (0xEEE8D9, 0x315C52, 0xA9624B),
    (0xDDD7C3, 0x674238, 0x985844),
    (0xAFC8D3, 0x4D3B38, 0xAD6752),
    (0xE8CD97, 0x6E4236, 0x9B604A),
    (0xAB6357, 0xE2C891, 0x925748),
    (0xAED2B8, 0x593E36, 0x807871),
)
ANA = (
    (0xDCCCB2, 0x655346, 0x917B6D),
    (0xCFD1BE, 0x495E54, 0xA76550),
    (0xD4A399, 0x516B7C, 0x838586),
    (0xE2DCCC, 0x87694D, 0xAAA49B),
    (0xB6C3B4, 0x4D5947, 0x997061),
)


def _colour(text, fallback):
    value = (text or "").strip().lower()
    if fullmatch("#[a-f0-9]{6}", value):
        return int(value[1:], 16)
    if fullmatch("#[a-f0-9]{3}", value):
        return int("".join(c*2 for c in value[1:]), 16)
    return {
        "white": 0xFFFFFF, "ivory": 0xFFFFF0, "beige": 0xF5F5DC, "tan": 0xD2B48C,
        "grey": 0x808080, "gray": 0x808080, "black": 0, "silver": 0xC0C0C0,
        "red": 0xFF0000, "brown": 0xA52A2A, "yellow": 0xFFFF00, "orange": 0xFFA500,
        "green": 0x008000, "blue": 0x0000FF, "pink": 0xFFC0CB, "maroon": 0x800000,
    }.get(value, fallback)


@lru_cache(maxsize=2)
def _parcels(area):
    """Index sibling outlines from the same pinned plan once per build."""
    path = ROOT / ".cache" / "blocks" / (area+"-plan.json")
    if not path.exists():  # isolated synthetic rows
        return {}, None
    plan = json.loads(path.read_text())
    if plan["pin"] != PIN:
        raise ValueError("Unexpected Casco plan")
    rows = plan["buildings"]
    return ({key: i for i, key in enumerate(rows)},
            STRtree([set_precision(make_poly(row["outline"]), 0) for row in rows.values()]))


@lru_cache(maxsize=2)
def _grade_grid(area):
    """Sample the existing display grade once. No changes to the terrain or pads."""
    _, parcels = _parcels(area)
    x, z, a, c = total_bounds(parcels.geometries)
    bounds = (5*floor(x/5)-5, 5*floor(z/5)-5, 5*ceil(a/5)+5, 5*ceil(c/5)+5)
    return json.loads(check_output(["node", "scripts/centro_grade.mjs", "--lattice",
                                    *map(str, bounds)], cwd=ROOT))


@lru_cache(maxsize=2)
def _streets(area):
    """Use the same OSM tiles as the inventory, including non-batch neighbors."""
    city = ROOT / "public/city"
    manifest = json.loads((city / "manifest.json").read_text())
    if manifest["sha256"] != PIN:
        raise ValueError("Unexpected Casco street source")
    _, parcels = _parcels(area)
    extent = box(*total_bounds(parcels.geometries)).buffer(40)
    size = manifest["size"]
    roads, widths, obstacles, owners = [], [], [], []
    for tile in manifest["tiles"]:
        x, z = tile["x"]*size, tile["z"]*size
        if not extent.intersects(box(x, z, x+size, z+size)):
            continue
        data = json.loads((city / tile["file"]).read_text())
        for _, width, bridge, path in data["roads"]:
            # Include pedestrian streets. A path alone is weak evidence for
            # a street frontage, and a bridge can pass well above the lot.
            if not bridge and width >= 4:
                for p, q in zip(path, path[1:]):
                    if p != q:
                        roads.append(LineString([p, q]))
                        widths.append(width)
        for ref, _, _, path in data["buildings"]:
            obstacles.append(set_precision(make_poly(path), 0))
            owners.append(ref)
        for path in data["water"]:
            obstacles.append(set_precision(make_poly(path), 0))
            owners.append(None)
    return STRtree(roads), widths, STRtree(obstacles), owners


class _Front:
    """Local horizontal coordinates run along the wall and then inward."""

    def __init__(self, block, edge):
        self.b = block
        self.x, self.z, a, c = edge[:4]
        self.length = hypot(a-self.x, c-self.z)
        self.u, self.v = (a-self.x)/self.length, (c-self.z)/self.length

    def at(self, s, d):
        return self.x+self.u*s-self.v*d, self.z+self.v*s+self.u*d

    def grade(self, s, d):
        if self.b.datum is None:  # isolated geometry without a bake
            return 0
        grid = _grade_grid(self.b.row["neighborhood"])
        x, z = self.at(s, d)
        i, u = divmod(x-grid["west"], grid["step"])
        j, v = divmod(z-grid["north"], grid["step"])
        i, j, u, v = int(i), int(j), u/grid["step"], v/grid["step"]
        north, south = grid["heights"][j:j+2]
        # Match the viewer's SW–NE diagonal.
        if u+v <= 1:
            y = north[i]*(1-u-v)+north[i+1]*u+south[i]*v
        else:
            y = south[i+1]*(u+v-1)+north[i+1]*(1-v)+south[i]*(1-u)
        return y-self.b.datum

    def landing(self, left, right, a, c, depth, back, previous):
        """Follow the grade at the toe, then step onto a level recessed landing."""
        # Probe both jambs and the centre, through the reveal to the door.
        mid = (a+c)/2
        samples = (left, a, mid, c, right)
        level = max(self.grade(s, d) for s in samples for d in (0, depth, back))
        sill = round(level+.065, 2)
        # Zero is reserved for vertices that bake down to the foundation.
        if sill == 0:
            sill = .01
        edge = [(s, round(self.grade(s, 0)+.04, 2) or .01) for s in (left, mid, right)]
        # Use the available covered run for intermediate treads on steeper
        # lots. Keep the last landing level through the door reveal.
        rise = sill-min(y for _, y in edge)
        count = min(ceil(rise/.165), 1+floor((depth-.12)/.25))
        # Align adjacent flights on a common grid, even with unequal rises.
        run = min(.2, depth-.06-.25*floor((depth-.12)/.25))
        for (p, y), (q, z) in zip(edge, edge[1:]):
            self.face(4, (p, 0, 0), (p, 0, y), (q, 0, z), (q, 0, 0))
            self.face(2, (p, 0, y), (p, run, y), (q, run, z), (q, 0, z))
        profile = []
        for i in range(1, count+1):
            end = depth if i == count else run+.25
            step = [(s, round(y+(sill-y)/(count+1-i), 2) or .01) for s, y in edge]
            for k in (0, 1):
                (p, y), (q, z) = step[k:k+2]
                riser = [(p, run, edge[k][1]), (p, run, y), (q, run, z), (q, run, edge[k+1][1])]
                unique = list(dict.fromkeys(riser))
                if len(unique) >= 3:
                    self.face(4, *unique)
                if i < count:
                    self.face(2, (p, run, y), (p, end, y), (q, end, z), (q, run, z))
            profile.append((run, end, step[-1][1]))
            for u, v, other in previous:
                lo, hi = max(u, run), min(v, end)
                here = step[0][1]
                if hi-lo > .001 and other != here:
                    if other < here:
                        lo, hi = hi, lo
                    self.b.wall(*self.at(left, lo), *self.at(left, hi),
                                min(other, here), max(other, here), 4)
            edge, run = step, end
        self.deck(left, right, profile[-1][0], depth, sill, 2)
        return sill, profile

    def local(self, shape):
        u, v = self.u, self.v
        return affine_transform(shape, [u, v, -v, u, -u*self.x-v*self.z, v*self.x-u*self.z])

    def clear_runs(self, outside, shell, occupied):
        """Project street segments onto this wall along unobstructed normals."""
        roads, widths, obstacles, owners = _streets(self.b.row["neighborhood"])
        zone = Polygon([self.at(s, d) for s, d in (
            (0, -15), (self.length, -15), (self.length, .8), (0, .8))])
        candidates = []
        for i in roads.query(zone):
            road = self.local(roads.geometries[i])
            if abs(road.coords[0][0]-road.coords[1][0]) < .62*road.length:
                continue
            part = road.intersection(box(0, -widths[i]/2-7, self.length, -.35))
            if part.geom_type == "LineString" and part.length > .05:
                candidates.append(part)
        if not candidates:
            return []

        neighbors = [obstacles.geometries[i] for i in obstacles.query(zone)
                     if owners[i] != self.b.ref]
        blocked = self.local(union_all(neighbors).buffer(.18))
        street_side = self.local(outside).union(blocked)
        # Cut out the whole shadow of each obstruction, even if it hides
        # only part of a bay. Work in 1D along the wall to join road nodes.
        def projection(shape):
            return union_all([LineString([(p.bounds[0], 0), (p.bounds[2], 0)])
                              for p in get_parts(shape) if not p.is_empty and p.bounds[2] > p.bounds[0]])

        visible = []
        for road in candidates:
            (a, y), (c, z) = road.coords
            view = Polygon([(a, -.025), (a, y), (c, z), (c, -.025)])
            visible.append(projection(road).difference(projection(street_side.intersection(view))))
        # Keep the full depth inside this roof cell, away from wells,
        # the main gallery and any return already fitted around the corner.
        reserve = box(0, .015, self.length, .55)
        invalid = reserve.difference(self.local(shell))
        obstructions = blocked.union(self.local(union_all(occupied)))
        cut = projection(invalid).union(projection(reserve.intersection(obstructions)))
        runs = line_merge(union_all(visible).difference(cut))
        return [(p.bounds[0]+.32, p.bounds[2]-.32) for p in get_parts(runs) if p.length >= 2.35]

    def face(self, slot, *points):
        self.b.face(slot, [(*self.at(s, d), y) for s, d, y in points])

    def panel(self, a, b, d, low, high, slot):
        self.b.wall(*self.at(a, d), *self.at(b, d), low, high, slot)

    def deck(self, a, b, front, back, y, slot, down=False):
        if down:
            a, b = b, a
        self.face(slot, (a, front, y), (a, back, y), (b, back, y), (b, front, y))

    def sides(self, a, b, front, back, low, high, slot):
        self.b.wall(*self.at(a, front), *self.at(a, back), low, high, slot)
        self.b.wall(*self.at(b, back), *self.at(b, front), low, high, slot)

    def window(self, a, b, d, low, high, divided, shutters=False, screen=False):
        # The wall stops at the reveal. No coincident panel behind the glass.
        back = d+.16
        if not shutters:
            self.sides(a, b, d, back, low, high, 4)
        self.deck(a, b, d, back, low, 2)
        self.deck(a, b, d, back, high, 4, True)
        if screen:
            # Closed metal screen above a masonry sill, with a folded hood.
            self.panel(a, b, back, low, high-.18, 8)
            self.deck(a, b, d, back, high-.18, 4, True)
            self.panel(a, b, d, high-.18, high, 5)
            return
        self.panes(a, b, d, back, low, high, divided, shutters)

    def panes(self, a, b, d, back, low, high, divided, shutters):
        if shutters:
            # Paired wood leaves fold into the reveal, flanking the glass.
            inset = min(.32, (b-a)*.22)
            self.b.wall(*self.at(a, d), *self.at(a+inset, back), low, high, 5)
            self.b.wall(*self.at(b-inset, back), *self.at(b, d), low, high, 5)
            a, b = a+inset, b-inset
        if divided:
            m = (a+b)*.5
            self.panel(a, m-.035, back, low, high, 3)
            self.panel(m-.035, m+.035, back, low, high, 5)
            self.panel(m+.035, b, back, low, high, 3)
        else:
            self.panel(a, b, back, low, high, 3)

    def shopfront(self, rng):
        return self.b.shop or (not self.b.felipe and self.b.kind == "yes"
                               and self.right-self.left > 8 and rng.random() < .60)

    @staticmethod
    def tiers(top, floors, shop):
        # Only the layout uses estimated tiers. Keep absent level tags null.
        levels = max(1, min(int(floors or round(top/3.55)), int(top/2.46)))
        split = min(top/levels*(1.08 if shop else 1.02), top-2.24) if levels > 1 else top
        return levels, split

    def return_bays(self, left, right, top, floors, shop):
        """Wrap the sheltered street frontage only on unobstructed runs."""
        rng = Random(self.b.seed+23)
        historic = self.b.felipe
        levels, split = self.tiers(top, floors, shop)
        levels = min(levels, 13)  # Match the gallery and up to twelve upper tiers.
        span = right-left
        pitch = rng.uniform(2.5, 3.45) if historic else rng.uniform(3.5, 4.9)
        bays = min(8, max(1, round(span/pitch)))
        trim = rng.choice((2, 2, 5)) if historic else rng.choice((2, 5))
        grille = historic and rng.random() < .55
        shade = not historic and split >= 2.85 and (shop or rng.random() < .62)
        base = 5 if historic and rng.random() < .4 else 8
        arched = historic and rng.random() < .55 and split >= 2.65
        covered = arched or shop
        if covered:
            lintel = split-(.21 if levels == 1 else .16)
            self.street_bays(left, right, .32, .55, lintel, bays, (bays-1)//2,
                             shop, arched, False, trim, False, rng)
            self.deck(left, right, 0, .32, lintel, 4, True)
            self.panel(left, right, 0, lintel, split, trim)
            for j in range(1, bays):
                self.corbel(left+span*j/bays, .32, lintel, trim)
        else:
            self.panel(left, right, 0, 0, .5, base)
        for i in range(int(covered), levels):
            low = 0 if not i else split+(top-split)*(i-1)/(levels-1)
            high = split if not i else split+(top-split)*i/(levels-1)
            bottom = low if i else .5
            depth = .32 if not i else .14
            lintel = high-(.21 if i == levels-1 else .16)
            sill = low+min(.93, (high-low)*.34)
            head = lintel-(.45 if shade and not i else .24)
            # Proud string course and a shaded soffit, both inside the lot.
            self.deck(left, right, 0, depth, bottom, 2)
            self.sides(left, right, 0, depth, bottom, lintel, 7)
            self.panel(left, right, depth, bottom, sill, 7)
            self.panel(left, right, depth, head, lintel, 7)
            self.deck(left, right, 0, depth, lintel, 4, True)
            self.panel(left, right, 0, lintel, high, trim)
            if shade and not i:
                self.face(5, (left, .03, head+.15), (left, depth, lintel-.04),
                          (right, depth, lintel-.04), (right, .03, head+.15))
                self.panel(left, right, .03, head+.04, head+.15, 5)
                self.face(4, (left, .03, head+.04), (right, .03, head+.04),
                          (right, depth, lintel-.15), (left, depth, lintel-.15))
            count = bays if not i else min(bays, max(1, 12//(levels-1)))
            step = span/count
            half = min(1.12, step*.31) if historic else step*(.38 if not i else .33)
            last = left
            for j in range(count):
                mid = left+(j+.5)*step
                a, b = mid-half, mid+half
                self.panel(last, a, depth, sill, head, 7)
                self.window(a, b, depth, sill, head, not i, shutters=historic and i < 2,
                            screen=shade and not i and rng.random() < .44)
                if grille and not i:
                    for x in (mid-half*.5, mid, mid+half*.5):
                        self.panel(x-.025, x+.025, depth+.025, sill, head, 6)
                    self.panel(a, b, depth, sill+.32, sill+.38, 6)
                    self.deck(a, b, depth, depth+.03, sill+.38, 6)
                last = b
            self.panel(last, right, depth, sill, head, 7)

    def portal(self, a, b, d, low, high, rise, shop, shutter, trim, reveal):
        """Stepped jambs with a segmental fanlight or square shop lintel."""
        mid, radius = (a+b)/2, (b-a)/2
        spring = high-rise
        casing = .12
        back = d+reveal
        # Walk up the left jamb, across the head and down the right jamb.
        # Each strip joins the plaster to the proud casing and then the recess.
        def profile(inset, depth):
            r = radius-inset
            arc = [(mid-r*cos(i*pi/6), depth, spring+(rise-inset)*sin(i*pi/6))
                   for i in range(7)] if rise else [
                       (a+inset, depth, high-inset), (b-inset, depth, high-inset)]
            return [(a+inset, depth, low), *arc, (b-inset, depth, low)]

        outer = profile(0, d)
        inner = profile(casing, d-.075)
        recess = profile(casing, back)
        spokes = {}
        for i in range(len(outer)-1):
            self.face(trim, outer[i], outer[i+1], inner[i+1], inner[i])
            p, q = recess[i:i+2]
            if rise and i in (2, 4, 6):
                # Split the underside at each spoke too. Otherwise rounding
                # the extra rim vertex to centimetres can leave a pinhole.
                t = min(.25, .045/hypot(q[0]-p[0], q[2]-p[2]))
                end = (p[0]+t*(q[0]-p[0]), back, p[2]+t*(q[2]-p[2]))
                spokes[i] = end
                self.face(4, inner[i], inner[i+1], end)
                self.face(4, inner[i+1], q, end)
                self.face(4, inner[i], end, p)
            else:
                self.face(4, inner[i], inner[i+1], q, p)
        if rise:
            for i in range(1, len(outer)-2):
                p, q = outer[i:i+2]
                # Compress the two triangular spandrels at the apex explicitly.
                strip = [p]
                if p[2] < high-.001:
                    strip.append((p[0], d, high))
                if q[2] < high-.001:
                    strip.append((q[0], d, high))
                self.face(7, *strip, q)
                # Fold the fanlight slightly forward at the hub. Split off
                # the iron spokes from the panes so no glass lies behind them.
                hub = (mid, back-.035, spring)
                p, q = recess[i:i+2]
                if i in spokes:
                    self.face(6, hub, p, spokes[i])
                    p = spokes[i]
                self.face(3, hub, p, q)
            self.face(5, recess[1], hub, recess[-2])
            head = spring
        else:
            head = high-casing
        left, right = a+casing, b-casing
        self.deck(left, right, d, back, low, 2)
        if shutter:
            # Folded head of a roller shutter above a closed bay.
            foot = round(low+.12, 2) or .01
            self.panel(left, right, back, low, foot, 4)
            self.panel(left, right, back, foot, head-.23, 8)
            self.deck(left, right, back-.14, back, head-.23, 4, True)
            self.panel(left, right, back-.14, head-.23, head, 5)
            return
        if not rise and head-low > 2.42:
            self.panel(left, right, back, head-.31, head, 3)
            head -= .31
        rail = head-.105
        self.panel(left, right, back, rail, head, 5)
        kick = round(low+(.24 if shop else .56), 2) or .01
        self.panel(left, right, back, low, kick, 5)
        self.panel(left, mid-.04, back, kick, rail, 3 if shop else 6)
        self.panel(mid-.04, mid+.04, back, kick, rail, 5)
        self.panel(mid+.04, right, back, kick, rail, 3 if shop else 6)

    def gallery(self, a, b, y, ceiling, bays, timber):
        """Open guard, a handrail with an underside, and occasional full posts."""
        slot = 5 if timber else 6
        rail = y+.88
        self.panel(a, b, .09, rail, rail+.075, slot)
        self.panel(b, a, .18, rail, rail+.075, slot)
        self.deck(a, b, .09, .18, rail+.075, slot)
        self.deck(a, b, .09, .18, rail, 4, True)
        count = min(24, max(4, round((b-a)/(.45 if timber else .32))))
        for i in range(1, count):
            x = a+(b-a)*i/count
            # A folded section still reads in an oblique view.
            self.b.wall(*self.at(x-.025, .15), *self.at(x, .105), y, rail, slot)
            self.b.wall(*self.at(x, .105), *self.at(x+.025, .15), y, rail, slot)
        if timber:
            for i in range(1, bays):
                x = a+(b-a)*i/bays
                self.panel(x-.065, x+.065, .09, rail+.075, ceiling, 5)
                self.panel(x+.065, x-.065, .22, rail+.075, ceiling, 5)
                self.sides(x+.065, x-.065, .09, .22, rail+.075, ceiling, 5)

    def corbel(self, x, d, y, slot, slope=0):
        # Taper to a short bearing on the pier between openings.
        a, b = x-.095, x+.095
        tip = y-slope
        self.face(slot, (a, d, y-.42), (a, .04, tip), (b, .04, tip), (b, d, y-.42))
        self.face(slot, (a, d, y-.42), (a, d, y), (a, .04, tip))
        self.face(slot, (b, d, y-.42), (b, .04, tip), (b, d, y))

    def fit(self, shell):
        # Reserve enough solid wall behind every opening, including on
        # tapered parcels, around light wells and next to a stepped part.
        # A long edge can end on a sliver of a different roof cell.
        probe = LineString([self.at(0, .56), self.at(self.length, .56)])
        run = max(get_parts(probe.intersection(shell)), key=lambda p: p.length, default=None)
        if run is None or run.length < 2.6:
            return False
        margin = min(.52, run.length*.095)
        left, right = sorted(probe.project(p) for p in get_parts(run.boundary))
        left += margin
        right -= margin
        for depth in (1.82, 1.52, 1.1, .79, .57):
            # Clipping a part to a rounded parent edge can shift its cap by
            # a centimetre. Test inside that seam, still on the solid side.
            reserve = Polygon([self.at(s, d) for s, d in (
                (left, .015), (right, .015), (right, depth), (left, depth))])
            if shell.covers(reserve):
                self.left, self.right, self.depth = left, right, depth
                self.reserve = reserve
                return True
        return False

    def street_bays(self, left, right, ground, depth, lintel, bays, door,
                    shop, arches, timber, trim, awning, rng):
        """Fit each opening separately under a common soffit, including clear returns."""
        step = (right-left)/bays
        head = lintel-(.47 if awning else min(.24, max(.05, lintel-2.3)))
        self.sides(left, right, 0, ground, 0, lintel, 7)
        previous = []
        for j in range(bays):
            start, end = left+j*step, left+(j+1)*step
            mid = (start+end)/2
            portal = shop or j == door or (arches and bays <= 3)
            width = step*(.81 if shop else .63 if portal else .48)
            if not shop:
                width = min(width, 2.32 if portal else max(1.85, step*.38))
            a, c = mid-width/2, mid+width/2
            reveal = min(depth-ground-.015, .53 if j == door else .38) if portal else .16
            sill, previous = self.landing(start, end, a, c, ground, ground+reveal, previous)
            base = round(sill+.42, 2) or .01
            if head-sill < 1.87:
                # Avoid implying a usable doorway where grade consumes the headroom.
                self.panel(start, end, ground, sill, head, 7)
                continue
            for p, q in ((start, a), (c, end)):
                self.panel(p, q, ground, sill, base, 5 if timber else 8)
                self.panel(p, q, ground, base, head, 7)
            if portal:
                rise = 0
                if arches and head-sill >= 2.42 and (j == door or bays <= 3):
                    rise = min(width*.41, (head-sill)*.27, head-sill-2.08)
                shutter = shop and not self.b.felipe and j != door and rng.random() < .58
                self.portal(a, c, ground, sill, head, rise, shop, shutter, trim, reveal)
            else:
                bottom = round(sill+.84, 2) or .01
                self.panel(a, c, ground, sill, base, 5 if timber else 8)
                self.panel(a, c, ground, base, bottom, 7)
                self.window(a, c, ground, bottom, head, True)
        self.panel(left, right, ground, head, lintel, 7)
        return head

    def build(self, top, floors):
        b = self.b
        rng = Random(b.seed)
        left, right, depth = self.left, self.right, self.depth
        span = right-left
        shop = self.shopfront(rng)
        levels, split = self.tiers(top, floors, shop)
        timber = not shop and levels <= 3 and (not b.felipe or rng.random() < .31)
        balcony = (levels > 1 and depth >= 1 and
                   (timber or (b.felipe and rng.random() < .86)))
        awning = shop and not balcony and (not b.felipe or rng.random() < .5)
        pitch = rng.uniform(3.5, 4.8) if shop else rng.uniform(2.65, 3.65)
        bays = min(6, max(1, round(span/pitch)))
        step = span/bays
        door = rng.randrange(bays) if timber else (bays-1)//2
        arches = b.felipe and not timber and rng.random() < .83
        trim = rng.choice((2, 2, 5)) if b.felipe else 5
        ceiling = top-.21
        lintel = split-.19 if levels > 1 else ceiling
        awning = awning and lintel >= 2.8
        reach = rng.uniform(.95, 1.29) if awning or balcony else rng.uniform(.52, .79)
        ground = min(depth-.23, depth*.7, reach)
        upper = min(depth-.18, rng.uniform(1.12, 1.58) if balcony else rng.uniform(.26, .44))
        self.panel(0, left, 0, 0, top, 7)
        self.panel(right, self.length, 0, 0, top, 7)
        head = self.street_bays(left, right, ground, depth, lintel, bays, door, shop,
                                arches, timber, trim, awning, rng)
        if awning:
            # Sloping sheet, hem and shaded underside tied to the lintel.
            self.face(5, (left, .04, head+.14), (left, ground, lintel-.04),
                      (right, ground, lintel-.04), (right, .04, head+.14))
            self.panel(left, right, .04, head+.045, head+.14, 5)
            self.face(4, (left, .04, head+.045), (right, .04, head+.045),
                      (right, ground, lintel-.14), (left, ground, lintel-.14))
            for i in range(1, bays):
                self.corbel(left+i*step, ground, lintel-.14, 5, lintel-.14-head-.045)
        self.deck(left, right, 0, ground, lintel, 4, True)
        if levels > 1:
            slab = 5 if timber else 2
            self.panel(left, right, 0, lintel, split, slab)
            self.deck(left, right, 0, upper, split, slab)
            self.sides(left, right, 0, upper, split, ceiling, 7)
            if balcony:
                for i in range(bays+1):
                    self.corbel(max(left+.13, min(right-.13, left+i*step)), ground, lintel, slab)
                cover = ceiling
                if timber and levels == 3:
                    cover = split+(ceiling-split)/2-.1
                    self.deck(left, right, 0, upper, cover, 4, True)
                    self.panel(left, right, 0, cover, cover+.1, 5)
                    self.deck(left, right, 0, upper, cover+.1, 1)
                self.gallery(left, right, split, cover, bays, timber)
            self.upper_storeys(left, right, upper, split, ceiling, levels-1, bays, balcony)
            self.deck(left, right, 0, upper, ceiling, 4, True)
        self.panel(left, right, 0, ceiling, top, 5 if timber else 2)

    def upper_storeys(self, left, right, depth, low, top, count, bays, balcony):
        # Keep the street gallery detailed. Simplify high, broad runs into
        # fewer grouped windows while leaving the source storey count intact.
        count = min(count, 12)
        bays = min(bays, max(1, 16//count))
        step = (right-left)/bays
        tier = (top-low)/count
        for i in range(count):
            base = low+i*tier
            sill = base+(.08 if balcony and i == 0 else min(.84, tier*.29))
            head = base+tier-min(.51, tier*.17)
            half = step*(.28 if balcony else .34)
            self.panel(left, right, depth, base, sill, 7)
            self.panel(left, right, depth, head, base+tier, 7)
            last = left
            for j in range(bays):
                mid = left+step*(j+.5)
                self.panel(last, mid-half, depth, sill, head, 7)
                self.window(mid-half, mid+half, depth, sill, head, i == 0)
                last = mid+half
            self.panel(last, right, depth, sill, head, 7)


class Casco(Block):
    datum = None

    def bake(self, ground, toe):
        if self.ref in _parcels(self.row["neighborhood"])[0]:
            self.datum = ground
        return super().bake(ground, toe)

    def __init__(self, ref, row):
        super().__init__(ref, row)
        if row["neighborhood"] not in ("san-felipe", "santa-ana"):
            raise ValueError((ref, "Outside the Casco street study"))
        self.felipe = row["neighborhood"] == "san-felipe"
        tags = row["tags"]
        self.shop = tags.get("building:use", self.kind) in {"commercial", "retail", "shop", "supermarket"}
        body, trim, roof = Random(self.seed).choice(FELIPE if self.felipe else ANA)
        if self.observed.get("color"):
            body = self.palette[7]
        self.palette[0] = self.palette[7] = _colour(tags.get("building:colour"), body)
        self.palette[1] = _colour(tags.get("roof:colour"), roof)
        if not self.observed.get("accent"):
            self.palette[5] = trim
        if not self.observed.get("glass"):
            self.palette[3] = 0x45575B
        self.palette[2] = 0xF1EBDA
        self.palette[4] = 0x71685D
        self.palette[6] = 0x302F30
        self.palette.append(0xAFA99B)

    def part_colours(self, tags, start):
        # One shared Blender material list, but finish overrides belong only
        # to the faces of the part that actually carries the tag.
        overrides = {}
        for slot, field in ((7, "building:colour"), (1, "roof:colour")):
            rgb = _colour(tags.get(field), self.palette[slot])
            if rgb == self.palette[slot]:
                continue
            if rgb not in self.palette[1:]:
                self.palette.append(rgb)
            overrides[slot] = self.palette.index(rgb, 1)
        for i in range(start, len(self.faces_meta)):
            slot = self.faces_meta[i]
            self.faces_meta[i] = overrides.get(slot, slot)

    def street_face(self, outline, walls):
        """Choose one outward ground wall with an unobstructed street approach.

        Reject grazing views, internal seams, hidden returns and courtyard
        edges. Trim a partly shared wall to the clear stretch facing the road.
        """
        sx, sz = self.row["street"]
        outside = union_all([Polygon(p.exterior) for p in pieces(outline)])
        boundary = outside.boundary.buffer(.015)
        approach = LineString([(self.x, self.z), (sx, sz)])
        refs, tree = _parcels(self.row["neighborhood"])
        others = []
        if self.ref in refs:
            region = outside.union(approach).envelope.buffer(.15)
            others = [tree.geometries[i] for i in tree.query(region) if i != refs[self.ref]]
        blocked = union_all(others).buffer(.08)
        best, chosen = 0, None
        for edge in walls:
            x, z, a, c, low, high = edge
            length = hypot(a-x, c-z)
            if low or length < 2.65 or high < 2.4:
                continue
            u, v = (a-x)/length, (c-z)/length
            offset = (sx-x)*v-(sz-z)*u
            if offset < -.12:
                continue
            line = LineString([(x, z), (a, c)])
            if not boundary.covers(line):
                continue
            for run in get_parts(line.difference(blocked)):
                if run.length < 2.65:
                    continue
                # A road sample may fall close to one end of a long wall.
                # Test the approach there, not just at the wall midpoint.
                target = (sx+v*max(0, .2-offset), sz-u*max(0, .2-offset))
                at = max(1, min(run.length-1, (sx-run.coords[0][0])*u+(sz-run.coords[0][1])*v))
                px, pz = run.interpolate(at).coords[0]
                distance = hypot(target[0]-px, target[1]-pz)
                facing = ((sx-self.x)*v-(sz-self.z)*u)/max(.01, approach.length)
                if facing < .45 or max(.2, offset)/distance < .48:
                    continue
                sight = LineString([(px+.025*v, pz-.025*u), target])
                if outside.intersects(sight) or blocked.intersects(sight):
                    continue
                score = facing**2*min(run.length, 16)**.45/(4+distance+2*run.distance(approach))
                if score > best:
                    best, chosen = score, (edge, run.coords[0], run.coords[-1])
        return chosen

    def cap(self, poly, tags, h):
        shape = tags.get("roof:shape")
        if not shape and h < 15 and not poly.interiors and not self.shop:
            shape = Random(self.seed+17).choice(("hipped", "gabled", "flat")
                                                if self.felipe else ("gabled", "flat", "flat"))
        if shape in ("hipped", "gabled", "pyramidal") and h >= 3 and poly.area >= 14:
            rect = roof_rectangle(poly)
            long = max((LineString(pair) for pair in zip(rect.exterior.coords,
                       rect.exterior.coords[1:])), key=lambda line: line.length)
            width = rect.area/long.length
            # A central courtyard may cut only part of a tagged ridge.
            # Check that some portion reaches the full mapped elevation.
            roof = set_precision(poly, 0)
            supported = roof.covers(rect.centroid)
            if not supported and shape != "pyramidal":
                (x, z), (a, c) = long.coords
                reach = (long.length-(width if shape == "hipped" else 0))/2
                dx, dz = (a-x)*reach/long.length, (c-z)*reach/long.length
                mx, mz = rect.centroid.coords[0]
                ridge = LineString([(mx-dx, mz-dz), (mx+dx, mz+dz)])
                supported = roof.intersection(ridge).length > .05
            if width >= 1 and supported:
                rise = min(number(tags.get("roof:height")) or .94, .15*width, h*.19)
                self.pitch(roof, shape, h-rise, h)
                return h-rise
        self.roof(poly, h)
        return h

    def build(self):
        sections, method = surfaces(self.ref, self.row)
        outline = set_precision(make_poly(self.row["outline"]), 0)
        standalone = method == "outline"
        detached = [p for path in self.row.get("otherOutlines", []) for p in pieces(make_poly(path))]
        if detached:
            if not standalone:
                raise ValueError((self.ref, "Check detached part ownership"))
            outline = set_precision(union_all([outline, *detached]), 0)
        plain = self.kind in OPEN | {"bridge", "ruins", "construction", "church", "chapel",
                                     "cathedral", "temple", "mosque", "synagogue", "shed",
                                     "grandstand", "train_station"}
        front = None if plain else self.street_face(outline, (
            edge for section in sections for edge in section[5]))
        returns = not plain and self.ref in _parcels(self.row["neighborhood"])[0]
        if returns:
            outside = union_all([Polygon(p.exterior) for p in pieces(outline)])
            boundary = outside.boundary.buffer(.015)
        for key, h, basis, base, caps, walls in sections:
            start = len(self.faces)
            tags = self.row["tags"] if key == self.ref else self.row["parts"][key]["tags"]
            floors = OLD["storeys"].get(key) or number(tags.get("building:levels")) or None
            polys = [p for path in caps for p in pieces(make_poly(path))]
            if standalone:
                base = number(tags.get("min_height")) or round(3.2*number(tags.get("building:min_level")), 2)
                if base >= h:
                    raise ValueError((key, "Check raised outline"))
                polys.extend(detached)
            if self.kind in OPEN and standalone and not base:
                for poly in polys:
                    shade(self, poly, h, 0)
            else:
                for poly in detached:
                    self.perimeter(poly, base, h, 7)
                top = h
                if standalone and len(polys) == 1 and not base and not plain:
                    top = self.cap(polys[0], tags, h)
                else:
                    for poly in polys:
                        self.roof(poly, h)
                        if base:
                            self.roof(poly, base, 4, down=True)
                # Fit the main arcade first. Each section owns its own
                # reserves because the roof cells have disjoint interiors.
                shell = set_precision(union_all(polys), 0).buffer(.003)
                occupied = []
                primary = None
                shop = self.shop
                if front and not base and top >= 2.4 and any(e is front[0] for e in walls):
                    _, start_at, end_at = front
                    candidate = _Front(self, (*start_at, *end_at))
                    if candidate.fit(shell):
                        primary = candidate
                        shop = primary.shopfront(Random(self.seed))
                        occupied.append(primary.reserve)
                for edge in walls:
                    x, z, a, c, low, high = edge
                    low = max(base, low)
                    high = min(top, high)
                    if primary and edge is front[0]:
                        primary.build(high, floors)
                        self.wall(x, z, *start_at, low, high, 7)
                        self.wall(*end_at, a, c, low, high, 7)
                        continue
                    if (returns and not low and high >= 2.4 and hypot(a-x, c-z) >= 2.35
                            and boundary.covers(LineString([(x, z), (a, c)]))):
                        side = _Front(self, edge)
                        runs = side.clear_runs(outside, shell, occupied)
                        if runs:
                            last = 0
                            for left, right in sorted(runs):
                                side.panel(last, left, 0, 0, high, 7)
                                side.return_bays(left, right, high, floors, shop)
                                occupied.append(Polygon([side.at(s, d) for s, d in (
                                    (left, 0), (right, 0), (right, .55), (left, .55))]))
                                last = right
                            side.panel(last, side.length, 0, 0, high, 7)
                            continue
                    if not plain and not front and not low and high > 2.4:
                        # A blocked approach gets opaque masonry courses.
                        # No guessed entrance down a neighboring passage.
                        self.wall(x, z, a, c, 0, .48, 8)
                        self.wall(x, z, a, c, .48, high-.18, 7)
                        self.wall(x, z, a, c, high-.18, high, 2)
                    else:
                        self.wall(x, z, a, c, low, high, 7)
            if key != self.ref:
                self.part_colours(tags, start)
            self.groups.append([key, h, basis, base, floors, len(self.faces)])
        return method, max(section[1] for section in sections)
