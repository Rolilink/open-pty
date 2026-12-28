import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {stadiumPads,crossingMeshes,marine} from '../src/crossings.js'
import {landmarks} from '../src/models.js'
import {tileMeshes} from '../src/geometry.js'

const read=file=>JSON.parse(readFileSync(file))
const {routes,source}=read('corredores.json')
const data=read('public/crossings.json')
const {ways}=data
const base=read('public/centenario.json')
const meta=read('public/city/manifest.json')
const grid=read('public/relief/grid.json'),buffer=readFileSync('public/relief/heights.bin').buffer
const raw=makeTerrain(grid,buffer)
const ground=cutTerrain(makeTerrain(grid,buffer,stadiumPads(raw)),[...base.ways,...ways])
const [decks,lights]=crossingMeshes(data,ground)
const ids=new Set(ways.map(w=>w.id))
const ray=(x,y,z,dy=-1)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,dy,0))
const allRoads=new Map()
for(const t of meta.tiles) for(const road of read('public/city/'+t.file).roads) allRoads.set(road[0],road)

test('four directed Corredor traces keep all named motorway pieces and identify unmapped tunnel surfaces',()=>{
  assert.equal(source.sha256,meta.sha256)
  assert.equal(source.license,meta.license)
  assert.deepEqual(data.source,source)
  assert.deepEqual(Object.values(routes).map(r=>r.metres),[28676.07,28738.99,18665.07,18653.10])
  assert.deepEqual(Object.values(routes).map(r=>r.detailMetres),[1885.07,1701.34,8952.19,8664.02])
  const covered=new Set(Object.values(routes).flatMap(r=>r.ways))
  assert.equal(covered.size,169)
  assert.deepEqual([...covered].filter(id=>!allRoads.has(id)),[26488072,386415590])
  for(const {tiles,ways,detail} of Object.values(routes)) {
    assert.ok(tiles.every(k=>meta.tiles.some(t=>t.file===k+'.json')))
    assert.deepEqual(ways.filter(id=>ids.has(id)),detail)
  }
  assert.equal(ids.size,34)
  assert.ok(base.ways.every(w=>!ids.has(w.id)))
  const rows=[...ids].map(i=>allRoads.get(i))
  assert.equal(tileMeshes({buildings:[],roads:rows},new Set(),ground,ids)[0].geometry.attributes.position.count,0)
})

test('pavement follows all segment centres, stays above cut terrain across the width and ties at shared endpoints',()=>{
  const ends=new Map()
  for(const {id,points,nodes,width} of ways) {
    for(const k of [0,-1]) {
      const ref=nodes.at(k)
      if(ends.has(ref)) assert.deepEqual(points.at(k),ends.get(ref))
      ends.set(ref,points.at(k))
    }
    for(let i=1;i<points.length;i++) {
      const [x,y,z]=points[i-1],[u,h,v]=points[i],dx=u-x,dz=v-z,len=Math.hypot(dx,dz)
      assert.ok(len<=8.002 && Math.abs(h-y)<.065*len+.002)
      for(let j=0;j<=6;j++) for(const side of [-.5,-.25,0,.25,.5]) {
        const t=j/6,f=side*width/len
        const a=x+t*dx-f*dz,b=z+t*dz+f*dx,top=y+(h-y)*t
        assert.ok(ground(a,b)<top,'terrain intrusion '+id)
        if(!side && j===3) {
          const hit=ray(a,top+4,b).intersectObject(decks)[0]
          assert.ok(hit && Math.abs(top-hit.point.y)<.12,'pavement '+id+' '+i+' '+(hit?.point.y-top))
        }
      }
    }
  }
})

test('both Norte loop roads cross below both decks and viaduct supports extend below water',()=>{
  for(const id of [82930617,29418403]) {
    const {points}=ways.find(w=>w.id===id)
    let count=0
    for(let i=1;i<points.length;i++) {
      const [x,y,z]=points[i-1],[u,h,v]=points[i]
      if(Math.hypot(x+1402,z+7640)>40) continue
      for(let j=0;j<16;j++) {
        const t=j/16
        const hit=ray(x+t*(u-x),y+t*(h-y)+.1,z+t*(v-z),1).intersectObject(decks)[0]
        if(hit) {
          count++
          assert.ok(hit.distance>5.8,'blocked underpass '+id)
        }
      }
    }
    assert.ok(count>28)
  }
  for(const w of ways.filter(w=>marine.has(w.id))) {
    assert.ok(w.groundY.every(y=>y< -1.4))
    assert.equal(w.points[0][1],8)
    assert.equal(w.points.at(-1)[1],8)
  }
  assert.ok(lights.geometry.attributes.position.array.every(Number.isFinite))
})

test('two level stadium sites replace distinct local buildings without touching the youth field',()=>{
  const sites=landmarks(T).filter(m=>m.replaces.some(ref=>['r9080390','w179147526'].includes(ref)))
  assert.equal(sites.length,2)
  const suppressed=new Set(sites.flatMap(m=>m.replaces))
  assert.equal(suppressed.size,2)
  assert.ok(read('public/city/-2_-5.json').buildings.some(([id])=>id==='w179147533'&&!suppressed.has(id)))
  for(const m of sites) {
    assert.equal(m.heightBasis,'Model estimate')
    const x=(m.lon+79.52)*109967,z=(8.97-m.lat)*110601
    const h=ground(x,z)
    const p=m.object.children[0].geometry.attributes.position
    for(let i=0;i<p.count;i++) assert.ok(Math.abs(ground(x+p.getX(i),z+p.getZ(i))-h)<.01)
  }
})

test('Costa del Este spans leave the lower roads and footway open',()=>{
  const [spans]=crossingMeshes({ways:ways.filter(w=>[29408034,29408038].includes(w.id))},ground)
  for(const id of [26488171,386422456,630738339,1286147965]) {
    const [,width,bridge,line]=allRoads.get(id)
    assert.equal(bridge,false)
    const [street]=tileMeshes({roads:[allRoads.get(id)],buildings:[]},new Set(),ground)
    let count=0,min=Infinity
    for(let i=1;i<line.length;i++) {
      const [x,z]=line[i-1],[u,v]=line[i],dx=u-x,dz=v-z,len=Math.hypot(dx,dz)
      for(let j=0;j<len;j+=.5) for(const offset of [0,-.45,.45]) {
        const a=x+(j*dx-offset*width*dz)/len,b=z+(j*dz+offset*width*dx)/len
        const pavement=ray(a,30,b).intersectObject(street)[0]
        if(!pavement) continue
        const hit=ray(a,pavement.point.y+.01,b,1).intersectObject(spans)[0]
        if(hit) {
          count++
          min=Math.min(min,hit.distance)
        }
      }
    }
    assert.ok(count>50 && min>4.5,id+' '+count+' overhead samples, minimum '+min)
  }
})

test('Norte roof leaves both ramp lanes open',()=>{
  const roof=read('public/city/-1_-4.json').buildings.find(([id])=>id==='w179141198')
  const [,building]=tileMeshes({roads:[],buildings:[roof]},new Set(),ground)
  for(const id of [476476987,476476988]) {
    const [a,b]=allRoads.get(id)[3]
    const dx=b[0]-a[0],dz=b[1]-a[1],length=Math.hypot(dx,dz)
    for(let i=0;i<40;i++) for(const edge of [-3,0,3]) {
      const t=(i+.5)/40
      const x=a[0]+t*dx-edge*dz/length,z=a[1]+t*dz+edge*dx/length
      const hit=ray(x,ground(x,z)+.41,z,1).intersectObject(building)[0]
      assert.ok(hit && hit.distance>5.5 && hit.distance<7,id+' at '+t+' offset '+edge)
    }
  }
})
