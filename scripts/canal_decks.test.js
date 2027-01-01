import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import * as T from 'three'
import {roadDecks} from '../src/decks.js'
import {buildRoad} from '../src/roadway.js'
import {blockRoads,canalDeckOwner,canalStructure} from './block_roads.mjs'

const json=path=>JSON.parse(readFileSync(new URL('../'+path+'.json',import.meta.url)))
const {ways:decks}=roadDecks(json('public/decks'))
const {size,tiles,origin,scale}=json('public/city/manifest')
const crossings=[
  {zone:'Z2',anchor:[-4958.622,2968.618],tile:[-3,1],ways:[
    [863696429,7,36,64.1347],[147612377,23,29,67],
    [1294803418,1,28.835,67.14],[1294803421,1,28.835,67.14]
  ]},
  {zone:'Z4',anchor:[-12632,-6788],tile:[-7,-4],ways:[
    [147612784,18,104,110.5],[147612785,18,104,110.5]
  ]}
]
const cell=([x,z],width)=>[Math.floor(x/width),Math.floor(z/width)]
const ids=new Set(crossings.flatMap(c=>c.ways.map(([id])=>id)))
const canal=decks.filter(w=>ids.has(w.id))
const north=json('public/north')
const northern=decks.filter(w=>north.ends.some(([id])=>id===w.id))
const districtRoads=['avenidas','west','east'].flatMap(k=>json('public/'+k).ways)
  .concat(north.ways,northern,canal)

// Read the actual indexed triangles, in draw order, for each tagged way.
function triangles(group,ids) {
  const parts=new Map()
  for(const mesh of group.children) {
    const {index,attributes:{position}}=mesh.geometry
    for(const {id,first,end} of mesh.userData.decks??[]) {
      if(!ids.has(id))continue
      const key=mesh.name+':'+id
      assert.ok(!parts.has(key),key)
      const points=[]
      for(let i=first*3;i<end*3;i++) {
        const v=index.getX(i)
        points.push(position.getX(v),position.getY(v),position.getZ(v))
      }
      parts.set(key,points)
    }
  }
  return parts
}

test('released canal way IDs, estimated elevations and original support-free geometry',()=>{
  assert.equal(canal.length,6)
  const browser=triangles(buildRoad(T,decks),ids)
  const seen=new Set()
  for(const [id,version,low,high] of crossings.flatMap(c=>c.ways)) {
    const way=canal.find(w=>w.id===id)
    assert.equal(way.deckRef.version,version)
    assert.deepEqual(way.piers,[])
    const pavement=browser.get('Pavement:'+id)
    assert.equal(pavement.length,36*(way.points.length-1))
    const elevations=pavement.filter((_,i)=>i%3===1)
    assert.equal(Math.min(...elevations),Math.fround(low))
    assert.equal(Math.max(...elevations),Math.fround(high))
    const structure=browser.get('Road structures and verges:'+id)
    for(let i=1;i<structure.length;i+=3) {
      assert.ok(structure[i]>=low-.721,`Unexpected geometry below deck ${id}`)
    }
  }
  for(const [part,points] of browser) {
    for(let i=0;i<points.length;i+=9) {
      const a=points.slice(i,i+3),b=points.slice(i+3,i+6),c=points.slice(i+6,i+9)
      const key=[a.join(),b.join(),c.join()].sort().join('|')
      assert.ok(!seen.has(key),`Duplicate triangle in ${part}`)
      seen.add(key)
    }
  }
  assert.deepEqual(canal.find(w=>w.id===863696429).points.at(-1),
    canal.find(w=>w.id===147612377).points.at(-1))
  const approaches=json('public/centenario').ways
  for(const [id,start,end] of [[147612784,147613374,147612759],[147612785,160390032,147613375]]) {
    const {points}=canal.find(w=>w.id===id)
    assert.deepEqual(points[0],approaches.find(w=>w.id===start).points.at(-1))
    assert.deepEqual(points.at(-1),approaches.find(w=>w.id===end).points[0])
  }
})

test('one owner exports the full Three.js triangle streams, even across a cell boundary',()=>{
  const browser=buildRoad(T,decks)
  for(const {anchor,tile,ways} of crossings) {
    const localIds=new Set(ways.map(([id])=>id))
    const originals=canal.filter(w=>localIds.has(w.id))
    for(const width of [size,500]) {
      const owner=cell(anchor,width)
      if(width===size)assert.deepEqual(owner,tile)
      const visited=new Set([owner.join('_')])
      for(const w of originals) {
        assert.deepEqual(canalDeckOwner(w,width),owner)
        for(const [x,,z] of w.points)visited.add(cell([x,z],width).join('_'))
      }
      if(width===500)assert.ok(visited.size>1)
      else for(const dx of [-1,0,1])for(const dz of [-1,0,1])
        visited.add([owner[0]+dx,owner[1]+dz].join('_'))
      for(const key of visited) {
        const [x,z]=key.split('_').map(Number)
        const roads=blockRoads(districtRoads,x,z,width)
        const local=roads.filter(w=>localIds.has(w.id))
        if(key!==owner.join('_')) {
          assert.deepEqual(local,[])
          continue
        }
        assert.equal(local.length,originals.length)
        local.forEach((w,i)=>assert.equal(w,originals[i]))
        assert.deepEqual(triangles(buildRoad(T,roads),localIds),triangles(browser,localIds))
      }
    }
  }
})

test('northern decks still clip with continuous height at their existing cell edge',()=>{
  const id=177689218
  const [a,b]=[-14,-13].map(z=>blockRoads(districtRoads,-6,z,size).find(w=>w.id===id))
  assert.equal(canalDeckOwner(a,size),undefined)
  assert.deepEqual(a.points.at(-1),b.points[0])
  assert.equal(b.points[0][2],-26000)
  assert.deepEqual(a.piers,[])
  assert.deepEqual(b.piers,[])
})

test('both model anchors and the overview and two road stops per bridge resolve to the owner',()=>{
  assert.equal(size,2000)
  const inspections=json('inspections')
  const project=([lat,lon])=>[(lon-origin[0])*scale[0],(origin[1]-lat)*scale[1]]
  for(const {zone,anchor,tile} of crossings) {
    assert.deepEqual(cell(anchor,size),tile)
    assert.ok(tiles.some(({x,z})=>x===tile[0]&&z===tile[1]))
    const {at,streets}=inspections[zone]
    assert.deepEqual(cell(project(at),size),tile)
    assert.equal(streets.length,2)
    for(const {at,bearing} of streets) {
      const [x,z]=project(at), angle=bearing*Math.PI/180
      assert.deepEqual(cell([x,z],size),tile)
      assert.deepEqual(cell([x+Math.sin(angle)*80,z-Math.cos(angle)*80],size),tile)
    }
  }
})

test('one Américas structure supplies the parapets and leaves all four mapped ways to the road layer',()=>{
  const registry=json('models/native')
  const [model]=registry.filter(m=>m.id==='americas')
  assert.ok(model && !registry.some(m=>m.id==='americasarco'))
  assert.deepEqual([model.x,model.z],crossings[0].anchor)
  const ways=crossings[0].ways.map(([id])=>id)
  assert.deepEqual(decks.filter(w=>w.openRail).map(w=>w.id).sort(),ways.slice().sort())
  for(const id of ways)assert.equal(canalStructure(id),model.id)
})

test('Américas has paired continuous yellow stripes, dark walks and clear asphalt between stripes',()=>{
  assert.deepEqual(decks.filter(w=>w.doubleYellow).map(w=>w.id).sort(),[147612377,863696429])
  assert.deepEqual(decks.filter(w=>w.walkTint).map(w=>w.id).sort(),[1294803418,1294803421])
  const group=buildRoad(T,decks)
  const get=(name,id,hex)=>{
    const mesh=group.getObjectByName(name)
    const {geometry:{index,attributes:{position,color}}}=mesh
    const {first,end}=mesh.userData.decks.find(t=>t.id===id)
    const quads=[]
    for(let i=first*3;i<end*3;i+=6) {
      const k=index.getX(i)
      if(new T.Color().fromBufferAttribute(color,k).getHex()!==hex)continue
      quads.push([0,1,2,5].map(n=>new T.Vector3().fromBufferAttribute(position,index.getX(i+n))))
    }
    return quads
  }
  for(const w of canal.filter(w=>w.doubleYellow)) {
    const pairs=get('Lane markings',w.id,0xf5be46)
    assert.equal(pairs.length,2*(w.points.length-1))
    for(let i=0;i<pairs.length;i+=2) {
      const [a,b,c,d]=pairs[i],[e,f,g,h]=pairs[i+1]
      for(const [p,q] of [[a,b],[b,e],[e,f],[d,c],[c,h],[h,g]]) {
        assert.ok(Math.abs(p.distanceTo(q)-.13)<.003,'stripe or clear gap')
      }
    }
  }
  for(const w of canal.filter(w=>w.walkTint)) {
    assert.equal(get('Pavement',w.id,0x746f68).length,2*(w.points.length-1))
  }
})
