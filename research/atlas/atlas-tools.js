function setLang(){
 document.documentElement.lang=lang;$('lang').textContent=lang==='es'?'EN':'ES';
 $('lang').title=info('English','Español');
 $('edition').textContent=keyName();
 $('about').setAttribute('aria-label',info('Acerca de los datos','About the data'));
 $('query').placeholder=phone()?info('Busca barrio o vía','Place or street'):info('Busca un barrio, vía, edificio o # de tarea','Find a neighborhood, road, building or issue #');
 $('query').setAttribute('aria-label',$('query').placeholder);
 $('morecredit').textContent=info('Fuentes','Sources');
 $('plan').setAttribute('aria-label',info('Mapa interactivo. Flechas para desplazarte, más y menos para acercar y alejar.','Interactive map. Use arrow keys to pan and plus or minus to zoom.'));
 $('inspector').setAttribute('aria-label',info('Ficha de investigación','Research record'));
}
function sample(s,c,type=''){return '<span>'+swatch(c,type)+esc(s)+'</span>'}
function renderBars(){
 setLang();
 let tabs=[['evidence',info('Evidencia','Evidence')],['model',info('Modelo 3D','3D status')],['relief',info('Relieve','Elevation')]];
 let n=[axis!=='mass',filter,stateFilter,showGaps,showBlocks,showChecks,showGov,showLinks,showCells].filter(Boolean).length;
 $('views').innerHTML='<div class="segments">'+tabs.map(([key,s])=>button('view',s,'',key,'aria-pressed="'+(view===key||key==='relief'&&view==='grade')+'"')).join('')+'</div>'+
   button('layers',SVG('layers')+'<span class="label">'+info('Capas','Layers')+'</span>'+(n?' '+n:''),'float','','aria-label="'+info('Capas','Layers')+'" aria-pressed="'+!!n+'"');
 let title=info('Altura de edificios','Building height');
 let html='';
 if(relief()){
   title=view==='grade'?info('Terreno del modelo','Model ground'):info('Superficie satelital','Satellite surface');
   html='<div class="ramp"></div><div class="ruler">'+['0','20','60','140','300','600','1,000 m'].map(s=>'<span>'+s+'</span>').join('')+'</div>'+
       button('compare',info('Comparar terreno y superficie','Switch ground and surface'),'tour')
 }else if(view==='model'){
   title=info('Estado de los edificios','Building status');
   html='<div>'+[4,3,1,5,0].map(i=>sample(stagesText()[i],stages[i])).join('')+'</div>'
 }else{
   html='<div>'+[1,2,3,4].map(i=>sample(labels()[i],color[i])).join('')+'</div>'
 }
 if(axis!=='mass'){
  title=axisName();
  html='<div>'+sample(info('Etiqueta presente','Tag present'),color[1])+sample(info('Sin etiqueta','Tag missing'),color[4])+'</div>'
 }
 if(filter){title=namesFilter()[geo.filters.indexOf(filter)];html='<div>'+sample(info('Elementos seleccionados','Selected features'),teal)+'</div>'}
 if(stateFilter)title=axis==='mass'?labels()[stateFilter]:axisName()+' · '+(stateFilter===1?info('Con dato','Tagged'):info('Sin dato','Missing'));
 let more=[];
 if(showPhotos)more.push(sample(info('Foto parcial','Limited view'),'#007c63','circle'),sample(info('Foto dudosa','Uncertain view'),color[4],'ring'));
 if(showGaps)more.push(sample(info('Cubierta por comprobar','Check roof'),'#a61e4f','x'));
 if(showChecks)more.push(sample(info('Cruce por comprobar','Crossing check'),'#372580','diamond'));
 if(showGov)more.push(sample(info('Directorio público','Public directory'),'#8b50a0'));
 if(showBlocks)more.push(sample(info('Manzana','Block'),'#326594','ring'));
 if(showLinks)more.push(sample(info('Conectores','Connectors'),'#744596','circle'));
 if(more.length)html+='<div>'+more.join('')+'</div>';
 if(n>0)html+=button('resetLayers',info('Quitar filtros','Clear filters'),'tour');
 $('keys').innerHTML='<div class="legend'+(relief()?' chart':'')+'">'+button('legend',esc(smallKey?info('Leyenda','Legend'):title)+SVG('down'),'','','aria-expanded="'+!smallKey+'"')+(smallKey?'':html)+'</div>';
 $('tools').innerHTML='<div class="tools">'+icon('expand','focus',info('Volver a la selección','Fit selection'))+
    icon('mapicon','full',info('Ver toda la ciudad','All zones'))+'</div><div class="tools">'+icon('plus','in',info('Acercar','Zoom in'))+icon('minus','out',info('Alejar','Zoom out'))+'</div>';
}
function modal(title,inner){
 $('dialoginner').innerHTML='<div class="dialoghead"><h2>'+esc(title)+'</h2>'+icon('exit','close',info('Cerrar','Close'))+'</div>'+inner;
 if(!$('dialog').open)$('dialog').showModal();
 $('dialog').scrollTop=0
}
function closeModal(){if($('dialog').open)$('dialog').close()}
function explain(){
 let s=textP(info('La capa de evidencia clasifica la altura de cada edificio. El estado 3D se calcula aparte. Ninguna categoría acredita la reconstrucción completa.','Evidence classifies building height. The separate 3D view summarizes the project snapshot. None certifies a complete reconstruction.'));
 const reasons=[
   info('Altura positiva en OpenStreetMap. Comprueba el datum y la geometría del techo.','Positive OSM height. Check its reference and roof geometry.'),
   info('El número de niveles está registrado. Hay que estimar la altura de cada nivel.','The floor count is tagged. Floor-to-floor height still needs an estimate.'),
   info('Propuesta provisional entre casas corrientes del mismo tipo y tamaño parecido, en una calle o manzana compartida.','Provisional suggestion among similar-sized homes of the same type on a common street or block.'),
   info('No hay valor utilizable ni comparación local suficiente. Busca otra fuente antes de modelar la altura.','No usable value or sufficiently strong local comparison. Find another source before modeling the height.')];
 s+=reasons.map((a,i)=>'<h3 class="sample">'+swatch(color[i+1])+esc(labels()[i+1])+'</h3>'+textP(a)).join('');
 s+=detail(info('Cómo se probaron las estimaciones','Testing the estimates'),textP(info('Se ocultó el número de pisos de cada control por separado. Entre las 22,665 viviendas con suficientes comparables, 22,293 coincidieron con la etiqueta. El conjunto puede tener sesgos de mapeo. No prueba precisión en barrios sin datos.','Each control was tested with its floor tag withheld. Of 22,665 homes with enough comparable records, 22,293 matched the tag. Mapping bias remains possible. This is not a field accuracy estimate for places with no data.'))+
   textP(info('Solo se proponen 39 casos. Se exigieron entre 4 y 8 comparables, 80 % de acuerdo, 40 controles del mismo corregimiento y valor propuesto, límite inferior de Wilson de 85 % y ningún error de dos niveles o más en ese grupo. Nunca se completan hitos de esta manera.','Only 39 cases qualify. Each uses 4–8 comparisons, 80% agreement, at least 40 controls in the same corregimiento and predicted class, a Wilson lower bound of at least 85%, and no errors of two levels or more in that group. Landmarks are excluded.')));
 s+=subhead(info('Fotos y posibles techos','Photos and roof checks'))+
 textP(info('El punto verde indica un detalle observado en parte del lugar. Un anillo marca una foto que no permite confirmar el objetivo o que contradice otra toma. Son verificaciones locales. Las cruces rosadas son detecciones automáticas sin huella próxima. No son edificios confirmados.','A green point means an observation applies to part of the site. A ring marks a photo where identity is unclear or another view disagrees. Pink crosses are automated detections without a nearby footprint. They are not confirmed buildings.'));
 s+=textP(info('El gris fuera de la malla de terreno no indica terreno llano. Para los aportes de terceros, la foto debe coincidir con la fachada y estar bajo una licencia aceptada.','Grey outside the 3D grid does not mean flat ground. Third-party photo matches must be checked for subject and an accepted license.'));
 modal(info('Cómo leer la evidencia','Reading the evidence'),s)
}
function settings(){
 const options=[['photos',showPhotos,info('Fotos de calle revisadas','Reviewed street imagery')],['gaps',showGaps,info('Posibles techos sin huella','Potential roof gaps')],
  ['blocks',showBlocks,info('Manzanas propuestas','Candidate blocks')],['cells',showCells,info('Cuadrícula de 125 m','125 m grid')],['checks',showChecks,info('Cruces por comprobar','Crossing checks')],
  ['gov',showGov,info('Referencias oficiales','Government place leads')],['links',showLinks,info('Conectores y rampas','Connectors and ramps')],['labels',showLabels,info('Nombres','Labels')]];
 let s=textP(info('Acércate para ver contornos, recorridos y cruces individuales.','Zoom in for individual outlines, paths and crossings.'),'meta')+options.map(([key,on,label])=>'<label><input type="checkbox" data-layer="'+key+'" '+(on?'checked':'')+'>'+esc(label)+'</label>').join('');
 s+=subhead(info('Qué dato quieres comprobar','Attribute to check'))+chooseAxes();
 s+=subhead(info('Enfocar una categoría','Focus one category'))+'<div class="choices">'+['',...geo.filters].map((k,i)=>button('topic',i?namesFilter()[i-1]:info('Todas','All'),' ',k,'aria-pressed="'+(filter===k)+'"')).join('')+'</div>';
 s+=button('close',info('Volver al mapa','Back to map'),'primary');
 modal(info('Capas del mapa','Map layers'),s)
}
function applyLayer(k,v){
 if(k==='photos')showPhotos=v;
 if(k==='gaps')showGaps=v;
 if(k==='blocks')showBlocks=v;
 if(k==='cells')showCells=v;
 if(k==='checks')showChecks=v;
 if(k==='gov')showGov=v;
 if(k==='links')showLinks=v;
 if(k==='labels')showLabels=v;
 renderBars();redraw()
}
function resetLayers(){axis='mass';filter='';stateFilter=0;showGaps=showBlocks=showCells=showChecks=showGov=showLinks=false;showPhotos=showLabels=true;renderBars();redraw();renderSheet(false).catch(fatal)}
async function about(){
 let a=await readData('licenses');
 let s=textP(info('Busca una calle, un barrio, un edificio o una tarea. Acércate y toca un contorno para ver su registro. Los datos del atlas se leen en este dispositivo. Las fuentes y GitHub se abren al seguir sus enlaces.','Find a street, neighborhood, building, or task. Zoom in and select an outline to open its record. Atlas data stays on your device. External sources and GitHub open when you follow their links.'))+
 button('explain',SVG('info')+info('Cómo leer la evidencia','Reading the evidence'),'tour')+
 textP(info('Usa + y − para cambiar la escala y las flechas para desplazarte. Presiona / para buscar. El control de descarga exporta una imagen o una ficha del área.','Use + and − to zoom, arrow keys to pan, and / to search. Download a map or task sheet for the selection.'))+
 textP(info('El inventario combina zonas de trabajo con límites cartográficos de corregimiento. No se crean nuevos límites censales. Las líneas muestran posiciones aproximadas y anchos de lectura.','The inventory uses work zones and mapped corregimiento outlines. It creates no census boundaries. Lines show approximate locations with widths chosen for legibility.'))+
 textP(info('Corte de la investigación','Research snapshot')+' · '+manifest.built.slice(0,10)+' UTC  ·  '+manifest.approved+'/1,394 '+info('tareas vinculadas','linked issues')+'  ·  '+manifest.anchor.slice(0,9),'meta')+
 subhead(info('Fuentes y licencias','Sources and licenses'));
 const list=[
 ['https://github.com/Rolilink/open-pty/blob/main/LICENSING.md','Open PTY · MIT / CC BY 4.0 · '+info('Guía de reutilización','Reuse guide')],
 ['https://github.com/Rolilink/open-pty/tree/main/research','Open PTY · '+info('Datos derivados bajo ODbL 1.0','Derived data under ODbL 1.0')],
 ['https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL 1.0'],
 ['https://download.geofabrik.de/central-america/panama.html','Geofabrik · Panamá · 2026-12-26'],
 ['https://www.inec.gob.pa/publicaciones/Default3.aspx?ID_CATEGORIA=19&ID_PUBLICACION=1231','INEC Panamá · Censos 2023 · Cuadros 2 y 3'],
 ['https://github.com/merlos/panatrans-dataset/tree/3064df0e992112cd9e5b00515689525e2a526433','Panatrans-dataset © www.panatrans.org contributors, distributed under Open Database License · 2016'],
 ['https://opendatacommons.org/licenses/dbcl/1-0/','Panatrans · DbCL 1.0'],
 ['https://www.geonames.org/','GeoNames · CC BY 4.0'],
 ['https://github.com/microsoft/GlobalMLBuildingFootprints/tree/82577ce04b0e30668a4eecef124c38ba08b86c13','Microsoft GlobalMLBuildingFootprints · CDLA-Permissive-2.0'],
 ['https://doi.org/10.5281/zenodo.7254221','ESA WorldCover 2021 v200 · Zanaga et al. · CC BY 4.0'],
 ['https://registry.opendata.aws/copernicus-dem/','Copernicus DEM · GLO-30 · EGM2008'],
 ['https://github.com/Rolilink/open-pty','Open PTY · '+manifest.anchor.slice(0,9)]
 ];
 s+='<ul>'+list.map(([key,label])=>'<li>'+link(key,label)+'</li>').join('')+'</ul>';
 s+=textP(info('Se adaptaron las capas para recorte, sombreado, muestreo, visualización y comparación. La malla de 25 m remuestrea el modelo de superficie de un segundo de arco.','Layers were clipped, shaded, resampled, displayed and compared. The 25 m grid resamples a native one-arc-second surface model.'),'meta');
 for(let t of [a.esa,...a.dem])s+=textP(t,'meta');
 s+=subhead(info('Directorios y fotos','Directories and photos'));
 for(let v of [...extras.metro.sources,...Object.values(extras.government.sources)]){
  s+='<p>'+link(v.url,v.title||v.name)+'</p>'+textP([v.organization||v.agency,v.revision,v.license].filter(Boolean).join(' · '),'meta')
 }
 for(let v of extras.green.sources)s+=textP(v.title+' · CC0')+link(v.url,'Municipio de Panamá ↗');
 if(manifest.embeddedPhotos)s+=textP(info('Las miniaturas de Mapillary se adaptaron a escala o se extrajeron de vistas panorámicas. Cada una conserva su autor, el original y la licencia CC BY-SA 4.0.','Mapillary previews are scaled images or adapted panorama views. Each identifies the photographer, original and CC BY-SA 4.0 license.'));
 s+=textP(info('Mapillary y Wikimedia Commons se enlazan por imagen. Las fichas indican autor, fecha y licencia según el registro. Las vistas candidatas sin revisar no forman parte de la evidencia.','Mapillary and Wikimedia Commons are linked per image. Credits, date and license appear in the corresponding records. Unreviewed candidate views do not count as evidence.'));
 s+=detail('CDLA-Permissive-2.0','<pre>'+esc(a.cdla)+'</pre>')+detail('Source Sans 3 · SIL OFL 1.1','<pre>'+esc(a.font)+'</pre>');
 modal(info('Guía del atlas','Atlas guide'),s)
}
function hashFor(place,exact=false){
 const a=new URLSearchParams({sel:place.type+'.'+place.key,v:view,l:lang});
 if(place.owner)a.set('a',place.owner);
 if(place.type==='roof')a.set('pt',[place.x,place.z,place.area].join(','));
 if(place.full)a.set('f','1');
 if(exact)a.set('p',[+worldX.toFixed(2),+worldZ.toFixed(2),+ppm.toFixed(6)].join(','));
 if(axis!=='mass')a.set('axis',axis);
 if(filter)a.set('filter',filter);
 if(stateFilter)a.set('status',String(stateFilter));
 a.set('o',[showPhotos,showGaps,showBlocks,showCells,showChecks,showGov,showLinks,showLabels].map(v=>Number(v)).join(''));
 return '#'+a.toString()
}
function direct(){
 let s=String(location.href).split('#')[0];
 return (s.startsWith('https://')?s:'')+hashFor(target,true)
}
function share(){
 modal(info('Compartir esta vista','Share this view'),textP(info('Incluye lugar, escala, filtros e idioma. El acceso al atlas sigue siendo privado.','Includes place, scale, filters and language. The atlas stays private.'))+
 '<input type="text" id="permalink" readonly aria-label="URL" value="'+esc(direct())+'">'+button('copy',info('Copiar enlace','Copy link'),'primary')+
 (direct().startsWith('#')?textP(info('Para abrir la misma vista sin conexión, agrega el fragmento al final de la dirección de tu archivo.','For an offline copy, append this fragment to the file address.'),'meta'):''))
 $('permalink').select()
}
function saveFile(blob,ext){
 if(!blob)return toast(info('No se pudo generar el archivo.','Could not generate file.'));
 const href=URL.createObjectURL(blob),a=document.createElement('a');
 a.href=href;a.download='Open-PTY-'+norm(taskTitle()).replaceAll(' ','-').slice(0,53)+'.'+ext;
 document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(href),32000)
}
function fieldCommands(task=target){
 let args=[];
 if(task.type==='place')args.push('place '+task.key);
 if(task.type==='area')args.push('area '+task.key);
 if(task.type==='feat')args.push((task.key.startsWith('B')?'block ':task.key.startsWith('X')?'crossing ':task.key.startsWith('R')?'ramp ':'feature ')+task.key);
 if(task.type==='feat'&&extras.streets.byRef[task.key])args.push('corridor '+extras.streets.byRef[task.key]);
 if(task.type==='roof')args.push('roof 03222113'+task.key.replace('-',' '));
 let p=activePoint();
 if(p){
  let [x,z]=grid(p.x,p.z);
  if(cellRegions(x,z).length)args.push('cell '+x+' '+z);
 }
 if(!args.length)args.push('area '+currentIssue());
 return args.map(a=>'python3 field.py '+a+' --all')
}
async function exportSheet(){
 const body=$('body').cloneNode(true);
 for(let e of body.querySelectorAll('details'))e.open=true;
 for(let a of body.querySelectorAll('a'))a.textContent+=' · '+a.href;
 for(let node of body.querySelectorAll('button[data-value]'))if(node.dataset.value)node.appendChild(document.createTextNode(' · '+node.dataset.value));
 for(let s of body.querySelectorAll('button,p,h1,h2,h3,summary,div,li,dt,dd,small'))s.appendChild(document.createTextNode('\n'));
 const header=['Open PTY / '+taskTitle(),github(currentIssue()),direct(),'',
     info('Consulta opcional en el paquete Open PTY','Optional offline lookup in the Open PTY kit'),...fieldCommands(),''];
 const attr=await readData('licenses');
 let sourceText=['© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright','INEC Panamá 2023 · GeoNames CC BY 4.0',
 'ESA WorldCover 2021 v200 · Zanaga et al. · CC BY 4.0 · doi.org/10.5281/zenodo.7254221',attr.esa,...attr.dem,
 'Panatrans-dataset © www.panatrans.org contributors, distributed under Open Database License · 2016 · https://github.com/merlos/panatrans-dataset/tree/3064df0e992112cd9e5b00515689525e2a526433 · https://opendatacommons.org/licenses/dbcl/1-0/',
 'Microsoft GlobalMLBuildingFootprints · CDLA-Permissive-2.0',...Object.values(extras.government.sources).concat(extras.metro.sources).map(s=>(s.organization||s.agency)+' · '+s.url+' · '+s.license),attr.cdla];
 saveFile(new Blob([header.concat(body.textContent,'',sourceText).join('\n')],{type:'text/plain;charset=utf-8'}),'txt')
}
async function exportMap(){
 const credits=await readData('licenses');
 if(loadCount||queue.length){toast(info('Espera a que terminen de cargarse las capas.','Let all map layers finish loading.'));return}
 const a=document.createElement('canvas'),d=a.getContext('2d'),w=a.width=1800;
 let h=Math.round(w*height/width);
 a.height=h+560;
 d.fillStyle='#fcfdfb';d.fillRect(0,0,w,a.height);d.drawImage(can,0,160,w,h);
 d.fillStyle=ink;d.font=ft(54,700);d.fillText(taskTitle(),48,70,w-96);
 d.font=ft(29,400);
 d.fillText('Open PTY  /  '+(axis!=='mass'?axisName():filter?namesFilter()[geo.filters.indexOf(filter)]:view==='evidence'?info('Altura de edificios','Building height'):view==='model'?info('Estado 3D','Model status'):view==='relief'?info('Superficie satelital','Satellite surface'):info('Terreno 3D','3D ground'))+'    ·    #'+currentIssue()+'    ·    '+latlon(worldX,worldZ)+'    ·    '+manifest.built.slice(0,10),49,122,w-100);
 let y=h+224,x=48;
 const list=axis!=='mass'?[[color[1],axisName()+' · '+info('Con dato','Tagged')],[color[4],info('Falta dato','Missing')]]:filter?[[teal,namesFilter()[geo.filters.indexOf(filter)]]]:view==='model'?[4,3,1,5,0].map(k=>[stages[k],stagesText()[k]]):view==='evidence'?[1,2,3,4].map(k=>[color[k],labels()[k]]):[['#a8bc96',view==='grade'?info('Terreno del modelo','Model ground'):info('Superficie satelital','Satellite surface')]];
 d.font=ft(26,700);
 for(let [c,label]of list){d.fillStyle=c;d.fillRect(x,y-18,21,21);d.fillStyle=ink;d.fillText(label,x+33,y);x+=d.measureText(label).width+80}
 let notes=[];
 if(showPhotos)notes.push(info('Punto verde = vista parcial. Anillo = revisar.','Green point = partial view. Ring = check.'));
 if(showGaps)notes.push(info('Rosa = posible cubierta, sin confirmar.','Pink = unconfirmed roof check.'));
 if(showGov)notes.push(info('Violeta = fuente pública.','Purple = public directory.'));
 if(showChecks)notes.push(info('Rombo = cruce por comprobar.','Diamond = crossing to check.'));
 if(target.type==='place')notes.push(info('La vista no delimita el barrio.','No inferred neighborhood boundary.'));
 d.fillStyle='#344e56';d.font=ft(24,400);
 let lines=[notes.join('  '),'© OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright    /    INEC Panamá · Censos 2023   /   GeoNames CC BY 4.0',
 'Zanaga et al. · ESA WorldCover 2021 v200 · CC BY 4.0 · doi.org/10.5281/zenodo.7254221   /   Microsoft GlobalMLBuildingFootprints CDLA-Permissive-2.0',
 'Metro de Panamá · AIG · CSS  /  datosabiertos.gob.pa · Creative Commons Attribution  /  Open PTY · '+manifest.anchor.slice(0,9),
 credits.esa,...credits.dem];
 for(let s of lines){y+=42;d.fillText(s,47,y,w-94)}
 a.toBlob(b=>saveFile(b,'png'),'image/png')
}
function download(){
 modal(info('Descargar la selección','Download selection'),textP(taskTitle())+
  button('png',SVG('mapicon')+info('Mapa con fuentes · PNG','Map with sources · PNG'),'primary')+
  button('txt',SVG('list')+info('Ficha y referencias · TXT','Record and references · TXT'),'primary')+
  textP(info('El mapa guarda el encuadre actual. La ficha conserva los enlaces de investigación disponibles.','The map saves the current view. The record includes the available research links.'),'meta'))
}
