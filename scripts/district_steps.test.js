// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { districtSteps } from '../src/district_steps.js'

const concrete = 0xbcb4a4
const steel = 0x586362
const close = (a, b, tolerance = 1e-8) => assert.ok(Math.abs(a - b) <= tolerance, `${a} vs ${b}`)

function mesh(points, width, ground, options) {
  const faces = []
  districtSteps({
    tint(color) { this.color = color },
    quad(...vertices) { faces.push({ color: this.color, vertices }) }
  }, points, width, ground, options)
  for (const { color, vertices: [a, b, c, d] } of faces) {
    for (const p of [a, b, c, d]) assert.ok(p.every(Number.isFinite))
    for (const normal of [cross(a, b, c), cross(a, c, d)]) {
      assert.ok(Math.hypot(...normal) > 1e-9, 'nonzero triangle area')
      if (color === concrete) assert.ok(normal[1] > 0, 'visible walking surface')
    }
  }
  return faces
}

function cross(a, b, c) {
  const [x, y, z] = b.map((v, i) => v - a[i])
  const [u, v, w] = c.map((q, i) => q - a[i])
  return [y * w - z * v, z * u - x * w, x * v - y * u]
}

const walking = faces => faces.filter(f => f.color === concrete).map(f => f.vertices)

function risersBetween(tops) {
  const rises = []
  for (let i = 1; i < tops.length; i++) {
    const [a, , , d] = tops[i]
    const [, b, c] = tops[i - 1]
    assert.deepEqual([a[0], a[2], d[0], d[2]], [b[0], b[2], c[0], c[2]], 'shared seam')
    const dy = a[1] - b[1]
    if (dy) rises.push(dy)
  }
  return rises
}

function gradeSeam(tops, start, end, ground) {
  const [a, , , d] = tops[0]
  const [, b, c] = tops.at(-1)
  for (const [p, q, [x, z]] of [[a, d, start], [b, c, end]]) {
    close((p[0] + q[0]) / 2, x)
    close((p[2] + q[2]) / 2, z)
    close(p[1], ground(x, z) + .36, .03)
    close(q[1], p[1])
  }
}

test('mapped counts, outgoing riser winding, and exact grade ties on a straight run', () => {
  for (const slope of [.31, -.31]) {
    const points = [[0, 0], [10, 0]], ground = x => 25 + slope * x
    const faces = mesh(points, 1.4, ground, { count: 18 })
    const tops = walking(faces)
    const rises = risersBetween(tops)
    assert.equal(rises.length, 18)
    gradeSeam(tops, ...points, ground)
    for (const [a, b, c, d] of tops) {
      assert.equal(a[1], b[1])
      assert.equal(a[1], c[1])
      assert.equal(a[1], d[1])
      close(a[2] - d[2], 1.4)
      assert.ok(b[0] - a[0] >= .24)
    }
    const fronts = faces.filter(({ vertices }) => vertices.every(v => v[0] === vertices[0][0])
      && vertices[0][0] > 0 && vertices[0][0] < 10)
    assert.equal(fronts.length, 18)
    for (const { vertices: [a, b, c] } of fronts) {
      assert.equal(Math.sign(cross(a, b, c)[0]), -Math.sign(slope))
    }
  }
})

test('undulating grade retains uphill and downhill treads with bounded rises', () => {
  const points = [[0, 0], [24, 0]]
  const ground = x => 12 + 1.18 * Math.sin(x / 3)
  const tops = walking(mesh(points, 1.3, ground, { count: null }))
  gradeSeam(tops, ...points, ground)
  const rises = risersBetween(tops)
  assert.ok(rises.some(y => y > 0) && rises.some(y => y < 0))
  assert.ok(rises.every(y => Math.abs(y) >= .05 - 1e-8 && Math.abs(y) <= .24 + 1e-8))
  for (const [a, b, c, d] of tops) {
    const x = (a[0] + b[0] + c[0] + d[0]) / 4
    close((a[1] + b[1]) / 2, ground(x) + .36, .26)
  }
})

test('switchback joins and landings are continuous with rails confined to flights', () => {
  const points = [[0, 0], [8, 0], [8, 2.4], [1, 2.4]]
  const ground = (x, z) => 8 + .35 * x + .18 * z
  const bare = mesh(points, 1.4, ground, { count: 29 })
  const faces = mesh(points, 1.4, ground, { count: 29, rail: true })
  assert.deepEqual(mesh([...points].reverse(), 1.4, ground, { count: 29, rail: true }), faces)
  assert.deepEqual(faces.filter(f => f.color !== steel), bare)
  const tops = walking(faces)
  gradeSeam(tops, points[0], points.at(-1), ground)
  assert.equal(risersBetween(tops).length, 29)
  const rails = faces.filter(f => f.color === steel).flatMap(f => f.vertices)
  assert.ok(rails.length > 0)
  assert.ok(rails.every(([x]) => x < 7), 'rail and post ends leave the turn clear')
  for (const bend of points.slice(1, -1)) {
    const sections = tops.filter(quad => [[quad[0], quad[3]], [quad[1], quad[2]]].some(([a, b]) =>
      Math.hypot((a[0] + b[0]) / 2 - bend[0], (a[2] + b[2]) / 2 - bend[1]) < 1e-8))
    assert.equal(sections.length, 2)
    assert.ok(sections.flat().every(p => p[1] === sections[0][0][1]), 'level turn')
  }
})

test('flat grade, duplicates, and short or incompatible grades avoid fake steps and slivers', () => {
  const points = [[0, 0], [0, 0], [4, 0], [4, 0], [4, 3]]
  const flat = walking(mesh(points, 1.2, (x, z) => 10 + .01 * (x + z), { count: 40, rail: true }))
  assert.deepEqual(risersBetween(flat), [])
  gradeSeam(flat, points[0], points.at(-1), (x, z) => 10 + .01 * (x + z))
  assert.deepEqual(mesh([[0, 0], [0, 0]], 1.2, () => 10), [])
  const short = walking(mesh([[0, 0], [.19, 0]], 1.2, x => 2 * x, { count: 4 }))
  assert.equal(short.length, 1)
  assert.deepEqual(risersBetween(short), [])
  gradeSeam(short, [0, 0], [.19, 0], x => 2 * x)
})

test('short legs next to skewed turns have upward triangles and continuous seams', () => {
  for (const points of [
    [[0, 0], [9, 0], [9.05, 0], [11, 3]],
    [[0, 0], [9, 0], [8.65, .055], [2, 2]],
    [[0, 0], [.001, 0], [9, 0], [9.002, 0]]
  ]) {
    const ground = (x, z) => .39 * x + .22 * Math.sin(2 * z)
    const faces = mesh(points, .45, ground, { rail: true, count: 22 })
    assert.deepEqual(mesh([...points].reverse(), .45, ground, { rail: true, count: 22 }), faces)
    const tops = walking(faces)
    risersBetween(tops)
    gradeSeam(tops, points[0], points.at(-1), ground)
  }
})

test('long straight flight scales with its risers, including an infeasible mapped count', t => {
  const points = [[0, 0], [180, 0]], ground = x => 4 + .32 * x
  const faces = mesh(points, 1.4, ground, { count: 1 })
  const tops = walking(faces)
  const rises = risersBetween(tops)
  assert.equal(rises.length, 240)
  assert.ok(faces.length <= 5 * tops.length + 2)
  gradeSeam(tops, ...points, ground)
  t.diagnostic(`${rises.length} risers, ${faces.length} quads, rise ${Math.min(...rises).toFixed(3)}–${Math.max(...rises).toFixed(3)} m over 180 m`)
})
