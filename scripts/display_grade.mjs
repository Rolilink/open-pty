// Reproduce the active viewer terrain including the cuts and platform pads.
// SPDX-License-Identifier: CC0-1.0
import {readFileSync as read, existsSync} from 'node:fs'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {districtTerrain} from '../src/district_relief.js'
import {nativePads, stationPads} from '../src/metro.js'
import {stadiumPads} from '../src/crossings.js'
import {channel} from '../src/north.js'
import {roadDecks} from '../src/decks.js'
import catalogue from '#scene-list'
import held from '../models/held.json' with {type:'json'}

export function guard(){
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
const fine=read('public/relief/districts.bin')
const pads=[...platforms,...ties,...north.waterLevels,...pacora.waterLevels,...pacora.slopes.anchors]
const wayList=[...route.ways,...crossings.ways,...east.ways,...west.ways,
  ...north.ways,...pacora.ways,...avenidas.ways,...streams]
export const terrain=districtTerrain(grid,bytes,pads,fine.buffer.slice(fine.byteOffset,fine.byteOffset+fine.byteLength))
export const grade=cutTerrain(terrain,wayList)
export const previousGround=()=>cutTerrain(makeTerrain(grid,bytes,pads),wayList)
