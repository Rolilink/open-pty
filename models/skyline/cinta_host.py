"""Shared Blender host for terrain-fitted outdoor scenes.
Coordinates in the plan are east and south, in metres from the city origin.
"""
# SPDX-License-Identifier: CC0-1.0
import json
import os
import subprocess
from math import floor
from types import SimpleNamespace
from pathlib import Path
from cinta import kit, PAINT, Part, ROOT, REPO


def check():
    for path in (REPO/".cache/PAUSE",Path(os.getenv("OPEN_PTY_PAUSE",".cache/PAUSE"))):
        if path.is_symlink() or path.exists():
            raise SystemExit("Project paused")


def build(name,plan,model,paint,collections):
    check()
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    row=plan["regions"][name]
    features=plan["features"]
    x,z=row["base"]
    def local(p):
        return p[0]-x,z-p[1]
    def way(key):
        p=features[key]["points"]
        return [local(a) for a in (p[:-1] if len(p)>1 and p[0]==p[-1] else p)]
    grid=(["node","scripts/centro_grade.mjs","--lattice",*map(str,row["terrainBounds"])]
          if "terrainBounds" in row else ["node","scripts/cinta_ground.mjs","--bay"])
    g=json.loads(subprocess.check_output(grid,cwd=REPO))
    # Match the actual triangulation of the viewer, including adjusted grades.
    def ground(p):
        u=(p[0]+x-g["west"])/g["step"]
        v=(z-p[1]-g["north"])/g["step"]
        i,j=floor(u),floor(v)
        assert 0<=i<len(g["heights"][0])-1 and 0<=j<len(g["heights"])-1
        a,b=u-i,v-j
        lo,hi=g["heights"][j:j+2]
        return (lo[i]*(1-a-b)+lo[i+1]*a+hi[i]*b if a+b<1
                else hi[i+1]*(a+b-1)+hi[i]*(1-a)+lo[i+1]*(1-b))

    env=SimpleNamespace(id=name,area=row,features=features,local=local,way=way,
                        node=lambda k:way(k)[0],ground=ground,Part=Part,kit=kit)
    kit.LAT,kit.LON,kit.ANGLE=8.97-z/110601,-79.52+x/109967,0
    kit.BLEND,kit.GLB=ROOT/(name+".blend"),ROOT/(name+".glb")
    kit.TITLE=row["title"]
    kit.CREDIT="Plan © OpenStreetMap contributors, ODbL 1.0. Grade from Copernicus GLO-30. See "+name+".md."
    kit.PALETTE={**PAINT,**paint}
    kit.setup()
    scene=kit.bpy.context.scene
    scene["Survey"]=plan["estimates"]
    scene["Primary OSM feature"]=row["feature"]
    assert len(collections)==7
    for i,title in enumerate(collections,1):
        kit.COLS[i].name=f"{i:02} {title}"
    for screen in kit.bpy.data.screens:
        for zone in screen.areas:
            if zone.type=="VIEW_3D":
                view=zone.spaces.active.region_3d
                view.view_location,view.view_distance=(0,0,4),376
    model(env)
    check()
    base=min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z-=base
        obj.data.update()
    scene["Origin"]=f"{base:.5f} m EGM2008 | X east | Y north | Z up"
    scene["BaseMetres"]=base
    kit.save_reopen()
    mesh=list(kit.geometry())
    counts=[sum(lod<=i for *_,lod in mesh) for i in range(3)]
    assert 0<counts[0]<counts[1]<counts[2]
    height=max(v[2] for tri,*_ in mesh for v in tri)
    print("PLACEMENT",json.dumps(dict(groundM=round(base,5),heightM=round(height,5))))
    print("TRIANGLES",name,*counts)
    check()
    kit.export(mesh)
    print("BUILT",name)
