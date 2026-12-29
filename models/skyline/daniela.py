"""Estimated residential design, no verified photographs.
Footprint: © OpenStreetMap contributors, ODbL 1.0, w1093272146 v2,
Geofabrik Panama 2026-12-26. Four mapped levels; architecture and height
are estimates. Model zero 5.72 m; estimated ground 5.729–6.582 m.
Calle 31 doorway midpoint X,Z -1596.6164, 400.5968; sill 1.04 / 6.76 m.
Estimated opening 1.80 m wide, 2.24 m high; clear height above threshold 2.195 m.
Side exposure is an assumption; the H2O-facing side is treated as party wall.
"""
from math import dist
from shapely.geometry import Polygon, Point
from shapely.ops import triangulate
from treinta import Part, ring, build, mix, edges

PALETTE = {'base':('Concrete','c5bcaa'), 'wall':('Paint','eae3d4'),
           'shade':('Concrete','cfc4b0'), 'glass':('Glass','42616a'),
           'metal':('Metal','445653'), 'bronze':('Metal','a98565'),
           'trim':('Metal','c4b69d'), 'rail':('Metal','b6b3a6')}
COLLECTIONS = ('Plinth', 'Walls and reveals', 'Roof and coping', 'Glazing',
               'Shades', 'Railings and divisions', 'Lobby')

def model():
    r = ring('daniela',1093272146)
    poly = Polygon(r)
    assert poly.is_valid and len(r)==10
    inside = poly.buffer(1e-7)
    base=Part(1,'Plinth'); base.prism('base',r,0,1); base.finish()
    walls=Part(2,'Walls and reveals')
    glass=Part(4,'Recessed glazing and doors') # present at every detail level
    shades=Part(5,'Mid Inset shade ledges')
    detail=Part(6,'Near Railings and glazing divisions')
    lobby=Part(7,'Mid Lobby and window surrounds')
    levels=[(1,3.45),(3.45,6.38),(6.38,9.31),(9.31,12.25)]
    for k,(a,b) in edges(r):
        length=dist(a,b)
        normal=(-(b[1]-a[1])/length,(b[0]-a[0])/length)
        door_left,door_right=.5-.9/length,.5+.9/length
        def pt(t,d=0):
            p=mix(a,b,t); return (p[0]+normal[0]*d,p[1]+normal[1]*d)
        def face(part,mat,x,y,d,z1,z2):
            p,q=pt(x,d),pt(y,d)
            part.face(mat,(*p,z1),(*q,z1),(*q,z2),(*p,z2))
        def bar(part,mat,x,y,d1,d2,z1,z2):
            if y<=x: return
            p=[pt(x,d1),pt(y,d1),pt(y,d2),pt(x,d2)]
            assert inside.covers(Polygon(p)), (k,p)
            part.prism(mat,p,z1,z2)
        # H2O-facing side and short corner are treated as party walls.
        enabled=k in (2,3,4,5,6,7,8)
        n=max(1,int((length-1.6)/4.4)) if enabled else 0
        for floor,(lo,hi) in enumerate(levels):
            band=.13
            if k==8 and floor==0:
                face(walls,'shade',0,door_left,0,lo,lo+band)
                face(walls,'shade',door_right,1,0,lo,lo+band)
                face(walls,'shade',door_left,door_right,0,lo,1.04)
            else:
                face(walls,'shade',0,1,0,lo,lo+band)
            low=lo+band
            spans=[]
            if enabled:
                if k==8 and floor==0:
                    spans=[(.10,.19,'window'),(.27,.36,'window'),(door_left,door_right,'door'),(.64,.73,'window'),(.81,.90,'window')]
                elif floor>0 or k in (2,4,6,7):
                    spans=[((j+.22)/n,(j+.78)/n,'window') for j in range(n)]
            last=0
            for x,y,kind in spans:
                bottom=1.04 if kind=='door' else (1.45 if floor==0 else lo+.42)
                top=(3.28 if kind=='door' else 3.03) if floor==0 else hi-.35
                face(walls,'wall',last,x,0,low,hi)
                face(walls,'wall',x,y,0,low,bottom) if bottom>low+1e-6 else None
                face(walls,'wall',x,y,0,top,hi)
                p,q,s,t=pt(x),pt(y),pt(x,.22),pt(y,.22)
                # Winding points into the aperture: left +tangent, right -tangent,
                # soffit downward and sill upward.
                finish='bronze' if kind=='door' else 'shade'
                walls.face(finish,(*p,bottom),(*s,bottom),(*s,top),(*p,top))
                walls.face(finish,(*t,bottom),(*q,bottom),(*q,top),(*t,top))
                walls.face(finish,(*p,top),(*s,top),(*t,top),(*q,top))
                walls.face('shade',(*p,bottom),(*q,bottom),(*t,bottom),(*s,bottom))
                face(glass,'glass',x,y,.22,bottom,top)
                if kind=='window':
                    bar(shades,'shade',x,y,.025,.65,top-.10,top)
                    frame=.045/length
                    for left,right in ((x,x+frame),(y-frame,y)):
                        bar(lobby,'trim',left,right,.145,.19,bottom,top-.045)
                    bar(lobby,'trim',x,y,.145,.19,top-.045,top)
                    bar(detail,'trim',(x+y)/2-.001,(x+y)/2+.001,.15,.19,bottom+.02,top-.045)
                    if floor>0:
                        for z in (lo+.57,lo+1.05): bar(detail,'rail',x,y,.035,.075,z,z+.055)
                        for t0 in (x+.015,(x+y)/2,y-.015):
                            bar(detail,'rail',t0-.0015,t0+.0015,.035,.075,lo+.53,lo+1.11)
                else:
                    mid=(x+y)/2
                    frame=.045/length
                    for left,right in ((x,x+frame),(y-frame,y)):
                        bar(lobby,'bronze',left,right,.12,.19,bottom,top-.045)
                    bar(lobby,'bronze',x,y,.12,.19,top-.045,top)
                    bar(lobby,'bronze',mid-.012/length,mid+.012/length,.12,.19,bottom,top-.045)
                    for t0 in (mid-.13/length,mid+.13/length):
                        bar(lobby,'trim',t0-.012/length,t0+.012/length,.075,.12,1.85,2.18)
                last=y
            face(walls,'wall',last,1,0,low,hi)
    walls.finish(); glass.finish(); shades.finish(); detail.finish(); lobby.finish()
    roof=Part(3,'Roof with recessed parapet and coping')
    inner=poly.buffer(-.22,join_style='mitre')
    c=inner.representative_point(); box=Point(c.x,c.y).buffer(.32,cap_style='square')
    assert inner.covers(box)
    surface=inner.difference(box)
    for tri in triangulate(surface):
        if surface.buffer(1e-7).covers(tri):
            roof.face('shade',*((x,y,12.25) for x,y in list(tri.exterior.coords)[:-1]))
    perimeter=poly.difference(inner)
    for tri in triangulate(perimeter):
        if perimeter.covers(tri.representative_point()) and perimeter.buffer(1e-7).covers(tri):
            pts=list(tri.exterior.coords)[:-1]
            # Only top faces: the wall below and inner reveal close the parapet.
            roof.face('shade',*((x,y,12.8) for x,y in pts))
    for boundary, reverse in [(r,False),(list(inner.exterior.coords)[:-1],True)]:
        # inner ring orientation comes from Shapely; orient towards courtyard.
        for _,(p,q) in edges(boundary):
            roof.face('shade',(*p,12.25),(*q,12.25),(*q,12.8),(*p,12.8))
    # Small, inset roof utility block.
    u=list(box.exterior.coords)[:-1]
    roof.face('shade',*((x,y,12.55) for x,y in reversed(u)))
    for _,(p,q) in edges(u):
        roof.face('shade',(*q,12.25),(*p,12.25),(*p,12.55),(*q,12.55))
    roof.finish()

if __name__=='__main__':
    build('daniela',PALETTE,COLLECTIONS,model)
