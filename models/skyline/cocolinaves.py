# SPDX-License-Identifier: GPL-3.0-or-later
"""Cocolí · Z3 #1583 · six service halls. Run with background bpy 5.3.1.

Original artwork © Open PTY contributors, CC BY 4.0. Projected footprints
© OpenStreetMap contributors, ODbL 1.0, Panama extract 2026-12-26. All six
ways below are v1, tagged building=yes without heights or mapped parts.

Supplied Commons 169919238 and 169919323 show unequal adjoining blue hips,
raised ridge vents, pale hip flashing, white walls, dark narrow lights and
paired grey shutters. These are group observations only. Assignment to
specific ways, wing divisions, rear elevations, heights, stairs, protective
details and all equipment are artistic estimates. No interior, mechanical
or access information. No photo textures. See coordinator's source register.

2027-01-01 · Added local yards. Warm grey paving, yellow returns and broken
lines follow the same Commons views. Widths, jointing, drops and links to
the mapped ways are estimates, including the shared transverse approach.
"""
import json
from itertools import pairwise
from math import cos, dist, hypot, pi, sin
import os
from pathlib import Path
import sys

import shapely as sh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import point as kit
from cocoli_site import X, Z, HARD, civil, deck, world

PLAN = json.loads((HERE / "cocoli.plan.json").read_text())
REGION = PLAN["regions"]["cocolinaves"]
CREDIT = ("Cocolí · Open PTY contributors, CC BY 4.0. Plan © OpenStreetMap "
          "contributors, ODbL 1.0. See cocolinaves.sources.json")
COLORS = {
    "Tank": ("Concrete", "8c928e"), "Sill": ("Concrete", "c7c5bb"),
    "Reveal": ("Concrete", "948f85"), "Soffit": ("Concrete", "b8b9b1"),
    "Limewash": ("Paint", "f1f0e8"), "Chalk": ("Paint", "f9f8ee"),
    "Ink": ("Paint", "153553"), "Marine": ("Paint", "146886"),
    "Azure": ("Metal", "529ebe"), "Sky": ("Metal", "78b4d1"),
    "Channel": ("Metal", "357d9f"), "Fold": ("Metal", "a1cddc"),
    "Cap": ("Metal", "e4e9e7"), "Aluminium": ("Metal", "b1bec1"),
    "Pewter": ("Metal", "7a8080"), "Slate": ("Metal", "606a6d"),
    "Shadow": ("Metal", "283944"), "Vent": ("Metal", "97acb1"),
    "Night": ("Glass", "1b313d"), "Teal": ("Glass", "305160"),
    "Transom": ("Glass", "638795"), "Opal": ("Glass", "e0ebdc"),
    "Safety": ("Paint", "ebb543"),
    "Kerb": ("Paint", "f5ae22"), "Guide": ("Paint", "d7ac56"),
    "Court": ("Concrete", "8c877e"), "Rubbed": ("Concrete", "928c82"),
    "Patched": ("Concrete", "87827a"), "Cut": ("Concrete", "716e68"),
    "Walk": ("Concrete", "ada798"), "Drop": ("Concrete", "9c978c"),
}

# From the lock-facing edge, along +u, except the transverse hall (+v).
# Individual wing share, eave height, roof rise, ridge length and front.
# A negative ridge length selects a folded gable with a long vent instead.
HALLS = {
    "w516772994": ((.21, 4.52, 2.05, 4.3, "twin"), (.29, 4.79, 2.19, 11, "left"),
                   (.28, 4.77, 2.18, 10, "right"), (.22, 4.53, 2.02, 4.8, "twin")),
    "w516772992": ((.23, 4.65, 2.12, 5.1, "twin"), (.27, 4.88, 2.27, 10, "right"),
                   (.30, 4.96, 2.29, 12, "left"), (.20, 4.56, 2.06, 4.3, "twin")),
    "w516773004": ((.29, 4.83, 2.25, 10.8, "left"), (.21, 4.51, 2.03, 4.2, "twin"),
                   (.22, 4.54, 2.10, 4.6, "twin"), (.28, 4.81, 2.24, 9.8, "right")),
    "w516773000": ((.22, 4.50, 2.09, 4.7, "twin"), (.28, 4.74, 2.22, 9.6, "right"),
                   (.29, 4.86, 2.18, 11, "left"), (.21, 4.54, 2.01, 4.4, "twin")),
    "w516773013": ((.36, 5.12, 2.07, -18, "shop"), (.40, 5.28, 2.22, -21, "high"),
                   (.24, 4.58, 1.94, 5.5, "twin")),
    "w818916842": ((.27, 4.76, 2.19, 10, "right"), (.46, 5.42, 2.36, -30, "high"),
                   (.27, 4.81, 2.05, 9.5, "shop")),
}
SLAB = .10
DRIVE = .05  # cocolivias Grade.height, above the level cocolipresas deck


def active():
    for path in (HERE.parents[1] / ".cache/PAUSE", Path(os.getenv("OPEN_PTY_PAUSE", ".cache/PAUSE"))):
        if path.is_symlink() or path.exists():
            raise SystemExit("Project paused")


class Frame:
    """Bilinear plan coordinates retain the four slightly skew mapped edges."""
    def __init__(self, key):
        row = PLAN["features"][key]
        assert row["v"] == 1 and row["tags"] == {"building": "yes"}
        a, b, c, d, last = row["points"]
        assert a == last
        if key == "w818916842":
            a, b, c, d = b, a, d, c
        self.corners = [a, b, c, d]
        self.length = (dist(a,b) + dist(c,d)) / 2
        self.depth = (dist(b,c) + dist(d,a)) / 2
        # Projected area centroid via the diagonal AC.
        def area(p, q):
            return (p[1]-a[1])*(q[0]-a[0]) - (p[0]-a[0])*(q[1]-a[1])
        m, n = area(b,c), area(c,d)
        assert min(m,n) > 0
        self.center = tuple((a[i]+c[i]+(b[i]*m+d[i]*n)/(m+n))/3 for i in range(2))
        u, v = civil(*self.center)
        assert dist(world(u,v), self.center) < 1e-6
        self.grade = deck(u)
        # Continuous sealed support down to project zero on either terrace.
        assert min(deck(civil(*p)[0]) for p in self.corners) >= 10
        print(key, "u,v,grade", round(u,2), round(v,2), self.grade)

    def project(self, x, y):
        s, t = x/self.length, y/self.depth
        weights = ((1-s)*(1-t), s*(1-t), s*t, (1-s)*t)
        return tuple(sum(w*p[i] for w,p in zip(weights,self.corners)) for i in range(2))

    def xy(self, x, y):
        assert -1e-6 <= x <= self.length+1e-6 and -1e-6 <= y <= self.depth+1e-6, (x,y)
        return self.project(x,y)

    def yard(self, x, depth):
        """Blender east and north. Positive depth runs out from the slab."""
        e,s = self.project(x,-depth)
        return e-X,Z-s


class Part(kit.Part):
    def __init__(self, frame, group, name):
        super().__init__(group, name)
        self.frame = frame

    def face(self, color, *points):
        def local(x, y, z):
            east, south = self.frame.xy(x,y)
            return east-X, Z-south, self.frame.grade+z
        super().face(color, *(local(*p) for p in points))

    def panel(self, color, a, b, y, low, high):
        # Increasing x faces the lock. Reverse endpoints for the rear.
        assert a != b and low < high
        self.face(color, (a,y,low), (b,y,low), (b,y,high), (a,y,high))

    def side(self, color, x, a, b, low, high):
        self.face(color, (x,a,low), (x,b,low), (x,b,high), (x,a,high))

    def shelf(self, color, a, b, y, back, z):
        self.face(color, (a,y,z), (b,y,z), (b,back,z), (a,back,z))

    def jamb(self, color, a, b, front, back, low, high):
        """Three exposed faces of a full-height channel against a leaf."""
        self.panel(color,a,b,front,low,high)
        self.side(color,a,back,front,low,high)
        self.side(color,b,front,back,low,high)


def monitor(core, mid, near, x, y, z, length, slope, type_):
    """Small raised ventilator with projecting folded cap and louvred cheeks."""
    a, b = x-length/2, x+length/2
    r = 1.56 if type_ == "high" else 1.19
    top = z + (1.18 if type_ in ("shop","high") else .91)
    base = z-r*slope
    for sign in (-1,1):
        edge = y+sign*r
        l, right = (a,b) if sign < 0 else (b,a)
        # Both eaves return to the gable ends above the raised curb.
        p, q = a-.21, b+.21
        out = y+sign*(r+.24)
        peak = top+.42
        underside = top-.08+.4*.24/(r+.24)
        core.panel("Marine",l,right,edge,base,underside)
        cap = [(p,out,top+.02),(q,out,top+.02),(q,y,peak),(p,y,peak)]
        core.face("Sky", *(cap if sign < 0 else cap[::-1]))
        core.panel("Channel", p if sign < 0 else q, q if sign < 0 else p, out, top-.08,top+.02)
        core.face("Channel", *[(u,v,w-.10) for u,v,w in cap][::sign])
        n = max(2,round(length/3.35))
        for i in range(n):
            u = a+.15+i*length/n
            v = a-.15+(i+1)*length/n
            j,k = (u,v) if sign < 0 else (v,u)
            mid.panel("Vent" if i%3 else "Transom", j,k,edge+sign*.024,base+.18,top-.13)
            for f in (.22,.46,.70,.94):
                h0 = base+.18+f*(top-.31-base)
                near.face("Aluminium",(j,edge+sign*.10,h0-.045),(k,edge+sign*.10,h0-.045),
                          (k,edge+sign*.02,h0),(j,edge+sign*.02,h0))
        for xx, tip in ((a,p),(b,q)):
            low = (xx,edge,base)
            high = (xx,edge,underside)
            end = [(tip,out,top+.02),(tip,y,peak),(tip,y,peak-.10),(tip,out,top-.08)]
            if (xx==a) == (sign<0):
                core.face("Marine",low,high,(xx,y,peak-.10),(xx,y,z))
                core.face("Channel",*end)
            else:
                core.face("Marine",low,(xx,y,z),(xx,y,peak-.10),high)
                core.face("Channel",*end[::-1])


def roof(core, mid, near, a, b, d, h, rise, ridge, style):
    """Folded sheet fields with seams terminated on the four hip lines."""
    x, y = (a+b)/2, d/2
    l, r = (x-ridge/2, x+ridge/2) if ridge>0 else (a,b)
    z = h+rise
    # The roof and underside also close each junction at every distance.
    core.shelf("Soffit", b,a,0,d,h-.18)
    core.panel("Chalk",a,b,0,h-.18,h)
    core.panel("Chalk",b,a,d,h-.18,h)
    for side, edge in ((-1,0),(1,d)):
        field = [(a,edge,h),(b,edge,h),(r,y,z),(l,y,z)]
        core.face("Azure" if side < 0 else "Channel",*field[::-side])
        # Shallow standing seams. Each narrow face follows the pitch.
        count = round((b-a)/.68)
        for i in range(1,count):
            xx = a+(b-a)*i/count
            t = min(1,(min(xx-a,b-xx)-.10)/(l-a)) if ridge>0 else 1
            end = (xx,edge-side*y*t,h+rise*t)
            near.face("Fold",*[(xx-.031,edge,h),(xx,edge,h+.045),
                      (xx,end[1],end[2]+.045),(xx-.031,end[1],end[2])][::-side])
            near.face("Channel",*[(xx,edge,h+.045),(xx+.031,edge,h),
                      (xx+.031,end[1],end[2]),(xx,end[1],end[2]+.045)][::-side])
    for xx, tip, sign in ((a,l,-1),(b,r,1)):
        core.side("Chalk",xx,0 if sign>0 else d,d if sign>0 else 0,h-.18,h)
        if ridge < 0:
            tri = [(xx,0,h),(xx,d,h),(xx,y,z)]
            core.face("Limewash",*tri[::sign])
            continue
        tri = [(xx,0,h),(xx,d,h),(tip,y,z)]
        core.face("Sky",*tri[::sign])
        for edge in (0,d):
            # Fold over both pitches, with a raised off-white crown.
            p,q = (xx,edge,h+.07),(tip,y,z+.07)
            dy = .31 if edge==0 else -.31
            inner = [(xx-sign*.22,edge,h+.012),(tip-sign*.22,y,z+.012)]
            # The two outer straps meet at the centre of the short slope.
            fraction = abs(dy)/y
            outer = [(xx,edge+dy,h+.012),
                     (tip+(xx-tip)*fraction,y,z-rise*fraction+.012)]
            for s,t in (inner,outer):
                cross = (q[0]-p[0])*(s[1]-p[1])-(q[1]-p[1])*(s[0]-p[0])
                mid.face("Cap",*([p,q,t,s] if cross>0 else [s,t,q,p]))
        count = round(d/.68)
        for i in range(1,count):
            yy = d*i/count
            t = (min(yy,d-yy)-.12)/y
            end = xx+(tip-xx)*t
            near.face("Fold",*[(xx,yy,h+.04),(xx,yy+.044,h),
                      (end,yy+.044,h+rise*t),(end,yy,h+rise*t+.04)][::sign])
    if ridge<0:
        mid.box("Cap",a,b,y-.12,y+.12,z-.04,z+.056)
    monitor(core,mid,near,x,y,z,abs(ridge)-.55,rise/y,style)


# Proportions of the clear front between end returns. Pairs of slim lights
# frame the wide shutter openings. Long wings have a separate stair pocket.
BAYS = {
    "twin": ((.08,.14,"light"),(.19,.39,"roll"),(.43,.49,"light"),
             (.52,.58,"light"),(.62,.82,"roll"),(.87,.93,"light")),
    "left": ((.06,.20,"stair"),(.25,.32,"vent"),(.40,.45,"light"),
             (.49,.65,"roll"),(.70,.76,"light"),(.80,.95,"roll")),
    "shop": ((.07,.23,"roll"),(.26,.42,"roll"),(.48,.55,"vent"),
             (.61,.68,"vent"),(.72,.77,"light"),(.81,.95,"stair")),
    "high": ((.05,.16,"stair"),(.21,.27,"vent"),(.33,.47,"roll"),
             (.52,.66,"roll"),(.72,.78,"vent"),(.82,.95,"roll")),
}
BAYS["right"] = tuple((1-b,1-a,kind) for a,b,kind in reversed(BAYS["left"]))
# Keep the last pair clear of the near corner of w1008242877.
END_SHOP = ((.028,.172,"roll"),(.204,.347,"roll"),*BAYS["shop"][2:])


def opening(core, a, b, y, inset, low, high, finish):
    """Cut back to an opaque leaf, with four real reveals. Positive inset faces front."""
    end = y+inset
    l,r = (a,b) if inset>0 else (b,a)
    core.side("Reveal",l,y,end,low,high)
    core.side("Reveal",r,end,y,low,high)
    core.shelf("Soffit",r,l,y,end,high)
    if low > SLAB:
        core.shelf("Sill",l,r,y,end,low)
    core.panel(finish,l,r,end,low,high)


def stair(core, mid, near, a, b, y, high):
    """Three steps within the bay lead to a recessed landing and transom."""
    end = y+1.86
    low = SLAB+.51
    core.side("Soffit",a,y,end,SLAB,high)
    core.side("Soffit",b,end,y,SLAB,high)
    core.shelf("Reveal",b,a,y,end,high)
    core.panel("Night",a,b,end,low,high)
    start = y-.44
    for i in range(3):
        u = start+i*.32
        v = u+.32 if i<2 else end
        h = SLAB+(i+1)*.17
        core.panel("Reveal",a,b,u,h-.17,h)
        core.shelf("Sill",a,b,u,v,h)
        if u<y:
            core.side("Sill",a,min(v,y),u,SLAB,h)
            core.side("Sill",b,u,min(v,y),SLAB,h)
        near.shelf("Safety",a+.08,b-.08,u+.015,u+.064,h+.008)
    x = (a+b)/2
    lintel = low+2.22
    mid.panel("Slate",x-.64,x+.64,end-.04,low,lintel)
    mid.box("Aluminium",a,b,end-.105,end,lintel,lintel+.09)
    for xx in (x-.68,x+.68):
        mid.jamb("Aluminium",xx-.041,xx+.041,end-.099,end,low,lintel)
    near.panel("Teal",x-.44,x+.44,end-.056,low+.86,lintel-.18)
    near.box("Cap",x+.47,x+.50,end-.146,end-.04,low+.91,low+1.31)
    for xx in (a+.115,b-.115):
        # Square rails pitched between the outer and landing posts.
        u,v = start+.12, start+.76
        for yy,h in ((u,low-.34),(v,low),(end-.32,low)):
            mid.box("Aluminium",xx-.026,xx+.026,yy-.026,yy+.026,h,h+.95)
        mid.box("Cap",xx-.032,xx+.032,v,end-.26,low+.91,low+.97)
        for sign in (-1,1):
            at = xx+sign*.032
            mid.face("Cap", *[(at,u,low+.57),(at,v,low+.91),
                              (at,v,low+.97),(at,u,low+.63)][::sign])
        for dz in (.57,.63):
            mid.face("Cap",*[(xx-.032,u,low+dz),(xx+.032,u,low+dz),
                             (xx+.032,v,low+dz+.34),(xx-.032,v,low+dz+.34)]
                     [::1 if dz>.6 else -1])
        mid.panel("Cap",xx-.032,xx+.032,u,low+.57,low+.63)
    mid.box("Ink",a-.11,b+.11,y-.37,y+.08,high+.01,high+.16)
    near.box("Opal",x-.38,x+.38,y+.38,y+.54,high-.055,high)


def louvres(mid, near, a, b, y, low, top, sign=-1):
    """Shaded fins and projecting lower sill, also on the basin side."""
    l,r = (a,b) if sign<0 else (b,a)
    for i in range(7):
        z = low+(.5+i)*(top-low)/7
        near.face("Vent",(l,y-sign*.05,z-.06),(r,y-sign*.05,z-.06),
                  (r,y-sign*.24,z+.075),(l,y-sign*.24,z+.075))
    mid.box("Aluminium",a-.07,b+.07,y-.14,y+.14,low-.092,low-.009)
    u,v = sorted((y,y+sign*.52))
    mid.box("Pewter",a-.12,b+.12,u,v,top,top+.08)
    near.panel("Cap",l,r,y+sign*.52,top-.12,top)


def front(core, mid, near, a, b, y, h, bays):
    span = b-a
    last = a
    for i,(s,t,kind) in enumerate(bays):
        l, r = a+span*s, a+span*t
        core.panel("Limewash",last,l,y,SLAB,h)
        mid.panel("Sill",last,l,y-.014,SLAB,.31)
        last = r
        top = h-.85
        if kind == "stair":
            top = min(top,3.62)
            stair(core,mid,near,l,r,y,top)
        elif kind == "roll":
            end = y+.46
            opening(core,l,r,y,.46,SLAB,top,"Slate" if i%2 else "Pewter")
            for xx in (l,r):
                mid.jamb("Aluminium",xx-.045,xx+.045,end-.16,end,SLAB,top)
            mid.panel("Shadow",l,r,end-.024,SLAB,SLAB+.12)
            for j in range(1,round((top-.22)/.162)):
                z = SLAB+.085+j*.162
                near.face("Pewter" if i%2 else "Slate",(l+.045,end-.046,z),
                          (r-.045,end-.046,z),(r-.045,end-.013,z+.039),
                          (l+.045,end-.013,z+.039))
        elif kind == "light":
            low = .34
            core.panel("Sill",l,r,y,SLAB,low)
            opening(core,l,r,y,.24,low,top,"Teal" if i%2 else "Night")
            mid.box("Sill",l-.048,r+.048,y-.13,y+.21,low-.105,low-.006)
            mid.panel("Transom",l,r,y+.22,top-.67,top)
            for z in (low+.86,top-.72):
                near.panel("Aluminium",l,r,y+.13,z,z+.052)
                near.shelf("Cap",l,r,y+.13,y+.24,z+.052)
                near.shelf("Slate",r,l,y+.13,y+.24,z)
            for xx in (l+.027,r-.027):
                near.panel("Cap",xx-.026,xx+.026,y+.125,low,top)
        else:
            low = top-1.31
            core.panel("Limewash",l,r,y,SLAB,low)
            opening(core,l,r,y,.29,low,top,"Shadow")
            louvres(mid,near,l,r,y,low,top)
        core.panel("Limewash",l,r,y,top,h)
    core.panel("Limewash",last,b,y,SLAB,h)
    mid.panel("Sill",last,b,y-.014,SLAB,.31)
    # Plain fascia, no lettering. Two small wall lights at the jambs.
    mid.box("Ink",a+.14*span,b-.14*span,y-.083,y+.012,h-.73,h-.37)
    for xx in (a+.46,b-.46):
        mid.box("Shadow",xx-.14,xx+.14,y-.215,y,h-.96,h-.81)
        near.box("Opal",xx-.095,xx+.095,y-.19,y-.08,h-1.035,h-.96)


def rear(core, mid, near, a, b, y, h, count):
    low,top = h-2.14,h-1.02
    core.panel("Limewash",b,a,y,SLAB,low)
    core.panel("Chalk",b,a,y,top,h)
    last = a
    for i in range(count):
        x = a+(b-a)*(i+1)/(count+1)
        l,r = x-1.05,x+1.05
        core.panel("Limewash",l,last,y,low,top)
        opening(core,l,r,y,-.29,low,top,"Shadow")
        louvres(mid,near,l,r,y,low,top,sign=1)
        last = r
    core.panel("Limewash",b,last,y,low,top)
    mid.panel("Sill",b,a,y+.015,SLAB,.38)


def ends(core, mid, near, a, b, y, back, h, outside):
    core.side("Limewash",a,back,y,SLAB,h)
    core.side("Limewash",b,y,back,SLAB,h)
    for xx,sign in ((a,-1),(b,1)):
        u,v = sorted((xx,xx+.125*sign))
        for yy in (y+.36,back-.36):
            mid.jamb("Aluminium",u,v,yy-.074,yy+.074,SLAB,h)
            mid.panel("Aluminium",v,u,yy+.074,SLAB,h)
            near.jamb("Slate",u-.018,v+.018,yy-.09,yy+.09,SLAB,.49)
            near.panel("Slate",v+.018,u-.018,yy+.09,SLAB,.49)
            near.shelf("Slate",u-.018,v+.018,yy-.09,yy+.09,.49)
        if (xx==a and not outside[0]) or (xx==b and not outside[1]):
            continue
        # Restrained end elevations with low plinth and a small yellow cover.
        p = xx+sign*.018
        near.side("Sill",p,y if sign>0 else back,back if sign>0 else y,SLAB,.34)
        yy = back-4.26
        mid.box("Safety",u,v,yy-.53,yy+.53,.35,1.49)
        near.box("Slate",u-.025,v+.025,yy-.55,yy+.55,1.49,1.56)
        near.box("Shadow",u-.053,v+.053,yy-.08,yy+.08,h-.81,h-.63)
        near.box("Opal",u-.045,v+.045,yy-.064,yy+.064,h-.88,h-.81)


def eaves(mid, near, a, b, d, h, rise, style):
    # End clips and straps below the drip edge. Short low cable only on the
    # long folds, below the peak. No perimeter rails inferred on the hips.
    for y in (.095,d-.095):
        mid.box("Aluminium",a+.07,b-.07,y-.066,y+.066,h-.27,h-.174)
        for x in (a+.56,b-.56):
            near.box("Cap",x-.06,x+.06,y-.083,y+.083,h-.315,h-.171)
    if style in ("high","shop"):
        y = d-2.8
        base = h+rise*2.8/(d/2)
        x = a+2.35
        for i in range(5):
            xx = x+i*1.84
            near.box("Slate",xx-.068,xx+.068,y-.068,y+.068,base-.05,base+.27)
        near.box("Cap",x,x+7.36,y-.019,y+.019,base+.237,base+.269)


def build_hall(group, key):
    f = Frame(key)
    kit.COLS[group].name = f"{group:02} {key} · naves"
    pad = Part(f,7,key+" · sealed footing")
    pad.box("Tank",0,f.length,0,f.depth,-f.grade,SLAB,"Sill")
    pad.finish()
    a = 0
    entries = []
    for i,(share,h,rise,ridge,style) in enumerate(HALLS[key]):
        b = a + f.length*share
        label = f"{key} {i+1} · "
        shell = Part(f,group,label+"bearing walls and bays")
        cap = Part(f,group,label+"folded roof and ridge")
        mid = Part(f,group,"Mid "+label+"flashings and window frames")
        near = Part(f,group,"Near "+label+"standing seams and fittings")
        # Plan edges constrain even the drip lines. Narrow joints between
        # wings separate unequal eaves over the common concrete base.
        start, stop = a+(.05 if i else 0), b-(.05 if i+1<len(HALLS[key]) else 0)
        left, right = start+.58, stop-.58
        y = {"twin":1.04,"left":1.35,"right":1.35,"shop":1.18,"high":1.62}[style]
        back = f.depth-(1.22 if style=="twin" else 1.06)
        ceiling = h-.18
        roof(cap,mid,near,start,stop,f.depth,h,rise,ridge,style)
        if i:
            # Catch the valley between unequal eaves, just below both lips.
            lip = min(h,HALLS[key][i-1][1])-.18
            cap.box("Slate",a-.15,a+.15,.015,f.depth-.015,lip-.12,lip+.015)
        eaves(mid,near,start,stop,f.depth,h,rise,style)
        bays = END_SHOP if key=="w818916842" and style=="shop" else BAYS[style]
        front(shell,mid,near,left,right,y,ceiling,bays)
        ends(shell,mid,near,left,right,y,back,ceiling,(i==0,i+1==len(HALLS[key])))
        rear(shell,mid,near,left,right,back,ceiling,2 if style=="twin" else 3)
        for part in (shell,cap,mid,near):
            part.finish()
        for s,t,kind in bays:
            x = left+(right-left)*(s+t)/2
            entries.append((x,y,kind,ceiling,(right-left)*(t-s)/2))
        a = b
    assert abs(a-f.length)<1e-6
    return f,entries


# Local approach limits in metres. Extend into the connecting ribbons for
# clipping below. The last court turns into the preceding one before the
# small buildings to its west. Stop the drive short of the shed at its toe.
COURTS = {
    # Start, end relative to hall length, walk depth, connecting ways
    "w516772994": (-2, 4, 1.65, ("w1286110505","w1286110506")),
    "w516772992": (-2, 0, 1.65, ("w605345827",)),
    "w516773004": (-12.5, 0, 1.65, ("w1313595193",)),
    "w516773000": (-2.8, 0, 1.65, ("w1313595189",)),
    "w516773013": (0, 7, 1.65, ("w1286110505",)),
    "w818916842": (-6, -15.8, 1.22, ()),
}


def surface(part, color, shape, height):
    for tri in sh.constrained_delaunay_triangles(shape).geoms:
        points = list(tri.exterior.coords)[:3]
        if not tri.exterior.is_ccw:
            points.reverse()
        part.face(color,*[(*p,height) for p in points])


def walk(key, f, entries, width, stop):
    """Cast rounded islands on either side of each inclined shutter cut."""
    part = kit.Part(7,key+" · yard walks and shutter drops")
    def pt(x,d,h):
        return (*f.yard(x,d),f.grade+h)

    def island(a,b):
        # Return a narrow cap down both sides, interrupted at every bay.
        radius = min(.62,(b-a)/2-.035)
        if b==f.length and stop<b:
            radius = min(radius,stop-a)
        assert radius>.16
        def outline(inset):
            r = radius-inset
            left = [(a+inset,0)]
            for i in range(5):
                theta = i*pi/8
                left.append((a+radius-r*cos(theta),width-radius+r*sin(theta)))
            return left+[(b-(x-a),d) for x,d in reversed(left)]
        rim,inner = outline(0),outline(.14)
        surface(part,"Walk",sh.Polygon([f.yard(*p) for p in inner]),f.grade+SLAB)
        for i,((p,q),(u,v)) in enumerate(zip(pairwise(rim),pairwise(inner))):
            part.face("Kerb",*[pt(*j,SLAB) for j in (p,q,v,u)])
            # Follow the inclined drops down to the driving surface. The
            # first corner of each cut starts flush with the footing.
            side = [pt(*p,SLAB)]
            for x,d in (p,q):
                outer = (a==0 and i<5) or (b==f.length and i>5) or (i==5 and p[0]>=stop)
                if outer or d>0:
                    side.append(pt(x,d,0 if outer else SLAB+(DRIVE-SLAB)*d/width))
            side.append(pt(*q,SLAB))
            part.face("Kerb",*side)
        return rim

    start = 0
    previous = None
    cuts = [(x-w-.105,x+w+.105) for x,_,kind,_,w in entries if kind=="roll"]
    for a,b in cuts + [(f.length,None)]:
        rim = island(start,a)
        if not previous:
            left = rim[5]
        if previous:
            # Both rounded ends bound the same flared ramp. The fan opens
            # into the lane at grade +5 cm, rising to +10 cm at the slab.
            border = rim[:6][::-1]+previous[6:][::-1]
            center = pt((previous[-1][0]+rim[0][0])/2,width,DRIVE)
            for p,q in pairwise(border):
                part.face("Drop",center,pt(*p,SLAB+(DRIVE-SLAB)*p[1]/width),
                          pt(*q,SLAB+(DRIVE-SLAB)*q[1]/width))
        previous,start = rim,b
    part.finish()
    return sh.LineString([f.yard(*left),f.yard(*rim[6])])


def yards(halls):
    def way(k):
        return [(e-X,Z-s) for e,s in PLAN["features"][k]["points"]]
    # Match the straight and curved pavement edges of cocolivias.network.
    # Carry the approach over its recessed gutter but yield all asphalt.
    ribbons = {k:sh.LineString(way(k)).buffer(PLAN["widths"][k]/2,
               cap_style="flat",quad_segs=5) for k in PLAN["regions"]["cocolivias"]["refs"]}
    roads = sh.union_all(list(ribbons.values()))
    obstacles = sh.union_all([sh.Polygon(way(k)) for k,row in PLAN["features"].items()
                              if "building" in row["tags"] or row["tags"].get("water")=="basin"])
    courts = {}
    for key,(start,extra,width,links) in COURTS.items():
        f,entries = halls[key]
        stop = f.length+extra
        walk_edge = walk(key,f,entries,width,stop)
        outer = width+8
        def patch(x0,x1,y0,y1):
            return sh.Polygon([f.yard(x,y) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
        # Ease free corners back towards the apron. Retain full width
        # at the last roll-up door and at both mapped through connections.
        outline = [(start,width),(stop,width)]
        if extra<=0:
            outline.extend([(stop,outer-1.4),(stop-.2,outer-.7),
                            (stop-.7,outer-.2),(stop-1.4,outer)])
        else:
            outline.append((stop,outer))
        if start==0:
            outline.extend([(1.4,outer),(.7,outer-.2),(.2,outer-.7),(0,outer-1.4)])
        else:
            outline.append((start,outer))
        mask = sh.Polygon([f.yard(*p) for p in outline])
        neighbor = roads if links else courts["w516773013"]
        lane = max(sh.get_parts(mask.difference(neighbor)),key=lambda p:p.area)
        courts[key] = lane
        for link in links or ("w516773013",):
            edge = ribbons[link] if links else neighbor
            assert lane.boundary.intersection(edge.buffer(.001)).length > 7, (key,link)
        site = lane.union(patch(0,f.length,0,width))
        assert site.intersection(obstacles).area < .0001, key
        assert site.intersection(roads).area < .0001, key
        for x,y in sh.get_coordinates(site):
            u,v = civil(X+x,Z-y)
            assert HARD[0]<u<HARD[1] and HARD[2]<v<-60 and deck(u)==f.grade, (key,u,v)
            assert v < -83 or site.distance(roads)>4  # clear of roadside kerbs

        base = kit.Part(7,key+" · yard service paving")
        paint = kit.Part(7,"Mid "+key+" · yard broken guide")
        seams = kit.Part(7,"Near "+key+" · yard saw cuts")
        h = f.grade+DRIVE
        mid = width+4
        # Slight differences between poured panels, with fine recessed-
        # colour joints confined to the close view.
        n = round((stop-start)/5.4)
        cuts = [start+(stop-start)*i/n for i in range(n+1)]
        colors = ("Court","Rubbed","Court","Patched","Court")
        for i,(a,b) in enumerate(pairwise(cuts)):
            for j,(y,z) in enumerate(((width,mid),(mid,outer))):
                tile = patch(a,b,y,z).intersection(lane)
                surface(base,colors[(i+3*j)%5],tile,h)
            if i:
                surface(seams,"Cut",patch(a-.014,a+.014,width,outer).intersection(lane),h+.005)
        for i in range(4,int(stop)-3,8):
            dash = patch(i,i+2.35,mid-.055,mid+.055)
            if lane.contains(dash) and dash.distance(neighbor)>2:
                surface(paint,"Guide",dash,h+.012)
        # Seat exposed pavement edges on the existing hardstand. Skip
        # the shared edges against asphalt, the adjacent court and walks.
        free = sh.orient_polygons(lane).boundary.difference(neighbor.union(walk_edge).buffer(.001))
        for run in sh.get_parts(free):
            for a,b in pairwise(run.coords):
                base.face("Cut",(*a,f.grade),(*b,f.grade),(*b,h),(*a,h))
        for part in (base,paint,seams):
            part.finish()


def check_hall(key, frame, entries):
    """Probe actual reopened geometry in Blender axes. All tests are local."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    parts = [obj for obj in kit.bpy.context.scene.objects if key in obj.name]
    points, faces, ceilings = [], [], []
    def local(x,y,z):
        e,s = frame.project(x,y)
        return Vector((e-X,Z-s,frame.grade+z))
    # Building vertices of all tiers must remain inside the pinned convex quad,
    # allowing only Blender's single-precision rounding in project metres.
    corners = [(e-X,Z-s) for e,s in frame.corners]
    for obj in parts:
        if " · yard " in obj.name:
            continue
        vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
        for i,(x,y) in enumerate(corners):
            u,v = corners[i-1]
            dx,dy = x-u,y-v
            assert min(dx*(p.y-v)-dy*(p.x-u) for p in vertices) >= -.0002*hypot(dx,dy), obj.name
    for prefix in ("","Mid ","Near "):
        for obj in parts:
            tier = next((s for s in ("Mid ","Near ") if obj.name.startswith(s)), "")
            if tier != prefix:
                continue
            mesh = obj.data
            assert not mesh.validate(), obj.name
            offset = len(points)
            points.extend(obj.matrix_world @ v.co for v in mesh.vertices)
            mesh.calc_loop_triangles()
            faces.extend(tuple(i+offset for i in t.vertices) for t in mesh.loop_triangles)
        tree = BVHTree.FromPolygons(points,faces,all_triangles=True)
        ceilings.append(max(p.z for p in points))
        assert min(p.z for p in points)==0
        # Check both edges of every wing, plus the transverse ridge line.
        start = 0
        for share,h,rise,ridge,style in HALLS[key]:
            stop = start+share*frame.length
            peak = h+rise+(.42+1.18 if style in ("high","shop") else .42+.91)
            crown = local((start+stop)/2,frame.depth/2,16)
            hit = tree.ray_cast(crown,(0,0,-1))[0]
            assert abs(hit.z-frame.grade-peak)<.006, (key,style,hit)
            for x in (start+.18,(start+stop)/2,stop-.18):
                for y in (.18,frame.depth/2,frame.depth-.18):
                    p,normal,_,_ = tree.ray_cast(local(x,y,16),(0,0,-1))
                    assert p and p.z >= frame.grade+h-.01 and normal.z>.2, (key,p,x,y)
                    p,normal,_,_ = tree.ray_cast(local(x,y,-frame.grade-1),(0,0,1))
                    assert p and abs(p.z)<.001 and normal.z<-.99
            # The roof and common footing fully cover each wing joint.
            if start:
                for y in (.18,frame.depth/2,frame.depth-.18):
                    p,normal,_,_ = tree.ray_cast(local(start,y,16),(0,0,-1))
                    assert p and p.z>frame.grade+4 and normal.z>.99
            start = stop
        # Rays pass through open returns before finding a recessed leaf.
        for x,y,kind,ceiling,w in entries:
            h = ceiling-1.505 if kind=="vent" else 1.88
            p = local(x,0,h)
            direction = (local(x,y,h)-p).normalized()
            hit,normal,_,length = tree.ray_cast(p,direction)
            if kind=="vent":
                assert hit and .045 < length-y < .30 and normal.dot(direction)<-.4
                continue
            inset = {"stair":1.86,"roll":.46,"light":.24}[kind]
            assert hit and normal.dot(direction)<-.98 and abs(length-y-inset)<.09, (key,kind,length)
            if kind in ("roll","stair"):
                width = COURTS[key][2]
                for xx in (x-w+.02,x,x+w-.02):
                    # Walk stays level to the first riser. Test each drop
                    # across its full width up to the jamb feet at all LODs.
                    toe = y+.295 if kind=="roll" else y-.45
                    for d in (-toe,-.01,.01,width*.5,width-.01):
                        rise = SLAB
                        if kind=="roll":
                            rise -= (SLAB-DRIVE)*max(0,d)/width
                        hit,n,_,_ = tree.ray_cast(local(xx,-d,.24),(0,0,-1))
                        assert hit and n.z>.998 and abs(hit.z-frame.grade-rise)<.002, (key,xx,d,hit)
                    if kind=="roll":
                        # First 30 mm of shutter and both metal tracks sit
                        # directly on the same bearing plane.
                        origin = local(xx,0,SLAB+.03)
                        hit,_,_,run = tree.ray_cast(origin,direction)
                        expected = .46 if not prefix else (.436 if xx==x else .30)
                        assert hit and abs(run-y-expected)<.01, (key,xx,run)
                        for d in (width+.04,width+.45):
                            hit,n,_,_ = tree.ray_cast(local(xx,-d,.24),(0,0,-1))
                            assert hit and n.z>.99 and DRIVE-.001<hit.z-frame.grade<DRIVE+.007
            if kind=="stair":
                for i in range(3):
                    yy = y-.44+.32*i+.16
                    hit,normal,_,_ = tree.ray_cast(local(x,yy,2),(0,0,-1))
                    assert hit and normal.z>.99 and abs(hit.z-frame.grade-SLAB-.17*(i+1))<.003
                hit = tree.ray_cast(local(x,y+1.25,2),(0,0,-1))[0]
                assert abs(hit.z-frame.grade-SLAB-.51)<.003
    assert max(ceilings)-min(ceilings)<.001


def print_views(halls):
    """Candidate cameras and targets in city east, south, absolute Y."""
    f,entries = halls["w516772992"]
    x,y,*_ = next(e for e in entries if e[2]=="stair")
    def report(label, eye, target):
        def xyz(p):
            return tuple(round(v,2) for v in (*f.project(*p[:2]),f.grade+p[2]))
        print(label,xyz(eye),"to",xyz(target))
    report("Stair", (x-3,-6,1.7), (x,y+1,1.83))
    report("Bays", (f.length+5,-17,2), (f.length-16,1,2.8))
    report("Roof", (f.length+19,-42,42), (f.length/2,f.depth/2,5))
    report("Shutters", (67,-6.4,1.7), (58.5,.45,1.05))
    report("Approach", (-3,-9,1.7), (11,-.6,1.25))
    f,_ = halls["w818916842"]
    report("Shared court", (25,-17,31), (8,-4,1))


def main():
    active()
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    assert set(REGION["refs"])==set(HALLS) and REGION["base"]==[X,Z]
    kit.BLEND,kit.GLB = HERE/"cocolinaves.blend", HERE/"cocolinaves.glb"
    kit.LAT,kit.LON,kit.ANGLE = 8.97-Z/110601, -79.52+X/109967, 0
    kit.TITLE,kit.CREDIT,kit.PALETTE = REGION["title"],CREDIT,COLORS
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = " | ".join(k+" v1" for k in HALLS)+" | "+PLAN["estimates"]
    scene["Origin"] = "Project zero | X east | Y north | Z up"
    scene["BaseMetres"] = 0.
    kit.COLS[7].name = "07 Continuous foundations and local paving"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active
                view.clip_end = 5000
                view.region_3d.view_location = (-60,258,31)
                view.region_3d.view_distance = 120
    halls = {k:build_hall(i,k) for i,k in enumerate(HALLS,1)}
    yards(halls)
    active()
    kit.save_reopen()
    geometry = list(kit.geometry())
    for key,(frame,entries) in halls.items():
        check_hall(key,frame,entries)
    print_views(halls)
    counts = [sum(level<=i for *_,level in geometry) for i in range(3)]
    assert 0 < counts[0] < counts[1] < counts[2]
    height = max(p[2] for tri,*_ in geometry for p in tri)
    print("TRIANGLES", *counts)
    print("PLACEMENT",json.dumps(dict(x=X,z=Z,groundM=0,heightM=round(height,4))))
    active()
    kit.export(geometry)


if __name__ == "__main__":
    main()
