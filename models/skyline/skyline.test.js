import assert from 'node:assert/strict'
import test from 'node:test'
import * as THREE from 'three'
import { build } from './index.js'

test('skyline landmarks are independent, geolocated, ground-centred metre models', () => {
  const records = build(THREE)
  const second = build(THREE)
  assert.deepEqual(
    records.slice(0, 2).map((r) => r.name),
    ['F&F Tower', 'JW Marriott Panama'],
  )
  const ids = new Set()
  for (const [i, r] of records.entries()) {
    const { name, lat, lon, object, heightM, sources, replaces } = r
    assert.ok(lat > 8.9 && lat < 9.1 && lon > -79.6 && lon < -79.4, name)
    assert.ok(sources.length >= 2 && sources.every((s) => new URL(s).protocol === 'https:'))
    for (const id of replaces) {
      assert.match(id, /^[wr]\d+$/)
      assert.ok(!ids.has(id), id)
      ids.add(id)
    }
    assert.equal(object.name, name)
    assert.ok(object.isGroup && object.position.length() === 0)
    assert.notEqual(object, second[i].object)
    const bounds = new THREE.Box3().setFromObject(object)
    assert.equal(bounds.min.y, 0)
    assert.ok(bounds.containsPoint(new THREE.Vector3()), name)
    assert.ok(Math.abs(bounds.max.y - heightM) < 0.001, name)
  }
})

test('one indexed draw per tower, finite data and non-degenerate triangles', () => {
  for (const { name, object } of build(THREE)) {
    assert.equal(object.children.length, 1)
    const mesh = object.children[0]
    assert.ok(mesh.isMesh && mesh.material.vertexColors)
    const { attributes, index } = mesh.geometry
    for (const attribute of Object.values(attributes)) {
      assert.equal(attribute.count, attributes.position.count)
      assert.ok(attribute.array.every(Number.isFinite), name)
    }
    assert.ok(index.count / 3 < 10000, name)
    const tri = new THREE.Triangle()
    for (let i = 0; i < index.count; i += 3) {
      tri.setFromAttributeAndIndices(attributes.position, index.getX(i), index.getX(i + 1), index.getX(i + 2))
      assert.ok(tri.getArea() > 1e-6, name + ' triangle ' + i / 3)
    }
  }
})

// Sample opposing corners in metres from the OSM ways cited in README.md.
// Validating both axes catches a mirrored footprint even with correct bounds.
test('ground corners agree with the matched OSM footprint within simplification error', () => {
  const landmarks = build(THREE)
  const corners = {
    w383703904: [
      [5, -29],
      [28, 9],
    ],
    w886544488: [
      [51, -51],
      [-49, 38],
    ],
    w336197255: [
      [-4, -53],
      [33, 18],
    ],
    w387006639: [
      [21, -43],
      [-14, 52],
    ],
    w386075633: [
      [-35, -35],
      [35, 35],
    ],
    w548994115: [
      [18, -38],
      [-33, -30],
    ],
  }
  for (const [id, points] of Object.entries(corners)) {
    const record = landmarks.find((r) => r.replaces.includes(id))
    assert.ok(record, id)
    for (const way of record.replaces) {
      assert.ok(record.sources.includes('https://www.openstreetmap.org/way/' + way.slice(1)))
    }
    const p = record.object.children[0].geometry.attributes.position
    for (const [x, z] of points) {
      let nearest = Infinity
      for (let i = 0; i < p.count; i++) {
        if (p.getY(i) === 0) nearest = Math.min(nearest, Math.hypot(x - p.getX(i), z - p.getZ(i)))
      }
      assert.ok(nearest < 6, id + ' corner error ' + nearest)
    }
  }
})
