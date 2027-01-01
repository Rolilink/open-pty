// SPDX-License-Identifier: MIT
import test from 'node:test'
import assert from 'node:assert/strict'
import {BufferAttribute,BufferGeometry,Color,Float32BufferAttribute,Vector3} from 'three'
import {compactShading,nearTiles,obsolete,tileRange,retainFailures} from '../src/tile_stream.js'

test('distance ranking agrees with the previous grid on both sides of the origin',()=>{
  const size=2000,tiles=[]
  for(let z=-16;z<16;z++)for(let x=-16;x<16;x++)tiles.push(Object.freeze({x,z}))
  for(let n=0;n<121;n++) {
    const target={x:Math.sin(.27*n)*24567,z:Math.cos(n)*10331},zoom=n*50
    const d=t=>Math.hypot((t.x+.5)*size-target.x,(t.z+.5)*size-target.z)
    const limit=Math.min(6400,2800+zoom)
    const expected=tiles.filter(t=>d(t)<limit+.71*size).sort((a,b)=>d(a)-d(b))
    const actual=nearTiles(tiles,target,size,tileRange(zoom))
    assert.deepEqual(actual.map(a=>a.tile),expected)
    for(const t of tiles)assert.equal(obsolete(t,target,size,zoom),d(t)>limit+1.25*size)
  }
})

test('a late response after a zoom or reversal rechecks the live retention band',()=>{
  const tile={x:3,z:0},target={x:0,z:1000},size=2000
  assert.equal(obsolete(tile,target,size,4200),false)
  assert.equal(obsolete(tile,target,size,10),true)
  target.x=1670
  assert.equal(obsolete(tile,target,size,30),false) // exactly on the retention limit
  target.x-=.01
  assert.equal(obsolete(tile,target,size,30),true)
  target.x=13000
  assert.equal(obsolete(tile,target,size,900),false)
})

function attribute(values) {
  return new Float32BufferAttribute(Array.from({length:768},(_,i)=>values(i)).flat(),3)
}
test('compact shading keeps every sRGB byte, unit normals, positions and metadata',()=>{
  const c=new Color(),p=new Vector3()
  const colors=attribute(i=>c.setHex((i%256)*0x010101).toArray())
  const normals=attribute(i=>p.set(Math.sin(i),Math.cos(i),Math.sin(1.3*i)).normalize().toArray())
  const position=attribute(i=>[i,14.99,26789+i/10]),base=new BufferAttribute(new Float32Array(768),1)
  const g=new BufferGeometry()
  g.setAttribute('position',position).setAttribute('normal',normals)
  g.setAttribute('baseY',base).setAttribute('color',colors)
  const saved=compactShading(g)
  assert.equal(saved,(colors.array.byteLength+normals.array.byteLength)/2)
  assert.equal(g.getAttribute('position'),position)
  assert.equal(g.getAttribute('baseY'),base)
  for(let i=0;i<768;i++) {
    const after=c.fromBufferAttribute(g.getAttribute('color'),i).getHex()
    assert.equal(after,(i%256)*0x010101)
    const n=p.fromBufferAttribute(g.getAttribute('normal'),i)
    assert.ok(n.distanceTo(new Vector3().fromBufferAttribute(normals,i))<.000027)
  }
  assert.equal(compactShading(g),0)
})
test('keep extended ranges, non-finite data, small and already packed buffers intact',()=>{
  for(const value of [1.01,-.2,NaN,Infinity]){
    const c=attribute(i=>[.33,i===610?value:0,.7])
    const n=new Float32BufferAttribute([1,0,0],3)
    const g=new BufferGeometry().setAttribute('color',c).setAttribute('normal',n)
    assert.equal(compactShading(g),0)
    assert.equal(g.getAttribute('color'),c)
    assert.equal(g.getAttribute('normal'),n)
  }
})

test('a failed tile can be retried after leaving its demand band',()=>{
  const a={x:0,z:0},b={x:8,z:0}
  const failed=new Set([a,b])
  const at=x=>nearTiles([a,b],{x,z:0},2000,tileRange(120))
  retainFailures(failed,at(0))
  assert.deepEqual([...failed],[a])
  retainFailures(failed,at(0))
  assert.deepEqual([...failed],[a])
  retainFailures(failed,at(16000))
  assert.equal(failed.size,0)
  assert(at(0).some(row=>row.tile===a&&!failed.has(a)))
})
