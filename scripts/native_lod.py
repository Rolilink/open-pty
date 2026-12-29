"""Bake lighter landmark silhouettes directly from the editable Blender collections."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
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


# Bake only source-checked sites. Keep older quarantined geometry frozen
# and allow one independent neighborhood to round-trip without opening
# any other .blend files. Blender's own CLI ends at the -- separator.
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--only',nargs='+',metavar='ID',help='refresh the listed sites only')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
if Path(sys.argv[0]).stem.lower()=='blender' and '--' not in sys.argv:
    args=[]
only=parser.parse_args(args).only
sites=json.loads(Path('models/native.json').read_text())
held=json.loads(Path('models/held.json').read_text())
allowed={s['id'] for s in sites if s['native'] not in held}
selected=set(only or allowed)
if selected-allowed:
    parser.error('Unknown or held sites: '+', '.join(sorted(selected-allowed)))
for site in sites:
    if site['id'] in selected and not Path(site['native']).with_suffix('.sources.json').is_file():
        parser.error('Missing source register: '+site['id'])

cache=Path('models/far.json')
far=json.loads(cache.read_text()) if cache.exists() else {}
missing={s['id'] for s in sites}-selected-set(far)
if missing:
    parser.error('Restore the registered silhouettes for: '+', '.join(sorted(missing)))
# Complete every bake before publishing any result. A pause, Blender
# failure or disk error during the batch leaves the existing set in place.
bpy.ops.wm.read_factory_settings(use_empty=True)
with TemporaryDirectory(prefix='.lod-', dir='.') as directory:
    staged = {}
    for site in sites:
        if site['id'] not in selected:
            continue
        if Path('.cache/PAUSE').exists():
            raise SystemExit('Paused')
        bpy.ops.wm.open_mainfile(filepath=str(Path(site['native']).resolve()),load_ui=False,use_scripts=False)
        name=site['id']
        mid=bake(name,False)
        far[name]=bake(name,True)
        print(name,'triangles',len(far[name][2])//4,len(mid[2])//4)
        target=Path('public')/(name+'-mid.json')
        staged[target]=Path(directory)/target.name
        write(staged[target],mid)
    staged[cache]=Path(directory)/cache.name
    write(staged[cache],far)
    if Path('.cache/PAUSE').exists():
        raise SystemExit('Paused')
    for target,source in staged.items():
        source.replace(target)
