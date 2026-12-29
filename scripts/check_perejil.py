"""Recheck the residential buildings and streets at Perejil against the dated Panama PBF."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

import osmium
from shapely import LineString

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock,
                             check_pause, check_report, ref, require,
                             rounded_point, source_record)


REPORT = ROOT / "models/skyline/perejil-audit.json"
BELLA, CARMANA, CONNIE = 382572620, 1568985181, 297689217
BUILDINGS = {
    BELLA: ("P.H. Bella Vista", 20, {1431075072: None, 1431075073: 1}),
    CARMANA: ("Condominio Carmana", 10, {382572624: 10, 1568985182: 1}),
    CONNIE: ("P.H. Connie", 7, {}),
}
RINGS = [*BUILDINGS, *(part for _, _, parts in BUILDINGS.values() for part in parts)]
# (name, surface, one-way, lanes, service)
AVENUE = ("Avenida Central", "asphalt", "yes", "3", None)
AISLE = (None, None, None, None, "parking_aisle")
ROADS = {
    600407152: ("Calle José Moisés Abadi", None, None, None, None),
    1431071401: AISLE,
    1431071402: AISLE,
    1431071403: AISLE,
    148286758: ("Calle 3a Perejil del Antiguo Colegio Javier", "asphalt", None, None, None),
    618626190: AVENUE,
    618626191: AVENUE,
    1568985178: (None, None, None, None, None),
    37958761: ("Calle 2a Perejil", "asphalt", None, None, None),
    1427235705: AVENUE,
}
JOINS = {
    317441229: [380227015, 1427235705],
    317441290: [380228813, 618626188, 619834155, 1427235705],
    445828798: [37958741, 37958761, 619834154],
    445828802: [37958761, 618626191, 1427235705],
    445828803: [37958765, 1427235705],
    1613904556: [148286758, 618626190, 618626191],
    1613904557: [148286758, 1568985178],
    3869437695: [31845222, 387000970, 618626190],
    5709288229: [600407152, 619834154, 619834156],
    5709288230: [600407152, 1431071389],
    5709288232: [600407152, 1431071380],
    5709288238: [600407152, 701653895],
    13154536456: [600407152, 1431071379],
    13154542276: [701653895, 1431071401],
    13154542277: [1431071401, 1431071402],
    13154542279: [600407152, 1431071401],
    13154542280: [1431071402, 1431071403],
    13154542325: [600407152, 1431071408],
    13154542327: [600407152, 1431071409],
    14294314921: [37958761, 1569218796],
    14294494963: [37958761, 1569229848],
    14298232416: [1427235705, 1569580415],
    14298232429: [1427235705, 1569580417],
    14403007102: [1427235705, 1582820590],
}
GATES = {1613904557: {148286758, 1568985178}, 5709288235: {600407152}, 11419828404: {600407152}}
SIGNAL = 317441290


def way(ident):
    return ref("way", ident)


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        rings = {w: (None,) * 5 for w in RINGS}
        super().__init__(pbf, rings, ROADS, way_tags=("addr:street", "roof:shape", "roof:levels",
                                                    "roof:height", "access"),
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
            require(not set(HEIGHT_TAGS + ("building:min_level", "roof:shape", "roof:levels", "roof:height"))
                    & tags.keys(),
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
            require(t.get("name") == name and t.get("building") == "apartments", f"Check identity of w{w}")
            require(t.get("building:levels") == (str(levels) if levels else None),
                    f"Check total count at w{w}")
            require(sorted(self.matches[w]) == sorted(parts), f"Check part ownership at w{w}")
            measured = {}
            for ident, count in parts.items():
                p = self.polygons[ident]
                tags = self.ways[ident]["tags"]
                require(tags.get("building:levels") == (str(count) if count else None),
                        f"Check part count at w{ident}")
                require(outline.covers(p), f"Check boundary at w{ident}")
                measured[way(ident)] = {"area_m2": round(p.area, 4), "levels": count}
            rows.append({"outline": way(w), "area_m2": round(outline.area, 4),
                         "levels": levels, "parts": measured})
        high, low = self.polygons[1431075072], self.polygons[1431075073]
        require(high.intersection(low).area == 0 and high.union(low).equals(self.polygons[BELLA]),
                "Check the two adjacent parts of Bella Vista")
        rows[0]["part_layout"] = "partition"
        rows[0]["distance_to_w1431071402_axis_m"] = round(self.polygons[BELLA].distance(
            LineString([self.points[n] for n in self.refs[1431071402]])), 4)

        # Here the lower part coincides with the entire building. Counting
        # its intersection with the upper part twice inflates the lot area.
        high, low = self.polygons[382572624], self.polygons[1568985182]
        require(low.equals(self.polygons[CARMANA]) and low.contains_properly(high),
                "Check Carmana tower on complete base")
        rows[1]["part_layout"] = "nested"
        rows[1]["exposed_base_m2"] = round(low.difference(high).area, 4)
        shared = low.intersection(self.polygons[CONNIE])
        require(shared.geom_type == "LineString" and len(shared.coords) == 2, "Check common wall")
        shared_nodes = sorted(set(self.refs[CARMANA]) & set(self.refs[CONNIE]))
        require({self.points[n] for n in shared_nodes} == set(shared.coords), "Check shared nodes")
        rows[1]["common_wall"] = {"with": way(CONNIE), "length_m": round(shared.length, 4),
                                  "nodes": [ref("node", n) for n in shared_nodes]}
        rows[2]["part_layout"] = "none"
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
        require(SIGNAL in joins and GATES.keys() <= self.highway_owners.keys(), "Missing junction or gate")
        require(self.refs[618626190][-1] == self.refs[618626191][0] == 1613904556 and
                self.refs[618626191][-1] == self.refs[1427235705][0] == 445828802,
                "Check order of Avenida Central segments")
        for n, owners in self.highway_owners.items():
            tags = self.nodes[n]["tags"]
            require("crossing" not in tags and
                    tags.get("highway") == ("traffic_signals" if n == SIGNAL else None),
                    f"Check control tags at n{n}")
            require(tags.get("barrier") == ("gate" if n in GATES else None), f"Check gate n{n}")
            require(tags.get("access") == ("no" if n == 11419828404 else None), f"Check access n{n}")
            if n in GATES:
                require(owners == GATES[n], f"Check gate ownership at n{n}")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [way(w) for w in sorted(self.highway_owners[n])]}
                for n in sorted(joins.keys() | GATES.keys())}

    def report(self):
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 42,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Closed ways with positive intersection area. Building relations checked by shared ring.",
                "levels": "All counts are totals. Null means a missing tag on the part, even if the outline has a count.",
                "access": "No entrance on the seven rings. No highway shares a node with the three outlines.",
                "roads": "Full shared-node topology of ten highway ways. One gate also lies at a join.",
            },
            "buildings": self.buildings(), "street_nodes": self.streets(),
            "connecting_ways": {way(w): self.connecting_ways[w] for w in sorted(self.connecting_ways)},
            "ways": {way(w): self.way_report(w) for w in sorted(self.selected)},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Perejil audit")
