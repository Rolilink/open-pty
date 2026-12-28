import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {channel} from '../src/north.js'
import {tileMeshes} from '../src/geometry.js'
import {nativeSites,loadSite} from '../src/native.js'
import {buildRoad} from '../models/skyline/centenario.js'

const read=f=>JSON.parse(readFileSync(f))
const data=read('public/pacora.json')
const streams=Object.values(data.streams).map(channel)
const base=makeTerrain(read('public/relief/grid.json'),readFileSync('public/relief/heights.bin').buffer,data.waterLevels)
const ground=cutTerrain(base,[...data.ways,...streams])
const roads=buildRoad(T,data.ways.map(w=>({...w,elevation:ground})))
const decks=new Map()
for(const m of nativeSites().filter(m=>['pacora','senora'].includes(m.id))) {
  const b=readFileSync(m.export)
  const o=await loadSite(m,b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength))
  o.position.set(m.x,m.groundM,m.z)
  o.updateMatrixWorld(true)
  for(const id of m.suppressedRoads)decks.set(id,o)
}
const paths=new Map(data.walks.map(w=>[w.id,w]))
const ids=[...decks.keys(),...data.ways.map(w=>w.id),...paths.keys()]
const original=new Map()
const meta=read('public/city/manifest.json')
for(const t of meta.tiles)for(const r of read('public/city/'+t.file).roads)if(ids.includes(r[0]))original.set(r[0],r)
const [walk]=tileMeshes({roads:[...paths.keys()].map(id=>original.get(id)),buildings:[],paths},new Set(),ground)
const ray=(x,z,y=120)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,-1,0))
const strip=(a,b,s,t)=>{
  const dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz)
  return [a[0]+dx*t-dz*s/len,a[1]+dz*t+dx*s/len]
}

test('E4 six directed traces, unique ways and complete streamed approaches',()=>{
  assert.equal(data.source.sha256,meta.sha256)
  assert.equal(ids.length,original.size)
  assert.equal(ids.length,19)
  assert.deepEqual(Object.fromEntries(Object.entries(data.checks).map(([k,r])=>[k,r.lengthM])),
    {173470530:585.49,473924313:1010.72,603137820:761.56,'603137820Return':761.56,
      147076695:365.28,'147076695Return':365.28})
  for(const trace of Object.values(data.checks)) {
    assert.ok(trace.ways.every(id=>ids.includes(id)))
    assert.ok(!trace.underground.length)
  }
  const len=points=>points.slice(1).reduce((sum,p,i)=>sum+Math.hypot(p[0]-points[i][0],p[1]-points[i][1]),0)
  for(const w of data.ways) {
    const parts=[w.points.map(([x,,z])=>[x,z])]
    for(const [key,rows] of Object.entries(data.tails)) {
      assert.ok(meta.tiles.some(t=>t.file===key+'.json'))
      for(const [id,,,p] of rows)if(id===w.id) {
        assert.ok(len(p)<=500.01)
        parts.push(p)
      }
    }
    const ends=new Map()
    for(const p of parts)for(const a of [p[0],p.at(-1)])ends.set(a+'',(ends.get(a+'')||0)+1)
    const pts=original.get(w.id)[3]
    assert.deepEqual([...ends.keys()].filter(k=>ends.get(k)===1).sort(),[pts[0]+'',pts.at(-1)+''].sort())
    assert.ok(Math.abs(len(pts)-parts.reduce((n,p)=>n+len(p),0))<.03)
  }
})

test('Panamericana and both pedestrian ties carry traffic across every abutment',()=>{
  for(const [id,obj] of decks) {
    const [a,b]=original.get(id)[3]
    const len=Math.hypot(b[0]-a[0],b[1]-a[1])
    const foot=id===1454375273
    for(const [end,h] of (id===603137820?[25,25]:id===473924313?[13,12]:foot?[12.14,13.14]:[12,13]).entries()) {
      for(const side of foot?[-.35,0,.35]:[-3.5,-1.6,0,1.6,3.5])for(const d of [-.4,-.06,-.015,.015,.06,.4]) {
        const [x,z]=strip(a,b,side,end+d/len)
        const hit=ray(x,z,h+2).intersectObjects([obj,foot?walk:roads])[0]
        assert.ok(hit&&Math.abs(hit.point.y-h)<.07,[id,end,side,d,h,hit?.point.y].join(' '))
      }
    }
    for(let d=.1;d<len;d+=.5)for(const s of foot?[-.35,0,.35]:[-3.5,0,3.5]) {
      const [x,z]=strip(a,b,s,d/len)
      const y=ray(x,z).intersectObjects(foot?[obj,walk]:[obj])[0]?.point.y
      assert.ok(y>ground(x,z)+.2,[id,d,s,x,z,y,ground(x,z)].join(' '))
    }
  }
})

test('approach lanes clear conditioned ground including all changes of way',()=>{
  for(const w of data.ways)for(let i=1;i<w.points.length;i++) {
    const [x,y,z]=w.points[i-1],[u,h,v]=w.points[i]
    assert.ok(Math.abs(h-y)<=Math.hypot(u-x,v-z)*.06+.002,w.id)
    for(const side of [-.49,0,.49])for(let j=0;j<=8;j++) {
      const p=strip([x,z],[u,v],side*w.width,j/8)
      assert.ok(ground(...p)<y+(h-y)*j/8,[w.id,p,ground(...p),y,h].join(' '))
    }
  }
})

test('Río Cabobre and Río Señora flow under their respective spans',()=>{
  for(const [i,ch] of streams.entries()) {
    const id=Object.values(data.streams)[i].id
    const [river]=tileMeshes({roads:[],buildings:[],channel:ch},new Set(),ground)
    const deck=id===831070967?roads:decks.get(603137820)
    let count=0
    for(let j=1;j<ch.points.length;j++) {
      const [x,y,z]=ch.points[j-1],[u,h,v]=ch.points[j]
      assert.ok(h<y)
      for(let d=0;d<1;d+=.01) {
        const a=x+d*(u-x),b=z+d*(v-z)
        const hit=ray(a,b).intersectObject(river)[0]
        assert.ok(hit&&hit.point.y>ground(a,b),[id,a,b,ground(a,b),hit?.point.y].join(' '))
        if(ray(a,b).intersectObject(deck)[0]?.point.y>hit.point.y+2)count++
      }
    }
    assert.ok(count>=5,id)
  }
})

test('E4 relief correction is local and bounded, with two-metre grade probes',()=>{
  const slopes=data.slopes
  const adjusted=makeTerrain(read('public/relief/grid.json'),readFileSync('public/relief/heights.bin').buffer,slopes.anchors)
  const places=[[29401,-16370],[13771,-18722],[12322,-23644],[13036,-27683]]
  for(const [x,z,y] of slopes.anchors) {
    assert.ok(Math.abs(base(x,z)-y)<=8.001)
    assert.ok(places.some(([u,v])=>Math.hypot(x-u,z-v)<552))
  }
  const stats=places.map(()=>[0,0,0,0,0,0])
  const seen=new Set()
  let pieces=0
  for(const t of meta.tiles)for(const [id,,,pts] of read('public/city/'+t.file).roads) {
    if(!slopes.ways.includes(id)) continue
    seen.add(id)
    pieces++
    for(let j=1;j<pts.length;j++){
      const [x,z]=pts[j-1],[u,v]=pts[j],l=Math.hypot(x-u,z-v)
      const n=Math.ceil(l/2),d=l/n
      for(let k=0;k<n;k++){
        const a=x+(u-x)*k/n,h=z+(v-z)*k/n
        const i=places.findIndex(([i,j])=>Math.hypot(a-i,h-j)<500)
        if(i<0)continue
        const s=stats[i],inner=Math.hypot(a-places[i][0],h-places[i][1])<350
        const grade=e=>Math.abs(e(a,h)-e(a+(u-x)/n,h+(v-z)/n))/d
        if(inner){
          s[0]+=d
          s[1]=Math.max(s[1],grade(base))
          s[2]=Math.max(s[2],grade(adjusted))
          s[5]++
        }else{
          s[3]=Math.max(s[3],grade(base))
          s[4]=Math.max(s[4],grade(adjusted))
        }
      }
    }
  }
  assert.equal(pieces,80)
  assert.equal(seen.size,79)
  assert.equal(slopes.ways.length,seen.size)
  for(const [length,original,after,outer,transition] of stats) {
    assert.ok(length>800 && after<=original+.0001 && after<.302)
    assert.ok(transition<=outer+.0001)
  }
  console.log('E4 inner length, original & adjusted peak, outer peaks, samples',stats)
})

test('both full pedestrian links use the road inside the lane and meet the raised sidewalk at the shoulder',()=>{
  for(const {id,points:[p,q],road,top} of data.walks) {
    const line=original.get(road)[3]
    const [a,b]=line[0],[c,d]=line.at(-1)
    assert.deepEqual([p,q],original.get(id)[3])
    for(let i=0;i<=210;i++)for(let j=-9;j<=9;j++) {
      const [x,z]=strip(p,q,j*.109,i/210)
      const offset=((z-b)*(c-a)-(x-a)*(d-b))/Math.hypot(c-a,d-b)
      const trace=ray(x,z,top+1)
      const slab=trace.intersectObject(walk)[0]?.point.y
      const surface=trace.intersectObject(roads)[0]?.point.y
      if(offset<3.88) assert.equal(slab,undefined,[id,x,z,offset].join(' '))
      if(offset>3.90 && i>0 && i<210) {
        assert.ok(slab>=top-.125&&slab<=top+.005,[id,i,j,offset,slab].join(' '))
        if(surface!=null)assert.ok(slab>surface,[id,x,z,slab,surface].join(' '))
      }
      if(i>0 && i<210) assert.ok(slab!=null || surface!=null,[id,i,j].join(' '))
    }
  }
})
