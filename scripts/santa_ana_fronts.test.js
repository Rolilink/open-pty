// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {DoubleSide,Raycaster,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {checkCapture} from './mapillary_capture.mjs'

const read=file=>JSON.parse(readFileSync(file))
const gem='w1050667713',costa='w385158350'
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

test('Las Gemelas 1 has an inset gallery at each of the eleven levels above its base',()=>{
  const depth=frontage(gem,-2057.88,1258.96,-2112.53,1284.58)
  for(let i=0;i<11;i++){
    const z=6.4+3.2*i
    for(const s of [3.06,22.51,46.48]){
      const slab=depth(s,z+.125),open=depth(s,z+1.87)
      assert(open-slab>1.28,[i,s,open,slab])
    }
  }
  const base=frontage(gem,-2051.91,1262.43,-2118.39,1293.73)
  assert(base(3.12,1.34)-base(3.12,2.86)>1.76)
})

test('Costa Sur has projecting fins, deeper glass and a distinct eastern return',()=>{
  const long=frontage(costa,-2023.6,1137.16,-1987.41,1152.01)
  const end=frontage(costa,-1966.48,1160.59,-1971.2,1171.96)
  for(const level of [1,2,3,4]){
    const h=3.2*level+1.61
    const blade=long(9.22,h),glass=long(11.12,h),wall=long(11.12,h-.81)
    assert(glass-blade>.49&&wall-blade>.28&&glass-wall>.095,[level,blade,glass,wall])
    if(level<4)assert(end(5.41,h)-end(4.42,h)>.42)
  }
})

test('Santa Ana street references are scoped by building and include a shared rear view',()=>{
  const rows=read('evidence/streets/santaanaeste.json').photos.filter(p=>p.captureId)
  assert.equal(new Set(rows.map(r=>r.captureId)).size,15)
  for(const entry of rows)checkCapture(entry)
  assert.equal(rows.filter(p=>p.appliesTo.includes(gem)).length,7)
  assert.equal(rows.filter(p=>p.appliesTo.includes(costa)).length,9)
  assert.equal(rows.filter(p=>p.appliesTo.length===2).length,1)
})
