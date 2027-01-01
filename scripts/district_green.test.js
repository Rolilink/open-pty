// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import test from 'node:test'
import { districtGreen, districtGreenDistant } from '../src/district_green.js'

function mesh(draw, item, ground) {
  const faces = []
  const batch = {
    tint(color) {
      assert(Number.isInteger(color) && color >= 0 && color <= 0xffffff)
      this.color = color
    },
    triangle(a, b, c) {
      assert(Number.isInteger(this.color))
      faces.push({ color: this.color, points: [a, b, c] })
    },
    quad(a, b, c, d) {
      this.triangle(a, b, c)
      this.triangle(a, c, d)
    },
  }
  assert.equal(draw(batch, item, ground), true)
  return faces
}

const kinds = ['shade', 'tree', 'palm', 'shrub', 'grass', 'verge']
const ceilings = {
  shade: [30, 5.2, 8],
  tree: [28, 3.6, 8],
  palm: [28, 2.8, 7],
  shrub: [16, 1.1, .8],
  grass: [8, .5, .34],
  verge: [8, .9, .34],
}
const ground = (x, z) => 28 + .02 * x - .08 * z

function checkFaces(faces, origin, radiusLimit, heightLimit, tall) {
  const edges = new Map()
  let height = 0
  let radius = 0
  let volume = 0
  let touchesGrade = false
  for (const { points } of faces) {
    const local = points.map(point => {
      assert.equal(point.length, 3)
      assert(point.every(Number.isFinite))
      const [u, h, v] = point.map((value, i) => value - origin[i])
      const r = Math.hypot(u, v)
      assert(h >= 0 && h <= heightLimit)
      if (tall && h < 2.45) assert(r < .17, 'only the trunk foot is below the canopy clearance')
      assert(r <= radiusLimit)
      touchesGrade ||= h === 0
      radius = Math.max(radius, r)
      height = Math.max(height, h)
      return [u, h, v]
    })
    const [a, b, c] = local
    const [ux, uy, uz] = b.map((value, i) => value - a[i])
    const [vx, vy, vz] = c.map((value, i) => value - a[i])
    const normal = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx]
    assert(Math.hypot(...normal) > 1e-8, 'nondegenerate triangle')
    volume += normal.reduce((sum, component, i) => sum + component * a[i], 0)
    for (let i = 0; i < 3; i++) {
      const from = points[i].join(',')
      const to = points[(i + 1) % 3].join(',')
      const edge = from < to ? `${from}/${to}` : `${to}/${from}`
      edges.set(edge, (edges.get(edge) ?? 0) + (from < to ? 1 : -1))
    }
  }
  assert(touchesGrade)
  assert(volume > 0, 'closed geometry has outward winding')
  assert([...edges.values()].every(value => value === 0), 'each edge has opposing faces')
  return { radius, height }
}

test('six kinds stay within their triangle, grade and clearance budgets', t => {
  for (const [index, kind] of kinds.entries()) {
    const [triangleLimit, radiusLimit, heightLimit] = ceilings[kind]
    const tall = index < 3
    let total = 0
    let maxTriangles = 0
    let maxDistant = 0
    let maxRadius = 0
    let maxHeight = 0
    const profiles = new Set()
    const colors = new Set()
    for (let i = 0; i < 100; i++) {
      const x = 12.125 * i - 615
      const z = 541 - 5.13 * i
      const item = [kind, x, z, 22.3 * i - 480, 99 + i % 7, 4275207000 + i, i % 3]
      const origin = [x, ground(x, z), z]
      const near = mesh(districtGreen, item, ground)
      const far = mesh(districtGreenDistant, item, ground)
      assert(near.length <= triangleLimit)
      assert(far.length < near.length)
      const { radius, height } = checkFaces(near, origin, radiusLimit, heightLimit, tall)
      checkFaces(far, origin, radiusLimit, heightLimit, tall)
      profiles.add(`${radius.toFixed(2)}/${height.toFixed(2)}`)
      for (const { color } of near) colors.add(color)
      total += near.length
      maxTriangles = Math.max(maxTriangles, near.length)
      maxDistant = Math.max(maxDistant, far.length)
      maxRadius = Math.max(maxRadius, radius)
      maxHeight = Math.max(maxHeight, height)
    }
    const average = total / 100
    assert(average < (tall ? 32 : kind === 'shrub' ? 18 : 9))
    assert(profiles.size > 20)
    assert(colors.size > 4)
    t.diagnostic(`${kind} — ${total} triangles across 100 items, ${average} mean, ${maxTriangles} near max, ${maxDistant} distant max, ${maxRadius.toFixed(2)} m max radius, ${maxHeight.toFixed(2)} m max height`)
  }
})

test('output repeats and rotates with local u while sampling grade at the origin', () => {
  for (const draw of [districtGreen, districtGreenDistant]) {
    for (const kind of kinds) {
      const item = [kind, 21, -15, 0, 617, 4294967400, 2]
      let samples = 0
      const base = mesh(draw, item, (x, z) => {
        assert.deepEqual([x, z], [21, -15])
        samples++
        return -7
      })
      assert.equal(samples, 1)
      assert.deepEqual(mesh(draw, item, () => -7), base)
      const rotated = mesh(draw, [kind, 21, -15, 90, ...item.slice(4)], () => 13)
      const expected = base.flatMap(({ points }) => points.map(([x, y, z]) => [21 - (z + 15), y + 20, -15 + (x - 21)]))
      const actual = rotated.flatMap(({ points }) => points)
      assert.equal(actual.length, expected.length)
      assert.deepEqual(rotated.map(face => face.color), base.map(face => face.color))
      for (const [i, point] of actual.entries()) {
        assert(point.every((value, axis) => Math.abs(value - expected[i][axis]) < 1e-10))
      }
      const updated = mesh(draw, [...item.slice(0, 6), 3], () => -7)
      assert.notDeepEqual(updated, base)
    }
  }
})

test('unsupported objects fall through without reading grade or batch', () => {
  for (const draw of [districtGreen, districtGreenDistant]) {
    for (const kind of ['bench', 'lamp', 'bus_stop', 'TREE', '__proto__', undefined]) {
      assert.equal(draw(null, [kind], null), false)
    }
  }
})
