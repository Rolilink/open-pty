// Plan points are [along the pier towards T1, towards the apron] in metres.
// Outlines run counterclockwise viewed from above (negative XZ area).
export const lift = ([x, z], y) => [x, y, z]
export const mix = (a, b, t) => a + (b - a) * t
export const between = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t)]
export const distance = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1])
export const offset = (p, [x, z], d) => [p[0] + x*d, p[1] + z*d]
export function left(a, b) {
  const l = distance(a, b)
  return [(a[1] - b[1])/l, (b[0] - a[0])/l]
}

export function meshBuilder(T) {
  const positions = [], colors = [], indices = [], palette = new Map()

  function vertex(hex, p) {
    if (!palette.has(hex)) palette.set(hex, new T.Color(hex).toArray())
    colors.push(...palette.get(hex))
    positions.push(...p)
    return positions.length/3 - 1
  }

  // Flat shading across corners, shared normals within a curved sheet.
  function face(hex, ...points) {
    const start = positions.length/3
    for (const p of points) vertex(hex, p)
    for (let i = 2; i < points.length; i++) indices.push(start, start+i-1, start+i)
  }

  function sheet(hex, rows, reverse = false) {
    const n = rows[0].length
    rows.forEach((row, i) => row.forEach((p, j) => {
      const v = vertex(hex, p)
      if (!i || !j) return
      if (reverse) indices.push(v-n-1, v-1, v, v-n-1, v, v-n)
      else indices.push(v-n-1, v-n, v, v-n-1, v, v-1)
    }))
  }

  function panel(color, a, b, low, high, end = high, upper = color) {
    const i = vertex(color, lift(a, low))
    vertex(color, lift(b, low))
    vertex(upper, lift(b, end))
    vertex(upper, lift(a, high))
    indices.push(i, i+1, i+2, i, i+2, i+3)
  }

  function cap(color, ring, y) {
    const shape = ring.map(([x,z])=>new T.Vector2(x,z))
    for (const [a,b,c] of T.ShapeUtils.triangulateShape(shape, [])) {
      face(color, lift(ring[c],y), lift(ring[b],y), lift(ring[a],y))
    }
  }

  // Convex plates and tapered circular columns.
  function solid(color, ring, bottom, top, lid = color) {
    ring.forEach((a, i) => panel(color, a, ring[(i+1)%ring.length], bottom, top))
    face(lid, ...ring.map(p => lift(p, top)))
    if (bottom > 0) face(color, ...ring.map(p => lift(p, bottom)).reverse())
  }

  function box(color, x, z, w, d, bottom, top, lid) {
    const l = x-w/2, r = x+w/2, a = z-d/2, b = z+d/2
    solid(color, [[l,b],[r,b],[r,a],[l,a]], bottom, top, lid)
  }

  function column(color, [x,z], r, bottom, top, radius = r, sides = 8) {
    const ring = (y, size) => Array.from({length:sides}, (_, i) => {
      const angle = 2*Math.PI*i/sides
      return [x+size*Math.sin(angle), y, z+size*Math.cos(angle)]
    })
    const lower = ring(bottom, r), upper = ring(top, radius)
    for (let i = 0; i < sides; i++) {
      const j = (i+1)%sides
      face(color, lower[i], lower[j], upper[j], upper[i])
    }
    face(color, ...upper)
    if (bottom > 0) face(color, ...lower.reverse())
  }

  function finish(name, way, sources, heightBasis) {
    const geometry = new T.BufferGeometry()
    geometry.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
    geometry.setAttribute('color', new T.Float32BufferAttribute(colors, 3))
    geometry.setIndex(indices)
    geometry.rotateY(T.MathUtils.degToRad(60.4))
    geometry.computeVertexNormals()
    geometry.computeBoundingBox()
    const center = geometry.boundingBox.getCenter(new T.Vector3())
    geometry.translate(-center.x, 0, -center.z)
    geometry.computeBoundingSphere()
    const mesh = new T.Mesh(geometry, new T.MeshStandardMaterial({
      vertexColors: true, roughness: 0.68, metalness: 0.12,
    }))
    mesh.castShadow = mesh.receiveShadow = true
    const object = new T.Group()
    object.name = name
    object.add(mesh)
    return {
      object, name, heightBasis, heightM: Math.round(geometry.boundingBox.max.y*100)/100,
      lat: 9.063 - center.z/110601, lon: -79.391 + center.x/109967,
      replaces: ['w'+way], sources: ['https://www.openstreetmap.org/way/'+way, ...sources],
    }
  }
  return { face, sheet, panel, cap, solid, box, column, finish }
}
