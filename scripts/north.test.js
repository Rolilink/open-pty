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
const data=read('public/north.json')
const {ways,ends,stream,waterLevels}=data
const lasLajas=channel(stream)
const raw=makeTerrain(read('public/relief/grid.json'),readFileSync('public/relief/heights.bin').buffer,waterLevels)
const ground=cutTerrain(raw,[...ways,lasLajas])
const models=new Map()
for(const m of nativeSites().filter(m=>m.bridge && data.ends.some(([id])=>m.suppressedRoads.includes(id)))) {
  const b=readFileSync(m.export)
  const o=await loadSite(m,b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength))
  o.position.set(m.x,m.groundM,m.z)
  o.updateMatrixWorld(true)
  for(const id of m.suppressedRoads)models.set(id,o)
}
const roads=buildRoad(T,ways.map(w=>({...w,elevation:ground})))
const ray=(x,z,y=150)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,-1,0))
const axis=([x,,z],[u,,v])=>Math.hypot(u-x,v-z)
const original=new Map()
const manifest=read('public/city/manifest.json')
const all=new Set([...ways.map(w=>w.id),...models.keys()])
for(const t of manifest.tiles)for(const [id,,,pts] of read('public/city/'+t.file).roads)
  if(all.has(id))original.set(id,pts)

test('four directed movements, full ways, single deck ownership and streamed continuations',()=>{
  assert.equal(data.source.sha256,manifest.sha256)
  assert.equal(all.size,9)
  assert.equal(original.size,9)
  assert.equal(Object.keys(data.checks).length,4)
  for(const trace of Object.values(data.checks)) {
    assert.ok(trace.ways.every(id=>all.has(id)))
    assert.ok(models.has(trace.ways[1])&&!trace.underground.length)
  }
  for(const {id,points,deckAtStart} of ways) {
    const pts=points.map(([x,,z])=>[x,z])
    const length=p=>p.slice(1).reduce((n,[x,z],i)=>n+Math.hypot(x-p[i][0],z-p[i][1]),0)
    let total=length(pts)
    const joins=new Map()
    for(const [key,rows] of Object.entries(data.tails)) {
      assert.ok(manifest.tiles.some(t=>t.file===key+'.json'))
      for(const [ref,,,coords] of rows)if(ref===id) {
        assert.ok(length(coords)<=500.01)
        total+=length(coords)
        for(const p of [coords[0],coords.at(-1)])joins.set(p+'',(joins.get(p+'')??0)+1)
      }
    }
    assert.ok(Math.abs(total-length(original.get(id)))<.02,id)
    assert.equal(joins.get(pts.at(deckAtStart?-1:0)+''),1)
    assert.equal([...joins.values()].filter(v=>v===1).length,2)
  }
})

test('six deck grades meet all approach lanes and clear the relief',()=>{
  assert.equal(ends.length,6)
  for(const [id,x,y,z] of ends) {
    const w=ways.find(w=>w.points.some(([u,h,v])=>x===u&&z===v&&h===y))
    assert.ok(w)
    const [u,,v]=w.points.at(w.deckAtStart?1:-2)
    const len=Math.hypot(x-u,z-v),dx=(u-x)/len,dz=(v-z)/len
    for(const s of [-4,-2,0,2,4])for(const d of [-.25,-.06,-.02,.02,.06,.25]) {
      const a=x+dx*d-dz*s,b=z+dz*d+dx*s
      const hit=ray(a,b,y+.15).intersectObjects([roads,models.get(id)])[0]
      assert.ok(hit&&Math.abs(hit.point.y-y)<.06,[id,x,z,s,d,hit?.point.y].join(' '))
    }
  }
  for(const {id,points,width} of ways)for(let i=1;i<points.length;i++) {
    const [x,y,z]=points[i-1],[u,h,v]=points[i],L=axis(points[i-1],points[i])
    assert.ok(Math.abs(y-h)<=.06*L+.002)
    for(let j=0;j<=8;j++)for(const side of [-.5,0,.5]) {
      const s=width*side/L
      const a=x+(u-x)*j/8-s*(v-z),b=z+(v-z)*j/8+s*(u-x)
      assert.ok(ground(a,b)<y+(h-y)*j/8,id+' '+a+' '+b)
    }
  }
})

test('the actual exports carry both traffic lanes across the Chagres above the riverbed',()=>{
  for(const [id,model] of models) {
    const p=original.get(id)
    for(let i=1;i<p.length;i++) {
      const [x,z]=p[i-1],[u,v]=p[i],dx=u-x,dz=v-z,n=Math.hypot(dx,dz)
      for(let d=.5;d<n;d+=1)for(const s of [-3.6,0,3.6]) {
        const a=x+(dx*d-dz*s)/n,b=z+(dz*d+dx*s)/n
        const hit=ray(a,b).intersectObject(model)[0]
        assert.ok(hit&&hit.point.y>ground(a,b)+.5,[id,a,b,ground(a,b),hit?.point.y].join(' '))
      }
    }
  }
})

test('Las Lajas follows the mapped stream below the Cinta Norteña crossing',()=>{
  const bridge=read('public/city/-1_-7.json').roads.find(r=>r[0]===858710466)
  const [river]=tileMeshes({roads:[],buildings:[],channel:lasLajas},new Set(),ground)
  const [deck]=tileMeshes({roads:[bridge],buildings:[]},new Set(),ground)
  let count=0
  for(let i=1;i<lasLajas.points.length;i++) {
    const [x,y,z]=lasLajas.points[i-1],[u,h,v]=lasLajas.points[i]
    for(let d=0;d<1;d+=.025) {
      const a=x+(u-x)*d,b=z+(v-z)*d
      const hit=ray(a,b).intersectObject(river)[0]
      assert.ok(hit&&hit.point.y>ground(a,b),[a,b,ground(a,b),hit?.point.y].join(' '))
      if(ray(a,b).intersectObject(deck)[0]?.point.y>hit.point.y+2)count++
    }
  }
  assert.ok(count>=4)
})
