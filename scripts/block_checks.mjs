// Reusable checks for editable buildings in a single Calidonia display tile.
// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {cutTerrain} from '../src/centenario.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import * as T from 'three'
import {at,close,within,shapeStats,plotHeights} from './model_checks.mjs'

const read=f=>JSON.parse(readFileSync(f))
const bytes=f=>{const b=readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
export async function loadBlock(audit,ids) {
  const district=read('models/skyline/'+audit+'-audit.json')
  const {buildings}=read('public/city/'+district.tile+'.json')
  const all=nativeSites()
  const raw=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
  const ground=cutTerrain(raw,[])
  const far=read('models/far.json')
  const sites={}
  for(const id of ids) {
    const m=all.find(s=>s.id===id)
    assert.ok(m,'Missing model '+id)
    const near=await loadSite(m,bytes(m.url))
    const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),near]
    for(const o of levels) {
      o.position.set(m.x,m.groundM,m.z)
      o.updateMatrixWorld(true)
    }
    const plan=read('models/skyline/'+id+'.plan.json')
    sites[id]={...m,levels,plan,records:read('models/skyline/'+id+'.sources.json')}
  }
  return {district,buildings,all,ground,sites}
}

const xyz=new T.Vector3()
function vertices(o,fn) {
  o.traverse(obj=>{
    if(!obj.isMesh)return
    const pos=obj.geometry.attributes.position
    for(let i=0;i<pos.count;i++)fn(xyz.fromBufferAttribute(pos,i).applyMatrix4(obj.matrixWorld))
  })
}

// Keep samples well inside projected rings, away from balcony edges and reveals.
export function signedClearance(x,z,ring) {
  let inside=false,dist=Infinity
  for(let i=1;i<ring.length;i++) {
    const [a,b]=ring[i-1],[c,d]=ring[i],dx=c-a,dz=d-b
    const t=Math.max(0,Math.min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
    dist=Math.min(dist,Math.hypot(x-a-t*dx,z-b-t*dz))
    if((b>z)!==(d>z)&&x<a+dx*(z-b)/dz)inside=!inside
  }
  return inside?dist:-dist
}

export function checkApproach(site,ground,lod) {
  const e=site.plan.design.entrance
  const p=t=>e.xz.map((v,i)=>v+e.inwardXZ[i]*e.doorDepthM*t)
  close(Math.hypot(...e.inwardXZ),1,.0001)
  // The first probe falls 5% of the way to the door. Limit its
  // rise above local grade to 4.5 cm, allowing for centimetre rounding.
  let prev
  for(let i=1;i<=19;i++) {
    const [x,z]=p(i/20)
    const floor=at(site.levels[lod],x,z,e.landingM+.5)
    assert.ok(floor>=ground(x,z) && floor<=e.landingM+.006)
    if(i===1)assert.ok(floor-ground(x,z)<.045)
    else assert.ok(Math.abs(floor-prev)<.016)
    prev=floor
  }
  close(prev,e.landingM,.006)
}

// Project the mesh onto the normal of a finite segment. Clip every edge to
// the segment's span to account for sloping sides crossing either end.
export function edgeClearance(o,a,b,sign){
  const dx=b[0]-a[0],dz=b[1]-a[1],length=Math.hypot(dx,dz)
  assert.ok(length>0)
  let edge=Infinity
  const v=new T.Vector3()
  o.traverse(c=>{
    if(!c.isMesh)return
    const {index,attributes:{position}}=c.geometry
    const vertex=i=>{
      v.fromBufferAttribute(position,index?index.getX(i):i).applyMatrix4(c.matrixWorld)
      const offset=sign*((v.x-a[0])*dz-(v.z-a[1])*dx)/length
      const station=((v.x-a[0])*dx+(v.z-a[1])*dz)/length
      return [station,offset]
    }
    for(let i=0;i<(index?.count??position.count);i+=3){
      const tri=[vertex(i),vertex(i+1),vertex(i+2)]
      for(let j=0;j<3;j++){
        const [s,d]=tri[j],[u,f]=tri[(j+1)%3]
        if(s>=0&&s<=length)edge=Math.min(edge,d)
        for(const end of [0,length]){
          if((s-end)*(u-end)<0)edge=Math.min(edge,d+(f-d)*(end-s)/(u-s))
        }
      }
    }
  })
  assert.ok(Number.isFinite(edge))
  return edge
}

// Named ways or single-outer relations with dedicated plans and OSM source records.
export function checkOutlines({sites,buildings,all,district},owners,roofShapes={}){
  for(const [id,[main,count,parts,outer]] of Object.entries(owners)){
    const m=sites[id],{plan}=m
    const objects={...district.ways,...district.relations}
    const tags=objects[main].tags
    assert.equal(m.name,plan.title)
    assert.equal(m.name,tags.name)
    assert.equal(plan.package,'C1')
    assert.equal(plan.baseFeature,main)
    assert.deepEqual(m.replaces,[main])
    assert.deepEqual(m.coveredParts??[],parts)
    assert.equal(buildings.filter(([w])=>w===main).length,1)
    assert.equal(m.heightBasis,'Model estimate')
    assert.equal(plan.design.levels,count)
    assert.equal(tags['building:levels'],count===null?undefined:String(count))
    assert.ok(m.records.some(r=>r.sha256===district.source.sha256))
    assert.deepEqual(new Set(Object.keys(plan.features)),new Set([main,...parts,...(outer?[outer]:[])]))
    for(const [key,f] of Object.entries(plan.features)){
      const owned=all.filter(s=>s.replaces.includes(key)||s.coveredParts?.includes(key))
      // A relation's outer is a geometry record, never a second replacement.
      assert.equal(owned.length,key===outer?0:1)
      const r=objects[key]
      assert.equal(r.tags.height,undefined)
      assert.equal(f.t['roof:shape'],r.tags['roof:shape'])
      if(Object.hasOwn(roofShapes,key))assert.equal(r.tags['roof:shape'],roofShapes[key])
      else assert.ok([undefined,'flat'].includes(r.tags['roof:shape']))
      assert.equal(f.t['building:levels'],r.tags['building:levels'])
      assert.equal(f.v,r.version)
      assert.equal(f.date,r.timestamp_utc.slice(0,10))
      assert.equal(f.url,r.history_url)
      assert.ok(m.sources.includes(f.url))
      assert.ok(m.records.some(record=>record.url===f.url&&record.license==='ODbL-1.0'))
      if(key===main&&outer){
        assert.equal(plan.outerFeature,outer)
        assert.deepEqual(f.members,r.members)
        assert.deepEqual(r.members,[[outer,'outer']])
        continue
      }
      assert.deepEqual(f.nodes.map(n=>'n'+n),r.nodes)
      assert.equal(f.p.length,r.vertices_xz_m.length)
      f.p.forEach((p,i)=>p.forEach((v,j)=>close(v,r.vertices_xz_m[i][j],.000051)))
    }
  }
}

// Probe the last five percent as well as the ramp checked by checkApproach.
export function checkLanding(m,ground,main){
  const {id,plan:{design:d,features,terrain}}=m
  const grid=read('public/relief/grid.json')
  test(id+' | the landing continues to the exact door plane in all three tiers',()=>{
    const e=d.entrance
    close(signedClearance(...e.xz,features[main].p),0,.0001)
    for(const o of m.levels)for(const t of [.975,.99,1]){
      const [x,z]=e.xz.map((v,i)=>v+e.inwardXZ[i]*e.doorDepthM*t)
      close(at(o,x,z,e.landingM+.5),e.landingM,.006)
    }
  })
  test(id+' | the lowest and highest points on the footprint use the displayed terrain',()=>{
    assert.equal(m.heightM,d.heightM)
    assert.deepEqual(m.plan.base,[m.x,m.z])
    assert.equal(m.groundM,d.groundM)
    assert.equal(terrain.gridSha256,grid.sha256)
    assert.equal(terrain.license,grid.license)
    assert.equal(terrain.credit,grid.credit)
    const [lo,hi]=plotHeights(features[main].p,ground)
    close(lo-m.groundM,d.baseBelowMinimumM,.00001)
    assert.equal(Math.ceil((hi-m.groundM)*100)/100,d.foundationDepthM)
    assert.equal(m.foundationDepthM,d.foundationDepthM)
    assert.ok(d.entrance.estimated&&d.entrance.landingM>=ground(...d.entrance.xz))
  })
}

// Use plan way IDs here, even for buildings assembled from OSM relations.
// Roof samples skip perimeter trim and the open space of courtyards.
// A stepped building can have several separate low roofs. Its caller
// supplies a probe for each part when one podium height is insufficient.
export function checkTiers(id,site,ground,main,tower,holes=[],checkParts=null) {
  const {plan,levels,groundM}=site
  const ring=plan.features[main].p,d=plan.design
  // When OSM supplies only the lower wing, the upper shape is estimated.
  const shaft=Array.isArray(tower)?tower:(tower?plan.features[tower].p:ring)
  for(const [lod,name] of ['far','mid','near'].entries()) {
    test(id+' '+name+' | the estimated door has a continuous approach inside its outline',()=>{
      checkApproach(site,ground,lod)
    })
    test(id+' '+name+' | rays reach the tower roof or the exposed podium at the correct height',()=>{
      const o=levels[lod]
      if(checkParts)return checkParts(o,site)
      let top=0,base=0
      const xs=ring.map(p=>p[0]),zs=ring.map(p=>p[1])
      for(let x=Math.min(...xs);x<Math.max(...xs);x+=2.5)for(let z=Math.min(...zs);z<Math.max(...zs);z+=2.5){
        if(holes.some(r=>signedClearance(x,z,r)>-.75))continue
        if(signedClearance(x,z,ring)<.75)continue
        const side=signedClearance(x,z,shaft)
        if(Math.abs(side)<.75)continue
        const h=at(o,x,z)-groundM
        if(side>0){
          // The top of the service screen may be up to 3 m above the roof slab.
          assert.ok(h>=d.heightM-3.01 && h<=d.heightM+.01,[id,x,z,h].join(' '))
          top++
        }else{
          close(h,d.podiumHeightM,.006)
          base++
        }
      }
      assert.ok(top>=20,id+' roof samples '+top)
      if(tower)assert.ok(base>=20,id+' base samples '+base)
      else assert.equal(base,0)
    })
    test(id+' '+name+' | the base, upper floors and roof observe the mapped footprint',()=>{
      const o=levels[lod]
      const n=shapeStats(o,ring,id,lod)
      assert.ok(n>0 && n<=[5500,11000,23000][lod])
      let low=Infinity,high=-Infinity,upper=0
      vertices(o,p=>{
        const h=p.y-groundM
        low=Math.min(h,low)
        high=Math.max(h,high)
        if(h>d.podiumHeightM+.01) {
          assert.ok(within(p.x,p.z,shaft,lod===2?.00001:.00708),id+' outside upper part at '+p.toArray())
          upper++
        }
      })
      assert.ok(upper>100)
      close(low,0,.006)
      close(high,d.heightM,.006)
    })
  }
}
