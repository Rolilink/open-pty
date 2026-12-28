"""Link neighborhood inspections to reproducible OSM sample windows and street axes."""
import json
import math
from pathlib import Path
from collections import Counter
from shapely import LineString, Point, Polygon, STRtree

from city import OUT, EAST, NORTH, LAT, LON, xy


def coordinates(x,z):
    return [round(LAT-z/NORTH,7),round(LON+x/EAST,7)]


def sample():
    meta = json.loads((OUT/'manifest.json').read_text())
    footprints=[]
    roads, lines, buildings, centers = [], [], [], []
    for tile in meta['tiles']:
        name = tile['file']
        data = json.loads((OUT/name).read_text())
        for ref, width, bridge, pts in data['roads']:
            roads.append((name,ref,width,bridge))
            lines.append(LineString(pts))
        for ref, h, basis, rings in data['buildings']:
            buildings.append((name,ref,basis))
            footprints.append(Polygon(rings[0],rings[1:]))
            centers.append(footprints[-1].centroid)
    routes=STRtree(lines)
    blocks=STRtree(centers)
    obstacles=STRtree(footprints)
    samples={}
    for code,name,lat,lon in json.loads(Path('packages.json').read_text()):
        origin=Point(xy(lon,lat))
        radius=170 if code.startswith('H') else 850
        ids=sorted(routes.query(origin,predicate='dwithin',distance=radius))
        nearby=sorted(blocks.query(origin,predicate='dwithin',distance=radius))
        files={buildings[i][0] for i in nearby}|{roads[i][0] for i in ids}
        candidates=[]
        for i in ids:
            _,ref,width,bridge=roads[i]
            if width<5 or bridge:
                continue
            for a,b in zip(lines[i].coords,list(lines[i].coords)[1:]):
                dx,dz=b[0]-a[0],b[1]-a[1]
                length=math.hypot(dx,dz)
                if length<14:
                    continue
                t=max(.2,min(.8,((origin.x-a[0])*dx+(origin.y-a[1])*dz)/length**2))
                x,z=a[0]+dx*t,a[1]+dz*t
                dist=origin.distance(Point(x,z))
                if dist>radius:
                    continue
                score=dist-min(length,100)*.3
                candidates.append((score,x,z,ref,round(math.degrees(math.atan2(dx,-dz))%360,1)))
        streets=[]
        for _,x,z,ref,heading in sorted(candidates):
            if streets and (streets[0]['way']==ref or math.hypot(x-u,z-v)<radius*.24):
                continue
            # Reject eyes inside buildings and short axes facing a wall.
            angle=math.radians(heading)
            length=22 if code=="H3" else 45
            ray=LineString([(x,z),(x+length*math.sin(angle),z-length*math.cos(angle))])
            if obstacles.query(ray,predicate='dwithin',distance=1.5).size:
                continue
            streets.append(dict(at=coordinates(x,z),bearing=heading,way=ref))
            u,v=x,z
            if len(streets)==2:
                break
        samples[code]=dict(name=name,at=[lat,lon],radius=radius,
                           tiles=sorted(f[:-5] for f in files),
                           roadWays=len({roads[i][1] for i in ids}),
                           buildings=len(nearby),basis=Counter(buildings[i][2] for i in nearby),
                           streets=streets)
        print(code,len(nearby),'buildings,',len(streets),'street views')
    Path('inspections.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    sample()
