// SPDX-License-Identifier: CC0-1.0
// Report dimensions of actual horizontal underside faces, in local metres.
// A returned slab width is evidence of geometry only. It says nothing about
// whether that measurement matches a particular real-world projection.
import {Vector3} from 'three'

export function soffits(object,height){
  const rows=new Map()
  const v=[new Vector3(),new Vector3(),new Vector3()]
  const a=new Vector3(),b=new Vector3(),normal=new Vector3()
  object.updateMatrixWorld(true)
  object.traverse(o=>{
    if(!o.isMesh)return
    const {index,attributes:{position:p}}=o.geometry
    for(let k=0;k<(index?.count??p.count);k+=3){
      for(let i=0;i<3;i++)v[i].fromBufferAttribute(p,index?index.getX(k+i):k+i).applyMatrix4(o.matrixWorld)
      const y=v[0].y-object.position.y
      // Ignore foundations, entrances and roof caps. Sample the shaft.
      if(y<height*.2||y>height*.9||v.some(t=>Math.abs(t.y-v[0].y)>.006))continue
      a.subVectors(v[1],v[0])
      b.subVectors(v[2],v[0])
      if(normal.crossVectors(a,b).y>=0)continue
      const [depth,width,hyp]=[a.length(),b.length(),v[1].distanceTo(v[2])].sort((x,y)=>x-y)
      // Each rectangular underside is triangulated on its diagonal.
      // Curved profiles, ramps and irregular triangles are intentionally skipped.
      if(width<1.4||depth<.12||depth>2.5||Math.abs(Math.hypot(width,depth)-hyp)>.013)continue
      const level=Math.round(y*100)/100
      rows.set(level,Math.max(rows.get(level)??0,Math.round(depth*100)/100))
    }
  })
  return [...rows].sort((l,r)=>l[0]-r[0])
}

export function depthSummary(object,height){
  const rows=soffits(object,height)
  const widths=rows.map(([,d])=>d).sort((a,b)=>a-b)
  const middle=Math.floor(widths.length/2)
  const medianM=!widths.length?null:widths.length%2?widths[middle]:Math.round(500*(widths[middle-1]+widths[middle]))/1000
  return {planes:rows.length,medianM,maxM:widths.at(-1)??null}
}
