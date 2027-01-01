// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { districtCourt } from '../src/district_courts.js'

function mockBatch() {
  const faces = []
  return {
    faces,
    tint(color) { this.color = color },
    triangle(a, b, c) { faces.push([this.color, a, b, c]) },
    quad(a, b, c, d) {
      this.triangle(a, b, c)
      this.triangle(a, c, d)
    },
  }
}

const cases = [
  ['basketball', [14, 8], [40, 25], 3.93],
  ['soccer', [16, 9], [120, 80], 2.53],
  ['multi', [18, 10], [55, 32], 3.93],
  ['tennis', [19, 8], [46, 26], 1.105],
  ['volleyball', [13, 7], [30, 20], 2.385],
]
const example = { sport: 'multi', x: 413, z: -216, angle: 31, length: 30, width: 17, id: 'synthetic' }
const flat = () => 15
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-8, [a, b].join(' versus '))

function local(court, [x, y, z]) {
  const a = court.angle * Math.PI / 180
  const dx = x - court.x, dz = z - court.z
  return [dx * Math.cos(a) + dz * Math.sin(a), y, -dx * Math.sin(a) + dz * Math.cos(a)]
}

function normal(a, b, c) {
  const [x, y, z] = b.map((p, i) => p - a[i])
  const [u, v, w] = c.map((p, i) => p - a[i])
  return [y * w - z * v, z * u - x * w, x * v - y * u]
}

for (const [sport, min, max, fixtureHeight] of cases) {
  test(sport + ' draws finite, bounded geometry at both size limits', t => {
    for (const [length, width] of [min, max]) {
      const court = { ...example, sport, length, width }
      const batch = mockBatch()
      assert.equal(districtCourt(batch, court, flat), true)
      const { faces } = batch
      t.diagnostic(length + ' × ' + width + ' m: ' + faces.length + ' triangles')
      assert.ok(faces.length > 0 && faces.length <= 1100)
      let top = -Infinity
      for (const [color, ...vertices] of faces) {
        assert.ok(Number.isInteger(color))
        assert.ok(Math.hypot(...normal(...vertices)) > 1e-9, 'degenerate triangle')
        for (const point of vertices) {
          assert.ok(point.every(Number.isFinite))
          const [u, y, v] = local(court, point)
          assert.ok(Math.abs(u) <= length / 2 + 1e-9)
          assert.ok(Math.abs(v) <= width / 2 + 1e-9)
          assert.ok(y >= 14.9 - 1e-9, 'geometry extends below slab skirt')
          top = Math.max(top, y)
        }
      }
      close(top, 15.20 + (sport === 'soccer' && length === min[0] ? 2.09 : fixtureHeight))
    }
  })
}

test('rejects unsupported, unusable and steep or irregular courts before drawing', () => {
  const batch = mockBatch()
  const noDraw = (extra, ground = flat) => {
    assert.equal(districtCourt(batch, { ...example, ...extra }, ground), false)
    assert.equal(batch.faces.length, 0)
    assert.equal(batch.color, undefined)
  }
  for (const sport of ['baseball', 'unknown', 'toString']) noDraw({ sport })
  for (const extra of [{ length: 17.99 }, { width: 9.99 }, { length: 56 },
    { width: 31, length: 30 }, { x: Infinity }, { angle: NaN }]) noDraw(extra)
  noDraw({}, x => x * .12)
  noDraw({}, () => NaN)
  noDraw({}, (x, z) => {
    const [u, , v] = local(example, [x, 0, z])
    return Math.abs(u - 3.75) < .01 && Math.abs(v - 17 / 8) < .01 ? .40 : 0
  })
})

test('rotation, nonplanar grade and paint share the same slab mesh', () => {
  const { x, z } = example
  const ground = (a, b) => {
    const [u, , v] = local(example, [a, 0, b])
    return 24 + .018 * u + .013 * v + .00075 * u * v
  }
  const batch = mockBatch()
  assert.equal(districtCourt(batch, example, ground), true)
  const repeat = mockBatch()
  assert.equal(districtCourt(repeat, example, ground), true)
  assert.deepEqual(repeat.faces, batch.faces)

  const slab = batch.faces.filter(([color]) => color === 0x687c77)
  const skirt = batch.faces.filter(([color]) => color === 0x525d57)
  const paint = batch.faces.filter(([color]) => color === 0xcac8af)
  assert.ok(slab.length && skirt.length && paint.length)
  assert.ok(slab.some(([, ...vertices]) =>
    vertices.some(([a, y, b]) => Math.hypot(a - x, b - z) < 1e-8 && Math.abs(y - 24.2) < 1e-8)))
  for (const [, ...vertices] of slab) {
    assert.ok(normal(...vertices)[1] > 0, 'slab must face up')
    for (const [a, y, b] of vertices) close(y, ground(a, b) + .20)
  }
  for (const [, ...vertices] of skirt) {
    const [nx, ny, nz] = normal(...vertices)
    close(ny, 0)
    assert.ok(nx * (vertices[0][0] - x) + nz * (vertices[0][2] - z) > 0, 'skirt must face out')
    for (const [a, y, b] of vertices) {
      assert.ok([-.10, .20].some(lift => Math.abs(y - ground(a, b) - lift) < 1e-8))
    }
  }

  for (const [, ...vertices] of paint) {
    assert.ok(normal(...vertices)[1] > 0, 'paint must face up')
    assert.ok(slab.some(([, a, b, c]) => {
      const [nx, ny, nz] = normal(a, b, c)
      return vertices.every(p => {
        const inside = [[a, b], [b, c], [c, a]].every(([start, end]) =>
          normal(start, end, p)[1] >= -1e-8)
        const surface = a[1] - (nx * (p[0] - a[0]) + nz * (p[2] - a[2])) / ny
        return inside && Math.abs(p[1] - surface - .012) < 1e-8
      })
    }), 'paint must clear a single slab triangle by 12 mm')
  }
})
