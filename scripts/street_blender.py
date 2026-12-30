"""Build and round-trip the current street blocks in Blender.

The envelope is a clipped OSM footprint. Recesses cut the facade itself.
All profile dimensions and material choices are illustrative. See STREETS.md.
"""
# SPDX-License-Identifier: CC0-1.0
import argparse
import json
from math import hypot
from street_rows import PROFILES,street_row
from street_bank import bank
from street_abeja import hospital
from street_canopy import canopy,forecourt
from functools import cache
from shapely import Polygon
from centro_blender import Builder, ROOT, check, make_poly, run, save_json


# Glass, cap, frame, secondary band, soffit. The silver and gold towers
# behind these shops are separate OSM records and do not belong here.
FRONTS = {
    "w386406802": ("visor", [0x415158,0xeee9de,0x34383b,0x636468,0x1e2832]),
    "r16653463": ("portico", [0x7cabb3,0xc1c6c0,0xf5f5ec,0x63888c,0x293f44]),
    "w385314619": ("ribbon", [0x518d9e,0xb6bec1,0xf6f4eb,0xcad8d9,0x2b4248]),
    "w385314617": ("arcade", [0x496776,0xbdbab1,0xe5dcc9,0x607581,0x2f3e45]),
    "w385314616": ("screen", [0x586e77,0xaca793,0x6a6b66,0xbb9d61,0x272d32]),
}


@cache
def curbs():
    check()
    return json.loads((ROOT/".cache/streets-curbs.json").read_text())


class StreetBuilder(Builder):
    def __init__(self, ref, row):
        super().__init__(ref, row)
        self.front, palette = FRONTS.get(ref, (None, None))
        if palette:
            self.palette = palette + [0x365860,0x5e8990,0xd4ae64,0x9b9c94,0xe0d9c6]
            self.curb = curbs()[ref]
            self.lot = make_poly(row["outline"]).buffer(.012)
        self.recesses = 0

    def roof(self,poly,h,slot=1,down=False):
        if self.ref=="r16653463" and not down:
            # The Bella Vista district mesh already owns the 26-storey
            # apartment tower sharing this podium. Leave it a clean opening.
            tile=json.loads((ROOT/"public/city/-1_-1.json").read_text())
            anchor,= [rings for k,_,_,rings in tile["buildings"] if k=="w146827047"]
            tower=make_poly(anchor)
            if not poly.covers(tower):
                raise ValueError("Check tower and podium relation")
            poly=poly.difference(tower)
        if self.front=="visor" and not down:
            # Leave the terrace sky open above the shade along the east return.
            c,d=self.row["outline"][0][4]
            a,b=self.row["outline"][0][5]
            length=hypot(c-a,d-b)
            assert a>c and 20<length<21
            u,v=(c-a)/length,(d-b)/length
            outline=[(a+u*t-v*s,b+v*t+u*s) for t,s in
                     ((1.32,-1),(length-1.32,-1),(length-1.32,4.61),(1.32,4.61))]
            poly=poly.difference(Polygon(outline))
        return super().roof(poly,h,slot,down)

    def bake(self, ground, toe):
        self.ground=ground
        return super().bake(ground,toe)

    def wall(self, a, b, c, d, base, top, slot=0):
        length = hypot(c-a, d-b)
        plain = super().wall
        # Only street-facing edges on the main shell. A step in the
        # footprint is a real return, not an opportunity to span a gap.
        if not self.front or slot or base or length < 7 or top < 7:
            return plain(a,b,c,d,base,top,slot)
        u, v = (c-a)/length, (d-b)/length
        if -u < .49:
            return plain(a,b,c,d,base,top)
        style = self.front
        terrace=style=="visor" and length>20 and a> -54
        inset = {"visor":4.61 if terrace else 1.76, "arcade":2.04, "portico":1.42, "ribbon":1.57, "screen":1.85}[style]
        pad = min(1.32, length*.072)
        left, right = pad, length - pad
        def point(t, depth=0):
            return a+u*t-v*depth, b+v*t+u*depth
        while inset > .46:
            zone = Polygon([point(left),point(right),point(right,inset),point(left,inset)])
            if self.lot.covers(zone):
                break
            inset *= .67
        else:
            return plain(a,b,c,d,base,top)
        self.recesses += 1
        def glass(i):
            if terrace and i==2:
                return inset
            return min(inset-.12,{"visor":1.04,"ribbon":.28,"arcade":.52,"portico":.47,"screen":.34}[style]
                       +i*(.055 if style=="ribbon" else .047))
        def panel(x,y,lo,hi,depth,material):
            plain(*point(x,depth),*point(y,depth),lo,hi,material)
        def reveal(x,y,lo,hi,depth,material):
            plain(*point(x),*point(x,depth),lo,hi,material)
            plain(*point(y,depth),*point(y),lo,hi,material)
        def slab(x,y,lo,hi,back,front,material):
            # Close the top, both short returns and the underside. The depth
            # never crosses the footprint, even along a short party wall.
            if not (hi>lo and y>x and back>front>=0):
                raise ValueError((self.ref,lo,hi,x,y,back,front))
            p,q,r,s=point(x,back),point(y,back),point(y,front),point(x,front)
            plain(*s,*r,lo,hi,material)
            plain(*p,*s,lo,hi,material)
            plain(*r,*q,lo,hi,material)
            self.face(material,[(*p,hi),(*q,hi),(*r,hi),(*s,hi)])
            self.face(4,[(*p,lo),(*s,lo),(*r,lo),(*q,lo)])


        n = self.row["levels"] or self.row["observed"]["tiers"]
        bay = top/n
        step = {"visor":4.82, "portico":5.4, "ribbon":4.3, "arcade":5.8, "screen":3.75}[style]
        bays=max(2,round((right-left)/step))
        width=(right-left)/bays
        outline = 3 if style=="arcade" else 2
        panel(0,left,0,top,0,outline)
        panel(right,length,0,top,0,outline)
        for i in range(n):
            # A free-standing portal at the central entrance, stronger
            # vertical shadows on the screened wing and stepped shop glass.
            back = (1.98 if terrace else inset) if i==0 else glass(i)
            lip = {"visor":.72,"portico":.88,"screen":.58,"arcade":.68,"ribbon":.27}[style] if i<n-1 else .64
            bottom, end = i*bay, (i+1)*bay
            if terrace and i==2:
                if abs(inset-4.61)>.005:
                    raise ValueError("Review upper canopy span")
                panel(left,right,bottom,end,back,0)
                reveal(left,right,bottom,end,back,2)
                canopy(self,point,slab,left,right,bottom,top,back)
                continue
            head = end-lip
            panel(left,right,bottom,head,back,4 if not i else 0)
            reveal(left,right,bottom,head,back,outline)
            rim = 3 if style=="screen" and i==n-1 else outline
            # Keep the soffit and the top of the spandrel recessed flush
            # with the adjacent glass. The shell roof already caps the last rim.
            panel(left,right,head,end,0,rim)
            p,q,r,s=point(left,back),point(right,back),point(right),point(left)
            self.face(4,[(*p,head),(*s,head),(*r,head),(*q,head)])
            if i+1<n:
                next_depth=glass(i+1)
                self.face(2,[(*point(left,next_depth),end),(*point(right,next_depth),end),
                             (*r,end),(*s,end)])
            for j in range(1,bays):
                centre=left+j*width
                thick = .17 if i==0 else .068
                if style=="portico" and not i and j in (bays//2, bays//2+1):
                    thick=.28
                front=0 if not i else back*.53
                slab(centre-thick,centre+thick,bottom,head,back,front,
                     2 if i==0 else 4)
            if not i:
                # The shopfront plane sits behind the colonnade. Sample the
                # actual cut terrain along this frontage, even on a sloping lot.
                for j in range(bays):
                    mid=left+(j+.5)*width
                    l=mid-width/2+.31
                    r=mid+width/2-.31
                    def grade(t):
                        x,z=point(t)
                        pt=min(self.curb,key=lambda p:(p[0]-x)**2+(p[1]-z)**2)
                        return pt[2]-self.ground
                    def local(y):
                        # The base builder reserves 0 for the foundation toe.
                        return .01 if abs(y)<.008 else y
                    if style=="screen" and j==0:
                        forecourt(self,point,grade,local,left,right,back-.04)
                    lift=.685 if style=="screen" else .16
                    sill=local(max(grade(mid-.87),grade(mid),grade(mid+.87))+lift)
                    cap=min(sill+2.34,head-.18)
                    if cap-sill<1.92:
                        # The lane rises near the eastern return. Use a blank
                        # service plinth here rather than a half-buried door.
                        continue
                    edge=back-.088
                    band=6 if style in ("ribbon","portico") else 5
                    # Alternating fixed display windows have a low solid base.
                    if (style=="screen" and j%3!=1) or (style=="ribbon" and j!=bays//2) or (
                          style=="arcade" and j%2==0):
                        slab(l,r,sill-.06,sill+.38,back,edge-.06,2)
                        panel(l,r,sill+.38,cap,edge,band)
                        slab(l,r,cap,cap+.074,back,edge-.06,4)
                        continue
                    # Double-leaf entrance, inset doormat, contrasting jambs,
                    # transom and twin pulls. Unmeasured fittings are estimates.
                    radius=.86 if width>3.8 else .73
                    if style=="portico" and j==bays//2:
                        radius=min(1.17,(r-l)/2-.17)
                    door_l=mid-radius
                    door_r=mid+radius
                    low=local(sill-lift-.12)
                    if style=="screen":
                        slab(door_l-.12,door_r+.12,low,sill,back,.39,8)
                        slab(door_l-.12,door_r+.12,low,local(sill-.18),.39,.19,8)
                        slab(door_l-.12,door_r+.12,low,local(sill-.36),.19,.02,8)
                    else:
                        slab(door_l-.12,door_r+.12,low,sill,back,.022,8)
                    panel(door_l,door_r,sill,cap,edge,5+(j%2))
                    frame=7 if style=="screen" else 2 if style=="arcade" else 4
                    for pos in [door_l,door_r,mid]:
                        slab(pos-.039,pos+.039,sill,cap,back,edge-.085,frame)
                    slab(door_l-.08,door_r+.08,cap,cap+.088,back,edge-.11,frame)
                    for pos in [mid-.135,mid+.135]:
                        slab(pos-.023,pos+.023,local(sill+.79),local(sill+1.41),
                             edge,edge-.137,7)
                    if l+.09<door_l-.08:
                        for a0,b0 in ((l,door_l-.064),(door_r+.064,r)):
                            panel(a0,b0,local(sill+.19),cap,edge,band)
                            slab(a0,b0,local(sill-.09),local(sill+.19),back,edge-.037,8)
                    if cap+.38<head and (style in ("arcade","visor") or j==bays//2):
                        slab(l,r,cap+.17,cap+.31,back,.034,outline)
            elif style=="screen":
                # The approach photo shows horizontal shade blades in
                # the dark return at the east end, above the parapet.
                if length<22 or i==n-1:
                    for k in range(6):
                        y=bottom+.17+k*(head-bottom-.22)/6
                        slab(left+.05,right-.05,y,y+.107,back,.035,2)
                else:
                    for j in range(bays):
                        mid=left+(j+.5)*width
                        slab(mid-.081,mid+.081,bottom,head,back,.04,2)
            elif style=="portico":
                slab(left+.05,right-.05,bottom+.035,bottom+.24,back,.058,2)
            elif style=="arcade":
                slab(left+.05,right-.05,bottom+.04,bottom+.55,back,.09,2)
                # Offset paired frames turn the corner beyond the deeper arcade.
                for j in range(1,bays,2):
                    t=left+j*width
                    for sign in (-1,1):
                        edge=t+sign*.22
                        slab(edge-.078,edge+.078,bottom+.56,head,back,.04,3)
            elif style=="ribbon":
                # A slim grid and central transom on the narrow glass bay.
                for j in range(bays):
                    x=left+width*(j+.5)
                    slab(x-.031,x+.031,bottom,head,back,.09,4)
                slab(left+.05,right-.05,head-.64,head-.575,back,.05,3)

    def details(self, edges, height, floors, reduced):
        if not self.front:
            return super().details(edges,height,floors,reduced)
        # Avoid false shop entrances on the sides. Return a thin cap over
        # the long side walls. The narrow rear lots stay closed.
        for edge in edges:
            a,b,c,d,start,end=edge
            length=hypot(c-a,d-b)
            if length<11 or start or not floors or abs(c-a)>.42*length:
                continue
            for i in range(1,int(floors)+1):
                y = i*reduced/floors
                self.trim(edge,.25,length-.25,y-.36,y-.06,.16,2)

    def build(self):
        if self.ref in PROFILES:
            self.curb=curbs()[self.ref]
            return street_row(self)
        if self.ref=="w385160877":
            return bank(self)
        if self.ref=="w913235074":
            return hospital(self)
        result = super().build()
        if self.front and not self.recesses:
            raise ValueError((self.ref,"no street-facing recess"))
        return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save",action="store_true")
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    run(args.write,args.save,"streets",StreetBuilder)
    check()
    here = ROOT if args.write else ROOT/".cache/streets-output"
    ledger = json.loads((here/("models/streets.json" if args.write else "streets.json")).read_text())
    save_json(here/("src/street-tiles.json" if args.write else "street-tiles.json"),sorted(ledger["tiles"]))
