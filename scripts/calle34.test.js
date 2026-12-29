// SPDX-License-Identifier: CC0-1.0
// Checked coordinates © OpenStreetMap contributors, ODbL 1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {calidoniaFurniture} from '../src/calidonia.js'
import {loadBlock,checkTiers,checkOutlines,checkLanding,signedClearance} from './block_checks.mjs'
import {at,close} from './model_checks.mjs'

const owners={
  maternidad:['w146800483',9,[]],
  nino:['w146800484',5,['w1583849108','w1583849109']],
  escuelapanama:['w146800482',2,[]],
  innfiniti:['w1572284574',15,['w1572284575','w1572284576']]
}
const block=await loadBlock('calle34',Object.keys(owners))
const {district,ground,sites}=block
const {ways,street_nodes:nodes}=district
const city=JSON.parse(readFileSync('public/city/-1_0.json'))
const records=Object.values(sites).flatMap(s=>s.records)
const urls=new Set(records.map(r=>r.url))

test('Calle 34 | every outline maps to one replacement and the elevated link stays separate',()=>{
  assert.deepEqual([district.package,district.tile,district.issue,district.checkpoint],['C1','-1_0',18,44])
  checkOutlines(block,owners)
  assert.equal(Object.keys(district.buildings).length,5)
  for(const [id,[main,n,parts]] of Object.entries(owners)){
    const row=district.buildings[main],p=sites[id].plan
    assert.equal(row.levels,n)
    assert.deepEqual(Object.keys(row.parts_m2),parts)
    if(parts.length){
      assert.deepEqual([p.towerFeature,p.podiumFeature],parts)
      close(Object.values(row.parts_m2).reduce((a,b)=>a+b,0),row.area_m2,.0002)
      assert.equal(+ways[parts[0]].tags['building:levels'],n)
      assert.equal(+ways[parts[1]].tags['building:levels'],p.design.podiumLevels)
    }
    assert.deepEqual(row.entrance_tags_on_outline,{})
  }
  assert.equal(ways.w146800483.tags['roof:shape'],'flat')
  assert.equal(ways.w146800482.tags.amenity,'school')
  assert.equal(block.all.some(m=>[...m.replaces,...(m.coveredParts??[])].includes('w913228418')),false)
})

test('Calle 34 | source histories cover the entire report and preserve individual image terms',()=>{
  for(const r of Object.values({...ways,...district.connecting_ways,...nodes}))assert.ok(urls.has(r.history_url))
  assert.ok(records.every(r=>r.verified))
  const pictures=records.filter(r=>r.url.startsWith('https://commons.wikimedia.org/'))
  assert.equal(pictures.length,8)
  assert.equal(pictures.filter(r=>r.creator==='Virpana'&&r.license==='CC0-1.0').length,2)
  assert.equal(pictures.filter(r=>r.creator==='edward'&&r.license==='CC-BY-SA-4.0').length,6)
  assert.equal(new Set(pictures.map(r=>r.sha256)).size,8)
  assert.ok(pictures.every(r=>r.url.includes('&oldid=')&&/^[a-f0-9]{64}$/.test(r.sha256)))
})

test('Hospital Maternidad | distinguish the footway contact, three street crossings and tagged entrance',()=>{
  const route=ways.w696991672
  assert.equal(route.tags.covered,'yes')
  assert.equal(route.nodes.length,9)
  assert.equal(route.nodes[0],'n6545724551')
  assert.equal(route.nodes.at(-1),'n14431580631')
  assert.equal(nodes[route.nodes[0]].tags.entrance,undefined)
  assert.equal(nodes[route.nodes.at(-1)].tags.entrance,'yes')
  assert.deepEqual(district.buildings.w146800483.footway_connections[0].shared_nodes,['n6545724551'])
  assert.deepEqual(route.nodes.filter(n=>nodes[n]?.ways.length>1),['n11403494729','n14431702397','n11403494730'])
  assert.deepEqual(nodes.n14431702397.ways,['w696991672','w1586631586'])
  assert.equal(nodes.n14431702397.tags.highway,'crossing')
  assert.equal(nodes.n14431702397.tags.crossing,undefined)
  assert.equal(Object.values(nodes).filter(n=>n.ways.length>1).length,57)
})

test('Hospital del Niño | the link lands only on the tall part and meets the other hospital across Calle 34',()=>{
  assert.deepEqual(district.link.contacts.map(r=>r.to),['w146800484','w913235077'])
  assert.deepEqual(district.link.contacts.map(r=>r.length_m),[5.1222,4.5662])
  for(const n of district.link.contacts[0].nodes){
    assert.ok(ways.w1583849108.nodes.includes(n))
    assert.ok(!ways.w1583849109.nodes.includes(n))
  }
  assert.deepEqual(district.link.street_axis_inside_m,{w265035155:4.8737})
  const {tags}=ways.w913228418
  assert.deepEqual([tags.layer,tags['building:min_level'],tags['building:levels']],['1','2','4'])
})

test('Calle 34 | full carriageway below the two elevated storeys, including a visible soffit',()=>{
  const buildings=city.buildings.filter(([id])=>id==='w913228418')
  const roads=city.roads.filter(([id])=>id===265035155)
  assert.equal(buildings.length,1)
  assert.equal(roads.length,1)
  const [street,link]=tileMeshes({buildings,roads},new Set(),ground)
  const [m]=link.userData.records
  assert.deepEqual([m.ref,m.levels,m.minimum,m.h],['w913228418',4,6.4,12.8])
  const ring=buildings[0][3][0]
  const h=ring.map(p=>ground(...p)),datum=(Math.min(...h)+Math.max(...h))/2
  const {position,baseY}=link.geometry.attributes
  assert.equal(position.count,3*m.end)
  for(let i=0;i<position.count;i++){
    const y=position.getY(i)
    close(y,baseY.getX(i),.00001)
    assert.ok(y>=datum+6.399&&y<=datum+12.801)
    assert.ok(signedClearance(position.getX(i),position.getZ(i),ways.w913228418.vertices_xz_m)>-.008)
  }
  const a=ways.w265035155.vertices_xz_m[7],b=ways.w265035155.vertices_xz_m[8]
  const theta=Math.atan2(b[1]-a[1],b[0]-a[0]),dx=Math.cos(theta),dz=Math.sin(theta)
  // Cross the carriageway at seven offsets. Every ray starts on the actual rendered road.
  let checks=0
  for(let side=-3;side<=3;side++)for(let i=-8;i<=8;i++){
    const x=-1414.8929+dx*i*.225-dz*side,z=141.3414+dz*i*.225+dx*side
    const y=at(street,x,z)
    assert.ok(Number.isFinite(y))
    const hit=new Raycaster(new Vector3(x,y,z),new Vector3(0,1,0)).intersectObject(link)[0]
    assert.ok(hit&&hit.distance>5.8)
    close(hit.point.y,datum+6.4,.001)
    close(at(link,x,z),datum+12.8,.001)
    checks++
  }
  assert.equal(checks,119)
})

test('Three gate stations | access is recorded separately from the estimated parked leaves',()=>{
  const fixtureNodes=['n12242506163','n14430784764','n14431702380']
  assert.deepEqual(fixtureNodes.map(n=>nodes[n].tags.access),['permissive','permissive',undefined])
  assert.deepEqual(fixtureNodes.map(n=>nodes[n].tags.barrier),['swing_gate','gate','gate'])
  for(const id of ['n3835739959','n3835739960'])assert.deepEqual(nodes[id].tags,{access:'private'})
  for(const n of fixtureNodes){
    const {ways:[way],xz_m:node}=nodes[n]
    const [id,width,,p]=city.roads.find(row=>row[0]===+way.slice(1))
    const axis=ways[way].vertices_xz_m
    const vertices=[]
    calidoniaFurniture({tint(){},quad(...q){vertices.push(...q)}},id,p,ground)
    assert.equal(vertices.length,80)
    const near=(x,z)=>Math.min(...axis.slice(1).map(([u,v],i)=>{
      const [a,b]=axis[i],r=u-a,s=v-b
      const t=Math.max(0,Math.min(1,((x-a)*r+(z-b)*s)/(r*r+s*s)))
      return Math.hypot(x-a-t*r,z-b-t*s)
    }))
    for(const [x,y,z] of vertices){
      assert.ok(near(x,z)>width/2+.08)
      assert.ok(Math.hypot(x-node[0],z-node[1])<6.2)
      assert.ok(y>=ground(x,z)-.02501&&y<ground(x,z)+1.35)
    }
    assert.ok(vertices.some(([x,y,z])=>Math.abs(y-ground(x,z)+.025)<.001))
  }
})

test('Hotel Innfiniti | three neighbours along the lower wing, none along the entrance bay',()=>{
  const p=sites.innfiniti.plan
  assert.deepEqual(district.hotel_contacts.map(f=>f.length_m),[10.068,25.8909,25.8896])
  const entrance=p.design.entrance.xz
  for(const {to,nodes:ends} of district.hotel_contacts){
    const ring=ways[to].vertices_xz_m
    assert.ok(signedClearance(...entrance,ring)<-4)
    for(const n of ends)assert.ok(ways.w1572284576.nodes.includes(n))
  }
})

// A uniform 2.5 m grid often misses two of the three narrow hotel ledges.
// Sample all three along the middle of each strip, and the top independently.
function hotelRoof(o,{plan:p,groundM}){
  const tower=p.features[p.towerFeature].p,base=p.features[p.baseFeature].p
  const low=p.features[p.podiumFeature].p
  const middle=[3,2,0,6].map((k,i)=>base[k].map((v,j)=>(v+tower[i][j])/2))
  const mix=(a,b,t)=>a.map((v,j)=>v+(b[j]-v)*t)
  for(let i=1;i<4;i++)for(let j=1;j<20;j++){
    const [x,z]=mix(middle[i-1],middle[i],j/20)
    assert.ok(signedClearance(x,z,low)>.22)
    close(at(o,x,z)-groundM,p.design.podiumHeightM,.006)
  }
  for(let i=1;i<12;i++)for(let j=1;j<15;j++){
    const a=mix(tower[0],tower[1],j/15),b=mix(tower[3],tower[2],j/15)
    const [x,z]=mix(a,b,i/12),h=at(o,x,z)-groundM
    assert.ok(signedClearance(x,z,tower)>.75)
    assert.ok(h>=p.design.heightM-3.01&&h<=p.design.heightM+.01)
  }
}

for(const [id,[main,,[tower]]] of Object.entries(owners)){
  const site=sites[id]
  checkTiers(id,site,ground,main,tower,[],id==='innfiniti'?hotelRoof:null)
  checkLanding(site,ground,main)
}

test('Seven service mouths | the pale ends stay under the asphalt on the displayed terrain',()=>{
  const joins=[
    [265035155,1,1586604056],[265035155,2,1586604062],[265035155,3,1586604063],
    [265035155,6,146798999],[265035155,7,1246878772],
    [28878225,1,1571457444],[28878225,2,1571457453]
  ]
  const mesh=id=>tileMeshes({roads:city.roads.filter(r=>r[0]===id),buildings:[]},new Set(),ground)[0]
  for(const [main,i,service] of joins){
    const street=mesh(main),drive=mesh(service)
    const [x,z]=ways['w'+main].vertices_xz_m[i]
    const [u,v]=ways['w'+main].vertices_xz_m[i+1]
    const theta=Math.atan2(v-z,u-x),dx=Math.cos(theta),dz=Math.sin(theta)
    let checks=0
    for(let a=-1.5;a<=1.5;a+=.5)for(let b=-3;b<=3;b+=.5){
      const px=x+a*dx-b*dz,pz=z+a*dz+b*dx
      const top=at(street,px,pz),other=at(drive,px,pz)
      if(other===undefined)continue
      assert.ok(top>other+.004&&top<other+.05,[service,px,pz,top-other].join(' '))
      checks++
    }
    assert.ok(checks>=40)
  }
})
