"""Edificio circular · La Exposición. One estimated storey on OSM w1569539368.
© OpenStreetMap contributors, ODbL-1.0. See glorieta.plan.json for terms,
terrain notices and the distinction between tags and original design.
Run with .venv-blender/bin/python -B models/skyline/glorieta.py
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / ".cache/PAUSE"
    for marker in (local, Path(getenv("OPEN_PTY_PAUSE", local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit("Project paused")


active()
import point as kit
from shapely.geometry import Point, Polygon

PLAN = json.loads(Path(__file__).with_suffix(".plan.json").read_text())
ID, D = PLAN["id"], PLAN["design"]
X, Z = PLAN["base"]
WAY = PLAN["features"]["w1569539368"]
RING = [(round(x-X, 4), round(Z-z, 4)) for x,z in WAY["p"][:-1]]
PLOT = Polygon(RING)
CENTRE = PLOT.centroid.coords[0]
SILL, SPRING, HALF = D["sillM"], D["springM"], D["openingWidthM"]/2
BACK = -D["recessM"]
COLLECTIONS = ("Gradas facetadas", "Tambor y derrames", "Paños en sombra",
               "Pilastras gemelas", "Arcos rebajados", "Friso y vuelo", "Faldones de teja")
PALETTE = {
    "Piedra tostada": ("Concrete", "95806a"), "Arena": ("Concrete", "c6b297"),
    "Arenisca": ("Concrete", "dac7a8"), "Sombra": ("Concrete", "937b60"),
    "Estuco": ("Paint", "e4d4b5"), "Lino": ("Paint", "f2e6ca"),
    "Caliza": ("Paint", "fbf1d9"), "Ocre": ("Paint", "b69870"),
    "Penumbra": ("Glass", "243438"), "Luneta": ("Glass", "3c5152"),
    "Bronce": ("Metal", "756049"), "Pátina": ("Metal", "453d32"),
    "Siena": ("Concrete", WAY["t"]["roof:colour"].lstrip("#")),
    "Arcilla": ("Concrete", "ac5c36"), "Canto": ("Concrete", "733820"),
    "Caballete": ("Concrete", "c57347"), "Canal": ("Concrete", "b6653c"),
}


def ring(scale):
    return [kit.mix(CENTRE, p, scale) for p in RING]


def rounded(p):
    return tuple(round(v*100)/100 for v in p)


def toe(p):
    # Keep the original twelve radial lines. Move each tip inward in 0.1 mm
    # increments until both float32 and centimetre exports are inside.
    for i in range(1, 70):
        q = kit.mix(p, CENTRE, i*.0001/dist(p,CENTRE))
        if PLOT.contains(Point(rounded(q))):
            return q
    raise ValueError(p)


def bands(part, lower, z, profile):
    for scale, h, finish in profile:
        upper = ring(scale)
        for i,(a,b) in kit.edges(lower):
            part.face(finish, (*a,z), (*b,z), (*upper[(i+1)%12],h), (*upper[i],h))
        lower, z = upper, h


def mouldings():
    plinth = kit.Part(1, "Basamento de doce cantos")
    outline = list(map(toe, RING))
    plinth.face("Piedra tostada", *((*p,0) for p in reversed(outline)))
    bands(plinth, outline, 0, [
        (.992,.31,"Piedra tostada"), (.966,.35,"Arena"), (.966,.46,"Arenisca"),
        (.928,.49,"Lino"), (.928,.70,"Arena"), (.945,.74,"Sombra"),
        (.945,.79,"Lino"), (D["wallScale"],SILL,"Arenisca")])
    plinth.finish()
    cornice = kit.Part(6, "Entablamento de alero poligonal")
    bands(cornice, ring(D["wallScale"]), D["corniceM"], [
        (.945,3.67,"Arena"), (.945,3.75,"Lino"), (.932,3.78,"Sombra"),
        (.932,3.94,"Estuco"), (.969,4.01,"Arena"), (.976,4.10,"Caliza"),
        (.976,4.14,"Pátina"), (.982,D["eaveM"],"Canto")])
    cornice.finish()


def bay(index, a, b):
    width = dist(a,b)
    label = f" · paño {index+1:02}"

    def at(x, h, depth=0):
        u,v = kit.mix(a,b,.5+x/width)
        return u+(b[1]-a[1])*depth/width, v-(b[0]-a[0])*depth/width, h

    def panel(part, color, left, right, bottom, top, depth):
        part.face(color, at(left,bottom,depth), at(right,bottom,depth),
                  at(right,top,depth), at(left,top,depth))

    def relief(part, color, left, right, bottom, top, front, rear=0):
        # Five exposed faces, with returns to the supporting plane.
        rim = [(left,bottom),(right,bottom),(right,top),(left,top)]
        part.face(color, *(at(x,z,front) for x,z in rim))
        for _,(p,q) in kit.edges(rim):
            part.face(color, at(*p,rear), at(*q,rear), at(*q,front), at(*p,front))

    def arch(extra):
        return [((HALF+extra)*u, SPRING+(D["archRiseM"]+extra)*(1-u*u))
                for u in (i/4 for i in range(-4,5))]

    wall = kit.Part(2, "Jambas y bóveda corta"+label)
    glass = kit.Part(3, "Fondo oscuro y travesaño"+label)
    curve = arch(0)
    for left,right in ((-width/2,-HALF),(HALF,width/2)):
        panel(wall,"Estuco",left,right,SILL,D["corniceM"],0)
    for p,q in zip(curve,curve[1:]):
        wall.face("Estuco",at(*p),at(*q),at(q[0],D["corniceM"]),at(p[0],D["corniceM"]))
    perimeter = [(-HALF,SILL),*curve,(HALF,SILL)]
    for j,(p,q) in kit.edges(perimeter):
        wall.face("Arenisca" if j==10 else "Sombra",at(*p),at(*p,BACK),at(*q,BACK),at(*q))
    wall.finish()
    panel(glass,"Penumbra",-HALF,HALF,SILL,SPRING,BACK)
    glass.face("Luneta",*(at(*p,BACK) for p in reversed(curve)))
    panel(glass,"Bronce",-HALF,HALF,SPRING-.045,SPRING+.045,BACK+.028)
    glass.finish()

    frame = kit.Part(3, "Mid Montantes de bronce"+label)
    relief(frame,"Pátina",-.033,.033,SILL,SPRING-.045,BACK+.05,BACK)
    for x in (-.31,.31):
        panel(frame,"Bronce",x-.016,x+.016,SILL,SPRING-.045,BACK+.024)
    frame.finish()
    tracery = kit.Part(3, "Near Radios de luneta"+label)
    for x,z in curve[2:7:2]:
        tracery.face("Bronce",at(-.014,SPRING,BACK+.018),at(.014,SPRING,BACK+.018),
                     at(x+.014,z-.01,BACK+.018),at(x-.014,z-.01,BACK+.018))
    for l,r in ((-HALF,-.033),(.033,HALF)):
        panel(tracery,"Bronce",l,r,1.45,1.48,BACK+.032)
    tracery.finish()

    shafts = kit.Part(4, "Fustes de esquina"+label)
    caps = kit.Part(4, "Mid Ábacos y plintos"+label)
    flutes = kit.Part(4, "Near Filetes verticales"+label)
    for side in (-1,1):
        x = side*(width/2-.154)
        relief(shafts,"Lino",x-.086,x+.086,.785,3.68,.105)
        relief(caps,"Caliza",x-.13,x+.13,.80,.995,.156,-.01)
        relief(caps,"Caliza",x-.139,x+.139,3.52,3.665,.163,-.01)
        for offset in (-.041,.041):
            relief(flutes,"Caliza",x+offset-.012,x+offset+.012,1.05,3.45,.12,.105)
        relief(flutes,"Arenisca",x-.108,x+.108,3.456,3.518,.131)
        relief(flutes,"Arenisca",x-.102,x+.102,.998,1.046,.13)
    for part in (shafts,caps,flutes):
        part.finish()

    archivolt = kit.Part(5, "Mid Rosca de estuco"+label)
    outer = arch(.085)
    for p,q,r,s in zip(curve,curve[1:],outer,outer[1:]):
        archivolt.face("Lino",at(*p,.06),at(*q,.06),at(*s,.06),at(*r,.06))
        archivolt.face("Arena",at(*p),at(*q),at(*q,.06),at(*p,.06))
        archivolt.face("Caliza",at(*s),at(*r),at(*r,.06),at(*s,.06))
    for sign in (-1,1):
        x = sign*(HALF+.046)
        relief(archivolt,"Lino",x-.064,x+.064,SPRING-.086,SPRING,.087)
    archivolt.finish()
    key = kit.Part(5, "Near Clave trapezoidal"+label)
    rim = [(-.06,3.37),(.06,3.37),(.106,3.54),(-.106,3.54)]
    key.face("Caliza",*(at(*p,.094) for p in rim))
    for _,(p,q) in kit.edges(rim):
        key.face("Arenisca",at(*p),at(*q),at(*q,.094),at(*p,.094))
    key.finish()
    teeth = kit.Part(6, "Near Dentículos de cornisa"+label)
    for i in range(-4,5):
        x = i*width/9
        relief(teeth,"Lino",x-.048,x+.048,3.858,3.96,.209,.11)
    teeth.finish()


def roof():
    tiles = kit.Part(7, "Cono de siena y labios de teja")
    ribs = kit.Part(7, "Mid Nervios de barro")
    rolls = kit.Part(7, "Near Cobijas intermedias")
    hips = kit.Part(7, "Limatesas radiales")
    # Each row has its own slope and a projecting lower edge. The riser
    # between courses is recessed below the next lip.
    n = D["courses"]
    for j in range(n):
        s = .982-.92*j/n
        t = .982-.92*(j+1)/n
        z = D["eaveM"]+2.24*j/n
        h = D["eaveM"]+2.24*(j+1)/n
        bands(tiles,ring(s),z,[(t-.009,h-.031,"Arcilla" if j in (1,5,8) else "Siena"),
                               (t,h,"Canto")])
        divisions = (8,8,8,6,6,4,4,4,2,2)[j]
        for _,(a,b) in kit.edges(RING):
            def section(k, scale, level):
                def tip(u, rise):
                    p = kit.mix(CENTRE,kit.mix(a,b,u/divisions),scale)
                    return (*p,level+rise)
                return tip(k-.17,0),tip(k,.032),tip(k+.17,0)

            for k in range(1,divisions):
                part = ribs if k%2==0 else rolls
                l,m,r = section(k,s,z)
                u,v,w = section(k,t-.009,h-.031)
                part.face("Canal",l,m,v,u)
                part.face("Arcilla",m,r,w,v)
                part.face("Canto",l,r,m)
                part.face("Canal",u,v,w)
    bands(tiles,ring(.062),6.42,[(.069,6.47,"Canto"),(.069,6.52,"Canal")])
    for i,(a,b) in kit.edges(ring(.069)):
        tiles.face("Siena",(*a,6.52),(*b,6.52),(*CENTRE,D["heightM"]))
        p = RING[i]
        def hip(scale, h, spread):
            left = kit.mix(p,RING[i-1],spread)
            right = kit.mix(p,RING[(i+1)%12],spread)
            return [(*kit.mix(CENTRE,q,scale),h+dz)
                    for q,dz in ((left,-.047),(p,.087),(right,-.047))]
        l,m,r = hip(.983,D["eaveM"],.043)
        u,v,w = hip(.058,6.42,.18)
        hips.face("Caballete",l,m,v,u)
        hips.face("Arcilla",m,r,w,v)
        hips.face("Canto",l,r,m)
        hips.face("Siena",u,v,w)
    for part in (tiles,ribs,rolls,hips):
        part.finish()


def audit(rows):
    assert PLOT.exterior.is_ccw and PLOT.equals(PLOT.convex_hull)
    points = {p for tri,*_ in rows for p in tri}
    assert all(PLOT.covers(Point(p[:2])) for p in points)
    counts, boxes = [], []
    for level in range(3):
        selected = [row for row in rows if row[3]<=level]
        assert {row[1] for row in selected}==set(kit.GROUPS)
        boxes.append([(min(c),max(c)) for c in zip(*(p for tri,*_ in selected for p in tri))])
        counts.append(len(selected))
    assert boxes[0]==boxes[1]==boxes[2]
    assert counts[0]<counts[1]<counts[2] and all(a<=b for a,b in zip(counts,(2100,4800,10500))),counts
    for tri,_,_,level in rows:
        if level<2:
            pts = [rounded(p) for p in tri]
            assert len(set(pts))==3 and all(PLOT.covers(Point(p[:2])) for p in pts)
    (west,east),(south,north),(bottom,top) = boxes[0]
    assert bottom==0 and abs(top-D["heightM"])<.00001
    return dict(id=ID,x=X,z=Z,groundM=D["groundM"],heightM=D["heightM"],
                bounds=[round(c,4) for c in (X+west,Z-north,X+east,Z-south)],triangles=counts)


def build():
    kit.active, kit.TITLE = active, PLAN["title"]
    kit.BLEND, kit.GLB = ROOT/f"{ID}.blend", ROOT/f"{ID}.glb"
    kit.ANGLE, kit.PALETTE = 0, PALETTE
    kit.LAT, kit.LON = PLAN["projection"]["anchorLatLon"]
    terrain = PLAN["terrain"]
    kit.CREDIT = " ".join((PLAN["credit"],terrain["credit"],terrain["disclaimer"],
                           PLAN["original"],"See glorieta.plan.json."))
    kit.setup()
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location, view.view_distance = (*CENTRE,3.15),13
    scene = kit.bpy.context.scene
    scene["Origin"] = f"{X}, {Z} | {D['groundM']} m EGM2008 | X east | Y north | Z up"
    scene["BaseMetres"] = D["groundM"]
    scene["Survey"] = "OSM w1569539368 v1 | 1 level | height and architectural details estimated"
    mouldings()
    for i,(a,b) in kit.edges(ring(D["wallScale"])):
        bay(i,a,b)
    roof()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    rows = list(kit.geometry())
    assert audit(rows)==placement
    kit.export(rows)
    print("PLACEMENT",json.dumps(placement))


if __name__=="__main__":
    build()
