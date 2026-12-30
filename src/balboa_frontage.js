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
