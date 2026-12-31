"""Photo-directed relief for individual northern Centro street frontages.

Cut glazing and delivery bays inward from a mapped edge. No sign art,
texture or guessed floor count is needed to make its depth visible.
"""
# SPDX-License-Identifier: CC0-1.0
from math import hypot
from shapely import Polygon, set_precision
from block_small import edges, shade


def colonnade(b, wall, poly, top, levels, form):
    (x, z), (a, c) = wall
    length = hypot(a-x, c-z)
    if length < 3.4 or top < 2.28:
        return False
    u, v = (a-x)/length, (c-z)/length

    def xy(at, depth, x=x, z=z):
        return x+u*at-v*depth, z+v*at+u*depth

    margin = min(.71, length*.09)
    width = length-2*margin
    depth = min(width*(.37 if form=="bow" else .16), b.observed.get("depth", 1.32))
    p, q = xy(margin, 0), xy(length-margin, 0)
    while depth >= .25:
        r, s = xy(margin, depth), xy(length-margin, depth)
        if poly.covers(Polygon([p, q, s, r])):
            break
        depth *= .65
    else:
        return False
    b.wall(x, z, *p, 0, top, 7)
    b.wall(*q, a, c, 0, top, 7)
    b.wall(*p, *r, 0, top, 2)
    b.wall(*s, *q, 0, top, 2)
    back = (*r, *s)

    def course(lo, hi, reach, color, *, cap=True, soffit=4):
        a, c = xy(margin, depth*(1-reach)), xy(length-margin, depth*(1-reach))
        b.wall(*a, *c, lo, hi, color)
        b.face(soffit, [(*t,lo) for t in (a, c, s, r)])
        if cap and hi < top-.001:
            b.face(color, [(*t,hi) for t in (r, s, c, a)])

    if form == "portal":
        from north_lefevre import entry
        entry(b,back,width,depth,top)
        return True
    if form == "chapel":
        b.wall(*back,0,top,7)
        course(.16,.42,.54,2)
        course(top-.26,top,.96,2)
        count=max(3,round(width/5.1))
        for j in range(count):
            at=width*(j+.5)/count
            b.trim(back,at-.82,at+.82,1.26,3.48,depth*.36,6)
            b.trim(back,at-.9,at+.9,1.09,1.26,depth*.58,7)
        return True
    if form == "parish":
        b.wall(*back,0,top,7)
        course(.01,.33,.98,5)
        count=max(3,round(width/3.3))
        for j in range(1,count):
            at=width*j/count
            b.trim(back,at-.107,at+.107,.33,top-.18,depth*.96,5)
        for j in range(1,count*6):
            at=width*j/(count*6)
            if j%6:
                b.trim(back,at-.023,at+.023,.33,top-.64,depth*.83,6)
        course(top-.64,top-.5,.91,5)
        course(top-.16,top,.98,7)
        return True

    # The warm pier rhythm and the dark recessed ribbons are separate faces.
    divisions = b.observed.get("bays") or min(23, max(2, round(width/4.8)))
    if form=="canopydeck" and width<12:
        divisions = max(1,round(width/5))
    step = width/divisions
    column = min(step*.14, b.observed.get("pier", .17))
    crests = b.observed.get("crests",0)
    if crests:
        # Curved parapets sit above the balconies but stay within the
        # source height. Return the band to the inside to show its depth.
        rise = .86
        for n in range(crests):
            def vertex(f, inset, high):
                t = f/12
                h = top+(.07+(rise-.07)*max(0,1-(2*t-1)**2)**.5 if high else 0)
                return (*xy(margin+(n+t)*width/crests,inset),h)
            for j in range(12):
                a0,a1 = vertex(j,0,True), vertex(j+1,0,True)
                b0,b1 = vertex(j,.28,True), vertex(j+1,.28,True)
                f0,f1 = vertex(j,0,False), vertex(j+1,0,False)
                e0,e1 = vertex(j,.28,False), vertex(j+1,.28,False)
                b.face(7,[f0,a0,a1,f1])
                b.face(2,[a0,b0,b1,a1])
                b.face(7,[b1,b0,e0,e1])
                if n==0 and not j:
                    b.face(7,[e0,b0,a0,f0])
                if n==crests-1 and j==11:
                    b.face(7,[f1,a1,b1,e1])
    if form == "yardshed":
        # A thin sloping awning and an open barred yard.
        b.wall(*back,0,top,6)
        course(0,.18,.92,7)
        course(top-.18,top,1,5)
        b.face(2,[(*p,top-.19),(*q,top-.19),(*s,top-.52),(*r,top-.52)])
        for j in range(1,divisions):
            at=step*j
            b.trim(back,at-.08,at+.08,.18,top-.19,depth*.89,2)
        for j in range(1,divisions*9):
            at=step*j/9
            b.trim(back,at-.025,at+.025,.18,top*.69,depth*.97,5)
        course(top*.69,top*.69+.073,.974,5)
        return True
    if form == "fanny":
        # Color changes happen at individual shop bays. The upper floor
        # has narrow slits, not the glazed doors of the lower level.
        b.palette.append(0xad4536)
        red=len(b.palette)-1
        h=top*.49
        b.wall(*back,0,top,3)
        course(h-.17,h+.07,.98,2)
        course(top-.21,top,1,7)
        for j in range(divisions):
            u0,u1=j*step,(j+1)*step
            panel = ((red,7,5,7) if length>14 and length<20 else
                     (7,7,5,5) if length<14 else (7,5,7,6))[j]
            b.trim(back,u0+.01,u1-.01,h+.07,top-.21,depth*.89,panel)
            if panel!=red:
                for m in (1,2):
                    t=u0+step*m/3
                    b.trim(back,t-.076,t+.076,h+.89,top-.35,depth*.917,3)
            else:
                b.trim(back,u0+.01,u1-.01,.02,h-.17,depth*.89,red)
            if j:
                b.trim(back,u0-.075,u0+.075,.03,h-.17,depth*.77,7)
        return True
    if form == "hardware":
        # The turquoise cap is shallow. A much deeper gray sign board
        # separates the openings from the cornice.
        b.palette.append(0x909996)
        panel=len(b.palette)-1
        b.wall(*back,0,top,3)
        course(top*.83,top,1,5)
        course(top*.43,top*.83,.91,panel)
        course(top*.405,top*.43,.96,2)
        course(0,.1,.54,2)
        for j in range(1,divisions):
            at = step*j
            b.trim(back,at-.122,at+.122,.1,top*.405,depth*.82,5)
        return True
    if form == "canopydeck":
        # El Fuerte. The large ribbed screen covers the upper parking
        # floors and wraps around the corner over an open driving aisle.
        band=top*.32
        b.wall(*back,0,band,4)
        b.wall(*back,band,top,7)
        course(band-.22,band,.97,2)
        course(band,top,.98,7)
        course(0,.13,.86,2)
        for j in range(1,divisions):
            at=step*j
            b.trim(back,at-.19,at+.19,.1,band-.21,depth*.67,7)
        for j in range(1,12):
            y=band+j*(top-band)/12
            b.trim(back,0,width,y,y+.027,depth*.986,2,False)
        return True
    if form in ("agora", "checks"):
        # The blocks share a deep lower walk but the perforated red-and-white
        # mall screen and the staggered dark panel pattern differ in scale.
        mall = form == "agora"
        lintel = top*(.41 if mall else .46)
        b.wall(*back,0,top,3)
        course(lintel-.24,lintel,1,2)
        for j in range(1,divisions):
            at = step*j
            pier = .108 if mall else .115
            b.trim(back,at-pier,at+pier,0,lintel-.24,depth*.93,7)
        if not mall:
            course(0,.14,1,2)
            course(lintel-.37,lintel-.25,.94,5)
        if mall:
            a, c = width*.32, width*.66
            b.trim(back,0,a,lintel,top,depth*.98,5)
            b.trim(back,c,width,lintel,top,depth*.98,5)
            b.trim(back,a,c,top-.92,top,depth*.95,7)
            b.trim(back,a,c,lintel,lintel+.52,depth*.95,7)
            n = max(3,round((c-a)/1.16))
            for j in range(n+1):
                at=a+(c-a)*j/n
                b.trim(back,at-.148,at+.148,lintel+.52,top-.92,depth*.92,7)
            for i in (1,2,3):
                h=lintel+.52+(top-.92-lintel-.52)*i/4
                b.trim(back,a,c,h-.134,h+.134,depth*.94,7)
        else:
            n=round(width/2.5)
            for j in range(n):
                u0,u1=width*j/n,width*(j+1)/n
                for i in (0,1):
                    h=lintel+i*(top-lintel)*.5
                    light = (i+j)%2
                    b.trim(back,u0+.04,u1-.04,h,h+(top-lintel)*.5-.08,
                           depth*(.97 if light else .948),7 if light else 5)
            course(top-.18,top,1,7)
        return True
    if form in ("piers","pierblock"):
        # Deep vertical panels group stacked windows into alternating bays.
        red = form=="pierblock"
        b.wall(*back,0,top,3)
        for j in range(divisions):
            lo,hi = step*j,step*(j+1)
            strong = True if red else j%2
            color = 5 if strong else 7
            reach = depth*(.94 if strong else .74)
            pier = min(step*.11,.28) if red else min(step*.19,.52)
            for a0 in (lo+.035,hi-pier+.035):
                b.trim(back,a0,a0+pier-.07,0,top,reach,color)
            rows = max(1,int(levels or 1))
            for i in range(rows):
                start = top*i/rows
                end = top*(i+1)/rows
                b.trim(back,lo+pier,hi-pier,end-.53,end,reach,color)
                b.trim(back,lo+pier,hi-pier,start+.04,start+.54,reach*.92,color)
                b.trim(back,lo+.5*step-.04,lo+.5*step+.04,start+.54,end-.53,depth*.27,6)
        return True
    repeated = form in ("porch", "band", "loggia", "arcade")
    rows = max(1, int(levels or 1)) if repeated else 1
    if form in ("showroom", "window", "concourse", "split", "bow",
                "dorado", "parking", "ribbons", "glassbox", "arches"):
        # Full-height glazing turns dark behind the edge beam. Short
        # projecting piers give each individual tenancy its own reveal.
        def panes(y, high, frame, reach):
            b.wall(*back, y, high, 3)
            for j in range(divisions):
                lo, hi = step*j, step*(j+1)
                if j:
                    b.trim(back, lo-column, lo+column, y, high, depth*reach, frame)
                n = max(2,round(step/2.5))
                for k in range(1,n):
                    at = lo+step*k/n
                    b.trim(back, at-.038, at+.038, y, high, depth*.21, 6)
            course(y, y+.13, .28, frame)

        if form in ("dorado", "parking", "ribbons", "glassbox", "arches"):
            # A paint band never substitutes for depth. Openings sit behind
            # the plane of the frame and the walk has its own soffit.
            if form == "parking":
                b.palette.append(0x1f282c)
                b.wall(*back,0,top,len(b.palette)-1)
            else:
                b.wall(*back,0,top,3)
            if form == "dorado":
                center = width*.50
                half = min(width*.10,6.65)
                for left,right in ((.1,center-half-1.32),(center+half+1.32,width-.1)):
                    b.trim(back,left,right,0,.22,depth*.61,7)
                    b.trim(back,left,right,top*.49,top*.556,depth*.82,7)
                    b.trim(back,left,right,top*.8,top,depth*.68,2)
                for j in range(1,divisions):
                    at = j*step
                    if abs(center-at)<half+1.32:
                        continue
                    b.trim(back,at-.18,at+.18,0,top*.81,depth*.87,7)
                    b.trim(back,at-.85,at+.85,top*.62,top,depth*.99,6)
                    for i in range(1,4):
                        u0 = at-.85+i*.425
                        b.trim(back,u0-.022,u0+.022,top*.63,top-.03,depth,4)
                # Metallic red entry frame and a full-height glazed core.
                b.trim(back,center-half,center+half,0,top,depth*.22,3)
                for at in (center-half,center+half):
                    b.trim(back,at-1.32,at+1.32,0,top,depth,5)
                for i in range(1,7):
                    at = center-half+2*half*i/7
                    b.trim(back,at-.07,at+.07,0,top,depth*.31,2)
                b.trim(back,center-half+1.32,center+half-1.32,top*.46,top*.49,depth*.32,2)
                for left,right in ((.1,center-half-1.32),(center+half+1.32,width-.1)):
                    b.trim(back,left,right,top*.54,top*.59,depth*.997,5)
                return True
            if form == "parking":
                for j in range(1,divisions):
                    u0 = j*step
                    b.trim(back,u0-.11,u0+.11,0,top,depth*.81,7)
                for i in range(3):
                    y = top*i/3
                    course(y,y+min(.68,top*.085),.98,7)
                course(top-.31,top,.98,7)
                # Street access has a glazed patch inside a frame on one end.
                a0, a1 = step*.7, step*3.6
                b.trim(back,a0,a1,.18,top-.19,depth*.992,3)
                for k in range(6):
                    u0=a0+(a1-a0)*k/6
                    b.trim(back,u0-.047,u0+.047,0,top,depth,6)
                for k in (a0,a1):
                    b.trim(back,k-.39,k+.39,0,top,depth,5)
                b.trim(back,a0,a1,top-.65,top,depth,5)
                return True
            if form == "ribbons":
                floors=max(1,int(levels or 1))
                for i in range(1,floors+1):
                    y = top*i/floors
                    course(y-top*.409/floors,y,1,7)
                for j in range(1,divisions*2):
                    at = j*step*.5
                    b.trim(back,at-.049,at+.049,0,top,depth*.39,6)
                return True
            if form == "glassbox":
                for j in range(1,divisions):
                    at = j*step
                    b.trim(back,at-.055,at+.055,0,top,depth*.26,2)
                for i in range(1,11):
                    y = top*i/11
                    course(y,y+.032,.14,6)
                course(top-.29,top,1,5)
                course(top*.304,top*.336,.71,5)
                return True
            spring=top*.72
            for j in range(divisions):
                lo,hi = step*j,step*(j+1)
                if j:
                    b.trim(back,lo-.22,lo+.22,0,spring,depth*.79,7)
                for k in range(12):
                    def point(i, d):
                        w=i/12
                        rise=top*.15*(1-(2*w-1)**2)**.5
                        return (*xy(margin+lo+step*w,d),spring+rise)
                    m0,m1=point(k,0),point(k+1,0)
                    f0,f1=point(k,depth),point(k+1,depth)
                    b.face(4,[m0,m1,f1,f0])
                    b.face(7,[m0,(*m0[:2],top),(*m1[:2],top),m1])
            if b.ref == "w1482053740":
                # Blue canopy and its dark soffit separate the recessed
                # ground floor from a row of three visible upper arches.
                course(top*.39,top*.49,1,5,soffit=6)
                course(top*.49,top*.53,.84,7)
                course(0,.24,.71,7)
                for j in range(divisions*3):
                    at=step*(j+.5)/3
                    b.trim(back,at-.037,at+.037,top*.53,top*.722,depth*.32,2)
            else:
                course(top*.404,top*.46,.97,5)
            return True
        if form == "concourse":
            rows = max(1, int(levels or 2))
            for i in range(rows):
                y, high = top*i/rows, top*(i+1)/rows
                if b.ref == "w411546809":
                    # Open parking decks have no storefront glazing across
                    # their outer faces. Recess the shaded inner wall.
                    b.wall(*back, y, high-.32, 4 if i else 6)
                    course(y,y+.1,.94,7)
                    for j in range(1,divisions):
                        at = step*j
                        b.trim(back,at-.13,at+.13,y,high-.32,depth*.75,7)
                    if i:
                        for j in range(1,divisions*4):
                            at = step*j/4
                            b.trim(back,at-.032,at+.032,y+.05,y+.95,depth*.87,5)
                        course(y+.92,y+.98,.91,7)
                else:
                    panes(y, high-.32, 7, .95)
                course(high-.32, high, 1, 7, cap=(i+1==rows))
                if b.ref=="w1123199466" and i==2:
                    course(y+.1, high-.52, .8, 7)
                    course(y+.51, high-.79, .84, 3)
                if b.observed.get("deck") and i==1:
                    course(high-.82, high-.45, 1, 2)
                    for j in range(1,divisions):
                        k = j*step
                        b.trim(back,k+.33,k+.56,.02,high-.83,depth*.56,7)
                course(high-.45, high-.33, .89, 5)
                if i:
                    for h in (.46, .87):
                        course(y+h, y+h+.05, .87, 5)
            return True
        if form == "bow":
            # A swept slab over a flat inset. The closely spaced arc
            # segments stay inside the surveyed facade at all times.
            h = top*.5
            panes(0, h-.34, 7, .22)
            panes(h, top-.41, 5, .26)
            def swept(low, high, color, fraction):
                for j in range(24):
                    def at(t):
                        return xy(margin+width*t, depth*(1-fraction*(.23+3.08*t*(1-t))))
                    left, right = at(j/24), at((j+1)/24)
                    r0 = xy(margin+width*j/24,depth)
                    r1 = xy(margin+width*(j+1)/24,depth)
                    b.wall(*left,*right,low,high,color)
                    b.face(4,[(*v, low) for v in (left,right,r1,r0)])
                    b.face(color,[(*v, high) for v in (r0,r1,right,left)])
                    if j == 0:
                        b.wall(*r0,*left,low,high,color)
                    if j == 23:
                        b.wall(*right,*r1,low,high,color)
            swept(h-.34,h,7,1)
            swept(h,h+.69,5,.93)
            swept(h+.80,h+.89,7,.96)
            swept(top-.41,top,7,1)
            return True
        if b.ref == "w1281352890":
            # Dos Mares sits approximately four metres above the service
            # road. Its grass bank is landscape only. The roof and walls
            # end at the OSM ring. The nearest road edge is >7 m away.
            b.palette.append(0x84995a)
            turf = len(b.palette)-1

            def strip(lo, hi, d0, d1, y0, y1, mat):
                b.face(mat,[(*xy(lo,-d0), y0),(*xy(hi,-d0), y0),
                            (*xy(hi,-d1), y1),(*xy(lo,-d1), y1)])

            strip(margin,length-margin,0,1.82,.035,.035,2)
            strip(margin,length-margin,1.82,2.07,.035,.065,7)
            strip(margin,length-margin,2.07,2.08,.065,-.11,7)
            strip(margin,length-margin,2.08,6.58,-.11,-4.95,turf)
            for t in (margin,length-margin):
                pts=[(*xy(t,0),.035),(*xy(t,-2.08),.035),
                     (*xy(t,-6.58),-4.95),(*xy(t,0),-4.95)]
                b.face(4,pts if t==margin else pts[::-1])
        lip = max(1.7, top*({"showroom":(.39 if b.ref in ("w314352866","w1484285429") else .60), "window":.9, "split":.57}[form]))
        panes(0,lip,5 if form == "window" else 7,.81)
        b.wall(*back,lip,top,7)
        if b.ref=="w498980248":
            # Bring the silver end jamb down to the pavement.
            b.trim(back,0,1.65,0,lip-.01,depth*.995,7)
            b.trim(back,1.65,1.92,0,lip-.01,depth*.92,5)
        if form == "split":
            b.palette.append(int(b.observed["splitColor"][1:],16))
            mid = width*round(divisions*.5)/divisions
            for start,end,color in [(0,mid,5),(mid,width,len(b.palette)-1)]:
                b.trim(back,start+.04,end-.04,lip,top-.14,depth*.94,color)
            course(lip-.13,lip,1,2)
            course(top-.14,top,.99,7)
        else:
            course(lip,top,1,5 if form=="window" else 7, soffit=2 if form=="showroom" else 4)
            if form=="showroom":
                course(lip-.17,lip-.02,.91,5)
        return True
    if form=="workshop" and b.ref=="w1290491406":
        # Dark service doors below a broad yellow awning with a blue lip.
        apron = min(top*.61,3.62)
        b.wall(*back,0,top,6)
        for j in range(divisions):
            lo,hi=step*j,step*(j+1)
            b.trim(back,lo+.08,hi-.08,.05,apron-.11,.11,3)
            if j:
                b.trim(back,lo-.10,lo+.10,.02,apron,depth*.82,5)
        course(apron-.10,apron+.11,1,5,soffit=6)
        course(apron+.11,top-.28,.98,7)
        course(top-.28,top,.96,5)
        return True
    if form in ("store","service","market","workshop"):
        apron = top*.57 if top < 4 else min(top*.62, 3.48)
        # Roll-up shutters sit behind the plinth and under a projecting lip.
        b.wall(*back, 0, apron, 6)
        for j in range(divisions):
            lo, hi = step*j, step*(j+1)
            color = 3 if j in b.observed.get("glassBays", []) else 7
            b.trim(back, lo+.09, hi-.09, .045, apron-.06, depth*.17, color)
            if color != 3:
                for n in range(1, 7):
                    y = n*apron/7
                    b.trim(back, lo+.11, hi-.11, y, y+.031, depth*.206, 4)
            if j:
                b.trim(back, lo-column, lo+column, 0, apron, depth*.88, 2)
        lip = .22 if form=="workshop" else .14
        if b.ref in ("w225861053","w476796708","w1474581366"):
            # Blue service eaves, with the shutters sitting in deep shade.
            course(apron-.18,apron+.04,1,6,soffit=6)
            lip=.35
            course(apron+.04,apron+lip,.99,5)
        else:
            course(apron-.06,apron+lip,1,5)
        b.wall(*back, apron, top, 7)
        if top-apron > 1.26:
            edge = apron+max(.23,lip+.01)
            end = top-.35
            course(edge, end, .82, 7)
            if form in ("service","store"):
                course(edge+.18, end-.09, .85, 3)
                for n in range(1, divisions):
                    x0 = n*step
                    b.trim(back,x0-.052,x0+.052,edge+.17,end-.071,depth*.93,5)
            elif form == "workshop":
                course(edge+.07, end-.04, .94, 5)
                for n in range(1, divisions*3):
                    x0 = n*step/3
                    b.trim(back,x0-.032,x0+.032,edge+.035,end-.01,depth*.92,4)
        course(top-.22, top, 1, 5)
        return True
    if b.observed.get("clerestory"):
        # Edificio E has long narrow windows set into predominantly
        # solid white walls. The entry sits behind a projecting lintel.
        b.wall(*back, 0, top, 3)
        for i in range(rows):
            base = i*top/rows
            high = (i+1)*top/rows
            bottom = base+.12 if not i else high-1.49
            course(base,bottom,.91,7)
            course(high-.69,high,.98,7)
            for j in range(1,divisions):
                k = step*j
                b.trim(back,k-.064,k+.064,bottom,high-.69,depth*.46,2)
            b.trim(back,0,step*1.7,bottom,high-.69,depth*.89,7)
            b.trim(back,width-step*.94,width,bottom,high-.69,depth*.90,7)
            if not i:
                course(high-.86,high-.69,1,5)
        return True
    if b.observed.get("bell"):
        # The one-storey church has a short open portico below a
        # substantial parapet rather than glazing up to the roof.
        high = top*.58
        b.wall(*back,0,top,6)
        course(high,high+.21,1,5)
        course(high+.21,top,.97,7)
        for j in range(1,divisions):
            k=step*j
            b.trim(back,k-.125,k+.125,0,high,depth*.97,7)
        for j in range(3):
            b.trim(back,.01,width-.01,j*.14,(j+1)*.14,depth*(.89-j*.16),2)
        return True
    for i in range(rows):
        base, ceiling = top*i/rows, top*(i+1)/rows
        height = ceiling-base
        throat = min(.24, height*.12)
        sill = 0 if i==0 else min(.89, height*.26)
        b.wall(*back, base, ceiling, 6 if i==0 else 3)
        eave = b.ref=="w1313401009" and i==rows-1
        color = 5 if eave else 7 if b.observed.get("wings") else 2
        course(ceiling-throat, ceiling, 1, color, cap=form != 'loggia')
        if b.observed.get("wings") and i==rows-1:
            course(ceiling-throat-.15,ceiling-throat,.85,6)
            course(ceiling-throat-.21,ceiling-throat-.15,.96,7)
        if sill and form == "loggia":
            course(base, base+.11, 1, 2)
            for at in (.17, .50, 1):
                course(base+at*sill, base+at*sill+.055, .976, 5)
            for n in range(1, divisions*4):
                u0 = step*n/4
                b.trim(back,u0-.031,u0+.031,base+.08,base+sill+.035,depth*.98,5)
        elif sill:
            course(base, base+sill, .965, 5)
            course(base+sill, base+sill+.08, .99, 2)
        elif form == "porch":
            if b.ref=="w1351614530":
                course(ceiling-.78,ceiling-.49,.97,5)
                b.trim(back,0,step*.61,.24,ceiling-.8,depth*.49,5)
            if b.ref == "w1341691931":
                course(ceiling-.74,ceiling-.5,1,5)
                course(ceiling-.81,ceiling-.74,.98,7)
                for j in range(1,divisions):
                    at = step*j
                    b.trim(back,at-.22,at+.22,0,ceiling-.82,depth*.86,7)
            if b.observed.get("doublePost"):
                course(ceiling-.65,ceiling-.49,.99,7)
                for j in range(1,divisions):
                    k = j*step
                    b.trim(back,k+.28,k+.42,0,ceiling-.65,depth*.975,7)
            course(ceiling-2*throat, ceiling-throat, 1, 5, cap=False)
            course(0, .23, .84, 7)
        for j in range(divisions):
            lo, hi = j*step, (j+1)*step
            if j:
                b.trim(back, lo-column, lo+column, base, ceiling-throat, depth*.93, 7)
            if b.observed.get("wings") and j in (0,divisions-1) and i:
                strip = (hi-lo)*(.388 if b.ref=="w1305582973" else .315)
                for p0,p1 in ((lo+column,lo+strip),(hi-strip,hi-column)):
                    b.trim(back,p0,p1,base,ceiling-throat,depth*.994,7)
                b.trim(back,lo+strip,hi-strip,base,base+sill,depth*.996,7)
            elif form in ("loggia","porch") and i and j%3==0:
                b.trim(back, lo+column, hi-column, base+sill, ceiling-throat, depth*.43, 7)
            elif form != "arcade":
                middle = lo+step*.52
                b.trim(back, middle-.044, middle+.044, base, ceiling-throat, depth*.25, 5)
        if not i and form == "band" and ceiling > 2.25:
            course(ceiling-.73, ceiling-.49, .86, 5)
    return True


def frontage(b, poly, height, levels, tags):
    form = b.observed["front"]
    if form == "asuncion":
        from north_lefevre import asuncion
        asuncion(b,poly,height)
        return
    if form == "terrano":
        from north_terrano import terrano
        terrano(b,poly,height,levels)
        return
    if form == "canopy":
        shade(b,poly,height,0,rim=5)
        return
    if form == "vault":
        from north_nave import nave
        nave(b,poly,height)
        return
    if b.observed.get("bell"):
        # The small square bell tower rises on the projecting corner of
        # Santa María. Keep the top of the opening below the flat cap.
        shaft = Polygon([(-778.8,-5489.7),(-773,-5492.3),(-770.7,-5487.1),(-776.4,-5484.6)])
        if b.ref!="w1283831017" or not poly.covers(shaft):
            raise ValueError("Check the bell tower corner")
        h=height
        height=h*.59
        b.perimeter(shaft,height,h-2.9,7)
        b.perimeter(shaft,h-2.9,h-.38,6)
        b.perimeter(shaft,h-.38,h,7)
        b.roof(shaft,h,2)
        for p,q in edges(shaft):
            d=hypot(q[0]-p[0],q[1]-p[1])
            for j in range(3):
                a=j*(d-.08)/3
                b.trim((*p,*q),a,a+.28,h-2.9,h-.38,.06,7)
            for j in range(3):
                y=h-2.48+j*.57
                b.trim((*p,*q),.07,d-.07,y,y+.075,.11,4)
    shape = tags.get("roof:shape") or b.observed.get("roofForm")
    roof_height = height-(.86 if b.observed.get("crests") else 0)
    if form=="portal" and b.ref=="w1286386309":
        roof_height=height-1.27
    top = b.roof_profile([poly], shape, roof_height, True, tags)
    x, z = b.row["street"]

    def rank(pair):
        (x0, z0), (x1, z1) = pair
        u, v = x1-x0, z1-z0
        dx, dz = x-(x0+x1)*.5, z-(z0+z1)*.5
        width, dist = hypot(u,v), hypot(dx,dz)
        front = (dx*v-dz*u)/max(.001, width*dist)
        return (1+front)**2*min(32,width)**.69/(dist+10)

    shell = set_precision(poly,0).buffer(.003)
    # Shopping rows can span multiple setbacks. Select the actual edges
    # by midpoints instead of extending relief across a jog or a driveway.
    picked = b.observed.get("frontAt", [])
    found = set()
    for pair in sorted(edges(poly), key=rank, reverse=True):
        (x0,z0), (x1,z1) = pair
        match = next((i for i,(a,c) in enumerate(picked)
                      if hypot((x0+x1)*.5-a,(z0+z1)*.5-c)<1.2), None)
        want = match is not None if picked else not found
        if want and colonnade(b,pair,shell,top,levels,form):
            found.add(match)
            continue
        # Carry the visible plinth around the return. Blind walls at the
        # rear stay plain unless the register supports additional relief.
        if top > 3.0:
            b.wall(*pair[0],*pair[1],0,.37,7 if form=="split" else 5)
            b.wall(*pair[0],*pair[1],.37,top-.23,7)
            b.wall(*pair[0],*pair[1],top-.23,top,2)
        else:
            b.wall(*pair[0],*pair[1],0,top,7)
    if len(found) != max(1,len(picked)):
        raise ValueError((b.ref, "Check the selected facade edges", found))
