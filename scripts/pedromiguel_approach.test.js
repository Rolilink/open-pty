// SPDX-License-Identifier: MIT
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Box3, Color, Triangle, Vector2, Vector3} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const files = new URL('../models/skyline/', import.meta.url)
const plan = JSON.parse(readFileSync(new URL('pedromiguel.plan.json', files)))
const origin = [-10173, -5178]
const placements = {
  pedro: [15, 27],
  pedroequipos: [19.32, 17.88],
  pedrovia: [16.70, 17.24706],
  pedroparadas: [20.13932, 16.39009],
  pedronaves: [22.71424, 15.85576],
  pedropatio: [16.59, 15.39382]
}
const point = (x, z) => new Vector2(x, z)
const points = key => plan.features[key].points.map(([x, z]) => point(x-origin[0], z-origin[1]))
const project = p => point(p.x, p.z)
const normal = d => point(-d.y, d.x)
const offset = (p, d, s) => p.clone().addScaledVector(d, s)
const mix = (a, b, t) => a.clone().lerp(b, t)
const cross = (a, b) => a.cross(b)
const vec = (p, y) => new Vector3(p.x, y, p.y)
const location = p => `(${(p.x+origin[0]).toFixed(2)}, ${(p.y+origin[1]).toFixed(2)})`
const close = (actual, expected, tolerance, label) =>
  assert(Math.abs(actual-expected) <= tolerance, `${label}: ${actual} vs ${expected} m (±${tolerance})`)

const cellSize = 8
const cell = n => Math.floor(n/cellSize)
const bucketKey = (i, j) => `${i},${j}`
const isFinish = (...finishes) => f => finishes.includes(f.finish)
const any = () => true

async function load(id) {
  const bytes = Uint8Array.from(readFileSync(new URL(id+'.glb', files)))
  const {scene} = await new GLTFLoader().parseAsync(bytes.buffer, '')
  // All six scenes share an X/Z origin. Keep that translated frame for
  // triangle calculations and apply each independent vertical placement.
  scene.position.y = placements[id][0]
  scene.updateMatrixWorld(true)
  const bounds = new Box3().setFromObject(scene)
  const faces = []
  const buckets = new Map()
  scene.traverse(mesh => {
    if (!mesh.isMesh) return
    const {attributes: {position, color}, index} = mesh.geometry
    const vertex = i => index ? index.getX(i) : i
    for (let i = 0; i < (index?.count ?? position.count); i += 3) {
      const ids = [vertex(i), vertex(i+1), vertex(i+2)]
      const vertices = ids.map(j => new Vector3().fromBufferAttribute(position, j).applyMatrix4(mesh.matrixWorld))
      const [a, b, c] = vertices.map(project)
      const u = b.clone().sub(a), v = c.clone().sub(a)
      const det = cross(u, v)
      const j = ids[0]
      const finish = new Color().setRGB(color.getX(j), color.getY(j), color.getZ(j)).getHexString()
      const face = {triangle: new Triangle(...vertices), vertices, a, u, v, det, finish}
      faces.push(face)
      for (let x = cell(Math.min(a.x,b.x,c.x)); x <= cell(Math.max(a.x,b.x,c.x)); x++) {
        for (let z = cell(Math.min(a.y,b.y,c.y)); z <= cell(Math.max(a.y,b.y,c.y)); z++) {
          const key = bucketKey(x,z)
          if (!buckets.has(key)) buckets.set(key, [])
          buckets.get(key).push(face)
        }
      }
    }
  })
  return {bounds, faces, buckets}
}

const scenes = Object.fromEntries(await Promise.all(Object.keys(placements).map(async id => [id, await load(id)])))
const {pedro, pedroequipos, pedrovia, pedroparadas, pedronaves, pedropatio} = scenes
const nearby = (scene, p) => scene.buckets.get(bucketKey(cell(p.x),cell(p.y))) ?? []

// Project onto the actual export triangles, using both windings so the
// same probe can find soffits, footing bottoms and running surfaces.
function hits(scene, p, accept = any) {
  const result = []
  for (const f of nearby(scene, p)) {
    if (Math.abs(f.det) < 1e-9 || !accept(f)) continue
    const d = p.clone().sub(f.a)
    const s = cross(d, f.v)/f.det, t = cross(f.u, d)/f.det
    const edge = Math.min(s,t,1-s-t)
    if (edge < -1e-6) continue
    const [a,b,c] = f.vertices
    result.push({y: a.y+s*(b.y-a.y)+t*(c.y-a.y), edge})
  }
  return result
}

function top(scene, p, accept) {
  return Math.max(...hits(scene,p,accept).map(h => h.y))
}

function hasPoint(scene, p, y, accept, tolerance = .002) {
  const target = vec(p,y), closest = new Vector3()
  // Check immediately adjacent cells as well, for contacts on cell edges.
  return [-tolerance,0,tolerance].some(dx => [-tolerance,0,tolerance].some(dz =>
    nearby(scene, point(p.x+dx,p.y+dz)).some(f => accept(f) &&
      f.triangle.closestPointToPoint(target,closest).distanceTo(target) <= tolerance)))
}

function segments(line) {
  return line.slice(1).flatMap((b,i) => {
    const a = line[i], length = a.distanceTo(b)
    return length > .001 ? [{a,b,length,axis: b.clone().sub(a).divideScalar(length)}] : []
  })
}

function nearest(line, p) {
  let best = {distance: Infinity}
  for (const {a, length, axis} of line) {
    const t = p.clone().sub(a).dot(axis)
    const q = offset(a,axis,Math.max(0,Math.min(length,t)))
    const distance = p.distanceTo(q)
    if (distance < best.distance) best = {distance,q,axis}
  }
  return best
}

function inside(p, ring) {
  let result = false
  for (const {a,b} of ring) {
    if ((a.y > p.y) !== (b.y > p.y) && p.x < a.x+(p.y-a.y)*(b.x-a.x)/(b.y-a.y)) result = !result
  }
  return result
}

function* samples({a,b,length}, maxStep) {
  const n = Math.ceil(length/maxStep)
  for (let i = 0; i < n; i++) yield mix(a,b,(i+.5)/n)
}

const highway = segments(points('w620917934'))
const services = new Map(plan.regions.pedrovia.refs.map(key => [key,segments(points(key))]))
const buildings = new Map(Object.entries(plan.features)
  .filter(([,f]) => f.tags.building)
  .map(([key]) => [key,segments(points(key))]))
const paved = isFinish('65696b','767979','b8b6a9') // binder, weathered aisle, rail/gate apron
const skin = isFinish('65696b','767979','b8b6a9','9c9e99','859d55','8ea65d')

test('pinned plan and native vertical placements', () => {
  assert.equal(plan.pin,'1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55')
  const modeled = ['pedronaves','pedropatio'].flatMap(id => plan.regions[id].refs)
  assert.equal(buildings.size,15)
  assert.deepEqual(modeled.toSorted(),[...buildings.keys()].toSorted())
  assert.equal(services.size,24)
  for (const [id, [base,height]] of Object.entries(placements)) {
    if (plan.regions[id]) assert.deepEqual(plan.regions[id].base,origin,id)
    close(scenes[id].bounds.min.y,base,.0002,id+' base')
    close(scenes[id].bounds.max.y,base+height,.0002,id+' crown')
  }
})

const lockAngle = -.7286780409702214
function lockPoint(u, v) {
  return point(Math.cos(lockAngle)*u-Math.sin(lockAngle)*v,-Math.sin(lockAngle)*u-Math.cos(lockAngle)*v)
}
const quay = isFinish('b9b6a9')
const rail = isFinish('adb6b4')
const wheel = isFinish('192126')
const shelterFoot = isFinish('979487')
const stations = [
  ['spur crane',-101,[[-195,48.269],[8.871,48.220]],false,2.16],
  ['upper median',-54,[[-195,3.213],[175.895,3.937]],false,2.24],
  ['upper bank',-52,[[-195,45.316],[220,44.330]],true,2.24],
  ['lower median',209,[[175.895,3.937],[220,3.733]],true,2.24],
  ['lower bank',208,[[-195,45.316],[220,44.330]],false,2.24]
]

test('five sets of truck treads meet the released rail heads on the dry deck', () => {
  for (const [name,u,[[a,b],[c,d]],reverse,pivot] of stations) {
    const slope = (d-b)/(c-a)
    const bearing = lockAngle+Math.atan(slope)+(reverse ? Math.PI : 0)
    const centre = lockPoint(u,b+(u-a)*slope)
    const axis = point(Math.cos(bearing),-Math.sin(bearing))
    for (const truck of [-pivot,pivot]) {
      for (const axle of [-.53,.53]) {
        for (const side of [-.762,.762]) {
          const p = offset(offset(centre,axis,truck+axle),normal(axis),side)
          const h = top(pedro,p,rail)
          const label = `${name} wheel at ${location(p)}`
          close(h-top(pedro,p,quay),.15,.002,label+' rail above deck')
          assert(hasPoint(pedroequipos,p,h,wheel),label+' tread misses rail')
          assert(!hasPoint(pedroequipos,p,h-.012,wheel),label+' tread cuts rail')
        }
      }
    }
  }
})

test('equipment shelter aprons bear on the quay and leave an open approach', () => {
  for (const [u,v,reverse] of [[-62,6.26,false],[207,-7.93,true]]) {
    const at = (s,t) => lockPoint(u+(reverse?-s:s),v+(reverse?-t:t))
    for (const [s,t] of [[0,.93],[-1.81,-.93],[-1.81,.93],[1.81,-.93],[1.81,.93]]) {
      const p = at(s,t), h = top(pedro,p,quay)
      assert(hasPoint(pedroequipos,p,h,shelterFoot),`Apron edge misses quay at ${location(p)}`)
    }
    for (const x of [-1.09,1.09]) {
      for (const z of [-.609,.609]) {
        const p = at(x+.0595,z), floor = top(pedro,p,quay)+.14
        assert(hasPoint(pedroequipos,p,floor,isFinish('e8e9e1')),
          `Canopy upright misses slab at ${location(p)}`)
        assert(hasPoint(pedroequipos,p,floor+2.32,isFinish('e8e9e1')),
          `Canopy upright misses roof bearing at ${location(p)}`)
      }
    }
    const p = at(-.6,-.37), floor = top(pedro,p,quay)+.14
    const above = hits(pedroequipos,p).map(h => h.y).filter(y => y > floor+.02)
    close(top(pedroequipos,p,isFinish('cecbb9')),floor,.002,'Equipment apron top')
    assert(Math.min(...above)-floor > 2.1 && Math.min(...above)-floor < 2.4,
      `Equipment canopy clearance at ${location(p)}`)
  }
})

for (const [key,line] of services) {
  test(`${key} service pavement follows the pinned way and clears occupied envelopes`, () => {
    let covered = 0
    for (const segment of line) {
      for (const p of samples(segment,1.4)) {
        const distance = nearest(highway,p).distance
        // The retained highway owns the end of the throat. Its simplified
        // envelope can clip a little farther back than the unsimplified way.
        if (distance < 6.2) continue
        assert(Number.isFinite(top(pedrovia,p,paved)),`Missing pavement at ${location(p)}`)
        covered++
        for (const side of [-1.35,0,1.35]) {
          const q = offset(p,normal(segment.axis),side)
          if (nearest(highway,q).distance < 6.2) continue
          if ([...buildings.values()].some(ring => inside(q,ring) || nearest(ring,q).distance < .13)) continue
          // At sharp flat-ended joins the centre has coverage but an
          // offset from the current segment can be past the adjacent cut.
          if (side && Math.min(q.distanceTo(segment.a),q.distanceTo(segment.b)) < 2.4) continue
          const crossings = hits(pedrovia,q,paved)
          assert(crossings.length,`Missing lane surface at ${location(q)}`)
          assert(crossings.filter(h => h.edge > 1e-5).length <= 1,
            `Stacked service surfaces at ${location(q)}`)
        }
      }
    }
    assert(covered > 0,`${key} has no sampled approach outside the retained highway`)
  })
}

test('highway core stays clear and the service throat keeps a continuous grade', () => {
  for (const segment of highway) {
    for (const p of samples(segment,2)) {
      for (const side of [-4.5,0,4.5]) {
        const q = offset(p,normal(segment.axis),side)
        assert.equal(hits(pedrovia,q,skin).length,0,`Service skin in highway core at ${location(q)}`)
      }
    }
  }
  // The modeled throat on w62161271 ends in the retained highway.
  // Check its continuity up to the cut without flattening the approach.
  const line = services.get('w62161271')
  const profile = line.flatMap(segment => [...samples(segment,.25)])
    .map(p => ({p, distance: nearest(highway,p).distance, y: top(pedrovia,p,paved)}))
    .filter(row => row.distance > 6.2 && row.distance < 11)
  assert(profile.length >= 5,'Missing paved highway approach')
  for (const [i,row] of profile.entries()) {
    assert(Number.isFinite(row.y),`Missing throat at ${location(row.p)}`)
    if (i && row.p.distanceTo(profile[i-1].p) < .4) {
      assert(Math.abs(row.y-profile[i-1].y) < .18,`Step in highway approach at ${location(row.p)}`)
    }
  }
})

test('junction overlaps and concrete crossing aprons have one continuous wearing surface', () => {
  const gate = points('w62161163')[0]
  const apron = isFinish('b8b6a9')
  const crossing = pedrovia.faces.filter(f => apron(f) && Math.abs(f.det) > .002)
    .map(f => project(f.triangle.getMidpoint(new Vector3())))
    .filter(p => p.distanceTo(gate) > 8.15)
  assert(crossing.length > 0,'Missing concrete rail approach aprons outside the gate')
  for (const p of crossing) {
    const a = top(pedrovia,p,apron)
    // Across boundaries between track apron and asphalt/aisle, the surface
    // should stay seated on the local grade. Do not require a level crossing.
    for (const [dx,dz] of [[.18,0],[-.18,0],[0,.18],[0,-.18]]) {
      const q = point(p.x+dx,p.y+dz)
      const contact = hits(pedrovia,q,skin)
      if (contact.length === 0) continue // exposed edge of the clipped ribbon
      close(Math.max(...contact.map(h => h.y)),a,.10,`Crossing apron step at ${location(q)}`)
    }
  }

  let overlaps = 0
  const routes = [...services.values()]
  for (const [i,line] of routes.entries()) {
    for (const segment of line) {
      for (const p of samples(segment,.8)) {
        if (nearest(highway,p).distance < 6.2) continue
        if (!routes.slice(i+1).some(other => nearest(other,p).distance < 1.05)) continue
        if ([...buildings.values()].some(ring => inside(p,ring) || nearest(ring,p).distance < .13)) continue
        const surface = hits(pedrovia,p,paved)
        assert(surface.length && surface.filter(h => h.edge > 1e-5).length <= 1,
          `Broken or duplicated junction pavement at ${location(p)}`)
        overlaps++
      }
    }
  }
  assert(overlaps > 0,'No shared service envelopes sampled')
})

const patioRoof = isFinish('a65347','929b9b','3b5361','b8b8a9')
// The plinth is one broad face triangulated by Blender. Threshold treads
// and window sills share its finish, so use the lowest matching surface.
const patioFloor = isFinish('c1bcad')
const floorTop = (model,p) => Math.min(...hits(model,p,patioFloor).map(h => h.y))
const hallRoofs = ['8dabbc','587891','a8b9c0','a8b9c0']
const yardShelters = new Set(['w1524319394','w1524319392'])

for (const id of ['pedronaves','pedropatio']) {
  for (const [i,key] of plan.regions[id].refs.entries()) {
    test(`${key} footprint contains its real roof and bearings`, () => {
      const ring = buildings.get(key)
      const patio = id === 'pedropatio', model = scenes[id]
      const roof = patio ? patioRoof : isFinish(hallRoofs[i])
      const x = ring.map(s => s.a.x), z = ring.map(s => s.a.y)
      const low = point(Math.min(...x),Math.min(...z)), high = point(Math.max(...x),Math.max(...z))
      let tested = 0, covered = 0
      const step = Math.min(1.8,Math.min(high.x-low.x,high.y-low.y)/8)
      for (let x = low.x+step*.37; x < high.x; x += step) {
        for (let z = low.y+step*.43; z < high.y; z += step) {
          const p = point(x,z)
          if (!inside(p,ring)) continue
          tested++
          if (patio && !Number.isFinite(floorTop(model,p))) continue
          const h = top(model,p,roof)
          if (!Number.isFinite(h)) continue
          covered++
          if (patio) {
            const floor = floorTop(model,p)
            assert(h-floor > 2.6 && h-floor < 7,`Roof/floor separation at ${location(p)}: roof ${h}, floor ${floor}`)
            if (yardShelters.has(key) && nearest(ring,p).distance > 1) {
              const obstructions = hits(model,p).filter(hit => hit.y > floor+.08 && hit.y < floor+2.1)
              assert.equal(obstructions.length,0,`Blocked shelter interior at ${location(p)}`)
            }
          }
        }
      }
      assert(tested >= 12,`Too few footprint probes for ${key}`)
      // Patio rings can lose up to one third to road/rail/channel trims.
      // The industrial hall roofs retain the survey outline, including the notch.
      assert(covered/tested >= (patio ? .65 : .97),`Roof coverage ${covered}/${tested}`)

      if (yardShelters.has(key)) {
        // The steel color also appears on beams and soffits. Only near-
        // vertical faces that span the floor plane can serve as columns.
        const posts = model.faces.filter(f => f.finish === '45545b' && Math.abs(f.det) < .002)
          .filter(f => {
            const p = project(f.triangle.getMidpoint(new Vector3()))
            if (!inside(p,ring)) return false
            const floor = floorTop(model,p)
            const limits = new Box3().setFromPoints(f.vertices)
            return limits.min.y < floor && limits.max.y > floor+2.1
          })
        const sides = ring.filter(edge => posts.some(f =>
          nearest([edge],project(f.triangle.getMidpoint(new Vector3()))).distance < .65))
        assert(sides.length >= 2,`Shelter columns do not seat on multiple sides of ${key}`)
      }

      const wall = patio ? isFinish('a39d8b') : isFinish('eeeae1','d9dfe1','19548b')
      const bearings = model.faces.filter(f => wall(f) && Math.abs(f.det) < .06)
        .filter(f => {
          const bounds = new Box3().setFromPoints(f.vertices)
          const p = project(bounds.getCenter(new Vector3()))
          if (patio) {
            return inside(p,ring) || nearest(ring,p).distance < .015
          }
          return nearest(ring,p).distance < 1.1
        })
        .map(f => {
          const lower = f.vertices.toSorted((a,b) => a.y-b.y)[0]
          const p = project(lower)
          return {p,y:lower.y,rise:Math.max(...f.vertices.map(v => v.y))-lower.y}
        })
        .filter(f => patio
          ? f.rise > .26 && hasPoint(model,f.p,f.y+f.rise,patioFloor,.025)
          : f.rise > 1.9 && f.y < [30.64,29.73,26.28,28.56][i]-.8)
      assert(bearings.length >= 3,`Missing foundation or bearing walls for ${key}`)

      // Measure at the adjacent verge, where it reaches the building
      // margin. The road axis may be several metres downhill. Extrapolate
      // from the last 20 cm of the actual verge to the bearing point.
      for (const {p,y} of bearings) {
        const path = [...services.values()].map(line => nearest(line,p)).sort((a,b) => a.distance-b.distance)[0]
        if (path.distance > 3.8 || path.distance < .40) continue
        const toward = path.q.clone().sub(p).normalize()
        for (const gap of [.15,.25,.35]) {
          const edge = top(pedrovia,offset(p,toward,gap),skin)
          const back = top(pedrovia,offset(p,toward,gap+.20),skin)
          if (!Number.isFinite(edge) || !Number.isFinite(back)) continue
          const adjoining = edge+(edge-back)*gap/.20
          assert(y < adjoining+.23,
            `Foundation above adjoining verge at ${location(p)} (${y.toFixed(3)} vs ${adjoining.toFixed(3)} m)`)
          break
        }
      }
    })
  }
}

const stopDims = {
  n4365601534: [2.60,2.10],
  n4365601533: [3.62,2.66,2.49],
  n4200926890: [2.30,1.94],
  n4365601520: [3.15,2.98],
  n4365601535: [3.44,2.55,2.31],
  n4365601536: [2.46,2.04],
  n13046794625: [2.08,1.84],
  n13046794626: [2.37,2.01]
}
const stopTop = isFinish('c6beb0'), footing = isFinish('958f80')
const zebra = isFinish('ecebe0'), paintNode = 'n11718293935'

// Recover the real boundary from the horizontal triangles, ignoring
// internal triangulation edges. Top faces use welded coordinates even
// when the GLB has different vertex indices on the neighboring face.
function boundary(faces) {
  const edges = new Map()
  for (const {vertices:[a,b,c]} of faces) {
    for (const [p,q] of [[a,b],[b,c],[c,a]]) {
      const key = [p,q].map(v => v.toArray().map(x => x.toFixed(4)).join(',')).sort().join('/')
      edges.set(key,edges.has(key) ? null : [project(p),project(q)])
    }
  }
  return [...edges.values()].filter(Boolean).flatMap(edge => segments(edge))
}

function stopFrame(key) {
  const [node] = points(key)
  // The mapped pole can be across a bucket boundary from its pad.
  const own = pedroparadas.faces.filter(f => stopTop(f) &&
    f.vertices.every(v => project(v).distanceTo(node) < 10))
  assert(own.length,`Missing boarding pad near ${key}`)
  const front = boundary(own).sort((a,b) => b.length-a.length)[0]
  assert(front,`Missing boarding edge for ${key}`)
  const middle = mix(front.a,front.b,.5)
  const left = normal(front.axis)
  const inward = Number.isFinite(top(pedroparadas,offset(middle,left,.4),stopTop)) ? left : left.negate()
  const axis = normal(inward)
  // Blender uses left(outbound) for the inward offset. X/Z reverses that
  // handedness. Keep the along-kerb direction for the asymmetric pole.
  return {front,middle,inward,at: (x,z) => offset(offset(middle,axis,x),inward,z)}
}

for (const [key,[half,depth,roofHalf]] of Object.entries(stopDims)) {
  test(`${key} boarding pad has supported edges and a walkable front`, () => {
    assert(plan.regions.pedroparadas.refs.includes(key))
    assert.equal(plan.features[key].tags.highway,'bus_stop')
    const {front,middle,at} = stopFrame(key)
    close(front.length,2*half,.005,'Boarding edge length')
    for (const x of [-half+.28,0,half-.28]) {
      for (const z of [.07,.42,depth-.06]) {
        const p = at(x,z)
        const y = top(pedroparadas,p,stopTop)
        const bottom = top(pedroparadas,p,footing)
        assert(y-bottom > .17,`Pad does not extend below its tread at ${location(p)}`)
        assert(Number.isFinite(bottom),`Missing pad bearing at ${location(p)}`)
        if (z < .5) {
          assert(hits(pedroparadas,p).every(h => h.y < y+.025 || h.y > y+2.15),
            `Blocked boarding frontage at ${location(p)}`)
        }
      }
      close(top(pedroparadas,at(x,depth-.06),stopTop)-top(pedroparadas,at(x,.07),stopTop),
        .012*(depth-.13),.002,'Pad crossfall')
    }
    if (nearest(highway,middle).distance < 12) {
      // Nearest unsimplified OSM line, sampled at the centre of the kerb.
      close(nearest(highway,middle).distance,6.41,.95,'Kerb to pinned highway axis')
    }
    if (roofHalf) {
      const support = isFinish('334945')
      const [x, z] = [roofHalf-.23,.63]
      for (const s of [-1,1]) {
        for (const d of [z,depth-.21]) {
          const p = at(s*x,d), floor = top(pedroparadas,p,stopTop)
          assert(hasPoint(pedroparadas,offset(p,front.axis,.037),floor-.025,support,.004),
            `Shelter post does not seat in pad at ${location(p)}`)
        }
      }
      // Two intermediate rear posts carry the same sheet and rear rails.
      for (const s of [-1,1]) {
        const p = at(s*x/3,depth-.21)
        assert(hasPoint(pedroparadas,offset(p,front.axis,.037),
          top(pedroparadas,p,stopTop)-.025,support,.004),`Rear support at ${location(p)}`)
      }
      for (const s of [-1,0,1]) {
        const p = at(s*roofHalf*.75,.30), y = top(pedroparadas,p,stopTop)
        const overhead = hits(pedroparadas,p).map(h => h.y).filter(h => h > y+.025)
        assert(Math.min(...overhead)-y > 2.15 && Math.min(...overhead)-y < 2.8,
          `Missing or obstructed canopy bay at ${location(p)}`)
      }
    }
  })
}

test('offsite Esclusas crossing paint spans the highway core between the two pads', () => {
  assert(plan.regions.pedroparadas.refs.includes(paintNode))
  assert.equal(plan.features[paintNode].tags.highway,'crossing')
  const [centre] = points(paintNode)
  assert(nearest(highway,centre).distance > 100,'Crossing belongs to the offsite highway tail')
  const stripes = pedroparadas.faces.filter(zebra)
  const edge = boundary(stripes).sort((a,b) => b.length-a.length)[0]
  assert(edge,'Missing painted crossing')
  const axis = edge.axis, across = normal(axis)
  for (let i = 0; i < 10; i++) {
    const stripe = i*1.04-4.68
    for (const x of [-1.45,0,1.45]) {
      const y = top(pedroparadas,offset(offset(centre,axis,x),across,stripe),zebra)
      assert(Number.isFinite(y),`Stripe ${i+1} missing near ${location(centre)}`)
      assert.equal(hits(pedroparadas,offset(offset(centre,axis,x),across,stripe+.4),zebra).length,
        0,`Stripe ${i+1} spills into the gap`)
    }
  }
  const pads = ['n4365601533','n4365601534'].map(key => stopFrame(key).middle)
  const sides = pads.map(p => p.clone().sub(centre).dot(across))
  assert(sides[0]*sides[1] < 0,'Offsite boarding pads must be on opposite sides')
  const paintGrade = top(pedroparadas,offset(centre,across,.52),zebra)
  for (const [i,p] of pads.entries()) {
    assert(Math.abs(sides[i]) > 5.5 && Math.abs(sides[i]) < 9,
      `Offsite kerb outside the shoulder band at ${location(p)}`)
    // Paint is draped and the two pads sit at different chainages around
    // a bend. This checks relative elevation, not the unexported deck.
    close(top(pedroparadas,p,stopTop),paintGrade,1.25,'Offsite pad near painted highway grade')
  }
})
