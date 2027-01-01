# SPDX-License-Identifier: CC0-1.0
"""Compile the pavement lookup from the pinned local extract and ground ways."""
import csv
import hashlib
import json
from pathlib import Path

import osmium

from calidonia_block import check_pause

ROOT = Path(__file__).resolve().parents[1]
PBF = ROOT / ".cache/panama-latest.osm.pbf"
PIN = "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
SOURCE = {
    "url": "https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf",
    "sha256": PIN,
    "license": "ODbL-1.0",
    "terms": "https://opendatacommons.org/licenses/odbl/1-0/",
    "credit": "© OpenStreetMap contributors",
    "attribution": "https://www.openstreetmap.org/copyright",
}
SURFACES = {
    "asphalt", "concrete", "concrete:lanes", "concrete:plates", "paved",
    "paving_stones", "paving_stones:lanes", "sett", "brick",
}
OLD_TOWN = ("-2_0", "-1_0", "-2_1", "-1_1")
WINDOWS = {
    "147": ("San Felipe", OLD_TOWN),
    "149": ("Santa Ana · Avenida Central", OLD_TOWN),
    "150": ("Ciudad del Saber · saberverde", ("-4_-2",)),
    "153": ("Santa María · mariaverde", ("2_-4", "2_-3", "3_-4", "3_-3", "4_-4", "4_-3")),
}
# Same local windows as coast_inventory.py. El Chorrillo uses the full
# district survey. A way is eligible only with a supported surface tag.
CANAL = {
    "perico-flamenco": ("Perico y Flamenco", (-830, 5600, 650, 7430)),
    "el-chorrillo": ("El Chorrillo", None),
    "balboa-puerto": ("Balboa y el puerto", (-6350, 120, -3280, 3180)),
    "riberas": ("Riberas del canal", (-11200, -6750, -7461, -1530)),
    "amador-sur": ("Amador continental", (-3460, 3150, -1990, 5200)),
    "gamboa-sur": ("Accesos a Gamboa", (-19600, -20200, -12000, -9000)),
}
ESTIMATES = {
    "147": {"brick-tone": {380068735}},
    "153": {"warm-grey": {
        180572126, 180572140, 180572141, 180572156,
        366213779, 366213780, 572285832, 572285833,
    }},
}


def read_json(path):
    return json.loads((ROOT / path).read_text())


def plan_ways(name):
    plan = read_json(f"models/skyline/{name}.plan.json")
    if plan["pin"] != PIN:
        raise ValueError(f"Unexpected source pin in {name}")
    return {int(ref[1:]) for ref in plan["features"] if ref.startswith("w")}


def ground_ways(tiles):
    ground, elevated = set(), set()
    for tile in tiles:
        for way_id, _, bridge, *_ in read_json(f"public/city/{tile}.json")["roads"]:
            (elevated if bridge else ground).add(way_id)
    return ground - elevated


def candidates(issue, tiles, plaza, saber, maria):
    ground = ground_ways(tiles)
    selected = set()
    with (ROOT / f"research/field/{issue}/streets.csv").open(newline="") as table:
        for row in csv.DictReader(table):
            way_id = int(row["osm"][1:])
            full, inside = float(row["full_m"]), float(row["inside_m"])
            # Include only complete surveyed ways or short boundary connectors.
            if way_id not in ground or (full - inside > 0.01 and not (full <= 45 and inside >= full * .8)):
                continue
            if issue == "147" and way_id in plaza:
                continue
            if issue == "149" and row["name"] != "Avenida Central":
                continue
            if issue == "150" and way_id not in saber:
                continue
            if issue == "153" and way_id not in maria:
                continue
            selected.add(way_id)
    return selected


def canal_candidates(area, bounds):
    """Restrict Ancón to whole ground segments in each study window."""
    if bounds is None:
        if area != "el-chorrillo":
            raise ValueError(area)
        return candidates("148", OLD_TOWN, set(), set(), set())
    left, top, right, bottom = bounds
    inside, outside = set(), set()
    manifest = read_json("public/city/manifest.json")
    for tile in manifest["tiles"]:
        x, z = tile["x"] * 2000, tile["z"] * 2000
        if x > right or x+2000 < left or z > bottom or z+2000 < top:
            continue
        for ref, _, bridge, points, *_ in read_json("public/city/" + tile["file"])["roads"]:
            if not bridge and points and all(left <= u <= right and top <= v <= bottom
                                              for u, v in points):
                inside.add(ref)
            else:
                outside.add(ref)
    return inside - outside


def compile_register():
    check_pause()
    with PBF.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != PIN:
            raise ValueError("Unexpected Geofabrik extract digest")

    plaza, saber, maria = (plan_ways(name) for name in ("cascoplaza", "saberverde", "mariaverde"))
    districts = {
        issue: {"window": name, "osmSurfaces": {}, "estimatedTones": {}}
        for issue, (name, _) in WINDOWS.items()
    }
    owners = {}
    for issue, (_, tiles) in WINDOWS.items():
        for way_id in candidates(issue, tiles, plaza, saber, maria):
            owners.setdefault(way_id, issue)

    for area, (name, bounds) in CANAL.items():
        districts[area] = {"window": name, "osmSurfaces": {}, "estimatedTones": {}}
        for way_id in canal_candidates(area, bounds):
            owners.setdefault(way_id, area)

    eligible = {}
    # Way entities only. No location index, node cache or nationwide tag table.
    for way in osmium.FileProcessor(str(PBF), osmium.osm.WAY):
        issue = owners.get(way.id)
        if issue is None:
            continue
        tags = way.tags
        highway = tags.get("highway", "")
        if (
            not highway or highway.startswith("motorway") or tags.get("area") == "yes"
            or tags.get("bridge", "no") != "no" or tags.get("tunnel", "no") != "no"
            or tags.get("layer", "0") != "0" or tags.get("covered", "no") != "no"
        ):
            continue
        eligible[way.id] = tags.get("surface")

    for way_id, surface in sorted(eligible.items()):
        district = districts[owners[way_id]]
        if surface in SURFACES:
            district["osmSurfaces"][str(way_id)] = surface
        elif surface is None and owners[way_id] == "149":
            district["estimatedTones"][str(way_id)] = "paving-tone"

    for issue, classes in ESTIMATES.items():
        for tone, ids in classes.items():
            for way_id in sorted(ids):
                if way_id not in eligible or owners[way_id] != issue:
                    raise ValueError(f"Estimated tone is outside the ground selection: w{way_id}")
                districts[issue]["estimatedTones"][str(way_id)] = tone

    return {
        "source": SOURCE,
        "pass": "quick",
        "estimateNote": (
            "Brick tone on the San Felipe approach and warm grey on the Santa María corridors "
            "use supplied local examples. Untagged Avenida Central links use an area-level tone "
            "based on adjacent tagged pavers. All tones are visual choices. Material grades are unknown."
        ),
        "districts": districts,
    }


if __name__ == "__main__":
    register = compile_register()
    target = ROOT / "src/coast-paving.json"
    check_pause()
    if target.is_symlink():
        raise ValueError("Unexpected paving register symlink")
    target.write_text(
        json.dumps(register, ensure_ascii=False, indent=2) + "\n"
    )
    for issue, district in register["districts"].items():
        print(f"#{issue}: {len(district['osmSurfaces'])} tagged, {len(district['estimatedTones'])} estimated tones")
