// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Box3, Triangle, Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {nativePads} from '../src/metro.js'
import {makeTerrain} from '../src/relief.js'

const read = path => readFileSync(new URL(path,import.meta.url))
const city = JSON.parse(read('../public/city/-1_-1.json'))
const heights = read('../public/relief/heights.bin')
const ground = makeTerrain(JSON.parse(read('../public/relief/grid.json')),
  heights.buffer.slice(heights.byteOffset,heights.byteOffset+heights.byteLength),nativePads())
const gates = [
  {id:146798975,node:[-1409.7,-105.5797],bearing:210.30,length:3.5},
  {id:1583850764,node:[-1493.9347,-67.8648],bearing:209.29,length:2.8},
  {id:1586577180,node:[-1509.1871,-182.193],bearing:210.17,length:2.2}
]
const gateVertices = 120
const position = mesh => mesh.geometry.attributes.position
const near = (actual,expected,tolerance=.003) =>
  assert.ok(Math.abs(actual-expected)<tolerance,`${actual} vs ${expected}`)

const fixtures = gates.map(({id,node,bearing,length})=>{
  const roads = city.roads.filter(row=>row[0]===id)
  assert.equal(roads.length,1,`w${id} owner count`)
  const [mesh] = tileMeshes({roads,buildings:[]},new Set(),ground)
  const vertices = Array.from({length:gateVertices},(_,i)=>
    new Vector3().fromBufferAttribute(position(mesh),i))
  const foot = vertices.slice(0,30)
  const base = new Box3().setFromPoints(foot).getCenter(new Vector3()).setY(0)
  const angle = bearing*Math.PI/180
  const forward = new Vector3(Math.sin(angle),0,-Math.cos(angle))
  const across = new Vector3(-forward.z,0,forward.x)
  return {id,node,length,mesh,vertices,foot,base,forward,across,width:roads[0][1]}
})

test('the three roadside gates match their mapped stations and follow their verges on local ground',()=>{
  for(const {node,length,vertices,foot,base,forward,across,width,id} of fixtures) {
    assert.equal(width,4)
    const delta = base.clone().sub(new Vector3(node[0],0,node[1]))
    near(delta.dot(forward),0)
    const offset = delta.dot(across)
    assert.ok(offset>width/2+.2 && offset<width/2+.6,`w${id} hinge offset ${offset}`)
    const bottom = foot.filter(p=>p.y<ground(p.x,p.z))
    assert.ok(bottom.length>=4)
    for(const p of bottom) near(p.y,ground(p.x,p.z)-.025)
    near(Math.max(...vertices.map(p=>p.y)),ground(base.x,base.z)+1.04)
    const leaf = vertices.slice(60)
    const reach = leaf.map(p=>p.clone().sub(base).dot(forward))
    near(Math.min(...reach),.025)
    near(Math.max(...reach),length)
    assert.ok(leaf.every(p=>Math.abs(p.clone().sub(base).dot(across))<.047))
    assert.ok(leaf.every(p=>p.y-ground(p.x,p.z)>.65 && p.y-ground(p.x,p.z)<1.12))
  }
})

test('gate footprints clear existing buildings, driveways and pavement',()=>{
  const owners = new Set(gates.map(({id})=>id))
  const background = tileMeshes({...city,roads:city.roads.filter(([id])=>!owners.has(id))},new Set(),ground)
    .map(mesh=>[position(mesh),0])
  for(const {mesh} of fixtures) background.push([position(mesh),gateVertices])
  for(const {id,vertices,forward,across,base} of fixtures) {
    const project = p => p.set(p.dot(forward)-base.dot(forward),0,p.dot(across)-base.dot(across))
    const envelope = new Box3().setFromPoints(vertices.map(p=>project(p.clone()))).expandByScalar(.15)
    const triangle = new Triangle()
    for(const [points,start] of background) {
      for(let i=start;i<points.count;i+=3) {
        project(triangle.a.fromBufferAttribute(points,i))
        project(triangle.b.fromBufferAttribute(points,i+1))
        project(triangle.c.fromBufferAttribute(points,i+2))
        assert.ok(!envelope.intersectsTriangle(triangle),`w${id} fixture lacks 0.15 m plan clearance`)
      }
    }
  }
})
