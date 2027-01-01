// Only validated IDs and numbers may influence a deep link.
let phrases=[],options=[],focusIndex=0,hashWritten='',searchReady=false;
function searchRows(){
 phrases=[];
 function push(type,key,name,owner,issue,score,qual=''){
   const note=owner?areas[owner]?.label:'';
   phrases.push([type,key,name,owner,issue,score,norm(name),norm(name+' '+(note||'')+' '+qual)])
 }
 for(let a of Object.values(areas))push('area',a.id,a.label,a.epic,a.id,0,a.id===132?'panama city panama':a.id===135?'canal zone oeste arraijan puentes':'');
 for(let [key,p]of Object.entries(places))push('place',key,p.name,p.owner,p.issue,1,key+' '+p.local);
 for(let [id,v]of Object.entries(project))push('project',id,v.label,v.owner,0,2);
 for(let [id,v]of Object.entries(office))push('gov',id,v.place,v.owner,0,5,id);
 for(let [id,v]of Object.entries(naming)){
   let f=byID.get(id);if(!f)continue;
   const sk=extras.streets.byRef[id];
   push('feat',id,v,f[1],0,f[6]||f[4]>=25?2:3,id+(sk?' '+extras.streets.groups[sk].aliases.join(' '):''))
 }
 searchReady=true
}
function entryTitle(o){
 const {type,key}=o;
 if(type==='area')return [heading(+key),(key===132?info('Ciudad','City'):key in zones?info('Zona','Zone'):info('Corregimiento','Corregimiento'))+' · #'+key];
 if(type==='place'){
  let p=places[key];return [p.name,heading(p.owner)+' · '+statusName(p.status)+(p.issue?' · #'+p.issue:'')]
 }
 if(type==='gov')return [office[key].place,office[key].source.toUpperCase()+' · '+heading(office[key].owner)];
 if(type==='project')return [project[key].label,'Open PTY · '+heading(project[key].owner)];
 if(type==='cell')return [info('Celda ','Grid ')+key,heading(o.owner)];
 if(type==='roof')return [info('Cubierta por verificar','Roof check'),'Microsoft · '+key];
 if(type==='lead')return [lead[key].name,key];
 let f=byID.get(key);
 return f?[labelFor(f),heading(f[1])+' · '+key]:[key,'']
}
function matches(q){
 q=q.trim();if(!q)return [...regionIDs.map(key=>({type:'area',key})),...['b2-3235','b2-3473'].filter(key=>places[key]).map(key=>({type:'place',key}))];
 let direct=q.replace(/^#/,'').trim();
 if(/^\d+$/.test(direct)){
   if(areas[direct])return [{type:'area',key:+direct}];
   if(/^(176|177|178)$/.test(direct))return areaPlaces(153).filter(k=>places[k].parent===+direct).map(key=>({type:'place',key}));
   if(groupRef.has(direct))return [{type:'place',key:groupRef.get(direct)}]
 }
 if(Object.hasOwn(extras.streets.groups,direct.toUpperCase()))return extras.streets.groups[direct.toUpperCase()].ways.slice(0,14).map(key=>({type:'feat',key}));
 if(places[direct])return [{type:'place',key:direct}];
 if(lead[direct]&&!byID.has(direct))return [{type:'lead',key:direct}];
 if(Object.hasOwn(photo.shared,direct)&&byID.has(photo.shared[direct]))return [{type:'feat',key:photo.shared[direct]}];
 if(byID.has(direct))return [{type:'feat',key:direct}];
 if(/^w?\d{6,}$/.test(direct)){
   let opts=['n','w','r'].map(p=>p+direct).filter(k=>byID.has(k)).map(key=>({type:'feat',key}));
   if(opts.length)return opts
 }
 let cell=direct.match(/^(-?\d{1,3})\s*,\s*(-?\d{1,3})$/);
 if(cell){
   let x=+cell[1],z=+cell[2],owner=cellDisplayOwner(x,z);
   if(owner)return [{type:'cell',key:gridName(x,z),owner}]
 }
 let term=norm(q);
 if(!term)return [];
 let words=term.split(' ').slice(0,7),found=[];
 for(let i=0;i<phrases.length;i++){
   let [type,key,name,owner,issue,rank,title,full]=phrases[i];
   if(!words.every(w=>full.includes(w)))continue;
   let score=(term===title?0:title.startsWith(term)?12:title.includes(term)?23:words.every(w=>title.includes(w))?32:47)+rank*2;
   if(owner===activeArea())score--;
   if(type==='place'&&places[key].anchor)score-=places[key].status.startsWith('OSM place')?2:1;
   if(photo.index[key])score-=1;
   found.push({type,key,owner,score,name})
 }
 found.sort((a,b)=>a.score-b.score||a.name.length-b.name.length||a.name.localeCompare(b.name,'es'));
 let out=[],counts={};
 for(let hit of found){
   if(hit.type==='feat'){
     let n=hit.owner+'-'+hit.name;
     if((counts[n]||0)>=2)continue;
     counts[n]=(counts[n]||0)+1
   }
   out.push(hit);if(out.length>=36)break
 }
 return out
}
function search(){
 if(!ready)return;
 if(!searchReady)searchRows();
 const q=$('query').value.slice(0,150);
 options=matches(q);focusIndex=options.length?0:-1;
 let el=$('matches');
 let text=q.trim()?'':'<p>'+info('Zonas y lugares','Zones and places')+'</p>';
 text+=options.map((a,i)=>{
   let [title,note]=entryTitle(a);
   return row('pickresult',i,title,note,'',SVG(a.type==='area'?'mapicon':'pin'),'id="hit-'+i+'" role="option" tabindex="-1" aria-selected="'+(i===0)+'"')
 }).join('');
 el.innerHTML=text||textP(info('Sin coincidencias. Prueba el corregimiento, un # de tarea o un ID de OSM.','No match. Try a corregimiento, an issue number or an OSM ID.'));
 el.hidden=false;el.scrollTop=0;$('query').setAttribute('aria-expanded','true');
 if(options.length)$('query').setAttribute('aria-activedescendant','hit-0');
 else $('query').removeAttribute('aria-activedescendant')
}
function closeSearch(){
 $('matches').hidden=true;$('query').setAttribute('aria-expanded','false');$('query').removeAttribute('aria-activedescendant')
}
function selectHit(i){
 const v=options[i];if(!v)return;
 $('query').value='';closeSearch();$('query').blur();
 go({type:v.type,key:v.key,owner:v.owner})
}
let navigation=0;
async function pullHash(){
 const request=++navigation;
 const params=new URLSearchParams(location.hash.slice(1,1700));
 let raw=params.get('sel')||'area.132',at=raw.indexOf('.'),type=raw.slice(0,at),key=raw.slice(at+1),ok=false,owner=Number(params.get('a'));
 let v={type,key};
 if(type==='area'&&/^\d+$/.test(key)&&areas[key]){ok=true;v.key=Number(key);v.full=params.get('f')==='1'}
 if(type==='place'&&Object.hasOwn(places,key))ok=true;
 if(type==='gov'&&Object.hasOwn(office,key))ok=true;
 if(type==='lead'&&Object.hasOwn(lead,key))ok=true;
 if(type==='project'&&Object.hasOwn(project,key))ok=true;
 if(type==='feat'&&byID.has(key))ok=true;
 if(type==='cell'&&/^-?\d{1,3},-?\d{1,3}$/.test(key)&&areas[owner]?.epic){let [i,j]=key.split(',').map(Number);if(gridName(i,j)===key&&cellRegions(i,j).includes(owner)){v.owner=owner;ok=true}}
 if(type==='roof'&&/^[0-3]-\d+$/.test(key)&&areas[owner]?.epic){
  let a=(params.get('pt')||'').split(',').map(Number);
  let r=await genuineRoof(key,owner,a);
  if(request!==navigation)return;
  if(r){v=r;ok=true}
 }
 lang=params.get('l')==='en'?'en':'es';
 view=['evidence','model','relief','grade'].includes(params.get('v'))?params.get('v'):'evidence';
 axis=view==='evidence'&&Object.hasOwn(axes,params.get('axis')||'')?params.get('axis'):'mass';
 filter=geo.filters.includes(params.get('filter'))?params.get('filter'):'';
 stateFilter=clamp(parseInt(params.get('status'))||0,0,4);
 let opts=params.get('o');
 if(/^[01]{8}$/.test(opts||''))[showPhotos,showGaps,showBlocks,showCells,showChecks,showGov,showLinks,showLabels]=[...opts].map(c=>c==='1');
 else{showPhotos=showLabels=true;showGaps=showBlocks=showCells=showChecks=showGov=showLinks=false}
 let bounds=(params.get('p')||'').split(',').map(Number);
 if(!ok)v={type:'area',key:132};
 go(v,false);
 if(ok&&bounds.length===3&&bounds.every(Number.isFinite)&&bounds[2]>0&&inside(bounds[0],bounds[1],pad(mapExtent,1200))){
   [worldX,worldZ,ppm]=bounds;userMoved=true;bound();redraw()
 }
}
function writeHash(){
 let hash=hashFor(target);
 if(location.hash===hash)return;
 try{hashWritten=hash;location.hash=hash}catch{}
}
function openSheet(yes){
 $('inspector').classList.toggle('open',yes&&phone());
 $('handle').setAttribute('aria-expanded',String(yes&&phone()))
}
function go(v,push=true){
 navigation++;
 if(v.type==="cell"){let [i,j]=v.key.split(",").map(Number);v.owner=cellDisplayOwner(i,j,v.owner);if(!v.owner)return}
 target=v;closeSearch();$('cursor').hidden=true;
 if(push){filter='';stateFilter=0}
 if(v.type==='feat'){
  const f=byID.get(v.key);
  if(f[4]===32)showBlocks=true;
  if(f[4]===31)showChecks=true;
  if(f[4]===33)showLinks=true
 }
 if(v.type==='cell')showCells=true;
 if(v.type==='gov')showGov=true;
 if(v.type==='roof')showGaps=true;
 if(push)writeHash();
 openSheet(false);
 renderBars();
 renderSheet().catch(fatal);
 focusView();
 basemap(relief()?view:'context').catch(fatal);
 redraw()
}
function changeLayer(v){
 view=v;axis='mass';stateFilter=0;filter='';
 basemap(relief()?view:'context').catch(fatal);
 renderBars();renderSheet(false).catch(fatal);redraw()
}
function action(act,k){
 if(!ready&&act!=='close')return;
 switch(act){
 case 'lang':lang=lang==='es'?'en':'es';renderBars();renderSheet().catch(fatal);redraw();break;
 case 'area':go({type:'area',key:Number(k)});break;
 case 'place':case 'feat':case 'lead':case 'gov':case 'project':go({type:act,key:k});break;
 case 'cell':{let [key,n]=k.split('~');go({type:'cell',key,owner:Number(n)});break}
 case 'home':go({type:'area',key:132});break;
 case 'focus':focusView(true);openSheet(false);break;
 case 'full':go({type:'area',key:132,full:true});break;
 case 'layers':settings();break;
 case 'explain':explain();break;
 case 'pic':inspectPhoto(k).catch(fatal);break;
 case 'about':about().catch(fatal);break;
 case 'share':share();break;
 case 'copy':{
   const field=$('permalink');field.select();let done=false;
   try{done=document.execCommand('copy')}catch{}
   if(done){closeModal();toast(info('Enlace copiado','Link copied'))}
   else{field.select();const p=$('dialoginner').querySelector('p');p.textContent=info('Copia el texto seleccionado con el comando de tu dispositivo.','Copy the selected text using your device’s copy command.')}
   break
 }
 case 'legend':smallKey=!smallKey;renderBars();break;
 case 'resetLayers':resetLayers();break;
 case 'in':zoom(1.85);break;
 case 'out':zoom(1/1.85);break;
 case 'close':closeModal();break;
 case 'compare':changeLayer(view==='grade'?'relief':'grade');break;
 case 'download':download();break;
 case 'png':closeModal();exportMap().catch(fatal);break;
 case 'txt':closeModal();exportSheet().catch(fatal);break;
 case 'toggle':openSheet(!$('inspector').classList.contains('open'));break;
 case 'view':changeLayer(k);break;
 case 'axis':
  axis=Object.hasOwn(axes,k)?k:'mass';view='evidence';stateFilter=0;filter='';closeModal();openSheet(false);basemap('context').catch(fatal);renderBars();redraw();renderSheet(false).catch(fatal);break;
 case 'topic':case 'filter':
  axis='mass';
  filter=filter===k?'':k;stateFilter=0;closeModal();openSheet(false);renderBars();redraw();renderSheet(false).catch(fatal);break;
 case 'metric':
  stateFilter=stateFilter===+k?0:+k;filter='';openSheet(false);renderBars();redraw();renderSheet(false).catch(fatal);break;
 case 'tray':
  applyLayer(k,true);openSheet(false);
  if(k==='gaps'&&ppm<.48)zoom(.50/ppm);
  else if(ppm<.23)zoom(.26/ppm);
  break;
 case 'pick':$('query').focus();$('query').select();search();break;
 case 'pickresult':selectHit(+k);break
 }
}
function setupControls(){
 document.addEventListener('click',e=>{
   let a=e.target.closest('button[data-act]');
   if(a){action(a.dataset.act,a.dataset.value||'');return}
   if(e.target===$('dialog')){
    const b=$('dialog').getBoundingClientRect();
    if(!inside(e.clientX,e.clientY,[b.left,b.top,b.right,b.bottom]))closeModal()
   }
 });
 $('dialog').addEventListener('change',e=>{if(e.target.dataset.layer)applyLayer(e.target.dataset.layer,e.target.checked)});
 $('query').addEventListener('input',search);
 $('query').addEventListener('focus',search);
 $('query').addEventListener('keydown',e=>{
  if(e.key==='Escape'){e.preventDefault();closeSearch();$('query').blur();return}
  if(e.key==='Enter'){e.preventDefault();selectHit(focusIndex);return}
  if(e.key==='Tab'){closeSearch();return}
  if(!options.length||!['ArrowDown','ArrowUp'].includes(e.key))return;
  e.preventDefault();
  focusIndex=(focusIndex+(e.key==='ArrowDown'?1:-1)+options.length)%options.length;
  for(let [i,a]of [...$('matches').querySelectorAll('button')].entries())a.setAttribute('aria-selected',String(i===focusIndex));
  const o=$('hit-'+focusIndex);o.scrollIntoView({block:'nearest'});$('query').setAttribute('aria-activedescendant',o.id)
 });
 document.addEventListener('keydown',e=>{
  if(!ready||$('dialog').open||e.ctrlKey||e.metaKey||e.altKey||e.target instanceof HTMLInputElement)return;
  if(e.key==='/'){e.preventDefault();$('query').focus();return}
  if(e.key==='Escape'){closeSearch();openSheet(false);return}
  if(e.target!==can)return;
  switch(e.key){
   case 'ArrowDown':worldZ+=60/ppm;break;
   case 'ArrowUp':worldZ-=60/ppm;break;
   case 'ArrowLeft':worldX-=60/ppm;break;
   case 'ArrowRight':worldX+=60/ppm;break;
   case '+':case '=':zoom(1.5);break;
   case '-':zoom(1/1.5);break;
   case 'Enter':{let a=hit(width/2,height/2);if(a)go(a);break}
   default:return
  }
  e.preventDefault();userMoved=true;bound();redraw()
 });
 document.addEventListener('pointerdown',e=>{if(!$('search').contains(e.target))closeSearch()});
 window.addEventListener('hashchange',()=>{
   if(location.hash===hashWritten){hashWritten='';return}
   if(ready)pullHash().catch(fatal)
 });
 $('body').addEventListener('scroll',()=>{$('cursor').hidden=true},{passive:true});
 let y0;
 $('handle').addEventListener('pointerdown',e=>{y0=e.clientY;$('handle').setPointerCapture(e.pointerId)});
 $('handle').addEventListener('pointerup',e=>{if(y0&&Math.abs(e.clientY-y0)>18){openSheet(e.clientY<y0);$('handle').addEventListener('click',e=>e.stopPropagation(),{once:true})}y0=null});
}
function setupMap(){
 const pointers=new Map();
 let drag=null,tap=null,oldPinch=0,lastHover=0;
 function cursor(e){let b=can.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top]}
 function fingerGap(){let p=Array.from(pointers.values());return p.length>1?dist(...p[0],...p[1]):0}
 function hide(){can.classList.remove('on');$('cursor').hidden=true}
 can.addEventListener('wheel',e=>{
  if(!ready)return;
  e.preventDefault();hide();
  zoom(Math.exp(-clamp(e.deltaY*(e.deltaMode?16:1)*.0017,-.49,.49)),...cursor(e))
 },{passive:false});
 can.addEventListener('pointerdown',e=>{
   if(!ready||e.button!==0)return;
   hide();can.setPointerCapture(e.pointerId);
   let p=cursor(e);pointers.set(e.pointerId,p);
   if(pointers.size===1){drag=p;tap=p}else{oldPinch=fingerGap();drag=null;tap=null}
   can.classList.add('dragging')
 });
 can.addEventListener('pointermove',e=>{
   if(!ready)return;
   let [u,v]=cursor(e);
   if(pointers.has(e.pointerId)){
    pointers.set(e.pointerId,[u,v]);
    if(pointers.size>1){
      let sep=fingerGap(),p=Array.from(pointers.values());
      if(oldPinch>1&&sep>1)zoom(sep/oldPinch,(p[0][0]+p[1][0])/2,(p[0][1]+p[1][1])/2);
      oldPinch=sep;return
    }
    if(!drag)return;
    if(tap&&dist(u,v,...tap)>4)tap=null;
    if(!tap){
      worldX-=(u-drag[0])/ppm;worldZ-=(v-drag[1])/ppm;drag=[u,v];userMoved=true;bound();redraw()
    }
    return
   }
   if(e.pointerType==='touch'||phone()||performance.now()-lastHover<45)return;
   lastHover=performance.now();
   let o=hit(u,v,true);
   if(!o){hide();return}
   let [s,t]=entryTitle(o),el=$('cursor');
   el.hidden=false;el.innerHTML=esc(s)+'<span>'+esc(t)+'</span>';can.classList.add('on');
   el.style.left=Math.max(6,Math.min(width-el.offsetWidth-5,u+15))+'px';
   el.style.top=Math.max(4,Math.min(height-el.offsetHeight-8,v+13))+'px'
 });
 function end(e){
   if(!pointers.has(e.pointerId))return;
   const p=cursor(e);pointers.delete(e.pointerId);
   if(tap&&!pointers.size&&e.type==='pointerup'&&dist(...tap,...p)<6){
      const a=hit(...p);
      if(a)go(a);else{openSheet(false);toast(info('Fuera del área de estudio','Outside the study area'))}
   }
   drag=pointers.size===1?Array.from(pointers.values())[0]:null;
   tap=null;
   if(!pointers.size)can.classList.remove('dragging')
 }
 can.addEventListener('pointerup',end);can.addEventListener('pointercancel',end);can.addEventListener('lostpointercapture',end);can.addEventListener('pointerleave',hide);
 new ResizeObserver(resizeAtlas).observe(can)
}
async function start(){
 let [i,j,w,h]=manifest.extent;mapExtent=[i*125,j*125,(i+w)*125,(j+h)*125];
 [geo,guide,all,naming,linework,photo,prosp,extras]=await Promise.all(['regions','directory','inventory','names','main','photoindex','possible','extras'].map(readData));
 [checklist,cellRange]=await Promise.all(['mask','cells'].map(readData));
 if(checklist.bits.length!==all.length)throw Error('Attribute set mismatch');
 for(let j=0;j<all.length;j++)all[j].push(checklist.bits[j]);
 areas=geo.admin;places=guide.rows;lead=guide.refs;office=extras.government.records;
 await document.fonts.ready;prepare();setupControls();setupMap();resizeAtlas();ready=true;
 await pullHash();
 $('progress').hidden=true;
 setTimeout(()=>{if(!searchReady)searchRows()},180);
 document.documentElement.dataset.ready='yes'
}
start().catch(fatal)
