import assert from 'node:assert/strict'
import test from 'node:test'
import * as THREE from 'three'
import { build } from './estadio.js'

const records = build(THREE)
const [stadium] = records
const {object,lat,lon,heightM} = stadium
const mesh = object.children[0]
const {index,attributes} = mesh.geometry
const vector = (x,y,z) => new THREE.Vector3(x,y,z).applyAxisAngle(
  new THREE.Vector3(0,1,0),-2.06*Math.PI/180)
const hit = (from,dir) => new THREE.Raycaster(vector(...from),vector(...dir)).intersectObject(mesh)[0]
const top = (x,z,y=40) => hit([x,y,z],[0,-1,0])?.point.y
const near = (actual,expected,tolerance=0.01) =>
  assert.ok(Math.abs(actual-expected)<tolerance,actual+' vs '+expected)

test('E1 exports one independent, ground-centred stadium replacing the building relation', () => {
  assert.equal(records.length,1)
  assert.deepEqual([lat,lon],[9.03587,-79.469475])
  assert.deepEqual(stadium.replaces,['r9080390'])
  assert.ok(stadium.sources.includes('https://www.openstreetmap.org/relation/9080390'))
  assert.ok(stadium.sources.includes('https://www.openstreetmap.org/relation/9080391'))
  assert.ok(object.isGroup && object.position.length()===0)
  assert.notEqual(build(THREE)[0].object,object)
  assert.equal(object.children.length,1)
  assert.equal(mesh.geometry.boundingBox.min.y,0)
  near(heightM,26.52)
})

test('E1 fits a 120 m level pad with one finite indexed draw and no zero-area triangles', () => {
  assert.ok(mesh.isMesh && mesh.material.vertexColors)
  assert.ok(index.count/3 < 25000 && attributes.position.count < 65536)
  for (const attribute of Object.values(attributes)) assert.ok(attribute.array.every(Number.isFinite))
  const p = attributes.position
  for (let i=0; i<p.count; i++) assert.ok(Math.hypot(p.getX(i),p.getZ(i)) < 120)
  const t = new THREE.Triangle()
  for (let i=0; i<index.count; i+=3) {
    t.setFromAttributeAndIndices(p,index.getX(i),index.getX(i+1),index.getX(i+2))
    assert.ok(t.getArea()>1e-6)
  }
})

test('E1 street facade follows the 28 outer vertices of OSM w180003519', () => {
  // © OpenStreetMap contributors (ODbL). Independent PBF offsets rounded
  // to 0.1 m in global east/south axes before any rotation of the model.
  const boundary = [
    [7,-111.1],[27.4,-106.3],[43,-99.6],[60,-88.6],
    [67.7,-94.2],[80.5,-75.3],[87,-57],[89.5,-36.7],
    [86.1,50.4],[76.5,76.6],[60,98.3],[52.4,90.9],
    [36.2,103.4],[14.4,111.8],[-10.9,112.9],[-38.7,104.8],
    [-60.8,87.6],[-69.1,94.6],[-82.7,76],[-88.4,60.5],
    [-91.5,40.8],[-89.8,-31.1],[-85.8,-55.9],[-75,-81],
    [-62.3,-97.3],[-54.6,-92.3],[-34.6,-102.9],[-12.6,-109.7],
  ]
  for (const [x,z] of boundary) {
    const ray = new THREE.Raycaster(new THREE.Vector3(1.5*x,6,1.5*z),
      new THREE.Vector3(-x,0,-z).normalize())
    const wall = ray.intersectObject(mesh)[0]
    near(wall.distance,Math.hypot(x,z)*0.5,6)
  }
})

test('open 105 × 68 m pitch, goals, eight track lanes and lower goal stands', () => {
  for (const side of [-1,1]) {
    near(top(side*34,20),0.36)
    near(top(17,side*52.5),0.36)
    near(top(0,side*52.5),2.85)
    for (let j=0; j<8; j++) {
      near(top(side*(37.4+1.22*j),19),0.30)
      near(top(side*(38+1.22*j),19),0.27)
    }
    assert.ok(top(3,side*99)>2 && top(3,side*99)<9)
  }
  near(top(0,0),0.38)
  near(top(9.15,0),0.37)
  near(top(13,13),0.31)
})

test('both roof wings clear the stepped tiers, with lamp banks on the front trusses', () => {
  for (const side of [-1,1]) {
    const seats = [57.1,61,64,68,71.3,76,83.7].map(x => top(side*x,side*12,21))
    for (let i=1; i<seats.length; i++) assert.ok(seats[i]>seats[i-1])
    assert.ok(top(side*61,side*12)>top(side*83,side*12))
    assert.ok(top(side*83,side*12)>22)
    assert.ok(top(side*57.81,side*4.625)>26)
  }
})

test('west players’ tunnel and entrance gates have depth and clear openings', () => {
  const inside = z => hit([-54,1,z],[-1,0,0]).distance
  near(inside(0),11)
  near(inside(5),3)
  const outside = z => hit([-108,2,z],[1,0,0]).distance
  assert.ok(outside(15)-outside(0)>5)
  assert.ok(outside(32)-outside(0)>5)
})
