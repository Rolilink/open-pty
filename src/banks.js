import {lakeStage,lakeGround} from './lake.js'
import {alongLock,lockPoint,smooth} from './foundations.js'

// Estimated embankment around the independent lock bed. Projected metres
// along the chamber axes (u, SE) and across the walls (v, NE).
const start=-195,end=220
const deck=u=>28.50-9.18*Math.max(0,Math.min(1,(u-145)/55))
const offset=(u,v)=>Math.max(0,(start-u)/55,(u-end)/55,(Math.abs(v)-50)/45)
function grade(u,v,y) {
  const t=offset(u,v)
  return t>=1 ? y : deck(u)+(y-deck(u))*smooth(t)
}

export function bankGround(raw,terrain) {
  const ground=lakeGround(raw)
  return (x,z)=>{
    if(x< -10450||x> -9900||z< -5450||z> -4900)return terrain(x,z)
    const [u,v]=alongLock(x,z)
    return offset(u,v)>=1?terrain(x,z):grade(u,v,ground(x,z))
  }
}

export function approaches(site,raw) {
  const ground=lakeGround(raw)
  function vertex(u,v,water=false) {
    // Tuck the first 3 cm below the native sill to cover independent
    // centimetre rounding of the two baked meshes.
    const lip=water && u===end
    const [x,z]=lockPoint(lip?u-.03:u,v)
    const t=offset(u,v)
    // Sink the outer rim just below the adjacent grid, avoiding a
    // second coplanar surface. Water meets the native sills at t=0.
    const y=grade(u,v,ground(x,z))-.2*smooth((t-.85)/.15)
    if(water && u>=end)return [x,lakeStage-(lip ? .003 : .014*smooth((t-.85)/.15)),z]
    return [x,water?y-2.5*(1-smooth(t)):y,z]
  }
  function strip(u,a,b,water=false) {
    const v=u+5
    site.tint(water?0x417c82:Math.abs(a+b)>112?0x859970:0xb6b2a3)
    site.quad(vertex(u,a,water),vertex(v,a,water),vertex(v,b,water),vertex(u,b,water))
    if(water) {
      site.tint(0x818482)
      for(const [x,y,z] of [[u,v,a],[v,u,b]]) {
        if(offset(y,z)<1)site.triangle(vertex(x,z),vertex(y,z),vertex(y,z,true))
        if(offset(x,z)<1)site.triangle(vertex(x,z),vertex(y,z,true),vertex(x,z,true))
      }
    }
  }
  for(let u=start-55;u<end+55;u+=5) {
    for(let i=50;i<95;i+=5) {
      strip(u,i,i+5)
      strip(u,-i-5,-i)
    }
    if(u>=start && u<end) continue
    const cross=u<start?[-50,-43.68,-8.24,8.43,42.45,50]:[-50,-41.58,-10,8.43,42.64,50]
    for(let i=0;i<5;i++)strip(u,cross[i],cross[i+1],i%2===1)
  }
}

// Keep the two mapped pieces of each tow track outside the Blender site.
// Split at the actual end planes, including the turnout on the NE side.
// The central SW line loses an intermediate node in the simplified
// tile. Keep the native gate tie at each end, in projected metres.
const ties={
  w1115779041:[-47.150,-48.166],w1115779042:[48.269,48.164],
  w1115779043:[-4.734,-5.015],w1115779044:[3.213,3.733],
  w1201833020:[45.316,44.330]
}
const tracks=new Set([...Object.keys(ties),'w1201833019'])
export function bankRail(site,id,width,points,ground) {
  const inside=tracks.has(id)
  for(let i=1;i<points.length;i++) {
    const a=alongLock(...points[i-1]),b=alongLock(...points[i])
    const breaks=[0,1]
    if(inside)for(const [axis,plane] of [[0,start],[0,end],[1,50],[1,-50]]) {
      const t=(plane-a[axis])/(b[axis]-a[axis])
      if(t>0 && t<1)breaks.push(t)
    }
    breaks.sort((x,y)=>x-y)
    const at=t=>a.map((n,k)=>n+(b[k]-n)*t)
    for(let j=1;j<breaks.length;j++) {
      const lo=breaks[j-1],hi=breaks[j]
      if(hi<=lo || inside && offset(...at((lo+hi)/2))===0)continue
      const ends=[lo,hi].map(t=>{
        const [u,v]=at(t)
        if(ties[id] && Math.abs(u-start)<.001)return lockPoint(start,ties[id][0])
        if(ties[id] && Math.abs(u-end)<.001)return lockPoint(end,ties[id][1])
        if(id==='w1201833019' && Math.abs(v-50)<.001)return lockPoint(23.299,50)
        return lockPoint(u,v)
      })
      const [[x,z],[p,q]]=ends
      const len=Math.hypot(p-x,q-z)
      if(len<.01)continue
      site.tint(0x777975)
      site.street(ends,Math.min(width,2.16),.06,ground,0,true)
      site.tint(0x42494a)
      site.street(ends,.298,.132,ground,0,true)
      site.tint(0xcdd1c8)
      for(const side of [-.762,.762]) {
        const track=ends.map(([a,b])=>[a+(q-z)*side/len,b-(p-x)*side/len])
        site.street(track,.132,.15,ground,0,true)
      }
    }
  }
}

// Short static transition from the two mapped arms of r2314152 to the
// existing mitred gate interfaces. u runs SE, v NE, in project metres.
// Dry strips taper to the lake grade while the terrain recedes below.
export function lakeOutlet(site) {
  const point=(u,v,y)=>[-7859.26+.697165*u+.71691*v,y,-2924.85+.71691*u-.697165*v]
  const top=u=>lakeStage+2.58*smooth((u+450)/56)
  for(const [a,b] of [[-50,-41.9],[-8.38,8.38],[41.9,50]]) {
    for(let u=-450;u< -394;u+=4) {
      const end=u+4
      const vertex=(t,v)=>point(t,v,top(t)-.12*(1-smooth((t+450)/12)))
      site.tint(0xb4b2a6)
      site.quad(vertex(u,a),vertex(end,a),vertex(end,b),vertex(u,b))
      site.tint(0x84857c)
      for(const [v,i,j] of [[a,u,end],[b,end,u]])
        site.quad(vertex(i,v),point(i,v,5),point(j,v,5),vertex(j,v))
    }
  }
  site.tint(0x417c82)
  for(const mid of [-25.14,25.14]) {
    for(const v of [mid-16.76,mid]) {
      const at=t=>point(-379-Math.max(0,8.4-.5*Math.abs(t-mid)),t,lakeStage)
      site.quad(point(-424,v,lakeStage-.025),at(v),at(v+16.76),point(-424,v+16.76,lakeStage-.025))
    }
  }
}
