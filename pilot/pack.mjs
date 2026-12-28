// In-memory alternate encoding of the existing base. No new extract or tile writes.
import {readFileSync} from 'node:fs'
import {platformIds} from '../src/metro.js'
import {cells,step} from './spatial.js'
const read=file=>JSON.parse(readFileSync('public/city/'+file))
const exact=new Set([...platformIds,'w179141198','w661612253','w533186431','w533186433',
  'w179183849','w360123295',...Object.keys(JSON.parse(readFileSync('public/avenidas.json')).roofs)])
const norm=n=>Math.round(n*100)
function encode(points,scale=1){
  const result=[]
  let x=0,z=0
  for(const [u,v] of points){
    const a=Math.round(norm(u)/scale),b=Math.round(norm(v)/scale)
    result.push(a-x,b-z)
    x=a
    z=b
  }
  return result
}

export function bounds(record,road){
  const vertices=road?record[3]:record[3].flat()
  const pad=road?record[1]/2+3:2
  let w=Infinity,n=w,e=-w,s=e
  for(const [x,z] of vertices){
    w=Math.min(w,x);n=Math.min(n,z);e=Math.max(e,x);s=Math.max(s,z)
  }
  return [w-pad,n-pad,e+pad,s+pad]
}

// Original row order is stable within a pinned extract, even for a relation
// with several outers or a way split by the extraction boundary.
export const partKey=(owner,type,id,i)=>[owner,type,id,i].join('/')
function split(parts,size,id,leaves){
  const roads=[],buildings=[]
  for(const part of parts)(part.road?roads:buildings).push(part.row)
  if(size<=step || (buildings.length<=256 && JSON.stringify({roads,buildings}).length<=65536)){
    for(const p of parts)p.leaf=id
    leaves.set(id,size)
    return
  }
  const quads=new Map()
  for(const part of parts){
    const [w,n,e,s]=part.box
    const q=[Math.floor((w+e)/size),Math.floor((n+s)/size)].join('_')
    if(!quads.has(q))quads.set(q,[])
    quads.get(q).push(part)
  }
  for(const [q,items] of quads)split(items,size/2,id+'/'+q,leaves)
}

export function pack({audit=false}={}){
  const {tiles,origin,scale,sha256,size}=read('manifest.json')
  const index={origin,scale,sha256,size,step,cells:{}}
  const assets=new Map(),postings=new Map(),leaves=new Map(),parts=[]
  const post=(key,id)=>{
    if(!postings.has(key))postings.set(key,new Set())
    postings.get(key).add(id)
  }
  let heavy=0
  for(const {file,x,z} of tiles){
    const owner=file.slice(0,-5),data=read(file)
    const {roads,buildings,...context}=data
    const rows=[]
    for(const [group,road] of [[roads,true],[buildings,false]])
      group.forEach((row,i)=>rows.push({row,i,road,owner,box:bounds(row,road)}))
    split(rows,size,owner,leaves)
    if(!leaves.has(owner))heavy++
    const parent={...context,lines:roads.map(([id,w,b,v])=>[id,w,Number(b),encode(v)]),shapes:[]}
    for(const p of rows){
      const [ref,h,basis,rings]=p.row
      // Roads stay lossless and resident for relief texture and rail clearance.
      // Small or complex outlines, holes and special structures stay exact.
      if(!p.road){
        let page=''
        if(p.leaf!==owner && !exact.has(ref) && rings.length===1 && rings[0].length<=12 &&
           Math.min(p.box[2]-p.box[0],p.box[3]-p.box[1])>8){
          const delta=rings[0].flat().map(n=>norm(n)-20*Math.round(norm(n)/20))
          const rounded=rings[0].map(([u,v])=>[Math.round(norm(u)/20),Math.round(norm(v)/20)])
          // Only round convex outlines whose winding and corners survive.
          const convex=pts=>{
            const signs=pts.map(([a,b],i)=>{
              const [c,d]=pts[(i+1)%pts.length],[e,f]=pts[(i+2)%pts.length]
              return Math.sign((c-a)*(f-b)-(d-b)*(e-a))
            })
            return signs.every(n=>n===signs[0])?signs[0]:0
          }
          const sign=convex(rounded)
          if(sign && sign===convex(rings[0]) && delta.some(Boolean)){
            page=p.leaf
            if(!assets.has(page))assets.set(page,{})
            assets.get(page)[p.i]=delta
          }
        }
        parent.shapes.push([ref,h,basis,page,rings.map(r=>encode(r,page?20:1))])
        p.page=page
      }
      for(const key of cells(p.box))post(key,p.page||owner)
      if(audit)parts.push({...p,key:partKey(owner,p.road?'road':'building',ref,p.i)})
    }
    assets.set(owner,parent)
  }
  for(const [cell,set] of postings)index.cells[cell]=[...set].sort()
  assets.set('index',index)
  return {assets,index,parts,leaves,heavy}
}
