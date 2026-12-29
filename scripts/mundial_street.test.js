// Tile geometry: © OpenStreetMap contributors, ODbL 1.0.
// Geofabrik Panama, 26 Dec 2026, pinned in SOURCES.md.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Raycaster, Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {nativePads} from '../src/metro.js'
import {makeTerrain} from '../src/relief.js'
import {blockStreet} from '../src/west.js'

const read=path=>readFileSync(new URL(path,import.meta.url))
const city=JSON.parse(read('../public/city/-1_-1.json'))
const bin=read('../public/relief/heights.bin')
const ground=makeTerrain(JSON.parse(read('../public/relief/grid.json')),
  bin.buffer.slice(bin.byteOffset,bin.byteOffset+bin.byteLength),nativePads())
const road=id=>{
  const rows=city.roads.filter(row=>row[0]===id)
  assert.equal(rows.length,1)
  return rows[0]
}
const drive=road(1568657988),avenue=road(860209444)
const entrance=JSON.parse(read('../models/skyline/mundial.plan.json')).design.entrance
const radius=(x,z)=>Math.hypot(x-entrance.xz[0],z-entrance.xz[1])
const mesh=(...roads)=>tileMeshes({roads,buildings:[]},new Set(),ground)[0]
const pavement=mesh(drive)
const position=pavement.geometry.attributes.position
const vertex=i=>[position.getX(i),position.getY(i),position.getZ(i)]
const faces=Array.from({length:position.count/3},(_,i)=>
  [0,1,2].map(j=>vertex(3*i+j)))
const axis=drive[3]
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)
const dot=([x,z],[u,v])=>x*u+z*v
const sub=([x,z],[u,v])=>[x-u,z-v]
const cross=([x,z],[u,v])=>x*v-z*u
const plan=([x,,z])=>[x,z]
const ray=new Raycaster(new Vector3(),new Vector3(0,-1,0))
const height=(surface,[x,z])=>{
  ray.ray.origin.set(x,100,z)
  return ray.intersectObject(surface)[0]?.point.y
}
const near=(a,b,tolerance)=>assert.ok(Math.abs(a-b)<tolerance,`${a} vs ${b}`)

test('driveway faces clear the entire tower, face up and share conforming edges',t=>{
  const [ring]=city.buildings.find(row=>row[0]==='w386567270')[3]
  const start=ring[3],edge=sub(ring[4],start)
  const distance=p=>cross(edge,sub(p,start))/Math.hypot(...edge)
  assert.ok(ring.every(p=>distance(p)<.005))
  let setback=Infinity
  const edges=new Map()
  const key=p=>p.join(',')
  for(const face of faces) {
    const [a,b,c]=face.map(plan)
    assert.ok(cross(sub(b,a),sub(c,a))<0,'finite, nondegenerate upward triangle')
    for(const [x,y,z] of face) {
      const lift=y-ground(x,z),r=radius(x,z)
      assert.ok(lift>=.019&&lift<=.381)
      if(r<=3.5)near(lift,.02,.001)
      else if(r>=10.5)near(lift,.38,.001)
      else near(lift,.02+.36*(r-3.5)/7,.001)
      setback=Math.min(setback,distance([x,z]))
    }
    for(let i=0;i<3;i++) {
      const u=face[i],v=face[(i+1)%3]
      const forward=key(u)<key(v)
      const id=forward?`${key(u)}|${key(v)}`:`${key(v)}|${key(u)}`
      const entry=edges.get(id)??{ends:[key(u),key(v)],directions:[]}
      entry.directions.push(forward)
      edges.set(id,entry)
    }
  }
  assert.ok(setback>=.10 && setback<=.55,`minimum facade setback ${setback}`)
  t.diagnostic(`Minimum setback from display facade: ${setback.toFixed(3)} m`)
  const boundary=new Map()
  for(const {ends:[a,b],directions} of edges.values()) {
    if(directions.length===2) assert.notEqual(...directions)
    else {
      assert.equal(directions.length,1)
      boundary.set(a,[...(boundary.get(a)??[]),b])
      boundary.set(b,[...(boundary.get(b)??[]),a])
    }
  }
  assert.ok(boundary.size>0)
  assert.ok([...boundary.values()].every(neighbors=>neighbors.length===2))
  const startKey=boundary.keys().next().value
  let previous=startKey,current=boundary.get(startKey)[0],count=1
  while(current!==startKey && count<=boundary.size) {
    const next=boundary.get(current).find(p=>p!==previous)
    previous=current
    current=next
    count++
  }
  assert.equal(current,startKey)
  assert.equal(count,boundary.size,'one closed boundary and no internal cracks')
  const rim=[...edges.values()].filter(e=>e.directions.length===1)
    .map(e=>e.ends.map(key=>plan(key.split(',').map(Number))))
  const side=(a,b,p)=>cross(sub(b,a),sub(p,a))
  rim.forEach(([a,b],i)=>{
    for(const [c,d] of rim.slice(i+1)) {
      assert.ok(!(side(a,b,c)*side(a,b,d)<0 && side(c,d,a)*side(c,d,b)<0),
        'boundary edges do not cross')
    }
  })
})

test('actual pavement sections keep the mapped axis and at least 2.75 m of continuous width',t=>{
  for(const p of axis) {
    assert.ok(faces.some(face=>face.some(v=>Math.hypot(...sub(plan(v),p))<.001)))
  }
  let minWidth=Infinity,maxWidth=0
  for(let i=1;i<axis.length;i++) {
    const a=axis[i-1],b=axis[i],d=sub(b,a),length=Math.hypot(...d)
    const along=d.map(v=>v/length),across=[-along[1],along[0]]
    for(let s=.025;s<length;s+=.05) {
      const center=mix(a,b,s/length)
      const sections=faces.flatMap(face=>{
        const points=face.map(v=>sub(plan(v),center))
        const hits=points.flatMap((p,j)=>{
          const q=points[(j+1)%3],u=dot(p,along),v=dot(q,along)
          return (u<=0 && v>0)||(v<=0 && u>0)?[dot(mix(p,q,u/(u-v)),across)]:[]
        })
        return hits.length===2?[hits.sort((u,v)=>u-v)]:[]
      }).sort(([u],[v])=>u-v)
      const spans=[]
      for(const [lo,hi] of sections) {
        const last=spans.at(-1)
        assert.ok(!last || lo>=last[1]-.001,'triangles do not overlap')
        if(last && lo<=last[1]+.001) last[1]=hi
        else spans.push([lo,hi])
      }
      const lane=spans.find(([lo,hi])=>lo<0 && hi>0)
      assert.ok(lane,'continuous paving through the centreline')
      const [lo,hi]=lane
      minWidth=Math.min(minWidth,hi-lo)
      maxWidth=Math.max(maxWidth,hi-lo)
      for(const f of [.05,.5,.95]) {
        const offset=lo+(hi-lo)*f
        const p=center.map((v,k)=>v+offset*across[k])
        const lift=height(pavement,p)-ground(...p)
        assert.ok(lift>.009&&lift<.395,'pavement remains visible')
        if(radius(...p)<1.25)near(lift,.02,.013)
      }
    }
  }
  assert.ok(minWidth>=2.75,`minimum clear width ${minWidth}`)
  assert.ok(maxWidth<4.85,`maximum paved width ${maxWidth}`)
  t.diagnostic(`Minimum sampled clear width: ${minWidth.toFixed(3)} m`)
})

test('the drive returns to grade across the 3.2 m central approach',()=>{
  const [x,z]=entrance.xz,[u,v]=entrance.inwardXZ
  for(let i=-16;i<=16;i++){
    let previous
    for(let j=0;j<=22;j++){
      const p=[x-u*j*.05+v*i*.1,z-v*j*.05-u*i*.1]
      const h=height(pavement,p),level=ground(...p)
      if(h!==undefined)near(h,level+.02,.018)
      if(j===22)assert.ok(Number.isFinite(h),'pavement reaches the door approach')
      const surface=h??level
      if(previous!==undefined)assert.ok(Math.abs(surface-previous)<.04)
      previous=surface
    }
  }
})

test('both mouths join Avenida Balboa and surrounding widths retain their existing handling',()=>{
  const joined=mesh(avenue,drive),main=mesh(avenue)
  for(const [end,inside] of [[axis[0],axis[1]],[axis.at(-1),axis.at(-2)]]) {
    near(height(joined,end),height(main,end),.001)
    assert.ok(height(main,end)>ground(...end)+.38)
    const d=sub(inside,end),length=Math.hypot(...d)
    for(const v of faces.flat().map(plan)) {
      if(Math.abs(dot(sub(v,end),d)/length)<.001) {
        assert.ok(height(main,v)>ground(...v)+.38,'avenue covers the driveway cap')
      }
    }
    let emerged=false
    for(let i=0;i<=100;i++) {
      const p=mix(end,inside,i/100)
      const base=height(main,p),branch=height(pavement,p)
      if(base===undefined) emerged=true
      near(height(joined,p),Math.max(base??-Infinity,branch??-Infinity),.001)
      const lift=height(joined,p)-ground(...p)
      if(base!==undefined||radius(...p)>=10.5)assert.ok(lift>.35)
      else assert.ok(lift>.29)
    }
    assert.ok(emerged,'driveway must exit the avenue surface')
  }

  const widths=[]
  const batch={tint(){},street(points,width){widths.push(width)}}
  assert.equal(blockStreet(batch,avenue[0],avenue[3],avenue[1],.47,ground),true)
  assert.deepEqual(widths.slice(0,2),[12.8,10])
  for(const id of [28878128,561329247,561329248]) {
    const [,width,,points]=road(id)
    assert.equal(blockStreet(batch,id,points,width,.32+width*.015,ground),false)
  }
})
