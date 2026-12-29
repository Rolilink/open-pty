// Original tree geometry and code contributed by Sol for Open PTY, CC0 1.0.
// https://creativecommons.org/publicdomain/zero/1.0/
// Mapped positions © OpenStreetMap contributors, ODbL 1.0.
// Geofabrik Panama 2026-12-26, pinned in SOURCES.md.
export const mexicoTreeOwner = 384052614

// OSM node, mapped [x,z], crown underside, radius, depth, flare radius,
// foliage palette, crown displacement [x,z], optional display [x,z].
// Form, dimensions and tropical broadleaf likeness are illustrative estimates.
// The crown on 4539 leans away from w1572489197. Keep 4544 narrow in the
// hospital gap. The three display stations clear the Calle 33 verge and
// the nominal México pavements, respectively.
export const mexicoTrees = [
  [6545724536,[-1589.3531,271.6914],5.85,3.45,4.30,.32,0,[.22,.10]],
  [6545724537,[-1584.5915,262.9871],5.85,3.10,3.75,.29,1,[-.20,.25]],
  [6545724538,[-1544.9814,254.0947],5.85,2.48,3.05,.19,2,[.28,-.40],[-1546.0128,255.9354]],
  [6545724539,[-1562.8840,252.7454],3.15,1.48,2.45,.22,0,[.65,-1.12]],
  [6545724540,[-1491.4384,206.2156],3.65,2.65,3.85,.31,1,[.10,.30]],
  [6545724541,[-1500.3458,201.2385],3.20,2.28,3.05,.26,2,[-.28,.10]],
  [6545724542,[-1494.1986,170.9670],2.85,2.46,3.50,.29,0,[.37,.35]],
  [6545724543,[-1481.9373,175.3136],3.05,2.04,2.60,.22,1,[-.47,.20]],
  [6545724544,[-1456.3480,185.2677],3.55,1.92,3.30,.25,2,[-.11,.15]],
  [6545724545,[-1519.7879,151.0588],5.85,3.30,4.25,.32,1,[.22,-.18]],
  [6545724546,[-1514.8174,142.1555],5.85,3.15,3.85,.28,0,[.16,.34]],
  [6545724547,[-1502.5671,121.3735],5.85,3.30,4.10,.27,2,[-.18,.23]],
  [6545724548,[-1509.3741,133.4622],5.85,3.55,4.20,.29,1,[-.26,-.16]],
  [6545724549,[-1498.0914,113.8416],5.85,3.05,3.75,.22,0,[.28,.15],[-1498.2492,113.7550]],
  [6545724550,[-1493.4178,105.5244],5.85,3.35,4.10,.22,2,[-.17,-.28],[-1493.6282,105.4089]]
]

const bark = [0x634936,0x755642,0x83644d,0x694f3b,0x8b7055]
const leaves = [
  [0x314c2b,0x3e5c34,0x486c39,0x557c41,0x668649,0x769450],
  [0x234c36,0x2f5e40,0x396d48,0x4d7c50,0x5a8a57,0x739b61],
  [0x3d512a,0x4e6632,0x5e7637,0x718645,0x82954c,0x93a559]
]
const turn = 2*Math.PI

function wood(batch,rings) {
  for(let r=1;r<rings.length;r++) {
    for(let i=0;i<rings[r].length;i++) {
      const j=(i+1)%rings[r].length
      batch.tint(bark[i%bark.length])
      batch.quad(rings[r-1][i],rings[r][i],rings[r][j],rings[r-1][j])
    }
  }
}

function tuft(batch,[x,y,z],radius,depth,sides,colors,random) {
  const angle=random()*turn
  const ring=(rise,spread,twist)=>Array.from({length:sides},(_,i)=>{
    const a=angle+turn*i/sides+twist
    const r=radius*spread*(.81+.19*random())
    return [x+r*Math.cos(a),y+depth*(rise+.08*(random()-.5)),z+r*Math.sin(a)]
  })
  const lower=ring(-.36,.78,0), upper=ring(.12,1,.22), shoulder=ring(.63,.64,.41)
  const bottom=[x,y-depth*.77,z], top=[x+radius*.12,y+depth*.91,z-radius*.09]
  for(let i=0;i<sides;i++) {
    const j=(i+1)%sides
    const shade=Math.floor(3*random())
    batch.tint(colors[shade])
    batch.triangle(bottom,lower[i],lower[j])
    batch.triangle(lower[i],upper[i],upper[j])
    batch.tint(colors[shade+1])
    batch.triangle(lower[i],upper[j],lower[j])
    batch.triangle(upper[i],shoulder[i],upper[j])
    batch.tint(colors[shade+2])
    batch.triangle(upper[j],shoulder[i],shoulder[j])
    batch.tint(colors[shade+3])
    batch.triangle(shoulder[i],top,shoulder[j])
  }
}

export function mexicoTree(batch,ground,[id,mapped,underside,radius,depth,flare,palette,lean,display=mapped]) {
  const [x,z]=display, y=ground(x,z)
  let seed=id>>>0
  const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const rotation=random()*turn
  const center=(factor,rise)=>[x+factor*lean[0],y+rise,z+factor*lean[1]]
  const ring=([u,h,v],size,sides,roots=false)=>{
    return Array.from({length:sides},(_,i)=>{
      const a=rotation+i*turn/sides
      const r=size*(i%2?.83:1)
      const p=[u+r*Math.cos(a),h,v+r*Math.sin(a)]
      if(roots) p[1]=ground(p[0],p[2])
      return p
    })
  }
  const fork=center(.10,underside-.24)
  wood(batch,[
    ring(center(0,0),flare,8,true),
    ring(center(0,.44),flare*.66,8),
    ring(center(0,underside*.53),flare*.56,8),
    ring(fork,flare*.44,8),
    ring(center(.81,underside+depth*.42),flare*.15,8)
  ])

  const crown=center(1,underside)
  const colors=leaves[palette]
  const lobeCount=5+id%2
  for(let i=0;i<lobeCount;i++) {
    const a=rotation+(i+.22*random())*turn/lobeCount
    const spread=radius*(.41+.105*random())
    const rise=depth*(.27+.18*random())
    const tip=[crown[0]+Math.cos(a)*spread,crown[1]+rise,crown[2]+Math.sin(a)*spread]
    const joint=tip.map((value,k)=>fork[k]+(value-fork[k])*.54)
    wood(batch,[ring(fork,flare*.25,5),ring(joint,flare*.16,5),ring(tip,flare*.06,5)])
    tuft(batch,tip,radius*(.38+.08*random()),depth*.36,7,colors,random)
    // Small shaded clusters break up the silhouette and the lit crown.
    for(let j=0;j<3;j++) {
      const b=a+j*2.25+.36*random()
      const cluster=[tip[0]+radius*.26*Math.cos(b),
        tip[1]+depth*(.04+.31*random()),tip[2]+radius*.26*Math.sin(b)]
      tuft(batch,cluster,radius*(.13+.095*random()),depth*.19,5,colors,random)
    }
  }
  tuft(batch,center(1,underside+depth*.69),radius*.52,depth*.34,8,colors,random)
}
