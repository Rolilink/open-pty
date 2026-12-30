// SPDX-License-Identifier: CC0-1.0
// OSM w1361074757 v1 (ODbL 1.0) owns the driveway. No surveyed curb or exit.
// Projected threshold from bac.plan.json. The apron, plantings and widths
// are estimates. See models/skyline/bac.sources.json for the street evidence.
export const bacDriveway=1361074757
export function bacApron(batch,ground) {
  const r=46.4022*Math.PI/180,u=Math.cos(r),v=Math.sin(r)
  function at(s,d,h=0) {
    const x=-948.033+s*u+d*v,z=-465.917-s*v+d*u
    const t=Math.max(0,Math.min(1,(d-.38)/10.85))
    const road=ground(x,z)+.38
    return [x,7.158*(1-t)+road*t+h,z]
  }
  function slab(a,b,c,d,base,h,col) {
    const q=[[a,c],[b,c],[b,d],[a,d]]
    batch.tint(col)
    const top=q.map(([x,y])=>at(x,y,h))
    batch.quad(...top.slice().reverse())
    for(let i=0;i<4;i++) {
      const j=(i+1)%4
      batch.quad(top[i],top[j],at(...q[j],base),at(...q[i],base))
    }
  }
  for(let i=0;i<10;i++) {
    const c=.38+i*1.085,d=c+1.085
    slab(-4.61,4.61,c,d,-.8,0,0x999990)
    for(const side of [-1,1]) {
      const s=side*4.42
      slab(s-.12,s+.12,c,d,0,.115,0xefbc45)
      const x=side*5.26
      if(i>=2 && i<9) slab(x-.66,x+.66,c,d,-.68,.075,0x84965d)
    }
  }
  // Hand-built, arched fronds with a two-tone fold and visible undersides.
  for(const side of [-1,1]) {
    const az=side*5.25,depth=side===1?5:7
    const high=side===1?3.94:3.15
    const point=(r,a,h)=>at(az+r*Math.cos(a),depth+r*Math.sin(a),h)
    for(let i=0;i<8;i++) {
      const a=i*Math.PI/4,b=a+Math.PI/4
      batch.tint(i%2?0x92785d:0x806c51)
      batch.quad(point(.14,b,.04),point(.14,a,.04),point(.085,a,high),point(.085,b,high))
    }
    for(let i=0;i<12;i++) {
      const a=i*Math.PI/6+.12*side
      const length=1.46+.46*((i*7)%5)/4
      const tip=high+(i%3===0?.25:-.5)
      const leaf=[point(.02,a,high-.04),point(length*.65,a-.22,high+.26),
        point(length,a,tip),point(length*.65,a+.22,high+.26)]
      const fold=point(length*.49,a,high+.54)
      for(let k=0;k<4;k++) {
        const p=leaf[k],q=leaf[(k+1)%4]
        batch.tint([0x52754b,0x527044,0x648448,0x7c984a][(k+i)%4])
        batch.triangle(p,q,fold)
        batch.tint(0x466738)
        batch.triangle(q,p,fold)
      }
    }
  }
}
