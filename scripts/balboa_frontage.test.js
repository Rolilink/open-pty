// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3} from 'three'
import {hotel,hiltonPoint,frontageStops} from '../src/balboa_frontage.js'
import {tileMeshes} from '../src/geometry.js'
import {signedClearance} from './block_checks.mjs'

test('Balboa from east to west has Hilton between BICSA and Waters, then YOO',()=>{
  const data=JSON.parse(readFileSync('public/city/-1_-1.json'))
  const sites=JSON.parse(readFileSync('models/native.json'))
  const pos=id=>sites.find(x=>x.id===id).x
  const [x,z]=hiltonPoint
  assert.ok(pos('bicsa68')>x && x>pos('waters') && pos('waters')>pos('yoo'))
  const ring=data.buildings.find(r=>r[0]===hotel)[3][0]
  assert.ok(signedClearance(x,z,[...ring,ring[0]])>0)
  const meshes=tileMeshes(data,new Set(sites.flatMap(r=>r.replaces)),()=>5)
  for(const [a,b,z] of frontageStops){
    const ray=new Raycaster(new Vector3((a+b)/2,6.7,z+1),new Vector3(0,0,-1),0,2)
    assert.ok(ray.intersectObjects(meshes,true).length,'no street-level closure at '+a)
  }
})

test('The estimated Princesa podium link closes the frontage and has solid soffits only below the towers',()=>{
  const data=JSON.parse(readFileSync('public/city/-1_-1.json'))
  const ref='w146804082'
  const ring=data.buildings.find(r=>r[0]===ref)[3][0]
  const [a,b]=ring.slice(1,3)
  const axis=new Vector3(b[0]-a[0],0,b[1]-a[1]).normalize()
  const inward=new Vector3(axis.z,0,-axis.x)
  const from=(s,d,h)=>new Vector3(a[0],4.98+h,a[1]).addScaledVector(axis,s).addScaledVector(inward,d)
  const [site]=tileMeshes(data,new Set([ref]),()=>5.1)
  for(const s of [27.85,29.71,31.2,32.99,34.87]){
    assert.ok(new Raycaster(from(s,-1,1.65),inward,0,3.62).intersectObject(site).length)
    assert.equal(new Raycaster(from(s,-1,19.25),inward,0,12).intersectObject(site).length,0)
    for(let i=1;i<5;i++){
      const h=4.75+3.15*i
      const ray=new Raycaster(from(s,1.24,h-1.58),new Vector3(0,1,0),0,1)
      const [hit]=ray.intersectObject(site)
      assert.ok(hit && Math.abs(hit.distance-.844)<.015,'missing underside at '+[s,h])
    }
  }
})

test('The raised hotel connection spans the short gap and leaves the road to Villa del Mar free',()=>{
  const data=JSON.parse(readFileSync('public/city/-1_-1.json'))
  const ids=['w146803176','w146803177']
  const [site]=tileMeshes(data,new Set(ids),()=>5.62)
  const sight=(x,z,y)=>new Raycaster(new Vector3(x,y,z),new Vector3(0,0,-1),0,9)
  for(const h of [7.62,10.36,16.5,24.8]){
    assert.ok(sight(-606.97,-634,h).intersectObject(site).length,'unfilled portal at '+h)
  }
  assert.equal(sight(-606.97,-634,28).intersectObject(site).length,0)
  const [solo]=tileMeshes(data,new Set(ids.slice(0,1)),()=>5.62)
  assert.equal(sight(-606.97,-634,13).intersectObject(solo).length,0)
  const street=data.roads.find(([id])=>id===251418151)
  assert.ok(street)
  const a=street[3].reduce((p,q)=>Math.abs(q[1]+654)<Math.abs(p[1]+654)?q:p)
  assert.equal(new Raycaster(new Vector3(a[0],8,a[1]),new Vector3(0,1,0),0,18).intersectObject(site).length,0)
})
