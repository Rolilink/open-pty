"""Publish street networks and pedestrian access in San Miguelito and Panamá Norte.

Compile the eight packages together so crossing an issue boundary never changes
road colour or resets a ramp. Assign the complete way to the area containing
the longest portion of its mapped centreline. Retain every prior street ledger.
"""
# SPDX-License-Identifier: CC0-1.0
import argparse
from collections import Counter
import json
from math import atan2, degrees, floor, hypot
from pathlib import Path
import re

import numpy as np
import osmium
import shapely as sh
from shapely import box
from shapely.affinity import scale
from shapely.strtree import STRtree

from calidonia_block import check_pause, project, require
from centro_inventory import read_pbf
from district_areas import AREAS, BOUNDARIES, WINDOW
import north_streets as roads
import district_cover as cover

PITCHES = {"basketball": (14, 8, 40, 25), "soccer": (16, 9, 120, 80),
           "multi": (18, 10, 55, 32), "tennis": (19, 8, 46, 26),
           "volleyball": (13, 7, 30, 20)}
NORTH = {"zaita", "gonzalillo", "chilibre", "caimitillo"}


def tile(x, z):
    return f"{floor(x / 2000)}_{floor(z / 2000)}"


def previous():
    ways, fixtures = {}, set()
    for key, codes in roads.read("src/curb-tiles.json").items():
        for code in codes:
            if code in AREAS:
                continue
            entry = roads.read(f"public/curbs/{code}/{key}.json")
            for i, row in entry["ways"].items():
                ways[key, int(i)] = row
            fixtures.update(item[5] for item in entry["items"] if item[5])
            fixtures.update(j[0] for j in entry["junctions"])
    return ways, fixtures


def rectangle(poly, sport):
    """Keep the rendered slab inside the tagged pitch, including its corners."""
    dims = PITCHES.get(sport)
    if not dims or not poly.is_valid or poly.area < 90:
        return
    with np.errstate(invalid="ignore"):
        box = poly.minimum_rotated_rectangle
    if not box.is_valid or box.area <= 0:
        return
    if box.area > poly.area * 1.26:
        return
    # The small inset also pays for the coordinate / heading serialization.
    for factor in (.985, .955, .90, .84, .78):
        ring = scale(box, factor, factor)
        if not poly.contains(ring.buffer(.025)):
            continue
        c = list(ring.exterior.coords)
        a, b = max(zip(c, c[1:]), key=lambda pair: hypot(pair[0][0]-pair[1][0],
                                                        pair[0][1]-pair[1][1]))
        dx, dz = b[0]-a[0], b[1]-a[1]
        length = hypot(dx, dz)
        width = ring.area / length
        if not (dims[0] <= length <= dims[2] and dims[1] <= width <= dims[3]):
            continue
        p = ring.centroid
        return dict(x=round(p.x, 2), z=round(p.y, 2), angle=round(degrees(atan2(dz, dx)), 3),
                    length=round(length, 2), width=round(width, 2), sport=sport)


def paths(source, mask):
    """Ground steps only. Keep the existing Samaria study and all elevated links."""
    studied = {s["id"] for s in roads.read("src/samaria.json")["ways"]}
    flights, pitches = {}, {}
    for index, obj in enumerate(osmium.FileProcessor(source).with_locations()):
        if index % 100000 == 0:
            check_pause()
        if not obj.is_way() or obj.id in studied:
            continue
        t = obj.tags
        steps = t.get("highway") == "steps"
        pitch = t.get("leisure") == "pitch" and obj.is_closed()
        if not (steps or pitch) or t.get("access") == "private":
            continue
        if (t.get("indoor") == "yes" or t.get("bridge") not in (None, "no")
                or t.get("layer", "0") != "0" or t.get("tunnel") not in (None, "no")):
            continue
        pts = [project(n.location) for n in obj.nodes]
        if len(pts) < (2 if steps else 4):
            continue
        geom = sh.LineString(pts) if steps else sh.Polygon(pts)
        if not geom.is_valid or not mask.covers(geom):
            continue
        if steps:
            if geom.length < 1 or geom.length > 260:
                continue
            w = t.get("width", "").removesuffix(" m")
            measured = bool(re.fullmatch(r"\d+(?:\.\d+)?", w) and .65 <= float(w) <= 6)
            count = t.get("step_count", "")
            flights[obj.id] = dict(id=obj.id, version=obj.version, points=roads.points(geom),
                                   width=float(w) if measured else 1.54, measured=measured,
                                   count=int(count) if count.isdecimal() and 0<int(count)<=1200 else None,
                                   rail=t.get("handrail") in ("yes", "both", "left", "right"))
        else:
            sport = t.get("sport", "")
            if sport in ("soccer;basketball", "basketball;soccer"):
                sport = "multi"
            r = rectangle(geom, sport)
            if r:
                pitches[obj.id] = (geom, dict(id=obj.id, version=obj.version, **r))
    return flights, pitches


class Network:
    def __init__(self, regions):
        self.mask = sh.union_all(list(regions.values()))
        self.names = sorted(regions)
        self.areas = STRtree([regions[n] for n in self.names])
        sh.prepare(self.mask)
        for polygon in self.areas.geometries:
            sh.prepare(polygon)
        self.assigned = {}
        self.barriers = []
        self.houses = []
        self.housing = None
        self.protected = {
            # Special approach surfaces in geometry.js and through decks.
            1324872926, 1324872929, 1324872927, 858710466, 1257919934,
            299929521, 299929522, 177689218, 1329174229, 1329174232,
        }

    @staticmethod
    def check():
        check_pause()

    def owner(self, p):
        return self.names[int(self.areas.nearest(p))]

    def allocate(self, ways):
        for ident, rows in ways.items():
            portions = Counter()
            for _, _, _, path in rows:
                line = sh.LineString(path)
                for i in self.areas.query(line, predicate="intersects"):
                    zone = self.areas.geometries[i]
                    portions[self.names[i]] += (line.length if zone.covers(line)
                                                else zone.intersection(line).length)
            if portions:
                self.assigned[ident] = max(sorted(portions), key=portions.get)

    @staticmethod
    def walkable(tags, side):
        return (tags.get("sidewalk:" + side) == "yes" or
                tags.get("sidewalk:both", tags.get("sidewalk")) in (side, "both", "yes"))

    def settled(self, path, area, kind):
        # Outside the city, never run estimated sidewalks through open forest.
        if path.is_empty or area not in NORTH and kind == "residential":
            return path
        # Built-up land class allows illustrative streetscape treatment
        # where the OSM extract has public roads and few building outlines.
        x0, z0, x1, z1 = path.bounds
        built = [box(a*80-6,b*80-6,a*80+86,b*80+86)
                 for a in range(floor(x0/80),floor(x1/80)+1)
                 for b in range(floor(z0/80),floor(z1/80)+1)
                 if (a,b) in self.urban]
        reach = 42 if area in NORTH else 65
        nearby = self.housing.query(path, predicate="dwithin", distance=reach)
        if not len(nearby) and not built:
            return sh.LineString()
        buffer = sh.union_all(built + [self.houses[i].buffer(reach, quad_segs=2) for i in nearby])
        return path.intersection(buffer)

    @staticmethod
    def spacing(key, area):
        return 1.32 if area in NORTH else 1.12


def build(source):
    # read_pbf verifies the pin before using any coordinate or tag.
    districts = read_pbf(source, BOUNDARIES, window=WINDOW)[0]
    frame = sh.box(*roads.read(roads.ROOT / "manifest.json")["bounds"])
    regions = {key: sh.union_all([districts[n] for n in names]).intersection(frame)
               .difference(roads.MASK) for key, names in AREAS.items()}
    network = Network(regions)
    samples = cover.sample(regions)
    network.urban = cover.corridors(samples)
    mask = network.mask
    check_pause()
    existing, occupied = previous()
    candidates = roads.inventory(mask)
    selected = candidates
    network.allocate(selected)
    survey = roads.survey(source, mask, road_index=selected)
    for node in occupied:
        survey["nodes"].pop(node, None)
    flights, pitches = paths(source, mask)
    centerlines = STRtree([sh.LineString(path) for rows in candidates.values()
                           for _, _, _, path in rows])
    buildings = STRtree([sh.Polygon(poly[0], poly[1:]).buffer(0)
                         for _, data in roads.tile_inputs(mask)
                         for _, _, _, poly in data["buildings"]])
    extra = []
    for ident, (poly, court) in sorted(pitches.items()):
        if (len(buildings.query(poly, predicate="intersects")) or
                len(centerlines.query(poly, predicate="intersects"))):
            continue
        p = poly.centroid
        extra.append((network.owner(p), tile(p.x, p.y), "courts", court))
        network.barriers.append(poly)
    for ident, flight in sorted(flights.items()):
        line = sh.LineString(flight["points"])
        if len(buildings.query(line, predicate="crosses")):
            continue
        p = line.interpolate(.5, normalized=True)
        extra.append((network.owner(p), tile(p.x, p.y), "stairs", flight))
        network.barriers.append(line.buffer(flight["width"]*.5))
    check_pause()
    layers, totals = roads.compile_districts(survey, {}, mask=mask, extension=network)
    # A previous area owns some roads that cross these boundaries. Reuse
    # its tag row, paint and fixtures without assigning the way twice.
    # Our own walk and paint rows above are clipped to the new area only.
    ids = {r[7] for r in existing.values()}
    union = sh.union_all([mask, roads.MASK])
    sh.prepare(union)
    for name, group in layers.items():
        extended = set()
        for key, record in group.items():
            inherited = [i for i, row in record["ways"].items() if row[7] in ids]
            if not inherited:
                continue
            original = roads.read(roads.ROOT / (key+".json"))["roads"]
            for i in inherited:
                row = record["ways"].pop(i)
                require(not row[4], "Review a partly authored bridge before extending it")
                base = existing.get((key, i))
                if base is not None:
                    require(row[:5] == base[:5] and row[7] == base[7] and base[6],
                            "Review previous road boundary")
                    axis = sh.LineString(original[i][3])
                    row[6] = [] if union.covers(axis) else roads.encode(axis.difference(union))
                    row[5] = roads.encode(axis.intersection(union)) if row[6] else []
                record.setdefault("extensions", {})[i] = [base is not None, row]
                extended.add(row[7])
                totals[name]["segments"] -= 1
                totals[name]["extensionSegments"] += 1
        totals[name]["ways"] -= len(extended)
        totals[name]["extensions"] = len(extended)
    for owner, key, kind, row in extra:
        layers[owner][key].setdefault(kind, []).append(row)
        totals[owner][kind] += 1
    cover.publish(samples, regions, layers, totals, network.barriers)
    for code, group in layers.items():
        for record in group.values():
            record["districtPass"] = True
        totals[code]["elevated"] += 0
        totals[code]["splitSegments"] = sum(bool(r[6]) for item in group.values()
                                             for r in item["ways"].values())
    check_pause()
    return layers, totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", choices=sorted(AREAS), nargs="+")
    parser.add_argument("--pbf", type=Path, default=roads.PBF)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    layers, totals = build(args.pbf)
    roads.publish(layers, totals, args.groups, args.write, allowed=AREAS)


if __name__ == "__main__":
    main()
