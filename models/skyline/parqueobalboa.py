"""Editable C1 parking surface. Source pins and design estimates in the sibling plan."""
import json
from math import ceil, cos, dist, floor, radians, sin, tau
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
ID = "parqueobalboa"


def active():
    local = REPO / ".cache/PAUSE"
    for marker in (local, Path(getenv("OPEN_PTY_PAUSE", local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit(f"Project paused at {marker}")


active()

import point as kit
from shapely import constrained_delaunay_triangles, get_parts
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree

PLAN = json.loads((ROOT / f"{ID}.plan.json").read_text())
X, Z = PLAN["base"]
D = PLAN["design"]
JOINT = PLAN["capJointEstimate"]
EXISTING = PLAN["existing"]
FEATURES = PLAN["features"]
TERRAIN = PLAN["terrain"]
COLLECTIONS = ("Asfalto y base", "Demarcación", "Topes", "Sumideros",
               "Isletas y alcorque", "Luminarias", "Detalles de montaje")
PALETTE = {
    "Asphalt": ("Concrete", "45494d"), "Cut edge": ("Concrete", "34393b"),
    "Joint asphalt": ("Concrete", "3b3f43"),
    "Gravel": ("Concrete", "787068"), "Kerb": ("Concrete", "a9a79b"),
    "Kerb top": ("Concrete", "c4c0ae"), "Bay paint": ("Paint", "f4ead2"),
    "Stop": ("Concrete", "928e82"), "Stop top": ("Concrete", "c1bba9"),
    "Sump": ("Concrete", "292c2e"), "Cast iron": ("Metal", "596163"),
    "Pole": ("Metal", "525f63"), "Fastener": ("Metal", "8c9691"),
    "Lens": ("Glass", "f3dfae"),
}


def way(feature):
    return [tuple(row[2:]) for row in FEATURES[feature]["vertices"]]


def smooth(t):
    t = max(0, min(1, t))
    return t*t*(3-2*t)


def shift(p, vector, amount):
    return tuple(a + amount*b for a, b in zip(p, vector))


def unit(a, b):
    return tuple((v-u)/dist(a,b) for u,v in zip(a,b))


def dot_from(p, origin, direction):
    return sum((a-b)*c for a,b,c in zip(p,origin,direction))


def ground(p):
    west, north, step = TERRAIN["sampleWestNorthStepM"]
    grid = TERRAIN["heightsM"]
    u, v = (p[0]-west)/step, (p[1]-north)/step
    i, j = floor(u), floor(v)
    a, b = u-i, v-j
    ne, sw = grid[j][i+1], grid[j+1][i]
    if a+b <= 1:
        return grid[j][i]*(1-a-b)+ne*a+sw*b
    return grid[j+1][i+1]*(a+b-1)+ne*(1-b)+sw*(1-a)


OUTLINE = Polygon(way("w146988970"))
AISLE = way("w1224666127")
U = unit(*AISLE)
V = (-U[1], U[0])
LANDING = tuple(FEATURES[EXISTING["landingNode"]]["p"])
WALK = unit(*way("w300746723"))
SIDE = (-WALK[1], WALK[0])
TREE = Point(FEATURES["n6553414843"]["p"])
POCKET = TREE.buffer(D["treePocketRadiusM"], quad_segs=5)
FEATURE_CLEARANCES = [Point(f["p"]).buffer(D["treeFurnitureClearanceM"])
                      for key,f in FEATURES.items()
                      if key.startswith(("n655341", "n496878"))]
ROAD_RUNS = [
    LineString([shift(a, unit(a, b), -.36), shift(b, unit(a,b), .36)])
    for a,b in (way(feature) for feature in EXISTING["roads"])
]
ROAD = unary_union([run.buffer(EXISTING["roadWidthM"]/2, cap_style="flat")
                    for run in ROAD_RUNS])
OPEN_PAVING = OUTLINE.buffer(-.42).difference(
    unary_union([ROAD.buffer(.63), Point(LANDING).buffer(4.3), *FEATURE_CLEARANCES]))


def sd(s, d):
    return shift(shift(AISLE[0], U, s), V, d)


def rect(p, u, v, length, width):
    return Polygon([shift(shift(p, u, a*length/2), v, b*width/2)
                    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])


def grade(p):
    point = Point(p)
    edge = OUTLINE.boundary.distance(point) if OUTLINE.covers(point) else 0
    from_road = ROAD.distance(point)
    shoulder = 1-smooth(from_road/5.8)
    edge_lift = D["edgeLiftM"] + .076*smooth(edge/2.1)
    lift = edge_lift + (D["aisleUnderlayLiftM"]-edge_lift)*shoulder
    tree_clear = smooth((point.distance(TREE)-1.05)/1.1)
    lift = .018 + (lift-.018)*tree_clear
    lateral = dot_from(p, LANDING, SIDE)
    along = dot_from(p, LANDING, WALK)
    tie = (1-smooth((abs(lateral)-1.28)/1.45))*(1-smooth(abs(along)/3.8))
    # Match the centre of the existing cap. Where the bridge overlaps the
    # lot, give its crossfall and already rendered top a small clearance.
    cap_height = ground(p)+.35-.015*abs(lateral)
    cap_height -= .010*smooth(max(0,along)/.7)
    return (ground(p)+lift)*(1-tie) + cap_height*tie


def xyz(p, height):
    return round(p[0]-X, 7), round(Z-p[1], 7), round(height, 7)


def polygons(geometry):
    for part in get_parts(geometry):
        if part.geom_type == "Polygon" and part.area > 1e-6:
            yield part
        elif part.geom_type in ("MultiPolygon", "GeometryCollection"):
            yield from polygons(part)


def triangles(shape):
    for piece in polygons(shape):
        for tri in get_parts(constrained_delaunay_triangles(piece)):
            if tri.area > 1e-6:
                yield list(orient(tri, -1).exterior.coords)[:3]


def surface(part, finish, ring, height):
    part.face(finish, *(xyz(p, height(p)) for p in ring))


def solid(part, shape, top_finish, side_finish, bottom, top, lid=True):
    ring = list(orient(shape, -1).exterior.coords)[:-1]
    lower = [xyz(p,bottom(p)) for p in ring]
    upper = [xyz(p,top(p)) for p in ring]
    if lid:
        part.face(top_finish, *upper)
    part.face(side_finish, *reversed(lower))
    for i in range(len(ring)):
        j = (i+1) % len(ring)
        part.face(side_finish,lower[i],lower[j],upper[j],upper[i])


def grading_planes():
    """Grade the regular lattice before clipping it to the OSM boundary."""
    west,north,east,south = OUTLINE.bounds
    step = 2.5
    for i in range(floor(west/step),ceil(east/step)):
        for j in range(floor(north/step),ceil(south/step)):
            a,b = i*step,j*step
            nw,ne,sw,se = (a,b),(a+step,b),(a,b+step),(a+step,b+step)
            for corners in ((nw,ne,sw),(ne,se,sw)):
                yield Polygon(corners),[grade(p) for p in corners]


def cap_joint_planes():
    """Return the crossfall panels and their blend weights at the three cap points."""
    left,centre,right = EXISTING["capSectionXZHeightM"]
    # Use the mapped node for the centre mesh vertex. The native
    # cap centre differs from it by half a millimetre in plan.
    cap = (left,(*LANDING,centre[2]),right)
    axis = unit(cap[0][:2],cap[2][:2])
    half = JOINT["widthAtCapM"]/2
    widths = [-half-JOINT["shoulderBlendWidthM"],-half,-1,0,1,half,
              half+JOINT["shoulderBlendWidthM"]]
    rows = []
    for along,x_scale,drop,weight in (
        (JOINT["capUnderlapM"],1,.022,1),
        (0,1,JOINT["capRecessM"],1),
        (-JOINT["fullWidthPastCapM"],1,.036,1),
        (-JOINT["taperIntoLotM"],.55,0,0),
    ):
        row = []
        for i,lateral in enumerate(widths):
            a,b = (cap[0],cap[1]) if lateral<0 else (cap[1],cap[2])
            fraction = lateral+1 if lateral<0 else lateral
            x,z,h = (u+(v-u)*fraction for u,v in zip(a,b))
            p = shift(shift((x,z),WALK,along),axis,lateral*(x_scale-1))
            if along == -JOINT["taperIntoLotM"]:
                p = shift(p,SIDE,.35)
            row.append((p,h-drop,weight if i not in (0,len(widths)-1) else 0))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for i in range(len(widths)-1):
            panels = ((a[i],a[i+1],b[i]),(a[i+1],b[i+1],b[i]))
            for panel in panels:
                points,heights,weights = zip(*panel)
                shape = Polygon(points)
                shoulder = i in (0,len(widths)-2)
                yield shape,heights,weights,shoulder


def mesh_ground(drains,planes):
    paving = kit.Part(1, "Mapped outline · graded asphalt")
    edge = kit.Part(1, "Fitted perimeter foundation")
    gravel = kit.Part(5, "Recessed gravel at existing tree")
    joint = kit.Part(1, "Asphalt cap joint · tapered crossfall panels")
    joint_planes = list(cap_joint_planes())
    joint_core = unary_union([p for p,_,_,shoulder in joint_planes if not shoulder])
    joint_domain = joint_core.union(unary_union([p for p,_,_,_ in joint_planes]).intersection(OUTLINE))
    asphalt = OUTLINE.difference(unary_union([POCKET,joint_domain,*drains]))
    soil = OUTLINE.intersection(POCKET)
    roofs = []
    perimeter = set()

    def add(tile,h,shape,part,finish):
        for ring in triangles(tile.intersection(shape)):
            heights = [face_height(tile,h,p) for p in ring]
            part.face(finish,*(xyz(p,y) for p,y in zip(ring,heights)))
            roofs.append((Polygon(ring),heights))
            for i,p in enumerate(ring):
                j = (i+1)%3
                q = ring[j]
                segment = LineString((p,q))
                mid = segment.interpolate(.5,normalized=True)
                if perimeter_line.distance(mid) < 1e-7:
                    assert (p,q) not in perimeter
                    perimeter.add((p,q))
                    hp,hq = heights[i],heights[j]
                    depth = D["maxFoundationM"]
                    edge.face("Cut edge",xyz(p,hp-depth),xyz(q,hq-depth),xyz(q,hq),xyz(p,hp))

    envelope = OUTLINE.union(joint_core)
    perimeter_line = envelope.boundary
    for tile,h in planes:
        add(tile,h,asphalt,paving,"Asphalt")
        add(tile,h,soil,gravel,"Gravel")
        for panel,cap_y,weights,shoulder in joint_planes:
            for ring in triangles(tile.intersection(panel)):
                fit = Polygon(ring)
                heights = []
                for p in ring:
                    base = face_height(tile,h,p)
                    w = face_height(panel,weights,p)
                    heights.append(base+(face_height(panel,cap_y,p)-base)*w)
                add(fit,heights,OUTLINE if shoulder else fit,joint,"Joint asphalt")
    for part in (paving,edge,gravel,joint):
        part.finish()
    tree = STRtree([p for p,_ in roofs])
    covered = unary_union([p for p,_ in roofs])
    expected = envelope.difference(unary_union(drains))
    assert covered.symmetric_difference(expected).area < .003
    vertices = {tuple(xyz(p,0)[:2]) for roof,_ in roofs for p in roof.exterior.coords}
    assert all(xyz(p,0)[:2] in vertices for p in way("w146988970"))
    landing_heights = [face_height(roof,h,LANDING) for roof,h in roofs
                       if roof.covers(Point(LANDING))]
    assert landing_heights and all(
        abs(h-EXISTING["landingGroundM"]-EXISTING["landingLiftM"]) < .007
        for h in landing_heights)
    return roofs,tree


def face_height(shape, heights, p):
    a,b,c = list(shape.exterior.coords)[:3]
    dx,dy = p[0]-a[0],p[1]-a[1]
    bx,by,cx,cy = b[0]-a[0],b[1]-a[1],c[0]-a[0],c[1]-a[1]
    det = bx*cy-by*cx
    u,v = (dx*cy-dy*cx)/det,(bx*dy-by*dx)/det
    return heights[0]+u*(heights[1]-heights[0])+v*(heights[2]-heights[0])


def parking():
    pitch = D["bayWidthM"]/sin(radians(D["bayAngleDeg"]))
    length = D["bayLengthM"]
    arrangements = []
    for sign in (-1,1):
        # The two sides lean in opposite directions along the service aisle.
        bay = (sign*cos(radians(D["bayAngleDeg"]))*U[0]+sign*sin(radians(D["bayAngleDeg"]))*V[0],
               sign*cos(radians(D["bayAngleDeg"]))*U[1]+sign*sin(radians(D["bayAngleDeg"]))*V[1])
        cross = (-bay[1],bay[0])
        valid = []
        for index in range(3,24):
            s = index*pitch
            a,b = sd(s,sign*2.74),sd(s+pitch,sign*2.74)
            footprint = Polygon([a,b,shift(b,bay,length+.08),shift(a,bay,length+.08)])
            if OPEN_PAVING.covers(footprint.buffer(.08)):
                valid.append(index)
        assert len(valid) >= 6, (sign,valid)
        lines = sorted(set(valid) | {i+1 for i in valid})
        for i in lines:
            middle = shift(sd(i*pitch,sign*2.74),bay,length/2)
            mark = rect(middle,bay,cross,length,D["paintWidthM"])
            assert OPEN_PAVING.covers(mark)
            arrangements.append(("paint",mark,bay))
        for i in valid[1::3]:
            p = shift(sd((i+.5)*pitch,sign*2.74),bay,length-.67)
            arrangements.append(("stop",rect(p,cross,bay,*D["stopSizeM"][:2]),bay))
    return arrangements


def installations(arrangements):
    reserved = unary_union([shape for _,shape,_ in arrangements]).buffer(.55)
    installed = {"drain": [], "island": [], "light": []}
    # Stagger perimeter fittings, using gaps at the outer side of the bays.
    for kind,positions,size in (
        ("island", [(-6,-5.6),(5,7.7),(77,8.4)], (1.95,.90)),
        ("drain", [(15,8.3),(42,-7.1),(59,8.6),(68,-7.1),(25,8.6),(69,8.6)], D["drainSizeM"]),
        ("light", [(9,8.0),(34,8.7),(61,8.45),(22,-6.55),(51,-6.6),(72,-6.1)], (.72,.72)),
    ):
        for s,d in positions:
            shape = rect(sd(s,d),U,V,*size)
            if OPEN_PAVING.covers(shape) and not reserved.intersects(shape):
                installed[kind].append(shape)
                reserved = reserved.union(shape.buffer(1.3 if kind=="light" else .55))
    assert all(installed.values()), {k:len(v) for k,v in installed.items()}
    return installed


def fixtures(roofs,index,planes,arrangements,installed):
    grade_index = STRtree([shape for shape,_ in planes])

    def pavement(p):
        pt = Point(p)
        i = grade_index.nearest(pt)
        return face_height(*planes[i],p)

    paint = kit.Part(2, "Ivory angled bay rules")
    stops = kit.Part(3, "Mid Bevelled wheel stops")
    hardware = kit.Part(7, "Near Stop anchor caps and pole fasteners")
    for kind,shape,bay in arrangements:
        if kind == "paint":
            for i in index.query(shape,predicate="intersects"):
                roof,h = roofs[i]
                for ring in triangles(shape.intersection(roof)):
                    surface(paint,"Bay paint",ring,lambda p:face_height(roof,h,p)+.012)
        else:
            p = tuple(shape.centroid.coords[0])
            solid(stops,shape,"Stop","Stop",lambda p:pavement(p)-.012,
                  lambda p:pavement(p)+.056,lid=False)
            lower = list(orient(shape,-1).exterior.coords)[:-1]
            upper = [shift(q,unit(q,p),.032) for q in lower]
            top = D["stopSizeM"][2]
            surface(stops,"Stop top",upper,lambda p:pavement(p)+top)
            for i in range(4):
                j = (i+1)%4
                stops.face("Stop",xyz(lower[i],pavement(lower[i])+.056),
                           xyz(lower[j],pavement(lower[j])+.056),
                           xyz(upper[j],pavement(upper[j])+top),
                           xyz(upper[i],pavement(upper[i])+top))
            across = (-bay[1],bay[0])
            for side in (-1,1):
                pin = Point(shift(p,across,side*.48)).buffer(.018,quad_segs=2)
                solid(hardware,pin,"Fastener","Fastener",
                      lambda p:pavement(p)+top-.003,lambda p:pavement(p)+top+.011)
    island = kit.Part(5,"Low chamfered kerb islands")
    for shape in installed["island"]:
        solid(island,shape,"Kerb top","Kerb",
              lambda p:pavement(p)-.012,lambda p:pavement(p)+.115)

    sump = kit.Part(4,"Recessed drainage throats")
    bars = kit.Part(4,"Mid Cast-iron grating bars")
    ribs = kit.Part(4,"Near Grate bearing ribs")
    for shape in installed["drain"]:
        p = tuple(shape.centroid.coords[0])
        ring = list(orient(shape,-1).exterior.coords)[:-1]
        low = [xyz(q,pavement(q)-.095) for q in ring]
        rim = [xyz(q,pavement(q)) for q in ring]
        sump.face("Sump",*low)
        for i in range(4):
            j = (i+1)%4
            sump.face("Cut edge",rim[i],rim[j],low[j],low[i])
        for i in range(-4,5):
            bar = rect(shift(p,U,i*.079),V,U,.32,.036)
            solid(bars,bar,"Cast iron","Cast iron",
                  lambda q:pavement(q)-.039,lambda q:pavement(q)-.014)
        for side in (-1,1):
            rib = rect(shift(p,V,side*.103),U,V,.70,.026)
            solid(ribs,rib,"Cast iron","Cast iron",
                  lambda q:pavement(q)-.053,lambda q:pavement(q)-.04)

    lights = kit.Part(6,"Shielded low perimeter luminaires")
    cuffs = kit.Part(6,"Mid Tapered pole collars")
    for shape in installed["light"]:
        p = tuple(shape.centroid.coords[0])
        direction = V if dot_from(p,AISLE[0],V)<0 else tuple(-v for v in V)
        h = pavement(p)
        top = h+D["lightHeightM"]
        solid(lights,Point(p).buffer(.23,quad_segs=2),"Kerb top","Kerb",
              lambda q:pavement(q)-.015,lambda q:h+.12)
        solid(lights,Point(p).buffer(.053,quad_segs=2),"Pole","Pole",
              lambda q:h+.12,lambda q:top-.075)
        head = shift(p,direction,.15)
        solid(lights,rect(head,direction,U,.43,.19),"Pole","Pole",
              lambda q:top-.083,lambda q:top)
        solid(lights,rect(shift(head,direction,.037),direction,U,.26,.128),
              "Lens","Lens",lambda q:top-.098,lambda q:top-.083)
        solid(cuffs,Point(p).buffer(.087,quad_segs=2),"Pole","Pole",
              lambda q:h+.121,lambda q:h+.36)
        for i in range(4):
            pin = Point(shift(p,(cos(tau*i/4),sin(tau*i/4)),.146)).buffer(.019,quad_segs=2)
            solid(hardware,pin,"Fastener","Fastener",lambda q:h+.119,lambda q:h+.145)
    for part in (paint,stops,hardware,island,sump,bars,ribs,lights,cuffs):
        part.finish()


def audit(roofs):
    min_gap = None
    for a,b in ([tuple(round(v,2) for v in p) for p in way(f)] for f in EXISTING["roads"]):
        direction = unit(a,b)
        across = (-direction[1],direction[0])
        count = ceil(dist(a,b)/12)
        for i in range(count):
            start = -.36 if i==0 else i*dist(a,b)/count
            finish = dist(a,b)+.36 if i==count-1 else (i+1)*dist(a,b)/count
            left,right = [shift(a,direction,s) for s in (start,finish)]
            q = [shift(p,across,d) for p,d in ((left,2),(right,2),(right,-2),(left,-2))]
            for inds in ((0,1,2),(0,2,3)):
                road = Polygon([q[k] for k in inds])
                heights = [ground(q[k])+EXISTING["roadLiftM"] for k in inds]
                for roof,h in roofs:
                    for overlap in polygons(road.intersection(roof)):
                        for p in overlap.exterior.coords:
                            gap = face_height(road,heights,p)-face_height(roof,h,p)
                            min_gap = gap if min_gap is None else min(min_gap,gap)
    assert min_gap is not None, "No overlap between the service lanes and the paving"
    assert min_gap > .016, min_gap
    ground_heights = [ground(p) for shape,_ in roofs for p in shape.exterior.coords]
    slopes,cap_slopes = [],[]
    for shape,h in roofs:
        p = shape.centroid.coords[0]
        offsets = ((p[0]+1,p[1]),(p[0],p[1]+1))
        centre = face_height(shape,h,p)
        slope = dist([centre,centre],[face_height(shape,h,q) for q in offsets])
        slopes.append(slope)
        if abs(dot_from(p,LANDING,WALK))<.6 and abs(dot_from(p,LANDING,SIDE))<.96:
            cap_slopes.append(slope)
    print("GRADE",json.dumps(dict(ground=[min(ground_heights),max(ground_heights)],
                                  maximumSlope=max(slopes),capJointSlope=max(cap_slopes),
                                  roadClearanceM=min_gap)))
    assert max(slopes) < .18 and max(cap_slopes) < .16


def build():
    active()
    kit.active = active
    kit.TITLE = PLAN["title"]
    kit.BLEND,kit.GLB = ROOT/f"{ID}.blend",ROOT/f"{ID}.glb"
    kit.LAT,kit.LON = PLAN["projection"]["anchorLatLon"]
    kit.ANGLE,kit.PALETTE = 0,PALETTE
    kit.CREDIT = " ".join((PLAN["credit"],TERRAIN["credit"],TERRAIN["disclaimer"],
                           "Original parking additions CC0 1.0. See parqueobalboa.plan.json."))
    kit.setup()
    scene = kit.bpy.context.scene
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,0),118
    arrangements = parking()
    installed = installations(arrangements)
    planes = list(grading_planes())
    roofs,index = mesh_ground(installed["drain"],planes)
    fixtures(roofs,index,planes,arrangements,installed)
    audit(roofs)
    assert all(c.objects for c in kit.COLS.values())
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for vertex in obj.data.vertices:
            vertex.co.z -= base
        obj.data.update()
    scene["BaseMetres"] = base
    scene["Origin"] = f"{X}, {Z} | {base:.7f} m EGM2008 | X east | Y north | Z up"
    scene["Survey"] = "C1 · OSM w146988970 v4 · fitted parking design estimated"
    kit.save_reopen()
    tris = list(kit.geometry())
    bounds,counts = [],[]
    for tier in range(3):
        level = [row for row in tris if row[3]<=tier]
        pts = [p for tri,*_ in level for p in tri]
        bounds.append([(min(axis),max(axis)) for axis in zip(*pts)])
        counts.append(len(level))
        assert {row[1] for row in level} == set(kit.GROUPS)
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2][0]==0
    assert counts[0]<counts[1]<counts[2] and all(n<=c for n,c in zip(counts,(5000,8400,15000)))
    kit.export(tris)
    print("PLACEMENT",json.dumps(dict(id=ID,x=X,z=Z,baseM=base,bounds=bounds[0],
                                      triangles=counts,areaM2=OUTLINE.area,
                                      fittings={k:len(v) for k,v in installed.items()})))


if __name__ == "__main__":
    build()
