"""Editable street-facing parts of the Hilton podium. No tower or signs.
Axes in metres from the first corner of OSM w1221217345. Local X runs
east along the street, Y inward and Z up. See hilton.json for evidence.
"""
# SPDX-License-Identifier: CC0-1.0
import json
import os
from math import cos, sin, pi, dist
from pathlib import Path

import bpy
from shapely.geometry import Polygon, Point

ROOT = Path(__file__).resolve().parents[2]
NATIVE = Path(__file__).with_suffix('.blend')
OUT = ROOT/'public/frontages/hilton.json'


def check():
    for p in (ROOT/'.cache/PAUSE', Path(os.environ.get('OPEN_PTY_PAUSE', '.cache/PAUSE'))):
        if p.is_symlink() or p.exists():
            raise SystemExit('Paused')


def read(p):
    return json.loads(p.read_text())


check()
plan = read(NATIVE.with_suffix('.json'))
tile = read(ROOT/('public/city/'+plan['tile']+'.json'))
ring = next(row[3][0] for row in tile['buildings'] if row[0] == plan['ref'])
site = Polygon(ring)
(x,z),(u,v) = ring[:2]
w = dist((x,z),(u,v))
dx,dz = (u-x)/w,(v-z)/w
assert plan['ref']=='w1221217345' and len(ring)==4 and 26<w<27
assert site.contains(Point(*plan['hotelPoint']))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene['basis'] = 'Estimated street frontage and landscaping only. No verified floor count.'
scene['site'] = plan['ref']
scene['credit'] = 'Map data © OpenStreetMap contributors, ODbL 1.0. See hilton.json.'
bpy.context.preferences.filepaths.save_version = 0
materials = {}
cols = {}


def part(name, color, points, faces):
    if name not in cols:
        group = bpy.data.collections.new(name)
        scene.collection.children.link(group)
        cols[name] = group
    if color not in materials:
        mat = bpy.data.materials.new('%06x' % color)
        mat['srgb'] = color
        srgb = [(color >> k & 255)/255 for k in (16,8,0)]
        mat.diffuse_color = [a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4 for a in srgb]+[1.]
        materials[color] = mat
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    assert not mesh.validate()
    mesh.materials.append(materials[color])
    obj = bpy.data.objects.new(name, mesh)
    cols[name].objects.link(obj)


def box(group, color, a,b,d,e,lo,hi):
    assert a<b and d<e and lo<hi
    pts = [(xx,yy,zz) for zz in (lo,hi) for xx,yy in ((a,d),(b,d),(b,e),(a,e))]
    faces = [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
    part(group,color,pts,faces)


# The road sequence shows pale edges projecting in front of graphite
# bands and narrower gold strips. Keep the lower courses uninterrupted.
dark,pale,bronze = 0x303a42,0xdfe1df,0xf6be4b
for i in range(8):
    check()
    h = 5+i*3.55
    box('01 Cantos de losa',0xc7cecf,.37,w-.36,.038,1.35,h+.056,h+.395)
    box('02 Placas oscuras',0x394047 if i%2 else 0x39444d,.39,w-.44,.72,1.47,h+.401,h+3.54)
    if i>=4:
        box('03 Franja dorada',bronze,.52,w-.55,.51,1.04,h+.417,h+2.16)
    for j in range(1,13):
        t=.52+j*(w-1.07)/13
        box('04 Juntas oscuras',0x242e34,t-.024,t+.024,.687,.74,h+.42,h+3.5)
        if i>=4:
            box('04 Juntas oscuras',0x816939,t-.018,t+.018,.48,.57,h+.419,h+2.159)
# The top colonnade is open in the oblique approach.
for i in range(6):
    t=.76+i*(w-1.52)/5
    box('05 Galería superior',pale,t-.34,t+.34,.086,1.72,33.45,39.17)
box('05 Galería superior',bronze,.57,w-.62,.26,1.69,38.19,39.08)
box('05 Galería superior',pale,w-1.04,w-.12,.09,1.8,5.25,39.16)
# Shallow perimeter lips terminate the upper colonnade at the roof.
for a,b in ((.57,1.03),(w-1.01,w-.55)):
    box('05 Galería superior',0xbabfc0,a,b,.29,45.53,39.58,39.99)
for c in (.33,45.14):
    box('05 Galería superior',0xdedfd8,.58,w-.56,c,c+.37,39.59,39.99)
box('06 Umbral',0xbac4c8,.46,w-.42,.056,1.53,5.25,6.47)
for i in range(1,17):
    t=.46+i*(w-.88)/17
    box('06 Umbral',0x879697,t-.024,t+.024,.041,.12,5.43,6.42)
# Three thin return lips and a dark soffit over the glazed setback.
box('07 Marquesina',0x292e32,1.54,w-1.71,.074,3.59,3.82,5.18)
for i in range(3):
    h=3.995+i*.315
    box('07 Marquesina',0xecc066,1.48,w-1.66,.019,.275,h,h+.136)
for i in range(5):
    d=.32+i*.57
    box('07 Marquesina',0x181f23,1.96,w-1.87,d,d+.14,3.68,3.84)
for j in range(12):
    t=2.53+j*(w-5.17)/11
    box('07 Marquesina',0xf1e2be,t-.102,t+.102,.62,.84,3.76,3.87)
for a in (.62, w-1.78):
    box('08 Pilares',pale,a,a+1.13,.18,2.27,-.26,5.27)
for a in (5.22, w-6.18):
    box('08 Pilares',0x798284,a,a+.94,.79,2.16,-.11,4.18)
box('09 Cristal ahumado',0x203542,1.8,w-1.86,2.87,3.43,.08,4.17)
for i in range(13):
    t=1.95+i*(w-3.95)/12
    box('09 Cristal ahumado',0x566870,t-.048,t+.048,2.72,2.91,.1,4.18)
for t in (w/2-.21,w/2+.21):
    box('09 Cristal ahumado',0xc6cbce,t-.045,t+.045,2.59,2.76,1.01,1.84)
box('09 Cristal ahumado',0x899499,1.96,w-1.88,2.65,2.94,2.84,2.93)
# Two small palm beds visible beside the entrance. Individual trees,
# lights and doors are illustrative. All points stay inside the lot.
for j,t in enumerate((3.67, w-4.12)):
    box('10 Jardineras',0x777f78,t-1.57,t+1.57,.12,1.45,-.17,.51)
    box('10 Jardineras',0x436b44,t-1.49,t+1.46,.15,1.28,.49,.99)
    h=3.13+.08*j
    box('11 Palmas',0x705b44,t-.105,t+.105,.6,.83,.41,h)
    for i in range(18):
        a=i*(pi*2/18)+j*.34
        def leaf(l,r,k):
            return t+cos(a)*l-sin(a)*r,.72+.385*sin(a)*l+.53*cos(a)*r,h+k
        pts=[leaf(0,0,-.12),leaf(.6,.21,.38),leaf(.65,0,.55),
             leaf(.64,-.21,.38),leaf(1.48+.21*(i%2),0,-.77-.139*(i%4))]
        part('11 Palmas',0x497549 if i%2 else 0x365e40,pts,
             [(0,2,1),(0,3,2),(2,4,1),(2,3,4)])
    for q in range(9):
        # Irregular low understory in front of the shade palms.
        a=t-1.27+q*.325
        k=1.04+.117*((q*3+j*2)%5)
        for i in range(5):
            v=i*2.4+q
            y=.8+.18*cos(q)
            base=(a,y,.77)
            crown=(a+.39*cos(v),y+.36*sin(v),k+.18)
            def tip(side):
                return (a+.22*cos(v)+side*.135*sin(v),y+.19*sin(v)-side*.135*cos(v),k)
            part('10 Jardineras',0x506e35 if (i+q)%3 else 0x739448,
                 [base,tip(1),crown,tip(-1)],[(0,1,2),(0,2,3)])
check()
assert not NATIVE.is_symlink() and not OUT.is_symlink()
bpy.ops.wm.save_as_mainfile(filepath=str(NATIVE),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(NATIVE),load_ui=False)
# Reopen the authoring file, export only indexed triangles and local
# centimetres. Both engines receive these same material groups.
buffers = {}
for obj in sorted(bpy.context.scene.objects,key=lambda o:o.name):
    mesh = obj.data
    mesh.calc_loop_triangles()
    vertices,indices = buffers.setdefault(int(mesh.materials[0]['srgb']),([],[]))
    start=len(vertices)//3
    for p in mesh.vertices:
        a,d,h = [round(k*100) for k in obj.matrix_world@p.co]
        assert site.covers(Point(x+(a*dx+d*dz)/100,z+(a*dz-d*dx)/100))
        vertices.extend([a,d,h])
    for face in mesh.loop_triangles:
        assert face.area>0
        indices.extend(start+k for k in face.vertices)
glb=NATIVE.with_suffix('.glb')
assert not glb.is_symlink()
bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',export_cameras=False,
                          export_lights=False,export_copyright='Map data © OpenStreetMap contributors, ODbL 1.0. See hilton.sources.json')
assert glb.read_bytes()[:4]==b'glTF'
payload=dict(ref=plan['ref'],groups=[[color,*buf] for color,buf in sorted(buffers.items())])
OUT.parent.mkdir(exist_ok=True)
assert OUT.resolve()==OUT
OUT.write_text(json.dumps(payload,separators=(',',':'))+'\n')
print('HILTON',len(buffers),'materials',sum(len(t)//3 for _,t in buffers.values()),'triangles',OUT.stat().st_size,'bytes')
