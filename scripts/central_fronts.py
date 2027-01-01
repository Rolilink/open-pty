"""Street-side profiles for the Avenida Central approach to Avenida Balboa.

Source scope and dates live in evidence/streets/santaanacentral.json.
The 2026 street finishes take priority over older storefront paint. Positive
depth is inward from an OSM edge. All projecting elements remain inside it.
"""
# SPDX-License-Identifier: CC0-1.0
from math import sin, cos, pi, hypot

CORNER, GALLERY = 'w1049492533', 'w386030128'
TEXTURA, PANTERA, KODAK = 'w385158354', 'w385158357', 'r18226470'
ROSE, CHICHI, PLAZA, LULU = 'w385158361', 'w385158364', 'w385158367', 'w384093930'
AUTO,ROOF,FACE,EDGE,DARK,PANE,SMOKE,METAL,STONE,ACCENT,STEP,PLASTER,LOW = range(13)
DOOR,SHADOW,RED = 13,14,15

# Wall, projecting edge, metalwork, trim, shutter and recessed wall.
FINISHES = {
    CORNER:  (0xf5f3ed,0xf3f1ea,0xa8b6b6,0x696361,0xa39a91,0x776e65),
    GALLERY: (0xfffdf1,0xfffffd,0xb5c7cc,0xd8c9ae,0x86959b,0x696a67),
    TEXTURA: (0xf0e6cf,0xfffdf3,0xfaf9eb,0x432c21,0x404747,0x9b8e79),
    PANTERA: (0xbfc4cd,0xf9f8f3,0x5d6671,0x989ea6,0x464b4e,0x888686),
    KODAK:   (0xe7e2d9,0xc4bcb4,0x665d52,0x346885,0xc49a65,0xcfc8be),
    ROSE:    (0xe5a6aa,0xf0bfc0,0x615456,0xb86869,0xcac6c6,0x865857),
    CHICHI:  (0xd4d0c7,0xeeeae1,0x878788,0xbdb7ab,0xb4b3b1,0x998e85),
    PLAZA:   (0xe6dfcf,0xeee8db,0x8d9291,0xc03932,0xaba7a2,0xada89e),
    LULU:    (0xf0eee5,0xe4e1da,0x625958,0xb23632,0x998177,0x655b54),
}


def finishes(m):
    if m.ref in FINISHES:
        wall,edge,metal,accent,door,shadow = FINISHES[m.ref]
        soffit={TEXTURA:0x958776,CORNER:0x615e59,GALLERY:0x776f66}.get(m.ref,0x433e3a)
        # In particular, preserve the tagged gable and lower roof of Kodak.
        m.palette = [wall,m.palette[ROOF],wall,edge,soffit,0x334247,0x293438,
                     metal,0x766c65,accent,0xb9afa0,wall,m.palette[LOW],door,shadow,0xb44445]


def spans(a,b,n):
    return [(a+(b-a)*j/n,a+(b-a)*(j+1)/n) for j in range(n)]


def shutter(r,a,b,d,h,slot):
    r.sill(a,b,.07,h,d-.18,d-.027,slot)
    for k in range(1,10):
        y=.11+(h-.19)*k/10
        r.quad(a+.015,b-.015,y,y+.035,d-.209,STONE)
    r.sill(a-.055,a+.066,.058,h+.021,d-.258,d-.017,METAL)
    r.sill(b-.064,b+.053,.057,h+.009,d-.256,d-.018,METAL)


def glazing(r,a,b,d,y,h,slot=METAL):
    for j in range(4):
        x=a+.065+(b-a-.13)*j/3
        r.sill(x-.039,x+.039,y,h,d-.146,d-.012,slot)
    r.sill(a,b,h-.59,h-.512,d-.16,d-.031,slot)


def shops(r,a,b,d,h,width,slot):
    # Stalls hide a number of the doors. Keep those bays in deep shade.
    n = max(2,round((b-a)/width))
    for i,(x,z) in enumerate(spans(a,b,n)):
        r.sill(x+.014,x+.224,.026,h-.04,.43,d-.032,SHADOW)
        if r.m.ref==ROSE:
            if i==n-1:
                glazing(r,x+.25,z-.08,d,.052,h-.11,EDGE)
            else:
                shutter(r,x+.28,z-.086,d,h-.242,DOOR if i else RED)
        elif r.m.ref==GALLERY or (r.m.ref not in (PANTERA,CORNER) and (i==n//2 or i%5==2)):
            glazing(r,x+.25,z-.13,d,.064,h-.12)
        else:
            shutter(r,x+.28,z-.086,d,h-.19,DOOR if i%4!=3 else SHADOW)
        r.sill(x+.026,z-.026,h-.25,h-.08,.37,d-.017,slot)
    r.sill(a,b,h-.204,h-.018,.027,d-.074,slot)


def arch(r,a,b,d,lo,hi):
    # Build the curved head in two depths. Each segment has an underside,
    # so the shadow follows the curve from a shallow street angle.
    def crown(t):
        return hi-.62+.33*sin(pi*t)
    for j in range(12):
        x,z = a+(b-a)*j/12,a+(b-a)*(j+1)/12
        y,w = crown(j/12),crown((j+1)/12)
        def panel(p,q,m,n,material):
            r.m.face(material,[(*r.pt(x,p),y+m),(*r.pt(x,p),y+n),
                               (*r.pt(z,p),w+n),(*r.pt(z,p),w+m)])
            r.m.face(EDGE,[(*r.pt(x,p),y+m),(*r.pt(z,p),w+m),
                           (*r.pt(z,q),w+m),(*r.pt(x,q),y+m)])
        panel(d-.47,d-.221,0,.167,EDGE)
        r.m.face(FACE,[(*r.pt(x,d-.27),y+.12),(*r.pt(x,d-.27),hi-.051),
                       (*r.pt(z,d-.27),hi-.051),(*r.pt(z,d-.27),w+.12)])
    for x in (a,b):
        r.sill(x-.068,x+.068,lo+.056,hi-.523,d-.466,d-.118,EDGE)
    r.sill(a,b,hi-.643,hi-.556,d-.23,d-.017,EDGE)


def balcony_bend(r,dy,radius):
    # The January panorama shows the balustrade turning the corner.
    # A quarter arc joins two rails inside the slightly oblique parcel.
    def point(i,offset,y):
        theta=i*pi/24
        x=r.length-radius+(radius-offset)*sin(theta)
        z=radius-(radius-offset)*cos(theta)
        return (*r.pt(x,z),y)

    def ring(i,j,z,w,lo,hi,mat):
        a,b=point(i,z,lo),point(j,z,lo)
        c,e=point(i,z,hi),point(j,z,hi)
        r.m.face(mat,[a,c,e,b])
        r.m.face(mat,[point(i,w,hi),point(j,w,hi),e,c])
        r.m.face(DARK,[a,b,point(j,w,lo),point(i,w,lo)])

    for j in (1,2,3):
        y=j*dy
        for i in range(12):
            ring(i,i+1,.052,2.24,y-.225,y-.009,EDGE)
            if j<3:
                ring(i,i+1,.073,.284,y+.008,y+.159,EDGE)
                ring(i,i+1,.062,.298,y+.866,y+.978,EDGE)
                ring(i+.26,i+.73,.113,.249,y+.143,y+.871,METAL)


def textura(r,a,b,d,dy,top):
    main = r.u<-.8
    if main:
        b=r.length-2.33
        balcony_bend(r,dy,2.33)
    n = 7 if main else 3
    for j in range(3):
        y,h = j*dy,(j+1)*dy
        for k,(x,z) in enumerate(spans(a,b,n)):
            x1,x2 = x+.34,z-.34
            r.sill(x+.012,x1,y+.027,h-.039,d-.26,d-.023,FACE)
            r.sill(x2,z-.011,y+.028,h-.042,d-.259,d-.026,FACE)
            if j or k in (0,1,4,n-1):
                arch(r,x1,x2,d,y,h)
            else:
                r.sill(x1,x2,h-.54,h-.04,d-.31,d-.01,FACE)
            if j:
                r.sill(x1,x2,y+.03,y+.54,d-.302,d-.046,FACE)
                glazing(r,x1,x2,d,y+.51,h-.643)
            elif k<2:
                shutter(r,x1+.06,x2-.06,d,h-.65,DOOR)
            else:
                r.quad(x1,x2,.064,h-.683,d-.073,PANE)
                glazing(r,x1,x2,d,.04,h-.61,SHADOW)
        # Brace spacing is independent of the arched opening count.
        for k in range(2*n):
            x=a+.26+(b-a-.52)*k/(2*n-1)
            r.sill(x-.094,x+.094,h-.374,h-.147,.053,d-.2,ACCENT)
            r.sill(x-.097,x+.097,h-.53,h-.35,.61,d-.24,ACCENT)
        r.sill(a,b,h-.225,h-.009,.021,d-.017,EDGE)
        if j==2:
            continue
        r.sill(a,b,h+.008,h+.159,.073,.284,EDGE)
        r.sill(a,b,h+.866,h+.978,.038,.298,EDGE)
        for x,z in spans(a+.05,b-.05,round((b-a)/.265)):
            c=(x+z)/2
            r.sill(c-.055,c+.055,h+.143,h+.871,.101,.249,METAL,False)
        for x in ((a+.035,) if main else (b-.174,)):
            r.sill(x,x+.137,h-.005,h+.98,.067,.281,EDGE)
            r.sill(x,x+.137,h+.866,h+.978,.31,d-.17,EDGE)
            for k in range(6):
                t=.394+k*.26
                r.sill(x+.023,x+.115,h+.044,h+.879,t,t+.105,EDGE)


def market(r,a,b,d,dy,top):
    shops(r,a,b,d,dy,3.78,ACCENT if r.m.ref==GALLERY else STONE)
    if r.m.ref==GALLERY:
        r.sill(a,b,dy-.17,dy+1.024,.026,d-.23,ACCENT)
        r.sill(a,b,dy-.298,dy-.174,.023,d-.025,STONE)
        for j in range(1,3):
            y=dy*j
            r.sill(a,b,y+.021,y+.396,.024,d-.041,EDGE)
            r.sill(a,b,y+dy-.384,y+dy-.087,.103,d-.027,FACE)
            glazing(r,a+.126,b-.126,d,y+.069,y+dy-.116,DARK)
        for x,z in spans(a+.03,b-.03,3):
            r.sill(x+.021,x+.351,dy+.64,2*dy-.339,d-.62,d-.031,EDGE)
            r.sill(x+.331,z-.011,dy+1.658,dy+1.734,d-.72,d-.17,FACE)
            r.sill(x+.32,z-.011,2*dy-.657,2*dy-.254,d-.644,d-.037,FACE)
        for x,z in spans(a,b,26):
            r.m.face(EDGE,[(*r.pt(x+.01,.042),top-.722),(*r.pt(x+.01,.532),top-.056),
                           (*r.pt(z-.01,.532),top-.056),(*r.pt(z-.01,.042),top-.722)])
        r.sill(a,b,top-.206,top-.013,.035,.421,STONE)
        r.sill(a,b,2*dy+.959,2*dy+1.07,.089,.27,EDGE)
        for x,z in spans(a,b,17):
            r.sill(x+.07,z-.091,2*dy+.29,2*dy+.977,.126,.233,METAL)
        r.sill(a,b,top-.34,top-.226,.329,d-.034,EDGE)
        return
    # A large, raked opening in the pale end wall seen past the bank.
    r.sill(a,b,dy+.014,dy+.65,.158,d-.057,SHADOW)
    r.sill(a,b,dy+.63,dy+.771,.064,d-.018,DARK)
    r.sill(a,b,dy*2+.296,top-.013,.108,d-.014,FACE)
    r.sill(a,b,dy*2+.125,dy*2+.32,.042,d-.046,DARK)
    r.sill(a,a+2.03,dy+.61,dy*2+.22,.103,d-.047,FACE)
    x,z = a+2.93,a+5.36
    lo,hi=dy+.76,dy*2+.158
    for u,v in ((x,z),(a+.224,a+.395)):
        r.m.face(DARK,[(*r.pt(u-.173,.052),lo),(*r.pt(v-.167,.052),hi),
                       (*r.pt(v+.063,.052),hi),(*r.pt(u+.068,.052),lo)])
    r.m.face(FACE,[(*r.pt(a,.11),lo),(*r.pt(a,.11),hi),
                   (*r.pt(z,.11),hi),(*r.pt(x,.11),lo)])
    r.quad(x,b,lo+.02,hi-.013,.991,METAL)
    for j in range(3):
        h=lo+.58+.49*j
        r.quad(z,b-.08,h,h+.027,.943,SHADOW)
    r.m.face(SHADOW,[(*r.pt(x,.11),lo),(*r.pt(x,d),lo),
                     (*r.pt(z,d),hi),(*r.pt(z,.11),hi)])
    r.sill(a,b,top-.213,top-.01,.036,.43,DARK)
    r.sill(a+.064,a+.252,dy+.039,top-.052,.032,.355,DARK)


def kodak_shutter(r,a,b,d,head,slot,levels):
    # Relative heights of the rendered ground triangles at the two jambs.
    # The recess is behind the curb samples. Allow for crossfall and cm
    # rounding with a shallow, sloped threshold. Keep the roll head level.
    def sill(t):
        return levels[0]+(levels[1]-levels[0])*(t-a)/(b-a)+.035

    def box(left,right,near,far,material,cap=None):
        corners=[(left,near),(right,near),(right,far),(left,far)]
        bottom=[(*r.pt(t,z),sill(t)-(.09 if cap is None else 0)) for t,z in corners]
        upper=[(*r.pt(t,z),sill(t) if cap is None else cap) for t,z in corners]
        for i in range(4):
            j=(i+1)%4
            r.m.face(material,[bottom[i],upper[i],upper[j],bottom[j]])
        r.m.face(material,upper[::-1])
        r.m.face(DARK,bottom)

    box(a-.075,b+.075,d-.51,d-.012,STEP)
    box(a,b,d-.18,d-.027,slot,head)
    box(a-.055,a+.066,d-.258,d-.017,METAL,head+.021)
    box(b-.064,b+.053,d-.256,d-.018,METAL,head+.009)
    for k in range(1,10):
        y=sill(a)+(head-sill(a))*k/10
        r.quad(a+.015,b-.015,y,y+.035,d-.209,STONE)


def store(r,a,b,d,dy,top):
    if r.m.ref==PANTERA:
        shops(r,a,b,d,dy,4.47,EDGE)
        r.sill(a,b,dy-.012,top-.016,.165,d-.046,FACE)
        for h in (dy+.06,2*dy+.15,top-.26):
            r.sill(a,b,h,h+.147,.027,.392,EDGE)
        # The high condenser sits in the shelter of the upper shop wall.
        x=a+(b-a)*.33
        r.sill(x,x+.99,dy-1.004,dy-.388,d-.79,d-.184,EDGE)
        for k in range(5):
            y=dy-.96+k*.103
            r.quad(x+.057,x+.926,y,y+.057,d-.814,METAL)
        for j in range(1,5):
            x=a+(b-a)*j/5
            r.quad(x-.018,x+.018,dy+.274,top-.29,.131,ACCENT)
        return
    # The center insert and the main gable meet at different eaves.
    # A separate row of short, sloping metal canopies shelters the stalls.
    h=2.53
    paseo=(round(r.a),round(r.b))==(-2261,1386)
    if not paseo:
        r.sill(a,b,h+.021,top-.012,.652,d-.029,FACE)
    if r.u<0:
        r.sill(a,b,.052,h+.032,.401,d-.033,PLASTER)
        r.sill(a,b,h-.41,h-.21,.252,d-.016,EDGE)
        return
    n=max(3,round((b-a)/3.62))
    # Only the two recessed shutters facing the Paseo on the gabled run.
    # The old lip at 2.068 m left just 0.85 / 1.52 m above the approach.
    # Step the head and its short visor only across the clear opening.
    grades={3:(1.235,1.042),6:(.559,.361)} if paseo else {}
    start=a
    for i,(x,z) in enumerate(spans(a,b,n)):
        slot=(ACCENT,METAL,STONE,SHADOW,ACCENT)[i%5]
        r.sill(x+.04,x+.237,.071,h-.13,.53,d-.03,STONE)
        if i in grades:
            left=x+.265
            raised=h+grades[i][0]+.06
            kodak_shutter(r,x+.316,z-.131,d,raised-.147,DOOR if i%2 else ACCENT,grades[i])
            # Close the returns only below the higher lintel. Above it
            # the wall is continuous, with no overlapping end faces.
            r.sill(start,left,h+.021,top-.012,.652,d-.029,FACE,False)
            r.sill(left,z,raised+.021,top-.012,.652,d-.029,FACE,False)
            for t,near,far in ((left,.652,d-.029),(z,d-.029,.652)):
                p,q=r.pt(t,near),r.pt(t,far)
                r.m.face(FACE,[(*p,h+.021),(*p,raised+.021),(*q,raised+.021),(*q,h+.021)])
            r.sill(start,left,h+.62,h+.706,.581,.742,EDGE)
            r.sill(left,z,raised+.62,raised+.706,.581,.742,EDGE)
            start=z
            # Retain the low end over the fixed divider beside the guide.
            visor(r,x,left,h,0,slot,1)
            visor(r,left,z,raised,0,slot,7)
            continue
        if i%3==0:
            shutter(r,x+.316,z-.131,d,h-.147,DOOR if i%2 else ACCENT)
        else:
            glazing(r,x+.266,z-.115,d,.11,h-.16)
            r.sill(x+.262,z-.071,.045,.87,.857,d-.07,DOOR if i%2 else METAL)
        visor(r,x,z,h,i%3,slot,8)
    if paseo:
        r.sill(start,b,h+.021,top-.012,.652,d-.029,FACE,False)
        for t,near,far in ((a,d-.029,.652),(b,.652,d-.029)):
            p,q=r.pt(t,near),r.pt(t,far)
            r.m.face(FACE,[(*p,h+.021),(*p,top-.012),(*q,top-.012),(*q,h+.021)])
    r.sill(start,b,h+.62,h+.706,.581,.742,EDGE)


def visor(r,x,z,h,pitch,slot,ribs):
    lip=h-.33+.103*pitch
    r.m.face(slot,[(*r.pt(x+.017,.909),h+.073),(*r.pt(z-.018,.909),h+.073),
                   (*r.pt(z-.018,.035),lip),(*r.pt(x+.017,.035),lip)])
    r.sill(x+.013,z-.019,lip-.132,lip+.017,.028,.154,slot)
    for k in range(ribs):
        t=x+(k+.5)*(z-x)/ribs
        r.m.face(METAL,[(*r.pt(t,.909),h+.093),(*r.pt(t+.066,.909),h+.093),
                        (*r.pt(t+.066,.038),lip+.031),(*r.pt(t,.038),lip+.031)])


def apartments(r,a,b,d,dy,num):
    rose=r.m.ref==ROSE
    shops(r,a,b,d,dy,4.12,ACCENT if rose else STONE)
    if rose:
        r.sill(a,b,dy-.19,dy+.872,.049,d-.076,FACE)
        r.sill(a+.16,b-.25,dy-.898,dy-.244,.42,d-.073,DARK)
        r.sill(a+3.22,b-3.23,dy-.814,dy-.321,.348,.62,RED)
        r.sill(a,b,dy-.258,dy-.136,.022,.39,ACCENT)
    else:
        r.sill(a,a+1.29,dy-.31,dy*num-.016,.024,d-.039,FACE)
        a+=1.28
    for j in range(1,num):
        y,h=j*dy,(j+1)*dy
        sill=1.065 if rose else 1.212
        r.sill(a,b,y+.012,y+.259,.041,d-.051,EDGE)
        r.sill(a,b,y+.244,y+sill,.118 if rose else .296,.58,FACE)
        r.sill(a,b,y+sill-.04,y+sill+.061,.071 if rose else .243,.622,EDGE)
        r.sill(a,b,h-.25,h-.018,.106 if rose else .069,d-.024,FACE if rose else EDGE)
        for k,(x,z) in enumerate(spans(a,b,5 if rose else 4)):
            post=.23 if rose else .173
            r.sill(x+.02,x+post,y+.229,h-.218,.187 if k%2 else .358,d-.015,SHADOW)
            r.sill(x+post,z-.017,y+.233,y+.827,d-.469,d-.019,SHADOW)
            glazing(r,x+post+.015,z-.063,d,y+.781,h-.183)
            if not rose:
                # A pale return breaks the continuous recessed window strip.
                if (j+2*k)%5 in (0,1,2):
                    r.sill(x+post,x+1.98,y+.79,h-.216,d-.84,d-.055,FACE)
                continue
            if (k+3*j)%7 in (2,5):
                r.sill(x+.28,x+1.46,y+1.023,h-.22,d-.65,d-.026,SHADOW)
            r.sill(x+.163,z-.011,h-.51,h-.46,.326,.51,METAL)
            r.quad(x+.21,z-.029,y+1.677,y+1.734,.419,METAL)
            for i in range(9):
                t=x+.293+(z-x-.426)*i/8
                r.sill(t-.018,t+.018,y+1.017,h-.422,.401,.492,METAL,False)
            if (2*k+j)%4==1:
                t=x+.47
                r.sill(t,t+.86,y+1.26,y+1.94,.127,.63,EDGE)
                for i in range(4):
                    u=y+1.353+i*.128
                    r.quad(t+.092,t+.783,u,u+.066,.096,STONE)


# Single-line capitals, redrawn from the place names. No logo artwork.
STROKES={
    'P':('06003041423303',), 'L':('000646',), 'A':('062046','1333'),
    'Z':('00400646',), 'C':('401001051646',), 'E':('40000646','0333'),
    'N':('06004640',), 'T':('0040','2026'), 'R':('06003041423303','2346'),
    'U':('000516364540',),
}


def sign(r,a,b,y,h,d,words):
    pitch=h*1.04
    origin=(a+b+pitch*len(words))/2
    for j,ch in enumerate(words):
        for path in STROKES.get(ch,()):
            points=[(origin-pitch*j-h*.16*int(u),y+h*(1-int(v)/6))
                    for u,v in zip(path[::2],path[1::2])]
            for (x,w),(z,q) in zip(points,points[1:]):
                norm=h*.071/hypot(x-z,w-q)
                dx,dy=(q-w)*norm,(x-z)*norm
                r.m.face(ACCENT,[(*r.pt(x-dx,d),w-dy),(*r.pt(x+dx,d),w+dy),
                                 (*r.pt(z+dx,d),q+dy),(*r.pt(z-dx,d),q-dy)][::-1])


def plaza(r,a,b,d,dy,num):
    large=r.m.ref==PLAZA
    shops(r,a,b,d,dy,4.8,FACE if large else DARK)
    if not large and r.u>0:
        r.sill(a,b,dy-.013,num*dy-.017,.168,d-.03,FACE)
        return
    if large:
        r.sill(a,b,dy+.025,dy+.42,.057,d-.027,FACE)
        r.sill(a,b,dy+1.068,dy+1.14,.072,.199,METAL)
        for x,z in spans(a,b,round((b-a)/.23)):
            r.quad(x+.056,x+.116,dy+.41,dy+1.104,.094,METAL)
        for x,z in spans(a,b,7):
            r.sill(x+.036,x+.412,dy+.388,2*dy-.308,.458,d-.043,EDGE)
            glazing(r,x+.466,z-.054,d,dy+.437,2*dy-.32)
        r.sill(a,b,2*dy-.436,2*dy-.016,.025,d-.052,FACE)
    else:
        r.sill(a,b,dy-.644,dy-.198,.067,d-.022,DARK)
    first=2 if large else 1
    for j in range(first,num):
        lo=j*dy
        n=10 if large else 5
        r.sill(a,b,lo-.01,lo+1.297,.21,d-.085,FACE)
        r.sill(a,b,lo+2.538,lo+dy-.029,.202,d-.069,FACE)
        for k,(x,z) in enumerate(spans(a,b,n)):
            if (large and (j+k*2)%7 in (1,2)) or (not large and k in ((1,3,4) if j==1 else (0,2))):
                r.sill(x+.006,z-.01,lo+1.261,lo+2.566,.208,d-.046,FACE)
                continue
            width=(1.97 if (k+j)%3==0 else .96) if large else (1.93 if k==0 or k==3 else 1.24)
            l,t=(x+z-width)/2,(x+z+width)/2
            r.sill(x+.013,l,lo+1.256,lo+2.597,.216,d-.035,FACE)
            r.sill(t,z-.012,lo+1.264,lo+2.586,.215,d-.031,FACE)
            r.sill(l-.073,t+.073,lo+1.194,lo+1.319,.136,.798,EDGE)
            r.quad(l,t,lo+1.28,lo+2.556,.611,PANE)
            for u in range(1,round(width/.47)):
                p=l+width*u/round(width/.47)
                r.sill(p-.038,p+.038,lo+1.293,lo+2.539,.494,.671,METAL)
    sign(r,a,b,dy*first+.171,.97,.095,'PLAZA LA CENTRAL' if large else 'PLAZA LULU')
    r.sill(a,b,dy*num-.208,dy*num-.01,.053,d-.104,EDGE)


def decorate(r,a,b,d,dy,top,num):
    key=r.m.ref
    if key in (CORNER,GALLERY):
        market(r,a,b,d,dy,top)
    elif key==TEXTURA:
        textura(r,a,b,d,dy,top)
    elif key in (PANTERA,KODAK):
        store(r,a,b,d,dy,top)
    elif key in (ROSE,CHICHI):
        apartments(r,a,b,d,dy,num)
    else:
        plaza(r,a,b,d,dy,num)
