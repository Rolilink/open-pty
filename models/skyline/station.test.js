import test from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { build } from './station.js'

// OSM contributors, ODbL. Independent local samples from panama-latest.osm.pbf
// projected relative to n13186119270 (scripts/city.py scales). See station.md.
const [station] = build(THREE)
const mesh = station.object.children[0]
const { index, attributes: { position } } = mesh.geometry

test('S1 replaces just the mapped station buildings and internal L1 crossing', () => {
  assert.deepEqual([station.lat, station.lon], [9.0300941, -79.5065495])
  assert.ok(station.object.isGroup && station.object.position.length() === 0)
  assert.equal(station.object.children.length, 1)
  assert.equal(station.heightM, mesh.geometry.boundingBox.max.y)
  assert.equal(mesh.geometry.boundingBox.min.y, 0)
  assert.deepEqual(station.replaces.slice().sort(), [
    'r19661996', 'w1328255087', 'w1328255088', 'w1328255089', 'w581769337',
    'w581769339', 'w581769341', 'w701417244', 'w701417245', 'w701608039',
  ])
  assert.deepEqual(station.replacesFootways, [684887070, 684887071, 684887072])
  assert.equal(station.replacesRoads, undefined)
  assert.ok(station.sources.includes('https://www.openstreetmap.org/relation/19661996'))
})

function triangles(check) {
  const t = new THREE.Triangle()
  for (let i = 0; i < index.count; i += 3) {
    t.setFromAttributeAndIndices(position, index.getX(i), index.getX(i+1), index.getX(i+2))
    check(t, i/3)
  }
}

test('S1 batches both halls into one finite indexed mesh with nonzero faces', () => {
  assert.ok(mesh.isMesh && index.count/3 < 22000)
  for (const attr of Object.values(mesh.geometry.attributes)) assert.ok(attr.array.every(Number.isFinite))
  triangles(t => assert.ok(t.getArea() > 1e-6))
})

test('S1 clears the 3.35 × 1.6 m guideways and trains along both lines and the yard crossing', () => {
  const tracks = [
    [1434622073,19,[[-20.608,49.306],[-14.593,31.986],[14.439,-52.79]]],
    [1434622075,19,[[20.168,-51.02],[12.459,-28.513],[-15.131,50.832]]],
    [684887065,12,[[84.565,-38.644],[172.428,-37.682]]],
    [1434179920,12,[[172.428,-37.682],[189.682,-37.638]]],
    [684887066,12,[[84.829,-56.373],[101.774,-55.842]]],
    [1434179918,12,[[101.774,-55.842],[189.935,-54.626]]],
    [684868250,12,[[-48.869,-66.703],[-30.065,-62.877],[0.77,-54.095],[33.364,-45.601],[51.794,-41.929],[68.037,-39.551],[84.565,-38.644]]],
    [1053790584,12,[[-48.122,-71.15],[-23.665,-67.312],[19.64,-64.348],[37.345,-62.147],[69.224,-57.324],[84.829,-56.373]]],
  ]
  // Test actual faces in each segment's local coordinates. Allow the top of
  // the station crossheads to touch the underside of the slab.
  for (const [id,rail,path] of tracks) {
    for (let i = 1; i < path.length; i++) {
      const [x,z] = path[i-1], [u,v] = path[i]
      const length = Math.hypot(u-x,v-z)
      const c = (u-x)/length, s = (v-z)/length
      const clear = new THREE.Box3(
        new THREE.Vector3(0, rail-1.599, -1.675),
        new THREE.Vector3(length, rail+5.3, 1.675),
      )
      triangles((t, j) => {
        for (const p of [t.a,t.b,t.c]) {
          const dx = p.x-x, dz = p.z-z
          p.set(dx*c+dz*s, p.y, dz*c-dx*s)
        }
        assert.ok(!clear.intersectsTriangle(t), 'w'+id+' segment '+i+' hits face '+j)
      })
    }
  }
})

function height(x, z, y = 40) {
  const ray = new THREE.Raycaster(new THREE.Vector3(x,y,z), new THREE.Vector3(0,-1,0))
  return ray.intersectObject(mesh)[0]?.point.y
}

test('S1 serves all four mapped platform lines beneath distinct canopies', () => {
  for (const [x,z,y] of [[3.893,3.036,20.1],[-6.158,0.028,20.1],
    [137.558,-52.259,13.1],[137.256,-41.868,13.1]]) {
    assert.ok(Math.abs(height(x,z,y+1)-y) < 0.05)
    assert.ok(height(x,z) > y+5)
  }
  assert.ok(height(0,0) > 31)
  assert.ok(height(137.3,-47) > 23)
  for (const [x,z] of [[-38,45],[1,57],[-10.4,-30],[25.9,-17.5],[-22,0],[35,13],[60,-11],[108,-21]]) {
    assert.ok(height(x,z) > 3, 'missing access or passage near '+[x,z])
  }
})
