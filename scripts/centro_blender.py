"""Construct editable Centro meshes in Blender and bake the same faces for the map.

Run with bpy and Shapely 2.1. This consumes an audited local plan, never imagery.
Coordinates in the published tiles are integer centimetres relative to each centre.
"""
# SPDX-License-Identifier: CC0-1.0
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
from math import hypot
from os import environ
import argparse
import json
import re

import bpy
from shapely import (Polygon, constrained_delaunay_triangles, get_parts, set_precision,
                     union_all, make_valid)
from shapely.ops import orient, polygonize

ROOT = Path(__file__).resolve().parents[1]
OLD = json.loads((ROOT / "models/parts.json").read_text())
PIN = "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"


def check():
    for p in (ROOT / ".cache/PAUSE", Path(environ.get("OPEN_PTY_PAUSE", ".cache/PAUSE"))):
        if p.exists() or p.is_symlink():
            raise SystemExit("Paused")


def number(value):
    raw = str(value or "").strip().removesuffix("m").strip()
    return float(raw) if re.fullmatch(r"\d+(\.\d+)?", raw) else 0


def cap_paths(shape):
    return [[[round(x, 2), round(y, 2)] for x, y in ring.coords[:-1]]
            for ring in [shape.exterior, *shape.interiors]]


def make_poly(paths):
    poly = Polygon(paths[0], paths[1:])
    if not poly.is_valid:
        poly = union_all(pieces(make_valid(poly)))
    return set_precision(poly, .01)


def pieces(shape):
    return [p for p in get_parts(shape) if p.geom_type == "Polygon" and p.area > .00005]


def surfaces(ref, row):
    """Visible roofs and walls. Preserve previously audited terraces verbatim."""
    if ref in OLD["sites"]:
        return OLD["sites"][ref], "reviewed"
    outer = make_poly(row["outline"])
    layers = {ref: (row["height"], row["basis"], 0, outer)}
    for key, part in row["parts"].items():
        tags = part["tags"]
        floors = number(tags.get("building:levels"))
        # Las Olas maps a two-level podium covering the entire envelope and
        # one shaft without a count. Assign the parent's ten levels to that shaft.
        if key == "w1317288342":
            if ref != "w1317288341" or row["levels"] != 10 or floors:
                raise ValueError("Review Las Olas attribution")
            floors = row["levels"]
        h = number(tags.get("height"))
        top = h or round(3.2 * floors, 2)
        source = "height" if h else "levels"
        if key == "w1433928614" and row["basis"] == "visual estimate":
            if ref!="w1433928615" or h or floors:
                raise ValueError("Check the measured Plaza España part")
            top, source = row["height"], "visual estimate"
        if not h and row["basis"] == "height" and row["levels"] == floors:
            top, source = row["height"], "height"
        base = number(tags.get("min_height")) or round(3.2 * number(tags.get("building:min_level")), 2)
        if top <= base:
            continue
        clip = outer.intersection(union_all([make_poly(p) for p in part["shapes"]]))
        patch = union_all(pieces(clip))
        if patch.area > .01:
            layers[key] = top, source, base, patch
    # Use the mapped parts on their actual cells. The outline fills gaps.
    # A max-level parent surrounding a fully mapped podium is not an extra tower.
    roofs, walls, edges = defaultdict(list), defaultdict(list), defaultdict(list)
    area = 0
    lines = union_all([v[3].boundary for v in layers.values()])
    for cell in polygonize(lines):
        point = cell.representative_point()
        if not outer.covers(point):
            continue
        active = [k for k, v in layers.items() if k != ref and v[3].covers(point)]
        # In the Condado blocks the podium edge and parent can differ by
        # centimetres over a full frontage. Never raise such a sliver to
        # the parent's 34 floors. Restrict the wider tolerance to reviewed
        # parts and keep any footprint with a usable interior unchanged.
        seam = (not active and row.get("observed",{}).get("stack")
                and row["observed"].get("region")=="condado-sur"
                and cell.area<4 and cell.buffer(-.064).is_empty)
        if not active and len(layers) > 1 and (cell.area < .2 or seam):
            # Rounding a shared edge can create narrow residual cells. Use
            # the longest common boundary rather than a needle of parent roof.
            neighbors = [(x[3].boundary.intersection(cell.boundary).length, k)
                         for k, x in layers.items() if k != ref]
            distance, key = max(neighbors)
            if distance:
                active = [key]
        winner = max(active, key=lambda k: (layers[k][0], k)) if active else ref
        h, _, base, _ = layers[winner]
        if base:
            lower = [layers[k][0] for k in active if k != winner]
            # Preserve the explicit undercroft at the shopping centre.
            if max(lower or [0]) >= base or (row["height"] == base):
                base = 0
        roofs[winner].append(cell)
        area += cell.area
        cell = orient(cell, sign=1)
        for loop in [cell.exterior, *cell.interiors]:
            for a, b in zip(loop.coords, loop.coords[1:]):
                edges[tuple(sorted((a, b)))].append((winner, a, b, h, base))
    if abs(area - outer.area) > max(.08, outer.area * .0005):
        raise ValueError((ref, "partition area", area, outer.area))
    for pair in edges.values():
        if len(pair) > 2:
            raise ValueError((ref, "overlapping cells"))
        for i, (key, a, b, top, start) in enumerate(pair):
            other = pair[1-i] if len(pair) == 2 else None
            lower = max(start, other[3] if other else 0)
            if other and other[4] > start:
                walls[key].append([*a, *b, start, min(top, other[4])])
            if top > lower:
                walls[key].append([*a, *b, lower, top])
    result = []
    for key in sorted(roofs):
        top, src, base, _ = layers[key]
        caps = [cap_paths(p) for p in pieces(union_all(roofs[key]))]
        result.append([key, top, src, base, caps, walls[key]])
    return result, "stepped" if len(layers) > 1 else "outline"


def colors(ref, tags):
    kind = tags["building"]
    office = kind in {"office", "commercial", "government", "civic", "hospital", "public"}
    seed = int(ref[1:])
    if office:
        body = [0x88acb9, 0x839eac, 0xadc7ca, 0x89a3b4][seed % 4]
    else:
        body = [0xe7e0d2, 0xdce5e2, 0xd2dddf, 0xe9dfc9, 0xddd6ca, 0xc4d3d6][seed % 6]
    if kind == "construction":
        body = 0xb0aca0
    def tagged(field, fallback):
        text = tags.get(field, "")
        return int(text[1:], 16) if re.fullmatch("#[0-9A-Fa-f]{6}", text) else fallback
    return [tagged("building:colour", body), tagged("roof:colour", 0xc2c3ba),
            0xe8e5d9 if not office else 0xc5d8d7,
            [0x557183, 0x788f90, 0x927b68, 0x596e73][seed % 4], 0x556571]


def cm(v):
    return round(v * 100)


class Builder:
    def __init__(self, ref, row):
        self.ref, self.row = ref, row
        self.x, self.z = row["center"]
        self.vertices, self.faces, self.faces_meta, self.vertex_ids = [], [], [], {}
        self.groups = []
        self.palette = colors(ref, row["tags"])

    def face(self, slot, points):
        ids = []
        for x, z, y in points:
            key = (cm(x - self.x), cm(z - self.z), cm(y))
            if key not in self.vertex_ids:
                self.vertex_ids[key] = len(self.vertices)
                self.vertices.append((key[0] / 100, -key[1] / 100, key[2] / 100))
            ids.append(self.vertex_ids[key])
        if len(set(ids)) < len(ids):
            return
        self.faces.append(ids)
        self.faces_meta.append(slot)

    def roof(self, poly, h, slot=1, down=False):
        for tri in pieces(constrained_delaunay_triangles(poly)):
            # South-positive coordinates are mirrored on Blender's north axis.
            points = list(orient(tri, sign=1 if down else -1).exterior.coords)[:-1]
            self.face(slot, [(x, z, h) for x, z in points])

    def wall(self, a, b, c, d, base, top, slot=0):
        if top > base + .001:
            self.face(slot, [(a,b,base), (a,b,top), (c,d,top), (c,d,base)])

    def trim(self, wall, start, end, bottom, top, depth, material, ends=True):
        a, b, c, d = wall[:4]
        length = hypot(c-a, d-b)
        u, v = (c-a)/length, (d-b)/length
        x, z = a + u*start, b + v*start
        y, w = a + u*end, b + v*end
        X, Z = x + v*depth, z - u*depth
        Y, W = y + v*depth, w - u*depth
        self.wall(X, Z, Y, W, bottom, top, material)
        self.face(material, [(x,z,top), (y,w,top), (Y,W,top), (X,Z,top)])
        self.face(4, [(x,z,bottom), (X,Z,bottom), (Y,W,bottom), (y,w,bottom)])
        if ends:
            self.wall(x, z, X, Z, bottom, top, material)
            self.wall(Y, W, y, w, bottom, top, material)

    def details(self, edges, height, floors, reduced):
        # A few real shadow breaks survive at block scale. Keep decoration
        # separate from the OSM envelope and never exceed the tagged roof.
        seed = int(self.ref[1:])
        use = self.row["tags"]["building"]
        office = use in ("commercial", "office", "hospital", "government", "civic")
        height_step = height / floors if floors else 3.2
        ranked = sorted(edges, key=lambda e: hypot(e[2]-e[0], e[3]-e[1]), reverse=True)
        for j, edge in enumerate(ranked[:4]):
            a, b, c, d, start, end = edge
            length = hypot(c - a, d - b)
            end = min(end, reduced)
            if length < 4 or end - start < 5:
                continue
            pad = min(.4, length * .045)
            self.trim(edge, pad, length-pad, end-.42, end-.04, .28, 2)
            if end - start < 10:
                continue
            if start < .01:
                self.trim(edge, pad, length-pad, height_step-.12, height_step+.17, .33, 3)
            if length < 5.5 or end-start < 9:
                continue
            # Push piers out from the window plane. Changing both widths and
            # the number of bays avoids stretching a pattern across a block.
            step = 4.1 if office else 4.8 + (seed % 4)*.53
            count = min(9, max(2, round(length/step)))
            low = max(start+.08, height_step+.2)
            high = end-.46
            if high < low+.5:
                continue
            span = (length - 2*pad)/count
            depth = .46 if office else .59
            if use == "construction":
                depth = .28
            for k in range(count+1):
                middle = pad + k*span
                half = min(span*.12, .17 if office else .28)
                if k in (0, count):
                    half = min(pad*.87, half*1.6)
                color = 3 if k>0 and k<count and (k+seed)%4==0 else 2
                self.trim(edge, middle-half, middle+half, low, high, depth, color)
            if j<2 and count>=3:
                # Recessed curtain-wall joint down one bay.
                t = pad + span*(1+(seed % (count-2)))
                width = min(span*.3,1.07)
                self.trim(edge, t-width, t+width, low, high, .16, 3)
            if office or use == "construction":
                every = max(1, int((end-start)/height_step/7))
            else:
                every = max(2, int((end-start)/height_step/9))
            for n in range(every, 100, every):
                y = height_step*(round(start/height_step)+n)
                if y > high-.6:
                    break
                if y < low+.45:
                    continue
                # Exposed soffit, projecting slab and a hip-height guard
                # across the residential bays. No extra storeys are added.
                left, right = pad*.55, length-pad*.55
                if not office and count>3 and j<2:
                    if (j+seed)%2:
                        left += span
                    else:
                        right -= span
                reach = .64 if office or use == "construction" else .96
                self.trim(edge, left, right, y-.20, y+.09, reach, 2)
                if reach > .8 and y+.88 < high:
                    a1, b1 = a + (c-a)*left/length, b + (d-b)*left/length
                    a2, b2 = a + (c-a)*right/length, b + (d-b)*right/length
                    u, v = (c-a)/length, (d-b)/length
                    self.wall(a1+v*.81,b1-u*.81,a2+v*.81,b2-u*.81,y+.09,y+.73,3)
                    self.wall(a1+v*.81,b1-u*.81,a2+v*.81,b2-u*.81,y+.73,y+.83,2)
            if j == 0 and start < .01 and 2.5 < height_step < 6:
                width = min(4.8, length*.54)
                self.trim(edge, (length-width)/2, (length+width)/2, .07,
                          height_step-.18, .09, 4)

    def build(self):
        sections, method = surfaces(self.ref, self.row)
        max_h = max(section[1] for section in sections)
        for key, h, basis, base, caps, walls in sections:
            tags = self.row["tags"] if key == self.ref else self.row["parts"].get(key, {}).get("tags", {})
            floors = OLD["storeys"].get(key) or number(tags.get("building:levels")) or None
            if key == "w1317288342":
                floors = self.row["levels"]
            # A recessed crown and roof service enclosure fit inside the
            # mapped envelope. Leave previously audited roof steps intact.
            polys = [make_poly(p) for p in caps]
            crown = None
            if method == "outline" and h >= 17 and polys:
                inset = max(polys, key=lambda p: p.area).buffer(-2.5, join_style="mitre")
                eligible = [p for p in pieces(inset) if p.area >= 20]
                if eligible:
                    inner = max(eligible, key=lambda p: p.area)
                    centre = inner.representative_point()
                    r = min(6.4, centre.distance(inner.boundary) * .72)
                    if r >= 1.4:
                        boundary = max(polys, key=lambda p: p.area).convex_hull.exterior.coords
                        a, b = max(zip(boundary, boundary[1:]),
                                   key=lambda segment: hypot(segment[1][0] - segment[0][0],
                                                             segment[1][1] - segment[0][1]))
                        u, v = b[0]-a[0], b[1]-a[1]
                        scale = r / hypot(u, v)
                        u, v = u*scale, v*scale
                        crown = [(centre.x+i*u-j*v*.68, centre.y+i*v+j*u*.68)
                                 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            top = h - 1.55 if crown else h
            for p in polys:
                for poly in pieces(p):
                    self.roof(poly, top)
            for a,b,c,d,lo,hi in walls:
                self.wall(a,b,c,d,lo,min(hi, top))
            if crown:
                for i, (a, b) in enumerate(crown):
                    self.wall(a, b, *crown[(i+1)%4], top, h, 3)
                self.roof(Polygon(crown), h, 2)
            self.details(walls, h, floors, top)
            self.groups.append([key, h, basis, base, floors, len(self.faces)])
        if not self.faces:
            raise ValueError(self.ref)
        return method, max_h

    def bake(self, ground, toe):
        method, peak = self.build()
        mesh = bpy.data.meshes.new(self.ref)
        points = [(x, y, round(toe-ground, 2) if z == 0 else z) for x,y,z in self.vertices]
        mesh.from_pydata(points, [], self.faces)
        if mesh.validate(verbose=True):
            raise ValueError((self.ref, "invalid mesh"))
        if len(mesh.polygons) != len(self.faces_meta):
            raise ValueError(self.ref)
        for rgb in self.palette:
            title = f"Panamá {rgb:06x}"
            mat = bpy.data.materials.get(title)
            if not mat:
                mat = bpy.data.materials.new(title)
                mat.diffuse_color = [((rgb >> shift & 255) / 255)**2.2 for shift in (16,8,0)] + [1]
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.faces_meta)
        mesh.update()
        obj = bpy.data.objects.new(self.ref, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.location = self.x, -self.z, ground
        obj["osm"] = self.row.get("anchor",self.ref)
        if "anchor" in self.row:
            obj["local_id"] = self.ref
            obj["display_name"] = self.row["name"]
        else:
            obj["name_osm"] = self.row["name"]
        obj["district"] = self.row["district"]
        obj["attribution"] = "© OpenStreetMap contributors / ODbL 1.0"
        obj["height_m"] = peak
        if self.row["levels"]:
            obj["osm_levels"] = self.row["levels"]
        obj["note"] = "Illustrative finishes. See CENTRO.md for the terrain and height basis."
        # Read back Blender's stored vertices and material IDs. Geometry in
        # the app and editable scene must have the very same topology.
        vertices = [[cm(v.co.x), -cm(v.co.y), cm(v.co.z)] for v in mesh.vertices]
        faces = [[p.material_index, *p.vertices] for p in mesh.polygons]
        if max(t[2] for t in vertices) != cm(peak):
            raise ValueError((self.ref, "bad height"))
        return dict(ground=ground, center=self.row["center"], name=self.row["name"], levels=self.row["levels"],
                    palette=self.palette, groups=self.groups, vertices=vertices, faces=faces), method


def save_json(path, obj):
    check()
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")
    return sha256(path.read_bytes()).hexdigest()


def run(write, save, group="centro", builder=Builder):
    if group not in ("centro","streets","frontages") and not re.fullmatch(r"blocks/[a-z][a-z-]{1,48}", group):
        raise ValueError(group)
    check()
    data = json.loads((ROOT / f".cache/{group}-plan.json").read_text())
    if data["pin"] != PIN:
        raise ValueError("Unexpected plan")
    grade = json.loads((ROOT / f".cache/{group}-grades.json").read_text())
    export = ROOT / f"public/{group}" if write else ROOT / f".cache/{group}-output"
    export.mkdir(exist_ok=True, parents=True)
    bundle = ROOT / f".cache/{group}-scenes"
    if save:
        bundle.mkdir(exist_ok=True, parents=True)
    tiles = defaultdict(list)
    ledger = {}
    # Apply enhancements to the original owner. Both renderers keep using
    # the existing streamed tile, including after a full regeneration.
    from detail_blocks import refinements, refine
    upgrades = refinements(group, data["buildings"])
    skipped = data["nested"]
    for key, row in data["buildings"].items():
        if key in skipped:
            continue
        entry = {k:row[k] for k in ["name", "district", "balboa", "levels", "model", "tile"]}
        entry.update(version=row["tags"]["version"], kind=row["tags"]["building"],
                     parts={p:r["tags"]["version"] for p,r in row["parts"].items()})
        if group.startswith("blocks/"):
            entry.update(basis=row["basis"], category=row["category"])
        if "observed" in row:
            entry["observed"] = row["observed"]
        ledger[key] = entry
        if not row["model"]:
            tiles[row["tile"]].append(key)
    summary = Counter()
    catalog = {}
    for tile in sorted(tiles):
        check()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.name = group.title() + " " + tile
        scene.unit_settings.system = "METRIC"
        scene["notice"] = "© OpenStreetMap contributors / ODbL 1.0. See CENTRO.md and TERRAIN.md."
        meshes = {}
        for key in tiles[tile]:
            check()
            if key in upgrades:
                building, ledger[key]["study"] = refine(key, data["buildings"][key], upgrades[key])
            else:
                building = builder(key, data["buildings"][key])
            try:
                result, method = building.bake(*grade[key])
                if key in upgrades:
                    bpy.data.objects[key]["note"] = ledger[key]["study"]["reason"]
                elif group.startswith("blocks/"):
                    bpy.data.objects[key]["note"] = "Quick model. Estimated relief and grade. See BLOCKS.md."
                if group == "frontages":
                    anchor = data["buildings"][key]["anchor"]
                    result["reference"] = ledger[key]["reference"] = anchor
                if group == "streets":
                    bpy.data.objects[key]["note"]="Illustrative finishes and relief. See STREETS.md for evidence and grade."
            except Exception:
                print("Failed", key, flush=True)
                raise
            meshes[key] = result
            summary[method] += 1
            ledger[key].update(method=method, peak=max(g[1] for g in result["groups"]))
        faces = sum(len(f)-3 for m in meshes.values() for f in m["faces"])
        digest = save_json(export / (tile + ".json"), meshes)
        catalog[tile] = dict(buildings=len(meshes), triangles=faces, sha256=digest)
        if save:
            path = bundle / (tile + ".blend")
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, check_existing=False)
            bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
            if set(bpy.context.scene.objects.keys()) != set(meshes):
                raise ValueError(tile)
            for obj in bpy.context.scene.objects:
                baked = meshes[obj.name]
                if [[cm(v.co.x), -cm(v.co.y), cm(v.co.z)] for v in obj.data.vertices] != baked["vertices"]:
                    raise ValueError((obj.name, "positions"))
                if [[p.material_index, *p.vertices] for p in obj.data.polygons] != baked["faces"]:
                    raise ValueError((obj.name, "topology"))
    index = {k:v for k,v in data.items() if k != "buildings"}
    index.update(source="https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf",
                 attribution="© OpenStreetMap contributors", license="ODbL-1.0",
                 tiles=catalog, sites=ledger)
    manifest = ROOT / f"models/{group}.json" if write else export / f"{group}.json"
    if not write:
        manifest = export / (Path(group).name + ".json")
    manifest.parent.mkdir(exist_ok=True, parents=True)
    save_json(manifest, index)
    if write and group.startswith("blocks/"):
        keys = ROOT / "src/block-tiles.json"
        layers = json.loads(keys.read_text()) if keys.exists() else {}
        layers[Path(group).name] = sorted(catalog)
        save_json(keys, dict(sorted(layers.items())))
    print("Blender", bpy.app.version_string, "buildings", sum(summary.values()), "tiles", len(tiles))
    print("Methods", dict(summary), "triangles", sum(t["triangles"] for t in catalog.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Publish geometry and ledger into the worktree")
    parser.add_argument("--save", action="store_true", help="Save and reopen local editable .blend tiles")
    args = parser.parse_args()
    run(args.write, args.save)
