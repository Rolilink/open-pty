"""Select the Club de Yates y Pesca and fish-market port from the waterfront.
OSM locates fixed structures only. Vessel shapes and moorings are estimates.
"""
# SPDX-License-Identifier: CC0-1.0
import json
import math
from shapely import Polygon, union_all
from calidonia_block import ROOT, PIN, require, check_pause

read = lambda p: json.loads((ROOT/p).read_text())
data = read(".cache/cinta-inventory.json")
# Club perimeter, public ramp, the detached rock arm and 16 pier polygons.
club = ["w466745407","n1600443710","w890013917","w890013916",
        "w890074774","w889509827","w254291791","w691263858"]
club += ["w"+str(i) for i in [*range(889522087,889522096),890013918,890013919,890013920]]
port = ["n1795910820","w1294996031","w1294996030","w1294996029",
        "w146827049","w1579460424","w695723927","w385324679","w1315437690",
        "w695719448","w1315437692","w1315437693","w1256129964","w1256129965"]
regions = {
    "clubdeyates": dict(title="Club de Yates y Pesca",base=[-772,-155],refs=club,
                        replaces=[],feature=club[0]),
    "puertofiscal": dict(title="Puerto y Mercado de Mariscos",base=[-1760,1283],refs=port,
                         replaces=["w1294996030","w146827049","w1294996029","w1315437690"],
                         suppress=[695719448,1315437692],feature="w1294996031")
}
parts = {}
for ref in club+port:
    parts[ref]=data[ref]
    if ref=="w1579460424":
        parts[ref]={**data[ref],"note":"Only the port end of the rock apron is built."}


def poly(k):
    return Polygon(parts[k]["points"])


def scaled(p,u,d):
    return (p[0]+u[0]*d,p[1]+u[1]*d)


def vector(a,b):
    d=math.dist(a,b)
    return ((b[0]-a[0])/d,(b[1]-a[1])/d)


def middle(a,b):
    return ((a[0]+b[0])/2,(a[1]+b[1])/2)


def round2(p):
    return [round(c,2) for c in p]


def lot(p,u,l,w):
    v=(-u[1],u[0])
    return [round2(scaled(scaled(p,u,a*l),v,b*w))
            for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]


piers=[k for k in club if parts[k]["tags"].get("man_made")=="pier"]
require(len(piers)==16 and all(poly(k).is_valid for k in piers), "Review changed piers")
basin=poly(club[0])
land=union_all([Polygon(p[0],p[1:]).buffer(0)
                for z in (-1,0) for x in (-2,-1)
                for p in read("public/city/%d_%d.json"%(x,z))["land"]])
fixed=union_all([land,poly("w890013917"),*(poly(k) for k in piers),
                 poly("w1294996031"),poly("w1579460424")])
ships=[]
reserved=[]
def berth(harbor,name,p,v,l,w,owner):
    p=round2(p)
    l,w=round(l,2),round(w,2)
    v=[round(c,6) for c in v]
    foot=lot(p,v,l,w)
    hull=Polygon(foot)
    gap=hull.distance(fixed)
    if gap<.52 or any(hull.distance(s)<1.15 for s in reserved):
        return False
    if harbor=="clubdeyates" and not basin.contains(hull):
        return False
    row=dict(type=name,p=p,u=v,length=l,beam=w,near=owner,clearance=round(gap,2))
    ships.append({**row, "foot":foot})
    regions[harbor].setdefault("berths",[]).append(row)
    reserved.append(hull)
    return True


def finger(k,j):
    pts=parts[k]["points"][:-1]
    # Use the narrow tip and the two approximately parallel edges of the
    # pontoon to orient a berth. Leave intervals empty for maneuvering.
    a,b=pts[j],pts[(j+1)%len(pts)]
    tip=middle(a,b)
    start=middle(pts[j-1],pts[(j+2)%len(pts)])
    axis=vector(start,tip)
    side=(-axis[1],axis[0])
    if not (1.1<math.dist(a,b)<4.5 and math.dist(start,tip)>6.5):
        return
    for sign in (-1,1):
        seed=int(k[1:])+j*19+sign*5
        if seed%11==4:
            continue
        kind=["sport","flybridge","express","sport","cabin"][seed%5]
        length=min(20.8,max(9.7,math.dist(start,tip)*(.83+.041*(seed%6))))
        width=length*(.264+.007*(seed%4))
        for back in (.34,.27,.17):
            p=scaled(scaled(tip,axis,-length*back),side,sign*(math.dist(a,b)*.5+width*.5+1.02))
            direction=axis if seed%5 else (-axis[0],-axis[1])
            if berth("clubdeyates",kind,p,direction,length,width,k):
                break


for key in piers:
    if key in ("w889509827","w254291791"):
        continue
    if key=="w890074774":
        for j in [12,16,20,24,28,32,34,39,43,50,57,61,65,72,78,82]:
            finger(key,j)
    else:
        finger(key,2 if key=="w890013918" else 1)

# The market pier stays reachable from the bay. Stagger the larger
# workboats offshore and keep the end of the pier clear.
jet=parts["w1294996031"]["points"]
along=vector(jet[0],jet[1])
across=(-along[1],along[0])
for side,stations in [(1,[17,21,25,29,35,39,43,66,70,74,78,82,86]),
                      (-1,[23,27,31,35,48,52,56,73,77,81])]:
    for i,s in enumerate(stations):
        p=scaled(scaled(jet[0],along,s),across,(17 if side>0 else 0)+side*7.2)
        berth("puertofiscal","panga",p,(side*across[0],side*across[1]),8.3+i%4*.78,2.08+.18*(i%3),"w1294996031")
for i,(x,z,angle) in enumerate([(-1727,1210,24),(-1709,1191,-21),(-1672,1216,7),
        (-1697,1321,42),(-1671,1323,-12),(-1635,1318,19),(-1630,1210,12),
        (-1588,1230,-16),(-1590,1332,35),(-1542,1254,49),(-1550,1295,25),
        (-1730,1335,33),(-1606,1168,14),(-1619,1354,9)]):
    axis=(math.cos(math.radians(angle)),math.sin(math.radians(angle)))
    berth("puertofiscal","trawler" if i%3 else "launch",(x,z),axis,
          13.2+1.32*(i%5),4.4+.19*(i%4),"n1795910820")

if __name__=="__main__":
    check_pause()
    for key,r in regions.items():
        print(key,len(r.get("berths",[])),r["replaces"])
    info=dict(credit="© OpenStreetMap contributors, ODbL 1.0",pin=PIN,sea=-1.4,
              regions=regions,features=parts,
              estimates="All watercraft, counts, positions, shade roofs and fittings are illustrative. Not a navigation chart.")
    import sys
    path=ROOT/("models/skyline/cinta_water.plan.json" if "--write" in sys.argv else ".cache/cinta-water-plan.json")
    path.write_text(json.dumps(info,ensure_ascii=False,separators=(',',':'))+'\n')
    (ROOT/".cache/harbor-preview.json").write_text(json.dumps(ships))
