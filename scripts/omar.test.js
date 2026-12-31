// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {nativePads} from '../src/metro.js'
import {sample,surfaces} from './cinta_probes.mjs'

const bytes=p=>Uint8Array.from(readFileSync(p)).buffer
const read=f=>JSON.parse(readFileSync(f))
const {features,regions}=read('models/skyline/omar.plan.json')
const sites=nativeSites()
const terrain=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(terrain,[])
const layers=[]
const far=read('models/far.json')
for(const level of ['near','mid','far']){
  const probes={}
  for(const id of Object.keys(regions)){
    const m=sites.find(s=>s.id===id)
    const obj=level==='near'?await loadSite(m,bytes(m.url)):
      silhouette(level==='mid'?read('public/'+id+'-mid.json'):far[id])
    obj.position.set(m.x,m.groundM,m.z)
    obj.updateMatrixWorld(true)
    probes[id]=surfaces([obj])
  }
  layers.push([level,probes])
}
const pathKeys=[...regions.omar.paths,...regions.omar.stairs]

test('Parque Omar keeps a pinned open source register for each model and one trail owner',()=>{
  const pin=read('public/city/manifest.json').sha256
  const photos=new Set()
  for(const [id,area]of Object.entries(regions)){
    const src=read('models/skyline/'+id+'.sources.json')
    const m=sites.find(s=>s.id===id)
    assert.equal(src[0].sha256,pin)
    assert.equal(m.featureRef,area.feature)
    for(const k of area.refs)
      assert.ok(src.some(s=>s.url.endsWith('/'+k.slice(1)+'/history/'+features[k].v)),k)
    for(const s of src)if(s.captureId||s.fileVersion)photos.add(s.sha256)
    assert.deepEqual(m.replaces,[])
  }
  const study=read('models/studies/omarskate.sources.json')
  for(const s of study)if(s.captureId)photos.add(s.sha256)
  assert.equal(photos.size,31)
  assert.equal(regions.omar.paths.length,48)
  assert.equal(regions.omar.stairs.length,3)
  for(const key of regions.omar.paths){
    const owners=sites.filter(s=>s.suppressedRoads.includes(+key.slice(1)))
    assert.deepEqual(owners.map(s=>s.id),['omar'])
  }
  assert.ok(sites.every(s=>!s.suppressedRoads.includes(1264218047)))
  assert.equal(features.w560133177.tags.artwork_type,'sculpture')
})

test('All 48 path centerlines and three stair runs have a surface and headroom at every distance',()=>{
  for(const [level,probes]of layers){
    let count=0
    for(const key of pathKeys){
      sample(features[key].points,(x,z)=>{
        const y=ground(x,z)
        const at=level+' '+key+' '+x+','+z
        const hits=probes.omar(x,z)
        assert.ok(hits.some(h=>h-y>.14&&h-y<.73),at)
        // Both face orientations catch a rail or overhanging equipment.
        for(const [site,probe]of Object.entries(probes)){
          assert.ok(probe(x,z,0).every(h=>h-y<=.84||h-y>=2.72),site+' across '+at)
        }
        count++
      },.4)
    }
    assert.ok(count>19000)
  }
})

test('Ten sports pads follow local levels and retain the tennis service building',()=>{
  const {pads}=read('models/skyline/omar.grades.json')
  assert.equal(pads.length,10)
  for(const [level,{omardeportes:sport}]of layers)for(const {key,ring,grade}of pads){
    const center=[0,1].map(j=>ring.reduce((s,p)=>s+p[j],0)/ring.length)
    const tennis=key==='w204080449'
    if(tennis)assert.equal(sport(...center,0).length,0)
    const points=tennis?[[1242.8,-3298.6],[1265.3,-3292.9]]:[center]
    for(const [x,z]of points){
      assert.ok(Math.abs(ground(x,z)-grade)<.077,key)
      assert.ok(sport(x,z).some(h=>Math.abs(h-grade-.229)<.027),level+' '+key)
    }
  }
})

test('Recorded trees, play clearings, entry apron and gate openings survive export',()=>{
  const trees=regions.omarbosque.woods.filter(k=>features[k].tags.natural==='tree')
  assert.equal(trees.length,11)
  const clearings=[[1265.92,-3028.34],[1220.67,-3226.28],[1257.36,-3207.9],
    [1190.21,-3218.05],[1169.18,-3289.58],[1194.55,-3185.19],[1084.45,-3232.79]]
  assert.equal(clearings.length,regions.omarjuegos.toys.length)
  for(const [level,{omarbosque:wood,omarjuegos:play}]of layers){
    for(const k of trees){
      const [p]=features[k].points
      assert.ok(Math.max(...wood(...p))-ground(...p)>6.3,level+' '+k)
    }
    for(const p of clearings)assert.ok(play(...p).some(h=>h-ground(...p)>.14))
    for(const k of regions.omarjuegos.boundary.filter(k=>k.startsWith('n'))){
      const [p]=features[k].points
      assert.equal(play(...p,0).length,0,k)
    }
    if(level!=='far')for(const p of [[1345,-3055],[1346,-3048],[1345,-3044],[1343,-3041]]){
      assert.ok(play(...p).some(h=>Math.abs(h-ground(...p)-.203)<.033))
    }
  }
})
