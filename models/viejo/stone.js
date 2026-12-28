// Small periodic field of staggered stones. A second-nearest cell gives
// a mortar line. Shift the contact shadows towards the lower edges.
// One linear RGB texture shared by the six meshes, no external requests.
export function stoneMap(T) {
  const size=192, cols=10, rows=16
  const data=new Uint8Array(size*size*4)
  let seed=1671
  function random() {
    seed=seed*16807%2147483647
    return seed/2147483647
  }
  const cells=Array.from({length:rows*cols},()=>({
    x:0.16+random()*0.68, y:0.2+random()*0.6, tint:0.6+random()*0.38, warm:random()*0.13
  }))
  for(let j=0;j<size;j++) for(let i=0;i<size;i++) {
    const x=i*cols/size+0.065*(random()-0.5)
    const y=j*rows/size+0.11*(random()-0.5)
    const u=Math.floor(x),v=Math.floor(y)
    let first=Infinity,second=Infinity,dy,stone
    for(let b=v-1;b<=v+1;b++) for(let a=u-1;a<=u+1;a++) {
      const cell=cells[((b+rows)%rows)*cols+(a+cols)%cols]
      const dx=x-a-cell.x,d=y-b-cell.y
      const distance=dx*dx+d*d+0.32*(Math.abs(dx)+Math.abs(d))
      if(distance<first) {
        second=first
        first=distance
        dy=d
        stone=cell
      } else if (distance<second) second=distance
    }
    const edge=second-first
    const shade=edge<0.074?0.94:stone.tint+dy*(edge<0.23?0.5:0.13)
    const grain=(random()-0.5)*0.22
    const light=Math.min(1,Math.max(0.2,shade+grain))
    const k=(j*size+i)*4
    data[k]=255*light
    data[k+1]=255*light*(1-stone.warm*0.35)
    data[k+2]=255*light*(1-stone.warm)
    data[k+3]=255
  }
  // Constant UV on wood, trim and metal samples a single neutral texel.
  data.fill(255,0,4)
  const map=new T.DataTexture(data,size,size)
  map.wrapS=map.wrapT=T.RepeatWrapping
  map.generateMipmaps=true
  map.minFilter=T.LinearMipmapLinearFilter
  map.magFilter=T.LinearFilter
  map.needsUpdate=true
  return map
}
