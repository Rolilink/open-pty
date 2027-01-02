// SPDX-License-Identifier: CC0-1.0
// Generate public zone links from the same inspection IDs used by the viewer.
import {readFileSync, mkdirSync, writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const read=path=>readFileSync(path,'utf8')
const zones=JSON.parse(read('zones/areas.json'))
const film=JSON.parse(read('site/city-film.json'))
const vesselList=new Intl.ListFormat('en').format(film.vessels.map(v=>'['+v.name+']('+v.source+')'))
const relief=JSON.parse(read('public/relief/grid.json'))
const points=JSON.parse(read('inspections.json'))
const gh='https://github.com/Rolilink/open-pty'
const base='https://rolilink.github.io/open-pty/'
const view=code=>base+'map/#'+code
const media=file=>base+'media/'+file
const tour=zone=>base+'#tour-'+zone.slug
const pages=new Map()
const plan=new Map(read('NEIGHBORHOODS.md').split('\n').filter(row=>/^\| [A-Z]\d \|/.test(row))
  .map(row=>{const [,id,area,focus,url]=row.split('|').map(s=>s.trim());return [id,{area,focus,url}]}))
const credits='Render from the public 3D model. Measurements and finishes may be estimated. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0.'
const clock=s=>'0:'+String(s).padStart(2,'0')
const shot=p=>'!['+(p.id===film.id?film.alt:p.title+' in Open PTY')+']('+media(p.id+'.jpg')+')'
const runningTime=t=>Math.floor(t/60)+':'+String(t%60).padStart(2,'0')
const filmLink='[Watch '+film.title+' · '+runningTime(film.seconds)+']('+base+'#film)'
const plazaLink='[Watch '+film.short.title+' · '+runningTime(film.short.seconds)+']('+base+'#plaza-film)'
const zoom=p=>p.id===film.id?'['+shot(p)+']('+base+'#plaza-film)\n\n'+plazaLink+' · [Explore the original model]('+view(p.camera)+')\n\n*Film artwork. Street life and weather are imagined. [Scene guide and credits]('+gh+'/blob/main/zones/FILM.md).*'
  :p.preview?'['+shot(p)+']('+view(p.camera)+')':''
const directory=JSON.parse(read('research/areas.json')).corregimientos
const issue=p=>{
  const found=directory.filter(d=>d.packages.includes(p.id))
  assert.deepEqual(p.districts,found.map(d=>d.issue))
  return found.map(d=>'['+d.name+' #'+d.issue+']('+gh+'/issues/'+d.issue+')').join(' · ')
}
const epic=z=>'[Zone epic #'+z.epic+']('+gh+'/issues/'+z.epic+')'
const clip=z=>z.details.length?'[Play '+z.details.length*3+' s]('+tour(z)+')':'Detail work open'
const priorities=JSON.parse(read('zones/priorities.json'))
const modes={
  full:'Review every structure and its street entrance.',
  mixed:'Check the priority locations individually. Use local building families for ordinary blocks elsewhere.',
  local:'Model landmarks individually. Use varied local building families for ordinary blocks.'
}
assert.deepEqual(Object.keys(priorities).sort(),zones.map(z=>z.slug).sort())
// Street scenes registered from scripts/area_scenes.json. Rows without bounds are still plans.
const areaScenes=Object.entries(JSON.parse(read('scripts/area_scenes.json'))).filter(([,r])=>r.limits)
const areaSection=zone=>{
  const rows=areaScenes.filter(([,r])=>r.zone===zone)
  if(!rows.length)return []
  return ['## Street scenes','',
    'Each link opens at eye level. Parts that no open photo shows are inferred from the block and listed in the notes.','',
    ...rows.map(([id,r])=>'- ['+r.title+']('+view('street-centro-'+id)+') · [from above]('+view(zone+'-'+id)+') · [notes](../../../models/skyline/'+id+'.md)'),'']
}
const routes=new Set()
const ids=new Set()
function page(name,lines){
  const body=lines.join('\n').trim()+'\n'
  assert(!pages.has(name)&&!body.includes('undefined'))
  pages.set(name,body)
}
for(const z of zones){
  assert(/^[a-z-]+$/.test(z.slug)&&z.places.length===4)
  const root='zones/'+z.slug+'/'
  const cover=z.places.find(p=>p.id===z.cover)
  const scenes=z.places.filter(p=>p.preview)
  const priority=priorities[z.slug]
  assert(priority.summary?.length>30)
  assert.deepEqual(Object.keys(priority.areas).sort(),z.places.map(p=>p.id).sort())
  const table=[]
  for(const p of z.places){
    const {id,camera,title,task}=p
    assert(/^[A-Z][1-4]$/.test(id)&&!ids.has(id)&&/^[a-zA-Z0-9-]+$/.test(camera))
    ids.add(id)
    const {area,focus,url}=plan.get(id)
    assert.equal(url,issue(p))
    const {mode,firstCheck}=priority.areas[id]
    assert(Object.hasOwn(modes,mode)&&firstCheck?.length>50&&!routes.has(firstCheck),id)
    routes.add(firstCheck)
    const q=points[id]
    const prev=z.places[(z.places.indexOf(p)+1)%4]
    table.push('| ['+id+' · '+title+']('+id+'/) | '+task+' | '+issue(p)+' |')
    page(root+id+'/README.md',[
      '['+z.name+'](../) · [All zones](../../) · [Contributor guide](../../../CONTRIBUTING.md)','',
      '# '+id+' · '+title,'',area+'.','',
      '## Where to start','',
      modes[mode]+' Check Metro entrances individually wherever present.','',
      firstCheck,'',
      '[Modeling strategy](../../../STRATEGY.md) · [Estrategia en español](../../../docs/estrategia.md) · [Find a block](../../../research/field/)','',
      '[Open in 3D]('+view(camera)+')'+(p.id===film.id?' · [Las Bóvedas]('+view('H3-bovedas')+')':p.preview?' · '+clip(z):'')+' · '+epic(z),'','**Corregimientos** · '+issue(p),'',zoom(p),'',
      ...areaSection(id),
      ...(id==='C1'?[
        '## Calidonia','',
        'Start with [Jama from above]('+view('C1-jama-cal')+') and [the three entrance arches]('+view('street-centro-jama-cal')+'). Walk past [the museum stair tower]('+view('street-centro-museo-naturales')+') and [the Methodist entrance]('+view('street-centro-resurreccion-cal-detail')+').','',
        'Compare [Plaza Presidente]('+view('street-centro-plaza-presidente')+'), [El Costo]('+view('street-centro-el-costo-cal-detail')+') and [Novey]('+view('street-centro-novey-cal-detail')+'). Look through the shelters at [5 de Mayo]('+view('street-centro-cinco-metro-detail')+') and [Lotería]('+view('street-centro-loteria-este')+').','',
        '[Coverage and model files](../../../BLOCKS.md#calidonia) · [Street photos and notes](../../../evidence/blocks/calidonia.json) · [Contribution record](https://rolilink.github.io/open-pty/contributors/#district/w179079736)',''
      ]:[]),
      ...(id==='C2'?[
        '## Bella Vista shopping streets','',
        'See [Plaza Concordia from above]('+view('C2-plaza-concordia')+'), [its entrance arches]('+view('street-centro-plaza-concordia-detail')+') and [the hotel shopping gallery]('+view('street-centro-el-panama-arcade-detail')+'). Compare [Calle 50]('+view('street-centro-mercantil-bv')+') and [Vía Brasil]('+view('street-centro-brasil-vidrio')+'). Both glass towers have estimated upper volumes.','',
        'Walk past [Newberry Plaza]('+view('street-centro-newberry-detail')+'), [Iglesia del Carmen station]('+view('street-centro-carmen-tres')+'), [Vía Argentina station]('+view('street-centro-argentina-dos-detail')+') and [the university galleries]('+view('street-centro-economia')+').','',
        '[Models, scope and open questions](../../../BLOCKS.md#bella-vista) · [Street photographs](../../../evidence/blocks/bella-vista.json) · [Contribution record](https://rolilink.github.io/open-pty/contributors/#district/w158536793)',''
      ]:[]),
      ...(id==='C2'?[
        '## Crossing Vía España','',
        'See [both stairs from above]('+view('C2-concordia')+'), [the four lanes]('+view('street-centro-concordia')+') and [the rounded turn at Plaza Concordia]('+view('street-centro-concordia-detail')+'). See [the open entrance grille]('+view('C2-concordia-arch')+'), step [under the vaulted roof]('+view('C2-concordia-deck')+') or [start on the opposite sidewalk]('+view('street-centro-concordia-return')+').','',
        '[Model and assumptions](../../../models/skyline/concordia.md) · [Six photos](../../../models/skyline/concordia.sources.json) · [Scene credit](https://rolilink.github.io/open-pty/contributors/#scene/concordia)',''
      ]:[]),
      ...(id==='C2'?[
        '## Parque Omar','',
        'Follow the [3.29 km circuit]('+view('C2-omar')+') or [walk beneath the trees]('+view('street-centro-omar-detail')+'). Compare [Vía Porras]('+view('street-centro-omar-porton')+'), [the arch of the skate pavilion]('+view('street-centro-omar-pista')+') and [the entrance court]('+view('street-centro-omarjuegos-detail')+').','',
        'See the [playground]('+view('street-centro-omarjuegos')+'), [diamond]('+view('street-centro-omardeportes')+'), [tennis courts]('+view('C2-omar-tenis')+'), [pools]('+view('C2-omar-piscinas')+') and [north grove]('+view('C2-omarbosque')+').','',
        '[Models and 31 photo references](../../../models/skyline/omar.md) · [Pavilion](../../../models/studies/omarskate.sources.json) · [Scene credit](https://rolilink.github.io/open-pty/contributors/#scene/omar)',''
      ]:[]),
      ...(id==='C4'?[
        '## Enlace de Atlapa','',
        'Trace [both turns from above]('+view('C4-atlapa')+'), [the Corredor Sur lanes below]('+view('street-centro-atlapa-detail')+') and [the bearings over Avenida Cincuentenario]('+view('street-centro-atlapa-columnas')+'). Compare [the upper deck facing the bay]('+view('C4-atlapa-puente')+') with [the return to Vía Israel]('+view('C4-atlapa-israel')+').','',
        '[Geometry and grade assumptions](../../../models/skyline/atlapa.md) · [30 photo references](../../../models/skyline/atlapa.sources.json) · [Scene credit](https://rolilink.github.io/open-pty/contributors/#scene/atlapa)',''
      ]:[]),
      ...(id==='C2'?[
        '## Centro de Convenciones Atlapa','',
        'See the [convention centre]('+view('C2-atlapa-salon')+'), [ochre gallery]('+view('street-centro-atlapa-costado')+') and [high hall]('+view('street-centro-atlapa-salon-detail')+'). Compare [both parking canopies]('+view('street-centro-atlapa-control')+') and [the toll roof]('+view('C2-atlapa-peaje')+') from above and [between the islands]('+view('street-centro-atlapa-peaje-detail')+').','',
        '[Editable study](../../../models/studies/atlapahall.blend) · [Portable GLB](../../../models/studies/atlapahall.glb) · [14 photo references](../../../evidence/studies/atlapahall.json) · [Hall credit](https://rolilink.github.io/open-pty/contributors/#district/w72925454) · [Interchange](../C4/README.md#enlace-de-atlapa)',''
      ]:[]),
      ...(id==='C3'?[
        '## Curundú and western Ancón','',
        '685 new building records in the marked area. 7 previously mapped sites retain their existing geometry. 9 studies have editable Blender and GLB files.','',
        '[Curundú from above]('+view('C3-curundu')+') · [La Locería]('+view('street-centro-loceria-detail')+') · [Mercado de Calzados]('+view('street-centro-calzados')+') · [School gallery]('+view('street-centro-aulas-ancon')+') · [Loading bays]('+view('street-centro-curundu-sur')+') · [Fuel canopy]('+view('street-centro-curundu-surtidor')+')','',
        '[Blender](../../../models/studies/curundu-ancon.blend) · [GLB](../../../models/studies/curundu-ancon.glb) · [21 Mapillary views](../../../evidence/blocks/curundu-ancon.json) · [Credits](../../../credits/changes/curundu-ancon.json)',''
      ]:[]),
      ...(id==='C3'?[
        '## La Locería and La Alameda','',
        '2,575 new building records in the marked area. 66 previously mapped sites retain their existing geometry. 10 studies have editable Blender and GLB files.','',
        '[Southern Betania]('+view('C3-betaniasur')+') · [La Alameda]('+view('C3-laalameda')+') · [Siglo XXI]('+view('street-centro-sigloxxi')+') · [Dos Mares]('+view('street-centro-dosmares')+') · [Panamá Plaza]('+view('street-centro-panamaplaza-detail')+') · [City Plaza]('+view('street-centro-citybetania')+') · [Supermarket]('+view('street-centro-loceria-super')+')','',
        '[Blender](../../../models/studies/betania-sur.blend) · [GLB](../../../models/studies/betania-sur.glb) · [21 Mapillary views](../../../evidence/blocks/betania-sur.json) · [Credits](../../../credits/changes/betania-sur.json)',''
      ]:[]),
      ...(id==='C3'?[
        '## El Dorado and Los Ángeles','',
        '2,099 new building records in the marked area. The 43 prior sites keep their building shapes. Four have updated foundation depths. 14 studies have editable Blender and GLB files.','',
        '[Mall district]('+view('C3-doradoplan')+') · [Main entry]('+view('street-centro-doradoesquina')+') · [North wing]('+view('street-centro-doradonorte')+') · [South deck]('+view('street-centro-doradosur-detail')+') · [Sun Tower Mall]('+view('street-centro-suntower')+') · [La Galería]('+view('street-centro-galeria')+') · [Plaza Niko]('+view('street-centro-nikodorado')+') · [Los Ángeles]('+view('C3-angelesnorte')+')','',
        '[Blender](../../../models/studies/el-dorado.blend) · [GLB](../../../models/studies/el-dorado.glb) · [35 Mapillary views](../../../evidence/blocks/el-dorado.json) · [Credits](../../../credits/changes/el-dorado.json)',''
      ]:[]),
      ...(id==='C3'?[
        '## Central Betania','',
        '1,851 new building records in the marked area. 11 previously mapped sites retain their existing geometry. 12 studies have editable Blender and GLB files.','',
        '[Central Betania]('+view('C3-betaniacentro')+') · [El Ingenio]('+view('C3-ingenio')+') · [Camino Real]('+view('street-centro-caminoreal')+') · [Carrollwood]('+view('street-centro-carrollwood')+') · [Winifel]('+view('street-centro-winifel')+') · [Vistaclub]('+view('street-centro-vistaclub')+') · [Redención]('+view('street-centro-redencion')+')','',
        '[Blender](../../../models/studies/betania-centro.blend) · [GLB](../../../models/studies/betania-centro.glb) · [24 Mapillary views](../../../evidence/blocks/betania-centro.json) · [Credits](../../../credits/changes/betania-centro.json)',''
      ]:[]),
      ...(id==='C3'?[
        '## Northern Betania','',
        '2,191 new building records in the marked area. 27 previously mapped sites retain their existing geometry. 7 studies have editable Blender and GLB files.','',
        '[North Betania]('+view('C3-betanianorte')+') · [Universities]('+view('C3-universidad')+') · [Padua]('+view('street-centro-padua')+') · [Santa María]('+view('street-centro-santamariaiglesia')+') · [Distribuidora David]('+view('street-centro-david')+') · [Edificio E]('+view('street-centro-edificioe-detail')+') · [El Buen Pastor]('+view('street-centro-buenpastor')+')','',
        '[Blender](../../../models/studies/betania-norte.blend) · [GLB](../../../models/studies/betania-norte.glb) · [15 Mapillary views](../../../evidence/blocks/betania-norte.json) · [Credits](../../../credits/changes/betania-norte.json)',''
      ]:[]),
      ...(id==='C3'?[
        '## Condado del Rey and the university edge','',
        '76 new building records in the marked area. 2 previously mapped sites retain their existing geometry. 20 studies have editable Blender and GLB files.','',
        '[Area]('+view('C3-condadosur')+') · [Torres 100 and 200]('+view('street-centro-torrescien')+') · [Condado Business Center]('+view('street-centro-cbc')+') · [Terrazas]('+view('street-centro-terrazasrey')+') · [Rokas]('+view('street-centro-rokasdos')+') · [Green Park]('+view('street-centro-greenpark')+') · [Mi Condado]('+view('street-centro-micondado')+') · [Florencia]('+view('street-centro-florencia')+')','',
        '[Blender](../../../models/studies/condado-sur.blend) · [GLB](../../../models/studies/condado-sur.glb) · [33 Mapillary views](../../../evidence/blocks/condado-sur.json) · [Credits](../../../credits/changes/condado-sur.json)',''
      ]:[]),
      ...(id==='C3'?[
        '## Pueblo Nuevo and Hato Pintado','',
        '2,313 new building records in the marked area. 61 previously mapped sites retain their existing geometry. 14 studies have editable Blender and GLB files.','',
        '[Neighborhood]('+view('C3-pueblonuevo')+') · [La Gran Estación]('+view('street-centro-granestacion-detail')+') · [Plaza Agora]('+view('street-centro-agora')+') · [Metro Plaza]('+view('street-centro-metroplaza-detail')+') · [12 de Octubre]('+view('street-centro-octubre')+') · [Liberty Plaza]('+view('street-centro-libertad')+') · [Edificio Bolívar]('+view('street-centro-edificiobolivar-detail')+') · [Hato Pintado]('+view('street-centro-hatopintado')+') · [Porch]('+view('street-centro-pncalle')+')','',
        '[Blender](../../../models/studies/pueblo-nuevo.blend) · [GLB](../../../models/studies/pueblo-nuevo.glb) · [29 Mapillary views](../../../evidence/blocks/pueblo-nuevo.json) · [Credits](../../../credits/changes/pueblo-nuevo.json)',''
      ]:[]),
      ...(id==='S1'?[
        '## Victoriano Lorenzo and Mateo Iturralde','',
        '1,691 new building records in the marked area. 3 previously mapped sites retain their existing geometry. 12 studies have editable Blender and GLB files.','',
        '[Victoriano Lorenzo]('+view('S1-victoriano')+') · [Mateo Iturralde]('+view('S1-iturralde')+') · [Metro approach]('+view('street-centro-smestacion-detail')+') · [Station gallery]('+view('street-centro-smtechada')+') · [El Fuerte]('+view('street-centro-elfuerte')+') · [El Machetazo]('+view('street-centro-machetazo')+') · [Las Colinas]('+view('street-centro-lascolinas')+') · [Paris]('+view('street-centro-paris')+') · [Multi-18]('+view('street-centro-multi18')+') · [Super Materiales]('+view('street-centro-smmateriales')+')','',
        '[Blender](../../../models/studies/victoriano-lorenzo.blend) · [GLB](../../../models/studies/victoriano-lorenzo.glb) · [30 Mapillary views](../../../evidence/blocks/victoriano-lorenzo.json) · [Credits](../../../credits/changes/victoriano-lorenzo.json)',''
      ]:[]),
      ...(id==='C4'?[
        '## Western Río Abajo','',
        '1,510 new building records in the marked area. 18 previously mapped sites retain their existing geometry. 7 studies have editable Blender and GLB files.','',
        '[Area]('+view('C4-riooeste')+') · [Terrano Plaza]('+view('C4-terrano')+') · [Paired balconies]('+view('street-centro-terrano')+') · [Parking level]('+view('street-centro-terrano-detail')+') · [Plaza Fanny]('+view('street-centro-fanny')+') · [Monte Oscuro]('+view('street-centro-monteoscuro')+') · [Arcom]('+view('street-centro-arcom-detail')+') · [Discovery Center]('+view('street-centro-discoveryra')+') · [Porch]('+view('street-centro-rapatio')+')','',
        '[Blender](../../../models/studies/rio-abajo-oeste.blend) · [GLB](../../../models/studies/rio-abajo-oeste.glb) · [25 Mapillary views](../../../evidence/blocks/rio-abajo-oeste.json) · [Credits](../../../credits/changes/rio-abajo-oeste.json)',''
      ]:[]),
      ...(id==='C4'?[
        '## Eastern Río Abajo','',
        '1,841 new building records in the marked area. 17 previously mapped sites retain their existing geometry. 10 studies have editable Blender and GLB files.','',
        '[Area]('+view('C4-rioeste')+') · [Banco Nacional]('+view('street-centro-banconalra')+') · [Parish gate]('+view('street-centro-santiagoapostol')+') · [Los Yoses]('+view('C4-losyoses')+') · [San Cristóbal]('+view('street-centro-sancristobal')+') · [Gaudiano]('+view('street-centro-gaudiano-detail')+') · [Poli Center]('+view('street-centro-policenter')+') · [Panaglass]('+view('street-centro-panaglass')+') · [Repuestos Mundiales]('+view('street-centro-repuestosra')+')','',
        '[Blender](../../../models/studies/rio-abajo-este.blend) · [GLB](../../../models/studies/rio-abajo-este.glb) · [34 Mapillary views](../../../evidence/blocks/rio-abajo-este.json) · [Credits](../../../credits/changes/rio-abajo-este.json)',''
      ]:[]),
      ...(id==='C4'?[
        '## Parque Lefevre and the Panamá Viejo approach','',
        '671 new building records in the marked area. 193 previously mapped sites retain their existing geometry. 11 studies have editable Blender and GLB files.','',
        '[Area]('+view('C4-lefevrenorte')+') · [Plaza España I]('+view('street-centro-espanauno-detail')+') · [Victoriano Lorenzo]('+view('street-centro-victorianoph')+') · [Iglesia Universal]('+view('street-centro-universal')+') · [Auto Centro]('+view('street-centro-autocentro')+') · [La Asunción]('+view('street-centro-asuncion-detail')+') · [Súper 99]('+view('street-centro-balboamercado')+') · [De Sedas]('+view('street-centro-desedas')+')','',
        '[Blender](../../../models/studies/parque-lefevre.blend) · [GLB](../../../models/studies/parque-lefevre.glb) · [36 Mapillary views](../../../evidence/blocks/parque-lefevre.json) · [Credits](../../../credits/changes/parque-lefevre.json)',''
      ]:[]),
      ...(id==='C3'?[
        '## Betania and Pueblo Nuevo · Streets','',
        '2,812 OpenStreetMap ways covering 303.5 km of streets and paths inside the selected area. The layer includes 267 crossing locations and 45 transit stops.','',
        '[Betania]('+view('C3-viasbetania')+') · [Ricardo J. Alfaro]('+view('street-centro-viadutoalfaro')+') · [Tumba Muerto]('+view('street-centro-viasbetania-detail')+') · [Crossing]('+view('street-centro-crucejuanpablo')+') · [Pueblo Nuevo]('+view('C3-viaspueblo')+') · [Plaza Ágora]('+view('street-centro-agoracalle')+') · [Residential lane]('+view('street-centro-pueblocalle')+') · [Betania norte]('+view('street-centro-arbolesbetania')+')','',
        '[Betania and the western approach](../../../models/curbs/occidente.json) · [9 photo references](../../../evidence/curbs/occidente.json) · [Pueblo Nuevo](../../../models/curbs/pueblo.json) · [5 photo references](../../../evidence/curbs/pueblo.json) · [Credits](../../../credits/changes/calles-betania-pueblo.json)',''
      ]:[]),
      ...(id==='S1'?[
        '## San Miguelito · Streets','',
        '399 OpenStreetMap ways covering 41.0 km of streets and paths inside the selected area. The layer includes 22 crossing locations and 9 transit stops.','',
        '[San Miguelito]('+view('S1-viasmiguelito')+') · [Domingo Díaz]('+view('street-centro-viasmiguelito')+') · [Footbridge]('+view('street-centro-puentemiguelito')+') · [Bus shelter]('+view('street-centro-paradamiguelito')+') · [El Fuerte]('+view('street-centro-eluertevia')+') · [Multi-18]('+view('street-centro-corredormulti')+') · [Victoriano Lorenzo]('+view('street-centro-barriomiguelito')+') · [Domingo Díaz]('+view('S1-vistapuentes')+')','',
        '[San Miguelito interchange](../../../models/curbs/miguelito.json) · [6 photo references](../../../evidence/curbs/miguelito.json) · [Credits](../../../credits/changes/calles-miguelito.json)',''
      ]:[]),
      ...(id==='C4'?[
        '## Río Abajo and Parque Lefevre · Streets','',
        '971 OpenStreetMap ways covering 105.9 km of streets and paths inside the selected area. The layer includes 36 crossing locations and 32 transit stops.','',
        '[Vía España]('+view('C4-viasrio')+') · [Súper 99]('+view('street-centro-viasrio')+') · [Pedestrian crossing]('+view('street-centro-balboavia')+') · [Terrano Plaza]('+view('street-centro-viasrio-detail')+') · [Street frontage]('+view('street-centro-terrafrente')+') · [Plaza Gaudiano]('+view('street-centro-gaudianovia')+') · [Cincuentenario]('+view('street-centro-paradario')+') · [Cincuentenario]('+view('street-centro-cincuentenarioelevado')+')','',
        '[Río Abajo and Parque Lefevre](../../../models/curbs/rio.json) · [10 photo references](../../../evidence/curbs/rio.json) · [Credits](../../../credits/changes/calles-rio-lefevre.json)',''
      ]:[]),
      ...(id==='C3'?[
        '## Bridge approaches in Betania and western Panamá','',
        'Nine elevated road segments meet sixteen approaches. The ramps extend onto the adjoining road instead of climbing to full height inside the bridge outline. References cover Ricardo J. Alfaro, two crossings on Simón Bolívar, Calle 80 B Oeste and Avenida de la Amistad.','',
        '[Ricardo J. Alfaro]('+view('C3-enlacealfaro')+') · [Tumba Muerto]('+view('street-centro-alfaropaso')+') · [South approach]('+view('street-centro-alfarorampa')+') · [Simón Bolívar]('+view('street-centro-bolivarbajo')+') · [Southern crossing]('+view('street-centro-bolivarsur')+') · [Aerial view]('+view('C3-vistabolivar')+') · [Camino de Cruces]('+view('street-centro-pasoamistad')+') · [Avenida de la Amistad]('+view('C3-vistacruces')+')','',
        '[Profiles](../../../src/west_approaches.js) · [Photo register](../../../evidence/curbs/occidente.json) · [Credits](../../../credits/changes/accesos-betania.json)',''
      ]:[]),
      ...(id==='S1'?[
        '## Amelia Denis de Icaza','',
        '2,848 new building records include 8 individually modeled sites. 2,840 use procedural details inside the mapped outlines. 963 new OSM ways and 39 extensions. 121.2 km of estimated sidewalk strips, counting both sides. Road widths, deck heights, planting, lights and untagged furniture are approximations. ESA WorldCover 2021 classes supply the surrounding terrain.','',
        '[Amelia Denis de Icaza]('+view('S1-viasamelia')+') · [Plaza Norte · Detalle]('+view('street-centro-plazanorte-detail')+') · [Midtown Plaza · Calle]('+view('street-centro-midtown')+') · [P.H. Aviñón Towers · Calle]('+view('street-centro-avinon')+') · [Residencias de Limajo · Calle]('+view('street-centro-limajores')+') · [Rincón de Lo Nuestro · Calle]('+view('street-centro-rinconlocal')+') · [Cochez y Cía. · Detalle]('+view('street-centro-cochezsm-detail')+') · [Amelia Denis de Icaza · Detalle]('+view('street-centro-viasamelia-detail')+')','',
        'Look for the bend in the Midtown storefront, the blind end of Aviñón Towers and the contrasting window banks at Limajo. The blue pedestrian bridge follows two switchbacks with level landings. The 31 stair paths retain their mapped axes. The individual risers and the grass medians are estimates.','',
        'The approximately 61 m Aviñón height and the Plaza Verbo massing are visual estimates. The old station hold remains in force. Seven of eight candidate recreation surfaces were deferred where a level slab would cut too far into the ground.','',
        '[Blender](../../../models/studies/amelia.blend) · [GLB](../../../models/studies/amelia.glb) · [Building references](../../../evidence/blocks/amelia.json) · [Street references](../../../evidence/curbs/amelia.json) · [Modelers and review](../../../credits/changes/amelia-studies.json) · [Streets](../../../credits/changes/amelia-streets.json) · [Quick pass](../../../credits/changes/amelia-blocks.json)',''
      ]:[]),
      ...(id==='Z1'?[
        '## Isla Naos and Punta Culebra','',
        'Start at [the pier]('+view('street-amador-naosbancas')+') and cross [the first median]('+view('street-amador-naosisleta')+'). Compare [the laboratory entrance]('+view('street-amador-naosacceso')+') with [the hotel court]('+view('street-amador-naospatio')+'). Follow [the path through the park]('+view('street-amador-naosparque-detail')+') and [the stairs]('+view('street-amador-naospie')+') to [the lookout]('+view('street-amador-naosescalones')+').','',
        'The [roof and access review](https://github.com/Rolilink/open-pty/issues/1593) lists the 32 provisional buildings. Check each door from the path and both corners of the landing. The modeled paths do not establish public access.','',
        '[Courtyard](../../../models/skyline/naosplayita.md) · [Laboratories](../../../models/skyline/naoslaboratorio.md) · [Pier](../../../models/skyline/naosmuelle.md) · [Punta Culebra](../../../models/skyline/naosculebra.md) · [Housing](../../../models/skyline/naosharbour.md) · [Stops](../../../models/skyline/naoscalzada.md) · [Park](../../../models/skyline/naosparque.md) · [Steps](../../../models/skyline/naossendero.md) · [Woodland](../../../models/skyline/naosbosque.md)','',
        '## From the restaurants to the Biomuseo','',
        'Start [above the Calzada]('+view('Z1-amadorcamino')+'). Compare the [restaurant veranda]('+view('street-amador-pabellon-detail')+'), [Pencas stairs]('+view('street-amador-pencas-detail')+') and [cycle shop]('+view('street-amador-moses')+'). Cross at the [roundabout]('+view('Z1-amadorcruce')+') and follow the [waterfront]('+view('street-amador-biotramo')+') to the [museum ramp]('+view('street-amador-biorampa')+'). Look up at the [steel trusses]('+view('street-amador-biomuseo-detail')+') and back at the [folded roofs]('+view('Z1-bioatrio')+').','',
        'The [five buildings behind the trees]('+view('Z1-amadorpatio')+') are provisional. Help [verify each one](https://github.com/Rolilink/open-pty/issues/1577). The rest of the causeway and the islands remain open in [Amador](https://github.com/Rolilink/open-pty/issues/1238).','',
        '[Biomuseo](../../../models/canal/biomuseo.md) · [Gardens](../../../models/skyline/biojardin.md) · [Restaurants](../../../models/skyline/amadorlocal.md) · [Streets](../../../models/skyline/amadorpaseo.md) · [Parking and pavilion](../../../models/skyline/amadorpatio.md)',''
      ]:[]),
      ...(id==='Z2'?[
        '## Cross the Bridge of the Americas','',
        'Start [above the Canal]('+view('Z2-americasmapa')+'). Follow the [west approach]('+view('street-puentes-americasoeste')+') through the [portal]('+view('street-americas-portal')+') and under the [steel arch]('+view('street-americas-arch')+'). Look back [towards Arraiján]('+view('street-puentes-americasregreso')+') to compare the two directions.','',
        'From the water, look up at a [pier and its bearings]('+view('street-puentes-americaspie')+') and the [open span]('+view('street-puentes-americasagua')+'). Deck grades, supports and fixtures are estimates. [Arch and trusses]('+view('Z2-arch')+') · [Model and evidence by Gilberto Ramos (cpu-16)](../../../models/skyline/americas.md) · [Help check the shores and approaches](https://github.com/Rolilink/open-pty/issues/1580)',''
      ]:[]),
      ...(id==='Z4'?[
        '## Cross the Centenario bridge','',
        'Enter from the [wooded approach]('+view('Z4-centenariobosque')+'). Inspect the [median rail and anchor sleeves]('+view('street-puentes-centenariotorres-detail')+'), then look back from the [return carriageway]('+view('street-puentes-centenarioregreso')+').','',
        'Compare the [west fan]('+view('Z4-centenarioabanico')+') with the [east fan]('+view('Z4-centenariocable')+'). Drop below the [concrete ribs]('+view('street-puentes-centenarioperfil')+') to see what supports each lane. The tower and cable dimensions are estimates.','',
        '[Blender, evidence and deck checks](../../../models/skyline/centenariotorres.md) · [Help verify both wooded banks](https://github.com/Rolilink/open-pty/issues/1588)',''
      ]:[]),
      ...(id==='Z3'?[
        '## Pedro Miguel','',
        'Compare the [upper and lower stages]('+view('Z3-pedrotren')+'). Inspect the [crane boom]('+view('street-canal-pedropluma')+'), [towing locomotive]('+view('street-canal-pedroequipos-detail')+') and [rail crossing]('+view('street-canal-pedroregreso')+'). The machines are static. Their poses and dimensions are estimates.','',
        'Walk the [steps to the hillside workshop]('+view('street-canal-pedroumbral')+') and compare the [Bomberos shelter]('+view('street-canal-pedrobomberos')+') with the [Esclusas crossing]('+view('street-canal-pedroparadas')+'). The 15 workshop and storage outlines and the eight stop locations require further checks in [#1589](https://github.com/Rolilink/open-pty/issues/1589).','',
        '[Equipment](../../../models/skyline/pedroequipos.md) · [Crossings](../../../models/skyline/pedrovia.md) · [Stops](../../../models/skyline/pedroparadas.md) · [Halls](../../../models/skyline/pedronaves.md) · [Yards](../../../models/skyline/pedropatio.md) · [Open work](https://github.com/Rolilink/open-pty/issues/1584)','',
        '## Cocolí','',
        'See [three chambers and nine water-saving basins]('+view('Z3-cocolialcance')+'). Look down at the [gate pairs]('+view('Z3-cocolicierres')+'), then check both [the approach]('+view('street-canal-cocolipasarela')+') and [the return]('+view('street-canal-cocolisegunda')+'). The water stages illustrate a single estimated scene.','',
        'Follow [the bend]('+view('street-canal-cocolicurva')+') to [the service road]('+view('street-canal-cocolivias')+'). Look up from the [control room entrance]('+view('street-canal-cocolitorre-detail')+'). The [six halls]('+view('street-canal-cocolinaves')+') and [57 small workshops]('+view('street-canal-cocolitaller')+') need individual checks in [#1590](https://github.com/Rolilink/open-pty/issues/1590) and [#1586](https://github.com/Rolilink/open-pty/issues/1586).','',
        'Check the [six canopy piers]('+view('street-canal-cocoliborde')+') and the [south entrance]('+view('street-canal-cocoliborde-detail')+') against the slope. These five outer buildings are provisional in [#1595](https://github.com/Rolilink/open-pty/issues/1595).','',
        '[Chambers](../../../models/skyline/cocolicanal.md) · [Tower](../../../models/skyline/cocolitorre.md) · [Basins](../../../models/skyline/cocolipresas.md) · [Roads](../../../models/skyline/cocolivias.md) · [Halls](../../../models/skyline/cocolinaves.md) · [Workshops](../../../models/skyline/cocolitaller.md) · [Slope and canopy](../../../models/skyline/cocoliborde.md) · [Open work](https://github.com/Rolilink/open-pty/issues/1583)','',
        '## Miraflores from the water to the visitor terrace','',
        'Follow the [two lock lanes]('+view('Z3-miraplanta')+'). Inspect a [gate hinge]('+view('street-canal-mirabisagra-detail')+'), [locomotive]('+view('street-canal-riel-detail')+') and the [control house]('+view('street-canal-miraflores')+'). The water levels illustrate one possible scene.','',
        'From the [lower road]('+view('street-canal-miracalle')+'), cross the [median]('+view('Z3-miraisla')+') and look under the [cinema canopy]('+view('street-canal-miracine-detail')+'). Take the [covered stairs]('+view('street-canal-miraloma')+') to the [visitor doors]('+view('street-canal-mirador-detail')+'). The [eight service buildings]('+view('Z3-miracresta')+') are provisional. [Help check the individual roofs and entrances](https://github.com/Rolilink/open-pty/issues/1579).','',
        '[Chambers](../../../models/skyline/miracanal.md) · [Control house](../../../models/canal/miraflores.md) · [Visitor centre](../../../models/casco/mirador.md) · [Cinema](../../../models/skyline/miracine.md) · [Terrace](../../../models/skyline/miraloma.md) · [Stops and parking](../../../models/skyline/miracalle.md) · [Workshops](../../../models/skyline/mirataller.md) · [Open work](https://github.com/Rolilink/open-pty/issues/1578)',''
      ]:[]),
      ...(id==='E1'?[
        '## Paseo del Mar towers','',
        'At [Matisse]('+view('E1-matisse')+'), compare the [terraces]('+view('E1-matisse-terrazas')+') with the [wave screen]('+view('street-centro-matisse-sombra')+'). At [Regalia]('+view('E1-regalia')+'), look down at the [two roof heights]('+view('E1-regalia-remate')+') and up from the [entrance]('+view('street-centro-regalia-lado')+').','',
        '[Blender](../../../models/studies/paseotorres.blend) · [GLB](../../../models/studies/paseotorres.glb) · [14 Mapillary views](../../../evidence/studies/paseotorres.json) · [Contributors](../../../credits/changes/paseo-tower-relief.json)',''
      ]:[]),
      ...(id==='E1'?[
        '## Paseo del Mar','',
        'See [both spans]('+view('E1-paseomar')+') and [the river mouth]('+view('E1-paseomar-rio')+'). Follow the [inland sidewalk]('+view('E1-paseomar-ronda')+') or [the seaside walk]('+view('E1-paseomar-mar')+'). Compare the [concrete balusters]('+view('E1-paseomar-balaustres')+'), the [western crosswalk]('+view('street-centro-paseomar-detail')+') and the [gardens]('+view('street-centro-paseomar-bordes')+').','',
        '[Scene and reconstruction](../../../models/skyline/paseomar.md) · [25 Mapillary views](../../../models/skyline/paseomar.sources.json) · [Scene credit](https://rolilink.github.io/open-pty/contributors/#scene/paseomar)',''
      ]:[]),
      ...(id==='E1'?[
        '## Costa del Este','',
        'Start on Paseo del Mar with [Pearl]('+view('E1-pearl-este')+'), [the Zeus entrance]('+view('street-centro-torre-zeus-detail')+') and [the stepped balcony frames]('+view('street-centro-paseo-frames-detail')+').','',
        'Compare [Town Center from above]('+view('E1-town-center')+') with [the recessed bays]('+view('street-centro-town-center')+') and [the cinema wing]('+view('street-centro-town-center-detail')+'). Follow the street to [Pacífica Salud]('+view('street-centro-pacifica-este-detail')+'), [Atrio Mall]('+view('street-centro-atrio')+') and [Plaza 507]('+view('street-centro-plaza507-detail')+').','',
        '[Scope and Blender files](../../../BLOCKS.md#costa-del-este) · [Photo register](../../../evidence/blocks/costa-este.json) · [Houses and gardens]('+view('E1-jardines-este')+')',''
      ]:[]),
      ...(id==='C2'?[
        '## Coco del Mar','',
        '[Panamá Viejo to Atlapa · 27 street photos and a side trip](CINCUENTENARIO.md) · [Dovle Cincuentenario]('+view('C2-dovle-cincuentenario')+') · [Next]('+view('C2-next')+') · [Victory Wellness]('+view('street-centro-victory-wellness-detail')+') · [Vita]('+view('street-centro-vita-detail')+') · [Dovle Selva]('+view('C2-dovle-selva')+')','',
        '[Icon Tower]('+view('street-centro-icon-tower')+') · [Victory Sport]('+view('C2-victory-sport')+') · [Quartier and Panorama]('+view('C2-panorama')+') · [Twelve studies](../../../BLOCKS.md#coco-del-mar)',''
      ]:[]),
      ...(id==='C2'?[
        '## San Francisco district study','',
        '[Paitilla from above]('+view('C2-torres-sur')+') · [Torre Alamar at street level]('+view('street-centro-alamar-detail')+') · [Pacific Center]('+view('C2-pacific-center')+') · [Multiplaza screen]('+view('street-centro-multiplaza')+') · [Boca la Caja]('+view('C2-boca')+') · [Model library and sources](../../../BLOCKS.md#san-francisco)',''
      ]:[]),
      ...(id==='C1'?[
        '## Calidonia blocks','',
        '[Aerial view]('+view('C1-alturas')+') · [Medallón gallery]('+view('street-centro-medallon')+') · [Green corner]('+view('street-centro-calidonia-color')+') · [Sources and coverage](../../../BLOCKS.md#calidonia-and-bella-vista)',''
      ]:[]),
      ...(id==='C1'?[
        '## Avenida Central and Plaza 5 de Mayo on foot','',
        'Start on [the raised sidewalk]('+view('street-centro-calidoniacentral')+') of Avenida Central. Pass [the checkered tiles]('+view('street-centro-calidoniacentral-detail')+'), [the gridded offices]('+view('street-centro-calidoniafrentes')+') and [the gilded screens]('+view('street-centro-calidoniafrentes-detail')+'). Reach the market at [the blue balconies]('+view('street-centro-calidonialocales')+') and [the coloured fence]('+view('street-centro-calidoniacentralcerca')+').','',
        'At Plaza 5 de Mayo, see [the wall and trees]('+view('street-centro-cincodemayo')+'), [the reliefs]('+view('street-centro-cincodemayo-detail')+'), [the underside of the viaduct]('+view('street-centro-viaductocinco')+') and [the National Assembly]('+view('street-centro-cincodemayofrentes')+').','',
        'Sources and estimates: [Avenida Central](../../../models/skyline/calidoniacentral.md) · [its fronts](../../../models/skyline/calidoniafrentes.md) · [more fronts](../../../models/skyline/calidonialocales.md) · [Plaza 5 de Mayo](../../../models/skyline/cincodemayo.md) · [National Assembly](../../../models/skyline/cincodemayofrentes.md) · [the viaduct](../../../models/skyline/viaductocinco.md)',''
      ]:[]),
      ...(id==='C2'?[
        '## Vía Argentina and Calle Uruguay on foot','',
        'Start on [the coloured concrete strips]('+view('street-centro-argentina')+') of Vía Argentina. Stop at [the star plaza]('+view('street-centro-argentina-detail')+'), [a flush crossing]('+view('street-centro-argentinacruce')+') and [the heliconia bed]('+view('street-centro-argentinaparque')+'). Compare the [south fronts]('+view('street-centro-argentinafrentes')+') with [the fronts toward Vía España]('+view('street-centro-argentinaeste')+').','',
        'Step into Parque Andrés Bello at [the esplanade]('+view('street-centro-andresbello')+'). Continue to [the canopies]('+view('street-centro-andresbello-detail')+'), [the fountain]('+view('street-centro-andresbellofuente')+') and [the court]('+view('street-centro-andresbellocancha')+').','',
        'In Bella Vista, see [Calle Uruguay at Calle 48]('+view('street-centro-uruguay')+'), [the striped pavers and heliconias]('+view('street-centro-uruguay-detail')+'), [the slot drain on Calle 49]('+view('street-centro-uruguaydesague')+'), [the timber corner]('+view('street-centro-uruguayfrentes')+') and [the towers on Calles 47 to 49]('+view('street-centro-uruguayeste')+').','',
        'Sources and estimates: [Vía Argentina](../../../models/skyline/argentina.md) · [its fronts](../../../models/skyline/argentinafrentes.md) · [more fronts](../../../models/skyline/argentinaeste.md) · [Parque Andrés Bello](../../../models/skyline/andresbello.md) · [Calle Uruguay](../../../models/skyline/uruguay.md) · [its fronts](../../../models/skyline/uruguayfrentes.md) · [Calles 47 to 49](../../../models/skyline/uruguayeste.md)',''
      ]:[]),
      ...(id==='C2'?[
        '## Calle 50 and the high-rises','',
        'Walk Calle 50 from [the yellow dividers]('+view('street-centro-callecincuenta')+') to [the worn crossing]('+view('street-centro-callecincuenta-detail')+') and [the shade trees]('+view('street-centro-callecincuentaarboles')+'). Look up at [the gold seam]('+view('street-centro-cincuentaoeste')+'), [the rounded bands]('+view('street-centro-cincuentaoeste-detail')+'), [the arched window]('+view('street-centro-cincuentaeste')+'), [the black podium]('+view('street-centro-cincuentatorres')+') and [the corner of towers]('+view('street-centro-cincuentalocales-detail')+').','',
        'Turn into Calle Aquilino de la Guardia at [the round planters]('+view('street-centro-aquilinomaceteros')+') and follow [the checkered sidewalk]('+view('street-centro-aquilino-detail')+') to [the whitewashed tree]('+view('street-centro-aquilinoarboles')+') on Calle 47. In Obarrio, see [the Soho terraces]('+view('street-centro-obarriolocales')+') under three towers, [the paving on Avenida Nicanor de Obarrio]('+view('street-centro-sohocalles')+') and [the mall corner on Calle 54]('+view('street-centro-sohocallesesquina')+'). Near Calle Aquilino, look up at [Torre Banco General]('+view('street-centro-aquilinotorres')+'), [The Seawaves]('+view('street-centro-aquilinotorres-detail')+') and [the Hyatt]('+view('street-centro-aquilinotorreshyatt')+'). Toward the bay, compare [the stacked balconies]('+view('street-centro-uruguaytorres')+'), [the yellow apartments]('+view('street-centro-uruguaylocales')+') and [the stepped tower]('+view('street-centro-bellavistatorres')+'). In El Cangrejo, see [the waving balconies]('+view('street-centro-cangrejotorres')+') and [the yellow terrace]('+view('street-centro-argentinalocales')+').','',
        'Sources and estimates: [Calle 50](../../../models/skyline/callecincuenta.md) · [west towers](../../../models/skyline/cincuentaoeste.md) · [east fronts](../../../models/skyline/cincuentaeste.md) · [more towers](../../../models/skyline/cincuentatorres.md) · [Soho](../../../models/skyline/obarriolocales.md) · [Soho streets](../../../models/skyline/sohocalles.md) · [Aquilino towers](../../../models/skyline/aquilinotorres.md) · [Calle 47 and Aquilino](../../../models/skyline/aquilino.md) · [smaller buildings](../../../models/skyline/cincuentalocales.md) · [Calle Uruguay towers](../../../models/skyline/uruguaytorres.md) · [Calle Uruguay fronts](../../../models/skyline/uruguaylocales.md) · [towers toward the bay](../../../models/skyline/bellavistatorres.md) · [El Cangrejo towers](../../../models/skyline/cangrejotorres.md) · [Vía Argentina fronts](../../../models/skyline/argentinalocales.md)',''
      ]:[]),
      ...(id==='C2'?[
        '## More high-rises and Calle 52','',
        'Near Avenida Balboa, look up at [Costanera]('+view('street-centro-balboaaltas')+'), [The Palace]('+view('street-centro-balboaaltas-detail')+'), [Blue Park and Prestige]('+view('street-centro-balboaaltasbluepark')+') and [Dynasty Residences]('+view('street-centro-balboaaltasdynasty')+'). In Punta Paitilla, start at [Bayshore]('+view('street-centro-paitillaaltas')+'), then see [the turquoise tower]('+view('street-centro-paitillaaltas-detail')+'), [the curved towers]('+view('street-centro-paitillaaltascurvas')+') and [the stepped front]('+view('street-centro-paitillaaltasescalonado')+').','',
        'In western El Cangrejo, see [Van Gogh]('+view('street-centro-cangrejooeste')+') on Vía Argentina, [Miró and Vitro Loft]('+view('street-centro-cangrejooeste-detail')+') and [the curved podium of Del Caribe]('+view('street-centro-cangrejooestecaribe')+'). Walk Calle 52 from [the Hyatt]('+view('street-centro-calledos')+') past [the rubble wall]('+view('street-centro-calledos-detail')+') to Calle Aquilino, and return along [Avenida 3 A Sur]('+view('street-centro-calledosavenida')+').','',
        'Sources and estimates: [Avenida Balboa towers](../../../models/skyline/balboaaltas.md) · [Punta Paitilla towers](../../../models/skyline/paitillaaltas.md) · [western El Cangrejo](../../../models/skyline/cangrejooeste.md) · [Calle 52](../../../models/skyline/calledos.md)','',
        '### Western Bella Vista, El Cangrejo and the bay','',
        'In western Bella Vista, see [Signature Point]('+view('street-centro-bellavistaaltas')+'), [Creta Palace and El Alcázar]('+view('street-centro-bellavistaaltas-detail')+'), [Azurre 42]('+view('street-centro-bellavistaaltasazurre')+') and [Bella Vista Gardens]('+view('street-centro-bellavistaaltasgardens')+'). In El Cangrejo, start at [the podium of P.H. Marquis]('+view('street-centro-cangrejoaltas')+'), then see [Sky Swiss and Aurora]('+view('street-centro-cangrejoaltasswiss')+').','',
        'In western Punta Paitilla, walk [Calle Roberto Lewis]('+view('street-centro-paitillasurlewis')+') past Regent, Crillón and Maresias, and compare [the two round towers]('+view('street-centro-paitillasurredondas')+').','',
        'Sources and estimates: [western Bella Vista](../../../models/skyline/bellavistaaltas.md) · [El Cangrejo towers](../../../models/skyline/cangrejoaltas.md) · [western Punta Paitilla](../../../models/skyline/paitillasur.md)','',
        '### Upper Vía Argentina','',
        'Walk Vía Argentina past [Torre El Cangrejo and Argentina Tower]('+view('street-centro-cangrejonorteargentina')+') to [the curved podium of Cristal Park]('+view('street-centro-cangrejonorte-detail')+'). Look back for [Terrazas and the tiled spires]('+view('street-centro-cangrejonorteterrazas')+'), and see [Mont Royale and Astoria]('+view('street-centro-cangrejonorte')+') from the west.','',
        'Sources and estimates: [upper Vía Argentina](../../../models/skyline/cangrejonorte.md)','',
        '### La Cresta and Calle 44','',
        'See [the entrance of El Botánico]('+view('street-centro-crestaaltas')+') and [its planted garage]('+view('street-centro-crestaaltas-detail')+'), then [P.H. Miranda]('+view('street-centro-crestaaltasmiranda')+'), [Lemon Tower]('+view('street-centro-crestaaltaslemon')+'), [44 & Park]('+view('street-centro-crestaaltaspark')+') and [P.H. Republic]('+view('street-centro-crestaaltasrepublic')+').','',
        'Sources and estimates: [La Cresta](../../../models/skyline/crestaaltas.md)','',
        '### Avenida Federico Boyd','',
        'Walk north from [the crossing by Avenida Balboa]('+view('street-centro-federicoboydbalboa')+'), past [the blue wall at Calle 48]('+view('street-centro-federicoboydazul')+') and [the black stone wall and railings]('+view('street-centro-federicoboyd')+'), to [the stone retaining wall]('+view('street-centro-federicoboydmuro')+'). Continue by [the red brick court]('+view('street-centro-federicoboyd-detail')+') to [the bust at Calle 50]('+view('street-centro-federicoboydbusto')+'), follow [the trees and grass strip]('+view('street-centro-federicoboydarboles')+') past Calle 51, and end at [the obelisk by Vía España]('+view('street-centro-federicoboydobelisco')+').','',
        'Sources and estimates: [Avenida Federico Boyd](../../../models/skyline/federicoboyd.md)','',
        '### Obarrio','',
        'Start across from [the round tower and Edificio Central]('+view('street-centro-obarrioaltas')+'). The map has no outline for the round tower, so its position and size are estimates. Then see [the portico of Panama Business Tower]('+view('street-centro-obarrioaltasbusiness')+'), [Fortune Plaza]('+view('street-centro-obarrioaltasfortune')+') and [both towers together]('+view('street-centro-obarrioaltastorres')+').','',
        'Walk Avenida Samuel Lewis from [the corner of Avenida 3 A Sur]('+view('street-centro-samuellewis')+'), past [the forecourt with the yellow pole guard]('+view('street-centro-samuellewis-detail')+') and [the church gates]('+view('street-centro-samuellewisiglesia')+'), to [the brick paving by Calle 54 Este]('+view('street-centro-samuellewisadoquines')+') and [the flowering shrubs]('+view('street-centro-samuellewisflores')+').','',
        'Stand before the [Santuario Nacional]('+view('street-centro-santuarionacional')+') and look up at [its portal and shell balcony]('+view('street-centro-santuarionacional-detail')+'). Then see [the nave and apse]('+view('street-centro-santuarionacionalnave')+') and [the convent wing]('+view('street-centro-santuarionacionalconvento')+').','',
        'Walk Calle José de la Cruz Herrera from [the grass strip by Calle 50]('+view('street-centro-cruzherreragrama')+'), past [the garden with palms]('+view('street-centro-cruzherrerajardin')+') and [the blue wall]('+view('street-centro-cruzherrera')+'), to [the iron fence of the church]('+view('street-centro-cruzherrera-detail')+').','',
        'North of the avenue, look up at [the Banco Aliado tower]('+view('street-centro-samuelnorte')+'), then see [Plaza 54]('+view('street-centro-samuelnorte-detail')+'), [Plaza Obarrio]('+view('street-centro-samuelnorteobarrio')+'), [Tesoros de Panamá]('+view('street-centro-samuelnortetesoros')+') and [Plaza Isora]('+view('street-centro-samuelnorteisora')+').','',
        'South of the avenue, see [P.H. Omega]('+view('street-centro-samuelsur')+') with [Torre Generali]('+view('street-centro-samuelsur-detail')+'), [the corner of AFRA]('+view('street-centro-samuelsurafra')+'), [Plaza Globus]('+view('street-centro-samuelsurglobus')+') and [the western towers]('+view('street-centro-samuelsuroeste')+').','',
        'Sources and estimates: [Obarrio towers](../../../models/skyline/obarrioaltas.md) · [Avenida Samuel Lewis](../../../models/skyline/samuellewis.md) · [Santuario Nacional](../../../models/skyline/santuarionacional.md) · [north side of Samuel Lewis](../../../models/skyline/samuelnorte.md) · [south side of Samuel Lewis](../../../models/skyline/samuelsur.md) · [Calle José de la Cruz Herrera](../../../models/skyline/cruzherrera.md)','',
        'In Punta Paitilla, walk [the round entrance on Calle Winston Churchill]('+view('street-centro-paitillacalles')+'), then [the palms of the loop]('+view('street-centro-paitillacalles-detail')+'), [the white planter and its sidewalks]('+view('street-centro-paitillacallesjardinera')+') and [the climb of Calle Roberto Lewis]('+view('street-centro-paitillacalleslewis')+'). Photos and building outlines disagree by up to 15 m around the loop, so sidewalk widths are estimates.','',
        'Sources and estimates: [Punta Paitilla streets](../../../models/skyline/paitillacalles.md)','',
        'On Vía España, see [Metropolis and Centrum]('+view('street-centro-viaespanaaltas')+'), [the glass front of Centrum and the ribbed deck]('+view('street-centro-viaespanaaltas-detail')+'), [Hilton Garden Inn]('+view('street-centro-viaespanaaltashotel')+') with [its porch and garden]('+view('street-centro-viaespanaaltasporche')+'), and [Molon Tower]('+view('street-centro-viaespanaaltasmolon')+').','',
        'Sources and estimates: [Vía España towers](../../../models/skyline/viaespanaaltas.md)','',
        'In Marbella, look up at [Ultramar Plaza]('+view('street-centro-marbellaaltas')+') and its two balcony bays, then see [Royal Center]('+view('street-centro-marbellaaltas-detail')+'), [Solimar]('+view('street-centro-marbellaaltassolimar')+'), [Alfil]('+view('street-centro-marbellaaltasalfil')+') and [Vista Bella Plaza]('+view('street-centro-marbellaaltasvista')+'). The parking podium of Vista Bella Plaza has no outline in the map, so its plan is an estimate.','',
        'Sources and estimates: [Marbella towers](../../../models/skyline/marbellaaltas.md)','',
        '### Western Avenida Argentina','',
        'Start at [the striped crossing of Calle Motta]('+view('street-centro-argentinaoeste')+') and follow [the path and garden of the median]('+view('street-centro-argentinaoeste-detail')+'). Compare [the bollards and block sidewalks]('+view('street-centro-argentinaoestebolardos')+'), cross at [Calle 49B Oeste]('+view('street-centro-argentinaoestefranjas')+'), and continue along [the median by the hotel]('+view('street-centro-argentinaoestemediana')+') to [the royal palms]('+view('street-centro-argentinaoestepalmas')+'). West of Avenida 49A the only close photos are from 2015, so that part is simpler.','',
        'Beside the avenue, look up at [Edificio Vía Argentina]('+view('street-centro-argentinaaltas')+'), then see [the corner balconies of Edificio 71 and the glass-cornered tower]('+view('street-centro-argentinaaltas-detail')+'). From the west, compare [Dali and Atrium]('+view('street-centro-argentinaaltasdali')+') with [Vita Bella]('+view('street-centro-argentinaaltasvita')+').','',
        'Sources and estimates: [western Avenida Argentina](../../../models/skyline/argentinaoeste.md) · [its towers](../../../models/skyline/argentinaaltas.md)',''
      ]:[]),
      ...(id==='C2'?[
        '## Bella Vista blocks','',
        '[From above]('+view('C2-trama')+') · [El Cangrejo balconies]('+view('street-centro-mariadelcarmen')+') · [Commercial corner]('+view('street-centro-comercios')+') · [Sources and coverage](../../../BLOCKS.md#calidonia-and-bella-vista)',''
      ]:[]),
      ...(id==='C1'?[
        '## Along the park','',
        '[Fish market]('+view('street-cinta-puerto-detail')+') · [Fishing wharf]('+view('street-cinta-puerto')+') · [Yacht club]('+view('street-cinta-yates-detail')+')','',
        '[Courts]('+view('street-cinta-canchas')+') · [Miramar]('+view('street-cinta-miramar')+') · [Marbella footbridge]('+view('street-cinta-marbella-detail')+') · [Plaza de la Democracia]('+view('C1-cintaplaza')+')','',
        '[Western end at Avenida Central](../../casco-antiguo/H4/) · [Curved bank frontage]('+view('street-centro-bancocentral')+')','',
        '[Edificio La Abeja]('+view('C1-abeja')+') · [Hospital colonnade]('+view('street-centro-abeja-detail')+') · [Photos and field notes](../../../STREETS.md#edificio-la-abeja)','',
        '[Bayfront court]('+view('C1-bayfront')+') · [Grandbay approach]('+view('street-centro-grandbay')+') · [Tower plans and reference photos](../../../models/skyline/bayfront.md)','',
        '[Marbella shops from above]('+view('C1-baymall')+') · [Arcade at street level]('+view('street-centro-baymall')+') · [Street survey](../../../STREETS.md)','',
        '[Decapolis Hotel Panama City]('+view('C1-decapolis')+') · [Street view]('+view('street-centro-decapolis')+') · [Detail]('+view('street-centro-decapolis-detail')+') · [Model and estimates](../../../models/skyline/decapolis.md)','',
        '[Hotel Las Américas Golden Tower Panamá]('+view('C1-goldentower')+') · [Street view]('+view('street-centro-goldentower')+') · [Detail]('+view('street-centro-goldentower-detail')+') · [Model and estimates](../../../models/skyline/goldentower.md)','',
        '[Plaza Paitilla]('+view('C1-plazapaitilla')+') · [Street view]('+view('street-centro-plazapaitilla')+') · [Detail]('+view('street-centro-plazapaitilla-detail')+') · [Model and estimates](../../../models/skyline/plazapaitilla.md)','',
        '[Plaza Paitilla · edificio norte]('+view('C1-paitillanorte')+') · [Street view]('+view('street-centro-paitillanorte')+') · [Detail]('+view('street-centro-paitillanorte-detail')+') · [Model and estimates](../../../models/skyline/paitillanorte.md)','',
        '[PH Bahía Balboa]('+view('C1-bahiabalboa')+') · [From the viaduct]('+view('C1-bahia-elevado')+') · [Frontage](https://rolilink.github.io/open-pty/map/#street-centro-bahiabalboa-detail) · [Model and estimates](../../../models/skyline/bahiabalboa.md)','',
        '[Park guide and Blender files](../../../models/skyline/cinta_east.md) · [Contributors and reference photos](https://rolilink.github.io/open-pty/contributors/#scene/cintacanchas)',''
      ]:[]),
      ...(id==='Z1'?[
        '## Perico and Flamenco','',
        '[35 provisional outlines]('+view('Z1-calislas')+') · [Look along the street]('+view('street-centro-calislas1')+') · [Area photos](../../../evidence/blocks/perico-flamenco.json) · [Review #1610](https://github.com/Rolilink/open-pty/issues/1610)','',
        'Corrugated halls, open shelters and marina awnings. [Modeling notes](../../../BLOCKS.md#canal-approaches-and-el-chorrillo)',''
      ]:[]),
      ...(id==='H4'?[
        '## El Chorrillo','',
        '[428 provisional outlines]('+view('H4-calchorrillo')+') · [Look along the street]('+view('street-centro-calchorrillo1')+') · [Area photos](../../../evidence/blocks/el-chorrillo.json) · [Review #1609](https://github.com/Rolilink/open-pty/issues/1609)','',
        'Painted apartment galleries, projecting bays and breeze blocks. [Modeling notes](../../../BLOCKS.md#canal-approaches-and-el-chorrillo)',''
      ]:[]),
      ...(id==='Z1'?[
        '## Balboa and the port','',
        '[863 provisional outlines]('+view('Z1-calpuerto')+') · [Look along the street]('+view('street-centro-calpuerto1')+') · [Area photos](../../../evidence/blocks/balboa-puerto.json) · [Review #1612](https://github.com/Rolilink/open-pty/issues/1612)','',
        'Civic arcades, porches, hangars and industrial sheds. [Modeling notes](../../../BLOCKS.md#canal-approaches-and-el-chorrillo)',''
      ]:[]),
      ...(id==='Z3'?[
        '## Canal banks','',
        '[282 provisional outlines]('+view('Z3-calriberas')+') · [Look along the street]('+view('street-centro-calriberas1')+') · [Area photos](../../../evidence/blocks/riberas.json) · [Review #1611](https://github.com/Rolilink/open-pty/issues/1611)','',
        'Separate low service buildings from neighboring homes. [Modeling notes](../../../BLOCKS.md#canal-approaches-and-el-chorrillo)',''
      ]:[]),
      ...(id==='Z1'?[
        '## Amador mainland','',
        '[40 provisional outlines]('+view('Z1-calamador')+') · [Look along the street]('+view('street-centro-calamador1')+') · [Area photos](../../../evidence/blocks/amador-sur.json) · [Review #1610](https://github.com/Rolilink/open-pty/issues/1610)','',
        'Service bays, broad roofs and traces of former buildings. [Modeling notes](../../../BLOCKS.md#canal-approaches-and-el-chorrillo)',''
      ]:[]),
      ...(id==='Z4'?[
        '## Southern approach to Gamboa','',
        '[86 provisional outlines]('+view('Z4-calgamboa')+') · [Look along the street]('+view('street-centro-calgamboa1')+') · [Area photos](../../../evidence/blocks/gamboa-sur.json) · [Review #1613](https://github.com/Rolilink/open-pty/issues/1613)','',
        'Low eaves, shade and setbacks. Building uses remain unknown. [Modeling notes](../../../BLOCKS.md#canal-approaches-and-el-chorrillo)',''
      ]:[]),
      ...(id==='H1'?[
        '## Plaza de la Independencia','',
        'Start [above the cathedral]('+view('H1-cascocatedral')+'). Look up at [the doors]('+view('street-centro-cascoumbral')+') and walk back through [the square]('+view('street-centro-cascoplaza')+').','',
        '[Cathedral model](../../../models/skyline/cascocatedral.md) · [Plaza and bandstand](../../../models/skyline/cascoplaza.md) · [431 provisional buildings]('+view('H1-felipebarrio')+') · [Review #1598](https://github.com/Rolilink/open-pty/issues/1598)',''
      ]:[]),
      ...(id==='H4'?[
        '## Santa Ana on foot','',
        'Explore La Peatonal [from above]('+view('H4-peatonal')+'), [along Avenida Central]('+view('street-centro-peatonal')+') or [beside a planter]('+view('street-centro-peatonal-detail')+').',
        'The [street study](../../../models/skyline/peatonal.md) covers ten pedestrian ways. The paving pattern and six furniture groups are estimates. [Check the missing sections in #1599](https://github.com/Rolilink/open-pty/issues/1599).','',
        'Compare [the street network]('+view('H4-santabarrio')+') with [the blocks around Avenida Central]('+view('H4-santacalles')+'). The 860 provisional buildings use [neighborhood references](../../../evidence/blocks/santa-ana.json). [Pick a frontage in #1599](https://github.com/Rolilink/open-pty/issues/1599).',''
      ]:[]),
      ...(id==='Z3'?[
        '## Ciudad del Saber','',
        'Follow the [campus approach]('+view('street-centro-saberverde')+') to [the crossings]('+view('street-centro-saberverde-detail')+'). The [landscape sample](../../../models/skyline/saberverde.md) sits among [253 provisional buildings]('+view('Z3-saberbarrio')+'). [Check one entrance in #1600](https://github.com/Rolilink/open-pty/issues/1600).',''
      ]:[]),
      ...(id==='E1'?[
        '## Santa María','',
        'Compare [the district sample]('+view('E1-mariabarrio')+') with [the boulevard]('+view('street-centro-mariaverde')+'). The [planting guide](../../../models/skyline/mariaverde.md) distinguishes estimated verges from the road geometry. [Review the 365 provisional buildings in #1601](https://github.com/Rolilink/open-pty/issues/1601).',''
      ]:[]),
      ...(id==='H4'?[
        '## Avenida Central and Balboa','',
        '[Banco Nacional from above]('+view('H4-bancocentral')+') · [Street view]('+view('street-centro-bancocentral')+') · [Doors and canopy]('+view('street-centro-bancocentral-detail')+')','',
        '[Historical photos and model notes](../../../STREETS.md#banco-nacional-on-avenida-central) · [Contribution record](https://rolilink.github.io/open-pty/contributors/#district/w385160877)','',
        '[Kodak from above]('+view('H4-kodak')+') · [Street view]('+view('street-centro-kodak')+') · [Vendela courtyard]('+view('H4-vendela')+') · [Plaza La Central]('+view('street-centro-plazacentral-detail')+')','',
        '[Textura corner]('+view('street-centro-textura-detail')+') · [Photo record](https://rolilink.github.io/open-pty/contributors/#district/w385158354) · [Pantera]('+view('street-centro-pantera')+') · [Apartments]('+view('street-centro-centralapart')+') · [Chichi]('+view('street-centro-chichi')+') · [Plaza Lulu]('+view('street-centro-plazalulu')+') · [Building notes](../../../STREETS.md#commercial-rows-in-santa-ana)','',
        '[Quick models and limitations](../../../STREETS.md#commercial-rows-in-santa-ana) · [Area photos](https://rolilink.github.io/open-pty/contributors/#district/r18226470)','',
        '[Las Gemelas 1]('+view('H4-gemelas')+') · [Balconies from the street]('+view('street-centro-gemelas')+') · [Costa Sur]('+view('H4-costasur')+') · [Two stepped roofs](../../../STREETS.md#las-gemelas-1-and-costa-sur) · [Las Gemelas references](https://rolilink.github.io/open-pty/contributors/#district/w1050667713) · [Costa Sur references](https://rolilink.github.io/open-pty/contributors/#district/w385158350)',''
      ]:[]),
      ...(id==='C2'?[
        '## Western Calle 50','',
        '[Arti Muebles from above]('+view('C2-artimuebles')+') · [P.H. Koroni 23 at street level]('+view('street-centro-koroni')+') · [Fundación Gabriel Lewis Galindo]('+view('C2-galindo')+') · [Pedrechi corner]('+view('street-centro-pedrechi')+') · [Pacifico stair]('+view('street-centro-pacificocalle-detail')+') · [Photo record](https://rolilink.github.io/open-pty/contributors/#district/w383809412) · [Models and estimates](../../../STREETS.md#western-calle-50)',''
      ]:[]),
      ...(id==='C2'?[
        '## Central Calle 50','',
        '[Galería 50]('+view('C2-galeriacincuenta')+') · [Grupo Tova]('+view('street-centro-grupotova-detail')+') · [Madison 50 from above]('+view('C2-madison')+') · [Banco Pichincha at street level]('+view('street-centro-pichincha')+') · [Side screen]('+view('street-centro-pichincha-detail')+') · [Photo record](https://rolilink.github.io/open-pty/contributors/#district/w383673789) · [Models and estimates](../../../STREETS.md#central-calle-50)',''
      ]:[]),
      ...(id==='C2'?[
        '## F&F Tower','',
        '[Calle 50 skyline]('+view('C2-ffbella')+') · [Rotating floors from below]('+view('street-centro-ffbella')+') · [Drive and lobby]('+view('street-centro-ffbella-detail')+') · [Model notes](../../../models/skyline/ffbella.md) · [Photo record](https://rolilink.github.io/open-pty/contributors/#scene/ffbella)','',
        '## East of Obarrio','',
        '[Edificio Frontenac]('+view('C2-frontenac')+') · [Casa de Materiales at street level]('+view('street-centro-materiales')+') · [Church on Calle 50]('+view('C2-cincuentatemplo')+') · [West gallery]('+view('street-centro-cincuentatemplo')+') · [Photo record](https://rolilink.github.io/open-pty/contributors/#district/w1286594653) · [Models and estimates](../../../STREETS.md#east-of-obarrio)',''
      ]:[]),
      ...(id==='C2'?[
        '## Eastern Calle 50','',
        '[MultiBank 50 on Calle 50]('+view('street-centro-multibank')+') · [Covered side drive]('+view('street-centro-multibank-detail')+') · [Model notes](../../../STREETS.md#edificio-multibank-50) · [Six reference photos](https://rolilink.github.io/open-pty/contributors/#district/w1319998977)','',
        '[Edificio MultiBank 50]('+view('C2-multibank')+') · [Condominio Leda]('+view('street-centro-leda')+') · [P.H. Oldy]('+view('C2-oldy')+') · [Models and estimates](../../../STREETS.md#eastern-calle-50)',''
      ]:[]),
      ...(id==='C2'?[
        '## Punta Paitilla','',
        '[Calle Roberto Lewis]('+view('C2-terraras')+') · [Corner building at street level]('+view('street-centro-paitillaesquina')+') · [Looking back from the bay]('+view('C2-paitillaorilla')+') · [Models and estimates](../../../STREETS.md#punta-paitilla)',''
      ]:[]),
      ...(id==='C2'?[
        '## Ocean Reef','',
        '[P.H. Ocean 27 from above]('+view('C2-oceanveintisiete')+') · [Island street]('+view('street-centro-oceanveintisiete')+') · [Façade detail]('+view('street-centro-oceanveintisiete-detail')+') · [Sources and remaining work](../../../STREETS.md#ocean-reef)',''
      ]:[]),
      '## One task to try','',task,'',
      'Open the [directory](../../../research/) and choose a barrio or locality under the appropriate corregimiento above. Check the discussion and name one feature ID or stretch of street. You can also contribute an evidence check.','',
      '**Also in scope** — '+focus+'.','',
      '## Inspect the sample','',
      'The survey starts at ['+q.name+']('+view(id)+') ('+q.at.join(', ')+'). Its '+q.radius+' m sample covers just one part of the package. The camera above may show another location in the same area.','',
      '| Street view | OSM road | Camera bearing |','| --- | --- | --- |',
      ...q.streets.map((s,i)=>'| [View '+(i+1)+']('+view(id+'-'+(i+1))+') | [Way '+s.way+'](https://www.openstreetmap.org/way/'+s.way+') | '+s.bearing+'° |'),'',
      'Sample tiles from [inspections.json](../../../inspections.json) — '+q.tiles.map(t=>'`'+t+'`').join(', ')+'.','',
      'In your PR, write `Refs #` followed by the barrio issue number. Include the source revision, what changed, uncertainties and checks. Attach credited views for 3D work. Leave the issue open for anyone working on the next piece.','',
      credits+' [Attribution and reuse](../../../GUIDE.md#coverage-and-attribution).','',
      '[Next in this zone](../'+prev.id+'/)'])
  }
  page(root+'README.md',[
    '[All zones](../) · [Project](../../) · [How to contribute](../../CONTRIBUTING.md)','',
    '# '+z.name,'',z.intro,'',
    priority.summary,'',
    '[Modeling strategy](../../STRATEGY.md) · [Estrategia en español](../../docs/estrategia.md) · [Research map](../../research/field/maps/zones/'+z.epic+'.png)','',
    ...(cover?['[Explore in 3D]('+view(cover.camera)+') · '+clip(z)+' · [Download the MP4]('+media(z.slug+'.mp4')+')','',
      '['+shot(cover)+']('+tour(z)+')','',
      '## Featured views','',...z.details.map((d,i)=>'- '+clock(i*3)+' · ['+d.title+']('+view(d.camera)+') · [Work on '+d.id+']('+d.id+'/)'),'',
      ...scenes.filter(p=>p!==cover).flatMap(p=>[zoom(p),''])]:
      ['The survey map is available while detailed views are in progress. Open a folder for its starting location and street checks.','']),
    '## Pick a neighborhood','',
    epic(z)+' · [Find your barrio](../../research/)','','Each sample has two street views. Open the corresponding corregimiento and choose a barrio or locality under **Sub-issues**.','',
    '| Folder | A place to start | Corregimientos |','| --- | --- | --- |',...table,'',
    credits+' [Attribution and reuse](../../GUIDE.md#coverage-and-attribution).'])
}
assert.equal(ids.size,24)
assert.deepEqual([...ids].sort(),Object.keys(points).sort())
page('zones/README.md',[
  '# Pick a neighborhood','',
  '**Start with the [Canal and Amador](canal-y-oeste/).** Each area guide suggests a first walk. Use the [modeling strategy](../STRATEGY.md) or [estrategia en español](../docs/estrategia.md) to choose the level of detail. Check Metro entrances everywhere.','',
  'Detailed previews cover selected landmarks. All six zones are open to contributors. Choose a zone and select one barrio or locality in the [directory](../research/). The links below lead to the current 3D model, short tours and work in progress.','',
  '[Watch the project film]('+base+'#film) · [Full coverage plan](../NEIGHBORHOODS.md) · [Contribute](../CONTRIBUTING.md)','',
  '| Zone | View packages | Tour |','| --- | --- | --- |',
  ...zones.map(z=>'| ['+z.name+']('+z.slug+'/) · '+epic(z)+' | '+z.places.map(p=>'['+p.id+']('+z.slug+'/'+p.id+'/)').join(' · ')+' | '+clip(z)+' |'),'',
  'All building heights are in scope. The earlier Balboa, Calle 50, Paitilla and Ocean Reef studies kept a three-floor sample for comparison. Use the [district inventories](../BLOCKS.md) for current footprint coverage and mark unknown heights as estimates.','',
  '[Film guide and credits](FILM.md) · [How the public gallery is built](../site/)'])
page('zones/FILM.md',[
  '# '+film.title,'',
  filmLink+' · [Download 1080p]('+media('open-pty.mp4')+') · [Explore in 3D]('+view(film.scenes[0].camera)+')','',
  'The day starts on Paseo del Mar in Costa del Este. Follow a cyclist along Avenida Balboa, stop for a raspado in Plaza de Francia, then follow a ship through the Miraflores locks and beneath Puente de las Américas at sunset.','',
  plazaLink+' · [Download the short]('+media('plaza-de-francia.mp4')+') · [Explore the plaza in 3D]('+view(film.short.camera)+')','',
  '[![A frame from '+film.title+']('+media('film-cover.jpg')+')]('+base+'#film)','',
  '## Follow the film','',
  'Both films have music and sound effects throughout. The links open nearby views in the 3D map. The standalone short begins at '+runningTime(film.short.start)+' in the full film.','',
  '| Time | Picture and sound |','| --- | --- |',
  ...film.scenes.map(p=>'| ['+p.time+']('+view(p.camera)+') | '+(p.chapter?'**'+p.chapter+'** · ':'')+p.text+' |'),'',
  '## Model and film credits','',
  '- Open PTY contributors created the [Paseo del Mar crossing](../models/skyline/paseomar.md), [Vitri](../models/skyline/vitri.md), [Cinta Costera](../models/skyline/cinta_east.md), [Balboa skyline](../models/skyline/bicsa68.md) and [Miraflores locks](../models/skyline/miracanal.md). See the [model register](../models/native.json) and [layer licenses](../LICENSING.md) for individual credits and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) terms.',
  '- [Gilberto Ramos (cpu-16)](https://github.com/cpu-16) created the [Puente de las Américas model](../models/skyline/americas.md#terms) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Open PTY relit the model and added moving traffic, water, ships and port scenery. [His own film](https://github.com/Rolilink/open-pty/pull/532#issuecomment-8272757715) is a separate production.',
  '- [cababa’s Plaza de Francia and Las Bóvedas](https://github.com/Rolilink/open-pty/pull/104) supplies the ten connected Blender scenes. The [model notes](../models/casco/bovedas.md) describe the evidence, estimates and [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) grant for the original work.',
  '- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Plaza source records](../models/casco/plazafrancia.sources.json) · [Vaults and surroundings](../models/casco/bovedas.sources.json).',
  '- Open PTY rendered these scenes in Blender. The film adds illustrative façades, plants, people, vehicles, wildlife, materials, lighting and weather. Time is compressed during the lock cycle. Vessel movements, water levels and industrial activity are staged for the film. The 3D map and evidence records are unchanged.',
  '- The terrain uses the elevation grid and the island profiles use the N08 W080 cell from the [Open PTY terrain register](../public/relief/grid.json). See [terrain sources and terms](../TERRAIN.md#credits).',
  '- The '+vesselList+' are by tevy under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The film adds motion and wakes. The [asset list](../site/city-film.json) records the exact versions and file hashes.',
  '- The instrumental cumbia score, ambience and sound effects were created for these films with OpenAI Sound.', '',
  relief.credit, '', relief.disclaimer,'',
  '[Contribute to Casco Antiguo](casco-antiguo/H3/) · [Project credits](../GUIDE.md#coverage-and-attribution)'])
for(const [path,content] of pages){
  if(process.argv.includes('--write')){
    mkdirSync(path.slice(0,path.lastIndexOf('/')),{recursive:true})
    writeFileSync(path,content)
  }else assert.equal(read(path),content,'Stale gallery page '+path)
}
console.log('Checked',pages.size,'pages and',ids.size,'view packages across',directory.length,'corregimientos')
