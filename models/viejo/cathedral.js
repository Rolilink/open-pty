import {opening, cut, brick, core} from './masonry.js'

// North is at the entrance. The masonry of the nave is almost all gone
// on the east side, but a tall three-window screen survives to the west.
export function cathedral(g) {
  const {block,ruin,along,face}=g
  const paving=0xbda68a
  // The protected paved nave, lateral chapels and raised sanctuary.
  block(paving,13.48,0,-28.23,19.48,0.32,47.62)
  block(0xb39a7c,0.37,0,-15.18,6.74,0.31,12.3)
  block(paving,26.6,0,-17.05,6.76,0.32,8.98)
  block(0xa68e73,13.45,0,-0.41,9.35,0.69,7.7)
  block(0xbba384,13.45,0,-4.57,9.35,0.46,0.6)
  block(0xc5b094,13.45,0,-4.19,9.35,0.58,0.38)
  // Keep the joints subtle at city scale.
  for (let i=1;i<16;i++) {
    const z=-52.04+i*2.975
    face(0xa78e72,[[3.74,0.327,z+0.03],[23.22,0.327,z+0.03],
      [23.22,0.327,z-0.03],[3.74,0.327,z-0.03]])
  }

  // Broken return walls flanking the 4.5 m entrance.
  ruin([3.15,-52.55],[10.38,-52.64],1.28,[6.9,5.9,3.2,2.5,2.98,4.55,4.1,1.98])
  ruin([14.92,-52.69],[23.08,-52.54],1.15,[1.48,3.1,5.36,4.27,2.5,2.02,1.68,1.96])

  const west=[3.13,-52.56], end=[3.42,-23.18]
  const bays=[[8.68,4.52,1.65,7.19],[15.82,4.33,1.72,7.4],[23.33,4.06,1.97,8.04]]
  ruin(west,end,1.24,[7.07,8.01,8.52,8.66,8.55,8.94,8.86,8.99,9.05,8.78,8.85],
    bays.map(b=>opening(...b)),0x9d8c74)
  along(west,end,()=>{
    // Exposed brick jambs, timber heads and the remains of the plaster
    // on the inside of the wall. The jambs widen towards the last bay.
    for (const [x,y,w,t] of bays) {
      for (const s of [-1,1]) {
        // Recess the lining into the opening by 35 mm, avoiding
        // coplanar faces with the cut through the wall.
        block(brick,x+s*(w/2+0.105),y,-0.02,0.28,t-y,1.33)
        block(cut,x+s*(w/2+0.24),y-0.15,-0.66,0.21,t-y+0.26,0.1)
      }
      block(core,x,t-0.035,0,w+0.72,0.305,1.37)
      block(0xb69d7d,x,y-0.18,0,w+0.5,0.215,1.36)
    }
    block(0xa76e50,28.83,0,0,0.51,8.48,1.35)
    block(0x9c8264,28.86,0,0,0.88,1.09,1.59)
  })

  // Low east wall and surviving turns around the chapel of La Concepción.
  ruin([23.02,-52.54],[23.91,-22.01],1.27,[1.9,1.34,1.53,1.1,1.19,1.36,1.5,1.67,2.45])
  ruin([23.91,-22.01],[30.46,-21.86],1.26,[2.37,3.59,2.38,1.61,1.37])
  ruin([30.46,-21.86],[30.66,-6.5],1.27,[1.41,1.68,2.25,1.82,1.17,3.08,4.24,2.12,2.45])
  ruin([30.66,-6.5],[23.78,-6.48],1.24,[2.36,1.94,1.21,1.42,3.4,4.81])
  ruin([23.78,-6.48],[23.8,-13.1],1.05,[4.76,5.38,4.55,2.41,1.7])
  ruin([23.8,-13.1],[27.46,-12.96],0.97,[1.71,2.05,1.68,0.96])

  // Las Ánimas and the tower stair enclosure. The gap on the plaza side
  // is a real passage. The high return is visible behind the lookout.
  ruin([2.25,-21.93],[-3.6,-21.86],1.25,[1.51,1.14,1.32,1.99,2.46,2.07])
  ruin([-3.6,-21.86],[-3.65,-16.48],1.14,[2.05,1.72,1.28,1.16])
  ruin([-3.69,-13.26],[-3.72,-4.93],1.3,[1.46,2.91,5.13,6.67,7.83,8.04,8.21],
    [opening(5.69,3.62,1.58,6.16)])
  ruin([-3.72,-9.05],[3.26,-9.13],1.38,[7.49,7.79,7.88,8.08,7.84,7.99],
    [opening(3.64,3.41,1.69,6.38)])
  block(0x985944,-0.08,6.345,-9.11,2.41,0.34,1.52)
  ruin([3.26,-9.13],[3.31,-4.95],1.26,[7.86,8.51,8.34,8.62],
    [opening(2.08,0.27,1.2,2.57,0.51,8)])

  // Remnants at the east side of the presbytery and at the springing of
  // the lost chancel arch. The saddle on the west side meets the tower.
  ruin([23.7,-4.92],[18.46,-4.91],1.24,[1.8,3.96,3.37,5.16,5.66])
  ruin([18.46,-4.91],[18.53,2.81],1.36,[5.78,5.36,3.44,2.15,1.06,1.35])
  ruin([8.48,-4.87],[4.01,-4.94],1.22,[3.17,5.09,5.55,6.94,7.53])
  ruin([4.02,4.36],[16.35,4.27],1.42,[8.52,8.22,8.18,8.05,7.91,7.87,7.77,7.55,6.12,4.49,2.41],
    [opening(3.38,3.78,1.69,6.26)])
  block(brick,7.4,6.225,4.33,2.46,0.32,1.57)
  // Battered masonry at the junction with the bell tower.
  along([4.01,4.32],[4.02,5.32],()=>{
    g.panel(0xb3a28a,[[-0.58,0],[2.1,0],[1.95,2.16],[0.62,8.65],[-0.58,8.65]],[],0.64,-0.64)
  })

  // Modern walkway clears the western stub and rises above the steps.
  along([14.25,-10.1],[7.65,-1.25],length=>{
    for(const s of [-1,1]) {
      const z=0.85*s
      for(const y of [0,0.93]) {
        g.panel(0x715a46,[[0,0.27+y],[length,0.92+y],[length,1+y],[0,0.35+y]],[],z+0.05,z-0.05)
      }
      for(let j=0;j<=5;j++) block(0x69594c,length*j/5,0.27+0.65*j/5,z,0.07,1,0.07)
    }
    for (let i=1;i<5;i++) block(core,length*i/5,0,0,0.12,0.30+0.65*i/5,1.56)
    g.panel(0x996f4e,[[0,0.25],[length,0.9],[length,1],[0,0.35]],[],0.85,-0.85)
  })
  // Miter the landing at the end of the inclined deck.
  const dx=0.85*8.85/Math.hypot(8.85,6.6), dz=dx*6.6/8.85
  const deck=[[3.99,1,0.2],[7.65+dx,1,0.2],[7.65+dx,1,-1.25+dz],
    [7.65-dx,1,-1.25-dz],[3.99,1,-1.25-dz]]
  face(0x956c4b,deck)
  for(let i=0;i<deck.length;i++) {
    const a=deck[i], b=deck[(i+1)%deck.length]
    face(core,[[a[0],0,a[2]],[b[0],0,b[2]],b,a])
  }
}

export function cabildo({ruin}) {
  // Roofless municipal rooms, their shared partition and fragmentary
  // enclosure beyond the yard. Keep the passage behind the church open.
  ruin([3.96,6.25],[5.14,22.02],1.25,[5.86,5.24,4.09,4.89,4.01,2.42,1.36,2.71,3.52])
  ruin([4.06,6.58],[16.12,6.52],1.09,[5.65,6.1,5.42,3.55,3.17,2.24,1.58])
  ruin([5.14,22.02],[10.36,22.04],1.06,[3.51,2.47,1.69,1.1,1.7])
  ruin([10.36,22.04],[10.1,14.64],1.01,[1.7,1.09,1.38,2.12,1.66])
  ruin([10.36,22.04],[12.42,22.04],1.08,[1.56,0.88,0.76])
  ruin([14.32,22.04],[16.12,21.98],1.08,[1.1,1.37,1.45])
  ruin([16.12,21.98],[16.12,6.52],1.04,[1.39,1.01,0.72,0.95,0.68,2.18,1.77])
  ruin([27.28,5.2],[28.13,14.73],1.07,[2.39,3.38,4.76,2.77,1.74,1.17])
  ruin([39.81,12.34],[39.57,19.16],1.12,[1.94,2.65,2.18,1.04])
  ruin([39.57,19.16],[33.54,19.89],1.11,[1.06,0.89,0.72,1.21])
}
