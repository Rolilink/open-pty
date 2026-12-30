// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import test from 'node:test'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3,DoubleSide} from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {signedClearance} from './block_checks.mjs'
import {sceneViews} from './street_views.mjs'

const read=file=>JSON.parse(readFileSync(file))
const plaza='plazapaitilla',north='paitillanorte'
const plan=id=>read('models/skyline/'+id+'.plan.json')
const lookup=id=>nativeSites().find(t=>t.id===id)
const survey=read('models/streets.json').survey
const lots={[plaza]:['w387015498','w919360748'],[north]:['w919360747']}

test('two plaza outlines and the neighboring glass building each have one owner and no invented floor survey',()=>{
  const photos=new Set()
  for(const [id,keys] of Object.entries(lots)){
    const site=lookup(id),p=plan(id)
    assert.deepEqual(site.replaces,keys)
    assert.equal(site.heightBasis,'Model estimate')
    assert.equal(p.extract.sha256,read('public/city/manifest.json').sha256)
    for(const key of keys){
      const f={...p.features,...p.adjacent}[key]
      assert.equal(nativeSites().filter(s=>s.replaces.includes(key)).length,1)
      assert.equal(survey[key].levels,null)
      assert.equal(f.tags['building:levels'],undefined)
      const t=read('public/city/0_-1.json').buildings.find(b=>b[0]===key)
      for(const [x,z] of t[3][0])assert(f.p.some(([u,v])=>Math.hypot(u-x,v-z)<.013))
      const [min,max]=p.terrain.viewerEdges[key]
      assert(min>=site.groundM&&max<=site.groundM+site.foundationDepthM)
    }
    const frames=read('models/skyline/'+id+'.sources.json').filter(r=>r.captureId)
    assert.equal(new Set(frames.map(t=>t.sha256)).size,id===plaza?13:6)
    assert(frames.every(r=>site.sources.includes(r.url)&&r.license==='CC-BY-SA-4.0'))
    frames.forEach(r=>photos.add(r.captureId))
    assert.deepEqual(sceneViews().get(id).cameras,['C1-'+id,'street-centro-'+id,'street-centro-'+id+'-detail'])
  }
  assert.equal(photos.size,17)
  assert.equal(plan(plaza).features.w387015498.tags.name,'Plaza Paitilla')
  assert.equal(plan(north).features.w919360747.tags.name,undefined)
})

async function exportsFor(id,inspect){
  const site=lookup(id),p=plan(id),lots=Object.values({...p.features,...p.adjacent})
  const bytes=readFileSync(site.url)
  const close=await loadSite(site,bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
  const list=[close,silhouette(read('public/'+id+'-mid.json')),silhouette(read('models/far.json')[id])]
  for(const [lod,obj] of list.entries()){
    obj.position.set(site.x,site.groundM,site.z)
    obj.updateMatrixWorld(true)
    let margin=Infinity
    obj.traverse(c=>{
      if(!c.isMesh)return
      c.material.side=DoubleSide
      const pos=c.geometry.getAttribute('position'),v=new Vector3()
      for(let i=0;i<pos.count;i++){
        v.fromBufferAttribute(pos,i).applyMatrix4(c.matrixWorld)
        margin=Math.min(margin,Math.max(...lots.map(f=>signedClearance(v.x,v.z,f.p))))
      }
    })
    assert(margin>-.015,[lod,'footprint',margin])
    function distance(a,h,side='west'){
      const x=side==='west'?-90:a,y=side==='west'?a:-90
      const from=new Vector3(site.x+x,site.groundM+h,site.z-y)
      const ray=side==='west'?new Vector3(1,0,0):new Vector3(0,0,-1)
      const hit=new Raycaster(from,ray).intersectObject(obj,true)[0]
      assert(hit,[id,lod,a,h,side])
      return hit.distance
    }
    inspect(distance,lod)
  }
}

test('the arcade, stepped glazing, two wall ends and second wing read at all loading distances',async()=>{
  await exportsFor(plaza,(d,lod)=>{
    const q=plan(plaza).design.facadeProfile
    const bay=i=>q.shopTopM+i*q.apartmentPitchM
    assert(d(2.3,4.29)-d(2.3,7.39)>3.8,[lod,'arcade'])
    assert(d(-1.21,bay(3)+1.88)-d(-1.21,bay(1)+1.88)>.55,[lod,'step'])
    assert(d(-14.4,bay(5)+2.21)-d(-14.4,bay(5)+.29)>2.16,[lod,'balcony'])
    const middle=d(-15.47,28.73,'south')
    for(const x of [-22.51,-6.29])assert(middle-d(x,28.73,'south')>2.64,[lod,'wall',x])
    assert(d(21.63,bay(6)+1.87,'south')-d(21.63,bay(6)+.21,'south')>2.24,[lod,'second stack'])
  })
})

test('the northern garage has a recessed drive, four screened slots and a projecting center pier',async()=>{
  await exportsFor(north,(d,lod)=>{
    assert(d(8.14,3.26)-d(8.14,5.95)>6.72,[lod,'drive'])
    for(let i=0;i<4;i++){
      const y=6.07+i*(18.57-6.07-.24)/4
      const delta=d(15.23,y+1.81)-d(15.23,y+.95)
      assert(delta>.055,[lod,i,delta])
    }
    assert(d(5.19,26.6)-d(.51,26.6)>.22,[lod,'center pier'])
  })
})
