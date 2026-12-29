"""Archivo Nacional de Panamá, Calidonia. Build with Blender 5.3.1 bpy.

Run .venv-blender/bin/python -B models/skyline/archivo.py from the project root.
Plans © OpenStreetMap contributors, ODbL 1.0. See archivo.sources.json.
"""
from importlib.util import module_from_spec, spec_from_file_location
from math import atan2, cos, dist, sin, tau
from pathlib import Path

spec = spec_from_file_location("archivo_tools", Path(__file__).with_name("point.py"))
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
Part = kit.Part
kit.BLEND = Path(__file__).resolve().with_suffix(".blend")
kit.GLB = kit.BLEND.with_suffix(".glb")
kit.TITLE = "Archivo Nacional de Panamá"
kit.CREDIT = ("Plan © OpenStreetMap contributors, ODbL 1.0. "
              "Visual observations from Pierre Garrido and Randy Navarro B., "
              "CC BY-SA 4.0. See archivo.sources.json.")
# Origin at the centroid of w384909789 v4. Local +X runs towards Calle 32
# and the front faces -Y. The Blender scene itself is east, north, up.
X, Z = -1974.174953, 134.446108
kit.LAT, kit.LON = 8.97-Z/110601, -79.52+X/109967
kit.ANGLE = atan2(46.961, 27.085)
HEIGHT = 16.42
kit.PALETTE = {
    "Quarry": ("Concrete", "c8bda6"), "Weathering": ("Concrete", "8a8174"),
    "Shell": ("Concrete", "e4d8bd"), "Paving": ("Concrete", "b3a99a"),
    "Lime": ("Paint", "f3ead4"), "Cool stone": ("Paint", "dbd2c0"),
    "Shade": ("Paint", "988d7c"), "Teak": ("Paint", "68402b"),
    "Deep": ("Glass", "2a3744"), "Reflection": ("Glass", "46596a"),
    "Iron": ("Metal", "3f4c4a"), "Bronze": ("Metal", "876036"),
    "Gold": ("Metal", "d2a761"),
    "Bark": ("Concrete", "88634b"), "Palm": ("Paint", "3d8059"),
    "Fern": ("Paint", "6a9a48"), "Laurel": ("Paint", "236445"),
}
# Counter-clockwise in this frame. Preserve the small asymmetry of both
# end pavilions. The central three edges below are the columned portico.
BODY = [(27.323,-9.254),(27.310,-5.910),(29.596,-5.911),
        (29.532,5.933),(27.140,5.938),(27.123,10.041),
        (-27.089,10.041),(-27.065,6.259),(-29.738,6.266),
        (-29.667,-5.587),(-26.911,-5.585),(-26.889,-9.254)]
PORCH = [(-7.166,-11.994),(.108,-11.988),(7.379,-11.997),
         (7.365,-9.251),(-7.189,-9.253)]
# OSM w1568313841 v1. Split the runs at both mapped gates instead
# of running a continuous wall through the steps or the rear service alley.
RAILS = [(-30.257,15.246),(-30.127,-12.607),(-7.179,-12.637),
         (-7.180,-13.475),(-1.55,-13.486)]
EAST = [(2.19,-13.490),(6.860,-13.490),(6.849,-12.429),
        (29.872,-12.456),(29.768,9.44)]
CENTER = .108


def band(mesh, finish, x, y, z, top, r, r2=None, count=16, flute=0):
    """Tapered ring with optional flutes cut into alternate vertices."""
    def circle(h, radius):
        return [(x+cos(i*tau/count)*(radius-flute*(i%2)),
                 y+sin(i*tau/count)*(radius-flute*(i%2)),h) for i in range(count)]
    a, b = circle(z,r), circle(top,r if r2 is None else r2)
    for i in range(count):
        mesh.face(finish,a[i-1],a[i],b[i],b[i-1])


def block():
    body = Part(1,"Masonry | two-storey envelope")
    body.prism("Quarry",BODY,0,1.44,"Cool stone")
    body.prism("Shell",BODY,1.428,12.86,"Weathering")
    body.prism("Quarry",PORCH,0,.075)
    body.finish()
    lines = Part(1,"Near Rusticated plinth and stone courses")
    for side in (-1,1):
        lo,hi = (-26.85,-7.19) if side<0 else (7.37,27.31)
        for i in range(28):
            z=.324+i*.422
            # Shallow scored joints behind the projecting surrounds.
            kit.wall(lines,"Quarry" if z>1.45 else "Weathering",
                     (lo,-9.272),(hi,-9.272),z,z+.019)
    lines.finish()
    rim = Part(1,"Setback attic and portico beam")
    rim.box("Weathering",-26.95,27.15,-9.03,9.8,12.86,13.29,"Paving")
    rim.box("Quarry",-7.16,7.37,-11.91,-8.12,13.18,15.42)
    rim.box("Cool stone",-6.55,6.76,-11.77,-7.72,15.42,15.94)
    rim.box("Quarry",-4.12,4.33,-11.71,-7.60,15.94,HEIGHT)
    rim.finish()
    trim = Part(2,"Mid Projecting cornice and string courses")
    for z,h,d,m in [(1.41,.16,.11,"Lime"),(6.26,.13,.1,"Cool stone"),
                    (11.23,.22,.19,"Lime"),(12.58,.13,.23,"Quarry"),
                    (12.82,.27,.44,"Lime"),(13.12,.11,.35,"Quarry")]:
        # The tall upper windows behind the portico reach 12.45 m.
        # Stop the lower string course at the two returns.
        spans = [(-27,-7.19),(7.37,27.41)] if z==11.23 else [(-27,27.41)]
        for lo,hi in spans:
            trim.box(m,lo,hi,-9.254-d,-8.9,z,z+h)
        trim.box(m,-27.22,27.25,9.89,10.041+d,z,z+h)
        for x in [-29.65,29.59]:
            trim.box(m,x-d,x+d,-5.96,6.19,z,z+h)
    for z,h,d,m in [(13.25,.28,.20,"Lime"),(13.73,.09,.14,"Lime"),
                    (14.92,.13,.20,"Cool stone"),(15.16,.27,.50,"Shell"),
                    (15.43,.09,.59,"Weathering")]:
        trim.box(m,-7.16-d,7.37+d,-11.91-d,-8.15,z,z+h)
    trim.finish()
    dentils = Part(2,"Near Shadow blocks below the cornices")
    for count,dx,ref,h in [(31,.491,-12.26,15.08),(109,.49,-9.55,12.72)]:
        for i in range(count):
            x=CENTER+(i-(count-1)/2)*dx
            if count>31 and abs(x)<7.55:
                continue
            dentils.box("Shell",x-.112,x+.112,ref,ref+.34,h-.13,h+.10)
    dentils.finish()


def fenestration():
    glass = Part(3,"Mid Window bays and high vents")
    detail = Part(3,"Near Muntins and stone reveals")
    piers = Part(3,"Mid Recessed pilaster rhythm")
    wing = [8.59+3.14*i for i in range(6)]
    for x in [CENTER+s*u for s in (-1,1) for u in wing]+[CENTER-4.41,CENTER,CENTER+4.41]:
        center = abs(x)<7
        for i,(lo,hi) in enumerate(((2.38,5.61),(7.22,10.76))):
            if center and i:
                lo,hi = 7.95,12.45
            if abs(x-CENTER)<.1 and not i:
                continue
            w = .955 if center else .839
            glass.box("Deep" if i==0 else "Reflection",x-w,x+w,-9.306,-9.22,lo,hi)
            for z,d in ((lo-.12,.215),(hi,.128)):
                detail.box("Cool stone",x-w-.14,x+w+.14,-9.245-d,-9.17,z,z+.12)
            for a in (-w,-w*.5,0,w*.5,w):
                detail.box("Iron",x+a-.022,x+a+.022,-9.345,-9.29,lo,hi)
            for j in range(1,6):
                z = lo+(hi-lo)*j/6
                detail.box("Iron",x-w,x+w,-9.359,-9.31,z-.024,z+.024)
        if not center:
            glass.box("Shade",x-.67,x+.67,-9.302,-9.21,11.69,12.32)
            for i in range(6):
                a=x-.55+.22*i
                detail.box("Iron",a-.024,a+.024,-9.338,-9.28,11.7,12.31)
    for s in (-1,1):
        for i in range(6):
            x = CENTER+s*(10.16+i*3.14)
            piers.box("Cool stone",x-.306,x+.306,-9.502,-9.1,1.45,10.48)
            piers.box("Quarry",x-.415,x+.415,-9.579,-9.09,1.38,1.93)
            piers.box("Lime",x-.46,x+.46,-9.605,-9.13,10.45,11.26)
            for dx in (-.30,0,.30):
                detail.box("Quarry",x+dx-.062,x+dx+.062,-9.68,-9.52,10.64,11.08)
    # The end returns and the rear are conjectural. Keep the hierarchy of
    # each wing, without extending the front colonnade around the building.
    for lo,hi in ((2.32,5.63),(7.23,10.78)):
        for s in (-1,1):
            edge = -29.77 if s==-1 else 29.64
            for y in [-3.52,.19,3.9]:
                glass.box("Deep",edge-.15,edge+.15,y-.89,y+.89,lo,hi)
                detail.box("Lime",edge-.25,edge+.25,y-1.1,y+1.1,lo-.14,lo)
                for dz in (.995,2.11):
                    detail.box("Iron",edge-.19,edge+.19,y-.89,y+.89,lo+dz,lo+dz+.049)
                for yy in (y-.35,y+.35):
                    detail.box("Iron",edge-.19,edge+.19,yy-.024,yy+.024,lo,hi)
        for i in range(15):
            x = CENTER+(i-7)*3.55
            glass.box("Reflection",x-.84,x+.84,9.95,10.11,lo,hi)
            detail.box("Shell",x-1.,x+1.,9.92,10.33,lo-.18,lo)
            detail.box("Iron",x-.032,x+.032,10.09,10.18,lo,hi)
            for z in (lo+1.2,lo+2.4):
                detail.box("Iron",x-.84,x+.84,10.09,10.2,z,z+.063)
    glass.finish()
    detail.finish()
    piers.finish()


def porch():
    # Keep the stair clear on the axis of n14284373626. Its centre is
    # 0.21 m left of the gate centre, just as in the surveyed plan.
    # The first pair of column footings begin 1.484 m from this axis.
    # Keep the entire plinth over solid masonry.
    half = 1.445
    steps = Part(4,"Main stair and landing")
    for i in range(8):
        y = -12.08+.253*i
        steps.box("Paving",CENTER-half,CENTER+half,y,y+.271,.06,.18*(i+1))
    steps.box("Cool stone",CENTER-half,CENTER+half,-10.064,-9.22,.058,1.44)
    steps.box("Quarry",-7.166,CENTER-half,-11.988,-9.196,.048,1.44)
    steps.box("Quarry",CENTER+half,7.36,-11.987,-9.196,.048,1.44)
    steps.finish()
    trim=Part(4,"Near Bullnose at the entrance steps")
    for i in range(8):
        y=-12.08+.253*i
        z=.18*(i+1)
        trim.box("Lime",CENTER-half,CENTER+half,y-.021,y+.066,z-.039,z+.008)
    trim.finish()
    door = Part(4,"Mid Teak doors and fanlight")
    door.box("Deep",CENTER-1.65,CENTER+1.65,-9.38,-9.215,1.43,6.36)
    door.box("Teak",CENTER-1.3,CENTER+1.3,-9.442,-9.32,1.44,5.02)
    door.box("Iron",CENTER-.038,CENTER+.038,-9.483,-9.428,1.45,5.04)
    for z in (5.07,6.39):
        door.box("Lime",CENTER-1.83,CENTER+1.83,-9.63,-9.185,z,z+.22)
    door.face("Quarry",(CENTER-1.825,-9.59,6.61),(CENTER+1.825,-9.59,6.61),
              (CENTER,-9.59,7.41))
    door.finish()
    panels=Part(4,"Near Recessed door panels")
    for s in (-1,1):
        for i in range(2):
            x=CENTER+s*(.418+i*.526)
            panels.box("Bronze",x-.195,x+.195,-9.472,-9.414,1.69,4.769)
            panels.box("Teak",x-.161,x+.161,-9.494,-9.449,1.78,4.68)
    panels.finish()
    iron = Part(4,"Near Transom lattice and pulls")
    for i in range(-3,4):
        x=CENTER+i*.45
        iron.box("Cool stone",x-.034,x+.034,-9.468,-9.361,5.26,6.41)
    for dx in (-.165,.165):
        iron.box("Gold",CENTER+dx-.038,CENTER+dx+.038,-9.57,-9.427,2.34,3.18)
    iron.finish()
    for i,dx in enumerate((-6.445,-2.16,2.16,6.445),1):
        x,y = CENTER+dx,-11.05
        shafts=Part(4,f"Fluted order {i:02}")
        shafts.box("Lime",x-.676,x+.676,y-.67,y+.67,1.44,1.83)
        band(shafts,"Cool stone",x,y,1.83,2.1,.647,.49)
        band(shafts,"Lime",x,y,2.1,12.19,.498,.434,40,.029)
        band(shafts,"Shell",x,y,12.19,13.05,.442,.735)
        shafts.box("Cool stone",x-.773,x+.773,y-.774,y+.774,13.03,13.31)
        shafts.finish()
        carving=Part(4,f"Near Leaf capital and collar {i:02}")
        for h,d in ((2.06,.569),(12.19,.49),(12.94,.76)):
            ring=[(x+d*cos(a*tau/24),y+d*sin(a*tau/24)) for a in range(24)]
            carving.prism("Quarry",ring,h-.069,h+.064)
        for j in range(12):
            a=j*tau/12
            for z,r in [(12.23,.51),(12.575,.621)]:
                base=(x+(r-.105)*cos(a),y+(r-.105)*sin(a),z)
                tip=(x+(r+.158)*cos(a),y+(r+.158)*sin(a),z+.389)
                edge=(x+(r+.085)*cos(a),y+(r+.085)*sin(a),z+.205)
                l=(edge[0]+.123*sin(a),edge[1]-.123*cos(a),edge[2])
                k=(edge[0]-.123*sin(a),edge[1]+.123*cos(a),edge[2])
                carving.face("Quarry",base,k,tip)
                carving.face("Shell",base,tip,l)
        carving.finish()


# Original monoline strokes. The inscription is geometry rather than an
# image or an embedded font. Coordinates form a two by four construction grid.
LETTERS = {
    'A':['001420','0222'], 'R':['0004242202','0220'], 'C':['24040020'],
    'H':['0004','2024','0222'], 'I':['0020','1014','0424'], 'V':['041024'],
    'O':['0110212324140401'], 'S':['240402222000'],
    'N':['00042024'], 'L':['040020'], 'E':['24040020','0222'],
}


def inscription():
    p=Part(5,"Near Archivos Nacionales | cast letters")
    label="ARCHIVOS NACIONALES"
    for i,letter in enumerate(label):
        left=CENTER+(i-(len(label)-1)*.5)*.605-.191
        for code in LETTERS.get(letter,[]):
            coords=[(left+int(x)*.191,14.003+int(y)*.174)
                    for x,y in zip(code[::2],code[1::2])]
            for a,b in zip(coords,coords[1:]):
                r=.027/dist(a,b)
                dx,dz=(b[1]-a[1])*r,(a[0]-b[0])*r
                p.face("Bronze",(a[0]+dx,-11.959,a[1]+dz),(b[0]+dx,-11.959,b[1]+dz),
                       (b[0]-dx,-11.959,b[1]-dz),(a[0]-dx,-11.959,a[1]-dz))
    # Simplified central relief in the parapet above the lettering.
    for i in range(16):
        a,b=tau*i/16,tau*(i+1)/16
        p.face("Shade" if i%2 else "Quarry",(CENTER,-11.924,15.876),
               (CENTER+.432*cos(a),-11.852,15.876+.393*sin(a)),
               (CENTER+.432*cos(b),-11.852,15.876+.393*sin(b)))
    p.finish()


def grounds():
    rails=Part(6,"Mid Wrought iron fence | open at both gates")
    bars=Part(6,"Near Pickets and bronze finials")
    for chain in (RAILS,EAST):
        for a,b in zip(chain,chain[1:]):
            n=max(1,round(dist(a,b)/2.48))
            for z,h,width,mat in [(0,.14,.075,"Paving"),(.35,.079,.032,"Iron"),
                                  (1.85,.08,.039,"Iron"),(2.17,.046,.027,"Bronze")]:
                v,w=kit.outward(a,b,width)
                i,j=kit.outward(a,b,-width)
                rails.prism(mat,[v,w,j,i],z,z+h)
            for k in range(n*10):
                x,y=kit.mix(a,b,k/(10*n))
                if k%10==0:
                    rails.box("Iron",x-.060,x+.060,y-.06,y+.06,.12,2.31)
                    rails.box("Bronze",x-.083,x+.083,y-.083,y+.083,2.31,2.396)
                else:
                    # Crossed blades keep slender uprights visible side-on.
                    for dx,dy in ((.018,0),(0,.018)):
                        q=[(x-dx,y-dy,.125),(x+dx,y+dy,.125),
                           (x+dx,y+dy,2.226),(x-dx,y-dy,2.226)]
                        bars.face("Iron",*q)
                        bars.face("Iron",*(tuple(c+.002 for c in v) for v in reversed(q)))
        x,y=chain[-1]
        rails.box("Iron",x-.062,x+.062,y-.062,y+.062,.12,2.33)
    rails.finish()
    bars.finish()
    # Spacing and planting dates are unknown. Match the observed rhythm of
    # palm groups without copying any photographic pixels. OSM marks one tree.
    places=[(24.632,-14.394,6.6),(-21.5,-11.096,5.45),(-16.34,-11.78,5.72),
            (-11.35,-11.05,5.1),(10.45,-11.21,5.57),(14.6,-11.42,5.78),
            (18.71,-11.23,5.22),(22.87,-11.48,5.61)]
    for i,(x,y,h) in enumerate(places):
        p=Part(7,f"Mid Palm {i+1:02} | estimated canopy")
        band(p,"Bark",x,y,0,h,.168,.089,9)
        for j in range(13):
            a=j*tau/13+i*.71
            r=1.19+(j%4)*.278
            side=.263+.054*(j%2)
            way=[(0,h,.09),(.32,h+.58+(j%3)*.145,.8),(.73,h+.64+(j%3)*.229,1),
                 (1,h+.16+.14*(j%4),.76),(1.18,h-1.03+.36*(j%4),.04)]
            spans=[]
            for length,z,w in way:
                u=length*r
                px,py=x+u*cos(a),y+u*sin(a)
                spans.append([(px-k*side*w*sin(a),py+k*side*w*cos(a),z-abs(k)*.105*w)
                              for k in (-1,0,1)])
            for a1,b1 in zip(spans,spans[1:]):
                for k in (0,1):
                    top=[a1[k],b1[k],b1[k+1],a1[k+1]]
                    p.face(("Fern","Palm","Laurel")[(j+i+k)%3],*top)
                    p.face("Laurel",*((u,v,z-.017) for u,v,z in reversed(top)))
        p.finish()


def main():
    kit.setup()
    scene=kit.bpy.context.scene
    scene["Survey"]="OSM w384909789 v4 | 2 levels | height estimated"
    for i,s in enumerate(("Building","Cornices","Bays","Portico","Frieze",
                          "Street boundary","Avenida Perú palms"),1):
        kit.COLS[i].name=f"{i:02} {s}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view=area.spaces.active.region_3d
                view.view_location=(0,0,7)
                view.view_distance=65
    block()
    fenestration()
    porch()
    inscription()
    grounds()
    kit.save_reopen()
    triangles=list(kit.geometry())
    assert abs(max(p[2] for tri,*_ in triangles for p in tri)-HEIGHT)<.001
    print("Triangles",len(triangles))
    kit.export(triangles)


if __name__=="__main__":
    main()
