"""Edificio Atalaya. Plan © OpenStreetMap contributors, ODbL 1.0.
w352060993 v5, w1583834306 and w1583834307 v1. Heights estimated.

Visual context: Guillaume Baviere, 19 March 2017, Commons revisions
1195159055 and 932743802 (CC BY-SA 2.0), see atalaya.sources.json.
Gallery and screen interpretation: Ayaita, 21 July 2012, Commons
revision 1223640201 (CC0). Dimensions and hidden faces are estimates.
"""
from math import dist
from sur import Part, ring, build, wall, outward, mix, edges

COLLECTIONS = ("Entrance and clerestory", "Apartment block", "Concrete eaves",
               "Castellated screens", "Corner galleries", "Roof and screens", "Fine metalwork")
PALETTE = {
    "Ochre": ("Paint","c98562"), "Pale": ("Paint","f6eddb"),
    "Clay": ("Paint","a9664d"), "Bone": ("Paint","e6d6bc"),
    "Lintel": ("Concrete","d6c5ac"), "Soffit": ("Concrete","a69d90"),
    "Roof": ("Concrete","aaa79f"), "Floor": ("Concrete","dcd1bf"),
    "Bays": ("Glass","425461"), "Door": ("Glass","22303a"),
    "Storm": ("Glass","354353"), "Pearl": ("Glass","596a73"),
    "Bronze": ("Metal","574940"), "Sand": ("Metal","c6af8d"),
    "Grille": ("Metal","405255"), "Silver": ("Metal","d4cfbf"),
    "Leaf": ("Paint","586638"), "Vine": ("Paint","37452b"),
}
LOT = ring("atalaya",352060993)
# Keep the inset on the inside of the concave return.
PLINTH = [(x*.974,.65 if .3<y<.7 else y*.973) for x,y in LOT]
WING = [(-7+(x+7)*.966,y*.956) for x,y in ring("atalaya",1583834307)]
DIVIDE = max(x for x,y in ring("atalaya",1583834306) if x<0)
WEST = DIVIDE+.22
BASE, STEP = 3.75, 3.05
TOWER = 6.4
ROOF = TOWER+11*STEP

# The short end of each projecting bay turns back to a pier. Between
# the two piers, the floor continues around a recessed L-shaped room.
DECK = [(WEST,-7.23),(.38,-7.23),(.38,-7.88),(8.08,-7.88),
        (8.08,-7.23),(12.21,-7.23),(12.21,-2.13),(12.89,-2.13),
        (12.89,.70),(14.02,.70),(14.02,3.53),(13.91,3.53),
        (13.91,7.57),(WEST,7.57)]
CORE = [(WEST+.12,-5.83),(.52,-5.83),(.52,-7.31),(7.94,-7.31),
        (7.94,-7.19),(8.53,-7.19),(8.53,-5.24),(10.32,-5.24),
        (10.32,-2.56),(12.18,-2.56),(12.18,-2.10),(12.40,-2.10),
        (12.40,1.31),(13.40,1.31),(13.40,3.24),(12.98,3.24),
        (12.98,7.22),(WEST+.12,7.22)]
# Along the street, then around the corner, including the mapped jog.
SCREENS = [(1,(1,7,1)),(6,(1,2,1,2))]
CORNER = [(8.50,-7.18),(12.16,-7.18),(12.16,-2.54)]
RECESS = [(8.50,-5.27),(10.35,-5.27),(10.35,-2.59),(12.16,-2.59)]


def strip(part, colour, a, b, depth, low, high):
    wall(part,colour,*outward(a,b,depth),low,high)


def divisions(part, colour, a, b, count, width, low, high):
    half = width / (2*dist(a,b))
    for i in range(1,count):
        wall(part,colour,mix(a,b,i/count-half),mix(a,b,i/count+half),low,high)


def entrance():
    base = Part(1,"Arrival terrace and shaded arcade")
    base.prism("Lintel",PLINTH,0,.34,"Floor")
    base.box("Soffit",-13.21,9.42,-5.03,7.35,.29,BASE-.18)
    base.box("Bone",-13.28,-9.48,-7.55,-4.78,.32,BASE-.18)
    base.box("Door",-9.48,9.38,-5.09,-5.02,.42,3.42)
    base.box("Lintel",9.40,12.14,-3.94,7.35,.32,BASE-.18)
    for x in (-8.81,-4.05,.72,5.49,8.29):
        base.box("Bone",x-.19,x+.19,-7.11,-6.51,.31,BASE-.17)
    base.box("Bone",11.71,12.16,-3.09,-2.55,.32,TOWER-.19)
    base.finish()

    entry = Part(1,"Inset vestibule and tall return grille")
    entry.box("Door",9.36,11.54,-5.80,-3.92,.34,BASE-.19)
    entry.box("Floor",8.52,11.68,-6.62,-5.04,.33,.42)
    entry.box("Lintel",8.47,11.73,-6.71,-5.05,2.95,3.12,"Floor")
    entry.box("Grille",12.11,12.27,-2.54,.43,.35,TOWER-.20)
    entry.finish()
    frames = Part(7,"Mid Bronze doors and arcade mullions")
    divisions(frames,"Bronze",(-9.46,-5.13),(9.34,-5.13),15,.081,.42,3.42)
    wall(frames,"Bronze",(-9.46,-5.14),(9.34,-5.14),2.58,2.66)
    for x in (9.40,10.45,11.50):
        frames.box("Sand",x-.04,x+.04,-5.87,-5.79,.41,2.96)
    frames.box("Sand",9.38,11.52,-5.90,-5.79,2.52,2.61)
    divisions(frames,"Silver",(12.30,-2.54),(12.30,.43),4,.064,.36,TOWER-.22)
    frames.finish()
    fine = Part(7,"Near Paired pulls and ventilation battens")
    for x in (10.30,10.60):
        fine.box("Silver",x-.024,x+.024,-5.94,-5.79,1.13,1.94)
    for i in range(13):
        z = .66+i*.431
        fine.box("Bronze",12.26,12.31,-2.53,.42,z,z+.038)
    wall(fine,"Grille",(-12.96,-7.58),(-9.84,-7.58),.67,3.02)
    for i in range(16):
        z = .73+i*.147
        wall(fine,"Sand",(-12.92,-7.62),(-9.89,-7.62),z,z+.037)
    fine.finish()


def wing():
    wing = Part(2,"Two-storey wing and continuous first-floor slab")
    wing.prism("Lintel",PLINTH,BASE-.21,BASE,"Floor")
    wing.box("Bone",-13.15,8.48,-6.95,7.32,BASE-.02,TOWER-.18)
    wing.box("Bone",8.46,12.12,-2.55,7.32,BASE-.03,TOWER-.18)
    wing.box("Storm",-12.96,8.08,-6.99,-6.946,BASE+.33,TOWER-.58)
    wing.box("Lintel",-13.14,8.18,-7.19,-6.94,BASE-.03,BASE+.41)
    wing.prism("Pale",WING,TOWER-.24,TOWER-.095,"Roof")
    wing.finish()
    ledge = Part(6,"Low wing cornice and roof kerb")
    for _,(a,b) in edges(WING):
        p,q = outward(a,b,-.17)
        ledge.prism("Pale",[a,b,q,p],TOWER-.107,TOWER,"Bone")
    ledge.finish()
    bay = Part(1,"Pale corner breast and wraparound clerestory")
    bay.box("Bone",8.38,11.91,-7.07,-2.51,BASE-.18,5.24)
    bay.box("Storm",8.39,11.87,-7.03,-2.52,5.24,TOWER-.17)
    bay.box("Bone",8.10,8.50,-7.13,-6.90,BASE-.04,TOWER-.17)
    bay.finish()
    detail = Part(7,"Mid Clerestory frames and wing fins")
    divisions(detail,"Bronze",(8.50,-7.06),(11.87,-7.06),3,.06,5.24,6.20)
    divisions(detail,"Bronze",(11.90,-7.04),(11.90,-2.55),4,.06,5.24,6.20)
    for i in range(17):
        x = -12.79+1.291*i
        detail.box("Sand",x-.068,x+.068,-7.13,-6.967,BASE+.375,TOWER-.201)
    for i in range(5):
        y = -5.98+i*2.68
        wall(detail,"Bays",(-13.18,y+1.83),(-13.18,y),BASE+.68,TOWER-.64)
    detail.finish()


def eave(part,z):
    underside = [(*p,z-.185) for p in DECK]
    part.face("Soffit",*reversed(underside))
    part.face("Floor",*[(x,y,z) for x,y in DECK])
    for _,(a,b) in edges(DECK):
        wall(part,"Lintel",a,b,z-.185,z)


def relief(field, keys, returns, a, b, n, z):
    """A continuous foot, raised T stems and hooked shoulders over ochre."""
    pitch = dist(a,b)/n
    for i in range(n):
        def point(x,h,d=.077):
            u = (i+.5+x/pitch)/n
            return (*mix(*outward(a,b,d),u),z+h)
        # Keep a clear gap between adjacent hooks even on the short returns.
        r = min(.391,pitch*.423)
        s = min(.151,pitch*.175)
        k = r-.111
        field.face("Pale",point(-s,.02),point(s,.02),point(s,.81),point(-s,.81))
        field.face("Pale",point(-r,.81),point(r,.81),point(r,.99),point(-r,.99))
        for x in (-r,k):
            keys.face("Pale",point(x,.71),point(x+.111,.71),point(x+.111,.81),point(x,.81))
        profile = [(-s,.02),(s,.02),(s,.81),(k,.81),(k,.71),(r,.71),
                   (r,.99),(-r,.99),(-r,.71),(-k,.71),(-k,.81),(-s,.81)]
        for _,(p,q) in edges(profile):
            returns.face("Bone",point(*p,0),point(*q,0),point(*q),point(*p))


def offset_path(path,depth):
    """Meet the straight runs of an orthogonal parapet at square mitres."""
    offsets = [outward(a,b,depth) for a,b in zip(path,path[1:])]
    result = [offsets[0][0]]
    for i,p in enumerate(path[1:-1]):
        result.append(tuple(a+b-c for a,b,c in zip(offsets[i][1],offsets[i+1][0],p)))
    return result+[offsets[-1][1]]


def screens():
    field = Part(4,"Ochre breasts and ivory stem rhythm")
    keys = Part(4,"Mid Interlocking stepped heads")
    returns = Part(4,"Near Relief reveals and projecting feet")
    glass = Part(2,"Window ribbons behind the two screens")
    frames = Part(7,"Mid Anodised window divisions")
    blinds = Part(7,"Near Partly lowered jalousies")
    for level in range(11):
        z = TOWER + STEP*level
        for start,counts in SCREENS:
            path = DECK[start:start+len(counts)+1]
            inner = offset_path(path,-.14)
            field.prism("Ochre",path+inner[::-1],z,z+1.115,"Clay")
            field.prism("Pale",offset_path(path,.046)+offset_path(path,-.01)[::-1],
                        z+.12,z+.27,"Bone")
            for a,b,n in zip(path,path[1:],counts):
                relief(field,keys,returns,a,b,n,z)
        # Close the last panel back to the service wall at the deep end.
        field.box("Ochre",12.97,13.88,3.39,3.53,z,z+1.115,"Clay")
        wall(keys,"Pale",(13.88,3.56),(13.0,3.56),z+.12,z+.27)
        for j,(a,b,n) in enumerate([((.52,-7.34),(7.94,-7.34),5),
                                     ((12.43,-2.10),(12.43,1.28),3),
                                     ((12.43,1.28),(13.43,1.28),1),
                                     ((13.43,1.28),(13.43,3.24),2)]):
            top = z+STEP-.19
            wall(glass,("Bays","Storm","Pearl")[(j+level//2)%3],a,b,z+.83,top)
            divisions(frames,"Silver",*outward(a,b,.034),n,.046,z+.86,top)
            strip(frames,"Bronze",a,b,.03,z+1.10,z+1.17)
            if j != 2 and (level+2*j)%4 in (0,1):
                for h in range(8):
                    t = top-.11-h*.125
                    strip(blinds,"Grille",a,mix(a,b,1/n),.022,t,t+.046)
    for part in (field,keys,returns,glass,frames,blinds):
        part.finish()


def planting(pots, leaves, z, level):
    # Stagger individual clusters in height, spacing and depth.
    for side,(a,b) in enumerate(zip(CORNER,CORNER[1:])):
        for j in range(5+side):
            t = (j+.5)/(5+side)
            x,y = mix(*outward(a,b,-.27),t)
            pots.box("Clay",x-.19,x+.19,y-.18,y+.18,z+.19,z+.49,"Grille")
            for k in range(3):
                u = t+(k-1)*.039
                v = -.31+.09*((j+2*k)%3)
                x,y = mix(*outward(a,b,v),u)
                h = z+.67+.085*((j+3*k+level)%5)
                r = .19+.032*((j+k)%3)
                tip = (x+.04,y-.06,h+.12+.05*k)
                foot = (x,y,z+.39)
                crown = [(x-r,y,h-.07),(x,y-r,h),(x+r,y,h-.05),(x,y+r,h)]
                for i,(p,q) in edges(crown):
                    leaves.face("Leaf" if (i+k)%3 else "Vine",p,q,tip)
                    leaves.face("Vine",q,p,foot)


def hanging_plants(leaves,z):
    # A narrow rack above the open gallery carries the trailing plants.
    rack = offset_path(CORNER,.17)
    leaves.prism("Bronze",rack+offset_path(CORNER,-.01)[::-1],z+.065,z+.125,"Vine")
    for side,(a,b) in enumerate(zip(CORNER,CORNER[1:])):
        count = 14+side*3
        for i in range(count):
            if (i+side)%7 == 2:
                continue
            t = (i+.5)/count
            root = mix(*outward(a,b,.12),t)
            drop = .15+.058*((3*i+side)%6)
            for k in range(3):
                u = t + (k-1)*.019
                x,y = mix(*outward(a,b,.16+.025*((k+i)%4)),u)
                h = z-drop*(.3+.35*k)
                r = .08+.029*((k+2*i)%4)
                crown = [(x-r,y,h),(x,y-r,h+.05),(x+r,y,h-.03),(x,y+r,h+.02)]
                for j,(p,q) in edges(crown):
                    leaves.face("Vine",q,p,(x+.04,y-.04,h-.08-.048*(i%3)))
                    leaves.face("Leaf" if (i+j+k)%3 else "Vine",p,q,(*root,z+.11))


def galleries():
    solid = Part(5,"Solid corner fronts and planted gallery curbs")
    rails = Part(5,"Mid Open gallery rails")
    foliage = Part(5,"Mid Planted ledges")
    pots = Part(5,"Mid Planter troughs")
    vines = Part(5,"Near Trailing foliage below upper sill")
    glazing = Part(5,"Inset doors and dark corner glazing")
    frames = Part(5,"Mid Full-height corner seams")
    detail = Part(7,"Near Sliding lights and rail uprights")
    for level in range(11):
        z = TOWER+level*STEP
        ceiling = z+STEP-.185
        planted = level in (2,8)
        opened = level in (0,1,5,10)
        sill = z+(.21 if planted else .92)
        solid.prism("Bone",CORNER+[(12.01,-2.54),(12.01,-7.03),(8.50,-7.03)],
                    z,sill,"Pale")
        if planted:
            planting(pots,foliage,z,level)
        if level == 9:
            hanging_plants(vines,z)
            for a,b in zip(CORNER,CORNER[1:]):
                strip(detail,"Silver",a,b,.18,z+.20,z+.238)
                for i in range(6):
                    x,y = mix(*outward(a,b,.163),i/5)
                    detail.box("Silver",x-.017,x+.017,y-.017,y+.017,z+.084,z+.233)
        if opened or planted:
            for a,b in zip(RECESS,RECESS[1:]):
                wall(glazing,"Door",a,b,z+.04,ceiling)
                divisions(detail,"Bronze",*outward(a,b,.023),2,.064,z+.04,ceiling)
        # The lower planted ledge sits outside sliding glass. The high one
        # has an open mouth and a darker, deeper line of doors.
        if not opened and level != 8:
            inset = .58 if planted else .10
            corner = [(8.51,-7.18+inset),(12.16-inset,-7.18+inset),
                      (12.16-inset,-2.55)]
            low = z+.04 if planted else sill
            for side,(a,b) in enumerate(zip(corner,corner[1:])):
                n = 3+side
                for i in range(n):
                    finish = ("Storm","Door","Bays","Storm","Pearl")[(level+side+i)%5]
                    wall(glazing,finish,mix(a,b,i/n),mix(a,b,(i+1)/n),low,ceiling)
                divisions(frames,"Silver",*outward(a,b,.024),n,.056,low,ceiling)
                strip(detail,"Silver",a,b,.019,low,low+.054)
                strip(detail,"Bronze",a,b,.019,ceiling-.069,ceiling)
            x,y = corner[1]
            frames.box("Silver",x-.039,x+.039,y-.039,y+.039,low,ceiling)
        if planted or level==10:
            line = offset_path(CORNER,-.06)
            for h in ((.63,1.06) if planted else (1.08,)):
                rails.prism("Silver",line+offset_path(CORNER,-.104)[::-1],z+h,z+h+.046)
            for side,(p,q) in enumerate(zip(line,line[1:])):
                for i in range(5+side):
                    x,y = mix(*outward(p,q,-.022),i/5)
                    rails.box("Silver",x-.021,x+.021,y-.021,y+.021,sill,z+1.10)
    for part in (solid,rails,foliage,pots,vines,glazing,frames,detail):
        part.finish()


def apartments():
    shell = Part(2,"Thirteen-storey block with recessed corner doors")
    shell.prism("Bone",CORE,TOWER,ROOF-.185,"Roof")
    shell.box("Ochre",3.11,6.45,7.18,7.45,TOWER,ROOF-.185)
    shell.finish()
    bands = Part(3,"Continuous concrete eaves and exposed soffits")
    back = Part(2,"Mid Return windows and stair strip")
    trim = Part(7,"Near Rear sashes and sill courses")
    vents = Part(7,"Near Window coolers on the return")
    for level in range(11):
        z = TOWER + STEP*level
        eave(bands,z)
        if level in (1,3,6):
            # A few box units occur just above the sill on the return.
            y = 2.26 if level == 1 else -.88
            x = 13.42 if level == 1 else 12.42
            vents.box("Silver",x,x+.49,y,y+.78,z+1.20,z+1.67)
            wall(vents,"Grille",(x+.50,y+.07),(x+.50,y+.71),z+1.24,z+1.62)
            for k in range(4):
                h = z+1.29+k*.082
                wall(vents,"Bronze",(x+.51,y+.07),(x+.51,y+.71),h,h+.021)
        for j in range(3):
            y = -4.45+3.97*j
            wall(back,"Pearl",(WEST+.06,y+2.31),(WEST+.06,y),z+.96,z+2.4)
        for x in (-.12,6.76,9.83):
            wall(back,"Bays",(x+2.4,7.26),(x,7.26),z+.92,z+2.43)
            wall(trim,"Silver",(x+1.23,7.29),(x+1.17,7.29),z+.92,z+2.43)
            wall(trim,"Lintel",(x+2.45,7.31),(x-.05,7.31),z+.85,z+.93)
        wall(back,"Storm",(5.93,7.48),(4.43,7.48),z+.59,z+2.49)
        wall(back,"Bays",(13.02,4.96),(13.02,6.88),z+.86,z+2.49)
        wall(back,"Door",(13.02,3.50),(13.02,4.48),z+1.82,z+2.36)
    for part in (bands,back,trim,vents):
        part.finish()


def roof():
    cap = Part(6,"Low roof line and lift enclosure")
    eave(cap,ROOF)
    cap.box("Bone",3.04,6.50,1.19,7.41,ROOF,41.6,"Pale")
    cap.box("Ochre",6.50,9.39,2.34,6.81,ROOF,41.11,"Floor")
    cap.finish()
    edge = Part(6,"Mid Roof coping and low screen")
    for i,(a,b) in edges(DECK):
        p,q = outward(a,b,-.13)
        edge.prism("Bone",[a,b,q,p],ROOF,ROOF+(.14 if i in (4,5) else .40),"Pale")
    edge.box("Grille",3.28,6.27,1.14,1.2,40.54,41.37)
    line = offset_path(CORNER,-.065)
    edge.prism("Bronze",line+offset_path(CORNER,-.116)[::-1],ROOF+.62,ROOF+.68)
    for side,(p,q) in enumerate(zip(line,line[1:])):
        for i in range(4+side):
            x,y = mix(*outward(p,q,-.024),i/4)
            edge.box("Bronze",x-.023,x+.023,y-.023,y+.023,ROOF+.12,ROOF+.64)
    edge.finish()
    vents = Part(6,"Near Louvres and flues")
    for i in range(6):
        h = 40.61+i*.131
        vents.box("Sand",3.30,6.25,1.09,1.16,h,h+.04)
    for x in (1.1,10.27):
        vents.box("Silver",x,x+.56,3.89,4.5,ROOF,40.88,"Grille")
    vents.finish()


def model():
    entrance()
    wing()
    apartments()
    screens()
    galleries()
    roof()


if __name__ == "__main__":
    build("atalaya",PALETTE,COLLECTIONS,model)
