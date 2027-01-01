"""Extract road tags and mapped pedestrian fixtures from the pinned local PBF."""
# SPDX-License-Identifier: CC0-1.0
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import osmium
import shapely as sh
from centro_north import MASK
from city import xy, PBF, SHA256

ROOT=Path("public/city")
SETTING=("name","highway","lit","service","layer","incline","oneway","bridge","covered","access",
         "surface","width","lanes","lanes:forward","lanes:backward","sidewalk","sidewalk:both","junction",
         "sidewalk:left","sidewalk:right","parking:both","parking:left","parking:right","cycleway","foot","tunnel")


def tile_inputs(mask=MASK):
    wide=mask.buffer(35)
    x0,z0,x1,z1=wide.bounds
    for row in json.loads((ROOT/'manifest.json').read_text())["tiles"]:
        x,z=row["x"]*2000,row["z"]*2000
        if x1<x or x0>x+2000 or z1<z or z0>z+2000:
            continue
        yield row['file'][:-5],json.loads((ROOT/row['file']).read_text())


def inventory(mask=MASK):
    lines={}
    for key,tile in tile_inputs(mask):
        for i,width,bridge,points in tile['roads']:
            if len(points)<2:
                continue
            if sh.LineString(points).intersects(mask):
                lines.setdefault(i,[]).append([key,width,bridge,points])
    return lines


def survey(source,mask=MASK,*,road_index=None):
    with source.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=SHA256:
            raise ValueError('Wrong Panama extract')
    roads,ways,nodes = (inventory(mask) if road_index is None else road_index),{},{}
    x0,z0,x1,z1=mask.bounds
    for e in osmium.FileProcessor(source):
        if e.is_way() and e.id in roads:
            tags={k:v for k,v in e.tags if k in SETTING}
            ways[e.id]=[e.version,tags]
        elif e.is_node() and e.tags and e.location.valid():
            x,z=xy(e.location.lon,e.location.lat)
            if not (x0<x<x1 and z0<z<z1):
                continue
            t=e.tags
            tag=t.get('highway')
            if tag not in ('bus_stop','crossing','stop','street_lamp','traffic_signals','give_way'):
                tag=t.get('amenity')
                if tag not in ('bench','waste_basket','shelter','bicycle_parking','drinking_water'):
                    if t.get("natural")=="tree":
                        tag="tree"
                    else:
                        continue
            if sh.contains_xy(mask,x,z):
                tags={k:v for k,v in t if k in ('crossing','crossing:markings','crossing:signals','highway',
                                                'traffic_signals','shelter','shelter_type','leaf_type','bench','height','layer')}
                nodes[e.id]=[e.version,tag,round(x,2),round(z,2),tags]
    assert set(roads)==set(ways), 'Check missing highway versions'
    return dict(source=SHA256,ways=ways,nodes=nodes)


# The selection mask controls coverage only. Street names, road widths by
# class, bridge flags and routes all come from the pinned city dataset.
from collections import defaultdict
from math import atan2, ceil, cos, degrees, floor, hypot, sin
from shapely.strtree import STRtree

AREAS = {
    "curundu-ancon":"occidente","betania-sur":"occidente","el-dorado":"occidente",
    "betania-centro":"occidente","betania-norte":"occidente","condado-sur":"occidente",
    "pueblo-nuevo":"pueblo","victoriano-lorenzo":"miguelito",
    "rio-abajo-oeste":"rio","rio-abajo-este":"rio","parque-lefevre":"rio",
}
FOOT={"footway","path","cycleway","pedestrian","steps"}
FAST={"motorway","trunk","trunk_link","motorway_link"}
MAJOR={"primary","secondary","tertiary"}
BASE=Path("public")


def read(path):
    return json.loads(Path(path).read_text())


def owners():
    return {ref:code for area,code in AREAS.items()
            for ref in read("models/blocks/"+area+".json")["sites"]}


def suppressed():
    hidden=set()
    for layer in ("west","east","north","pacora","centenario","avenidas","crossings","decks"):
        tile=read(BASE/(layer+".json"))
        for way in tile["ways"]+tile.get("curbs",[]):
            hidden.add(way["id"])
    for m in read("models/native.json"):
        hidden.update(m.get("suppressedRoads",[]))
    return hidden


def lines(shape):
    for s in sh.get_parts(shape):
        if s.geom_type=="LineString" and s.length>.02:
            yield s


def points(s):
    return [[round(x,2),round(z,2)] for x,z in s.coords]


def encode(g):
    return [points(p) for p in lines(g)]


def package():
    return dict(ways={},items=[],walk=[],paint=[],decks=[],junctions=[])


def seed(n):
    # Deterministic per street, including when the export order changes.
    return (n*16807+3719)%2147483647


def compile_districts(source,group,*,mask=MASK,extension=None):
    """Original Centro window or one disjoint set of district ownership rules."""
    tile=defaultdict(lambda:defaultdict(package))
    report=defaultdict(Counter)
    hidden=suppressed()
    if extension:
        hidden.update(extension.protected)
    mapids={int(i):record for i,record in source["ways"].items()}
    row_index={}
    ownership={}
    centers,labels=[],[]
    obstacles=list(extension.barriers) if extension else []
    axes=[]
    ribbons=[]
    candidates=[]
    by_id={}
    for key,block in tile_inputs(mask):
        if extension:
            extension.check()
        for rid,h,_,rings in block["buildings"]:
            shape=sh.Polygon(rings[0],rings[1:]).buffer(0)
            if shape.is_empty:
                continue
            if extension:
                extension.houses.append(shape)
            if rid in group:
                centers.append(shape.representative_point())
                labels.append(group[rid])
            obstacles.append(shape)
        for rings in block.get("water",[]):
            shape=sh.Polygon(rings[0],rings[1:]).buffer(0)
            if not shape.is_empty:
                obstacles.append(shape)
        for index,(i,width,bridge,pts) in enumerate(block["roads"]):
            if len(pts)<2:
                continue
            axis=sh.LineString(pts)
            if axis.length<.05:
                continue
            k=len(axes)
            axes.append(axis)
            ribbons.append(axis.buffer(width*.5+.24,quad_segs=2))
            if i not in mapids:
                continue
            version,t=mapids[i]
            if not axis.intersects(mask):
                continue
            cut=axis if extension and mask.covers(axis) else axis.intersection(mask)
            if cut.length<.03:
                continue
            by_id[k]=(i,width,bridge,version,t,key,cut)
            candidates.append(k)
            row_index[k]=index
    if extension:
        extension.housing=STRtree(extension.houses)
    centers=STRtree(centers)
    blocks=STRtree(obstacles)
    roads=STRtree(ribbons)
    centerlines=STRtree(axes)
    by_owner={}
    slots=defaultdict(list)
    def owner(p):
        return extension.owner(p) if extension else labels[int(centers.nearest(p))]

    # A fixture carries either a positive source node ID and its version or
    # zeroes for a procedural estimate. All items inherit a class and parent.
    def reserve(code,key,i,typ,x,z,yaw,rad,node=0,ver=0,clear=.18):
        p=sh.Point(x,z)
        # The parking entrance and retaining wall belong to the Terrano
        # model. Avoid seeding decorative foliage on the ramp or apron.
        if not node and 1601<x<1635 and 0<(x-1603.14)*.385+(z+5069.62)*.923<8.4:
            return False
        if not mask.covers(p):
            return False
        if len(blocks.query(p,predicate="dwithin",distance=rad+.15)):
            return False
        if len(roads.query(p,predicate="dwithin",distance=max(clear,rad*.72))):
            return False
        a,c=floor(x/8),floor(z/8)
        for u in range(a-1,a+2):
            for v in range(c-1,c+2):
                if any(hypot(x-b,z-d)<rad+r+.55 for b,d,r in slots.get((u,v),())):
                    return False
        slots[a,c].append((x,z,rad))
        tile[code][key]["items"].append([typ,round(x,2),round(z,2),round(yaw,1),i,node,ver])
        report[code][typ]+=1
        return True

    # Assign a single owner to each source way. Special decks, including
    # existing avenues, remain under their original authoring system.
    for k in candidates:
        i,w,bridge,v,t,key,cut=by_id[k]
        first=i not in ownership
        if first:
            ownership[i]=extension.assigned[i] if extension else owner(cut.interpolate(.5,normalized=True))
        code=ownership[i]
        by_owner[k]=code
        if i in hidden:
            report[code]["preserved"]+=int(first)
            continue
        kind=t["highway"]
        entry=tile[code][key]
        report[code]["ways"]+=int(first)
        report[code]["segments"]+=1
        report[code]["length"]+=cut.length
        # The renderer uses the original base geometry for complete ways.
        # Split a boundary way into its original outside and tinted inside.
        outside=encode(axes[k].difference(mask)) if not mask.covers(axes[k]) else []
        inside=encode(cut) if outside else []
        entry["ways"][row_index[k]]=[v,kind,t.get("surface",""),w,int(bridge),inside,outside,i]
        if bridge:
            report[code]["elevated"]+=int(first)

    def fixture(x,z):
        p=sh.Point(x,z)
        options=[]
        for k in centerlines.query(p,predicate="dwithin",distance=19):
            if k not in by_owner:
                continue
            i,w,b,ver,t,key,cut=by_id[k]
            if b or t["highway"] in FOOT|FAST or i in hidden:
                continue
            cost=axes[k].distance(p)-w*.5+ (3 if t["highway"]=="service" else 0)
            options.append((round(cost,4),i,int(k)))
        return min(options)[2] if options else None

    def frame(g,d):
        a,c=g.interpolate(max(0,d-.8)),g.interpolate(min(g.length,d+.8))
        return atan2(c.y-a.y,c.x-a.x)

    def offset(p,a,d):
        return p.x-d*sin(a),p.y+d*cos(a)

    # Place mapped features before sampling generic street furniture.
    cuts=[]
    for ref,(ver,typ,x,z,tags) in sorted(source["nodes"].items(),key=lambda r:int(r[0])):
        node=int(ref)
        pos=sh.Point(x,z)
        k=fixture(x,z)
        if typ in {"tree","bench","waste_basket","shelter","bicycle_parking","drinking_water"}:
            key=str(floor(x/2000))+"_"+str(floor(z/2000))
            angle=0
            if k is not None:
                p=axes[k].interpolate(axes[k].project(pos))
                a=frame(axes[k],axes[k].project(pos))
                angle=degrees(a)+(180 if (z-p.y)*cos(a)-(x-p.x)*sin(a)<0 else 0)
            reserve(owner(pos),key,0,typ,x,z,angle,.85 if typ=="shelter" else .42,node,ver)
            continue
        if k is None:
            continue
        code=by_owner[k]
        i,w,b,v,t,key,cut=by_id[k]
        axis=axes[k]
        d=axis.project(pos)
        p=axis.interpolate(d)
        a=frame(axis,d)
        side=1 if (z-p.y)*cos(a)-(x-p.x)*sin(a)>=0 else -1
        if typ=="crossing":
            if p.distance(pos)>w*.5+1.5:
                continue
            cuts.append(p.buffer(1.5,quad_segs=3))
            mark=tags.get("crossing:markings")
            stripe=mark not in ("no","none") and (mark is not None or tags.get("crossing") in ("zebra","marked"))
            tile[code][key]["junctions"].append([node,ver,i,round(p.x,2),round(p.y,2),
                                                round(degrees(a),1),int(stripe)])
            report[code]["crossing"]+=1
            if stripe:
                report[code]["marked"]+=1
            continue
        if typ not in ("bus_stop","traffic_signals","street_lamp","stop","give_way"):
            continue
        if typ=="bus_stop" and tags.get("shelter")=="yes":
            typ="bus_shelter"
        radius=1.43 if typ=="bus_shelter" else .32
        # The map node often marks the passenger stop or signal on the
        # carriageway, so shift furniture toward the verge, never into it.
        for along in (0,-1.9,1.9,-3.8,3.8):
            q=axis.interpolate(max(0,min(d+along,axis.length)))
            u,r=offset(q,a,side*(w*.5+radius+.83))
            if reserve(code,key,i,typ,u,r,degrees(a)+(180 if side<0 else 0),radius,node,ver,
                       .7 if typ=="bus_shelter" else .18):
                break
    buttons=STRtree(cuts)


    # Split bridge lines inherit a common endpoint level. Raise the deck
    # where the map shows another road below. Unmeasured grades are visual.
    landing=defaultdict(list)
    under={}
    for k in candidates:
        i,w,b,v,t,key,cut=by_id[k]
        if not b or i in hidden:
            continue
        g=axes[k]
        through=[]
        for j in centerlines.query(g,predicate="intersects"):
            if j==k or j in by_id and by_id[j][2]:
                continue
            if not axes[j].crosses(g):
                continue
            for p in sh.get_parts(axes[j].intersection(g)):
                if p.geom_type=="Point":
                    through.append((g.project(p),int(j)))
        under[k]=through
        for p in (g.coords[0],g.coords[-1]):
            landing[p].append(k)

    def deck(k):
        i,w,b,v,t,key,cut=by_id[k]
        g=axes[k]
        foot=t["highway"] in FOOT
        lift=5.93 if under[k] else .88
        ends=[]
        for p in (g.coords[0],g.coords[-1]):
            shared=landing[p]
            if len(shared)>1:
                ends.append(5.93 if any(under[j] for j in shared) else .88)
            elif not sh.contains_xy(mask,*p):
                ends.append(4.)
            else:
                ends.append(.32+w*.015)
        lift=max(lift,*ends)
        ramps=[]
        for side,y in enumerate(ends):
            room=g.length*(.46 if ends[1-side]<lift else .86)
            for d,j in under[k]:
                dist=(g.length-d if side else d)-.5
                room=min(room,max(.7,dist*.66))
            ramps.append(min(room,6.4 if foot else 46.))

        def rise(d):
            h=lift
            for j,u in enumerate((d,g.length-d)):
                if u<ramps[j]:
                    a=max(0,min(1,u/max(.0001,ramps[j])))
                    h=min(h,ends[j]+(lift-ends[j])*(a*a*(3-2*a)))
            return round(h,3)
        runs=[]
        for segment in lines(cut):
            path=[]
            for a,c in zip(segment.coords,list(segment.coords)[1:]):
                d=hypot(c[0]-a[0],c[1]-a[1])
                n=max(1,ceil(d/(1.12 if foot else 3.3)))
                for j in range(n+1):
                    x,z=a[0]+j*(c[0]-a[0])/n,a[1]+j*(c[1]-a[1])/n
                    p=[round(x,2),round(z,2),rise(g.project(sh.Point(x,z)))]
                    if not path or path[-1][:2]!=p[:2]:
                        path.append(p)
            if len(path)>1:
                runs.append(path)
        return runs,rise

    # Use one tangent for the corridor associated with each survey tile.
    # The painted lane spans and curb walks are clipped independently.
    for k in candidates:
        if extension and k%100==0:
            extension.check()
        i,w,b,v,t,key,cut=by_id[k]
        if i in hidden:
            continue
        g=axes[k]
        typ=t["highway"]
        foot=typ in FOOT
        code=by_owner[k]
        entry=tile[code][key]
        def intersections(shape,buffer,streets,structures):
            masks=[]
            if structures:
                for j in blocks.query(shape,predicate="dwithin",distance=buffer):
                    masks.append(obstacles[j].buffer(buffer,quad_segs=2))
                for j in buttons.query(shape,predicate="dwithin",distance=buffer):
                    masks.append(cuts[j].buffer(.2,quad_segs=2))
            if streets:
                for j in roads.query(shape,predicate="dwithin",distance=buffer):
                    if k==j:
                        continue
                    if j in by_id:
                        other=by_id[j]
                        if other[2]!=b:
                            continue
                        if not structures and other[4]["highway"] in FOOT:
                            continue
                    masks.append(ribbons[j].buffer(buffer,quad_segs=2))
            if masks:
                return shape.difference(sh.union_all(masks))
            return shape

        if b:
            # The original road has a bridge tag. Determine whether it
            # actually crosses another mapped street at a lower level.
            below=under[k]
            paths,rise=deck(k)
            supports=[]
            for segment in lines(cut):
                if segment.length < 26 or not below:
                    continue
                for span in range(1,ceil(segment.length/26)):
                    d=segment.length*span/ceil(segment.length/26)
                    p=segment.interpolate(d)
                    if len(blocks.query(p,predicate="dwithin",distance=1.2)):
                        continue
                    if any(j!=k and not (j in by_id and by_id[j][2])
                           for j in roads.query(p,predicate="dwithin",distance=1.3)):
                        continue
                    h=rise(g.project(p))
                    if h>=1.8:
                        supports.append([round(p.x,2),round(p.y,2),round(degrees(frame(segment,d)),1),h])
            entry["decks"].append([i,int(bool(below)),paths,supports,row_index[k]])
            report[code]["supports"]+=len(supports)
            if below:
                report[code]["overpass"]+=1
            continue
        if foot or typ=="service":
            continue

        oneway=t.get("oneway") in ("yes","1","true","-1")
        count=t.get("lanes","")
        lanes=min(5,int(count)) if count.isdecimal() else 0
        if lanes>=2 and w>=7:
            for run in lines(intersections(cut,1.8,True,False)):
                if run.length>=8:
                    entry["paint"].append([i,lanes,int(oneway),points(run)])
                    report[code]["paint"]+=run.length

        sideTag=t.get("sidewalk:both",t.get("sidewalk",""))
        if typ in FAST or typ.endswith("_link") or t.get("foot")=="no" or sideTag in ("no","separate"):
            continue
        if typ not in MAJOR|{"residential","unclassified","living_street"}:
            continue
        for sign,side in ((1,"right"),(-1,"left")):
            if t.get("sidewalk:"+side) in ("separate","no"):
                continue
            if sideTag in ("left","right") and sideTag!=side:
                continue
            # In the local x,east / z,south frame +90 degrees is the
            # right side. Avoid public footpaths and neighboring driveways.
            offsetLine=sh.offset_curve(g,sign*(w/2+.74),quad_segs=2,join_style="bevel")
            if offsetLine.is_empty:
                continue
            walking=offsetLine if extension and mask.covers(offsetLine) else offsetLine.intersection(mask)
            if extension and not extension.walkable(t,side):
                walking=extension.settled(walking,code,typ)
            clear=intersections(walking,.79,True,True)
            for ix,s in enumerate(lines(clear)):
                if s.length<4.5:
                    continue
                s=s.simplify(.095)
                real=sideTag in ("both",side) or t.get("sidewalk:"+side)=="yes"
                entry["walk"].append([i,sign,int(real),points(s)])
                report[code]["walk"]+=s.length
                value=seed(i+ix*2393+sign*29)
                # Vary the rhythm, not the evidence. These objects are
                # explicitly identified as estimates rather than OSM nodes.
                d=5.6+(value%11)*.48
                while d < s.length-3.5:
                    value=seed(value)
                    p=s.interpolate(d)
                    a=frame(s,d)
                    yaw=degrees(a)+(180 if sign<0 else 0)
                    z0=value%17
                    if z0<4 and t.get("lit")!="no":
                        x,z=offset(p,a,.50*sign)
                        reserve(code,key,i,"lamp",x,z,yaw,.26)
                    else:
                        x,z=offset(p,a,1.64*sign)
                        variant=("shade","palm","shade","shrub","shade","verge")[value%6]
                        radius={"shade":1.40,"palm":.88,"shrub":.63,"verge":.82}[variant]
                        if not reserve(code,key,i,variant,x,z,yaw,radius,clear=.64):
                            x,z=offset(p,a,1.22*sign)
                            reserve(code,key,i,"grass",x,z,yaw,.43)
                    step=(13 if typ in MAJOR else 16)+(value%132)*.081
                    d+=step*(extension.spacing(key,code) if extension else 1)
    return tile,report


def publish(layers,totals,keys,write,*,allowed=None):
    index=Path("src/curb-tiles.json")
    legend=read(index) if index.exists() else {}
    stored={a for groups in legend.values() for a in groups}
    scope=set(AREAS.values()) if allowed is None else set(allowed)
    for area in sorted(set(keys)|(stored & scope)):
        out=BASE/"curbs"/area
        destinations=set()
        for key,entry in sorted(layers[area].items()):
            name=out/(key+".json")
            destinations.add(name)
            if not any(entry.get(k) for k in ("ways","extensions","items","stairs","courts","cover")):
                raise ValueError(("Empty tile",area,key))
            codes=legend.setdefault(key,[])
            if area not in codes:
                codes.append(area)
                codes.sort()
            body=json.dumps(entry,separators=(',',':'),sort_keys=True)+'\n'
            if write and area in keys:
                out.mkdir(exist_ok=True,parents=True)
                name.write_text(body)
            elif not name.exists() or name.read_text()!=body:
                raise ValueError(("Regenerate streets",name))
        existing=set(out.glob('*.json'))
        if destinations!=existing:
            raise ValueError(("Review obsolete road tiles",existing-destinations))
        if {k for k,v in legend.items() if area in v}!={p.stem for p in destinations}:
            raise ValueError(("Review road manifest",area))
        info={name:round(n) for name,n in sorted(totals[area].items())}
        print(area,json.dumps(info,sort_keys=True),flush=True)
    body=json.dumps(legend,separators=(',',':'),sort_keys=True)+'\n'
    if write:
        index.write_text(body)
    elif not index.exists() or index.read_text()!=body:
        raise ValueError("Update the road manifest")


def main():
    from map_harness import guard
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pbf",type=Path,default=PBF)
    p.add_argument("--write",action="store_true",help="Update just the named street groups")
    p.add_argument("groups",nargs="*")
    args=p.parse_args()
    if args.write and not args.groups or any(g not in set(AREAS.values()) for g in args.groups):
        p.error("Specify street groups from "+str(sorted(set(AREAS.values()))))
    guard()
    source=survey(args.pbf)
    guard()
    layers,report=compile_districts(source,owners())
    guard()
    total=sum(row['ways']+row['preserved'] for row in report.values())
    if total!=len(source["ways"]):
        raise ValueError(("Check split road ownership",total,len(source["ways"])))
    publish(layers,report,args.groups,args.write)


if __name__=="__main__":
    main()
