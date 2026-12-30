"""Select the Bella Vista promenade and the Plaza de la Democracia.
Original additions CC0-1.0. OSM geometry © OpenStreetMap contributors, ODbL.
"""
import json
import math
import sys
from random import Random
from shapely import Point, Polygon, LineString, union_all
from shapely.ops import substring
from calidonia_block import ROOT, PIN, require, check_pause

read=lambda file:json.loads((ROOT/file).read_text())
data=read(".cache/cinta-inventory.json")
cal=read("models/skyline/cinta.plan.json")
pre=read("models/native.json")
tiles=[read("public/city/%d_-1.json"%x) for x in (-1,0)]
roads={r[0]:r for tile in tiles for r in tile["roads"]}
taken={i for s in pre if s["id"] not in ("cintacanchas","cintamiramar","cintamarbella","cintaplaza")
       for i in s.get("suppressedRoads",[])}
features={}
areas={}

def use(key):
    if isinstance(key,int):key="w"+str(key)
    f=data[key]
    if key in ("w499546982","w147097595"):
        f={**f,"points":cal["features"][key]["p"]}
    features[key]=f
    return key


def section(name,title,base,primary):
    key=use(primary)
    area=dict(title=title,base=base,feature=key,refs=[key],replaces=[],
              suppress=[],paths=[],green=[],trees=[],lamps=[],seats=[],parking=[],gardens=[])
    areas[name]=area
    return area


def refs(a,keys):
    for k in keys:
        k=use(k)
        if k not in a["refs"]:a["refs"].append(k)


def bind(a,key):
    require(key in roads and key not in taken, "Unexpected road "+str(key))
    refs(a,[key])
    taken.add(key)
    a["suppress"].append(key)


def paths(a,keys):
    for i in keys:
        bind(a,i)
        a["paths"].append(i)


def green(a,keys):
    refs(a,keys)
    a["green"].extend("w"+str(k) for k in keys)


def parking(a,key):
    refs(a,[key])
    a["parking"].append("w"+str(key))


def line(k):
    return LineString(features[use(k)]["points"])


def foot(k):
    return Polygon(features[use(k)]["points"]).buffer(0)


def round2(p):
    return [round(x,2) for x in p]


def station(way,x,z):
    return round(way.project(Point(x,z)),5)


courts=section("cintacanchas","Cinta Costera · Canchas de Bella Vista",[-790,-417],300885906)
marina=section("cintamiramar","Cinta Costera · Miramar",[-492,-478],352060991)
marbella=section("cintamarbella","Cinta Costera · Marbella",[-105,-535],495813248)
plaza=section("cintaplaza","Cinta Costera · Plaza de la Democracia",[210,-466],228387917)
names=list(areas)
cycle=line(499546982)
walk=line(147097595)
end=cal["areas"][0]["range"][0]
require(math.dist(cycle.interpolate(end).coords[0],cal["clip"]["cycleFrom"])<.002,"Bike cut")
# At the east end the walk continues across the mouth of the river.
cutwalk=walk.project(Point(cycle.coords[0]))
plaza["tail"]=[list(p) for p in substring(walk,cutwalk,walk.length).coords]
s1=station(cycle,-625,-448)
s2=station(cycle,-314,-522)
for a,start,stop in [(marbella,0,s2),(marina,s2,s1),(courts,s1,end)]:
    a["range"]=[start,stop]
    refs(a,[499546982,147097595])
bind(marbella,499546982)
bind(plaza,147097595)
# Keep the separate offshore rock arm with the marina asset. w833957318
# runs around its tip, so bridge the gap only with the mapped landward runs.
refs(courts,[300885905,300885906,300885907,695647251,695647252,695647254,691263851])
refs(marina,[890013916])
refs(plaza,[553375374,696723212,553375375,"n5341760003","n4707572491","n5341760634","n11450897969"])
plaza["replaces"]=["w553375375"]
paths(courts,[572265988,695635636,695635637,695635638,695635639,695635640,695647255,
              695653727,695653728,695653729,695653735,695653736,696301074,696301075,696301076,
              989194046,989194047,989194048,989194049])
paths(marina,[352060985,352060986,352060987,352060988,352060989,352060990,695653743,695657288,695657289])
paths(marbella,[254291781,300746749,495813246,300885915])
paths(plaza,[300885912,495813243,551181922,551181923,564848736,585779440,695497025,697805209])
for a,keys in [(courts,[300746763,300746755,300746760]),
               (marbella,[300746744,300746727,300746745])]:
    a["bridge"]=keys
    for k in keys:bind(a,k)
for k in [300885914,697805210,1377884486]:bind(plaza,k)
green(courts,[695635635,695647248,695647249,695647250,695647253,695647256,695647257,
              695653733,695653738,695497017])
green(marina,[352060991,695497018,695497019,695497020,695653739,695653740,
              695653741,695653742,695653744,695657280,695657282])
green(marbella,[495813247,495813248,695497021,695497022,695497024,695635633,695657281])
green(plaza,[228387917,695497023,695635630,695635632,696156583,696156584,695635629])
for a,k in [(courts,146689185),(marina,146689314),(marbella,146689230),(marbella,146689228)]:
    parking(a,k)

# The two elongated lawn ways straddle the streaming boundary.
# Split only their representation. Keep each source way intact.
refs(marina,[695497024])
refs(marbella,[695497020])
marina["green"].append("w695497024")
marbella["green"].append("w695497020")
marina["clip"]=[-865,-314]
marbella["clip"]=[-314,154]
for a in (courts,marbella):
    a["landings"]=[list(line(a["bridge"][0]).coords[0]),list(line(a["bridge"][-1]).coords[-1])]
plaza["landings"]=[list(line(k).coords[j]) for k in (300885914,697805210,1377884486) for j in (0,-1)]
# Mapped lane counts and parking aisles, plus sparse illustrative parked
# vehicles. Align the cars with the lot and reserve all mapped aisles.
for key,keys in {"cintacanchas":[146990186],"cintamiramar":[146990186,146688135],"cintamarbella":[1319742646,557461654,74465916,1319742645,82306586,82306614,1575137197],"cintaplaza":[146815247,146815253,146815255,973188771,557454116,1124504384,1294569978,1327549852,1377884487,1497619022]}.items():
    refs(areas[key],keys)
    areas[key]["lanes"]={str(n):int(features["w"+str(n)]["tags"]["lanes"]) for n in keys}
for key,keys in {"cintacanchas":[146689182,254291778],"cintamiramar":[146815248,146815249,254291782,695657283,695657284,695657285,695657286,695657287,700954095,700954096,700954097],"cintamarbella":[146689227,146689229,1000607624,1000607625],"cintaplaza":[]}.items():
    refs(areas[key],keys)
    areas[key]["aisles"]=keys
# Split the shoreline at OSM nodes in the same direction as the adjacent
# park scene. The fishing fleet and yacht club are separate local models.
refs(courts,[833957318,834011716,495813257])
refs(marina,[833957318,495813257,495813256])
refs(marbella,[833957318,495813256])
refs(plaza,[833957318,833944482,495813255,495813256])
def coast(key,i,j):
    p=features[use(key)]["points"]
    return [key,LineString(p[:i+1]).length if i else 0,LineString(p[:j+1]).length]
courts["shores"]=[[834011716,3089,line(834011716).length],coast(833957318,0,21)]
marina["shores"]=[coast(833957318,21,32),coast(833957318,61,77)]
marbella["shores"]=[coast(833957318,77,98)]
plaza["shores"]=[coast(833957318,98,116),coast(833944482,0,12)]
# Other sections include the same historic line as the survey register.
# Store just the first 13 nodes of the long shoreline at the plaza.
far=features["w833944482"]
features["w833944482"]={**far,"points":far["points"][:13],"clip":"nodes 0 to 12 inclusive"}


def owner(p):
    d=cycle.project(p)
    return courts if d>=s1 else marina if d>=s2 else marbella


def along(axis,d,step=2.0):
    a,b=axis.interpolate(d-step),axis.interpolate(d+step)
    l=a.distance(b)
    return ((b.x-a.x)/l,(b.y-a.y)/l)


# Angles use the Blender Y-north convention. The seat backing points
# inland. The forward normal faces the water in this part of the bay.
benchpoints=[]
for k,f in data.items():
    if not k.startswith("n") or f["tags"].get("amenity")!="bench":continue
    p=Point(f["points"][0])
    if p.x< -852 or p.x>154 or p.y> -290 or p.y< -552:continue
    if walk.distance(p)>4:continue
    a=owner(p)
    refs(a,[k])
    dx,dz=along(cycle,cycle.project(p))
    deg=math.degrees(math.atan2(-dz,dx))
    setback=max(0,1.52-walk.distance(p))
    a["seats"].append([k,round(deg,3),round(setback,3)])
    benchpoints.append(Point(p.x-dz*setback,p.y+dx*setback))
require(len(benchpoints)==20,"Check promenade benches")
# Infill estimates are restricted to mapped parks with a clear run for
# paths, swings, benches, car parks, ramps and sports equipment.
footpaths=[line(k).buffer(1.43) for a in areas.values() for k in a["paths"]]
footpaths += [line(k).buffer(2.56) for a in areas.values() for k in a.get("bridge",[])]
for k in (300885914,697805210,1377884486):
    footpaths.append(line(k).buffer(1.85))
def near_waterfront(q):
    return q.bounds[0]<335 and q.bounds[2]>-920 and q.bounds[1]<-258 and q.bounds[3]>-672
street=[]
for n,row in roads.items():
    if n in taken or len(row[3])<2:continue
    l=LineString(row[3])
    if near_waterfront(l):
        street.append(l.buffer(row[1]*.5+.72,quad_segs=3))
lots=[foot(k) for a in areas.values() for k in a["parking"]]
bowls=[foot(k) for k in (300885905,300885906,300885907,695647252,691263851,
                         695647254,553375374,696723212,553375375)]
block=union_all(street+footpaths+lots+bowls+[cycle.buffer(1.93),walk.buffer(1.95)])
gardens=[]
trunks=[]
lighting=[]
for n in ("n4540355304",):
    refs(courts,[n])
    p=Point(features[n]["points"][0])
    courts["trees"].append([n,*round2(p.coords[0])])
    trunks.append(p)

# Benches and the two corridors are the primary controls. Approach
# lighting and the rhythm of palms are estimated from licensed imagery.
for d in range(13,1005,26):
    p=cycle.interpolate(d)
    u=along(cycle,d)
    q=walk.interpolate(walk.project(p))
    a=owner(p)
    for offset in (2.53,3.3,4.15,5.15):
        t=Point(q.x-offset*u[1],q.y+offset*u[0])
        if block.distance(t)<.22 or min(t.distance(b) for b in benchpoints)<1.76:continue
        a["lamps"].append([*round2(t.coords[0]),round(math.degrees(math.atan2(-u[1],u[0])),2)])
        lighting.append(t)
        break

for a in areas.values():
    bank=union_all([foot(k) for k in a["green"]])
    if "clip" in a:
        from shapely import box
        west,east=a["clip"]
        bank=bank.intersection(box(west,-900,east,0))
    cars=[]
    for k in a["parking"]:
        lot=foot(k)
        rng2=Random(int(k[1:]))
        shape=list(lot.minimum_rotated_rectangle.exterior.coords)
        start,endpt=max(zip(shape,shape[1:]),key=lambda pair:math.dist(*pair))
        length=math.dist(start,endpt)
        u=[(t-s)/length for s,t in zip(start,endpt)]
        v=[-u[1],u[0]]
        if (lot.centroid.x-start[0])*v[0]+(lot.centroid.y-start[1])*v[1]<0:
            v=[-x for x in v]
        def pt(x,y):
            return [start[j]+u[j]*x+v[j]*y for j in (0,1)]
        depth=lot.minimum_rotated_rectangle.area/length
        barrier=union_all(street+footpaths+[cycle.buffer(1.75),walk.buffer(1.75)])
        for j in range(1,int(length/2.66)):
            x=j*2.66+1.33
            for sign in (1,-1):
                if sign==-1 and depth<12:continue
                y=2.99 if sign==1 else depth-2.99
                lotbox=Polygon([pt(x+s,y+d) for s,d in [(-1,-2.21),(1,-2.21),(1,2.21),(-1,2.21)]])
                if rng2.random()>.63 or not lot.contains(lotbox) or lotbox.intersects(barrier):continue
                cars.append([*round2(pt(x,y)),round(v[0]*sign,5),round(v[1]*sign,5)])
        if a is marina:
            # This parcel has staggered angled aisles. Orient the bays to
            # those ways and retain a maneuvering gap between car envelopes.
            cars.clear()
            parked=[]
            for n in (695657285,695657286,254291782,695657287,700954097):
                run=line(n)
                for i in range(2,int(run.length/2.79)-1):
                    s=i*2.79
                    ux,uz=along(run,s,1.7)
                    c=run.interpolate(s)
                    for sign in (1,-1):
                        if rng2.random()>.62:continue
                        dx,dz=uz*sign,-ux*sign
                        x,z=c.x+dx*5.19,c.y+dz*5.19
                        shape=Polygon([(x+dx*r+ux*d,z+dz*r+uz*d) for r,d in
                                       [(-2.21,-1),(2.21,-1),(2.21,1),(-2.21,1)]])
                        if not lot.contains(shape) or shape.intersects(barrier):continue
                        if any(shape.distance(t)<.48 for t in parked):continue
                        parked.append(shape)
                        cars.append([*round2((x,z)),round(dx,5),round(dz,5)])
    a["cars"]=cars
    lawn=bank.difference(block)
    rng=Random(int(a["feature"][1:]))
    # Plant a row of alternating groups on the park side of the path.
    for d in range(7,1004,8):
        p=cycle.interpolate(d)
        if owner(p) is not a:continue
        q=walk.interpolate(walk.project(p))
        dx,dz=along(cycle,d)
        for offset in (3.67,5.7,7.3,9.2):
            t=Point(q.x-offset*dz,q.y+offset*dx)
            if not lawn.contains(t) or lawn.boundary.distance(t)<.55:continue
            if any(t.distance(b)<3.33 for b in benchpoints+lighting+trunks):continue
            a["trees"].append([None,*round2(t.coords[0])])
            trunks.append(t)
            break
    x1,z1,x2,z2=lawn.bounds
    for i in range(4390):
        t=Point(rng.uniform(x1,x2),rng.uniform(z1,z2))
        if not lawn.contains(t) or lawn.boundary.distance(t)<1.21:continue
        if any(t.distance(b)<rng.uniform(6.71,10.16) for b in trunks):continue
        if any(t.distance(b)<2.64 for b in benchpoints+lighting):continue
        a["trees"].append([None,*round2(t.coords[0])])
        trunks.append(t)
        if len(a["trees"])>=112:break
    beds=a["gardens"]
    for d in range(3,1002,6):
        p=cycle.interpolate(d)
        if owner(p) is not a:continue
        dx,dz=along(cycle,d)
        q=walk.interpolate(walk.project(p))
        c=Point(q.x-2.33*dz,q.y+2.33*dx)
        if any(c.distance(b)<2.29 for b in benchpoints+lighting+trunks):continue
        axis=LineString([(c.x+dx*r,c.y+dz*r) for r in (-1.68,1.68)])
        if lawn.contains(axis.buffer(.35)):
            beds.append([*round2(c.coords[0]),round(dx,5),round(dz,5)])
    for k in a["green"]:
        patch=foot(k)
        if patch.area<125 or len(beds)>40:continue
        point=patch.difference(block).representative_point()
        if point.is_empty or any(point.distance(b)<2.65 for b in benchpoints+lighting+trunks):continue
        if lawn.contains(point.buffer(1.79)):
            beds.append([*round2(point.coords[0]),1,0])

for a in areas.values():
    print(a["title"],*[len(a[k]) for k in ("refs","suppress","trees","lamps","seats","gardens","cars")])
require(set(features)=={k for a in areas.values() for k in a["refs"]},"Unclaimed feature")
info=dict(credit="© OpenStreetMap contributors, ODbL 1.0",pin=PIN,regions=areas,
          features=features,seam=cal["clip"],lengths={"cycle":cycle.length,"walk":walk.length},
          estimates="Park footprints and route alignments from OSM. Grades, planting infill, lighting, bridge profiles, furniture and monument form are estimates.")
if __name__=="__main__":
    check_pause()
    dst="models/skyline/cinta_east.plan.json" if "--write" in sys.argv else ".cache/cinta-east-plan.json"
    (ROOT/dst).write_text(json.dumps(info,ensure_ascii=False,separators=(',',':'))+'\n')
