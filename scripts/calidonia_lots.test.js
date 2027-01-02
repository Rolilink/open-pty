// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {read} from './credit_inventory.mjs'

const area='calidonia'
const {sites,counts}=read('models/blocks/'+area+'.json')
const evidence=read('evidence/blocks/'+area+'.json')
const library=read('models/studies/'+area+'.sources.json')
const profiles=['mall','tower','landmark']
const studies=Object.keys(sites).filter(k=>profiles.includes(sites[k].observed?.profile))
const tiles=new Map()
function mesh(key){
  const {tile}=sites[key]
  if(!tiles.has(tile))tiles.set(tile,read('public/blocks/'+area+'/'+tile+'.json'))
  return tiles.get(tile)[key]
}

test('Calidonia finishes the smaller lots without repeating earlier buildings',()=>{
  const rows=Object.values(sites)
  assert.equal(rows.length,477)
  const {low,priorOther,priorTagged,heightLow,context}=counts.Calidonia
  assert.deepEqual([low,heightLow,context],[437,10,30])
  assert.equal(priorOther+priorTagged+rows.length,992)
  const earlier=read('models/blocks/centro.json').sites
  assert(Object.keys(sites).every(k=>!earlier[k]))
  assert.deepEqual(profiles.map(k=>rows.filter(r=>r.observed?.profile===k).length),[3,0,13])
  const views=Object.entries(read('models/block_views.json')).filter(([,v])=>v.area===area)
  assert.deepEqual(views.map(([key])=>key).sort(),studies.slice().sort())
  assert.equal(new Set(views.map(([,v])=>v.above)).size,16)
  assert(views.every(([,v])=>v.above.startsWith('C1-')))
  assert.equal(new Set(rows.map(r=>r.tile)).size,4)
})

test('the Blender study reuses all named meshes and only the photo records cited by those meshes',()=>{
  const file=readFileSync('models/studies/'+area+'.glb')
  assert.equal(file.toString('ascii',0,4),'glTF')
  const scene=JSON.parse(file.toString('utf8',20,20+file.readUInt32LE(12)))
  assert.deepEqual(scene.nodes.map(n=>n.extras.osm).sort(),studies.slice().sort())
  assert.equal(scene.meshes.length,studies.length)
  assert(!scene.images?.length&&!scene.buffers.some(b=>b.uri))
  assert.equal(new Set(evidence.photos.map(p=>p.captureId)).size,48)
  const refs=evidence.photos.filter(p=>p.appliesTo.some(k=>studies.includes(k)))
  const credited=library.filter(p=>p.captureId)
  assert.deepEqual(credited.map(p=>p.captureId).sort(),refs.map(p=>p.captureId).sort())
  for(const p of refs){
    const entry=credited.find(row=>row.captureId===p.captureId)
    assert(p.verified&&p.observations.length>25&&p.license==='CC-BY-SA-4.0')
    for(const k of ['creator','url','license'])assert.equal(entry[k],p[k])
  }
})

test('Jama has two mapped minarets with a separate estimated shell over the dome plan',()=>{
  const {groups,faces,vertices}=mesh('w179079736')
  assert.deepEqual(groups.filter(g=>g[2]==='height').map(g=>g.slice(0,2)),
    [['w1358418108',15],['w1358418109',15]])
  assert.deepEqual(groups.at(-1).slice(0,4),['w1568340815',9.14,'visual estimate',6.4])
  const dome=faces.slice(groups.at(-2)[5]).flatMap(([, ...v])=>v.map(i=>vertices[i][2]))
  assert.equal(Math.min(...dome),640)
  assert.equal(Math.max(...dome),914)
  assert(new Set(dome).size>9)
  assert.equal(sites.w179079736.peak,15)
})

test('station shelters leave a continuous clear passage along their long axis',()=>{
  // Approximate normal to a long side from each mapped footprint.
  for(const [key,angle] of [['w384048955',37],['w1323031714',152],
    ['w385869416',60],['w600887239',60]]){
    const a=angle*Math.PI/180
    const {faces,vertices}=mesh(key)
    const s=vertices.map(([x,z])=>x*Math.sin(a)+z*Math.cos(a))
    const center=(Math.max(...s)+Math.min(...s))/2
    let sides=0
    for(const [, ...v] of faces){
      const ys=v.map(i=>vertices[i][2])
      if(Math.max(...ys)<=22||Math.min(...ys)>=210)continue
      sides++
      const offsets=v.map(i=>s[i]-center)
      assert(Math.max(...offsets)<=-75||Math.min(...offsets)>=75,key+' blocks the passage')
    }
    assert(sides>20)
  }
})

test('all Calidonia buildings retain distinct faces after centimetre rounding',()=>{
  for(const id of Object.keys(sites)){
    const {faces,groups}=mesh(id)
    assert(faces.length>0&&groups.at(-1)[5]===faces.length)
    assert(faces.every(f=>f.length===4||f.length===5),id+' has a face outside the viewer format')
    const keys=faces.map(([, ...ids])=>ids.sort((a,b)=>a-b).join('/'))
    assert.equal(new Set(keys).size,faces.length,id)
  }
})

test('the street details survive the low-rise bake',()=>{
  // The museum cornice rises well above its wing without changing its two levels.
  const drum=mesh('w694574390')
  const ys=new Set(drum.vertices.map(v=>v[2]))
  for(const n of [527,597,632,640])assert(ys.has(n),'museum elevation '+n)
  const front=mesh('w387026454')
  const diagonals=front.faces.filter(([slot,...poly])=>{
    const heights=new Set(poly.map(i=>front.vertices[i][2]))
    return slot===11&&poly.length===4&&heights.size===4
  })
  assert(diagonals.length>=10,'retain the June 2026 diamond screen')
  const red=mesh('w387017526')
  const top=Math.max(...red.faces.filter(f=>f[0]===5).flatMap(([, ...f])=>f.map(i=>red.vertices[i][2])))
  assert.equal(top,495,'leave a deep pale wall above the red band')
})
