"""P.H. H2O on The Ocean, C1. Local metres, bay to -Y.

Plan © OpenStreetMap contributors, ODbL 1.0. Geofabrik Panama 2026-12-26,
r17960636 v2, w352060992 v3, w1309931599 and w1309528488 v2.
33 levels total including six in the base. 3.2 m pitch and all details
estimated. Base at world Y 4.80. The approach belongs to the street mesh.

Qualitative observations only, probable identification. Guillaume Baviere,
Panama 2017-03-19 (33861734570) and (34226616836), CC BY-SA 2.0,
Commons revisions 1195159055 and 932743802. See h2o.sources.json.
Felipe Valduga, Cinta Costera, 2015-02-26, CC BY 2.0, Commons revision
1231647073 (Flickr 17228400162). Visual observations only.
No image material used. Entry, rear and east elevations are conjectural.
"""
from math import dist

from treinta import Part, build, mix, ring

COLLECTIONS = (
    "Six level podium", "Bay entrance and shops", "Terrace",
    "Residential frame", "Bay loggias", "End walls and street side", "Crown",
)
PALETTE = {
    "Porcelain": ("Paint", "f4f1e7"),
    "Shell": ("Paint", "e6e2da"),
    "Oyster": ("Paint", "d5d2c9"),
    "Soffit": ("Concrete", "969895"),
    "Deck": ("Concrete", "b8b5ab"),
    "Mortar": ("Concrete", "716f68"),
    "Travertine": ("Concrete", "b8ab98"),
    "Sandstone": ("Concrete", "c6baa6"),
    "Ashlar": ("Concrete", "ab9f90"),
    "Reveal": ("Paint", "333e46"),
    "Bronze": ("Metal", "655b50"),
    "Anodized": ("Metal", "bdbbb2"),
    "Pewter": ("Metal", "788489"),
    "Shadow": ("Glass", "203240"),
    "Inlet": ("Glass", "305365"),
    "Harbour": ("Glass", "436b79"),
    "Surf": ("Glass", "749699"),
    "Sky": ("Glass", "598092"),
}
PITCH, DECK, GALLERY = 3.2, 19.2, 99.2
SILL = .84
base = ring("h2o", 1309931599)
tower = ring("h2o", 1309528488)


def corners(plan):
    # Start at the bay's west corner and run counterclockwise. Retain the
    # two extra points on the podium's back edge for the foundation.
    i = min(range(len(plan)), key=lambda j: sum(plan[j]))
    return plan[i:] + plan[:i]


sw, se, ne, *_, nw = corners(base)
a, b, c, d = corners(tower)
width = dist(sw, se)
assert sw[0] < 0 < se[0] and abs(se[1]-sw[1]) < .001
assert a[0] < b[0] and a[1] < d[1]


def podium(x, y):
    """x about the exact frontage midpoint, y measured inland."""
    u, v = .5+x/width, y/31.66
    return mix(mix(sw, se, u), mix(nw, ne, u), v)


def front(x, y):
    # Keep the door square to the frontage despite the oblique side walls.
    return mix(sw, se, .5+x/width)[0], sw[1]+y


def slab(x, y):
    """Map a regular bay grid onto the slightly skewed four mapped corners."""
    u, v = .5+x/54.27, y/16.77
    return mix(mix(a, b, u), mix(d, c, u), v)


class Assembly(Part):
    def __init__(self, group, name, project=slab):
        super().__init__(group, name)
        self.project = project

    def block(self, finish, left, right, outer, inner, low, high, cap=None):
        assert left < right and outer < inner
        xy = self.project
        self.prism(finish, [xy(left, outer), xy(right, outer),
                            xy(right, inner), xy(left, inner)], low, high, cap)


def parking():
    mass = Assembly(1, "Continuous stone plinth and parking structure", podium)
    mass.prism("Mortar", base, 0, SILL, "Travertine")
    mass.block("Shell", -29.82, 29.82, 1.36, 31.59, .79, DECK, "Deck")
    mass.block("Oyster", -29.94, 29.94, .08, 1.60, 4.67, 5.14)
    mass.block("Shell", -29.86, 29.86, .29, 1.64, 5.09, 19.14)
    mass.block("Porcelain", -29.99, 29.99, .025, 31.63, 18.75, 19.19)
    mass.finish()

    ends = Assembly(1, "Parking cheeks and stone returns", podium)
    vents = Assembly(1, "Staggered slit windows", podium)
    blades = Assembly(1, "Near Recessed slot blades", podium)
    stone = Assembly(1, "Near End wall coursing", podium)
    for sign in (-1, 1):
        def side(part, color, x1, x2, *args):
            part.block(color, *sorted((sign*x1, sign*x2)), *args)

        side(ends, "Mortar", 28.59, 29.90, .13, 31.61, .77, 4.83)
        side(ends, "Shell", 29.63, 29.93, .17, 31.60, 4.72, 18.85)
        for row in range(4):
            for j in range(11 + row%2):
                y = .18 + j*2.85 - (row % 2)*1.38
                z = .87 + row*.959
                side(stone, ("Travertine", "Ashlar", "Sandstone", "Travertine")[(row+j*3)%4],
                     29.88, 29.975, max(.16, y), min(31.56, y+2.82), z, z+.935)
        for j in range(8):
            y = (2.2, 19.5, 5.1, 17.4)[j % 4]
            z = 5.71+j*1.68
            span = (11.4, 8.2, 9.3, 10.8)[j % 4]
            side(vents, "Oyster", 29.91, 29.97, y, y+span, z, z+.43)
            side(vents, "Soffit", 29.95, 29.979, y+.1, y+span-.1, z+.09, z+.35)
            side(blades, "Porcelain", 29.96, 30.003, y+.04, y+span-.04, z+.13, z+.27)
    ends.finish()
    vents.finish()
    blades.finish()
    stone.finish()
    grille = Assembly(1, "Deep ventilation bands", podium)
    louvres = Assembly(1, "Near Parking louvres", podium)
    for j in range(4):
        z = 6.72+j*3.2
        grille.block("Soffit", -27.4, 27.4, .21, .35, z, z+1.08)
        grille.block("Reveal", -27.22, 27.22, .16, .24, z+.09, z+.96)
        grille.block("Soffit", -26.4, 26.4, 31.48, 31.64, z+.12, z+.61)
        for k in range(4):
            h = z+.16+k*.22
            louvres.block("Pewter", -27.26, 27.26, .085, .2, h, h+.066)
    for i in range(-4, 5):
        x = i*5.48
        grille.block("Shell", x-.24, x+.24, .04, .43, 5.01, 18.92)
    grille.finish()
    louvres.finish()


def shops():
    frame = Assembly(2, "Stone shop piers and high water course", front)
    glass = Assembly(2, "Recessed display glazing", front)
    trims = Assembly(2, "Mid Transoms and bronze uprights", front)
    detail = Assembly(2, "Near Ashlar joints and glazing beads", front)
    for sign in (-1, 1):
        def bay(part, color, x1, x2, *args):
            part.block(color, *sorted((sign*x1, sign*x2)), *args)

        bay(frame, "Travertine", 3.56, 28.95, .24, 1.51, .78, 1.46)
        bay(frame, "Sandstone", 3.53, 28.91, .15, 1.46, 1.42, 1.55)
        bay(frame, "Soffit", 3.37, 28.81, .33, 1.55, 4.32, 4.78)
        for i in range(6):
            x = 3.81+i*5
            bay(frame, "Mortar", x-.38, x+.38, .105, 1.58, .8, 4.75)
            for j in range(7):
                h = .856+j*.543
                bay(detail, ("Sandstone", "Travertine", "Ashlar")[(i+j)%3],
                    x-.365, x+.365, .038, .143, h, h+.527)
            if i == 5:
                continue
            bay(glass, ("Harbour", "Inlet")[i%2], x+.27, x+4.73, .85, 1.44, 1.36, 4.53)
            for k in range(4):
                u = x+.436+k*1.376
                bay(trims, "Bronze", u-.055, u+.055, .69, .94, 1.51, 4.4)
                bay(detail, "Anodized", u-.015, u+.015, .67, .74, 1.56, 4.31)
            for h in (1.54, 3.66, 4.24):
                bay(trims, "Bronze", x+.35, x+4.65, .72, .99, h, h+.096)
            bay(detail, "Sky", x+.39, x+4.61, .811, .9, 3.73, 4.27)
            bay(detail, "Pewter", x+.33, x+4.67, .59, 1.04, 1.49, 1.61)
    for part in (frame, glass, trims, detail):
        part.finish()


def entry():
    lobby = Assembly(2, "Central entrance | sill 0.84 m", front)
    joinery = Assembly(2, "Mid Double doors and sidelights", front)
    hardware = Assembly(2, "Near Pulls kickplates and soffit", front)
    lobby.block("Shadow", -3.62, 3.62, .56, 1.56, .81, 4.72)
    lobby.block("Harbour", -1.22, 1.22, .28, .65, SILL-.005, 3.54)
    lobby.block("Bronze", -3.74, 3.74, .032, 1.47, 4.05, 4.68)
    lobby.block("Sandstone", -3.83, 3.83, .012, 1.42, 4.38, 4.61)
    joinery.block("Bronze", -.045, .045, .202, .38, .838, 3.57)
    joinery.block("Anodized", -1.35, 1.35, .144, .72, 3.49, 3.63)
    joinery.block("Sky", -3.5, 3.5, .49, .69, 3.58, 4.09)
    for s in (-1, 1):
        for x in (1.25, 2.41, 3.39):
            u = s*x
            joinery.block("Bronze", u-.07, u+.07, .18, .7, .82, 4.12)
            hardware.block("Anodized", u-.026, u+.026, .154, .23, .86, 4.06)
        joinery.block("Travertine", *sorted((s*1.26, s*3.58)), .26, .81, .815, 1.31)
        hardware.block("Pewter", *sorted((s*.032, s*1.21)), .228, .33, .848, 1.03)
        x = s*.163
        hardware.block("Anodized", x-.022, x+.022, .075, .124, 1.61, 2.56)
        for h in (1.71, 2.42):
            hardware.block("Bronze", x-.017, x+.017, .10, .32, h, h+.037)
    for i in range(5):
        y = .08+i*.085
        hardware.block("Anodized", -3.44, 3.44, y, y+.038, 4.027, 4.09)
    for part in (lobby, joinery, hardware):
        part.finish()


def terrace():
    guard = Assembly(3, "Sea glass terrace perimeter", podium)
    rail = Assembly(3, "Mid Terrace channels and top rail", podium)
    clips = Assembly(3, "Near Glass clamps and stanchions", podium)
    for y, h, color, part in ((.12, 20.39, "Surf", guard), (.085, 19.38, "Oyster", rail),
                              (.097, 20.45, "Anodized", rail)):
        z = 20.35 if h > 20.4 else 19.16 if h < 20 else 19.18
        span = 29.957-y
        part.block(color, -span, span, y, y+.099, z, h)
        part.block(color, -span, span, 31.61-y, 31.703-y, z+.006, h-.006)
        for s in (-1, 1):
            x = 29.73-y
            part.block(color, *sorted((s*x, s*(x+.095))), y+.045, 31.66-y, z+.008, h-.009)
    for i in range(41):
        x = (i-20)*1.48
        clips.block("Pewter", x-.028, x+.028, .078, .263, 19.26, 20.4)
        clips.block("Pewter", x-.028, x+.028, 31.465, 31.638, 19.27, 20.41)
    for i in range(20):
        y = 1.6+i*1.5
        for x in (-29.66, 29.66):
            clips.block("Pewter", x-.087, x+.087, y, y+.052, 19.29, 20.41)
    for part in (guard, rail, clips):
        part.finish()


def residential():
    shell = Assembly(4, "Recessed residential envelope")
    shell.block("Shadow", -25.91, 25.93, 1.86, 15.65, 19.1, 99.43)
    frame = Assembly(4, "Full height porcelain corners")
    for s in (-1, 1):
        ends = sorted((s*25.01, s*27.11))
        frame.block("Porcelain", *ends, .024, 2.82, 19.11, 100.03 if s > 0 else 102.78)
        frame.block("Shell", *ends, 14.76, 16.74, 19.13, 100.05 if s > 0 else 102.76)
    # One plate per datum, shared across the loggias and returns. Pull
    # the west edge back at the uninterrupted two-storey panel.
    floors = Assembly(4, "Wraparound floor plates")
    for i in range(1, 26):
        z = DECK+i*PITCH
        floors.block("Porcelain", -25.69 if i == 12 else -26.99, 26.96,
                     .168, 16.59, z-.171, z+.066, "Deck")
    for j in range(1, 10):
        x = -25+j*5
        w = .242 if j in (2, 5, 8) else .127
        frame.block("Porcelain", x-w, x+w, .119, 1.97, 19.12, 99.34)
    for part in (shell, frame, floors):
        part.finish()


def loggias():
    lights = Assembly(5, "Mid Alternating recessed lights")
    rails = Assembly(5, "Mid Tinted balcony fronts and handrails")
    mullions = Assembly(5, "Near Sliding leaf divisions")
    posts = Assembly(5, "Near Balcony stiles and rails")
    returns = Assembly(5, "Solid balcony ends")
    for i in range(25):
        z = DECK+i*PITCH
        rails.block("Harbour" if i%3 else "Sky", -25.12, 25.12, .334, .429, z-.022, z+1.12)
        rails.block("Anodized", -25.18, 25.18, .286, .472, z+1.072, z+1.154)
        mullions.block("Pewter", -25.21, 25.21, 1.673, 1.925, z+2.46, z+2.55)
        for j in range(10):
            x = -22.5+j*5
            tint = ("Inlet", "Harbour", "Inlet", "Sky", "Inlet", "Harbour")[(3*j+i//3)%6]
            lights.block(tint, x-2.24, x+2.24, 1.756, 1.904, z+.025, z+2.99)
            for dx in (-.74, .74):
                u = x+dx
                mullions.block("Pewter", u-.042, u+.042, 1.647, 1.807, z+.046, z+2.978)
            posts.block("Pewter", x-.037, x+.037, .297, .46, z+.015, z+1.097)
            if (j in (1, 8) and i == 24) or (j in (4, 5) and i in (11, 12)):
                returns.block("Oyster", x-2.33, x+2.33, .244, .604, z-.061, z+1.18)
    for part in (lights, rails, mullions, posts, returns):
        part.finish()


def ends():
    panels = Assembly(6, "West asymmetric spandrels and double height panel")
    east = Assembly(6, "East return")
    strips = Assembly(6, "Mid West high lights")
    bars = Assembly(6, "Near West casements and slot rails")
    rear = Assembly(6, "Inland service piers")
    glazing = Assembly(6, "Mid Inland ribbons")
    divisions = Assembly(6, "Near Inland glazing rhythm")
    for j in range(11):
        x = -23.5+j*4.7
        w = 1.54 if j in (3, 7) else .34
        rear.block("Shell", x-w, x+w, 15.26, 16.68, 19.08, 99.33)
    for i in range(25):
        z = DECK+i*PITCH
        # Two interleaved rhythms of windows inside the deep west frame.
        # The central blank extends across the twelfth slab line.
        if i == 11:
            panels.block("Porcelain", -26.42, -25.58, 2.61, 15.07, z-.085, z+6.31)
            panels.block("Shadow", -26.53, -26.29, 11.8, 14.71, z+2.84, z+3.48)
        elif i != 12:
            panels.block("Porcelain", -26.42, -25.63, 2.64, 15.02, z-.084, z+3.09)
            shelf = .18 if i%2 else .09
            if i:
                panels.block("Shell", -27.07, -26.29, 2.72, 14.89, z-shelf, z+.018)
            # High lights alternate short and long, under the shelf edge.
            for k in range(2 if i%2 else 4):
                y = 8.02+k*1.31 if i%2 == 0 else 10.64+k*1.31
                strips.block("Inlet", -26.52, -26.31, y, y+1.18, z+2.14, z+2.69)
            left = 13.91 if i%2 else 13.35
            panels.block("Inlet", -26.55, -26.32, left, 14.83, z+.22, z+2.72)
            bars.block("Pewter", -26.58, -26.48, left-.02, 14.85, z+1.25, z+1.31)
        if i != 12:
            low = .25 if i%2 or i==11 else 1.16
            right = 5.46 if i%2 else 5.18
            panels.block("Harbour" if i%2 else "Inlet", -26.56, -26.27,
                         2.84, right, z+low, z+2.75)
            bars.block("Anodized", -26.61, -26.49, 3.96, 4.036, z+low-.016, z+2.79)
            bars.block("Pewter", -26.60, -26.48, 2.81, right+.02, z+1.73, z+1.81)
        east.block("Shell", 25.55, 26.43, 5.8, 12.97, z-.073, z+2.29)
        glazing.block("Harbour", -24.72, 24.72, 15.72, 15.88, z-.039, z+1.09)
        glazing.block("Anodized", -24.77, 24.77, 15.67, 15.96, z+1.041, z+1.135)
        for j in range(10):
            x = -21.15+j*4.7
            divisions.block("Inlet" if j%3 else "Harbour", x-1.91, x+1.91,
                            15.54, 15.74, z+.023, z+2.971)
            divisions.block("Pewter", x-.054, x+.054, 15.69, 15.82, z+1.07, z+2.995)
    for part in (panels, east, strips, bars, rear, glazing, divisions):
        part.finish()


def crown():
    gallery = Assembly(7, "Stepped open gallery and roof deck")
    trim = Assembly(7, "Mid Gallery frames and wind screen")
    top = Assembly(7, "Roof enclosure")
    gallery.block("Shell", -26.98, 26.99, .076, 16.69, 99.18, 99.72, "Deck")
    gallery.block("Inlet", -25.89, 6.15, 2.25, 15.49, 99.49, 102.63)
    gallery.block("Porcelain", -27.08, 12.06, .055, 16.72, 102.36, 103.39, "Deck")
    gallery.block("Shell", -26.62, -25.76, 5.51, 7.93, 99.58, 102.57)
    for x in (-16.32, -4.11, 11.11):
        for y in (.13, 14.66):
            gallery.block("Shell", x-.34, x+.34, y, y+1.86, 99.54, 102.49)
    for j in range(7):
        y = 3.35+j*1.76
        trim.block("Anodized", -26.03, -25.81, y, y+.108, 99.68, 102.47)
    for j in range(19):
        x = -24.26+j*1.65
        trim.block("Pewter", x, x+.11, 2.04, 2.36, 99.64, 102.51)
    gallery.block("Surf", 10.98, 26.43, .32, .47, 99.66, 101.05)
    gallery.block("Surf", 26.24, 26.39, .39, 16.36, 99.63, 101.03)
    gallery.block("Surf", 10.96, 26.41, 16.26, 16.44, 99.65, 101.04)
    for j in range(11):
        x = 11.85+1.42*j
        for y in (.29, 16.23):
            trim.block("Shell", x, x+.116, y, y+.26, 99.6, 101.12)
    top.block("Shell", -15.6, -4.89, 5.36, 12.68, 103.24, 105.45)
    top.block("Oyster", -15.74, -4.75, 5.23, 12.82, 105.33, 105.60)
    for part in (gallery, trim, top):
        part.finish()


def model():
    parking()
    shops()
    entry()
    terrace()
    residential()
    loggias()
    ends()
    crown()


if __name__ == "__main__":
    build("h2o", PALETTE, COLLECTIONS, model)
