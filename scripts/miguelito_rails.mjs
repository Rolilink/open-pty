// SPDX-License-Identifier: MIT
// Rail heights and generic piers of the Metro viaduct inside a window, as the
// viewer draws them. scripts/miguelito_plan.py stores them in a scene plan so
// that a station deck meets the same estimated track level.
import {readFileSync} from 'node:fs'
import {grade} from './display_grade.mjs'
import {prepareMetro,roadClearance,pierFeet} from '../src/metro.js'

const [w,n,e,s]=process.argv.slice(2).map(Number)
const read=f=>JSON.parse(readFileSync('public/'+f))
const corridors=read('corridors.json')
prepareMetro(corridors,grade)
const r=v=>Math.round(v*100)/100
const inside=({x,z})=>x>=w-30&&x<=e+30&&z>=n-30&&z<=s+30
const tracks=[],piers=[]
for(const [key,rows] of Object.entries(corridors))for(const [kind,ref,width,,samples] of rows){
  if(!kind.startsWith('metro'))continue
  const kept=samples.filter(inside)
  if(kept.length<2)continue
  tracks.push({line:kind,ref,width,points:kept.map(p=>[r(p.x),r(p.z),r(p.y)])})
  const clear=roadClearance(read('city/'+key+'.json').roads)
  for(const p of samples.piers)if(inside(p)){
    const feet=pierFeet(p,clear)
    if(feet.length)piers.push({x:r(p.x),z:r(p.z),u:+p.u.toFixed(4),v:+p.v.toFixed(4),top:r(p.top),half:r(p.half),feet})
  }
}
process.stdout.write(JSON.stringify({tracks,piers}))
