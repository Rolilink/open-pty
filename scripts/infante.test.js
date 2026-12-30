// SPDX-License-Identifier: CC0-1.0
// Map data © OpenStreetMap contributors, ODbL 1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync as read} from 'node:fs'
import {Box3,Raycaster,Vector3} from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {signedClearance} from './block_checks.mjs'

const json=name=>JSON.parse(read(name))
const plan=json('models/skyline/infante.plan.json')
const registered=nativeSites()
const site=registered.find(r=>r.id==='infante')
const meshes=[silhouette(json('models/far.json').infante),
  silhouette(json('public/infante-mid.json')),
  await loadSite(site,Uint8Array.from(read(site.url)).buffer)]
for(const obj of meshes){
  obj.position.set(site.x,site.groundM,site.z)
  obj.updateMatrixWorld(true)
}

test('The construction site retains both sections and never replaces the older hospital',()=>{
  assert.equal(plan.features[plan.baseFeature].tags.building,'construction')
  assert.equal(registered.find(m=>m.id==='nino').replaces[0],'w146800484')
  assert.equal(site.heightBasis,'Model estimate')
  const records=json('models/skyline/infante.sources.json')
  for(const [ref,f] of Object.entries(plan.features)){
    assert.deepEqual(registered.filter(m=>m.replaces.includes(ref)||m.coveredParts?.includes(ref)).map(m=>m.id),['infante'])
    assert.ok(site.sources.includes(f.history_url))
  }
  assert.ok(!json('public/centro/-1_-1.json')[plan.baseFeature])
  assert.deepEqual(site.coveredParts.map(k=>plan.features[k].tags['building:levels']),['16','6'])
  const shots=records.filter(r=>r.title.includes('Mapillary'))
  assert.equal(shots.length,7)
  for(const r of shots){
    assert.equal(r.creator,'edward')
    assert.equal(r.license,'CC-BY-SA-4.0')
    assert.match(r.sha1,/^[a-f0-9]{40}$/)
    assert.ok(r.verified&&site.sources.includes(r.url)&&/oldid=\d+/.test(r.url))
  }
  const [lo,hi]=plan.terrain.rangeM
  assert.ok(lo>site.groundM&&hi<site.groundM+site.foundationDepthM)
})

test('The low return remains below the ward block at all distances',()=>{
  const ring=plan.features[plan.baseFeature].p
  const tall=plan.features.w1574243705.p
  for(const obj of meshes){
    const limits=new Box3().setFromObject(obj)
    assert.ok(Math.abs(limits.min.y-site.groundM)<.02)
    assert.ok(Math.abs(limits.max.y-site.groundM-site.heightM)<.02)
    obj.traverse(m=>{
      if(!m.isMesh)return
      const p=m.geometry.attributes.position
      for(let i=0;i<p.count;i++){
        const v=new Vector3().fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld)
        assert.ok(signedClearance(v.x,v.z,ring)>-.016,'parent '+v.toArray())
        if(v.y>site.groundM+22.05)assert.ok(signedClearance(v.x,v.z,tall)>-.016,'ward '+v.toArray())
      }
    })
    const roof=(x,z)=>new Raycaster(new Vector3(x,91,z),new Vector3(0,-1,0)).intersectObject(obj,true)[0].point.y-site.groundM
    assert.ok(roof(-1232,-40)>51)
    for(const [x,z] of [[-1284,-81],[-1226,-68]]){
      assert.ok(Math.abs(roof(x,z)-21.48)<.05,'six levels at '+[x,z])
    }
  }
})

test('The work level is open below the pale wall and slots have real depth',()=>{
  const [b,a]=plan.features[plan.baseFeature].p
  const direction=new Vector3(b[0]-a[0],0,b[1]-a[1]).normalize()
  const inward=new Vector3(direction.z,0,-direction.x)
  for(const mesh of meshes.slice(1)){
    const depth=(s,y)=>{
      const origin=new Vector3(a[0],site.groundM+y,a[1]).addScaledVector(direction,s).addScaledVector(inward,-2)
      const hit=new Raycaster(origin,inward,0,10).intersectObject(mesh,true)[0]
      assert.ok(hit,'no wall at '+[s,y])
      return hit.distance
    }
    const series=Array.from({length:35},(_,j)=>5+j*.26)
    const windows=series.map(s=>depth(s,11.13))
    assert.ok(Math.max(...windows)-Math.min(...windows)>.45)
    assert.ok(Math.max(...series.map(s=>depth(s,3.83)))-Math.min(...windows)>3)
  }
})
