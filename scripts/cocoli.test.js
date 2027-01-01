// SPDX-License-Identifier: MIT
// Z3 #1583. Model elevations and dimensions are illustrative.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {grade} from './display_grade.mjs'
import {Box3, Color, Raycaster, Vector3} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const site = new URL('../models/skyline/', import.meta.url)
const {features, regions, pin, widths} = JSON.parse(readFileSync(new URL('cocoli.plan.json', site)))
const edge = JSON.parse(readFileSync(new URL('cocoliborde.plan.json', site)))
const edgeRefs = edge.regions.cocoliborde.refs
const refs = part => regions['cocoli' + part].refs
const ways = id => (features[id] ?? edge.features[id]).points
const ring = 'w424792996'
const tower = 'w516774940'
const bridges = ['w1286110502', 'w1286110503']
// Ordered upstream to downstream. The first two traces bound one leaf.
const traces = [424792994, 1181212814, 424792985, 424792982, 424792987,
  424792983, 424792991, 424792989, 846989478].map(id => 'w' + id)
const basins = refs('presas').filter(id => features[id].tags.water === 'basin')
const buildingParts = ['torre', 'naves', 'taller']
const buildings = buildingParts.flatMap(refs)
const roads = refs('vias')
const placements = {
  canal: [-7518, -1203, -1, 47.48],
  torre: [-7748, -1423, 28.34, 35.56],
  presas: [-7518, -1203, 0, 32.63926],
  naves: [-7518, -1203, 0, 37.88],
  taller: [-7518, -1203, 11.42, 24.44],
  borde: [-7518, -1203, 10.15502, 24.81856],
  vias: [-7518, -1203, 7.93484, 29.31516],
}
const [X, Z] = placements.canal
const C = .619 / Math.hypot(.619, .785), S = .785 / Math.hypot(.619, .785)
const world = (u, v) => [X + C*u - S*v, Z + S*u + C*v]
const civil = ([x, z]) => [C*(x-X) + S*(z-Z), -S*(x-X) + C*(z-Z)]
const knots = [[-805, 28.5], [-124, 28.5], [-32, 20.3], [349, 20.3],
  [394, 16.2], [422, 16.2], [462, 12.1], [800, 12.1]]
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v)*t)
const edges = line => line.slice(1).map((b, i) => [line[i], b])
const distance = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1])
const near = (value, expected, eps = .012) => Math.abs(value - expected) <= eps
function deck(u) {
  for (const [[a, h], [b, k]] of edges(knots)) {
    if (u <= b) return h + (k - h)*Math.max(0, (u - a)/(b - a))
  }
  return knots.at(-1)[1]
}

// The near mesh is batched by finish. Recover each bearing triangle's owner
// from its centroid and the pinned rings, independent of exported node names.
const workshopRings = refs('taller').map(id => {
  const ring = ways(id), xs = ring.map(p => p[0]), zs = ring.map(p => p[1])
  return {id, line: edges(ring), x0: Math.min(...xs), x1: Math.max(...xs),
    z0: Math.min(...zs), z1: Math.max(...zs)}
})
function workshopAt(x,z) {
  for (const {id,line,x0,x1,z0,z1} of workshopRings) {
    if (x<x0 || x>x1 || z<z0 || z>z1) continue
    let inside = false
    for (const [[ax,az],[bx,bz]] of line) {
      if ((az>z)!==(bz>z) && x < (bx-ax)*(z-az)/(bz-az)+ax) inside = !inside
    }
    if (inside) return id
  }
}

const scenes = {}, bins = new Map()
const finishesByColor = new Map()
for (const [kind, colors] of Object.entries({
  road: [0x797772, 0x716f6b, 0x87837c, 0x908e87],
  crossing: [0x7c7974],
})) {
  for (const hex of colors) finishesByColor.set(hex, kind)
}
const bin = n => Math.floor(n/8)
const binKey = (x, z) => x + z*10000
const corners = ways(ring).slice(0, -1)
const lockVertices = corners.map(() => Infinity)

for (const [part, [x, z, base, height]] of Object.entries(placements)) {
  const bytes = readFileSync(new URL('cocoli' + part + '.glb', site))
  const {scene} = await new GLTFLoader().parseAsync(new Uint8Array(bytes).buffer, '')
  scene.position.set(x, base, z)
  scene.updateMatrixWorld(true)
  scenes[part] = scene
  const bounds = new Box3().setFromObject(scene)
  assert.ok(near(bounds.min.y, base, .001) && near(bounds.max.y, base + height, .001), part)
  scene.traverse(mesh => {
    if (!mesh.isMesh) return
    const {index, attributes: {position, color}} = mesh.geometry
    const positions = Array.from({length: position.count}, (_, i) =>
      new Vector3().fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld))
    if (part === 'canal') {
      positions.forEach(({x, z}) => corners.forEach(([e, s], i) => {
        lockVertices[i] = Math.min(lockVertices[i], Math.hypot(x-e, z-s))
      }))
    }
    const rgb = new Color()
    const finishes = part === 'vias' || part === 'canal'
      ? Array.from({length: color.count}, (_, i) => finishesByColor.get(rgb.fromBufferAttribute(color, i).getHex()))
      : []
    for (let i = 0; i < (index?.count ?? position.count); i += 3) {
      const j = index ? index.getX(i) : i
      const a = positions[j]
      const b = positions[index ? index.getX(i + 1) : i + 1]
      const c = positions[index ? index.getX(i + 2) : i + 2]
      const ux = b.x-a.x, uz = b.z-a.z, vx = c.x-a.x, vz = c.z-a.z
      const det = ux*vz-uz*vx
      if (Math.abs(det) < 1e-8) continue
      const id = part === 'taller' ? workshopAt((a.x+b.x+c.x)/3,(a.z+b.z+c.z)/3) : undefined
      const tri = {a, ux, uz, vx, vz, det, dy: b.y-a.y, ey: c.y-a.y,
        part, id, finish: finishes[j], material: mesh.material.name}
      for (let k = bin(Math.min(a.x, b.x, c.x)); k <= bin(Math.max(a.x, b.x, c.x)); k++) {
        for (let l = bin(Math.min(a.z, b.z, c.z)); l <= bin(Math.max(a.z, b.z, c.z)); l++) {
          const key = binKey(k, l)
          if (!bins.has(key)) bins.set(key, [])
          bins.get(key).push(tri)
        }
      }
    }
  })
}

// Vertical ray intersections with both windings. The sky check also sees soffits.
function hits([x, z]) {
  const result = []
  for (const t of bins.get(binKey(bin(x), bin(z))) ?? []) {
    const dx = x-t.a.x, dz = z-t.a.z
    const u = (dx*t.vz-dz*t.vx)/t.det, v = (t.ux*dz-t.uz*dx)/t.det
    if (u >= -1e-8 && v >= -1e-8 && u+v <= 1+1e-8) {
      result.push({...t, y: t.a.y + u*t.dy + v*t.ey})
    }
  }
  return result.sort((a, b) => b.y-a.y)
}
const top = (row, part) => row.find(h => h.det < 0 && h.part === part)?.y
const sky = (row, height, allowance = .012) => !row.some(h => h.y > height + allowance)
const coords = p => p.map(n => n.toFixed(3)).join(', ')
const summary = row => row.slice(0, 5).map(h => `${h.part}/${h.finish ?? h.material}@${h.y.toFixed(4)}`).join(' ')
function checks(t) {
  let failures = 0
  const examples = new Map()
  return {
    check(ok, label, detail) {
      if (ok) return
      failures++
      const group = examples.get(label) ?? {count: 0, rows: []}
      group.count++
      if (group.rows.length < 4) group.rows.push(detail)
      examples.set(label, group)
    },
    done(detail) {
      t.diagnostic(detail)
      assert.equal(failures, 0, [...examples].map(([label, group]) =>
        `${label} (${group.count})\n  ${group.rows.join('\n  ')}`).join('\n'))
    },
  }
}

test('pinned IDs, lock ring and exclusive building and road ownership', () => {
  assert.equal(pin, '1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55')
  assert.equal(regions.cocolicanal.feature, ring)
  assert.equal(features[ring].v, 10)
  assert.equal(features[ring].tags.water, 'lock')
  assert.equal(ways(ring).length, 26)
  assert.deepEqual(ways(ring)[0], ways(ring).at(-1))
  assert.ok(lockVertices.every(gap => gap < .012), JSON.stringify(lockVertices))
  assert.deepEqual(refs('canal').toSorted(), [ring, ...traces, ...bridges].toSorted())
  assert.deepEqual(traces.map(id => features[id].v), [4, 1, 3, 3, 3, 3, 3, 3, 1])
  assert.ok(traces.every(id => features[id].tags.waterway === 'lock_gate'))
  assert.deepEqual(bridges.map(id => features[id].v), [1, 1])
  assert.deepEqual(buildingParts.map(part => refs(part).length), [3, 6, 57])
  assert.deepEqual(buildings.toSorted(), Object.keys(features).filter(id => features[id].tags.building).toSorted())
  assert.deepEqual(refs('presas').toSorted(), [...basins, ...refs('naves')].toSorted())
  assert.deepEqual(Object.keys(features).filter(id => features[id].tags.water === 'basin').toSorted(), basins.toSorted())
  assert.equal(basins.length, 9)
  assert.ok(basins.every(id => features[id].v === 3))
  assert.equal(roads.length, 30)
  for (const [part, ids] of [['canal', bridges], ['vias', roads]]) {
    assert.deepEqual(regions['cocoli' + part].suppress.toSorted(), ids.map(id => Number(id.slice(1))).toSorted())
  }
  const owned = [...bridges, ...roads].toSorted()
  assert.deepEqual(owned, Object.keys(features).filter(id => features[id].tags.highway === 'service').toSorted())
  assert.deepEqual(owned, Object.keys(widths).toSorted())
  assert.ok(owned.every(id => widths[id] === 4))
})

function atV(id, v) {
  const line = ways(id).map(civil).sort((a, b) => a[1]-b[1])
  const [[a, s], [b, t]] = edges(line).find(([, b]) => v <= b[1]) ?? edges(line).at(-1)
  return a + (b-a)*(v-s)/(t-s)
}

test('eight leaves on nine traces, nine channel levels and two raised crossings', t => {
  const {check, done} = checks(t)
  const grades = [26, 24.5, 23, 19, 15, 10.5, 6, 3.4, .58]
  const backing = [.0, 4.9, 3.15, 3.15, 3.15, 3.15, 3.15, 3.15]
  const axis = traces.slice(1)
  for (const v of [-19, .37, 19]) {
    const u = axis.map(id => atV(id, v))
    const waterPoints = [-749, ...u.slice(1).map((end, i) =>
      (end - backing[i+1] + u[i] + (i < 2 ? 0 : 3.15))/2), u.at(-1)+22]
    waterPoints.forEach((station, i) => {
      const p = world(station, v), row = hits(p)
      check(row[0]?.part === 'canal' && row[0].material === 'Glass' &&
        near(top(row, 'canal'), grades[i]) && sky(row, grades[i]),
      'stage surface / sky', `stage ${i+1} ${coords(p)} ${summary(row)}`)
    })
    axis.forEach((id, i) => {
      const center = u[i] - (i === 0 ? (u[i]-atV(traces[0], v))/2 : i === 1 ? 2.45 : 0)
      const p = world(center, v), row = hits(p)
      const grade = deck(center)
      const crown = grade - (i < 2 ? .28 : .11)
      const bottom = Math.min(grades[i], grades[i+1])-.65
      check(row.some(h => h.part === 'canal' && h.det < 0 && near(h.y, crown)) &&
        row.some(h => h.part === 'canal' && h.det > 0 && near(h.y, bottom)),
      'leaf face / underside', `${id} ${coords(p)} ${summary(row)}`)
      // At mid-depth the leaf must still block a longitudinal ray.
      const [x, z] = world(center-8, v)
      const ray = new Raycaster(new Vector3(x, (crown+bottom)/2, z), new Vector3(C, 0, S), 0, 8.2)
      const hit = ray.intersectObject(scenes.canal)[0]
      check(hit && hit.distance > 1 && hit.distance < 7.5, 'leaf lateral contact',
        `${id} v=${v} hit at ${hit?.distance}`)
    })
  }
  for (const id of bridges) {
    for (const v of [-33.92, -26, -11, .37, 15, 27, 33.92]) {
      for (const d of [-1.88, 0, 1.88]) {
        const p = world(atV(id, v)+d, v), row = hits(p)
        check(near(top(row, 'canal'), 28.55) && sky(row, 28.55) &&
          pavement(row,'canal').some(h => near(h.y,28.55)) &&
          row.some(h => h.part === 'canal' && h.det > 0 && near(h.y, Math.abs(v) < 29.5 ? 28.19 : 28.50)) &&
          !pavement(row,'vias').length,
        'crossing deck / ownership / sky', `${id} ${coords(p)} ${summary(row)}`)
      }
    }
    for (const s of [-1, 1]) {
      const v = s*34.08
      for (const d of [-1.75, 0, 1.75]) {
        const p = world(atV(id, v)+d, v), row = hits(p)
        check(row.some(h => h.part === 'vias' && h.finish === 'road' && near(h.y, 28.55)) &&
          near(top(row, 'presas'), 28.50) && sky(row, 28.55, .035),
        'crossing approach butt joint', `${id} ${coords(p)} ${summary(row)}`)
      }
    }
  }
  // Inside and outside each chamber rim. Check the water face below the
  // coping as well as the walkable apron immediately beyond it.
  for (const [u, level] of [[-582, 23], [-27, 15], [531, 6]]) {
    const banks = edges(ways(ring).map(civil)).filter(([a,b]) =>
      u > Math.min(a[0],b[0]) && u < Math.max(a[0],b[0]))
    assert.equal(banks.length, 2)
    for (const [a,b] of banks) {
      const v = mix(a,b,(u-a[0])/(b[0]-a[0]))[1], side = Math.sign(v)
      const p = world(u,v-side*.45), row = hits(p)
      const q = world(u,v+side*.76), apron = hits(q)
      check(near(top(row,'canal'),level) && sky(row,level) &&
        near(top(apron,'canal'),deck(u),.025), 'chamber water / apron edge',
      `u=${u} v=${v.toFixed(3)} ${summary(row)} / ${summary(apron)}`)
      const [x,z] = world(u,v-side*1.1)
      const ray = new Raycaster(new Vector3(x,level+.9,z), new Vector3(-S*side,0,C*side),0,2)
      const hit = ray.intersectObject(scenes.canal)[0]
      check(hit && near(hit.distance,1.1,.06), 'chamber wall face',
        `u=${u} v=${v.toFixed(3)} hit at ${hit?.distance}`)
    }
  }
  done('33 water probes, six chamber wall contacts, 24 leaf sections and 54 crossing probes')
})

test('both apron seams carry the three chamber grades and grade transitions', t => {
  const {check, done} = checks(t)
  let probes = 0
  for (const s of [-1, 1]) {
    for (let u = -804.63; u < 800; u += 2.71) {
      const grade = deck(u), p = world(u, s*33.982), q = world(u, s*34.018)
      if (bridges.some(id => Math.abs(u-atV(id, s*34)) < 2.2)) continue
      const inner = hits(p), outer = hits(q)
      check(near(top(inner, 'canal'), grade) && near(top(outer, 'presas'), grade) &&
        top(inner, 'presas') === undefined && top(outer, 'canal') === undefined,
      'apron seam support / ownership', `${coords(p)} / ${coords(q)} expected ${grade.toFixed(4)} ${summary(inner)} / ${summary(outer)}`)
      probes++
    }
  }
  done(`${probes} paired seam probes`)
})

test('both service crossings carry their rails all the way to the landings', t => {
  const {check, done} = checks(t)
  let posts = 0
  // A head-on camera can clip a return post. Check the actual exported
  // metal, including the first and last supports on both kerbs.
  for (const id of bridges) for (const side of [-1, 1]) {
    for (let i = 0; i <= 23; i++) {
      const v = -29.10 + i * 58.20 / 23
      // At each open end, sample 15 mm inside the 71 mm post so the
      // upper rail has a face under the probe even after cm quantization.
      const inside = v - (i === 23 ? .015 : i === 0 ? -.015 : 0)
      const p = world(atV(id, inside) + side * 2.17, inside)
      const row = hits(p).filter(h => h.part === 'canal')
      const face = (height, winding) =>
        row.some(h => near(h.y, height) && h.det * winding > 0)
      check(face(28.73, -1) && face(28.70, 1) && face(29.82, -1) &&
        face(29.81, 1) && face(29.875, -1), 'kerb, post and upper rail contact',
      `${id} support ${side}/${i} ${coords(p)} ${summary(row)}`)
      posts++
    }
  }
  done(`${posts} crossing posts checked at foot and head`)
})

function closest(p, a, b) {
  const dx = b[0]-a[0], dz = b[1]-a[1]
  const t = ((p[0]-a[0])*dx + (p[1]-a[1])*dz)/(dx*dx+dz*dz)
  return mix(a, b, Math.max(0, Math.min(1, t)))
}

function interior(id, count) {
  const line = ways(id), boundary = edges(line)
  const xs = line.map(p => p[0]), zs = line.map(p => p[1])
  const [west,east] = [Math.min(...xs),Math.max(...xs)]
  const [north,south] = [Math.min(...zs),Math.max(...zs)]
  const points = []
  for (let i = 0; i < 17; i++) {
    for (let j = 0; j < 17; j++) {
      const x = west + (east-west)*(i+.5)/17, z = north + (south-north)*(j+.5)/17
      const p = [x,z]
      let inside = false
      for (const [a, b] of boundary) {
        if ((a[1] > z) !== (b[1] > z) &&
          x < a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1])) inside = !inside
      }
      if (inside) points.push([p, Math.min(...boundary.map(([a,b]) => distance(p, closest(p,a,b))))])
    }
  }
  points.sort((a,b) => b[1]-a[1])
  const [center, clearance] = points[0]
  const selected = [center]
  for (const [p, margin] of points) {
    if (selected.length === count || margin < clearance*.35) break
    if (selected.every(q => distance(p,q) > clearance*.45)) selected.push(p)
  }
  assert.equal(selected.length, count, id)
  return selected
}

test('nine still basins and 66 distinct buildings have roof or water and ground contacts', t => {
  const {check, done} = checks(t)
  const levels = []
  for (const id of basins) {
    const level = Math.min(...ways(id).map(p => deck(civil(p)[0])))-1.8
    levels.push(level)
    for (const p of interior(id, 3)) {
      const row = hits(p)
      check(near(top(row, 'presas'), level) && row[0]?.material === 'Glass' &&
        sky(row, level), 'still basin surface / sky', `${id} ${coords(p)} ${summary(row)}`)
    }
  }
  assert.deepEqual(levels.toSorted((a,b) => a-b).map(y => y.toFixed(1)),
    ['10.3','10.3','10.3','18.5','18.5','18.5','26.7','26.7','26.7'])
  for (const part of buildingParts) {
    for (const id of refs(part)) {
      for (const p of interior(id, 2)) {
        const row = hits(p)
        const ground = top(row, 'presas')
        const owned = row.filter(h => h.part === part && (part !== 'taller' || h.id === id))
        const roof = top(owned, part)
        const footing = owned.findLast(h => h.det > 0)?.y
        const minRise = id === tower ? 30 : 1.5
        const embed = part === 'torre' ? (id === tower ? .16 : .07) : .10
        check(roof > ground+minRise && sky(row, roof), 'roof / owner / sky',
          `${id} ${coords(p)} ground=${ground} roof=${roof} ${summary(row)}`)
        check(footing <= ground-embed+.012 && footing >= placements[part][2]-.012, 'building footing',
          `${id} ${coords(p)} ground=${ground} underside=${footing} ${summary(row)}`)
      }
    }
  }
  done('27 basin probes and 132 building probes')
})

function nearestFrontage(line, outline) {
  let best = {gap: Infinity}
  const record = (road, wall) => {
    const gap = distance(road, wall)
    if (gap < best.gap) best = {road, wall, gap}
  }
  for (const [a,b] of edges(line)) {
    for (const [c,d] of edges(outline)) {
      record(a, closest(a,c,d))
      record(b, closest(b,c,d))
      record(closest(c,a,b), c)
      record(closest(d,a,b), d)
    }
  }
  return best
}

function pavement(row, part) {
  return row.filter(h => h.part === part && h.det < 0 &&
    h.finish === (part === 'vias' ? 'road' : 'crossing'))
}

test('30 service ways at actual grade with sky clearance and six tight pavement edges', t => {
  const {check, done} = checks(t)
  let probes = 0, shared = 0, outsideToe = 0, underLantern = 0
  let minGap = Infinity, maxGap = -Infinity, underRoof = 0, clearance = Infinity
  for (const id of roads) {
    const line = ways(id)
    for (const [a,b] of edges(line)) {
      const n = Math.ceil(distance(a,b)*2)
      for (let i = 0; i < n; i++) {
        // Interior points avoid ending exactly on a centimetre-rounded cap.
        const p = mix(a,b,(i+.5)/n), row = hits(p), [u,v] = civil(p)
        // The plan rounds the mapped endpoints to cm. Resolve the ownership
        // only within that rounding band by using the observed pavement owner.
        const offset = Math.min(...bridges.map(key => Math.abs(u-atV(key,v))))
        const crossing = (Math.abs(v) < 33.985 && offset < 1.985) ||
          (Math.abs(v) < 34.015 && offset < 2.015 && pavement(row,'canal').length > 0)
        const part = crossing ? 'canal' : 'vias'
        const [surface] = pavement(row, part)
        let ground = row.find(h => h.det < 0 &&
          (h.part === 'presas' || (h.part === 'canal' && h.finish !== 'crossing')))?.y
        // The generated apron ends here. Interpolate on the same five-metre
        // lattice and southwest–northeast diagonal used by the city viewer.
        if (ground === undefined && id === 'w837594980' && v > 215) {
          const [x,z]=p, a=5*Math.floor(x/5), b=5*Math.floor(z/5)
          const u=(x-a)/5, t=(z-b)/5
          const nw=grade(a,b), ne=grade(a+5,b), sw=grade(a,b+5), se=grade(a+5,b+5)
          ground=u+t<1 ? (1-u-t)*nw+u*ne+t*sw : (u+t-1)*se+(1-u)*sw+(1-t)*ne
          outsideToe++
        }
        const gap = surface?.y-ground
        const detail = `${id} ${coords(p)} road=${surface?.y} ground=${ground} ${summary(row)}`
        check(surface && !pavement(row, crossing ? 'vias' : 'canal').length &&
          pavement(row, part).every(h => near(h.y,surface.y,.001)), 'pavement / exclusive owner', detail)
        if (crossing) {
          shared++
          check(near(surface?.y,28.55), 'mapped centerline on crossing slab', detail)
        } else {
          minGap = Math.min(minGap, Number.isFinite(gap) ? gap : Infinity)
          maxGap = Math.max(maxGap, Number.isFinite(gap) ? gap : -Infinity)
          check(gap > .005 && gap < .095, 'pavement separation from actual ground', detail)
        }
        // The landward lantern has a designed raised soffit. Check its
        // clearance independently and keep every other component in the sky ray.
        const [east,south] = placements.torre
        const overhang = id === 'w1008248690' && distance(p,[east,south]) < 12.2
        if (overhang && row.some(h => h.part === 'torre')) underLantern++
        let obstructions = overhang
          ? row.filter(h => !(h.part === 'torre' && h.y-ground > 17.35-.012))
          : row
        // Only the mapped layer-one roof over this way may cover the lane.
        if (id === 'w837594980' && surface) {
          const cover = row.filter(h => h.part === 'borde' && h.y > surface.y)
          if (cover.length) {
            underRoof++
            const gap = cover.at(-1).y-surface.y
            clearance = Math.min(clearance, gap)
            check(gap > 6.5 && distance(p,[-7880,-1460]) < 18, 'canopy clearance', detail)
            obstructions = obstructions.filter(h => h.part !== 'borde')
          }
        }
        check(surface && sky(obstructions,surface.y,crossing ? .032 : .03), 'service way sky blocked', detail)
        probes++
      }
    }
  }
  assert.ok(shared > 0 && underLantern > 0)
  assert.equal(outsideToe,92)
  const frontages = roads.flatMap(road => buildings.map(building =>
    ({roadId: road, building, ...nearestFrontage(ways(road), ways(building))})))
  // Preserve the planned service-way and hall setbacks from the basin rims.
  for (const basin of basins) {
    for (const road of roads) {
      assert.ok(nearestFrontage(ways(road),ways(basin)).gap-widths[road]/2 > 1,
        `${road}/${basin} pavement-to-rim clearance`)
    }
    for (const hall of refs('naves')) {
      assert.ok(nearestFrontage(ways(hall),ways(basin)).gap > 9, `${hall}/${basin} hall-to-rim clearance`)
    }
  }
  const tight = frontages.filter(pair => pair.gap < 2)
  assert.equal(tight.length, 6, tight.map(p => `${p.roadId}/${p.building} ${p.gap}`).join('\n'))
  t.diagnostic(tight.map(({roadId, building, gap}) =>
    `${roadId}/${building} ${gap.toFixed(3)} m`).join(', '))
  for (const {roadId, road, wall, gap, building} of tight) {
    // Check from both sides of the 20 cm pavement reveal. The lower
    // recessed drainage shoulder may extend to within 9 cm of the wall.
    const inside = mix(wall,road,.25/gap)
    const outside = mix(wall,road,.15/gap)
    const inner = hits(inside), outer = hits(outside)
    const paved = pavement(inner,'vias')[0]
    const detail = `${roadId}/${building} ${coords(wall)} ${gap.toFixed(3)} m ${summary(inner)} / ${summary(outer)}`
    check(gap > .79 && paved && !pavement(outer,'vias').length,
      'tight pavement edge / 20 cm wall reveal', detail)
    check(paved && paved.y-top(inner,'presas') > .005 && paved.y-top(inner,'presas') < .095 &&
      sky(inner,paved.y,.03), 'tight edge support / sky', detail)
  }
  assert.ok(underRoof > 10 && clearance < 8, 'missing road canopy')
  t.diagnostic(`${underRoof} probes under the roof, minimum ${clearance.toFixed(3)} m`)
  done(`${probes} centerline probes including ${shared} on crossing slabs and ${underLantern} under the tower lantern, six tight edges, ` +
    `measured road-to-ground gap ${minGap.toFixed(4)}–${maxGap.toFixed(4)} m, ${outsideToe} pavement probes beyond the apron toe`)
})

test('five outer roofs stay above the apron and all six canopy piers bear on it', () => {
  assert.equal(edge.pin,pin)
  assert.equal(edgeRefs.length,5)
  assert.equal(new Set([...edgeRefs, ...buildings]).size,71)
  const canopy = 'w1113774807'
  assert.equal(edge.features[canopy].tags.layer,'1')
  const checkFoot = p => {
    const row = hits(p)
    const base = row.findLast(h => h.part === 'borde' && h.det > 0)?.y
    const depth = top(row,'presas')-base
    assert.ok(depth > .06 && depth < .135, coords(p)+' '+depth+' '+summary(row))
  }
  for(const id of edgeRefs) {
    for(const p of interior(id,3)) {
      const row = hits(p), roof = top(row,'borde')
      assert.ok(roof-top(row,'presas') > 1.5 && sky(row,roof), id+' '+summary(row))
      if(id!==canopy)checkFoot(p)
    }
  }
  // Local Z increases south. On this edge the canopy is to the left.
  const [,a,b]=ways(canopy), span=distance(a,b)
  const [dx,dz]=[(b[0]-a[0])/span,(b[1]-a[1])/span]
  for(const [depth,...stations] of [[1.25,1.55,14.72],[14.45,5.8,14.05],[20.8,7.8,13.65]]) {
    for(const offset of stations) {
      const p=[a[0]+dx*offset+dz*depth,a[1]+dz*offset-dx*depth]
      checkFoot(p)
      const row=hits(p)
      assert.ok(!pavement(row,'vias').length && top(row,'borde')>33,summary(row))
    }
  }
})
