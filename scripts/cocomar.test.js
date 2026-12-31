// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {checkCapture} from './mapillary_capture.mjs'
import {read} from './credit_inventory.mjs'

const register='evidence/studies/cocomar.json'
const {sites,photos}=read(register)
const owners=new Map(['centro','blocks/francisco'].map(k=>[k,read('models/'+k+'.json').sites]))
const cameras=read('models/block_views.json')
const sources=read('models/studies/cocomar.sources.json')
const tiles=new Map()

test('Cincuentenario studies refine existing owners once, with credited comparison views',()=>{
  assert.equal(Object.keys(sites).length,12)
  assert.equal(Object.values(sites).filter(s=>s.estimate).length,3)
  for(const p of photos){
    assert(p.verified&&p.observations.length>15)
    if(p.captureId)checkCapture(p)
    assert(p.appliesTo.length&&p.appliesTo.every(k=>sites[k]))
    assert(sources.some(r=>r.url===p.url&&r.creator===p.creator&&r.license===p.license))
  }
  for(const [id,s] of Object.entries(sites)){
    assert.equal([...owners.values()].filter(book=>book[id]).length,1,id)
    assert.equal(cameras[id].owner,s.owner)
    const row=owners.get(s.owner)[id]
    assert(!row.model&&row.study.register===register&&row.study.detail==='detailed',id)
    assert.equal(row.version,s.version)
    assert.equal(row.peak,s.visibleHeight??row.study.height)
    if(s.estimate){
      assert.equal(row.levels,null)
      assert.equal(row.study.basis,'visual estimate')
      assert.equal(row.peak,s.estimate)
    }else if(id==='w1278237421'){
      assert.equal(row.study.basis,'height')
      assert.equal(row.study.height,100)
      assert.equal(row.levels,26)
      assert.equal(row.peak,5.7)
    }else{
      assert.equal(row.study.basis,'levels')
      assert.equal(row.peak,Math.round(row.levels*320)/100)
    }
    const refs=photos.filter(p=>p.appliesTo.includes(id))
    assert(new Set(refs.map(p=>p.url)).size>=2,id)
    const src='public/'+s.owner+'/'+row.tile+'.json'
    if(!tiles.has(src))tiles.set(src,read(src))
    const b=tiles.get(src)[id]
    assert.equal(b.groups.at(-1).at(-1),b.faces.length)
    assert.deepEqual(b.groups.map(g=>g[0]).sort(),row.parts&&Object.keys(row.parts).length?
      Object.keys(row.parts).sort():[id])
    assert(b.faces.some(f=>f[0]===4)&&b.faces.some(f=>f[0]===3),id)
    if(s.profile==='worksite'){
      assert.equal(b.groups[0][2],'worksite estimate')
      assert(b.faces.length>=150)
      continue
    }
    assert(new Set(b.vertices.map(([, ,z])=>z)).size>=30,id+' lost its stacked relief')
    assert(b.faces.length>=500,id+' lost its geometry')
  }
})

test('Coco del Mar GLB includes each detailed mesh once and no photo textures',()=>{
  const data=readFileSync('models/studies/cocomar.glb')
  assert.equal(data.toString('utf8',0,4),'glTF')
  assert.equal(data.readUInt32LE(8),data.length)
  const gltf=JSON.parse(data.toString('utf8',20,20+data.readUInt32LE(12)))
  assert.deepEqual(gltf.nodes.filter(n=>n.mesh!=null).map(n=>n.extras.osm).sort(),Object.keys(sites).sort())
  assert(!gltf.images&&gltf.buffers.every(b=>!b.uri))
})
