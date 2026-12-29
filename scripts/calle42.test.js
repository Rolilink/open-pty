import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import * as T from 'three'
import {sample,at,close,within,plotHeights,shapeStats} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{const b=readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const district=read('models/skyline/calle42-audit.json')
const tiles=[read('public/city/'+district.tile+'.json')]
const roads=tiles.flatMap(t=>t.roads)
const buildings=tiles.flatMap(t=>t.buildings)
const all=nativeSites()
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const suppressed=new Set(all.flatMap(m=>m.suppressedRoads??[]))
const far=read('models/far.json')
const sites={}
for(const id of ['marina','nuovo','aquazul']) {
  const m=all.find(s=>s.id===id)
  const near=await loadSite(m,bytes(m.url))
  const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),near]
  for(const o of levels) {
    o.position.set(m.x,m.groundM,m.z)
    o.updateMatrixWorld(true)
  }
  const plan=read('models/skyline/'+id+'.plan.json')
  sites[id]={...m,levels,plan,records:read('models/skyline/'+id+'.sources.json')}
}
const shape=id=>roads.find(([n])=>n===Number(id.slice(1)))
function roadMesh(ids) {
  const selected=roads.filter(([n])=>ids.includes('w'+n))
  const [mesh]=tileMeshes({...tiles[0],roads:selected,green:[],water:[],land:[],buildings:[]},replaced,ground,suppressed)
  return mesh
}

const owners={
  marina:['w146645041','w1568657979','w1568657980',30,7],
  nuovo:['w1319747677','w1568657968','w1568657969',34,9],
  aquazul:['w146802051','w1568657972','w1568657970',20,3]
}
const xyz=new T.Vector3()
function vertices(o,fn) {
  o.traverse(obj=>{
    if(!obj.isMesh)return
    const pos=obj.geometry.attributes.position
    for(let i=0;i<pos.count;i++)fn(xyz.fromBufferAttribute(pos,i).applyMatrix4(obj.matrixWorld))
  })
}

test('Calle 42 | each site replaces only its envelope and retains the exact dated part polygons',()=>{
  assert.equal(district.issue,18)
  assert.equal(district.tile,'-1_-1')
  for(const [id,[main,upper,lower,n,base]] of Object.entries(owners)) {
    const {plan,records,replaces,coveredParts,sources}=sites[id]
    assert.equal(plan.package,'C1')
    assert.deepEqual([plan.baseFeature,plan.towerFeature,plan.podiumFeature],[main,upper,lower])
    assert.equal(plan.title,district.ways[main].tags.name)
    assert.equal(plan.features[main].t.name,plan.title)
    assert.deepEqual(replaces,[main])
    assert.deepEqual(coveredParts,[upper,lower])
    assert.equal(buildings.filter(([ref])=>ref===main).length,1)
    assert.ok(records.every(r=>r.verified && r.license==='ODbL-1.0'))
    assert.ok(records.some(r=>r.sha256===district.source.sha256))
    for(const w of [main,upper,lower]) {
      const f=plan.features[w],raw=district.ways[w]
      assert.ok(records.some(r=>r.url===raw.history_url))
      assert.ok(sources.includes(raw.history_url))
      assert.equal(f.url,raw.history_url)
      assert.equal(f.v,raw.version)
      assert.equal(f.date,raw.timestamp_utc.slice(0,10))
      assert.deepEqual(f.nodes.map(j=>'n'+j),raw.nodes)
      assert.equal(f.p.length,raw.vertices_xz_m.length)
      f.p.forEach((p,i)=>p.forEach((v,j)=>close(v,raw.vertices_xz_m[i][j],.000051)))
      assert.equal(raw.tags.height,undefined)
      assert.equal(f.t['building:levels'],raw.tags['building:levels'])
      assert.equal(Number(f.t['building:levels']),w===lower?base:n)
      assert.equal(all.filter(m=>m.replaces.includes(w)||m.coveredParts?.includes(w)).length,1)
    }
    // The upper count already includes the base, including at Aquazul.
    assert.equal(plan.design.levels,n)
    assert.equal(plan.design.podiumLevels,base)
    assert.equal(sites[id].heightBasis,'Model estimate')
    assert.equal(sites[id].heightM,plan.design.heightM)
    assert.deepEqual([sites[id].x,sites[id].z],plan.base)
  }
})

test('Calle 42 | the three setbacks use two different part layouts',()=>{
  for(const [id,[main,upper,lower]] of Object.entries(owners)) {
    const r=district.buildings.find(x=>x.outline===main)
    assert.ok(r.parts.every(v=>v.covered_by_outline))
    assert.deepEqual(r.parts.map(v=>v.way),[upper,lower])
    assert.equal(r.parts_union_area_m2,r.outline_area_m2)
    assert.equal(r.outline_coverage_percent,100)
    assert.equal(r.parts[1].equals_outline,id==='aquazul')
    assert.equal(r.part_intersection_area_m2,id==='aquazul'?401.53:0)
    assert.deepEqual(r.entrance_tags_on_outline,{})
    assert.deepEqual(r.footway_connections,[])
    assert.ok(Object.values(r.upper_intersection_area_with_other_envelopes_m2).every(a=>a===0))
  }
  assert.equal(district.non_overlapping_pairs.length,6)
  assert.equal(new Set(district.non_overlapping_pairs.flat()).size,4)
  assert.deepEqual(district.boundary_seams.map(x=>x.shared_boundary_length_m),[34.83,14.18])
  assert.ok(district.boundary_seams.every(x=>x.footprint_intersection_area_m2===0))
})

test('Calle 42 | plinth depths use the displayed relief, including White Tower’s existing pad',()=>{
  const grid=read('public/relief/grid.json')
  const before=makeTerrain(grid,bytes('public/relief/heights.bin'))
  for(const [id,[main]] of Object.entries(owners)) {
    const m=sites[id],{design:d,terrain:t,features}=m.plan
    const ring=features[main].p
    assert.equal(t.gridSha256,grid.sha256)
    assert.equal(t.credit,grid.credit)
    assert.equal(t.license,grid.license)
    const [a,b]=plotHeights(ring,ground)
    const [rawLow]=plotHeights(ring,before)
    if(id==='aquazul')close(a,rawLow,.00001)
    else assert.ok(rawLow-a>.40)
    close(a-m.groundM,d.baseBelowMinimumM,.00001)
    assert.equal(Math.ceil((b-m.groundM)*100)/100,d.foundationDepthM)
    assert.equal(m.foundationDepthM,d.foundationDepthM)
    assert.ok(d.entrance.landingM>=ground(...d.entrance.xz))
  }
})

test('Calle 42 | two mapped lanes, with stripe gaps at the service and Bolivia junctions',()=>{
  const id='w265048833'
  assert.equal(district.ways[id].tags.lanes,'2')
  const points=shape(id)[3]
  const [start,join,end]=points
  assert.equal(points.length,3)
  const service=shape('w1586573196')[3][0]
  assert.deepEqual(join,shape('w380227016')[3].at(-1))
  assert.deepEqual(service,[-1224.55,-475.22])
  for(const [key,v] of [['n14431382476',service],['n317441016',join]]) {
    const node=district.road_junctions.find(row=>row.node===key)
    assert.ok(node.ways.includes(id))
    node.xz_m.forEach((x,i)=>close(x,v[i],.006))
  }
  const mesh=roadMesh([id])
  const col=mesh.geometry.attributes.color,pos=mesh.geometry.attributes.position
  const distance=(x,z,[u,v])=>Math.hypot(x-u,z-v)
  let left=0,right=0
  for(let i=0;i<pos.count;i++) {
    if(col.getX(i)<.8)continue
    const x=pos.getX(i),z=pos.getZ(i)
    assert.ok(distance(x,z,service)>3.48)
    assert.ok(distance(x,z,join)>5.48)
    if(x<join[0])left++
    else right++
    close(pos.getY(i)-ground(x,z),.525,.006)
  }
  assert.ok(left>20 && right>20)
  sample([start,join,end],(x,z)=>{
    const dy=at(mesh,x,z)-ground(x,z)
    assert.ok(dy>.44 && dy<.54,'road at '+[x,z,dy])
  },1)
  for(const key of ['w380227016','w561329249','w1568657973']) {
    const m=roadMesh([key]),colors=m.geometry.attributes.color
    for(let j=0;j<colors.count;j++)assert.ok(colors.getX(j)<.8)
    assert.ok(!suppressed.has(shape(key)[0]))
  }
})

for(const [id,[main,tower]] of Object.entries(owners)) {
  const {plan,levels,groundM}=sites[id]
  const ring=plan.features[main].p,shaft=plan.features[tower].p,d=plan.design
  for(const [lod,name] of ['far','mid','near'].entries()) {
    test(id+' '+name+' | the estimated door has a continuous approach inside its outline',()=>{
      const e=d.entrance
      // Aquazul records the inset distance from its long Calle 42 edge.
      // Project back to that wall for the outer end of its entry bay.
      let start=e.axisXZ
      if(!start) {
        const [x,z]=ring.at(-2),[u,v]=ring[0],len=Math.hypot(u-x,v-z)
        start=[e.xz[0]-(v-z)/len*e.insetM,e.xz[1]+(u-x)/len*e.insetM]
      }
      const p=t=>start.map((x,i)=>x+t*(e.xz[i]-x))
      let prev
      for(let i=2;i<=17;i++) {
        const [x,z]=p(i/20)
        const floor=at(levels[lod],x,z,e.landingM+.5)
        assert.ok(floor>=ground(x,z) && floor<=e.landingM+.006)
        if(prev!=null)assert.ok(Math.abs(floor-prev)<.016)
        prev=floor
      }
      close(prev,e.landingM,.006)
    })
    test(id+' '+name+' | the base, upper floors and roof observe both outlines',()=>{
      const o=levels[lod]
      const n=shapeStats(o,ring,id,lod)
      assert.ok(n>0 && n<=[5500,11000,23000][lod])
      let low=Infinity,high=-Infinity,upper=0
      vertices(o,p=>{
        const h=p.y-groundM
        low=Math.min(h,low)
        high=Math.max(h,high)
        if(h>d.podiumHeightM+.01) {
          assert.ok(within(p.x,p.z,shaft,lod===2?.00001:.00708),id+' outside upper part at '+p.toArray())
          upper++
        }
      })
      assert.ok(upper>100)
      close(low,0,.006)
      close(high,d.heightM,.006)
    })
  }
}
