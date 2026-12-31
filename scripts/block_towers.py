"""Individual massing studies. Parameters belong to one identified site only."""
# SPDX-License-Identifier: CC0-1.0
from math import hypot
from shapely import Polygon, box, set_precision
from shapely.ops import orient
from centro_blender import pieces
from block_small import edges


def inset(poly, d, smooth=0):
    if not d and not smooth:
        return poly
    candidate = poly.buffer(-d-smooth, join_style="mitre")
    if smooth:
        candidate = candidate.buffer(smooth, quad_segs=3)
    patch = pieces(candidate.intersection(poly))
    if not patch:
        raise ValueError("Review massing inset")
    return orient(max(patch, key=lambda g: g.area).simplify(.035), sign=1)


def shelf(b, poly, lo, hi, slot, floor=False):
    b.perimeter(poly, lo, hi, slot)
    b.roof(poly, hi, slot)
    if floor:
        b.roof(poly, lo, 4, down=True)


def street_piers(b, plate, lo, hi, gap, width, depth, slot, ends=True):
    # Rib front and end returns. Set back the core so no rib leaves its lot.
    outline = set_precision(make_base(b), 0).buffer(.003)
    for a,c in edges(plate):
        length = hypot(c[0]-a[0], c[1]-a[1])
        if length < width*1.5:
            continue
        count = max(1, round(length/gap))
        dx, dz = (c[0]-a[0])/length, (c[1]-a[1])/length
        for j in range(count+1):
            if not ends and j in (0,count):
                continue
            x = width/2+.12+(length-width-.24)*j/count
            if x < width/2 or x > length-width/2:
                continue
            cut = [(a[0]+t*dx+v*dz,a[1]+t*dz-v*dx)for t,v in
                   [(x-width/2,0),(x+width/2,0),(x+width/2,depth),(x-width/2,depth)]]
            if outline.covers(Polygon(cut)):
                b.trim([*a,*c], x-width/2, x+width/2, lo, hi, depth, slot)


def make_base(b):
    rings = b.row["outline"]
    return orient(Polygon(rings[0],rings[1:]),sign=1)


def entrance(b, poly, clearance, plinth, screen=7):
    lobby = inset(poly, min(2.3, poly.area/poly.length*.52))
    b.perimeter(lobby, 0, clearance, 6)
    street_piers(b,lobby,0,clearance,5.6,.78,.83,2)
    shelf(b,poly,clearance,plinth,screen,True)


def body(b, poly, start, end, ledges, depth, ribs, width, glazing=3, nosing=2):
    # 'ledges' is an illustrative rhythm read from the approach. Do not
    # export this parameter as a surveyed number of building levels.
    core = inset(poly, depth)
    b.perimeter(core,start,end,glazing)
    if ribs:
        street_piers(b,core,start,end,ribs,width,depth-.035,7)
    for i in range(1,ledges+1):
        y = start + (end-start)*i/ledges
        shelf(b,poly,y-min(.32,depth*.57),y,nosing,True)


def front_strip(b, plate, bearing, strips, bottom, top, depth, material):
    """Discontinuous painted or glazed fin fields, on a chosen street side."""
    outline = make_base(b).buffer(.004)
    for a,c in edges(plate):
        dx, dz = c[0]-a[0], c[1]-a[1]
        width = hypot(dx,dz)
        if width < 7.5 or (dz*bearing[0]-dx*bearing[1])/width < .88:
            continue
        for start, end in strips:
            left, right = start*width, end*width
            zone = Polygon([(a[0]+(d*dx+h*dz)/width,a[1]+(d*dz-h*dx)/width)
                            for d,h in ((left,0),(right,0),(right,depth),(left,depth))])
            if outline.covers(zone):
                b.trim([*a,*c],left,right,bottom,top,depth,material)


def gallery_pair(b, poly, top, second):
    # Camera on the diagonal. Tall uninterrupted stucco walls are punctuated
    # by a few narrow ranks of shaded balconies. Leave a deep entry void.
    street = (-.81,-.59)
    lobby = inset(poly,4.65 if second else 4.1)
    b.perimeter(lobby,0,5.8,6)
    plinth = inset(poly,1.25)
    street_piers(b,plinth,0,5.8,7.1,1.24,.87,7)
    shelf(b,poly,5.8,6.42,7,True)
    core = inset(poly,2.05 if second else 1.83)
    ledges = 15 if second else 14
    hi = top-(1.15 if second else 1.8)
    b.perimeter(core,6.42,hi,7)
    # Only the two recessed columns of openings carry projecting slab noses.
    stacks = [(.16,.35),(.68,.92)] if second else [(.075,.265),(.56,.83)]
    front_strip(b,core,street,stacks,6.45,hi-.25,.06,3)
    front_strip(b,core,street,[(.395,.48)] if second else [(.35,.41)],6.45,hi-.25,.08,6)
    back = (.81,.59)
    front_strip(b,core,back,[(.11,.32),(.5,.55),(.68,.89)],6.5,hi-.24,.09,3)
    for normal in ((-.6,.8),(.6,-.8)):
        front_strip(b,core,normal,[(.09,.19),(.38,.66),(.77,.92)],6.6,hi-.38,.07,3)
    for i in range(1,ledges+1):
        y = 6.42+(hi-6.42)*i/ledges
        a = 1.96 if second else 1.75
        front_strip(b,core,street,stacks,y-.26,y,a,5)
        front_strip(b,core,street,stacks,y-.72,y-.26,a*.94,7)
        front_strip(b,core,back,[(.08,.91)],y-.38,y,.51,7)
        for normal in ((-.6,.8),(.6,-.8)):
            front_strip(b,core,normal,[(.06,.945)],y-.57,y,.27,7)
    front_strip(b,core,street,[(.03,.07),(.50,.535),(.93,.97)],6.42,hi,.65,5)
    shelf(b,core,hi-.07,hi,2)
    shelf(b,inset(poly,2.62 if second else 3.21),hi,top,7)


def alamar(b, poly, h):
    # The large OSM rectangle includes the forecourt. Offset the apartment
    # stack so the arrival canopy has a real underside and a shaded ramp.
    def part(xmin, xmax, zmin, zmax):
        return orient(poly.intersection(box(xmin,zmin,xmax,zmax)), sign=1)
    ramp = part(773.4,786.7,-659.4,-650.25)
    b.roof(ramp,.15,1)
    lobby = part(757,776,-659.4,-638.6)
    b.perimeter(lobby,0,5.3,6)
    # Opaque southern plinth, dark ribbon above and a projecting rail.
    base = part(756,783,-650.22,-638.19)
    shelf(b,base,0,3.2,7)
    b.perimeter(inset(base,.44),3.2,8.42,6)
    street_piers(b,inset(base,.44),3.2,8.42,2.1,.13,.32,2)
    shelf(b,base,8.42,8.96,2,True)
    # Arrival under the north half of the stack.
    canopy = part(775.75,785.25,-659.6,-650)
    shelf(b,canopy,4.08,5.19,2,True)
    for z in (-659.14,-650.41):
        b.perimeter(box(783.4,z-.21,784.23,z+.21),0,4.08,2)
    north = part(756,780.91,-660,-650.22)
    body(b,north,5.19,8.96,1,.33,2.85,.15)
    shaft = part(756.4,779.8,-659.66,-638.6)
    # South sunroom projects forward independently of the northern stack.
    # This joint is legible even with no façade colors.
    south = part(756.4,782.35,-650.1,-638.6)
    north_wing = part(756.4,779.46,-659.66,-650.1)
    body(b,south,8.96,h-4.3,9,1.19,4.32,.14)
    body(b,north_wing,8.96,h-4.3,9,.93,5.3,.12)
    for slab,deep in ((south,1.19),(north_wing,.93)):
        panes = inset(slab,deep)
        for i in range(9):
            y = 8.96+(h-4.3-8.96)*i/9
            front_strip(b,panes,(1,0),[(.01,.99)],y+.13,y+.53,deep-.09,7)
            front_strip(b,panes,(1,0),[(.17,.19),(.44,.46),(.72,.74)],y+.52,y+2.9,.24,2)
    body(b,inset(shaft,1.7),h-4.3,h-1,1,.47,5,.28)
    shelf(b,inset(shaft,3.1),h-1,h,1)


def corridor_pair(b, poly, h, east):
    # Each separate shaft sits above an adjoining garage. Preserve the
    # common outer wall through to the podium roof, then narrow the towers.
    street = (-.58,-.82)
    entrance(b,poly,3.85,4.7)
    platform = inset(poly,.35)
    b.perimeter(platform,4.7,19.35,7)
    street_piers(b,platform,4.7,19.35,8.7,.51,.32,2)
    for i in range(4):
        y = 5.25+i*3.48
        front_strip(b,platform,street,[(.12,.41),(.59,.89)],y,y+.79,.055,6)
    shelf(b,poly,19.35,19.9,7,True)
    shaft = inset(poly,2.7 if east else 3.1,2.7 if east else 3.6)
    apron = inset(shaft,.87)
    upper = h-(3.55 if east else 6.3)
    b.perimeter(apron,19.9,upper,3)
    for i in range(1,34):
        y = 19.9+(upper-19.9)*i/33
        shelf(b,shaft,y-.35,y,2,True)
        front_strip(b,apron,street,[(.12,.365),(.65,.89)],y-1.15,y-.86,.71,7)
    for side in [street,(.58,.82)]:
        front_strip(b,apron,side,[(.024,.082),(.36,.415),(.565,.611),(.92,.965)],19.9,upper,1.31,7)
        front_strip(b,apron,side,[(.42,.561)],19.9,upper,1.04,3)
    street_piers(b,apron,19.9,upper,6.13,.4,1.05,7)
    if east:
        shelf(b,inset(shaft,1.14),upper,h,7)
    else:
        body(b,inset(shaft,.91),upper,h-1.25,2,.44,3.6,.3)
        shelf(b,inset(shaft,2.5),h-1.25,h,2)


def build_tower(b, poly):
    k,h = b.ref, b.row["height"]
    poly = orient(poly,sign=1)
    assert b.row["basis"] == "visual estimate" and not b.row["levels"]
    # Saboga and El Emperador meet along the same diagonal. Keep the bases
    # in contact. Their upper elevations have different bay widths.
    if k in ("w385055672", "w342631478"):
        gallery_pair(b, poly, h, k == "w342631478")
    elif k == "w342631482":  # Pacific Shore
        entrance(b,poly,4.2,7.4)
        body(b,inset(poly,1.3),7.4,h-5.2,24,.91,5.7,1.36)
        body(b,inset(poly,2.4),h-5.2,h,2,.42,7,.92)
    elif k == "w342631479":
        entrance(b,poly,3.7,11.5)
        body(b,inset(poly,.84),11.5,h-3,21,.39,7.6,1.8,3,5)
        shelf(b,inset(poly,3.3),h-3,h,3)
    elif k == "w342631443":
        entrance(b,poly,3.8,5)
        body(b,inset(poly,.65,1.5),5,h-1,10,.98,5.2,.68)
        shelf(b,inset(poly,1.9),h-1,h,1)
    elif k == "w342631445":
        # Red screened garage seen from both ends. The upper block is set
        # well back from the long edge of the driveway.
        podium = inset(poly,.45)
        entrance(b,podium,4.8,16,5)
        street_piers(b,podium,4.8,16,3.65,.29,.38,2)
        body(b,inset(poly,5.1,3.4),16,h-2,23,.88,7.9,.95)
        shelf(b,inset(poly,8.3),h-2,h,2)
    elif k == "w342631472":
        entrance(b,poly,3,4.65)
        body(b,inset(poly,.4),4.65,h-1.4,11,1.35,7.6,1.2,3,7)
        shelf(b,inset(poly,2.8),h-1.4,h,7)
    elif k == "w385055670":  # Aventura
        entrance(b,poly,4.3,6.7)
        body(b,inset(poly,.64,3.8),6.7,27,6,.32,5,.54,3,7)
        body(b,inset(poly,1.8),27,h-2.5,14,.55,6.2,.68,3,2)
        shelf(b,inset(poly,4.3),h-2.5,h,7)
    elif k == "w385055673":  # Platinum
        entrance(b,poly,5.7,7,3)
        body(b,inset(poly,.24,3.6),7,20,4,.44,9.6,.55,3,5)
        shell = inset(poly,1.93,2.4)
        body(b,shell,20,h-8,25,.44,6.8,.78,3,5)
        shelf(b,inset(poly,3.7,1.6),h-8,h,3)
    elif k == "w919226006":
        entrance(b,poly,4.6,8)
        body(b,inset(poly,1.25),8,h-5,25,.78,4.75,1.04)
        shelf(b,inset(poly,3.35),h-5,h,2)
    elif k == "w919349661":  # Pacific Sun
        entrance(b,poly,3.7,9)
        body(b,inset(poly,1.9),9,h-2.9,20,.39,7.8,.93,3,2)
        shelf(b,inset(poly,2.8),h-2.9,h,2)
    elif k == "w919349662":  # Pacific Sky
        entrance(b,poly,4,9.5)
        body(b,inset(poly,2.2),9.5,h-4,20,.48,8.2,.89,3,2)
        shelf(b,inset(poly,3.4),h-4,h,2)
    elif k == "w342631498":  # Lalique
        entrance(b,poly,3.4,4.35)
        body(b,inset(poly,.22),4.35,h-2,19,.65,9.6,.36,3,7)
        shelf(b,inset(poly,1.26),h-2,h,7)
    elif k == "w385055668":  # Torre Alamar
        alamar(b, poly, h)
    elif k == "w919348114":  # Torre del Parque
        entrance(b,poly,4.25,5.1)
        podium = inset(poly,.32)
        b.perimeter(podium,5.1,14.1,7)
        for y in (5.62,8.69,11.82):
            front_strip(b,podium,(-1,0),[(.08,.32),(.36,.62),(.73,.9)],y,y+.93,.06,6)
        shelf(b,poly,14.1,14.5,7,True)
        body(b,inset(poly,1.18,2.85),14.5,h-1.6,16,.8,4.3,1.5,3,7)
        shelf(b,inset(poly,1.87),h-1.6,h,2)
    elif k == "w385055669":
        entrance(b,poly,3.2,4.1)
        # Yellow apartment next door with a broad opaque middle bay.
        panel = inset(poly,.84)
        b.perimeter(panel,4.1,h-1,7)
        front_strip(b,panel,(1,0),[(.04,.12),(.47,.55),(.89,.96)],4.1,h-1,.62,5)
        for i in range(11):
            y = 4.1+(h-5.1)*i/11
            front_strip(b,panel,(1,0),[(.13,.46),(.56,.88)],y+.65,y+2.3,.08,3)
            front_strip(b,panel,(1,0),[(.125,.465),(.55,.89)],y+.39,y+.65,.71,7)
            for side in ((-1,0),(0,1),(0,-1)):
                front_strip(b,panel,side,[(.14,.36),(.49,.9)],y+.85,y+2.18,.04,3)
        b.roof(panel,h-1)
        shelf(b,inset(poly,1.81),h-1,h,2)
    elif k == "w919300971":  # Vistamar
        entrance(b,poly,3.9,5.2)
        body(b,inset(poly,1.68,1.34),5.2,h-1,12,.65,4.2,.8)
        shelf(b,inset(poly,2.34),h-1,h,2)
    elif k in ("w146820919", "w146820920"):
        corridor_pair(b, poly, h, k == "w146820919")
    else:
        raise ValueError((k, "supply the individual envelope"))
