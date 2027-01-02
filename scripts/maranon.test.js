// Open plans and visual attribution in models/skyline/maranon.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync,readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'

import {ray,at,close,inside,shapeStats,plotHeights} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{
  const b=readFileSync(f)
  return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
}
const plan=read('models/skyline/maranon.plan.json').sites
const frontage=read('models/skyline/zonapaga.plan.json')
const tiles=['-1_0','-2_0'].map(key=>read('public/city/'+key+'.json'))
const roads=tiles.flatMap(t=>t.roads)
const all=nativeSites()
const far=read('models/far.json')
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const suppressed=new Set(all.flatMap(m=>m.suppressedRoads))
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const block={}
const buildingIds=Object.keys(plan)
for(const id of [...buildingIds,'zonapaga']) {
  const m=all.find(m=>m.id===id)
  const near=await loadSite(m,bytes(m.url))
  const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),near]
  for(const o of levels) {
    o.position.set(m.x,m.groundM,m.z)
    o.updateMatrixWorld(true)
  }
  block[id]={...m,levels}
}

test('Marañón has one owner per building across the two adjacent blocks',()=>{
  const output=tiles.map(t=>tileMeshes(t,replaced,ground,suppressed)[1])
  const drawn=new Set(output.flatMap(batch=>batch.userData.records.map(r=>r.ref)))
  const seen=new Set()
  for(const [id,m] of Object.entries(block)) {
    const site=plan[id],parent=site?.parent??'w553563488'
    assert.deepEqual(m.replaces,[parent])
    assert.deepEqual([m.x,m.z],site?.origin??frontage.base)
    close((m.lon+79.52)*109967,m.x,.001)
    close((8.97-m.lat)*110601,m.z,.001)
    const source=tiles.flatMap(t=>t.buildings).filter(r=>r[0]===parent)
    assert.equal(source.length,1)
    const original={bayview:[76.8,'levels'],plazapacifico:[15,'type'],zonapaga:[3,'height']}
    assert.deepEqual(source[0].slice(1,3),original[id])
    const refs=[parent,...m.coveredParts??[]]
    assert.deepEqual(new Set(refs),new Set(Object.keys(site?.footprints??{[parent]:1})))
    for(const ref of refs) {
      assert.ok(!seen.has(ref)&&!drawn.has(ref),ref)
      seen.add(ref)
    }
    assert.deepEqual(m.suppressedRoads,[])
  }
  assert.equal(seen.size,12)
  const market='w146827049'
  assert.deepEqual(all.filter(s=>s.replaces.includes(market)).map(s=>s.id),['puertofiscal'],
    'retain the neighbouring fish market as a single Blender building')
  assert.ok(!seen.has(market) && !drawn.has(market),'no second market under the arcade')
  const bay=plan.bayview
  for(const ref of [bay.parent,'w1310777929','w1310777930','w1310777931'])
    assert.equal(bay.footprints[ref].t['building:levels'],'24')
  close(bay.wingHeightM,24*3.2)
  close(block.bayview.heightM,bay.wingHeightM+bay.roofRiseEstimateM)
  assert.equal(block.bayview.heightBasis,'Model estimate')
  assert.equal(block.plazapacifico.heightBasis,'Model estimate')
  assert.equal(block.zonapaga.roofM,Number(frontage.features.w553563488.t.height))
  assert.equal(block.zonapaga.heightBasis,'Model estimate')
  assert.ok(block.zonapaga.terrainFollowing)
})

test('only verified records, embedded geometry and exact OSM versions are used',()=>{
  const holds=read('models/held.json')
  for(const [id,b] of Object.entries(block)) {
    const src=read('models/skyline/'+id+'.sources.json')
    assert.ok(src.every(row=>row.verified===true))
    for(const [ref,{v}] of Object.entries(plan[id]?.footprints??frontage.features)) {
      const path=(ref[0]==='w'?'/way/':'/node/')+ref.slice(1)+'/history/'+v
      assert.ok(src.some(s=>s.license==='ODbL-1.0' && s.url.endsWith(path)),ref)
    }
    const photos=src.filter(s=>s.url.startsWith('https://commons.wikimedia.org/'))
    assert.equal(photos.length,{bayview:1,plazapacifico:0,zonapaga:0}[id])
    for(const r of photos) {
      assert.equal(r.license,'CC-BY-SA-4.0')
      assert.equal(r.creator,'Makelelecba')
      assert.equal(r.sha256,'d84d28bf044fc1b09199140ebcb1377c10aee4fbecebede0995ed6d556989872')
      assert.match(r.url,/&oldid=\d+$/)
      assert.match(r.sha256,/^[0-9a-f]{64}$/)
      assert.match(r.sha1,/^[0-9a-f]{40}$/)
      assert.ok((r.authority||r.verification) && r.attribution.includes(r.creator))
    }
    for(const f of [b.generator,b.native,b.export]) {
      assert.ok(!Object.hasOwn(holds,f))
      const data=readFileSync(f)
      assert.ok(data.length>0)
    }
    const buf=readFileSync(b.export)
    const meta=JSON.parse(buf.toString('utf8',20,20+buf.readUInt32LE(12)))
    assert.equal(meta.meshes.length,1)
    assert.equal(meta.meshes[0].primitives.length,4)
    assert.ok(!meta.images&&!meta.textures&&!meta.buffers[0].uri)
    assert.ok(!existsSync(b.native+'1'))
    assert.ok(meta.asset.copyright.includes('OpenStreetMap'))
  }
})

test('each detail level fits its own parcel and retains the documented roof and podium',()=>{
  for(const [id,m] of Object.entries(block)){
    const s=plan[id]
    const outline=s?s.footprints[s.parent].p:frontage.features.w553563488.p
    let previous=0
    for(const [lod,obj] of m.levels.entries()) {
      const b=new T.Box3().setFromObject(obj,true)
      close(b.min.y,m.groundM)
      close(b.max.y,m.groundM+m.heightM)
      const triangles=shapeStats(obj,outline,id,lod)
      assert.ok(triangles>previous && triangles<({bayview:[2450,9600,34000],plazapacifico:[2100,6000,13500],zonapaga:[1900,4700,10100]})[id][lod],id+' '+lod+' '+triangles)
      previous=triangles
      if(!s)continue
      // Sample each distinct mapped part from above, allowing for roofs,
      // loading bays and planted returns. A plain perimeter slab fails.
      const tiers=Object.entries(s.footprints).filter(([key])=>key!==s.parent)
      for(const [ref,{t,p}] of tiers){
        const levels=Number(t['building:levels'])
        const taller=tiers.filter(([,a])=>Number(a.t['building:levels'])>levels)
        const samples=[]
        for(let x=Math.min(...p.map(q=>q[0]))+.6;x<Math.max(...p.map(q=>q[0]));x+=1.4)
          for(let z=Math.min(...p.map(q=>q[1]))+.6;z<Math.max(...p.map(q=>q[1]));z+=1.4) {
            if(!inside(x,z,p)||taller.some(([,a])=>inside(x,z,a.p))) continue
            samples.push(at(obj,x,z)-m.groundM)
          }
        assert.ok(samples.length>=4,ref+' coverage')
        const h=ref==='w1310777931'?s.heightM:levels*3.2
        const ok=samples.filter(y=>y>h*.85 && y<h+3.8)
        assert.ok(ok.length>.72*samples.length,ref+' LOD '+lod+' '+ok.length+'/'+samples.length+' match '+h)
      }
    }
  }
})

test('the two foundations absorb the slope without raising the waterfront',()=>{
  for(const [id,s] of Object.entries(plan)) {
    const m=block[id]
    const ring=s.footprints[s.parent].p
    const [low,high]=plotHeights(ring,ground)
    const lip=id==='bayview'?1.52:.70
    const [min,max]=id==='bayview'?[4.734644,6.064846]:[4.477555,5.05659]
    close(low,min,.0001)
    close(high,max,.0001)
    assert.ok(low>=m.groundM && low-m.groundM<.02)
    assert.ok(high<m.groundM+m.foundationDepthM && m.foundationDepthM<lip)
    // Cast inward every metre on both windings, just above terrain.
    const sign=Math.sign(ring.slice(1).reduce((r,[x,z],i)=>r+ring[i][0]*z-x*ring[i][1],0))
    for(let i=1;i<ring.length;i++) {
      const [x,z]=ring[i-1],[u,v]=ring[i]
      const l=Math.hypot(u-x,v-z)
      const normal=new T.Vector3((z-v)/l,0,(u-x)/l).multiplyScalar(sign)
      for(let j=0;j<Math.ceil(l);j++) {
        const t=(j+.5)/Math.ceil(l),a=x+(u-x)*t,b=z+(v-z)*t
        const origin=new T.Vector3(a,ground(a,b)+.045,b).addScaledVector(normal,-.4)
        const probe=new T.Raycaster(origin,normal,0,.412)
        for(const [lod,o] of m.levels.entries()) {
          const hit=probe.intersectObject(o,true)[0]
          assert.ok(hit && hit.distance>.392,'foundation '+[id,lod,a,b])
        }
      }
    }
  }
})

test('the three entrances meet local grade with individually modelled steps',()=>{
  // Sample tread centres and both sides of the approach. At centimetre
  // precision the light meshes must still retain every rise.
  const entrances=[
    [block.bayview,[-2037.3311,1031.4262],[
      [-2037.13865,1031.69427,5.61],[-2036.75376,1032.23042,5.77],
      [-2036.36886,1032.76657,5.93],[-2035.98397,1033.30272,6.09],
      [-2035.59907,1033.83887,6.25]]],
    [block.plazapacifico,[-1984.89335,992.01355],[
      [-1984.8067,992.1360,5.055],[-1984.6335,992.3810,5.190],
      [-1984.4603,992.6259,5.325],[-1984.0446,993.2138,5.46]]],
    [block.plazapacifico,[-1944.90769,1036.48597],[
      [-1944.9907,1036.3732,4.620],[-1945.1566,1036.1477,4.788],
      [-1945.3226,1035.9222,4.956],[-1945.4885,1035.6967,5.124],
      [-1945.6545,1035.4711,5.292],[-1945.9272,1035.1007,5.46]]]
  ]
  for(const [m,[x,z],samples] of entrances) {
    const [a,b]=samples.at(-1)
    const length=Math.hypot(a-x,b-z)
    for(const side of [-.75,0,.75])for(const o of m.levels){
      const dx=side*(b-z)/length,dz=side*(x-a)/length
      let last=ground(x+dx,z+dz)
      for(const [u,v,expected] of samples){
        const height=at(o,u+dx,v+dz,expected+.75)
        close(height,expected)
        assert.ok(height>last+.02 && height<last+.18,m.id+' step '+[last,height])
        last=height
      }
      // Sight from the entrance line through the recess to the door
      // leaves, clear of the treads and below the soffit.
      const depth=m.id==='bayview'?4.52:2.04
      const direction=new T.Vector3(a-x,0,b-z).normalize()
      const eye=new T.Vector3(x+dx,last+1.28,z+dz)
      const probe=new T.Raycaster(eye,direction,0,depth+.02)
      const hit=probe.intersectObject(o,true)[0]
      assert.ok(hit && hit.distance>depth-.16,m.id+' door '+[x,z,side,hit?.distance])
    }
  }
})

const shelter=block.zonapaga
const [A,,,D]=frontage.features.w553563488.p
const [u,v]=D.map((d,i)=>(d-A[i])/Math.hypot(D[0]-A[0],D[1]-A[1]))
const point=(s,t)=>[shelter.x+u*s+v*t,shelter.z+v*s-u*t]

test('the 3 m roof follows grade above the waiting area and leaves headroom',()=>{
  const [min,max]=plotHeights(frontage.features.w553563488.p,ground)
  close(min,6.380483,.0001)
  close(max,6.916278,.0001)
  for(const o of shelter.levels) {
    for(let s=-16;s<=16;s+=.6) {
      const [x,z]=point(s,.8),g=ground(x,z)
      const top=at(o,x,z)
      close(top,g+3,.1)
      if(s>12)continue
      const deck=at(o,x,z,g+1.6)
      assert.ok(deck>g+.065 && deck<g+.23)
      const upward=new T.Raycaster(new T.Vector3(x,deck+.1,z),new T.Vector3(0,1,0))
      const head=upward.intersectObject(o,true)[0]?.point.y
      assert.ok(head>deck+2.43 && head<top,'roof underside '+[x,z,deck,head])
    }
    const [x,z]=point(17.66,.8)
    close(at(o,x,z,ground(x,z)+1)-ground(x,z),.02,.013)
  }
})

test('the shelter envelope clears Calle 23, the elevated road and service lanes',()=>{
  const related=roads.filter(r=>frontage.features['w'+r[0]]?.t.highway)
  assert.equal(related.length,Object.values(frontage.features).filter(f=>f.t.highway).length)
  for(const id of [633413359,556864950,553563480]){
    // The street scene under the viaduct draws the elevated road itself.
    const owners=all.filter(m=>m.suppressedRoads.includes(id)).map(m=>m.id)
    assert.deepEqual(owners,id===556864950?['viaductocinco']:[])
    assert.ok(related.some(r=>r[0]===id))
  }
  // Keep every mapped strip, including one that a scene replaces.
  const mapped=new Set([...suppressed].filter(id=>!related.some(r=>r[0]===id)))
  const [asphalt]=tileMeshes({roads:related,buildings:[]},replaced,ground,mapped)
  for(const o of shelter.levels) {
    const p=new T.Vector3()
    const unique=new Set()
    o.traverse(m=>{
      if(!m.isMesh)return
      const pos=m.geometry.attributes.position
      for(let i=0;i<pos.count;i++){
        p.fromBufferAttribute(pos,i).applyMatrix4(m.matrixWorld)
        const key=p.x+','+p.z
        if(unique.has(key))continue
        unique.add(key)
        assert.equal(at(asphalt,p.x,p.z),undefined,'road contact at '+key)
      }
    })
    assert.ok(unique.size>40)
  }
})
