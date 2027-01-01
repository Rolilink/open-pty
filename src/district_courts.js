// SPDX-License-Identifier: CC0-1.0
// Original stylized estimates for extracted court rectangles, in metres.

// Minimum and maximum slab sizes, maximum playing size, margins and tint.
const limits = new Map([
  ['basketball', [14, 8, 40, 25, 28, 15, 1.55, .6, 0x657c79]],
  ['soccer', [16, 9, 120, 80, 105, 68, 1.35, .65, 0x63796b]],
  ['multi', [18, 10, 55, 32, 40, 22, 1.85, .6, 0x687c77]],
  ['tennis', [19, 8, 46, 26, 23.77, 10.97, .7, .55, 0x5f7774]],
  ['volleyball', [13, 7, 30, 20, 18, 9, .55, .55, 0x797d6b]],
])

const slabLift = .20
const paintLift = .012
const line = .075
const metal = 0x535e5c
const chalk = 0xcac8af
const frame = 0xb4b6a7
const netColor = 0x606965

function cross(a, b, p) {
  return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
}

// Clip each paint patch to the actual slab triangles so that it follows
// their planes, including across the diagonal of a warped cell.
function clip(polygon, a, b) {
  const result = []
  let last = polygon.at(-1)
  let d = cross(a, b, last)
  for (const next of polygon) {
    const e = cross(a, b, next)
    if ((d < 0 && e > 0) || (d > 0 && e < 0)) {
      const t = d / (d - e)
      result.push([last[0] + (next[0] - last[0]) * t, last[1] + (next[1] - last[1]) * t])
    }
    if (e >= 0) result.push(next)
    last = next
    d = e
  }
  return result
}

function markings(sport, l, w, goalWidth) {
  const patches = []
  function stripe(u0, v0, u1, v1) {
    patches.push([[u0, v0], [u1, v0], [u1, v1], [u0, v1]])
  }
  stripe(-l, -w, l, -w + line)
  stripe(-l, w - line, l, w)
  stripe(-l, -w + line, -l + line, w - line)
  stripe(l - line, -w + line, l, w - line)

  if (sport === 'tennis') {
    const singles = w - Math.min(1.37, w * .20)
    const service = Math.min(6.4, l * .58)
    for (const v of [-singles, singles]) stripe(-l + line, v - line / 2, l - line, v + line / 2)
    for (const u of [-service, service]) stripe(u - line / 2, -singles + line / 2, u + line / 2, singles - line / 2)
    stripe(-service + line / 2, -line / 2, service - line / 2, line / 2)
  } else if (sport === 'volleyball') {
    const attack = Math.min(3, l * .4)
    for (const u of [-attack, 0, attack]) stripe(u - line / 2, -w + line, u + line / 2, w - line)
  } else {
    const radius = sport === 'soccer' ? Math.min(9.15, l * .17, w * .34) : Math.min(1.8, w * .34)
    const inner = radius - line
    for (let i = 0; i < 16; i++) {
      const a = i * Math.PI / 8, b = (i + 1) % 16 * Math.PI / 8
      const at = (r, angle) => [r * Math.cos(angle), r * Math.sin(angle)]
      patches.push([at(inner, a), at(radius, a), at(radius, b), at(inner, b)])
    }
    // Keep the center stripe clear of the ring's paint at their junctions.
    stripe(-line / 2, -w + line, line / 2, -radius)
    const clearance = inner - line / 2 * Math.tan(Math.PI / 16) - .001
    stripe(-line / 2, -clearance, line / 2, clearance)
    stripe(-line / 2, radius, line / 2, w - line)

    const depth = sport === 'soccer' ? Math.min(16.5, l * .34) : Math.min(5.8, l * .45)
    const half = Math.min(w * .75, sport === 'basketball' ? 2.45 : goalWidth / 2 + depth * .8)
    for (const sign of [-1, 1]) {
      const near = l - depth, far = l - line
      const [a, b] = sign < 0 ? [-far, -near] : [near, far]
      const [c, d] = sign < 0 ? [b - line, b] : [a, a + line]
      const [e, f] = sign < 0 ? [a, c] : [d, b]
      stripe(c, -half, d, half)
      stripe(e, -half, f, -half + line)
      stripe(e, half - line, f, half)
    }
  }
  return patches
}

function fixtures(sport, l, w, goalWidth, floor, solid) {
  // Rings run counterclockwise in plan. Bottom rings face down.
  function ring(u, v, du, dv, y) {
    return [[u - du / 2, v - dv / 2, y], [u + du / 2, v - dv / 2, y],
      [u + du / 2, v + dv / 2, y], [u - du / 2, v + dv / 2, y]]
  }

  function box(u, v, du, dv, low, high, color) {
    solid(ring(u, v, du, dv, low), ring(u, v, du, dv, high), color)
  }

  function post(u, v, size, top, color) {
    const bottom = ring(u, v, size, size, 0)
    const low = Math.min(...bottom.map(([a, b]) => floor(a, b))) - .035
    box(u, v, size, size, low, top, color)
  }

  if (sport === 'tennis' || sport === 'volleyball') {
    const tennis = sport === 'tennis'
    const end = w + .32
    const height = tennis ? 1.07 : 2.35
    const top = Math.max(floor(0, -end), floor(0, 0), floor(0, end)) + height
    for (const v of [-end, end]) post(0, v, .09, top + .035, metal)
    const across = v => top - (tennis ? .155 * (1 - Math.abs(v) / end) : 0)
    const bottom = v => across(v) - (tennis ? .72 : .86)
    // Small solid cords give both faces depth and leave the net mostly open.
    for (const [drop, thick, color] of [[0, .045, frame], [.34, .013, netColor],
      [tennis ? .72 : .86, .017, netColor]]) {
      for (const v of [-end / 2, end / 2]) {
        const lower = ring(0, v, .026, end, 0).map(([a, b]) => [a, b, across(b) - drop - thick])
        const upper = lower.map(([a, b, y]) => [a, b, y + thick])
        solid(lower, upper, color)
      }
    }
    for (let i = 1; i < 16; i++) {
      const v = (i / 8 - 1) * end
      box(0, v, .015, .015, bottom(v) - .008, across(v) - .02, netColor)
    }
    return
  }

  for (const sign of [-1, 1]) {
    if (sport !== 'basketball') {
      const goal = sign * l
      const half = goalWidth / 2
      const height = goalWidth > 5 ? 2.44 : goalWidth > 3 ? 2.15 : 2
      const top = floor(goal, 0) + height
      const depth = sport === 'multi' ? .56 : 1.12
      for (const v of [-half, half]) {
        post(goal, v, .09, top, frame)
        const rear = goal + sign * depth
        // Raked side support with a continuous planted bottom.
        const lower = ring(rear, v, .07, .07, 0)
        const low = Math.min(...lower.map(([a, b]) => floor(a, b))) - .035
        solid(ring(rear, v, .07, .07, low), ring(goal, v, .07, .07, top - .06), metal)
      }
      box(goal, 0, .09, goalWidth + .09, top, top + .09, frame)
    }

    if (sport !== 'soccer') {
      const pole = sign * (l + (sport === 'multi' ? 1.56 : 1.27))
      const board = sign * (l - .25)
      const rim = board - sign * .29
      const base = floor(rim, 0)
      post(pole, 0, .18, base + 3.46, metal)
      box((pole + board) / 2, 0, Math.abs(pole - board), .12, base + 3.31, base + 3.43, metal)
      box(board, 0, .09, 1.75, base + 2.88, base + 3.93, frame)
      box(board - sign * .068, 0, .055, .18, base + 3.015, base + 3.075, 0x99604a)
      const around = (r, i, h) => {
        const a = i % 12 * Math.PI / 6
        return [rim + r * Math.cos(a), r * Math.sin(a), base + h]
      }
      for (let i = 0; i < 12; i++) {
        const band = h => [around(.215, i, h), around(.245, i, h),
          around(.245, i + 1, h), around(.215, i + 1, h)]
        solid(band(3.035), band(3.065), 0x99604a, [1, 3])
      }
    }
  }
}

export function districtCourt(batch, court, ground) {
  const { sport, x, z, angle, length, width } = court ?? {}
  const spec = limits.get(sport)
  if (!spec || typeof ground !== 'function' || ![x, z, angle, length, width].every(Number.isFinite)) return false
  const [minL, minW, maxL, maxW, playL, playW, endMargin, sideMargin, paving] = spec
  if (length < minL || width < minW || length > maxL || width > maxW || width > length) return false

  const radians = (angle % 360) * Math.PI / 180
  const e = Math.cos(radians), f = Math.sin(radians)
  const world = (u, v, y) => [x + u * e - v * f, y, z + u * f + v * e]
  function sample(u, v) {
    const [a, , b] = world(u, v, 0)
    return Number.isFinite(a) && Number.isFinite(b) ? ground(a, b) : NaN
  }

  // An even grid pins the court center to its own ground sample.
  const nu = 2 * Math.ceil(length / 16), nv = 2 * Math.ceil(width / 16)
  const du = length / nu, dv = width / nv
  const grid = Array.from({ length: nu + 1 }, (_, i) =>
    Array.from({ length: nv + 1 }, (_, j) => {
      const u = i === nu ? length / 2 : i * du - length / 2
      const v = j === nv ? width / 2 : j * dv - width / 2
      return [u, v, sample(u, v)]
    }))
  if (!grid.every(row => row.every(p => Number.isFinite(p[2])))) return false

  function cellFloor(a, b, c, d, u, v) {
    const tu = (u - a[0]) / (b[0] - a[0]), tv = (v - a[1]) / (d[1] - a[1])
    return a[2] + tu * (b[2] - a[2]) + tv * (d[2] - a[2])
      + Math.min(tu, tv) * ((c[2] - b[2]) - (d[2] - a[2])) + slabLift
  }
  const floor = (u, v) => {
    const i = Math.min(nu - 1, Math.max(0, Math.floor((u + length / 2) / du)))
    const j = Math.min(nv - 1, Math.max(0, Math.floor((v + width / 2) / dv)))
    return cellFloor(grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1], u, v)
  }

  const l = Math.min(playL / 2, length / 2 - endMargin)
  const w = Math.min(playW / 2, width / 2 - sideMargin)
  const goalWidth = l >= 34 && w >= 22 ? 7.32 : l >= 19 && w >= 10 ? 5 : 3
  const paint = markings(sport, l, w, goalWidth).map(poly => ({
    poly,
    minU: Math.min(...poly.map(p => p[0])), maxU: Math.max(...poly.map(p => p[0])),
    minV: Math.min(...poly.map(p => p[1])), maxV: Math.max(...poly.map(p => p[1])),
  }))

  // Stage geometry so a rejected grade, non-finite vertex or budget overrun
  // cannot leave a partially drawn court in the caller's batch.
  const faces = []
  let count = 0
  function face(color, ...points) {
    count += points.length - 2
    faces.push([color, points.map(p => world(...p))])
  }
  function solid(low, high, color, sides = [0, 1, 2, 3]) {
    for (const i of sides) {
      const j = (i + 1) % 4
      face(color, low[i], high[i], high[j], low[j])
    }
    face(color, ...low)
    face(color, ...high.slice().reverse())
  }
  const raised = ([u, v, g], delta) => [u, v, g + delta]
  const skirt = (a, b) => face(0x525d57, raised(a, -.10), raised(a, slabLift),
    raised(b, slabLift), raised(b, -.10))

  for (let i = 0; i < nu; i++) {
    for (let j = 0; j < nv; j++) {
      const a = grid[i][j], b = grid[i + 1][j], c = grid[i + 1][j + 1], d = grid[i][j + 1]
      const gradients = [[b[2] - a[2], c[2] - b[2]], [c[2] - d[2], d[2] - a[2]]]
      if (gradients.some(([u, v]) => Math.hypot(u / du, v / dv) > .06)) return false
      const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]
      const probes = [mid(a, b), mid(b, c), mid(c, d), mid(d, a), mid(a, c)]
      for (const [p, q, r] of [[a, b, c], [a, c, d]]) {
        probes.push([(p[0] + q[0] + r[0]) / 3, (p[1] + q[1] + r[1]) / 3])
        face(paving, raised(p, slabLift), raised(r, slabLift), raised(q, slabLift))
        for (const { poly, minU, maxU, minV, maxV } of paint) {
          if (minU >= c[0] || maxU <= a[0] || minV >= c[1] || maxV <= a[1]) continue
          let patch = clip(poly, p, q)
          if (patch.length < 3) continue
          patch = clip(patch, q, r)
          if (patch.length < 3) continue
          patch = clip(patch, r, p)
          const onSlab = ([u, v]) => [u, v, cellFloor(a, b, c, d, u, v) + paintLift]
          for (let k = 1; k + 1 < patch.length; k++) {
            if (cross(patch[0], patch[k], patch[k + 1]) > 1e-8) {
              face(chalk, onSlab(patch[0]), onSlab(patch[k + 1]), onSlab(patch[k]))
            }
          }
        }
      }
      for (const [u, v] of probes) {
        const grade = sample(u, v)
        if (!Number.isFinite(grade) || Math.abs(grade + slabLift - cellFloor(a, b, c, d, u, v)) > .075) return false
      }
      if (j === 0) skirt(a, b)
      if (i === nu - 1) skirt(b, c)
      if (j === nv - 1) skirt(c, d)
      if (i === 0) skirt(d, a)
    }
  }
  fixtures(sport, l, w, goalWidth, floor, solid)
  if (count > 1100 || faces.some(([, vertices]) => vertices.some(v => !v.every(Number.isFinite)))) return false
  for (const [color, vertices] of faces) {
    batch.tint(color)
    if (vertices.length === 4) batch.quad(...vertices)
    else batch.triangle(...vertices)
  }
  return true
}

// On a mildly sloping mapped lot, use a low, closed retaining edge instead
// of tilting sports equipment. Never modify the underlying terrain. Reject
// larger drops and sample closely enough to catch a crest inside the slab.
export function districtPitch(batch, court, ground) {
  if (districtCourt(batch, court, ground)) return 'fitted'
  const { x, z, angle, length, width, sport } = court
  if (!limits.has(sport) || ![x,z,angle,length,width].every(Number.isFinite) ||
      length <= 0 || length > 120 || width <= 0 || width > 80) return 'deferred'
  const a = angle * Math.PI / 180, u = Math.cos(a), v = Math.sin(a)
  const nu = Math.ceil(length / 2), nv = Math.ceil(width / 2)
  let low = Infinity, high = -Infinity
  const edge = []
  function sample(i, j) {
    const p = length * (i / nu - .5), q = width * (j / nv - .5)
    const sx = x + p*u - q*v, sz = z + p*v + q*u
    const y = ground(sx, sz)
    low = Math.min(low, y)
    high = Math.max(high, y)
    return [sx, y, sz]
  }
  for (let i = 0; i <= nu; i++) {
    for (let j = 0; j <= nv; j++) sample(i, j)
    if (high - low > 1.85 || !Number.isFinite(high + low)) return 'deferred'
  }
  if (high - low > Math.min(length * .09, width * .14)) return 'deferred'
  if (!districtCourt(batch, court, () => high)) return 'deferred'
  for (let i = 0; i < nu; i++) edge.push(sample(i, 0))
  for (let j = 0; j < nv; j++) edge.push(sample(nu, j))
  for (let i = nu; i > 0; i--) edge.push(sample(i, nv))
  for (let j = nv; j > 0; j--) edge.push(sample(0, j))
  batch.tint(0x7b8278)
  for (let i = 0; i < edge.length; i++) {
    const [a,h,b] = edge[i], [p,k,q] = edge[(i+1) % edge.length]
    batch.quad([a,h-.24,b],[a,high-.10,b],[p,high-.10,q],[p,k-.24,q])
  }
  return 'terraced'
}
