// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {read} from './credit_inventory.mjs'

const area='bella-vista'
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

test('Bella Vista finishes the smaller lots without repeating earlier buildings',()=>{
  const rows=Object.values(sites)
  assert.equal(rows.length,883)
  const {low,priorOther,priorTagged,heightLow,context,observed}=counts["Bella Vista"]
  assert.deepEqual([low,heightLow,context,observed],[824,11,46,2])
  assert.equal(priorOther+priorTagged+rows.length,2339)
  const earlier=read('models/blocks/centro.json').sites
  assert(Object.keys(sites).every(k=>!earlier[k]))
  assert.deepEqual(profiles.map(k=>rows.filter(r=>r.observed?.profile===k).length),[23,2,17])
  const views=Object.entries(read('models/block_views.json')).filter(([,v])=>v.area===area)
  assert.deepEqual(views.map(([key])=>key).sort(),studies.slice().sort())
  assert.equal(new Set(views.map(([,v])=>v.above)).size,42)
  assert(views.every(([,v])=>v.above.startsWith('C2-')))
  assert.equal(new Set(rows.map(r=>r.tile)).size,4)
})

test('the Blender study reuses all named meshes and only the photo records cited by those meshes',()=>{
  const file=readFileSync('models/studies/'+area+'.glb')
  assert.equal(file.toString('ascii',0,4),'glTF')
  const scene=JSON.parse(file.toString('utf8',20,20+file.readUInt32LE(12)))
  assert.deepEqual(scene.nodes.map(n=>n.extras.osm).sort(),studies.slice().sort())
  assert.equal(scene.meshes.length,studies.length)
  assert(!scene.images?.length&&!scene.buffers.some(b=>b.uri))
  assert.equal(evidence.photos.length,144)
  assert.equal(new Set(evidence.photos.map(p=>p.captureId||p.sha1)).size,144)
  assert.equal(new Set(evidence.photos.map(p=>p.sha256||p.sha1)).size,144)
  for(const k of studies)assert(evidence.photos.filter(p=>p.appliesTo.includes(k)).length>=2,k)
  const refs=evidence.photos.filter(p=>p.appliesTo.some(k=>studies.includes(k)))
  const credited=library.filter(p=>p.captureId||p.sha1)
  assert.deepEqual(credited.map(p=>p.captureId||p.sha1).sort(),refs.map(p=>p.captureId||p.sha1).sort())
  for(const p of refs){
    const entry=credited.find(row=>row.url===p.url)
    assert(p.verified&&p.observations.length>25&&p.license==='CC-BY-SA-4.0')
    for(const k of ['creator','url','license'])assert.equal(entry[k],p[k])
  }
})

test('station shelters leave a continuous clear passage along their long axis',()=>{
  // Approximate normal to a long side from each mapped footprint.
  for(const [key,angle] of [['w383631565',55],['w383631564',56],
    ['w382577617',56],['w383631566',56],['w382561035',60],
    ['w382561030',60],['w382548129',60]]){
    const a=angle*Math.PI/180
    const {faces,vertices}=mesh(key)
    const s=vertices.map(([x,z])=>x*Math.sin(a)+z*Math.cos(a))
    const center=(Math.max(...s)+Math.min(...s))/2
    let sides=0
    for(const [slot, ...v] of faces){
      const ys=v.map(i=>vertices[i][2])
      // Short end returns follow the sloping deck, up to 29 cm on
      // the two uphill corners. Its continuous surface is tested below.
      if((slot===7||slot===11)&&Math.max(...ys)<=30)continue
      if(Math.max(...ys)<=22||Math.min(...ys)>=207)continue
      sides++
      const offsets=v.map(i=>s[i]-center)
      assert(Math.max(...offsets)<=-75||Math.min(...offsets)>=75,key+' blocks the passage')
    }
    assert(sides>20)
  }
})

test('all Bella Vista buildings retain distinct faces after centimetre rounding',()=>{
  for(const id of Object.keys(sites)){
    const {faces,groups}=mesh(id)
    assert(faces.length>0&&groups.at(-1)[5]===faces.length)
    assert(faces.every(f=>f.length===4||f.length===5),id+' has a face outside the viewer format')
    const keys=faces.map(([, ...ids])=>ids.sort((a,b)=>a-b).join('/'))
    assert.equal(new Set(keys).size,faces.length,id)
  }
})

test('Concordia retains two mapped roof lights with uncertainty and distinct shoulders',()=>{
  const {groups,vertices,faces}=mesh('w158536793')
  assert.deepEqual(groups.map(g=>g.slice(0,5)),[
    ['w158536793',6.4,'levels',0,2],
    ['w1349607704',8.15,'visual estimate',6.4,null],
    ['w1349607705',8.15,'visual estimate',6.4,null]
  ])
  for(const i of [1,2]){
    const caps=faces.slice(groups[i-1][5],groups[i][5])
    const y=caps.flatMap(([, ...ids])=>ids.map(j=>vertices[j][2]))
    assert.equal(Math.min(...y),640)
    assert.equal(Math.max(...y),815)
    assert(new Set(y).size>=7)
  }
})

test('visual peaks never replace the mapped levels or introduce duplicate owners',()=>{
  for(const [key,peak] of [['w734911312',100],['w1237315211',13.8]]){
    const {groups,levels,vertices,faces}=mesh(key)
    assert.equal(levels,2)
    assert.deepEqual(groups.map(g=>g.slice(0,5)),[
      [key,6.4,'levels',0,2],[key,peak,'visual estimate',6.4,null]
    ])
    assert.equal(sites[key].observed.visualPeak,peak)
    assert.equal(Math.max(...vertices.map(v=>v[2])),peak*100)
    assert(faces.length>groups[0][5]+75)
  }
  const b=mesh('w382508472')
  assert.deepEqual(b.groups[0].slice(0,5),['w382508472',66,'visual estimate',0,null])
  assert.equal(sites.w382508472.observed.estimate,66)
  assert(new Set(b.vertices.filter(v=>v[2]>1300).map(v=>v[2])).size>60)
})

test('the school ridge wraps around the courtyard and each showroom step survives',()=>{
  const {vertices}=mesh('r17620065')
  const ridge=vertices.filter(p=>p[2]===640)
  assert.equal(ridge.length,4)
  for(const key of ['w73332673','w222509155']){
    const {groups}=mesh(key)
    assert.deepEqual(groups.map(g=>g[1]).sort(),[3.2,6.4])
    assert.deepEqual(groups.map(g=>g[4]).sort(),[1,2])
  }
})

test('all seven station floors meet the estimated pavement and have no seam at either end',()=>{
  for(const [key,curbs] of Object.entries({
    w383631565:[7,-6],w383631564:[6,-10],w382577617:[2,0],w383631566:[7,-8],
    w382561035:[-26,25],w382561030:[-13,9],w382548129:[-23,24]
  })){
    const {vertices,faces}=mesh(key)
    const floor=faces.filter(([slot,...v])=>{
      const y=v.map(i=>vertices[i][2])
      return slot===7&&v.length===4&&Math.max(...y)<=30&&y.includes(19)
    })
    assert.equal(floor.length,3,key)
    const [a,b,c]=floor.map(f=>f.slice(1))
    assert.deepEqual([a[1],a[2]],[b[0],b[3]])
    assert.deepEqual([b[1],b[2]],[c[0],c[3]])
    for(const [id,curb] of [[a[0],curbs[0]],[c[1],curbs[1]]]){
      assert(Math.abs(vertices[id][2]-curb-4)<=1,key)
    }
  }
})
