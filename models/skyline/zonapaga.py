"""Zona Paga del Marañón, w553563488 v7, layer 1. Roof only.

Plan © OpenStreetMap contributors, ODbL 1.0. Estimated ground derived
from Copernicus WorldDEM-30. See zonapaga.plan.json for both notices.
Only the outline and 3 m height are mapped. All offsets, architecture,
colours, circulation and equipment are original visual estimates.
"""
import json
import subprocess
from math import atan2, dist, floor, hypot
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def active():
    local = REPO / ".cache/PAUSE"
    for marker in (local, Path(getenv("OPEN_PTY_PAUSE") or local)):
        if marker.exists() or marker.is_symlink():
            raise SystemExit("Project pause")


active()
import point as kit

PLAN = json.loads((ROOT / "zonapaga.plan.json").read_text())
X, Z = PLAN["base"]
ROOF = PLAN["features"]["w553563488"]["p"]
A, B, C, D, _ = ROOF
# s runs southeast down the island. t increases towards the service lanes.
U, V = [(d-a)/dist(A, D) for a, d in zip(A, D)]
END, LIP, DECK = 18.08, 7.34, .145
ROWS = (-2.35, 4.1)
BENTS = range(-15, 16, 5)
PURLINS = (-3.86, ROWS[0], -.4, 2.16, ROWS[1], 6.38)
COLLECTIONS = ("Andén", "Bordes táctiles", "Pórticos", "Cubierta",
               "Aguas pluviales", "Bancas", "Acceso")
PALETTE = {
    "Caliza": ("Concrete", "d5cdbd"), "Arena": ("Concrete", "dcd4c5"),
    "Canto": ("Concrete", "afa99e"), "Junta": ("Concrete", "867f75"),
    "Alerta": ("Concrete", "edac39"), "Relieve": ("Concrete", "ffd36b"),
    "Petróleo": ("Paint", "19535c"), "Turquesa": ("Paint", "318488"),
    "Ámbar": ("Paint", "ffb343"), "Arcilla": ("Paint", "b26340"),
    "Miel": ("Paint", "d98952"), "Nácar": ("Paint", "eeeae0"),
    "Cubierta clara": ("Metal", "d6e0dc"), "Aluminio": ("Metal", "a5b8b9"),
    "Acero": ("Metal", "54696d"), "Sombra": ("Metal", "263b40"),
    "Luz": ("Glass", "fff4cf"), "Lector": ("Glass", "15323b"),
}


def world(s, t):
    return X+U*s+V*t, Z+V*s-U*t


def plane(s, t):
    # A shared shallow grade keeps every bearing and roof seam planar.
    return 6.601 - .0068*s - .019*t


def west(s):
    # Parallel to the rendered Calle 23 shoulder, about 18 cm inside.
    return -5.33 - .03846*s


def site():
    # Same local viewer pipeline as balboaoeste. Only take the plan's
    # adjacent ways, with tile rounding, simplification and display widths.
    script = """
    import {readFileSync} from 'node:fs'
    import {createHash} from 'node:crypto'
    import {makeTerrain} from './src/relief.js'
    import {cutTerrain} from './src/centenario.js'
    import {nativePads} from './src/metro.js'
    const read = path => JSON.parse(readFileSync(path))
    const plan = read('models/skyline/zonapaga.plan.json')
    const roads = read('public/city/-2_0.json').roads.filter(([id])=>plan.features['w'+id])
    const data = readFileSync('public/relief/heights.bin')
    if(createHash('sha256').update(data).digest('hex')!==plan.terrain.releasedGridSha256)
      throw Error('Check terrain revision')
    const buf = data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength)
    const y = cutTerrain(makeTerrain(read('public/relief/grid.json'),buf,nativePads()),[])
    const grid = []
    for(let z=940;z<=985;z+=5){
      const row=[]
      for(let x=-2170;x<=-2125;x+=5) row.push(y(x,z))
      grid.push(row)
    }
    console.log(JSON.stringify([grid,roads]))
    """
    grid, roads = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", script], cwd=REPO))

    def grade(x, z):
        u, v = (x+2170)/5, (z-940)/5
        i, j = floor(u), floor(v)
        a, b = u-i, v-j
        n, s = grid[j:j+2]
        return (n[i]*(1-a-b)+n[i+1]*a+s[i]*b if a+b < 1 else
                s[i+1]*(a+b-1)+s[i]*(1-a)+n[i+1]*(1-b))

    heights = [grade(*p) for p in ROOF]
    print("Mapped corner grades", heights[:-1])
    assert abs(min(heights)-6.3805)<.001 and abs(max(heights)-6.9163)<.001
    return grade, roads


def edges(poly):
    return zip(poly, poly[1:]+poly[:1])


def inset(p, a, b):
    return ((b[1]-a[1])*(p[0]-a[0])-(b[0]-a[0])*(p[1]-a[1]))/dist(a, b)


def separation(poly, strip):
    # Separating axes from both convex polygons, including the road ends.
    # Maximum projected gap is a conservative lower bound on distance.
    return max(min(inset(p, a, b) for p in other)
               for shape, other in ((poly, strip), (strip, poly))
               for a, b in edges(shape))


def check_roads(envelope, roads):
    assert {f"w{k}" for k, *_ in roads} == {
        key for key, item in PLAN["features"].items() if "highway" in item["t"]}
    gaps = {}
    for key, width, bridge, points in roads:
        # geometry.js street() extends each end by 9% of full width.
        w = width + (2 if width >= 7 else 0)
        for (x,z), (a,b) in zip(points, points[1:]):
            length = hypot(a-x, b-z)
            u, v = (a-x)/length, (b-z)/length
            strip = [(x+u*s-v*t, z+v*s+u*t)
                     for s,t in ((-.09*w,w/2), (length+.09*w,w/2),
                                 (length+.09*w,-w/2), (-.09*w,-w/2))]
            # Both rings run clockwise in numerical XZ. Reverse the
            # direction for the exterior half-plane test below.
            gap = separation(envelope[::-1], strip[::-1])
            assert gap > .15, (key, gap)
            gaps[key] = min(gap, gaps.get(key, float("inf")))
    print("Minimum strip gaps (m)", {k:round(v, 3) for k,v in gaps.items() if v<10})


class Part(kit.Part):
    """Coordinates in the inclined island frame. Omit buried contact faces."""
    def face(self, color, *points):
        super().face(color, *((s,t,h+plane(s,t)) for s,t,h in points))

    def block(self, color, x0, x1, y0, y1, z0, z1, omit="", cap=None):
        assert x0 < x1 and y0 < y1 and z0 < z1
        ring = [(x0,y0), (x1,y0), (x1,y1), (x0,y1)]
        low = [(x,y,z0) for x,y in ring]
        high = [(x,y,z1) for x,y in ring]
        if "b" not in omit:
            self.face(color, *reversed(low))
        if "t" not in omit:
            self.face(cap or color, *high)
        for i, side in enumerate("lwrn"):
            if side not in omit:
                self.face(color, low[i-1], low[i], high[i], high[i-1])

    def run(self, color, start, end, profile, skip=(), ends=True):
        """Sweep a CCW (t,h) profile along s, with optional raking edges."""
        def section(s):
            return [(s,t(s) if callable(t) else t,h) for t,h in profile]
        a,b = section(start), section(end)
        if ends:
            self.face(color, *reversed(a))
            self.face(color, *b)
        for i in range(len(a)):
            if i not in skip:
                self.face(color, a[i-1], a[i], b[i], b[i-1])


def platform(grade):
    slab = Part(1, "Losa · rampa y bordillo")
    tactile = Part(2, "Bandas de advertencia")
    texture = Part(2, "Near Botones y guías")
    xs = [-17.7, -15, -12.5, -10, -7.5, -5, -2.5, 0, 2.5, 5, 7.5, 10, 12.5, 15.1, 17.7]
    # Replace the paving faces with tactile inlays. At the entry the
    # central 2.8 m descend to a small lip above the sampled ground.
    def row(s):
        y = west(s)
        return [y+.28,y+.52,y+.92,-3.32,-.72,-.6,2.2,2.32,5.45,6.38,6.78,7.02]

    def top(i, j):
        s = xs[i]
        t = row(s)[j]
        h = grade(*world(s,t))+.018-plane(s,t) if s==xs[-1] and j in (5,6) else DECK
        return s,t,h

    last = len(row(0))-1
    for i in range(len(xs)-1):
        for j in range(last):
            a,b,c,d = top(i,j),top(i+1,j),top(i+1,j+1),top(i,j+1)
            if j in (1,9):
                tactile.face("Alerta",a,b,c,d)
            elif i==len(xs)-2 and j in (4,5,6):
                slab.face("Canto",a,b,c)
                slab.face("Canto",a,c,d)
            else:
                col = "Canto" if j in (0,10) else ("Caliza","Arena")[(i+j)%2]
                slab.face(col,a,b,c,d)

    perimeter = ([top(i,0) for i in range(len(xs))] +
                 [top(-1,j) for j in range(1,last)] +
                 [top(i,last) for i in reversed(range(len(xs)))] +
                 [top(0,j) for j in reversed(range(1,last))])
    foot = [(s,t,grade(*world(s,t))-.04-plane(s,t)) for s,t,h in perimeter]
    for (a,b),(p,q) in zip(edges(perimeter),edges(foot)):
        slab.face("Canto",p,q,b,a)
        slab.face("Junta",(0,0,-.10),q,p)
    slab.finish()
    tactile.finish()
    for side in (1,9):
        for i in range(-49,50):
            s = .354*i
            for offset in (.102,.298):
                t = row(s)[side]+offset
                # Short raised bars with bevelled ends, cast into the strip.
                texture.run("Relieve",s-.065,s+.065,
                            [(t-.038,DECK),(t+.038,DECK),(t+.028,DECK+.009),
                             (t-.028,DECK+.009)],skip=(1,))
    texture.finish()


def canopy():
    skin = Part(4, "Techo · alero bicolor")
    # The fascia replaces the edge of the skin, including the two ends.
    ring = [(-END,west(-END)),(END,west(END)),(END,7.08),(-END,7.08)]
    skin.face("Nácar", *((s,t,2.895) for s,t in reversed(ring)))
    skin.face("Cubierta clara", *((s,t,2.984) for s,t in ring))
    for (s,t),(x,y) in edges(ring):
        for low, high, color in ((2.895,2.921,"Ámbar"),(2.921,2.984,"Petróleo")):
            skin.face(color,(s,t,low),(x,y,low),(x,y,high),(s,t,high))
    skin.finish()
    caps = Part(4, "Remates del techo")
    for s in (-18.04,18.04):
        caps.block("Aluminio",s-.025,s+.025,west(s)+.01,7.065,2.984,3,"b")
    caps.finish()
    seams = Part(4, "Mid Juntas alzadas")
    for i in range(-24,25):
        s = i*.74
        seams.block("Aluminio",s-.018,s+.018,west(s)+.03,7.055,2.984,3,"b")
    seams.finish()
    beams = Part(3, "Correas del cielo raso")
    for y in PURLINS:
        beams.block("Aluminio",-18,18,y-.052,y+.052,2.81,2.895,"t")
    beams.finish()
    lights = Part(4, "Mid Luminarias lineales")
    for s in (-12.5,-7.5,-2.5,2.5,7.5,12.5):
        for t in (-1.32,3.18):
            lights.block("Acero",s-.93,s+.93,t-.094,t+.094,2.833,2.895,"t")
            lights.block("Luz",s-.88,s+.88,t-.073,t+.073,2.805,2.833,"t")
    lights.finish()


def portals():
    for i,s in enumerate(BENTS,1):
        bent = Part(3, f"Marco {i:02} · ménsulas y pilares")
        base = Part(3, f"Mid Marco {i:02} · placas y protección")
        # Taper towards the free ends. The level central underside carries
        # through both column heads, well clear of the waiting space.
        a = west(s)+.31
        bent.run("Petróleo",s-.125,s+.125,
                 [(a,2.744),(-2.65,2.605),(4.4,2.605),(6.84,2.744),
                  (6.84,2.81),(a,2.81)],skip=(5,))
        # The purlin soles close the six bearing patches. Fill only
        # the exposed intervals so no two faces share a contact plane.
        start = a
        for stop in (*[y-.052 for y in PURLINS],6.84):
            assert start < stop
            bent.face("Petróleo",(s-.125,start,2.81),(s+.125,start,2.81),
                      (s+.125,stop,2.81),(s-.125,stop,2.81))
            start = stop+.104
        for y in ROWS:
            bent.block("Turquesa",s-.108,s+.108,y-.135,y+.135,DECK,2.605,"bt")
            # Wraparound collars, returned to the shaft on the exposed lip.
            for z,h,w,d,color in ((DECK,.24,.176,.207,"Canto"),
                                  (DECK+.24,.039,.148,.175,"Acero"),
                                  (.83,.075,.115,.142,"Ámbar"),
                                  (2.515,.09,.123,.176,"Acero")):
                # Bottom and top rims around the rectangular post.
                base.block(color,s-w,s+w,y-d,y+d,z,z+h,"bt")
                for up in (False,True):
                    level = z+h if up else z
                    if level in (DECK,2.605) or (not up and z==DECK+.24):
                        continue
                    iw,idp = (.148,.175) if up and z==DECK else (.108,.135)
                    def rim(dx,dy):
                        return [(s+dx*x,y+dy*t,level) for x,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
                    for (p,q),(r,t) in zip(edges(rim(w,d)),edges(rim(iw,idp))):
                        base.face(color, *((p,q,t,r) if up else (p,r,t,q)))
        bent.finish()
        base.finish()


def drainage():
    gutter = Part(5, "Canalón del alero bajo")
    # Open trough with a dark bed and a folded outer edge.
    gutter.run("Petróleo",-END,END,
               [(7.08,2.84),(LIP,2.84),(LIP,2.964),(LIP-.035,2.964),
                (LIP-.035,2.872),(7.11,2.872),(7.11,2.965),(7.08,2.965),
                (7.08,2.895)],skip=(8,))
    gutter.finish()
    for s in (-14.68,.32,15.32):
        pipe = Part(5, f"Mid Bajante {s:g}")
        pipe.block("Acero",s-.058,s+.058,4.22,7.27,2.681,2.797)
        pipe.block("Acero",s-.058,s+.058,7.13,7.27,2.797,2.84,"bt")
        pipe.block("Aluminio",s-.058,s+.058,4.22,4.336,DECK+.018,2.681,"bt")
        pipe.block("Sombra",s-.13,s+.13,4.12,4.52,DECK,DECK+.018,"b")
        pipe.finish()
        grate = Part(5, f"Near Rejilla {s:g}")
        for i in range(7):
            x = s+.032*i-.096
            grate.block("Aluminio",x-.007,x+.007,4.36,4.5,DECK+.018,DECK+.024,"b")
        grate.finish()


def seating():
    for i,s in enumerate((-12.5,-7.5,-2.5,2.5,7.5),1):
        bench = Part(6, f"Bancas {i:02} · asientos y pies")
        slats = Part(6, f"Mid Bancas {i:02} · respaldos")
        arms = Part(6, f"Near Bancas {i:02} · apoyabrazos")
        for y,side in zip(ROWS,(-1,1)):
            def piece(obj,color,x,w,t,d,z,h,omit=""):
                centre = y+side*t
                obj.block(color,s+x-w/2,s+x+w/2,centre-d/2,centre+d/2,
                          DECK+z,DECK+z+h,omit)
            for x in (-.85,.85):
                piece(bench,"Acero",x,.11,0,.29,0,.385,"bt")
                piece(bench,"Sombra",x,.14,0,.46,.385,.039)
                piece(slats,"Acero",x,.065,-.259,.066,.39,.475)
            for k in range(3):
                piece(bench,"Miel" if k!=1 else "Arcilla",0,2.45,
                      .15*(k-1),.14,.42,.044)
            for z in (.604,.744):
                piece(slats,"Miel",0,2.45,-.212,.036,z,.113)
            for x in (-1.14,0,1.14):
                for t in (-.15,.15):
                    piece(arms,"Acero",x,.038,t,.038,.464,.165,"bt")
                piece(arms,"Petróleo",x,.05,0,.365,.629,.038)
        bench.finish()
        slats.finish()
        arms.finish()


def access():
    gates = Part(7, "Control · pasos y hojas")
    trim = Part(7, "Mid Validadores")
    rails = Part(7, "Mid Barandillas de acceso")
    details = Part(7, "Near Pasamanos y divisiones")
    # Two standard passages and a wider central lane facing the ramp.
    for t in (-.92,.12,1.48,2.52):
        gates.block("Acero",12.94,13.98,t-.115,t+.115,DECK,1.055,"b","Turquesa")
        trim.block("Ámbar",13.66,13.91,t-.095,t+.095,1.055,1.135,"b","Lector")
        trim.block("Aluminio",13.04,13.47,t-.1,t+.1,1.055,1.083,"b")
    for t,span in ((-.92,1.04),(.12,1.36),(1.48,1.04)):
        for a,b,omit in ((t+.115,t+span/2-.042,"w"),(t+span/2+.042,t+span-.115,"n")):
            gates.block("Turquesa",13.415,13.455,a,b,.38,.921,omit,"Ámbar")
    for a,b in ((-4.53,-1.035),(2.635,6.19)):
        for z in (.38,1.143):
            rails.block("Acero",13.437,13.493,a,b,z,z+.057,"n" if a<0 else "w")
        for i in range(4):
            y = a+.05+(b-a-.1)*i/3
            rails.block("Petróleo",13.36,13.442,y-.036,y+.036,DECK,1.21,"b")
        for i in range(1,18):
            y = a+(b-a)*i/18
            details.block("Aluminio",13.45,13.48,y-.014,y+.014,.437,1.143,"bt")
    for t in (-.81,2.41):
        details.block("Ámbar",15.34,17.61,t-.031,t+.031,1.012,1.067)
        for x in (15.41,17.54):
            details.block("Acero",x-.03,x+.03,t-.03,t+.03,DECK,1.012,"bt")
    for obj in (gates,trim,rails,details):
        obj.finish()


def build():
    active()
    assert kit.bpy.app.background and kit.bpy.app.version[:3] == (5,3,1)
    grade, roads = site()
    envelope = [world(s,t) for s,t in ((-END,west(-END)),(END,west(END)),
                                        (END,LIP),(-END,LIP))]
    assert min(inset(p,a,b) for p in envelope for a,b in edges(ROOF[:-1])) > .03
    check_roads(envelope, roads)
    kit.active = active
    kit.TITLE = PLAN["title"]
    kit.BLEND, kit.GLB = ROOT/"zonapaga.blend", ROOT/"zonapaga.glb"
    kit.LAT, kit.LON = PLAN["projection"]["anchorLatLon"]
    kit.ANGLE, kit.PALETTE = atan2(-V,U), PALETTE
    terrain = PLAN["terrain"]
    kit.CREDIT = " ".join((PLAN["credit"],terrain["credit"],terrain["disclaimer"],
                           terrain["license"],"Estimated ground and design. See zonapaga.plan.json."))
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "OSM w553563488 v7 | roof 3 m layer 1 | design and setbacks estimated"
    scene["Terrain"] = json.dumps(terrain,ensure_ascii=False)
    scene["Plan"] = json.dumps(PLAN["database"],ensure_ascii=False)
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location, view.view_distance = (0,0,1.6),37
    active()
    platform(grade)
    canopy()
    portals()
    drainage()
    seating()
    access()
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for vertex in obj.data.vertices:
            vertex.co.z -= base
        obj.data.update()
    scene["BaseMetres"] = base
    scene["Origin"] = f"{base:.5f} m EGM2008 | X east | Y north | Z up"
    kit.save_reopen()
    tris = list(kit.geometry())
    counts, bounds = [], []
    for level in range(3):
        pts = {(X+x,Z-y,h) for tri,_,_,lod in tris if lod<=level for x,y,h in tri}
        bounds.append([(min(axis),max(axis)) for axis in zip(*pts)])
        counts.append(sum(lod<=level for *_,lod in tris))
        assert min(inset((x,z),a,b) for x,z,h in pts for a,b in edges(envelope)) > -.00001
    print("Bounds X Z height",bounds,"Triangles",counts)
    assert counts[0]<counts[1]<counts[2] and counts[0]<2000 and counts[2]<11000
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2][0]==0
    kit.export(tris)
    active()
    print("PLACEMENT",json.dumps(dict(id=PLAN["id"],base=PLAN["base"],groundM=round(base,5),
          heightM=round(bounds[0][2][1],5),triangles=counts)))


if __name__ == "__main__":
    build()
