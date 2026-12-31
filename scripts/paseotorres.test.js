// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {read} from './credit_inventory.mjs'
import {blockViews} from './street_views.mjs'
import {checkCapture} from './mapillary_capture.mjs'

const index=read('evidence/studies/paseotorres.json')
const ledger=read('models/centro.json').sites
const tile=read('public/centro/2_-3.json')
const studies=[
  ['w894389297','matisse',55,240,['w1309963785','w1309963786','w1309963787']],
  ['w894389296','regalia',50,215,['w1310967228','w1310967229','w1310967230']]
]

for(const [id,name,n,height,parts]of studies){
  test(name+' · retained OSM parts, tags, photo set, street views and real balcony relief',()=>{
    const s=ledger[id],b=tile[id],views=blockViews().get(id)
    assert.equal(s.version,index.sites[id].version)
    assert.equal(s.study.id,'paseotorres')
    assert.equal(s.study.detail,'detailed')
    assert.deepEqual(s.study.register,'evidence/studies/paseotorres.json')
    assert.deepEqual(views.cameras,['E1-'+name,'street-centro-'+name,'street-centro-'+name+'-detail'])
    const shots=index.photos.filter(p=>p.appliesTo.includes(id))
    assert(new Set(shots.map(p=>p.sha256)).size>=6)
    for(const photo of shots){
      assert.equal(photo.license,'CC-BY-SA-4.0')
      checkCapture(photo)
    }
    assert.equal(b.levels,n)
    assert.equal(s.peak,height)
    const tallest=b.groups.find(r=>r[0]===parts[0])
    assert.deepEqual([tallest[1],tallest[2],tallest[4]],[height,'height',n])
    assert.deepEqual(b.groups.map(r=>r[0]).filter(k=>id!==k).sort(),parts)
    assert.equal(b.groups.at(-1).at(-1),b.faces.length)
    assert.equal(Math.max(...b.vertices.map(v=>v[2])),height*100)
    assert(b.faces.every(([slot])=>slot!==0),'Keep synthetic stripes off glazing, concrete and fins')
    // Count horizontal, pale projecting slab undersides with a vertical
    // return. Vertical facade stripes alone cannot satisfy this check.
    const slabs=b.faces.filter(([m,...vs])=>{
      const p=vs.map(j=>b.vertices[j])
      return m===12&&p[0][2]>1600&&p.every(q=>q[2]===p[0][2])&&
        Math.max(...p.map(q=>q[1]))-Math.min(...p.map(q=>q[1]))>135
    })
    const levels=new Set(slabs.map(([,v])=>b.vertices[v][2]))
    assert(levels.size>=n-9,name+' slab levels '+levels.size)
    assert(slabs.length>=4*(n-9),name+' projected terrace faces')
  })
}
test('Regalia · the taller ribbon remains five levels above the 45-level return',()=>{
  const b=tile.w894389296
  const returnWall=b.groups.find(([id])=>id==='w1310967229')
  assert.equal(returnWall[4],45)
  assert.equal(returnWall[1],215*45/50)
})
