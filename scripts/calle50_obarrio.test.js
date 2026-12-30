// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {DoubleSide,Raycaster,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {checkCapture} from './mapillary_capture.mjs'

const read=file=>JSON.parse(readFileSync(file))
const {sites}=read('models/streets.json')

function frontage(id,a,b,c,d){
  const key=sites[id].tile
  const centro=read('public/streets/'+key+'.json')
  const buildings=read('public/city/'+key+'.json').buildings.filter(r=>r[0]===id)
  const [,mesh]=tileMeshes({buildings,roads:[],centro},new Set())
  mesh.traverse(o=>{if(o.isMesh)o.material.side=DoubleSide})
  mesh.updateMatrixWorld(true)
  const l=Math.hypot(c-a,d-b),u=(c-a)/l,v=(d-b)/l
  return (s,h)=>{
    const eye=new Vector3(a+u*s+3*v,centro[id].ground+h,b+v*s-3*u)
    const ray=new Raycaster(eye,new Vector3(-v,0,u))
    const hit=ray.intersectObject(mesh,true)[0]
    assert(hit,[id,s,h])
    return hit.distance-3
  }
}


test('Frontenac folds the roof lip and glass across separately stepped bays',()=>{
  const face=frontage('w227992362',45.06,-1366.75,54.7,-1372.64)
  const next=frontage('w227992362',55.36,-1371.59,62.64,-1376.03)
  assert(face(5.94,1.55)-face(3.4,1.55)>.6)
  assert(face(5.94,1.55)-face(5.94,2.56)>1.17)
  for(const t of [2.37,4.51]){
    assert(next(t,7.91)-face(3.4,5.2)>.128)
    assert(next(t,7.91)-next(t,15.83)>.4)
    assert(next(t,1.28)-next(t,3.13)>.9)
  }
})

test('Casa de Materiales has separate red fins and an L return on the street',()=>{
  const main=frontage('w1433563271',524.45,-1649.6,547.22,-1662.26)
  const side=frontage('w1433563271',555.76,-1595.74,524.45,-1649.6)
  const fins=(probe,x,h,count)=>{
    const s=Array.from({length:count},(_,i)=>probe(x+i*.041,h)<.24)
    return s.filter((v,i)=>v&&!s[i-1]).length
  }
  assert(fins(main,6.9,9.73,391)>46)
  assert(fins(main,6.9,6,262)===0)
  assert(fins(main,21,6,86)>8)
  assert(fins(side,9.52,9.26,791)>105)
  assert(fins(side,9.52,7.24,421)===0)
  assert(main(7.52,1.19)-main(7.52,4.15)>3.4)
  assert(side(42.42,1.53)-side(42.42,4.13)>3.46)
})

test('the west galleries have open rails under a deep roof and a lower end',()=>{
  const west=frontage('w1286594653',1130.37,-2386.39,1126.37,-2407.31)
  const wing=frontage('w1286594653',1133.46,-2376.17,1131.47,-2386.6)
  for(const t of [6,9.35,12.61]){
    assert(west(t,5.34)-west(t,5.247)>1.92)
    assert(west(t,8.288)-west(t,7.36)>1.72)
    assert(west(t,8.288)-west(t,9.44)>1.79)
  }
  assert(wing(6.37,6.3)-wing(6.37,7.555)>1.86)
  const id='w1286594653',s=read('public/streets/'+sites[id].tile+'.json')[id]
  for(const y of [960,766])assert(s.vertices.some(q=>q[2]===y))
  const low=s.vertices.filter(q=>q[2]===766)
  assert(Math.max(...low.map(q=>q[0]))-Math.min(...low.map(q=>q[0]))>2100)
})

test('references east of Obarrio are attached only to the matching building',()=>{
  const rows=read('evidence/streets/callecincuentafrontenac.json').photos.filter(p=>p.captureId)
  assert.equal(new Set(rows.map(p=>p.captureId)).size,18)
  assert.equal(new Set(rows.map(p=>p.sha256)).size,rows.length)
  for(const p of rows){
    checkCapture(p)
    assert.equal(p.appliesTo.length,1)
    assert.equal(sites[p.appliesTo[0]].district,'callecincuentafrontenac')
  }
  for(const id of ['w227992362','w1433563271','w1286594653']){
    assert.equal(rows.filter(p=>p.appliesTo.includes(id)).length,6)
  }
})
