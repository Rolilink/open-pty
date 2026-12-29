// Only the supplied OSM / WorldCover estimates determine tree locations and
// dimensions. Silhouettes, foliage and exposed stems are illustrative.
function seedAt(x,z) {
  let s = Math.imul(Math.round(x*100),0x9e3779b1) ^ Math.imul(Math.round(z*100),0x85ebca77)
  s = Math.imul(s ^ (s >>> 16),0x7feb352d)
  return (s ^ (s >>> 15)) || 1
}

const hasStem = seed => (seed & 3) === 0
const usable = row => Number.isFinite(row[0]) && Number.isFinite(row[1]) &&
  Number.isFinite(row[2]) && Number.isFinite(row[3]) && row[2]>0 && row[3]>0

// Six spokes around the skirt. Each alternate spoke carries a higher lobe.
const east = [1,.5,-.5,-1,-.5,.5]
const south = [0,Math.sqrt(.75),Math.sqrt(.75),0,-Math.sqrt(.75),-Math.sqrt(.75)]

// Return a regular Mesh so the tile owner can cull, pick and evict it normally.
export function buildWoodland(T,trees,elevation) {
  let count = 0, stems = 0
  for (const row of trees) {
    if (!usable(row)) continue
    count++
    if (hasStem(seedAt(row[0],row[1]))) stems++
  }
  const vertices = 11*count + 6*stems
  const positions = new Float32Array(vertices*3)
  const normals = new Int8Array(vertices*3)
  const colors = new Uint8Array(vertices*3)
  const Index = vertices >= 65536 ? Uint32Array : Uint16Array
  const indices = new Index((18*count + 6*stems)*3)
  let v = 0, i = 0, seed
  function random() {
    seed ^= seed << 13
    seed ^= seed >>> 17
    seed ^= seed << 5
    return (seed >>> 0) / 4294967296
  }
  function vertex(id,x,y,z,nx,ny,nz,r,g,b) {
    const p = id * 3
    positions[p] = x
    positions[p+1] = y
    positions[p+2] = z
    normals[p] = Math.round(127*nx)
    normals[p+1] = Math.round(127*ny)
    normals[p+2] = Math.round(127*nz)
    colors[p] = Math.round(r)
    colors[p+1] = Math.round(g)
    colors[p+2] = Math.round(b)
  }
  function face(a,b,c) {
    indices[i++] = a
    indices[i++] = b
    indices[i++] = c
  }

  for (const row of trees) {
    if (!usable(row)) continue
    const x = row[0], z = row[1], radius = row[2], h = row[3]
    const ground = elevation(x,z)
    seed = seedAt(x,z)
    const stem = hasStem(seed)
    const angle = random()*2*Math.PI
    const cos = Math.cos(angle), sin = Math.sin(angle)
    const width = .76 + .24*random()
    const lift = stem ? h*(.23 + .22*random()) : 0
    const depth = h-lift
    const base = ground+lift

    // Linear RGB bytes, from cool deep leaves to warm yellow-green flush.
    const warm = random(), light = .72 + .38*random()
    const red = (8+34*warm*warm)*light
    const green = (45+36*warm)*light
    const blue = (25-12*warm)*light
    const bottom = v, peak = v+1, rim = v+2, shoulder = v+8
    const foot = v+11
    v += stem ? 17 : 11
    vertex(bottom,x,base,z, 0,-1,0, red*.19,green*.25,blue*.36)
    const drift = radius*(random()-.5)*.32
    vertex(peak,x+drift*cos,ground+h,z+drift*sin, 0,1,0, red*1.46+6,green*1.33,blue*1.1)

    // One closed skin. Staggering the rim and the three shoulders gives
    // stepped silhouettes without drawing overlapping layers of leaves.
    for (let j=0; j<6; j++) {
      const dx = east[j]*cos - south[j]*sin
      const dz = east[j]*sin + south[j]*cos
      const rx = radius*(east[j]*cos - width*south[j]*sin)
      const rz = radius*(east[j]*sin + width*south[j]*cos)
      const reach = .82 + .18*random()
      const tier = .32 + .18*(j%2) + .20*random()
      const shade = .38 + .55*tier + .12*random()
      vertex(rim+j,x+rx*reach,base+depth*tier,z+rz*reach,
        dx,0,dz, red*shade,green*shade,blue*(shade+.1))
      face(bottom,rim+j,rim+(j+1)%6)
      if (j%2) continue

      const inset = .51 + .21*random()
      const rise = .75 + .23*random()
      const a = rim+j, b = rim+(j+2)%6
      const u = shoulder+j/2, w = shoulder+(j+2)%6/2
      vertex(u,x+rx*inset,base+depth*rise,z+rz*inset,
        .6*dx,.8,.6*dz, red*rise*1.3,green*rise*1.2,blue)
      face(a,u,a+1)
      face(a+1,u,w)
      face(a+1,w,b)
      face(peak,w,u)

      // Sink the foot by more than its radius on sloped relief and tuck
      // the narrow end inside the skirt. Neither end needs a cap.
      if (stem) {
        const r = Math.min(.066*radius,.023*h)
        const f = foot+j, next = foot+(j+2)%6
        vertex(f,x+r*dx,ground-1.4*r,z+r*dz, dx,0,dz, 28,16,9)
        vertex(f+1,x+r*.58*dx,base+.13*depth,z+r*.58*dz, dx,0,dz, 16,10,6)
        face(f,f+1,next)
        face(next,f+1,next+1)
      }
    }
  }

  const geometry = new T.BufferGeometry()
  geometry.setAttribute('position',new T.BufferAttribute(positions,3))
  geometry.setAttribute('normal',new T.BufferAttribute(normals,3,true))
  geometry.setAttribute('color',new T.BufferAttribute(colors,3,true))
  geometry.setIndex(new T.BufferAttribute(indices,1))
  geometry.computeBoundingBox()
  geometry.computeBoundingSphere()
  const material = new T.MeshLambertMaterial({vertexColors:true})
  // Tile eviction calls geometry.dispose() only for non-surface meshes.
  geometry.addEventListener('dispose',function release() {
    geometry.removeEventListener('dispose',release)
    material.dispose()
  })
  return new T.Mesh(geometry,material)
}
