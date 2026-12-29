"""Original C1 sidewalk and sill approaches. Evidence in paseo32.plan.json."""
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
from shapely.geometry import LineString, MultiPoint, Polygon, box
from shapely.ops import unary_union

PLAN = json.loads((ROOT / "paseo32.plan.json").read_text())
X, Z = PLAN["base"]
FEATURES = PLAN["features"]
START, END = PLAN["design"]["stationRangeM"]
EDGE, BACK = PLAN["design"]["offsetRangeM"]
FURNISH = PLAN["design"]["furnishingLimitM"]
BURIAL = PLAN["design"]["burialM"]
A, B = FEATURES["w28878221"]["p"]
DX, DZ = ((b-a)/dist(A, B) for a, b in zip(A, B))
BANDS = (EDGE, 4.54, 5.06, FURNISH, 6.31, 6.94, BACK)
COLLECTIONS = ("Losa y bordillos", "Umbrales", "Adoquines", "Drenaje",
               "Jardineras y palmas", "Faroles", "Bolardos")
PALETTE = {
    "Mortar": ("Concrete", "aca498"), "Shell": ("Concrete", "d9d0bf"),
    "Dune": ("Concrete", "c7bba7"), "Pearl": ("Concrete", "e0d7c7"),
    "Clay": ("Concrete", "b7957c"), "Sill": ("Concrete", "cec2ad"),
    "Amber": ("Concrete", "c99045"), "Edge": ("Concrete", "a67c48"),
    "Basin": ("Concrete", "938d80"), "Cap": ("Concrete", "c3baaa"),
    "Soil": ("Concrete", "51463b"), "Slot": ("Concrete", "363834"),
    "Silver": ("Metal", "aebbc0"), "Cast": ("Metal", "566062"),
    "Opal": ("Glass", "fff0c6"), "Stem": ("Paint", "81745b"),
    "Fern": ("Paint", "527647"), "Palm": ("Paint", "638750"),
    "Leaf": ("Paint", "3e6345"),
}


def xz(s, d):
    return A[0]+s*DX-d*DZ, A[1]+s*DZ+d*DX


def sd(p):
    x, z = p[0]-A[0], p[1]-A[1]
    return x*DX+z*DZ, -x*DZ+z*DX


def xyz(p, h):
    return p[0]-X, Z-p[1], h


def terrain():
    active()
    script = """
    import {readFileSync} from 'node:fs'
    import {createHash} from 'node:crypto'
    import {makeTerrain} from './src/relief.js'
    import {cutTerrain} from './src/centenario.js'
    import {nativePads} from './src/metro.js'
    const data=readFileSync('public/relief/heights.bin')
    const info=JSON.parse(readFileSync('public/relief/grid.json'))
    const buffer=data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength)
    const height=cutTerrain(makeTerrain(info,buffer,nativePads()),[])
    const rows=Array.from({length:35},(_,j)=>
      Array.from({length:46},(_,i)=>height(i-1585,j+318)))
    console.log(JSON.stringify([createHash('sha256').update(data).digest('hex'),rows]))
    """
    digest, rows = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", script], cwd=REPO))
    assert digest == PLAN["terrain"]["releasedGridSha256"]

    def sample(p):
        u, v = p[0]+1585, p[1]-318
        i, j = floor(u), floor(v)
        assert 0 <= i < 45 and 0 <= j < 34
        a, b = u-i, v-j
        n, s = rows[j], rows[j+1]
        return (1-b)*((1-a)*n[i]+a*n[i+1])+b*((1-a)*s[i]+a*s[i+1])

    return sample


def eased_ramp(s, lo, hi):
    """Linear grade with 0.45 m eased transitions at the ends."""
    length = hi-lo
    t = min(length, max(0., s-lo))
    e = .45
    if t < e:
        return t*t/(2*e*(length-e))
    if t > length-e:
        return 1-(length-t)**2/(2*e*(length-e))
    return (t-e/2)/(length-e)


def walk_height(ground, s, d):
    rise, fall = PLAN["design"]["riseRunsM"]
    weight = min(eased_ramp(s, *rise), 1-eased_ramp(s, *fall))
    grade = ground(xz(s, d))
    crossfall = .014*(BACK-d)
    return grade + weight*(PLAN["doors"][0]["sillM"]-crossfall-grade)


def approaches():
    for door in PLAN["doors"]:
        a, b = (FEATURES[door["way"]]["p"][i] for i in door["indices"])
        direction = tuple((v-u)/dist(a, b) for u, v in zip(a, b))
        centre = door["centreXZ"]
        assert dist(centre, [(u+v)/2 for u, v in zip(a, b)]) < 1e-8
        half = door["openingM"]/2
        points = sorted(sd(tuple(c+r*t for c, t in zip(centre, direction)))
                        for r in (-half-.22, -half, 0., half, half+.22))
        for s, _ in points:
            assert PLAN['design']['riseRunsM'][0][1] <= s <= PLAN['design']['riseRunsM'][1][0]
        yield door, points


def wall_profile():
    fronts = [[sd(FEATURES[way]["p"][i]) for i in indices]
              for way, indices in PLAN["design"]["wallFronts"].items()]
    points = list(dict.fromkeys(p for front in fronts for p in front))
    assert all(a[0] < b[0] for a, b in zip(points, points[1:]))
    a, b = points[-2:]
    end_offset = a[1]+(b[1]-a[1])*(END-a[0])/(b[0]-a[0])
    return [(START, BACK), *points[:-1], (END, end_offset)]


def quad(part, finish, a, b, c, d):
    part.face(finish, a, b, c)
    part.face(finish, a, c, d)


def strip_cell(part, finish, ground, upper, sides):
    low = [(x, y, ground((X+x, Z-y))-BURIAL) for x, y, _ in upper]
    quad(part, finish, *upper)
    quad(part, "Mortar", *reversed(low))
    for i in sides:
        j = (i+1)%4
        quad(part, "Edge" if finish == "Amber" else "Mortar",
             low[i], low[j], upper[j], upper[i])


def sidewalk(ground, entries, wall):
    base = kit.Part(1, "Losa · bordillos de ámbar y retornos")
    land = kit.Part(2, "Tres umbrales · conexiones a 6.57 m")
    tiles = kit.Part(3, "Near Juntas alternadas y adoquines")
    anchors = {START, END, START+.62, END-.62}
    for lo, hi in PLAN["design"]["riseRunsM"]:
        anchors.update((lo, lo+.45, hi-.45, hi))
    anchors.update(s for _, points in entries for s, _ in points)
    anchors.update(s for s, _ in wall)
    ordered = sorted(anchors)
    stations = [a+(b-a)*i/n for a, b in zip(ordered, ordered[1:])
                for n in [ceil((b-a)/.64)] for i in range(n)]+[END]
    for row, (s, t) in enumerate(zip(stations, stations[1:])):
        end_return = t <= START+.62 or s >= END-.62
        for k, (d, e) in enumerate(zip(BANDS, BANDS[1:])):
            # Project station/offset winding reverses in Blender's XY plane.
            ring = [xyz(xz(u, v), walk_height(ground, u, v))
                    for u, v in ((s,d),(s,e),(t,e),(t,d))]
            amber = k == 0 or (end_return and k <= 1)
            sides = [i for i, exposed in enumerate((
                s == START, False, t == END, d == EDGE,
            )) if exposed]
            strip_cell(base, "Amber" if amber else "Clay" if k <= 2 else "Mortar",
                       ground, ring, sides)
            if not amber:
                tile_detail(tiles, ring, row, k, s, t, e-d)
    for (a, d), (b, e) in zip(wall, wall[1:]):
        rows = [s for s in stations if a <= s <= b]
        for row, (s, t) in enumerate(zip(rows, rows[1:])):
            p = d+(e-d)*(s-a)/(b-a)
            q = d+(e-d)*(t-a)/(b-a)
            sill = any(points[0][0] <= s and t <= points[-1][0] for _, points in entries)
            finish = "Sill" if sill else ("Shell","Dune","Pearl")[row%3]
            # Crossfall ends at BACK. Continue that edge elevation to the
            # wall so the adjoining tile course has no longitudinal seam lip.
            h, k = (walk_height(ground,u,BACK) for u in (s,t))
            ring = [xyz(xz(u,v),y) for u,v,y in ((s,BACK,h),(s,p,h),(t,q,k),(t,BACK,k))]
            if s == START:
                # The northwest flare closes to a point at the grade tie.
                upper = ring[1:]
                low = [(x,y,ground((X+x,Z-y))-BURIAL) for x,y,_ in upper]
                land.face(finish,*upper)
                land.face("Mortar",*reversed(low))
                quad(land,"Mortar",low[0],low[1],upper[1],upper[0])
            else:
                strip_cell(land, finish, ground, ring, [1,2] if t == END else [1])
    for part in (base, land, tiles):
        part.finish()
    return stations


def tile_detail(part, ring, row, band, s, t, width):
    a, b, c, d = ring

    def point(u, v):
        weights = (1-u,u-v,v,0) if u >= v else (1-v,0,u,v-u)
        return tuple(sum(w*p[i] for w,p in zip(weights, (a,b,c,d)))+
                     (.0035 if i == 2 else 0) for i in range(3))

    gap = .006
    u = gap/width
    v = gap/(t-s)
    if v >= .24:
        return
    seam = .42 if (row+band)%2 else .58
    for i, (lo, hi) in enumerate(((0,seam),(seam,1))):
        tile = [point(f,g) for f,g in ((lo+u,v),(hi-u,v),(hi-u,1-v),(lo+u,1-v))]
        color = "Clay" if band <= 2 else ("Shell","Dune","Pearl")[(row+band+i)%3]
        quad(part, color, *tile)
        for j in range(4):
            p, q = tile[j-1], tile[j]
            quad(part, color, (p[0],p[1],p[2]-.004), (q[0],q[1],q[2]-.004), q, p)


def slab(part, finish, s, d, length, width, bottom, top):
    ring = [xyz(xz(s+u*length/2, d+v*width/2), 0)[:2]
            for u, v in ((-1,-1),(-1,1),(1,1),(1,-1))]
    part.prism(finish, ring, bottom, top)


def turned(part, s, d, h, profile, colors, sides=8):
    rows = [[xyz(xz(s+r*cos(tau*i/sides), d-r*sin(tau*i/sides)), h+y)
             for i in range(sides)] for y, r in profile]
    part.face(colors[0], *reversed(rows[0]))
    for low, high, finish in zip(rows, rows[1:], colors):
        for i in range(sides):
            quad(part, finish, low[i-1], low[i], high[i], high[i-1])
    part.face(colors[-1], *rows[-1])


def drainage(ground):
    frames = kit.Part(4, "Canaletas · ranuras y marcos")
    bars = kit.Part(4, "Mid Rejillas transversales")
    for s in (38.1, 47.7, 55.3, 66.5):
        d = 4.76
        def grate(finish, part, u, length, width, lift):
            ring = [xyz(xz(a,b), walk_height(ground,a,b)+lift)
                    for a,b in ((u-length/2,d-width/2),(u-length/2,d+width/2),
                                (u+length/2,d+width/2),(u+length/2,d-width/2))]
            quad(part, finish, *ring)
        grate("Cast", frames, s, .77, .22, .006)
        grate("Slot", frames, s, .70, .147, .007)
        for i in range(-4,5):
            grate("Silver", bars, s+i*.072, .017, .146, .008)
    frames.finish()
    bars.finish()


def palms(ground):
    pots = kit.Part(5, "Jardineras octogonales · árido y tierra")
    crowns = kit.Part(5, "Palmas pequeñas · troncos y frondas")
    leaves = kit.Part(5, "Mid Folíolos plegados")
    for number, s in enumerate((45.6, 63.6)):
        d = 5.06
        h = walk_height(ground, s, d)
        def pot(l, w, elevation):
            c = .14
            return [xyz(xz(s+u,d+v),h+elevation) for u,v in
                    reversed(((-l+c,-w),(l-c,-w),(l,-w+c),(l,w-c),
                              (l-c,w),(-l+c,w),(-l,w-c),(-l,-w+c)))]
        rows = [pot(*spec) for spec in ((.71,.32,-.08),(.86,.43,.37),
                                         (.86,.43,.43),(.77,.35,.43),(.74,.32,.32))]
        pots.face("Basin", *reversed(rows[0]))
        for low, high, color in zip(rows, rows[1:], ("Basin","Cap","Cap","Basin")):
            for i in range(8):
                quad(pots, color, low[i-1], low[i], high[i], high[i-1])
        pots.face("Soil", *rows[-1])
        crown = h+1.74+.08*number
        turned(crowns, s, d, h, [(.31,.071),(.58,.065),(1.55,.044),
                                (crown-h,.082)], ["Stem","Stem","Fern"])
        for i, (heading, reach, lift, droop) in enumerate((
            (.02,.98,.27,.28),(.09,.78,.35,.13),(.23,.76,.43,-.08),
            (.38,1.02,.23,.32),(.49,.91,.29,.20),(.61,.64,.41,-.04),
            (.73,.92,.15,.24),(.91,.83,.28,.13),
        )):
            angle = tau*heading+.32*number
            ds, dd = .93*reach*cos(angle), .46*reach*sin(angle)

            def blade(t, side=0., drop=0.):
                return xyz(xz(s+t*ds-side*sin(angle),d+t*dd+side*.52*cos(angle)),
                           crown+.021*(i%3)+lift*sin(t*tau/2)-droop*t*t-drop)

            knots = (0,.22,.41,.61,.79,.91,1.)
            for a,b in zip(knots,knots[1:]):
                wa, wb = .013*(1-a), .013*(1-b)
                ring = [blade(a,-wa),blade(a,wa),blade(b,wb),blade(b,-wb)]
                if b == 1.:
                    crowns.face("Fern",*ring[:3])
                else:
                    quad(crowns,"Fern",*ring)
            for layer, positions in ((crowns,(.22,.41,.61,.79)),(leaves,(.31,.51,.70,.87))):
                for t in positions:
                    for sign in (-1,1):
                        u = t+.017*(sign > 0)
                        span = (.085+.105*sin(t*tau/2))*(.85+.06*((i+1)%3))
                        tip = blade(u+.10,sign*span,.055)
                        root = blade(u,sign*.006)
                        heel = blade(u+.082,sign*.009,.008)
                        fold = blade(u+.066,sign*.52*span,.014)
                        for tri in ((root,tip,fold),(fold,tip,heel)):
                            layer.face("Palm" if sign > 0 else "Leaf",
                                       *(tri if sign > 0 else reversed(tri)))
    for part in (pots, crowns, leaves):
        part.finish()


def lighting(ground):
    poles = kit.Part(6, "Faroles plateados · lentes opalescentes")
    hardware = kit.Part(6, "Mid Registros y collares")
    posts = kit.Part(7, "Bolardos · terminales de la franja")
    for s in (37.2, 55.9, 67.8):
        d = 5.04
        h = walk_height(ground, s, d)
        turned(poles, s, d, h, [(-.055,.13),(.12,.13),(.22,.073),(3.02,.045)],
               ["Cast","Silver","Silver"])
        slab(poles, "Silver", s+.09, d, .30,.11, h+2.93,h+3.02)
        slab(poles, "Cast", s+.24, d, .32,.20, h+2.90,h+2.97)
        slab(poles, "Opal", s+.25, d, .24,.15, h+2.881,h+2.902)
        slab(hardware, "Cast", s, d+.075, .09,.027, h+.27,h+.46)
    for s in (34., 69.5):
        d = 5.10
        h = walk_height(ground,s,d)
        turned(posts, s, d, h, [(-.04,.108),(.06,.108),(.58,.087),
                               (.626,.087),(.665,.066)], ["Cast","Cast","Silver","Cast"])
    for part in (poles, hardware, posts):
        part.finish()


def audit(scene, entries, stations, ground, wall):
    roads = PLAN["releasedTile"]["roads"]
    shoulder = LineString(roads["w28878221"]["p"]).buffer(4.3, cap_style="flat")
    drive = LineString(roads["w1583834304"]["p"]).buffer(1.4, cap_style="square")
    mapped_drive = LineString(FEATURES["w1583834304"]["p"]).buffer(1.4, cap_style="square")
    walk = box(START, FURNISH, END, BACK)
    openings = [box(p[0][0], FURNISH, p[-1][0], max(d for _,d in p))
                for _,p in entries]
    buildings = [Polygon([sd(p) for p in FEATURES[door["way"]]["p"]])
                 for door, _ in entries]
    clearance = [float("inf")]*3
    for obj in scene.objects:
        coords = [(X+v.co.x,Z-v.co.y) for v in obj.data.vertices]
        local = [sd(p) for p in coords]
        outline = MultiPoint(coords).convex_hull
        for i, road in enumerate((shoulder, drive, mapped_drive)):
            clearance[i] = min(clearance[i], outline.distance(road))
        if obj.users_collection[0].name[:2] in ("04","05","06","07"):
            hull = MultiPoint(local).convex_hull
            assert not any(hull.intersects(area) for area in [walk,*openings,*buildings]), obj.name
    assert min(clearance) > .07 and clearance[1] >= .93772, clearance
    assert BACK-FURNISH > 1.5
    land = kit.bpy.data.objects["Tres umbrales · conexiones a 6.57 m"]
    expected = Polygon([*wall, (END,BACK)])
    land.data.calc_loop_triangles()
    faces = [Polygon([sd((X+v.x,Z-v.y)) for v in
                      (land.data.vertices[i].co for i in tri.vertices)])
             for tri in land.data.loop_triangles if tri.normal.z > .5]
    paving = unary_union(faces)
    # The shared core surface is included in every tier.
    assert abs(sum(face.area for face in faces)-paving.area) < 1e-5
    assert paving.symmetric_difference(expected).area < 2e-5
    assert paving.intersection(box(START, EDGE, END, BACK)).area < 2e-5
    assert sum(paving.intersection(building).area for building in buildings) < 2e-5
    print("WALL INFILL", json.dumps(dict(areaM2=paving.area, profile=wall)))
    for door, points in entries:
        for s, d in points[1:4]:
            target = xyz(xz(s,d), door["sillM"])
            assert any(dist(v.co, target)<5e-6 for v in land.data.vertices), target
    grades = [walk_height(ground,s,d) for s in stations for d in BANDS]
    slopes = [abs(walk_height(ground,b,d)-walk_height(ground,a,d))/(b-a)
              for a,b in zip(stations,stations[1:]) for d in BANDS]
    print("LAYOUT", json.dumps(dict(ground=[min(ground(xz(s,d)) for s in stations for d in BANDS),
                                          max(ground(xz(s,d)) for s in stations for d in BANDS)],
                                    paving=[min(grades),max(grades)],maxRunningSlope=max(slopes),
                                    clearances=clearance,walkingWidth=BACK-FURNISH)))


def build():
    ground = terrain()
    entries = list(approaches())
    kit.active = active
    kit.TITLE = PLAN["title"]
    kit.BLEND, kit.GLB = ROOT/"paseo32.blend", ROOT/"paseo32.glb"
    kit.LAT, kit.LON = PLAN["projection"]["anchorLatLon"]
    kit.ANGLE, kit.PALETTE = 0, PALETTE
    kit.CREDIT = " ".join((PLAN["credit"], PLAN["terrain"]["credit"],
                           PLAN["terrain"]["disclaimer"], "See paseo32.plan.json."))
    kit.setup()
    scene = kit.bpy.context.scene
    for i, name in enumerate(COLLECTIONS, 1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location, view.view_distance = (2,0,1), 46
    wall = wall_profile()
    stations = sidewalk(ground, entries, wall)
    drainage(ground)
    palms(ground)
    lighting(ground)
    assert all(collection.objects for collection in kit.COLS.values())
    audit(scene, entries, stations, ground, wall)
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for vertex in obj.data.vertices:
            vertex.co.z -= base
        obj.data.update()
    scene["BaseMetres"] = base
    scene["Origin"] = f"{X}, {Z} | {base:.6f} m EGM2008 | X east | Y north | Z up"
    scene["Survey"] = "C1 · estimated paving, furniture and door approaches"
    kit.save_reopen()
    tris = list(kit.geometry())
    levels = [[p for tri,_,_,lod in tris if lod <= tier for p in tri] for tier in range(3)]
    counts = [len(points)//3 for points in levels]
    assert counts[0] < counts[1] < counts[2]
    assert all(count < cap for count, cap in zip(counts, (4300,7500,15300)))
    bounds = [[(min(axis),max(axis)) for axis in zip(*points)] for points in levels]
    assert bounds[0] == bounds[1] == bounds[2] and bounds[0][2][0] == 0
    kit.export(tris)
    active()
    print("PLACEMENT", json.dumps(dict(x=X,z=Z,groundM=base,bounds=bounds[0],triangles=counts)))


if __name__ == "__main__":
    build()
