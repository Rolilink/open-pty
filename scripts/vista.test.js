import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import * as T from 'three'
import {at,close,within,plotHeights,shapeStats} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{const b=readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const district=read('models/skyline/vista-audit.json')
const tiles=[read('public/city/'+district.tile+'.json')]
const buildings=tiles.flatMap(t=>t.buildings)
const all=nativeSites()
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const far=read('models/far.json')
const sites={}
for(const id of ['vista','southbeach','balboabay','alexa']) {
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

const owners={
  vista:['w386993453','w1585276870','w1585276871',32,6],
  southbeach:['w386998669','w1585293522','w1585293523',30,5],
  balboabay:['w1568601734','w1568601735','w1568601736',30,6],
  alexa:['w1574243699',null,null,16,1]
}
const xyz=new T.Vector3()
function vertices(o,fn) {
  o.traverse(obj=>{
    if(!obj.isMesh)return
    const pos=obj.geometry.attributes.position
    for(let i=0;i<pos.count;i++)fn(xyz.fromBufferAttribute(pos,i).applyMatrix4(obj.matrixWorld))
  })
}

test('Calles 39 and 40 | each site replaces only its envelope and retains the exact dated part polygons',()=>{
  assert.equal(district.issue,18)
  assert.equal(district.tile,'-1_-1')
  for(const [id,[main,upper,lower,n,base]] of Object.entries(owners)) {
    const {plan,records,replaces,coveredParts,sources}=sites[id]
    assert.equal(plan.package,'C1')
    assert.deepEqual([plan.baseFeature,plan.towerFeature??null,plan.podiumFeature??null],[main,upper,lower])
    assert.equal(plan.title,district.ways[main].tags.name)
    assert.equal(plan.features[main].t.name,plan.title)
    assert.deepEqual(replaces,[main])
    assert.deepEqual(coveredParts??[],upper?[upper,lower]:[])
    assert.equal(buildings.filter(([ref])=>ref===main).length,1)
    assert.ok(records.every(r=>r.verified && r.license==='ODbL-1.0'))
    assert.ok(records.some(r=>r.sha256===district.source.sha256))
    for(const w of [main,upper,lower].filter(Boolean)) {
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
    // Alexa has a single tagged envelope. Its first-floor treatment is estimated.
    assert.equal(plan.design.levels,n)
    assert.equal(plan.design.podiumLevels,base)
    assert.equal(sites[id].heightBasis,'Model estimate')
    assert.equal(sites[id].heightM,plan.design.heightM)
    assert.deepEqual([sites[id].x,sites[id].z],plan.base)
  }
})

test('Calles 39 and 40 | one gap, one partition, one nested part and a single outline',()=>{
  const [vista,south,bay,alexa]=district.buildings
  for(const [id,[main,upper,lower]] of Object.entries(owners)) {
    const row=district.buildings.find(b=>b.outline===main)
    assert.deepEqual(row.parts.map(p=>p.way),sites[id].coveredParts??[])
    assert.deepEqual(row.parts.map(p=>p.way),[upper,lower].filter(Boolean))
    assert.deepEqual(row.entrance_tags_on_outline,{})
    assert.deepEqual(row.footway_connections,[])
  }
  assert.equal(vista.uncovered_m2,.1977)
  assert.equal(vista.gap_xz_m.length,3)
  assert.equal(vista.parts_overlap_m2,0)
  assert.equal(south.uncovered_m2,0)
  assert.equal(south.parts_overlap_m2,0)
  assert.equal(bay.parts_overlap_m2,bay.parts[0].area_m2)
  assert.equal(bay.parts[1].equals_outline,true)
  assert.equal(district.ways[bay.parts[0].way].tags['roof:shape'],'flat')
  assert.equal(alexa.parts.length,0)
  assert.equal(alexa.layout,'single outline')
})

test('Calles 39 and 40 | dated street connections and structure tags match the source registers',()=>{
  const registered=new Set(Object.values(sites).flatMap(m=>m.records.map(r=>r.url)))
  const nodes=district.street_nodes
  for(const way of Object.values(district.ways))assert.ok(registered.has(way.history_url))
  for(const [id,n] of Object.entries(nodes)){
    if(n.tags.highway||n.tags.barrier)assert.ok(registered.has(n.history_url))
    for(const way of n.ways){
      const w=district.ways[way],i=w.nodes.indexOf(id)
      assert.ok(i>=0)
      assert.deepEqual(w.vertices_xz_m[i],n.xz_m)
    }
  }
  assert.equal(Object.keys(nodes).length,10)
  assert.deepEqual(nodes.n317441011.ways,['w28878111','w561329246','w561329248'])
  assert.deepEqual(nodes.n317441115.ways,['w28878137','w386567272','w561329246','w561329247'])
  assert.equal(nodes.n317441115.tags.highway,'traffic_signals')
  assert.equal(nodes.n13293697218.tags.barrier,'gate')
  assert.equal(nodes.n13293697219.tags.barrier,'gate')
})

test('Calles 39 and 40 | plinth depths use the displayed relief, including the existing waterfront pads',()=>{
  const grid=read('public/relief/grid.json')
  const before=makeTerrain(grid,bytes('public/relief/heights.bin'))
  for(const [id,[main]] of Object.entries(owners)) {
    const m=sites[id],{design:d,terrain:t,features}=m.plan
    const ring=features[main].p
    assert.equal(t.gridSha256,grid.sha256)
    assert.equal(t.credit,grid.credit)
    assert.equal(t.license,grid.license)
    const [a,b]=plotHeights(ring,ground)
    const [low,high]=plotHeights(ring,before)
    if(id==='vista'||id==='southbeach')assert.ok(high-b>.3)
    else {close(a,low,.00001);close(b,high,.00001)}
    close(a-m.groundM,d.baseBelowMinimumM,.00001)
    assert.equal(Math.ceil((b-m.groundM)*100)/100,d.foundationDepthM)
    assert.equal(m.foundationDepthM,d.foundationDepthM)
    assert.ok(d.entrance.landingM>=ground(...d.entrance.xz))
  }
})

// Keep samples well inside projected rings, away from balcony edges and reveals.
function signedClearance(x,z,ring) {
  let inside=false,dist=Infinity
  for(let i=1;i<ring.length;i++) {
    const [a,b]=ring[i-1],[c,d]=ring[i],dx=c-a,dz=d-b
    const t=Math.max(0,Math.min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
    dist=Math.min(dist,Math.hypot(x-a-t*dx,z-b-t*dz))
    if((b>z)!==(d>z)&&x<a+dx*(z-b)/dz)inside=!inside
  }
  return inside?dist:-dist
}

for(const [id,[main,tower]] of Object.entries(owners)) {
  const {plan,levels,groundM}=sites[id]
  const ring=plan.features[main].p,shaft=tower?plan.features[tower].p:ring,d=plan.design
  for(const [lod,name] of ['far','mid','near'].entries()) {
    test(id+' '+name+' | the estimated door has a continuous approach inside its outline',()=>{
      const e=d.entrance
      const p=t=>e.xz.map((v,i)=>v+e.inwardXZ[i]*e.doorDepthM*t)
      close(Math.hypot(...e.inwardXZ),1,.0001)
      // The first probe falls 18–22 cm past the perimeter. Limit its
      // rise above local grade to 4.5 cm, allowing for centimetre rounding.
      let prev
      for(let i=1;i<=19;i++) {
        const [x,z]=p(i/20)
        const floor=at(levels[lod],x,z,e.landingM+.5)
        assert.ok(floor>=ground(x,z) && floor<=e.landingM+.006)
        if(i===1)assert.ok(floor-ground(x,z)<.045)
        else assert.ok(Math.abs(floor-prev)<.016)
        prev=floor
      }
      close(prev,e.landingM,.006)
    })
    test(id+' '+name+' | rays reach the tower roof or the exposed podium at the correct height',()=>{
      const o=levels[lod],m=sites[id]
      let top=0,base=0
      for(let x=m.x-30;x<m.x+30;x+=3.25)for(let z=m.z-30;z<m.z+30;z+=3.25){
        if(signedClearance(x,z,ring)<.75)continue
        const side=signedClearance(x,z,shaft)
        if(Math.abs(side)<.75)continue
        const h=at(o,x,z)-groundM
        if(side>0){
          // The top of the service screen may be up to 3 m above the roof slab.
          assert.ok(h>=d.heightM-3.01 && h<=d.heightM+.01,[id,x,z,h].join(' '))
          top++
        }else{
          close(h,d.podiumHeightM,.006)
          base++
        }
      }
      assert.ok(top>=20)
      if(tower)assert.ok(base>=20)
      else assert.equal(base,0)
      if(id==='vista'){
        const gap=district.buildings.find(b=>b.outline===main).gap_xz_m
        const [x,z]=[0,1].map(i=>gap.reduce((sum,p)=>sum+p[i]/3,0))
        close(at(o,x,z)-groundM,d.podiumHeightM,.006)
      }
    })
    test(id+' '+name+' | the base, upper floors and roof observe the mapped footprint',()=>{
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
