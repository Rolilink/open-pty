import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {makeTerrain} from '../src/relief.js'
import {close,plotHeights} from './model_checks.mjs'
import {loadBlock,checkTiers} from './block_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{const b=readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const owners={
  "bonanza": ["w1315833798","w1568393504","w1568393505",20,4],
  "habana": ["w1086997955","w1570972064","w1570972065",16,3],
  "tarraco": ["w1086997954",null,null,12,1],
  "americana": ["w1568587192",null,null,6,1]
}
const {district,buildings,all,sites,ground}=await loadBlock('bonanza',Object.keys(owners))

test('Calle 41 | each site replaces only its envelope and retains the exact dated part polygons',()=>{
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
    assert.ok(records.every(r=>r.verified && ['ODbL-1.0','CC0-1.0'].includes(r.license)))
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
    assert.equal(plan.design.levels,n)
    assert.equal(plan.design.podiumLevels,base)
    assert.equal(sites[id].heightBasis,'Model estimate')
    assert.equal(sites[id].heightM,plan.design.heightM)
    assert.deepEqual([sites[id].x,sites[id].z],plan.base)
  }
})

test('Calle 41 | Bonanza and Habana have nested parts, Tarraco and Americana use one outline each',()=>{
  for(const [id,[main,upper,lower,n,base]] of Object.entries(owners)) {
    const row=district.buildings.find(b=>b.outline===main)
    assert.deepEqual(row.parts.map(p=>p.way),sites[id].coveredParts??[])
    assert.deepEqual(row.entrance_tags_on_outline,{})
    assert.deepEqual(row.footway_connections,[])
    assert.equal(sites[id].plan.design.entrance.estimated,true)
    if(upper) {
      assert.equal(row.layout,'upper inside complete base')
      assert.deepEqual(row.parts.map(p=>[p.way,p.role,p.levels]),[[upper,'upper',n],[lower,'base',base]])
      assert.equal(row.parts[1].area_m2,row.area_m2)
      assert.ok(row.parts[0].area_m2<row.area_m2)
    }else{
      assert.equal(row.layout,'single outline')
      assert.equal(row.parts.length,0)
    }
  }
})

test('Calle 41 | all junction references resolve, including the road on the Calidonia boundary',()=>{
  const records=Object.values(sites).flatMap(m=>m.records)
  const registered=new Set(records.map(r=>r.url))
  const nodes=district.street_nodes,context=district.connecting_ways
  assert.equal(Object.keys(nodes).length,23)
  assert.equal(Object.keys(context).length,16)
  assert.equal(Object.keys(district.ways).length,17)
  const used=new Set()
  for(const way of [...Object.values(district.ways),...Object.values(context)])assert.ok(registered.has(way.history_url))
  for(const [id,n] of Object.entries(nodes)){
    if(n.tags.highway||n.tags.barrier)assert.ok(registered.has(n.history_url))
    for(const way of n.ways){
      const w=district.ways[way]
      if(!w){assert.ok(context[way],way);used.add(way);continue}
      const i=w.nodes.indexOf(id)
      assert.ok(i>=0)
      assert.deepEqual(w.vertices_xz_m[i],n.xz_m)
    }
  }
  assert.deepEqual(used,new Set(Object.keys(context)))
  assert.deepEqual(nodes.n317440938.ways,['w28878447','w28878456','w386989162'])
  assert.deepEqual(nodes.n317443963.ways,['w28878053','w28878456'])
  assert.equal(nodes.n317441107.tags.highway,'traffic_signals')
  assert.equal(nodes.n317441114.tags.highway,'traffic_signals')
  const gate=district.barriers.n14287622799
  assert.equal(gate.tags.barrier,'gate')
  assert.equal(gate.way,'w1323034165')
  const approach=district.ways[gate.way]
  assert.deepEqual(approach.vertices_xz_m[approach.nodes.indexOf('n14287622799')],gate.xz_m)
  assert.ok(registered.has(gate.history_url))
  const photos=records.filter(r=>r.license==='CC0-1.0')
  assert.equal(photos.length,2)
  for(const p of photos) {
    assert.equal(p.creator,'Virpana')
    assert.match(p.sha256,/^[a-f0-9]{64}$/)
    assert.match(p.modifications,/street context only/i)
  }
})

test('Calle 41 | plinth depths use the displayed relief, without additional grading',()=>{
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
    close(a,low,.00001);close(b,high,.00001)
    close(a-m.groundM,d.baseBelowMinimumM,.00001)
    assert.equal(Math.ceil((b-m.groundM)*100)/100,d.foundationDepthM)
    assert.equal(m.foundationDepthM,d.foundationDepthM)
    assert.ok(d.entrance.landingM>=ground(...d.entrance.xz))
  }
})

for(const [id,[main,tower]] of Object.entries(owners))checkTiers(id,sites[id],ground,main,tower)
