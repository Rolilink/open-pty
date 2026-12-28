"""Ocean Two, Costa del Este. Run with Blender Foundation bpy 5.3.1.
Plan © OpenStreetMap contributors, ODbL 1.0. See ocean.sources.json.
"""
from math import radians, dist
from pathlib import Path
import importlib.util

# Private instance of the local Blender mesh and round-trip utilities.
# Do not load the other scene, execute its model builders or mutate its module.
spec = importlib.util.spec_from_file_location("ocean_tools", Path(__file__).with_name("point.py"))
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)
Part, wall, edges, outward = kit.Part, kit.wall, kit.edges, kit.outward
kit.BLEND = Path(__file__).resolve().with_suffix(".blend")
kit.GLB = kit.BLEND.with_suffix(".glb")
kit.TITLE = "Ocean Two"
kit.CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See ocean.sources.json"
kit.LAT, kit.LON = 9.01069298925, -79.46424981809
kit.ANGLE = radians(8.5)
kit.HEIGHT, kit.ROOF = 246., 230.
kit.PALETTE.update({"Sky":("Glass","367fa6"), "Dusk":("Glass","21557c"),
                    "Blue rail":("Glass","75b3cc"), "Pearl":("Paint","fffcf3")})

# w386075633 v7 and w1317933096 v1 together with the foot of the
# shaft form a rectangle at street level. Upper plan w1317933093 v2
# rotated into the street frame, rounded and inset at the balcony edge.
SHAFT = [(-16.3,-30.7),(-16.3,-35.7),(-15,-35.7),(-15,-37.8),
         (-13.85,-37.8),(-13.85,-38.45),(13.15,-38.45),(13.15,-28.5),
         (9.7,-28.5),(9.7,-24.45),(6.2,-24.45),(6.2,-19.15),
         (2.95,-19.15),(2.95,-15.95),(.8,-15.95),(.8,-14.05),
         (-1.8,-14.05),(-1.8,-15.9),(-4.1,-15.9),(-4.1,-18.9),
         (-7.8,-18.9),(-7.8,-24.4),(-8.5,-24.4),(-8.5,-27),
         (-12.65,-27),(-12.65,-27.95),(-14.9,-27.95),(-14.9,-30.7)]
DECK = 20.4
# Six podium levels, 64 typical floors and three stepped upper levels.
PITCH = (230-DECK)/64

def podium():
    mass = Part(1,"Far · six level plinth")
    mass.box("Lobby",-28.3,28.3,-38.1,37.7,0,4.9)
    mass.box("Grille",-29.15,29.15,-39,39,4.9,19.85)
    mass.box("Ivory",-29.35,29.35,-39.2,39.2,19.85,DECK,"Slab")
    mass.finish()
    decks = Part(2,"Mid · five gallery ledges")
    fins = Part(2,"Near · vertical screen modules")
    for j in range(5):
        h=4.9+j*2.99
        decks.box("Slab",-29.3,29.3,-39.15,39.15,h,h+.55)
    for sign in (-1,1):
        x,y=29.23*sign,39.07*sign
        for i in range(-14,15):
            fins.box("Nickel",x-.11,x+.11,2.6*i-.15,2.6*i+.15,4.95,19.79)
        for i in range(-11,12):
            fins.box("Ice",2.47*i-.16,2.47*i+.16,y-.1,y+.1,4.95,19.79)
    decks.finish()
    fins.finish()
    porch=Part(7,"Mid · Paseo entrance and border columns")
    for x in range(-27,28,6):
        for y in (-38.55,38.2):
            porch.box("Stone",x-.4,x+.4,y-.42,y+.42,0,4.91)
    porch.box("Nickel",-9,9,-39.34,-38,3.6,3.97)
    porch.finish()
    lobby=Part(7,"Near · glazed doors and soffit")
    for x in range(-9,10):
        lobby.box("Aluminium",x-.05,x+.05,-38.2,-38.08,.01,3.6)
    lobby.box("Deep",-8.97,8.97,-39.35,-38.9,3.64,3.84)
    lobby.finish()

def tower():
    skin=Part(3,"Far · mapped stepped shaft")
    skin.prism("Sky",SHAFT,DECK,230,"Slab")
    skin.finish()
    seams=Part(3,"Mid · side and rear spandrels")
    grid=Part(5,"Near · dark window bands")
    mullions=Part(5,"Near · vertical glazing beads")
    for i,(a,b) in edges(SHAFT):
        length=dist(a,b)
        for j in range(64):
            h=DECK+PITCH*j
            if length>=2:
                wall(seams,"Ice",*outward(a,b,.042),h,h+.46)
            wall(grid,"Dusk",*outward(a,b,.022),h+.46,h+1.02)
        if length>=2:
            n=round(length/1.85)
            for j in range(1,n):
                p,q=[kit.mix(a,b,(j+t)/n) for t in (-.028,.028)]
                wall(mullions,"Deep",*outward(p,q,.032),DECK,230)
    for p in (seams,grid,mullions):
        p.finish()
    # Faceted sea-front lips inside the parent footprint, separated from
    # the recessed glazing. Side faces return into the shaft.
    edge=[(-8.7,-38.40),(-6.3,-39.47),(-.45,-38.70),(5.4,-39.47),(7.8,-38.40)]
    for group in range(4):
        lips=Part(4,f"Mid · angular terraces {group+1}")
        glass=Part(4,f"Near · balustrades {group+1}")
        for j in range(group*16,(group+1)*16):
            h=DECK+PITCH*j
            lips.prism("Pearl",edge,h+.01,h+.97)
            for a,b in zip(edge,edge[1:]):
                wall(glass,"Blue rail",a,b,h+.97,h+1.64)
                wall(glass,"Aluminium",a,b,h+1.64,h+1.71)
        lips.finish()
        glass.finish()
    columns=Part(3,"Far · white ribs and core")
    for x in (-13.5,-9,8.1,12.8):
        columns.box("Pearl",x-.28,x+.28,-39.12,-38.35,DECK,230.2)
    columns.box("Ivory",-1.9,.9,-14.2,-13.93,DECK,231)
    columns.finish()

def crown():
    for j,(factor,h,top) in enumerate(((.92,230,234.5),(.75,234.5,239),(.53,239,243.5))):
        body=Part(6,f"Far · crown setback {j+1}")
        ring=[(x*factor,-28+(y+28)*factor) for x,y in [SHAFT[i] for i in (0,4,5,6,7,8,10,12,15,16,20,22,24,27)]]
        body.prism("Dusk",ring,h,top-.58)
        body.prism("Pearl",[(x*1.03,-28+(y+28)*1.03) for x,y in ring],top-.58,top,"Slab")
        body.finish()
        fins=Part(6,f"Mid · upper fins {j+1}")
        for x in (-13,-8,-3,2,7,12):
            y=-28-11.1*factor
            fins.box("Ice",x*factor-.18,x*factor+.18,y-.26,y+.14,h,top-.57)
        fins.finish()
    cap=Part(6,"Far · screened service cap")
    cap.box("Screen",-4,3,-31,-25,243.5,245.6)
    cap.box("Ice",-4.25,3.25,-31.25,-24.75,245.6,246)
    cap.finish()

if __name__=="__main__":
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    kit.setup()
    kit.bpy.context.scene["Survey"]="OSM w386075633 v7 | 73 levels 246 m | details estimated"
    for i,label in enumerate(("Podium","Sun screens","Tower","Balconies","Windows","Crown","Entrance"),1):
        kit.COLS[i].name=f"{i:02} {label}"
    podium()
    tower()
    crown()
    kit.save_reopen()
    mesh=list(kit.geometry())
    kit.levels(mesh)
    kit.export(mesh)
