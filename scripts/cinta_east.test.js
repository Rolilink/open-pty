import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {nativePads} from '../src/metro.js'
import {sample,surfaces} from './cinta_probes.mjs'

const bytes=path=>{
  const b=readFileSync(path)
  return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
}
const read=f=>JSON.parse(readFileSync(f))
const plan=read('models/skyline/cinta_east.plan.json')
const {regions,features,seam}=plan
const route=n=>features['w'+n].points
const west=read('models/skyline/cinta.plan.json')
const sites=nativeSites()
const terrain=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(terrain,[])
const modelIds=Object.keys(regions)
const models={near:[],mid:[],far:[]}
const far=read('models/far.json')
for(const id of [...modelIds,'cintanorte']) {
  const m=sites.find(s=>s.id===id)
  const levels={near:await loadSite(m,bytes(m.url)),mid:silhouette(read('public/'+id+'-mid.json')),
    far:silhouette(far[id])}
  for(const [level,obj] of Object.entries(levels)){
    obj.position.set(m.x,m.groundM,m.z)
    obj.updateMatrixWorld(true)
    models[level].push(obj)
  }
}
const layers=Object.entries(models).map(([level,objects])=>[level,surfaces(objects)])
const full=layers[0][1]
const lengths=p=>p.slice(1).reduce((l,[x,z],i)=>l+Math.hypot(x-p[i][0],z-p[i][1]),0)

test('eastern scenes take over mapped paths exactly once and retain provenance',()=>{
  assert.equal(plan.pin,read('public/city/manifest.json').sha256)
  assert.deepEqual(seam,west.clip)
  assert.equal(new Set(Object.values(regions).flatMap(a=>a.suppress)).size,51)
  for(const [id,r] of Object.entries(regions)){
    const site=sites.find(s=>s.id===id)
    const source=read('models/skyline/'+id+'.sources.json')
    assert.deepEqual(site.suppressedRoads,r.suppress)
    for(const n of r.suppress)assert.deepEqual(sites.filter(s=>s.suppressedRoads.includes(n)).map(s=>s.id),[id])
    for(const k of r.refs)assert.ok(source.some(p=>p.url.endsWith('/'+k.slice(1)+'/history/'+features[k].v)),k)
    assert.ok(source.filter(p=>p.url.startsWith('https://commons.wikimedia.org/')&&p.sha256&&p.verified).length>=5)
  }
  assert.deepEqual(sites.filter(s=>s.replaces.includes('w553375375')).map(s=>s.id),['cintaplaza'])
  assert.deepEqual(route(499546982),west.features.w499546982.p)
  assert.deepEqual(route(147097595),west.features.w147097595.p)
  assert.equal(Math.round(lengths(route(499546982))),2717)
  assert.equal(Math.round(lengths(route(147097595))),2814)
  assert.equal(Object.values(regions).flatMap(a=>a.seats).length,20)
})

test('eastern promenade has no gap at any distance, including the west cut and walk extension',()=>{
  for(const [level,hit] of layers)for(const [n,cut] of [[499546982,seam.cycleFrom],[147097595,seam.walkTo]]){
    const rest=route(n).filter(([,z])=>z<cut[1])
    const line=n===499546982?[...rest,cut]:[cut,...rest]
    const defects=[]
    sample(line,(x,z)=>{
      const y=ground(x,z),hits=hit(x,z)
      if(!hits.some(h=>Math.abs(h-y-.35)<.087)||hits.some(h=>h>y+.585&&h<y+2.41)){
        defects.push([+x.toFixed(2),+z.toFixed(2),hits.map(h=>+(h-y).toFixed(2))])
      }
    },.65)
    assert.equal(defects.length,0,level+' '+n+' '+JSON.stringify(defects.slice(0,5)))
  }
})

test('the 20 mapped benches and three independent basketball courts have physical relief',()=>{
  for(const [ref,deg,offset] of Object.values(regions).flatMap(a=>a.seats)) {
    const [x,z]=features[ref].points[0],angle=deg*Math.PI/180
    const u=x+offset*Math.sin(angle),v=z+offset*Math.cos(angle)
    assert.ok(full(u,v).some(h=>Math.abs(h-ground(u,v)-.83)<.023),ref)
    assert.ok(offset>=0&&offset<=.86)
  }
  for(const k of [300885905,300885906,300885907]){
    const pts=route(k).slice(0,-1)
    const [x,z]=[0,1].map(j=>pts.reduce((s,v)=>s+v[j],0)/pts.length)
    assert.ok(full(x,z).length>=2,'playing surface '+k)
  }
  for(const k of [300885914,697805210,1377884486]){
    const pts=route(k)
    sample(pts,(x,z)=>assert.ok(full(x,z).some(y=>y>ground(x,z)+.18),'span '+[k,x,z]),.84)
  }
})

test('pedestrian decks stand clear of motor lanes, including the uphill access roads',()=>{
  const roads=read('public/city/-1_-1.json').roads
  for(const [n,links] of [[300746755,[254291778,74465908,146990186,1429060366]],
    [300746727,[146689229,1319742646,1429060366]]]) {
    const deck=route(n)
    const distance=(x,z,pts)=>{
      let d=Infinity
      for(let i=1;i<pts.length;i++){
        const [u,v]=pts[i-1],a=pts[i][0]-u,b=pts[i][1]-v
        const t=Math.max(0,Math.min(1,((x-u)*a+(z-v)*b)/(a*a+b*b)))
        d=Math.min(d,Math.hypot(x-u-a*t,z-v-b*t))
      }
      return d
    }
    const seen=new Set()
    sample(deck,(x,z)=>{
      for(const [k,w,,pts] of roads.filter(r=>links.includes(r[0]))){
        if(distance(x,z,pts)>w/2)continue
        seen.add(k)
        for(const [level,hit] of layers){
          const road=ground(x,z)+.32+w*.015
          const clear=hit(x,z,-1).map(y=>y-road).filter(d=>d>.08)
          assert.ok(clear.length&&Math.min(...clear)>4.85,[level,k,n,x,z,clear].join(' '))
        }
      }
    },.47)
    assert.deepEqual(seen,new Set(links))
  }
})

test('the road treatment uses measured lane counts and the parking infill has one local owner',()=>{
  const web=readFileSync('src/west.js','utf8')
  const painted=web.split('const cintaRoads=new Map([')[1].split('])')[0]
  for(const r of Object.values(regions)){
    for(const [n,count] of Object.entries(r.lanes)){
      assert.ok(painted.includes('['+n+','+count+']'))
      assert.equal(count,Number(features['w'+n].tags.lanes))
      assert.equal(features['w'+n].tags.oneway,'yes')
    }
    for(const [x,z,dx,dz] of r.cars){
      assert.ok(Math.abs(Math.hypot(dx,dz)-1)<.0001)
      assert.ok(full(x,z).some(y=>y-ground(x,z)>1.38&&y-ground(x,z)<1.91))
    }
  }
})

test('Urracá ramp joins the modelled courts path with less than a kerb step',()=>{
  const end=read('models/skyline/urraca.plan.json').features.w300746729.p[0]
  const branch=route(572265988)
  assert.ok(regions.cintacanchas.paths.includes(572265988))
  assert.ok(Math.hypot(end[0]-branch[0][0],end[1]-branch[0][1])<.005)
  for(const [level,objects] of Object.entries(models)){
    const hit=surfaces([objects[modelIds.indexOf('cintacanchas')]])
    // bella-vista.test.js independently checks the Urracá toe at grade + 37 cm.
    sample(branch,(x,z)=>{
      const offsets=hit(x,z).map(y=>y-ground(x,z))
      assert.ok(offsets.some(d=>Math.abs(d-.37)<.065),level+' '+[x,z]+': '+offsets)
    },.35)
  }
})

test('all branch paths have a continuous walking surface, including both western plaza approaches',()=>{
  for(const [level,hit] of layers){
    const missing=[]
    for(const r of Object.values(regions))for(const n of r.paths){
      sample(route(n),(x,z)=>{
        if(!hit(x,z).some(h=>Math.abs(h-ground(x,z)-.345)<.123))missing.push([n,+x.toFixed(2),+z.toFixed(2)])
      },.81)
    }
    assert.equal(missing.length,0,level+' '+JSON.stringify(missing.slice(0,6)))
  }
})
