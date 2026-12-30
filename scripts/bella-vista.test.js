import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {nativePads} from '../src/metro.js'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'

const read=path=>JSON.parse(readFileSync(path))
const tile=read('public/city/-1_-1.json')
const plan=read('models/skyline/urraca.plan.json').features
const sites=nativeSites()
const park=sites.find(m=>m.id==='urraca')
const pair=sites.find(m=>m.id==='miramar')
const bytes=path=>{
  const b=readFileSync(path)
  return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
}
const base=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
// No other graded corridor crosses this block. Use the viewer's foundation blend.
const ground=cutTerrain(base,[])
const blocked=new Set(sites.flatMap(s=>s.suppressedRoads))
const replaced=new Set([...coveredOutlines,...sites.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const roadIds=new Set([1227045733,1329449551])
const lanes=tile.roads.filter(([id])=>roadIds.has(id))
const [roads]=tileMeshes({roads:lanes,buildings:[]},replaced,ground,blocked)
for(const m of [park,pair]) {
  m.object=await loadSite(m,bytes(m.url))
  m.object.position.set(m.x,m.groundM,m.z)
  m.object.updateMatrixWorld(true)
  m.object.traverse(obj=>{if(obj.isMesh)obj.material.side=T.DoubleSide})
}
const ray=(x,y,z,d=-1)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,d,0))
function sample(line,probe,step=1) {
  for(let i=1;i<line.length;i++) {
    const [x,z]=line[i-1],[u,v]=line[i]
    const n=Math.ceil(Math.hypot(u-x,v-z)/step)
    for(let j=0;j<n;j++) probe(x+(u-x)*j/n,z+(v-z)*j/n)
  }
  probe(...line.at(-1))
}

test('Miramar retains both shafts, its podium and its separate neighbour',()=>{
  const [,blocks]=tileMeshes(tile,replaced,ground,blocked)
  const drawn=new Set(blocks.userData.records.map(m=>m.ref))
  assert.ok(drawn.has('w1258625494'))
  for(const ref of [...pair.replaces,...pair.coveredParts,...park.replaces])assert.ok(!drawn.has(ref),ref)
  const parts=read('models/parts.json').sites.w1568902542
  assert.deepEqual(new Set(parts.map(r=>r[0])),new Set(pair.coveredParts))
  for(const [x,z] of [[-757.02,-535],[-712.2,-559.82]]){
    const roof=ray(x,200,z).intersectObject(pair.object)[0]
    assert.ok(roof.point.y>pair.groundM+160)
  }
  const podium=ray(-735,200,-547).intersectObject(pair.object)[0]
  assert.ok(Math.abs(podium.point.y-pair.groundM-28.8)<1.5,podium.point.y)
  const ring=tile.buildings.find(r=>r[0]===pair.replaces[0])[3][0]
  sample([...ring,ring[0]],(x,z)=>assert.ok(Math.abs(ground(x,z)-5.25)<.001))
})

test('the footprint blend leaves the park and four coarse terrain edges unchanged',()=>{
  const outline=[[-850,-650],[-650,-650],[-650,-450],[-850,-450],[-850,-650]]
  const same=(x,z)=>assert.ok(Math.abs(ground(x,z)-base(x,z))<.001,[x,z])
  sample(outline,same)
  for(const [k,{p}] of Object.entries(plan)) k.startsWith('w')?sample(p,same):same(...p)
  const grades=plan.w73319743.p.map(p=>ground(...p))
  assert.ok(Math.max(...grades)-Math.min(...grades)>3)
})

test('mapped ramp ends join grade, and the walkway is continuous between them',()=>{
  const a=plan.w300746728.p.toReversed(), b=plan.w300746738.p, c=plan.w300746729.p.toReversed()
  assert.deepEqual(a.at(-1),b[0])
  assert.deepEqual(c[0],b[1])
  for(const p of [a[0],c.at(-1)]) {
    const hit=ray(p[0],14,p[1]).intersectObject(park.object)[0]
    assert.ok(hit && Math.abs(hit.point.y-ground(...p)-.37)<.01,JSON.stringify(p))
  }
  let prev
  sample([...a,...c],(x,z)=>{
    const hit=ray(x,14,z).intersectObject(park.object)[0]
    assert.ok(hit,'missing deck at '+[x,z])
    if(prev){
      const length=Math.hypot(prev.x-x,prev.z-z)
      assert.ok(Math.abs(hit.point.y-prev.y)<.09*length+.002,'step at '+[x,z])
    }
    prev=hit.point
  },.75)
  for(const id of park.suppressedRoads) {
    const row=tile.roads.find(r=>r[0]===id)
    assert.equal(row?.[1],2)
    assert.ok(plan['w'+id])
  }
  // The inland toe still meets a base path. The other path is now part
  // of the courts. Require its replacement and its landing at every LOD.
  assert.ok(!blocked.has(1229740827))
  assert.deepEqual(sites.filter(s=>s.suppressedRoads.includes(572265988)).map(s=>s.id),
    ['cintacanchas'])
})

test('both three-lane carriageways have clear passage under the Urracá deck',()=>{
  assert.equal(lanes.length,2)
  let count=0
  for(const [id,width,,line] of lanes) {
    assert.ok(!blocked.has(id))
    const [x,z]=plan.w300746738.p[0]
    let hits=0
    for(let i=1;i<line.length;i++) {
      const [a,b]=line[i-1],[u,v]=line[i],d=Math.hypot(u-a,v-b)
      sample([line[i-1],line[i]],(px,pz)=>{
        if(Math.hypot(px-x,pz-z)>65)return
        for(let j=-width/2+.15;j<width/2;j+=.5){
          const xx=px-j*(v-b)/d,zz=pz+j*(u-a)/d
          const road=ray(xx,15,zz).intersectObject(roads)[0]
          assert.ok(road && road.point.y>ground(xx,zz)+.23,'lost pavement '+[xx,zz])
          const hit=ray(xx,road.point.y,zz,1).intersectObject(park.object)[0]
          if(hit){
            assert.ok(hit.distance>5,'low deck or pier '+[id,xx,zz,hit.distance])
            hits++
          }
        }
      },.65)
    }
    assert.ok(hits>55,'no span over '+id)
    count+=hits
  }
  assert.ok(count>130)
})

// Sideways probes also catch a pier whose roof clears an upward probe
// from inside its shaft. Use the actual exported mesh for each check.
function clear(a,b,width,levels) {
  const [x,z]=a,dx=b[0]-x,dz=b[1]-z,d=Math.hypot(dx,dz)
  for(const y of levels)for(let i=-width;i<=width+.001;i+=.2){
    const u=x-i*dz/d,v=z+i*dx/d
    const from=new T.Vector3(u,ground(u,v)+y,v)
    const dir=new T.Vector3(dx,ground(u+dx,v+dz)-ground(u,v),dz)
    const probe=new T.Raycaster(from,dir.clone().normalize(),.001,dir.length())
    const hit=probe.intersectObject(park.object)[0]
    assert.ok(!hit,'obstruction at '+hit?.point.toArray())
  }
}

test('a clear turn at the open ramp toe and two distinct dog run gates',()=>{
  const toe=plan.w300746728.p.at(-1)
  const junction=[-875.623,-510.401]
  clear([-881,-505.9],[-877.35,-507.2],.8,[.55,1.42])
  clear([-877.35,-507.2],junction,.8,[.55,1.42])
  clear(junction,toe,.8,[.55,1.42])
  clear(toe,plan.w300746728.p.at(-2),.8,[.83,1.42])
  for(const id of [585771596,585771601]) {
    const [[x,z],[u,v]]=plan['w'+id].p
    clear([x,z],[u+(u-x)*.08,v+(v-z)*.08],.8,[.56,1.17])
  }
  clear([-824.807,-593.441],[-820.8,-592],.8,[.67,1.6])
  clear([-820.8,-592],[-819.089,-588.043],.8,[.67,1.6])
})

test('no bridge column can stand inside either carriageway',()=>{
  for(const [,width,,line] of lanes){
    const mid=plan.w300746738.p
    for(let i=1;i<line.length;i++){
      const [x,z]=line[i-1],[u,v]=line[i],d=Math.hypot(u-x,v-z)
      if(!mid.some(([a,b])=>Math.hypot(x-a,z-b)<65||Math.hypot(u-a,v-b)<65))continue
      // Interpolate short horizontal probes at wheel and windscreen levels.
      const n=Math.ceil(d/12)
      const at=k=>[x+(u-x)*k/n,z+(v-z)*k/n]
      for(let k=0;k<n;k++)clear(at(k),at(k+1),width/2,[.82,2.1])
    }
  }
})
