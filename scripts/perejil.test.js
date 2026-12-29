// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {Vector3} from 'three'
import {loadBlock,checkTiers,checkOutlines,checkLanding} from './block_checks.mjs'
import {close} from './model_checks.mjs'

const owners={
  bellavista:['w382572620',20,['w1431075072','w1431075073']],
  carmana:['w1568985181',10,['w382572624','w1568985182']],
  connie:['w297689217',7,[]]
}
const block=await loadBlock('perejil',Object.keys(owners))
const {district,ground,sites}=block
const records=Object.values(sites).flatMap(m=>m.records)
const registered=new Set(records.map(r=>r.url))

test('Perejil | three named footprints have distinct owners and source histories',()=>{
  assert.deepEqual([district.issue,district.tile,district.package,district.checkpoint],[18,'-1_-1','C1',42])
  assert.equal(district.buildings.length,3)
  assert.ok(records.every(r=>r.verified&&r.license==='ODbL-1.0'))
  checkOutlines(block,owners)
})

test('Bella Vista | preserve a missing part count beside the one-level wing',()=>{
  const [site]=district.buildings,p=sites.bellavista.plan
  assert.equal(site.part_layout,'partition')
  assert.equal(site.levels,20)
  assert.equal(site.parts.w1431075072.levels,null)
  assert.equal(site.parts.w1431075073.levels,1)
  assert.equal(p.features.w1431075072.t['building:levels'],undefined)
  assert.equal(p.design.podiumLevels,1)
  assert.deepEqual([p.towerFeature,p.podiumFeature],owners.bellavista[2])
  close(site.area_m2,site.parts.w1431075072.area_m2+site.parts.w1431075073.area_m2,.0002)
  assert.equal(site.distance_to_w1431071402_axis_m,2.9669)
})

test('Carmana | the 40-edge section fits over a complete one-level base',()=>{
  const [,site,next]=district.buildings,p=sites.carmana.plan
  assert.equal(site.part_layout,'nested')
  assert.equal(site.parts.w382572624.levels,10)
  assert.equal(site.parts.w1568985182.levels,1)
  assert.equal(p.design.podiumLevels,1)
  assert.deepEqual([p.towerFeature,p.podiumFeature],owners.carmana[2])
  assert.equal(p.features.w382572624.p.length,41)
  assert.equal(site.parts.w1568985182.area_m2,site.area_m2)
  close(site.exposed_base_m2+site.parts.w382572624.area_m2,site.area_m2,.0002)
  assert.equal(next.part_layout,'none')
  assert.deepEqual(next.parts,{})
  assert.equal(site.common_wall.with,next.outline)
  assert.equal(site.common_wall.length_m,21.8188)
  const nodes=id=>district.ways[id].nodes.slice(0,-1)
  const common=nodes(site.outline).filter(n=>nodes(next.outline).includes(n)).sort()
  assert.deepEqual(common,site.common_wall.nodes)
  assert.deepEqual(common,['n3015813915','n3015813916'])
})

test('Perejil | a shared gate counts once and only one gate carries an access restriction',()=>{
  const nodes=district.street_nodes,others=district.connecting_ways
  assert.equal(Object.keys(nodes).length,26)
  assert.equal(Object.keys(others).length,21)
  assert.equal(Object.values(nodes).filter(n=>n.ways.length>1).length,24)
  for(const r of Object.values({...district.ways,...others}))assert.ok(registered.has(r.history_url))
  const touched=new Set()
  for(const [id,p] of Object.entries(nodes)){
    if(p.tags.highway||p.tags.barrier)assert.ok(registered.has(p.history_url))
    if(p.tags.barrier!=='gate')assert.ok(p.ways.length>1)
    for(const ref of p.ways) {
      const way=district.ways[ref]
      if(!way){assert.ok(others[ref]);touched.add(ref);continue}
      assert.deepEqual(way.vertices_xz_m[way.nodes.indexOf(id)],p.xz_m)
    }
  }
  assert.deepEqual(touched,new Set(Object.keys(others)))
  const gates=Object.entries(nodes).filter(([,n])=>n.tags.barrier==='gate')
  assert.equal(gates.length,3)
  assert.deepEqual(gates.filter(([,n])=>n.tags.access!==undefined).map(([id])=>id),['n11419828404'])
  assert.equal(nodes.n11419828404.tags.access,'no')
  assert.deepEqual(nodes.n5709288235.ways,['w600407152'])
  assert.deepEqual(nodes.n11419828404.ways,['w600407152'])
  assert.deepEqual(nodes.n1613904557.ways,['w148286758','w1568985178'])
  assert.equal(nodes.n317441290.tags.highway,'traffic_signals')
  const chain=['w618626190','w618626191','w1427235705'].map(w=>district.ways[w])
  for(const {tags:t} of chain)assert.deepEqual([t.name,t.lanes,t.oneway,t.surface],
    ['Avenida Central','3','yes','asphalt'])
  for(let i=1;i<chain.length;i++)assert.equal(chain[i-1].nodes.at(-1),chain[i].nodes[0])
})

for(const [id,[main]] of Object.entries(owners)){
  const m=sites[id]
  checkTiers(id,m,ground,main,m.plan.towerFeature)
  checkLanding(m,ground,main)
}

// The simplified default blocks overlap slightly here. Restrict the
// separating plane to the actual shared edge. The rest of Carmana's long
// wall turns very slightly beyond the endpoints. Projected extrema occur
// at vertices or where a triangle edge crosses an end of the interval.
const [,a,b]=sites.carmana.plan.features.w1568985181.p
const dx=b[0]-a[0],dz=b[1]-a[1],length=Math.hypot(dx,dz)
function nearest(o,sign){
  let edge=Infinity
  const v=new Vector3()
  o.traverse(c=>{
    if(!c.isMesh)return
    const {index,attributes:{position}}=c.geometry
    const vertex=i=>{
      v.fromBufferAttribute(position,index?index.getX(i):i).applyMatrix4(c.matrixWorld)
      const offset=sign*((v.x-a[0])*dz-(v.z-a[1])*dx)/length
      const station=((v.x-a[0])*dx+(v.z-a[1])*dz)/length
      return [station,offset]
    }
    for(let i=0;i<(index?.count??position.count);i+=3){
      const tri=[vertex(i),vertex(i+1),vertex(i+2)]
      for(let j=0;j<3;j++){
        const [s,d]=tri[j],[u,f]=tri[(j+1)%3]
        if(s>=0&&s<=length)edge=Math.min(edge,d)
        for(const end of [0,length]){
          if((s-end)*(u-end)<0)edge=Math.min(edge,d+(f-d)*(end-s)/(u-s))
        }
      }
    }
  })
  assert.ok(Number.isFinite(edge))
  return edge
}
for(let lod=0;lod<3;lod++)test('Carmana and Connie | separate facades, tier '+lod,()=>{
  close(length,21.8188,.0002)
  const c=nearest(sites.carmana.levels[lod],-1)
  const p=nearest(sites.connie.levels[lod],1)
  // The far and mid coordinates are rounded to the nearest centimetre.
  assert.ok(c>=-.008&&p>=-.008,JSON.stringify({c,p}))
  assert.ok(c+p>.02,JSON.stringify({c,p}))
})
