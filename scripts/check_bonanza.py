"""Check the Calle 41 block and adjoining avenues in Calidonia (C1, #18)."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock,
                             check_report, ref, require, rounded_point, source_record)


REPORT = ROOT / "models/skyline/bonanza-audit.json"
BUILDINGS = {
    1315833798: ("P.H. Bonanza Plaza", 1568393504, "20", 1568393505, "4"),
    1086997955: ("P.H. Torre Habana", 1570972064, "16", 1570972065, "3"),
    1086997954: ("Edificio Tarraco", None, "12", None, None),
    1568587192: ("Escuela Americana", None, "6", None, None),
}
STREETS = {
    28878456: ("Calle 41", "concrete", None),
    28878447: ("Calle 41", "asphalt", None),
    28878053: ("Avenida Cuba", "asphalt", "4"),
    386989162: ("Avenida Justo Arosemena", "concrete", "4"),
}
SERVICE = {1323034165: None, 1323034166: None, 1323034167: "parking_aisle",
           1568120377: None, 1568120378: None}
ROADS = STREETS | SERVICE
JOINS = {
    290304120: [28878447, 860209444],
    317440935: [28878053, 860209443],
    317440938: [28878447, 28878456, 386989162],
    317440987: [28878053, 28878111],
    317441010: [28878111, 386989162],
    317441102: [28878128, 265035144, 386989162],
    317441105: [28878053, 28878128, 28878129, 619834153],
    317441107: [28878053, 28878137],
    317441114: [28878137, 386989162],
    317443832: [28878447, 561329248, 561329249],
    317443833: [28878113, 28878447, 380227016],
    317443963: [28878053, 28878456],
    4993058164: [386989162, 1413152632],
    12242533572: [28878447, 1323034161],
    12242533585: [28878447, 1323034164],
    12242533598: [1323034165, 1323034166],
    12242533599: [28878053, 1323034165],
    12242533600: [28878456, 1323034167],
    12242556001: [860209443, 1323034167],
    14282189615: [28878137, 1568120377],
    14282189618: [28878137, 1568120378],
    14391581537: [28878053, 1581295577],
    14391581544: [28878053, 1581295577],
}


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        super().__init__(pbf, BUILDINGS, ROADS, way_tags=("roof:shape", "addr:street"),
                         node_tags=("traffic_signals", "crossing", "barrier"))
        self.scan_context(pbf, BUILDINGS, {n for way in ROADS for n in self.refs[way]},
                          check_surroundings=True)

    def building(self, ident):
        name, upper, count, lower, base_count = BUILDINGS[ident]
        ring = self.polygons[ident]
        tags = self.ways[ident]["tags"]
        require(tags.get("name") == name and tags.get("building:levels") == count,
                f"Unexpected outline name or count at w{ident}")
        expected = [upper, lower] if upper else []
        require(sorted(self.matches[ident]) == sorted(expected), f"Review parts of w{ident}")
        for way in [ident, *expected]:
            require(not self.ways[way]["tags"].keys() & set(HEIGHT_TAGS), f"Check height w{way}")
        access = self.outline_access(ident)
        require("entrance" not in tags and not any(access.values()), f"Review access at w{ident}")
        out = {"outline": ref("way", ident), "area_m2": round(ring.area, 4), **access,
               "parts": [], "layout": "single outline"}
        if not expected:
            return out
        require(ring.equals(self.polygons[lower]) and ring.covers(self.polygons[upper])
                and ring.area > self.polygons[upper].area, f"Check stepped outline w{ident}")
        out["layout"] = "upper inside complete base"
        for part, role, levels in ((upper, "upper", count), (lower, "base", base_count)):
            t = self.ways[part]["tags"]
            require(t.get("building:part") == "yes" and t.get("building:levels") == levels,
                    f"Unexpected part w{part}")
            area = self.polygons[part].area
            out["parts"].append({"way": ref("way", part), "role": role,
                                 "area_m2": round(area, 4), "levels": int(levels)})
        return out

    def streets(self):
        for way, (name, surface, lanes) in STREETS.items():
            tags = self.ways[way]["tags"]
            require(tuple(tags.get(k) for k in ("name", "surface", "lanes", "oneway"))
                    == (name, surface, lanes, "yes"), f"Check road tags at w{way}")
        for way, kind in SERVICE.items():
            tags = self.ways[way]["tags"]
            require(tags.get("highway") == "service" and tags.get("service") == kind,
                    f"Check service road w{way}")
        joins = {n: sorted(ways) for n, ways in self.highway_owners.items() if len(ways) > 1}
        require(joins == JOINS, "Unexpected junctions in full extract")
        require(self.refs[28878447][-1] == self.refs[28878456][0] == 317440938,
                "Check Calle 41 direction at Avenida Justo Arosemena")
        require(self.refs[28878456][-1] == 317443963, "Check Calle 41 at Avenida Cuba")
        signals = sorted(n for n in joins if self.nodes[n]["tags"].get("highway") == "traffic_signals")
        require(signals == [317441107, 317441114], "Unexpected signal tags")
        adjacent = set().union(*joins.values()) - ROADS.keys()
        require(self.connecting_ways.keys() == adjacent, "Missing linked road records")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [ref("way", way) for way in joins[n]]}
                for n in sorted(joins)}

    def barriers(self):
        roads = {n for w in ROADS for n in self.refs[w]}
        gates = sorted(n for n in roads if "barrier" in self.nodes[n]["tags"])
        tagged = sorted(n for n in roads if self.nodes[n]["tags"])
        require(tagged == [317441107, 317441114, 14287622799], f"Review tagged road nodes {tagged}")
        require(gates == [14287622799] and self.nodes[gates[0]]["tags"]["barrier"] == "gate",
                "Unexpected road barrier")
        require(self.highway_owners[gates[0]] == {1323034165}, "Review gate ownership")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "way": ref("way", 1323034165)} for n in gates}

    def report(self):
        for a, b in combinations(BUILDINGS, 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Footprint overlap w{a}/w{b}")
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 38,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Closed building and building:part ways intersecting the four interiors. No multipolygon search.",
                "levels": "Use total counts including bases. Neither outlines nor parts have measured heights.",
                "roads": "Every highway way touching any node of the nine selected roads, by shared node ID.",
                "access": "No entrance tags or shared highway nodes on the four rings. Access remains unknown.",
            },
            "buildings": [self.building(ident) for ident in BUILDINGS],
            "street_nodes": self.streets(),
            "barriers": self.barriers(),
            "connecting_ways": {ref("way", way): self.connecting_ways[way] for way in sorted(self.connecting_ways)},
            "ways": {ref("way", way): self.way_report(way)
                     for way in sorted(self.polygons.keys() | ROADS.keys())},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Calle 41 audit")
