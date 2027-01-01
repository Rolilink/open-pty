"""A district-scale GLO-30 correction for the 50 m Open PTY base grid.

The 25 m spacing is a display interval, not new source resolution. Use the
original registered samples and a smaller support. Keep EGM2008 metres and
the existing source padding on the outside of the study area.
"""
# SPDX-License-Identifier: CC0-1.0
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from rasterio.features import rasterize
from rasterio.transform import Affine
from shapely import Point, Polygon, box, union_all

from calidonia_block import PBF, PIN, check_pause, require
from centro_inventory import read_pbf
from centro_north import MASK
from city import LAT, LON, NORTH, EAST, OUT
from district_areas import BOUNDARIES, WINDOW
from terrain import cell, DISCLAIMER, NOTICE, TERMS

ROOT = OUT.parent / "relief"
EXTENT = -16000, -42000, 32000, -6000
STEP = 25
BASE_HASH = "5f90b64baddbd9aaa1abb8e2cce21f91092c22d3f0b7d96c83f9ce3bff14377e"
# Preserved transfer and bridge transitions, relative to the unchanged base.
# District stations, Las Lajas and the northern abutments have existing
# vertical alignments. The runtime also honors every native pad and water tie.
RESERVE = ((1520, -6670, 255), (1276, -7850, 115), (1268, -8759, 126),
           (4245, -7426, 184), (-792, -12148, 162), (-3071, -21302, 45))


def original(x, z):
    """Exactly subdivide the published, SW-to-NE triangulated base."""
    desc = json.loads((ROOT / "grid.json").read_text())
    raw = (ROOT / "heights.bin").read_bytes()
    require(sha256(raw).hexdigest() == desc["sha256"] == BASE_HASH, "Recheck base heights")
    data = np.frombuffer(raw, "<u2").reshape(desc["rows"], desc["columns"])
    left, top = desc["bounds"][:2]
    col = ((x-left)/50).astype(int)
    row = ((z-top)/50).astype(int)
    nw = data[np.ix_(row, col)].astype(np.float32)
    # At the half-cell centre the NE and SW samples meet on the diagonal.
    mid = data[np.ix_(row[::2], col[1::2]+1)].astype(np.float32)
    nw[1::2, 1::2] = .5*(mid[:-1] + nw[2::2, :-2:2])
    nw[::2, 1::2] = .5*(nw[::2, :-2:2] + mid)
    nw[1::2, ::2] = .5*(nw[:-2:2, ::2] + nw[2::2, ::2])
    return nw/10


def field(raster, cols, rows):
    """Resample a small robust neighbourhood, keeping broad crests and cuts."""
    x, z = np.floor(cols).astype(int), np.floor(rows).astype(int)
    dx, dz = (cols-x).astype(np.float32), (rows-z).astype(np.float32)[:, None]
    west, east = x.min(), x.max()+1
    north, south = z.min(), z.max()+1
    require(1 <= west < east < 3599 and 1 <= north < south < 3599, "Source margin")
    shape = south-north+1, east-west+1
    high, low = (np.empty(shape, dtype=np.float32) for _ in range(2))
    for j in range(north, south+1, 100):
        check_pause()
        end = min(j+100, south+1)
        around = np.stack([raster[j+b:end+b, west+a:east+a+1]
                           for b in (-1, 0, 1) for a in (-1, 0, 1)])
        centre = around[4].copy()
        around.partition((2, 4, 6), axis=0)
        q1, median, q3 = around[2], around[4], around[6]
        # A single high pixel can be a roof. Keep consistent neighbouring
        # rises, give the lower quartile more weight near known buildings.
        limited = np.minimum(centre, q3+2)
        high[j-north:end-north] = limited*.59 + median*.29 + q1*.12
        low[j-north:end-north] = limited*.12 + median*.33 + q1*.55

    def sample(m):
        def get(di, dj):
            return m[np.ix_(z-north+dj, x-west+di)]
        return ((1-dz)*((1-dx)*get(0, 0)+dx*get(1, 0))
                + dz*((1-dx)*get(0, 1)+dx*get(1, 1)))
    return sample(high), sample(low)


def masks(source, shape):
    west, north, east, south = EXTENT
    affine = Affine(STEP, 0, west-STEP/2, 0, STEP, north-STEP/2)
    zones = read_pbf(source, BOUNDARIES, window=WINDOW)[0]
    extent = union_all(list(zones.values())).difference(MASK)
    districts = extent.intersection(box(west, north, east, south))

    def burn(shapes, touch=False):
        return rasterize(shapes, out_shape=shape, transform=affine,
                         all_touched=touch, dtype="uint8", default_value=1)

    keep = burn([districts])
    buildings = np.zeros(shape, dtype="uint8")
    water = np.zeros(shape, dtype="uint8")
    for entry in json.loads((OUT / "manifest.json").read_text())["tiles"]:
        x, z = entry["x"]*2000, entry["z"]*2000
        if not districts.intersects(box(x, z, x+2000, z+2000)):
            continue
        check_pause()
        data = json.loads((OUT / entry["file"]).read_text())
        for mask, rings in ((buildings, [p for *_, p in data["buildings"]]), (water, data["water"])):
            if rings:
                shapes = [Polygon(p[0], p[1:]) for p in rings]
                rasterize(shapes, out=mask, transform=affine, all_touched=True, default_value=1)
    anchors = list(RESERVE)
    boundaries = json.loads((OUT.parent / "north.json").read_text())["ends"]
    anchors += [(v[1], v[3], 88) for v in boundaries]
    keep[burn([Point(x, z).buffer(r) for x, z, r in anchors], True) > 0] = 0
    keep[water > 0] = 0
    # An inner transition (no outside extrapolation) also keeps contact
    # with previously shipped blocks and the clipped reservoir.
    keep[0, :] = keep[-1, :] = 0
    keep[:, 0] = keep[:, -1] = 0
    return keep, buildings


def feather(coverage, cells, expand=False):
    out = np.zeros_like(coverage, dtype=np.float32)
    op = np.maximum if expand else np.minimum
    for j in range(cells):
        pad = np.pad(coverage, 1)
        w, h = coverage.shape
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            coverage = op(coverage, pad[1+a:w+1+a, 1+b:h+1+b])
        out += coverage / cells
    return out*out*(3-2*out)


def build(source):
    x0, z0, x1, z1 = EXTENT
    x, z = np.arange(x0, x1+1, STEP), np.arange(z0, z1+1, STEP)
    base = original(x, z)
    keep, housing = masks(source, base.shape)
    # The southernmost study location is north of 9 degrees latitude.
    raster, info = cell(9)
    cols, rows = (LON+x/EAST+80)*3600, (10-LAT+z/NORTH)*3600
    land, urban = field(raster, cols, rows)
    density = feather(housing, 4, True)
    relief = land + density*(urban-land)
    # Bound urban canopy/rooftop influence. No additional height multiplier.
    raised = relief-base
    raised = np.minimum(raised, 65 - 51*density)
    delta = raised*feather(keep, 7)
    require(np.isfinite(delta).all() and (base+delta).min() >= 0, "Check DSM bounds")
    dm = np.rint(delta*10).astype("<i2")
    buf = dm.tobytes()
    record = dict(bounds=EXTENT, step=STEP, columns=len(x), rows=len(z),
                  format="signed little-endian int16 decimetres added to SW-NE base triangles",
                  baseSha256=BASE_HASH, sha256=sha256(buf).hexdigest(), bytes=len(buf),
                  changedNodes=int(np.count_nonzero(dm)), input=info, osmSha256=PIN,
                  osm="© OpenStreetMap contributors, ODbL 1.0. https://www.openstreetmap.org/copyright",
                  relations=BOUNDARIES, sourceSpacingArcSeconds=1,
                  vertical="EGM2008, metres", processing="Estimated surface before station pads and road cuts",
                  credit=NOTICE, disclaimer=DISCLAIMER, license=TERMS)
    return buf, json.dumps(record, indent=2, ensure_ascii=False)+"\n"


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--pbf", type=Path, default=PBF)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    values, meta = build(a.pbf)
    check_pause()
    for name, data in [("districts.bin", values), ("districts.json", meta.encode())]:
        dest = ROOT/name
        if a.write:
            dest.write_bytes(data)
        require(dest.read_bytes() == data, f"Check {name}")
    print("Terrain", len(values), "bytes", json.loads(meta)["changedNodes"], "adjustments")
