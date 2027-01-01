// SPDX-License-Identifier: CC0-1.0
// Projected geometry © OpenStreetMap contributors, ODbL 1.0.
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Box3,Vector3} from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'

const read=f=>JSON.parse(readFileSync(new URL('../'+f,import.meta.url)))
const site=nativeSites().find(m=>m.id==='americas')
const glb=readFileSync(site.url)
const near=await loadSite(site,glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength))
const levels=[silhouette(read('models/far.json').americas),silhouette(read('public/americas-mid.json')),near]
for(const o of levels){ o.position.set(site.x,site.groundM,site.z);o.updateMatrixWorld(true) }
const ways=new Map(read('public/decks.json').ways.map(w=>[w.id,w]))
const roads=[863696429,147612377],walks=[1294803418,1294803421]
const triangles=o=>{let n=0;o.traverse(m=>{if(m.isMesh)n+=(m.geometry.index??m.geometry.attributes.position).count/3});return n}
// Straight axis midway between both walkways, with the released road grade.
const [start,end]=[-1,0].map(i=>[0,2].map(k=>walks.reduce((sum,id)=>sum+ways.get(id).points.at(i)[k]/2,0)))
const run=Math.hypot(end[0]-start[0],end[1]-start[1]),dx=(end[0]-start[0])/run,dz=(end[1]-start[1])/run
const station=(x,z)=>(x-start[0])*dx+(z-start[1])*dz
const grade=roads.flatMap(id=>ways.get(id).points).map(([x,y,z])=>[station(x,z),y]).sort((a,b)=>a[0]-b[0])
const road=s=>{
  const i=Math.max(1,grade.findIndex(p=>p[0]>=s)),[a,b]=grade[i-1],[c,d]=grade[i]
  return a===c?b:b+(d-b)*(s-a)/(c-a)
}

test('three levels keep the published crown and reach below the drawn water',()=>{
  const counts=levels.map(triangles)
  assert.ok(counts[0]<14000 && counts[0]<counts[1] && counts[1]<counts[2],counts.join())
  for(const o of levels){
    const {min,max}=new Box3().setFromObject(o)
    assert.ok(Math.abs(max.y-117)<.02 && Math.abs(min.y+2)<.02)
  }
  assert.deepEqual([...site.suppressedRoads].sort(),[...roads,...walks].sort())
  assert.ok(site.suppressedRoads.every(id=>ways.has(id)))
})

test('lanes and the strip behind each kerb stay clear, without a second road surface',()=>{
  for(const o of levels){
    const p=[]
    let count=0
    const check=()=>{
      const low=k=>Math.min(p[0][k],p[1][k],p[2][k]),high=k=>Math.max(p[0][k],p[1][k],p[2][k])
      // Bounds of the whole triangle across the deck and above its grade.
      for(const [a,b,top,limit] of [[-5.4,5.4,5,.03],[-7.1,-6.2,2.2,.16],[6.2,7.1,2.2,.16]])
        if(high(1)>a && low(1)<b && low(2)<top)
          assert.ok(high(2)<limit,'obstruction near station '+low(0).toFixed(1)+', offset '+low(1).toFixed(2)+', '+high(2).toFixed(2)+' m above the deck')
      count++
    }
    o.traverse(m=>{
      if(!m.isMesh)return
      const {index,attributes:{position}}=m.geometry,v=new Vector3()
      for(let i=0;i<(index??position).count;i++){
        v.fromBufferAttribute(position,index?index.getX(i):i).applyMatrix4(m.matrixWorld)
        const s=station(v.x,v.z)
        p[i%3]=[s,(v.x-start[0])*dz-(v.z-start[1])*dx,v.y-road(s)]
        if(i%3===2)check()
      }
    })
    assert.equal(count,triangles(o))
  }
})

test('the channel opening keeps the illustrative height recorded in the notes',()=>{
  // Clip every triangle edge to the central stretch before taking its height.
  for(const o of levels)for(const [half,floor] of [[100,61.5],[150,50.5]]){
    let low=Infinity
    const p=[],v=new Vector3()
    o.traverse(m=>{
      if(!m.isMesh)return
      const {index,attributes:{position}}=m.geometry
      for(let i=0;i<(index??position).count;i++){
        v.fromBufferAttribute(position,index?index.getX(i):i).applyMatrix4(m.matrixWorld)
        p[i%3]=[station(v.x,v.z)-707,v.y]
        if(i%3<2)continue
        for(let j=0;j<3;j++){
          const [a,y]=p[j],[b,z]=p[(j+1)%3]
          if(Math.abs(a)<=half)low=Math.min(low,y)
          for(const edge of [-half,half])if((a-edge)*(b-edge)<0)low=Math.min(low,y+(z-y)*(edge-a)/(b-a))
        }
      }
    })
    assert.ok(low>floor && low<floor+2.5,half+' m either side, lowest steel '+low.toFixed(2))
  }
})

test('walkway sides and the drift of the mapped carriageway match the notes',()=>{
  const offset=([x,,z])=>(x-start[0])*dz-(z-start[1])*dx
  assert.ok(ways.get(1294803418).points.every(p=>offset(p)<-6) && ways.get(1294803421).points.every(p=>offset(p)>6))
  const drift=Math.max(...roads.flatMap(id=>ways.get(id).points.map(p=>Math.abs(offset(p)))))
  assert.ok(drift>.7 && drift<.9,drift)
})
