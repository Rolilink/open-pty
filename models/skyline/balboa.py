"""Common Blender setup for the Calidonia high-rises on Avenida Balboa.

Plan © OpenStreetMap contributors, ODbL 1.0. All coordinates in metres.
Source and measurement notes are in balboa.md and the site registers.
"""
import importlib.util
import json
from math import cos, sin, radians
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parent
SITES = json.loads((ROOT/'balboa.plan.json').read_text(encoding='utf-8'))['sites']

# Reuse the editable mesh writer, materials, path scrubber and checked
# round-trip export independently of The Point's architectural form.
spec = importlib.util.spec_from_file_location("balboa_writer", ROOT / "point.py")
writer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(writer)
Part = writer.Part
mix, wall, outward, edges = writer.mix, writer.wall, writer.outward, writer.edges

# Right-handed site coordinates: +X runs along the frontage to the NE,
# +Y toward the interior of the block, and Z upward. Front faces -Y.
def ring(site, way):
    row = SITES[site]
    x,z = row["origin"]
    a = radians(row["angle"])
    source = row["footprints"]["w"+str(way)]["p"]
    assert source[0] == source[-1]
    pts = [((u-x)*cos(a)+(z-v)*sin(a),(x-u)*sin(a)+(z-v)*cos(a))
           for u,v in source[:-1]]
    if sum(p[0]*q[1]-p[1]*q[0] for _,(p,q) in edges(pts)) < 0:
        pts.reverse()
    return pts


def build(site, palette, collections, model):
    """Call a site's model function, then verify its editable and runtime meshes."""
    assert bpy.app.background and bpy.app.version[:3] == (5,3,1)
    row = SITES[site]
    x,z = row["origin"]
    h = row["heightM"]
    assert len(collections) == 7 and len(set(collections)) == 7
    assert set(group for group,_ in palette.values()) == set(writer.GROUPS)
    writer.TITLE = row["title"]
    writer.CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See "+site+".sources.json"
    writer.ANGLE = radians(row["angle"])
    writer.PALETTE = palette
    writer.BLEND = ROOT / (site + ".blend")
    writer.GLB = ROOT / (site + ".glb")
    writer.LAT = 8.97-z/110601
    writer.LON = -79.52+x/109967
    writer.MATS.clear()
    writer.COLS.clear()
    writer.setup()
    scene = bpy.context.scene
    parent = row["parent"]
    src = row["footprints"][parent]
    levels = src["t"].get("building:levels")
    source = f"{levels} levels" if levels else "Levels from mapped parts"
    scene["Survey"] = f"OSM {parent} v{src['v']} | {source} | {h} m | {row['heightBasis']}"
    for i,name in enumerate(collections,1):
        writer.COLS[i].name = f"{i:02} {name}"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location = (0,0,h*.5)
                view.view_distance = max(75,h*1.32)
    model()
    assert all(len(c.objects)>0 for c in writer.COLS.values())
    writer.save_reopen()
    triangles = list(writer.geometry())
    counts = []
    for level in (0,1,2):
        faces = [t for t in triangles if t[3]<=level]
        zs = [p[2] for t in faces for p in t[0]]
        assert abs(min(zs))<.001 and abs(max(zs)-h)<.01, (site,level,min(zs),max(zs))
        counts.append(len(faces))
    assert counts[0] < counts[1] < counts[2]
    writer.export(triangles)
    print("PLACEMENT",json.dumps(dict(id=site,x=x,z=z,lat=writer.LAT,lon=writer.LON,
          heightM=h,triangles=counts)))
