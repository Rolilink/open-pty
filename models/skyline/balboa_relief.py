"""Depth profiles for the two Avenida Balboa blocks.

Only use a profile when a site plan requests it. All projections are
illustrative, limited by the actual OSM lot and recorded in the plan.
"""
# SPDX-License-Identifier: CC0-1.0
from shapely import Polygon

from balboa_kit import check, edges, Part


def reach(tower, e, left, right, target):
    """Keep end returns within the lot, even on concave corner edges."""
    for d in (target, target*.84, target*.65, .67, .48):
        if d > target:
            continue
        span = Polygon([e.xy(left,.02), e.xy(right,.02), e.xy(right,d), e.xy(left,d)])
        if tower.lot.covers(span):
            return d
    return 0


def embellish(tower):
    design = tower.d['facadeProfile']
    form = design['type']
    tall = tower.tall
    floor = tower.level
    silhouette = Part(2, 'Machones y perfiles de esquina')
    ledges = Part(4, 'Mid Voladizos y planos de sombra')
    close = Part(4, 'Near Retornos laterales y pasamanos')
    recess = Part(3, 'Mid Antepechos y vidrios retranqueados')
    commercial = form in ('twin-frame', 'central-spine', 'civic-fins', 'portal')
    for start, end, shape in tower.tiers:
        check()
        upper = end > tower.podium
        for side, e in enumerate(edges(shape)):
            w = e.length
            if w < 2.15:
                continue
            margin = min(w*.12,.48)
            a, b = margin, w-margin
            count = max(1,min(8,round((b-a)/design['bayM'])))
            step = (b-a)/count
            h0 = max(tower.podium if upper else 1,start)
            if h0 >= end:
                continue
            low, high = floor(h0)+.15, floor(end)-.19
            d = reach(tower,e,a,b,design['projectionM'] if upper else .49)
            if d < .33:
                continue
            if not upper:
                # A proper reveal under the podium lip and ribs between
                # service screens read from below at pavement height.
                for n in range(h0+1,end+1):
                    z = floor(n)
                    e.bar(ledges,'Acento',a,b,d,.025,z-.24,z+.045)
                for n in range(1,count):
                    x = a+step*n
                    e.bar(recess,'Pintura',x-.17,x+.17,d-.02,.018,low,high)
                continue
            if high-low < 1:
                continue

            if commercial:
                # Office curtain walls have a glass plane between continuous
                # vertical supports. Selected piers carry the long view.
                period = 2 if form in ('civic-fins','portal') else 3
                for n in range(count+1):
                    x = a+.19+(b-a-.38)*n/count
                    full = n in (0,count) or n%period == 0
                    width = (.149 if full else .078) * min(1.,w/5)
                    paint = 'Marfil' if form == 'civic-fins' else ('Acento' if full else 'Aluminio')
                    if form=='twin-frame' and n in (0,count):
                        paint='Lino'
                    if form=='central-spine' and abs(x-w*.5)<2.4:
                        continue
                    depth = d*(.88 if full else .55)
                    if depth > .21:
                        e.bar(silhouette if full else ledges,paint,x-width,x+width,depth,.045,low,high)
                interval = design['course']
                for n in range(h0+interval,end+1,interval):
                    z = floor(n)
                    e.bar(ledges,'Marfil' if form=='civic-fins' else 'Aluminio',a,b,d,.03,z-.21,z+.02)
                    e.panel(close,'Sombra',a,b,d-.06,z-.31,z-.21)
                if form in ('twin-frame','portal') and w>9:
                    for i in (0,count-1):
                        a0,b0=a+step*i+.22,a+step*(i+1)-.22
                        if b0>a0:
                            for n in range(h0,end):
                                z,y=floor(n),floor(n+1)
                                e.panel(recess,'Humo',a0,b0,.125,z+.2,y-.17)
                continue

            # Apartments have separate glazing, slab, guard and return planes.
            if form == 'round-gallery':
                for n in range(h0+1,end+1):
                    z = floor(n)
                    e.bar(ledges,'Marfil',.15,w-.15,min(.46,d),.02,z-.21,z+.055)
            for n in range(h0,end):
                z,roof = floor(n),floor(n+1)
                if roof-z<1.75:
                    continue
                left,right = a,b
                if form in ('offset-loggia','color-loggia','split-deck') and w>8:
                    trim = min(w*.23,3.85)
                    if (n//design['course']+side)%2:
                        left+=trim
                    else:
                        right-=trim
                if form == 'wind-screen' and w>10:
                    left += w*.10
                    right -= w*.10
                if right-left<1.1:
                    continue
                depth = d
                if form in ('water-bands','twin-balcony') and n%design['course']:
                    depth *= .82
                if depth<.55:
                    continue
                tint = 'Marfil' if n%design['course']==0 else 'Acento'
                e.bar(ledges,tint,left,right,depth,.01,z-.135,z+.13)
                # Use physical side returns. The railing stands behind the
                # slab edge and the sliding doors are on the inner plane.
                inset = depth-.104
                shade = 'Humo' if form=='water-bands' else 'Agua'
                e.panel(recess,shade,left+.07,right-.07,inset,z+.13,z+.92)
                e.bar(close,'Alero',left+.048,right-.048,inset+.035,inset-.035,
                      z+.92,z+1.005,False)
                e.panel(close,'Retranqueo',left+.07,right-.07,.165,z+.23,roof-.31)
                for f in range(1,count):
                    x = left+(right-left)*f/count
                    e.panel(close,'Aluminio',x-.04,x+.04,.18,z+.23,roof-.31)
                for x in (left+.025,right-.14):
                    e.bar(ledges,'Lino',x,x+.12,inset,.02,z+.13,z+1.02,False)
                if w>6:
                    side_left = (side+n//design['course'])%2 == 0
                    if form in ('twin-balcony','water-bands'):
                        side_left = tower.id!='delfinesnorte'
                    x = left+.15 if side_left else right-.37
                    color='Acento' if form in ('color-loggia','split-deck') else 'Marfil'
                    e.bar(ledges,color,x,x+.22,depth-.06,.02,z+1.02,roof-.135)
            if form in ('round-gallery','gallery','wind-screen') or w>7:
                for n in range(count+1):
                    if n%2 and form!='wind-screen':
                        continue
                    x = a+.12+(b-a-.24)*n/count
                    e.bar(silhouette,'Pintura',x-.115,x+.115,min(d*.75,.94),.01,low,high)
        if upper and end==tall:
            for e in edges(shape):
                if e.length>3.5:
                    d=reach(tower,e,.18,e.length-.18,design['projectionM'])
                    if d>.3:
                        e.bar(silhouette,'Marfil',.18,e.length-.18,d,.02,floor(end)-.40,floor(end)-.22)
    for p in (silhouette, ledges, close, recess):
        if p.faces:
            p.finish()
