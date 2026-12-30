// SPDX-License-Identifier: CC0-1.0
// Match the pinned street study to the current contribution ledger.
// The study counts OSM parents. Several parents can share one scene.
import assert from 'node:assert/strict'
import {read} from './credit_inventory.mjs'

export function streetSurvey({places,edits}){
  const {pin,survey,criteria,source,attribution,license}=read('models/streets.json')
  const index=new Map(places.map(m=>[m.id,m]))
  const owners=new Map()
  for(const m of read('models/native.json')){
    const id='scene/'+m.id
    if(!index.has(id))continue // Exclude scenes on evidence hold.
    for(const ref of m.replaces){
      if(!Object.hasOwn(survey,ref))continue
      assert(!owners.has(ref),'Two published scenes claim '+ref)
      owners.set(ref,id)
    }
  }
  const rings=new Map()
  const {tiles}=read('public/city/manifest.json')
  for(const {file} of tiles){
    for(const [ref,,,outline] of read('public/city/'+file).buildings){
      if(!Object.hasOwn(survey,ref))continue
      assert(!rings.has(ref),'Duplicate outline '+ref)
      rings.set(ref,outline.map(r=>r.flat()))
    }
  }
  const sites=Object.entries(survey).map(([id,s])=>{
    const {version,levels,name,areas,center:[x,z]}=s
    const shape=rings.get(id)
    assert(/^[wr][1-9]\d*$/.test(id)&&Number.isInteger(version)&&version>0)
    assert(areas.length&&Number.isFinite(x)&&Number.isFinite(z))
    assert(shape?.length&&shape.every(r=>r.length>=6&&r.length%2===0&&r.every(Number.isFinite)),id)
    assert.equal(s.status==='unknown',levels===null,id)
    assert(levels===null||Number.isInteger(levels)&&levels>0)
    const model=index.get(owners.get(id)||'district/'+id)
    const issue=areas.includes('Balboa')?18:19
    const item={id,name,areas,version,levels,x,z,shape,issue}
    if(model){
      assert(!(owners.has(id)&&index.has('district/'+id)),id+' has two owners')
      item.owner=model.id
      item.detail=model.detail
      const edit=edits[model.edits[0]]
      item.by=edit.by
      if(edit.issue)item.issue=edit.issue
      item.modelName=model.name
      if(model.frontage)item.frontage=true
    }
    return item
  })
  return {pin,source,attribution,license,minimum:criteria.minimumLevels,sites}
}
