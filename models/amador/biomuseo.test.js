import test from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import { build } from './index.js'

const sites = build(T)
const {name, lat, lon, object, heightM, heightBasis, sources, replaces} = sites[0]
const [mesh] = object.children
const {index, attributes: {position, normal, color}} = mesh.geometry
const east = (lon + 79.545) * 109967
const south = (8.9325 - lat) * 110601

test('Biomuseo replaces the museum building only and identifies its height basis', () => {
  assert.equal(sites.length, 1)
  assert.equal(name, 'Biomuseo')
  assert.deepEqual(replaces, ['w74450873'])
  assert.equal(heightBasis, 'Model estimate')
  assert.equal(sources[0], 'https://www.openstreetmap.org/way/74450873')
  assert.ok(sources.some(url => url.startsWith('https://commons.wikimedia.org/wiki/File:')))
  assert.ok(sources.every(url => new URL(url).protocol === 'https:'))
  assert.equal(new Set(sources).size, sources.length)
})

test('one indexed, pickable draw centered at grade with the height of the crown', () => {
  assert.ok(object.isGroup && object.name === name)
  assert.equal(object.children.length, 1)
  assert.ok(mesh.isMesh && mesh.material.vertexColors && mesh.castShadow && mesh.receiveShadow)
  assert.equal(mesh.material.side, T.FrontSide)
  assert.ok(index.count > 0 && index.count % 3 === 0 && index.count / 3 < 5000)
  assert.ok(index.array instanceof Uint16Array)
  const bounds = new T.Box3().setFromObject(object)
  const center = bounds.getCenter(new T.Vector3())
  const size = bounds.getSize(new T.Vector3())
  assert.ok(Math.hypot(center.x, center.z, bounds.min.y) < 1e-4)
  assert.ok(Math.abs(size.x - 84) < 2 && Math.abs(size.z - 110) < 2)
  assert.ok(Math.abs(bounds.max.y - heightM) < 0.005 && heightM > 27 && heightM < 30)
  for (const attr of [position, normal, color]) {
    assert.equal(attr.count, position.count)
    assert.equal(attr.itemSize, 3)
    assert.ok(attr.array.every(Number.isFinite))
  }
  assert.ok(color.array.every(v => v >= 0 && v <= 1))
})

test('mapped corners survive centering, including the recessed east and west wings', () => {
  // Decimetre samples of OSM way 74450873 at the design datum.
  const corners = [[5.6,12.5],[19.8,8.6],[30.5,34.9],[-13.8,59.1],[-11.9,77.3],
    [65.1,58.7],[64.9,71.2],[42.4,117.5],[60.5,109.8]]
  for (const [x,z] of corners) {
    let error = Infinity
    for (let i = 0; i < position.count; i++) {
      error = Math.min(error, Math.hypot(position.getX(i)+east-x, position.getZ(i)+south-z))
    }
    assert.ok(error < 0.06, 'misplaced corner ' + [x,z])
  }
})

test('closed shells, consistent winding, unit normals and no collapsed triangles', () => {
  // Weld by exact position for topology only, preserving the hard shading edges.
  const vertices = new Map()
  const unit = new T.Vector3()
  const ids = Array.from({length: position.count}, (_, i) => {
    assert.ok(Math.abs(unit.fromBufferAttribute(normal, i).length() - 1) < 1e-5)
    const key = unit.fromBufferAttribute(position, i).toArray().join(',')
    if (!vertices.has(key)) vertices.set(key, vertices.size)
    return vertices.get(key)
  })
  const edges = new Map(), tri = new T.Triangle(), face = new T.Vector3()
  for (let i = 0; i < index.count; i += 3) {
    const corners = index.array.subarray(i, i+3)
    assert.ok(corners.every(k => k < position.count))
    tri.setFromAttributeAndIndices(position, ...corners)
    assert.ok(tri.getArea() > 1e-5, 'collapsed triangle ' + i/3)
    tri.getNormal(face)
    for (let j = 0; j < 3; j++) {
      assert.ok(unit.fromBufferAttribute(normal, corners[j]).dot(face) > 0)
      const a = ids[corners[j]], b = ids[corners[(j+1)%3]]
      const key = Math.min(a,b) * vertices.size + Math.max(a,b)
      const direction = a < b ? 1 : -1
      if (!edges.has(key)) edges.set(key, direction)
      else {
        assert.equal(edges.get(key), -direction, 'misoriented or repeated edge at ' + i/3)
        edges.set(key, 0)
      }
    }
  }
  assert.ok([...edges.values()].every(v => v === 0), 'unpaired edge')
})

test('visible folds, overlapping canopy layers and open elevated atrium', () => {
  function scan(x,z) {
    const ray = new T.Raycaster(new T.Vector3(x-east,35,z-south), new T.Vector3(0,-1,0))
    return ray.intersectObject(mesh).map(hit => ({
      tint: new T.Color().fromBufferAttribute(color, hit.face.a).getHex(),
      y: hit.point.y,
    }))
  }
  for (const [x,z,tint,y] of [
    [17,31,0x0076d1,15.4], [45,25,0xffb50d,8.8], [17,49,0x61b535,19],
    [-11,65,0xff5621,13.4], [20.8,55.4,0xf11937,28.1], [27,74,0xffbb09,21.3],
    [55,65,0xe52337,16.4], [8,84,0xf11937,9.2], [42,103,0x009ee3,12.8],
  ]) {
    const [top] = scan(x,z)
    assert.equal(top.tint, tint, 'roof color at ' + [x,z])
    assert.ok(Math.abs(top.y - y) < 0.35)
  }
  const layers = scan(24,69)
  assert.deepEqual(layers.slice(0,3).map(hit => hit.tint), [0xf11937,0xffbb09,0x026fc6])
  assert.ok(layers[0].y - layers[2].y > 5)
  assert.deepEqual(scan(28,55).map(hit => Math.round(hit.y)), [25,20,4])
})
