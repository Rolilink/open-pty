"""Grass polygons and underplanting on the Calidonia waterfront.

© OpenStreetMap contributors, ODbL 1.0. Only grass outlines are mapped.
Shrub positions, species, colours and garden details are estimates.
"""
from math import floor, radians, tau
from random import Random
from shapely import Polygon, box, constrained_delaunay_triangles, get_parts, set_precision
from cinta import PLAN, Part, blend, direction, disk, left, positive, shift


def turf(e):
    sheet=Part(7,"Lawn parcels · mapped grass margins")
    for ref in e.area["features"]:
        data=PLAN["features"][ref]
        if data["tags"].get("landuse")!="grass":
            continue
        poly=Polygon(e.way(ref[1:])).buffer(0)
        if not poly.area:
            continue
        # The long arterial median and outlying parcels continue as part
        # of the terrain map instead of crossing several scene boundaries.
        if max(abs(v) for v in poly.bounds)>345 or poly.bounds[0]+e.area["base"][0]<-1849:
            continue
        colour=("Meadow","Garden","Mint","Meadow")[int(ref[1:])%4]
        # Clip to cells to avoid long chords through a sloped embankment.
        # The 5 m DEM samples and these intersections use the city grid.
        a,b,c,d=poly.bounds
        east,south=e.area["base"]
        x0=floor((a+east)/5)*5-east
        y0=floor((b-south)/5)*5+south
        for x in range(x0,int(c)+6,5):
            for y in range(y0,int(d)+6,5):
                cell=box(x,y,x+5,y+5)
                if not poly.intersects(cell):
                    continue
                # SW to NE diagonal matches cutTerrain's two planes.
                def v(p):
                    return (*p,e.ground(p)+.102)
                if poly.contains(cell):
                    sheet.face(colour,v((x,y)),v((x+5,y)),v((x+5,y+5)))
                    sheet.face(colour,v((x,y)),v((x+5,y+5)),v((x,y+5)))
                    continue
                for tri in (((x,y),(x+5,y),(x+5,y+5)),
                            ((x,y),(x+5,y+5),(x,y+5))):
                    land=set_precision(poly.intersection(Polygon(tri)),.01)
                    if land.area<.004:
                        continue
                    for face in get_parts(constrained_delaunay_triangles(land)):
                        if face.area<.00015:
                            continue
                        ring=positive(list(face.exterior.coords[:-1]))
                        sheet.face(colour,*(v(p) for p in ring))
    if sheet.faces:
        sheet.finish()


def shrubs(e):
    mass=Part(7,"Mid Low planting · groups beside paths")
    tips=Part(7,"Near Heliconia, broad leaves and flowers")
    for x,z,deg in e.area["lowPlanting"]:
        p=e.local((x,z))
        rng=Random(f"{x}/{z}")
        u=direction(radians(deg))
        n=left(u)
        hue=rng.choice(("Hibiscus","Ochre","Petal","Frond"))
        for j in range(3):
            centre=shift(shift(p,u,.81*(j-1)),n,rng.uniform(-.21,.21))
            h=e.ground(centre)
            y=h+rng.uniform(.60,1.25)
            r=rng.uniform(.54,.83)
            mat=rng.choice(("Mango","Fern","Leaf","Frond"))
            rim=disk(centre,r,6,deg+j)
            head=(*centre,y)
            for i,q in enumerate(rim):
                a,b=(*rim[i-1],y-.34),(*q,y-.34)
                mass.face(mat,a,b,head)
                mass.face("Shade",(*blend(centre,rim[i-1],.62),h-.055),
                          (*blend(centre,q,.62),h-.055),b,a)
            for i in range(7):
                angle=rng.random()*tau
                stem=shift(centre,direction(angle),r*rng.uniform(.15,.82))
                height=y+rng.uniform(-.05,.38)
                peak=(*shift(stem,direction(angle),.31),height)
                low=(*blend(stem,centre,.54),y-.45)
                side=left(direction(angle))
                l=(*shift(stem,side,.125),height-.092)
                m=(*shift(stem,side,-.125),height-.128)
                sheet=hue if i<2 else "Olive" if i%2 else "Frond"
                reverse=(*low[:2],low[2]-.072)
                tips.face(sheet,low,m,peak)
                tips.face(sheet,low,peak,l)
                tips.face("Leaf",reverse,peak,m)
                tips.face("Leaf",reverse,l,peak)
    if mass.faces:
        mass.finish()
        tips.finish()


def build(env):
    turf(env)
    shrubs(env)
