// SPDX-License-Identifier: CC0-1.0
import {readFileSync} from 'node:fs'
import test from 'node:test'
import assert from 'node:assert/strict'
import {grade} from './display_grade.mjs'
import {districtCover} from '../src/district_cover.js'
import {districtSteps} from '../src/district_steps.js'
import {stairMesh,stairsByTile} from '../src/hills.js'
import {fitCrossing,ameliaCrossing} from '../src/amelia_crossing.js'
import {mergeStreets} from '../src/north_streets.js'

const read=f=>JSON.parse(readFileSync(f+'.json'))
const keys=read('src/curb-tiles')

test('compiled district cover and estimated trees have a single tile owner',()=>{
  const totals=new Map(),steps=new Set(),courts=new Set()
  let treads=0
  const batch={tint(){},triangle(){},quad(...p){
    if(p.some(v=>Math.abs(v[1]-p[0][1])>.001))return
    for(const [x,y,z]of p)assert(y>=grade(x,z),'buried tread '+[x,y,z])
    treads++
  }}
  stairMesh(batch,[...stairsByTile.values()].flat(),grade)
  const before=treads
  for(const [key,codes] of Object.entries(keys)){
    const layers=codes.map(k=>read('public/curbs/'+k+'/'+key))
    const scene=mergeStreets(layers),[x,z]=key.split('_').map(i=>+i*2000)
    const reverse=mergeStreets([...layers].reverse())
    for(const [index,row]of scene.ways)assert.deepEqual(row,reverse.ways.get(index))
    const {colors,trees}=districtCover(scene,x,z,null)
    let local=0
    for(const [i,layer] of layers.entries()){
      if(!layer.districtPass)continue
      const k=codes[i],total=totals.get(k)??{coverCells:0,canopy:0,stairs:0,courts:0}
      totals.set(k,total)
      for(const [r,c,text] of layer.cover??[]){
        assert(Number.isInteger(r)&&Number.isInteger(c)&&r>=0&&r<100&&c>=0&&c+text.length<=100)
        for(const mark of text){
          if(mark==='.')continue
          total.coverCells++
          if(mark==='T'){total.canopy++;local++}
        }
        assert(colors?.length===40000)
      }
      for(const flight of layer.stairs??[]){
        assert(!steps.has(flight.id),flight.id)
        steps.add(flight.id)
        districtSteps(batch,flight.points,flight.width,grade,flight)
        total.stairs++
      }
      for(const pitch of layer.courts??[]){
        assert(!courts.has(pitch.id),pitch.id)
        courts.add(pitch.id)
        total.courts++
      }
    }
    assert.equal(trees?.length??0,local)
    for(const [u,v] of trees??[])assert(u>=x&&v>=z&&u<x+2000&&v<z+2000)
  }
  for(const [code,row]of totals){
    const {stats}=read('models/curbs/'+code)
    for(const [k,n]of Object.entries(row))assert.equal(n,stats[k]??0,code+' '+k)
  }
  assert(treads>before&&before>0)
})

test('blue footbridge spans the grade and climbs through both switchbacks',()=>{
  const key='0_-4'
  const scene=mergeStreets(keys[key].map(k=>read('public/curbs/'+k+'/'+key)))
  const span=[...scene.spans.values()].find(s=>s[0]===ameliaCrossing)
  const [,,[p],supports]=fitCrossing(span,grade)
  for(const [x,z,y] of [p[0],p.at(-1)])assert(Math.abs(y-grade(x,z)-.35)<.005)
  let landings=0
  for(let i=1;i<p.length;i++){
    const [x,z,y]=p[i],[X,Z,Y]=p[i-1]
    if(Math.abs(y-Y)<.001)landings++
    assert(Math.abs(y-Y)<.13*Math.hypot(x-X,z-Z))
    if(x>1577&&x<1608&&z> -7042&&z< -7032)assert(y-grade(x,z)>5.18)
  }
  assert(landings>=7)
  assert.equal(supports.length,4)
  assert(supports.every(row=>row[3]>1))
})
