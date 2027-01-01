"use strict";
// Source registry and bounded on-demand decompression, entirely offline.
const $=id=>document.getElementById(id);
const manifest=JSON.parse($('manifest').textContent);
const can=$('plan'),ctx=can.getContext('2d',{alpha:false});
const SVG=(id)=>'<svg class="ic" aria-hidden="true"><use href="#'+id+'"/></svg>';
const esc=value=>String(value??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const norm=s=>String(s||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const clamp=(x,a,b)=>Math.min(Math.max(a,x),b);
const color=['#426373','#006e5e','#3075ac','#dfa01d','#a44960'];
const stages=['#abb4bd','#91a5b4','#91a5b4','#238c96','#5f4291','#b74464'];
const zones={133:'#096fab',134:'#ae395d',135:'#906716',136:'#b55722',137:'#77539e',138:'#10735e'};
const regionIDs=Object.keys(zones).map(Number);
const phone=()=>matchMedia('(max-width:830px)').matches;
let lang='es',view='evidence',showGaps=false,showPhotos=true,showBlocks=false,showCells=false,showChecks=false,showGov=false,showLinks=false,showLabels=true;
let filter='',stateFilter=0,smallKey=phone(),ready=false,tourOnly=false;
let target={type:'area',key:132},guide=null,all=[],linework=[],naming={},geo,areas,places,lead,photo,prosp,extras,office={},ratios={},mask=[],metro={},index={},bodyID=0,project={};
let width=0,height=0,dpr=1,worldX=1000,worldZ=-4900,ppm=.035;
let frameRequest=0,lastScale=0,img,background='',isLoading=false,moving=false,selectedRoad='',frameNo=0,seenAt=0,userMoved=false;
const byID=new Map(),localTiles=new Map(),tasks=new Map(),flags=new Map(),nearPhotos=[],inner=[],blockSites=new Map(),groupRef=new Map(),adminPaths=new Map();
const info=(es,en)=>lang==='es'?es:en;
const fmt=(n,d=0)=>n==null?'—':Number(n).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
const metres=(n,d=1)=>n==null?'—':fmt(n,d)+' m';
const dm=n=>n==null||n===-32768?'—':metres(n/10);
const keyName=()=>info('Atlas de barrios','Neighborhood atlas');
const heading=n=>Number(n)===132?info('Ciudad de Panamá','Panama City'):areas[n]?.label||String(n);
const osm=r=>/^([nwr])\d+$/.test(r)?'https://www.openstreetmap.org/'+({n:'node',w:'way',r:'relation'}[r[0]])+'/'+r.slice(1):'';
const github=n=>Number.isInteger(Number(n))&&n>0?'https://github.com/Rolilink/open-pty/issues/'+Number(n):'';
const photoURL=id=>/^\d+$/.test(id)?'https://www.mapillary.com/app/?pKey='+id:'';
const localize=a=>a?info(a[0],a[1]):'';
const uniq=xs=>[...new Set(xs)];
const dist=(x,z,a,b)=>Math.hypot(x-a,z-b);
const latlon=(x,z)=>(8.97-z/110601).toFixed(6)+', '+(-79.52+x/109967).toFixed(6);
const grid=(x,z)=>[Math.floor(x/125),Math.floor(z/125)];
const gridName=(i,j)=>i+','+j;
const getBounds=g=>g?g.bbox:null;
const box=(x,z,r)=>[x-r,z-r,x+r,z+r];
const pad=(rect,a)=>[rect[0]-a,rect[1]-a,rect[2]+a,rect[3]+a];
const intersect=(a,b)=>a[0]<=b[2]&&a[2]>=b[0]&&a[1]<=b[3]&&a[3]>=b[1];
const inside=(x,z,bb)=>x>=bb[0]&&x<=bb[2]&&z>=bb[1]&&z<=bb[3];
const ownerOf=n=>areas[n]?.epic;
const areaMatches=(n,p)=>p===132||n===p||ownerOf(n)===p;
const face=(v)=>v==='inferred'?3:v==='height'?1:v==='levels'?2:4;
const swatch=(col,style='')=>'<i class="swatch '+style+'" style="--swatch:'+col+'"></i>';
const labels=()=>[info('Sin dato','None'),info('Altura en metros','Tagged height'),info('Solo pisos','Floor count only'),info('Pisos inferidos','Inferred floors'),info('Altura sin resolver','Height unknown')];
const stagesText=()=>[info('Sin vínculo 3D','No 3D link'),info('Volumen base','Base mass'),info('Vía base','Base road'),info('Pase rápido','Quick pass'),info('Detallado','Detailed'),info('En espera','On hold')];
const categories=()=>lang==='es'?["Contexto","Agua","Cauce","Vegetación","Parque o cancha","Pavimento","Edificio","Parte de edificio","Barrera","Paso peatonal","Escalera","Ciclovía","Vía local","Calle","Avenida","Autopista","Ramal","Vía férrea","Aeropuerto","Parada","Cruce","Semáforo","Árbol","Mobiliario","Punto","Lugar","Desagüe","Hito por revisar","Edificio alto","Centro comercial","Metro","Cruce por revisar","Manzana","Grupo de rampas"]:["Context","Water","Watercourse","Vegetation","Park or court","Paving","Building","Building part","Barrier","Walkway","Stairs","Cycleway","Local road","Street","Avenue","Expressway","Ramp","Rail","Airport","Stop","Crossing","Signal","Tree","Furniture","Point","Place","Drain","Landmark lead","Tall building","Mall","Metro","Crossing check","Block","Ramp group"];
const namesFilter=()=>lang==='es'?['Edificios','Viviendas','Edificios altos','Hitos','Centros comerciales','Edificios públicos','Industria','Parques y deporte','Calles','Rampas','Puentes','Túneles','Ciclovías','Caminos a pie','Escaleras','Transporte','Metro','Bus','Cruces','Semáforos','Accesibilidad','Agua','Drenaje','Vegetación','Estacionamiento','Patrimonio','Peajes','Obras','Aeropuerto','Mobiliario','Tráfico']:['Buildings','Housing','High-rises','Landmarks','Malls','Public facilities','Industry','Parks and sports','Streets','Ramps','Bridges','Tunnels','Cycleways','Walking paths','Stairs','Public transit','Metro','Bus','Crossings','Signals','Accessibility','Water','Drainage','Vegetation','Parking','Heritage','Tolls','Construction','Airport','Street furniture','Traffic'];
const labelFor=f=>naming[f?.[0]]||categories()[f?.[4]]||'';
const activeArea=()=>{
 if(target.type==='area')return Number(target.key);
 if(target.type==='place')return places[target.key]?.owner;
 if(target.type==='lead')return lead[target.key]?.owner;
 if(target.type==='gov')return office[target.key]?.owner;
 if(target.type==='project')return project[target.key]?.owner;
 if(target.type==='cell')return target.owner;
 if(target.type==='roof')return target.owner;
 return byID.get(target.key)?.[1]||132;
};
const allowedHosts=new Set(['www.openstreetmap.org','openstreetmap.org','www.mapillary.com','mapillary.com','github.com','commons.wikimedia.org','www.geonames.org','geonames.org','download.geonames.org','creativecommons.org','www.datosabiertos.gob.pa','datosabiertos.gob.pa','www.inec.gob.pa','doi.org','cdla.dev','dataspace.copernicus.eu','www.opentopography.org','opendefinition.org','www.opendefinition.org','download.geofabrik.de','esa-worldcover.org','opendatacommons.org','registry.opendata.aws']);
function url(s){try{const u=new URL(s);if(u.protocol==='https:'&&allowedHosts.has(u.hostname)&&!u.username&&!u.password)return u.href}catch{}return ''}
function link(href,label,cls=''){let u=url(href);return u?'<a href="'+esc(u)+'" class="'+esc(cls)+'" rel="noopener noreferrer">'+esc(label)+'</a>':esc(label)}
function button(act,label,cls='',value='',attrs=''){return '<button data-act="'+esc(act)+'" data-value="'+esc(value)+'" class="'+esc(cls)+'" '+attrs+'>'+label+'</button>'}
function icon(id,act,title,value=''){return button(act,SVG(id),'icon',value,'title="'+esc(title)+'" aria-label="'+esc(title)+'"')}
function row(type,k,s,sub='',n='',flair='',attr=''){return button(type,flair+'<span class="copy">'+esc(s)+(sub?'<small>'+esc(sub)+'</small>':'')+'</span>'+(n!==''?'<span class="n">'+esc(n)+'</span>':'')+SVG('right'),'row',k,attr)}
function textP(p,cls=''){return p?'<p class="'+cls+'">'+esc(p)+'</p>':''}
function note(p,cls=''){return textP(p,'note '+cls)}
function subhead(p){return '<h2>'+esc(p)+'</h2>'}
function dl(rows){return '<dl>'+rows.filter(([a,b])=>b!==null&&b!==undefined&&b!=='').map(([a,b])=>'<div><dt>'+esc(a)+'</dt><dd>'+esc(b)+'</dd></div>').join('')+'</dl>'}
function detail(title,inner,open=false){return '<details'+(open?' open':'')+'><summary>'+esc(title)+'</summary>'+inner+'</details>'}
function btnRef(k,label){return byID.has(k)?button('feat',esc(label||k),'chip',k):link(osm(k),label||k)}
const sleepFrame=()=>new Promise(r=>requestAnimationFrame(r));
let toastTimeout;
function toast(txt,ms=2300){clearTimeout(toastTimeout);$('notice').textContent=txt;$('notice').hidden=false;toastTimeout=setTimeout(()=>$('notice').hidden=true,ms)}
function fatal(err){console.error(err);$('progress').hidden=false;$('progress').innerHTML='<strong>'+info('No se pudo abrir el atlas','The atlas could not open')+'</strong>'+textP(info('Descarga el archivo completo y ábrelo con una versión reciente de Safari, Chrome o Firefox.','Download the complete file and open it in a recent release of Safari, Chrome or Firefox.'))}
function packet(n){const el=$('p-'+n);if(!el)throw new Error('Missing atlas data '+n);return el.textContent}
const packed=new Map();
function readData(name){
 if(packed.has(name)){let k=packed.get(name);packed.delete(name);packed.set(name,k);return k}
 let promise=(async()=>{
  if(!('DecompressionStream' in window))throw new Error('This browser has no local gzip support');
  let s=packet(name);
  let bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  let stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  let obj=await new Response(stream).json();return obj
 })();
 packed.set(name,promise);
 if(packed.size>24)packed.delete(packed.keys().next().value);
 return promise
}
let bgOrder=0;
async function basemap(name){
 if(background===name&&img)return;
 const stamp=++bgOrder;
 let image=new Image();image.src='data:image/webp;base64,'+packet(name);
 await image.decode();
 if(stamp===bgOrder){img=image;background=name;redraw()}
}
function nearByRect(rect){
 const result=[];
 for(let j=Math.floor(rect[1]/2000);j<=Math.floor(rect[3]/2000);j++)for(let i=Math.floor(rect[0]/2000);i<=Math.floor(rect[2]/2000);i++){
  const k=i+'_'+j;
  if(localTiles.has(k))result.push(...localTiles.get(k))
 }
 return result
}
function addTo(table,key,value){if(!table.has(key))table.set(key,[]);table.get(key).push(value)}
function locate(x,z,r){return nearByRect(box(x,z,r)).map(i=>all[i]).filter(f=>dist(f[2],f[3],x,z)<=r)}
function areaList(n){return Object.values(areas).filter(a=>a.epic===Number(n)).sort((a,b)=>a.label.localeCompare(b.label,'es'))}
function areaPlaces(n){return Object.keys(places).filter(k=>areaMatches(places[k].owner,n)).sort((a,b)=>places[a].name.localeCompare(places[b].name,'es'))}
function singleSource(k){return (k||'').startsWith('gn')?'https://www.geonames.org/'+k.slice(2)+'/':osm(k)}
function localPhoto(r){return !!photo.index[r]||!!photo.bound[r]}
function pathSite(x,z,key,r){return {x,z,key,r}}
function taskTitle(){const n=target.key;
 if(target.type==='area')return heading(n);
 if(target.type==='place')return places[n]?.name;
 if(target.type==='feat')return labelFor(byID.get(n))+' · '+n;
 if(target.type==='lead')return lead[n]?.name;
 if(target.type==='project')return project[n]?.label;
 if(target.type==='gov')return office[n]?.place;
 if(target.type==='roof')return info('Cubierta por comprobar','Roof to verify')+' '+n;
 return info('Cuadrícula','Grid')+' '+n
}
function prepare(){
 for(let j=0;j<all.length;j++){
  const f=all[j],id=f[0];byID.set(id,f);addTo(localTiles,f[12],j);
  if(f[4]===32)addTo(tasks,f[1],id);
  if(photo.index[id])nearPhotos.push(j);
 }
 for(let p of photo.projects)project[p.key]=p;
 for(let k in places)if(places[k].issue)groupRef.set(String(places[k].issue),k);
 for(let n in areas)if(areas[n].outline)adminPaths.set(+n,decodePath(areas[n].outline));
 for(let [id,g]of linework)inner.push([id,decodePath(g)]);
 geo.filters.forEach((s,i)=>flags.set(s,1<<i));
}
async function detailsOf(f){return (await readData('d'+f[12]))[f[0]]}

const axes={
 mass:['Altura','Height','building',''],
 facade:['Fachada','Façade','building','facade'],
 roof:['Techo','Roof','building','roof'],
 lanes:['Carriles','Lanes','road','lanes'],
 width:['Ancho de calle','Road width','road','width'],
 paving:['Pavimento','Road surface','road','paving'],
 shade:['Alumbrado vial','Street lighting','road','lighting'],
 sidewalk:['Acera en la vía','Sidewalk tag','road','pedestrian'],
 cycleway:['Bicicleta en la vía','Cycling tag','road','bicycle'],
 crossing:['Cruce y accesibilidad','Crossing access','crossing','accessible'],
 step:['Escaleras y acceso','Stair access','stairs','accessible'],
 foot:['Pavimento peatonal','Walkway paving','walk','paving'],
 stop:['Acceso en paradas','Stop access','transit','accessible'],
 tree:['Detalle vegetal','Vegetation detail','vegetation','trees']
};
let axis='mass',checklist;
function axisName(){return localize(axes[axis])}
function inScope(f){
 const part=axes[axis];
 if(!part||axis==='mass')return f[6]>0;
 if(['road','walk','cycle'].includes(part[2])&&f[5]!==1)return false;
 return !!(f[8]&flags.get(part[2]))
}
function classification(f){
 if(axis==='mass')return f[6];
 if(!inScope(f))return 0;
 return (f[13]&checklist.index[axes[axis][3]])?1:4
}
function chooseAxes(){
 return '<div class="choices">'+Object.entries(axes).map(([k,v])=>button('axis',esc(localize(v)),'',k,'aria-pressed="'+(axis===k)+'"')).join('')+'</div>'
}
function aspectNotes(){
 if(axis==='mass')return '';
 const msg=info('Estas cifras miden etiquetas específicas. Una marca negativa, como sidewalk=no, también aporta información. Un dato ausente no demuestra que falte el elemento.','Counts use specific tags, including negative values like sidewalk=no. A missing tag does not mean the feature is absent.');
 return textP(msg,'meta')
}
function axisCover(n){
 const [es,en,kind,key]=axes[axis],d=checklist.areas[n]?.[kind]||{};
 const total=d.count||0,hit=d[key]||0;
 return subhead(axisName())+textP(fmt(total)+' '+info('registros en este grupo.','records in scope.'),'meta')+
   stack([[info('Etiqueta presente','Tag present'),hit,color[1],1],[info('Sin etiqueta','Tag missing'),total-hit,color[4],4]])+
   aspectNotes()+button('layers',SVG('layers')+info('Cambiar detalle','Change attribute'),'tour')
}
function axisCard(f){
 if(!f||axis==='mass'||!inScope(f))return '';
 const state=classification(f),label=state===1?info('Etiqueta presente','Tag present'):info('Sin etiqueta','Tag missing');
 return '<div class="sample">'+swatch(color[state])+'<strong>'+esc(axisName())+' · '+label+'</strong></div>'+aspectNotes()
}
let cellRange={};
function cellRegions(i,j){return (cellRange[j]||[]).find(v=>i>=v[0]&&i<=v[1])?.[2]||[]}
function cellDisplayOwner(i,j,hint){
 let hits=cellRegions(i,j);
 if(hits.includes(+hint))return +hint;
 let primary=regional((i+.5)*125,(j+.5)*125);
 return hits.includes(primary)?primary:hits[0]
}
async function gridRecord(i,j){
 if(!cellRegions(i,j).length)return;
 let sheet=await readData('u'+Math.floor(i/16)+'_'+Math.floor(j/16));
 return sheet[((i%16+16)%16)+16*((j%16+16)%16)]
}
async function genuineRoof(key,owner,where){
 if(!/^[0-3]-[1-9]\d{0,6}$/.test(key)||where.length!==3||!where.every(Number.isFinite)||!inside(where[0],where[1],mapExtent))return null;
 let [x,z,size]=where;
 let xs=uniq([-.06,.06].map(m=>Math.floor((x+m)/2000)));
 let zs=uniq([-.06,.06].map(m=>Math.floor((z+m)/2000)));
 for(let ix of xs)for(let iz of zs){
   let k=ix+'_'+iz;
   if(!geo.gaps.includes(k))continue;
   let entry=(await readData('m'+k)).find(v=>v[2]===owner&&v[3]+'-'+v[4]===key&&v[5]===size&&v[0]/10===x&&v[1]/10===z);
   if(entry)return {type:'roof',key,owner,x:entry[0]/10,z:entry[1]/10,area:entry[5]}
 }
 return null
}
