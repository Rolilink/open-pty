// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {tileMeshes} from '../src/geometry.js'
import {loadBlock,checkTiers,checkApproach,signedClearance} from './block_checks.mjs'
import {at,close,inside,plotHeights,shapeStats} from './model_checks.mjs'

const owners={
  cristorey:['w385872844',null,['w1572458634','w1572458635','w1572458636']],
  escuela:['w385872850',2,[]],
  referencia:['w385871401',3,[]],
  esquina:['w385871402',2,['w1572458638','w1572458637']]
}
const {district,buildings,all,ground,sites}=await loadBlock('cristorey',Object.keys(owners))
const {cristorey,referencia}=sites
const grid=JSON.parse(readFileSync('public/relief/grid.json'))
const records=Object.values(sites).flatMap(m=>m.records)
const registered=new Set(records.map(r=>r.url))
const city=JSON.parse(readFileSync('public/city/-1_-1.json'))

test('Cristo Rey | keep four outlines and five parts distinct in the release',()=>{
  assert.deepEqual([district.issue,district.tile,district.package,district.checkpoint],[18,'-1_-1','C1',40])
  assert.equal(district.buildings.length,4)
  for(const [id,[main,count,parts]] of Object.entries(owners)){
    const m=sites[id],{plan}=m
    const tags=district.ways[main].tags
    assert.equal(m.name,plan.title)
    if(id==='esquina')assert.equal(tags.name,undefined)
    else assert.equal(m.name,tags.name)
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

test('Cristo Rey | the church is partially divided, the adjoining corner is fully divided',()=>{
  const [church,school,lab,corner]=district.buildings
  assert.deepEqual([church.levels,school.levels,lab.levels,corner.levels],[null,2,3,2])
  assert.deepEqual([church.area_m2,church.area_without_parts_m2],[1142.147,749.1087])
  assert.deepEqual(church.parts,{
    w1572458634:{area_m2:19.7009,levels:3},w1572458635:{area_m2:47.3271,levels:3},
    w1572458636:{area_m2:326.0103,levels:null}
  })
  assert.equal(corner.area_without_parts_m2,0)
  assert.equal(corner.parts.w1572458637.levels,1)
  assert.equal(corner.parts.w1572458638.levels,2)
  close(corner.area_m2,corner.parts.w1572458637.area_m2+corner.parts.w1572458638.area_m2,.0002)
  const ring=k=>district.ways[k].nodes
  assert.deepEqual([...new Set(ring(church.outline).filter(n=>ring(corner.outline).includes(n)))],
    ['n14325473411','n14325473412'])
  assert.equal(sites.esquina.plan.towerFeature,'w1572458638')
  assert.equal(cristorey.plan.design.podiumLevels,null)
})

test('Cristo Rey | the two exterior observations have separate CC0 file revisions',()=>{
  assert.ok(records.every(r=>r.verified&&['ODbL-1.0','CC0-1.0'].includes(r.license)))
  const photos=records.filter(r=>r.license==='CC0-1.0')
  assert.deepEqual(photos.map(p=>new URL(p.url).searchParams.get('oldid')),['1102357012','1102357002'])
  assert.deepEqual(photos.map(p=>p.sha256),[
    '8e466d431120eec73d03423a1550f376556ceefb27947445ccba70002a8f730a',
    '0c4b419ac4d8bb5bad58f85286736563cecfbceeeb56a4e29a0a27f6c81e8823'
  ])
  for(const r of photos){
    assert.equal(r.creator,'Virpana')
    assert.equal(r.date,'2025-10-17')
    assert.ok(cristorey.sources.includes(r.url))
    assert.match(r.modifications,/observations only/i)
  }
})

test('Cristo Rey | three gate nodes are separate from the 22 shared nodes on nine roads',()=>{
  const nodes=district.street_nodes,others=district.connecting_ways
  assert.equal(Object.keys(nodes).length,25)
  assert.equal(Object.keys(others).length,18)
  for(const r of Object.values({...district.ways,...others}))assert.ok(registered.has(r.history_url))
  const gates={n14411107976:'w146798975',n14411170453:'w1583850764',n14431489564:'w1586577180'}
  const touched=new Set()
  for(const [id,p] of Object.entries(nodes)){
    if(p.tags.highway||p.tags.barrier)assert.ok(registered.has(p.history_url))
    if(gates[id]){
      assert.equal(p.tags.barrier,'gate')
      assert.deepEqual(p.ways,[gates[id]])
    }else assert.ok(p.ways.length>1)
    for(const ref of p.ways) {
      const way=district.ways[ref]
      if(!way){assert.ok(others[ref]);touched.add(ref);continue}
      assert.deepEqual(way.vertices_xz_m[way.nodes.indexOf(id)],p.xz_m)
    }
  }
  assert.deepEqual(touched,new Set(Object.keys(others)))
  assert.equal(nodes.n3903298865.tags.highway,'traffic_signals')
  assert.equal(nodes.n317441222.tags.highway,undefined)
  assert.equal(district.ways.w28878157.tags.surface,'concrete')
  assert.equal(district.ways.w28878318.tags.oneway,undefined)
  assert.equal(district.ways.w380227015.tags.oneway,'yes')
})

for(const [id,[main]] of Object.entries(owners)){
  const m=sites[id],{design:d,features,terrain}=m.plan
  const outer=main
  if(id!=='cristorey')checkTiers(id,m,ground,main,m.plan.towerFeature)
  test(id+' | the landing continues to the exact door plane in all three tiers',()=>{
    const e=d.entrance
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
    const [lo,hi]=plotHeights(features[outer].p,ground)
    close(lo-m.groundM,d.baseBelowMinimumM,.00001)
    assert.equal(Math.ceil((hi-m.groundM)*100)/100,d.foundationDepthM)
    assert.equal(m.foundationDepthM,d.foundationDepthM)
    assert.ok(d.entrance.estimated&&d.entrance.landingM>=ground(...d.entrance.xz))
  })
}

// Project the actual pavement and all lab vertices onto a common
// horizontal normal. A positive separation proves no triangle crosses
// that plane, even on the rounded far and middle meshes.
test('Referencia | both parking aisles clear the flank at every detail level',()=>{
  assert.equal(district.buildings[2].distance_to_w1583850764_axis_m,2.014)
  const row=id=>city.roads.find(([key])=>key===id)
  const [[x,z],[a,b]]=row(1583850764)[3]
  const length=Math.hypot(a-x,b-z)
  const along=(u,v)=>((u-x)*(b-z)-(v-z)*(a-x))/length
  const ring=referencia.plan.features.w385871401.p
  const wall=Math.min(...ring.map(p=>along(...p)))
  close(wall,2.013,.0002)
  for(const [id,start] of [[1583850764,120],[1583850765,0]]){
    const road=row(id)
    assert.equal(road[1],4)
    const mesh=tileMeshes({roads:[road],buildings:[]},new Set(),ground)[0]
    const p=mesh.geometry.attributes.position
    let edge=-Infinity
    // The gate on the first owner is checked in cristorey_street.test.js.
    for(let i=start;i<p.count;i++)edge=Math.max(edge,along(p.getX(i),p.getZ(i)))
    if(id===1583850764)close(edge,2,.0002)
    else assert.ok(Number.isFinite(edge)&&edge<.4)
    for(const o of referencia.levels){
      let nearest=Infinity
      o.traverse(child=>{
        if(!child.isMesh)return
        const v=new T.Vector3(),pos=child.geometry.attributes.position
        for(let i=0;i<pos.count;i++){
          v.fromBufferAttribute(pos,i).applyMatrix4(child.matrixWorld)
          nearest=Math.min(nearest,along(v.x,v.z))
        }
      })
      assert.ok(nearest-edge>.005&&Number.isFinite(nearest),'Aisle reaches the wall '+id)
    }
  }
})

const {plan:{design:d,features},groundM}=cristorey
const ring=features.w385872844.p
const [cx,cz]=d.bellCenterXZ
const [dx,dz]=d.entrance.inwardXZ
for(const [lod,o] of cristorey.levels.entries()){
  test('Cristo Rey tier '+lod+' | the entrance is on grade and pitched roofs cover the church',()=>{
    checkApproach(cristorey,ground,lod)
    const n=shapeStats(o,ring,'cristorey',lod)
    assert.ok(n>0 && n<=[5500,11000,23000][lod])
    const bounds=new T.Box3().setFromObject(o,true)
    close(bounds.min.y,groundM,.006)
    close(bounds.max.y,groundM+d.heightM,.006)
    let probes=0
    for(let x=-1502;x<-1445;x+=1.5)for(let z=-139;z<-98;z+=1.5){
      // Avoid the deep reveals of the main elevation and window sills.
      if(signedClearance(x,z,ring)<1.4)continue
      const roof=at(o,x,z)-groundM
      assert.ok(roof>6.4&&roof<=d.heightM+.006,[x,z,roof].join(' '))
      probes++
    }
    assert.ok(probes>=335,probes+' samples')
  })
  test('Cristo Rey tier '+lod+' | four lines of sight pass through opposite bell openings',()=>{
    assert.ok(inside(cx,cz,features.w1572458634.p))
    assert.ok(d.bellTopM>d.gableTopM&&d.gableTopM>d.wingTopM)
    const [x,z]=d.entrance.xz
    assert.ok((cx-x)*(-dz)+(cz-z)*dx<0,'Tower to the left of the entrance')
    close(at(o,cx,cz)-groundM,d.bellTopM,.025)
    close(at(o,cx,cz,groundM+16.65)-groundM,15.48,.01)
    close(at(o,x+dx*.65,z+dz*.65)-groundM,d.gableTopM,.02)
    for(let k=0;k<4;k++){
      const a=Math.atan2(dz,dx)+k*Math.PI/4
      const v=new T.Vector3(Math.cos(a),0,Math.sin(a))
      const origin=new T.Vector3(cx,groundM+16.95,cz).addScaledVector(v,-2.5)
      assert.equal(new T.Raycaster(origin,v,0,5).intersectObject(o,true).length,0,'Closed opening '+k)
      // A parallel ray intersects the solid base of the lantern.
      origin.y=groundM+15.04
      assert.ok(new T.Raycaster(origin,v,0,5).intersectObject(o,true).length)
    }
  })
}
