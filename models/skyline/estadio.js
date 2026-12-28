// E1, Juan Díaz. © OpenStreetMap contributors, ODbL 1.0. See estadio.md
// for map measurements, credits, assumed heights and camera positions.
const name = 'Estadio Rommel Fernández Gutiérrez'
const sources = [
  'https://www.openstreetmap.org/relation/9080390',
  'https://www.openstreetmap.org/way/180003519',
  'https://www.openstreetmap.org/way/665906202',
  'https://www.openstreetmap.org/relation/9080391',
  'https://www.openstreetmap.org/way/611769937',
  'https://es.wikipedia.org/wiki/Estadio_Rommel_Fern%C3%A1ndez',
  // Virpana, CC0 1.0. 123Hollic, CC BY-SA 4.0. Observation only.
  ...['Estadio_Rommel_Fernández_Gutiérrez_2025',
    'Estadio_Rommel_Fernández_Gutiérrez_en_Ciudad_de_Panamá',
    'Entrada_Estadio_Rommel_Fernández_noche_2024', 'Estadio_Rommel_Fernández_2024',
    'Estadio_Rommel_Fernández_Septiembre_2021', 'Estadio_Rommel_Fernández_al_atardecer_2021',
    'Estadio_Rommel_Fernández_Day'].map(file =>
    'https://commons.wikimedia.org/wiki/File:' + encodeURIComponent(file) + '.jpg'),
]

const white = 0xf3f4eb, steel = 0x687280, slate = 0x404852, charcoal = 0x232934
const concrete = 0xb8b5ad, silver = 0xc5cbd1, glass = 0x47606b, red = 0xbd2332
const pi = Math.PI, rad = pi/180

// One hard-edged, indexed draw. The local long axis points slightly east
// of true north. Bake the yaw so the returned group stays at identity.
function builder(T) {
  const xyz = [], rgb = [], indices = [], palette = new Map()
  function face(color,...points) {
    if (!palette.has(color)) palette.set(color,new T.Color(color).toArray())
    const start = xyz.length/3
    for (const p of points) {
      xyz.push(...p)
      rgb.push(...palette.get(color))
    }
    for (let i = 2; i < points.length; i++) indices.push(start,start+i-1,start+i)
  }
  function box(color,x,y,z,w,h,d) {
    const a = x-w/2, b = x+w/2, c = z-d/2, e = z+d/2, t = y+h
    face(color,[a,t,c],[a,t,e],[b,t,e],[b,t,c])
    face(color,[a,y,c],[a,t,c],[b,t,c],[b,y,c])
    face(color,[b,y,e],[b,t,e],[a,t,e],[a,y,e])
    face(color,[a,y,e],[a,t,e],[a,t,c],[a,y,c])
    face(color,[b,y,c],[b,t,c],[b,t,e],[b,y,e])
    if (y > 0) face(color,[a,y,c],[b,y,c],[b,y,e],[a,y,e])
  }
  function beam(color,a,b,width) {
    const axis = new T.Vector3().fromArray(b).sub(new T.Vector3().fromArray(a)).normalize()
    const u = new T.Vector3(0,1,0)
    if (Math.abs(axis.y) > 0.98) u.set(1,0,0)
    u.cross(axis).setLength(width/2)
    const v = axis.clone().cross(u)
    const ring = p => [[1,-1],[1,1],[-1,1],[-1,-1]].map(([s,t]) =>
      new T.Vector3().fromArray(p).addScaledVector(u,s).addScaledVector(v,t).toArray())
    const m = ring(a), n = ring(b)
    for (let i = 0; i < 4; i++) face(color,m[i],m[(i+1)%4],n[(i+1)%4],n[i])
  }
  function finish() {
    const g = new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
    g.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
    g.setIndex(indices)
    g.rotateY(-2.06*rad)
    g.computeVertexNormals()
    g.computeBoundingBox()
    g.computeBoundingSphere()
    const group = new T.Group()
    group.name = name
    const mesh = new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:0.8}))
    mesh.name = name+' · bowl and field'
    group.add(mesh)
    return group
  }
  return {face,box,beam,finish}
}

function field({face,box,beam}) {
  // Two semicircles linked by 82.6 m straights. Ring boundaries leave
  // the playing area free of underlying coplanar surfaces.
  const arc = (r,y) => {
    const points = []
    for (const sign of [1,-1]) for (let j = 0; j <= 24; j++) {
      const angle = j*pi/24
      points.push([sign*r*Math.cos(angle),y,sign*(41.3+r*Math.sin(angle))])
    }
    return points
  }
  function ring(r,s,y,color) {
    const a = arc(r,y), b = arc(s,y)
    for (let i = 0; i < a.length; i++) {
      const j = (i+1)%a.length
      face(color,a[i],a[j],b[j],b[i])
    }
  }
  // Grass, eight blue-grey lanes, concrete runoff.
  face(0x4b8b4a,...arc(37.4,0.26).reverse())
  ring(37.4,47.16,0.27,0x547887)
  for (let i = 0; i <= 8; i++) ring(37.36+1.22*i,37.45+1.22*i,0.3,0xc4d3d3)
  ring(47.16,59,0.26,0x8b8b85)
  function stripe(x,z,w,d,y=0.36,color=white) {
    face(color,[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2])
  }
  for (let i = 0; i < 14; i++)
    stripe(0,-48.75+7.5*i,68,7.5,0.31,i%2 ? 0x63a34b : 0x549341)
  const chalk = (x,z,r,a=0,b=2*pi,n=32) => {
    const p = (i,w) => [x+w*Math.cos(a+(b-a)*i/n),0.37,z+w*Math.sin(a+(b-a)*i/n)]
    for (let i = 0; i < n; i++)
      face(white,p(i,r-0.09),p(i+1,r-0.09),p(i+1,r+0.09),p(i,r+0.09))
  }
  stripe(0,0,68,0.18)
  stripe(0,0,0.38,0.38,0.38)
  chalk(0,0,9.15)
  for (const sign of [-1,1]) {
    stripe(sign*34,0,0.18,105)
    stripe(0,sign*52.5,68,0.18)
    for (const [width,depth] of [[40.32,16.5],[18.32,5.5]]) {
      stripe(0,sign*(52.5-depth),width,0.18)
      for (const side of [-1,1]) stripe(side*width/2,sign*(52.5-depth/2),0.18,depth)
    }
    stripe(0,sign*41.5,0.36,0.36)
    const a = -sign*pi/2, sweep = Math.acos(5.5/9.15)
    chalk(0,sign*41.5,9.15,a-sweep,a+sweep,14)
    for (const side of [-1,1]) {
      const x = side*3.66
      box(white,x,0.31,sign*52.5,0.15,2.44,0.15)
      beam(silver,[x,2.7,sign*52.5],[x,0.32,sign*54.6],0.085)
    }
    box(white,0,2.7,sign*52.5,7.47,0.15,0.15)
    for (let i = -7; i <= 7; i++)
      beam(0xe0e4d6,[i*0.5,2.7,sign*52.5],[i*0.5,0.32,sign*54.6],0.032)
    for (let i = 1; i <= 4; i++) {
      const y = 0.32+i*0.476, z = sign*(54.6-i*0.42)
      beam(0xe0e4d6,[-3.66,y,z],[3.66,y,z],0.032)
    }
    // Covered technical areas by the west touchline.
    box(slate,-36,0.31,sign*11,1.5,1.5,12)
    box(silver,-35.85,1.81,sign*11,1.9,0.18,12.2)
  }
}

// Sections progress clockwise, in two opposing halves. The rounded
// shoulders run out to ~89 m. The end stands step in at the four corners.
function stands({face,beam,box}) {
  const interpolate = (a,b,f) => (r,h) => {
    const p = a(r,h), q = b(r,h)
    return p.map((v,i) => v+(q[i]-v)*f)
  }
  function bay(a,b,side,i,sign) {
    // Inner to outer draws the top, bottom to top faces the pitch.
    const band = (tint,r,y,s,h,l=a,m=b) => face(tint,l(r,y),m(r,y),m(s,h),l(s,h))
    const narrow = !side || i%2 === 0
    const aisle = narrow ? interpolate(a,b,0.14) : a
    const portal = side && (i === -4 || i === 11)
    const tunnel = sign < 0 && side && (i === 3 || i === 4)
    const cut = i === 3 ? 0.69 : 0.31
    const edge = interpolate(a,b,cut)
    const first = tunnel && i === 4 ? edge : aisle
    const last = tunnel && i === 3 ? edge : b
    const seating = (r,y,rows,pitch,rise,lower) => {
      for (let j = 0; j < rows; j++) {
        const u = r+j*pitch, v = y+j*rise
        const gap = lower && (portal || tunnel) && j < 7
        const l = gap ? first : aisle, m = gap ? last : b
        const tint = (i+j)%3 === 0 ? 0xc9333b : 0xb72c38
        // A dark fascia below each seat course keeps rows legible at distance.
        if (gap && portal) continue
        band(j%4 === 0 ? 0x922333 : 0x9d2633,u,v,u,v+rise,l,m)
        band(tint,u,v+rise,u+pitch,v+rise,l,m)
        if (narrow && !gap) {
          band(0xb69246,u,v,u,v+rise,a,aisle)
          band(0xdcb153,u,v+rise,u+pitch,v+rise,a,aisle)
        }
      }
    }
    if (portal || tunnel) {
      const left = portal ? a : i === 3 ? edge : a
      const right = portal ? b : i === 3 ? b : edge
      band(slate,57,0.27,65,0.27,left,right)
      band(charcoal,65,0.27,65,4.8,left,right)
      band(slate,65,4.8,63.3,4.8,left,right)
      if (portal || i === 4)
        face(slate,right(57,1.88),right(63.3,5.28),right(65,4.8),right(65,0.27),right(57,0.27))
      if (portal || i === 3)
        face(slate,left(57,0.27),left(65,0.27),left(65,4.8),left(63.3,5.28),left(57,1.88))
      if (tunnel) band(concrete,57,0,57,1.35,i === 3 ? a : edge,i === 3 ? edge : b)
    } else {
      band(concrete,57,0,57,1.35)
      band(steel,56.94,1.12,56.94,1.33)
    }
    seating(57,1.35,14,0.9,0.49,true)
    band(concrete,69.6,8.21,71,8.21)
    band(white,71,8.21,71,8.72)
    band(glass,71,8.72,71,11.12)
    band(white,71,11.12,71,11.58)
    for (const f of [0,0.25,0.5,0.75]) {
      const post = interpolate(a,b,f)
      beam(silver,post(70.96,8.7),post(70.96,11.16),0.15)
    }
    if (!side) {
      band(silver,71,11.58,79.5,11.58)
      band(slate,79.5,11.58,79.5,0)
      band(silver,79.6,10.5,79.6,3.15)
      band(white,79.72,11.6,79.72,10.5)
      beam(concrete,a(79.4,0),a(79.4,11.5),0.72)
      return
    }

    band(concrete,71,11.58,71.7,11.58)
    seating(71.7,11.58,15,0.86,0.51,false)
    band(concrete,84.6,19.23,86,19.23)
    band(slate,86,19.23,86,22.6)

    // Cantilevered wing. A faceted roll at the rear is continuous with
    // the silver cladding. Keep the soffit and triangular steel web open.
    const back = sign > 0 ? 88 : 89.5
    const front = 56.6
    band(0xd3d8db,front,24.3,back-0.9,22.9)
    band(0x778087,back-0.9,22.56,front,23.96)
    band(white,front,23.96,front,24.3)
    beam(white,a(front,24.34),a(back-0.9,22.94),0.18)
    beam(steel,a(front,22.58),a(back-2,20.62),0.27)
    beam(steel,a(front,22.58),a(front,24.03),0.19)
    beam(steel,a(front,22.58),b(front,22.58),0.22)
    for (let k = 0; k < 4; k++) {
      const l = interpolate(a,b,k/4), m = interpolate(a,b,(k+1)/4)
      beam(silver,l(front,k%2 ? 23.99 : 22.59),m(front,k%2 ? 22.59 : 23.99),0.13)
      beam(steel,a(front+7.2*k,22.58-0.45*k),a(front+7.2*(k+1),23.98-0.33*(k+1)),0.16)
    }
    if (i === 12) {
      beam(white,b(front,24.34),b(back-0.9,22.94),0.2)
      beam(steel,b(front,22.58),b(back-2,20.62),0.27)
    }

    // Roof-edge lamp groups on low steel yokes, with pale tilted optics.
    if (i%2 === 0) {
      const l = interpolate(a,b,0.27), m = interpolate(a,b,0.73)
      for (const p of [l,m]) beam(slate,p(57.5,24.11),p(57.5,26.1),0.14)
      band(charcoal,57.38,25.25,57.75,26.52,l,m)
      band(steel,57.89,26.52,57.53,25.25,l,m)
      band(slate,57.75,26.52,57.89,26.52,l,m)
      for (let j = 0; j < 5; j++) {
        const x = interpolate(l,m,j/5+0.016), z = interpolate(l,m,(j+1)/5-0.016)
        for (let k = 0; k < 2; k++)
          band(0xfff7ce,57.34+0.17*k,25.34+0.58*k,57.49+0.17*k,25.83+0.58*k,x,z)
      }
    }
    // Street elevation. Ground portals are open-front recesses with returns.
    const gate = i >= 0 && i < 8 && i%2 === 0
    const r = back-3.1
    if (gate) {
      band(charcoal,r-5,4.55,r-5,0)
      band(steel,r-5,0.12,r+0.4,0.12)
      band(slate,r+0.4,4.55,r-5,4.55)
      for (const [p,flip] of [[a,true],[b,false]]) {
        const wall = [p(r,0),p(r-5,0),p(r-5,4.55),p(r,4.55)]
        face(0x672331,...(flip ? wall.reverse() : wall))
        beam(0x8c2533,p(r+0.25,0),p(r+0.25,4.85),0.52)
      }
      beam(0x8c2533,a(r+0.25,4.73),b(r+0.25,4.73),0.61)
    } else band(0xb0b7c0,r,4.55,r,0)
    band(silver,r,14.5,r,4.55)
    for (let j = 0; j < 11; j++) {
      const y = 5.12+0.85*j
      band(j%3 ? 0x929ca7 : steel,r+0.06,y+0.16,r+0.06,y)
    }
    const roll = [[r,14.5],[r+0.32,15.55],[back-0.45,17.2],[back,18.1],[back,21.9],[back-0.35,22.65],[back-0.9,22.9]]
    for (let j = 1; j < roll.length; j++) {
      const [u,v] = roll[j-1], [x,y] = roll[j]
      band(j < 3 ? 0xaeb6be : 0xd2d6dc,x,y,u,v)
      beam(slate,a(u+0.04,v),a(x+0.04,y),0.19)
    }
    beam(slate,a(r+0.09,gate ? 4.86 : 0),a(r+0.09,14.5),0.2)
    if (i === -5 || i === 12) {
      const p = i === -5 ? a : b
      const cap = (color,...points) => face(color,...(i === -5 ? points.reverse() : points))
      cap(concrete,p(79.5,0),p(r,0),p(r,11.58),p(79.5,11.58))
      cap(concrete,p(71,11.58),p(r,11.58),p(r,20.1),p(84,20.1))
      cap(silver,p(r,14.5),p(back,18.1),p(back,21.9),p(r,21.9))
      cap(steel,p(front,23.96),p(back-0.9,22.56),p(back-0.9,22.9),p(front,24.3))
      beam(silver,p(85,0),p(85,22),1.2)
    }
  }

  for (const sign of [1,-1]) {
    function section(angle,centre) {
      const nx = Math.cos(angle), nz = Math.sin(angle)
      return (r,h) => [sign*nx*r,h,sign*(centre+nz*(r-0.22*Math.max(0,r-60)))]
    }
    const long = i => i < 0 ? section(i*pi/20,-37) :
      i > 8 ? section((i-8)*pi/20,37) : section(0,9.25*i-37)
    for (let i = -5; i < 13; i++) bay(long(i),long(i+1),true,i,sign)
    const end = i => section(pi/4+i*pi/20,37)
    for (let i = 0; i < 10; i++) bay(end(i),end(i+1),false,i,sign)

    // Freestanding ribbed red corner drums at the ends of the gate bank.
    for (const z of [-39.6,39.6]) {
      const x = sign*89.55
      const rim = (j,y) => [x+3.88*Math.cos(j*pi/12),y,z+3.88*Math.sin(j*pi/12)]
      for (let j = 0; j < 24; j++) {
        face(j%2 ? 0x911c2b : red,rim(j,0),rim(j,23.55),rim(j+1,23.55),rim(j+1,0))
        face(0x882335,[x,23.55,z],rim(j+1,23.55),rim(j,23.55))
        if (j%2 === 0) beam(red,rim(j,0),rim(j,23.65),0.28)
      }
    }
  }
  // South video board. Leave the display dark, without images or sponsors.
  for (const x of [-6,6]) box(steel,x,11,109,0.54,9.2,0.54)
  box(slate,0,12,108.4,18,9.2,0.8)
  box(0x1c2b39,0,12.5,107.95,17,8.2,0.16)
}

// Upright stroke lettering on the west fascia. Coordinates describe an
// original simple two-unit grid alphabet, without font or texture assets.
function lettering({face}) {
  const glyphs = {
    R:'06003041423303 2346', O:'100105163645413010', M:'0600234046',
    E:'40000646 0333', L:'000646', F:'060040 0333', N:'06004640',
    Á:'0602204246 0343', D:'06003041453606', Z:'00400646',
    G:'40301001051636454323', U:'000516364540', T:'0040 2026', I:'0040 2026 0646',
    É:'40000646 0333',
  }
  const label = 'ROMMEL FERNÁNDEZ GUTIÉRREZ'
  for (let i = 0; i < label.length; i++) {
    const ch = label[i]
    if (ch === ' ') continue
    const start = (i-(label.length-1)/2)*2.02-0.66
    const p = (x,y) => [-86.8,10.85-y*0.42,start+x*0.33]
    const stroke = (a,b) => {
      const y = b[1]-a[1], z = b[2]-a[2], k = 0.166/Math.hypot(y,z)
      const v = (q,s) => [q[0],q[1]+s*z*k,q[2]-s*y*k]
      const line = [v(a,-1),v(b,-1),v(b,1),v(a,1)]
      face(0xe33033,...line)
    }
    for (const part of glyphs[ch].split(' '))
      for (let k = 2; k < part.length; k += 2)
        stroke(p(part[k-2],part[k-1]),p(part[k],part[k+1]))
    if (ch === 'Á' || ch === 'É') stroke(p(2,-0.5),p(3.45,-1.55))
  }
}

export function build(THREE) {
  const g = builder(THREE)
  field(g)
  stands(g)
  lettering(g)
  const object = g.finish()
  return [{
    name, lat:9.03587, lon:-79.469475, object,
    heightM:object.children[0].geometry.boundingBox.max.y,
    replaces:['r9080390'], sources:[...sources],
  }]
}
