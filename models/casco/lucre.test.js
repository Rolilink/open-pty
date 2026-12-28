import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename } from 'node:path'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const file=ext=>readFileSync(new URL('./lucre.'+ext,import.meta.url))
const glb=file('glb')
const {scene}=await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts=[]
scene.traverse(o=>{if (o.isMesh) parts.push(o)})
const angle=T.MathUtils.degToRad(31.470650573)
const up=new T.Vector3(0,1,0)
const local=(x,y,s)=>new T.Vector3(x,y,s).applyAxisAngle(up,angle)
const map=(lon,lat,y=0)=>new T.Vector3(
  (lon+79.481395725)*109967,y,(9.03714035-lat)*110601)
const cast=(p,d)=>new T.Raycaster(p,d).intersectObject(scene)[0]
const roof=(x,s)=>cast(local(x,25,s),new T.Vector3(0,-1,0))?.point.y
const near=(a,b,e=.03)=>assert.ok(Math.abs(a-b)<e,`${a} differs from ${b}`)

test('Villa Lucre has editable named parts, three detail levels and portable files',()=>{
  const blend=file('blend')
  assert.equal(blend.toString('ascii',0,7),'BLENDER')
  for (const part of ['Paired round columns','Vault ribbon 01','Covered crossing',
    'Mid Portal arches','Near NW w1324872923 treads','SE elbow apron']) {
    assert.ok(blend.includes(part),part)
  }
  for (const data of [blend,glb]) {
    for (const s of ['/Users/','/home/','/private/tmp/',homedir(),basename(homedir())]) {
      if (s.length>3) assert.ok(!data.includes(s),'unexpected workstation metadata')
    }
  }
  const doc=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)))
  assert.ok(doc.asset.copyright.includes('OpenStreetMap'))
  assert.ok(!doc.images && !doc.extensionsRequired && doc.buffers.every(b=>!b.uri))
  assert.equal(doc.meshes.flatMap(m=>m.primitives).length,4)
})

test('four vertex-coloured finishes retain metric geometry and a level origin',()=>{
  assert.deepEqual(parts.map(m=>m.name).sort(),['Concrete','Glass','Metal','Paint'])
  let tris=0, radius=0
  for (const mesh of parts) {
    const {attributes:{position:p,normal,color},index}=mesh.geometry
    assert.ok(mesh.material.vertexColors && !mesh.material.map)
    for (const a of [p,normal,color]) {
      assert.equal(a.count,p.count)
      assert.ok(a.array.every(Number.isFinite))
    }
    assert.ok(index.array.every(i=>i<p.count))
    tris+=index.count/3
    const verts=Array.from({length:p.count},(_,i)=>
      new T.Vector3().fromBufferAttribute(p,i).applyMatrix4(mesh.matrixWorld))
    for (const v of verts) radius=Math.max(radius,Math.hypot(v.x,v.z))
    const t=new T.Triangle()
    for(let j=0;j<index.count;j+=3) {
      t.setFromPointsAndIndices(verts,index.getX(j),index.getX(j+1),index.getX(j+2))
      assert.ok(t.getArea()>1e-7)
    }
  }
  assert.ok(tris<16000 && radius<88)
  const bounds=new T.Box3().setFromObject(scene)
  near(bounds.min.y,0)
  near(bounds.max.y,23.2)
})

const down = new T.Vector3(0,-1,0)
const floorAt = (x,h,s)=>cast(local(x,h,s),down)?.point.y

test('Villa Lucre roof, bridge and approaches follow the four PBF footprints',()=>{
  const verts=parts.flatMap(m=>{
    const p=m.geometry.attributes.position
    return Array.from({length:p.count},(_,i)=>new T.Vector3()
      .fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld))
  })
  for (const [lon,lat] of [[-79.4818468,9.0370186],
    [-79.4817753,9.0370842],
    [-79.4811813,9.0374531],
    [-79.4810839,9.0374889],
    [-79.4809425,9.0372574],
    [-79.4810195,9.0371924],
    [-79.481622,9.0368329],
    [-79.4817097,9.0367965]]) {
    const p=map(lon,lat,17.94)
    assert.ok(verts.some(v=>v.distanceTo(p)<.025))
  }
  near(roof(0,0),23.2)
  for (const [lon,lat] of [[-79.4810796,9.037545],[-79.480838,9.037152]]) {
    near(cast(map(lon,lat,8),down).point.y,6.65)
  }
  // Sample 6 cm inside the mapped threshold to avoid the shared edge.
  near(cast(map(-79.4808478,9.0376849,1).add(local(.06,0,0)),down)?.point.y,.04)
  near(cast(map(-79.4810632,9.0370563,1).add(local(0,0,.06)),down)?.point.y,.05)
  // Street approach at the SE elbow turns from the footway into the flight.
  near(floorAt(26.34,2,27.06),.05)
  near(floorAt(26.41,2,31.09),.05)
})

test('both host slabs and train envelopes remain clear through the station',()=>{
  const lines=[
    [[-185.83,.26],[-3.6,.85],[112.04,-.50]],
    [[-185.71,5.14],[-4.02,4.37],[113.47,4.49]]
  ]
  // Check oriented boxes in each of the four straight PBF segments against
  // every exported triangle, allowing 1 cm at the bearing contact surface.
  for (const line of lines) for(let i=1;i<line.length;i++){
    const [x,s]=line[i-1], [u,t]=line[i]
    const a=local(x,0,s), b=local(u,0,t), v=b.clone().sub(a)
    const rotation=new T.Quaternion().setFromUnitVectors(v.clone().normalize(),new T.Vector3(1,0,0))
    const envelope=new T.Box3(new T.Vector3(0,10.41,-1.675),new T.Vector3(v.length(),18,1.675))
    for(const {geometry:{attributes:{position:p},index},matrixWorld} of parts){
      const vs=Array.from({length:p.count},(_,j)=>new T.Vector3()
        .fromBufferAttribute(p,j).applyMatrix4(matrixWorld).sub(a).applyQuaternion(rotation))
      const tri=new T.Triangle()
      for(let j=0;j<index.count;j+=3){
        tri.setFromPointsAndIndices(vs,index.getX(j),index.getX(j+1),index.getX(j+2))
        assert.ok(!envelope.intersectsTriangle(tri),'intrusion into rail corridor')
      }
    }
  }
  for (const x of [-43,-21,-4,21,46.9]) for(const s of [.5,4.4]) near(floorAt(x,12,s),10.4)
  for (const x of [-42,-26,0,23,42]) for (const s of [-2.45,7.2]) near(floorAt(x,15,s),13.04)
})

test('open crossing, covered access and four continuous stepped flights',()=>{
  for(let s=-20;s<=31;s++){
    near(floorAt(53,8,s),6.65)
    near(cast(local(53,7,s),up)?.point.y,9.61)
  }
  for (const [a,b,s,low,high,n] of [
    [82.83,57.46,-21.04,0,6.65,40],[28.36,49.34,29.97,0,6.65,40],
    [45.1,29,-8.45,6.65,13.04,38],[45.1,29,10.05,6.65,13.04,38]
  ]) {
    for(let i=0;i<n;i++) {
      const x=a+(b-a)*(i+.5)/n,h=low+(high-low)*(i+1)/n
      near(floorAt(x,h+.25,s),h,.005)
      assert.ok((cast(local(x,h+.01,s),up)?.point.y??Infinity)-h>2.1)
    }
  }
})
