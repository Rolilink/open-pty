// SPDX-License-Identifier: CC0-1.0
// Projected geometry © OpenStreetMap contributors, ODbL 1.0.
import assert from 'node:assert/strict'
import {test} from 'node:test'
import {Box3,Vector3,Raycaster} from 'three'
import {readFileSync} from 'node:fs'
import {loadBlock,signedClearance} from './block_checks.mjs'

const expected={
  meridien:['w146803177',[48]],vistamarina:['w146803176',[48]],
  bicsa68:['w387006639',[68]],princesa:['w146804082',[33]],
  villamar:['w386998074',[29]],contraloria:['w146803165',[18]],
  davivienda:['w1212917411',[24]],delfinesmar:['w146656954',[58]],
  gusromares:['w146803181',[10]],waters:['w844316664',[69]],
  delfinesnorte:['w1220677923',[58]],parqueurraca:['w146826465',[2,8]]
}
const {district,all,sites,ground,buildings}=await loadBlock('balboaeste',Object.keys(expected))
const sample=(x,y,z)=>new Raycaster(new Vector3(x,y,z),new Vector3(0,-1,0))
for(const [id,[key,floors]] of Object.entries(expected)){
  const m=sites[id],plan=m.plan,d=plan.design,outline=district.features[key].p
  test(id+' retains one owner, mapped sections and a distinct estimated vertical datum',()=>{
    const b=district.buildings[key]
    assert.equal(plan.baseFeature,key)
    assert.equal(b.levels,floors.at(-1))
    assert.equal(b.levels,d.levels)
    assert.deepEqual(b.parts,m.coveredParts)
    const tags=(b.parts.length?b.parts:[key]).map(k=>+district.features[k].tags['building:levels'])
    assert.deepEqual(tags.sort((a,b)=>a-b),floors)
    assert.equal(buildings.filter(row=>row[0]===key).length,1)
    for(const k of [key,...b.parts]){
      assert.deepEqual(all.filter(r=>r.replaces.includes(k)||r.coveredParts?.includes(k)).map(r=>r.id),[id])
      assert.deepEqual(plan.features[k],district.features[k])
      assert.ok(m.sources.includes(plan.features[k].history_url))
    }
    const tag=district.features[key].tags.height
    assert.equal(m.heightBasis,tag?'OSM height tag':'Model estimate')
    if(tag)assert.equal(m.heightM,Number(tag))
    assert.equal(m.groundM,d.groundM)
    assert.equal(m.heightM,d.heightM)
    assert.ok(Math.abs(d.firstSlabM+(d.levels-1)*d.pitchM+d.roofScreenM-m.heightM)<.001)
    for(const [x,z,y] of [...plan.terrain.extremaXZHeightM,...plan.terrain.samplesXZHeightM]){
      assert.ok(Math.abs(ground(x,z)-y)<.001)
      assert.ok(y>m.groundM && y<m.groundM+m.foundationDepthM)
    }
  })
  test(id+' stays within the mapped perimeter and retains the crown at three distances',()=>{
    const top=m.groundM+m.heightM
    const peak=[...m.coveredParts,key].find(k=>+district.features[k].tags['building:levels']===d.levels)
    for(const obj of m.levels){
      const bounds=new Box3().setFromObject(obj)
      assert.ok(Math.abs(bounds.max.y-top)<.012 && Math.abs(bounds.min.y-m.groundM)<.012)
      obj.traverse(mesh=>{
        if(!mesh.isMesh)return
        const p=mesh.geometry.attributes.position
        for(let k=0;k<p.count;k++){
          const v=new Vector3().fromBufferAttribute(p,k).applyMatrix4(mesh.matrixWorld)
          assert.ok(signedClearance(v.x,v.z,outline)>-.015,id+' footprint '+v.toArray())
          if(v.y>top-.2)assert.ok(signedClearance(v.x,v.z,district.features[peak].p)>0)
        }
      })
      const core=new Box3().setFromObject(obj).getCenter(new Vector3())
      const hits=[]
      for(let x=-6;x<=6;x+=3)for(let z=-6;z<=6;z+=3){
        if(sample(core.x+x,top+1,core.z+z).intersectObject(obj,true).length)hits.push([x,z])
      }
      assert.ok(hits.length>=4,id+' centre should span an occupied section')
    }
  })
}
test('Street imagery stays pinned to licensed files and does not supply tower heights',()=>{
  for(const [id,m] of Object.entries(sites)){
    const photos=m.records.filter(r=>r.license==='CC-BY-SA-4.0')
    assert.equal(photos.length,({meridien:3,vistamarina:2,contraloria:3,davivienda:1})[id]??0)
    for(const r of photos){
      assert.equal(r.creator,'edward')
      assert.match(r.url,/commons\.wikimedia\.org.*[&?]oldid=\d+/)
      assert.match(r.sha1,/^[a-f0-9]{40}$/)
    }
  }
  assert.equal(district.source.sha256,JSON.parse(readFileSync('public/city/manifest.json')).sha256)
})

test('BICSA is rebuilt from new open evidence. The two Los Delfines outlines remain distinct',()=>{
  assert.equal(sites.bicsa68.supersedes,'w387006639')
  assert.equal(sites.bicsa68.heightBasis,'Model estimate')
  assert.ok(sites.bicsa68.records.every(r=>r.license==='ODbL-1.0'))
  assert.notEqual(sites.delfinesmar.z,sites.delfinesnorte.z)
  assert.equal(sites.delfinesmar.plan.design.levels,58)
  assert.equal(sites.delfinesnorte.plan.design.levels,58)
})
