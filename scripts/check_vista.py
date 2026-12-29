"""Check the four towers and the junctions on Calles 39 and 40 (C1, #18)."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations
from math import isclose

import osmium
from shapely.geometry import Polygon, box

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock,
                             check_pause, check_report, project, ref, require,
                             rounded_point, source_record)


REPORT = ROOT / "models/skyline/vista-audit.json"
VISTA, SOUTH, BAY, ALEXA = 386993453, 386998669, 1568601734, 1574243699
BUILDINGS = {
    VISTA: ("P.H. Vista Balboa", 1585276870, "32", 1585276871, "6"),
    SOUTH: ("P.H. South Beach", 1585293522, "30", 1585293523, "5"),
    BAY: ("P.H. Balboa Bay", 1568601735, "30", 1568601736, "6"),
    ALEXA: ("P.H. Alexa", None, "16", None, None),
}
ROADS = {
    28878111: ("Calle 40 Este", "residential", "yes"),
    28878137: ("Calle 39 Este", "residential", "yes"),
    386567272: ("Calle 39 Este", "residential", "yes"),
    28878113: ("Calle Republica De Bolivia", "residential", "yes"),
    561329246: ("Avenida 5a Sur", "residential", "no"),
    561329247: ("Avenida 5a Sur", "residential", "no"),
    561329248: ("Avenida 5a Sur", "residential", "no"),
    1323034169: (None, "service", None),
    1449281338: (None, "service", None),
    1323034170: (None, "service", None),
}
SIGNAL = 317441115
GATES = {13293697218: 1449281338, 13293697219: 1323034169}
JOINS = {
    SIGNAL: [28878137, 386567272, 561329246, 561329247],
    317441011: [28878111, 561329246, 561329248],
    317441013: [28878111, 28878113],
    317441216: [28878113, 28878137],
    12242556006: [1323034169, 1449281338],
    12242556008: [28878111, 1323034169],
    12242556010: [28878113, 1323034170],
    13293697216: [28878111, 1449281338],
}


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        super().__init__(pbf, BUILDINGS, ROADS, way_tags=("roof:shape", "addr:street"),
                         node_tags=("barrier", "traffic_signals", "crossing"))
        # Search closed part ways independently of the six selected IDs.
        # A part can be a subset, cover the whole outline or just touch it.
        self.matches = {ident: [] for ident in BUILDINGS}
        region = box(-1400, -350, -1150, -100)
        require(all(region.covers(self.polygons[ident]) for ident in BUILDINGS),
                "Search bounds exclude a building")
        check_pause()
        # Test ownership against the entire extract, including unselected ways.
        self.highway_owners = {node: set() for node in JOINS.keys() | GATES.keys()}
        ways = osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
        for obj in ways:
            if "highway" in obj.tags:
                for node in obj.nodes:
                    if node.ref in self.highway_owners:
                        self.highway_owners[node.ref].add(obj.id)
            if "building:part" not in obj.tags or not obj.is_closed():
                continue
            coords = [project(n.location) for n in obj.nodes]
            if len(coords) < 4:
                continue
            shape = Polygon(coords)
            if not shape.envelope.intersects(region):
                continue
            require(shape.is_valid, f"Invalid part near block w{obj.id}")
            for ident in BUILDINGS:
                if shape.intersection(self.polygons[ident]).area > 0:
                    self.matches[ident].append(obj.id)

    def building(self, ident):
        name, upper, count, lower, base_count = BUILDINGS[ident]
        ring = self.polygons[ident]
        tags = self.ways[ident]["tags"]
        require(tags.get("name") == name and tags.get("building") == "apartments"
                and tags.get("building:levels") == count, f"Unexpected outline w{ident}")
        require("entrance" not in tags, f"Check entrance w{ident}")
        access = self.outline_access(ident)
        require(not any(access.values()), f"Check entrance or footway w{ident}")
        expected = [] if upper is None else [upper, lower]
        require(sorted(self.matches[ident]) == sorted(expected), f"Review part matches for w{ident}")
        for way in [ident, *expected]:
            require(not self.ways[way]["tags"].keys() & set(HEIGHT_TAGS), f"Check height w{way}")
        out = {"outline": ref("way", ident), "area_m2": round(ring.area, 4), **access,
               "layout": "single outline", "parts": []}
        if not expected:
            return out
        high, low = self.polygons[upper], self.polygons[lower]
        for part, levels, role in ((upper, count, "upper"), (lower, base_count, "base")):
            t = self.ways[part]["tags"]
            require(t.get("building:part") == "yes" and t.get("building:levels") == levels,
                    f"Unexpected levels or part w{part}")
            shape = self.polygons[part]
            require(ring.covers(shape), f"Part w{part} outside w{ident}")
            out["parts"].append({"way": ref("way", part), "role": role,
                                 "area_m2": round(shape.area, 4), "equals_outline": shape.equals(ring)})
        gap = ring.difference(high.union(low))
        overlap = high.intersection(low).area
        if ident == BAY:
            require(low.equals(ring) and high.within(low) and gap.is_empty
                    and isclose(overlap, high.area), "Unexpected Balboa Bay layout")
            require(self.ways[upper]["tags"].get("roof:shape") == "flat", "Check Balboa Bay roof")
            out["layout"] = "upper inside complete base"
        elif ident == VISTA:
            require(overlap == 0 and gap.geom_type == "Polygon" and len(gap.exterior.coords) == 4
                    and .19 < gap.area < .20, "Check the narrow Vista Balboa remainder")
            out["layout"] = "adjacent parts with an uncovered triangle"
            out["gap_xz_m"] = sorted(rounded_point(p) for p in list(gap.exterior.coords)[:-1])
        else:
            require(overlap == 0 and gap.is_empty, "Unexpected South Beach partition")
            out["layout"] = "adjacent parts filling outline"
        out.update(parts_overlap_m2=round(overlap, 4), uncovered_m2=round(gap.area, 4))
        return out

    def junctions(self):
        owners = {}
        for way, expectation in ROADS.items():
            tags = self.ways[way]["tags"]
            require(tuple(tags.get(k) for k in ("name", "highway", "oneway")) == expectation,
                    f"Unexpected road tags w{way}")
            for node in self.refs[way]:
                owners.setdefault(node, set()).add(way)
        shared = {n: sorted(ways) for n, ways in owners.items() if len(ways) > 1}
        require(shared == JOINS, "Unexpected shared road nodes")
        for node, ways in self.highway_owners.items():
            require(owners[node] == ways, f"Unlisted connections at n{node} from {sorted(ways - owners[node])}")
        require(self.nodes[SIGNAL]["tags"].get("highway") == "traffic_signals", "Check signal")
        for node, way in GATES.items():
            require(owners[node] == {way} and self.nodes[node]["tags"].get("barrier") == "gate"
                    and self.ways[way]["tags"].get("service") == "parking_aisle", f"Check gate n{node}")
        return {ref("node", node): {**self.nodes[node], "xz_m": rounded_point(self.points[node]),
                                    "ways": [ref("way", w) for w in sorted(owners[node])]}
                for node in sorted(shared.keys() | GATES.keys())}

    def report(self):
        for a, b in combinations(BUILDINGS, 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Footprint overlap w{a}/w{b}")
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 37,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "Local metres from WGS84. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Closed building:part ways with positive area intersection. Excludes multipolygon relations.",
                "volumes": "Upper counts include the base. No measured height on the four ways or their six parts.",
                "addresses": "Keep Calle 40 on Vista Balboa and Calle 40 Este on its street as tagged.",
                "access": "No entrance tags or shared footway nodes on the four outlines. Access remains unknown.",
                "roads": "Ten ways. All highway ways in the extract checked for shared IDs at the eight junction and two gate nodes.",
            },
            "buildings": [self.building(ident) for ident in BUILDINGS],
            "street_nodes": self.junctions(),
            "ways": {ref("way", ident): self.way_report(ident)
                     for ident in sorted(self.polygons.keys() | ROADS.keys())},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Calles 39 and 40 audit")
