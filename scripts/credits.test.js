// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import test from 'node:test'
import {readFileSync} from 'node:fs'
import {read} from './credit_inventory.mjs'
import {record,replay,verify,changed,checkEntry} from './credits.mjs'
import {images,records,corrections} from './credit_map.mjs'
import {creditCamera} from '../src/credit_camera.js'
const ledger=verify()
const data=records(ledger)
const row=id=>data.places.find(p=>p.id===id)

test('every released model and base tile has a current contributor record',()=>{
  assert.equal(data.places.length,ledger.items.size)
  const held=read('models/held.json')
  const live=read('models/native.json').filter(m=>!(m.native in held||m.generator in held))
  assert.deepEqual(data.places.filter(s=>s.kind==='scene').map(s=>s.id).sort(),live.map(s=>'scene/'+s.id).sort())
  assert.equal(data.places.filter(s=>s.kind==='tile').length,read('public/city/manifest.json').tiles.length)
  for(const item of data.places){
    assert(item.edits.length)
    for(const id of item.edits)assert(data.edits[id]?.by,id)
    assert(['quick','detailed'].includes(item.detail))
    for(const id of item.photos||[])assert(data.photos[id]?.creator)
    if(item.district==='santaanacentral'){
      const id=item.id.slice('district/'.length)
      const quick=['r18298959','w1049492516'].includes(id)
      assert.equal(item.detail,quick?'quick':'detailed',id)
      assert.ok(item.photos.length)
      assert.match(item.photoContext,/district context/)
      const photos=item.photos.map(k=>data.photos[k]).filter(p=>p.captureId)
      const expected=read('evidence/streets/santaanacentral.json').photos
        .filter(p=>p.captureId&&p.appliesTo.includes(id)).map(p=>p.captureId)
      assert.deepEqual(photos.map(p=>p.captureId).sort(),expected.sort(),id)
      if(quick)assert.equal(photos.length,0,id)
      else assert(photos.length>=2,id)
    }
    if(item.id==='district/w385160877')assert.equal(item.photoContext,undefined)
    if(item.camera){
      const cam=creditCamera(item.camera,live,(x,y)=>[(x+79.52)*109967,(8.97-y)*110601],()=>2)
      assert(cam,item.id)
      assert(Math.hypot(cam[2]-item.x,cam[3]-item.z)<1,item.id)
      assert(cam.slice(2).every(Number.isFinite))
    }
  }
  assert.equal(creditCamera('block-99999_99999',live),null)
  assert.equal(creditCamera('credit-an-unreleased-site',live),null)
})

test('the earlier bridge link selects the replacement at the same three tour stops',()=>{
  const sites=read('models/native.json')
  const project=(lon,lat)=>[(lon+79.52)*109967,(8.97-lat)*110601]
  const camera=id=>creditCamera(id,sites,project,()=>0)
  assert.equal(row('scene/americasarco'),undefined)
  const bridge=row('scene/americas')
  assert.deepEqual(bridge.views,['Z2-americasarco','street-puentes-americasarco','street-puentes-americasarco-detail'])
  assert.equal(data.edits[bridge.edits[0]].by,'cpu-16')
  assert.deepEqual(camera('credit-americasarco'),camera('credit-americas'))
})

test('district links work across city tiles without admitting arbitrary coordinates',()=>{
  const sites=read('models/blocks/saber.json').sites
  const place=data.places.find(p=>p.camera&&p.x< -6000&&p.id.startsWith('district/')&&sites[p.ref])
  assert(place)
  assert(creditCamera(place.camera,[],null,()=>0))
  for(const invalid of ['block--18000_42001','block-51000_4000','block--6860_-3340?extra','block-118.5_7'])
    assert.equal(creditCamera(invalid,[],null,()=>0),null)
  const sample=data.places.find(p=>p.id==='district/r3913515')
  assert.equal(sample.detail,'quick')
  assert(sample.photoContext)
  assert(sample.photos.every(id=>data.photos[id].captureId))
})

test('the remote Centenario banks use named inspection views outside the Centro block range',()=>{
  const item=row('district/w603141917')
  assert.equal(item.detail,'quick')
  assert(item.landscape&&!item.camera)
  assert.equal(new Set(item.photos).size,6)
  assert.deepEqual(item.views,['Z4-centenariobosque','street-puentes-centenariooeste','street-puentes-centenariocauce'])
  const source=readFileSync('src/main.js','utf8')
  for(const view of item.views)assert(source.includes("['"+view+"',"),view)
})

test('unregistered changes are caught even for two buildings sharing a tile',()=>{
  for(const key of ['scene/yoo','district/r17586597','tile/-1_-1']){
    const items=new Map(ledger.items)
    items.set(key,{...items.get(key),digest:'a'.repeat(64)})
    assert.throws(()=>verify(items,ledger),/Missing contribution record/)
  }
})

test('authored native stops follow the existing street tour in both engines',async()=>{
  const {streetViews,sceneViews,blockViews,engineViews}=await import('./street_views.mjs')
  const native=sceneViews(),list=engineViews()
  assert.deepEqual([...native.keys()].slice(0,4),['bayfront','grandbay','bahiabalboa','decapolis'])
  const first=[...streetViews().values()]
  assert.deepEqual(list.slice(0,first.length),first)
  const blocks=blockViews()
  const roads=[...new Set(Object.values(read('src/curb-tiles.json')).flat())].sort()
    .map(code=>read('models/curbs/'+code+'.json')).filter(r=>r.districtPass)
    .map(({ref,name,roadViews,x,z})=>{
      const item=row('district/'+ref)
      assert(item.streetScene&&item.photos.length>=3)
      assert.deepEqual(item.views,roadViews)
      assert.equal(item.name,name)
      return {name,cameras:roadViews,tile:Math.floor(x/2000)+'_'+Math.floor(z/2000)}
    })
  assert.deepEqual(list.slice(first.length),[...native.values(),...blocks.values(),...roads])
  for(const [ref,stop] of blocks){
    const item=row('district/'+ref)
    assert.deepEqual(item.views,stop.cameras)
    assert.equal(stop.cameras[2],stop.cameras[1]+'-detail')
    assert.equal(item.name,stop.name)
    assert(item.photos?.length>0)
  }
  for(const [id,stop] of native){
    assert.deepEqual(row('scene/'+id).views,stop.cameras)
    assert.equal(stop.cameras[2],stop.cameras[1]+'-detail')
    assert.equal(stop.cameras.length,3)
  }
})

const fixture={key:'test-change',day:'2026-12-30',issue:18,summary:'Test case',by:'Test mapper',detail:'detailed',
  agents:[{agent:'Test client',model:'Example',openWeights:'yes',role:'modeling',scope:'Steps'}]}
const id='scene/example',delta={[id]:{before:null,after:'a'.repeat(64)}}
test('entries require the model, role and weight status, and support a human-only edit',()=>{
  const e=record(fixture,delta)
  assert.equal(e.agents[0].openWeights,'yes')
  assert.throws(()=>checkEntry({...e,agents:[{...e.agents[0],openWeights:'presumed'}]}))
  assert.throws(()=>checkEntry({...e,agents:[{...e.agents[0],model:''}]}))
  assert.throws(()=>record({...fixture,only:['scene/not-this']},delta))
  assert.throws(()=>record(fixture,{}))
  assert.throws(()=>checkEntry({...e,by:'name@example.com'}))
  assert.throws(()=>checkEntry({...e,detail:'probably'}))
  checkEntry({...e,agents:[]})
})
test('replaying parallel groups keeps ancestry and refuses forks or missing edits',()=>{
  const base={items:{},commits:{}}
  const a=record(fixture,delta)
  const b=record({...fixture,key:'follow-up'},{[id]:{before:'a'.repeat(64),after:'b'.repeat(64)}})
  const state=replay({base,events:[b,a]})
  assert.deepEqual(state.get(id).edits,['follow-up','test-change'])
  assert.equal(changed(new Map(),state)[id].after,null)
  assert.throws(()=>replay({base,events:[b]}),/missing parent/)
  assert.throws(()=>replay({base,events:[a,a]}),/competing edits/)
})
test('historical assumptions are distinct from per-version statements',()=>{
  const old=data.edits['49946dd53d9b']
  assert(old.agents[0].assumed)
  assert.equal(old.agents[0].openWeights,'unknown')
  assert.equal(data.edits['4d77ce1ba6c8'].agents.find(a=>a.role==='review').model,'GPT-6.3 Astra')
  const edits=structuredClone(data.edits),state=new Map(ledger.state)
  const correction={feature:'scene/princesa',commit:old.commit,pr:18,by:'Example',agents:[]}
  corrections(state,edits,ledger.base,[correction])
  assert.equal(edits[state.get(correction.feature).edits.at(-1)].by,'Example')
  assert.notEqual(edits['49946dd53d9b'].by,'Example')
  assert.throws(()=>corrections(state,edits,ledger.base,[{...correction,feature:'scene/not-a-site'}]))
})
test('one Commons frame can inform two buildings with different source digest formats',()=>{
  const shared='1a0c4f39ba42c853d6bc05e830ff8d1698520dd3'
  const legacy=read(row('scene/mundial').register).find(r=>r.sha256?.startsWith('28417706fe80'))
  const current=read(row('scene/vista42').register).find(r=>r.sha1===shared)
  const thumbnails=read('credits/pictures.json')
  assert.equal(thumbnails[legacy.sha256].sha1,shared)
  for(const pair of [[legacy,current],[current,legacy]]){
    const photos=new Map()
    for(const item of pair)assert.deepEqual(images([item],thumbnails,photos),[shared])
    assert.equal(photos.size,1)
    assert.equal(photos.get(shared).creator,current.creator)
    assert.equal(photos.get(shared).sha256,legacy.sha256)
    assert.deepEqual(images(pair,thumbnails,photos),[shared])
    assert.throws(()=>images([{...current,creator:'Different author'}],thumbnails,photos),/Conflicting/)
  }
  const links=images([legacy,current],{},new Map())
  assert.deepEqual(links,[legacy.sha256,shared])
  assert(row('scene/mundial').photos.includes(shared))
  assert(row('scene/vista42').photos.includes(shared))
  const verified=Object.values(data.photos).map(p=>p.sha1).filter(Boolean)
  assert.equal(new Set(verified).size,verified.length)
})

test('no arbitrary thumbnail hosts, credentials or missing creators',()=>{
  assert(Object.keys(data.photos).length>=100)
  for(const p of Object.values(data.photos)){
    assert(p.creator&&p.title&&p.license)
    if(p.captureId){
      assert.equal(p.url,'https://www.mapillary.com/app/?pKey='+p.captureId)
      assert.equal(p.profile,'https://www.mapillary.com/app/user/'+p.creator)
      assert(!p.thumbnail)
    }else assert(p.url.startsWith('https://commons.wikimedia.org/'))
    if(p.thumbnail)assert(!new URL(p.thumbnail).search)
  }
  const photo=read(row('scene/princesa').register).find(s=>s.url.includes('commons.wikimedia.org'))
  const key=photo.sha1||photo.sha256
  assert.throws(()=>images([photo],{[key]:{thumbnail:'https://example.com/tracking.jpg'}},new Map()))
  assert.throws(()=>images([{...photo,verified:false}],{},new Map()))
  const script=readFileSync('site/credits.js','utf8')
  assert(!script.includes('innerHTML'))
  assert(!JSON.stringify(data).match(/MLY\||\/Users\/|\.ts\.net\//))
})

test('street records link the three matching cameras and keep their ledger identity',async()=>{
  const {streetViews}=await import('./street_views.mjs')
  const sites=streetViews()
  const ids=read('models/street_views.json')
  for(const [ref,site] of sites){
    const m=row('district/'+ref)
    assert.equal(m.name,site.name)
    assert.deepEqual(m.views,site.cameras)
    assert.equal(m.views.length,3)
    assert.equal(m.views[2],m.views[1]+'-detail')
    assert.ok(m.photos?.length>0,ref)
  }
  const [first,second]=Object.keys(ids)
  const missing=structuredClone(ids)
  delete missing[first]
  assert.throws(()=>streetViews(missing),/Link each street building/)
  ids[first].above=ids[second].above
  assert.throws(()=>streetViews(ids),/assigned twice/)
  ids[first].above='https://invalid.example'
  assert.throws(()=>streetViews(ids),/invalid view/)
})

test('the hotel has one partial frontage with its original credit, cameras and five photographs',async()=>{
  const {streetSurvey}=await import('./street_survey.mjs')
  const site=streetSurvey(data).sites.find(r=>r.id==='w1221217345')
  assert.equal(site.levels,null)
  assert.equal(site.frontage,true)
  assert.equal(site.owner,'district/w1221217345')
  const m=row(site.owner),old=data.edits[m.edits.at(-1)]
  assert.equal(old.pr,62)
  assert.equal(old.commit,read('models/frontages/hilton.json').original)
  assert.equal(m.photos.length,5)
  assert.equal(m.photos.filter(k=>data.photos[k].title.includes('Mapillary')).length,4)
  assert.deepEqual(m.views,['C1-hilton','street-centro-hilton','street-centro-hilton-detail'])
  assert.equal(m.asset,'models/frontages/hilton.blend')
  assert.equal(m.detail,'quick')
  assert.equal(m.frontage,true)
  assert.equal(data.places.filter(r=>r.ref===site.id).length,1)
  assert(!data.places.some(r=>r.kind==='scene'&&r.ref?.includes(site.id)))
})
