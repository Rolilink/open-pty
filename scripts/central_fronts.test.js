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


// Depth is measured on the published tile in metres from the OSM edge.
test('Textura has two projecting rails and curved heads, next to a mostly solid shop',()=>{
  const tela=frontage('w385158354',-2246.81,1362.78,-2270.71,1373.26)
  for(const y of [3.2,6.4]){
    for(const s of [2.7,6.24]){
      assert(tela(s,y+1.7)-tela(s,y+.92)>1.32,'inset upper wall')
      assert(tela(s,y+1.7)-tela(s,y+2.92)>.27,'raised central arch')
    }
    assert(tela(2.7,y+2.71)-tela(1.4,y+2.71)>.26,'head curves down at jamb')
  }
  const store=frontage('w385158357',-2224.37,1352.9,-2246.81,1362.78)
  for(const s of [2.18,13.11]){
    assert(store(s,1.44)-store(s,4.12)>1.19)
    assert(store(s,4.12)-store(s,6.66)>.082)
  }
})

test('the shops opposite have shallow sloping visors under the blank wall',()=>{
  const kodak=frontage('r18226470',-2261.25,1386.12,-2231.1,1373.03)
  for(const [s,y] of [[2.4,2.14],[5.6,2.23],[11.52,2.14]]){
    const hood=kodak(s,y)
    assert(kodak(s,1.44)-hood>.78)
    assert(kodak(s,3.5)-hood>.25)
    assert(Math.abs(kodak(s,3.5)-kodak(s,7.3))<.023)
    assert(kodak(s,y+.18)-hood>.052)
  }
})

test('adjoining apartment walls differ in setback and retain the solid end',()=>{
  const a=frontage('w385158361',-2206.26,1344.93,-2224.37,1352.9)
  const b=frontage('w385158364',-2191.15,1338.29,-2206.26,1344.93)
  for(const j of [1,2,3,4,5]){
    const y=3.2*j
    assert(a(7.36,y+1.9)-a(7.36,y+.46)>.85)
    assert(b(6.23,y+1.9)-b(6.23,y+.12)>.93)
    assert(b(6.23,y+1.9)-b(1.3,y+1.9)>.94)
    assert(b(6.23,y+.78)-a(7.36,y+.78)>.085)
  }
})

test('both plazas have punched windows and only the taller one has an upper arcade',()=>{
  const plaza=frontage('w385158367',-2160.31,1320.83,-2192.68,1334.9)
  const lulu=frontage('w384093930',-2141.31,1315.47,-2159.26,1323.22)
  assert(plaza(2.69,5.1)-plaza(2.69,4.31)>1.19)
  assert(plaza(5.92,8.18)-plaza(4.27,8.18)>.187)
  assert(lulu(2.63,5.22)-lulu(6.31,5.22)>.259)
  assert(lulu(4.17,1.45)-lulu(4.17,3.14)>1.23)
})

test('the short gallery and raked shop frontage have distinct openings',()=>{
  const gallery=frontage('w386030128',-2290.4,1371.65,-2287.6,1377.29)
  const corner=frontage('w1049492533',-2298.99,1355.46,-2290.4,1371.65)
  assert(gallery(2.03,7.82)-gallery(2.03,7.41)>1.29)
  assert(corner(5.69,4.26)-corner(5.69,6.11)>.56,'diagonal edge')
  assert(corner(9.46,5.11)-corner(9.46,7.87)>.69)
})

test('37 unique street photos support nine façades, never the two unresolved sites',()=>{
  const rows=read('evidence/streets/santaanacentral.json').photos.filter(p=>p.captureId)
  assert.equal(new Set(rows.map(r=>r.captureId)).size,37)
  assert.equal(new Set(rows.map(r=>r.sha256)).size,rows.length)
  const counts=new Map()
  for(const entry of rows){
    checkCapture(entry)
    for(const id of entry.appliesTo)counts.set(id,(counts.get(id)||0)+1)
  }
  assert.equal(counts.size,9)
  for(const [id,count] of counts){
    assert.equal(sites[id].district,'santaanacentral')
    assert(count>=2,id)
  }
  for(const id of ['r18298959','w1049492516'])assert(!counts.has(id))
})
