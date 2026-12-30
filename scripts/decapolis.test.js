// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3,DoubleSide} from 'three'
import {loadSite,nativeSites,silhouette} from '../src/native.js'
import {checkCapture} from './mapillary_capture.mjs'

const read=file=>JSON.parse(readFileSync(file)), id='decapolis'
const site=nativeSites().find(m=>m.id===id)
const plan=read('models/skyline/decapolis.plan.json')
const sources=read('models/skyline/decapolis.sources.json')
const hotel='w366748213',crossing='w1316005333'
const d=plan.design

test('hotel and crossing replace two generic extrusions without claiming a surveyed height',()=>{
  assert.deepEqual(site.replaces,[hotel,crossing])
  assert.equal(plan.features[hotel].version,3)
  assert.equal(plan.adjacent[crossing].tags.building,'bridge')
  assert.equal(read('models/streets.json').survey[hotel].levels,null)
  assert.equal(site.heightBasis,'Model estimate')
  assert.equal(plan.extract.sha256,read('public/city/manifest.json').sha256)
  const tile=read('public/city/0_-1.json')
  for(const ref of [hotel,crossing]){
    assert.equal(nativeSites().filter(s=>s.replaces.includes(ref)).length,1)
    const shape=(plan.features[ref]||plan.adjacent[ref]).p
    const raw=tile.buildings.find(r=>r[0]===ref)
    assert.deepEqual(raw.slice(1,3),[6,'type'])
    for(const [x,z] of raw[3][0])assert(shape.some(([a,b])=>Math.hypot(a-x,b-z)<.013))
  }
  for(const terrain of [plan.terrain,plan.terrain.crossing,plan.terrain.cornerCheck]){
    assert(terrain.rangeM[0]>=site.groundM)
    assert(terrain.rangeM[1]<=site.groundM+site.foundationDepthM)
  }
  assert(sources.slice(1).every(s=>site.sources.includes(s.url)))
})

test('direct views have individual authors, dates, public capture IDs and no signed URLs',()=>{
  const photos=sources.filter(r=>r.captureId)
  assert.equal(new Set(photos.map(t=>t.sha256)).size,8)
  assert(photos.some(t=>!t.panorama)&&photos.some(t=>t.panorama))
  for(const p of photos)checkCapture(p)
  const p=photos[0]
  for(const change of [{url:p.url+'&token=reject'},{profile:'https://example.org/'},
    {verified:false},{sha256:''},{capturedAt:0},{license:'CC0-1.0'},{terms:''},
    {creator:'unknown'},{observations:''},{url:p.url+'#extra'},{thumbnail:p.url},
    {source:'https://cdn.example.org/photo.jpg'}]){
    assert.throws(()=>checkCapture({...p,...change}))
  }
})

async function levels(id){
  const m=nativeSites().find(s=>s.id===id),bytes=readFileSync(m.url)
  const near=await loadSite(m,bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
  return [near,silhouette(read('public/'+id+'-mid.json')),silhouette(read('models/far.json')[id])].map(obj=>{
    obj.position.set(m.x,m.groundM,m.z)
    obj.updateMatrixWorld(true)
    obj.traverse(c=>{if(c.isMesh)c.material.side=DoubleSide})
    return obj
  })
}
test('three distances preserve sill projection, separated fins, corner peak and a supported open crossing',async()=>{
  const mall=await levels('outlets')
  for(const [lod,obj] of (await levels(id)).entries()){
    const hit=(x,y,z,dx,dy,dz,target=obj)=>new Raycaster(
      new Vector3(site.x+x,site.groundM+y,site.z+z),new Vector3(dx,dy,dz)
    ).intersectObject(target,true)[0]?.distance??Infinity
    const height=(x,z)=>115-hit(x,115,z,0,-1,0)
    assert(Math.abs(height(6.91,.15)-site.heightM)<.02)
    assert(Math.abs(height(14.34+.26,.15)-site.heightM)<.02)
    assert(height(10,.15)<site.heightM-3)
    assert(height(12,7.8)>59&&height(9,9)<59)
    const z=d.firstSlabM+18*d.pitchM
    const lip=hit(-7.37,z+.16,25,0,0,-1)
    const pane=hit(-7.37,z+1.45,25,0,0,-1)
    assert(pane-lip>.29,[lod,lip,pane])
    assert(hit(31,56, -4,-1,0,0)+2< hit(31,63,-4,-1,0,0))
    // A ray beneath the bridge must travel freely between the two landings.
    assert(hit(33,3,31,-1,0,0)>48)
    for(const x of [11.8,14.31,16.94]){
      for(let s=15;s<=55.4;s+=.19){
        const clearance=hit(x,1,s,0,1,0)+1
        assert(clearance<=8.87,[lod,x,s,clearance])
        if(s>=20&&s<=50)assert(clearance>=8.83)
      }
      const landing=hit(x,10,46,0,0,1,mall[lod])
      assert(landing>7&&landing<9.66,[lod,x,landing])
    }
    for(const z of [16.99,51.74])assert(hit(8,2,z,1,0,0)<3.55)
    assert(height(39,14)>16&&height(46,14)>15)
  }
})
