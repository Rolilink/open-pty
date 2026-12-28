"""24 de Diciembre. Run .venv-blender/bin/python -B models/diciembre/station.py."""
from math import atan2, cos, sin, pi, hypot
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix

out=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.name='24 de Diciembre · Línea 2'
scene['anchor']='9.1033809821, -79.3709649258'
scene['credit']='© OpenStreetMap contributors, ODbL 1.0. See README.md for estimates and observations.'
scene['axis']='X east, Y north, Z up. Ground origin at station outline centre.'
scene['footprints']='w684868238, w1324874842, w1324874844, w1324874845'
scene['rail_top_estimate_m']=12.
palette={}
for name,rgb in [('Concrete','bbb9ae'),('Soffit','868986'),('Frame','eef3ed'),
                 ('Glass','366273'),('Tint','74a5ae'),('Indigo','214766'),
                 ('Lime','98c145'),('Edge','ffbc44'),('Zinc','becbd1'),('Shade','46555e')]:
    m=bpy.data.materials.new(name)
    m.diffuse_color=tuple((int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
    m.roughness=.72
    shader=m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value=m.diffuse_color
    shader.inputs["Roughness"].default_value=m.roughness
    palette[name]=m

def section(name):
    global collection
    collection=bpy.data.collections.new(name)
    scene.collection.children.link(collection)

# Use the station tangent as the drafting axis. Survey offsets are in
# metres along the platforms and towards the south carriageway.
def place(name,bm,material,x,s,h,angle=0):
    mesh=bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(palette[material])
    obj=bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    obj.matrix_world=(Matrix.Rotation(-.06445,4,'Z') @ Matrix.Translation((x,-s,h))
                      @ Matrix.Rotation(angle,4,'Y'))
    return obj

def box(name,mat,x,s,h,l,w,d,angle=0):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((l,w,d,1)))
    return place(name,bm,mat,x,s,h,angle)

def post(name,x,s,top,r):
    bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=14,
                          radius1=r,radius2=r,depth=top)
    return place(name,bm,'Concrete',x,s,top/2)

def slope(name,mat,a,b,s,low,high,width,depth):
    box(name,mat,(a+b)/2,s,(low+high)/2,hypot(b-a,high-low),width,depth,atan2(low-high,b-a))

# OSM twin guideway offsets -8.99 and -2.48. The host owns both slabs.
section('01 · Median piers and concourse')
for x in (-41,-21,0,21,41,53.5):
    post('Median pier',x,-5.65,6.5,1.16)
    box('Crosshead','Soffit',x,-5.65,6.29,2.7,14.8,.86)
    box('Slab saddle','Concrete',x,-5.65,9.02,2.3,10.65,2.76)
box('Concourse','Concrete',0,-1,7.02,96.35,26,.96)
for x in range(-46,48,3):
    box('Transfer rib','Soffit',x,-1,6.43,.42,25.6,.42)
for s,w in [(-13.7,5.3),(7.0,15.1)]:
    box('Platform fascia','Concrete',0,s,12.04,96,w,1.52)
    box('Tactile edge','Edge',0,(-11.25 if s<0 else -.34),12.83,95.8,.31,.07)
    for x in (-42,-28,-14,0,14,28,42):
        box('Bearing','Soffit',x,s,9.32,1.4,1.28,4.35)

section('02 · Screen walls and windbreaks')
for side in (-1,1):
    s=side*14.5
    for x in range(-44,45,8):
        box('Window bay','Glass',x,s,14.75,7.91,.17,3.94)
        box('Sky reflection','Tint',x,s+side*.1,15.8,7.87,.07,.83)
        for i in (-3,-1,1,3):
            box('Mullion','Frame',x+i,s+side*.17,14.72,.085,.14,4.16)
        box('Stanchion','Frame',x-4,s,13.17,.45,.64,11.5)
    box('Plinth','Zinc',0,s,11.9,96.4,.66,1.95)
    box('Line 2 stripe','Lime',0,s+side*.355,12.49,96.4,.11,.32)
    box('Eave','Indigo',0,s,17.02,96.4,1.03,.72)
    for h in (17.7,18.17):
        box('Sun louvre','Frame',0,s,h,96,.42,.19)
    for x in (-30,30):
        box('Platform bench','Indigo',x,side*13,13.12,7,.64,.64)

section('03 · Barrel roof, skylights and arches')
def arc(name,material,x,width,s0,s1,offset,thick,steps):
    bm=bmesh.new()
    prev=None
    for i in range(steps+1):
        s=s0+(s1-s0)*i/steps
        h=22.7-.018*s*s+offset
        ring=[bm.verts.new((u,-s,h+v)) for u,v in
              ((-width/2,0),(width/2,0),(width/2,-thick),(-width/2,-thick))]
        if prev:
            for j in range(4):
                bm.faces.new((prev[j-1],prev[j],ring[j],ring[j-1]))
        else:
            bm.faces.new(ring)
        prev=ring
    bm.faces.new(ring[::-1])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    place(name,bm,material,x,0,0)

for a,b in [(-15.1,-2.4),(2.4,15.1)]:
    arc('Standing seam roof','Zinc',0,96.4,a,b,0,.32,12)
arc('Clerestory','Tint',0,96.38,-2.4,2.4,0,.19,6)
for i in range(-12,13):
    arc('Eave rib','Frame',4*i,.25,-15.11,15.11,.13,.56,28)
for x in (-48.15,48.15):
    arc('End arch','Frame',x,.66,-15.11,15.11,.1,1.02,28)
    box('Tie beam','Shade',x,0,18.36,.62,29,.39)
    for s in range(-12,13,2):
        height=3.9-.018*s*s
        box('Truss web','Frame',x,s,18.45+height/2,.29,.17,height)

section('04 · East footbridge and access')
box('Paid crossing','Concrete',53.6,.1,7.08,11.05,43.1,.86)
for x in (48.36,58.92):
    box('Bridge glazing','Glass',x,.1,8.73,.26,42.8,2.54)
    for s in range(-20,21,4):
        box('Bridge mullion','Frame',x,s,8.84,.51,.28,2.7)
box('Crossing roof','Frame',53.6,.1,10.18,11.14,43.14,.4)
for s in (-25.4,21.3):
    south=s>0
    start,end=(58.5,89.2) if south else (24,49)
    lo,hi=(7.51,.08) if south else (.08,7.51)
    width=6.55 if south else 11.3
    # Shallow threshold at the mapped foot of each flight.
    box('Entry apron','Concrete',end+.3 if south else start-.3,s,.06,1.36,width,.12)
    box('Landing','Concrete',53.6,s,7.02,11,width,.95)
    post('Landing pier',53.6,s,6.9,1.02)
    for i in range(48):
        f=(i+.5)/48
        box('Stair tread','Concrete',start+(end-start)*f,s,lo+(hi-lo)*f-.075,(end-start)/48+.02,width-.5,.15)
    for side in (-1,1):
        slope('Stair enclosure','Zinc',start,end,s+side*(width/2-.19),lo+1.43,hi+1.43,.32,2.95)
        slope('Ribbon window','Glass',start,end,s+side*(width/2-.19),lo+2.78,hi+2.78,.35,.89)
    slope('Access roof','Frame',start,end,s,lo+3.39,hi+3.39,width,.31)
    x=51.05 if south else 56
    box('Elevator shaft','Zinc',x,s,5.55,4.9,width,11.1)
    box('Elevator glazing','Glass',x,s+(width/2+.02)*(1 if south else -1),5.6,3.22,.1,9.8)
    for h in (3,6,9):
        box('Lift transom','Frame',x,s+(width/2+.09)*(1 if south else -1),h,3.24,.13,.11)

# Preserve every editable object. Bake only the reopened model into
# a single flat-shaded RGB mesh for the viewer.
source=out/'station.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=False)
# Some factory workspaces remember a home directory in a file browser.
home=bytes(Path.home())+b'\0'
data=source.read_bytes().replace(home,b'//'.ljust(len(home),b'\0'))
assert b'/Users/' not in data and b'/home/' not in data
source.write_bytes(data)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
bpy.context.view_layer.update()
verts,faces,colors=[],[],[]
for obj in sorted(bpy.context.scene.objects,key=lambda obj:obj.name):
    mesh=obj.data
    offset=len(verts)
    verts.extend(tuple(obj.matrix_world@v.co) for v in mesh.vertices)
    mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        faces.append(tuple(offset+i for i in tri.vertices))
    colors.extend([tuple(mesh.materials[0].diffuse_color)]*len(mesh.vertices))
mesh=bpy.data.meshes.new('24 de Diciembre')
mesh.from_pydata(verts,[],faces)
paint=bpy.data.materials.new('24 de Diciembre | painted metal and concrete')
paint.diffuse_color=(1,1,1,1)
paint.roughness=.78
mesh.materials.append(paint)
attribute=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
for attr,color in zip(attribute.data,colors):
    attr.color=color
bpy.ops.object.select_all(action='DESELECT')
obj=bpy.data.objects.new('24 de Diciembre',mesh)
bpy.context.scene.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
bpy.ops.export_scene.gltf(filepath=str(out/'station.glb'),use_selection=True,export_yup=True,
                          export_copyright='Plan © OpenStreetMap contributors, ODbL 1.0. See README.md.',
                          export_materials='EXPORT',export_vertex_color='ACTIVE',
                          export_active_vertex_color_when_no_material=True)
print('Station',len(verts),'vertices',len(faces),'triangles')
