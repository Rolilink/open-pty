"""Shared reader for the pinned Calidonia building and street audits."""
# SPDX-License-Identifier: CC0-1.0
from argparse import ArgumentParser
from hashlib import file_digest
import json
from os import environ
from pathlib import Path

import osmium
from shapely import LineString, MultiLineString, Polygon, box, line_merge

ROOT = Path(__file__).resolve().parents[1]
PBF = ROOT / ".cache/panama-latest.osm.pbf"
PIN = "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
CALIDONIA = 11381614
TILE = box(-2000, -2000, 0, 0)
HEIGHT_TAGS = ("height", "min_height", "building:height", "building:min_height")


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_pause():
    markers = {ROOT / ".cache/PAUSE"}
    if environ.get("OPEN_PTY_PAUSE"):
        markers.add(Path(environ["OPEN_PTY_PAUSE"]))
    for marker in markers:
        require(not (marker.exists() or marker.is_symlink()), f"Paused by {marker}")


def project(location):
    return ((location.lon + 79.52) * 109967, (8.97 - location.lat) * 110601)


def ref(kind, ident):
    return f"{kind[0]}{ident}"


def evidence(kind, obj, keys):
    return {
        "version": obj.version,
        "timestamp_utc": obj.timestamp.isoformat(),
        "history_url": f"https://www.openstreetmap.org/{kind}/{obj.id}/history/{obj.version}",
        "tags": {key: obj.tags[key] for key in keys if key in obj.tags},
    }


def rounded_point(point):
    return [round(value, 6) for value in point]


class CalidoniaBlock:
    """Read complete OSM ways, node connections and one enclosing boundary.

    A building entry holds its name, upper ID, total levels, lower ID and
    base levels. For an unsplit outline both part IDs and base levels are None.
    Each requested outline and part must be in Calidonia and in the selected tile.
    """

    def __init__(self, pbf, buildings, streets, *, neighbours=(), way_tags=(), node_tags=(), extra_nodes=(), tile=TILE):
        self.relation = None
        for obj in osmium.FileProcessor(pbf, osmium.osm.RELATION):
            if obj.id == CALIDONIA:
                self.relation = evidence("relation", obj, ("name", "boundary", "admin_level"))
                boundary = [member.ref for member in obj.members if member.type == "w"]
                require(all(member.role == "outer" for member in obj.members if member.type == "w"),
                        "Expected only outer ways in Calidonia boundary")
                break
        require(self.relation and self.relation["tags"].get("name") == "Calidonia",
                "Expected Calidonia relation")

        footprints = [*buildings, *neighbours]
        for _, upper, _, base, _ in buildings.values():
            require((upper is None) == (base is None), "Expected either two parts or neither")
            if upper is not None:
                footprints.extend((upper, base))
        require(len(set(footprints)) == len(footprints), "Repeated outline or part")
        self.selected = set(footprints) | streets.keys()
        required = self.selected | set(boundary)
        self.ways, self.refs = {}, {}
        way_keys = ("name", "highway", "service", "lanes", "oneway", "surface", "width",
                    "building", "building:part", "building:levels", "building:min_level",
                    "entrance", *HEIGHT_TAGS, *way_tags)
        check_pause()
        for way in osmium.FileProcessor(pbf, osmium.osm.WAY):
            if way.id in required:
                self.ways[way.id] = evidence("way", way, way_keys)
                self.refs[way.id] = [node.ref for node in way.nodes]
        require(self.ways.keys() == required, "Missing required OSM ways")

        outline_nodes = {node for ident in buildings for node in self.refs[ident]}
        required_nodes = {node for nodes in self.refs.values() for node in nodes} | set(extra_nodes)
        self.nodes, self.points, self.footways = {}, {}, {}
        entities = osmium.osm.NODE | osmium.osm.WAY
        check_pause()
        for obj in osmium.FileProcessor(pbf, entities):
            if obj.is_node() and obj.id in required_nodes:
                self.points[obj.id] = project(obj.location)
                self.nodes[obj.id] = evidence("node", obj, ("entrance", "highway", *node_tags))
            elif obj.is_way() and obj.tags.get("highway") == "footway":
                shared = sorted({node.ref for node in obj.nodes if node.ref in outline_nodes})
                if shared:
                    self.footways[obj.id] = (evidence("way", obj, ("highway", "footway")), shared)
        require(self.points.keys() == required_nodes, "Missing required OSM nodes")

        lines = {ident: LineString([self.points[node] for node in nodes])
                 for ident, nodes in self.refs.items()}
        ring = line_merge(MultiLineString([lines[ident] for ident in boundary]))
        require(ring.geom_type == "LineString" and ring.is_ring, "Expected one Calidonia boundary ring")
        district = Polygon(ring)
        require(district.is_valid, "Invalid Calidonia boundary")
        self.polygons = {}
        for ident in footprints:
            require(lines[ident].is_ring, f"Expected full closed footprint at w{ident}")
            polygon = Polygon(lines[ident])
            require(polygon.is_valid and polygon.area > 0, f"Invalid footprint at w{ident}")
            if ident not in neighbours:
                require(district.covers(polygon) and tile.covers(polygon),
                        f"Footprint w{ident} lies outside Calidonia or the selected tile")
            self.polygons[ident] = polygon

    def way_report(self, ident):
        return {
            **self.ways[ident],
            "nodes": [ref("node", node) for node in self.refs[ident]],
            "vertices_xz_m": [rounded_point(self.points[node]) for node in self.refs[ident]],
        }

    def scan_context(self, pbf, outlines, watched_nodes, *, check_surroundings=False,
                     expected_connections=()):
        """Find every closed part intersecting an outline and every highway
        touching the nodes under review, even when absent from our shortlist.
        """
        self.matches = {ident: [] for ident in outlines}
        bounds = [self.polygons[ident].bounds for ident in outlines]
        region = box(min(b[0] for b in bounds), min(b[1] for b in bounds),
                     max(b[2] for b in bounds), max(b[3] for b in bounds))
        check_pause()
        # Test ownership against the entire extract, including unselected ways.
        self.highway_owners = {node: set() for node in watched_nodes}
        self.connecting_ways = {}
        rings = {n for w in outlines for n in self.refs[w]} if check_surroundings else set()
        connections = set()
        ways = osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
        for obj in ways:
            if "highway" in obj.tags:
                for node in obj.nodes:
                    if node.ref in rings:
                        connections.add((obj.id, node.ref))
                    if node.ref in self.highway_owners:
                        self.highway_owners[node.ref].add(obj.id)
                        if obj.id not in self.selected and obj.id not in self.connecting_ways:
                            self.connecting_ways[obj.id] = evidence("way", obj, ("name", "highway", "service", "lanes", "surface"))
            part = "building:part" in obj.tags
            other = (check_surroundings and obj.id not in self.polygons
                     and obj.tags.get("building") not in (None, "no"))
            if not (part or other) or not obj.is_closed():
                continue
            coords = [project(n.location) for n in obj.nodes]
            if len(coords) < 4:
                continue
            shape = Polygon(coords)
            if not shape.envelope.intersects(region):
                continue
            require(shape.is_valid, f"Invalid building or part near block w{obj.id}")
            for ident in outlines:
                if shape.intersection(self.polygons[ident]).area > 0:
                    require(not other, f"Check building w{obj.id} over w{ident}")
                    if part:
                        self.matches[ident].append(obj.id)
        require(connections == set(expected_connections),
                f"Check shared highways at outline nodes {sorted(connections)}")

    def outline_access(self, ident):
        nodes = set(self.refs[ident])
        return {
            "entrance_tags_on_outline": {
                ref("node", node): self.nodes[node] for node in sorted(nodes)
                if "entrance" in self.nodes[node]["tags"]
            },
            "footway_connections": [
                {"way": ref("way", way), **record,
                 "shared_nodes": [ref("node", node) for node in shared if node in nodes]}
                for way, (record, shared) in sorted(self.footways.items()) if nodes.intersection(shared)
            ],
        }


def source_record():
    return {
        "title": "Geofabrik Panama extract of 26 December 2026", "date": "2026-12-26",
        "url": "https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf",
        "sha256": PIN, "credit": "© OpenStreetMap contributors",
        "attribution_url": "https://www.openstreetmap.org/copyright",
        "license": "ODbL 1.0", "terms": "https://opendatacommons.org/licenses/odbl/1-0/",
        "modifications": "Selected tags and full way geometry, projected and measured. Coordinates rounded for display.",
        "share_alike": "Retain attribution and make publicly used adapted databases or qualifying changes available under ODbL.",
    }


def check_report(audit, target, description, label):
    parser = ArgumentParser(description=description)
    parser.add_argument("pbf", nargs="?", type=Path, default=PBF, help="Unmodified Panama 26 Dec 2026 extract")
    parser.add_argument("--json", action="store_true", help="Print the freshly derived report")
    args = parser.parse_args()
    check_pause()
    with args.pbf.open("rb") as stream:
        require(file_digest(stream, "sha256").hexdigest() == PIN, "Expected the 26 Dec 2026 Panama extract")
    report = audit(str(args.pbf)).report()
    check_pause()
    generated = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.json:
        print(generated, end="")
    else:
        require(target.read_bytes() == generated.encode("utf-8"), "Audit report differs from pinned PBF (--json to inspect)")
        print(f"{label} matches the pinned PBF.")
