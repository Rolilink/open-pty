// SPDX-License-Identifier: CC0-1.0
// Shared by the streaming viewer and Godot's context exporter. Keep this
// small. The audit ledger and Blender meshes stay outside the startup JS.
import {Color} from 'three'
import streetKeys from './street-tiles.json' with {type:'json'}
import blockKeys from './block-tiles.json' with {type:'json'}
const streets=new Set(streetKeys)
const blocks=new Map()
for(const [batch,keys] of Object.entries(blockKeys))for(const key of keys){
  if(!blocks.has(key))blocks.set(key,[])
  blocks.get(key).push('blocks/'+batch+'/'+key+'.json')
}

const tiles = new Set([
  '-1_-1','-1_-2','-1_-3','-1_-4','-1_0','-2_-1','-2_-2','-2_-3','-2_0',
  '0_-1','0_-2','0_-3','0_-4','1_-1','1_-2','1_-3','1_-4','2_-3'
])

export function centroTile(key,read){
  return tiles.has(key) ? read('centro/'+key+'.json') : null
}

// Read only the extra blocks present in this tile. The same function serves
// the interactive viewer and the geometry captured for the Godot exporter.
export function districtTile(key,read){
  const old=centroTile(key,read)
  const layers=blocks.get(key)??[]
  const supplemental=key==='1_-2'
  if(!layers.length&&!streets.has(key)&&!supplemental)return old
  const tasks=[old]
  if(supplemental)tasks.push(read('frontages/'+key+'.json'))
  if(streets.has(key))tasks.push(read('streets/'+key+'.json'))
  for(const name of layers)tasks.push(read(name))
  return Promise.all(tasks).then(sets=>{
    const result={}
    for(const extra of sets)for(const [id,mesh] of Object.entries(extra??{})){
      if(Object.hasOwn(result,id))throw Error('Two district meshes for '+id)
      result[id]=mesh
    }
    return result
  })
}

// Baked geometry is in centimetres, relative to a building centre and its
// fitted terrain datum. Keep the street cards tied to the actual part hit.
export function addCentro(batch,ref,site){
  const {center:[x,z],ground,vertices,faces,groups,palette,levels,name}=site
  const colors=palette.map(n=>new Color(n).toArray())
  const points=vertices.map(([a,b,h])=>[x+a/100,ground+h/100,z+b/100])
  const children=[]
  let cursor=0, peak=0
  for(const [id,h,source,minimum,storeys,until] of groups){
    for(;cursor<until;cursor++){
      const [slot,a,b,c,d]=faces[cursor]
      const start=batch.position.length/3
      batch.rgb=colors[slot]
      if(d===undefined)batch.triangle(points[a],points[b],points[c])
      else batch.quad(points[a],points[b],points[c],points[d])
      // Keep sunshades, fins and service enclosures free of glass stripes.
      if(slot!==0)batch.plain.push([start,d===undefined?3:6])
      else if(storeys)batch.courses.push([start,ground,ground+h,0,storeys])
    }
    peak=Math.max(peak,h)
    children.push({end:batch.position.length/9,ref:id,parent:ref,h,source,minimum,
      levels:storeys,centro:true,name,siteLevels:levels,reference:site.reference})
  }
  while(batch.bases.length<batch.position.length/3)batch.bases.push(ground)
  batch.records.push({end:batch.position.length/9,ref,h:peak,levels,centro:true,name,children,reference:site.reference})
}
