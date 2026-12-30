// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Box3, BufferGeometry, Float32BufferAttribute, Mesh, Raycaster, Triangle, Vector3} from 'three'
import {calidoniaFurniture} from '../src/calidonia.js'
import {tileMeshes} from '../src/geometry.js'

const city = JSON.parse(readFileSync(new URL('../public/city/-1_-1.json',import.meta.url)))
const ground = (x,z) => 12 + .013*(x+1600) - .021*z
const street = 386987699
const aisle = 1309108770
const counts = new Map([[street,576],[aisle,120]])
const position = mesh => mesh.geometry.attributes.position
const point = (mesh,i) => new Vector3().fromBufferAttribute(position(mesh),i)
const near = (actual,expected) => assert.ok(Math.abs(actual-expected)<.003,`${actual} vs ${expected}`)
const direction = ([x,z],[u,v]) => new Vector3(u-x,0,v-z).normalize()

function meshFor(id) {
  const rows = city.roads.filter(row=>row[0]===id)
  assert.equal(rows.length,1,`w${id} owner count`)
  return tileMeshes({roads:rows,buildings:[]},new Set(),ground)[0]
}

function sliceMesh(mesh,start,end=position(mesh).count) {
  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(position(mesh).array.slice(start*3,end*3),3))
  geometry.computeVertexNormals()
  return new Mesh(geometry,mesh.material)
}

const streetMesh = meshFor(street)
const aisleMesh = meshFor(aisle)
const signals = sliceMesh(streetMesh,0,counts.get(street))
const gate = sliceMesh(aisleMesh,0,counts.get(aisle))
// Bearings from each signal node toward the preceding node on its one-way approach.
const heads = [
  [[-1628.5,-145.5],3.65,119.605],
  [[-1638,-168],3.85,29.883],
  [[-1512,-94.5],3.65,119.363],
  [[-1536.5,-92],3.85,209.645]
]
const [start,end] = city.roads.find(row=>row[0]===aisle)[3]
const axis = direction(start,end)
const normal = new Vector3(-axis.z,0,axis.x)
const vertices = (mesh,start,end) => Array.from({length:end-start},(_,i)=>point(mesh,start+i))

test('each fixture in calidoniaFurniture has exactly one owning road in this tile',()=>{
  // Count vertices from every fixture, including those outside the Hatillo block.
  // Each signal head emits 144 vertices and a gate emits 120.
  // The two bus markers here each use 174 vertices. Calle Basílica owns
  // the whole forecourt. Avenida Central's poles follow the avenue layer
  // and have their own counts in basilica_streets.test.js.
  const expected = new Map([
    ...counts,[386567272,432],[28878137,576],
    [1449281338,120],[1323034169,120],[1323034165,120],
    [146798975,120],[1583850764,120],[1586577180,120],
    [600407152,240],[1568985178,120],
    [386989162,174],[619834152,174],[28878183,7602],[1361074757,1992]
  ])
  for(const [id,,,points] of city.roads) {
    let count = 0
    const batch = {tint(){},quad(){count+=6},triangle(){count+=3}}
    calidoniaFurniture(batch,id,points,ground)
    assert.equal(count,expected.get(id)??0,`w${id}`)
    expected.delete(id)
  }
  assert.deepEqual([...expected.keys()],[])
})

test('grounded heads face the incoming one-way bearings',()=>{
  for(const [i,[[x,z],height,bearing]] of heads.entries()) {
    const at = ground(x,z)
    const post = vertices(signals,i*144,(i+1)*144)
    near(Math.max(...post.map(p=>p.y)),at+height)
    checkFoot(post.slice(0,30))
    const angle = bearing*Math.PI/180
    const facing = new Vector3(Math.sin(angle),0,-Math.cos(angle))
    for(const drop of [.155,.405,.655]) {
      const lens = new Vector3(x,at+height-drop,z).addScaledVector(facing,.237)
      const ray = new Raycaster(lens.clone().addScaledVector(facing,3),facing.clone().negate())
      const [hit] = ray.intersectObject(signals)
      near(hit?.distance,3)
      assert.ok(hit.face.normal.dot(facing)>.99999)
    }
  }
})

test('the gate is grounded at the mapped station and its leaf runs along the verge',()=>{
  const node = new Vector3(-1627.2587,0,-57.2913)
  const foot = vertices(gate,0,30)
  const base = new Box3().setFromPoints(foot).getCenter(new Vector3())
  near(base.clone().sub(node).dot(axis),0)
  near(base.clone().sub(new Vector3(start[0],0,start[1])).dot(normal),-3.45)
  checkFoot(foot)
  near(new Box3().setFromBufferAttribute(position(gate)).max.y,ground(base.x,base.z)+1.04)
  const leaf = vertices(gate,60,120)
  near(Math.max(...leaf.map(p=>p.clone().sub(base).dot(axis))),2.55)
  assert.ok(leaf.every(p=>p.clone().sub(base).dot(axis)>0 && p.y>ground(p.x,p.z)+.7))
})

function checkFoot(points) {
  const bottom = points.filter(p=>p.y<ground(p.x,p.z))
  assert.ok(bottom.length>=4)
  for(const p of bottom) near(p.y,ground(p.x,p.z)-.025)
}

test('fixture envelopes have at least 0.35 m clearance in plan from tile meshes',()=>{
  const background = tileMeshes({...city,roads:city.roads.filter(([id])=>!counts.has(id))},new Set(),ground)
  background.push(sliceMesh(streetMesh,counts.get(street)),sliceMesh(aisleMesh,counts.get(aisle)))
  const envelopes = heads.map((_,i)=>[vertices(signals,i*144,(i+1)*144),1,0])
  envelopes.push([vertices(gate,0,120),axis.x,axis.z])
  for(const [points,dx,dz] of envelopes) {
    const project = p => {
      const {x,z} = p
      return p.set(x*dx+z*dz,0,-x*dz+z*dx)
    }
    const box = new Box3().setFromPoints(points.map(project)).expandByScalar(.35)
    box.min.y = -1
    box.max.y = 1
    const triangle = new Triangle()
    for(const mesh of background) {
      const pos = position(mesh)
      for(let i=0;i<pos.count;i+=3) {
        project(triangle.a.fromBufferAttribute(pos,i))
        project(triangle.b.fromBufferAttribute(pos,i+1))
        project(triangle.c.fromBufferAttribute(pos,i+2))
        assert.ok(!box.intersectsTriangle(triangle),`Fixture overlap near ${triangle.a.toArray()}`)
      }
    }
  }
})
