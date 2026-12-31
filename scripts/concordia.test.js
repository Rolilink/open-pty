// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {nativePads} from '../src/metro.js'
import {sample,surfaces} from './cinta_probes.mjs'

const bytes=p=>Uint8Array.from(readFileSync(p)).buffer
const read=f=>JSON.parse(readFileSync(f))
const {features}=read('models/skyline/concordia.plan.json')
const route=n=>features['w'+n].points
const sites=nativeSites(),m=sites.find(s=>s.id==='concordia')
const terrain=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(terrain,[])
const lods={
  near:await loadSite(m,bytes(m.url)),
  mid:silhouette(read('public/concordia-mid.json')),
  far:silhouette(read('models/far.json').concordia)
}
const layers=Object.entries(lods).map(([level,obj])=>{
  obj.position.set(m.x,m.groundM,m.z)
  obj.updateMatrixWorld(true)
  return [level,surfaces([obj])]
})
const distance=([x,z],[a,b])=>Math.hypot(x-a,z-b)
const mix=([x,z],[a,b],t)=>[x+(a-x)*t,z+(b-z)*t]
const trim=(a,b,d)=>mix(a,b,d/distance(a,b))
const [start,node,end]=route(158536972)
const [far]=route(1266570258),[,corner,turn]=route(1316497270)
const [,foot]=route(1316497269)
const deck=22.57,landing=19.792

test('Concordia replaces five flat lines, never the motor road or the mall',()=>{
  assert.deepEqual(m.replaces,[])
  assert.deepEqual(m.suppressedRoads,[158536972,1266570259,1316497267,1316497268,1316497270])
  for(const n of m.suppressedRoads)assert.deepEqual(sites.filter(s=>s.suppressedRoads.includes(n)).map(s=>s.id),[m.id])
  const sources=read('models/skyline/concordia.sources.json')
  assert.equal(sources[0].sha256,read("public/city/manifest.json").sha256)
  for(const [id,f] of Object.entries(features))
    assert.ok(sources.some(s=>s.url.endsWith('/'+id.slice(1)+'/history/'+f.v)),id)
  const images=sources.filter(s=>s.captureId&&s.verified&&s.license==='CC-BY-SA-4.0')
  assert.equal(new Set(images.map(s=>s.sha256)).size,6)
  assert.equal(new Set(images.map(s=>s.captureId)).size,6)
  assert.deepEqual(route(1266570258)[1],start)
  assert.deepEqual(route(1316497270)[0],node)
  assert.deepEqual(route(1316497269)[0],turn)
})

test('Concordia exported stair and deck centerlines stay open through both turns at each distance',()=>{
  const lines=[
    [far,trim(start,far,1.42),ground(...far)+.573,deck],
    [trim(start,far,1.42),start,deck,deck],
    [start,end,deck,deck],
    [foot,trim(turn,foot,1.14),ground(...foot)+.571,landing],
    [trim(turn,foot,1.14),turn,landing,landing],
    [turn,trim(turn,corner,1.14),landing,landing],
    [trim(turn,corner,1.14),trim(corner,turn,1.14),landing,deck],
    [trim(corner,turn,1.14),corner,deck,deck],
    [corner,node,deck,deck]
  ]
  for(const [level,hit] of layers)for(const [a,b,lo,hi] of lines){
    const defects=[]
    sample([a,b],(x,z)=>{
      const y=lo+(hi-lo)*distance(a,[x,z])/distance(a,b)
      const heights=hit(x,z,0).map(h=>h-y)
      if(!heights.some(h=>h>-.045&&h<.215)||heights.some(h=>h>.255&&h<2.025))
        defects.push([x,z,...heights].map(v=>+v.toFixed(2)))
    },.105)
    assert.equal(defects.length,0,level+' '+JSON.stringify(defects.slice(0,3)))
  }
})

test('Concordia lane probes stay clear below the span in the exported mesh',()=>{
  const road=route(557053863),p=road[8]
  assert.equal(features.w557053863.tags.lanes,'4')
  for(const [level,hit] of layers)for(const offset of [-6,-4.84,-1.62,0,1.62,4.84,6]){
    const line=[trim(p,road[7],15),p,trim(p,road[9],19)].map(([x,z])=>[x+.83*offset,z+.557*offset])
    sample(line,(x,z)=>{
      const y=ground(x,z),h=hit(x,z,0).map(a=>a-y)
      assert.ok(h.some(v=>v>.46&&v<.64),level+' road '+[x,z,...h])
      assert.ok(!h.some(v=>v>.78&&v<5.37),level+' clearance '+[x,z,...h])
    },.31)
  }
})
