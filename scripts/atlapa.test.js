// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {nativePads} from '../src/metro.js'
import {sample,surfaces} from './cinta_probes.mjs'

const bytes=p=>Uint8Array.from(readFileSync(p)).buffer
const read=f=>JSON.parse(readFileSync(f))
const {features,regions:{atlapa:plan},pin}=read('models/skyline/atlapa.plan.json')
const route=n=>features['w'+n].points
const sites=nativeSites(),m=sites.find(s=>s.id==='atlapa')
const terrain=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const crossings=read('public/crossings.json').ways
const ground=cutTerrain(terrain,crossings)
const lods={
  near:await loadSite(m,bytes(m.url)),
  mid:silhouette(read('public/atlapa-mid.json')),
  far:silhouette(read('models/far.json').atlapa)
}
const layers=Object.entries(lods).map(([level,obj])=>{
  obj.position.set(m.x,m.groundM,m.z)
  obj.updateMatrixWorld(true)
  return [level,surfaces([obj])]
})
const distance=([x,z],[a,b])=>Math.hypot(x-a,z-b)

// At each station probe the wheel paths and both sides of a single lane.
function along(line,offset,step,probe){
  let chain=0
  for(let i=1;i<line.length;i++){
    const [x,z,h]=line[i-1],[u,v,k]=line[i],l=Math.hypot(u-x,v-z)
    const n=Math.ceil(l/step)
    for(let j=0;j<n;j++){
      const t=j/n
      probe(x+(u-x)*t-offset*(v-z)/l,z+(v-z)*t+offset*(u-x)/l,
        chain+l*t,h+(k-h)*t)
    }
    chain+=l
  }
}
const lower=[
  ...[890560340,890560341].map(n=>[n,crossings.find(w=>w.id===n).points.map(([x,y,z])=>[x,z,y]),3.5]),
  [254084166,route(254084166),3.6],[1314910182,route(1314910182),2.6]
]

test('Atlapa has 14 unique replacements and retains the Corredor Sur through lanes',()=>{
  assert.equal(plan.suppress.length,14)
  assert.equal(plan.leads.length,8)
  assert.equal(plan.spans.length,4)
  assert.deepEqual(plan.suppress,m.suppressedRoads)
  assert.deepEqual(plan.retained,['w890560340','w890560341'])
  const src=read('models/skyline/atlapa.sources.json')
  assert.equal(src[0].sha256,pin)
  assert.equal(pin,read('public/city/manifest.json').sha256)
  const photos=src.filter(p=>p.captureId&&p.verified&&p.license==='CC-BY-SA-4.0')
  assert.equal(new Set(photos.map(p=>p.sha256)).size,30)
  for(const [key,f]of Object.entries(features))
    assert.ok(src.some(s=>s.url.endsWith('/'+key.slice(1)+'/history/'+f.v)),key)
  for(const id of plan.suppress){
    const owners=sites.filter(s=>s.suppressedRoads.includes(id))
    assert.deepEqual(owners.map(s=>s.id),[m.id])
    assert.ok(!crossings.some(s=>s.id===id))
  }
  for(const k of plan.retained)assert.ok(crossings.some(s=>'w'+s.id===k))
})

test('Every span and approach has three continuous travel lines in each distance mesh',()=>{
  for(const [name,fn]of layers){
    let count=0
    for(const key of [...plan.spans,...plan.leads]){
      for(const o of [-1,0,1]){
        let prev
        along(features[key].points,o,.33,(x,z,d)=>{
          // Avoid centimetre quantization at the open end. There is a
          // separate probe across each named join below.
          if(d<=.39)return
          const g=ground(x,z)
          const hits=fn(x,z).filter(y=>y>g+.075).sort((u,v)=>v-u)
          // Below the paired span the loop stays on the ground. Filter
          // overhead luminaires by continuity with the preceding section.
          const level=hits.find(h=>(key!=='w29407642'||d<=320||d>=450||h-g<2)
            &&(prev===undefined||Math.abs(prev-h)<4.85))
          const at=name+' '+key+' '+o+' '+d
          assert.ok(Number.isFinite(level)&&level-g<13,at)
          if(prev!==undefined)assert.ok(Math.abs(prev-level)<.135,at)
          prev=level
          count++
        })
      }
    }
    assert.ok(count>=22500)
  }
})

test('All five through lines under both bridges retain at least 4.75 m of model headroom',()=>{
  for(const [level,fn]of layers){
    for(const [k,points,w]of lower){
      let samples=0
      for(const offset of [-w,-w*.5,0,w*.5,w]){
        along(points,offset,.32,(x,z,d,h)=>{
          // Restrict the avenue to the two underpasses. The northern
          // approach at the end of the way is a same-level fork.
          if(k===254084166&&(d>350||d<126))return
          if(k===1314910182&&(d<76||d>306))return
          const motorway=Number.isFinite(h)
          const y=motorway?h:ground(x,z)+(w>3?.49:.41)
          const hits=fn(x,z,0).map(v=>v-y).filter(v=>motorway||v>.279)
          if(!hits.length)return
          const min=Math.min(...hits)
          assert.ok(min>=4.75,level+' '+k+' at '+d+' obstruction '+min)
          samples++
        })
      }
      assert.ok(samples>230,level+' missing crossing over '+k)
    }
  }
})

test('Ends meet across the eight mapped road joins including the tidal opening',()=>{
  const joins=[[29407642,172112251],[172112251,1257548194],
    [254084157,77176058],[77176058,172112252],[172112252,890560337],
    [890560337,29407633],[1124512405,1124512414],[1124512414,29407831]]
  for(const [level,fn]of layers)for(const [a,b]of joins){
    const before=route(a),after=route(b),p=after[0]
    assert.deepEqual(before.at(-1),p)
    const height=q=>{
      const t=.35/distance(q,p)
      const x=p[0]+(q[0]-p[0])*t,z=p[1]+(q[1]-p[1])*t
      return Math.max(...fn(x,z).filter(h=>h-ground(x,z)<12))
    }
    assert.ok(Math.abs(height(before.at(-2))-height(after[1]))<.12,level+' '+a+' → '+b)
  }
})
