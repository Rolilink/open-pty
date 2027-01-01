// SPDX-License-Identifier: CC0-1.0

import assert from 'node:assert/strict'
import { test } from 'node:test'
import { districtTransit } from '../src/district_transit.js'

class MockBatch {
  faces = []
  tint(color) { this.color = color }
  triangle(...vertices) { this.faces.push({ color: this.color, vertices }) }
  quad(a, b, c, d) {
    this.triangle(a, b, c)
    this.triangle(a, c, d)
  }
}

const eps = 1e-8
const x = 83.5
const z = -24.25
const grade = 13.7
const parent = 123
const node = 456
const version = 7

function draw(kind, angle = 0, groundHeight = grade) {
  const batch = new MockBatch()
  const calls = []
  const handled = districtTransit(batch, [kind, x, z, angle, parent, node, version], (...args) => {
    calls.push(args)
    return groundHeight
  })
  assert.equal(handled, true)
  assert.deepEqual(calls, [[x, z]])
  return batch.faces
}

function local([east, up, south], angle, groundHeight) {
  const a = angle * Math.PI / 180
  const dx = east - x
  const dz = south - z
  return [dx * Math.cos(a) + dz * Math.sin(a), -dx * Math.sin(a) + dz * Math.cos(a),
    up - groundHeight]
}

function bounds(vertices) {
  return [0, 1, 2].map(axis => {
    const values = vertices.map(vertex => vertex[axis])
    return [Math.min(...values), Math.max(...values)]
  })
}

function normal([a, b, c]) {
  const [u, v, h] = b.map((value, i) => value - a[i])
  const [p, q, r] = c.map((value, i) => value - a[i])
  return [v * r - h * q, h * p - u * r, u * q - v * p]
}

// Existing fixture limits in [U, V, height above supplied grade].
const lampKey = (Math.imul(Math.round(x * 31), 73856093) ^
  Math.imul(Math.round(z * 23), 19349663) ^ parent ^ node) >>> 0
const lampTop = 5.69 + 1.17 * ((lampKey % 199) / 199)
const envelopes = {
  bus_shelter: [[-1.52, 1.52], [-1.0205, .909], [.26, 3.52]],
  bus_stop: [[-.28, .28], [-.0705, .051], [.34, 3.38]],
  bench: [[-.835, .835], [-.412, .2445], [-.02, 1.19]],
  lamp: [[-.185, .185], [-1.505, .06], [-.17, lampTop]],
  traffic_signals: [[-.23, .23], [-.2275, .19], [-.20, 3.91]],
  bicycle_parking: [[-.47, .47], [-.34, .34], [-.10, .92]],
  waste_basket: [[-.265, .265], [-.23, .23], [-.12, .98]]
}

for (const [kind, limits] of Object.entries(envelopes)) {
  test(`${kind} has finite triangles within the original envelope at two rotations and grades`, t => {
    const unrotated = draw(kind)
    const rotated = draw(kind, 117, -3.25)
    assert.deepEqual(draw(kind), unrotated)
    assert.equal(rotated.length, unrotated.length)
    assert.ok(unrotated.length > 0)
    if (kind === 'bus_shelter') assert.ok(unrotated.length < 235)
    if (kind === 'lamp') assert.ok(unrotated.length < 30)

    const vertices = []
    for (const [i, face] of unrotated.entries()) {
      assert.equal(face.color, rotated[i].color)
      assert.ok(Number.isInteger(face.color) && face.color >= 0 && face.color <= 0xffffff)
      const points = face.vertices.map(vertex => local(vertex, 0, grade))
      assert.ok(points.flat().every(Number.isFinite))
      assert.ok(Math.hypot(...normal(points)) > eps, 'triangle has positive area')
      rotated[i].vertices.forEach((vertex, j) => {
        local(vertex, 117, -3.25).forEach((value, axis) => {
          assert.ok(Math.abs(value - points[j][axis]) < eps)
        })
      })
      vertices.push(...points)
    }
    const extents = bounds(vertices)
    extents.forEach(([low, high], axis) => {
      assert.ok(low >= limits[axis][0] - eps && high <= limits[axis][1] + eps)
    })
    assert.ok(Math.abs(extents[2][0] - limits[2][0]) < eps, 'preserve grade offset')
    t.diagnostic(`${unrotated.length} triangles, U/V/height (m) ${JSON.stringify(
      extents.map(pair => pair.map(value => Number(value.toFixed(4))))
    )}`)
  })
}

test('shelter preserves an open boarding face and an outward-facing canopy', () => {
  const faces = draw('bus_shelter').map(({ vertices }) => vertices.map(v => local(v, 0, grade)))
  const front = faces.filter(vertices => vertices.some(([, v]) => v < -.33))
  assert.ok(front.length > 0)
  for (const vertices of front) {
    assert.ok(vertices.every(([, , h]) => h > 3.19))
  }
  const fullCanopy = front.filter(vertices => vertices.some(([, v]) => v > .9))
  assert.ok(fullCanopy.some(face => normal(face)[2] > 0), 'top faces upward')
  assert.ok(fullCanopy.some(face => normal(face)[2] < 0), 'underside faces downward')
  assert.ok(front.some(face => normal(face)[1] < -eps), 'front fascia faces the street')
})

test('other kinds return false without sampling grade or changing the batch', () => {
  const batch = new MockBatch()
  for (const kind of ['shelter', 'street_lamp', 'tree', 'constructor', '__proto__']) {
    assert.equal(districtTransit(batch, [kind, x, z, 0, parent, node, version], () => {
      assert.fail('unsupported fixture sampled grade')
    }), false)
  }
  assert.deepEqual(batch.faces, [])
  assert.equal(batch.color, undefined)
})
