import { masonry } from './geometry.js'

// Villa Zaita. Site coordinates in metres, positive z along Line 1 towards
// San Isidro. OSM contributors, ODbL 1.0. See station.md for provenance.
const yaw = 25.82597058
const rail = 12, soffit = rail-1.6, platform = rail+1, landing = 6.65
const silver = 0xc5cbd0, steel = 0x52606c, zinc = 0x929ea8, sky = 0x7ab3cf
const wall = 0xf2f1eb, concrete = 0xb5b4b0, shade = 0x888e91, dark = 0x333e47
const ways = [1286623293,1504672443,1504672444]
const paths = [1256145008,1264593405,1264593407]
const osm = 'https://www.openstreetmap.org/'
const commons = 'https://commons.wikimedia.org/wiki/File:'
const sources = [
  osm+'node/13185756254',
  ...[...ways,...paths,684889029,1434636885].map(id=>osm+'way/'+id),
  commons+'Estaci%C3%B3n_Villa_Zaita_L1_-_2026.jpg',
  commons+'Estaci%C3%B3n_Villa_Zaita_L1_-_2026_%28Andenes%29.jpg',
  commons+'Estaci%C3%B3n_Villa_Zaita_L1_-_2024_%28Andenes%29.jpg',
  commons+'Parte_Interior_de_la_Estaci%C3%B3n_del_Metro_de_Panam%C3%A1_de_Villa_Zaita.jpg',
  'https://es.wikipedia.org/wiki/Villa_Zaita_%28estaci%C3%B3n%29'
]

// Square-section member. The end faces lie inside the adjoining members.
function member(T,g,color,a,b,size) {
  const p = new T.Vector3(...a), q = new T.Vector3(...b)
  const d = q.clone().sub(p).normalize()
  const u = new T.Vector3(0,Math.abs(d.y)<0.95?1:0,Math.abs(d.y)<0.95?0:1)
    .cross(d).normalize().multiplyScalar(size/2)
  const v = d.clone().cross(u)
  const offsets = [u.clone().add(v),v.clone().sub(u),u.clone().add(v).negate(),u.clone().sub(v)]
  const ends = point=>offsets.map(o=>point.clone().add(o).toArray())
  const front = ends(p), back = ends(q)
  for (let i=0;i<4;i++) {
    const j=(i+1)%4
    g.face(color,front[i],front[j],back[j],back[i])
  }
}

function canopy(T,g) {
  // Angular sections of the vault, cut back at each end. The upper outline
  // follows the station way. The lower metal skirts stop short of the portals.
  const ribs = [[0,53.3],[9,53.3],[20,52.6],[31,51.1],[43,48.7],
    [54,46.2],[66,43.3],[78,40.3],[90,36.8],[103,33],[115,29],[126,24],[134,19]]
  const arc = (angle,z,inset=0)=>{
    const a=angle*Math.PI/180
    return [(17.74-inset)*Math.sin(a),13.95+(8.65-inset)*Math.cos(a),z]
  }
  for (const side of [-1,1]) {
    for (let i=1;i<ribs.length;i++) {
      const [t,l]=ribs[i-1], [u,m]=ribs[i]
      const a=side*t,b=side*u
      const color = i===1 ? 0xb6dce5 : i===7||i===8 ? sky : i<7 ? silver : zinc
      const panel=[arc(a,-l),arc(a,l),arc(b,m),arc(b,-m)]
      if (side<0) panel.reverse()
      g.face(color,...panel)
      g.face(i===1||color===sky ? color : shade,...panel.reverse())
      // Shallow seams catch light on the long glazed and metal bands.
      if (i===1 || i>=7) {
        const spacing = i===1 ? 4 : 2
        for (let z=-Math.floor(m/spacing)*spacing;z<=m;z+=spacing) {
          const seam=[arc(a,z,-0.05),arc(a,z+0.082,-0.05),arc(b,z+0.082,-0.05),arc(b,z,-0.05)]
          g.face(i<9?0x628296:0x727d86,...(side<0?seam.reverse():seam))
        }
      }
      for (const end of [-1,1]) {
        member(T,g,steel,arc(a,l*end),arc(b,m*end),0.22)
      }
      if ([1,6,8,12].includes(i)) member(T,g,steel,arc(b,-m),arc(b,m),0.18)
    }
  }
  // Open steel frames under the skylight. Keep the central train envelope clear.
  for (const z of [-46,-24,0,24,46]) {
    const count = Math.abs(z)===46 ? 5 : 7
    for (const side of [-1,1]) {
      for (let i=1;i<=count;i++) {
        const a=side*ribs[i-1][0], b=side*ribs[i][0]
        member(T,g,wall,arc(a,z,0.2),arc(b,z,0.2),0.18)
        member(T,g,steel,arc(a,z,1.15),arc(b,z,1.15),0.15)
        member(T,g,zinc,arc(a,z,i%2?0.2:1.15),arc(b,z,i%2?1.15:0.2),0.12)
      }
      const foot=[side*9.55,platform,z]
      member(T,g,silver,foot,arc(side*43,z,0.24),0.45)
      member(T,g,silver,foot,arc(side*20,z,0.24),0.32)
    }
  }
}

function stationBody(g) {
  // Station supports only. The viewer supplies two 3.35 m guideways and
  // suppresses its own piers through the station.
  for (const z of [-44,-22,0,22,44]) {
    for (const x of [-7.85,7.85]) g.column(concrete,x,0,z,1.04,5.85,1.04,10)
    g.block(shade,0,5.6,z,20.4,0.59,1.96)
  }
  g.block(concrete,0,5.95,0,20.3,landing-5.95,91)
  g.block(wall,0,landing,0,19.95,soffit-landing,90.8)
  for (const z of [-46,46]) g.block(concrete,0,soffit-0.72,z,19.95,0.72,2)
  // Only the north and east returns are visible in the facade reference.
  g.turn(0,-45.4,180,()=>{
    for (const x of [-8,-5.65,5.65,8]) {
      g.panel(dark,x,7.1,0.035,1.94,2.23)
      for (let i=1;i<=5;i++) g.panel(zinc,x,7.1+i*0.36,0.075,1.94,0.06)
    }
  })
  g.turn(9.98,0,90,()=>{
    for (const x of [36.8,38.9,41]) g.panel(dark,x,7.12,0.04,1.6,1.6)
  })
  for (const side of [-1,1]) {
    // The track centres diverge slightly through the stop. Clear their
    // outermost slab edges on each side with separate platform offsets.
    const inner=side<0 ? 5.42 : 5.0
    const width=10.6-inner
    g.block(concrete,side*(inner+width/2),soffit,0,width,platform-soffit,94)
    g.block(0xf6b832,side*(inner+0.27),platform,0,0.54,0.045,93.95)
    g.block(steel,side*10.49,platform,side>0?3:0,0.15,1.08,side>0?88:94)
  }
}

// The exterior view shows a stair under the returning skirt on the
// northeast side. Only model the visible run and its two landings.
function platformStair(T,g) {
  g.block(steel,11.52,platform-0.43,-43.5,2.84,0.43,5)
  g.block(steel,11.52,landing-0.45,-26.5,3.18,0.45,5)
  for (let i=0;i<32;i++) {
    const y=landing+(platform-landing)*(i+1)/32
    g.block(zinc,11.52,y-0.35,-29-(i+0.5)*12/32,2.46,0.35,12/32)
  }
  for (const x of [10.3,12.74]) {
    member(T,g,steel,[x,landing,-29],[x,platform,-41],0.3)
    member(T,g,steel,[x,landing+1,-29],[x,platform+1,-41],0.12)
    for(let j=0;j<=6;j++) g.block(steel,x,landing+(platform-landing)*j/6,-29-2*j,0.11,1.04,0.11)
  }
}

// Mapped west connections w1504672443/4. Keep the service lane underneath
// open. The adjacent terminal building is left to the generic city layer.
function westLinks(T,g) {
  const outlines = [
    [[-37.55,41.98],[-16.97,41.91],[-17.79,31.94],[-27.49,31.9],[-27.5,11.5],
      [-35.6,11.46],[-35.59,31.52],[-37.5,31.51]],
    [[-37.34,-9.88],[-17.73,-9.7],[-17.81,10.83],[-37.42,10.66]]
  ]
  for (const loop of outlines) {
    const path=loop.map(([x,z])=>new T.Vector2(x,z))
    if (!T.ShapeUtils.isClockWise(path)) path.reverse()
    const upper=path.map(p=>[p.x,landing,p.y]), lower=path.map(p=>[p.x,5.94,p.y])
    for (const [a,b,c] of T.ShapeUtils.triangulateShape(path,[])) {
      g.face(concrete,upper[c],upper[b],upper[a])
      g.face(shade,lower[a],lower[b],lower[c])
    }
    for (let i=0;i<path.length;i++) {
      const j=(i+1)%path.length
      g.face(zinc,lower[i],lower[j],upper[j],upper[i])
    }
  }
  for (const [z,w] of [[0.5,19.9],[36.9,9.7]]) {
    g.block(concrete,-14,5.95,z,8.1,0.7,w)
    for (const x of [-25,-15]) g.column(shade,x,0,z,0.72,5.97)
  }
}

function access(T,g) {
  // The endpoints are local projections of the OSM junctions. Both stair
  // ways rise southwards into the same covered crossing.
  function along(a,b,draw) {
    const dx=b[0]-a[0], dz=b[1]-a[1]
    g.turn(a[0],a[1],Math.atan2(dx,dz)*180/Math.PI,()=>draw(Math.hypot(dx,dz)))
  }
  const near=[11.86,36.72], far=[55.9,37.43]
  along(near,far,length=>{
    g.block(concrete,0,landing-0.6,length/2,3.82,0.6,length+3.8)
    g.block(zinc,0,landing+3.05,length/2,4.18,0.28,length+3.8)
    // With the local +Z axis pointing east, both stairs enter on -X.
    for (const x of [-1.78,1.78]) {
      const run=x<0 ? length-3.4 : length+3.8
      g.block(steel,x,landing,length/2,0.18,1.08,run)
      for(let i=0;i<=10;i++) {
        const z=length/2+run*(i/10-0.5)
        g.block(steel,x,landing,z,0.15,3.06,0.15)
        if(i<10) member(T,g,steel,[x,landing+(i%2?1:3),z],
          [x,landing+(i%2?3:1),z+run/10],0.13)
      }
    }
    // Supports outside both mapped Transístmica carriageways.
    for (const z of [3,18.65,length-4]) g.column(concrete,0,0,z,0.64,landing-0.58)
  })
  for(const [foot,end] of [[[12.22,2.96],near],[[56.25,5.34],far]]) {
    along(foot,end,length=>{
      const run=length-1.9
      // Schematic treads and intermediate rest, no inferred room layout.
      const count=36, gap=2, step=(run-gap)/count, rise=landing/count
      const zAt=i=>step*i+(i>=count/2?gap:0)
      for(let i=0;i<count;i++) {
        const z=zAt(i), next=zAt(i+1)
        g.block(concrete,0,Math.max(0,i*rise-0.26),(z+next)/2,2.94,
          (i+1)*rise-Math.max(0,i*rise-0.26),next-z)
      }
      for (const z of [run*0.5,run-0.38]) g.column(shade,0,0,z,0.49,z===run*0.5?landing/2:landing-0.12)
      for (const side of [-1,1]) {
        const x=side*1.36
        for (let j=0;j<=6;j++) g.block(steel,x,j*landing/6,j*run/6,0.12,2.85,0.12)
        member(T,g,steel,[x,1,0],[x,landing+1,run],0.12)
        member(T,g,zinc,[x,0.18,0],[x,landing+0.18,run],0.32)
      }
      const base=[[-1.6,2.8,0],[-1.6,landing+2.8,run],[1.6,landing+2.8,run],[1.6,2.8,0]]
      const top=base.map(([x,y,z])=>[x,y+0.26,z])
      g.face(zinc,...top)
      for(let i=0;i<4;i++) {
        const j=(i+1)%4
        g.face(steel,base[i],base[j],top[j],top[i])
      }
      g.face(shade,...base.reverse())
    })
  }
}

export function build(THREE) {
  const g=masonry(THREE,yaw)
  stationBody(g)
  platformStair(THREE,g)
  westLinks(THREE,g)
  access(THREE,g)
  canopy(THREE,g)
  const name='Villa Zaita'
  const object=g.finish(name)
  const heightM=Math.round(object.children[0].geometry.boundingBox.max.y*100)/100
  return [{name,lat:9.079829625,lon:-79.527197525,object,heightM,
    heightBasis:'Model estimate',replaces:ways.map(id=>'w'+id),
    replacesFootways:[...paths],sources:[...sources]}]
}
