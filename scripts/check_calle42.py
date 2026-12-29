"""Recheck Calle 42 (C1 / #18) with .cache/venv/bin/python -B scripts/check_calle42.py."""
# SPDX-License-Identifier: CC0-1.0
from itertools import combinations
from math import isclose

from calidonia_block import (CALIDONIA, HEIGHT_TAGS, ROOT, CalidoniaBlock,
                             check_report, ref, require, rounded_point, source_record)

REPORT = ROOT / "models/skyline/calle42-audit.json"
MARINA, NUOVO, AQUAZUL, WHITE = 146645041, 1319747677, 146802051, 146655142
BUILDINGS = {
    MARINA: ("P.H. Marina Terraces", 1568657979, "30", 1568657980, "7"),
    NUOVO: ("P.H. Nuovo", 1568657968, "34", 1568657969, "9"),
    AQUAZUL: ("P.H. Aquazul", 1568657972, "20", 1568657970, "3"),
}
ROADS = {
    265048833: ("Calle 42", "secondary"),
    380227016: ("Calle Republica De Bolivia", "residential"),
    561329249: ("Avenida 5a Sur", "residential"),
    1568657973: (None, "service"),
    1586573196: (None, "service"),
}
SEAMS = [(AQUAZUL, NUOVO), (MARINA, WHITE)]


class Audit(CalidoniaBlock):
    def __init__(self, pbf):
        super().__init__(pbf, BUILDINGS, ROADS, neighbours=(WHITE,))

    def building_report(self, ident):
        name, upper, upper_levels, base, base_levels = BUILDINGS[ident]
        outline, shaft, lower = (self.polygons[way] for way in (ident, upper, base))
        require(self.ways[ident]["tags"].get("name") == name, f"Unexpected name at w{ident}")
        require("building" in self.ways[ident]["tags"], f"Missing building tag at w{ident}")
        require(self.ways[ident]["tags"].get("building:levels") == upper_levels,
                f"Unexpected outline levels at w{ident}")
        for part, levels in ((upper, upper_levels), (base, base_levels)):
            tags = self.ways[part]["tags"]
            require((tags.get("building:part"), tags.get("building:levels")) == ("yes", levels),
                    f"Unexpected part tags at w{part}")
        require(all(not self.ways[way]["tags"].keys() & set(HEIGHT_TAGS) for way in (ident, upper, base)),
                f"Unexpected explicit height tag at w{ident}")
        require("entrance" not in self.ways[ident]["tags"], f"Unexpected entrance tag at w{ident}")

        union = shaft.union(lower)
        overlap = shaft.intersection(lower).area
        require(outline.covers(shaft) and outline.covers(lower) and union.equals(outline),
                f"Parts do not cover their own envelope at w{ident}")
        if ident == AQUAZUL:
            require(lower.equals(outline) and shaft.area < outline.area
                    and isclose(overlap, shaft.area, rel_tol=1e-12),
                    "Expected whole Aquazul base and contained upper")
        else:
            require(overlap == 0, f"Parts overlap at w{ident}")
        other_overlaps = {
            ref("way", other): shaft.intersection(self.polygons[other]).area
            for other in (*BUILDINGS, WHITE) if other != ident
        }
        require(all(area == 0 for area in other_overlaps.values()), f"Shaft overlaps another envelope at w{upper}")

        return {
            "outline": ref("way", ident),
            "outline_area_m2": round(outline.area, 2),
            "layout": "contained upper and whole base" if ident == AQUAZUL else "parts partition envelope",
            "parts": [
                {"way": ref("way", way), "role": role, "area_m2": round(poly.area, 2),
                 "outline_intersection_area_m2": round(poly.intersection(outline).area, 2),
                 "outside_outline_area_m2": round(poly.difference(outline).area, 2),
                 "covered_by_outline": outline.covers(poly), "equals_outline": poly.equals(outline)}
                for way, role, poly in ((upper, "upper", shaft), (base, "base", lower))
            ],
            "part_intersection_area_m2": round(overlap, 2),
            "parts_union_area_m2": round(union.area, 2),
            "union_outline_intersection_area_m2": round(union.intersection(outline).area, 2),
            "outline_minus_union_area_m2": round(outline.difference(union).area, 2),
            "union_minus_outline_area_m2": round(union.difference(outline).area, 2),
            "outline_coverage_percent": round(100 * union.intersection(outline).area / outline.area, 2),
            "upper_intersection_area_with_other_envelopes_m2": other_overlaps,
            **self.outline_access(ident),
        }

    def seam_report(self, first, second):
        a, b = self.polygons[first], self.polygons[second]
        distance = a.boundary.distance(b.boundary)
        overlap = a.intersection(b).area
        length = a.boundary.intersection(b.boundary).length
        require(distance == 0 and overlap == 0 and length > 0, f"Unexpected boundary seam w{first}/w{second}")
        return {
            "ways": [ref("way", first), ref("way", second)],
            "boundary_distance_m": distance,
            "shared_boundary_length_m": round(length, 2),
            "footprint_intersection_area_m2": overlap,
            "shared_nodes": [ref("node", node) for node in sorted(set(self.refs[first]) & set(self.refs[second]))],
        }

    def report(self):
        buildings = [self.building_report(ident) for ident in BUILDINGS]
        require(all(not row["entrance_tags_on_outline"] and not row["footway_connections"]
                    for row in buildings), "Unexpected outline access evidence")
        require(self.ways[WHITE]["tags"].get("height") == "218", "Unexpected White Tower height tag")
        for ident, (name, highway) in ROADS.items():
            tags = self.ways[ident]["tags"]
            require((tags.get("name"), tags.get("highway")) == (name, highway),
                    f"Unexpected road tags at w{ident}")
        require(self.ways[1568657973]["tags"].get("service") == "parking_aisle", "Expected parking aisle")

        require(self.ways[1586573196]["tags"].get("service") == "parking_aisle", "Expected service junction")
        require(self.ways[265048833]["tags"].get("lanes") == "2", "Expected two lanes on Calle 42")
        require(self.ways[265048833]["tags"].get("oneway") == "yes", "Expected one-way Calle 42")
        for a, b in combinations((*BUILDINGS, WHITE), 2):
            require(self.polygons[a].intersection(self.polygons[b]).area == 0,
                    f"Footprint overlap at w{a} and w{b}")

        expected = {
            (265048833, 380227016): {317441016},
            (265048833, 1586573196): {14431382476},
            (561329249, 1568657973): {317441097},
        }
        junctions, unjoined = [], []
        for first, second in combinations(ROADS, 2):
            shared = set(self.refs[first]) & set(self.refs[second])
            require(shared == expected.get((first, second), set()),
                    f"Unexpected junction topology w{first}/w{second}")
            pair = [ref("way", first), ref("way", second)]
            if shared:
                for node in sorted(shared):
                    junctions.append({"ways": pair, "node": ref("node", node), **self.nodes[node],
                                      "xz_m": rounded_point(self.points[node])})
            else:
                unjoined.append(pair)

        used_nodes = {node for first, second in SEAMS for node in set(self.refs[first]) & set(self.refs[second])}
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "checkpoint": 36,
            "tile": "-1_-1", "calidonia": {"relation": ref("relation", CALIDONIA), **self.relation},
            "source": source_record(),
            "script_license": "CC0 1.0 applies to the original checker only.",
            "script_terms": "https://creativecommons.org/publicdomain/zero/1.0/",
            "method": {
                "projection": "WGS84 to local project metres: X=(lon+79.52)*109967, Z=(8.97-lat)*110601.",
                "measurements": "Planar estimates from full PBF geometry, without clipping or simplification. Round after checks.",
                "heights": "OSM level counts are raw tags. No inferred metre heights or storey sums.",
                "missing_height_tags": list(HEIGHT_TAGS),
                "height_scope": "The height tags listed above are absent on all three outlines and six parts. White Tower records height=218.",
                "junctions": "Connections require shared OSM node IDs among the five listed ways. Road geometry is centerline only. No assumed widths.",
                "access": "No entrance tags on the three outlines or their nodes and no highway=footway ways sharing outline nodes in this extract. Access remains unknown.",
            },
            "buildings": buildings,
            "boundary_seams": [self.seam_report(*pair) for pair in SEAMS],
            "non_overlapping_pairs": [[ref("way", a), ref("way", b)]
                                      for a, b in combinations((*BUILDINGS, WHITE), 2)],
            "seam_nodes": {ref("node", node): self.nodes[node] for node in sorted(used_nodes)},
            "road_junctions": junctions,
            "road_pairs_without_shared_nodes": unjoined,
            "ways": {ref("way", ident): self.way_report(ident)
                     for ident in sorted(self.polygons.keys() | ROADS.keys())},
        }


if __name__ == "__main__":
    check_report(Audit, REPORT, __doc__, "Calle 42 audit")
