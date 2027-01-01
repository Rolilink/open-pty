function roadProfile(profile){
 if(!profile)return '';
 const [segments,flag,pts,owners]=profile;
 const heights=[],stations=[];
 for(let i=0;i<pts.length;i+=3)if(pts[i]>=0){
  stations.push(pts[i]);if(pts[i+1]!==-32768)heights.push(pts[i+1]);
  if(pts[i+2]!==-32768)heights.push(pts[i+2])
 }
 if(!heights.length||!stations.length)return '';
 let max=Math.ceil(Math.max(...heights)/50)*5,min=Math.floor(Math.min(...heights)/50)*5;
 if(max-min<10){max+=5;min-=5}
 let start=stations[0],end=stations.at(-1);
 if(end===start)return '';
 const xx=a=>32+281*(a-start)/(end-start),yy=b=>103-92*(b/10-min)/(max-min);
 let html='<svg class="profile" viewBox="0 0 320 126" role="img" aria-label="'+info('Perfil de elevación','Elevation profile')+'">';
 for(let i of [min,(max+min)/2,max]){
  let y=yy(i*10);
  html+='<path d="M32 '+y+' H313" stroke="#c8d6d4"/><text x="27" y="'+(y+4)+'" fill="#3e5b65" font-size="11" text-anchor="end">'+i+'</text>'
 }
 for(let [pos,col] of [[1,'#a34b21'],[2,'#006d68']]){
  let d='',move=true;
  for(let i=0;i<pts.length;i+=3){
    if(pts[i]<0||pts[i+pos]===-32768){move=true;continue}
    d+=(move?'M':'L')+xx(pts[i]).toFixed(1)+' '+yy(pts[i+pos]).toFixed(1)+' ';move=false
  }
  if(d)html+='<path d="'+d+'" stroke="'+col+'" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2"/>';
 }
 html+='<text x="32" y="122" fill="#375860" font-size="11">'+metres(start/10)+'</text><text x="313" y="122" text-anchor="end" fill="#375860" font-size="11">'+metres(end/10)+'</text></svg>';
 let s=subhead(info('Perfil longitudinal','Longitudinal profile'))+html+'<p class="meta"><span class="sample">'+swatch('#a34b21')+info('Superficie','Surface')+'</span>  &nbsp; <span class="sample">'+swatch('#006d68')+info('Terreno 3D','3D ground')+'</span></p>';
 s+=textP(info('Distancia desde el inicio del trazado OSM. Cotas en metros. El perfil combina la superficie satelital y el terreno estimado antes de ajustes.','Distance from the start of the OSM way. Elevations in meters. Satellite surface and estimated ground before local adjustments.'),'meta');
 if(flag&2)s+=note(info('Cruce a otro nivel o plataforma. La altura del tablero y el gálibo requieren evidencia adicional.','Grade separation or platform. Deck height and clearance need separate evidence.'),'warn');
 if(flag&1)s+=note(info('Parte del tramo sale del terreno 3D disponible.','Part of the line falls outside the available 3D grid.'),'hold');
 if(flag&4)s+=note(info('Se detectó una pendiente superior al 12 % en el terreno de pantalla. Verifica el perfil vial.','A display-ground slope over 12% needs checking against the road profile.'),'warn');
 if(flag&8)s+=textP(info('Las superficies difieren más de 10 m en al menos una muestra.','The two surfaces differ by over 10 m at one or more samples.'),'meta');
 s+=textP(fmt(segments)+info(' tramos · ',' spans · ')+owners.map(n=>'#'+n).join(', '),'meta');
 return s
}
function photoCredit(pic){
 const kind=pic.panorama?info('Detalle adaptado de un panorama','Adapted panorama detail'):info('Vista a escala','Scaled view');
 return '<small>'+link(pic.url,pic.title+' ↗')+' · '+link(pic.profile,pic.creator)+' · '+esc(pic.date)+'</small><small>'+link(pic.licenseUrl,'CC BY-SA 4.0 ↗')+' · '+esc(kind)+'</small>'
}
function smallSource(pic){return 'data:image/webp;base64,'+packet('photo'+pic.captureId)}
async function inspectPhoto(k){
 const ev=await readData('evidence'),pic=ev.frames[k];
 if(!pic||!$('p-photo'+pic.captureId))return;
 const rec=(ev.records[pic.ref]||[]).find(r=>r.frames.includes(k)&&r.verdict!=='pending');
 if(!rec)return;
 const label=rec.title||rec.ref;
 let s='<div class="plate"><img src="'+smallSource(pic)+'" alt="'+esc(label)+'">'+photoCredit(pic)+'</div>';
 if(rec.frames.length>1){
   const n=rec.frames.length,i=rec.frames.indexOf(k),around=j=>rec.frames[(j+n)%n];
   s+='<div class="counter">'+button('pic',SVG('left')+info('Anterior','Previous'),'chip',around(i-1))+'<span>'+(i+1)+' / '+n+'</span>'+button('pic',info('Siguiente','Next')+SVG('right'),'chip',around(i+1))+'</div>'
 }
 s+=dl([[info('Serie','Set'),labelsPhoto(k)],[info('Ubicación de la cámara','Camera location'),latlon(...pic.camera)],[info('Distancia al punto','Distance to study point'),metres(pic.rangeM)],[info('Dirección al punto','Direction to study point'),fmt(pic.aim,1)+'°']]);
 s+=subhead(info('Qué se ve · EN','In the frame'))+textP(rec.observation);
 s+=subhead(info('Qué se cuestionó · EN','Review'))+textP(rec.challenge);
 s+=subhead(info('Decisión · EN','Decision'))+textP(rec.action);
 modal(label,s)
}
function studyImage(pic,title,key=null){
 if(key&&$('p-photo'+pic.captureId)){
   const alt=info('Ampliar toma del ','Enlarge image from ')+pic.date+' · '+pic.title;
   const thumb='<img loading="lazy" decoding="async" src="'+smallSource(pic)+'" alt="'+esc(alt)+'">'+SVG('expand');
   return '<div class="shot"><strong>'+esc(title)+'</strong>'+button('pic',thumb,'thumb',key)+photoCredit(pic)+'</div>'
 }
 const href=url(pic.url);if(!href)return '';
 const author=[pic.profile?link(pic.profile,pic.creator):esc(pic.creator),esc(pic.date),pic.licenseUrl?link(pic.licenseUrl,pic.license):esc(pic.license)].filter(Boolean).join(' · ');
 return '<span class="shot"><strong>'+link(href,title+' ↗')+'</strong><small>'+author+'</small></span>'
}
function labelsPhoto(k){return k.replace(':',' ').toUpperCase()}
function storyFor(id,evidence){
 let s='';
 const studies=evidence.records[id]||[];
 const noteM=evidence.manual[id]||Object.values(evidence.manual).find(k=>k.refs.includes(id));
 if(noteM){
   const ref=Object.keys(evidence.manual).find(k=>evidence.manual[k]===noteM);
   s+=subhead(info('Comprobación adicional','Additional check'))+textP(noteM.note)+[ref,...noteM.refs].filter(k=>k!==id).map(k=>btnRef(k)).join(' ');
 }
 for(let p of studies){
   if(p.verdict==='pending')continue;
   const title=p.sheet==='local01'?info('Punto de calle','Street sample'):p.sheet==='curb01'?info('Calle y acera','Street and sidewalk'):p.sheet==='edge01'?info('Otro ángulo','Follow-up angle'):info('Revisión del lugar','Site review');
   const label=p.verdict==='hold'?info('En pausa','Hold'):info('Alcance limitado','Limited scope');
   s+=subhead(title)+note(label+' · '+p.sheet.toUpperCase()+' · '+info('Notas en inglés','Field notes'),p.verdict==='hold'?'hold':'');
   if(p.sheet==='local01'||p.sheet==='curb01'){
      s+=dl([[info('Punto observado','Review point'),latlon(p.x,p.z)],[info('Celda','Cell'),gridName(...grid(p.x,p.z))]])+
         textP(info('Solo el tramo que se ve. Las condiciones pueden cambiar a lo largo de la misma calle.','Visible stretch only. Conditions may vary along the same street.'),'meta')
   }
   s+=textP(p.observation)+detail(info('Qué se cuestionó','What the reviewer challenged'),textP(p.challenge));
   s+='<h3>'+info('Decisión para modelar','Modeling decision')+'</h3>'+textP(p.action);
   for(let k of p.frames){let v=evidence.frames[k];s+=studyImage(v,labelsPhoto(k)+' · '+metres(v.rangeM),k)}
   if(p.frames.length&&manifest.embeddedPhotos)s+=textP(info('Toca una vista para ampliarla. El título de la foto enlaza al original en Mapillary.','Tap a photo to enlarge. Its title opens the original on Mapillary.'),'meta')
 }
 return s
}
function previousAsset(key,inventory){
 const v=inventory.assets[key];
 if(!v)return '';
 let title=v.name||v.ref;
 let s='<h3>'+esc(title)+'</h3>'+textP(v.note);
 if(v.levels)s+=textP(info('Pisos del registro','Registered levels')+' · '+v.levels,'meta');
 s+=textP(v.register,'meta');
 let pics=(v.documents||[]).map(k=>inventory.rows[k]).filter(Boolean);
 if(pics.length)s+=detail(info('Referencias del proyecto','Project sources')+' · '+pics.length,
   pics.map(p=>studyImage(p,(p.scope==='scene context'?info('Contexto','Context'):p.source)+' · '+p.title)).join(''),pics.length<4);
 return s
}
async function projectBody(id){
 let r=await readData('register'),v=r.assets[id];
 return '<h1>'+esc(v.name)+'</h1>'+note(info('Esta obra usa un identificador del proyecto. No se enlaza automáticamente a la huella más cercana.','This asset has a custom project key. No automatic nearest-building match.'))+
  previousAsset(id,r)+dl([[info('Clave','Key'),id],[info('Coordenadas','Coordinates'),latlon(v.x,v.z)],[info('Fuente','Model file'),v.source]])+
  scopedFeatures(locate(v.x,v.z,145),info('A 145 m','Within 145 m'))
}
function closeBlock(f,details,index){
 const id=f[0],[sq,streets]=details;
 const assigned=(index[id]||[]).map(i=>all[i]);
 const checks=extras.blockRoofs[id]||0;
 const buildings=assigned.filter(o=>o[6]>0);
 const unknown=buildings.filter(o=>o[6]===4).length;
 const inferred=buildings.filter(o=>o[6]===3).length;
 let s='<h1>'+info('Manzana ','Block ')+esc(id)+'</h1>'+textP(heading(f[1])+' · '+fmt(sq)+' m²','meta');
 s+=textP(info('Unidad de trabajo delimitada por calles. Confirma su perímetro y sus entradas.','Work area enclosed by streets. Check the perimeter and entrances.'));
 s+=dl([[info('Objetos asignados','Assigned features'),fmt(assigned.length)],
        [info('Edificios OSM','OSM buildings'),fmt(buildings.length)],
        [info('Sin altura ni pisos','Height and levels unknown'),unknown?fmt(unknown):null],
        [info('Pisos inferidos','Inferred floor counts'),inferred?fmt(inferred):null],
        [info('Cubiertas por comprobar','Roof checks'),fmt(checks)]]);
 if(extras.stripChecks[id]){
   s+=note(info('La forma es estrecha o irregular. Comprueba si hay mediana, isleta, canal o sendero. Sigue ambas orillas y verifica los cruces a distinto nivel antes de situar edificios.','The shape is narrow or irregular. Check for a median, traffic island, canal or path. Follow both sides and verify grade separation before placing buildings.'),'hold');
 }
 if(checks){
   s+=note(info('Compara los puntos rosados con dos vistas fechadas y el perímetro de OSM. Pueden ser anexos, cambios recientes o errores. Cuenta viviendas solo con una fuente independiente.','Compare the pink marks with two dated views and OSM outlines. They may be additions, recent changes or errors. Count dwellings only from an independent source.'),'warn');
   s+=button('tray',info('Ver posibles cubiertas','Show potential roofs'),'tour','gaps');
 }else if(!assigned.length){
   s+=note(info('Empieza por un recorrido de las calles de borde. Confirma el uso del suelo, los accesos y el relieve antes de representar un solar vacío.','Start by surveying the perimeter streets. Verify land use, entrances and terrain before representing a vacant lot.'),'warn');
 }else if(!buildings.length){
   s+=note(info('Comprueba el uso de suelo y el acceso desde cada esquina. Revisa si hay edificios sin contorno.','Check land use and access at each corner. Look for buildings missing an outline.'));
 }else{
   s+=note(info('Empieza por la base y las medianeras. Revisa plantas bajas, desniveles y separación de las torres desde dos ángulos.','Start with podiums and shared walls. Compare ground floors, level changes and tower spacing from two angles.'));
 }
 s+=subhead(info('Bordes viales','Road edges'))+linkList(streets,streets.length);
 s+=scopedFeatures(assigned,info('Asignación de trabajo','Work assignment'),false,true);
 let rest=assigned.filter(f=>!f[6]);
 if(rest.length)s+=detail(info('Otros elementos','Other features')+' · '+fmt(rest.length),linkList(rest.map(r=>r[0]),rest.length));
 return s
}
function rampBody(f,d){
 let s='<h1>'+info('Conector ','Connector ')+esc(f[0])+'</h1>'+textP(heading(f[1]),'meta')+
 note(info('Sigue la rampa entre sus dos empalmes. Revisa sentidos, carriles, bifurcaciones y drenaje bajo cada puente.','Follow the ramp between joins. Inspect direction, lanes, splits and drainage below every bridge.'));
 for(let role of uniq(d.map(a=>a[1])))s+=subhead(role)+linkList(d.filter(a=>a[1]===role).map(a=>a[0]),36);
 return s
}
function crossingBody(f,r){
 let [a,b,mode,observation,node]=r;
 let s='<h1>'+info('Cruce ','Crossing ')+esc(f[0])+'</h1>'+textP(heading(f[1])+' · '+latlon(f[2],f[3]),'meta');
 s+=note(info('Dos líneas coinciden en planta. Comprueba la separación vertical, el nodo y los movimientos permitidos.','Plan overlap. Check vertical separation, shared nodes and permitted movements.'),'warn');
 s+=dl([[info('Tipo','Type'),mode],[info('Evidencia','Evidence'),observation],[info('Nodo compartido','Common node'),node?'n'+node:'—']]);
 s+=linkList([a,b]);
 s+=textP(mode==='water'?info('Conserva la continuidad del cauce bajo la vía. Verifica las bocas de la alcantarilla y el gálibo sin conectar la calzada al agua.','Keep the channel continuous below the road. Check culvert mouths and clearance without connecting the road to the water.'):
    info('Sigue cada llegada y salida en el sentido permitido. Verifica rampas, escalones, señales y accesos físicos en ambos lados.','Trace arrivals and exits in the tagged direction. Check ramps, steps, signals and access on both sides.'));
 return s
}
function transitBody(p){
 let s=subhead(info('Conexiones de transporte','Transit links'));
 if(p.check)for(let [line,name,offset,type]of p.check){
  s+=note('L'+line+' · '+name+' · '+metres(offset)+' · '+hazardKind(type),offset>60?'hold':'');
  s+=textP(info('Distancia horizontal a un punto oficial de 2022. No indica dónde mover los accesos.','Horizontal offset to a 2022 official point. It does not indicate where to move entrances.'),'meta')
 }
 if(p.roles.length)s+=detail(info('Rutas en OSM','OSM routes')+' · '+p.roles.length,p.roles.map(([rid,ord,role])=>textP(role+' '+ord,'meta')+link(osm(rid),rid)).join(''));
 if(p.prior?.length){
   let old=note(info('Archivo de 2016. No confirma servicio, nombre actual, costado de la calle ni ubicación del refugio.','2016 archive. Does not confirm service, current name, road side or shelter location.'),'warn');
   for(let [sid,name,d]of p.prior)old+=textP(name+' · '+metres(d)+' · PT-'+sid);
   old+=link('https://github.com/merlos/panatrans-dataset/tree/3064df0e992112cd9e5b00515689525e2a526433','Panatrans-dataset © www.panatrans.org contributors, distributed under Open Database License');
   s+=detail(info('Paradas históricas cercanas','Nearby historical stops')+' · 2016',old)
 }
 let out='';
 for(let [type,items]of Object.entries(p.leads||{})){
    if(!items.length)continue;out+='<h3>'+esc(type)+'</h3>';
    for(let a of items)out+=btnRef(a.ref,a.ref+' · '+metres(a.gap))+' '
 }
 s+=detail(info('Elementos cercanos','Nearby features'),textP(info('La proximidad no demuestra transbordo, acceso ni acera continua.','Nearness cannot establish a transfer, entrance or uninterrupted walkway.'),'meta')+out);
 return s
}
function decision(f,d){
 const a=d[2],kind=f[4],tag=d[14]||[],has=v=>tag.includes(v),parts=[];
 if(f[6]){
   if(f[6]===3)parts.push(info('Solo para un volumen provisional. No presentar como un conteo real ni como altura en metros.','For a reversible mass only. Do not publish this as a measured floor count or metric height.'));
   if(f[6]===4)parts.push(info('Mantén el contorno y busca otra vista antes de decidir la altura.','Keep the mapped outline and find another view before deciding the height.'));
   if(f[6]===2)parts.push(info('El número de pisos está registrado. La altura entre ellos sigue sin medirse.','The floor count is tagged. The floor-to-floor height is still unmeasured.'));
   if(has('tall-review')||has('landmark-review')||has('mall-review'))parts.push(info('Modelado individual. Contrasta zócalo, retiros, relieves, balcones, núcleo y remate en varias vistas.','Model individually. Compare podium, setbacks, relief, balconies, core and crown across views.'));
   if(has('mall-review'))parts.push(info('Verifica patios, atrios, cubiertas, dársenas y accesos de servicio.','Verify courts, atria, roof spans, drop-offs and service access.'));
   if(d[11]!=null&&d[11]<3)parts.push(info('Comprueba los muros compartidos. No abras un paso entre edificios por una separación del dibujo.','Check party walls. A drawing gap does not justify a passage between buildings.'));
   if(!f[5])parts.push(info('Solo existe un punto. Hace falta una planta comprobada.','Point only. Verify a footprint first.'))
 }
 if(has('bridge')||has('tunnel'))parts.push(info('Separa tablero, apoyos, gálibo, terreno y agua. Alinea los dos extremos antes de añadir detalles.','Separate deck, supports, clearance, ground and water. Tie in both ends before detailing.'));
 if(has('ramp')||has('toll'))parts.push(info('Comprueba entradas y salidas, carriles que se incorporan, barreras y bifurcaciones.','Check entrances, exits, merge lanes, barriers and forks.'));
 if(has('transit'))parts.push(info('Distingue parada, plataforma y acceso. Sigue la acera desde el cruce más próximo.','Separate stop, platform and entrance. Trace the sidewalk from the nearest crossing.'));
 if(has('road')||has('walk')||has('cycle'))parts.push(info('Comprueba en ambos sentidos el pavimento, separadores, aceras, cruces, accesibilidad, sombra, ciclovías y desagües.','Check paving, dividers, sidewalks, crossings, accessibility, shade, bike separation and drainage in both directions.'));
 if(has('vegetation')||has('park-sport'))parts.push(info('Marca recorridos, claros, bordes, copas y mobiliario. Confirma especies y equipamiento antes de repetirlos.','Trace paths, clearings, edges, canopy and furniture. Verify species and equipment before repeating them.'));
 if(!parts.length)parts.push(info('Verifica la forma y la posición a nivel de calle. Separa las etiquetas de las suposiciones.','Verify form and position from the street. Keep tags separate from assumptions.'));
 return '<ul>'+parts.map(a=>'<li>'+esc(a)+'</li>').join('')+'</ul>'
}
async function featureBody(key){
 const f=byID.get(key),d=await detailsOf(f);
 if(f[4]===31)return crossingBody(f,d);
 if(f[4]===32)return closeBlock(f,d,await readData('blockindex'));
 if(f[4]===33)return rampBody(f,d);
 let [version,date,t,block,road,gap,area,ele,floors,h,pred,dist,near,scope,flags,views,profile,dir,m,alerts,sample]=d;
 let out='<h1>'+esc(labelFor(f))+'</h1>'+textP(heading(f[1])+' · '+key+' v'+version,'meta');
 if(extras.geometryHolds[key])out+=note(extras.geometryHolds[key]==='point'?
   info('Hay un punto sin perímetro. Confirma el contorno con evidencia abierta antes de modelar.','Point without a perimeter. Verify the footprint with open evidence before modeling.'):
   info('Contorno no válido en la versión de OSM estudiada. Se conservó la línea para revisarla. Mantén el volumen en espera.','This OSM revision has an invalid footprint. Only the line was kept. Hold the volume for review.'),'hold');
 if(scope)out+=note(info('Área adicional del conector. El número de tarea solo identifica al responsable.','Supplementary corridor. The issue identifies work ownership only.'));
 out+=axisCard(f);
 if(f[6])out+='<div class="sample">'+swatch(color[f[6]])+'<strong>'+esc(labels()[f[6]])+'</strong></div>';
 if(pred)out+=note(info('Propuesta reversible de ','Reversible proposal of ')+pred+info(' pisos. Requiere una foto del frente.',' floors. A frontage view is still required.'),'warn');
 if(f[7]===5)out+=note(info('El modelo tiene una revisión pendiente. Conserva el bloqueo.','Project evidence hold. Keep the restriction in place.'),'hold');
 out+=dl([[info('Estado 3D','3D status'),stagesText()[f[7]]],[info('Altura OSM','OSM height'),h?metres(h):null],[info('Pisos OSM','OSM floors'),floors],
  [info('Planta','Plan area'),area?fmt(area,1)+' m²':null],[info('Longitud en el área','Length in scope'),m?metres(m):null],
  [info('Cara superior satelital','Satellite surface'),dm(f[10])],[info('Terreno estimado','Estimated ground'),dm(f[11])],
  [info('Cota en OSM','OSM elevation'),ele!=null?dm(ele):null],[info('Coordenadas','Coordinates'),latlon(f[2],f[3])],
  [info('Celda','Cell'),gridName(...grid(f[2],f[3]))]]);
 if(sample?.length)out+=detail(info('Cómo se infirió','How this was inferred'),textP(info('Viviendas comparables con pisos etiquetados. Esta propuesta no autoriza fachadas ni medidas adicionales.','Nearby comparable homes with tagged floor counts. This gives no façade design or further dimensions.'),'meta')+sample.map(([r,d,l,k])=>row('feat',r,r,metres(d)+' · '+k,l+' '+info('pisos','floors'))).join('')+button('explain',info('Método y límites','Method and limits'),'tour'));
 if(alerts?.length)out+=note(info('Revisar','Check')+' · '+alerts.join(', '),'warn');
 const ev=await readData('evidence');
 out+=storyFor(key,ev);
 out+=parkList(extras.green.refs[key]||[])+streetGroup(key);
 if(photo.bound[key]){
   const a=await readData('register');
   out+=subhead(info('Registro del proyecto','Project record'))+textP(info('Fuentes de una versión anterior. Se contabilizan aparte de las fotos del nuevo estudio.','Sources from a previous release, counted separately from the new visual review.'),'meta')+
        (a.bindings[key]||[]).map(k=>previousAsset(k,a)).join('')
 }
 if(flags.includes('transit')){let a=(await readData('transit'))[key];if(a)out+=transitBody(a)}
 if(profile)out+=roadProfile(profile);
 out+=subhead(info('Qué modelar','What to model'))+decision(f,d);
 if(block)out+=row('feat',block,info('Manzana propuesta','Candidate block'),block);
 if(road)out+=row('feat',road,labelFor(byID.get(road)),info('Vía con nombre cercana','Nearby named road'),metres(gap));
 if(near)out+=row('feat',near,labelFor(byID.get(near)),info('Edificio cercano','Nearby building'),metres(dist));
 if(views?.length){
  out+=detail(info('Ángulos por comprobar','Unreviewed angles')+' · '+views.length,textP(info('Selección por distancia y orientación. Sin confirmar identidad, contenido ni reutilización.','Candidates by distance and direction. Identity, content and reuse are unverified.'),'meta')+
   views.map(([id,aim,gap,day,pano])=>'<p class="meta">'+link(photoURL(id),day+' · '+metres(gap)+' · '+Math.round(aim)+'° ↗')+'</p>').join(''))
 }
 out+=detail(info('Etiquetas de OpenStreetMap','OpenStreetMap tags'),dl(Object.entries(t))+textP(key+' v'+version+' · '+date,'meta'));
 out+='<p>'+link(osm(key),info('Abrir OpenStreetMap','Open OpenStreetMap')+' ↗')+'</p>';
 out+=button('cell',SVG('mapicon')+info('Abrir celda de 125 m','Open 125 m cell'),'tour',gridName(...grid(f[2],f[3]))+'~'+f[1]);
 return out
}
async function renderSheet(reset=true){
 const id=++bodyID,k=target.key;
 issueTools();
 const box=$('body');
 if(reset)box.scrollTop=0;
 let content='';
 if(target.type==='area')content=areaBody(+k);
 else if(target.type==='place')content=placeBody(k);
 else if(target.type==='lead')content=locationBody(k);
 else if(target.type==='gov')content=officialBody(k);
 else if(target.type==='cell')content=await cellBody();
 else if(target.type==='roof')content=roofBody();
 else{
   if(reset)box.innerHTML='<h1>'+esc(taskTitle())+'</h1><div class="spinner"></div>';
   content=target.type==='project'?await projectBody(k):await featureBody(k)
 }
 if(target.type==='feat'||(target.type==='area'&&+k>=139)){
   const local=target.type==='area',group=await readData('shared');
   if(bodyID!==id)return;
   content+=coordination(k,group,local)
 }
 if(bodyID!==id)return;
 const lines=fieldCommands().map(s=>'<code class="lookup">'+esc(s)+'</code>').join('');
 content+=detail(info('Consultar sin conexión','Use the offline kit'),textP(info('Los datos de esta página están integrados. Para obtener los archivos de trabajo, usa el paquete Open PTY y elige una de estas consultas.','This page includes its own data. For the working files, open the Open PTY kit and choose a query below.'),'meta')+lines);
 box.innerHTML=content;
 if(reset)box.scrollTop=0;
 document.title=taskTitle()+' · Open PTY';
 if(target.type==='area'&&+k>=139){
   const e=await readData('evidence'),a=e.areas[k];
   if(bodyID!==id||!$('reviewArea')||!a)return;
   let s='';
   if(a.strategy)s+=textP(a.strategy);
   if(a.audit)s+=subhead(info('Crítica','Critique'))+textP(a.audit);
   if(a.extra)s+=textP(a.extra);
   if(a.street)s+=subhead(info('A nivel de calle','At street level'))+textP(a.street);
   for(let job of a.queue||[])s+=textP(job.task)+job.refs.map(k=>btnRef(k)).join(' ');
   if(s)$('reviewArea').innerHTML=detail(info('Decisiones de campo · EN','Field decisions'),s)
 }
}

function coordination(k,tasks,local=false){
 const list=(local?tasks.areas:tasks.refs)[k];
 if(!list?.length)return '';
 let html=textP(info('Coordina la geometría y el relieve con los otros equipos. Cada control tiene el mismo código en ambas fichas.','Coordinate geometry and terrain with adjacent teams. Both records use the same check code.'),'meta');
 const desc={join:['Nudo compartido','Shared node'],cut:['Cambio de equipo','Work split'],levels:['Cruce','Crossing'],contact:['Edificios contiguos','Adjacent buildings'],connector:['Intercambio','Interchange'],edge:['Objeto en el límite','Boundary feature']};
 let byKind={};
 for(let key of list)(byKind[tasks.jobs[key].kind]??=[]).push(key);
 for(let [kind,keys] of Object.entries(byKind)){
   let body=textP(tasks.kinds[kind][1],'meta');
   for(let key of keys.slice(0,local?4:24)){
     let v=tasks.jobs[key];
     body+='<h3>'+esc(key)+'</h3>'+textP(v.note)+v.owners.map(n=>button('area','#'+n+' '+esc(heading(n)),'chip',n)).join(' ')+
       '<div>'+uniq([v.record,...v.refs]).filter(r=>r&&r!==k).map(r=>btnRef(r)).join(' ')+'</div>';
   }
   if(keys.length>(local?4:24))body+=textP(info('Lista completa en shared-edges.csv del corregimiento.','Full list in the district shared-edges.csv.'),'meta');
   html+=detail(info(...desc[kind])+' · '+fmt(keys.length),body)
 }
 return detail(info('Trabajo compartido · EN','Shared work')+' · '+fmt(list.length),html)
}
