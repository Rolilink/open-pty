// SPDX-License-Identifier: CC0-1.0
// Local metres east and south of 8.97, -79.52. No external basemap requests.
export function cartography(canvas,tiles,pick){
  const g=canvas.getContext('2d',{alpha:false})
  const tip=document.getElementById('tip')
  let width,height,cx=-510,cz=-540,k=0,pixels,markers,active,hits=[],dirty=0
  const limits=(v,a,b)=>Math.min(b,Math.max(a,v))
  const map=([x,z])=>[(x-cx)*k+width/2,(z-cz)*k+height/2]
  const project=(x,y)=>[(x-width/2)/k+cx,(y-height/2)/k+cz]
  const accents=['#006978','#8152a1']
  const labels=[[-1445,442,'Calidonia'],[-540,-1210,'Bella Vista'],[998,-178,'Punta Pacífica'],
    [306,-815,'Marbella'],[-1804,1762,'Casco Antiguo'],[320,-346,'Paitilla'],
    [1040,-2452,'San Francisco'],[-2240,-1500,'Curundú'],[-4200,275,'Balboa'],
    [-8220,3800,'Panamá Pacífico'],[-12150,-10200,'Centenario'],[6015,-4550,'Costa del Este'],
    [2010,-8270,'San Miguelito'],[16160,-11620,'Tocumen'],[9999,-6370,'Santa María']]
  function drawPath(p){
    g.moveTo(p[0],p[1])
    for(let i=2;i<p.length;i+=2)g.lineTo(p[i],p[i+1])
  }
  function areas(shapes,fill){
    g.fillStyle=fill
    for(const polygon of shapes){
      g.beginPath()
      polygon.forEach(drawPath)
      g.fill('evenodd')
    }
  }
  function label(text,x,y,colour,size,halo='white'){
    g.font='600 '+size+'px "Avenir Next", system-ui, sans-serif'
    g.textAlign='center'
    g.textBaseline='middle'
    g.lineWidth=3.4
    g.strokeStyle=halo
    g.strokeText(text,x,y)
    g.fillStyle=colour
    g.fillText(text,x,y)
  }
  const visible=(x,z,d=0)=>Math.abs(x-cx)<width/2/k+d&&Math.abs(z-cz)<height/2/k+d
  function paint(){
    dirty=0
    g.setTransform(pixels,0,0,pixels,0,0)
    g.fillStyle='#afdae4'
    g.fillRect(0,0,width,height)
    const frame=tiles.filter(([x,z])=>visible((x+.5)*2000,(z+.5)*2000,1010))
    g.save()
    g.translate(width/2,height/2)
    g.scale(k,k)
    g.translate(-cx,-cz)
    for(const [,,land,water,green] of frame){
      areas(land,'#edf0e8')
      areas(water,'#afdae4')
      if(k>.025)areas(green,'#bdddbb')
    }
    g.lineCap='round'
    g.lineJoin='round'
    for(const [, , , , ,roads] of frame){
      for(const [weight,...p] of roads){
        if((k<.05&&weight<10)||(k<.13&&weight<7))continue
        g.beginPath()
        drawPath(p)
        g.lineWidth=Math.max(.8/k,weight*.92)
        g.strokeStyle=weight>=10?'#f8d89d':'white'
        g.stroke()
      }
    }
    // Street survey markers carry the exact outline in the same projection.
    // Keep openings in courtyard polygons transparent.
    if(markers[0]?.shape){
      for(const m of markers){
        if((k<.39&&m!==active)||!visible(m.x,m.z,260))continue
        g.beginPath()
        for(const ring of m.shape){
          drawPath(ring)
          g.closePath()
        }
        g.fillStyle=m.color+(m===active?'87':'42')
        g.fill('evenodd')
        g.lineWidth=(m===active?2.6:1.1)/k
        g.strokeStyle=m===active?'#082f40':m.color
        g.stroke()
      }
    }
    g.restore()
    for(const [x,z,name] of labels){
      if(!visible(x,z)||k<.065&&Math.hypot(x,z)<2800)continue
      label(name,...map([x,z]),'#546a70',k<.048?11:13,'#f7faf5e0')
    }
    if(k<.065) label('Panamá',...map([-900,0]),'#344e58',15)
    if(k>.07)label('Bahía de Panamá',...map([-318,690]),'#417682',15,'#b8dfe8')
    const tileMode=markers[0]?.kind==='tile'
    const bins=new Map()
    hits=[]
    for(const m of markers){
      const {x,z}=m
      if(!visible(x,z,tileMode?1000:60/k))continue
      const [a,b]=map([x,z])
      if(tileMode){
        const side=2000*k
        g.fillStyle=m===active?'#ffdc5580':'#78569a21'
        g.strokeStyle=m===active?'#694985':'#7e60a074'
        g.lineWidth=m===active?2:1
        g.fillRect(a-side/2,b-side/2,side,side)
        g.strokeRect(a-side/2,b-side/2,side,side)
        if(side>92)label(m.id.slice(5),a,b,'#533076',12)
        hits.push({a,b,rows:[m],side})
      }else{
        const size=k<.26?29:21
        const key=k>.95?m.id:Math.floor(x*k/size)+','+Math.floor(z*k/size)
        if(!bins.has(key))bins.set(key,{a:0,b:0,rows:[]})
        const bin=bins.get(key)
        bin.a+=a
        bin.b+=b
        bin.rows.push(m)
      }
    }
    const pin=(x,y,r,color,circle)=>{
      g.beginPath()
      if(circle==='diamond'){
        g.moveTo(x,y-r-1)
        g.lineTo(x+r+1,y)
        g.lineTo(x,y+r+1)
        g.lineTo(x-r-1,y)
        g.closePath()
      }else if(circle)g.arc(x,y,r,0,2*Math.PI)
      else g.rect(x-r,y-r,r*2,r*2)
      g.fillStyle=color
      g.fill()
      g.lineWidth=1.7
      g.strokeStyle='white'
      g.stroke()
    }
    for(const {a,b,rows} of bins.values()){
      const n=rows.length,x=a/n,y=b/n
      const detail=rows.filter(m=>m.detail==='detailed').length
      const r=n===1?(detail?6.2:4.3):Math.min(16,8+Math.log2(n)*1.25)
      if(rows[0].shape){
        const color=rows.every(m=>m.color===rows[0].color)?rows[0].color:'#123d52'
        pin(x,y,r,color,n>1||rows[0].symbol)
      }else pin(x,y,r,detail?accents[0]:accents[1],!!detail||n>1)
      if(n>1){
        if(!rows[0].shape&&detail&&detail<n){
          g.beginPath()
          g.arc(x,y,r-1.6,-Math.PI/2,Math.PI*(1.5-2*detail/n))
          g.strokeStyle='#d5b1fb'
          g.lineWidth=2
          g.stroke()
        }
        g.fillStyle='#fff'
        g.font='bold 11px system-ui'
        g.textAlign='center'
        g.textBaseline='middle'
        g.fillText(n,x,y+.2)
      }
      hits.push({a:x,b:y,rows,r})
    }
    if(active&&!tileMode){
      const [x,y]=map([active.x,active.z])
      if(x>=0&&y>=0&&x<=width&&y<=height){
        g.beginPath()
        g.moveTo(x,y)
        g.bezierCurveTo(x-6,y-13,x-16,y-16,x-16,y-28)
        g.arc(x,y-28,16,Math.PI,2*Math.PI)
        g.bezierCurveTo(x+16,y-16,x+7,y-13,x,y)
        g.fillStyle='#ffdc55'
        g.strokeStyle='#10394d'
        g.lineWidth=2
        g.fill()
        g.stroke()
        if(active.shape)pin(x,y-28,7,active.color,active.symbol)
        else pin(x,y-28,7,active.detail==='detailed'?accents[0]:accents[1],active.detail==='detailed')
        hits.push({a:x,b:y-28,rows:[active],r:16})
      }
    }
    const step=[1,2,5,10,20,50,100,200,500,1000,2000,5000,10000].filter(s=>s*k<=90).pop()||1
    const px=width-18,py=height-38
    label(step<1000?step+' m':step/1000+' km',px-step*k/2,py-12,'#1b3f52',11)
    g.strokeStyle='#1b3f52'
    g.lineWidth=2
    g.beginPath()
    g.moveTo(px-step*k,py-4)
    g.lineTo(px-step*k,py)
    g.lineTo(px,py)
    g.lineTo(px,py-4)
    g.stroke()
  }
  function request(){
    tip.hidden=true
    cx=limits(cx,-24000,46000)
    cz=limits(cz,-42000,12000)
    k=limits(k,.004,12)
    if(!dirty)dirty=requestAnimationFrame(paint)
  }
  function resize(){
    const w=canvas.clientWidth,h=canvas.clientHeight
    if(!w||!h)return
    // The initial observer notification can follow the first paint. Reassigning
    // the same canvas size would clear it for one frame.
    if(w===width&&h===height&&pixels===Math.min(devicePixelRatio,2))return
    pixels=Math.min(devicePixelRatio,2)
    if(width)k*=w/width
    width=w
    height=h
    canvas.width=Math.round(w*pixels)
    canvas.height=Math.round(h*pixels)
    if(!k)k=Math.min(w/4160,h/3220)
    if(dirty)cancelAnimationFrame(dirty)
    tip.hidden=true
    paint()
  }
  function zoom(f,x=width/2,y=height/2){
    const [a,b]=project(x,y)
    k=limits(k*f,.004,12)
    cx=a-(x-width/2)/k
    cz=b-(y-height/2)/k
    request()
  }
  function frame(rows){
    if(!rows.length)return
    const x=rows.map(m=>m.x),z=rows.map(m=>m.z)
    cx=(Math.min(...x)+Math.max(...x))/2
    cz=(Math.min(...z)+Math.max(...z))/2
    const d=rows[0].kind==='tile'?2200:0
    k=Math.min((width-75)/(Math.max(...x)-Math.min(...x)+d||110),
      (height-130)/(Math.max(...z)-Math.min(...z)+d||100),3.5)
    request()
  }
  const pointers=new Map()
  const xy=e=>{const r=canvas.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]}
  const distance=([a,b])=>Math.hypot(a[0]-b[0],a[1]-b[1])
  function find(x,y){
    let closest=Infinity,result
    for(const hit of hits){
      const a=x-hit.a,b=y-hit.b,d=Math.hypot(a,b)
      if(d>=closest)continue
      if(hit.side?Math.max(Math.abs(a),Math.abs(b))<=hit.side/2:d<=Math.max(12,hit.r+4)){
        result=hit
        closest=d
      }
    }
    return result
  }
  let moved=false,total=0
  canvas.onpointerdown=e=>{
    if(e.button!==0)return
    if(!pointers.size){moved=false;total=0}
    canvas.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId,xy(e))
    tip.hidden=true
  }
  canvas.onpointermove=e=>{
    const [x,y]=xy(e)
    if(!pointers.has(e.pointerId)){
      if(e.pointerType!=='mouse')return
      const hit=find(x,y)
      canvas.style.cursor=hit?'pointer':'grab'
      tip.hidden=!hit
      if(hit){
        tip.textContent=hit.rows.length===1?hit.rows[0].name:hit.rows.length+(hit.rows[0].shape?' sites':' models')+' · click to zoom'
        tip.style.left=limits(x+12,6,width-tip.offsetWidth-7)+'px'
        tip.style.top=limits(y-tip.offsetHeight-9,5,height-tip.offsetHeight-7)+'px'
      }
      return
    }
    const [a,b]=pointers.get(e.pointerId),old=[...pointers.values()]
    pointers.set(e.pointerId,[x,y])
    total+=Math.hypot(a-x,b-y)
    if(total>4||pointers.size>1)moved=true
    if(!moved)return
    if(pointers.size===2){
      const pair=[...pointers.values()],d=distance(old)
      if(d>5)zoom(distance(pair)/d,(pair[0][0]+pair[1][0])/2,(pair[0][1]+pair[1][1])/2)
    }else{cx+=(a-x)/k;cz+=(b-y)/k;request()}
  }
  canvas.onpointerleave=()=>{tip.hidden=true}
  canvas.onpointercancel=e=>pointers.delete(e.pointerId)
  canvas.onpointerup=e=>{
    if(!pointers.delete(e.pointerId)||moved)return
    const hit=find(...xy(e))
    if(hit?.rows.length===1)pick(hit.rows[0])
    else if(hit)frame(hit.rows)
  }
  canvas.addEventListener('wheel',e=>{
    if(document.activeElement!==canvas&&!e.ctrlKey)return
    e.preventDefault()
    zoom(Math.exp(-limits(e.deltaY,-150,150)/315),...xy(e))
  },{passive:false})
  canvas.ondblclick=e=>zoom(1.7,...xy(e))
  canvas.onkeydown=e=>{
    const move={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.key]
    if(move){e.preventDefault();cx+=move[0]*75/k;cz+=move[1]*75/k;request()}
    else if(['=','+','-'].includes(e.key))zoom(e.key==='-' ? .65 : 1.55)
  }
  const by=id=>document.getElementById(id)
  by('in').onclick=()=>zoom(1.7)
  by('out').onclick=()=>zoom(1/1.7)
  by('city').onclick=()=>{cx=-510;cz=-540;k=Math.min(width/4160,height/3220);request()}
  by('all').onclick=()=>frame([{x:-24000,z:-42000},{x:46000,z:12000}])
  by('fit').onclick=()=>frame(markers)
  markers=[]
  resize()
  new ResizeObserver(resize).observe(canvas)
  return (list,current,focus)=>{
    markers=list
    active=current
    if(Array.isArray(focus))frame(focus)
    else if(focus==='all')frame(markers)
    else if(active&&(focus||!visible(active.x,active.z))){
      cx=active.x
      cz=active.z
      if(active.kind==='tile')k=Math.min(width/7500,height/5600)
      else if(focus==='zoom')k=active.shape?Math.min(width/275,height/240):Math.min(width/840,height/720)
    }
    request()
  }
}
