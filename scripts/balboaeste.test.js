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
    const photos=m.records.filter(r=>r.license==='CC-BY-SA-4.0' && (id!=='bicsa68'||r.title.includes('Mapillary')))
    assert.equal(photos.length,({meridien:6,vistamarina:7,contraloria:3,davivienda:7,villamar:6,princesa:7,waters:9,bicsa68:9})[id]??0)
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
  const records=sites.bicsa68.records
  assert.ok(records.slice(0,2).every(r=>r.license==='ODbL-1.0'))
  assert.deepEqual(records.slice(2,5).map(r=>[r.creator,r.license,r.sha256]),[
    [
      "Dronepicr",
      "CC-BY-3.0",
      "7da791e3220a3682e04782baea63f26c826a4a9f0c3437cae92209b1fb3108e8"
    ],
    [
      "RB Photo",
      "CC-BY-2.0",
      "03b8cd4a3c5e76cb242f916fc94ff8a4e83e4eee460df3cb2d1d03c5841ac1ff"
    ],
    [
      "Makelelecba",
      "CC-BY-SA-4.0",
      "d84d28bf044fc1b09199140ebcb1377c10aee4fbecebede0995ed6d556989872"
    ]
  ])
  const road=records.slice(5)
  assert.equal(road.length,9)
  assert.equal(new Set(road.map(r=>r.sha256)).size,9)
  assert(road.every(r=>r.title.includes('Mapillary')&&r.creator==='edward'&&r.license==='CC-BY-SA-4.0'))
  for(const row of records.slice(2)){
    assert.ok(row.verified && sites.bicsa68.sources.includes(row.url))
    assert.match(row.url,/commons[.]wikimedia[.]org.*oldid=\d+/)
  }
  assert.notEqual(sites.delfinesmar.z,sites.delfinesnorte.z)
  assert.equal(sites.delfinesmar.plan.design.levels,58)
  assert.equal(sites.delfinesnorte.plan.design.levels,58)
})

test('BICSA keeps a low seaward slab, tall west shoulder and highest rear crown in every mesh',()=>{
  const {levels,groundM,heightM}=sites.bicsa68
  for(const mesh of levels){
    const roof=(x,y)=>{
      const [hit]=sample(-276+x,groundM+heightM+10,-702-y).intersectObject(mesh,true)
      assert.ok(hit,'missing wing at '+[x,y])
      return hit.point.y-groundM
    }
    const front=roof(3,-38), shoulder=roof(-18,22), crown=roof(3,20)
    assert.ok(front>160 && front<196 && shoulder-front>25 && crown-shoulder>16)
    assert.ok(crown>heightM-1)
    assert.ok(roof(-35,22)<55,'west podium should be well below the shoulder')
  }
})

test('The paired wings have a central recess above the shared podium',()=>{
  const {groundM,plan,levels}=sites.princesa
  const [a,b]=plan.features[plan.baseFeature].p.slice(1,3)
  const along=new Vector3(b[0]-a[0],0,b[1]-a[1]).normalize()
  const inwards=new Vector3(along.z,0,-along.x)
  const from=(s,d,h)=>new Vector3(a[0],groundM+h,a[1])
    .addScaledVector(along,s).addScaledVector(inwards,d)
  for(const mesh of levels){
    const depth=(s,h)=>{
      const ray=new Raycaster(from(s,-3,h),inwards,0,45)
      const [hit]=ray.intersectObject(mesh,true)
      assert.ok(hit,'missing frontage at '+[s,h])
      return hit.distance-3
    }
    // A shallow arc in plan crosses the street-facing slab of each wing.
    assert.ok(depth(2,10.9)-depth(25,10.9)>.94)
    assert.ok(depth(52,10.9)-depth(36,10.9)>.92)
    for(const s of [12,43]){
      assert.ok(depth(s,55.15)<3.1)
      assert.ok(depth(31,55.15)-depth(s,55.15)>10)
    }
    // At the sign there is a beam and a setback, no repeated arch.
    assert.ok(depth(14,1.7)>5.6)
    assert.ok(depth(14,3.73)<1.71)
    assert.ok(depth(14,3.73)-depth(14,4.7)>.8)
  }
})

test('Both 159 m roofs rise to one centered pyramid in all three representations',()=>{
  for(const name of ['meridien','vistamarina']){
    const {groundM,heightM,levels}=sites[name]
    for(const mesh of levels){
      const top=groundM+heightM,peak=new Vector3()
      let seen=false
      mesh.traverse(child=>{
        if(!child.isMesh)return
        const p=child.geometry.attributes.position
        for(let i=0;i<p.count;i++){
          const v=new Vector3().fromBufferAttribute(p,i).applyMatrix4(child.matrixWorld)
          if(Math.abs(v.y-top)>.015)continue
          if(seen)assert.ok(peak.distanceTo(v)<.02,'unbroken flat roof')
          else {peak.copy(v);seen=true}
        }
      })
      assert.ok(seen)
      for(const [x,z] of [[3,0],[-3,0],[0,3],[0,-3]]){
        const roof=(s)=>{
          const [hit]=sample(peak.x+s*x,top+1,peak.z+s*z).intersectObject(mesh,true)
          return hit.point.y
        }
        const fall=top-roof(1)
        assert.ok(fall>2 && fall<3.3 && Math.abs(2*fall-(top-roof(2)))<.15,name+' sloping hip')
      }
    }
  }
})

test('Davivienda has a widening screen below the diagonal and Villa del Mar has a projected central bay',()=>{
  for(const id of ['villamar','davivienda']){
    const {plan,groundM,levels}=sites[id]
    let [a,b]=plan.features[plan.baseFeature].p.slice(1,3)
    if(a[0]>b[0])[a,b]=[b,a]
    const tangent=new Vector3(b[0]-a[0],0,b[1]-a[1])
    const inward=new Vector3(tangent.z,0,-tangent.x).normalize()
    for(const mesh of levels.slice(1)){
      const depth=(fraction,h)=>{
        const at=new Vector3(a[0],groundM+h,a[1]).addScaledVector(tangent,fraction).addScaledVector(inward,-2)
        const [hit]=new Raycaster(at,inward).intersectObject(mesh,true)
        assert.ok(hit,'missing '+id+' section')
        return hit.distance-2
      }
      if(id==='davivienda'){
        assert.ok(depth(.554,22.7)-depth(.554,9.06)>.14)
        // Sample between floors. At 28.6 m the ray hits the belt.
        assert.ok(depth(.52,29.94)-depth(.52,73.1)>.32)
      }else{
        for(const side of [.21,.79])assert.ok(depth(side,46.4)-depth(.5,46.4)>.77)
      }
    }
  }
})

test('the bank has a recessed curtain wall and two full-height pale uprights at every distance',()=>{
  const {plan,levels,groundM}=sites.bicsa68
  const outline=plan.features[plan.baseFeature].p
  const [a,b]=outline.slice(-2).map(([x,z])=>new Vector3(x,0,z))
  const along=b.clone().sub(a).normalize()
  const toward=new Vector3(-along.z,0,along.x)
  for(const mesh of levels){
    for(const h of [11.91,18.98,30.71,36.15]){
      const cast=x=>{
        const origin=a.clone().lerp(b,.5).addScaledVector(toward,6).addScaledVector(along,x)
        origin.y=groundM+h
        const [hit]=new Raycaster(origin,toward.clone().negate()).intersectObject(mesh,true)
        assert.ok(hit,'missing glass at '+[x,h])
        return hit.distance
      }
      const central=cast(1.12)
      assert.ok(cast(5.31)-central>1.6,'dark glazed reveal on the east approach')
      for(const side of [-1,1]){
        const pane=cast(9.251*side),post=cast(15.55*side)
        assert.ok(pane-central>1.66&&pane-central<1.86,'cool bay set back from gold center')
        assert.ok(Math.abs(pane-post-(plan.design.bankInsetM+.488))<.115,'full-height portal depth')
      }
    }
  }
})

test('a solid corner support flares from the pier and meets the landing below the upper glazing',()=>{
  const {plan,levels,groundM}=sites.bicsa68
  const [a,b]=plan.features[plan.baseFeature].p.slice(0,2).map(([x,z])=>new Vector3(x,0,z))
  const along=b.clone().sub(a).normalize()
  const face=new Vector3(-along.z,0,along.x)
  for(const mesh of levels){
    const depth=(x,h)=>{
      const v=a.clone().addScaledVector(face,5).addScaledVector(along,x)
      v.y=groundM+h
      const [hit]=new Raycaster(v,face.clone().negate()).intersectObject(mesh,true)
      assert.ok(hit,'missing corner at '+[x,h])
      return hit.distance-5
    }
    const pier=depth(7.99,12.43)
    const glass=depth(10.01,12.43)
    assert.ok(Math.abs(glass-pier-(plan.design.sideInsetM+.461))<.12, 'inset structural glazing')
    assert.ok(depth(10.01,4.76)<.09, 'splayed corner carries the lower beam')
    assert.ok(depth(10.01,8.96)<.09, 'continuous beam above the support')
    assert.ok(depth(10.01,2.02)>1.8, 'open below the diagonal')
  }
})
