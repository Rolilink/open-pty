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


test('Galería 50 has a pair of display boxes between dark slotted ends',()=>{
  const f=frontage('w383673784',-562,-999.2,-532.35,-1005.63)
  for(const t of [10.47,20.21]){
    assert(f(t,1.2)-f(t,5.1)>1.28)
    assert(f(t,5.1)-f(t,3.35)>.22)
    assert(f(t,7.4)-f(t,5.1)>.79)
  }
  for(const t of [3.8,24.7])assert(f(t,5.1)-f(t,6.18)>.5)
  assert(f(10.47,5.1)-f(15.65,5.1)>.19)
})

test('both ends of Tova rise to a ridge and the entrance hood shades a separate opening',()=>{
  const f=frontage('w383647797',-466.36,-1030.95,-449.93,-1009.49)
  assert(f(10.8,1.6)-f(10.8,2.77)>1.38)
  assert(f(10.8,3.1)-f(10.8,2.77)>.36)
  // The small side vent tapers below the two complete end gables.
  assert(f(12.75,6.12)-f(10.8,6.12)>.49)
  assert(f(12.75,6.12)-f(12.75,7.3)>.47)
  assert(f(10.8,5.75)-f(10.8,6.12)>.48)
  assert(f(21.7,1.6)-f(21.7,5.17)>1.63)
  const g=frontage('w383647797',-434.13,-982.27,-449.37,-970.71)
  for(const y of [3.79,6.44])assert(g(5.51,y)-g(5.51,5.39)>.18)
  const key='w383647797',t=read('public/streets/'+sites[key].tile+'.json')[key]
  const ridge=t.vertices.filter(v=>v[2]===960)
  assert(ridge.length>=2)
  assert(Math.max(...ridge.map(v=>v[1]))-Math.min(...ridge.map(v=>v[1]))>5300)
})

test('the red canopy is rounded and the green fin belongs to the next shop',()=>{
  const door=frontage('w383673788',-379.77,-1162.89,-398.65,-1152.36)
  assert(door(11.22,1.16)-door(11.22,3.39)>1.23)
  for(const t of [9.73,12.48]){
    assert(door(t,3.95)-door(11.22,3.95)>.46)
    assert(door(t,3.95)-door(t,3.39)>.46)
  }
  const fin=frontage('w383673792',-363.63,-1172.04,-377.64,-1164.03)
  for(const h of [4.87,7.35,9.33]){
    for(const t of [9.42,12.15])assert(fin(t,h)-fin(10.65,h)>.53)
  }
  assert(fin(7.54,1.49)-fin(7.54,2.41)>.75)
})

test('a bowed lip and separate horizontal rails project in front of the glass gallery',()=>{
  const f=frontage('w383673793',-399.19,-1095.43,-358.05,-1120.38)
  for(const t of [10.81,24.31,32.07]){
    assert(f(t,4.17)-f(t,3.55)>.46)
    assert(f(t,7.08)-f(t,6.55)>.46)
    assert(f(t,8.83)-f(t,9.32)>1.28)
  }
  for(const t of [8,45.37])assert(f(t,9.32)-f(24.31,9.32)>.10)
})

test('Madison has separate spandrels, a projecting pier and a deep crown',()=>{
  const f=frontage('w383679710',-354.76,-1123.48,-345.42,-1130.95)
  assert(f(4.18,2.32)-f(4.18,3.77)>1.04)
  for(const t of [2.31,8.91]){
    assert(f(t,5.46)-f(t,3.77)>.24)
    assert(f(t,5.46)-f(t,15.25)>.39)
    assert(f(t,8.05)-f(10.73,8.05)>.15)
  }
})

test('the diagonal at the bank narrows toward grade and the side screen has open gaps',()=>{
  const f=frontage('w383673789',-295.01,-1211.74,-339.25,-1185.18)
  assert(f(5.821,2.519)-f(5.821,4.94)>.76)
  assert(f(8.09,4.94)-f(8.09,6.33)>.48)
  assert(f(11.85,6.33)-f(11.85,7.37)>.27)
  assert(f(15.14,7.37)-f(15.14,9.115)>.48)
  assert(f(25.66,7.37)-f(25.66,9.115)>.21)
  const side=frontage('w383673789',-342.53,-1192.36,-343.72,-1218.28)
  const samples=Array.from({length:185},(_,i)=>side(10.51+i*.053,4.565)<.25)
  assert(samples.filter((on,i)=>on&&!samples[i-1]).length>=31)
  assert(side(14.54,1.42)-side(14.54,3.2)>2)
  assert(side(10.23,4.565)-side(9.95,4.565)>1.36)
})

test('each of the seven central properties has multiple direct views',()=>{
  const rows=read('evidence/streets/callecincuentacentro.json').photos.filter(p=>p.captureId)
  const observed=new Map()
  assert.equal(new Set(rows.map(r=>r.captureId)).size,40)
  assert.equal(new Set(rows.map(r=>r.sha256)).size,rows.length)
  for(const p of rows){
    checkCapture(p)
    for(const id of p.appliesTo){
      assert.equal(sites[id].district,'callecincuentacentro')
      observed.set(id,(observed.get(id)||0)+1)
    }
  }
  assert.equal(observed.size,7)
  for(const count of observed.values())assert(count>=4)
})
