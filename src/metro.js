import sites from '#scene-list'
// Approximate profiles in metres. Only the axes, bridge tags and relative
// layer order at the San Miguelito crossing come from OSM.
const interchange=[1479,-6648], east=[1617,-6694], villa=[-792,-12148]

// Approximate centres from the city outlines. Hold the rails level across
// each footprint without flattening the terrain or adding a scene pad.
const restoredStops=[
  ['metro1',1268,-8759,12],   // Los Andes
  ['metro1',650,-10502,14],   // San Isidro, raised toward the height read from street photos
  ['metro2',2334,-6631,15],   // Paraíso, raised toward the height read from street photos
  ['metro2',4245,-7426,12],   // Villa Lucre
  ['metro2',10955,-10298,12], // Don Bosco
  ['metro2',16389,-14752,12]  // 24 de Diciembre
]
// Keep Pedregal's existing piers and lower lift beneath its tagged 15 m roof.
const levelStops=[...restoredStops,['metro2',9977,-9939,8.2]]
// Stretches where a street scene draws the viaduct piers itself: west, east, north, south.
const ownedPiers=[[2200,2615,-6700,-6500],[525,800,-10570,-10430]]

export function nativePads(active=sites) {
  return [[14230,-10250,10.65,385,500],...active.filter(m=>m.pad).map(m=>[m.x,m.z,m.groundM,...m.pad])]
}
const distance=(x,z,[u,v])=>Math.hypot(x-u,z-v)
const clamp=t=>Math.max(0,Math.min(1,t))
function smooth(t) {
  t=clamp(t)
  return t*t*(3-2*t)
}

// A shared local datum under both transfer buildings keeps the track faces
// level even where rooftops affect the surface model.
export function stationPads(raw) {
  return [[1520,-6670,raw(...interchange),205,365],[...villa,raw(...villa),135,265]]
}

function trackHeight(kind,x,z,ground) {
  // Average over the surrounding terrain to soften abrupt grid changes.
  // At both ends of the elevated network taper to the surface track.
  const ramp=Math.min(clamp((-z-4769)/315),clamp((19672-x)/350))
  const local=ground(x,z)
  const base=(4*local+ground(x+42,z)+ground(x-42,z)+ground(x,z+42)+ground(x,z-42))/8
  let extra=0
  for(const station of sites) if(station.station && kind===(station.line??'metro2') &&
    Math.hypot(x-station.x,z-station.z)<75) return station.groundM+12
  for(const [line,u,v,lift] of levelStops) {
    if(kind!==line || Math.abs(x-u)>=315) continue
    const t=smooth((Math.hypot(x-u,z-v)-70)/245)
    if(t<1) return (ground(u,v)+lift)*(1-t)+(base+12)*t
  }
  if(kind==='metro1') extra=7*(1-smooth((distance(x,z,interchange)-240)/360))
  if(kind==='metroLink') {
    // Hold the upper grade to the turnout and descend to the lower yard.
    const t=((1532.07-x)*201.29+(z+6819.99)*82.49)/(201.29**2+82.49**2)
    extra=7*(1-clamp(t))
  }
  return local+.72+ramp*(Math.max(local+6,base+12+extra)-local-.72)
}

// Pair closely spaced parallel tracks on one median pier. The supports
// are schematic. No pier locations or clearances are surveyed.
function assignPiers(rows,ground) {
  const cells=new Map(),placed=[]
  const cell=(x,z)=>Math.floor(x/24)+','+Math.floor(z/24)
  for(const [,,,,samples] of rows) {
    for(let i=1;i<samples.length;i++) {
      const a=samples[i-1],b=samples[i]
      const key=cell(a.x,a.z)
      if(!cells.has(key)) cells.set(key,[])
      cells.get(key).push([a,b])
    }
  }
  for(const [kind,,,,samples] of rows) {
    samples.piers=[]
    const end=samples.at(-1)
    let length=0,next=16
    for(let i=1;i<samples.length;i++) {
      const a=samples[i-1],b=samples[i]
      const dx=b.x-a.x,dz=b.z-a.z,d=Math.hypot(dx,dz)
      length+=d
      if(length<next) continue
      // Put the last shaft close to the open end of the spur.
      if(samples.capped && Math.hypot(b.x-end.x,b.z-end.z)<28) {
        if(b!==end) continue
        next=length-2
      }
      const t=(length-next)/d
      next+=32
      const x=b.x-dx*t,z=b.z-dz*t,y=b.y+(a.y-b.y)*t
      if([interchange,east,villa].some(p=>distance(x,z,p)<55) ||
        restoredStops.some(([line,u,v])=>line===kind && Math.hypot(x-u,z-v)<58) ||
        ownedPiers.some(([w,e,n,s])=>x>w&&x<e&&z>n&&z<s) ||
        sites.some(m=>m.station && Math.hypot(m.x-x,m.z-z)<58)) continue
      let span=8,px=x,pz=z,top=y
      for(let u=-24;u<=24;u+=24) for(let v=-24;v<=24;v+=24) {
        for(const [p,q] of cells.get(cell(x+u,z+v))||[]) {
          const ex=q.x-p.x,ez=q.z-p.z,r=ex*ex+ez*ez
          if(!r || (dx*ex+dz*ez)**2<.96*d*d*r) continue
          const f=((x-p.x)*ex+(z-p.z)*ez)/r
          if(f<0||f>1) continue
          const hx=p.x+ex*f,hz=p.z+ez*f,hy=p.y+(q.y-p.y)*f
          const width=Math.hypot(hx-x,hz-z)
          if(width<3.35||width>=span||Math.abs(y-hy)>.55) continue
          span=width
          px=(x+hx)/2
          pz=(z+hz)/2
          top=Math.max(y,hy)
        }
      }
      const base=ground(px,pz)
      if(top-base<4 || placed.some(p=>Math.abs(px-p.x)<18 && Math.abs(top-p.top)<2 &&
        Math.hypot(px-p.x,pz-p.z)<18)) continue
      const support={x:px,z:pz,base,top:top-1.55,u:-dz/d,v:dx/d,half:span===8?1.25:span/2+.85}
      placed.push(support)
      samples.piers.push(support)
    }
  }
}

// Test against the same indicative widths as the drawn streets. Keep
// shafts outside carriageways, spanning to the verges where necessary.
export function roadClearance(roads) {
  const bins=new Map()
  const cell=(x,z)=>Math.floor(x/32)+','+Math.floor(z/32)
  for(const [,width,,pts] of roads) {
    if(width<4) continue
    for(let i=1;i<pts.length;i++) {
      const [x,z]=pts[i-1],[a,b]=pts[i]
      const dx=a-x,dz=b-z,length=dx*dx+dz*dz
      if(!length) continue
      const pad=width/2+1.15
      const seg={x,z,dx,dz,length,r2:pad*pad}
      for(let u=Math.min(x,a)-pad;u<Math.max(x,a)+pad+32;u+=32) {
        for(let v=Math.min(z,b)-pad;v<Math.max(z,b)+pad+32;v+=32) {
          const key=cell(u,v)
          if(!bins.has(key)) bins.set(key,[])
          bins.get(key).push(seg)
        }
      }
    }
  }
  return (x,z)=>!(bins.get(cell(x,z))||[]).some(s=>{
    const t=clamp(((x-s.x)*s.dx+(z-s.z)*s.dz)/s.length)
    return (s.x+t*s.dx-x)**2+(s.z+t*s.dz-z)**2<s.r2
  })
}

export function pierFeet({x,z,u,v},clear) {
  if(clear(x,z)) return [0]
  const offsets=[]
  for(const sign of [-1,1]) {
    for(let d=1;d<=17;d+=.5) {
      if(!clear(x+u*d*sign,z+v*d*sign)) continue
      if(d<=3) return [d*sign]
      offsets.push(d*sign)
      break
    }
  }
  return offsets.length===2 ? offsets : []
}

function pier(batch,support,clear,ground) {
  const {x,z,top,u,v}=support
  const feet=pierFeet(support,clear)
  if(!feet.length) return
  let half=support.half
  const at=(i,j,y)=>[x+i*u-j*v,y,z+i*v+j*u]
  const corners=[[-1,-1],[1,-1],[1,1],[-1,1]]
  function column(y,h,a,b,foot=0,head=0) {
    for(let i=0;i<4;i++) {
      const [m,n]=corners[i], [s,t]=corners[(i+1)%4]
      batch.quad(at(foot+a*m,.77*n,y),at(head+b*m,.77*n,h),at(head+b*s,.77*t,h),at(foot+a*s,.77*t,y))
    }
  }
  batch.tint(0xb1afa5)
  for(const foot of feet) {
    const base=ground(x+u*foot,z+v*foot)
    if(top-base<2) return
    column(base-.7,top-1.8,.8,.8,foot,foot)
    if(feet.length===1) column(top-1.8,top-.65,.8,half,foot)
    else {
      half=Math.max(half,Math.abs(foot)+1)
      column(top-1.8,top-.65,.8,1,foot,foot)
    }
  }
  batch.tint(0xd3cfc1)
  column(top-.65,top,half,half)
  batch.quad(at(-half,-.77,top),at(-half,.77,top),at(half,.77,top),at(half,-.77,top))
}

// Condition the complete graph once, before any tiles stream in. Shared
// coordinates (including tile cuts and switches) share one rail elevation.
// Propagate raised points only. The 4.5% gradient bound is illustrative.
export function prepareMetro(corridors,ground) {
  const graph=new Map()
  function node(kind,x,z) {
    const key=x+','+z
    let n=graph.get(key)
    if(!n) {
      n={x,z,y:trackHeight(kind,x,z,ground),neighbors:[]}
      graph.set(key,n)
    }
    return n
  }
  const rows=Object.values(corridors).flat().filter(([kind])=>kind.startsWith('metro'))
  for(const row of rows) {
    const [kind,,,points]=row
    const samples=[]
    for(let i=1;i<points.length;i++) {
      const [a,b]=points[i-1], [c,d]=points[i]
      const n=Math.ceil(Math.hypot(c-a,d-b)/12)
      for(let j=0;j<n;j++) samples.push(node(kind,a+(c-a)*j/n,b+(d-b)*j/n))
    }
    samples.push(node(kind,...points.at(-1)))
    for(let i=1;i<samples.length;i++) {
      const a=samples[i-1],b=samples[i],dy=Math.hypot(a.x-b.x,a.z-b.z)*.045
      a.neighbors.push([b,dy])
      b.neighbors.push([a,dy])
    }
    // The separate Villa Lucre spur terminates here in the extract.
    // Keep the mapped end instead of joining it to either through rail.
    const end=samples.at(-1)
    if(row[1]==='w684868251' && end.x===4201.07 && end.z===-7360.37)
      samples.capped=true
    row[4]=samples
  }
  const work=[...graph.values()]
  for(let i=0;i<work.length;i++) {
    const n=work[i]
    for(const [other,dy] of n.neighbors) {
      if(other.y<n.y-dy) {
        other.y=n.y-dy
        work.push(other)
      }
    }
  }
  for(const node of graph.values()) delete node.neighbors
  assignPiers(rows,ground)
  // Keep station posts outside the track envelopes, even across tile edges.
  return roadClearance(rows.map(([kind,ref,width,points])=>[ref,4,true,points]))
}

export function viaduct(batch,width,samples,clear,ground) {
  for(const support of samples.piers) pier(batch,support,clear,ground)
  let last
  for(let i=0;i<samples.length;i++) {
    const {x,z,y}=samples[i], {x:a,z:b}=samples[Math.max(i-1,0)]
    const {x:c,z:d}=samples[Math.min(i+1,samples.length-1)]
    const scale=Math.hypot(c-a,d-b)||1
    const at=(offset,drop)=>[x-(d-b)*offset/scale,y-drop,z+(c-a)*offset/scale]
    const half=width/2
    const section=[at(half,.17),at(-half,.17),at(-half,.66),at(-1.07,1.6),
      at(1.07,1.6),at(half,.66),at(.81,0),at(.63,0),at(-.63,0),at(-.81,0)]
    if(last) {
      const band=(p,q)=>batch.quad(last[p],section[p],section[q],last[q])
      batch.tint(0x797c79)
      band(0,1)
      batch.tint(0xd3cfc1)
      for(let j=1;j<=5;j++) band(j,(j+1)%6)
      batch.tint(0xccccbb)
      band(6,7)
      band(8,9)
    }
    if(samples.capped && i===samples.length-1) {
      batch.tint(0xb4b3aa)
      batch.quad(section[1],section[0],section[5],section[2])
      batch.quad(section[2],section[5],section[4],section[3])
    }
    last=section
  }
}

// Elevated station outlines in the pinned city tiles. San Miguelito's
// w701608039 is the attached wing of w581769337, outside the track pair.
export const platformIds=new Set([
  533186421,581769337,701608039,1286623293,684868252,684874791,684868238,
  581765112,581774546,581776360,666341239,684868231,
  684868239,684868240,684868241,684868242,684868244,
  684868245,684868246,684868247,684868248,684868253,
  684889038,1157739243,1157741206
].map(id=>'w'+id))

export function platform(batch,rings,ground,height,basis,clear,offTrack) {
  const outline=rings[0]
  // In these tiles all Line 1 stations, including both parts of San
  // Miguelito, lie wholly west of the adjacent Line 2 station centre.
  const line=outline.every(([x])=>x<east[0]) ? 'metro1' : 'metro2'
  let highest=-Infinity,lowest=Infinity,base=Infinity
  for(const [x,z] of outline) {
    const y=trackHeight(line,x,z,ground)
    base=Math.min(base,ground(x,z))
    lowest=Math.min(lowest,y)
    highest=Math.max(highest,y)
  }
  // Preserve the tagged height at Pedregal. For the others, the level
  // count or type estimate describes the shell above its raised deck.
  const top=basis==='height' ? base+height : highest+height+2.1
  const deck=lowest-1.6
  batch.tint(0xaeb2ad)
  batch.polygon(rings,deck+.75,deck-.5,0xbbbcb3,0x807d75)
  batch.tint(0x637e85)
  batch.polygon(rings,top,top-.68,0xb7c8ca)
  batch.tint(0x4d838d)
  batch.polygon(rings,top-.72,top-1.31,0x86bfc0,0x708b90)
  let next=6
  for(let i=0;i<outline.length;i++) {
    const [x,z]=outline[i],[u,v]=outline[(i+1)%outline.length]
    const length=Math.hypot(x-u,z-v)
    for(;next<length;next+=14) {
      const px=x+(u-x)*next/length,pz=z+(v-z)*next/length
      if(offTrack && !offTrack(px,pz)) continue
      const square=r=>[[[px-r,pz-r],[px+r,pz-r],[px+r,pz+r],[px-r,pz+r]]]
      batch.tint(0xb6b2ac)
      if(clear(px,pz)) batch.polygon(square(.43),deck,ground(px,pz)-.55)
      batch.tint(0x66787b)
      batch.polygon(square(.21),top-.36,deck+.65)
    }
    next-=length
  }
  return Math.round((top-base)*10)/10
}
