import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {landmarks} from '../src/models.js'
import {makeTerrain} from '../src/relief.js'
import {tileMeshes} from '../src/geometry.js'

const read=file=>JSON.parse(readFileSync(file))
const sites=landmarks(T)
const manifest=read('public/city/manifest.json')
const project=(lon,lat)=>[(lon-manifest.origin[0])*manifest.scale[0],(manifest.origin[1]-lat)*manifest.scale[1]]
const bridges=sites.filter(m=>m.deckEnds)
const suppress=new Set(bridges.flatMap(b=>b.suppressedRoads))
const grid=read('public/relief/grid.json')
const samples=readFileSync('public/relief/heights.bin')
const base=makeTerrain(grid,samples.buffer)
const roads=new Map(), buildings=new Set()
for(const t of manifest.tiles) {
  const tile=read('public/city/'+t.file)
  for(const [ref] of tile.buildings) buildings.add(ref)
  for(const row of tile.roads) roads.set(row[0],row)
}

test('regional registry retains attributed metre geometry and explicit basis',()=>{
  assert.equal(sites.length,38)
  assert.equal(new Set(sites.map(m=>m.name)).size,sites.length)
  for(const m of sites) {
    assert.ok(m.sources.length>0 && m.sources.every(s=>new URL(s).protocol==='https:'),m.name)
    assert.ok(m.heightBasis && m.object.isGroup)
    const [x,z]=project(m.lon,m.lat)
    assert.ok(x>=grid.bounds[0] && z>=grid.bounds[1] && x<grid.bounds[2] && z<grid.bounds[3])
    const box=new T.Box3().setFromObject(m.object)
    assert.ok(Math.abs(box.max.y-m.heightM)<.1,m.name)
    const ids=m.replaces.filter(ref=>buildings.has(ref))
    if(m.replaces.length) assert.ok(ids.length>0,m.name)
  }
})

test('both crossing meshes own their roads and suppress duplicate flat decks',()=>{
  assert.equal(bridges.length,2)
  assert.equal(suppress.size,10)
  const data={buildings:[],roads:[...suppress].map(id=>roads.get(id)).filter(Boolean)}
  assert.equal(data.roads.length,10)
  const [mesh]=tileMeshes(data,new Set(),base,suppress)
  assert.equal(mesh.geometry.attributes.position.count,0)
  const anchors=bridges.flatMap(m=>m.deckEnds.map(([lon,lat,y])=>{
    const [x,z]=project(lon,lat)
    return [x,z,y-.32-(x< -10000 ? 14 : 13)*.015]
  }))
  const elevation=makeTerrain(grid,samples.buffer,anchors)
  for(const m of bridges) {
    const endpoints=m.replacesRoads.flatMap(id=>{
      const pts=roads.get(id)[3]
      return [pts[0],pts.at(-1)]
    })
    for(const [lon,lat,y] of m.deckEnds) {
      const [x,z]=project(lon,lat)
      assert.ok(endpoints.some(([u,v])=>Math.hypot(u-x,v-z)<.01))
      const ways=[...roads.values()].filter(([,w,b,pts])=>w>=13 && !b &&
        [pts[0],pts.at(-1)].some(([u,v])=>Math.hypot(u-x,v-z)<.01))
      assert.ok(ways.some(([,width])=>Math.abs(elevation(x,z)+.32+width*.015-y)<.001))
    }
  }
})

test('elevation grid has no jumps at 2 km tile boundaries',()=>{
  assert.deepEqual(grid.bounds,manifest.bounds)
  for (const {x,z} of manifest.tiles) {
    for(let i=0;i<=2000;i+=50) {
      const a=x*2000,b=z*2000
      assert.ok(Math.abs(base(a-.001,b+i)-base(a+.001,b+i))<.01)
      assert.ok(Math.abs(base(a+i,b-.001)-base(a+i,b+.001))<.01)
    }
  }
})

test('every package has a sampled overview, two distinct streets and consistent height counts',()=>{
  const samples=read('inspections.json')
  const ids=[...readFileSync('NEIGHBORHOODS.md','utf8').matchAll(/^\| ([NECSZH][1-4]) \|/gm)].map(m=>m[1])
  assert.equal(ids.length,24)
  assert.deepEqual(ids.sort(),Object.keys(samples).sort())
  for(const item of Object.values(samples)) {
    assert.equal(item.buildings,Object.values(item.basis).reduce((n,k)=>n+k,0))
    assert.equal(new Set(item.streets.map(s=>s.way)).size,2)
    assert.ok(item.streets.every(s=>roads.has(s.way)))
  }
})

test('package anchors and inspection windows agree with the reference lookup',()=>{
  const anchors=read('packages.json')
  const samples=read('inspections.json')
  assert.equal(anchors.length,24)
  assert.deepEqual(anchors.map(([id])=>id).sort(),Object.keys(samples).sort())
  for(const [id,name,lat,lon] of anchors) {
    assert.equal(samples[id].name,name)
    assert.deepEqual(samples[id].at,[lat,lon])
    assert.ok(samples[id].tiles.every(f=>manifest.tiles.some(t=>t.file===f+'.json')))
  }
})

test('supplemental N3 pins coincide with the mapped Colón road crossings',()=>{
  for(const [lon,lat,id] of [[-79.62634976,9.20455868,177689218],[-79.65254474,9.19298878,299929521]]) {
    const [x,z]=project(lon,lat)
    const tile=read('public/city/'+Math.floor(x/2000)+'_'+Math.floor(z/2000)+'.json')
    const onAxis=tile.roads.some(([ref,,,pts])=>ref===id && pts.some(([u,v],i)=>{
      if(!i) return false
      const [a,b]=pts[i-1], dx=u-a, dz=v-b
      const t=Math.max(0,Math.min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
      return Math.hypot(x-a-t*dx,z-b-t*dz)<.02
    }))
    assert.ok(onAxis,String(id))
  }
})
