// SPDX-License-Identifier: CC0-1.0
// Keep the view-to-feature lookup in the build. It is not loaded at startup.
import assert from 'node:assert/strict'
import {readdirSync,readFileSync} from 'node:fs'
import {read} from './credit_inventory.mjs'

// Cameras of the area scenes sit in their own generated file.
const cameraSource=()=>readFileSync('src/main.js','utf8')+readFileSync('src/area_views.js','utf8')

export function streetViews(rows=read('models/street_views.json')){
  const {sites}=read('models/streets.json')
  assert.deepEqual(Object.keys(rows).sort(),Object.keys(sites).sort(),'Link each street building to its cameras')
  // Append the hotel stop so the existing 144 camera positions stay stable.
  const {name,ref,tile,views}=read('models/frontages/hilton.json')
  assert(!sites[ref]&&!rows[ref],'A partial frontage cannot have a second owner')
  const entries={...rows,[ref]:{name,above:views}}
  const used=new Set(),source=cameraSource()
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
  const source=cameraSource(),held=read('models/held.json')
  const result=new Map()
  // The visitor centre predates the numbered engine tour. Its first
  // authored stops belong beside the chambers. Keep every earlier
  // inspection index in place without reordering the model registry.
  const sites=read('models/native.json')
  const ordered=sites.filter(m=>m.id!=='mirador')
  const visitor=sites.find(m=>m.id==='mirador')
  if(visitor?.inspection){
    const after=ordered.findIndex(m=>m.id==='miracanal')
    assert(after>=0,'Group visitor stops with the Miraflores chambers')
    ordered.splice(after+1,0,visitor)
  }
  for(const {id,name,x,z,native,generator,inspection} of ordered){
    if(native in held||generator in held)continue
    if(inspection){
      assert(Array.isArray(inspection)&&inspection.length===2,id+' needs an overview and a street view')
      assert(/^[A-Z][1-4]-[a-z0-9-]+$/.test(inspection[0])&&inspection[0].endsWith('-'+id))
      assert(/^street-[a-z0-9-]+$/.test(inspection[1]))
    }
    // The new Américas structure inherits the three existing engine stops.
    // Keep their IDs and position in the tour for saved routes.
    const stops=id==='americas'?['Z2-americasarco','street-puentes-americasarco']:inspection
    const street=stops?.[1]??'street-centro-'+id
    const above=stops?[stops[0]]:['C1','C2','C3','C4','E1'].map(zone=>zone+'-'+id)
      .filter(k=>source.includes("['"+k+"',"))
    if(!above.length)continue
    assert.equal(above.length,1,'Ambiguous native view for '+id)
    const cameras=[above[0],street,street+'-detail']
    // Earlier sites can have a different prefix or an entirely manual tour.
    if(!stops&&!cameras.every(k=>source.includes("['"+k+"',")))continue
    for(const k of cameras)assert.equal(source.split("['"+k+"',").length,2,'Expected one camera for '+k)
    result.set(id,{name,cameras,tile:Math.floor(x/2000)+'_'+Math.floor(z/2000)})
  }
  return result
}

// Only add stops with matched photos. Keep all older poses in their original order.
export function blockViews(){
  const source=cameraSource()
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

function roadGroups(){
  const dir='models/curbs'
  return readdirSync(dir,{withFileTypes:true})
    .filter(file=>file.isFile()&&file.name.endsWith('.json'))
    .map(file=>file.name).sort().map(file=>read(dir+'/'+file))
}

export function engineViews(groups=roadGroups()){
  const rows=[...streetViews().values(),...sceneViews().values(),...blockViews().values()]
  const source=cameraSource()
  for(const {districtPass,zone,ref,name=ref,roadViews,x,z} of groups){
    if(districtPass!==true||!/^[SN][1-4]$/.test(zone))continue
    assert(Number.isFinite(x)&&Number.isFinite(z),ref+' needs a road stop position')
    assert(Array.isArray(roadViews)&&roadViews.length===3,ref+' needs three road cameras')
    const [above,street,detail]=roadViews
    assert(typeof above==='string'&&above.startsWith(zone+'-')&&
      typeof street==='string'&&street.startsWith('street-')&&detail===street+'-detail',ref+' invalid road cameras')
    for(const id of roadViews)assert.equal(source.split("['"+id+"',").length,2,'Expected one camera for '+id)
    const tile=Math.floor(x/2000)+'_'+Math.floor(z/2000)
    rows.push({name,cameras:roadViews,tile})
  }
  const cameras=rows.flatMap(v=>v.cameras)
  assert.equal(new Set(cameras).size,cameras.length,'Duplicate exported camera')
  return rows
}

// A street walk can cross several 2 km tiles. Export every camera against
// its own target tile while keeping the original order of the tour.
export function engineCameras(groups=roadGroups()){
  const tiles=new Map()
  for(const {districtPass,roadViews,cameraTiles,tiles:available}of groups){
    if(!districtPass||!cameraTiles)continue
    assert(Array.isArray(cameraTiles)&&cameraTiles.length===roadViews.length)
    for(const [i,key]of cameraTiles.entries()){
      assert(available.includes(key),'Unmapped street tile '+key)
      tiles.set(roadViews[i],key)
    }
  }
  return engineViews(groups).flatMap(({name,cameras,tile})=>
    cameras.map(camera=>({name,camera,tile:tiles.get(camera)??tile})))
}
