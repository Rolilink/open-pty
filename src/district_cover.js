// SPDX-License-Identifier: CC0-1.0
// Area classes from ESA WorldCover 2021 v200. No building or measured tree
// is inferred from a pixel. The same approved row feeds the 2D tint and LOD.
const rgb={
  t:[80,131,90],s:[137,163,96],g:[154,184,111],c:[171,185,113],
  u:[195,185,165],b:[202,183,147],w:[99,149,126],m:[67,126,103]
}

function seed(x,z){
  const k=Math.imul(x,0x45d9f3b)^Math.imul(z,0x27d4eb2d)
  return Math.imul(k^(k>>>16),0x45d9f3b)>>>0
}

export function districtCover(scene,x,z,previous) {
  const runs=scene?.layers.flatMap(layer=>layer.cover??[])??[]
  if(!runs.length)return {trees:previous}
  const trees=previous?[...previous]:[]
  const colors=new Uint8ClampedArray(100*100*4)
  for(const [row,start,text] of runs){
    for(let i=0;i<text.length;i++){
      const mark=text[i]
      if(mark==='.')continue
      const col=start+i,a=x+20*col+10,b=z+20*row+10
      const slot=4*(row*100+col),s=seed(a,b)
      const base=rgb[mark.toLowerCase()]
      if(row<0||row>=100||col<0||col>=100||colors[slot+3]||!base)
        throw Error('Overlapping or unknown district cover at '+a+','+b)
      const tree=mark==='T'||mark==='t'
      const d=((s>>>8)%17-8)*(tree?1.12:.56)
      colors[slot]=base[0]+d
      colors[slot+1]=base[1]+d
      colors[slot+2]=base[2]+d
      colors[slot+3]=tree?241:mark==='u'?170:212
      if(mark==='T')trees.push([a,b,32+s%29,74+(s>>>16)%89])
    }
  }
  return {colors,trees:trees.length?trees:null}
}

export function paintCover(ctx,colors,x,z,size){
  if(!colors)return
  const canvas=document.createElement('canvas')
  canvas.width=canvas.height=100
  canvas.getContext('2d').putImageData(new ImageData(colors,100,100),0,0)
  ctx.drawImage(canvas,x,z,size,size)
}

// Shade the real slope in metres. Fade at the edge of the correction grid.
// This affects the ground material only, including its exported vertex colours.
export function hillTint(u,v,elevation) {
  if(!elevation.districtCell?.(u,v))return 0
  const reach=20
  const a=elevation(u-reach,v)-elevation(u+reach,v)
  const b=elevation(u,v-reach)-elevation(u,v+reach)
  const steep=Math.min(1,Math.hypot(a,b)/12)
  const facing=(a*.72+b*.68)/(reach*2)
  return Math.max(-.065,Math.min(.52,.12*steep+facing*1.08))
}
