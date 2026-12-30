// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Vector3,Raycaster,DoubleSide,MeshBasicMaterial} from 'three'
import {tileMeshes} from '../src/geometry.js'

const read=f=>JSON.parse(readFileSync(f))
const ref='w385160877',tile=read('public/city/-2_0.json')
const site=read('public/streets/-2_0.json')[ref]
const base=tile.buildings.find(([k])=>k===ref)
const [,building]=tileMeshes({buildings:[base],roads:[],centro:{[ref]:site}},new Set())
building.material=new MeshBasicMaterial({side:DoubleSide})
building.updateMatrixWorld(true)

// The same six OSM vertices used in the bank generator yield this circle.
// Sample the compiled street tile, including its centimetre rounding.
function radius(t,y){
  const a=(-176.51668+13.398266*t)*Math.PI/180
  const center=new Vector3(-2274.70311,site.ground+y,1419.97243)
  const d=new Vector3(Math.cos(a),0,Math.sin(a))
  const hit=new Raycaster(center.addScaledVector(d,15),d.negate(),0,10).intersectObject(building)
  assert.ok(hit.length,[t,y])
  return 15-hit[0].distance
}

test('the bank on the Balboa boundary has one five-level owner with two independently licensed views',()=>{
  assert.equal(read('models/streets.json').survey[ref].status,'street')
  assert.equal(building.userData.records.length,1)
  assert.deepEqual(site.groups[0].slice(0,5),[ref,16,'levels',0,5])
  assert.ok(site.palette.includes(0xa84742))
  const evidence=read('evidence/streets/bancocentral.json').photos
  assert.equal(new Set(evidence.map(s=>s.creator)).size,2)
  assert.ok(evidence.every(s=>s.verified&&s.appliesTo.includes(ref)))
})

test('the curved canopy, recessed door bays, paired sashes and upper parapet stay distinct',()=>{
  const pier=radius(5.72,1.7)
  for(const t of [2.18,4.48,7.08])assert.ok(pier-radius(t,1.7)>.45)
  assert.ok(pier-radius(2.99,1.7)<.25,'narrower secondary entrance')
  for(const i of [2,4,6]){
    assert.ok(radius(i+.51,3.76)-radius(i+.51,1.72)>2.21)
    for(const y of [7.61,11.35]){
      assert.ok(radius(i+.03,y)-radius(i+.51,y)>.44)
    }
    assert.ok(radius(i+.51,13.53)>11.65)
    assert.ok(radius(i+.51,14.4)>10.51)
  }
})

test('entrances, steps and stone piers leave both mapped walking routes clear',()=>{
  for(const id of ['386983502','1328993457','140590574']){
    const [,w,,line]=tile.roads.find(([k])=>String(k)===id)
    let min=Infinity
    for(let k=1;k<line.length;k++){
      const [x,z]=line[k-1],[a,b]=line[k],u=a-x,v=b-z
      for(const [p,q,y] of site.vertices){
        if(y>=350)continue
        const dx=site.center[0]+p/100-x,dz=site.center[1]+q/100-z
        const t=Math.min(1,Math.max(0,(dx*u+dz*v)/(u*u+v*v)))
        min=Math.min(min,Math.hypot(dx-t*u,dz-t*v)-w/2)
      }
    }
    assert.ok(min>.26&&Number.isFinite(min),id+' ground clearance '+min)
  }
})
