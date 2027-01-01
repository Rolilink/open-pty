// SPDX-License-Identifier: CC0-1.0
// Add the signed, decimetre corrections before lake and road cuts. Retain
// one metric ground function for the CPU sampler, GPU triangles and Blender.
import {makeTerrain} from './relief.js'

export const districtBytes=1921*1441*2

export function districtTerrain(grid,bytes,anchors,detail) {
  const height=makeTerrain(grid,bytes,anchors)
  const west=-16000,north=-42000,columns=1921,rows=1441,step=25
  if(detail.byteLength!==districtBytes)throw Error('Incomplete district terrain')
  // Applying pads must never mutate the shared source or another viewer.
  const dm=new Int16Array(detail.slice(0))
  for(const [x,z,,inner=72,outer=240] of anchors) {
    const radius=Math.ceil(outer/step)
    const u=Math.round((x-west)/step),v=Math.round((z-north)/step)
    for(let j=Math.max(0,v-radius);j<=Math.min(rows-1,v+radius);j++){
      for(let i=Math.max(0,u-radius);i<=Math.min(columns-1,u+radius);i++){
        const d=Math.hypot(west+i*step-x,north+j*step-z)
        if(d>=outer)continue
        const t=Math.max(0,(d-inner)/(outer-inner))
        dm[j*columns+i]=Math.round(dm[j*columns+i]*t*t*(3-2*t))
      }
    }
  }
  const nx=(columns-1)/2,nz=(rows-1)/2,fine=new Uint8Array(nx*nz)
  for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){
    const k=(j*columns+i)*2,l=k+columns,m=l+columns
    // Include both sides of every nonzero edge. Where a 25 m cell meets
    // a 50 m cell the extra vertex is on the neighbour's original line.
    if(dm[k]||dm[k+1]||dm[k+2]||dm[l]||dm[l+1]||dm[l+2]||dm[m]||dm[m+1]||dm[m+2])
      fine[j*nx+i]=1
  }

  function delta(x,z) {
    const u=(x-west)/step,v=(z-north)/step
    if(u<=0||v<=0||u>=columns-1||v>=rows-1)return 0
    const i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j
    const k=j*columns+i,ne=dm[k+1],sw=dm[k+columns]
    return .1*(a+b<1 ? dm[k]*(1-a-b)+ne*a+sw*b :
      dm[k+columns+1]*(a+b-1)+ne*(1-b)+sw*(1-a))
  }
  const source=(x,z)=>height(x,z)+delta(x,z)
  source.districtCell=(x,z)=>{
    const i=Math.floor((x-west)/50),j=Math.floor((z-north)/50)
    return i>=0&&i<nx&&j>=0&&j<nz&&fine[j*nx+i]===1
  }
  source.delta=delta
  return source
}
