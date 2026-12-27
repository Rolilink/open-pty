const cream = 0xffefcf, plaster = 0xfff7e9, gold = 0xe1b475, honey = 0xe0ad61
const iron = 0x393636, door = 0x412923, glass = 0x27353c, slate = 0x8c9390
const sides = [-1,1]

function windowBay(g,x,y,z,w,h,trim,arched=true,color=glass) {
  if (arched) g.arch(color,x,y,z,w,h,trim,0.17)
  else {
    g.panel(trim,x,y-0.14,z,w+0.32,h+0.32)
    g.panel(color,x,y,z+0.035,w,h)
  }
  g.panel(trim,x,y,z+0.06,0.085,h-0.11)
  g.panel(trim,x,y+h-w/2,z+0.07,w,0.095)
}

function rail(g,x,y,z,w,color=iron) {
  g.block(color,x,y+0.83,z,w,0.094,0.12)
  const count = Math.ceil(w/0.44)
  for (let i=0;i<=count;i++) g.panel(color,x+w*(i/count-0.5),y,z+0.02,0.095,0.83)
}

function pediment(g,x,y,z,w,h,trim,fill) {
  for (const [scale,c,offset] of [[1,trim,0],[0.7,fill,0.04]]) {
    const a = w*scale/2, b = y+(1-scale)*h/3
    g.face(c,[x-a,b,z+offset],[x+a,b,z+offset],[x,b+h*scale,z+offset])
  }
  g.block(trim,x,y-0.18,z-0.18,w+0.14,0.21,0.54)
}

export function theatre(g) {
  const {block,arch,column,disc,turn,roof,panel} = g
  block(0xf2cfb4,0,0,-1.54,25.4,16.5,27.08)
  block(honey,0,0,0,35.8,6.7,30.1)
  block(0x9d4937,0,0,0,35.95,1.09,30.18)
  block(cream,0,6.7,0,36.04,0.38,30.32)
  block(0xeec3a5,0,7.08,13.4,25.38,6.65,3.2)
  block(cream,0,13.73,13.46,25.93,0.46,3.65)
  block(0xdcae91,0,14.19,13.43,25.4,0.94,3.33)
  roof(0xa85640,0,16.5,-1.54,25.65,2.62,27.1,5.6)

  for (const side of sides) {
    arch(door,side*15.28,0,15.14,3.38,5.66,gold)
    arch(0x77523e,side*8.93,1.18,15.14,1.76,3.63,cream)
    column(cream,side*8.93,1.18,15.39,0.56,2.21,0.27)
    disc(cream,side*8.93,3.71,15.51,0.31)
    for (const x of [1.66,7.47,10.52]) {
      disc(cream,x*side,5.14,15.17,0.69)
      disc(0xb59273,x*side,5.14,15.21,0.52)
      disc(cream,x*side,5.14,15.26,0.28)
    }
    for (const x of [5.85,12.15]) block(gold,x*side,7.08,15,0.92,6.65,0.5)
    windowBay(g,side*8.93,8.1,15.09,1.84,3.78,gold,false)
    pediment(g,side*8.93,12.24,15.24,3.21,0.79,cream,honey)
    block(0xf5d0b4,side*8.93,15.13,13.43,6.74,1.08,3.33)
    pediment(g,side*8.93,14.31,15.4,7.34,1.99,cream,0xb07848)
    disc(gold,side*8.93,14.89,15.5,0.39)
    column(cream,side*8.93,16.21,14,0.49,0.95,0.05)
    turn(side*17.9,0,side*90,()=>{
      for (let i=-3;i<=3;i++) {
        const x = i*4.19
        arch(door,x,0.06,0.12,3.13,5.57,gold)
        windowBay(g,x,8.04,-5.12,1.71,3.39,gold,false)
        arch(glass,x,13.55,-5.12,1.92,1.28,cream)
      }
      rail(g,0,7.08,0,29.8,cream)
      block(gold,0,12.51,-5.21,27.03,0.41,0.32)
    })
    rail(g,side*15.31,7.08,15,5,cream)
  }
  for (const x of [-3.29,0,3.29]) {
    arch(door,x,0.12,15.18,2.35,4.78,gold)
    panel(iron,x,0.12,15.27,0.1,4.05)
    windowBay(g,x,8.03,15.11,2.06,4.48,gold)
    disc(cream,x,12.94,15.14,0.28)
  }
  for (let i=-17;i<=17;i++) block(gold,i*0.71,13.51,15.23,0.29,0.24,0.27)
  for (const x of [-5,-1.66,1.66,5]) block(cream,x,7.62,15.07,0.37,5.58,0.22)
  block(iron,0,5.66,16.53,12.49,0.18,3.36)
  for (let i=-7;i<=7;i++) block(0x94734a,i*0.85,5.82,16.53,0.084,0.092,3.36)
}

export function palace(g) {
  const {block,turn,column,arch,disc} = g
  const wing = (x,z,w,d) => {
    block(plaster,x,0,z,w,17.55,d)
    block(0xe4bd85,x,0,z,w+0.04,6.52,d+0.04)
    for (const y of [0.41,6.36,12.6,17.29]) block(gold,x,y,z,w+0.37,0.31,d+0.37)
    block(cream,x,17.6,z,w+0.69,0.28,d+0.69)
    block(0xb78e73,x,17.88,z,w,0.21,d)
  }
  wing(0,-7.6,49.8,33.2)
  wing(-0.42,16.53,27.4,15.34)
  const bays = (n,spacing,front=false)=>{
    for (let i=0;i<n;i++) {
      const x = (i-(n-1)/2)*spacing
      arch(front?door:glass,x,front?0.08:1.02,0.22,2.26,front?5.29:4.27,gold)
      windowBay(g,x,7.31,0.09,2.01,4.06,gold,front)
      windowBay(g,x,13.67,0.09,1.81,2.13,gold,false)
    }
  }
  for (const s of sides) {
    turn(s*24.9,-7.6,s*90,()=>bays(8,4.03))
    turn(s*13.7-0.42,16.53,s*90,()=>bays(3,4.41))
    turn(s*19,9,0,()=>bays(3,3.38))
  }
  turn(-0.42,24.2,0,()=>{
    bays(5,5.49,true)
    for (const x of [-12.73,-8.23,-2.74,2.74,8.23,12.73]) {
      column(cream,x,6.67,0.13,0.46,10.19,0.37)
      block(gold,x,16.85,0.11,1.07,0.46,0.76)
    }
    block(cream,0,18.09,-0.6,6.72,1.47,1.6)
    arch(gold,0,18.15,0.23,5.83,3.08)
    arch(cream,0,18.26,0.29,4.99,2.62)
    disc(gold,0,19.2,0.34,0.69)
  })
}

export function municipal(g) {
  const {block,turn,column,arch,disc} = g
  block(plaster,0,0,1.61,25.89,16.28,21.62)
  block(plaster,7.77,0,-10.89,10.33,16.22,4.22)
  for (const y of [0.63,5.08,11.71,15.88,16.39]) block(0xe2d9ca,0,y,1.61,26.22,0.33,21.99)
  for (let i=-18;i<=18;i++) block(0xded2bf,i*0.677,15.54,12.48,0.28,0.34,0.45)
  block(0xece4d7,0,0,10.93,8.98,20.64,3.86)
  block(plaster,0,19.98,10.92,9.51,0.58,4.29)
  windowBay(g,0,6.13,12.91,4.2,7.53,slate)
  arch(glass,0,16.11,12.91,2.37,2.97,slate)
  windowBay(g,0,0.15,12.91,3.04,4.32,slate,false,door)
  pediment(g,0,4.83,13.24,5.03,1.39,plaster,0xb8aa94)
  disc(0xae7741,0,5.19,13.31,0.28)
  for (const s of sides) {
    column(plaster,s*3.49,0,13.01,0.69,14.47,0.56,12)
    for (const y of [0.22,4.89,14.33,14.75]) block(0xd6cbbb,s*3.49,y,12.99,1.74,0.46,1.53)
    column(plaster,s*3.49,15.21,12.94,0.48,1.4,0.23)
    disc(plaster,s*3.49,16.86,13.12,0.26)
    for (const x of [6.55,10.62]) {
      arch(glass,x*s,0.76,12.50,2.05,3.61,slate)
      windowBay(g,x*s,5.72,12.50,1.92,3.95,slate,false)
      windowBay(g,x*s,12.69,12.50,1.92,2.23,slate,false)
      pediment(g,x*s,10.13,12.73,3.05,0.97,0xd4cab9,plaster)
      block(plaster,x*s,5.16,13.07,3.21,0.46,1.73)
      rail(g,x*s,5.62,13.90,2.99,0x78574a)
    }
    turn(s*12.95,1.61,90*s,()=>{
      for (let i=-2;i<=2;i++) {
        arch(glass,i*4,0.82,0.1,2,3.52,slate)
        windowBay(g,i*4,6,0.1,1.79,3.77,slate)
        windowBay(g,i*4,12.72,0.1,1.72,2.13,slate,false)
      }
    })
  }
}

export function museum(g) {
  const {block,turn,arch,roof} = g
  const green = 0x1c3833
  block(plaster,0,0,-0.83,26.54,16.47,53.88)
  block(0x99968b,0,0,0,26.61,0.64,55.44)
  block(slate,0,6.08,0,26.84,0.27,55.62)
  block(plaster,0,16.11,0,27.34,0.57,56.07)
  roof(0xc26039,0,16.68,0,27.56,4.13,56.26,8.19)
  for (const angle of [0,180]) turn(0,0,angle,()=>{
    for (let i=-2;i<=2;i++) {
      const x = i*4.69
      const z = angle ? 27.82 : 26.15
      arch(green,x,0.69,z,2.35,4.23,slate)
      windowBay(g,x,6.43,z,2.03,3.97,slate,true,green)
      windowBay(g,x,11.86,z,1.8,3.41,slate,true,green)
      rail(g,x,11.81,z+0.24,2.11)
      block(plaster,x,16.81,26.02,1.79,1.66,3.21)
      arch(green,x,16.89,27.66,1.14,1.42,slate)
      pediment(g,x,18.48,27.67,2.24,0.59,slate,cream)
    }
    if (!angle) {
      for (let i=-2.5;i<=2.5;i++) {
        block(0xd6cfc0,i*4.69,0,26.87,0.98,6.08,1.69)
        block(slate,i*4.69,6.35,26.14,0.34,9.76,0.33)
      }
      block(cream,0,5.54,26.85,25.61,0.54,1.71)
      block(slate,0,6.35,26.91,15.43,0.22,1.56)
      rail(g,0,6.57,27.68,15.41)
    }
  })
  for (const s of sides) turn(s*13.27,0,s*90,()=>{
    for (let i=-6;i<=6;i++) {
      for (const y of [1.28,6.87,11.87]) arch(green,i*3.95,y,0.059,1.64,3.45,slate)
    }
  })
}
