import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {blockRoads} from './block_roads.mjs'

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
