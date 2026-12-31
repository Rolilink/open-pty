"""Individual Coco del Mar studies on provisional or non-building anchors.

Run --plan, node scripts/centro_grade.mjs --frontages, --bake, then no flags.
See zones/panama-centro/C2/CINCUENTENARIO.md for dated source views.
"""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
from math import sin, pi
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2] / "scripts"))
from shapely import Polygon, Point, set_precision
from shapely.ops import orient
from block_study import library
from block_towers import inset, shelf, street_piers
from centro_blender import PIN, ROOT, check, make_poly, run, save_json
from facade_parts import crown, facing, fronts, plinth
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cocomar import planter, tropical


def plan():
    check()
    sites = json.loads((ROOT/"evidence/studies/cincuentenario.json").read_text())["sites"]
    buildings, shapes = {}, {}
    for ref,s in sites.items():
        p = make_poly(s["outline"])
        assert p.is_valid and p.area>100
        assert all(p.disjoint(other) for other in shapes.values())
        if ref == "n6642217885":
            assert p.contains(Point(2359.17,-2944.15))
        shapes[ref] = p
        x,z = round(p.centroid.x,2),round(p.centroid.y,2)
        assert (x//2000,z//2000) == (1,-2)
        kind = "construction" if s["status"]=="construction" else "apartments"
        buildings[ref] = dict(name=s["name"], district="San Francisco",tile="1_-2",
            center=[x,z],anchor=s["anchor"],outline=s["outline"],parts={},balboa=None,
            levels=None,model=None,basis="type",height=6,tags={"version":s["version"],"building":kind})
    # A future OSM import must retire a placeholder before drawing its replacement.
    for path in (ROOT/"public/city").glob("1_-*.json"):
        for key,_,_,ring in json.loads(path.read_text())["buildings"]:
            assert key not in shapes
            x,z = ring[0][0]
            if 1950<x<3070 and -3900<z<-2410:
                shape = make_poly(ring)
                for ref,poly in shapes.items():
                    if not poly.disjoint(shape):
                        raise ValueError((ref,"new conflict with surveyed building",key))
    save_json(ROOT/".cache/frontages-plan.json",dict(pin=PIN,nested={},buildings=buildings,
              note="Independent provisional sites. The reference may be a road, a point or a construction area."))


def plane(f, a, c, inner, outer):
    return orient(Polygon([f.point(u,d) for u,d in
                          [(a,inner),(c,inner),(c,outer),(a,outer)]]),sign=1)


def rib(f, a, width, bottom, top, front, back, material):
    # A projecting bent blade with solid returns and a separate soffit.
    b = f.b
    def node(i,right,side):
        u = a+width*right
        depth = front[i] if side else (front[i]+back if back<0 else back)
        return (*f.point(u,depth),bottom+(top-bottom)*i/(len(front)-1))
    for i in range(len(front)-1):
        b.face(material,[node(i,0,1),node(i+1,0,1),node(i+1,1,1),node(i,1,1)])
        for side in [0,1]:
            q = [node(i,side,0),node(i,side,1),node(i+1,side,1),node(i+1,side,0)]
            b.face(material,q if side==0 else q[::-1])
    for i in [0,len(front)-1]:
        q = [node(i,0,0),node(i,1,0),node(i,1,1),node(i,0,1)]
        b.face(4 if not i else material,q if not i else q[::-1])


def wellness(b, lot, h):
    shell,f = plinth(b,lot,63,5.04,21.4,1,recess=7.33,drive=True)
    f.piers([(.054,.11),(.514,.542),(.858,.913)],0,4.84,1.01,7)
    f.strip(.033,.954,3.98,4.32,1.41,8)
    f.pane(.16,.796,.01,3.98,-4.77,8)
    planter(f,.012,.168,0,1.49,5)
    planter(f,.716,.966,0,1.48,8)
    for a in [.049,.102,.778,.83,.937]:
        tropical(f,a,-.51,1.83)
    f.strip(.043,.952,4.38,21.12,.13,8)
    for i in range(5):
        f.strip(.04,.96,4.4+3.32*i,5.55+3.32*i,.21,12)
    # Repeated bronze fins sweep out over the drive. Depth varies vertically
    # and across the facade. There is open space between the blades.
    for i in range(43):
        a = .053+i*.0209
        depths = [.43+1.07*(.5+.5*sin(k*.83-a*5.1+.6))
                  for k in range(13)]
        rib(f,a,.0056,4.28,21.13,depths,-.17,5 if i%7 else 12)
    for i in range(6):
        y = 4.5+3.26*i
        f.strip(.046,.954,y,y+.14,.28,12)
    for side in [151,331]:
        t = facing(b,shell,side)
        for i in range(4):
            t.strip(.23,.94,6.4+3.4*i,7.86+3.4*i,.26,6)
    core = inset(lot,5.86)
    b.perimeter(core,21.4,h-6.78,7)
    f = facing(b,core,61)
    f.gallery(.263,.7,21.4,h-6.78,21,2.36,rail=13)
    f.piers([(.023,.139),(.192,.26),(.7,.754),(.876,.981)],21.4,h-.88,1.76)
    for a in [.14,.76]:
        f.glazing(a,a+.11,21.4,h-6.78,21,gap=.1)
    for side in [151,331,241]:
        t = facing(b,core,side)
        t.glazing(.115,.854,21.4,h-6.78,21,7,gap=.14)
        t.piers([(.013,.12),(.558,.6),(.868,.98)],21.4,h-5.6,.94)
    shelf(b,inset(lot,3.1),h-6.78,h-6.18,7,True)
    street_piers(b,core,h-6.18,h-2.44,6.37,.56,.76,7)
    shelf(b,inset(lot,3.46,5),h-2.63,h-1.95,7,True)
    peak = inset(lot,8.2)
    shelf(b,peak,h-6.18,h-1.11,1)
    # A pale curved brow above an open rooftop terrace.
    for t in [facing(b,core,61),facing(b,core,241)]:
        def edge(i,d,offset):
            u = i/22
            return (*t.point(.096+.808*u,d),h-2.07*(2*u-1)**2-offset)
        for i in range(22):
            for d in [.13,2.32]:
                q = [edge(i,d,.69),edge(i,d,0),edge(i+1,d,0),edge(i+1,d,.69)]
                b.face(7,q if d>1 else q[::-1])
            for side in [0,.69]:
                q = [edge(i,.13,side),edge(i+1,.13,side),edge(i+1,2.32,side),edge(i,2.32,side)]
                b.face(7 if not side else 4,q if not side else q[::-1])
        for i in [0,22]:
            q = [edge(i,.13,.69),edge(i,.13,0),edge(i,2.32,0),edge(i,2.32,.69)]
            b.face(7,q if i else q[::-1])


def next_site(b,lot,h):
    # A dated construction stage. Keep the floor edges, formwork, unfinished
    # walls and the protected walkway legible instead of filling in apartments.
    b.palette.extend([0xa87d65,0x52769b,0xe69951])
    apron = inset(lot,2.28)
    floor = inset(lot,5.05)
    shelf(b,apron,0,.29,11)
    shelf(b,inset(lot,13),.27,h-.18,1)
    shelf(b,inset(lot,12.7),h-.18,h,7)
    f = facing(b,apron,63)
    f.piers([(.013,.222),(.509,.992)],0,2.36,.38,8)
    for i in range(9):
        x = .016+i*.119
        f.strip(x,x+.005,0,3.37,2.11,6)
    # Continuous corrugated shelter. Expose the sloping fascia and trusses at
    # both ends. The wall behind it stays clear of the outer line of posts.
    def roof_point(x,d,dy=0):
        return (*f.point(x,d),4.71-.63*d+dy)
    for side in [0,-.19]:
        q = [roof_point(x,d,side) for x,d in
             [(.006,.31),(.994,.31),(.994,2.22),(.006,2.22)]]
        b.face(11 if not side else 4,q if not side else q[::-1])
    for i in range(17):
        x = .009+.0612*i
        for left,right in [(.36,2.21)]:
            b.face(6,[roof_point(x,left,-.12),roof_point(x,right,-.12),
                      roof_point(x,right,-.3),roof_point(x,left,-.3)])
    f.strip(.006,.994,3.07,3.32,2.22,6)
    for i in range(8):
        x = .015+.119*i
        f.pane(x,x+.11,.04,2.54,.411,15 if i%3 else 13)
        f.pane(x+.012,x+.093,1.46,1.89,.425,7 if i%2 else 3)
    for i in range(3):
        f.strip(.018,.979,4.65+.37*i,4.71+.37*i,.35,6)
    for i in range(10):
        f.strip(.523+.046*i,.527+.046*i,.23,2.26,.48,1)
    for i in range(23):
        y = 4.24+i*3.31
        plate = apron if i<5 else floor
        shelf(b,plate,y,y+.29,7 if i%3 else 1,True)
        street_piers(b,inset(plate,.66),.24 if not i else y-3.04,y,5.24,.55,.55,11)
        for k,t in enumerate(fronts(b,plate)):
            if i<12 and k%2==0:
                t.pane(.077,.353,y-2.99,y-.02,-.74,14)
            if i>=3 and i<20 and (k%2 or i>=15):
                # Open orange mesh bands punctuated by exposed floor edges.
                left = .038 if i>8 else .45
                right = .955 if (k+i)%3 else .715
                t.pane(left,right,y+.3,y+2.96,.24,5 if i%3 else 16)
                for j in range(6):
                    x = left+j*(right-left)/5
                    t.strip(x,x+.006,y+.26,y+3.31,.28,11)
            if i>=17 or i<4:
                for j in range(2):
                    t.strip(.012,.985,y+.68+.55*j,y+.79+.55*j,.12,15)
                for j in range(7):
                    t.strip(.016+.157*j,.023+.157*j,y+.28,y+1.49,.123,15)
    street_piers(b,inset(floor,.66),77.33,80.72,5.24,.45,.46,11)


def dovle(b,lot,h):
    # Blue glass returns around a recessed end stack. Projected bays sit on
    # different courses on each side of the narrow axis.
    b.palette.extend([0x385b73,0x2a4e66,0xbb8d63])
    shell,f = plinth(b,lot,63,4.83,9.6,5,drive=True,recess=6.6)
    f.strip(.086,.925,3.94,4.51,1.45,5)
    f.strip(.093,.919,4.48,4.67,1.51,16)
    f.piers([(.095,.137),(.779,.824)],.01,4.29,.89,5)
    f.pane(.144,.762,.01,3.96,-4.52,8)
    planter(f,.015,.215,0,1.45,5)
    planter(f,.73,.985,0,1.46,6)
    for a in [.072,.19,.783,.849,.929]:
        tropical(f,a,-.5,1.93)
    for t in fronts(b,shell):
        t.glazing(.015,.98,5.16,9.3,1,9,gap=.037,hue=14,apron=.04)
        t.strip(.024,.948,8.97,9.53,.97,5)
    core = inset(lot,3.83)
    b.perimeter(core,9.6,h-2.77,5)
    for k,t in enumerate(fronts(b,core)):
        short = abs(t.aspect(63))>.7
        if short:
            t.gallery(.268,.684,9.6,h-2.77,16,1.8,rail=8,sill=5)
            t.piers([(.226,.269),(.685,.739)],9.6,h-1.53,1.93,8)
            bands = [(.013,.226),(.739,.988)]
        else:
            bands = [(.007,.257),(.259,.628),(.67,.989)]
            t.strip(.633,.66,9.6,h-2.77,.32,8)
        for j,(a,c) in enumerate(bands):
            d = .37+.61*((k+j)%2)
            t.strip(a,c,9.6,h-2.77,d,15)
            for i in range(16):
                step = (h-12.37)/16
                y = 9.6+step*i
                front = d+.085
                if not short and (i+2*j+k)%5 in (0,1):
                    front += 1.22 if j==1 else 1.61
                    t.strip(a+.008,c-.008,y+.03,y+step-.07,front-.05,5)
                    t.strip(a,c,y,y+.31,front+.16,8)
                panes = 3 if short else 4
                t.glazing(a+.009,c-.009,y,y+step,1,panes,gap=.039,apron=.047,
                          depth=front,hue=14 if (i+j)%5==0 else 3)
        t.strip(.015,.984,h-3.12,h-2.54,1.3,5)
    shelf(b,core,h-2.77,h-2.55,6)
    crown(b,core,h-2.55,h,depth=2.28,shade=5)


def vita(b,lot,h):
    # Dark angular garage stones with green seams over an undercut ramp.
    shell,f = plinth(b,lot,246,4.71,18.8,8,drive=True,recess=6.63)
    f.piers([(.053,.107),(.699,.77),(.916,.977)],0,4.62,1.04,5)
    f.pane(.122,.683,.04,4.11,-4.1,8)
    f.strip(.043,.96,4.15,4.82,1.42,5)
    planter(f,.011,.176,0,1.42,4)
    planter(f,.715,.972,0,1.47,7)
    for u in [.062,.76,.834,.934]:
        tropical(f,u,-.49,1.68)
    for j in range(7):
        a = .025+j*.137
        rib(f,a,.114,4.35,18.64,[.35,.87+(j%2)*.41,1.49,.38+(j%3)*.4],.09,5)
        for i in range(3):
            planter(f,a+.115,a+.136,5.34+i*4.19+(j%2)*.92,1.22,2)
    for bearing in [156,336]:
        t = facing(b,shell,bearing)
        for i in range(4):
            t.strip(.076,.965,5.39+i*3,6.14+i*3,.72,5)
        t.piers([(.093,.122),(.461,.512),(.863,.914)],4.88,18.38,.81,1)
    f.strip(.114,.986,18.24,18.79,1.32,7)
    core = inset(lot,4.79)
    b.perimeter(core,18.8,h-2.92,7)
    f = facing(b,core,246)
    f.gallery(.117,.708,18.8,h-2.92,23,2.5,rail=13)
    f.piers([(.015,.112),(.719,.791),(.952,.99)],18.8,h,2.12,7)
    f.strip(.798,.946,18.8,h-2.54,.37,3)
    for i in range(24):
        y = 18.8+i*(h-21.72)/23
        f.strip(.79,.952,y,y+.24,.94,2)
    for bearing in [156,336,66]:
        t = facing(b,core,bearing)
        t.glazing(.047,.32,18.8,h-2.92,23,2,gap=.15)
        t.glazing(.419,.94,18.8,h-2.92,23,4,gap=.31)
        t.piers([(.326,.373),(.68,.706),(.943,.992)],18.8,h-1.5,.93,7)
    shelf(b,core,h-2.94,h-2.61,2)
    crown(b,core,h-2.61,h,depth=2.32)


def selva(b,lot,h):
    edge = inset(lot,1.65)
    shelf(b,edge,0,.16,9)
    for t in fronts(b,edge):
        t.strip(.007,.993,.16,1.58,.095,5 if t.aspect(264)>.76 else 11)
    f = facing(b,edge,264)
    f.strip(.011,.992,1.54,1.72,.14,3)
    for i in range(15):
        x = .018+i*.068
        f.strip(x,x+.009,.16,2.17,.29,11)
    for a in [.095,.199,.704,.885,.933]:
        tropical(f,a,-.38,1.18,.16)
    for a in [.32,.57]:
        f.strip(a,a+.006,.16,h,.43,8)
        for i in range(5):
            u = a+i*.012
            d = .46+.14*sin(i*1.57)
            f.strip(u,u+.012,2.34+i*.047,h-.036-i*.061,d,8 if i<4 else 5)
    planter(f,.69,.967,.16,1.38,9)
    planter(f,.025,.261,.16,1.22,6)


SITES = {"coco-wellness":wellness,"coco-next":next_site,"coco-dovle":dovle,
         "n6642217885":vita,"w1324578191":selva}


def build(b):
    b.palette.extend([0x15252d,0x527251,0x86a768,0xa5a098,0xb1997d,0x89b2b6])
    lot = orient(set_precision(make_poly(b.row["outline"]),0),sign=1)
    h = b.row["height"]
    SITES[b.ref](b,lot,h)
    b.groups.append([b.ref,h,"visual estimate",0,None,len(b.faces)])
    return "cincuentenario",h


if __name__ == "__main__":
    if sys.argv[1:]==["--plan"]:
        plan()
    elif sys.argv[1:]==["--bake"]:
        run(True,True,"frontages")
    elif len(sys.argv)==1:
        library("cincuentenario","Cincuentenario · Coco del Mar", refinements=True)
    else:
        raise SystemExit("Use --plan, --bake or no option.")
