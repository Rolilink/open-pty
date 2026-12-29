"""Recheck Torre Mundial, Supreme Storage and Condominio Anayansi against the dated Panama PBF."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

import osmium
from shapely import LineString, union_all

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock,
                             check_pause, check_report, ref, require,
                             rounded_point, source_record)


REPORT = ROOT / "models/skyline/mundial-audit.json"
MUNDIAL, SUPREME, ANAYANSI = 386567270, 1315833350, 386998665
DRIVEWAY = 1568657988
BUILDINGS = {
    MUNDIAL: ("P.H. Torre Mundial", 14, {1568657985: 14, 1568657986: 4, 1586545397: 2, 1586545398: 1}),
    SUPREME: ("Supreme Storage", 15, {1585273756: 15, 1585273757: 5, 1586402648: 5}),
    ANAYANSI: ("Condominio Anayansi", 12, {}),
}
RINGS = [*BUILDINGS, *(part for _, _, parts in BUILDINGS.values() for part in parts)]
# (name, surface, one-way, lanes, service)
ROADS = {
    DRIVEWAY: (None, None, "yes", None, "driveway"),
    860209444: ("Avenida Balboa", "asphalt", "yes", "3", None),
    28878447: ("Calle 41", "asphalt", "yes", None, None),
    561329248: ("Avenida 5a Sur", "asphalt", "no", None, None),
    561329249: ("Avenida 5a Sur", "asphalt", "no", None, None),
    561329247: ("Avenida 5a Sur", "asphalt", "no", None, None),
    28878128: ("Calle 38", "asphalt", "yes", None, None),
}
JOINS = {
    290304120: [28878447, 860209444],
    317440938: [28878447, 28878456, 386989162],
    317441011: [28878111, 561329246, 561329248],
    317441097: [561329249, 1568657973],
    317441098: [28878128, 860209444],
    317441101: [28878128, 561329247],
    317441102: [28878128, 265035144, 386989162],
    317441105: [28878053, 28878128, 28878129, 619834153],
    317441115: [28878137, 386567272, 561329246, 561329247],
    317441217: [28878113, 28878128],
    317443735: [28878111, 860209444],
    317443832: [28878447, 561329248, 561329249],
    317443833: [28878113, 28878447, 380227016],
    880919642: [561329250, 860209444],
    880919643: [561329251, 860209444],
    1599478079: [146688652, 860209444, 1124504382],
    2708397134: [860209444, 1422723353],
    3048489750: [300746751, 860209444],
    3899068714: [386567272, 860209444],
    12175784146: [28878128, 1315432490],
    12175784149: [28878128, 1315432490],
    12242533572: [28878447, 1323034161],
    12242533585: [28878447, 1323034164],
    14288483488: [860209444, 1568657988],
    14288483494: [860209444, 1568657988],
    14431376625: [561329249, 1586545401],
    14431376630: [561329249, 1586545406],
}
CONTROLS = {317441115: "traffic_signals", 3048489750: "crossing"}


def way(ident):
    return ref("way", ident)


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        rings = {w: (None,) * 5 for w in RINGS}
        super().__init__(pbf, rings, ROADS, way_tags=("addr:street", "amenity", "roof:shape", "access"),
                         node_tags=("barrier", "traffic_signals", "crossing", "access"))
        check_pause()
        for obj in osmium.FileProcessor(pbf, osmium.osm.RELATION):
            if (obj.tags.get("type") == "building" or
                    "building" in obj.tags or "building:part" in obj.tags):
                require(not any(m.type == "w" and m.ref in rings for m in obj.members),
                        f"Check building relation r{obj.id} using a selected ring")
        self.scan_context(pbf, BUILDINGS, {n for w in ROADS for n in self.refs[w]},
                          check_surroundings=True)

    def buildings(self):
        for w in RINGS:
            tags = self.ways[w]["tags"]
            require(not set(HEIGHT_TAGS) & tags.keys() and "building:min_level" not in tags and "roof:shape" not in tags,
                    f"Check height, roof or offset evidence at w{w}")
            require(not any(self.outline_access(w).values()) and "entrance" not in tags,
                    f"Check access evidence at w{w}")
        for a, b in combinations(BUILDINGS, 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Overlapping outlines w{a} and w{b}")
        rows = []
        for w, (name, levels, parts) in BUILDINGS.items():
            outline = self.polygons[w]
            t = self.ways[w]["tags"]
            require(t.get("name") == name and "building" in t, f"Check identity of w{w}")
            require(t.get("building:levels") == (str(levels) if levels else None),
                    f"Check total count at w{w}")
            require(sorted(self.matches[w]) == sorted(parts), f"Check part ownership at w{w}")
            measured = {}
            for ident, count in parts.items():
                p = self.polygons[ident]
                tags = self.ways[ident]["tags"]
                require(tags.get("building:levels") == (str(count) if count else None),
                        f"Check part count at w{ident}")
                # Preserve both ends of the recorded seam, including a small
                # disagreement with the shell. No tolerance on any other part.
                outside = p.difference(outline).area
                if ident in (1586545397, 1586545398):
                    require(.052 < outside < .056, f"Check front strip w{ident}")
                else:
                    require(outline.covers(p), f"Part w{ident} outside w{w}")
                measured[way(ident)] = {"area_m2": round(p.area, 4), "levels": count,
                                        "area_outside_m2": round(outside, 5)}
            for a, b in combinations(parts, 2):
                require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                        f"Parts w{a} and w{b} overlap")
            uncovered = outline.difference(union_all([self.polygons[i] for i in parts]))
            if w == MUNDIAL:
                require(.033 < uncovered.area < .037, "Review the south end of the entrance seam")
            if w == SUPREME:
                require(uncovered.is_empty, "The storage block parts must cover its outline")
            rows.append({"outline": way(w), "area_m2": round(outline.area, 4), "levels": levels,
                         "parts": measured, "area_without_parts_m2": round(uncovered.area, 4)})
        # Report a centreline distance only. Pavement width comes from
        # the viewer and access cannot be inferred from this distance.
        drive = LineString([self.points[n] for n in self.refs[DRIVEWAY]])
        distance = self.polygons[MUNDIAL].distance(drive)
        require(.98 < distance < 1.01, "Recheck the driveway offset and rendered clearance")
        rows[0]["distance_to_w1568657988_axis_m"] = round(distance, 4)
        return rows

    def streets(self):
        for w, fields in ROADS.items():
            tags = self.ways[w]["tags"]
            require(tuple(tags.get(k) for k in ("name", "surface", "oneway", "lanes", "service"))
                    == fields, f"Check w{w} details")
        joins = {n: sorted(ways) for n, ways in self.highway_owners.items() if len(ways) > 1}
        require(joins == JOINS, f"Check junctions against entire extract {joins}")
        require(self.connecting_ways.keys() == set().union(*joins.values()) - ROADS.keys(),
                "Inconsistent list of connecting ways")
        require(CONTROLS.keys() <= joins.keys(), "Unlinked traffic control")
        for n in self.highway_owners:
            tags = self.nodes[n]["tags"]
            require("crossing" not in tags and tags.get("highway") == CONTROLS.get(n),
                    f"Check control tags at n{n}")
            require("barrier" not in tags, f"Check barrier tags at n{n}")
        require([self.refs[DRIVEWAY][0], self.refs[DRIVEWAY][-1]] == [14288483488, 14288483494],
                "Review direction or endpoints of drive")
        require("width" not in self.ways[DRIVEWAY]["tags"], "Use new width evidence")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [way(w) for w in sorted(self.highway_owners[n])]}
                for n in sorted(joins)}

    def report(self):
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 41,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Closed ways with positive intersection area. Building relations checked by shared ring.",
                "levels": "All counts are totals. The original one- and two-level strips have a small seam mismatch.",
                "access": "No entrance on the ten rings. No highway shares a node with the three outlines.",
                "roads": "Full shared-node topology of seven highway ways. Driveway distance refers to its centreline.",
            },
            "buildings": self.buildings(), "street_nodes": self.streets(),
            "connecting_ways": {way(w): self.connecting_ways[w] for w in sorted(self.connecting_ways)},
            "ways": {way(w): self.way_report(w) for w in sorted(self.selected)},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Torre Mundial audit")
