// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {districtTile} from '../src/centro.js'
import {sample,surfaces} from './cinta_probes.mjs'
import {tileMeshes} from '../src/geometry.js'

const read=path=>JSON.parse(readFileSync(path))
const book=read('models/streets.json'),base=read('models/centro.json')
const blocks=read('models/street_blocks.json')
const sites=book.sites
const native=read('models/native.json'),held=read('models/held.json')
const owners=new Map(native.filter(m=>!(m.native in held)&&!(m.generator in held))
  .flatMap(m=>m.replaces.map(id=>[id,m.id])))
const query=region=>Object.entries(book.survey).filter(([,r])=>r.areas.includes(region)&&r.levels>=3)

test('survey covers both corridors, the peninsula and each artificial island',()=>{
  assert.equal(book.pin,base.pin)
  assert.equal(book.pin,read('public/city/manifest.json').sha256)
  assert.equal(book.license,'ODbL-1.0')
  assert.deepEqual(Object.keys(book.tiles).sort(),read('src/street-tiles.json'))
  for(const [area,count] of Object.entries({'Balboa':49,'Calle 50':38,'Paitilla':23,'Isla Oeste':0,'Isla Este':2})){
    assert.equal(query(area).length,count,area)
    assert.ok(Object.values(book.survey).some(r=>r.areas.includes(area)),area)
  }
  for(const [ref,{levels:n,status}] of Object.entries(book.survey)){
    assert.equal(status,!n?'unknown':n<3?'below':owners.has(ref)?'individual':
      Object.hasOwn(base.sites,ref)?'centro':Object.hasOwn(sites,ref)?'street':'pending',ref)
  }
  const chosen=Object.values(blocks).flatMap(b=>b.sites)
  assert.deepEqual(chosen.sort(),Object.keys(sites).sort())
  for(const [id,info] of Object.entries(sites)){
    assert.equal(info.model,owners.get(id)??null)
    assert.ok(!Object.hasOwn(base.sites,id))
    if(info.observed){
      assert.equal(info.levels,null)
      assert.equal(book.survey[id].status,'unknown')
      assert.deepEqual(info.observed,blocks[info.district].observed[id])
      assert.equal(info.peak,info.observed.heightM)
    }else assert.ok(info.levels>=3)
    assert.equal(info.levels,book.survey[id].levels)
    assert.equal(info.version,book.survey[id].version)
    const block=blocks[info.district]
    assert.ok(book.survey[id].areas.includes(block.region))
    assert.ok(block.sites.includes(id))
  }
})

test('the base and street layers stream on demand with one owner per building',async()=>{
  // The former empty test tile now has a Canal-bank layer. Check that
  // exact request and every remaining manifest cell without a district.
  const paths=[]
  await districtTile('-5_-2',path=>{paths.push(path);return read('public/'+path)})
  assert.deepEqual(paths,['blocks/riberas/-5_-2.json'])
  const active=new Set([...Object.keys(base.tiles),...Object.keys(book.tiles),
    ...Object.values(read('src/block-tiles.json')).flat(),'1_-2'])
  let empty=0
  for(const {x,z} of read('public/city/manifest.json').tiles){
    const key=x+'_'+z
    if(active.has(key))continue
    assert.equal(districtTile(key,()=>assert.fail('unrelated tile '+key)),null)
    empty++
  }
  assert(empty>0)
  const checked=[]
  for(const [key,{buildings,triangles,sha256}] of Object.entries(book.tiles)){
    const source='public/streets/'+key+'.json',mesh=read(source)
    assert.equal(createHash('sha256').update(readFileSync(source)).digest('hex'),sha256)
    assert.equal(Object.keys(mesh).length,buildings)
    const both=await districtTile(key,path=>read('public/'+path))
    if(base.tiles[key])
      await assert.rejects(districtTile(key,()=>mesh),/Two district meshes/)
    const tile=read('public/city/'+key+'.json')
    const anchors=tile.buildings.filter(([id])=>id in mesh)
    assert.equal(anchors.length,buildings)
    const [,batch]=tileMeshes({buildings:anchors,roads:[],centro:Object.fromEntries(
      Object.entries(both).filter(([,m])=>!m.reference))},new Set())
    assert.equal(batch.userData.records.length,buildings)
    const actual=batch.userData.records.map(r=>r.ref)
    assert.deepEqual(actual.sort(),Object.keys(mesh).sort())
    assert.ok(batch.userData.records.every(r=>r.centro))
    assert.equal(batch.geometry.attributes.position.count,triangles*3)
    for(const [id,site] of Object.entries(mesh)){
      assert.deepEqual(both[id],site)
      assert.equal(sites[id].tile,key)
      assert.equal(sites[id].model,null)
      assert.equal(site.levels,sites[id].levels)
      assert.deepEqual(site.center,book.survey[id].center)
      assert.equal(Math.max(...site.vertices.map(v=>v[2])),Math.round(100*sites[id].peak))
      assert.equal(site.groups.at(-1).at(-1),site.faces.length)
      checked.push(id)
    }
  }
  assert.deepEqual(checked.sort(),Object.keys(sites).filter(id=>!sites[id].model).sort())
})

test('Marbella keeps the real footprint offsets, 3/3/3/4 storeys and recessed street walls',()=>{
  const block=blocks.marbella
  const evidence=read(block.evidence)
  const keys=['r16653463','w385314619','w385314617','w385314616']
  assert.deepEqual(keys,block.sites.filter(id=>!block.observed[id]))
  const lines=[[-200.03,-663.69,-173.62,-661.18],[-132.54,-643.33,-107.43,-641.56],
    [36.49,-631.43,69.11,-626.59],[133.77,-610.77,181.28,-608.19]]
  for(const [i,id] of keys.entries()){
    const info=sites[id]
    assert.equal(info.levels,[3,3,3,4][i],id)
    assert.equal(info.peak,[9.6,9.6,13,12.8][i],id)
    const site=read('public/streets/'+info.tile+'.json')[id]
    assert.ok(evidence.photos.filter(photo=>photo.appliesTo.includes(id)).length>=3)
    const [x,z,u,v]=lines[i],d=Math.hypot(u-x,v-z)
    const points=site.vertices.map(([a,b,h])=>{
      const dx=site.center[0]+a/100-x,dz=site.center[1]+b/100-z
      return [((u-x)*dx+(v-z)*dz)/d,((v-z)*dx-(u-x)*dz)/d,h/100]
    })
    const hasPlane=(slot,lo,hi,minWidth)=>site.faces.some(([m,...indices])=>{
      if(m!==slot||indices.length!==4)return false
      const verts=indices.map(j=>points[j])
      const s=verts.map(p=>p[0]),h=verts.map(p=>p[2])
      return Math.min(...s)>-.025&&Math.max(...s)<d+.025&&Math.max(...s)-Math.min(...s)>minWidth
        && Math.max(...h)-Math.min(...h)>.15 && verts.every(p=>p[1]>=lo&&p[1]<=hi)
    })
    assert.ok(hasPlane(4,1.35,2.09,d*.6),id+' lacks a recessed shop')
    assert.ok(hasPlane(0,.19,.66,d*.6),id+' lacks inset glazing')
    assert.ok(hasPlane(id==='w385314617'?3:2,-.02,.02,d*.6),id+' lacks a fascia')
  }
})

test('Sky Business Center keeps the road outside its doors and the service line open',()=>{
  const data=read('public/city/0_-1.json')
  const ids=[1124504384,1294569978,1315956188,1294569980]
  const roads=data.roads.filter(([id])=>ids.includes(id))
  assert.equal(roads.length,4)
  const [asphalt]=tileMeshes({roads,buildings:[]},new Set())
  const sampleRoad=surfaces([asphalt])
  for(const [id,,,path] of roads){
    if(id===1315956188)continue // The service spur terminates at the wall.
    sample(path,(x,z)=>assert.ok(sampleRoad(x,z,0).length,id+' lost its axis at '+[x,z]),.37)
  }
  const ring=data.buildings.find(r=>r[0]==='w385314616')[3][0]
  sample(ring.slice(0,7),(x,z)=>{
    assert.equal(sampleRoad(x,z,0).length,0,'pavement at '+[x,z])
  },.08)
  const mesh=read('public/streets/0_-1.json').w385314616
  for(const slot of [5,6,7,8,9])assert.ok(mesh.faces.some(f=>f[0]===slot),'missing shop material '+slot)
})

test('the western gallery leaves an opening for the existing 26-storey tower',async()=>{
  const data=read('public/city/-1_-1.json')
  const centro=await districtTile('-1_-1',path=>read('public/'+path))
  // The tower has its own scene now. The gallery keeps the same opening.
  assert.equal(owners.get('w146827047'),'aquilinotorres')
  assert.equal(centro.w146827047,undefined)
  const rows=data.buildings.filter(r=>r[0]==='r16653463')
  const [,podium]=tileMeshes({buildings:rows,roads:[],centro},new Set())
  const hit=surfaces([podium])
  assert.ok(hit(-186,-673,0).length,'missing commercial roof')
  assert.equal(hit(-186,-695,0).length,0,'double roof under the tower')
})

test('only the western retail terrace has the tensioned shade and its tiers stay estimated',()=>{
  const id='w386406802',info=sites[id]
  const site=read('public/streets/-1_-1.json')[id]
  assert.equal(info.levels,null)
  assert.equal(book.survey[id].status,'unknown')
  assert.equal(site.groups[0][2],'visual estimate')
  assert.equal(site.groups[0][4],null)
  assert.ok(!query('Balboa').some(([k])=>k===id))
  const heights=site.faces.filter(f=>f[0]===9).flatMap(f=>f.slice(1).map(i=>site.vertices[i][2]))
  assert.ok(heights.length>550)
  assert.ok(Math.max(...heights)-Math.min(...heights)>58,'flat canopy')
  const plan=read('public/streets/0_-1.json')
  assert.ok(!plan.w385314617.faces.some(f=>f[0]===9),'canopy on wrong parcel')
  const curb=plan.w385314616.faces.filter(f=>f[0]===9)
  assert.ok(curb.length>50,'missing fitted forecourt')
})
