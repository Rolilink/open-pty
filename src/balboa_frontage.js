// SPDX-License-Identifier: CC0-1.0
// Map data © OpenStreetMap contributors, ODbL 1.0. See SOURCES.md.
// The point identifies the hotel. The podium and closures are estimates.
// Keep the four closures separate from surveyed building boundaries.
import {mexicoTree} from './mexico_trees.js'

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

// The two OSM lots stay separate. The bay view and westbound sequence
// show one taller, narrow round-headed bay linking their lower arcades.
// Render its estimated depth only when both individual scenes are present.
export function arcadeLink(site,west,east){
  const [x,z]=west[6], [u,v]=east[1]
  const w=Math.hypot(u-x,v-z)
  const dx=(u-x)/w,dz=(v-z)/w
  const at=(s,d,h)=>[x+dx*s+dz*d,5.625+h,z+dz*s-dx*d]
  const shell=(a,b,f,t,lo,hi,color)=>{
    const points=[[a,f],[b,f],[b,t],[a,t]].map(([s,d])=>at(s,d,lo))
    site.tint(color)
    site.polygon([points.map(([x,,z])=>[x,z])],5.625+hi,5.625+lo)
    site.quad(...points.reverse())
  }
  shell(-.78,w+.78,2.28,4.46,0,4.77,0x314951)
  shell(-.78,w+.78,.54,4.46,4.74,20.31,0xefbb99)
  shell(-.82,w+.8,.16,4.54,4.62,5.13,0xefece6)
  shell(-.82,w+.8,.18,4.54,19.96,20.64,0xefece6)
  for(const s of [.56,w-.56]){
    shell(s-.4,s+.4,1.04,1.86,0,4.7,0xb78675)
    shell(s-.55,s+.55,.84,1.92,4.19,4.7,0xf2dfc4)
  }
  const c=w*.5,r=w*.275,head=16.75
  shell(c-r,c+r,.43,.6,5.13,head,0x396373)
  for(const s of [c-r,c+r])shell(s-.106,s+.106,.23,.58,5.12,head,0xf6f3e9)
  const arc=(j,R,d)=>at(c+R*Math.cos(Math.PI*j/20),d,head+R*Math.sin(Math.PI*j/20))
  for(let j=0;j<20;j++){
    site.tint(0x396373)
    site.triangle(at(c,.43,head),arc(j,r,.43),arc(j+1,r,.43))
    site.tint(0xf6f3e9)
    site.quad(arc(j,r-.1,.23),arc(j,r+.1,.23),arc(j+1,r+.1,.23),arc(j+1,r-.1,.23))
    site.quad(arc(j,r-.1,.23),arc(j+1,r-.1,.23),arc(j+1,r-.1,.43),arc(j,r-.1,.43))
  }
  shell(c-.04,c+.04,.33,.48,5.16,head+r,0xb3c1be)
  for(const h of [7.91,11.11,14.19,head])shell(c-r,c+r,.32,.46,h,h+.09,0xb3c1be)
}


// Shade trees and planting are illustrative placements from the registered
// westbound sequence. No OSM tree nodes, building boundaries or route edits.
// Reuse the existing original broadleaf geometry with local variation seeds.
export const frontageGroves=[
  [-403.6,-663.6,3.1],[-396.8,-662.9,3.27],[-391.15,-661.25,3.38],
  [-382.53,-660.38,4.03],[-377.08,-661.43,4.68],[-372.1,-661.31,4.74],
  [-366.74,-662.83,4.94],[-361.09,-664.53,4.7],
  [-348.09,-664.1,3.5],[-344.07,-666.32,2.63],[-324.73,-664.16,3.33],
  [-318.94,-660.24,2.98],[-313.53,-655.74,2.49],[-293.6,-652.51,2.62]
]

export function plantingStations(x,z){
  return [[x,z],[x-1.13,z+.28],[x,z-.36],[x+1.13,z+.13]]
}

function gardens(site,elevation){
  // The paving sits under both graded drive meshes. The two fascias are
  // offset in plan. Do not cut a new service road through the median.
  const patch=(p,h,color)=>{
    site.tint(color)
    const v=p.map(([x,z])=>[x,elevation(x,z)+h,z])
    for(let i=1;i<v.length-1;i++)site.triangle(v[0],v[i+1],v[i])
  }
  patch([[-409,-674.1],[-396,-666.33],[-390,-655.6],[-410,-656.79]],.167,0xaba99f)
  patch([[-396,-666.33],[-348,-675.16],[-346,-654.96],[-390,-655.6]],.169,0xb3b1a8)
  patch([[-348,-671.3],[-319,-678.32],[-315,-652.43],[-346,-654.96]],.168,0xbdb9ab)
  patch([[-319,-665.48],[-289.8,-660.54],[-290.2,-649.93],[-315,-652.43]],.172,0xaca99f)
  const garden=(p)=>{
    // A low curb with an inset planted surface.
    const x=p.reduce((t,q)=>t+q[0],0)/p.length,z=p.reduce((t,q)=>t+q[1],0)/p.length
    const h=elevation(x,z)+.446
    site.tint(0xc8c4ad)
    site.polygon([p],h,.03+h-.42)
    site.tint(0x648050)
    site.polygon([p.map(([a,b])=>[x+.97*(a-x),z+.88*(b-z)])],h+.052,h-.01)
  }
  garden([[-406.7,-667.1],[-399.3,-665.61],[-389.92,-664.38],[-389.94,-659.88],[-406.2,-661.04]])
  garden([[-384.02,-662.12],[-359.16,-666.42],[-357.12,-657.63],[-384.01,-659.42]])
  garden([[-350.74,-667.09],[-340.57,-668.95],[-338.04,-656.85],[-348.77,-657.4]])
  garden([[-328.05,-670.83],[-320.21,-672.64],[-311.93,-657.85],[-312.25,-654.52],[-326.42,-655.83]])
  garden([[-295.77,-656.9],[-291.41,-656.73],[-291.74,-651.27],[-296.13,-651.89]])
  for(const [i,[x,z,r]] of frontageGroves.entries()){
    const bottom=3.42+.74*Math.sin(i*2.26)
    mexicoTree(site,elevation,[137+i,[x,z],bottom,r,r*1.36,.33,i%2,[.28*Math.cos(i),.09]])
    // Flowering low planting follows the photographed dense understory.
    for(let j=0;j<3;j++){
      const [dx,dz]=plantingStations(x,z)[j+1]
      mexicoTree(site,elevation,[718+3*i+j,[dx,dz],.61,.818,1.03+.16*Math.sin(i+j),.084,(j+i)%2,[.06,0]])
    }
  }
}

export function waterfront(blocks,site,rings,elevation,low,high){
  const base=(low+high)/2
  gardens(site,elevation)
  const height=39.6
  const shell=(inset,bottom,top,color)=>{
    const ring=rings[0].map(([x,z])=>[x+(hiltonPoint[0]-x)*inset,z+(hiltonPoint[1]-z)*inset])
    blocks.tint(color)
    blocks.polygon([ring],base+top,base+bottom,0xc6c5ba)
  }
  // Estimated street treatment anchored to the mapped frontage. See the
  // registered westbound Mapillary series and bay views in waters.sources.json.
  shell(.076,low-base-1,5.3,0x26373e)
  shell(.035,5.3,height,0x393f46)
  for(let j=0;j<8;j++)shell(.002,5+j*3.55,5.35+j*3.55,0xd8d8d4)
  shell(.002,32.9,33.7,0xd8d9da)
  shell(.002,39.1,height+.1,0xe3e1da)
  const [[x,z],[u,v]]=rings[0]
  const w=Math.hypot(u-x,v-z),dx=(u-x)/w,dz=(v-z)/w
  const place=(s,d)=>[x+s*dx+d*dz,z+s*dz-d*dx]
  const course=(a,b,front,back,lo,hi,color)=>{
    const p=[place(a,front),place(b,front),place(b,back),place(a,back)]
    blocks.tint(color)
    blocks.polygon([p],base+hi,base+lo)
    if(lo>0)blocks.quad(...p.reverse().map(([x,z])=>[x,base+lo,z]))
  }
  for(let i=0;i<6;i++){
    const c=(.025+.19*i)*w
    course(c-.29,c+.29,.14,1.41,33.46,39.19,0xe5e5df)
  }
  // Gold glazing above the dark lower bands, recessed behind pale edges.
  for(let j=0;j<4;j++){
    const y=19.2+3.55*j
    course(.41,w-.41,.46,1.26,y+.64,y+3.42,0xb69554)
    for(let i=1;i<11;i++){
      const t=i*w/11
      course(t-.04,t+.04,.41,.59,y+.62,y+3.42,0x6c604d)
    }
  }
  course(.24,w-.28,.002,1.16,5.27,6.49,0xd3d6d8)
  course(2.16,w-2.36,.16,2.25,4.32,5.14,0x393a40)
  course(2.06,w-2.23,.04,2.18,4.93,5.11,0xd3b870)
  for(const s of [1.4,w-1.54])course(s-.5,s+.5,.24,2.15,-.39,5.28,0xd8d9da)
  // Infill is separate from all five mapped shapes. Recess each connection
  // behind the access drives. Its depth and height are illustrative.
  for(const [i,[a,b,z]] of frontageStops.entries()){
    const floor=Math.min(elevation(a,z),elevation(b,z))-1
    const cap=[31.48,25.77,17.19,16.96][i]
    const fill=(left,right,depth,bottom,top,color)=>{
      const p=[[left,z+depth],[right,z+depth],[right,z-3.2],[left,z-3.2]]
      site.tint(color)
      site.polygon([p],floor+top+1,floor+bottom+1)
      if(bottom>0)site.quad(...p.reverse().map(([x,z])=>[x,floor+bottom+1,z]))
    }
    fill(a,b,0,-1,cap,0x39494c)
    for(const s of [a+.21,b-.21])fill(s-.2,s+.2,.19,-.19,cap,0x787e7e)
    for(let k=1;k<Math.floor((b-a)/.72);k++){
      const x=a+.72*k
      fill(x-.052,x+.052,.06,.19,4.16,0x627174)
    }
    const step=i<2?3.55:3.12
    for(let h=4.17;h<cap-.6;h+=step)fill(a,b,.264,h,h+.38,i<2?0xb0b9bb:0x919492)
    fill(a,b,.295,cap,cap+.28,0xbfc2bc)
  }
  while(blocks.bases.length<blocks.position.length/3)blocks.bases.push(base)
  blocks.records.push({ref:hotel,end:blocks.position.length/9,h:height+.1,source:'type',
    name:'Hilton Panama',hotelPoint:'n8243944690'})
}
