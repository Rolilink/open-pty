// SPDX-License-Identifier: CC0-1.0
// Road centerlines, tags and fixture positions © OpenStreetMap contributors,
// ODbL 1.0. Cross sections, pavement colors, grades and generic planting
// are visual estimates. No external image, texture or live API dependency.
import {fitCrossing,ameliaCrossing,blueCanopy} from './amelia_crossing.js'
import {ameliaPlanting} from './amelia_verges.js'
import {districtGreen} from './district_green.js'
import {districtTransit} from './district_transit.js'
import {districtSteps} from './district_steps.js'
import {districtPitch} from './district_courts.js'
import districts from './curb-tiles.json' with {type:'json'}

export function streetTile(key,read){
  const roots=districts[key]
  if(!roots)return null
  return Promise.all(roots.map(code=>read('curbs/'+code+'/'+key+'.json'))).then(mergeStreets)
}

export function mergeStreets(layers){
  const ways=new Map(),widths=new Map(),spans=new Map()
  for(const data of layers){
    for(const [index,row] of Object.entries(data.ways)){
      if(ways.has(+index))throw Error('Multiple curbs assigned to road segment '+index)
      ways.set(+index,row)
      widths.set(row[7],row[3])
    }
    for(const span of data.decks)spans.set(span[4],rioGrade(span))
  }
  // Join after reading every layer. Manifest order must not affect a
  // boundary way. A separate streamed row can share the same OSM id.
  const extensions=new Set()
  for(const data of layers)for(const [k,[overlap,row]] of Object.entries(data.extensions??{})){
    const index=+k,base=ways.get(index)
    if(extensions.has(index)||!!base!==overlap||row[4]||
        base&&(!base[6].length||base[7]!==row[7]||base.slice(0,5).some((a,i)=>a!==row[i])))
      throw Error('Stale street extension '+k)
    ways.set(index,row)
    widths.set(row[7],row[3])
    extensions.add(index)
  }
  return {ways,widths,spans,layers}
}


// On the covered pedestrian crossing, each approach folds back at a
// landing. Spread the rise over both legs. The middle span stays level
// relative to the terrain. Retain all original source points and tags.
const rioGrades=new Map([
  [1229484533,'switch'],[1229484536,'switch'],
  [88392919,47],[557045697,50],[675062778,50],
  [621509453,31],[749970386,31],[382323004,22],
  [1260655025,14],[1262336719,10],[1262336726,9],[382323005,10]
])
function rioGrade([id,above,paths,piers,index]){
  const plan=rioGrades.get(id)
  if(!plan)return [id,above,paths,piers,index]
  const supports=[]
  const graded=paths.map(path=>{
    const arc=[0]
    for(let i=1;i<path.length;i++){
      const [x,z]=path[i-1]
      arc.push(arc[i-1]+Math.hypot(path[i][0]-x,path[i][1]-z))
    }
    const L=arc.at(-1),start=path[0][2],end=path.at(-1)[2]
    const top=Math.max(...path.map(p=>p[2]))
    const len=plan==='switch'?L:Math.min(plan,L*(start===top||end===top?.83:.46))
    const result=path.map(([x,z],i)=>{
      const d=arc[i]
      if(plan==='switch'){
        const landing=id===1229484533?[18.08,22.87]:[24.57,27.71]
        const run=d-Math.min(landing[1]-landing[0],Math.max(0,d-landing[0]))
        return [x,z,start+(end-start)*run/(L-landing[1]+landing[0])]
      }
      return [x,z,Math.min(top,start+(top-start)*d/len,end+(top-end)*(L-d)/len)]
    })
    if(plan==='switch'){
      const target=id===1229484533?21.56:25.32
      const k=arc.findIndex(v=>v>=target),[x,z,h]=result[k]
      supports.push([x,z,Math.atan2(z-result[k-1][1],x-result[k-1][0])*180/Math.PI,h])
    }
    return result
  })
  for(const [x,z,azimuth] of piers){
    const distance=p=>Math.hypot(p[0]-x,p[1]-z)
    const nearest=graded.flat().reduce((p,q)=>distance(p)<distance(q)?p:q)
    if(nearest[2]>1)supports.push([x,z,azimuth,nearest[2]])
  }
  return [id,above,graded,supports,index]
}

const paths=new Set(['footway','cycleway','steps','path','pedestrian'])
const gravel=new Set(['gravel','fine_gravel','pebblestone','ground','dirt','unpaved'])
const cast=new Set(['paving_stones','concrete','concrete:plates','stone'])
function colorFor(kind,surface,i){
  if(gravel.has(surface))return 0xb39f7e
  if(paths.has(kind))return kind==='path'?0xb29c79:0xd6cbb6
  if(cast.has(surface))return 0xa6a49b
  if(kind==='service')return i%3?0x929187:0x8e9089
  if(kind==='residential'||kind==='unclassified')return [0x848685,0x878682,0x808382][i%3]
  return kind.endsWith('_link')?0x717676:0x686e71
}

function offsets(points,d){
  return points.map(([x,z],i)=>{
    const a=points[Math.max(0,i-1)],b=points[Math.min(points.length-1,i+1)]
    const dx=b[0]-a[0],dz=b[1]-a[1],r=d/Math.max(.001,Math.hypot(dx,dz))
    return [x-dz*r,z+dx*r]
  })
}

// A planar lane needs only two triangles regardless of its slope.
// Subdivide over grade changes using the local relief sampler. The center
// of the same diagonal is used by the painted line and the asphalt.
function gradeStrip(batch,path,w,y,ground,overlap,tolerance){
  for(let i=1;i<path.length;i++){
    const [x,z]=path[i-1],dx=path[i][0]-x,dz=path[i][1]-z,L=Math.hypot(dx,dz)
    if(L<.001)continue
    function point(t,s){
      const a=x+dx*t-dz*s/L,b=z+dz*t+dx*s/L
      return [a,ground(a,b)+y,b]
    }
    const n=Math.ceil(L/8)
    for(let j=0;j<n;j++){
      const a=(j===0?-w*overlap/L:j/n),b=j+1===n?1+w*overlap/L:(j+1)/n
      const mid=(a+b)*.5
      const q=point(a,w*.5),r=point(b,w*.5),s=point(b,-w*.5),t=point(a,-w*.5)
      const error=(p,a,b)=>Math.abs(p[1]-(a[1]+b[1])*.5)
      let err=error(point(mid,0),q,s)
      if(w>2)err=Math.max(err,error(point(a,0),q,t),error(point(b,0),r,s))
      if(L/n>4)err=Math.max(err,error(point(mid,w*.5),q,r),error(point(mid,-w*.5),s,t))
      if(err<=tolerance){
        batch.quad(q,r,s,t)
      }else{
        // Probe the center and edges first. On uneven patches, tessellate
        // across and along the carriageway independently. Keep 3 m cells
        // where the center line or an edge actually needs the precision.
        const errAcross=Math.max(error(point(a,0),q,t),error(point(b,0),r,s))
        const errAlong=Math.max(error(point(mid,w*.5),q,r),error(point(mid,-w*.5),s,t))
        const spacing=d=>d>.055?3:d>.027?4:5
        const M=Math.ceil(w/spacing(errAcross)),N=Math.ceil((b-a)*L/spacing(errAlong))
        for(let u=0;u<M;u++){
          const l=w*(.5-u/M),right=l-w/M
          for(let v=0;v<N;v++){
            const start=a+(b-a)*v/N,end=a+(b-a)*(v+1)/N
            batch.quad(point(start,l),point(end,l),point(end,right),point(start,right))
          }
        }
      }
    }
  }
}

function paint(batch,path,width,y,ground,dash=false){
  if(!dash){
    batch.street(path,width,y,ground,0,true)
    return
  }
  let phase=0
  for(let i=1;i<path.length;i++){
    const [x,z]=path[i-1],dx=path[i][0]-x,dz=path[i][1]-z,L=Math.hypot(dx,dz)
    if(L<.01)continue
    const p=d=>[x+dx*d/L,z+dz*d/L]
    for(let d=-phase;d<L;d+=7.5){
      const a=Math.max(0,d),b=Math.min(L,d+3.2)
      if(b-a>.03)batch.street([p(a),p(b)],width,y,ground,0,true)
    }
    phase=(phase+L)%7.5
  }
}

// A walk follows its original side of travel. The collision pass in the
// compiler has already cut it at buildings, driveways and crossing nodes.
function walkway(batch,points,sign,confirmed,y,ground){
  batch.tint(confirmed?0xded4bf:0xcac1af)
  gradeStrip(batch,points,1.35,y,ground,.036,.042)
  const inner=offsets(points,-.61*sign)
  batch.tint(0xe3dfd0)
  gradeStrip(batch,inner,.17,y+.038,ground,.08,.042)
  const v=([x,z])=>[x,ground(x,z)+y+.036,z]
  batch.tint(0x97948a)
  for(let j=1;j<inner.length;j++){
    const a=v(inner[j-1]),b=v(inner[j])
    const c=[b[0],b[1]-.27,b[2]],d=[a[0],a[1]-.27,a[2]]
    if(sign>0)batch.quad(a,b,c,d)
    else batch.quad(b,a,d,c)
  }
}

function deck(batch,span,w,kind,color,ground){
  const [id,above,paths3,piers]=fitCrossing(span,ground)
  const foot=paths.has(kind),edge=foot?.083:.147
  for(const points of paths3){
    const left=offsets(points,-w*.5),right=offsets(points,w*.5)
    let previous
    for(const [i,[x,z,h]] of points.entries()){
      const [ax,az]=left[i],[bx,bz]=right[i]
      const row=(u,dy=0)=>{
        const X=ax+(bx-ax)*u,Z=az+(bz-az)*u
        return [X,(id===ameliaCrossing?0:ground(X,Z))+h+dy,Z]
      }
      if(previous){
        batch.tint(color)
        batch.quad(previous(1),row(1),row(0),previous(0))
        batch.tint(0x828783)
        batch.quad(previous(0,-.45),row(0,-.45),row(1,-.45),previous(1,-.45))
        for(const side of [0,1]){
          const [a,b]=side?[previous,row]:[row,previous]
          const inner=side?1-edge/w:edge/w
          batch.tint(0xaaa99f)
          batch.quad(a(side,-.45),b(side,-.45),b(side,.16),a(side,.16))
          batch.tint(0xddd8cb)
          batch.quad(a(side,.16),b(side,.16),b(inner,.16),a(inner,.16))
          batch.tint(0x626f6e)
          for(const y of (foot?[.53,1.01]:[.75])){
            batch.quad(a(side,y-.09),b(side,y-.09),b(side,y),a(side,y))
            batch.quad(b(inner,y-.09),a(inner,y-.09),a(inner,y),b(inner,y))
            batch.quad(a(side,y),b(side,y),b(inner,y),a(inner,y))
          }
        }
        if(id===ameliaCrossing)blueCanopy(batch,previous,row,i)
        if(foot&&sheltered.has(id))coveredSpan(batch,previous,row,i%3===0||i===points.length-1)
        if(!foot&&above&&w>=9&&i%3!==0){
          batch.tint(0xe9e0bd)
          batch.quad(previous(.509,.025),row(.509,.025),row(.491,.025),previous(.491,.025))
        }
      }
      if(!foot||i%2===0||i===points.length-1){
        batch.tint(0x646c67)
        for(const side of [0,1]){
          const [X,Y,Z]=row(side)
          batch.polygon([[[X-.05,Z-.05],[X+.05,Z-.05],[X+.05,Z+.05],[X-.05,Z+.05]]],Y+(foot?1:.75),Y+.15)
        }
      }
      previous=row
    }
  }
  for(const [x,z,a,h] of piers){
    const {box}=shape(batch,x,z,ground(x,z),a)
    box(0,0,1.18,foot?.85:1.46,-.45,h-.83,0xa8a89e)
    box(0,0,1.64,w*.78,h-.89,h-.44,0xbcb9af,0xbcb9af,true)
  }
}

export function northRoad(batch,layer,index,id,points,width,y,ground){
  const spec=layer?.ways.get(index)
  if(!spec)return false
  const [,kind,surface,w,raised,inside,outside,ref]=spec
  if(ref!==id||w!==width)throw Error('Stale road row for '+id)
  if(outside.length){
    for(const path of outside){
      if(w>=7){
        batch.tint(0xabaea6)
        batch.street(path,w+2,y-.08,ground)
      }
      batch.tint(w>=9?0xfff6da:0xf4efe2)
      batch.street(path,w,y,ground)
    }
  }
  const color=colorFor(kind,surface,id)
  if(raised){
    const span=layer.spans.get(index)
    if(!span||id!==span[0])throw Error('Missing bridge profile '+id)
    deck(batch,span,w,kind,color,ground)
    return true
  }
  for(const path of inside.length?inside:[points]){
    if(w>=7){
      batch.tint(0xaaa99e)
      for(const side of [-1,1])gradeStrip(batch,offsets(path,side*(w*.5+.085)),.45,y-.06,ground,.08,.045)
    }
    batch.tint(color)
    gradeStrip(batch,path,w,y,ground,.065,w>=7?.016:.044)
  }
  return true
}

export function northDetails(batch,layer,ground){
  if(!layer)return
  if(layer.layers.some(row=>row.districtPass))ameliaPlanting(batch,layer.widths,ground)
  if(layer.widths.has(623167652))terranoWall(batch,ground)
  const height=id=>.32+layer.widths.get(id)*.015
  for(const streets of layer.layers){
    for(const [id,sign,confirmed,points] of streets.walk)
      walkway(batch,points,sign,confirmed,height(id)+.135,ground)
    for(const [id,lanes,oneway,points] of streets.paint){
      const width=layer.widths.get(id)
      for(let i=1;i<lanes;i++){
        const mid=!oneway&&i*2===lanes
        batch.tint(mid?0xecc57c:0xeee9df)
        paint(batch,offsets(points,width*(i/lanes-.5)),mid?.15:.128,height(id)+.039,ground,!mid)
      }
    }
    for(const [,,id,x,z,deg,marked] of streets.junctions){
      const a=deg*Math.PI/180,u=cos(a),v=sin(a),width=layer.widths.get(id)
      const pt=(s,r)=>[x+s*u-r*v,z+s*v+r*u]
      if(marked) {
        batch.tint(0xeeeae0)
        for(let r=-width*.5+.45;r<width*.5-.18;r+=.83)
          batch.street([pt(-1.35,r),pt(1.35,r)],.39,height(id)+.068,ground,0,true)
      }
      batch.tint(0xc9b887)
      for(const s of [-1,1]){
        const spot=(d,r,lift)=>{
          const [a,b]=pt(d,r*s)
          return [a,ground(a,b)+height(id)+lift,b]
        }
        // Taper the landing to the road across the clipped walk. Both
        // marked and unmarked crossings get a continuous lowered edge.
        const inner=width*.5-.035,outer=width*.5+1.38
        const ends=[spot(-1.23,inner,.028),spot(1.23,inner,.028),
          spot(1.23,outer,.136),spot(-1.23,outer,.136)]
        batch.quad(...(s>0?ends.reverse():ends))
      }
    }
    for(const item of streets.items){
      if(streets.districtPass && (districtTransit(batch,item,ground) || districtGreen(batch,item,ground)))continue
      furnish(batch,item,ground)
    }
    for(const row of streets.stairs??[])districtSteps(batch,row.points,row.width,ground,row)
    for(const row of streets.courts??[])districtPitch(batch,row,ground)
  }
}

// Small, deterministic shapes for the selected streets. Each item records
// its source node and version, or 0,0 for a purely illustrative placement.
const TAU=Math.PI*2
const {sin,cos}=Math
const leaf=[0x4e7852,0x668650,0x50876b,0x799857,0x57754b]
const sunny=[0x77995c,0x91ac5a,0x75a57a,0xa4b568,0x7e9858]
const trunk=0x856450, metal=0x465c63, concrete=0xbdbcb0, pale=0xeee8d4

// Positive local U follows the street. The front faces the carriageway
// at negative V. Keep the running surface clear even on the outside of a bend.
function shape(batch,x,z,base,degrees) {
  const a=degrees*TAU/360, e=cos(a), f=sin(a)
  const p=(u,v,h)=>[x+u*e-v*f,base+h,z+u*f+v*e]
  function box(u,v,width,depth,low,high,color,cap=color,floor=false) {
    const ring=h=>[p(u-width/2,v-depth/2,h),p(u+width/2,v-depth/2,h),
      p(u+width/2,v+depth/2,h),p(u-width/2,v+depth/2,h)]
    const bottom=ring(low),top=ring(high)
    batch.tint(color)
    for(let i=0;i<4;i++) {
      const j=(i+1)%4
      batch.quad(bottom[i],top[i],top[j],bottom[j])
    }
    if(floor)batch.quad(...bottom)
    batch.tint(cap)
    batch.quad(...top.reverse())
  }
  return {p,box}
}

function furnish(batch,item,ground){
  const [kind,x,z,angle,parent,node]=item
  // Seats and paving objects need the height of the walk, not the
  // elevation of the bare terrain below it.
  const lift=(kind==='bus_shelter'||kind==='bus_stop')?.54:kind==='bench'?.12:0
  const {p,box}=shape(batch,x,z,ground(x,z)+lift,angle)
  const key=(Math.imul(Math.round(x*31),73856093)^Math.imul(Math.round(z*23),19349663)^parent^node)>>>0
  const t=(key%199)/199, m=(key>>>9)%5
  function crown(u,v,h,r,high,n,tint){
    const top=p(u+.11*r,v-.12*r,h+high),base=p(u,v,h-.64*high)
    const around=i=>{
      const q=TAU*(i/n+t)
      return p(u+r*cos(q),v+r*.87*sin(q),h+.1*high*cos(q*3))
    }
    let a=around(0)
    for(let i=1;i<=n;i++){
      const b=around(i)
      batch.tint(sunny[tint])
      batch.triangle(a,top,b)
      batch.tint(leaf[tint])
      batch.triangle(a,b,base)
      a=b
    }
  }
  function seat(){
    for(const u of [-.59,.59])box(u,0,.105,.34,-.14,.57,metal)
    box(0,-.092,1.67,.64,.5,.61,0x88573c,0xba855a,true)
    box(0,.202,1.67,.085,.63,1.07,0x976641,0xc59268,true)
  }
  if(kind==='shade'||kind==='tree'){
    const h=3.75+2.15*t,r=2.06+t*1.04
    box(0,0,.235,.24,-.42,h+.1,trunk)
    // Fan side lobes along the verge, keeping their low points above eye height.
    crown(.11,0,h+.22,r,1.51+t,7,m)
    const flip=key%2?1:-1
    crown(flip*.66*r,.19,h+.04,r*.72,1.20+t*.49,6,(m+2)%5)
    if(key%4!==1)crown(-flip*.55*r,-.21,h+.5,r*.78,1.13+t*.42,6,(m+3)%5)
    if(key%3===0)crown(-.24,.47,h+1.1,r*.68,1.05,5,m)
  }else if(kind==='palm'){
    const h=4.62+t*2.25
    box(0,0,.2,.21,-.25,h,trunk)
    for(let i=0;i<7;i++){
      const q=i*TAU/7+t*TAU,c=cos(q),s=sin(q)
      const length=2.05+.39*(i%3),hi=h+(i%2?.42:.07)
      const a=p(0,0,h-.08),b=p(.85*c+.35*s,.85*s-.35*c,hi)
      const d=p(.85*c-.35*s,.85*s+.35*c,hi)
      const tip=p(length*c,length*s,hi-.84-t)
      batch.tint(leaf[m])
      batch.quad(a,b,tip,d)
      batch.tint(sunny[(i+2)%5])
      batch.quad(a,d,tip,b)
    }
  }else if(kind==='shrub'){
    crown(0,0,.45,.66+t*.2,.62,5,m)
    crown(.54,0,.25,.49,.41,4,(m+1)%5)
  }else if(kind==='grass'||kind==='verge'){
    // Low clumps at grade. No wide flat plane across driveways.
    const size=kind==='grass'?.54:1.05
    crown(0,0,.085,size,.13,5,(m+1)%5)
    batch.tint(sunny[m])
    for(let i=0;i<3;i++){
      const u=(i-1)*.43*size
      const a=p(u-.14,0,.08),b=p(u+.14,0,.08),c=p(u+t*.21,.09,.39+t*.22)
      batch.triangle(a,c,b)
      batch.triangle(b,c,a)
    }
  }else if(kind==='lamp'){
    const h=5.65+t*1.17
    box(0,0,.11,.12,-.17,h,metal)
    box(0,-.57,.112,1.18,h-.08,h+.04,metal,0x88928a,true)
    box(0,-1.16,.37,.69,h-.195,h-.082,0xe9d8a6,0x405562,true)
  }else if(kind==='bus_shelter'||kind==='shelter'){
    for(const u of [-1.14,1.14])box(u,.39,.105,.11,-.28,2.93,metal)
    box(0,.425,2.27,.065,.81,2.59,0x6f9a95,metal,true)
    box(0,-.071,3.04,1.96,2.77,2.98,0x1f7774,0xd1d3bf,true)
    box(0,-.989,2.89,.063,2.58,2.77,metal,pale,true)
    seat()
  }else if(kind==='bench')seat()
  else if(kind==='traffic_signals'){
    box(0,0,.125,.135,-.2,3.62,metal)
    box(0,0,.46,.38,2.68,3.91,0x35464a,0x657774,true)
    for(let i=0;i<3;i++){
      const h=3.53-.335*i
      box(0,-.204,.20,.047,h,h+.195,[0xc76243,0xd6a448,0x52836b][i])
    }
  }else if(kind==='bus_stop'||kind==='stop'||kind==='give_way'){
    box(0,0,.085,.086,-.2,2.67,metal)
    box(0,0,.56,.102,2.18,2.84,kind==='bus_stop'?0x247193:0xb95346,pale,true)
    box(0,-.058,.37,.025,2.44,kind==='bus_stop'?2.69:2.54,pale)
  }else if(kind==='drinking_water'){
    box(0,0,.38,.37,-.2,1.15,metal,0x9ebac1)
    box(0,.12,.1,.09,1.15,1.34,concrete)
  }else if(kind==='waste_basket'){
    box(0,0,.53,.46,-.12,.98,0x385c4c,0x273f38)
  }else if(kind==='bicycle_parking'){
    for(let i=0;i<3;i++){
      for(const v of [-.31,.31])box((i-1)*.44,v,.06,.06,-.1,.86,metal)
      box((i-1)*.44,0,.06,.68,.86,.92,metal)
    }
  }else if(kind==='street_lamp'){
    box(0,0,.145,.14,-.2,5.86,metal)
    box(0,0,.41,.41,5.62,6.04,0xf1deaf,metal,true)
  }else throw Error('Unknown street fixture '+kind)
}

const sheltered=new Set([1229484533,1229484534,1229484536])

// The three mapped legs meet on a landing. The curved blue cover is
// a visual estimate from both approaches, not a surveyed clear height.
function coveredSpan(batch,previous,row,support){
  const arc=(at,j)=>{
    const t=Math.PI*j/8
    return at(.5+.542*Math.cos(t),2.18+.71*Math.sin(t))
  }
  for(let j=0;j<8;j++){
    const a=arc(previous,j),b=arc(row,j),c=arc(row,j+1),d=arc(previous,j+1)
    batch.tint(j===0||j===7?0x223f5d:0x4e7199)
    batch.quad(a,b,c,d)
    batch.tint(0x647d95)
    batch.quad(d,c,b,a)
  }
  if(support){
    for(const side of [.015,.985]){
      const [x,y,z]=row(side)
      batch.tint(0x465764)
      batch.polygon([[[x-.055,z-.055],[x+.055,z-.055],[x+.055,z+.055],[x-.055,z+.055]]],y+2.25,y+1.)
    }
    for(let j=0;j<8;j++){
      const a=arc(row,j),b=arc(row,j+1)
      const low=([x,y,z])=>[x,y-.076,z]
      batch.tint(0x2a475a)
      batch.quad(a,b,low(b),low(a))
      batch.quad(b,a,low(a),low(b))
    }
  }
}

// Match the level parking floor of the Terrano study. The outer face
// has a short railing and an opening at the downhill end. Keep the ramp
// behind the sidewalk. No photo is used as a texture.
function terranoWall(batch,ground){
  const x=1603.14,z=-5069.62,a=1629.03-x,b=-5080.43-z
  const len=Math.hypot(a,b),u=a/len,v=b/len
  const grade=29.185
  const p=(d,t,h)=>[x+d*u-t*v,h,z+d*v+t*u]
  const face=(d,t,r)=>{const [X,,Z]=p(d,t,0);return [X,ground(X,Z)+r,Z]}
  const foot=(d,t)=>face(d,t,-.37)
  const gate=len-5.36
  const point=(d,t)=>p(d,t,grade+.07)
  const front=6.5
  const shoulder=.19
  batch.tint(0x9e9d91)
  batch.quad(point(0,.06),point(0,front),point(gate,front),point(gate,.06))
  batch.tint(0xe0c99f)
  for(let j=0;j<8;j++){
    const lo=j*gate/8,hi=(j+1)*gate/8
    const top=grade+.53
    batch.quad(foot(hi,front),p(hi,front,top),p(lo,front,top),foot(lo,front))
    batch.quad(p(lo,front-shoulder,grade),p(lo,front-shoulder,top),p(hi,front-shoulder,top),p(hi,front-shoulder,grade))
    batch.quad(p(lo,front-shoulder,top),p(lo,front,top),p(hi,front,top),p(hi,front-shoulder,top))
  }
  const {box}=shape(batch,x,z,grade,Math.atan2(v,u)*180/Math.PI)
  for(let i=0;i<=24;i++) box(.09+(gate-.18)*i/24,front-.1,.048,.054,.5,1.37,0x424e4b)
  box(gate/2,front-.1,gate,.09,1.37,1.46,metal)
  box(gate/2,front-.1,gate,.081,.75,.81,metal)
  batch.tint(0xe0c99f)
  batch.quad(foot(0,front),p(0,front,grade+.53),point(0,.06),foot(0,.06))
  batch.quad(foot(gate,.06),point(gate,.06),p(gate,front,grade+.53),foot(gate,front))
  batch.tint(0xada99d)
  batch.quad(point(gate,.06),face(gate,7.38,.49),face(len,7.38,.49),point(len,.06))
}
