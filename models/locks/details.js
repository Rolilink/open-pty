// A sloping solid between two cross sections. y is the upper surface.
// With no thickness the base stays on the renderer's ground plane.
export function ramp({face}, color, x, width, z0, z1, y0, y1, thickness, start=true, end=true) {
  const l = x-width/2, r = x+width/2
  const a = [l,y0,z0], b = [r,y0,z0], c = [r,y1,z1], d = [l,y1,z1]
  const base = ([x,y,z]) => [x, thickness ? y-thickness : 0, z]
  const e = base(a), f = base(b), g = base(c), h = base(d)
  face(color,d,c,b,a)
  if (start) face(color,e,a,b,f)
  if (end) face(color,h,g,c,d)
  face(color,e,h,d,a)
  face(color,g,f,b,c)
  if (thickness) face(color,e,f,g,h)
}

// Open semicircular head with actual reveals. The solid above the spring
// is split at the crown to keep even the two highest triangles nonzero.
export function arcade({face,block}, color, x, y, z, radius, spring, depth) {
  const front = z+depth/2, back = z-depth/2
  for (const side of [-1,1]) {
    block(color,x+side*(radius+.15),y,z,.3,spring-y+radius,depth)
  }
  const arc = (i,z) => [x+radius*Math.cos(i*Math.PI/12),spring+radius*Math.sin(i*Math.PI/12),z]
  const top = ([x,,z]) => [x,spring+radius,z]
  for (let i=0;i<12;i++) {
    const a = arc(i,front), b = arc(i+1,front), c = arc(i+1,back), d = arc(i,back)
    const rim = (p,q) => [p,...(i===6?[]:[top(p)]),...(i===5?[]:[top(q)]),q]
    face(color,...rim(a,b))
    face(color,...rim(d,c).reverse())
    face(color,a,b,c,d)
  }
}

// Small single-stroke capitals, drawn as facade relief without fonts or textures.
const strokes = {
  M:['00 06 23 46 40'], I:['20 26','10 30','16 36'], R:['00 06 36 45 44 33 03','23 40'],
  A:['00 26 40','12 32'], F:['00 06 46','03 33'], L:['06 00 40'],
  O:['10 01 05 16 36 45 41 30 10'], E:['46 06 00 40','03 33'],
  S:['45 36 16 05 04 13 33 42 41 30 10 01'], C:['45 36 16 05 01 10 30 41'],
  P:['00 06 36 45 44 33 03'], K:['00 06','46 02','13 40'], N:['00 06 40 46'], T:['06 46','26 20'], V:['06 20 46'],
  2:['05 16 36 45 44 00 40'], 0:['10 01 05 16 36 45 41 30 10'],
  1:['15 26 20','10 30'], 9:['40 45 36 16 05 04 13 43'], 3:['05 16 36 45 44 33 13','33 42 41 30 10 01']
}
export function sign({face}, text, color, x, y, z, pitch) {
  let left = x-pitch*(text.length/2-1/6)
  for (const letter of text) {
    for (const path of strokes[letter] || []) {
      let last
      for (const point of path.split(' ')) {
        const u = left+point[0]*pitch/6, v = y+point[1]*pitch/6
        if (last) {
          const [a,b] = last, f = pitch*.052/Math.hypot(u-a,v-b)
          const dx = (b-v)*f, dy = (u-a)*f
          face(color,[a-dx,b-dy,z],[u-dx,v-dy,z],[u+dx,v+dy,z],[a+dx,b+dy,z])
        }
        last = [u,v]
      }
    }
    left += pitch
  }
}
