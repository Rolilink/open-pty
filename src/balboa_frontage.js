// SPDX-License-Identifier: CC0-1.0
// Map data © OpenStreetMap contributors, ODbL 1.0. See SOURCES.md.
// The point identifies the hotel. The podium and closures are estimates.
// Keep the four closures separate from surveyed building boundaries.
export const hotel='w1221217345'
export const hiltonPoint=[-300.5728,-680.83764]
export const frontageStops=[
  [-290.6,-286.0,-675], // hotel to BICSA
  [-321.3,-313.4,-681], // Waters to hotel
  [-358.9,-345.7,-681], // YOO to Waters
  [-414.6,-398.2,-681]  // Princesa and Condesa to YOO
]

// The entrance sequence shows horizontal courses continuing between the
// wings. Model the connecting section separately in the site layer. Neither
// the mapped notch nor the individual Blender footprint changes. The depth
// behind the fascia is unknown. See models/skyline/princesa.md.
export function sharedFront(site,ring){
  const [x,z]=ring[1], [u,v]=ring[2]
  const length=Math.hypot(u-x,v-z)
  const dx=(u-x)/length,dz=(v-z)/length
  const point=(s,d)=>[x+s*dx+d*dz,z+s*dz-d*dx]
  const base=4.98
  const panel=(a,b,front,back,lo,hi,color)=>{
    site.tint(color)
    const ring=[point(a,front),point(b,front),point(b,back),point(a,back)]
    site.polygon([ring],base+hi,base+lo)
    // Batch.polygon caps only the top. The soffit faces pedestrians below.
    if(lo>0){
      const bottom=ring.map(([x,z])=>[x,base+lo,z])
      site.tint(0xe2dfd6)
      site.quad(bottom[0],bottom[3],bottom[2],bottom[1])
    }
  }
  const a=27.48,b=35.21
  panel(a-.4,b+.4,2.4,7.5,0,17.34,0x263746)
  panel(a,b,1.58,2.48,3.33,4.49,0xa9b6c4)
  panel(a-.32,b+.32,1.88,2.48,.2,.86,0xf4f6f5)
  for(let j=0;j<5;j++){
    const h=4.75+j*3.15
    // Short chords follow the same shallow bow as the two Blender wings.
    for(let k=0;k<3;k++){
      const s=a+k*(b-a)/3,t=s+(b-a)/3
      const d=.13+1.94*(((s+t)/2-27.15)/27.15)**2
      panel(s,t,d+.012,2.5,h-(j===0 ? .277 : .736),h+.408,0xa9b6c4)
      panel(s,t,d+.06,2.5,h+.408,h+.517,0xf4f6f5)
    }
    if(j<4){
      panel(a,b,2.26,2.55,h+.475,h+.969,0xf4f6f5)
      panel(31.09,31.52,2.23,2.51,h+.95,h+2.43,0xf4f6f5)
    }
  }
}

export function waterfront(blocks,site,rings,elevation,low,high){
  const base=(low+high)/2
  const height=39.6
  const shell=(inset,bottom,top,color)=>{
    const ring=rings[0].map(([x,z])=>[x+(hiltonPoint[0]-x)*inset,z+(hiltonPoint[1]-z)*inset])
    blocks.tint(color)
    blocks.polygon([ring],base+top,base+bottom,0xc6c5ba)
  }
  shell(.035,low-base-1,height,0x354d5a)
  for(let j=0;j<8;j++)shell(.002,5+j*3.55,5.56+j*3.55,0xddd9cc)
  shell(.002,32.9,33.7,0xd8d9da)
  shell(.002,39.1,height+.1,0xe3e1da)
  const [a,b]=rings[0]
  for(let i=0;i<=5;i++){
    const x=a[0]+(b[0]-a[0])*(.025+.19*i),z=a[1]+(b[1]-a[1])*(.025+.19*i)
    blocks.tint(0xe5e5df)
    blocks.polygon([[[x-.32,z],[x+.32,z+.064],[x+.42,z-.9],[x-.22,z-.964]]],base+39.1,base+33.7)
  }
  // A resident reports no public passage between these frontages. These
  // recessed screens are visual stand-ins. No route or cadastral edits.
  for(const [a,b,z] of frontageStops){
    const floor=Math.min(elevation(a,z),elevation(b,z))-1
    const top=Math.max(elevation(a,z),elevation(b,z))+8.6
    const plan=[[[a,z],[b,z],[b,z-3.2],[a,z-3.2]]]
    site.tint(0x455864)
    site.polygon(plan,top,floor,0xbbbec1)
    site.tint(0xc8c6bc)
    site.polygon(plan,top+.32,top)
  }
  while(blocks.bases.length<blocks.position.length/3)blocks.bases.push(base)
  blocks.records.push({ref:hotel,end:blocks.position.length/9,h:height+.1,source:'type',
    name:'Hilton Panama',hotelPoint:'n8243944690'})
}
