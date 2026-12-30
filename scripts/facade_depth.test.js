// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import {depthSummary} from './facade_depth.mjs'
import {loadBlock} from './block_checks.mjs'

test('measure the mesh independent of color, orientation, ground, caps and indexing',()=>{
  const root=new T.Group()
  root.position.set(-10,6.2,-520)
  root.rotation.y=1.05
  const slab=(y,depth,indexed=true)=>{
    const g=new T.BoxGeometry(8,.2,depth)
    const mesh=new T.Mesh(indexed?g:g.toNonIndexed(),new T.MeshBasicMaterial())
    mesh.position.y=y
    root.add(mesh)
    return mesh
  }
  slab(97,1.92)
  slab(4,2.21)
  slab(55,.02)
  assert.deepEqual(depthSummary(root,100),{planes:0,medianM:null,maxM:null})
  const feature=slab(50,1.22,false)
  slab(40,.88)
  slab(40,.25)
  const expected={planes:2,medianM:1.05,maxM:1.22}
  assert.deepEqual(depthSummary(root,100),expected)
  feature.material.color.set('#345260')
  assert.deepEqual(depthSummary(root,100),expected)
})

const ids=["bac","rocamar","colores","green43","belle43","vista42","meridien","vistamarina","bicsa68","princesa","villamar","contraloria","davivienda","delfinesmar","gusromares","waters","delfinesnorte","parqueurraca"]
const {sites}=await loadBlock('balboaeste',ids)
// Site-specific regression against the design of this group. No general
// pass/fail limit is appropriate for unrelated façades.
for(const id of ids)test(id+' retains the designed slab or fin section at near and middle range',()=>{
  const {plan,heightM,levels}=sites[id]
  const intended=plan.design.balconyM??plan.design.facadeProfile.projectionM
  for(const mesh of levels.slice(1)){
    const {maxM,planes}=depthSummary(mesh,heightM)
    assert.ok(planes>=2&&Math.abs(maxM-intended)<.065,id+' expected '+intended+' m, found '+maxM+' m')
  }
})

test('Le Méridien has an open recess in the end wall, including at middle range',()=>{
  const {plan,groundM,levels}=sites.meridien
  const {firstSlabM,pitchM,revealM}=plan.design
  // Outside the east wall, between two courses, shoot three parallel rays.
  const ring=plan.features[plan.baseFeature].p
  const [a,b]=ring.slice(5,7).map(([x,z])=>new T.Vector3(x,0,z))
  const tangent=b.clone().sub(a).normalize()
  const normal=new T.Vector3(-tangent.z,0,tangent.x)
  const center=a.clone().lerp(b,.5).addScaledVector(normal,4)
  center.y=groundM+firstSlabM+15.5*pitchM
  for(const mesh of levels.slice(1)){
    const hit=delta=>{
      const origin=center.clone().addScaledVector(tangent,delta)
      const ray=new T.Raycaster(origin,normal.clone().negate())
      const [first]=ray.intersectObject(mesh,true)
      assert.ok(first,'missing end wall')
      return first.distance
    }
    const back=hit(0)
    for(const side of [-6,6]){
      const relief=back-hit(side)
      assert.ok(Math.abs(relief-revealM)<.13,'expected '+revealM+' m reveal, got '+relief)
    }
  }
})
