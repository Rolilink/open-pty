// SPDX-License-Identifier: CC0-1.0

const steel = 0x48585c
const dark = 0x303e42
const teal = 0x426e70
const edge = 0xa8b3ac
const enamel = 0xd4d4bd

function sides(batch, lower, upper) {
  for (let i = 0; i < lower.length; i++) {
    const next = (i + 1) % lower.length
    batch.quad(lower[i], upper[i], upper[next], lower[next])
  }
}

function cap(batch, ring) {
  for (let i = 1; i < ring.length - 1; i++) {
    batch.triangle(ring[0], ring[i], ring[i + 1])
  }
}

function fixture(batch, point) {
  function ring(u0, u1, v0, v1, front, back = front) {
    return [point(u0, v0, front), point(u1, v0, front),
      point(u1, v1, back), point(u0, v1, back)]
  }

  function shell(bottom, top, wall, crown = wall, underside = wall) {
    batch.tint(wall)
    sides(batch, bottom, top)
    batch.tint(crown)
    cap(batch, top.slice().reverse())
    if (underside !== null) {
      batch.tint(underside)
      cap(batch, bottom)
    }
  }

  function box(u0, u1, v0, v1, low, high, wall, crown = wall, underside = wall) {
    shell(ring(u0, u1, v0, v1, low), ring(u0, u1, v0, v1, high), wall, crown, underside)
  }

  // Convex side profile runs counterclockwise in (v, height), viewed from -U.
  function profile(u0, u1, outline, wall, faceColors = [], ends = true) {
    const left = outline.map(([v, h]) => point(u0, v, h))
    const right = outline.map(([v, h]) => point(u1, v, h))
    for (let i = 0; i < outline.length; i++) {
      const next = (i + 1) % outline.length
      batch.tint(faceColors[i] ?? wall)
      batch.quad(left[i], right[i], right[next], left[next])
    }
    if (ends) {
      batch.tint(wall)
      cap(batch, left)
      cap(batch, right.reverse())
    }
  }

  return { ring, shell, box, profile }
}

function bench({ box, profile }, offset = 0) {
  for (const u of [-.59, .59]) {
    box(u - .0525, u + .0525, -.17 + offset, .17 + offset, -.14, .575, dark, dark, null)
    box(u - .035, u + .035, .122 + offset, .172 + offset, .54, .76, steel)
  }
  const seat = [[-.412, .54], [-.387, .50], [.208, .50],
    [.228, .53], [.228, .61], [-.412, .61]]
  const back = [[.124, .665], [.181, .64], [.2445, 1.03], [.215, 1.07], [.153, 1.07]]
  const shifted = outline => outline.map(([v, h]) => [v + offset, h])
  profile(-.835, .835, shifted(seat), 0x81624c, [0x9a7959, dark, dark, 0x735744, 0xb1936c])
  profile(-.835, .835, shifted(back), 0x876950, [dark, 0x735744, 0x9f815f, 0xb1936c, 0x9f815f])
}

function shelter(frame) {
  const { box, ring, shell } = frame
  for (const u of [-1.14, 1.14]) {
    box(u - .0525, u + .0525, .335, .445, -.28, 2.74, steel, steel, null)
  }
  box(-1.104, 1.104, .397, .439, 1.12, 2.49, 0x718b86, edge)
  box(-1.1925, 1.1925, .326, .459, 2.48, 2.615, dark)
  box(-1.075, 1.075, .314, .334, 2.519, 2.57, teal)
  box(.825, 1.035, .305, .324, 2.503, 2.588, enamel)

  // Front edge stays above the boarding opening. The canopy falls toward the rear.
  shell(ring(-1.52, 1.52, -1.0205, .909, 2.852, 2.665),
    ring(-1.52, 1.52, -1.0205, .909, 2.98, 2.793), teal, edge, dark)
  bench(frame, .095)
}

function lamp(batch, point, { profile }, height) {
  const lower = [point(-.055, -.06, -.17), point(.055, -.06, -.17), point(0, .06, -.17)]
  const upper = [point(-.048, -.057, height + .04), point(.048, -.057, height + .04),
    point(0, .055, height + .04)]
  batch.tint(steel)
  sides(batch, lower, upper)
  cap(batch, upper.reverse())

  // Open arm ends are buried inside the mast and the luminaire.
  profile(-.024, .024, [[-.99, height - .151], [-.018, height - .08],
    [-.018, height + .018], [-.99, height - .123]], steel, [], false)
  profile(-.126, .185, [[-1.505, height - .161], [-1.418, height - .195],
    [-.902, height - .175], [-.84, height - .102]], dark, [dark, enamel, steel, edge])
}

function stop({ box }) {
  box(-.0425, .0425, -.043, .043, -.20, 2.67, steel, steel, null)
  box(-.075, .075, -.040, .040, 2.18, 2.84, teal, edge)
  box(-.28, .28, -.051, .042, 2.47, 2.78, teal, edge)
  box(-.224, .224, -.0705, -.05, 2.522, 2.71, enamel)
  box(-.169, .169, .041, .051, 2.542, 2.697, edge)
}

function signals({ box, profile }) {
  box(-.0625, .0625, -.0675, .0675, -.20, 3.62, steel, steel, null)
  box(-.23, .23, -.174, .19, 2.68, 3.91, dark, steel)
  const lenses = [0xab594c, 0xbb9455, 0x4e7c66]
  lenses.forEach((color, i) => {
    const h = 3.53 - .335 * i
    box(-.083, .083, -.194, -.173, h, h + .175, color)
    profile(-.115, .115, [[-.2275, h + .162], [-.17, h + .189],
      [-.17, h + .228], [-.2275, h + .197]], dark)
  })
}

function basket(batch, { ring }) {
  const foot = ring(-.208, .208, -.181, .181, -.12)
  const shoulder = ring(-.265, .265, -.23, .23, .90)
  const rim = ring(-.265, .265, -.23, .23, .98)
  const lip = ring(-.218, .218, -.183, .183, .98)
  const liner = ring(-.195, .195, -.164, .164, .63)
  batch.tint(0x466155)
  sides(batch, foot, shoulder)
  batch.tint(steel)
  sides(batch, shoulder, rim)
  sides(batch, rim, lip)
  batch.tint(dark)
  sides(batch, lip, liner)
  cap(batch, liner.reverse())
}

function bicycleParking({ box, profile }) {
  for (const u of [-.44, 0, .44]) {
    box(u - .028, u + .028, -.339, -.28, -.10, .855, steel, steel, null)
    box(u - .028, u + .028, .28, .339, -.10, .855, steel, steel, null)
    profile(u - .03, u + .03, [[-.34, .85], [.34, .85], [.34, .875],
      [.292, .92], [-.292, .92], [-.34, .875]], steel, [dark, steel, edge, edge, edge])
  }
}

const lifts = {
  bus_shelter: .54, bus_stop: .54, bench: .12, lamp: 0,
  traffic_signals: 0, bicycle_parking: 0, waste_basket: 0
}

// Original stylized estimates in the existing fixture envelope. Local -V is front.
export function districtTransit(batch, item, ground) {
  const [kind, x, z, angleDegrees, parentWayId, nodeId] = item
  if (!Object.hasOwn(lifts, kind)) return false

  const base = ground(x, z) + lifts[kind]
  const radians = angleDegrees * (Math.PI / 180)
  const cos = Math.cos(radians)
  const sin = Math.sin(radians)
  const point = (u, v, h) => [x + u * cos - v * sin, base + h, z + u * sin + v * cos]
  const frame = fixture(batch, point)

  switch (kind) {
    case 'bus_shelter': shelter(frame); break
    case 'bus_stop': stop(frame); break
    case 'bench': bench(frame); break
    case 'lamp': {
      const key = (Math.imul(Math.round(x * 31), 73856093) ^
        Math.imul(Math.round(z * 23), 19349663) ^ parentWayId ^ nodeId) >>> 0
      lamp(batch, point, frame, 5.65 + 1.17 * ((key % 199) / 199))
      break
    }
    case 'traffic_signals': signals(frame); break
    case 'bicycle_parking': bicycleParking(frame); break
    case 'waste_basket': basket(batch, frame); break
  }
  return true
}
