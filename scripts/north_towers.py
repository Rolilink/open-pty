"""Inward detail for the surveyed towers and office wing at Condado del Rey."""
# SPDX-License-Identifier: CC0-1.0


def relief(b, back, span, depth, base, ground, soffit, hi, steps):
    """Fit to each exposed part independently. Never build across recesses or podiums."""
    kind = b.observed["stack"]
    parking = steps <= 5 and kind == "gold"
    office = kind == "cladding"
    inset = kind in ("terrace", "rokas", "condado", "green", "terra")
    b.wall(*back, ground, soffit, 6 if parking else 3)

    def trim(l, r, low, high, ratio, slot):
        lo, up = max(base, low), min(high, soffit)
        if up-lo >= .055 and span*(r-l) > .08:
            # The shell already has deep jambs at both outer edges.
            # Leave a reveal for end fins so their returns never share a
            # face with a jamb after the Blender centimetre quantization.
            left = .045 if l == 0 and r != 1 else span*l
            right = span-.045 if r == 1 and l != 0 else span*r
            b.trim(back, left, right, lo, up, depth*ratio, slot,
                   ends=bool(l or r < 1))

    if parking:
        # Long dark slots between portions of solid concrete facing.
        trim(.01, .35, base, soffit, .97, 7)
        trim(.53, .62, base, soffit, .95, 7)
        trim(.74, .93, base, soffit, .95, 7)
        trim(.93, .99, base, soffit, .88, 5)
    elif office:
        # Blue curtain wall behind thin projecting aluminum bands.
        for i in range(1, max(2, round(span/4))):
            x = i/max(2, round(span/4))
            trim(x-.048/span, x+.048/span, base, soffit, .18, 5)
        trim(.01, .027, base, soffit, .32, 7)
    elif kind == "gold":
        # Pale fins framing four dark vertical slots, with an ochre end return.
        for l, r in ((0, .06), (.21, .34), (.45, .49), (.58, .63), (.76, .855)):
            trim(l, r, base, soffit, .94, 7)
        trim(.875, 1, base, soffit, .995, 5)
        trim(.175, .20, base, soffit, .97, 2)
    elif inset:
        # Leave stacked open bays along one edge. Use broader wall strips on the core.
        trim(.0, .075, base, soffit, .95, 7)
        trim(.32, .41, base, soffit, .96, 5 if kind in ("green","terra") else 7)
        trim(.49, .585, base, soffit, .91, 7)
        trim(.67, .73, base, soffit, .89, 7)
        trim(.85 if kind in ("green","terrace") else .91, 1, base, soffit,
             .97, 5 if kind in ("rokas","green","terra") else 7)
        if kind=="terra":
            trim(.06,.11,base,soffit,.98,5)
            trim(.68,.79,base,soffit,.96,5)
        if kind == "condado":
            trim(.74, .82, base, soffit, .82, 5)
    else:
        raise ValueError("Review the tower form", b.ref)
    for j in range(steps or 1):
        h = hi*j/(steps or 1)
        if h+1.5 <= base or h >= soffit:
            continue
        if parking:
            trim(0, 1, h-.22, h+2.02, .73, 7)
        elif office:
            trim(0, 1, h-.16, h+.16, .997, 2)
        elif kind == "gold":
            trim(0, 1, h-.13, h+.7, .74, 7)
            trim(.06, .19, h+.78, h+1.15, .82, 5 if j == steps-1 else 2)
        elif inset:
            trim(0, 1, h-.13, h+.19, .59 if kind=="rokas" else .81, 2)
            trim(.41, 1, h+.19, h+1.67, .61, 7)
            # Independent handrail and apron keep the deep slab reveal visible.
            if j and kind=="green" and span>6 and h+.99<soffit:
                green_apron(b,back,span,h,depth)
            elif j:
                trim(.075, .32, h+.20, h+.72, .47 if kind=="rokas" else .76, 5 if kind in ("terrace","terra") else 7)
                trim(.075, .32, h+1.04, h+1.14, .65, 6)
    if not parking:
        trim(0, 1, soffit-.58, soffit, .8 if office else .70, 7)

def green_apron(b, back, span, h, depth):
    """Shallow curved guards, recessed inside the mapped edge."""
    from math import hypot
    x,z,a,c=back
    u,v=(a-x)/hypot(a-x,c-z),(c-z)/hypot(a-x,c-z)
    def point(t, front, y):
        along=span*(.075+t*.245)
        reach=depth*(.95-.36*(2*t-1)**2) if front else depth*.26
        return (x+u*along+v*reach,z+v*along-u*reach,h+y)
    for i in range(5):
        l,r=i/5,(i+1)/5
        p,q=point(l,True,.22),point(r,True,.22)
        a,c=point(l,True,.98),point(r,True,.98)
        b.face(2,[p,a,c,q])
        b.face(7,[a,point(l,False,.98),point(r,False,.98),c])
        b.face(4,[p,q,point(r,False,.22),point(l,False,.22)])


def crown(b, polys, h, kind):
    """Use a light top return within the published outer height."""
    from centro_blender import pieces
    rise = min(2.8, h*.035)
    low = h-rise
    for poly in polys:
        inside = list(pieces(poly.buffer(-1.7,join_style="mitre")))
        keep = [p for p in inside if p.area>18 and poly.contains(p)]
        if not keep:
            b.roof(poly,low,1)
            continue
        roof=poly
        for p in keep:
            roof=roof.difference(p)
            b.perimeter(p,low,h-.42,7)
            b.perimeter(p,h-.42,h,5 if kind=="gold" else 2)
            b.roof(p,h,1)
        b.roof(roof,low,1)
    return low


# The following OSM-named blocks are partly or wholly obscured at
# street level. Keep separate, conservative group studies for them.
# No photograph is assigned to an individual unseen building.
INFERRED = {
    "w1274516937": ("Torre II", "rokas", 0xe3d5b2, 0xc0a376),
    "w1274516939": ("Torre IV", "rokas", 0xead9bd, 0xc8a77a),
    "w1312326454": ("Torres de Venecia", "terrace", 0xe4dfd5, 0xcbb7a2),
    "w1322656585": ("Toscana 1", "terrace", 0xe2d2b8, 0xba795f),
    "w1322656586": ("Toscana 2", "terrace", 0xddceb2, 0xba775a),
    "w500733657": ("Toscana 3", "terrace", 0xe3d5bc, 0xc18064),
    "w1322656584": ("Toscana 4", "terrace", 0xe8ddc6, 0xbb755e),
    "w500733672": ("Green Park Torre 400", "green", 0xe5e6da, 0xb7c983),
    "w500733673": ("Green Park Torre 500", "green", 0xe1e3d5, 0xadc182),
    "w1322656588": ("Florencia 4", "terra", 0xe3d7bc, 0xb06250),
    "w1322656590": ("Florencia 1", "terra", 0xe3c9a7, 0xb26751),
    "w1322656591": ("Milan 4", "terra", 0xebd8b4, 0xb36a56),
    "w1322656593": ("Milan 1", "terra", 0xe3d3b4, 0xbc6553),
    "w500733660": ("Milan 3", "terra", 0xe5d3b6, 0xb0745c),
    "w500733661": ("Florencia 3", "terra", 0xead9b9, 0xad5b44),
}


def fallback(b):
    if b.ref not in INFERRED or b.observed:
        return
    label, stack, color, accent=INFERRED[b.ref]
    if b.row["tags"].get("name")!=label:
        raise ValueError((b.ref,"Review group membership"))
    b.observed={"stack":stack}
    b.palette[0]=b.palette[7]=color
    b.palette[5]=accent
    b.palette[3]=0x525962
