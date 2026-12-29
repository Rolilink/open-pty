// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {loadBlock,checkTiers} from './block_checks.mjs'
import {at,close,inside,plotHeights} from './model_checks.mjs'

const owners={
  hatillo:['r17955847','w1309144094','r21692022',12,4],
  gorgas:['w385872851',null,null,5,1],
  latino:['w1570975111',null,null,6,1]
}
const {district,buildings,all,ground,sites}=await loadBlock('hatillo',Object.keys(owners))
const civic=district.buildings[0],{hatillo}=sites
const court=hatillo.plan.features[civic.inner].p
const grid=JSON.parse(readFileSync('public/relief/grid.json'))
const records=Object.values(sites).flatMap(m=>m.records)
const registered=new Set(records.map(r=>r.url))

test('Hatillo | three sites own the dated OSM geometry and no second copy appears',()=>{
  assert.equal(district.issue,18)
  assert.equal(district.tile,'-1_-1')
  const refs={...district.ways,...district.relations}
  for(const [id,[main,upper,base,n,k]] of Object.entries(owners)){
    const m=sites[id],{plan}=m
    assert.equal(plan.title,refs[main].tags.name)
    assert.equal(plan.package,'C1')
    assert.deepEqual([plan.baseFeature,plan.towerFeature??null,plan.podiumFeature??null],[main,upper,base])
    assert.deepEqual(m.replaces,[main])
    assert.deepEqual(m.coveredParts??[],upper?[upper,base]:[])
    assert.equal(buildings.filter(([w])=>w===main).length,1)
    for(const w of [main,upper,base].filter(Boolean)){
      assert.equal(all.filter(s=>s.replaces.includes(w)||s.coveredParts?.includes(w)).length,1)
      assert.equal(+refs[w].tags['building:levels'],w===base?k:n)
      assert.equal(refs[w].tags.height,undefined)
      assert.equal(plan.features[w].t['building:levels'],refs[w].tags['building:levels'])
    }
    assert.equal(m.heightBasis,'Model estimate')
    assert.deepEqual([plan.design.levels,plan.design.podiumLevels],[n,k])
    assert.ok(m.records.some(r=>r.sha256===district.source.sha256))
    for(const [key,f] of Object.entries(plan.features)){
      const r=refs[key]
      assert.equal(f.v,r.version)
      assert.equal(f.date,r.timestamp_utc.slice(0,10))
      assert.equal(f.url,r.history_url)
      assert.ok(m.sources.includes(f.url))
      assert.ok(m.records.some(record=>record.url===f.url&&record.license==='ODbL-1.0'))
      if(r.members){assert.deepEqual(f.members,r.members);continue}
      assert.deepEqual(f.nodes.map(n=>'n'+n),r.nodes)
      assert.equal(f.p.length,r.vertices_xz_m.length)
      f.p.forEach((p,i)=>p.forEach((v,j)=>close(v,r.vertices_xz_m[i][j],.000051)))
    }
  }
})

test('Hatillo | the town hall and theatre are distinct points in one municipal building',()=>{
  const {features}=hatillo.plan
  assert.equal(hatillo.plan.outerWay,civic.outer)
  assert.equal(hatillo.plan.courtyardWay,civic.inner)
  assert.deepEqual(features[civic.outline].members,[[civic.outer,'outer'],[civic.inner,'inner']])
  assert.deepEqual(features[civic.base].members,[['w1568890541','outer'],[civic.inner,'inner']])
  assert.deepEqual(new Set(features.w1568890541.nodes),new Set(features[civic.outer].nodes))
  assert.equal(civic.courtyard_m2,80.9133)
  assert.equal(civic.upper_to_courtyard_m,8.8925)
  assert.equal(civic.area_m2,5932.9579)
  for(const [key,kind,upper] of [['n14403879932','townhall',true],['n14431104301','theatre',false]]){
    const p=civic.points[key]
    assert.equal(p.tags.amenity,kind)
    assert.ok(inside(...p.xz_m,features[civic.outer].p))
    assert.ok(!inside(...p.xz_m,court))
    assert.equal(inside(...p.xz_m,features[civic.upper].p),upper)
    assert.ok(registered.has(p.history_url))
  }
})

test('Hatillo | three sets of credit records distinguish verified map and photo evidence',()=>{
  assert.ok(records.every(r=>r.verified&&['ODbL-1.0','CC-BY-SA-4.0'].includes(r.license)))
  const photos=records.filter(r=>r.license==='CC-BY-SA-4.0')
  assert.equal(photos.length,2)
  assert.deepEqual(photos.map(p=>new URL(p.url).searchParams.get('oldid')),['916507687','788144385'])
  assert.deepEqual(photos.map(p=>p.sha256),[
    '3fb3babdd2addbdb19ebf3e3bd8ed6b8a79c25fccd59e0f64f66d511b1eb4750',
    '5a583795accef4f23192c5c7c3e6efda3463ffd3061fdcd07fad7dd0c2af34f9'
  ])
  for(const r of photos){
    assert.equal(r.creator,'Nacionpty507pan')
    assert.match(r.modifications,/observations only/i)
  }
})

test('Hatillo | keep the 30 junctions and one gate distinct over the six selected ways',()=>{
  const nodes=district.street_nodes,others=district.connecting_ways
  assert.equal(Object.keys(nodes).length,31)
  assert.equal(Object.keys(others).length,32)
  for(const r of Object.values({...district.ways,...others}))assert.ok(registered.has(r.history_url))
  const touched=new Set()
  for(const [id,p] of Object.entries(nodes)){
    if(p.tags.highway||p.tags.barrier)assert.ok(registered.has(p.history_url))
    assert.ok(p.ways.length>1||id==='n14290807181')
    for(const ref of p.ways) {
      const way=district.ways[ref]
      if(!way){assert.ok(others[ref]);touched.add(ref);continue}
      assert.deepEqual(way.vertices_xz_m[way.nodes.indexOf(id)],p.xz_m)
    }
  }
  assert.deepEqual(touched,new Set(Object.keys(others)))
  assert.equal(nodes.n317441292.tags.highway,'traffic_signals')
  assert.equal(nodes.n3903298865.tags.highway,'traffic_signals')
  assert.equal(nodes.n14290807181.tags.barrier,'gate')
  assert.deepEqual(nodes.n14290807181.ways,['w1309108770'])
})

for(const [id,[main,tower]] of Object.entries(owners)){
  const m=sites[id],{design:d,features,terrain}=m.plan
  const outer=m.plan.outerWay??main
  checkTiers(id,m,ground,outer,tower,tower?[court]:[])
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

// Clip every projected triangle against the four straight courtyard walls.
// An 8 mm inset tolerates the centimetre rounding on the two lighter meshes.
function clipsCourt(triangle) {
  let poly=triangle
  const center=[0,1].map(j=>court.slice(1).reduce((n,p)=>n+p[j]/4,0))
  for(let i=1;i<court.length;i++){
    const [x,z]=court[i-1],[a,b]=court[i]
    const len=Math.hypot(a-x,b-z)
    const side=([u,v])=>((u-x)*(b-z)-(v-z)*(a-x))/len
    const sign=Math.sign(side(center)),gap=p=>sign*side(p)-.008
    const kept=[]
    for(let j=0;j<poly.length;j++){
      const p=poly[j],q=poly[(j+1)%poly.length],s=gap(p),t=gap(q)
      if(s>0)kept.push(p)
      if((s>0)!==(t>0))kept.push(p.map((v,k)=>v+(q[k]-v)*s/(s-t)))
    }
    if(!kept.length)return false
    poly=kept
  }
  return true
}

for(const [lod,o] of hatillo.levels.entries()){
  test('Hatillo tier '+lod+' | the mapped courtyard stays open at all heights',()=>{
    const v=new T.Vector3()
    let checked=0
    o.traverse(child=>{
      if(!child.isMesh)return
      const g=child.geometry,p=g.attributes.position
      for(let i=0;i<(g.index?.count??p.count);i+=3){
        const tri=[i,i+1,i+2].map(j=>{
          v.fromBufferAttribute(p,g.index?g.index.getX(j):j).applyMatrix4(child.matrixWorld)
          return [v.x,v.z]
        })
        assert.ok(!clipsCourt(tri),'Courtyard intrusion at '+tri)
        checked++
      }
    })
    assert.ok(checked>0)
    const [cx,cz]=[0,1].map(k=>court.slice(1).reduce((v,p)=>v+p[k]/4,0))
    for(let i=1;i<court.length;i++){
      const x=(court[i][0]+court[i-1][0])/2-cx,z=(court[i][1]+court[i-1][1])/2-cz
      const from=new T.Vector3(cx,hatillo.groundM+11,cz)
      const dir=new T.Vector3(x,0,z).normalize()
      const hits=new T.Raycaster(from,dir).intersectObject(o,true)
      assert.ok(hits.length,'Missing courtyard wall '+i)
      close(hits[0].distance,Math.hypot(x,z),.94)
    }
  })
  test('Hatillo tier '+lod+' | a clear horizontal opening runs under the bridge',()=>{
    const {passage,levels,podiumHeightM,heightM}=hatillo.plan.design
    const {centerXZ:[x,z],axisXZ:[dx,dz],bottomM,topM,widthM}=passage
    assert.equal(levels,12)
    assert.equal(passage.estimated,true)
    close(Math.hypot(dx,dz),1,.00001)
    close(bottomM,podiumHeightM)
    assert.ok(widthM>6&&topM-bottomM>18&&topM<heightM-2)
    const midY=hatillo.groundM+(bottomM+topM)/2
    for(const sign of [-1,1]){
      const side=new T.Vector3(-dz*sign,0,dx*sign)
      const hits=new T.Raycaster(new T.Vector3(x,midY,z),side).intersectObject(o,true)
      assert.ok(hits.length,'Missing wall beside the opening')
      close(hits[0].distance,widthM/2,.68)
    }
    for(const offset of [-.3,0,.3]){
      const a=x-offset*dz*widthM,b=z+offset*dx*widthM
      for(const sign of [-1,1]) {
        const shaft=hatillo.plan.features[civic.upper].p
        assert.ok(!inside(a+sign*23*dx,b+sign*23*dz,shaft))
      }
      const up=new T.Raycaster(new T.Vector3(a,midY,b),new T.Vector3(0,1,0))
      const ceiling=up.intersectObject(o,true)
      assert.ok(ceiling.length,'Missing underside of the top floor')
      close(ceiling[0].point.y-hatillo.groundM,topM,.01)
      close(at(o,a,b,hatillo.groundM+topM-.05)-hatillo.groundM,bottomM,.01)
      assert.ok(at(o,a,b)>hatillo.groundM+topM+1)
      for(const f of [.12,.45,.85]){
        const h=hatillo.groundM+bottomM+f*(topM-bottomM)
        const ray=new T.Raycaster(new T.Vector3(a-23*dx,h,b-23*dz),new T.Vector3(dx,0,dz),0,46)
        assert.equal(ray.intersectObject(o,true).length,0,'Blocked passage at '+[a,b,h])
      }
    }
  })
}
