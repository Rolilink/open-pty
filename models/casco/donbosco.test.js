import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const file = ext=>readFileSync(new URL('./donbosco.'+ext,import.meta.url))
const glb = file('glb')
const {scene} = await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts = []
scene.traverse(o=>{ if(o.isMesh) parts.push(o) })
const [mesh] = parts
const {attributes,index} = mesh.geometry
const axis = 23.9822609*Math.PI/180
const up = new T.Vector3(0,1,0)
const station = (x,y,z)=>new T.Vector3(x,y,z).applyAxisAngle(up,axis)
const map = ([lon,lat],y=0)=>new T.Vector3(
  (lon+79.4203761)*109967,y,(9.0631074-lat)*110601)
const near = (a,b,e=.02)=>assert.ok(Math.abs(a-b)<=e,`${a} differs from ${b}`)
const cast = (p,dir)=>new T.Raycaster(p,dir).intersectObject(scene)
const down = (x,y,z)=>cast(station(x,y,z),new T.Vector3(0,-1,0))[0]?.point.y
const vertices = Array.from({length:attributes.position.count},(_,i)=>
  new T.Vector3().fromBufferAttribute(attributes.position,i).applyMatrix4(mesh.matrixWorld))

test('Don Bosco is an editable Blender asset with one self-contained Y-up draw',()=>{
  const blend = file('blend')
  assert.equal(blend.toString('ascii',0,7),'BLENDER')
  for (const label of ['Paired station piers','South platform','Metal vault','Footbridge deck','North entry']) {
    assert.ok(blend.includes(label))
  }
  for (const bytes of [blend,glb]) assert.ok(!bytes.includes('/Users/'))
  const json = JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)))
  assert.equal(json.images,undefined)
  assert.ok(json.buffers.every(b=>!b.uri))
  assert.equal(parts.length,1)
  assert.ok(mesh.material.vertexColors && mesh.material.color.getHex()===0xffffff)
  assert.ok(index.count<=6500*3 && index.count>0)
  assert.ok(index.array.every(i=>i<vertices.length))
  for (const a of [attributes.position,attributes.normal,attributes.color]) {
    assert.equal(a.count,vertices.length)
    assert.ok(a.array.every(Number.isFinite))
  }
  const bounds = new T.Box3().setFromObject(scene)
  near(bounds.min.y,0)
  near(bounds.max.y,22.65)
  assert.ok(vertices.every(p=>Math.hypot(p.x,p.z)<92))
  for (let i=0;i<index.count;i+=3) {
    const [a,b,c]=index.array.subarray(i,i+3)
    assert.ok(new T.Triangle(vertices[a],vertices[b],vertices[c]).getArea()>1e-7)
  }
})

test('mapped roof corners and both platform axes align with the station',()=>{
  for (const p of [[-79.4208445,9.0630458],[-79.4207345,9.0628033],
    [-79.4199077,9.063169],[-79.4200177,9.0634115]]) {
    assert.ok(vertices.some(v=>v.y>16 && v.distanceTo(map(p,v.y))<.35))
  }
  for (const [a,b] of [
    [[-79.42004,9.0632845],[-79.4207856,9.0629441]],
    [[-79.4207306,9.0628395],[-79.419993,9.0631799]]
  ]) {
    for (let i=1;i<20;i++) {
      const origin=map(a,15).lerp(map(b,15),i/20)
      near(cast(origin,new T.Vector3(0,-1,0))[0]?.point.y,13,.06)
    }
  }
})

// Transform every triangle into each track segment's frame for continuous
// clearance testing, including the skew between the shell and guideways.
test('both 3.35 m slabs and train envelopes are clear from 10.4 to 17.5 m',()=>{
  for (const line of [
    [[-79.4208151,9.0628315],[-79.4203942,9.0630276],[-79.4191146,9.0636235]],
    [[-79.4208393,9.0628739],[-79.4204102,9.0630721],[-79.4191361,9.0636606]]
  ]) {
    for (let j=1;j<line.length;j++) {
      const a=map(line[j-1]), along=map(line[j]).sub(a)
      const length=along.length()
      along.normalize()
      const side=new T.Vector3(-along.z,0,along.x)
      const local=vertices.map(v=>{
        const d=v.clone().sub(a)
        return new T.Vector3(d.dot(along),d.y,d.dot(side))
      })
      const box=new T.Box3(new T.Vector3(0,10.401,-1.675),new T.Vector3(length,17.5,1.675))
      const triangle=new T.Triangle()
      for(let i=0;i<index.count;i+=3) {
        triangle.setFromPointsAndIndices(local,index.getX(i),index.getX(i+1),index.getX(i+2))
        assert.ok(!box.intersectsTriangle(triangle),`track obstruction at triangle ${i/3}`)
      }
    }
  }
})

test('the nearest west approach pier clears the crossing and its canopy',()=>{
  // Projected centre (-58.22, 5.55), 3.53 m crosshead half-span. Include
  // the slight skew of the approach in a conservative bounding box.
  const pier=new T.Box3(new T.Vector3(-59.13,0,1.92),new T.Vector3(-57.31,10.46,9.18))
  const local=vertices.map(v=>v.clone().applyAxisAngle(up,-axis))
  const triangle=new T.Triangle()
  for(let i=0;i<index.count;i+=3) {
    triangle.setFromPointsAndIndices(local,index.getX(i),index.getX(i+1),index.getX(i+2))
    assert.ok(!pier.intersectsTriangle(triangle))
  }
})

test('covered footbridge clears both carriageways and serves both stair feet',()=>{
  for (const center of [15.1,29.1]) {
    for(let s=center-5.5;s<=center+5.5;s+=.5) {
      near(cast(station(-53.7,0,s),up)[0]?.point.y,6.04)
      near(down(-53.7,9,s),6.65)
      near(down(-53.7,12,s),9.87)
    }
  }
  for(const [lonlat,head] of [
    [[-79.4205974,9.0632253],[-49.96,-22.24]],
    [[-79.4208528,9.0624481],[-57.87,45.78]]
  ]) {
    let previous=0
    for(let i=0;i<36;i++){
      const p=map(lonlat).lerp(station(head[0],0,head[1]),(i+.5)/36)
      const y=cast(p.setY(previous+1),new T.Vector3(0,-1,0))[0]?.point.y
      near(y-previous,6.65/36)
      previous=y
    }
    near(previous,6.65)
  }
})
