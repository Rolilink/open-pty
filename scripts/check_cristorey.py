"""Recheck Cristo Rey and three neighbours against the dated Panama PBF."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

import osmium
from shapely import LineString, union_all

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock,
                             check_pause, check_report, ref, require,
                             rounded_point, source_record)


REPORT = ROOT / "models/skyline/cristorey-audit.json"
CHURCH, SCHOOL, LAB, CORNER = 385872844, 385872850, 385871401, 385871402
# Actual tags, including omissions. The descriptive name on the corner
# model is not a name in the database. The church has no overall count.
BUILDINGS = {
    CHURCH: ("Iglesia Cristo Rey", None, {1572458634: 3, 1572458635: 3, 1572458636: None}),
    SCHOOL: ("Escuela Latinoamericana", 2, {}),
    LAB: ("Laboratorio Central de Referencia en Salud Pública", 3, {}),
    CORNER: (None, 2, {1572458637: 1, 1572458638: 2}),
}
RINGS = [*BUILDINGS, *(part for _, _, parts in BUILDINGS.values() for part in parts)]
# (name, surface, one-way, lanes, service)
ROADS = {
    28878318: ("Calle 37", "asphalt", None, None, None),
    380227015: ("Calle 37", "asphalt", "yes", None, None),
    265035144: ("Avenida Justo Arosemena", "asphalt", "yes", "4", None),
    28878157: ("Calle 36", "concrete", "yes", None, None),
    386987699: ("Calle 36", "asphalt", "yes", None, None),
    146798975: ("Calle Santo Tomás", None, None, None, None),
    1586577180: (None, None, None, None, "driveway"),
    1583850764: (None, None, None, None, "parking_aisle"),
    1583850765: (None, None, None, None, "parking_aisle"),
}
JOINS = {
    317441102: [28878128, 265035144, 386989162],
    317441222: [28878318, 265035144, 380227015],
    317441228: [380227015, 619834153],
    317441229: [380227015, 1427235705],
    317441271: [380227015, 619834151],
    317441292: [380228814, 386987699, 619834153],
    317441450: [265035144, 589716807, 1257609971],
    317441505: [265035144, 265035155, 589716804, 702928750],
    633417486: [28878157, 146798975],
    961165414: [28878318, 146798975],
    1600334085: [146798975, 834009786],
    1600334103: [146798975, 146799000],
    3903298865: [28878157, 265035144, 386987699],
    14325601028: [386987699, 1572476409],
    14411107987: [265035144, 1583849125],
    14411107988: [265035144, 1583849125],
    14411170435: [28878157, 1583850764],
    14411170438: [1583850764, 1583850765],
    14431489534: [380227015, 1586577175],
    14431489540: [380227015, 1586577177],
    14431489551: [380227015, 1586577179],
    14431489556: [380227015, 1586577180],
}
GATES = {14411107976: 146798975, 14411170453: 1583850764, 14431489564: 1586577180}
SIGNALS = {317441292, 317441505, 3903298865}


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
                require(outline.covers(p), f"Part w{ident} outside w{w}")
                measured[way(ident)] = {"area_m2": round(p.area, 4), "levels": count}
            for a, b in combinations(parts, 2):
                require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                        f"Parts w{a} and w{b} overlap")
            uncovered = outline.difference(union_all([self.polygons[i] for i in parts]))
            if w == CHURCH:
                require(700 < uncovered.area < 800, "Only part of the church has mapped parts")
            if w == CORNER:
                require(uncovered.is_empty, "Corner parts must partition the entire building")
            rows.append({"outline": way(w), "area_m2": round(outline.area, 4), "levels": levels,
                         "parts": measured, "area_without_parts_m2": round(uncovered.area, 4)})
        # Report a centreline distance only. Pavement width comes from
        # the viewer and access cannot be inferred from this distance.
        aisle = LineString([self.points[n] for n in self.refs[1583850764]])
        lab = next(row for row in rows if row["outline"] == way(LAB))
        lab["distance_to_w1583850764_axis_m"] = round(self.polygons[LAB].distance(aisle), 4)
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
        for n, owners in self.highway_owners.items():
            tags = self.nodes[n]["tags"]
            require("crossing" not in tags and
                    tags.get("highway") == ("traffic_signals" if n in SIGNALS else None),
                    f"Check control tags at n{n}")
            require(tags.get("barrier") == ("gate" if n in GATES else None),
                    f"Check barrier tags at n{n}")
            if n in GATES:
                require(owners == {GATES[n]}, f"Unexpected street at gate n{n}")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [way(w) for w in sorted(self.highway_owners[n])]}
                for n in sorted(joins.keys() | GATES.keys())}

    def report(self):
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 40,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Closed ways with positive intersection area. Building relations checked by shared ring.",
                "levels": "Null means no count tag. An area without parts is still part of the outline.",
                "access": "No entrance on the nine rings. No highway shares a node with the four outlines.",
                "roads": "Full shared-node topology of nine highway ways. Gate hardware and position of its arm estimated.",
            },
            "buildings": self.buildings(), "street_nodes": self.streets(),
            "connecting_ways": {way(w): self.connecting_ways[w] for w in sorted(self.connecting_ways)},
            "ways": {way(w): self.way_report(w) for w in sorted(self.selected)},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Cristo Rey audit")
