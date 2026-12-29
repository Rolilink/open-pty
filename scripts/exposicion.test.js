import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import {sample,at,close,plotHeights,shapeStats} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{const b=readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const district=read('models/skyline/exposicion-audit.json')
const tiles=district.tiles.map(k=>read('public/city/'+k+'.json'))
const roads=tiles.flatMap(t=>t.roads)
const buildings=tiles.flatMap(t=>t.buildings)
const all=nativeSites()
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const suppressed=new Set(all.flatMap(m=>m.suppressedRoads??[]))
const far=read('models/far.json')
const sites={}
for(const id of ['espana','gobernacion','artes','porras','glorieta']) {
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
const park=sites.porras
const {features,walks}=park.plan
const approaches=district.crossing_approaches
const shape=id=>roads.find(([n])=>n===Number(id.slice(1)))
function roadMesh(ids) {
  const selected=roads.filter(([n])=>ids.includes('w'+n))
  const [mesh]=tileMeshes({...tiles[0],roads:selected,green:[],water:[],land:[],buildings:[]},replaced,ground,suppressed)
  return mesh
}

test('the five source registers pin each mapped feature, DEM and six individual photo grants',()=>{
  const grid=read('public/relief/grid.json')
  const revisions=[]
  for(const m of Object.values(sites)) {
    const {plan,records}=m
    assert.equal(plan.package,'C1')
    assert.deepEqual([m.x,m.z],plan.base)
    assert.equal(m.heightBasis,'Model estimate')
    assert.ok(records.every(r=>r.verified))
    assert.ok(records.some(r=>r.sha256===district.source.sha256 && r.license==='ODbL-1.0'))
    assert.equal(plan.terrain.gridSha256??plan.terrain.sha256,grid.sha256)
    assert.equal(plan.terrain.license,grid.license)
    assert.equal(plan.terrain.credit,grid.credit)
    for(const [key,f] of Object.entries(plan.features)) {
      const kind={w:'way',n:'node',r:'relation'}[key[0]]
      const expected='https://www.openstreetmap.org/'+kind+'/'+key.slice(1)+'/history/'+f.v
      const row=records.find(r=>r.url===expected)
      assert.equal(row?.license,'ODbL-1.0',key)
      assert.equal(row.date,f.date)
      assert.equal(f.url,expected)
    }
    for(const r of records.filter(r=>r.url.includes('commons.wikimedia.org'))) {
      const ver=r.license.split('-').at(-1)
      assert.match(r.license,/^CC-BY-SA-[34]\.0$/)
      assert.equal(r.licenseUrl,'https://creativecommons.org/licenses/by-sa/'+ver+'/')
      assert.ok(r.attribution.includes(r.creator) && r.attribution.includes(r.licenseUrl))
      assert.match(r.sha1,/^[a-f0-9]{40}$/)
      assert.match(r.sha256,/^[a-f0-9]{64}$/)
      revisions.push([plan.id,Number(new URL(r.url).searchParams.get('oldid'))])
    }
  }
  assert.deepEqual(revisions,[
    ['espana',1230013821],['gobernacion',1247895133],
    ['artes',1225038491],['artes',1247354052],
    ['porras',1230468853],['porras',1247713743]
  ])
})

test('the block audit distinguishes buildings from parts and preserves evidence gaps',()=>{
  assert.equal(district.issue,18)
  assert.deepEqual(district.tiles,['-1_-1','-1_0'])
  assert.equal(district.building_radius_m,32)
  assert.equal(district.buildings.length,12)
  assert.equal(district.excluded_building_parts.length,3)
  assert.deepEqual(district.buildings.filter(b=>!b['building:levels']).map(b=>b.way),['w698721737'])
  const pavilion=district.buildings.find(b=>b.way==='w611272755')
  assert.deepEqual(pavilion.entrances,{n14374545394:'main'})
  assert.deepEqual(district.entrance_footways.n14374545394,[])
  assert.deepEqual(district.entrance_footways.n14300169529,['w1569787857'])
  assert.deepEqual(district.main_entry.via_approaches,['w1569787855','w1569787856'])
  for(const {way,version} of district.buildings) {
    assert.ok(!district.excluded_building_parts.includes(way))
    assert.ok(district.osm_history[way].endsWith('/history/'+version))
  }
})

test('four buildings replace one matching outline each on sloping land',()=>{
  for(const [id,key,n] of [['espana','w157402115',2],['gobernacion','w1283072522',3],['artes','w255532416',3],['glorieta','w1569539368',1]]) {
    const m=sites[id],d=m.plan.design,w=m.plan.features[key]
    assert.deepEqual(m.replaces,[key])
    assert.equal(all.filter(s=>s.replaces.includes(key)).length,1)
    assert.equal(buildings.filter(([k])=>k===key).length,1)
    assert.equal(Number(w.t['building:levels']),n)
    assert.equal(w.t.height,undefined)
    const [low,high]=plotHeights(w.p,ground)
    close(low-m.groundM,d.baseBelowMinimumM,.00001)
    assert.equal(Math.ceil((high-m.groundM)*100)/100,d.foundationDepthM)
    assert.equal(m.foundationDepthM,d.foundationDepthM)
    assert.equal(m.heightM,d.heightM)
  }
})

test('the circular building retains its mapped tiled cone and descriptive label',()=>{
  const {plan,records}=sites.glorieta
  const {t,p}=plan.features.w1569539368
  assert.equal(p.length,13)
  assert.deepEqual(p[0],p.at(-1))
  assert.equal(t['roof:shape'],'cone')
  assert.equal(t['roof:material'],'roof_tiles')
  assert.equal(t['roof:colour'],'#a0522d')
  assert.equal(t['building:architecture'],'neoclassicism')
  assert.ok(records.every(r=>r.license==='ODbL-1.0'))
})

test('only the six internal road strips are replaced and all eight lawns remain clear of the paving',()=>{
  assert.deepEqual(park.replaces,[])
  assert.equal(park.terrainFollowing,true)
  const holes=features[district.paving.relation].members.filter(([,role])=>role==='inner').map(([id])=>id)
  const paired=district.lawns.map(g=>g.paired_paving_hole).filter(Boolean)
  assert.equal(district.lawns.length,8)
  assert.ok(district.lawns.every(g=>g.paving_overlap_m2===0))
  assert.equal(holes.length,4)
  assert.deepEqual(holes.sort(),paired.sort())
  assert.deepEqual(walks,district.internal_footways.map(r=>r.way))
  assert.deepEqual(park.suppressedRoads,walks.map(k=>Number(k.slice(1))))
  assert.equal(walks.length,6)
  for(const key of walks)assert.ok(suppressed.has(shape(key)[0]))
  assert.deepEqual(approaches.map(r=>r.markings),['yes','unknown','unknown','unknown','unknown','no','no'])
  for(const a of approaches) {
    const f=features[a.way]
    for(const key of [a.way,a.road])assert.ok(!suppressed.has(shape(key)[0]))
    for(const key of [a.road,a.crossing_node])assert.ok(park.records.some(r=>r.url===district.osm_history[key]),key)
    assert.ok(f.nodes.includes(Number(a.crossing_node.slice(1))))
    assert.ok(walks.some(w=>features[w].nodes.includes(Number(a.park_end.slice(1)))))
    if(a.markings==='unknown')assert.deepEqual(a.onward_footways,[])
  }
})

test('eight crossing bars on Concordia and none on the two Calle 34 approaches',()=>{
  const c='w223218418',u='w179816301'
  for(const k of [c,u])assert.equal(shape(k)[3].length,2)
  const count=id=>roadMesh([id]).geometry.attributes.position.count/3
  assert.equal(count(c)-count(u),8*2)
  const w=features.w1323022995,p=w.p[w.nodes.indexOf(12242458359)]
  const [[x,z],[a,b]]=shape(c)[3],d=Math.hypot(a-x,b-z)
  const road=roadMesh([c])
  for(let j=0;j<8;j++) {
    const r=(j-3.5)*.84,u=p[0]-r*(b-z)/d,v=p[1]+r*(a-x)/d
    const paint=at(road,u,v)-ground(u,v)
    // Compare each stripe with the asphalt immediately beside its edge.
    for(const ds of [-.30,.30]) {
      const X=u-ds*(b-z)/d,Z=v+ds*(a-x)/d
      const asphalt=at(road,X,Z)-ground(X,Z)
      close(asphalt,.425,.006)
      close(paint-asphalt,.028,.006)
    }
  }
})

const links=roadMesh(approaches.map(a=>a.way))
const entrance=sites.espana.plan.design.entrance
const spur=shape(district.main_entry.spur)[3]
const ramp=roadMesh([district.main_entry.spur,district.main_entry.sidewalk])
const point=d=>entrance.axisXZ.map((x,i)=>x+d*entrance.inwardXZ[i])
for(const [lod,name] of ['far','mid','near'].entries()) {
  const surface=park.levels[lod]
  test(name+' | the five meshes stay within their full OSM rings',()=>{
    for(const m of Object.values(sites)) {
      const key=m.replaces[0]??district.park.way
      const n=shapeStats(m.levels[lod],m.plan.features[key].p,m.id,lod)
      assert.ok(n>0 && n<=[8000,16000,32000][lod])
    }
  })

  test(name+' | all six walks have a continuous surface on both sides of the tile seam',()=>{
    const sides=new Set()
    for(const k of walks)sample(features[k].p,(x,z)=>{
      const g=ground(x,z)
      sides.add(Math.sign(z))
      close(at(surface,x,z,g+1.6)-g,park.plan.design.pavingLiftM,.009)
    },1.2)
    assert.ok(sides.has(-1) && sides.has(1))
    for(const a of approaches) {
      const f=features[a.way]
      const [x,z]=f.p[f.nodes.indexOf(Number(a.park_end.slice(1)))]
      const g=ground(x,z)
      close(at(surface,x,z,g+1.6),at(links,x,z),.05)
    }
  })

  test(name+' | the mapped entrance reaches the recessed landing and two interior steps',()=>{
    const entry=sites.espana.levels[lod]
    assert.equal(spur.length,2)
    spur[0].forEach((x,i)=>close(x,entrance.axisXZ[i],.006))
    const lip=at(ramp,...point(-.04))
    close(lip,entrance.landingM,.018)
    for(let j=0;j<=30;j++)close(at(ramp,...point(-.04-2.24*j/30)),lip,.024)
    assert.equal(at(ramp,...point(.12)),undefined)
    for(const [d,steps] of [[.07,0],[1,0],[1.55,1],[2.2,2]]) {
      close(at(entry,...point(d),entrance.innerFloorM+.3),entrance.landingM+steps*entrance.stepRiseM,.006)
    }
  })
}
