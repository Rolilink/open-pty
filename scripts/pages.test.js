// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,readdirSync,existsSync} from 'node:fs'
import {resolve,relative,dirname} from 'node:path'
import './zone_docs.mjs'
const read=f=>readFileSync(f,'utf8')
const zones=JSON.parse(read('zones/areas.json'))
const launch=JSON.parse(read('site/film.json'))
const film=JSON.parse(read('site/city-film.json'))
const anchors=JSON.parse(read('inspections.json'))
const views=read('src/main.js')+read('src/area_views.js')+read('src/tour.js')
const available=new Set([...Object.keys(anchors),...Array.from(views.matchAll(/\['([\w-]+)','/g),m=>m[1])])

test('The film and featured views reference real camera IDs',()=>{
  assert.equal(launch.length,9)
  for(const s of [...launch,...film.scenes])assert(available.has(s.camera),s.camera)
  const hero=zones.flatMap(z=>z.places).find(p=>p.id===film.id)
  assert.equal(hero.preview,film.short.title)
  assert.equal(hero.camera,film.short.camera)
  assert.equal(film.scenes[0].time,'0:00')
  const times=film.scenes.map(({time})=>{
    assert.match(time,/^\d+:[0-5]\d(?:\.\d+)?$/)
    const [minutes,seconds]=time.split(':').map(Number)
    return minutes*60+seconds
  })
  assert(times.every((v,i)=>v>=0&&v<film.seconds&&(!i||v>times[i-1])))
  const chapters=film.scenes.flatMap((s,i)=>s.chapter?[[times[i],s]]:[])
  assert.deepEqual(chapters.map(([at])=>at),[0,18,38,78,96])
  assert.equal(new Set(chapters.map(([,s])=>s.chapter)).size,5)
  const plaza=chapters.findIndex(([at])=>at===film.short.start)
  assert.equal(chapters[plaza][1].camera,film.short.camera)
  assert.equal(chapters[plaza][1].chapter,film.short.title)
  assert.equal(chapters[plaza+1][0]-film.short.start,film.short.seconds)
  assert.equal(film.seconds,116)
  assert(read('README.md').includes('Watch '+film.title+' · 1:56'))
  assert(read('README.md').includes('/open-pty/#plaza-film'))
  assert(read('zones/FILM.md').includes('https://github.com/Rolilink/open-pty/pull/104'))
  assert.equal(new Set(zones.map(z=>z.slug)).size,6)
  assert.equal(new Set(zones.flatMap(z=>z.places.map(p=>p.id))).size,24)
  for(const zone of zones){
    const previews=zone.places.filter(p=>p.preview)
    if(zone.details.length)assert(previews.some(p=>p.id===zone.cover))
    else assert.equal(previews.length,0)
    for(const p of [...zone.places,...zone.details])assert(available.has(p.camera),p.camera)
    for(const d of zone.details)assert(previews.some(p=>p.id===d.id),d.id)
  }
})

test('Each zone and view links to the current city issue tree',()=>{
  const {index,corregimientos:rows}=JSON.parse(read('research/areas.json'))
  assert.equal(index,132)
  const epics=new Set(zones.map(z=>z.epic))
  assert.equal(epics.size,6)
  assert.deepEqual(epics,new Set(rows.map(row=>row.epic)))
  assert.equal(rows.length,37)
  assert.equal(new Set(rows.map(row=>row.issue)).size,37)
  assert.equal(new Set(rows.map(row=>row.osm)).size,37)
  const all=zones.flatMap(z=>z.places)
  for(const row of rows){
    assert(Number.isInteger(row.issue)&&row.issue>index)
    assert(row.packages.length)
    assert.deepEqual(all.filter(p=>p.districts.includes(row.issue)).map(p=>p.id).sort(),[...row.packages].sort())
  }
  for(const z of zones)for(const p of z.places){
    assert(rows.some(r=>p.districts.includes(r.issue)&&r.epic===z.epic))
    assert.deepEqual(p.districts,rows.filter(r=>r.packages.includes(p.id)).map(r=>r.issue))
  }
  for(const [key,n] of [['barrios',1201],['localities',193],['leads',582]])
    assert.equal(rows.reduce((sum,r)=>sum+r[key],0),n)
})

test('Every area has a distinct starting route and a target independent of current coverage',()=>{
  const plans=JSON.parse(read('zones/priorities.json'))
  const walks=new Set()
  for(const zone of zones)for(const {id} of zone.places){
    const {mode,firstCheck}=plans[zone.slug].areas[id]
    const page=read('zones/'+zone.slug+'/'+id+'/README.md')
    assert.equal(mode,/^[CH]/.test(id)?'full':/^Z|^E1$/.test(id)?'mixed':'local',id)
    assert(page.includes(firstCheck)&&page.includes('STRATEGY.md')&&page.includes('docs/estrategia.md'),id)
    walks.add(firstCheck)
  }
  assert.equal(walks.size,24)
  for(const file of ['STRATEGY.md','docs/estrategia.md']){
    const page=read(file)
    for(const term of ['Canal','Ciudad del Saber','Calidonia','San Francisco','Coco del Mar','Paitilla','Costa del Este','Santa María','Casco Antiguo','La Peatonal','Amador','issues/1575'])
      assert(page.includes(term),file+' needs '+term)
  }
})

test('All local links from the contributor pages resolve inside the checkout',()=>{
  const skill='.agents/skills/map-open-pty'
  const names=['README.md','AGENTS.md','GUIDE.md','CONTRIBUTING.md','NEIGHBORHOODS.md',
    'STRATEGY.md','docs/estrategia.md','docs/guia-rapida.md','docs/primer-aporte.md',
    'site/README.md','research/README.md',skill+'/SKILL.md',skill+'/references/workers.md',
    ...readdirSync('zones',{recursive:true}).filter(f=>f.endsWith('.md')).map(f=>'zones/'+f)]
  for(const name of names){
    const md=read(name).replace(/```[\s\S]*?```/g,'')
    for(const [,path]of md.matchAll(/\]\(([^\s)]+)\)/g)){
      if(/^(https?:|#)/.test(path))continue
      const [file,fragment]=path.split('#')
      const target=resolve(dirname(name),file)
      assert(!relative('.',target).startsWith('..')&&existsSync(target),name+' → '+file)
      if(fragment&&file.endsWith('.md')){
        const ids=read(target).split('\n').filter(line=>line.startsWith('#')).map(line=>line
          .replace(/^#+\s*/,'').toLowerCase().replace(/[^\p{L}\p{N}\s_-]/gu,'').replaceAll(' ','-'))
        assert(ids.includes(fragment),name+' → '+path)
      }
    }
  }
})

test('City film credits cover both contributors, the rendered ships, terrain and soundtrack',()=>{
  const doc=read('zones/FILM.md')
  const relief=JSON.parse(read('public/relief/grid.json'))
  for(const required of [relief.credit,relief.disclaimer,'OpenStreetMap contributors','OpenAI Sound','Gilberto Ramos','cababa','americas.md#terms','miracanal.md','creativecommons.org/licenses/by/4.0/'])
    assert(doc.includes(required),required)
  assert.equal(new Set(film.vessels.map(v=>v.file)).size,4)
  for(const v of film.vessels){
    assert.equal(v.license,'CC0-1.0')
    assert.equal(v.creator,'tevy')
    assert.equal(v.file,v.source+'/v1/lod0.glb')
    assert.match(v.sha256,/^[0-9a-f]{64}$/)
    assert(doc.includes('['+v.name+']('+v.source+')'))
  }
})

test('The front page uses only published film and image paths',()=>{
  const media=['open-pty.mp4','plaza-de-francia.mp4','film-cover.jpg','balboa-skyline.jpg','americas-bridge.jpg']
  for(const z of zones){
    if(z.details.length)media.push(z.slug+'.mp4')
    for(const p of z.places.filter(p=>p.preview))media.push(p.id+'.jpg')
  }
  const files=['README.md',...readdirSync('zones',{recursive:true}).filter(f=>f.endsWith('.md')).map(f=>'zones/'+f)]
  for(const file of files){
    const doc=read(file)
    assert(!/\.ts\.net|\/Users\/|\.cache\/|\.token\b/.test(doc),file)
    for(const [,name]of doc.matchAll(/github\.io\/open-pty\/media\/([^\s)"'<>]+)/g))assert(media.includes(name),file+' '+name)
  }
  const home=read('README.md')
  assert(home.includes('/open-pty/#film'))
  assert(home.includes('/media/balboa-skyline.jpg'))
  assert(!home.includes('film-cover.jpg'))
})

test('The featured bridge film links to the same model and original credits on both pages',()=>{
  const home=read('README.md'),atlas=read('site/atlas.html')
  const post='https://github.com/Rolilink/open-pty/pull/532#issuecomment-8272757715'
  for(const page of [home,atlas]){
    assert(page.includes('/media/americas-bridge.jpg'))
    assert(page.includes('#bridge-film'))
    assert(page.includes(post))
    assert(page.includes('/map/#Z2-arch'))
  }
  assert(available.has('Z2-arch'))
  assert.match(atlas,/data-film="https:\/\/github\.com\/user-attachments\/assets\/[a-f0-9-]{36}"/)
})
