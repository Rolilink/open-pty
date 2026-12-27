const lime = 0xfff8e7, edge = 0xdbcdb5, shadow = 0x362928
const basalt = 0x766350, lintel = 0xa79272, teak = 0x552e24
const sides = [-1,1]

function tower(g, x) {
  const {block,turn,panel,column,arch,disc} = g
  const z = 27.25
  block(lime,x,0,z,7,17,7)
  for (const [y,w,h] of [[0,7.1,0.86],[9,7.43,0.45],[9.46,7.22,0.19],[16.45,7.28,0.3],[16.76,7.6,0.45]]) {
    block(y ? edge : 0x968e85,x,y,z,w,h,w)
  }
  for (const angle of [0,90,-90,180]) turn(x,z,angle,()=>{
    if (angle !== 180) {
      panel(edge,0,4.55,3.52,2.42,2.25)
      panel(shadow,0,4.84,3.56,1.92,1.7)
      block(lime,0,4.42,3.58,2.68,0.23,0.45)
      for (const side of sides) block(edge,side*2.92,9.67,3.51,0.42,6.78,0.24)
      arch(shadow,0,10.28,3.54,1.36,2.05,edge)
      disc(edge,0,14.45,3.53,1.38)
      disc(lime,0,14.45,3.57,1.12)
      if (!angle && x < 0) {
        for (let i=0; i<12; i++) {
          const a = i*Math.PI/6
          disc(basalt,0.91*Math.cos(a),14.45+0.91*Math.sin(a),3.61,0.09,5)
        }
        panel(shadow,0,14.4,3.63,0.13,0.84)
        panel(shadow,0.32,14.38,3.64,0.7,0.13)
      }
    }
    arch(shadow,0,18.08,3.18,1.92,3.89,edge,0.25)
    for (const side of sides) column(lime,side*1.36,17.2,3,0.25,5.33)
    column(0xb18b51,0,19.17,3.24,0.56,0.89,0.32)
    disc(edge,0,22.48,3.17,0.42)
    disc(shadow,0,22.48,3.21,0.24)
  })
  column(lime,x,17.17,z,3.39,6.06)
  column(edge,x,23.14,z,3.78,0.5)
  column(lime,x,23.64,z,3.54,1.33)
  column(0xd1cec3,x,24.97,z,3.5,4.87,0.48)
  for (let i=0; i<8; i++) {
    const a = (i+0.5)*Math.PI/4
    column(lime,x+3.28*Math.sin(a),24.91,z+3.28*Math.cos(a),0.33,1.04,0)
  }
  block(0x967549,x,29.82,z,0.16,1.58,0.16)
  block(0x967549,x,30.79,z,1.04,0.16,0.18)
}

export function cathedral(g) {
  const {block,roof,turn,arch,panel,disc,column,face} = g
  block(0xe5d3b4,0,0,-1,33.6,10.45,59.6)
  roof(0xb85839,0,10.45,-1,34.32,6.07,59.66,0,0xd2bfa2)
  block(edge,18.35,0,-17.55,3.4,7.65,26.48)
  block(0xbb603e,18.35,7.65,-17.55,3.55,0.28,26.5)
  block(lime,20.87,0,-25.92,1.7,7,9.74)
  for (const side of sides) {
    tower(g,side*13.66)
    turn(side*16.8,0,side*90,()=>{
      for (let i=-5; i<=4; i++) {
        const x = side*(i*5.15+3)
        if (side>0 && x>3) continue
        block(edge,x,0,0,0.65,10.26,0.64)
        arch(shadow,x-side*2.56,5.9,0.04,1.28,2.97,lintel)
      }
      block(edge,0,9.91,0,54.4,0.36,0.5)
    })
  }

  // Stepped stone screen in front of the nave with a curved upper profile.
  block(basalt,0,0,28.43,20.5,13.35,0.84)
  for (const s of sides) {
    const profile = [[0,19.42],[1.36,19.42],[2.46,18.9],[3.94,17.1],[5.84,16.53],[6.75,16.34],[7.38,15.62],[7.48,14.32],[7.03,13.35]]
    for (let i=1;i<profile.length;i++) {
      const [a,h] = profile[i-1], [b,k] = profile[i]
      const front = [[s*a,13.3,28.86],[s*b,13.3,28.86],[s*b,k,28.86],[s*a,h,28.86]]
      if (s < 0) front.reverse()
      face(basalt,...front)
      face(basalt,...front.map(([x,y])=>[x,y,27.85]).reverse())
      const cap = [[s*a,h,28.86],[s*b,k,28.86],[s*b,k,27.85],[s*a,h,27.85]]
      face(lintel,...(s<0?cap.reverse():cap))
    }
  }
  for (const y of [7.64,12.67,13.18]) block(lintel,0,y,28.97,20.48,0.3,0.55)
  // Stagger the darker and warmer stones across the three portal bays.
  const stones = [0x8e7859,0x695445,0x91705a,0x766352,0xaca180]
  for (let row=0; row<19; row++) {
    for (let i=-8; i<=8; i++) {
      const seed = (row*7+i*13+117)%23
      if (seed < stones.length) panel(stones[seed],i*1.12+0.49*(row%2),0.94+row*0.62,28.89,1.09,0.59)
    }
  }
  for (const x of [-7.34,0,7.34]) {
    const w = x ? 3.27 : 4.56
    arch(teak,x,0.91,28.96,w,x?5.43:6.12,lintel,0.34)
    panel(shadow,x,0.91,29.03,0.095,5)
    for (const side of sides) arch(0x273238,x+side*0.81,8.44,28.99,1.23,2.61,lintel)
  }
  for (const s of sides) {
    for (const x of [3.08,4.99]) {
      block(0x584b3b,s*x,0.84,29.12,0.46,15.69,0.44)
      for (const y of [1.54,7.43,12.55,16.19]) block(lintel,s*x,y,29.14,0.77,0.44,0.57)
      column(lintel,s*x,16.63,29.12,0.29,0.77,0)
    }
    for (const y of [3.1,9.1,14.09]) {
      arch(shadow,s*4,y,28.96,1.12,2.09,lintel)
      column(edge,s*4,y,29.12,0.34,1.22,0.2)
      disc(edge,s*4,y+1.47,29.19,0.21)
    }
  }
  disc(lintel,0,15.2,29.02,1.31)
  disc(shadow,0,15.2,29.06,1.02)
  block(lintel,0,19.42,28.43,0.18,1.61,0.2)
  block(lintel,0,20.39,28.43,1.02,0.17,0.21)
  for (let i=0; i<4; i++) block(edge,0,i*0.23,29.74-i*0.23,19.75,0.23,2-i*0.46)
}
