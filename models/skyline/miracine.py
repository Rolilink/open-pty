# SPDX-License-Identifier: GPL-3.0-or-later
"""Miraflores visitor cinema exterior · Z3 #1578 · Blender 5.3.1.

Original art © Open PTY contributors, CC BY 4.0. Plan © OpenStreetMap
contributors, ODbL 1.0, https://www.openstreetmap.org/way/854961024/history/1
(2020-10-04, Panama extract 2026-12-26). Only building=yes is tagged.
Cinema identification, facade dimensions, stair layout and height are estimates.
Observations in the credited approach views, with older construction images
used only to interpret their date. The finished frontage shows
1. Split grid, rails and white rooftop volume from (-95,147).
2. Rounded return, deep porch and dark lobby from (-31,159).
3. NW panel proportions and rising walk from (-81,145).
Only observed forms informed this work. No photographic content or graphics.
SW and SE walls are schematic. The external approach stairs belong to the site.
"""
from math import cos, hypot, pi, sin
from pathlib import Path

from cinta_host import check, kit, Part

CENTRE = (-7760, -3005)
BASE, PAVEMENT, TOP = 6.50, 8.46, 32.30
FOOT = BASE - PAVEMENT
# Civil metres, u southeast and v northeast. Survey corner grades range
# from 6.641 to 7.860 m. Bury the foundation below the lowest return.
SCALE = hypot(1, 1.025)


def local(u, v):
    east = -7867.518 + (u + 1.025*v)/SCALE
    south = -2932.746 + (1.025*u - v)/SCALE
    return east - CENTRE[0], CENTRE[1] - south


class Civil(Part):
    """All authored heights are relative to the flush entrance."""
    def face(self, color, *points):
        super().face(color, *((*local(u, v), z - FOOT) for u, v, z in points))


PALETTE = {
    "Limestone": ("Paint", "ebe6d7"), "Porcelain": ("Paint", "f6f4e9"),
    "Cement": ("Concrete", "c2c3bc"), "Shadow": ("Concrete", "848f93"),
    "Paving": ("Concrete", "d4d0c4"), "Fascia": ("Paint", "d8e2e4"),
    "Alloy": ("Metal", "a7b8bf"), "Steel": ("Metal", "476072"),
    "Seal": ("Metal", "243946"), "Edge": ("Metal", "d6e1df"),
    "Marine": ("Glass", "39627f"), "Harbour": ("Glass", "497893"),
    "Sky": ("Glass", "5487a3"), "Haze": ("Glass", "618da6"),
    "Indigo": ("Glass", "263f60"), "Deep": ("Glass", "1b3146"),
    "Lobby": ("Glass", "254556"), "Transom": ("Glass", "365769"),
}


def shell():
    # Inset w854961024. Retain its NE indentation followed by the broad
    # bowed wall. Round the two convex turns inside the mapped chords.
    back = [(46.64,112.12), (47.55,140.1), (40.3,142.83),
            (39.3,143.12), (38.25,143.24), (30.3,143.34),
            (29.2,143.24), (28.1,142.93), (19.58,139.78)]
    sweep = [(1.25 + 3.1*cos(pi/2 + i*pi/28),
              137.18 + 3.1*sin(pi/2 + i*pi/28)) for i in range(15)]
    hall = Civil(1, "Auditorium | pale street bow and rounded NW return")
    hall.prism("Limestone", [(.52,113.32), *back, *sweep,
                             (-1.85,136.94), (.52,136.94)], FOOT,21.40)
    hall.finish()

    # Cut the lower edge up over the top flight to leave walking clearance.
    front = Civil(1, "NW reveals | deep stair cut and lobby soffit")
    front.box("Shadow", -1.10,.54, 113.56,122.60, 6.62,21.40)
    front.box("Shadow", -1.10,.54, 122.60,136.94, 4.65,21.40)
    front.box("Porcelain", -1.91,-1.08, 113.56,114.04, 6.62,21.40)
    front.box("Limestone", -1.97,-1.09, 135.04,135.83, 4.65,21.40)
    front.finish()

    roof = Civil(2, "Roof | pale overhang and setback box")
    # A small drip overhang keeps the silhouette within the survey and
    # avoids duplicating the triangulated cap of the auditorium.
    eave = [(u+.035,v+(.035 if v>130 else -.035)) for u,v in back]
    lip = [(u-.04,v+.04) for u,v in sweep]
    roof.prism("Porcelain", [(-2.02,113.49), *eave, *lip,
                             (-1.89,136.93), (-2.02,136.93)], 21.40,22.12,"Cement")
    roof.box("Porcelain", 5.85,25.45, 118.65,131.3, 22.12,TOP-PAVEMENT)
    roof.finish()
    cap = Civil(2, "Mid Roof | coping and edge shadow")
    cap.box("Fascia", 5.74,25.56, 118.54,131.41, 23.65,23.81)
    cap.box("Steel", -1.90,-1.72, 114.04,135.04, 21.28,21.41)
    cap.finish()
    rail = Civil(2, "Mid Roof | open perimeter guard")
    detail = Civil(2, "Near Roof | intermediate rails and stanchions")
    for u0,u1,v0,v1,n in [(-1.53,-1.53,114,136.45,18),
                          (-1.53,6,114,114,6), (-1.53,6,136.45,136.45,6)]:
        for part,z in [(rail,23.16),(detail,22.57),(detail,22.88)]:
            part.box("Alloy",u0-.037,u1+.037,v0-.037,v1+.037,z,z+.064)
        for i in range(0 if u0==u1 else 1,n+1):
            u,v = u0+(u1-u0)*i/n, v0+(v1-v0)*i/n
            part = rail if i%2==0 else detail
            part.box("Steel",u-.028,u+.028,v-.028,v+.028,22.12,23.17)
    rail.finish()
    detail.finish()


def glazing():
    # Looking in +u, higher v is photo left. The left glass bay projects
    # as a single broad panel. The right grid has narrower vertical lights.
    glass = Civil(3, "NW wall | projecting mirror and recessed side lights")
    glass.box("Marine", -3.32,-1.09, 128.24,135.04, 4.65,19.65)
    glass.box("Harbour", -1.28,-1.09, 128.24,135.04, 19.65,21.40)
    glass.box("Lobby", -1.20,-1.09, 135.83,136.94, 4.65,21.40)
    glass.box("Harbour", -1.28,-1.09, 122.60,128.24, 4.65,21.40)
    glass.box("Harbour", -1.28,-1.09, 114.04,122.60, 6.62,21.40)
    glass.finish()

    # The last dark light returns behind both the smooth auditorium
    # and the pale pier beside the projecting mirror. Leave the return
    # open to show its depth from the arrival lane.
    blade = Civil(3, "Mirror | entrance edge and recessed vertical bay")
    blade.box("Fascia", -2.07,-1.72,135.04,135.83,4.65,21.43)
    blade.box("Steel", -1.88,-1.18,135.82,135.88,4.65,21.39)
    blade.box("Seal", -1.855,-1.18,136.88,136.96,4.65,21.39)
    blade.box("Alloy", -2.03,-1.15,135.81,136.97,20.88,21.42)
    blade.box("Edge", -1.93,-1.15,135.82,136.97,4.61,4.78)
    blade.finish()
    jamb = Civil(3, "Mid Mirror | returned jamb profiles")
    for i in range(3):
        v = 135.10+i*.29
        jamb.box("Porcelain", -2.095,-2.06,v,v+.075,4.67,21.37)
    for z in (5.3,8.85,12.4,15.95,19.5):
        jamb.box("Steel", -1.37,-1.17,135.87,136.90,z-.028,z+.047)
    jamb.finish()

    grid = Civil(3, "Mid Mirror | proud perimeter and broad grid")
    panes = Civil(3, "Near Mirror | individual blue plates")
    for i in range(5):
        v = 128.24 + i*1.70
        grid.box("Seal", -3.445,-3.31, v-.032,v+.032, 4.65,19.65)
        if i==4:
            continue
        for j,shade in enumerate(("Deep","Marine","Harbour","Harbour","Sky","Sky")):
            z = 4.65+2.5*j
            panes.box(shade, -3.40,-3.31, v+.036,v+1.664, z+.031,z+2.469)
    for i in range(7):
        z = 4.65+2.5*i
        grid.box("Seal", -3.43,-3.32, 128.24,135.04, z-.026,z+.026)
    # An oblique approach view shows a second plane of glass facing
        # the road. Return the grid on both sides of the projecting box.
        for v in (128.24,135.04):
            grid.box("Seal",-3.35,-1.26,v-.035,v+.035,z-.026,z+.026)
    for i,shade in enumerate(("Deep","Marine","Harbour","Harbour","Sky","Sky")):
        z=4.65+i*2.5
        panes.box(shade,-3.315,-2.06,135.035,135.066,z+.031,z+2.469)
        panes.box(shade,-3.315,-1.32,128.214,128.25,z+.031,z+2.469)
    grid.box("Fascia", -3.53,-1.22, 128.13,135.08, 19.62,19.88)
    grid.box("Steel", -3.48,-1.48, 128.15,135.09, 4.64,4.77)
    grid.box("Seal", -3.29,-1.21, 128.27,135.01,19.88,19.93)
    for v in (128.24,129.94,131.64,133.34,134.98):
        grid.box("Steel", -1.35,-1.27, v-.03,v+.03, 19.86,21.40)
    panes.box("Steel", -1.34,-1.18, 136.32,136.37, 4.65,21.40)
    grid.finish()
    panes.finish()

    # Dark recesses stay behind the bright panes. The intermediate mesh
    # retains the deep lights and the larger module divisions.
    bays = Civil(4, "Mid Mosaic | recessed windows and primary mullions")
    panels = Civil(4, "Near Mosaic | staggered glazing and fine joints")
    dark = ({2,10,13}, {1,2,7,16}, {4,9,14}, {4,8,12,13,17},
            {3,8,12,14}, {2,6,9,15}, {0,5,6,12,15}, {2,6,10,14},
            {2,7,10,14,17}, {1,4,8,11,16})
    # Muted lower courses, then larger contiguous areas of sky-blue glass.
    tones = ("Marine","Harbour","Sky","Haze")
    courses = ("110010","101110","111121","211121","211221",
               "221222","222232","223222","222323","112222")
    for i in range(18):
        a,b = ((114.04,122.6) if i<11 else (122.6,128.24))
        span = (b-a)/(11 if i<11 else 7)
        v = a + (i if i<11 else i-11)*span
        low = 6.62 if i<11 else 4.65
        for j,row in enumerate(dark):
            z = 6.62 + j*1.478
            if i in row:
                bays.box("Indigo" if j>3 else "Deep", -1.34,-1.27,
                         v+.014,v+span-.014, z+.016,z+1.462)
            else:
                shade = tones[int(courses[j][i//3])]
                panels.box(shade, -1.46-.018*(i%3),-1.275,
                           v+.014,v+span-.014, z+.016,z+1.462)
        if i>=11:
            panels.box("Marine", -1.46,-1.27, v+.014,v+span-.014,4.67,6.60)
        if i in (3,7,11,14,17):
            bays.box("Steel", -1.54,-1.28, v-.03,v+.03,low,21.4)
    for i in range(1,10):
        z = 6.62 + i*1.478
        part = bays if i in (3,7,9) else panels
        part.box("Steel", -1.52,-1.29, 114.04,128.24, z-.024,z+.024)
    bays.finish()
    panels.finish()


def entrance():
    pad = Civil(5, "Entrance | flush forecourt and stair foot")
    pad.box("Cement", -2.30,.54, 125.50,135.70, FOOT,0,"Paving")
    pad.finish()
    lobby = Civil(5, "Entrance | glazed doors at u -1 and shopfront returns")
    lobby.box("Lobby", -1.00,.55, 127.50,132.30, 0,3.68)
    lobby.box("Deep", -.81,.56, 126.52,127.50, 0,3.69)
    lobby.box("Deep", -.81,.56, 132.30,135.57, 0,3.69)
    lobby.box("Limestone", -1.01,.54, 135.57,136.94, FOOT,4.65)
    lobby.finish()

    porch = Civil(5, "Porch | deep marquee and stair wing")
    porch.box("Fascia", -4.35,.53, 126.40,135.64, 3.68,4.65)
    porch.box("Porcelain", -4.11,.54, 123.38,126.40, 3.68,3.89)
    porch.box("Shadow", -.65,.56, 123.38,126.40, 3.89,4.65)
    for v in (126.75,134.99):
        porch.box("Porcelain", -2.20,-1.78, v-.20,v+.20,0,3.68)
    # Continuous folded fascia turns back to the post. A separate dark
    # lower trim and broad sill distinguish the door from the glass above.
    porch.box("Steel", -4.38,-4.32,126.38,135.68,3.71,4.29)
    porch.box("Porcelain", -4.45,-4.29,126.36,135.73,4.29,4.67)
    porch.box("Alloy", -4.44,-1.10,135.61,135.74,3.67,4.66)
    porch.box("Edge", -4.46,-1.04,135.72,135.78,4.29,4.67)
    porch.box("Steel", -4.40,-1.05,135.72,135.77,3.70,4.28)
    porch.box("Steel", -1.27,-.96,127.30,132.48,3.21,3.68)
    for v in (127.30,132.37):
        porch.box("Steel", -1.27,-.78,v,v+.115,0,3.68)
    porch.finish()

    frames = Civil(5, "Entrance | paired doors and transom")
    frames.box("Transom", -1.04,-.98,127.50,132.30,2.55,3.65)
    frames.box("Alloy", -1.12,-.97,127.47,132.33,2.46,2.58)
    for i in range(5):
        v = 127.5+i*1.20
        w = .065 if i%2==0 else .038
        frames.box("Alloy", -1.09,-.99,v-w,v+w,0,3.67)
    frames.finish()
    frames = Civil(5, "Mid Entrance | side lights and low window bases")
    for a,b,n in [(126.52,127.50,1),(132.30,135.57,3)]:
        frames.box("Cement", -.95,-.80, a,b,0,.42)
        frames.box("Alloy", -.90,-.79, a,b,2.56,2.62)
        for i in range(n+1):
            v = a+(b-a)*i/n
            frames.box("Alloy", -.91,-.80, v-.03,v+.03,.41,3.68)
    frames.finish()

    fittings = Civil(5, "Near Doors | pulls, kick plates and transom beads")
    for i in range(4):
        v = 127.5 + i*1.2
        fittings.box("Edge", -1.045,-.99, v+.055,v+1.145,.015,.17)
        fittings.box("Steel", -1.06,-.99, v+.05,v+1.15,2.38,2.46)
        fittings.box("Alloy", -1.07,-1.03, v+.58,v+.62,2.56,3.68)
        p = v + (.16 if i%2 else 1.04)
        fittings.box("Edge", -1.155,-1.114,p-.024,p+.024,.79,1.55)
        for z in (.86,1.45):
            fittings.box("Alloy", -1.14,-.99,p-.019,p+.019,z,z+.048)
    fittings.finish()
    soffit = Civil(5, "Near Porch | recessed soffit, beams and drip edge")
    soffit.box("Shadow", -4.21,-.94,126.47,135.57,3.59,3.69)
    soffit.box("Edge", -4.36,-4.20,126.39,135.65,3.55,3.71)
    for i in range(11):
        v = 126.66+i*.87
        soffit.box("Alloy", -4.23,-1.07,v-.025,v+.025,3.55,3.60)
    for v in (126.75,134.99):
        soffit.box("Fascia", -4.19,-.85,v-.11,v+.11,3.42,3.60)
        soffit.box("Cement", -2.23,-1.75,v-.23,v+.23,0,.25)
    for i in range(6):
        v = 127.29+i*1.36
        soffit.box("Deep", -4.4,-4.36,v-.56,v+.56,3.765,4.235)
        soffit.box("Porcelain", -2.97,-2.31,v-.085,v+.085,3.535,3.61)
    soffit.finish()


PROFILE = [(113.55,116.5,3.96,3.96,3), (116.5,120.1,3.96,1.98,4),
           (120.1,121.9,1.98,1.98,2), (121.9,125.5,1.98,0,4)]


def slope(part, color, a, b, v0, v1, z0, z1, height, solid=False):
    """Extrude an inclined rail or cheek with vertical end cuts."""
    ring = [(a,v0,z0),(b,v0,z0),(b,v1,z1),(a,v1,z1)]
    top = [(u,v,z+height) for u,v,z in ring]
    if solid:
        ring = [(u,v,FOOT) for u,v,z in ring]
    part.face(color,*reversed(ring))
    part.face(color,*top)
    for i in range(4):
        if (i==1 and v0!=113.55) or (i==3 and v1!=125.5):
            continue
        part.face(color,ring[i-1],ring[i],top[i],top[i-1])


def steps():
    # Short inferred stair within the NW reveal only. Stop at the SW
    # service edge. No connection or rise is assumed for the mapped stairs.
    stair = Civil(6, "Stair | flights, intermediate and open upper landing")
    stair.box("Cement", -2.22,.48,113.55,116.50,FOOT,3.96,"Paving")
    stair.box("Cement", -2.22,.48,120.10,121.90,FOOT,1.98,"Paving")
    cheeks = Civil(6, "Stair | sloped parapets")
    nosing = Civil(6, "Near Stair | tread edges")
    hand = Civil(6, "Mid Stair | open handrails")
    bars = Civil(6, "Near Stair | handrail infill")
    for v,h in [(125.5,0),(120.1,1.98)]:
        # Exposed risers face +v. Continuous masonry behind the cheeks.
        stair.box("Shadow", -2.23,.47,v-3.60,v,FOOT,h)
        for i in range(12):
            y,z = v-i*.30,h+i*.165
            stair.face("Cement",(-2.24,y,z),(-2.24,y,z+.165),
                       (.48,y,z+.165),(.48,y,z))
            stair.face("Paving",(-2.24,y,z+.165),(-2.24,y-.30,z+.165),
                       (.48,y-.30,z+.165),(.48,y,z+.165))
            nosing.box("Alloy", -2.16,.37,y-.043,y+.008,z+.144,z+.172)
    for v0,v1,h0,h1,n in PROFILE:
        for a,b in [(-2.30,-2.12),(.34,.53)]:
            slope(cheeks,"Limestone",a,b,v0,v1,h0,h1,.43,solid=True)
        for u in (-2.21,.425):
            for part,z in [(hand,1.04),(bars,.68),(bars,.86)]:
                slope(part,"Steel",u-.033,u+.033,v0,v1,h0+z,h1+z,.055)
            for i in range(n+int(v1==125.5)):
                v = v0+(v1-v0)*i/n
                h = h0+(h1-h0)*i/n
                hand.box("Steel", u-.031,u+.031,v-.03,v+.03,h+.42,h+1.055)
    for part in (stair,cheeks,nosing,hand,bars):
        part.finish()


def service_edge():
    # The plain lower wall behind the high landing is recessed relative
    # to both the slab and the upper grid. Keep the landing mouth open.
    edge = Civil(7, "Mid Service edge | shadow line and landing soffit")
    edge.box("Fascia", -1.86,.51,113.57,122.60,6.47,6.64)
    edge.box("Steel", -1.67,.51,113.63,122.55,6.39,6.48)
    edge.finish()
    trim = Civil(7, "Near Service edge | stair wall trim")
    for v0,v1,h0,h1,_ in PROFILE:
        slope(trim,"Cement",.48,.54,v0,v1,h0+.43,h1+.43,.12)
    trim.finish()


def build():
    check()
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    kit.BLEND = Path(__file__).resolve().with_suffix(".blend")
    kit.GLB = kit.BLEND.with_suffix(".glb")
    kit.TITLE = "Miraflores | visitor cinema"
    kit.CREDIT = ("Original art © Open PTY contributors CC BY 4.0. "
                  "Plan w854961024 v1 © OpenStreetMap contributors ODbL 1.0. "
                  "See miracine.sources.json.")
    kit.LAT,kit.LON = 8.97-CENTRE[1]/110601,-79.52+CENTRE[0]/109967
    kit.ANGLE = 0
    kit.PALETTE = PALETTE
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = ("w854961024 v1 | interpreted cinema | estimated heights, "
                       "return, service stair and hidden walls | landing 8.46 m")
    scene["Origin"] = "-7760 east, -3005 south | X east | Y north | Z up"
    scene["BaseMetres"] = BASE
    scene["Primary OSM feature"] = "w854961024"
    for i,title in enumerate(("Envelope","Roof","Mirror","Mosaic","Entrance",
                              "Stair","Service edge"),1):
        kit.COLS[i].name = f"{i:02} {title}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,12),65
    shell()
    glazing()
    entrance()
    steps()
    service_edge()
    check()
    kit.save_reopen()
    mesh = list(kit.geometry())
    counts = [sum(lod<=i for *_,lod in mesh) for i in range(3)]
    print("TRIANGLES far/mid/near",counts)
    assert 0 < counts[0] < counts[1] < counts[2]
    assert all(n<=limit for n,limit in zip(counts,(1000,5000,20000)))
    for tier in range(3):
        heights = [p[2] for tri,_,_,lod in mesh if lod<=tier for p in tri]
        assert min(heights)==0 and abs(max(heights)+BASE-TOP)<.001
    check()
    kit.export(mesh)
    print("PLACEMENT",CENTRE,"groundM",BASE,"heightM",round(TOP-BASE,2))


if __name__=="__main__":
    build()
