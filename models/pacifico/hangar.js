// The two intermediate vertices along way 30902972 delimit an 87 m span
// flanked by 8.9 m strips. Treat the strips as the two low office ranges.
const brick = 0xac4734, oxide = 0xbf5946, rust = 0x82392b
const ivory = 0xeee9dc, chalk = 0xf1f1ed, trim = 0xc6cac4
const frame = 0x858a86, smoked = 0x4d5b5e, shadow = 0x30383e
const eave = 12.25, clear = 11.35, side = 8.85
const sections = 24, slotHeight = 5.25, recess = 9

// Circular segment through the eaves and crown. Use the same sections on
// the gables, red bargeboards and roof so there is no daylight at the rim.
function vault(g, span, depth, roof) {
  const { face } = g
  const rise = span * 0.143
  const radius = (span * span / 4 + rise * rise) / (2 * rise)
  const crown = eave + rise
  const profile = x => crown - radius + Math.sqrt(radius * radius - x * x)
  const end = depth / 2 + 0.54
  for (let i = 0; i < sections; i++) {
    const l = span * (i / sections - 0.5), r = span * ((i+1) / sections - 0.5)
    const a = profile(l), b = profile(r)
    function sheet(z0, z1, h, color) {
      face(color, [l,a+h,z1],[r,b+h,z1],[r,b+h,z0],[l,a+h,z0])
    }
    sheet(-end,end,0,roof)
    // Raised transverse laps and longitudinal flashing along the ridge.
    for (let j = 1; j < 8; j++) {
      const z = depth * (j / 8 - 0.5)
      sheet(z-0.085,z+0.085,0.045,0xb2b5af)
    }
    for (const z of [-end, end-0.44]) sheet(z,z+0.44,0.075,brick)
  }
  g.block(trim,0,crown-0.11,0,0.68,0.27,depth+1.1)
  return profile
}

function doors(g, span, opening, gap) {
  const { block, panel, face } = g
  const edge = span / 2
  const w = edge / 6
  const back = -recess
  // Only the door reveal is modeled. Grade the slab into shadow and
  // silhouette the top girder against the dim clerestory behind it.
  if (opening) {
    panel(0x202633,0,0,back,span,clear)
    panel(0x3b4851,0,clear-2.5,back+0.1,span,1.82)
    for (let i=-5; i<=5; i++) {
      panel(0x272c32,i*w,clear-2.5,back+0.2,0.44,1.86)
      const x = i*w
      face(0x272c32,[x,clear-2.5,back+0.23],[x+0.6,clear-2.5,back+0.23],
        [x+w,clear-0.68,back+0.23],[x+w-0.6,clear-0.68,back+0.23])
    }
    const floor = (z0,z1,color) => face(color,
      [-edge,0.11,z1],[edge,0.11,z1],[edge,0.11,z0],[-edge,0.11,z0])
    floor(back,-4.9,0x42494d)
    floor(-4.9,-1.76,0x5a5e60)
    floor(-1.76,0.23,0x888983)
    for (const z of [-0.35,-0.88,-1.38]) block(frame,0,0.105,z,span,0.05,0.09)
  }
  for (const sign of [-1,1]) {
    const jamb = sign * edge
    const l = sign < 0 ? -edge : gap, r = sign < 0 ? -gap : edge
    face(shadow,[l,clear,back],[r,clear,back],[r,clear,0],[l,clear,0])
    const near = sign > 0 ? 0 : back, far = sign > 0 ? back : 0
    face(shadow,[jamb,0,far],[jamb,0,near],[jamb,clear,near],[jamb,clear,far])
    block(trim,jamb,0,-0.22,0.49,eave,0.68)
    // The outermost panel stays at the jamb. Its neighbours slide behind it.
    for (let i = 0; i < 6; i++) {
      const x = sign * (edge - w/2 - i*w*(1-opening*6/5))
      const z = -0.16 - i*0.24
      block(i%2 ? 0xc1c4c4 : 0xd4d7d5,x,0,z-0.09,w+0.09,clear,0.18)
      panel(frame,x,0.16,z+0.026,w-0.04,0.23)
      panel(i%2 ? 0x657473 : 0x778787,x,7.84,z+0.035,w-0.29,3.23)
      for (const dx of [-0.25,0,0.25]) panel(trim,x+dx*w,7.81,z+0.07,0.11,3.33)
      panel(trim,x,9.45,z+0.08,w-0.25,0.085)
      panel(frame,x+sign*(w/2-0.085),0.2,z+0.04,0.15,11.08)
    }
  }
}

function endWall(g, span, profile, opening, slot) {
  const { panel, block, face } = g
  const half = span/2
  const step = span/sections
  const gap = slot ? step/2 : 0
  doors(g,span,opening,gap)
  // Each arch has a slim red perimeter and a projecting track hood.
  // Leave a central notch above the rail on selected open doors.
  for (let i=0; i<sections; i++) {
    const l = i*step-half, r = (i+1)*step-half
    const a = profile(l), b = profile(r)
    const bottom = slot && Math.abs(l+r)<2*step ? clear+slotHeight : clear
    face(chalk,[l,bottom,0],[r,bottom,0],[r,b,0],[l,a,0])
    face(brick,[l,a-0.58,0.54],[r,b-0.58,0.54],[r,b+0.075,0.54],[l,a+0.075,0.54])
    face(rust,[l,a-0.58,0],[r,b-0.58,0],[r,b-0.58,0.54],[l,a-0.58,0.54])
  }
  if (slot) {
    panel(0x202633,0,clear,-recess,2*gap,slotHeight)
    block(shadow,0,clear+slotHeight-0.2,-recess/2,2*gap,0.2,recess+0.15)
    for (const s of [-1,1]) {
      panel(chalk,s*(step+gap)/2,clear,0,step-gap,slotHeight)
      block(frame,s*gap,clear,-recess/2,0.25,slotHeight,recess+0.2)
    }
  }
  for (const s of [-1,1]) {
    const x = s*(half+gap)/2
    block(rust,x,clear-0.06,0.3,half-gap,0.46,1.46)
    block(trim,x,clear+0.4,0.35,half-gap,0.18,1.62)
    const center = s*(half+side/2)
    // End returns of the office wings under the red shed roofs.
    const inside = s*half, outside = s*(half+side)
    const high = [inside,10.48,0], low = [outside,7.6,0]
    panel(ivory,center,0,0,side,7.6)
    const foot = [inside,7.6,0]
    if (s>0) face(ivory,foot,low,high)
    else face(ivory,low,foot,high)
    for (const y of [1.12,4.95]) {
      panel(smoked,center,y,0.04,3.24,1.88)
      panel(trim,center,y,0.08,0.12,1.88)
      panel(trim,center,y+1.11,0.09,3.24,0.09)
      block(brick,center,y+1.91,0.42,4.12,0.16,0.98)
    }
  }
}

// In this frame X runs the length of an office wing and +Z faces outward.
function offices(g, length) {
  const { panel, face, block, roof } = g
  const edge = length/2
  panel(ivory,0,0,0,length,7.6)
  panel(0xb5b1a2,0,0,0.04,length,0.56)
  panel(smoked,0,10.28,-side,length,eave-10.28)
  block(brick,0,eave-0.38,-side, length,0.39,0.45)
  const outside = 0.48, inside = -side
  function shed(x0,x1,offset,color) {
    face(color,[x0,7.71+offset,outside],[x1,7.71+offset,outside],
      [x1,10.56+offset,inside],[x0,10.56+offset,inside])
  }
  shed(-edge-0.37,edge+0.37,0,oxide)
  // Continuous soffit tying the low fascia into the stepped end returns.
  face(rust,[-edge-0.37,10.21,inside],[edge+0.37,10.21,inside],
    [edge+0.37,7.36,outside],[-edge-0.37,7.36,outside])
  block(rust,0,7.43,0.24,length+0.74,0.29,0.49)
  for (const s of [-1,1]) {
    const x = (edge+0.37)*s
    const a = [x,7.72,outside], b = [x,10.57,inside]
    const c = [x,10.21,inside], d = [x,7.36,outside]
    if (s>0) face(brick,d,c,b,a)
    else face(brick,a,b,c,d)
  }
  const pitch = length / 12
  for (let i=0; i<12; i++) {
    const x = (i-5.5)*pitch
    const start = x-pitch/2
    shed(start,start+0.14,0.045,brick)
    panel(trim,start+0.12,10.36,-side+0.055,0.22,1.58)
    if (i===2 || i===9) {
      // Paired projecting gables interrupt the long low eaves.
      block(chalk,x,0,0.25,5.15,8.02,1.32)
      block(rust,x,7.94,-1.42,5.76,0.17,5.33)
      roof(brick,x,8.11,-1.42,5.76,1.85,5.33,0,chalk)
      panel(smoked,x,0.2,0.95,2.21,2.85)
      panel(trim,x,0.24,1,0.11,2.78)
      panel(smoked,x,5,0.95,1.65,2)
      block(brick,x,3.1,1.25,3.5,0.18,1.3)
    } else {
      for (const y of [1.15,4.98]) {
        const w = pitch * 0.63
        panel(frame,x,y-0.095,0.04,w+0.19,1.86)
        panel(smoked,x,y,0.075,w,1.67)
        panel(trim,x,y+1.09,0.1,w,0.09)
        for (const t of [-1,1]) panel(trim,x+t*w/6,y,0.13,0.11,1.67)
      }
      if (i%2 === 0) block(trim,start,0,0.085,0.19,7.55,0.2)
    }
  }
}

export function hangar(g, width, depth, site) {
  const span = width - 2*side
  const profile = vault(g,span,depth,site.roof)
  for (const s of [-1,1]) {
    g.turn(0,s*depth/2,s>0 ? 0 : 180, () => {
      endWall(g,span,profile,s>0 ? site.opening : 0,s>0 && site.slot)
    })
    g.turn(s*width/2,0,s*90, () => offices(g,depth))
  }
}
