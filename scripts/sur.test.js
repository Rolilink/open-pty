// Open plans and visual attribution in models/skyline/sur.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync,readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{
  const b=readFileSync(f)
  return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
}
const plan=read('models/skyline/sur.plan.json').sites
const street=read('models/skyline/ecuador.plan.json')
const frontage=read('models/skyline/balboasur.plan.json')
const city=read('public/city/-1_0.json')
const all=nativeSites()
const far=read('models/far.json')
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const suppressed=new Set(all.flatMap(m=>m.suppressedRoads))
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const block={}
const buildingIds=Object.keys(plan)
for(const id of [...buildingIds,'ecuador','balboasur']) {
  const m=all.find(m=>m.id===id)
  const near=await loadSite(m,bytes(m.url))
  const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),near]
  for(const o of levels) {
    o.position.set(m.x,m.groundM,m.z)
    o.updateMatrixWorld(true)
  }
  block[id]={...m,levels}
}

function sample(line,probe,step=1) {
  for(let i=1;i<line.length;i++){
    const [x,z]=line[i-1],[u,v]=line[i]
    const n=Math.ceil(Math.hypot(u-x,v-z)/step)
    for(let j=0;j<n;j++)probe(x+(u-x)*j/n,z+(v-z)*j/n)
  }
  probe(...line.at(-1))
}
const ray=(x,z,top=320)=>new T.Raycaster(new T.Vector3(x,top,z),new T.Vector3(0,-1,0))
const at=(o,x,z,y)=>ray(x,z,y).intersectObject(o,true)[0]?.point.y
function close(a,b,eps=.011) {
  assert.ok(Math.abs(a-b)<eps,[a,b].join(' vs '))
}
function inside(x,z,ring) {
  let inLot=false
  for(let i=1;i<ring.length;i++) {
    const [u,v]=ring[i-1],[w,q]=ring[i]
    if((v>z)!==(q>z) && x<u+(w-u)*(z-v)/(q-v))inLot=!inLot
  }
  return inLot
}
// The lightweight meshes round each horizontal coordinate to centimetres.
// Permit half the diagonal of a quantisation cell, only at the boundary.
function within(x,z,ring,tolerance) {
  if(inside(x,z,ring))return true
  for(let j=1;j<ring.length;j++) {
    const [a,b]=ring[j-1],[u,v]=ring[j]
    const dx=u-a,dz=v-b
    const t=Math.min(1,Math.max(0,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
    if(Math.hypot(x-a-t*dx,z-b-t*dz)<=tolerance)return true
  }
  return false
}
function shapeStats(o,ring,id,lod) {
  const p=new T.Vector3()
  let count=0
  o.traverse(child=>{
    if(!child.isMesh)return
    const g=child.geometry
    const pos=g.attributes.position
    assert.equal(pos.count,g.attributes.color.count)
    count+=(g.index?.count??pos.count)/3
    for(let k=0;k<pos.count;k++) {
      p.fromBufferAttribute(pos,k).applyMatrix4(child.matrixWorld)
      assert.ok([p.x,p.y,p.z].every(Number.isFinite))
      if(ring)assert.ok(within(p.x,p.z,ring,lod===2?.00001:.00708),id+' outside its plot at '+p.toArray())
    }
  })
  return count
}

test('the south block replaces only four parcels and their recorded parts',()=>{
  const [,blocks]=tileMeshes(city,replaced,ground,suppressed)
  const drawn=new Set(blocks.userData.records.map(r=>r.ref))
  const parts=read('models/parts.json').sites
  const seen=new Set()
  for(const id of buildingIds) {
    const item=block[id],s=plan[id]
    assert.deepEqual(item.replaces,[s.parent])
    assert.deepEqual([item.x,item.z],s.origin)
    close((item.lon+79.52)*109967,item.x,.001)
    close((8.97-item.lat)*110601,item.z,.001)
    const source=city.buildings.find(row=>row[0]===s.parent)
    assert.equal(source[1],item.heightM)
    const tags=s.footprints[s.parent].t
    assert.equal(item.heightBasis,tags.height?'OSM height tag':'Model estimate')
    close(Number(tags.height??Number(tags['building:levels'])*3.2),item.heightM,.001)
    if(parts[s.parent])assert.deepEqual(new Set(parts[s.parent].map(v=>v[0])),new Set(item.coveredParts??[]))
    assert.deepEqual(new Set([...item.replaces,...item.coveredParts??[]]),new Set(Object.keys(s.footprints)))
    for(const ref of Object.keys(s.footprints)) {
      assert.ok(!seen.has(ref)&&!drawn.has(ref),ref)
      seen.add(ref)
    }
  }
  assert.equal(seen.size,10)
  assert.ok(drawn.has('w1571457446'),'preserve adjacent two-storey building')
  assert.deepEqual(all.find(m=>m.id==='rivage').replaces,['w146809911'])
  for(const id of [380227014,384060298]) {
    assert.equal(suppressed.has(id),false)
    assert.equal(city.roads.filter(row=>row[0]===id).length,1)
  }
})

test('only verified records, embedded geometry and exact OSM versions are used',()=>{
  const holds=read('models/held.json')
  for(const [id,b] of Object.entries(block)) {
    const src=read('models/skyline/'+id+'.sources.json')
    assert.ok(src.every(row=>row.verified===true))
    for(const [ref,{v}] of Object.entries(plan[id]?.footprints??(id==='balboasur'?frontage:street).features)) {
      const path=(ref[0]==='w'?'/way/':'/node/')+ref.slice(1)+'/history/'+v
      assert.ok(src.some(s=>s.license==='ODbL-1.0' && s.url.endsWith(path)),ref)
    }
    const photos=src.filter(s=>s.url.startsWith('https://commons.wikimedia.org/'))
    assert.ok(photos.length>0)
    for(const r of photos) {
      assert.match(r.license,/^CC-BY-SA-(2|3|4)\.0$/)
      assert.match(r.url,/&oldid=\d+$/)
      assert.match(r.sha256,/^[0-9a-f]{64}$/)
      assert.match(r.sha1,/^[0-9a-f]{40}$/)
      assert.ok((r.authority||r.verification) && r.attribution.includes(r.creator))
    }
    for(const f of [b.generator,b.native,b.export]) {
      assert.ok(!Object.hasOwn(holds,f))
      const data=readFileSync(f)
      assert.ok(data.length>0 && !data.includes('/Users/') && !data.includes('/private/'))
    }
    const buf=readFileSync(b.export)
    const meta=JSON.parse(buf.toString('utf8',20,20+buf.readUInt32LE(12)))
    assert.equal(meta.meshes.length,1)
    assert.equal(meta.meshes[0].primitives.length,4)
    assert.ok(!meta.images&&!meta.textures&&!meta.buffers[0].uri)
    assert.ok(!existsSync(b.native+'1'))
    assert.ok(meta.asset.copyright.includes('OpenStreetMap'))
  }
  const pics=read('models/skyline/ecuador.sources.json').filter(row=>row.captureUrl)
  assert.deepEqual(pics.map(p=>new URL(p.captureUrl).searchParams.get('pKey')),
    ['1133897431414147','1484397109574722'])
  for(const pic of pics) {
    assert.equal(pic.creator,'edward')
    assert.equal(pic.license,'CC-BY-SA-4.0')
    assert.ok(pic.attribution.includes(pic.captureUrl))
  }
})

test('local ground is level along the complete frontage and continuous at each refined edge',()=>{
  for(const [id,s] of Object.entries(plan)){
    sample(s.footprints[s.parent].p,(x,z)=>close(ground(x,z),block[id].groundM,.001),.25)
  }
  for(let x=-1650;x<=-1350;x+=50)for(let z=150;z<=450;z+=50) {
    for(let d=0;d<=50;d+=2.5) {
      close(ground(x-.001,z+d),ground(x+.001,z+d),.002)
      close(ground(x+d,z-.001),ground(x+d,z+.001),.002)
    }
  }
  for(const [ref,way] of Object.entries(street.features)) {
    if(!['w380227014','w384060298'].includes(ref))continue
    let prev
    sample(way.p,(x,z)=>{
      const h=ground(x,z)
      if(prev)assert.ok(Math.abs(h-prev.h)<.12*Math.hypot(x-prev.x,z-prev.z)+.0001,ref+' at '+[x,z])
      prev={x,z,h}
    })
  }
})

test('each detail level fits its own parcel and retains the documented roof and podium',()=>{
  for(const [id,m] of Object.entries(block)){
    const s=plan[id]
    const outline=s&&s.footprints[s.parent].p
    let previous=0
    for(const [lod,obj] of m.levels.entries()) {
      const b=new T.Box3().setFromObject(obj,true)
      close(b.min.y,m.groundM)
      close(b.max.y,m.groundM+m.heightM)
      const triangles=shapeStats(obj,outline,id,lod)
      assert.ok(triangles>previous && triangles<(s?[5000,9200,18000]:id==='balboasur'?[4200,6500,12000]:[9500,16200,25000])[lod],id+' '+lod+' '+triangles)
      previous=triangles
      if(!s)continue
      // Sample each distinct mapped part from above, allowing for roofs,
      // loading bays and planted returns. A plain perimeter slab fails.
      const tiers=Object.entries(s.footprints).filter(([key])=>key!==s.parent)
      for(const [ref,{t,p}] of tiers){
        const levels=Number(t['building:levels'])
        const taller=tiers.filter(([,a])=>Number(a.t['building:levels'])>levels)
        const samples=[]
        for(let x=Math.min(...p.map(q=>q[0]))+.6;x<Math.max(...p.map(q=>q[0]));x+=2)
          for(let z=Math.min(...p.map(q=>q[1]))+.6;z<Math.max(...p.map(q=>q[1]));z+=2) {
            if(!inside(x,z,p)||taller.some(([,a])=>inside(x,z,a.p))) continue
            samples.push(at(obj,x,z)-m.groundM)
          }
        assert.ok(samples.length>=4,ref+' coverage')
        const h=levels===Number(s.footprints[s.parent].t['building:levels'])?s.heightM:levels*3.2
        const ok=samples.filter(y=>y>h*.85 && y<h+3.8)
        assert.ok(ok.length>.48*samples.length,ref+' LOD '+lod+' '+ok.length+'/'+samples.length+' match '+h)
      }
    }
  }
})

const lanes=city.roads.filter(row=>[380227014,384060298].includes(row[0]))
const [roadMesh]=tileMeshes({roads:lanes,buildings:[]},replaced,ground,suppressed)
const north=street.features.w380227014.p.slice(0,5).reverse()
const south=street.features.w384060298.p.slice(5,9)
const midpoint=([a,b],[c,d])=>[(a+c)/2,(b+d)/2]
const [ax,az]=midpoint(north[0],south[0])
const [bx,bz]=midpoint(north.at(-1),south.at(-1))
const length=Math.hypot(bx-ax,bz-az)
const dx=(bx-ax)/length,dz=(bz-az)/length
const section=(t,lateral)=>[ax+dx*t+dz*lateral,az+dz*t-dx*lateral]
function axis(points,t) {
  const local=points.map(([x,z])=>[(x-ax)*dx+(z-az)*dz,(x-ax)*dz-(z-az)*dx])
  for(let i=1;i<local.length;i++) {
    const [a,b]=local[i-1],[c,d]=local[i]
    if(t>=a && t<=c)return b+(d-b)*(t-a)/(c-a)
  }
  assert.fail('section missing at '+t)
}

test('two one-way carriageways remain clear, including the rendered simplifications',()=>{
  assert.equal(lanes.length,2)
  for(const [id,width,bridge,p] of lanes) {
    assert.equal(width,7)
    assert.equal(bridge,false)
    for(let t=8;t<145;t+=2) {
      const v=axis(id===380227014?[...p].reverse():p,t)
      for(const s of [-3,0,3]) {
        const [x,z]=section(t,v+s)
        const g=ground(x,z)
        const y=at(roadMesh,x,z)
        assert.ok(y>g+.34 && y<g+.54,'road surface '+[x,z,y,g])
        const car=ray(x,z,y+4.5)
        for(const obj of block.ecuador.levels) {
          const hit=car.intersectObject(obj,true)[0]
          assert.ok(!hit||hit.point.y<y-.015,'obstruction '+[id,t,s,y,hit?.point.y])
        }
      }
    }
  }
})

test('median and continuous walking line follow the ground and stop before both junctions',()=>{
  for(const obj of block.ecuador.levels) {
    let last
    for(let t=8;t<=145;t+=.5) {
      const a=axis(north,t), b=axis(south,t)
      const [x,z]=section(t,b-5.22)
      const g=ground(x,z)
      const y=at(obj,x,z,g+2.65)
      assert.ok(y>g+.34 && y<g+.71,'sidewalk '+[t,x,z,g,y])
      if(last)assert.ok(Math.abs(y-last)<.10,'paving break '+t)
      last=y
      const [u,w]=section(t,(a+b)/2)
      const h=ground(u,w)
      // Probe below the first trunk collar, just above the root well.
      const grass=at(obj,u,w,h+.652)
      assert.ok(grass>h+.36 && grass<h+.7,'island '+[t,u,w,h,grass])
    }
    for(const t of [2.5,5,length-7,length-3]) {
      const [x,z]=section(t,(axis(north,t)+axis(south,t))/2)
      assert.equal(at(obj,x,z),undefined)
    }
  }
})

const f=frontage.features
const edge=f.w1422723353.p.slice(4)
const avenueRoads=city.roads.filter(row=>[1422723353,82306606,264349667].includes(row[0]))
const [asphalt]=tileMeshes({roads:avenueRoads,buildings:[]},replaced,ground,suppressed)
function publicWalk(d,v) {
  for(let i=1;i<edge.length;i++) {
    const [a,b]=edge[i-1],[x,z]=edge[i]
    const l=Math.hypot(x-a,z-b)
    if(d<=l)return [a+((x-a)*d-(z-b)*v)/l,b+((z-b)*d+(x-a)*v)/l]
    d-=l
  }
  assert.fail('past the final corner')
}

test('three clear Balboa sidewalks, with gaps at every intersecting street',()=>{
  for(const obj of block.balboasur.levels){
    for(const d of [0,75,151,229]) {
      const [x,z]=publicWalk(d,7.68)
      assert.equal(at(obj,x,z),undefined)
    }
    for(const [from,to] of [[11,64],[86,141],[163,219]]) {
      for(const offset of [6.8,7.68,8.65]) {
        let previous
        for(let d=from;d<to;d+=.8) {
          const [x,z]=publicWalk(d,offset)
          const g=ground(x,z)
          const top=at(obj,x,z,g+2.75)
          assert.ok(top>=g+.37&&top<g+.72,'walking surface '+[x,z,g,top])
          if(previous)assert.ok(Math.abs(top-previous)<.14,'step near '+[d,offset,top,previous])
          previous=top
        }
      }
    }
  }
})

test('the new crossing touches the kerb, spans two roads and rejoins the retained park path',()=>{
  const foot=f.w264349667.p
  assert.deepEqual(foot[1],f.n2700381799.p)
  assert.deepEqual(foot[2],f.n2700381790.p)
  assert.equal(avenueRoads.length,3)
  const len=Math.hypot(foot[7][0]-foot[5][0],foot[7][1]-foot[5][1])
  const around=d=>foot[5].map((x,i)=>x+(foot[7][i]-x)*d/len)
  const landing=[publicWalk(216.30,6.5),...foot.slice(0,6),around(2.5)]
  const [continuation]=tileMeshes({roads:avenueRoads.filter(r=>r[0]===264349667),buildings:[]},
    replaced,ground,suppressed)
  assert.equal(at(continuation,...foot[1]),undefined)
  assert.ok(Number.isFinite(at(continuation,...around(2.5))))
  for(const obj of block.balboasur.levels) {
    for(const side of [-.76,0,.76]) {
      let last
      for(let j=1;j<landing.length;j++) {
        const [a,b]=landing[j-1],[u,v]=landing[j]
        const l=Math.hypot(u-a,v-b)
        sample([[a,b],[u,v]],(X,Z)=>{
          const x=X-(v-b)*side/l,z=Z+(u-a)*side/l
          const g=ground(x,z),y=at(obj,x,z,g+1.4),r=at(asphalt,x,z)
          const paved=Number.isFinite(y)?y:at(continuation,x,z)
          assert.ok(paved>g+.25&&paved<g+.76,'missing step '+[j,x,z,g,y])
          if(Number.isFinite(r))assert.ok(paved>=r-.02,'road clips through '+[j,x,z,paved,r])
          if(last)assert.ok(Math.abs(paved-last)<.1,'path seam '+[j,x,z,last,paved])
          last=paved
        },.18)
      }
    }
    // The tile starts just below the imported apron, avoiding z-fighting.
    for(const d of [1.51,1.55,1.59]) {
      const gap=at(obj,...around(d))-at(continuation,...around(d))
      assert.ok(gap>.005&&gap<.035,'landing overlap '+[d,gap])
    }
  }
})
