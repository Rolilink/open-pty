import { between, distance, left, offset } from './mesh.js'
import { annex, bridges, curb, terminal } from './survey.js'
import { facadeZ, roofY } from './roof.js'

const frame = 0x263341, concrete = 0xb5b0a4
const glazing = [0x53728c,0x547991,0x445e75,0x4e7286,0x546f84]

// The lower, flat-roofed glazing at the T1 end begins under the bronze shell.
// Clip at the same station on both edges to keep a continuous joint.
const airEnd = terminal[107]
const landEnd = between(terminal[10], terminal[9],
  (airEnd[0]-terminal[10][0])/(terminal[9][0]-terminal[10][0]))
const link = [landEnd, ...terminal.slice(107), ...terminal.slice(0,10)]
const pier = [landEnd, ...terminal.slice(10,108)]

function curtain(g, path, flat) {
  const head = p => flat ? 12.5 : roofY(p)-0.27
  let bay = 0, interval = 9
  for (let i=1; i<path.length; i++) {
    const start = path[i-1], end = path[i]
    const normal = left(start,end)
    const length = distance(start,end)
    const divisions = Math.ceil(length/3.55)
    const street = normal[1] < -0.9 && start[0] > -110 && end[0] < 144
    for (let j=0; j<divisions; j++, bay++) {
      const a = between(start,end,j/divisions), b = between(start,end,(j+1)/divisions)
      const ha = head(a), hb = head(b)
      const door = street && (bay%9 === 0 || bay%9 === 1)
      // Service level, deep edge of upper slab, vision glass, clerestory.
      g.panel(street ? 0x354c58 : bay%5===1 ? 0x626865 : 0x394047, a,b,0,4.25)
      g.panel(0x414951, a,b,4.25,6.25,6.25,0x7c8588)
      const tint = glazing[bay%5]
      g.panel(door ? 0x243847 : 0x293e50, a,b,6.25,9.72,9.72,door ? 0x334951 : tint)
      g.panel(frame, a,b,9.72,9.88)
      g.panel(tint, a,b,9.88,ha,hb,0x263344)
      const joint = between(a,b,Math.min(0.22,0.15*divisions/length))
      g.panel(frame, offset(a,normal,0.07),offset(joint,normal,0.07),6.25,ha)
      if (door) {
        g.panel(0xe1d4ba, offset(a,normal,0.12),offset(b,normal,0.12),9.35,9.7)
      }
    }

    // Exposed round supports and flared capitals stand clear of the glass.
    // Skip a support when it falls on the nominal column grid.
    for (; interval < length; interval += 18) {
      const p = offset(between(start,end,interval/length),normal,street ? 3.1 : 1.5)
      if (flat || (normal[1] < 0 && p[0] > 180) ||
          bridges.some(([, , [gate]]) => distance(p,gate)<4)) continue
      const y = roofY(p)
      g.column(concrete,p,0.69,0,y-1.95)
      g.column(0x928f84,p,0.69,y-1.95,y-0.45,1.14)
      if (!street) g.column(0xd7a12b,p,0.71,0,1.18)
    }
    interval -= length
  }
}

export function envelope(g) {
  curtain(g,pier,false)
  // Skip the interior seam and close the narrow end on the shared T1 edge.
  curtain(g,[...link.slice(1),landEnd],true)
  g.cap(0xa5a39a,link,12.86)
  for (let i=1;i<link.length;i++) {
    g.panel(0x606769, link[i],link[(i+1)%link.length],12.5,12.86)
  }
  // Fill the crescent of glass above the connector's flat roof.
  for (let i=0; i<8; i++) {
    const a = between(airEnd,landEnd,i/8), b = between(airEnd,landEnd,(i+1)/8)
    g.panel(0x415460,a,b,12.86,roofY(a)-0.28,roofY(b)-0.28)
  }
}

// Short covered section only. Return to the viewer's nominal 4 m high
// service bridge at each end, with the boarding deck at the main doors.
export function departures(g) {
  const rows = []
  for (let i=1; i<curb.length; i++) {
    for (let j=0; j<3; j++) rows.push(between(curb[i-1],curb[i],j/3))
  }
  rows.push(curb.at(-1))
  const slab = rows.map(([x,z],i) => {
    const y = 4.06 + Math.min(1,i/2,(rows.length-1-i)/2)*2.26
    const edge = facadeZ(x)
    return [[x,y,z-5.6],[x,y,z+5.6],[x,y,edge+0.24]]
  })
  const band = (low,high,dy=0) => slab.map(([[x,y,z]]) => [[x,y+dy,z+low],[x,y+dy,z+high]])
  g.sheet(0x6b7072,band(0,11.2))
  g.sheet(0xdbcfc0,slab.map(r=>r.slice(1)))
  g.sheet(0xe3cd85,band(10.6,10.84,0.045))
  g.sheet(0xa8a398,slab.map(r=>r.map(([x,y,z])=>[x,y-0.72,z])),true)
  g.sheet(concrete,slab.map(([[x,y,z]])=>[[x,y-0.72,z],[x,y+0.77,z]]))
  g.sheet(0xe0dacc,band(0,0.35,0.77))
  g.sheet(concrete,slab.map(([[x,y,z]])=>[[x,y+0.77,z+0.35],[x,y,z+0.35]]))
  for (let i=1; i<slab.length; i++) {
    const [[x,y,z]] = slab[i-1], [[u,v,w]] = slab[i]
    const stripe = [0.25,0.61].map(t => [x+(u-x)*t,y+(v-y)*t+0.05,z+(w-z)*t+5.6])
    const [a,b] = stripe
    g.face(0xe4e0ce,a,[a[0],a[1],a[2]+0.18],[b[0],b[1],b[2]+0.18],b)
  }
  slab.forEach(([[x,y,z]],i) => {
    if (i%2===1) g.column(concrete,[x,z+5.6],0.8,0,y-0.6)
    if (i===0 || i===slab.length-1) {
      const a = [x,z], b = [x,slab[i][2][2]]
      g.panel(concrete,...(i===0?[a,b]:[b,a]),y-0.72,y)
    }
  })
}

export function sideBuilding(g) {
  // The two-level way shares its long inner edge with the terminal.
  for (let i=0; i<8; i++) {
    const a = annex[i], b = annex[i+1]
    g.panel(0x8f9290,a,b,0,4.3)
    g.panel(0xc6c6bd,a,b,4.3,5.2)
    g.panel(0x495a65,a,b,5.2,7.7)
    g.panel(0x989a96,a,b,7.7,8.65)
  }
  g.cap(0xb9b8ae,annex,8.65)
  for (let x=191; x<325; x+=9) {
    g.box(0x6d7373,x,31.3,4.7,0.43,0,3.5)
    g.box(0xe1ded1,x,31.3,0.28,0.52,5.2,7.7)
    g.box(0xb0aea3,x,39.8,0.19,16.2,8.65,8.82)
  }
  for (let x=198; x<328; x+=27) {
    g.box(0x696e6c,x,37,5.6,3.1,8.65,9.25,0xd7d5c8)
    for (const dx of [-1.31,1.31]) g.column(0x535958,[x+dx,37],0.9,9.25,9.34)
  }
}
