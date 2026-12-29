// SPDX-License-Identifier: CC0-1.0
// Map coordinates © OpenStreetMap contributors, ODbL 1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Vector3} from 'three'
import {mexicoTrees} from '../src/mexico_trees.js'
import {loadBlock,checkTiers,checkOutlines,checkLanding,edgeClearance,signedClearance} from './block_checks.mjs'
import {at,close} from './model_checks.mjs'

const owners={
  dunas:['w1572284577',5,[]],
  cancun:['w1572284578',3,[]],
  mexico:['w1572284583',5,[]]
}
const block=await loadBlock('ecuadoroeste',[...Object.keys(owners),'ecuadoroeste'])
const {district,ground,sites}=block
const {ways,street_nodes:nodes,trees,contacts}=district
const {roads}=JSON.parse(readFileSync('public/city/-1_0.json'))
const median=sites.ecuadoroeste,design=median.plan.design

test('Avenida Ecuador | three roofs with no mapped subdivisions or tagged doors',()=>{
  assert.deepEqual([district.package,district.tile,district.issue,district.checkpoint],['C1','-1_0',18,45])
  checkOutlines(block,owners)
  assert.equal(Object.keys(district.buildings).length,3)
  for(const [key,[id,n]] of Object.entries(owners)){
    const row=district.buildings[id]
    assert.equal(row.levels,n)
    assert.deepEqual(row.parts_m2,{})
    assert.deepEqual(row.entrance_tags_on_outline,{})
    assert.deepEqual(row.footway_connections,[])
    assert.equal(sites[key].plan.design.entrance.estimated,true)
  }
})

test('Avenida Ecuador | versioned street, building and tree sources and six separate photo credits',()=>{
  const records=Object.values(sites).flatMap(s=>s.records)
  const urls=new Set(records.map(r=>r.url))
  for(const row of Object.values({...ways,...district.connecting_ways,...nodes,...trees})){
    assert.ok(urls.has(row.history_url))
  }
  assert.ok(records.every(r=>r.verified))
  const pics=records.filter(r=>r.url.startsWith('https://commons.wikimedia.org/'))
  assert.equal(pics.length,6)
  assert.equal(new Set(pics.map(r=>r.sha256)).size,6)
  for(const r of pics){
    assert.ok(r.url.includes('&oldid=')&&/^[a-f0-9]{64}$/.test(r.sha256))
    assert.deepEqual([r.creator,r.license],['edward','CC-BY-SA-4.0'])
    assert.ok(r.attribution.includes('pKey='+r.title.match(/Mapillary \((\d+),/)[1]+'&focus=photo'))
    assert.ok(median.sources.includes(r.url))
  }
})

test('Las Dunas | 27.41 m boundary on one side and only one shared corner on the other',()=>{
  const {shared_edge:e}=contacts
  const dunas=ways.w1572284577,cancun=ways.w1572284578,mexico=ways.w1572284583
  assert.deepEqual([e.from,e.to,e.nodes],['w1572284577','w1572284578',['n14323841445','n14323841451']])
  const common=(a,b)=>[...new Set(a.nodes.filter(n=>b.nodes.includes(n)))]
  assert.deepEqual(common(dunas,cancun),e.nodes)
  assert.deepEqual(common(dunas,mexico),[contacts.dunas_mexico_point])
  assert.equal(contacts.dunas_mexico_point,'n14323841448')
  assert.deepEqual(common(cancun,mexico),[])
  close(contacts.cancun_mexico_gap_m,3.1384,.0001)
  const [a,b]=e.nodes.map(n=>dunas.vertices_xz_m[dunas.nodes.indexOf(n)])
  close(Math.hypot(a[0]-b[0],a[1]-b[1]),e.length_m,.0001)
  close(e.length_m,27.4087,.0001)
  for(const [site,sign] of [[sites.dunas,-1],[sites.cancun,1]]){
    for(const o of site.levels){
      const inset=edgeClearance(o,a,b,sign)
      assert.ok(inset>=.025&&inset<=.21,site.id+' inset '+inset)
    }
    assert.ok(signedClearance(...site.plan.design.entrance.xz,
      (site===sites.dunas?cancun:dunas).vertices_xz_m)<-.5)
  }
})

for(const [id,[main]] of Object.entries(owners)){
  checkTiers(id,sites[id],ground,main)
  checkLanding(sites[id],ground,main)
}

test('México | retain every OSM tree point separately from any verge offset',()=>{
  assert.equal(Object.keys(trees).length,15)
  assert.deepEqual(mexicoTrees.map(t=>'n'+t[0]),Object.keys(trees))
  const offsets=[]
  for(const [n,xz,,,,,,,display] of mexicoTrees){
    const row=trees['n'+n]
    assert.deepEqual(row.tags,{natural:'tree'})
    xz.forEach((v,i)=>close(v,row.xz_m[i],.000051))
    if(display)offsets.push([n,+Math.hypot(...xz.map((v,i)=>v-display[i])).toFixed(2)])
  }
  assert.deepEqual(offsets,[[6545724538,2.11],[6545724549,.18],[6545724550,.24]])
  const {axis_distance_m:dist,nearest_audited_axis:axis}=trees.n6545724538
  assert.equal(axis,'w28878225')
  close(dist,2.6718,.0001)
  assert.ok(dist<roads.find(r=>r[0]===28878225)[1]/2)
})

const pair=['w380227014','w384060298']
test('Ecuador Oeste | preserve both full one-way axes and all access nodes',()=>{
  assert.ok(median.terrainFollowing)
  assert.deepEqual(median.replaces,[])
  assert.deepEqual(median.suppressedRoads,[])
  assert.deepEqual(Object.keys(median.plan.features),pair)
  for(const id of pair){
    const f=median.plan.features[id],w=ways[id]
    assert.equal(f.url,w.history_url)
    assert.deepEqual(f.nodes.map(n=>'n'+n),w.nodes)
    assert.deepEqual(f.t,w.tags)
    assert.deepEqual([w.tags.oneway,w.tags.lanes],['yes','1'])
    assert.equal(f.p.length,w.nodes.length)
    f.p.forEach((p,i)=>p.forEach((v,j)=>close(v,w.vertices_xz_m[i][j],.000051)))
  }
  assert.deepEqual(nodes.n14430843870.ways,['w384060298','w1586454196'])
  assert.equal(nodes.n14430784764.tags.access,'permissive')
  for(const n of ['n3835739959','n3835739960'])assert.equal(nodes[n].tags.access,'private')
})

function axisGap([x,z],[[a,b],[c,d]]){
  return Math.abs((x-a)*(d-b)-(z-b)*(c-a))/Math.hypot(c-a,d-b)
}

test('Ecuador Oeste | the kerb fits the displayed road gap and tapers at the narrow end',()=>{
  const {ringXZ:ring,displayedSegmentsXZ:axes,stationsM:stations}=design
  assert.equal(axes.length,2)
  for(const [i,id] of pair.entries()){
    const [,width,,coords]=roads.find(r=>r[0]===+id.slice(1))
    assert.equal(width,7)
    for(const p of axes[i])assert.ok(coords.some(q=>q[0]===p[0]&&q[1]===p[1]))
    for(const p of ring)assert.ok(axisGap(p,axes[i])>4.05)
  }
  assert.ok(stations[0][1]<.06&&stations.at(-1)[0]>41)
  assert.deepEqual(ring[0],ring.at(-1))
  assert.equal(design.palms.length,4)
  assert.equal(design.hedges.length,6)
  for(const p of design.palms){
    assert.ok(signedClearance(...p.xz,ring)>p.rootRadiusM)
    close(p.gradeM,ground(...p.xz),.0001)
  }
})

for(const [lod,level] of ['far','mid','near'].entries()){
  test('Ecuador Oeste '+level+' | buried roots, clear travel lanes and four separate crowns',()=>{
    const o=median.levels[lod],v=new Vector3()
    const axes=design.displayedSegmentsXZ
    let low=Infinity,high=-Infinity,seen=0
    o.traverse(child=>{
      if(!child.isMesh)return
      const attr=child.geometry.attributes.position
      for(let i=0;i<attr.count;i++){
        v.fromBufferAttribute(attr,i).applyMatrix4(child.matrixWorld)
        const h=v.y-ground(v.x,v.z)
        low=Math.min(low,h)
        high=Math.max(high,h)
        if(h<5.2){
          for(const line of axes)assert.ok(axisGap([v.x,v.z],line)>4.02)
          seen++
        }
      }
    })
    assert.ok(low<.425&&low>=-.55&&high>12&&high<17&&seen>30,[low,high,seen].join(' '))
    // Sample the neck of each bowed trunk, then test the surrounding canopy.
    // The trunk root and crown centre can be 38 cm apart along the median.
    const a=design.palms[0].xz,b=design.palms.at(-1).xz
    const length=Math.hypot(b[0]-a[0],b[1]-a[1])
    for(const palm of design.palms){
      const bow=.38*Math.cos(2*palm.phase)
      const [x,z]=palm.xz.map((v,i)=>v+bow*(b[i]-a[i])/length)
      const h=at(o,x,z)-palm.gradeM-.54
      assert.ok(h>=palm.crownM-.01&&h<=palm.heightM+.01,'palm '+palm.stationM+' '+h)
      let leaves=0
      for(let j=0;j<36;j++){
        const t=j*Math.PI/18
        const y=at(o,x+1.6*Math.cos(t),z+1.6*Math.sin(t))
        if(y>palm.gradeM+palm.crownM-1.6)leaves++
      }
      assert.ok(leaves>=10,'fronds at '+palm.stationM+' hit '+leaves+'/36')
    }
  })
}
