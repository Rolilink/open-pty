const white = 0xfff8e6, tile = 0xb45d40, door = 0x4e2a20, dark = 0x312e2d
const slate = 0x697582, gold = 0xcd9953, stone = 0x996b41, sand = 0xc09260
const sides = [-1,1]

function cross(g,x,y,z) {
  g.block(dark,x,y,z,0.104,1.21,0.104)
  g.block(dark,x,y+0.72,z,0.82,0.11,0.11)
}

function dome(g,x,y,z,r) {
  g.column(white,x,y,z,r,r*0.5,r*0.86,12)
  g.column(white,x,y+r*0.5,z,r*0.86,r*0.35,r*0.52,12)
  g.column(white,x,y+r*0.85,z,r*0.52,r*0.15,0.1,12)
}

function belfry(g,x,z,w,y,h,trim) {
  const {block,arch,column,turn} = g
  block(white,x,0,z,w,y+h,w)
  for (const level of [y/2,y,y+h]) block(trim,x,level,z,w+0.36,0.25,w+0.36)
  for (const angle of [0,90,180,270]) turn(x,z,angle,()=>{
    arch(dark,0,y+0.84,w/2+0.04,w*0.35,h-1.45,trim,0.12)
    block(trim,0,y+0.71,w/2,w*0.44,0.17,0.44)
    column(0x937347,0,y+1.16,w/2+0.06,0.51,1.06,0.25)
  })
}

function chapel(g,x,z,w,d,trim) {
  const {block,turn,arch,column,face} = g
  const right = x>0
  turn(x,z,0,()=>{
    const f = d/2, y = right?5.45:4.49
    block(white,0,0,0,w,y,d)
    block(trim,0,y,0,w+0.31,0.24,d+0.31)
    arch(door,0,0.09,f+0.07,1.8,3.67,trim,0.25)
    for (const s of sides) block(trim,s*1.77,0,f,0.29,y,0.38)
    face(white,[-w/2,y+0.25,f],[w/2,y+0.25,f],[0,y+1.58,f])
    if (right) {
      block(white,0,0,-1.22,w-0.11,6.51,d-2.54)
      block(trim,0,6.51,-1.22,w+0.16,0.24,d-2.28)
      turn(w/2,1.27,90,()=>arch(door,0,0.08,0.08,1.21,2.71,trim))
    }
    const top = right?6.75:y+0.24, offset = right?-1.22:0
    column(white,0,top,offset,1.22,1.14)
    arch(dark,0,top+0.11,offset+1.16,0.48,0.89,trim,0.08)
    column(trim,0,top+1.14,offset,1.31,0.18)
    dome(g,0,top+1.32,offset,1.16)
    cross(g,0,top+2.48,offset)
  })
}

export function merced(g) {
  const {block,panel,turn,roof,disc,arch,column,face} = g
  block(white,0.5,0,-1.02,19.42,11.65,38.12)
  block(0x9c9285,0.5,0,-1.02,19.51,1.83,38.18)
  roof(tile,0.5,11.65,-1.02,19.99,4.65,38.22,0,stone)
  block(stone,0.23,1.52,17.96,13.36,10.46,0.52)
  face(stone,[-6.45,11.98,18.22],[6.91,11.98,18.22],[0.23,16.52,18.22])
  cross(g,0.23,16.45,18.17)
  for (let i=0;i<7;i++) block(0xb6a28a,0.23,0.22*i,19.47-0.18*i,11.74,0.22,2.85-0.36*i)
  arch(door,0.23,1.54,18.34,3.99,5.16,sand,0.26)
  panel(sand,0.23,8.02,18.31,2.34,3.36)
  panel(dark,0.23,8.19,18.37,2.03,3.01)
  arch(dark,0.23,12.61,18.35,1.22,2.31,sand)
  column(sand,0.23,12.61,18.48,0.44,1.44,0.22)
  disc(sand,0.23,14.23,18.56,0.23)
  for (const y of [7.28,11.67]) block(0x825633,0.23,y,18.33,13.57,0.32,0.52)
  for (const s of sides) {
    for (const p of [2.99,4.81]) {
      const x = 0.23+s*p
      column(sand,x,1.63,18.47,0.28,10.05,0.21)
      for (const y of [1.54,6.92,7.57,11.36]) block(stone,x,y,18.46,0.79,0.31,0.71)
    }
    arch(door,0.23+3.9*s,8.03,18.34,1.05,2.27,sand)
    const x = s<0?-8.7:9.34
    belfry(g,x,17.45,4.7,12.13,5.07,0x938b7e)
    dome(g,x,17.45,17.45,1.56)
    cross(g,x,19.01,17.45)
    if (s>0) {
      disc(slate,x,10.84,19.87,0.83)
      disc(white,x,10.84,19.93,0.66)
      panel(dark,x,10.83,19.97,0.085,0.56)
      panel(dark,x-0.41,10.78,19.99,0.44,0.094)
    } else panel(dark,x,10.38,19.89,0.94,0.94)
    turn(0.5+s*9.71,0,s*90,()=>{
      for (const u of [-10,-3,4.4,11.8]) panel(slate,u*s,6.85,0.09,1.42,2.96)
      if (s>0) arch(door,4.4,1.85,0.1,2.67,4.15,sand)
    })
  }
  chapel(g,-8.69,22.83,4.47,5.63,slate)
  chapel(g,12.25,24.74,5.08,7.64,gold)
}

export function sanJose(g) {
  const {block,roof,turn,column,arch,disc,panel,face} = g
  block(white,0,0,-0.1,19.53,10.86,36.48)
  block(slate,0,0,-0.1,19.63,0.71,36.57)
  roof(tile,0,10.86,-0.1,19.95,4.37,36.68,0,white)
  cross(g,0,15.21,18.17)
  disc(slate,0,12.97,18.34,1.11)
  disc(dark,0,12.97,18.4,0.83)
  arch(door,0.5,0.11,18.39,3.64,5.47,slate,0.24)
  panel(dark,0.5,0.11,18.47,0.078,5.19)
  block(slate,0.5,5.99,18.31,5.49,0.25,0.52)
  face(slate,[-2.33,6.24,18.52],[3.33,6.24,18.52],[0.5,8.29,18.52])
  face(white,[-1.55,6.41,18.58],[2.55,6.41,18.58],[0.5,7.97,18.58])
  disc(0x956541,0.5,7,18.67,0.39)
  for (const x of [0.5,6.53]) {
    arch(dark,x,8.24,18.29,2.11,2.69,slate)
    for (let i=1;i<=6;i++) panel(slate,x,8.24+i*0.29,18.39,2,0.067)
  }
  belfry(g,-7.12,15.6,5.42,12.51,5.49,slate)
  arch(slate,-7.12,8.37,18.41,1.81,2.05)
  for (const angle of [0,90,180,270]) turn(-7.12,15.6,angle,()=>{
    for (const s of sides) {
      column(slate,1.71*s,12.76,2.73,0.16,5.11)
      block(slate,s*1.71,17.66,2.71,0.57,0.34,0.52)
    }
  })
  column(white,-7.12,18.25,15.6,3,0.87,2.88)
  column(slate,-7.12,19.12,15.6,3.04,0.25,2.87)
  column(white,-7.12,19.37,15.6,2.87,4.39,0.26)
  cross(g,-7.12,23.76,15.6)
  for (const s of sides) turn(9.765*s,0,s*90,()=>{
    for (let i=-2;i<=2;i++) arch(dark,i*5.03,6.43,0.09,1.72,2.93,slate)
    arch(door,0,0.74,0.08,2.46,4.26,slate)
  })
}
