"""Bake lighter landmark silhouettes directly from the editable Blender collections."""
import json
from pathlib import Path
import bpy


def keep(site,name,far):
    # Retain complete parts, including structural supports and access
    # decks. Omit fine trim that becomes subpixel at district scale.
    if site not in ('t1','diciembre','donbosco'):
        return not name.startswith(('Near ','Mid ') if far else 'Near ')
    if site=='t1':
        if far:
            return any(k in name for k in ('envelope','Control tower','w885494031','flat portico','radial cap'))
        return 'curtain frames' not in name and not name.startswith('Gate n')
    if site=='donbosco':
        if far:
            return any(k in name for k in ('vault','pier','platform','sloped roof','deck','landing','parapet','side frames'))
        return not any(k in name for k in ('treads','guardrails','diagonals','arch ribs'))
    if far:
        return any(name.startswith(k) for k in ('Standing seam','Clerestory','Median pier','Platform fascia',
            'Window bay','Plinth','Crossing roof','Paid crossing','Elevator shaft','Access roof','Stair enclosure','Landing','Concourse'))
    return not name.startswith(('Eave rib','Stair tread','Mullion','Transfer rib','Truss web','Lift transom'))


def bake(site,far):
    vertices={}
    colors={}
    faces=[]
    for obj in sorted(bpy.context.scene.objects,key=lambda obj:obj.name):
        if obj.type!='MESH' or not keep(site,obj.name,far):
            continue
        mesh=obj.data
        positions=[]
        for v in mesh.vertices:
            x,y,z=obj.matrix_world@v.co
            positions.append(tuple(round(c*100) for c in (x,z,-y)))
        mesh.calc_loop_triangles()
        for f in mesh.loop_triangles:
            pts=[positions[i] for i in f.vertices]
            if len(set(pts))<3:
                continue
            rgb=tuple(round(c*255) for c in mesh.materials[f.material_index].diffuse_color[:3])
            faces.extend(vertices.setdefault(p,len(vertices)) for p in pts)
            faces.append(colors.setdefault(rgb,len(colors)))
    return [list(vertices),list(colors),faces]


def write(path,data):
    path.write_text(json.dumps(data,separators=(',',':'))+'\n')
    print(path,path.stat().st_size)


bpy.ops.wm.read_factory_settings(use_empty=True)
far={}
for site in json.loads(Path('models/native.json').read_text()):
    if Path('.cache/PAUSE').exists():
        raise SystemExit('Paused')
    bpy.ops.wm.open_mainfile(filepath=str(Path(site['native']).resolve()),load_ui=False,use_scripts=False)
    name=site['id']
    mid=bake(name,False)
    far[name]=bake(name,True)
    print(name,'triangles',len(far[name][2])//4,len(mid[2])//4)
    write(Path('public')/(name+'-mid.json'),mid)
write(Path('models/far.json'),far)
