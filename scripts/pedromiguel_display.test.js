// SPDX-License-Identifier: MIT
// Z3 #1584. Projected way/node references © OpenStreetMap contributors, ODbL 1.0.
// Terrain and display grades are model estimates. See TERRAIN.md.
// Contact probes cover three traces at the throat (2.5 cm spacing), three
// traces at rail crossings (up to 5 cm spacing), 17 pad-front stations and
// selected lower foundation edges (up to 50 cm spacing). Pavement and paint
// use triangle vertices and interior probes. Between-probe gaps, hidden
// subsurface construction and rendered LOD transitions remain unmeasured.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Color, Triangle, Vector2, Vector3} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {grade} from './display_grade.mjs'
import {lockPoint} from '../src/foundations.js'
import {tileMeshes} from '../src/geometry.js'
import {groundGeometry, makeTerrain} from '../src/relief.js'

const read = path => readFileSync(new URL('../' + path, import.meta.url))
const json = path => JSON.parse(read(path))
const arrayBuffer = b => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)
const plan = json('models/skyline/pedromiguel.plan.json')
const raw = makeTerrain(json('public/relief/grid.json'), arrayBuffer(read('public/relief/heights.bin')))
const origin = [-10173, -5178]
const elevations = {
  pedro: 15, pedroequipos: 19.32, pedronaves: 22.71424,
  pedropatio: 16.59, pedrovia: 16.7, pedroparadas: 20.13932
}
const xy = ([x,z]) => new Vector2(x,z)
const project = v => new Vector2(v.x,v.z)
const line = ref => plan.features[ref].points.map(xy)
const where = p => `X ${p.x.toFixed(3)}, Z ${p.y.toFixed(3)}`
const normal = v => new Vector2(-v.y,v.x)
const shift = (p,v,d) => p.clone().addScaledVector(v,d)
const mid = (a,b,t=.5) => a.clone().lerp(b,t)
const finish = (...colors) => f => colors.includes(f.color)
const everyFace = () => true

function faces(geometry, matrix) {
  const {index, attributes: {position, color}} = geometry
  const result = []
  const rgb = new Color()
  const colors = new Map()
  for (let i = 0; i < (index?.count ?? position.count); i += 3) {
    const ids = [0,1,2].map(j => index ? index.getX(i+j) : i+j)
    const vertices = ids.map(j => {
      const v = new Vector3().fromBufferAttribute(position,j)
      return matrix ? v.applyMatrix4(matrix) : v
    })
    const [a,b,c] = vertices.map(project)
    const u = b.clone().sub(a), v = c.clone().sub(a)
    const j = ids[0]
    const tint = color && [color.getX(j),color.getY(j),color.getZ(j)].join(',')
    if (color && !colors.has(tint)) colors.set(tint,rgb.fromBufferAttribute(color,j).getHexString())
    result.push({vertices, a,b,c,u,v, det:u.cross(v), color:colors.get(tint)})
  }
  return result
}

const cell = value => Math.floor(value/10)
function surface(faces, accept=everyFace) {
  const cells = new Map()
  const selected = faces.filter(f => Math.abs(f.det)>1e-8 && accept(f))
  for (const f of selected) {
    const {a,b,c} = f
    for (let i = cell(Math.min(a.x,b.x,c.x)-.001); i <= cell(Math.max(a.x,b.x,c.x)+.001); i++) {
      for (let j = cell(Math.min(a.y,b.y,c.y)-.001); j <= cell(Math.max(a.y,b.y,c.y)+.001); j++) {
        const k = `${i},${j}`
        if (!cells.has(k)) cells.set(k,[])
        cells.get(k).push(f)
      }
    }
  }
  return p => {
    let y = -Infinity
    const nearby = cells.get(`${cell(p.x)},${cell(p.y)}`) ?? []
    for (const {a,u,v,det,vertices:[A,B,C]} of nearby) {
      const delta = p.clone().sub(a)
      const s = delta.cross(v)/det, t = u.cross(delta)/det
      if (Math.min(s,t,1-s-t) >= -1e-6) y = Math.max(y,A.y+s*(B.y-A.y)+t*(C.y-A.y))
    }
    return y
  }
}

async function load(id) {
  const {scene} = await new GLTFLoader().parseAsync(arrayBuffer(read(`models/skyline/${id}.glb`)), '')
  scene.position.set(origin[0],elevations[id],origin[1])
  scene.updateMatrixWorld(true)
  const result = []
  scene.traverseVisible(mesh => {
    if (mesh.isMesh) result.push(...faces(mesh.geometry,mesh.matrixWorld))
  })
  assert(result.length, id + ' has no visible triangles')
  return result
}

const assets = Object.fromEntries(await Promise.all(
  Object.keys(elevations).map(async id => [id,await load(id)])))
const [westTile,eastTile,esclusasTile] = ['-6_-3','-5_-3','-6_-4']
const tiles = [westTile,eastTile,esclusasTile]
const ground = surface(tiles.flatMap(key => {
  const [x,z] = key.split('_').map(n => Number(n)*2000)
  return faces(groundGeometry(x,z,2000,grade))
}))
const sceneFaces = (key, roads=[], corridors=[]) => tileMeshes({
  roads, buildings:[], corridors, lockBase:raw,
  lockSite: key===westTile ? 'west' : key===eastTile ? 'east' : undefined
},new Set(),grade).flatMap(mesh => faces(mesh.geometry))

// The separate sloping bank overlays the displayed terrain in the lock tile.
const bank = surface(sceneFaces(westTile),finish('859970','b6b2a3'))
const land = p => Math.max(ground(p),bank(p))

function retained(ref,key,width=11) {
  const row = json(`public/city/${key}.json`).roads.find(([id]) => 'w'+id===ref)
  assert(row && row[1]===width && !row[2], ref + ' must be a retained surface way')
  const triangles = sceneFaces(key,[row])
  return {
    ref,
    tread:surface(triangles,finish(ref==='w620917934'||ref==='w1256119013' ? '646863' : width>=9 ? 'fff6da' : 'f4efe2')),
    shoulder:surface(triangles,finish('abaea6'))
  }
}

const highway = retained('w620917934',plan.tiles.w620917934)
const esclusas = retained('w1256119013',esclusasTile)
const manzanillo = retained('w62161229',eastTile,7)
const roadTop = (road,p) => Math.max(road.tread(p),road.shoulder(p))
const paving = finish('65696b','767979','b8b6a9')
const service = surface(assets.pedrovia,paving)
const tracks = new Set(['w1201833017','w1201833018','w1201833019','w1115779042'])
const corridors = json('public/corridors.json')
const rails = surface([
  ...[westTile,eastTile].flatMap(key => sceneFaces(key,[],corridors[key]
    .filter(([kind,id]) => kind==='rail' && tracks.has(id))).filter(f => f.color==='cdd1c8')),
  ...assets.pedro.filter(f => f.color==='adb6b4')
])
const has = Number.isFinite

// Record the worst probe for each condition so an early failure cannot hide
// a separate contact problem elsewhere in the same assembly.
function measurements() {
  const worst = new Map()
  return {
    check(label,p,value,min,max) {
      const error = has(value) ? Math.max(min-value,value-max,0) : Infinity
      if (error > (worst.get(label)?.error ?? 0)) worst.set(label,{
        error, message:`${label} at ${where(p)}: ${value.toFixed(3)} m, expected ${min} to ${max} m`
      })
    },
    verify() {
      assert.equal(worst.size,0,[...worst.values()].map(v => v.message).join('\n'))
    }
  }
}

test('Esclusas n11718293935 paint follows retained w1256119013 pavement', () => {
  const zebra = assets.pedroparadas.filter(finish('ecebe0'))
  assert.equal(zebra.length,40,'ten two-panel stripes')
  const node = line('n11718293935')[0]
  const check = measurements()
  for (const {vertices:[a,b,c]} of zebra) {
    for (const v of [a,b,c,mid(a,b),mid(b,c),mid(a,c),new Triangle(a,b,c).getMidpoint(new Vector3())]) {
      const p = project(v)
      assert(p.distanceTo(node)<6,'Paint outside the crossing at '+where(p))
      const road = esclusas.tread(p)
      check.check('paint above carriageway',p,v.y-road,.004,.035)
      check.check('carriageway above display terrain',p,road-ground(p),.015,.9)
    }
  }
  check.verify()
})

function padBoundary(faces) {
  const edges = new Map()
  for (const {a,b,c} of faces) for (const [p,q] of [[a,b],[b,c],[c,a]]) {
    const key = [p,q].map(v => v.toArray().map(n => n.toFixed(4)).join(',')).sort().join('/')
    if (edges.has(key)) edges.delete(key)
    else edges.set(key,[p,q])
  }
  return [...edges.values()]
}

const stopKeys = plan.regions.pedroparadas.refs.filter(ref => plan.features[ref].tags.highway==='bus_stop')
assert.equal(stopKeys.length,8)
for (const ref of stopKeys) test(`${ref} pad meets retained shoulder and bears on displayed terrain`, () => {
  const node = line(ref)[0]
  const road = node.x < -10800 ? esclusas : highway
  const local = assets.pedroparadas.filter(f => [f.a,f.b,f.c].every(p => p.distanceTo(node)<10))
  const padFaces = local.filter(finish('c6beb0'))
  const pad = surface(padFaces)
  const soffit = surface(local,finish('958f80'))
  const edges = padBoundary(padFaces)
  const front = edges.toSorted(([a,b],[p,q]) => q.distanceTo(p)-b.distanceTo(a))[0]
  assert(front,'Missing pad near '+where(node))
  const [a,b] = front, centre = mid(a,b)
  const inward = normal(b.clone().sub(a).normalize())
  if (!has(pad(shift(centre,inward,.1)))) inward.negate()
  const depth = Math.max(...edges.flat().map(p => p.clone().sub(centre).dot(inward)))
  assert(depth>1.5 && depth<3.2,'Unexpected pad depth at '+where(centre))
  const check = measurements()
  for (let i = 0; i <= 16; i++) {
    const p = mid(a,b,i/16)
    check.check(road.ref+' curb rise',p,pad(p)-road.shoulder(p),.075,.16)
    check.check(road.ref+' carriageway intrusion',p,has(road.tread(p)) ? 1 : 0,0,0)
    for (const d of [.02,depth/2,depth-.05]) {
      if (d>.03 && (i===0 || i===16)) continue // chamfered rear corners
      const q = shift(p,inward,d)
      check.check('pad above display terrain',q,pad(q)-ground(q),.055,1.25)
      check.check('footing below display terrain',q,ground(q)-soffit(q),.015,1.5)
      const overlaps = has(road.tread(q)) || has(manzanillo.tread(q))
      check.check('pad clear of retained carriageways',q,overlaps ? 1 : 0,0,0)
    }
  }
  check.verify()
})

test('w62161271 5.79 m trim joins the retained w620917934 triangle surface', () => {
  const ref = 'w62161271'
  assert(plan.regions.pedrovia.suppress.includes(62161271),ref+' must be replaced in this assembly')
  const axis = line(ref)
  const node = axis.at(-1)
  const along = axis.at(-2).clone().sub(node).normalize()
  const across = normal(along)
  const check = measurements()
  const step = .025
  for (const lateral of [-1.5,0,1.5]) {
    let lastTop, firstService, gap = 0
    for (let i = 0; i <= 480; i++) {
      const p = shift(shift(node,along,i*step),across,lateral)
      const retained = roadTop(highway,p), added = service(p)
      const top = Math.max(retained,added)
      if (has(added)) firstService ??= i*step
      if (!has(top)) {
        gap += step
        check.check('open horizontal seam',p,gap,0,.075)
        continue
      }
      gap = 0
      if (has(lastTop)) check.check('step along joined tread',p,top-lastTop,-.12,.12)
      check.check('joined tread above displayed terrain',p,top-land(p),.015,1.25)
      if (has(retained) && has(added)) {
        check.check('service vs retained shoulder at overlap',p,added-retained,-.12,.12)
        check.check('service in highway running lanes',p,has(highway.tread(p)) ? 1 : 0,0,0)
      }
      lastTop = top
    }
    const p = shift(shift(node,along,firstService ?? 5.79),across,lateral)
    check.check('service arrives at trimmed end',p,firstService ?? Infinity,
      lateral===0 ? 5.74 : 4.5,lateral===0 ? 5.84 : 7.2)
  }
  check.verify()
})

function segments(points) {
  return points.slice(1).map((b,i) => [points[i],b]).filter(([a,b]) => a.distanceTo(b)>.001)
}

test('service approaches cross released rail heads with a continuous wearing surface', t => {
  const check = measurements()
  const crossed = []
  for (const ref of plan.regions.pedrovia.refs) {
    let hits = 0
    for (const [a,b] of segments(line(ref))) {
      const distance = a.distanceTo(b)
      const side = normal(b.clone().sub(a).normalize())
      const count = Math.ceil(distance/.05)
      for (let i = 0; i <= count; i++) {
        const p = mid(a,b,i/count)
        for (const offset of [-1,0,1]) {
          const q = shift(p,side,offset)
          const head = rails(q)
          if (!has(head)) continue
          hits++
          check.check(ref+' rail head above approach',q,head-service(q),-.025,.12)
          for (const s of [-.25,.25]) {
            const r = mid(a,b,(i/count)+s/distance).addScaledVector(side,offset)
            check.check(ref+' approach beside rail',r,service(r)-service(q),-.12,.12)
          }
        }
      }
    }
    if (hits) crossed.push([ref,hits])
  }
  for (const ref of ['w62161163','w854960187','w62161647','w62161154']) {
    assert(crossed.some(([way]) => way===ref),ref+' missing rail-head probes')
  }
  t.diagnostic('Rail-head probes by service way: '+crossed.map(([ref,hits]) => `${ref} (${hits})`).join(', '))
  check.verify()
})

test('service pavement stays above the visible ground and bank', () => {
  const check = measurements()
  for (const {vertices:[a,b,c]} of assets.pedrovia.filter(paving)) {
    for (const v of [a,b,c,new Triangle(a,b,c).getMidpoint(new Vector3())]) {
      const p = project(v)
      check.check('pavement above displayed ground or bank',p,v.y-land(p),.015,.60)
    }
  }
  check.verify()
})

test('equipment wheels and shelter foundations meet the released lock geometry', () => {
  const check = measurements()
  const quay = surface(assets.pedro,finish('b9b6a9'))
  const bearings = assets.pedroequipos.filter(finish('979487'))
    .map(f => new Triangle(...f.vertices))
  for (const [u,v,sign] of [[-62,6.26,1],[207,-7.93,-1]]) {
    for (const [dx,dz] of [[0,.93],[-1.81,-.93],[-1.81,.93],[1.81,-.93],[1.81,.93]]) {
      const p = xy(lockPoint(u+sign*dx,v+sign*dz))
      const point = new Vector3(p.x,quay(p),p.y), closest = new Vector3()
      const gap = bearings.reduce((best,face) =>
        Math.min(best,face.closestPointToPoint(point,closest).distanceTo(point)),Infinity)
      check.check('equipment shelter bearing at quay',p,gap,0,.002)
    }
  }
  // Lock-axis stations and track tangents from the approach test.
  const stations = [
    ['spur crane',-101,[[-195,48.269],[8.871,48.220]],false,2.16],
    ['upper median',-54,[[-195,3.213],[175.895,3.937]],false,2.24],
    ['upper bank',-52,[[-195,45.316],[220,44.330]],true,2.24],
    ['lower median',209,[[175.895,3.937],[220,3.733]],true,2.24],
    ['lower bank',208,[[-195,45.316],[220,44.330]],false,2.24]
  ]
  const tyres = assets.pedroequipos.filter(finish('192126'))
    .map(f => new Triangle(...f.vertices))
  const closest = new Vector3()
  for (const [name,u,[[a,b],[c,d]],reverse,pivot] of stations) {
    const slope = (d-b)/(c-a)
    const centre = xy(lockPoint(u,b+(u-a)*slope))
    const axis = xy(lockPoint(u+1,b+(u+1-a)*slope)).sub(centre).normalize()
    if (reverse) axis.negate()
    for (const truck of [-pivot,pivot]) for (const axle of [-.53,.53]) for (const side of [-.762,.762]) {
      const p = shift(shift(centre,axis,truck+axle),normal(axis),side)
      const rail = rails(p)
      check.check(name+' head above deck',p,rail-quay(p),.148,.152)
      if (!has(rail)) continue
      const distance = y => {
        const point = new Vector3(p.x,y,p.y)
        return tyres.reduce((best,face) =>
          Math.min(best,face.closestPointToPoint(point,closest).distanceTo(point)),Infinity)
      }
      check.check(name+' tyre tread to head',p,distance(rail),0,.002)
      check.check(name+' tyre clear below head',p,distance(rail-.012),.002,Infinity)
    }
  }
  check.verify()
})

const plinthTop = surface(assets.pedropatio,finish('c1bcad'))
const hallWalls = assets.pedronaves.filter(finish('eeeae1','d9dfe1','19548b','c3c7c4','89969c'))
  .map(({vertices,a,b,c}) => ({
    triangle:new Triangle(...vertices),
    bounds:[Math.min(a.x,b.x,c.x)-.002,Math.max(a.x,b.x,c.x)+.002,
      Math.min(a.y,b.y,c.y)-.002,Math.max(a.y,b.y,c.y)+.002]
  }))
for (const [id,wall,minRise] of [
  ['pedronaves',finish('eeeae1','d9dfe1','19548b'),1.9],
  ['pedropatio',finish('a39d8b'),.25]
]) {
  for (const [i,ref] of plan.regions[id].refs.entries()) test(`${ref} foundation meets display terrain`, () => {
    const rim = segments(line(ref))
    const nearRim = p => rim.some(([a,b]) => {
      const axis = b.clone().sub(a)
      const t = p.clone().sub(a).dot(axis)/axis.lengthSq()
      return mid(a,b,Math.max(0,Math.min(t,1))).distanceTo(p)<1.1
    })
    const check = measurements()
    const closest = new Vector3()
    let bearings = 0
    for (const f of assets[id]) {
      if (!wall(f) || Math.abs(f.det)>.025) continue
      const [a,b,c] = f.vertices.toSorted((v,w) => v.y-w.y)
      if (c.y-b.y<minRise || !nearRim(project(mid(a,b)))) continue
      // Only lower edges of real walls or plinth skirts. A triangulated
      // quad has one bottom edge and one matching vertical side.
      if (Math.min(project(c).distanceTo(project(a)),project(c).distanceTo(project(b)))>.002) continue
      if (id==='pedronaves' && b.y>[30.64,29.73,26.28,28.56][i]-.8) continue
      if (id==='pedropatio') {
        // Probe the actual top corner. A skirt can subdivide the outline
        // independently of its top polygon, especially on concave cuts.
        const top = project(c)
        if (Math.abs(plinthTop(top)-c.y)>.012) continue
        check.check('plinth top above displayed grade',top,c.y-land(top),-.06,Infinity)
      }
      bearings++
      const count = Math.max(1,Math.ceil(a.distanceTo(b)/.5))
      for (let j = 0; j <= count; j++) {
        const v = mid(a,b,j/count), p = project(v)
        const groundY = land(p)
        // Some raised shell strips end directly on a lower render face.
        // Resolve that contact at the same X/Z before calling a void.
        const touching = id==='pedronaves' && v.y>groundY+.06 && has(groundY) && hallWalls.some(({triangle,bounds}) => {
          if (p.x<bounds[0] || p.x>bounds[1] || p.y<bounds[2] || p.y>bounds[3]) return false
          const target = new Vector3(p.x,groundY,p.y)
          return triangle.closestPointToPoint(target,closest).distanceTo(target)<.002
        })
        check.check('foundation bottom vs visible grade',p,touching ? 0 : v.y-groundY,-Infinity,.06)
        check.check('foundation clear of retained running lanes',p,has(highway.tread(p)) ? 1 : 0,0,0)
      }
    }
    assert(bearings>=3,`Only ${bearings} bearing edges sampled at ${ref}`)
    check.verify()
  })
}
