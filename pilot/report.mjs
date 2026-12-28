// Keep individual traces and captures local. Report bytes of gzipped HTTP
// response bodies, excluding headers, in visit order (including warm visits).
import {readFileSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import {pack} from './pack.mjs'
import {focus} from './spatial.js'
const out='.cache/pilot13/'
const pct=(a,b)=>Math.round((1-b/a)*1000)/10
const quantile=(a,p)=>a.toSorted((x,y)=>x-y)[Math.ceil(a.length*p)-1]
function summarize(a){
  const total=k=>a.reduce((s,r)=>s+r[k],0),max=k=>Math.max(...a.map(r=>r[k]))
  const q=(k,p)=>+quantile(a.map(r=>r[k]),p).toFixed(1)
  return {bytes:total('bytes'),requests:total('requests'),allBodies:total('totalBytes'),
    allRequests:total('totalRequests'),firstMedian:q('firstMs',.5),readyMedian:q('ms',.5),
    ready95:q('ms',.95),frame95:q('p95',.95),over16:total('over16'),frames:total('frames'),
    missed:total('missed'),intervals:total('intervals'),maxHeap:max('heap'),
    maxGeometry:max('geometryBytes'),maxTriangles:max('triangles'),picks:a.filter(r=>r.pick).length}
}
const {assets,index,heavy,leaves}=pack()
const gzip=value=>gzipSync(JSON.stringify(value)).length
const sizes=new Map(Array.from(assets,([key,value])=>[key,gzip(value)]))
console.log('Split parents',heavy,'leaves',leaves.size,'correction files',assets.size-769,'index gzip',sizes.get('index'))
const costs=new Map()
for(const [key,parent] of assets)if(parent.shapes){
  const original=gzipSync(readFileSync('public/city/'+key+'.json')).length
  // Same wrapping and integer deltas, all coordinates resident at 1 cm.
  const shapes=parent.shapes.map(([ref,h,basis,page,rings],i)=>{
    if(!page)return [ref,h,basis,page,rings]
    const delta=assets.get(page)[i]
    return [ref,h,basis,'',[rings[0].map((n,j)=>20*n+delta[j]-(delta[j-2]??0))]]
  })
  costs.set(key,[original,gzip({...parent,shapes}),sizes.get(key)])
}
for(const device of ['desktop','mobile']){
  const read=name=>readFileSync(out+name+'-'+device+'.jsonl','utf8').trim().split('\n').map(JSON.parse)
  const a=read('base'),b=read('adaptive')
  assert.equal(a.length,84)
  assert.deepEqual(a.map(r=>r.id),b.map(r=>r.id))
  let cold=[0,0,0],pages=0
  for(const [i,r] of a.entries()){
    const s=b[i]
    assert.ok(Math.hypot(...s.target.map((n,j)=>n-r.target[j]))<.1,r.id)
    assert.ok(s.peakUploads<=1&&s.requestsPeak<=2&&s.cacheBytes<=4194304&&!s.coarse)
    for(const [owner,group] of focus(index,...r.target)){
      assert.ok(s.files.includes(owner+'.json'),r.id+' missing '+owner)
      if(i<1||i>72)continue
      costs.get(owner).forEach((n,j)=>cold[j]+=n)
      for(const page of group.pages.keys()){cold[2]+=sizes.get(page);pages++}
    }
    if(r.id==='E2-pedregal'||r.id==='C3-line'){
      const expected=r.id==='C3-line'?['w581776360',21.6,'station']:['w684868244',15,'height']
      for(const sample of [r,s]){
        const matches=sample.stations.filter(([,id])=>id===expected[0])
        assert.equal(matches.length,1)
        assert.deepEqual(matches[0].slice(1),expected)
      }
    }
    if(r.id==='long')assert.ok(!r.files.includes('20_-18.json')&&s.files.includes('20_-18.json'))
    if(i<1||i>72)console.log(device,i,r.id,...[r,s].map(t=>[t.bytes,t.requests,Math.round(t.firstMs),Math.round(t.ms),t.triangles].join('/')))
  }
  for(const [label,start,end] of [['districts',1,73],['all',0,84]]){
    const x=summarize(a.slice(start,end)),y=summarize(b.slice(start,end))
    console.log(device,label,'base',JSON.stringify(x))
    console.log(device,label,'pilot',JSON.stringify(y))
    console.log('gzip savings %',pct(x.bytes,y.bytes),'including all resources %',pct(x.allBodies,y.allBodies))
  }
  console.log(device,'500m cold model, original / packed exact / coarse + residual',cold,'extra requests',pages)
  console.log('max cache bytes',Math.max(...b.map(t=>t.cacheBytes)),'hits',b.at(-1).hits)
}
