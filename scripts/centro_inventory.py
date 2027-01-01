"""Index six-level and taller buildings across the eight Centro districts."""
# SPDX-License-Identifier: CC0-1.0
from collections import Counter
from pathlib import Path
from hashlib import file_digest
import argparse
import json
import re

import osmium
from shapely import Point, LineString, Polygon, STRtree, union_all, set_precision, get_parts
from city import OUT, rings, height
from calidonia_block import ROOT, PIN, PBF, check_pause, require, project

# Corregimientos cover the named C1–C4 neighborhoods. C1/C2 share Bella Vista.
DISTRICTS = {
    11381614: "Calidonia", 11381324: "Bella Vista", 11381034: "San Francisco",
    11382004: "Curundú", 11385188: "Bethania", 11385357: "Pueblo Nuevo",
    11385307: "Río Abajo", 11380922: "Parque Lefevre",
}
KEYS = ("name", "building", "building:part", "building:levels", "building:min_level",
        "building:material", "building:colour", "height", "min_height", "roof:shape",
        "roof:colour", "roof:levels", "roof:height", "addr:street", "building:use")


def read_pbf(source, boundaries=DISTRICTS, *, window=(-6500, -11000, 11500, 2200), extra_keys=()):
    check_pause()
    with source.open("rb") as file:
        require(file_digest(file, "sha256").hexdigest() == PIN, "Expected the pinned OSM extract")
    districts, axis, buildings, parts = {}, [], {}, {}
    west, north, east, south = window
    for step, obj in enumerate(osmium.FileProcessor(source).with_locations().with_areas()):
        if step % 100000 == 0:
            check_pause()
        if obj.is_way():
            if obj.tags.get("name") == "Avenida Balboa" and "highway" in obj.tags:
                line = LineString([project(n.location) for n in obj.nodes])
                if line.distance(Point(-970, -460)) < 3600:
                    axis.append(line)
            continue
        if not obj.is_area():
            continue
        region = not obj.from_way() and obj.orig_id() in boundaries
        is_part = obj.tags.get("building:part") not in (None, "no")
        if not (region or is_part or obj.tags.get("building") not in (None, "no")):
            continue
        outer = list(obj.outer_rings())
        if not outer:
            continue
        x, z = project(outer[0][0].location)
        if not region and not (west < x < east and north < z < south):
            continue
        ring = lambda nodes: [project(n.location) for n in nodes]
        shapes = [Polygon(ring(o), [ring(i) for i in obj.inner_rings(o)]) for o in outer]
        if region:
            label = boundaries[obj.orig_id()]
            require(obj.tags.get("name") == label, f"Review {label} boundary")
            districts[label] = union_all(shapes)
            continue
        if not all(g.is_valid and g.area > 0 for g in shapes):
            continue
        ref = ("w" if obj.from_way() else "r") + str(obj.orig_id())
        tags = {k: obj.tags[k] for k in KEYS + extra_keys if k in obj.tags}
        record = (dict(version=obj.version, **tags), union_all(shapes))
        (parts if is_part else buildings)[ref] = record
    check_pause()
    require(len(districts) == len(boundaries) and axis, "Missing district or Balboa geometry")
    return districts, union_all(axis), buildings, parts


def levels(tags):
    raw = tags.get("building:levels", "")
    return float(raw) if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", raw) else 0


# The two partially overlapping 9-level wings have one plausible owner each.
# Clip their mass to the parent. Keep the ambiguity in the public ledger.
REVIEW = {"w1353225819": "r18586318", "w1431075076": "w369283246"}
NESTED = {"r17591042": "w1333282769", "r17591043": "w1333282769"}


def identify(source):
    districts, axis, buildings, parts = read_pbf(source)
    held = json.loads((ROOT / "models/held.json").read_text())
    native = {key: r["id"] for r in json.loads((ROOT / "models/native.json").read_text())
              if r["native"] not in held and r["generator"] not in held
              for key in r.get("replaces", [])}
    index = STRtree([g for _, g in parts.values()])
    refs = list(parts)
    results, used, unknown, names = {}, set(), Counter(), []
    regions = list(districts)
    bounds = STRtree(list(districts.values()))
    for key, (tag, poly) in buildings.items():
        point = poly.representative_point()
        region = [regions[i] for i in bounds.query(point, predicate="within")]
        if not region:
            continue
        district = sorted(region)[0]
        selected = {}
        for i in sorted(index.query(poly, predicate="intersects")):
            p = refs[i]
            tags, g = parts[p]
            overlap = poly.intersection(g).area / g.area
            if overlap >= .98 or (REVIEW.get(p) == key and overlap > .85):
                selected[p] = (tags, g, overlap)
                used.add(p)
        count = max([levels(tag)] + [levels(t) for t, _, _ in selected.values()])
        distance = round(axis.distance(poly), 2)
        tagged = height(tag)
        if count < 6 and not (count == 0 and tagged[1] == "height" and tagged[0] >= 20):
            if not count:
                unknown[district] += 1
                if distance <= 30:
                    names.append([key, tag["version"], tag.get("name", ""), distance])
            continue
        results[key] = dict(name=tag.get("name", ""), district=district, levels=int(count) or None,
                            model=native.get(key), balboa=distance,
                            center=[round(point.x, 2), round(point.y, 2)], tags=tag,
                            parts={p: dict(tags=t, share=round(share, 4),
                                    shapes=[rings(shape) for shape in get_parts(set_precision(g, .01))
                                            if shape.geom_type == "Polygon" and shape.area > .01])
                                   for p, (t, g, share) in sorted(selected.items())})
        require(count == int(count), f"Review partial level {key}")
    unlinked = [p for p, (t, g) in parts.items() if p not in used and levels(t) >= 6 and
                len(bounds.query(g.representative_point(), predicate="within"))]
    require(not unlinked, f"Unassigned six-level parts {unlinked}")
    require(all(p in results[key]["parts"] for p, key in REVIEW.items()), "Recheck clipped wings")
    require(set(NESTED) <= set(json.loads((ROOT / "models/parts.json").read_text())["omit"]),
            "Recheck nested ownership")
    found = set()
    for path in sorted(OUT.glob("*_*.json")):
        check_pause()
        for ref, h, basis, paths in json.loads(path.read_text())["buildings"]:
            if ref not in results:
                continue
            require(ref not in found, f"Multiple anchors for {ref}")
            found.add(ref)
            results[ref].update(tile=path.stem, outline=paths, height=h, basis=basis)
    require(found == set(results), f"Missing tile for {set(results) - found}")
    return dict(pin=PIN, boundaries=DISTRICTS, clipped=REVIEW, nested=NESTED, unknown=unknown,
                waterfrontReview=sorted(names), buildings=dict(sorted(results.items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pbf", type=Path, default=PBF)
    parser.add_argument("--output", type=Path, default=ROOT / ".cache/centro-plan.json")
    args = parser.parse_args()
    data = identify(args.pbf)
    check_pause()
    args.output.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    print("Selected", len(data["buildings"]), "outlines including", len(data["nested"]), "aliases")
    print("Other outlines without usable counts", sum(data["unknown"].values()))
    print("Includes", sum(bool(r["model"]) for r in data["buildings"].values()), "released sites")


if __name__ == "__main__":
    main()
