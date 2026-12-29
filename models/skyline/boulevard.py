"""Café Boulevard Balboa | .venv-blender/bin/python -B models/skyline/boulevard.py

Plan and single level: w384068185 v2, © OpenStreetMap contributors,
ODbL 1.0, Geofabrik Panama 2026-12-26. No mapped building parts.
Context only: 123Hollic, Destiny Panama Bay.JPG, 2009-12-02, CC BY-SA 3.0,
Commons grant 32662269, Rotatebot rotation, description 1139813720.
The low shaded frontage and warm band may belong to this restaurant.
Identification, 3.2 m height, roof form, storefront and fittings are estimates.
Original geometry, no photographic content. See boulevard.sources.json.
"""
from math import cos, dist, sin, tau
from sur import Part, ring, build, wall, outward, mix, edges

SITE = "boulevard"
LOT = ring(SITE, 384068185)
FLOOR, SOFFIT, TOP = .06, 2.56, 3.20
COLLECTIONS = (
    "Restaurant and sheltered walk", "Folded eaves and roof",
    "Avenue colonnade", "Dining room glazing", "Splayed entrance",
    "Waiting benches and planting", "Kitchen and service wing",
)
PALETTE = {
    "Lime": ("Paint", "f0e7cf"), "Butter": ("Paint", "ffdfa0"),
    "Chilli": ("Paint", "a44334"), "Rust": ("Paint", "78352b"),
    "Cedar": ("Paint", "b76c43"), "Bottle": ("Paint", "254747"),
    "Myrtle": ("Paint", "41654b"), "Frond": ("Paint", "789458"),
    "Terrazzo": ("Concrete", "d3c6ac"), "Granite": ("Concrete", "595958"),
    "Sand": ("Concrete", "c3b99f"), "Membrane": ("Concrete", "a5aaa6"),
    "Bay": ("Glass", "233e46"), "Lagoon": ("Glass", "2b4951"),
    "Fanlight": ("Glass", "43646a"), "Shade": ("Glass", "182e34"),
    "Bronze": ("Metal", "c39a5b"), "Pewter": ("Metal", "a7aaa2"),
    "Ink": ("Metal", "203338"),
}


def inset(depths):
    """Intersect parallel offsets, retaining both short SW edges and the elbow."""
    lines = [outward(a,b,-depths[i]) for i,(a,b) in edges(LOT)]
    result = []
    for i,(a,b) in enumerate(lines):
        (x,y),(u,v) = lines[i-1]
        m,n = u-x,v-y
        s,t = b[0]-a[0],b[1]-a[1]
        k = ((a[0]-x)*n-(a[1]-y)*m)/(m*t-n*s)
        result.append(mix(a,b,k))
    return result


HOUSE = inset((.07,.24,.24,.38,.40,1.98,.40))
RIDGE = inset((.42,.42,.42,.42,.94,2.40,.94))
WELL = inset((.61,.61,.61,.61,1.13,2.59,1.13))
X = (HOUSE[5][0]+HOUSE[6][0])/2
Y = HOUSE[5][1]
DOOR = Y+1.08
POST = LOT[5][1]+.51
BAYS = [-11.38,-8.24,-5.10,-1.96,1.96,5.10,8.24,11.38]


def front():
    # Both leaves and the two fixed lights go down to the threshold.
    points = [HOUSE[5]] + [(X+x,Y) for x in BAYS[:4]]
    points += [(X+x,DOOR) for x in (-1.22,-.92,0,.92,1.22)]
    points += [(X+x,Y) for x in BAYS[4:]] + [HOUSE[6]]
    return points, ["Lime","Bay","Lagoon","Bay","Cedar","Bay","Shade",
                    "Shade","Bay","Cedar","Bay","Lagoon","Bay","Lime"]


def elevation(i,a,b):
    if i == 5:
        return front()
    # Side windows turn the corners, leaving solid walls at the kitchen.
    cuts = {
        3: ([.17,.75], ["Lime","Bay","Lime"]),
        4: ([.22,.45,.68,.91], ["Lime","Lagoon","Bay","Lagoon","Lime"]),
        6: ([.046,.16,.274,.388,.502,.66,.88],
            ["Lime","Lagoon","Bay","Lagoon","Bay","Lime","Sand","Lime"]),
    }
    fractions, finishes = cuts.get(i, ([],["Sand"]))
    return [a]+[mix(a,b,f) for f in fractions]+[b], finishes


def shell():
    # One continuous skin from the bottom through paving, walls and soffit
    # to the fascia and roof. No internal caps across the recessed entrance.
    body = Part(1,"Stepped dining hall | stone walk and deep reveals")
    body.face("Granite", *((x,y,0) for x,y in reversed(LOT)))
    for i,(a,b) in edges(HOUSE):
        p,q = LOT[i],LOT[(i+1)%len(LOT)]
        path, finishes = elevation(i,a,b)
        rim = [p]+[mix(p,q,dist(a,r)/dist(a,b)) for r in path[1:-1]]+[q]
        if i == 5:
            rim = [p]+[mix(p,q,(r[0]-p[0])/(q[0]-p[0])) for r in path[1:-1]]+[q]
        body.face("Granite",(*p,0),(*q,0),*((x,y,FLOOR) for x,y in reversed(rim)))
        body.face("Lime",*((x,y,SOFFIT) for x,y in rim),(*q,2.63),(*p,2.63))
        for j,color in enumerate(finishes):
            u,v = path[j:j+2]
            r,s = rim[j:j+2]
            door = i == 5 and 5 <= j <= 8
            stone = "Terrazzo" if door or j%2 else "Sand"
            body.face(stone,(*r,FLOOR),(*s,FLOOR),(*v,FLOOR),(*u,FLOOR))
            body.face("Lime",(*r,SOFFIT),(*u,SOFFIT),(*v,SOFFIT),(*s,SOFFIT))
            glass = PALETTE[color][0] == "Glass"
            wall(body,color if door else "Granite",u,v,FLOOR,.34)
            wall(body,color,u,v,.34,2.16)
            wall(body,"Fanlight" if glass else color,u,v,2.16,SOFFIT)
    body.finish()

    roof = Part(2,"Low hipped skirt | folded coping and inset roof")
    for i,(a,b) in edges(LOT):
        k = (i+1)%len(LOT)
        u,v = RIDGE[i],RIDGE[k]
        p,q = WELL[i],WELL[k]
        wall(roof,"Bottle",a,b,2.63,2.76)
        roof.face("Chilli" if i >= 3 else "Sand",
                  (*a,2.76),(*b,2.76),(*v,3.14),(*u,3.14))
        wall(roof,"Lime",u,v,3.14,TOP)
        roof.face("Terrazzo",(*u,TOP),(*v,TOP),(*q,TOP),(*p,TOP))
        wall(roof,"Granite",q,p,2.95,TOP)
    roof.face("Membrane",*((x,y,2.95) for x,y in WELL))
    roof.finish()


def folded_seams():
    ribs = Part(2,"Near Raised folds | terracotta apron")
    for i in (3,4,5,6):
        k = (i+1)%len(LOT)
        a,b = LOT[i],LOT[k]
        u,v = RIDGE[i],RIDGE[k]
        n = round(dist(a,b)/.66)
        for j in range(1,n):
            # Taper the folds along each hip. Embed both feet in the slope.
            def section(f):
                p,q = mix(a,u,f),mix(b,v,f)
                z = 2.76+.38*f
                w = .017/dist(p,q)
                return [(*mix(p,q,j/n+d),z+h) for d,h in
                        ((-w,-.008),(w,-.008),(0,.025))]
            low,high = section(.025),section(.986)
            ribs.face("Rust",*low)
            ribs.face("Rust",*reversed(high))
            for t,(r,s) in edges(low):
                ribs.face("Rust",s,r,high[t],high[(t+1)%3])
    ribs.finish()


def rail(part,color,line,z,h,depth=.065,start=0,end=1):
    """Solid trim with its back bedded into a wall."""
    a,b = line
    u,v = mix(a,b,start),mix(a,b,end)
    part.prism(color,outward(u,v,depth)+outward(u,v,-depth*.30)[::-1],z,h)


def colonnade():
    frame = Part(3,"Eight slender piers | wider pair at entrance")
    shoes = Part(3,"Mid Dark stone shoes and cream capitals")
    trim = Part(3,"Near Brass collars and recessed walk lights")
    for i,d in enumerate(BAYS):
        x = X+d
        w = .125 if i in (3,4) else .09
        frame.box("Lime",x-w,x+w,POST-.105,POST+.105,.035,2.59)
        shoes.box("Granite",x-w-.025,x+w+.025,POST-.13,POST+.13,.02,.31)
        shoes.box("Terrazzo",x-w-.05,x+w+.05,POST-.155,POST+.155,2.40,2.58)
        trim.box("Bronze",x-w-.016,x+w+.016,POST-.12,POST+.12,.30,.352)
        if i and i != 4:
            c = X+(d+BAYS[i-1])/2
            disk(trim,"Ink",c,Y-.78,.116,2.532,2.58)
            disk(trim,"Butter",c,Y-.78,.087,2.518,2.547)
    frame.finish()
    shoes.finish()
    trim.finish()


def windows():
    heads = Part(4,"Dining windows | continuous transom rails")
    stiles = Part(4,"Mid Enamel stiles and projecting sills")
    fine = Part(4,"Near Bronze glazing beads and chair rails")
    for i,(a,b) in edges(HOUSE):
        path, finishes = elevation(i,a,b)
        for start,end in {3:[(1,2)],4:[(1,4)],5:[(1,4),(10,13)],6:[(1,5)]}.get(i,[]):
            line = path[start],path[end]
            length = dist(*line)
            rail(heads,"Lime",line,2.115,2.205,.088)
            rail(stiles,"Terrazzo",line,.302,.385,.105)
            rail(fine,"Bronze",line,.919,.952,.073,.005,.995)
            panes = 2*(end-start)
            for j in range(panes+1):
                f = j/panes
                rail(stiles,"Bottle",line,.365,2.585,.056,
                     f-.035/length,f+.035/length)
                if j < panes:
                    m = (j+.5)/panes
                    rail(fine,"Pewter",line,2.19,2.57,.034,m-.018/length,m+.018/length)
    heads.finish()
    stiles.finish()
    fine.finish()


def disk(part,color,x,y,r,z,h,n=10):
    part.prism(color,[(x+r*cos(i*tau/n),y+r*sin(i*tau/n)) for i in range(n)],z,h)


def entrance():
    portal = Part(5,"Recessed double doors | bronze surround")
    detail = Part(5,"Mid Kick plates and ribbed cedar cheeks")
    pulls = Part(5,"Near Door pulls and suspended opal shades")
    for d in (-1.22,-.92,0,.92,1.22):
        w = .067 if abs(d) > 1 else .028
        portal.box("Bronze",X+d-w,X+d+w,DOOR-.074,DOOR+.044,.04,2.58)
    portal.box("Bronze",X-1.25,X+1.25,DOOR-.094,DOOR+.03,2.12,2.20)
    detail.box("Granite",X-1.035,X+1.035,DOOR-1.04,DOOR-.10,.031,.073)
    path,_ = front()
    for j in (4,9):
        line = path[j:j+2]
        for t in range(1,10):
            rail(detail,"Rust",line,.313,2.58,.033,t/10-.013,t/10+.013)
    for sign in (-1,1):
        x = X+sign*.46
        detail.box("Bronze",x-.44,x+.44,DOOR-.045,DOOR+.06,.048,.226)
        x = X+sign*.128
        for z in (.84,1.39):
            pulls.box("Ink",x-.022,x+.022,DOOR-.127,DOOR+.016,z-.021,z+.021)
        disk(pulls,"Bronze",x,DOOR-.122,.019,.78,1.45,8)
        x = X+sign*1.32
        disk(pulls,"Ink",x,Y-.36,.019,2.32,2.575,6)
        disk(pulls,"Bronze",x,Y-.36,.15,2.29,2.35,12)
        disk(pulls,"Butter",x,Y-.36,.112,2.19,2.307,12)
    portal.finish()
    detail.finish()
    pulls.finish()


def seating():
    base = Part(6,"Mid Waiting seats | stone legs and timber aprons")
    boards = Part(6,"Near Slatted seats and curved planter rims")
    leaves = Part(6,"Near Folded leaves | two sheltered pots")
    y = Y-.41
    for sign in (-1,1):
        x = X+sign*6.67
        for foot in (x-.81,x+.81):
            base.box("Sand",foot-.085,foot+.085,y-.181,y+.181,.038,.47)
        base.box("Rust",x-1.06,x+1.06,y-.218,y+.218,.415,.488)
        for i in range(5):
            r = y-.225+.092*i
            boards.box("Cedar",x-1.08,x+1.08,r,r+.081,.472,.515)
        for foot in (x-.82,x+.82):
            boards.box("Ink",foot-.027,foot+.027,y+.189,y+.235,.449,.889)
        for z in (.649,.78):
            boards.box("Cedar",x-1.055,x+1.055,y+.148,y+.208,z,z+.107)

        x = X+sign*2.56
        disk(boards,"Chilli",x,y,.228,.042,.439,12)
        disk(boards,"Rust",x,y,.256,.386,.471,12)
        disk(boards,"Granite",x,y,.213,.457,.483,12)
        for i in range(11):
            a = i*2.4
            length = .17+.044*(i%5)
            z = 1.19-length
            def blade(r,w,h):
                return x+r*cos(a)-w*sin(a),y+r*sin(a)+w*cos(a),h
            root = blade(.06,0,.459)
            tip = blade(length,0,z+.04)
            centre = blade(length*.58,0,z)
            under = blade(length*.59,0,z-.043)
            outline = [root,blade(length*.6,-.066,z-.036),tip,
                       blade(length*.6,.066,z-.036)]
            for j,(p,q) in edges(outline):
                leaves.face("Frond" if i%3 else "Myrtle",p,q,centre)
                leaves.face("Myrtle",q,p,under)
    base.finish()
    boards.finish()
    leaves.finish()


def service():
    vents = Part(7,"Mid Side delivery door and low roof extractors")
    grilles = Part(7,"Near Kitchen louvres and rain hoods")
    a,b = HOUSE[6],HOUSE[0]
    door = mix(a,b,.741),mix(a,b,.804)
    rail(vents,"Bottle",door,.04,2.21,.047)
    rail(grilles,"Bronze",door,.93,1.03,.098,.79,.91)
    rail(grilles,"Pewter",door,2.189,2.265,.21,-.09,1.09)
    for line in ((HOUSE[1],HOUSE[2]),(HOUSE[2],HOUSE[3]),(a,b)):
        f,g = (.56,.64) if line[0] == a else (.22,.78)
        rail(vents,"Ink",line,1.35,2.23,.045,f,g)
        for j in range(7):
            z = 1.39+j*.116
            rail(grilles,"Pewter",line,z,z+.046,.089,f+.006,g-.006)
    for x,y in ((-12,3.76),(-9.82,3.76),(4.45,7.2)):
        vents.box("Granite",x-.84,x+.84,y-.55,y+.55,2.92,3.076)
        vents.box("Pewter",x-.89,x+.89,y-.60,y+.60,3.051,3.14)
        grilles.box("Ink",x-.69,x+.69,y-.413,y+.413,3.12,3.154)
        for j in range(8):
            u = x-.63+.18*j
            grilles.box("Pewter",u-.048,u+.048,y-.42,y+.42,3.133,3.182)
    vents.finish()
    grilles.finish()


def model():
    shell()
    folded_seams()
    colonnade()
    windows()
    entrance()
    seating()
    service()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
