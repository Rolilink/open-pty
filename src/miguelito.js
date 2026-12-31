// SPDX-License-Identifier: CC0-1.0
// © OpenStreetMap contributors, ODbL 1.0. Relative rises are visual estimates.
// The actual bridge tag stops at the banks. Extend the visual grade onto
// the approaches without assigning bridge tags to either original road.
function samples(line){
  const out=[]
  let distance=0
  for(let i=1;i<line.length;i++){
    const [x,z]=line[i-1],u=line[i][0]-x,v=line[i][1]-z
    const L=Math.hypot(u,v),n=Math.ceil(L/3)
    for(let j=i===1?0:1;j<=n;j++)out.push([x+u*j/n,z+v*j/n,distance+L*j/n])
    distance+=L
  }
  return out
}

function ramp(line,south){
  const points=samples(line)
  const profile=points.map(([x,z,d])=>[x,z,.47+Math.max(0,south?d*.18:5.46-d*.1)])
  const firstFlat=profile.findIndex((p,i)=>i>0&&p[2]===.47)
  const count=firstFlat<0?profile.length:firstFlat+1
  const raised=profile.slice(0,count),base=points.slice(count-1).map(([x,z])=>[x,z])
  const piers=[]
  for(let i=2;i<count-1;i+=4){
    const [x,z,h]=raised[i]
    if(h<1)continue
    const [a,b]=raised[i-1]
    piers.push([x,z,Math.atan2(z-b,x-a)*180/Math.PI,h])
  }
  return {raised,base:base.length>1?[base]:[],piers}
}

const walks=new Set([613464585,613464586,1258747181,684887070,1258747172,1258747176,1260670683,1266553500,1266553503])
function footProfile([id,high,paths,piers,index]){
  const next=paths.map(path=>{
    const p=samples(path),L=p.at(-1)[2]
    const start=path[0][2],end=path.at(-1)[2],rise=Math.max(...path.map(q=>q[2]))
    const len=Math.min(id===613464585?37:12,L*(start===rise||end===rise?.92:.34))
    return p.map(([x,z,d])=>[x,z,Math.min(rise,start+(rise-start)*d/len,end+(rise-end)*(L-d)/len)])
  })
  const supports=piers.map(([x,z,a])=>{
    const nearest=next.flat().reduce((u,v)=>Math.hypot(u[0]-x,u[1]-z)<Math.hypot(v[0]-x,v[1]-z)?u:v)
    return [x,z,a,nearest[2]]
  }).filter(p=>p[3]>1)
  return [id,high,next,supports,index]
}

export function interchange(scene,roads){
  if(!scene)return scene
  for(const [i,span] of scene.spans)if(walks.has(span[0]))scene.spans.set(i,footProfile(span))
  if(!scene.widths.has(82225434))return scene
  const approaches=new Set([44883649,559472279])
  const start=roads.find(r=>r[0]===559472279)[3][0]
  for(const [i,spec] of scene.ways){
    const id=spec[7]
    if(approaches.has(id)){
      const {raised,base,piers}=ramp(roads[i][3],id===559472279)
      scene.ways.set(i,[...spec.slice(0,4),1,[],base,id])
      scene.spans.set(i,[id,1,[raised],piers,i])
    }else if(id===82225434){
      const [ref,high,paths,piers]=scene.spans.get(i)
      const deck=paths.map(path=>path.map(([x,z])=>[x,z,.47+Math.min(5.46,.18*Math.hypot(x-start[0],z-start[1]))]))
      scene.spans.set(i,[ref,high,deck,piers,i])
    }
  }
  scene.layers=scene.layers.map(layer=>({...layer,walk:layer.walk.filter(([id,,,points])=>
    !approaches.has(id)||(id===44883649&&points.every(p=>p[1]<-6789)))}))
  return scene
}
