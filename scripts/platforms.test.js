import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {registerHooks} from 'node:module'
import {makeTerrain} from '../src/relief.js'
import {releaseSites} from './check_sources.mjs'

// Select the release registry in Node. All geometry, track profiles,
// road clearance and terrain routines are the same as the browser's.
const hooks=registerHooks({
  resolve(name,context,next) {
    if(name!=='#scene-list')return next(name,context)
    const data='export default '+JSON.stringify(releaseSites)
    return {shortCircuit:true,url:'data:text/javascript,'+encodeURIComponent(data)}
  }
})
const {prepareMetro,stationPads,nativePads,roadClearance,platformIds}=await import('../src/metro.js')
const {tileMeshes}=await import('../src/geometry.js')
hooks.deregister()

const read = path => readFileSync(new URL('../public/'+path,import.meta.url))
const json = path => JSON.parse(read(path))
const grid = json('relief/grid.json')
const heights = read('relief/heights.bin')
const buffer = heights.buffer.slice(heights.byteOffset,heights.byteOffset+heights.length)
const raw = makeTerrain(grid,buffer)
const ground = makeTerrain(grid,buffer,[...nativePads(),...stationPads(raw)])
const corridors = json('corridors.json')
const offTrack = prepareMetro(corridors,ground)
const tracks = Object.values(corridors).flat().filter(([kind])=>kind.startsWith('metro'))

const stations = [
  ['w533186421','0_-5','metro1'],
  ['w684868252','2_-4','metro2'],
  ['w684874791','5_-6','metro2'],
  ['w581769337','0_-4','metro1'],
  ['w701608039','0_-4','metro1'],
  ['w1286623293','-1_-7','metro1'],
  ['w684868238','8_-8','metro2']
]

// Include crossings close to an end wall, even between two profile nodes.
function inside(ring,x,z) {
  let hit = false
  let [u,v] = ring.at(-1)
  for (const [a,b] of ring) {
    if ((v>z)!==(b>z) && x<u+(a-u)*(z-v)/(b-v)) hit = !hit
    u=a
    v=b
  }
  return hit
}

function sample(points,ring,check) {
  for (let i=1; i<points.length; i++) {
    const a = points[i-1], b = points[i]
    const count = Math.ceil(Math.hypot(b.x-a.x,b.z-a.z))
    for (let j=0; j<=count; j++) {
      const t = j/count
      const x = a.x+(b.x-a.x)*t, z = a.z+(b.z-a.z)*t
      if (inside(ring,x,z)) check(x,z,a.y+(b.y-a.y)*t)
    }
  }
}

// Read both faces of each slab from its perimeter walls. Each small square
// top consists of two triangles with the same bounds, giving the post centre.
function surfaces(mesh,ring) {
  const p = mesh.geometry.attributes.position
  const corner = (x,z)=>Math.fround(x)+','+Math.fround(z)
  const outline = new Set(ring.map(([x,z])=>corner(x,z)))
  const heights = new Set(), posts = []
  for (let i=0; i<p.count; i++) {
    if (outline.has(corner(p.getX(i),p.getZ(i)))) heights.add(p.getY(i))
  }
  for (let i=0; i<p.count; i+=3) {
    const y = p.getY(i)
    if (heights.has(y)) continue
    if (p.getY(i+1)!==y || p.getY(i+2)!==y) continue
    const xs = [p.getX(i),p.getX(i+1),p.getX(i+2)]
    const zs = [p.getZ(i),p.getZ(i+1),p.getZ(i+2)]
    const width = Math.max(...xs)-Math.min(...xs)
    const x = (Math.max(...xs)+Math.min(...xs))/2
    const z = (Math.max(...zs)+Math.min(...zs))/2
    posts.push({x,z,width})
    i+=3
  }
  assert.equal(heights.size,6)
  const [bottom,deck,ceiling,,,roof] = [...heights].sort((a,b)=>a-b)
  return {bottom,deck,ceiling,roof,posts}
}

function inspectStation([ref,key,line]) {
  const {buildings,roads} = json('city/'+key+'.json')
  const row = buildings.find(([id])=>id===ref)
  assert.ok(row && platformIds.has(ref))
  const ring = row[3][0]
  // Keep the site mesh road-only so its vertices can be checked directly.
  // offTrack and the profiles above still use the entire corridor graph.
  const [site,mesh] = tileMeshes({buildings:[row],roads,offTrack},new Set(),ground)
  const [record] = mesh.userData.records
  assert.equal(record.ref,ref)
  assert.equal(record.source,'station')
  const {bottom,deck,ceiling,roof,posts} = surfaces(mesh,ring)
  assert.ok(Math.abs(roof-Math.min(...ring.map(p=>ground(...p)))-record.h)<.051)

  const under = new Set(), through = new Set()
  for (const [kind,id,,,profile] of tracks) {
    sample(profile,ring,(x,z,y)=>{
      assert.ok(y>ground(x,z)+5)
      if (kind===line) {
        through.add(id)
        assert.ok(Math.abs(y-deck-.85)<.01,`rail ${y} at ${x},${z}, deck ${deck}`)
        assert.ok(ceiling>y+4)
      } else {
        under.add(id)
        assert.ok(bottom>y+4)
      }
    })
  }
  if (ref==='w701608039') assert.equal(through.size,0)
  else assert.ok(through.size>=2)
  if (ref==='w581769337') assert.ok(under.size>0)

  const clear = roadClearance(roads)
  assert.ok(posts.some(p=>p.width>.6),'expected ground supports')
  for (const {x,z,width} of posts) {
    assert.ok(offTrack(x,z))
    if (width>.6) assert.ok(clear(x,z),`shaft on carriageway at ${x},${z}`)
  }
  const pavement = site.geometry.attributes.position
  let samples = 0
  for (let i=0; i<pavement.count; i++) {
    const x = pavement.getX(i), z = pavement.getZ(i)
    if (!inside(ring,x,z)) continue
    samples++
    assert.ok(bottom>pavement.getY(i)+4,`low deck over road at ${x},${z}`)
  }
  assert.ok(samples>0,'expected road samples beneath deck')
  site.geometry.dispose()
  mesh.geometry.dispose()
  return [deck,roof]
}

for (const station of stations) test(station[0]+' elevated platform on '+station[2],()=>{
  const levels = inspectStation(station)
  if (station[0]==='w701608039') {
    const main = stations.find(([id])=>id==='w581769337')
    assert.deepEqual(levels,inspectStation(main),'San Miguelito wing must meet the upper station')
  }
})

test('level approaches respect the existing 4.5% grade limit',()=>{
  for (const [,id,,,profile] of tracks) {
    for (let i=1; i<profile.length; i++) {
      const a = profile[i-1], b = profile[i]
      assert.ok(Math.abs(a.y-b.y)<=.045*Math.hypot(a.x-b.x,a.z-b.z)+1e-7,id)
    }
  }
})
