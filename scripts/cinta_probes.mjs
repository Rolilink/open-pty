// SPDX-License-Identifier: CC0-1.0
import * as T from 'three'

export function sample(line,probe,step=1) {
  for(let i=1;i<line.length;i++) {
    const [x,z]=line[i-1],[u,v]=line[i]
    const n=Math.ceil(Math.hypot(u-x,v-z)/step)
    for(let j=0;j<n;j++) probe(x+(u-x)*j/n,z+(v-z)*j/n)
  }
  probe(...line.at(-1))
}

export function triangles(objects,add) {
  for(const mesh of objects)mesh.traverse(o=>{
    if(!o.isMesh) return
    const {index,attributes:{position}}=o.geometry
    const p=i=>new T.Vector3().fromBufferAttribute(position,index?index.getX(i):i).applyMatrix4(o.matrixWorld)
    for(let i=0;i<(index?.count??position.count);i+=3)add(p(i),p(i+1),p(i+2))
  })
}

// Bucket the actual exported triangles for thousands of independent
// vertical probes on the paths, near furniture and underneath the spans.
export function surfaces(objects) {
  const buckets=new Map()
  const key=(i,j)=>i+j*10000
  const bin=x=>Math.floor(x/8)
  const add=(a,b,c)=>{
    const ux=b.x-a.x,uz=b.z-a.z,vx=c.x-a.x,vz=c.z-a.z
    const det=ux*vz-uz*vx
    if(Math.abs(det)<1e-8) return
    const surface={a,b,c,ux,uz,vx,vz,det}
    for(let i=bin(Math.min(a.x,b.x,c.x));i<=bin(Math.max(a.x,b.x,c.x));i++)
      for(let j=bin(Math.min(a.z,b.z,c.z));j<=bin(Math.max(a.z,b.z,c.z));j++){
        const k=key(i,j)
        if(!buckets.has(k))buckets.set(k,[])
        buckets.get(k).push(surface)
      }
  }
  triangles(objects,add)
  return (x,z,side=1)=>{
    const hits=[]
    for(const {a,b,c,ux,uz,vx,vz,det} of buckets.get(key(bin(x),bin(z)))??[]) {
      if(det*side>0)continue
      const dx=x-a.x,dz=z-a.z
      const u=(dx*vz-dz*vx)/det,v=(ux*dz-uz*dx)/det
      if(u>=-.0002&&v>=-.0002&&u+v<=1.0002) hits.push(a.y+u*(b.y-a.y)+v*(c.y-a.y))
    }
    return hits
  }
}
