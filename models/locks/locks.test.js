import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import * as T from 'three'
import { build } from './index.js'

const models = build(T)
const [visitor, locks] = models
const up = new T.Vector3(0,1,0)
const geometry = record => record.object.children[0].geometry
const offset = (r,lon,lat) => new T.Vector3((lon-r.lon)*109967,0,(r.lat-lat)*110601)
const close = (x,y,delta=.001) => assert.ok(Math.abs(x-y)<delta, x+' vs '+y)

// Inverse of the renderer's geographic placement. Compare the actual mesh
// in the survey grid, independently of how any model is recentered.
function grid(r, angle) {
  const p = geometry(r).attributes.position
  const origin = offset(r,-79.59165,8.9968)
  return Array.from({length:p.count},(_,i)=>new T.Vector3().fromBufferAttribute(p,i)
    .sub(origin).applyAxisAngle(up,-angle*Math.PI/180))
}

test('two independent pickable records with only the corresponding footprint suppressed',()=>{
  const second = build(T)
  assert.equal(models.length,2)
  assert.deepEqual(models.map(m=>m.replaces),[['w388289618'],['w516775942']])
  models.forEach((r,i)=>{
    assert.equal(r.heightBasis,'Model estimate')
    assert.ok(r.sources.includes('https://www.openstreetmap.org/way/'+r.replaces[0].slice(1)))
    assert.ok(r.sources.every(url=>new URL(url).protocol==='https:'))
    assert.equal(new Set(r.sources).size,r.sources.length)
    assert.equal(r.object.name,r.name)
    assert.ok(r.object.isGroup && r.object.position.length()===0)
    assert.equal(r.object.children.length,1)
    assert.notEqual(geometry(r),geometry(second[i]))
    assert.notEqual(r.sources,second[i].sources)
    const bounds = new T.Box3().setFromObject(r.object)
    const center = bounds.getCenter(new T.Vector3())
    close(center.x,0)
    close(center.z,0)
    close(bounds.min.y,0)
    close(bounds.max.y,r.heightM)
    assert.ok(r.heightM>25 && r.heightM<36)
  })
})

for (const r of models) test(r.name+' has finite indexed faces and consistent normals',()=>{
  const mesh = r.object.children[0]
  const {index,attributes:{position,normal,color}} = mesh.geometry
  assert.ok(mesh.isMesh && mesh.material.vertexColors && mesh.castShadow && mesh.receiveShadow)
  assert.ok(index.count%3===0 && index.count>0 && index.count<30000)
  assert.ok(index.array instanceof Uint16Array)
  for (const a of [position,normal,color]) {
    assert.equal(a.count,position.count)
    assert.ok(a.array.every(Number.isFinite))
  }
  assert.ok(color.array.every(c=>c>=0 && c<=1))
  const tri = new T.Triangle(), n = new T.Vector3(), v = n.clone()
  for(let j=0;j<index.count;j+=3) {
    const ids = [index.getX(j),index.getX(j+1),index.getX(j+2)]
    assert.ok(ids.every(i=>i<position.count))
    tri.setFromAttributeAndIndices(position,...ids)
    assert.ok(tri.getArea()>1e-6,'degenerate triangle '+j/3)
    tri.getNormal(n)
    for (const i of ids) assert.ok(v.fromBufferAttribute(normal,i).dot(n)>.999)
  }
})

test('visitor wing corners and approach follow the OSM plan after placement',()=>{
  const p = geometry(visitor).attributes.position
  // Survey corners of w388289618 and center of the road ends of both flights.
  for (const [lon,lat,tolerance] of [
    [-79.5910712,8.9968788,.35],[-79.5913359,8.9971375,.35],
    [-79.5911036,8.9973695,.35],[-79.5908052,8.9971444,.35],
    [-79.5909297,8.9973256,2],[-79.5908486,8.9972463,2],
    [-79.5905995,8.9975683,1],[-79.5906472,8.9976166,1.5]
  ]) {
    const {x,z} = offset(visitor,lon,lat)
    let d = Infinity
    for(let i=0;i<p.count;i++) d=Math.min(d,Math.hypot(x-p.getX(i),z-p.getZ(i)))
    assert.ok(d<tolerance,'plan mismatch at '+lon+' by '+d+' m')
  }
  const local = grid(visitor,45.3)
  const slabs = local.filter(v=>Math.abs(v.x-50.9)<.01 && Math.abs(v.z-39.15)<.01)
  assert.equal(new Set(slabs.map(v=>v.y.toFixed(2))).size,8,'four open viewing slabs')
})

test('all twelve gate peaks line up with OSM, point lakeward and meet at lane center',()=>{
  const points = grid(locks,44.2)
  // Way IDs and apex coordinates from the Panama PBF, lake to Pacific.
  const pairs = [
    [[69545345,-79.5940912,8.9988058],[69545329,-79.5937406,8.999118]],
    [[854668044,-79.5939024,8.9986255],[854668042,-79.5935623,8.9989405]],
    [[69546001,-79.5919603,8.9966198],[69546000,-79.5916283,8.9969474]],
    [[206283729,-79.5918036,8.9964518],[69963271,-79.5914679,8.9967753]],
    [[206283727,-79.5897272,8.9943237],[206283728,-79.5893837,8.9946531]],
    [[69545326,-79.589221,8.9938138],[69545427,-79.5888816,8.9941653]]
  ]
  const positions = geometry(locks).attributes.position
  const color = geometry(locks).attributes.color
  const leaves = []
  for(let i=0;i<points.length;i++) {
    if(new T.Color().fromBufferAttribute(color,i).getHex()!==0xc6bbaa) continue
    const ends = points.slice(i,i+4)
    const apex = ends.filter(v=>Math.abs(v.x+38.264)<.01 || Math.abs(v.x-12.024)<.01)
    assert.equal(apex.length,2)
    const hinge = ends.filter(v=>!apex.includes(v))
    assert.ok(hinge[0].z>apex[0].z+8)
    close(Math.hypot(hinge[0].x-apex[0].x,hinge[0].z-apex[0].z),19.5072)
    const peak = new T.Vector3()
    for(const v of apex) peak.add(new T.Vector3().fromBufferAttribute(positions,points.indexOf(v)))
    peak.multiplyScalar(.5).setY(0)
    leaves.push(peak)
    i+=3
  }
  assert.equal(leaves.length,24)
  for (const [id,lon,lat] of pairs.flat()) {
    assert.ok(locks.sources.includes('https://www.openstreetmap.org/way/'+id))
    const meet = leaves.filter(v=>v.distanceTo(offset(locks,lon,lat))<3.6)
    assert.equal(meet.length,2,'gate '+id)
    close(meet[0].distanceTo(meet[1]),0)
  }
})

const relief = new URL('../../public/relief/heights.bin',import.meta.url)
test('each pool spans 110 ft, has a level surface and clears local relief',async()=>{
  const p = grid(locks,44.2), color = geometry(locks).attributes.color
  let terrain
  if (existsSync(relief)) {
    const {makeTerrain} = await import('../../src/relief.js')
    terrain = makeTerrain(JSON.parse(readFileSync(new URL('grid.json',relief))),readFileSync(relief).buffer)
  }
  const elevation = r => terrain((r.lon+79.52)*109967,(8.97-r.lat)*110601)
  if(terrain) close(elevation(visitor)+11.4,elevation(locks)+13.63,.15)
  const water = new Set([0x437d80,0x548d8d,0x416f73,0x436f70,0x416c69,0x54827b,0x457e84])
  const pools = []
  for(let i=0;i<p.length;i++) {
    if(!water.has(new T.Color().fromBufferAttribute(color,i).getHex())) continue
    const ring=p.slice(i,i+8), xs=ring.map(v=>v.x)
    close(Math.max(...xs)-Math.min(...xs),33.528)
    assert.ok(ring.every(v=>v.y===ring[0].y))
    pools.push(ring)
    i+=7
  }
  assert.equal(pools.length,10)
  for (const start of [0,5]) {
    for (const k of [1,3]) assert.ok(pools[start+k][0].z-pools[start+k][3].z>=304.8)
    assert.ok(pools[start+1][0].y>pools[start+3][0].y)
  }
  if (!terrain) return
  const cx=(-79.59165+79.52)*109967, cz=(8.97-8.9968)*110601
  const point=new T.Vector3(), h=elevation(locks)
  for (const ring of pools) for (const i of [0,4]) {
    const [a,b,c,d]=ring.slice(i,i+4)
    for(let j=0;j<=9;j++) {
      const near=a.clone().lerp(b,j/9), far=d.clone().lerp(c,j/9)
      for(let k=0;k<=170;k++) {
        point.lerpVectors(near,far,k/170).applyAxisAngle(up,44.2*Math.PI/180)
        assert.ok(h+point.y>terrain(cx+point.x,cz+point.z)+.25,'terrain breaks water surface')
      }
    }
  }
})

// Use the normal front-face picking path from the app. Looking from the
// water should hit the gate, and looking through the galleries their back wall.
test('ray picks distinguish the open gallery, lock gates, chamber water and rails',()=>{
  function pick(record,yaw,x,y,z,dx,dy,dz) {
    const turn = v=>v.applyAxisAngle(up,yaw*Math.PI/180)
    const origin = turn(new T.Vector3(x,y,z)).add(offset(record,-79.59165,8.9968))
    const ray = new T.Raycaster(origin,turn(new T.Vector3(dx,dy,dz)))
    const hit = ray.intersectObject(record.object)[0]
    assert.ok(hit,'missing exterior at '+[x,y,z])
    return hit.distance
  }
  for (let level=0;level<4;level++) {
    close(pick(visitor,45.3,40,14+4.65*level,16,1,0,0),24.06)
    close(pick(visitor,45.3,40,11.8+4.65*level,16,1,0,0),10.9)
  }
  for (const x of [-38.264,12.024]) {
    for (const s of [-1,1]) {
      close(pick(locks,44.2,x,12,-82,s,0,0),16.764,.04)
      // Check both the raised ribs and the plain gate faces.
      for (const y of [12,12.5]) {
        const lake = pick(locks,44.2,x+s*6,y,-152,0,0,-1)
        const sea = pick(locks,44.2,x+s*6,y,-152,0,0,1)
        assert.ok(lake+sea>=304.8 && lake+sea<305,'clear span '+(lake+sea))
      }
      const gate = pick(locks,44.2,x+s*6,10,46,0,0,-1)
      assert.ok(gate>25 && gate<27)
    }
    const high = pick(locks,44.2,x,25,-82,0,-1,0)
    const low = pick(locks,44.2,x,25,182,0,-1,0)
    assert.ok(high+4<low)
  }
  close(pick(locks,44.2,30.838,20,-82,0,-1,0),20-13.751)
})

const tiles = ['-4_-2','-5_-2'].map(name=>new URL('../../public/city/'+name+'.json',import.meta.url))
test('anchors sit inside their city footprints and nearby structures clear both decks',
  {skip:!tiles.every(file=>existsSync(file))},()=>{
    const ways = new Map(tiles.flatMap(file=>JSON.parse(readFileSync(file)).buildings)
      .map(([id,,,rings])=>[id,rings[0].map(([x,z])=>new T.Vector2(x,z))]))
    for(const r of models) {
      const ring = ways.get(r.replaces[0])
      const point = new T.Vector3((r.lon+79.52)*109967,(8.97-r.lat)*110601,0)
      const vertices = ring.map(v=>new T.Vector3(v.x,v.y,0))
      assert.ok(T.ShapeUtils.triangulateShape(ring,[]).some(([a,b,c])=>
        new T.Triangle(vertices[a],vertices[b],vertices[c]).containsPoint(point)))
    }
    // Closest eastern service buildings, including the two formerly clipped
    // by a wider deck. The only outboard extension is at the visitor apron.
    const deck = grid(locks,44.2)
    const limit = Math.max(...deck.filter(p=>p.z < -5 || p.z > 42).map(p=>p.x))
    for (const id of [1113415338,1113415339,1113415340,1113432894,854961438,854961439,516775938]) {
      for(const p of ways.get('w'+id)) {
        const v = new T.Vector3(p.x+.07165*109967,0,p.y+.0268*110601)
        assert.ok(v.applyAxisAngle(up,-44.2*Math.PI/180).x>limit,'overlap with '+id)
      }
    }
  })
