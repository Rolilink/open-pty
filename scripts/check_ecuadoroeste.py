"""Measure the Avenida Ecuador block west of México, tree positions and shared edges."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

import osmium
from shapely import LineString, Point, box

from calidonia_block import (CALIDONIA, ROOT, CalidoniaBlock, check_pause,
                             check_report, ref, require, rounded_point, source_record)


REPORT = ROOT / "models/skyline/ecuadoroeste-audit.json"
DUNAS, CANCUN, MEXICO = 1572284577, 1572284578, 1572284583
TREES = range(6545724536, 6545724551)
BUILDINGS = {
    DUNAS: ("Residencial Las Dunas", None, 5, None, None),
    CANCUN: ("Residencial Turístico Cancún", None, 3, None, None),
    MEXICO: ("Residencial México", None, 5, None, None),
}
ROADS = {
    28878225: ("residential", "Calle 33", "yes", "asphalt", None, None, None),
    265035155: ("residential", "Calle 34 Este", "yes", "asphalt", None, None, None),
    380227014: ("residential", "Avenida Ecuador", "yes", "asphalt", "1", None, None),
    380231546: ("residential", "Avenida México", "yes", None, None, None, None),
    384052614: ("residential", "Avenida México", "yes", "asphalt", "2", None, None),
    384060298: ("residential", "Avenida Ecuador", "yes", "asphalt", "1", None, None),
    1246878770: ("service", None, None, None, None, "parking_aisle", None),
    1246878772: ("service", None, None, None, None, None, None),
    702928750: ("tertiary", "Avenida Justo Arosemena", "yes", "concrete", "4", None, None),
    1586454196: ("service", None, None, None, None, "driveway", None),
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
    956345230: [380231546, 387003176],
    956345248: [28878268, 380231546],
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
    11357405026: [380231546, 1224676423],
    11435962740: [384060298, 619834153],
    11591834830: [1246878770, 1246878771],
    11591834839: [1246878770, 1246878771],
    11591834846: [380227014, 1246878771],
    11591834848: [380227014, 1246878772],
    12122821697: [702928750, 1309108789],
    12122850412: [702928750, 1309108792],
    14316687992: [28878225, 1571457444],
    14316751828: [28878225, 1571457453],
    14323906530: [384060298, 1572293115],
    14430843870: [384060298, 1586454196],
    14431580626: [265035155, 1586604056],
    14431580640: [265035155, 1586604062],
    14431580642: [265035155, 1586604063],
}
NODE_TAGS = {
    317441505: {"highway": "traffic_signals", "traffic_signals": "signal"},
    317442463: {"highway": "traffic_signals", "traffic_signals": "signal"},
    3835739959: {"access": "private"},
    3835739960: {"access": "private"},
    3873491142: {"highway": "traffic_signals", "traffic_signals": "signal"},
    14430784764: {"barrier": "gate", "access": "permissive"},
}


def way(n):
    return ref("way", n)


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        super().__init__(pbf, BUILDINGS, ROADS, tile=box(-2000, 0, 0, 2000),
                         way_tags=("addr:street", "amenity", "roof:shape", "roof:levels",
                                   "roof:height", "layer", "covered", "access"),
                         node_tags=("natural", "genus", "species", "height", "circumference", "leaf_type",
                                    "barrier", "access", "traffic_signals", "crossing"),
                         extra_nodes=TREES)
        check_pause()
        for obj in osmium.FileProcessor(pbf, osmium.osm.RELATION):
            if obj.tags.get("type") in ("building", "multipolygon"):
                require(not any(m.type == "w" and m.ref in self.polygons for m in obj.members),
                        f"Check building relation r{obj.id}")
        nodes = {n for w in ROADS for n in self.refs[w]}
        self.scan_context(pbf, BUILDINGS, nodes | set(TREES), check_surroundings=True)
        for a, b in combinations(BUILDINGS, 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Overlapping outlines w{a} and w{b}")

    def buildings(self):
        rows = {}
        for w, (title, _, levels, _, _) in BUILDINGS.items():
            tags = self.ways[w]["tags"]
            require(tags == {"name": title, "building": "yes", "building:levels": str(levels)},
                    f"Check w{w} identity, levels and other evidence")
            require(not self.matches[w], f"Check building parts w{w}")
            require(all("entrance" not in self.nodes[n]["tags"] for n in self.refs[w]),
                    f"Check entrance at w{w}")
            rows[way(w)] = {
                "name": title, "levels": levels, "area_m2": round(self.polygons[w].area, 4),
                "parts_m2": {},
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

    def contacts(self):
        joint = self.shared_edge(DUNAS, CANCUN)
        corner = self.polygons[DUNAS].intersection(self.polygons[MEXICO])
        n = 14323841448
        require(corner.equals(Point(self.points[n])) and
                set(self.refs[DUNAS]).intersection(self.refs[MEXICO]) == {n}, "Check shared corner")
        gap = self.polygons[CANCUN].distance(self.polygons[MEXICO])
        require(gap > 3, "Check gap between Cancún and México")
        return {"shared_edge": joint, "dunas_mexico_point": ref("node", n),
                "cancun_mexico_gap_m": round(gap, 4)}

    def trees(self):
        rows = {}
        for n in TREES:
            p = Point(self.points[n])
            require(self.nodes[n]["tags"] == {"natural": "tree"} and not self.highway_owners[n],
                    f"Check tree n{n} attributes and ownership")
            distance, w = min((p.distance(LineString([self.points[k] for k in self.refs[w]])), w)
                              for w in ROADS)
            rows[ref("node", n)] = {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                    "nearest_audited_axis": way(w), "axis_distance_m": round(distance, 4)}
        return rows

    def streets(self):
        fields = ("highway", "name", "oneway", "surface", "lanes", "service", "covered")
        for w, expected in ROADS.items():
            tags = self.ways[w]["tags"]
            require(tuple(tags.get(k) for k in fields) == expected and "width" not in tags,
                    f"Check w{w} road tags")
        joins = {n: sorted(v) for n, v in self.highway_owners.items() if len(v) > 1}
        require(joins == JOINS, "Check street connections across the extract")
        require(self.connecting_ways.keys() == set().union(*joins.values()) - ROADS.keys(),
                "Check adjoining ways")
        marked = {n: self.nodes[n]["tags"] for n in self.highway_owners if n not in TREES and self.nodes[n]["tags"]}
        require(marked == NODE_TAGS, "Check access and controls")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [way(k) for k in sorted(self.highway_owners[n])]}
                for n in sorted(joins.keys() | marked.keys())}

    def report(self):
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 45,
            "tile": "-1_0", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Check complete rings, closed overlapping parts and shared nodes.",
                "trees": "Axis distances use ten selected streets only. The checked tags give no road width, "
                         "tree height or trunk circumference.",
                "access": "No entrance inferred from the proximity of a street or driveway.",
            },
            "buildings": self.buildings(), "contacts": self.contacts(), "trees": self.trees(),
            "street_nodes": self.streets(),
            "connecting_ways": {way(w): self.connecting_ways[w] for w in sorted(self.connecting_ways)},
            "ways": {way(w): self.way_report(w) for w in sorted(self.selected)},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Avenida Ecuador west audit")
