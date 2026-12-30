// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Raycaster,Vector3} from 'three'
import {hotel,hiltonPoint,frontageStops,frontageGroves,plantingStations} from '../src/balboa_frontage.js'
import {tileMeshes} from '../src/geometry.js'
import {signedClearance} from './block_checks.mjs'

test('Balboa from east to west has Hilton between BICSA and Waters, then YOO',()=>{
  const data=JSON.parse(readFileSync('public/city/-1_-1.json'))
  const sites=JSON.parse(readFileSync('models/native.json'))
  const pos=id=>sites.find(x=>x.id===id).x
  const [x,z]=hiltonPoint
  assert.ok(pos('bicsa68')>x && x>pos('waters') && pos('waters')>pos('yoo'))
  const ring=data.buildings.find(r=>r[0]===hotel)[3][0]
  assert.ok(signedClearance(x,z,[...ring,ring[0]])>0)
  const meshes=tileMeshes(data,new Set(sites.flatMap(r=>r.replaces)),()=>5)
  for(const [a,b,z] of frontageStops){
    const ray=new Raycaster(new Vector3((a+b)/2,6.7,z+1),new Vector3(0,0,-1),0,2)
    assert.ok(ray.intersectObjects(meshes,true).length,'no street-level closure at '+a)
  }
})

test('The estimated Princesa podium link closes the frontage and has solid soffits only below the towers',()=>{
  const data=JSON.parse(readFileSync('public/city/-1_-1.json'))
  const ref='w146804082'
  const ring=data.buildings.find(r=>r[0]===ref)[3][0]
  const [a,b]=ring.slice(1,3)
  const axis=new Vector3(b[0]-a[0],0,b[1]-a[1]).normalize()
  const inward=new Vector3(axis.z,0,-axis.x)
  const from=(s,d,h)=>new Vector3(a[0],4.98+h,a[1]).addScaledVector(axis,s).addScaledVector(inward,d)
  const [site]=tileMeshes(data,new Set([ref]),()=>5.1)
  for(const s of [27.85,29.71,31.2,32.99,34.87]){
    assert.ok(new Raycaster(from(s,-1,1.65),inward,0,3.62).intersectObject(site).length)
    assert.equal(new Raycaster(from(s,-1,19.25),inward,0,12).intersectObject(site).length,0)
    for(let i=1;i<5;i++){
      const h=4.75+3.15*i
      const ray=new Raycaster(from(s,1.24,h-1.58),new Vector3(0,1,0),0,1)
      const [hit]=ray.intersectObject(site)
      assert.ok(hit && Math.abs(hit.distance-.844)<.015,'missing underside at '+[s,h])
    }
  }
})

test('The raised hotel connection spans the short gap and leaves the road to Villa del Mar free',()=>{
  const data=JSON.parse(readFileSync('public/city/-1_-1.json'))
  const ids=['w146803176','w146803177']
  const [site]=tileMeshes(data,new Set(ids),()=>5.62)
  const sight=(x,z,y)=>new Raycaster(new Vector3(x,y,z),new Vector3(0,0,-1),0,9)
  for(const h of [7.62,10.36,16.5,24.8]){
    assert.ok(sight(-606.97,-634,h).intersectObject(site).length,'unfilled portal at '+h)
  }
  assert.equal(sight(-606.97,-634,28).intersectObject(site).length,0)
  const [solo]=tileMeshes(data,new Set(ids.slice(0,1)),()=>5.62)
  assert.equal(sight(-606.97,-634,13).intersectObject(solo).length,0)
  const street=data.roads.find(([id])=>id===251418151)
  assert.ok(street)
  const a=street[3].reduce((p,q)=>Math.abs(q[1]+654)<Math.abs(p[1]+654)?q:p)
  assert.equal(new Raycaster(new Vector3(a[0],8,a[1]),new Vector3(0,1,0),0,18).intersectObject(site).length,0)
})

// Test the actual district layer, including terrain. Keep the portals and
// drives clear in front of the estimated recessed party screens.
test('The four Balboa seams close to the podium line and leave two frontage drives usable',()=>{
  const data=JSON.parse(readFileSync('public/city/-1_-1.json'))
  const sites=JSON.parse(readFileSync('models/native.json'))
  const [site]=tileMeshes(data,new Set(sites.flatMap(r=>r.replaces)),()=>5.1)
  for(const [i,[a,b,z]] of frontageStops.entries()){
    for(const p of [.23,.51,.8]){
      const x=a+(b-a)*p
      const hit=h=>new Raycaster(new Vector3(x,5.1+h,z+1),new Vector3(0,0,-1),0,2).intersectObject(site).length
      assert.ok(hit(1.73)&&hit(12.25),'open seam '+i+' at '+p)
      assert.equal(hit(43),0)
    }
  }
  for(const id of [793806352,1211499197]){
    const path=data.roads.find(([ref])=>ref===id)[3]
    for(let i=1;i<path.length;i++)for(let j=0;j<=8;j++){
      const [x,z]=path[i-1].map((v,k)=>v+(path[i][k]-v)*j/8)
      const ray=new Raycaster(new Vector3(x,5.72,z),new Vector3(0,1,0),0,3.28)
      assert.equal(ray.intersectObject(site).length,0,'obstructed driveway '+[id,x,z])
    }
  }
})

// At YOO the wraps are single chamfered slabs. Sampling rectangular
// underside triangles alone misses the actual distance to the glazing.
test('YOO keeps a projecting balcony and an open, roofed entrance at both inspection distances',async()=>{
  const {nativeSites,loadSite,silhouette}=await import('../src/native.js')
  const m=nativeSites().find(r=>r.id==='yoo')
  const theta=11.077244697*Math.PI/180
  const front=new Vector3(Math.sin(theta),0,Math.cos(theta))
  const edge=new Vector3(front.z,0,-front.x)
  const origin=(x,s,y)=>new Vector3(m.x,m.groundM+y,m.z).addScaledVector(front,s).addScaledVector(edge,x)
  const read=path=>JSON.parse(readFileSync(path))
  const records=read('models/casco/yoo.sources.json').filter(r=>r.title.includes('Mapillary'))
  assert.equal(records.length,14)
  for(const r of records){
    assert.equal(r.creator,'edward')
    assert.equal(r.license,'CC-BY-SA-4.0')
    assert.ok(m.sources.includes(r.url)&&r.verified&&/oldid=\d+/.test(r.url))
    assert.match(r.sha1,/^[a-f0-9]{40}$/)
  }
  for(const mesh of [silhouette(read('public/yoo-mid.json')),await loadSite(m,Uint8Array.from(readFileSync(m.url)).buffer)]){
    mesh.position.set(m.x,m.groundM,m.z)
    mesh.updateMatrixWorld(true)
    const depth=(x,h)=>new Raycaster(origin(x,48,h),front.clone().negate()).intersectObject(mesh,true)[0].distance
    assert.ok(depth(0,3.5)-depth(-18,3.5)>6.8,'deep central opening')
    const under=(x,s,h)=>new Raycaster(origin(x,s,h),new Vector3(0,1,0)).intersectObject(mesh,true)[0].distance
    assert.ok(Math.abs(under(0,44,8)-5.16)<.02,'gray lintel underside')
    assert.ok(Math.abs(under(-8,43,18)-2.59)<.02,'projecting panels')
    for(const x of [-11.1,9.94]){
      const projection=depth(x,92.09)-depth(x,90.14)
      assert.ok(projection>2.27&&projection<2.66,'recess behind bay balcony '+projection)
    }
  }
})

test('Estimated roadside trees and their low companions clear every mapped lane',()=>{
  const {roads}=JSON.parse(readFileSync('public/city/-1_-1.json'))
  assert.ok(frontageGroves.length>=10)
  for(const [x,z] of frontageGroves){
    for(const [,width,,points] of roads)for(let i=1;i<points.length;i++){
      const [a,b]=points[i-1],[c,d]=points[i],dx=c-a,dz=d-b
      const length2=dx*dx+dz*dz
      if(length2<1e-8)continue
      for(const [px,pz] of plantingStations(x,z)){
        const t=Math.max(0,Math.min(1,((px-a)*dx+(pz-b)*dz)/length2))
        const gap=Math.hypot(px-a-t*dx,pz-b-t*dz)-width/2
        assert.ok(gap>.34,'tree base crosses road at '+[px,pz,gap])
      }
    }
  }
})

test('the Blender entrance recesses the glazing and steps the gold strips behind the pale slab edges',()=>{
  const read=p=>JSON.parse(readFileSync(p))
  const data=read('public/city/-1_-1.json')
  const plan=read('models/frontages/hilton.json')
  const mesh=data.hotelFrontage=read('public/frontages/hilton.json')
  assert.equal(mesh.ref,hotel)
  assert.deepEqual(plan.hotelPoint,hiltonPoint)
  const faces=data.buildings.find(b=>b[0]===hotel)[3][0]
  const [[x,z],[u,v]]=faces
  const w=Math.hypot(u-x,v-z),dx=(u-x)/w,dz=(v-z)/w
  const point=(s,d,h)=>new Vector3(x+dx*s+dz*d,5+h,z+dz*s-dx*d)
  const groups=new Map(mesh.groups.map(([color,vertices,indices])=>[color,{vertices,indices}]))
  assert(groups.size>10)
  const glb=readFileSync('models/frontages/hilton.glb')
  assert.equal(glb.toString('ascii',0,4),'glTF')
  const meta=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)))
  const triangles=meta.meshes.flatMap(m=>m.primitives).reduce((n,p)=>n+meta.accessors[p.indices].count/3,0)
  assert.equal(triangles,mesh.groups.reduce((n,g)=>n+g[2].length/3,0))
  assert(meta.asset.copyright.includes('OpenStreetMap'))
  assert(!meta.images?.length&&!meta.textures?.length)
  for(const {vertices,indices} of groups.values()){
    assert.equal(indices.length%3,0)
    assert.equal(vertices.length%3,0)
    assert(indices.every(i=>Number.isInteger(i)&&i>=0&&3*i<vertices.length))
    for(let i=0;i<vertices.length;i+=3){
      const p=point(vertices[i]/100,vertices[i+1]/100,vertices[i+2]/100)
      assert(signedClearance(p.x,p.z,[...faces,faces[0]])>-.001)
      assert(p.y<45&&p.y>4)
    }
  }
  const sites=read('models/native.json')
  const meshes=tileMeshes(data,new Set(sites.flatMap(r=>r.replaces)),()=>5)
  const part=meshes.find(m=>m.userData.records?.some(b=>b.hotelPoint))
  assert(part)
  const ray=new Raycaster()
  function depth(h){
    ray.set(point(11.74,-2,h),new Vector3(dz,0,-dx))
    const [hit]=ray.intersectObject(part)
    assert.equal(part.userData.records.find(b=>b.end>hit.faceIndex).ref,hotel)
    return hit.distance-2
  }
  assert(depth(2.24)-depth(4.46)>1.29,'canopy over entrance')
  assert(depth(20.21)-depth(19.42)>.39,'gold behind slab edge')
  assert(depth(21.73)-depth(20.21)>.14,'graphite behind gold')
})
