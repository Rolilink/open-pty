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


const bank='w1319998977'

test('MultiBank has two separated red shelves, an open inset and a lower canopy',()=>{
  const front=frontage(bank,2242.28,-2670.14,2195.9,-2660.81)
  assert(front(30.21,4.33)-front(30.21,6.19)>2)
  assert(front(30.21,1.6)-front(30.21,3.36)>3.2)
  assert(front(15.25,4.61)-front(15.25,3.36)>2)
  assert(front(35.74,8.63)-front(35.74,12.52)>.98)
  assert(front(40.18,4.31)-front(46.35,4.31)>1.48)
})

test('the western slot and drive carve through separate parts of the side volume',()=>{
  const side=frontage(bank,2195.90,-2660.81,2191.25,-2683.61)
  assert(side(4.52,4.39)-side(4.52,5.13)>.88)
  assert(side(4.52,4.39)-side(14.62,4.39)>.88)
  assert(side(13.1,1.45)-side(13.1,5.02)>3)
  assert(side(10.39,10.4)-side(10.39,12.44)>.99)
})

test('MultiBank street photographs attach only to the observed bank',()=>{
  const photos=read('evidence/streets/callecincuentaeste.json').photos
  const refs=photos.filter(p=>p.captureId&&p.appliesTo.includes(bank))
  for(const p of refs){
    checkCapture(p)
    assert.deepEqual(p.appliesTo,[bank])
  }
  assert.equal(new Set(refs.map(p=>p.sha256)).size,6)
  assert.equal(new Set(refs.map(p=>p.captureId)).size,6)
  assert.equal(sites[bank].levels,4)
})
