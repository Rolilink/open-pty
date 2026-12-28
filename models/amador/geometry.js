// Keep the site plan legible in the control points. Tuples are [east, south,
// height] in metres. The swap to Three's Y-up frame reverses winding.
export const at = ([x, z], h) => [x, z, h]
export const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t)
export const ring = (x, z, r, n = 16) => Array.from({ length: n }, (_, i) => {
  const angle = 2 * Math.PI * i / n
  return [x + r * Math.cos(angle), z + r * Math.sin(angle)]
})

export const dark = 0x414a52, steel = 0x82888b, silver = 0xc1c7c9
export const concrete = 0xbcbab3, glass = 0x345367

export function exterior(T) {
  const positions = [], colors = [], indices = []
  const palette = new Map()
  function face(tint, points) {
    if (!palette.has(tint)) palette.set(tint, new T.Color(tint).toArray())
    const rgb = palette.get(tint)
    const start = positions.length / 3
    for (const [x, z, h] of points) {
      positions.push(x, h, z)
      colors.push(...rgb)
    }
    for (let i = 2; i < points.length; i++) indices.push(start, start + i, start + i - 1)
  }

  function sides(lo, hi, tint) {
    lo.forEach((p, i) => {
      const j = (i + 1) % lo.length
      face(Array.isArray(tint) ? tint[i] : tint, [p, lo[j], hi[j], hi[i]])
    })
  }

  const plan = pts => pts.map(([x, z]) => new T.Vector2(x, z))
  function cap(pts, tint, bottom = false) {
    for (const tri of T.ShapeUtils.triangulateShape(plan(pts), [])) {
      if (bottom) tri.reverse()
      face(tint, tri.map(i => pts[i]))
    }
  }

  // Corresponding lower and upper rings allow battered walls and sloping heads.
  function volume(lo, hi, wall, lid = steel, base = dark, valley) {
    if (T.ShapeUtils.isClockWise(plan(lo))) {
      lo = lo.slice().reverse()
      hi = hi.slice().reverse()
      if (Array.isArray(wall)) wall = [...wall.slice(0, -1).reverse(), wall.at(-1)]
    }
    sides(lo, hi, wall)
    // Omit both leaves of a shared interface between stacked rings.
    // A chord between non-adjacent peaks of a glazed gable would
    // poke through the valley of its roof. Close inward below the folds.
    if (valley) hi.forEach((p, i) => face(lid, [p, hi[(i+1)%hi.length], valley]))
    else if (lid !== null) cap(hi, lid)
    if (base !== null) cap(lo, base, true)
  }
  function solid(points, bottom, top, wall, lid, base) {
    volume(points.map(p => at(p, bottom)), points.map(p => at(p, top)), wall, lid, base)
  }

  // Extrude a sawtooth elevation sideways so each stair is a single shell.
  function flight(left, right, profile) {
    const side = offset => profile.map(([t, y]) => at(offset(t), y))
    const lo = side(left), hi = side(right)
    // Profile ascends on the top edge then returns along the bottom.
    sides(lo, hi, profile.map((p,i) => i % 2 ? 0xd7d2c8 : concrete))
    // Fan from below the highest riser. Ear clipping a regular stair
    // can produce zero-area triangles between collinear nosings.
    for (let i = 0; i < profile.length - 2; i++) {
      face(concrete, [lo.at(-1), lo[i+1], lo[i]])
      face(concrete, [hi.at(-1), hi[i], hi[i+1]])
    }
  }

  // Sweep the folded metal skins between corresponding profiles. Share
  // the crease coordinates, but give adjacent planes their own normals.
  // Close just the perimeter so no fascia cuts through a fold.
  function roof(color, rows, depth = 0.29, rim = steel) {
    const [a, b] = rows[0], c = rows[1][0]
    if (T.ShapeUtils.isClockWise(plan([a, b, c]))) rows = rows.map(r => r.slice().reverse())
    const under = rows.map(r => r.map(([x, z, h]) => [x, z, h - depth]))
    const last = rows.length - 1, end = rows[0].length - 1
    for (let i = 0; i < last; i++) {
      for (let j = 0; j < end; j++) {
        const cell = grid => [grid[i][j], grid[i][j+1], grid[i+1][j+1], grid[i+1][j]]
        const top = cell(rows), low = cell(under)
        face(color, top)
        face(dark, [low[0], low[3], low[2], low[1]])
        function close(k, l) { face(rim, [low[k], low[l], top[l], top[k]]) }
        if (!i) close(0, 1)
        if (j === end - 1) close(1, 2)
        if (i === last - 1) close(2, 3)
        if (!j) close(3, 0)
      }
    }
  }

  // Square sections perpendicular to a brace, even for raking members.
  function bar(a, b, size, color = steel) {
    const axis = new T.Vector3(...b).sub(new T.Vector3(...a)).normalize()
    const u = new T.Vector3(0, 0, 1)
    if (Math.abs(axis.z) > 0.99) u.set(1, 0, 0)
    u.cross(axis).setLength(size / 2)
    const v = new T.Vector3().crossVectors(axis, u)
    const section = p => [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([s, t]) =>
      new T.Vector3(...p).addScaledVector(u, s).addScaledVector(v, t).toArray())
    const lo = section(a), hi = section(b)
    sides(lo, hi, color)
    face(color, hi)
    face(color, lo.reverse())
  }

  function finish(name) {
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
    g.setAttribute('color', new T.Float32BufferAttribute(colors, 3))
    g.setIndex(indices)
    g.computeBoundingBox()
    const center = g.boundingBox.getCenter(new T.Vector3())
    g.translate(-center.x, 0, -center.z)
    g.computeVertexNormals()
    g.computeBoundingSphere()
    const mesh = new T.Mesh(g, new T.MeshStandardMaterial({vertexColors: true, roughness: 0.72}))
    mesh.castShadow = mesh.receiveShadow = true
    mesh.name = name + ' exterior'
    const object = new T.Group()
    object.name = name
    object.add(mesh)
    return {object, center, heightM: +g.boundingBox.max.y.toFixed(2)}
  }
  return {volume, solid, roof, bar, flight, finish}
}
