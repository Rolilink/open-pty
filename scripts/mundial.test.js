// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {loadBlock,checkTiers,signedClearance} from './block_checks.mjs'
import {at,close,plotHeights} from './model_checks.mjs'

const owners={
  mundial:['w386567270',14,['w1568657985','w1568657986','w1586545397','w1586545398']],
  supreme:['w1315833350',15,['w1585273756','w1585273757','w1586402648']],
  anayansi:['w386998665',12,[]]
}
const {district,buildings,all,ground,sites}=await loadBlock('mundial',Object.keys(owners))
const grid=JSON.parse(readFileSync('public/relief/grid.json'))
const records=Object.values(sites).flatMap(m=>m.records)
const registered=new Set(records.map(r=>r.url))

test('Avenida Balboa | keep three outlines and seven parts distinct in the release',()=>{
  assert.deepEqual([district.issue,district.tile,district.package,district.checkpoint],[18,'-1_-1','C1',41])
  assert.equal(district.buildings.length,3)
  for(const [id,[main,count,parts]] of Object.entries(owners)){
    const m=sites[id],{plan}=m
    const tags=district.ways[main].tags
    assert.equal(m.name,plan.title)
    assert.equal(m.name,tags.name)
    assert.equal(plan.package,'C1')
    assert.equal(plan.baseFeature,main)
    assert.deepEqual(m.replaces,[main])
    assert.deepEqual(m.coveredParts??[],parts)
    assert.equal(buildings.filter(([w])=>w===main).length,1)
    assert.equal(m.heightBasis,'Model estimate')
    assert.equal(plan.design.levels,count)
    assert.equal(tags['building:levels'],count===null?undefined:String(count))
    assert.ok(m.records.some(r=>r.sha256===district.source.sha256))
    assert.deepEqual(new Set(Object.keys(plan.features)),new Set([main,...parts]))
    for(const [key,f] of Object.entries(plan.features)){
      assert.equal(all.filter(s=>s.replaces.includes(key)||s.coveredParts?.includes(key)).length,1)
      const r=district.ways[key]
      assert.equal(r.tags.height,undefined)
      assert.equal(r.tags['roof:shape'],undefined)
      assert.equal(f.t['building:levels'],r.tags['building:levels'])
      assert.equal(f.v,r.version)
      assert.equal(f.date,r.timestamp_utc.slice(0,10))
      assert.equal(f.url,r.history_url)
      assert.ok(m.sources.includes(f.url))
      assert.ok(m.records.some(record=>record.url===f.url&&record.license==='ODbL-1.0'))
      assert.deepEqual(f.nodes.map(n=>'n'+n),r.nodes)
      assert.equal(f.p.length,r.vertices_xz_m.length)
      f.p.forEach((p,i)=>p.forEach((v,j)=>close(v,r.vertices_xz_m[i][j],.000051)))
    }
  }
})

test('Mundial | retain the measured end errors and all four mapped heights',()=>{
  const [world,store,home]=district.buildings
  assert.deepEqual(district.buildings.map(b=>b.levels),[14,15,12])
  assert.deepEqual(Object.values(world.parts).map(p=>p.levels),[14,4,2,1])
  assert.deepEqual(Object.values(world.parts).map(p=>p.area_outside_m2),[0,0,.05388,.05346])
  assert.equal(world.area_without_parts_m2,.0353)
  assert.equal(world.distance_to_w1568657988_axis_m,.995)
  assert.deepEqual(Object.values(store.parts).map(p=>p.levels),[15,5,5])
  assert.deepEqual(Object.values(store.parts).map(p=>p.area_m2),[460.0307,34.7896,16.9964])
  assert.equal(store.area_without_parts_m2,0)
  assert.deepEqual(home.parts,{})
  for(const id of ['mundial','supreme']){
    const p=sites[id].plan
    assert.deepEqual([p.towerFeature,p.podiumFeature],owners[id][2].slice(0,2))
    assert.equal(p.design.podiumLevels,id==='mundial'?4:5)
  }
  const d=sites.mundial.plan.design
  const {w1586545397:two,w1586545398:one}=d.frontHeightsM
  assert.ok(one>2.7&&one<two&&two<d.podiumHeightM&&d.podiumHeightM<d.heightM)
})

test('Mundial | pin the approach sequence and preserve the individual image credits',()=>{
  assert.ok(records.every(r=>r.verified&&['ODbL-1.0','CC-BY-SA-4.0'].includes(r.license)))
  const photos=records.filter(r=>r.license==='CC-BY-SA-4.0')
  assert.deepEqual(photos.map(p=>new URL(p.url).searchParams.get('oldid')),[
    '1316635307','1313513473','1316635483','1316635084','1316635618','1316636839'
  ])
  assert.deepEqual(photos.map(p=>p.sha256),[
    'a69880fa2bae833493a63d4df17978941cd84d304f275639f840c9385e4c8b2c',
    'b6ff32a61242715de1d8413d4bb6a64b4a4674adea7645daef9ad5ec0b2db0a1',
    '28417706fe801a8e3b1c368c956449264b5d81576f3fedf1a8ffeea873d77dc2',
    'c5541cfc0c9e9b360a7b1d211bdb146e4ce05ac7685d2fab84223ddf3519ff8b',
    '0783871b7cadee84988fde40ebda5962fc40d6d2a4ce2a0e9bac3600a31dae23',
    'c601e0482f3115181ffbc231cbf7b7ca08c0be145ad8ea71a910ba6688ebfde9'
  ])
  for(const r of photos){
    assert.equal(r.creator,'edward')
    assert.equal(r.date,'2025-08-27')
    assert.ok(sites.mundial.sources.includes(r.url))
    const key=r.title.match(/Mapillary \((\d+), t95PN0WAXoOs7iJvBujZbg\)/)[1]
    assert.ok(r.attribution.includes('https://www.mapillary.com/app/?pKey='+key+'&focus=photo'))
    assert.match(r.modifications,/observations only/i)
  }
})

test('Calle 41 | both ends of the one-way drive connect to the three-lane avenue',()=>{
  const nodes=district.street_nodes,others=district.connecting_ways
  assert.equal(Object.keys(nodes).length,27)
  assert.equal(Object.keys(others).length,24)
  for(const r of Object.values({...district.ways,...others}))assert.ok(registered.has(r.history_url))
  const touched=new Set()
  for(const [id,p] of Object.entries(nodes)){
    if(p.tags.highway||p.tags.barrier)assert.ok(registered.has(p.history_url))
    assert.ok(p.ways.length>1)
    for(const ref of p.ways) {
      const way=district.ways[ref]
      if(!way){assert.ok(others[ref]);touched.add(ref);continue}
      assert.deepEqual(way.vertices_xz_m[way.nodes.indexOf(id)],p.xz_m)
    }
  }
  assert.deepEqual(touched,new Set(Object.keys(others)))
  assert.equal(nodes.n317441115.tags.highway,'traffic_signals')
  assert.equal(nodes.n3048489750.tags.highway,'crossing')
  const drive=district.ways.w1568657988,avenue=district.ways.w860209444
  assert.deepEqual([drive.tags.oneway,drive.tags.service,drive.tags.width],['yes','driveway',undefined])
  assert.equal(avenue.tags.lanes,'3')
  const ends=[drive.nodes[0],drive.nodes.at(-1)]
  assert.deepEqual(ends,['n14288483488','n14288483494'])
  assert.deepEqual(avenue.nodes.slice(1,3),ends)
  for(const p of ends)assert.deepEqual(nodes[p].ways,['w860209444','w1568657988'])
})

// The smallest five-level end is only 0.93 m deep. Sample each part
// separately, away from changes of level, and include the thin ends.
// A coarse grid over the whole building would miss the narrowest roof.
function checkSteppedRoofs(o,{plan,groundM}){
  const d=plan.design
  for(const key of owners[plan.id][2]){
    const ring=plan.features[key].p
    const xs=ring.map(p=>p[0]),zs=ring.map(p=>p[1])
    const thin=key==='w1586402648'||key==='w1585273757'
    const pitch=thin?.4:1.6,margin=thin?.29:.78
    let seen=0
    for(let x=Math.min(...xs);x<Math.max(...xs);x+=pitch){
      for(let z=Math.min(...zs);z<Math.max(...zs);z+=pitch){
        if(signedClearance(x,z,ring)<margin)continue
        const h=at(o,x,z)-groundM
        if(key===plan.towerFeature){
          assert.ok(h>=d.heightM-3.01&&h<=d.heightM+.01,[key,x,z,h].join(' '))
        }else{
          const expected=d.frontHeightsM?.[key]??d.podiumHeightM
          assert.ok(Math.abs(h-expected)<.006,[key,x,z,h,expected].join(' '))
        }
        seen++
      }
    }
    assert.ok(seen>=18,key+' samples '+seen)
  }
}

for(const [id,[main]] of Object.entries(owners)){
  const m=sites[id],{design:d,features,terrain}=m.plan
  checkTiers(id,m,ground,main,m.plan.towerFeature,[],id==='anayansi'?null:checkSteppedRoofs)
  test(id+' | the landing continues to the exact door plane in all three tiers',()=>{
    const e=d.entrance
    close(signedClearance(...e.xz,features[main].p),0,.0001)
    for(const o of m.levels)for(const t of [.975,.99,1]){
      const [x,z]=e.xz.map((v,i)=>v+e.inwardXZ[i]*e.doorDepthM*t)
      close(at(o,x,z,e.landingM+.5),e.landingM,.006)
    }
  })
  test(id+' | the lowest and highest points on the footprint use the displayed terrain',()=>{
    assert.equal(m.heightM,d.heightM)
    assert.deepEqual(m.plan.base,[m.x,m.z])
    assert.equal(m.groundM,d.groundM)
    assert.equal(terrain.gridSha256,grid.sha256)
    assert.equal(terrain.license,grid.license)
    assert.equal(terrain.credit,grid.credit)
    const [lo,hi]=plotHeights(features[main].p,ground)
    close(lo-m.groundM,d.baseBelowMinimumM,.00001)
    assert.equal(Math.ceil((hi-m.groundM)*100)/100,d.foundationDepthM)
    assert.equal(m.foundationDepthM,d.foundationDepthM)
    assert.ok(d.entrance.estimated&&d.entrance.landingM>=ground(...d.entrance.xz))
  })
}
