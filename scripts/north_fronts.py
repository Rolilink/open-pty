"""Photo-directed relief for individual northern Centro street frontages.

Cut glazing and delivery bays inward from a mapped edge. No sign art,
texture or guessed floor count is needed to make its depth visible.
"""
# SPDX-License-Identifier: CC0-1.0
from math import hypot
from shapely import Polygon, set_precision
from block_small import edges, shade


def colonnade(b, wall, poly, top, levels, form):
    (x, z), (a, c) = wall
    length = hypot(a-x, c-z)
    if length < 3.4 or top < 2.28:
        return False
    u, v = (a-x)/length, (c-z)/length

    def xy(at, depth):
        return x+u*at-v*depth, z+v*at+u*depth

    margin = min(.71, length*.09)
    width = length-2*margin
    depth = min(width*.14, b.observed.get("depth", 1.32))
    p, q = xy(margin, 0), xy(length-margin, 0)
    while depth >= .25:
        r, s = xy(margin, depth), xy(length-margin, depth)
        if poly.covers(Polygon([p, q, s, r])):
            break
        depth *= .65
    else:
        return False
    b.wall(x, z, *p, 0, top, 7)
    b.wall(*q, a, c, 0, top, 7)
    b.wall(*p, *r, 0, top, 2)
    b.wall(*s, *q, 0, top, 2)
    back = (*r, *s)

    def course(lo, hi, reach, color, *, cap=True):
        a, c = xy(margin, depth*(1-reach)), xy(length-margin, depth*(1-reach))
        b.wall(*a, *c, lo, hi, color)
        b.face(4, [(*t,lo) for t in (a, c, s, r)])
        if cap and hi < top-.001:
            b.face(color, [(*t,hi) for t in (r, s, c, a)])

    # The warm pier rhythm and the dark recessed ribbons are separate faces.
    divisions = b.observed.get("bays") or min(23, max(2, round(width/4.8)))
    step = width/divisions
    column = min(step*.14, b.observed.get("pier", .17))
    repeated = form in ("porch", "band", "loggia", "arcade")
    rows = max(1, int(levels or 1)) if repeated else 1
    if form in ("store","service","market","workshop"):
        apron = top*.57 if top < 4 else min(top*.62, 3.48)
        # Roll-up shutters sit behind the plinth and under a projecting lip.
        b.wall(*back, 0, apron, 6)
        for j in range(divisions):
            lo, hi = step*j, step*(j+1)
            color = 3 if j in b.observed.get("glassBays", []) else 7
            b.trim(back, lo+.09, hi-.09, .045, apron-.06, depth*.17, color)
            if color != 3:
                for n in range(1, 7):
                    y = n*apron/7
                    b.trim(back, lo+.11, hi-.11, y, y+.031, depth*.206, 4)
            if j:
                b.trim(back, lo-column, lo+column, 0, apron, depth*.88, 2)
        course(apron-.06, apron+(.22 if form == "workshop" else .14), 1, 5)
        b.wall(*back, apron, top, 7)
        if top-apron > 1.26:
            edge = apron+.23
            end = top-.35
            course(edge, end, .82, 7)
            if form in ("service","store"):
                course(edge+.18, end-.09, .85, 3)
                for n in range(1, divisions):
                    x0 = n*step
                    b.trim(back,x0-.052,x0+.052,edge+.17,end-.071,depth*.93,5)
            elif form == "workshop":
                course(edge+.07, end-.04, .94, 5)
                for n in range(1, divisions*3):
                    x0 = n*step/3
                    b.trim(back,x0-.032,x0+.032,edge+.035,end-.01,depth*.92,4)
        course(top-.22, top, 1, 5)
        return True
    for i in range(rows):
        base, ceiling = top*i/rows, top*(i+1)/rows
        height = ceiling-base
        throat = min(.24, height*.12)
        sill = 0 if i==0 else min(.89, height*.26)
        b.wall(*back, base, ceiling, 6 if i==0 else 3)
        course(ceiling-throat, ceiling, 1, 2, cap=form != 'loggia')
        if sill and form == "loggia":
            course(base, base+.11, 1, 2)
            for at in (.17, .50, 1):
                course(base+at*sill, base+at*sill+.055, .976, 5)
            for n in range(1, divisions*4):
                u0 = step*n/4
                b.trim(back,u0-.031,u0+.031,base+.08,base+sill+.035,depth*.98,5)
        elif sill:
            course(base, base+sill, .965, 5)
            course(base+sill, base+sill+.08, .99, 2)
        elif form == "porch":
            course(ceiling-2*throat, ceiling-throat, 1, 5, cap=False)
            course(0, .23, .84, 7)
        for j in range(divisions):
            lo, hi = j*step, (j+1)*step
            if j:
                b.trim(back, lo-column, lo+column, base, ceiling-throat, depth*.93, 7)
            if form in ("loggia","porch") and i and j%3==0:
                b.trim(back, lo+column, hi-column, base+sill, ceiling-throat, depth*.43, 7)
            elif form != "arcade":
                middle = lo+step*.52
                b.trim(back, middle-.044, middle+.044, base, ceiling-throat, depth*.25, 5)
        if not i and form == "band" and ceiling > 2.25:
            course(ceiling-.73, ceiling-.49, .86, 5)
    return True


def frontage(b, poly, height, levels, tags):
    form = b.observed["front"]
    if form == "canopy":
        shade(b,poly,height,0,rim=5)
        return
    top = b.roof_profile([poly], tags.get("roof:shape"), height, True, tags)
    x, z = b.row["street"]

    def rank(pair):
        (x0, z0), (x1, z1) = pair
        u, v = x1-x0, z1-z0
        dx, dz = x-(x0+x1)*.5, z-(z0+z1)*.5
        width, dist = hypot(u,v), hypot(dx,dz)
        front = (dx*v-dz*u)/max(.001, width*dist)
        return (1+front)**2*min(32,width)**.69/(dist+10)

    shell = set_precision(poly,0).buffer(.003)
    done = False
    for pair in sorted(edges(poly), key=rank, reverse=True):
        if not done and colonnade(b,pair,shell,top,levels,form):
            done = True
            continue
        # Carry the visible plinth around the return. Blind walls at the
        # rear stay plain unless the register supports additional relief.
        if top > 3.0:
            b.wall(*pair[0],*pair[1],0,.37,5)
            b.wall(*pair[0],*pair[1],.37,top-.23,7)
            b.wall(*pair[0],*pair[1],top-.23,top,2)
        else:
            b.wall(*pair[0],*pair[1],0,top,7)
    if not done:
        raise ValueError((b.ref, "No clear street frontage"))
