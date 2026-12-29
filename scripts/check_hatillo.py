"""Verify P.H. Hatillo and two neighbours in Calidonia (C1, #18)."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations

import osmium
from shapely import Point, Polygon

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock,
                             check_pause, check_report, evidence, ref, require,
                             rounded_point, source_record)


REPORT = ROOT / "models/skyline/hatillo-audit.json"
HALL, BASE, SHAFT = 17955847, 21692022, 1309144094
PERIMETER, PLINTH, COURT = 108314794, 1568890541, 1309108773
FACULTY, HOTEL = 385872851, 1570975111
RINGS = (PERIMETER, PLINTH, COURT, SHAFT, FACULTY, HOTEL)
RELATIONS = {HALL: PERIMETER, BASE: PLINTH}
POINTS = {14403879932: ("townhall", "Alcaldía de la Ciudad de Panamá"),
          14431104301: ("theatre", "Teatro Municipal Gladys Vidal")}
STREETS = {
    386987699: ("Calle 36", None),
    380228814: ("Calle 36", None),
    589716807: ("Calle 35", None),
    265035144: ("Avenida Justo Arosemena", "4"),
    619834153: ("Avenida Cuba", "3"),
}
ROADS = STREETS | {1309108770: None}
JOINS = {
    317440934: [589716804, 619834153],
    317441102: [28878128, 265035144, 386989162],
    317441105: [28878053, 28878128, 28878129, 619834153],
    317441222: [28878318, 265035144, 380227015],
    317441228: [380227015, 619834153],
    317441291: [380228813, 380228814, 619834151],
    317441292: [380228814, 386987699, 619834153],
    317441450: [265035144, 589716807, 1257609971],
    317441505: [265035144, 265035155, 589716804, 702928750],
    317441660: [28878221, 619834153],
    317441795: [380227013, 619834153],
    317441802: [380227012, 619834153, 1587007435],
    317441984: [73158878, 619834153],
    633417482: [223218418, 619834153],
    1902485295: [179816301, 619834153],
    3903298865: [28878157, 265035144, 386987699],
    5631428552: [589716807, 619834153, 1183745223],
    8191835355: [619834153, 1328469430],
    11435962740: [384060298, 619834153],
    12122821639: [589716807, 1309108770],
    12122821684: [380228814, 1309108784],
    12242458361: [619834153, 1323022997],
    12242458363: [619834153, 1323022998],
    12290884266: [380228814, 1328469434],
    12290884272: [380228814, 1328469435],
    12290884293: [619834153, 1328469445],
    14325302611: [619834153, 1572437964],
    14325601028: [386987699, 1572476409],
    14411107987: [265035144, 1583849125],
    14411107988: [265035144, 1583849125],
}
SIGNALS = [317441291, 317441292, 317441505, 317441660, 317441802, 3903298865]
GATE = 14290807181


def relation_records(pbf):
    """Check all building relations that use any of the six selected rings."""
    result = {}
    check_pause()
    for obj in osmium.FileProcessor(pbf, osmium.osm.RELATION):
        if obj.id not in RELATIONS:
            if "building" in obj.tags or "building:part" in obj.tags:
                require(not any(m.type == "w" and m.ref in RINGS for m in obj.members),
                        f"Unreviewed building relation r{obj.id}")
            continue
        members = [[ref(m.type, m.ref), m.role] for m in obj.members]
        tags = ("type", "name", "alt_name", "building", "building:part", "building:levels",
                "building:min_level", "entrance", "addr:street", "start_date", *HEIGHT_TAGS)
        record = evidence("relation", obj, tags)
        require(record["tags"]["type"] == "multipolygon" and
                members == [[ref("way", RELATIONS[obj.id]), "outer"], [ref("way", COURT), "inner"]],
                f"Review courtyard and perimeter on r{obj.id}")
        result[obj.id] = {**record, "members": members}
    require(result.keys() == RELATIONS.keys(), "Missing municipal relation")
    return result


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        self.groups = relation_records(pbf)
        rings = {ident: (None,) * 5 for ident in RINGS}
        super().__init__(pbf, rings, ROADS, extra_nodes=POINTS,
                         way_tags=("addr:street", "tourism"),
                         node_tags=("traffic_signals", "barrier", "crossing", "amenity", "name"))
        self.scan_context(pbf, (PERIMETER, FACULTY, HOTEL),
                          {n for w in ROADS for n in self.refs[w]}, check_surroundings=True)

    def buildings(self):
        for ident in RINGS:
            access = self.outline_access(ident)
            require(not any(access.values()) and "entrance" not in self.ways[ident]["tags"],
                    f"Check access on w{ident}")
        for row in [*self.groups.values(), *(self.ways[w] for w in RINGS)]:
            require(not row["tags"].keys() & set(HEIGHT_TAGS), "Height evidence changed")
        require(self.matches == {PERIMETER: [SHAFT], FACULTY: [], HOTEL: []},
                "Review building parts intersecting these three outlines")
        for a, b in combinations([PERIMETER, FACULTY, HOTEL], 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Overlapping plots w{a} and w{b}")

        tower = self.polygons[SHAFT]
        court = self.polygons[COURT]
        shells = {}
        for ident, way in RELATIONS.items():
            ring = self.polygons[way]
            require(ring.contains_properly(court), "Courtyard touches the exterior")
            shape = Polygon(ring.exterior, [court.exterior])
            require(shape.is_valid and shape.contains_properly(tower), f"Check shaft in r{ident}")
            shells[ident] = shape
        require(shells[HALL].equals(shells[BASE]), "The two podium outlines differ")
        tags = self.groups[HALL]["tags"]
        require(tags.get("name") == "P.H. Hatillo" and tags.get("building") == "civic"
                and tags.get("alt_name") == "Edificio Hatillo" and tags.get("building:levels") == "12",
                "Unexpected municipal building tags")
        for record, levels in ((self.groups[BASE], "4"), (self.ways[SHAFT], "12")):
            t = record["tags"]
            require(t.get("building:part") == "yes" and t.get("building:levels") == levels,
                    "Unexpected tower or base tags")

        civic = {}
        for node, (kind, name) in POINTS.items():
            t = self.nodes[node]["tags"]
            point = Point(self.points[node])
            require(t.get("name") == name and t.get("amenity") == kind, f"Review n{node}")
            require(shells[HALL].contains(point) and tower.contains(point) == (kind == "townhall"),
                    f"Check point in plan n{node}")
            civic[ref("node", node)] = {**self.nodes[node], "xz_m": rounded_point(point.coords[0]),
                                        "inside_upper_plan": tower.contains(point)}
        rows = [{
            "outline": ref("relation", HALL), "area_m2": round(shells[HALL].area, 4),
            "outer": ref("way", PERIMETER), "inner": ref("way", COURT),
            "courtyard_m2": round(court.area, 4), "upper_to_courtyard_m": round(tower.distance(court), 4),
            "upper": ref("way", SHAFT), "upper_m2": round(tower.area, 4),
            "base": ref("relation", BASE), "same_perimeter_and_court": True,
            "levels": 12, "base_levels": 4, "points": civic,
        }]
        for ident, name, levels in ((FACULTY, "Facultad de Ciencias de la Salud Dr. William C. Gorgas", 5),
                                    (HOTEL, "Hotel Latino", 6)):
            t = self.ways[ident]["tags"]
            require(t.get("name") == name and t.get("building:levels") == str(levels),
                    f"Check w{ident} tags")
            rows.append({"outline": ref("way", ident), "area_m2": round(self.polygons[ident].area, 4),
                         "levels": levels, "layout": "single outline"})
        return rows

    def streets(self):
        for way, (name, lanes) in STREETS.items():
            t = self.ways[way]["tags"]
            require(tuple(t.get(k) for k in ("name", "lanes", "surface", "oneway"))
                    == (name, lanes, "asphalt", "yes"), f"Check w{way} surface, lanes or direction")
        require(self.ways[1309108770]["tags"].get("service") == "parking_aisle",
                "Check parking aisle off Calle 35")
        joins = {n: sorted(ways) for n, ways in self.highway_owners.items() if len(ways) > 1}
        require(joins == JOINS, "Check junctions against the entire extract")
        adjacent = set().union(*joins.values()) - ROADS.keys()
        require(self.connecting_ways.keys() == adjacent, "Missing connecting roads")
        controls = {}
        for node in self.highway_owners:
            tags = self.nodes[node]["tags"]
            if any(k in tags for k in ("highway", "traffic_signals", "barrier", "crossing")):
                controls[node] = tags.get("highway", tags.get("barrier"))
        require(controls == {**dict.fromkeys(SIGNALS, "traffic_signals"), GATE: "gate",
                             12242458361: "crossing", 12242458363: "crossing"},
                f"Review road controls {controls}")
        require(self.highway_owners[GATE] == {1309108770}, "Check gate position")
        return {ref("node", n): {**self.nodes[n], "xz_m": rounded_point(self.points[n]),
                                  "ways": [ref("way", w) for w in sorted(self.highway_owners[n])]}
                for n in sorted(joins.keys() | {GATE})}

    def report(self):
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 39,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "method": {
                "projection": "WGS84 to local metres. X=(lon+79.52)*109967 and Z=(8.97-lat)*110601.",
                "parts": "Closed building and part ways plus building relations sharing the selected rings.",
                "levels": "Mapped total levels include the base. No metric height on the selected records.",
                "access": "No tagged entrance on any ring or highway node shared with the three outer outlines.",
                "voids": "OSM defines the courtyard. The upper opening is a separate visual interpretation.",
                "roads": "Full shared-node topology on six ways. Only the two Calle 36 corners get signal models.",
            },
            "buildings": self.buildings(), "street_nodes": self.streets(),
            "connecting_ways": {ref("way", w): self.connecting_ways[w] for w in sorted(self.connecting_ways)},
            "relations": {ref("relation", r): row for r, row in self.groups.items()},
            "ways": {ref("way", w): self.way_report(w) for w in sorted(set(RINGS) | ROADS.keys())},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Hatillo audit")
