import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename } from 'node:path'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const file=ext=>readFileSync(new URL('./transistmica.'+ext,import.meta.url))
const glb=file('glb')
const {scene}=await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts=[]
scene.traverse(o=>{if (o.isMesh) parts.push(o)})
const tile=JSON.parse(readFileSync(new URL('../../public/city/-6_-13.json',import.meta.url)))
const [,width,bridge,points]=tile.roads.find(r=>r[0]===177689218)
const [[nx,nz],[sx,sz]]=points
const cx=-11696.575, cz=-25921.805
const length=Math.hypot(nx-sx,nz-sz)
const angle=Math.atan2(sz-nz,nx-sx)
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

test('Transístmica has editable named parts, three detail levels and portable files',()=>{
  const blend=file('blend')
  assert.equal(blend.toString('ascii',0,7),'BLENDER')
  for (const part of ['Traffic deck w177689218','Pier pair 05','West top rail',
    'Mid Double yellow centre lines','Near West shoulder hatching']) {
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
  assert.ok(tris<9000 && radius<96)
  const bounds=new T.Box3().setFromObject(scene)
  near(bounds.min.y,0,.00001)
  near(bounds.max.y,10.1,.00001)
})

// x is along the way toward the north, s runs to geographic east.
function profile(x){
  const u=Math.abs(2*x/length)
  return 9-(x<0?1:.5)*u*u*(3-2*u)
}

test('both tile ends and the two PBF nodes meet the deck within 1 cm',()=>{
  assert.ok(bridge)
  assert.equal(width,11)
  assert.equal(points.length,2)
  const all=parts.flatMap(vertices)
  const pavement=vertices(scene.getObjectByName('Asphalt'))
  for(const p of all){
    assert.ok(Math.abs(p.x)<=length/2+.0001)
    assert.ok(Math.abs(p.z)<=width/2+.0001)
  }
  for(const [sign,x,z,lon,lat,asl] of [
    [1,nx,nz,-79.626297,9.2052308,33.5],
    [-1,sx,sz,-79.6264318,9.2035137,33]
  ]){
    const end=sign*length/2
    const rim=pavement.filter(v=>Math.abs(v.x-end)<.0001 && Math.abs(v.y+25-asl)<.0001)
    assert.ok(rim.length>=2)
    const midpoint=new T.Box3().setFromPoints(rim).getCenter(new T.Vector3()).applyAxisAngle(up,angle)
    midpoint.add(new T.Vector3(cx,25,cz))
    near(midpoint.distanceTo(new T.Vector3(x,asl,z)),0,.0001)
    near(midpoint.distanceTo(new T.Vector3((lon+79.52)*109967,asl,(8.97-lat)*110601)),0,.005)
    for(const s of [-5.19,-3.55,-.133,0,.133,3.55,5.19]){
      near(top(end-sign*.001,s).point.y+25,asl,.01)
    }
    for(const s of [-5.5,5.5]){
      assert.ok(all.some(v=>Math.abs(v.x-end)<.0001 && Math.abs(v.z-s)<.0001))
    }
  }
})

test('road follows the crest and keeps the two lanes and both shoulders open',()=>{
  for(let i=-95;i<=95;i++){
    const x=length*i/192
    for(const s of [-5.16,-1.78,1.78,5.16]) near(top(x,s).point.y,profile(x),.01)
    for(const s of [-5.35,5.35]) near(top(x,s).point.y,profile(x)+1.1,.02)
  }
  // The steel expansion joint sits 7 mm above the central deck section.
  const crown=vertices(scene.getObjectByName('Asphalt')).filter(p=>Math.abs(p.x)<.0001)
  near(Math.max(...crown.map(p=>p.y))+25,34,.0001)
  near(top(0,1.78).point.y+25,34.007,.0001)
})

test('five twin-column bents bottom at 25 m ASL and support the girders',()=>{
  const shafts=vertices(scene.getObjectByName('Concrete')).filter(p=>p.y<.1)
  assert.ok(shafts.every(p=>Math.abs(p.y)<.00001))
  for(let i=-2;i<=2;i++){
    const x=i*length/6
    for(const s of [-2.86,2.86]){
      for(const dx of [-.69,.69])for(const ds of [-.65,.65])
        assert.ok(shafts.some(v=>Math.hypot(v.x-x-dx,v.z-s-ds)<.0001))
      near(cast(local(x,-1,s),up).point.y,0,.00001)
    }
    near(cast(local(x,-1,0),up).point.y,profile(x)-2.97,.0001)
    for(const s of [-4.24,-2.12,0,2.12,4.24]){
      near(cast(local(x+2,1.5,s),up).point.y,profile(x+2)-1.86,.02)
    }
  }
})

test('double yellow, white edge lines, west-only hatching and open concrete rail slots',()=>{
  const x=length/96
  for(const s of [-3.55,-.133,.133,3.55,-4.405]){
    const hit=top(x,s)
    assert.equal(hit.object.name,'Paint')
    const color=new T.Color().fromBufferAttribute(hit.object.geometry.attributes.color,hit.face.a)
    assert.equal(color.b<.25,Math.abs(s)<1)
  }
  for(const s of [0,4.405]) assert.equal(top(x,s).object.name,'Asphalt')
  for(const sign of [-1,1]){
    for(let i=-47;i<48;i++){
      const a=i*length/96
      const outside=(u,h)=>cast(local(u,profile(u)+h,sign*6),local(0,0,-sign))
      const mid=a+length/192
      assert.equal(outside(mid,.80),undefined)
      assert.ok(outside(mid,.5).distance<1)
      assert.ok(outside(mid,1.02).distance<1)
      assert.ok(outside(a,.80).distance<1)
    }
  }
})
