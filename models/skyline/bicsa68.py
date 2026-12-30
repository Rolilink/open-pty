"""BICSA · offset waterfront slab, shoulder and bronze crown.
All sections above the podium are interpretive. See bicsa68.sources.json.
"""
# SPDX-License-Identifier: CC0-1.0
from math import cos, sin
from shapely import Polygon, box, union_all

from balboa_kit import Tower, Part, check, cap, edges, wall


def bank_front(tower,e,frame,glass,trim,lo,hi):
    """Vertical gold lightwell with cool glazing inside the pale portal.

    Only the depth below the ten-level shoulder changes. The two side
    bands stop at the portal and the entrance underneath stays open.
    """
    w = e.length
    c = w/2
    a,b = c-4.76,c+4.76
    q,r = 1.45,w-1.45
    back = -tower.d['bankInsetM']
    # Close the field against each pier at both ends, leaving the glass
    # visibly recessed at even the coarsest three-dimensional silhouette.
    e.panel(glass,'Lino',0,q,0,lo,hi)
    e.panel(glass,'Lino',r,w,0,lo,hi)
    wall(glass,'Sombra',e.xy(q,0),e.xy(q,back),lo,hi)
    wall(glass,'Sombra',e.xy(r,back),e.xy(r,0),lo,hi)
    cover = [e.xy(q,0),e.xy(r,0),e.xy(r,back),e.xy(q,back)]
    glass.face('Cornisa',*((*p,lo) for p in cover))
    glass.face('Sombra',*((*p,hi) for p in reversed(cover)))
    for l,h in ((q,a),(b,r)):
        e.panel(glass,'Reflejo',l,h,back,lo,hi)
        for i in range(1,5):
            t = l+(h-l)*i/5
            e.panel(trim,'Aluminio',t-.034,t+.034,back+.052,lo+.05,hi-.08)
    # Narrow dark returns frame the warmer central strip. The east one
    # is deeper and wider in the westbound oblique views.
    for l,h in ((a-1.06,a+.095),(b-.095,b+1.93)):
        e.panel(glass,'Retranqueo',l,h,back+.062,lo,hi)
        e.bar(frame,'Titanio',l,l+.095,back+.357,back+.053,lo,hi)
        e.bar(frame,'Titanio',h-.095,h,back+.329,back+.037,lo,hi)
    e.bar(glass,'Borde',a+.098,b-.098,.114,back+.014,lo,hi)
    for i in range(1,6):
        t = a+(b-a)*i/6
        e.panel(trim,'Acento',t-.027,t+.027,.136,lo+.025,hi-.04)
    for i in range(1,tower.podium):
        z = tower.level(i)
        for l,h in ((q,a-1.15),(b+2.04,r)):
            e.panel(trim,'Vidrio',l,h,back+.018,z-.119,z+.037)
        e.panel(trim,'Acento',a+.11,b-.11,.146,z-.09,z+.022)
    for t in (q,r):
        e.bar(frame,'Marfil',t-.87,t+.87,.488,back+.009,lo,hi)
        e.bar(frame,'Lino',t-.87,t+.87,.488,-.06,0,lo)
    for t in (a-1.31,b+2.17):
        e.bar(frame,'Reflejo',t-.235,t+.235,.098,back+.009,lo,hi)
    e.bar(frame,'Lino',q,r,.38,back+.008,hi-.49,hi)


def east_face(tower,e,frame,glass,trim,lobby,top):
    """The return has a separate glass plane behind structural piers.
    Its first support flares toward the junction, then rises as a fin.
    """
    cut = 24.
    back = -tower.d['sideInsetM']
    start = 1.43
    e.panel(glass,'Humo',0,start,0,lobby,top)
    e.panel(glass,'Humo',cut,e.length,0,lobby,top)
    # Fold in from the end pier and back out to the parking slabs.
    for x in (start,cut):
        wall(glass,'Sombra',e.xy(x,back),e.xy(x,0),lobby,top)
    pane=[e.xy(start,0),e.xy(cut,0),e.xy(cut,back),e.xy(start,back)]
    glass.face('Cornisa',*((*p,lobby) for p in pane))
    glass.face('Sombra',*((*p,top) for p in reversed(pane)))
    for i,(x,y) in enumerate(((start,7.5),(7.5,14.6),(14.6,cut))):
        e.panel(glass,'Retranqueo' if i!=1 else 'Vidrio',x,y,back,0,top)
        for f in (.3,.67):
            t=x+f*(y-x)
            e.panel(trim,'Titanio',t-.067,t+.067,back+.067,0,top)
        for k in range(1,tower.podium):
            z = tower.level(k)
            e.panel(trim,'Humo',x,y,back+.097,z-.145,z+.14)
    for x,width in ((1.19,1.99),(7.5,1.45),(14.6,1.31),(23.39,1.15)):
        e.bar(frame,'Marfil',x-width/2,x+width/2,.461,back+.015,0,top)
    # A full-depth concrete haunch emerges from the lower pier. The
    # dark side and soffit remain visible even in the far representation.
    def haunch(d):
        return [(*e.xy(x,d),z) for x,z in (
            (7.68,.46),(8.1,.46),(12.76,lobby+.38),(10.33,lobby+.38))]
    f,g=haunch(.475),haunch(back+.11)
    frame.face('Lino',*f)
    frame.face('Cornisa',*reversed(g))
    for j in (0,1,3):
        frame.face('Cornisa',f[j],g[j],g[(j+1)%4],f[(j+1)%4])
    e.bar(frame,'Lino',7.16,12.79,.49,back+.09,lobby+.35,lobby+1.01)
    e.bar(frame,'Marfil',11.28,12.79,.49,back+.13,lobby+1.01,top)
    e.bar(frame,'Lino',1.32,cut,.46,back+.075,top-.58,top)
    return cut


def vestibule(tower, e, top):
    """Sheltered threshold below the gold strip. The palms hide the
    door in the approach shots. Its depth and width remain estimates.
    """
    sill = tower.d['frontRiseM']
    c,d = e.length/2,tower.depth
    a,b = c-tower.span/2,c+tower.span/2
    base = Part(5, 'Alero y umbral del banco')
    door = Part(5, 'Mid Vestíbulo con doble vidrio')
    trim = Part(5, 'Near Tiradores y cielo raso')
    e.panel(base,'Retranqueo',a,b,-d+.035,sill,top)
    for i in range(6):
        t = a+.04+i*(b-a-.08)/5
        e.bar(door,'Aluminio',t-.039,t+.039,.19-d,.05-d,sill,top-.39)
    for t in (c-.09,c+.09):
        e.bar(trim,'Marfil',t-.032,t+.032,.29-d,.195-d,sill+.89,sill+1.64)
    for z in (sill+3.12,sill+4.86):
        e.panel(door,'Titanio',a,b,.205-d,z,z+.084)
    base.face('Rampa',*((*e.xy(u,v),z) for u,v,z in
              [(a,.39,sill),(b,.39,sill),(b,-d+.27,sill+.14),(a,-d+.27,sill+.14)]))
    e.bar(base,'Rampa',a,b,.26-d,-d+.02,sill-.04,sill+.139)
    # Fold the metal skin over the opening. Leave two shadow lines at
    # the outer corners so the reveal reads from the oblique approach.
    e.bar(base,'Borde',a-.91,b+.91,.205,-d+.06,top-2.92,top+.018)
    for t in (a-.85,b+.2):
        e.bar(base,'Ocre',t,t+.65,.206,-.34,0,top-2.93)
    for t in (a+.12,b-.12):
        e.bar(base,'Titanio',t-.095,t+.095,-.024,-.77,sill,top-2.96)
    e.bar(door,'Titanio',a-.09,b+.09,.492,-.03,top-3.18,top-2.935)
    e.panel(trim,'Aluminio',a-.09,b+.09,.508,top-3.052,top-2.966)
    for j in range(1,6):
        t = a-.91+(b-a+1.82)*j/6
        e.panel(trim,'Acento',t-.023,t+.023,.218,top-2.91,top-.07)
        e.bar(trim,'Marfil',t-.19,t+.19,-.56,-.82,top-2.96,top-2.923)
    for i,(l,r) in enumerate(((1.1,a-1.08),(b+1.08,e.length-1.1))):
        e.panel(base,'Retranqueo',l,r,-1.116,sill+.04,top)
        for j in range(5):
            t=l+(r-l)*(j+.5)/5
            e.bar(door,'Titanio',t-.063,t+.063,-.936,-1.109,sill,top)
        for x in (l+.83,r-1.49):
            e.bar(base,'Lino',x,x+.7,.422,-1.125,0,top)
        e.bar(door,'Reflejo',l+.2,r-.2,-.144,-1.117,top-.47,top-.09)
        e.bar(door,'Cornisa',l+.53,r-.42,.487,-1.085,sill-.29,sill+.44)
        # Species, planting positions and frond sizes are illustrative.
        for j in range(2+i):
            x = l+(r-l)*((.44,.71) if not i else (.22,.49,.77))[j]
            plant(e,x,-.255,sill+.44,2.97+.76*((2*j+i)%3),door,trim,i*3+j)
    for part in (base,door,trim):
        part.finish()


def plant(e,x,y,z,h,mid,near,seed):
    # Sweep slender arching leaves from a tapered crown. The narrow
    # planter stays at the street edge and leaves the threshold open.
    width=.115
    e.bar(mid,'Base',x-width,x+width,y+.114,y-.116,z-.04,z+h)
    for i in range(12):
        angle = i*2.4+seed*.76
        u,v=cos(angle),sin(angle)
        L=.94+.21*(i%4)
        shade='Palma' if i%3 else 'Hoja'
        def p(t,side,k):
            return (*e.xy(x+u*t*L-v*side,y+.38*v*t*L+u*side),z+h+k)
        root=p(0,0,-.12)
        tip=p(1,0,-.42-.18*(i%4))
        peak=p(.41,0,.49-.05*(i%5))
        part=near if i%2 else mid
        for q in (-1,1):
            rim=p(.53,.19*q,.196-.05*(i%5))
            part.face(shade,root,peak,rim)
            part.face(shade,rim,peak,tip)
        # Compact underplanting conceals the planter without blocking the lobby.
        near.face('Hoja' if i%2 else 'Palma',p(0,0,-h),p(.27,.18,.34-h),
                  p(.84,0,.48+.17*(i%3)-h),p(.29,-.14,.33-h))


def podium(tower):
    shape = tower.tiers[0][2]
    # Set both planted ground-floor bays into the lot, behind the
    # structural perimeter. Fronds must not overhang the sidewalk.
    f=tower.entrance
    lo=(f.length-tower.span)/2
    hi=f.length-lo
    recesses=[Polygon([f.xy(a,.05),f.xy(b,.05),f.xy(b,-1.16),f.xy(a,-1.16)])
              for a,b in ((1.1,lo-1.08),(hi+1.08,f.length-1.1))]
    east=next(e for e in edges(shape) if e.a==f.b)
    deep=-tower.d['sideInsetM']-.06
    recesses.append(Polygon([east.xy(x,y) for x,y in
                      ((1.43,.04),(24,.04),(24,deep),(1.43,deep))]))
    shell = shape.difference(tower.opening()).difference(union_all(recesses))
    top = tower.level(tower.podium)
    lobby = tower.level(1) - .48
    base = Part(1, 'Basamento y vestíbulo')
    cap(base, shell, 0, 'Base', True)
    cap(base, shape.difference(shell), lobby, 'Cornisa', True)
    for e in edges(shell):
        wall(base, 'Lino', e.a, e.b, 0, lobby)
    front = tower.entrance
    frame = Part(4, 'Pórtico al frente y contrafuertes')
    glass = Part(3, 'Muro cortina y paño dorado')
    trim = Part(3, 'Mid Montantes del frente')
    cut = None
    for e in edges(shape):
        if e.a == front.a:
            bank_front(tower,e,frame,glass,trim,lobby,top)
            continue
        if e.a == front.b:
            cut = east_face(tower,e,frame,glass,trim,lobby,top)
        else:
            wall(base, 'Humo', e.a, e.b, lobby, top)
    assert cut and cut >= 20
    for part in (frame,glass,trim):
        part.finish()
    blocks = [box(*section['rect']) for section in tower.d['masses']]
    cap(base, shape.difference(union_all(blocks)), top, 'Cubierta')
    base.finish()
    rails = Part(2, 'Mid Bandejas de estacionamiento')
    head = Part(2, 'Marcos del ático del basamento')
    for e in edges(shape):
        if e.a == front.a or e.length < 2:
            continue
        start = cut if e.a == front.b else .1
        for i in range(1, tower.podium + 1):
            z = tower.level(i)
            e.bar(rails, 'Lino', start, e.length-.1, .39, .02, z-.48, z+.05)
        for n in range(1, round(e.length/5)):
            x = n*e.length/round(e.length/5)
            if x < start+.27:
                continue
            e.bar(head, 'Marfil', x-.24, x+.24, .43, .03, tower.level(8), top)
    rails.finish()
    head.finish()
    vestibule(tower, front, lobby)


def wing(tower, section):
    """Build one contiguous section with its own roof and articulated faces."""
    check()
    x0, y0, x1, y1 = section['rect']
    role, last = section['role'], section['levels']
    base, end = tower.level(tower.podium), tower.level(last)
    footprint = box(x0, y0, x1, y1)
    assert tower.lot.covers(footprint.buffer(1.47, join_style='mitre'))
    mass = Part(1, 'Volumen · '+role)
    mass.box(section['glass'], x0, x1, y0, y1, base, end, 'Cubierta')
    frame = Part(2, 'Marcos · '+role)
    spandrel = Part(3, 'Mid Antepechos y sombra · '+role)
    grid = Part(3, 'Near Montantes · '+role)
    bronze = role == 'corona'
    face = role == 'frente'
    for e in edges(footprint):
        w = e.length
        front = e.u > .9
        # Deep, continuous white jambs belong to the low waterfront slab.
        # The bronze finish is concentrated on the recessed high volume.
        if front and face:
            # The colored vertical bay continues above the street portal.
            # Keep the main white frame in front and the vertical seams behind it.
            target = tower.level(42)
            for a in (.04, w-1.16):
                e.bar(frame, 'Marfil', a, a+1.12, 1.41, .03, base, target)
            e.bar(frame, 'Marfil', .04, w-.04, 1.41, .03, target-1.12, target)
            e.bar(frame, 'Ocre', w*.335, w*.665, .26, .015, base, tower.level(27))
            for t in (w*.328,w*.672):
                e.bar(frame, 'Titanio', t-.19,t+.19,.54,.014,base,tower.level(27))
            for j in range(1,5):
                t = w*(.335+.33*j/5)
                e.panel(grid, 'Acento',t-.042,t+.042,.29,base,tower.level(27))
            for n in range(tower.podium+1,27):
                z = tower.level(n)
                e.panel(spandrel,'Acento',w*.335,w*.665,.287,z-.102,z+.015)
            e.bar(frame, 'Titanio', w*.49, w*.51, .22, .02, tower.level(27), end)
        if role == 'hombro':
            for a in (.12, w-.78):
                e.bar(frame, 'Lino', a, a+.66, .93, .02, base, end)
            if front or abs(e.v)>.9:
                for i in range(1, 4):
                    x = w*i/4
                    e.bar(frame, 'Aluminio', x-.17, x+.17, .56, .05, base, end-.23)
        if bronze:
            tint = 'Acento' if front or e.v>.9 else 'Titanio'
            e.bar(frame, tint, .04, w-.04, .12, .025, base, end)
            e.bar(frame, 'Titanio', .04, .53, .63, .10, base, end)
            # Small changes in the light reflected off the upper bronze bands
            # appear in the bay view. Keep the intervals approximate.
            for floor in (54,57,60,63,66):
                y=tower.level(floor)
                e.bar(frame,'Ocre' if front else 'Aluminio',.57,w-.18,.315,.13,y-.26,y+.08)
        for n in range(tower.podium+1, last+1):
            z = tower.level(n)
            color = 'Acento' if bronze and n%4==0 else 'Sombra'
            e.panel(spandrel, color, .06, w-.06, .18 if bronze else .105, z-.12, z+.02)
        count = max(2, round(w/1.92))
        for i in range(1, count):
            x = w*i/count
            e.panel(grid, 'Titanio' if bronze else 'Aluminio', x-.025, x+.025,
                    .19 if bronze else .117, base+.22, end-.21)
        e.bar(frame, 'Acento' if bronze else 'Aluminio', .05, w-.05, .31, .02, end-.35, end)
    if bronze:
        # Roof screen and blade share a datum, without a copied logo.
        height = tower.d['heightM']
        mass.box('Acento', x0+.04, x1-.04, y0+.04, y1-.04, end, height-.5, 'Titanio')
        frame.box('Acero', x0-.75, x0+.22, y0-.6, y1-.15, base, height)
        frame.box('Titanio', x0+.6, x1-.7, y0+.85, y1-1.2, height-.5, height-.18)
    else:
        frame.box('Titanio', x0+2, x1-2, y0+2.5, y1-2.5, end, end+1.6, 'Cubierta')
        if face:
            frame.box('Aluminio', x0+(x1-x0)*.48, x0+(x1-x0)*.48+.46, y0-.38, y0+.33, end, end+5.6)
    for part in (mass, frame, spandrel, grid):
        part.finish()


def build():
    tower = Tower(__file__)
    tower.setup()
    podium(tower)
    for section in tower.d['masses']:
        wing(tower, section)
    tower.finish()


if __name__ == '__main__':
    build()
