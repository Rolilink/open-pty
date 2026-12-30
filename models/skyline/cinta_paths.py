"""Secondary park footways. Source plan © OpenStreetMap contributors.

Keep OSM centrelines and use the viewer's estimated two metre path width.
Dissolve junctions before triangulation. The resulting network belongs to
the Blender park as well as the two game-engine exports.
"""
from shapely import LineString, Polygon, constrained_delaunay_triangles, get_parts, set_precision, union_all
from cinta import PLAN, Part, positive


def way(e,n):
    key="w"+str(n)
    points=e.features[key]["points"] if getattr(e,"extension",False) else PLAN["features"][key]["p"]
    return [e.local(p) for p in points]


def build(e):
    paving=Part(1,"Paths · park connections and court approaches")
    curb=Part(1,"Mid Flagstones · raised edges at lawns")
    rim=Part(1,"Near Sandstone · border inlay")
    roads=[LineString(way(e,n)).buffer(1,quad_segs=3) for n in e.area["paths"]]
    # Flared joints keep the bridge landings and their cross-walks
    # connected. Do not put a curb through a promenade junction.
    for pos in e.area.get("landings",[]):
        from shapely import Point
        roads.append(Point(e.local(pos)).buffer(1.67,quad_segs=5))
    if e.id=="cintaplaza":
        roads.append(LineString([e.local(p) for p in e.area["tail"]]).buffer(1.065,quad_segs=3))
    # Mapped pedestrian apron at the north approach of the central gardens.
    if e.id=="cintabalboa":
        roads.append(Polygon(way(e,695668859)))
    fill=set_precision(union_all(roads),.01)
    # Two approaches graze the open arcade corners. Share the .35 m
    # threshold and let the service pavilion slab carry that part of the path.
    exclusions=[Polygon(e.way(ref[1:])).buffer(-.012,quad_segs=2) for ref in e.area["replace"]]
    if exclusions:
        fill=fill.difference(union_all(exclusions))
    offset=.345
    def point(p,h=0):
        return (*p,e.ground(p)+offset+h)

    def top(part,shape,mat,h=0):
        tris=constrained_delaunay_triangles(shape)
        for face in get_parts(tris):
            if face.area<.00018:
                continue
            a,b,c=positive(list(face.exterior.coords[:-1]))
            part.face(mat,point(a,h),point(b,h),point(c,h))

    for group in get_parts(fill):
        if group.area<.1:
            continue
        section=set_precision(group.segmentize(3.25),.006)
        top(paving,section,"Flagstone")
        # The darker inlay follows the dissolved boundary, including islands.
        border=section.difference(section.buffer(-.127,quad_segs=2))
        top(rim,border,"Brick",.016)
        for n,ring in enumerate((section.exterior,*section.interiors)):
            pts=positive(list(ring.coords[:-1]))
            if n:
                pts.reverse()
            for a,b in zip(pts,pts[1:]+pts[:1]):
                curb.face("Cut",point(a,-.42),point(b,-.42),point(b),point(a))
    for part in (paving,curb,rim):
        part.finish()
