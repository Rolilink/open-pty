// Reproduce the active viewer terrain including the cuts and platform pads.
// SPDX-License-Identifier: CC0-1.0
import {readFileSync as read, writeFileSync, existsSync} from 'node:fs'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads, stationPads} from '../src/metro.js'
import {stadiumPads} from '../src/crossings.js'
import {channel} from '../src/north.js'
import {roadDecks} from '../src/decks.js'

function guard(){
  if(existsSync('.cache/PAUSE') || existsSync(process.env.OPEN_PTY_PAUSE||'.cache/PAUSE'))
    throw Error('Paused')
}
guard()
const data=f=>JSON.parse(read('public/'+f+'.json'))
const [route,crossings,west,east,north,pacora,avenidas,bridges]=
  ['centenario','crossings','west','east','north','pacora','avenidas','decks'].map(data)
const grid=data('relief/grid')
const sample=read('public/relief/heights.bin')
const bytes=sample.buffer.slice(sample.byteOffset,sample.byteOffset+sample.byteLength)
const raw=makeTerrain(grid,bytes)
const {ties}=roadDecks(bridges)
const platforms=[...nativePads(),...stationPads(raw),...stadiumPads(raw)]
const streams=[channel(north.stream),...Object.values(pacora.streams).map(v=>channel(v))]
for(const w of west.ways) w.width=avenidas.widths[w.id]??w.width
const terrain=makeTerrain(grid,bytes,[...platforms,...ties,...north.waterLevels,...pacora.waterLevels,
  ...pacora.slopes.anchors])
const grade=cutTerrain(terrain,[...route.ways,...crossings.ways,...east.ways,...west.ways,
  ...north.ways,...pacora.ways,...avenidas.ways,...streams])
const group=process.argv.includes('--streets')?'streets':'centro'
const input=JSON.parse(read('.cache/'+group+'-plan.json'))
const grades={},edges={}
for (const [id,b] of Object.entries(input.buildings)){
  guard()
  if(b.model || input.nested[id]) continue
  let low=Infinity,high=-Infinity
  if(group==='streets')edges[id]=[]
  for(const ring of b.outline) ring.forEach(([x,z],i)=>{
    const [u,v]=ring[(i+1)%ring.length], steps=Math.max(1,Math.ceil(Math.hypot(x-u,z-v)))
    for(let j=0;j<steps;j++){
      const y=grade(x+j*(u-x)/steps,z+j*(v-z)/steps)
      if(group==='streets')edges[id].push([x+j*(u-x)/steps,z+j*(v-z)/steps,y])
      low=Math.min(low,y)
      high=Math.max(high,y)
    }
  })
  if(!Number.isFinite(high+low))throw Error(id)
  grades[id]=[Math.round((low+high)*500)/1000,Math.floor((low-.4)*100)/100]
}
guard()
if(group==='streets')writeFileSync('.cache/streets-curbs.json',JSON.stringify(edges))
writeFileSync('.cache/'+group+'-grades.json',JSON.stringify(grades))
console.log('Fitted terrain for '+Object.keys(grades).length+' buildings')
