"""Recheck Open PTY C1 / #18 with .cache/venv/bin/python -B scripts/check_exposicion.py."""
# SPDX-License-Identifier: CC0-1.0
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import file_digest
import json
from os import environ
from pathlib import Path

import osmium
from shapely import LineString, MultiLineString, Polygon, box, line_merge

ROOT = Path(__file__).resolve().parents[1]
PBF = ROOT / ".cache/panama-latest.osm.pbf"
REPORT = ROOT / "models/skyline/exposicion-audit.json"
PIN = "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
PARK, CALIDONIA, PAVING = 304803492, 11381614, 18213897
LAWN_IDS = range(1328469410, 1328469418)
BUILDING, ENTRY, SPUR, SIDEWALK = 157402115, 14300169529, 1569787857, 1569787854
WINDOW = box(-2000, -250, -1500, 250)
MIN_X, MIN_Z, MAX_X, MAX_Z = WINDOW.bounds
RADIUS = 32.0


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_pause():
    markers = {ROOT / ".cache/PAUSE"}
    if environ.get("OPEN_PTY_PAUSE"):
        markers.add(Path(environ["OPEN_PTY_PAUSE"]))
    for marker in markers:
        require(not (marker.exists() or marker.is_symlink()), f"Paused by {marker}")


def project(lon, lat):
    return ((lon + 79.52) * 109967, (8.97 - lat) * 110601)


def tags(obj, keys):
    return {key: obj.tags[key] for key in keys.split() if key in obj.tags}


class Audit(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.relations, self.ways, self.nodes, self.sources = {}, {}, {}, {}
        for rel in osmium.FileProcessor(PBF, osmium.osm.RELATION):
            if rel.id in (CALIDONIA, PAVING):
                self.relations[rel.id] = (rel.version, tags(rel, "name type highway surface boundary"),
                                         [(m.ref, m.role) for m in rel.members if m.type == "w"])
        self.required = {PARK, *LAWN_IDS, BUILDING, SPUR, SIDEWALK}
        self.required.update(w for _, _, members in self.relations.values() for w, _ in members)

    def node(self, node):
        x, z = project(node.location.lon, node.location.lat)
        if MIN_X <= x <= MAX_X and MIN_Z <= z <= MAX_Z:
            self.nodes[node.id] = (node.version, tags(node, "entrance highway crossing:markings"))

    def way(self, way):
        selected = tags(way, "name leisure landuse highway footway area crossing:markings building building:part building:levels")
        if way.id not in self.required and not selected.keys() & {"highway", "building", "building:part"}:
            return
        points = [project(n.lon, n.lat) for n in way.nodes if n.location.valid()]
        if way.id not in self.required:
            if not points:
                return
            xs, zs = zip(*points)
            if max(xs) < MIN_X or min(xs) > MAX_X or max(zs) < MIN_Z or min(zs) > MAX_Z:
                return
        require(len(points) == len(way.nodes) and len(points) >= 2, f"Incomplete geometry at w{way.id}")
        self.ways[way.id] = (way.version, selected, [n.ref for n in way.nodes], LineString(points))

    def ref(self, kind, ident):
        table, name = {"n": (self.nodes, "node"), "w": (self.ways, "way"),
                       "r": (self.relations, "relation")}[kind]
        key = f"{kind}{ident}"
        self.sources[key] = f"https://www.openstreetmap.org/{name}/{ident}/history/{table[ident][0]}"
        return key

    def ring(self, ways):
        geometry = line_merge(MultiLineString([self.ways[w][3] for w in ways]))
        require(geometry.geom_type == "LineString" and geometry.is_ring, f"Expected one simple ring from {ways}")
        return geometry

    def polygon(self, outer, inners=()):
        polygon = Polygon(self.ring(outer), [self.ring([w]) for w in inners])
        require(polygon.is_valid and polygon.area > 0, f"Invalid polygon from {outer}")
        return polygon

    def report(self):
        wref = lambda ident: self.ref("w", ident)
        nref = lambda ident: self.ref("n", ident)
        park_tag = self.ways[PARK][1]
        require(self.ways[PARK][0] == 4 and park_tag["leisure"] == "park", "Unexpected park revision or tag")
        park = self.polygon([PARK])
        require(WINDOW.contains(park.buffer(RADIUS)), "Building search exceeds local window")
        _, cal_tags, boundary = self.relations[CALIDONIA]
        require(cal_tags["name"] == "Calidonia" and all(role == "outer" for _, role in boundary),
                "Unexpected Calidonia boundary")
        require(self.polygon([w for w, _ in boundary]).covers(park), "Park outside Calidonia")
        tiles = [f"-1_{z}" for z in (-1, 0)
                 if park.intersection(box(-2000, z * 2000, 0, (z + 1) * 2000)).area > 0]
        require(tiles == ["-1_-1", "-1_0"], "Park does not span the C1 tile seam")
        _, paving_tags, members = self.relations[PAVING]
        outer = [w for w, role in members if role == "outer"]
        holes = [w for w, role in members if role == "inner"]
        require(paving_tags == {"type": "multipolygon", "highway": "pedestrian", "surface": "paved"}
                and len(outer) == 1 and len(holes) == 4 and len(members) == 5, "Unexpected paving relation")
        shell, paving = self.polygon(outer), self.polygon(outer, holes)
        require(park.covers(shell), "Paving exterior extends beyond park")
        lawns = []
        park_nodes = set(self.ways[PARK][2])
        for w in LAWN_IDS:
            lawn = self.polygon([w])
            coincident = [wref(h) for h in holes if lawn.equals(self.polygon([h]))]
            overlap = lawn.intersection(paving).area
            require(self.ways[w][1]["landuse"] == "grass" and park.covers(lawn) and overlap == 0,
                    f"Unexpected lawn geometry at w{w}")
            if not coincident:
                require(len(park_nodes.intersection(self.ways[w][2])) >= 2, f"Expected edge lawn w{w}")
            lawns.append({"way": wref(w), "area_m2": round(lawn.area, 2),
                          "paired_paving_hole": next(iter(coincident), None), "paving_overlap_m2": overlap})
        require({lawn["paired_paving_hole"] for lawn in lawns} == {None, *(wref(h) for h in holes)},
                "Expected four lawn outlines matching paving holes")

        internal, approaches, buildings, parts = [], [], [], []
        incident = defaultdict(list)
        for w, (_, t, nodes, line) in sorted(self.ways.items()):
            if "highway" in t and t.get("area") != "yes":
                for n in set(nodes):
                    incident[n].append(w)
                if t["highway"] == "footway" and t.get("footway") != "crossing" and park.covers(line):
                    internal.append(w)
            if t.keys() & {"building", "building:part"} and len(nodes) >= 4 and nodes[0] == nodes[-1]:
                footprint = Polygon(line)
                distance = park.distance(footprint)
                if distance <= RADIUS:
                    if "building:part" in t:
                        parts.append(wref(w))
                    elif t["building"] != "no":
                        require(footprint.is_valid, f"Invalid footprint w{w}")
                        entrances = {nref(n): self.nodes[n][1]["entrance"] for n in sorted(set(nodes))
                                     if "entrance" in self.nodes[n][1]}
                        buildings.append({"way": wref(w), "version": self.ways[w][0], "name": t.get("name"),
                                          **{k: t[k] for k in ("building:levels",) if k in t},
                                          "area_m2": round(footprint.area, 2),
                                          "distance_m": round(distance, 2), "entrances": entrances})
        internal_nodes = {n for w in internal for n in self.ways[w][2]}
        for w, (_, t, nodes, _) in sorted(self.ways.items()):
            if (t.get("highway"), t.get("footway")) != ("footway", "crossing"):
                continue
            if nodes[-1] in internal_nodes and nodes[0] not in internal_nodes:
                nodes = nodes[::-1]
            if nodes[0] not in internal_nodes:
                continue
            crossings = [n for n in nodes if self.nodes[n][1].get("highway") == "crossing"]
            require(len(crossings) == 1 and nodes[-1] not in internal_nodes, f"Unexpected approach w{w}")
            crossing = crossings[0]
            roads = [r for r in incident[crossing] if self.ways[r][1]["highway"] != "footway"]
            require(len(roads) == 1 and "name" in self.ways[roads[0]][1], f"Expected named road at n{crossing}")
            values = {t.get("crossing:markings"), self.nodes[crossing][1].get("crossing:markings")} - {None}
            require(len(values) <= 1, f"Conflicting crossing markings at n{crossing}")
            onward = [wref(r) for r in incident[nodes[-1]] if r != w and self.ways[r][1]["highway"] == "footway"]
            approaches.append({"way": wref(w), "park_end": nref(nodes[0]), "far_end": nref(nodes[-1]),
                               "road": wref(roads[0]), "road_name": self.ways[roads[0]][1]["name"],
                               "crossing_node": nref(crossing), "markings": next(iter(values), "unknown"),
                               "onward_footways": onward})

        spur = self.ways[SPUR][2]
        require(len(spur) == 2 and spur[0] == ENTRY and ENTRY in self.ways[BUILDING][2]
                and self.nodes[ENTRY][1].get("entrance") == "main", "Expected a two-node spur starting at the mapped main entrance")
        junction = next(n for n in spur if n != ENTRY)
        require(junction in self.ways[SIDEWALK][2] and self.ways[SPUR][1]["highway"] == "footway"
                and self.ways[SIDEWALK][1].get("footway") == "sidewalk", "Spur does not connect to sidewalk")
        require(len(internal) == 6 and Counter(a["markings"] for a in approaches) == {"yes": 1, "no": 2, "unknown": 4},
                "Unexpected internal footway or crossing counts")
        require(len(buildings) == 12 and len(parts) == 3, "Unexpected building or part count")
        return {
            "schema_version": 1, "issue": 18, "package": "C1", "tiles": tiles, "tile_seam_z_m": 0,
            "source": {"title": "Geofabrik Panama 2026-12-26", "sha256": PIN,
                       "url": "https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf",
                       "credit": "© OpenStreetMap contributors", "attribution_url": "https://www.openstreetmap.org/copyright",
                       "license": "ODbL 1.0", "terms": "https://opendatacommons.org/licenses/odbl/1-0/",
                       "share_alike": "Make publicly used adapted databases or qualifying changes available under ODbL."},
            "script_license": "CC0 1.0", "script_terms": "https://creativecommons.org/publicdomain/zero/1.0/",
            "method": {
                "projection": "WGS84 to local project metres: X=(lon+79.52)*109967, Z=(8.97-lat)*110601.",
                "measurements": "Planar estimates from full PBF coordinates. Round after geometry checks and distance selection.",
                "topology": "Links use shared OSM node IDs. Entrances are tags on footprint ring nodes.",
                "markings": "Explicit crossing:markings on way or crossing node. Missing on both is unknown.",
                "gaps": "Empty onward_footways, entrances or entrance_footways entries indicate missing mapped evidence.",
                "physical_scope": "Physical links, crossing paint and accessibility have no field verification.",
                "building_scope": "Closed building ways only. Excludes building parts and multipolygon buildings. Missing levels are unknown.",
            },
            "park": {"way": wref(PARK), "name": park_tag["name"], "area_m2": round(park.area, 2),
                     "within": self.ref("r", CALIDONIA), "boundary_ways": [wref(w) for w, _ in boundary]},
            "paving": {"relation": self.ref("r", PAVING), "outer": wref(outer[0]), "holes": [wref(w) for w in holes],
                       "area_m2": round(paving.area, 2), "surface": paving_tags["surface"]},
            "lawns": lawns,
            "internal_footways": [{"way": wref(w), "start": nref(nodes[0]), "end": nref(nodes[-1]),
                                   "length_m": round(line.length, 2)}
                                  for w in internal for _, _, nodes, line in [self.ways[w]]],
            "crossing_approaches": approaches,
            "main_entry": {"building": wref(BUILDING), "entrance": nref(ENTRY), "spur": wref(SPUR),
                           "sidewalk": wref(SIDEWALK), "junction": nref(junction),
                           "via_approaches": [a["way"] for a in approaches if wref(SIDEWALK) in a["onward_footways"]]},
            "building_radius_m": RADIUS, "buildings": buildings, "excluded_building_parts": parts,
            "entrance_footways": {n: [wref(w) for w in incident[int(n[1:])] if self.ways[w][1]["highway"] == "footway"]
                                  for building in buildings for n in building["entrances"]},
            "osm_history": dict(sorted(self.sources.items())),
        }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pbf", nargs="?", type=Path, default=PBF, help="Unmodified Panama 26 Dec 2026 extract")
    parser.add_argument("--json", action="store_true", help="Print the freshly derived report")
    args = parser.parse_args()
    check_pause()
    with args.pbf.open("rb") as stream:
        require(file_digest(stream, "sha256").hexdigest() == PIN, "Expected the 26 Dec 2026 Panama extract")
    audit = Audit()
    audit.apply_file(str(args.pbf), locations=True, idx="flex_mem")
    check_pause()
    generated = json.dumps(audit.report(), ensure_ascii=False, indent=2) + "\n"
    if args.json:
        print(generated, end="")
    else:
        require(REPORT.read_bytes() == generated.encode("utf-8"), "Audit report differs from pinned PBF (--json to inspect)")
        print("Exposición audit matches the pinned PBF.")


if __name__ == "__main__":
    main()
