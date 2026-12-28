// Corners walk from the left front jamb towards the right, then around
// the back. Orient relief on each surveyed edge independently.
export function edge(g, plan, i, draw) {
  const [x,z] = plan[i], [u,v] = plan[(i+1)%plan.length]
  g.turn((x+u)/2, (z+v)/2, Math.atan2(z-v,u-x)*180/Math.PI, () => draw(Math.hypot(u-x,v-z)))
}

export function shell(g, plan, y, h, color, lid = color) {
  for (let i=0; i<plan.length; i++) {
    const [x,z] = plan[i], [u,v] = plan[(i+1)%plan.length]
    g.face(color, [x,y,z], [u,y,v], [u,y+h,v], [x,y+h,z])
  }
  if (lid) g.face(lid, ...plan.map(([x,z]) => [x,y+h,z]))
}

// Rectangular grilles over a shadowed opening. Use one plane per bar so
// small panes don't require separate meshes, texture assets or draw calls.
export function grille(g, x, y, z, w, h, columns, rows, paint, glass) {
  g.panel(glass, x,y,z,w,h)
  for (let i=0; i<=columns; i++)
    g.panel(paint, x-w/2+w*i/columns,y,z+.023,.042,h)
  for (let i=0; i<=rows; i++)
    g.panel(paint, x,y+h*i/rows-.022,z+.039,w+.045,.044)
}

// Facade strip between any two points in elevation.
export function strip(g, color, x, y, u, v, z, width) {
  const s = width / (2*Math.hypot(u-x, v-y))
  const a = (y-v)*s, b = (u-x)*s
  g.face(color,[x-a,y-b,z],[u-a,v-b,z],[u+a,v+b,z],[x+a,y+b,z])
}

// Irregular staggered courses, clipped at both jambs. Leave thin mortar joints.
export function veneer(g, colors, x, y, z, w, h, rows, columns) {
  const step = w/columns, dy = h/rows
  for (let j=0; j<rows; j++) {
    for (let i=0; i<columns+j%2; i++) {
      const a = Math.max(0,(i-j%2/2)*step), b = Math.min(w,(i+1-j%2/2)*step)
      g.panel(colors[(i*7+j*11+i*j)%colors.length], x-w/2+(a+b)/2, y+j*dy, z, b-a-.013, dy-.013)
    }
  }
}

// Single-stroke lettering in a four by six grid, read from the street.
// Each pair of digits is a point. Separate strokes with a space.
const letters = {
  A:'002640 1232', Á:'002640 1232 2738', B:'00063645443342413000 0333',
  C:'4536160501103041', D:'00062645413000',
  E:'46060040 0333', I:'0646 2620 0040', Í:'0646 2620 0040 2738', J:'4641301001', L:'060040',
  M:'0006234640', N:'00064046', O:'103041453616050110', P:'00063645443303',
  R:'00063645443303 2340', S:'453616050413334241301001',
  Z:'06460040', T:'0646 2620', U:'060110304146',
}

export function sign(g, text, paint, x, y, z, height) {
  const unit = height/6
  for (let i=0; i<text.length; i++) {
    if (text[i]===' ') continue
    const left = x+(i-(text.length-1)/2)*height-2*unit
    for (const stroke of letters[text[i]].split(' ')) {
      for (let j=2; j<stroke.length; j+=2) {
        strip(g,paint,left+stroke[j-2]*unit,y+stroke[j-1]*unit,
          left+stroke[j]*unit,y+stroke[j+1]*unit,z,.87*unit)
      }
    }
  }
}
