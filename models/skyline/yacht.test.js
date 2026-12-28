// Plan © OpenStreetMap contributors (ODbL 1.0). See yacht.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync, readFileSync} from 'node:fs'
import {homedir} from 'node:os'
import {basename} from 'node:path'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const asset = ext => new URL('./yacht.'+ext, import.meta.url)
const glb = readFileSync(asset('glb'))
const meta = JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)))
const {scene} = await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts = []
scene.traverse(obj => { if (obj.isMesh) parts.push(obj) })

test('editable scene and embedded binary are free of local paths and backups', () => {
  const native = readFileSync(asset('blend'))
  assert.equal(native.toString('ascii',0,7),'BLENDER')
  assert.equal(existsSync(asset('blend1')),false)
  for (const data of [native,glb]) {
    for (const marker of ['/Users/', '/private/', '/home/', homedir(), basename(homedir())]) {
      if (marker.length>=5) assert.ok(!data.includes(marker),'local metadata')
    }
  }
  for (const label of ['Residential hull','Mid Glass balcony','Near Entry planters','Tapered glazed crown'])
    assert.ok(native.includes(label))
  assert.match(meta.asset.copyright,/OpenStreetMap contributors/)
  assert.equal(meta.buffers.length,1)
  assert.ok(!meta.buffers[0].uri && !meta.images && !meta.textures && !meta.extensionsRequired)
})

test('one mesh, four opaque vertex-coloured finishes, indexed nondegenerate triangles', () => {
  assert.equal(meta.meshes.length,1)
  assert.deepEqual(parts.map(m=>m.material.name).sort(),['Concrete','Glass','Metal','Paint'])
  const triangle = new T.Triangle()
  let triangles = 0
  for (const {geometry:g,material:m} of parts) {
    assert.ok(m.vertexColors && !m.transparent && m.color.getHex()===0xffffff)
    const pos = g.attributes.position
    assert.ok(pos.count < 65536 && g.attributes.color.count===pos.count)
    for (const attr of Object.values(g.attributes)) assert.ok(attr.array.every(Number.isFinite))
    for (let i=0; i<g.index.count; i+=3) {
      triangle.setFromAttributeAndIndices(pos,g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2))
      assert.ok(triangle.getArea()>1e-7)
      triangles++
    }
  }
  assert.ok(triangles>1000 && triangles<15000)
})

const city=JSON.parse(readFileSync(new URL('../../public/city/-1_-1.json',import.meta.url)))
const X=-1138.70278665, Z=-193.60152045
const c=Math.cos(.506654), s=Math.sin(.506654)
const world=(x,y,h)=>new T.Vector3(x*c+y*s,h,x*s-y*c)
const verts=[]
for(const mesh of parts){
  const pos=mesh.geometry.attributes.position
  for(let i=0;i<pos.count;i++) verts.push(new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(mesh.matrixWorld))
}
function near(a,b,tolerance=.008){
  assert.ok(Math.abs(a-b)<tolerance,a+' vs '+b)
}
function hit(x,y,h,dx=0,dy=0,dz=-1){
  return new T.Raycaster(world(x,y,h),world(dx,dy,dz)).intersectObject(scene)[0]
}
function contains(x,z,ring){
  let inside=false
  for(let i=0;i<ring.length;i++){
    const [a,b]=ring[i], [d,e]=ring[(i+1)%ring.length]
    if((z>b)!==(z>e) && x<a+(z-b)*(d-a)/(e-b)) inside=!inside
  }
  return inside
}

test('w1573432472 upper plan and 50 residential floors above seven podium levels',()=>{
  // Projected PBF control vertices in the source order, independently rounded to 1 mm.
  const plan=[[-1164.584,-209.511],[-1159.459,-211.602],[-1155.83,-214.721],
    [-1148.517,-211.148],[-1138.257,-206.304],[-1130.087,-200.818],
    [-1123.775,-193.983],[-1120.542,-189.205],[-1113.735,-174.484],
    [-1116.143,-175.015],[-1130.681,-179.627],[-1142.634,-185.378],
    [-1152.146,-191.815],[-1159.877,-199.602],[-1163.825,-206.968]]
  const first=verts.filter(p=>Math.abs(p.y-25.8)<.001)
  for(const [x,z] of plan)
    assert.ok(first.some(p=>Math.hypot(p.x+X-x,p.z+Z-z)<.011),'unmatched OSM corner '+x)
  // Use the fixed stern at every floor and test the three stepped bow terraces.
  const visible=verts.filter(p=>Math.hypot(p.x+X+1148.517,p.z+Z+211.148)<.011)
  for(let i=0;i<50;i++){
    assert.ok(visible.some(p=>Math.abs(p.y-(25.8+3.2*i))<.001),'plate '+i)
    const retreat=.45*Math.max(0,i-46)/4
    const bow=world(31.11,-4.60,25.8+i*3.2).lerp(world(25.6,-3.49,25.8+i*3.2),retreat)
    assert.ok(verts.some(v=>v.distanceTo(bow)<.001),'bow '+i)
  }
})

test('roof plate and glazed point attain the specified 185.8 m and 196 m heights',()=>{
  const bounds=new T.Box3().setFromObject(scene)
  near(bounds.min.y,0)
  near(bounds.max.y,196)
  near(hit(0,7.56,205)?.point.y,185.8)
  near(hit(0,0,205)?.point.y,196-26.48*.13)
  near(hit(-19,1,205)?.point.y,193.96)
  assert.ok(verts.some(v=>v.distanceTo(world(26.48,-3.83,196))<.001))
})

test('no encroachment on Torre Miramar, the three streets or the surrounding block',()=>{
  const main=city.buildings.find(w=>w[0]==='w146641906')
  const neighbor=city.buildings.find(w=>w[0]==='w386567271')
  assert.equal(main[1],196)
  const edges=[]
  for(const id of [860209444,28878111,561329246]){
    const [,width,,points]=city.roads.find(w=>w[0]===id)
    for(let j=1;j<points.length;j++){
      const pt=([x,z])=>new T.Vector3(x-X,0,z-Z)
      edges.push([new T.Line3(pt(points[j-1]),pt(points[j])),width/2+1])
    }
  }
  const q=new T.Vector3()
  for(const p of verts){
    assert.ok(!contains(p.x+X,p.z+Z,neighbor[3][0]))
    if(p.y>7) assert.ok(contains(p.x+X,p.z+Z,main[3][0]))
    const flat=p.clone().setY(0)
    for(const [edge,r] of edges)
      assert.ok(edge.closestPointToPoint(flat,true,q).distanceTo(flat)>r,'in street')
  }
})

test('Balboa entrance, clear sidewalk, planter bed, recessed glass and amenity terrace',()=>{
  near(hit(30.6,0,.5,0,0,1)?.point.y,4.43)
  near(hit(40,1,1.5,-1,0,0)?.distance,40-29.37)
  for(const y of [-12,-8,-2,0,1,8,11,15]) near(hit(36,y,4)?.point.y,.21)
  near(hit(34.1,-10,4)?.point.y,1.66)
  near(hit(39.1,8,4)?.point.y,.28)
  near(hit(28,-9,40)?.point.y,25.76)
  for(let i=0;i<6;i++){
    const h=5.56+i*(25.22-5.56)/6
    near(hit(39,8,h+.54,-1,0,0)?.distance,39-33.68)
    assert.equal(hit(39,8,h+1.55,-1,0,0)?.object.material.name,'Glass')
  }
})
