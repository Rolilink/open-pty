// Plans are clockwise on a north-up map, in local [east, south] metres.
export function rect(width, depth, x = 0, z = 0, degrees = 0) {
  const a = (degrees * Math.PI) / 180
  const c = Math.cos(a),
    s = Math.sin(a)
  return [
    [-1, -1],
    [1, -1],
    [1, 1],
    [-1, 1],
  ].map(([i, j]) => [x + (c * i * width - s * j * depth) / 2, z + (s * i * width + c * j * depth) / 2])
}

// Batch flat faces with per-face colours into a single indexed draw per landmark.
export function shell(THREE, name, bearing = 0) {
  const positions = [],
    colors = [],
    indices = []
  const palette = new Map()
  function face(points, tint) {
    if (!palette.has(tint)) palette.set(tint, new THREE.Color(tint))
    const color = palette.get(tint)
    const start = positions.length / 3
    for (const point of points) {
      positions.push(...point)
      colors.push(color.r, color.g, color.b)
    }
    for (let i = 2; i < points.length; i++) indices.push(start, start + i - 1, start + i)
  }

  function cap(plan, y, tint, bottom = false) {
    const points = plan.map(([x, z]) => new THREE.Vector2(x, z))
    for (const tri of THREE.ShapeUtils.triangulateShape(points, [])) {
      if (!bottom) tri.reverse()
      face(
        tri.map((i) => [points[i].x, y, points[i].y]),
        tint,
      )
    }
  }

  // Join corresponding edges of two rings. A palette can distinguish elevations.
  function wall(lower, upper, y0, y1, tint) {
    lower.forEach(([x, z], i) => {
      const j = (i + 1) % lower.length
      const [u, v] = lower[j],
        [a, b] = upper[i],
        [c, d] = upper[j]
      face(
        [
          [x, y0, z],
          [a, y1, b],
          [c, y1, d],
          [u, y0, v],
        ],
        Array.isArray(tint) ? tint[i] : tint,
      )
    })
  }

  function solid(plan, y0, y1, tint, roof = tint, underside = roof) {
    wall(plan, plan, y0, y1, tint)
    cap(plan, y1, roof)
    cap(plan, y0, underside, true)
  }

  function finish() {
    const geometry = new THREE.BufferGeometry()
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3))
    geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3))
    geometry.setIndex(indices)
    geometry.rotateY((-bearing * Math.PI) / 180)
    geometry.computeVertexNormals()
    geometry.computeBoundingSphere()
    const mesh = new THREE.Mesh(
      geometry,
      new THREE.MeshStandardMaterial({
        vertexColors: true,
        roughness: 0.55,
        metalness: 0.07,
      }),
    )
    mesh.name = name + ' exterior'
    const group = new THREE.Group()
    group.name = name
    group.add(mesh)
    return group
  }
  return { wall, solid, cap, finish }
}
