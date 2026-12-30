"""Seven street profiles between Justo Arosemena and Federico Boyd.

The OSM parts and mapped roof colors stay with their original owners. Relief
and the visible circulation tower are estimates from the photographs in
evidence/streets/callecincuentaoeste.json. Positive depth is into the lot.
"""
# SPDX-License-Identifier: CC0-1.0
from math import cos,sin,pi,hypot
from shapely import Polygon,Point,LineString
from shapely.ops import split
from shapely.geometry.polygon import orient
from centro_blender import Builder

ARTI,JUSTO,PATIO,KORONI = 'w383638699','w383638704','w1315717693','w383639826'
GALINDO,PEDRECHI,PACIFIC = 'w383809412','w383809408','w384887909'
AUTO,ROOF,FACE,EDGE,DARK,PANE,SMOKE,METAL,STONE,ACCENT,STEP,PLASTER,LOW = range(13)
TILE,SCREEN,BASE = 13,14,15
# Body, edge, accent, shade panel, stone base.
WALLS = {
    ARTI:    (0xece2de,0xf7ebe6,0x963a30,0xc0aaa2,0x9f8d86),
    JUSTO:   (0xe7e0ce,0xf3eddb,0x3c9971,0xf5bc72,0x9f9b8d),
    PATIO:   (0xe7e5df,0xf1efeb,0x29455e,0xb9b6b4,0xa3a39c),
    KORONI:  (0xe5e4df,0xf2f0e9,0x919c9f,0xa8b3b6,0x888b88),
    GALINDO: (0xe9d8bc,0xfff6e8,0x997553,0xc2a689,0x926d53),
    PEDRECHI:(0xffefd6,0xfffaf4,0x5e3831,0xbbafa3,0x69544a),
    PACIFIC: (0xead7b9,0xf3dec0,0x795138,0xbaa083,0x875f43),
}


def finishes(m):
    if m.ref not in WALLS:
        return
    wall,edge,accent,screen,base=WALLS[m.ref]
    m.palette=[wall,m.palette[1],wall,edge,0x514941,0x50616a,0x2a393e,0x554f47,
               0x8b7864,accent,0xaaa69e,wall,m.palette[12],0x94573e,screen,base]


def depth(r):
    if r.m.ref==JUSTO and r.length<5:
        return .62
    if r.m.ref==PATIO:
        return 3.6 if r.u>.89 else 1.32
    if r.m.ref==GALINDO:
        return 1.92
    if r.m.ref==PEDRECHI:
        if .38<r.u<.7:
            return 1.21
        return 2.44
    if r.m.ref==PACIFIC:
        return 2.57
    return 1.79 if r.m.ref==ARTI else 2.21


def spans(a,b,n):
    return [(a+(b-a)*j/n,a+(b-a)*(j+1)/n) for j in range(n)]


def stair_roof(m,p,top,peak):
    # OSM provides the overall four-level count. The uppermost observed
    # volume is a slim stair above two lower eaves. Keep the same peak.
    def pt(t,k):
        return -702.95+.981*t+.194*k,-982.64-.194*t+.981*k
    def box(d):
        return Polygon([pt(t,k) for t,k in [(-1.94-d,.18-d),(1.71+d,.18-d),
                                             (1.71+d,4.06+d),(-1.94-d,4.06+d)]])
    shaft,lid=box(0),box(.145)
    assert p.covers(lid)
    m.roof(p.difference(shaft),top,ROOF)
    def walls(poly,lo,hi,slot):
        ring=list(orient(poly,sign=1).exterior.coords)
        for a,b in zip(ring,ring[1:]):
            Builder.wall(m,*a,*b,lo,hi,slot)
    walls(shaft,top,peak-.31,FACE)
    m.roof(lid.difference(shaft),peak-.31,DARK,True)
    walls(lid,peak-.31,peak,TILE)
    m.roof(lid,peak,TILE)
    # Treads and guard around the exterior landing, inside the roof.
    def slab(a,b,z,w,y,h,slot):
        outline=Polygon([pt(a,z),pt(b,z),pt(b,w),pt(a,w)])
        assert p.covers(outline)
        m.roof(outline,h,slot)
        m.roof(outline,y,DARK,True)
        walls(outline,y,h,slot)
    slab(-3.64,-1.925,.214,1.84,10.235,10.363,METAL)
    for i in range(12):
        z=1.842+.224*i
        y=10.22-i*.179
        slab(-3.46,-2.13,z,z+.195,y-.137,y,STONE)
    for j in range(6):
        x=-3.573+.30*j
        slab(x,x+.055,.251,.319,10.337,11.112,METAL)
    slab(-3.61,-1.926,.214,.354,11.09,11.191,METAL)


def grid(r,a,b,lo,hi,p,cols,rows,mat=METAL,width=.064):
    for i in range(1,cols):
        x=a+(b-a)*i/cols
        r.sill(x-width/2,x+width/2,lo,hi,p,p+.072,mat,False)
    for j in range(1,rows):
        y=lo+(hi-lo)*j/rows
        r.quad(a,b,y-width/2,y+width/2,p-.014,mat)


def trim(r,a,b,y,h,d,mat=FACE,p=.36,width=1.66,cols=3):
    # Punched opening with solid jambs and a real window recess.
    x=(a+b-width)/2
    z=x+width
    lo,hi=y+.791,h-.49
    r.sill(a+.009,b-.009,y+.016,lo,p,d-.018,mat)
    r.sill(a+.013,b-.013,hi,h-.009,p+.012,d-.027,mat)
    for start,end in ((a+.014,x),(z,b-.012)):
        r.sill(start,end,lo-.026,hi+.047,p+.008,d-.016,mat)
    r.sill(x-.052,z+.052,lo-.102,lo+.017,p-.084,p+.357,EDGE)
    r.quad(x,z,lo,hi,p+.34,PANE)
    grid(r,x,z,lo,hi,p+.246,cols,2)


def arch(r,a,b,lo,hi,p,back,rise,material,edge):
    # Model the spring line, reveal and curved intrados. A straight
    # transom crosses below the curve, independent of its sampled rim.
    skew=hi-rise-.18
    r.sill(a-.145,a+.014,lo,skew+.05,p,back,edge)
    r.sill(b-.017,b+.144,lo,skew+.046,p,back,edge)
    for i in range(18):
        def point(j,dr):
            theta=j*pi/18
            return ((a+b)/2-((b-a)/2+dr)*cos(theta),skew+(rise+dr)*sin(theta))
        x,y=point(i,0)
        z,h=point(i+1,0)
        u,v=point(i,.14)
        t,w=point(i+1,.14)
        r.m.face(edge,[(*r.pt(x,p),y),(*r.pt(u,p),v),(*r.pt(t,p),w),(*r.pt(z,p),h)])
        r.m.face(DARK,[(*r.pt(x,p),y),(*r.pt(z,p),h),(*r.pt(z,back),h),(*r.pt(x,back),y)])
        r.m.face(material,[(*r.pt(u,p+.071),v),(*r.pt(u,p+.071),hi),
                           (*r.pt(t,p+.071),hi),(*r.pt(t,p+.071),w)])
    r.sill(a,b,skew-.07,skew,back-.094,back+.016,METAL)


def visor(r,a,b,y,p,back,mat=TILE):
    r.m.face(mat,[(*r.pt(a,back),y+.164),(*r.pt(b,back),y+.164),
                  (*r.pt(b,p),y),(*r.pt(a,p),y)])
    r.sill(a,b,y-.12,y+.018,p,p+.126,mat)
    for x in (a+.14,b-.24):
        r.sill(x,x+.105,y-.263,y-.112,p+.137,back+.068,DARK)


def retail(r,a,b,d,h,n,glass=METAL):
    for x,z in spans(a,b,n):
        floor=max(.087,r.datum(x+.18)+.064,r.datum(z-.18)+.064)
        r.sill(x+.04,x+.283,.025,h-.237,.264,d-.026,FACE)
        r.sill(x+.016,x+.329,.014,floor+.21,.217,d-.049,BASE)
        r.sill(x+.26,z-.021,h-.482,h-.039,.164,d-.051,DARK)
        r.sill(x+.279,z-.017,.011,floor,d-.692,d-.043,STONE)
        grid(r,x+.289,z-.026,floor,h-.442,d-.169,4,1,glass)
        r.quad(x+.324,z-.039,h-.874,h-.804,d-.204,glass)


def arti(r,a,b,d,dy,top):
    east=r.v>.89
    chamfer=r.length<5
    n=3 if east else (1 if chamfer else 6)
    retail(r,a,b,d,dy,n)
    for x,z in spans(a,b,n):
        if east or chamfer:
            # The clipped corner has glazing on a narrow third plane.
            grid(r,x+.28,z-.05,.108,dy-.426,d-.33,11 if east else 6,10,DARK,.047)
            r.sill(x+.246,z-.016,dy-.49,dy-.09,.39,d-.053,EDGE)
        for j in (1,2):
            lo=j*dy
            hi=(j+1)*dy
            trim(r,x,z,lo,hi,d,FACE,.245,(z-x)*(.67 if east else .48),4)
            r.sill(x+.047,x+.198,lo+.052,hi-.017,.122,.414,EDGE)
        r.sill(x+.014,z-.022,2*dy-.083,2*dy+.036,.114,.416,EDGE)
    r.sill(a,b,dy-.114,dy+.088,.052,d-.013,SCREEN)
    r.sill(a,b,top-.513,top-.015,.047,d-.035,FACE)
    r.sill(a,b,top-.587,top-.476,.038,.39,STONE)
    if not east:
        return
    # The small crest is centered over the gridded display windows.
    mid=(a+b)/2
    for j in range(16):
        x,z=mid-2.96+5.92*j/16,mid-2.96+5.92*(j+1)/16
        y,w=[top+1.035*sin(pi*t/16) for t in (j,j+1)]
        r.m.face(FACE,[(*r.pt(x,.047),top-.067),(*r.pt(x,.047),y),
                       (*r.pt(z,.047),w),(*r.pt(z,.047),top-.067)])
        r.m.face(FACE,[(*r.pt(z,.47),top-.067),(*r.pt(z,.47),w),
                       (*r.pt(x,.47),y),(*r.pt(x,.47),top-.067)])
        r.m.face(EDGE,[(*r.pt(x,.47),y),(*r.pt(z,.47),w),
                       (*r.pt(z,.047),w),(*r.pt(x,.047),y)])


def justo(r,a,b,d,dy,top):
    # Green fascia wraps a small corner. A two-storey arch marks the
    # center of the wider front between different projecting galleries.
    if r.length<5:
        # The lower OSM wedge contains the stepped shop corner.
        r.sill(a,b,2.24,2.99,.016,d-.016,ACCENT)
        grid(r,a,b,.077,2.21,d*.64,3,1,EDGE)
        for y,h in ((3.02,5.892),(5.91,9.6)):
            r.sill(a,b,y,h-1.592,.082,d-.031,FACE)
            r.sill(a,b,h-.327,h-.03,.093,d-.048,EDGE)
            grid(r,a+.025,b-.025,h-1.61,h-.294,d*.645,3,1)
            visor(r,a+.013,b-.012,h-.355,.023,.294)
        return
    side=r.v>.8
    retail(r,a,b,d,dy,2 if side else 5,EDGE)
    r.sill(a,b,dy-.592,dy+.154,.046,d-.023,ACCENT)
    r.sill(a,b,dy-.65,dy-.559,.028,d-.08,SCREEN)
    r.sill(a,b,top-.246,top-.024,.044,d-.071,DARK)
    c=a+(b-a)*.52
    if side:
        sections=[(a,b)]
    else:
        sections=[(a,c-1.28),(c+1.28,b)]
        r.sill(c-1.31,c+1.31,dy+.107,dy+1.042,.266,d-.01,FACE)
        arch(r,c-1.089,c+1.089,dy+.938,dy*3+.711,.137,d-.013,.994,FACE,EDGE)
        r.sill(c-1.26,c+1.26,dy*3+.673,top-.16,.205,d-.059,FACE)
        r.sill(c-1.38,c+1.38,dy*2-.243,dy*2-.078,.041,1.098,TILE)
        grid(r,c-1.078,c+1.078,dy+.96,dy*3-.621,d-.167,3,2)
    for l,t in sections:
        for j in (1,2):
            lo,hi=j*dy,(j+1)*dy
            r.sill(l,t,lo+.044,lo+.895,.137,d-.064,FACE)
            r.sill(l,t,hi-.391,hi-.03,.227,d-.031,EDGE)
            extent=t-l
            stops=[l,l+.287*extent,l+.689*extent,t]
            for i,(x,z) in enumerate(zip(stops,stops[1:])):
                r.sill(x+.012,x+.239,lo+.801,hi-.344,.237,d-.017,FACE)
                grid(r,x+.293,z-.047,lo+.846,hi-.32,d-.244,3,1)
                if (j==2 and i!=1) or side:
                    r.sill(x+.27,z-.033,lo+.864,lo+1.377,.277,.646,FACE)
            visor(r,l+.043,t-.053,hi-.344,.022,1.43)
            r.sill(l+.046,t-.042,hi-.532,hi-.437,.026,.227,DARK)
        for x,z in spans(l,t,2):
            trim(r,x,z,3*dy,top,d,width=1.76)


def court(r,a,b,d,top):
    # The screen is a solid light panel with small recess marks. Its
    # two-level cutout and soffit are separate from the gate behind it.
    h=5.36
    front=r.u>.89
    if r.v<-.9 and r.length<12:
        r.sill(a,b,.042,3.66,.354,d-.043,FACE)
        r.sill(a,b,h,top-.018,.052,d-.097,FACE)
        for x,z in spans(a,b,32):
            r.quad(x+.026,x+.063,h+.039,top-.072,.026,SCREEN)
        return
    if not front:
        r.sill(a,b,.014,top-.019,.129,d-.024,FACE)
        for j in range(1,5):
            y=top*j/5
            r.quad(a,b,y,y+.043,.098,SCREEN)
        return
    q=a+.412*(b-a)
    r.sill(a,b,h,top-.018,.053,d-.056,FACE)
    r.sill(q,b,.011,h+.042,.112,d-.017,FACE)
    r.sill(a,a+1.62,.017,h+.027,.77,d-.034,PLASTER)
    for k in range(28):
        y=h+.139+k*.253
        r.quad(a+.06,b-.062,y,y+.044,.038,SCREEN)
    for x,z in spans(a,b,99):
        r.quad(x+.028,x+.066,h+.117,top-.089,.023,SCREEN)
    r.sill(a+1.60,q,.078,.257,d-.96,d-.037,STONE)
    for x in (a+1.61,q-.25):
        r.sill(x,x+.174,.026,h-.116,d-.884,d-.027,DARK)
    r.sill(a+1.59,q-.069,2.325,2.444,d-.96,d-.694,METAL)
    grid(r,a+1.79,q-.26,.13,2.392,d-.835,23,1)
    for x in (b-5.42,b-2.071):
        r.sill(x,x+1.32,1.17,2.88,.081,d-.087,DARK)
        for j in range(7):
            y=1.26+j*.208
            r.quad(x+.088,x+1.227,y,y+.071,.052,METAL)


def koroni(r,a,b,d,dy,top):
    # The projecting white grid is on the western side. Facing the
    # building from Calle 50 it appears left of the gray balconies.
    long=r.length>20
    retail(r,a,b,d,dy,8 if long else 2)
    cut=a+(b-a)*.581
    r.sill(a,b,top-.17,top-.008,.054,d-.034,EDGE)
    if not long:
        for j in (1,2):
            trim(r,a,b,dy*j,dy*(j+1),d,p=.217,width=(b-a)*.34,cols=5)
        return
    for j in (1,2):
        lo,hi=dy*j,dy*(j+1)
        r.sill(cut,b,lo-.029,lo+.837,.067,d-.071,FACE)
        r.sill(cut,b,hi-.452,hi-.062,.081,d-.036,FACE)
        for x,z in spans(cut,b,3):
            r.sill(x+.017,x+.289,lo+.805,hi-.427,.079,d-.016,FACE)
            r.quad(x+.248,z-.019,lo+.78,hi-.42,.475,PANE)
            grid(r,x+.263,z-.052,lo+.799,hi-.396,.336,8,4,EDGE,.057)
        limits=[a,a+.181*(cut-a),(a+cut)/2,a+.798*(cut-a),cut]
        for i,(x,z) in enumerate(zip(limits,limits[1:])):
            r.sill(x+.029,z-.039,lo-.041,lo+.243,.021,d-.009,ACCENT)
            r.sill(x+.049,z-.052,lo+.239,lo+.938,.085,.576,ACCENT)
            r.sill(x+.037,x+.336,lo+.218,hi-.033,.316,d-.016,FACE)
            r.sill(x+.05,z-.086,lo+.938,lo+1.027,.089,.381,SCREEN)
            grid(r,x+.294,z-.089,lo+.422,hi-.36,d-.238,5,3,EDGE)
            if i%2:
                r.sill(x+.63,x+1.48,lo+1.399,lo+2.036,.816,1.522,EDGE)
                for k in range(4):
                    y=lo+1.46+k*.137
                    r.quad(x+.711,x+1.36,y,y+.063,.782,STONE)
    for x in (cut,(a+cut)/2):
        r.sill(x-.513,x+.548,dy-.103,top-.063,.046,d-.01,EDGE)
        for j in range(13):
            h=dy+.16+j*.386
            for k in range(3):
                p=x-.366+k*.263
                r.quad(p,p+.146,h,h+.208,.016,STONE)


def galindo(r,a,b,d,dy,top):
    east=r.v>.86
    height=top
    if height>11:
        # Tall single arch in the four-storey OSM part. The crosspiece
        # above the entry and the glazing sit behind a thick pale rim.
        r.sill(a,b,.018,.331,.18,d-.025,BASE)
        for x in (a,b-.775):
            r.sill(x,x+.77,.223,height-.076,.167,d-.036,EDGE)
        arch(r,a+.875,b-.871,.307,top-.388,.048,d-.027,2.25,EDGE,FACE)
        r.sill(a,b,3.14,3.53,.057,d-.056,FACE)
        grid(r,a+.818,b-.773,3.449,top-2.704,d-.164,4,3,METAL)
        grid(r,a+.858,b-.883,.335,3.15,d-.19,3,1)
        r.sill(a,b,top-.478,top-.025,.039,d-.052,EDGE)
        r.sill(a,b,top-.117,top-.017,.021,d-.014,SCREEN)
        return
    if height<7:
        start=a+(b-a)*.61
        r.sill(a,start if east else b,.017,dy+.29,.174,d-.045,BASE)
        mosaic(r,a,start if east else b,.278,dy+.28,.118)
        n=4 if east else 7
        for x,z in spans(a,b,n):
            trim(r,x,z,dy,top-.044,d,p=.188,width=(z-x)*.759)
            for k in range(4):
                y=.54+k*.682
                r.quad(x+.02,z-.013,y,y+.04,.132,STONE)
        if east:
            r.sill(start,b,.21,dy+.23,d-.162,d-.022,DARK)
            r.sill(start,b,dy-.271,dy+.22,.042,d-.141,EDGE)
            r.sill(b-.425,b,.016,dy-.196,.156,d-.175,EDGE)
        visor(r,a,b,top-.258,.033,.93)
        return
    # The tall side ends in a projecting glass return. Three modest
    # round arches sit below the regular windows of the main wing.
    if east:
        end=b-4.64
        r.sill(a,b,.026,1.144,.15,d-.013,BASE)
        mosaic(r,a,b,.063,1.09,.126)
        for x,z in spans(a,end,3):
            r.sill(x+.017,x+.336,1.024,dy+.055,.232,d-.042,FACE)
            arch(r,x+.453,z-.174,1.076,dy+.17,.175,d-.039,.523,FACE,EDGE)
            grid(r,x+.464,z-.19,1.07,dy-.517,d-.205,4,2)
        for j in (1,2):
            for x,z in spans(a,end,3):
                trim(r,x,z,j*dy,(j+1)*dy,d,p=.292,width=(z-x)*.702,cols=3)
        r.sill(a,end,dy-.046,dy+.353,.133,d-.036,FACE)
        visor(r,a,end,2*dy+.491,.087,.726)
        start=end
    else:
        start=a
    r.sill(start,b,.021,dy-.211,.408,d-.018,BASE)
    mosaic(r,start,b,.176,dy-.289,.368)
    for j in (1,2):
        y,h=j*dy,(j+1)*dy
        r.sill(start,b,y-.31,y+.624,.021,d-.025,EDGE)
        r.sill(start,b,y+.508,y+.914,.152,d-.048,SCREEN)
        r.sill(start,b,h-.526,h-.331,.161,d-.039,TILE)
        r.quad(start,b,y+.804,h-.338,.332,PANE)
        grid(r,start,b,y+.957,h-.418,.196,3 if east else 8,1)
    visor(r,a,b,top-.189,.031,1.68)


def ped_sections(m,p,h):
    # The broad side wing has a lower tiled edge. The curved corner
    # rises above the arched gallery. All breaks are visual estimates.
    u,v=.98044,-.19682
    x,z=-783.10+14.66*u,-968.40+14.66*v
    seam=LineString([(x+42*v,z-42*u),(x-42*v,z+42*u)])
    high,low=sorted(split(p,seam).geoms,key=lambda q:q.centroid.x)
    center=Point(-782.69,-963.29)
    disk=center.buffer(3.055,quad_segs=12)
    rim=center.buffer(3.122,quad_segs=12)
    assert high.covers(rim)
    upper,lower=h-.919,6.57
    m.roof(high.difference(disk),upper,ROOF)
    m.roof(low,lower,ROOF)
    m.roof(rim,h,TILE)
    m.roof(rim.difference(disk),h-.144,DARK,True)
    for poly,y,head,slot in ((disk,upper,h-.144,EDGE),(rim,h-.144,h,TILE)):
        ring=list(orient(poly,sign=1).exterior.coords)
        for a,b in zip(ring,ring[1:]):
            Builder.wall(m,*a,*b,y,head,slot)
    walls=[]
    for part,cap in ((high,upper),(low,lower)):
        ring=list(orient(part,sign=1).exterior.coords)
        for a,b in zip(ring,ring[1:]):
            if seam.distance(Point(*a))<.005 and seam.distance(Point(*b))<.005:
                if part is high:
                    Builder.wall(m,*a,*b,lower,upper,FACE)
            else:
                walls.append((*a,*b,0,cap))
    return walls


def mosaic(r,a,b,lo,hi,p):
    # A staggered field of shallow warm/cool chips over a stone plinth.
    for j in range(max(1,round((hi-lo)/.35))):
        y=lo+.042+j*.346
        if y+.282>hi:
            break
        n=max(2,round((b-a)/.745))+(j%2)
        for k,(x,z) in enumerate(spans(a,b,n)):
            dx=(k*7+j*9)%5*.024
            slot=(STONE,SCREEN,BASE,DARK,STONE)[(k+3*j+k*j)%5]
            r.quad(x+.019+dx,z-.037,y,y+.236+.031*((2*k+j)%3),p,slot)


def bowed(r,a,b,top):
    # Chord of the clipped corner, bowed entirely inside the parcel.
    # The gallery window is set back between the two curved cornices.
    def band(lo,hi,offset,slot):
        for k in range(14):
            x=a+(b-a)*k/14
            z=a+(b-a)*(k+1)/14
            p=offset+.53*((k-7)/7)**2
            q=offset+.53*((k-6)/7)**2
            r.m.face(slot,[(*r.pt(x,p),lo),(*r.pt(x,p),hi),
                           (*r.pt(z,q),hi),(*r.pt(z,q),lo)])
            r.m.face(slot,[(*r.pt(x,1.174),hi),(*r.pt(z,1.174),hi),
                           (*r.pt(z,q),hi),(*r.pt(x,p),hi)])
            r.m.face(DARK,[(*r.pt(x,p),lo),(*r.pt(z,q),lo),
                           (*r.pt(z,1.174),lo),(*r.pt(x,1.174),lo)])
    band(.016,1.89,.215,BASE)
    band(1.84,3.46,.43,SMOKE)
    band(3.46,3.811,.046,EDGE)
    band(3.78,5.32,.219,FACE)
    band(5.321,7.02,.493,PANE)
    band(7.02,top-.202,.157,FACE)
    band(top-.245,top-.056,.065,TILE)
    for x,z in spans(a,b,5):
        p=.402+.53*(2*(x-a)/(b-a)-1)**2
        r.sill(x+.024,x+.123,5.28,7.06,p,1.15,EDGE)


def pedrechi(r,a,b,d,dy,top):
    if .38<r.u<.7:
        bowed(r,a,b,top)
        return
    north=r.u>.89
    if top<7:
        r.sill(a,b,.017,1.442,.278,d-.037,BASE)
        mosaic(r,a,b,.146,1.411,.242)
        for x,z in spans(a,b,max(2,round((b-a)/3.98))):
            trim(r,x,z,1.413,4.375,d,p=.377,width=1.592)
        r.sill(a,b,4.239,4.907,.205,d-.028,EDGE)
        r.sill(a,b,top-.364,top-.021,.132,d-.021,FACE)
        grid(r,a,b,4.843,top-.324,d-.161,7,1)
        visor(r,a,b,top-.241,.045,1.312)
        return
    end=r.v<-.8
    if not north and not end:
        r.sill(a,b,.027,1.331,.285,d-.052,BASE)
        for j in range(3):
            for x,z in spans(a,b,max(2,round((b-a)/4.3))):
                trim(r,x,z,j*dy,(j+1)*dy,d,p=.354,width=(z-x)*.53)
        visor(r,a,b,top-.205,.027,.914)
        return
    mid=b
    # Deep, high arch above the plinth on each exposed street face.
    c=(a+mid)/2
    w=2.227 if north else 1.97
    r.sill(a,mid,.012,2.515,.203,d-.015,BASE)
    mosaic(r,a,mid,.243,2.38,.177)
    r.sill(a,mid,2.407,2.659,.097,d-.013,EDGE)
    arch(r,c-w,c+w,2.534,6.541,.132,d-.048,1.924,FACE,EDGE)
    for x,z in ((a,c-w-.122),(c+w+.122,mid)):
        if north:
            trim(r,x,z,2.642,6.514,d,p=.216,width=1.68,cols=2)
        else:
            r.sill(x,z,2.642,6.514,.203,d-.029,FACE)
    grid(r,c-w,c+w,2.704,4.456,d-.206,6,2)
    r.sill(a,mid,6.481,6.843,.083,d-.05,FACE)
    r.sill(a,mid,top-.789,top-.022,.067,d-.027,FACE)
    r.quad(a,mid,6.842,top-.743,.491,PANE)
    grid(r,a,mid,6.777,top-.628,.324,10 if north else 5,2)
    visor(r,a,mid,top-.654,.024,.656)


def pacific(r,a,b,d,dy,top):
    front=r.u>.91
    east=r.v>.88
    west=r.a< -710
    n=max(2,round((b-a)/4.3))
    # The stair is aligned with the break between the two street walls.
    if front:
        if west:
            r.sill(b-1.24,b,.018,top-.014,.07,d-.023,FACE)
            b-=1.28
        else:
            r.sill(a,a+1.24,.022,top-.041,.103,d-.024,FACE)
            a+=1.28
    r.sill(a,b,.014,1.058,.152,d-.049,BASE)
    mosaic(r,a,b,.072,1.03,.122)
    for x,z in spans(a,b,n):
        r.sill(x+.02,x+.448,.956,dy-.046,.237,d-.041,FACE)
        if front and (west or x==a):
            arch(r,x+.632,z-.177,1.043,dy+.03,.124,d-.052,.74,FACE,EDGE)
        else:
            r.sill(x+.393,z-.022,dy-.382,dy-.026,.31,d-.05,FACE)
        for j in (1,2):
            lo,hi=dy*j,dy*(j+1)
            trim(r,x,z,lo,hi,d,p=.472,width=(z-x)*.556,cols=2)
            if j==1:
                visor(r,x+.342,z-.363,hi-.409,.017,1.126)
        if east:
            r.sill(x+.019,x+.23,dy-.156,2*dy+.18,.129,d-.029,EDGE)
    visor(r,a,b,dy+.171,.041,1.314)
    r.sill(a,b,top-.387,top-.036,.025,d-.024,TILE)
    r.sill(a,b,top-.514,top-.35,.074,d-.041,DARK)
    if front and west:
        r.sill(a,b,dy-.107,dy+.113,.024,d-.29,TILE)
        r.sill(a+.26,b-.283,1.097,1.407,.289,1.844,STONE)


def decorate(r,a,b,d,dy,top,n):
    key=r.m.ref
    if key==PATIO:
        court(r,a,b,d,top)
        return
    draw={ARTI:arti,JUSTO:justo,KORONI:koroni,GALINDO:galindo,
          PEDRECHI:pedrechi,PACIFIC:pacific}
    draw[key](r,a,b,d,dy,top)
