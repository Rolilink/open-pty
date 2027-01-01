"""Local land-cover samples. Class cells describe areas, never individual houses or species."""
# SPDX-License-Identifier: CC0-1.0
from hashlib import sha256
import json
from math import floor
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.transform import Affine
from rasterio.windows import Window
from shapely import box, LineString, Point, Polygon

from calidonia_block import check_pause, require
from city import LON, LAT, EAST, NORTH, OUT
from worldcover import FILE, SOURCE

# One symbol per 20 m cell. Uppercase T is an estimated tree position.
CLASSES = {10: "t", 20: "s", 30: "g", 40: "c", 50: "u", 60: "b", 90: "w", 95: "m"}


def read(path):
    return json.loads(Path(path).read_text())


def sample(regions):
    require(sha256(FILE.read_bytes()).hexdigest() == SOURCE["sha256"], "WorldCover revision")
    cover = {}
    names = sorted(regions)
    with rasterio.open(FILE) as src:
        require(src.shape == (36000, 36000) and src.crs.to_epsg() == 4326, "Check class grid")
        for t in read(OUT/"manifest.json")["tiles"]:
            check_pause()
            x, z = t["x"]*2000, t["z"]*2000
            cell = box(x, z, x+2000, z+2000)
            owners = [(regions[name], i+1) for i, name in enumerate(names) if regions[name].intersects(cell)]
            if not owners:
                continue
            grid = rasterize(owners, out_shape=(100, 100), transform=Affine(20, 0, x, 0, 20, z),
                             dtype="uint8")
            if not grid.any():
                continue
            lon = LON + (x+10+20*np.arange(100)) / EAST
            lat = LAT - (z+10+20*np.arange(100)) / NORTH
            c = np.floor((lon-src.transform.c)/src.transform.a).astype(int)
            r = np.floor((lat-src.transform.f)/src.transform.e).astype(int)
            require(min(c) >= 0 and min(r) >= 0 and max(c) < src.width and max(r) < src.height,
                    "Expected full class coverage")
            raw = src.read(1, window=Window(c.min(), r.min(), np.ptp(c)+1, np.ptp(r)+1))
            codes = raw[np.ix_(r-r.min(), c-c.min())]
            key = f"{t['x']}_{t['z']}"
            cover[key] = (grid, codes)
    return cover


def corridors(cover):
    """A coarse, expanded built-up mask for streets without house outlines."""
    occupied = set()
    for key, (grid, codes) in cover.items():
        x, z = map(int, key.split("_"))
        for row, col in zip(*np.where((grid != 0) & (codes == 50))):
            occupied.add((x*25+int(col)//4, z*25+int(row)//4))
    return occupied


def publish(cover, regions, layers, totals, barriers):
    # Screen canopy estimates against the released roads, roofs, transit
    # features, sports areas, existing woodland and new street furniture.
    names = sorted(regions)
    blocked = {}
    for key in cover:
        blocked[key] = []
    def add(g):
        x, z, u, v = g.bounds
        for a in range(floor(x/2000), floor(u/2000)+1):
            for b in range(floor(z/2000), floor(v/2000)+1):
                if (key := f"{a}_{b}") in blocked:
                    blocked[key].append(g)
    for g in barriers:
        add(g.buffer(5, quad_segs=2))
    for group in list(layers.values()):
        for layer in group.values():
            for _, x, z, *_ in layer["items"]:
                add(Point(x, z).buffer(7, quad_segs=2))
    for key in cover:
        check_pause()
        data = read(OUT/(key+".json"))
        for _, w, _, line in data["roads"]:
            if len(line) > 1:
                add(LineString(line).buffer(8+w*.5, quad_segs=2))
        for paths in [p for *_, p in data["buildings"]] + data["water"]:
            add(Polygon(paths[0], paths[1:]).buffer(7, quad_segs=2))
    for records in read(OUT.parent / "corridors.json").values():
        for _, _, width, line in records:
            if width and len(line)>1:
                add(LineString(line).buffer(10+abs(width)*.5, quad_segs=2))
    for f in ("west","crossings"):
        for rows in read(OUT.parent / (f+".json"))["wood"]["tiles"].values():
            for x,z,r,_ in rows:
                add(Point(x,z).buffer(6+r/10, quad_segs=2))
    for key in cover:
        check_pause()
        for folder in ("avenidas","north","pacora","woodland"):
            f = OUT.parent / folder / (key+".json")
            if f.exists():
                for x,z,r,_ in read(f):
                    add(Point(x,z).buffer(6+r/10, quad_segs=2))
    for key, (grid, codes) in sorted(cover.items()):
        check_pause()
        a, b = map(int, key.split("_"))
        x, z = a*2000, b*2000
        clear = (rasterize(blocked[key], out_shape=(100,100), all_touched=True,
                 transform=Affine(20,0,x,0,20,z), dtype="uint8")==0
                 if blocked[key] else np.ones((100,100),dtype=bool))
        letters = np.full(grid.shape, b".", dtype="S1")
        for k, v in CLASSES.items():
            letters[codes==k] = v
        # Thin the canopy deterministically. Confirm every trunk in class 10
        # and never duplicate already modeled woodland or curbside objects.
        row, col = np.indices((100,100), dtype=np.int64)
        seed = (row+100*b)*73856093 ^ (col+100*a)*19349663
        selected = ((seed ^ (seed >> 13)) % 7) == 0
        letters[(codes==10) & clear & selected] = "T"
        for i, name in enumerate(names):
            if not np.any(grid == i+1):
                continue
            layer = np.where(grid == i+1, letters, b".")
            runs = []
            for j, line in enumerate(layer):
                raw = line.tobytes().decode("ascii")
                if only := raw.strip("."):
                    runs.append([j, raw.index(only), only])
            if runs:
                layers[name][key]["cover"] = runs
                totals[name]["coverCells"] += int((layer != b".").sum())
                totals[name]["canopy"] += int((layer == b"T").sum())
