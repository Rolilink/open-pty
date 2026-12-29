// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Color, Raycaster, Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'

const tiles = ['-1_-1', '-1_0'].map(id =>
  JSON.parse(readFileSync(new URL('../public/city/'+id+'.json',import.meta.url))))
const [justo,cuba,calle35,calle36,calle36West] = [265035144,619834153,589716807,386987699,380228814]
const ground = (x,z) => 20+.006*x-.009*z
const lift = width => .32+.015*width
const road = (tile,id) => {
  const matches = tiles[tile].roads.filter(row => row[0]===id)
  assert.equal(matches.length,1,'w'+id)
  return matches[0]
}
const render = row => tileMeshes({roads:[row],buildings:[]},new Set(),ground)[0]
const near = (actual,expected) =>
  assert.ok(Math.abs(actual-expected)<.002,`${actual} vs ${expected}`)
const axis = ([x,z],[u,v]) => {
  const length = Math.hypot(u-x,v-z), dx = (u-x)/length, dz = (v-z)/length
  return {
    length,
    along: (a,b) => (a-x)*dx+(b-z)*dz,
    across: (a,b) => (b-z)*dx-(a-x)*dz,
    at: (s,t=0) => [x+s*dx-t*dz,z+s*dz+t*dx]
  }
}

function trianglesAt(mesh,height,tint) {
  const {position,color} = mesh.geometry.attributes
  const rgb = new Color(tint).toArray()
  const triangles = []
  for(let i=0;i<position.count;i+=3) {
    const vertices = [i,i+1,i+2].map(j => [position.getX(j),position.getY(j),position.getZ(j)])
    if(vertices.every(([x,y,z],j) => Math.abs(y-ground(x,z)-height)<.002 &&
      Math.abs(color.getX(i+j)-rgb[0])<.001 &&
      Math.abs(color.getY(i+j)-rgb[1])<.001 &&
      Math.abs(color.getZ(i+j)-rgb[2])<.001)) triangles.push(vertices)
  }
  return triangles
}

const paint = (row,mesh=render(row)) => trianglesAt(mesh,lift(row[1])+.055,0xf2edda)
const extents = (segment,triangles) => triangles.map(points => {
  const s = points.map(([x,,z]) => segment.along(x,z))
  return [Math.min(...s),Math.max(...s)]
})

test('Justo has three dividers and paint-free intervals at all five original internal nodes',()=>{
  const row = road(0,justo)
  const segment = axis(...row[3])
  const triangles = paint(row)
  const junctions = [
    [-1560.6187,-28.9553,5.5], // n317441450
    [-1550.5127,-46.7179,4],   // n14411107988
    [-1533.8637,-75.9718,4],   // n14411107987
    [-1523.7357,-93.7675,5.5], // n3903298865
    [-1487.1387,-158.0931,5.5] // n317441222
  ].map(([x,z,gap]) => [segment.along(x,z),gap])
  const dividers = [-2.25,0,2.25]
  for(const points of triangles) {
    const offsets = points.map(([x,,z]) => segment.across(x,z))
    near(Math.max(...offsets)-Math.min(...offsets),.17)
    assert.ok(dividers.some(s => Math.abs(s-(Math.max(...offsets)+Math.min(...offsets))/2)<.002))
  }
  const gaps = [[0,4],...junctions,[segment.length,4]]
  for(const offset of dividers) {
    const stripes = triangles.filter(([[x,,z]]) => Math.abs(segment.across(x,z)-offset)<.09)
    const spans = extents(segment,stripes)
    for(const [i,[s,gap]] of gaps.entries()) {
      assert.ok(spans.every(([lo,hi]) => hi<=s-gap+.002 || lo>=s+gap-.002))
      if(i) assert.ok(spans.some(([lo,hi]) => lo>=gaps[i-1][0]+gaps[i-1][1]-.002 && hi<=s-gap+.002))
    }
  }
})

test('Cuba retains three lanes and only removes dashes at Calles 35 and 36',()=>{
  const row = road(0,cuba)
  // Perú uses the same base pavement and dash phase. Run it on Cuba's axis
  // to get the original dash stations with a single centre divider.
  const baseline = paint([702927500,...row.slice(1)])
  const actual = paint(row)
  const junctions = [[-1632.944,-155.8036],[-1669.2991,-90.9693]]
  let total = 0
  for(let i=1;i<row[3].length;i++) {
    const segment = axis(row[3][i-1],row[3][i])
    const onDivider = (triangles,offset) => triangles.filter(points => points.every(([x,,z]) =>
      Math.abs(segment.across(x,z)-offset)<.09 &&
      segment.along(x,z)>-.002 && segment.along(x,z)<segment.length+.002))
    const expected = extents(segment,onDivider(baseline,0)).filter(([lo,hi]) =>
      junctions.every(([x,z]) => {
        const s = segment.along(x,z)
        return Math.abs(segment.across(x,z))>4.5 || hi<=s-4.5 || lo>=s+4.5
      }))
    for(const offset of [-1.5,1.5]) {
      const spans = extents(segment,onDivider(actual,offset))
      assert.equal(spans.length,expected.length)
      spans.forEach(([lo,hi],j) => {
        near(lo,expected[j][0])
        near(hi,expected[j][1])
      })
      total += spans.length
    }
  }
  assert.equal(total,actual.length)
  assert.ok(total>0 && total<baseline.length*2)
})

test('Hatillo asphalt keeps the existing road widths, verge widths and grade',()=>{
  for(const id of [justo,calle35,calle36,calle36West]) {
    const row = road(0,id)
    const width = id===justo?9:7
    assert.equal(row[1],width)
    const mesh = render(row)
    const legacy = render([-1,...row.slice(1)])
    assert.deepEqual(trianglesAt(mesh,lift(width),0x686e71),
      trianglesAt(legacy,lift(width),width===9?0xfff6da:0xf4efe2))
    const verge = trianglesAt(mesh,lift(width)-.08,0xabaea6)
    assert.ok(verge.length)
    assert.deepEqual(verge,trianglesAt(legacy,lift(width)-.08,0xabaea6))
    if(id!==justo) assert.equal(paint(row,mesh).length,0)
  }
  const row = road(0,cuba)
  assert.equal(row[1],9)
  const baseline = render([702927500,...row.slice(1)])
  const mesh = render(row)
  for(const [tint,height] of [[0x707b80,.455],[0xb7bcb6,.375]]) {
    const surface = trianglesAt(mesh,height,tint)
    assert.ok(surface.length)
    assert.deepEqual(surface,trianglesAt(baseline,height,tint))
  }
})

test('Calle 36 changes from asphalt to concrete at Justo, and both Calle 37 segments remain asphalt',()=>{
  for(const [id,color] of [[calle36,0x686e71],[28878157,0xaaa49a],[380227015,0x686e71],[28878318,0x686e71]]) {
    const row = road(0,id)
    assert.equal(row[1],7)
    const mesh = render(row)
    const legacy = render([-1,...row.slice(1)])
    for(const [height,tint,oldTint] of [[lift(7),color,0xf4efe2],[lift(7)-.08,0xabaea6,0xabaea6]]){
      const actual = trianglesAt(mesh,height,tint)
      assert.ok(actual.length)
      assert.deepEqual(actual,trianglesAt(legacy,height,oldTint))
    }
    assert.equal(paint(row,mesh).length,0)
  }
  for(const [west,east] of [[calle36,28878157],[380227015,28878318]]) {
    const joint=road(0,west)[3].find(([x,z])=>road(0,east)[3].some(([a,b])=>a===x && b===z))
    assert.ok(joint)
    for(const id of [west,east]){
      const mesh=render(road(0,id))
      const [x,z]=joint
      const hits=new Raycaster(new Vector3(x,30,z),new Vector3(0,-1,0)).intersectObject(mesh)
      assert.ok(hits.some(h=>Math.abs(h.point.y-ground(x,z)-lift(7))<.002))
    }
  }
})

test('avenue pavement spans the tile edge and ties to roads owned by the adjacent tile',()=>{
  const heightAt = (mesh,[x,z]) => new Raycaster(new Vector3(x,30,z),new Vector3(0,-1,0))
    .intersectObject(mesh).find(hit => Math.abs(hit.point.y-ground(x,z)-.455)<.002)?.point.y
  for(const [id,neighbor] of [[justo,702928750],[cuba,1587007435]]) {
    const row = road(0,id)
    const mesh = render(row)
    const edge = row[3].findIndex(([x,z],i) => i && z*row[3][i-1][1]<0)
    assert.ok(edge>0)
    const [a,b] = row[3].slice(edge-1,edge+1)
    const segment = axis(a,b)
    const station = -a[1]/(b[1]-a[1])*segment.length
    for(const delta of [-.2,.2]) {
      const point = segment.at(station+delta)
      near(heightAt(mesh,point),ground(...point)+.455)
    }
    const adjacent = road(1,neighbor)
    const join = id===justo?row[3][0]:row[3].at(-1)
    assert.ok(adjacent[3].some(([x,z]) => x===join[0] && z===join[1]))
    for(const piece of [mesh,render(adjacent)]) near(heightAt(piece,join),ground(...join)+.455)
  }
})
