"""Edificio Atalaya. OSM w352060993 v5 and two parts, © OpenStreetMap contributors (ODbL).

Estimated appearance from two 19 March 2017 views by Guillaume Baviere,
Wikimedia Commons revisions 1195159055 and 932743802 (CC BY-SA 2.0).
Position between Element and Rivage inferred. See atalaya.sources.json.
"""
from math import dist
from sur import Part, ring, build, wall, outward, mix, edges

COLLECTIONS = ("Set-in entrance", "Apartment block", "Wraparound galleries",
               "Balustrades", "Recessed windows", "Roof and screens", "Street trim")
PALETTE = {
    "Ochre": ("Paint","cc9667"), "Pale": ("Paint","f3e9d8"),
    "Terracotta": ("Paint","a85840"), "Bone": ("Paint","f0d6bb"),
    "Lintel": ("Concrete","d6bd9e"), "Soffit": ("Concrete","998571"),
    "Roof": ("Concrete","aaa79f"), "Floor": ("Concrete","dcd1bf"),
    "Bays": ("Glass","405b66"), "Door": ("Glass","224551"),
    "Storm": ("Glass","385062"), "Pearl": ("Glass","61818b"),
    "Bronze": ("Metal","674d45"), "Sand": ("Metal","c6af8d"),
    "Grille": ("Metal","405255"), "Silver": ("Metal","cdc5b3")
}
LOT = ring("atalaya",352060993)
# Inset the two vertices of the concave rear notch toward the interior.
# A uniform scale alone drifts across that return.
PLINTH = [(x*.974,.65 if .3<y<.7 else y*.973) for x,y in LOT]
WING = [(-7+(x+7)*.966,y*.956) for x,y in ring("atalaya",1583834307)]
# Inset the upper block beyond the two-storey roof terrace. The mapped
# party line is slightly angled in plan, between X -0.94 and -0.79.
DIVIDE = max(x for x,y in ring("atalaya",1583834306) if x<0)
WEST = DIVIDE+.22
# The broad recessed front galleries turn along the exposed northeast return.
DECK = [(WEST,-7.75),(11.43,-7.75),(12.64,-6.54),(12.64,1.0),
        (13.84,1.0),(13.84,7.56),(WEST,7.56)]
CORE = [(WEST+.1,-5.98),(10.07,-5.98),(10.99,-5.06),(10.99,1.62),
        (13.37,1.62),(13.37,7.27),(WEST+.1,7.27)]
BASE, STEP = 3.75, 3.05
TOWER = 6.4
ROOF = TOWER+11*STEP


def entrance():
    base = Part(1,"Arrival terrace and entrance")
    base.prism("Lintel",PLINTH,0,.34,"Floor")
    base.box("Soffit",-13.21,12.12,-5.03,7.35,.29,BASE-.18)
    base.box("Bone",-13.28,-9.48,-7.55,-4.78,.32,BASE-.18)
    base.box("Door",-9.48,10.48,-5.09,-5.02,.42,3.42)
    base.finish()
    piers = Part(1,"Arcade piers and fascia")
    for x in (-8.81,-4.05,.72,5.49,10.26):
        piers.box("Pale",x-.19,x+.19,-7.11,-6.51,.31,BASE-.17)
    piers.box("Terracotta",-4.55,1.27,-7.91,-5.02,2.97,3.21,"Roof")
    piers.box("Bone",-4.65,1.37,-7.945,-5.00,3.19,3.31,"Floor")
    piers.finish()
    frames = Part(7,"Mid Lobby mullions and door recess")
    for i in range(17):
        x = -9.24+i*1.223
        frames.box("Bronze",x-.043,x+.043,-5.18,-5.08,.35,3.47)
    frames.box("Bronze",-9.45,10.48,-5.22,-5.08,2.58,2.65)
    frames.box("Floor",-4.25,.89,-7.68,-5.27,.334,.42)
    frames.box("Door",-3.21,-.12,-5.25,-5.16,.405,2.58)
    frames.finish()
    fine = Part(7,"Near Door pulls and parking ventilation")
    for x in (-3.15,-1.65,-.18):
        fine.box("Sand",x-.044,x+.044,-5.28,-5.24,.415,2.58)
    for x in (-1.82,-1.48):
        fine.box("Silver",x-.024,x+.024,-5.365,-5.242,1.13,1.94)
    fine.box("Grille",-12.96,-9.84,-7.58,-7.47,.67,3.02)
    for i in range(16):
        z = .73+i*.147
        fine.box("Sand",-12.92,-9.89,-7.652,-7.56,z,z+.037)
    fine.finish()


def wing():
    wing = Part(2,"Two-storey wing and continuous first-floor slab")
    wing.prism("Lintel",PLINTH,BASE-.21,BASE,"Floor")
    wing.box("Bone",-13.15,12.5,-6.95,7.32,BASE-.02,TOWER-.18)
    wing.box("Storm",-12.96,12.28,-6.99,-6.946,BASE+.33,TOWER-.58)
    wing.box("Ochre",-13.14,12.43,-7.51,-6.94,BASE-.03,BASE+.41)
    wing.prism("Pale",WING,TOWER-.24,TOWER-.095,"Roof")
    wing.finish()
    ledge = Part(6,"Low wing cornice and roof kerb")
    for _,(a,b) in edges(WING):
        p,q = outward(a,b,-.17)
        ledge.prism("Pale",[a,b,q,p],TOWER-.107,TOWER,"Bone")
    ledge.finish()
    detail = Part(7,"Mid Vertical fins on the lower gallery")
    for i in range(20):
        x = -12.79+1.305*i
        detail.box("Sand",x-.068,x+.068,-7.19,-6.967,BASE+.375,TOWER-.201)
    for i in range(5):
        y = -5.98+i*2.68
        wall(detail,"Bays",(-13.18,y+1.83),(-13.18,y),BASE+.68,TOWER-.64)
    detail.finish()


def apartments():
    shell = Part(2,"Thirteen-storey residential shell")
    shell.prism("Bone",CORE,TOWER-.21,ROOF,"Roof")
    shell.box("Ochre",3.11,6.45,7.2,7.65,TOWER-.15,ROOF+.04)
    shell.finish()
    bands = Part(3,"Continuous gallery slabs")
    parapets = Part(4,"Wraparound ochre parapets")
    rails = Part(4,"Mid Bronze handrails and corner reveals")
    windows = Part(5,"Recessed balcony glazing")
    back = Part(5,"Mid Return windows and service strips")
    trim = Part(5,"Near Sliding doors and transoms")
    partitions = Part(2,"Mid Gallery partitions")
    for level in range(11):
        z = TOWER + STEP*level
        bands.prism("Soffit",DECK,z-.205,z,"Floor")
        for i,(a,b) in edges(DECK):
            if i>2:
                continue
            # Continuous low walls turn the corner. Mitred lips cast shade.
            dx,dy = outward(a,b,-.146)
            parapets.prism("Ochre",[a,b,dy,dx],z-.04,z+.79,"Bone")
            u,v = outward(a,b,.019)
            wall(rails,"Terracotta",u,v,z-.193,z-.101)
            rails.prism("Bronze",[a,b,dy,dx],z+.94,z+1.0,"Sand")
            count = max(1,round(dist(a,b)/2.75))
            for j in range(count):
                x,y = mix(a,b,(j+.5)/count)
                rails.box("Bronze",x-.027,x+.027,y-.027,y+.027,z+.765,z+.963)
        for j in range(3):
            x = -.26+j*3.46
            wall(windows,("Bays","Storm","Pearl")[(j+level//3)%3],
                 (x,-6.01),(x+3.17,-6.01),z+.09,z+2.57)
            for v in (0,1.028,2.09,3.128):
                wall(trim,"Sand",(x+v,-6.05),(x+v+.042,-6.05),z+.09,z+2.57)
            wall(trim,"Bronze",(x,-6.046),(x+3.19,-6.046),z+2.13,z+2.195)
        for x in (3.07,6.52):
            partitions.box("Lintel",x-.068,x+.068,-7.41,-5.93,z-.03,z+STEP-.183)
        wall(windows,"Storm",(11.03,-4.63),(11.03,1.21),z+.12,z+2.56)
        for j in range(3):
            y=-4.45+3.97*j
            wall(back,"Pearl",(WEST+.06,y+2.31),(WEST+.06,y),z+.96,z+2.4)
        for x in (-.12,6.76,9.83):
            wall(back,"Bays",(x+2.4,7.32),(x,7.32),z+.92,z+2.43)
        wall(back,"Storm",(5.93,7.675),(4.43,7.675),z+.59,z+2.49)
        wall(back,"Bays",(13.408,2.13),(13.408,6.88),z+.86,z+2.49)
    for part in (bands,parapets,rails,windows,back,trim,partitions):
        part.finish()


def roof():
    cap = Part(6,"Low roof line and lift enclosure")
    cap.prism("Lintel",DECK,ROOF-.22,ROOF+.072,"Roof")
    cap.box("Bone",3.04,6.50,1.19,7.41,ROOF+.04,41.6,"Pale")
    cap.box("Ochre",6.48,9.39,2.34,6.81,ROOF+.06,41.11,"Floor")
    cap.finish()
    edge = Part(6,"Mid Roof coping and low screen")
    for _,(a,b) in edges(DECK):
        p,q = outward(a,b,-.13)
        edge.prism("Bone",[a,b,q,p],ROOF+.062,ROOF+.49,"Pale")
    edge.box("Grille",3.28,6.27,1.14,1.2,40.54,41.37)
    edge.finish()
    vents = Part(6,"Near Louvres and flues")
    for i in range(6):
        h = 40.61+i*.131
        vents.box("Sand",3.30,6.25,1.09,1.16,h,h+.04)
    for x in (1.1,10.27):
        vents.box("Silver",x,x+.56,3.89,4.5,ROOF+.04,40.88,"Grille")
    vents.finish()


def model():
    entrance()
    wing()
    apartments()
    roof()


if __name__ == "__main__":
    build("atalaya",PALETTE,COLLECTIONS,model)
