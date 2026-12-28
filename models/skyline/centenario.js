// Vía Centenario. © OpenStreetMap contributors, ODbL 1.0.
// https://www.openstreetmap.org/copyright — alignment notes in centenario.md.
// The independent cable-stayed crossing owns both these carriageways.
const mainSpan = new Set([147612784, 147612785])
// Across the skew end cuts, from w147612784 to w147612785 (city.py metres).
const cuts = [
  [[-13020.181, -6348.320], [-13007.458, -6339.074]],
  [[-12331.040, -7139.560], [-12317.382, -7127.681]],
]
const white = 0xf7f4dd, amber = 0xffcd58, pavement = 0x838584
const shoulder = 0x696e70, shadow = 0x595e63, stone = 0xb5b6b0, trim = 0xdcdcd3
const pitch = 13
const key = ([x,y,z]) => [x,y,z].map(n => n.toFixed(3)).join(',')
const mix = (a,b,t) => a + t*(b-a)

function normal(a,b) {
  const x = a[2]-b[2], z = b[0]-a[0], length = Math.hypot(x,z)
  return [x/length,z/length]
}

function miter(a,b) {
  const scale = 1 / Math.max(0.85, 1+a[0]*b[0]+a[1]*b[1])
  if (a[0]*b[0]+a[1]*b[1] < -0.8) return b
  return [(a[0]+b[0])*scale,(a[1]+b[1])*scale]
}

// Keep the input immutable. Repeated horizontal samples have no usable tangent.
function prepare(ways) {
  const roads = [], ends = new Map(), seen = new Set()
  for (const way of ways) {
    const id = Number(String(way.id).replace(/^w/,''))
    if (mainSpan.has(id) || seen.has(id) || !(way.width > 0)) continue
    const rows = []
    for (const [i,p] of way.points.entries()) {
      if (!p.every(Number.isFinite)) continue
      const prev = rows.at(-1)
      const ds = prev ? Math.hypot(p[0]-prev.p[0],p[2]-prev.p[2]) : 0
      if (prev && ds < 0.005) continue
      const s = (prev?.s ?? 0) + ds
      const ground = way.groundY?.[i]
      rows.push({p,s,ground:Number.isFinite(ground) ? ground : p[1]-(way.bridge ? 7 : 0.3)})
    }
    if (rows.length < 2) continue
    if (Number.isFinite(id)) seen.add(id)
    const road = {id, rows, whiteEdges:way.whiteEdges, deckAtStart:way.deckAtStart, deckAxis:way.deckAxis, deckWidth:way.deckWidth, length:rows.at(-1).s, half:way.width/2,
      lanes:Math.max(1,Math.min(10,Math.round(way.lanes) || 1)),piers:way.piers,openRail:way.openRail,
      openEdges:way.openEdges, singlePiers:way.singlePiers,
      bridge:!!way.bridge, tunnel:!!way.tunnel, one:way.oneway !== false,
      elevation:typeof way.elevation === 'function' ? way.elevation : null,
      median:way.median === true, lights:way.lights === true}
    roads.push(road)
    for (const start of [true,false]) {
      const k = key(rows.at(start ? 0 : -1).p)
      if (!ends.has(k)) ends.set(k,[])
      ends.get(k).push({road,start})
    }
  }
  for (const arms of ends.values()) {
    // At the Paitilla merge and fork the separate ramp has its own
    // approach angle. Keep the two motorway halves on one common miter.
    const pair=arms.length===3
      ? arms.filter(({road})=>road.id!==1126499083 && road.id!==176099323)
      : arms
    if (pair.length !== 2) continue // branch, dead end or separate bridge model
    for (let i = 0; i < 2; i++) {
      const {road,start} = pair[i]
      road[start ? 'prev' : 'next'] = pair[1-i]
    }
  }
  // Carry the paint cadence along chains, independently of input order.
  for (const first of [...roads.filter(r => !r.prev || r.prev.start), ...roads]) {
    let road = first, phase = 0
    while (road && road.phase === undefined) {
      road.phase = phase
      phase = (phase+road.length)%pitch
      road = road.next?.start ? road.next.road : null
    }
  }
  return roads
}

function sections(road) {
  const {rows,length,prev,next,half} = road
  const adjacent = link => link?.road.rows.at(link.start ? 1 : -2).p
  const shared = link => link ? (half+link.road.half)/2 : half
  const taper = Math.min(30,length/2)
  const stations = rows.map(({p,s,ground},i) => {
    const a = i ? rows[i-1].p : adjacent(prev)
    const b = i+1 < rows.length ? rows[i+1].p : adjacent(next)
    let [rx,rz] = a && b ? miter(normal(a,p),normal(p,b)) : a ? normal(a,p) : normal(p,b)
    if (!a || !b) {
      for (const pair of cuts) {
        if (!pair.some(([x,z]) => Math.hypot(p[0]-x,p[2]-z) < 0.1)) continue
        const x = pair[1][0]-pair[0][0], z = pair[1][1]-pair[0][1]
        const scale = Math.sign(rx*x+rz*z)/Math.hypot(x,z)
        rx = x*scale
        rz = z*scale
      }
    }
    // Taper the northern approaches to the full width of each
    // abutment. Away from it the opposite carriageway comes closer.
    if(road.deckWidth) {
      const f=Math.min(1,(road.deckAtStart?s:length-s)/taper)
      if(f===0) {
        rx=-road.deckAxis[1]
        rz=road.deckAxis[0]
      }
      return {x:p[0],y:p[1],z:p[2],rx,rz,h:mix(road.deckWidth/2,half,f),s,ground}
    }
    const h = s < taper ? mix(shared(prev),half,s/taper) :
      s > length-taper ? mix(shared(next),half,(length-s)/taper) : half
    return {x:p[0],y:p[1],z:p[2],rx,rz,h,s,ground}
  })
  // Split at the ends of width transitions even on sparsely sampled straights.
  for (const [link,s] of [[prev,taper],[next,length-taper]]) {
    if (shared(link) === half) continue
    const i = stations.findIndex(p => p.s >= s)
    if (stations[i].s-s > 0.05 && s-stations[i-1].s > 0.05)
      stations.splice(i,0,{...between(stations[i-1],stations[i],s),h:half})
  }
  // Expand each [side,startS,endS] to whole intersected sections so panels
  // cannot float where a short opening removed a longer parapet segment.
  if (road.openEdges?.length) {
    road.openEdges = road.openEdges.filter(([,start,end]) => start < end).map(([side,start,end]) => [
      side, stations.findLast(p => p.s <= start)?.s ?? 0,
      stations.find(p => p.s >= end)?.s ?? length,
    ])
  }
  return stations
}

function between(a,b,s) {
  const t = (s-a.s)/(b.s-a.s)
  return {s,x:mix(a.x,b.x,t),y:mix(a.y,b.y,t),z:mix(a.z,b.z,t),
    h:mix(a.h,b.h,t),rx:mix(a.rx,b.rx,t),rz:mix(a.rz,b.rz,t),ground:mix(a.ground,b.ground,t)}
}
const point = (c,u,h) => [c.x+c.rx*u,c.y+h,c.z+c.rz*u]

// Index nearby alignments once. A flagged verge can still meet an unflagged
// ramp or run out of room where the opposing carriageway bends inwards.
function surroundings(roads) {
  const cells = new Map(), cell = x => Math.floor(x/40)
  for (const road of roads) {
    const rows = road.sections
    for (let i = 1; i < rows.length; i++) {
      const a = rows[i-1], b = rows[i]
      const segment = {road,a,b,dx:b.x-a.x,dz:b.z-a.z}
      const margin = Math.max(a.h,b.h)+14
      for (let x = cell(Math.min(a.x,b.x)-margin); x <= cell(Math.max(a.x,b.x)+margin); x++)
        for (let z = cell(Math.min(a.z,b.z)-margin); z <= cell(Math.max(a.z,b.z)+margin); z++) {
          const k = x+','+z
          if (!cells.has(k)) cells.set(k,[])
          cells.get(k).push(segment)
        }
    }
  }
  return (road,c,u) => {
    const [x,y,z] = point(c,u,0)
    let clear = Infinity, opposite = Infinity
    for (const seg of cells.get(cell(x)+','+cell(z)) ?? []) {
      if (seg.road === road) continue
      const {a,b,dx,dz} = seg
      const length = b.s-a.s
      const t = Math.max(0,Math.min(1,((x-a.x)*dx+(z-a.z)*dz)/(length*length)))
      const ex = x-mix(a.x,b.x,t), ez = z-mix(a.z,b.z,t)
      const gap = Math.hypot(ex,ez)-mix(a.h,b.h,t)
      clear = Math.min(clear,gap)
      if (seg.road.one && (dx*c.rz-dz*c.rx) < -0.8*length && ex*c.rx+ez*c.rz > 0 &&
          Math.abs(y-mix(a.y,b.y,t)) < 3) opposite = Math.min(opposite,gap)
    }
    return {clear,opposite}
  }
}

// Spatial batches let Three cull long stretches of the corridor. One opaque
// vertex-colour material, no textures, lights, independent road objects or LOD.
export function buildRoad(THREE, ways, obstacles=[]) {
  const group = new THREE.Group()
  group.name = 'Vía Centenario'
  const buckets = new Map(), colors = new Map()
  let batch
  function select(c) {
    const key = Math.floor(c.x/2048)+','+Math.floor(c.z/2048)
    if (!buckets.has(key)) buckets.set(key,{positions:[],colors:[],indices:[]})
    batch = buckets.get(key)
  }
  function face(color,a,b,c,d) {
    if (!colors.has(color)) colors.set(color,new THREE.Color(color))
    const tint = colors.get(color), i = batch.positions.length/3
    for (const p of [a,b,c,d]) {
      batch.positions.push(...p)
      batch.colors.push(tint.r,tint.g,tint.b)
    }
    batch.indices.push(i,i+1,i+2,i,i+2,i+3)
  }
  // Clockwise cross-section from the approach. Open profiles use only
  // the exposed faces. Caps close free ends, never the traffic opening.
  function sweep(a,b,profile,tints,capStart=false,capEnd=false,cap=stone) {
    const ring = c => profile(c.h).map(([u,y]) => point(c,u,y))
    const m = ring(a), n = ring(b)
    for (let i = 0; i < tints.length; i++) {
      const j = (i+1)%m.length
      face(tints[i],m[i],m[j],n[j],n[i])
    }
    if (capStart) face(cap,...m.reverse())
    if (capEnd) face(cap,...n)
  }

  // Warm, dark retaining faces below the concrete lip. Only the two side
  // planes extend downward. Never put a wall across a way end.
  function skirt(road,a,b,side) {
    const p = point(a,side*a.h,-0.3), q = point(b,side*b.h,-0.3)
    const grade = t => {
      const y = road.elevation?.(mix(p[0],q[0],t),mix(p[2],q[2],t))
      return Number.isFinite(y) ? y : mix(a.ground,b.ground,t)
    }
    const y0 = grade(0), y1 = grade(1)
    let sag = 0
    // The host terrain is linear between 5 m cell edges and SW–NE diagonals.
    // Bury the lower edge enough to cover intermediate dips with one quad.
    if (road.elevation) {
      const check = (u,v) => {
        const low = Math.min(u,v), high = Math.max(u,v)
        for (let k = Math.floor(low/5)*5+5; k < high; k += 5) {
          const t = (k-u)/(v-u)
          sag = Math.max(sag,mix(y0,y1,t)-grade(t))
        }
      }
      check(p[0],q[0])
      check(p[2],q[2])
      check(p[0]+p[2],q[0]+q[2])
    }
    if (y0-sag >= p[1]-0.001 && y1-sag >= q[1]-0.001) return
    const lowP = [p[0],Math.min(p[1]-0.01,y0-sag-0.08),p[2]]
    const lowQ = [q[0],Math.min(q[1]-0.01,y1-sag-0.08),q[2]]
    if (side < 0) face(0x564d43,lowP,p,q,lowQ)
    else face(0x564d43,p,lowP,lowQ,q)
  }

  function surface(road,a,b) {
    // Carry the two native Chagres paint layouts through their approaches.
    const inset = h => road.deckWidth ? h-(road.one ? 3.67 : 3.55) : Math.min(h*0.22, Math.max(0.35,h-road.lanes*1.8))
    const edges = h => {
      const w = h-inset(h)
      return [[-h,-0.3],[-h,0],[-w-0.09,0],[-w+0.09,0],[0,0],
        [w-0.09,0],[w+0.09,0],[h,0],[h,-0.3]]
    }
    // End branch edge stripes before they cross the through lanes.
    const merge=(road.id===1126499083 && road.length-b.s<31) ||
      (road.id===176099323 && a.s<25) ||
      (road.id===49933117 && road.length-b.s<34) ||
      ([49933119,152178380,82220751].includes(road.id) && a.s<45)
    sweep(a,b,edges,merge
      ? [shadow,pavement,pavement,pavement,pavement,pavement,pavement,shadow]
      : [shadow,shoulder,road.one && !road.deckWidth && !road.whiteEdges ? amber : white,pavement,pavement,white,shoulder,shadow])
    if (!road.bridge && !road.tunnel) {
      skirt(road,a,b,-1)
      skirt(road,a,b,1)
    }
    for (let lane = 1; lane < road.lanes; lane++) {
      const median = !road.one && lane*2 === road.lanes
      const stripe = (p,q) => {
        if (median && road.deckWidth) {
          for (const c of [-.133,.133])
            face(amber,point(p,c-.062,.009),point(p,c+.062,.009),
              point(q,c+.062,.009),point(q,c-.062,.009))
          return
        }
        const x = c => (c.h-inset(c.h))*(2*lane/road.lanes-1)
        face(median ? amber : white,point(p,x(p)-0.09,0.035),point(p,x(p)+0.09,0.035),
          point(q,x(q)+0.09,0.035),point(q,x(q)-0.09,0.035))
      }
      if (median) stripe(a,b)
      else {
        for (let s = a.s-(a.s+road.phase)%pitch; s < b.s; s += pitch) {
          const start = Math.max(a.s,s), end = Math.min(b.s,s+4.5)
          if (end-start > 0.01) stripe(between(a,b,start),between(a,b,end))
        }
      }
    }
  }

  // Two elevated branches converge before the La Paz deck. Leave the
  // shared pavement open where their inward parapets would cross a lane.
  function sharedEdge(road,side,a,b,s=b.s) {
    if (road.openEdges?.some(([edge,start,end]) =>
      edge === side && Math.max(a.s,start) < Math.min(b.s,end))) return true
    if (road.id===147613381 && side===1) return s<20
    if (road.id===147613393 && side===-1) return s<20
    // n1608197373 is 54.17 m along w147613383, inside the way.
    if (road.id===147613383) return side===1 && s>18 && s<54.2
    return road.length-s<36 && ((road.id===1264540514 && side===-1) ||
      (road.id===620977821 && side===1) || (road.id===147613388 && side===-1))
  }

  function viaduct(road,a,b) {
    const first = a.s === 0 && !road.prev?.road.bridge
    const last = b.s === road.length && !road.next?.road.bridge
    sweep(a,b,h => [[h,-0.3],[h,-0.62],[h*0.74,-0.94],[h*0.65,-1.65],
      [-h*0.65,-1.65],[-h*0.74,-0.94],[-h,-0.62],[-h,-0.3]],
      [stone,shadow,stone,shadow,stone,shadow,stone])
    for (const side of [-1,1]) {
      if (sharedEdge(road,side,a,b)) continue
      const offset = h => side*h + side*0.21
      sweep(a,b,h => [[offset(h)-0.21,-0.56],[offset(h)-0.21,0.16],
        [offset(h)+0.21,0.16],[offset(h)+0.21,-0.56]],[stone,trim,stone,shadow],first,last)
      if (road.openRail) {
        const rail=0xd79e54
        for(const y of [.48,.89]) sweep(a,b,h => [[offset(h)-.08,y],[offset(h)-.08,y+.13],
          [offset(h)+.08,y+.13],[offset(h)+.08,y]],[rail,rail,rail,shadow],first,last)
        const n=Math.ceil((b.s-a.s)/3.5)
        for (let i=0;i<n;i++) {
          const s=a.s+(i+.5)*(b.s-a.s)/n
          sweep(between(a,b,s-.08),between(a,b,s+.08),h=>[[offset(h)-.08,.16],[offset(h)-.08,1],
            [offset(h)+.08,1],[offset(h)+.08,.16]],[rail,rail,rail,shadow],true,true,rail)
        }
        continue
      }
      sweep(a,b,h => [[offset(h)-0.19,0.16],[offset(h)-0.1,0.92],
        [offset(h)+0.1,0.92],[offset(h)+0.19,0.16]],[stone,trim,stone,shadow],first,last)
    }
  }

  // Small retroreflective panels sit on the sloping inner faces. Preserve
  // the entire supplied width even at the bases of the parapets.
  function reflectors(road,at) {
    for (let s = 1; s < road.length-0.4; s += 12.5) {
      const a = at(s-0.16), b = at(s+0.16)
      select(a)
      for (const sign of [-1,1]) {
        if (sharedEdge(road,sign,a,b,s)) continue
        const panel = c => [point(c,sign*(c.h+0.076),0.76),point(c,sign*(c.h+0.052),0.56)]
        const [p,q] = panel(a), [r,t] = panel(b)
        if (sign < 0) face(road.one ? amber : white,p,q,t,r)
        else face(white,r,t,q,p)
      }
    }
  }

  // Move a section longitudinally to build small solids normal to the
  // local cross section. Keep the uprights vertical on graded pavement.
  function solid(c,depth,profile,tint,closed=true) {
    const d = depth/(2*Math.hypot(c.rx,c.rz))
    const move = k => ({...c,x:c.x+k*c.rz,z:c.z-k*c.rx})
    sweep(move(-d),move(d),() => profile,[tint,tint,tint,tint],closed,closed,tint)
  }

  // Distances follow the horizontal centreline. Use a unit normal here so
  // a bend's pavement miter cannot stretch the shaft or its lateral offset.
  function singlePier(road,c,offset) {
    const scale = Math.hypot(c.rx,c.rz)
    if (!scale) return
    const frame = {...c,rx:c.rx/scale,rz:c.rz/scale}
    const [x,,z] = point(frame,offset,0)
    const sample = road.elevation?.(x,z)
    const ground = Number.isFinite(sample) ? sample : c.ground
    if (ground >= c.y-2.5) return
    const bottom = ground-c.y-0.35
    const left = Math.min(-.64*c.h,offset-.6)
    const right = Math.max(.64*c.h,offset+.6)
    select(c)
    solid(frame,1.2,[[offset-.6,-2.5],[offset+.6,-2.5],[offset+.6,bottom],[offset-.6,bottom]],stone)
    solid(frame,1.25,[[left,-1.64],[right,-1.64],[right,-2.5],[left,-2.5]],stone)
  }

  // Abutments sit under the ends. Keep the channel or underpass open
  // in the middle. The two Río Perico decks carry a pair of intermediate bents.
  function supports(road,at) {
    const L = road.length
    const bent = (s,abutment) => {
      const c = at(s)
      const bottom = c.ground-c.y-0.35
      if (bottom >= -1.7) return
      select(c)
      const box = (x,r,low,high,d) => {
        sweep(at(s-d),at(s+d),() => [[x-r,high],[x+r,high],[x+r,low],[x-r,low]],
          [stone,stone,shadow,stone],true,true)
      }
      if (abutment || bottom > -3) box(0,c.h*0.62,bottom,-1.64,0.68)
      else {
        box(0,c.h*0.68,-2.55,-1.64,0.92)
        for (const side of [-1,1]) box(side*c.h*0.39,0.71,bottom,-2.5,0.77)
      }
    }
    if (L < 5) return
    if (!road.prev?.road.bridge) bent(0.8,true)
    if (!road.next?.road.bridge) bent(L-0.8,true)
    for (const [s,offset] of road.singlePiers ?? []) {
      if (s >= 0 && s <= L && Number.isFinite(offset)) singlePier(road,at(s),offset)
    }
    if (road.piers) {
      for (const s of road.piers) bent(s,false)
    } else if (L > 70) {
      const n = Math.max(2,Math.ceil(L/42)-1)
      for (let i = 0; i < n; i++) bent(L*(i+0.5)/n,false)
    }
  }

  // Paitilla. Follow the exact same mitered stations as the roadway.
  // Concrete panels, transverse beams and twin rows of lights are
  // interpreted from the street observations credited in WEST.md.
  function lining(road,at) {
    const rows=road.sections
    for(let i=1;i<rows.length;i++) {
      const a=rows[i-1],b=rows[i]
      select(a)
      sweep(a,b,h=>[[-h,6],[h,6],[h,5.89],[-h,5.89]],
        [stone,stone,0x595858,stone])
      for(const side of [-1,1]) {
        const h=road.half
        const wall=(offset,width,low,high,color)=>{
          const mid=side*offset,l=mid-width/2,r=mid+width/2
          sweep(a,b,()=>[[l,high],[r,high],[r,low],[l,low]],Array(4).fill(color))
        }
        wall(h+.23,.46,-.65,6,0x9d9c94)
        wall(h-.015,.06,.08,.54,0x676962)
        wall(h-.015,.06,3.22,3.26,0x70736e)
      }
    }
    for(let s=3;s<road.length-2;s+=2.6) {
      const a=at(s-.19),b=at(s+.19)
      select(a)
      sweep(a,b,h=>[[-h,5.91],[h,5.91],[h,5.54],[-h,5.54]],
        [shadow,stone,0x929189,stone],true,true)
    }
    for(let s=3;s<road.length-2;s+=7.8) {
      const a=at(s-.58),b=at(s+.58)
      for(const sign of [-1,1]) {
        const c=sign*(road.half-.23)
        sweep(a,b,()=>[[c-.21,5.3],[c+.21,5.3],[c+.21,5.13],[c-.21,5.13]],
          [shadow,white,white,white],true,true,white)
      }
    }
  }

  function portal(road,at,start) {
    const length = Math.min(2,road.length*0.45)
    const a = at(start ? 0 : road.length-length), b = at(start ? length : road.length)
    select(a)
    const box = (fn,lo,hi,colors) => sweep(a,b,h => {
      const [l,r] = fn(h)
      return [[l,hi],[r,hi],[r,lo],[l,lo]]
    },colors,true,true)
    // Recessed soffit and two exposed transverse beams per collar.
    box(h => [-h-0.65,h+0.65],5.94,6.25,[trim,stone,shadow,stone])
    const depth = Math.min(0.38,length*0.24)
    for (const s of [a.s,b.s-depth]) {
      sweep(at(s),at(s+depth),h => [[-h,5.94],[h,5.94],[h,5.5],[-h,5.5]],
        [stone,stone,shadow,stone],true,true)
    }
    for (const side of [-1,1]) {
      box(h => side < 0 ? [-h-0.65,-h] : [h,h+0.65],-0.35,5.94,[stone,shadow,shadow,stone])
      const lip = at(start ? 0 : road.length)
      const outer = at(start ? length : road.length)
      const marker = (u,y) => {
        const p = point(lip,side*(lip.h+u),y)
        p[0] += (lip.x-outer.x)*0.02/length
        p[2] += (lip.z-outer.z)*0.02/length
        return p
      }
      for (let j = 0; j < 6; j++) {
        const y = 0.35+j*0.35
        const band = [marker(0.1,y+0.35),marker(0.55,y+0.58),marker(0.55,y+0.23),marker(0.1,y)]
        face(j%2 ? amber : 0x34373b,...(start === (side > 0) ? band.reverse() : band))
      }
    }
  }

  const zinc = 0x99a5ad, metal = 0x677681
  function furniture(road,at,nearby) {
    const L = road.length
    function upright(c,x,r,foot,top,tint,closed=true) {
      solid(c,2*r,[[x-r,top],[x+r,top],[x+r,foot],[x-r,foot]],tint,closed)
    }
    const foot = c => Math.max(-2.5,Math.min(-0.38,c.ground-c.y-0.25))
    if (road.median) {
      // Folded W section, with the visible crests facing traffic.
      const rail = h => [[-h-0.55,0.89],[-h-0.43,0.8],[-h-0.54,0.69],
        [-h-0.43,0.58],[-h-0.55,0.49]]
      // Clip against ramps in short steps. Keep only bends and cut points
      // in the mesh and place the first and last posts on each surviving run.
      const rows = road.sections
      let run = []
      function finishRail() {
        const length = run.length ? run.at(-1).s-run[0].s : 0
        if (length >= 3) {
          for (let i = 1; i < run.length; i++) {
            select(run[i-1])
            sweep(run[i-1],run[i],rail,[trim,metal,zinc,metal,metal])
          }
          const bays = Math.ceil(length/6)
          for (let i = 0; i <= bays; i++) {
            const c = at(run[0].s+0.16+(length-0.32)*i/bays)
            select(c)
            upright(c,-c.h-0.62,0.085,foot(c),0.86,metal,false)
          }
        }
        run = []
      }
      for (let i = 1; i < rows.length; i++) {
        const a = rows[i-1], b = rows[i]
        const start = Math.max(a.s,5), end = Math.min(b.s,L-5)
        if (end <= start) continue
        const n = Math.ceil((end-start)/1.5)
        let last
        for (let j = 0; j <= n; j++) {
          const c = between(a,b,mix(start,end,j/n))
          if (nearby(road,c,-c.h-0.62).clear > 1.25) {
            if (!run.length || (j === n && c.s-run.at(-1).s > 0.01)) run.push(c)
            last = c
          } else if (run.length) {
            if (last && last.s-run.at(-1).s > 0.01) run.push(last)
            finishRail()
          }
        }
      }
      finishRail()
    }
    if (!road.lights) return
    // Only the designated carriageway supplies masts. Use the midpoint
    // of a narrow median and stay near this verge on very wide ones.
    for (let s = 22; s <= L-22; s += 46) {
      const c = at(s)
      const gap = nearby(road,c,-c.h).opposite
      if (gap < 2.6) continue
      const u = -c.h-(Number.isFinite(gap) ? Math.min(3.6,gap/2) : 1.45)
      if (nearby(road,c,u).clear < 1.22) continue
      select(c)
      upright(c,u,0.32,foot(c),0.46,stone)
      upright(c,u,0.115,0.46,10.65,metal)
      for (const sign of [-1,1]) {
        const end = u+sign*3.65
        const arm = [[u,10.45],[end,11.35],[end,11.2],[u,10.25]]
        solid(c,0.15,sign > 0 ? arm : arm.reverse(),metal)
        solid(c,0.46,[[end-0.54,11.4],[end+0.54,11.4],[end+0.54,11.18],[end-0.54,11.18]],zinc)
        solid(c,0.39,[[end-0.46,11.18],[end+0.46,11.18],[end+0.46,11.1],[end-0.46,11.1]],white)
      }
    }
  }

  const roads = prepare(ways)
  for (const road of roads) road.sections = sections(road)
  const eligible = r => r.one && !r.bridge && !r.tunnel && (r.lights || r.median)
  // Other roads are drawn by the city tiles. Exclude them from the
  // verge furniture without changing the topology of the road mesh.
  const occupied = []
  for (const [,width,[x,z],[u,v]] of obstacles) {
    const s = Math.hypot(x-u,z-v)
    if (s > 0) occupied.push({one:false,sections:[{x,z,h:width/2,s:0},{x:u,z:v,h:width/2,s}]})
  }
  const nearby = roads.some(eligible) && surroundings([...roads,...occupied])
  for (const road of roads) {
    const rows = road.sections
    const at = s => {
      if (s <= 0) return rows[0]
      if (s >= road.length) return rows.at(-1)
      let lo = 0, hi = rows.length-1
      while (hi-lo > 1) {
        const mid = (lo+hi) >> 1
        if (rows[mid].s < s) lo = mid
        else hi = mid
      }
      return between(rows[lo],rows[hi],s)
    }
    for (let i = 1; i < rows.length; i++) {
      const a = rows[i-1], b = rows[i]
      select(a)
      surface(road,a,b)
      if (road.bridge && !road.tunnel) viaduct(road,a,b)
    }
    if (road.tunnel) {
      if (road.id===26488072 || road.id===386415590) lining(road,at)
      if (!road.prev?.road.tunnel) portal(road,at,true)
      if (!road.next?.road.tunnel) portal(road,at,false)
    } else if (road.bridge) {
      supports(road,at)
      if (!road.openRail) reflectors(road,at)
    } else if (eligible(road)) furniture(road,at,nearby)
  }
  const material = new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.88})
  for (const [key,b] of buckets) {
    const g = new THREE.BufferGeometry()
    g.setAttribute('position',new THREE.Float32BufferAttribute(b.positions,3))
    g.setAttribute('color',new THREE.Float32BufferAttribute(b.colors,3))
    g.setIndex(b.indices)
    g.computeVertexNormals()
    g.computeBoundingBox()
    g.computeBoundingSphere()
    const mesh = new THREE.Mesh(g,material)
    mesh.name = 'Centenario '+key
    group.add(mesh)
  }
  return group
}
