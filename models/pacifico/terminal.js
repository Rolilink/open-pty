import { lettering } from './lettering.js'

const white = 0xf3f2ed, shell = 0xe2e4df, aluminum = 0xb4c0c9, flashing = 0x8d9daa
const navy = 0x183875, glass = 0x244553, sky = 0x416879, shadow = 0x4c5b66

// Plan coordinates are metres north (+X) and toward the car park (+Z).
// Use limits, not widths, to preserve the steps of the mapped walls.
function wing(g, l, r, back, front, height, color = shell) {
  const x = (l+r)/2, z = (back+front)/2, w = r-l, d = front-back
  g.block(color,x,0,z,w,height-0.58,d)
  g.block(white,x,height-0.58,z,w+0.25,0.18,d+0.25)
  g.block(aluminum,x,height-0.4,z,w+0.19,0.4,d+0.19)
  g.block(0xd6d8d5,x,height,z,w-0.24,0.08,d-0.24)
}

// Opaque reflections with a lower dark band and projecting mullions.
function glazing(g, x, z, sill, w, h, cols, rows) {
  const { panel } = g
  panel(glass,x,sill,z+0.035,w,h)
  panel(sky,x,sill+h*0.68,z+0.063,w,h*0.32)
  for (let i=0; i<=cols; i++) {
    panel(aluminum,x-w/2+i*w/cols,sill,z+0.1,0.09,h)
  }
  for (let i=0; i<=rows; i++) {
    panel(aluminum,x,sill+i*h/rows,z+0.12,w+0.09,0.08)
  }
}

function doors(g,x,z) {
  glazing(g,x,z,0.22,4.4,2.93,4,1)
  g.panel(aluminum,x,1.42,z+0.15,4.37,0.12)
  for (const s of [-1,1]) g.block(white,x+0.2*s,1.03,z+0.21,0.06,0.81,0.09)
}

function entrance(g) {
  const { block, panel, face } = g
  const mid = -3.33
  // Raised central check-in hall, with its two full-height glazed screens.
  wing(g,-12.32,11.96,-17.49,23.82,6.48,white)
  wing(g,-17.64,-12.32,4.45,22.62,6.42,white)
  block(aluminum,-2.92,5.94,13.8,30.94,1.43,21.35)
  block(0xd3d8da,-2.92,7.37,13.8,30.68,0.09,21)
  for (let i=0; i<13; i++) block(0xc2cbd0,-17.36+i*2.4,7.46,13.8,0.075,0.04,21)
  glazing(g,-14.96,22.62,0.46,4.88,5.45,4,5)
  glazing(g,8.42,23.82,0.46,5.99,5.45,5,5)
  glazing(g,mid,23.82,3.61,9.24,2.26,7,2)
  block(shadow,mid,0.2,23.92,12.21,3.33,0.19)
  for (const x of [mid-2.44,mid+2.44]) doors(g,x,24.02)
  block(flashing,mid,3.34,24.72,11.21,0.49,1.98)
  block(aluminum,mid,3.83,24.72,11.31,0.09,2.03)
  block(0xc2beb5,mid,0,24.63,16.25,0.26,1.91)

  // Keep the mapped drop-off lane at z≈28.3 clear beneath both wings.
  // The taller outer fascia has three narrow raised bands and a deep soffit.
  for (const sign of [-1,1]) {
    const x = mid+sign*4.93
    block(white,x,5.72,28.92,4.76,0.21,10.26)
    block(aluminum,x,5.93,28.92,4.76,1.61,10.26)
    block(0xd5dcdf,x,7.54,28.92,4.53,0.06,10.04)
    for (const y of [5.96,6.68,7.36]) {
      block(flashing,x,y-0.12,34.08,4.8,0.12,0.26)
      block(white,x,y,34.09,4.8,0.2,0.29)
    }
    for (const dx of [-1.66,1.66]) {
      const px = x+dx
      block(sign*dx>0 ? white : flashing,px,0,32.2,0.63,5.77,0.69)
      block(white,px,0,32.2,0.84,0.39,0.89)
      block(aluminum,px,5.3,32.2,0.82,0.43,0.97)
      if (sign*dx>0) {
        block(shadow,px,3.72,32.59,0.43,0.38,0.18)
        panel(0xeedbad,px,3.79,32.7,0.28,0.15)
      }
    }
    for (const z of [26.4,29.5,33.2]) block(flashing,x,5.68,z,0.51,0.05,0.39)
  }
  // Recessed central roof light and its transoms.
  block(0x83a2b0,mid,6.07,28.92,5.12,0.23,9.95)
  for (let i=0; i<6; i++) block(white,mid,6.3,24.9+1.68*i,5.14,0.13,0.14)
  block(white,mid,6.25,34.03,5.7,0.75,0.42)
  lettering(g,'Panamá Pacífico',navy,mid,6.41,34.3,0.48)
  // A shallow curved accent underneath the lettering.
  for (let i=0; i<10; i++) {
    const x = mid-1.15+0.23*i
    const y = t => 5.87 + 0.28*(t-mid)**2
    const r = x+0.23
    face(0x4e90b5,[x,y(x),34.29],[r,y(r),34.29],[r,y(r)+0.12,34.29],[x,y(x)+0.12,34.29])
  }
}

function north(g) {
  const { block, panel } = g
  wing(g,11.96,24.41,-16.28,22.99,4.67,white)
  wing(g,24.41,36.01,-13.82,-1.23,4.21)
  wing(g,24.41,31.31,-1.23,8.95,4.16)
  wing(g,24.41,33.06,8.95,21.85,4.53,white)
  for (const x of [14.3,18.27,22.24]) glazing(g,x,22.99,0.76,3.35,2.36,3,2)
  glazing(g,28.8,21.85,0.82,6.38,2.15,5,2)
  block(navy,18.31,3.35,23.19,12.67,1.13,0.34)
  lettering(g,'Terminal de Pasajeros',white,18.25,3.63,23.39,0.56)
  block(white,28.19,3.32,22.41,7.29,1.15,1.29)
  lettering(g,'Panamá Pacífico',navy,28.12,3.81,23.1,0.35)
  panel(0x78a58a,28.19,3.54,23.11,6.49,0.12)
  // A common curb under the bank of pale mechanical units above the sign.
  block(flashing,21.78,4.51,18.9,15.54,0.37,2.64)
  for (let i=0;i<5;i++) {
    const x = 15.62+i*3.08
    block(shadow,x,4.55,18.9,2.32,0.51,2.21)
    block(0xd8d9cb,x,5.06,18.9,2.94,1.1,2.47)
    panel(0x909d99,x,5.23,20.17,2.54,0.73)
    for (const y of [5.33,5.56,5.79]) panel(white,x,y,20.21,2.54,0.06)
    g.column(0x707f82,x,6.16,18.9,0.87,0.09,0.87,10)
    g.column(flashing,x,6.25,18.9,0.25,0.055,0.25,6)
  }
  g.turn(36.01,-7.53,90,()=> {
    glazing(g,0,0,1.21,9.68,1.91,8,2)
    block(white,0,3.27,0.28,10.31,0.19,0.83)
  })
  g.turn(33.06,15.4,90,()=>doors(g,0,0))
}

function south(g) {
  const { block } = g
  wing(g,-29.01,-17.64,-17.49,22.62,4.53)
  wing(g,-17.64,-12.32,-17.49,4.45,4.45)
  glazing(g,-18.79,22.62,0.6,1.98,2.97,2,2)
  // Narrow southeast projection. Model as a low wing with an open arcade
  // along the parking side, below the height of the check-in hall.
  wing(g,-26.75,-22.32,22.62,45.12,3.65,white)
  block(aluminum,-21.1,3.13,33.87,2.77,0.49,22.5)
  block(white,-21.1,3.62,33.87,2.87,0.15,22.64)
  for (let i=0; i<=5; i++) block(white,-20.04,0,23.06+i*4.3,0.3,3.13,0.32)
  g.turn(-22.32,33.87,90,()=> {
    for (const x of [-7.4,0,7.4]) glazing(g,x,0,0.54,5.79,2.28,4,2)
  })
  glazing(g,-24.53,45.12,0.91,3.45,1.77,3,2)
  g.turn(-26.75,33.87,-90,()=>glazing(g,0,0,1.11,17,1.53,12,2))
  g.turn(-29.01,2.56,-90,()=> {
    for (const x of [-14.77,-7.38,7.38,14.77]) glazing(g,x,0,1.03,5.94,2.31,4,2)
    doors(g,0,0)
    block(white,0,3.45,0.38,39.98,0.19,1.01)
  })
}

function apron(g) {
  const { block, panel } = g
  // Interlocking west returns around a 5.56 × 6.81 m open notch.
  wing(g,-21.08,11.96,-24.02,-17.49,4.61)
  wing(g,11.96,18.34,-24.02,-16.28,4.74)
  wing(g,-15.05,18.34,-29.58,-24.02,5.13)
  wing(g,-21.86,18.34,-34.7,-29.58,5.31,white)
  g.turn(-1.76,-34.7,180,()=> {
    for (const x of [-14.73,0,14.73]) glazing(g,x,0,0.71,8.88,3.53,6,3)
    for (const x of [-7.58,7.58]) {
      doors(g,x,0)
      block(aluminum,x,3.54,0.61,5.68,0.39,1.48)
      for (const dx of [-2.54,2.54]) block(white,x+dx,0,1.06,0.21,3.54,0.21)
      panel(navy,x,3.61,1.38,2.7,0.21)
    }
  })
  g.turn(18.34,-25.49,90,()=>glazing(g,0,0,1.05,14.45,2.57,9,2))
  g.turn(0,-16.28,180,()=>glazing(g,-21.31,0,1.22,4.51,1.84,3,2))
  g.turn(0,-13.82,180,()=> {
    for (const x of [-33.2,-27.65]) {
      panel(shadow,x,0.14,0.05,4.12,3.09)
      for (let i=0;i<7;i++) panel(flashing,x,0.27+0.4*i,0.1,3.84,0.36)
    }
  })
}

export function terminal(g) {
  entrance(g)
  north(g)
  south(g)
  apron(g)
}
