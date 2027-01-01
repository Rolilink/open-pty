// SPDX-License-Identifier: CC0-1.0
// Illustrative sections of a mapped centerline, in metres.
const lift = .36
const tread = 0xbcb4a4, side = 0x978e80, riser = 0x8b8174, steel = 0x586362
const mix = (a, b, t) => a + (b - a) * t
const clamp = (x, low, high) => Math.min(high, Math.max(low, x))

function between(a, b, t, y = mix(a.y, b.y, t)) {
  return {
    x: mix(a.x, b.x, t), z: mix(a.z, b.z, t), y,
    nx: mix(a.nx, b.nx, t), nz: mix(a.nz, b.nz, t)
  }
}

function vertex(row, s, y) {
  return [row.x + s * row.nx, y, row.z + s * row.nz]
}

// Each row must lie between the previous and next row's extended lines.
// Shrinking a shared row preserves its angle, so later cuts cannot undo
// an earlier fit. This handles a very short leg next to a skewed miter.
function fitStrip(a, b) {
  const dx = b.x - a.x, dz = b.z - a.z
  const lengthSquared = dx * dx + dz * dz
  const alongA = dx * a.nx + dz * a.nz, acrossA = dx * a.nz - dz * a.nx
  const alongB = dx * b.nx + dz * b.nz, acrossB = dx * b.nz - dz * b.nx
  const scaleA = Math.min(1, .88 * lengthSquared / Math.abs(alongA - alongB * (acrossA / acrossB)))
  const scaleB = Math.min(1, .88 * lengthSquared / Math.abs(alongB - alongA * (acrossB / acrossA)))
  a.nx *= scaleA
  a.nz *= scaleA
  b.nx *= scaleB
  b.nz *= scaleB
}

// The grade sampler is the caller's floor, including any local corrections.
// Accept a longer straight grade only while it fits all intermediate samples.
function gradeRuns(a, b, ground) {
  const length = Math.hypot(b.x - a.x, b.z - a.z)
  const samples = Math.min(4096, Math.ceil(length / .65))
  const runs = []
  let start = a, previous = a, from = 0, low = -Infinity, high = Infinity
  for (let i = 1; i <= samples; i++) {
    const row = i === samples ? b : between(a, b, i / samples)
    if (i < samples) row.y = ground(row.x, row.z) + lift
    if (!Number.isFinite(row.y)) return null
    const distance = (i - from) * length / samples
    const slope = (row.y - start.y) / distance
    if (slope < low || slope > high) {
      runs.push({ a: start, b: previous })
      start = previous
      from = i - 1
      low = -Infinity
      high = Infinity
    }
    const span = (i - from) * length / samples
    low = Math.max(low, (row.y - start.y - .07) / span)
    high = Math.min(high, (row.y - start.y + .07) / span)
    previous = row
  }
  runs.push({ a: start, b })
  return runs
}

function chooseCounts(runs, mappedCount) {
  let minimum = 0, preferred = 0, maximum = 0
  for (const run of runs) {
    run.count = run.min = run.max = 0
    if (run.landing) continue
    const { a, b } = run
    const length = Math.hypot(b.x - a.x, b.z - a.z)
    const rise = Math.abs(b.y - a.y)
    if (rise < .075 || rise / length < .065) continue
    const skew = ((b.nx - a.nx) * (b.x - a.x) + (b.nz - a.nz) * (b.z - a.z)) / length
    const min = Math.ceil(rise / .24 - 1e-9)
    const max = Math.min(Math.floor((length - Math.abs(skew)) / .24 + 1e-9) - 1, Math.floor(rise / .05 + 1e-9))
    // A short or extreme grade that cannot fit both bounds stays a grade strip.
    if (max < min) continue
    run.min = min
    run.max = max
    run.count = clamp(Math.round(rise / .165), min, max)
    minimum += min
    preferred += run.count
    maximum += max
  }
  if (!Number.isInteger(mappedCount) || mappedCount <= 0) return
  const change = clamp(mappedCount, minimum, maximum) - preferred
  if (!change) return
  const capacity = change > 0 ? maximum - preferred : preferred - minimum
  let used = 0, applied = 0
  for (const run of runs) {
    used += change > 0 ? run.max - run.count : run.count - run.min
    const target = Math.round(change * (used / capacity))
    run.count += target - applied
    applied = target
  }
}

// Each band shares its footprint and buried edge with the next band.
// Expose only the height difference across a tread joint.
function surface(batch, bands, ground) {
  const edge = (row, a, b) => {
    const y = Math.min(a, b)
    return [-1, 1].map(s => {
      const p = vertex(row, s, y)
      const floor = ground(p[0], p[2])
      p[1] = Math.min(y - .11, Number.isFinite(floor) ? floor - .1 : y - .11)
      return p
    })
  }
  let bottom
  for (let i = 0; i < bands.length; i++) {
    const { a, b, start, end } = bands[i]
    const previous = bands[i - 1], next = bands[i + 1]
    const joined = previous?.b === a
    const continues = next?.a === b
    if (!joined) bottom = edge(a, start, start)
    const far = edge(b, end, continues ? next.start : end)
    const [am, ap] = [-1, 1].map(s => vertex(a, s, start))
    const [bm, bp] = [-1, 1].map(s => vertex(b, s, end))
    batch.tint(tread)
    batch.quad(ap, bp, bm, am)
    batch.tint(side)
    batch.quad(bottom[0], far[0], far[1], bottom[1])
    batch.quad(bottom[1], far[1], bp, ap)
    batch.quad(far[0], bottom[0], am, bm)
    batch.tint(riser)
    if (!joined) batch.quad(bottom[1], ap, am, bottom[0])
    if (!continues) {
      batch.quad(far[0], bm, bp, far[1])
    } else if (next.start !== end) {
      batch.quad(bp, vertex(b, 1, next.start), vertex(b, -1, next.start), bm)
    }
    bottom = far
  }
}

function handrail(batch, { a, b, count }) {
  const length = Math.hypot(b.x - a.x, b.z - a.z)
  if (length < .72) return
  const inset = .13 / length
  const at = t => {
    const row = between(a, b, t)
    return vertex(row, .82, row.y + .93)
  }
  const start = at(inset), end = at(1 - inset)
  const dx = end[0] - start[0], dz = end[2] - start[2]
  const span = Math.hypot(dx, dz), ux = dx / span, uz = dz / span
  const thickness = Math.min(.042, .13 * Math.min(Math.hypot(a.nx, a.nz), Math.hypot(b.nx, b.nz)))
  // Local footprint order matches the street fixtures, including both caps.
  function box(p, q, halfLength, below, above) {
    const corners = [[p, -halfLength, -1], [q, halfLength, -1],
      [q, halfLength, 1], [p, -halfLength, 1]]
    const ring = height => corners.map(([v, d, s]) => [
      v[0] + d * ux - s * thickness / 2 * uz, height(v),
      v[2] + d * uz + s * thickness / 2 * ux
    ])
    const low = ring(below), high = ring(above)
    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4
      batch.quad(low[i], high[i], high[j], low[j])
    }
    batch.quad(...low)
    batch.quad(high[3], high[2], high[1], high[0])
  }
  batch.tint(steel)
  box(start, end, 0, p => p[1] - thickness, p => p[1])
  const bays = Math.ceil(span / 1.8)
  for (let i = 0; i <= bays; i++) {
    const t = mix(inset, 1 - inset, i / bays)
    const p = at(t)
    const top = mix(a.y, b.y, Math.floor(t * (count + 1)) / count)
    box(p, p, thickness / 2, () => top - .02, v => v[1] - thickness / 2)
  }
}

export function districtSteps(batch, points, width, ground, options = {}) {
  if (!Number.isFinite(width) || width <= 0) return
  const line = []
  for (const [x, z] of points) {
    if (!Number.isFinite(x) || !Number.isFinite(z)) return
    line.push({ x, z })
  }
  if (line.length < 2) return
  // Keep step phase, bend treatment and the chosen rail side stable when an
  // OSM way is reversed. Compare inward as well for paths with closed ends.
  for (let i = 0; i < line.length / 2; i++) {
    const a = line[i], b = line.at(-1 - i)
    const order = a.x - b.x || a.z - b.z
    if (!order) continue
    if (order > 0) line.reverse()
    break
  }
  const distance = (a, b) => Math.hypot(a.x - b.x, a.z - b.z)
  const last = line.at(-1), path = [line[0]]
  for (let i = 1; i < line.length - 1; i++) {
    const p = line[i]
    if (distance(p, path.at(-1)) >= .005 && distance(p, last) >= .005) path.push(p)
  }
  if (distance(last, path.at(-1)) === 0) return
  path.push(last)
  for (const p of path) {
    p.y = ground(p.x, p.z) + lift
    if (!Number.isFinite(p.y)) return
  }
  const half = width / 2
  const legs = path.slice(1).map((b, i) => {
    const a = path[i], dx = b.x - a.x, dz = b.z - a.z
    const length = Math.hypot(dx, dz)
    const ux = dx / length, uz = dz / length
    const n = { nx: -uz * half, nz: ux * half }
    return { a: { ...a, ...n }, b: { ...b, ...n }, ux, uz, length }
  })
  for (let i = 1; i < legs.length; i++) {
    const incoming = legs[i - 1], outgoing = legs[i]
    const { b } = incoming
    const dot = incoming.ux * outgoing.ux + incoming.uz * outgoing.uz
    // Exact retraces have no shared cross section. Cap each leg at the pivot.
    if (dot < -1 + 1e-10) continue
    const gap = Math.min(incoming.length, outgoing.length)
    const landing = dot < .9063
    const setback = landing ? Math.min(gap * .38, clamp(width * .75, .65, 2)) : 0
    const shift = half * Math.abs(incoming.ux * outgoing.uz - incoming.uz * outgoing.ux) / (1 + dot)
    // Limit the inside miter before it can reverse an edge of a short leg.
    const scale = Math.min(1, (landing ? setback * .76 : gap * .28) / (shift || 1e-10))
    const join = {
      ...b,
      nx: -half * (incoming.uz + outgoing.uz) * scale / (1 + dot),
      nz: half * (incoming.ux + outgoing.ux) * scale / (1 + dot)
    }
    if (landing) {
      const cut = (leg, sign) => ({
        x: b.x + sign * setback * leg.ux, z: b.z + sign * setback * leg.uz,
        nx: -leg.uz * half, nz: leg.ux * half
      })
      const left = cut(incoming, -1), right = cut(outgoing, 1)
      join.y = Math.max(b.y, ground(left.x, left.z) + .08, ground(right.x, right.z) + .08)
      if (!Number.isFinite(join.y)) return
      left.y = right.y = join.y
      incoming.exit = { a: left, b: join, landing: true }
      outgoing.a = right
      outgoing.entry = { a: join, b: right, landing: true }
      incoming.b = left
    } else {
      incoming.b = outgoing.a = join
    }
  }
  const strips = []
  for (const leg of legs) {
    if (leg.entry) strips.push(leg.entry)
    strips.push(leg)
    if (leg.exit) strips.push(leg.exit)
  }
  for (const { a, b } of strips) fitStrip(a, b)
  const runs = []
  for (const strip of strips) {
    const grade = strip.landing ? [strip] : gradeRuns(strip.a, strip.b, ground)
    if (!grade) return
    runs.push(...grade)
  }
  chooseCounts(runs, options.count)
  const bands = []
  for (const { a, b, count, landing } of runs) {
    if (!count) {
      // Resample buried side edges on long ramps, even if the top is planar.
      const sections = landing ? 1 : Math.min(4096, Math.ceil(distance(a, b) / 4))
      let row = a
      for (let i = 1; i <= sections; i++) {
        const next = i === sections ? b : between(a, b, i / sections)
        bands.push({ a: row, b: next, start: row.y, end: next.y })
        row = next
      }
      continue
    }
    let row = a
    for (let i = 0; i <= count; i++) {
      const next = i === count ? b : between(a, b, (i + 1) / (count + 1))
      const y = mix(a.y, b.y, i / count)
      bands.push({ a: row, b: next, start: y, end: y })
      row = next
    }
  }
  // On a steep crossfall the uphill corner of an estimated wide tread can
  // cut into the bank. Reduce the shared offset only where needed. Measured
  // widths, the path axis, all risers and both end heights stay unchanged.
  if (!options.measured) {
    for (const band of bands) {
      for (const [row, y] of [[band.a, band.start], [band.b, band.end]]) {
        for (let i = 0; i < 6; i++) {
          const high = Math.max(ground(row.x + row.nx, row.z + row.nz),
            ground(row.x - row.nx, row.z - row.nz))
          if (y >= high + .045) break
          row.nx *= .89
          row.nz *= .89
        }
      }
    }
  }
  surface(batch, bands, ground)
  if (options.rail === true) for (const run of runs) if (run.count) handrail(batch, run)
}
