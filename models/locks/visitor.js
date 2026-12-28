import { arcade, ramp, sign } from './details.js'

const travertine = 0xdecbb0, sand = 0xc5af92, porcelain = 0xfff9eb
const glass = 0x334965, mullion = 0x293947, steel = 0x9ba9af
const plaza = 11.4

// Projecting half-barrel surround, narrower inset glass and a central pier.
function windowArch(g, x, y, z, radius, height, depth, tiers) {
  const { block, arch, panel, face } = g
  const spring = y+height-radius, r = radius*.78
  arch(porcelain,x,y,z,radius*2,height)
  arch(glass,x,y,z+.05,2*r,spring-y+r)
  for (const side of [-1,1]) {
    block(porcelain,x+side*(radius-.12),y,z+depth/2,.24,spring-y,depth)
    for (const f of [.33,.66]) {
      panel(mullion,x+side*r*f,y,z+.1,.09,spring-y+r*Math.sqrt(1-f*f)-.08)
    }
  }
  const end = (i,r,d) => [x+r*Math.cos(i*Math.PI/16),spring+r*Math.sin(i*Math.PI/16),z+d]
  for (let i=0;i<16;i++) {
    const a = end(i,radius,depth), b = end(i+1,radius,depth)
    const c = end(i+1,radius-.24,depth), d = end(i,radius-.24,depth)
    face(porcelain,a,b,c,d)
    face(porcelain,b,a,end(i,radius,0),end(i+1,radius,0))
    face(sand,d,c,end(i+1,radius-.24,0),end(i,radius-.24,0))
  }
  const pitch = (spring-y)/tiers
  for (let i=1;i<=tiers;i++) {
    block(sand,x,y+pitch*i-.19,z+.16,r*2,.38,.16)
    panel(mullion,x,y+pitch*(i-.5),z+.11,2*r,.09)
  }
  block(porcelain,x,y,z+.26,radius*.13,spring-y+r,.34)
}

function entrance(g) {
  const { block, panel, turn } = g
  windowArch(g,-1.1,plaza+.05,.23,5.65,19.65,1.24,3)
  // Shallow stone joints on the two large blind panels.
  for (const [x,w] of [[-11.55,9.15],[12.72,15.82]]) {
    for (let j=1;j<=7;j++) panel(0xcdbb9f,x,plaza+j*2.62,.226,w,.042)
    for (let j=2.62;j<w;j+=2.62) panel(0xcdbb9f,x-w/2+j,plaza,.228,.035,20.95)
  }
  sign(g,'MIRAFLORES',0x94836f,12.42,24.5,.27,1.34)
  sign(g,'2000',0x94836f,18,23.43,.25,.64)
  block(mullion,-1.1,15.58,5.3,12.6,.4,10)
  block(steel,-1.1,15.98,5.3,12.66,.12,10.06)
  block(travertine,-1.1,14.92,9.7,12.8,.6,.65)
  for (const x of [-7.3,-1.1,5.1]) block(travertine,x,plaza,9.7,.4,3.52,.5)
  for (const x of [-4.8,-2.7,.5,2.6]) block(steel,x,plaza,.61,.095,3.85,.12)
  // Portal and the long approach follow the two mapped stair centerlines.
  const low = .56, dz = 14, rise = (plaza-low)/3
  for (let i=0;i<3;i++) {
    const z = 11+i*dz, y = plaza-i*rise, n = 21
    block(sand,-3.6,0,z+.9,9.8,y,1.8)
    for (let j=0;j<n;j++) {
      const h = y-rise*(j+1)/n, d = (dz-1.8)/n
      block(j===n-1 ? 0xc1943a : 0xafa99e,-3.6,0,z+1.8+(j+.5)*d,9.8,h,d)
    }
    for (const x of [-8.35,-5.25,-2,1.15]) {
      block(steel,x,y, z+.9,.09,1,.09)
      block(steel,x,y-rise,z+dz-.4,.09,1.13,.09)
      block(steel,x,y+.96,z+.9,.105,.1,1.8)
      ramp(g,steel,x,.11,z+1.8,z+dz,y+1.06,y-rise+1.06,.1)
    }
    // Two glazed escalator covers with short flat landings.
    ramp(g,travertine,6.1,9.6,z,z+dz,y+3.55,y-rise+3.55,0,i===0,i===2)
    for (const x of [3.84,8.36]) {
      for (let j=0;j<3;j++) ramp(g,0x748998,x,4.15,z+dz*j/3+.23,z+dz*(j+1)/3-.23,
        y+3.66-rise*j/3,y+3.78-rise*(j+1)/3,.14)
    }
  }
  block(sand,-1,0,5.63,17,plaza,10.74)
  block(0xbeb9af,1,0,54,20,low,2)
  block(travertine,1,4.11,53.9,20,.84,2)
  for (const x of [3.8,8.4]) {
    g.arch(mullion,x,low,53.05,4,3.55)
    block(steel,x,low,53.09,3.1,.22,.22)
    for (const dx of [-1.52,1.52]) block(steel,x+dx,low,53.12,.13,1.13,.16)
  }
  for (const x of [-8.65,-3.6]) block(travertine,x,low,53.9,.44,3.55,2)
  for (const x of [3.8,8.4]) arcade(g,travertine,x,low,53.9,2,2.11,2)
  sign(g,'CENTRO DE VISITANTES',porcelain,-3.6,4.22,54.95,.5)
  // Retaining wall and the planted bank on the north side.
  block(0x82a062,15.8,0,5.6,9.8,plaza-.1,10.8)
  ramp(g,0x739651,15.8,9.8,11,54,plaza-.1,.47,0,false)
  ramp(g,porcelain,11.12,.32,11,54,plaza+.1,.67,.3)
  // Feather the bank to grade, leaving the neighboring cinema clear.
  g.face(0x759550,[20.7,plaza-.1,11],[20.7,.47,54],[31,.1,11])
  g.face(0x6b894e,[20.7,plaza-.1,11],[31,.1,11],[20.7,.1,2])
  // Linear garden edge and lights at the head of the stairs.
  ramp(g,0x587840,11.88,1.04,11,53,plaza+.43,1.21,.68)
  for (const x of [-12.25,15.3]) {
    block(mullion,x,plaza-.1,4.4,.13,6.72,.13)
    block(mullion,x,plaza+6.61,4.4,2.4,.42,.46)
    for (let i=-1;i<=1;i++) panel(porcelain,x+.78*i,plaza+6.67,4.65,.63,.26)
  }
}

// The side walkway and stair canopies are exposed on the Pacific end.
function sideWalk(g) {
  const { block, column, face } = g
  block(0xb9a589,-22.44,0,-15.58,4.8,plaza-.23,40.5)
  block(0xc7906e,-22.44,plaza-.23,-15.58,4.8,.23,40.5)
  block(travertine,-24.68,plaza,-15.6,.31,.33,40.4)
  for (let i=0;i<=12;i++) block(steel,-24.68,plaza+.33,-35.5+i*3.32,.1,.85,.1)
  for (const h of [.63,1.18]) block(steel,-24.68,plaza+h,-15.6,.105,.1,40.4)
  for (const z of [-14,-11,-8,-5,-2,1]) {
    column(porcelain,-21.1,plaza,z,.3,.66,.49)
    column(0x6b8c44,-21.1,plaza+.66,z,.26,.82,.63)
    column(0x729650,-21.1,plaza+1.48,z,.63,.45,0)
  }
  // Batter the exposed end of the terrace toward the service road.
  const a = [-24.84,plaza-1.18,4.6], b = [-24.84,plaza-1.18,-35.75]
  const c = [-31.45,.14,-28.8], d = [-31.45,.14,4.6]
  face(0x71894d,a,b,c,d)
  face(0x5d7b49,a,d,[-24.84,.14,4.6])
  face(0x668451,b,[-24.84,.14,-35.75],c)
  // Curved fabric hood above the upper exterior landing.
  const point = (i,x) => [x,18.46+1.15*Math.sin(i*Math.PI/10),-19.55+2.26*Math.cos(i*Math.PI/10)]
  for (let i=0;i<10;i++) {
    const p=point(i,-20.42), q=point(i+1,-20.42)
    face(porcelain,p,point(i,-16.15),point(i+1,-16.15),q)
    face(porcelain,[-20.42,18.46,-19.55],p,q)
  }
  for (const z of [-21.72,-17.38]) block(steel,-20.21,16.04,z,.09,2.7,.09)
}

function serviceSide(g) {
  const { block, panel, turn } = g
  turn(20.7,-6,90,()=>{
    for (let i=0;i<4;i++) {
      const y = 12.2+i*4.9
      panel(glass,0,y,.06,2.35,4.2)
      panel(mullion,9.9,y,.06,11.25,4.2)
      block(steel,9.9,y-.22,.97,12.3,.22,2.06)
      for (let j=0;j<7;j++) block(0x778184,9.9,y+.24+j*.53,1.86,12,.2,.27)
    }
    for (const x of [3.96,7.93,11.9,15.87]) block(steel,x,plaza,1.95,.16,20,.16)
    block(steel,9.9,31.4,1,12.6,.32,2.35)
  })
}

function terraces(g) {
  const { block, column, turn } = g
  // Looking across the east lane. The roof projects past the round columns.
  for (let i=0;i<4;i++) {
    const y = plaza+4.65*i
    block(travertine,.35,y,-29.3,40.8,.77,13.4)
    block(0xa38b71,.35,y+.77,-29.38,40.7,.12,13.1)
    for (const h of [1.33,1.97]) {
      block(steel,.35,y+h,-35.8,40.6,.086,.09)
      for (const x of [-19.92,20.62]) block(steel,x,y+h,-29.6,.09,.09,12.4)
    }
    for (let j=0;j<=12;j++) block(steel,-19.9+j*3.37,y+.89,-35.8,.09,1.09,.09)
    for (let j=0;j<12;j++) {
      const x = -17.74+j*3.29
      block(j%3 === 0 ? 0x39556b : 0x283c4c,x,y+.9,-22.75,3.15,3.75,.18)
    }
  }
  for (let i=0;i<=6;i++) {
    const x = -19.15+i*6.5
    column(steel,x,plaza,-31.8,.58,18.63)
    block(sand,x,plaza,-23,.56,18.6,.52)
  }
  block(travertine,.35,30,-28.8,41,2,14.8)
  block(steel,.35,31.85,-36.26,41.1,.18,.18)
  block(0xb2aaa0,.35,32,-28.38,40.2,.06,13.06)
  for (let j=0;j<6;j++) {
    const x = -15.9+j*6.5
    block(porcelain,x,32.06,-27,3.4,.24,2.7)
    block(0x7292a0,x,32.3,-27,3.07,.09,2.38)
    block(porcelain,x,32.39,-27,.09,.06,2.4)
  }
  // South-facing side light, stair landing and switchback.
  turn(-20.1,-8,-90,()=>windowArch(g,0,13.45,.04,3.62,15.5,.37,4))
  block(travertine,-18.1,15.57,-19.7,4.2,.48,6)
  ramp(g,porcelain,-19,2.1,-26.6,-21.8,13.5,16.05,.35)
  ramp(g,porcelain,-21.1,2.1,-26.6,-21.8,13.5,11.75,.35)
  block(travertine,-20.08,13.15,-27,4.4,.35,1.1)
  ramp(g,sand,-22.17,.17,-26.6,-21.8,14.5,12.75,1.23)
  for (const z of [-22,-27]) block(steel,-22.1,plaza,z,.15,z===-22 ? 7.06 : 5.15,.15)
  ramp(g,steel,-22.18,.1,-26.6,-21.8,14.65,12.9,.1)
  ramp(g,porcelain,-20.16,4.57,-27.6,-21.75,16.26,18.55,.18)
}

export function visitor(g) {
  const { block, turn } = g
  // The main facade is rotated 1.1 degrees relative to the lock walls.
  turn(86.9,19.1,90,()=>{
    block(0xbda98b,.35,0,-18,40.8,plaza,36.4)
    block(travertine,2.25,plaza,-11.24,36.9,20.95,22.88)
    block(glass,-17.05,plaza,-8.4,1.8,20,16.65)
    block(travertine,-19,0,-5.65,2.2,32.18,22.3)
    block(travertine,-17.05,0,2.78,1.7,plaza,5.4)
    block(travertine,-12.85,0,2.78,6.7,plaza,5.4)
    block(0xb9b2a6,2.25,32.35,-11.24,35.85,.08,21.85)
    for (let i=0;i<3;i++) {
      block(sand,-17.05,15.7+i*5.1,-.15,1.8,.56,.6)
      block(steel,12,32.43,-5.3-i*3.6,5.4,.85,2.8)
      block(mullion,12,33.28,-5.3-i*3.6,4.9,.12,2.3)
    }
    entrance(g)
    terraces(g)
    sideWalk(g)
    serviceSide(g)
  })
}
