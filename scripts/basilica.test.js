// SPDX-License-Identifier: CC0-1.0
// Map coordinates © OpenStreetMap contributors, ODbL 1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {loadBlock,checkTiers,checkOutlines,checkLanding,signedClearance} from './block_checks.mjs'
import {at,close} from './model_checks.mjs'

const owners={
  central34:['w255532410',5,[]],
  granja:['w255532413',5,[]],
  saloon:['w698721736',5,[]]
}
const parts=['w1490874654','w1490874655','w1490874657','w1490874658',
  'w1490874659','w1490874660','w1490874661','w1583038175']
const outer='w255532408'
const block=await loadBlock('basilica',['basilica',...Object.keys(owners)])
const {district,all,ground,sites,buildings}=block
const {ways,street_nodes:nodes,approach}=district
const m=sites.basilica,{design:d,features}=m.plan

test('Calle Basílica | three nearby five-level footprints retain their tagged roof shapes',()=>{
  assert.deepEqual([district.package,district.tile,district.issue,district.checkpoint],['C1','-1_-1',18,46])
  checkOutlines(block,owners,{w255532410:'flat',w255532413:'gabled',w698721736:'flat'})
  for(const [key,[id]] of Object.entries(owners)){
    const b=district.buildings[id]
    assert.equal(b.levels,5)
    assert.deepEqual(b.parts_m2,{})
    assert.deepEqual(b.entrance_tags_on_outline,{})
    assert.equal(sites[key].plan.design.entrance.estimated,true)
  }
})

test('Don Bosco | one original building across two tiles and eight distinct part records',()=>{
  const b=district.buildings[outer]
  const west=JSON.parse(readFileSync('public/city/-2_-1.json')).buildings
  assert.equal(m.name,ways[outer].tags.name)
  assert.equal(m.plan.baseFeature,outer)
  assert.deepEqual(m.replaces,[outer])
  assert.deepEqual(new Set(m.coveredParts),new Set(parts))
  assert.deepEqual(Object.keys(b.parts_m2),parts)
  assert.deepEqual(b.area_by_tile_m2,{'-2_-1':300.0339,'-1_-1':1240.8322})
  for(const group of [b.parts_m2,b.area_by_tile_m2]){
    close(Object.values(group).reduce((a,v)=>a+v,0),b.area_m2,.0005)
  }
  for(const id of [outer,...parts]){
    assert.equal(west.filter(([w])=>w===id).length,0)
    assert.equal(buildings.filter(([w])=>w===id).length,id===outer?1:0)
    assert.deepEqual(all.filter(s=>s.replaces.includes(id)||s.coveredParts?.includes(id)).map(s=>s.id),['basilica'])
    const r=ways[id],f=features[id]
    assert.deepEqual(f.nodes.map(n=>'n'+n),r.nodes)
    const tags=id===outer?{name:r.tags.name,building:r.tags.building}:r.tags
    assert.deepEqual([f.date,f.v,f.t,f.url],[r.timestamp_utc.slice(0,10),r.version,tags,r.history_url])
    assert.ok(m.sources.includes(f.url))
    assert.equal(f.p.length,r.vertices_xz_m.length)
    f.p.forEach((p,i)=>p.forEach((v,j)=>close(v,r.vertices_xz_m[i][j],.000051)))
  }
})

test('Don Bosco | two separate mono-pitch roofs, a gabled nave and one tagged height',()=>{
  const tags=parts.map(p=>ways[p].tags)
  assert.deepEqual(tags.map(t=>t['building:levels']),['1',undefined,'2','2','3','3','3','3'])
  assert.deepEqual(tags.slice(2,5).map(t=>t['roof:shape']),['skillion','skillion','gabled'])
  assert.deepEqual(tags.slice(2,4).map(t=>t['roof:direction']),['225','45'])
  assert.deepEqual(tags.filter(t=>t.height).map(t=>t.height),['30'])
  assert.equal(d.belfry.way,parts[1])
  assert.equal(d.belfry.taggedHeightM,+tags[1].height)
  close(d.belfry.estimatedGradeM+d.belfry.taggedHeightM,m.heightM+m.groundM,.0001)
  close(m.heightM+m.groundM,49.55,.0001)
  const side=approach.tower_neighbour
  assert.deepEqual([side.from,side.to],[parts[1],'w387026452'])
  assert.ok(side.nodes.every(n=>ways[side.from].nodes.includes(n)&&ways[side.to].nodes.includes(n)))
  close(side.length_m,5.7765,.0001)
})

test('Don Bosco | the mapped node fixes the entrance, separate from the gate and stop',()=>{
  const e=d.entrance,p=nodes.n13663758892,g=nodes.n13663758891
  assert.equal(p.tags.entrance,'main')
  assert.equal(e.node,'n13663758892')
  assert.equal(g.tags.barrier,'gate')
  assert.ok(ways[outer].nodes.includes(e.node))
  e.xz.forEach((v,i)=>close(v,p.xz_m[i],.000051))
  close(Math.hypot(...p.xz_m.map((v,i)=>v-g.xz_m[i])),approach.door_to_gate_m,.0001)
  close(approach.door_to_gate_m,3.7567,.0001)
  close(approach.stop_to_avenida_axis_m,9.1383,.0001)
  assert.deepEqual(district.buildings[outer].footway_connections,[])
})

test('Don Bosco | all map sources pinned, two external photographs credited individually',()=>{
  const records=Object.values(sites).flatMap(s=>s.records)
  assert.ok(records.every(r=>r.verified))
  const urls=new Set(records.map(r=>r.url))
  for(const r of Object.values({...ways,...nodes,...district.connecting_ways}))assert.ok(urls.has(r.history_url),r.history_url)
  const photos=records.filter(r=>r.url.startsWith('https://commons.wikimedia.org/'))
  assert.deepEqual(photos.map(p=>[p.creator,p.license]),[['Carmen Miranda S.','CC-BY-SA-3.0'],['MrJaca26','CC-BY-4.0']])
  for(const r of photos){
    assert.ok(r.url.includes('&oldid=')&&/^[a-f0-9]{64}$/.test(r.sha256)&&m.sources.includes(r.url))
  }
})

for(const [id,[main]] of Object.entries(owners)){
  checkTiers(id,sites[id],ground,main)
  checkLanding(sites[id],ground,main)
}
checkLanding(m,ground,outer)
checkTiers('basilica',m,ground,outer,null,[],o=>{
  let west=0,east=0
  for(const id of parts){
    const ring=features[id].p
    const xs=ring.map(p=>p[0]),zs=ring.map(p=>p[1])
    let count=0,peak=-Infinity
    for(let x=Math.min(...xs);x<Math.max(...xs);x+=1.5)for(let z=Math.min(...zs);z<Math.max(...zs);z+=1.5){
      if(signedClearance(x,z,ring)<.65)continue
      const h=at(o,x,z)-m.groundM
      assert.ok(h>5&&h<=m.heightM+.01,[id,x,z,h].join(' '))
      peak=Math.max(peak,h)
      count++
      if(x< -2000)west++
      else east++
    }
    assert.ok(count>=4,id+' samples '+count)
    if(id===d.belfry.way)assert.ok(peak>25)
    if(id===parts[4])assert.ok(peak>19&&peak<25)
  }
  assert.ok(west>50&&east>200,'roof probes must span the tile boundary')
})
