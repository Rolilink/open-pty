// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {loadBlock,checkTiers,checkOutlines,checkLanding,edgeClearance,signedClearance} from './block_checks.mjs'
import {at,close} from './model_checks.mjs'

const owners={
  clinicabv:['w611285973',5,['w1568120388']],
  integral:['w1569293686',11,['w1569293685']],
  nacional:['r18042490',4,['w1569293684'],'w385872848']
}
const block=await loadBlock('hospital',Object.keys(owners))
const {district,ground,sites}=block
const records=Object.values(sites).flatMap(s=>s.records)
const urls=new Set(records.map(r=>r.url))

test('Medical buildings | each footprint and part belongs to a single scene',()=>{
  assert.deepEqual([district.package,district.tile,district.issue,district.checkpoint],['C1','-1_-1',18,43])
  assert.ok(records.every(r=>r.verified&&['ODbL-1.0','CC0-1.0'].includes(r.license)))
  checkOutlines(block,owners)
  assert.equal(district.buildings.length,3)
  for(const [i,[id,[main,count,parts,outer]]] of Object.entries(owners).entries()){
    const row=district.buildings[i]
    assert.deepEqual([row.building,row.outline,row.levels,row.part],[main,outer??main,count,parts[0]])
    assert.equal(sites[id].plan.features[row.part].t['building:levels'],String(row.part_levels))
    close(row.part_area_m2+row.unassigned_area_m2,row.area_m2,.0002)
  }
})

test('Hospital Nacional | four levels in a single outer and matching part, counted once',()=>{
  const m=sites.nacional,r=district.buildings[2]
  assert.equal(r.unassigned_area_m2,0)
  assert.equal(r.part_levels,4)
  assert.equal(district.relations.r18042490.tags.type,'multipolygon')
  assert.deepEqual(district.ways.w385872848.tags,{})
  const ring=w=>district.ways[w].nodes.slice(0,-1)
  const a=ring(r.outline),b=ring(r.part)
  const j=b.indexOf(a[0])
  assert.ok(j>=0)
  assert.deepEqual(a,b.slice(j).concat(b.slice(0,j)))
  const photos=records.filter(u=>u.license==='CC0-1.0')
  assert.equal(photos.length,1)
  const [photo]=photos
  assert.equal(photo.creator,'Virpana')
  assert.equal(photo.sha256,'ededfab6780f3737bf842afcd376c51f7aea30a14634e572248acd10190032e2')
  assert.ok(m.sources.includes(photo.url)&&photo.url.endsWith('oldid=1200575837'))
  assert.equal(m.plan.observation.url,'https://commons.wikimedia.org/wiki/Special:PermanentLink/1200575837')
})

test('Medical buildings | preserve the adjoining ways and independent stop nodes',()=>{
  const {street_nodes:nodes,ways,connecting_ways:others,stops}=district
  assert.equal(Object.keys(nodes).length,56)
  assert.equal(Object.keys(others).length,49)
  const touched=new Set()
  for(const [id,r] of Object.entries(nodes)){
    assert.ok(r.ways.length>1)
    if(r.tags.highway)assert.ok(urls.has(r.history_url))
    for(const w of r.ways){
      if(ways[w]){
        const {nodes:refs,vertices_xz_m:points}=ways[w]
        assert.deepEqual(points[refs.indexOf(id)],r.xz_m)
      }else{
        assert.ok(others[w])
        touched.add(w)
      }
    }
  }
  assert.deepEqual(touched,new Set(Object.keys(others)))
  for(const r of Object.values({...ways,...others,...stops}))assert.ok(urls.has(r.history_url))
  const {n3578426437:santo,n3578426438:bella}=stops
  assert.deepEqual([santo.tags.public_transport,santo.tags.bus,santo.nearest_selected_axis,santo.distance_m],
    ['platform','yes','w386989162',7.3749])
  assert.deepEqual([bella.tags.public_transport,bella.nearest_selected_axis,bella.distance_m],
    [undefined,'w619834152',4.9505])
  for(const id of Object.keys(stops)){
    assert.ok(!nodes[id])
    assert.ok(Object.values(ways).every(r=>!r.nodes.includes(id)))
  }
  assert.equal(Object.values(nodes).filter(n=>n.tags.highway==='traffic_signals').length,8)
  assert.equal(Object.values(nodes).filter(n=>n.tags.highway==='crossing').length,2)
})

const edge=sites.nacional.plan.features.w385872848.p.slice(4,6)
for(let lod=0;lod<3;lod++)test('Hospital and centre | no intersection at the shared edge, tier '+lod,()=>{
  const [a,b]=edge
  const common=district.buildings[1].common_edge
  assert.deepEqual(common.nodes,['n11905639902','n11905639905'])
  assert.equal(common.length_m,53.0874)
  close(Math.hypot(b[0]-a[0],b[1]-a[1]),common.length_m,.0002)
  const h=edgeClearance(sites.nacional.levels[lod],a,b,-1)
  const m=edgeClearance(sites.integral.levels[lod],a,b,1)
  assert.ok(h>=-.008&&m>=-.008&&h+m>.02,JSON.stringify({h,m}))
})

// Check both parts directly. A general 2.5 m sampling interval can skip
// the centre's 2.1 m low wing, so sample that wing along its full length.
function partialRoof(o,site){
  const {groundM,plan:{features,podiumFeature,upperXZ,design:d}}=site
  const low=features[podiumFeature].p
  const [a,b,c,e]=low
  const mix=(p,q,t)=>p.map((v,i)=>v+t*(q[i]-v))
  let probes=0
  for(const t of [.29,.5,.71])for(let i=1;i<20;i++){
    const [x,z]=mix(mix(a,b,t),mix(e,c,t),i/20)
    if(signedClearance(x,z,low)<.18)continue
    close(at(o,x,z)-groundM,d.podiumHeightM,.006)
    probes++
  }
  assert.ok(probes>=40)
  let count=0
  const xs=upperXZ.map(p=>p[0]),zs=upperXZ.map(p=>p[1])
  for(let x=Math.min(...xs);x<Math.max(...xs);x+=2.5)for(let z=Math.min(...zs);z<Math.max(...zs);z+=2.5){
    if(signedClearance(x,z,upperXZ)<.75)continue
    const h=at(o,x,z)-groundM
    assert.ok(h>=d.heightM-3.01&&h<=d.heightM+.01,[site.id,x,z,h].join(' '))
    count++
  }
  assert.ok(count>=30)
}
const upperIndices={clinicabv:[0,1,2,5,6,7,8,9,10,11,12,13,14,0],integral:[0,1,2,3,4,7,0]}
for(const [id,[main,,[part],outer]] of Object.entries(owners)){
  const m=sites[id],w=outer??main,p=m.plan
  if(id!=='nacional')test(id+' | the high section is the exact remainder of the outline',()=>{
    assert.equal(p.podiumFeature,part)
    assert.deepEqual(p.upperXZ,upperIndices[id].map(i=>p.features[w].p[i]))
    assert.equal(p.design.podiumLevels,id==='integral'?1:2)
    assert.equal(p.towerFeature,undefined)
  })
  checkTiers(id,m,ground,w,p.upperXZ,[],id==='nacional'?null:partialRoof)
  checkLanding(m,ground,w)
}
