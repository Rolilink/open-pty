import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {stairsByTile,stairMesh,stairProfile} from '../src/hills.js'
import {makeTerrain} from '../src/relief.js'
import {tileMeshes} from '../src/geometry.js'

const read=f=>JSON.parse(readFileSync(f))
const manifest=read('public/city/manifest.json')
const h=makeTerrain(read('public/relief/grid.json'),readFileSync('public/relief/heights.bin').buffer)
const ways=[...stairsByTile.values()].flat()

test('Samaria preserves complete mapped stair paths with one owner and no generic duplicate',()=>{
  const ids=new Set(ways.map(w=>w.id))
  assert.equal(ids.size,49)
  assert.equal(ways.length,ids.size)
  assert.equal(read('src/samaria.json').source.sha256,manifest.sha256)
  for(const tile of manifest.tiles) {
    for(const [id] of read('public/city/'+tile.file).roads) assert.ok(!ids.has(id))
  }
  let length=0
  for(const {points,count} of ways) {
    assert.equal(count,null)
    const edges=stairProfile(points,h)
    for(const [i,[x,z]] of points.entries()) {
      assert.ok(edges.some(e=>Math.hypot(e.x-x,e.z-z)<1e-5))
      if(i)length+=Math.hypot(x-points[i-1][0],z-points[i-1][1])
    }
  }
  assert.ok(Math.abs(length-2927.51)<.01)
})

test('treads meet across bends, stay above the relief and batch by owner',()=>{
  let count=0
  for(const stairs of stairsByTile.values()) {
    let prior
    stairMesh({tint(){},quad(a,b,c,d){
      if(a[1]!==b[1] || a[1]!==c[1] || a[1]!==d[1])return
      count++
      for(const p of [a,b,c,d])assert.ok(p[1]>h(p[0],p[2]),p.toString())
      if(prior && prior[0]===a[0] && prior[2]===a[2])assert.ok(Math.abs(prior[1]-a[1])<.26)
      prior=b
    }},stairs,h)
    const meshes=tileMeshes({roads:[],buildings:[],stairs},new Set(),h)
    assert.equal(meshes.length,3)
    const p=meshes[2].geometry.attributes.position
    assert.ok(p.count/3<18000 && p.array.every(Number.isFinite))
  }
  assert.equal(count,2117)
})
