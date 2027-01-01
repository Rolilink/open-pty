// SPDX-License-Identifier: CC0-1.0
// Street centerlines and way IDs © OpenStreetMap contributors (ODbL 1.0).
// Estimated visual grades, in meters above terrain. The approach extends
// past the tagged bridge mouth. Original OSM bridge flags remain unchanged.
import {northDetails} from './north_streets.js'

// [first end, last end, linked way at first end, linked way at last end]
// A null way meets the retained outside road at the study boundary.
const joins=new Map([
  [385918343,[5.46,5.46,1294592952,385918354]],
  [385918360,[5.46,5.46,1348010278,385918347]],
  [385885874,[5.46,4,1552620521,null]],
  [385885876,[5.46,5.46,618631006,1552620524]],
  [29426469,[4.28,4.28,1552620523,29426468]],
  [29426474,[4.28,4.28,383817337,1552620522]],
  [179141265,[3.21,2.47,82220754,82220755]],
  [179183869,[5.16,5.16,619873987,179183870]],
  [865813099,[4,2.13,null,1124250394]]
])

// [at first point, height at joint, horizontal run]
// Grouping by parent way here also handles approaches owned by a different
// streaming tile. Nothing is inferred from proximity across the carriageway.
const banks=new Map([
  [1294592952,[false,5.46,63]], [385918354,[true,5.46,63]],
  [1348010278,[false,5.46,63]], [385918347,[true,5.46,63]],
  [1552620521,[false,5.46,58]], [618631006,[false,5.46,58]],
  [1552620524,[true,5.46,58]], [1552620523,[false,4.28,52]],
  [29426468,[true,4.28,52]], [383817337,[false,4.28,52]],
  [1552620522,[true,4.28,52]], [82220754,[false,3.21,29]],
  [82220755,[true,2.47,17.8]], [619873987,[false,5.16,65]],
  [179183870,[true,5.16,69]], [1124250394,[true,2.13,14.8]]
])
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
function bank(points,w,[forward,level,run]){
  const p=forward?points:points.slice().reverse(),steps=[]
  const base=.32+w*.015
  let s=0
  for(let i=1;i<p.length&&s<run;i++){
    const a=p[i-1],b=p[i],d=distance(a,b)
    if(d<.01)continue
    const u=(b[0]-a[0])/d,v=(b[1]-a[1])/d
    steps.push({x:a[0],z:a[1],u,v,s,d:Math.min(d,run-s)})
    s+=d
  }
  const rise=r=>Math.max(0,(level-base)*(1-Math.max(r,0)/run))
  function lift(x,z){
    let best=Infinity,along=run
    for(const seg of steps){
      const a=x-seg.x,b=z-seg.z,t=Math.min(seg.d,Math.max(0,a*seg.u+b*seg.v))
      const err=(a-seg.u*t)**2+(b-seg.v*t)**2
      if(err<best){best=err;along=t+seg.s}
    }
    return rise(along)
  }
  return {steps,base,w,lift,rise,level,forward}
}

function recrown([id,above,lines,piers,index]){
  const [lo,hi]=joins.get(id)
  const paths=lines.map(p=>{
    const arc=[0]
    for(let i=1;i<p.length;i++)arc.push(arc[i-1]+distance(p[i-1],p[i]))
    const L=arc.at(-1)
    return p.map(([x,z],i)=>{
      const h=id===865813099?lo+(hi-lo)*arc[i]/L:
        Math.min(5.93,lo+.136*arc[i],hi+.136*(L-arc[i]))
      return [x,z,h]
    })
  })
  return [id,above,paths,piers.map(([x,z,a])=>{
    const q=[x,z],near=paths.flat().reduce((u,v)=>distance(u,q)<distance(v,q)?u:v)
    return [x,z,a,near[2]]
  }),index]
}

export function westernBanks(scene,roads){
  const out=new Map()
  if(!scene)return out
  for(const [i,span] of scene.spans)if(joins.has(span[0]))scene.spans.set(i,recrown(span))
  for(const [i,spec] of scene.ways){
    const id=spec[7]
    if(banks.has(id))out.set(id,bank(roads[i][3],spec[3],banks.get(id)))
  }
  return out
}

export function roadSurface(profiles,id,ground){
  const p=profiles.get(id)
  return p?(x,z)=>ground(x,z)+p.lift(x,z):ground
}

function shoulder(batch,p,ground,id){
  const grassy=id===619873987||id===179183870
  for(const s of p.steps){
    const at=(d,side,extra,h)=>{
      const r=side*(p.w/2+extra),x=s.x+s.u*d-s.v*r,z=s.z+s.v*d+s.u*r
      return [x,ground(x,z)+(h===null?-.24:p.rise(s.s+d)+p.base+h),z]
    }
    for(const side of [-1,1]){
      const n=Math.ceil(s.d/2.7)
      for(let i=1;i<=n;i++){
        const a=side>0?(i-1)*s.d/n:i*s.d/n,b=side>0?i*s.d/n:(i-1)*s.d/n
        const outer=grassy?2.45:.3
        const top=t=>at(t,side,.22,-.04)
        const foot=t=>at(t,side,outer,null)
        batch.tint(grassy?0x89995c:0xa29e8e)
        batch.quad(foot(a),foot(b),top(b),top(a))
        batch.quad(foot(b),foot(a),top(a),top(b))
        batch.tint(grassy?0x957544:0xbab8a9)
        batch.quad(top(a),top(b),at(b,side,.22,.27),at(a,side,.22,.27))
        batch.quad(at(a,side,.22,.27),at(b,side,.22,.27),at(b,side,-.01,.27),at(a,side,-.01,.27))
        batch.quad(at(a,side,-.01,.27),at(b,side,-.01,.27),at(b,side,-.01,-.08),at(a,side,-.01,-.08))
      }
    }
  }
  // Close only the outer end of the bank. Keep the through road open.
  const {x,z,u,v}=p.steps[0]
  const end=(r,h)=>{
    const X=x-v*r,Z=z+u*r
    return [X,ground(X,Z)+h,Z]
  }
  const w=p.w*.5+.22
  batch.tint(0x918f85)
  const face=[end(-w,-.3),end(w,-.3),end(w,p.level-.08),end(-w,p.level-.08)]
  batch.quad(...face);batch.quad(...face.reverse())
}

function beams(batch,scene,ground){
  for(const [id,,paths,,i] of scene.spans){
    if(!joins.has(id)||id===865813099)continue
    const width=scene.ways.get(i)[3]
    for(const path of paths){
      for(let j=1;j<path.length;j++){
        const a=path[j-1],b=path[j],d=distance(a,b)
        if(d<.01)continue
        function at(pt,r,h){
          const x=pt[0]-(b[1]-a[1])*r/d,z=pt[1]+(b[0]-a[0])*r/d
          return [x,ground(x,z)+pt[2]+h,z]
        }
        for(const step of [-.39,-.13,.13,.39]){
          const l=step*width-.145,r=step*width+.145
          batch.tint(0x898a82)
          for(const [t,u,v] of [[l,a,b],[r,b,a]])batch.quad(at(u,t,-.44),at(v,t,-.44),at(v,t,-.86),at(u,t,-.86))
          batch.tint(0x6c726e)
          batch.quad(at(a,l,-.86),at(a,r,-.86),at(b,r,-.86),at(b,l,-.86))
        }
        if(id===179183869){
          batch.tint(0xb38d49)
          for(const side of [-1,1]){
            const r=side*(width/2+.01)
            const [u,v]=side>0?[a,b]:[b,a]
            batch.quad(at(u,r,-.36),at(v,r,-.36),at(v,r,.05),at(u,r,.05))
            batch.quad(at(v,r,-.36),at(u,r,-.36),at(u,r,.05),at(v,r,.05))
          }
        }
      }
    }
  }
}

export function westernDetails(batch,scene,ground,profiles){
  if(!scene)return
  beams(batch,scene,ground)
  if(!profiles.size)return northDetails(batch,scene,ground)
  const extra=new Map()
  for(const [id,p] of profiles){
    shoulder(batch,p,ground,id)
    extra.set(id,{paint:[],walk:[],junctions:[],items:[]})
  }
  const fields={paint:0,walk:0,junctions:2,items:4}
  const layers=scene.layers.map(layer=>{
    const base={districtPass:layer.districtPass,stairs:layer.stairs,courts:layer.courts}
    for(const [field,column] of Object.entries(fields)){
      base[field]=layer[field].filter(row=>{
        const group=extra.get(row[column])
        if(!group)return true
        group[field].push(row)
        return false
      })
    }
    return base
  })
  northDetails(batch,{widths:scene.widths,layers},ground)
  for(const [id,group] of extra){
    const widths=new Map([[id,scene.widths.get(id)]])
    northDetails(batch,{widths,layers:[group]},roadSurface(profiles,id,ground))
  }
}
