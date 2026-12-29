// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Box3, Raycaster, Triangle, Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'

const read = path => JSON.parse(readFileSync(new URL(path,import.meta.url)))
const city = read('../public/city/-1_-1.json')
const heights = readFileSync(new URL('../public/relief/heights.bin',import.meta.url))
const ground = cutTerrain(makeTerrain(read('../public/relief/grid.json'),
  heights.buffer.slice(heights.byteOffset,heights.byteOffset+heights.byteLength),nativePads()),[])

const owners = [386567272,1449281338,1323034169]
const meshFor = row => tileMeshes({roads:[row],buildings:[]},new Set(),ground)[0]
const attr = (mesh,name) => mesh.geometry.getAttribute(name).array
const fixtureMeshes = owners.map(id=>{
  const rows=city.roads.filter(row=>row[0]===id)
  assert.equal(rows.length,1)
  const row=rows[0]
  const decorated=meshFor(row)
  // All three owners use generic pavement. An unused ID gives the same
  // road ribbon without the furniture hook.
  const plain=meshFor([0,...row.slice(1)])
  for(const name of ['position','color','normal']) {
    const original=attr(plain,name)
    assert.deepEqual(attr(decorated,name).slice(-original.length),original)
    decorated.geometry.setAttribute(name,new plain.geometry.attributes[name].constructor(
      attr(decorated,name).slice(0,-original.length),3))
  }
  return decorated
})

const [roadMesh,buildings] = tileMeshes({
  ...city,
  roads:city.roads.map(row=>owners.includes(row[0])?[0,...row.slice(1)]:row)
},new Set(),ground)

const close = (a,b,tolerance=.003) => assert.ok(Math.abs(a-b)<tolerance,`${a} vs ${b}`)
function vertices(mesh) {
  const pos=mesh.geometry.attributes.position
  return Array.from({length:pos.count},(_,i)=>new Vector3().fromBufferAttribute(pos,i))
}

test('grounded signal posts and gates fit in the existing batch',()=>{
  const count=fixtureMeshes.reduce((total,mesh)=>total+mesh.geometry.attributes.position.count/3,0)
  assert.ok(count>0 && count<=230,count)
  const signal=vertices(fixtureMeshes[0])
  for(const [x,z,height] of [[-1197,-161,3.85],[-1202,-178,3.65],[-1208,-168,3.65]]) {
    const post=signal.filter(p=>Math.hypot(p.x-x,p.z-z)<.45)
    close(Math.max(...post.map(p=>p.y)),ground(x,z)+height)
    const foot=post.filter(p=>p.y<ground(x,z)+.04)
    assert.ok(foot.length>=4)
    for(const p of foot) close(p.y,ground(p.x,p.z)-.025)
    const ray=new Raycaster(new Vector3(x,ground(x,z)+7,z),new Vector3(0,-1,0))
    assert.ok(ray.intersectObject(fixtureMeshes[0]).length)
  }
  for(const [mesh,[x,z]] of [[fixtureMeshes[1],[-1207.843,-267.337]],
    [fixtureMeshes[2],[-1191.856,-258.237]]]) {
    const foot=vertices(mesh).filter(p=>p.y<ground(x,z)+.04)
    assert.ok(foot.length>=4)
    for(const p of foot) close(p.y,ground(p.x,p.z)-.025)
    const ray=new Raycaster(new Vector3(x,ground(x,z)+3,z),new Vector3(0,-1,0))
    close(ray.intersectObject(mesh)[0]?.point.y,ground(x,z)+1.04,.04)
  }
})

test('each lens face is visible from its mapped incoming direction',()=>{
  const junction=[-1199.4101,-169.3412]
  const approaches=[
    [386567272,-1197,-161,3.85],
    [561329246,-1202,-178,3.65],
    [561329247,-1208,-168,3.65]
  ]
  for(const [id,x,z,height] of approaches) {
    const [row]=city.roads.filter(road=>road[0]===id)
    const approach=row[3].find(p=>Math.hypot(p[0]-junction[0],p[1]-junction[1])>10)
    const facing=new Vector3(approach[0]-junction[0],0,approach[1]-junction[1]).normalize()
    for(const drop of [.155,.405,.655]) {
      const lens=new Vector3(x,ground(x,z)+height-drop,z).addScaledVector(facing,.237)
      const ray=new Raycaster(lens.clone().addScaledVector(facing,3),facing.clone().negate())
      const [hit]=ray.intersectObject(fixtureMeshes[0])
      close(hit?.distance,3,.001)
      assert.ok(hit.face.normal.dot(facing)>.999)
    }
  }
})

test('fixture envelopes clear the rendered road, kerbs and building meshes in plan',()=>{
  const positions=vertices(fixtureMeshes[0])
  const envelopes=[[-1197,-161],[-1202,-178],[-1208,-168]].map(([x,z])=>{
    const points=positions.filter(p=>Math.hypot(p.x-x,p.z-z)<.45)
    return [new Box3().setFromPoints(points),1,0]
  })
  for(const [i,id] of owners.entries()) {
    if(i===0) continue
    const [, , , [a,b]]=city.roads.find(row=>row[0]===id)
    const length=Math.hypot(b[0]-a[0],b[1]-a[1])
    const dx=(b[0]-a[0])/length,dz=(b[1]-a[1])/length
    const points=vertices(fixtureMeshes[i]).map(p=>project(p,dx,dz))
    envelopes.push([new Box3().setFromPoints(points),dx,dz])
  }
  for(const [box,dx,dz] of envelopes) {
    box.min.y=-1
    box.max.y=1
    for(const mesh of [roadMesh,buildings]) {
      const pos=mesh.geometry.attributes.position
      const triangle=new Triangle()
      for(let i=0;i<pos.count;i+=3) {
        project(triangle.a.fromBufferAttribute(pos,i),dx,dz)
        project(triangle.b.fromBufferAttribute(pos,i+1),dx,dz)
        project(triangle.c.fromBufferAttribute(pos,i+2),dx,dz)
        assert.ok(!box.intersectsTriangle(triangle),`Footprint collision near ${triangle.a.toArray()}`)
      }
    }
  }
})

function project(p,dx,dz) {
  const {x,z}=p
  return p.set(x*dx+z*dz,0,-x*dz+z*dx)
}
