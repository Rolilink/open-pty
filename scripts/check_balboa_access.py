"""Recheck the C1 bridge approach with pyosmium and the dated Panama PBF.

© OpenStreetMap contributors, ODbL 1.0. See SOURCES.md and the two
scene registers. No downloads, street photographs or routing assumptions.
"""
from argparse import ArgumentParser
from hashlib import file_digest
from math import dist
from os import environ
from pathlib import Path

import osmium

ROOT = Path(__file__).resolve().parents[1]
PIN = "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
FOOTWAY, TURN, SPAN = 300746723, 300746748, 300746756
PARKING, AISLE, LINK, EXIT = 146988970, 1224666127, 1034557646, 146988968
INLAND, BAY = 265170931, 82306606
STOP, BEND, CROSS1, CROSS2 = 6521714814, 3048489172, 3048489218, 3048489220

# Every incident way, including area outlines. A shared parking polygon
# does not represent a walkable edge between its boundary vertices.
JUNCTIONS = {
    STOP: {PARKING, FOOTWAY},
    BEND: {FOOTWAY, TURN},
    3048489229: {FOOTWAY, SPAN},
    CROSS1: {TURN, BAY},
    CROSS2: {TURN, INLAND},
    3048489223: {TURN},
    11357329365: {AISLE},
    1601824829: {PARKING, AISLE, LINK},
    1601824833: {LINK, EXIT, 146988969},
    11727860100: {EXIT, BAY},
}
VERSIONS = {
    FOOTWAY: 2, TURN: 2, SPAN: 1, PARKING: 4, AISLE: 1, LINK: 1,
    EXIT: 5, 146988969: 5, INLAND: 28, BAY: 42,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_pause():
    markers = {ROOT / ".cache/PAUSE"}
    if environ.get("OPEN_PTY_PAUSE"):
        markers.add(Path(environ["OPEN_PTY_PAUSE"]))
    if any(p.is_symlink() or p.exists() for p in markers):
        raise SystemExit("Project paused")


class AccessAudit(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.incident = {n: set() for n in JUNCTIONS}
        self.crossings = {}
        self.ways = {}
        self.coordinates = {}
        self.count = 0

    def node(self, node):
        if node.id in (CROSS1, CROSS2):
            self.crossings[node.id] = (node.version, dict(node.tags))

    def way(self, way):
        self.count += 1
        if self.count % 50000 == 0:
            check_pause()
        # Inspect all references, including ways not in our feature list.
        for node in way.nodes:
            if node.ref in self.incident:
                self.incident[node.ref].add(way.id)
        if way.id in VERSIONS:
            require(way.version == VERSIONS[way.id], f"Version changed at w{way.id}")
            self.ways[way.id] = ([n.ref for n in way.nodes], dict(way.tags))
            for node in way.nodes:
                x = (node.lon + 79.52) * 109967
                z = (8.97 - node.lat) * 110601
                self.coordinates[node.ref] = (round(x, 4), round(z, 4))

    def length(self, way, start, end):
        ids = self.ways[way][0]
        i, j = sorted((ids.index(start), ids.index(end)))
        return sum(dist(self.coordinates[a], self.coordinates[b])
                   for a, b in zip(ids[i:j], ids[i+1:j+1]))

    def verify(self):
        require(self.ways.keys() == VERSIONS.keys(), "Missing reference ways")
        for node, expected in JUNCTIONS.items():
            require(self.incident[node] == expected, f"Check connections at n{node}")
        for node, version in ((CROSS1, 8), (CROSS2, 6)):
            v, t = self.crossings[node]
            require(v == version and t.get("highway") == "crossing" and
                    t.get("crossing:signals") == t.get("button_operated") == "yes",
                    f"Check crossing at n{node}")
        for way in (FOOTWAY, TURN, SPAN):
            require(self.ways[way][1].get("highway") == "footway", f"Check w{way}")
        require(self.ways[SPAN][1].get("bridge") == "yes", "Check bridge")
        for way in (INLAND, BAY):
            require(self.ways[way][1].get("name") == "Avenida Balboa", f"Check w{way}")
        for way in (AISLE, LINK, EXIT, 146988969):
            require(self.ways[way][1].get("highway") == "service", f"Check w{way}")
        ring, tags = self.ways[PARKING]
        require(tags.get("amenity") == "parking" and "highway" not in tags
                and ring[0] == ring[-1], "Check parking boundary")
        require(self.ways[FOOTWAY][0][0] == STOP and
                self.ways[AISLE][0][0] == 11357329365, "Check the two endpoints")
        require(not set(self.ways[AISLE][0]).intersection(self.ways[FOOTWAY][0]),
                "Aisle and approach now share at least one node")
        ids = self.ways[TURN][0]
        require(ids[:3] == [3048489223, CROSS2, CROSS1] and ids[-1] == BEND,
                "Check the order of the crossing nodes")
        print(f"{self.count:,} ways checked. All {len(self.incident)} junctions match.")
        print(f"Parking end to bend along w{FOOTWAY}  {self.length(FOOTWAY, STOP, BEND):.2f} m")
        print(f"Bend to crossing n{CROSS1}  {self.length(TURN, BEND, CROSS1):.2f} m")
        print(f"Bend to crossing n{CROSS2}  {self.length(TURN, BEND, CROSS2):.2f} m")
        print(f"Full connecting footway w{TURN}  {self.length(TURN, BEND, ids[0]):.2f} m")
        separation = dist(self.coordinates[STOP], self.coordinates[11357329365])
        print(f"Footway to aisle endpoints  {separation:.2f} m in plan, no mapped edge")
        print("These are projected map distances. Physical access remains unverified.")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path, nargs="?", default=ROOT / ".cache/panama-latest.osm.pbf")
    args = parser.parse_args()
    check_pause()
    with args.pbf.open("rb") as f:
        require(file_digest(f, "sha256").hexdigest() == PIN, "Expected the 26 Dec 2026 extract")
    audit = AccessAudit()
    audit.apply_file(str(args.pbf), locations=True, idx="flex_mem")
    check_pause()
    audit.verify()


if __name__ == "__main__":
    main()
