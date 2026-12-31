"""Street-facing shop and public-building profiles in Calidonia."""
# SPDX-License-Identifier: CC0-1.0
from math import atan2, cos, sin, pi
from block_towers import inset, shelf, street_piers
from east_parts import face, hedge, line_piers, section, shade
from facade_parts import fronts


def awning(f,a,c,high,depth,front,slot,drop=.38):
    # Inclined sheet, vertical hem and closed sides.
    b=f.b
    def p(t,u):
        return (*f.point(t,u),high-drop*(u-depth)/(front-depth))
    a1,c1,a2,c2=p(a,depth),p(c,depth),p(a,front),p(c,front)
    b.face(slot,[a1,c1,c2,a2])
    b.face(4,[(*q[:2],q[2]-.09)for q in (a2,c2,c1,a1)])
    b.wall(*a2[:2],*c2[:2],high-drop-.13,high-drop,slot)
    for l,r in [(a1,a2),(c2,c1)]:
        b.face(slot,[l,r,(*r[:2],r[2]-.1),(*l[:2],l[2]-.1)])


def presidente(b,p,h):
    # The narrow end and the row of metal shutters have different rhythms.
    b.palette[11]=0xb8b7ac
    core=inset(p,2.62)
    b.perimeter(core,0,h-1.62,7)
    long=face(b,core,330)
    n=13
    for j in range(n):
        a=.008+j*.984/n
        end=a+.93/n
        long.strip(a,end,.04,2.65,.16,14 if j%4 else 11)
        for i in range(7):
            long.strip(a,end,.21+i*.354,.265+i*.354,.196,6)
        long.strip(a-.004,a+.002,.04,2.94,.48,11)
    long.strip(.017,.981,2.84,3.35,2.53,11)
    line_piers(long,47,2.83,3.4,2.553,2,width=.067)
    for j in range(4):
        a=.03+j*.264
        long.strip(a,a+.137,3.41,3.88,2.57,5)
    f=face(b,core,240)
    f.strip(.008,.989,.04,2.68,.213,8)
    f.glazing(.036,.965,.05,2.68,1,9,gap=.085,depth=.273,apron=.03)
    # Rolled projecting corner. The shell stays recessed under the marquee.
    f.curve(.01,.988,2.48,3.31,.12,1.68,.85,11,18)
    f.curve(.014,.993,2.46,2.61,.14,1.72,.85,2,18)
    for i in range(23):
        z=.028+i*.042
        f.strip(z,z+.006,2.62,3.3,1.75+.85*sin(z*pi),2)
    f.strip(.013,.978,3.32,h-1.24,.51,7)
    f.strip(.284,.755,h-1.27,h,.56,7)
    f.strip(.261,.78,h-.18,h,.806,2)
    f.strip(.763,.939,3.95,4.18,.86,5)
    f.strip(.04,.27,3.95,4.18,.86,5)
    for j in range(6):
        u=.303+j*.078
        f.strip(u,u+.012,4.49,h-.216,.801,7)
    for j in range(5):
        a=.313+j*.078
        f.strip(a,a+.06,3.39,4.64,.605,6)
        for i in range(6):
            f.strip(a,a+.06,3.5+i*.163,3.54+i*.163,.658,11)
    for a,c in [(.059,.235),(.79,.945)]:
        f.strip(a,c,4.2,4.341,.94,2)
        f.strip(a,c,4.34,4.92,.68,7)
    f.piers([(.027,.063),(.908,.939)],0,2.53,2.18,7)
    shelf(b,inset(p,.82),h-1.65,h-1.49,7,True)


def costo(b,p,h):
    shade(b,p,2.58,setback=3.47,step=7.6)
    block=inset(p,.61)
    b.perimeter(block,2.58,h-.24,7)
    for f in fronts(b,block,5.1):
        if f.aspect(77)>.83 or f.aspect(168)>.74:
            f.strip(.003,.997,3.42,h-1.45,.41,5)
            f.strip(.002,.998,2.62,2.85,.56,11)
            if f.aspect(77)>.83:
                for i in range(5):
                    a=.02+.193*i
                    awning(f,a,a+.187,2.76,.017,.57,5 if i%2 else 14,.28)
        else:
            f.glazing(.049,.953,4.03,4.95,1,max(2,round(f.length/2.04)),gap=.19,hue=6)
            f.strip(.015,.972,3.78,3.99,.46,2)
    shelf(b,p,h-.28,h,7,True)


def novey(b,p,h):
    # June 2026. Concentrate the blue lozenge screen on the projecting end.
    # The side walls and upper storage floor remain largely opaque.
    b.palette[14]=0x1c83c7
    b.palette[11]=0x88bddf
    shade(b,p,2.46,setback=3.51,step=8.31)
    core=inset(p,1.33)
    b.perimeter(core,2.46,h-.24,7)
    for f in fronts(b,core,5.43):
        if f.aspect(75)<.27:
            continue
        f.strip(.008,.991,2.61,h-.31,.33,7)
        f.strip(.009,.991,2.35,2.64,1.23,11)
        n=max(3,round(f.length/6.7))
        line_piers(f,n,2.645,h-.39,.47,2,width=.11)
        if f.aspect(72)<.89 or f.length>32:
            continue
        a,c=.34,.81
        lo,hi=2.85,h-.055
        f.strip(a,c,lo,hi,.81,14)
        # Clip both diagonals of the lattice to the observed panel.
        def point(i,y,offset):
            return (*f.point(a+i/f.length,.871+offset),lo+y)
        width,height=(c-a)*f.length,hi-lo-.076
        for j in range(-4,11):
            for flip in [0,1]:
                start=j*1.62
                i,k=max(0,-start),min(width,height-start)
                if k-i<.08:
                    continue
                u,v=i+start,k+start
                if flip:
                    u,v=height-u,height-v
                off=flip*.031
                b.face(11,[point(i,u,off),point(i,u+.067,off),
                           point(k,v+.067,off),point(k,v,off)])
        f.strip(.076,.28,lo,hi-.2,.76,6)
        f.strip(.045,.106,.13,lo-.03,1.04,7)
    shelf(b,inset(p,.15),h-.24,h,7,True)


def showroom(b,p,h):
    shade(b,p,3.39,setback=4.03,step=7.95)
    core=inset(p,2.95)
    b.perimeter(core,3.39,h-.33,7)
    for t in fronts(b,core,5.6):
        if t.aspect(257)>.71 or t.aspect(165)>.77:
            t.strip(.016,.981,3.31,4.79,2.81,7)
            t.strip(.013,.983,3.26,3.48,2.94,11)
            t.strip(.022,.981,4.77,h-.329,.69,7)
            t.strip(.018,.982,h-.43,h-.31,1.21,2)
            t.strip(.019,.15,0,4.62,2.72,7)
            t.strip(.776,.801,0,3.47,2.47,5)
            line_piers(t,8,.04,3.38,.68,11,width=.14)
    shelf(b,inset(p,1.43),h-.36,h,1,True)


def university(b,p,h):
    # Long cream wall with individual tiled eyebrows over small window groups.
    b.palette[1]=0x956044
    core=inset(p,1.55)
    b.perimeter(core,0,h-.814,7)
    for f in fronts(b,core,3.23):
        n=max(1,round(f.length/5.13))
        for i in range(n):
            a=.035+.93*i/n
            c=a+.626/n
            for v in [.13,2.93]:
                f.strip(a,c,v+.58,v+2.13,.118,2)
                f.glazing(a+.034/n,c-.025/n,v+.67,v+2.08,1,3,hue=6,depth=.155,gap=.178,apron=.049)
                f.strip(a-.03/n,c+.03/n,v+.54,v+.73,.245,5)
                awning(f,a-.031/n,c+.059/n,v+2.54,.037,1.37,1,.356)
        f.strip(.011,.989,.136,.429,.46,5)
    shelf(b,inset(p,.095),h-.836,h-.68,5,True)
    b.pitch(inset(p,.14),"hipped",h-.68,h)


def cuba(b,p,h):
    # Preserve the hipped plan. Tree cover limits detail on the garden flank.
    core=inset(p,.61)
    b.perimeter(core,0,h-.83,7)
    for f in fronts(b,core,3):
        n=max(1,round(f.length/4.7))
        for j in range(n):
            a=(.27+j)/n
            c=(.747+j)/n
            for v in [.18,2.79]:
                f.strip(a,c,v+.62,v+2.11,.133,2)
                f.glazing(a+.052/n,c-.052/n,v+.7,v+2.08,1,3,hue=13,depth=.193,gap=.149,apron=.064)
            awning(f,a-.027/n,c+.027/n,2.49,.127,.57,5,.183)
    t=face(b,core,240)
    t.strip(.39,.594,.28,2.61,.33,6)
    t.strip(.341,.647,2.6,2.94,.58,7)
    t.piers([(.35,.383),(.599,.631)],0,2.67,.48,7)
    shelf(b,inset(p,.073),h-.89,h-.76,7,True)
    b.palette[1]=0x985e41
    b.pitch(inset(p,.11),"hipped",h-.76,h)


def service(b,p,h):
    # Thin eaves mediate between the lawn and the upper wall on the bay.
    lobby=inset(p,3.44)
    b.perimeter(lobby,0,2.73,14)
    street_piers(b,inset(p,1.5),0,2.72,5.61,.309,.317,7)
    for t in fronts(b,lobby,2.61):
        t.glazing(.043,.953,.34,2.39,1,max(2,round(t.length/2.2)),hue=3,gap=.14)
    core=inset(p,1.23)
    shelf(b,inset(p,.13),2.63,2.881,7,True)
    b.perimeter(core,2.83,h-.49,7)
    for f in fronts(b,core,3.7):
        n=max(1,round(f.length/4))
        for i in range(n):
            a=(i+.109)/n
            f.strip(a,a+.63/n,3.53,5.23,.24,11)
            f.glazing(a+.063/n,a+.584/n,3.58,5.21,1,2,hue=6,depth=.32,gap=.071,apron=.04)
        if f.length>8.1:
            f.strip(.065,.29,3.1,3.44,.54,11)
    shelf(b,p,h-.54,h-.294,6,True)
    shelf(b,inset(p,.13),h-.31,h,7)


def metro(b,p,h,bearing,*,floor=None):
    # A light entrance cage above an open pedestrian route. No inferred subway.
    b.palette[13]=0x138994
    b.palette[14]=0x1b494e
    b.palette[11]=0x819b9e
    raised=b.ref=="w600887239"
    plinth=raised or b.ref=="w385869416" or floor is not None
    peak=h
    if raised:
        h-=.342
    eave=2.371 if raised else h-min(.74,h*.23)
    frame=inset(p,.58)
    street_piers(b,frame,.18,eave,4.65,.183,.182,2)
    if floor is not None:
        floor(b,p,bearing)
    else:
        shelf(b,p,0,.19,7 if plinth else 11)
    for f in fronts(b,frame,2.41):
        if f.length<8.45:
            f.strip(.017,.981,eave-.164,h-.103,.49,13)
            continue
        if plinth:
            if floor is not None:
                f.strip(.001,.999,0,.738,.483,7)
                f.strip(.002,.997,.704,.759,.524,2)
            else:
                f.strip(.001,.999,.173,.585,.471,7)
                f.strip(.002,.997,.566,.601,.49,2)
            f.strip(.001,.999,eave-.197,h-.093,.524,14)
            for j in range(2):
                f.strip(.003,.997,eave-.19+j*.049,eave-.171+j*.049,.553,11)
        else:
            f.strip(.023,.981,.23,.52,.4,11)
        f.strip(.049,.951,.52,eave-.21,.162,14)
        n=max(4,round(f.length/1.29))
        f.glazing(.05,.947,.59,eave-.214,1,n,depth=.189,gap=.045,apron=.025,hue=3)
        line_piers(f,n,.37,eave,.278,11,width=.069)
        f.strip(.002,.998,eave-.192,h-.094,.535,14 if plinth else 13)
        f.strip(.055,.13,eave+.12,h-.19,.57,7)
    shelf(b,inset(p,.06),eave-.22,eave-.125,6,True)
    shelf(b,inset(p,.16),h-.224,h-.101,14,True)
    shelf(b,p,h-.119,h,7,True)
    if raised:
        # Raised rail and brackets visible above the Lotería roof in the
        # west entrance capture. Leave actual sky between support brackets.
        f=face(b,frame,60)
        for j in range(7):
            t=.156+j*.121
            shelf(b,section(f,t-.004,t+.004,-1.79,.141),h-.01,peak-.131,11)
        def tube(t,i):
            a=i*pi/4
            return (*f.point(t,.094+.075*cos(a)),peak-.075+.075*sin(a))
        for i in range(8):
            b.face(11,[tube(.141,i),tube(.141,i+1),tube(.902,i+1),tube(.902,i)])
        # The compact street mesh accepts triangles and quads only.
        for i in range(1,7):
            b.face(11,[tube(.141,k)for k in (0,i+1,i)])
            b.face(11,[tube(.902,k)for k in (0,i,i+1)])
    # The stair lip stops short of the open end.
    short=face(b,frame,bearing)
    for a in [.043,.918]:
        shelf(b,section(short,a,a+.033,-2.07,.36),.18,.82,11)
        shelf(b,section(short,a,a+.033,-2.07,.36),.81,.91,14)


def minor_church(b,p,h,key):
    if key!=b.ref:
        # A low slender entrance tower is a distinct two-level part.
        shelf(b,p,0,h,5)
        for t in fronts(b,inset(p,.135),1.51):
            t.strip(.425,.565,.89,h-.39,.134,6)
        return
    second=key=="w384118432"
    shell=inset(p,1.12)
    b.perimeter(shell,0,h-.82,7)
    for t in fronts(b,shell,3.23):
        if not second:
            t.glazing(.041,.941,.79,h-.88,1,max(1,round(t.length/2.53)),hue=14,gap=.54)
        elif t.aspect(61)>.36:
            t.glazing(.23,.74,3.18,4.25,1,3,hue=14,gap=.49)
        else:
            t.strip(.029,.958,h-1.3,h-1.13,.47,2)
        t.strip(.04,.941,.58,.88,.58,5)
    f=face(b,shell,61 if second else 347)
    f.strip(.31,.714,0,2.25,.251,8)
    f.strip(.22,.79,2.13,2.37,1.05,7)
    f.piers([(.229,.27),(.75,.786)],0,2.29,1,5)
    if second:
        hedge(f,.081,.213,0,6,1.03,1.56)
    b.pitch(shell,"hipped" if second else "gabled",h-.82,h)
