// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {centroTile} from '../src/centro.js'
import {releaseSites} from './check_sources.mjs'

const data=f=>JSON.parse(readFileSync(f))
const manifest=data('models/centro.json')
const {sites,tiles,nested,clipped}=manifest
const all=Object.entries(sites)
const byRef=new Map(releaseSites.flatMap(row=>row.replaces.map(ref=>[ref,row.id])))
const reserved=new Set([...coveredOutlines,...byRef.keys(),...releaseSites.flatMap(row=>row.coveredParts??[])])
const heights=all.filter(([,s])=>s.levels==null)
const count=fn=>all.filter(([,s])=>fn(s)).length

test('Centro uses one active owner for each selected six-level or height-only site',()=>{
  assert.equal(manifest.pin,data('public/city/manifest.json').sha256)
  assert.equal(manifest.license,'ODbL-1.0')
  assert.equal(Object.keys(tiles).length,18)
  assert.equal(all.length,972)
  assert.equal(count(s=>s.levels>=6),964)
  assert.equal(heights.length,8)
  assert.equal(count(s=>s.model),173)
  assert.equal(count(s=>!s.model),799)
  assert.equal(sites.w383703904.model,'ffbella')
  assert.equal(count(s=>s.balboa<=30 && s.model),30)
  assert.equal(sites.w146640746.model,'outlets')
  assert.deepEqual(sites.w146640746.parts,{w661594167:8})
  assert.equal(sites.w1307997344.model,'infante')
  assert.equal(sites.w1307997344.kind,'construction')
  assert.deepEqual(sites.w1307997344.parts,{w1574243705:1,w1574243706:1})
  assert.equal(count(s=>s.balboa<=30),30)
  assert.equal(Object.values(manifest.unknown).reduce((a,b)=>a+b),3739)
  assert.equal(Object.keys(manifest.boundaries).length,8)
  assert.equal(manifest.waterfrontReview.length,27)
  assert.equal(centroTile('-5_-2',()=>assert.fail('Unrelated tile requested')),null)
  for(const [ref,owner] of Object.entries(nested)){
    assert(coveredOutlines.includes(ref)&&!sites[ref]&&sites[owner])
  }
  for(const [part,ref] of Object.entries(clipped))assert(sites[ref].parts[part])
  for(const [ref,row] of all){
    assert(row.version>=1 && Object.values(manifest.boundaries).includes(row.district))
    assert.equal(row.model,byRef.get(ref)??null)
    if(!row.model)assert(!reserved.has(ref))
    assert(row.levels===null||Number.isInteger(row.levels)&&row.levels>5)
  }
  assert.equal(sites.w366748212.model,null,'Held Megapolis cannot return')
  assert.equal(sites.w366748212.peak,230)
})

for(const [key,tile] of Object.entries(tiles))test('Baked Blender faces, references and picking in '+key,()=>{
  const file=centroTile(key,path=>readFileSync('public/'+path))
  assert.equal(createHash('sha256').update(file).digest('hex'),tile.sha256)
  const centro=JSON.parse(file)
  const ids=Object.keys(centro)
  assert.equal(ids.length,tile.buildings)
  assert.deepEqual(ids,all.filter(([,s])=>s.tile===key&&!s.model).map(([ref])=>ref))
  const buildings=data('public/city/'+key+'.json').buildings.filter(([ref])=>centro[ref])
  assert.equal(buildings.length,ids.length)
  const [ground,blocks]=tileMeshes({roads:[],land:[],green:[],water:[],buildings,centro},reserved)
  const {position,normal,baseY,color}=blocks.geometry.attributes
  for(const attr of [position,normal,baseY,color]){
    assert.equal(attr.count,position.count)
    assert(attr.array.every(Number.isFinite))
  }
  assert.equal(position.count/3,tile.triangles)
  assert.equal(blocks.userData.records.length,tile.buildings)
  let start=0
  for(const record of blocks.userData.records){
    const {ref,end,children}=record
    const m=centro[ref],s=sites[ref]
    assert(record.centro&&end>start&&children.at(-1).end===end)
    assert.equal(m.groups.length,children.length)
    assert.equal(s.levels,record.levels)
    assert.equal(Math.max(...m.vertices.map(p=>p[2])),Math.round(s.peak*100))
    assert(Math.min(...m.vertices.map(p=>p[2]))<=-39)
    const highest=Math.max(...children.map(g=>g.levels||0))
    if(s.levels)assert.equal(highest,({r18586318:9,w1340639853:15})[ref]??s.levels,ref)
    else assert(children.some(g=>g.source==='height'&&g.h>=20))
    assert(m.faces.every(([i,...face])=>i<m.palette.length&&[3,4].includes(face.length)
      &&face.every(k=>k>=0&&k<m.vertices.length)&&new Set(face).size===face.length))
    assert(children.every(g=>g.parent===ref && (g.ref===ref || s.parts[g.ref])))
    assert(children.some(g=>g.end>start))
    for(let i=start*3;i<end*3;i++)assert(Math.abs(baseY.getX(i)-m.ground)<.001)
    start=end
  }
  assert.equal(start,tile.triangles)
  ground.geometry.dispose()
  blocks.geometry.dispose()
})
