import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename } from 'node:path'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const file=ext=>readFileSync(new URL('./senora.'+ext,import.meta.url))
const glb=file('glb')
const {scene}=await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts=[]
scene.traverse(o=>{if (o.isMesh) parts.push(o)})
const tile=JSON.parse(readFileSync(new URL('../../public/city/16_-9.json',import.meta.url)))
const width=10 // Host override of the generic trunk width.
const [,,bridge,points]=tile.roads.find(r=>r[0]===603137820)
const [[ex,ez],[wx,wz]]=points
const cx=32262.25, cz=-16965.875
const length=Math.hypot(ex-wx,ez-wz)
const angle=Math.atan2(wz-ez,ex-wx)
const up=new T.Vector3(0,1,0)
const local=(x,h,s)=>new T.Vector3(x,h,s).applyAxisAngle(up,angle)
const cast=(p,d)=>new T.Raycaster(p,d).intersectObject(scene)[0]
const top=(x,s)=>cast(local(x,12,s),new T.Vector3(0,-1,0))
const vertices=mesh=>{
  const p=mesh.geometry.attributes.position
  return Array.from({length:p.count},(_,i)=>new T.Vector3().fromBufferAttribute(p,i)
    .applyMatrix4(mesh.matrixWorld).applyAxisAngle(up,-angle))
}
const near=(a,b,e=.03)=>assert.ok(Math.abs(a-b)<e,`${a} differs from ${b}`)

test('Río Señora has editable named parts, three detail levels and portable files',()=>{
  const blend=file('blend')
  assert.equal(blend.toString('ascii',0,7),'BLENDER')
  for (const part of ['Traffic deck w603137820','Pier pair 02','South solid rail 6',
    'Mid Faded centre paint','Near North runoff marks']) {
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
  assert.deepEqual(parts.map(m=>m.name).sort(),['Asphalt','Concrete','Metal','Paint'])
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
  assert.ok(tris<5000 && radius<31)
  const bounds=new T.Box3().setFromObject(scene)
  near(bounds.min.y,0,.00001)
  near(bounds.max.y,8.15,.00001)
})

// x is along the way toward the east, s points to the south side.
function profile(x){
  const u=Math.abs(2*x/length)
  return 7.3-.3*u*u*(3-2*u)
}

function pavement(x){
  const step=length/12, a=Math.floor(x/step)*step, t=(x-a)/step
  return profile(a)*(1-t)+profile(a+step)*t
}

test('both tile ends and the two PBF nodes meet the deck within 1 cm',()=>{
  assert.ok(bridge)
  assert.equal(points.length,2)
  const all=parts.flatMap(vertices)
  const pavement=vertices(scene.getObjectByName('Asphalt'))
  for(const p of all){
    assert.ok(Math.abs(p.x)<=length/2+.0001)
    assert.ok(Math.abs(p.z)<=width/2+.0001)
  }
  for(const [sign,x,z,lon,lat,asl] of [
    [1,ex,ez,-79.2263629,9.1234926,25],
    [-1,wx,wz,-79.2268747,9.1233016,25]
  ]){
    const end=sign*length/2
    const rim=pavement.filter(v=>Math.abs(v.x-end)<.0001 && Math.abs(v.y+18-asl)<.0001)
    assert.ok(rim.length>=2)
    const midpoint=new T.Box3().setFromPoints(rim).getCenter(new T.Vector3()).applyAxisAngle(up,angle)
    midpoint.add(new T.Vector3(cx,18,cz))
    near(midpoint.distanceTo(new T.Vector3(x,asl,z)),0,.0001)
    near(midpoint.distanceTo(new T.Vector3((lon+79.52)*109967,asl,(8.97-lat)*110601)),0,.006)
    for(const s of [-4.67,-3.58,-1.8,0,1.8,3.58,4.67]){
      near(top(end-sign*.001,s).point.y+18,asl,.01)
    }
    for(const s of [-5,5]){
      assert.ok(all.some(v=>Math.abs(v.x-end)<.0001 && Math.abs(v.z-s)<.0001))
    }
  }
})

test('two lanes clear the solid barriers across the symmetric crown',()=>{
  for(let i=-47;i<=47;i++){
    const x=i*length/96
    for(const s of [-4.67,-1.79,1.79,4.67]) near(top(x,s).point.y,profile(x),.01)
    for(const sign of [-1,1]){
      near(top(x,4.84*sign).point.y,profile(x)+.85,.006)
      for (const h of [.075,.36,.8]){
        // Avoid casting exactly along shared end faces of adjacent pours.
        const hit=cast(local(x+.002,profile(x)+h,sign*5.25),local(0,0,-sign))
        near(hit.distance,.25,.0001)
      }
    }
  }
  near(top(0,1.8).point.y+18,25.30,.0001)
  for(const side of [-1,1]){
    const hit=cast(local(0,7.37,0),local(0,0,side))
    near(hit.distance,4.68,.0001)
  }
})

test('two pier pairs reach the 18 m datum below the four girders',()=>{
  const feet=vertices(scene.getObjectByName('Concrete')).filter(p=>p.y<.1)
  assert.ok(feet.every(p=>Math.abs(p.y)<.00001))
  for(const x of [-length/6,length/6]){
    for(const s of [-2.53,2.53]){
      for(const dx of [-.54,.54])for(const ds of [-.58,.58])
        assert.ok(feet.some(v=>Math.hypot(v.x-x-dx,v.z-s-ds)<.0001))
      near(cast(local(x,-1,s),up).point.y,0,.00001)
    }
    near(cast(local(x,-1,0),up).point.y,profile(x)-2.38,.0001)
  }
  for(const s of [-3.72,-1.24,1.24,3.72]){
    // The girders are straight between supports under the crowned roadway.
    near(cast(local(0,1,s),up).point.y,profile(length/6)-1.53,.001)
  }
})

test('paint stays faint and never protrudes more than 1 cm',()=>{
  for (const p of vertices(scene.getObjectByName('Paint'))){
    assert.ok(Math.abs(Math.abs(p.z)-.133)<.063 || Math.abs(Math.abs(p.z)-3.55)<.091)
    assert.ok(p.y-pavement(p.x)<.01)
  }
  for(const s of [-3.55,-.133,.133,3.55]){
    for(const sign of [-1,1]) assert.equal(top(sign*(length/2-.01),s).object.name,'Paint')
    const hit=top(.6,s)
    assert.equal(hit.object.name,'Paint')
    const tint=new T.Color().fromBufferAttribute(hit.object.geometry.attributes.color,hit.face.a)
    assert.ok(Math.max(tint.r,tint.g,tint.b)<.45)
  }
})
