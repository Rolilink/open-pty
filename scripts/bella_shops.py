"""Shopping streets in Bella Vista, traced on the pinned mapped lots."""
# SPDX-License-Identifier: CC0-1.0
from math import sin,cos,pi
from block_towers import inset, shelf, street_piers
from east_parts import face, hedge, line_piers, section, shade
from facade_parts import fronts
from bella_studies import vault, railing


def markets(b,p,h,xtra):
    deck=2.77 if xtra else 3.46
    shade(b,p,deck,setback=5.61,step=7.31)
    body=inset(p,2.84)
    b.perimeter(body,deck,h-.37,7)
    t=face(b,body,234)
    if xtra:
        b.palette[14]=0x474d52
        b.palette[13]=0x619e43
        t.strip(.011,.987,deck-.21,h-.33,.46,13)
        t.strip(.015,.988,deck-.32,deck-.12,.68,11)
        # Distinct dark corner portal at the north end. No chain graphics.
        for a,c in [(.012,.267),(.536,.737)]:
            t.strip(a,c,deck-.33,h-.057,1.51,14)
            t.strip(a-.003,c+.005,h-.174,h,1.73,14)
            t.piers([(a,a+.014),(c-.022,c)],0,deck,1.56,14)
            line_piers(t,15,deck+.02,h-.2,1.54,6,width=.043,a=a+.006,c=c-.006)
        t.glazing(.552,.719,deck-.17,h-.61,1,6,depth=1.57,hue=3,gap=.13)
        t.strip(.476,.814,deck-.317,deck-.145,2.643,11)
        t.glazing(.77,.979,deck+.011,h-.655,2,5,depth=.551,hue=3,gap=.081)
        t.strip(.28,.455,deck-.12,deck+.67,.68,7)
    else:
        # The cross braces run behind the red anchor panels.
        b.palette[14]=0x782d29
        t.strip(.023,.992,deck-.1,h-.34,.68,8)
        t.strip(.007,.986,h-.51,h-.279,1.34,11)
        t.strip(.008,.983,deck-.27,deck-.079,1.35,11)
        for j in range(38):
            a=.016+j*.025
            c=a+.023
            u,v=(a,c)if j%2 else(c,a)
            x,z=t.point(u,1.17)
            y,w=t.point(v,1.17)
            pts=[(x,z,deck-.1),(x,z,deck+.18),(y,w,h-.38),(y,w,h-.63)]
            b.face(11,pts if j%2 else pts[::-1])
        for a,c in [(.009,.274),(.643,.883)]:
            t.strip(a,c,deck-.38,h,1.67,5)
            t.piers([(a,a+.022),(c-.023,c)],0,deck,1.82,14)
        t.strip(.919,.989,.03,h-.24,1.21,5)
        for a in [.283,.607,.892]:
            shelf(b,section(t,a,a+.009,.02,1.07),0,h-.32,2)
    for f in fronts(b,body,13):
        if f.aspect(234)<.6:
            f.strip(.056,.944,h-.93,h-.55,.31,2)
            f.strip(.091,.213,deck,deck+.67,.23,6)
    shelf(b,inset(p,.74),h-.387,h-.16,11,True)
    shelf(b,inset(p,.91),h-.17,h,1)


def espana(b,p,h,broad):
    # Hotel El Panamá's long lower shopping wing and the independent row
    # near it use different overhangs and parapet rhythms.
    core=inset(p,2.6 if broad else 1.95)
    b.perimeter(core,0,h-.35,7)
    depth=2.31 if broad else 1.63
    for f in fronts(b,core,5.71):
        n=max(2,round(f.length/5.4))
        f.strip(.003,.997,0,2.84,.11,8)
        # Several metres of drop across this lot. Carry each recessed
        # opening to the local foundation, not a single flat sill.
        for j in range(n*2):
            a=.013+.974*j/(2*n)
            f.pane(a,a+.912/(2*n),0,2.754,.181,3)
            f.strip(a,a+.041/(2*n),0,2.723,.232,6)
        if f.aspect(56)<.43 and (broad or f.aspect(146)<.8):
            f.strip(.014,.986,2.81,3.32,.71,11)
            f.glazing(.025,.974,3.6,5.3,1,n,hue=6,gap=.38)
            continue
        f.strip(.004,.995,2.84,3.21,depth,7)
        f.strip(.007,.993,3.16,h-.34,depth-.51,7)
        for j in range(n):
            a=.071/n+j*(1-.142/n)/n
            c=.071/n+(j+1)*(1-.142/n)/n
            f.strip(a+.017/n,c-.024/n,3.42,5.16,depth-.28,(5,12,7,11,5)[(j//4)%5])
            if not broad and j%4==0:
                f.glazing(a+.11/n,c-.16/n,3.87,4.97,1,2,depth=depth-.18,hue=3)
            vault(f,a+.049/n,c-.049/n,2.828,1.684,2.99,depth-.062,.22)
            f.strip(a-.044/n,a+.044/n,0,2.25,depth-.102,7)
            f.strip(a-.063/n,a+.063/n,1.87,2.027,depth,2)
            f.strip(a-.054/n,a+.054/n,0,.17,depth,12)
        f.strip(.023,.973,h-.51,h-.32,depth,2)
    shelf(b,inset(p,.24),h-.37,h,7,True)


def rey(b,p,h):
    shade(b,p,2.43,setback=2.68,step=6.13)
    core=inset(p,.872)
    b.perimeter(core,2.31,h-.24,7)
    for f in fronts(b,core,8.1):
        rear=f.aspect(257)>.65
        if rear:
            f.strip(.01,.993,2.53,h-.54,.26,6)
            for j in range(12):
                y=2.64+j*.248
                f.strip(.024,.976,y,y+.177,.423,11)
        else:
            f.strip(.011,.989,2.42,h-.39,.22,11)
            n=max(2,round(f.length/4.36))
            f.glazing(.008,.989,1.32,4.64,1,n,hue=3,depth=.286,gap=.043,apron=.32)
            f.strip(.012,.991,4.128,4.534,.758,7)
            f.strip(.009,.986,4.052,4.179,.835,11)
            f.strip(.018,.979,3.591,4.051,.332,6)
            f.strip(.012,.981,3.488,3.637,.577,7)
            line_piers(f,n,2.37,4.27,.424,6,width=.09)
            if f.aspect(166)>.93:
                f.strip(.12,.47,2.57,h-.32,.451,7)
                f.strip(.17,.396,4.9,5.191,.611,5)
        f.strip(.015,.985,h-.83,h-.61,.467,7)
    shelf(b,p,h-.258,h,2,True)


def park_plaza(b,p,h):
    shade(b,p,2.31,setback=4.1,step=7.91)
    core=inset(p,3.89)
    b.perimeter(core,2.29,h-.74,3)
    for t in fronts(b,core,4):
        n=max(2,round(t.length/2.81))
        t.glazing(.021,.977,2.361,h-.81,1,n,hue=6,depth=.084,gap=.069,apron=.02)
        line_piers(t,n,.047,h-.78,.22,11,width=.129)
        t.strip(.01,.99,2.4,2.617,.32,11)
        if t.aspect(166)>.83 or t.aspect(76)>.83:
            t.strip(.018,.182,0,h-.81,.44,7)
    shelf(b,inset(p,.045),h-.789,h-.235,6,True)
    shelf(b,p,h-.32,h,5)


def transistmica(b,p,h,key):
    """Two heights at the long showroom. Retain the shallow service bays."""
    ford=b.ref=="w73332673"
    upper=key!=b.ref
    body=inset(p,1.356 if not upper else 2.12)
    b.perimeter(body,0,h-(.134 if ford else .719),7)
    for f in fronts(b,body,4.68):
        n=max(2,round(f.length/2.88))
        if ford and not upper:
            f.glazing(.016,.986,.147,2.62,1,n,hue=3,apron=.063,gap=.093)
            f.strip(.036,.962,2.35,2.68,1.134,6)
            f.strip(.047,.94,2.59,2.82,1.23,5)
            if f.length>16.42:
                line_piers(f,n//2,.02,2.591,.292,11,width=.151)
        elif upper:
            # Projecting showroom portal on the short end facing the bend.
            f.strip(.017,.986,0,4.62,.18,8)
            for j in range(n):
                f.pane(.03+.938*j/n,.03+.938*(j+.92)/n,0,4.48,.202,3)
            line_piers(f,n,.11,4.62,.352,6,width=.112)
            end=f.aspect(239)>.6
            d=2.04 if end else 1.26
            f.strip(.009,.99,4.31,h-.125,d,7)
            f.strip(.151,.685,5.21,5.42,d+.061,6)
            f.strip(.193,.809,4.06,4.373,d-.155,11)
            f.strip(.211,.79,3.91,4.121,d-.392,6)
            for a,c in ([(.009,.184),(.819,.99)] if end else [(.009,.051),(.953,.991)]):
                f.strip(a,c,0,4.36,d,7)
        else:
            # Maheli's raised rectangular fins, fly beam and dark lower screen.
            f.strip(.015,.981,0,2.47,.12,8)
            f.glazing(.028,.964,.407,2.2,1,n,hue=3,depth=.19,gap=.056,apron=.037)
            f.strip(.01,.987,1.865,2.152,1.063,7)
            f.strip(.02,.988,2.144,2.44,.263,14)
            line_piers(f,max(2,round(f.length/5.97)),1.817,h,1.326,7,width=.59)
            if f.aspect(233)>.8:
                line_piers(f,17,.11,2.18,.834,6,width=.094,a=.607,c=.916)
                for i in range(4):
                    a=.082+i*.146
                    hedge(f,a,a+.121,0,3,1.18,.71)
    if ford:
        shelf(b,inset(p,.28),h-.143,h,11,True)
    else:
        shelf(b,inset(p,.73),2.439,2.634,11,True)


def shopfronts(b,p,h,normal,style):
    """Individual front and corner treatments behind a shared recessed shop fitout."""
    depth={"grille":2.82,"canopy":3.45,"cream":2.44,
           "beam":2.39,"court":2.514,"tile":2.07}.get(style,1.967)
    low=h<4
    body=inset(p,depth)
    cap=h-(1.21 if style=="finial" else .338)
    b.perimeter(body,0,cap+.014,7)
    y=2.29 if low else 2.83
    for f in fronts(b,body,3.24):
        n=max(2,round(f.length/2.75))
        corner=f.aspect(normal+90)>.73
        front=f.aspect(normal)>.596
        if not front and not (corner and style in ("cream","grille","tile","portal","doral","louver")):
            f.glazing(.02,.979,.31,y-.08,1,n,hue=6,gap=.29,apron=.189)
            f.strip(.03,.97,y-.18,y+.094,.626,11)
            if not low:
                f.glazing(.037,.961,y+.63,cap-.37,1,n,hue=3,gap=.32,apron=.25)
                f.strip(.056,.937,cap-.68,cap-.43,.502,2)
            continue
        # Mullions are set back from the terrace leading edge. Upper tenants
        # have independent projections. No photos, trademarks or text baked in.
        f.strip(.007,.989,0,y,.128,8)
        f.glazing(.018,.972,.102,y-.01,1,n,hue=3,depth=.167,apron=.032,gap=.051)
        line_piers(f,n,.08,y-.015,.24,11,width=.076)
        f.strip(.014,.99,y-.16,y+.08,.64,6)
        if not low:
            f.strip(.009,.992,y+.05,cap,.097,7)
            f.glazing(.023,.975,y+.41,cap-.25,1,n,hue=3,depth=.15,gap=.059,apron=.127)
        if style=="canopy":
            # Slim black outer plate, copper soffit bands and a dark upper panel.
            f.strip(.008,.993,4.649,5.03,3.151,6)
            for i in range(6):
                shelf(b,section(f,.014,.979,.31+i*.451,.62+i*.451),4.54,4.668,12)
            f.strip(.016,.98,4.978,cap,2.571,14)
            f.strip(.015,.984,2.74,3.68,.524,11)
            line_piers(f,4,0,4.65,2.954,6,width=.25)
        elif style=="split":
            f.strip(.013,.531,2.663,3.463,1.751,7)
            f.piers([(.014,.055),(.453,.495)],0,3.132,1.72,7)
            f.strip(.052,.462,2.481,2.69,1.498,6)
            f.strip(.021,.493,4.167,5.647,.668,7)
            f.strip(.156,.364,4.28,4.963,.732,5)
            f.strip(.534,.987,1.461,5.917,.883,3)
            line_piers(f,4,.121,6.09,1.037,11,a=.557,c=.951,width=.139)
            f.strip(.489,.573,.042,6.143,1.767,7)
            f.strip(.545,.983,2.633,2.769,1.328,6)
        elif style=="low":
            for i,col in enumerate([5,11,7]):
                a=.019+i*.319
                f.strip(a,a+.31,1.83,2.76,1.433,col)
                f.strip(a,a+.31,1.74,1.932,1.89,11)
                f.strip(a,a+.025,.042,1.881,1.427,2)
                f.strip(a+.036,a+.269,.52,1.451,.454,3)
        elif style=="finial":
            f.strip(.009,.988,2.744,3.157,1.843,7)
            f.strip(.06,.951,3.16,5.423,1.314,6)
            for i in range(3):
                a=.083+i*.292
                f.strip(a,a+.243,3.437,5.284,1.477,5 if i==1 else 14)
            f.piers([(.009,.106),(.896,.992)],0,5.441,1.822,7)
            for a in [.012,.885]:
                f.strip(a-.003,a+.103,5.404,5.597,1.925,7)
                f.strip(a+.018,a+.083,5.592,5.738,1.844,7)
                # Four-sided pointed cap, separate from the facade panel.
                tip=(*f.point(a+.05,1.56),h)
                ring=[(*f.point(t,d),5.722) for t,d in
                      ((a+.006,1.12),(a+.093,1.12),(a+.093,1.916),(a+.006,1.916))]
                for u,v in zip(ring,ring[1:]+ring[:1]):
                    b.face(7,[u,tip,v])
        elif style=="portal":
            f.strip(.005,.994,y-.151,y+.439,1.524,7)
            f.strip(.039,.984,cap-.921,cap,1.64,11)
            f.strip(.024,.174,.038,h,1.757,5)
            f.strip(.05,.14,3.63,h-.26,1.804,7)
            f.piers([(.284,.321),(.745,.783)],0,2.72,1.21,7)
        elif style=="beam":
            f.strip(.013,.991,2.55,2.794,2.21,7)
            f.strip(.021,.984,2.79,5.91,1.89,6)
            for a,c,col in [(.042,.315,13),(.329,.69,11),(.705,.953,14)]:
                f.strip(a,c,3.117,5.526,1.95,col)
            f.strip(.021,.296,3.03,h,2.182,7)
            f.strip(.044,.277,3.32,5.97,2.249,3)
            line_piers(f,max(2,n//3),.013,2.612,1.46,11,width=.289)
        elif style=="court":
            f.strip(.005,.991,4.78,5.83,1.914,12)
            f.strip(.018,.979,5.69,6.23,2.23,1)
            f.strip(.136,.943,2.862,3.347,2.329,2)
            for j in range(5):
                a=.16+.155*j
                vault(f,a,a+.148,3.036,2.283,3.351,2.457,.188,12)
            f.piers([(.019,.061),(.903,.956)],0,5.61,2.21,12)
            hedge(f,.28,.765,0,6,2.09,.88)
        elif style=="doral":
            f.strip(.007,.991,2.374,2.608,1.781,5)
            f.strip(.044,.923,2.531,2.852,1.663,5)
            f.strip(.017,.972,2.85,3.62,.45,1)
            f.strip(.011,.981,5.47,6.18,.511,12)
            f.strip(.06,.97,4.52,4.624,.256,11)
            line_piers(f,n,3.51,5.59,.386,2,width=.176)
            if front:
                f.strip(.49,.983,.75,5.39,.524,7)
                f.strip(.507,.957,.081,3.02,.671,3)
        elif style=="cream":
            f.curve(.009,.991,3.01,5.97,.095,.947,1.27,7,13)
            f.curve(.014,.985,2.79,3.047,.09,.987,1.257,2,13)
            f.curve(.009,.991,5.64,5.842,.079,1.021,1.25,7,13)
            f.curve(.009,.991,4.27,4.873,.112,1.014,1.272,3,13)
            f.curve(.009,.991,4.19,4.304,.148,1.047,1.281,2,13)
            line_piers(f,max(2,n//3),.042,2.915,.988,12,width=.419)
            f.strip(.024,.265,3.18,5.451,2.012,7)
            f.strip(.061,.197,4.381,4.713,2.121,5)
        elif style=="grille":
            f.strip(.011,.991,2.671,3.641,.724,6)
            f.strip(.002,.996,5.471,6.19,2.617,7)
            f.strip(.011,.979,5.37,5.51,2.598,11)
            line_piers(f,n,.058,5.459,.276,6,width=.163)
            a,c=(.681,.967) if front else (.02,.369)
            f.strip(a,c,.22,5.481,1.893,6)
            line_piers(f,11,.376,5.602,2.205,5,a=a,c=c,width=.173)
            f.strip(.025,.969,.04,.173,2.36,11)
        elif style=="tile":
            f.strip(.004,.996,2.518,3.811,1.89,12)
            f.strip(.008,.994,5.082,5.992,1.961,7)
            f.strip(.032,.975,5.913,6.193,2.02,2)
            line_piers(f,n,3.49,5.34,1.19,12,width=.177)
            f.strip(.03,.978,.07,.56,.862,7)
            f.piers([(.016,.056),(.933,.978)],0,5.661,1.631,1)
        elif style=="timber":
            f.gallery(.022,.97,2.97,5.772,1,1.65,sill=6,rail=12)
            railing(f,.024,.97,3.313,1.689,15)
            f.strip(.026,.968,3.769,3.971,1.773,5)
            f.strip(.457,.503,.03,h,1.81,5)
            f.strip(.018,.984,5.54,5.92,1.841,6)
            f.strip(.021,.986,2.356,2.794,1.37,12)
        elif style=="office":
            f.strip(.019,.992,1.371,2.89,.988,7)
            f.strip(.112,.605,1.946,2.222,1.104,5)
            f.strip(.005,.983,1.204,1.41,1.512,11)
            f.strip(.043,.125,.08,h,1.58,7)
            f.strip(.061,.084,1.548,2.921,1.645,5)
        elif style=="louver":
            f.strip(.017,.992,2.528,2.933,1.437,12)
            f.strip(.015,.984,5.381,5.961,1.86,7)
            for j in range(4):
                a=.038+.231*j
                f.strip(a,a+.093,3.042,5.133,.324,6)
                for i in range(6):
                    v=3.22+i*.312
                    f.strip(a+.006,a+.089,v,v+.094,.473,11)
                x,z=f.point(a+.044,1.069)
                b.face(7,[(*f.point(a-.017,1.069),5.86),(x,z,h),(*f.point(a+.105,1.069),5.86)])
        elif style in ("trees","garage","yard"):
            f.strip(.024,.969,y-.23,y+.184,1.759,6 if style!="yard" else 5)
            f.piers([(.12,.147),(.721,.747)],0,y-.191,1.68,11)
            if style=="trees":
                hedge(f,.215,.653,0,5,1.53,1.11)
                f.strip(.036,.991,4.61,5.8,1.36,1)
            elif style=="garage":
                f.strip(.093,.876,2.93,3.364,1.053,5)
                f.strip(.011,.991,4.951,5.31,.946,2)
            else:
                f.strip(.331,.659,.118,2.104,.494,6)
                for j in range(6):
                    f.strip(.338,.65,.32+j*.239,.397+j*.239,.551,11)
        else:
            raise ValueError(style)
    shelf(b,inset(p,.082),cap,h-(.941 if style=="finial" else 0),6 if style in ("canopy","timber","yard") else 2,True)


def veraneras(b,p,h):
    # The U plan has two exceptionally shallow wings. Keep the yard open.
    body=inset(p,.841)
    b.perimeter(body,0,h-.54,8)
    for f in fronts(b,body,4):
        n=max(2,round(f.length/4.491))
        f.strip(.017,.991,1.932,2.59,.797,6)
        f.glazing(.009,.975,.081,2.39,1,n,hue=3,gap=.168,apron=.046)
        line_piers(f,n,0,2.37,.646,2,width=.195)
        if f.length>12:
            f.strip(.039,.276,1.96,2.17,.749,5)
    shelf(b,p,h-.817,h,6,True)
