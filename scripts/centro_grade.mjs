// Reproduce the active viewer terrain including the cuts and platform pads.
// SPDX-License-Identifier: CC0-1.0
import {readFileSync as read, writeFileSync, existsSync} from 'node:fs'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads, stationPads} from '../src/metro.js'
import {stadiumPads} from '../src/crossings.js'
import {channel} from '../src/north.js'
import {roadDecks} from '../src/decks.js'
import catalogue from '#scene-list'
import held from '../models/held.json' with {type:'json'}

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
// Node sees the whole authoring catalogue, even studies on evidence
// hold. Filter before adding pads, as the viewer does at release time.
// Keep --lattice stdout a pure JSON stream for the Blender consumers.
const active=catalogue.filter(m=>!(m.native in held||m.generator in held))
const platforms=[...nativePads(active),...stationPads(raw),...stadiumPads(raw)]
const streams=[channel(north.stream),...Object.values(pacora.streams).map(v=>channel(v))]
for(const w of west.ways) w.width=avenidas.widths[w.id]??w.width
const terrain=makeTerrain(grid,bytes,[...platforms,...ties,...north.waterLevels,...pacora.waterLevels,
  ...pacora.slopes.anchors])
const grade=cutTerrain(terrain,[...route.ways,...crossings.ways,...east.ways,...west.ways,
  ...north.ways,...pacora.ways,...avenidas.ways,...streams])
// Native street scenes can sample the same projected lattice without
// persisting an additional terrain file or building a district inventory.
if(process.argv[2]==='--lattice'){
  const args=process.argv.slice(3).map(Number)
  const [west,north,east,south]=args,step=5
  if(args.length!==4||!args.every(n=>Number.isSafeInteger(n)&&n%step===0)||
    east<=west||south<=north||east-west>3000||south-north>3000)
    throw Error('Invalid 5 m terrain bounds')
  const heights=[]
  for(let z=north;z<=south;z+=step){
    guard()
    const row=[]
    for(let x=west;x<=east;x+=step)row.push(+grade(x,z).toFixed(5))
    heights.push(row)
  }
  process.stdout.write(JSON.stringify({west,north,step,heights}))
}else{
  const block=process.argv.indexOf('--blocks')
  if(block>=0&&!/^[a-z][a-z-]{1,48}$/.test(process.argv[block+1]||''))throw Error('Missing block batch')
  const group=block>=0?'blocks/'+process.argv[block+1]:process.argv.includes('--frontages')?'frontages':
    process.argv.includes('--streets')?'streets':'centro'
  const input=JSON.parse(read('.cache/'+group+'-plan.json'))
  const grades={},edges={}
  for (const [id,b] of Object.entries(input.buildings)){
    guard()
    if(b.model || input.nested[id]) continue
    let low=Infinity,high=-Infinity
    if(group==='streets')edges[id]=[]
    const rings=[...b.outline,...(b.otherOutlines??[]).flat()]
    for(const ring of rings) ring.forEach(([x,z],i)=>{
      const [u,v]=ring[(i+1)%ring.length], steps=Math.max(1,Math.ceil(Math.hypot(x-u,z-v)))
      for(let j=0;j<steps;j++){
        const y=grade(x+j*(u-x)/steps,z+j*(v-z)/steps)
        if(group==='streets')edges[id].push([x+j*(u-x)/steps,z+j*(v-z)/steps,y])
        low=Math.min(low,y)
        high=Math.max(high,y)
      }
    })
    if(!Number.isFinite(high+low))throw Error(id)
    // Keep at least 1.9 m of a nominal 3.2 m storefront on the uphill
    // edge. The downhill foundation still reaches below the lowest sample.
    const datum=block<0&&group!=='frontages'?(low+high)/2:Math.max((low+high)/2,high-1.3)
    grades[id]=[Math.round(datum*1000)/1000,Math.floor((low-.4)*100)/100]
  }
  guard()
  if(group==='streets')writeFileSync('.cache/streets-curbs.json',JSON.stringify(edges))
  writeFileSync('.cache/'+group+'-grades.json',JSON.stringify(grades))
  console.log('Fitted terrain for '+Object.keys(grades).length+' buildings')
}
