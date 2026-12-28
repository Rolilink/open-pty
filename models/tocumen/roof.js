import { lift, mix } from './mesh.js'
import { terminal } from './survey.js'

// Split at the rounded SW tip. Each side is monotone in station x.
const land = terminal.slice(0, 41).reverse()
const air = terminal.slice(40, 120)
function ordinate(line, x) {
  for (let i=1; i<line.length; i++) {
    const [l, a] = line[i-1], [r, b] = line[i]
    if (x <= r) return mix(a, b, (x-l)/(r-l))
  }
  return line.at(-1)[1]
}

export const facadeZ = x => ordinate(land, x)
const bell = u => Math.exp(-u*u)

// The wall and apron gates follow OSM. The canopy is a separate loft over
// them, flaring on the entrance side to cover the elevated departures curb.
function section(x) {
  const d = Math.abs(x-16)
  const hall = bell(d/100)
  const saddle = bell((d-158)/59)
  let back = ordinate(land, Math.max(-283, x)) - 5.7 - 19*bell(((x-31)/131)**2)
  let front = ordinate(air, Math.max(-283, x)) + 6.8
  const end = Math.max(0, (-283-x)/37, (x-268)/33)
  const round = Math.sqrt(1-end*end)
  const middle = (back+front)/2
  back = mix(middle, back, round)
  front = mix(middle, front, round)
  const eave = 15.1 + 1.4*hall - 1.5*saddle - 0.6*end*end
  const rise = round*(2.7 + 6.7*hall)
  return {back, front, eave, rise, round}
}

function height({eave, rise}, t) {
  return eave + 4*t*(1-t)*rise
}

export function roofY([x,z]) {
  const s = section(x)
  const t = Math.min(1, Math.max(0, (z-s.back)/(s.front-s.back)))
  return height(s, t)
}

function light({face}, x, z) {
  // A pressed metal curb and glazing follow the local roof pitch.
  const corner = (u, v, h) => {
    const p = [x+u,z+v]
    return lift(p, Math.min(25.9, roofY(p)+h))
  }
  const ring = (w, d, h) => [[-w,d],[w,d],[w,-d],[-w,-d]].map(([u,v]) => corner(u,v,h))
  const foot = ring(3.55,1.54,-0.36)
  const rim = ring(3.46,1.46,0.43)
  const glass = ring(3.21,1.21,0.41)
  for (let i=0; i<4; i++) {
    const j = (i+1)%4
    face(0x66584c, foot[i], foot[j], rim[j], rim[i])
    face(0xdecfb4, rim[i], rim[j], glass[j], glass[i])
  }
  face(0x7397a4, ...glass)
}

export function canopy(g) {
  // Six metre stations with extra samples where the rolled ends close.
  const stations = [-319.95,-319,-317,-314,-310,-305,-299]
  for (let x=-296; x<=286; x+=6) stations.push(x)
  stations.push(290,294,297,299,300,300.95)
  const top = [], soffit = []
  for (const x of stations) {
    const s = section(x)
    const row = [], under = []
    for (let j=0; j<=16; j++) {
      const t = j/16, y = height(s,t), z = mix(s.back,s.front,t)
      row.push([x,y,z])
      if (j%2===0) under.push([x,y-0.52-0.76*s.round*4*t*(1-t),z])
    }
    top.push(row)
    soffit.push(under)
  }
  g.sheet(0x9f805c, top)
  g.sheet(0x796a59, soffit, true)

  // Two-tone rolled edge, running continuously round both ends.
  const perimeter = grid => [
    ...grid.map(r=>r.at(-1)), ...grid.at(-1).slice(1,-1).reverse(),
    ...grid.map(r=>r[0]).reverse(), ...grid[0].slice(1,-1),
  ]
  const lip = perimeter(top.map(row => row.filter((_,j) => j%2===0)))
  const base = perimeter(soffit)
  const trim = lip.map(([x,y,z])=>[x,y-0.23,z])
  lip.forEach((p,i) => {
    const j = (i+1)%lip.length
    g.face(0x55483c, base[i],base[j],trim[j],trim[i])
    g.face(0xe1bc84, trim[i],trim[j],lip[j],p)
  })

  // Accentuate a subset of the transverse standing seams. Sample on the
  // roof mesh vertices so that the ribbons cannot cut through the vault.
  for (let i=5; i<top.length-5; i++) {
    const rib = top[i].map(([x,y,z]) => {
      const h = Math.min(25.9,y+0.065)
      return [[x-0.11,h,z],[x+0.11,h,z]]
    })
    g.sheet(0x81684d, rib, true)
  }

  // 116 lights in staggered ranks, two across the piers and up to eight
  // across the hall. Their precise positions are interpretive.
  for (let i=-16; i<=14; i++) {
    const x = 16 + 18*i
    const depth = ordinate(air,x) - ordinate(land,x)
    const count = Math.max(2,Math.round(depth/18))
    for (let j=0; j<count; j++) {
      const u = x + (j%2 ? 3.8 : -3.8)
      light(g, u, mix(ordinate(land,u),ordinate(air,u),(j+0.5)/count))
    }
  }
}
