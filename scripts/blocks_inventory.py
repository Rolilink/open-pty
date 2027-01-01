"""Build the reproducible quick-pass queue. Read only the pinned local OSM extract."""
# SPDX-License-Identifier: CC0-1.0
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
import subprocess
from pathlib import Path

from shapely import LineString, Polygon, STRtree, get_parts, set_precision
from shapely.ops import nearest_points

from calidonia_block import PIN, PBF, ROOT, check_pause, require
from centro_inventory import DISTRICTS, NESTED, REVIEW, levels, read_pbf
from city import OUT, rings
import centro_north as north
import district_areas as outer

AREAS = {**{k:v for k,v in north.AREAS.items()
            if (ROOT / f"evidence/blocks/{k}.json").exists()},
         **{k:v for k,v in outer.AREAS.items()
            if (ROOT / f"evidence/blocks/{k}.json").exists()},
         "centro": ("Calidonia", "Bella Vista"), "francisco": ("San Francisco",),
         "calidonia": ("Calidonia",),
         "bella-vista": ("Bella Vista",),
         "costa-este": ("Juan Díaz", "Parque Lefevre")}
# A reproducible study window, not an administrative neighborhood boundary.
# Includes the eastern waterfront, highway junctions and industrial approaches.
COSTA_BOX = (3720, -5960, 7560, -3200)
# Two ways share identical exterior geometry. Use the ID retained by city.py.
ALIASES = {"w596680787": "w226292339", "w853871018": "w386082248"}
# Legacy western queue only. Later study areas include every valid outline.
CONTEXT = {"yes", "apartments", "commercial", "hotel", "office", "residential",
           "college", "university", "dormitory", "retail", "public", "civic",
           "government", "hospital", "school", "mixed_use", "bank", "detached"}


def read(name):
    return json.loads((ROOT / name).read_text())


def owned():
    covered = set(NESTED)
    for name in ("centro", "streets"):
        covered.update(read("models/" + name + ".json")["sites"])
    covered.add(read("models/frontages/hilton.json")["ref"])
    held = read("models/held.json")
    for model in read("models/native.json"):
        if model["native"] not in held and model["generator"] not in held:
            covered.update(model.get("replaces", []))
            covered.update(model.get("coveredParts", []))
    # These are already modeled by the transport and waterfront generators.
    covered.update(read("models/parts.json")["sites"])
    covered.update(read("public/avenidas.json").get("roofs", {}))
    covered.update({"w179141198", "w179183849", "w360123295", "w533186431",
                    "w533186433", "w661612253"})
    script = "import {platformIds} from './src/metro.js'; console.log(JSON.stringify([...platformIds]))"
    covered.update(json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", script], cwd=ROOT)))
    return covered


def anchors_and_roads(keys, window=None, islands=None):
    anchors, roads = {}, []
    for path in sorted(OUT.glob("*_*.json")):
        check_pause()
        tile = json.loads(path.read_text())
        for ref, h, basis, paths in tile["buildings"]:
            if ref in keys:
                if window is not None and not window.covers(Polygon(paths[0], paths[1:]).representative_point()):
                    continue
                if ref in anchors and islands is not None and ref == "r17664860":
                    # Paris has two detached outer rings in one relation.
                    # Preserve both as disjoint meshes under a single site.
                    first = anchors[ref]
                    require(first[:3] == (path.stem,h,basis) and ref not in islands,
                            f"Check tile, levels and island count for {ref}")
                    require(Polygon(first[3][0],first[3][1:]).disjoint(Polygon(paths[0],paths[1:])),
                            f"Check intersecting outer rings for {ref}")
                    islands[ref] = [paths]
                    continue
                require(ref not in anchors, f"Non-unique anchor {ref}")
                anchors[ref] = (path.stem, h, basis, paths)
        for _, _, bridge, line in tile["roads"]:
            if not bridge and len(line) >= 2:
                roads.append(LineString(line))
    return anchors, STRtree(roads)


def costa_este(point):
    x0, z0, x1, z1 = COSTA_BOX
    return x0 <= point.x < x1 and z0 <= point.y < z1


def select(area, point, district):
    if district not in AREAS[area]:
        return False
    if area == "costa-este":
        return costa_este(point)
    return True


def scan(source, area):
    boundaries = {**DISTRICTS, 11378663: "Juan Díaz"} if area == "costa-este" else DISTRICTS
    islands = {}
    belt = area in north.AREAS
    if belt:
        boundaries = north.BOUNDARIES
    extension = area in outer.AREAS
    options = {}
    if extension:
        boundaries = outer.BOUNDARIES
        options = dict(window=outer.WINDOW, extra_keys=outer.FEATURES)
    districts, axis, buildings, parts = read_pbf(source, boundaries, **options)
    # Some OSM buildings are also labeled as parts, without a containing
    # building. If the city layer owns their footprint, give it a full asset.
    if area != "centro":
        standalone = {"w581437551", "w495835278", "w560133160", "r17956163",
                      "r17956206", "r17956935", "r17956936", "r17958867"}
        for ref in standalone:
            if ref in parts:
                buildings[ref] = parts.pop(ref)
    release = owned()
    # The original Centro release remains reproducible. Its owned outlines
    # are never generated a second time by a neighborhood completion pass.
    if area in {"calidonia", "bella-vista"}:
        release.update(read("models/blocks/centro.json")["sites"])
    if belt:
        for prior in north.EARLIER:
            release.update(read("models/blocks/" + prior + ".json")["sites"])
        # Anchor first. This resolves duplicate aliases the same way as the
        # released city tile and preserves standalone building:part features.
        # Scan only candidate districts in this package. Include boundary
        # offices explicitly where the administrative ring has a hole.
        keys = set()
        for dataset in (buildings, parts):
            for ref, (_, geom) in dataset.items():
                if (ref in north.OFFICES or any(districts[name].intersects(geom)
                                               for name in north.AREAS[area])):
                    keys.add(ref)
        anchors, roads = anchors_and_roads(keys, north.MASK, islands)
        targets = {ref: (name, pt) for ref, name, batch, pt in north.select(anchors, districts)
                   if batch == area}
        for ref in targets.keys() & parts.keys():
            buildings[ref] = parts.pop(ref)
    if extension:
        # Older batches, including the first Victoriano Lorenzo pass and
        # native station models, retain ownership. The new packages share a
        # point classifier, so their generation order is immaterial.
        for prior in (*north.EARLIER, *north.AREAS):
            release.update(read("models/blocks/" + prior + ".json")["sites"])
        locate = outer.classifier(districts)
        joined = buildings | parts
        window = districts[outer.AREAS[area][0]]
        for name in outer.AREAS[area][1:]:
            window = window.union(districts[name])
        anchors, roads = anchors_and_roads(joined, window, islands)
        targets = {}
        for ref, (_, _, _, paths) in anchors.items():
            point = Polygon(paths[0], paths[1:]).buffer(0).representative_point()
            district = locate(point)
            if district not in outer.AREAS[area]:
                continue
            targets[ref] = (district, point)
            if ref in parts:
                buildings[ref] = parts.pop(ref)
    ids = list(parts)
    shapes = STRtree([p for _, p in parts.values()])
    names = list(districts)
    index = STRtree(list(districts.values()))
    inputs = {}
    aliases = {}
    for ref, (tags, geom) in buildings.items():
        if belt or extension:
            if ref in targets:
                district, point = targets[ref]
                inputs[ref] = (district, tags, geom, point)
            continue
        point = geom.representative_point()
        regions = sorted(names[i] for i in index.query(point, predicate="within"))
        if not regions or not select(area, point, regions[0]):
            continue
        if ref in ALIASES:
            other = ALIASES[ref]
            require(buildings[other][1].exterior.equals(geom.exterior), f"Check duplicate {ref}")
            aliases[ref] = other
            continue
        if ref not in NESTED:
            inputs[ref] = (regions[0], tags, geom, point)
    if not (belt or extension):
        anchors, roads = anchors_and_roads(inputs)
    counts, chosen = defaultdict(Counter), {}
    register = f"evidence/blocks/{area}.json"
    notes = read(register)["sites"]
    for ref, (district, tags, geom, point) in sorted(inputs.items()):
        if len(chosen) % 200 == 0:
            check_pause()
        parts_here = {}
        for i in sorted(shapes.query(geom, predicate="intersects")):
            p = ids[i]
            tag, shape = parts[p]
            share = shape.intersection(geom).area / shape.area
            if share >= .98 or (REVIEW.get(p) == ref and share > .85):
                parts_here[p] = tag, shape, share
        n = max([levels(tags)] + [levels(tag) for tag, _, _ in parts_here.values()])
        if ref == "w1433928615":
            # Plaza España I. The only level tag belongs to the podium.
            # The residential shaft and the parent carry no measured height.
            require(not levels(tags) and n == 2
                    and set(parts_here) == {"w1433928614", "w1433928616"}
                    and not levels(parts_here["w1433928614"][0])
                    and levels(parts_here["w1433928616"][0]) == 2,
                    "Review the Plaza España shaft and base")
            n = 0
        require(n == int(n), f"Check fractional level {ref}")
        require(ref in anchors, f"Missing city anchor {ref}")
        tile, h, basis, outline = anchors[ref]
        count = counts[district]
        if area == "centro" and 0 < n < 3:
            count["below"] += 1
            continue
        if ref in release:
            count["priorTagged" if n >= 3 else "priorOther"] += 1
            continue
        if n >= 3:
            category = "tagged"
        elif n:
            category = "low"
        elif basis == "height" and h >= 9:
            category = "height"
        elif ref in notes and "estimate" in notes[ref]:
            require(basis == "type", f"Preserve the tagged height of {ref}")
            h, basis, category = notes[ref]["estimate"], "visual estimate", "observed"
        elif basis == "type" and tags["building"] in CONTEXT and geom.area >= 60:
            # Keep the existing type estimate, including when it looks too low.
            # Explicitly exclude these from the three-plus-storey denominator.
            category = "context"
        elif area == "centro":
            count["unresolved"] += 1
            continue
        else:
            category = "heightLow" if basis == "height" else "context"
        count[category] += 1
        row = dict(name=tags.get("name", ""), tags=tags, levels=int(n) or None,
                   district=district, category=category, model=None, tile=tile,
                   balboa=round(axis.distance(geom), 2), outline=outline, height=h, basis=basis,
                   center=[round(point.x, 2), round(point.y, 2)],
                   parts={p: dict(tags=t, share=round(share, 4),
                          shapes=[rings(g) for g in get_parts(set_precision(shape, .01))
                                  if g.geom_type == "Polygon" and g.area > .01])
                          for p, (t, shape, share) in sorted(parts_here.items())})
        if ref in islands:
            require(not row["parts"] and geom.geom_type=="MultiPolygon" and len(geom.geoms)==2,
                    f"Split or recalculate the parts for {ref}")
            row["otherOutlines"] = islands[ref]
        if belt or extension or area in {"calidonia", "bella-vista"}:
            row["neighborhood"] = area
        if ref in notes:
            row["observed"] = dict(register=register, **notes[ref])
        street = roads.geometries[roads.nearest(point)]
        target = nearest_points(point, street)[1]
        row["street"] = row.get("observed", {}).get("view", [round(target.x, 2), round(target.y, 2)])
        chosen[ref] = row
    require(set(notes) <= set(chosen), f"Outdated observations {set(notes) - set(chosen)}")
    return dict(pin=PIN, area=area, boundaries={k:v for k,v in boundaries.items() if v in AREAS[area]},
                aliases=aliases, nested={}, counts=dict(sorted(counts.items())), buildings=chosen,
                **({"window": COSTA_BOX} if area == "costa-este" else {}),
                **({"windowRing": north.OUTLINE} if belt else {}))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("area", choices=AREAS)
    parser.add_argument("--pbf", type=Path, default=PBF)
    args = parser.parse_args()
    plan = scan(args.pbf, args.area)
    check_pause()
    out = ROOT / ".cache/blocks" / (args.area + "-plan.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(len(plan["buildings"]), "buildings", plan["counts"])
