// SPDX-License-Identifier: CC0-1.0
// Centre points between carriageways © OpenStreetMap contributors, ODbL.
// Widths and planting are illustrative. Leave gaps at the mapped turns
// and crossings. See Amelia's street evidence for the square palm beds,
// paired shopping plazas and grassy slope outside the hardware store.
import {districtGreen} from './district_green.js'

const strips=[
  [179875635,'palm',[
    [-522.57,-7994.87],[-525.49,-7992.13],[-528.4,-7989.39],[-531.36,-7986.71],[-534.35,-7984.06],
    [-537.6,-7981.29],[-540.67,-7978.72],[-543.74,-7976.16],[-546.81,-7973.6],[-550.38,-7970.82],
    [-553.58,-7968.44],[-557.18,-7965.99],[-560.72,-7964.14],[-564.27,-7962.3],[-567.81,-7960.45],
    [-571.89,-7958.56],[-575.52,-7956.9],[-579.15,-7955.24],[-582.84,-7953.69],[-586.54,-7952.19],
    [-590.25,-7950.69],[-594.95,-7948.92],[-598.76,-7947.82],[-602.64,-7946.93],[-606.55,-7946.11]
  ]],
  [179875635,'palm',[
    [-618.8,-7944.35],[-623.12,-7943.99],[-627.11,-7943.77],[-631.34,-7943.59],[-635.33,-7943.78],
    [-639.32,-7943.98],[-643.32,-7944.17],[-647.75,-7944.46],[-651.7,-7945.07],[-655.64,-7945.7],
    [-659.58,-7946.34],[-663.97,-7947.25],[-667.88,-7948.09],[-671.79,-7948.93],[-673.74,-7949.36]
  ]],
  [600823998,'shade',[
    [-795.09,-7903.44],[-798,-7900.7],[-800.92,-7897.96],[-803.83,-7895.22],[-806.75,-7892.48],
    [-809.66,-7889.74],[-812.57,-7887],[-815.49,-7884.26],[-818.4,-7881.52],[-819.86,-7880.15]
  ]],
  [600823998,'shade',[
    [-841.69,-7859.49],[-844.6,-7856.76],[-847.52,-7854.02],[-850.43,-7851.28],[-853.35,-7848.54],
    [-856.26,-7845.8],[-859.18,-7843.06],[-862.09,-7840.32],[-865.01,-7837.58],[-867.92,-7834.84]
  ]]
]

function strip(batch,line,width,top,edge,grass,kerb){
  let prev
  for(let i=0;i<line.length;i++){
    const [x,z]=line[i],a=line[Math.max(0,i-1)],b=line[Math.min(line.length-1,i+1)]
    const len=Math.hypot(b[0]-a[0],b[1]-a[1]),nx=(a[1]-b[1])/len,nz=(b[0]-a[0])/len
    const scale=i===0||i===line.length-1?.67:1
    const row=(u,h=0)=>{
      const X=x+u*nx*scale,Z=z+u*nz*scale
      return [X,top(X,Z,u)+h,Z]
    }
    if(prev){
      batch.tint(grass)
      batch.quad(prev(-width),prev(width),row(width),row(-width))
      for(const k of [1,-1]){
        const [s,t]=k===1?[prev,row]:[row,prev]
        const v=k*width,w=v+k*edge
        batch.tint(kerb)
        batch.quad(s(v,.022),s(w,.022),t(w,.022),t(v,.022))
        batch.quad(s(w,.022),s(w,-.76),t(w,-.76),t(w,.022))
        batch.quad(t(w,.022),t(w,-.76),s(w,-.76),s(w,.022))
      }
    }
    if(i===0||i===line.length-1){
      batch.tint(kerb)
      const v=(width+edge)*(i?1:-1)
      batch.quad(row(-v),row(v),row(v,-.73),row(-v,-.73))
    }
    prev=row
  }
}

export function ameliaPlanting(batch,widths,ground){
  const grass=(x,z)=>ground(x,z)+.626
  for(const [owner,kind,line] of strips){
    if(!widths.has(owner))continue
    strip(batch,line,.89,grass,.13,0x829d50,0xdcd7c0)
    for(let i=2;i<line.length-1;i+=kind==='palm'?3:4){
      const [x,z]=line[i],prev=line[i-1]
      const a=Math.atan2(z-prev[1],x-prev[0]),u=Math.cos(a),v=Math.sin(a)
      if(kind==='palm'){
        const corners=d=>[[-d,-d],[-d,d],[d,d],[d,-d]].map(([r,s])=>[x+r*u-s*v,z+v*r+u*s])
        batch.tint(0xede7d3)
        batch.polygon([corners(.61),corners(.49)],grass(x,z)+.16,grass(x,z)-.25)
      }
      districtGreen(batch,[kind,x,z,a*180/Math.PI,owner,0,0],grass)
    }
  }
  if(widths.has(1163438173)){
    // The bank slopes toward the footpath. Cap the rise before the driveway.
    const line=[[1267,-7689],[1267.5,-7685],[1268,-7681],[1268.5,-7677],[1269,-7672],
      [1270,-7668],[1271,-7664],[1272,-7661],[1273,-7658]]
    const top=(x,z,u)=>ground(x,z)+.35+.109*u
    strip(batch,line,2.68,top,.08,0x678842,0x869551)
    for(let i=1;i<line.length-1;i++){
      const [x,z]=line[i]
      districtGreen(batch,[i%3?'grass':'shrub',x,z,80,1163438173,0,0],(x,z)=>top(x,z,0))
    }
  }
}
