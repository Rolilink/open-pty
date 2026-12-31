// SPDX-License-Identifier: CC0-1.0
// Keep the view-to-feature lookup in the build. It is not loaded at startup.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {read} from './credit_inventory.mjs'

export function streetViews(rows=read('models/street_views.json')){
  const {sites}=read('models/streets.json')
  assert.deepEqual(Object.keys(rows).sort(),Object.keys(sites).sort(),'Link each street building to its cameras')
  // Append the hotel stop so the existing 144 camera positions stay stable.
  const {name,ref,tile,views}=read('models/frontages/hilton.json')
  assert(!sites[ref]&&!rows[ref],'A partial frontage cannot have a second owner')
  const entries={...rows,[ref]:{name,above:views}}
  const used=new Set(),source=readFileSync('src/main.js','utf8')
  const result=new Map()
  for(const [ref,{name,above}] of Object.entries(entries)){
    assert(typeof name==='string'&&name.trim()===name&&name.length>1&&name.length<=95)
    assert(/^[A-Z][0-9]-[a-z0-9-]+$/.test(above),ref+' invalid view')
    const street='street-centro-'+above.slice(3)
    const cameras=[above,street,street+'-detail']
    for(const id of cameras){
      assert(!used.has(id),id+' assigned twice')
      used.add(id)
      assert.equal(source.split("['"+id+"',").length,2,'Expected one camera for '+id)
    }
    result.set(ref,{name,cameras,tile:sites[ref]?.tile??tile})
  }
  return result
}

// Native scenes with the same naming convention get the three authored
// cameras on their credit card and in the offline engine. Append in registry
// order so adding a scene leaves the original street tour intact.
export function sceneViews(){
  const source=readFileSync('src/main.js','utf8'),held=read('models/held.json')
  const result=new Map()
  for(const {id,name,x,z,native,generator} of read('models/native.json')){
    if(native in held||generator in held)continue
    const street='street-centro-'+id
    const above=['C1','C2','C3','C4','E1'].map(zone=>zone+'-'+id)
      .filter(k=>source.includes("['"+k+"',"))
    if(!above.length)continue
    assert.equal(above.length,1,'Ambiguous native view for '+id)
    const cameras=[above[0],street,street+'-detail']
    // Earlier sites can have a different prefix or an entirely manual tour.
    if(!cameras.every(k=>source.includes("['"+k+"',")))continue
    for(const k of cameras)assert.equal(source.split("['"+k+"',").length,2,'Duplicate '+k)
    result.set(id,{name,cameras,tile:Math.floor(x/2000)+'_'+Math.floor(z/2000)})
  }
  return result
}

// Only add stops with matched photos. Keep all older poses in their original order.
export function blockViews(){
  const source=readFileSync('src/main.js','utf8')
  const out=new Map(),books=new Map()
  for(const [ref,{area,name,above,owner}] of Object.entries(read('models/block_views.json'))){
    assert(/^[a-z][a-z-]+$/.test(area)&&/^[A-Z][1-4]-[a-z0-9-]+$/.test(above))
    const layer=owner??'blocks/'+area
    assert(/^(centro|frontages|blocks\/[a-z][a-z-]+)$/.test(layer))
    if(!books.has(layer))books.set(layer,read('models/'+layer+'.json'))
    const site=books.get(layer).sites[ref]
    const evidence=owner ? site?.study?.id===area&&site.study.register : site?.observed?.register
    assert(evidence&&name.trim()===name&&name.length>1,ref)
    const street='street-centro-'+above.slice(3)
    const cameras=[above,street,street+'-detail']
    for(const id of cameras)assert.equal(source.split("['"+id+"',").length,2,'Expected one camera for '+id)
    out.set(ref,{name,cameras,tile:site.tile})
  }
  return out
}

export function engineViews(){
  const rows=[...streetViews().values(),...sceneViews().values(),...blockViews().values()]
  const cameras=rows.flatMap(v=>v.cameras)
  assert.equal(new Set(cameras).size,cameras.length,'Duplicate exported camera')
  return rows
}
