// SPDX-License-Identifier: MIT
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {buildRoad} from '../src/roadway.js'
import {roadDecks} from '../src/decks.js'
import {districtTerrain} from '../src/district_relief.js'
import {cutTerrain} from '../src/centenario.js'

const read = path => readFileSync(new URL(`../${path}`, import.meta.url))
const json = path => JSON.parse(read(path))
const bytes = path => {
  const buffer = read(path)
  return buffer.buffer.slice(buffer.byteOffset, buffer.byteOffset + buffer.byteLength)
}
const vector = (x, y, z) => new T.Vector3(x, y, z)
const up = vector(0, 1, 0), down = vector(0, -1, 0)
const origin = vector(-12632, 31.6, -6788), height = 181.06239
const length = 1049.14, towers = [350, 820]
const {ways, ties} = roadDecks(json('public/decks.json'))
const crossing = [147612784, 147612785].map(id => ways.find(way => way.id === id))
const route = json('public/centenario.json').ways
const ground = cutTerrain(districtTerrain(json('public/relief/grid.json'),
  bytes('public/relief/heights.bin'), ties, bytes('public/relief/districts.bin')), route)
const groundAt = p => ground(p.x, p.z)
const close = (actual, expected, tolerance, label) =>
  assert.ok(Math.abs(actual - expected) <= tolerance, `${label}: ${actual} vs ${expected} ± ${tolerance} m`)

// Deck samples are [east, elevation, south]. Normalize each OSM carriageway
// independently to SW–NE chainage and use its inner pavement miter.
function axis(way, side) {
  assert.equal(way.lanes, 3)
  const points = way.points.map(p => vector(...p))
  if (side === 1) points.reverse()
  const stations = [0], normals = []
  for (let i = 1; i < points.length; i++) {
    const d = points[i].clone().sub(points[i - 1]).setY(0)
    stations.push(stations.at(-1) + d.length())
    normals.push(vector(-d.z, 0, d.x).normalize().multiplyScalar(side))
  }
  const span = stations.at(-1)
  const miters = [normals[0], ...normals.slice(1).map((n, i) =>
    n.clone().add(normals[i]).divideScalar(1 + n.dot(normals[i]))), normals.at(-1)]
  return {way, points, miters, at(station, offset = 0) {
    const s = span * station / length
    const next = stations.findIndex(d => d > s)
    const i = next < 0 ? points.length - 2 : next - 1
    const t = (s - stations[i]) / (stations[i + 1] - stations[i])
    return points[i].clone().lerp(points[i + 1], t)
      .addScaledVector(miters[i].clone().lerp(miters[i + 1], t), offset)
  }}
}
const axes = [axis(crossing[0], 1), axis(crossing[1], -1)]
function frame(s) {
  const [nw, se] = axes.map(a => a.at(s, -a.way.width / 2))
  const left = nw.clone().sub(se).setY(0).normalize()
  return {center: nw.lerp(se, .5), left, forward: vector(left.z, 0, -left.x)}
}
function at(s, along = 0, lateral = 0, height = 0) {
  const {center, left, forward} = frame(s)
  return center.addScaledVector(forward, along).addScaledVector(left, lateral).addScaledVector(up, height)
}

function coarseGeometry([points, , faces]) {
  const geometry = new T.BufferGeometry()
  geometry.setAttribute('position', new T.Float32BufferAttribute(points.flat().map(v => v / 100), 3))
  geometry.setIndex(faces.filter((_, i) => i % 4 !== 3))
  return new T.Mesh(geometry)
}

async function load(tier) {
  if (tier === 'near') {
    const {scene} = await new GLTFLoader().parseAsync(bytes('models/skyline/centenariotorres.glb'), '')
    return scene
  }
  if (tier === 'mid') return coarseGeometry(json('public/centenariotorres-mid.json'))
  // Decode only this crossing in the shared minified silhouette archive.
  const archive = read('models/far.json').toString()
  const record = /"centenariotorres"\s*:\s*(\[.*?\]\])\s*(?=,\s*"|})/s.exec(archive)
  assert.ok(record, 'missing Centenario far silhouette in models/far.json')
  return coarseGeometry(JSON.parse(record[1]))
}

function surfaces(object) {
  object.updateMatrixWorld(true)
  const triangles = [], box = new T.Box3(), tiles = new Map(), painted = []
  const cell = v => Math.floor(v / 10)
  const key = (x, z) => `${x},${z}`
  function* keys(bounds) {
    for (let x = cell(bounds.min.x); x <= cell(bounds.max.x); x++) {
      for (let z = cell(bounds.min.z); z <= cell(bounds.max.z); z++) yield key(x, z)
    }
  }
  object.traverse(mesh => {
    if (!mesh.isMesh) return
    const {position} = mesh.geometry.attributes
    const vertices = Array.from({length: position.count}, (_, i) =>
      new T.Vector3().fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld))
    const {index} = mesh.geometry
    for (let i = 0; i < index.count; i += 3) {
      const points = [0, 1, 2].map(j => vertices[index.getX(i + j)])
      const bounds = new T.Box3().setFromPoints(points)
      const face = {points, bounds}
      box.union(bounds)
      triangles.push(face)
      if (mesh.material.name === 'Paint') painted.push(face)
      for (const k of keys(bounds)) {
        if (!tiles.has(k)) tiles.set(k, [])
        tiles.get(k).push(face)
      }
    }
  })
  function nearby(bounds) {
    return [...new Set([...keys(bounds)].flatMap(k => tiles.get(k) ?? []))]
      .filter(face => bounds.intersectsBox(face.bounds))
  }
  function hit(start, direction, range) {
    const end = start.clone().addScaledVector(direction, range)
    const ray = new T.Ray(start, direction), point = new T.Vector3()
    let distance = Infinity
    for (const {points} of nearby(new T.Box3().setFromPoints([start, end]).expandByScalar(.0001))) {
      if (ray.intersectTriangle(...points, false, point)) distance = Math.min(distance, start.distanceTo(point))
    }
    return distance <= range ? ray.at(distance, new T.Vector3()) : undefined
  }
  return {box, triangles, painted, nearby, hit}
}

function clip(poly, signedDistance) {
  const result = []
  for (let i = 0; i < poly.length; i++) {
    const a = poly.at(i - 1), b = poly[i]
    const da = signedDistance(a), db = signedDistance(b)
    if ((da > 0) !== (db > 0)) result.push(a.clone().lerp(b, da / (da - db)))
    if (db <= 0) result.push(b)
  }
  return result
}

function checkLanes(bridge, pavement) {
  for (const {way, points, miters} of axes) {
    const edge = way.width / 2 - .32
    const marks = [-edge, -1.75, 1.75, edge]
    for (let i = 1; i < points.length; i++) {
      const a = points[i - 1], b = points[i]
      const section = (j, offset) => points[j].clone().addScaledVector(miters[j], offset)
      const d = b.clone().sub(a).setY(0), segment = d.length(), forward = d.normalize()
      for (let lane = 0; lane < 3; lane++) {
        const [low, high] = marks.slice(lane, lane + 2)
        const label = `way ${way.id}, SW–NE segment ${i}, lane ${lane + 1}`
        const corners = [section(i - 1, low), section(i - 1, high), section(i, high), section(i, low)]
        const sample = corners[0].clone().lerp(corners[2], .5)
        const deck = pavement.hit(sample.clone().addScaledVector(up, 1), down, 2)
        close(deck?.y, sample.y, .025, `${label} pavement`)
        const bounds = new T.Box3().setFromPoints(corners)
        bounds.max.y += 5.5
        const inside = corners.reduce((sum, p) => sum.add(p), vector(0, 0, 0)).divideScalar(4)
        const walls = corners.map((p, j) => {
          const edge = corners[(j + 1) % 4].clone().sub(p)
          const n = vector(-edge.z, 0, edge.x).normalize()
          if (n.dot(inside.clone().sub(p)) > 0) n.negate()
          return q => n.dot(q.clone().sub(p)) + .01
        })
        const headroom = p => p.y - a.y - (b.y - a.y) * p.clone().sub(a).dot(forward) / segment
        // Clip entire triangles against the marked lane prism. A cable can
        // cross the lane without a single vertex landing inside it.
        for (const face of bridge.nearby(bounds)) {
          let section = face.points
          for (const plane of [...walls, p => .015 - headroom(p), p => headroom(p) - 5.5]) {
            section = clip(section, plane)
            if (!section.length) break
          }
          assert.ok(!section.length, `${label} obstructed at ${section[0]?.toArray()}`)
        }
      }
    }
  }
}

// Weld split GLTF vertices by position, then identify thin members by their
// actual span, rise and straightness. This stays independent of face counts.
function stays(faces) {
  const roots = new Map(), edges = []
  function root(k) {
    if (!roots.has(k)) roots.set(k, k)
    let r = k
    while (roots.get(r) !== r) r = roots.get(r)
    while (k !== r) {
      const next = roots.get(k)
      roots.set(k, r)
      k = next
    }
    return r
  }
  for (const {points} of faces) {
    const keys = points.map(p => p.toArray().map(n => Math.round(n * 1000)).join(','))
    const first = root(keys[0])
    for (const k of keys.slice(1)) roots.set(root(k), first)
    edges.push([keys[0], points])
  }
  const groups = new Map()
  for (const [key, points] of edges) {
    const k = root(key)
    if (!groups.has(k)) groups.set(k, new Set())
    for (const p of points) groups.get(k).add(p)
  }
  const mean = points => points.reduce((sum, p) => sum.add(p), new T.Vector3()).divideScalar(points.length)
  const members = []
  for (const group of groups.values()) {
    const points = [...group], bounds = new T.Box3().setFromPoints(points)
    if (bounds.max.y - bounds.min.y < 20 || bounds.min.y < 101 || bounds.min.y > 111) continue
    const low = mean(points.filter(p => p.y < bounds.min.y + .4))
    const high = mean(points.filter(p => p.y > bounds.max.y - .4))
    const line = new T.Line3(low, high), closest = new T.Vector3()
    if (points.every(p => line.closestPointToPoint(p, true, closest).distanceTo(p) < .35)) members.push({low, high})
  }
  return members
}

function checkTowersAndStays(bridge) {
  const fans = new Map(towers.flatMap(s => [-1, 1].map(side => [`${s}/${side}`, []])))
  for (const s of towers) {
    const top = bridge.hit(at(s, 0, 0, 108), down, 9)
    close(top?.y, at(s).y + 102.6, .2, `tower ${s} crown`)
    const {forward} = frame(s)
    for (const side of [-1, 1]) {
      for (const [lateral, h, depth] of [[-1.22, 1.7, 1.84], [1.22, 1.7, 1.84], [0, 3.45, 1.84], [0, 1.7, 4.73]]) {
        const start = at(s, side * 6, lateral, h)
        const hit = bridge.hit(start, forward.clone().multiplyScalar(-side), 6)
        close(hit?.distanceTo(start), depth, .18, `tower ${s}/${side} portal`)
      }
    }
  }
  const members = stays(bridge.painted.length ? bridge.painted : bridge.triangles)
  assert.equal(members.length, 128, 'continuous stay tubes')
  for (const {low, high} of members) {
    const s = towers.find(station => high.distanceTo(at(station, 0, 0, high.y - at(station).y)) < 6)
    assert.ok(s, `stay misses both towers at ${high.toArray()}`)
    const {center, left, forward} = frame(s)
    const side = Math.sign(forward.dot(low.clone().sub(center)))
    const run = Math.abs(forward.dot(low.clone().sub(center)))
    assert.ok(run > 15 && run < 240, `stay ${s}/${side} run ${run} m`)
    const face = bridge.hit(high.clone().addScaledVector(left, 4), left.clone().negate(), 4)
    assert.ok(face && face.distanceTo(high) > .8, `stay ${s}/${side} misses tower at ${high.toArray()}`)
    const seat = bridge.hit(low.clone().addScaledVector(up, -1.4), up, 2)
    assert.ok(seat && seat.y <= low.y + .15, `stay ${s}/${side} misses median support at ${low.toArray()}`)
    fans.get(`${s}/${side}`).push({run, high: high.y, offset: left.dot(high.clone().sub(center))})
  }
  for (const [label, fan] of fans) {
    assert.equal(fan.length, 32, `stay count for fan ${label}`)
    fan.sort((a, b) => a.run - b.run)
    assert.ok(fan.at(-1).run > 190, `short fan ${label}`)
    for (const [i, stay] of fan.entries()) {
      assert.ok(Math.abs(stay.offset) < .45, `stay outside median plane in fan ${label}`)
      if (i) assert.ok(stay.run - fan[i - 1].run > 3 && stay.high - fan[i - 1].high > 1,
        `crossed or stacked anchors in fan ${label}`)
    }
  }
}

function checkSupports(bridge) {
  // Site geometry uses estimated embedment in the adjusted EGM2008 DSM.
  // Check ground at the actual contact probe, including both bank seats.
  for (const s of [24, 70, 137, ...towers, 1019, 1031]) {
    for (const lateral of [-2, 0, 2]) {
      const p = at(s, .33, lateral)
      const foot = bridge.hit(p.clone().setY(20), up, p.y - 20)
      assert.ok(foot, `missing footing at station ${s}, offset ${lateral}`)
      const burial = groundAt(foot) - foot.y
      assert.ok(burial >= -.15 && burial <= 10.5, `station ${s} footing burial ${burial.toFixed(2)} m`)
    }
    const bankSeat = s === 24 || s === 1031
    const towerPier = towers.includes(s)
    const offsets = bankSeat ? [-8.8, 8.8] : towerPier ? [0] : [-2.25, 2.25]
    const level = bankSeat ? -.73 : -4.22
    const {forward} = frame(s)
    for (const offset of offsets) {
      const bearing = bridge.hit(at(s, -8, offset, level), forward, 8)
      assert.ok(bearing, `missing bearing below deck at station ${s}, offset ${offset}`)
    }
  }
  // 26 m is the map's estimated design water reference on EGM2008.
  // Check the entire central opening as well as vertical sections of the box.
  const {center, forward, left} = frame(585)
  const halfLength = 65, halfWidth = 12, water = 26, roof = 104
  const corners = [-1, 1].flatMap(a => [-1, 1].flatMap(b => [water, roof].map(y =>
    center.clone().addScaledVector(forward, a * halfLength).addScaledVector(left, b * halfWidth).setY(y))))
  for (const {points} of bridge.nearby(new T.Box3().setFromPoints(corners))) {
    let section = points
    for (const plane of [p => water - p.y, p => p.y - roof, ...[-1, 1].flatMap(sign => [
      p => sign * forward.dot(p.clone().sub(center)) - halfLength,
      p => sign * left.dot(p.clone().sub(center)) - halfWidth,
    ])]) {
      section = clip(section, plane)
      if (!section.length) break
    }
    assert.ok(!section.length, `central navigation opening obstructed at ${section[0]?.toArray()}`)
  }
  // Sample the keel and both webs away from ribs and both tower piers.
  for (let s = 394.7; s < 790; s += 7.1) {
    for (const lateral of [-5.5, 0, 5.5]) {
      const deck = at(s, 0, lateral), base = Math.max(26, groundAt(deck))
      const soffit = bridge.hit(deck.clone().setY(base), up, deck.y - base)
      assert.ok(soffit && soffit.y - base >= (s > 520 && s < 650 ? 78 : 65), `navigation gap at ${s.toFixed(1)}/${lateral}: ${soffit?.y - base} m`)
      const drop = deck.y - soffit.y
      assert.ok(lateral ? drop > 1.2 && drop < 3.6 : drop > 3.85 && drop < 4.3,
        `station ${s.toFixed(1)}/${lateral} soffit drop ${drop.toFixed(2)} m`)
      if (lateral) {
        const roadTop = pavement.hit(deck.clone().addScaledVector(up, 1), down, 2)
        assert.ok(roadTop, `missing pavement above web at station ${s.toFixed(1)}/${lateral}`)
        const boxTop = bridge.hit(roadTop.clone().addScaledVector(down, .12), down, 1)
        close(boxTop?.y, roadTop.y - .72, .07, `box contact with slab at station ${s.toFixed(1)}/${lateral}`)
      }
    }
  }
}

const approaches = [147613374, 147612759, 160390032, 147613375].map(id => route.find(w => w.id === id))
const pavement = surfaces(buildRoad(T, [...crossing, ...approaches]))
const lowerIds = [62161167, 62161666, 63531951]
const lowerRoads = json('public/city/-7_-4.json').roads.filter(([id]) => lowerIds.includes(id))

function checkBanksAndUnderpasses(bridge) {
  for (const [i, way] of crossing.entries()) {
    for (const [j, endpoint] of [[0, 0], [1, -1]]) {
      const p = vector(...way.points.at(endpoint))
      const approach = approaches[i * 2 + j]
      const end = [approach.points[0], approach.points.at(-1)].find(q => p.distanceTo(vector(...q)) < .001)
      assert.ok(end, `no mapped road tie for way ${way.id}, endpoint ${endpoint}`)
      const other = vector(...way.points.at(endpoint === 0 ? 1 : -2))
      const side = vector(p.z - other.z, 0, other.x - p.x).normalize()
      for (const offset of [-4, 0, 4]) {
        const q = p.clone().addScaledVector(side, offset)
        const deck = pavement.hit(q.clone().addScaledVector(up, 2), down, 4)
        close(deck?.y, p.y, .04, `road tie ${way.id}/${approach.id} at offset ${offset}`)
        assert.ok(deck.y - groundAt(deck) > .6, `terrain blocks tie ${way.id}/${approach.id}`)
      }
    }
  }
  const centers = Array.from({length: 210}, (_, i) => at(i * 5))
  const found = new Set()
  for (const [id, width, , points] of lowerRoads) {
    for (let i = 1; i < points.length; i++) {
      const [x, z] = points[i - 1], [u, v] = points[i]
      const a = vector(x, 0, z), b = vector(u, 0, v)
      const count = Math.ceil(a.distanceTo(b) * 2)
      for (let k = 0; k <= count; k++) {
        const p = a.clone().lerp(b, k / count)
        // Stay over the box core, with its continuous soffit and away
        // from the short cantilevers. Use the tile road's standard lift.
        if (!centers.some(c => Math.hypot(c.x - p.x, c.z - p.z) < 3.2)) continue
        found.add(id)
        const road = groundAt(p) + .32 + width * .015
        const ceiling = bridge.hit(p.setY(20), up, 95)
        assert.ok(ceiling && ceiling.y - road >= 5.5, `lower way ${id} has ${ceiling?.y - road} m at ${p.x}, ${p.z}`)
      }
    }
  }
  assert.deepEqual([...found].sort(), [...lowerIds].sort(), 'three mapped ways cross under the box')
}

for (const tier of ['near', 'mid', 'far']) {
  test(`Centenario ${tier} world placement and geometry`, async t => {
    const model = await load(tier)
    model.position.copy(origin)
    const bridge = surfaces(model)
    await t.test('world envelope and all six marked lane prisms', () => {
      close(bridge.box.min.y, origin.y, .2, 'lowest footing elevation')
      close(bridge.box.max.y, origin.y + height, .2, 'highest crown elevation')
      for (const [actual, expected] of [[bridge.box.min.x, -13026], [bridge.box.max.x, -12312],
        [bridge.box.min.z, -7144], [bridge.box.max.z, -6335]]) close(actual, expected, 2, 'plan extent')
      checkLanes(bridge, pavement)
    })
    await t.test('two recessed towers and four connected fans of 32 stays', () => checkTowersAndStays(bridge))
    await t.test('bank and pier footings and open channel below the box', () => checkSupports(bridge))
    await t.test('four approach ties and the three mapped underpasses', () => checkBanksAndUnderpasses(bridge))
  })
}
