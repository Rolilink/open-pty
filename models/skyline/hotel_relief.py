"""Le Méridien and the adjoining Vista Marina massing.

The street evidence resolves the cornice, repeated brackets and end bays.
Upper repetition and depths are estimates. No logo or photo is embedded.
"""
# SPDX-License-Identifier: CC0-1.0
from math import cos, pi, sin

from shapely import Polygon

from balboa_kit import PALETTE, Part, cap, edges, wall, check
from waterfront_kit import Waterfront
from balboa_planters import planter


class Hotel(Waterfront):
    def __init__(self, filename):
        super().__init__(filename)
        _, _, self.base = self.tiers[0]
        _, _, shape = self.tiers[1]
        self.sides = list(edges(shape))
        # Real returns are carved into both end walls. A line painted over
        # a solid surface would conceal the two recessed service windows.
        for e in self.sides:
            if abs(e.u) > .45 or e.length < 12:
                continue
            a, b = self.slot(e)
            shape = shape.difference(Polygon([
                e.xy(a,.15), e.xy(b,.15), e.xy(b,-self.d['revealM']), e.xy(a,-self.d['revealM'])
            ]))
        assert shape.is_valid and self.base.covers(shape)
        self.tiers[-1] = (self.podium, self.tall, shape)
        self.upper = shape
        self.lobby = self.base.buffer(-self.d['porticoM'], join_style='mitre')
        assert self.lobby.is_valid and self.base.covers(self.lobby)

    @staticmethod
    def slot(e):
        return e.length*.37, e.length*.63

    @staticmethod
    def beam(part, material, e, left, right, front, back, low, high):
        part.prism(material, [e.xy(left,front), e.xy(right,front),
                              e.xy(right,back), e.xy(left,back)], low, high)

    def structure(self):
        z1, zp, top = self.level(1), self.level(self.podium), self.level(self.tall)
        for label, footprint, low, high, color in [
            ('Galería techada y vestíbulo', self.lobby, 0, z1-.36, 'Retranqueo'),
            ('Basamento sobre la columnata', self.base, z1-.36, zp, 'Pintura'),
            ('Torre con dos patios de servicio', self.upper, zp, top, 'Pintura')
        ]:
            shell = Part(1, label)
            if low == 0:
                cap(shell, footprint, low, 'Base', True)
            if footprint is self.base:
                cap(shell, footprint.difference(self.lobby), low, 'Lino', True)
                cap(shell, footprint.difference(self.upper), high, 'Cubierta')
            if footprint is self.upper:
                cap(shell, footprint, high, 'Cubierta')
            for e in edges(footprint):
                wall(shell, color, e.a, e.b, low, high)
            shell.finish()

    def colonnade(self):
        shape = Part(5, 'Columnata retranqueada')
        joinery = Part(5, 'Mid Carpintería del vestíbulo')
        detail = Part(5, 'Near Ménsulas curvas y luminarias')
        top = self.level(1)-.36
        landing = self.d['frontRiseM']+.17
        cap(shape,self.base.difference(self.lobby),landing,'Lino')
        for e in edges(self.base):
            length = e.length
            if length < 4:
                continue
            front = e.u>.7
            side = abs(e.u)<.4
            count = max(1, round((length-1.48)/(6.41 if front else 5.7)))
            for i in range(count+1):
                t = .78+(length-1.56)*i/count
                self.beam(shape, 'Rosa', e, t-.34,t+.34,-.52,-1.22,0,top)
                self.beam(shape, 'Acento', e, t-.43,t+.43,-.43,-1.31,top-.31,top)
                self.beam(joinery, 'Base', e, t-.39,t+.39,-.47,-1.27,landing,landing+.24)
                if front or side:
                    # Two exposed quarter-round corbels per arcade pier.
                    for side_sign in (-1,1):
                        for j in range(6):
                            def pt(k,depth):
                                angle = k*pi/12
                                x = t + side_sign*(.33+.57*(1-cos(angle)))
                                return (*e.xy(x,depth),top-.92+.8*sin(angle))
                            a,b = pt(j,-.465),pt(j+1,-.465)
                            c,d = pt(j,-.74),pt(j+1,-.74)
                            p,q = (*a[:2],top),(*b[:2],top)
                            detail.face('Marfil', a,b,q,p)
                            detail.face('Lino', a,c,d,b)
                    e.bar(detail,'Marfil',t-.36,t+.36,-.46,-.54,landing+1.12,landing+1.19)
            if front or side:
                # Shallow arches behind the deeper projecting brackets.
                # The arches above the fascia are taller and glazed.
                pitch = (length-1.56)/count
                for j in range(count):
                    s = .78+pitch*(j+.5)
                    r = (pitch-.68)/2

                    def point(k, d, up):
                        angle = pi*k/12
                        h = top if up else top-1.15+.92*sin(angle)
                        return (*e.xy(s+r*cos(angle), d), h)
                    for k in range(12):
                        a, b = point(k, -.71, False), point(k+1, -.71, False)
                        joinery.face('Pintura', a, point(k, -.71, True),
                                     point(k+1, -.71, True), b)
                        joinery.face('Marfil', a, b, point(k+1, -1.14, False),
                                     point(k, -1.14, False))
                if front and length > 5.2:
                    for t in (1.91, length-1.97):
                        planter(detail, e, t, -.22, landing-.035,
                                height=1.86+.25*cos(t), radius=.63, phase=t)
            # A continuous projecting fascia and a recessed line of glass.
            e.bar(shape,'Marfil',.10,length-.10,.32,-.1,top-.08,top+.35)
            e.bar(joinery,'Cornisa',.10,length-.10,.35,.24,top+.35,top+.435)
        for e in edges(self.lobby):
            if e.length < 2:
                continue
            e.panel(joinery,'Humo',.1,e.length-.1,.025,landing+.16,top-.29)
            bays = max(1,round((e.length-.28)/1.52))
            for i in range(bays+1):
                t = .14+(e.length-.28)*i/bays
                e.bar(detail,'Aluminio',t-.045,t+.045,.1,.03,landing+.12,top-.23)
            e.bar(joinery,'Aluminio',.08,e.length-.08,.12,.02,top-.98,top-.86)
        # The hotel arrival is around the corner, on the east elevation.
        if self.id == 'meridien':
            for p in (shape,joinery,detail):
                p.finish()
            return
        e = self.entrance
        t = e.length*.5
        # Porte-cochère within the original footprint. Do not assume a
        # through drive or extend the canopy over the mapped carriageway.
        e.bar(shape,'Sombra',t-3.95,t+3.95,.465,-2.5,top-.98,top-.61)
        e.bar(joinery,'Acero',t-3.99,t+3.99,.48,.46,top-.99,top-.88)
        for i in (-1,1):
            x=t+i*3.65
            self.beam(joinery,'Titanio',e,x-.06,x+.06,.32,.2,landing,top-.98)
        for i in range(-3,4):
            x=t+i*.88
            e.bar(detail,'Marfil',x-.10,x+.10,.03,-.16,top-1.035,top-.98)
        for p in (shape,joinery,detail):
            p.finish()

    def arrivals(self):
        landing = self.d['frontRiseM']+.17
        shape = Part(5, 'Mid Umbral y recinto de acceso')
        details = Part(5, 'Near Plantas y cerramiento de acceso')
        if self.id == 'meridien':
            e = max((s for s in edges(self.base) if s.v > .9), key=lambda s: s.length)
            t = e.length/2
            h = self.level(1)-.36
            back = -self.d['porticoM']
            e.bar(shape, 'Sombra', t-5.63, t+5.63, .412, back, h-1.06, h-.54)
            e.bar(shape, 'Acero', t-5.72, t+5.72, .484, .39, h-1.18, h-.56)
            e.bar(details, 'Rosa', t-5.75, t+5.75, .492, .376, h-1.19, h-1.09)
            for sign in (-1, 1):
                x = t+sign*4.92
                e.bar(shape, 'Sombra', x-.19, x+.19, -.49, back, landing, h-1.04)
                e.bar(details, 'Aluminio', x-.044, x+.044, -.43, -.56, landing, h-1.14)
            e.bar(shape, 'Retranqueo', t-4.76, t+4.76, back+.26, back-.02, landing, h-.97)
            for j in range(-3, 4):
                x = t+j*1.34
                e.bar(details, 'Titanio', x-.06, x+.06, back+.37, back+.18, landing, h-1.04)
            for j in (-1, 1):
                x = t+j*.12
                e.bar(details, 'Aluminio', x-.042, x+.042, back+.43, back+.21,
                      landing+.769, landing+1.39)
                for k, offset in enumerate((5.74, 7.12, 8.37)):
                    planter(details, e, t+j*offset, -.62, landing, (2.21, 3.61, 2.52)[k], 1.03, j*offset)
            for j in range(-3, 4):
                x = t+j*1.23
                e.bar(details, 'Alero', x-.15, x+.15, -.16, -.54, h-1.101, h-1.06)
        else:
            for e in edges(self.base):
                if e.u < .7 or e.length < 5.2:
                    continue
                w = e.length
                segments = ((.16, w-.16),) if w < 12 else ((.14, w*.5-2.6), (w*.5+2.6, w-.14))
                for a, b in segments:
                    e.bar(shape, 'Pintura', a, b, .234, -.27, .15, landing+.68)
                    e.bar(shape, 'Lino', a-.05, b+.05, .29, -.32, landing+.68, landing+.806)
                    for x in (a+.29, b-.29):
                        e.bar(shape, 'Pintura', x-.25, x+.25, .31, -.32, .14, landing+2.96)
                        e.bar(details, 'Marfil', x-.31, x+.31, .38, -.37, landing+2.96, landing+3.09)
                    if w < 12:
                        # Capped sections rise around small circular ornaments.
                        # Use a real projecting coping and a shallow curved face.
                        center = (a+b)*.5
                        width = min((b-a)*.5-.42, 2.46)
                        sill = landing+.81
                        for i in range(16):
                            def rim(k, depth, lift):
                                angle = k*pi/16
                                s = center-width*cos(angle)
                                return (*e.xy(s, depth), sill+.32+1.12*sin(angle)**4+lift)
                            x = center-width*cos(i*pi/16)
                            y = center-width*cos((i+1)*pi/16)
                            shape.face('Pintura', (*e.xy(x, .27), sill-.02), (*e.xy(y, .27), sill-.02),
                                       rim(i+1, .27, 0), rim(i, .27, 0))
                            shape.face('Marfil', rim(i, .35, 0), rim(i+1, .35, 0),
                                       rim(i+1, .35, .13), rim(i, .35, .13))
                            shape.face('Marfil', rim(i, .35, .13), rim(i+1, .35, .13),
                                       rim(i+1, -.08, .13), rim(i, -.08, .13))
                            def disk(k, r):
                                angle = k*pi/8
                                return (*e.xy(center+r*cos(angle), .29), sill+.94+r*sin(angle))
                            details.face('Sombra', (*e.xy(center, .29), sill+.94),
                                         disk(i, .21), disk(i+1, .21))
                            details.face('Lino', disk(i, .21), disk(i, .307),
                                         disk(i+1, .307), disk(i+1, .21))
                    n = round((b-a-1)/.19)
                    for j in range(n):
                        x = a+.52+(j+.5)*(b-a-1.04)/n
                        e.bar(details, 'Acero', x-.023, x+.023, .154, .065,
                              landing+.79, landing+2.19+.18*cos(j*pi))
                    for y in (1., 1.88):
                        e.bar(shape, 'Titanio', a+.42, b-.42, .202, .08, landing+y, landing+y+.085)
        shape.finish()
        details.finish()

    def podium_windows(self):
        spans = Part(2, 'Cornisa y mirador')
        arches = Part(3, 'Mid Arquería y vidrio esmeralda')
        joints = Part(3, 'Near Abanicos y balaustres')
        low, high = self.level(1)+.17, self.level(4)-.15
        roof = self.level(self.podium)
        for e in edges(self.base):
            length = e.length
            front = e.u>.7
            end = abs(e.u)<.4
            if length < 4:
                continue
            n = 2 if front and length > 12 else 1
            if front or end:
                period = (length-1.32)/n
                for i in range(n):
                    r = min(3.4,period*.44)
                    t = .66+(i+.5)*period
                    spring=high-r
                    def arc(angle,radius,depth):
                        return (*e.xy(t+radius*cos(angle),depth),spring+radius*sin(angle))
                    e.panel(arches,'Vidrio',t-r,t+r,.04,low,spring)
                    for k in range(16):
                        a,b=k*pi/16,(k+1)*pi/16
                        arches.face('Vidrio',(*e.xy(t,.04),spring),arc(a,r,.04),arc(b,r,.04))
                        arches.face('Marfil',arc(a,r,.355),arc(a,r+.18,.355),
                                    arc(b,r+.18,.355),arc(b,r,.355))
                        arches.face('Alero',arc(a,r,.04),arc(a,r,.355),arc(b,r,.355),arc(b,r,.04))
                    for a in (t-r-.18,t+r):
                        e.bar(arches,'Marfil',a,a+.18,.355,.02,low,spring)
                    for u in (-.5,0,.5):
                        x=t+r*u
                        e.bar(joints,'Aluminio',x-.045,x+.045,.11,.04,low,spring)
                    for a in (pi/4,pi/2,3*pi/4):
                        joints.face('Lino',(*e.xy(t-.04,.14),spring),(*e.xy(t+.04,.14),spring),
                                    arc(a-.02,r,.14),arc(a+.02,r,.14))
                    for y in (spring,low+2.55):
                        e.bar(joints,'Alero',t-r,t+r,.15,.04,y-.06,y+.05)
                if end:
                    for x,y in [(0.2,t-r-.27),(t+r+.27,length-.2)]:
                        for j in range(2,5):
                            z=self.level(j)
                            e.bar(arches,'Acento',x,y,.25,.01,z-.18,z+.05)
            start = 4 if front or end else 1
            if front and self.id == 'vistamarina':
                start = self.podium
            for i in range(start, self.podium):
                z,top=self.level(i),self.level(i+1)
                left,right=(length*.26,length*.74) if end else (.35,length-.35)
                e.panel(arches,'Vidrio',left,right,.055,z+.16,top-.2)
                for j in range(1,max(2,round((right-left)/1.65))):
                    x=left+j*(right-left)/max(2,round((right-left)/1.65))
                    e.panel(joints,'Aluminio',x-.038,x+.038,.105,z+.16,top-.2)
                e.bar(arches,'Marfil',.12,length-.12,.31,.02,z-.11,z+.13)
            e.bar(spans,'Marfil',.11,length-.11,.43,.008,roof-.33,roof+.05)
            e.bar(spans,'Cornisa',.11,length-.11,.455,.02,roof+.05,roof+.16)
            e.bar(arches,'Marfil',.15,length-.15,.36,.09,roof+.94,roof+1.06)
            for j in range(round((length-.75)/.32)+1):
                x=.36+j*.32
                e.bar(joints,'Marfil',x-.052,x+.052,.275,.16,roof+.16,roof+.95,False)
            for j in range(round((length-.8)/4.1)+1):
                x=.4+j*(length-.8)/round((length-.8)/4.1)
                e.bar(arches,'Acento',x-.18,x+.18,.39,.06,roof+.08,roof+1.10)
        for obj in (spans,arches,joints):
            obj.finish()

    def tower_faces(self):
        reset = self.level(self.podium)
        crown = self.level(self.tall)
        outlines = Part(2, 'Cajones de hormigón y costillas')
        steps = Part(4, 'Mid Losas profundas y muros de retorno')
        glass = Part(3, 'Mid Ventanas y puertas retranqueadas')
        rails = Part(4, 'Near Barandales y voladizos')
        frames = Part(3, 'Near Cancelería y ventanas laterales')
        for edge_index,e in enumerate(self.sides):
            check()
            w = e.length
            if w < 4:
                continue
            front = e.u>.6
            flank = abs(e.u)<.45
            middle = front and w>12
            if flank:
                a,b = self.slot(e)
                recess = self.d['revealM']
                # White-edged opening between solid salmon end walls.
                for t in (a-.17,b):
                    e.bar(outlines,'Acento',t,t+.17,.17,-.04,reset,crown)
                for n in range(self.podium,self.tall):
                    z,y = self.level(n),self.level(n+1)
                    for x in (a+.58,b-1.45):
                        e.panel(glass,'Sombra',x,x+.9,-recess+.035,z+.44,y-.57)
                        e.bar(frames,'Alero',x-.05,x+.95,-recess+.14,-recess+.04,z+.38,z+.51,False)
                    # Recess lips cast a shadow into the two service bays.
                    e.bar(steps,'Marfil',a+.015,b-.015,.13,-recess,z-.07,z+.14,False)
                    for s,t in ((.62,a-.78),(b+.78,w-.65)):
                        e.bar(steps,'Acento',s,t,.48,.01,z+.18,z+.42,False)
                        e.panel(frames,'Cornisa',s,t,.02,z+.07,z+.17)
                continue
            if middle:
                # A broad glazed central gallery projects ahead of the two
                # balconies. Sealed floor ends have visible soffit faces.
                for f in (.045,.955):
                    t=f*w
                    e.bar(outlines,'Pintura',t-.28,t+.28,.56,.005,reset,crown)
            elif front:
                for x in (.15,w-.64):
                    e.bar(outlines,'Pintura',x,x+.49,self.d['balconyM']-.07,.01,reset,crown)
            else:
                for x in (.16,w*.33,w*.66,w-.63):
                    e.bar(outlines,'Pintura',x,x+.43,.5,.01,reset,crown)
            for level in range(self.podium,self.tall):
                z,y=self.level(level),self.level(level+1)
                tint = ('Vidrio','Humo','Vidrio','Agua')[(level//5+edge_index)%4]
                if front and not middle:
                    left,right=.58,w-.58
                    depth=self.d['balconyM']
                    e.panel(glass,'Retranqueo',left,right,.035,z+.26,y-.12)
                    e.panel(glass,tint,left+.32,right-.22,.05,z+.29,y-.19)
                    e.bar(steps,'Alero',.07,w-.07,depth,0,z-.19,z+.115)
                    e.bar(steps,'Pintura',.12,w-.12,depth-.055,depth-.20,z+.115,z+.71,False)
                    e.bar(rails,'Acento',.11,w-.11,depth-.03,depth-.21,z+.71,z+.79,False)
                    e.panel(rails,'Reflejo',left,right,depth-.19,z+.79,z+1.105)
                    e.panel(rails,'Marfil',left,right,depth-.17,z+1.11,z+1.16)
                    for i in range(1,4):
                        t=left+(right-left)*i/4
                        e.panel(frames,'Lino',t-.046,t+.046,.08,z+.29,y-.19)
                    if level%3==1:
                        t=left+.3 if edge_index%2 else right-1.35
                        e.bar(rails,'Lino',t,t+1.01,.52,.055,z+.84,z+1.46)
                        e.panel(rails,'Titanio',t+.15,t+.84,.54,z+.94,z+1.34)
                elif middle:
                    left,right=1.16,w-1.16
                    e.panel(glass,tint,left,right,.055,z+.65,y-.19)
                    e.bar(steps,'Acento',left-.39,right+.39,.61,.02,z-.12,z+.1)
                    e.bar(steps,'Pintura',left,right,.32,.035,z+.1,z+.53,False)
                    for i in range(1,8):
                        x=left+(right-left)*i/8
                        e.panel(frames,'Lino',x-.047,x+.047,.115,z+.62,y-.19)
                        if (i+2*level)%7==0:
                            e.panel(frames,'Reflejo',x+.05,x+(right-left)/8-.08,.079,z+.69,y-.26)
                else:
                    # The back is undocumented. Restrained glazing and
                    # three structural bays avoid borrowing the street arcade.
                    for i in range(3):
                        a,b=w*i/3+.75,w*(i+1)/3-.5
                        e.panel(glass,tint,a,b,.035,z+.69,y-.26)
                        x=(a+b)/2
                        e.panel(frames,'Aluminio',x-.08,x+.08,.06,z+.69,y-.26)
                    e.bar(steps,'Acento',.2,w-.2,.31,.015,z-.1,z+.13,False)
            if front:
                e.bar(outlines,'Marfil',.12,w-.12,1.47 if not middle else .76,.001,
                      crown-.27,crown+.21)
                e.bar(outlines,'Pintura',.22,w-.22,.27,.06,crown+.21,crown+.86)
        for obj in (outlines,steps,glass,rails,frames):
            obj.finish()

    def crown(self):
        """Two separate shallow drums and red pyramids on the skyline."""
        drum = Part(7, 'Tambor escalonado y aleros')
        peak = Part(7, 'Cubierta piramidal de teja')
        shutters = Part(6, 'Mid Celosías del remate')
        hips = Part(6, 'Near Limatesas y juntas del tejado')
        e = max((e for e in self.sides if e.u > .7), key=lambda e: e.length)
        # The offset, ventilation openings and roof pitch are estimates.
        # Keep the roof summit at the map height, not above a 159 m box.
        center = e.length/2 + (1.08 if self.id == 'meridien' else -.76)
        z = self.level(self.tall)
        top = self.d['heightM']
        mid = 11.28

        def rect(rx, ry):
            return [e.xy(center+x, -mid-y) for x, y in
                    ((-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry))]

        assert self.upper.covers(Polygon(rect(10.2, 6.98)))
        drum.prism('Pintura', rect(10.2, 6.95), z, z+1.56)
        drum.prism('Marfil', rect(10.2, 6.98), z+1.56, z+1.84)
        drum.prism('Pintura', rect(7.3, 6.19), z+1.84, top-6.38)
        drum.prism('Lino', rect(7.68, 6.52), top-6.38, top-6.04, 'Acento')
        for u, v in ((center-7.21, center-2.36), (center+2.36, center+7.21)):
            for h in (z+2.06, z+4.52):
                e.bar(shutters, 'Humo', u, v, -mid+6.26, -mid+6.14, h, h+1.72)
                e.bar(shutters, 'Alero', u-.07, v+.07, -mid+6.5, -mid+6.17, h-.18, h)
                for j in range(1, 4):
                    t = u+(v-u)*j/4
                    e.panel(hips, 'Aluminio', t-.04, t+.04, -mid+6.31, h, h+1.72)
        tip = (*e.xy(center, -mid), top)
        ring = rect(7.42, 6.34)
        for i in range(4):
            a, b = (*ring[i-1], top-6.04), (*ring[i], top-6.04)
            peak.face('Teja', a, b, tip)
            # Narrow raised hips, kept below the same peak.
            def point(t, f):
                return tuple((1-t)*(a[j]*(1-f)+b[j]*f)+tip[j]*t+
                             (.045 if j == 2 else 0) for j in range(3))
            for k in (0, .984):
                hips.face('Barro', point(0, k), point(0, k+.016),
                          point(.972, k+.016), point(.972, k))
            for k in range(1, 13):
                t = k/14
                hips.face('Barro', point(t, .02), point(t, .98),
                          point(t+.007, .98), point(t+.007, .02))
        for obj in (drum, peak, shutters, hips):
            obj.finish()

    def gallery(self):
        """Light vertical bay frames and the glazed belt visible from the bay."""
        posts = Part(4, 'Pilastras blancas y pisos de transición')
        split = Part(3, 'Mid Huecos gemelos de esquina')
        detail = Part(3, 'Near Retornos y perfil de balcones')
        lo, hi = self.level(self.podium), self.level(self.tall)
        for e in self.sides:
            if e.u < .7 or e.length < 4:
                continue
            w = e.length
            if w > 12:
                e.bar(posts, 'Acento', w/2-.13, w/2+.13, .43, 0, lo, self.level(34))
                for x in (.98, w-1.28):
                    e.bar(posts, 'Alero', x, x+.3, .68, 0, lo, hi)
                for start, end in ((24, 26), (44, 46)):
                    low, high = self.level(start), self.level(end)
                    e.bar(posts, 'Acento', .2, w-.2, .87, 0, low-.3, low+.22)
                    e.bar(posts, 'Marfil', .2, w-.2, .85, 0, high-.27, high+.15)
                    for a, b in ((1.38, w/2-.26), (w/2+.26, w-1.38)):
                        e.bar(split, 'Agua', a, b, .67, .18, low+.22, high-.27)
                        for x in (a, b):
                            e.bar(posts, 'Alero', x-.14, x+.14, .91, .25, low, high)
                        for j in range(1, 5):
                            x = a+(b-a)*j/5
                            e.bar(detail, 'Lino', x-.04, x+.04, .77, .66, low+.22, high-.27)
                continue
            # Pairs of recessed side bays. Make their returns visible from a
            # glancing angle and keep the middle bay forward of the balconies.
            e.bar(posts, 'Alero', w/2-.13, w/2+.13, 1.46, -.016, lo, hi)
            for n in range(self.podium, self.tall):
                z = self.level(n)
                e.bar(split, 'Marfil', .08, w-.08, 1.42, .89, z+.78, z+.93)
                for t in (.29, w-.37):
                    e.bar(detail, 'Acento', t, t+.079, 1.45, 1.13, z+.94, z+2.94)
        for obj in (posts, split, detail):
            obj.finish()

    def rosettes(self):
        """The west podium has a largely solid wall above the arcades."""
        port = Part(3, 'Mid Óculos de Vista Marina')
        ring = Part(3, 'Near Anillos y vierteaguas')
        for e in edges(self.base):
            if e.u < .7 or e.length < 5:
                continue
            count = 2 if e.length > 12 else 1
            for j in range(count):
                s = (j+.5)*e.length/count
                h = self.level(4)+1.72

                def arc(k, r, d):
                    angle = k*pi/10
                    return (*e.xy(s+r*cos(angle), d), h+r*sin(angle))
                for k in range(20):
                    port.face('Agua', (*e.xy(s, .04), h), arc(k, .78, .04), arc(k+1, .78, .04))
                    port.face('Marfil', arc(k, .78, .31), arc(k, 1.02, .31),
                              arc(k+1, 1.02, .31), arc(k+1, .78, .31))
                    ring.face('Lino', arc(k, .78, .04), arc(k, .78, .31),
                              arc(k+1, .78, .31), arc(k+1, .78, .04))
                    ring.face('Acento', arc(k, 1.02, .31), arc(k, 1.02, .01),
                              arc(k+1, 1.02, .01), arc(k+1, 1.02, .31))
            for z in (self.level(4)-.08, self.level(5)+.17):
                e.bar(port, 'Lino', .12, e.length-.12, .39, .03, z, z+.19)
        port.finish()
        ring.finish()

    def build(self):
        PALETTE.update(Teja=('Paint','984338'), Barro=('Paint','b76042'),
                       Rosa=('Paint','b78675'))
        self.setup()
        self.structure()
        self.colonnade()
        self.arrivals()
        self.podium_windows()
        self.tower_faces()
        if self.id == 'vistamarina':
            self.rosettes()
        self.gallery()
        self.crown()
        self.finish()
