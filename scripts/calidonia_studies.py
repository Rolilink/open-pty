"""Calidonia. Geometry follows mapped parts, with dated street-facing details."""
# SPDX-License-Identifier: CC0-1.0
from math import pi, cos, sin, sqrt
from shapely import Polygon
from shapely.ops import orient
from block_towers import inset, shelf, street_piers
from facade_parts import fronts
from east_parts import face, fan, hedge, line_piers, section, shade


def study_sections(b,sections):
    if b.ref=="w179079736":
        # This part has a mapped dome footprint without a height. Retain the
        # 6.4 m two-storey plate and keep the estimated shell independently pickable.
        key="w1568340815"
        part=b.row["parts"][key]
        assert part["tags"]["roof:shape"]=="dome" and not part["tags"].get("height")
        assert all(row[0]!=key for row in sections)
        return [*sections,[key,9.14,"visual estimate",6.4,part["shapes"],[]]]
    return sections


def revolve(b,rings,hues):
    # Corresponding samples on closed rings, ordered counter-clockwise on the map.
    for ((lo,a),(hi,c)),slot in zip(zip(rings,rings[1:]),hues,strict=True):
        assert hi>lo and len(a)==len(c)
        for j in range(len(a)):
            v=[(*a[j-1],lo),(*c[j-1],hi),(*c[j],hi),(*a[j],lo)]
            if c[j]==c[j-1]:
                v.pop(1)
            b.face(slot,v)


def onion(b,p,base,h):
    x,z=p.centroid.coords[0]
    ring=list(p.exterior.coords)[:-1]
    levels=[(base,1),(base+.41,.997),(base+.56,.99)]
    for j in range(1,10):
        a=pi*.5*j/10
        levels.append((base+.56+(h-base-.56)*sin(a),.99*cos(a)))
    levels.append((h,0))
    rings=[(y,[(x+(a-x)*r,z+(c-z)*r)for a,c in ring])for y,r in levels]
    revolve(b,rings,[7,11]+[7]*(len(rings)-3))


def minaret(b,p,h):
    assert h==15
    x,z=p.centroid.coords[0]
    rad=p.exterior.distance(p.centroid)*.95
    # Narrow shaft within a square base, with a lantern and an octagonal cap.
    def ring(r):
        return [(x+rad*r*cos(i*pi/4+.15),z+rad*r*sin(i*pi/4+.15))for i in range(8)]
    lower=inset(p,.23)
    shelf(b,lower,0,7.23,7)
    for f in fronts(b,lower,1.21):
        f.strip(.346,.654,.69,5.94,.09,11)
        for j in range(23):
            y=.87+j*.212
            f.glazing(.354,.651,y,y+.203,1,4,hue=14,depth=.127,gap=.51,apron=.32)
    shelf(b,p,7.16,7.44,2,True)
    stem=orient(Polygon(ring(.617)),1)
    b.perimeter(stem,7.44,10.39,7)
    for f in fronts(b,stem,.24):
        f.strip(.19,.81,7.87,10.03,.066,11)
        f.glazing(.22,.78,7.89,10,5,hue=6,gap=.23,depth=.093,apron=.23)
    for y,r,thick in [(10.37,1,.38),(10.75,.94,.19),(12.32,.875,.24)]:
        shelf(b,orient(Polygon(ring(r)),1),y,y+thick,7,True)
    for i,(a,c) in enumerate(ring(.62)):
        pts=[(a+.089*cos(t*pi/2),c+.089*sin(t*pi/2))for t in range(4)]
        b.perimeter(orient(Polygon(pts),1),10.91,12.35,7)
    b.perimeter(Polygon(ring(.36)),10.89,12.36,7)
    revolve(b,[(12.55,ring(.748)),(12.73,ring(.714)),(14.54,ring(.179)),
               (14.61,ring(.225)),(h,ring(0))],[11,7,11,7])


def opening(f,a,c,front,back,spring,peak,cap):
    # A pointed arch is open below the soffit, including in clay shading.
    # Extrude both reveals and the voussoir band across the whole thickness.
    b=f.b
    def pick(j):
        t=j/16
        u=abs(2*t-1)
        rise=sqrt(max(0,1-u*u))*(1-.315*u)
        return a+(c-a)*t,spring+(peak-spring)*rise
    def p(t,d,h):
        return (*f.point(t,d),h)
    for i in range(16):
        l,y=pick(i)
        r,h=pick(i+1)
        b.face(7,[p(l,front,y),p(l,front,cap),p(r,front,cap),p(r,front,h)])
        b.face(7,[p(r,back,h),p(r,back,cap),p(l,back,cap),p(l,back,y)])
        b.face(4,[p(l,front,y),p(r,front,h),p(r,back,h),p(l,back,y)])
        b.face(2,[p(l,front+.034,y),p(l,front+.034,y+.115),
                  p(r,front+.034,h+.115),p(r,front+.034,h)])


def jama(b,p,h,key):
    if key=="w1568340815":
        onion(b,p,6.4,h)
        return
    if key!="w179079736":
        minaret(b,p,h)
        return
    b.palette[2]=0xdfdfd5
    core=inset(p,2.11)
    b.perimeter(core,0,h-.38,7)
    for side in fronts(b,core,3.05):
        if side.aspect(62)>.9:
            continue
        n=max(2,round(side.length/2.41))
        for j in range(n):
            a=(j+.209)/n
            side.strip(a,a+.49/n,1.23,4.23,.127,2)
            side.glazing(a+.036/n,a+.46/n,1.32,4.01,1,2,hue=13,depth=.178,gap=.16,apron=.025)
            side.strip(a-.033/n,a+.525/n,1.11,1.26,.26,7)
        side.strip(.014,.984,h-.64,h-.45,.31,2)
    # The projecting portico faces Avenida México, between the mapped towers.
    f=face(b,core,62)
    f.strip(.014,.986,.03,4.96,.18,8)
    f.glazing(.018,.982,0,4.73,1,9,gap=.143,apron=.03,depth=.211,hue=14)
    for j in range(3):
        c=.5+(j-1)*.316
        opening(f,c-.135,c+.135,1.96,.32,2.86,5.14,5.8)
        line_piers(f,7,0,2.77,1.12,11,a=c-.119,c=c+.119,width=.052)
    for i in range(4):
        center=.026+.316*i
        a,c=center-.023,center+.023
        shelf(b,section(f,a,c,.192,1.968),0,5.81,7)
        f.strip(a-.002,c+.002,.07,.33,2.034,2)
        f.strip(a-.002,c+.002,2.57,2.78,2.031,2)
    f.strip(.004,.996,5.78,5.99,2.042,7)
    shelf(b,inset(p,.3),5.978,6.174,2,True)
    shelf(b,inset(p,.48),6.17,h,7)


def museum(b,p,h,key):
    upper=key=="w1587019475"
    x,z=-1929.64,317.9
    b.palette[1]=0x955237
    shell=inset(p,.86)
    roof=h-1.13 if upper else h
    b.perimeter(shell,0,roof-.41,7)
    for t in fronts(b,shell,2.91):
        n=max(1,round(t.length/2.56))
        floors=2 if upper else 1
        for i in range(n):
            a=(i+.13)/n
            for j in range(floors):
                v=j*2.39
                t.strip(a,a+.68/n,v+.63,v+2.25,.097,2)
                t.glazing(a+.034/n,a+.658/n,v+.75,v+2.18,1,2,depth=.162,hue=14,gap=.11,apron=.01)
                t.strip(a-.053/n,a+.76/n,v+.56,v+.75,.27,12)
                if not j:
                    t.strip(a-.074/n,a+.79/n,2.44,2.66,.757,1)
        t.strip(.004,.996,.08,.54,.287,12)
    shelf(b,inset(p,.095),roof-.46,roof-.19,5,True)
    b.pitch(inset(p,.18),"hipped",roof-.19,roof)
    if upper:
        # Dark stair slit and deep circular cornice at the curved corner.
        # The upper storey and crown share the two-level height envelope.
        # The flank sits lower than the drum in both dated street views.
        def ring(radius,margin):
            pts=[(x+radius*cos(j*pi/24),z+radius*sin(j*pi/24))for j in range(48)]
            return orient(Polygon(pts).intersection(p.buffer(-margin)),1)
        column=ring(3.24,.54)
        b.perimeter(column,.04,h-.21,7)
        for t in fronts(b,column,.23):
            if t.aspect(61)>.984:
                t.strip(.022,.978,.82,h-1.69,.104,8)
                t.strip(.009,.989,.68,.84,.143,12)
        cap=ring(3.76,.07)
        shelf(b,cap,h-.29,h-.08,5,True)
        shelf(b,ring(3.71,.085),h-.1,h,7)
        shelf(b,ring(3.51,.309),h-.43,h-.28,12,True)
        # Small projecting dentils below the circular lip.
        for t in fronts(b,column,.29):
            if t.aspect(61)>.23:
                for j in range(max(1,round(t.length/.44))):
                    n=max(1,round(t.length/.44))
                    t.strip((j+.19)/n,(j+.69)/n,h-.615,h-.411,.296,7)
        f=face(b,shell,61)
        f.strip(.264,.609,.17,2.58,.25,8)
        f.piers([(.224,.276),(.61,.664)],0,2.97,.66,2)
        f.strip(.195,.708,2.89,3.19,.844,2)


def methodist(b,p,h):
    # The cream, perforated screen continues round the low return.
    b.palette[1]=0x9a3c2f
    core=inset(p,4.37)
    b.perimeter(core,0,h-1.12,7)
    for t in fronts(b,core,4.3):
        if t.aspect(60)<.7:
            t.strip(.025,.975,.54,h-1.26,.14,12)
            t.glazing(.036,.97,.56,h-1.22,7,max(5,round(t.length/.46)),depth=.183,gap=.49,hue=6,apron=.42)
            t.strip(.013,.989,.04,.62,.34,5)
    f=face(b,core,60)
    f.strip(.024,.978,.08,2.51,.33,8)
    f.glazing(.193,.78,.04,2.43,1,8,gap=.06,apron=.061,hue=3,depth=.39)
    # Solid returns and soffit carry the entry shadow beyond the fence.
    shelf(b,section(f,.183,.817,.17,4.19),2.39,2.71,7,True)
    f.strip(.171,.828,2.59,2.983,4.31,7)
    f.strip(.17,.829,2.92,3.017,4.345,1)
    f.strip(.186,.814,2.415,2.518,4.255,6)
    for a,c in [(.195,.221),(.779,.805)]:
        shelf(b,section(f,a,c,3.88,4.12),0,2.411,8)
    f.strip(.28,.715,2.77,h-.47,.85,7)
    f.glazing(.301,.691,3.02,h-.54,15,17,hue=6,gap=.24,apron=.43,depth=.91)
    for a,c in [(.065,.18),(.804,.913)]:
        for i in range(6):
            f.strip(a,c,3.61+i*.199,3.71+i*.199,.41,6)
    f.strip(.483,.52,2.63,h-.84,1.02,5)
    f.strip(.389,.609,4.46,4.71,1.06,5)
    low=inset(p,3.28)
    shelf(b,low,h-1.26,h-1.03,1,True)
    b.pitch(low,"gabled",h-1.03,h)
    for a,c in [(.034,.259),(.726,.989)]:
        f.strip(a,c,0,.391,3.31,5)
    for a,c in [(.035,.252),(.735,.983)]:
        line_piers(f,16,.38,1.81,3.32,8,width=.06,a=a,c=c)
        f.strip(a-.005,c,.5,.61,3.35,8)
        f.strip(a-.005,c,1.77,1.84,3.35,8)


def build_site(b,p,h,base,key):
    if b.ref=="w179079736":
        jama(b,p,h,key)
    elif b.ref=="w694574390":
        museum(b,p,h,key)
    elif key=="w384052611":
        methodist(b,p,h)
    elif b.ref in {"w384118432","w701345656"}:
        from calidonia_fronts import minor_church
        minor_church(b,p,h,key)
    elif b.row['tags']['building']=="train_station":
        from calidonia_fronts import metro
        metro(b,p,h,308 if key=="w384048955" else 331 if key in {"w385869416","w600887239"} else 61)
    else:
        from calidonia_fronts import presidente, costo, novey, showroom, university, cuba, service
        handlers={"w384113630":presidente,"w387017526":costo,"w387026454":novey,
                  "w179213726":showroom,"r17033271":university,"w611272755":cuba,
                  "w146642283":service}
        handlers[key](b,p,h)
