// Draw in facade coordinates (+Z faces the viewer). Bake yaw and vertex colors
// into one indexed mesh so a city view pays one draw call per building.
export function masonry(T, bearing) {
  const pos = [], colors = [], indices = []
  const palette = new Map()
  let frame = [0, 0, 1, 0]

  function turn(x, z, degrees, draw) {
    const old = frame
    const [a, , b] = transform([x, 0, z])
    const angle = Math.atan2(old[3], old[2]) + degrees * Math.PI / 180
    frame = [a, b, Math.cos(angle), Math.sin(angle)]
    draw()
    frame = old
  }

  function transform([x, y, z]) {
    const [a, b, c, s] = frame
    return [a + x*c + z*s, y, b + z*c - x*s]
  }

  // Convex, counterclockwise from outside. Separate vertices at hard edges.
  function face(color, ...points) {
    if (!palette.has(color)) palette.set(color, new T.Color(color).toArray())
    const rgb = palette.get(color)
    const base = pos.length / 3
    for (const p of points) {
      pos.push(...transform(p))
      colors.push(...rgb)
    }
    for (let i = 2; i < points.length; i++) indices.push(base, base+i-1, base+i)
  }

  function panel(color, x, y, z, w, h) {
    const l = x-w/2, r = x+w/2
    face(color, [l,y,z], [r,y,z], [r,y+h,z], [l,y+h,z])
  }

  // Base elevation y. Omit hidden undersides on ground-level solids.
  function block(color, x, y, z, w, h, d) {
    const l = x-w/2, r = x+w/2, f = z+d/2, b = z-d/2, t = y+h
    panel(color,x,y,f,w,h)
    face(color,[r,y,b],[l,y,b],[l,t,b],[r,t,b])
    face(color,[r,y,f],[r,y,b],[r,t,b],[r,t,f])
    face(color,[l,y,b],[l,y,f],[l,t,f],[l,t,b])
    face(color,[l,t,f],[r,t,f],[r,t,b],[l,t,b])
    if (y > 0) face(color,[l,y,b],[r,y,b],[r,y,f],[l,y,f])
  }

  function roof(color, x, y, z, w, h, d, inset, gable = color) {
    const l = x-w/2, r = x+w/2, f = z+d/2, b = z-d/2
    const peak = [x,y+h,f-inset], back = [x,y+h,b+inset]
    face(gable,[l,y,f],[r,y,f],peak)
    face(gable,[r,y,b],[l,y,b],back)
    face(color,[r,y,f],[r,y,b],back,peak)
    face(color,[l,y,b],[l,y,f],peak,back)
  }

  function column(color, x, y, z, r, h, top = r, n = 8) {
    const ring = (radius, level) => Array.from({length:n}, (_, i) => {
      const a = (i+0.5)*2*Math.PI/n
      return [x+radius*Math.sin(a),level,z+radius*Math.cos(a)]
    })
    const base = ring(r,y), cap = ring(top,y+h)
    for (let i=0; i<n; i++) {
      const j = (i+1)%n
      if (top) face(color,base[i],base[j],cap[j],cap[i])
      else face(color,base[i],base[j],cap[i])
    }
    if (top) face(color,...cap)
  }

  function disc(color, x, y, z, r, n = 12) {
    face(color,...Array.from({length:n}, (_,i) =>
      [x+r*Math.cos(i*2*Math.PI/n), y+r*Math.sin(i*2*Math.PI/n), z]))
  }

  function arch(color, x, y, z, w, h, trim, border = 0.14) {
    const r = w/2, spring = y+h-r
    const arc = (radius,depth) => Array.from({length:9}, (_,i) =>
      [x+radius*Math.cos(i*Math.PI/8),spring+radius*Math.sin(i*Math.PI/8),depth])
    if (trim) {
      panel(trim,x,y,z,w+2*border,h-r)
      face(trim,...arc(r+border,z))
      z += 0.035
    }
    if (spring > y) panel(color,x,y,z,w,spring-y)
    face(color,...arc(r,z))
  }

  function finish(name) {
    const geometry = new T.BufferGeometry()
    geometry.setAttribute('position', new T.Float32BufferAttribute(pos,3))
    geometry.setAttribute('color', new T.Float32BufferAttribute(colors,3))
    geometry.setIndex(indices)
    geometry.rotateY(bearing*Math.PI/180)
    geometry.computeVertexNormals()
    geometry.computeBoundingBox()
    geometry.computeBoundingSphere()
    const mesh = new T.Mesh(geometry, new T.MeshStandardMaterial({vertexColors:true,roughness:0.9}))
    mesh.castShadow = mesh.receiveShadow = true
    const group = new T.Group()
    group.name = name
    group.add(mesh)
    return group
  }
  return {block,panel,roof,column,disc,arch,face,turn,finish}
}
