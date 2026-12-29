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


def service_pavilion(e,ref):
    ring=positive(e.way(ref))
    floor=max(e.ground(p) for p in ring)+.35
    eave=floor+3.1
    centre=tuple((min(vals)+max(vals))*.5 for vals in zip(*ring))
    body=Part(5,f"Park pavilion w{ref} · base and main roof")
    shade=Part(5,f"Mid Eave and arcade w{ref}")
    detail=Part(5,f"Near Flashing, slats and thresholds w{ref}")
    slab(e,body,ring,floor)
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


def south_gazebo(e):
    """Open shelter on w695054643 v2. Only the slab and shelter use are mapped."""
    ring=positive(e.way(695054643))
    floor=max(e.ground(p) for p in ring)+.19
    eave=floor+3.5

    # Keep the extra point on the mapped slab. A split along the nearly
    # straight side must not introduce a fifth hip or an extra colonnade.
    def bend(i):
        a,b,c=ring[i-1],ring[i],ring[(i+1)%len(ring)]
        return abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))/(dist(a,b)*dist(b,c))

    skip=min(range(len(ring)),key=bend)
    assert len(ring)==5 and bend(skip)<.01
    corners=[p for i,p in enumerate(ring) if i!=skip]
    assert all(bend(i)>.95 for i in range(len(ring)) if i!=skip)
    centre=tuple((min(v)+max(v))*.5 for v in zip(*ring))
    body=Part(5,"Park pavilion w695054643 · deck, columns and hipped roof")
    shade=Part(5,"Mid Gazebo · beams, crown and benches")
    detail=Part(5,"Near Gazebo · rafters, roof seams and slatted seats")
    slab(e,body,ring,floor)
    roof=[blend(centre,p,1.065) for p in corners]
    top=[blend(centre,p,.203) for p in corners]

    def rafter(part,mat,p,q,lo,hi,width,depth):
        # The roof and underside have matching pitches. Seats at the
        # bearing beams and the crown are embedded by a few centimetres.
        n=left(unit(p,q))
        def row(at,h):
            a,b=shift(at,n,width/2),shift(at,n,-width/2)
            return [(*a,h),(*b,h),(*b,h-depth),(*a,h-depth)]
        a,b=row(p,lo),row(q,hi)
        part.face(mat,*reversed(a))
        part.face(mat,*b)
        for i in range(4):
            part.face(mat,a[i-1],a[i],b[i],b[i-1])

    for i,(p,q) in kit.edges(roof):
        a,b=top[i],top[(i+1)%4]
        # Hipped shell with a visible sloping soffit at street level.
        body.face("Clay" if i%2==0 else "Tile",
                  (*p,eave),(*q,eave),(*b,eave+2.62),(*a,eave+2.62))
        body.face("Plaster",(*a,eave+2.48),(*b,eave+2.48),
                  (*q,eave-.14),(*p,eave-.14))
        body.face("Beam",(*q,eave),(*p,eave),(*p,eave-.14),(*q,eave-.14))
        bar(shade,"Plaster",p,q,.095,eave-.205,eave+.041)

        # Four hip rafters and a series of lighter common rafters.
        for j in range(6):
            t=j/6
            u,v=blend(p,q,t),blend(a,b,t)
            rafter(shade if j==0 else detail,"Timber",u,v,
                   eave-.108,eave+2.512,.18 if j==0 else .113,.19)
        for j in range(12):
            t=j/12
            rafter(detail,"Brick" if j==0 else "Clay",blend(p,q,t),blend(a,b,t),
                   eave+.05,eave+2.67,.132 if j==0 else .054,.089)

        # Set the posts on thirds. Benches occupy the outer bays, leaving
        # the central bay clear for walking through in either direction.
        l,r=blend(centre,p,.944/1.065),blend(centre,q,.944/1.065)
        u=unit(l,r)
        bar(body,"Timber",l,r,.24,eave-.43,eave+.253)
        for j in range(3):
            post=blend(l,r,j/3)
            body.prism("Plaster",disk(post,.179,8),floor-.025,eave-.412)
            shade.prism("Stone",disk(post,.24,8),floor-.014,floor+.45)
            shade.prism("Beam",disk(post,.228,8),eave-.65,eave-.415)
            for sign in (-1,1):
                if j==0 and sign<0:
                    continue
                # Seat the braces inside the column on opposite sides of its axis.
                rafter(detail,"Timber",shift(post,u,sign*.072),shift(post,u,sign*.90),
                       eave-1.00,eave-.31,.132,.163)
        rafter(detail,"Timber",shift(r,u,-.072),shift(r,u,-.90),eave-1,eave-.31,.132,.163)
        for t in (1/6,5/6):
            seat=blend(centre,blend(l,r,t),.953)
            for d in (-1.01,1.01):
                leg=shift(seat,u,d)
                bar(shade,"Beam",shift(leg,left(u),-.224),shift(leg,left(u),.224),
                    .14,floor-.015,floor+.396)
            bar(shade,"Seat",shift(seat,u,-1.45),shift(seat,u,1.45),
                .49,floor+.375,floor+.452)
            for j in range(4):
                slat=shift(seat,left(u),(j-1.5)*.12)
                bar(detail,"Timber",shift(slat,u,-1.43),shift(slat,u,1.43),
                    .102,floor+.443,floor+.494)

    # Retain the estimated clerestory height and frame the recess above.
    body.prism("Recess",top,eave+2.475,eave+2.98)
    shade.prism("Timber",[blend(centre,p,1.027) for p in top],
                eave+2.335,eave+2.489)
    for _,(a,b) in kit.edges(top):
        for j in range(3):
            bar(detail,"Louvre",a,b,.107,eave+2.695+j*.105,eave+2.745+j*.105)
    body.prism("Tile",[blend(centre,p,1.24) for p in top],eave+2.97,eave+3.12)
    for part in (body,shade,detail):
        part.finish()


def _centre_roof(ring,b,frames):
    """Twin low pitches over the stepped v6 outline, with a central drainage gap."""
    roof=Part(5,"Hall · stepped roof and raised ridges")
    seams=Part(5,"Near Hall · roof seams and flashings")

    # Mitre the continuous parapet at all ten corners, including the
    # oblique return. The shallow coping projects just 12 cm at each face.
    normals=[left(unit(p,q)) for _,(p,q) in kit.edges(ring)]
    def offset(i,d):
        u,v=normals[i-1],normals[i]
        return shift(ring[i],shift(u,v),-d/(1+u[0]*v[0]+u[1]*v[1]))

    rim=ring
    h=9.22
    for mat,d,z in (("Beam",.12,9.31),("Cap",.12,9.87),
                    ("Curb",-.23,9.87),("Iron",-.23,9.60)):
        nxt=[offset(i,d) for i in range(len(ring))]
        for i,(p,q) in kit.edges(rim):
            roof.face(mat,(*p,b+h),(*q,b+h),(*nxt[(i+1)%len(ring)],b+z),(*nxt[i],b+z))
        rim,h=nxt,z
    roof.face("Roof",*((*p,b+h) for p in rim))

    # Set the two shallow ridges along the long east wall. Measure the
    # west eave back from each step instead of extending a rectangular
    # roof over the cutouts. The narrow strip of glass is a roof light.
    origin=ring[9]
    u=unit(origin,ring[0])
    v=left(u)
    def project(i,axis):
        dx,dy=ring[i][0]-origin[0],ring[i][1]-origin[1]
        return dx*axis[0]+dy*axis[1]
    def plan(x,y):
        return shift(shift(origin,u,x),v,y)
    def vertex(x,y,z):
        return (*plan(x,y),b+z)

    inset=1.6
    north=project(1,u)-inset
    narrow=project(1,v)-inset
    split=narrow/2
    for west in (False,True):
        south=project(7,u)+inset if west else inset
        east=split+.8 if west else inset
        ridge=(east+narrow)/2 if west else (east+split-.8)/2
        # Stations in increasing order from the south end of each run.
        spans=[(north,split-.8)]
        if west:
            spans=[(project(5,u)-inset,project(5,v)-inset),
                   (project(3,u)-inset,project(4,v)-inset),(north,narrow)]
        outline=[(south,ridge),(south,east),(north,east),(north,ridge)]
        for j in reversed(range(len(spans))):
            end,edge=spans[j]
            start=spans[j-1][0] if j else south
            outline.extend(((end,edge),(start,edge)))

        def sheet(x,y,lift=0):
            return vertex(x,y,11.33-.048*abs(y-ridge)+lift)
        roof.face("Block",*(sheet(*p) for p in outline[:4]))
        roof.face("Block",*(sheet(*p) for p in [outline[0],*outline[3:]]))
        for _,(a,c) in kit.edges(outline):
            p,q=plan(*a),plan(*c)
            kit.wall(roof,"Screen",p,q,b+9.60,b+9.94)
            kit.wall(roof,"Rain",p,q,b+9.94,b+10.32)
            roof.face("Roof",vertex(*a,10.32),vertex(*c,10.32),sheet(*c),sheet(*a))
            axis=unit(p,q)
            count=ceil(dist(p,q)/3.2)
            for j in range(1,count):
                mid=blend(p,q,j/count)
                bar(frames,"Iron",shift(mid,axis,-.055),shift(mid,axis,.055),
                    .14,b+9.90,b+10.36)
        bar(roof,"Cap",plan(south+.06,ridge),plan(north-.06,ridge),.28,b+11.28,b+11.42)

        # Fold the seams along the pitches, stopping before the ridge cap
        # and changing their lengths at the two western setbacks.
        count=round((north-south)/1.75)
        for j in range(1,count):
            x=south+(north-south)*j/count
            edge=next(y for end,y in spans if x<=end)
            for low,high in ((east+.12,ridge-.21),(ridge+.21,edge-.12)):
                def fold(y):
                    return sheet(x-.06,y),sheet(x,y,.06),sheet(x+.06,y)
                a,m,c=fold(low)
                d,r,f=fold(high)
                seams.face("Stone",a,m,r,d)
                seams.face("Curb",m,c,f,r)
                seams.face("Stone",a,c,m)
                seams.face("Stone",d,r,f)
    roof.finish()
    seams.finish()


def _centre_approach(e,entry,at,x,junction,b):
    """Estimated landing and flared walk to the w695054647/648 junction."""
    # Meet the existing 2 m path just inside its edge and below its
    # paving. Use the same terrain datum without covering the route.
    run=dist(at(x),junction)-.78
    prev=None
    for d in (0,2.1,5,8,11,run):
        width=2.58 if d<=2.1 else 1.51
        row=[]
        for s in (-width,-width+.16,width-.16,width):
            v=at(x+s,d)
            top=b if d<=2.1 else e.ground(v)+.318
            row.append((*v,top))
        if prev:
            # Build the border into the walk so the finishes share edges.
            for k,mat in enumerate(("Stone","Curb" if d==2.1 else "Flagstone","Stone")):
                entry.face(mat,prev[k],row[k],row[k+1],prev[k+1])
            for a,c in ((prev[0],row[0]),(row[-1],prev[-1])):
                entry.face("Block",(*a[:2],e.ground(a[:2])-.12),
                           (*c[:2],e.ground(c[:2])-.12),c,a)
        prev=row


def centre(e):
    """w300746718 v6. Only the outline, use and two levels are mapped."""
    ring=positive(e.way(300746718))
    b=max(e.ground(p) for p in ring)+.27
    shell=Part(5,"Atheyna Bylon w300746718 · hall and entrance")
    frames=Part(5,"Mid Hall · clerestory, eaves and vertical bays")
    grille=Part(5,"Near Hall · louvers and window divisions")
    entry=Part(5,"Hall · south threshold, canopy and estimated approach")
    doors=Part(5,"Near Hall · entrance leaves, pulls and canopy trim")

    # The two side paths meet opposite the south wall. There is no
    # mapped door. Use their junction for one modest, recessed entrance.
    junction=e.way(695054648)[0]
    for i,(p,q) in kit.edges(ring):
        length=dist(p,q)
        u=unit(p,q)
        n=left(u)
        def at(d,depth=0):
            return shift(shift(p,u,d),n,-depth)
        def course(part,mat,a,c,back,front,low,high):
            depth=(back+front)/2
            bar(part,mat,at(a,depth),at(c,depth),front-back,b+low,b+high)
        def wall(mat,a,c,low,high):
            kit.wall(shell,mat,at(a),at(c),b+low,b+high)
        def opening(mat,a,c,low,high,recess):
            # Cut into the wall. Wind the four returns towards the void.
            outer=[(*at(x),b+y) for x,y in ((a,low),(c,low),(c,high),(a,high))]
            inner=[(*shift(v,n,recess),v[2]) for v in outer]
            for k,finish in enumerate(("Beam","Stone","Block","Stone")):
                j=(k+1)%4
                shell.face(finish,outer[k],outer[j],inner[j],inner[k])
            shell.face(mat,*inner)

        def blade(mat,a,c,y,reach):
            # Thin pitched metal sections. The rear edges sit inside
            # the reveals, the outer lips turn down towards the street.
            def profile(x):
                return [(*at(x,d),b+y+z) for d,z in
                        ((-.10,.13),(reach,.06),(reach,0),(-.10,.07))]
            l,r=profile(a-.04),profile(c+.04)
            for k in range(4):
                grille.face(mat,l[k-1],l[k],r[k],r[k-1])
            grille.face(mat,*reversed(l))
            grille.face(mat,*r)

        # Carry the base down with the display ground. No second wall
        # or buried slab cap behind the recessed threshold.
        steps=ceil(length/3)
        for j in range(steps):
            a,c=at(length*j/steps),at(length*(j+1)/steps)
            shell.face("Block",(*a,e.ground(a)-.22),(*c,e.ground(c)-.22),(*c,b),(*a,b))
        wall("Beam",0,length,4.16,4.39)
        wall("Plaster",0,length,4.39,5.16)
        wall("Plaster",0,length,8.64,9.22)

        # Keep the short returns solid. Set out the larger runs between
        # end piers, leaving a wider bay above the south doors.
        south=i==6  # edge 6→7 of the pinned v6 ring
        if south:
            centreline=(junction[0]-p[0])*u[0]+(junction[1]-p[1])*u[1]
            stop=centreline-3.1
            cuts=[.72+(stop-.72)*j/4 for j in range(5)]+[centreline+3.1]
        elif length>9:
            count=round((length-1.44)/5.15)
            cuts=[.72+(length-1.44)*j/count for j in range(count+1)]
        else:
            cuts=[]
        if not cuts:
            wall("Screen",0,length,0,.76)
            wall("Plaster",0,length,.76,4.16)
            wall("Plaster",0,length,5.16,8.64)
            continue

        # Tapered concrete piers and recessed lights. The long east run
        # has paired bays, with deeper shade on the west-facing steps.
        for j,x in enumerate(cuts):
            reach=.38 if i!=9 or j%2==0 else .18
            foot=[at(x+.16),at(x-.16),at(x-.16,.14),at(x+.16,.14)]
            head=[at(x+.16),at(x-.16),at(x-.16,reach),at(x+.16,reach)]
            for k in (1,2,3):
                m=(k+1)%4
                frames.face("Plaster",(*foot[k],b+.76),(*foot[m],b+.76),
                            (*head[m],b+9.22),(*head[k],b+9.22))
            frames.face("Beam",*((*v,b+.76) for v in reversed(foot)))
            frames.face("Stone",*((*v,b+9.22) for v in head))

        wall("Plaster",0,cuts[0],5.16,8.64)
        wall("Plaster",cuts[-1],length,5.16,8.64)
        vents=[]
        for j,(start,end) in enumerate(zip(cuts,cuts[1:])):
            a,c=start+.29,end-.29
            wall("Plaster",start,a,5.16,8.64)
            wall("Plaster",c,end,5.16,8.64)
            opening("Rain",a,c,5.16,8.64,.26)
            course(frames,"Beam",a-.07,c+.07,-.04,.17,5.03,5.14)
            course(frames,"Iron",a-.08,c+.08,-.05,.37,8.66,8.82)
            divisions=round((c-a)/1.36)
            for k in range(1,divisions):
                x=a+(c-a)*k/divisions
                course(grille,"Iron",x-.045,x+.045,-.28,-.15,5.14,8.66)
            # The blades seat in the reveals, clear of the mullions.
            for k in range(4 if i in (1,3,5) else 2):
                y=8.09-k*.61
                blade("Louvre",a,c,y,.25)
            screened=j%3!=1 if i==9 else j%2==0
            if screened and not (south and end==cuts[-1]):
                vents.append((start+.71,end-.71))

        # High screened openings at street level leave solid lower walls.
        lo,hi=(centreline-2.39,centreline+2.39) if south else (length,length)
        for start,end in ((0,lo),(hi,length)):
            if end<=start:
                continue
            wall("Screen",start,end,0,.76)
            wall("Plaster",start,end,.76,1.89)
            wall("Plaster",start,end,3.18,4.16)
            cursor=start
            for a,c in vents:
                if start<a<c<end:
                    wall("Plaster",cursor,a,1.89,3.18)
                    opening("Screen",a,c,1.89,3.18,.21)
                    for k in range(5):
                        y=2.01+k*.24
                        blade("Beam",a,c,y,.09)
                    course(frames,"Stone",a-.09,c+.09,-.04,.14,1.75,1.87)
                    cursor=c
            wall("Plaster",cursor,end,1.89,3.18)

        if not south:
            continue
        x=centreline
        opening("Recess",lo,hi,0,3.42,.62)
        wall("Plaster",lo,hi,3.42,4.16)
        course(entry,"Red",x-2.82,x+2.82,-.08,1.89,3.57,3.84)
        course(doors,"Chalk",x-2.85,x+2.85,1.86,1.96,3.62,3.76)
        course(frames,"Beam",lo-.04,hi+.04,-.64,-.42,2.58,2.73)
        for dx in (-1.11,0,1.11):
            course(frames,"Iron",x+dx-.06,x+dx+.06,-.65,-.46,-.03,2.61)
        for side in (-1,1):
            def pair(part,mat,a,c,*profile):
                course(part,mat,*sorted((x+side*a,x+side*c)),*profile)
            pair(frames,"Beam",2.48,2.69,-.06,1.56,3.45,3.61)
            pair(doors,"Rain",.09,1.02,-.64,-.55,.16,2.54)
            pair(doors,"Beam",.085,1.025,-.58,-.48,.04,.21)
            pair(doors,"Iron",.16,.23,-.39,-.32,.89,1.53)
            for y in (.94,1.41):
                pair(doors,"Iron",.17,.22,-.57,-.37,y,y+.06)

        _centre_approach(e,entry,at,x,junction,b)

    _centre_roof(ring,b,frames)
    for part in (shell,frames,grille,entry,doors):
        part.finish()


def build(env):
    if env.id=="cintanorte":
        service_pavilion(env,146659771)
    if env.id=="cintabalboa":
        service_pavilion(env,146809910)
        service_pavilion(env,146807908)
    if env.id=="cintasur":
        south_gazebo(env)
        centre(env)
