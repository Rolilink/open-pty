"""Editable Balboa tower sections. Each file supplies its own OSM plan and finishes."""
# SPDX-License-Identifier: CC0-1.0
import json
import os
from math import atan2, cos, dist, pi, sin
from pathlib import Path

from shapely import (Point, Polygon, constrained_delaunay_triangles, get_parts,
                     maximum_inscribed_circle, orient_polygons, union_all)

import point as kit
from point import Part, wall

PALETTE = {
    'Alero': ('Paint','edecea'), 'Lino': ('Paint','e2dfd6'),
    'Cornisa': ('Concrete','a9a69e'), 'Base': ('Concrete','817f7b'),
    'Cubierta': ('Concrete','bebfba'), 'Retranqueo': ('Glass','203441'),
    'Humo': ('Glass','375466'), 'Aluminio': ('Metal','abb3b3'),
    'Titanio': ('Metal','535f64'), 'Acero': ('Metal','3b444b'),
    'Reflejo': ('Glass','8cacb4'), 'Agua': ('Glass','588598'),
    'Ocre': ('Paint','d9a045'), 'Mar': ('Paint','4878a9'), 'Coral': ('Paint','bd6146'),
    'Palma': ('Paint','46704c'), 'Hoja': ('Paint','6e914d'),
    'Rampa': ('Concrete','aaa9a5'), 'Borde': ('Paint','e1ad46'),
    'Ventilador': ('Metal','6d7577'), 'Marfil': ('Paint','f6f3e9'),
}
COLLECTIONS = ('Cimentación y volumen', 'Placas y antepechos', 'Ventanas y marcos',
               'Galerías', 'Acceso', 'Cubiertas y equipos', 'Coronación')


def check():
    for p in (kit.ROOT.parents[1]/'.cache/PAUSE', Path(os.getenv('OPEN_PTY_PAUSE', '.cache/PAUSE'))):
        if p.exists() or p.is_symlink():
            raise SystemExit('Paused')


def components(shape):
    for g in get_parts(orient_polygons(shape)):
        if g.geom_type == 'Polygon' and g.area > .02:
            yield g


def cap(part, shape, z, color, down=False):
    for g in components(shape):
        for tri in constrained_delaunay_triangles(g).geoms:
            if tri.area < .00001:
                continue
            vs = list(tri.exterior.coords)[:-1]
            if tri.exterior.is_ccw == down:
                vs.reverse()
            part.face(color, *((*v,z) for v in vs))


class Edge:
    def __init__(self, a, b):
        self.a, self.b, self.length = a,b,dist(a,b)
        self.u = (b[0]-a[0])/self.length
        self.v = (b[1]-a[1])/self.length

    def xy(self, s, depth=0):
        return self.a[0]+s*self.u+depth*self.v, self.a[1]+s*self.v-depth*self.u

    def panel(self, part, color, a, b, depth, lo, hi):
        wall(part, color, self.xy(a,depth), self.xy(b,depth), lo,hi)

    def bar(self, part, color, a,b, front,back, lo,hi, sides=True):
        """Front, soffit and ledge. The open back meets the wall."""
        f,g = self.xy(a,front), self.xy(b,front)
        j,k = self.xy(a,back), self.xy(b,back)
        wall(part,color,f,g,lo,hi)
        part.face(color, (*f,hi),(*g,hi),(*k,hi),(*j,hi))
        part.face(color, (*j,lo),(*k,lo),(*g,lo),(*f,lo))
        if sides:
            wall(part,color,j,f,lo,hi)
            wall(part,color,g,k,lo,hi)


def edges(shape):
    for g in components(shape):
        for ring in [g.exterior, *g.interiors]:
            for a,b in zip(ring.coords, list(ring.coords)[1:]):
                if dist(a,b) > .01:
                    yield Edge(a,b)


class Tower:
    def __init__(self, filename):
        check()
        self.code = Path(filename).resolve()
        self.plan = p = json.loads(self.code.with_suffix('.plan.json').read_text())
        self.id = p['id']
        self.x, self.z = p['base']
        self.d = d = p['design']
        self.tall = d['levels']
        self.style = d['style']
        self.podium = d.get('podiumLevels', min(4, self.tall//4))
        features = p['features']
        def poly(r):
            return Polygon([(x-self.x,self.z-z) for x,z in r['p']])
        self.lot = poly(features[p['baseFeature']])
        sections = [(int(r['tags']['building:levels']),poly(r)) for k,r in features.items()
                    if k != p['baseFeature']]
        # Footprint levels are totals. Take unions at each change of section.
        self.tiers = []
        prev = 0
        for n in sorted({self.tall, *(v for v,_ in sections)}):
            shape = self.lot if not prev else union_all([g for h,g in sections if h >= n])
            shape = shape.intersection(self.lot).buffer(-.52,join_style='mitre').simplify(.018)
            assert not shape.is_empty and shape.is_valid and self.lot.covers(shape)
            self.tiers.append((prev,n,shape))
            prev = n
        if 'facadeProfile' in d and 'upperInsetM' not in d:
            # Pull the glazing plane inward to fit real balcony slabs within
            # the mapped exterior. Keep the ground contact and all step heights.
            if len(self.tiers) == 1 and self.tall > self.podium:
                shape = self.tiers[0][2]
                self.tiers = [(0,self.podium,shape),(self.podium,self.tall,shape)]
            for i,(start,end,shape) in enumerate(self.tiers):
                if start and end > self.podium:
                    amount = d['facadeProfile']['glazingInsetM']
                    glass = shape.buffer(-amount,join_style='mitre').simplify(.014)
                    if glass.is_valid and glass.area > .5*shape.area and self.lot.covers(glass):
                        self.tiers[i] = (start,end,glass)
        focus = d['frontXZ']
        goal = Point(focus[0]-self.x,self.z-focus[1])
        choices = [e for e in edges(self.tiers[0][2]) if e.length > 6]
        self.entrance = min(choices,key=lambda e:goal.distance(Point(e.xy(e.length/2))))
        self.span = min(d.get('widthM',9.),self.entrance.length-1.2)
        self.depth = d.get('depthM',3.7)
        while not self.tiers[0][2].buffer(.04).covers(self.opening()):
            self.depth -= .16
            assert self.depth > 1., self.id

    def opening(self):
        e = self.entrance
        a,b = (e.length-self.span)/2,(e.length+self.span)/2
        return Polygon([e.xy(a,.014), e.xy(b,.014), e.xy(b,-self.depth), e.xy(a,-self.depth)])

    def level(self, n):
        return self.d['firstSlabM']+(n-1)*self.d['pitchM'] if n else 0.

    def setup(self):
        p,d = self.plan,self.d
        kit.active = check
        kit.BLEND = self.code.with_suffix('.blend')
        kit.GLB = self.code.with_suffix('.glb')
        kit.TITLE,kit.ANGLE = p['title'],0
        kit.LAT,kit.LON = 8.97-self.z/110601, -79.52+self.x/109967
        kit.PALETTE = {**PALETTE, 'Vidrio':('Glass',d['glazing']), 'Sombra':('Glass',d['shadow']),
                       'Pintura':('Paint',d['wall']), 'Acento':('Paint',d['trim'])}
        kit.CREDIT = ' '.join([p['credit'], p['terrain']['credit'], p['terrain']['disclaimer'],
                               p['originalDetails'], 'See '+self.id+'.sources.json.'])
        kit.setup()
        kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
        scene = kit.bpy.context.scene
        scene['Survey'] = f"{p['baseFeature']} | {self.tall} levels | dimensions and detail estimated"
        scene['Origin'] = f"{self.x}, {self.z} | {d['groundM']} m EGM2008 | X east, Y north, Z up"
        scene['Notes'] = d['estimates']
        for i,name in enumerate(COLLECTIONS,1):
            kit.COLS[i].name = f'{i:02} {name}'
        from mathutils import Vector
        for screen in kit.bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    view = area.spaces.active.region_3d
                    view.view_location,view.view_distance = (0,0,d['heightM']*.46),d['heightM']*1.65
                    view.view_rotation = Vector((.66,.64,-.36)).to_track_quat('-Z','Y')

    def structure(self):
        for k,(start,end,shape) in enumerate(self.tiers):
            part = Part(1, f'Planta {start+1} a {end} · estructura')
            low,high = self.level(start),self.level(end)
            shell = shape
            if not start:
                shell = shape.difference(self.opening())
                cap(part,shell,low,'Base',True)
                cap(part,shape.difference(shell),self.level(1)-.48,'Cornisa',True)
                for edge in edges(shell):
                    wall(part,'Lino',edge.a,edge.b,0,self.level(1)-.48)
                low = self.level(1)-.48
            next_shape = self.tiers[k+1][2] if end < self.tall else Polygon()
            cap(part,shape.difference(next_shape),high,'Cubierta')
            for edge in edges(shape):
                color = 'Vidrio' if self.style=='office' and end>3 else 'Pintura'
                wall(part,color,edge.a,edge.b,low,high)
            part.finish()
        # The taller section and setback outlines stay legible at every distance.
        parapet = Part(2,'Remates y terrazas')
        for _,n,shape in self.tiers:
            for e in edges(shape):
                if e.length < .75:
                    continue
                e.bar(parapet,'Marfil',.025,e.length-.025,.085,.002,self.level(n)-.22,self.level(n)+.09,False)
        parapet.finish()

    def facade(self):
        shade,metal = Part(2,'Mid Entrepiso y sombras'),Part(3,'Near Montantes y reflejos')
        glass = Part(3,'Mid Paños de vidrio')
        balcony = Part(4,'Near Barandas y aleros')
        spine = Part(4,'Pilastras verticales')
        ground = Part(5,'Mid Locales y soportes')
        for phase,(start,end,shape) in enumerate(self.tiers):
            check()
            for side,e in enumerate(edges(shape)):
                w = e.length
                if w < 1.25:
                    continue
                office = self.style == 'office'
                gallery = self.style == 'gallery'
                main = w > (10 if office else 6)
                inset = min(w*.14,.48)
                a,b = inset,w-inset
                if not start and dist(e.a,self.entrance.a) > .001:
                    e.panel(ground,'Retranqueo',a,b,.035,.16,self.level(1)-.29)
                    count = max(1,round((b-a)/3.5))
                    for i in range(count+1):
                        t = a+(b-a)*i/count
                        e.bar(ground,'Pintura',t-.105,t+.105,.135,.01,.09,self.level(1)-.21)
                    e.bar(shade,'Acento' if office or gallery else 'Pintura',.1,w-.1,.265,0,self.level(1)-.42,self.level(1)-.08,False)
                if main and end > 6:
                    for offset in (.12,w-.36):
                        e.bar(spine,'Aluminio' if office else 'Pintura',offset,offset+.245,.19,0,
                              self.level(max(1,start)),self.level(end)-.24)
                for floor in range(max(1,start),end):
                    z,top = self.level(floor),self.level(floor+1)
                    podium = floor < self.podium and not office and not gallery
                    sill = .51 if office else (.86 if podium else .27)
                    color = 'Retranqueo' if podium else ('Sombra' if (side+floor//3)%3 else 'Vidrio')
                    if office:
                        color = 'Vidrio' if (side+floor//5)%2 else 'Humo'
                    e.panel(glass,color,a,b,.05,z+sill,top-.40)
                    edge_color = 'Acento' if gallery or (self.style=='ribbon' and floor%4==0) else 'Pintura'
                    if office and floor>=3:
                        edge_color = 'Sombra'
                    e.panel(shade,edge_color,.09,w-.09,.09,z-.18,z+.09)
                    if not main:
                        continue
                    count = max(2,round((b-a)/(2.15 if office else 3.35)))
                    step = (b-a)/count
                    for i in range(1,count):
                        t = a+i*step
                        e.panel(metal,'Aluminio' if office else 'Lino',t-.048,t+.048,.105,z+sill,top-.4)
                        if not podium and (i*7+floor*5+side)%11 < 2:
                            e.panel(metal,'Agua' if office else 'Humo',t+.06,t+.74*step,.074,z+sill+.035,top-.46)
                    if self.style == 'fins' and not podium and w>8:
                        for t in (a+.2,b-.3):
                            e.bar(balcony,'Acento',t,t+.14,.43,.06,z+.12,top-.06)
                    if self.style == 'terrace' and self.id=='colores' and floor>=self.podium and w>8:
                        t = a+.24 if side%2 else b-.65
                        e.panel(balcony,('Ocre','Mar','Coral')[((side+floor//5)%3)],t,t+.43,.457,z+.02,top-.03)
                    if podium:
                        for offset in (.99,1.32,1.65,1.98):
                            e.panel(balcony,'Aluminio',a,b,.16,z+offset,z+offset+.11)
                    elif office:
                        e.panel(balcony,'Aluminio',a,b,.14,z+.38,z+.46)
                        if floor%5 == 0:
                            e.bar(balcony,'Titanio',a,b,.27,.02,z+.12,z+.21,False)
                    else:
                        stagger = ((floor//3+side)%2)*.18*w if self.style=='terrace' else 0
                        u,v = a+stagger,b-(.18*w-stagger if self.style=='terrace' else 0)
                        e.bar(balcony,edge_color,u,v,.445,.01,z-.09,z+.095)
                        if self.style=='gallery':
                            for j in range(1,count*3):
                                t = u+(v-u)*j/(count*3)
                                e.panel(balcony,'Aluminio',t-.018,t+.018,.36,z+.1,z+1.02)
                        else:
                            e.panel(balcony,'Agua' if self.style=='ribbon' else 'Reflejo',u+.04,v-.04,.37,z+.12,z+.84)
                        e.panel(balcony,'Marfil',u,v,.38,z+.84,z+.935)
        for obj in (shade,glass,metal,balcony,spine,ground):
            if obj.faces:
                obj.finish()

        if 'facadeProfile' in self.d:
            from balboa_relief import embellish
            embellish(self)

    def street(self, bank=False):
        e = self.entrance
        c,d = e.length/2,self.depth
        a,b = c-self.span/2,c+self.span/2
        beam = Part(5,'Acceso y marquesina')
        lobby = Part(5,'Mid Puertas y umbral')
        trim = Part(5,'Near Tiradores, jambas y lámparas')
        to = self.level(1)-.5
        sill = self.d['frontRiseM']
        landing = sill+(.43 if bank else .14)
        u = -d+.055
        e.panel(beam,'Retranqueo',a+.05,b-.05,u,landing,to-.15)
        e.bar(beam,'Acento' if bank else 'Pintura',a-.27,b+.27,.42,-d,to-.91,to+.04)
        e.panel(lobby,'Marfil',a-.24,b+.24,.433,to-.90,to-.84)
        e.bar(lobby,'Aluminio',a,b,.27,.10,to-.98,to-.91)
        for j in range(6):
            t = a+.16+j*(b-a-.32)/5
            e.bar(lobby,'Titanio',t-.045,t+.045,u+.08,u,landing,to-.92)
        for j in (0,1):
            t = c+(.11 if j else -.11)
            e.bar(trim,'Marfil',t-.028,t+.028,u+.13,u+.035,landing+.79,landing+1.42)
        for j in range(4):
            t = a+(j+.5)*(b-a)/4
            e.bar(trim,'Marfil',t-.21,t+.21,-.72,-.94,to-.964,to-.917)
        for t in (a+.23,b-.23):
            e.bar(beam,'Pintura',t-.19,t+.19,.13,-.43,sill-.04,to-.91)
        # The first section follows the street grade, the rear arrives at the lobby.
        for t,v in ((a+.02,b-.02),):
            ramp = [(t,.38,sill),(v,.38,sill),(v,-d+.67,landing),(t,-d+.67,landing)]
            beam.face('Rampa', *((*e.xy(s,n),z) for s,n,z in ramp))
            e.bar(beam,'Rampa',t,v,-d+.67,-d+.01,landing-.11,landing)
            if bank:
                for m in (t+.30,v-.51):
                    beam.face('Borde',(*e.xy(m,.38),sill+.03),(*e.xy(m+.19,.38),sill+.03),
                              (*e.xy(m+.19,-d+.67),landing+.03),(*e.xy(m,-d+.67),landing+.03))
                e.bar(lobby,'Acento',a+.53,a+2.05,-.21,-2.72,sill+.11,to-.89)
                e.panel(trim,'Acero',a+.88,a+1.75,-.17,sill+.68,sill+1.91)
                e.panel(trim,'Reflejo',a+1,a+1.62,-.15,sill+1.29,sill+1.64)
                e.bar(trim,'Aluminio',a+.93,a+1.71,.03,-.2,sill+1.12,sill+1.18)
        # Split the street wall around the opening. Windows stop at each jamb.
        for u,v in ((.44,a-.35),(b+.35,e.length-.44)):
            if v-u < 1.15:
                continue
            e.panel(lobby,'Humo',u,v,.049,sill+.49,to-.21)
            n = max(2,round((v-u)/1.57))
            for i in range(n+1):
                t = u+(v-u)*i/n
                e.bar(trim,'Titanio',t-.046,t+.046,.14,.042,sill+.47,to-.16)
                if i < n and i%3 == 1:
                    e.panel(trim,'Vidrio',t+.05,t+(v-u)/n-.05,.071,sill+.51,to-.33)
            e.bar(lobby,'Aluminio',u,v,.16,.08,to-.75,to-.67)
            e.bar(lobby,'Cornisa',u-.14,v+.14,.28,.003,sill+.28,sill+.53)
            e.bar(lobby,'Acento',u-.16,v+.16,.32,.003,to-.14,to+.23)
            # Raised street planters and small, independently editable leaves.
            n = min(7,max(1,int((v-u)/1.28)))
            for i in range(n):
                t = u+(i+.5)*(v-u)/n
                for j in range(6):
                    r = .16+.035*(j%3)
                    z = sill+.54
                    x = t + .16*cos(3.1*i+j)
                    tip = (*e.xy(x+r*cos(2.4*j),.25+.14*sin(2.4*j)),z+.25+.36*((i+j)%4)/3)
                    pt = (*e.xy(t,.19),z)
                    mid = (*e.xy((t+x)/2,.26),z+.27)
                    trim.face('Palma' if j%2 else 'Hoja',pt,(*e.xy(t-.12,.27),z+.19),tip,mid)
                    trim.face('Palma' if j%2 else 'Hoja',tip,(*e.xy(t+.10,.31),z+.24),pt,mid)
        # Reveal the sliding doors even from a glancing angle.
        for side in (-1,1):
            t = c+side*1.22
            e.bar(trim,'Aluminio',t-.06,t+.06,-d+.18,-d+.04,landing,to-.91)
            q = c+side*(self.span/2-.36)
            e.panel(trim,'Acento',q-.105,q+.105,.156,landing+.04,to-.94)
        e.bar(trim,'Aluminio',a+.16,b-.16,-d+.24,-d+.08,landing+2.10,landing+2.19)
        for p in (beam,lobby,trim):
            p.finish()

    def plant(self):
        # Fit a penthouse and paired condensers inside the highest mapped section.
        top = self.level(self.tall)
        height = self.d['heightM']
        shape = max(components(self.tiers[-1][2]),key=lambda x:x.area)
        circle = maximum_inscribed_circle(shape,tolerance=.04)
        center,r = circle.coords[0], circle.length
        edge = max(edges(shape),key=lambda e:e.length)
        scale = min(1,r/6.1)
        frame = Edge(center,(center[0]+edge.u,center[1]+edge.v))
        def ring(a,b,y,t):
            return [frame.xy(s*scale,n*scale) for s,n in ((a,t),(b,t),(b,y),(a,y))]
        crown = Part(7,'Cuarto de máquinas')
        ducts = Part(6,'Equipos de cubierta')
        vents = Part(6,'Mid Ventilación')
        detail = Part(6,'Near Hélices y rejillas')
        crown.prism('Titanio' if self.style=='office' else 'Lino',ring(-4.2,3.8,-3.4,.78),top,height-.17)
        crown.prism('Marfil',ring(-4.36,3.96,-3.52,.9),height-.17,height,'Cornisa')
        for j in range(9):
            z = top+.54+(height-top-1.12)*j/9
            frame.panel(vents,'Acero',-3.52*scale,3.08*scale,.84*scale,z,z+.092)
        for i in (-1,1):
            s = i*1.8
            ducts.prism('Aluminio',ring(s-1.46,s+1.46,1.46,3.58),top,top+1.27,'Marfil')
            for k in (-1,1):
                at = s+k*.71
                def radial(a,q):
                    return frame.xy(scale*(at+q*cos(a)),scale*(2.52-q*sin(a)))
                pts = [radial(j*pi/8,.59) for j in range(16)]
                vents.prism('Acero',pts,top+1.29,top+1.39)
                for j in range(6):
                    a = j*pi/3
                    detail.face('Aluminio', *((*radial(a+da,q),top+1.41)
                                                 for q,da in ((.08,0),(.51,.17),(.48,.56),(.08,.51))))
            for j in range(7):
                z = top+.19+j*.14
                frame.panel(detail,'Acero',(s-1.30)*scale,(s+1.30)*scale,3.62*scale,z,z+.061)
        for p in (crown,ducts,vents,detail):
            p.finish()

    def finish(self):
        check()
        kit.save_reopen()
        tris = list(kit.geometry())
        counts = [sum(level <= i for *_,level in tris) for i in range(3)]
        assert counts[0] < counts[1] < counts[2]
        for lod in range(3):
            heights = [v[2] for vs,_,_,tier in tris if tier <= lod for v in vs]
            assert min(heights) == 0 and abs(max(heights)-self.d['heightM']) < .001
        kit.export(tris)
        print('BUILT',self.id,counts,'GLB bytes',kit.GLB.stat().st_size)
