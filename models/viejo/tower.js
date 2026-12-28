import {opening, cut, brick, core} from './masonry.js'

const ashlar = [0x978167,0xab9273,0xc2ad91,0x987658,0xb6a188]
const metal = 0x443b35, timber = 0x8f5036
const cx=-0.78, cz=-0.22
const heights = [0,9.15,16.55,23.05,28.5]
const radii = [4.8,4.69,4.58,4.47]
const bays = [-2.49,0,2.49]

// The west opening has lost most of its jambs and sill. Leave enough
// of the shallow relieving arch to read against the darker rubble below.
const breach = [[-1.38,2.38],[-1.09,2.45],[-0.69,2.3],[-0.3,2.35],[0.1,2.21],
  [0.81,2.28],[1.37,2.19],[1.52,2.55],[1.37,2.82],[1.51,3.14],[1.26,3.4],
  [1.31,4.13],[1.17,4.2],[1.24,5.13],[1.09,5.47],[1.12,5.83],
  [0.5,5.95],[-0.23,5.98],[-0.98,5.89],[-1.19,5.78],[-1.2,5.21],
  [-1.39,5.1],[-1.26,4.69],[-1.41,4.42],[-1.31,3.63],[-1.57,3.54],[-1.43,2.96]]

function windows(side) {
  const east=side===3
  const holes = [
    [],
    [east ? opening(0,11.18,0.79,13.07,0.32,6) : opening(0,10.1,1.65,12.97)],
    [opening(0,16.83,1.64,20.02)],
    bays.map(x=>opening(x,23.28,1.54,26.17,0.77))
  ]
  if (east) holes[0]=[opening(0,0.12,5.96,3.11,2.98,16),opening(0,6.64,0.99,8.11)]
  if (side===1) holes[0]=[breach]
  // Looking south down the west nave wall, the stair chase is on
  // the left of the north face. The ground-floor arch faces the altar.
  if (side===2) {
    holes[0]=[opening(-1.41,6.21,2.08,9.13)]
    holes[1]=[opening(0.85,9.91,1.08,12.24),opening(-1.41,9.17,2.08,16.53)]
    holes[2]=[opening(0.85,16.92,1.05,19.32),opening(-1.41,16.57,2.08,22.59)]
  }
  return holes
}

// Concave, partly breached remains of the stair shaft. There is masonry
// behind the curve except at the two upper doorways into the tower.
function chase({face,block}) {
  for (const [lo,hi,r] of [[6.21,9.13,4.8],[9.17,16.53,4.69],[16.57,22.59,4.58]]) {
    const point=(i,y)=>[-1.41-1.04*Math.cos(i*Math.PI/8),y,r-1.2*Math.sin(i*Math.PI/8)]
    const levels=lo>16 ? [lo,18.81,20.16,hi] : [lo,hi]
    for(let i=0;i<8;i++) for(let j=1;j<levels.length;j++) {
      if (lo>16 && i>=2 && i<6 && j!==2) continue
      const a=levels[j-1],b=levels[j]
      const arc=[point(i,a),point(i+1,a),point(i+1,b),point(i,b)]
      face(lo>16?core:0x835d49,arc,0.95,'wall')
      face(core,arc.reverse(),0.65)
    }
  }
  for(const y of [12.28,19.35]) block(core,0.85,y,y>15?4.58:4.69,1.43,0.16,0.18)
}

function elevation(g,side) {
  const {face,arch,panel,rand}=g
  const openings=windows(side)
  if (side===2) chase(g)
  const stone=()=>ashlar[Math.floor(rand()*ashlar.length)]
  function course(x,y,w,h,z,color) {
    face(color,[[x,y,z],[x+w,y,z],[x+w,y+h,z],[x,y+h,z]],y>23?0.8:1)
  }
  function lintel(y,z) {
    for (let i=-3; i<=3; i++) {
      const l=i-0.5,r=i+0.5
      face(stone(),[[l*0.25,y,z],[r*0.25,y,z],[r*0.36,y+0.45,z],[l*0.36,y+0.45,z]])
    }
  }

  for (let level=0; level<4; level++) {
    const r=radii[level], y=heights[level], t=heights[level+1]
    const inner=level===3 ? 3.46 : 3
    const rim=[[r,t]]
    if (level===3) {
      for(let i=1; i<20; i++) rim.push([r-i*r/10,t-0.06-rand()*0.24])
    }
    panel([0x9c886e,0xb29c7e,0xb29b7d,0x75695c][level],
      [[-r,y],[r,y],...rim,[-r,t]],openings[level],r,inner,true)
    // Alternating headers and stretchers along the corner chains.
    const n=Math.round((t-y)/0.44), h=(t-y-0.28)/n
    for (const sign of [-1,1]) for(let i=0; i<n; i++) {
      const w=0.59+0.34*((i+side+(sign>0?1:0))%2)+0.1*rand()
      course(sign<0?-r:r-w,y+i*h+0.014,w,h-0.026,r+0.046,stone())
    }

    // Beveled string courses continue around all four faces. The top of
    // each returns to the inset face of the next, slightly smaller stage.
    if (level<3) {
      const ledge=[[r,t-0.28],[r+0.16,t-0.19],[r+0.16,t-0.045],[radii[level+1],t]]
      for(let i=1; i<ledge.length; i++) {
        const [l,b]=ledge[i-1], [u,a]=ledge[i]
        const color=[0,0x655242,0x826e57,cut][i]
        if (side===2) {
          face(color,[[-l,b,l],[-2.45,b,l],[-2.45,a,u],[-u,a,u]])
          face(color,[[-0.37,b,l],[l,b,l],[u,a,u],[-0.37,a,u]])
        } else face(color,[[-l,b,l],[l,b,l],[u,a,u],[-u,a,u]])
      }
    }
  }

  // Remains of a shallow brick fan over the opening towards the plaza.
  if (side===1) {
    arch(0,5.78,1.32,0.22,0.36,4.86,15)
    for(let i=-9; i<=9; i++) {
      const l=i-0.5,r=i+0.5
      face(brick,[[l*0.14,6.42,4.86],[r*0.14,6.42,4.86],
        [r*0.205,7.04,4.86],[l*0.205,7.04,4.86]],0.64+rand()*0.55)
    }
    for (const sign of [-1,1]) for(let i=0;i<3;i++) {
      course(sign*2.52-0.1,i*0.99+3.15,0.21,0.2,4.85,core)
    }
  }
  if (side===3) {
    arch(0,3.11,2.98,2.98,0.41,4.86,32)
    for(const x of [-3.31,2.98]) course(x,0.13,0.33,3,4.86,brick)
    course(-0.69,8.11,1.38,0.33,4.86,brick)
    arch(0,13.07,0.395,0.32,0.31,4.75,9)
  }
  for (const level of side===2?[]:side===3?[2]:[1,2]) {
    const z=radii[level]+0.064, [hole]=openings[level]
    const y=hole[0][1], t=hole[2][1]
    for (const sign of [-1,1]) {
      for(let j=0; j<7; j++) course(sign<0?-1.18:0.825,y+j*(t-y)/7,0.355,(t-y)/7,z,stone())
    }
    lintel(t,z)
    course(-1.17,y-0.18,2.34,0.18,z,cut)
  }
  for (const x of bays) {
    arch(x,26.17,0.77,0.77,0.39,4.536,10,cut)
    for (const sign of [-1,1]) {
      const u=x+sign*0.948
      course(u-0.17,23.28,0.34,2.89,4.53,cut)
      g.block(0xa48e73,u,26.02,4.52,0.49,0.19,0.2)
    }
    g.block(metal,x,25.95,4,1.56,0.072,0.08)
  }
}

// A lightweight suggestion of the modern steel lookout. Alternate direction
// and side at each landing. An inset canopy sits below the broken crown.
function lookout({block,face}) {
  block(0x776d5d,0,27.88,0,7,0.22,7)
  for (const x of [-2.75,0,2.75]) block(metal,x,27.61,0,0.15,0.27,6.96)
  // The eastern portal receives the 1 m landing from cathedral.js.
  // Turn south inside the doorway to join the first return of the stair.
  block(timber,3.09,0.82,-0.76,3.36,0.18,1.68)
  block(timber,2.14,0.82,1.47,1.46,0.18,2.78)
  const rise=(23.28-1)/14
  for(const x of [-1.33,1.33]) for(const z of [-1.57,1.57])
    block(metal,x,0,z,0.14,24.25,0.14)
  for(let i=0;i<14;i++) {
    const s=i%2?1:-1, x=s*0.73, y=0.85+i*rise
    block(metal,0,y+0.01,-s*2.2,2.82,0.14,1.34)
    const stringer=(u,b,h,color)=>{
      const a=[u,y+b,-s*1.57], c=[u,y+b+rise,s*1.57]
      const p=[a,c,[u,c[1]+h,c[2]],[u,a[1]+h,a[2]]]
      face(color,p)
      face(color,p.reverse())
    }
    for(const u of [x-0.58,x+0.58]) {
      stringer(u,0,0.22,metal)
      stringer(u,1.12,0.08,metal)
    }
    for(let j=0;j<10;j++) {
      const z=s*(j-4.5)*0.314, top=y+(j+1)*rise/10+0.12
      face(timber,[[x-0.6,top,z+0.16],[x+0.6,top,z+0.16],
        [x+0.6,top,z-0.16],[x-0.6,top,z-0.16]])
      const edge=z-s*0.157
      face(metal,[[x+s*0.6,top-0.06,edge],[x-s*0.6,top-0.06,edge],
        [x-s*0.6,top,edge],[x+s*0.6,top,edge]])
    }
  }
  for(const s of [-1,1]) {
    block(timber,s*2.33,23.02,0,1.86,0.26,6.52)
    block(timber,0,23.02,s*2.42,2.8,0.26,1.68)
    block(metal,s*1.33,24.18,0,0.09,0.085,3.2)
    const exit=s===1
    block(metal,exit?-0.68:0,24.18,s*1.57,exit?1.32:2.65,0.085,0.09)
    // Slender rail recessed behind the belfry openings.
    block(metal,0,24.33,s*3.18,6.43,0.06,0.06)
    block(metal,s*3.18,24.33,0,0.06,0.06,6.43)
    for(const x of [-3.18,0,3.18]) block(metal,x,23.25,s*3.18,0.06,1.09,0.06)
  }
}

export function tower(g) {
  const origin=[cx,cz]
  const axes=[[cx+1,cz],[cx,cz+1],[cx-1,cz],[cx,cz-1]]
  axes.forEach((end,i)=>g.along(origin,end,()=>elevation(g,i)))
  g.along(origin,axes[0],()=>lookout(g))
}
