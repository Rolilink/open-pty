import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {makeTerrain} from '../src/relief.js'
import {nativePads,prepareMetro,stationPads,platformIds,roadClearance,pierFeet} from '../src/metro.js'
import {tileMeshes} from '../src/geometry.js'
import {landmarks} from '../src/models.js'

const read=f=>JSON.parse(readFileSync(f))
const grid=read('public/relief/grid.json')
const buffer=readFileSync('public/relief/heights.bin').buffer
const raw=makeTerrain(grid,buffer)
const ground=makeTerrain(grid,buffer,[...stationPads(raw),...nativePads()])
const layers=read('public/corridors.json')
const offTrack=prepareMetro(layers,ground)
const tracks=Object.values(layers).flat().filter(([kind])=>kind.startsWith('metro'))
const stations=landmarks(T).filter(m=>m.replaces.includes('w1286623293')||m.replaces.includes('w581769337'))

test('elevated Metro grades stay connected at switches and tile cuts',()=>{
  assert.equal(new Set(tracks.map(r=>r[1])).size,88)
  const nodes=new Map()
  let length=0,shared=0
  for(const [kind,id,width,points,profile] of tracks) {
    assert.equal(width,3.35)
    for(const [i,n] of profile.entries()) {
      const {x,z,y}=n
      assert.ok(Number.isFinite(y) && y>ground(x,z),id)
      const key=x+','+z
      if(nodes.has(key)) {
        shared++
        assert.equal(n,nodes.get(key))
      }
      nodes.set(key,n)
      if(!i) continue
      const p=profile[i-1]
      const d=Math.hypot(x-p.x,z-p.z)
      length+=d
      assert.ok(Math.abs(y-p.y)<=.045*d+1e-7,id)
    }
  }
  assert.ok(shared>100 && length>68500 && length<68700)
  for(const key of ['269.31,-4768.74','264.98,-4768.93','19676.6,-13905.12','19672.89,-13902.16']) {
    const {x,z,y}=nodes.get(key)
    assert.ok(Math.abs(y-ground(x,z)-.72)<.001)
  }
})

test('station track elevations match estimated guideways and yard below Line 1',()=>{
  for(const [way,x,z,dy] of [[1434622073,1479,-6648,19],[1434622075,1479,-6648,19],
    [684887065,1617,-6694,12],[1434179918,1617,-6694,12],[684868250,1494,-6698,12],
    [684889029,-792,-12148,12],[1434636885,-792,-12148,12]]) {
    const profile=tracks.filter(r=>r[1]==='w'+way).flatMap(r=>r[4]).filter(n=>Math.hypot(n.x-x,n.z-z)<50)
    assert.ok(profile.length>=4,way+' station length')
    for(const n of profile) assert.ok(Math.abs(n.y-ground(x,z)-dy)<.035,way+' rail elevation')
  }
})

test('generic station canopies and elevated viaducts have finite meshes',()=>{
  const ids=new Set()
  for(const tile of read('public/city/manifest.json').tiles) {
    const buildings=read('public/city/'+tile.file).buildings.filter(([ref])=>platformIds.has(ref))
    buildings.forEach(([ref])=>ids.add(ref))
    const corridors=layers[tile.x+'_'+tile.z]?.filter(([k])=>k.startsWith('metro'))||[]
    if(!buildings.length && !corridors.length) continue
    const meshes=tileMeshes({buildings,roads:[],corridors,offTrack},new Set(),ground)
    for(const mesh of meshes) {
      assert.ok(mesh.geometry.attributes.position.array.every(Number.isFinite))
      assert.ok(mesh.geometry.attributes.normal.array.every(Number.isFinite))
    }
    for(const rec of meshes[1].userData.records) {
      assert.ok(rec.h>=15 && rec.h<34)
      if(rec.ref==='w684868244') assert.equal(rec.h,15)
      else assert.equal(rec.source,'station')
    }
  }
  assert.deepEqual(ids,platformIds)
})

test('station access models replace mapped buildings and covered footpaths',()=>{
  assert.equal(stations.length,2)
  const refs=new Set(stations.flatMap(m=>m.replaces))
  const suppressed=new Set(stations.flatMap(m=>m.suppressedRoads))
  const buildings=[],roads=[]
  for(const t of read('public/city/manifest.json').tiles) {
    const data=read('public/city/'+t.file)
    buildings.push(...data.buildings.filter(b=>refs.has(b[0])))
    roads.push(...data.roads.filter(r=>suppressed.has(r[0])))
  }
  assert.ok(buildings.length>=10 && suppressed.size===6)
  // Four station stair ways are excluded from the highway width table.
  assert.deepEqual(new Set(roads.map(r=>r[0])),new Set([684887070,1256145008]))
  assert.deepEqual(suppressed,new Set([684887070,684887071,684887072,1256145008,1264593405,1264593407]))
  for(const mesh of tileMeshes({roads,buildings},refs,ground,suppressed)) assert.equal(mesh.geometry.attributes.position.count,0)
})

test('Gonzalillo road surface meets both banks of w858710466',()=>{
  const rows=read('inspections.json').N2.tiles.flatMap(t=>read('public/city/'+t+'.json').roads)
  const bridge=rows.find(([id])=>id===858710466)
  const [mesh]=tileMeshes({roads:[bridge],buildings:[]},new Set(),ground)
  const axis=new T.Raycaster()
  for(const [x,z] of bridge[3]) {
    assert.ok(rows.some(([id,,,p])=>[1238068612,858710467].includes(id)&&p.some(([u,v])=>u===x&&v===z)))
    // Cast 2 cm inside each end to avoid a Float32 boundary miss.
    const [u,v]=bridge[3].find(([a,b])=>x!==a||z!==b)
    axis.set(new T.Vector3(x+(u-x)*.0004,200,z+(v-z)*.0004),new T.Vector3(0,-1,0))
    const hit=axis.intersectObject(mesh)[0]
    assert.ok(hit && Math.abs(hit.point.y-ground(x,z)-.455)<.001)
  }
})

test('all generic stations enclose the finished tracks below their canopies',()=>{
  // Cast from interpolated rail tops, using both sides of the shell faces.
  const checked=new Set()
  function inside({x,z},ring) {
    let found=false
    for(let i=0,j=ring.length-1;i<ring.length;j=i++) {
      const [a,b]=ring[i],[u,v]=ring[j]
      // An OSM track node can be a station corner. Only classify the
      // strict interior, allowing 1 mm for Float32 edge rounding.
      const d2=(u-a)**2+(v-b)**2
      const t=Math.max(0,Math.min(1,((x-a)*(u-a)+(z-b)*(v-b))/d2))
      if(Math.hypot(x-a-t*(u-a),z-b-t*(v-b))<.001) return false
      if((b>z)!==(v>z) && x<a+(u-a)*(z-b)/(v-b)) found=!found
    }
    return found
  }
  for(const tile of read('public/city/manifest.json').tiles) {
    const buildings=read('public/city/'+tile.file).buildings.filter(([ref])=>platformIds.has(ref))
    for(const building of buildings) {
      const [ref,,,rings]=building
      const [,mesh]=tileMeshes({buildings:[building],roads:[],offTrack},new Set(),ground)
      mesh.material=new T.MeshBasicMaterial({side:T.DoubleSide})
      const box=new T.Box2().setFromPoints(rings[0].map(([x,z])=>new T.Vector2(x,z)))
      const ray=new T.Raycaster()
      let hits=0,under=0
      for(const [kind,,,,profile] of tracks) {
        for(let i=1;i<profile.length;i++) {
          const a=profile[i-1],b=profile[i]
          if(a.x<box.min.x-12 || a.x>box.max.x+12 || a.z<box.min.y-12 || a.z>box.max.y+12) continue
          for(let j=0;j<6;j++) {
            const f=j/6
            const p=new T.Vector3(a.x+(b.x-a.x)*f,a.y+(b.y-a.y)*f,a.z+(b.z-a.z)*f)
            if(!inside(p,rings[0]) || rings.slice(1).some(hole=>inside(p,hole))) continue
            ray.set(p,new T.Vector3(0,-1,0))
            const deck=ray.intersectObject(mesh)[0]
            // Line 1 sits over the crossing at San Miguelito. The
            // lower tracks need a clear underpass, not a second floor.
            if(ref==='w581769337'&&kind!=='metro1') {
              assert(!deck,ref+' lower line unexpectedly has a deck')
              ray.set(p,new T.Vector3(0,1,0))
              const underside=ray.intersectObject(mesh)[0]
              assert.ok(underside&&underside.distance>4,ref+' low crossing')
              under++
              continue
            }
            assert.ok(deck,ref+' missing deck '+p.toArray())
            ray.set(p,new T.Vector3(0,1,0))
            const roof=ray.intersectObject(mesh)[0]
            assert.ok(roof && roof.distance>=5.3,ref+' roof')
            assert.ok(deck.distance>0 && deck.distance<6,ref+' floor')
            hits++
          }
        }
      }
      // The attached wing shares a roof but has no track inside it.
      if(ref==='w701608039') assert.equal(hits,0)
      else assert.ok(hits>50,ref+' through probes '+hits)
      if(ref==='w581769337') assert.ok(under>0,'missing lower line probes')
      checked.add(ref)
    }
  }
  assert.deepEqual(checked,platformIds)
})

test('generated Metro pier feet avoid same-tile road ribbons',()=>{
  let legs=0,spans=0,skipped=0
  for(const [key,rows] of Object.entries(layers)) {
    const supports=rows.flatMap(r=>r[4]?.piers||[])
    if(!supports.length) continue
    const {roads}=read('public/city/'+key+'.json')
    const clear=roadClearance(roads)
    for(const support of supports) {
      const feet=pierFeet(support,clear)
      if(!feet.length) skipped++
      if(feet.length===2) spans++
      for(const offset of feet) {
        const {x,z,u,v}=support
        const p=new T.Vector3(x+offset*u,0,z+offset*v)
        for(const [,width,,points] of roads) {
          if(width<4) continue
          for(let i=1;i<points.length;i++) {
            const [a,b]=points[i-1],[c,d]=points[i]
            if(p.x<Math.min(a,c)-10||p.x>Math.max(a,c)+10||p.z<Math.min(b,d)-10||p.z>Math.max(b,d)+10) continue
            const axis=new T.Line3(new T.Vector3(a,0,b),new T.Vector3(c,0,d))
            assert.ok(axis.closestPointToPoint(p,true,new T.Vector3()).distanceTo(p)>width/2+1.1,key)
          }
        }
        legs++
      }
    }
  }
  assert.ok(legs>1000 && spans>=100 && skipped<100)
})

test('Don Bosco deck soffits clear the adjacent estimated roofs in projection',()=>{
  const {buildings}=read('public/city/5_-6.json')
  for(const ref of ['w1324864534','w383894110']) {
    const building=buildings.find(b=>b[0]===ref)
    const [,mesh]=tileMeshes({buildings:[building],roads:[],offTrack},new Set(),ground)
    const ray=new T.Raycaster()
    let hits=0
    for(const [kind,,width,,profile] of layers['5_-6']) {
      if(!kind.startsWith('metro')) continue
      for(let i=1;i<profile.length;i++) {
        const a=profile[i-1],b=profile[i],dx=b.x-a.x,dz=b.z-a.z,len=Math.hypot(dx,dz)
        for(let j=0;j<24;j++) for(const lateral of [-.5,-.25,0,.25,.5]) {
          const side=width*lateral/len
          ray.set(new T.Vector3(a.x+dx*j/24-dz*side,a.y+(b.y-a.y)*j/24,a.z+dz*j/24+dx*side),new T.Vector3(0,-1,0))
          const hit=ray.intersectObject(mesh)[0]
          if(!hit) continue
          assert.ok(hit.distance>1.6,ref)
          hits++
        }
      }
    }
    assert.ok(hits>0,ref)
  }
})

test('Villa Lucre offset spur stops at its own mapped endpoint with a final pier',()=>{
  const samples=tracks.find(r=>r[1]==='w684868251'&&r[4].capped)[4]
  const end=samples.at(-1),support=samples.piers.at(-1)
  assert.deepEqual([end.x,end.z],[4201.07,-7360.37])
  assert.ok(Math.abs(Math.hypot(end.x-support.x,end.z-support.z)-2)<.01)
  assert.ok(roadClearance(read('public/city/2_-4.json').roads)(support.x,support.z))
})
