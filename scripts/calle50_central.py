"""Calle 50 between Galería 50 and Banco Pichincha.

Surveyed sides are keyed to the exposed OSM wall. Positive depths
are inside its own lot. The register at evidence/streets/callecincuentacentro.json
identifies direct views and the limits of each reconstruction.
"""
# SPDX-License-Identifier: CC0-1.0
from math import cos, sin, pi
from calle50_west import spans, grid

GALERIA,TOVA,ESQUINA = 'w383673784','w383647797','w383673788'
GLASS,ANNEX,MADISON,BANK = 'w383673793','w383673792','w383679710','w383673789'
AUTO,ROOF,FACE,EDGE,DARK,PANE,SMOKE,METAL,STONE,ACCENT,STEP,PLASTER,LOW = range(13)
TILE,SCREEN,BASE = 13,14,15
# Body, cap, accent, glazing, mullions, lower facing.
WALLS = {
    GALERIA:(0x333435,0x27282b,0x6ea597,0x639795,0x191c21,0x373538),
    TOVA:   (0xeedbc6,0xfff5e2,0xba7355,0x485556,0x413732,0xb17c62),
    ESQUINA:(0xf3ece1,0xe6e1d9,0xb43137,0x4782a0,0x283035,0xc88e63),
    GLASS:  (0xceccc5,0xf9f6ec,0x689fba,0x417890,0x3a474e,0xb4b0ac),
    ANNEX:  (0xefece6,0xfff9ef,0x5ab590,0x485563,0xa5aeb2,0x287077),
    MADISON:(0xb75c4e,0x242729,0x9b493c,0x4e4f56,0x222426,0x302826),
    BANK:   (0xf3efe5,0x294660,0xf2cb53,0x596471,0x2b3543,0xe2a12e),
}


def finishes(m):
    if m.ref not in WALLS:
        return
    body,cap,accent,glass,frame,base=WALLS[m.ref]
    roof=0xb95c35 if m.ref==TOVA else m.palette[1]
    m.palette=[body,roof,body,cap,0x39393d,glass,0x253338,frame,0x938578,
               accent,0xb1a99d,body,m.palette[12],0xb95c35,0x28313a,base]


def depth(r):
    if r.m.ref==ANNEX and r.base:
        return 1.17
    return {GALERIA:2.73,TOVA:2.78,ESQUINA:2.74,GLASS:2.21,ANNEX:1.99,
            MADISON:2.68,BANK:3.42}[r.m.ref]


def ribbon(r,a,b,y,h,p,pitch=1.39,mat=PANE,frame=METAL):
    r.quad(a,b,y,h,p,mat)
    grid(r,a,b,y+.014,h-.014,p-.098,max(2,round((b-a)/pitch)),1,frame,.068)


def lobby(r,a,b,d,h,step=4.15,width=.29):
    # A shaded wall behind a colonnade. The sidewalk follows the DEM.
    x=d-.161
    r.quad(a,b,.012,h,x,SMOKE)
    grid(r,a,b,.02,h-.04,x-.116,max(2,round((b-a)/1.56)),1,METAL)
    r.sill(a+.022,b-.028,h-.44,h-.297,x-.184,x-.012,METAL,False)
    n=max(2,round((b-a)/step))
    for i in range(1,n):
        t=a+(b-a)*i/n
        r.sill(t-width/2,t+width/2,0,h+.025,d*.27,d*.27+.32,FACE)


def quiet(r,a,b,d,dy,h,n):
    # Rear openings are estimated. No feature from a main façade is
    # copied here simply because an orthogonal wall is also exposed.
    for j in range(n):
        y=r.base+j*dy
        for i,(u,v) in enumerate(spans(a,b,max(1,round((b-a)/5.3)))):
            r.sill(u+.024,v-.023,y+.024,y+.97,.29,d-.071,FACE,False)
            r.sill(u+.016,v-.015,y+dy-.51,y+dy-.024,.319,d-.08,FACE,False)
            r.sill(u+.019,u+.52,y+.94,y+dy-.49,.311+i%2*.02,d-.061,FACE)
            r.sill(v-.71,v-.018,y+.953,y+dy-.48,.33,d-.068,FACE)
            ribbon(r,u+.51,v-.69,y+.96,y+dy-.504,d-.161,1.37)
    r.sill(a+.043,b-.041,h-.25,h-.02,.108,.51,EDGE)


def gallery(r,a,b,d):
    # The black sides have slots. The two middle boxes have their own
    # jambs, sill and cap. The top strip is set back again.
    w=b-a
    l,z=a+w*.27,b-w*.247
    lobby(r,a,b,d,3.28,5.4)
    for u,v in ((a,l),(z,b)):
        r.sill(u+.023,v-.021,.05,3.27,.32,d-.031,FACE,False)
        r.quad(u+.22,v-.22,.191,2.88,.249,SMOKE)
        grid(r,u+.24,v-.24,.202,2.87,.142,3,1,DARK)
        r.sill(u+.018,v-.022,3.26,4.48,.293,d-.049,FACE)
        r.sill(u+.026,v-.028,5.46,6.62,.308,d-.061,FACE)
        for i,j in ((u+.017,u+1.04),(v-1.19,v-.017)):
            r.sill(i,j,4.43,5.52,.288,d-.118,FACE)
        r.sill(u+.99,v-1.14,4.421,4.514,.215,1.18,STONE)
        r.quad(u+1.03,v-1.18,4.44,5.49,1.012,SMOKE)
    for u,v in spans(l,z,2):
        r.sill(u+.013,v-.017,3.08,3.855,.032,d-.03,EDGE)
        r.sill(u+.021,v-.025,5.94,6.54,.071,d-.08,EDGE)
        for s,t in ((u+.018,u+.467),(v-.543,v-.018)):
            r.sill(s,t,3.818,5.971,.081,d-.16,EDGE)
        ribbon(r,u+.453,v-.533,3.84,5.949,.509,1.73)
        for t in (u+.428,v-.554):
            r.sill(t-.063,t+.067,3.815,5.972,.056,.662,STONE)
        r.sill(u+.062,v-.073,3.786,3.877,.019,.598,METAL)
    r.sill(l-.347,z+.311,2.891,3.119,.023,d-.192,FACE)
    r.sill(l-.291,z+.274,2.849,2.917,.013,.218,STONE)
    r.sill(a+.034,b-.038,6.495,6.86,.04,d-.081,EDGE)
    ribbon(r,a+.063,b-.046,6.815,9.257,1.476,3.86)
    for t in (.27,.51,.75):
        i=a+w*t
        r.sill(i-.23,i+.23,6.84,9.292,.876,1.538,EDGE)
    r.sill(a+.03,b-.03,9.225,9.571,.109,d-.04,EDGE)
    r.sill(a+.12,b-.13,9.18,9.238,.148,.246,STONE)


def tiled_hood(r,a,b,y,p,far):
    def roof(u,v,q,w,material):
        r.m.face(material,[(*r.pt(u,p),y+q),(*r.pt(u,far),y+1.17+w),
                           (*r.pt(v,far),y+1.17+w),(*r.pt(v,p),y+q)])
    roof(a,b,0,0,TILE)
    r.sill(a+.016,b-.015,y-.165,y+.018,p,p+.15,TILE)
    for i,j in spans(a,b,max(3,round((b-a)/.261))):
        roof(i+.039,i+.108,.041,.049,ACCENT)
    for t in (a+.12,b-.27):
        r.sill(t,t+.164,.028,y-.038,p+.175,p+.43,EDGE)


def tova(r,a,b,d,h):
    x,z=round(r.a),round(r.b)
    w=b-a
    if x==-449:
        quiet(r,a,b,d,h/3,h,3)
        return
    if x in (-497,-487):
        # Louvered gable at the north junction. The low balustrade
        # projects in front of the open upper terrace.
        r.sill(a+.03,b-.04,.013,2.69,.539,d-.033,ACCENT)
        r.quad(a+.1,b-.12,.128,2.557,.483,DARK)
        grid(r,a+.14,b-.14,.128,2.5,.389,round(w/.27),1,METAL,.08)
        r.sill(a+.019,b-.023,2.71,3.51,.162,d-.14,FACE)
        r.sill(a+.021,b-.026,5.11,6.014,.061,d-.068,EDGE)
        r.sill(a+.055,b-.055,6.01,6.12,.076,.286,METAL)
        # Pale louvers at the main gable over the dark, open terrace.
        r.sill(a+.023,b-.016,h-1.033,h-.025,.951,d-.071,DARK)
        for i in range(6):
            r.sill(a+.036,b-.031,h-.862+i*.143,h-.774+i*.143,.192,.914,FACE)
        r.sill(a+.027,b-.033,h-.967,h-.857,.052,d-.048,TILE)
        return
    if x in (-434,-442):
        # At the opposite end the box projects out from the gable.
        # Its lower and upper window rows turn at the outside corner.
        front=x==-434
        i,j=(a,a+w*.46) if front else (b-w*.46,b)
        u,v=(j,b) if front else (a,i)
        r.sill(u+.014,v-.017,.042,h-.152,.58,d-.047,FACE)
        r.sill(i+.018,j-.023,.041,3.13,.201,d-.05,FACE)
        ribbon(r,i+.023,j-.024,3.11,4.584,.354,1.68)
        r.sill(i+.018,j-.023,4.565,5.796,.028,d-.065,EDGE)
        ribbon(r,i+.031,j-.034,5.786,7.412,.312,1.26)
        r.sill(i+.02,j-.015,7.38,h-.136,.066,d-.075,FACE)
        r.sill(i+.059,j-.045,7.445,7.561,.032,.306,TILE)
        r.sill(a+.016,b-.019,h-.2,h-.027,.123,d-.032,TILE)
        return
    if x==-466:
        # Along Aquilino de la Guardia the lower tiled entrance lies
        # below a triangular vent next to a recessed terrace.
        u,v=a+w*.286,a+w*.633
        r.sill(a+.03,u-.027,.02,5.82,.377,d-.081,ACCENT)
        r.sill(a+.15,a+1.85,.03,5.3,.211,d-.12,EDGE)
        r.quad(a+.38,a+1.64,.25,3.27,.157,SMOKE)
        r.sill(u+.036,v-.027,.027,.845,.736,d-.061,FACE)
        ribbon(r,u+.021,v-.023,.82,3.64,1.874,2.88,SMOKE)
        tiled_hood(r,u-.222,v+.308,2.731,.065,2.214)
        r.sill(u+.048,v-.017,3.881,4.652,.695,d-.036,ACCENT)
        r.quad(u+.041,v-.055,4.612,7.961,1.261,DARK)
        grid(r,u+.042,v-.067,4.621,7.854,1.08,1,15,METAL,.096)
        # Only a small vent sits above the lower canopy. The full
        # gables terminate the long ridge at the cross streets.
        t=(u+v)*.5
        r.sill(u+.013,v-.021,4.57,5.227,.46,1.281,ACCENT)
        for i,j,p,q in ((u,t,5.23,6.585),(t,v,6.585,5.23)):
            r.m.face(FACE,[(*r.pt(i,.418),p),(*r.pt(i,.418),h-.157),
                           (*r.pt(j,.418),h-.157),(*r.pt(j,.418),q)])
            r.m.face(EDGE,[(*r.pt(i,.314),p-.16),(*r.pt(i,.314),p+.046),
                           (*r.pt(j,.314),q+.046),(*r.pt(j,.314),q-.16)])
            r.m.face(DARK,[(*r.pt(i,.314),p-.16),(*r.pt(j,.314),q-.16),
                           (*r.pt(j,1.29),q-.16),(*r.pt(i,1.29),p-.16)])
        r.sill(v+.021,b-.023,4.738,5.578,.027,d-.044,FACE)
        r.sill(v+.069,b-.062,5.571,5.927,.078,.413,EDGE)
        for i,j in spans(v,b,3):
            r.sill(i+.019,i+.305,.094,4.79,.88,1.35,FACE)
            r.sill(i+.052,i+.185,5.58,7.994,.393,.68,DARK)
    else:
        r.sill(a+.028,b-.024,.041,4.45,.412,d-.07,ACCENT)
        r.sill(a+.044,b-.049,4.38,5.29,.041,d-.03,EDGE)
        for t in (.065,.926):
            r.sill(a+w*t-.21,a+w*t+.208,.189,h-.069,.29,.71,FACE)
        for y in (5.524,5.902):
            r.sill(a+.03,b-.03,y,y+.072,.201,.298,METAL)
    r.sill(a+.028,b-.027,h-.208,h-.02,.122,d-.034,TILE)


def red_canopy(r,i,j,y):
    # Half barrel with a closed red end and a dark soffit.
    radius=(j-i)*.5
    def point(k):
        t=k*pi/20
        return i+radius-radius*cos(t),y+1.19*sin(t)
    for k in range(20):
        a,u=point(k)
        b,v=point(k+1)
        r.m.face(ACCENT,[(*r.pt(a,.032),u),(*r.pt(a,2.513),u),
                         (*r.pt(b,2.513),v),(*r.pt(b,.032),v)])
        r.m.face(ACCENT,[(*r.pt(a,.032),u),(*r.pt(b,.032),v),
                         (*r.pt(i+radius,.032),y-.025)])
        r.m.face(DARK,[(*r.pt(a,.08),u-.094),(*r.pt(b,.08),v-.094),
                       (*r.pt(b,2.497),v-.094),(*r.pt(a,2.497),u-.094)])
    r.sill(i-.035,j+.032,y-.124,y+.026,.03,.151,ACCENT)


def corner(r,a,b,d,h):
    if r.u>-.75:
        quiet(r,a,b,d,h/3,h,3)
        return
    w=b-a
    i,j=a+w*.396,a+w*.625
    ribbon(r,a+.042,b-.059,2.678,8.35,.862,2.69,PANE,SMOKE)
    r.sill(a+.045,b-.041,8.081,h-.034,.093,d-.079,FACE)
    r.sill(a+.057,b-.051,8.052,8.16,.031,1.019,METAL)
    for u,v in ((a+.027,i),(j,b-.022)):
        r.sill(u,v,.025,2.937,.523,d-.03,BASE)
        for t in range(1,round((v-u)/1.08)):
            x=u+(v-u)*t/round((v-u)/1.08)
            r.quad(x-.015,x+.015,.139,2.937,.489,STONE)
        r.sill(u+.012,v-.016,2.921,3.031,.428,.931,DARK)
    ribbon(r,i,j,.035,3.221,2.567,1.27,SMOKE)
    red_canopy(r,i+.05,j-.049,2.805)
    for u in (a+.12,b-.536):
        r.sill(u,u+.414,.04,8.51,.192,d-.042,FACE)


def glass(r,a,b,d,dy,h,n):
    if round(r.a) not in (-399,-358):
        quiet(r,a,b,d,dy,h,n)
        return
    # Continuous glazing behind open aluminium rails. A gap separates
    # the top of the curtain wall from the shallow bowed roof lip.
    lobby(r,a,b,d,2.916,5.25)
    r.sill(a+.044,b-.042,2.834,3.188,.546,d-.096,BASE)
    ribbon(r,a+.036,b-.038,3.14,8.392,.856,2.54)
    for y in (3.513,4.534,5.513,6.536,7.519,8.301):
        r.sill(a+.027,b-.024,y,y+.143,.082,.942,EDGE)
    bays=6 if b-a>24 else 3
    for i in range(1,bays):
        u=a+(b-a)*i/bays
        r.sill(u-.118,u+.114,3.161,8.862,.398,.96,FACE)
        r.sill(u-.083,u+.083,8.43,9.461,.471,.761,EDGE)
    r.sill(a+.02,b-.028,8.336,8.451,.261,d-.066,FACE)
    r.quad(a+.021,b-.024,8.422,9.491,d-.043,DARK)
    for i,j in spans(a+.033,b-.038,16):
        p,q=[.048+.352*((t-a)/(b-a)*2-1)**2 for t in (i,j)]
        for y,mat in ((9.302,DARK),(9.549,EDGE)):
            pts=[(*r.pt(i,p),y),(*r.pt(i,d-.044),y),
                 (*r.pt(j,d-.044),y),(*r.pt(j,q),y)]
            r.m.face(mat,pts if mat==EDGE else pts[::-1])
        r.m.face(FACE,[(*r.pt(i,p),9.302),(*r.pt(i,p),9.549),
                       (*r.pt(j,q),9.549),(*r.pt(j,q),9.302)])


def annex(r,a,b,d,dy,h,n):
    if r.base:
        # This two-level return starts above the separate one-level wing.
        for y in (3.26,5.94):
            ribbon(r,a+.026,b-.035,y,y+2.468,.518,1.26,SMOKE)
            r.sill(a+.032,b-.038,y+2.438,y+2.752,.137,.712,FACE)
        r.sill(a+.022,b-.029,8.638,h-.032,.183,d-.058,FACE)
        return
    if r.u>0:
        quiet(r,a,b,d,dy,h,n)
        return
    # A green blade between two banks of gridded corner windows.
    # Keep the upper edge of the lower annex clear.
    w=b-a
    x=a+w*.679
    lobby(r,a,b,d,2.955,4.84)
    for i,j in ((a+.036,x-.46),(x+.49,b-.037)):
        r.sill(i,j,2.87,3.267,.513,d-.11,FACE)
        for y in (3.228,5.91):
            ribbon(r,i,j,y,y+2.502,.861,1.2,SMOKE)
            r.sill(i+.03,j-.031,y+2.487,y+2.783,.487,d-.127,FACE)
            r.quad(i+.035,j-.04,y+.621,y+.686,.742,METAL)
        r.sill(i+.018,j-.015,8.64,9.027,.342,d-.049,FACE)
        r.quad(i+.021,j-.013,9.007,h-.034,1.049,FACE)
    r.sill(x-.69,x+.74,.064,h-.167,.678,d-.071,FACE)
    r.sill(x-.522,x+.521,1.143,h-.023,.024,.791,ACCENT)
    for t in (-.42,.379):
        r.sill(x+t,x+t+.043,1.164,h-.056,.012,.163,METAL)
    r.sill(a+.068,x-.733,2.115,2.579,.031,d-.163,BASE)
    r.sill(a+.107,x-.759,2.098,2.17,.021,.265,DARK)
    r.quad(a+.137,x-.757,.217,2.241,1.22,FACE)
    r.quad(a+.172,x-.792,1.32,2.178,1.168,SMOKE)
    grid(r,a+.178,x-.81,1.313,2.185,1.06,8,1,METAL)


def madison(r,a,b,d,h):
    # Follow both oblique sides of the mapped break in the frontage.
    # The central stone pier interrupts four strips of spandrel.
    start=round(r.a),round(r.b)
    if not r.base:
        lobby(r,a,b,d,3.436,5.4)
    for k in range(4):
        y=3.2+k*3.2
        r.sill(a+.035,b-.038,y+.046,y+1.726,.305,d-.103,FACE)
        r.sill(a+.045,b-.042,y+1.681,y+1.774,.243,.772,ACCENT)
        ribbon(r,a+.018,b-.019,y+1.712,min(y+3.311,h-.611),.653,1.412,SMOKE)
    r.sill(a+.034,b-.03,14.708,h-.029,.032,d-.072,EDGE)
    for t in (15.138,15.533):
        r.quad(a+.047,b-.05,t,t+.047,.02,BASE)
    if start in ((-355,-1123),(-345,-1131)):
        i,j=(b-.71,b-.018) if r.a<-350 else (a+.011,a+.756)
        r.sill(i,j,.031,15.141,.074,d-.057,BASE)
        for t in range(1,20):
            r.quad(i+.016,j-.013,.75*t,.75*t+.033,.039,METAL)


def blade(r,outline,p,q,mat):
    # Both faces and a visible perimeter. Points are in wall coordinates.
    for depth,ring in ((p,outline),(q,outline[::-1])):
        r.m.face(mat,[(*r.pt(x,depth),y) for x,y in ring])
    for (x,y),(z,h) in zip(outline,outline[1:]+outline[:1]):
        r.m.face(mat,[(*r.pt(x,p),y),(*r.pt(x,q),y),(*r.pt(z,q),h),(*r.pt(z,p),h)])


def bank(r,a,b,d):
    front=r.u<-.6
    # The large forecourt faces Calle 50. The vehicle entrance turns
    # onto the side street, behind a separate projecting fin screen.
    lobby(r,a,b,d,3.49,10.22,.421)
    face=.419 if front else 1.526
    for lo,hi in ((3.066,4.103),(5.717,7.018),(8.664,9.534)):
        r.sill(a+.024,b-.026,lo,hi,face,d-.047,EDGE if front and lo>8 else FACE)
    for y in (4.09,6.995):
        ribbon(r,a+.042,b-.039,y,y+1.681,.734 if front else 1.957,1.625)
        r.sill(a+.048,b-.052,y-.048,y+.057,face-.054,face+.465,FACE)
    if front:
        w=b-a
        # Screen right is the start of the oriented OSM edge.
        blade(r,[(a+.062,1.039),(a+.063,9.573),(a+.306*w,9.548)],.039,.312,ACCENT)
        blade(r,[(a+.131*w,3.011),(a+.074*w,3.936),(a+.047*w,3.019)],.144,.323,BASE)
        r.sill(a+.324*w,a+.371*w,6.925,8.782,.388,.92,FACE)
        r.sill(b-.546,b-.028,.035,3.249,.636,1.136,FACE)
    else:
        u,v=a+.37*(b-a),a+.841*(b-a)
        r.sill(u-.042,v+.054,3.082,3.328,.032,d-.119,DARK)
        r.sill(u+.024,v-.054,5.367,5.489,.08,2.066,METAL)
        for t in (u-.053,v-.008):
            for i,j in spans(.123,1.952,8):
                r.sill(t,t+.098,3.273,5.408,i,j-.119,SCREEN)
        for i,j in spans(u,v,43):
            r.sill(i+.024,i+.109,3.288,5.462,.041,.693,SCREEN)
        for t in (u,v-.192):
            r.sill(t,t+.178,.019,3.198,1.893,2.248,FACE)


def madison_jambs(r,a,b,top):
    # The center of the street bend is a dark continuous stone pier.
    # Dark soffits wrap the roof and the other outside corners.
    start=round(r.a),round(r.b)
    for i,j,central in ((0,a,start==(-345,-1131)),(b,r.length,start==(-355,-1123))):
        if central:
            r.quad(i,j,r.base,14.74,0,BASE)
        else:
            if not r.base:
                r.quad(i,j,0,3.2,0,DARK)
            for k in range(4):
                y=3.2+3.2*k
                r.quad(i,j,y,y+1.71,0,FACE)
                r.quad(i,j,y+1.71,min(14.74,y+3.2),0,SMOKE)
        r.quad(i,j,14.74,top,0,EDGE)


def decorate(r,a,b,d,dy,top,n):
    ref=r.m.ref
    if ref==GALERIA:
        gallery(r,a,b,d)
    elif ref==TOVA:
        tova(r,a,b,d,top)
    elif ref==ESQUINA:
        corner(r,a,b,d,top)
    elif ref==GLASS:
        glass(r,a,b,d,dy,top,n)
    elif ref==ANNEX:
        annex(r,a,b,d,dy,top,n)
    elif ref==MADISON:
        madison(r,a,b,d,top)
    elif ref==BANK:
        bank(r,a,b,d)
    else:
        raise ValueError(ref)
