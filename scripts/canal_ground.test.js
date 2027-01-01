// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import {grade,guard} from './display_grade.mjs'

const areas={'perico-flamenco':35,'el-chorrillo':428,'balboa-puerto':863,
  riberas:282,'amador-sur':40,'gamboa-sur':86}
const focus={
  'perico-flamenco':['w74450850'],
  'el-chorrillo':['r18074646'],
  'balboa-puerto':['w1491036171','w1187691339'],
  riberas:['w387400208','w1387430620']
}
const open=new Set(['roof','carport','pavilion','estacion_de_gasolina','grandstand'])
const read=path=>JSON.parse(readFileSync(path,'utf8'))
const lerp=(a,b,t)=>a+(b-a)*t

// Match groundGeometry's vertices, cell refinement and triangle diagonal.
function ground(x,z,cellX,cellZ){
  const step=grade.step(cellX,cellZ)
  const u=cellX+step*Math.floor((x-cellX)/step)
  const v=cellZ+step*Math.floor((z-cellZ)/step)
  const s=(x-u)/step,t=(z-v)/step
  const y=(a,b)=>Math.fround(grade.vertex(a,b))
  const ne=y(u+step,v),sw=y(u,v+step)
  return s+t<=1 ? y(u,v)*(1-s-t)+ne*s+sw*t :
    y(u+step,v+step)*(s+t-1)+ne*(1-t)+sw*(1-s)
}

// Every terrain triangle edge lies on one of these 5 m lattice lines.
// Include both sides of cell seams, where refinement can change the grade.
function* edgeSamples(x,z,u,v){
  const cuts=new Set([0,1])
  for(const [a,b] of [[x,u],[z,v],[x+z,u+v]]){
    for(let line=5*(Math.floor(Math.min(a,b)/5)+1);line<Math.max(a,b);line+=5)
      cuts.add((line-a)/(b-a))
  }
  const sorted=[...cuts].sort((a,b)=>a-b)
  for(let i=1;i<sorted.length;i++){
    const a=sorted[i-1],b=sorted[i],mid=(a+b)/2
    const mx=lerp(x,u,mid),mz=lerp(z,v,mid)
    const cellX=50*Math.floor(mx/50),cellZ=50*Math.floor(mz/50)
    for(const t of [a,b]){
      const px=lerp(x,u,t),pz=lerp(z,v,t)
      yield [t,ground(px,pz,cellX,cellZ),grade(px,pz)]
      if(x===u&&mx%50===0) yield [t,ground(px,pz,cellX-50,cellZ),grade(px,pz)]
      if(z===v&&mz%50===0) yield [t,ground(px,pz,cellX,cellZ-50),grade(px,pz)]
    }
  }
}

function measure(mesh,kind){
  const point=([x,z,y])=>[Math.fround(mesh.center[0]+x/100),
    Math.fround(mesh.center[1]+z/100),y]
  const vertices=mesh.vertices.map(point)
  const base=vertices.reduce((low,v)=>Math.min(low,v[2]),0)
  let start=0,edges=0,raised=0,gap=-Infinity,lip=-Infinity
  let exposed=-Infinity
  for(const [,,,minimum,,end] of mesh.groups){
    if(minimum>0||kind==='bridge'){raised++;start=end;continue}
    for(;start<end;start++){
      const [slot,...indices]=mesh.faces[start]
      const points=indices.map(i=>vertices[i])
      // A vertical face has two horizontal positions. Measure its actual lower
      // and upper edges, including tapered triangles and sloping toes.
      const columns=new Map()
      for(const [x,z,y] of points){
        const key=x+','+z
        if(!columns.has(key)) columns.set(key,[x,z,y,y])
        const c=columns.get(key)
        c[2]=Math.min(c[2],y)
        c[3]=Math.max(c[3],y)
      }
      if(columns.size!==2)continue
      const [[x,z,a,c],[u,v,b,d]]=[...columns.values()]
      if(base>=0||Math.min(a,b)!==base)continue
      edges++
      const height=y=>Math.fround(mesh.ground+y/100)
      for(const [t,terrain,display] of edgeSamples(x,z,u,v)){
        const toe=lerp(height(a),height(b),t)
        const top=lerp(height(c),height(d),t)
        gap=Math.max(gap,toe-Math.min(terrain,display))
        exposed=Math.max(exposed,top-Math.max(terrain,display))
        // Low trim edges are useful threshold proxies on the named sites.
        if((slot===2||slot===5)&&c===d&&c>0&&c<=56)
          lip=Math.max(lip,Math.max(terrain,display)-top)
      }
    }
  }
  return {edges,raised,gap,lip,exposed}
}

const tolerance=.02 // Centimetre mesh quantization and float32 world coordinates.
for(const [area,count] of Object.entries(areas))test(area+' released foundation contact',t=>{
  const {sites,tiles}=read('models/blocks/'+area+'.json')
  const seen=new Set(),failures=[],classes={}
  let edges=0,doors=0,worstGap=-Infinity,leastHead=Infinity,tallSill=-Infinity
  for(const tile of Object.keys(tiles)){
    guard()
    const meshes=read('public/blocks/'+area+'/'+tile+'.json')
    for(const [id,mesh] of Object.entries(meshes)){
      const site=sites[id]
      assert.equal(site?.tile,tile,id)
      assert(!seen.has(id),id)
      seen.add(id)
      const kind=site.kind
      const category=kind==='ruins'?'ruin':open.has(kind)?'open':kind==='bridge'?'bridge':'shell'
      classes[category]=(classes[category]??0)+1
      // A ground-level entrance has two jambs. A full-height door that
      // continues to the buried toe has no explicit sill above the ground.
      for (const [slot,...idx] of mesh.faces) {
        if(slot!==6)continue
        const pts=idx.map(i=>mesh.vertices[i]),high=Math.max(...pts.map(p=>p[2]))
        const foot=pts.filter(p=>p[2]<=15)
        if(high<170||foot.length!==2)continue
        const [[a,b],[c,d]]=foot
        if(Math.hypot(a-c,b-d)<60)continue
        doors++
        for(const [dx,dz,y] of foot){
          const x=mesh.center[0]+dx/100,z=mesh.center[1]+dz/100
          const local=grade(x,z)
          const clear=mesh.ground+high/100-local
          const rise=mesh.ground+y/100-local
          leastHead=Math.min(leastHead,clear)
          tallSill=Math.max(tallSill,rise)
          if(clear<2||rise>.06)failures.push(id+' opening '+[clear,rise].join(','))
        }
      }
      const m=measure(mesh,kind)
      edges+=m.edges
      worstGap=Math.max(worstGap,m.gap)
      const fmt=n=>Number.isFinite(n)?n.toFixed(3):'n/a'
      if(focus[area]?.includes(id)){
        assert(Number.isFinite(m.lip),id+' has no measurable low trim')
        t.diagnostic(`${id}: ${m.edges} toe edges, max gap ${fmt(m.gap)} m, low trim burial ${fmt(m.lip)} m`)
      }
      if(m.gap>tolerance)failures.push(`${id} (${category}) ${fmt(m.gap)} m toe gap`)
      if(m.edges&&m.exposed < -tolerance)failures.push(`${id} (${category}) all measured toe faces buried`)
      if(!m.edges&&m.raised!==mesh.groups.length)failures.push(`${id} (${category}) has no measurable toe`)
    }
  }
  for(const id of focus[area]??[])assert(seen.has(id),id)
  assert(doors>0,area+' has no entrance samples')
  assert.equal(seen.size,count)
  assert.equal(seen.size,Object.keys(sites).length)
  t.diagnostic(`${doors} entrance faces with min headroom ${leastHead.toFixed(3)} m, max sill ${tallSill.toFixed(3)} m`)
  t.diagnostic(`${edges} toe edges, worst gap ${worstGap.toFixed(3)} m, ${JSON.stringify(classes)}`)
  assert.equal(failures.length,0,failures.slice(0,16).join('\n'))
})
