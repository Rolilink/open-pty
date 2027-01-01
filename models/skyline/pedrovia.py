# SPDX-License-Identifier: GPL-3.0-or-later
"""Z3 #1584 · Pedro Miguel service paving. Run with bpy 5.3.1 and Shapely 2.1.

Artwork © Open PTY contributors, CC BY 4.0. Projected OSM plan and rail
clearances © OpenStreetMap contributors, ODbL 1.0, Panama 2026-12-26.
Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus
Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European
Union and ESA. All rights reserved. See TERRAIN.md for terms and disclaimer.
WGS84 one arc-second DSM, EGM2008 m, resampled and adjusted by Open PTY.
The bank is engineered display geometry. No surveyed grades or traffic claims.

Quick interpretation. 77615343 and pmnorte-0 inform short striped posts,
mown verge and open wire fence. 92135448 informs planting and light edging.
Locations, dimensions and finishes are estimates. No image data used.
2027-01-01: fit the shared w854960187 / w62161647 apron to w1201833018.
2027-01-01: seat the w62161163 / w62161154 bend at the same track,
confine concrete to its bed and omit speculative edge paint at the fences.
"""
from collections import Counter
from functools import cache
from hashlib import sha256
import json
from math import ceil, dist, floor, tau
from pathlib import Path
from random import Random
import subprocess
import sys

import shapely as s
from shapely import LineString, Point, Polygon, union_all

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cinta import Part, REPO, ROOT, Spine, bar, blend, direction, disk, left, shift, taper, unit
from cinta_host import build, check

PLAN = json.loads((ROOT / "pedromiguel.plan.json").read_text())
GROUPS = ["Service asphalt", "Aisles and concrete aprons", "Rolled edges and foundations",
          "Mown shoulders", "Repairs and paint", "Observation verge", "Shade and light"]
COLORS = {
    "Binder": ("Concrete", "65696b"), "Seal": ("Concrete", "545a5d"),
    "Weathered": ("Concrete", "767979"), "Apron": ("Concrete", "b8b6a9"),
    "Lip": ("Concrete", "9c9e99"), "Bed": ("Concrete", "797b73"),
    "Straw": ("Paint", "a5ae64"), "Cut grass": ("Paint", "859d55"),
    "Mown": ("Paint", "8ea65d"), "Worn": ("Paint", "d3ceaf"),
    "Saffron": ("Paint", "edb348"), "Tar": ("Paint", "303636"),
    "Enamel": ("Paint", "339474"), "Zinc": ("Metal", "9ca9aa"),
    "Wire": ("Metal", "778589"), "Lens": ("Glass", "f7e8b8"),
    "Bole": ("Concrete", "76604a"), "Canopy": ("Paint", "366144"),
    "New leaf": ("Paint", "689348"), "Oil green": ("Paint", "517d3b"),
}

# Read the same public bank quads as the host, including the depressed
# outer rim. bankGround alone omits that rim and the planar facets.
RELIEF = """
import {readFileSync as read} from 'node:fs'
import {makeTerrain} from './src/relief.js'
import {approaches,bankGround} from './src/banks.js'
const b=read('public/relief/heights.bin')
const raw=makeTerrain(JSON.parse(read('public/relief/grid.json')),
                      b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength))
"""
BANKS = RELIEF + """
const quads=[]
approaches({tint(){},triangle(){},quad(...p){quads.push(p)}},raw)
console.log(JSON.stringify(quads))
"""

# Use the host's continuous track grade before the bank rim is sunk.
# Retain the actual Float32 head and rack edges for the vertical returns.
CROSSING = RELIEF + """
import {grade} from './scripts/display_grade.mjs'
import {tileMeshes} from './src/geometry.js'
import {Color} from 'three'
const {points,track}=JSON.parse(read(0))
const ground=bankGround(raw,grade)
const data={roads:[],buildings:[],lockSite:'west',lockBase:raw,corridors:[track]}
const faces=[], tint=new Color()
for(const {geometry} of tileMeshes(data,new Set(),grade)){
    const {position,color}=geometry.attributes
    for(let i=0;i<position.count;i+=3){
        const finish=tint.fromBufferAttribute(color,i).getHex()
        if(finish===0xcdd1c8 || finish===0x42494a)
            faces.push([i,i+1,i+2].map(j=>[position.getX(j),position.getY(j),position.getZ(j)]))
    }
}
console.log(JSON.stringify([points.map(p=>ground(...p)),faces]))
"""


def uv(p):
    x,y = p
    return .7460553253*x-.6658839626*y, .6658839626*x+.7460553253*y


def terrain(e):
    assert e.area["base"] == [-10173,-5178]
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    for name, digest in (
        ("heights.bin", "5f90b64baddbd9aaa1abb8e2cce21f91092c22d3f0b7d96c83f9ce3bff14377e"),
        ("districts.bin", "e715ed41e20666520d333ddb78a3c04f2ea9497f21fea79339790d72012baa5d")):
        assert sha256((REPO/"public/relief"/name).read_bytes()).hexdigest() == digest
    bank = {}
    lines = []
    for cell in json.loads(subprocess.check_output(
            ["node","--input-type=module","-e",BANKS],cwd=REPO)):
        points = [e.local((x,z)) for x,h,z in cell]
        u,v = map(round,uv(points[0]))
        if v < 50:
            continue
        bank[u,v] = [q[1] for q in cell]
        lines.extend([LineString(points+[points[0]]), LineString(points[::2])])

    def surface(p):
        u,v = uv(p)
        i,j = 5*floor(u/5),5*floor(v/5)
        h = e.ground(p)
        if (i,j) not in bank:
            return h
        a,b = (u-i)/5,(v-j)/5
        A,B,C,D = bank[i,j]
        return max(h,A*(1-max(a,b))+C*min(a,b)+B*max(0,a-b)+D*max(0,b-a))

    # In local east/north the SW-NE terrain diagonals have positive slope.
    # Every coarser terrain edge is also an edge of this lattice.
    for x in range(-247,459,5):
        lines.append(LineString([(x,-198),(x,397)]))
    for y in range(-198,398,5):
        lines.append(LineString([(-247,y),(458,y)]))
    for x in range(-842,459,5):
        lines.append(LineString([(x,-198),(x+595,397)]))
    e.surface = surface
    return lines


def envelope(e):
    roads = {k: LineString(e.way(k)) for k in e.area["refs"]}
    buildings = {k: Polygon(e.way(k)) for k,f in e.features.items() if "building" in f["tags"]}
    assert len(roads)==24 and len(buildings)==15
    assert {int(k[1:]) for k in roads}==set(e.area["suppress"])
    assert all(PLAN["widths"][k]==4 for k in roads)
    # Join only shared ends. Single-ended spurs keep their exact flat cut.
    ends = Counter(p for r in roads.values() for p in (r.coords[0],r.coords[-1]))

    def ribbon(radius):
        return union_all([r.buffer(radius,cap_style="flat",quad_segs=4) for r in roads.values()]
                         + [Point(q).buffer(radius,quad_segs=4) for q,n in ends.items() if n>1])

    # The simplified retained way has a slightly different tangent at the
    # throat. Respect both the plan and the projected, overlapping end caps
    # used by Batch.street for the 11 m road.
    main = "w620917934"
    width = PLAN["widths"][main]
    tile = json.loads((REPO/"public/city"/(PLAN["tiles"][main]+".json")).read_text())
    retained = next(pts for k,w,_,pts in tile["roads"] if "w"+str(k)==main and w==width)
    edge = [LineString(e.way(main)).buffer(width/2)]
    for a,b in zip(retained,retained[1:]):
        a,b = e.local(a),e.local(b)
        t = unit(a,b)
        edge.append(LineString([shift(a,t,-.09*width),shift(b,t,.09*width)])
                    .buffer(width/2,cap_style="flat"))
    e.highway = union_all(edge)
    e.blocks = union_all(list(buildings.values()))
    e.center = union_all(list(roads.values()))
    nominal = ribbon(2)
    for k,b in buildings.items():
        hits = {n:round(r.distance(b),3) for n,r in roads.items()
                if r.buffer(2,cap_style="flat").intersects(b)}
        if hits:
            print("TRIM",k,hits,"m from axis")
    assert e.center.distance(e.blocks)>.68
    # Leave 12 cm at walls. Never move a mapped centre to gain width.
    keep = e.blocks.buffer(.12,quad_segs=3).union(e.highway.buffer(.001))
    e.paving = nominal.difference(keep)
    assert e.center.difference(e.highway).difference(e.paving.buffer(.001)).is_empty
    print("PAVEMENT",round(e.center.length,2),"m, wall trim",
          round(nominal.intersection(e.blocks.buffer(.12,quad_segs=3)).area,2),"m²")

    # Released tracks are exclusion and height controls only. Do not draw
    # another sleeper bed. Keep the turnout as well as the through line.
    corridors = json.loads((REPO/"public/corridors.json").read_text())
    tracks = [(key,pts) for tile in sorted({PLAN["tiles"][k] for k in roads})
              for kind,key,_,pts,*_ in corridors[tile] if kind=="rail"
              and key in {"w1201833017","w1201833018","w1201833019","w1115779042"}]
    # Pin just the adjacent released controls from the same extract.
    controls = json.dumps([retained,tracks],separators=(",",":")).encode()
    assert sha256(controls).hexdigest()=="a420c1ad505c874ece503e665dd3b00636e4631d910d2d58662af8cb7f3d8a99"
    e.rail = union_all([LineString([e.local(q) for q in pts]) for _,pts in tracks])
    e.track, = [row for row in corridors[PLAN["tiles"]["w854960187"]] if row[1]=="w1201833018"]
    margin = keep.union(e.rail.buffer(1.22,quad_segs=4)).union(e.highway.buffer(1.05))
    e.lip = ribbon(2.34).difference(margin).union(e.paving)
    e.lawn = ribbon(3.62).difference(margin).union(e.lip)
    assert min(uv(q)[1] for q in s.get_coordinates(e.lawn))>50
    e.routes = {k:Spine(list(r.coords)) for k,r in roads.items()}
    e.aisles = union_all([r.buffer(2.3,cap_style="flat") for k,r in roads.items()
                          if "service" in e.features[k]["tags"]]).intersection(e.paving)
    e.gate = Point(e.way("w62161163")[0])


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def add_edges(border,ring):
    for p,q in zip(ring,ring[1:]):
        if (q,p) in border:
            border.remove((q,p))
        else:
            border.add((p,q))


def crossing(e,triangles,finished):
    junction = Point(e.way("w854960187")[0])
    assert junction.coords[0] in e.way("w62161647")
    assert e.gate.coords[0] == e.way("w62161154")[-1]
    crossings = junction.union(e.gate)
    # Include the oblique run along the service lane. Ease out beyond
    # the last bed overlap and across the existing 2.2 m transition.
    nearby = triangles[s.dwithin(triangles,crossings,30)]
    vertices = s.extract_unique_points(s.GeometryCollection(nearby))
    points = s.get_parts(vertices)
    points = points[s.dwithin(points,crossings,30) & s.dwithin(points,e.rail,3.38)]
    x,z = e.area["base"]
    sample = [[x+a,z-b] for a,b in s.get_coordinates(points)]
    grades,faces = json.loads(subprocess.check_output(
        ["node","--input-type=module","-e",CROSSING],cwd=REPO,
        input=json.dumps(dict(points=sample,track=e.track)).encode()))

    def ease(t):
        t = min(1,max(0,t))
        return t*t*(3-2*t)

    fit = {}
    for pt,h in zip(points,grades,strict=True):
        weight = ease((30-pt.distance(crossings))/5)*ease((3.38-pt.distance(e.rail))/2.2)
        # Estimated +100 mm wearing course between bed (+60) and rack (+132).
        fit[pt.coords[0]] = h+.10,weight

    # The host owns the thin top strips. Clip before cancelling shared
    # edges so the returns also close the ends at the pavement boundary.
    border = set()
    heights = {}
    for face in faces:
        a,b,c = [e.local((x,z)) for x,h,z in face]
        strip = Polygon([a,b,c])
        if strip.distance(crossings)>25:
            continue
        A,B,C = [v[1] for v in face]
        for piece in s.get_parts(s.orient_polygons(strip.intersection(finished))):
            if not piece.area:
                continue
            ring = list(piece.exterior.coords)
            add_edges(border,ring)
            for p in ring[:-1]:
                # Interpolate new cut vertices on the retained triangle.
                heights[p] = A+((B-A)*cross(a,p,c)+(C-A)*cross(a,b,p))/cross(a,b,c)
    assert border and Counter(p for p,q in border)==Counter(q for p,q in border)
    webs = Part(3,"Crossing · rail and rack side returns")
    for a,b in sorted(border):
        webs.face("Iron",(*a,heights[a]-.12),(*b,heights[b]-.12),
                  (*b,heights[b]),(*a,heights[a]))
    webs.finish()
    return fit


def pave(e, lines):
    # Node every layer together. One triangle owns each patch of a junction.
    # Shared vertices interpolate between asphalt, gutter and cut grass.
    bands = [e.paving,e.lip,e.lawn,e.rail.buffer(1.18,quad_segs=4),
             e.highway.buffer(6)]
    lines.extend(g.boundary for g in [*bands,e.aisles])
    linework = s.intersection(lines,e.lawn.buffer(.6,quad_segs=2))
    cells = s.get_parts(s.polygonize(s.get_parts(union_all(linework,grid_size=.001))))
    for g in [*bands,e.aisles]:
        s.prepare(g)
    cells = cells[s.contains(e.lawn,s.point_on_surface(cells))]
    triangles = s.get_parts(s.constrained_delaunay_triangles(cells))
    middle = s.centroid(triangles)
    road = s.contains(e.paving,middle)
    lip = s.contains(e.lip,middle)
    aisle = s.contains(e.aisles,middle)
    # Check the final snapped partition as well as the design envelopes.
    # Only the last 5.79 m of w62161271 belong to retained highway paving.
    skin = s.coverage_union_all(triangles)
    finished = s.coverage_union_all(triangles[road])
    assert skin.is_valid and abs(skin.area-s.area(triangles).sum())<1e-6
    assert skin.disjoint(e.highway) and skin.distance(e.blocks)>.10
    assert finished.is_valid and min(uv(q)[1] for q in s.get_coordinates(skin))>50
    assert e.center.difference(e.highway).difference(finished.buffer(.002)).is_empty
    fit = crossing(e,triangles,finished)
    asphalt = Part(1,"Service network · merged junctions")
    apron = Part(2,"Aisles and rail crossing aprons")
    gutter = Part(3,"Sloping aggregate lips")
    toe = Part(3,"Pavement cut edges and buried returns")
    grass = Part(4,"Close cut grass on both shoulders")

    @cache
    def top(p):
        pt = Point(p)
        rail = pt.distance(e.rail)
        approach = max(0,1-pt.distance(e.highway)/6)
        # Released rail rack +.132, heads +.15. The main road is +.485.
        lift = .078+.062*min(1,max(0,(rail-1.18)/2.2))+.345*approach
        fall = min(1,pt.distance(e.paving)/.34)*.058 + min(1,pt.distance(e.lip)/1.15)*.055
        ground = e.surface(p)
        if p in fit:
            target,weight = fit[p]
            lift += weight*max(0,target-ground-lift)
        return (*p,ground+max(.027,lift-fall))

    border = set()
    faces = []
    surfaces = []
    for i,coords in enumerate(s.get_coordinates(triangles).reshape(-1,4,2)):
        a,b,c = [tuple(q) for q in coords[:3]]
        if cross(a,b,c)<0:
            b,c = c,b
        face = top(a),top(b),top(c)
        add_edges(border,(a,b,c,a))
        mid = middle[i]
        if road[i]:
            # Keep asphalt around the bend up to the oblique rail apron.
            if mid.distance(e.rail)<1.18:
                apron.face("Apron",*face)
            elif aisle[i]:
                apron.face("Weathered",*face)
            else:
                asphalt.face("Binder",*face)
        elif lip[i]:
            gutter.face("Lip",*face)
        else:
            grass.face("Mown" if floor(uv(mid.coords[0])[0]/11)%3==0 else "Cut grass",*face)
        faces.append(face)
        surfaces.append(triangles[i])
    for a,b in sorted(border):
        p,q = top(a),top(b)
        toe.face("Bed",(*a,e.surface(a)-.12),(*b,e.surface(b)-.12),q,p)
    for part in (asphalt,apron,gutter,toe,grass):
        print(part.name,len(part.faces))
        part.finish()

    # Check every support plane, including the approaches where the bed
    # and visible bank can be several metres apart.
    def clear(face):
        a,b,c = face
        p = tuple((x+y+z)/3 for x,y,z in zip(a,b,c))
        return p[2]-e.surface(p[:2])
    gaps = [clear(t) for t in faces]
    print("SUPPORT",min(gaps),max(gaps))
    assert min(gaps)>.01 and max(gaps)<.5
    index = s.STRtree(surfaces)

    def height(q):
        for i in index.query(Point(q)):
            a,b,c = faces[i]
            u,v = cross(a,q,c)/cross(a,b,c),cross(a,b,q)/cross(a,b,c)
            if min(u,v,1-u-v)>=-1e-7:
                return a[2]*(1-u-v)+b[2]*u+c[2]*v
        return e.surface(q)
    e.height = height

    def inlay(part,color,shape,lift):
        # Split each applied detail on the actual pavement triangles.
        for i in sorted(index.query(shape)):
            piece = surfaces[i].intersection(shape)
            if piece.area<.00002:
                continue
            for tri in s.constrained_delaunay_triangles(piece).geoms:
                if tri.area<.00001:
                    continue
                pts = list(tri.exterior.coords)[:3]
                if cross(*pts)<0:
                    pts.reverse()
                part.face(color,*((*p,height(p)+lift) for p in pts))
    e.inlay = inlay


def beside(r,d,w):
    return shift(r.at(d),left(r.tangent(d,.45)),w)


def touches(e,shape):
    return (shape.distance(e.paving)<.35 or shape.distance(e.rail)<1.8 or
            shape.distance(e.blocks)<.55 or shape.distance(e.highway)<1.5)


def finish_edges(e,rng):
    paint = Part(5,"Mid Worn edge paint and gutter irons")
    patches = Part(5,"Mid Resurfaced lengths")
    wear = Part(5,"Near Faded chips and repair seams")
    slots = Part(3,"Near Grate slots")
    blades = Part(4,"Near Stubble and grass seed heads")
    for k,r in e.routes.items():
        # Keep repairs and painted fragments away from rail paths and
        # turns. Only follow a single mapped tangent at a time.
        aisle = "service" in e.features[k]["tags"]
        for start,end in zip(r.d,r.d[1:]):
            t = unit(r.at(start),r.at(end))
            n = left(t)

            def rect(d,off,length,width,skew=0):
                p = shift(r.at(d),n,off)
                return Polygon([shift(shift(p,t,x+skew*y),n,y) for x,y in
                                [(0,0),(length,0),(length,width),(0,width)]])

            if end-start>19:
                d = rng.uniform(start+4,end-10)
                shape = rect(d,-1.96,rng.uniform(.65,4.3),3.92,rng.uniform(-.15,.15))
                if (e.paving.contains(shape) and shape.distance(e.rail)>2
                        and shape.distance(e.gate)>10):
                    e.inlay(patches,"Seal",shape,.006)
                    e.inlay(wear,"Tar",rect(d,-1.52,.038,2.7),.013)

            for side in (-1,1):
                d = start+rng.uniform(2.5,5)
                while d<end-3:
                    length = min(end-d-1,rng.uniform(1.1,5.2))
                    off = 1.82*side
                    # Do not continue a stripe over a junction.
                    shape = rect(d,off-.042,length,.084)
                    if (not aisle and e.paving.contains(shape) and shape.distance(e.rail)>2
                            and e.paving.boundary.distance(shape)<.2
                            and Point(beside(r,d+length/2,side*2.08)).distance(e.paving)>.04):
                        # No confirmed edge lines on the two fenced approaches.
                        # Draw the same random cuts to keep other roads unchanged.
                        marked = shape.distance(e.gate)>35
                        if marked:
                            e.inlay(paint,"Worn",shape,.015)
                        for j in range(3):
                            cut = rect(d+rng.uniform(.01,length-.32),off-.044,
                                       rng.uniform(.055,.3),rng.uniform(.025,.08),.27)
                            if marked:
                                e.inlay(wear,"Weathered",cut,.019)
                    d += length+rng.uniform(3,9)
                if end-start>17:
                    d = rng.uniform(start+4,end-5)
                    grate = rect(d,side*2.17-.116,.69,.232)
                    if (e.lip.contains(grate) and grate.distance(e.paving)>.02
                            and grate.distance(e.rail)>2):
                        e.inlay(paint,"Wire",grate,.009)
                        for j in range(7):
                            e.inlay(slots,"Tar",rect(d+.05+.09*j,side*2.17-.09,.05,.18),.014)

        for j in range(int(r.length/4)):
            d = rng.uniform(1,r.length-1)
            p = beside(r,d,rng.choice([-1,1])*rng.uniform(2.47,3.4))
            pt = Point(p)
            if not e.lawn.contains(pt) or pt.distance(e.lip)<.16 or touches(e,pt):
                continue
            for i in range(4):
                a = shift(p,direction(rng.random()*tau),rng.uniform(.01,.094))
                b = shift(a,direction(rng.random()*tau),.044)
                tip = shift(a,direction(rng.random()*tau),.046)
                h = e.height(a)
                blades.face(rng.choice(("Straw","Lime","Oil green")),
                            (*a,h-.017),(*b,e.height(b)-.017),(*tip,h+rng.uniform(.049,.124)))

    for part in (paint,patches,wear,slots,blades):
        part.finish()


def beam(part,material,a,b,width,depth,first,last):
    """Horizontal-section beam following the rake between post centres."""
    n = left(unit(a[:2],b[:2]))
    def profile(p):
        return [(*shift(p,n,s*width/2),p[2]+z*depth/2)
                for s,z in ((-1,-1),(1,-1),(1,1),(-1,1))]
    lo,hi = profile(a),profile(b)
    if first:
        part.face(material,*reversed(lo))
    if last:
        part.face(material,*hi)
    for j in range(4):
        part.face(material,lo[j-1],lo[j],hi[j],hi[j-1])


def observation(e):
    # Two separate returns. Leave the entire rail crossing and the
    # junction free. The fence and checker posts have no operational role.
    posts = Part(6,"Striped cast posts · observation side")
    frames = Part(6,"Open fence returns and green toe")
    wire = Part(6,"Near Diagonal wire weave")
    trim = Part(6,"Mid Post collars and fence ties")
    for key,first,last in (("w62161163",6,31),("w62161154",339,370)):
        r = e.routes[key]
        count = ceil((last-first)/2.65)
        old = None
        for i in range(count+1):
            d = first+(last-first)*i/count
            p = beside(r,d,-3.37)
            y = e.height(p)
            assert not touches(e,Point(p))
            taper(frames,"Zinc",(*p,y-.18),(*p,y+1.49),.052,.046)
            taper(trim,"Curb",(*p,y+1.48),(*p,y+1.535),.056,.018)
            if old:
                q,h = old
                assert not touches(e,LineString([p,q]))
                for z,w,b,mat in ((.015,.17,.225,"Enamel"),(1.43,.055,.055,"Zinc")):
                    beam(frames,mat,(*q,h+z),(*p,y+z),w,b,i==1,i==count)
                beam(trim,"Wire",(*q,h+.17),(*p,y+.17),.036,.035,i==1,i==count)
                length = dist(p,q)
                # A narrow folded section reads from either side. Offset
                # the two directions of weave to avoid coplanar crossings.
                normal = left(unit(q,p))
                for side in (-1,1):
                    def at(x,z,fold=0):
                        t = x/length if side>0 else 1-x/length
                        xy = shift(blend(q,p,t),normal,side*.007+fold)
                        return (*xy,h+(y-h)*t+.17+z)
                    for j in range(-6,ceil(length/.22)):
                        start = j*.22
                        a,b = max(0,-start),min(1.26,length-start)
                        if b-a<.04:
                            continue
                        if side<0:
                            a,b = b,a
                        A,B = at(start+a,a),at(start+b,b)
                        C,D = at(start+b,b+.014),at(start+a,a+.014)
                        E,F = at(start+a,a+.007,.009),at(start+b,b+.007,.009)
                        wire.face("Wire",A,B,C,D)
                        wire.face("Wire",D,C,F,E)
                        wire.face("Wire",E,F,B,A)
            old = p,y
        for i in range(2*count+1):
            p = beside(r,first+(last-first)*i/(2*count),-2.72)
            assert not touches(e,Point(p))
            y = e.height(p)
            lo = disk(p,.137,8)
            base = y-.23
            for dz,radius,mat in ((.09,.137,"Saffron"),(.218,.137,"Tar"),
                                  (.522,.137,"Saffron"),(.663,.137,"Tar"),
                                  (.753,.137,"Saffron"),(.82,.027,"Saffron")):
                hi = disk(p,radius,8)
                for j in range(8):
                    posts.face(mat,(*lo[j-1],base),(*lo[j],base),(*hi[j],y+dz),(*hi[j-1],y+dz))
                lo,base = hi,y+dz
            posts.face("Saffron",*((*q,base) for q in lo))
            taper(trim,"Ochre",(*p,y+.735),(*p,y+.757),.145,.145,8)
    for part in (posts,frames,wire,trim):
        part.finish()


def crown(part,p,h,r,seed):
    # Irregular crown lobes with darker undersides, built round the fork.
    n = 7
    ring = [shift(p,direction(seed+i*tau/n),r*(1-.08*(i%3))) for i in range(n)]
    for i in range(n):
        a,b = ring[i-1],ring[i]
        c,d = blend(a,p,.41),blend(b,p,.41)
        part.face("Canopy",(*b,h),(*a,h),(*p,h-.61*r))
        part.face("Oil green",(*a,h),(*b,h),(*d,h+.61*r),(*c,h+.61*r))
        part.face("New leaf",(*c,h+.61*r),(*d,h+.61*r),(*p,h+.91*r))


def planting(e,rng):
    poles = Part(7,"Verge light standards and heads")
    trim = Part(7,"Near Lamp sockets and visors")
    wood = Part(7,"Forks and shade crowns")
    detail = Part(7,"Mid Outer foliage")
    palms = Part(7,"Slender verge palms")
    leaf = Part(7,"Near Palm leaflets")
    for k,stations in (("w62161163",[15,80]),("w62161154",[334]),
                       ("w62161271",[157,273,393,528])):
        r = e.routes[k]
        for d in stations:
            p = beside(r,d,2.91)
            if touches(e,Point(p).buffer(.32)):
                continue
            y = e.height(p)
            n = left(r.tangent(d))
            q = shift(p,n,-.61)
            taper(poles,"Bed",(*p,y-.23),(*p,y+.29),.16,.13,8)
            taper(poles,"Zinc",(*p,y+.27),(*p,y+5.04),.078,.048)
            bar(poles,"Iron",shift(p,n,.062),q,.091,y+4.88,y+4.98)
            bar(poles,"Lens",shift(q,n,.24),shift(q,n,-.18),.24,y+4.77,y+4.9)
            bar(trim,"Wire",shift(q,n,.27),shift(q,n,-.22),.29,y+4.88,y+4.98)
            taper(trim,"Iron",(*p,y+.22),(*p,y+.39),.10,.095)

    # Broad forms on the outer approach, smaller palms by the aisles.
    for key,side,stations in (("w62161271",1,[52,81,176,230,308,354,367,420,451,465,503]),
                              ("w62161271",-1,[112,266,338,414,492]),
                              ("w854938921",-1,[39,67,109])):
        r = e.routes[key]
        for d in stations:
            p = beside(r,d,side*3.44)
            if touches(e,Point(p).buffer(.98)):
                continue
            y = e.height(p)
            h = y+rng.uniform(4.95,5.9)
            q = shift(p,direction(d),.23)
            taper(wood,"Bole",(*p,y-.28),(*q,h-1.24),.24,.142,7)
            for i in range(3):
                u = direction(d+tau*i/3)
                a = shift(q,u,1.01)
                top = h+rng.uniform(-.32,.56)
                taper(wood,"Bole",(*q,h-1.38),(*a,top),.117,.075)
                crown(wood,a,top,rng.uniform(1.32,1.84),i)
                crown(detail,shift(a,u,.49),top+.57,.95,d+i)
    for k,side,stations in (("w62161154",1,[57,63,71,199,208,229]),
                            ("w62161260",-1,[9,16]),("w692251544",1,[12,21,42,59,77])):
        r = e.routes[k]
        for d in stations:
            p = beside(r,d,side*3.3)
            if touches(e,Point(p).buffer(.85)):
                continue
            y = e.height(p)
            h = y+rng.uniform(4.93,5.8)
            q = shift(p,direction(d),.18)
            taper(palms,"Bole",(*p,y-.24),(*q,h),.12,.062)
            for j in range(9):
                u = direction(d+tau*j/9)
                n = left(u)
                a = shift(q,u,.76)
                b = shift(q,u,1.52)
                z = h+.43+.17*(j%3)
                for sideleaf in (-1,1):
                    c = shift(a,n,.19*sideleaf)
                    def frond(part,color,x,y,w):
                        part.face(color,x,*( (y,w) if sideleaf>0 else (w,y) ))
                    frond(palms,"Oil green" if sideleaf<0 else "New leaf",
                          (*q,h-.04),(*a,z),(*c,z-.16))
                    frond(palms,"New leaf",(*a,z),(*b,z-.65),(*c,z-.16))
                    ridge = (*a,z-.19)
                    frond(palms,"Canopy",(*q,h-.04),(*c,z-.16),ridge)
                    frond(palms,"Canopy",ridge,(*c,z-.16),(*b,z-.65))
                    for i in range(1,6):
                        t = i/7
                        m = blend(a,b,t)
                        tip = shift(shift(m,n,.31*(1-t)*sideleaf),u,.22)
                        stem = (*m,z-.65*t)
                        point = (*tip,z-.65*t-.29)
                        frond(leaf,"Oil green",stem,(*shift(m,u,.086),z-.65*t-.075),point)
                        frond(leaf,"Canopy",stem,point,(*shift(m,u,.065),z-.65*t-.103))
    for part in (poles,trim,wood,detail,palms,leaf):
        part.finish()


def assemble(e):
    e.kit.CREDIT += " Original artwork © Open PTY contributors, CC BY 4.0."
    scene = e.kit.bpy.context.scene
    scene["Credit"] = e.kit.CREDIT
    scene["Scope"] = "Z3 #1584 · quick service paving and estimated verge details"
    lines = terrain(e)
    envelope(e)
    pave(e,lines)
    rng = Random(62161163)
    finish_edges(e,rng)
    observation(e)
    planting(e,rng)
    gate = e.gate.coords[0]
    print("GATE",gate,e.surface(gate),e.height(gate))


if __name__ == "__main__":
    check()
    build("pedrovia",PLAN,assemble,COLORS,GROUPS)
