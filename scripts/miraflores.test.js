// SPDX-License-Identifier: MIT
import {Raycaster,Vector3,DoubleSide} from 'three'
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {sceneViews,engineViews} from './street_views.mjs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {grade} from './display_grade.mjs'
import {surfaces} from './cinta_probes.mjs'

const bytes=p=>Uint8Array.from(readFileSync(p)).buffer
const objects=new Map()
const read=f=>JSON.parse(readFileSync(f))
const sites=nativeSites()
const allFar=read('models/far.json')
async function layers(id) {
  const m=sites.find(s=>s.id===id)
  const levels={
    near:await loadSite(m,bytes(m.url)),
    mid:silhouette(read('public/'+id+'-mid.json')),
    far:silhouette(allFar[id])
  }
  objects.set(id,levels)
  return Object.fromEntries(Object.entries(levels).map(([level,obj])=>{
    obj.position.set(m.x,m.groundM,m.z)
    obj.updateMatrixWorld(true)
    return [level,surfaces([obj])]
  }))
}
const lanes=await layers('miracanal')
await layers('miraflores')
function xz(u,v){
  const c=1/Math.hypot(1,1.025)
  return [-7867.518+c*(u+1.025*v),-2932.746+c*(1.025*u-v)]
}
const nearest=(hits,y)=>hits.reduce((a,b)=>Math.abs(a-y)<Math.abs(b-y)?a:b,Infinity)

// Approximate probe positions in the scene frame, rounded to 10 cm.
// Gate axes from © OpenStreetMap contributors, ODbL 1.0.
// See models/skyline/miracanal.sources.json for the twelve way revisions.
const gates=[
  ['w69545329',[-367.3,9.1],[-374.6,28.1],[-366,41.3]],
  ['w854668042',[-338.4,9.1],[-346.9,28.4],[-337.6,41.3]],
  ['w69546000',[-33.3,9.5],[-40.6,26.7],[-33.2,41.4]],
  ['w69963271',[-5.4,9.5],[-14.6,26],[-6.4,41.4]],
  ['w206283728',[321.5,10],[313.4,26.2],[321.3,41.5]],
  ['w69545427',[397.1,10.1],[390.6,28],[395.1,41.5]],
  ['w69545345',[-369.8,-40.5],[-376.8,-23.6],[-367.3,-7.2]],
  ['w854668044',[-341,-40.5],[-348,-22.7],[-338.3,-6.9]],
  ['w69546001',[-30.6,-40.7],[-40.1,-24.8],[-31.7,-7.7]],
  ['w206283729',[-6.7,-40.8],[-14.8,-25.4],[-6.2,-8.3]],
  ['w206283727',[321.5,-41],[313.1,-26.3],[322.1,-9]],
  ['w69545326',[398.7,-41],[392.4,-25.9],[396.3,-9.4]]
]
const at=(probe,u,v,level)=>nearest(probe(...xz(u,v)),level)

for(const [tier,p] of Object.entries(lanes)){
  test('Miraflores · 24 gate leaves span the correct reaches · '+tier,()=>{
    for(const [i,[ref,a,m,b]] of gates.entries()){
      const top=[19.4,19.4,19.4,19.4,13.55,9.05][i%6]
      for(const tip of [a,b])for(let n=1;n<40;n++){
        const t=n/40
        const u=m[0]+(tip[0]-m[0])*t,v=m[1]+(tip[1]-m[1])*t
        assert(Math.abs(at(p,u,v,top)-top)<.015,ref+' at '+t)
      }
    }
  })

  test('Miraflores · chamber surfaces, lake, outfall and terrain · '+tier,()=>{
    for(const side of [-1,1])for(const [a,b,y] of [
      [-393,-379,16.82],[-357,-351,16.82],[-332,-44,side===1?12.10:14.90],
      [-27,-17,14.90],[-2,310,10.2],[325,386,6.35],[402,407,4.18],
      [408,448,u=>4.18-(u-408)*1.14/40],[448,459,u=>3.04-(u-448)*.04/12]
    ]){
      for(let u=a;u<=b;u+=.7)for(const edge of [13,18,24,31,37]){
        const v=side*edge,[x,z]=xz(u,v)
        const expected=typeof y==='function'?y(u):y
        const actual=at(p,u,v,expected)
        assert(Math.abs(actual-expected)<.013,'Missing pool at '+[u,v,expected,actual])
        assert(grade(x,z)<=actual+.006,'Ground cuts water at '+[x,z])
      }
    }
  })

  test('Miraflores · control house has two through arches and one blind recess · '+tier,()=>{
    const scene=objects.get('miraflores')[tier]
    scene.traverse(m=>{
      if(m.isMesh)for(const material of [m.material].flat())material.side=DoubleSide
    })
    const direction=new Vector3(-1.025,0,1).normalize()
    for(let u=-17;u<=17;u+=.5)for(const v of [-5,-2,0,2,5]){
      assert(Math.abs(at(p,u,v,19.4)-19.4)<.01,'Discontinuous island')
    }
    for(const [u,blind] of [[-.45,false],[-14.45,false],[13.9,true]]){
      for(const shift of [-.25,0,.25]){
        const [x,z]=xz(u+shift,6.3)
        const ray=new Raycaster(new Vector3(x,21.05,z),direction,0,12.6)
        assert.equal(ray.intersectObject(scene,true).length>0,blind,'Arch '+[u,shift])
      }
    }
  })
}

test('Miraflores · release includes both sets of inspection cameras',()=>{
  const views=sceneViews(),rows=engineViews()
  for(const id of ['miraflores','miracanal']){
    const v=views.get(id)
    const walk='street-canal-'+id
    assert.deepEqual(v.cameras,['Z3-'+id,walk,walk+'-detail'])
    assert.equal(v.tile,'-4_-2')
    assert.deepEqual(rows.filter(r=>r.cameras[0]===v.cameras[0]),[v])
  }
})

test('Miraflores · earlier inspection order survives the visitor retrofit', async()=>{
  const {sceneViews}=await import('./street_views.mjs')
  const ids=[...sceneViews().keys()]
  assert.deepEqual(ids.slice(ids.indexOf('amadorpatio'),ids.indexOf('mirataller')+1),
    ['amadorpatio','miraflores','miracanal','mirador','miracine','miraloma','miracalle','mirataller'])
})
