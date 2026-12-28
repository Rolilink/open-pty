"""A single 2021 ESA WorldCover v200 class raster, no aerial imagery."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import rasterio
from rasterio import features
from rasterio.windows import Window
from shapely.geometry import shape
from shapely import unary_union

from city import EAST, NORTH, LON, LAT
from download import LIMIT

FILE=Path('.cache/ESA_WorldCover_10m_2021_v200_N09W081_Map.tif')
SOURCE=dict(
    url='https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/'+FILE.name,
    doi='https://doi.org/10.5281/zenodo.7254221',
    sha256='5499be8460bd54605192bd75adc122c243b76c0abfec3d04e0acf0ba51149e59',
    license='https://creativecommons.org/licenses/by/4.0/',
    credit='© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium'
)


def tree_cover(frame=None):
    if sha256(FILE.read_bytes()).hexdigest()!=SOURCE['sha256']:
        raise ValueError('Check WorldCover input version')
    with rasterio.open(FILE) as src:
        assert src.crs.to_epsg()==4326 and src.shape==(36000,36000)
        # Default to the northern work area. The native affine transform
        # maps pixel corners to longitude and latitude.
        win=Window.from_slices((33100,35100),(15600,18100))
        if frame is not None:
            # Clip to individual sample bounds before vectorizing dense forest.
            from shapely import get_parts
            from rasterio.features import geometry_window
            from shapely.affinity import affine_transform
            def read(g):
                ll=affine_transform(g,[1/EAST,0,0,-1/NORTH,LON,LAT])
                return polygons(src,geometry_window(src,[ll],pad_x=1,pad_y=1)).intersection(g)
            return unary_union([read(g) for g in get_parts(frame)])
        return polygons(src,win)


def polygons(src,win):
    t=src.window_transform(win)
    local=rasterio.Affine(t.a*EAST,0,(t.c-LON)*EAST,0,-t.e*NORTH,(LAT-t.f)*NORTH)
    mask=src.read(1,window=win)==10
    return unary_union([shape(g) for g,v in features.shapes(mask.astype('uint8'),mask=mask,transform=local)
                        if v==1])


if __name__=='__main__':
    if Path('.cache/PAUSE').exists():
        raise SystemExit('Paused')
    if not FILE.exists():
        limit=10000000
        if sum(f.stat().st_size for f in FILE.parent.rglob('*') if f.is_file())+limit>LIMIT:
            raise SystemExit('Cache budget reached')
        with urlopen(SOURCE['url'],timeout=60) as response:
            blob=response.read(limit)
        if sha256(blob).hexdigest()!=SOURCE['sha256']:
            raise ValueError('Unexpected WorldCover input')
        FILE.write_bytes(blob)
    print('Verified tree cover in working window, km²',round(tree_cover().area/1e6,2))
