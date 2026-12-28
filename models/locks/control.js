import { sign } from './details.js'

const steel = 0x929f9c
const white = 0xfffae9, eaves = 0xd8d7ca, glass = 0x2b3945
const blue = 0x256aa6, tile = 0xad5138, iron = 0x464b51

// Local +Z is seaward. The operating floor and tile eaves overhang the
// narrower masonry shaft along the center wall.
export function control(g, y) {
  const { arch, block, turn, roof, panel } = g
  block(blue,0,y,0,10.2,.61,31.5)
  block(white,0,y+.61,0,10.15,7.78,31.4)
  block(eaves,0,y+8.39,0,11.38,.46,33.4)
  block(blue,0,y+8.85,0,11.46,.95,33.45)
  block(white,0,y+9.8,0,10.8,2.03,33.1)
  for (const s of [-1,1]) {
    turn(5.075*s,0,s*90,()=>{
      for (const x of [-11.9,0,11.9]) {
        arch(x===-11.9*s ? 0xe4e1d6 : iron,x,y,.05,2.75,5.12,eaves,.3)
        if (x!==-11.9*s) {
          panel(glass,x,y+.09,.13,2.3,3.45)
          panel(0x868780,x,y+3.5,.15,2.54,.12)
          panel(0x868780,x,y+.12,.15,.095,3.45)
          block(eaves,x,y,.31,3.26,.16,.62)
        }
      }
      for (const x of [-11.9,11.9]) panel(glass,x,y+7.62,.07,1.4,.53)
      sign(g,'MIRAFLORES LOCKS',iron,0,y+7.04,.08,.58)
      sign(g,'PANAMA CANAL',iron,0,y+6.36,.08,.47)
      sign(g,'1913',iron,0,y+5.77,.08,.36)
      for (let i=-4;i<=4;i++) {
        const x = i*3.1
        panel(glass,x,y+9.84,.36,i===0 ? 1.15 : 2.32,1.87)
        panel(steel,x,y+10.52,.39,2.32,.08)
        panel(eaves,x,y+9.81,.41,.08,1.97)
      }
    })
    block(eaves,s*5.64,y+9.78,0,.42,.1,33.46)
    for (const z of [-15.2,15.2]) {
      block(white,s*5.13,y+.61,z,.3,7.79,.54)
      block(0x9c9081,s*5.3,y+.22,z-.42*s,.122,8.21,.12)
    }
    turn(0,15.7*s,s===1 ? 0 : 180,()=>{
      arch(iron,0,y,.075,3.7,5.25,eaves,.29)
      panel(glass,0,y,.14,3.4,3.56)
      for (const x of [-3.1,0,3.1]) panel(glass,x,y+9.85,.9,2.8,1.86)
      block(white,0,y+8.36,1.02,11.5,1.5,1.72)
      for (const x of [-4.9,4.9]) block(white,x,y+9.86,1.56,.24,2,.24)
    })
  }
  // Exposed yellow flight on the lake end.
  block(0x9d7942,-4.66,y,-16.28,1.02,4.23,1.2)
  block(white,-4.48,y+4.06,-16.28,1.44,.32,1.44)
  for (let j=0;j<12;j++) {
    const x = -4.77+.4*j
    block(0xd8a844,x,y+4.25+.35*j,-16.18,.43,.36,1.11)
    block(0xe8ba4d,x,y+.35*(11-j),-16.18,.426,.36,1.1)
    if (j%3===0) block(steel,x,y+4.61+.35*j,-16.73,.09,1,.09)
  }
  turn(-4.77,-16.82,180,()=>{
    g.face(steel,[0,y+5.53,0],[-4.56,y+9.52,0],[-4.56,y+9.36,0],[0,y+5.37,0])
  })
  block(white,0,y+11.83,0,13.45,.47,38)
  roof(tile,0,y+12.3,0,13.45,2.54,38,6.96)
  // Edge tiles on the four hips slope inwards toward the roof monitor.
  for (const s of [-1,1]) for (const end of [-1,1]) {
    const ridge = [[6.48*s,y+12.35,19*end],[6.725*s,y+12.35,18.74*end],
      [1.29*s,y+14.41,13.07*end],[1.06*s,y+14.41,13.32*end]]
    g.face(0x91442d,...(s*end>0 ? ridge : ridge.reverse()))
  }
  block(white,0,y+14.29,0,3.1,.99,26.4)
  block(eaves,0,y+15.28,0,4.28,.21,27.3)
  roof(tile,0,y+15.49,0,4.28,.86,27.3,1.88)
  for (const s of [-1,1]) turn(1.55*s,0,90*s,()=>{
    for(let i=-5;i<=5;i++) panel(0x6e5e52,i*2.23,y+14.66,.05,1.76,.31)
  })
}
