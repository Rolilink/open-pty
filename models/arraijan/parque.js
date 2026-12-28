import { edge, grille, shell, strip, veneer } from './details.js'

const chalk = 0xf6f3ea, stucco = 0xe9e3d8, buff = 0xc69d7c, iron = 0x272637
const stone = [0xc88f67,0xa87555,0xc4906c,0xd7a783,0xac7956,0xdcb28f]
const nave = [[-10.879,0],[10.879,0],[6.27,-29.817],[-10.418,-29.16]]

// Follow both converging walls. Each half of the shallow roof narrows
// independently, with a ridge that moves west toward the sanctuary.
function naveRoof(g) {
  const end = (u, rear) => {
    const t = (u+1)/2
    const a = nave[rear ? 3 : 0], b = nave[rear ? 2 : 1]
    return [a[0]+(b[0]-a[0])*t, 9.62-1.61*Math.abs(u), a[1]+(b[1]-a[1])*t]
  }
  for (const rear of [false,true]) {
    const a = end(-1,rear), b = end(1,rear), c = end(0,rear)
    g.face(stucco, ...(rear ? [b,a,c] : [a,b,c]))
  }
  for (let i=0; i<36; i++) {
    const a = i/18-1, b = (i+1)/18-1
    const color = [0x9dacae,0xa5b3b5,0x9aa8ab][i%3]
    // The opposing edges aren't parallel, so each sheet twists slightly.
    const l = end(a,false), r = end(b,false), u = end(a,true), v = end(b,true)
    g.face(color,l,r,v)
    g.face(color,l,v,u)
  }
  for (const side of [-1,1]) {
    const a = end(side,false), b = end(side,true)
    g.turn((a[0]+b[0])/2,(a[2]+b[2])/2,Math.atan2(a[0]-b[0],a[2]-b[2])*180/Math.PI, () => {
      g.block(chalk,0,7.87,0,.33,.29,Math.hypot(a[0]-b[0],a[2]-b[2])+.22)
    })
  }
  const [x,,z] = end(0,true)
  g.turn(x/2,z/2,Math.atan2(-x,-z)*180/Math.PI, () => {
    g.block(0xd4d9d6,0,9.56,0,.41,.19,Math.hypot(x,z))
  })
}

function rose(g,x) {
  const y = 2.04
  g.panel(chalk,x,1.06,.048,1.66,1.96)
  grille(g,x,1.17,.08,1.43,1.74,4,4,iron,0x525260)
  for (let i=0; i<4; i++) {
    const a = Math.PI*(i+.5)/4, u = Math.cos(a)*.7, v = Math.sin(a)*.865
    strip(g,iron,x-u,y-v,x+u,y+v,.137,.051)
  }
  g.disc(iron,x,y,.16,.286)
  g.disc(0x715745,x,y,.175,.12,8)
  g.block(chalk,x,1.035,.105,1.7,.105,.23)
}

// White ribs stand proud of the wall and dark clerestory. Upper glazing
// and the front parapet share the stepped rake visible from the square.
function facade(g) {
  g.panel(buff,0,0,.035,21.75,1.01)
  for (const side of [-1,1]) {
    for (const x of [3.03,5.24,7.4]) rose(g,x*side)
    for (const [lo,hi] of [[1.78,6.16],[6.16,10.87]]) {
      const l = side<0 ? -hi : lo, r = side<0 ? -lo : hi
      const h = x => 8.28-.145*Math.abs(x)
      g.face(0x211f31,[l,3.89,.05],[r,3.89,.05],[r,h(r),.05],[l,h(l),.05])
      for (let j=1; j<5; j++) {
        const x = l+(r-l)*j/5
        g.panel(iron,x,5.46,.09,.06,h(x)-5.46)
      }
      strip(g,iron,l,h(l)-.74,r,h(r)-.74,.11,.071)
      g.panel(0x996b50,(l+r)/2,3.9,.12,r-l,1.63)
      veneer(g,stone,(l+r)/2,3.93,.15,r-l-.14,1.56,6,7)
      // Raised outer header, with a narrow upward step on the inner pair.
      const rise = lo<2 ? 1.62 : 1.24
      const a = [l,h(l),.33], b = [r,h(r),.33]
      const c = [r,h(r)+rise,.33], d = [l,h(l)+rise,.33]
      const back = p => [p[0],p[1],-.09]
      g.face(chalk,a,b,c,d)
      g.face(stucco,d,c,back(c),back(d))
      g.face(stucco,b,a,back(a),back(b))
      g.face(stucco,c,b,back(b),back(c))
      g.face(stucco,a,d,back(d),back(a))
      g.face(stucco,back(d),back(c),back(b),back(a))
    }
    g.block(chalk,side*6.16,0,.14,.38,8.91,.43)
    g.block(chalk,side*10.67,0,.15,.43,7.98,.46)
    g.block(chalk,side*1.69,0,.23,.46,11.08,.57)
    g.block(buff,side*6.15,0,.68,8.37,.62,1.08)
    g.block(0x675037,side*6.15,.62,.68,8.07,.04,.81)
    for (let i=0; i<8; i++) {
      const x = side*(2.72+i*.98), y = .38+.18*Math.sin(i*4+side)
      g.column(0x546038,x,.64,.68,.24,y,.36,5)
      g.column(i%2 ? 0x7d863e:0x718049,x,.64+y,.68,.36,.21,.08,5)
      if (i%3) g.column(i%2 ? 0xe8c078 : 0xfcf3d7,x,.84+y,.68,.074,.1,.032,5)
    }
  }
  g.block(chalk,0,3.5,.22,21.91,.45,.53)
  // Portal, paired timber leaves and the shallow porch under the cross.
  g.panel(0x4f372e,0,.04,.06,3,3.46)
  for (const s of [-1,1]) {
    g.panel(0x865138,s*.69,.09,.09,1.31,2.98)
    for (const y of [.31,1.78]) g.panel(0x693e2a,s*.69,y,.135,.98,1.13)
    g.block(0xd5b676,s*.16,1.09,.18,.055,.54,.09)
  }
  g.block(0xb4a394,0,0,.75,3.46,.086,1.55)
  g.block(chalk,0,3.6,.56,3.94,.36,1.28)
  g.block(chalk,0,3.96,.28,3.68,7.24,.41)
  g.panel(0x946448,0,4.01,.505,3.22,6.87)
  veneer(g,stone,0,4.03,.53,3.18,6.83,26,6)
  for (const s of [-1,1]) g.block(chalk,s*1.76,3.92,.45,.32,7.28,.44)
  g.block(chalk,0,10.86,.46,3.86,.36,.48)
  g.block(chalk,0,5.45,.71,.32,4.82,.36)
  for (const s of [-1,1]) g.block(chalk,s*.604,8.64,.71,.89,.33,.36)
  g.block(chalk,0,11.22,.27,.16,1.48,.185)
  g.block(chalk,0,12.06,.27,1.02,.14,.19)
}

export function church(g) {
  shell(g,nave,0,8.01,stucco,null)
  naveRoof(g)
  facade(g)
  for (const i of [1,2,3]) edge(g,nave,i, width => {
    const count = i===2 ? 4 : 7, bay = width/count
    g.panel(buff,0,0,.03,width,1)
    g.block(chalk,0,3.51,.085,width,.37,.29)
    for (let j=0; j<count; j++) {
      const x = (j+.5)*bay-width/2
      // Perforated upper wall and low ventilation slots.
      grille(g,x,4.12,.06,bay-.54,2.97,10,8,0xd2c8b7,0x988873)
      const plinth = i===3 ? 1 : 0
      g.block(chalk,x-bay/2+.11,plinth,.09,.25,7.93-plinth,.32)
      if (j===Math.floor(count/2)) {
        g.panel(0x654b39,x,.03,.072,2.22,3.17)
        g.panel(iron,x,.04,.096,.05,3.13)
        g.block(chalk,x,3.25,.51,2.85,.17,1.17)
      } else {
        grille(g,x,1.15,.075,1.16,1.98,3,9,stucco,0x857766)
      }
    }
  })
}

// Turned balusters have a square foot and a wider belly below the neck.
// The neighboring rails close the ends.
function baluster(g,x,z) {
  const section = (y,r) => [[x-r,y,z+r],[x+r,y,z+r],[x+r,y,z-r],[x-r,y,z-r]]
  let lower = section(1.12,.072)
  for (const [y,r] of [[1.24,.044],[1.48,.082],[1.76,.036],[1.86,.066]]) {
    const upper = section(y,r)
    for (let i=0; i<4; i++) {
      const j = (i+1)%4
      g.face(chalk,lower[i],lower[j],upper[j],upper[i])
    }
    lower = upper
  }
}

// Paved part of Parque Central. Clip the south and west verges back
// from the road surface. Leave the walkway to the church unobstructed.
function square(g) {
  const plan = [[-11.12,-5.73],[11.76,-5.73],[10.17,-24.29],[-11.22,-23.47]]
  shell(g,plan,0,.095,0x916754,0xad7966)
  const kerb = 0xe7cb98
  for (const x of [-8.96,8.15]) {
    for (const z of [-8.16,-20.38]) {
      const r = 2.21
      g.column(kerb,x,.095,z,r,.27)
      g.column(0x808948,x,.365,z,r-.21,.027)
      g.column(kerb,x,.39,z,1.02,.38,1.18)
      g.column(0x6d583c,x,.77,z,1.03,.018)
      g.column(0x59713e,x,.78,z,.77,.43,.58)
      g.column(0x74864c,x,1.21,z,.58,.22,.23)
    }
  }
  // Low pierced white panels flank the street opening.
  edge(g,plan,1,w=>{
    for (const s of [-1,1]) {
      const mid = s*(w/2-3.52)
      for (const x of [mid-3,mid,mid+3]) {
        g.block(chalk,x,.095,-.29,.26,1.09,.28)
        g.column(chalk,x,1.185,-.29,.19,.29,.03)
      }
      for (const y of [.095,1.01]) g.block(chalk,mid,y,-.29,6,.135,.21)
      for (let i=0; i<8; i++) {
        const x = mid-2.625+.75*i
        for (const d of [-1,1]) {
          for (const z of [-.374,-.206]) g.turn(x,z,z<-.3 ? 180:0,()=>{
            strip(g,chalk,-.36,.62-.395*d,.36,.62+.395*d,0,.137)
          })
        }
      }
    }
  })
}

export function gazebo(g) {
  square(g)
  // Inset from the park's south boundary. The street-side stair faces east.
  g.turn(-.92,-12.64,90, () => {
    const radius = 3.29, angle = Math.PI/8
    const apothem = radius*Math.cos(angle), span = 2*radius*Math.sin(angle)
    g.column(stucco,0,0,0,radius,.91)
    g.column(0xa25742,0,.91,0,radius,.09)
    for (let i=0; i<6; i++) {
      const rise = (1-.095)/6, y = .095+(i+1)*rise, d = (6-i)*.295
      g.block(0x9b4939,0,y-rise,apothem+d/2,2.01,rise,d)
      g.block(0xc3755c,0,y-.037,apothem+d,2.04,.04,.07)
    }
    for (let i=0; i<8; i++) g.turn(0,0,45*i, () => {
      g.block(chalk,span/2,1,apothem,.316,2.58,.316)
      g.block(0x573932,0,3.35,apothem,span+.1,.255,.242)
      if (i===0) return
      g.block(chalk,0,1,apothem,span,.12,.21)
      g.block(chalk,0,1.86,apothem,span,.12,.235)
      for (let j=-3; j<=3; j++) baluster(g,j*.297,apothem)
    })
    // Eight sloping tiled facets with projecting hip caps and dark soffit.
    const ring = (r,y,a) => [r*Math.sin(a),y,r*Math.cos(a)]
    for (let i=0; i<8; i++) {
      const a = (2*i-1)*angle, b = a+2*angle
      const point = (t,u) => ring(3.99*(1-t),3.48+1.49*t,u)
      const left = ring(3.99,3.31,a), right = ring(3.99,3.31,b)
      g.face(0x69332c,left,right,point(0,b),point(0,a))
      g.face(0x624239,right,left,[0,4.78,0])
      for (let j=0; j<9; j++) {
        const t = j/9, u = (j+1)/9
        const tile = [0xa94138,0xb7473b,0xbc5242][(j+i)%3]
        if (j===8) g.face(tile,point(t,a),point(t,b),point(1,a))
        else g.face(tile,point(t,a),point(t,b),point(u,b),point(u,a))
      }
      const hip = ring(3.99,3.555,a), crown = [0,4.97,0]
      const flanks = [-1,1].map(s => {
        const adjacent = point(0,a+2*s*angle)
        return point(0,a).map((v,j) => v*.957+adjacent[j]*.043)
      })
      g.face(0xcb634c,flanks[0],hip,crown)
      g.face(0xba4d40,hip,flanks[1],crown)
      g.face(0x8e382e,flanks[0],point(0,a),hip)
      g.face(0x8e382e,point(0,a),flanks[1],hip)
    }
    g.column(0xab4436,0,4.88,0,.235,.25,.09)
  })
}
