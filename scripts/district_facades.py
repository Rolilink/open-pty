"""Cut street-facing voids on the specific edges visible in reviewed captures.

Band counts are design intervals unless the source has an explicit level count.
Everything, including overhangs and pillars, stays inside the source polygon.
"""
# SPDX-License-Identifier: CC0-1.0
from math import hypot

from shapely import Polygon, set_precision


def relief(b, poly, height, levels, tags, walls, key):
    cfg = b.observed if key == b.ref else b.observed["wings"][key]
    if tags.get("roof:colour")=="#fefffe":
        b.palette[1] = 0xfefffe
    style = cfg["relief"]
    top = b.roof_profile([poly], tags.get("roof:shape") or cfg.get("roofForm"),
                         height, True, tags)
    street = cfg["frontAt"]
    shell = set_precision(poly, 0).buffer(.002)
    used = set()
    for x0, z0, x1, z1, bottom, ceiling in walls:
        start, end = (x0, z0), (x1, z1)
        if bottom:
            b.wall(*start, *end, bottom, min(top, ceiling), 7)
            continue
        x, z = start
        dx, dz = end[0]-x, end[1]-z
        width = hypot(dx, dz)
        match = next((i for i, (a, c) in enumerate(street)
                      if hypot(x+dx*.5-a, z+dz*.5-c) < .98), None)
        if match is None:
            b.wall(*start, *end, 0, .38, 2)
            b.wall(*start, *end, .38, top-.24, 7)
            b.wall(*start, *end, top-.24, top, 2)
            continue
        if match in used or width < 3.4 or top < 2.75:
            raise ValueError((b.ref, match, "review the street wall"))
        used.add(match)
        u, v = dx/width, dz/width

        def point(span, setback):
            return x+span*u-setback*v, z+span*v+setback*u

        profile = cfg.get("returns", {}).get(str(match), style)
        margin = min(.15 if style in ("screen", "lattice", "market") else .64, width*.08)
        depth = cfg.get("depth", 1.68)
        length = width-2*margin
        p, q = point(margin, 0), point(width-margin, 0)
        while depth >= .23:
            r, s = point(margin, depth), point(width-margin, depth)
            if shell.covers(Polygon([p, q, s, r])):
                break
            depth *= .72
        else:
            raise ValueError((b.ref, match, "check inset"))
        b.wall(*start, *p, 0, top, 7)
        b.wall(*q, *end, 0, top, 7)
        b.wall(*p, *r, 0, top, 2)
        b.wall(*s, *q, 0, top, 2)
        bay(b, (*r, *s), length, depth, top, levels, profile)
    if len(used) != len(street):
        raise ValueError((b.ref, "review frontage selection", used))


def bay(b, wall, length, depth, top, levels, style):
    def strip(start, end, bottom, cap, reach, slot):
        if start < 0 or end > length+.001 or min(end-start, cap-bottom) < .014:
            raise ValueError((b.ref, start, end, bottom, cap, style))
        b.trim(wall, start, end, bottom, cap, depth*reach, slot)

    def run(lo, hi, reach, slot):
        strip(0, length, lo, hi, reach, slot)

    def uprights(n, lo, hi, w, reach, slot):
        for j in range(1, n):
            mid = j*length/n
            strip(mid-w/2, mid+w/2, lo, hi, reach, slot)

    def positions(n):
        return [(j*length/n, (j+1)*length/n) for j in range(n)]

    count = b.observed.get("bays") or max(2, round(length/5.2))
    rows = int(levels or b.observed.get("bands") or 1)

    if style in ("screen", "lattice"):
        # Midtown has two distinct upper treatments around the bend. No text
        # or copied store artwork. The fins shade the recessed shop fronts.
        lip = top*.54
        b.wall(*wall, 0, lip, 3)
        uprights(max(2, round(length/1.8)), .2, lip-.12, .069, .14, 6)
        run(0, .19, .45, 2)
        run(lip-.25, lip, 1, 6)
        run(lip-.31, lip-.26, .92, 2)
        uprights(max(2, round(length/6.7)), .04, lip-.22, .11, .96, 6)
        b.wall(*wall, lip, top, 6)
        if style == "screen":
            run(lip+.04, top-.08, .64, 5)
            uprights(round(length/.48), lip+.05, top-.1, .11, .83, 8)
        else:
            run(lip+.2, lip+.49, .55, 3)
            for j in range(3):
                y = lip+.59+j*(top-lip-.66)/3
                run(y, y+.05, .71, 9)
            uprights(round(length/1.27), lip+.24, top-.1, .062, .7, 9)
        run(top-.095, top, .9, 6)
        return

    if style == "spine":
        # A broad, nearly blind end wall between the return balconies.
        b.wall(*wall, 0, top, 5)
        for a, c in ((0, length*.17), (length*.83, length)):
            strip(a, c, 0, top-.27, .94, 7)
            for j in range(1, rows):
                y = top*j/rows
                strip(a+(c-a)*.47, a+(c-a)*.66, y+.44, y+1.28, .99, 6)
        run(top-.23, top, .95, 7)
        for k in range(1, rows):
            run(k*top/rows-.045, k*top/rows+.019, .05, 2)
        return

    if style == "brick":
        # A concentrated brick centre and two pale vertical window banks.
        # Cut the taller ground entrance back into the centre of the block.
        b.wall(*wall, 0, top, 6)
        edge = length*.24
        dz = top/rows
        for a in (edge-.04, length-edge-.04):
            strip(a, a+.09, 0, top, .92, 5)
        strip(edge+.025, length-edge-.025, dz, top, .94, 5)
        for i in range(rows):
            lo, hi = i*dz, (i+1)*dz
            for a, c in ((.04, edge), (length-edge, length-.04)):
                if not i:
                    strip(a, a+.14, lo, hi, .94, 5)
                    strip(c-.14, c, lo, hi, .94, 5)
                    strip(a, c, hi-.64, hi, .95, 5)
                    continue
                strip(a, c, lo+.015, hi-.015, .62, 7)
                strip(a+.18, c-.18, lo+.91, hi-.47, .68, 3)
                strip(a+.13, c-.13, lo+.79, lo+.91, .79, 2)
                for j in (1, 2, 3):
                    x = a+(c-a)*j/4
                    strip(x-.032, x+.032, lo+.91, hi-.47, .72, 6)
            if i:
                for j in range(2):
                    x = length*(.42+j*.16)
                    strip(x-length*.065, x+length*.065, lo+dz*.38, hi-.85, .97, 3)
            else:
                strip(edge+.1, length-edge-.1, hi-.39, hi, 1, 7)
                for a in (.32, .68):
                    strip(length*a-.14, length*a+.14, .01, hi-.39, .89, 5)
                strip(length*.39, length*.61, .05, hi-.61, .22, 3)
        return

    if style == "balcony":
        n = max(3, round(length/5))
        h = top/rows
        b.wall(*wall, 0, top, 3)
        uprights(n, 0, top, .29, .91, 7)
        for k in range(rows):
            y = k*h
            run(y+h-.21, y+h, 1, 7)
            if k == 0:
                run(.02, .26, .91, 2)
                continue
            run(y, y+h*.23, .95, 7)
            run(y+h*.32, y+h*.345, .95, 6)
            for j, (a, c) in enumerate(positions(n)):
                if j == n//2:
                    strip(a+.12, c-.12, y+.08, y+h-.23, .76, 5)
                    strip(a+(c-a)*.2, c-(c-a)*.2, y+h*.36, y+h*.78, .83, 3)
                else:
                    mid = (a+c)*.5
                    strip(mid-.048, mid+.048, y+.05, y+h-.23, .25, 2)
        return

    if style in ("gallery", "ribbon", "office"):
        if rows < 2:
            raise ValueError("review the open commercial depth")
        # Ground arcade, independent upper slabs and a deep continuous eave.
        dz = top / rows
        for row in range(rows):
            low, high = row*dz, (row+1)*dz
            b.wall(*wall, low, high, 3 if row else 6)
            if not row:
                uprights(count, low, high-.27, .36, .87, 7)
                run(high-.32, high, .97, 2)
                run(.03, .16, .91, 7)
                run(high-.42, high-.33, 1, 6)
                uprights(count*3, .19, high-.45, .075, .21, 3)
                continue
            gallery = style=="gallery"
            a = .25 if gallery else .42
            uprights(count, low+.04, high-.24, .23 if gallery else .45, .78, 7)
            uprights(count*3, low+.35, high-.24, .052, a, 2)
            if gallery:
                run(low+.04, low+.16, 1, 2)
                run(low+.28, low+.78, .88, 7)
                for y in (.83, 1.02):
                    run(low+y, low+y+.055, .93, 6)
                uprights(count*2, low+.12, low+1.04, .065, .89, 6)
            else:
                run(low, low+.44, .88, 7)
                run(low+.44, low+.51, .91, 2)
                if style=="ribbon":
                    for a0, b0 in positions(max(2, count//3)):
                        strip(a0+.10, a0+min(1.67,(b0-a0)*.28), low+.46, high-.24, .67, 5)
                    run(low+dz*.53, low+dz*.53+.057, .5, 2)
            if style == "office":
                run(low+.52, low+.75, .94, 7)
                run(high-.45, high-.13, .92, 7)
                uprights(count, low+.75, high-.45, .58, .96, 7)
            if row == rows-1:
                run(high-.73, high-.58, .99, 6)
                run(high-.59, high, 1, 7)
            else:
                run(high-.22, high, 1, 7)
        return

    if style == "warehouse":
        # Mostly closed metal siding. The yellow end panels are deliberately
        # unlettered, and the service apertures stay close to grade.
        b.wall(*wall, 0, top, 7)
        run(.02, .34, .81, 2)
        run(.35, top, .69, 7)
        run(top-.23, top, .96, 7)
        strip(.03, length*.15, .34, top-.015, .99, 5)
        strip(length*.66, length-.04, top*.41, top-.25, .91, 5)
        for i in range(1, 9):
            y = .37+i*(top-.43)/9
            strip(length*.16, length*.66, y, y+.027, .73, 2)
        for j in range(2):
            x = length*(.42+.14*j)
            strip(x-.81, x+.81, .11, top*.47, .86, 6)
            strip(x-.95, x+.95, top*.47, top*.47+.11, .92, 2)
        return

    if style == "market":
        b.wall(*wall, 0, top, 6)
        high = top*.73
        run(high-.19, high, 1, 6)
        run(high, top, .84, 7)
        uprights(max(3, round(length/.33)), high+.02, top-.04, .068, .94, 2)
        uprights(max(2, round(length/7.2)), .04, high-.19, .16, .95, 6)
        run(.03, .62, .93, 2)
        for y in (.64, 1.18):
            run(y, y+.046, .94, 6)
        uprights(max(3, round(length/.37)), .65, 1.18, .048, .92, 6)
        return
    raise ValueError((b.ref, style, "missing relief"))
