import test from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { buildWoodland } from './woodland.js'

const ground = (x,z) => 62 + x*.004 - z*.008
const rows = Array.from({length:15000}, (_,i) => [
  -15980.12 + (i%120)*14.123, -7998.17 + Math.floor(i/120)*13.111,
  2.5 + (i%8)*.5, 7 + (i%13)
])

test('15k trees fit one indexed draw, with one ground sample per placement',()=>{
  let samples = 0
  const mesh = buildWoodland(THREE,rows,(x,z)=>{
    assert.equal(x,rows[samples][0])
    assert.equal(z,rows[samples++][1])
    return ground(x,z)
  })
  assert.equal(samples,rows.length)
  assert.ok(mesh.isMesh && !mesh.children.length && !mesh.geometry.groups.length)
  assert.ok(mesh.material.isMeshLambertMaterial && mesh.material.vertexColors)
  assert.ok(!mesh.material.transparent && !mesh.castShadow)
  const {attributes:{position:p,normal,color,uv},index} = mesh.geometry
  assert.ok(index.array instanceof Uint32Array)
  assert.ok(index.count <= 22*3*rows.length)
  assert.ok(index.array.every(i=>i<p.count))
  assert.ok(normal.normalized && color.normalized)
  for (const attribute of [p,normal,color,uv]) {
    assert.equal(attribute.count,p.count)
    assert.ok(attribute.array.every(Number.isFinite))
  }
  const stride = p.count/rows.length
  assert.equal(stride,15)
  const tints = new Set()
  for (let i=0; i<rows.length; i++) {
    const [x,z,r,h] = rows[i]
    const y = ground(x,z)
    let top = -Infinity, bottom = Infinity, reach = 0
    for (let j=i*stride; j<(i+1)*stride; j++) {
      reach = Math.max(reach,Math.hypot(p.getX(j)-x,p.getZ(j)-z))
      top = Math.max(top,p.getY(j))
      bottom = Math.min(bottom,p.getY(j))
      assert.ok(Math.abs(Math.hypot(normal.getX(j),normal.getY(j),normal.getZ(j))-1)<.01)
    }
    assert.ok(reach<=r && reach>r*.85)
    assert.ok(Math.abs(top-y-h)<.0001 && bottom<y && bottom>y-1)
    const tip = i*stride+10
    tints.add(color.getX(tip)+','+color.getY(tip))
  }
  assert.ok(tints.size>100)
})

test('both crown and trunk are closed with outward winding',()=>{
  const trees = rows.slice(0,208)
  const {attributes:{position},index} = buildWoodland(THREE,trees,ground).geometry
  assert.ok(index.array instanceof Uint16Array)
  const point = i=>new THREE.Vector3().fromBufferAttribute(position,i)
  for (let i=0; i<trees.length; i++) {
    const [x,z,,h] = trees[i]
    const peak = ground(x,z)+h
    const center = new THREE.Vector3(x,peak-.4*(peak-position.getY(i*15)),z)
    const edges = new Set()
    for (let k=i*66; k<(i+1)*66; k+=3) {
      const [a,b,c] = index.array.subarray(k,k+3)
      if (a>=i*15+11) center.y = ground(x,z)+1
      const origin = point(a)
      const normal = point(b).sub(origin).cross(point(c).sub(origin))
      assert.ok(normal.dot(origin.sub(center))>0)
      for (const [u,v] of [[a,b],[b,c],[c,a]]) {
        assert.equal(Math.floor(u/15),i)
        if (!edges.delete(v+','+u)) edges.add(u+','+v)
      }
    }
    assert.equal(edges.size,0)
  }
})

test('tile order and splitting preserve geometry, shading and shared resources',()=>{
  const first = Object.freeze(rows[0].slice())
  const next = Object.freeze(rows[1].slice())
  const solo = buildWoodland(THREE,[first],ground)
  const pair = buildWoodland(THREE,Object.freeze([next,first]),ground)
  assert.equal(pair.material,solo.material)
  assert.ok(pair.material.map.isDataTexture && pair.material.map.generateMipmaps)
  for (const [name,attr] of Object.entries(solo.geometry.attributes)) {
    assert.deepEqual(pair.geometry.attributes[name].array.subarray(attr.array.length),attr.array)
  }
  const empty = buildWoodland(THREE,[],()=>assert.fail('empty tile sampled terrain'))
  assert.ok(empty.isMesh && empty.geometry.index.count===0)
})
