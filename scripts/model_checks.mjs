// Physical checks shared by the Calidonia Blender scene tests.
import assert from 'node:assert/strict'
import * as T from 'three'

function sample(line,probe,step=1) {
  for(let i=1;i<line.length;i++){
    const [x,z]=line[i-1],[u,v]=line[i]
    const n=Math.ceil(Math.hypot(u-x,v-z)/step)
    for(let j=0;j<n;j++)probe(x+(u-x)*j/n,z+(v-z)*j/n)
  }
  probe(...line.at(-1))
}
const ray=(x,z,top=320)=>new T.Raycaster(new T.Vector3(x,top,z),new T.Vector3(0,-1,0))
const at=(o,x,z,y)=>ray(x,z,y).intersectObject(o,true)[0]?.point.y
function close(a,b,eps=.011) {
  assert.ok(Math.abs(a-b)<eps,[a,b].join(' vs '))
}
function inside(x,z,ring) {
  let inLot=false
  for(let i=1;i<ring.length;i++) {
    const [u,v]=ring[i-1],[w,q]=ring[i]
    if((v>z)!==(q>z) && x<u+(w-u)*(z-v)/(q-v))inLot=!inLot
  }
  return inLot
}
// The lightweight meshes round each horizontal coordinate to centimetres.
// Permit half the diagonal of a quantisation cell, only at the boundary.
function within(x,z,ring,tolerance) {
  if(inside(x,z,ring))return true
  for(let j=1;j<ring.length;j++) {
    const [a,b]=ring[j-1],[u,v]=ring[j]
    const dx=u-a,dz=v-b
    const t=Math.min(1,Math.max(0,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
    if(Math.hypot(x-a-t*dx,z-b-t*dz)<=tolerance)return true
  }
  return false
}
function shapeStats(o,ring,id,lod) {
  const p=new T.Vector3()
  let count=0
  o.traverse(child=>{
    if(!child.isMesh)return
    const g=child.geometry
    const pos=g.attributes.position
    assert.equal(pos.count,g.attributes.color.count)
    count+=(g.index?.count??pos.count)/3
    for(let k=0;k<pos.count;k++) {
      p.fromBufferAttribute(pos,k).applyMatrix4(child.matrixWorld)
      assert.ok([p.x,p.y,p.z].every(Number.isFinite))
      if(ring)assert.ok(within(p.x,p.z,ring,lod===2?.00001:.00708),id+' outside its plot at '+p.toArray())
    }
  })
  return count
}

// In Calidonia the relief consists of 50 m triangles. A linear facet
// reaches its extrema at an outline vertex, a grid node or an edge crossing.
function plotHeights(ring,ground) {
  const xs=ring.map(p=>p[0]),zs=ring.map(p=>p[1])
  const values=ring.map(([x,z])=>ground(x,z))
  for(let x=Math.ceil(Math.min(...xs)/50)*50;x<=Math.max(...xs);x+=50)
    for(let z=Math.ceil(Math.min(...zs)/50)*50;z<=Math.max(...zs);z+=50)
      if(inside(x,z,ring))values.push(ground(x,z))
  for(let i=1;i<ring.length;i++) {
    const [a,b]=ring[i-1],[c,d]=ring[i]
    for(const [j,k] of [[a,c],[b,d],[a+b,c+d]]) {
      for(let e=Math.floor(Math.min(j,k)/50)+1;e<Math.max(j,k)/50;e++) {
        const t=(50*e-j)/(k-j)
        values.push(ground(a+(c-a)*t,b+(d-b)*t))
      }
    }
  }
  return [Math.min(...values),Math.max(...values)]
}

export {sample,ray,at,close,inside,within,shapeStats,plotHeights}
