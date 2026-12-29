// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Box3, Triangle, Vector3} from 'three'
import {calidoniaFurniture} from '../src/calidonia.js'
import {tileMeshes} from '../src/geometry.js'
import {nativePads} from '../src/metro.js'
import {makeTerrain} from '../src/relief.js'

const read = path => readFileSync(new URL(path,import.meta.url))
const city = JSON.parse(read('../public/city/-1_-1.json'))
const heights = read('../public/relief/heights.bin')
const ground = makeTerrain(JSON.parse(read('../public/relief/grid.json')),
  heights.buffer.slice(heights.byteOffset,heights.byteOffset+heights.byteLength),nativePads())
const stations = new Map([
  [600407152,[
    {node:[-1773.0969,-780.8762],segment:1,closed:true}, // n11419828404 v2
    {node:[-1648.6473,-635.2368],segment:7} // n5709288235 v3
  ]],
  [1568985178,[{node:[-1694.6355,-554.5534],segment:0}]], // n1613904557 v4
  [148286758,[]]
])
const fixtureSize = 120
const meshPositions = road => tileMeshes({roads:[road],buildings:[]},new Set(),ground)[0]
  .geometry.attributes.position
const vertex = (positions,i) => new Vector3().fromBufferAttribute(positions,i)
const near = (actual,expected) =>
  assert.ok(Math.abs(actual-expected)<.01,`${actual} vs ${expected}`)

test('Perejil renders exactly one grounded gate at each mapped station',()=>{
  const roads = new Map()
  const fixtures = []
  for(const [id,expected] of stations) {
    const matches = city.roads.filter(row=>row[0]===id)
    assert.equal(matches.length,1,`w${id} ribbon count`)
    const [road] = matches
    const [,width,,points] = road
    let count = 0
    const batch = {tint(){},quad(){count+=6},triangle(){count+=3}}
    calidoniaFurniture(batch,id,points,ground)
    assert.equal(count,expected.length*fixtureSize,`w${id} fixture count`)
    const positions = meshPositions(road)
    roads.set(id,{positions,start:count})
    for(const [index,station] of expected.entries()) {
      const vertices = Array.from({length:fixtureSize},(_,i)=>vertex(positions,index*fixtureSize+i))
      fixtures.push({id,width,points,vertices,...station})
    }
  }

  for(const {id,width,points,vertices,node,segment,closed} of fixtures) {
    const point = ([x,z]) => new Vector3(x,0,z)
    const forward = point(points[segment+1]).sub(point(points[segment])).normalize()
    const across = new Vector3(-forward.z,0,forward.x)
    const foot = vertices.slice(0,30)
    const anchor = new Box3().setFromPoints(foot).getCenter(new Vector3()).setY(0)
    near(anchor.clone().sub(point(node)).dot(forward),0)
    const bottom = foot.filter(p=>p.y<ground(p.x,p.z))
    assert.ok(bottom.length>=4)
    for(const p of bottom) near(p.y,ground(p.x,p.z)-.025)
    const project = p => {
      const offset = p.clone().sub(point(node))
      return new Vector3(offset.dot(across),p.y,offset.dot(forward))
    }
    const base = new Box3().setFromPoints(foot.map(project))
    const arm = new Box3().setFromPoints(vertices.slice(60).map(project))
    if(closed) {
      assert.ok(arm.min.x < -width/2 && arm.max.x > width/2,'closed arm spans both road edges')
      assert.ok(arm.min.z > -.06 && arm.max.z < .06,'closed arm crosses at the mapped station')
    } else {
      assert.ok(arm.min.x > width/2 || arm.max.x < -width/2,'estimated arm pose clears the lane')
    }
    base.min.y = base.max.y = 0
    for(const {positions,start} of roads.values()) {
      for(let i=start;i<positions.count;i+=3) {
        const corners = [0,1,2].map(j=>project(vertex(positions,i+j)))
        const triangle = new Triangle(...corners)
        assert.ok(!arm.intersectsTriangle(triangle),`w${id} arm clears the pavement in 3D`)
        for(const p of corners) p.y = 0
        assert.ok(!base.intersectsTriangle(triangle),`w${id} footing clears pavement in plan`)
      }
    }
  }
})
