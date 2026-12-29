import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import {at,close} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{const b=readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const parking=read('models/skyline/parqueobalboa.plan.json')
const crossing=read('models/skyline/crucebalboa.plan.json')
const city=read('public/city/-1_0.json')
const all=nativeSites()
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const suppressed=new Set(all.flatMap(m=>m.suppressedRoads??[]))
const far=read('models/far.json')
const sites={}
for(const id of ['parqueobalboa','crucebalboa','cintasur','balboaoeste']) {
  const m=all.find(s=>s.id===id)
  const near=await loadSite(m,bytes(m.url))
  const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),near]
  for(const o of levels) {
    o.position.set(m.x,m.groundM,m.z)
    o.updateMatrixWorld(true)
  }
  sites[id]={...m,levels}
}
// The crossing, the two carriageways, adjacent trunk and service ways.
const sel=[300746748,82306606,265170931,1224666127,1422723374,1034557646,146988968]
const drive=city.roads.filter(r=>sel.includes(r[0]))
const [mesh]=tileMeshes({...city,roads:drive,green:[],water:[],land:[],buildings:[]},replaced,ground,suppressed)
const dir=([x,z],[u,v])=>Math.hypot(x-u,z-v)
const chainLength=p=>p.slice(1).reduce((d,v,i)=>d+dir(v,p[i]),0)
const xz=row=>row.slice(-2)
const f=parking.features,c=crossing.features
const arm=c.w300746748.p
const aisle=f.w1224666127.vertices.map(xz)
const parkEnd=f.w300746723.vertices.map(xz)

function along(p,t,offset=0) {
  let d=0
  for(let i=1;i<p.length;i++) {
    const [x,z]=p[i-1],[u,v]=p[i],span=dir(p[i-1],p[i])
    if(t<=d+span||i===p.length-1) {
      const s=(t-d)/span,k=offset/span
      return [x+(u-x)*s+(v-z)*k,z+(v-z)*s-(u-x)*k]
    }
    d+=span
  }
}

test('Balboa surface records identify each dated feature and keep both roads',()=>{
  for(const plan of [parking,crossing]) {
    const m=sites[plan.id]
    assert.deepEqual(m.replaces,[])
    assert.deepEqual([m.x,m.z],plan.base)
    assert.equal(m.terrainFollowing,true)
    assert.equal(m.heightBasis,'Model estimate')
    const records=read('models/skyline/'+plan.id+'.sources.json')
    assert.ok(records.every(s=>s.verified && s.license==='ODbL-1.0'))
    assert.ok(records.some(s=>s.sha256===plan.database.sha256))
    for(const [key,v] of Object.entries(plan.features)) {
      const suffix='/'+(key[0]==='w'?'way':'node')+'/'+key.slice(1)+'/history/'+v.v
      const src=records.find(s=>s.url.endsWith(suffix))
      assert.equal(src?.url,v.history??v.url,key)
      assert.equal(src.date,v.date,key)
    }
  }
  for(const id of [82306606,265170931,1224666127,1034557646]) {
    assert.equal(suppressed.has(id),false)
    assert.equal(drive.filter(r=>r[0]===id).length,1)
  }
  assert.deepEqual(sites.crucebalboa.suppressedRoads,[300746748])
  assert.deepEqual(sites.parqueobalboa.suppressedRoads,[])
})

test('terrain planning samples match the published grid before viewer pads',()=>{
  const grid=read('public/relief/grid.json')
  const base=makeTerrain(grid,bytes('public/relief/heights.bin'))
  for(const plan of [parking,crossing]) {
    assert.equal(plan.terrain.releasedGridSha256,grid.sha256)
    assert.equal(plan.terrain.license,grid.license)
    assert.equal(plan.terrain.credit,grid.credit)
    assert.equal(plan.original.terms,'https://creativecommons.org/publicdomain/zero/1.0/')
  }
  const [west,north,step]=parking.terrain.sampleWestNorthStepM
  parking.terrain.heightsM.forEach((row,j)=>row.forEach((y,i)=>{
    const x=west+i*step,z=north+j*step
    close(y,base(x,z),.00001)
    close(y,ground(x,z),.00001)
  }))
  arm.forEach((p,i)=>{
    close(crossing.terrain.pathGroundM[i],base(...p),.00001)
    close(ground(...p),base(...p),.00001)
  })
})

test('the two crossings branch at the bend, separate from the parking end',()=>{
  assert.equal(arm.length,9)
  assert.deepEqual(arm.at(-1),c.w300746723.p[1])
  assert.equal(c.w300746748.nodes.at(-1),3048489172)
  assert.equal(c.w300746723.nodes[1],3048489172)
  close(chainLength(arm),63.90)
  close(chainLength(arm.slice(2)),43.42)
  close(chainLength(arm.slice(1)),59.15)
  for(const [i,node] of [[1,3048489220],[2,3048489218]]) {
    const {t,p}=c['n'+node]
    assert.equal(c.w300746748.nodes[i],node)
    assert.deepEqual(p,arm[i])
    assert.equal(t.highway,'crossing')
    assert.equal(t['crossing:signals'],'yes')
    assert.equal(t.button_operated,'yes')
  }
  const loop=f.w146988970.vertices
  assert.deepEqual(loop[8].slice(1),f.w300746723.vertices[0].slice(1))
  assert.equal(loop[8][1],6521714814)
  assert.equal(f.w1224666127.vertices[0][1],11357329365)
  const area=loop.slice(1).reduce((sum,[,,x,z],i)=>sum+x*loop[i][3]-z*loop[i][2],0)
  close(Math.abs(area)/2,1733.15)
  close(dir(parkEnd[0],aisle[0]),13.80)
  close(chainLength(aisle),82.03)
  assert.deepEqual(aisle[1],xz(f.w1034557646.vertices[0]))
})

for(const [level,name] of ['far','mid','near'].entries()) {
  const lot=sites.parqueobalboa.levels[level],walk=sites.cintasur.levels[level]
  const cross=sites.crucebalboa.levels[level]
  test(name+' | the full service aisle stays above the parking base',()=>{
    for(let i=0;i<=160;i++) {
      const p=along(aisle,.15+(chainLength(aisle)-.30)*i/160)
      const y=at(mesh,...p),base=at(lot,...p)
      close(y-ground(...p),.38,.024)
      assert.ok(y-base>.018 && y-base<.08,'aisle clearance at '+p)
    }
  })

  test(name+' | the marked branch reaches the existing park walk without gaps',()=>{
    const length=chainLength(arm)
    let last,bars=[0,0]
    for(let j=0;j<=512;j++) {
      const s=length*j/512,p=along(arm,s),g=ground(...p)
      const h=at(cross,...p),r=at(mesh,...p),b=s>62?at(walk,...p):undefined
      const y=Math.max(h??-Infinity,r??-Infinity,b??-Infinity)
      assert.ok(y>g+.31 && y<g+.59,[s,y,g].join(' '))
      if(last!=null)assert.ok(Math.abs(y-last)<.075,'step at '+s)
      last=y
      if((s<9.25||s>14.55&&s<26.55)&&h!=null&&r!=null) {
        assert.ok(h-r>.014 && h-r<.035,'stripe offset at '+s)
        bars[s<10?0:1]++
      }
    }
    assert.ok(bars.every(n=>n>25),'paint over both carriageways')
    close(last,4.7316)
  })

  test(name+' | the path cap meets the edge of the parking surface across its width',()=>{
    for(const offset of [-.96,-.5,0,.5,.96]) {
      let prev
      for(let j=-30;j<=30;j++) {
        const p=along(parkEnd,j/50,offset)
        const h=Math.max(at(lot,...p)??-Infinity,at(walk,...p)??-Infinity)
        assert.ok(h>ground(...p)+.16 && h<ground(...p)+.43,'cap gap '+[j,offset])
        if(prev!=null)assert.ok(Math.abs(h-prev)<.035,'cap step '+[j,offset])
        prev=h
      }
    }
  })
}
