// SPDX-License-Identifier: MIT
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Box3, BufferGeometry, Color, Float32BufferAttribute, Mesh, Vector3} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {tileMeshes} from '../src/geometry.js'
import {grade} from './display_grade.mjs'
import {surfaces} from './cinta_probes.mjs'

const json = path => JSON.parse(readFileSync(path))
const plan = json('models/skyline/naos.plan.json')
const manifest = json('public/city/manifest.json')
const sites = [
  ['naosplayita', -1090, 6124, -.15, 13.801],
  ['naoslaboratorio', -1391, 5928, .47426, 20.81574],
  ['naosmuelle', -1480, 5800, -2.02, 15.47],
  ['naosculebra', -962, 6417, -.045, 6.865],
  ['naosharbour', -1450, 6115, 2.82789, 23.46586],
  ['naoscalzada', -1490, 5670, -.11, 11.10393],
  ['naosparque', -947, 6040, -1.85, 10.98322],
  ['naossendero', -1240, 6080, -.13, 21.69326],
  ['naosbosque', -1350, 6095, -.055, 31.22301]
]
const points = id => plan.features[id].points
const show = ([x, z]) => [x.toFixed(2), z.toFixed(2)].join(',')
const top = hits => Math.max(-Infinity, ...hits)
const models = new Map(await Promise.all(sites.map(async ([id, x, z, ground]) => {
  const bytes = Uint8Array.from(readFileSync('models/skyline/' + id + '.glb')).buffer
  const {scene} = await new GLTFLoader().parseAsync(bytes, '')
  scene.position.set(x, ground, z)
  scene.updateMatrixWorld(true)
  return [id, scene]
})))
const probes = new Map([...models].map(([id, model]) => [id, surfaces([model])]))
const tiles = new Map([...new Set(Object.values(plan.tiles))].map(id =>
  [id, json('public/city/' + id + '.json')]))

// Rebuild the exact retained tile strips with the viewer's cut display grade.
const rows = new Map([...tiles.values()].flatMap(tile =>
  tile.roads.map(row => ['w' + row[0], row])))
const roads = new Map()
const roadMeshes = []
for (const [id, row] of rows) {
  const [, width, bridge, line] = row
  if (bridge || !line.some(([x, z]) => x >= -2150 && x <= -735 && z >= 5050 && z <= 6830)) continue
  const [mesh] = tileMeshes({roads:[row], buildings:[], land:[]}, new Set(), grade)
  mesh.updateMatrixWorld(true)
  roads.set(id, {width, line, probe:surfaces([mesh])})
  roadMeshes.push(mesh)
}
const pavement = surfaces(roadMeshes)

function* lineSamples(line, offset = 0, step = 2, trim = 0) {
  for (let i = 1; i < line.length; i++) {
    const [x,z] = line[i-1], [u,v] = line[i]
    const length = Math.hypot(u-x,v-z)
    if (length <= 2*trim || length === 0) continue
    const count = Math.ceil((length-2*trim)/step)
    for (let j = 0; j <= count; j++) {
      const t = (trim+(length-2*trim)*j/count)/length
      yield [x+t*(u-x)-offset*(v-z)/length, z+t*(v-z)+offset*(u-x)/length]
    }
  }
}

function distanceToLine([x,z], line) {
  let distance = Infinity
  for (let i = 1; i < line.length; i++) {
    const [a,b] = line[i-1], [c,d] = line[i]
    const dx=c-a, dz=d-b
    const t=Math.max(0, Math.min(1, ((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz || 1)))
    distance=Math.min(distance, Math.hypot(x-a-t*dx,z-b-t*dz))
  }
  return distance
}

function inside([x,z], polygon) {
  let hit = false
  for (let i=1; i<polygon.length; i++) {
    const [a,b]=polygon[i-1], [c,d]=polygon[i]
    if ((b>z)!==(d>z) && x<(c-a)*(z-b)/(d-b)+a) hit=!hit
  }
  return hit
}

function interior(ring) {
  const xs = ring.map(p=>p[0]), zs = ring.map(p=>p[1])
  const x = Math.min(...xs), z = Math.min(...zs)
  const width = Math.max(...xs)-x, length = Math.max(...zs)-z
  const columns = Math.max(8, Math.ceil(width/2))
  const lines = Math.max(8, Math.ceil(length/2))
  const samples = []
  for (let i=0; i<columns; i++) for (let j=0; j<lines; j++) {
    const p = [x+(i+.5)*width/columns, z+(j+.5)*length/lines]
    if (inside(p,ring) && distanceToLine(p,ring)>.12) samples.push(p)
  }
  return samples
}

const isBuilding = ({tags}) => Boolean(tags.building || tags['building:part'])
test('Naos plan uses the pinned extract, revisioned geometry and projected sites', () => {
  assert.equal(plan.pin, '1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55')
  assert.equal(plan.pin, manifest.sha256)
  assert.deepEqual(Object.keys(plan.regions).sort(), sites.map(([id])=>id).sort())
  for (const [id, f] of Object.entries(plan.features)) {
    assert(Number.isSafeInteger(f.v) && f.v>0 && /^\d{4}-\d\d-\d\d$/.test(f.date), id)
    assert(f.points.length >= (id.startsWith('n') ? 1 : 2), id)
    for (const p of f.points) {
      assert(p.length===2 && p.every(Number.isFinite), id)
      assert(p[0]>=-2700 && p[0]<=-150 && p[1]>=4400 && p[1]<=6800, id+' outside the extract corridor')
    }
    if (isBuilding(f)) assert.deepEqual(f.points[0], f.points.at(-1), id)
  }
  const revisions = {
    w186580228:3, w1113726084:5, w1138379309:2, w186580208:1, w580974600:3,
    w661298079:8, w550793402:5, w863562486:1, w225913081:18,
    w670147616:9, w1121243267:1, w1120835276:2, w1112173589:3,
    w1293537767:1, w863562488:4, w1350910037:1
  }
  for (const [key, revision] of Object.entries(revisions)) assert.equal(plan.features[key]?.v,revision,key)
  for (const [id, x, z, ground, height] of sites) {
    const {base, feature, refs, suppress} = plan.regions[id]
    assert.deepEqual(base, [x,z], id)
    assert(refs.includes(feature) && refs.every(key=>plan.features[key]), id)
    assert.equal(new Set(refs).size, refs.length, id)
    assert.deepEqual(suppress, [], id)
    const bounds = new Box3().setFromObject(models.get(id), true)
    assert(Math.abs(bounds.min.y-ground)<.015, id+' GLB base '+bounds.min.y)
    assert(Math.abs(bounds.max.y-ground-height)<.035, id+' GLB roof/crown '+bounds.max.y)
    const distance = Math.min(...points(feature).map(([a,b])=>
      Math.hypot(Math.max(bounds.min.x-a,a-bounds.max.x,0), Math.max(bounds.min.z-b,b-bounds.max.z,0))))
    assert(distance<2, id+' displaced from '+feature+' by '+distance.toFixed(2)+' m')
  }
})

test('46 individually assigned footprints have overhead coverage in their owner GLB', () => {
  const seen = []
  const uncovered = []
  for (const [site, {refs}] of Object.entries(plan.regions)) {
    for (const id of refs.filter(key=>isBuilding(plan.features[key]))) {
      seen.push(id)
      const samples = interior(points(id))
      const count = samples.filter(p=>top(probes.get(site)(...p))>grade(...p)+.55).length
      if (!samples.length || count/samples.length<.7) uncovered.push(site+'/'+id+' '+count+'/'+samples.length)
    }
  }
  assert.equal(seen.length, 46)
  assert.equal(new Set(seen).size, 46)
  assert.deepEqual(seen.sort(), Object.keys(plan.features).filter(k=>isBuilding(plan.features[k])).sort())
  assert.deepEqual(uncovered, [])
})

test('retained road and pedestrian approaches track the extract at center and both edges', () => {
  const issues = []
  for (const [id, width] of Object.entries(plan.widths)) {
    if (id in plan.estimatedWidths) continue
    const row = tiles.get(plan.tiles[id]).roads.find(r=>'w'+r[0]===id)
    assert(row && row[1]===width && !row[2], id+' retained width or deck')
    const {line,probe} = roads.get(id)
    const shift = Math.max(...[...lineSamples(points(id),0,4)].map(p=>distanceToLine(p,line)))
    // Tile centerlines are simplified at 0.35 m and rounded to centimetres.
    if (shift>.40) issues.push(id+' axis offset '+shift.toFixed(2)+' m')
    for (const offset of [-width*.34,0,width*.34]) {
      for (const p of lineSamples(line,offset,3,.35)) {
        const y = top(probe(...p)), delta = y-grade(...p)
        if (!Number.isFinite(y) || delta<-.22 || delta>1.1) {
          issues.push(id+' pavement/terrain '+delta.toFixed(2)+' m at '+show(p))
          break
        }
      }
    }
  }
  assert.deepEqual(issues, [])
})

// Baked vertex colors label semantic surfaces of the originals. The retained
// pavement probes use geometry alone, so a base tile tint change is harmless.
function faces(id, accept) {
  const result = []
  models.get(id).traverse(mesh=>{
    if (!mesh.isMesh) return
    const {index,attributes:{position,color}} = mesh.geometry
    const vertex = i=> index ? index.getX(i) : i
    const values = new Vector3()
    for (let i=0; i<(index?.count??position.count); i+=3) {
      values.fromBufferAttribute(color,vertex(i))
      if (!accept(mesh.material.name,values)) continue
      result.push([i,i+1,i+2].map(j=>
        new Vector3().fromBufferAttribute(position,vertex(j)).applyMatrix4(mesh.matrixWorld)))
    }
  })
  return result
}

function palette(...hex) {
  const swatches = hex.map(h=> new Color('#'+h))
  return (material,c)=>swatches.some(s=>Math.abs(c.x-s.r)<.003 &&
    Math.abs(c.y-s.g)<.003 && Math.abs(c.z-s.b)<.003)
}

const center = ([a,b,c]) => a.clone().add(b).add(c).divideScalar(3)
const area = ([a,b,c]) => ((b.z-a.z)*(c.x-a.x)-(b.x-a.x)*(c.z-a.z))/2
const crossings = [
  ['w1053826534','w661298078','w661298079'],
  ['w863562492','w661298078','w661298079'],
  ['w1053826535','w661298076','w661285146'],
  ['w863562493','w661298076','w661285146','w863562487'],
  ['w863562488','w168306100','w661298075'],
  ['w198549291','w661613314','w661613315']
]

test('each Calzada zebra covers its crossing and clears the retained street triangles', () => {
  const white = faces('naoscalzada',palette('ffffff')).filter(tri=>area(tri)>1e-6)
  const issues = []
  const covered = new Set()
  for (const [id,...streetIds] of crossings) {
    const full = points(id)
    const shared = full.flatMap((p,i)=>streetIds.some(key=>points(key).some(q=>
      p[0]===q[0] && p[1]===q[1])) ? [i] : [])
    assert.equal(shared.length, streetIds.length, id+' street junctions')
    const line = full.slice(Math.max(0,shared[0]-1),shared.at(-1)+2)
    const extend = (a,b)=>{
      const length=Math.hypot(a[0]-b[0],a[1]-b[1])
      return a.map((v,i)=>v+7*(v-b[i])/length)
    }
    const first = shared[0]-Math.max(0,shared[0]-1)
    const last = first+shared.at(-1)-shared[0]
    const axis = [extend(line[first],line[first+1]), ...line.slice(first,last+1),
      extend(line[last],line[last-1])]
    const stripe = white.filter(tri=>{
      const p=center(tri)
      return distanceToLine([p.x,p.z],axis)<1.60
    })
    const painted = stripe.reduce((sum,tri)=>sum+area(tri),0)
    if (painted<4) issues.push(id+' only '+painted.toFixed(2)+' m² of stripes')
    for (const [node,f] of Object.entries(plan.features)) {
      if (f.tags.highway!=='crossing' || !line.some(p=>Math.hypot(p[0]-f.points[0][0],p[1]-f.points[0][1])<.025)) continue
      covered.add(node)
      const [x,z] = f.points[0]
      if (!stripe.some(tri=>{
        const ring = [...tri,tri[0]].map(v=>[v.x,v.z])
        return inside([x,z],ring) || distanceToLine([x,z],ring)<.7
      })) issues.push(id+'/'+node+' lacks paint')
    }
    const bad = []
    for (const tri of stripe) {
      const mid=center(tri)
      for (const v of [mid,...tri.map(p=>p.clone().lerp(mid,.12))]) {
        const delta = v.y-top(streetIds.flatMap(key=>roads.get(key).probe(v.x,v.z)))
        const displayDelta = v.y-Math.max(grade(v.x,v.z),top(pavement(v.x,v.z)))
        if (delta<.008 || !Number.isFinite(delta) || displayDelta<.006 || displayDelta>.075) bad.push([v.x,v.z,delta,displayDelta])
      }
    }
    if (bad.length) {
      const [x,z,delta,display] = bad[0]
      issues.push(id+' '+bad.length+' bad probes; first '+show([x,z])+' road '+delta.toFixed(3)+' m, assembled '+display.toFixed(3)+' m')
    }
  }
  assert.deepEqual([...covered].sort(),Object.keys(plan.features).filter(k=>plan.features[k].tags.highway==='crossing').sort())
  assert.deepEqual(issues, [])
})

function surfaceOf(tris) {
  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(
    tris.flatMap(tri=>tri.flatMap(v=>[v.x,v.y,v.z])),3))
  return surfaces([new Mesh(geometry)])
}

test('five mapped bus stops have sheltered, seated pads clear of retained paving', () => {
  const calzada = probes.get('naoscalzada')
  const pads = faces('naoscalzada',palette('c1b9aa')).filter(tri=>area(tri)>.05)
  const stops = Object.entries(plan.features).filter(([,f])=>f.tags.highway==='bus_stop')
  assert.equal(stops.length,5)
  const issues = []
  for (const [id,{points:[[x,z]]}] of stops) {
    const nearby = pads.filter(tri=>{
      const p=center(tri)
      return Math.hypot(p.x-x,p.z-z)<11
    })
    const size = nearby.reduce((sum,tri)=>sum+area(tri),0)
    if (size<8 || size>17) issues.push(id+' waiting pad area '+size.toFixed(2)+' m²')
    for (const tri of nearby) {
      const p = center(tri)
      const canopy = calzada(p.x,p.z).some(h=>h-p.y>2.35 && h-p.y<2.75)
      if (!canopy || p.y<grade(p.x,p.z)+.02) issues.push(id+' unsupported or uncovered pad at '+show([p.x,p.z]))
    }
    const occupied = new Map()
    for (const [a,b,c] of nearby) {
      // Interior samples ignore edge-only contact at the cycle-track stops.
      for (let i=1;i<=7;i++) for (let j=1;j<=8-i;j++) {
        const q = a.clone().multiplyScalar((9-i-j)/9).addScaledVector(b,i/9).addScaledVector(c,j/9)
        if (!pavement(q.x,q.z).length) continue
        for (const [key,{width,line,probe}] of roads) {
          const y = top(probe(q.x,q.z))
          if (!Number.isFinite(y)) continue
          const part = width>=7 && distanceToLine([q.x,q.z],line)>width/2 ? ' shoulder' : ' pavement'
          occupied.set(key+part, Math.max(occupied.get(key+part)??0,Math.abs(q.y-y)))
        }
      }
    }
    if (occupied.size) {
      issues.push(id+' pad overlaps '+[...occupied].map(([key,step])=>key+' ('+step.toFixed(2)+' m step)').join(', '))
    }
  }
  assert.deepEqual(issues,[])
})

test('359 and the Muelle south wing keep both roof returns clear at their shared edge', () => {
  const tall = probes.get('naoslaboratorio')
  const low = probes.get('naosmuelle')
  const annexe = points('w1121243267')
  const building = points('w670147616')
  const a = annexe[2], b = annexe[3]
  assert(building.some((p,i)=>Math.hypot(p[0]-b[0],p[1]-b[1])<.02 &&
    building[i-1]?.every((v,k)=>v===a[k])), '359 shared edge')
  const issues = []
  for (const p of lineSamples([a,b],.25,1.3,1.6)) {
    const roof = top(tall(...p))
    if (roof<grade(...p)+5 || low(...p).some(y=>y>grade(...p)+1)) issues.push('359/w670147616 '+show(p))
  }
  for (const p of lineSamples([a,b],-.25,1.3,1.6)) {
    const roof = top(low(...p))
    if (roof<grade(...p)+1 || tall(...p).some(y=>y>grade(...p)+1 && y<roof+.25)) {
      issues.push('w1121243267 '+show(p))
    }
  }
  assert.deepEqual(issues,[])
})

test('park paths and the Mirador cover their alignments and meet retained crossings', () => {
  const park = probes.get('naosparque')
  const walkTriangles = faces('naosparque',palette('bd6352','c9c4b8'))
  const walks = surfaceOf(walkTriangles)
  const issues = []
  const keys = plan.regions.naosparque.refs.filter(id=>id in plan.widths)
  for (const id of keys) {
    const retained = ['w1293534652','w863562488'].includes(id)
    for (const side of [-.57,0,.57]) {
      let missing = 0
      let first
      for (const p of lineSamples(points(id),side,1.5,.35)) {
        const y = top(walks(...p)), ownTile = top(roads.get(id).probe(...p))
        const base = top(pavement(...p))
        // The spur's retained strip still carries the approach through the
        // road reserve, including the section before the shoulder begins.
        const reserve = id==='w1293537767' &&
          distanceToLine(p,points('w661298075'))<7.25
        const walkY = retained || reserve ? Math.max(y,ownTile) : y
        if (!Number.isFinite(walkY) || walkY<grade(...p)+.08 || base-walkY>.28) {
          first ??= show(p)
          missing++
        }
      }
      if (missing) issues.push(id+' offset '+side+' has '+missing+' uncovered/buried samples from '+first)
    }
  }
  for (const [a,b] of [['w1293534653','w1293534652'],['w1293537767','w863562488']]) {
    const [x,z] = points(b)[0]
    const road = top(pavement(x,z))
    const nearby = [...lineSamples(points(a).slice(-2),0,.10)].slice(-90)
    const last = nearby.findLastIndex(p=>walks(...p).some(y=>Math.abs(y-road)<.19))
    const next = nearby.findIndex((p,i)=>i>last && pavement(...p).length)
    if (last<0 || next<0) issues.push(a+'/'+b+' missing approach or crossing')
    else {
      const gap = Math.hypot(nearby[next][0]-nearby[last][0],nearby[next][1]-nearby[last][1])
      if (gap>.45) issues.push(a+'/'+b+' '+gap.toFixed(2)+' m pavement gap near '+show(nearby[last]))
    }
  }
  const deck = surfaceOf(faces('naosparque',palette('d7cdb7')))
  const deckSamples = interior(points('w1350910037'))
  const deckHits = deckSamples.filter(p=>deck(...p).some(y=>Math.abs(y-.455)<.04)).length
  if (deckHits/deckSamples.length<.9) issues.push('w1350910037 deck '+deckHits+'/'+deckSamples.length)
  const parkSamples = interior(points('w550793402'))
  const lawn = parkSamples.filter(p=>park(...p).some(y=>y>grade(...p)+.07))
  if (lawn.length/parkSamples.length<.75) issues.push('w550793402 ground cover')
  const carriageways = [...roads].filter(([,road])=>road.width>=7)
  for (const tri of walkTriangles) {
    if (area(tri)<.004) continue
    const p = center(tri)
    const overlap = carriageways.find(([,road])=>
      road.probe(p.x,p.z).length && distanceToLine([p.x,p.z],road.line)<road.width/2-.18)
    if (overlap) issues.push('w550793402 park paving over '+overlap[0]+' at '+show([p.x,p.z]))
  }

  // The projected pier mouth leads to the straight northern rim of the
  // parking polygon. Follow that joint through the apron at three offsets.
  const ring = points('w1350910037')
  const lot = points('w1350910035')
  const [a,b] = [lot.at(-2),lot[0]]
  const dx=b[0]-a[0], dz=b[1]-a[1], length=Math.hypot(dx,dz)
  for (const t of [.2,.5,.8]) {
    const mouth = ring[0].map((v,i)=>v*(1-t)+ring.at(-2)[i]*t)
    const along = ((mouth[0]-a[0])*dx+(mouth[1]-a[1])*dz)/(length*length)
    const rim = [a[0]+along*dx,a[1]+along*dz]
    const towardParking = [rim[0]-dz/length*.55,rim[1]+dx/length*.55]
    const start = [mouth[0],mouth[1]-.28]
    let previous = .455
    for (const p of lineSamples([start,towardParking],0,.12,.03)) {
      const y = top(park(...p).filter(h=>h>.16 && h<.63))
      if (!Number.isFinite(y) || Math.abs(y-previous)>.15) {
        issues.push('w1350910037/w1350910035 approach at '+show(p))
        break
      }
      previous = y
    }
  }
  assert.deepEqual(issues,[])
})

test('Punta Culebra gravel, retained footways and observation deck meet the built approach', () => {
  const sendero = probes.get('naossendero')
  const culebra = probes.get('naosculebra')
  const issues = []
  for (const side of [-1.1,0,1.1]) {
    const track = points('w885363180')
    for (const p of lineSamples(track,side,1.5,.45)) {
      // The 3.2 m gravel strip narrows into a 2 m retained footway.
      if (Math.hypot(p[0]-track.at(-1)[0],p[1]-track.at(-1)[1])<1.3) continue
      if (![...sendero(...p),...pavement(...p)].some(y=>y-grade(...p)>.23 && y-grade(...p)<.51)) {
        issues.push('w885363180/w1120835270 gravel approach uncovered at '+show(p))
        break
      }
    }
  }
  for (const [id,line,start] of [
    ['w885356418',points('w885363180').slice(0,2),true],
    ['w1120835270',points('w885363180').slice(-2),false],
    ['w1121054096',points('w1121054096'),false]
  ]) {
    const [a,b] = start ? [...line].reverse() : line
    const dx=b[0]-a[0], dz=b[1]-a[1], length=Math.hypot(dx,dz)
    const seam = [b,b.map((v,i)=>v+1.2*(v-a[i])/length)]
    const incoming = b.map((v,i)=>v-1.2*(v-a[i])/length)
    for (const side of [-.72,0,.72]) {
      let previous
      for (const p of lineSamples([incoming,...seam],side,.09)) {
        const y=top([...sendero(...p),...roads.get(id).probe(...p)].filter(h=>h>.15 && h<.58))
        if (!Number.isFinite(y) || (previous!==undefined && Math.abs(y-previous)>.12)) {
          issues.push('w885363180/'+id+' gravel joint at '+show(p))
          break
        }
        previous=y
      }
    }
  }
  const a = points('w1120835276')[0], b = points('w1120835276').at(-1)
  for (const side of [-.48,0,.48]) {
    let prev = .35
    for (const p of lineSamples([a,b],side,.075,.12)) {
      const y = top([...sendero(...p),...roads.get('w885366834').probe(...p)].filter(y=>y>=.29 && y<=5.02))
      if (!Number.isFinite(y) || y-prev>.23 || prev-y>.04) {
        issues.push('w1120835276 flight at '+show(p)+' '+prev.toFixed(2)+' to '+y.toFixed(2))
        break
      }
      prev = y
    }
    const length = Math.hypot(b[0]-a[0],b[1]-a[1])
    const dx=(b[0]-a[0])/length, dz=(b[1]-a[1])/length
    const p = [b[0]+dx*.22-dz*side,b[1]+dz*.22+dx*side]
    const deck = top(culebra(...p).filter(y=>y>3 && y<5.09))
    if (Math.abs(deck-prev)>.09) issues.push('w1120835276/w1112173589 head at '+show(p)+
      ' has '+(prev-deck).toFixed(2)+' m drop to deck')
  }
  assert.deepEqual(issues,[])
})

test('assembled woodland, park and street foliage keep the paved walking and driving envelope clear', () => {
  const planted = [
    ['naosbosque',mat=>['Vegetation','Bark','Blossoms'].includes(mat)],
    ['naoscalzada',palette('96826b','758554','22523c','38754a','659545','416236','e33d31','b92d24')],
    ['naosparque',palette('998570','8a9a55','7e9f3e','418050','28593c','356944','ef5734','c83f26')]
  ].map(([id,accept])=>{
    const triangles = faces(id,accept)
    assert(triangles.length, id+' missing planting triangles')
    return {id,probe:surfaceOf(triangles)}
  })
  const issues = []
  for (const [id] of Object.entries(plan.widths)) {
    const road = roads.get(id)
    const width = plan.estimatedWidths[id]??plan.widths[id]
    const line = road?.line??points(id)
    const walking = /footway|track|path|cycleway|steps/.test(plan.features[id].tags.highway)
    let collisions = 0
    let first
    const owners = new Set()
    for (const side of [-.43,-.25,0,.25,.43]) {
      for (const p of lineSamples(line,width*side,.7,.12)) {
        const y = road ? top(road.probe(...p)) : top(probes.get('naossendero')(...p))
        if (!Number.isFinite(y)) continue
        for (const plant of planted) {
          const hits = [...plant.probe(...p,1),...plant.probe(...p,-1)]
          if (hits.some(h=>h>y+.09 && h<y+(walking?2.15:4))) {
            first ??= show(p)
            collisions++
            owners.add(plant.id)
          }
        }
      }
    }
    if (collisions) issues.push(id+' '+collisions+' low foliage probes from '+first+' in '+[...owners].join(', '))
  }
  assert.deepEqual(issues,[])
})

test('building approaches meet the park-bound corridor on both sides of their retained joints', () => {
  // Shared surveyed nodes are used to choose the junctions. Measure the
  // actual pavement on each leg in the assembled scene.
  const joins = [
    ['w1117863141','w198549291',[-1304.2,5974]],
    ['w1117863141','w1176297396',[-1305.91,5975.88]],
    ['w1176297396','w1121243944',[-1315.73,5987.95]],
    ['w198549291','w863562493',[-1206.02,6042.56]],
    ['w863562493','w863562487',[-1194.56,6024.19]],
    ['w198549291','w661613314',[-1152.52,6086.86]],
    ['w198549291','w661613315',[-1164.95,6086.03]],
    ['w661613314','w112620903',[-1152.49,6102.53]],
    ['w112620903','w1313376577',[-1115.08,6162.69]],
    ['w198549291','w863562488',[-915.26,6086.38]]
  ]
  const issues = []
  const built = [...probes]
  for (const [a,b,node] of joins) {
    const label = a+'/'+b
    const centerY = top(pavement(...node))
    if (!Number.isFinite(centerY)) issues.push(label+' no retained surface at '+show(node))
    for (const key of [a,b]) {
      const line = points(key)
      const i = line.findIndex(p=>p[0]===node[0] && p[1]===node[1])
      assert(i>=0,label+' mapped joint')
      for (const end of [line[i-1],line[i+1]].filter(Boolean)) {
        const length = Math.hypot(end[0]-node[0],end[1]-node[1])
        const target = node.map((value,j)=>value+(end[j]-value)*Math.min(2/length,1))
        for (const side of [-.55,0,.55]) {
          for (const p of lineSamples([node,target],side,.25,.13)) {
            const y = top(roads.get(key).probe(...p))
            const obstruction = built.flatMap(([id,probe])=>probe(...p)
              .filter(h=>h>y+.22 && h<y+1.95).map(h=>id+' '+(h-y).toFixed(2)+' m'))
            if (!Number.isFinite(y) || y<grade(...p)-.05 || obstruction.length) {
              const reason = obstruction.length ? [...new Set(obstruction)].join(', ') : 'absent/buried tile strip'
              issues.push(label+' interrupted '+key+' at '+show(p)+' by '+reason)
              break
            }
          }
        }
      }
    }
  }
  assert.deepEqual(issues,[])
})
