"""Street evidence for Las Gemelas 1 and Costa Sur, Santa Ana.

All distances are local to the project's clipped OSM walls. Positive depth
goes into a footprint. The OSM roof parts and adjusted street grade stay put.
See evidence/streets/santaanaeste.json and STREETS.md.
"""
# SPDX-License-Identifier: CC0-1.0
GEMELAS = 'w1050667713'
COSTA = 'w385158350'

# StreetBuilder palette roles, followed by the two local finishes.
AUTO,ROOF,FACE,EDGE,DARK,PANE,SMOKE,METAL,STONE,ACCENT,STEP,PLASTER,LOW = range(13)
SCREEN,DOOR = 13,14


def finishes(m):
    if m.ref==GEMELAS:
        m.palette = [0xe1ccaa,0xbeb7a7,0xdfc89e,0xede0bb,0x4e504d,0x303e41,0x303a3c,
                     0x716d60,0xbba58b,0x857961,0xb0a89c,0xe1d8c7,0xb1aba3,
                     0xe3cfac,0x638078]
    elif m.ref==COSTA:
        m.palette = [0xbfbdb7,0xb3b2ae,0xb7b6b4,0xe2e0d8,0x493b40,0x53626a,0x354452,
                     0xcacac5,0x777574,0xd74132,0xaa9e90,0xd24436,0xaaa9a1,
                     0x782f30,0xe6ae4e]


def shop(row,left,right,d,dy,gemelas):
    n = max(2,round((right-left)/(5.62 if gemelas else 4.38)))
    width = (right-left)/n
    for j in range(n):
        a,b = left+j*width,left+(j+1)*width
        grade = max(row.datum(a+.26),row.datum(b-.26))
        bottom = max(.13,grade+.026)
        h = dy-.57
        # The concrete columns rise in front of the shutters, leaving a
        # shaded walk. No fixture occupies the adjacent market shelter.
        row.sill(a+.04,a+.42,.013,dy-.34,.067,.64,PLASTER if gemelas else FACE)
        row.sill(a+.023,a+.45,.011,max(.39,bottom+.29),.045,.66,STONE)
        if j%4==1 and gemelas:
            for t in (.08,.48,.96):
                x=a+width*t
                row.sill(x-.051,x+.051,bottom,h,d-.19,d-.014,METAL)
            row.sill(a+.1,b-.09,h-.59,h-.505,d-.21,d-.019,METAL)
        else:
            shade = (STONE if j%2 else SCREEN) if gemelas else (DOOR if j%3 or row.v>.88 else EDGE)
            row.sill(a+.27,b-.1,bottom,h,d-.32,d-.019,shade)
            for k in range(1,8):
                y = bottom+(h-bottom)*k/8
                row.quad(a+.3,b-.16,y,y+.037,d-.349,METAL if not gemelas else DARK)
        row.sill(a+.086,b-.044,h+.018,dy-.17,.043,d,EDGE if gemelas else ACCENT)
    row.sill(left,right,dy-.159,dy-.013,.027,d-.029,PLASTER if gemelas else DARK)


def podium(row,left,right,d,dy,top):
    shop(row,left,right,d,dy,True)
    n = max(2,round((right-left)/6.04))
    width = (right-left)/n
    for j in range(n):
        a,b = left+width*j,left+width*(j+1)
        row.sill(a+.012,b-.012,dy,dy+.53,.059,d-.023,PLASTER)
        row.sill(a+.012,b-.012,top-.54,top,.034,d-.018,EDGE)
        row.sill(a+.03,a+.42,dy+.52,top-.51,.074,d-.012,PLASTER)
        if j%4!=3:
            # Recessed ventilation screens run through multiple bays.
            for k in range(6):
                y = dy+.521+.385*k
                row.sill(a+.41,b-.037,y,y+.154,.27,.51,SCREEN)
            for k in range(13):
                t = a+.54+(width-.68)*k/12
                row.sill(t-.092,t+.092,dy+.535,top-.527,.254,.49,PLASTER)
        else:
            row.sill(a+.41,b-.04,dy+.53,top-.53,.16,d-.049,PLASTER)
            row.sill(a+.83,b-.61,dy+1.01,dy+2.22,.145,.18,DOOR)


def gem_gallery(row,left,right,d,lo,hi,n):
    # The public face is a continuous run of terraces with deep shadow,
    # narrow cross walls and brighter projecting edges. Dividers and metal
    # closures are staggered independently of the horizontal slabs.
    count = 12
    step = (right-left)/count
    row.sill(left,right,lo+.009,lo+.43,.021,d,EDGE)
    row.sill(left,right,hi-.212,hi-.016,.058,d-.03,FACE)
    row.sill(left,right,lo+.42,lo+.82,.079,.38,FACE)
    for j in range(count):
        a,b = left+j*step,left+(j+1)*step
        row.sill(a+.03,a+.217,lo+.412,hi-.208,.14 if j%2 else .028,d-.012,FACE)
        row.sill(a+.2,b-.045,lo+1.16,lo+1.24,.078,.207,METAL)
        for k in range(4):
            t=a+.39+k*(step-.6)/3
            row.quad(t-.034,t+.034,lo+.812,lo+1.19,.137,METAL)
        for t in (a+.31,a+step*.49,b-.13):
            row.sill(t-.053,t+.053,lo+.24,hi-.142,d-.17,d+.013,METAL)
        panel = a+.24 if j%2 else b-1.22
        row.sill(panel,panel+.94,lo+.27,hi-.19,d-.35,d-.02,PLASTER)
        if (j+2*n)%7 in (1,3):
            row.sill(panel+.04,panel+.89,lo+1.15,lo+1.82,d-.69,d-.23,STONE)
            for k in range(3):
                y=lo+1.27+k*.164
                row.quad(panel+.14,panel+.79,y,y+.083,d-.71,DARK)
        if j%3==0:
            row.sill(a+.28,b-.07,hi-.69,hi-.52,.53,d-.2,STONE)


def gem_side(row,left,right,d,lo,hi,n):
    # Solid blade at each end, with the floor edge returning around a
    # narrow dark opening. The rear service core is its own OSM step.
    short = row.length<10
    if short:
        x=left+(right-left)*.47
        if abs(lo-row.base)<.001:
            row.sill(left,x,row.base,row.h,.024,d-.03,FACE)
        row.sill(x,right,lo+.01,lo+.39,.023,d-.04,EDGE)
        row.sill(x,right,hi-.27,hi-.01,.11,d-.08,STONE)
        row.sill(x+.08,right-.02,lo+1.08,lo+1.19,.08,.27,METAL)
        row.sill(right-.64,right-.08,lo+.12,hi-.16,.11,d-.09,FACE)
        return
    core = row.length<15
    count = 4 if core else 5
    width = (right-left)/count
    row.sill(left,right,lo+.01,lo+(.72 if core else 1.17),.062,d-.01,FACE)
    row.sill(left,right,hi-.42,hi-.013,.047,d-.014,EDGE)
    for j in range(count):
        x=left+width*j
        row.sill(x+.04,x+(.49 if core else .24),lo+.68,hi-.31,.097,d-.023,FACE)
        row.quad(x+.56,x+width-.04,lo+2.21,lo+2.28,d-.068,METAL)
        if core:
            for k in range(3):
                y=lo+1.12+k*.34
                row.sill(x+.54,x+width-.04,y,y+.137,.181,.414,STONE)


def gemelas(row,left,right,d,dy,top,first,levels):
    if top<7:
        podium(row,left,right,d,dy,top)
        return
    for j in range(levels):
        lo = row.base+dy*j
        if row.length>53:
            gem_gallery(row,left,right,d,lo,lo+dy,j+first)
        else:
            gem_side(row,left,right,d,lo,lo+dy,j+first)


def costa(row,left,right,d,dy,top,levels):
    shop(row,left,right,d,dy,False)
    # The highway side has red blade walls and gray spandrels. Behind it,
    # open galleries cross the opposite elevation. The short corner has
    # finer uprights and a pale overhanging lintel above two colored shutters.
    street = row.u>.9
    back = row.u<-.9
    east = row.v>.88
    high = top>13
    n = (9 if high else 5) if street else ((5 if high else 3) if back else 3)
    step = (right-left)/n
    if not (street or back or east):
        row.sill(left,right,dy-.027,top-.033,.029,d-.028,ACCENT)
        for j in range(1,levels):
            y=dy*j
            row.sill(left+.35,left+2.19,y+.94,y+2.42,.004,.047,SMOKE)
        return
    for j in range(1,levels):
        lo,hi = dy*j,dy*(j+1)
        push = .76 if street else .46
        if back:
            row.sill(left,right,lo-.03,lo+1.16,.149,d-.02,FACE)
            row.sill(left,right,hi-.41,hi-.015,.121,d-.034,EDGE)
            row.sill(left,right,lo+1.16,lo+1.23,.093,.26,EDGE)
        else:
            row.sill(left,right,lo-.027,lo+1.016,push,d-.01,FACE)
            row.sill(left,right,hi-.684,hi-.009,push,d-.012,FACE)
            row.sill(left,right,lo+.976,lo+1.09,push-.093,d-.014,STONE)
            row.sill(left,right,hi-.77,hi-.646,push-.14,d-.043,DARK)
        for i in range(n):
            x = left+i*step
            if back:
                row.sill(x+.12,x+.34,lo+.26,hi-.29,.219,d-.028,STONE)
                row.sill(x+.56,x+step-.32,hi-.84,hi-.63,d-.44,d-.13,METAL)
                continue
            # A separate glazing plane behind the piers. Thin metal sections
            # at the rail and window heads are visible in the eastern view.
            row.quad(x+.14,x+step-.11,lo+1.047,hi-.71,push+.29,
                     PANE if (i+j)%4 else SMOKE)
            for k in range(1,4):
                a = x+k*step/4
                row.sill(a-.038,a+.038,lo+1.012,hi-.647,push+.103,push+.35,METAL)
            if (j+i*3)%5==0:
                a=x+step*.53
                row.sill(a,a+.88,lo+.14,lo+.82,.167,push+.167,EDGE)
                for k in range(4):
                    y=lo+.24+k*.126
                    row.quad(a+.109,a+.793,y,y+.057,.078,STONE)
            if (i+2*j)%4==1:
                for k in range(6):
                    y=lo+1.167+k*.208
                    row.quad(x+.31,x+step*.47,y,y+.086,push+.077,STONE)
    for i in range(n+1):
        cx=left+step*i
        w=(.58 if i%2==0 else .18) if street and high else (.119 if east else .19)
        if back and i in (0,n):
            w=1.7
        a,b=max(left-.08,cx-w),min(right+.08,cx+w)
        row.sill(a,b,dy-.26,top-.021,.016,d-.087,ACCENT)
        row.sill(a+.014,a+.057,dy+.03,top-.19,.008,.117,SCREEN)
    if street and high:
        row.sill(right-7.3,right,top-2.25,top-.049,.012,.65,ACCENT)
    elif back:
        row.sill(left+.02,left+1.89,dy-.04,top-.041,.028,d-.12,ACCENT)
        row.sill(right-1.87,right-.02,dy-.04,top-.041,.031,d-.09,ACCENT)
    else:
        row.sill(left+.11,right-.12,top-.59,top-.042,.039,d-.27,EDGE)
    if (east or street or back) and not high:
        x,y = (right-1.18,right) if street else (left,left+1.1)
        if back:
            y=left+2.65
        row.sill(x,y,dy-.28,top-.044,.006,d-.08,ACCENT)


def decorate(row,left,right,d,dy,top,first,num):
    if row.m.ref==GEMELAS:
        gemelas(row,left,right,d,dy,top,first,num)
    else:
        costa(row,left,right,d,dy,top,num)
