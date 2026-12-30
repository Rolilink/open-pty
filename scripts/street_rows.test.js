// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {tileMeshes} from '../src/geometry.js'
import {surfaces} from './cinta_probes.mjs'
import {signedClearance} from './block_checks.mjs'

const read=file=>JSON.parse(readFileSync(file))
const blocks=read('models/street_blocks.json')
const {sites}=read('models/streets.json')
const models=read('public/streets/-2_0.json')
const {buildings}=read('public/city/-2_0.json')
const polygon=new Map(buildings.map(([id,,,rings])=>[id,rings.map(r=>r.concat([r[0]]))]))
const src=readFileSync('src/main.js','utf8')
function highest(id){
  const [,batch]=tileMeshes({buildings:buildings.filter(b=>b[0]===id),roads:[],centro:models},new Set())
  const probe=surfaces([batch])
  return (x,z)=>Math.max(...probe(x,z))-models[id].ground
}
const names=["esquinacentral","centralgaleria","vendela","balboacinco","textura","pantera","kodak","centralapart","chichi","plazacentral","plazalulu"]
const rows=blocks.santaanacentral
const rad=a=>a*Math.PI/180

function checkRow(block,ids,levels){
  assert.equal(block.sites.length,ids.length)
  const log=read(block.evidence)
  assert.ok(log.context.includes('illustrative'))
  for(const [index,id]of block.sites.entries()){
    assert.equal(sites[id].levels,levels[index],id)
    const model=models[id]
    const [outer,...holes]=polygon.get(id)
    assert.ok(log.photos.filter(p=>p.appliesTo.includes(id)).length>=2)
    assert.ok(model.faces.some(f=>f[0]===5||f[0]===6),id+' inset glass')
    for(const [u,w]of model.vertices){
      const x=model.center[0]+u/100,z=model.center[1]+w/100
      assert.ok(signedClearance(x,z,outer)>=-.025,id+' boundary')
      for(const ring of holes)assert.ok(signedClearance(x,z,ring)<=.025,id+' court')
    }
    const key=ids[index]
    assert.ok(src.includes("['H4-"+key+"',"))
    for(const suffix of ['','-detail']){
      const camera='street-centro-'+key+suffix
      const row=src.split('\n').find(line=>line.includes("['"+camera+"',"))
      assert.ok(row,camera)
      const [x,z,d,b,p]=row.trim().slice(1,-2).split(',').slice(2).map(Number)
      const r=d*Math.cos(rad(p)),dx=r*Math.sin(rad(b)),dz=r*Math.cos(rad(b))
      assert.ok(d>=12&&Number.isFinite(dx+dz),camera)
      // Follow the ray from the eye back to the façade. Allow the target
      // to be slightly recessed, but never put the eye in a building.
      for(const [ref,[outline,...inner]]of polygon){
        if(Math.hypot(outline[0][0]-x,outline[0][1]-z)>300)continue
        for(let f=1;f>.025;f-=.025){
          if(id===ref&&f<1)break
          const u=x+f*dx,w=z+f*dz
          if(signedClearance(u,w,outline)>.02)
            assert.ok(inner.some(h=>signedClearance(u,w,h)>=0),camera+' enters '+ref)
        }
      }
    }
  }
}
test('the 11 Santa Ana shop models respect their boundaries and street views',()=>{
  checkRow(rows,names,[3,3,8,5,3,3,3,6,6,6,3])
})

test('Vendela retains an open court, seven-level main roof and upper volume',()=>{
  const y=highest('r18298959')
  assert.equal(y(-2240,1308),-Infinity)
  assert.ok(Math.abs(y(-2269,1317)-25.6)<.02)
  assert.ok(Math.abs(y(-2260,1314)-22.4)<.02)
})

test('Kodak has a sloping roof, an open light well and the lower insert',()=>{
  const y=highest('r18226470')
  assert.equal(y(-2247,1384),-Infinity)
  assert.ok(Math.abs(y(-2225,1373)-6.4)<.02)
  assert.ok(y(-2235,1381)>y(-2235,1375)+1)
  assert.ok(y(-2235,1375)>8)
  const glazing=models.r18226470.faces.filter(f=>f[0]===6)
  assert.equal(glazing.length,4,'rear, left, right and two-level centre storefront')
  const low=glazing.map(([, ...indices])=>Math.max(...indices.map(i=>models.r18226470.vertices[i][2])))
  assert.deepEqual(low.sort((a,b)=>a-b),[640,816,816,816])
})

test('the 5-storey neighbor of Textura has no glass behind the adjoining wall',()=>{
  const m=models.w1049492516
  const glass=m.faces.filter(f=>f[0]===6)
  assert.equal(glass.length,2)
  const low=glass.map(([, ...v])=>Math.min(...v.map(i=>m.vertices[i][2])))
  assert.equal(Math.max(...low),960)
})
