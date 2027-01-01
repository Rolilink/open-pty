"""Inventory pinned city and Canal survey outlines for the quick block builder.

Saber and Santa María are reproducible projected samples of Ancón and
Juan Díaz. Their inclusive windows select public footprint interior points.
San Felipe, Santa Ana and El Chorrillo use their full field tables.
In Ancón, the separate work windows are not official neighborhood boundaries.
"""
# SPDX-License-Identifier: CC0-1.0
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import json
from math import isfinite
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from shapely import Polygon, STRtree, box, get_parts, set_precision
from shapely.ops import nearest_points

from blocks_inventory import ALIASES, anchors_and_roads, owned, read
from calidonia_block import PBF, PIN, ROOT, check_pause, require
from centro_inventory import REVIEW, levels, read_pbf
from city import OUT, height, rings

AREAS = {
    "perico-flamenco": (150, 11382233, "Ancón", (-830, 5600, 650, 7430)),
    "el-chorrillo": (148, 11381891, "El Chorrillo", None),
    "balboa-puerto": (150, 11382233, "Ancón", (-6350, 120, -3280, 3180)),
    "riberas": (150, 11382233, "Ancón", (-11200, -6750, -7461, -1530)),
    "amador-sur": (150, 11382233, "Ancón", (-3460, 3150, -1990, 5200)),
    "gamboa-sur": (150, 11382233, "Ancón", (-19600, -20200, -12000, -9000)),
    "san-felipe": (147, 11381880, "San Felipe", None),
    "santa-ana": (149, 11381981, "Santa Ana", None),
    "saber": (150, 11382233, "Ancón", (-7460, -4120, -6275, -2600)),
    "santa-maria": (153, 11378663, "Juan Díaz", (5540, -7370, 8150, -5750)),
}


def guard():
    check_pause()
    if os.environ.get("OPEN_PTY_PAUSE"):
        shared = Path(os.environ["OPEN_PTY_PAUSE"])
        require(not (shared.exists() or shared.is_symlink()), "Paused")


def field_rows(area):
    issue = AREAS[area][0]
    with (ROOT / f"research/field/{issue}/objects.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def exclusions(manifest, surveys):
    prior = owned()
    prior.update(read("models/frontages.json")["sites"])
    # Reserve the cathedral and bandstand for independent Plaza Mayor scenes.
    prior.update({"w140348509", "w600782162"})
    for area in read("src/block-tiles.json"):
        if area in AREAS:
            continue
        prior.update(read(f"models/blocks/{area}.json")["sites"])

    omitted = set(read("models/parts.json")["omit"])
    if manifest["timestamp"] == "2026-12-26T21:21:21Z":
        omitted.add("w388733604")  # Overlapping storey layer suppressed in src/main.js.

    held = {row["osm"] for rows in surveys.values() for row in rows
            if row["geometry_hold"] or row["model"] == "held"}
    registry = read("models/held.json")
    for model in read("models/native.json"):
        if any(model.get(key) in registry for key in ("native", "generator", "export")):
            held.update(model.get("replaces", []))
            held.update(model.get("coveredParts", []))
    return prior, omitted, held


def survey_skip(row, prior, omitted, held):
    ref = row["osm"]
    if "building" not in row["flags"].split():
        return "noBuildingFlag"
    if ref in held:
        return "geometryHold"
    if ref in omitted:
        return "excludedGeometry"
    if ref in prior:
        return "priorOwner"
    if row["model"] != "base outline":
        return f"modelStatus/{row['model']}"
    if row["geometry"] != "P" or not re.fullmatch(r"[wr][1-9][0-9]*", ref):
        return "invalidSurveyGeometry"
    if ref in ALIASES:
        return "duplicateOutlineAlias"
    return None


def candidates(area, rows, excluded, skipped):
    result = {}
    for row in rows:
        reason = survey_skip(row, *excluded)
        ref = row["osm"]
        if reason:
            skipped[reason].append(ref)
        else:
            require(ref not in result, f"Duplicate survey row {area}/{ref}")
            result[ref] = row
    return result


def select(area, rows, anchors, mapped, skipped):
    window = AREAS[area][3]
    sample = box(*window) if window else None
    for ref, row in sorted(rows.items()):
        guard()
        if ref not in anchors:
            skipped["missingCityAnchor"].append(ref)
            continue
        outline = anchors[ref][3]
        footprint = Polygon(outline[0], outline[1:]) if outline else Polygon()
        if not footprint.is_valid or footprint.area <= 0:
            skipped["invalidCityGeometry"].append(ref)
            continue
        point = footprint.representative_point()
        if sample is not None and not sample.covers(point):
            skipped["outsideSample"].append(ref)
            continue
        # The mainland and port windows meet on a narrow strip. Resolve
        # that strip identically even when rebuilding just one neighborhood.
        if area == "amador-sur" and box(*AREAS["balboa-puerto"][3]).covers(point):
            skipped["portWindow"].append(ref)
            continue
        if ref not in mapped:
            skipped["missingValidPinnedGeometry"].append(ref)
            continue
        tags, geometry = mapped[ref]
        if not geometry.is_valid or tags.get("building") in (None, "", "no"):
            skipped["invalidPinnedBuilding"].append(ref)
            continue
        if str(tags["version"]) != row["revision"]:
            skipped["revisionMismatch"].append(ref)
            continue
        h, basis = anchors[ref][1:3]
        if not isfinite(h) or h <= 0 or (h, basis) != height(tags):
            skipped["cityHeightMismatch"].append(ref)
            continue
        yield ref, (tags, geometry, point)


def mapped_parts(ref, geometry, parts, part_ids, index, reserved, skipped):
    result = {}
    for i in sorted(index.query(geometry, predicate="intersects")):
        key = part_ids[i]
        if key == ref:
            continue
        tags, shape = parts[key]
        share = shape.intersection(geometry).area / shape.area
        if share < .98 and not (REVIEW.get(key) == ref and share > .85):
            continue
        if key in reserved:
            skipped["reservedPart"].append(f"{ref}/{key}")
            continue
        shapes = [rings(poly) for poly in get_parts(set_precision(shape, .01))
                  if poly.geom_type == "Polygon" and poly.area > .01]
        if not shapes:
            skipped["partBelowPrecision"].append(f"{ref}/{key}")
            continue
        result[key] = dict(tags=tags, share=round(share, 4), shapes=shapes)
    return result


def category(floors, h, basis):
    if floors >= 3:
        return "tagged"
    if floors:
        return "low"
    if basis == "height":
        return "height" if h >= 9 else "heightLow"
    return "context"


def plan(area, selected, anchors, roads, axis, parts, reserved, skipped):
    _, relation, district, window = AREAS[area]
    register = f"evidence/blocks/{area}.json"
    context = read(register)
    require(context["area"] == area and context["scope"] == "area" and
            context["photos"] and not context["sites"], f"Review {register}")
    part_ids = sorted(parts)
    index = STRtree([parts[key][1] for key in part_ids])
    buildings, counts = {}, Counter()
    for ref, (tags, geometry, point) in selected.items():
        guard()
        tile, h, basis, outline = anchors[ref]
        parts_here = mapped_parts(ref, geometry, parts, part_ids, index, reserved, skipped)
        floors = max([levels(tags)] + [levels(part["tags"]) for part in parts_here.values()])
        if floors == int(floors):
            floors = int(floors)
        kind = category(floors, h, basis)
        road = roads.geometries[roads.nearest(point)]
        street = nearest_points(point, road)[1]
        row = dict(name=tags.get("name", ""), tags=tags, levels=floors or None,
                   district=district, neighborhood=area, category=kind, model=None, tile=tile,
                   balboa=round(axis.distance(geometry), 2), outline=outline, height=h, basis=basis,
                   center=[round(point.x, 2), round(point.y, 2)], parts=parts_here,
                   street=[round(street.x, 2), round(street.y, 2)])
        buildings[ref] = row
        counts[kind] += 1
    result = dict(pin=PIN, area=area, areaRegister=register, boundaries={relation: district}, aliases={}, nested={},
                  counts={district: dict(sorted(counts.items()))}, buildings=buildings)
    if window is not None:
        result["window"] = window
    return result


def write_plan(area, result):
    directory = ROOT / ".cache/blocks"
    require(directory.resolve() == directory, f"Plan directory must be local: {directory}")
    directory.mkdir(parents=True, exist_ok=True)
    out = directory / f"{area}-plan.json"
    guard()
    payload = json.dumps(result, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    temp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory, delete=False) as file:
            temp = Path(file.name)
            file.write(payload + "\n")
        guard()
        temp.replace(out)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def main():
    guard()
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("areas", choices=tuple(AREAS), nargs="+")
    parser.add_argument("--write", action="store_true", help="Write local cache plans")
    parser.add_argument("--details", action="store_true", help="List the refs for each skip reason")
    args = parser.parse_args()
    areas = list(dict.fromkeys(args.areas))
    os.chdir(ROOT)
    manifest = read(str(OUT / "manifest.json"))
    require(manifest["sha256"] == PIN, "Expected public city tiles from the pinned OSM extract")
    surveys = {area: field_rows(area) for area in AREAS}
    excluded = exclusions(manifest, surveys)
    skipped = {area: defaultdict(list) for area in areas}
    rows = {area: candidates(area, surveys[area], excluded, skipped[area]) for area in areas}
    anchors, roads = anchors_and_roads(set().union(*(batch.keys() for batch in rows.values())))
    boundaries = {AREAS[a][1]: AREAS[a][2] for a in areas}
    _, axis, buildings, parts = read_pbf(PBF, boundaries, window=(-20500, -20800, 14000, 8000))
    mapped = buildings | parts
    selected = {area: dict(select(area, rows[area], anchors, mapped, skipped[area])) for area in areas}
    reserved = set().union(*excluded, *(batch.keys() for batch in selected.values()))
    claimed = set()
    for area in areas:
        guard()
        require(not claimed.intersection(selected[area]), f"Overlapping area assignments: {area}")
        claimed.update(selected[area])
        result = plan(area, selected[area], anchors, roads, axis, parts, reserved, skipped[area])
        if args.write:
            write_plan(area, result)
        report = {reason: len(refs) for reason, refs in sorted(skipped[area].items())}
        print(json.dumps(dict(area=area, issue=AREAS[area][0], surveyRows=len(surveys[area]),
                              buildings=len(result["buildings"]), counts=result["counts"],
                              skipped=report), ensure_ascii=False), flush=True)
        if args.details:
            print(json.dumps(dict(area=area, refs=skipped[area]), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
