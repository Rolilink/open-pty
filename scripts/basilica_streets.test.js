// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import {blockStreet,streetLevel} from '../src/west.js'
import {makeTerrain} from '../src/relief.js'

const read = path => readFileSync(new URL('../public/'+path,import.meta.url))
const tile = JSON.parse(read('city/-1_-1.json'))
const byId = id => tile.roads.find(road => road[0]===id)
const avenue = 619834155
const sideRoads = [28878182,28878183,223218417]
const omitted = [
  [-1879.402,-253.0661],[-1894.3685,-210.6728],
  [-1962.768,-50.7106],[-1998.5403,5.1982]
]
const bytes = read('relief/heights.bin')
const ground = makeTerrain(JSON.parse(read('relief/grid.json')),
  bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
const close = (a,b) => assert.ok(Math.abs(a-b)<1e-8,`${a} differs from ${b}`)

function draw([id,width,,points]) {
  const streets = [], quads = [], triangles = []
  const batch = {
    tint(color) { this.color = color },
    street(axis,w,y,grade) { streets.push({axis,w,height:(x,z)=>grade(x,z)+y,color:this.color}) },
    quad(...vertices) { quads.push({vertices,color:this.color}) },
    triangle(...vertices) { triangles.push({vertices,color:this.color}) }
  }
  assert.equal(blockStreet(batch,id,points,width,.32+width*.015,streetLevel(id,ground)),true)
  return {streets,quads,triangles}
}

function distance([x,z],axis) {
  return Math.min(...axis.slice(1).map(([u,v],i) => {
    const [a,b] = axis[i]
    const dx = u-a, dz = v-b
    const t = Math.max(0,Math.min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
    return Math.hypot(x-a-t*dx,z-b-t*dz)
  }))
}

test('Central restores the four missing vertices at 10 m and draws exactly two dashed dividers', () => {
  const {streets,quads} = draw(byId(avenue))
  const main = streets.find(s => s.w===10)
  const original = byId(avenue)[3]
  assert.deepEqual(streets.map(s=>s.w),[12,10])
  assert.deepEqual(main.axis.filter(p=>!original.includes(p)),omitted)
  assert.deepEqual(main.axis.filter(p=>original.includes(p)),original)
  assert.deepEqual(omitted.map(([x,z])=>main.axis.findIndex(([u,v])=>u===x && v===z)),[3,5,8,10])
  const paint = quads.filter(q=>q.color===0xf2edda)
  assert.ok(paint.length>40 && paint.length%2===0)
  const adjoining = [
    ...sideRoads,1582878860,1570554155,1590523666,380228813,618626188
  ].flatMap(id=>tile.roads.filter(r=>r[0]===id))
  adjoining.push(...JSON.parse(read('city/-2_-1.json')).roads.filter(r=>r[0]===223218416))
  for (let i=0;i<paint.length;i+=2) {
    const a = paint[i].vertices, b = paint[i+1].vertices
    close(Math.hypot(a[0][0]-b[0][0],a[0][2]-b[0][2]),10/3)
    for (const strip of [a,b]) {
      for (const [x,y,z] of strip) close(y,main.height(x,z)+.055)
      for (let k=0;k<=8;k++) {
        const p = [0,2].map(j=>strip[0][j]+(strip[1][j]-strip[0][j])*k/8)
        for (const [id,width,,axis] of adjoining) {
          assert.ok(distance(p,axis)>width/2+.5,`paint near ${id} at ${p}`)
        }
      }
    }
  }
})

test('the three side streets meet Central at grade and taper back without paint or fixtures', () => {
  const {streets} = draw(byId(avenue))
  const main = streets.find(s=>s.w===10)
  for (const id of sideRoads) {
    const {streets,quads,triangles} = draw(byId(id))
    assert.deepEqual(streets.map(s=>s.w),[9,7])
    assert.ok(!quads.some(q=>[0xf2edda,0x386d83,0x323a3c].includes(q.color)))
    assert.ok(!triangles.some(t=>[0x654044,0x685637,0x3b5650].includes(t.color)))
    const side = streets[1]
    const mouth = side.axis.find(p=>main.axis.some(q=>p[0]===q[0] && p[1]===q[1]))
    assert.ok(mouth)
    close(main.height(...mouth)-side.height(...mouth),.006)
    const [x,z] = id===28878183 ? [-1948.3513,-73.6271] : [-1915.6141,-144.8873]
    close(side.height(x+9,z)-ground(x+9,z),.4445)
    close(side.height(mouth[0]+13,mouth[1])-ground(mouth[0]+13,mouth[1]),.425)
  }
})

test('one grounded stop and two vehicle heads fit outside the three junction approaches and buildings', () => {
  const {streets,quads,triangles} = draw(byId(avenue))
  const main = streets.find(s=>s.w===10)
  const supports = quads.filter(q=>q.color===0x888981)
  const poles = quads.filter(q=>q.color===0x687579)
  const stop = quads.filter(q=>q.color===0x386d83)
  const heads = quads.filter(q=>q.color===0x323a3c)
  assert.deepEqual([supports.length,poles.length,stop.length,heads.length],[15,15,5,10])
  for (const color of [0x654044,0x685637,0x3b5650]) {
    assert.equal(triangles.filter(t=>t.color===color).length,12)
  }
  const bases = [[-1942.809,-107.5816],[-1911,-135],[-1907,-151]]
  for (const [i,base] of bases.entries()) {
    const pad = supports.slice(i*5,i*5+5)
    const top = pad[0].vertices
    for (const [j,axis] of [[0,0],[1,2]]) close(top.reduce((s,p)=>s+p[axis]/4,0),base[j])
    const y = ground(...base)
    close(top[0][1]-y,i===0?.10:.13)
    for (const {vertices} of pad.slice(1)) {
      for (const [x,h,z] of vertices.slice(1,3)) close(h,ground(x,z)-.025)
    }
    const pole = poles.slice(i*5,i*5+5)
    close(pole[0].vertices[0][1]-y,i===0?2.48:3.75)
    const housing = i===0 ? stop : heads.slice((i-1)*5,i*5)
    const heights = housing.flatMap(q=>q.vertices.map(p=>p[1]-y))
    close(Math.min(...heights),i===0?2.18:3.05)
    close(Math.max(...heights),i===0?2.66:3.85)
    const fixture = [...pad,...pole,...housing,...(i===0?[]:triangles.filter(t=>
      [0x654044,0x685637,0x3b5650].includes(t.color) &&
      Math.hypot(t.vertices[0][0]-base[0],t.vertices[0][2]-base[1])<1))]
    for (const {vertices} of fixture) for (const [x,,z] of vertices) {
      assert.ok(distance([x,z],main.axis)>6)
      for (const id of sideRoads) assert.ok(distance([x,z],byId(id)[3])>4.5)
      for (const [,,,rings] of tile.buildings) for (const ring of rings) {
        const edge = [...ring,ring[0]]
        const crossings = edge.slice(1).filter(([u,v],j)=>{
          const [a,b] = edge[j]
          return (b>z)!==(v>z) && x<(u-a)*(z-b)/(v-b)+a
        })
        assert.equal(crossings.length%2,0)
        assert.ok(distance([x,z],edge)>3)
      }
    }
  }
  const [a,b] = main.axis.slice(6,8)
  const [x,z] = bases[0]
  assert.ok((b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(x-a[0])>0)
})
