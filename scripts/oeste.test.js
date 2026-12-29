// Open plans and visual attribution in models/skyline/oeste.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync,readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'

import {ray,at,close,inside,shapeStats} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{
  const b=readFileSync(f)
  return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
}
const plan=read('models/skyline/oeste.plan.json').sites
const frontage=read('models/skyline/balboaoeste.plan.json')
const city=read('public/city/-1_0.json')
const all=nativeSites()
const far=read('models/far.json')
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const suppressed=new Set(all.flatMap(m=>m.suppressedRoads))
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const block={}
const buildingIds=Object.keys(plan)
for(const id of [...buildingIds,'balboaoeste']) {
  const m=all.find(m=>m.id===id)
  const near=await loadSite(m,bytes(m.url))
  const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),near]
  for(const o of levels) {
    o.position.set(m.x,m.groundM,m.z)
    o.updateMatrixWorld(true)
  }
  block[id]={...m,levels}
}

test('the west block replaces only two parcels and their recorded parts',()=>{
  const [,blocks]=tileMeshes(city,replaced,ground,suppressed)
  const drawn=new Set(blocks.userData.records.map(r=>r.ref))
  const parts=read('models/parts.json').sites
  const seen=new Set()
  for(const id of buildingIds) {
    const item=block[id],s=plan[id]
    assert.deepEqual(item.replaces,[s.parent])
    assert.deepEqual([item.x,item.z],s.origin)
    close((item.lon+79.52)*109967,item.x,.001)
    close((8.97-item.lat)*110601,item.z,.001)
    const source=city.buildings.find(row=>row[0]===s.parent)
    assert.equal(source[1],item.heightM)
    const tags=s.footprints[s.parent].t
    assert.equal(item.heightBasis,tags.height?'OSM height tag':'Model estimate')
    close(Number(tags.height??Number(tags['building:levels'])*3.2),item.heightM,.001)
    if(parts[s.parent])assert.deepEqual(new Set(parts[s.parent].map(v=>v[0])),new Set(item.coveredParts??[]))
    assert.deepEqual(new Set([...item.replaces,...item.coveredParts??[]]),new Set(Object.keys(s.footprints)))
    for(const ref of Object.keys(s.footprints)) {
      assert.ok(!seen.has(ref)&&!drawn.has(ref),ref)
      seen.add(ref)
    }
  }
  assert.equal(seen.size,7)
  assert.ok(drawn.has('w179079749'),'preserve neighbouring Luxes')
  for(const id of [265170931,300746748]) {
    assert.equal(suppressed.has(id),false)
    assert.equal(city.roads.filter(row=>row[0]===id).length,1)
  }
})

test('only verified records, embedded geometry and exact OSM versions are used',()=>{
  const holds=read('models/held.json')
  for(const [id,b] of Object.entries(block)) {
    const src=read('models/skyline/'+id+'.sources.json')
    assert.ok(src.every(row=>row.verified===true))
    for(const [ref,{v}] of Object.entries(plan[id]?.footprints??frontage.features)) {
      const path=(ref[0]==='w'?'/way/':'/node/')+ref.slice(1)+'/history/'+v
      assert.ok(src.some(s=>s.license==='ODbL-1.0' && s.url.endsWith(path)),ref)
    }
    const photos=src.filter(s=>s.url.startsWith('https://commons.wikimedia.org/'))
    assert.equal(photos.length,{officecenter:2,sands:1,balboaoeste:0}[id])
    for(const r of photos) {
      assert.match(r.license,/^CC(?:0-1|-BY-2)\.0$/)
      assert.match(r.url,/&oldid=\d+$/)
      assert.match(r.sha256,/^[0-9a-f]{64}$/)
      assert.match(r.sha1,/^[0-9a-f]{40}$/)
      assert.ok((r.authority||r.verification) && r.attribution.includes(r.creator))
    }
    for(const f of [b.generator,b.native,b.export]) {
      assert.ok(!Object.hasOwn(holds,f))
      const data=readFileSync(f)
      assert.ok(data.length>0)
    }
    const buf=readFileSync(b.export)
    const meta=JSON.parse(buf.toString('utf8',20,20+buf.readUInt32LE(12)))
    assert.equal(meta.meshes.length,1)
    assert.equal(meta.meshes[0].primitives.length,4)
    assert.ok(!meta.images&&!meta.textures&&!meta.buffers[0].uri)
    assert.ok(!existsSync(b.native+'1'))
    assert.ok(meta.asset.copyright.includes('OpenStreetMap'))
  }
})

test('each detail level fits its own parcel and retains the documented roof and podium',()=>{
  for(const [id,m] of Object.entries(block)){
    const s=plan[id]
    const outline=s&&s.footprints[s.parent].p
    let previous=0
    for(const [lod,obj] of m.levels.entries()) {
      const b=new T.Box3().setFromObject(obj,true)
      close(b.min.y,m.groundM)
      close(b.max.y,m.groundM+m.heightM)
      const triangles=shapeStats(obj,outline,id,lod)
      assert.ok(triangles>previous && triangles<(id==='officecenter'?[980,3000,16000]:s?[2000,7800,22000]:[8500,11000,15000])[lod],id+' '+lod+' '+triangles)
      previous=triangles
      if(!s)continue
      // Sample each distinct mapped part from above, allowing for roofs,
      // loading bays and planted returns. A plain perimeter slab fails.
      const tiers=Object.entries(s.footprints).filter(([key])=>key!==s.parent)
      for(const [ref,{t,p}] of tiers){
        const levels=Number(t['building:levels'])
        const taller=tiers.filter(([,a])=>Number(a.t['building:levels'])>levels)
        const samples=[]
        for(let x=Math.min(...p.map(q=>q[0]))+.6;x<Math.max(...p.map(q=>q[0]));x+=1.4)
          for(let z=Math.min(...p.map(q=>q[1]))+.6;z<Math.max(...p.map(q=>q[1]));z+=1.4) {
            if(!inside(x,z,p)||taller.some(([,a])=>inside(x,z,a.p))) continue
            samples.push(at(obj,x,z)-m.groundM)
          }
        assert.ok(samples.length>=4,ref+' coverage')
        const h=levels===Number(s.footprints[s.parent].t['building:levels'])?s.heightM:levels*3.2
        const ok=samples.filter(y=>y>h*.85 && y<h+3.8)
        assert.ok(ok.length>.72*samples.length,ref+' LOD '+lod+' '+ok.length+'/'+samples.length+' match '+h)
      }
    }
  }
})

// On this quay the relief consists of 50 m triangles. A linear facet
// reaches its extrema at an outline vertex, a grid node or an edge crossing.
function plotHeights(ring) {
  const xs=ring.map(p=>p[0]),zs=ring.map(p=>p[1])
  const values=ring.map(([x,z])=>ground(x,z))
  for(let x=Math.ceil(Math.min(...xs)/50)*50;x<=Math.max(...xs);x+=50)
    for(let z=Math.ceil(Math.min(...zs)/50)*50;z<=Math.max(...zs);z+=50)
      if(inside(x,z,ring))values.push(ground(x,z))
  for(let i=1;i<ring.length;i++) {
    const [a,b]=ring[i-1],[c,d]=ring[i]
    for(const [j,k] of [[a,c],[b,d],[a+b,c+d]]) {
      for(let e=Math.floor(Math.min(j,k)/50)+1;e<Math.max(j,k)/50;e++) {
        const t=(50*e-j)/(k-j)
        values.push(ground(a+(c-a)*t,b+(d-b)*t))
      }
    }
  }
  return [Math.min(...values),Math.max(...values)]
}

test('the two foundations absorb the slope without raising the waterfront',()=>{
  for(const [id,s] of Object.entries(plan)) {
    const m=block[id]
    const ring=s.footprints[s.parent].p
    const [low,high]=plotHeights(ring)
    const lip=id==='officecenter'?.86:.51
    const [min,max]=id==='officecenter'?[3.275263,4.038436]:[4.450209,4.807186]
    close(low,min,.0001)
    close(high,max,.0001)
    assert.ok(low>=m.groundM && low-m.groundM<.02)
    assert.ok(high<m.groundM+m.foundationDepthM && m.foundationDepthM<lip)
    // Both parent rings wind clockwise in XZ. Aim a horizontal ray
    // inwards at least once per metre, 45 mm above the actual ground.
    // The Sands frontage follows its slightly inset eight-level part.
    for(let i=1;i<ring.length;i++) {
      const [x,z]=ring[i-1],[u,v]=ring[i]
      const l=Math.hypot(u-x,v-z)
      const normal=new T.Vector3((v-z)/l,0,(x-u)/l)
      for(let j=0;j<Math.ceil(l);j++) {
        const t=(j+.5)/Math.ceil(l),a=x+(u-x)*t,b=z+(v-z)*t
        const origin=new T.Vector3(a,ground(a,b)+.045,b).addScaledVector(normal,-.4)
        const probe=new T.Raycaster(origin,normal,0,id==='sands'?.51:.41)
        for(const [lod,o] of m.levels.entries()) {
          const hit=probe.intersectObject(o,true)[0]
          assert.ok(hit && hit.distance>.392,'foundation '+[id,lod,a,b])
        }
      }
    }
  }
})

const walk=block.balboaoeste
const f=frontage.features
const avenue=city.roads.find(r=>r[0]===265170931)
const sides=[28878268,28878300,28878302,563396145,1590484269]
const roads=city.roads.filter(r=>sides.includes(r[0])||r[0]===265170931)
const [asphalt]=tileMeshes({roads,buildings:[]},replaced,ground,suppressed)

test('four inland paths follow the relief, clear the tree and keep every side street open',()=>{
  assert.equal(roads.length,6)
  assert.equal(avenue[1],10)
  assert.equal(frontage.gradeProfile.samples.length,4)
  let length=0
  for(const path of frontage.gradeProfile.samples) {
    for(const [x,z,h] of path)close(ground(x,z),h,.0001)
    const [x,z]=path[0],[a,b]=path.at(-1)
    const l=Math.hypot(a-x,b-z)
    length+=l
    for(const obj of walk.levels) {
      let prev
      for(let i=.12;i<l-.12;i+=.55) {
        const u=x+(a-x)*i/l,v=z+(b-z)*i/l
        const g=ground(u,v)
        const top=at(obj,u,v,g+2.7)
        assert.ok(top>g+.34 && top<g+.65,'pavement '+[u,v,g,top])
        if(prev)assert.ok(Math.abs(prev-top)<.085,'pavement seam '+[u,v,prev,top])
        prev=top
      }
    }
  }
  close(length,314.815)
  for(const obj of walk.levels) {
    assert.equal(at(obj,...f.n6545724489.p),undefined)
    for(const [ref,w,,p] of roads) {
      let line=ref===265170931?p.slice(2,5):ref===28878300?p.slice(-2).reverse():p.slice(0,2)
      let [a,b]=line
      const d=Math.hypot(a[0]-b[0],a[1]-b[1])
      if(ref!==265170931)line=[a,a.map((v,k)=>v+14*(b[k]-v)/d)]
      for(let j=1;j<line.length;j++){
        const [x,z]=line[j-1],[u,v]=line[j]
        const l=Math.hypot(u-x,v-z)
        for(const offset of [w/2-.15,0,-w/2+.15]) {
          for(let t=.6;t<l-.2;t+=1.5){
            const X=x+((u-x)*t-(v-z)*offset)/l
            const Z=z+((v-z)*t+(u-x)*offset)/l
            const y=at(asphalt,X,Z)
            assert.ok(y>ground(X,Z)+.30,'road surface '+[ref,t,offset])
            const car=ray(X,Z,y+4.5).intersectObject(obj,true)[0]
            assert.ok(!car||car.point.y<y-.02,'obstruction '+[ref,t,offset])
          }
        }
      }
    }
  }
})

test('each illustrative forecourt meets the actual pavement and the first landing',()=>{
  const mix=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t)
  assert.deepEqual(Object.keys(frontage.approaches).sort(),buildingIds.slice().sort())
  for(const [id,a] of Object.entries(frontage.approaches)){
    const m=block[id],door=m.groundM+a.localLandingM
    assert.deepEqual(a.modelOriginXZ,[m.x,m.z])
    assert.deepEqual(f[a.contactFootprint],plan[id].footprints[a.contactFootprint])
    close(door,a.thresholdCenter[2],.0001)
    for(const [lod,o] of walk.levels.entries()){
      for(const k of [.15,.5,.85]) {
        const start=mix(...a.walkEdge,k),end=mix(...a.thresholdEdge,k)
        const length=Math.hypot(end[0]-start[0],end[1]-start[1])
        if(k===.5)close(length,a.runLengthM,.001)
        let prev
        // Both LOD JSONs are rounded to centimetres. Probe the two
        // independent surfaces on opposite sides of the shared edge.
        for(let i=-1;i<=101;i++){
          if(i===100)continue
          const t=i/100
          const [x,z,expected]=mix(start,end,t)
          const y=at(i>100?m.levels[lod]:o,x,z,door+1.4)
          assert.ok(y>ground(x,z)+.03,'buried '+[id,lod,x,z,y])
          close(y,expected,.025)
          if(prev)close(y,prev,.023)
          prev=y
        }
        close(prev,door,.009)
      }
    }
  }
})
