"""Original harbor craft. Relative sizes, outfits and berths are illustrative."""
# SPDX-License-Identifier: CC0-1.0
from math import dist
from cinta import Part, shift, left, bar, taper, disk, unit, positive, kit, blend

SEA = -1.4
FINISHES = {
    "Salt":("Paint","fffdf2"), "Hull":("Paint","e1e8e6"),
    "Navy":("Paint","25435d"), "Bilge":("Paint","293b47"),
    "Forest":("Paint","008678"), "Oxide":("Paint","b64936"),
    "Indigo":("Paint","3c638c"), "Vermilion":("Paint","e7663b"),
    "Sandal":("Paint","ede0c1"),"Deck":("Concrete","b89778"),
    "Cabin":("Glass","1d4053"),"Sky glass":("Glass","45778d"),
    "Silver":("Metal","b8c5c6"),"Wire":("Metal","697783"),
    "Canvas":("Paint","2e7889"),"Rubber":("Paint","24343c")
}


def strap(part,mat,a,b,w):
    """Tubing with square cross-section, including sloped guard rails."""
    if dist(a[:2],b[:2])<.001:
        taper(part,mat,a,b,w*.64,w*.64,4)
        return
    v=left(unit(a[:2],b[:2]))
    def end(p):
        return [(*shift(p,v,j*w),p[2]+k*w) for j,k in
                [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
    ring1,ring2=end(a),end(b)
    join(part,mat,ring1,ring2)


def join(part,material,a,b):
    for i in range(len(a)):
        part.face(material,a[i-1],a[i],b[i],b[i-1])


def flatboat(base,p,deck,l,w,i,paint,mid,fine):
    """Long, low open skiff with a hollow cockpit, thwarts and transom motor."""
    s=[(-.48,.65+.07*(i%3)),(-.31,.96),(.04,1),(.32,.68+.055*(i%4)),
       (.412,.49),(.47,.23),(.50,.035)]
    def row(t,z,nose):
        side=[(a*l,b*w*t*.5,z+nose*max(0,(a-.12)/.38)**2) for a,b in s]
        return [(*p(x,-y),h) for x,y,h in side]+[(*p(x,y),h) for x,y,h in side[::-1]]
    keel=row(.53,SEA-.27,0)
    stripe=row(.89,SEA+.19,.21)
    rise=.38+.055*(i%5)
    edge=row(1,deck,rise)
    inside=row(.88,deck+.015,rise)
    footwell=row(.64,SEA+.14,.18)
    join(base,'Bilge',keel,stripe)
    upper=row(.978,deck-.112,rise-.08)
    join(base,paint,stripe,upper)
    join(base,['Sandal','Salt','Vermilion','Mango'][i%4],upper,edge)
    join(base,'Salt',edge,inside)
    join(base,'Hull',inside,footwell)
    base.face('Deck',*footwell)
    base.face('Bilge',*keel[::-1])
    for a in [-.28,-.06,.17,.32]:
        d=(.363 if a<.2 else .28)*w
        bar(mid,'Sandal' if i%2 else 'Forest',p(a*l,-d),p(a*l,d),.25,deck-.18,deck-.1)
    bar(mid,'Rubber',p(-l*.47,0),p(-l*.414,0),.4,SEA-.04,deck+.29,'Silver')
    for y in [-1,1]:
        bar(fine,'Timber',p(-.2*l,y*w*.31),p(.19*l,y*w*.30),.065,deck-.09,deck-.02)
    for j in range(2):
        fine.prism('Oxide' if j else 'Navy',disk(p((.09-.33*j)*l,.1*w),.21,7),SEA+.21,deck-.08,'Sandal')


def cruiser(base,p,deck,l,w,i,kind,paint,mid,fine):
    """Section-built hull, inclined wheelhouse glazing and separate cockpit."""
    fishing=kind in ('launch','trawler')
    cabin=kind in ('cabin','trawler')
    sport=kind in ('sport','flybridge')
    h=min(2.15,max(1.59,.128*l))*(1 if fishing else (.82 if kind=='express' else .91+.046*(i%4)))
    stations=[(-.49,.76),(-.38,.95),(-.12,1),(.16,.95),(.28,.835),(.36,.69),
              (.414,.54),(.46,.33),(.488,.15),(.50,.038)]
    def ring(s,ratio,z,lift):
        def pt(a,b):
            return (*p(a*l*s,b*w*ratio*.5),z+lift*max(0,(a-.06)/.44)**2)
        return [pt(a,-b) for a,b in stations]+[pt(a,b) for a,b in stations[::-1]]
    keel=ring(.91,.53,SEA-.49,.18)
    stripe=ring(.96,.87,SEA+.16,.23)
    rise=.29+.085*(i%5)
    sheer=ring(1,1,deck,rise)
    rim=ring(.994,.98,deck+.115,rise)
    join(base,'Bilge' if not fishing else 'Oxide',keel,stripe)
    turn=ring(.99,.97,SEA*.35+deck*.65,rise*.82)
    hull=paint if fishing else ('Hull' if i%5 else 'Sandal')
    join(base,hull,stripe,turn)
    join(base,hull,turn,sheer)
    join(base,'Salt' if fishing else paint,sheer,rim)
    base.face('Bilge',*keel[::-1])
    base.face('Sandal' if fishing else 'Salt',*rim)
    bar(mid,'Deck',p(-l*.496,-w*.33),p(-l*.496,w*.33),.28,deck-.62,deck-.5)
    def house(lo,hi,beam,z):
        a,b=lo*l,hi*l
        y=beam*w/2
        return [(*p(x,v),z) for x,v in [(a,-y),(b-.08*l,-y),(b,-y*.53),
                                        (b,y*.53),(b-.08*l,y),(a,y)]]
    lo=-.11 if fishing else (-.12 if cabin else -.203-.011*(i%4))
    hi=.29 if fishing else (.31 if kind=='express' else .25)
    sill=house(lo-.045,hi+.025,.83,deck+.025)
    belt=house(lo,hi,.765,deck+h*(.51 if fishing else .597))
    crown=house(lo+.012,hi-(.035 if cabin else .105),.65,deck+h)
    join(base,'Salt' if not fishing else 'Hull',sill,belt)
    join(base,'Cabin' if i%3 else 'Sky glass',belt,crown)
    hip=house(lo-.012,hi-(.03 if cabin else .09),.706,deck+h+.053)
    cap=[(x,y,z+.105) for x,y,z in hip]
    join(base,'Salt',crown,hip)
    join(base,'Salt',hip,cap)
    base.face('Salt' if not fishing else 'Canvas',*cap)
    # Place small fittings on the actual curved sheer line, not on the water.
    for side in [0,1]:
        u=sheer[:len(stations)] if not side else sheer[len(stations):][::-1]
        for j in range(1,len(u)):
            a,b=u[j-1],u[j]
            if j>2 or fishing:
                raised=lambda q:(q[0],q[1],q[2]+.63)
                strap(fine,'Silver',raised(a),raised(b),.039)
                if j<6 or j%2:
                    strap(fine,'Silver',b,raised(b),.036)
        for j in (1,2,3):
            edge=u[j]
            ab=blend(u[j-1],edge,.35)
            cd=blend(u[j-1],edge,.79)
            down=lambda q:(q[0],q[1],q[2]-.27)
            strap(fine,'Cabin',down(ab),down(cd),.102)
        if not fishing:
            for j in [2,3]:
                a=u[j]
                # Fenders hang outside the rub rail, above the waterline.
                b=shift(a,unit(p(0,0),p(0,1 if side else -1)),.101)
                taper(fine,'Navy' if i%2 else 'Salt',(*b,deck-.59),(*b,deck+.016),.118,.096,6)
    for a,b in zip(belt,crown):
        strap(mid,'Salt',a,b,.094)
    for j in (0,2,4):
        for r in ([.5] if j==2 else [.37,.69]):
            strap(fine,'Salt',blend(belt[j],belt[j+1],r),blend(crown[j],crown[j+1],r),.061)
    if kind in ('cabin','express'):
        bar(mid,'Salt',p(-l*.114,0),p(l*.04,0),w*.47,deck+h+.14,deck+h+.34,
            'Canvas' if i%2 else 'Hull')
        if kind=='cabin':
            for sign in (-1,1):
                strap(mid,'Silver',(*p(-l*.402,w*.3*sign),deck+.09),
                      (*p(-l*.355,w*.3*sign),deck+h-.21),.072)
            bar(mid,'Canvas',p(-l*.367,0),p(-l*.111,0),w*.66,deck+h-.23,deck+h-.125)
    # Keep the observation deck, roof and mast on tall sport cruisers at
    # distance. Lose the small aerials first, never the top of the fleet.
    bridge=base if sport and l>=16 else mid
    if sport:
        fly=house(-.161,.117,.53,deck+h+.15)
        top=house(-.147,.063,.425,deck+h+.86)
        join(bridge,'Sky glass',fly,top)
        bridge.face('Sandal',*top)
        for v in [-1,1]:
            for a in (-.126,.012):
                strap(bridge,'Wire',(*p(a*l,.185*w*v),deck+h+.75),
                      (*p(a*l,.158*w*v),deck+h+1.83),.075)
        bar(bridge,'Salt',p(-l*(.158+.013*(i%4)),0),p(l*.064,0),w*.5,deck+h+1.82,deck+h+1.97,
            'Canvas' if i%7==1 else 'Salt')
    if fishing:
        # Stern shade above the work deck, crossbeams and net drums.
        for a in (-.42,-.22):
            for v in (-1,1):
                strap(mid,'Silver',(*p(l*a,v*w*.34),deck+.09),
                      (*p(l*a,v*w*.34),deck+h+.01),.105)
        if kind=='launch':
            bar(mid,'Canvas',p(-l*.45,0),p(-l*.146,0),w*.76,deck+h,deck+h+.11)
        else:
            for v in (-1,1):
                bar(mid,'Silver',p(-l*.425,w*.34*v),p(-l*.11,w*.34*v),.1,deck+h,deck+h+.12)
            for a in (-.37,-.26):
                for v in (-1,1):
                    fine.prism('Forest',disk(p(a*l,.126*w*v),.415),deck+.14,deck+.75,'Mango')
    mast=deck+h+(.16 if not sport else 1.97)
    end=mast+(.92 if kind=='express' else (2.9 if fishing else 1.91))
    centre=p(-.055*l,0)
    taper(bridge,'Silver',(*centre,mast),(*centre,end),.094,.052,5)
    bar(bridge,'Salt',p(-.055*l,-.56),p(-.055*l,.56),.14,end-.38,end-.2)
    if sport or fishing:
        for sign in (-1,1):
            start=(*p(-.11*l,.34*w*sign),deck+h*.62)
            tip=(*p(-.31*l,.45*w*sign),end+.53)
            strap(fine,'Wire',start,tip,.063)
    if i%3==1:
        a=(*centre,end-.47)
        b=(*centre,end-.03)
        c=(*p(-l*.14,.18),end-.28)
        fine.face('Vermilion',a,b,c)
        reverse=[(*shift(point,unit(p(0,0),p(0,1)),.025),point[2]) for point in (c,b,a)]
        fine.face('Vermilion',*reverse)


def fleet(e):
    craft=e.area["berths"]
    for i,r in enumerate(craft):
        kind=r["type"]
        origin=e.local(r["p"])
        u=(r["u"][0],-r["u"][1])
        v=left(u)
        def p(x,y):
            return shift(shift(origin,u,x),v,y)
        l,w=r["length"],r["beam"]
        base=Part(3,f"{kind} {i+1:02} · hull and cabin")
        mid=Part(4,f"Mid {i+1:02} · fittings and bridge")
        fine=Part(5,f"Near {i+1:02} · rails and equipment")
        paint=['Forest','Oxide','Indigo','Salt','Navy','Canvas'][i%6]
        if kind=='panga':
            flatboat(base,p,SEA+.62+.043*(i%4),l,w,i,paint,mid,fine)
        else:
            deck=SEA+min(1.51,.083*l+.12)
            if kind not in ('launch','trawler'):
                paint=['Navy','Indigo','Navy','Forest','Silver'][i%5]
            cruiser(base,p,deck,l,w,i,kind,paint,mid,fine)
        if e.id=='clubdeyates':
            # Short breast line to the nearest point on the berth, never
            # across the aisle. Keep the cleat just inside the deck edge.
            from shapely.geometry import Point, Polygon
            edge=Polygon(e.way(r["near"])).buffer(-.13).boundary
            def mooring(s):
                start=Point(p(-.19*l,s*.484*w))
                q=edge.interpolate(edge.project(start))
                return (q.distance(start),tuple(start.coords[0]),tuple(q.coords[0]))
            d,a,b=min(mooring(s) for s in (-1,1))
            if .3<d<4.2:
                c=blend(a,b,.48)
                strap(fine,'Wire',(*a,deck+.07),(*c,deck*.5-.26),.037)
                strap(fine,'Wire',(*c,deck*.5-.26),(*b,-.362),.037)
                taper(fine,'Wire',(*b,-.47),(*b,-.36),.075,.075,5)
                bar(fine,'Silver',shift(b,u,-.156),shift(b,u,.156),.092,-.39,-.31)
        for part in (base,mid,fine):
            part.finish()
