"""P.H. La Ensenada. Mapped six-level plinth and bowed upper plan.
© OpenStreetMap contributors, ODbL. See ensenada.sources.json for
the open visual evidence and ensenada.md for estimated dimensions.
"""
from math import dist
from balboa import Part, build, edges, mix, outward, ring, wall

COLLECTIONS = ("Six-level base","Parking screens","Entrance and arcade",
               "Upper apartments","Bowed galleries","Casements","Penthouse")
PALETTE = {
    "Ivory": ("Paint","f2eee1"), "Chalk": ("Paint","f6f6f2"),
    "Sand": ("Paint","ddceb5"), "Cream": ("Concrete","ebe4d4"),
    "Limestone": ("Concrete","d3c5b3"), "Granite": ("Concrete","918c83"),
    "Soffit": ("Concrete","aea594"), "Roof": ("Concrete","9f9e93"),
    "Dark": ("Glass","2b434e"), "Pale": ("Glass","849fa8"),
    "Bay": ("Glass","52727f"), "Night": ("Glass","3b535c"),
    "Smoke": ("Glass","627980"), "Rail": ("Glass","788a8e"),
    "Frame": ("Metal","edefe6"), "Gray": ("Metal","939fa0"),
    "Duct": ("Metal","667175"), "Bronze": ("Metal","8c705c"),
    "Shade": ("Metal","425459"), "Hedge": ("Paint","597655")}
# Preserve mapped step, curvature and slight skew relative to the avenue.
BASE = [(x*.986,y*.983) for x,y in ring("ensenada",1573188752)]
TOWER = ring("ensenada",1573188754)
DECK = 19.2
PITCH = 3.02
CORNICE = DECK+24*PITCH

def stripe(part,color,p,q,d,b,t,u=0,v=1):
    wall(part,color,*outward(mix(p,q,u),mix(p,q,v),d),b,t)

def plinth():
    base = Part(1,"Recessed lobby and six storeys")
    base.prism("Night",[(x*.934,y*.852) for x,y in BASE],0,4.13,"Soffit")
    base.prism("Granite",BASE,4.03,4.36)
    base.prism("Cream",[(x*.987,y*.991) for x,y in BASE],4.28,DECK-.29)
    base.prism("Chalk",BASE,DECK-.3,DECK,"Roof")
    # Small setbacks leave space for the frame and reveals inside the lot.
    for x in (-13.38,-9.45,-5.59,5.59,9.45,13.38):
        base.box("Limestone",x-.31,x+.31,-11.27,-9.45,0,4.09)
    base.finish()
    front = Part(2,"Avenida Balboa parking reveals")
    mid = Part(2,"Mid Rails and vertical screen edges")
    grille = Part(2,"Near Horizontal louvre blades")
    panel = [(x*.987,y*.991) for x,y in BASE]
    for i,(p,q) in edges(panel):
        if dist(p,q)<2:
            continue
        n = round(dist(p,q)/5)
        for storey in range(5):
            z = 4.6+2.88*storey
            for j in range(n):
                a = mix(p,q,(j+.076)/n)
                b = mix(p,q,(j+.924)/n)
                if i==1 and j in (2,3):
                    stripe(front,"Sand",a,b,.02,z-.19,z+2.4)
                else:
                    stripe(front,"Shade",a,b,.021,z+.17,z+1.63)
                    stripe(mid,"Limestone",a,b,.043,z+.07,z+.19)
                    stripe(mid,"Soffit",a,b,.043,z+1.63,z+1.77)
                    for m in range(5):
                        h = z+.31+.26*m
                        stripe(grille,"Gray",a,b,.073,h,h+.085)
                    for m in (1/3,2/3):
                        stripe(grille,"Duct",a,b,.094,z+.18,z+1.63,m-.009,m+.009)
    front.finish()
    mid.finish()
    grille.finish()

def lobby():
    door = Part(3,"Stone entry and projecting canopy")
    door.box("Cream",-5.51,5.51,-11.3,-9.17,0,.145)
    door.box("Ivory",-5.36,5.36,-11.32,-9.06,3.5,3.84)
    door.box("Dark",-4.78,4.78,-10.23,-9.24,.12,3.53)
    for x in (-4.95,4.95):
        door.box("Ivory",x-.21,x+.21,-11,-9.1,.14,3.55)
    door.finish()
    vestibule = Part(3,"Mid Framed door and threshold")
    vestibule.box("Bay",-1.75,1.75,-10.49,-10.11,.143,3.07)
    vestibule.box("Bronze",-1.94,1.94,-10.54,-10,3,3.18)
    for x in (-1.85,1.85):
        vestibule.box("Bronze",x-.094,x+.094,-10.58,-10.1,.14,3.04)
    for x in (-12.77,10.15):
        vestibule.box("Cream",x,x+2.6,-11.28,-10.15,0,.58,"Granite")
        vestibule.box("Hedge",x+.12,x+2.48,-11.13,-10.31,.57,1.06)
    vestibule.finish()
    window = Part(3,"Near Threshold joints and door hardware")
    for x in (-4.35,-3.12,-2.02,2.02,3.12,4.35):
        window.box("Gray",x-.038,x+.038,-10.31,-10.18,.145,3.49)
    for x in (-1.63,-.811,0,.811,1.63):
        window.box("Frame",x-.028,x+.028,-10.55,-10.39,.145,3)
    for x in (-.14,.14):
        window.box("Bronze",x-.023,x+.023,-10.66,-10.48,.92,1.76)
    for x in (-8.1,-6.87,6.87,8.1):
        window.box("Gray",x-.054,x+.054,-10.05,-9.24,0,4.04)
    window.finish()


def apartments():
    shell = Part(4,"Fluted light masonry and recessed centre")
    inner = [((x*.972 if 2<=i<=6 else x),
              (y+1.17 if 2<=i<=6 else y)) for i,(x,y) in enumerate(TOWER)]
    shell.prism("Ivory",inner,DECK-.13,CORNICE,"Roof")
    shell.finish()
    rails = Part(5,"Twenty-four galleries")
    slab = Part(5,"Mid Gallery returns and caps")
    detail = Part(5,"Near Corner posts and track frames")
    windows = Part(6,"Thin paired side openings")
    reveals = Part(6,"Mid Recesses and lintels")
    casements = Part(6,"Near Mullions and split lights")
    for floor in range(24):
        z = DECK+floor*PITCH
        for i,(a,b) in edges(inner):
            if 2<=i<=5:
                # Connect the recessed doors to the outer curved slab.
                p,q = TOWER[i],TOWER[i+1]
                stripe(rails,"Dark" if i in (2,5) else "Night",a,b,.022,z+.19,z+PITCH-.01)
                wall(rails,"Chalk",p,q,z+.025,z+.31)
                wall(rails,"Rail",p,q,z+.31,z+1.08)
                slab.face("Soffit",(*q,z+.025),(*p,z+.025),(*a,z+.025),(*b,z+.025))
                slab.face("Limestone",(*p,z+.31),(*q,z+.31),(*b,z+.31),(*a,z+.31))
                wall(slab,"Frame",p,q,z+1.08,z+1.16)
                for j in range(3):
                    u,v = (j+.027)/3,(j+.959)/3
                    stripe(detail,"Pale" if (j+i+floor//5)%7==0 else "Bay",
                           a,b,.043,z+.37,z+PITCH-.17,u,v)
                    stripe(detail,"Frame",a,b,.064,z+.31,z+PITCH-.09,j/3,u)
                    stripe(detail,"Gray",p,q,.025,z+.31,z+1.09,j/3,(j+.049)/3)
            else:
                spans = {
                    0:[(.1,.3),(.61,.69),(.724,.798)],
                    1:[(.16,.86)], 6:[(.19,.85)],
                    7:[(.16,.285),(.58,.66),(.77,.905)],
                    8:[(.08,.21),(.236,.36),(.452,.499),(.625,.77),(.794,.91)]}[i]
                for j,(u,v) in enumerate(spans):
                    p,q = mix(a,b,u),mix(a,b,v)
                    bottom,top = z+.76,z+2.3
                    color = ("Smoke","Bay","Night")[(i+2*j+floor//9)%3]
                    stripe(windows,color,p,q,.035,bottom,top)
                    stripe(reveals,"Cream",p,q,.083,bottom-.12,bottom)
                    stripe(reveals,"Soffit",p,q,.077,top,top+.101)
                    for m in (0,.49,.975):
                        stripe(casements,"Frame",p,q,.063,bottom,top,m,m+.025)
                    stripe(casements,"Gray",p,q,.072,top-.38,top-.33)
    for part in (rails,slab,detail,windows,reveals,casements):
        part.finish()
    for i,j in ((2,-1),(6,1)):
        x,y = TOWER[i]
        ret = Part(4,"Corner cheek "+str(i))
        ret.box("Chalk",min(x-.13,x+.3*j),max(x+.13,x+.3*j),y-.08,y+1.73,DECK-.06,CORNICE+.083)
        ret.finish()

def roof():
    cap = Part(7,"Off-centre lift house and penthouse rim")
    cap.prism("Chalk",TOWER,CORNICE-.14,CORNICE+.21,"Roof")
    cap.box("Cream",-3.33,4.27,1.86,8.47,CORNICE+.16,96,"Chalk")
    cap.box("Limestone",-8.17,-3.27,3.2,8.2,CORNICE+.18,93.69,"Cream")
    cap.finish()
    parapet = Part(7,"Mid Coping and screened plant")
    for _,(p,q) in edges(TOWER):
        wall(parapet,"Cream",p,q,CORNICE+.21,CORNICE+.86)
        wall(parapet,"Chalk",p,q,CORNICE+.86,CORNICE+.96)
    parapet.box("Duct",-2.47,-.33,1.8,1.92,93.36,94.88)
    for i in range(6):
        h = 93.45+i*.234
        parapet.box("Gray",-2.47,-.33,1.68,1.87,h,h+.078)
    parapet.finish()

def model():
    plinth()
    lobby()
    apartments()
    roof()

if __name__ == "__main__":
    build("ensenada",PALETTE,COLLECTIONS,model)
