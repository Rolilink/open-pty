// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Box3, Ray, Triangle, Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {nativePads} from '../src/metro.js'
import {makeTerrain} from '../src/relief.js'

const read = path => readFileSync(new URL(path,import.meta.url))
const {roads} = JSON.parse(read('../public/city/-1_-1.json'))
const heights = read('../public/relief/heights.bin')
const ground = makeTerrain(JSON.parse(read('../public/relief/grid.json')),
  heights.buffer.slice(heights.byteOffset,heights.byteOffset+heights.byteLength),nativePads())

const stations = [
  {id: 386989162, node: [-1423.1929,-255.1012], segment: 0, pavement: 11, offset: 0},
  {id: 619834152, node: [-1591.8053,-463.3629], segment: 1, pavement: 10, offset: .49045}
]
const markerVertices = 174
const point = ([x,z]) => new Vector3(x,0,z)
const up = new Vector3(0,1,0)
const near = (actual,expected,tolerance=.001) =>
  assert.ok(Math.abs(actual-expected)<tolerance,`${actual} vs ${expected}`)
const positions = roads => tileMeshes({roads,buildings:[]},new Set(),ground)[0].geometry.attributes.position
const vertex = (mesh,i) => new Vector3().fromBufferAttribute(mesh,i)

test('C1 bus stop markers clear the carriageways and contact local ground or verge',()=>{
  for(const {id,node,segment,pavement,offset} of stations) {
    const owner = roads.filter(road=>road[0]===id)
    assert.equal(owner.length,1)
    const [[,,,axis]] = owner
    const start = point(axis[segment])
    const along = point(axis[segment+1]).sub(start).normalize()
    const across = new Vector3(-along.z,0,along.x)
    const mesh = positions(owner)
    const fixture = Array.from({length:markerVertices},(_,i)=>vertex(mesh,i))
    const footing = fixture.slice(0,30)
    const footBounds = new Box3().setFromPoints(footing)
    const anchor = footBounds.getCenter(new Vector3()).setY(0)
    const shift = anchor.clone().sub(point(node))
    near(shift.dot(along),0)
    near(shift.dot(across),offset)
    near(Math.max(...fixture.map(p=>p.y))-footBounds.max.y,1.78)
    // Window and wheel faces must face traffic under back-face culling.
    for(let i=120;i<markerVertices;i+=3) {
      const face = new Triangle(...fixture.slice(i,i+3))
      assert.ok(face.getNormal(new Vector3()).dot(across)<-.99)
    }
    for(const p of fixture) {
      assert.ok(p.clone().sub(start).dot(across)>=pavement/2+.30)
      assert.ok(Math.abs(p.clone().sub(anchor).dot(along))<.211)
    }

    // Query the triangles actually emitted by the renderer. At Perú the
    // footing belongs on the verge. At Justo any pavement hit is a failure.
    const pavementHits = p => {
      const ray = new Ray(p.clone().addScaledVector(up,3),up.clone().negate())
      const hits = []
      for(let i=markerVertices;i<mesh.count;i+=3) {
        const hit = ray.intersectTriangle(vertex(mesh,i),vertex(mesh,i+1),vertex(mesh,i+2),false,new Vector3())
        if(hit) hits.push(hit.y)
      }
      return hits
    }
    for(const p of footing) {
      const hits = pavementHits(p)
      assert.equal(hits.length>0,offset>0)
      const surface = hits.length ? Math.max(...hits) : ground(p.x,p.z)
      const inset = surface-p.y
      if(p.y<footBounds.max.y-.001) assert.ok(inset>0 && inset<.06,`footing embedment ${inset}`)
      else assert.ok(inset<-.06,`footing exposed height ${-inset}`)
    }

    // Check the complete fixture envelope against nearby rendered roads.
    const nearby = roads.filter(([way,,,points])=>way!==id && points.some(p=>point(p).distanceTo(anchor)<30))
    const neighbors = positions(nearby)
    const bounds = new Box3().setFromPoints(fixture)
    bounds.min.y = bounds.max.y = 0
    for(let i=0;i<neighbors.count;i+=3) {
      const tri = new Triangle(...[0,1,2].map(j=>vertex(neighbors,i+j).setY(0)))
      assert.ok(!bounds.intersectsTriangle(tri),`w${id} marker overlaps nearby paving`)
    }

    // The next vertices belong to the first road ribbon, at its start.
    assert.ok(vertex(mesh,markerVertices).distanceTo(anchor)>10)
  }
})
