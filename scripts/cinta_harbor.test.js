import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite} from '../src/native.js'

const read=file=>JSON.parse(readFileSync(file))
const plan=read('models/skyline/cinta_water.plan.json')
const {regions,features,sea}=plan
const club=regions.clubdeyates,port=regions.puertofiscal
const fleet=[...club.berths,...port.berths]
const sites=nativeSites()
const near={}
for(const id of Object.keys(regions)) {
  const m=sites.find(s=>s.id===id),b=readFileSync(m.url)
  const o=await loadSite(m,b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength))
  o.position.set(m.x,m.groundM,m.z)
  o.updateMatrixWorld(true)
  o.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
  near[id]=o
}
const heights=(id,[x,z])=>new T.Raycaster(new T.Vector3(x,30,z),new T.Vector3(0,-1,0))
  .intersectObject(near[id]).map(hit=>hit.point.y)
const dot=([x,y],[u,v])=>x*u+y*v
const side=([x,z])=>[-z,x]
const halfWidth=(b,u)=>(b.length*Math.abs(dot(b.u,u))+b.beam*Math.abs(dot(side(b.u),u)))/2
const apart=(a,b)=>[a.u,b.u,side(a.u),side(b.u)].some(axis=>
  Math.abs(dot([a.p[0]-b.p[0],a.p[1]-b.p[1]],axis))>halfWidth(a,axis)+halfWidth(b,axis))
const line=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)

test('two harbor scenes own the right footprints and the two elevated market walks',()=>{
  assert.equal(plan.pin,read('public/city/manifest.json').sha256)
  assert.equal(sea,-1.4)
  assert.equal(club.refs.filter(k=>features[k].tags.man_made==='pier').length,16)
  assert.equal(features.w146827049.tags['building:levels'],'2')
  assert.equal(features.w1294996030.tags.height,'3')
  assert.deepEqual(port.replaces,['w1294996030','w146827049','w1294996029','w1315437690'])
  for(const k of port.replaces)assert.deepEqual(sites.filter(s=>s.replaces.includes(k)).map(s=>s.id),['puertofiscal'])
  for(const k of [695719448,1315437692]) {
    assert.deepEqual(sites.filter(s=>s.suppressedRoads?.includes(k)).map(s=>s.id),['puertofiscal'])
    const [a,b]=features['w'+k].points
    const deck=heights('puertofiscal',line(a,b,.49))
    assert.ok(deck.some(y=>y>9.54&&y<11.34),String(deck))
  }
  for(const [id,r] of Object.entries(regions)) {
    const register=read('models/skyline/'+id+'.sources.json')
    for(const key of r.refs)assert.ok(register.some(s=>s.url.endsWith('/'+key.slice(1)+'/history/'+features[key].v)),key)
    const pictures=register.filter(s=>s.url.startsWith('https://commons.wikimedia.org/'))
    assert.ok(pictures.length>=4 && pictures.every(s=>s.verified && s.sha1 && s.sha256))
  }
})

test('78 separate illustrative moorings have clear envelopes and real hulls crossing sea level',()=>{
  assert.equal(club.berths.length,41)
  assert.equal(port.berths.length,37)
  assert.equal(port.berths.filter(b=>b.type==='panga').length,23)
  for(const [id,r] of Object.entries(regions))for(const b of r.berths) {
    assert.ok(b.clearance>=.52 && b.length>b.beam*(id==='clubdeyates'?3:2.5) && Math.abs(dot(b.u,b.u)-1)<.00001)
    for(const other of fleet) if(other!==b)assert.ok(apart(b,other))
    const h=heights(id,b.p)
    assert.ok(h.some(y=>y<sea)&&h.some(y=>y>sea),id+' '+b.p+' '+h)
    if(id==='clubdeyates')assert.ok(h[0]>sea+2.1)
    if(b.type==='panga')assert.ok(h[0]<sea+1)
  }
})

test('port canopy is open above its deck and the blue market ridge rises above the wings',()=>{
  const h=heights('puertofiscal',[-1732,1256.5])
  assert.ok(h.some(y=>Math.abs(y-.945)<.003)&&h.some(y=>Math.abs(y-3.945)<.003),String(h))
  assert.equal(h.filter(y=>y>1&&y<3.1).length,0)
  const ring=features.w146827049.points
  const width=line(ring[1],ring[4],.35),back=line(ring[7],ring[5],.35)
  const high=t=>heights('puertofiscal',line(width,back,t))[0]
  assert.ok(high(.53)>high(.1)+4 && high(.53)>high(.90)+4)
})
