"""Lago Miraflores terrain weights from © OpenStreetMap contributors, ODbL 1.0."""
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
from city import PBF, SHA256, osm, xy


def shoreline():
    with PBF.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA256:
            raise ValueError('Expected the pinned 26 December 2026 Panama extract')
    for a in osm.FileProcessor(PBF).with_locations().with_areas():
        if a.is_area() and not a.from_way() and a.orig_id() == 2314152:
            def coords(r):
                return [xy(n.lon, n.lat) for n in r]
            polygons = [sh.Polygon(coords(r), [coords(h) for h in a.inner_rings(r)])
                        for r in a.outer_rings()]
            if len(polygons) != 1 or a.version != 12 or len(polygons[0].interiors) != 2:
                raise ValueError('Recheck both islands and lock ties')
            return polygons[0]
    raise ValueError('Missing OSM relation 2314152')


def compile_lake(lake):
    # The terrain texture already contains the mapped shoreline. Set the
    # vertices of all intersecting 10 m triangles to the same water stage.
    # Blend on land within a further 30 m, including around the islands.
    x0, z0, x1, z1 = lake.bounds
    xs = np.arange(np.floor(x0/10)-5, np.ceil(x1/10)+6, dtype=int)*10
    zs = np.arange(np.floor(z0/10)-5, np.ceil(z1/10)+6, dtype=int)*10
    x, z = np.meshgrid(xs, zs)
    distance = sh.distance(sh.points(x, z), lake)
    f = np.clip((45-distance)/30, 0, 1)
    # Stop beneath the Miraflores gate. Preserve its independent pools.
    u = .697165*(x+7859.26)+.71691*(z+2924.85)
    v = .71691*(x+7859.26)-.697165*(z+2924.85)
    at_gate = np.maximum((-u-385)/20, (np.abs(v)-55)/25)
    f = np.minimum(f, np.clip(at_gate, 0, 1))
    weights = np.rint(100*f*f*(3-2*f)).astype(int)
    # Inclusive runs in metres. Zero weight is implicit outside the mask.
    rows = []
    for z, row in zip(zs, weights):
        runs = []
        boundaries = np.flatnonzero(np.diff(np.r_[0, row, 0]))
        for i, j in zip(boundaries, boundaries[1:]):
            if row[i]:
                runs.extend([int(xs[i]), int(xs[j-1]), int(row[i])])
        if runs:
            rows.append([int(z), *runs])
    return rows


if __name__ == '__main__':
    rows = compile_lake(shoreline())
    Path('models/lake.json').write_text(json.dumps(rows, separators=(',', ':'))+'\n')
    print(len(rows), 'Lago Miraflores weight rows')
