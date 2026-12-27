import test from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { build } from './index.js'

const landmarks = build(THREE)
test('Casco replacement IDs and placements', () => {
  const expected = [
    ['w140348509',8.9526245,-79.5353488],
    ['w140348512',8.9528096,-79.5331013],
    ['w301268537',8.9519771,-79.5349439],
    ['r2389829',8.9518095,-79.5346679],
    ['w140348512',8.9524557,-79.5331373],
    ['w301268556',8.9527236,-79.5366254],
    ['w157401240',8.9513820,-79.5360096]
  ]
  assert.equal(landmarks.length, expected.length)
  assert.equal(new Set(landmarks.map(r=>r.name)).size, expected.length)
  expected.forEach(([id,lat,lon],i)=>{
    const record = landmarks[i]
    assert.ok(record.replaces.includes(id))
    assert.ok(Math.hypot((lat-record.lat)*110600,(lon-record.lon)*109980)<3)
    assert.ok(record.sources.every(url=>new URL(url).protocol === 'https:'))
    assert.ok(record.sources.some(url=>url.endsWith('/'+id.slice(1))))
  })
})

for (const {object,name,heightM} of landmarks) test(name, () => {
  assert.ok(object.isGroup && object.name === name)
  assert.equal(object.children.length,1)
  const mesh = object.children[0]
  assert.ok(mesh.isMesh && mesh.material.vertexColors)
  const bounds = new THREE.Box3().setFromObject(object)
  const center = bounds.getCenter(new THREE.Vector3())
  assert.ok(Math.hypot(center.x,center.z,bounds.min.y)<1e-4)
  assert.ok(Math.abs(bounds.max.y-heightM)<0.006 && heightM>10 && heightM<40)
  const {index,attributes:{position,color,normal}} = mesh.geometry
  assert.ok(index.count>0 && index.count<=12000)
  for (const attr of [position,color,normal]) {
    assert.equal(attr.count,position.count)
    assert.ok(attr.array.every(Number.isFinite))
  }
  const a = new THREE.Vector3(), b = a.clone(), c = a.clone()
  for (let i=0;i<index.count;i+=3) {
    a.fromBufferAttribute(position,index.getX(i))
    b.fromBufferAttribute(position,index.getX(i+1))
    c.fromBufferAttribute(position,index.getX(i+2))
    assert.ok(b.sub(a).cross(c.sub(a)).lengthSq()>1e-12, 'invalid triangle '+i/3)
  }
})
