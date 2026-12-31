"""San Francisco retail landmarks and pedestrian link. All heights in metres."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, hypot, pi, sin

from shapely import Polygon, box
from shapely.ops import orient

from block_small import edges
from block_towers import inset, shelf, street_piers
from centro_blender import make_poly, pieces


def bridge(b, poly, h):
    # A footway connection crosses the street. No street-level infill. The
    # 4.5 m undercroft is illustrative, not navigation or engineering data.
    low = 4.5
    assert h > low+1
    shelf(b, poly, low, low+.36, 7, True)
    for a, c in edges(poly):
        length = hypot(c[0]-a[0], c[1]-a[1])
        if length < 4:
            continue
        b.trim([*a,*c], 0, length, low+.36, low+.65, -.12, 2)
        b.trim([*a,*c], 0, length, h-.11, h, -.11, 6)
        n = round(length/1.74)
        for i in range(n+1):
            u = .07+(length-.14)*i/n
            b.trim([*a,*c], u-.06, u+.06, low+.65, h-.11, -.09, 6)
    return low


def arcade(b, poly, sill, recess, gap, width, color=3):
    store = inset(poly, recess)
    b.perimeter(store, 0, sill, color)
    street_piers(b, store, 0, sill, gap, width, recess-.09, 2)


def center_roof(b, poly, floor, peak):
    # The exact OSM roof polygon owns the drum. The part has no measured
    # profile. Fit the glass shell to its interior and leave the notch clear.
    drum = make_poly(b.row["parts"]["w1553065144"]["shapes"][0])
    assert poly.buffer(.025).covers(drum)
    shelf(b, drum, floor, floor+1.35, 7)
    center = (927, -906.4)
    n, steps = 32, 7

    def node(i, j):
        u, v = i*pi*2/n, j*pi/(2*steps)
        return (center[0]+24*cos(v)*cos(u), center[1]+13.2*cos(v)*sin(u),
                floor+1.35+(peak-floor-1.35)*sin(v))

    assert drum.covers(Polygon([node(i,0)[:2] for i in range(n)]))
    for i in range(n):
        for j in range(steps):
            points = [node(i,j), node(i,j+1)]
            if j+1 < steps:
                points.append(node(i+1,j+1))
            points.append(node(i+1,j))
            b.face(3 if i % 4 else 5, points)


def build_retail(b, poly, h, basis, floors):
    """Return the individual envelope and, at Pacific Center, its roof part."""
    k = b.ref
    poly = orient(poly, sign=1)
    if k == "w146818755":  # Multiplaza
        arcade(b, poly, 3.85, 1.74, 10, .84, 6)
        shade = inset(poly, .88)
        shelf(b, poly, 3.85, 4.25, 5, True)
        b.perimeter(shade, 4.25, h-.7, 7)
        # Screen only the long west and north returns. Break up the outer
        # wall with the opaque volumes between the banks of fins.
        for a,c in edges(shade):
            length = hypot(c[0]-a[0],c[1]-a[1])
            if length < 30 or min(a[0],c[0]) > 1020:
                continue
            b.trim([*a,*c], 4, length-4, 4.65, h-.86, .16, 3)
            count = round((length-8)/1.25)
            for j in range(count+1):
                u = 4+(length-8)*j/count
                b.trim([*a,*c],u-.19,u+.19,4.49,h-.78,.83,2)
        shelf(b,poly,h-.7,h,2,True)
    elif k == "w1377224638":  # Panafoto annex
        arcade(b,poly,3.85,1.14,5.8,.38)
        shelf(b,poly,3.85,4.36,5,True)
        shelf(b,inset(poly,.34),4.36,h,7)
    elif k == "w386397769":  # City Plaza
        arcade(b,poly,4.4,2.13,6.8,.42,6)
        shelf(b,poly,4.4,4.96,2,True)
        shelf(b,inset(poly,.25),4.96,h-.26,5)
        shelf(b,poly,h-.26,h,2,True)
    elif k == "w386541519":  # Multimall
        arcade(b,poly,3.4,.93,4.25,.23)
        shelf(b,poly,3.4,4.55,5,True)
        panel = inset(poly,.42)
        b.perimeter(panel,4.55,h-.49,3)
        street_piers(b,panel,4.55,h-.49,4.85,1.55,.3,7)
        shelf(b,poly,h-.49,h,7,True)
    elif k == "w497988757":  # Street Mall
        arcade(b,poly,3.86,1.42,5.4,.67)
        shelf(b,poly,3.86,4.7,7,True)
        core = inset(poly,.71)
        b.perimeter(core,4.7,h,6)
        street_piers(b,core,4.7,h,5.7,.57,.65,7)
        for i in range(9):
            level = 4.7+(h-4.7)*(i+1)/9
            shelf(b,poly,level-.54,level,7,True)
    elif k == "w660474471":  # Bal Harbour
        arcade(b,poly,3.02,1.9,5.3,.39)
        shelf(b,poly,3.02,3.72,5,True)
        arcade_floor = inset(poly,1.68)
        b.perimeter(arcade_floor,3.72,h-1.1,3)
        street_piers(b,arcade_floor,3.72,h-1.1,4.8,.34,1.5,2)
        shelf(b,poly,h-1.1,h-.55,7,True)
        shelf(b,inset(poly,1.03),h-.55,h,2)
        # Shallow barrel cover at the middle arrival. Span is conjectural.
        for j in range(12):
            def pt(i,z):
                return 603+5.5*cos(i*pi/12),z,3.73+1.38*sin(i*pi/12)
            b.face(5,[pt(j,-777.8),pt(j,-779),pt(j+1,-779),pt(j+1,-777.8)])
    elif k == "w1313851590":  # Pacific Center
        plate = inset(poly,.17,6.35)
        glazing = inset(poly,1.84,7.42)
        b.perimeter(glazing,0,11.8,3)
        street_piers(b,glazing,0,11.8,2.16,.26,1.28,2)
        shelf(b,plate,11.8,13.21,7,True)
        b.perimeter(glazing,13.21,16.92,6)
        shelf(b,plate,16.92,18.85,2,True)
        # The western finned block is distinct from the separate Residence
        # Inn building. Do not extrapolate its height across the mall.
        wing = max(pieces(poly.intersection(box(863,-954,898,-871))),key=lambda p:p.area)
        fins = inset(wing,1.12,13.9)
        b.perimeter(fins,18.85,30.4,3)
        street_piers(b,fins,18.85,30.4,1.61,.53,1.06,2)
        shelf(b,inset(wing,.25,13.6),30.4,31,7,True)
        b.groups.append([k,31,basis,0,floors,len(b.faces)])
        center_roof(b,poly,18.85,h)
        b.groups.append(["w1553065144",h,basis,18.85,None,len(b.faces)])
        return
    else:
        raise ValueError((k,"missing retail landmark"))
    b.groups.append([k,h,basis,0,floors,len(b.faces)])



def campus(b, poly, h):
    """Individual campus exteriors. Unseen walls retain the surveyed ring."""
    if b.ref == "w611279182":
        # The rounded ochre enclosure beside the hall has light inset windows.
        ledge = inset(poly,.2,1.44)
        core = inset(poly,.68,1.16)
        b.perimeter(core,0,h,7)
        street_piers(b,core,0,h,7.4,.79,.65,5)
        for i in range(3):
            y = i*h/3
            for a,c in edges(core):
                run = hypot(a[0]-c[0],a[1]-c[1])
                if run < 4:
                    continue
                n = max(1,round(run/7.4))
                for j in range(n):
                    b.trim([*a,*c],j*run/n+.88,(j+1)*run/n-.88,y+.91,y+2.49,.075,3)
            shelf(b,ledge,y+2.92,y+3.2,2,True)
    elif b.ref == "w611280635":
        # Training center. No direct sightline through the adjoining campus.
        # Preserve the 2-level tag with a recessed eave and a narrow cornice.
        panel = inset(poly,.34)
        b.perimeter(panel,0,h-.39,0)
        shelf(b,poly,h-.39,h,7,True)
        street_piers(b,panel,0,h-.39,6.1,.42,.29,2)
    elif b.ref == "w1286594654":
        # Only a blocked, distant view. Limit detail to a roof-edge return.
        b.perimeter(poly,0,h-.66,7)
        b.perimeter(inset(poly,.38),h-.66,h-.21,6)
        b.roof(poly,h-.66,7)
        shelf(b,poly,h-.21,h,2,True)
    else:
        raise ValueError(b.ref)
