import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {compileFunction} from 'node:vm'
import {blockRoads,canalDeckOwner} from './block_roads.mjs'
import {read} from './credit_inventory.mjs'
import {engineViews,engineCameras} from './street_views.mjs'
import {roadDecks} from '../src/decks.js'

test('cut an entire elevated span even when neither endpoint belongs to the block',()=>{
  const way={id:7,bridge:true,width:11,points:[[-5,10,2],[15,30,8]]}
  const original=structuredClone(way)
  const [middle]=blockRoads([way],0,0,10)
  assert.deepEqual(middle,{...way,points:[[0,15,3.5],[10,25,6.5]]})
  assert.deepEqual(middle.points[0],blockRoads([way],-1,0,10)[0].points.at(-1))
  assert.deepEqual(middle.points[1],blockRoads([way],1,0,10)[0].points[0])
  assert.deepEqual(way,original)
})

test('a returning road does not bridge the gap outside the sample',()=>{
  const path={points:[[4,1,1],[4,2,5],[4,4,15],[6,5,15],[6,7,5]]}
  assert.deepEqual(blockRoads([path],0,0,10).map(r=>r.points),[
    [[4,1,1],[4,2,5],[4,3,10]],[[6,6,10],[6,7,5]]
  ])
  const edge={points:[[0,2,5],[0,2,7]]}
  const touch={points:[[-3,1,3],[3,1,-3]]}
  assert.deepEqual(blockRoads([edge],-1,0,10),[])
  assert.deepEqual(blockRoads([touch,edge],0,0,10),[edge])
})

test('a clipped bridge rebases its ground, openings and supports for each run',()=>{
  const bridge={bridge:true,width:8,points:[[-4,10,2],[4,14,2],[14,24,2],[14,26,6],[8,32,6]],
    groundY:[-8,0,10,14,20],openEdges:[[-1,2,6],[1,12,27],[-1,16,20]],
    piers:[2,4,9,14,18,27,28],singlePiers:[[5,-1],[17,2],[26,.5]],
    deckAxis:[1,0],deckAtStart:false,deckWidth:11,elevation:()=>0}
  const {deckAxis,...withoutAxis}=bridge
  assert.deepEqual(blockRoads([bridge],0,0,10),[
    {...withoutAxis,points:[[0,12,2],[4,14,2],[10,20,2]],groundY:[-4,0,6],
      openEdges:[[-1,0,2],[1,8,10]],piers:[0,5],singlePiers:[[1,-1]]},
    {...bridge,points:[[10,30,6],[8,32,6]],groundY:[18,20],
      openEdges:[[1,0,1]],piers:[1,2],singlePiers:[[0,.5]]}
  ])
  const [adjacent]=blockRoads([bridge],1,0,10)
  assert.deepEqual(adjacent.piers,[0,4])
  assert.deepEqual(adjacent.singlePiers,[[3,2]])
  const runs=blockRoads([{...bridge,piers:[],singlePiers:[[17,2]]}],0,0,10)
  assert.deepEqual(runs.map(r=>[r.piers,r.singlePiers]),[[[],[]],[[],[]]])
})

test('four terrain blocks include only the local sections of special roads',()=>{
  const ways=['avenidas','west'].flatMap(k=>JSON.parse(readFileSync('public/'+k+'.json')).ways)
  const ids=new Set()
  for(const x of [-2,-1])for(const z of [-1,0]){
    for(const road of blockRoads(ways,x,z,2000)) {
      for(const [u,h,v] of road.points) {
        assert.ok(Number.isFinite(h))
        assert.ok(u>=x*2000-1e-6&&u<=(x+1)*2000+1e-6)
        assert.ok(v>=z*2000-1e-6&&v<=(z+1)*2000+1e-6)
      }
      if(road.id===82220761){
        assert.deepEqual([x,z],[-2,-1])
        assert.equal(road.points[0][2],-2000)
        assert.ok(Math.abs(road.points[0][1]-28.7882)<.0001)
      }
      assert.equal(ids.has(road.id),false)
      ids.add(road.id)
    }
  }
  assert.deepEqual(ids,new Set([82220761,74465916,82306586,557461654]))
})

test('flagged district road cameras append in order and use the anchor tile',()=>{
  const legacy=engineViews([])
  const stop=read('models/curbs/miguelito.json')
  assert.deepEqual(engineViews([stop]),legacy)
  const district={...stop,districtPass:true,tiles:[...stop.tiles].reverse()}
  const rows=engineViews([district])
  assert.deepEqual(rows,[...legacy,{name:stop.name,cameras:stop.roadViews,tile:'0_-4'}])
  assert.deepEqual(engineViews([{...district,zone:'C1'}]),legacy)
  assert.throws(()=>engineViews([{...district,roadViews:district.roadViews.slice(0,2)}]),/three road cameras/)
  assert.throws(()=>engineViews([district,district]),/Duplicate exported camera/)
})

test('Godot clips the Chagres and eastern road profiles without duplicating landmark decks',()=>{
  // Read the export entry point without starting the browser viewer.
  const source=readFileSync('src/main.js','utf8')
  const [,body]=source.match(/export function activeBlock\(x,z\) \{([\s\S]*?)\n\}/)
  const north=read('public/north.json'),east=read('public/east.json')
  const avenidas=read('public/avenidas.json'),west=read('public/west.json')
  const {ways:decks}=roadDecks(read('public/decks.json'))
  const manifest={tiles:[{x:-6,z:-14},{x:-6,z:-13},{x:5,z:-6},{x:-3,z:1},{x:-7,z:-4}]}
  const tiles=new Map(manifest.tiles.map(tile=>[tile,[]]))
  const models=read('models/native.json').filter(m=>m.id==='americas'),size=2000
  assert.equal(models.length,1)
  assert.equal(models[0].suppressedRoads.length,4)
  const activeBlock=compileFunction(body,['x','z'],{
    contextExtensions:[{manifest,tiles,avenidas,west,north,east,decks,models,size,canalDeckOwner}]
  })
  function roadsAt(x,z){
    const block=activeBlock(x,z)
    return blockRoads(block.roads,x,z,block.size)
  }
  const [upper,lower]=[-14,-13].map(z=>roadsAt(-6,z).find(w=>w.id===177689218))
  assert(upper.bridge&&lower.bridge)
  assert.deepEqual(upper.points.at(-1),lower.points[0])
  assert.equal(lower.points[0][2],-26000)
  assert(roadsAt(-6,-14).some(w=>w.id===380601091&&w.deckAxis))
  const donBosco=roadsAt(5,-6).filter(w=>w.id===387201931)
  assert.equal(donBosco.length,1)
  assert(donBosco[0].bridge&&donBosco[0].points.every(p=>p[1]===27.6))
  for(const [x,z,expected] of [[-3,1,4],[-7,-4,2]]) {
    const spans=roadsAt(x,z).filter(w=>canalDeckOwner(w,size))
    assert.equal(spans.length,expected)
    assert.equal(new Set(spans.map(w=>w.id)).size,expected)
    assert.ok(spans.every(w=>decks.includes(w)))
  }
  models.push({suppressedRoads:[177689218]})
  assert(!roadsAt(-6,-13).some(w=>w.id===177689218))
})

test('each stop on a district route exports the tile at its own end of town',()=>{
  const group=read('models/curbs/amelia.json')
  const cameras=engineCameras([group]).slice(-3)
  assert.deepEqual(cameras.map(c=>c.camera),group.roadViews)
  assert.deepEqual(cameras.map(c=>c.tile),['-1_-4','-1_-4','0_-4'])
  assert.throws(()=>engineCameras([{...group,cameraTiles:['-1_-4','-1_-4','99_99']}]),/Unmapped/)
})
