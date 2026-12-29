// Open plans and visual attribution in models/skyline/balboa.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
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
const plan=read('models/skyline/balboa.plan.json').sites
const street=read('models/skyline/acera.plan.json')
const city=read('public/city/-1_-1.json')
const all=nativeSites()
const far=read('models/far.json')
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const suppressed=new Set(all.flatMap(m=>m.suppressedRoads))
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const block={}
const buildingIds=['yacht','skyres','balboapoint','ensenada','torremar']
for(const id of [...buildingIds,'acera']) {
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
function shapeStats(o,ring,id) {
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
      if(ring)assert.ok(inside(p.x,p.z,ring),id+' outside its plot at '+p.toArray())
    }
  })
  return count
}

test('five lots remain distinct, with one owner for every member and crossing',()=>{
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
    if(parts[s.parent])assert.deepEqual(new Set(parts[s.parent].map(v=>v[0])),new Set(item.coveredParts))
    assert.deepEqual(new Set([...item.replaces,...item.coveredParts]),new Set(Object.keys(s.footprints)))
    for(const ref of Object.keys(s.footprints)) {
      assert.ok(!seen.has(ref)&&!drawn.has(ref),ref)
      seen.add(ref)
    }
  }
  assert.equal(seen.size,17)
  assert.ok(drawn.has('w386993457'),'preserve the neighbouring garage')
  assert.deepEqual(all.find(m=>m.id==='miramar').replaces,['w1568902542'])
  assert.deepEqual(all.filter(s=>s.suppressedRoads.includes(300746751)).map(s=>s.id),['acera'])
  assert.equal(city.roads.filter(([id])=>id===300746751).length,1)
})

test('only verified records, embedded geometry and exact OSM versions are used',()=>{
  const holds=read('models/held.json')
  for(const [id,b] of Object.entries(block)) {
    const src=read('models/skyline/'+id+'.sources.json')
    assert.ok(src.every(row=>row.verified===true))
    for(const [ref,{v}] of Object.entries(plan[id]?.footprints??street.features)) {
      const path=(ref[0]==='w'?'/way/':'/node/')+ref.slice(1)+'/history/'+v
      assert.ok(src.some(s=>s.license==='ODbL-1.0' && s.url.endsWith(path)),ref)
    }
    const photos=src.filter(s=>s.url.startsWith('https://commons.wikimedia.org/'))
    assert.ok(photos.length>0)
    for(const r of photos) {
      assert.match(r.license,/^CC-BY(-SA)?-(3|4)\.0$/)
      assert.match(r.url,/&oldid=\d+$/)
      assert.match(r.sha256,/^[0-9a-f]{64}$/)
      assert.match(r.sha1,/^[0-9a-f]{40}$/)
      assert.ok(r.authority.includes(r.creator) && r.attribution.includes(r.creator))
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
  // Keep the retired, unverified binary out of circulation.
  const retired={
    "models/skyline/yacht.blend": "e2969a89488a02e7a968e588b669ef57a9f00fa6dc77b00fcd7dedc85504bd7b",
    "models/skyline/yacht.glb": "2dc8c6756c6af2fa546f9d18c772a35c40dc2279608f521a79165fc092a19e7c",
    "models/skyline/yacht.py": "48bcc5f76fba30ebb249cf220af7b1eb94bf60eede29a317d3905fb1bccf188b"
  }
  for(const [file,hash] of Object.entries(retired)){
    assert.notEqual(createHash('sha256').update(readFileSync(file)).digest('hex'),hash)
  }
})

test('local ground is level along the complete frontage and continuous at each refined edge',()=>{
  for(const [id,s] of Object.entries(plan)){
    sample(s.footprints[s.parent].p,(x,z)=>close(ground(x,z),block[id].groundM,.001),.25)
  }
  for(let x=-1300;x<=-950;x+=50)for(let z=-400;z<=50;z+=50) {
    for(let d=0;d<=50;d+=2.5) {
      close(ground(x-.001,z+d),ground(x+.001,z+d),.002)
      close(ground(x+d,z-.001),ground(x+d,z+.001),.002)
    }
  }
  for(const [ref,way] of Object.entries(street.features)) {
    if(!way.t.highway || ref[0]!=='w')continue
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
      const triangles=shapeStats(obj,outline,id)
      assert.ok(triangles>previous && triangles<[6400,15500,26500][lod],id+' '+lod+' '+triangles)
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
        const h=Number(t.height??levels*3.2)
        const ok=samples.filter(y=>y>h*.85 && y<h+3.8)
        assert.ok(ok.length>.48*samples.length,ref+' LOD '+lod+' '+ok.length+'/'+samples.length+' match '+h)
      }
    }
  }
})

const roadSet=[860209444,82306606,28878111,28878128,28878447]
const roads=[...city.roads,...read('public/city/-1_0.json').roads].filter(([id])=>roadSet.includes(id))
const [roadMesh]=tileMeshes({roads,buildings:[]},replaced,ground,suppressed)
const crossing=street.features.w300746751.p
test('the four-node footway clears both road beds and has no open seam at the landing',()=>{
  assert.deepEqual(crossing.slice(1,3),[street.features.n3048489750.p,street.features.n3048489749.p])
  assert.equal(roads.length,5)
  for(const obj of block.acera.levels) {
    for(const s of [-.93,-.47,0,.47,.93]) {
      let last
      for(let i=1;i<crossing.length;i++){
        const [a,b]=crossing[i-1],[c,d]=crossing[i],L=Math.hypot(c-a,d-b)
        sample([[a,b],[c,d]],(u,v)=>{
          const x=u-s*(d-b)/L,z=v+s*(c-a)/L
          const y=at(obj,x,z)
          const g=ground(x,z), r=at(roadMesh,x,z)
          assert.ok(y>g+.29 && y<g+.75,'lost crossing '+[x,z,y,g])
          if(Number.isFinite(r)) assert.ok(y>=r-.005 && y-r<.27,'street clash '+[x,z,y,r])
          if(last!=null)assert.ok(Math.abs(y-last)<.12,'step '+[x,z,last,y])
          last=y
        },.24)
      }
    }
  }
})

test('Calle 39 Este has a marker, an open gate and clearance down both walks',()=>{
  const {features:f}=street
  const [bx,bz]=f.n12753677143.p
  const [gx,gz]=f.n14329743944.p
  const route=f.w860209444.p
  for(const obj of block.acera.levels) {
    close(at(obj,bx,bz),ground(bx,bz)+3.46,.025)
    assert.ok(!Number.isFinite(at(obj,gx,gz))||at(obj,gx,gz)<ground(gx,gz)+.8)
    for(const offset of [6.57,7.37,8.2]){
      let distance=0,checked=0
      for(let i=1;i<route.length;i++){
        const [a,b]=route[i-1],[c,d]=route[i],L=Math.hypot(c-a,d-b)
        sample([[a,b],[c,d]],(u,v)=>{
          const station=distance+Math.hypot(u-a,v-b)
          if(station<71.7 || station>284.7 || (station>132.6 && station<144.4))return
          const x=u-offset*(d-b)/L,z=v+offset*(c-a)/L,g=ground(x,z)
          const y=at(obj,x,z,g+1.95)
          assert.ok(y>g+.39 && y<g+.73,'paving '+[station,x,z,y,g])
          checked++
        },.64)
        distance+=L
      }
      assert.ok(checked>305)
    }
  }
})

test('all three retained paths share the park landing with the Blender footway',()=>{
  const ids=[300746766,572263615,572265987]
  const kept=city.roads.filter(([id])=>ids.includes(id))
  assert.equal(kept.length,3)
  const end=crossing.at(-1)
  for(const row of kept) {
    const [id,width,,points]=row
    assert.ok(!suppressed.has(id)&&width===2)
    const original=street.features['w'+id].p
    assert.ok(original.some(p=>p[0]===end[0]&&p[1]===end[1]))
    if(Math.hypot(points[0][0]-end[0],points[0][1]-end[1])>.02) {
      assert.ok(Math.hypot(points.at(-1)[0]-end[0],points.at(-1)[1]-end[1])<.02)
    }
    const [path]=tileMeshes({roads:[row],buildings:[]},replaced,ground,suppressed)
    for(const mesh of block.acera.levels) {
      const surface=at(mesh,...end)
      const paving=at(path,...end)
      assert.ok(Math.abs(surface-paving)<.065,[id,surface,paving])
    }
  }
})
