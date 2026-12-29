"""Recheck the three Calidonia medical buildings, transport stops and adjoining roads."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

import osmium
from shapely import LineString, Point

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock,
                             check_pause, check_report, evidence, ref, require,
                             rounded_point, source_record)


REPORT = ROOT / "models/skyline/hospital-audit.json"
CLINIC, CENTRE, OUTER, NATIONAL = 611285973, 1569293686, 385872848, 18042490
# Footprint way -> (name, total levels, part, levels on that part).
BUILDINGS = {
    CLINIC: ("Clínica Bella Vista", 5, 1568120388, 2),
    CENTRE: ("Centro Médico Integral de Alta Especialidad", 11, 1569293685, 1),
    OUTER: ("Hospital Nacional", 4, 1569293684, 4),
}
RINGS = [*BUILDINGS, *(v[2] for v in BUILDINGS.values())]
ROADS = {
    28878053: ("Avenida Cuba", "asphalt", "yes", "4", None),
    28878128: ("Calle 38", "asphalt", "yes", None, None),
    28878129: ("Calle 38", "asphalt", "yes", None, None),
    28878137: ("Calle 39 Este", "asphalt", "yes", None, None),
    619834152: ("Avenida Perú", "asphalt", "yes", "3", None),
    619834153: ("Avenida Cuba", "asphalt", "yes", "3", None),
    265035144: ("Avenida Justo Arosemena", "asphalt", "yes", "4", None),
    386989162: ("Avenida Justo Arosemena", "concrete", "yes", "4", None),
    1315432485: (None, None, None, None, "parking_aisle"),
    1315432490: (None, None, "yes", None, "parking_aisle"),
    1581295577: (None, None, "yes", None, "driveway"),
}
JOINS = {
    317440934: [589716804, 619834153],
    317440935: [28878053, 860209443],
    317440938: [28878447, 28878456, 386989162],
    317440987: [28878053, 28878111],
    317441010: [28878111, 386989162],
    317441098: [28878128, 860209444],
    317441101: [28878128, 561329247],
    317441102: [28878128, 265035144, 386989162],
    317441104: [28878129, 619834151, 619834152],
    317441105: [28878053, 28878128, 28878129, 619834153],
    317441107: [28878053, 28878137],
    317441114: [28878137, 386989162],
    317441115: [28878137, 386567272, 561329246, 561329247],
    317441196: [28878137, 619834152],
    317441216: [28878113, 28878137],
    317441217: [28878113, 28878128],
    317441222: [28878318, 265035144, 380227015],
    317441228: [380227015, 619834153],
    317441292: [380228814, 386987699, 619834153],
    317441450: [265035144, 589716807, 1257609971],
    317441505: [265035144, 265035155, 589716804, 702928750],
    317441660: [28878221, 619834153],
    317441795: [380227013, 619834153],
    317441802: [380227012, 619834153, 1587007435],
    317441984: [73158878, 619834153],
    317443963: [28878053, 28878456],
    317444625: [383633280, 387000970, 619834152],
    633417482: [223218418, 619834153],
    1902485295: [179816301, 619834153],
    3903298865: [28878157, 265035144, 386987699],
    4993058164: [386989162, 1413152632],
    5631428552: [589716807, 619834153, 1183745223],
    8191835355: [619834153, 1328469430],
    11435962740: [384060298, 619834153],
    12175784131: [28878137, 1315432485],
    12175784132: [1315432485, 1315432486],
    12175784137: [1315432485, 1315432487],
    12175784140: [1315432485, 1315432488],
    12175784146: [28878128, 1315432490],
    12175784149: [28878128, 1315432490],
    12242458361: [619834153, 1323022997],
    12242458363: [619834153, 1323022998],
    12242533599: [28878053, 1323034165],
    12290884293: [619834153, 1328469445],
    14282121371: [619834152, 1568120363],
    14282189615: [28878137, 1568120377],
    14282189618: [28878137, 1568120378],
    14325302611: [619834153, 1572437964],
    14391581531: [28878129, 1581295571],
    14391581537: [28878053, 1581295577],
    14391581544: [28878053, 1581295577],
    14391581557: [619834152, 1581295583],
    14411107987: [265035144, 1583849125],
    14411107988: [265035144, 1583849125],
    14421668525: [28878129, 1585134503],
    14421668529: [28878129, 1585134504],
}
SIGNALS = {317441107, 317441114, 317441115, 317441292, 317441505, 317441660,
           317441802, 3903298865}
CROSSINGS = {12242458361, 12242458363}
STOPS = {
    3578426437: ("Metro Santo Tomas", "platform", "yes", 386989162),
    3578426438: ("Bella Vista I", None, None, 619834152),
}
VERTICAL = (*HEIGHT_TAGS, "building:min_level", "roof:shape", "roof:levels", "roof:height")


def way(ident):
    return ref("way", ident)


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        rings = {w: (None,) * 5 for w in RINGS}
        super().__init__(pbf, rings, ROADS, extra_nodes=STOPS,
                         way_tags=("addr:street", "roof:shape", "roof:levels", "roof:height", "access"),
                         node_tags=("name", "barrier", "traffic_signals", "crossing",
                                    "access", "public_transport", "bus"))
        check_pause()
        self.hospital = None
        for obj in osmium.FileProcessor(pbf, osmium.osm.RELATION):
            if obj.id == NATIONAL:
                members = [(m.type, m.ref, m.role) for m in obj.members]
                require(obj.tags.get("type") == "multipolygon" and members == [("w", OUTER, "outer")],
                        "Check all members of Hospital Nacional")
                self.hospital = evidence("relation", obj, ("type", "name", "building", "building:levels",
                                                           "addr:street", "entrance", *VERTICAL))
                self.hospital["members"] = [[way(OUTER), "outer"]]
            elif (obj.tags.get("type") == "building" or "building" in obj.tags or "building:part" in obj.tags):
                require(not any((m.type == "w" and m.ref in rings) or
                                (m.type == "r" and m.ref == NATIONAL) for m in obj.members),
                        f"Check additional building relation r{obj.id}")
        require(self.hospital and not self.ways[OUTER]["tags"], "Check relation and outer tags")
        self.scan_context(pbf, BUILDINGS, {n for w in ROADS for n in self.refs[w]} | STOPS.keys(),
                          check_surroundings=True)

    def buildings(self):
        for w in RINGS:
            require(not set(VERTICAL) & self.ways[w]["tags"].keys(),
                    f"Check heights, roof or offsets on w{w}")
            require(not any(self.outline_access(w).values()) and "entrance" not in self.ways[w]["tags"],
                    f"Check access on w{w}")
        require(not set((*VERTICAL, "entrance")) & self.hospital["tags"].keys(),
                "Check hospital height or access")
        for a, b in combinations(BUILDINGS, 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Overlapping footprints w{a} and w{b}")
        rows = []
        for w, (name, levels, part, count) in BUILDINGS.items():
            tags = (self.hospital if w == OUTER else self.ways[w])["tags"]
            require((tags.get("name"), tags.get("building"), tags.get("building:levels")) ==
                    (name, "hospital", str(levels)), f"Check identity or level count at w{w}")
            require(self.matches[w] == [part], f"Check part membership at w{w}")
            t = self.ways[part]["tags"]
            require(t.get("building:part") == "yes" and t.get("building:levels") == str(count),
                    f"Check part w{part}")
            shape, low = self.polygons[w], self.polygons[part]
            require(shape.covers(low), f"Part extends outside w{w}")
            other = shape.difference(low)
            if w == OUTER:
                require(shape.equals(low) and set(self.refs[w]) == set(self.refs[part]),
                        "Expected hospital part and outer to coincide")
            else:
                require(other.geom_type == "Polygon" and not other.interiors and other.area > 0,
                        f"Check the remaining footprint of w{w}")
            rows.append({
                "building": ref("relation", NATIONAL) if w == OUTER else way(w),
                "outline": way(w), "area_m2": round(shape.area, 4), "levels": levels,
                "part": way(part), "part_area_m2": round(low.area, 4), "part_levels": count,
                "unassigned_area_m2": round(other.area, 4),
            })
        boundary = self.polygons[CENTRE].intersection(self.polygons[OUTER])
        shared = sorted(set(self.refs[CENTRE]) & set(self.refs[OUTER]))
        require(boundary.geom_type == "LineString" and len(boundary.coords) == 2 and
                set(boundary.coords) == {self.points[n] for n in shared} and
                self.polygons[BUILDINGS[CENTRE][2]].covers(boundary), "Check common edge")
        rows[1]["common_edge"] = {"with": ref("relation", NATIONAL), "length_m": round(boundary.length, 4),
                                  "nodes": [ref("node", n) for n in shared]}
        return rows

    def streets(self):
        for w, fields in ROADS.items():
            tags = self.ways[w]["tags"]
            require(tuple(tags.get(k) for k in ("name", "surface", "oneway", "lanes", "service")) ==
                    fields, f"Check w{w} details")
        joins = {n: sorted(ways) for n, ways in self.highway_owners.items() if len(ways) > 1}
        require(joins == JOINS, "Check junctions against the complete extract")
        require(self.connecting_ways.keys() == set().union(*joins.values()) - ROADS.keys(),
                "Check connecting ways")
        require(SIGNALS | CROSSINGS <= joins.keys(), "Check controlled junctions")
        for n, owners in self.highway_owners.items():
            if n in STOPS:
                require(not owners, f"Check new connection to n{n}")
                continue
            tags = self.nodes[n]["tags"]
            control = "traffic_signals" if n in SIGNALS else "crossing" if n in CROSSINGS else None
            require(tags.get("highway") == control and
                    not {"crossing", "barrier", "access"} & tags.keys(), f"Check n{n}")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [way(w) for w in joins[n]]} for n in sorted(joins)}

    def stops(self):
        lines = {w: LineString([self.points[n] for n in self.refs[w]]) for w in ROADS}
        rows = {}
        for n, (name, role, bus, nearest) in STOPS.items():
            tags = self.nodes[n]["tags"]
            require(tuple(tags.get(k) for k in ("highway", "name", "public_transport", "bus")) ==
                    ("bus_stop", name, role, bus), f"Check stop n{n}")
            point = Point(self.points[n])
            dist, ident = min((point.distance(line), w) for w, line in lines.items())
            require(ident == nearest, f"Check nearest selected way for n{n}")
            rows[ref("node", n)] = {
                **self.nodes[n], "xz_m": rounded_point(self.points[n]),
                "nearest_selected_axis": way(ident), "distance_m": round(dist, 4),
            }
        return rows

    def report(self):
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 43,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Positive area in closed part ways, plus building relations using the checked members.",
                "levels": "Totals. Level allocation outside a mapped part is an inference.",
                "access": "No entrance on the six rings. No highway shares a node with the three outlines.",
                "stops": "Standalone nodes. Distances refer to the nearest of the eleven selected axes.",
            },
            "relations": {ref("relation", NATIONAL): self.hospital},
            "buildings": self.buildings(), "street_nodes": self.streets(), "stops": self.stops(),
            "connecting_ways": {way(w): self.connecting_ways[w] for w in sorted(self.connecting_ways)},
            "ways": {way(w): self.way_report(w) for w in sorted(self.selected)},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Hospital Nacional audit")
