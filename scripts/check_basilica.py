"""Measure Basílica Don Bosco, its entrance and the block on Avenida Central."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

import osmium
from shapely import LineString, Point, box, union_all

from calidonia_block import (CALIDONIA, ROOT, CalidoniaBlock, check_pause,
                             check_report, ref, require, rounded_point, source_record)


REPORT = ROOT / "models/skyline/basilica-audit.json"
CHURCH, PORTICO, TOWER = 255532408, 1490874654, 1490874655
NEXT, FENCE, GATE = 387026452, 1490874662, 13663758891
DOOR, STOP = 13663758892, 3049758951
EXTRA = {GATE, DOOR, STOP}
# Only the selected source attributes. No inferred lane counts or heights.
SITES = {
    255532408: {"name": "Basílica Don Bosco", "building": "church", "amenity": "place_of_worship", "religion": "christian"},
    255532410: {"name": "Edificio Central", "building": "yes", "building:levels": "5", "roof:shape": "flat", "roof:colour": "#3b3d38"},
    255532413: {"name": "Edificio La Granja", "building": "apartments", "building:levels": "5", "roof:shape": "gabled", "roof:colour": "#c96858"},
    698721736: {"name": "Edificio Saloon", "building": "civic", "building:levels": "5", "roof:shape": "flat", "roof:colour": "#e6e2e0"},
}
PARTS = {
    1490874654: {"building:part": "yes", "building:levels": "1"},
    1490874655: {"building:part": "bell_tower", "height": "30", "tower:type": "bell_tower", "tower:construction": "brick", "man_made": "tower"},
    1490874657: {"building:part": "yes", "building:levels": "2", "roof:shape": "skillion", "roof:colour": "#8f9a7c", "roof:direction": "225"},
    1490874658: {"building:part": "yes", "building:levels": "2", "roof:shape": "skillion", "roof:colour": "#8f9a7c", "roof:direction": "45"},
    1490874659: {"building:part": "yes", "building:levels": "3", "roof:shape": "gabled", "roof:colour": "#8f9a7c"},
    1490874660: {"building:part": "yes", "building:levels": "3", "roof:colour": "#8f9a7c"},
    1490874661: {"building:part": "yes", "building:levels": "3", "roof:colour": "#8f9a7c"},
    1583038175: {"building:part": "yes", "building:levels": "3"},
}
ROADS = {
    619834155: {"name": "Avenida Central", "highway": "secondary", "lanes": "3", "oneway": "yes", "surface": "asphalt"},
    28878183: {"name": "Calle Basilica", "highway": "residential", "oneway": "yes", "surface": "asphalt"},
    28878182: {"name": "Calle 34 Este", "highway": "residential", "oneway": "yes", "surface": "asphalt"},
    223218417: {"name": "Calle V", "highway": "residential", "surface": "asphalt"},
    28878196: {"name": "Calle 33 Este", "highway": "residential", "oneway": "yes", "surface": "asphalt"},
    1578815077: {"highway": "service", "service": "driveway"},
    1579118219: {"highway": "service", "service": "driveway"},
    1590523665: {"highway": "service", "service": "parking_aisle"},
    1590523667: {"highway": "service", "service": "parking_aisle"},
    1590523666: {"highway": "service", "service": "parking_aisle"},
    1582915817: {"highway": "service", "service": "driveway"},
}
CONTEXT = {
    1490874662: {"barrier": "fence"},
    1490874656: {"barrier": "wall"},
    1490874665: {"barrier": "wall"},
    1490874664: {"barrier": "wall"},
    696196647: {"amenity": "parking"},
}
JOINS = {
    247116244: [29426452, 223218417, 1361020793],
    317441290: [380228813, 618626188, 619834155, 1427235705],
    317441503: [28878182, 223218417, 619834155],
    317441504: [28878153, 28878182, 702927500],
    317441508: [28878183, 702927500],
    317441511: [28878183, 619834155],
    317441553: [28878196, 619834155],
    317441602: [28878196, 702927500],
    317442587: [223218416, 619827512, 619834155],
    3042300820: [619834155, 1570554155],
    11380850432: [28878196, 1227287760],
    14374516270: [223218417, 1578815077],
    14376217181: [223218417, 1579118219],
    14403614849: [619834155, 1582878860],
    14403918419: [619834155, 1582915817],
    14403918421: [1582915814, 1582915817],
    14458791200: [619834155, 1590523666],
    14458812401: [1590523665, 1590523667],
    14458812406: [1590523666, 1590523667],
}
NODE_TAGS = {
    317441290: {"highway": "traffic_signals", "traffic_signals": "signal"},
    317441503: {"highway": "traffic_signals", "traffic_signals": "signal"},
    3049758951: {"highway": "bus_stop", "name": "Iglesia Don Bosco", "public_transport": "platform", "bus": "yes"},
    14376217180: {"barrier": "gate"},
    14374516269: {"barrier": "gate"},
    13663758891: {"barrier": "gate"},
    13663758892: {"entrance": "main"},
}


def way(n):
    return ref("way", n)


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        # All four outlines are assigned to -1_-1 by the context export.
        # The western end of the church lies across its west tile edge.
        buildings = {w: (tags["name"], None, None, None, None) for w, tags in SITES.items()}
        super().__init__(pbf, buildings, ROADS | CONTEXT, tile=box(-4000, -2000, 0, 0),
                         way_tags=("access", "layer", "roof:shape", "roof:colour", "roof:direction",
                                   "addr:street", "barrier", "amenity", "tower:type",
                                   "tower:construction", "man_made", "religion"),
                         node_tags=("name", "barrier", "access", "crossing", "traffic_signals",
                                    "public_transport", "bus", "wheelchair"),
                         neighbours=[*PARTS, NEXT], extra_nodes=EXTRA)
        check_pause()
        for obj in osmium.FileProcessor(pbf, osmium.osm.RELATION):
            if obj.tags.get("type") in ("building", "multipolygon"):
                require(not any(m.type == "w" and m.ref in self.polygons for m in obj.members),
                        f"Check building relation r{obj.id}")
        nodes = {n for w in ROADS for n in self.refs[w]} | EXTRA
        self.scan_context(pbf, SITES, nodes, check_surroundings=True)
        for w, tags in (SITES | PARTS | ROADS | CONTEXT).items():
            require(self.ways[w]["tags"] == tags, f"Check tags w{w}")
        for a, b in combinations([*SITES, NEXT], 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Overlapping outlines w{a} and w{b}")
        for a, b in combinations(PARTS, 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Part overlap w{a} and w{b}")
        require(union_all([self.polygons[w] for w in PARTS]).equals(self.polygons[CHURCH]),
                "Check the complete church partition")

    def buildings(self):
        rows = {}
        tiles = {"-2_-1": box(-4000, -2000, -2000, 0), "-1_-1": box(-2000, -2000, 0, 0)}
        for w, tags in SITES.items():
            parts = PARTS if w == CHURCH else {}
            require(sorted(self.matches[w]) == sorted(parts), f"Check parts on w{w}")
            area = self.polygons[w]
            by_tile = {k: round(area.intersection(t).area, 4) for k, t in tiles.items()
                       if area.intersection(t).area > 0}
            require(len(by_tile) == (2 if w == CHURCH else 1), f"Check tiles for w{w}")
            access = self.outline_access(w)
            require(set(access["entrance_tags_on_outline"]) ==
                    ({ref("node", DOOR)} if w == CHURCH else set()), "Check building entrances")
            rows[way(w)] = {
                "name": tags["name"], "levels": int(tags["building:levels"]) if w != CHURCH else None,
                "area_m2": round(area.area, 4), "area_by_tile_m2": by_tile,
                "parts_m2": {way(k): round(self.polygons[k].area, 4) for k in parts},
                **access,
            }
        return rows

    def shared_edge(self, a, b):
        common = sorted(set(self.refs[a]).intersection(self.refs[b]))
        require(len(common) == 2, f"Check nodes w{a} and w{b}")
        edge = self.polygons[a].intersection(self.polygons[b])
        require(edge.equals(LineString([self.points[n] for n in common])), f"Check edge w{a} to w{b}")
        return {"from": way(a), "to": way(b), "nodes": [ref("node", n) for n in common],
                "length_m": round(edge.length, 4)}

    def approach(self):
        require(DOOR in self.refs[PORTICO] and GATE in self.refs[FENCE], "Check gate and door owners")
        require(all(not self.highway_owners[n] for n in EXTRA), "Check for highway connections")
        side = self.shared_edge(TOWER, NEXT)
        require(self.shared_edge(CHURCH, NEXT) == {**side, "from": way(CHURCH)},
                "Check tower contact with neighbour")
        line = LineString([self.points[n] for n in self.refs[619834155]])
        return {
            "tower_neighbour": side,
            "door_to_gate_m": round(Point(self.points[DOOR]).distance(Point(self.points[GATE])), 4),
            "stop_to_avenida_axis_m": round(line.distance(Point(self.points[STOP])), 4),
            "fence_length_m": round(LineString([self.points[n] for n in self.refs[FENCE]]).length, 4),
        }

    def streets(self):
        joins = {n: sorted(v) for n, v in self.highway_owners.items() if len(v) > 1}
        require(joins == JOINS, "Check street connections across the extract")
        require(self.connecting_ways.keys() == set().union(*joins.values()) - ROADS.keys(),
                "Check adjoining ways")
        marked = {n: self.nodes[n]["tags"] for n in self.highway_owners if self.nodes[n]["tags"]}
        require(marked == NODE_TAGS, "Check access and controls")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [way(k) for k in sorted(self.highway_owners[n])]}
                for n in sorted(joins.keys() | marked.keys())}

    def report(self):
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 46,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Closed part ways with positive-area intersection. Heights in metres differ from levels.",
                "access": "Point spacing does not establish a path, accessibility or access rights.",
                "coverage": "The tile field identifies the display owner. Areas in both tiles are recorded.",
            },
            "buildings": self.buildings(), "approach": self.approach(),
            "street_nodes": self.streets(),
            "connecting_ways": {way(w): self.connecting_ways[w] for w in sorted(self.connecting_ways)},
            "ways": {way(w): self.way_report(w) for w in sorted(self.selected)},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Basílica Don Bosco audit")
