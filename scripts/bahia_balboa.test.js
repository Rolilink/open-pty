// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3,DoubleSide} from 'three'
import {signedClearance} from './block_checks.mjs'
import {loadSite,nativeSites,silhouette} from '../src/native.js'

const read=file=>JSON.parse(readFileSync(file))
const ref='w918964589',id='bahiabalboa'
const sites=nativeSites(),m=sites.find(s=>s.id===id)
const plan=read('models/skyline/'+id+'.plan.json'),f=plan.features[ref],d=plan.design
test('Bahía Balboa has a single owner and stays outside the confirmed floor count',()=>{
  assert.deepEqual(m.replaces,[ref])
  assert.equal(sites.filter(s=>s.replaces.includes(ref)).length,1)
  const survey=read('models/streets.json').survey[ref]
  assert.ok(survey.areas.includes('Balboa')&&survey.areas.includes('Paitilla'))
  assert.equal(survey.levels,null)
  assert.equal(survey.status,'unknown')
  assert.equal(m.heightBasis,'Model estimate')
  assert.ok(d.estimated&&d.levelBasis==='Visual estimate')
  assert.ok(!('height' in f.tags)&&!('building:levels' in f.tags))
  assert.equal(plan.extract.sha256,read('public/city/manifest.json').sha256)
  const base=read('public/city/0_-1.json').buildings.find(r=>r[0]===ref)
  assert.deepEqual(base.slice(1,3),[6,'type'])
  for(const [x,z] of base[3][0])assert.ok(f.p.some(([a,b])=>Math.hypot(a-x,b-z)<.013))
  const refs=read('models/skyline/'+id+'.sources.json')
  const pictures=refs.filter(s=>s.title.startsWith('File:Mapillary'))
  assert.ok(new Set(pictures.map(s=>s.sha1)).size>=12)
  assert.ok(pictures.every(s=>s.verified&&s.creator==='edward'&&s.license==='CC-BY-SA-4.0'))
  assert.ok(refs.slice(1).every(s=>m.sources.includes(s.url)))
  const [lo,hi]=plan.terrain.rangeM
  assert.ok(lo>=m.groundM&&hi<=m.groundM+m.foundationDepthM)
})

test('three export distances preserve the narrow galleries, end wall and stepped crown',async()=>{
  const bytes=readFileSync(m.url)
  const near=await loadSite(m,bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
  const list=[near,silhouette(read('public/'+id+'-mid.json')),silhouette(read('models/far.json')[id])]
  const [a,b]=f.p[7],[u,v]=f.p[6],len=Math.hypot(u-a,v-b)
  const dx=(u-a)/len,dz=(v-b)/len
  // Origin of the frontage after the envelope's .52 m inward offset.
  const point=(s,t,y)=>new Vector3(296.566+s*dx+t*dz,m.groundM+y,-541.423+s*dz-t*dx)
  const center=(d.facadeProfile.left+d.facadeProfile.right)/2
  const top=d.firstSlabM+(d.levels-1)*d.pitchM
  for(const [lod,obj] of list.entries()){
    obj.position.set(m.x,m.groundM,m.z)
    obj.updateMatrixWorld(true)
    const xyz=new Vector3()
    let margin=Infinity
    obj.traverse(child=>{
      if(!child.isMesh)return
      child.material.side=DoubleSide
      const positions=child.geometry.getAttribute('position')
      for(let k=0;k<positions.count;k++){
        xyz.fromBufferAttribute(positions,k).applyMatrix4(child.matrixWorld)
        margin=Math.min(margin,signedClearance(xyz.x,xyz.z,f.p))
      }
    })
    assert.ok(margin>=-.02,[lod,'lot',margin].join(' '))
    const front=(s,h)=>new Raycaster(point(s,0,h),
      new Vector3(dz,0,-dx)).intersectObject(obj,true)[0]?.distance
    for(const story of [3,12,25]){
      const z=d.firstSlabM+(story-1)*d.pitchM
      const core=front(center+2.18,z+2.07)
      assert.ok(core>13.3&&core<13.8,[lod,story,core])
      for(const x of [11.7,34.12]){
        const glass=front(x,z+2.07),lip=front(x,z+.101)
        assert.ok(glass>core+1.9&&glass>lip+1.74,[lod,story,x,glass,lip])
      }
    }
    const roof=s=>112-new Raycaster(point(s,17,112),new Vector3(0,-1,0)).intersectObject(obj,true)[0]?.distance
    assert.ok(Math.abs(roof(center)-d.heightM)<.02,[lod,'crown',roof(center)])
    assert.ok(Math.abs(roof(center-8)-top-2.94)<.03,[lod,'upper step',roof(center-8)])
    assert.ok(Math.abs(roof(11.71)-top-.202)<.02,[lod,'ledge',roof(11.71)])
  }
})

test('the elevated approach is above its own deck, distinct from street level',()=>{
  const src=readFileSync('src/main.js','utf8')
  const row=src.split('\n').find(line=>line.includes("['C1-bahia-elevado',"))
  const [x,z,d,b,p,y]=row.trim().slice(1,-2).split(',').slice(2).map(Number)
  const rad=a=>a*Math.PI/180
  const r=d*Math.cos(rad(p))
  const a=x+r*Math.sin(rad(b)),q=z+r*Math.cos(rad(b)),h=y+d*Math.sin(rad(p))
  const deck=read('public/avenidas.json').ways.find(w=>w.id==74465912)
  assert.ok(deck.bridge)
  assert.ok(deck.points.some(([u,v,w])=>Math.hypot(u-a,w-q,v+1.69-h)<.01))
  assert.ok(src.includes("||id==='C1-bahia-elevado'"))
  assert.ok(src.includes("['street-centro-bahiabalboa-detail',"))
})
