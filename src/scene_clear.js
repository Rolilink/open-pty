// SPDX-License-Identifier: CC0-1.0
// A street scene can own one stretch of a long mapped way. Inside the
// outlines of src/scene_clear.json the base map leaves out its ribbons,
// walks, paint, fixtures and canopy, so each stretch has a single owner.
// The source rows stay unchanged. scripts/miguelito_plan.py writes the outlines.

import outlines from './scene_clear.json' with {type:'json'}

function prepare(rows){
  return Object.values(rows).flat().map(ring=>{
    const xs=ring.map(p=>p[0]),zs=ring.map(p=>p[1])
    return {ring,box:[Math.min(...xs),Math.min(...zs),Math.max(...xs),Math.max(...zs)]}
  })
}
const shipped=prepare(outlines)

function inside({ring,box},x,z){
  if(x<box[0]||x>box[2]||z<box[1]||z>box[3])return false
  let hit=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
    const [a,b]=ring[i],[c,d]=ring[j]
    if((b>z)!==(d>z)&&x<(c-a)*(z-b)/(d-b)+a)hit=!hit
  }
  return hit
}

export function clearing(rows){
  const shapes=rows?prepare(rows):shipped
  const cleared=(x,z)=>shapes.some(s=>inside(s,x,z))
  // Pieces of a line outside every outline, or null when nothing is cut.
  function outside(points){
    let w=Infinity,n=Infinity,e=-Infinity,s=-Infinity
    for(const [x,z] of points){w=Math.min(w,x);e=Math.max(e,x);n=Math.min(n,z);s=Math.max(s,z)}
    const near=shapes.filter(({box})=>box[0]<=e&&box[2]>=w&&box[1]<=s&&box[3]>=n)
    if(!near.length)return null
    const cut=(x,z)=>near.some(shape=>inside(shape,x,z))
    const pieces=[]
    let run=[],touched=false,last=points[0],was=cut(...last)
    if(was)touched=true
    else run.push(last)
    for(let i=1;i<points.length;i++){
      const [x,z]=points[i-1],dx=points[i][0]-x,dz=points[i][1]-z
      const steps=Math.max(1,Math.ceil(Math.hypot(dx,dz)))
      for(let k=1;k<=steps;k++){
        const p=k===steps?points[i]:[x+dx*k/steps,z+dz*k/steps],now=cut(...p)
        if(now!==was){
          let a=last,b=p
          for(let r=0;r<8;r++){
            const m=[(a[0]+b[0])/2,(a[1]+b[1])/2]
            if(cut(...m)===was)a=m
            else b=m
          }
          if(now){run.push(a);pieces.push(run);run=[]}
          else run=[b]
        }
        if(now)touched=true
        else if(k===steps)run.push(p)
        last=p;was=now
      }
    }
    if(!touched)return null
    if(run.length)pieces.push(run)
    return pieces.filter(piece=>piece.length>1&&piece.reduce((sum,p,i)=>i?sum+Math.hypot(p[0]-piece[i-1][0],p[1]-piece[i-1][1]):0,0)>.5)
  }
  return {cleared,outside,empty:!shapes.length}
}

// Trim one tile in place. Call after the street layer is merged.
export function clearTile(data,area=clearing()){
  if(area.empty)return data
  const {cleared,outside}=area,streets=data.streetDetails
  const lines=(rows,column)=>rows.flatMap(row=>{
    const kept=outside(row[column])
    return kept?kept.map(piece=>row.map((v,i)=>i===column?piece:v)):[row]
  })
  const extra=[]
  data.roads=data.roads.map((row,index)=>{
    const [id,width,bridge,points]=row,spec=streets?.ways.get(index)
    if(bridge||spec?.[4])return row
    if(spec){
      const inner=spec[5].length?spec[5]:[points],outer=spec[6]
      const a=inner.map(outside),b=outer.map(outside)
      if(a.every(v=>!v)&&b.every(v=>!v))return row
      const keepIn=a.flatMap((v,i)=>v??[inner[i]]),keepOut=b.flatMap((v,i)=>v??[outer[i]])
      if(keepIn.length||keepOut.length){
        streets.ways.set(index,[...spec.slice(0,5),keepIn.length?keepIn:[[points[0],points[0]]],keepOut,spec[7]])
        return row
      }
      streets.ways.delete(index)
      return [id,width,bridge,[points[0],points[0]]]
    }
    const kept=outside(points)
    if(!kept)return row
    for(const piece of kept.slice(1))extra.push([id,width,bridge,piece])
    return [id,width,bridge,kept[0]??[points[0],points[0]]]
  }).concat(extra)
  if(streets)streets.layers=streets.layers.map(layer=>({...layer,
    walk:lines(layer.walk,3),paint:lines(layer.paint,3),
    junctions:layer.junctions.filter(r=>!cleared(r[3],r[4])),
    items:layer.items.filter(r=>!cleared(r[1],r[2])),
    ...(layer.stairs&&{stairs:layer.stairs.filter(r=>!r.points.some(p=>cleared(...p)))}),
    ...(layer.courts&&{courts:layer.courts.filter(r=>!cleared(r.x,r.z))})}))
  if(data.stairs)data.stairs=data.stairs.filter(r=>!r.points.some(p=>cleared(p[0],p[1])))
  return data
}

export function clearTrees(trees,area=clearing()){
  return trees&&!area.empty?trees.filter(([x,z])=>!area.cleared(x,z)):trees
}
