import { between, distance, left, lift, mix, offset } from './mesh.js'
import { bridges } from './survey.js'

const steel = 0x505a60, rubber = 0x242b33, glass = 0x293e4d
const deck = 6.25

// The fixed section is on the terminal slab. Only the outer telescoping
// tunnel drops towards the aircraft. All heights refer to the floor.
function tunnel(g, a, b, w, y, end, sliding = false) {
  const n = left(a,b)
  const quad = h => [lift(offset(a,n,w/2),y+h),lift(offset(b,n,w/2),end+h),
    lift(offset(b,n,-w/2),end+h),lift(offset(a,n,-w/2),y+h)]
  const base = quad(-0.42), top = quad(2.95)
  g.face(steel, ...base.slice().reverse())
  g.face(sliding ? 0x8f989b : 0x737e85, ...top)
  g.face(steel, base[3],base[0],top[0],top[3])
  g.face(steel, base[1],base[2],top[2],top[1])
  const sill = quad(0.65), head = quad(2.46)
  for (const i of [0,2]) {
    g.face(steel, base[i],base[i+1],sill[i+1],sill[i])
    g.face(glass, sill[i],sill[i+1],head[i+1],head[i])
    g.face(rubber, head[i],head[i+1],top[i+1],top[i])
  }

  // External framing. Alternate diagonals on the fixed glazed galleries.
  const length = distance(a,b)
  const bays = Math.round(length/3.8)
  for (const side of [-1,1]) {
    const post = (t,h) => lift(offset(between(a,b,t),n,side*(w/2+0.05)),mix(y,end,t)+h)
    const half = side*0.09/length
    for (let j=1; j<bays; j++) {
      const t = j/bays
      const u = sliding ? t : t + (j%2 ? 0.48 : -0.48)/bays
      g.face(0x172632,post(t-half,0.63),post(t+half,0.63),post(u+half,2.5),post(u-half,2.5))
    }
  }
}

function rotunda(g, p, y) {
  g.column(steel,p,0.72,0,y)
  g.column(0x394650,p,2.06,y-0.59,y+3.15)
}

// Small airside yellow gate boards, including the discontinuous numbering.
// Seven strokes per digit at most. A tiny gap separates adjacent strokes.
const digits = ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
const strokes = [
  [0,2,1,2],[1,1,1,2],[1,0,1,1],[0,0,1,0],[0,0,0,1],[0,1,0,2],[0,1,1,1],
]
function board(g,gate,a,b) {
  const axis = left(a,b)
  const p = between(b,a,0.025)
  const point = (u,v,depth=0) => {
    const [x,z] = offset(offset(p,axis,-u),[axis[1],-axis[0]],depth)
    return [x,deck+3.12+v,z]
  }
  g.face(0xf5ce42,point(-1.26,0),point(1.26,0),point(1.26,1.5),point(-1.26,1.5))
  g.face(steel,point(1.26,0),point(-1.26,0),point(-1.26,1.5),point(1.26,1.5))
  Array.from(String(gate),Number).forEach((digit,i)=>{
    for (const letter of digits[digit]) {
      const [x,y,u,v] = strokes[letter.charCodeAt(0)-97]
      const l = (i-1)*0.74-0.25 + x*0.5, r = (i-1)*0.74-0.25 + u*0.5
      const h = y*0.5+0.25, t = v*0.5+0.25
      const w = x===u ? 0.067 : -0.073, d = y===v ? 0.067 : -0.073
      const ink = (x,y) => point(x,y,0.04)
      g.face(0x202832,ink(l-w,h-d),ink(r+w,h-d),ink(r+w,t+d),ink(l-w,t+d))
    }
  })
}

export function jetways(g) {
  // Pairs on the SW pier leave through the same broad gallery, then fork.
  const pairs = new Set([217,219,221,224])
  for (let i=0; i<bridges.length; i++) {
    const [gate,,path] = bridges[i]
    const [a,b] = path
    if (pairs.has(gate)) {
      const [c,d] = bridges[i+1][2]
      const p = between(a,c,0.5), q = between(b,d,0.5)
      tunnel(g,between(p,q,-0.06),q,5.4,deck,deck)
    } else if (!pairs.has(gate-1)) {
      tunnel(g,between(a,b,-0.06),b,3.8,deck,deck)
    }
    rotunda(g,b,deck)
    board(g,gate,a,b)
    // Skip the 1.2 m jog inside 217's drum. Simplify a short return at
    // 223 to the main aisle so the telescoping tunnel doesn't double back.
    const points = gate===217 ? [b,...path.slice(3)] :
      gate===223 ? [b,...path.slice(4)] : path.slice(1)
    for (let j=1; j<points.length-2; j++) {
      tunnel(g,points[j-1],points[j],3.18,deck,deck)
      rotunda(g,points[j],deck)
    }
    const pivot = points.at(-3), cab = points.at(-2), end = points.at(-1)
    const joint = between(pivot,cab,0.5)
    const floor = 3.65
    tunnel(g,pivot,joint,3.38,deck,(deck+floor)/2,true)
    tunnel(g,joint,cab,3.05,(deck+floor)/2,floor,true)
    g.column(steel,cab,1.95,floor-0.5,floor+3.21)
    tunnel(g,cab,end,2.74,floor,floor)
    // Folding weather seal at the aircraft end.
    const axis = left(cab,end)
    const collar = between(cab,end,1-0.85/distance(cab,end))
    const lip = between(cab,end,1+0.16/distance(cab,end))
    g.solid(rubber, [offset(collar,axis,1.5),offset(lip,axis,1.5),
      offset(lip,axis,-1.5),offset(collar,axis,-1.5)],floor-0.5,floor+3.02)
    const bogie = between(pivot,cab,0.83)
    for (const side of [-1,1]) {
      const p = offset(bogie,left(pivot,cab),1.05*side)
      g.column(steel,p,0.24,0.51,floor+0.2,0.24,5)
      g.box(rubber,p[0],p[1],0.82,1.12,0,0.94)
    }
  }
}
