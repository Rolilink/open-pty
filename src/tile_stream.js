// SPDX-License-Identifier: MIT
import {BufferAttribute} from 'three'

// Each client uses the same grid and the existing load and eviction bands.
// Compute distances once per frame. Never attach mutable distances to the
// manifest, which is also the identity key for requested and loaded tiles.
export function tileRange(distance) {
  return Math.min(6400,2800+distance)
}

export function distanceSq(tile,target,size) {
  const dx=(tile.x+.5)*size-target.x, dz=(tile.z+.5)*size-target.z
  return dx*dx+dz*dz
}

export function obsolete(tile,target,size,distance) {
  return distanceSq(tile,target,size)>(tileRange(distance)+1.25*size)**2
}

export function nearTiles(tiles,target,size,range) {
  const limit=(range+size*.71)**2, result=[]
  for(const tile of tiles) {
    const d=distanceSq(tile,target,size)
    if(d<limit)result.push({tile,d})
  }
  return result.sort((a,b)=>a.d-b.d)
}

// A failed request should not loop while the camera is stationary.
// Leaving its area allows a fresh attempt on the next visit.
export function retainFailures(failed,desired) {
  if(!failed.size)return
  for(const tile of failed)if(!desired.some(item=>item.tile===tile))failed.delete(tile)
}

// Keep positions and course metadata at full precision. For the live
// city use 16-bit normalized attributes for linear RGB and unit normals.
// This preserves round trips for every sRGB byte value. Keep floats for
// HDR colors and attributes with a nonstandard range or layout. The
// engine exporter already converts normalized normals to unit float3.
export function compactShading(geometry) {
  let saved=0
  for(const key of ['color','normal']) {
    const a=geometry.getAttribute(key)
    if(!a||a.itemSize!==3||a.isInterleavedBufferAttribute||a.normalized||
        !(a.array instanceof Float32Array)||a.count<512)continue
    const input=a.array
    const normal=key==='normal'
    const packed=normal?new Int16Array(input.length):new Uint16Array(input.length)
    let i=0
    if(normal) {
      for(;i<input.length;i++) {
        const value=input[i]
        if(!(value>=-1&&value<=1))break
        packed[i]=Math.round(value*32767)
      }
    } else {
      for(;i<input.length;i++) {
        const value=input[i]
        if(!(value>=0&&value<=1))break
        packed[i]=value*65535+.5
      }
    }
    if(i!==input.length)continue
    saved+=input.byteLength-packed.byteLength
    geometry.setAttribute(key,new BufferAttribute(packed,3,true))
  }
  return saved
}
