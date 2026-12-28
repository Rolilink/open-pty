import assert from 'node:assert/strict'
import test from 'node:test'
import { existsSync, readFileSync } from 'node:fs'
import * as T from 'three'
import { build } from './index.js'
import { bridges, curb, terminal } from './survey.js'

const records = build(T)
const [main, annex] = records
const geometry = m => m.object.children[0].geometry

test('independent indexed landmarks, replacing only the T2 and adjacent outlines', () => {
  const next = build(T)
  assert.deepEqual(records.flatMap(r=>r.replaces), ['w553554329','w1311648675'])
  assert.match(main.heightBasis, /Post-Tensioning Institute/)
  assert.equal(annex.heightBasis, 'Model estimate')
  assert.equal(main.heightM,25.9)
  for (const [i,m] of records.entries()) {
    assert.ok(m.object.isGroup && m.object.name===m.name)
    assert.equal(m.object.children.length,1)
    assert.equal(m.object.position.length(),0)
    assert.notEqual(geometry(m),geometry(next[i]))
    assert.ok(m.sources.includes('https://www.openstreetmap.org/way/'+m.replaces[0].slice(1)))
    assert.ok(m.sources.every(url=>new URL(url).protocol==='https:'))
    const mesh = m.object.children[0]
    assert.ok(mesh.isMesh && mesh.material.vertexColors && mesh.receiveShadow && mesh.castShadow)
    const bounds = new T.Box3().setFromObject(m.object)
    const center = bounds.getCenter(new T.Vector3())
    assert.ok(Math.hypot(center.x,center.z,bounds.min.y)<0.0001)
    assert.ok(Math.abs(m.heightM-bounds.max.y)<0.001)
  }
})

for (const m of records) test(m.name+' has finite, consistently wound triangles', () => {
  const {attributes,index,boundingSphere} = geometry(m)
  const {position,normal} = attributes
  assert.ok(index.array instanceof Uint16Array)
  assert.ok(index.count%3===0 && index.count>0 && index.count/3<30000)
  assert.ok(boundingSphere.radius>0 && Number.isFinite(boundingSphere.radius))
  for (const attr of [position,normal,attributes.color]) {
    assert.equal(attr.count,position.count)
    assert.equal(attr.itemSize,3)
    assert.ok(attr.array.every(Number.isFinite))
  }
  const tri = new T.Triangle(), n = new T.Vector3(), vertex = n.clone()
  for (let i=0; i<index.count; i+=3) {
    const [a,b,c] = [index.getX(i),index.getX(i+1),index.getX(i+2)]
    assert.ok(Math.max(a,b,c)<position.count)
    tri.setFromAttributeAndIndices(position,a,b,c)
    assert.ok(tri.getArea()>1e-6,'degenerate triangle '+i/3)
    tri.getNormal(n)
    for (const j of [a,b,c]) {
      vertex.fromBufferAttribute(normal,j)
      assert.ok(Math.abs(vertex.length()-1)<1e-5 && n.dot(vertex)>0,'normal at '+j)
    }
  }
})

test('ground corners and the shared T1 throat agree with source WGS84 nodes', () => {
  // Independent lon/lat control points from the original PBF, before rotation.
  const controls = [
    [[-79.3919022,9.0603004],[-79.3906218,9.0629531],[-79.3894738,9.0623376],
     [-79.3889491,9.0653994],[-79.3889839,9.0654177],[-79.3890255,9.0654415]],
    [[-79.389121,9.065369],[-79.3892339,9.0654429],[-79.3899143,9.0643254],
     [-79.3898021,9.0642159]],
  ]
  for (const [i,m] of records.entries()) {
    const p = geometry(m).attributes.position
    for (const [lon,lat] of controls[i]) {
      const x = (lon-m.lon)*109967, z = (m.lat-lat)*110601
      let miss = Infinity
      for (let j=0; j<p.count; j++) {
        if (p.getY(j)===0) miss = Math.min(miss,Math.hypot(x-p.getX(j),z-p.getZ(j)))
      }
      assert.ok(miss<0.01,'projection error '+miss+' m at '+lon+','+lat)
    }
  }
})

test('all simplified tile corners line up, including the three T1 tie points', t => {
  const tile = new URL('../../public/city/7_-6.json',import.meta.url)
  if (!existsSync(tile)) return t.skip('Airport is outside the installed map')
  const manifest = JSON.parse(readFileSync(new URL('manifest.json',tile)))
  if (manifest.timestamp!=='2026-12-26T21:21:21Z') return t.skip('Different map snapshot')
  const {buildings} = JSON.parse(readFileSync(tile))
  const ring = id => buildings.find(([ref])=>ref===id)[3][0]
  for (const m of records) {
    const x = (m.lon-manifest.origin[0])*manifest.scale[0]
    const z = (manifest.origin[1]-m.lat)*manifest.scale[1]
    const p = geometry(m).attributes.position
    function matches([a,b]) {
      for (let j=0; j<p.count; j++) {
        if (Math.abs(x+p.getX(j)-a)>0.02) continue
        if (Math.hypot(x+p.getX(j)-a,z+p.getZ(j)-b)<0.02) return true
      }
      return false
    }
    assert.ok(ring(m.replaces[0]).every(matches))
    if (m===main) assert.equal(ring('w255540287').filter(matches).length,3)
  }
})

// Project plan samples into the actual group, including its centre correction.
// Front-face raycasting catches inverted caps that bounding boxes cannot.
const ray = new T.Raycaster()
const angle = 60.4*Math.PI/180, c = Math.cos(angle), s = Math.sin(angle)
function elevations(x,z) {
  const east = x*c + z*s - (main.lon+79.391)*109967
  const south = z*c - x*s - (9.063-main.lat)*110601
  ray.set(new T.Vector3(east,40,south),new T.Vector3(0,-1,0))
  return ray.intersectObject(main.object,true).map(hit=>hit.point.y)
}

test('roof covers both piers, all of the link and the elevated curb', () => {
  for (let x=-308; x<=342; x+=5) {
    assert.ok(elevations(x,60.6)[0]>12,'missing at '+x)
  }
  assert.ok(elevations(16,101)[0]>25)
  assert.ok(elevations(285,60)[0]>16)
  assert.ok(Math.abs(elevations(341.8,60)[0]-12.86)<0.01)
  assert.equal(elevations(343,60).length,0,'extends onto T1')
  for (const [x,z] of curb) {
    assert.ok(elevations(x,z-5.5)[0]>14)
    // Stay 5 cm inside the deck at the two open ends, clear of float32 rounding.
    const sample = Math.max(curb[0][0]+0.05,Math.min(x,curb.at(-1)[0]-0.05))
    assert.ok(elevations(sample,z).some(y=>y>=4 && y<7))
  }
  for (const [x,z] of terminal.slice(10,107)) {
    assert.ok(elevations(x,z)[0]>12,'uncovered facade at '+x)
  }
})

test('116 raised rooflights face upwards and remain exposed', () => {
  const {attributes:{position,color},index} = geometry(main)
  const sample = new T.Color(), glazing = new T.Color(0x7397a4)
  const tri = new T.Triangle(), center = new T.Vector3()
  let count = 0
  for (let i=0; i<index.count; i+=3) {
    sample.fromBufferAttribute(color,index.getX(i))
    if (sample.getHex()!==glazing.getHex()) continue
    tri.setFromAttributeAndIndices(position,index.getX(i),index.getX(i+1),index.getX(i+2))
    tri.getMidpoint(center)
    assert.ok(tri.getNormal(new T.Vector3()).y>0.7)
    ray.set(new T.Vector3(center.x,40,center.z),new T.Vector3(0,-1,0))
    assert.equal(ray.intersectObject(main.object,true)[0].faceIndex,i/3,'occluded rooflight')
    count++
  }
  assert.equal(count,116*2)
})

test('20 mapped jetways have a high pivot and a lower aircraft end', () => {
  assert.equal(new Set(bridges.map(([gate])=>gate)).size,20)
  for (const [i,[gate,way,path]] of bridges.entries()) {
    assert.equal(way,1341578322+i)
    const pivot = elevations(...path[1])[0]
    const end = elevations(...path.at(-1))[0]
    assert.ok(pivot>9 && pivot<11 && end>6 && end<7,'gate '+gate)
  }
})
