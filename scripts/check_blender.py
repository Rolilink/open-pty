"""Reopen native landmarks and GLBs. Verify metre geometry, origin and placement."""
import json
from pathlib import Path
import sys

import bpy
from mathutils.kdtree import KDTree


def geometry():
    verts=[]
    area=0
    tris=0
    meshes=[]
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    for obj in bpy.context.scene.objects:
        if obj.type not in ('MESH','FONT'):
            continue
        meshes.append(obj)
        obj=obj.evaluated_get(deps)
        mesh=obj.to_mesh()
        vs=[obj.matrix_world @ v.co for v in mesh.vertices]
        verts.extend(v.copy() for v in vs)
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            a,b,c=(vs[k] for k in tri.vertices)
            area+=(b-a).cross(c-a).length*.5
            tris+=1
        obj.to_mesh_clear()
    return verts,area,tris,len(meshes)


def deviation(a,b):
    index=KDTree(len(b))
    for i,p in enumerate(b):
        index.insert(p,i)
    index.balance()
    return max(index.find(p)[2] for p in a)


def verify(site):
    src=Path(site['native'])
    glb=src.with_suffix('.glb')
    assert str(glb)==site['export']
    for path in (src,glb):
        data=path.read_bytes()
        if path==src:
            assert data.startswith(b'BLENDER'), 'Save uncompressed for a full path scan'
        else:
            length=int.from_bytes(data[12:16],'little')
            doc=json.loads(data[20:20+length])
            assert 'OpenStreetMap' in doc['asset']['copyright']
            assert not doc.get('images') and not doc.get('extensionsRequired')
            assert all('uri' not in b for b in doc['buffers'])
            assert all(m.get('name') for m in doc['materials'])
        for pattern in (b'/Users/',b'/home/',b'/private/tmp/',b'MLY|',b'github_pat_',b'access_token=',bytes(Path.home()),Path.home().name.encode()):
            assert pattern not in data,(path,'private metadata')
    bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assert scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1
    assert len(bpy.data.scenes)==1 and not bpy.data.libraries and not bpy.data.texts
    assert not any(i.filepath or i.packed_file for i in bpy.data.images)
    assert len(bpy.data.collections)>=2 and len(bpy.data.materials)>=3
    assert all(obj.type in ('MESH','FONT') and obj.data.materials for obj in scene.objects)
    for mat in bpy.data.materials:
        color=mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        assert not color.is_linked and tuple(color.default_value)==tuple(mat.diffuse_color),mat.name
    v,a,n,count=geometry()
    assert count>5 and abs(min(p.z for p in v))<.002
    assert abs(max(p.z for p in v)-site['heightM'])<.015
    print(site['name'],count,'native parts,',len(bpy.data.collections),'collections,',len(bpy.data.materials),'materials')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb.resolve()))
    w,b,m,draws=geometry()
    delta=max(deviation(v,w),deviation(w,v))
    print(n,m,'triangles,',draws,'export meshes,',round(delta,7),'m vertex delta,',round(abs(a-b),4),'m² area delta')
    assert n==m and delta<.001 and abs(a-b)<a*.00001 and draws<=4


print('Blender',bpy.app.version_string)
for site in json.loads(Path('models/native.json').read_text()):
    if len(sys.argv)==1 or site['id'] in sys.argv[1:]:
        verify(site)
