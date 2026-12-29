import {test} from 'node:test'
import {readFileSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import * as T from 'three'
import {scenes,worldBounds} from './scenes.mjs'
import {tileGLB} from './tile_glb.mjs'
import {skyline,screenDemand} from '../src/skyline.js'
import {binary} from '../src/binary.js'
import {loadSite,controller} from '../src/native.js'
import {roadDecks} from '../src/decks.js'
import {buildRoad} from '../src/roadway.js'

const read=f=>JSON.parse(readFileSync(f))
const sha=b=>createHash('sha256').update(b).digest('hex')
const array=b=>b.buffer.slice(b.byteOffset,b.byteOffset+b.length)
const {catalog,files}=scenes()
const held=read('models/held.json'),historical=read('models/native.json')
const source=read('models/far.json')

test('only reviewed scenes, sources and their own three detail levels are in the engine pack',()=>{
  const credits=JSON.parse(files.get(catalog.credits))
  const names=new Set(['catalog.json','credits.json'])
  assert.deepEqual(JSON.parse(files.get('catalog.json')),catalog)
  assert.equal(catalog.terrainBytes,readFileSync('public/relief/heights.bin').byteLength)
  const checked=[]
  for(const entry of historical) {
    const found=catalog.sites.find(s=>s.id===entry.id)
    if([entry.native,entry.generator,entry.export].some(path=>Object.hasOwn(held,path))) {
      assert.equal(found,undefined)
      assert(!Object.hasOwn(credits.references,entry.id))
      continue
    }
    assert(found,entry.id)
    assert.equal(found.tile,[Math.floor(found.x/catalog.tileSize),Math.floor(found.z/catalog.tileSize)].join('_'))
    assert.deepEqual(credits.references[entry.id],read(entry.native.replace(/\.blend$/,'.sources.json')))
    assert(credits.references[entry.id].every(r=>r.verified))
    for(const [type,reference] of [['near',entry.export],['mid','public/'+entry.id+'-mid.json']]) {
      const {path,sha256,bytes}=found[type]
      const contents=readFileSync(reference)
      assert.equal(sha(contents),sha256)
      assert.equal(bytes,contents.byteLength)
      assert(files.get(path).equals(contents))
      names.add(path)
    }
    checked.push(found.id)
  }
  assert.deepEqual(catalog.tiles.flatMap(t=>t.sites).sort(),checked.sort())
  for(const t of catalog.tiles) {
    names.add(t.far.path)
    assert.equal(t.far.sha256,sha(files.get(t.far.path)))
  }
  assert.deepEqual(new Set(files.keys()),names)
  assert.deepEqual(Object.keys(credits.references).sort(),checked)
  assert.equal(credits.terrain.disclaimer,read('public/relief/grid.json').disclaimer)
  assert.equal(credits.cover.credit,read('public/north.json').cover.credit)
  assert.equal(credits.map.sha256,read('public/city/manifest.json').sha256)
})

test('glTF tiles preserve every painted triangle, translation and vertex at centimetre precision',async()=>{
  for(const t of catalog.tiles) {
    const scene=await loadSite(t,array(files.get(t.far.path)))
    assert.deepEqual(scene.children.map(o=>o.name),t.sites)
    for(const obj of scene.children) {
      const site=catalog.sites.find(s=>s.id===obj.name)
      assert.equal(obj.position.distanceTo(new T.Vector3(site.x,site.groundM,site.z)),0)
      const [vertices,palette,faces]=source[obj.name]
      const {attributes:{position,color},index}=obj.geometry
      assert.equal(index.count,faces.length/4*3)
      assert.equal(position.count,color.count)
      for(let i=0;i<index.count;i++) {
        const off=Math.floor(i/3)*4,vertex=index.getX(i)
        const xyz=vertices[faces[off+i%3]],rgb=palette[faces[off+3]]
        for(let k=0;k<3;k++) {
          assert.equal(position.array[3*vertex+k],Math.fround(xyz[k]/100))
          assert.equal(color.array[4*vertex+k],rgb[k])
        }
      }
      const box=new T.Box3().setFromObject(obj,true)
      assert(box.min.x>=t.bounds[0]-.001&&box.min.z>=t.bounds[1]-.001)
      assert(box.max.x<=t.bounds[2]+.001&&box.max.z<=t.bounds[3]+.001)
    }
  }
})

test('malformed faces, paint and misplaced GLBs stop the pack',()=>{
  const row={id:'probe',x:0,z:0,groundM:0}
  const draw=(rgb,order)=>tileGLB([row],{probe:[[[0,0,0],[100,0,0],[0,0,100]],[rgb],order]})
  assert.throws(()=>draw([0,0,0],[0,1,9,0]))
  assert.throws(()=>draw([0,0,256],[0,1,2,0]))
  assert.throws(()=>draw([0,0,0],[0,1,2,1]))
  assert.throws(()=>worldBounds(Buffer.from('not a GLB'),row))
  const geometry=files.get(catalog.tiles[0].far.path)
  assert.throws(()=>worldBounds(geometry,row),/baked transforms/)
})

test('lossless download works with static gzip, host-decoded and plain files',async()=>{
  const b=files.get(catalog.tiles[0].far.path)
  const bytes=async body=>Buffer.from(await binary('/sky.glb',b.length,async()=>new Response(body)))
  assert(b.equals(await bytes(gzipSync(b))))
  assert(b.equals(await bytes(b)))
  const calls=[]
  const plain=await binary('/sky.glb',b.length,async u=>{
    calls.push(u)
    return u.endsWith('.gz')?new Response('',{status:404}):new Response(b)
  })
  assert(b.equals(Buffer.from(plain)))
  assert.deepEqual(calls,['/sky.glb.gz','/sky.glb'])
  await assert.rejects(bytes(Buffer.from('unrecognized')))
  await assert.rejects(bytes(gzipSync(Buffer.from('partial'))))
})

const turn=()=>new Promise(resolve=>setImmediate(resolve))
test('turning away skips a high-detail transfer and a late tile cannot replace the foreground',async()=>{
  const camera=new T.PerspectiveCamera(45,1,.1,11000)
  const site={id:'test',tile:'a',x:0,z:100,groundM:3,bounds:[-4,3,96,4,10,104]}
  const tile={key:'a',bounds:[-4,96,4,104],sites:['test']}
  const view=screenDemand([site])
  const queue=[],calls=[]
  const coarse=skyline([tile],[site],()=>{},()=>new Promise(resolve=>queue.push(resolve)))
  const group=site.object
  group.position.set(0,3,100)
  assert(!coarse(new T.Vector3(0,0,7400),.001).waiting)
  assert.equal(queue.length,0)
  assert(coarse(camera.position,.001).waiting)
  const fine=controller([site],(m,o)=>{m.object=o},()=>{},async(m,l)=>{
    calls.push(l)
    const o=new T.Group()
    o.position.copy(group.position)
    return o
  })
  assert.equal(fine(camera.position,true,view(camera)).waiting,false)
  assert.deepEqual(calls,[])
  camera.lookAt(0,4,100)
  assert(fine(camera.position,true,view(camera)).waiting)
  await turn()
  assert(fine(camera.position,true,view(camera)).changed)
  assert.notEqual(site.object,group)
  const foreground=site.object
  const mesh=new T.Mesh(new T.BoxGeometry(),new T.MeshBasicMaterial())
  mesh.name=site.id
  mesh.position.copy(group.position)
  queue[0](new T.Group().add(mesh))
  await turn()
  assert.equal(site.object,foreground)
  assert.equal(group.children[0].userData.landmark,site)
  assert.equal(mesh.position.length(),0)
  assert.deepEqual(coarse(camera.position,.001),{waiting:false,degraded:false})
  camera.lookAt(0,0,-1)
  assert(fine(camera.position,true,view(camera)).changed)
  assert.equal(site.object,group)
  camera.lookAt(0,4,100)
  assert(fine(camera.position,true,view(camera)).changed)
  assert.deepEqual(calls,['near'])
})

test('a tile with a wrong owner or pose fails closed without a partial attachment',async()=>{
  const a={id:'a',tile:'t',x:0,z:0,groundM:0}
  const b={...a,id:'b'}
  const tile={key:'t',sites:['a','b'],bounds:[-1,-1,1,1]}
  assert.throws(()=>skyline([tile],[a],()=>{}),/membership/)
  const children=[a,b].map(({id})=>Object.assign(new T.Mesh(),{name:id}))
  children[1].position.setZ(4)
  const tick=skyline([tile],[a,b],()=>{},async()=>new T.Group().add(...children))
  const eye=new T.Vector3()
  assert(tick(eye,.0003).waiting)
  await turn()
  assert.deepEqual(tick(eye,.0003),{waiting:false,degraded:true})
  assert.equal(a.object.children.length,0)
  assert.equal(b.object.children.length,0)
})

test('map taps on every original deck surface resolve the correct OSM way, including footways',()=>{
  const {ways}=roadDecks(read('public/decks.json'))
  const mesh=buildRoad(T,ways)
  mesh.updateMatrixWorld(true)
  for(const way of ways) {
    const [x,y,z]=way.points[Math.floor(way.points.length/2)]
    const hit=new T.Raycaster(new T.Vector3(x,y+2,z),new T.Vector3(0,-1,0)).intersectObject(mesh,true)[0]
    assert(hit,way.id+' missing pavement')
    const part=hit.object.userData.decks.find(p=>p.first<=hit.faceIndex&&hit.faceIndex<p.end)
    assert.equal(part.id,way.id)
    assert.equal(part.version,way.version)
    assert.equal(part.footway,way.highway==='footway')
    assert(Math.abs(hit.point.y-y)<.1,way.id+' deck grade')
  }
})
