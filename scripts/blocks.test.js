// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync,readdirSync} from 'node:fs'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {districtTile} from '../src/centro.js'
import {checkCapture} from './mapillary_capture.mjs'
import {read} from './credit_inventory.mjs'

const batches=read('src/block-tiles.json')
const city=read('public/city/manifest.json')
// Only live swaps own an outline in the viewer. Evidence holds must stay
// quarantined, including when a new district study covers the same land.
const holds=read('models/held.json')
const live=read('models/native.json').filter(m=>!(m.native in holds||m.generator in holds))
const existing=new Set([...coveredOutlines,...live.flatMap(m=>[...m.replaces,...m.coveredParts??[]]),
  read('models/frontages/hilton.json').ref,...['centro','streets'].flatMap(k=>Object.keys(read('models/'+k+'.json').sites))])

test('every quick block layer belongs to one mapped area and one streaming tile',()=>{
  assert.deepEqual(Object.keys(batches),readdirSync('models/blocks').filter(k=>k.endsWith('.json')).map(k=>k.slice(0,-5)).sort())
  const seen=new Set(existing)
  for(const [area,keys] of Object.entries(batches)){
    const book=read('models/blocks/'+area+'.json')
    assert.equal(book.pin,city.sha256)
    assert.equal(book.license,'ODbL-1.0')
    assert.equal(book.area,area)
    assert.deepEqual(keys,Object.keys(book.tiles).sort())
    assert.deepEqual(keys.map(k=>k+'.json'),readdirSync('public/blocks/'+area).sort())
    assert.equal(Object.values(book.tiles).reduce((n,t)=>n+t.buildings,0),Object.keys(book.sites).length)
    const evidence=read('evidence/blocks/'+area+'.json')
    const counts={}
    for(const [id,s] of Object.entries(book.sites)){
      assert(!seen.has(id),id)
      seen.add(id)
      assert(!s.model&&s.version>0&&keys.includes(s.tile),id)
      assert(['tagged','height','context','observed','low','heightLow'].includes(s.category))
      assert.equal(s.category==='tagged',s.levels>=3,id)
      if(s.category==='height')assert(s.peak>=9&&s.basis==='height')
      if(s.category==='heightLow')assert(s.basis==='height'&&s.peak<9)
      if(s.category==='low')assert([1,2].includes(s.levels))
      if(s.category==='context')assert(s.levels===null&&s.basis==='type')
      if(s.category==='observed')assert.equal(s.basis,'visual estimate')
      const row=counts[s.district]??={}
      row[s.category]=(row[s.category]??0)+1
      assert.equal(!!s.observed,!!evidence.sites[id])
      if(s.observed){
        assert.equal(s.observed.register,'evidence/blocks/'+area+'.json')
        assert(evidence.photos.some(p=>p.appliesTo.includes(id)),id)
        assert(s.observed.reason.length>25)
      }
    }
    for(const [district,actual] of Object.entries(counts))
      for(const field of ['tagged','context','height','observed','low','heightLow'])
        assert.equal(actual[field],book.counts[district][field],district+' '+field)
    for(const ref of Object.keys(evidence.sites))assert(book.sites[ref]?.observed,ref)
    if(book.areaRegister){
      assert.equal(book.areaRegister,'evidence/blocks/'+area+'.json')
      assert.equal(evidence.scope,'area')
      assert.equal(evidence.area,area)
      assert.deepEqual(evidence.sites,{})
      assert.ok(evidence.context.length>100)
      assert.ok(evidence.photos.length>=2)
      assert.equal(new Set(evidence.photos.map(p=>p.captureId)).size,evidence.photos.length)
    }
    for(const p of evidence.photos){
      if(book.areaRegister){
        assert.ok(p.verified && p.captureId)
        assert.deepEqual(p.appliesTo,['blocks/'+area])
      }else assert(p.verified&&p.appliesTo.length&&p.appliesTo.every(ref=>evidence.sites[ref]))
      if(p.captureId)checkCapture(p)
      else{
        assert(p.url.startsWith('https://commons.wikimedia.org/')&&p.url.includes('&oldid='))
        assert.match(p.sha1,/^[a-f0-9]{40}$/)
        assert.equal(read('credits/pictures.json')[p.sha1]?.sha1,p.sha1)
      }
    }
  }
})

for(const [area,keys] of Object.entries(batches)){
  const {tiles,sites}=read('models/blocks/'+area+'.json')
  for(const key of keys)test(area+' · Blender geometry, terrain, elevation and picking in '+key,async()=>{
    const layer='blocks/'+area+'/'+key+'.json'
    const buf=readFileSync('public/'+layer)
    assert.equal(createHash('sha256').update(buf).digest('hex'),tiles[key].sha256)
    const mesh=JSON.parse(buf)
    const paths=[]
    const combined=await districtTile(key,file=>{
      paths.push(file)
      return read('public/'+file)
    })
    assert(paths.includes(layer)&&new Set(paths).size===paths.length)
    const buildings=read('public/city/'+key+'.json').buildings.filter(([ref])=>mesh[ref])
    const unique=new Set(buildings.map(b=>b[0]))
    const paris=unique.has('r17664860')
    assert.equal(buildings.length,tiles[key].buildings+(paris?1:0))
    assert.equal(unique.size,tiles[key].buildings)
    if(paris){
      const parts=buildings.filter(([id])=>id==='r17664860')
      assert.equal(parts.length,2)
      const {vertices,center:[x,z]}=mesh.r17664860
      for(const b of parts){
        for(const [a,c] of b[3][0])
          assert(vertices.some(([i,j])=>Math.hypot(x+i/100-a,z+j/100-c)<.025),
            'missing detached Paris roof corner')
      }
    }
    const [site,batch]=tileMeshes({roads:[],land:[],green:[],water:[],buildings,centro:Object.fromEntries(
      Object.entries(combined).filter(([,m])=>!m.reference))},existing)
    const attrs=batch.geometry.attributes
    assert.equal(batch.userData.records.length,unique.size)
    assert.equal(new Set(batch.userData.records.map(b=>b.ref)).size,unique.size)
    for(const attr of [attrs.position,attrs.normal,attrs.color,attrs.baseY]){
      assert.equal(attr.count,tiles[key].triangles*3)
      assert(attr.array.every(Number.isFinite))
    }
    let end=0
    for(const rec of batch.userData.records){
      const id=rec.ref,s=sites[id],b=mesh[id]
      assert.deepEqual(combined[id],b)
      assert.equal(b.levels,s.levels,id)
      assert.equal(s.tile,key)
      assert(rec.centro&&rec.end>end&&rec.children.at(-1).end===rec.end)
      assert(rec.children.every(c=>c.parent===id&&(c.ref===id||s.parts[c.ref])),id)
      assert(b.vertices.every(p=>p.length===3&&p.every(Number.isSafeInteger)))
      assert.equal(Math.max(...b.vertices.map(p=>p[2])),Math.round(s.peak*100),id)
      assert(b.faces.every(([slot,...f])=>b.palette[slot]!=null&&[3,4].includes(f.length)&&
        new Set(f).size===f.length&&f.every(i=>b.vertices[i])),id)
      assert.equal(rec.children.length,b.groups.length,id)
      if(s.observed)assert(b.faces.some(([slot])=>slot===4),id+' has no depth')
      if(id==='w913228418'){
        assert.equal(Math.min(...b.vertices.map(p=>p[2])),640)
        assert.equal(rec.children[0].minimum,6.4)
      }
      for(let i=end*3;i<rec.end*3;i++)assert(Math.abs(attrs.baseY.getX(i)-b.ground)<.001)
      end=rec.end
    }
    assert.equal(end,tiles[key].triangles)
    site.geometry.dispose()
    batch.geometry.dispose()
  })
}

test('a block layer cannot mask a second copy on a shared tile',async()=>{
  const key=Object.keys(read('models/centro.json').tiles).find(k=>batches.centro.includes(k))
  assert(key)
  await assert.rejects(districtTile(key,()=>({w1:{}})),/Two district meshes for w1/)
})

test('San Francisco includes small and uncounted footprints, with one owner per tower and mall',()=>{
  const area='francisco'
  const {sites,counts}=read('models/blocks/'+area+'.json')
  const rows=Object.values(sites)
  const total=counts['San Francisco']
  assert.equal(rows.length,2143)
  assert.equal(total.priorOther+total.priorTagged+rows.length,2276)
  assert.equal(rows.filter(r=>r.levels>0&&r.levels<=2).length,427)
  assert.equal(rows.filter(r=>r.category==='observed'&&r.levels==null&&r.basis==='visual estimate').length,24)
  const meshes=Object.assign({},...batches[area].map(k=>read('public/blocks/'+area+'/'+k+'.json')))
  const homes=Object.keys(sites).filter(k=>sites[k].kind==='house').map(k=>meshes[k])
  assert(new Set(homes.map(b=>[b.palette[1],b.palette[5],b.palette[7]].join('/'))).size>65)
  const named=Object.keys(sites).filter(k=>['tower','mall'].includes(sites[k].observed?.profile))
  assert.equal(named.filter(k=>sites[k].observed.profile==='tower').length,19)
  assert.equal(named.filter(k=>sites[k].observed.profile==='mall').length,7)
  for(const k of named){
    const mesh=meshes[k]
    assert(mesh.faces.length>90&&mesh.faces.some(f=>f[0]===4),k)
    assert.equal(mesh.groups.at(-1).at(-1),mesh.faces.length)
  }
  assert.equal(sites.w146818755.levels,4)
  assert.equal(sites.w146818755.peak,12.8)
  const mall=meshes.w1313851590
  assert.equal(mall.groups[1][0],'w1553065144')
  assert(mall.groups[1][3]>0&&mall.groups[1][1]>mall.groups[0][1])
  const glass=new Set(mall.faces.slice(mall.groups[0].at(-1)).flatMap(f=>f.slice(1).map(j=>mall.vertices[j][2])))
  assert(glass.size>=8,'The mapped glass dome needs a curved profile')
  const link=meshes.w1315963721
  assert.equal(Math.min(...link.vertices.map(v=>v[2])),450,'Footbridge must clear the street')
  assert.equal(link.groups[0][3],4.5)
  const exportFile=readFileSync('models/studies/'+area+'.glb')
  assert.equal(exportFile.toString('utf8',0,4),'glTF')
  assert.equal(exportFile.readUInt32LE(8),exportFile.length)
  const info=JSON.parse(exportFile.toString('utf8',20,20+exportFile.readUInt32LE(12)))
  assert.deepEqual(info.nodes.filter(n=>n.mesh!=null).map(n=>n.extras.osm).sort(),named.sort())
  assert(info.buffers.every(b=>!b.uri)&&!info.images)
  const sources=read('models/studies/'+area+'.sources.json')
  for(const ref of named){
    assert(sources.some(s=>s.url.endsWith('/'+ref.slice(1)+'/history/'+sites[ref].version)),ref)
    assert(sources.some(s=>s.appliesTo?.includes(ref)&&s.verified),ref)
  }
  for(const k of ['w385055672','w342631478','w385055668','w146820919','w146820920']){
    assert(new Set(meshes[k].vertices.map(p=>p[2])).size>32,k+' lost the stack of projecting ledges')
  }
})

test('El Dorado has three independent records and leaves earlier held media outside the release',()=>{
  const old=read('models/native.json').find(m=>m.native==='models/casco/dorado.blend')
  assert(old.native in holds&&old.generator in holds)
  const sites=read('models/blocks/el-dorado.json').sites
  const views=read('evidence/blocks/el-dorado.json').photos
  assert.deepEqual(old.replaces.slice().sort(),['w1280672116','w1280672120','w152179816'])
  for(const ref of old.replaces){
    assert(!existing.has(ref))
    assert.equal(sites[ref].observed.profile,'mall')
    assert.equal(sites[ref].levels,ref==='w152179816'?2:3)
    assert(views.filter(v=>v.appliesTo.includes(ref)).length>=3)
  }
})
