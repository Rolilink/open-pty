// SPDX-License-Identifier: MIT
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {sceneViews} from './street_views.mjs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {clearing,clearTile,clearTrees} from '../src/scene_clear.js'
import {streetTile} from '../src/north_streets.js'
import {interchange} from '../src/miguelito.js'
import {tileMeshes} from '../src/geometry.js'
import {grade} from './display_grade.mjs'
import {surfaces,sample,triangles} from './cinta_probes.mjs'

const read=f=>JSON.parse(readFileSync(f))
const rows=read('scripts/area_scenes.json')
const cleared=read('src/scene_clear.json')
const sites=nativeSites().filter(m=>rows[m.id]?.area.startsWith('miguelito'))
const plan=id=>read(`models/skyline/${id}.plan.json`)
const both=(probe,x,z)=>[...probe(x,z,1),...probe(x,z,-1)]
const loaded={}
async function load(m){
  if(loaded[m.id])return loaded[m.id]
  const near=await loadSite(m,Uint8Array.from(readFileSync(m.export)).buffer)
  const mid=silhouette(read(`public/${m.id}-mid.json`))
  for(const o of [near,mid]){o.position.set(m.x,m.groundM,m.z);o.updateMatrixWorld(true)}
  return loaded[m.id]={near,mid,probe:surfaces([near]),coarse:surfaces([mid])}
}
const rise=p=>Math.max(0,...(p.terraces??[]).flatMap(t=>t.profile.map(q=>q[1]+(t.climb?.[2]??0))))
// Extra headroom for the floor search applies only around an edited terrace,
// so that a footbridge deck elsewhere is never read as floor.
const nearTerrace=(p,x,z)=>(p.terraces??[]).some(t=>t.edge.some(([u,v])=>Math.hypot(x-u,z-v)<t.depth+t.back+10))

test('clearing trims a road at the outline and leaves other roads alone',()=>{
  const area=clearing({a:[[[0,0],[10,0],[10,10],[0,10]]]})
  const far=[1,7,false,[[20,0],[30,0]]]
  const data=clearTile({roads:[[2,7,false,[[-10,5],[20,5]]],[3,7,false,[[2,2],[8,8]]],[4,2,true,[[-5,5],[15,5]]],far]},area)
  assert.equal(data.roads.length,5)
  assert.equal(data.roads[2][3].length,2)
  assert.deepEqual(data.roads[3],far)
  assert.ok(Math.abs(data.roads[0][3].at(-1)[0])<.01&&Math.abs(data.roads[4][3][0][0]-10)<.01)
  assert.deepEqual(data.roads[1][3],[[2,2],[2,2]])
  assert.deepEqual(clearTrees([[5,5,1,1],[15,5,1,1]],area),[[15,5,1,1]])
})

test('every cleared floor belongs to one registered street scene',()=>{
  assert.deepEqual(Object.keys(cleared).sort(),sites.filter(m=>rows[m.id].clip).map(m=>m.id).sort())
  for(const [id,rings] of Object.entries(cleared))assert.deepEqual(rings,[rows[id].clip])
  const views=sceneViews()
  for(const m of sites){
    assert.equal(m.detail,'quick')
    assert.equal(views.get(m.id).cameras.length,3)
    assert.ok(readFileSync(`models/skyline/${m.id}.md`,'utf8').includes('#'+rows[m.id].issue))
  }
})

for(const m of sites){
  const p=plan(m.id),top=rise(p)
  if(p.clip)test(m.id+' · continuous floor along every street, above the base map',async()=>{
    const {probe,coarse}=await load(m)
    const area=clearing({[m.id]:cleared[m.id]})
    const hidden=new Set(nativeSites().flatMap(s=>s.suppressedRoads??[]))
    const [w,n,e,s]=p.window,old=[]
    for(const key of p.tiles){
      const data=read(`public/city/${key}.json`)
      if(!data.roads.some(r=>r[3].some(([x,z])=>x>w-500&&x<e+500&&z>n-500&&z<s+500)))continue
      const streets=await streetTile(key,f=>read('public/'+f))
      if(streets)data.streetDetails=interchange(streets,data.roads)
      clearTile(data,area)
      const [mesh]=tileMeshes({...data,buildings:[],land:[],green:[],water:[]},new Set(),grade,hidden)
      old.push(mesh)
    }
    const base=surfaces(old)
    for(const [ref,run] of Object.entries(p.runs)){
      let count=0,gaps=0,clash=0,far=0,last=null
      sample(run,(x,z)=>{
        if(![[3,0],[-3,0],[0,3],[0,-3]].every(([a,b])=>area.cleared(x+a,z+b))){last=null;return}
        count++
        const g=grade(x,z),up=top&&nearTerrace(p,x,z)?top:0
        const hits=both(probe,x,z).filter(y=>y>g-.2&&y<g+1.2+up)
        if(!hits.length){gaps++;last=null;return}
        const y=Math.max(...hits)
        if(last!==null)assert.ok(Math.abs(y-last)<.45,`${ref} step at ${x},${z}`)
        last=y
        if(both(base,x,z).some(h=>h>y-.01&&h<y+2))clash++
        if(both(coarse,x,z).some(h=>h>g-.3&&h<g+1.2+up))far++
      },2)
      assert.ok(gaps<=count*.03,`${ref}: ${gaps} of ${count} samples without floor`)
      assert.ok(clash<=count*.02,`${ref}: base map shows through at ${clash} of ${count} samples`)
      assert.ok(far>=count*.95,`${ref}: middle mesh misses the floor`)
    }
  })
  else test(m.id+' · each building stands on the ground inside its outline',async()=>{
    const {near,probe}=await load(m)
    const low=new Map(p.replaces.map(r=>[r,Infinity]))
    const boxes=p.replaces.map(r=>{
      const pts=p.features[r].points,xs=pts.map(q=>q[0]),zs=pts.map(q=>q[1])
      return [r,Math.min(...xs)-.5,Math.max(...xs)+.5,Math.min(...zs)-.5,Math.max(...zs)+.5]
    })
    triangles([near],(...tri)=>{
      for(const a of tri)for(const [r,w,e,n,s] of boxes)if(a.x>w&&a.x<e&&a.z>n&&a.z<s){
        const h=a.y-grade(a.x,a.z)
        if(h<low.get(r))low.set(r,h)
      }
    })
    for(const [r,w,e,n,s] of boxes){
      const tags=p.features[r].tags
      let roof=0
      for(let i=1;i<8;i++)for(let j=1;j<8;j++){
        const x=w+(e-w)*i/8,z=n+(s-n)*j/8
        if(both(probe,x,z).some(y=>y>grade(x,z)+2))roof++
      }
      assert.ok(roof>=8,r+' has no roof')
      if(tags.building!=='bridge')assert.ok(low.get(r)<.7,r+' floats '+low.get(r))
    }
  })
  if(p.rails&&!p.clip)test(m.id+' · trains pass through the station',async()=>{
    const {probe}=await load(m)
    let covered=0
    for(const t of p.rails.tracks)for(let i=1;i<t.points.length;i++){
      const [x,z,y]=t.points[i-1],[u,v,h]=t.points[i],l=Math.hypot(u-x,v-z)
      for(let k=0;k<l;k+=3)for(const o of [-1.5,0,1.5]){
        const f=k/l,px=x+(u-x)*f-o*(v-z)/l,pz=z+(v-z)*f+o*(u-x)/l,py=y+(h-y)*f
        const hits=both(probe,px,pz)
        assert.ok(!hits.some(q=>q>py+.05&&q<py+4.5),`train envelope blocked at ${px},${pz}`)
        if(hits.some(q=>q>=py+4.5))covered++
      }
    }
    assert.ok(covered>40,'station roof over the tracks')
  })
  for(const ref of p.refs.filter(r=>p.features[r].tags.railway==='subway_entrance'))test(`${m.id} · entrance ${ref} meets the sidewalk`,async()=>{
    const [x,z]=p.features[ref].points[0]
    const group=await Promise.all(sites.filter(s=>rows[s.id].area===rows[m.id].area).map(load))
    const g=grade(x,z)
    const hits=group.flatMap(s=>both(s.probe,x,z))
    assert.ok(hits.some(y=>y>g&&y<g+1.3+top),'no walking surface at the entrance')
  })
}
