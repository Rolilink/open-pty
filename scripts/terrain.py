"""Resample the two public Copernicus GLO-30 cells to a shared 50 m grid."""
import argparse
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
TERMS = ('https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/'
         'Data/DEM/resources/license/License-COPDEM-30.pdf')
DISCLAIMER = ('The organisations in charge of the Copernicus programme by law or by delegation '
              'do not incur any liability for any use of the Copernicus WorldDEM-30.')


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
        # Sample indices below refer to pixel centres, including the
        # N09/N08 transition at exactly 9 degrees north.
        if (src.tags().get('AREA_OR_POINT')!='Point' or
                not np.allclose(src.xy(0,0),(-80,n+1),rtol=0,atol=1e-9) or
                not np.allclose(src.xy(1,1),(-80+1/3600,n+1-1/3600),rtol=0,atol=1e-9)):
            raise ValueError('Unexpected source registration')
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
                input='Copernicus DEM GLO-30 DSM',sourceSpacingArcSeconds=1,
                horizontal='WGS 84 (EPSG:4326)',vertical='EGM2008 height (EPSG:3855), metres',
                originLonLat=[LON,LAT],metresPerDegree=[EAST,NORTH],
                sampleOrigin='northwest grid point, X east, Z south',
                processing='Ground estimate before viewer pads, road cuts and structures',
                license=TERMS,disclaimer=DISCLAIMER,
                sources=sources,credit=NOTICE,sha256=hashlib.sha256(binary).hexdigest())
    (root/'grid.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
    print('Terrain',grid.shape,round(float(grid.max()),1),'m peak',len(binary),'bytes')


def export_geotiff(folder=OUT):
    """Export the complete base map from the checked viewer bytes, offline."""
    root = folder.parent/'relief'
    info = json.loads((root/'grid.json').read_text())
    data = (root/'heights.bin').read_bytes()
    if hashlib.sha256(data).hexdigest()!=info['sha256']:
        raise ValueError('Terrain bytes disagree with grid.json')
    grid = np.frombuffer(data,dtype='<u2').reshape(info['rows'],info['columns'])
    west,north,east,south = info['bounds']
    lon,lat = info['originLonLat']
    sx,sz = info['metresPerDegree']
    step = info['step']
    dx,dz = step/sx,step/sz
    # GDAL uses the outer pixel corner even for PixelIsPoint rasters.
    transform = rasterio.transform.from_origin(lon+west/sx-dx/2,lat-north/sz+dz/2,dx,dz)
    cache = Path('.cache')
    cache.mkdir(exist_ok=True)
    target = cache/'open-pty-estimated-ground-50m.tif'
    if sum(f.stat().st_size for f in cache.rglob('*') if f.is_file())+grid.size*5 > 512*1024**2:
        raise ValueError('Cache budget reached')
    with rasterio.open(target,'w',driver='GTiff',width=info['columns'],height=info['rows'],
                       count=1,dtype='float32',crs='EPSG:9518',transform=transform,
                       compress='deflate',predictor=3,tiled=True) as dst:
        dst.write(grid.astype('float32')/10,1)
        dst.set_band_description(1,'Estimated ground before viewer edits')
        dst.set_band_unit(1,'m')
        dst.update_tags(AREA_OR_POINT='Point',source=info['input'],credit=info['credit'],
                        terms=info['license'],disclaimer=info['disclaimer'],vertical=info['vertical'],
                        grid_sha256=info['sha256'],inputs=json.dumps(info['sources']),
                        changes='Low surface percentile, smoothing, flat-water preservation, zero floor, decimetre rounding')
    with rasterio.open(target) as src:
        if src.crs.to_epsg()!=9518 or not np.array_equal(np.rint(src.read(1)*10),grid):
            raise ValueError('GeoTIFF round trip mismatch')
        for row,col,x,z in [(0,0,west,north),(src.height-1,src.width-1,east,south)]:
            if not np.allclose(src.xy(row,col),(lon+x/sx,lat-z/sz),rtol=0,atol=1e-9):
                raise ValueError('GeoTIFF shifted')
    print(target,grid.size,'points checked, WGS 84 + EGM2008 height')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--geotiff',action='store_true',help='Export the published grid locally without fetching the DSM')
    if parser.parse_args().geotiff:
        export_geotiff()
    else:
        build_terrain()
