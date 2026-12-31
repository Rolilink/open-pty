"""Facade planes on measured footprint edges. Bearings start at south, east positive."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, hypot, radians, sin

from shapely import Polygon
from shapely.ops import orient

from block_small import edges
from block_towers import inset, shelf, street_piers


class Front:
    def __init__(self, b, a, c):
        self.b, self.edge = b, [*a,*c]
        x, z = c[0]-a[0], c[1]-a[1]
        self.length = hypot(x,z)
        self.u, self.v = x/self.length, z/self.length

    def aspect(self, bearing):
        return self.v*sin(radians(bearing))-self.u*cos(radians(bearing))

    def point(self, fraction, depth):
        x, z = self.edge[:2]
        d = fraction*self.length
        return x+d*self.u+depth*self.v, z+d*self.v-depth*self.u

    def strip(self, a, c, lo, hi, depth, material):
        assert 0 <= a < c <= 1.00001 and hi > lo and depth > 0
        self.b.trim(self.edge, a*self.length, c*self.length, lo, hi, depth, material)

    def pane(self, a, c, lo, hi, depth, material=3):
        # Small flush windows at the back of deeper concrete reveals.
        self.b.wall(*self.point(a,depth), *self.point(c,depth), lo, hi, material)

    def piers(self, bands, lo, hi, depth=.7, color=7):
        for a,c in bands:
            self.strip(a,c,lo,hi,depth,color)

    def glazing(self, a, c, lo, hi, n, columns=1, *, hue=3, gap=.15, depth=.08, apron=.25):
        step = (hi-lo)/n
        for j in range(columns):
            dx = (c-a)/columns
            left = a+dx*(j+gap/2)
            for i in range(n):
                y = lo+i*step
                self.pane(left,left+dx*(1-gap),y+step*apron,y+step*.9,depth,hue)

    def curve(self, a, c, lo, hi, inner, outer, bow, material, segments=6):
        # Actual returns, soffit and parapet. Rounded corners have oblique normals.
        lip = [self.point(a+(c-a)*k/segments, outer+bow*sin(k*3.14159265/segments))
               for k in range(segments+1)]
        inner_edge = [self.point(a,inner),self.point(c,inner)]
        p = orient(Polygon([*inner_edge, *reversed(lip)]),sign=1)
        assert p.is_valid and p.area > .005
        shelf(self.b,p,lo,hi,material,True)

    def gallery(self, a, c, lo, hi, n, depth=1.32, *, sill=2, rail=3, bow=0, rise=.27):
        # Recessed window wall, projecting decks and an independent outside rail.
        step = (hi-lo)/n
        self.strip(a,c,lo,hi,.13,6)
        self.glazing(a,c,lo,hi,n,2,gap=.04,depth=.18,apron=.15)
        for i in range(n):
            y = lo+i*step
            if bow:
                self.curve(a,c,y,y+rise,.11,depth-bow,bow,sill)
                # Keep the curved parapet thin even at the deepest part of the bow.
                def rim(j,r):
                    return self.point(a+(c-a)*j/6,depth-bow+bow*sin(j*3.14159265/6)-r)
                rim_shape = [rim(j,.17) for j in range(7)]+[rim(j,.055) for j in range(6,-1,-1)]
                shelf(self.b,orient(Polygon(rim_shape),sign=1),y+rise,y+1.12,rail)
            else:
                self.strip(a,c,y,y+rise,depth,sill)
                left, right = a+.005, c-.005
                p = orient(Polygon([self.point(x,d) for x,d in
                                     [(left,depth-.16),(right,depth-.16),
                                      (right,depth-.045),(left,depth-.045)]]),sign=1)
                self.b.perimeter(p,y+rise,y+1.12,rail)
                self.b.face(sill,[(*q,y+1.12) for q in list(p.exterior.coords)[:-1][::-1]])


def fronts(b, plate, minimum=2):
    return [Front(b,a,c) for a,c in edges(plate) if hypot(c[0]-a[0],c[1]-a[1]) >= minimum]


def facing(b, plate, bearing, minimum=3):
    panels = [f for f in fronts(b,plate,minimum) if f.aspect(bearing) > .7]
    if not panels:
        raise ValueError((b.ref,bearing,"missing face"))
    return max(panels,key=lambda f: f.length*f.aspect(bearing)**3)


def plinth(b, shape, bearing, y, height, skin=7, *, recess=3.55, drive=False):
    # A deep, shaded drop-off. Preserve the lot edge at the transfer floor.
    shell = inset(shape,1.56)
    lobby = inset(shape,min(recess,shape.area/shape.length*.96))
    b.perimeter(lobby,0,y,8 if drive else 6)
    if not drive:
        street_piers(b,lobby,0,y,3.5,.17,.12,3)
    street_piers(b,lobby if drive else shell,0,y,8.8 if drive else 6.1,.79,.62,6 if drive else 7)
    shelf(b,shape,y,y+.39,2,True)
    b.perimeter(shell,y+.39,height-.31,skin)
    shelf(b,inset(shape,.8),height-.31,height,2,True)
    return shell, facing(b,shell,bearing)


def crown(b, plate, y, h, *, depth=1.75, shade=7):
    roof = inset(plate,depth)
    shelf(b,roof,y,h-.38,shade)
    shelf(b,inset(plate,depth*.69),h-.38,h,2,True)
