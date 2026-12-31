// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import test from 'node:test'
import {districtTile,addCentro} from '../src/centro.js'
import {read} from './credit_inventory.mjs'
import {tileMeshes} from '../src/geometry.js'
import {checkCapture} from './mapillary_capture.mjs'

const {sites,photos}=read('evidence/studies/cincuentenario.json')
const route=read('evidence/routes/cincuentenario.json')
const ledger=read('models/frontages.json')
const batch=read('public/frontages/1_-2.json')
const owners=read('models/block_views.json')
const keys=Object.keys(sites).sort()

test('the Cincuentenario reference drive is ordered and Dovle Selva is a separate spur',()=>{
  assert.equal(route.stops.length,27)
  assert.equal(route.ways.length,21)
  assert.equal(route.metres,3680)
  assert.equal(route.spur.captureId,'1691000248796785')
  assert(!route.stops.some(p=>p.captureId===route.spur.captureId))
  let last=-1
  for(const shot of route.stops){
    assert(shot.metre>last&&shot.metre<=route.metres)
    last=shot.metre
  }
  for(const p of [...route.stops,route.spur,...photos]){
    assert(p.verified)
    checkCapture(p)
  }
  assert.equal(new Set(photos.map(p=>p.sha256)).size,photos.length)
  for(const p of photos){
    assert(p.observations.length>24)
    assert(p.appliesTo.length&&p.appliesTo.every(id=>sites[id]))
  }
})

test('estimated envelopes stream once, retain their actual OSM anchors and count no invented levels',async()=>{
  assert.deepEqual(keys,['coco-dovle','coco-next','coco-wellness','n6642217885','w1324578191'])
  const loads=[]
  const load=p=>{loads.push(p);return read('public/'+p)}
  await districtTile('1_-1',load)
  assert(!loads.some(p=>p.startsWith('frontages/')))
  const tile=await districtTile('1_-2',load)
  assert.equal(loads.filter(p=>p.startsWith('frontages/')).length,1)
  const survey=new Set(read('public/city/1_-2.json').buildings.map(([id])=>id))
  const hash=createHash('sha256').update(readFileSync('public/frontages/1_-2.json')).digest('hex')
  assert.equal(hash,ledger.tiles['1_-2'].sha256)
  assert.deepEqual(Object.keys(batch).sort(),keys)
  const records=[]
  const points=[]
  const drawing={position:points,bases:[],plain:[],courses:[],records,
    triangle:(...p)=>points.push(...p.flat()),quad:(a,b,c,d)=>points.push(...a,...b,...c,...a,...c,...d)}
  for(const id of keys){
    const model=tile[id],s=sites[id],m=ledger.sites[id]
    assert(!survey.has(id))
    assert.equal(owners[id].owner,'frontages')
    assert.deepEqual(model,batch[id])
    assert.equal(model.reference,s.anchor)
    assert.equal(m.reference,s.anchor)
    assert.equal(m.version,s.version)
    if(id.startsWith('coco-'))assert(route.ways.some(w=>w.id===s.anchor&&w.version===s.version))
    assert.equal(m.study.basis,'visual estimate')
    assert.equal(m.levels,null)
    assert.equal(m.peak,s.estimate)
    assert.equal(model.groups.length,1)
    assert.equal(model.groups[0][4],null)
    assert.equal(model.groups[0][5],model.faces.length)
    assert(model.vertices.every(p=>p.every(Number.isInteger)))
    assert(Math.min(...model.vertices.map(p=>p[2]))<=-39)
    assert.equal(Math.max(...model.vertices.map(p=>p[2])),Math.round(s.estimate*100))
    assert(model.faces.length>(s.profile==='worksite'?200:1000))
    assert(photos.filter(p=>p.appliesTo.includes(id)).length>=4,id)
    addCentro(drawing,id,model)
    assert.equal(records.at(-1).children[0].reference,s.anchor)
    assert.equal(records.at(-1).children[0].parent,id)
    assert.equal(records.at(-1).end,points.length/9)
  }
  assert.equal(records.length,keys.length)
  assert.equal(drawing.bases.length,points.length/3)
  assert(points.every(Number.isFinite))
  assert(batch['coco-next'].center[1]<batch['coco-wellness'].center[1])
  assert(batch.n6642217885.center[1]>tile.w385888311.center[1])
  assert.equal(tile.w1278237421.groups[0][2],'worksite estimate')
})

test('full district draws the five additional meshes once beside existing landmarks',async()=>{
  const centro=await districtTile('1_-2',p=>read('public/'+p))
  const buildings=read('public/city/1_-2.json').buildings.filter(([id])=>centro[id])
  const [,mesh]=tileMeshes({roads:[],land:[],green:[],water:[],buildings,centro},new Set())
  const records=mesh.userData.records
  assert.equal(records.length,buildings.length+keys.length)
  assert.equal(new Set(records.map(r=>r.ref)).size,records.length)
  assert.deepEqual(records.filter(r=>r.reference).map(r=>r.ref).sort(),keys)
  assert.equal(records.at(-1).end*3,mesh.geometry.attributes.position.count)
  assert.throws(()=>tileMeshes({roads:[],buildings:[['n6642217885',12,'type',[]]],centro},new Set()),
    /New outline replaces frontage/)
})

test('the supplemental GLB embeds local IDs and references without external images',()=>{
  const bytes=readFileSync('models/studies/cincuentenario.glb')
  assert.equal(bytes.toString('utf8',0,4),'glTF')
  assert.equal(bytes.readUInt32LE(8),bytes.length)
  const model=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)))
  assert(!model.images&&model.buffers.every(p=>!p.uri))
  const seen=[]
  for(const n of model.nodes.filter(n=>n.mesh!=null)){
    const {local_id:id,osm}=n.extras
    assert.equal(sites[id].anchor,osm)
    seen.push(id)
  }
  assert.deepEqual(seen.sort(),keys)
})
