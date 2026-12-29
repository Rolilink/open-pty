import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import {at,close,within,shapeStats,plotHeights} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{const b=readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const plan=read('models/skyline/calle32.plan.json').sites
const city=read('public/city/-1_0.json')
const all=nativeSites()
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const far=read('models/far.json'), block={}
for(const id of Object.keys(plan)) {
  const m=all.find(s=>s.id===id)
  const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),await loadSite(m,bytes(m.url))]
  for(const o of levels){o.position.set(m.x,m.groundM,m.z);o.updateMatrixWorld(true)}
  block[id]={...m,levels}
}

const walkPlan=read('models/skyline/paseo32.plan.json')
const walkway=all.find(m=>m.id==='paseo32')
const walkLevels=[silhouette(far.paseo32),silhouette(read('public/paseo32-mid.json')),await loadSite(walkway,bytes(walkway.url))]
for(const o of walkLevels){o.position.set(walkway.x,walkway.groundM,walkway.z);o.updateMatrixWorld(true)}

const pairs=['w1093272141','w1093272142']
const sourceFor=id=>read('models/skyline/'+id+'.sources.json')
const road=ref=>city.roads.find(([id])=>id===Number(ref.slice(1)))
const street='w28878221',drive='w1583834304',rear='w1583834305'
const traffic=new Set(all.flatMap(s=>s.suppressedRoads))
const pavement=walkPlan.features

function frame([[x,z],[u,v]]) {
  const d=Math.hypot(u-x,v-z),dx=(u-x)/d,dz=(v-z)/d
  return {
    offset:(a,b)=>(b-z)*dx-(a-x)*dz,
    station:(a,b)=>(a-x)*dx+(b-z)*dz,
    point:(s,w)=>[x+s*dx-w*dz,z+s*dz+w*dx],length:d
  }
}

function vertices(obj,check) {
  const p=new T.Vector3()
  obj.traverse(child=>{
    if(!child.isMesh)return
    const pos=child.geometry.attributes.position
    for(let j=0;j<pos.count;j++)check(p.fromBufferAttribute(pos,j).applyMatrix4(child.matrixWorld))
  })
}

test('three mapped parents are replaced once, with one stepped block and two distinct lower roofs',()=>{
  const [,mesh]=tileMeshes(city,replaced,ground,traffic)
  const drawn=new Set(mesh.userData.records.map(r=>r.ref))
  assert.deepEqual(block.balboa32.replaces,['w1093272143'])
  assert.deepEqual(block.casas32.replaces,pairs)
  for(const [id,m] of Object.entries(block)){
    const s=plan[id]
    assert.deepEqual([m.x,m.z],s.origin)
    assert.deepEqual(m.replaces,Object.keys(s.footprints))
    assert.deepEqual(m.coveredParts??[],[])
    assert.deepEqual(m.suppressedRoads,[])
    assert.equal(m.heightBasis,'Model estimate')
    assert.equal(m.pad,undefined)
    for(const [ref,f] of Object.entries(s.footprints)){
      assert.deepEqual(all.filter(site=>site.replaces.includes(ref)).map(site=>site.id),[id])
      assert.equal(drawn.has(ref),false)
      const mapped=city.buildings.filter(row=>row[0]===ref)
      assert.equal(mapped.length,1)
      close(mapped[0][1],Number(f.t['building:levels'])*3.2,.0001)
      const [lo,hi]=plotHeights(f.p,ground)
      assert.ok(lo>=m.groundM-.0001 && lo-m.groundM<=.002 && hi-m.groundM<m.foundationDepthM)
      assert.deepEqual(f.p,pavement[ref].p)
      assert.equal(f.v,pavement[ref].v)
      const url='https://www.openstreetmap.org/way/'+ref.slice(1)+'/history/'+f.v
      assert.equal(sourceFor(id).find(r=>r.url===url)?.date,f.date)
      assert.ok(m.sources.includes(url))
    }
  }
  const [a,b]=pairs.map(k=>plan.casas32.footprints[k].p)
  assert.deepEqual(a.slice(0,2),b.slice(1,3).reverse())
})

test('each distance preserves the parcel, roof height and the lower side of the shared wall',()=>{
  for(const [id,m] of Object.entries(block)){
    const lots=Object.values(plan[id].footprints)
    let last=0
    for(const [i,o] of m.levels.entries()){
      const n=shapeStats(o,null,id,i)
      assert.ok(n>last && n<[2500,4700,9900][i])
      last=n
      const box=new T.Box3().setFromObject(o,true)
      close(box.min.y,m.groundM)
      close(box.max.y,m.groundM+m.heightM)
      const maxima=lots.map(()=>-Infinity)
      vertices(o,p=>{
        const idx=lots.findIndex(f=>within(p.x,p.z,f.p,i===2?.00001:.00708))
        assert.ok(idx>=0,[id,i,p.x,p.z])
        maxima[idx]=Math.max(maxima[idx],p.y)
      })
      for(const [k,f] of lots.entries()){
        const top=m.groundM+Number(f.t['building:levels'])*3.2
        close(maxima[k],top)
        const corners=f.p.slice(0,-1)
        const mean=j=>corners.reduce((sum,p)=>sum+p[j]/corners.length,0)
        // Roof decks sit a little below the uppermost parapet.
        const h=at(o,mean(0),mean(1))
        assert.ok(h>=top-.75 && h<=top+.01)
      }
    }
  }
})

test('the exported service strip keeps its axis, clears Balboa 32 and meets the unmodified rear drive',()=>{
  const front=road(drive),back=road(rear),axis=frame(front[3])
  assert.deepEqual(front[3].at(-1),back[3][0])
  assert.equal(front[1],4)
  for(const id of [drive,rear,street])assert.ok(!traffic.has(road(id)[0]))
  for(const [x,z] of pavement[drive].p)assert.ok(Math.abs(axis.offset(x,z))<.05)
  assert.ok(pavement[drive].nodes.includes(14410960486))
  for(const [r,w] of [[front,2.8],[back,4]]){
    const line=frame(r[3])
    const [mesh]=tileMeshes({roads:[r],green:[],land:[],buildings:[],water:[]},replaced,ground,traffic)
    const offsets=[]
    vertices(mesh,({x,y,z})=>{
      offsets.push(line.offset(x,z))
      close(y,ground(x,z)+.38,.001)
    })
    close(Math.min(...offsets),-w/2,.001)
    close(Math.max(...offsets),w/2,.001)
    for(let s=.1;s<line.length;s+=.25){
      const xy=line.point(s,0)
      close(at(mesh,...xy),ground(...xy)+.38,.001)
    }
  }
  // The entire strip and the building are separated along the normal.
  // This catches an intersecting edge even if no vertex lies inside.
  for(const obj of block.balboa32.levels)vertices(obj,p=>assert.ok(axis.offset(p.x,p.z)>1.51))
  for(const obj of walkLevels)vertices(obj,p=>assert.ok(axis.offset(p.x,p.z)>2.30))
  // The rear strip runs alongside Balboa 32, then ends before the pair.
  const rearAxis=frame(back[3])
  for(const o of block.balboa32.levels)vertices(o,p=>assert.ok(rearAxis.offset(p.x,p.z)>4.65))
  for(const o of block.casas32.levels)vertices(o,p=>assert.ok(rearAxis.station(p.x,p.z)>rearAxis.length+3.2))
})

test('all three thresholds match the walk across the opening at every detail level',()=>{
  assert.equal(walkPlan.doors.length,3)
  for(const [id,s] of Object.entries(plan))for(const door of s.doors){
    assert.deepEqual(walkPlan.doors.find(d=>d.way===door.way),{...door,groundM:block[id].groundM})
    assert.equal(door.estimate,true)
    const [a,b]=door.indices.map(j=>s.footprints[door.way].p[j])
    const line=frame([a,b])
    const [cx,cz]=line.point(line.length/2,0)
    close(cx,door.centreXZ[0],.0001)
    close(cz,door.centreXZ[1],.0001)
    for(const [i,obj] of walkLevels.entries()){
      for(let k=-4;k<=4;k++){
        const t=line.length/2+k*door.openingM/10
        const outside=at(obj,...line.point(t,-.035))
        const inside=at(block[id].levels[i],...line.point(t,.035),door.sillM+2.15)
        close(inside,door.sillM,.012)
        close(outside,inside,.018)
      }
    }
  }
})

test('the estimated footway keeps a 1.8 m clear path and does not cover the road shoulder',()=>{
  assert.deepEqual(walkway.suppressedRoads,[])
  assert.deepEqual(walkway.replaces,[])
  assert.ok(walkway.terrainFollowing)
  const axis=frame(pavement[street].p)
  const tile=frame(road(street)[3].slice(-2))
  assert.equal(road(street)[1],7)
  for(const o of walkLevels){
    let edge=Infinity
    vertices(o,p=>{
      assert.ok(tile.offset(p.x,p.z)>4.38)
      edge=Math.min(edge,axis.offset(p.x,p.z))
    })
    close(edge,4.4,.0071)
    // Include the narrow kerb row, 5 cm behind its outer face.
    for(const w of [4.45,5.73,6.63,7.53]){
      let prev
      for(let t=32.1;t<71.7;t+=.25){
        const xy=axis.point(t,w),y=at(o,...xy)
        const lift=y-ground(...xy)
        assert.ok(lift>-.01 && lift<.51,[t,w,lift])
        if(w===4.45 && t>=40 && t<=62)close(lift,.446,.008)
        if(prev!=null)assert.ok(Math.abs(y-prev)<.028,[t,w,y,prev])
        prev=y
      }
    }
  }
})

test('the fitted paving reaches the wall between doorways, including the Balboa 32 step',()=>{
  const axis=frame(pavement[street].p)
  const {stationRangeM:[,end],wallFronts}=walkPlan.design
  for(const [ref,indices] of Object.entries(wallFronts)){
    const chain=indices.map(i=>pavement[ref].p[i])
    for(let i=1;i<chain.length;i++){
      const edge=frame(chain.slice(i-1,i+1))
      const n=Math.ceil(edge.length/.28)
      for(let j=0;j<n;j++){
        // Probe just off the wall, then on both sides of the join
        // with the long walk. Stop at the driveway setback.
        const xy=edge.point(edge.length*(j+.5)/n,-.034)
        const s=axis.station(...xy)
        if(s>end-.018)continue
        const w=axis.offset(...xy)
        for(const o of walkLevels){
          const y=at(o,...axis.point(s,7.53))
          close(at(o,...axis.point(s,7.62)),y,.025)
          close(at(o,...axis.point(s,(7.58+w)/2)),y,.025)
          close(at(o,...xy),y,.025)
        }
      }
    }
  }
})

test('street context, building identification and uncertain neighbouring views remain separate',()=>{
  const records=sourceFor('paseo32')
  const pics=records.filter(r=>r.captureUrl)
  assert.deepEqual(pics.map(p=>new URL(p.captureUrl).searchParams.get('pKey')),
    ['1133897431414147','1484397109574722'])
  for(const r of pics){
    assert.equal(r.creator,'edward')
    assert.equal(r.license,'CC-BY-SA-4.0')
    assert.match(r.modifications,/context only/)
  }
  for(const id of Object.keys(block))assert.ok(sourceFor(id).every(r=>r.license==='ODbL-1.0'))
  for(const id of ['atalaya','element']){
    const r=sourceFor(id).find(s=>s.creator==='Ayaita')
    assert.equal(r.license,'CC0-1.0')
    assert.ok(all.find(m=>m.id===id).sources.includes(r.url))
    assert.match(r.modifications,id==='atalaya'?/identify the foreground/:/inferred/)
  }
})
