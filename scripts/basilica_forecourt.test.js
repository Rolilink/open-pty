// Original checks, CC0 1.0.
// Geographic inputs © OpenStreetMap contributors, ODbL 1.0,
// Geofabrik Panama 2026-12-26, pinned in SOURCES.md.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {basilicaForecourt,basilicaForecourtOwner} from '../src/basilica_forecourt.js'
import {calidoniaFurniture} from '../src/calidonia.js'
import {tileMeshes} from '../src/geometry.js'
import {makeTerrain} from '../src/relief.js'

const read=file=>JSON.parse(readFileSync(new URL('../'+file,import.meta.url)))
const bytes=file=>new Uint8Array(readFileSync(new URL('../'+file,import.meta.url))).buffer
const {ways,street_nodes:nodes}=read('models/skyline/basilica-audit.json')
const round=p=>p.map(v=>+v.toFixed(4))
const tile=read('public/city/-1_-1.json')
const owner=tile.roads.filter(([id])=>id===28878183)
const ground=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'))
const gate=[-1962.746,-81.6899], entrance=[-1966.1,-83.3821]
const end=[-1955.9061,-93.7233]
const length=Math.hypot(end[0]-gate[0],end[1]-gate[1])
const dx=(end[0]-gate[0])/length, dz=(end[1]-gate[1])/length
const station=([x,z])=>(x-gate[0])*dx+(z-gate[1])*dz
const depth=([x,z])=>(x-gate[0])*dz-(z-gate[1])*dx
const plan=([x,,z])=>[x,z]

function capture(draw) {
  const faces=[]
  let color
  draw({
    tint(value){color=value},
    triangle(...points){faces.push({color,points})},
    quad(a,b,c,d){this.triangle(a,b,c);this.triangle(a,c,d)}
  })
  return faces
}
const faces=capture(batch=>basilicaForecourt(batch,ground))
const tops=faces.filter(({color})=>color===0xaaa295)
const fixtures=faces.filter(({color})=>color!==0xaaa295 && color!==0x7f786d)

test('Calle Basilica emits the forecourt once through the tile road pipeline',()=>{
  assert.equal(basilicaForecourtOwner,28878183)
  assert.equal(owner.length,1)
  assert.deepEqual(capture(batch=>calidoniaFurniture(batch,28878183,owner[0][3],ground)),faces)
  assert.deepEqual(capture(batch=>calidoniaFurniture(batch,619834155,[],ground)),[])
  const meshes=tileMeshes({roads:owner,buildings:[]},new Set(),ground)
  const positions=Float32Array.from(faces.flatMap(({points})=>points.flat()))
  assert.deepEqual(meshes[0].geometry.attributes.position.array.slice(0,positions.length),positions)
})

test('four broad descending treads meet local grade and stop outside the entrance',()=>{
  assert.ok(Math.abs(ground(...entrance)-20.02)<.015)
  assert.equal(tops.length,8)
  let previous
  for(let i=0;i<tops.length;i+=2) {
    const [a,b,c]=tops[i].points
    assert.ok(Math.abs(station(plan(a))-station(plan(b))+3.36)<1e-8)
    assert.ok(depth(plan(c))-depth(plan(a))>.80)
    if(previous) {
      assert.ok(Math.abs(depth(plan(a))-depth(plan(previous)))<1e-8)
      const drop=previous[1]-(b[1])
      assert.ok(drop>.035 && drop<.075)
    }
    previous=c
  }
  const finish=tops.at(-2).points[2]
  assert.ok(depth(entrance)-depth(plan(finish))>.23)
  for(const {points} of tops) for(const [x,y,z] of points) {
    assert.ok(y-ground(x,z)>.009 && y-ground(x,z)<.12)
  }
})

test('the gate has an unobstructed opening and all meshes fit the triangle budget',()=>{
  const entryCenter=station(entrance)
  for(const {points} of fixtures) {
    const stations=points.map(p=>station(plan(p))-entryCenter*depth(plan(p))/depth(entrance))
    assert.ok(Math.max(...stations)<=-1.98 || Math.min(...stations)>=1.98)
  }
  assert.ok(faces.length>0 && faces.length<=7000)
  for(const {points:[a,b,c]} of faces) {
    assert.ok([a,b,c].flat().every(Number.isFinite))
    const [x,y,z]=b.map((n,i)=>n-a[i]), [u,v,w]=c.map((n,i)=>n-a[i])
    assert.ok(Math.hypot(y*w-z*v,z*u-x*w,x*v-y*u)>1e-8)
  }
})

function distance([x,z],[a,b],[c,d]) {
  const u=c-a, v=d-b
  const f=Math.max(0,Math.min(1,((x-a)*u+(z-b)*v)/(u*u+v*v)))
  return Math.hypot(x-a-f*u,z-b-f*v)
}
function inside([x,z],ring) {
  let hit=false
  for(let i=1;i<ring.length;i++) {
    const [a,b]=ring[i-1], [c,d]=ring[i]
    if((b>z)!==(d>z) && x<(c-a)*(z-b)/(d-b)+a) hit=!hit
  }
  return hit
}
function samples([a,b,c]) {
  // Include edges and interior on projecting faces, including the long rails.
  const points=[]
  for(let i=0;i<=4;i++) for(let j=0;j<=4-i;j++) {
    points.push(plan(a.map((v,k)=>v+((b[k]-v)*i+(c[k]-v)*j)/4)))
  }
  return points
}

test('all geometry clears the rendered lanes and assumed verge',()=>{
  for(const id of [28878183,619834155]) {
    const [,width,,axis]=tile.roads.find(([road])=>id===road)
    for(const {points} of faces) for(const p of samples(points)) {
      assert.ok(axis.slice(1).every((b,i)=>distance(p,axis[i],b)>width/2+2))
    }
  }
})

test('geometry clears the mapped buildings and stays inside the local fence area',()=>{
  assert.deepEqual(round(nodes.n13663758891.xz_m),gate)
  assert.deepEqual(round(nodes.n13663758892.xz_m),entrance)
  assert.deepEqual(ways.w1490874662.nodes.map(n=>+n.slice(1)),[13663758888,13663758889,13663758891,13663758890,13663758874])
  const frontage=ways.w1490874662.vertices_xz_m
  const shell=ways.w255532408.vertices_xz_m, neighbor=ways.w387026452.vertices_xz_m
  assert.ok(ways.w255532408.nodes.includes('n13663758892'))
  const road=ways.w619834155.vertices_xz_m
  for(const {points} of faces) for(const p of samples(points)) {
    assert.ok(!inside(p,shell) && !inside(p,neighbor),String(p))
    assert.ok(station(p)>station(frontage[0]) && station(p)<station(frontage.at(-1))+.20)
    assert.ok(depth(p)>-.22 && depth(p)<depth(entrance),String(p))
    assert.ok(road.slice(1).every((b,i)=>distance(p,road[i],b)>7))
    assert.ok(Math.hypot(p[0]-nodes.n3049758951.xz_m[0],p[1]-nodes.n3049758951.xz_m[1])>18)
  }
})
