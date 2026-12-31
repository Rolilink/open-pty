"""Small building components for the street studies. Dimensions are illustrative."""
# SPDX-License-Identifier: CC0-1.0
from math import hypot
from shapely import Polygon, set_precision
from shapely.ops import orient
from centro_blender import pieces, number

HOMES = {"house", "residential", "terrace", "detached", "semidetached_house"}
HALLS = {"warehouse", "industrial", "commercial", "retail", "workshop", "garage", "garages"}
OPEN = {"roof", "carport", "estacion_de_gasolina", "pavilion"}


def edges(poly):
    p = orient(poly, sign=1)
    for ring in [p.exterior, *p.interiors]:
        yield from zip(ring.coords, ring.coords[1:])


def shade(b, poly, h, base):
    # Do not turn an open canopy into an enclosed little building.
    lip = min(.46, (h-base)*.18)
    b.perimeter(poly, h-lip, h, 7)
    b.roof(poly, h)
    b.roof(poly, h-lip, 4, down=True)
    width = min(.21, poly.area/poly.length*.22)
    if width < .045:
        return
    inset = pieces(poly.buffer(-width*2.1))
    placed = []
    for cap in inset:
        for x, z in list(cap.simplify(.25).exterior.coords)[:-1]:
            if any(hypot(x-u, z-v) < 3.2 for u,v in placed):
                continue
            # Piers sit under corners, never across the center of an opening.
            pier = Polygon([(x-width,z-width),(x+width,z-width),(x+width,z+width),(x-width,z+width)])
            if poly.covers(pier):
                b.perimeter(pier, base, h-lip, 2)
                placed.append((x,z))
            if len(placed) >= 10:
                return


def front(b, wall, poly, top, recipe, home):
    (x,z),(a,c) = wall
    length = hypot(a-x, c-z)
    if length < 2.75 or top < 2.16:
        return False
    u,v = (a-x)/length,(c-z)/length
    # Vary the inset opening within the actual available street frontage.
    left = min(length*.23, (.48, 1.12, .62, 1.66)[recipe%4])
    right = min(length*.25, (.84, .55, 1.54)[recipe//5%3])
    gap = length-left-right
    run = min(gap, 16 if home else 32)
    if gap > run:
        left += (gap-run)*(.22 if recipe%2 else .65)
    def xy(d, setback=0):
        return x+d*u-v*setback,z+d*v+u*setback
    p,q = xy(left),xy(left+run)
    depth = min(run*.18,(.42,.72,1.08,.57,.89)[recipe//19%5])
    while depth > .11:
        r,s = xy(left,depth),xy(left+run,depth)
        if poly.covers(Polygon([p,q,s,r])):
            break
        depth /= 2
    else:
        return False
    sill = min(2.5 if home else 3.2, top-.27)
    b.wall(x,z,*p,0,top,7)
    b.wall(*q,a,c,0,top,7)
    if top-sill > 1.85 and depth >= .22:
        # Glazed upper recess. Do not assume a second mapped storey.
        high = min(top-.24,sill+2.54)
        mid = sill+.62
        b.wall(*p,*q,sill,mid,7)
        b.wall(*p,*q,high,top,7)
        r2,s2 = xy(left,.21),xy(left+run,.21)
        b.wall(*p,*r2,mid,high,2)
        b.wall(*s2,*q,mid,high,2)
        b.wall(*r2,*s2,mid,high,3)
        b.face(4,[(*a,high) for a in (p,q,s2,r2)])
        b.face(2,[(*a,mid) for a in (r2,s2,q,p)])
        n = max(2,min(7,round(run/3.4)))
        for j in range(1,n):
            loc = run*j/n
            b.trim([*r2,*s2],loc-.14,loc+.14,mid,high,.2,7)
    else:
        b.wall(*p,*q,sill,top,7)
    b.wall(*p,*r,0,sill,2)
    b.wall(*s,*q,0,sill,2)
    b.face(4,[(*a,sill) for a in (p,q,s,r)])
    b.wall(*r,*s,0,sill,6)
    bays = max(2 if home and run>=2.45 else 1,min(7,round(run/(1.8 if home else 5.4))))
    width = run / bays
    door = recipe//13%bays
    for i in range(bays):
        if i:
            post = min(width*.18,.26) if home else .09
            b.trim([*r,*s], i*width-post,i*width+post,0,sill,depth-.025,7 if home else 2)
        if home and i != door:
            jamb = min(width*.18,.26)
            start,end = i*width+jamb,(i+1)*width-jamb
            b.trim([*r,*s],start,end,0,.93,depth-.04,7)
            b.trim([*r,*s],start,end,sill-.31,sill,depth-.04,7)
            b.trim([*r,*s],start,end,.89,1.02,depth-.01,2)
            if end-start>.79:
                b.trim([*r,*s],(start+end)/2-.045,(start+end)/2+.045,1.02,sill-.31,.09,2)
        elif home:
            b.trim([*r,*s],i*width+.07,(i+1)*width-.07,0,sill-.34,.06,5)
    if not home or recipe % 3:
        # A shaded front, with a narrow near edge and solid side returns.
        b.trim([*r,*s],0,run,sill-.32,sill-.06,depth-.04,5,False)
    return True


def build_small(b, poly, h, tags, district):
    """One cap per true footprint. Keep the street cut on a solid, unobstructed side."""
    kind = b.kind
    if kind in OPEN:
        shade(b,poly,h,number(tags.get("min_height")) if number(tags.get("min_height")) < h-.5 else 0)
        return
    x,z = b.row["center"]
    lot = (b.seed*1664525 + 1013904223 + int(x*17.3) + int(z*5.7)) & 0xffffffff
    lot ^= lot >> 11
    lot = (lot*22695477+1) & 0xffffffff
    home = kind in HOMES or (kind=="yes" and poly.area < 210 and h <= 6.4)
    colors = district["homes"] if home else district["shops"]
    roofs = district["roofs"]
    if not tags.get("building:colour") and not b.observed.get("color"):
        b.palette[0] = b.palette[7] = colors[lot % len(colors)]
    if not tags.get("roof:colour"):
        b.palette[1] = roofs[lot//41 % len(roofs)]
    if not b.observed:
        b.palette[5] = district["trim"][lot//211 % len(district["trim"])]
    shape = tags.get("roof:shape")
    if b.ref == "w560133196":
        # The small octagonal park outline has no stated use. Keep its
        # perimeter intact, with a raised cap and a shadow under the lip.
        inset = poly.buffer(-.18,join_style="mitre")
        b.perimeter(inset,0,h-.4,7)
        b.roof(poly,h-.4,4,down=True)
        b.perimeter(poly,h-.4,h,5)
        b.roof(poly,h,1)
        return
    if not shape and home and not poly.interiors:
        shape = district["profiles"][lot//7 % len(district["profiles"])]
    top = h
    if shape in ("gabled", "hipped", "pyramidal") and h>=2.6 and poly.area >= 10:
        rect = set_precision(poly,0).convex_hull.minimum_rotated_rectangle
        narrow = rect.area / max(hypot(a[0]-c[0],a[1]-c[1])for a,c in edges(rect))
        # On a concave lot the notional ridge can miss the entire footprint.
        # Leave such estimates flat rather than lower the mapped peak.
        if narrow >= 1 and (poly.covers(rect.centroid) or tags.get("roof:shape")):
            height = min(number(tags.get("roof:height")) or (.65+.09*(lot//29%7)),
                         narrow*.15,h*.21)
            top = h-height
            b.pitch(poly,shape,top,h)
    if top == h:
        b.roof(poly,h)
        depth = min(.3,h*.13)
        b.perimeter(poly,h-depth,h,5 if lot%3 else 2)
        top = h-depth
    street = b.row["street"]
    def facing(edge):
        (x,z),(a,c) = edge
        length = hypot(a-x,c-z)
        dx,dz = street[0]-(x+a)/2,street[1]-(z+c)/2
        distance = hypot(dx,dz)
        angle = (dx*(c-z)-dz*(a-x))/max(.001,distance*length)
        return (1+angle)*min(length,22)**.58/(distance+6)
    shadow = set_precision(poly,0).buffer(.003)
    cut = False
    for wall in sorted(edges(poly),key=facing,reverse=True):
        if not cut and front(b,wall,shadow,top,lot,home):
            cut = True
        else:
            b.wall(*wall[0],*wall[1],0,top,7)


# Local palettes, based on the streets named in the district evidence file.
# These are combinations observed in the neighborhood, never a color survey.
BOCA = dict(homes=(0x88b7b7,0xf0dda9,0xe7e3d7,0xc4c1b9,0xafc6cf,0xe6bea3),
            shops=(0xe8dfc9,0xdbd7cc,0xe3e1dd,0xd8d1b8),
            roofs=(0x97a2a3,0x939d9e,0x92756c,0xb7bdb9,0x887778,0xaf725b),
            trim=(0x52888f,0xa45d46,0x668293,0x7b9287,0xc39255),
            profiles=("gabled","gabled","hipped","flat"))
PORRAS = dict(homes=(0xe7d5b7,0xffeed1,0xe1e2dc,0xecc5a7,0xdce1dc,0xe2dbcc),
              shops=(0xe7caab,0xe8e3d7,0xd2cec3,0xbfcdd1,0xf1ebe3),
              roofs=(0xaf6449,0x955645,0xb9a494,0xb5bcb9,0xb8785a,0xa2aba8),
              trim=(0xb66950,0xab4f45,0x688397,0x759795,0x997d63),
              profiles=("gabled","hipped","flat","hipped","flat"))


def palette_for(row):
    if row["district"] == "San Francisco":
        x,z = row["center"]
        return BOCA if x > 1310 and -2125 < z < -1060 else PORRAS
    return None
