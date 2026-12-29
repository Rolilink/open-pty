"""Measure the two hospitals, school, hotel and separate elevated link on Calles 33 and 34."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

import osmium
from shapely import LineString, box

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock, check_pause,
                             check_report, ref, require, rounded_point, source_record)


REPORT = ROOT / "models/skyline/calle34-audit.json"
MATERNITY, CHILDREN, SCHOOL, HOTEL = 146800483, 146800484, 146800482, 1572284574
LINK, NORTH, WALK = 913228418, 913235077, 696991672
# Name, high part, total levels, low part, levels on that part.
BUILDINGS = {
    MATERNITY: ("Hospital Maternidad", None, 9, None, None),
    CHILDREN: ("Hospital del Niño", 1583849108, 5, 1583849109, 1),
    SCHOOL: ("Escuela Panamá", None, 2, None, None),
    HOTEL: ("Hotel Innfiniti", 1572284575, 15, 1572284576, 3),
    LINK: (None, None, 4, None, None),
}
NEIGHBOURS = {NORTH: 5, 384060294: 1, 384064323: 1, 1585216888: 2}
USAGE = {MATERNITY: "hospital", CHILDREN: "hospital", SCHOOL: "school", HOTEL: "hotel", LINK: "bridge"}
ROADS = {
    28878225: ("residential", "Calle 33", "yes", "asphalt", None, None, None),
    146798984: ("service", "Calle 35 Este", None, None, None, None, None),
    146798999: ("service", None, None, None, None, None, None),
    265035155: ("residential", "Calle 34 Este", "yes", "asphalt", None, None, None),
    380227014: ("residential", "Avenida Ecuador", "yes", "asphalt", "1", None, None),
    380231546: ("residential", "Avenida México", "yes", None, None, None, None),
    384052614: ("residential", "Avenida México", "yes", "asphalt", "2", None, None),
    384060298: ("residential", "Avenida Ecuador", "yes", "asphalt", "1", None, None),
    696991672: ("footway", None, None, None, None, None, "yes"),
    834009786: ("service", "Calle 35 Este", None, None, None, None, None),
    1246878770: ("service", None, None, None, None, "parking_aisle", None),
    1246878771: ("service", None, None, None, None, "parking_aisle", None),
    1246878772: ("service", None, None, None, None, None, None),
    1585216891: ("service", None, None, None, None, "driveway", None),
    1586631586: ("service", None, None, None, None, None, None),
}
JOINS = {
    247116280: [28878225, 380227013, 386987696, 702928750],
    317441505: [265035144, 265035155, 589716804, 702928750],
    317441665: [28878225, 1422723353],
    317442311: [73158878, 380227014, 702928750],
    317442379: [28878225, 380231546],
    317442445: [176584225, 380231546],
    317442446: [380227012, 380231546],
    317442447: [28878221, 380231546],
    317442448: [380227014, 380231546],
    317442450: [265035155, 380231546],
    317442463: [28878254, 380231546],
    317442599: [28878302, 380231546, 384052613],
    317442678: [28878300, 380231546],
    633417488: [146798984, 146799001, 561329251],
    956345230: [380231546, 387003176],
    956345248: [28878268, 380231546],
    1600334034: [146798984, 146798999, 834009786],
    1600334085: [146798975, 834009786],
    1600334124: [146798999, 265035155],
    1866687338: [380227014, 1422723353],
    1902419906: [265039136, 384052613, 384052614, 563396145],
    3835739959: [265035155, 1422723353],
    3835739960: [265035155, 1246878772],
    3873491137: [28878302, 384052614],
    3873491138: [28878300, 384052614],
    3873491139: [28878268, 384052614],
    3873491140: [384052614, 387003176],
    3873491141: [176584225, 384052614],
    3873491142: [28878254, 384052614],
    3873491143: [380227012, 384052614],
    3873491144: [28878221, 384052614],
    3873491145: [28878225, 384052614],
    3873491146: [380227014, 384052614],
    3873491147: [265035155, 384052614],
    3873569199: [384060298, 702928750],
    3873569200: [380231546, 384060298],
    3873569201: [384052614, 384060298],
    3873569202: [384060298, 1422723353],
    5952050892: [146798984, 1584147881],
    11357405026: [380231546, 1224676423],
    11403494729: [146798984, 696991672],
    11403494730: [696991672, 834009786],
    11435962740: [384060298, 619834153],
    11591834830: [1246878770, 1246878771],
    11591834839: [1246878770, 1246878771],
    11591834846: [380227014, 1246878771],
    11591834848: [380227014, 1246878772],
    14316687992: [28878225, 1571457444],
    14316751828: [28878225, 1571457453],
    14323906530: [384060298, 1572293115],
    14422062947: [28878221, 1585216891],
    14430843870: [384060298, 1586454196],
    14431580626: [265035155, 1586604056],
    14431580640: [265035155, 1586604062],
    14431580642: [265035155, 1586604063],
    14431702394: [834009786, 1586631586],
    14431702397: [696991672, 1586631586],
}
NODE_TAGS = {
    317441505: {"highway": "traffic_signals", "traffic_signals": "signal"},
    317442463: {"highway": "traffic_signals", "traffic_signals": "signal"},
    3835739959: {"access": "private"},
    3835739960: {"access": "private"},
    3873491142: {"highway": "traffic_signals", "traffic_signals": "signal"},
    12242506163: {"barrier": "swing_gate", "access": "permissive"},
    14430784764: {"barrier": "gate", "access": "permissive"},
    14431580631: {"entrance": "yes"},
    14431702380: {"barrier": "gate"},
    14431702397: {"highway": "crossing"},
}


def way(n):
    return ref("way", n)


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        super().__init__(pbf, BUILDINGS, ROADS, tile=box(-2000, 0, 0, 2000),
                         way_tags=("addr:street", "amenity", "roof:shape", "roof:levels",
                                   "roof:height", "layer", "covered", "access"),
                         node_tags=("barrier", "access", "traffic_signals", "crossing"),
                         neighbours=NEIGHBOURS)
        check_pause()
        for obj in osmium.FileProcessor(pbf, osmium.osm.RELATION):
            if obj.tags.get("type") in ("building", "multipolygon"):
                require(not any(m.type == "w" and m.ref in self.polygons for m in obj.members),
                        f"Check building relation r{obj.id}")
        nodes = {n for w in ROADS for n in self.refs[w]}
        self.scan_context(pbf, BUILDINGS, nodes, check_surroundings=True,
                          expected_connections={(WALK, 6545724551)})
        for a, b in combinations([*BUILDINGS, *NEIGHBOURS], 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Overlapping outlines w{a} and w{b}")
        for w, count in NEIGHBOURS.items():
            t = self.ways[w]["tags"]
            require(t.get("building:levels") == str(count) and t.get("building") ==
                    ("hospital" if w == NORTH else "yes"), f"Check neighbour w{w}")

    def buildings(self):
        rows = {}
        for w, (title, high, levels, low, lower) in BUILDINGS.items():
            tags = self.ways[w]["tags"]
            require(tags.get("name") == title and tags.get("building") == USAGE[w] and
                    tags.get("building:levels") == str(levels), f"Check w{w} identity and total")
            require(tags.get("roof:shape") == ("flat" if w == MATERNITY else None), f"Check roof w{w}")
            require(tags.get("building:min_level") == ("2" if w == LINK else None), f"Check base w{w}")
            parts = [high, low] if high else []
            require(sorted(self.matches[w]) == sorted(parts), f"Check part owners at w{w}")
            for k in [w, *parts]:
                t = self.ways[k]["tags"]
                require(not {*HEIGHT_TAGS, "roof:levels", "roof:height", "entrance"} & t.keys(),
                        f"Check height, roof and access w{k}")
                require(all("entrance" not in self.nodes[n]["tags"] for n in self.refs[k]),
                        f"Check entrance at w{k}")
            if parts:
                for k, count in ((high, levels), (low, lower)):
                    t = self.ways[k]["tags"]
                    require(t.get("building:part") == "yes" and t.get("building:levels") == str(count)
                            and "building:min_level" not in t, f"Check w{k} part levels")
                a, b = self.polygons[high], self.polygons[low]
                require(a.intersection(b).area == 0 and a.union(b).equals(self.polygons[w]),
                        f"Check complete level partition w{w}")
            rows[way(w)] = {
                "name": title, "levels": levels, "area_m2": round(self.polygons[w].area, 4),
                "parts_m2": {way(k): round(self.polygons[k].area, 4) for k in parts},
                **self.outline_access(w),
            }
        return rows

    def shared_edge(self, a, b):
        common = sorted(set(self.refs[a]).intersection(self.refs[b]))
        require(len(common) == 2, f"Check nodes w{a} and w{b}")
        edge = self.polygons[a].intersection(self.polygons[b])
        require(edge.equals(LineString([self.points[n] for n in common])), f"Check edge w{a} to w{b}")
        return {"from": way(a), "to": way(b), "nodes": [ref("node", n) for n in common],
                "length_m": round(edge.length, 4)}

    def link(self):
        require(self.ways[LINK]["tags"].get("layer") == "1", "Check bridge layer")
        contacts = [self.shared_edge(LINK, k) for k in (CHILDREN, NORTH)]
        require(contacts[0]["nodes"] == self.shared_edge(LINK, BUILDINGS[CHILDREN][1])["nodes"],
                "Expected elevated link only on the five-level part")
        bridge = self.polygons[LINK]
        require(bridge.disjoint(self.polygons[BUILDINGS[CHILDREN][3]]), "Check low wing")
        under = {}
        for w in ROADS:
            line = LineString([self.points[n] for n in self.refs[w]])
            if bridge.intersects(line):
                require(not set(self.refs[w]).intersection(self.refs[LINK]), "Link touches street nodes")
                under[way(w)] = round(bridge.intersection(line).length, 4)
        require(under.keys() == {way(265035155)}, "Check street under link")
        return {"id": way(LINK), "contacts": contacts, "street_axis_inside_m": under,
                "minimum_level": 2, "total_levels": 4}

    def streets(self):
        fields = ("highway", "name", "oneway", "surface", "lanes", "service", "covered")
        for w, expected in ROADS.items():
            tags = self.ways[w]["tags"]
            require(tuple(tags.get(k) for k in fields) == expected, f"Check w{w} road tags")
        joins = {n: sorted(v) for n, v in self.highway_owners.items() if len(v) > 1}
        require(joins == JOINS, "Check street connections across the extract")
        require(self.connecting_ways.keys() == set().union(*joins.values()) - ROADS.keys(),
                "Check adjoining ways")
        marked = {n: self.nodes[n]["tags"] for n in self.highway_owners if self.nodes[n]["tags"]}
        require(marked == NODE_TAGS, "Check access and controls")
        require(self.refs[WALK][0] == 6545724551 and self.refs[WALK][-1] == 14431580631,
                "Check both ends of covered walk")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [way(k) for k in sorted(self.highway_owners[n])]}
                for n in sorted(joins.keys() | marked.keys() | {6545724551})}

    def report(self):
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 44,
            "tile": "-1_0", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Closed parts with positive area overlap. Level totals include lower floors.",
                "link": "A separate building above the street. Its two tagged levels of clearance are not metres.",
                "access": "A footway endpoint on the outline does not establish an entrance or public access.",
            },
            "buildings": self.buildings(), "link": self.link(),
            "hotel_contacts": [self.shared_edge(HOTEL, w) for w in NEIGHBOURS if w != NORTH],
            "street_nodes": self.streets(),
            "connecting_ways": {way(w): self.connecting_ways[w] for w in sorted(self.connecting_ways)},
            "ways": {way(w): self.way_report(w) for w in sorted(self.selected)},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Calles 33 and 34 audit")
