import {lakeGround,shoreline} from './lake.js'
import {foundation,foundationCell} from "./foundations.js"
// Adapt only 50 m terrain cells near the corridor. The 5 m subgrid and
// scene queries use the same shared vertices and SW-to-NE diagonal.
export function cutTerrain(source,ways) {
  const base=lakeGround(source)
  const urban=ways.some(w=>w.id===82220753)
  const cells=new Map(), heights=new Map()
  const key=(x,z)=>x*100000+z
  for(const w of ways) {
    const half=w.width/2
    for(let i=1;i<w.points.length;i++) {
      const [x,y,z]=w.points[i-1], [u,h,v]=w.points[i]
      const dx=u-x,dz=v-z,len=dx*dx+dz*dz
      if(!len) continue
      const edge={x,y,z,dx,dz,len,dy:h-y,half,bridge:w.bridge,tunnel:w.tunnel,stream:w.stream}
      for(let a=Math.floor((Math.min(x,u)-45)/50);a<=Math.floor((Math.max(x,u)+45)/50);a++)
        for(let b=Math.floor((Math.min(z,v)-45)/50);b<=Math.floor((Math.max(z,v)+45)/50);b++) {
          const k=key(a,b)
          if(!cells.has(k)) cells.set(k,[])
          cells.get(k).push(edge)
        }
    }
  }
  function sample(x,z) {
    const k=key(x,z)
    if(heights.has(k)) return heights.get(k)
    const raw=base(x,z)
    const nearby=cells.get(key(Math.floor(x/50),Math.floor(z/50)))
    let best=34, grade=raw,ceiling=Infinity
    if(nearby) for(const s of nearby) {
      const a=x-s.x,b=z-s.z
      const t=Math.min(1,Math.max(0,(a*s.dx+b*s.dz)/s.len))
      const d=Math.sqrt((a-t*s.dx)**2+(b-t*s.dz)**2)-s.half
      const y=s.y+t*s.dy
      // Underpasses stay at ground level. Keep enough room for shoulders
      // between adjacent carriageways, even on steep cross slopes.
      if(s.bridge) {
        if(d<6) ceiling=Math.min(ceiling,y-1.92)
        continue
      }
      if(s.stream) {
        const f=Math.min(1,Math.max(0,(d-5)/9))
        ceiling=Math.min(ceiling,y-.65+(raw-y+.65)*f*f*(3-2*f))
        continue
      }
      if(d<6) ceiling=Math.min(ceiling,y-.76)
      if(d>=best) continue
      best=d
      const f=Math.max(0,(d-6)/28)
      grade=raw+(y-.76-raw)*(1-f*f*(3-2*f))
    }
    // Retain soil around the covered cut. Leave the pavement and portal
    // clearances untouched, including all 5 m grid triangles at the lips.
    const distance=Math.hypot(x+14672,z-895)
    if(distance<213) {
      const taper=Math.min(1,Math.max(0,(213-distance)/130))
      grade+=taper*(116.65-grade)
    }
    // La Amistad runs obliquely under Norte. The 50 m DSM averages
    // both levels. Keep the lower strip flat under the full pair of decks.
    if(urban && x>-2390 && x< -2290 && z> -4010 && z< -3910) {
      const along=x+2337, across=z+3965+.235*along
      const t=Math.max(0,Math.min(1,(41-Math.abs(along))/18,(28-Math.abs(across))/11))
      grade+=(31.35-grade)*t
    }
    if(urban && x>300 && x<460 && z> -1050 && z< -820) {
      // Lower Balboa links pass under both descending Sur approaches.
      const t=Math.max(0,Math.min(1,(z+1045)/22,(-z-820)/16,(x-300)/22,(460-x)/22))
      grade+=Math.min(0,8.1-grade)*t
    }
    const y=Math.min(foundation(x,z,grade),ceiling)
    heights.set(k,y)
    return y
  }
  // The portal blend is radial, wider than the road strips. Refine
  // every intersecting cell, including across both ownership boundaries.
  const refined=(x,z)=>{
    const a=Math.floor(x/50),b=Math.floor(z/50)
    // Include the full blend even beyond the road-index halo. Otherwise
    // a coarse edge can span a depression formed on its fine neighbour.
    if(urban && ((a>=6 && a<=9 && b>=-21 && b<=-17) ||
                 (a>=-48 && a<=-46 && b>=-81 && b<=-79))) return true
    return foundationCell(a*50,b*50) || cells.has(key(a,b)) || Math.hypot(a*50+25+14672,b*50+25-895)<213+36
  }
  function elevation(x,z) {
    if(!refined(x,z)) return base(x,z)
    const u=Math.floor(x/5)*5,v=Math.floor(z/5)*5
    const a=(x-u)/5,b=(z-v)/5
    const ne=sample(u+5,v),sw=sample(u,v+5)
    return a+b<1 ? sample(u,v)*(1-a-b)+ne*a+sw*b :
      sample(u+5,v+5)*(a+b-1)+ne*(1-b)+sw*(1-a)
  }
  elevation.step=(x,z)=>refined(x,z)?5:shoreline(x,z)?10:source.districtCell?.(x,z)?25:50
  elevation.districtCell=source.districtCell
  elevation.refined=(x,z)=>elevation.step(x,z)<50
  elevation.vertex=sample
  return elevation
}

// Mapped surface roads that cross above the two buried tubes continue
// across the cut on a separate estimated grade.
const upper=new Set([1195949725,1329174230,1329246665])
export function localRoad(id,ground) {
  if(!upper.has(id)) return ground
  return (x,z)=>{
    const d=Math.hypot(x+14672,z-895)
    const y=ground(x,z)
    // The adjacent terrain already includes the long radial taper.
    // Hold a separate surface only over the roofs and their edges.
    return y+Math.max(0,116.65-y)*Math.min(1,Math.max(0,(110-d)/27))
  }
}

export function tunnelRoofs(T,ways) {
  const group=new T.Group()
  const concrete=new T.MeshLambertMaterial({color:0xaca996})
  const edge=new T.MeshLambertMaterial({color:0x918e80})
  for(const w of ways.filter(w=>w.tunnel)) {
    const [x,y,z]=w.points[0],[u,h,v]=w.points.at(-1)
    const length=Math.hypot(x-u,z-v)
    const tube=new T.Group()
    tube.position.set((x+u)/2,(y+h)/2,(z+v)/2)
    tube.rotation.y=Math.atan2(u-x,v-z)
    const box=(width,height,a,b,mat)=>{
      const m=new T.Mesh(new T.BoxGeometry(width,height,length-3.5),mat)
      m.position.set(a,b,0)
      tube.add(m)
    }
    box(w.width+3,1.12,0,6.06,concrete)
    for(const sign of [-1,1]) box(1.5,6.5,sign*(w.width/2+.75),2.25,edge)
    // Backfill down to the banks, following the two axes.
    for(const side of [-1,1]) {
      const lip=w.width/2+1.5
      const bank=new T.Mesh(new T.BoxGeometry(7,7.5,length-4),
        new T.MeshLambertMaterial({color:0xb4b199}))
      bank.position.set(side*(lip+3.5),2.8,0)
      tube.add(bank)
    }
    group.add(tube)
  }
  return group
}

// Horizontal distance along the directed OSM polyline in local metres.
export function locate(path,d) {
  const end=path.at(-1)[2]
  d=Math.min(end,Math.max(0,d))
  let i=1
  while(i<path.length-1 && path[i][2]<d) i++
  const [x,z,s]=path[i-1],[u,v,t]=path[i]
  const f=(d-s)/(t-s||1)
  return [x+(u-x)*f,z+(v-z)*f]
}

// Follow the active OSM way through stacked roads. Resolving a nearest
// vertex across every way would jump from the deck to the lower road.
export function driveHeight({ways,paths,wayIds}) {
  const axes=new Map(ways.map(w=>[w.id,w.points]))
  return (key,d,x,z)=>{
    const path=paths[key], ids=wayIds[key]
    let left=0,right=ids.length-1
    while(left<right) {
      const mid=(left+right)>>1
      if(path[mid+1][2]<d) left=mid+1
      else right=mid
    }
    const id=ids[left]
    if(id===147612784 || id===147612785) {
      const start=path[ids.indexOf(id)][2],end=path[ids.lastIndexOf(id)+1][2]
      const f=Math.min(1,Math.max(0,(d-start)/(end-start)))
      // Match the SW-origin crown and cubic grade in models/casco/bridge.js.
      const s=(id===147612785?f:1-f)*1049.14
      return 110.5-6.5*(Math.abs(s-590)/(s<590?590:459.14))**3
    }
    const points=axes.get(id)
    let best=Infinity,y
    for(let i=1;i<points.length;i++) {
      const [a,h,b]=points[i-1],[u,k,v]=points[i]
      const dx=u-a,dz=v-b
      const t=Math.min(1,Math.max(0,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
      const sq=(x-a-dx*t)**2+(z-b-dz*t)**2
      if(sq<best) {best=sq;y=h+t*(k-h)}
    }
    return y
  }
}
