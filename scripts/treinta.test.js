import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import {at,close,inside,shapeStats,plotHeights} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{const b=readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const plan=read('models/skyline/treinta.plan.json').sites
const city=read('public/city/-1_0.json')
const all=nativeSites()
const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(raw,[])
const replaced=new Set([...coveredOutlines,...all.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const far=read('models/far.json'), block={}
for(const id of Object.keys(plan)) {
  const m=all.find(s=>s.id===id),s=plan[id]
  const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),await loadSite(m,bytes(m.url))]
  for(const o of levels){o.position.set(m.x,m.groundM,m.z);o.updateMatrixWorld(true)}
  block[id]={...m,levels}
}

const walkPlan=read('models/skyline/paseotreinta.plan.json')
const walkway=all.find(m=>m.id==='paseotreinta')
const walkLevels=[silhouette(far.paseotreinta),silhouette(read('public/paseotreinta-mid.json')),await loadSite(walkway,bytes(walkway.url))]
for(const o of walkLevels){o.position.set(walkway.x,walkway.groundM,walkway.z);o.updateMatrixWorld(true)}

function frame(ref) {
  const [[x,z],[X,Z]]=walkPlan.features[ref].p
  const len=Math.hypot(X-x,Z-z),dx=(X-x)/len,dz=(Z-z)/len,side=ref==='w265170931'?1:-1
  return (station,offset)=>[x+station*dx-offset*side*dz,z+station*dz+offset*side*dx]
}

test('both streets keep their asphalt and a continuous path around the corner',()=>{
  const site=walkway
  assert.deepEqual(site.suppressedRoads,[])
  assert.deepEqual(site.replaces,[])
  assert.ok(site.terrainFollowing)
  const avenue=frame('w265170931'),side=frame('w380227012')
  for(const id of ['w265170931','w380227012','w28878254']){
    const f=walkPlan.features[id],r=city.roads.find(t=>t[0]===Number(id.slice(1)))
    assert.ok(!all.some(m=>m.suppressedRoads.includes(r[0])))
    // The tile simplifies straight roads. Calle 30 loses an intermediate
    // vertex, so compare positions to the retained line in map space.
    const line=r[3].map(([x,z])=>new T.Vector3(x,0,z))
    for(const [x,z] of f.p){
      const pt=new T.Vector3(x,0,z)
      const distances=line.slice(1).map((p,j)=>new T.Line3(line[j],p)
        .closestPointToPoint(pt,true,new T.Vector3()).distanceTo(pt))
      assert.ok(Math.min(...distances)<.01,[id,x,z,Math.min(...distances)])
    }
  }
  const join=[[...avenue(9,6.9)],[...avenue(5.1,6.9)],[...side(7.4,5.1)],[...side(13,5.1)]]
  for(const model of walkLevels){
    for(const [pos,start,end,left,right,clear] of [[avenue,9,66,6.35,7.5,5.68],[side,22,78,3.84,4.85,3.53]]){
      for(let t=start;t<=end;t+=.5){
        assert.equal(at(model,...pos(t,clear)),undefined)
        for(const d of pos===side?[3.67,left,right]:[left,right]){
          const xy=pos(t,d),base=ground(...xy)
          const y=at(model,...xy,base+1)
          assert.ok(y>base+.35&&y<base+.7,[xy,y,base])
        }
      }
    }
    for(let j=1;j<join.length;j++){
      const [x,z]=join[j-1],[u,v]=join[j]
      for(let k=0;k<=23;k++){
        const a=x+(u-x)*k/23,b=z+(v-z)*k/23,y=ground(a,b)
        close(at(model,a,b,y+1),y+.53,.069)
      }
    }
  }
})

test('both pavements meet the modeled thresholds at all distances',()=>{
  for(const [id,door] of Object.entries(walkPlan.design.anchors)){
    const [a,b]=door.indices.map(i=>walkPlan.features[door.way].p[i])
    const length=Math.hypot(b[0]-a[0],b[1]-a[1])
    const dx=(b[0]-a[0])/length,dz=(b[1]-a[1])/length
    const [cx,cz]=door.centreXZ
    for(const [i,model] of walkLevels.entries()){
      for(let k=-4;k<=4;k++){
        const x=cx+k*door.openingM*dx/10,z=cz+k*door.openingM*dz/10
        const outside=at(model,x+.035*dz,z-.035*dx)
        const inside=at(block[id].levels[i],x-.035*dz,z+.035*dx,door.sillM+.2)
        close(inside,door.sillM,.012)
        close(outside,inside,.026)
      }
    }
  }
})

test('the recessed Daniela door matches the width and sill in the paving plan',()=>{
  const door=walkPlan.design.anchors.daniela
  const [a,b]=door.indices.map(i=>walkPlan.features[door.way].p[i])
  const n=Math.hypot(b[0]-a[0],b[1]-a[1])
  const dx=(b[0]-a[0])/n,dz=(b[1]-a[1])/n
  const [x,z]=door.centreXZ
  const towardWall=new T.Vector3(-dz,0,dx)
  for(const model of block.daniela.levels){
    const recess=(u,h)=>{
      const pos=new T.Vector3(x+u*dx+dz,door.sillM+h,z+u*dz-dx)
      const hit=new T.Raycaster(pos,towardWall,0,1.4).intersectObject(model,true)[0]
      assert.ok(hit,[u,h])
      return hit.distance-1
    }
    for(const sign of [-1,1]){
      const edge=sign*door.openingM/2
      for(const h of [.12,1.34,2.13]){
        close(recess(edge+sign*.025,h),0,.012)
        assert.ok(recess(edge-sign*.025,h)>.09)
        close(recess(sign*.5,h),.22,.011)
      }
      close(recess(sign*.50,2.30),0,.012)
    }
  }
})

test('each parcel replaces its own dated map object exactly once',()=>{
  assert.deepEqual(Object.keys(plan).sort(),['daniela','h2o'])
  const [,meshes]=tileMeshes(city,replaced,ground,new Set(all.flatMap(s=>s.suppressedRoads)))
  const drawn=new Set(meshes.userData.records.map(r=>r.ref))
  const parcels={h2o:'r17960636',daniela:'w1093272146'}
  for(const [id,ref] of Object.entries(parcels)){
    const m=block[id],s=plan[id]
    assert.deepEqual(m.replaces,[ref])
    assert.equal(s.parent,ref)
    assert.deepEqual(all.filter(o=>o.replaces.includes(ref)).map(o=>o.id),[id])
    assert.equal(city.buildings.filter(([k])=>k===ref).length,1)
    assert.ok(!drawn.has(ref))
    assert.deepEqual(m.coveredParts??[],id==='h2o'?['w1309931599','w1309528488']:[])
    assert.deepEqual([m.x,m.z],s.origin)
    assert.equal(m.heightBasis,'Model estimate')
    assert.equal(m.pad,undefined)
    close(m.heightM,Number(s.footprints[ref].t['building:levels'])*3.2,.0001)
    const records=read('models/skyline/'+id+'.sources.json')
    for(const [key,f] of Object.entries(s.footprints)){
      const type=key.startsWith('r')?'relation':'way'
      const url='https://www.openstreetmap.org/'+type+'/'+key.slice(1)+'/history/'+f.v
      assert.equal(records.find(x=>x.url===url)?.date,f.date,key)
      assert.ok(m.sources.includes(url))
    }
  }
  const parts=plan.h2o.footprints
  assert.equal(parts.r17960636.outer,'w352060992')
  assert.ok(block.h2o.sources.includes('https://www.openstreetmap.org/way/352060992/history/3'))
  assert.deepEqual(parts.r17960636.p.slice(0,-1).sort(),parts.w1309931599.p.slice(0,-1).sort())
  assert.equal(parts.w1309931599.t['building:levels'],'6')
  assert.equal(parts.w1309528488.t['building:levels'],'33')
  // The two anonymous neighbours beyond the shared edge are still present.
  for(const id of ['w1328644314','w1328644315'])assert.ok(drawn.has(id),id)
})

test('the two solids retain their notches, setbacks and bounding heights at all three levels',()=>{
  for(const [id,s] of Object.entries(plan)){
    const m=block[id],ring=s.footprints[s.parent].p
    const [lo,hi]=plotHeights(ring,ground)
    assert.ok(lo>=m.groundM&&lo-m.groundM<.015,[id,'foot',lo])
    assert.ok(hi-m.groundM<m.foundationDepthM,[id,'embedment',hi])
    let last=0
    for(const [lod,o] of m.levels.entries()){
      const b=new T.Box3().setFromObject(o,true)
      close(b.min.y,m.groundM)
      close(b.max.y,m.groundM+s.heightM)
      const count=shapeStats(o,ring,id,lod)
      assert.ok(count>last,[id,lod,count])
      last=count
      // Shoot from just outside each edge, in the direction of the lot.
      // Determine the normal in map coordinates, regardless of ring order.
      for(let i=1;i<ring.length;i++){
        const [x,z]=ring[i-1],[u,v]=ring[i],length=Math.hypot(u-x,v-z)
        const n=new T.Vector3((z-v)/length,0,(u-x)/length)
        if(!inside((x+u)/2+n.x*.03,(z+v)/2+n.z*.03,ring))n.negate()
        const steps=Math.ceil(length/1.4)
        for(let j=0;j<steps;j++){
          const t=(j+.5)/steps,a=x+(u-x)*t,c=z+(v-z)*t
          // Verify the exact base even where soil covers part of the
          // plinth. Higher courses step back at H2O's reveals.
          const grade=ground(a,c)+.035
          for(const y of [m.groundM+.10,grade]){
            const limit=id==='h2o'&&y>m.groundM+.84 ? .25 : .014
            const start=new T.Vector3(a,y,c).addScaledVector(n,-.25)
            const hit=new T.Raycaster(start,n,0,.51).intersectObject(o,true)[0]
            assert.ok(hit&&hit.distance>.24&&hit.distance<=.25+limit,[id,lod,i,j,y,hit?.distance])
          }
        }
      }
      if(id==='daniela'){
        assert.equal(ring.length,11)
        for(const t of [.25,.5,.75]){
          // Across the rear notch, starting at its short interior edge.
          const [a,b,c,d]=ring.slice(3,7)
          const [x,z]=a.map((v,i)=>(v+d[i])*(1-t)/2+(b[i]+c[i])*t/2)
          assert.ok(!inside(x,z,ring))
          assert.equal(at(o,x,z),undefined)
        }
      }
    }
  }
})

test('the six-level terrace stays open in front of the narrower 33-level slab',()=>{
  const m=block.h2o,{origin:[x,z],angle}=plan.h2o
  const a=angle*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
  const back=plan.h2o.footprints.w1309528488.p
  for(const [lod,o] of m.levels.entries()){
    // Match roof heights in two independent strips. A single full-depth
    // block would obscure the front strip. A podium alone fails the rear.
    for(const [v,tall] of [[-10,false],[-5,false],[2,true],[9,true]]){
      let hits=0
      for(let u=-22;u<=22;u+=2){
        const px=x+c*u-s*v,pz=z-s*u-c*v
        assert.equal(inside(px,pz,back),tall)
        const top=at(o,px,pz)-m.groundM
        if(tall?top>99&&top<=105.62:top>17&&top<24)hits++
      }
      assert.ok(hits>=20,[lod,v,hits])
    }
  }
})
