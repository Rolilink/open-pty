// Rail-side silhouettes. Fixtures are representative, not a vehicle inventory.
const nickel = 0xbcc4c5, charcoal = 0x32383b, cream = 0xf9f5df, yellow = 0xe4ac29

function mule(g,x,y,z) {
  const { block, turn, panel } = g
  // Long winch bed flanked by two short engine hoods and a raised glazed cab.
  turn(x,z,0,()=>{
    block(charcoal,0,y,0,2.36,.52,8.9)
    block(nickel,0,y+.52,0,2.53,1.02,9.15)
    block(0x6e7679,0,y+1.54,0,2.28,.71,3.98)
    block(0x29404a,0,y+2.25,0,2.32,1.04,3.84)
    block(nickel,0,y+3.29,0,2.57,.23,4.24)
    block(0xc75732,0,y+3.52,0,.38,.26,.38)
    for (const s of [-1,1]) {
      block(yellow,0,y+.72,4.625*s,2.52,.31,.13)
      block(nickel,0,y+1.54,3.18*s,1.9,.32,1.78)
      turn(s*1.27,0,s*90,()=>{
        for(const dx of [-3.05,3.05]) panel(0x5b6160,dx,y+.88,.04,1.78,.48)
        for(const dx of [-1.7,0,1.7]) panel(nickel,dx,y+2.26,-.08,.11,1.02)
        block(0x757e7e,0,y+.7,.13,.91,1.16,.5)
        g.disc(charcoal,0,y+1.24,.41,.34,8)
        g.disc(yellow,0,y+1.24,.44,.15,8)
      })
    }
  })
}

function lamp({block,face},x,y,z) {
  // Crossed vertical planes keep thin distant light standards legible.
  for(const [dx,dz] of [[.115,0],[0,.115]]) {
    const p = [[x-dx,y,z-dz],[x+dx,y,z+dz],[x+dx,y+13.7,z+dz],[x-dx,y+13.7,z-dz]]
    face(0x707777,...p)
    face(0x707777,...p.reverse())
  }
  block(yellow,x,y,z,.61,.36,.61)
  block(0x666d70,x,y+13.48,z,1.82,.54,.94)
  block(cream,x,y+13.42,z,1.92,.35,.97)
}

export function fittings(g,axis,east,west,upper,lower) {
  for (const x of [east+2.05,west-4.82]) {
    mule(g,x,upper+.16,x>0 ? -38 : -107)
    mule(g,x,lower+.16,x>0 ? 128 : 187)
  }
  for (const z of [-315,-242,-168,-95,-18,111,186,261,336,410]) {
    const h = z<50 ? upper : lower
    lamp(g,axis,h,z)
    lamp(g,z<0 ? east+5.14 : west-7.21,h,z)
  }
  // Blue and white equipment shelters on the dividing wall.
  for (const z of [-272,-142,163,302]) {
    const h = z<0 ? upper : lower
    g.block(0x276088,axis,h,z,4,.8,7)
    g.block(cream,axis,h+.8,z,3.96,2.07,6.96)
    g.roof(0xac5942,axis,h+2.87,z,4.8,.64,8.1,1.1)
    for (const s of [-1,1]) g.turn(axis+s*2,z,s*90,()=>{
      g.panel(charcoal,0,h+1.17,.04,4.9,1.12)
      g.panel(cream,0,h+1.17,.09,.18,1.12)
    })
  }
}
