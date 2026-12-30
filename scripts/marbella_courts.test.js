// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3,DoubleSide} from 'three'
import {signedClearance} from './block_checks.mjs'
import {loadSite,nativeSites,silhouette} from '../src/native.js'

const read=file=>JSON.parse(readFileSync(file))
const sites=nativeSites()
const levels=read('models/far.json')
const survey=read('models/streets.json')
for(const [id,ref,tile] of [['bayfront','w105559827','-1_-1'],['grandbay','w146656965','0_-1']]){
  const m=sites.find(s=>s.id===id),root='models/skyline/'+id
  const plan=read(root+'.plan.json'),d=plan.design,f=plan.features[ref]
  const p=d.facadeProfile
  test(id+' has one owner, versioned photos and no fictitious measured floor count',()=>{
    assert.deepEqual(m.replaces,[ref])
    assert.equal(sites.filter(s=>s.replaces.includes(ref)).length,1)
    assert.equal(survey.survey[ref].levels,null)
    assert.equal(survey.survey[ref].status,'unknown')
    assert.ok(!survey.sites[ref])
    assert.equal(m.heightBasis,'Model estimate')
    assert.equal(d.levelBasis,'Visual estimate')
    assert.ok(!('building:levels' in f.tags)&&!('height' in f.tags))
    assert.equal(m.heightM,d.heightM)
    assert.equal(f.tags.name,m.name)
    assert.equal(plan.extract.sha256,read('public/city/manifest.json').sha256)
    const base=read('public/city/'+tile+'.json').buildings.find(r=>r[0]===ref)
    assert.equal(base[2],'type')
    assert.equal(base[1],15)
    for(const [x,z] of base[3][0])assert.ok(f.p.some(([a,b])=>Math.hypot(a-x,b-z)<.013))
    const refs=read(root+'.sources.json')
    assert.ok(refs.every(s=>s.verified))
    assert.ok(refs.filter(s=>s.title.startsWith('File:Mapillary')).length>=5)
    assert.ok(refs.find(s=>s.title==='File:Panama Low.jpg'))
    assert.ok(refs.slice(1).every(s=>m.sources.includes(s.url)))
    const [lo,hi]=plan.terrain.rangeM
    assert.ok(lo>=m.groundM&&hi<=m.groundM+m.foundationDepthM)
  })
  test(id+' keeps an open court, continuous side wings and a visible balcony return in all exports',async()=>{
    const bytes=readFileSync(m.url)
    const near=await loadSite(m,bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
    const list=[near,silhouette(read('public/'+id+'-mid.json')),silhouette(levels[id])]
    const [a,b]=f.p.find(([x,z])=>x<d.frontXZ[0]&&Math.abs(d.frontXZ[1]-z)<2)
    const [u,v]=f.p.find(([x,z])=>x>d.frontXZ[0]&&Math.abs(d.frontXZ[1]-z)<2)
    const len=Math.hypot(u-a,v-b),dx=(u-a)/len,dz=(v-b)/len
    const start=p.setback+.52,step=p.depth/p.bays
    const low=d.firstSlabM+(p.firstTier-1)*d.pitchM
    const high=low+p.openTiers*d.pitchM
    for(const [lod,obj] of list.entries()){
      obj.position.set(m.x,m.groundM,m.z)
      obj.updateMatrixWorld(true)
      const xyz=new Vector3()
      let margin=Infinity,roof=-Infinity
      obj.traverse(child=>{
        if(!child.isMesh)return
        child.material.side=DoubleSide
        const a=child.geometry.getAttribute('position')
        for(let k=0;k<a.count;k++){
          xyz.fromBufferAttribute(a,k).applyMatrix4(child.matrixWorld)
          margin=Math.min(margin,signedClearance(xyz.x,xyz.z,f.p))
          roof=Math.max(roof,xyz.y-m.groundM)
        }
      })
      assert.ok(margin>=-.02,[id,lod,'encroachment',margin].join(' '))
      assert.ok(Math.abs(roof-m.heightM)<.02,[id,lod,'roof height',roof].join(' '))
      const hit=(bay,h)=>{
        const depth=start+step*bay
        return new Raycaster(new Vector3(u+dz*depth+dx*5,m.groundM+h,v-dx*depth+dz*5),
          new Vector3(-dx,0,-dz)).intersectObject(obj)
      }
      for(const j of [p.firstOpen+.48,p.lastOpen-.42]){
        for(const t of [.29,.72]){
          const h=low+(high-low)*t
          assert.equal(hit(j,h).length,0,[id,lod,'glass behind opening',j,h].join(' '))
          assert.ok(hit(p.firstOpen-.5,h).length&&hit(p.lastOpen+.5,h).length,'side walls')
        }
        assert.ok(hit(j,low-1.5).length&&hit(j,high+1.5).length,'missing slab transition')
      }
      // The court level has a real forward rim even in the smallest file.
      const lip=hit(p.firstOpen-.5,low+.071)[0]
      const glass=hit(p.firstOpen-.5,low+2.1)[0]
      assert.ok(glass.distance-lip.distance>.32,[id,lod,glass.distance,lip.distance])
    }
  })
}
