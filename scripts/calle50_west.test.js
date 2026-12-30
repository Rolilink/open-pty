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


test('Arti Muebles has a raised crest, a projecting band and a recessed grille',()=>{
  const edge=frontage('w383638699',-1228.05,-883.54,-1231.59,-868.89)
  assert(edge(7.24,1.57)-edge(7.24,3.45)>.84)
  assert(edge(7.24,4.84)-edge(7.24,3.45)>.14)
  assert(edge(7.24,9.31)<.2)
})

test('the Justo corner galleries and the opposite deep gate have distinct sections',()=>{
  const corner=frontage('w383638704',-1167.49,-913.44,-1190.99,-908.26)
  const patio=frontage('w1315717693',-1183.12,-881.09,-1157.57,-886.16)
  assert(corner(5.71,1.27)-corner(5.71,2.62)>1.23)
  assert(corner(12.23,8.51)-corner(12.23,10.42)>1.13)
  assert(patio(7.4,3.34)-patio(7.4,5.8)>2.21)
  assert(patio(7.4,3.34)-patio(13.18,3.34)>2.11)
})

test('Koroni 23 steps from a projecting enclosed wing to inset balconies',()=>{
  const f=frontage('w383639826',-1039.34,-938.7,-1078.03,-930.6)
  assert(f(33.12,1.44)-f(33.12,4.27)>1.01)
  for(const h of [4.27,7.09]){
    assert(f(2.14,h)-f(26.33,h)>.278)
    assert(f(2.14,h)-f(12.22,h)>.62)
  }
})

test('Galindo has a high arch between two lower elevations',()=>{
  const door=frontage('w383809412',-841.95,-1007.43,-840.3,-999.81)
  const wing=frontage('w383809412',-840.3,-999.81,-836.73,-983.29)
  assert(door(3.57,6.94)-door(3.57,3.33)>1.16)
  assert(door(3.57,11.86)-door(5.24,11.86)>1.1)
  assert(door(3.57,11.86)-door(3.57,12.29)>1.09)
  assert(wing(5.69,1.82)-wing(5.69,4.88)>.93)
  assert(wing(5.69,8.2)-wing(5.69,6.81)>.35)
})

test('the Pedrechi arch is set behind the sill and the corner bows on both levels',()=>{
  const face=frontage('w383809408',-783.1,-968.4,-753.31,-974.38)
  const turn=frontage('w383809408',-787.61,-961.64,-783.1,-968.4)
  assert(face(7.72,5.32)-face(7.72,6.72)>1.29)
  const id='w383809408',site=read('public/streets/'+sites[id].tile+'.json')[id]
  const roof=site.vertices.filter(([,,h])=>h===960)
  assert(roof.length>=40)
  for(const [x,z] of roof){
    const radius=Math.hypot(site.center[0]+x/100+782.69,site.center[1]+z/100+963.29)
    assert(Math.abs(radius-3.122)<.018)
  }
  assert(site.vertices.some(([,,h])=>h===657))
  assert(site.vertices.some(([,,h])=>h===868))
  for(const h of [4.8,6.3,8.16]){
    assert(turn(1.37,h)-turn(4.09,h)>.24)
    assert(turn(6.91,h)-turn(4.09,h)>.24)
  }
})

test('only the stair of Pacifico reaches the four-level peak',()=>{
  const id='w384887909',site=read('public/streets/'+sites[id].tile+'.json')[id]
  const high=site.vertices.filter(([, ,h])=>h>901)
  assert(high.length>4&&high.some(([,,h])=>h===1280))
  const treads=new Set()
  for(const [x,z,h] of high){
    const dx=site.center[0]+x/100+702.95,dz=site.center[1]+z/100+982.64
    const along=.981*dx-.194*dz,inset=.194*dx+.981*dz
    const stair=along>=-2.11&&along<1.88&&inset>0&&inset<4.24
    const landing=along>=-3.68&&along<=-1.91&&inset>.19&&inset<4.55&&h<1121
    assert(stair||landing,[along,inset,h])
    if(landing&&inset>1.86)treads.add(h)
    if(h>1121)assert(stair)
  }
  assert(treads.size>=10,'exposed steps descending behind the landing')
  const roof=site.vertices.filter(([,,h])=>h===899)
  assert(Math.max(...roof.map(v=>v[0]))-Math.min(...roof.map(v=>v[0]))>1740)
  const faces=frontage('w384887909',-714.74,-980.3,-702.94,-982.63)
  assert(faces(7.35,4.41)-faces(7.35,5.48)>.49)
})

test('western views are assigned only to the seven visible buildings',()=>{
  const rows=read('evidence/streets/callecincuentaoeste.json').photos.filter(p=>p.captureId)
  const observed=new Map()
  assert.equal(new Set(rows.map(r=>r.captureId)).size,35)
  assert.equal(new Set(rows.map(r=>r.sha256)).size,rows.length)
  for(const p of rows){
    checkCapture(p)
    for(const id of p.appliesTo){
      assert.equal(sites[id].district,'callecincuentaoeste')
      observed.set(id,(observed.get(id)||0)+1)
    }
  }
  assert(!observed.has('w383639824'))
  assert.equal(observed.size,7)
  for(const count of observed.values())assert(count>=3)
})
