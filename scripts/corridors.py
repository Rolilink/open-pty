"""Transport surfaces, Metro lines and coastal wetlands from the reviewed PBF."""
from collections import Counter,defaultdict
import json
import osmium as osm
from shapely import box,LineString,Polygon,from_wkb,get_parts
from city import xy,OUT,PBF,SIZE,rings,coords,polygons


def build():
    meta=json.loads((OUT/'manifest.json').read_text())
    frame=box(*meta['bounds'])
    clips={(t['x'],t['z']):box(t['x']*SIZE,t['z']*SIZE,(t['x']+1)*SIZE,(t['z']+1)*SIZE)
           for t in meta['tiles']}
    rows=defaultdict(list)
    features=Counter()
    factory=osm.geom.WKBFactory()
    for w in osm.FileProcessor(PBF).with_locations().with_areas():
        if not w.is_way() and not w.is_area():
            continue
        t=w.tags
        kind=t.get('aeroway')
        if kind not in ('runway','taxiway','apron'):
            if t.get('railway') in ('rail','subway','light_rail'):
                if t.get('tunnel')=='yes' or t.get('layer','').startswith('-'):
                    continue
                kind='rail'
                if t.get('railway')=='subway' and t.get('bridge')=='yes':
                    # Preserve way IDs and separate the two levels at San Miguelito.
                    if w.id==692257188:
                        kind='metroLink'
                    elif t.get('name')=='Línea 1' or w.id==1434179922:
                        kind='metro1'
                    else:
                        kind='metro2'
            elif t.get('natural') in ('mud','wetland') or t.get('wetland') in ('tidalflat','mangrove'):
                kind='mangrove' if t.get('wetland')=='mangrove' else 'wetland'
            else:
                continue
        if w.is_area():
            if kind not in ('apron','mangrove','wetland'):
                continue
            geoms=[Polygon([xy(*p) for p in raw.exterior.coords],
                           [[xy(*p) for p in h.coords] for h in raw.interiors]).buffer(0)
                   for raw in from_wkb(factory.create_multipolygon(w)).geoms]
            ref=('w' if w.from_way() else 'r')+str(w.orig_id())
            width=0
        else:
            if kind not in ('rail','metro1','metro2','metroLink','runway','taxiway') or t.get('area')=='yes':
                continue
            pts=[xy(n.lon,n.lat) for n in w.nodes if n.location.valid()]
            if len(pts)<2:
                continue
            geoms=[LineString(pts)]
            ref='w'+str(w.id)
            width={'rail':3,'runway':45,'taxiway':19}.get(kind,3.35)
            tag=t.get('width','')
            if tag.isdigit() and 2<=int(tag)<=70:
                width=int(tag)
        for g in geoms:
            if not frame.intersects(g):
                continue
            x,z,u,v=g.bounds
            for i in range(int(x//SIZE),int(u//SIZE)+1):
                for j in range(int(z//SIZE),int(v//SIZE)+1):
                    if (i,j) not in clips:
                        continue
                    clipped=g.intersection(clips[i,j])
                    for part in get_parts(clipped) if width else polygons(clipped):
                        if part.is_empty or (width and (part.geom_type!='LineString' or part.length<.2)):
                            continue
                        # Retain every Metro switch, including collinear junctions.
                        if kind.startswith('metro'):
                            shape=coords(part)
                        else:
                            shape=coords(part.simplify(.3)) if width else rings(part.simplify(.8))
                        rows[f'{i}_{j}'].append([kind,ref,width,shape])
                        features[kind]+=1
    (OUT.parent/'corridors.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
    print(features)


if __name__=='__main__':
    build()
