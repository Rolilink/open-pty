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
