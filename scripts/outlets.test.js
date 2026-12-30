// SPDX-License-Identifier: CC0-1.0
// Map data © OpenStreetMap contributors, ODbL 1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync as read} from 'node:fs'
import {Box3,Raycaster,Vector3} from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {releaseSites} from './check_sources.mjs'
import {signedClearance} from './block_checks.mjs'

const json=name=>JSON.parse(read(name))
const plan=json('models/skyline/outlets.plan.json')
const registered=nativeSites()
const site=registered.find(r=>r.id==='outlets')
const meshes=[silhouette(json('models/far.json').outlets),
  silhouette(json('public/outlets-mid.json')),
  await loadSite(site,Uint8Array.from(read(site.url)).buffer)]
for(const obj of meshes){
  obj.position.set(site.x,site.groundM,site.z)
  obj.updateMatrixWorld(true)
}

test('Mall controls keep the 4-level raised section separate from the hotel',()=>{
  assert.equal(plan.baseFeature,'w146640746')
  assert.equal(plan.features[plan.baseFeature].tags.shop,'mall')
  assert.equal(plan.features[plan.baseFeature].tags['building:levels'],'6')
  assert.equal(plan.features.w661594167.tags.min_height,'3')
  assert(!releaseSites.some(m=>m.replaces.includes('w366748212')))
  assert.equal(site.heightBasis,'Model estimate')
  const records=json('models/skyline/outlets.sources.json')
  for(const [ref,f] of Object.entries(plan.features)){
    assert.deepEqual(registered.filter(m=>m.replaces.includes(ref)||m.coveredParts?.includes(ref)).map(m=>m.id),['outlets'])
    assert.ok(site.sources.includes(f.history_url))
  }
  assert.ok(!json('public/centro/0_-1.json')[plan.baseFeature])
  assert.deepEqual(site.coveredParts.map(k=>plan.features[k].tags['building:levels']),['4'])
  const shots=records.filter(r=>r.title.includes('Mapillary'))
  assert.equal(shots.length,12)
  for(const r of shots){
    assert.equal(r.creator,'edward')
    assert.equal(r.license,'CC-BY-SA-4.0')
    assert.match(r.sha1,/^[a-f0-9]{40}$/)
    assert.ok(r.verified&&site.sources.includes(r.url)&&/oldid=\d+/.test(r.url))
  }
  const [lo,hi]=plan.terrain.rangeM
  assert.ok(lo>site.groundM&&hi<site.groundM+site.foundationDepthM)
})

test('The curved east return starts three metres above grade at each viewing distance',()=>{
  const ring=plan.features[plan.baseFeature].p
  const raised=plan.design.raised
  for(const obj of meshes){
    const limits=new Box3().setFromObject(obj)
    assert.ok(Math.abs(limits.min.y-site.groundM)<.02)
    assert.ok(Math.abs(limits.max.y-site.groundM-site.heightM)<.02)
    obj.traverse(m=>{
      if(!m.isMesh)return
      const p=m.geometry.attributes.position
      for(let i=0;i<p.count;i++){
        const v=new Vector3().fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld)
        assert.ok(signedClearance(v.x,v.z,ring)>-.016,'mall '+v.toArray())
      }
    })
    for(const [x,z] of [[353,-702],[353,-719],[322,-653]]){
      const ray=(o,dy)=>new Raycaster(new Vector3(x,o,z),new Vector3(0,dy,0)).intersectObject(obj,true)[0].point.y
      const bottom=ray(-3,1)
      assert.ok(bottom>=raised.rangeM[1]+3 && Math.abs(bottom-14.10)<.014,'soffit '+bottom)
      assert.ok(Math.abs(ray(50,-1)-23.90)<.016,'roof')
    }
  }
})

test('The waterfront glazing sits behind the frame and gold ribs',()=>{
  for(const obj of meshes.slice(1)){
    const depths=(x,y)=>new Raycaster(new Vector3(x,y,-637),new Vector3(0,0,-1)).intersectObject(obj,true)[0].distance
    const band=Array.from({length:251},(_,i)=>depths(286+i*.09,14.1))
    assert.ok(Math.max(...band)-Math.min(...band)>.25)
    assert.ok(depths(243,14.12)-depths(273.8,14.12)>.12)
    const parapet=Array.from({length:121},(_,i)=>depths(243+i*.12,22.3))
    assert.ok(Math.max(...parapet)-Math.min(...parapet)>3)
  }
})
