import test from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import { build } from './bridge.js'

const [bridge] = build(T)
const { object } = bridge
const { geometry } = object.children[0]
const positions = geometry.attributes.position

// Geofabrik Panama 2026-12-26, nodes 1608169317, 7768713123 and 1608169356.
// © OpenStreetMap contributors, https://www.openstreetmap.org/copyright
const west = [-79.5710213, 8.94069, 36]
const joint = [-79.5662958, 8.9426666]
const east = [-79.5569618, 8.9465413, 29]
function local([lon, lat]) {
  return new T.Vector3((lon - bridge.lon) * 109967, 0, (bridge.lat - lat) * 110601)
}
const start = local(west),
  end = local(east),
  split = local(joint)
const along = end.clone().sub(start).normalize()
const right = new T.Vector3(-along.z, 0, along.x)
const length = end.distanceTo(start)
const junction = split.clone().sub(start).dot(along)

function ray(s, z, height, direction) {
  const p =
    s < junction
      ? start.clone().lerp(split, s / junction)
      : split.clone().lerp(end, (s - junction) / (length - junction))
  p.addScaledVector(right, z).setY(height)
  const cast = new T.Raycaster(p, new T.Vector3(0, direction, 0))
  return cast.intersectObject(object)[0]?.point.y
}

function near(actual, expected, tolerance = 0.01) {
  assert.ok(Math.abs(actual - expected) < tolerance, `${actual} vs ${expected} ±${tolerance}`)
}

test('Z2 bridge uses the two mapped road ends and one finite indexed mesh at sea level', () => {
  assert.equal(bridge.name, 'Puente de las Américas')
  assert.deepEqual(bridge.deckEnds, [west, east])
  assert.deepEqual(bridge.replacesRoads, [147612377, 863696429])
  for (const id of [1294803418, 1294803421]) assert.ok(bridge.replacesFootways.includes(id))
  for (const id of bridge.replacesRoads) assert.ok(bridge.sources.includes('https://www.openstreetmap.org/way/' + id))
  assert.ok(bridge.sources.every((url) => new URL(url).protocol === 'https:'))
  assert.ok(object.isGroup && object.position.length() === 0)
  assert.equal(object.children.length, 1)
  assert.ok(geometry.index.count / 3 < 30000)
  for (const attr of Object.values(geometry.attributes)) assert.ok(attr.array.every(Number.isFinite))
  const triangle = new T.Triangle()
  for (let i = 0; i < geometry.index.count; i += 3) {
    triangle.setFromAttributeAndIndices(positions, ...geometry.index.array.subarray(i, i + 3))
    assert.ok(triangle.getArea() > 1e-5, 'degenerate face ' + i / 3)
  }
  near(start.clone().add(end).length(), 0)
  near(length, 1676.062)
  near(new T.Box3().setFromObject(object).min.y, 0)
  for (const [s, y] of [
    [0.02, 36],
    [length - 0.02, 29],
    [728, 67],
  ]) {
    for (const z of [-6.4, 0, 6.4]) near(ray(s, z, 69, -1), y)
  }
})

test('Z2 road rises and falls continuously through the OSM join and clears the portals', () => {
  const samples = [0.02, junction, 728, length - 0.02]
  for (let s = 10; s < length; s += 10) samples.push(s)
  let previous
  for (const s of samples.sort((a, b) => a - b)) {
    const y = ray(s, 0, 69, -1)
    assert.ok(Number.isFinite(y), 'missing deck at ' + s)
    if (previous) {
      const slope = (y - previous.y) / (s - previous.s)
      assert.ok(Math.abs(slope) < 0.05 && (s <= 728 ? slope > 0 : slope < 0), 'grade at ' + s)
    }
    previous = { s, y }
  }
  // At this way split the actual centreline deviates 1 m from the chord.
  const jointSurface = ray(junction, 0, 69, -1)
  for (const z of [-6.4, 6.4]) near(ray(junction, z, 69, -1), jointSurface)
  for (const s of [556, 577.25, 608, 728, 848, 878.75, 900]) {
    for (const z of [-6.3, -1.6, 1.6, 6.3]) {
      const y = ray(s, z, 69, -1)
      const overhead = ray(s, z, y + 0.1, 1)
      assert.ok(overhead === undefined || overhead - y > 5.5, 'obstruction at ' + s)
    }
  }
})

test('Z2 has 14 spans, a 344 m main opening, level suspended tie and 117 m arch crown', () => {
  const ground = []
  for (let i = 0; i < positions.count; i++) {
    if (positions.getY(i) === 0) {
      ground.push(new T.Vector3().fromBufferAttribute(positions, i).sub(start).dot(along))
    }
  }
  const groups = []
  for (const s of ground.sort((a, b) => a - b)) {
    if (!groups.length || s - groups.at(-1).at(-1) > 15) groups.push([])
    groups.at(-1).push(s)
  }
  assert.equal(groups.length - 1, 14)
  const supports = groups.map((g) => (g[0] + g.at(-1)) / 2)
  near(supports[5], 556)
  near(supports[6] - supports[5], 344)
  near(bridge.heightM, 117)
  near(new T.Box3().setFromObject(object).max.y, 117)
  for (const z of [-7.45, 7.45]) {
    near(ray(728, z, 130, -1), 117)
    for (const s of [599, 611, 728, 845, 857]) near(ray(s, z, 0, 1) - 1.9, 61.3)
  }
})

test('Z2 raised edge walks retain open rails and a high mesh screen inside the mapped deck', () => {
  // Halfway between posts on an approach, away from the cantilever steel.
  const s = 91.8
  const road = ray(s, 0, 69, -1)
  for (const side of [-1, 1]) {
    const edge = (aboveRoad) => {
      const p = start.clone().lerp(split, s / junction).setY(road + aboveRoad)
      const cast = new T.Raycaster(p, right.clone().multiplyScalar(side), 0, 8)
      return cast.intersectObject(object)[0]?.distance
    }
    near(ray(s, side * 6.49, 69, -1), road)
    near(ray(s, side * 7.25, 69, -1), road + 0.18)
    // The lower truss can extend beyond the edge of the walkway.
    assert.ok((ray(s, side * 7.8, 69, -1) ?? -Infinity) < road - 1)
    near(edge(0.59), 6.53)
    near(edge(1.08), 6.545)
    // A sideways ray through the opening reaches the outside screen.
    near(edge(0.82), 7.69)
    near(edge(2.4), 7.69)
    assert.equal(edge(2.55), undefined)
  }
  const { alphaMap, alphaTest } = object.children[0].material
  assert.ok(alphaMap.isDataTexture && alphaTest > 0)
  assert.equal(geometry.attributes.uv.count, positions.count)
  const { data } = alphaMap.image
  const coverage = data.filter((value) => value > 0).length / data.length
  assert.ok(coverage > 0.1 && coverage < 0.35, 'mostly open mesh')
  assert.ok(bridge.sources.includes('https://www.mapillary.com/app/?pKey=906973281017491'))
})
