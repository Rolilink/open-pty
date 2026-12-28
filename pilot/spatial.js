// Shared, engine-independent page selection. Map coordinates are east and south.
export const step=250
export function distance([w,n,e,s],x,z){
  return Math.hypot(Math.max(w-x,0,x-e),Math.max(n-z,0,z-s))
}
export function* cells([w,n,e,s]){
  for(let i=Math.floor(w/step);i<=Math.floor(e/step);i++)
    for(let j=Math.floor(n/step);j<=Math.floor(s/step);j++)yield i+'_'+j
}
export function focus(index,x,z,radius=500){
  const parents=new Map()
  for(const key of cells([x-radius,z-radius,x+radius,z+radius])){
    const entries=index.cells[key]
    if(!entries)continue
    const [u,v]=key.split('_').map(n=>Number(n)*step)
    const d=distance([u,v,u+step,v+step],x,z)
    if(d>radius)continue
    for(const page of entries){
      const id=page.split('/')[0]
      if(!parents.has(id))parents.set(id,{distance:d,pages:new Map()})
      const group=parents.get(id)
      group.distance=Math.min(d,group.distance)
      if(page!==id)group.pages.set(page,Math.min(d,group.pages.get(page)??Infinity))
    }
  }
  return parents
}
export const detailRange=(active,d)=>d<(active?2200:1850)

function expand(values,scale,delta){
  const pairs=[]
  let x=0,z=0
  for(let i=0;i<values.length;i+=2){
    x+=values[i]
    z+=values[i+1]
    pairs.push([(x*scale+(delta?.[i]??0))/100,(z*scale+(delta?.[i+1]??0))/100])
  }
  return pairs
}
export function decodeBuildings(parent,details=new Map()){
  return parent.shapes.map(([ref,h,basis,page,rings],i)=>{
    const exact=details.get(page)?.[i]
    if(page && details.has(page) && (!exact||exact.length!==rings[0].length))
      throw Error('Incomplete residual for '+ref)
    return [ref,h,basis,rings.map(r=>expand(r,page?20:1,exact))]
  })
}
export function decode(parent,details){
  const {lines,shapes,...context}=parent
  return {...context,roads:lines.map(([id,w,b,v])=>[id,w,!!b,expand(v,1)]),buildings:decodeBuildings(parent,details)}
}
