// SPDX-License-Identifier: MIT
import assert from 'node:assert/strict'
import { existsSync, lstatSync, readFileSync } from 'node:fs'
import { test } from 'node:test'
import { Raycaster, Vector3 } from 'three'
import { loadSite, nativeSites, silhouette } from '../src/native.js'
import { tileMeshes } from '../src/geometry.js'
import { sample, surfaces } from './cinta_probes.mjs'

for (const marker of ['.cache/PAUSE', process.env.OPEN_PTY_PAUSE].filter(Boolean)) {
  assert(!existsSync(marker) && !lstatSync(marker, { throwIfNoEntry: false }), 'Project paused')
}
const { grade } = await import('./display_grade.mjs')

const read = path => JSON.parse(readFileSync(path))
const plan = read('models/skyline/miraloma.plan.json')
const far = read('models/far.json')
const ids = ['miraflores', 'miracanal', 'mirador', 'miracine', 'miraloma', 'miracalle', 'mirataller']
const sites = new Map(nativeSites().filter(site => ids.includes(site.id)).map(site => [site.id, site]))

// Pinned survey geometry © OpenStreetMap contributors, ODbL 1.0.
// Heights and walk widths are the #1578 design estimates, in project metres.
const axis = Math.hypot(1, 1.025)
const xz = (u, v) => [-7867.518 + (u + 1.025*v)/axis, -2932.746 + (1.025*u - v)/axis]
const uv = ([x, z]) => [(x + 7867.518 + 1.025*(z + 2932.746))/axis,
  (1.025*(x + 7867.518) - (z + 2932.746))/axis]
const way = id => plan.features[id].points
const uvWay = id => way(id).map(uv)
const mix = (a, b, t) => a.map((value, k) => value + t*(b[k] - value))
const delta = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1])

function ordinate(line, u) {
  const index = Math.min(line.length - 2, Math.max(0, line.findLastIndex(p => p[0] <= u)))
  const [[a, v], [b, w]] = line.slice(index, index + 2)
  return v + (w - v)*(u - a)/(b - a)
}

// The generators triangulate the same 5 m display-grade lattice. Reproduce
// its diagonal so grade expectations stay independent of the GLB under test.
function fitted([x, z]) {
  const a = 5*Math.floor(x/5), b = 5*Math.floor(z/5)
  const u = (x - a)/5, v = (z - b)/5
  if (u + v < 1) return grade(a, b)*(1 - u - v) + grade(a + 5, b)*u + grade(a, b + 5)*v
  return grade(a + 5, b + 5)*(u + v - 1) + grade(a, b + 5)*(1 - u) + grade(a + 5, b)*(1 - v)
}

const tiers = ['near', 'mid', 'far']
const placed = new Map()
const layers = new Map(await Promise.all(ids.map(async id => {
  const site = sites.get(id)
  assert(site, 'Missing native entry ' + id)
  const bytes = readFileSync(site.url)
  const near = await loadSite(site, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength))
  const models = [near, silhouette(read('public/' + id + '-mid.json')), silhouette(far[id])]
  placed.set(id, models)
  return [id, models.map(model => {
    model.position.set(site.x, site.groundM, site.z)
    model.updateMatrixWorld(true)
    return surfaces([model])
  })]
})))

// Short horizontal rays locate door planes and detect solid obstructions
// along the final flat approaches. Dense walking probes use the indexed rays.
function firstWall(id, index, a, b, y) {
  const start = new Vector3(a[0], y, a[1])
  const direction = new Vector3(b[0] - a[0], 0, b[1] - a[1]).normalize()
  return new Raycaster(start, direction, 0, delta(a, b))
    .intersectObject(placed.get(id)[index], true)[0]
}

const asHeight = value => Number.isFinite(value) ? value.toFixed(3) : 'no hit'
const closest = (hits, y) => hits.reduce((a, b) => Math.abs(b-y) < Math.abs(a-y) ? b : a, Infinity)
const location = ([x, z]) => `x=${x.toFixed(3)} z=${z.toFixed(3)}`

function checks() {
  const failures = new Map()
  function fail(label, point, message) {
    const row = failures.get(label) ?? { count: 0, first: location(point) + ' ' + message }
    row.count++
    failures.set(label, row)
  }
  function height(probe, point, y, tolerance, label) {
    const hit = closest(probe(...point), y)
    if (Math.abs(hit - y) > tolerance) {
      fail(label, point, `y=${asHeight(hit)}, expected ${asHeight(y)} ±${tolerance} m`)
    }
    return hit
  }
  function clear(probe, point, floor, label) {
    // Ignore surface dressing up to 4 cm. Query both face orientations to
    // catch a solid obstacle's top or an awning's underside.
    const hit = Math.min(...[...probe(...point), ...probe(...point, -1)]
      .filter(y => y > floor + .04 && y < floor + 2.15))
    if (Number.isFinite(hit)) fail(label, point, `floor y=${asHeight(floor)}, obstruction y=${asHeight(hit)}, needs 2.15 m`)
  }
  // Five centimetres at drive joins allows for the 12 cm approach offset,
  // independent LOD rounding and triangulation. A full curb step fails.
  function join(a, b, point, tolerance, label) {
    if (!Number.isFinite(a) || !Number.isFinite(b) || Math.abs(a - b) > tolerance) {
      fail(label, point, `y=${asHeight(a)} → ${asHeight(b)}, maximum seam step ${tolerance} m`)
    }
  }
  function done() {
    if (failures.size) assert.fail([...failures].map(([label, { count, first }]) =>
      `${label} (${count} samples) ${first}`).join('\n'))
  }
  return { height, clear, join, fail, done }
}

const stairAxis = id => {
  const [[a, v], [b, w]] = uvWay(id)
  return s => a + (b - a)*(s - v)/(w - v)
}
const flights = ['w263823744', 'w263823743'].map(id => [id, stairAxis(id)])
const toe = 151.5, top = 114.5, run = 3.66, pitch = 5.16, bottom = top + 6*pitch + run
const terrace = 20.21
const toeU = flights.map(([, center]) => center(toe))
const half = (toeU[1] - toeU[0])/2
const base = [-half, 0, half, 2*half, 3*half]
  .reduce((sum, d) => sum + (fitted(xz(toeU[0] + d, toe)) + .60)/5, 0)
const riser = (terrace - base)/70

// Mirador's independent building frame, with the two visitor doors on s=-19.56.
const visitor = (x, s) => {
  const m = sites.get('mirador'), a = -44.5078760863*Math.PI/180
  return [m.x + x*Math.cos(a) + s*Math.sin(a), m.z - x*Math.sin(a) + s*Math.cos(a)]
}
const street = [...uvWay('w85687021').reverse(), ...uvWay('w1223807381').slice(1),
  ...uvWay('w263956805').slice(1, 3)]
const centerV = u => ordinate(street, u)

for (const [index, tier] of tiers.entries()) {
  const probe = id => layers.get(id)[index]
  const bank = probe('miraloma'), lower = probe('miracalle')
  const combined = (x, z, side) => ids.flatMap(id => probe(id)(x, z, side))

  for (const [flight, center] of flights) test(`${tier} ${flight} · sidewalk to visitor doors`, () => {
    const check = checks()
    // LOD centimetre quantization plus millimetre snapping fit within 15 mm
    // on level surfaces. This is much smaller than the roughly 17 cm riser.
    const walk = (p, y, label, owner = bank) => {
      check.height(owner, p, y, .015, label)
      check.clear(combined, p, y, label + ' headroom')
    }
    for (const d of [-.6, -.3, 0, .3, .6]) {
      const u = center(toe) + d
      const p = xz(u, toe)
      const y = fitted(p) + .60
      // The nominal join is on a quantized edge. Verify the exact
      // crossing in the assembled scene and the bank 1 cm inside it.
      const bankSide = xz(center(toe - .01) + d, toe - .01)
      check.height(combined, p, y, .025, 'toe at v=151.5 / assembled walk')
      const hill = check.height(bank, bankSide, y, .025, 'toe at v=151.5 / bank side')
      const pavement = check.height(lower, p, y, .025, 'toe at v=151.5 / sidewalk')
      check.join(hill, pavement, p, .025, 'toe seam')
      for (const v of [toe + .10, toe + .30, toe + .60]) {
        const q = xz(center(v) + d, v)
        // The lower stop's crossfall can begin within this approach.
        // Allow 25 mm here, as at the toe, for that grade and LOD rounding.
        check.height(lower, q, fitted(q) + .60, .025, 'lower sidewalk')
        check.clear(combined, q, fitted(q) + .60, 'lower sidewalk headroom')
      }
      for (let j = 0; j < 24; j++) {
        const v = bottom + (toe - bottom)*j/24
        const y = base + (fitted(p) + .60 - base)*j/24
        walk(xz(center(v) + d, v), y, 'bottom landing')
      }
      for (let group = 0; group < 7; group++) {
        const start = top + group*pitch
        for (let step = 0; step < 10; step++) {
          const y = terrace - riser*(group*10 + step + 1)
          // Sample past each nosing, the tread center and before the next
          // riser. The 4.4 cm inset avoids hits exactly on vertical faces.
          for (const t of [.12, .5, .88]) {
            const v = start + (step + t)*run/10
            walk(xz(center(v) + d, v), y, 'treads')
          }
        }
        if (group < 6) for (const gap of [.10, .75, 1.40]) {
          const v = start + run + gap
          walk(xz(center(v) + d, v), terrace - riser*(group + 1)*10, 'intermediate landings')
        }
      }
      sample([xz(center(114.46) + d, 114.46), xz(center(112.5) + d, 112.5)], (x, z) =>
        walk([x, z], terrace, 'upper landing'), .08)
    }
    // Walk around the central column along the crest, then directly up to
    // each closed door. The last sample stays outside its frame and handles.
    const door = flight === 'w263823744' ? -1.65 : 4.15
    const approach = [xz(center(112.5), 112.5), xz(-13.2, 112.5), visitor(door, -25.35),
      visitor(door, -24.95), visitor(door, -20.03)]
    sample(approach, (x, z) => walk([x, z], terrace, 'route to door', combined), .08)
    check.height(probe('mirador'), visitor(door, -20.03), terrace, .015, 'Mirador threshold')
    // Allow 18 cm for the door's trim/reveal. The support column and outer
    // canopy are over a metre ahead of the door and must clear this ray.
    const doorStart = visitor(door + .35, -24.8)
    const wall = firstWall('mirador', index, doorStart, visitor(door + .35, -19.10), terrace + 1.10)
    if (!wall || Math.abs(wall.distance - 5.24) > .18) {
      check.fail('visitor door plane', wall ? [wall.point.x, wall.point.z] : visitor(door + .35, -19.56),
        `y=21.310, first wall at ${asHeight(wall?.distance)} m along the apron, expected 5.24 ±0.18 m`)
    }
    check.done()
  })

  test(`${tier} · Miracalle sidewalk to Miracine doors`, () => {
    const check = checks(), cinema = probe('miracine')
    const u = -5.10, mouth = centerV(u) - 5, sill = 8.46
    const start = fitted(xz(u, mouth)) + .60
    for (let j = 0; j <= 150; j++) {
      const v = mouth + .35 + (132.30 - mouth - .35)*j/150
      const y = v >= mouth ? fitted(xz(u, v)) + .60 : sill + (start - sill)*(v - 132.30)/(mouth - 132.30)
      const p = xz(u, v)
      check.height(lower, p, y, .02, 'sidewalk and connector')
      check.clear(combined, p, y, 'connector headroom')
    }
    for (let j = 0; j <= 48; j++) {
      const v = 127.51 + (132.29 - 127.51)*j/48
      const p = xz(-2.3, v)
      check.height(combined, p, sill, .015, 'assembled cinema sill')
      // Bracket the shared edge by 1 cm to allow independent rounding
      // in the centimetre LOD grids. Interior walk rays cover both sides.
      const a = check.height(lower, xz(-2.31, v), sill, .015, 'Miracalle sill edge')
      const b = check.height(cinema, xz(-2.29, v), sill, .015, 'Miracine forecourt edge')
      check.join(a, b, p, .015, 'cinema sill seam')
      if (j > 0 && j < 48) {
        sample([xz(-3.70, v), xz(-1.18, v)], (x, z) => {
          check.height(combined, [x, z], sill, .015, 'cinema door approach')
          check.clear(combined, [x, z], sill, 'cinema door approach headroom')
        }, .10)
      }
    }
    check.done()
  })

  test(`${tier} · crest and eight Mirataller entries`, () => {
    const check = checks()
    const drive = uvWay('w839514983')
    for (let u = -92; u <= -68; u++) {
      for (const offset of [-.7, 0, .7]) {
        check.height(bank, xz(u, ordinate(drive, u) + offset), 20.10, .015, 'crest carriageway')
      }
    }
    for (const [i, id] of buildings.entries()) {
      const { threshold, approach, curb } = entry(id, i)
      check.height(bank, approach, terrace, .015, id + ' bank outside threshold')
      check.height(bank, threshold, terrace, .015, id + ' bank beneath threshold')
      if (tier !== 'far') check.height(probe('mirataller'), threshold, terrace, .015, id + ' doorstep')
      // Far retains the foundation but omits the separate doorstep.
      check.height(probe('mirataller'), curb, terrace, .015, id + ' foundation top')
    }
    check.done()
  })
}

const buildings = ['w1113407513', 'w1113407514', 'w1113415339', 'w1113432894',
  'w1113432895', 'w477886487', 'w477886489', 'w477886492']

function entry(id, variant) {
  const ring = way(id).slice(0, -1)
  const winding = Math.sign(ring.reduce((sum, [x, z], i) => {
    const [a, b] = ring[(i + 1) % ring.length]
    return sum + x*b - a*z
  }, 0))
  const edges = ring.map((a, i) => {
    const b = ring[(i + 1) % ring.length], length = delta(a, b)
    return { a, b, length, n: [winding*(b[1] - a[1])/length, winding*(a[0] - b[0])/length] }
  })
  const inset = variant === 0 ? 1.41 : .63
  const corners = edges.map(({ a, n }, i) => {
    const prev = edges[(i + edges.length - 1) % edges.length].n
    const scale = inset/(1 + n[0]*prev[0] + n[1]*prev[1])
    return a.map((value, k) => value - scale*(n[k] + prev[k]))
  })
  const sides = edges.map(({ n }, i) => {
    const a = corners[i], b = corners[(i + 1) % corners.length]
    return { a, b, n, score: delta(a, b)*(1.2 + n[0] - n[1]) }
  })
  const { a, b, n } = sides.reduce((best, side) => side.score > best.score ? side : best)
  const center = mix(a, b, variant === 0 ? .58 : [1, 3, 7].includes(variant) ? .48 : .32)
  const at = d => center.map((value, k) => value + d*n[k])
  return { threshold: at(.20), approach: at(inset + .16), curb: at(inset - .08) }
}

const upperIds = [85687419, 85687483, 691498230, 691498231, 839514982, 839514983]
const lowerJoins = {
  85687021: [1223807381, 1280703670],
  85687175: [620717639, 85687021],
  620717638: [263956805, 1307971691],
  620717639: [85687175, 85687021],
  1113407522: [85687175, 1113407523],
  1113428801: [620717639, 263956805],
  1223807381: [85687021, 263956805],
  1307971691: [620717638, 620717639]
}
const lowerIds = Object.keys(lowerJoins).map(Number)
const suppressed = new Set([...sites.values()].flatMap(site => site.suppressedRoads ?? []))
const city = read('public/city/-4_-2.json').roads
const tileRoad = (roads, omit = suppressed) =>
  tileMeshes({ roads, buildings: [] }, new Set(), grade, omit)[0]
const surviving = new Map([263956805, 1280703670, 854941242, 85687444].map(id => {
  const rows = city.filter(road => road[0] === id)
  assert(rows.length, 'Missing surviving tile road w' + id)
  return [id, surfaces([tileRoad(rows)])]
}))

test('14 road replacements agree with the pinned plan and tile suppression', () => {
  const sorted = list => [...list].sort((a, b) => a - b)
  for (const [id, expected] of [['miraloma', upperIds], ['miracalle', lowerIds]]) {
    assert.deepEqual(sorted(sites.get(id).suppressedRoads), sorted(expected), id)
    assert.deepEqual(sorted(plan.regions[id].suppress), sorted(expected), id + ' pinned plan')
  }
  assert.deepEqual(sorted(suppressed), sorted([...upperIds, ...lowerIds]))
  const replaced = city.filter(road => suppressed.has(road[0]))
  assert.deepEqual(sorted(new Set(replaced.map(row => row[0]))), sorted(suppressed))
  const emptyTile = tileRoad([])
  assert.equal(tileRoad(replaced).geometry.getAttribute('position').count,
    emptyTile.geometry.getAttribute('position').count, 'Suppressed ways still generate tile triangles')
})

for (const [index, tier] of tiers.entries()) test(`${tier} · road grades, joins and lower stop curbs`, () => {
  const check = checks()
  const bank = layers.get('miraloma')[index], lower = layers.get('miracalle')[index]
  const roadY = p => fitted(p) + .38
  // Lower asphalt can vary slightly where a triangle spans a grade break.
  // Four centimetres still distinguishes asphalt from the 13 cm curb.
  const road = (p, label) => check.height(lower, p, roadY(p), .04, label)
  for (const [id, targets] of Object.entries(lowerJoins)) {
    const line = way('w' + id)
    const interior = line.slice()
    interior[0] = mix(line[0], line[1], .02/delta(line[0], line[1]))
    interior[interior.length - 1] = mix(line.at(-1), line.at(-2), .02/delta(line.at(-1), line.at(-2)))
    sample(interior, (x, z) => road([x, z], 'w' + id + ' asphalt'), 2)
    for (const [end, target] of targets.entries()) {
      const p = end ? line.at(-1) : line[0]
      const q = end ? line.at(-2) : line[1]
      const inner = mix(p, q, .12/delta(p, q))
      const a = road(inner, 'w' + id + ' join approach')
      const other = surviving.get(target)
      if (other) {
        const b = closest(other(...p), roadY(p))
        check.join(a, b, p, .05, 'w' + id + ' → w' + target)
      } else {
        road(p, 'w' + id + ' → w' + target)
      }
    }
  }

  const drive = uvWay('w839514983')
  const start = drive[0]
  const baseY = roadY(xz(...start))
  const profile = [[start[0], baseY], [-270, baseY + .44], [-242, baseY + 2.78],
    [-156, baseY + 10.13], [-103, 19.72], [-92, 20.10]]
  for (const u of [-276, -270, -250, -242, -198, -156, -130, -103, -92]) {
    check.height(bank, xz(u, ordinate(drive, u)), ordinate(profile, u), .05, 'w839514983 slope')
  }
  const outbound = uvWay('w839514982')
  const descent = [[9, 20.10], [29, 19.60], [44, 18.50], [87, 13.35], [118, 10.75]]
  for (const u of [10, 20, 29, 44, 62, 87, 101, 118]) {
    const p = xz(u, Math.max(57.29, ordinate(outbound, u)))
    check.height(bank, p, ordinate(descent, u), .05, 'w839514982 slope')
  }
  for (const id of [85687419, 85687483, 691498230, 691498231]) {
    sample(way('w' + id), (x, z) => check.height(bank, [x, z], 20.10, .015, 'w' + id + ' upper asphalt'), 3)
  }

  for (const [id, target, atEnd] of [[839514983, 85687444, false], [839514982, 854941242, true]]) {
    const line = way('w' + id)
    const p = atEnd ? line.at(-1) : line[0]
    const q = atEnd ? line.at(-2) : line[1]
    const inner = mix(p, q, .12/delta(p, q))
    const a = closest(bank(...inner), roadY(inner)), b = closest(surviving.get(target)(...p), roadY(p))
    check.join(a, b, p, .05, 'w' + id + ' → w' + target)
  }

  // The base tile retains this 1.5 km way. The new surface must cover
  // the first four segments continuously through both parking junctions.
  const trunk = way('w263956805').slice(0, 5)
  for (const [i, a] of trunk.slice(0, -1).entries()) {
    const b = trunk[i + 1], length = delta(a, b)
    const nx = (a[1] - b[1])/length, nz = (b[0] - a[0])/length
    for (const lateral of [-1.64, 0, 1.64]) {
      for (let step = .16; step < length; step += .45) {
        const [x, z] = mix(a, b, step/length)
        const p = [x + lateral*nx, z + lateral*nz]
        check.height(lower, p, roadY(p) + .008, .017, 'w263956805 asphalt')
      }
    }
  }
  const carriageway = (x, z, direction) => [
    ...lower(x, z, direction), ...surviving.get(263956805)(x, z, direction)
  ]
  for (const id of ['n11711578330', 'n2694731965']) {
    const [u] = uv(way(id)[0])
    // Follow both crossings from the arcade curb past the median and
    // second carriageway into the parking apron. Cast along both sides of
    // the 2.40 m throat as well as its centre. The paint and tactile
    // relief can be raised but a full curb cannot interrupt the walk.
    for (const d of [-.91, 0, .91]) {
      const x = u + d, from = centerV(x) - 2.24
      const to = 168.01 + .50*(x + 61.56)/(36.35 + 61.56) - .05
      const samples = Math.ceil((to - from)/.084)
      let last
      for (let k = 0; k <= samples; k++) {
        const p = xz(x, from + (to - from)*k/samples)
        const grade = roadY(p)
        const hit = check.height(carriageway, p, grade, .035, id + ' crossing surface')
        check.clear(carriageway, p, grade, id + ' crossing clearance')
        if (last !== undefined) check.join(last, hit, p, .035, id + ' crossing lip')
        last = hit
      }
    }
    // Both 3 m flank probes are outside the estimated stop cut. The three
    // central probes are inside its flat throat in each export.
    for (const d of [-3, -.60, 0, .60, 3]) {
      const v = centerV(u + d)
      const gutter = xz(u + d, v - 2.24), curb = xz(u + d, v - 2.58)
      const platform = xz(u + d, v - 4.55)
      const cut = Math.abs(d) < .8
      const rise = cut ? .13*(2.58 - 2.3)/2 : .13
      const a = check.height(carriageway, gutter, roadY(gutter), .04, id + ' gutter')
      const b = check.height(lower, curb, roadY(curb) + rise, .025, id + ' curb cut and flank')
      // The flight occupies the rear strip at the curb nearest the cinema.
      // Probe its deck there as well as the lower sidewalk. The joint itself
      // and both surfaces are tested independently at the toe above.
      const [u0,v0] = uv(platform)
      if (u0 > -21.7 && u0 < -6.85 && v0 < toe - .02) {
        const fraction = (v0 - bottom)/(toe - bottom)
        const atToe = fitted(xz(u0,toe)) + .60
        const expected = base + fraction*(atToe - base)
        check.height(bank, platform, expected, .025, id + ' stair return at platform')
        check.clear((x,z,d)=>[...lower(x,z,d),...bank(x,z,d)],platform,expected,id+' landing clearance')
      } else {
        check.height(lower, platform, fitted(platform) + .60, .025, id + ' boarding platform')
      }
      check.join(a - roadY(gutter), b - roadY(curb) - rise, curb, .035, id + ' grade-adjusted curb contact')
    }
  }
  check.done()
})
