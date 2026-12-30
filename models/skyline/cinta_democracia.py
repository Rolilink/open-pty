"""Plaza de la Democracia and waterfront paths. Fittings are estimates."""
# SPDX-License-Identifier: CC0-1.0
from math import ceil, dist, sin, cos, tau
from shapely import Polygon, LineString, Point, union_all, get_parts, box
from shapely import constrained_delaunay_triangles, set_precision
from cinta import Part, Spine, bar, blend, disk, left, positive, shift, taper, unit, kit
from cinta_boats import strap


def crossing(e):
    """Three distinct walks parallel to the road over the edge of the inlet."""
    legs=Part(2,"Waterfront crossings · pile bents")
    rails=Part(2,"Mid Seaward and inland rails")
    wires=Part(2,"Near Bridge pickets and approach joints")
    for ref,width in [(300885914,2.48),(697805210,2.18),(1377884486,2.14)]:
        deck=Part(2,"Walkway · w"+str(ref))
        axis=Spine(e.way(ref))
        length=axis.length
        h0,h1=e.ground(axis.p[0])+.346,e.ground(axis.p[-1])+.346
        def height(s):
            return h0+(h1-h0)*s/length+1.36*sin(s/length*tau*.5)
        def q(s,t):return shift(axis.at(s),left(axis.tangent(s,1.7)),t)
        prev=None
        for s in axis.between(0,length,2.85):
            h=height(s)
            r=[(*q(s,d*width),h+offset) for d,offset in
               [(-.5,0),(.5,0),(.5,-.33),(-.5,-.33)]]
            if prev is None:
                deck.face("Beam",*r)
            else:
                for i,color in enumerate(("Block","Plank","Block","Beam")):
                    deck.face(color,prev[i-1],r[i-1],r[i],prev[i])
            if s==length:deck.face("Beam",*r[::-1])
            prev=r
        deck.finish()
        for i in range(1,4):
            s=length*i/4
            h=height(s)
            p=q(s,0)
            legs.prism("Stone",disk(p,.38,7),-1.58,h-.42)
            bar(legs,"Block",q(s,-.95),q(s,.95),.68,h-.56,h-.26)
        count=ceil(length/2.18)
        for sign in (-1,1):
            d=sign*(width*.5-.114)
            for j in range(count+1):
                s=j*length/count
                p=q(s,d)
                z=height(s)
                taper(rails,"Beam",(*p,z-.045),(*p,z+1.11),.062,.056,4)
                if j:
                    for part,level,t in ((rails,1.108,.101),(wires,.33,.057),(wires,.74,.053)):
                        strap(part,"Plaster",(*last,high+level),(*p,z+level),t)
                last,high=p,z
    for part in (legs,rails,wires):part.finish()


def plaza(e,patch):
    basin=Part(3,"Reflecting pools · w553375374 and w696723212")
    trim=Part(3,"Mid Stone pool edges and submerged nozzles")
    spray=Part(3,"Near Water arcs and surface rings")
    # The long water polygon overlaps several footways. Reserve their
    # clear widths, and use small flat terraces down the relief gradient.
    circle=Polygon(e.way(551181923))
    small=Polygon(e.way(696723212))
    main=Polygon(e.way(553375374))
    paths=union_all([LineString([e.local(p) for p in e.features["w"+str(k)]["points"]])
                     .buffer(1.37,quad_segs=3) for k in e.area["paths"]])
    large=main.difference(paths.union(circle.buffer(1.18)))
    patch(e,basin,circle.difference(small),"Rose",.274,4)
    def fountain(shape,central=False):
        if shape.area<3:return
        shape=set_precision(shape,.02)
        for site in get_parts(shape):
            if site.area<2:continue
            ring=positive(list(site.exterior.coords)[:-1])
            samples=[e.ground(a) for a in ring]
            h=max(samples)+.24
            for t in constrained_delaunay_triangles(site).geoms:
                if t.area>.001:
                    tri=positive(list(t.exterior.coords)[:-1])
                    basin.face("Pool",*[(x,y,h) for x,y in tri])
            for i,(a,b) in kit.edges(ring):
                if dist(a,b)<.032:continue
                kit.wall(basin,"Block",a,b,min(samples)-.09,h)
                bar(trim,"Plaster",a,b,.28,h-.063,h+.123)
            if site.area<16 or central:continue
            p=tuple(site.representative_point().coords[0])
            r=min(.81,site.boundary.distance(Point(p))*.77)
            if r<.23:continue
            trim.prism("Laguna",disk(p,.145,7),h-.051,h+.131)
            for j in range(4):
                u=(cos(j*tau/4),sin(j*tau/4))
                prev=(*p,h+.13)
                for n in range(1,6):
                    t=n/5
                    q=shift(p,u,r*t)
                    a=(*q,h+.11*(1-t)+.69*4*t*(1-t))
                    strap(spray,"Sky",prev,a,.05)
                    prev=a
    x0,y0,x1,y1=large.bounds
    # A narrow setback separates the spill lips and avoids doubled walls.
    for i in range(ceil((y1-y0)/9)):
        y=y0+9*i
        fountain(large.intersection(box(x0-1,y+.025,x1+1,y+8.975)))
    fountain(small,True)
    marker=e.node(5341760003)
    h=max(e.ground(p) for p in small.exterior.coords)+.24
    # Keep the unnamed monument as a neutral marker on its OSM node.
    for r,z,h1,m in [(2.15,-.19,.24,"Stone"),(1.89,.24,.49,"Plaster"),(1.43,.49,.77,"Block")]:
        basin.prism(m,disk(marker,r,18),h+z,h+h1)
    taper(basin,"Cap",(*marker,h+.77),(*marker,h+2.92),.47,.27,8)
    for i in range(16):
        u=cos(tau*i/16),sin(tau*i/16)
        a=shift(marker,u,3.85)
        q=shift(marker,u,3.46)
        taper(trim,"Sky",(*a,h-.015),(*q,h+(1.46 if i%2 else 2.31)),.071,.042,6)
        taper(spray,"Chalk",(*q,h+(1.46 if i%2 else 2.31)),(*q,h+(1.61 if i%2 else 2.48)),.078,.045,5)
    for part in (basin,trim,spray):part.finish()
    auditorium(e)
    fitness(e)


def auditorium(e):
    """A stepped open fan is an estimate inside the mapped theatre area."""
    outline=e.way(553375375)
    shape=Polygon(outline).buffer(0)
    a=e.node(5341760003)
    foot=Part(4,"Anfiteatro · w553375375")
    seats=Part(4,"Mid Stepped seating with two aisles")
    rail=Part(4,"Near Seat noses and upper balustrade")
    grade=max(e.ground(p) for p in outline)+.08
    entries(e,shape,grade)
    # Fit tiers to the arc about the mapped centre of the round plaza.
    def fan(r):return Point(a).buffer(r,quad_segs=32)
    start=shape.distance(Point(a))+.38
    for t in constrained_delaunay_triangles(shape).geoms:
        tri=positive(list(t.exterior.coords)[:-1])
        foot.face("Flagstone",*[(x,y,grade) for x,y in tri])
    for i,(p,q) in kit.edges(outline):
        foot.face("Stone",(*p,e.ground(p)-.12),(*q,e.ground(q)-.12),(*q,grade),(*p,grade))
    c=tuple(shape.centroid.coords[0])
    u=unit(a,c)
    v=left(u)
    aisles=union_all([LineString([shift(a,v,s),shift(shift(a,v,s),u,40)]).buffer(.72)
                      for s in (-5,5)])
    for j in range(12):
        r=start+j*1.15
        band=shape.intersection(fan(r+1.129).difference(fan(r)))
        if band.is_empty:continue
        h=grade+(j+1)*.274
        for group in get_parts(set_precision(band,.015)):
            if group.area<.062:continue
            pts=positive(list(group.exterior.coords)[:-1])
            foot.prism("Block",pts,grade-.02,h,"Clay" if j%2 else "Rose")
        for group in get_parts(set_precision(band.difference(aisles),.014)):
            if group.area<.45:continue
            inset=group.intersection(fan(r+.53)).buffer(-.07)
            for piece in get_parts(inset):
                if piece.area<.08:continue
                pts=positive(list(piece.exterior.coords)[:-1])
                seats.prism("Seat",pts,h-.018,h+.136)
                for i,(p,q) in kit.edges(pts):
                    if dist(p,q)>.43 and abs(dist(p,a)-r)<.22 and abs(dist(q,a)-r)<.22:
                        bar(rail,"Timber",p,q,.051,h+.071,h+.153)
    for i,(p,q) in kit.edges(outline):
        if i not in (1,11,12):continue
        if min(dist(p,a),dist(q,a))<start+6:continue
        height=lambda t:grade+min(12,1+int((dist(t,a)-start)/1.15))*.274
        strap(rail,"Iron",(*p,height(p)+.96),(*q,height(q)+.96),.104)
        for j in range(6):
            t=blend(p,q,j/6)
            taper(rail,"Beam",(*t,height(t)-.12),(*t,height(p)*(1-j/6)+height(q)*j/6+.98),.063,.063,5)
    for part in (foot,seats,rail):
        if part.faces:part.finish()


def entries(e,shape,grade):
    """Two estimated stair flights into the open aisles from the plaza."""
    from shapely.ops import nearest_points
    paths=LineString([e.local(p) for p in e.features["w551181923"]["points"]])
    center=e.node(5341760003)
    toward=unit(center,tuple(shape.centroid.coords[0]))
    v=left(toward)
    stairs=Part(4,"Approach stairs to open seating")
    grips=Part(4,"Mid Stair handrails and nosings")
    lights=Part(6,"Mid Plaza lanterns")
    for side in (-1,1):
        axis=LineString([shift(center,v,side*5),shift(shift(center,v,side*5),toward,27)])
        p=tuple(shape.intersection(axis).coords[0])
        q=tuple(nearest_points(Point(p),paths)[1].coords[0])
        q=shift(q,unit(q,p),.99)
        lo=e.ground(q)+.342
        hi=grade+.268
        n=max(3,ceil((hi-lo)/.175))
        # Leave a wide paved transition to the round walk for each aisle.
        w=left(unit(q,p))
        start=blend(q,p,.23)
        bar(stairs,"Paving",q,start,2.11,lo-.25,lo,"Path")
        for j in range(n):
            a,b=blend(start,p,j/n),blend(start,p,(j+1)/n)
            z=lo+(hi-lo)*(j+1)/n
            bar(stairs,"Block",a,b,1.93,min(e.ground(a),e.ground(b),lo)-.069,z,"Seat")
            bar(grips,"Brick",shift(a,w,-.98),shift(a,w,.98),.072,z-.012,z+.018)
        for sign in (1,-1):
            a,b=shift(start,w,.927*sign),shift(p,w,.927*sign)
            strap(grips,"Iron",(*a,lo+.923),(*b,hi+.923),.071)
            for j in range(4):
                t=j/3
                pt=blend(a,b,t)
                h=lo+(hi-lo)*t
                taper(grips,"Iron",(*pt,h-.072),(*pt,h+.95),.048,.048)
    for t in (.09,.27,.415,.659,.85):
        p=tuple(paths.interpolate(t,normalized=True).coords[0])
        u=unit(center,p)
        q=shift(p,u,1.46)
        if shape.distance(Point(q))<2.52:continue
        h=e.ground(q)
        taper(lights,"Screen",(*q,h-.064),(*q,h+3.04),.112,.064,6)
        taper(lights,"Plaster",(*q,h+2.97),(*q,h+3.4),.097,.249,8)
        taper(lights,"Cap",(*q,h+3.4),(*q,h+3.55),.28,.046,8)
    for part in (stairs,grips,lights):
        if part.faces:part.finish()


def fitness(e):
    mat=Part(3,"Viewpoints and fitness station")
    kitset=Part(3,"Mid Bars, rails and rest benches")
    caps=Part(3,"Near Grips and fittings")
    for k in (4707572491,5341760634):
        p=e.node(k)
        h=e.ground(p)
        # An inset rest bench only. Leave the public walk clear.
        u=unit((0,0),(.52,-.85))
        a,b=shift(p,u,-1.45),shift(p,u,1.45)
        bar(mat,"Block",a,b,1.09,h-.17,h+.381)
        bar(kitset,"Seat",a,b,.69,h+.367,h+.76)
        for d in (-1,1):
            q=shift(p,u,d*1.26)
            taper(caps,"Iron",(*q,h+.74),(*q,h+.995),.046,.046)
    p=e.node(11450897969)
    u=unit((0,0),(.53,-.88))
    v=left(u)
    h=e.ground(p)
    bar(mat,"Laguna",shift(p,u,-3.15),shift(p,u,3.15),3.67,h-.23,h+.215)
    for i in range(4):
        a=shift(p,u,(i-1.5)*1.42)
        q=shift(a,v,.53)
        z=h+1.64+i*.29
        taper(mat,"Screen",(*q,h+.181),(*q,z),.083,.081)
        taper(caps,"Ochre",(*q,z-.14),(*q,z+.11),.089,.095)
        if i:bar(kitset,"Tangerine",shift(q,u,-1.42),q,.072,z-.42,z-.34)
    for s in (1,-1):
        a,b=shift(shift(p,v,-.84+.27*s),u,-1.6),shift(shift(p,v,-.84+.27*s),u,1.6)
        bar(kitset,"Ochre",a,b,.068,h+1.08,h+1.165)
        for q in (a,b):taper(caps,"Screen",(*q,h+.18),(*q,h+1.13),.071,.071)
    for part in (mat,kitset,caps):part.finish()
