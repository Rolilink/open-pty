"""Building-specific profiles in Bella Vista. Dimensions in metres."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, pi, sin
from shapely import Polygon
from shapely.ops import orient
from block_towers import inset, shelf, street_piers
from facade_parts import fronts
from east_parts import face, line_piers, section, shade, hedge


def study_sections(b,sections):
    if b.ref=="w158536793":
        # Two unheighted skylights inside the existing roof, not extra floors.
        out=list(sections)
        for key in ("w1349607704","w1349607705"):
            part=b.row["parts"][key]
            assert part["tags"]["roof:shape"]=="dome" and all(r[0]!=key for r in out)
            assert not part["tags"].get("height") and not part["tags"].get("building:levels")
            out.append([key,8.15,"visual estimate",6.4,part["shapes"],[]])
        return out
    if b.ref=="w1237315211":
        assert len(sections)==1 and sections[0][1]==6.4
        peak=b.observed["visualPeak"]
        return [*sections,[b.ref,peak,"visual estimate",6.4,sections[0][4],[]]]
    if b.ref=="w734911312":
        # Retain the tagged two levels as one pickable group. The separate
        # photo study uses the same owner. Do not assign it invented OSM IDs.
        assert len(sections)==1 and sections[0][1]==6.4
        peak=b.observed["visualPeak"]
        assert peak==100
        return [*sections,[b.ref,peak,"visual estimate",6.4,sections[0][4],[]]]
    return sections


def vault(f,a,c,z,spring,top,depth,back,slot=7):
    """Rounded soffit with a visible inner return and a contrasting rim."""
    b=f.b
    assert 0<a<c<1 and spring<z<top
    def v(i,d,u=0,cap=False):
        t=pi*i/14
        x=(a+c-(c-a)*cos(t))/2
        y=top if cap else spring+(z-spring)*sin(t)+u
        return (*f.point(x,d),y)
    for i in range(14):
        j=i+1
        b.face(slot,[v(i,depth),v(i,depth,cap=True),v(j,depth,cap=True),v(j,depth)])
        b.face(4,[v(i,depth),v(j,depth),v(j,back),v(i,back)])
        b.face(2,[v(i,depth+.04),v(i,depth+.04,.078),v(j,depth+.04,.078),v(j,depth+.04)])


def railing(f,a,c,lo,depth,n):
    f.strip(a,c,lo,lo+.077,depth,11)
    f.strip(a,c,lo+.64,lo+.71,depth,11)
    line_piers(f,n,lo,lo+.691,depth-.054,11,a=a,c=c,width=.063)


def skylight(b,p,h):
    from calidonia_studies import revolve
    cx,cz=p.centroid.coords[0]
    pts=list(p.exterior.coords)[:-1]
    def ring(r):
        return [(cx+(x-cx)*r,cz+(z-cz)*r) for x,z in pts]
    levels=[(6.4,1),(6.67,1),(6.72,.961),(7.14,.87),(7.64,.64),(8.03,.31),(h,0)]
    revolve(b,[(y,ring(r)) for y,r in levels],[11,7,13,3,13,3])
    for a,c in zip(pts,pts[1:]+pts[:1]):
        for (lo,r),(hi,t) in zip(levels[2:-1],levels[3:]):
            def v(frac,u,rise):
                x=a[0]+(c[0]-a[0])*frac
                z=a[1]+(c[1]-a[1])*frac
                return cx+(x-cx)*u,cz+(z-cz)*u,rise+(.034 if u else 0)
            b.face(2,[v(0,r,lo),v(0,t,hi),*([v(.048,t,hi)] if t else []),v(.048,r,lo)])


def concordia(b,p,h,key):
    if key!=b.ref:
        return skylight(b,p,h)
    assert h==6.4
    b.palette[11]=0x899398
    b.palette[14]=0x253b45
    core=inset(p,3.08)
    b.perimeter(core,0,h-.38,7)
    for f in fronts(b,core,8.5):
        if max(f.aspect(56),f.aspect(326))<.76:
            n=max(1,round(f.length/8.46))
            f.glazing(.04,.96,.43,2.36,1,n,hue=6,gap=.29)
            f.strip(.024,.973,2.29,2.61,.59,11)
            f.glazing(.049,.949,3.38,4.41,1,n,hue=3,gap=.135)
            f.strip(.058,.968,4.37,4.52,.46,7)
            continue
        # Pale parapet above a long recess, and dark scalloped gallery.
        main=f.aspect(56)>.87
        f.strip(.007,.993,0,2.49,.265,14)
        nfront=round(f.length/2.3)
        for j in range(nfront):
            f.pane(.016+.966*j/nfront,.016+.966*(j+.924)/nfront,0,2.391,.31,3)
        line_piers(f,nfront,0,2.36,.365,11,width=.064)
        for a,c in ([(.006,.448),(.552,.995)] if main else [(.006,.995)]):
            f.strip(a,c,2.33,2.603,2.56,7)
            f.strip(a,c,4.21,4.438,2.57,7)
        f.strip(.006,.995,2.59,4.223,1.69,14)
        f.glazing(.011,.988,2.64,4.209,1,round(f.length/2.48),depth=1.85,hue=3,apron=.028,gap=.059)
        f.strip(.011,.989,4.38,6.11,.134,8)
        f.strip(.009,.986,4.39,5.88,.892,14)
        n=10 if main else 11
        for j in range(n):
            u=.009+.98*j/n
            v=u+.981/n
            end=(j==1 or j==n-2)
            if end:
                f.strip(u,v,2.27,5.89,2.17,7)
                f.strip(u+.01,v-.01,2.71,4.48,2.42,6)
                vault(f,u+.009,v-.009,5.04,4.17,5.62,2.71,2.23)
                f.strip(u+.008,v-.008,2.53,2.72,2.72,7)
            else:
                vault(f,u+.002,v-.002,6.033,5.079,6.237,2.93,.904)
            if not (main and j==5):
                shelf(b,section(f,u-.0016,u+.0016,1.77,2.71),0,5.943,7)
            if not (main and j in (4,5)):
                railing(f,u+.003,v-.003,4.399,2.51,6)
            if j%3==1 and not end:
                vault(f,u+.018,v-.018,2.22,1.37,2.38,2.79,.35)
                f.piers([(u+.011,u+.018),(v-.018,v-.011)],0,1.59,2.8,7)
        if main:
            # Way 158536972 meets the midpoint of the street elevation.
            # The entrance vault overlaps the gallery. Leave a real gap
            # between the two railings for the upper approach.
            x,z=f.point(.5,3.08)
            assert abs(x+641.1)<1 and abs(z+1612.96)<1
            f.strip(.455,.545,0,5.68,2.49,8)
            vault(f,.452,.548,5.91,4.629,6.171,2.992,2.51,11)
            # The curb is 2.4 m below datum. Carry the glass down and
            # keep a narrow bridge sill above a shaded street entrance.
            f.glazing(.464,.536,2.241,4.671,1,3,hue=3,depth=2.541,apron=.04)
            f.strip(.449,.551,1.37,1.64,3.021,11)
            f.strip(.478,.523,0,1.294,2.598,3)
            f.piers([(.471,.477),(.523,.529)],0,1.308,2.862,7)
            f.piers([(.443,.452),(.548,.557)],0,4.77,3.01,7)
    shelf(b,inset(p,.142),6.114,h,7,True)


def curtain(b,plate,lo,hi,steps,glass,band,*,vertical=0):
    """Offset, divided glazing with expressed slab edges and deep corner caps."""
    b.perimeter(plate,lo,hi-.19,glass)
    step=(hi-lo)/steps
    for t in fronts(b,plate,2.47):
        for i in range(steps):
            y=lo+(i+1)*step
            t.strip(.001,.999,y-.234,y-.082,.123,band)
            if i%4==0:
                t.strip(.007,.993,y-.36,y-.309,.095,11)
        if vertical:
            n=max(2,round(t.length/vertical))
            line_piers(t,n,lo+.05,hi-.18,.178,11,width=.072)
        t.strip(.002,.027,lo,hi-.164,.216,6)
    shelf(b,plate,hi-.22,hi,11)


def mercantil(b,p,h,base):
    # The camera-facing corner is on Calle 50. All towers, returns and
    # blades are estimates, within the single v1 Cubikos outline.
    f=face(b,p,29)
    assert f.length>38 and f.length<39
    b.palette[13]=0x83a7c0
    b.palette[14]=0x416a83
    b.palette[11]=0xb2c4ce
    def rect(a,c,d,e):
        return section(f,a,c,-d,-e)
    if not base:
        # Through-drive and shallow glass porch with a rounded entry canopy.
        lobby=rect(.071,.919,91,11.84)
        b.perimeter(lobby,0,h-.34,14)
        for t in fronts(b,lobby,4):
            t.glazing(.01,.99,.22,h-.5,2,max(2,round(t.length/2.24)),
                      gap=.077,apron=.045,depth=.137,hue=3)
            line_piers(t,max(3,round(t.length/7.1)),.035,h-.31,.37,11,width=.201)
        shelf(b,rect(.033,.951,92,10.53),h-.38,h,11,True)
        apron=face(b,lobby,29)
        apron.curve(.075,.976,4.71,5.355,.079,5.47,3.17,2,16)
        apron.curve(.072,.98,5.33,5.59,.14,5.6,3.23,6,16)
        apron.curve(.075,.98,5.578,5.99,5.41,5.68,3.16,13,16)
        for a in [.17,.79]:
            shelf(b,section(apron,a,a+.027,.77,5.37),0,4.81,11)
        hedge(apron,.026,.136,0,6,1.34,1.73)
        return
    # An open parking stack to the rear and a shorter striped glass wing.
    parked=rect(.04,.958,91.9,51.3)
    tower=rect(.041,.94,51.27,22.34)
    b.perimeter(rect(.244,.651,87.2,54.23),base,26.44,8)
    for j in range(7):
        y=base+2.87*j
        street_piers(b,inset(parked,.49),y,y+2.604,6.7,.49,.51,7)
        shelf(b,parked,y+2.586,y+2.87,7,True)
        for t in fronts(b,parked,4):
            t.strip(.011,.989,y+.037,y+.69,.41,7)
    curtain(b,inset(parked,1.19),26.49,52.4,7,14,11)
    shelf(b,rect(.21,.722,87.85,63.2),52.37,54.08,2)
    curtain(b,tower,base,56,13,14,13,vertical=4.28)
    # The high pane starts ahead of the smaller return and the slot
    # continues down to the awning. Keep the end of the wing glazed.
    curtain(b,rect(.403,.929,22.31,19.98),base,56,13,13,11,vertical=4.612)
    # The two blue planes terminate independently. A white spine runs
    # between them. The higher glass box cantilevers above a vertical notch.
    higher=rect(.403,.929,51.07,19.98)
    lower=rect(.045,.302,50.91,23.94)
    curtain(b,inset(lower,.63),56,63.13,2,14,11)
    shelf(b,rect(.125,.296,45.24,26.45),63.06,64.03,6)
    curtain(b,higher,56,67,3,13,11)
    # Pale horizontal spandrels and a bright leading edge catch the
    # setback from the opposite sidewalk.
    crown=rect(.323,.983,53.13,17.115)
    shelf(b,crown,66.87,67.32,11,True)
    curtain(b,crown,67.301,h-.464,9,13,11,vertical=6.43)
    shelf(b,rect(.316,.985,53.31,16.832),h-.47,h,11)
    for t in fronts(b,crown,6.52):
        if t.aspect(29)>.6 or t.aspect(119)>.6:
            for i in range(9):
                y=67.96+i*3.57
                t.strip(.028,.965,y,y+.209,.217,11)
    shelf(b,rect(.362,.401,23.11,18.87),6.39,66.97,7)
    shelf(b,rect(.019,.041,24.07,21.53),6.391,56.4,7)
    # Narrow mullion returns and a seam distinguish the roof blade in profile.
    shelf(b,rect(.327,.343,51.87,16.82),67.47,h,6,True)
    shelf(b,rect(.927,.943,23.31,19.14),6.392,66.51,6)
    lip=face(b,higher,29)
    lip.strip(.505,.939,6.46,66.93,.598,14)
    for i in range(16):
        z=7.61+i*3.756
        lip.strip(.506,.935,z,z+.215,.67,11)
    for j in range(7):
        a=.06+j*.042
        shelf(b,rect(a,a+.026,25.38,19.12),55.99,57.47,11)


def brasil(b,p,h):
    # Construction on the snapshot. The glass and garage are visible in
    # January 2024. Work wholly within the C-shaped way, even at roof level.
    assert b.ref=="w382508472"
    assert h==b.observed["estimate"]==66
    b.palette[14]=0x294d73
    b.palette[13]=0x588eb3
    b.palette[11]=0xb5c2c9
    floor=11.68
    shade(b,p,3.86,setback=3.09,step=7.21)
    b.perimeter(inset(p,3.26),3.86,floor-.26,8)
    street_piers(b,inset(p,1.032),3.85,floor-.17,7.37,.42,.42,2)
    for y in [3.83,6.43,9.03]:
        shelf(b,inset(p,.09),y-.082,y+.824,7,True)
    shelf(b,p,floor-.43,floor,7,True)
    for f in fronts(b,inset(p,.69),7):
        if f.aspect(236)>.44:
            f.strip(.075,.218,4.56,9.85,.563,11)
            f.strip(.091,.207,4.62,9.81,.617,5 if f.length<16 else 13)
    # Reflecting blue facets wrap around a dark vertical corner. The
    # parking side is lower. The light blade and dark lip end independently.
    def ring(*pts):
        return orient(Polygon(pts),sign=1)
    front=ring((571.83,-2031.74),(579.48,-2035.43),(594.99,-2038.53),
               (593.3,-2024.27),(585.28,-2023.15),(583.91,-2023.99),
               (576.1,-2022.73))
    inner=ring((595.08,-2038.54),(597.46,-2039.48),(607.22,-2038.32),
               (618.03,-2036.44),(627.8,-2032.68),(623.7,-2022.68),
               (606.09,-2023.45),(593.32,-2024.32))
    curtain(b,front,floor,h-.43,14,13,11,vertical=5.1)
    curtain(b,inner,floor,h-3.32,13,13,11,vertical=5.25)
    shelf(b,inset(front,.23),h-.438,h,6)
    for t in fronts(b,front,5):
        if t.aspect(294)>.41:
            t.strip(.415,.495,3.97,h,.504,7)
            t.strip(.072,.124,3.99,h-.29,.511,11)
            t.strip(.856,.939,3.91,h-.6,.55,13)
            t.strip(.859,.935,3.98,h-.64,.573,14)
    for t in fronts(b,front,1.59):
        if t.length<2.12:
            t.strip(.059,.943,3.88,h-.423,.344,14)
    shelf(b,inset(inner,.43),h-3.34,h-2.93,7)
    raised=face(b,inner,0)
    raised.strip(.039,.369,h-2.949,h-.441,.461,7)
    raised.strip(.089,.331,h-2.941,h-1.121,.492,14)
    for t in fronts(b,inner,6):
        t.strip(.05,.11,floor,h-2.971,.487,11)
    # A second, shorter ribbon on the return, set behind the drive.
    wing=ring((625.44,-2029.45),(637.1,-2029.06),(649.21,-2007.99),
              (633.5,-2002.46),(627.26,-2011.03),(622.66,-2019.73))
    curtain(b,wing,floor,37.44,7,13,11,vertical=4.72)
    shelf(b,inset(wing,2.51),37.32,39.14,7)
    south=ring((590.11,-1994.02),(622.54,-2007.16),(627.37,-1994.35),(596.34,-1979.97))
    # Southern approach in image 1089995348767147 gives an
    # approximate 35–39 m edge at the near end of the low blue plane.
    curtain(b,south,floor,36.33,7,13,11)
    shelf(b,inset(south,.18),36.24,36.87,7)
    near=face(b,south,23)
    near.strip(.917,.995,floor,36.86,.422,11)
    near.strip(.886,.909,12.11,36.38,.283,14)
    near.strip(.001,.989,34.91,35.182,.397,11)

def build_site(b,p,h,base,key):
    from bella_shops import markets, espana, rey, park_plaza
    from bella_shops import transistmica, shopfronts, veraneras
    from bella_civic import metro, chapel, tiled_front, halls, faculty, open_theatre
    if b.ref=="w158536793":
        return concordia(b,p,h,key)
    if b.ref=="w734911312":
        return mercantil(b,p,h,base)
    if b.ref=="w73332677":
        return markets(b,p,h,True)
    if b.ref=="w73332675":
        return markets(b,p,h,False)
    if b.ref=="w382500355":
        return espana(b,p,h,True)
    if b.ref=="w382500357":
        return espana(b,p,h,False)
    if b.ref=="r19620513":
        return rey(b,p,h)
    if b.ref=="w1237114190":
        return park_plaza(b,p,h)
    if b.ref=="w382508472":
        return brasil(b,p,h)
    if b.ref=="w73332673":
        return transistmica(b,p,h,key)
    if b.ref=="w222564133":
        return transistmica(b,p,h,key)
    if b.ref=="w382561031":
        return shopfronts(b,p,h,60,"canopy")
    if b.ref=="w383842674":
        return shopfronts(b,p,h,326,"portal")
    if b.ref=="w382566600":
        return shopfronts(b,p,h,40,"beam")
    if b.ref=="w1348853121":
        return shopfronts(b,p,h,34,"court")
    if b.ref=="w382561039":
        return shopfronts(b,p,h,60,"doral")
    if b.ref=="w382544252":
        return shopfronts(b,p,h,60,"cream")
    if b.ref=="w382345523":
        return shopfronts(b,p,h,210,"grille")
    if b.ref=="w1347122555":
        return shopfronts(b,p,h,330,"tile")
    if b.ref=="w383829618":
        return shopfronts(b,p,h,235,"timber")
    if b.ref=="w1282265764":
        return shopfronts(b,p,h,248,"trees")
    if b.ref=="w222533122":
        return shopfronts(b,p,h,239,"yard")
    if b.ref=="w255534867":
        return shopfronts(b,p,h,235,"louver")
    if b.ref=="w382323013":
        return shopfronts(b,p,h,342,"office")
    if b.ref=="w1347368768":
        return shopfronts(b,p,h,152,"garage")
    if b.ref=="w691278721":
        return veraneras(b,p,h)
    if b.ref=="w383631565":
        return metro(b,p,h,326)
    if b.ref=="w383631564":
        return metro(b,p,h,326)
    if b.ref=="w382577617":
        return metro(b,p,h,326)
    if b.ref=="w383631566":
        return metro(b,p,h,326)
    if b.ref=="w382561035":
        return metro(b,p,h,331)
    if b.ref=="w382561030":
        return metro(b,p,h,331)
    if b.ref=="w382548129":
        return metro(b,p,h,331)
    if b.ref=="w1237315211":
        return chapel(b,p,h,base)
    if b.ref=="w1285277979":
        return tiled_front(b,p,h)
    if b.ref=="w865823745":
        return halls(b,p,h,True)
    if b.ref=="w222509157":
        return halls(b,p,h,False)
    if b.ref=="w226289509":
        return faculty(b,p,h)
    if b.ref=="w581437590":
        return open_theatre(b,p,h)
    if b.ref=="w1347437431":
        return shopfronts(b,p,h,157,"split")
    if b.ref=="w382544255":
        return shopfronts(b,p,h,59,"low")
    if b.ref=="w382553039":
        return shopfronts(b,p,h,37,"finial")
    raise ValueError(b.ref)
