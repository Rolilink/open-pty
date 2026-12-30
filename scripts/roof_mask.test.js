// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import {test} from 'node:test'
import * as T from 'three'
import {roofMask} from './roof_mask.mjs'

test('plan probes agree with Three.js rays across transforms and materials',()=>{
  const group=new T.Group()
  const box=new T.BoxGeometry(9,3,4)
  const part=new T.Mesh(box)
  const roof=new T.Mesh(new T.PlaneGeometry(10,3).toNonIndexed())
  group.add(part,roof)
  roof.position.set(-6,4,1.9)
  roof.rotation.x=-Math.PI/2
  part.rotation.z=.2
  group.position.set(-216.55,7,-516.3)
  group.scale.set(1.4,.9,.65)
  for(const turn of [0,.57])for(const side of [T.FrontSide,T.DoubleSide,T.BackSide]){
    group.rotation.y=turn
    group.updateMatrixWorld(true)
    for(const m of group.children)m.material.side=side
    const bounds=new T.Box3().setFromObject(group)
    const y=bounds.max.y+2
    const cells=new Set()
    for(let i=0;i<24;i++)for(let j=0;j<24;j++){
      const x=bounds.min.x+(i+.5)*(bounds.max.x-bounds.min.x)/24
      const z=bounds.min.z+(j+.5)*(bounds.max.z-bounds.min.z)/24
      const ray=new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,-1,0))
      if(ray.intersectObject(group)[0])cells.add(i*24+j)
    }
    assert.ok(cells.size>0&&cells.size<576)
    assert.deepEqual(roofMask(group,bounds,y),cells)
  }
})
