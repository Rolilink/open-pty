// Illustrative lowland canopy. See woodland.md for inputs and attribution.
const materials = new WeakMap()
const tau = 2 * Math.PI
const vertices = 15

// One tileable linear-light mask for the whole scene. Multiple scales of
// dapple merge to a uniform tint in the mip levels used above the canopy.
function foliage(THREE) {
  const size = 128
  const pixels = new Uint8Array(size*size*4)
  const field = new Float32Array(size*size)
  let seed = 1327
  for (const n of [8,16,32,64,128]) {
    const layer = new Float32Array(n*n)
    for (let i=0; i<layer.length; i++) {
      seed = (Math.imul(seed,1664525)+1013904223) >>> 0
      layer[i] = seed/4294967296 - .5
    }
    for (let y=0; y<size; y++) for (let x=0; x<size; x++) {
      const u=x*n/size, v=y*n/size
      const a=Math.floor(u), b=Math.floor(v), dx=u-a, dy=v-b
      const row=b*n, next=((b+1)%n)*n, right=(a+1)%n
      field[y*size+x] += (1-dy)*((1-dx)*layer[row+a]+dx*layer[row+right])
        + dy*((1-dx)*layer[next+a]+dx*layer[next+right])
    }
  }
  for (let i=0; i<field.length; i++) {
    const shade = Math.max(60,Math.min(255,191+field[i]*84))
    pixels[4*i] = pixels[4*i+1] = pixels[4*i+2] = shade
    pixels[4*i+3] = 255
  }
  const map = new THREE.DataTexture(pixels,size,size)
  map.wrapS = map.wrapT = THREE.RepeatWrapping
  map.generateMipmaps = true
  map.minFilter = THREE.LinearMipmapLinearFilter
  map.magFilter = THREE.LinearFilter
  map.needsUpdate = true
  return new THREE.MeshLambertMaterial({vertexColors:true,map})
}

// Closed crown with staggered rings of five and four, plus a tapered bole.
// Increasing azimuth runs from east to south, clockwise as seen from above.
const faces = [
  0,1,2, 0,2,3, 0,3,4, 0,4,5, 0,5,1,
  1,6,2, 2,6,7, 2,7,3, 3,7,8, 3,8,4,
  4,8,5, 5,8,9, 5,9,1, 1,9,6,
  10,7,6, 10,8,7, 10,9,8, 10,6,9,
  11,12,13, 11,14,12, 12,14,13, 13,14,11
]

export function buildWoodland(THREE, trees, elevation) {
  if (!materials.has(THREE)) {
    materials.set(THREE, foliage(THREE))
  }
  const count = trees.length * vertices
  const positions = new Float32Array(count * 3)
  const colors = new Uint8Array(count * 3)
  const uv = new Float32Array(count * 2)
  const normals = new Int8Array(count * 3)
  const Index = count > 65535 ? Uint32Array : Uint16Array
  const indices = new Index(trees.length * faces.length)
  let offset = 0, index = 0, texel = 0
  function vertex(x,y,z,r,g,b,nx,ny,nz,expand=0) {
    // Unfold the outer ring radially to keep the pattern off the vertical
    // stretch that a simple top-down projection would introduce.
    uv[texel++] = (x+nx*expand)/9
    uv[texel++] = (z+nz*expand)/9
    normals[offset] = Math.round(nx*127)
    normals[offset+1] = Math.round(ny*127)
    normals[offset+2] = Math.round(nz*127)
    positions[offset] = x
    colors[offset++] = Math.round(r)
    positions[offset] = y
    colors[offset++] = Math.round(g)
    positions[offset] = z
    colors[offset++] = Math.round(b)
  }

  // Global decimetre seed keeps the same tree through reordering and tiling.
  let seed
  function random() {
    seed ^= seed << 13
    seed ^= seed >>> 17
    seed ^= seed << 5
    return (seed >>> 0) / 4294967296
  }
  for (const [x,z,radius,h] of trees) {
    const base = offset / 3
    for (let i=0; i<faces.length; i++) indices[index++] = base + faces[i]
    const y = elevation(x,z)
    seed = Math.imul(Math.round(x*10), 73856093) ^ Math.imul(Math.round(z*10), 19349663) ^ 0x51de937b
    const angle = tau * random()
    // Soft patches of cooler and warmer foliage continue across tile edges.
    // Values are linear RGB bytes. Deepen the shade below the sunlit shoulders.
    const patch = Math.sin(x*.041+z*.019) + Math.sin(z*.067-x*.027)
    const warm = .14 + .72 * random() + .07 * patch
    const light = 1.34 * (.78 + .38 * random() + .06 * patch)
    const red = (11 + 42*warm*warm)*light
    const green = (51 + 37*warm)*light
    const blue = (29 - 16*warm)*light
    const depth = h * (.52 + .24*random())
    const shoulder = .74 + .17*random()
    vertex(x,y+h-depth,z,red*.23,green*.29,blue*.38,0,-1,0)
    for (let i=0; i<9; i++) {
      const upper = i>=5
      const a = angle + tau * (upper ? .1 + (i-5)/4 : i/5) + .15*(random()-.5)
      // Leave room for Float32 rounding at city-scale global coordinates.
      const r = radius * (upper ? shoulder - .10*random() : .995 - .12*random())
      const drop = depth * (upper ? .07 + .14*random() : .53 + .22*random())
      const shade = upper ? .78 + .32*random() : .43 + .23*random()
      const dx = Math.cos(a), dz = Math.sin(a)
      const side = upper ? .8 : .96
      vertex(x+r*dx,y+h-drop,z+r*dz,red*shade,green*shade,blue*shade,
        side*dx,upper ? .6 : -.28,side*dz,upper ? 0 : depth*.46)
    }
    const lean = radius * (.08 + .21*random())
    vertex(x+lean*Math.cos(angle),y+h,z+lean*Math.sin(angle),red*1.45,green*1.21,blue,0,1,0)

    // Sink the flared foot slightly on sloping ground. The tip ends inside
    // the crown, so the stem remains connected for every crown depth.
    const foot = .17 + .047*radius
    for (let i=0; i<3; i++) {
      const a = angle + tau*i/3
      const dx = Math.cos(a), dz = Math.sin(a)
      vertex(x+foot*dx,y-.6,z+foot*dz,43,29,18,dx,0,dz)
    }
    vertex(x,y+h-depth*.48,z,24,18,12,0,1,0)
  }
  const geometry = new THREE.BufferGeometry()
  geometry.setIndex(new THREE.BufferAttribute(indices,1))
  geometry.setAttribute('position',new THREE.BufferAttribute(positions,3))
  geometry.setAttribute('color',new THREE.BufferAttribute(colors,3,true))
  geometry.setAttribute('normal',new THREE.BufferAttribute(normals,3,true))
  geometry.setAttribute('uv',new THREE.BufferAttribute(uv,2))
  const mesh = new THREE.Mesh(geometry,materials.get(THREE))
  mesh.name = 'Woodland'
  mesh.receiveShadow = true
  return mesh
}
