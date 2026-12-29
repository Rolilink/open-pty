"""P.H. Balboa Point, Calidonia. Build with .venv-blender/bin/python -B.

Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
Visual observations only, Wikimedia Commons: 123Hollic, Sky Residence.JPG
(CC BY-SA 4.0, adjacent facade at left), Dronepicr, Panama City financial
district.jpg (CC BY 3.0, street order and massing). See balboapoint.sources.json.
Heights estimated at 3.2 m per mapped level. Storey divisions, returns,
arcade, entrance, lift enclosure and rooftop detail are interpretations.
"""
from math import ceil, dist
from balboa import Part, ring, build, wall, outward, mix, edges

SITE = "balboapoint"
COLLECTIONS = ("Balboa arcade", "Showroom", "Office ribbons", "Bow window",
               "Three-storey return", "Coping and roof", "Street entrance")
PALETTE = {
    "Shell": ("Paint", "e5e5df"), "Chalk": ("Paint", "f6f3e8"),
    "Mulberry": ("Paint", "733744"), "Oxblood": ("Paint", "512836"),
    "Limestone": ("Concrete", "d1cfc4"), "Soffit": ("Concrete", "b0aea6"),
    "Deck": ("Concrete", "92928d"), "Granite": ("Concrete", "585b60"),
    "Ink": ("Metal", "1c323e"), "Pewter": ("Metal", "82979c"),
    "Silver": ("Metal", "c1caca"), "Brass": ("Metal", "bf9665"),
    "Marine": ("Glass", "235064"), "Lagoon": ("Glass", "3b7c91"),
    "Aqua": ("Glass", "5498a9"), "Reef": ("Glass", "468ba0"),
    "Sky": ("Glass", "66a6b4"), "Estuary": ("Glass", "316878"),
    "Midnight": ("Glass", "192e40"), "Slate": ("Glass", "2b4254"),
}

# Each course replaces the perimeter below it. Only exposed ledges get
# horizontal faces, including where the three mapped polygons coincide.
plot, core, wing = (ring(SITE, w) for w in (146643247, 1586513764, 1586513769))
assert plot[12] == core[1] and plot[2] == core[8]
assert plot[4:10] == wing[1:7] and core[11] == wing[0]


def offset(points, depths):
    """Intersect adjacent inset lines. Keep unshifted corners exact."""
    def cross(a, b):
        return a[0]*b[1] - a[1]*b[0]

    def vec(a, b):
        return b[0]-a[0], b[1]-a[1]

    lines = [outward(a, b, -depths.get(i, 0)) for i, (a, b) in edges(points)]
    result = []
    for i, p in enumerate(points):
        if not (i in depths or (i-1) % len(points) in depths):
            result.append(p)
            continue
        a, b = lines[i-1]
        c, d = lines[i]
        result.append(mix(a, b, cross(vec(a, c), vec(c, d))/cross(vec(a, b), vec(c, d))))
    return result


def plane(part, color, points, z, down=False):
    part.face(color, *((x, y, z) for x, y in (points[::-1] if down else points)))


def span(a, b, start, end):
    return mix(a, b, start), mix(a, b, end)


def trim(part, color, a, b, depth, low, high):
    wall(part, color, *outward(a, b, depth), low, high)


def rail(part, color, a, b, back, front, low, high, cap=None):
    c, d = outward(a, b, front)
    e, f = outward(a, b, back)
    part.prism(color, [c, d, f, e], low, high, cap)


def divisions(part, color, a, b, n, width, depth, low, high):
    half = width/(2*dist(a, b))
    for j in range(1, n):
        trim(part, color, *span(a, b, j/n-half, j/n+half), depth, low, high)


def coping(part, path, width, low, high):
    """One continuous parapet with its own inner reveal and inset deck."""
    inside = offset(path, dict.fromkeys(range(len(path)), width))
    for i, (a, b) in edges(path):
        c, d = inside[i], inside[(i+1) % len(path)]
        wall(part, "Shell", a, b, low, high)
        plane(part, "Chalk", [a, b, d, c], high)
        wall(part, "Soffit", d, c, low, high)
    plane(part, "Deck", inside, low)


# The northeast return abuts Sky Residences. Pull both shared wall
# segments in by 12 cm, carrying the reveal through all roof courses.
# Reserve 9 cm elsewhere for applied trim inside the parent perimeter.
plot = offset(plot, {i: .12 if i in (5, 6) else .09 for i in range(len(plot))})
wing[1:] = plot[4:10]
core[0:2] = plot[11:13]
core[8:11] = plot[2:5]
core[12:14] = plot[9:11]
front = [12, 13, 14, 15, 16, 0, 1]
street = offset(plot, dict.fromkeys([10, 11] + front, 1.85))
gallery = offset(plot, dict.fromkeys(front, .58))
bay = plot[12:] + plot[:3]


def storefront(part, path, indices, low, high, label, collection=2):
    grid = Part(collection, "Mid " + label + " | window frames")
    seals = Part(collection, "Near " + label + " | rebates and transoms")
    for i in indices:
        a, b = path[i], path[(i+1) % len(path)]
        n = 12 if i == 15 else ceil(dist(a, b)/1.55)
        wall(part, "Estuary" if i == 15 else "Marine", a, b, low, high)
        for j in range(n):
            u, v = span(a, b, j/n, (j+1)/n)
            tint = ("Lagoon", "Estuary", "Reef", "Lagoon")[j % 4] if i == 15 else "Estuary"
            trim(grid, tint, u, v, .016, low+.21, high-.68)
        divisions(grid, "Ink", a, b, n, .07, .038, low, high)
        divisions(seals, "Silver", a, b, n, .017, .055, low, high)
        for z in (low+.19, high-.69, high-.19):
            trim(seals, "Ink", a, b, .061, z, z+.045)
        trim(grid, "Granite", a, b, .03, low, low+.17)
    grid.finish()
    seals.finish()


def podium():
    base = Part(1, "Recessed ground floor and arcade ceiling")
    plane(base, "Granite", street, 0, down=True)
    for i in (2, 3, 5, 6, 7, 8, 9):
        wall(base, "Limestone", street[i], street[i+1], 0, 4.05)
    storefront(base, street, [10, 11] + front, 0, 4.05, "Arcade")
    plane(base, "Soffit", plot[10:] + plot[:3] + street[2::-1] + street[:9:-1],
          4.05, down=True)
    base.finish()

    frame = Part(2, "Stone lintels around the two-storey hall")
    for a, b in zip(bay, bay[1:]):
        wall(frame, "Limestone", a, b, 4.05, 4.88)
        wall(frame, "Shell", a, b, 8.04, 8.85)
    recess = bay + gallery[2::-1] + gallery[:11:-1]
    plane(frame, "Chalk", recess, 4.88)
    plane(frame, "Soffit", recess, 8.04, down=True)
    for i in (2, 12):
        a, b = plot[i], gallery[i]
        wall(frame, "Limestone", *((a, b) if i == 12 else (b, a)), 4.88, 8.04)
    storefront(frame, gallery, front, 4.88, 8.04, "Mezzanine")
    frame.finish()

    piers = Part(2, "Mulberry fins and limestone jambs")
    bands = Part(2, "Mid Stone joints and folded plum edges")
    joints = Part(2, "Near Pier tile courses and lintel drips")
    a, b = plot[15:17]
    for j in range(5):
        end = j in (0, 4)
        t = (.47/dist(a,b), .25, .5, .75, 1-.47/dist(a,b))[j]
        half = (.44 if end else .275)/dist(a,b)
        u, v = span(a, b, t-half, t+half)
        # Cross both lintels. The front is inside the mapped street line.
        rail(piers, "Chalk" if end else "Mulberry", u, v, -.77, .036, 0, 8.58)
        for low, high in ((.01, 4.05), (4.88, 8.04)):
            trim(bands, "Soffit" if end else "Oxblood", *span(u,v,.82,1), .048, low, high)
            for k in range(1, int((high-low)/.36)):
                z = low+k*.36
                trim(joints, "Limestone" if end else "Oxblood", u, v, .058, z, z+.015)
    for i in (13, 0):
        p, q = plot[i:i+2]
        rail(piers, "Mulberry", *span(p,q,.4,.59), -.81, -.14, 0, 8.47)
    for p, q in zip(bay, bay[1:]):
        for z in (4.08, 8.07):
            trim(joints, "Granite", p, q, .012, z, z+.028)
        divisions(bands, "Soffit", p, q, ceil(dist(p,q)/2.4), .024, .01, 8.14, 8.85)
    piers.finish()
    bands.finish()
    joints.finish()


def arcade():
    a, b = plot[10:12]
    posts = Part(1, "Southwest colonnade")
    arches = Part(1, "Mid Shallow segmental arcade heads")
    bases = Part(1, "Near Dressed plinths and spring courses")
    for i in range(5):
        t = .027+i*.2365
        u, v = span(a, b, t-.018, t+.018)
        rail(posts, "Limestone", u, v, -1.02, -.21, 0, 4.12)
        for z, h in ((.015, .42), (3.29, .135)):
            rail(bases, "Granite" if z < 1 else "Chalk", *span(a,b,t-.021,t+.021),
                 -1.08, -.15, z, z+h)
        if i == 4:
            break
        # Extrude a shallow arch across the opening, into the two posts.
        u, v = span(a, b, t+.016, t+.2205)
        profile = [(j/8, 3.36+.48*(1-(j/4-1)**2)) for j in range(9)] + [(1,4.09),(0,4.09)]
        sides = [[(*mix(p, q, f), z) for f, z in profile]
                 for p, q in (outward(u,v,-.29), outward(u,v,-.94))]
        outer, inner = sides
        arches.face("Shell", *outer)
        arches.face("Shell", *reversed(inner))
        for j, (p,q) in edges(outer):
            arches.face("Soffit", q, p, inner[j], inner[(j+1) % len(inner)])
    posts.finish()
    arches.finish()
    bases.finish()


def ribbon(parts, a, b, low, high, rows, width, left, right):
    """Wrap the short dark window bands around the corners of the shoulders."""
    shell, frames, caps = parts
    length = dist(a, b)
    u, v = span(a, b, left/length, 1-right/length)
    n = ceil(dist(u, v)/1.46)
    z = low
    for k, sill in enumerate(rows):
        head = sill+width
        wall(shell, "Shell", a, b, z, sill)
        if left:
            wall(shell, "Shell", a, u, sill, head)
        wall(shell, "Midnight", u, v, sill, head)
        if right:
            wall(shell, "Shell", v, b, sill, head)
        for j in range(n):
            if (j+2*k) % 5 in (1, 2):
                trim(frames, "Slate", *span(u,v,j/n,(j+1)/n), .014, sill, head)
        divisions(frames, "Pewter", u, v, n, .052, .032, sill, head)
        trim(frames, "Ink", u, v, .038, head-.093, head)
        trim(caps, "Silver", u, v, .044, sill, sill+.042)
        trim(caps, "Limestone", a, b, .023, sill-.125, sill-.045)
        divisions(caps, "Soffit", a, b, ceil(length/3), .021, .019, z+.07, sill-.125)
        z = head
    wall(shell, "Shell", a, b, z, high)


def offices():
    side = [Part(3, s) for s in ("Seven ribbon courses and pale end walls",
            "Mid Office window rhythm", "Near Sills and stone joints")]
    low = [Part(5, s) for s in ("L return | party wall and rear bays",
           "Mid Annex glazing", "Near Annex sills and joints")]
    rows = [5.76+2.96*j for j in range(7)]
    # The lower north and east elevations are replaced by the L return.
    for i, left, right in ((0,0,1.24), (8,1.18,0), (9,0,0), (10,0,.96),
                           (11,.96,1.15), (12,1.15,0), (13,0,0)):
        start = 9.6 if i in (10,11) else 4.05
        ribbon(side, core[i], core[(i+1) % len(core)], start, 25.54,
               rows[2:] if start == 9.6 else rows, 1.28, left, right)
    for i in (1, 4, 5):
        ribbon(low, wing[i], wing[i+1], 4.05, 9.19, [4.76,7.5], 1.02, .47, .53)
    for i in (2,3):
        wall(low[0], "Limestone", wing[i], wing[i+1], 4.05, 9.19)
    for p in side+low:
        p.finish()

    roof = Part(5, "L return | stepped roof and parapet")
    # Only exterior edges carry a parapet. The inner two meet the main walls.
    inset = offset(wing, dict.fromkeys(range(1,6), .26))
    for i in range(1,6):
        a,b = wing[i:i+2]
        c,d = inset[i:i+2]
        wall(roof, "Shell", a, b, 9.19, 9.6)
        plane(roof, "Chalk", [a,b,d,c], 9.6)
        wall(roof, "Soffit", d, c, 9.19, 9.6)
    plane(roof, "Deck", inset, 9.19)
    # Close the upper wall right down to the deck inside the parapet.
    wall(roof, "Shell", inset[1], inset[0], 9.19, 9.6)
    wall(roof, "Shell", inset[0], inset[6], 9.19, 9.6)
    roof.finish()

    service = Part(5, "Mid Return | loading bay and louvres")
    blades = Part(5, "Near Return | brushed grille blades")
    low_entry = Part(5, "Return | east shop")
    storefront(low_entry, wing, [1], 0, 4.05, "East shop", 5)
    low_entry.finish()
    for i in (4,5):
        a,b = wing[i:i+2]
        n = 4 if i == 4 else 1
        for j in range(n):
            u,v = span(a,b,(j+.12)/n,(j+.88)/n)
            trim(service, "Granite", u,v,.018,.14,3.47)
            trim(service, "Ink", u,v,.026,2.84,3.42)
            for k in range(12):
                z = .36+k*.20
                trim(blades, "Pewter", u,v,.042,z,z+.048)
            divisions(blades, "Pewter", u,v,10,.056,.045,2.84,3.42)
    service.finish()
    blades.finish()


def rounded(points):
    """Subdivide the mapped bow into glass lites, retaining each control.
    The shallow camber is an estimate for a roughly 10 m radius."""
    path = [points[0]]
    segments = []
    for i, (a, b) in enumerate(zip(points, points[1:])):
        count = ceil(dist(a,b)/1.3)
        for j in range(1, count+1):
            t = j/count
            curve = t*(1-t)*dist(a,b)**2/20
            path.append(b if j == count else mix(*outward(a,b,curve),t))
            segments.append(i)
    return path, segments


def bow():
    # The two glass arcs step back at a narrow vertical fold just east of centre.
    a,b = core[5:7]
    c,d = span(a,b,.08,.8)
    e,f = outward(c,d,-.31)
    arc, sections = rounded(core[1:6]+[c,e,f,d]+core[6:9])
    terrace = Part(6, "Showroom terrace under the bow")
    plane(terrace, "Deck", bay + arc[-2:0:-1], 8.85)
    terrace.finish()

    glass = Part(4, "Faceted teal curtain wall")
    transoms = Part(4, "Mid Bow | paired transoms and spandrels")
    panes = Part(4, "Mid Bow | pane divisions")
    detail = Part(4, "Near Bow | glazing beads and shadow caps")
    tints = ("Midnight","Marine","Lagoon","Reef","Aqua","Midnight",
             "Reef","Marine","Aqua","Lagoon","Marine","Midnight")
    for j, (a,b) in enumerate(zip(arc,arc[1:])):
        i = sections[j]
        # A whole pane per chord. Recessed joints still read at far LOD.
        edge = i in (0,5,7,11)
        trim(panes, "Ink", a, mix(a,b,.048/dist(a,b)), .036, 8.85,25.54)
        trim(detail, "Pewter", *span(a,b,.01/dist(a,b),.023/dist(a,b)), .048, 8.85,25.54)
        for k in range(6):
            z = 8.85+k*2.96
            top = min(8.85+(k+1)*2.96, 25.54)
            band = "Estuary" if i in (1,2,6,10) else "Lagoon"
            wall(glass, tints[i] if edge else band, a,b,z,z+.79)
            wall(glass, tints[i], a,b,z+.79,top)
            if not edge and (j*7+k*3) % 13 < 2:
                tint = "Sky" if i in (3,4,8,9) else "Reef"
                trim(detail, tint, a,b,.016,z+.79,top)
            for level in (z+.018,z+.79):
                trim(transoms, "Ink", a,b,.058,level,level+.052)
                trim(detail, "Pewter", a,b,.065,level+.052,level+.069)
    for p in (glass, transoms, panes, detail):
        p.finish()
    roof = Part(6, "Pale curved coping and flat roof")
    coping(roof, core[:1]+arc+core[9:], .17, 25.54, 26.08)
    roof.finish()


def crown():
    top = Part(6, "Setback glazed crown")
    bars = Part(6, "Mid Crown | frame and flush cap")
    seals = Part(6, "Near Crown | narrow glazing bars")
    path = [mix((x,y),(-2.6,-4),.2) for x,y in core[1:9]] + [(5.15,-4),(-10.35,-4)]
    path = rounded(path[:8])[0]+path[8:]
    plane(top, "Soffit", path, 25.51, down=True)
    for i,(a,b) in edges(path):
        wall(top, "Marine" if i >= len(path)-3 else "Lagoon", a,b,25.51,28.68)
        trim(bars, "Ink", a,b,.025,26.98,27.05)
        trim(bars, "Estuary", a,b,.019,27.05,27.74)
        trim(bars, "Silver", a,b,.036,28.54,28.61)
        trim(bars,"Ink",a,mix(a,b,.044/dist(a,b)),.047,25.54,28.68)
        trim(seals,"Pewter",a,mix(a,b,.012/dist(a,b)),.06,25.54,28.68)
        divisions(bars,"Ink",a,b,ceil(dist(a,b)/1.3),.044,.047,25.54,28.68)
        divisions(seals,"Pewter",a,b,ceil(dist(a,b)/1.3),.013,.06,25.54,28.68)
    coping(top, path, .16, 28.68, 28.8)
    top.finish()
    bars.finish()
    seals.finish()

    lift = Part(6, "Mid Lift enclosure and roof curb")
    grille = Part(6, "Near Lift vents and cover flashings")
    lift.box("Limestone",-6.6,1.2,-3.85,1.9,25.51,27.94,"Deck")
    lift.box("Shell",-6.73,1.33,-3.98,2.03,27.88,28.12,"Soffit")
    for x in (-.1,-2.81,-5.52):
        a,b = (x+.78,1.9),(x-.78,1.9)
        trim(grille,"Granite",a,b,.02,26.19,27.58)
        for k in range(8):
            trim(grille,"Silver",a,b,.046,26.24+k*.17,26.29+k*.17)
    lift.finish()
    grille.finish()


def entrance():
    # Fit the double doors in the bay just southwest of the middle pier.
    a,b = span(*plot[15:17],.285,.465)
    portal = Part(7, "Recessed entrance | bronze portal and canopy")
    doors = Part(7, "Mid Entrance | paired glass leaves and sidelights")
    hardware = Part(7, "Near Entrance | pulls, kick plates and canopy ribs")
    rail(portal, "Ink", a,b,-1.91,-.31,3.02,3.25,"Pewter")
    rail(portal, "Granite", a,b,-1.83,-.33,0,.115,"Limestone")
    for f in (.009,.938):
        rail(portal,"Brass",*span(a,b,f,f+.053),-1.89,-1.47,.09,3.12)
    rail(portal,"Midnight",*span(a,b,.05,.95),-1.88,-1.63,.1,3.11)
    trim(doors,"Estuary",a,b,-1.61,2.54,2.99)
    for f,g in ((.06,.19),(.204,.493),(.507,.796),(.81,.94)):
        u,v = span(a,b,f,g)
        trim(doors,"Lagoon" if g-f > .2 else "Marine",u,v,-1.595,.19,2.48)
        trim(hardware,"Pewter",u,v,-1.58,.19,.34)
    for t in (.459,.541):
        u,v = span(a,b,t-.007,t+.007)
        rail(hardware,"Brass",u,v,-1.66,-1.51,.87,1.58)
    trim(hardware,"Brass",a,b,-.29,3.06,3.12)
    for j in range(6):
        u,v = span(a,b,.04+j*.18,.055+j*.18)
        rail(hardware,"Silver",u,v,-1.66,-.38,2.976,3.09)
    portal.finish()
    doors.finish()
    hardware.finish()


def model():
    podium()
    arcade()
    offices()
    bow()
    crown()
    entrance()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
