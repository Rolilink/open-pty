"""Named retail studies, using the mapped parent and part outlines as limits."""
# SPDX-License-Identifier: CC0-1.0
from math import pi, sin
from block_towers import inset, shelf, street_piers
from facade_parts import fronts
from east_parts import deck, face, fan, hedge, line_piers, shade


def tower_wing(b,p,h):
    # Warm, irregular openings beside a deeply set dark glazed seam.
    shade(b,p,4.1,setback=2.45)
    core = inset(p,2.06)
    b.perimeter(core,4.1,h-.51,8)
    for f in fronts(b,core,4.1):
        n=max(2,round(f.length/2.33))
        if f.aspect(99)>.8:
            f.glazing(.025,.975,4.23,h-.64,13,n,gap=.08,apron=.1)
            f.piers([(.017,.049),(.913,.966)],4.4,h-.32,.93,7)
            continue
        # Irregular masonry wings protrude either side of a dark, deep slot.
        L,R=(.033+.934*round(n*.3)/n,.033+.934*round(n*.57)/n) if n>=6 else (.47,.47)
        for x1,x2 in ([(.009,L),(R,.991)] if L<R else [(.009,.991)]):
            f.strip(x1,x2,4.1,h-.51,1.77,7)
        for j in range(n):
            width=.934/n
            middle=.033+width*(j+.5)
            if L<=middle<R:
                f.strip(middle-width*.49,middle+width*.49,4.1,h-1,.19,14)
                for k in range(12):
                    y=4.1+k*(h-5.1)/12
                    f.strip(middle-width*.495,middle+width*.495,y,y+.28,1.15,2)
                continue
            for k in range(12):
                left=middle+width*(.19 if (j+k)%3 else -.23)
                if (3*j+7*k)%17==0:
                    continue
                y=4.1+(h-5.04)*k/12
                f.pane(left-.18*width,left+.18*width,y+.66,y+2.64,1.83,8)
                f.strip(left-.218*width,left+.228*width,y+2.61,y+2.84,2.01,12)
    shelf(b,inset(p,.17),h-.53,h,7,True)


def town(b,p,h,base,key):
    if key=="w1014177376":
        # Tiny residuals in the snapped OSM partition fill no adjacent lot.
        shelf(b,p,0,h,7)
    elif key=="w1309942738":
        tower_wing(b,p,h)
    elif key=="w1309942743":
        # Underpass between the mall volumes. Model the actual soffit at 3.2 m.
        assert base==3.2
        shelf(b,p,base,base+.43,2,True)
        gallery=inset(p,.65)
        b.perimeter(gallery,base+.43,h-.45,3)
        street_piers(b,gallery,base+.38,h-.3,4.22,.32,.57,2)
        shelf(b,p,h-.45,h,7,True)
    elif key.startswith("w157947"):
        # Short pavilions around the raised part.
        shade(b,p,3.07,setback=.88,step=4)
        mid=inset(p,.45)
        b.perimeter(mid,3.07,h-.34,3)
        street_piers(b,mid,3.03,h-.34,2.48,.23,.31,7)
        shelf(b,p,h-.34,h,2,True)
    elif key=="w1309942740":
        # The northern cinema side is clad in vertical, irregular metal strips.
        shade(b,p,3.57,setback=2.52)
        core=inset(p,1.34)
        b.palette[13]=0xe2e7e8
        b.perimeter(core,3.57,h-.45,11)
        for t in fronts(b,core,3):
            n=max(3,round(t.length/1.17))
            for i in range(n):
                l=.013+.974*i/n
                split=7.43+1.24*(i%5)
                t.strip(l,l+.9/n,3.59,split,.56+.27*(i%3),[13,2,11,13][i%4])
                t.strip(l,l+.9/n,split,h-.48,.44+.25*(i%4),[2,11,13][i%3])
        shelf(b,p,h-.47,h,2,True)
    else:
        # Long warmer returns with scattered reveals around the plaza.
        y=3.47
        shade(b,p,y,setback=1.74)
        core=inset(p,.8)
        b.perimeter(core,y,h-.39,12 if key!="w1309942741" else 5)
        for f in fronts(b,core,3.8):
            n=max(2,round(f.length/2.27))
            count=max(1,round((h-y)/3.14))
            if key in {"w1309942739","w1309942741"}:
                f.glazing(.043,.957,y,h-.4,count,n,gap=.118)
                f.strip(.022,.978,y,y+.31,.64,7)
                continue
            for j in range(count):
                step=(h-.39-y)/count
                lo=y+step*j
                if f.aspect(99)>.9:
                    f.strip(.03,.97,lo+.77,lo+step*.79,.15,6)
                else:
                    for i in range(n):
                        x=.044+.89*(i+.18+.24*((j+i)%2))/n
                        f.pane(x,x+.344/n,lo+.64,lo+step*.8,.07,8)
            if f.length>10:
                f.strip(.08,.917,y-.04,y+.29,.73,5)
                f.strip(.055,.947,h-1.11,h-.96,.24,2)
        shelf(b,p,h-.43,h,7,True)


def atrio(b,p,h):
    # Sloping western frontage rolled into the round edge above an open drive.
    shade(b,p,4.93,setback=4.45,step=8.03)
    lip=inset(p,1.7,3.6)
    b.perimeter(lip,4.93,h-.37,3)
    for f in fronts(b,lip,3.42):
        line_piers(f,max(2,round(f.length/2.96)),4.94,h-.41,.21,11,width=.16)
        if f.aspect(271)>.5:
            f.curve(.021,.979,5.02,6.04,.08,.67,.92,2,14)
            f.curve(.013,.988,14.42,h-.65,.08,.91,.63,7,14)
            f.curve(.012,.991,10.41,10.72,.11,.88,.68,11,14)
            for i in range(4):
                f.curve(.018,.984,14.65+i*1.18,14.77+i*1.18,.11,.94,.63,11,14)
            hedge(f,.03,.27,0,7,1.42)
            if f.length>20:
                for t in [.118,.812]:
                    fan(f,t,-.59,4.35,1.72)
        else:
            for i in range(4):
                f.strip(.012,.987,5.15+i*3.44,5.65+i*3.44,.52,1)
    shelf(b,inset(p,.73,3.41),h-.47,h,2,True)


def plaza_real(b,p,h):
    shade(b,p,3.84,setback=3.4)
    block=inset(p,.96,1.8)
    b.perimeter(block,3.84,h-.29,3)
    for f in fronts(b,block,3.7):
        n=max(1,round(f.length/2.54))
        f.glazing(.02,.98,4.01,h-.48,5,n,hue=14,gap=.054,apron=.12)
        for i in range(5):
            y=3.84+i*(h-4.21)/5
            f.strip(.008,.991,y,y+(.71 if i==1 else .29),.51,7 if i<2 else 11)
        if f.aspect(270)>.54:
            f.strip(.06,.906,3.64,4,.86,11)
            f.strip(.016,.109,0,h-.23,.7,1)
    shelf(b,block,h-.35,h,11)


def stacked_shops(b,p,h,bearing,*,capped=7,steel=False,depth=2.04):
    y = 3.21 if h<8 else 3.56
    shade(b,p,y,setback=depth+1.12)
    shell=inset(p,depth)
    b.perimeter(shell,y,h-.25,6)
    for f in fronts(b,shell,3.5):
        n=max(1,round(f.length/2.53))
        f.glazing(.011,.989,y,h-.29,1 if h<8 else 2,n,apron=.07,gap=.065)
        if steel:
            f.strip(.017,.982,y,y+.26,.53,11)
    shelf(b,inset(p,.27),h-.33,h,capped,True)
    return face(b,shell,bearing),y


def plaza507(b,p,h):
    f,y=stacked_shops(b,p,h,189,depth=3.06)
    f.curve(.033,.965,y+.09,h-.71,.02,.53,2.28,3,18)
    # Individual seams follow the bow in plan.
    for i in range(19):
        a=.035+.919*i/18
        edge=.61+2.3*sin(pi*i/18)
        f.strip(a,a+.008,y-.12,h-.31,edge,11)
    f.curve(.032,.967,h-.87,h-.22,.04,.65,2.29,7,18)
    f.strip(.058,.197,y+.26,h-.88,1.98,5)
    f.curve(.027,.975,y-.23,y+.1,.04,.65,2.21,7,18)
    f.piers([(.036,.05),(.345,.361),(.736,.751),(.956,.972)],0,y,1.81,7)


def rada(b,p,h):
    f,y=stacked_shops(b,p,h,342,depth=2.26)
    f.strip(.028,.971,y,h-.38,.42,5)
    # Two nested pitched planes. The dark returns frame a pale triangle.
    for a,c,base,peak,depth,slot in [(.011,.989,y+.04,h-.08,1.96,8),
                                    (.133,.867,y+.06,h-.82,2.01,7)]:
        left=(*f.point(a,depth),base)
        right=(*f.point(c,depth),base)
        apex=(*f.point(.5,depth),peak)
        b.face(slot,[left,apex,right])
    for a,c in [(.011,.5),(.989,.5)]:
        b.face(8,[(*f.point(a,.45),y+.04),(*f.point(a,1.96),y+.04),
                  (*f.point(c,1.96),h-.08),(*f.point(c,.45),h-.08)])
    f.strip(.014,.99,y-.27,y+.035,1.51,2)
    f.piers([(.022,.065),(.897,.942)],0,y,1.36,5)


def build_mall(b,p,h,base,key):
    if b.ref=="w1014177376":
        town(b,p,h,base,key)
        return
    if key=="w1286840093":
        atrio(b,p,h)
    elif key=="w386096982":
        plaza_real(b,p,h)
    elif key=="w1274439772":
        shade(b,p,3.47,setback=5.53,step=8.9)
        core=inset(p,3.1)
        b.perimeter(core,3.47,h-.28,8)
        for y in [3.47,6.38]:
            shelf(b,inset(p,.08),y,y+.49,7,True)
        shelf(b,p,h-.44,h,7,True)
        t=face(b,core,9)
        t.strip(.014,.977,h-2.82,h-.45,1.28,6)
        line_piers(t,15,h-2.81,h-.45,2.69,11,width=.16)
        t.strip(.011,.988,h-.64,h,3.02,7)
        t.piers([(.007,.049),(.929,.998)],3.51,h-.34,2.95,7)
    elif key=="w386087314":
        plaza507(b,p,h)
    elif key=="w510258506":
        rada(b,p,h)
    elif key=="w386087316":  # Royal Plaza
        f,y=stacked_shops(b,p,h-.69,189,capped=11,steel=True)
        f.strip(.019,.97,h-1.44,h-.71,.94,11)
        f.strip(.129,.293,h-2.03,h,1.96,5)
        f.strip(.117,.304,h-2.24,h-2.02,1.72,8)
        f.piers([(.054,.075),(.59,.611),(.914,.943)],0,y,1.59,1)
        f.strip(.027,.953,y+.11,y+.85,1.95,13)
    elif key=="w386096984":  # Star Plaza
        f,y=stacked_shops(b,p,h,180,capped=5)
        line_piers(f,9,0,h-.23,1.3,2,width=.42)
        for j in range(5):
            a=.014+j*.195
            f.strip(a,a+.187,h-.6,h,1.31 if j%2 else 1.69,5 if j%2 else 1)
        f.strip(.007,.981,y-.37,y+.21,1.94,5)
    elif key=="w386063821":  # Ocean Mall has a U-shaped footprint
        f,y=stacked_shops(b,p,h,285,depth=1.42)
        for t in fronts(b,inset(p,1.42),3.2):
            t.strip(.013,.982,h-.96,h-.42,1.27,5)
            t.strip(.01,.99,h-.42,h-.17,1.39,7)
            t.strip(.021,.975,y-.26,y+.11,1.13,7)
        f.piers([(.015,.041),(.955,.977)],0,h-.94,1.27,7)
    elif key=="w1290805226":  # iStrip
        f,y=stacked_shops(b,p,h,189,capped=2,depth=3.13)
        f.strip(.011,.989,y+.04,y+.32,3.04,7)
        f.strip(.011,.989,y-.11,y+.02,2.72,8)
        line_piers(f,9,y,h,2.85,7,width=.52)
        hedge(f,.085,.53,y+.31,16,2.54,.84)
        f.strip(.012,.988,6.18,6.56,3.05,7)
        f.curve(.713,.983,6.56,h-.27,.03,1.83,1.07,13,4)
        f.strip(.028,.984,h-.56,h-.21,2.96,7)
    elif key=="w386066329":  # Sky Plaza
        f,y=stacked_shops(b,p,h,9,depth=1.51)
        f.strip(.014,.988,y-.27,y+.32,1.41,5)
        line_piers(f,7,0,h-.29,.86,7,width=.35)
        f.strip(.369,.59,h-1.34,h,1.07,1)
    elif key=="w386087319":  # Plaza Costa del Este
        f,y=stacked_shops(b,p,h,189,capped=12,depth=3.17)
        f.strip(.026,.977,y-.19,y+.29,3.09,7)
        f.strip(.033,.948,y+.32,y+1.12,2.82,13)
        line_piers(f,11,0,h-.28,2.62,7,width=.29)
        f.strip(.035,.973,y+1.11,y+1.21,2.95,7)
        f.strip(.032,.981,h-.98,h-.69,2.99,5)
    elif key in {"w386065026","w1290805228"}:
        zen = key=="w386065026"
        shade(b,p,h,setback=2.07 if zen else 1.85,step=7.1 if zen else 4.8)
        f=face(b,inset(p,1.25),9 if zen else 189)
        f.strip(.014,.985,h-.71,h,1.17,12 if zen else 7)
        if zen:
            for t in [.11,.39,.79]:
                fan(f,t,.01,2.47,.88)
        else:
            f.strip(.14,.963,h-.762,h-.52,1.22,5)
            line_piers(f,8,.1,h-.67,.76,8,width=.15)
    elif key=="w386067569":  # Plaza Cristal
        shade(b,p,4.21,setback=2.85)
        f=face(b,inset(p,1.81),9)
        shelf(b,inset(p,.33,2.23),4.21,h,7)
        f.curve(.032,.56,3.82,5.77,.05,1.12,.58,1,12)
        f.strip(.564,.948,4.09,4.42,1.77,11)
        line_piers(f,6,0,4.07,1.2,7,width=.31)
    elif key=="w1279193670":  # Plaza Procentes
        shade(b,p,3.49,setback=1.44)
        shelf(b,inset(p,.59),3.49,h,7)
        f=face(b,inset(p,.97),199)
        f.strip(.021,.973,3.56,4.93,.69,3)
        f.strip(.019,.977,5.62,h,.88,5)
        f.piers([(.03,.087),(.892,.959)],0,h-.08,.82,1)
    elif key=="w1274439782":  # Balboa Centro
        shade(b,p,3.83,setback=2.47,step=7.8)
        shelf(b,inset(p,.49),3.82,h,7)
        f=face(b,inset(p,1.32),189)
        f.strip(.02,.914,3.11,3.69,1.19,5)
        f.strip(.014,.338,0,4.28,.71,7)
        f.strip(.371,.971,3.78,4.14,1.24,1)
    else:
        raise ValueError(("Unrecognised mall",b.ref,key))
