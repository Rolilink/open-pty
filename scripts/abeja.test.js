// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Vector3,Raycaster,DoubleSide,MeshBasicMaterial} from 'three'
import {tileMeshes} from '../src/geometry.js'

const read=f=>JSON.parse(readFileSync(f))
const ref='w913235074'
const site=read('public/streets/-1_0.json')[ref]
const {ground}=site
const tile=read('public/city/-1_0.json')
const base=tile.buildings.find(([k])=>k===ref)
const ring=base[3][0]
const [,building]=tileMeshes({buildings:[base],roads:[],centro:{[ref]:site}},new Set())
building.material=new MeshBasicMaterial({side:DoubleSide})
building.updateMatrixWorld(true)

function wall(a,b){
  const [x,z]=ring[a], [u,v]=ring[b]
  const length=Math.hypot(u-x,v-z),dx=(u-x)/length,dz=(v-z)/length
  return (t,y,start=1)=>{
    const position=new Vector3(x+dx*t+dz*start,ground+y,z+dz*t-dx*start)
    const ray=new Raycaster(position,new Vector3(-dz,0,dx),0,start+9)
    return ray.intersectObject(building).map(p=>p.distance-start)
  }
}

test('La Abeja keeps its five-level OSM parent and the approach, columns and west portal references',()=>{
  const s=read('models/streets.json')
  const photo=read('evidence/streets/abeja.json').photos
  assert.equal(site.levels,5)
  assert.equal(s.sites[ref].version,2)
  assert.equal(s.sites[ref].peak,16)
  assert.equal(s.survey[ref].status,'street')
  assert.deepEqual(site.groups[0].slice(0,5),[ref,16,'levels',0,5])
  assert.equal(building.userData.records.length,1)
  assert.ok(photo.length>=6)
  assert.ok(photo.every(p=>p.verified&&p.title.startsWith('File:Mapillary')&&p.appliesTo.includes(ref)))
  assert.equal(new Set(photo.map(r=>r.sha256)).size,photo.length)
})

test('the west arch has a deep opening, a curved soffit and a separate set of doors',()=>{
  const hit=wall(10,9)
  assert.ok(hit(31.8,2.15)[0]>2.88,'infilled portico')
  assert.ok(hit(31.8,7)[0]>2.88,'shallow head')
  assert.ok(hit(31.8,8.15)[0]<.16,'missing spandrel')
  assert.ok(hit(35.43,7)[0]<.16,'no curve')
  assert.ok(hit(36.48,2)[0]<.16,'no pier')
  assert.ok(hit(31.8,3.96)[0]>1.25&&hit(31.8,3.96)[0]<1.62,'canopy')
})

test('the colonnade is recessed and the east glazing bends behind the colored slab bands',()=>{
  const street=wall(10,9)
  assert.ok(street(5.63,6.57)[0]>2.86,'setback')
  assert.ok(street(7.78,6.57)[0]<.57,'round pillar')
  assert.ok(street(7.78,7.02)[0]<.33,'blue collar')
  assert.ok(street(5.63,13.7)[0]<.39,'top overhang')
  const east=wall(14,13)
  assert.ok(east(32.64,10.72)[0]-east(20,10.72)[0]>1.82,'flat glass')
  for(const t of [20.84,32.24,42.06]){
    const wall=east(t,10.1)[0],lip=east(t,9.37)[0]
    assert.ok(wall-lip>.24,[t,wall,lip])
  }
})

test('the fence, verge and wall returns leave the mapped carriageway clear',()=>{
  const [,width,,path]=tile.roads.find(([k])=>String(k)==='1422723353')
  let gap=Infinity
  const points=site.vertices.map(([x,z])=>[site.center[0]+x/100,site.center[1]+z/100])
  for(let i=1;i<path.length;i++){
    const [x,z]=path[i-1],[a,b]=path[i],u=a-x,v=b-z
    if(u*u+v*v<.00001)continue
    for(const [p,q] of points){
      const t=Math.min(1,Math.max(0,((p-x)*u+(q-z)*v)/(u*u+v*v)))
      gap=Math.min(gap,Math.hypot(p-x-t*u,q-z-t*v)-width/2)
    }
  }
  assert.ok(Number.isFinite(gap)&&gap>4.75,'nearest road edge '+gap)
})
