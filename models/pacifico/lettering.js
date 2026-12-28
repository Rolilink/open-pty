// Small stroke alphabet for the two entrance signs. Coordinates in tenths
// of cap height, from baseline up. No font, texture or logo asset.
const paths = {
  P: '000A6A88876505', T: '0A8A 4A40',
  a: '0757666010021363', c: '671705021060', d: '6A601002051766',
  e: '036365471705021060', f: '20294A6A 0757', i: '2027 292A',
  j: '393A 3730', l: '2A20', m: '0007 0617374640 4657778680',
  n: '0007 0617476660', o: '105062654717050210', r: '0007 051747',
  s: '6717051453625000',
}

export function lettering(g, text, color, x, y, z, height) {
  const letters = Array.from(text)
  const widths = letters.map(ch => {
    if ('iljí'.includes(ch)) return 4
    if (ch === ' ') return 5
    return 'PTm'.includes(ch) ? 10 : 8
  })
  const unit = height/10
  let origin = -widths.reduce((a,b)=>a+b)/2
  function stroke(a,b,c,d) {
    const t = 0.78/Math.hypot(c-a,d-b)
    const u = (c-a)*t, v = (d-b)*t
    const pt = (i,j) => [x+unit*(origin+i+0.16*j), y+unit*j, z]
    g.face(color,pt(a-u*0.55+v,b-v*0.55-u),pt(c+u*0.55+v,d+v*0.55-u),
      pt(c+u*0.55-v,d+v*0.55+u),pt(a-u*0.55-v,b-v*0.55+u))
  }
  letters.forEach((ch,i) => {
    if (ch !== ' ') {
      const letter = ch === 'á' ? 'a' : ch === 'í' ? 'i' : ch
      for (const path of paths[letter].split(' ')) {
        const p = Array.from(path, digit => parseInt(digit,16))
        for (let k=0; k<p.length-2; k+=2) stroke(p[k],p[k+1],p[k+2],p[k+3])
      }
      if (ch === 'á' || ch === 'í') stroke(2,9,4,11)
      if (ch === 'j') stroke(3,0,1,-2)
    }
    origin += widths[i]
  })
}
