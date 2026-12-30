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
