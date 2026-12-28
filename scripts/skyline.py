"""Compile OSM building parts on the same metre grid as city.py."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

import osmium
from shapely import Polygon, STRtree, box, get_parts, set_precision, union_all
from shapely.ops import polygonize, orient
from city import PBF, OUT, SHA256, xy, height, rings

# Editorial sample windows, not official district boundaries.
WINDOWS = {
    'Balboa': (-2500,-1130,-200,960), 'Calle50': (-900,-2400,1350,-1130),
    'Coco': (2030,-3440,3460,-1500), 'Paitilla': (-100,-680,790,600),
    'Costa': (4340,-5560,7300,-3450), 'Santa': (7440,-7740,10100,-5200),
    # Evaluate last, only for conspicuous omissions outside the six samples.
    'Wider': (-3300,-8500,11000,1500)
}
TARGET = Path('models/parts.json')
PROTECTED = {'w386075633','w548994115','w383703904','w886544488','w336197255','w387006639'}


def read():
    with PBF.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA256:
            raise ValueError('Expected pinned Panama extract')
    for obj in osmium.FileProcessor(PBF).with_locations().with_areas():
        if not obj.is_area() or not ('building' in obj.tags or 'building:part' in obj.tags):
            continue
        first = next(iter(obj.outer_rings()),None)
        if first is None:
            continue
        x,z = xy(first[0].lon,first[0].lat)
        if not (-3300<x<11000 and -8500<z<1500):
            continue
        tag = {k:v for k,v in obj.tags if k in ('height','building','building:part',
               'building:levels','min_height','building:min_level')}
        ref = ('w' if obj.from_way() else 'r')+str(obj.orig_id())
        for outer in obj.outer_rings():
            def line(r):
                return [xy(n.lon,n.lat) for n in r]
            g = Polygon(line(outer),[line(r) for r in obj.inner_rings(outer)])
            if g.is_valid:
                g = set_precision(g,.01)
                if g.geom_type=='Polygon' and not g.is_empty:
                    yield ref,tag,g


def minimum(t):
    raw = t.get('min_height')
    if raw is not None:
        v,source = height({'building':'yes','height':raw})
        if source!='height' and raw not in ('0','0.0','0 m'):
            raise ValueError(raw)
        return v if source=='height' else 0
    level = t.get('building:min_level','0')
    if not re.fullmatch(r'\d+(\.\d+)?',level):
        raise ValueError(level)
    return round(3.2*float(level),2)


def shells(parent,children,threshold):
    # Node boundaries once. On every planar face keep only visible roof
    # and wall intervals. A stepped tower may overlap its entire podium.
    ref,t,outline = parent
    h,basis = height(t)
    data = {}
    for key,tags,g in children:
        top,source = height({'building':'yes',**tags})
        bottom = minimum(tags)
        if key in data or top<=bottom or source=='type':
            return
        data[key]=(top,source,bottom,g.intersection(outline))
    peak = max(v[0] for v in data.values())
    if peak<threshold or peak<h:
        return
    # Only infer uncovered low remainder where the parent supplies a
    # lower baseline. Never spread a tower height onto a blank parcel.
    data[ref]=(h,basis,0,outline)
    roof,edges = defaultdict(list),defaultdict(list)
    lines = union_all([v[3].boundary for v in data.values()])
    area=0
    for face in polygonize(lines):
        pt=face.representative_point()
        if not outline.covers(pt):
            continue
        area+=face.area
        active=[k for k,v in data.items() if k!=ref and v[3].covers(pt)]
        if not active:
            if h>=peak:
                return
            active=[ref]
        active.sort(key=lambda k:(-data[k][0],k))
        # A raised part requires mapped support or a matching low parent.
        if min(data[k][2] for k in active)>0:
            if h!=min(data[k][2] for k in active):
                return
            active.append(ref)
        spans=[]
        bottom=float('inf')
        for key in active:
            top,_,lo,_=data[key]
            if top<bottom and spans:
                return
            if lo<bottom:
                spans.append((key,lo,min(top,bottom)))
                bottom=lo
        if bottom!=0 or face.area<.005:
            return
        roof[spans[0][0]].append(face)
        face=orient(face,sign=1)
        for path in [face.exterior,*face.interiors]:
            for a,b in zip(path.coords,path.coords[1:]):
                edges[tuple(sorted((a,b)))].append((a,b,spans))
    if abs(area-outline.area)>.02:
        return
    walls=defaultdict(list)
    for pairs in edges.values():
        if len(pairs)>2:
            return
        for i,(a,b,spans) in enumerate(pairs):
            neighbor=pairs[1-i][2][0][2] if len(pairs)==2 else 0
            for key,lo,top in spans:
                if top>max(neighbor,lo):
                    walls[key].append([*a,*b,max(neighbor,lo),top])
    result=[]
    for key,(top,source,lo,_) in data.items():
        caps=[rings(p) for p in get_parts(union_all(roof[key]))]
        if caps or walls[key]:
            result.append([key,top,source,lo,caps,walls[key]])
    return result


def build(rows):
    tiles=Counter(row[0] for f in sorted(OUT.glob('*_*.json'))
                  for row in json.loads(f.read_text())['buildings'])
    reserved=PROTECTED.union(*(m['replaces'] for m in json.loads(Path('models/native.json').read_text())))
    # Paseo del Mar has two additional building relations covering
    # entire podiums at 45 levels. Resolve ownership as a single site.
    nested={'r17591042','r17591043'}
    shapes={r:g for r,t,g in rows if r in nested or r=='w1333282769'}
    if (not all(tiles[r]==1 for r in nested) or
            union_all([shapes[r] for r in sorted(nested)]).symmetric_difference(shapes['w1333282769']).area>.1):
        raise ValueError('Check Paseo del Mar ownership')
    reserved.update(nested)
    parts=[r for r in rows if r[1].get('building:part','no')!='no']
    tree=STRtree([g for _,_,g in parts])
    windows={n:box(*b) for n,b in WINDOWS.items()}
    groups={}
    owners=Counter()
    stats=defaultdict(Counter)
    for row in rows:
        ref,t,g=row
        zone=next((k for k,b in windows.items() if b.covers(g.centroid)),None)
        if not zone:
            continue
        counts=stats[zone]
        if 'building:part' in t:
            counts['parts']+=1
        if t.get('building','no')=='no':
            continue
        counts[height(t)[1]]+=1
        if tiles[ref]!=1 or ref in reserved:
            continue
        sub=sorted([parts[i] for i in tree.query(g) if g.covers(parts[i][2].representative_point())
                    and g.intersection(parts[i][2]).area>=parts[i][2].area*.9999],key=lambda r:r[0])
        if not sub or any(tiles[k] or k in reserved for k,_,_ in sub):
            continue
        owners.update(k for k,_,_ in sub)
        groups[ref]=(row,sub,zone)
    out={}
    for ref,(row,sub,zone) in sorted(groups.items()):
        if any(owners[k]!=1 for k,_,_ in sub):
            continue
        # Include the stepped mid-rise neighbours (ten estimated levels)
        # in the six skyline windows only. Keep the wider screen unchanged.
        surfaces=shells(row,sub,68 if zone=='Wider' else 32)
        if surfaces:
            rise=max(r[1] for r in surfaces)-height(row[1])[0]
            if zone=='Wider' and rise<20:
                continue
            out[ref]=surfaces
            stats[zone]['refined']+=1
            if rise>=20:
                stats[zone]['raised20']+=1
    for name in WINDOWS:
        print(name,dict(stats[name]))
    expected={'w960755371','w1333282769','w453595897','w336197244','w336197245',
              'w1317288324','w1317288320','w1340173419','r17956954',
              'w1318234249','w1275450344','w1344912884','w1344912886'}
    if not expected<=out.keys():
        raise ValueError(expected-out.keys())
    # Preserve independent level counts where OSM also supplies metres.
    # Keep the roof/wall arrays identical for downstream geometry readers.
    measured={r for site in out.values() for r,_,basis,*_ in site if basis=='height'}
    storeys={r:int(t['building:levels']) for r,t,_ in rows
             if r in measured and re.fullmatch(r'[1-9]\d*',t.get('building:levels',''))}
    TARGET.write_text(json.dumps(dict(sites=out,omit=sorted(nested),storeys=storeys),separators=(',',':'))+'\n')
    print(len(out),'parents',sum(map(len,out.values())),'surfaces',TARGET.stat().st_size,'bytes')


if __name__=='__main__':
    build(list(read()))
