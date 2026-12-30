"""Observed street profiles east of Obarrio, scoped to their OSM parents.

See evidence/streets/callecincuentafrontenac.json. The west gallery of
the building tagged as a church is visible. The street entrance remains
illustrative. The separate parish site and lower neighbor are excluded.
"""
# SPDX-License-Identifier: CC0-1.0
from shapely import Point, LineString
from shapely.ops import split
from shapely.geometry.polygon import orient
from centro_blender import Builder
from calle50_west import spans, grid
from calle50_central import ribbon

FRONT,STORE,CHURCH = 'w227992362','w1433563271','w1286594653'
AUTO,ROOF,FACE,EDGE,DARK,PANE,SMOKE,METAL,STONE,ACCENT,STEP,PLASTER,LOW = range(13)
TINT,RAIL,BASE = 13,14,15
# Body, trim, glazing, mullions, highlight, accent.
WALLS = {
    FRONT:(0x355771,0xf2efe6,0x307797,0x315469,0x619ca5,0x1f4964),
    STORE:(0x797778,0x615b55,0x5c716f,0x414d4f,0x494c4b,0xb53e32),
    CHURCH:(0xf1eee5,0xfefdf6,0x94b3b1,0x3a3c3e,0x4d605e,0xd8d4cc),
}


def finishes(m):
    if m.ref not in WALLS:
        return
    wall,edge,glass,frame,tint,accent=WALLS[m.ref]
    roof=edge if m.ref!=STORE else 0x89837c
    m.palette=[wall,roof,wall,edge,0x343c43,glass,0x243642,frame,0x918578,
               accent,0xb4aca1,wall,m.palette[12],tint,0xe0e3de,0x635f60]


def depth(r):
    if r.m.ref==STORE:
        return 5.57
    if r.m.ref==CHURCH:
        return 3.05
    return 2.071 if r.length>7 else 1.53


def split_roof(m,p,h):
    # The broad roof shades an upper gallery while the back wing has
    # a lower eave with exposed supports. Position the roof step near the
    # notch visible in plan. Do not move the outer wall or the mapped peak.
    def seam_point(t):
        return 1131.47+t,-2386.28-.19*t
    seam=LineString([seam_point(-8),seam_point(46)])
    upper,lower=sorted(split(p,seam).geoms,key=lambda q:q.centroid.y)
    low=7.66
    walls=[]
    for part,cap in ((upper,h),(lower,low)):
        m.roof(part,cap,ROOF)
        ring=list(orient(part,sign=1).exterior.coords)
        for a,b in zip(ring,ring[1:]):
            if seam.distance(Point(*a))<.005 and seam.distance(Point(*b))<.005:
                if part is upper:
                    Builder.wall(m,*a,*b,low,cap,FACE)
            else:
                walls.append((*a,*b,0,cap))
    return walls


def glass_return(m,a,b,h):
    # Fold the glass around the narrow jogs between wide curtain bays.
    for y,cap,mat in ((0,3.046,TINT),(3.046,3.226,EDGE),(h-.54,h-.232,DARK),
                      (h-.232,h,EDGE)):
        Builder.wall(m,*a,*b,y,cap,mat)
    for k in range(4):
        lo=3.226+3.117*k
        head=min(lo+3.117,h-.54)
        Builder.wall(m,*a,*b,lo,head-.068,PANE)
        Builder.wall(m,*a,*b,head-.068,head,ACCENT)


def glass_ends(r,a,b,h):
    for x,z in ((0,a),(b,r.length)):
        r.quad(x,z,.0,3.05,0,BASE)
        r.quad(x,z,3.05,3.224,0,EDGE)
        r.quad(x,z,3.224,h-.455,0,ACCENT)
        r.quad(x,z,h-.455,h-.18,0,DARK)
        r.quad(x,z,h-.18,h,0,EDGE)


def frontenac(r,a,b,d,h):
    # The stepped walls are separate OSM edges. Recess the glazing
    # behind a folded metal eave on each edge, including the returns.
    x=round(r.a)
    entry=x==45 and r.b<-1364
    dark=x in (37,55,60)
    recess=.878 if dark else .623
    r.sill(a+.025,b-.029,3.047,3.25,.036,d-.029,EDGE)
    r.sill(a+.032,b-.044,2.953,3.064,.049,d-.041,METAL)
    r.sill(a+.018,b-.026,h-.54,h-.143,.074,d-.056,DARK)
    r.sill(a+.024,b-.035,h-.268,h-.014,.018,d-.033,EDGE)
    if entry:
        w=(a+b)*.5
        for u,v in ((a,w-1.52),(w+1.52,b)):
            r.quad(u,v,.164,3.021,.811,TINT)
            grid(r,u,v,.23,2.982,.644,3,1,METAL,.09)
        for t in (w-1.569,w+1.38):
            r.sill(t,t+.175,.05,3.072,.217,d-.11,ACCENT)
        r.quad(w-1.493,w+1.476,.016,3.088,d-.118,SMOKE)
        grid(r,w-1.483,w+1.454,.022,2.974,d-.241,2,1,EDGE,.092)
        r.sill(w-1.918,w+1.913,2.476,2.739,.039,d-.042,EDGE)
        r.sill(w-1.754,w+1.772,2.432,2.516,.143,d-.057,DARK)
    else:
        ribbon(r,a+.036,b-.039,.474,3.05,d-.239,1.72,TINT)
        r.sill(a+.021,b-.042,.039,.51,.388,d-.03,BASE)
        if b-a>6:
            r.sill(a+.292,a+.623,.081,3.027,.259,.845,DARK)
    # The mirrored curtain wall spans four floors. Deep blue glass and
    # narrow shadow joints vary only at corners and the recessed bays.
    r.quad(a+.015,b-.019,3.182,h-.43,recess,ACCENT if dark else PANE)
    num=max(3,round((b-a)/1.64))
    for i,(u,v) in enumerate(spans(a+.038,b-.037,num)):
        if (i+x)%4==1:
            r.quad(u+.023,v-.026,3.266,h-.4,recess-.032,PANE if dark else TINT)
        r.sill(u+.002,u+.052,3.18,h-.368,recess-.124,recess+.064,METAL,False)
    for k in range(1,4):
        y=3.2+k*3.117
        r.sill(a+.035,b-.038,y-.046,y+.067,recess-.149,recess+.083,ACCENT)
    for u in (a+.018,b-.173):
        r.sill(u,u+.147,3.227,h-.423,.151,recess+.279,ACCENT)


def store(r,a,b,d,h):
    # The short face looks toward Calle 50. The screen drops at the
    # viewer's left and stops well before the gray street corner.
    front=round(r.a)==524
    long=r.length>40
    w=b-a
    r.sill(a+.025,b-.021,4.257,h-.031,1.174,d-.055,FACE)
    r.sill(a+.023,b-.035,4.04,4.431,.053,d-.031,EDGE)
    r.sill(a+.021,b-.033,3.974,4.125,.021,.235,BASE)
    if not (front or long):
        r.sill(a+.034,b-.019,.055,4.174,.326,d-.179,FACE)
        r.quad(a+.46,a+.68*w,.155,3.772,.193,BASE)
        grid(r,a+.48,a+.68*w,.19,3.69,.081,1,16,EDGE,.085)
        return
    # Keep the glazed showroom and the deeper shaded drive separate.
    end=a+.451*w if front else b-.298*w
    i,j=(a,end) if front else (end,b)
    p,q=(end,b) if front else (a,end)
    ribbon(r,i+.03,j-.043,.163,4.128,d-.203,1.7,PANE,RAIL)
    r.sill(i+.021,j-.023,3.257,3.378,d-.394,d-.108,RAIL)
    r.sill(p+.041,q-.032,.023,4.158,d-.514,d-.032,BASE)
    for u,v in spans(a,b,max(3,round(w/7.1))):
        r.sill(u+.048,u+.332,.054,4.191,1.136,1.536,FACE)
        if front:
            # Sloping struts fix the outer visor to the gray wall.
            t=u+.519
            r.m.face(DARK,[(*r.pt(t,.146),4.298),(*r.pt(t+.096,.146),4.298),
                           (*r.pt(t+.091,.906),6.39),(*r.pt(t,.906),6.39)])
    left,right=(a+w*.207,b-.076) if front else (a+w*.047,b-w*.134)
    # Fins are individually extruded and separated by open joints.
    for i,j in spans(left,right,round((right-left)/.271)):
        low=4.392 if front and i>a+w*.806 else 8.453
        r.sill(i+.017,j-.069,low,h-.047,.059,1.206,ACCENT)
        r.quad(i+.024,i+.049,low+.036,h-.068,.041,EDGE)
    r.sill(left+.079,right-.103,8.39,8.52,.406,1.234,ACCENT)


def gallery_ends(r,a,b,h):
    for i,j in ((0,a),(b,r.length)):
        r.quad(i,j,0,4.928,0,FACE)
        r.quad(i,j,4.928,5.183,0,EDGE)
        r.quad(i,j,5.183,h-.39,0,TINT)
        r.quad(i,j,h-.39,h,0,EDGE)


def gallery_rail(r,a,b,y,z,top):
    # Horizontal light rails and intermittent posts, clear of both the
    # parapet and the wall. Slender V supports carry the upper roof.
    for k in range(7):
        v=y+.085+k*.119
        r.sill(a+.035,b-.049,v,v+.062,z,z+.094,RAIL)
    for i,j in spans(a,b,round((b-a)/1.93)):
        r.sill(i+.076,i+.153,y-.033,y+.886,z+.046,z+.168,EDGE)
    if top:
        for i,j in spans(a,b,max(2,round((b-a)/4.64))):
            c=(i+j)/2
            for s in (-1,1):
                t=c+s*.803
                r.m.face(RAIL,[(*r.pt(c-.076,z+.218),y-.037),(*r.pt(c+.079,z+.218),y-.037),
                               (*r.pt(t+.094,z+.218),9.376),(*r.pt(t-.091,z+.218),9.376)])
                r.m.face(FACE,[(*r.pt(c+.079,z+.218),y-.037),(*r.pt(c+.079,z+.388),y-.037),
                               (*r.pt(t+.094,z+.388),9.376),(*r.pt(t+.094,z+.218),9.376)])


def church(r,a,b,d,h):
    x=round(r.a)
    short=h<8
    west=x in (1130,1133)
    street=x==1126
    # No identity is inferred for this OSM church outline. The entrance
    # toward the avenue is an estimate behind fencing. The long rails,
    # overhang and terrace are best seen from the side street.
    if not west and not street:
        r.sill(a+.037,b-.036,.02,h-.021,.508,d-.031,FACE)
        for i,j in spans(a+.56,b-.57,6):
            r.quad(i+.43,j-.61,3.264,4.736,.435,TINT)
            grid(r,i+.46,j-.65,3.281,4.711,.323,2,1,EDGE)
        r.sill(a+.058,b-.078,5.17,5.45,.041,.775,EDGE)
        return
    w=b-a
    r.sill(a+.036,b-.039,2.466,2.922,.639,d-.056,FACE)
    r.sill(a+.061,b-.056,4.287,5.022,.702,d-.067,FACE)
    r.sill(a+.051,b-.046,4.928,5.183,.167,d-.045,EDGE)
    r.sill(a+.031,b-.042,h-.403 if not short else h-.243,h-.017,.024,d-.047,EDGE)
    if short and west:
        # The open return exposes the independent roof brackets below.
        r.sill(a+.042,b-.043,h-.283,h-.145,.083,d-.09,BASE)
    if street:
        t=(a+b)*.5
        r.quad(t-2,t+2,.018,2.489,d-.243,SMOKE)
        for c in (t-2.026,t,t+1.814):
            r.sill(c,c+.208,.032,2.538,1.245,d-.146,METAL)
        for u,v in ((a,t-1.994),(t+1.989,b)):
            r.sill(u+.02,v-.029,.046,2.539,.976,d-.092,FACE)
    else:
        r.sill(a+.054,b-.039,.025,2.483,1.686,d-.06,FACE)
        for i,j in spans(a,b,max(3,round(w/4))):
            r.sill(i+.08,i+.371,.015,2.524,1.017,1.812,FACE)
        if not short:
            r.sill(a+w*.39,b-.068,2.487,2.622,.186,1.899,DARK)
    for i,j in spans(a,b,max(2,round(w/(3.97 if short else 4.7)))):
        left,right=i+.262,j-.314
        r.sill(i+.043,left+.068,2.883,4.363,.761,d-.065,FACE)
        r.sill(right-.036,j-.034,2.898,4.332,.768,d-.078,FACE)
        ribbon(r,left,right,2.871,4.331,1.068,1.13,TINT if short else PANE,EDGE)
        r.sill(left-.087,right+.078,2.814,2.956,.614,1.203,EDGE)
    gallery_rail(r,a,b,5.138,.192,False)
    r.quad(a+.082,b-.061,5.114,7.519,d-.143,FACE if not short else SMOKE)
    for i,j in spans(a,b,max(2,round(w/5))):
        r.quad(i+.314,j-.409,5.344,6.872,d-.213,TINT)
        r.sill(i+.038,i+.184,5.118,7.309,1.822,d-.079,FACE)
    if short:
        for i,j in spans(a,b,round(w/.814)):
            r.sill(i+.069,i+.163,h-.518,h-.294,.051,d-.371,BASE)
        return
    r.sill(a+.039,b-.042,7.033,7.286,.114,d-.071,EDGE)
    r.quad(a+.06,b-.061,7.275,h-.32,d-.209,SMOKE)
    gallery_rail(r,a,b,7.247,.136,True)


def decorate(r,a,b,d,dy,top,n):
    if r.m.ref==FRONT:
        frontenac(r,a,b,d,top)
    elif r.m.ref==STORE:
        store(r,a,b,d,top)
    elif r.m.ref==CHURCH:
        church(r,a,b,d,top)
    else:
        raise ValueError(r.m.ref)
