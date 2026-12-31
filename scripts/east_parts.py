"""Shared details for the eastern window. Distances are illustrative metres."""
# SPDX-License-Identifier: CC0-1.0
from math import sin, cos, pi
from shapely import Polygon
from shapely.ops import orient

from block_towers import inset, shelf, street_piers
from facade_parts import fronts


def face(b, plate, azimuth):
    # Prefer a nearby long wall over a short chamfer pointing exactly at camera.
    panels = [f for f in fronts(b,plate,1.55) if f.aspect(azimuth) > .31]
    if not panels:
        raise ValueError((b.ref,"no frontage",azimuth))
    return max(panels,key=lambda f:f.length**.72*f.aspect(azimuth)**3.2)


def section(f, a, c, d0, d1):
    return orient(Polygon([f.point(t,d) for t,d in
                           [(a,d0),(c,d0),(c,d1),(a,d1)]]),sign=1)


def line_piers(f, n, lo, hi, depth, hue=2, *, a=.013, c=.987, width=.28):
    half = min(.01,width/(2*f.length),.24*(c-a)/n)
    for i in range(n+1):
        u = a+i*(c-a)/n
        f.strip(u-half,u+half,lo,hi,depth,hue)


def shade(b, shape, storey, *, setback=2.18, step=6.25, tint=8):
    # Separate the shaded entry plane, entrance piers and transfer slab.
    lobby = inset(shape,setback)
    b.perimeter(lobby,0,storey-.22,tint)
    for f in fronts(b,lobby,3.5):
        f.glazing(.025,.975,.18,storey-.22,1,max(2,round(f.length/2.65)),gap=.085,apron=.04)
    street_piers(b,inset(shape,.86),0,storey-.22,step,.48,.48,2)
    shelf(b,shape,storey-.22,storey,7,True)


def deck(b, p, top, storeys, *, front, garage=8, run=3.1):
    # Parking decks use real slots with open space between narrow columns.
    y = min(3.36,top*.38)
    shade(b,p,y,setback=2.32)
    inner = inset(p,1.89)
    b.perimeter(inner,y,top-.25,garage)
    edge = inset(p,.62)
    street_piers(b,edge,y,top-.26,6.4,.4,.41,1)
    for i in range(1,storeys):
        upper = y+(top-y)*i/(storeys-1)
        shelf(b,p,upper-.62,upper-.1,7,True)
    shelf(b,p,top-.13,top,2)
    f = face(b,edge,front)
    f.strip(.16,.84,y-.51,y+.36,.58,5)
    for j in range(max(2,round(f.length/run))):
        n = max(2,round(f.length/run))
        u = .06+.86*j/n
        f.strip(u,u+.016,y+.12,top-.1,.21,2)


def hedge(f, a, c, base, count, depth, height=1):
    # Low planted ledge. Use inside the setback or against an inset balcony.
    f.strip(a,c,base,base+.29*height,depth,12)
    for i in range(count):
        t = a+(c-a)*(i+.5)/count
        mid = f.point(t,depth*.63)
        r = min((c-a)*f.length/count*.57,.34*depth)
        for j in range(5):
            def point(k):
                angle = (j+k)*pi*.4+i
                return (mid[0]+cos(angle)*r,mid[1]+sin(angle)*r,base+.61*height)
            f.b.face(9,[(*mid,base+.28*height),point(0),point(1)])
            f.b.face(10 if j%2 else 9,[(*mid,base+height*(.87+.13*(i%3))),point(1),point(0)])


def fan(f, t, offset, h, r):
    # Small fan palms for the planter beds. No surveyed tree claim.
    b = f.b
    x,z = f.point(t,offset)
    shaft = orient(Polygon([(x+.11*cos(i*pi/3),z+.11*sin(i*pi/3)) for i in range(6)]),sign=1)
    b.perimeter(shaft,0,h,12)
    for i in range(9):
        def node(d,w,alt):
            theta = i*2.39+h
            return (x+d*cos(theta)-w*sin(theta),z+d*sin(theta)+w*cos(theta),alt)
        shoulder = node(.55*r,0,h+.53)
        tip = node(r,0,h-.47+.31*(i%4))
        for side in (-1,1):
            lip = node(.55*r,side*r*.18,h+.22)
            b.face(9,[(x,z,h-.13),shoulder,lip])
            b.face(9+i%2,[tip,lip,shoulder])
