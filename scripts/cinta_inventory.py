"""Inventory the central waterfront from the pinned Panama snapshot."""
# SPDX-License-Identifier: CC0-1.0
import argparse
import json
from pathlib import Path
from collections import Counter
import osmium
from shapely import LineString, Polygon, Point, box
from calidonia_block import ROOT, PBF, PIN, require, check_pause
from centro_inventory import project

WINDOW = (-2210,-850,560,2140)
# Include moorings and service entrances. Keep the exact original coordinates
# on retained features, so footbridge and cycle path joins share their nodes.
FIELDS = set("""leisure sport amenity name building building:levels building:material
building:colour roof:shape roof:colour historic highway service surface cycleway
footway width lanes natural landuse man_made harbour seamark:type water waterway
tourism area access ferry route operator layer bridge tunnel oneway foot bicycle
barrier parking covered lit shop height information leisure:playground
playground memorial artwork_type monument fountain place craft material
mooring berth colour tidal shelter_type vending pier parking:orientation
seamark:small_craft_facility:category harbour:category""".split())

def row(o,points):
    t = {k:v for k,v in o.tags if k in FIELDS or k.startswith('seamark:')}
    return dict(v=o.version, date=o.timestamp.date().isoformat(), tags=t, points=points)

def inventory(pbf, window=WINDOW, halo=(-3300,-2400,1900,3700)):
    found = {}
    frame = box(*window)
    sample = osmium.FileProcessor(pbf).with_locations().with_filter(
        osmium.filter.EntityFilter(osmium.osm.NODE|osmium.osm.WAY)).with_filter(
        osmium.filter.KeyFilter(*sorted(FIELDS)))
    for i,o in enumerate(sample):
        if i%30000==0:
            check_pause()
        if o.is_node():
            x,z=project(o.location)
            if window[0]<=x<=window[2] and window[1]<=z<=window[3]:
                found['n'+str(o.id)]=row(o,[[round(x,2),round(z,2)]])
            continue
        points=[project(n.location) for n in o.nodes]
        if len(points)<2 or len(points)>2400:
            continue
        x,z=points[0]
        if not (halo[0]<x<halo[2] and halo[1]<z<halo[3]):
            continue
        line=LineString(points)
        if not frame.intersects(line):
            continue
        found['w'+str(o.id)]=row(o,[[round(a,2),round(b,2)] for a,b in points])
    return found

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf',type=Path,default=PBF)
    source=parser.parse_args().pbf
    import hashlib
    check_pause()
    with source.open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==PIN, 'Unexpected extract')
    items = inventory(source)
    print(len(items),'features')
    check_pause()
    (ROOT/'.cache/cinta-inventory.json').write_text(json.dumps(items,ensure_ascii=False,separators=(',',':'))+'\n')
