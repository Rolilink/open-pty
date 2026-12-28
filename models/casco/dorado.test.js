import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename } from 'node:path'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const file=ext=>readFileSync(new URL('./dorado.'+ext,import.meta.url))
const glb=file('glb')
const {scene}=await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts=[]
scene.traverse(o=>{if (o.isMesh) parts.push(o)})
const angle=T.MathUtils.degToRad(13.85301753)
const up=new T.Vector3(0,1,0)
const local=(x,y,s)=>new T.Vector3(x,y,s).applyAxisAngle(up,angle)
const map=(lon,lat,y=0)=>new T.Vector3(
  (lon+79.535471187)*109967,y,(9.008839839-lat)*110601)
const cast=(p,d)=>new T.Raycaster(p,d).intersectObject(scene)[0]
const roof=(x,s)=>cast(local(x,25,s),new T.Vector3(0,-1,0))?.point.y
const near=(a,b,e=.03)=>assert.ok(Math.abs(a-b)<e,`${a} differs from ${b}`)

test('El Dorado has editable named parts, three detail levels and portable files',()=>{
  const blend=file('blend')
  assert.equal(blend.toString('ascii',0,7),'BLENDER')
  for (const part of ['Retail hall w152179816','North parking mass','South parking mass',
    'Atrium curtain wall','Mid Vertical silver blades','Near Sliding door frames']) {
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
  assert.ok(tris<11000 && radius<198)
  const bounds=new T.Box3().setFromObject(scene)
  near(bounds.min.y,0)
  near(bounds.max.y,15.6)
})

test('PBF outer corners land on the roof and both rear service courts stay open',()=>{
  const verts=parts.flatMap(m=>{
    const pos=m.geometry.attributes.position
    return Array.from({length:pos.count},(_,i)=>new T.Vector3()
      .fromBufferAttribute(pos,i).applyMatrix4(m.matrixWorld))
  })
  for(const [lon,lat] of [[-79.536355,9.0097016],[-79.5355621,9.0096778],
    [-79.5350811,9.0100089],[-79.5358613,9.0076708],[-79.5351392,9.0079511],
    [-79.5347816,9.010384],[-79.5354,9.0102347],
    [-79.5348904,9.0075609],[-79.5341278,9.0077452]]) {
    const u=map(lon,lat)
    assert.ok(verts.some(v=>v.y>9 && Math.hypot(v.x-u.x,v.z-u.z)<.035))
  }
  for(const s of [-114,-106,-96,107,111]) assert.equal(roof(17.55,s),undefined)
  near(roof(99,5.36),15.6)
  for (const s of [-105,90]) near(roof(92,s),10.49)
  assert.ok(roof(0,0)>roof(-55,-80))
})

test('the mapped footway leads under the pitched canopy to the recessed doors',()=>{
  const entrance=map(-79.534449,9.0090406)
  assert.ok(entrance.distanceTo(local(114.46,0,5.36))<.02)
  const crossing=map(-79.5344063,9.0090499,1.6)
  const hit=cast(crossing,local(-1,0,0))
  assert.equal(hit.object.name,'Glass')
  near(hit.distance,8.64,.04)
  // The centre rib projects 15 cm below the pitched panels.
  near(cast(entrance.clone().setY(1),up).point.y,4.63)
  near(cast(local(115,1,5.86),up).point.y,4.76)
  assert.ok(roof(116,5.36)>roof(116,17.36)+.35)
  for(const s of [-20,30]) {
    assert.equal(cast(local(119,7,s),local(-1,0,0)).object.name,'Glass')
    assert.equal(cast(local(119,10,s),local(-1,0,0)).object.name,'Metal')
  }
})

test('both garage entries are recessed and the perimeter roads remain clear',()=>{
  near(cast(local(120,1,-70),local(-1,0,0)).distance,9.8)
  near(cast(local(81.4,1,157),local(0,0,-1)).distance,8.8)
  for(const s of [-105,-45,5,33,49,91]) {
    assert.equal(roof(119.2,s),undefined)
    assert.equal(roof(-77.4,s),undefined)
  }
})
