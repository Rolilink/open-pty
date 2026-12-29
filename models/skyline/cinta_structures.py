"""Calidonia park shelters and sports centre.

OSM supplies the footprints, use and some level counts. The form of the
superstructures is illustrative. See cinta.md for the source register.
"""
from math import ceil, dist
from cinta import Part, bar, blend, disk, kit, left, positive, shift, unit


def slab(e,part,ring,top):
    for _,(p,q) in kit.edges(ring):
        n=ceil(dist(p,q)/3)
        for i in range(n):
            a,b=blend(p,q,i/n),blend(p,q,(i+1)/n)
            part.face("Block",(*a,e.ground(a)-.22),(*b,e.ground(b)-.22),(*b,top),(*a,top))
    part.face("Curb",*((*p,top) for p in ring))


def pavilion(e,ref,open_sides):
    ring=positive(e.way(ref))
    floor=max(e.ground(p) for p in ring)+(.19 if open_sides else .35)
    depth=3.5 if open_sides else 3.1
    eave=floor+depth
    centre=tuple((min(vals)+max(vals))*.5 for vals in zip(*ring))
    body=Part(5,f"Park pavilion w{ref} · base and main roof")
    shade=Part(5,f"Mid Eave and arcade w{ref}")
    detail=Part(5,f"Near Flashing, slats and thresholds w{ref}")
    slab(e,body,ring,floor)
    # An open, hipped pavilion and a self-contained, screened service core.
    if not open_sides:
        # Two paths cross under the outboard corners. Inset the enclosed
        # core and keep posts out of the mapped pedestrian centreline.
        walls=[blend(centre,p,.63 if ref==146809910 else .79) for p in ring]
        body.prism("Plaster",walls,floor-.012,eave-.05,"Beam")
        for _,(p,q) in kit.edges(walls):
            u=unit(p,q)
            n=left(u)
            width=dist(p,q)
            if width<1.7:
                continue
            def along(t,off):
                return shift(shift(p,u,t*width),n,-off)
            bar(shade,"Screen",along(.04,.025),along(.96,.025),.055,floor+1.99,eave-.41)
            for j in range(4):
                h=floor+2.04+j*.159
                bar(detail,"Louvre",along(.055,.083),along(.945,.083),.106,h,h+.062)
            if width>4:
                for fraction in ((.35,.65) if width>9 else (.50,)):
                    c=along(fraction,.044)
                    bar(shade,"Recess",shift(c,u,-.67),shift(c,u,.67),.12,floor+.007,floor+2.23)
                    centre_p=shift(c,n,-.08)
                    bar(detail,"Cap",shift(centre_p,u,-.58),shift(centre_p,u,.58),.074,
                        floor+.014,floor+2.12)
                    bar(detail,"Ochre",shift(centre_p,u,.45),shift(centre_p,u,.504),.112,
                        floor+.93,floor+1.29)
    for _,(p,q) in kit.edges(ring):
        n=ceil(dist(p,q)/6.1)
        for j in range(n):
            open_corner=(ref==146659771 and j==0 and p[1]==min(v[1] for v in ring))
            setback=.79 if open_corner else .944
            a=blend(centre,blend(p,q,j/n),setback)
            body.prism("Plaster",disk(a,.18,6),floor-.03,eave+.04)
            shade.prism("Stone",disk(a,.236,6),floor,floor+.44)
            detail.prism("Screen",disk(a,.23,6),eave-.36,eave-.125)
        if open_sides and dist(p,q)>4.8:
            for t in (.24,.76):
                a=blend(centre,blend(p,q,t),.911)
                u=unit(p,q)
                bar(shade,"Seat",shift(a,u,-1.55),shift(a,u,1.55),.5,floor+.39,floor+.51)
                for s in (-1.25,1.25):
                    base=shift(a,u,s)
                    detail.prism("Beam",disk(base,.145,4),floor,floor+.4)
    roof=[blend(centre,p,1.065) for p in ring]
    top=[blend(centre,p,.203) for p in ring]
    body.prism("Beam",roof,eave-.21,eave,"Tile")
    for i,(p,q) in kit.edges(roof):
        a,b=top[i],top[(i+1)%len(ring)]
        body.face("Clay" if i%2==0 else "Tile",(*p,eave),(*q,eave),
                  (*b,eave+2.62),(*a,eave+2.62))
        bar(detail,"Plaster",p,q,.09,eave-.158,eave+.056)
    body.prism("Recess",top,eave+2.58,eave+2.98)
    shade.prism("Tile",[blend(centre,p,1.24) for p in top],eave+2.97,eave+3.12)
    for part in (body,shade,detail):
        part.finish()


def centre(e):
    """Two storeys on the stepped ten-corner boxing centre footprint."""
    ring=positive(e.way(300746718))
    b=max(e.ground(p) for p in ring)+.27
    shell=Part(5,"Atheyna Bylon w300746718 · hall and entrance")
    frames=Part(5,"Mid Hall · clerestory, eaves and vertical bays")
    grille=Part(5,"Near Hall · louvers, door bays and roof seams")
    slab(e,shell,ring,b)
    shell.prism("Plaster",ring,b-.012,b+9.6,"Roof")
    for _,(p,q) in kit.edges(ring):
        length=dist(p,q)
        u=unit(p,q)
        n=left(u)
        def at(d,depth):
            return shift(shift(p,u,d),n,-depth)
        def course(part,mat,a,c,d,w,low,high):
            bar(part,mat,at(a,d),at(c,d),w,b+low,b+high)
        course(shell,"Screen",0,length,.031,.09,.03,.81)
        course(shell,"Cap",0,length,.10,.33,9.21,9.87)
        course(frames,"Beam",0,length,.074,.20,4.16,4.38)
        if length<4:
            continue
        count=ceil(length/5.4)
        bay=length/count
        for j in range(count):
            start=bay*j
            end=start+bay
            # A deep eastern window band alternates with pale ribs. Keep
            # the large high windows set back from their metal sun screens.
            course(frames,"Rain",start+.22,end-.22,.049,.146,5.21,8.67)
            course(frames,"Plaster",start+.015,start+.28,.18,.48,.01,9.48)
            course(frames,"Iron",start+.27,end-.24,.13,.41,8.64,8.78)
            for k in range(1,4):
                d=start+bay*k/4
                course(grille,"Beam",d-.045,d+.045,.149,.157,5.22,8.69)
            for k in range(4):
                h=6.09+k*.56
                course(grille,"Louvre",start+.22,end-.21,.25,.278,h,h+.085)
            if length>24 and 0.26<(j+.5)/count<.62:
                course(frames,"Recess",start+.29,end-.24,.112,.16,.016,3.68)
                course(grille,"Rain",start+.59,end-.53,.22,.115,.021,3.05)
                course(grille,"Iron",start+bay/2-.04,start+bay/2+.04,.288,.08,.021,3.05)
                course(frames,"Red",start+.018,end-.018,.956,2.12,3.59,3.93)
                course(grille,"Chalk",start+.022,end-.022,2.034,.09,3.67,3.81)
            elif j%2==0:
                course(grille,"Screen",start+.65,end-.65,.054,.126,1.65,3.12)
                for k in range(6):
                    h=1.7+k*.24
                    course(grille,"Beam",start+.61,end-.61,.14,.125,h,h+.081)
    # A shallow raised ridge over the training floor. Span follows the
    # longest side so the estimated secondary roof stays inside the hall.
    p,q=max((pair for _,pair in kit.edges(ring)),key=lambda t:dist(*t))
    u=unit(p,q)
    v=left(u)
    def roof(d,across):
        return shift(shift(p,u,d),v,across)
    for off in (7.25,20.75):
        a,c=roof(1.6,off),roof(dist(p,q)-1.6,off)
        bar(shell,"Screen",a,c,11.92,b+9.59,b+10.54,"Beam")
        bar(shell,"Rain",a,c,10.54,b+10.53,b+11.08)
        bar(shell,"Roof",a,c,11.8,b+11.08,b+11.33,"Block")
        for j in range(1,25):
            d=1.6+(dist(p,q)-3.2)*j/25
            bar(grille,"Plaster",roof(d,off-5.84),roof(d,off+5.84),.075,
                b+11.31,b+11.42)
    for part in (shell,frames,grille):
        part.finish()


def build(env):
    if env.id=="cintanorte":
        pavilion(env,146659771,False)
    if env.id=="cintabalboa":
        pavilion(env,146809910,False)
        pavilion(env,146807908,False)
    if env.id=="cintasur":
        pavilion(env,695054643,True)
        centre(env)
