// C1, Calidonia. Source outline and level counts © OpenStreetMap contributors,
// ODbL 1.0. See models/skyline/calle34-audit.json for exact contacts and terms.
// Original geometry and code CC0-1.0. Slabs, spacing, glazing and colours estimated.
const pitch=3.2

// w913228418, layer=1, building:min_level=2, building:levels=4. Two storeys
// clear and two enclosed. The source tapers between 5.12 and 4.57 m.
// The tile ring starts at the western end of the Hospital del Niño edge.
export function hospitalLink(blocks,[a,b,c,d],datum) {
  const base=datum+2*pitch,top=datum+4*pitch
  const mix=(p,q,t)=>[p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t]
  const corner=(u,v)=>mix(mix(a,b,u),mix(d,c,u),v)
  function panel(u0,u1,v0,v1,bottom,cap,colour,soffit=false) {
    const ring=[corner(u0,v0),corner(u1,v0),corner(u1,v1),corner(u0,v1)]
    blocks.tint(colour)
    blocks.polygon([ring],cap,bottom)
    if(soffit)blocks.quad(...ring.reverse().map(([x,z])=>[x,bottom,z]))
  }

  panel(0,1,0,1,base,base+.46,0xc4c7bf,true)
  panel(.03,.97,0,1,base+pitch-.21,base+pitch+.19,0xdee3dd,true)
  panel(.01,.99,0,1,top-.31,top,0xe6e6dc,true)
  for(let floor=0;floor<2;floor++) {
    const y=base+pitch*floor
    const sill=y+(floor===0?.46:.19)
    const head=y+pitch-(floor===0?.21:.31)
    panel(.048,.952,0,1,sill,head,0x446b80)
    for(const side of [0,1]){
      const [lo,hi]=side===0?[.021,.048]:[.952,.979]
      panel(lo,hi,0,1,sill,sill+.41,0x608b9e,true)
      for(let i=0;i<=12;i++){
        const v=i/12
        panel(lo,hi,Math.max(0,v-.004),Math.min(1,v+.004),sill+.41,head,
          i%3===0?0xe4ddd0:0xa1b5b8)
      }
    }
  }
  // These windows have their own geometry. Keep the generic bands off them.
  for(let i=blocks.bases.length;i<blocks.position.length/3;i++)
    blocks.bases.push(blocks.position[3*i+1])
  return {h:4*pitch,minimum:2*pitch,levels:4}
}
