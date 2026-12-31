"""Inventory the Parque Omar paths, amenities, courts and existing buildings.
© OpenStreetMap contributors, ODbL 1.0. Original code CC0-1.0.
"""
import argparse
import hashlib
import json
from math import ceil, floor
from pathlib import Path
from struct import unpack

from shapely import LineString, Point, Polygon
from calidonia_block import ROOT, PIN, PBF, check_pause, require
from cinta_inventory import inventory

BOUNDS=[720,-4030,2070,-2840]
PARK="w204080447"
LOOP="w48298501"


def read(key):
    return json.loads((ROOT/key).read_text())


def raw_grade():
    grid=read("public/relief/grid.json")
    data=(ROOT/"public/relief/heights.bin").read_bytes()
    heights=unpack("<%dH"%(len(data)//2),data)
    west,north=grid["bounds"][:2]
    size=grid["step"]
    cols=grid["columns"]
    def y(x,z):
        u,v=(x-west)/size,(z-north)/size
        i,j=floor(u),floor(v)
        a,b=u-i,v-j
        t=j*cols+i
        nw,ne=heights[t:t+2]
        sw,se=heights[t+cols:t+cols+2]
        h=nw*(1-a-b)+ne*a+sw*b if a+b<1 else se*(a+b-1)+ne*(1-b)+sw*(1-a)
        return h/10
    return y


def playing_fields(features):
    # The DSM cannot see through trees or measure pool water. Each grade
    # is estimated from one fixed sample of the source, in metres.
    # Keep the little service building between the two courts seated.
    y=raw_grade()
    pads=[]
    for key in ("w204080444","w204080449","w204080451","w204080455",
                "w204080457","w314210135","w495835273","w495835281",
                "w562318532","w603502631"):
        ring=features[key]["points"][:-1]
        poly=Polygon(ring)
        require(poly.is_valid and poly.area>60,key)
        fixed={"w204080449":(1252.66,-3296.89),
               "w204080457":(1143.14,-3370.37),
               "w495835273":(1423.63,-3337.07),
               "w562318532":(1436.1,-3501.61),
               "w603502631":(1467.26,-3511.85)}
        cx,cz=fixed.get(key,poly.centroid.coords[0])
        grade=round(y(cx,cz),2)
        # Tight blends on the library and clubhouse side keep neighboring
        # foundations seated. Wider falloff stays within the open lawns.
        margin,taper=5.2,12
        if key in ("w495835273","w204080457","w204080455"):
            margin,taper=4.7,4.6
        elif key in ("w562318532","w603502631"):
            margin,taper=5.1,5.6
        x,z,u,v=poly.buffer(margin+taper+.01).bounds
        cell=[floor(x/50)*50,floor(z/50)*50,ceil(u/50)*50,ceil(v/50)*50]
        pads.append(dict(key=key,ring=ring,grade=grade,cell=cell,margin=margin,taper=taper))
    return dict(pin=PIN,pads=pads)


def shape(points):
    return Point(points[0]) if len(points)==1 else LineString(points)


def select(rows):
    park=Polygon(rows[PARK]["points"])
    require(park.is_valid and 546000<park.area<548000,"Check perimeter")
    def keep(k,v):
        t=v["tags"]
        if not park.intersects(shape(v["points"])):
            return False
        return ("building" in t or "leisure" in t or "sport" in t or
                t.get("natural") in ("wood","tree") or "highway" in t or
                t.get("amenity") in ("parking","bench","drinking_water","waste_basket") or
                "playground" in t or "barrier"in t or k=="w560133177")
    data={k:r for k,r in sorted(rows.items())if keep(k,r)}
    def keys(tag,*values):
        return [k for k,f in data.items()if f["tags"].get(tag)in values]
    def tagged(tag):
        return [k for k,f in data.items()if tag in f["tags"]]
    def ways(ks):
        return [k for k in ks if k.startswith("w")]
    paths=ways(keys("highway","footway"))
    steps=ways(keys("highway","steps"))
    buildings=tagged("building")
    sport=sorted(set(ways(tagged("sport"))+keys("leisure","swimming_pool","bleachers"))-set(buildings))
    woods=keys("natural","tree","wood")
    toys=keys("leisure","playground")
    boundary=keys("barrier","wall","gate")
    tile=read("public/city/0_-2.json")
    roads={a[0]for a in tile["roads"]}
    suppressed=sorted(int(k[1:])for k in paths)
    require(len(paths)==48 and len(steps)==3 and set(suppressed)<=roads,"Changed path inventory")
    require(len(toys)==7 and len(woods)==13 and len(buildings)==50,"Changed facilities")
    def area(title,feature,base,refs,**params):
        return dict(title="Parque Omar · "+title,feature=feature,base=base,
                    terrainBounds=BOUNDS,refs=sorted(set([PARK,feature]+refs)),**params)
    areas=dict(
        omar=area("Circuito y senderos",LOOP,[1410,-3425],
                  paths+steps+keys("amenity","bench","drinking_water","waste_basket")
                  +keys("leisure","picnic_table"),paths=paths,stairs=steps,suppress=suppressed),
        omardeportes=area("Canchas y piscinas","w204080457",[1140,-3330],
                  sport+["w1264218047","w562318525","w569029838","w560133155"],sport=sport),
        omarjuegos=area("Juegos y acceso sur","w560133177",[1220,-3140],
                  toys+boundary+["w560133177","w495835272","w204080443","w560133193"],toys=toys,boundary=boundary),
        omarbosque=area("Lomas y arboledas",PARK,[1490,-3650],
                  woods+[LOOP,"w1305138856","w1305138857","w1305138858"],woods=woods))
    return dict(pin=PIN,regions=areas,features=data,buildings=buildings,
                estimates="Pinned paths, areas and amenities. Local surface grades, equipment, trees, finishes and furniture are visual estimates.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pbf",type=Path,default=PBF)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    check_pause()
    with args.pbf.open("rb")as stream:
        require(hashlib.file_digest(stream,"sha256").hexdigest()==PIN,"Unexpected Panama snapshot")
    plan=select(inventory(args.pbf,BOUNDS,(-2800,-8000,6600,2200)))
    grades=playing_fields(plan["features"])
    root=ROOT/("models/skyline" if args.write else ".cache")
    check_pause()
    for key,content in (("omar.plan",plan),("omar.grades",grades)):
        path=root/(key+".json")
        require(not path.is_symlink(),"Unexpected output")
        path.write_text(json.dumps(content,ensure_ascii=False,indent=2)+"\n")
    print(len(plan["features"]),"features",len(grades["pads"]),"graded facilities")
    print([(k,len(r["refs"]))for k,r in plan["regions"].items()])


if __name__=="__main__":
    main()
