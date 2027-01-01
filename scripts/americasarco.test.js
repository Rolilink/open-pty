// SPDX-License-Identifier: MIT
// Z2 #1580. Road and footway axes © OpenStreetMap contributors, ODbL 1.0.
// https://www.openstreetmap.org/copyright
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import * as THREE from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {roadDecks} from '../src/decks.js'
import {districtTerrain} from '../src/district_relief.js'
import {buildRoad} from '../src/roadway.js'
import {surfaces} from './cinta_probes.mjs'

const file = path => readFileSync(new URL(path, import.meta.url))
const json = path => JSON.parse(file(path))
function bytes(path) {
  const buffer = file(path)
  return buffer.buffer.slice(buffer.byteOffset, buffer.byteOffset + buffer.byteLength)
}

const origin = [-4939.12, -1.5, 2960.62]
const [westId, eastId, southId, northId] = [863696429, 147612377, 1294803418, 1294803421]
const ids = [westId, eastId, southId, northId]
const {ways, ties} = roadDecks(json('../public/decks.json'))
const selection = ids.map(id => {
  const way = ways.find(row => row.id === id)
  assert.ok(way, `Missing released deck w${id}`)
  return way
})
const [west, east, south, north] = selection
assert.deepEqual(west.points.at(-1), east.points.at(-1), 'West and east deck joint')
const roadPoints = [...west.points, ...east.points.slice(0, -1).reverse()]
const crownIndex = roadPoints.reduce((highest, point, i) => point[1] > roadPoints[highest][1] ? i : highest, 0)
assert.ok(crownIndex > 0, 'Expected an interior roadway crown')

function segment(a, b) {
  const dx = b[0] - a[0], dz = b[2] - a[2]
  const length = Math.hypot(dx, dz)
  assert.ok(length > 0, 'Deck axis has a repeated point')
  return {
    length,
    at(t, offset) {
      return [
        a[0] + t * dx - offset * dz / length,
        a[1] + t * (b[1] - a[1]),
        a[2] + t * dz + offset * dx / length,
      ]
    },
  }
}

const spans = roadPoints.slice(1).map((point, index) => segment(roadPoints[index], point))
let station = -spans.slice(0, crownIndex).reduce((sum, span) => sum + span.length, 0)
for (const span of spans) {
  span.start = station
  station += span.length
}
const westEnd = spans[0].start
const eastEnd = station
function at(s, offset = 0) {
  const span = spans.find(row => s < row.start + row.length) ?? spans.at(-1)
  return span.at((s - span.start) / span.length, offset)
}

const manager = new THREE.LoadingManager()
manager.setURLModifier(url => {
  throw new Error(`Bridge GLB must use embedded geometry and finishes (resource ${url})`)
})
const {scene: body} = await new GLTFLoader(manager).parseAsync(bytes('../models/skyline/americasarco.glb'), '')
body.position.set(...origin)
body.updateMatrixWorld(true)
const bodySurface = surfaces([body])
const released = buildRoad(THREE, selection)
released.updateMatrixWorld(true)
const deck = released.getObjectByName('Pavement')
assert.ok(deck, 'Road builder produced no pavement')
const pavement = surfaces([deck])

// Reuse the pinned district DSM and released abutment ties. Keep local
// grade separate from engineered deck levels and the navigation datum.
const ground = districtTerrain(json('../public/relief/grid.json'),
  bytes('../public/relief/heights.bin'), ties, bytes('../public/relief/districts.bin'))

const coords = point => point.map(value => value.toFixed(2)).join(', ')
const hits = ([x,,z]) => [...bodySurface(x, z), ...bodySurface(x, z, -1)]

// Keep the most severe example per check so a bad span yields a location
// and a measurement, even if it intersects hundreds of probe rays.
function checks() {
  const failures = new Map()
  return {
    require(label, shortfall, point, detail) {
      if (shortfall > 0 && shortfall > (failures.get(label)?.shortfall ?? 0)) {
        failures.set(label, {shortfall, message: `${label} at XYZ (${coords(point)}): ${detail}`})
      }
    },
    finish() {
      assert.equal(failures.size, 0, [...failures.values()].map(row => row.message).join('\n'))
    },
  }
}

test('retains the placed bridge envelope, floor girders and both raised ribs', () => {
  const bounds = new THREE.Box3().setFromObject(body, true)
  const [wx,,wz] = west.points[0], [ex,,ez] = east.points[0]
  assert.ok(
    Math.abs(bounds.min.x - wx) < 5 && Math.abs(bounds.max.x - ex) < 5 &&
    Math.abs(bounds.max.z - wz) < 10 && Math.abs(bounds.min.z - ez) < 10 &&
    Math.abs(bounds.min.y - origin[1]) < .05 && bounds.max.y >= 115 && bounds.max.y <= 118,
    `Unexpected bridge envelope XYZ (${coords(bounds.min.toArray())}) to (${coords(bounds.max.toArray())})`,
  )
  const check = checks()
  for (let s = westEnd + 1; s < eastEnd - 1; s += 1) {
    for (const offset of [-6.36, -2.21, 2.21, 6.36]) {
      const point = at(s, offset)
      const supported = hits(point).some(y => y >= point[1] - 2.2 && y <= point[1] - .5)
      check.require(`Floor girder at offset ${offset} m`, Number(!supported), point,
        'missing bearing steel within 0.5–2.2 m below road')
    }
  }
  for (let s = -155; s <= 155; s += 1) {
    for (const offset of [-9.8, 9.8]) {
      const point = at(s, offset)
      const spring = at(Math.sign(s) * 176)[1] + 15.5
      const expected = 116 + (spring - 116) * (s / 176) ** 2
      const retained = hits(point).some(y => Math.abs(y - expected) < 1.4)
      check.require(`Upper rib at offset ${offset} m`, Number(!retained), point,
        `missing continuous steel around Y ${expected.toFixed(2)} m`)
    }
  }
  for (const [walk, outer] of [[south, -1], [north, 1]]) {
    for (let i = 5; i < walk.points.length - 5; i += 8) {
      const span = segment(walk.points[i - 1], walk.points[i])
      const retained = [.79, .82, .85, .88, .91].some(offset => {
        const point = span.at(.5, outer * offset)
        return hits(point).some(y => Math.abs(y - point[1] - 2.86) <= .14)
      })
      check.require(`Outer screen crown w${walk.id}`, Number(!retained), span.at(.5, outer * .85),
        'missing the top rail above the outside walk edge')
    }
  }
  check.finish()
})

test('retains both released carriageways and outer walks with clear headroom', t => {
  assert.deepEqual(selection.map(way => [way.width, way.lanes, way.footway]),
    [[13.5, 4, false], [13.5, 4, false], [2, 1, true], [2, 1, true]])
  assert.deepEqual(deck.userData.decks.map(ref => [ref.id, ref.version, ref.footway]),
    selection.map(way => [way.id, way.version, way.footway]))
  const check = checks()
  for (const way of selection) {
    // Lane centers and lane/shoulder boundaries. Walks also get two edge rays.
    const offsets = way.footway ? [-.95, 0, .95] :
      [-6.65, -5.25, -3.5, -1.75, 0, 1.75, 3.5, 5.25, 6.65]
    const clearance = way.footway ? 2.4 : 5.5
    let minimum = Infinity, minimumAt
    for (let i = 1; i < way.points.length; i++) {
      const span = segment(way.points[i - 1], way.points[i])
      const count = Math.ceil(span.length / .5)
      // Probe both sides of every vertex, including the common road joint.
      for (let j = 0; j <= count + 1; j++) {
        const t = j === 0 ? .01 : j > count ? .99 : (j - .5) / count
        for (const offset of offsets) {
          const point = span.at(t, offset)
          const elevations = pavement(point[0], point[2])
          const y = elevations.reduce((closest, h) =>
            Math.abs(h - point[1]) < Math.abs(closest - point[1]) ? h : closest, Infinity)
          const gap = Math.abs(y - point[1])
          check.require(`Pavement continuity w${way.id}`, gap - .12, point,
            `extruded surface differs by ${gap.toFixed(3)} m at offset ${offset} m`)
          if (!Number.isFinite(y)) continue
          const obstruction = Math.min(...hits(point).filter(h => h >= y - .04))
          if (obstruction - y < minimum) {
            minimum = obstruction - y
            minimumAt = [point[0], y, point[2]]
          }
          check.require(`Headroom w${way.id}`, clearance - (obstruction - y), [point[0], y, point[2]],
            `steel at Y ${obstruction.toFixed(2)} m gives ${(obstruction - y).toFixed(2)} m at offset ${offset} m (minimum ${clearance} m)`)
          const terrain = ground(point[0], point[2])
          check.require(`Ground intersects pavement w${way.id}`, terrain - y + .1, [point[0], y, point[2]],
            `district grade Y ${terrain.toFixed(2)} m, pavement Y ${y.toFixed(2)} m`)
        }
      }
    }
    if (minimumAt) t.diagnostic(`w${way.id} minimum sampled headroom ${minimum.toFixed(2)} m at XYZ (${coords(minimumAt)})`)
  }
  check.finish()
})

test('seats both banks and keeps the central ship passage open', t => {
  const check = checks()
  // Estimated bank sill stations and footprint interior from the new body.
  for (const [bank, s] of [['west', -708], ['east', 895]]) {
    for (const offset of [-7, 0, 7]) {
      const point = at(s, offset)
      const terrain = ground(point[0], point[2])
      const levels = hits(point).filter(y => y < point[1] - .5)
      const base = Math.min(...levels), top = Math.max(...levels)
      check.require(`${bank} sill floats`, base - terrain - .25, [point[0], terrain, point[2]],
        `lowest structural face Y ${base.toFixed(2)} m`)
      check.require(`${bank} sill is buried`, terrain + .25 - top, [point[0], terrain, point[2]],
        `highest structural face below deck Y ${top.toFixed(2)} m`)
    }
  }
  // Interior of the first full bank spans, clear of the modeled bents.
  // This checks separation from the surface DSM wherever steel overhangs.
  for (const [bank, start, end] of [['west', -675, -635], ['east', 665, 790]]) {
    let gap = Infinity, atMinimum
    for (let s = start; s <= end; s += .5) {
      for (let offset = -9; offset <= 9; offset += .5) {
        const point = at(s, offset)
        const terrain = ground(point[0], point[2])
        const underside = Math.min(...hits(point))
        if (underside - terrain < gap) {
          gap = underside - terrain
          atMinimum = [point[0], underside, point[2]]
        }
      }
    }
    assert.ok(atMinimum, `No underside found in the ${bank} bank span`)
    check.require(`${bank} bank underside clearance`, 5.5 - gap, atMinimum,
      `${gap.toFixed(2)} m over district grade (minimum 5.5 m)`)
    t.diagnostic(`${bank} bank minimum sampled underside clearance ${gap.toFixed(2)} m at XYZ (${coords(atMinimum)})`)
  }
  // Across the central 200 m and beyond both trusses. This is a scene
  // clearance envelope measured from modeled sea level (Y=0).
  let minimum = Infinity, minimumAt
  for (let s = -100; s <= 100; s += .5) {
    for (let offset = -14; offset <= 14; offset += .5) {
      const point = at(s, offset)
      const terrain = ground(point[0], point[2])
      const levels = hits(point)
      // A pier extending from below water through the clearance envelope
      // also blocks the passage, including when its top is above 60 m.
      const underside = levels.some(y => y >= 0) ? Math.min(...levels) : Infinity
      if (underside < minimum) {
        minimum = underside
        minimumAt = [point[0], underside, point[2]]
      }
      check.require('Terrain intrudes into ship passage', terrain - .25,
        [point[0], terrain, point[2]], 'terrain rises above the modeled water surface')
      check.require('Steel intrudes into ship passage', 60 - underside,
        [point[0], underside, point[2]], 'structure enters the 60 m scene clearance envelope')
    }
  }
  if (minimumAt) t.diagnostic(`Lowest sampled steel over ship passage at XYZ (${coords(minimumAt)})`)
  check.finish()
})
