"""Destiny Tower, Calidonia. .venv-blender/bin/python -B models/skyline/destiny.py

Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
w146688650 v5 tags 182 m and 52 levels including the ten-level podium.
The two v1 parts give the stepped shaft and the rest of the plinth.
Observation only: Destiny Panama Bay.JPG, 123Hollic, 2 Dec 2009, rotated
by Rotatebot, Commons grant 32662269, description 1139813720, CC BY-SA 3.0.
No image data used in the meshes. The bay rhythm, large open terrace,
pale fins and dark glazing inform the design. Exact opening counts, floor
allocation, offsets, finishes, entrance, hidden elevations and roof details
are interpretations. See destiny.sources.json for the separate credits.
"""
from math import dist
from sur import Part, ring, build, wall, outward, mix, edges

SITE = "destiny"
LOT = ring(SITE, 146688650)
TOWER = ring(SITE, 1571457439)
BASE = ring(SITE, 1571457440)
DECK, STEP, TOP = 35.8, 3.4, 182.
TRANSFER = DECK + 18*STEP + .76
BRIDGE = DECK + 21*STEP
EAVE = DECK + 42*STEP

COLLECTIONS = (
    "Ten storey podium", "Avenue colonnade", "Stepped apartment wings",
    "Bay galleries", "Inland returns", "Open sky terrace", "Roof screens",
)
PALETTE = {
    "Chalk": ("Paint", "f3f4ee"), "Porcelain": ("Paint", "e2e7e6"),
    "Shell": ("Paint", "d8d5c9"), "Blue shadow": ("Paint", "8498a3"),
    "Limestone": ("Concrete", "c3bfb3"), "Soffit": ("Concrete", "acb5be"),
    "Slate": ("Concrete", "495661"), "Deck": ("Concrete", "bec7c9"),
    "Shade": ("Concrete", "536372"), "Travertine": ("Concrete", "dccfbb"),
    "Ink": ("Glass", "203349"), "Atlantic": ("Glass", "304e68"),
    "Steel blue": ("Glass", "41617b"), "Harbour": ("Glass", "527990"),
    "Seaglass": ("Glass", "92b2bc"), "Haze": ("Glass", "adc7ca"),
    "Anodized": ("Metal", "c9d7da"), "Pewter": ("Metal", "748997"),
    "Bronze": ("Metal", "b48759"), "Graphite": ("Metal", "374652"),
}


def block(part, path, z, t, colors, cap="Deck", underside="Soffit"):
    """Closed CCW extrusion with independently finished ceiling and returns."""
    assert z < t and sum(a*d-b*c for _, ((a,b),(c,d)) in edges(path)) > 0
    if isinstance(colors, str):
        colors = [colors]*len(path)
    assert len(path) == len(colors)
    part.face(underside, *((x,y,z) for x,y in reversed(path)))
    part.face(cap, *((x,y,t) for x,y in path))
    for i,(p,q) in edges(path):
        wall(part,colors[i],p,q,z,t)


def strip(part, color, line, z, t, depth, a=0, b=1):
    p,q = outward(*line,depth)
    wall(part,color,mix(p,q,a),mix(p,q,b),z,t)


def bars(part, color, line, z, t, count, width=.075, depth=.06):
    half = width/(2*dist(*line))
    for i in range(1,count):
        strip(part,color,line,z,t,depth,i/count-half,i/count+half)


def frame(part, path, z, t, wide=.105):
    """Mitred glass along a right angle, with a visible metal cap."""
    a,b,c = path
    d,e = outward(a,b,-wide)
    f,g = outward(b,c,-wide)
    joint = (e[0]+f[0]-b[0],e[1]+f[1]-b[1])
    block(part,[a,b,c,g,joint,d],z-.04,t,"Seaglass","Anodized")


def end_panel(glass, trim, a, b, z, height):
    # Set each end into the adjacent pane so neither of the two exposed
    # planes at the joint is shared by both solids.
    p,q = outward(mix(a,b,.019),mix(a,b,.981),-.024)
    r,s = outward(p,q,-.094)
    block(glass,[p,q,s,r],z-.024,z+height,"Seaglass","Anodized")
    handrail(trim,[p,q],z,z+height)


def handrail(part, path, z, t):
    for a,b in zip(path,path[1:]):
        strip(part,"Anodized",(a,b),t-.063,t,.018)
        bars(part,"Porcelain",(a,b),z,t-.063,round(dist(a,b)/1.55),.048,.016)


# Preserve the small jog beside the café. Its shared edge runs from BASE[4]
# to BASE[5]. Keep even the coping behind that line.
COPING = [mix(p,(0,0),.003) for p in LOT]
WEST = max(BASE[3][0],BASE[6][0])+.25
EAST = min(BASE[0][0],BASE[1][0])-.26
BACK = min(BASE[1][1],BASE[2][1])-.27
STREET = TOWER[6][1]+.54
PODIUM = [(-11.36,STREET),(12.82,STREET),(12.82,-19.7),(EAST,-19.7),
          (EAST,BACK),(WEST,BACK),(WEST,BASE[6][1]+.24),(-11.36,BASE[6][1]+.24)]


def podium():
    base = Part(1,"Wrapped parking block and cantilevered cornice")
    block(base,PODIUM,6.48,34.48,["Ink","Atlantic","Shell","Shell",
                                  "Limestone","Shell","Porcelain","Atlantic"])
    block(base,COPING,34.14,34.87,"Porcelain","Deck","Porcelain")
    block(base,TIE,34.81,DECK,"Chalk","Deck","Soffit")
    # Bound the exposed ten-level roof on the inland side and beside the café.
    parapet = [(14.76,5.56),(14.76,26.34),(-14.96,26.34),(-14.96,-23.26),
               (-11.85,-23.26),(-11.85,-23.01),(-14.71,-23.01),
               (-14.71,26.09),(14.51,26.09),(14.51,5.56)]
    block(base,parapet,34.79,35.79,"Porcelain","Chalk")
    base.box("Blue shadow",-8.6,6.7,17.04,19.48,34.72,35.18,"Slate")
    base.box("Porcelain",-11.51,13.01,STREET-.18,STREET+.23,6.36,8.05)
    glass = Part(1,"Mid Podium corners and continuous mullions")
    detail = Part(1,"Near Window reveals and parking screens")
    side = Part(1,"Mid Side light wells and rear slots")
    for j in range(19):
        x = -8.38+.81*j
        detail.box("Anodized",x,x+.088,17.09,19.43,35.13,35.27)
    for j in (3,4,5):
        line = PODIUM[j],PODIUM[(j+1)%8]
        for i in range(1,8):
            z = 7.92+i*3.32
            strip(detail,"Limestone" if j!=4 else "Shell",line,z,z+.055,.022)
    for i in range(8):
        z = 7.92+3.32*i
        # Eight full-width dark lights over a tall, two-level entrance.
        base.box("Porcelain",-11.47,12.94,STREET-.14,STREET+.18,z+2.29,z+3.34)
        for j in (1,7):
            p,q = PODIUM[j],PODIUM[(j+1)%8]
            strip(glass,"Porcelain",(p,q),z+2.29,z+3.32,.05)
        for j,u,v in ((3,.26,.38),(3,.69,.79),(4,.11,.43),(4,.58,.9),
                      (5,.09,.21),(5,.4,.68)):
            line = PODIUM[j],PODIUM[(j+1)%8]
            cell = [mix(*line,k) for k in (u,v)]
            strip(side,"Atlantic",cell,z+.29,z+2.5,.036)
            strip(side,"Chalk",cell,z+.16,z+.29,.105)
            for h in (.67,1.12,1.57,2.02):
                strip(detail,"Pewter",cell,z+h,z+h+.089,.08)
            bars(detail,"Porcelain",cell,z+.29,z+2.5,round(dist(*cell)/2),.11,.12)
        for k in range(17):
            if (k*7+i*3)%11 < 4:
                strip(detail,"Atlantic",PODIUM[:2],z+.03,z+2.29,.029,k/17,(k+1)/17)
        strip(detail,"Anodized",PODIUM[:2],z+2.21,z+2.29,.056)
    for j in range(18):
        x = mix(*PODIUM[:2],j/17)[0]
        (base if j%2==0 or j==17 else glass).box("Anodized",x-.046,x+.046,STREET-.215,STREET+.03,7.98,34.28)
    for j in (1,7):
        line = PODIUM[j],PODIUM[(j+1)%8]
        bars(glass,"Anodized",line,7.92,34.14,round(dist(*line)/1.55),.092,.075)
    side.box("Blue shadow",EAST-.12,EAST+.18,-18.8,-15.52,4.9,26.32)
    side.box("Graphite",EAST-.08,EAST+.2,-18.77,-15.55,25.04,25.19)
    for part in (base,glass,detail,side):
        part.finish()


def entrance():
    hall = Part(2,"Double height portico and sheltered side arcade")
    doors = Part(2,"Mid Bronze canopy and recessed double doors")
    trim = Part(2,"Near Shopfront joinery and stone paving")
    hardware = Part(2,"Near Door pulls and slatted canopy lining")
    path = [(-11.3,-23.16),(-2.65,-23.16),(-2.65,-22.27),(2.65,-22.27),
            (2.65,-23.16),(11.58,-23.16),(11.58,-15.3),(12.5,-15.3),
            (12.5,5.82),(EAST-.06,5.82),(EAST-.06,BACK-.06),(WEST+.06,BACK-.06),
            (WEST+.06,-23.12),(-11.3,-23.12)]
    block(hall,path,0,6.62,["Atlantic","Slate","Ink","Slate","Steel blue",
                            "Ink","Slate","Slate","Slate","Shell","Limestone",
                            "Limestone","Shell","Shell"])
    floor = [(-11.63,-26.78),(14.9,-26.78),(14.9,6.1),(11.22,6.1),
             (11.22,-21.94),(-11.63,-21.94)]
    block(hall,floor,.008,.105,"Slate","Travertine")
    for x in (-10.92,-6.29,-2.84,2.84,7.51,12.18):
        hall.box("Chalk",x-.29,x+.29,-25.68,-24.83,.07,6.55)
        trim.box("Slate",x-.325,x+.325,-25.72,-24.79,.085,.48)
        strip(trim,"Bronze",[(x-.22,-25.68),(x+.22,-25.68)],5.91,6.06,.013)
    for y in (-18.96,-12.4,-5.85,.7,5.13):
        hall.box("Porcelain",13.54,14.31,y-.37,y+.37,.06,6.56)
    for i in (0,2,4,5):
        line = path[i:i+2]
        for z in (.21,3.08,4.93,6.22):
            strip(doors,"Anodized",line,z,z+.108,.056)
        for z in (1.08,1.17):
            strip(trim,"Haze",line,z,z+.028,.049)
        bars(doors,"Anodized",line,.106,6.48,4 if i==2 else 6,.086,.072)
    for s in (-1,1):
        x = s*1.324
        doors.box("Bronze",x-.08,x+.08,-22.56,-22.21,.09,3.44)
        x = s*.19
        hardware.box("Bronze",x-.032,x+.032,-22.53,-22.47,.66,2.06)
        for z in (.76,1.91):
            hardware.box("Bronze",x-.026,x+.026,-22.5,-22.24,z,z+.053)
    doors.box("Bronze",-1.425,1.425,-22.59,-22.19,3.26,3.47)
    doors.box("Graphite",-3.38,3.38,-26.69,-22.18,3.7,4.02)
    doors.box("Bronze",-3.46,3.46,-26.75,-22.22,3.94,4.106)
    for i in range(-12,13):
        x = i*.19
        hardware.box("Bronze",x-.044,x+.044,-26.54,-22.43,3.618,3.76)
    for x in (-1.79,1.79):
        for y in (-25.96,-23.42):
            hardware.box("Chalk",x-.09,x+.09,y-.23,y+.23,3.59,3.72)
    for i in range(-8,9):
        x = 1.32*i
        y = -22.3 if abs(i)<2 else -23.17
        trim.face("Limestone",(x-.012,-26.75,.11),(x+.012,-26.75,.11),
                  (x+.012,y,.11),(x-.012,y,.11))
    for i in range(3):
        y = -26.22+1.2*i
        trim.face("Limestone",(-11.6,y,.113),(11.56,y,.113),
                  (11.56,y+.024,.113),(-11.6,y+.024,.113))
    for y in (-11.7,-4.7):
        line = [(12.5,y),(12.5,y+5.8)]
        strip(doors,"Graphite",line,.12,4.57,.06)
        for j in range(18):
            strip(trim,"Pewter",line,.34+j*.225,.4+j*.225,.084)
    for part in (hall,doors,trim,hardware):
        part.finish()


# Balcony extremities follow the front and inland edges of w1571457439.
L = max(TOWER[i][0] for i in (4,5,6))+.115
F = TOWER[6][1]+.245
R = min(TOWER[7][0],TOWER[8][0])-.035
Y = min(TOWER[0][1],TOWER[8][1])-.115
B = TOWER[0][0]+.16
BREAK = TOWER[4][1]-.32
X1,X2 = L+7.39,L+15.51
FRONT = [(L,F),(R,F),(R,-15.38),(12.68,-15.38),
         (12.68,-24.34),(L,-24.34)]
RETURN = [(12.76,-13.24),(R-.08,-13.24),(R-.08,Y),(B,Y),(B,3.08),(12.76,3.08)]
# The middle landing at the two setbacks stays inside the mapped part.
TAIL = [(13.11,3.31),(B+.27,3.31),(B+.27,TOWER[1][1]-.32),
        (TOWER[2][0]+.34,TOWER[2][1]-.32),(TOWER[3][0]+.34,BREAK),(L+.31,BREAK)]
PLAN = [(L+.31,-24.59),(12.94,-24.59),(12.94,-14.48),(13.11,-14.48)]+TAIL
TERRACE = [PLAN[0],(X1+.24,-24.59),(X1+.24,-16.48),(12.94,-16.48)]+PLAN[2:]
# The broad slab closes the ceiling of the void and ties the two wings together.
TIE = [(L-.04,F-.111),(R+.05,F-.111),(R+.05,-15.09),(13.66,-15.09),
       (13.66,-13.42),(R,-13.42),(R,Y+.04),(B-.06,Y+.04),
       (B-.06,TOWER[1][1]-.18),(TOWER[2][0]+.18,TOWER[2][1]-.18),
       (TOWER[3][0]+.18,BREAK+.12),(L-.04,BREAK+.12)]


def apartments():
    body = Part(3,"Lower and upper glazed wings")
    pocket = Part(6,"Recessed glass screen and west apartments")
    # Stop both main solids inside their transfer plates. No continuous
    # curtain wall passes through the open terrace.
    colors = ["Atlantic","Ink","Porcelain","Atlantic","Steel blue",
              "Porcelain","Steel blue","Porcelain","Atlantic","Steel blue"]
    block(body,PLAN,DECK-.16,TRANSFER-.98,colors)
    block(pocket,TERRACE,TRANSFER-.17,BRIDGE-.19,
          ["Atlantic","Shade","Ink"]+colors[1:])
    block(body,PLAN,BRIDGE-.12,EAVE+.1,colors)
    body.finish()
    pocket.finish()

    fins = Part(3,"Pale bay divisions and split flank spine")
    for x,end in ((X1,EAVE+.45),(X2,TRANSFER-1.56)):
        fins.box("Chalk",x-.31,x+.31,F-.149,-24.44,DECK-.21,end)
    fins.box("Chalk",X2-.31,X2+.31,F-.149,-24.44,BRIDGE-.38,EAVE+.45)
    fins.box("Porcelain",13.01,13.83,-14.83,-13.71,DECK-.12,EAVE+.36)
    fins.box("Chalk",13.,14.95,-3.85,-3.35,DECK-.19,EAVE+.2)
    fins.finish()

    reveal = Part(3,"Mid Recesses on the inland steps")
    grid = Part(3,"Near Casements along the stepped walls")
    sliders = Part(3,"Mid Balcony doors and outer piers")
    detail = Part(3,"Near Sliding door stiles and heads")
    # The stepped inland face has alternating broad windows and stair lights.
    for j in (5,6,7,8,9):
        line = PLAN[j],PLAN[(j+1)%len(PLAN)]
        n = round(dist(*line)/1.52)
        bars(grid,"Anodized",line,DECK,EAVE,n,.084,.087)
        for k in range(42):
            z = DECK+k*STEP
            if j in (5,7):
                strip(reveal,"Atlantic",line,z+.78,z+2.76,.035,.23,.76)
                strip(grid,"Chalk",line,z+.65,z+.78,.098,.21,.78)
            else:
                strip(reveal,"Porcelain",line,z,z+.84,.054)
                strip(reveal,"Porcelain",line,z+2.94,z+STEP,.054)
        for a,b in ((0,.075),(.925,1)):
            strip(reveal,"Chalk",line,DECK,EAVE,.11,a,b)
    for j,n in ((0,16),(1,6),(3,10),(4,8)):
        for z,t in ((DECK,TRANSFER-1.84),(BRIDGE,EAVE)) if j<2 else ((DECK,EAVE),):
            line = PLAN[j:j+2]
            for i in range(n):
                color = ("Steel blue","Atlantic","Ink","Steel blue","Harbour")[i%5]
                strip(sliders,color,line,z,t,.026,i/n,(i+1)/n)
            bars(sliders,"Porcelain",line,z,t,n,.128,.068)
            bars(detail,"Anodized",line,z,t,n*2,.048,.088)
    for k in range(42):
        z = DECK+k*STEP
        for j in (0,1,3,4):
            if 18<=k<21 and j<2:
                continue
            strip(detail,"Graphite",PLAN[j:j+2],z+2.81,z+2.99,.044)
    for part in (reveal,grid,sliders,detail):
        part.finish()


def galleries():
    # Each tier keeps full plates, slab soffits and folded glass. The notch
    # between the long return and the inland terraces remains open.
    for side in (False,True):
        col,label = (5,"Inland") if side else (4,"Bay")
        path = RETURN if side else FRONT
        rail = ([(R-.19,-13.12),(R-.19,Y-.11),(B+.13,Y-.11)] if side else
                [(L+.12,F+.11),(R-.11,F+.11),(R-.11,-15.5)])
        for first,last,zone in ((0,18,"lower"),(18,21,"terrace"),(21,42,"upper")):
            if first==18 and not side:
                continue
            name = f"{label} {zone}"
            slabs = Part(col,name+" cantilevers")
            glass = Part(col,name+" wind screens")
            ends = Part(col,"Mid "+name+" end returns")
            trim = Part(col,"Near "+name+" rail caps and joints")
            for k in range(first,last):
                z = TRANSFER if k==18 else DECK+k*STEP
                if k not in (0,18,21):
                    block(slabs,path,z-.38,z,"Chalk")
                frame(glass,rail,z,z+1.01)
                handrail(trim,rail,z,z+1.01)
                if side:
                    returns = [((12.98,-13.12),rail[0]),(rail[2],(B+.13,3.19))]
                else:
                    returns = [((L+.12,-24.46),rail[0]),(rail[2],(12.81,-15.5))]
                for a,b in returns:
                    end_panel(ends,trim,a,b,z,.998)
            for part in (slabs,glass,ends,trim):
                part.finish()


def sky_terrace():
    beam = Part(6,"Continuous transfer girder and gallery ceiling")
    columns = Part(6,"Twin freestanding piers and deep eastern reveal")
    screen = Part(6,"Terrace balustrade and west gallery stack")
    fine = Part(6,"Mid Loggia ceiling ribs and window divisions")
    trim = Part(6,"Near Terrace glass joints and soffit reveals")
    block(beam,TIE,TRANSFER-1.98,TRANSFER,"Chalk","Deck","Soffit")
    block(beam,TIE,BRIDGE-.49,BRIDGE,"Porcelain","Deck","Soffit")
    for x in (5.21,13.57):
        columns.box("Chalk",x-.49,x+.49,F+.63,F+2.03,TRANSFER-.11,BRIDGE-.22)
    columns.box("Porcelain",12.78,14.23,-17.69,-16.06,TRANSFER-.14,BRIDGE-.15)
    columns.box("Chalk",13.46,14.14,F+1.61,-16.87,TRANSFER+2.91,TRANSFER+3.38)
    columns.box("Porcelain",13.26,14.3,-17.23,-14.53,TRANSFER-.13,TRANSFER+3.29)
    rail = [(L+.14,F+.16),(R-.134,F+.16),(R-.134,-15.62)]
    frame(screen,rail,TRANSFER,TRANSFER+1.08)
    handrail(trim,rail,TRANSFER,TRANSFER+1.08)
    for a,b in (((L+.14,-24.46),rail[0]),(rail[2],(14.15,-15.62))):
        end_panel(screen,trim,a,b,TRANSFER,1.06)
    for k in (19,20):
        z = DECK+k*STEP
        screen.box("Chalk",L,X1+.16,F,-24.39,z-.38,z,"Deck")
        rail = [(L+.12,-24.49),(L+.12,F+.11),(X1,F+.11)]
        frame(screen,rail,z,z+1.01)
        handrail(trim,rail,z,z+1.01)
    bars(fine,"Anodized",TERRACE[:2],TRANSFER,BRIDGE-.49,5)
    bars(fine,"Pewter",TERRACE[2:4],TRANSFER,BRIDGE-.49,10,.15,.09)
    for z in (TRANSFER+3.03,TRANSFER+6.05):
        strip(fine,"Blue shadow",TERRACE[2:4],z,z+.22,.13)
        strip(fine,"Slate",TERRACE[1:3],z,z+.28,.042)
    for x in (5.21,13.57):
        fine.box("Porcelain",x-.55,x+.55,F+.42,-16.29,BRIDGE-.84,BRIDGE-.32)
    for i in range(8):
        x = -.99+1.94*i
        trim.box("Blue shadow",x-.043,x+.043,F+.33,-16.36,BRIDGE-.535,BRIDGE-.45)
    strip(trim,"Anodized",TIE[:2],TRANSFER-1.84,TRANSFER-1.76,.018)
    for part in (beam,columns,screen,fine,trim):
        part.finish()


def roof():
    rim = Part(7,"Split cornice and thin skyline shield")
    grille = Part(7,"Mid Recessed rooftop screens")
    trim = Part(7,"Near Roof louvres and parapet caps")
    block(rim,TIE,EAVE,EAVE+1.31,"Chalk","Deck","Shade")
    # Light passes between the forward sun shield and the plant enclosure.
    rim.box("Slate",L+1.56,R-1.68,F+5.36,-17.13,EAVE+1.25,181.34)
    rim.box("Porcelain",L+1.37,R-1.49,F+5.21,-16.94,181.27,181.55,"Deck")
    rim.box("Porcelain",L+.21,R-.29,F+.75,F+2.94,181.66,TOP,"Shell")
    for x in (L+.58,X1,X2,R-.72):
        rim.box("Porcelain",x-.23,x+.23,F+.55,F+2.42,EAVE+1.22,181.93)
    grille.box("Pewter",1.08,11.68,-11.42,2.58,EAVE+1.24,180.99)
    grille.box("Porcelain",.87,11.89,-11.58,2.73,180.9,181.19)
    outer = [(R-.21,-13.12),(R-.21,Y-.17),(B+.15,Y-.17),(B+.15,-1.7)]
    inner = [(R-.31,-13.12),(R-.31,Y-.27),(B+.25,Y-.27),(B+.25,-1.7)]
    block(grille,outer+inner[::-1],EAVE+1.28,180.74,"Haze","Anodized")
    handrail(trim,outer,EAVE+1.31,180.74)
    for i in range(6):
        z = 180.16+i*.23
        strip(trim,"Pewter",[(L+1.56,F+5.36),(R-1.68,F+5.36)],z,z+.061,.046)
    for i in range(4):
        z = 180.09+i*.2
        strip(trim,"Graphite",[(11.68,-11.42),(11.68,2.58)],z,z+.078,.039)
    for part in (rim,grille,trim):
        part.finish()


def model():
    podium()
    entrance()
    apartments()
    galleries()
    sky_terrace()
    roof()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
