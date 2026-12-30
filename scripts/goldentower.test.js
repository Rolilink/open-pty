// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import test from 'node:test'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3,DoubleSide} from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {signedClearance} from './block_checks.mjs'
import {sceneViews} from './street_views.mjs'

const read=file=>JSON.parse(readFileSync(file))
const key='w385314605',id='goldentower',site=nativeSites().find(t=>t.id===id)
const plan=read('models/skyline/'+id+'.plan.json'),f=plan.features[key],p=plan.design.facadeProfile

test('Golden Tower keeps the Via Italia parent separate from Decapolis',()=>{
  assert.deepEqual(site.replaces,[key])
  assert.equal(nativeSites().filter(s=>s.replaces.includes(key)).length,1)
  assert.equal(f.tags.tourism,'hotel')
  assert.equal(f.version,4)
  assert.equal(f.tags.name,undefined)
  assert.equal(read('models/streets.json').survey[key].levels,null)
  assert.equal(site.heightBasis,'Model estimate')
  assert.equal(plan.extract.sha256,read('public/city/manifest.json').sha256)
  const t=read('public/city/0_-1.json').buildings.find(t=>t[0]===key)
  assert.deepEqual(t.slice(1,3),[6,'type'])
  for(const [x,z] of t[3][0])assert(f.p.some(([u,v])=>Math.hypot(u-x,v-z)<.013))
  const frames=read('models/skyline/'+id+'.sources.json').filter(r=>r.captureId)
  assert.equal(new Set(frames.map(t=>t.sha256)).size,8)
  assert(frames.every(r=>site.sources.includes(r.url)&&r.license==='CC-BY-SA-4.0'))
  assert(frames.some(r=>r.observations.includes('identifies Hotel Las Américas')))
  assert.deepEqual(sceneViews().get(id).cameras,['C1-goldentower','street-centro-goldentower','street-centro-goldentower-detail'])
  assert(plan.terrain.rangeM[0]>=site.groundM&&plan.terrain.rangeM[1]<=site.groundM+site.foundationDepthM)
})

// Sample the curved frontage by distance, independently of the triangle layout.
function sample(s){
  const c=p.controlXY,path=[c[0]],len=([x,y],[u,v])=>Math.hypot(x-u,y-v)
  for(let i=1;i<c.length;i++)for(const t of [.25,.75]){
    path.push(c[i].map((v,k)=>t*v+(1-t)*c[i-1][k]))
  }
  path.push(c.at(-1))
  for(let i=1;i<path.length;i++){
    const a=path[i-1],b=path[i],d=len(a,b)
    if(s>d){s-=d;continue}
    const u=(b[0]-a[0])/d,v=(b[1]-a[1])/d
    return [a[0]+s*u,a[1]+s*v,v,-u]
  }
  throw Error('Outside façade')
}

test('the diagonal step, slot recesses and curved returns survive all three exports',async()=>{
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
        margin=Math.min(margin,signedClearance(v.x,v.z,f.p))
      }
    })
    assert(margin>-.015,[lod,'footprint',margin])
    function depth(s,h){
      const [a,b,u,v]=sample(s)
      const from=new Vector3(site.x+a+u*5,site.groundM+h,site.z-b-v*5)
      const hit=new Raycaster(from,new Vector3(-u,0,v)).intersectObject(obj,true)[0]
      assert(hit,[lod,s,h])
      return 5-hit.distance
    }
    // An oblique joint changes which side of the screen a point belongs to.
    const low=depth(27.28,29.61),high=depth(27.28,85.63)
    assert(high-low>.3,[lod,'seam',low,high])
    for(const j of [0,7,12,18]){
      const z=p.shaftStartM+j*p.slotPitchM
      for(const [s,limit] of [[12.08,.23],[38.31,.58],[46.5,.52]]){
        const face=depth(s,z+1.4),slot=depth(s,z+3.06)
        assert(face-slot>limit,[lod,j,s,face,slot])
      }
    }
    const shade=depth(36.19,4.97),lobby=depth(36.19,2.31)
    assert(shade-lobby>2.45,[lod,'entrance',shade,lobby])
    const pier=depth(34.12,19.84),behind=depth(36.91,19.84)
    assert(pier-behind>.97,[lod,'piers',pier,behind])
  }
})
