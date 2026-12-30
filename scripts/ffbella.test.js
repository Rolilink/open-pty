// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import test from 'node:test'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3,DoubleSide} from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {signedClearance} from './block_checks.mjs'
import {sceneViews} from './street_views.mjs'

const read=file=>JSON.parse(readFileSync(file))
const key='w383703904',id='ffbella',site=nativeSites().find(t=>t.id===id)
const plan=read('models/skyline/'+id+'.plan.json'),f=plan.features[key],p=plan.design.facadeProfile

test('F&F is the sole live owner, including the original tour stop',()=>{
  assert.deepEqual(site.replaces,[key])
  assert.equal(site.supersedes,key)
  assert.equal(nativeSites().filter(s=>s.replaces.includes(key)).length,1)
  assert.equal(read('models/centro.json').sites[key].model,id)
  assert(!Object.hasOwn(read('public/centro/0_-1.json'),key))
  assert.equal(f.tags['building:levels'],'52')
  assert.equal(plan.design.levels,52)
  assert.equal(f.version,9)
  assert.equal(f.tags.name,site.name)
  assert.equal(+f.tags.height,site.heightM)
  assert.equal(site.heightBasis,'OSM height tag')
  assert.equal(plan.extract.sha256,read('public/city/manifest.json').sha256)
  const t=read('public/city/0_-1.json').buildings.find(t=>t[0]===key)
  assert.deepEqual(t.slice(1,3),[243,'height'])
  for(const [x,z] of t[3][0])assert(f.p.some(([u,v])=>Math.hypot(u-x,v-z)<.013))
  const records=read('models/skyline/'+id+'.sources.json')
  const photos=records.filter(r=>r.sha256&&r.license.startsWith('CC-BY-SA-'))
  assert.equal(new Set(photos.map(t=>t.sha256)).size,13)
  assert.equal(photos.filter(r=>r.captureId&&r.observations&&r.license==='CC-BY-SA-4.0').length,11)
  assert.equal(photos.filter(r=>r.sha1&&r.license==='CC-BY-SA-3.0').length,2)
  assert(photos.every(r=>site.sources.includes(r.url)&&r.verified))
  assert.deepEqual(sceneViews().get(id).cameras,['C2-ffbella','street-centro-ffbella','street-centro-ffbella-detail'])
  assert(plan.terrain.rangeM[0]>=site.groundM&&plan.terrain.rangeM[1]<=site.groundM+site.foundationDepthM)
})

test('separate rotated corners, the split ledges and open drive survive all three LODs',async()=>{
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
    // Sample along a rotating local normal and just inside the outer
    // corner. At the next plate, the new corner must rise on the left
    // in plan. A sheared box or a mirrored helix fails these probes.
    const reach=(deg,z,offset=0)=>{
      const a=deg*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
      const start=new Vector3(site.x+42*c-offset*s,site.groundM+z,site.z-42*s-offset*c)
      const hit=new Raycaster(start,new Vector3(-c,0,s)).intersectObject(obj,true)[0]
      assert(hit,[lod,deg,z])
      return 42-hit.distance
    }
    const d=plan.design,base=d.firstSlabM+(d.podiumLevels-1)*d.pitchM
    assert.equal(d.levels-d.podiumLevels,40)
    assert.equal(p.turnDegrees,8.2)
    // Two degrees shy of each tip keeps the glass probe clear of the
    // projecting 185 mm silver return on the narrow crown floors.
    for(let n=0;n<40;n++){
      const angle=p.startDegrees+n*p.turnDegrees,h=base+(n+.5)*p.shaftPitchM
      const r=(p.shaftSideM-3.22*Math.max(0,n-p.taperStart))/2
      assert(Math.abs(reach(angle,h)-r)<.13,[lod,n,h])
      assert(Math.abs(reach(angle+43,h)-r/Math.cos(43*Math.PI/180))<.15,[lod,n,h])
      assert(Math.abs(reach(angle+43,h+1.32)-reach(angle+43,h-1.32))<.21)
    }
    const front=p.startDegrees+90
    const shelf=reach(front,d.firstSlabM+4*d.pitchM+.26,13)
    assert(shelf-reach(front,d.firstSlabM+4*d.pitchM+.26,1)>.88)
    assert(shelf-reach(front,d.firstSlabM+4*d.pitchM+2.1,13)>1.1)
    assert(reach(front,5.15)-reach(front,3.4) > 3.75)
    assert(reach(front,224)>reach(front,239)*3)
  }
})
