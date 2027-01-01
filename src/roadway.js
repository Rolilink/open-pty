// Local metres, Y up. Widths and road grades come from the way. Slab,
// paint, verge and support dimensions below are illustrative estimates.
const slab = .72, walkway = 0xdacfb9
const asphalt = 0x565a5c, concrete = 0xb9b6a9, fascia = 0x918f87
const white = 0xf8f5e5, yellow = 0xf5be46
const mix = (a,b,t) => a + (b-a)*t
const lift = ([x,y,z],h) => [x,y+h,z]
const offset = (p,d,h=0) => [p.x+p.nx*d,p.y+h,p.z+p.nz*d]
const edge = (p,side,d=0,h=0) => offset(p,side*(p.half+d),h)

function batch(T,group,name,side) {
  const positions=[], colors=[], indices=[], palette=new Map()
  function quad(color,a,b,c,d) {
    if(!palette.has(color)) palette.set(color,new T.Color(color))
    const {r,g,b:blue}=palette.get(color)
    const i=positions.length/3
    for(const v of [a,b,c,d]) {
      positions.push(v[0],v[1],v[2])
      colors.push(r,g,blue)
    }
    indices.push(i,i+1,i+2,i,i+2,i+3)
  }
  const decks=[]
  let first=0
  function mark(w) {
    const end=indices.length/3
    if(w.deckRef && first<end) decks.push({first,end,...w.deckRef})
    first=end
  }
  function finish() {
    if(!positions.length) return
    const geometry=new T.BufferGeometry()
    geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3))
    geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3))
    geometry.setIndex(indices)
    geometry.computeVertexNormals()
    const mesh=new T.Mesh(geometry,new T.MeshLambertMaterial({vertexColors:true,side}))
    mesh.name=name
    if(decks.length)mesh.userData.decks=decks
    group.add(mesh)
  }
  return {quad,mark,finish}
}

// Normal of a constant-width miter. Limit excursions at very sharp turns.
function miter(p,a,b) {
  const scale=1/Math.max(.5,1+a.nx*b.nx+a.nz*b.nz)
  p.nx=(a.nx+b.nx)*scale
  p.nz=(a.nz+b.nz)*scale
}

function layout(ways) {
  const joints=new Map(), roads=[]
  for(const w of ways) {
    const rows=[], spans=[]
    for(const [i,[x,y,z]] of w.points.entries()) {
      const a=rows.at(-1)
      const length=a ? Math.hypot(x-a.x,z-a.z) : 0
      if(a && !length) continue
      const b={x,y,z,half:w.width/2,s:(a?.s??0)+length,ground:w.groundY?.[i]}
      if(a) {
        const span={a,b,length,nx:(a.z-z)/length,nz:(x-a.x)/length}
        if(spans.length) miter(a,spans.at(-1),span)
        else { a.nx=span.nx; a.nz=span.nz }
        b.nx=span.nx
        b.nz=span.nz
        spans.push(span)
      }
      rows.push(b)
    }
    if(!spans.length) continue
    roads.push({w,spans})
    for(const start of [true,false]) {
      const p=start?rows[0]:rows.at(-1)
      if(w.deckAxis && start===w.deckAtStart) {
        const [dx,dz]=w.deckAxis
        const sign=p.nz*dx-p.nx*dz<0?-1:1
        p.nx=-dz*sign
        p.nz=dx*sign
        p.half=(w.deckWidth??w.width)/2
        continue
      }
      const key=[p.x,p.y,p.z].join()
      if(!joints.has(key)) joints.set(key,[])
      const dir=start?1:-1
      joints.get(key).push({p,dir,nx:p.nx*dir,nz:p.nz*dir})
    }
  }
  // Pair the through carriageway across a fork. A side arm keeps its
  // square end inside the junction instead of steering the main deck.
  for(const ends of joints.values()) {
    let best=0, pair
    for(const a of ends) for(const b of ends) {
      const score=-(a.nx*b.nx+a.nz*b.nz)-.08*Math.abs(a.p.half-b.p.half)
      if(score>best) { best=score; pair=[a,b] }
    }
    if(!pair) continue
    const [a,b]=pair
    miter(a.p,a,{nx:-b.nx,nz:-b.nz})
    b.p.nx=-a.p.nx*b.dir
    b.p.nz=-a.p.nz*b.dir
    a.p.nx*=a.dir
    a.p.nz*=a.dir
  }
  return roads
}

// Index neighbouring road envelopes once. External obstacle lines have
// no height metadata, so their entire projected width is reserved.
function clearance(roads,obstacles) {
  const cells=new Map()
  const cell=x=>Math.floor(x/24)
  const key=(i,j)=>i*100000+j
  function add(w,a,b,half) {
    const dx=b.x-a.x,dz=b.z-a.z, padding=half+4
    const item={w,a,b,half,dx,dz,len2:dx*dx+dz*dz||1}
    for(let i=cell(Math.min(a.x,b.x)-padding);i<=cell(Math.max(a.x,b.x)+padding);i++)
      for(let j=cell(Math.min(a.z,b.z)-padding);j<=cell(Math.max(a.z,b.z)+padding);j++) {
        const k=key(i,j)
        if(!cells.has(k)) cells.set(k,[])
        cells.get(k).push(item)
      }
  }
  for(const {w,spans} of roads) for(const {a,b} of spans) add(w,a,b,Math.max(a.half,b.half))
  for(const [,width,[x,z],[u,v]] of obstacles) add(null,{x,z},{x:u,z:v},width/2)
  return (owner,[x,y,z],radius,pier=false)=>{
    for(const {w,a,b,half,dx,dz,len2} of cells.get(key(cell(x),cell(z)))??[]) {
      if(w===owner) continue
      const t=Math.max(0,Math.min(1,((x-a.x)*dx+(z-a.z)*dz)/len2))
      if((x-a.x-t*dx)**2+(z-a.z-t*dz)**2>(half+radius)**2) continue
      if(!w) return false
      const gap=y-mix(a.y,b.y,t)
      if(pier ? gap>1 : Math.abs(gap)<2.5) return false
    }
    return true
  }
}

function interpolate(a,b,t) {
  if(t===0) return a
  if(t===1) return b
  return {x:mix(a.x,b.x,t),y:mix(a.y,b.y,t),z:mix(a.z,b.z,t),
    nx:mix(a.nx,b.nx,t),nz:mix(a.nz,b.nz,t),half:mix(a.half,b.half,t),s:mix(a.s,b.s,t)}
}

function pavement(w,{a,b},surface,structure,paint) {
  const left=edge(a,-1),right=edge(a,1),endLeft=edge(b,-1),endRight=edge(b,1)
  // A full-width diagonal cuts across the grade on a sloping bend.
  // The common centre edge follows the supplied polyline exactly.
  const start=offset(a,0),end=offset(b,0)
  const pedestrian=w.footway===true
  const color=pedestrian?(w.walkTint??walkway):asphalt
  const depth=pedestrian ? .26 : w.bridge ? slab : 0
  surface(color,left,start,end,endLeft)
  surface(color,start,right,endRight,end)
  if(depth) {
    structure(fascia,lift(left,-depth),lift(endLeft,-depth),lift(endRight,-depth),lift(right,-depth))
  }
  for(const side of [-1,1]) {
    const u=side<0?left:right,v=side<0?endLeft:endRight
    function foot(p,[x,y,z]) {
      const bottom=depth?y-depth:Math.min(y-.2,(w.elevation?.(x,z)??p.ground??y-.76)-.18)
      return [x,bottom,z]
    }
    structure(depth?concrete:0x827c6d,u,v,foot(b,v),foot(a,u))
  }
  if(pedestrian) return
  const lanes=w.lanes??1
  for(let i=1;i<lanes;i++) {
    const center=w.oneway===false && i*2===lanes
    const stripe=(p,d)=>offset(p,(2*i/lanes-1)*Math.min(p.half,lanes*1.75)+d,.018)
    function line(p,q) {
      if(center&&w.doubleYellow) {
        for(const side of [-1,1]) {
          const lo=side*.13-.065,hi=side*.13+.065
          paint(yellow,stripe(p,lo),stripe(p,hi),stripe(q,hi),stripe(q,lo))
        }
      } else paint(center?yellow:white,stripe(p,-.07),stripe(p,.07),stripe(q,.07),stripe(q,-.07))
    }
    if(center) line(a,b)
    else for(let s=Math.floor(a.s/10)*10;s<b.s;s+=10) {
      if(s+3<=a.s) continue
      line(interpolate(a,b,Math.max(0,(s-a.s)/(b.s-a.s))),
           interpolate(a,b,Math.min(1,(s+3-a.s)/(b.s-a.s))))
    }
  }
}

// Rectangular members aligned with the local direction of travel.
function block(quad,p,side,along,width,length,low,high,color) {
  const corner=(d,f)=>[p.x+p.nx*d+p.nz*f,low,p.z+p.nz*d-p.nx*f]
  const ring=[]
  for(const [i,j] of [[-1,-1],[1,-1],[1,1],[-1,1]])
    ring.push(corner(side+i*width/2,along+j*length/2))
  const top=ring.map(v=>lift(v,high-low))
  for(let i=0;i<4;i++) {
    const j=(i+1)%4
    quad(color,ring[i],ring[j],top[j],top[i])
  }
  quad(color,...top)
  quad(color,...ring.reverse())
}

// Sweep a four-corner section along the road, capping only free ends.
function profileRun(quad,color,profile) {
  let end
  function close() {
    if(end) quad(color,...profile(end))
    end=undefined
  }
  function add(p,q) {
    const u=profile(p),v=profile(q)
    if(end!==p) {
      close()
      quad(color,...u)
    }
    for(let j=0;j<u.length;j++) {
      const k=(j+1)%u.length
      quad(color,u[j],v[j],v[k],u[k])
    }
    end=q
  }
  return {add,close}
}

function tunnelLining(spans,quad) {
  // Run to both portals, including the parts beyond the outer cover.
  // Leave 5 cm above the 5.5 m clearance plane so overlapping lids
  // never share a face. Use the pavement miters through bends.
  const ceiling=5.55, overhang=.42
  const roof=profileRun(quad,concrete,p=>[
    edge(p,-1,overhang,ceiling),edge(p,1,overhang,ceiling),
    edge(p,1,overhang,ceiling+.52),edge(p,-1,overhang,ceiling+.52)])
  const walls=[-1,1].map(side=>profileRun(quad,fascia,p=>[
    edge(p,side,-.04,-.16),edge(p,side,-.04,ceiling),
    edge(p,side,overhang,ceiling),edge(p,side,overhang,-.16)]))
  for(const part of [roof,...walls]) {
    for(const {a,b} of spans) part.add(a,b)
    part.close()
  }
}

function edgeRail(quad,side,pedestrian) {
  if(!pedestrian) return profileRun(quad,concrete,p=>[
    edge(p,side,0,-.32),edge(p,side,.1,.84),
    edge(p,side,.34,.84),edge(p,side,.42,-.32)])
  // Slim metal rails follow the grade and stay inside the slab edges.
  // Each side terminates independently, leaving the full approach open.
  const metal=0x727d7d
  const bars=[.55,1.1].map(h=>profileRun(quad,metal,p=>[
    edge(p,side,-.09,h-.055),edge(p,side,-.09,h),
    edge(p,side,-.03,h),edge(p,side,-.03,h-.055)]))
  function add(p,q) {
    for(const bar of bars) bar.add(p,q)
    const count=Math.ceil((q.s-p.s)/2.4)
    for(let i=0;i<count;i++) {
      const post=interpolate(p,q,(i+.5)/count)
      block(quad,post,side*(post.half-.06),0,.06,.06,post.y,post.y+1.08,metal)
    }
  }
  return {add,close:()=>bars.forEach(bar=>bar.close())}
}

function roadside(w,{a,b},side,rail,clear,quad,paint) {
  const stripe=(p,d)=>edge(p,side,d,.018)
  const color=side<0 && w.oneway!==false && !w.whiteEdges ? yellow : white
  const cuts=[a.s,b.s]
  const openings=w.openEdges??[]
  for(const [sign,start,end] of openings) if(sign===side) {
    if(start>a.s && start<b.s) cuts.push(start)
    if(end>a.s && end<b.s) cuts.push(end)
  }
  cuts.sort((x,y)=>x-y)
  const at=s=>interpolate(a,b,(s-a.s)/(b.s-a.s))
  for(let i=1;i<cuts.length;i++) {
    const lo=cuts[i-1],hi=cuts[i],mid=(lo+hi)/2
    if(hi<=lo || openings.some(([k,s,t])=>k===side && s<=mid && mid<=t)) continue
    const p=at(lo),q=at(hi)
    const pedestrian=w.footway===true
    if(!pedestrian) paint(color,stripe(p,-.32),stripe(p,-.18),stripe(q,-.18),stripe(q,-.32))
    if(w.tunnel || w.openRail || !(pedestrian || w.bridge || w.median)) continue
    const wide=w.bridge ? .42 : 1.35
    const center=pedestrian ? -.06 : wide/2
    const radius=pedestrian ? .05 : wide/2+.45
    let free=true
    const n=Math.ceil(hi-lo)
    for(let j=0;j<=n && free;j++) free=clear(w,edge(at(mix(lo,hi,j/n)),side,center),radius)
    if(!free) continue
    if(pedestrian || w.bridge) rail.add(p,q)
    else {
      const outer=r=>edge(r,side,wide,-.15)
      quad(0x829255,edge(p,side),edge(q,side),outer(q),outer(p))
      if(w.lights && side===-1) {
        for(let s=Math.ceil((lo-20)/42)*42+20;s<hi;s+=42) {
          const pole=at(s), y=pole.y
          block(quad,pole,-pole.half-.75,0,.17,.17,y-.18,y+8,fascia)
          block(quad,pole,-pole.half+.38,0,2.45,.22,y+7.94,y+8.1,concrete)
        }
      }
    }
  }
}

function supports(w,spans,clear,quad) {
  const length=spans.at(-1).b.s
  function place(s,offsets) {
    if(s<0 || s>length) return false
    let lo=0,hi=spans.length-1
    while(lo<hi) {
      const mid=(lo+hi)>>1
      if(spans[mid].b.s<s) lo=mid+1
      else hi=mid
    }
    const span=spans[lo]
    const {a,b,nx,nz}=span,t=(s-a.s)/span.length
    const p={...interpolate(a,b,t),nx,nz}
    const ground=mix(a.ground,b.ground,t)
    const feet=[]
    for(const d of offsets) {
      const point=offset(p,d),[x,,z]=point
      // Marine crossings supply a submerged footing datum in groundY.
      const base=ground<0 ? ground : w.elevation?.(x,z)??ground
      if(!Number.isFinite(base) || p.y-base<1.6 || !clear(w,point,1.05,true)) return false
      feet.push(base-.35)
    }
    for(const [i,d] of offsets.entries())
      block(quad,p,d,0,1.15,1.35,feet[i],p.y-.93,concrete)
    block(quad,p,0,0,w.width*.85,1.65,p.y-1.28,p.y-.55,fascia)
    return true
  }
  const d=Math.min(1.6,w.width*.21)
  const pair=w.width<5?[0]:[-d,d]
  // An explicit list, even an empty one, replaces automatic spacing.
  if(Array.isArray(w.piers)) {
    for(const s of w.piers) place(s,pair)
  } else if(!w.singlePiers && length>45) {
    const count=Math.ceil(length/38)
    for(let i=1;i<count;i++) {
      for(const shift of [0,5,-5,10,-10]) if(place(i*length/count+shift,pair)) break
    }
  }
  for(const [s,offset] of w.singlePiers??[]) place(s,[offset])
}

export function buildRoad(T,ways,obstacles=[]) {
  const group=new T.Group()
  const surface=batch(T,group,'Pavement',T.FrontSide)
  const paint=batch(T,group,'Lane markings',T.DoubleSide)
  const structure=batch(T,group,'Road structures and verges',T.DoubleSide)
  const roads=layout(ways),clear=clearance(roads,obstacles)
  for(const {w,spans} of roads) {
    for(const span of spans) pavement(w,span,surface.quad,structure.quad,paint.quad)
    for(const side of [-1,1]) {
      const rail=edgeRail(structure.quad,side,w.footway===true)
      for(const span of spans) roadside(w,span,side,rail,clear,structure.quad,paint.quad)
      rail.close()
    }
    if(w.tunnel) tunnelLining(spans,structure.quad)
    else if(w.bridge && w.footway!==true) supports(w,spans,clear,structure.quad)
    for(const part of [surface,paint,structure])part.mark(w)
  }
  for(const part of [surface,paint,structure]) part.finish()
  return group
}
