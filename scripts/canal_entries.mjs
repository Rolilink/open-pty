// SPDX-License-Identifier: CC0-1.0
// Internal stdin from coast_blender.py. The two corners are in projected
// metres on the generated entrance, independent of the camera direction.
import {readFileSync} from 'node:fs'
import {grade,guard} from './display_grade.mjs'

const area=process.argv[2]
if(!/^[a-z-]+$/.test(area))throw Error('Expected a block name')
const file='.cache/blocks/'+area
const {buildings}=JSON.parse(readFileSync(file+'-plan.json'))
const datums=JSON.parse(readFileSync(file+'-grades.json'))
const entries=JSON.parse(readFileSync(0,'utf8'))
const levels={}
for(const [id,[doors,sills]] of Object.entries(entries)){
  guard()
  const [datum,toe]=datums[id]
  let high=-Infinity
  for(const ring of buildings[id].outline)ring.forEach(([x,z],i)=>{
    const [u,v]=ring[(i+1)%ring.length]
    const steps=Math.max(1,Math.ceil(Math.hypot(x-u,z-v)))
    for(let j=0;j<steps;j++)
      high=Math.max(high,grade(x+j*(u-x)/steps,z+j*(v-z)/steps))
  })
  // Keep one rigid frame per building. A bank of loading bays shares its
  // median floor. The highest jamb limits any drop in headroom.
  const floors=[]
  let limit=high-1.3
  for(const [[x,z],[u,v],sill,lintel] of doors){
    const grades=[grade(x,z),grade((x+u)/2,(z+v)/2),grade(u,v)]
    floors.push(grades[1]+.04-sill)
    limit=Math.max(limit,Math.max(...grades)+Math.min(2.07,lintel-sill)-lintel)
  }
  floors.sort((a,b)=>a-b)
  const mid=(floors[Math.floor(floors.length/2)]+floors[Math.floor((floors.length-1)/2)])/2
  const level=Math.max(toe+.35,limit,mid)
  if(!Number.isFinite(level+datum))throw Error(id)
  // The uphill limit occasionally leaves a tall sill on the low side.
  // Lower shared sill vertices to follow that side. A zero local height
  // means "foundation toe" to the Blender exporter, so keep it distinct.
  const apron=[]
  for(const [i,x,z] of sills){
    const y=grade(x,z)+.04-level
    if(y < .035)apron.push([i,Math.round(y*100)/100||-.01])
  }
  levels[id]=[+level.toFixed(3),apron]
}
process.stdout.write(JSON.stringify(levels))
