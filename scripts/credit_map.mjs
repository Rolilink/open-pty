// SPDX-License-Identifier: CC0-1.0
// Geographic data © OpenStreetMap contributors, ODbL 1.0.
import assert from 'node:assert/strict'
import {checkCapture} from './mapillary_capture.mjs'
import {execFileSync} from 'node:child_process'
import {read} from './credit_inventory.mjs'
import {streetViews,sceneViews,blockViews} from './street_views.mjs'
import {streetSurvey} from './street_survey.mjs'
import {verify,checkEntry} from './credits.mjs'
import {writeFileSync} from 'node:fs'

function publishEvent(event){
  const {changes,...fields}=event
  const path='credits/changes/'+event.key+'.json'
  // Resolve the merge from the change file, not from a guessed next PR number.
  // A local draft or a source archive can always link to the record itself.
  try{
    const [commit,title]=execFileSync('git',['log','--first-parent','--diff-filter=A','-1',
      '--format=%H%n%s','--',path],{encoding:'utf8',stdio:['ignore','pipe','ignore']}).trim().split('\n')
    if(commit && /^[a-f0-9]{40}$/.test(commit)){
      fields.commit=commit
      const pr=title.match(/\(#(\d+)\)$/)??title.match(/^Merge pull request #(\d+) from /)
      if(pr)fields.pr=Number(pr[1])
    }
  }catch{ /* exported source tree */ }
  return {...fields,path}
}

export function images(rows,thumbs,photos){
  const assigned=[]
  for(const entry of rows){
    const {url,title,creator,date,license,licenseUrl,verified,sha1,sha256,attribution}=entry
    if(url&&new URL(url).hostname==='www.mapillary.com'){
      checkCapture(entry)
      const photo={id:sha256,url,title,creator,date,license,licenseUrl,attribution,
        captureId:entry.captureId,profile:entry.profile,panorama:entry.panorama}
      if(photos.has(sha256))assert.deepEqual(photos.get(sha256),photo,'Conflicting capture credits')
      else photos.set(sha256,photo)
      assigned.push(sha256)
      continue
    }
    if(!url || new URL(url).hostname!=='commons.wikimedia.org')continue
    assert(verified===true&&url.startsWith('https://commons.wikimedia.org/')&&
      licenseUrl.startsWith('https://creativecommons.org/')&&
      /^(CC-BY(-SA)?-[234]\.[05]|CC0-1\.0)$/.test(license),'Uncleared reference')
    const digest=sha1||sha256
    assert(/^(?:[a-f0-9]{40}|[a-f0-9]{64})$/.test(digest),'Register a version digest for '+title)
    const preview=thumbs[digest]
    if(preview){
      const u=new URL(preview.thumbnail)
      assert(['https://upload.wikimedia.org','https://thumb.wikimedia.org'].includes(u.origin)
        &&!u.username&&!u.password&&!u.search&&!u.hash&&u.pathname.startsWith('/wikipedia/commons/thumb/')
        &&Number.isInteger(preview.width)&&preview.width>1&&preview.width<=640
        &&Number.isInteger(preview.height)&&preview.height>0&&/^[a-f0-9]{40}$/.test(preview.sha1)
        &&(!sha1||preview.sha1===sha1),'Check thumbnail for '+title)
    }
    // credit_pictures.py verifies both digest types against the Commons file.
    // Preserve older keys unless the same version also has a SHA-1 record.
    const id=preview&&Object.hasOwn(thumbs,preview.sha1)?preview.sha1:digest
    const previous=photos.get(id)
    if(!previous){
      photos.set(id,{id,url,title,creator,date,license,licenseUrl,attribution,...preview})
    }else if(id!==digest||previous.sha256){
      assert(previous.creator===creator&&previous.title===title&&previous.license===license&&
        previous.licenseUrl===licenseUrl&&previous.date===date,
        'Conflicting photo credits for '+title)
    }
    if(id!==digest){
      const photo=photos.get(id)
      assert(digest.length===64&&(!photo.sha256||photo.sha256===digest),'Conflicting file versions')
      photo.sha256=digest
    }
    assigned.push(id)
  }
  return [...new Set(assigned)]
}


export function corrections(state,edits,base,list){
  const seen=new Set()
  for(const note of list){
    assert.deepEqual(Object.keys(note).sort(),['agents','by','commit','feature','pr'])
    const item=state.get(note.feature)
    assert(item&&/^[a-f0-9]{40}$/.test(note.commit)&&Number.isSafeInteger(note.pr)&&note.pr>0)
    const old=note.commit.slice(0,12)
    const source=base.commits[old]
    assert(source&&source.commit===note.commit&&item.edits.includes(old),'Name a recorded version')
    const key='correction-'+old+'-'+note.feature
    assert(!seen.has(key),'Duplicate correction')
    seen.add(key)
    checkEntry({key:'credit-update',day:source.day,issue:note.pr,summary:'Historical attribution correction',
      detail:'quick',agents:note.agents,by:note.by,
      changes:{[note.feature]:{before:null,after:base.items[note.feature].digest}}})
    edits[key]={...edits[old],by:note.by,agents:note.agents,correctedIn:note.pr}
    state.set(note.feature,{...item,edits:item.edits.map(k=>k===old?key:k)})
  }
}

export function records(ledger=verify()){
  const {items,base,events}=ledger
  const state=new Map(ledger.state)
  const thumbs=read('credits/pictures.json'),photos=new Map()
  const edits=structuredClone(base.commits)
  // The maintainer identifies Astra as the likely agent for earlier work.
  // This is not a verified historical model ID or proof of weight availability.
  for(const e of Object.values(edits)){
    if(!e.agents) e.agents=[{role:'modeling',agent:'Astra',model:'Astra',openWeights:'unknown',assumed:true}]
  }
  for(const event of events){
    assert(!Object.hasOwn(edits,event.key))
    edits[event.key]=publishEvent(event)
  }
  corrections(state,edits,base,read('credits/corrections.json'))
  const views=new Map([...streetViews(),...blockViews()]),nativeViews=sceneViews()
  const places=[]
  for(const [id,m] of items){
    const item=state.get(id)
    const source=m.register?read(m.register):[]
    const entries=Array.isArray(source)?source:source.photos
    assert(Array.isArray(entries),'Missing picture register in '+id)
    const relevant=m.frontage?m.frames.map(k=>entries.find(r=>r.sha1===k)):
      m.kind==='district'?entries.filter(row=>row.appliesTo.includes(
        source.scope==='area'?'blocks/'+source.area:m.ref)):entries
    const references=images(relevant,thumbs,photos)
    const {kind,x,z,source:asset,name,ref,levels,district,register,note,landscape,counts}=m
    const row={id,kind,x,z,name,ref,levels,district,register,note,landscape,counts,
      asset,detail:item.detail||m.detail,edits:item.edits,agentSource:item.agentSource}
    if(m.frontage){
      const old=m.original.slice(0,12)
      assert.equal(edits[old]?.commit,m.original,'Document the original frontage')
      row.edits=[...item.edits,old]
      row.frontage=true
      row.photoContext='Street observations and one wider bay view. Only the podium and its entry are modeled here.'
      assert.equal(references.length,m.frames.length)
    }
    if(references.length)row.photos=references
    if(m.kind==='district'&&source.context)row.photoContext=source.context
    if(m.landscapeViews){
      assert(m.landscape&&kind==='district'&&m.landscapeViews.length===3,id)
      row.views=m.landscapeViews
    }else if(m.roadViews){
      row.streetScene=true
      row.views=m.roadViews
    }else if(kind==='scene'){
      const scene=row.id.slice('scene/'.length)
      row.camera='credit-'+scene
      if(nativeViews.has(scene))row.views=nativeViews.get(scene).cameras
    }else if(kind==='district'&&views.has(ref)){
      row.name=views.get(ref).name
      row.views=views.get(ref).cameras
    }else if(kind==='district')row.camera='block-'+Math.round(x)+'_'+Math.round(z)
    places.push(row)
  }
  return {places,edits,photos:Object.fromEntries(photos),importedAt:base.revision}
}

function line(points,tolerance){
  if(!points.length)return []
  const out=[],last=points.length-1
  let x0=Infinity,z0=Infinity
  for(let i=0;i<=last;i++){
    const x=Math.round(points[i][0]),z=Math.round(points[i][1])
    if(i!==last&&Math.abs(x-x0)+Math.abs(z-z0)<tolerance)continue
    if(x!==x0||z!==z0)out.push(x,z)
    x0=x
    z0=z
  }
  return out
}

// Use the project's own OSM geometry. No external tile service, web fonts
// or geocoder. Retain the boundary vertices on every tile for continuous land.
export function geography(){
  const tiles=[]
  for(const {x,z,file} of read('public/city/manifest.json').tiles){
    const tile=read('public/city/'+file)
    const core=x>=-3&&x<4&&z>=-4&&z<2
    const lines=tile.roads.filter(([,w])=>w>=(core?5:10)).map(([,w,,p])=>[w,...line(p,core?4:34)])
    const polygons=(shapes,dist)=>shapes.map(g=>g.map(p=>line(p,dist)).filter(p=>p.length>=6)).filter(g=>g.length)
    tiles.push([x,z,polygons(tile.land,2),polygons(tile.water,core?3:28),core?polygons(tile.green,5):[],lines])
  }
  return tiles
}

export function publishRecords(path){
  const data=records()
  const tiles=geography()
  writeFileSync(path+'/register.json',JSON.stringify(data))
  writeFileSync(path+'/coast.json',JSON.stringify(tiles))
  const study=streetSurvey(data)
  writeFileSync(path+'/survey.json',JSON.stringify(study))
  return {features:data.places.length,photos:Object.keys(data.photos).length,surveySites:study.sites.length}
}
