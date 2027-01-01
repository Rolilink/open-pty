"""Small building components for the street studies. Dimensions are illustrative."""
# SPDX-License-Identifier: CC0-1.0
from math import hypot, isfinite
from warnings import catch_warnings, filterwarnings
from shapely import Polygon, set_precision
from shapely.ops import orient
from centro_blender import pieces, number

HOMES = {"house", "residential", "terrace", "detached", "semidetached_house"}
HALLS = {"warehouse", "industrial", "commercial", "retail", "workshop", "garage", "garages"}
OPEN = {"roof", "carport", "estacion_de_gasolina", "pavilion"}


def roof_rectangle(poly):
    # GEOS may report a floating point flag when testing axis-aligned
    # candidates. Check the chosen rectangle before using it as a ridge.
    with catch_warnings():
        filterwarnings("ignore",message=".*encountered in oriented_envelope",category=RuntimeWarning)
        rect = set_precision(poly,0).convex_hull.minimum_rotated_rectangle
    if (not rect.is_valid or not isfinite(rect.area) or rect.area<=0
            or rect.area+.001<poly.area or not rect.buffer(.002).covers(set_precision(poly,0))):
        raise ValueError("Invalid roof support")
    return rect


def edges(poly):
    p = orient(poly, sign=1)
    for ring in [p.exterior, *p.interiors]:
        yield from zip(ring.coords, ring.coords[1:])


def shade(b, poly, h, base, rim=7):
    # Do not turn an open canopy into an enclosed little building.
    lip = min(.46, (h-base)*.18)
    b.perimeter(poly, h-lip, h, rim)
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


def front(b, wall, poly, top, recipe, home, district=None):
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
    if district in (EXPO,CENTRAL) and not home:
        # Shutters, separate shop openings and a rolled metal edge. All
        # additions fit between the cut line and the mapped frontage.
        if recipe%5 in {1,2,4}:
            for i in range(bays):
                if (i+recipe)%3==1:
                    continue
                x1,x2=i*width+.155,(i+1)*width-.155
                if x2-x1<.56:
                    continue
                b.trim([*r,*s],x1,x2,.03,sill-.36,depth*.22,1)
                for j in range(4):
                    y=.28+j*(sill-.69)/4
                    b.trim([*r,*s],x1,x2,y,y+.037,depth*.33,6)
        if top>=sill+.76:
            b.trim([*r,*s],.04,run-.04,sill+.22,sill+.52,depth-.017,5)
    if district in BELLA and run>=2.31:
        # Recessed screens and louvres on mixed streets. The cut itself
        # determines clearance, including on narrow, diagonal garden lots.
        edge=[*r,*s]
        if home:
            if recipe%5 in {1,3} and width>1.03:
                x1,x2=door*width+.121,(door+1)*width-.121
                for j in range(3):
                    y=1.082+j*.183
                    b.trim(edge,x1,x2,y,y+.046,min(depth-.017,.163),2)
            if recipe//7%3 and depth>.357:
                b.trim(edge,.03,run-.03,sill-.45,sill-.355,depth-.023,1)
        else:
            n=min(4,max(2,round(run/4.32)))
            for j in range(n):
                a,c=run*j/n+.074,run*(j+1)/n-.074
                y=sill-.843
                b.trim(edge,a,c,y,y+.432,depth-.063,5 if (j+recipe)%3 else 2)
                if (recipe+j)%4==1:
                    for i in range(3):
                        u=a+.081+i*(c-a-.204)/3
                        b.trim(edge,u,u+.036,.126,y-.036,depth-.073,2)
            if recipe%4==1 and depth>.276:
                b.trim(edge,.01,run-.01,.035,.17,depth-.012,1)
    if not home or recipe % 3:
        # A shaded front, with a narrow near edge and solid side returns.
        b.trim([*r,*s],0,run,sill-.32,sill-.06,depth-.04,5,False)
    return True


def school_roof(b,p,eave,peak):
    # The conventional single ridge lands in the open court of this school.
    # Follow the centres of the four wings instead. Triangulate the outer
    # slope and the slope draining towards the court independently.
    from shapely import constrained_delaunay_triangles
    ridge=Polygon([(-1505,-577.62),(-1496.81,-615.96),
                   (-1459.43,-607.58),(-1468.19,-569.34)])
    assert len(p.interiors)==1 and p.covers(ridge.exterior)
    inside=Polygon(ridge.exterior,p.interiors)
    outside=Polygon(p.exterior,[ridge.exterior])
    assert inside.is_valid and outside.is_valid and abs(inside.area+outside.area-p.area)<.001
    points=set(ridge.exterior.coords)
    for wing in (inside,outside):
        for tri in pieces(constrained_delaunay_triangles(wing)):
            abc=list(orient(tri,sign=-1).exterior.coords)[:-1]
            b.face(1,[(x,z,peak if (x,z) in points else eave) for x,z in abc])


def build_small(b, poly, h, tags, district):
    """One cap per true footprint. Keep the street cut on a solid, unobstructed side."""
    kind = b.kind
    if kind in OPEN or (district in (EXPO,CENTRAL) and kind=="train_station"):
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
        rect = roof_rectangle(poly)
        narrow = rect.area / max(hypot(a[0]-c[0],a[1]-c[1])for a,c in edges(rect))
        # On a concave lot the notional ridge can miss the entire footprint.
        # Leave such estimates flat rather than lower the mapped peak.
        if narrow >= 1 and (poly.covers(rect.centroid) or tags.get("roof:shape")):
            height = min(number(tags.get("roof:height")) or (.65+.09*(lot//29%7)),
                         narrow*.15,h*.21)
            top = h-height
            # Keep exact intersection points until export. Early centimetre
            # snapping can turn a ridge endpoint into two opposing return walls.
            roof = set_precision(poly,0) if b.precise_ridge else poly
            if b.ref=="r17620065":
                school_roof(b,roof,top,h)
            else:
                b.pitch(roof,shape,top,h)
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
        if not cut and front(b,wall,shadow,top,lot,home,district):
            cut = True
        else:
            # A low plinth ties the opaque return to the slope.
            if district in (EXPO,CENTRAL,*BELLA) and top>1.21 and lot%4:
                b.wall(*wall[0],*wall[1],0,.31,5 if lot%3 else 1)
                b.wall(*wall[0],*wall[1],.31,top,7)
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


ESTE = dict(homes=(0xf2e2cc,0xe4dac8,0xf2e8d8,0xd7b896,0xf1eadd,0xe8d6bb),
            shops=(0xc9c6bf,0xf3f1e9,0xc3c2bf,0xe0e4e3,0xece4d6),
            roofs=(0xb77451,0x994a36,0xa25a42,0xb4af9e,0xb9684e,0xd3c3af),
            trim=(0x975139,0x805846,0xa47049,0x75857c,0x878379),
            profiles=("hipped","gabled","hipped","flat","hipped","gabled"))
ESTE_WEST = dict(homes=(0xe7dfd3,0xd2b194,0xc3c3ba,0xdecbb6),
                 shops=(0xcccac2,0xbfc5c6,0xe1deda,0xcacbc9,0xdde1e0,0xd9d6cd),
                 roofs=(0xb5b7b6,0x9cabad,0xc5c3b7,0xb5b7bb,0x8d9297,0xbc9f8c),
                 trim=(0x616e79,0x846d58,0x718a92,0x697884,0xc4b79d),
                 profiles=("flat","gabled","flat","hipped"))


# Calidonia's northern showrooms and small shops along the older grid.
EXPO = dict(homes=(0xefdfbd,0xe2d9c7,0xf1eadd,0xdebca3,0xe2b88e,0xe5d5b0),
            shops=(0xdedacd,0xe8e8dc,0xc8c8c2,0xced4d9,0xe0d5c8,0xe2e4dd),
            roofs=(0x9b5c40,0xc07c53,0xa78f7e,0x8c9498,0xa75d3b),
            trim=(0x9c5038,0x71695e,0x527882,0x336896,0x676e75,0xad8b77),
            profiles=("hipped","flat","gabled","hipped","flat"))
CENTRAL = dict(homes=(0xe0c593,0xe4d3b4,0xb19782,0xddcbb7,0xf3e7cb,0xcf9475),
               shops=(0xd7c4a2,0xcac7b9,0xe5d3b7,0xbfbab2,0xe3dfcf,0xded6c8),
               roofs=(0x93513c,0x828787,0xa6a4a1,0xc7beac,0x9a8975),
               trim=(0x668784,0x937757,0x763e34,0x984e40,0x4b6582,0x889899),
               profiles=("flat","flat","gabled","hipped"))


# Bella Vista. Use low homes along the garden streets, mixed retail along
# the diagonal of Vía España and service sheds towards Transístmica.
GARDEN = dict(homes=(0xe3c49a,0xe2d5c1,0xece7db,0xe2b883,0xd4d4bc,0xe4d5ba),
              shops=(0xdadacb,0xe1e2dd,0xe4ceaf,0xeae6de,0xd1d6d5),
              roofs=(0xb16543,0xb1a392,0xaa5a38,0xc37652,0x9b5340),
              trim=(0xa45641,0x766453,0x708687,0x4b7972,0xa17758),
              profiles=("hipped","gabled","flat","hipped","hipped"))
ESPANA = dict(homes=(0xf1ebdf,0xe5dfd0,0xe7d4ad,0xced0c6,0xd5c3a1),
              shops=(0xe6e0d4,0xd7dbdb,0xe7e2d8,0xbebfbb,0xd5c29e,0xe3ded3),
              roofs=(0xb7b5ab,0xb4c0c2,0xa4a7a4,0xaf7652,0x95958e),
              trim=(0xb56442,0x324a55,0x68858d,0x336a87,0xb3a887,0x576566),
              profiles=("flat","hipped","flat","gabled"))
SERVICE = dict(homes=(0xe1d6c6,0xc7c7b9,0xe3e1cc,0xe1dfcf,0xe9d7b3),
               shops=(0xc3c7c8,0xd3d6d6,0xdcd2c1,0xe7e7db,0xd7cdc1),
               roofs=(0x94a0a6,0xabb2b3,0xc1c0b8,0x898d90,0xb9a99f),
               trim=(0x995149,0x566e84,0x74818a,0x406e89,0x767471),
               profiles=("flat","gabled","flat","flat","hipped"))
BELLA=(GARDEN,ESPANA,SERVICE)


# Curundú street samples. Corrugated workshop roofs and painted masonry
# alternate with smaller sheltered entries. Colors are estimates.
CURUNDU = dict(homes=(0xe9d2a0,0xe1daba,0xf0e7dc,0xb2c9c6,0xdbc6a7,0xc2cdd2),
               shops=(0xdfddd2,0xc2c6c4,0xaaaead,0xe4ded1,0xeae6d9,0xc5d0d0),
               roofs=(0x797f82,0x9ca09e,0x965d4d,0xa8a69e,0x6c7c84),
               trim=(0x3c606c,0xc39c4f,0x5d5848,0x8b6453,0x7d8486,0x437266),
               profiles=("flat","gabled","gabled","flat","hipped","gabled"))


LOCERIA = dict(homes=(0xede1cd,0xe7d9bb,0xe0dfd4,0xc8d4ce,0xeae2de,0xd8c7b8),
               shops=(0xdfded7,0xe7e1dc,0xbdc3c2,0xd0d4d5,0xbbbeba,0xd5d5ca),
               roofs=(0x9a5546,0xb16b55,0x965247,0x777e7f,0xa0a198),
               trim=(0x36494c,0xac7856,0x616365,0x506679,0x88766b,0x4b575b),
               profiles=("hipped","gabled","gabled","flat","hipped","hipped"))


DORADO = dict(homes=(0xedddc8,0xe1d9c7,0xe7e7de,0xd0c4a8,0xc9d4d5,0xe1cdba),
              shops=(0xd9d2c7,0xd9d9d0,0xe2d3b3,0xdfdad2,0xc5bcb6,0xbebfbf),
              roofs=(0x965743,0x985c4d,0x763e36,0x8e8477,0x766f66,0xaeb4b0),
              trim=(0x38586c,0x815c45,0x4f5d62,0xa65345,0x9e723b,0x55656a),
              profiles=("hipped","gabled","gabled","flat","hipped","hipped"))


INGENIO = dict(homes=(0xe2cfb0,0xebe1c9,0xe1ddd4,0xf2eddf,0xbecece,0xd1d0bf),
               shops=(0xd6d4cb,0xcacac1,0xc6b9aa,0xdcded5,0xc2beb0,0xe0d6b9),
               roofs=(0x884c42,0xb67053,0xa96752,0xa5a29d,0x868282,0x937361),
               trim=(0x455864,0xaa6a50,0xb3875c,0x8b8374,0x868c8b,0x5a6457),
               profiles=("hipped","flat","hipped","gabled","gabled","hipped"))


NORTE = dict(homes=(0xeee1bf,0xf1e4d3,0xede0b2,0xcecbd0,0xdbcabc,0xe8ece3),
             shops=(0xdbded8,0xe9dfd0,0x969e9c,0xd6cbc5,0xaf8068,0xd2d5d1),
             roofs=(0x7a5044,0xa66050,0x86564e,0x978f79,0xaeb2b0,0xb6a49a),
             trim=(0x55606b,0xac7551,0xb89e67,0x794f43,0x4a6b65,0x917e6c),
             profiles=("hipped","hipped","gabled","gabled","flat","hipped"))


CONDADO = dict(homes=(0xecdfce,0xe6ccb0,0xdcb89a,0xe6ddcb,0xe3ddc2,0xe4d4bf),
               shops=(0xe4e2d9,0xcaccc5,0xeaece6,0xd7d3c8,0xc0bdb5,0xd1cac0),
               roofs=(0xc6926f,0xab6653,0xb7816b,0xb1b5ae,0x8e7062,0x9b7765),
               trim=(0xae604d,0x737e7e,0x7c9499,0xa98a61,0x9d6a5a,0x647388),
               profiles=("hipped","gabled","flat","gabled","hipped","flat"))


PUEBLO = dict(homes=(0xeadcc6,0xead1a6,0xdfddd2,0xe9d9be,0xe1c3a5,0xcfb5a9,0xd0dcca,0xece7d2),
              shops=(0xe4ded1,0xc3d0cd,0xddd5c8,0xccd1c7,0xe7e8df,0xd5cabe),
              roofs=(0xa65a43,0xa56852,0xa6a9a7,0x945b49,0x958179,0xb4785e,0x925843,0x9aa7a5),
              trim=(0xa66e52,0x8c9894,0x7c8590,0x998574,0xbfb8a2,0x898b7d,0x718c86),
              profiles=("hipped","gabled","flat","gabled","hipped","flat"))


MIGUELITO = dict(homes=(0xdfd6bb,0xd4ba96,0xdfc7b0,0xa9c5bb,0xc4d8bf,0xb7c6ca,0xc99876,0xe4ddca),
                 shops=(0xd6d8d3,0xd5caba,0xc6d5d0,0xb7cbbb,0xc0cbd6,0xd9d6c3),
                 roofs=(0x755849,0x855a48,0x7e7671,0x9d9a90,0x815145,0xaa735c,0x797e78,0x938982),
                 trim=(0x7b5544,0x726660,0x51817d,0x5f766b,0x986a53,0x627386,0x9c896c),
                 profiles=("hipped","gabled","flat","gabled","hipped","flat"))


RIO_WEST = dict(homes=(0xeddec6,0xe9cbaf,0xdccbb1,0xbdc7b4,0xd1c69f,0xe2c3a2,0xcdd5c4,0xe8dbc5),
                shops=(0xdedad3,0xd6d3cb,0xc0c8c4,0xddd6c8,0xbdc3c4,0xe3dad3),
                roofs=(0xa9644d,0x9f5640,0x8e6357,0x928b7f,0x8c918e,0x83635a,0x9e7360,0xb1775a),
                trim=(0xa45642,0x667685,0x818a70,0x638084,0xb99f6e,0x85634e,0xb47864),
                profiles=("gabled","hipped","flat","gabled","hipped","gabled"))


RIO_EAST = dict(homes=(0xdfd4bc,0xe1dbcb,0xd6c8b1,0xc6d5ca,0xdbbba3,0xc6cfce,0xebdebf,0xf0e3d0),
                shops=(0xdadbd6,0xd3ccba,0xd0d6d9,0xcfba9a,0xcdd3ce,0xc9cdc9),
                roofs=(0x97807a,0x9da4a3,0xadb0af,0xa65f4e,0x778695,0x846b64,0xc6bcb0),
                trim=(0xaa5a4e,0x45706d,0x517895,0x998060,0x826e60,0x73977d),
                profiles=("hipped","gabled","flat","gabled","hipped","flat"))


LEFEVRE = dict(homes=(0xded1b9,0xe2dfd6,0xbbd3d4,0xddb4a2,0xe1d7bc,0xd1d8c5,0xd5c0ad,0xe7dbc6),
               shops=(0xd9d7c9,0xd1dbdc,0xbfbfb5,0xe4cca8,0xe1d293,0xc6ccca),
               roofs=(0xac6451,0xb37357,0xa5a198,0x818f9a,0xb9b7b5,0xa77460,0x9aa5ac,0x875648),
               trim=(0xad5547,0xb07348,0x557d83,0x556e93,0x998260,0x80817e),
               profiles=("gabled","hipped","flat","gabled","flat","hipped"))


# The street registers describe the reference samples. Material and roof
# variants apply only to untagged properties on a procedural pass.
DISTRICT_PALETTES = {
    "amelia": dict(
        homes=(0xe0c3a3,0xe4dcbf,0xe4dcd2,0xc4cdbb,0xc1d8d7,0xddae95,0xe2ca99,0xc8c6bc),
        shops=(0xded9ca,0xdadad2,0x9dabaf,0xb7c4cb,0xcac4ad,0xbad2c9),
        roofs=(0x8b6657,0x895645,0xa78269,0x828583,0x88655c,0x9e8572,0x7b8284,0x9d917d),
        trim=(0x666251,0x725b47,0x706b63,0x478780,0x548196,0x907558,0x8a664e),
        profiles=("gabled","hipped","flat","gabled","hipped","gabled","flat")),
}


def palette_for(row):
    if row.get("neighborhood") in DISTRICT_PALETTES:
        return DISTRICT_PALETTES[row["neighborhood"]]
    if row.get("neighborhood")=="parque-lefevre":
        return LEFEVRE
    if row.get("neighborhood")=="rio-abajo-este":
        return RIO_EAST
    if row.get("neighborhood")=="rio-abajo-oeste":
        return RIO_WEST
    if row.get("neighborhood")=="victoriano-lorenzo":
        return MIGUELITO
    if row.get("neighborhood")=="pueblo-nuevo":
        return PUEBLO
    if row.get("neighborhood")=="condado-sur":
        return CONDADO
    if row.get("neighborhood")=="betania-norte":
        return NORTE
    if row.get("neighborhood")=="betania-centro":
        return INGENIO
    if row.get("neighborhood")=="el-dorado":
        return DORADO
    if row.get("neighborhood")=="betania-sur":
        return LOCERIA
    if row.get("neighborhood")=="curundu-ancon":
        return CURUNDU
    if row.get("neighborhood")=="bella-vista":
        x,z=row["center"]
        if z < -2610 and x < -301:
            return SERVICE
        if abs(x+.621*z+1634) < 175 or row["tags"]["building"] in ("office","retail"):
            return ESPANA
        return GARDEN
    if row.get("neighborhood")=="calidonia":
        return EXPO if row["center"][1]<240 else CENTRAL
    if row["district"] in {"Parque Lefevre","Juan Díaz"}:
        return ESTE_WEST if row["center"][0] < 4610 else ESTE
    if row["district"] == "San Francisco":
        x,z = row["center"]
        return BOCA if x > 1310 and -2125 < z < -1060 else PORRAS
    return None
