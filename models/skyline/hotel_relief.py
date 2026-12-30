"""Le Méridien and the adjoining Vista Marina massing.

The street evidence resolves the cornice, repeated brackets and end bays.
Upper repetition and depths are estimates. No logo or photo is embedded.
"""
# SPDX-License-Identifier: CC0-1.0
from math import cos, pi, sin

from shapely import Polygon

from balboa_kit import Part, cap, edges, wall, check
from waterfront_kit import Waterfront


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
            count = max(1, round((length-1.48)/(3.7 if front else 4.5)))
            for i in range(count+1):
                t = .78+(length-1.56)*i/count
                self.beam(shape, 'Pintura', e, t-.34,t+.34,-.52,-1.22,0,top)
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
            n = max(1,round((length-1.4)/5.2)) if front else 1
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
            for i in range(4 if front or end else 1,self.podium):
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

    def build(self):
        self.setup()
        self.structure()
        self.colonnade()
        self.podium_windows()
        self.tower_faces()
        self.plant()
        self.finish()
