"""C1 pedestrian frontage at H2O and Daniela. Provenance in paseotreinta.plan.json."""
import json
import subprocess
from math import ceil, cos, dist, floor, sin, tau
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def active():
    local = REPO / ".cache/PAUSE"
    for pause in (local, Path(getenv("OPEN_PTY_PAUSE", local))):
        if pause.exists() or pause.is_symlink():
            raise SystemExit(f"Project paused at {pause}")


active()
import point as kit
from mathutils import Vector
from shapely import STRtree, get_coordinates
from shapely.geometry import LinearRing, LineString, Point, Polygon
from shapely.ops import unary_union

PLAN = json.loads((ROOT / "paseotreinta.plan.json").read_text())
X, Z = PLAN["base"]
FEATURES = PLAN["features"]
JUNCTION = FEATURES["w265170931"]["p"][0]
SHOULDER_TAPER = ((16.,4.36),(22.,3.60),(78.,3.60),(81.,4.36))
KERB_WIDTH = .14
COLLECTIONS = ("Avenida Balboa", "Calle 31 Este", "Umbrales", "Adoquines",
               "Sumideros", "Faroles", "Bolardos")
PALETTE = {
    "Bed": ("Concrete", "b2a89c"), "Kerb": ("Concrete", "aaa69b"),
    "Return": ("Concrete", "aaa69b"), "Ribbon": ("Concrete", "a47b66"),
    "Warm": ("Concrete", "d7ccba"), "Shell": ("Concrete", "e2d7c6"),
    "Sand": ("Concrete", "c6b9a6"), "Threshold": ("Concrete", "c5a990"),
    "Shadow": ("Concrete", "64615b"), "Iron": ("Metal", "35464a"),
    "Grate": ("Metal", "535d5e"), "Painted": ("Paint", "35615c"),
    "Lens": ("Glass", "f6e8bc"),
}


def terrain():
    script = """
    import {readFileSync} from 'node:fs'
    import {createHash} from 'node:crypto'
    import {makeTerrain} from './src/relief.js'
    import {cutTerrain} from './src/centenario.js'
    import {nativePads} from './src/metro.js'
    import {tileMeshes} from './src/geometry.js'
    const data=readFileSync('public/relief/heights.bin')
    const info=JSON.parse(readFileSync('public/relief/grid.json'))
    const buf=data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength)
    const height=cutTerrain(makeTerrain(info,buf,nativePads()),[])
    const rows=[]
    for(let z=375;z<=495;z++) {
      const row=[]
      for(let x=-1630;x<=-1540;x++) row.push(height(x,z))
      rows.push(row)
    }
    const axis=JSON.parse(process.argv[1])
    const road=[axis,axis.map(p=>p.map(v=>Math.round(v*100)/100))].map(points=>{
      const [mesh]=tileMeshes({roads:[[380227012,7,false,points]],buildings:[]},new Set(),height)
      const {array}=mesh.geometry.attributes.position
      // Both ribbons use three transverse bands and the same stations.
      // west.js emits the neutral shoulder first and the asphalt second.
      const triangles=Array.from({length:array.length/9},(_,i)=>[
        Array.from(array.slice(i*9,i*9+3)), Array.from(array.slice(i*9+3,i*9+6)),
        Array.from(array.slice(i*9+6,i*9+9))
      ])
      return [triangles.slice(0,triangles.length/2),triangles.slice(triangles.length/2)]
    })
    console.log(JSON.stringify([createHash('sha256').update(data).digest('hex'),rows,road]))
    """
    active()
    digest, rows, road = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", script,
         json.dumps(FEATURES["w380227012"]["p"])], cwd=REPO))
    assert digest == PLAN["terrain"]["releasedGridSha256"], "Demo relief digest"

    def grade(p):
        u, v = p[0] + 1630, p[1] - 375
        i, j = floor(u), floor(v)
        assert 0 <= i < len(rows[0])-1 and 0 <= j < len(rows)-1
        a, b = u-i, v-j
        north, south = rows[j:j+2]
        if a+b <= 1:
            return north[i]*(1-a-b)+north[i+1]*a+south[i]*b
        return south[i+1]*(a+b-1)+south[i]*(1-a)+north[i+1]*(1-b)

    return grade, road


def mix(a, b, fraction):
    return a + (b-a)*fraction


def between(a, b, fraction):
    return tuple(mix(u, v, fraction) for u, v in zip(a, b))


def smooth(fraction):
    t = max(0., min(1., fraction))
    return t*t*(3-2*t)


class Walk:
    """Road-aligned station and inland offset in the project x,z plane."""

    def __init__(self, index, road, anchor, side, outer, section, end, grade):
        self.index = index
        self.road = road
        self.anchor = PLAN["design"]["anchors"][anchor]
        self.grade = grade
        a, b = FEATURES[road]["p"]
        assert a == JUNCTION
        self.dx, self.dz = ((v-u)/dist(a,b) for u,v in zip(a,b))
        self.nx, self.nz = side*self.dz, -side*self.dx
        self.outer, self.section, self.end = outer, section, end
        p, q = (FEATURES[self.anchor["way"]]["p"][i] for i in self.anchor["indices"])
        self.wall = sorted((self.uv(p), self.uv(q)))
        self.sill, _ = self.uv(self.anchor["centreXZ"])
        self.half = self.anchor["openingM"]/2 * (self.wall[1][0]-self.wall[0][0])/dist(p,q)

    def uv(self, p):
        x, z = p[0]-JUNCTION[0], p[1]-JUNCTION[1]
        return x*self.dx+z*self.dz, x*self.nx+z*self.nz

    def point(self, station, offset):
        return (JUNCTION[0]+station*self.dx+offset*self.nx,
                JUNCTION[1]+station*self.dz+offset*self.nz)

    def inner(self, station):
        for (a, u), (b, v) in zip(self.section, self.section[1:]):
            if station <= b:
                return mix(u, v, max(0., (station-a)/(b-a)))
        return self.section[-1][1]

    def kerb(self, station):
        if self.index == 1:
            return self.outer
        for (a,u),(b,v) in zip(SHOULDER_TAPER,SHOULDER_TAPER[1:]):
            if station <= b:
                return mix(u,v,smooth((station-a)/(b-a)))
        return self.outer

    def band_offsets(self, station):
        inside = self.inner(station)
        kerb = self.kerb(station)
        width = inside-kerb
        return [kerb, kerb+KERB_WIDTH, kerb+.35*width, kerb+.68*width, inside]

    def lift(self, point):
        # Blend the two kerb profiles over the shared corner. Beyond the
        # return the upper kerbs are 0.17 and 0.165 m over their shoulders.
        a, b = (w.uv(point)[1]-w.outer for w in self.pair)
        return mix(.51, .56, smooth(.5+(b-a)/7))

    def top(self, point):
        station, offset = self.uv(point)
        curb = self.kerb(station)
        width = self.inner(station)-curb
        cross = max(0., min(1., (offset-curb)/width))
        baseline = self.grade(point)+self.lift(point)-.012*cross
        # Ease longitudinally to a level threshold band. Carry most of the
        # correction across the narrow Daniela walk to avoid a steep tilt.
        influence = 1-smooth((abs(station-self.sill)-self.half)/4)
        if influence > 0:
            inner = self.point(station, self.inner(station))
            delta = self.anchor["sillM"]-(self.grade(inner)+self.lift(inner)-.012)
            baseline += delta*influence*mix(.2 if self.index == 1 else .88, 1., cross)
        return baseline

    def rows(self, corner):
        # First row is the exact common mitre. Subsequent rows have
        # perpendicular sections and include both threshold endpoints.
        first = max(self.uv(p)[0] for p in corner)+.65
        knots = {first, self.end, *(s for s, _ in self.section if first < s < self.end)}
        if self.index == 2:
            knots.update(s for s,_ in SHOULDER_TAPER)
        for d in (-4-self.half, -self.half, 0, self.half, 4+self.half):
            knots.add(self.sill+d)
        ordered = sorted(knots)
        stations = [a+(b-a)*i/ceil((b-a)/.9)
                    for a,b in zip(ordered,ordered[1:])
                    for i in range(ceil((b-a)/.9))]
        return [corner, *[[self.point(s, v) for v in self.band_offsets(s)]
                          for s in [*stations, self.end]]]


def build_walks(grade):
    walks = [
        Walk(1, "w265170931", "h2o", -1, 5.74,
             [(0,8.20),(29,8.20),(44.4,8.15),(62,8.15),(67,8.06)], 67., grade),
        Walk(2, "w380227012", "daniela", 1, 4.36,
             [(0,6.24),(25,6.24),(37,5.30),(42.6,4.913),(56,5.15),
              (68,5.35),(77.22,5.50),(80.5,6.20)], 81., grade),
    ]
    # Fit the apron edges parallel to the exact mapped wall, 12 mm short
    # in road-offset coordinates. Centre and endpoints come from the sill.
    for walk in walks:
        (a,u),(b,v) = walk.wall
        for sign in (-1,1):
            s = walk.sill+sign*walk.half
            walk.section.append((s, mix(u,v,(s-a)/(b-a))-.012))
        walk.section.sort()
        walk.pair = walks

    a,b = walks
    det = a.nx*b.nz-a.nz*b.nx
    corner = [(JUNCTION[0]+(u*b.nz-v*a.nz)/det,
               JUNCTION[1]+(a.nx*v-b.nx*u)/det)
              for u,v in zip(a.band_offsets(0),b.band_offsets(0))]
    return [(walk, walk.rows(corner)) for walk in walks]


def xyz(point, height):
    return point[0]-X, Z-point[1], height


def road_rectangle(road, half, overshoot):
    a,b = FEATURES[road]["p"]
    dx,dz = ((v-u)/dist(a,b) for u,v in zip(a,b))
    return Polygon([(p[0]+end*dx-side*dz*half, p[1]+end*dz+side*dx*half)
                    for p,end,side in ((a,-overshoot,1),(a,-overshoot,-1),
                                       (b,overshoot,-1),(b,overshoot,1))])


def check_layout(runs):
    roads = unary_union([road_rectangle(*args) for args in (
        ("w265170931",5.68,1.03),
        ("w28878254",4.5,.81), ("w1422723353",5.68,1.03))])
    crossing = LineString(FEATURES["w264349667"]["p"]).buffer(1.1)
    buildings = unary_union([Polygon(FEATURES[k]["p"]) for k in
                            ("w1309931599","w1093272146","w1328644314","w1328644315")])
    pieces = []
    for walk,rows in runs:
        cells = [Polygon([*row[j:j+2], *reversed(next_row[j:j+2])])
                 for row,next_row in zip(rows,rows[1:]) for j in range(4)]
        assert all(cell.is_valid and cell.area > 0 for cell in cells)
        outline = unary_union(cells)
        assert abs(outline.area-sum(c.area for c in cells)) < 1e-6
        assert not outline.intersects(roads)
        if walk.index == 1:
            assert not outline.intersects(road_rectangle("w380227012",4.3,.602))
        assert not outline.intersects(crossing)
        assert not outline.intersects(buildings)
        pieces.append(outline)
        print("CLEARANCE", round(outline.distance(roads),3),
              round(outline.distance(buildings),3), round(outline.distance(crossing),3))
    assert pieces[0].intersection(pieces[1]).length > 2
    assert pieces[0].intersection(pieces[1]).area < 1e-8
    assert unary_union(pieces).geom_type == "Polygon"
    return pieces


def top_quad(part, finish, quad):
    part.face(finish, quad[0], quad[1], quad[2])
    part.face(finish, quad[0], quad[2], quad[3])


def surface(runs):
    approaches = kit.Part(3, "H2O y Daniela · aproximaciones")
    burial = []
    for walk,rows in runs:
        base = kit.Part(walk.index, COLLECTIONS[walk.index-1]+" · losa y bordillo")
        pavers = kit.Part(4, "Near "+COLLECTIONS[walk.index-1]+" · adoquines")
        # The mitre has a single grade across both collections.
        heights = [[xyz(p, walk.top(p) if i else
                        sum(w.top(p) for w,_ in runs)/2) for p in row]
                   for i,row in enumerate(rows)]
        bottoms = [[xyz(p, walk.grade(p)-.15) for p in row] for row in rows]
        reverse = LinearRing([*rows[0][:2],*reversed(rows[1][:2])]).is_ccw
        for i,(a,b) in enumerate(zip(heights,heights[1:])):
            station = walk.uv(rows[i][2])[0]
            for j in range(4):
                top = [a[j],a[j+1],b[j+1],b[j]]
                low = [bottoms[i][j],bottoms[i][j+1],
                       bottoms[i+1][j+1],bottoms[i+1][j]]
                # Test both interpolated foundation triangles against
                # terrain, including interior points between sampled rows.
                for tri in ((0,1,2),(0,2,3)):
                    for u,v in ((0,0),(.5,0),(0,.5),(.5,.5),(1/3,1/3)):
                        x,y,z = (sum(w*low[k][axis] for w,k in zip((1-u-v,u,v),tri))
                                 for axis in range(3))
                        burial.append(walk.grade((X+x,Z-y))-z)
                edges = [(j == 0,3,0),(j == 3,1,2),(False,0,1),
                         (i == len(rows)-2,2,3)]
                if reverse:
                    top.reverse()
                    low.reverse()
                    edges = [(show,3-v,3-u) for show,u,v in edges]
                apron = j == 3 and abs(station-walk.sill) <= walk.half+3.99
                finish = ("Kerb","Ribbon","Bed","Bed")[j] if not apron else "Threshold"
                top_quad(approaches if apron else base, finish, top)
                base.face("Shadow",low[2],low[1],low[0])
                base.face("Shadow",low[3],low[2],low[0])
                for show,u,v in edges:
                    if show:
                        base.face("Return",low[u],low[v],top[v],top[u])
                if j:
                    # Keep the mortar slab at all levels. Individual
                    # pavers are embossed 9 mm and leave real open joints.
                    tiles(pavers, top, j, i, apron)
        base.finish()
        pavers.finish()
    approaches.finish()
    assert .05 < min(burial) <= max(burial) <= .5
    print("BURIAL", *(round(q,4) for q in (min(burial),max(burial))))


def tiles(part, quad, band, row, apron):
    # Map along the base mesh's own diagonal, matching both triangles.
    def tile_vertex(u,v):
        a,b,c,d = quad
        weights = (1-u,u-v,v,0) if u >= v else (1-v,0,u,v-u)
        x,y,z = (sum(w*p[i] for w,p in zip(weights,quad)) for i in range(3))
        return x,y,z+.009

    a,b,c,d = quad
    if min(dist(a,b),dist(c,d),dist(a,d),dist(b,c)) < .07:
        return
    cuts = (0., .39 if row % 2 else .61, 1.)
    for i,(start,end) in enumerate(zip(cuts,cuts[1:])):
        p,q = start+.013,end-.013
        lo,hi = .025,.975
        ring = [tile_vertex(u,v) for u,v in ((p,lo),(q,lo),(q,hi),(p,hi))]
        finish = ("Warm","Shell","Sand")[(row+band+i*2)%3]
        if band == 1:
            finish = "Ribbon"
        if apron:
            finish = "Threshold"
        # Triangulate the plate explicitly because the slab changes grade.
        top_quad(part,finish,ring)
        bottom = [(x,y,z-.013) for x,y,z in ring]
        for edge in range(4):
            part.face(finish,bottom[edge-1],bottom[edge],ring[edge],ring[edge-1])


def lathe(part, centre, sides, profile):
    rings = [[(centre[0]+radius*cos(tau*i/sides),centre[1]+radius*sin(tau*i/sides),
               centre[2]+height) for i in range(sides)] for height,radius,_ in profile]
    for previous,ring,(_,_,finish) in zip(rings,rings[1:],profile[1:]):
        for i in range(sides):
            part.face(finish,previous[i-1],previous[i],ring[i],ring[i-1])
    part.face(profile[-1][2],*rings[-1])


def furniture(runs, outlines):
    walk = runs[0][0]
    for s in (20.,52.):
        point = walk.point(s,walk.outer+.31)
        assert outlines[0].contains(Point(point).buffer(.14))
        assert walk.inner(s)-walk.outer-.45 > 1.5
        p = xyz(point,walk.top(point))
        lamp = kit.Part(6,f"Farol · Balboa {s:g} m")
        lathe(lamp,p,8,[(-.025,.115,"Iron"),(.075,.115,"Iron"),(.21,.063,"Painted"),
                        (2.66,.042,"Painted"),(2.70,.133,"Iron"),(2.75,.133,"Iron"),
                        (2.955,.108,"Lens"),(3.01,.124,"Iron"),(3.055,.062,"Iron")])
        lamp.finish()
        collar = kit.Part(6,f"Near Farol · anillo {s:g} m")
        lathe(collar,p,8,[(.211,.069,"Iron"),(.239,.069,"Iron"),(.25,.058,"Iron")])
        collar.finish()
    posts = kit.Part(7,"Mid Bolardos · remates de Balboa")
    for s in (12.,62.):
        point = walk.point(s,walk.outer+.33)
        assert outlines[0].contains(Point(point).buffer(.10))
        assert walk.inner(s)-walk.outer-.43 > 1.5
        lathe(posts,xyz(point,walk.top(point)),8,
              [(-.022,.083,"Iron"),(.07,.083,"Iron"),(.13,.059,"Painted"),
               (.69,.059,"Painted"),(.735,.061,"Iron"),(.78,.044,"Iron")])
    posts.finish()
    grates = kit.Part(5,"Mid Sumideros · marcos y ranuras")
    for s in (15.5,27.,48.,59.):
        point = walk.point(s,walk.outer+.24)
        assert outlines[0].contains(Point(point).buffer(.21))
        x,y,z = xyz(point,walk.top(point)+.014)
        grates.box("Shadow",x-.135,x+.135,y-.145,y+.145,z-.03,z)
        for k in range(5):
            u = x-.104+k*.048
            grates.box("Grate",u,u+.024,y-.144,y+.144,z+.001,z+.014)
    grates.finish()


def inspect(runs, outlines, base):
    scene = kit.bpy.context.scene
    deps = kit.bpy.context.evaluated_depsgraph_get()

    def hit(point):
        x,y,_ = xyz(point,0)
        found, location, normal, _, _, _ = scene.ray_cast(
            deps,Vector((x,y,15)),Vector((0,0,-1)))
        assert found and normal.z > .6, point
        return location.z+base

    for (walk,rows),outline,station in zip(runs,outlines,(23.,29.)):
        sill = walk.anchor["sillM"]
        # Probe across each contact edge, 2 cm out from the mapped wall.
        errors = []
        for i in range(-4,5):
            s = walk.sill+i*walk.half/5
            errors.append(abs(hit(walk.point(s,walk.inner(s)-.01))-sill))
        assert max(errors) <= .03, errors
        # Measure the straight frontage normal to the road, excluding
        # the skewed mitre where both legs already share a full-width seam.
        width = min(walk.uv(row[-1])[1]-walk.uv(row[0])[1] for row in rows[1:])
        clear = width-KERB_WIDTH
        assert clear > 1.14
        a,b = (walk.point(s,(walk.inner(s)+walk.kerb(s)+KERB_WIDTH)/2)
               for s in (station,station+5))
        assert outline.contains(LineString((a,b)))
        kerb_lift = [walk.top(row[0])-walk.grade(row[0]) for row in rows]
        road_shoulder_lift = .39 if walk.index == 1 else .345
        assert min(kerb_lift) > road_shoulder_lift+.025, kerb_lift
        assert max(kerb_lift) < .65, kerb_lift
        print("KERB_LIFT",walk.road,round(min(kerb_lift),3),round(max(kerb_lift),3))
        eye = (a[0],hit(a)+1.63,a[1])
        target = (b[0],hit(b)+1.36,b[1])
        start = Vector(xyz(a,eye[1]-base))
        end = Vector(xyz(b,target[1]-base))
        assert not scene.ray_cast(deps,start,(end-start).normalized(),
                                  distance=(end-start).length)[0]
        print("WALK",walk.road,json.dumps(dict(
              minimumWidthM=round(width,3),clearWidthM=round(clear,3),
              sillErrorM=round(max(errors),4),
              eye=[round(v,3) for v in eye],target=[round(v,3) for v in target])))


def height_plane(points):
    (x,y,z),(a,b,c),(u,v,w) = points
    dx,dy,dz = a-x,b-y,c-z
    ex,ey,ez = u-x,v-y,w-z
    det = dx*ey-dy*ex
    gx,gy = (dz*ey-dy*ez)/det,(dx*ez-dz*ex)/det
    return lambda p: z+gx*(p[0]-x)+gy*(p[1]-y)


def audit_shoulder(road, runs, outlines, triangles, base, *, exported=False):
    """Compare emitted road and Blender triangle planes over their full overlap."""
    walk,rows = runs[1]
    faces = []
    for pts,_,_,lod in triangles:
        a,b,c = pts
        normal = (Vector(b)-Vector(a)).cross(Vector(c)-Vector(a))
        # Vertical kerb and paver sides meet the shoulder transversely.
        # Their upper and lower edges are checked by the adjacent slab faces.
        if abs(normal.z) <= .001*normal.length:
            continue
        world = [(X+x,Z-y,base+z) for x,y,z in pts]
        faces.append((Polygon([(x,z) for x,z,_ in world]), height_plane(world),
                      normal.z > 0,lod))
    index = STRtree([f[0] for f in faces])
    for source, (shoulder,asphalt) in zip(("projected","tile-rounded"),road):
        shoulder_xy = [Polygon([(x,z) for x,_,z in tri]) for tri in shoulder]
        asphalt_xy = unary_union([Polygon([(x,z) for x,_,z in tri]) for tri in asphalt])
        _, asphalt_gap = index.query_nearest(asphalt_xy, return_distance=True)
        clearance = min(asphalt_gap)
        assert clearance >= .08, clearance
        assert not outlines[0].intersects(unary_union(shoulder_xy))
        overlap = outlines[1].intersection(unary_union(shoulder_xy))
        min_station,max_station = (f(walk.uv(p)[0] for p in get_coordinates(overlap))
                                   for f in (min,max))
        start = max(walk.uv(p)[0] for p in rows[0])
        bend = walk.uv(FEATURES[walk.road]["p"][1])[0]
        assert min_station-start > 8 and bend-max_station > 25
        upper,lower,top_area,bottom_area = [],[],0.,0.
        top_patches = []
        for tri,road_poly in zip(shoulder,shoulder_xy):
            road_height = height_plane([(x,z,y) for x,y,z in tri])
            for face_id in index.query(road_poly, predicate="intersects"):
                poly,height,top,lod = faces[face_id]
                patch = poly.intersection(road_poly)
                gaps = [height(p)-road_height(p) for p in get_coordinates(patch)]
                if top:
                    upper.extend(gaps)
                    if exported:
                        top_patches.append(patch)
                    elif lod == 0:
                        top_area += patch.area
                else:
                    lower.extend(gaps)
                    bottom_area += patch.area
        if exported:
            # GLB combines detail tiers. Count areas under the decorative
            # pavers just once and catch gaps along the narrow curb top.
            assert overlap.difference(unary_union(top_patches)).area < .002
        else:
            assert abs(top_area-overlap.area) < .002
        assert abs(bottom_area-overlap.area) < .002
        assert min(upper) > .025 and max(lower) < -.025, (min(upper),max(lower))
        print("SHOULDER","GLB" if exported else "BLEND",source,json.dumps(dict(
              asphaltGapM=round(clearance,4),overlapM2=round(overlap.area,3),
              topGapM=round(min(upper),4),undersideGapM=round(-max(lower),4),
              overlapStationsM=[round(min_station,3),round(max_station,3)],
              mitreGapAlongRoadM=round(min_station-start,3),
              bendGapAlongRoadM=round(bend-max_station,3))))


def build():
    active()
    assert kit.bpy.app.background and kit.bpy.app.version[:3] == (5,3,1)
    grade, road = terrain()
    runs = build_walks(grade)
    outlines = check_layout(runs)
    kit.active = active
    kit.TITLE = PLAN["title"]
    kit.BLEND,kit.GLB = ROOT/"paseotreinta.blend",ROOT/"paseotreinta.glb"
    kit.LAT,kit.LON = PLAN["projection"]["anchorLatLon"]
    kit.ANGLE,kit.PALETTE = 0,PALETTE
    kit.CREDIT = " ".join((PLAN["credit"],PLAN["terrain"]["credit"],
                           PLAN["terrain"]["disclaimer"],"See paseotreinta.plan.json."))
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "C1 · estimated pedestrian surfaces and sill connections"
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,4,0),116
    surface(runs)
    furniture(runs,outlines)
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z -= base
        obj.data.update()
    scene["BaseMetres"] = base
    scene["Origin"] = f"{X}, {Z} | {base:.5f} m EGM2008 | X east | Y north | Z up"
    inspect(runs,outlines,base)
    kit.save_reopen()
    tris = list(kit.geometry())
    counts, bounds = [], []
    for tier in range(3):
        coords = list(zip(*(p for tri,_,_,lod in tris if lod <= tier for p in tri)))
        counts.append(len(coords[0])//3)
        bounds.append(tuple((min(c),max(c)) for c in coords))
    assert counts[0] < counts[1] < counts[2] < 15000
    assert bounds[0] == bounds[1] == bounds[2]
    assert bounds[0][2][0] == 0
    audit_shoulder(road,runs,outlines,tris,base)
    kit.export(tris)
    audit_shoulder(road,runs,outlines,kit.geometry(imported=True),base,exported=True)
    active()
    print("PLACEMENT",json.dumps(dict(id=PLAN["id"],x=X,z=Z,groundM=round(base,5),
                                    heightM=round(bounds[0][2][1],5),triangles=counts)))


if __name__ == "__main__":
    build()
