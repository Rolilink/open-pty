// SPDX-License-Identifier: CC0-1.0
// Same 24 by 24 vertical rays as the reference sampler. Reject triangles
// outside each ray's plan coordinates before Three.js intersection work.
import * as T from 'three'
import assert from 'node:assert/strict'

const cells=24

function *probes(full,y){
  for(let i=0;i<cells;i++)for(let j=0;j<cells;j++){
    const x=full.min.x+(i+.5)*(full.max.x-full.min.x)/cells
    const z=full.min.z+(j+.5)*(full.max.z-full.min.z)/cells
    yield new T.Ray(new T.Vector3(x,y,z),new T.Vector3(0,-1,0))
  }
}

export function roofMask(model,full,y){
  const rays=[...probes(full,y)],occupied=new Set()
  const scaleX=cells/(full.max.x-full.min.x),scaleZ=cells/(full.max.z-full.min.z)
  const a=new T.Vector3(),b=a.clone(),c=a.clone(),hit=a.clone()
  const p=a.clone(),q=a.clone(),r=a.clone()
  assert.ok(Number.isFinite(scaleX+scaleZ))
  model.traverse(mesh=>{
    if(!mesh.isMesh || !(mesh.layers.mask&1))return
    // Exported sites are static, single-material meshes. Fail loudly for
    // new rendering modes that need their own intersection rules.
    const {geometry,material,matrixWorld}=mesh
    assert(!mesh.isInstancedMesh&&!mesh.isSkinnedMesh&&!Array.isArray(material))
    const {index,drawRange,attributes:{position}}=geometry
    const local=new T.Matrix4().copy(matrixWorld).invert()
    const localRays=rays.map(ray=>ray.clone().applyMatrix4(local))
    const end=Math.min(index?.count??position.count,drawRange.start+drawRange.count)
    for(let k=drawRange.start;k+2<end;k+=3){
      mesh.getVertexPosition(index?index.getX(k):k,a)
      mesh.getVertexPosition(index?index.getX(k+1):k+1,b)
      mesh.getVertexPosition(index?index.getX(k+2):k+2,c)
      p.copy(a).applyMatrix4(matrixWorld)
      q.copy(b).applyMatrix4(matrixWorld)
      r.copy(c).applyMatrix4(matrixWorld)
      // Include edges. The margin is in cells, never a hit tolerance.
      const left=Math.max(0,Math.ceil((Math.min(p.x,q.x,r.x)-full.min.x)*scaleX-.500001))
      const right=Math.min(cells-1,Math.floor((Math.max(p.x,q.x,r.x)-full.min.x)*scaleX-.499999))
      if(left>right)continue
      const top=Math.max(0,Math.ceil((Math.min(p.z,q.z,r.z)-full.min.z)*scaleZ-.500001))
      const bottom=Math.min(cells-1,Math.floor((Math.max(p.z,q.z,r.z)-full.min.z)*scaleZ-.499999))
      for(let i=left;i<=right;i++)for(let j=top;j<=bottom;j++){
        const key=i*cells+j
        if(occupied.has(key))continue
        const ray=localRays[key]
        const point=material.side===T.BackSide?ray.intersectTriangle(c,b,a,true,hit):
          ray.intersectTriangle(a,b,c,material.side===T.FrontSide,hit)
        if(point)occupied.add(key)
      }
    }
  })
  return occupied
}
