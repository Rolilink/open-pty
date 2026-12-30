"""Two Balboa apartment towers with recessed, open courts.

The approved outlines carry no height or floor tags. The two reversible
profiles in the plan files are inferred from the ordered street sequence.
Map data © OpenStreetMap contributors, ODbL 1.0. See bayfront.md.
"""
# SPDX-License-Identifier: CC0-1.0
from shapely import Polygon

from balboa_kit import Part, cap, edges, wall
from balboa_rectangles import AvenueBlock


class CourtTower(AvenueBlock):
    def __init__(self,filename):
        super().__init__(filename)
        spec=self.d['facadeProfile']
        self.warm=self.id=='bayfront'
        self.spec=spec
        self.limit=self.tall if self.warm else self.tall-2
        self.shoulder=self.level(self.limit)
        self.sea=self.street_edge
        # Keep the street axis and a deep north return. Leave the back
        # of each mapped outline for the lower podium and its roof.
        self.start=spec['margin']
        self.width=self.sea.length-2*self.start
        self.depth=spec['depth']
        self.front=spec['setback']
        self.upper=self.box(0,self.width,0,self.depth)
        self.tiers=[(0,self.podium,self.base),(self.podium,self.tall,self.upper)]
        if not self.base.covers(self.upper.buffer(1.85,join_style='mitre')):
            raise ValueError(('upper fit',self.width,self.depth,self.base.bounds))
        self.cut0=spec['firstTier']
        self.cut1=self.cut0+spec['openTiers']
        self.lo=self.level(self.cut0)
        self.hi=self.level(self.cut1)
        self.a=self.depth*spec['firstOpen']/spec['bays']
        self.b=self.depth*spec['lastOpen']/spec['bays']

    def pt(self,x,d):
        return self.sea.xy(self.start+x,-self.front-d)

    def box(self,x0,x1,d0,d1):
        return Polygon([self.pt(x,d) for x,d in ((x0,d0),(x1,d0),(x1,d1),(x0,d1))])

    def shell(self):
        for title,p,low,high,m in [
            ('Vestíbulo retirado',self.lobby,0,self.head,'Retranqueo'),
            ('Estacionamiento y base',self.base,self.head,self.transfer,'Sombra')]:
            s=Part(1,title)
            for e in edges(p):
                wall(s,m,e.a,e.b,low,high)
            if p is self.lobby:
                cap(s,p,0,'Base',True)
                cap(s,self.base.difference(p),self.sill,'Rampa')
            else:
                cap(s,p.difference(self.lobby),low,'Lino',True)
                cap(s,p.difference(self.upper),high,'Cubierta')
            s.finish()
        # Split the occupied volume around an actual through opening. No
        # opaque glass plate or hidden core runs through the court.
        s=Part(1,'Fuste abierto')
        trim=Part(4,'Patio · losas y muros interiores')
        colour='Acento' if self.warm else 'Acero'
        for e in edges(self.upper):
            if abs(e.u)>.8:
                wall(s,'Vidrio',e.a,e.b,self.transfer,self.shoulder)
                continue
            x,y=(self.a,self.b) if e.v>0 else (self.depth-self.b,self.depth-self.a)
            for i,j,lo,hi in [(0,x,self.transfer,self.shoulder),(x,y,self.transfer,self.lo),
                              (x,y,self.hi,self.shoulder),(y,e.length,self.transfer,self.shoulder)]:
                e.panel(s,'Vidrio',i,j,0,lo,hi)
        if self.warm:
            cap(s,self.upper,self.top,'Cubierta')
        else:
            self.setbacks()
        hole=self.box(0,self.width,self.a,self.b)
        cap(trim,hole,self.lo,'Rampa')
        cap(trim,hole,self.hi,colour,True)
        for z in (self.a,self.b):
            p,q=self.pt(0,z),self.pt(self.width,z)
            if z==self.a:
                p,q=q,p
            wall(trim,colour,p,q,self.lo,self.hi)
        s.finish()
        trim.finish()

    def setbacks(self):
        # Two exposed terrace roofs step above Grandbay's main outline.
        # The crown and actual pitch remain estimates.
        s=Part(7,'Remate · terrazas escalonadas')
        r=Part(7,'Mid Remate · antepechos y costillas')
        inner=self.upper
        for step in range(2):
            h=self.level(self.tall-2+step)
            top=self.level(self.tall-1+step)
            lower=inner
            inset=1.15+step*1.03
            inner=self.box(inset,self.width-inset,2.8+2.81*step,self.depth-(1.65+2.71*step))
            cap(s,lower.difference(inner),h,'Cubierta')
            for e in edges(inner):
                wall(s,'Humo',e.a,e.b,h,top)
                e.bar(s,'Pintura',0,e.length,.64,-.07,top-.21,top+.18)
                for k in range(1,13):
                    x=e.length*k/13
                    e.bar(r,'Aluminio',x-.062,x+.062,.19,-.03,h+.04,top-.23)
            for e in edges(lower):
                e.bar(r,'Agua',.17,e.length-.17,.026,-.09,h+.18,h+1.04)
                e.bar(r,'Lino',.16,e.length-.16,.07,-.14,h+1.04,h+1.16)
        cap(s,inner,self.top,'Cubierta')
        self.tiers[-1]=(self.limit,self.tall,inner)
        s.finish()
        r.finish()

    def court_detail(self):
        # Shade and coloured jambs on the long faces. Leave a clear gap
        # around the structures instead of painting a rectangle on the glass.
        part=Part(4,'Galería alta · testas de hormigón')
        frame=Part(4,'Mid Galería alta · travesaños')
        for e in edges(self.upper):
            if abs(e.v)<.8:
                continue
            a,b=(self.a,self.b) if e.v>0 else (self.depth-self.b,self.depth-self.a)
            w=b-a
            edge='Acento' if self.warm else 'Titanio'
            for left in [a+.15,b-.63]:
                e.bar(part,edge,left,left+.48,.022,-2.33,self.lo+.08,self.hi-.07)
            h=.48*self.lo+.52*self.hi
            e.bar(frame,'Marfil',a+.07,b-.07,.63,-.28,h-.097,h+.093)
            for j in range(1,4):
                x=a+j*w/4
                e.bar(frame,'Marfil',x-.122,x+.122,.68,-.16,self.lo+.18,self.hi-.12)
            if self.warm:
                # Diagonal braces sit one bay behind the outer frame.
                for i,j in [(1,2),(3,2)]:
                    x=a+w*i/4
                    thickness=.21
                    y=a+w*j/4+(thickness+.035)*(i-j)
                    for k in range(2):
                        d=-1.35-k*.28
                        pts=[(*e.xy(x-thickness,d),h),(*e.xy(x+thickness,d),h),
                             (*e.xy(y+thickness,d),self.hi-.044),(*e.xy(y-thickness,d),self.hi-.044)]
                        if not k:
                            front=pts
                            frame.face('Lino',*pts)
                        else:
                            frame.face('Lino',*reversed(pts))
                            for t in range(4):
                                s=(t+1)%4
                                frame.face('Cornisa',front[t],pts[t],pts[s],front[s])
        part.finish()
        frame.finish()

    def garage(self):
        plain=Part(2,'Podio · losas')
        ribs=Part(2,'Mid Podio · paneles y celosías')
        blades=Part(3,'Near Podio · ventilación')
        for e in edges(self.base):
            w=e.length
            n=max(1,round(w/5.36))
            for i in range(1,self.podium):
                z=self.level(i)
                e.bar(plain,'Lino' if self.warm else 'Cornisa',0,w,.34,-.03,z-.35,z+.43)
                e.bar(ribs,'Agua' if self.warm else 'Humo',0,w,.13,-.04,z+.47,z+1.42)
                for y in [1.59,1.93,2.27,2.61]:
                    e.bar(blades,'Aluminio',.06,w-.06,.258,.08,z+y,z+y+.102,False)
            for j in range(1,n):
                x=j*w/n
                e.bar(ribs,'Pintura',x-.108,x+.108,.31,-.05,self.head,self.transfer)
            e.bar(plain,'Pintura',0,w,.45,-.08,self.transfer-.56,self.transfer+.19)
            if w>12:
                e.bar(ribs,'Aluminio',.16,w-.16,.27,-.055,self.transfer+.82,self.transfer+.932)
                for j in range(n):
                    x=(j+.5)*w/n
                    e.bar(blades,'Titanio',x-.044,x+.044,.22,.04,self.transfer+.19,self.transfer+.89)
        for p in (plain,ribs,blades):
            p.finish()

    def balconies(self):
        blades=Part(2,'Retícula alta · machones')
        decks=Part(3,'Mid Balcones · vuelos escalonados')
        glass=Part(3,'Mid Balcones · vidrio')
        caprail=Part(4,'Near Balcones · barandales')
        panes=Part(4,'Near Balcones · división de ventanas')
        max_d=self.spec['projectionM']
        for e in edges(self.upper):
            long=abs(e.v)>.85
            front=e.u>.85
            n=self.spec['bays'] if long else (5 if self.warm else 6)
            bay=e.length/n
            a,b=self.spec['firstOpen'],self.spec['lastOpen']
            if e.v<0:
                a,b=n-b,n-a
            for k in range(n+1):
                x=k*bay
                # The two opening jambs are broader than the ordinary mullions.
                end=k==0 or k==n
                jamb=long and k in (a,b)
                half=.238 if end or jamb else .113
                depth=max_d+.094 if end or jamb else (.65 if self.warm else .29)
                if not self.warm and end:
                    # A stepped head on the end posts of Grandbay.
                    stop=self.level(self.tall-2)
                else:
                    stop=self.shoulder+.20
                if long and a<k<b:
                    # Slender posts across the open court can be seen from the
                    # approach. Keep them separate from the two occupied wings.
                    e.bar(blades,'Pintura',x-half,x+half,depth,-.018,self.transfer,self.lo)
                    e.bar(blades,'Lino',x-.106,x+.106,.32,-.066,self.lo,self.hi)
                    e.bar(blades,'Pintura',x-half,x+half,depth,-.018,self.hi,stop)
                else:
                    e.bar(blades,'Pintura',x-half,x+half,depth,-.018,self.transfer,stop)
            for i in range(self.podium,self.limit):
                z=self.level(i)
                opening=long and self.cut0<=i<self.cut1
                preceding=0.
                for k in range(n):
                    if opening and a<=k<b:
                        preceding=0.
                        continue
                    x=k*bay
                    right=x+bay
                    # Recess middle bays, deepen balcony groups and stagger
                    # their outer ends. Long sides remain distinct from returns.
                    if self.warm:
                        reach=(.39,.74,1,.81)[(k+((i//2)%2 if 2<=k<n-2 else 1))%4]
                        if a<=k<b and i<self.cut0:
                            reach=(1,.51)[(k+i//2)%2]
                    else:
                        reach=(1,.68,.42,.78,.91)[(k+(i//3 if k<n/2 else 1))%5]
                        if k in (0,1,n-2,n-1):
                            reach=1 if i%5 else .68
                    if not long:
                        reach=(.48 if abs(k+.5-n/2)<1 else 1) if front else .32
                    if not self.warm and i>=self.limit-2 and k in (0,n-1):
                        reach=.20
                    depth=max_d*reach
                    part=blades if i in (self.podium,self.cut0,self.cut1) or i%5==0 else decks
                    finish='Lino' if self.warm else 'Pintura'
                    e.bar(part,finish,x,right,depth,-.012,z-.12,z+.16,False)
                    # Seal only the exposed return instead of placing two
                    # coplanar cheeks between adjacent slabs of equal reach.
                    if abs(depth-preceding)>.001:
                        wall(part,finish,e.xy(x,preceding),e.xy(x,depth),z-.12,z+.16)
                    if k==n-1 or (opening and k==a-1):
                        wall(part,finish,e.xy(right,depth),e.xy(right,0),z-.12,z+.16)
                    preceding=depth
                    # Keep the edge of the section bright. Return the outer
                    # cheek against the window plane at the less deep bays.
                    tint='Agua' if (k+i//4)%3 else 'Reflejo'
                    e.bar(glass,tint,x+.08,right-.08,depth-.026,depth-.108,z+.165,z+1.088,False)
                    e.bar(caprail,'Aluminio',x+.04,right-.04,depth,depth-.114,z+1.088,z+1.153,False)
                    for j in (1,2):
                        u=x+j*bay/3
                        e.panel(panes,'Titanio',u-.035,u+.035,.044,z+.20,self.level(i+1)-.131)
                        e.panel(caprail,'Marfil',u-.021,u+.021,depth-.009,z+.18,z+1.098)
                    if long and ((k==1 and self.warm) or (k+2==n and not self.warm)):
                        e.bar(panes,'Humo',x+.26,x+.99,.101,.002,z+.19,z+2.88)
                        for q in range(6):
                            h=z+.4+q*.39
                            e.panel(panes,'Aluminio',x+.26,x+.99,.119,h,h+.068)
            if long:
                x,y=a*bay,b*bay
                # The recessed soffit, two cross beams and sheltered parapet
                # remain visible even after the thin balcony rails drop out.
                e.bar(blades,'Pintura',x,y,max_d+.035,-.012,self.lo-.21,self.lo+.18)
                e.bar(blades,'Pintura',x,y,max_d+.035,-.012,self.hi-.184,self.hi+.14)
                for z in (self.lo+1.05,self.lo+(self.hi-self.lo)*.46):
                    e.bar(decks,'Aluminio',x+.15,y-.15,.44,.044,z,z+.139)
                e.panel(glass,'Agua',x+.12,y-.12,.357,self.lo+.155,self.lo+1.05)
            e.bar(blades,'Pintura',-.14,e.length+.14,.58,-.095,self.shoulder-.49,self.shoulder+.297)
        for p in (blades,decks,glass,caprail,panes):
            p.finish()

    def roof_canopy(self):
        # Leave the central ventilation machinery clear. The east approach
        # shows a small overhanging top frame above an offset glass box.
        s=Part(7,'Azotea · remate sobre la bahía')
        g=Part(7,'Mid Pabellón y aleros')
        r=Part(7,'Near Claraboyas y costillas')
        L=self.width
        a,b=(.16*L,.73*L) if self.warm else (.20*L,.87*L)
        z=self.top
        shift=0 if self.warm else 5.63
        h=self.d['heightM']-(1.32 if self.warm else .48)
        # Use the front and back edges of the cap to bind supports to the
        # actual roof instead of floating a billboard above the skyline.
        for x in (a,a+(b-a)*.5,b):
            s.prism('Pintura',[self.pt(i,j+shift) for i,j in ((x-.16,1.03),(x+.16,1.03),
                         (x+.16,1.39),(x-.16,1.39))],z,h-.16)
        g.prism('Humo',list(self.box(a+.16,b-.16,1.64+shift,7.9+shift).exterior.coords)[:-1],z,h-.16)
        s.prism('Marfil',list(self.box(a-.67,b+.83,.21+shift,8.4+shift).exterior.coords)[:-1],h-.16,h)
        for j in range(1,12):
            x=self.start+a+(b-a)*j/12
            self.sea.bar(r,'Aluminio',x-.055,x+.055,-self.front-shift-1.56,-self.front-shift-1.72,z,h-.16)
        for part in (s,g,r):
            part.finish()

    def build(self):
        self.setup()
        self.shell()
        self.garage()
        self.balconies()
        self.court_detail()
        w=self.sea.length
        span=4.46 if self.warm else 6.12
        centre=w*(.44 if self.warm else .54)
        self.entrance_gallery(centre-span,centre+span,[2.13,w-5.37,w-2.13])
        if not self.warm:
            p=Part(5,'Mid Galería · soportes laterales')
            for j in range(4):
                x=1.25+j*1.52
                self.sea.bar(p,'Titanio',x-.13,x+.13,-.44,-.88,.0,self.head)
                self.sea.bar(p,'Pintura',x-.132,x+.132,-.37,-.44,.0,self.head)
            p.finish()
        self.plant()
        self.roof_canopy()
        self.finish()
