import { fittings } from './fittings.js'
import { control } from './control.js'
import { ramp } from './details.js'

const foot = .3048
const half = 55*foot, divider = 16.76, axis = -13.12
// Renderer relief is 2.20 m lower here than at the visitor center anchor.
const upper = 13.6, lower = 5.2
// Gate hinge lines from paired OSM ways in the lock frame. All the miters
// point lakeward. The hinges sit a little way inside the wall recesses.
const gates = [-337,-308.7,-1.35,24.5,352,428.5]
const span = half+.84, rise = Math.sqrt((64*foot)**2-span**2)
const depth = 7*foot*(64*foot)/span
const yellow = 0xefbb34, steel = 0x889299, dark = 0x353e41
const pavement = 0xb3ac99, concrete = 0x938c7d

// The water meets the gate center planes inside the leaves. Each half of
// the pool is a trapezoid, avoiding exposed rectangular corners at the miters.
function pool({face}, x, z0, z1, level, tint) {
  for (const s of [-1,1]) {
    const left = Math.min(x,x+s*half), right = Math.max(x,x+s*half)
    const a = s<0 ? 0 : rise, b = s<0 ? rise : 0
    face(tint,[left,level,z1-a],[right,level,z1-b],[right,level,z0-b],[left,level,z0-a])
  }
}

// Slightly darker still water along the concrete and short broken reflections.
// Keep the highlights well inside each miter and off the wall faces.
function reflections({face}, x, z0, z1, y) {
  const length = z1-z0
  for (const side of [-1,1]) {
    const a = x+side*(half-.7), b = x+side*(half-.02)
    const l = Math.min(a,b), r = Math.max(a,b)
    face(0x365f5e,[l,y,z1-1],[r,y,z1-1],[r,y,z0+1],[l,y,z0+1])
  }
  for(let j=0;j<length/5;j++) {
    const u = x+13.3*Math.sin(37*j+z0), v = z0+2+j*(length-14)*5/length
    const w = 1.02+.86*Math.cos(8*j+z1)
    face(j%3===0 ? 0x578d8c : 0x659294,
      [u-w,y,v],[u+.22*w,y,v+.15],[u+w,y,v-.27],[u-.25*w,y,v-.24])
  }
}

function miter(g, x, z, h, exposed) {
  const {face,column} = g
  for (const s of [-1,1]) {
    // Parameter t runs from the meeting post to the buried hinge.
    const point = (t,y,d) => [x+s*span*t,y,z-rise+rise*t+d]
    function strip(color,d,y0,y1,t0=0,t1=1) {
      const p = [point(t0,y0,d),point(t1,y0,d),point(t1,y1,d),point(t0,y1,d)]
      face(color,...(s*d>0?p:p.reverse()))
    }
    function cap(color,y,width) {
      const p = [point(0,y,width),point(1,y,width),point(1,y,-width),point(0,y,-width)]
      face(color,...(s>0?p:p.reverse()))
    }
    const edge = depth/2
    cap(steel,h,edge)
    for (const side of [-1,1]) {
      const d = side*edge
      strip(side===1 ? 0x534b42 : 0x4c4945,d,0,h)
      for (let y=h-.32; y>exposed; y-=1.42) {
        strip(0x302f2b,d+side*.04,y-.1,y)
        strip(0x776c58,d+side*.045,y,y+.05)
      }
      strip(0x262b2c,d+side*.06,.1,h,0,.026)
      strip(0x302f2b,d+side*.06,.1,h,.917,.958)
      strip(yellow,d+side*.07,h-.16,h-.04,.08,.24)
    }
    cap(0xc6bbaa,h+.035,.64)
    // Show the near safety rail from either direction.
    for (const y of [h+.52,h+.99]) {
      strip(steel,.76,y,y+.084)
      strip(steel,-.76,y,y+.084)
    }
    for (const t of [.02,.32,.64,.94]) {
      for (const d of [-.76,.76]) strip(steel,d,h,h+1.06,t,t+.006)
    }
    column(0x303a3a,x+s*(half+.31),h-.24,z,.72,.46,.72,6)
    column(yellow,x+s*(half+.31),h+.22,z,.36,.17,.36,6)
  }
}

function lane(g,x,east) {
  const water = east ? [11.05,11.05,5.52,1.74,.63] : [11.05,8.06,4.63,3.43,.63]
  const colors = [0x437d80,east ? 0x548d8d : 0x416f73,0x436f70,east ? 0x416c69 : 0x54827b,0x457e84]
  gates.forEach((z,i)=>{
    if (i>0) {
      pool(g,x,gates[i-1],z,water[i-1],colors[i-1])
      reflections(g,x,gates[i-1],z,water[i-1]+.035)
    }
    miter(g,x,z,i<4 ? upper+.11 : lower+.11, Math.min(water[i-1]??.2,water[i]??.2))
  })
}

// Three continuous decks, each with a grade break just seaward of the
// control house. Rack rail and coping surfaces use exactly the same slope.
const stations = [[-352,upper],[50,upper],[99,lower],[436,lower]]
function stripAlong(g,color,x,width,offset,thickness) {
  for(let i=1;i<stations.length;i++) {
    const [z0,h0] = stations[i-1], [z1,h1] = stations[i]
    ramp(g,color,x,width,z0,z1,h0+offset,h1+offset,thickness,i===1,i===stations.length-1)
  }
}

function towpath(g,x,s,outside) {
  const {face} = g
  const track = (dx,w,c,y,d) => {
    const l = x+s*dx-w/2, r = l+w
    for (let i=1;i<stations.length;i++) {
      const [a,h] = stations[i-1], [b,k] = stations[i]
      face(c,[l,k+y,b],[r,k+y,b],[r,h+y,a],[l,h+y,a])
      if (d>.05) {
        face(c,[l,h+y-d,a],[l,k+y-d,b],[l,k+y,b],[l,h+y,a])
        face(c,[r,k+y-d,b],[r,h+y-d,a],[r,h+y,a],[r,k+y,b])
      }
    }
  }
  track(.27,.54,0xd9cdb5,.12,.12)
  track(.64,.16,yellow,.055,.055)
  const tracks = s>0 ? [2.05,7.5] : [4.82,9.96]
  for (const offset of (outside ? tracks : [1.74])) {
    track(offset,2.06,0x746f65,.036,.036)
    for(const dx of [-.762,.762]) track(offset+dx,.14,dark,.163,.13)
    track(offset,.29,0x48433f,.151,.12)
  }
  for (const [start,end] of [[-352,50],[99,436]]) {
    const h = start===99 ? lower : upper
    for(let z=start+9;z<end;z+=23) {
      const a=x-s*.026
      const p = [[a,.24,z-.14],[a,h,z-.14],[a,h,z+.14],[a,.24,z+.14]]
      face(0x504c42,...(s<0?p:p.reverse()))
      // Cast joints, darker streaks below the coping and painted edge marks.
      const width = .38+.17*Math.cos(z)
      const toe = h-2.6-1.45*Math.sin(z)
      const stain = [[a,toe,z+.17],[a,h-.18,z+.17],[a,h-.18,z+1.17],[a,toe-.35,z+width+.17]]
      face(0x7e786a,...(s<0?stain:stain.reverse()))
      const u = x+s*.24, y = h+.145
      face(yellow,[u-.23,y,z+.92],[u+.23,y,z+.92],[u+.23,y,z-.92],[u-.23,y,z-.92])
    }
  }
}

function deck(g,x,w) {
  stripAlong(g,concrete,x,w,0)
  stripAlong(g,pavement,x,w-.05,.025,.12)
  stripAlong(g,0x756f64,x,w+.02,-3.13,1.05)
  stripAlong(g,0x5c584e,x,w+.03,-4.18,.94)
}

export function chambers(g) {
  const left = axis-divider/2, right = axis+divider/2
  const west = left-2*half, east = right+2*half
  deck(g,axis,divider)
  deck(g,west-5.85,11.7)
  deck(g,east+5.85,11.7)
  towpath(g,west,-1,true)
  towpath(g,left,1,false)
  towpath(g,right,-1,false)
  towpath(g,east,1,true)
  lane(g,left-half,false)
  lane(g,right+half,true)
  // Gap between the service track and visitor center, clear of other buildings.
  g.block(0xb59d83,46,0,17.9,11.1,upper-.02,41)
  g.block(0xd2bd9c,46,upper-.02,17.9,11.08,.05,40.95)
  g.block(yellow,44,upper+.03,17.9,.16,.04,40.8)
  // Low paired mooring bitts clear of the rack tracks.
  for (const x of [east+4.57,west-2.22]) {
    for (const z of [-284,-181,-79,7,43,146,242,331,393]) {
      const y = z<50 ? upper : lower
      g.column(0x393d3b,x,y,z,.4,.54,.32,6)
      g.column(yellow,x,y+.54,z,.46,.14,.46,6)
    }
  }
  fittings(g,axis,east,west,upper,lower)
  g.turn(axis,30.58,0,()=>control(g,upper+.03))
}
