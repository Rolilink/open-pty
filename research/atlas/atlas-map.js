// Local east/south metre frame. Coordinates in the payload are delta-coded tenths of a metre.
const mapColors=['#687f80','#8ac6d3','#4397b3','#a2c9a3','#a3d3a0','#d8d9d2','#889995','#7c9186','#85948a','#40836e','#b36846','#107b9e','#fafbf8','#fffef7','#fff4c8','#fff0b6','#fff3d0','#775b97','#d0cec7','#3764ac','#047668','#b6332f','#4b9343','#8b6143','#425865','#176878','#418ea6','#90633c','#454fa8','#905979','#644592','#ab3f54','#275c98','#744596'];
const layers=[5,2,4,3,3,5,9,10,11,17,17,18,14,14,15,16,16,20,6,21,21,21,21,21,21,21,3,10,10,10,21,23,24,23];
const ink='#103b46',teal='#006b61',hot='#974869',lime='#d2ffd6';
const maps=new Map(),missingTiles=new Map(),wanted=new Set(),rubber=new Map();
const tester=document.createElement('canvas').getContext('2d');
let mapExtent,clipWorld=[],markRects=[],hits=[],shapes=[],hoverKey='',drawText=[],labelBoxes=[],queue=[],loadCount=0,paintCount=0,paintEnd=0;
const leftX=()=>worldX-width/(2*ppm),topZ=()=>worldZ-height/(2*ppm);
const uv=(x,z)=>[(x-worldX)*ppm+width/2,(z-worldZ)*ppm+height/2];
const xz=(u,v)=>[worldX+(u-width/2)/ppm,worldZ+(v-height/2)/ppm];
function redraw(){if(!frameRequest)frameRequest=requestAnimationFrame(draw)}
function fit(bb,margin=.13){
 if(!bb||bb.some(x=>!Number.isFinite(x)))return;
 let [l,t,r,b]=bb;
 worldX=(l+r)/2;worldZ=(t+b)/2;
 ppm=clamp(Math.min(width*(1-2*margin)/Math.max(22,r-l),(height-(phone()?97:118))*(1-margin)/Math.max(22,b-t)),.002,5.5);
 if(phone()&&height<360)worldZ+=8/ppm;
 userMoved=false;redraw()
}
function fullView(real=false){
 if(real){fit(areas[132].bbox,.085);return}
 fit(phone()?[-4150,-10300,7950,3800]:[-7300,-11900,11750,4690],.035)
}
function resizeAtlas(){
 let b=can.getBoundingClientRect();
 if(b.width<2||b.height<2)return;
 let initial=!width,oldW=width,oldH=height;
 width=Math.round(b.width);height=Math.round(b.height);dpr=Math.min(2,devicePixelRatio||1);
 can.width=Math.round(width*dpr);can.height=Math.round(height*dpr);
 if(ready){if(initial||(!userMoved&&(Math.abs(width-oldW)>80||Math.abs(height-oldH)>90)))focusView();redraw()}
}
function bound(){
 ppm=clamp(ppm,Math.max(.0014,Math.min(width/68500,height/76000)*.48),8);
 worldX=clamp(worldX,mapExtent[0]-1200,mapExtent[2]+1200);
 worldZ=clamp(worldZ,mapExtent[1]-1200,mapExtent[3]+1200)
}
function zoom(k,x=width/2,y=height/2){
 const [a,b]=xz(x,y);ppm*=k;bound();
 worldX=a-(x-width/2)/ppm;worldZ=b-(y-height/2)/ppm;
 userMoved=true;bound();redraw()
}
function decodePath(data){
 let line=new Path2D(),l=Infinity,t=Infinity,r=-Infinity,b=-Infinity;
 for(let points of data){
  let x=0,z=0;
  for(let k=0;k<points.length;k+=2){
   x+=points[k];z+=points[k+1];
   if(k===0)line.moveTo(x*.1,z*.1);else line.lineTo(x*.1,z*.1);
   if(x<l)l=x;if(x>r)r=x;if(z<t)t=z;if(z>b)b=z
  }
 }
 return [line,[l*.1,t*.1,r*.1,b*.1]]
}
function inShape(g,x,z){return !!g&&inside(x,z,g[1])&&tester.isPointInPath(g[0],x,z,'evenodd')}
function regional(x,z){
 for(let [n,g] of adminPaths)if(inShape(g,x,z))return n;
 for(let [n,g] of Object.entries(geo.corridors)){
  if(!g.path)g.path=decodePath(g.outline);
  if(inShape(g.path,x,z))return g.owner
 }
 return null
}
function signalLoad(prefix,key){
 let id=prefix+key;
 if(wanted.has(id))return;
 wanted.add(id);queue.push([prefix,key]);dequeue()
}
function dequeue(){
 while(queue.length&&loadCount<3){
  let [prefix,key]=queue.shift(),id=prefix+key;
  loadCount++;
  readData(id).then(rows=>{
   const table=prefix==='g'?maps:missingTiles;
   let items=prefix==='g'?rows.map(([i,data])=>[i,decodePath(data)]):rows;
   table.set(key,items);
   if(table.size>72){let discard=[...table.keys()].find(k=>!rubber.has(prefix+k));if(discard)table.delete(discard)}
  }).catch(fatal).finally(()=>{wanted.delete(id);loadCount--;redraw();dequeue()})
 }
}
function relevantTiles(bb){
 let buckets=[];
 for(let [key,b] of Object.entries(geo.sheets))if(intersect(bb,b)){
   let [i,j]=key.split('_').map(Number);
   buckets.push([key,dist(worldX,worldZ,(i+.5)*2000,(j+.5)*2000)])
 }
 buckets.sort((a,b)=>a[1]-b[1]);
 return buckets.map(a=>a[0])
}
function shapeList(bb){
 let a=[];
 rubber.clear();
 if(ppm>=.19){
  for(let key of relevantTiles(bb)){
   rubber.set('g'+key,1);
   let items=maps.get(key);
   if(!items){signalLoad('g',key);continue}
   for(let p of items)if(intersect(bb,p[1][1]))a.push(p)
  }
 }
 return a
}
function pointData(f,r=6){return {type:'feat',key:f[0],x:f[2],z:f[3],r}}
function ft(s,w=400){return w+' '+s+'px SourcePT, sans-serif'}
function stroke(path,col,w=1,dashed=null){
 ctx.strokeStyle=col;ctx.lineWidth=w/ppm;
 if(dashed)ctx.setLineDash(dashed.map(v=>v/ppm));
 ctx.stroke(path);
 if(dashed)ctx.setLineDash([])
}
function fill(path,col){ctx.fillStyle=col;ctx.fill(path,'evenodd')}
function world(){ctx.setTransform(dpr*ppm,0,0,dpr*ppm,-leftX()*ppm*dpr,-topZ()*ppm*dpr);ctx.lineCap='round';ctx.lineJoin='round'}
function screen(){ctx.setTransform(dpr,0,0,dpr,0,0)}
function dot(u,v,r,c,edge=null,b=1.4){
 ctx.beginPath();ctx.arc(u,v,r,0,Math.PI*2);ctx.fillStyle=c;ctx.fill();
 if(edge){ctx.strokeStyle=edge;ctx.lineWidth=b;ctx.stroke()}
}
function plus(u,v,r,c){
 ctx.strokeStyle=c;ctx.lineWidth=1.6;ctx.beginPath();ctx.moveTo(u-r,v-r);ctx.lineTo(u+r,v+r);ctx.moveTo(u+r,v-r);ctx.lineTo(u-r,v+r);ctx.stroke()
}
function viewColor(f){
 if(filter)return matchesLayer(f)?'#007168':'#b8c6c1';
 if(axis!=='mass')return inScope(f)?color[classification(f)]:'#b4c4c1';
 if(view==='model')return stages[f[7]];
 return f[6]?color[f[6]]:mapColors[f[4]]
}
function matchesLayer(f){
 if(filter)return !!(f[8]&flags.get(filter));
 if(axis!=='mass'&&!inScope(f))return false;
 if(stateFilter)return classification(f)===stateFilter;
 return true
}
function roadPair(k){
 if(k===15)return [14,4.5];if(k===14)return[11,4];if(k===16)return[5,2.5];
 if(k===13)return[7.2,2.7];return[4.3,2]
}
function baselines(full){
 world();ctx.globalAlpha=full?.55:.9;
 for(let [id,[path,b]] of inner){
  if(!intersect(clipWorld,b))continue;
  let f=all[id],k=f[4];
  if(k===1){fill(path,'#abd5df');continue}
  if(k===2){stroke(path,'#7abacb',.92);continue}
  if(k===11&&ppm<.03)continue;
  if(k===13&&ppm<.018)continue;
  if(full&&k!==17)continue;
  stroke(path,k===17?'#7f6d96':k===11?'#579685':k===13?'#a2b4b1':'#769396',k===15?1.55:k===14?1.25:1.05)
 }
 ctx.globalAlpha=1;screen()
}
function overlays(){
 world();
 let n=activeArea();
 for(let [i,[path,b]]of adminPaths){
  if(!intersect(clipWorld,b))continue;
  let epic=ownerOf(i),selected=target.type==='area'&&n!==132&&areaMatches(i,n);
  let big=ppm<.05;
  if(selected||big&&target.type==='area'){
   fill(path,zones[epic]+(selected?'19':'08'))
  }
  if(selected||target.type==='place'&&n===i){
   stroke(path,zones[epic],2.45,[9,4])
  }else if(ppm<.37)stroke(path,big?'#416c7288':'#53676489',big?.86:1.08,[5,3])
 }
 if(showLinks)for(let v of Object.values(geo.corridors)){
  if(!v.path)v.path=decodePath(v.outline);
  if(!intersect(clipWorld,v.path[1]))continue;
  fill(v.path[0],'#eea53838');stroke(v.path[0],'#975901',1.5,[5,4])
 }
 if(showCells&&ppm>.12){
  ctx.beginPath();
  let line=[];
  for(let x=Math.floor(clipWorld[0]/125)*125;x<clipWorld[2];x+=125){ctx.moveTo(x,clipWorld[1]);ctx.lineTo(x,clipWorld[3])}
  for(let z=Math.floor(clipWorld[1]/125)*125;z<clipWorld[3];z+=125){ctx.moveTo(clipWorld[0],z);ctx.lineTo(clipWorld[2],z)}
  ctx.strokeStyle='#244e6c66';ctx.lineWidth=1/ppm;ctx.setLineDash([5/ppm,7/ppm]);ctx.stroke();ctx.setLineDash([])
 }
 if(view==='grade'&&clipWorld[1]<=-42000&&clipWorld[3]>=-42000){
   let p=new Path2D();p.moveTo(-24000,-42000);p.lineTo(48000,-42000);stroke(p,'#994062',2,[9,6])
 }
 screen()
}
function relief(){return view==='relief'||view==='grade'}
function displayShapes(list){
 if(!list.length)return;
 let groups=Array.from({length:36},()=>[]);
 for(let p of list){
  let f=all[p[0]],k=f[4];
  if(k===32&&!showBlocks&&target.key!==f[0])continue;
  if(k===8&&ppm<.95&&!filter)continue;
  if(k===0&&f[5]===1&&ppm<.7)continue;
  groups[layers[k]+(f[9]>0&&k!==17?6:0)].push(p);
 }
 world();
 function drawOne([i,[path,b]],rim){
  let f=all[i],k=f[4],poly=f[5]===2,selected=target.type==='feat'&&target.key===f[0],shade=viewColor(f),vis=matchesLayer(f);
  const road=k>=12&&k<=16;
  if(!selected)ctx.globalAlpha=vis?(relief()?(f[6]?.32:.7):1):.28;
  else ctx.globalAlpha=1;
  if(axis!=='mass'&&inScope(f)&&!filter){
   if(poly){fill(path,shade);stroke(path,'#f9fcfa',.9)}
   else if(!rim)stroke(path,shade,Math.max(2.7,Math.min(ppm*4,8)))
  }else if(poly){
    if(k===32){fill(path,'#2e6f9910');stroke(path,'#326594',1.5,[6,3])}
    else if(f[6]){
     fill(path,shade);
     if(ppm>=.5)stroke(path,'#f8fbf5cc',ppm>1.6?1.4:.7);
    }else if(k===1||k===2){fill(path,'#9acee0');stroke(path,'#75bacb',.8)}
    else if(k===3||k===4){fill(path,k===4?'#aad7a4':'#bedfbe');stroke(path,'#84b391',.7)}
    else if(k===5||k===18){fill(path,'#d9ddd8');stroke(path,'#9bada8',.65)}
    else if(k===7){stroke(path,'#505f78',1.05,[4,2])}
    else stroke(path,vis&&filter?teal:'#98aaa088',1);
  }else if(road){
    let [m,min]=roadPair(k),w=Math.min(Math.max(ppm*m,min),56);
    const deck=f[9]===1;
    stroke(path,rim?(deck?'#5c7980':f[9]<0?'#98a5a7':'#98acaa'):(vis&&filter?'#0c8076':view==='model'&&[3,4,5].includes(f[7])?stages[f[7]]:mapColors[k]),rim?w+(deck?3:1.65):w,f[9]<0?[6,4]:null);
  }else if(k===17){
    stroke(path,'#f5f1ef',4.8);stroke(path,filter&&vis?teal:'#735b91',2.6,f[9]===-1?[4,4]:null)
  }else if(k===2||k===26){stroke(path,shade,k===2?2.1:1.55,f[9]===-1?[4,3]:null)}
  else if(k===9||k===10||k===11){stroke(path,shade,Math.min(6,Math.max(1.35,ppm*1.45)),k===10?[2,2]:null)}
  else stroke(path,shade,1);
  ctx.globalAlpha=1;
  if(!rim&&(!(filter||stateFilter||axis!=='mass')||vis||selected))shapes.push([i,path,b]);
 }
 for(let rows of groups){
  for(let p of rows){const f=all[p[0]];if(f[5]===1&&f[4]>=12&&f[4]<=16)drawOne(p,true)}
  for(let p of rows)drawOne(p,false);
 }
 screen()
}
function overviewDots(ids,near){
 const sparse=!near||ppm<.4;
 const pixels=sparse?new Set():null;
 const filterBit=filter?flags.get(filter):0;
 let inferred=[];
 for(let i of ids){
  let f=all[i],x=f[2],z=f[3],k=f[4];
  if(!inside(x,z,clipWorld)||f[0]===target.key)continue;
  if(k===32&&(!showBlocks||ppm<.085))continue;
  if(k===31&&!showChecks)continue;
  if(k===33&&!showLinks)continue;
  if(!matchesLayer(f))continue;
  const node=f[5]===0;
  if(!node&&near&&!filter)continue;
  if(!filter&&axis==='mass'){
   if(k<31&&!f[6]&&!(near&&node&&ppm>.46&&[19,20,21,22,23,25,26,27,29,30].includes(k)))continue;
   if(near&&node&&k===22&&ppm<.92)continue;
   if(relief()&&(!near||ppm<.3))continue
  }
  let [u,v]=uv(x,z);
  if(axis==='mass'&&f[6]===3&&!near&&view==='evidence'&&!filter){inferred.push([u,v,i]);continue}
  if(sparse&&k<31){
    let p=Math.floor(u/2)+Math.floor(v/2)*10000;
    if(pixels.has(p))continue;pixels.add(p)
  }
  if(k===31){ctx.beginPath();ctx.moveTo(u,v-5);ctx.lineTo(u+5,v);ctx.lineTo(u,v+5);ctx.lineTo(u-5,v);ctx.closePath();ctx.fillStyle='#fff';ctx.fill();ctx.strokeStyle='#372580';ctx.lineWidth=1.9;ctx.stroke()}
  else if(k===33){dot(u,v,5,'#7f498f','#fff')}
  else if(k===32){dot(u,v,2.5,'#34609a','#fff')}
  else if(!filter&&!node){ctx.fillStyle=viewColor(f);let w=ppm<.038?2:2.9;ctx.fillRect(u-w/2,v-w/2,w,w)}
  else if(k===21&&!filter&&axis==='mass'){
    ctx.fillStyle='#b93832';ctx.fillRect(u-3,v-4,6,8);ctx.strokeStyle='white';ctx.lineWidth=1;ctx.strokeRect(u-3,v-4,6,8)
  }else{
    let r=filter?(ppm<.025?2.3:4.3):k===22?3.8:3.35;
    dot(u,v,r,filter?'#066b62':axis!=='mass'?viewColor(f):mapColors[k],ppm>.12?'#fff':null,1.2)
  }
  if(near||filter||axis!=='mass'||k>=31||ppm>=.15)hits.push({u,v,type:'feat',key:f[0],r:k===31?8:6})
 }
 for(let [u,v,i]of inferred){
  dot(u,v,4.5,color[3],'#654810',1);hits.push({u,v,type:'feat',key:all[i][0],r:8})
 }
}
function roofLayer(){
 if(!showGaps)return;
 if(ppm<.31){
  ctx.fillStyle='#b621554d';ctx.strokeStyle='#a41750';ctx.lineWidth=1.1;
  let w=Math.max(1.1,ppm*64);
  for(let [i,j,n,count] of prosp){
    let x=i*125+62.5,z=j*125+62.5;
    if(!inside(x,z,clipWorld))continue;
    let [u,v]=uv(x,z);
    ctx.globalAlpha=clamp(count/8,.19,1);ctx.fillRect(u-w/2,v-w/2,w,w);ctx.globalAlpha=1;
    if(ppm>.16)hits.push({u,v,type:'cell',key:gridName(i,j),owner:n,r:Math.max(w/2,5)})
  }
  return
 }
 for(let key of geo.gaps){
  let [i,j]=key.split('_').map(Number);
  if(!intersect([i*2000,j*2000,i*2000+2000,j*2000+2000],clipWorld))continue;
  rubber.set('m'+key,1);
  const rows=missingTiles.get(key);
  if(!rows){signalLoad('m',key);continue}
  for(let [a,b,n,q,r,s]of rows){
    let x=a/10,z=b/10;
    if(!inside(x,z,clipWorld))continue;
    let [u,v]=uv(x,z);plus(u,v,ppm<.6?1.8:3.4,'#a61e4f');
    if(ppm>.45)hits.push({u,v,type:'roof',key:q+'-'+r,owner:n,r:6,x,z,area:s})
  }
 }
}
function annotations(){
 if(showGov){
   for(let [id,o] of Object.entries(office)){
    if(!inside(o.x,o.z,clipWorld))continue;
    let [u,v]=uv(o.x,o.z);ctx.fillStyle='#8b50a0';ctx.strokeStyle='white';ctx.lineWidth=1.6;
    let a=ppm<.024?5:8;ctx.fillRect(u-a/2,v-a/2,a,a);ctx.strokeRect(u-a/2,v-a/2,a,a);
    hits.push({u,v,type:'gov',key:id,r:9})
   }
 }
 if(showPhotos){
  for(let i of nearPhotos){
   let f=all[i],a=photo.index[f[0]];
   if(!a[2]||!inside(a[4],a[5],clipWorld))continue;
   let [u,v]=uv(a[4],a[5]),r=ppm<.018?3.5:ppm<.06?4.5:6.1;
   dot(u,v,r+1,'white','#063b42',1.25);
   if(a[1]==='limited')dot(u,v,r-1,'#007c63');else dot(u,v,Math.max(1,r-2),'#fff','#923b5b',1.8);
   hits.push({u,v,type:'feat',key:f[0],r:9})
  }
  if(ppm>.1)for(let [id,p]of Object.entries(project)){
    if(!inside(p.x,p.z,clipWorld))continue;
    let [u,v]=uv(p.x,p.z);
    dot(u,v,5,'#765098','white');hits.push({u,v,type:'project',key:id,r:8})
  }
 }
}
function label(x,z,s,source,limit=225,sz=14,bold=700,major=false){
 const [u,v]=uv(x,z);ctx.font=ft(sz,bold);ctx.textBaseline='middle';ctx.textAlign='center';
 let m=Math.min(ctx.measureText(s).width,limit);
 let bb=[u-m*.5-7,v-sz*.65-4,u+m*.5+7,v+sz*.65+4];
 if(bb[0]<5||bb[1]<62||bb[2]>width-6||bb[3]>height-28||labelBoxes.some(b=>intersect(b,bb)))return;
 labelBoxes.push(bb);drawText.push(s);
 if(major){
  ctx.fillStyle='#0d4053f0';ctx.beginPath();ctx.roundRect(bb[0],bb[1],bb[2]-bb[0],bb[3]-bb[1],5);ctx.fill();
  ctx.fillStyle='white'
 }else{
  ctx.strokeStyle='#fafdf8f7';ctx.lineJoin='round';ctx.lineWidth=4.5;ctx.strokeText(s,u,v,limit);
  ctx.fillStyle=source?.type==='place'?'#265769':'#163a46';
 }
 ctx.fillText(s,u,v,limit);
 if(source)markRects.push({...source,bb})
}
const zoneLabel=[[135,-7400,-4250],[138,3200,-27200],[136,21400,-11980],[137,2500,-9840],[133,1350,-2880],[134,-1700,1870]];
function titles(ids){
 if(!showLabels)return;
 if(ppm<.072){
  for(let [n,x,z] of zoneLabel)label(x,z,areas[n].label,{type:'area',key:n},165,phone()?13:15,700,true)
 }
 if(ppm>.015&&ppm<.29){
  for(let [n,a] of Object.entries(areas))if(a.epic&&inside(...a.pin,clipWorld)){
    let [x,z]=a.pin;label(x,z,a.label,{type:'area',key:Number(n)},175,phone()?13:15)
  }
 }
 if(ppm>.08&&ppm<1.3){
  for(let [k,o] of Object.entries(places)){
    if(!o.anchor||!o.status.startsWith('OSM place'))continue;
    let a=lead[o.anchor];
    if(a&&inside(a.x,a.z,clipWorld))label(a.x,a.z,o.name,{type:'place',key:k},175,14)
  }
 }
 if(ppm>.14){
  let labels=new Set(),first=[],second=[];
  for(let i of ids){
    let f=all[i],t=naming[f[0]],k=f[4];
    if(!t||!inside(f[2],f[3],clipWorld)||!matchesLayer(f))continue;
    if(!filter&&!(k>=12&&k<=17||[19,27,28,29,30].includes(k)||ppm>.9&&k===25))continue;
    if(ppm<.26&&!filter&&![14,15,17,29,30].includes(k))continue;
    (k>26||k===14||k===15?first:second).push(i)
  }
  for(let i of first.concat(second)){
   let f=all[i],s=naming[f[0]];if(labels.has(s)||drawText.includes(s))continue;
   const original=labelBoxes.length;
   label(f[2],f[3]+(f[5]===0?16/ppm:0),s,{type:'feat',key:f[0]},175,f[4]===29?14:12,f[4]>=27?700:400);
   if(original!==labelBoxes.length)labels.add(s);
   if(labelBoxes.length>80)break
  }
 }
 if(ppm<.095)label(7600,2050,info('Bahía de Panamá','Panama Bay'),null,145,15,400);
 if(ppm<.052)label(-5960,-30374,'Lago Alajuela',null,135,14,400)
}
function activePoint(){
 let id=target.key;
 if(target.type==='area')return null;
 if(target.type==='place')return places[id]?.anchor?lead[places[id].anchor]:null;
 if(target.type==='lead')return lead[id];
 if(target.type==='gov')return office[id];
 if(target.type==='project')return project[id];
 if(target.type==='cell'){
   const [i,j]=id.split(',').map(Number);return {x:i*125+62.5,z:j*125+62.5}
 }
 if(target.type==='roof')return target;
 const p=photo.index[id];
 if(p&&p[3].some(k=>k==='local01'||k==='curb01'))return {x:p[4],z:p[5]};
 let f=byID.get(id);
 return f?{x:f[2],z:f[3]}:null
}
function emphasis(){
 const where=activePoint(),marker=target.type==='place'?places[target.key]?.anchor:target.key;
 const hint=target.type==='place'||target.type==='lead'||target.type==='gov';
 if(!where)return;
 if(target.type==='cell'){
   world();let p=new Path2D();p.rect(where.x-62.5,where.z-62.5,125,125);
   fill(p,'#00687c1a');stroke(p,'#064d63',2.1,[6,4]);screen()
 }
 let g=shapes.find(v=>all[v[0]][0]===marker);
 if(g&&(!hint||target.type==='place'&&places[target.key].status==='OSM place outline')){
   world();
   if(all[g[0]][5]===2)fill(g[1],'#ffbc3844');
   stroke(g[1],'#073850',6);stroke(g[1],'#ffcb54',3,hint?[8,4]:null);screen()
 }
 if(hint){
   const [u,v]=uv(where.x,where.z);ctx.lineWidth=1.5;ctx.strokeStyle='#764619';ctx.setLineDash([6,4]);ctx.beginPath();
   ctx.arc(u,v,clamp(ppm*22,13,32),0,Math.PI*2);ctx.stroke();ctx.setLineDash([])
 }
 if(target.type!=='cell'){
   let [u,v]=uv(where.x,where.z);
   dot(u,v,8,'#fff',ink,2.6);dot(u,v,4.5,'#ec9f24');
   if(!g||hint){
    ctx.beginPath();ctx.moveTo(u,v-9);ctx.lineTo(u,v-32);ctx.lineWidth=2;ctx.strokeStyle=ink;ctx.stroke()
    ctx.fillStyle=ink;ctx.beginPath();ctx.roundRect(u-15,v-58,30,30,15);ctx.fill();
    ctx.fillStyle='#fff';ctx.textAlign='center';ctx.textBaseline='middle';ctx.font=ft(18,700);ctx.fillText(hint?'?':'•',u,v-43)
   }
 }
}
function scaleBar(){
 const n=([1,2,5,10,20,25,50,100,200,250,500,1000,2000,5000,10000,20000].filter(n=>n*ppm<(phone()?83:122)).pop()||1);
 let m=n*ppm;
 let x=phone()?12:22,y=height-(phone()?9:15);
 if(!phone()||width>343){
   ctx.strokeStyle='#ffffff';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(x,y-4);ctx.lineTo(x,y);ctx.lineTo(x+m,y);ctx.lineTo(x+m,y-4);ctx.stroke();ctx.strokeStyle=ink;ctx.lineWidth=1.8;ctx.stroke();
   let s=n>=1000?(n/1000)+' km':n+' m';
   ctx.font=ft(phone()?11:12,700);ctx.textAlign='center';ctx.textBaseline='bottom';ctx.strokeStyle='white';ctx.lineWidth=3;ctx.strokeText(s,x+m/2,y-3);ctx.fillStyle=ink;ctx.fillText(s,x+m/2,y-3)
 }
}
function draw(){
 frameRequest=0;
 if(!ready||width<1||height<1)return;
 const stamp=performance.now();
 screen();ctx.globalAlpha=1;ctx.fillStyle='#e6eee9';ctx.fillRect(0,0,width,height);
 clipWorld=[...xz(0,0),...xz(width,height)];
 hits=[];shapes=[];markRects=[];labelBoxes=[];drawText=[];
 const focus=activePoint();
 if(focus){
  const [u,v]=uv(focus.x,focus.z);
  labelBoxes.push([u-20,v-60,u+20,v+11])
 }
 for(let elem of [$('tools'),$('views'),$('keys')]){
  const b=elem.getBoundingClientRect(),m=can.getBoundingClientRect();
  labelBoxes.push([b.left-m.left-3,b.top-m.top-3,b.right-m.left+3,b.bottom-m.top+3])
 }
 if(img){
  let [x,z]=uv(mapExtent[0],mapExtent[1]);
  ctx.imageSmoothingEnabled=true;ctx.drawImage(img,x,z,(mapExtent[2]-mapExtent[0])*ppm,(mapExtent[3]-mapExtent[1])*ppm)
 }
 const active=shapeList(clipWorld),near=active.length>0;
 let ids=nearByRect(clipWorld);
 baselines(near);displayShapes(active);overviewDots(ids,near);overlays();roofLayer();annotations();titles(ids);emphasis();scaleBar();
 frameNo++;paintEnd=performance.now()-stamp;
}
function hit(u,v,hover=false){
 const [x,z]=xz(u,v),tol=phone()?11:5;
 for(let j=markRects.length-1;j>=0;j--)if(inside(u,v,markRects[j].bb))return markRects[j];
 let best=null,d=Infinity;
 for(let j=hits.length-1;j>=0;j--){let h=hits[j],gap=dist(u,v,h.u,h.v);if(gap<Math.max(h.r,tol)&&gap<d){d=gap;best=h}}
 if(best)return best;
 tester.lineWidth=(phone()?16:10)/ppm;
 for(let j=shapes.length-1;j>=0;j--){
  let [i,g,b]=shapes[j],f=all[i];
  if(!inside(x,z,pad(b,tol/ppm)))continue;
  if(f[4]===32&&!showBlocks)continue;
  if(f[5]===2&&tester.isPointInPath(g,x,z,'evenodd')||f[5]===1&&tester.isPointInStroke(g,x,z))return pointData(f)
 }
 const owner=regional(x,z);
 if(!owner)return null;
 if(ppm<.08)return {type:'area',key:ppm<.019?ownerOf(owner):owner};
 return {type:'cell',key:gridName(...grid(x,z)),owner}
}
function focusView(explicit=false){
 const k=target.key,n=activeArea(),point=activePoint();
 if(target.type==='area'){
  if(+k===132)fullView(explicit||target.full);
  else fit(areas[n].bbox,.105)
 }else if(target.type==='place'&&!point)fit(areas[n].bbox,.115);
 else if(point){
   let f=byID.get(k);
   let px=target.type==='place'?395:target.type==='cell'?114:target.type==='lead'?330:target.type==='roof'?73:target.type==='gov'?194:f?.[4]===32?145:f?.[5]===1?242:118;
   const boundKey=target.type==='place'&&places[k].status==='OSM place outline'?places[k].anchor:k;
   let at=byID.get(boundKey);fit(box(point.x,point.z,px),.085);
   if(at&&at[5]&&target.type!=='lead'&&!photo.index[k]?.[3].some(l=>l==='curb01'||l==='local01')){
    let stamp=bodyID;
    readData('g'+at[12]).then(rows=>{
      if(userMoved||target.key!==k)return;
      const pair=rows.find(r=>all[r[0]]===at);if(!pair)return;
      const bb=decodePath(pair[1])[1];let reach=Math.max(bb[2]-bb[0],bb[3]-bb[1]);
      if(reach>px*1.4||at[4]===32)fit(pad(bb,Math.max(28,Math.min(reach*.17,300))),.09)
    }).catch(fatal)
   }
 }
}
