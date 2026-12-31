// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {sceneViews,engineViews} from './street_views.mjs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {nativePads} from '../src/metro.js'
import {surfaces} from './cinta_probes.mjs'

const bytes=p=>Uint8Array.from(readFileSync(p)).buffer
const read=f=>JSON.parse(readFileSync(f))
const {features,regions:{paseomar:plan},pin}=read('models/skyline/paseomar.plan.json')
const sites=nativeSites(),m=sites.find(s=>s.id==='paseomar')
const terrain=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const crossings=read('public/crossings.json').ways
const ground=cutTerrain(terrain,crossings)
const lods={
  near:await loadSite(m,bytes(m.url)),
  mid:silhouette(read('public/paseomar-mid.json')),
  far:silhouette(read('models/far.json').paseomar)
}
const layers=Object.entries(lods).map(([level,obj])=>{
  obj.position.set(m.x,m.groundM,m.z)
  obj.updateMatrixWorld(true)
  return [level,surfaces([obj])]
})

// At each station probe the wheel paths and both sides of a single lane.
function along(line,offset,step,probe){
  let chain=0
  for(let i=1;i<line.length;i++){
    const [x,z]=line[i-1],[u,v]=line[i],l=Math.hypot(u-x,v-z)
    const n=Math.ceil(l/step)
    for(let j=0;j<n;j++){
      const t=j/n
      probe(x+(u-x)*t-offset*(v-z)/l,z+(v-z)*t+offset*(u-x)/l,
        chain+l*t)
    }
    chain+=l
  }
}
const points=k=>features[k].points

test('Paseo del Mar · updated references and single ownership of all 18 paths',()=>{
  assert.equal(plan.suppress.length,18)
  assert.equal(plan.walks.length,3)
  assert.equal(plan.spans.length,2)
  assert.deepEqual(plan.suppress,m.suppressedRoads)
  const src=read('models/skyline/paseomar.sources.json')
  assert.equal(src[0].sha256,pin)
  assert.equal(pin,read('public/city/manifest.json').sha256)
  const photos=src.filter(p=>p.captureId&&p.verified&&p.license==='CC-BY-SA-4.0')
  assert.equal(new Set(photos.map(p=>p.sha256)).size,25)
  for(const [key,f]of Object.entries(features))
    assert.ok(src.some(s=>s.url.endsWith('/'+key.slice(1)+'/history/'+f.v)),key)
  for(const id of plan.suppress)
    assert.deepEqual(sites.filter(s=>s.suppressedRoads.includes(id)).map(s=>s.id),['paseomar'])
  for(const key of plan.trees)assert.equal(features[key].tags.natural,'tree')
})

for(const [level,probe]of layers)test('Paseo del Mar · continuous road and pedestrian surfaces at '+level,()=>{
  let count=0
  for(const key of [...plan.spans,...plan.leads,...plan.walks,...plan.links]){
    const road=plan.spans.includes(key)||plan.leads.includes(key)
    const width=road?1.65:.38
    const line=points(key)
    const length=line.slice(1).reduce((sum,[x,z],i)=>sum+Math.hypot(x-line[i][0],z-line[i][1]),0)
    for(const offset of [-width,0,width]){
      let previous
      along(line,offset,.42,(x,z,d)=>{
        if(d<.2||d>length-.19)return
        const g=ground(x,z)
        const candidates=probe(x,z).filter(h=>h>g+.021&&h<=Math.max(g+1.51,6.21))
        const y=Math.max(...candidates)
        const msg=[key,offset,d.toFixed(2),x.toFixed(2),z.toFixed(2),g.toFixed(2),
          previous?.toFixed(2),y.toFixed(2)].join(' ')
        assert(Number.isFinite(y),msg)
        if(previous!=null)assert(Math.abs(y-previous)<.235,msg)
        if(plan.spans.includes(key)||plan.walks.includes(key))assert(y>3.81,msg)
        previous=y
        count++
      })
    }
  }
  console.log('Paseo checks',level,count)
  assert.ok(count>19000)
})

test('Paseo del Mar · each landing has usable surface on both sides of the joint',()=>{
  const [a,b]=plan.spans,[c,d,e,f]=plan.leads,[g,h,i]=plan.walks
  const [j,k,l,n,,,o,,p]=plan.links
  const reverse=k=>points(k).slice().reverse()
  const joins=[[points(f),points(a)],[points(a),points(c)],[points(d),points(b)],
    [points(b),points(e)],[points(j),points(g)],[points(g),points(n)],
    [reverse(k),reverse(h)],[reverse(h),points(i)],[points(l),points(i)],
    [points(i),reverse(o)],[points(p),points(o)]]
  for(const [a,b] of joins){
    assert.deepEqual(a.at(-1),b[0])
    const [x,z]=b[0]
    for(const [level,probe] of layers){
      function sample([u,v]){
        const f=.245/Math.hypot(x-u,z-v)
        return Math.max(...probe(x+(u-x)*f,z+(v-z)*f).filter(h=>h<6.25))
      }
      const before=sample(a.at(-2)),after=sample(b[1])
      assert(Math.abs(before-after)<.139&&before>1,[level,x,z,before,after].join(' '))
    }
  }
})

test('Paseo del Mar · both the contribution map and Godot include all three primary views',()=>{
  const stop=sceneViews().get('paseomar')
  assert.deepEqual(stop.cameras,['E1-paseomar','street-centro-paseomar','street-centro-paseomar-detail'])
  assert.equal(stop.tile,'2_-3')
  const rows=engineViews().filter(v=>v.cameras[0]===stop.cameras[0])
  assert.deepEqual(rows,[stop])
})
