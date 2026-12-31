// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {read} from './credit_inventory.mjs'

const area='costa-este'
const {sites,counts,window:box}=read('models/blocks/'+area+'.json')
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

test('eastern window includes the low, uncounted and individually studied buildings',()=>{
  assert.deepEqual(box,[3720,-5960,7560,-3200])
  const rows=Object.values(sites)
  assert.equal(rows.length,1808)
  assert.deepEqual(['tagged','low','context','heightLow','observed'].map(k=>rows.filter(r=>r.category===k).length),
    [60,1331,414,2,1])
  assert.equal(Object.values(counts).reduce((n,r)=>n+r.priorTagged+(r.priorOther??0),0),70)
  assert.deepEqual(profiles.map(k=>rows.filter(r=>r.observed?.profile===k).length),[17,6,12])
  const views=Object.values(read('models/block_views.json')).filter(v=>v.area===area)
  assert.equal(views.length,24)
  assert.deepEqual(new Set(views.map(v=>v.above)).size,views.length)
  const stops=read('models/block_views.json')
  const visited=new Set(Object.keys(stops).filter(k=>stops[k].area===area).map(k=>sites[k].tile))
  assert.deepEqual(visited,new Set(Object.values(sites).map(s=>s.tile)))
  assert(views.every(v=>v.above.startsWith('E1-')))
})

test('the Blender study reuses all named meshes and only the photo records cited by those meshes',()=>{
  const file=readFileSync('models/studies/'+area+'.glb')
  assert.equal(file.toString('ascii',0,4),'glTF')
  const scene=JSON.parse(file.toString('utf8',20,20+file.readUInt32LE(12)))
  assert.deepEqual(scene.nodes.map(n=>n.extras.osm).sort(),studies.slice().sort())
  assert.equal(scene.meshes.length,studies.length)
  assert(!scene.images?.length&&!scene.buffers.some(b=>b.uri))
  assert.equal(new Set(evidence.photos.map(p=>p.captureId)).size,65)
  const refs=evidence.photos.filter(p=>p.appliesTo.some(k=>studies.includes(k)))
  const credited=library.filter(p=>p.captureId)
  assert.deepEqual(credited.map(p=>p.captureId).sort(),refs.map(p=>p.captureId).sort())
  for(const p of refs){
    const entry=credited.find(row=>row.captureId===p.captureId)
    assert(p.verified&&p.observations.length>25&&p.license==='CC-BY-SA-4.0')
    for(const k of ['creator','url','license'])assert.equal(entry[k],p[k])
  }
})

test('Town Center retains a real opening below the elevated passage and the design center steps down',()=>{
  const {groups,faces,vertices}=mesh('w1014177376')
  assert.equal(groups.length,15)
  const index=groups.findIndex(([k])=>k==='w1309942743')
  assert(index>0)
  const [,peak,,base,,end]=groups[index]
  assert.equal(base,3.2)
  const heights=faces.slice(groups[index-1][5],end).flatMap(([, ...ids])=>ids.map(i=>vertices[i][2]))
  assert.equal(Math.min(...heights),320)
  assert.equal(Math.max(...heights),Math.round(peak*100))
  const parts=mesh('w1249260259').groups.filter(([key])=>key!=='w1249260259')
  assert.deepEqual(parts.map(g=>g[4]).sort((a,b)=>b-a),[13,10,7,6])
})

test('the waterfront respects tagged heights and keeps the Greenbay estimate explicit',()=>{
  assert.equal(sites.w548994115.peak,242.2)
  assert.deepEqual(['w1310746023','w1309963776','w1309963766'].map(k=>sites[k].levels),[36,50,40])
  assert.equal(sites.w386061551.basis,'visual estimate')
  assert.equal(sites.w386061551.levels,null)
  assert.equal(sites.w386061551.peak,73)
  assert.equal(sites.r17987265.peak,6.4)
})

test('shared walls, podiums and small hipped roofs have no duplicate faces after centimetre rounding',()=>{
  for(const id of [...studies,'w1537748860','w1537748869']){
    const {faces}=mesh(id)
    const keys=faces.map(([, ...ids])=>ids.sort((a,b)=>a-b).join('/'))
    assert.equal(new Set(keys).size,faces.length,id)
  }
})

test('both red gable beams at San Gerardo face the street and have separate inside surfaces',()=>{
  const {faces,vertices}=mesh('w386033929')
  const planes=faces.filter(([slot,...f])=>slot===5&&f.length===4&&
    f.map(i=>vertices[i][2]).sort((a,b)=>a-b).join(',')==='540,577,769,805')
  assert.equal(planes.length,4)
  const bearing=-147.17*Math.PI/180  // Street camera facing San Gerardo
  const direction=[Math.sin(bearing),Math.cos(bearing)]
  function depth(quad){
    return quad.slice(1).reduce((n,i)=>n+vertices[i][0]*direction[0]+vertices[i][1]*direction[1],0)/4
  }
  function outward([,...f]){
    // In the map projection south is positive. Account for the north-axis
    // reflection between Blender and this x, z, height representation.
    const [[x,z,h],[a,b,c],[p,q,r]]=f.map(i=>vertices[i])
    const nx=(c-h)*(q-z)-(b-z)*(r-h)
    const nz=(a-x)*(r-h)-(c-h)*(p-x)
    return nx*direction[0]+nz*direction[1]>0
  }
  assert.deepEqual(planes.sort((a,b)=>depth(b)-depth(a)).map(outward),[true,true,false,false])
})
