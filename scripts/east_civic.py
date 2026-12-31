"""Commercial landmarks, places of worship and works in the eastern window."""
# SPDX-License-Identifier: CC0-1.0
from block_towers import inset, shelf
from east_parts import face, fan, line_piers, section, shade
from facade_parts import fronts


def hospital(b,p,h):
    # Glazed corner meeting the long white slit-window elevation.
    b.palette[13]=0x729faa
    shade(b,p,3.83,setback=2.36)
    shell=inset(p,.93)
    b.perimeter(shell,3.83,h-.36,7)
    for t in fronts(b,shell,4):
        if t.aspect(99)>.7:
            t.strip(.04,.965,3.85,h-2.26,.18,7)
            for j in range(11):
                a=.035+j*.041
                t.strip(a,a+.015,4.15,h-2.78,.35,3)
                t.strip(a+.015,a+.023,4.15,h-2.78,.65,11)
            t.strip(.021,.964,h-2.3,h-.51,.44,3)
        else:
            t.glazing(.028,.964,3.84,h-1.31,5,max(3,round(t.length/2.24)),
                      hue=3,gap=.045,apron=.07)
            t.strip(.033,.98,h-1.42,h-.31,.36,11)
    t=face(b,shell,99)
    # The end next to the southern return is a single glazed corner.
    for panel,a,c in [(t,.488,.993),(face(b,shell,9),.01,.58)]:
        panel.strip(a,c,.28,h-1.49,.72,13)
        panel.glazing(a+.003,c-.003,.36,h-1.5,6,12,hue=3,gap=.027,depth=.76,apron=.026)
        line_piers(panel,12,.21,h-1.25,.85,2,a=a+.004,c=c-.004,width=.105)
        for i in range(5):
            panel.strip(a,c,3.32+i*2.96,3.46+i*2.96,.87,11)
        panel.strip(a,c,h-1.89,h-.27,.84,2)
    shelf(b,p,h-.38,h,7,True)


def design_center(b,p,h,key):
    # The cameras predate much of this block. Keep the four distinct tagged
    # heights, short connector and a restrained fenestration estimate.
    if key=="w1310967245":
        shelf(b,p,0,h,11)
        return
    y=3.46
    shade(b,p,y,setback=1.37)
    body=inset(p,.51)
    b.perimeter(body,y,h-.31,7)
    n=round(h/3.2)-1
    for f in fronts(b,body,3):
        if key=="w1310967247":
            for i in range(n):
                lo=y+(h-y-.32)*i/n
                f.strip(.045,.937,lo+.46,lo+1.9,.14,6)
        else:
            f.glazing(.035,.968,y,h-.36,n,max(1,round(f.length/2.37)),gap=.18)
            if f.length>9:
                f.piers([(.008,.039),(.643,.677)],y,h-.23,.43,2)
    shelf(b,p,h-.31,h,1,True)


def market(b,p,h,high):
    if not high:
        y=3.82
        shade(b,p,y,setback=3.9,step=8.1)
        shelf(b,inset(p,.91),y,h,7)
        f=face(b,inset(p,1.56),6)
        f.strip(.031,.969,3.44,3.95,1.47,7)
        f.strip(.061,.555,3.21,3.48,1.34,5)
        line_piers(f,9,0,3.47,.86,3,width=.47)
        return
    shade(b,p,3.41,setback=3.84)
    panel=inset(p,1.74)
    b.perimeter(panel,3.41,h-.38,7)
    f=face(b,panel,189)
    f.strip(.172,.636,1.62,h-.75,.63,3)
    f.strip(.154,.664,h-1.14,h-.37,1.14,6)
    line_piers(f,12,1.67,h-1.08,.72,11,a=.185,c=.625,width=.08)
    for i in range(5):
        f.strip(.171,.636,1.67+2.11*i,1.77+2.11*i,.75,11)
    f.strip(.621,.925,4.21,h-.31,1.64,7)
    f.strip(.59,.644,1.39,4.21,1.33,3)
    f.strip(.647,.852,1.28,4.21,.057,8)
    f.glazing(.65,.851,1.37,4.16,1,6,hue=3,gap=.13,depth=.14,apron=.013)
    f.strip(.652,.882,3.91,4.29,1.7,6)
    for i in range(8):
        f.strip(.661,.851,0,1.36-i*.166,.29+i*.19,11)
    for a in [.65,.861]:
        f.strip(a,a+.014,0,1.57,1.68,1)
        f.strip(a,a+.014,2.02,2.13,1.59,2)
        for i in range(5):
            shelf(b,section(f,a,a+.004,.19+.33*i,.27+.33*i),1.55,2.1,11)
    f.strip(.143,.648,h-1.49,h-.52,1.42,14)
    for j in range(5):
        f.strip(.153,.639,h-1.49+j*.19,h-1.41+j*.19,1.61,11)
    shelf(b,p,h-.37,h,7,True)


def distribution(b,p,h):
    # Two outer recessed shutters and an upper gallery behind broad fascias.
    shell=inset(p,3.66)
    b.perimeter(shell,0,h-.86,6)
    shelf(b,shell,h-.86,h-.69,1,True)
    f=face(b,shell,9)
    for a,c in [(.018,.186),(.815,.982)]:
        f.strip(a,c,.035,3.36,.19,8)
        for j in range(13):
            f.strip(a,c,.12+j*.22,.18+j*.22,.25,14)
        f.strip(a,c,3.41,4.52,1.16,8)
        line_piers(f,8,3.38,4.53,1.21,11,a=a+.007,c=c-.007,width=.095)
    f.glazing(.23,.77,0,4.69,2,7,hue=3,depth=.16,gap=.1,apron=.08)
    f.strip(.17,.83,2.11,2.34,2.98,7)
    f.strip(.55,.799,2.05,2.29,3.31,14)
    f.strip(.185,.804,2.84,2.94,2.87,11)
    line_piers(f,34,2.33,2.92,2.74,11,a=.19,c=.8,width=.07)
    for a,c in [(.019,.034),(.187,.221),(.498,.516),(.783,.813),(.975,.988)]:
        f.strip(a,c,0,4.78,2.93,7)
    for a,c,y,depth in [(.01,.19,.98,2.69),(.19,.28,.62,3.07),(.28,.73,0,3.58),
                        (.73,.815,.62,3.07),(.815,.99,.98,2.69)]:
        f.strip(a,c,h-1.72,h-y,depth,7)


def loading(b,p,h):
    shell=inset(p,.86)
    y=3.34
    shade(b,p,y,setback=3.11,step=9.02)
    b.perimeter(shell,y,h-.33,1)
    f=face(b,shell,99)
    bays=3
    for i in range(bays):
        a=.046+i*.913/bays
        c=a+.764/bays
        f.strip(a,c,.065,2.98,.18,8)
        f.strip(a,c,2.56,2.99,.24,6)
        for j in range(4):
            f.strip(a+.006,c-.006,.44+j*.53,.5+j*.53,.22,11)
        f.strip(a-.013,c+.015,0,.28,.74,11)
        f.strip(a-.018,a,.24,3.27,.47,7)
    f.strip(.016,.978,3.32,h-.4,.58,7)
    f.piers([(.008,.11),(.668,.702)],0,h-.1,.82,5)
    shelf(b,p,h-.34,h,1,True)


def churches(b,p,h,key):
    if key=="w1312076547":
        # The low, separate return of San Lucas sits at street level.
        shade(b,p,h,setback=1.26,step=4.1)
        return
    if key=="r17987265":
        b.palette[1]=0xb75e43
        wall=inset(p,1.37)
        b.perimeter(wall,0,h-2.72,5)
        b.pitch(wall,"hipped",h-2.72,h-1.91)
        f=face(b,wall,245)
        f.piers([(.057,.11),(.277,.325)],0,h-2.47,1.06,5)
        f.glazing(.337,.701,.06,h-2.81,1,5,hue=8,apron=.09)
        f.strip(.29,.719,3.46,3.73,1.27,7)
        # Leave real sky in the belfry. Its cap holds the tagged two-level
        # envelope and the lower roof line is an estimated split.
        for a,c in [(.703,.747),(.862,.896),(.923,.974)]:
            shelf(b,section(f,a,c,.42,1.23),0,h-.21,5)
        shelf(b,section(f,.685,.992,.28,1.32),h-.22,h,5,True)
        for y in [3.31,4.57]:
            shelf(b,section(f,.744,.866,.52,1.19),y,y+.14,5,True)
    elif key=="w386033929":
        shell=inset(p,1.65)
        b.perimeter(shell,0,h-1.51,7)
        b.palette[1]=0xa55643
        b.pitch(shell,"gabled",h-1.51,h)
        f=face(b,shell,212)
        f.strip(.31,.69,0,5,.32,8)
        f.piers([(.066,.146),(.252,.314),(.687,.749),(.854,.934)],0,h-1.29,1.06,5)
        # Two continuous inclined beams meet over the sheltered entrance.
        def point(t,d,hgt):
            return (*f.point(t,d),hgt)
        b.face(7,[point(.183,1.39,5.4),point(.5,1.39,7.7),point(.817,1.39,5.4)])
        for left in [.183,.817]:
            side=1 if left<.5 else -1
            for d,normal in [(.97,side),(1.58,-side)]:
                face_points=[point(left,d,5.4),point(.5,d,7.69),
                             point(.5,d,8.05),point(left,d,5.77)]
                b.face(5,face_points[::normal])
            for edge,peak,normal in [(5.4,7.69,-side),(5.77,8.05,side)]:
                slope=[point(left,.97,edge),point(.5,.97,peak),
                       point(.5,1.58,peak),point(left,1.58,edge)]
                b.face(5,slope[::normal])
            end=[point(left,.97,5.4),point(left,.97,5.77),
                 point(left,1.58,5.77),point(left,1.58,5.4)]
            b.face(5,end[::side])
        f.strip(.16,.84,5.03,5.45,1.58,7)
        for a in [.319,.467,.517,.665]:
            f.strip(a,a+.015,0,5.04,.6,5)
        f.strip(.306,.692,3.89,4.14,.66,5)
        for a,c in [(.008,.242),(.756,.992)]:
            f.strip(a,c,0,.69,1.56,5)
            f.strip(a,c,1.29,1.51,1.56,5)
            line_piers(f,8,.69,1.29,1.45,2,a=a+.012,c=c-.012,width=.11)
        for side in fronts(b,shell,15):
            side.glazing(.047,.94,2.42,7.61,1,12,gap=.36,hue=3)
    elif key=="w1274439777":
        shell=inset(p,1.78)
        b.palette[1]=0xb36e48
        b.perimeter(shell,0,h-1.15,7)
        b.pitch(shell,"hipped",h-1.15,h)
        f=face(b,shell,10)
        f.glazing(.047,.952,.36,h-1.25,2,12,gap=.23)
        f.strip(.016,.981,2.55,2.81,.42,7)
        f.strip(.019,.988,0,.71,1.63,5)
        # Freestanding ochre boundary piers with fine black uprights.
        for j in range(9):
            a=.026+j*.116
            shelf(b,section(f,a,a+.014,1.29,1.69),.7,2.13,5)
        for j in range(60):
            a=.036+j*.01536
            f.pane(a,a+.002,.68,1.9,1.47,8)
        for a in [.18,.674,.883]:
            fan(f,a,.33,3.81,1.2)
    else:
        raise ValueError(key)


def build_public(b,p,h,base,key):
    assert not base
    if key=="w1274439767":
        hospital(b,p,h)
    elif b.ref=="w1249260259":
        design_center(b,p,h,key)
    elif key in {"w1290805224","w386232659"}:
        market(b,p,h,key=="w1290805224")
    elif key=="w386044745":
        distribution(b,p,h)
    elif key=="w385911981":
        loading(b,p,h)
    elif b.ref in {"r17987265","w386033929","w1274439777"}:
        churches(b,p,h,key)
    elif key=="w386061556":
        shade(b,p,2.79,setback=1.18,step=3.38)
        body=inset(p,.56)
        b.perimeter(body,2.79,h-.55,6)
        f=face(b,body,190)
        f.strip(.014,.986,2.79,3.35,.49,7)
        f.glazing(.046,.946,3.37,h-.61,1,3,hue=3)
        f.strip(.019,.985,3.29,3.98,.47,13)
        shelf(b,p,h-.55,h,7,True)
    elif b.ref=="w386249191":
        if key!=b.ref:
            shelf(b,p,0,h,11)
        else:
            shade(b,p,3.84,setback=2.4)
            shelf(b,inset(p,.63),3.84,h,7)
            f=face(b,inset(p,.96),279)
            f.strip(.013,.971,3.16,3.63,.93,8)
            for i in range(16):
                x=.026+i*.059
                f.strip(x,x+.005,3.92,h,.41,1)
    elif key=="w1579979363":
        # The pinned building is tagged as construction. Preserve the context
        # peak in a narrow core and fenced works rather than invent a tower.
        apron=inset(p,.83)
        shelf(b,apron,0,.17,1)
        core=inset(p,10.85)
        shelf(b,core,.16,h,11)
        b.roof(core,.16,4,down=True)
        for t in fronts(b,apron):
            t.strip(.024,.983,.16,2.42,.14,6)
            line_piers(t,max(2,round(t.length/4.1)),.07,2.66,.27,11,width=.08)
    else:
        raise ValueError(("unidentified civic site",key))
