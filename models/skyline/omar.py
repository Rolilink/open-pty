"""Park circuit, connecting paths and shared Parque Omar tools.
Original geometry CC0-1.0. Plan © OpenStreetMap contributors, ODbL 1.0.
Local axes are east, north, up. Source paths use east, south.
"""
from math import ceil, cos, dist, pi, sin, tau
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shapely import LineString, Point, Polygon, STRtree, get_parts, union_all
from cinta import (Part, Spine, bar, blend, direction, disk, left, positive,
                   shift, taper, unit)
from cinta_host import build
from concordia import slab, tube

PLAN=json.loads(Path(__file__).with_suffix(".plan.json").read_text())
PALETTE={
    "Soffit":("Concrete","666966"),
    "Track":("Concrete","696f6a"), "Edge":("Concrete","9eaca1"),
    "Joint":("Concrete","8f846c"), "Line":("Paint","f2ecd9"),
    "Steel":("Metal","667875"), "Shade cloth":("Paint","2c7668"),
    "Lamp glass":("Glass","f3efd0"), "Fire clay":("Paint","a24738"),
    "Masonry":("Concrete","e5e4d5"), "Orchid":("Paint","db7583"),
    "Slate":("Concrete","445459"), "Hazard":("Paint","f1bb4b"),
    "Dark timber":("Concrete","8e5a40"), "Chrome":("Metal","b4c5c7"),
    "Field":("Paint","579854"), "Mown":("Paint","63a559"),
    "Enamel":("Paint","4997b6"), "Pool":("Glass","4fa9bb"),
    "Rim":("Paint","dc6737"), "Play":("Paint","2298a4"),
    "Lawn":("Paint","88b76a"), "Rough":("Paint","77a660"),
    "Hillside":("Paint","719957"), "Path light":("Paint","bdcbb5"),
    "Understory":("Paint","316444"), "Canopy":("Paint","44815b"),
    "Young leaf":("Paint","73994f"), "Flame":("Paint","b96439")
}
GROUPS=["Running circuit","Cross paths","Street steps","Markings",
        "Lamps","Rest stops","Water and bins"]


def trace(e,key):
    # Polygon helpers strip closing vertices. A route may close as well.
    return [e.local(p)for p in e.features[key]["points"]]


def shape(e,key):
    ps=trace(e,key)
    if len(ps)==1:
        return Point(ps[0])
    if ps[0]==ps[-1]:
        return Polygon(ps).buffer(0)
    return LineString(ps)


def features(e,tag,*values):
    for key,f in e.features.items():
        value=f["tags"].get(tag)
        if value is not None and (not values or value in values):
            yield key


def masks(e,*,extra=()):
    """Index the open corridors and occupied lots before adding details."""
    data=list(extra)
    for key in e.features:
        tags=e.features[key]["tags"]
        if "building" in tags or tags.get("amenity")=="parking":
            data.append(shape(e,key).buffer(.86))
        elif tags.get("highway")in ("footway","steps","residential","service"):
            width={"footway":1.48,"residential":4.1,"service":2.49,"steps":1.49}[tags["highway"]]
            data.append(LineString(trace(e,key)).buffer(2.168 if key=="w48298501" else width))
        elif (tags.get("leisure")in ("playground","sports_centre","pitch","swimming_pool",
                                   "bleachers","picnic_table") or "sport"in tags
              or tags.get("amenity")in ("drinking_water","bench","waste_basket")
              or "barrier"in tags or key=="w560133177"):
            data.append(shape(e,key).buffer(1.03))
    grid=STRtree(data)
    return lambda p,gap:len(grid.query(Point(p),predicate="dwithin",distance=gap))==0


def road_mark(e,part,spine,a,b,v1,v2,material,lift):
    def corner(t,o):
        p=shift(spine.at(t),left(spine.tangent(t,1.737)),o)
        return (*p,e.ground(p)+lift)
    part.face(material,corner(a,v1),corner(b,v1),corner(b,v2),corner(a,v2))


def tracks(e):
    loop=Part(1,"Lit circuit · asphalt surface")
    links=Part(2,"Paths and cut-throughs")
    edge=Part(1,"Mid Running edge bands")
    line=Part(4,"Mid Short painted divisions")
    labels=Part(4,"Near Distance bars and arrowheads")
    lengths=0.
    for i,key in enumerate(e.area["paths"]):
        spine=Spine(trace(e,key))
        lengths+=spine.length
        long=key==e.area["feature"]
        half=1.976 if long else 1.383 if spine.length>140 else 1.069
        y=.484 if long else .395+(i%5)*.008
        tint="Track" if long else ("Path" if spine.length<146 else "Edge")
        knots=list(spine.between(0,spine.length,3.7))
        for a,b in zip(knots,knots[1:]):
            # The west side of the ballpark drops sharply to the circuit.
            # Follow both shoulders and the centre there instead of spanning
            # a terrain break with a four-metre-wide chord.
            p=spine.at((a+b)/2)
            x,z=p[0]+e.area["base"][0],e.area["base"][1]-p[1]
            if long and 1046<x<1104 and -3431<z<-3336:
                for u,v in zip((-half,-.93,0,.93),(-.93,0,.93,half)):
                    for j in range(4):
                        lo=a+(b-a)*j/4
                        road_mark(e,loop,spine,lo,lo+(b-a)/4,u,v,tint,y)
            else:
                road_mark(e,loop if long else links,spine,a,b,-half,half,tint,y)
            if long:
                for v in (-1.852,1.852):
                    road_mark(e,edge,spine,a,b,v-.093,v+.093,"Line",.523)
        if not long:
            continue
        assert 3289<spine.length<3291
        for i in range(3,int(spine.length)-3,6):
            road_mark(e,line,spine,i,i+1.386,-.052,.052,"Hazard",.529)
        for i in range(47,int(spine.length)-18,100):
            for sign in [-1,1]:
                x=i+sign*1.7
                v=sign*.872
                road_mark(e,labels,spine,x-.64,x+.64,v-.073,v+.073,"Line",.544)
                u=spine.tangent(x)
                n=left(u)
                q=shift(spine.at(x),n,v)
                tri=positive([shift(q,u,.94*sign),
                    shift(shift(q,u,.354*sign),n,.346),
                    shift(shift(q,u,.354*sign),n,-.346)])
                labels.face("Line",*[(*p,e.ground(p)+.551)for p in tri])
    for obj in (loop,links,edge,line,labels):
        obj.finish()
    assert 7578<lengths<7580
    print("MODEL paths",len(e.area["paths"]),round(lengths,2))


def steps(e):
    structure=Part(3,"Step runs and stone cheeks")
    railing=Part(3,"Near Bright stair nosings and rails")
    # A through path crosses the intermediate landing of w562318547.
    reserve=union_all([LineString(trace(e,k)).buffer(1.376)for k in e.area["paths"]])
    for key in e.area["stairs"]:
        ps=trace(e,key)
        for a,b in zip(ps,ps[1:]):
            if e.ground(a)>e.ground(b):
                a,b=b,a
            start=e.ground(a)+.442
            rise=e.ground(b)-e.ground(a)
            count=max(1,round(rise/.153))
            axis=unit(a,b)
            v=left(axis)
            for j in range(count):
                p,q=[blend(a,b,t/count)for t in (j,j+1)]
                y=start+rise*(j+1)/count
                bar(structure,"Block",p,q,2.236,y-.355,y,"Curb")
                r=shift(p,axis,.096)
                bar(railing,"Hazard",shift(r,v,-1.024),shift(r,v,1.024),.081,y+.002,y+.019)
            for sign in (-1,1):
                p,q=[shift(t,v,sign*1.097)for t in (a,b)]
                rail=LineString([p,q])
                for g in get_parts(rail.difference(reserve)):
                    if g.length<.927:
                        continue
                    u,w=g.coords[0],g.coords[-1]
                    lo,hi=[start+rise*dist(p,t)/rail.length for t in (u,w)]
                    slab(structure,u,w,.154,lo+.215,hi+.215,.439,"Block","Curb")
                    tube(railing,"Steel",(*u,lo+1.064),(*w,hi+1.064),.045)
                    for t in (0,.5,1):
                        pt=blend(u,w,t)
                        y=lo+(hi-lo)*t
                        taper(railing,"Steel",(*pt,y+.147),(*pt,y+1.061),.046,.042)
    structure.finish()
    railing.finish()


def lamps(e):
    posts=Part(5,"Single-arm standards")
    light=Part(5,"Near Lenses and reflectors")
    spine=Spine(trace(e,e.area["feature"]))
    clear=masks(e)
    count=0
    for i in range(16,int(spine.length)-9,42):
        a=spine.at(i)
        v=left(spine.tangent(i))
        for sign in (1,-1):
            p=shift(a,v,sign*2.819)
            if clear(p,.387):
                break
        else:
            continue
        y=e.ground(p)
        q=shift(p,v,-sign*1.314)
        taper(posts,"Block",(*p,y-.209),(*p,y+.675),.184,.143)
        taper(posts,"Steel",(*p,y+.606),(*p,y+5.826),.096,.063,5)
        tube(posts,"Steel",(*p,y+5.733),(*q,y+5.998),.048,5)
        c=shift(q,v,sign*.617)
        bar(light,"Steel",q,c,.293,y+5.806,y+6.005)
        bar(light,"Lamp glass",q,c,.254,y+5.731,y+5.811)
        count+=1
    posts.finish()
    light.finish()
    print("MODEL path lights",count)


def stops(e):
    rest=Part(6,"Mid Mapped benches and picnic tables")
    trim=Part(6,"Near Seat slats and backs")
    service=Part(7,"Mid Drinking points and bins")
    paths=[LineString(trace(e,k))for k in e.area["paths"]]
    for key in e.area["refs"]:
        if not key.startswith("n"):
            continue
        p=e.node(key)
        tags=e.features[key]["tags"]
        kind=tags.get("amenity") or tags.get("leisure")
        path=min(paths,key=lambda g:g.distance(Point(p)))
        t=path.project(Point(p))
        a,b=[path.interpolate(x).coords[0]for x in (max(0,t-.72),min(path.length,t+.72))]
        u=unit(a,b)
        v=left(u)
        if Point(shift(p,v,.4)).distance(path)>Point(p).distance(path):
            v=shift((0,0),v,-1)
        def at(x,z=0):
            return shift(shift(p,u,x),v,z)
        y=e.ground(p)
        if kind in ("bench","picnic_table"):
            picnic=kind=="picnic_table"
            for x in (-.673,.673):
                bar(rest,"Block",at(x,-.713 if picnic else -.226),
                    at(x,.713 if picnic else .226),.179,y-.215,y+.426)
            for t in (-.713,.713)if picnic else (0,):
                bar(rest,"Seat",at(-.954,t),at(.954,t),.452,y+.369,y+.525)
                for z in (-.145,0,.145):
                    bar(trim,"Timber" if picnic else "Curb",at(-.967,t+z),at(.967,t+z),
                        .135,y+.52,y+.568)
            if picnic:
                for x in (-.61,.61):
                    bar(rest,"Timber",at(x,-.251),at(x,.251),.11,y+.336,y+.889)
                bar(rest,"Dark timber",at(-1.061),at(1.061),.785,y+.857,y+.972,"Timber")
            else:
                bar(trim,"Block",at(-.917,-.193),at(.917,-.193),.118,y+.512,y+.934,"Curb")
        elif kind=="drinking_water":
            service.prism("Steel",disk(p,.187,8),y-.116,y+.847)
            service.prism("Chrome",disk(p,.269,10),y+.818,y+.923)
            service.prism("Rain",disk(p,.194,10),y+.92,y+.94)
            taper(service,"Iron",(*at(.16),y+.866),(*at(.16),y+1.095),.037,.037)
            tube(service,"Chrome",(*at(.16),y+1.086),(*at(.051),y+1.02),.03)
        elif kind=="waste_basket":
            service.prism("Screen",disk(p,.284,8),y-.086,y+.902)
            service.prism("Iron",disk(p,.309,8),y+.874,y+.963,"Slate")
    rest.finish()
    trim.finish()
    service.finish()


def assemble(e):
    tracks(e)
    steps(e)
    lamps(e)
    stops(e)


if __name__=="__main__":
    build("omar",PLAN,assemble,PALETTE,GROUPS)
