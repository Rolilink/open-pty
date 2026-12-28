"""Resample the two public Copernicus GLO-30 cells to a shared 50 m grid."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import rasterio

from city import EAST, NORTH, LAT, LON, OUT

HASHES = {
    8:'a6de73ee056d78eb1697358f34a17cbd89edcd66318743b2d60e63266a33fd6c',
    9:'3f680f7b6fdf15f10182c5d869024e74a2eeb3bb4981f50a792f59f884283215'
}
NOTICE = ('Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus '
          'Defence and Space GmbH 2014-2018 provided under COPERNICUS by the '
          'European Union and ESA; all rights reserved.')
STEP = 50


def cell(n):
    name = f'Copernicus_DSM_COG_10_N{n:02d}_00_W080_00_DEM'
    url = f'https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif'
    path = Path('.cache')/(name+'.tif')
    if not path.exists():
        cache_size = sum(f.stat().st_size for f in Path('.cache').rglob('*') if f.is_file())
        if cache_size + 65000000 > 512*1024**2:
            raise ValueError('Cache budget reached')
        with urlopen(url,timeout=80) as response:
            blob = response.read(65000000)
        if hashlib.sha256(blob).hexdigest() != HASHES[n]:
            raise ValueError('Unexpected terrain revision')
        path.write_bytes(blob)
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[n]:
        raise ValueError('Terrain hash mismatch')
    with rasterio.open(path) as src:
        if src.shape != (3600,3600) or src.crs.to_epsg()!=4326:
            raise ValueError('Unexpected grid')
        return src.read(1), dict(url=url,sha256=HASHES[n])


def build_terrain(folder=OUT):
    bounds = json.loads((folder/'manifest.json').read_text())['bounds']
    x0,z0,x1,z1 = map(int,bounds)
    x = np.arange(x0,x1+1,STEP)
    z = np.arange(z0,z1+1,STEP)
    cols = np.rint((LON+x/EAST+80)*3600).astype(int)
    rows = np.rint((10-LAT+z/NORTH)*3600).astype(int)
    if min(cols)<3 or max(cols)>=3597 or min(rows)<3 or max(rows)>=7197:
        raise ValueError('Outside source cells')
    cells, sources = zip(*(cell(n) for n in (9,8)))
    raw = np.vstack(cells)
    # Low percentile removes many roofs and tree crowns. This is a terrain
    # estimate, not a classified bare-earth survey.
    samples = np.stack([raw[np.ix_(rows+j,cols+i)] for i in range(-2,3) for j in range(-2,3)])
    low = np.partition(samples,4,axis=0)[4]
    pad = np.pad(low,1,mode='edge')
    smoothed = sum(pad[i:i+len(z),j:j+len(x)] * a*b/16
                   for i,a in enumerate([1,2,1]) for j,b in enumerate([1,2,1]))
    grid = np.maximum(0,smoothed)
    # Preserve flattened water in the source along the channel.
    center = raw[np.ix_(rows,cols)]
    flat = (samples.max(0)-samples.min(0)<.2) | (center==0)
    grid[flat] = np.maximum(0,center[flat])
    assert np.isfinite(grid).all() and grid.max()<2000
    root = folder.parent/'relief'
    root.mkdir(exist_ok=True)
    binary = np.rint(grid*10).astype('<u2').tobytes()
    (root/'heights.bin').write_bytes(binary)
    info = dict(bounds=bounds,step=STEP,columns=len(x),rows=len(z),
                format='little-endian uint16 decimetres, north to south',
                sources=sources,credit=NOTICE,sha256=hashlib.sha256(binary).hexdigest())
    (root/'grid.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
    print('Terrain',grid.shape,round(float(grid.max()),1),'m peak',len(binary),'bytes')


if __name__=='__main__':
    build_terrain()
