// Offline structural gate. Separately inspect the original and applicable terms.
import {createHash} from 'node:crypto'
import {globSync,readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {checkCapture} from './mapillary_capture.mjs'

const json=file=>JSON.parse(readFileSync(file,'utf8'))
const held=new Set('diciembre/station casco/donbosco skyline/t1 skyline/megapolis casco/dorado skyline/andes casco/lucre casco/transistmica skyline/chagres skyline/pacora casco/senora casco/azucar'.split(' ').map(s=>'models/'+s))
const frozen=json('models/held.json')
const digest=f=>createHash('sha256').update(readFileSync(f)).digest('hex')
for(const [file,hash] of Object.entries(frozen)) {
  assert.equal(digest(file),hash,file+' changed. Replace or independently clear its sources before removing its hold.')
}
for(const file of globSync('models/**/*.js')){
  assert(file.endsWith('.test.js')||file in frozen,file+' requires native authoring and source review')
}
const registry=json('models/native.json')
const roots=new Set(registry.map(r=>r.native.replace(/\.blend$/,'')))
for(const file of globSync('models/**/*.{blend,glb,sources.json}'))roots.add(file.replace(/\.(blend|glb|sources\.json)$/,''))
let checked=0
function terms(id) {
  if(id==='ODbL-1.0')return 'https://opendatacommons.org/licenses/odbl/1-0/'
  if(id==='CC0-1.0')return 'https://creativecommons.org/publicdomain/zero/1.0/'
  const m=/^CC-(BY(?:-SA)?)-(2\.0|2\.5|3\.0|4\.0)$/.exec(id)
  assert(m,'Unreviewed licence')
  return 'https://creativecommons.org/licenses/'+m[1].toLowerCase()+'/'+m[2]+'/'
}
function validate(r) {
  for(const k of ['title','creator','url','date','license','licenseUrl','attribution','modifications','shareAlike']){
    assert(typeof r[k]==='string'&&r[k].trim()&&!/^(unknown|pending|todo|tbd|n\/a)$/i.test(r[k].trim()),k)
  }
  assert.equal(r.verified,true)
  assert.equal(new Date(r.date).toISOString().slice(0,10),r.date)
  assert.equal(r.licenseUrl.replace(/\/?$/,'/'),terms(r.license))
  const u=new URL(r.url)
  assert(u.protocol==='https:'&&!u.username&&!u.password&&!u.port)
  assert([...u.searchParams.keys()].every(k=>['title','oldid','pKey'].includes(k)))
  if(r.license==='ODbL-1.0'){
    assert(/^https:\/\/(www\.)?openstreetmap\.org\/(way|node|relation)\/\d+(\/history\/\d+)?$/.test(r.url)||
      r.url==='https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf')
    assert(/OpenStreetMap/i.test(r.attribution))
    return
  }
  if(u.hostname==='www.mapillary.com'){
    checkCapture(r)
  }else if(u.hostname==='commons.wikimedia.org'){
    assert(u.pathname.startsWith('/wiki/File:')||
      (u.pathname==='/w/index.php'&&/^\d+$/.test(u.searchParams.get('oldid'))&&u.searchParams.get('title')?.startsWith('File:')))
    assert(r.fileVersion||/^[a-f0-9]{40}$/i.test(r.sha1)||/^[a-f0-9]{64}$/i.test(r.sha256),'Exact file version required')
  }else if(/^[a-z]+\.wikipedia\.org$/.test(u.hostname)){
    assert(u.pathname==='/w/index.php'&&/^\d+$/.test(u.searchParams.get('oldid'))&&u.searchParams.get('title'))
    assert.equal(r.license,'CC-BY-SA-4.0')
  }else{
    assert.fail('Source family requires individual terms review and a new rule')
  }
}
for(const root of roots){
  if(held.has(root)){
    assert(frozen[root+'.blend']&&frozen[root+'.glb'])
    continue
  }
  for(const ext of ['.blend','.py','.glb'])assert(readFileSync(root+ext).length,root+ext)
  const file=root+'.sources.json'
  const records=json(file)
  assert(Array.isArray(records)&&records.length,file)
  for(const [i,r] of records.entries()){
    try{validate(r)}catch(e){throw Error(file+' entry '+(i+1)+' failed source check',{cause:e})}
    checked++
  }
  const urls=new Set(records.map(r=>r.url))
  assert.equal(urls.size,records.length,file+' duplicate')
  for(const site of registry.filter(r=>r.native===root+'.blend')){
    assert(site.export===root+'.glb'&&site.generator===root+'.py')
    for(const url of site.sources)assert(urls.has(url),site.id+' unregistered reference')
    const osm=new Set([...urls].map(url=>url.replace(/\/history\/\d+$/,'')))
    for(const ref of site.replaces)assert(osm.has('https://www.openstreetmap.org/'+({w:'way',r:'relation'})[ref[0]]+'/'+ref.slice(1)),site.id+' missing footprint evidence')
  }
}

// Only complete, registered sites that pass the checks above enter the
// browser and engine bundles. The historical catalogue stays in Git.
export const releaseSites=registry.filter(site=>!held.has(site.native.replace(/\.blend$/,'')))
const ids=new Set()
for(const site of releaseSites) {
  assert(/^[a-z][a-z0-9-]*$/.test(site.id)&&!ids.has(site.id),site.id)
  ids.add(site.id)
  assert(/^models\/[a-z0-9_-]+\/[a-z0-9_-]+\.blend$/.test(site.native),site.native)
  for(const path of [site.native,site.generator,site.export])assert(!Object.hasOwn(frozen,path),path+' on hold')
}
// Block photos have the same terms and file checks as landmark photos.
// Require precise scope so neighboring shops do not inherit each other's references.
const blocks=json('models/street_blocks.json')
for(const [key,block] of Object.entries(blocks)){
  assert(/^[a-z][a-z0-9-]+$/.test(key))
  assert.equal(block.evidence,'evidence/streets/'+key+'.json')
  const log=json(block.evidence)
  assert.equal(log.block,key)
  assert.deepEqual(log.sites,block.sites)
  assert(Array.isArray(log.photos))
  if('context' in log){
    assert.equal(typeof log.context,'string')
    assert(log.context.trim()&&log.context.length<=260&&log.photos.length,'Describe the area references')
  }
  const versions=new Set()
  for(const photo of log.photos){
    validate(photo)
    const host=new URL(photo.url).hostname
    assert(host==='commons.wikimedia.org'||host==='www.mapillary.com','Block photo source')
    if(host==='www.mapillary.com')assert(photo.captureId,'Missing direct capture ID')
    assert(/^[a-f0-9]{64}$/.test(photo.sha256)&&!versions.has(photo.sha256))
    versions.add(photo.sha256)
    assert(Array.isArray(photo.appliesTo)&&photo.appliesTo.length)
    assert(photo.appliesTo.every(ref=>block.sites.includes(ref)))
    checked++
  }
}
assert(releaseSites.length>0,'Empty approved register')
console.log(checked,'source records structurally checked.',held.size,'earlier native sites on evidence hold.')
