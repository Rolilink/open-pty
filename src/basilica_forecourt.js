// Original procedural geometry and code, CC0 1.0.
// https://creativecommons.org/publicdomain/zero/1.0/
// Mapped alignments © OpenStreetMap contributors, ODbL 1.0.
// https://www.openstreetmap.org/copyright
// https://opendatacommons.org/licenses/odbl/1-0/
// Geofabrik Panama 2026-12-26, pinned in SOURCES.md. C1 #18.
// Forms use the supplied factual observations of the 2024 MrJaca26 photo
// (Wikimedia Commons, CC BY 4.0, separately recorded by the contributor).
export const basilicaForecourtOwner = 28878183
const fence = [ // w1490874662 v1, in mapped node order
  [-1974.6334,-65.6306], [-1971.9063,-65.5864], [-1962.746,-81.6899],
  [-1955.9061,-93.7233], [-1959.0071,-95.515]
]
const gate = fence[2] // n13663758891 v1
const entrance = [-1966.1,-83.3821] // n13663758892 v1 on w255532408 v10

// Dimensions, materials, end setbacks, gate width and planting are estimates.
const iron = 0x252829
const stone = [0x42413d,0x515049,0x494843,0x5b5850,0x454642]
const tread = 0xaaa295
const riser = 0x7f786d

function span(a,b) {
  const length = Math.hypot(b[0]-a[0],b[1]-a[1])
  const dx = (b[0]-a[0])/length, dz = (b[1]-a[1])/length
  return {
    length,
    plan: (s,d=0)=>[a[0]+s*dx+d*dz,a[1]+s*dz-d*dx],
    local: ([x,z])=>[(x-a[0])*dx+(z-a[1])*dz,(x-a[0])*dz-(z-a[1])*dx]
  }
}

// Open-bottom prism. Positive depth is the right side of the section in plan.
function prism(batch,plan,s0,s1,d0,d1,base,top,color) {
  const corners = [plan(s0,d0),plan(s1,d0),plan(s1,d1),plan(s0,d1)]
  const lower = corners.map(([x,z])=>[x,base(x,z),z])
  const upper = corners.map(([x,z])=>[x,top(x,z),z])
  batch.tint(color)
  batch.quad(...upper)
  for(let i=0;i<4;i++) {
    const j=(i+1)%4
    batch.quad(upper[i],lower[i],lower[j],upper[j])
  }
}

function fenceRun(batch,ground,{plan},from,to) {
  const cells = Math.ceil((to-from)/.68)
  const width = (to-from)/cells
  for(let i=0;i<cells;i++) {
    const a = from+width*i, b = a+width
    const depth = .16+.02*(i%3)
    const height = .478
    prism(batch,plan,a+.008,b-.008,-depth,depth,
      (x,z)=>ground(x,z)-.045,(x,z)=>ground(x,z)+height,stone[i%stone.length])
  }
  const bays = Math.ceil((to-from)/2)
  for(let i=0;i<bays;i++) {
    const a=from+(to-from)*i/bays, b=from+(to-from)*(i+1)/bays
    // A continuous stone coping ties the individual blocks together.
    const cap=to-from<4 ? .186 : .215
    prism(batch,plan,a,b,-cap,cap,(x,z)=>ground(x,z)+.468,
      (x,z)=>ground(x,z)+.52,0x57534e)
    for(const h of [.57,1.20]) {
      prism(batch,plan,a,b,-.018,.018,(x,z)=>ground(x,z)+h,
        (x,z)=>ground(x,z)+h+.035,iron)
    }
  }
  const bars = Math.ceil((to-from)/.34)
  for(let i=0;i<bars;i++) {
    const s = from+(to-from)*(i+.5)/bars
    const y = ground(...plan(s))
    prism(batch,plan,s-.016,s+.016,-.016,.016,()=>y+.38,()=>y+1.29,iron)
  }
}

function approach(batch,ground,front) {
  // The existing DSM falls toward the entrance (20.14 to 20.02 m EGM2008).
  // Four broad descending surfaces retain that grade and a small crossfall.
  // The last edge is 0.24 m outside the mapped facade at its nearest corner.
  const [entryStation,entryDepth]=front.local(entrance)
  const limits = [0,.89,1.77,2.65,entryDepth-.242]
  const surface = (s,d,h)=>{
    const [x,z]=front.plan(s+entryStation*d/entryDepth,d)
    return [x,h,z]
  }
  const edge = (d,h)=>[-1.68,1.68].map(s=>surface(s,d,h+s*.022))
  const first = ground(...gate)+.055
  const last = ground(...entrance)+.054
  let previous
  for(let i=0;i<limits.length-1;i++) {
    const startHeight = first+(last-first)*i/3
    const fall = i===3 ? .029 : .004
    const a = edge(limits[i],startHeight)
    const b = edge(limits[i+1],startHeight-fall)
    batch.tint(tread)
    batch.quad(a[0],a[1],b[1],b[0])
    batch.tint(riser)
    const buried = ([x,,z])=>[x,ground(x,z)-.05,z]
    batch.quad(b[0],buried(b[0]),buried(a[0]),a[0])
    batch.quad(a[1],buried(a[1]),buried(b[1]),b[1])
    if(previous) batch.quad(previous[1],a[1],a[0],previous[0])
    else batch.quad(a[0],buried(a[0]),buried(a[1]),a[1])
    previous=b
  }
  const [left,right]=previous
  batch.quad(right,[right[0],ground(right[0],right[2])-.05,right[2]],
    [left[0],ground(left[0],left[2])-.05,left[2]],left)
}

function palm(batch,ground,[x,z],height,phase) {
  const y=ground(x,z)
  const ring=(radius,h,lean=0)=>Array.from({length:8},(_,i)=>{
    const a=i*Math.PI/4
    return [x+Math.cos(a)*radius+lean,y+h,z+Math.sin(a)*radius]
  })
  const shade=ring(.20,0).map(([x,,z])=>[x,ground(x,z)+.014,z])
  const root=ring(.103,-.025)
  const stem=ring(.066,.23,.013)
  const neck=ring(.046,height,.055)
  for(let i=0;i<8;i++) {
    const j=(i+1)%8
    // Small, terrain-following contact shade. The tile mesh receives lighting.
    batch.tint(i%2 ? 0x625a46 : 0x595240)
    batch.triangle([x,y+.014,z],shade[j],shade[i])
    batch.tint(i%2 ? 0x816849 : 0x6b553e)
    batch.quad(root[i],stem[i],stem[j],root[j])
    batch.quad(stem[i],neck[i],neck[j],stem[j])
  }

  for(let i=0;i<10;i++) {
    const a=phase+i*2.4
    const reach=.49+.055*(i%4)
    const tip=.09-.095*(i%4)
    const blade=(s,w,h)=>[x+.055+s*Math.cos(a)-w*Math.sin(a),y+height+h,
      z+s*Math.sin(a)+w*Math.cos(a)]
    const base=blade(0,0,-.02), ridge=blade(reach*.51,0,.16)
    const end=blade(reach,0,tip)
    for(const side of [-1,1]) {
      const edge=blade(reach*.55,side*.073,.105)
      batch.tint(side===1 ? 0x527139 : 0x3a572d)
      for(const [p,q,r] of [[base,edge,ridge],[ridge,edge,end]]) {
        batch.triangle(p,q,r)
        batch.triangle(r,q,p)
      }
    }
  }
}

export function basilicaForecourt(batch,ground) {
  const front=span(gate,fence[3])
  const opening=2.04
  const runs = [
    [span(fence[0],fence[1]),.40,0],
    [span(fence[1],gate),0,opening+.15],
    [front,opening+.15,0],
    [span(fence[3],fence[4]),0,.34]
  ]
  for(const [section,trimStart,trimEnd] of runs) {
    fenceRun(batch,ground,section,trimStart,section.length-trimEnd)
  }

  // Two jambs mark the observed open pose. Decorative hardware stays at
  // the sides of the passage. The geometry carries no access designation.
  for(const side of [-1,1]) {
    const s=side*(opening+.075)
    const {plan}=front
    const y=ground(...plan(s))
    prism(batch,plan,s-.075,s+.075,-.09,.09,(x,z)=>ground(x,z)-.04,()=>y+1.34,iron)
    prism(batch,plan,s-.052,s+.052,-.066,.066,()=>y+1.34,()=>y+1.38,0x404341)
  }
  approach(batch,ground,front)

  // Low ornamental crowns fit entirely inside the forecourt and outside
  // the entrance sightline. Stations and offsets are measured from the gate.
  for(const [s,d,h,phase] of [[-10.2,1.48,1.84,.2],[-5.6,1.53,1.61,1.1],[7.6,1.44,1.73,2.2]]) {
    palm(batch,ground,front.plan(s,d),h,phase)
  }
}
