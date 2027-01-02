// SPDX-License-Identifier: CC0-1.0
// Inventory the actual shipped files, never local worker logs or user settings.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {existsSync,readFileSync} from 'node:fs'

export const read=file=>JSON.parse(readFileSync(file))
export const hash=parts=>{
  const dig=createHash('sha256')
  for(const item of parts){
    const value=Buffer.isBuffer(item)?item:Buffer.from(JSON.stringify(item))
    dig.update(String(value.length)+':').update(value)
  }
  return dig.digest('hex')
}

export function inventory(){
  const items=new Map(),held=read('models/held.json')
  function add(key,item,parts){
    assert(!items.has(key),key)
    items.set(key,{...item,digest:hash(parts)})
  }
  const tiles=read('public/city/manifest.json')
  assert.equal(tiles.size,2000)
  for(const {x,z,file,counts} of tiles.tiles){
    const key=x+'_'+z,source='public/city/'+file
    assert.equal(file,key+'.json')
    add('tile/'+key,{kind:'tile',name:'Survey tile '+key,source,x:(x+.5)*2000,z:(z+.5)*2000,
      counts,detail:'quick'},[readFileSync(source),counts])
  }
  const batches=Object.keys(read('src/block-tiles.json')).map(id=>'blocks/'+id)
  for(const layer of ['centro','streets','frontages',...batches]){
    if(!existsSync('models/'+layer+'.json'))continue
    const ledger=read('models/'+layer+'.json')
    for(const tile of Object.keys(ledger.tiles)){
      const source='public/'+layer+'/'+tile+'.json'
      for(const [id,mesh] of Object.entries(read(source))){
        const meta=ledger.sites[id], [x,z]=mesh.center
        assert.equal(meta.tile,tile)
        assert(!meta.model)
        const register=layer==='streets'?read('models/street_blocks.json')[meta.district].evidence:
          meta.study?.register??meta.observed?.register??ledger.areaRegister??null
        let evidence=register?read(register):null
        if(evidence&&(meta.study||layer.startsWith('blocks/'))){
          if(meta.study)evidence={...evidence,sites:{[id]:evidence.sites[id]}}
          // Area photos inform a local family, without identifying this building.
          const applies=evidence.scope==='area'?layer:id
          evidence={...evidence,photos:evidence.photos.filter(p=>p.appliesTo.includes(applies))}
          assert(evidence.photos.length,'No matched photos for '+id)
        }
        add('district/'+id,{kind:'district',name:meta.name||'Building '+id,source,x,z,ref:id,
          district:meta.district,detail:meta.study?.detail??meta.observed?.detail??'quick',register,levels:meta.levels,note:meta.study?.reason??meta.observed?.reason??evidence?.context},
          [ledger.pin,meta,mesh,evidence])
      }
    }
  }
  // This podium already has geometry in the shared block. Its dedicated
  // Blender treatment, exact footprint and evidence now have one record.
  const file='models/frontages/hilton'
  const plan=read(file+'.json')
  const {ref,version,tile,register,name,note,frames,original}=plan
  const source=file+'.blend'
  const study=read('models/streets.json').survey[ref]
  assert.equal(study.version,version,ref+' survey version')
  assert.equal(plan.outline,'https://www.openstreetmap.org/way/'+ref.slice(1)+'/history/'+version)
  assert.equal(plan.point,'https://www.openstreetmap.org/node/8243944690')
  const [x,z]=study.center
  const outline=read('public/city/'+tile+'.json').buildings.find(b=>b[0]===ref)
  const extra=read('public/frontages/hilton.json')
  assert(outline&&extra.ref===ref&&extra.groups.length)
  const cited=read(register)
  const photos=frames.map(hash=>cited.find(r=>r.sha1===hash))
  assert(photos.length>=2&&photos.every(r=>r?.verified)&&new Set(frames).size===photos.length)
  add('district/'+ref,{kind:'district',name,source,x,z,ref,register,note,district:'Balboa',
    detail:'quick',frontage:true,frames,original},
    [outline,plan,extra,cited,...[source,file+'.py',file+'.glb','src/balboa_frontage.js'].map(f=>readFileSync(f))])
  // A street register covers the actual loaded road rows across all
  // intersecting tiles, without rewriting the owner of the base survey.
  const districts=read('src/curb-tiles.json')
  for(const code of new Set(Object.values(districts).flat())){
    assert(/^[a-z]+$/.test(code))
    const source='models/curbs/'+code+'.json'
    const meta=read(source),register='evidence/curbs/'+code+'.json'
    const files=Object.keys(districts).filter(key=>districts[key].includes(code)).sort()
    assert.deepEqual(files,meta.tiles)
    assert.equal(meta.ref,'streets-'+code)
    const survey=read(register)
    assert(survey.photos.length>=3)
    assert(survey.photos.every(p=>p.verified&&p.appliesTo.includes(meta.ref)))
    const inputs=files.map(key=>readFileSync('public/curbs/'+code+'/'+key+'.json'))
    const pass=meta.districtPass?['scripts/district_areas.py','scripts/district_streets.py',
      'src/district_steps.js','src/district_courts.js','src/district_green.js','src/district_transit.js',
      'scripts/district_cover.py','src/district_cover.js','src/relief.js','scripts/district_terrain.py',
      'public/relief/districts.json','src/district_relief.js',...(code==='amelia'?['src/amelia_crossing.js','src/amelia_verges.js']:[])]:[]
    const recipe=['scripts/north_streets.py','src/north_streets.js',...pass,...(code==='miguelito'?['src/miguelito.js']:[]),...(code==='occidente'?['src/west_approaches.js']:[])].map(f=>readFileSync(f))
    add('district/'+meta.ref,{...meta,kind:'district',detail:'quick',register,source},
      [meta,survey,...recipe,...inputs])
  }
  {
    const source='public/riberas/-7_-4.json', register='evidence/riberas.json'
    const ref='w603141917', survey=read(register), trees=read(source)
    assert.equal(trees.length,561)
    assert(survey.photos.every(p=>p.verified&&p.appliesTo.includes(ref)))
    add('district/'+ref,{kind:'district',name:'Centenario · Bosque en ambas riberas',
      landscapeViews:['Z4-centenariobosque','street-puentes-centenariooeste','street-puentes-centenariocauce'],
      district:'Canal',landscape:true,x:-13042,z:-6576,source,register,ref,detail:'quick',
      note:'Projected woodland patches. Individual stems, density, colour and height estimated.'},
      [trees,survey,...['scripts/centenario_riberas.py','scripts/woodland.py','src/canopy.js'].map(f=>readFileSync(f))])
  }
  const areas=read('scripts/area_scenes.json')
  for(const m of read('models/native.json')){
    if(m.native in held || m.generator in held) continue
    const root=m.native.slice(0,-6)
    const register=root+'.sources.json'
    const inputs=[m.native,m.export,m.generator,register]
    if(existsSync(root+'.plan.json'))inputs.push(root+'.plan.json')
    // Shared approach and footprint helpers also influence these exported scenes.
    if(['miraloma','miracalle','mirataller'].includes(m.id))inputs.push('scripts/miraloma_plan.py')
    if(['miracalle','mirataller'].includes(m.id))inputs.push('models/skyline/miraloma.plan.json')
    if(m.id.startsWith('cocoli'))inputs.push('scripts/cocoli_plan.py',
      'models/skyline/cocoli_site.py','models/skyline/cocoli.plan.json')
    if(m.id==='cocoliborde')inputs.push('scripts/cocoli_borde.py',
      'models/skyline/cocolipresas.glb','models/skyline/cocolivias.glb')
    if(['pedrovia','pedronaves','pedropatio','pedroparadas'].includes(m.id))
      inputs.push('scripts/pedromiguel_plan.py','models/skyline/pedromiguel.plan.json')
    if(m.id.startsWith('naos'))inputs.push('scripts/naos_plan.py','models/skyline/naos.plan.json')
    if(['cascoplaza','mariaverde','saberverde'].includes(m.id))inputs.push('scripts/'+m.id+'_plan.py',
      'scripts/coast_paving.py','src/coast_paving.js','src/coast-paving.json')
    if(m.id==='peatonal')inputs.push('scripts/peatonal_plan.py')
    if(['argentina','argentinafrentes','andresbello','uruguay','uruguayfrentes','argentinaeste','uruguayeste'].includes(m.id))
      inputs.push('scripts/centro_calles_plan.py','scripts/street_kit.py','src/street_finish.js',
        ...(/frentes$|este$/.test(m.id)?['scripts/street_fronts.py']
          :['scripts/street_section.py','scripts/street_flora.py','scripts/street_furniture.py']))
    if(['callecincuenta','calidoniacentral','cincodemayo','viaductocinco','cincuentaeste','cincuentaoeste','cincuentalocales',
      'calidoniafrentes','cincodemayofrentes','cincuentatorres','calidonialocales','uruguaylocales','obarriolocales','argentinalocales','uruguaytorres','bellavistatorres','cangrejotorres','aquilino','aquilinotorres'].includes(m.id))
      inputs.push('scripts/centro_calles_plan.py','scripts/centro_lugares_plan.py','scripts/street_kit.py','src/street_finish.js',
        ...(/frentes$|este$|locales$|torres$/.test(m.id)?['scripts/street_fronts.py']
          :['scripts/street_section.py','scripts/street_flora.py','scripts/street_furniture.py']))
    const area=areas[m.id]
    if(area)inputs.push('scripts/street_kit.py','src/street_finish.js',
      ...(area.streets.length?['scripts/street_section.py','scripts/street_flora.py','scripts/street_furniture.py']
        :['scripts/street_fronts.py',...(/casco_kit/.test(readFileSync(m.generator,'utf8'))?['scripts/casco_kit.py']:[])]))
    if(m.id==='cascocatedral')inputs.push('scripts/catedral_plan.py')
    if(m.id==='biojardin')inputs.push('models/skyline/amador_avenue.py','scripts/biojardin_plan.py')
    if(m.id==='amadorpaseo')inputs.push('models/skyline/amador_avenue.py',
      'models/skyline/amadorlocal.py','scripts/amadorpaseo_plan.py')
    if(m.id==='amadorpatio')inputs.push('models/skyline/amadorpaseo.plan.json','scripts/amadorpaseo_plan.py')
    assert(m.detail==null||['quick','detailed'].includes(m.detail),m.id+' detail')
    const ref=m.featureRef||m.replaces.join(' · ')
    add('scene/'+m.id,{kind:'scene',name:m.name,x:m.x,z:m.z,ref,source:m.native,
      detail:m.detail??'detailed',register,note:m.modelNote,landscape:!!m.terrainFollowing},
      [m,...inputs.map(s=>readFileSync(s))])
  }
  for(const [id,m] of items){
    assert(/^(scene|tile|district)\/[a-zA-Z0-9_-]+$/.test(id),id)
    assert(Number.isFinite(m.x)&&Number.isFinite(m.z)&&m.name,id)
  }
  return items
}
