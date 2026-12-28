// San Miguelito S1. Local metres from OSM n13186119270, © OpenStreetMap
// contributors (ODbL). See station.md for projection, estimates and photo credits.
const replaces = [
  'w581769337', 'w581769339', 'w581769341', 'w1328255087', 'w1328255088',
  'w1328255089', 'w701608039', 'w701417245', 'w701417244', 'r19661996',
]
const footways = [684887070, 684887071, 684887072]
const sources = [
  'https://www.openstreetmap.org/node/13186119270',
  ...replaces.map(id => 'https://www.openstreetmap.org/' +
    (id[0] === 'w' ? 'way/' : 'relation/') + id.slice(1)),
  ...[...footways, 684887073, 684887074, 684887075, 684887076, 1434622073,
    1434622075, 684887065, 684887066, 1434179918, 1434179920, 684868250, 1053790584]
    .map(id => 'https://www.openstreetmap.org/way/' + id),
  // José Chuito, CC BY 4.0, visual observations only.
  ...['L1_-_2025', 'L1_-_2024_(Andenes)', 'L2_-_2026', 'L2_-_2026_(And%C3%A9n)',
    '-_(Pasillo_de_Correspondencia_L1_L2)']
    .map(file => 'https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_San_Miguelito_' + file + '.jpg'),
]

const concrete = 0xb4b3ae, shadow = 0x777d81, steel = 0x747f89, silver = 0xbac3cb
const ivory = 0xe2e4e5, window = 0x426778, aqua = 0x80c3c7, tile = 0xd8d7cf
const rail1 = 19, rail2 = 12
const name = 'San Miguelito · Metro L1 / L2'

export function build(THREE) {
  const positions = [], colors = [], indices = []
  const palette = new Map()
  // u across the tracks, v along them (southbound on L1, westbound on L2).
  function frame(x, z, angle) {
    const c = Math.cos(angle), s = Math.sin(angle)
    return (u, y, v) => new THREE.Vector3(x + c*u - s*v, y, z + s*u + c*v)
  }
  const l1 = frame(0, 0, Math.atan(0.346))
  const l2 = frame(137.3, -47, Math.PI/2 + 0.011)
  const world = frame(0, 0, 0)
  const down = (p, h) => new THREE.Vector3(p.x, p.y - h, p.z)
  function face(a, b, c, d, color) {
    if (!palette.has(color)) palette.set(color, new THREE.Color(color))
    const tint = palette.get(color), i = positions.length / 3
    for (const p of [a, b, c, d]) {
      positions.push(p.x, p.y, p.z)
      colors.push(tint.r, tint.g, tint.b)
    }
    indices.push(i, i+1, i+2, i, i+2, i+3)
  }

  // Rings wind outwards at the far end. Reuse this for sloping floors and beams.
  function join(a, b, side, top = side, bottom = side) {
    for (let i = 0; i < 4; i++) {
      const j = (i+1)%4
      face(a[i], a[j], b[j], b[i], side)
    }
    if (top != null) face(...b, top)
    if (bottom != null) face(...a.slice().reverse(), bottom)
  }
  function deck(points, depth, side, top = side, bottom = shadow) {
    join(points.map(p => down(p, depth)), points, side, top, bottom)
  }
  function box(f, left, right, start, end, low, high, color, top = color) {
    deck([f(left,high,start), f(left,high,end), f(right,high,end), f(right,high,start)],
      high-low, color, top)
  }
  function beam(a, b, size, color = steel) {
    const axis = b.clone().sub(a).normalize()
    const u = new THREE.Vector3(0,1,0)
    if (Math.abs(axis.y) > 0.99) u.set(1,0,0)
    u.cross(axis).setLength(size/2)
    const v = axis.clone().cross(u)
    const ring = p => [1,-1].flatMap(k => [1,-1].map(j =>
      p.clone().addScaledVector(u,k).addScaledVector(v,-k*j)))
    // Omit internal end plates on the fine roof ribs and lattice bars.
    const cap = size < 0.24 ? null : color
    join(ring(a), ring(b), color, cap, cap)
  }

  // Ribbed shallow L1 arch with a rounded plan, deeper L2 barrel wrapping
  // down both sides. A separate inner skin keeps the underside readable.
  function vault(f, island) {
    const width = island ? 14.45 : 15.3
    function point(i, t, inset = 0) {
      const a = i * Math.PI/16
      const x = island ? width*Math.sin(a) : width*i/8
      const y = island ? 14.3 + 9.2*Math.cos(a) : 31.2 - 6.9*(i/8)**2
      const half = island ? 52.5 : 54.5 - 16*(1-Math.cos(a))
      return f(x - (island ? 0 : 0.6), y-inset, half*t - (island ? 0 : 0.7))
    }
    for (let i = -8; i < 8; i++) {
      const mid = Math.abs(i+0.5)
      const light = island ? mid < 1 || mid === 2.5 : mid < 1
      const bays = island ? 12 : 1
      for (let j = 0; j < bays; j++) {
        const t = 2*j/bays-1, end = 2*(j+1)/bays-1
        const strip = (a,b,color) => {
          face(point(i,a),point(i,b),point(i+1,b),point(i+1,a),color)
          face(point(i,a,0.16),point(i+1,a,0.16),point(i+1,b,0.16),point(i,b,0.16),
            color === aqua ? 0x89babf : 0x91989d)
        }
        if (island && mid < 5 && !light) {
          strip(t,t+0.019,aqua)
          strip(t+0.019,end,silver)
        } else strip(t,end,light ? aqua : (mid > 6 ? 0x9ea9b6 : silver))
      }
      for (const sign of [-1,1]) {
        const a = point(i,sign), b = point(i+1,sign)
        beam(a,b,0.22,ivory)
        beam(down(a,1.25),down(b,1.25),0.13)
        beam(down(a,i%2 ? 1.25 : 0),down(b,i%2 ? 0 : 1.25),0.11)
      }
      if (i%2 === 0) beam(point(i,-1),point(i,1),0.095,ivory)
    }
    beam(point(8,-1),point(8,1),0.14,ivory)
    for (const i of [-8,8]) {
      beam(point(i,-1,1.25),point(i,1,1.25),0.16)
      for (const t of [-1,1]) beam(point(i,t),point(i,t,1.25),0.16)
    }
    for (let bay = -4; bay <= 4; bay++) {
      const z = bay * 9 - (island ? 0 : 0.7)
      const offset = f(0,0,bay*9).sub(f(0,0,0))
      const at = (k, inset) => point(k,0,inset).add(offset)
      for (let i = -8; i < 8; i += 2) {
        beam(at(i,0.28),at(i+2,0.28),0.19)
        beam(at(i,1.25),at(i+2,1.25),0.13)
        beam(at(i,i%4 ? 1.25 : 0.28),at(i+2,i%4 ? 0.28 : 1.25),0.11)
      }
      for (const sign of [-1,1]) {
        const edge = sign*8
        beam(at(edge,0.2), at(edge,1.25), 0.14)
        if (island) beam(at(edge,1.25), f(sign*13.7,12.43,z), 0.17)
        const x = island ? sign*12.35 : sign*10.5-0.6
        const y = island ? 17.6 : 26.6
        beam(f(x,island ? 11 : 20,z),f(x,y+0.55,z),0.57,concrete)
        for (const dir of [-1,1])
          beam(f(x,y-2,z),f(x+dir*1.35,y+0.45-dir*sign*1.05,z),0.22)
      }
    }
  }

  function platform(f, left, right, start, end, rail, edges) {
    const y = rail + 1.1
    box(f,left,right,start,end,rail-1.6,y,concrete,tile)
    for (const x of edges) box(f,x-0.24,x+0.24,start,end,y,y+0.035,0xe4b33d)
  }
  platform(l1,-13.6,-5.5,-47,51,rail1,[-6])
  platform(l1,4.4,12.6,-47,50,rail1,[4.9])
  // Leave the central well open between the 20 m and 40 m crossheads.
  platform(l2,-6.35,-1.9,-46.6,46.6,rail2,[-5.85])
  platform(l2,1.9,6.95,-46.6,46.6,rail2,[6.45])
  for (const [a,b] of [[-46.6,23],[36,46.6]])
    platform(l2,-1.9,1.9,a,b,rail2,[])
  deck([l2(-1.9,13.1,23),l2(-1.9,6.6,36),l2(1.9,6.6,36),l2(1.9,13.1,23)],0.35,steel,tile)
  vault(l1,false)
  vault(l2,true)

  // Median columns, crossheads and concourses, all below the lead's guideways.
  for (const [f,rail,hall,half,center] of [[l1,rail1,11.5,13.6,-0.5],[l2,rail2,6.6,13.2,0]]) {
    const span = f === l1 ? 35 : 42
    box(f,center-half,center+half,-span,span,hall-1.05,hall,concrete,tile)
    for (const z of [-40,-20,0,20,40]) {
      const end = Math.abs(z) > span
      beam(f(center,0,z),f(center,rail-2.8,z),2.35,concrete)
      box(f,center-half,center+half,z-1.1,z+1.1,rail-2.85,rail-1.6,concrete)
      if (!end) {
        box(f,center-half,center+half,z-0.85,z+0.85,hall-2,hall-1.05,concrete)
        for (const x of [center-half+2,center+half-2])
          beam(f(x,hall,z),f(x,rail-2.85,z),0.95,concrete)
      }
    }
    for (const sign of [-1,1]) {
      const x = center + sign*(half-0.14)
      box(f,x-0.1,x+0.1,-span,span,hall,hall+1.14,window)
      beam(f(x,hall+1.18,-span),f(x,hall+1.18,span),0.11,ivory)
    }
  }

  // Overhead service housings above the island, and the two L1 flank beams.
  for (const sign of [-1,1]) {
    const u = sign*2.6
    box(l2,u-0.56,u+0.56,-44,44,16.6,17.48,0x9ba7ac)
    for (const v of [-36,-18,0,18,36])
      beam(l2(u,17.45,v),l2(u,22.1,v),0.14)
    const x = sign*10.5-0.6
    beam(l1(x,25.3,-42),l1(x,25.3,42),0.36,silver)
  }
  // Low glass balustrades at the island stair enclosure.
  for (const x of [-1.9,1.9]) {
    box(l2,x-0.06,x+0.06,23,36,13.1,14.15,0x499497)
    beam(l2(x,14.2,23),l2(x,14.2,36),0.1,ivory)
    for (let v = 23; v <= 36; v += 2.6) beam(l2(x,13.1,v),l2(x,14.2,v),0.105)
  }

  box(l2,-1.9,1.9,35.94,36.06,13.1,14.15,0x499497)
  beam(l2(-1.9,14.2,36),l2(1.9,14.2,36),0.1,ivory)

  // L1 slotted silver end panels, open flanks and slender parapets.
  for (const [a,b] of [[-13.6,-5.5],[4.4,12.6]]) {
    const x = a < 0 ? a : b
    box(l1,x-0.13,x+0.13,-47,50,20.1,21.2,window)
    beam(l1(x,21.26,-47),l1(x,21.26,50),0.13,ivory)
    for (const z of [-47, a < 0 ? 51 : 50]) {
      box(l1,a,b,z-0.17,z+0.17,17.4,23.1,ivory)
      for (let i = 1; i <= 4; i++) {
        const u = a+(b-a)*i/5
        box(l1,u-0.18,u+0.18,z-0.19,z+0.19,17.8,22.8,window)
      }
    }
  }
  // L2 lattice side screens and longitudinal stringers.
  for (const x of [-13.7,13.7]) {
    for (const y of [12.45,15.95]) beam(l2(x,y,-51),l2(x,y,51),0.16)
    for (let i = 0; i < 34; i++)
      beam(l2(x,i%2 ? 15.95 : 12.45,3*i-51),l2(x,i%2 ? 12.45 : 15.95,3*i-48),0.11)
  }
  for (const x of [-12.4,12.4])
    box(l2,x-1.4,x+1.4,-51,51,10.4,12.45,concrete)

  // Covered street accesses. Only the two southern roofs have mapped stairs.
  function access(x, start, end, base, width) {
    const ramp = (u,t,h) => l1(x+u,11.5+(base-11.5)*t+h,start+(end-start)*t)
    const half = width/2
    const floor = [ramp(-half,0,0),ramp(-half,1,0),ramp(half,1,0),ramp(half,0,0)]
    if (start > end) floor.reverse()
    if (base < 1) {
      // Stepped upper surface and continuous inclined soffit.
      const steps = 68
      for (let i = 0; i < steps; i++) {
        const t = i/steps, next = (i+1)/steps
        const a = ramp(-half,t,0), b = ramp(half,t,0)
        const c = ramp(half,next,0), d = ramp(-half,next,0)
        const e = down(d,d.y-a.y), g = down(c,c.y-b.y)
        face(a,e,g,b,tile)
        face(d,c,g,e,shadow)
      }
      for (const u of [-half,half])
        beam(ramp(u,0,-0.12),ramp(u,1,-0.12),0.49,concrete)
      deck(floor.map(p => down(p,0.02)),0.46,concrete)
      box(l1,x-half,x+half,end,end+0.34,0,0.32,tile)
      box(l1,x-half,x+half,end+0.34,end+0.68,0,0.16,tile)
    } else deck(floor,0.48,concrete,tile)
    for (const sign of [-1,1]) {
      const u = sign*(half-0.12)
      beam(ramp(u,0,1),ramp(u,1,1),0.16,steel)
      for (let j = 0; j <= 5; j++)
        beam(ramp(u,j/5,0),ramp(u,j/5,3.28),0.15,steel)
    }
    const roof = (i,t) => ramp(i*half/4,t,4.55-1.3*(i/4)**2)
    for (let i = -4; i < 4; i++) {
      const points = [roof(i,0),roof(i,1),roof(i+1,1),roof(i+1,0)]
      if (start > end) points.reverse()
      deck(points,0.14,steel,0x939dac)
      for (let j = 0; j <= 10; j++) beam(roof(i,j/10),roof(i+1,j/10),0.085,ivory)
    }
    const v = start+(end-start)*0.65
    beam(l1(x,0,v),ramp(0,0.65,-0.4),1.16,concrete)
  }
  access(-20.65,15.5,55.8,0.48,7.1)
  access(19.75,15.5,54.4,0.48,7.5)
  access(-19.6,-8,-42,11.5,8.2)
  access(18.75,-7.6,-41.5,11.5,8.6)

  // Covered crossing w684887070, lift entrances and adjoining halls.
  box(l1,-24.1,-14.1,12.6,15.5,10.6,11.5,concrete,tile)
  box(l1,13.1,23.45,12.6,15.5,10.6,11.5,concrete,tile)
  box(l1,-24.1,23.45,12.6,15.5,15.65,16,ivory,silver)
  for (const [u,v] of [[-20.6,7.65],[19.8,7.65]]) {
    box(l1,u-2,u+2,v-2,v+2,0,11.48,concrete)
    box(l1,u-1.45,u+1.45,v+1.98,v+2.04,0.1,10.35,window)
  }
  function hall(f,a,b,c,d,y,h) {
    box(f,a,b,c,d,y-1,y,concrete,tile)
    box(f,a,b,c,d,y,y+h-0.35,0xc5c9ce)
    box(f,a-0.16,b+0.16,c-0.16,d+0.16,y+h-0.35,y+h,ivory,silver)
    for (const v of [c,d]) {
      for (let i = 0; i < 3; i++) {
        const x = a+0.6+i*(b-a)/3
        const base = y+0.85+(i%2)*1.25
        box(f,x,x+(b-a)*0.25,v-0.04,v+0.04,base,base+0.63,window)
      }
    }
  }
  // Clad southern end of the elevated L1 concourse, above the traffic.
  hall(l1,-9.8,8.8,18,34.8,11.52,4.55)
  hall(l1,-26.7,-13.9,-8,12.65,11.5,5)
  hall(l1,13,52.35,-7.6,12.65,11.5,5)
  hall(world,91.6,124.5,-33.9,-9.3,6.6,4.65)
  // Taper on the east end of w701417244 along the island hall.
  const taper = [[124.5,-33.9],[124.5,-17.9],[145.65,-31.99],[145.65,-33.9]]
  deck(taper.map(([x,z]) => world(x,11.24,z)),5.64,0xc5c9ce,silver)
  for (const x of [31,46])
    beam(l1(x,0,3),l1(x,10.5,3),1.85,concrete)
  for (const x of [97,119])
    beam(world(x,0,-21),world(x,5.6,-21),1.8,concrete)

  // Pairs along the two edges of the curved transfer passage w701417245.
  // Interpolate the change of level between the two concourses.
  const sections = [
    [37.38,4.93,52.06,10.09], [40.1,-1.28,55.31,3.12],
    [46.46,-9.98,60.36,-3.35], [53.97,-17.1,67.7,-8.77],
    [62.4,-22.78,74.61,-11.96], [73.18,-27.04,83.22,-13.89],
    [81.6,-28.81,87.4,-14], [91.73,-29.37,91.58,-14.07],
  ].map(([x,z,u,v],i) => {
    const y = 11.5-4.9*i/7
    return [world(x,y,z),world(u,y,v)]
  })
  for (let i = 1; i < sections.length; i++) {
    const [a,b] = sections[i-1], [d,c] = sections[i]
    const panel = [a,b,c,d]
    deck(panel,0.82,concrete,tile)
    deck(panel.map(p => down(p,-4.65)),0.42,ivory,silver)
    for (const [left,right] of [[a,d],[c,b]]) {
      face(right,left,down(left,-4.25),down(right,-4.25),window)
      beam(down(left,-1.16),down(right,-1.16),0.15,silver)
      for (const t of [0,0.5]) {
        const p = left.clone().lerp(right,t)
        beam(p,down(p,-4.25),0.26,ivory)
      }
    }
    if (i === 2 || i === 5) {
      const p = c.clone().lerp(d,0.5)
      beam(world(p.x,0,p.z),down(p,0.8),1.7,concrete)
    }
  }

  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions,3))
  geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3))
  geometry.setIndex(indices)
  geometry.computeVertexNormals()
  geometry.computeBoundingBox()
  geometry.computeBoundingSphere()
  const object = new THREE.Group()
  object.name = name
  const mesh = new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.68}))
  mesh.name = name + ' exterior'
  object.add(mesh)
  return [{
    name, lat:9.0300941, lon:-79.5065495, heightM:geometry.boundingBox.max.y, object,
    sources:[...sources], replaces:[...replaces], replacesFootways:[...footways],
  }]
}
