// Original code and fixture geometry: CC0 1.0.
// https://creativecommons.org/publicdomain/zero/1.0/
// Projected OSM data: © OpenStreetMap contributors, ODbL 1.0.
// https://www.openstreetmap.org/copyright
// https://opendatacommons.org/licenses/odbl/1-0/
// Geofabrik Panama, 26 December 2026, pinned in SOURCES.md.
export const basilicaAvenue = 619834155

// w619834155 v8, in one-way travel order. Keep the tile's existing
// rounded vertices, including both seams. Restore only the omitted nodes.
const omissions = [
  [-1878.72,-1883.59,[[-1879.402,-253.0661]]],   // n14403614849
  [-1883.59,-1915.61,[[-1894.3685,-210.6728]]], // n14403614883
  [-1948.35,-1983.13,[[-1962.768,-50.7106]]],   // n14458791200
  [-1983.13,-1999.29,[[-1998.5403,5.1982]]]    // n14403918419
]

export function basilicaAxis(points) {
  return points.flatMap((point,i) => {
    const insert = omissions.find(([from,to]) => points[i-1]?.[0]===from && point[0]===to)
    return insert ? [...insert[2],point] : [point]
  })
}

// Dash gaps use the mapped junctions and neighbouring display widths
// and angles. The clearance radii are rendering estimates.
const signalNode = [-1915.6141,-144.8873] // n317441503 v30, traffic_signals=signal
const churchJunction = [-1948.3513,-73.6271]
export const basilicaJunctions = [
  [-1846.17,-279.9533,15],   // Central continuation, Calle 36 and Guisado
  [-1879.402,-253.0661,5],  // w1582878860 service mouth
  [-1883.5918,-243.9416,5], // w1570554155 service mouth
  [...signalNode,8],        // Calle 34 Este and Calle V
  [...churchJunction,8],    // Calle Basilica
  [-1962.768,-50.7106,5],   // w1590523666 service mouth
  [-1999.288,6.3264,8]      // Calle U and Central continuation in adjacent tiles
]

const approaches = new Map([
  [28878182,signalNode], [223218417,signalNode], [28878183,churchJunction]
])

export function basilicaApproach(batch,id,points,width,y,ground) {
  const mouth = approaches.get(id)
  if (!mouth) return false
  const grade = (x,z) => {
    const blend = Math.max(0,Math.min(1,(12-Math.hypot(x-mouth[0],z-mouth[1]))/6))
    // Match Central's nominal 47 cm display lift at the mouth, less
    // 6 mm to order overlapping surfaces. Taper back to the tile grade.
    return ground(x,z)+(.464-y)*blend
  }
  batch.tint(0xabaea6)
  batch.street(points,width+2,y-.08,grade,.09,true)
  batch.tint(0x686e71)
  batch.street(points,width,y,grade,.09,true)
  return true
}

// The mapped right verge has room for a ground-seated pole at the exact
// n3049758951 v3 position. The panel and its bearing are estimates.
const mappedStop = [-1942.809,-107.5816]
const signalHeads = [
  [[-1911,-135],[-1894.3685,-210.6728]], // facing incoming Avenida Central
  [[-1907,-151],[-1987.1917,-166.1891]] // facing incoming Calle V
]

function fixtureFrame([x,z],[dx,dz],ground) {
  const length = Math.hypot(dx,dz)
  const y = ground(x,z)
  return (across,along,h) => [
    x+(-dz*across+dx*along)/length,y+h,z+(dx*across+dz*along)/length
  ]
}

function box(batch,at,width,back,front,low,high,color,ground) {
  const half = width/2
  const corners = [[-half,back],[half,back],[half,front],[-half,front]]
  const top = corners.map(([x,z]) => at(x,z,high))
  const bottom = corners.map(([x,z]) => {
    const p = at(x,z,low)
    if (ground) p[1] = ground(p[0],p[2])-.025
    return p
  })
  batch.tint(color)
  batch.quad(...top)
  for (let i=0;i<4;i++) {
    const j = (i+1)%4
    batch.quad(top[i],bottom[i],bottom[j],top[j])
  }
}

export function basilicaFurniture(batch,ground) {
  const stop = fixtureFrame(mappedStop,[.91,.42],ground)
  box(batch,stop,.20,-.10,.10,0,.10,0x888981,ground)
  box(batch,stop,.08,-.04,.04,.10,2.48,0x687579)
  box(batch,stop,.40,.02,.075,2.18,2.66,0x386d83)

  // Head count, positions, bearings and dimensions are estimates.
  // Three dark lenses depict the mapped vehicle signal without a phase.
  for (const [base,incoming] of signalHeads) {
    const facing = incoming.map((v,i) => v-signalNode[i])
    const head = fixtureFrame(base,facing,ground)
    box(batch,head,.28,-.14,.14,0,.13,0x888981,ground)
    box(batch,head,.13,-.065,.065,.13,3.75,0x687579)
    box(batch,head,.30,.04,.22,3.05,3.85,0x323a3c)
    for (const [i,color] of [0x654044,0x685637,0x3b5650].entries()) {
      const h = 3.70-i*.25
      const rim = j => head(.083*Math.cos(j*Math.PI/4),.222,h+.083*Math.sin(j*Math.PI/4))
      batch.tint(color)
      for (let j=1;j<7;j++) batch.triangle(rim(0),rim(j+1),rim(j))
    }
  }
}
