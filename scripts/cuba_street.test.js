// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Box3, BufferGeometry, Float32BufferAttribute, Mesh, Raycaster, Triangle, Vector3} from 'three'
import {calidoniaFurniture} from '../src/calidonia.js'
import {tileMeshes} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'

const read = path => JSON.parse(readFileSync(new URL(path,import.meta.url)))
const city = read('../public/city/-1_-1.json')
const heights = readFileSync(new URL('../public/relief/heights.bin',import.meta.url))
const ground = cutTerrain(makeTerrain(read('../public/relief/grid.json'),
  heights.buffer.slice(heights.byteOffset,heights.byteOffset+heights.byteLength),nativePads()),[])
const calle39 = 28878137, service = 1323034165
const counts = new Map([[calle39,576],[service,120]])
const meshFor = (row,elevation) => tileMeshes({roads:[row],buildings:[]},new Set(),elevation)[0]
const position = mesh => mesh.geometry.attributes.position
const near = (a,b,tolerance=.003) => assert.ok(Math.abs(a-b)<tolerance,`${a} vs ${b}`)
const fixture = (source,start,end=position(source).count) => {
  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(position(source).array.slice(start*3,end*3),3))
  geometry.computeVertexNormals()
  return new Mesh(geometry,source.material)
}
const points = mesh => Array.from({length:position(mesh).count},(_,i)=>
  new Vector3().fromBufferAttribute(position(mesh),i))
const owners = city.roads.filter(([id])=>counts.has(id))
const [signals,gate] = [...counts].map(([id,count])=>{
  const rows = owners.filter(row=>row[0]===id)
  assert.equal(rows.length,1,`w${id} owner count`)
  return fixture(meshFor(rows[0],ground),0,count)
})

const heads = [
  [[-1521.195504,-351.777541],[-1512.5,-353],3.65,119.764],
  [[-1521.195504,-351.777541],[-1524.5,-359.5],3.85,29.393],
  [[-1411.81133,-290.106423],[-1403,-291.5],3.65,119.560],
  [[-1411.81133,-290.106423],[-1408,-282],3.85,209.569]
]
const forward = bearing => {
  const angle = bearing*Math.PI/180
  return new Vector3(Math.sin(angle),0,-Math.cos(angle))
}
const gateNode = new Vector3(-1460.603687,0,-432.062806)
const [, , ,[start,end]] = owners.find(row=>row[0]===service)
const gateAxis = new Vector3(end[0]-start[0],0,end[1]-start[1]).normalize()

test('the two junctions share one Calle 39 owner and the gate has one service-way owner',()=>{
  for(const [id,,,axis] of city.roads) {
    if(![calle39,service,28878053,386989162].includes(id)) continue
    let vertices = 0
    const batch = {tint(){},quad(){vertices+=6},triangle(){vertices+=3}}
    calidoniaFurniture(batch,id,axis,ground)
    // The avenue owns the Metro Santo Tomas stop and no separate signal.
    const stopVertices = id===386989162 ? 174 : 0
    assert.equal(vertices,(counts.get(id)??0)+stopVertices,`w${id}`)
  }
})

test('the four grounded heads face the two incoming approaches at each junction',()=>{
  for(const [junction,[x,z],height,bearing] of heads) {
    const facing = forward(bearing)
    assert.ok(new Vector3(x-junction[0],0,z-junction[1]).dot(facing)>0)
    const post = points(signals).filter(p=>Math.hypot(p.x-x,p.z-z)<.4)
    near(Math.max(...post.map(p=>p.y)),ground(x,z)+height)
    checkFoot(post,x,z)
    for(const drop of [.155,.405,.655]) {
      const lens = new Vector3(x,ground(x,z)+height-drop,z).addScaledVector(facing,.237)
      const ray = new Raycaster(lens.clone().addScaledVector(facing,3),facing.clone().negate())
      const [hit] = ray.intersectObject(signals)
      near(hit?.distance,3)
      assert.ok(hit.face.normal.dot(facing)>.999)
    }
  }
})

test('the open gate sits at the mapped station and parks back along the verge',()=>{
  const vertices = points(gate)
  const foot = vertices.slice(0,30)
  const base = new Box3().setFromPoints(foot).getCenter(new Vector3())
  const delta = base.clone().sub(gateNode)
  near(delta.dot(gateAxis),0)
  const normal = new Vector3(-gateAxis.z,0,gateAxis.x)
  const roadStart = new Vector3(start[0],0,start[1])
  near(base.clone().sub(roadStart).dot(normal),-3.75)
  checkFoot(foot,base.x,base.z)
  near(Math.max(...vertices.map(p=>p.y)),ground(base.x,base.z)+1.04)
  const leaf = vertices.slice(60)
  near(Math.min(...leaf.map(p=>p.clone().sub(base).dot(gateAxis))),-2.55)
  assert.ok(leaf.every(p=>p.clone().sub(base).dot(gateAxis)<0 && p.y>ground(p.x,p.z)+.35))
})

function checkFoot(vertices,x,z) {
  const foot = vertices.filter(p=>p.y<ground(x,z)+.06)
  assert.ok(foot.length>=4)
  for(const p of foot) near(p.y,ground(p.x,p.z)-.025)
}

test('fixture envelopes clear rendered pavement, paint and building plots',()=>{
  const background = tileMeshes({...city,roads:city.roads.filter(([id])=>!counts.has(id))},new Set(),ground)
  for(const row of owners) background.push(fixture(meshFor(row,ground),counts.get(row[0])))
  const signalPoints = points(signals)
  const envelopes = heads.map(([, [x,z]])=>[
    signalPoints.filter(p=>Math.hypot(p.x-x,p.z-z)<.4),1,0
  ])
  envelopes.push([points(gate),gateAxis.x,gateAxis.z])
  for(const [vertices,dx,dz] of envelopes) {
    const project = ({x,z}) => new Vector3(x*dx+z*dz,0,-x*dz+z*dx)
    const box = new Box3().setFromPoints(vertices.map(project))
    box.min.y = -1
    box.max.y = 1
    for(const mesh of background) {
      const pos = position(mesh)
      for(let i=0;i<pos.count;i+=3) {
        const triangle = new Triangle(...[0,1,2].map(j=>
          project(new Vector3().fromBufferAttribute(pos,i+j))))
        assert.ok(!box.intersectsTriangle(triangle),`Fixture overlap at ${triangle.a.toArray()}`)
      }
    }
  }
})

test('Calle 39 and the service way retain their paved widths and road grade',()=>{
  const slope = (x,z)=>12+.013*x-.021*z
  for(const row of owners) {
    const [id,width,,axis] = row
    assert.equal(width,id===calle39?7:4)
    const mesh = fixture(meshFor(row,slope),counts.get(id))
    const hitAt = (x,z) => new Raycaster(new Vector3(x,100,z),new Vector3(0,-1,0))
      .intersectObject(mesh)[0]?.point.y
    for(let i=1;i<axis.length;i++) {
      const [x,z] = axis[i-1], [u,v] = axis[i]
      const length = Math.hypot(u-x,v-z)
      const at = (f,s)=>[x+f*(u-x)-s*(v-z)/length,z+f*(v-z)+s*(u-x)/length]
      const lift = .32+.015*width
      for(const f of [.25,.5,.75]) {
        for(const side of [-1,1]) {
          const inside = at(f,side*(width/2-.01))
          const outside = at(f,side*(width/2+.01))
          near(hitAt(...inside),slope(...inside)+lift)
          if(id===calle39) near(hitAt(...outside),slope(...outside)+lift-.08)
          else assert.equal(hitAt(...outside),undefined)
        }
      }
    }
  }
})
