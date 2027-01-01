// Navigation follows the public issue tree. Location clues never allocate buildings to a barrio.
function parentOf(){
 if(target.type==='area'){
  let n=+target.key;
  return n===132?null:n in zones?132:ownerOf(n)
 }
 return activeArea()||132
}
function currentIssue(){
 if(target.type==='place')return places[target.key]?.issue||places[target.key]?.parent;
 return activeArea()||132
}
function issueTools(){
 let n=currentIssue(),el=$('links');
 const meet=target.type==='place'&&!places[target.key]?.issue;
 el.innerHTML='<a class="primary" href="'+github(n)+'" rel="noopener noreferrer">'+SVG('outside')+esc(meet?info('Ver grupo','View parent'):info('Ver tarea','View issue'))+' #'+n+'</a>'+
   icon('chain','share',info('Compartir vista','Share view'))+icon('export','download',info('Descargar mapa o ficha','Download map or task'));
 let back=parentOf();
 $('breadcrumbs').innerHTML=(back?button('area',SVG('left')+esc(heading(back)),'',back):button('full',SVG('expand')+info('Ver las seis zonas','Fit all six zones')))+
   (back&&back!==132?button('home',SVG('mapicon')+info('Ciudad','City'),'smalltext'):'');
 $('handle').setAttribute('aria-label',info('Ampliar o reducir la ficha','Expand or minimize panel'));
 $('handle').setAttribute('aria-expanded',String($('inspector').classList.contains('open')))
}
function stack(rows){
 const total=rows.reduce((s,v)=>s+v[1],0);
 if(!total)return textP(info('Sin edificios en esta selección.','No buildings in this selection.'),'meta');
 return '<div class="stats" aria-hidden="true">'+rows.filter(v=>v[1]).map(v=>'<span style="--swatch:'+v[2]+';width:'+v[1]*100/total+'%;min-width:2px"></span>').join('')+'</div>'+
 rows.map(([s,n,c,k])=>button(k?'metric':'explain',swatch(c)+'<span class="copy">'+esc(s)+'</span><span class="n">'+fmt(n)+'</span>','row compact'+(k&&+k===stateFilter?' pressed':''),k||'')).join('')
}
function totals(t){
 const stats=view==='model'?[
   [info('Modelo detallado','Detailed model'),t.model4||0,stages[4]], [info('Pase rápido','Quick pass'),t.model3||0,stages[3]],
   [info('Volumen base','Base mass'),t.model1||0,stages[1]],[info('En espera','On hold'),t.model5||0,stages[5]],
   [info('Sin vínculo por ID','No ID match'),t.model0||0,stages[0]]
 ]:['height','levels','inferred','unresolved'].map((k,i)=>[labels()[i+1],t[k]||0,color[i+1],i+1]);
 let num=t.buildings||0;
 return '<div class="split"><h2>'+fmt(num)+' '+info('edificios','buildings')+'</h2>'+button('explain',SVG('info'),'','', 'aria-label="'+info('Criterios','Method')+'"')+'</div>'+
   stack(stats)+textP(view==='model'?info('Cruce por identificador de OpenStreetMap en la versión de trabajo. Un volumen base no cuenta como detalle.','Matched by OpenStreetMap ID to the project snapshot. Base masses are not counted as detail.'):
   info('Los pisos ayudan a estimar la altura. La fachada, el acceso y el techo necesitan sus propias pruebas.','Floor counts inform the height estimate. Façades, entrances and roofs need separate evidence.'),'meta')
}
function issueRow(k){
 const o=places[k];
 const bad=!o.anchor;
 return row('place',k,o.name,statusName(o.status)+(o.partial?info(' · Parcial',' · Partial'):''),o.issue?'#'+o.issue:'',swatch(bad?'#a44960':o.status==='OSM place outline'?'#006e5e':'#3976aa',bad?'ring':'circle'))
}
function areaRow(a){
 const n=a.id,t=a.totals,count=areaPlaces(n).length;
 return row('area',n,heading(n),fmt(count)+' '+info('lugares','places')+'  ·  '+fmt(t.buildings||0)+' '+info('edificios','buildings'),'#'+n,'<i class="flag" style="background:'+zones[a.epic||n]+'"></i>')
}
function statusName(key){
 return {'same-name feature':info('Lugar homónimo','Same-name feature'),'OSM place point':info('Punto en OSM','OSM place point'),
  'OSM place outline':info('Contorno en OSM','OSM place outline'),'gazetteer lead':info('Pista en GeoNames','GeoNames lead'),
  'unlocated':info('Por ubicar','Unlocated'),'name review':info('Nombre por verificar','Name to check'),
  'competing name matches':info('Varios homónimos','Several name matches'),
  'competing place matches':info('Varias ubicaciones','Multiple places'),
  'generic name':info('Nombre ambiguo','Ambiguous name')}[key]||key
}
function linkList(ids,max=8){
 return ids.slice(0,max).map(id=>{let f=byID.get(id);return f?row('feat',id,labelFor(f),id):btnRef(id)}).join('')
}
function fieldRow(r){
 const a=photo.index[r],f=byID.get(r);
 let s=a[2]?fmt(a[2])+' '+info('fotos','photos'):info('Sin imagen','No image');
 return row('feat',r,labelFor(f),s+'  ·  '+r,a[1]==='limited'?info('Parcial','Partial'):info('En pausa','Hold'),swatch(a[1]==='limited'?color[1]:color[4],a[1]==='limited'?'circle':'ring'))
}
function counts(t,n){
 let list=[['road','road'],['walk','walk'],['cycle','cycle'],['channel','water']];
 let out=dl(list.map(([k,f])=>[k==='channel'?info('Cauces','Watercourses'):namesFilter()[geo.filters.indexOf(f)],fmt((t['m_'+k]||0)/1000,1)+' km']));
 out+=textP(info('Se mide cada calzada por separado. Las etiquetas pueden coincidir.','Separate lengths for each carriageway. Categories can overlap.'),'meta');
 out+=geo.filters.map((k,i)=>button('filter',swatch('#15776b')+'<span class="copy">'+esc(namesFilter()[i])+'</span><span class="n">'+fmt(t['t_'+k]||0)+'</span>','row compact'+(filter===k?' pressed':''),k)).join('');
 return detail(info('Calles, transporte y entorno','Streets, transit and landscape'),out)+
 detail(info('Tareas de revisión','Review tasks'),dl([[info('Manzanas propuestas','Candidate blocks'),fmt(t.blocks||0)],
  [info('Cruces por revisar','Crossing checks'),fmt(t.conflicts||0)],[info('Posibles cubiertas','Possible roofs'),fmt(t.checks||0)],[info('Edificios con dato de techo','Buildings with roof cue'),fmt(t.roof||0)],
  [info('Con dato de fachada','With façade cue'),fmt(t.facade||0)]])+textP(info('Los datos de techo y fachada cuentan solo etiquetas específicas de OSM. Las posibles cubiertas pueden estar duplicadas.','Roof and façade counts use specific OSM tags only. Proposed roof checks may duplicate structures.'),'meta')+button('layers',info('Elegir capas','Choose layers')+SVG('layers'),'tour'))
}
function streetGroup(key){
 const src=extras.streets,code=src.byRef[key],g=src.groups[code];if(!g)return '';
 let s=textP(g.name+' · '+code+' · '+fmt(g.length,1)+' m · '+fmt(g.cuts)+info(' tramos',' segments'));
 s+=textP(info('Agrupación por nombre, modo y conexiones en OSM. El orden es geográfico. Comprueba sentidos y giros por separado.','Grouped by name, mode and OSM nodes. Geographic ordering. Check travel direction and turns separately.'),'meta');
 if(g.aliases.length)s+=textP(g.aliases.join(' · '),'meta');
 s+=dl([[info('Equipos','Teams'),g.teams.map(n=>'#'+n).join(', ')],[info('Cruces para revisar','Crossing checks'),fmt(g.crossings)],[info('Nudos laterales','Side connections'),fmt(g.sides)]]);
 let p=g.ways.indexOf(key),start=Math.max(0,Math.min(g.ways.length-11,p-5));
 for(let k of g.ways.slice(start,start+11)){
   let f=byID.get(k);if(!f)continue;
   s+=k===key?'<strong class="meta">'+esc(k+' · '+info('selección','selected'))+'</strong>':row('feat',k,k+' · '+heading(f[1]),latlon(f[2],f[3]))
 }
 if(g.ways.length>11)s+=textP(info('La ficha completa del paquete contiene todas las trazas.','All ways are listed in the offline kit.'),'meta');
 let others=(src.duplicates[code]||[]).filter(k=>k!==code);
 if(others.length)s+=textP(info('Con el mismo nombre en otra parte del mapa. Revisa antes de unir.','Same name elsewhere. Inspect before joining.'),'meta')+others.slice(0,7).map(k=>btnRef(src.groups[k].ways[0],k)).join(' ');
 return detail(info('Continuidad de calle','Street continuity')+' · '+fmt(g.ways.length)+' '+info('trazas','ways'),s)
}
function parkList(ids,owner){
 const g=extras.green,trees=g.trees[owner]||[];
 if(!ids.length&&!trees.length)return '';
 let out='';
 if(ids.length){
  let s=textP(info('Registro municipal de 2022. El nombre y el corregimiento sirven para comparar. Verifica la posición, los senderos y el acceso. No se asignó ningún punto a partir del listado.','2022 municipal register. Names and corregimientos are leads. Confirm positions, paths and entrances. No points assigned from the list.'),'meta');
  for(let key of ids){
    const v=g.parks[key];
    s+='<div class="parkrow"><span class="meta">'+esc(key+' · '+v.area)+'</span>'+esc(v.title||info('Sin nombre','Unnamed'));
    if(v.osm.length)s+=textP(info('Comparar el nombre en OSM','Check this OSM name'),'meta')+v.osm.map(p=>btnRef(p.ref,p.name+' · '+p.ref)).join(' ');
    for(let k of v.places){const p=places[k];if(p)s+=button('place',esc(p.name),'chip',k)}
    s+='</div>'
  }
  out+=detail(info('Parques municipales · 2022','Municipal parks · 2022')+' · '+fmt(ids.length),s+link(g.sources[0].url,'Municipio de Panamá · CC0 ↗'))
 }
 if(trees.length){
   let s=textP(info('Jornadas de octubre a diciembre de 2025. Comprueba cuántos ejemplares crecieron y su ubicación antes de modelarlos.','October–December 2025 planting activities. Confirm survival and location before modeling.'),'meta');
   for(let c of trees){
     const v=g.plant[c];
     s+='<div class="parkrow"><strong>'+esc(v.area)+'</strong>'+textP(v.day+' · '+fmt(v.quantity)+info(' plantones',' seedlings'),'meta')+textP(Object.entries(v.species).map(([s,n])=>s+' '+fmt(n)).join(' · '))+'</div>'
   }
   out+=detail(info('Plantaciones registradas','Planting records')+' · '+fmt(trees.length),s+link(g.sources[1].url,'Municipio de Panamá · CC0 ↗'))
 }
 return out
}
function areaBody(n){
 let a=areas[n],t=a.totals,root=n===132,zone=n in zones,kids=areaPlaces(n),direct=kids.filter(k=>places[k].anchor);
 const groups=root?regionIDs.map(i=>areas[i]):zone?areaList(n):[];
 const shot=nearPhotos.map(i=>all[i][0]).filter(r=>areaMatches(photo.index[r][0],n));
 let out='<h1>'+esc(heading(n))+'</h1>';
 if(root){
  out+=textP(info('6 zonas, 37 corregimientos y 1,394 barrios y localidades.','6 zones, 37 corregimientos and 1,394 neighborhoods and localities.'),'summary');
 }else{
  out+=textP((zone?info('Zona','Zone'):info('Corregimiento','Corregimiento'))+' #'+n+'  ·  '+fmt(a.km,2)+' km²','meta');
  out+=textP(fmt(kids.length)+info(' tareas de ubicación. ',' place tasks. ')+fmt(direct.length)+info(' tienen una pista de ubicación.',' have a location lead.'),'summary')
 }
 if(guide.control?.[n])out+=censusRow(guide.control[n]);
 if(!root&&!zone&&guide.goals[n])out+=detail(info('Prioridad de la zona · EN','Local priority'),textP(guide.goals[n]));
 if(view==='relief'||view==='grade'){
    out+=subhead(view==='relief'?info('Superficie satelital','Satellite surface'):info('Terreno del modelo','Model ground'))+
     textP(view==='relief'?info('La superficie incluye copas y edificios. Selecciona una calle para ver su perfil.','Surface heights include trees and buildings. Choose a street to inspect the profile.'):
       info('El terreno es una estimación antes de los ajustes locales. El sector gris al norte está fuera de la malla 3D.','Ground estimates precede local adjustments. The grey area in the north is beyond the current 3D mesh.'))+
     button('compare',SVG('layers')+info('Cambiar de superficie','Switch elevation layers'),'tour')
 }else if(axis!=='mass')out+=axisCover(n);
 else out+=totals(t);
 if(groups.length){
  out+=subhead(root?info('Explora las zonas','Browse by zone'):info('Corregimientos','Corregimientos'))+groups.map(areaRow).join('')
 }else{
  out+='<div class="split"><h2>'+info('Barrios y localidades','Neighborhoods and places')+'</h2>'+button('pick',info('Buscar','Find'),'','')+'</div>';
  out+=kids.map(issueRow).join('')||textP(info('Consulta las tareas de este corregimiento.','See the tasks for this corregimiento.'),'meta')
 }
 out+=counts(t,n);
 if(shot.length){
  out+=detail(info('Vistas revisadas','Reviewed views')+'  ·  '+fmt(shot.length)+' '+info('sitios','sites'),
      textP(info('Una foto puede mostrar solo un costado. Abre una ficha para ver la fecha, la crítica y el enlace.','An image can show a single side. Open a record for the date, critique and photo link.'),'meta')+
      shot.map(fieldRow).join(''));
 }
 if(tasks.has(n))out+=detail(info('Manzanas para elegir','Blocks to inspect')+' · '+fmt(tasks.get(n).length),button('tray','<span>'+info('Elegir en el mapa','Select on map')+'</span>'+SVG('mapicon'),'tour','blocks')+blockList(tasks.get(n),14));
 const gov=Object.values(office).filter(v=>v.owner===n);
 if(gov.length)out+=detail(info('Referencias oficiales','Government leads')+' · '+gov.length,gov.map(p=>row('gov',p.id,p.place,p.source.toUpperCase()+' '+p.row)).join(''));
 if(!root&&!zone)out+=parkList(extras.green.byOwner[n]||[],n);
 if(!root&&!zone)out+='<section id="reviewArea"></section>';
 if(a.relation)out+=textP(info('El área es la relación de OSM. Los conectores adicionales se cuentan por responsable.','Area follows the OSM relation. Extra connectors are counted by assigned owner.'),'meta')+link(osm(a.relation),a.relation+' v'+a.revision+' ↗');
 if(root)out+=detail(info('Cobertura y límites','Scope and limits'),textP(info('El inventario abarca los distritos de Panamá y San Miguelito y los corregimientos de Arraiján centro y Veracruz. Los barrios sin ubicación segura abren su corregimiento.','Coverage includes Panamá and San Miguelito districts plus Arraiján center and Veracruz. Unlocated neighborhoods open at corregimiento level.'))+textP(info('Los registros del censo no representan polígonos. Un nombre o punto no delimita una comunidad.','Census rows are not polygons. Names and points do not delineate neighborhoods.')));
 return out
}
function blockList(ids,max=8){return ids.slice(0,max).map(id=>row('feat',id,info('Manzana ','Block ')+id.slice(1),latlon(byID.get(id)[2],byID.get(id)[3]))).join('')}
function hazardKind(k){return k==='inspect offset'?info('Comprobar desfase','Check offset'):info('Representación por revisar','Representation check')}
function geoHint(id,title){
 const v=lead[id];if(!v)return '';
 return row('lead',id,v.name,(title||v.kind)+' · '+id)
}
function relatedPlace(k,what){
 let list=places[k]?.[what]||[];return list.filter(id=>places[id]).map(issueRow).join('')
}
function scopedFeatures(features,label,allowBlock=true,assigned=false){
 let buildings=features.filter(f=>f[6]),roads=features.filter(f=>f[4]>=12&&f[4]<=16);
 let candidates=features.filter(f=>photo.index[f[0]]),blocks=features.filter(f=>f[4]===32),other=features.filter(f=>f[4]===31);
 let counts=Array.from({length:6},(_,k)=>buildings.filter(f=>f[6]===k).length);
 let s=subhead(label)+textP(assigned?info('Cada objeto se asigna una vez por su punto de referencia. Las vías y los trazados largos se revisan por tramo.','Each object is assigned once by reference point. Check road edges and long lines by span.'):info('Cuentan los puntos de referencia dentro de la ventana. No son límites de barrio.','Includes feature reference points inside this window. These are not neighborhood totals.'),'meta');
 if(axis!=='mass'){
  let scoped=features.filter(inScope),known=scoped.filter(f=>classification(f)===1);
  s+=textP(axisName()+' · '+fmt(known.length)+' / '+fmt(scoped.length)+' '+info('con etiqueta','tagged'),'meta')+aspectNotes()
 }
 if(buildings.length&&axis==='mass')s+=stack([1,2,3,4].map(i=>[labels()[i],counts[i],color[i],i]));
 s+=dl([[info('Edificios','Buildings'),fmt(buildings.length)],
  [info('Registros viales','Road records'),fmt(roads.length)],[info('Cruces a verificar','Crossing checks'),fmt(other.length)]]);
 if(candidates.length)s+=detail(info('Revisión de calle','Street review'),candidates.map(f=>fieldRow(f[0])).join(''),true);
 if(allowBlock&&blocks.length)s+=subhead(info('Manzanas cercanas','Nearby blocks'))+blockList(blocks.map(v=>v[0]),8);
 if(roads.length)s+=detail(info('Tramos de calle','Road sections'),linkList(roads.map(f=>f[0]),20));
 let landmarks=features.filter(f=>[27,28,29,30,19].includes(f[4]));
 if(landmarks.length)s+=detail(info('Hitos y paradas','Landmarks and stops'),linkList(landmarks.map(f=>f[0]),30));
 if(other.length)s+=detail(info('Cruces para comprobar','Crossing checks'),linkList(other.map(f=>f[0]),24));
 if(buildings.length)s+=detail(info('Revisar edificios','Inspect buildings'),linkList(buildings.map(f=>f[0]),assigned?buildings.length:40));
 return s
}
function placeBody(k){
 const p=places[k],a=p.anchor&&lead[p.anchor];
 let s='<h1>'+esc(p.name)+'</h1>'+textP(heading(p.owner)+' · '+(p.source==='2'?info('Barrio','Neighborhood'):info('Localidad','Locality'))+(p.partial?info(' parcial',' (part)'):'')+(p.issue?' · #'+p.issue:''),'meta');
 let description=info('Falta ubicar este lugar. Se muestra su corregimiento.','This place still needs locating. The map shows its corregimiento.');
 if(p.anchor){
  if(p.status==='OSM place outline')description=info('Contorno de lugar en OpenStreetMap. Contrasta la extensión con el registro del censo.','OpenStreetMap place outline. Check how it corresponds to the census row.');
  else if(p.status==='OSM place point')description=info('Punto de lugar en OpenStreetMap. El contorno del barrio sigue abierto.','OpenStreetMap place point. Neighborhood limits remain unresolved.');
  else if(p.status==='gazetteer lead')description=info('Nombre coincidente en GeoNames. Confirma el punto con otra fuente.','Matching GeoNames label. Confirm the location with another source.');
  else description=info('Un elemento del mismo nombre sirve de pista. Confirma que corresponda al barrio.','An identically named feature is a lead. Verify the neighborhood match.')
 }
 s+=note(description,p.anchor?'':'warn');
 if(p.parent&&p.parent!==p.owner)s+=link(github(p.parent),info('Grupo de tareas ','Issue group ')+'#'+p.parent+' ↗');
 if(p.partial)s+=textP(info('La fuente divide esta zona. Revisa las otras partes antes de reclamar una manzana.','The source splits this place. Review sibling entries before claiming a block.'),'meta');
 if(a){
   s+=dl([[info('Referencia','Reference'),a.ref],[info('Coordenadas','Coordinates'),latlon(a.x,a.z)],[info('Celda','Cell'),gridName(...grid(a.x,a.z))]]);
   s+=link(singleSource(a.ref),info('Consultar fuente','Open source')+' ↗');
   if(byID.has(a.ref))s+=button('feat',SVG('pin')+info('Examinar el objeto','Inspect object'),'tour',a.ref)
 }
 if(p.checks?.some(v=>v[0]!=='review'))s+=textP(info('Distancia a otra referencia','Offset to another reference')+' · '+p.checks.filter(v=>v[0]!=='review').map(v=>metres(v[1],0)).join(', '),'meta');
 if(p.roadReview&&photo.index[p.roadReview[0]]){
   let [r,d]=p.roadReview;
   s+=subhead(info('Vista de calle cercana','Nearby street sample'))+
      fieldRow(r)+textP(metres(d,0)+info(' desde la pista de ubicación. La evidencia solo se aplica al tramo visible.',' from the location lead. Evidence applies only to the visible stretch.'),'meta')
 }
 s+=relatedPlace(k,'peers');
 if(p.spellingCheck){
   const {ref,reason,duplicates}=p.spellingCheck;
   const why=reason==='phase'?info('Comprueba que el número y la etapa sean los de la misma urbanización.','Confirm that the number and phase belong to the same development.'):reason==='alias'?info('El nombre coincide con una variante de la fila censal. Busca una segunda referencia.','One census alias matches. Check a second independent reference.'):info('La coincidencia depende de un prefijo como PH o barriada. Verifica el acceso y los vecinos.','The match depends on a prefix such as PH or barrio. Verify the entrance and its neighbors.');
   s+=subhead(info('Coincidencia por revisar','Possible name match'))+geoHint(ref,info('Variante de nombre','Name variant'))+textP(why,'meta');
   if(duplicates.length)s+=note(info('Otra fila apunta al mismo lugar. No unas los expedientes sin evidencia.','Another row points here. Keep the records separate until verified.'),'hold')+duplicates.map(v=>button('place',esc(places[v].name)+' · '+esc(v),'chip',v)).join('');
   if(k==='b2-2688')s+=textP(info('En Ancón, 138 vías de OSM con addr:place de Llanos de Curundú están dentro del contorno de OSM. Pueden incluir huellas de edificios. No definen un límite censal.','In Ancón, 138 OSM ways tagged with Llanos de Curundú as their locality lie within the mapped outline. These include possible building footprints. They do not establish a census boundary.'),'meta');
 }
 const hints=uniq([...(p.exact||[]),...(p.hints||[]).map(x=>x.ref)]).filter(x=>x!==p.anchor&&x!==p.spellingCheck?.ref&&lead[x]);
 if(hints.length)s+=subhead(info('Pistas para verificar','Leads to verify'))+hints.map(id=>geoHint(id,p.hints.find(x=>x.ref===id)?.basis)).join('');
 s+=parkList(extras.green.places[k]||[]);
 if(p.facilities?.length)s+=subhead(info('Nombres en directorios públicos','Public directory leads'))+p.facilities.map(id=>row('gov',id,office[id].place,office[id].source.toUpperCase())).join('');
 if(!a){
   if(p.context.length)s+=subhead(info('Localidad de referencia','Wider locality'))+p.context.map(id=>geoHint(id)).join('');
   s+=subhead(info('Cómo ubicarlo','How to locate it'))+textP(info('Verifica el nombre y la localidad en INEC. Busca otro punto público identificable en una vista de calle. Anota los ID y deja sin asignar las viviendas hasta comprobar los límites.','Verify the INEC name and locality. Find a second identifiable public point in street imagery. Record the IDs and leave homes unassigned until the boundaries are supported.'))
 }else{
   let near=locate(a.x,a.z,250);
   near.sort((f,g)=>dist(f[2],f[3],a.x,a.z)-dist(g[2],g[3],a.x,a.z));
   s+=scopedFeatures(near,info('Entorno de 250 m','Within 250 m'))
 }
 s+=dl([[info('Índice INEC','INEC row'),k],[info('Localidad fuente','Source place'),p.local||'—'],[info('Tarea principal','Parent issue'),'#'+p.parent]]);
 if(p.otherNames?.length)s+=detail(info('Otros registros del nombre','Other name matches'),relatedPlace(k,'otherNames'));
 if(p.census)s+=censusRow(p.census);
 if(p.task)s+=detail(info('Prioridad local · EN','Local priority'),textP(p.task));
 return s+button('area',SVG('mapicon')+esc(heading(p.owner)),'tour',p.owner)
}
function locationBody(k){
 const v=lead[k];
 let s='<h1>'+esc(v.name)+'</h1>'+textP(v.kind+' · '+v.ref,'meta')+note(info('Pista de ubicación. Este punto no define el barrio ni permite asignar viviendas.','Location lead. This point does not define a neighborhood or assign buildings.'),'warn')+dl([[info('Área','Area'),heading(v.owner)],[info('Coordenadas','Coordinates'),latlon(v.x,v.z)]]);
 s+=link(singleSource(k),info('Ver registro','Source record')+' ↗');
 if(byID.has(k))s+=button('feat',SVG('pin')+info('Abrir objeto','Open feature'),'tour',k);
 let list=Object.keys(places).filter(a=>{let p=places[a];return p.anchor===k||p.exact.includes(k)||p.hints.some(i=>i.ref===k)||p.context.includes(k)});
 if(list.length)s+=subhead(info('Registros asociados','Related records'))+list.slice(0,15).map(issueRow).join('');
 return s
}
function officialBody(id){
 let v=office[id],p=extras.government.sources[v.source];
 let s='<h1>'+esc(v.place)+'</h1>'+textP(heading(v.owner)+' · '+v.source.toUpperCase()+' · '+p.revision,'meta');
 s+=note(info('Directorio histórico. Comprueba la ubicación actual. El punto puede estar frente a la instalación.','Historical directory. Check current conditions. The point may be across the street from the facility.'),'warn');
 s+=dl([[info('Coordenadas','Coordinates'),latlon(v.x,v.z)],[info('Fila del CSV','CSV row'),v.row],[info('Nombre de origen','Source area'),v.local],[info('Clase','Type'),v.kind]]);
 s+=link(p.url,p.agency+' ↗')+textP(p.license,'meta');
 if(v.similar.length)s+=subhead(info('Coincidencias aproximadas','Possible matches'))+
   v.similar.map(([r,gap,score,n])=>row('feat',r,labelFor(byID.get(r)),r+' · '+heading(n),metres(gap))).join('');
 return s+scopedFeatures(locate(v.x,v.z,150),info('En 150 m','Within 150 m'))
}
async function cellBody(){
 const [i,j]=target.key.split(',').map(Number),where=activePoint();
 let s='<h1>'+info('Celda ','Cell ')+esc(target.key)+'</h1>'+textP(heading(target.owner)+' · 125 × 125 m','meta');
 const data=await gridRecord(i,j);
 if(!data)return s+note(info('Fuera del área de investigación.','Outside the study area.'),'warn');
 let [owners,samples,refs,walk]=data,matches=refs.map(k=>all[k]);
 if(owners.length>1)s+=textP(info('Celda compartida por ','Cell shared by ')+owners.map(heading).join(' · '),'meta');
 if(samples){
  let [lo,md,hi,g,valid,delta,land]=samples;
  const codes={10:info('Árboles','Tree cover'),20:info('Matorral','Shrubland'),30:info('Herbazal','Grassland'),40:info('Cultivos','Cropland'),50:info('Zona construida','Built up'),60:info('Suelo descubierto','Bare ground'),70:info('Nieve o hielo','Snow or ice'),80:info('Agua','Water'),90:info('Humedal','Wetland'),95:info('Manglar','Mangroves'),100:info('Musgos y líquenes','Moss and lichen')};
  s+=subhead(info('Superficie y terreno','Surface and terrain'))+dl([
   [info('Superficie mín. y máx.','Surface min and max'),dm(lo)+' – '+dm(hi)],
   [info('Mediana de superficie','Median surface'),dm(md)],
   [info('Terreno de escena','Scene terrain'),dm(g)],[info('Muestras del terreno','Terrain samples'),valid+' / 25'],
   [info('Desnivel en la escena','Scene height range'),dm(delta)],
   ['ESA WorldCover 2021',codes[land]||'—']]);
  s+=textP(info('La superficie incluye árboles y techos. El relieve de escena es una estimación. La cobertura dominante no identifica árboles individuales.','Surface includes trees and roofs. Scene terrain is estimated. Dominant cover does not locate individual trees.'),'meta');
  if(valid<25)s+=note(info('Falta parte del terreno de escena. No rellenes los huecos con ceros.','Scene terrain is incomplete. Never fill the missing samples with zeros.'),'warn')
 }
 if(walk.length){
   let listing=walk.map(([r,step,n,d])=>row('feat',all[r][0],labelFor(all[r]),all[r][0]+' · '+info('tramo ','span ')+step+' · #'+n,dm(d))).join('');
   s+=detail(info('Tramos en esta celda','Spans in this cell')+' · '+fmt(walk.length),listing)
 }
 let roofs=prosp.filter(r=>r[0]===i&&r[1]===j).reduce((a,v)=>a+v[3],0);
 let heights=matches.filter(f=>f[10]!=null).map(f=>f[10]);
 if(heights.length)s+=dl([[info('Superficie en puntos','Surface at points'),dm(Math.min(...heights))+' – '+dm(Math.max(...heights))]]);
 if(roofs)s+=note(fmt(roofs)+info(' detecciones automáticas de techo por comprobar. No equivalen a viviendas.',' roof detections to inspect. They are not a housing count.'),'warn')+button('tray',info('Mostrar cubiertas','Show roof detections'),'tour','gaps');
 s+=scopedFeatures(matches,info('Referencias en la celda','Cell reference points'),true,true);
 const rest=matches.filter(f=>f[4]!==32&&f[4]!==31&&!f[6]);
 if(rest.length)s+=detail(info('Otros elementos','All other features'),linkList(rest.map(f=>f[0]),rest.length));
 return s
}
function roofBody(){
 let a=target;
 return '<h1>'+info('Posible cubierta','Possible roof')+'</h1>'+textP(heading(a.owner)+' · '+a.key,'meta')+
  note(info('Detección automática por verificar. Puede ser parte de otro edificio, una estructura desmontada o un error.','Unconfirmed automated detection. It could be part of another building, a removed structure or a false positive.'),'hold')+
  dl([[info('Coordenadas','Coordinates'),latlon(a.x,a.z)],[info('Área de detección','Detection area'),fmt(a.area,1)+' m²'],['Quadkey','03222113'+a.key.split('-')[0]],[info('Fila','Row'),a.key.split('-')[1]]])+
  textP(info('Confirma la existencia y los límites con fuentes permitidas. No uses este punto como planta ni como acceso.','Check existence and outline using approved sources. Do not use this point as a footprint or an entrance.'))+
  link('https://github.com/microsoft/GlobalMLBuildingFootprints/tree/82577ce04b0e30668a4eecef124c38ba08b86c13','Microsoft GlobalMLBuildingFootprints')+
  textP('CDLA-Permissive-2.0 · 2026-11-12','meta')+scopedFeatures(locate(a.x,a.z,100),info('En 100 m','Within 100 m'))
}

function censusRow(c){
 let v=guide.tables[c.source],ref=v.column+c.row;
 return detail(info('Viviendas particulares ocupadas','Occupied private dwellings')+' · 2023',
     dl([[info('Unidades','Units'),c.dwellings===null?info('Sin dato','Unknown'):fmt(c.dwellings)]])+
     textP(info('Un edificio puede contener varias viviendas. No uses el total como número de edificios ni como límite del barrio.','Several dwellings can be in one building. This figure cannot establish a building count or neighborhood boundary.'),'meta')+
     link(v.url,info('INEC Panamá · celda ','INEC Panamá · cell ')+ref+' ↗'))
}
