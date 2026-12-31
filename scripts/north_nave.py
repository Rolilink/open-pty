"""Street study at San Antonio de Padua, Bethania. Dimensions are estimates."""
# SPDX-License-Identifier: CC0-1.0
from shapely import Polygon, set_precision
from centro_blender import pieces


def nave(b, poly, peak):
    if b.ref != "w386206416":
        raise ValueError("Review the hall outline")
    # Four corners of the long central volume. The same OSM ring includes
    # two lower side aisles and the entrance landing.
    nw, ne = (1.02,-5713.84), (53.26,-5717.23)
    sw, se = (1.79,-5702.1), (54.03,-5705.49)
    def point(t, f):
        return tuple((a*(1-t)+c*t)*(1-f)+(d*(1-t)+e*t)*f
                     for a,c,d,e in zip(nw,ne,sw,se))
    aisle = 3.35
    # Intersect the wings with the actual ring, keeping both stepped
    # offsets. The narrow white arch projects over the dark end screen.
    rail = Polygon([nw,ne,se,sw])
    if not (610 < rail.area < 625 and poly.intersection(rail).area/rail.area>.994):
        raise ValueError("OSM hall geometry has changed")
    for p in pieces(set_precision(poly,0).difference(rail)):
        if p.area<2:
            continue
        b.perimeter(p,0,aisle-.23,7)
        b.perimeter(p,aisle-.23,aisle,5)
        b.roof(p,aisle,1)
    for s in (0,1):
        for t in range(20):
            a,c = (t+1,t) if s else (t,t+1)
            b.wall(*point(a/20,s),*point(c/20,s),0,aisle,7 if t%3==0 else 3)
    # Samples span a raised barrel vault. The dark exterior and the
    # double arch at the entrance have different radii.
    def arch(i, t, inset=0, at_base=False):
        f=i/24
        w=inset/11.76
        y=aisle if at_base else aisle+(peak-aisle-inset)*(1-abs(f*2-1)**1.63)**.62
        return (*point(t,w+(1-2*w)*f), y)
    b.palette.append(0x58595a)
    skin = len(b.palette)-1
    for i in range(24):
        j = i+1
        for start,end,slot in [(0,.017,7),(.017,.913,skin),(.913,.949,7),
                               (.949,.968,skin),(.968,1,7)]:
            b.face(slot,[arch(i,start),arch(j,start),arch(j,end),arch(i,end)])
        # The street is to the east. Wind the entrance toward +X, the
        # far end toward -X, and the inside of the vault downwards.
        b.face(3,[arch(j,0,0,True),arch(j,0),arch(i,0),arch(i,0,0,True)])
        b.face(7,[arch(j,1),arch(j,1,.57),arch(i,1,.57),arch(i,1)])
        b.face(4,[arch(j,1,.57),arch(j,.929,.57),arch(i,.929,.57),arch(i,1,.57)])
        b.face(7,[arch(j,.968,.57),arch(j,.968,.84),arch(i,.968,.84),arch(i,.968,.57)])
        b.face(4,[arch(j,.968,.84),arch(j,.929,.84),arch(i,.929,.84),arch(i,.968,.84)])
        b.face(6,[arch(i,.929,.57),arch(j,.929,.57),
                  arch(j,.929,.57,True),arch(i,.929,.57,True)])
        if 1<=i<23 and i%2==0:
            p=arch(i,.933,.57)
            q=arch(i+.105,.933,.57)
            b.wall(*p[:2],*q[:2],aisle,min(p[2],q[2]),3)
    b.wall(*sw,*nw,0,aisle,7)
    b.wall(*point(.929,0),*point(.929,1),0,aisle,6)
    # Slim ochre canopy over the landing. Keep the supports inside
    # the OSM outline, with a clear central path.
    canopy = Polygon([point(t,f) for t,f in ((.93,.06),(1,.06),(1,.94),(.93,.94))])
    b.perimeter(canopy,2.91,3.12,5)
    b.roof(canopy,3.12,5)
    b.roof(canopy,2.91,4,down=True)
    for f in (.10,.32,.68,.90):
        pier=Polygon([point(t,h)for t,h in ((.99,f),(.993,f),(.993,f+.014),(.99,f+.014))])
        b.perimeter(pier,0,2.91,5)
