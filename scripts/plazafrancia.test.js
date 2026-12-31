// Original checks, CC0 1.0.
// Geographic inputs © OpenStreetMap contributors, ODbL 1.0,
// Geofabrik Panama 2026-12-26, pinned in SOURCES.md.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import * as T from 'three'
import {loadSite,nativeSites,silhouette} from '../src/native.js'
import {makeTerrain} from '../src/relief.js'

const file=name=>readFileSync(new URL('../'+name,import.meta.url))
const read=name=>JSON.parse(file(name))
const bytes=name=>new Uint8Array(file(name)).buffer
const plan=read('models/casco/plazafrancia.plan.json')
const {levels,floor,busts}=plan
const site=nativeSites().find(s=>s.id==='plazafrancia')
const near=await loadSite(site,bytes(site.export))
const mid=silhouette(read('public/plazafrancia-mid.json'))
const far=silhouette(read('models/far.json').plazafrancia)
for(const object of [near,mid,far]) {
  object.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
  object.updateMatrixWorld(true)
}
const cast=(object,from,to)=>new T.Raycaster(new T.Vector3(...from),new T.Vector3(...to).normalize()).intersectObject(object)[0]
// Plan pairs are east, north. The viewer uses X east and Z south.
const top=(object,[e,n])=>cast(object,[e,30,-n],[0,-1,0])?.point.y
const close=(a,b,gap,label)=>assert.ok(Math.abs(a-b)<=gap,`${label}: ${a} is not within ${gap} of ${b}`)
const turn=(bearing,r)=>[r*Math.sin(bearing*Math.PI/180),r*Math.cos(bearing*Math.PI/180)]

test('obelisk and pedestals stand on their mapped points',()=>{
  close(site.x,plan.origin.x,.001,'x')
  close(site.z,plan.origin.z,.001,'z')
  assert.equal(site.featureRef,plan.origin.node)
  assert.deepEqual([site.replaces,site.suppressedRoads],[[],[]])
  // The shaft itself stands on the origin, not only its registry entry.
  for(const object of [near,mid,far])for(const p of [[.45,0],[-.45,0],[0,.45],[0,-.45]])
    assert.ok(top(object,p)>12,'shaft at '+p)
  for(const [name,b] of Object.entries(busts)) {
    const node=read('models/casco/plazafrancia.sources.json').find(r=>r.url.includes('/node/'+b.node.slice(1)+'/'))
    assert.ok(node?.url.endsWith('/history/'+b.version),name)
    const height=(b.tall?plan.tallPedestal:plan.pedestal).height+plan.marker.height
    for(const object of [near,mid,far]) {
      const y=top(object,b.en)
      assert.ok(y>levels.band+height-.2&&y<levels.band+height+.15,name+' '+y)
      // Nothing else rises beside the pedestal.
      const [e,n]=turn(b.bearing+90,.75)
      assert.ok(top(object,[b.en[0]+e,b.en[1]+n])<levels.band+.05,name+' clear side')
    }
  }
})

test('every detail level keeps the full height and grows in detail',()=>{
  let count=0
  near.traverse(o=>{if(o.isMesh)count+=o.geometry.index.count/3})
  const totals=[far,mid].map(m=>m.geometry.attributes.position.count/3)
  assert.ok(totals[0]<totals[1]&&totals[1]<count,[...totals,count].join(' < '))
  for(const object of [near,mid,far]) {
    const box=new T.Box3().setFromObject(object)
    close(box.min.y,0,.006,'foot')
    close(box.max.y,levels.top,.006,'top')
  }
  close(site.heightM,levels.top,.001,'registered height')
})

test('the raised floor covers the mapped footway where it crosses',()=>{
  const road=read('public/city/-1_1.json').roads.find(([id])=>id===696174774)
  const [,width,,points]=road
  // Same lift the viewer applies to an ordinary mapped way.
  const lift=.32+width*.015
  const inside=(e,n)=>Math.hypot(e-floor.inner.centre[0],n-floor.inner.centre[1])<floor.inner.radius
  let samples=0
  for(let i=1;i<points.length;i++) {
    const [x,z]=points[i-1],[u,v]=points[i],length=Math.hypot(u-x,v-z)
    for(let d=0;d<length;d+=.25) for(const side of [-1,-.5,0,.5,1]) {
      const s=side*width/2
      const e=x+(u-x)*d/length-s*(v-z)/length-site.x
      const n=site.z-(z+(v-z)*d/length+s*(u-x)/length)
      if(!inside(e,n))continue
      samples++
      for(const object of [near,mid,far])assert.ok(top(object,[e,n])>lift+.02,`path shows at ${e.toFixed(2)}, ${n.toFixed(2)}`)
    }
  }
  assert.ok(samples>200,'path samples '+samples)
})

test('a low brick strip slopes away from the kerb and stays under the path',()=>{
  const {centre:[e,n],radius}=floor.outer,{width,high}=floor.verge
  assert.ok(high<.35,'below the path, drawn at 0.35 m')
  for(const object of [near,mid,far]) {
    close(top(object,[e,n+radius+width/2]),high/2,.03,'middle of the strip')
    assert.equal(top(object,[e,n+radius+width+.3]),undefined,'beyond the strip')
  }
})

test('the floor stops short of the mapped wall and leaves the court open',()=>{
  const wall=floor.wall.en
  // Just outside the wall's inner edge there is no floor.
  for(let i=1;i<wall.length;i++) {
    const [a,b]=wall[i-1],[c,d]=wall[i],length=Math.hypot(c-a,d-b)
    const m=[(a+c)/2,(b+d)/2],out=[(b-d)/length,(c-a)/length]
    const side=Math.hypot(m[0]+out[0]-floor.inner.centre[0],m[1]+out[1]-floor.inner.centre[1])>
      Math.hypot(m[0]-floor.inner.centre[0],m[1]-floor.inner.centre[1])?1:-1
    assert.equal(top(near,[m[0]+side*out[0]*.06,m[1]+side*out[1]*.06]),undefined,'floor inside the wall '+i)
    close(top(near,[m[0]-side*out[0]*.3,m[1]-side*out[1]*.3]),levels.band,.05,'strip by the wall '+i)
  }
  for(const bearing of [-120,-60,0,60,120]) {
    const [e,n]=turn(bearing,4.1)
    if(Math.hypot(e-floor.inner.centre[0],n-floor.inner.centre[1])>floor.inner.radius-.35)continue
    close(top(near,[e,n]),levels.sunken,.03,'court '+bearing)
  }
  close(top(near,turn(45,2.75)),levels.platform,.03,'platform')
})

test('the project ground stays level under the whole scene',()=>{
  const ground=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'))
  const box=new T.Box3().setFromObject(near)
  for(let x=box.min.x;x<=box.max.x;x+=.5)for(let z=box.min.z;z<=box.max.z;z+=.5)
    close(ground(site.x+x,site.z+z),site.groundM,.001,'ground')
})

test('the three cameras point at the monument',()=>{
  const main=file('src/main.js').toString()
  for(const id of ['H3-plazafrancia','street-plazafrancia','street-plazafrancia-detail']) {
    const row=main.match(new RegExp(`\\['${id}','[^']+',(-?[\\d.]+),(-?[\\d.]+),`))
    assert.ok(row&&Math.hypot(row[1]-site.x,row[2]-site.z)<12,id)
  }
  // Street views open at eye level only when both lists know them.
  assert.match(main,/const balboaStreet=[^\n]*\|plazafrancia\)/)
  assert.match(main,/const pavementViews=new Set\(fieldViews\./)
})
