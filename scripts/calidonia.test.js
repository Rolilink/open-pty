import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {nativePads} from '../src/metro.js'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'

const read=path=>JSON.parse(readFileSync(path))
const tile=read('public/city/-1_0.json')
const sites=nativeSites()
const archive=sites.find(m=>m.id==='archivo')
const tower=sites.find(m=>m.id==='loteria')
const bytes=path=>{
  const b=readFileSync(path)
  return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
}
const base=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
// No other graded corridor crosses this block. Use the viewer's foundation blend.
const ground=cutTerrain(base,[])
const blocked=new Set(sites.flatMap(s=>s.suppressedRoads))
const replaced=new Set([...coveredOutlines,...sites.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
for(const m of [archive,tower]) {
  m.object=await loadSite(m,bytes(m.url))
  m.object.position.set(m.x,m.groundM,m.z)
  m.object.updateMatrixWorld(true)
  m.object.traverse(obj=>{if(obj.isMesh)obj.material.side=T.DoubleSide})
}
const ray=(x,y,z,d=-1)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,d,0))
function sample(line,probe,step=1) {
  for(let i=1;i<line.length;i++) {
    const [x,z]=line[i-1],[u,v]=line[i]
    const n=Math.ceil(Math.hypot(u-x,v-z)/step)
    for(let j=0;j<n;j++) probe(x+(u-x)*j/n,z+(v-z)*j/n)
  }
  probe(...line.at(-1))
}

const atRoof=(model,x,z)=>
  ray(x,145,z).intersectObject(model.object)[0]?.point.y-model.groundM
const avenue=tile.roads.find(([id])=>id===1587007436)
const [roads]=tileMeshes({roads:[avenue],buildings:[]},replaced,ground,blocked)
// The mapped crossing sits on the first segment.
const [a,b]=avenue[3]
const len=Math.hypot(b[0]-a[0],b[1]-a[1]),dx=(b[0]-a[0])/len,dz=(b[1]-a[1])/len
const along=(d,s=0)=>[a[0]+d*dx-s*dz,a[1]+d*dz+s*dx]

test('Calidonia replaces one archive, one tower and the two-level wrap independently',()=>{
  const [,models]=tileMeshes(tile,replaced,ground,blocked)
  const drawn=new Set(models.userData.records.map(m=>m.ref))
  const parts=read('models/parts.json').sites.w157402109
  assert.deepEqual(new Set(parts.map(row=>row[0])),new Set(tower.coveredParts))
  for(const ref of [...archive.replaces,...tower.replaces,...tower.coveredParts])
    assert.ok(!drawn.has(ref),ref+' appears twice')
  assert.ok(drawn.has('w1012626794'),'keep the hotel across Calle 31')
  assert.equal(tower.roofM,90)
  const octagon=parts.find(row=>row[0]==='w894389291')
  assert.deepEqual(octagon.slice(1,3),[90,'height'])
  assert.ok(Math.abs(atRoof(tower,-1871,202)-90)<.06,'the red roof is at the tagged height')
  assert.ok(atRoof(tower,-1906,176)<11 && atRoof(tower,-1906,176)>8)
  assert.ok(atRoof(archive,-1975,134)<14 && atRoof(archive,-1975,134)>12)
  assert.equal(archive.heightBasis,'Model estimate')
})

test('the two level sites retain separate grades and the surrounding grid is unchanged',()=>{
  for(const site of [tower,archive]){
    const ring=tile.buildings.find(t=>t[0]===site.replaces[0])[3][0]
    sample([...ring,ring[0]],(x,z)=>assert.ok(Math.abs(ground(x,z)-site.groundM)<.001))
  }
  assert.ok(archive.groundM>tower.groundM)
  const outline=[[-2100,0],[-1750,0],[-1750,350],[-2100,350],[-2100,0]]
  sample(outline,(x,z)=>assert.ok(Math.abs(ground(x,z)-base(x,z))<.001,[x,z]))
})

test('both segments of Avenida Perú and both side streets retain continuous grades',()=>{
  const limits=new Map([[1587007436,[.04,.09]],[28878221,[.04,.14]],[380227012,[.085,.15]]])
  const checked=[]
  for(const [id,width,bridge,points] of tile.roads.filter(r=>limits.has(r[0]))){
    const [sideLimit,maxRise]=limits.get(id)
    assert.equal(bridge,false)
    assert.ok(!blocked.has(id))
    for(let i=1;i<points.length;i++){
      const [x,z]=points[i-1],[u,v]=points[i]
      const d=Math.hypot(u-x,v-z),ux=(u-x)/d,uz=(v-z)/d
      const at=(p,r)=>[x+ux*p-uz*r,z+uz*p+ux*r]
      const riseLimit=id===avenue[0] && i===1 ? .03 : maxRise
      const elevation=(p,r)=>ground(...at(p,r))
      let samples=0
      for(let k=0;k<d;k++){
        const [X,Z]=at(k,0)
        if(X< -2100||X> -1750||Z<0||Z>350) continue
        samples++
        for(let s=-width/2;s<=width/2;s++){
          const y=elevation(k,s)
          if(s<width/2)assert.ok(Math.abs(elevation(k,s+1)-y)<sideLimit,'side slope '+[id,i,k,s])
          assert.ok(Math.abs(elevation(Math.min(d,k+1),s)-y)<riseLimit,'rise '+[id,i,k,s])
          if(id!==avenue[0] || k%3!==0 || s===width/2)continue
          const [a,b]=at(k,s+.5)
          const hit=ray(a,26,b).intersectObject(roads)[0]
          assert.ok(hit && hit.point.y>ground(a,b)+.39,'road gap at '+[a,b])
        }
      }
      if(samples)checked.push([id,i,samples])
    }
  }
  assert.deepEqual(checked.filter(([id])=>id===avenue[0]),[[1587007436,1,76],[1587007436,2,75]])
  assert.deepEqual(new Set(checked.map(r=>r[0])),new Set(limits.keys()))
})

test('the centre line breaks at the Calle 32 intersection',()=>{
  const p=roads.geometry.attributes.position,c=roads.geometry.attributes.color
  const white=new T.Color(0xf2edda)
  let dashes=0
  for(let i=0;i<p.count;i++)if(Math.abs(c.getX(i)-white.r)<1e-5){
    dashes++
    assert.ok(Math.hypot(p.getX(i)-b[0],p.getZ(i)-b[1])>=4.4)
  }
  assert.ok(dashes>12)
})

function vertices(site) {
  const out=[]
  site.object.traverse(obj=>{
    if(!obj.isMesh)return
    const position=obj.geometry.attributes.position
    for(let i=0;i<position.count;i++)
      out.push(new T.Vector3().fromBufferAttribute(position,i).applyMatrix4(obj.matrixWorld))
  })
  return out
}

test('both Blender footprints follow the map and only aerial hardware rises above the tagged roof',()=>{
  for(const m of [tower,archive]){
    const points=vertices(m).filter(p=>Math.abs(p.y-m.groundM)<.002)
    const ring=tile.buildings.find(t=>t[0]===m.replaces[0])[3][0]
    for(const [x,z] of ring)
      assert.ok(points.some(p=>Math.hypot(p.x-x,p.z-z)<.03),m.id+' corner '+[x,z])
  }
  const high=vertices(tower).filter(p=>p.y>tower.groundM+tower.roofM+.01)
  const tips=[93.45,94.6].map(h=>high.find(p=>Math.abs(p.y-tower.groundM-h)<.01))
  assert.ok(tips.every(Boolean))
  assert.ok(tips[0].distanceTo(tips[1])>12)
  for(const p of high)
    assert.ok(tips.some(q=>Math.hypot(q.x-p.x,q.z-p.z)<1.01),'unexpected mass over the roof')
})

test('both inner columns have solid shoulders along the eight-tread stair',()=>{
  const u=new T.Vector3(27.085,0,-46.961).normalize()
  const normal=new T.Vector3(-u.z,0,u.x)
  const origin=new T.Vector3(archive.x,archive.groundM,archive.z).addScaledVector(u,.108)
  for(const s of [-1,1]) for(const depth of [10.46,11,11.61]){
    const from=origin.clone().addScaledVector(normal,depth)
    from.y+=1.32
    const probe=new T.Raycaster(from,u.clone().multiplyScalar(s),0,1.485)
    const hit=probe.intersectObject(archive.object)[0]
    assert.ok(hit && hit.distance>=1.39 && hit.distance<1.484,'unsupported corner '+[s,depth])
  }
})

test('the historic crossing points at the mapped gate and leaves a clear entrance',()=>{
  const gate=[-1962.328,140.906], door=[-1963.736,140.342]
  const d=(gate[0]-a[0])*dx+(gate[1]-a[1])*dz
  for(let k=-5;k<=5;k++){
    const [x,z]=along(d,k*.85)
    const hit=ray(x,29,z).intersectObject(roads)[0]
    assert.ok(hit && hit.point.y-ground(x,z)>.52,'stripe '+k)
  }
  // Probe horizontally across the opening, stopping at the foot of
  // the stairs. The entrance has steps.
  for(const offset of [-1.35,-.7,0,.7,1.35]){
    const from=new T.Vector3(gate[0]+offset*dx-dz,archive.groundM+1,gate[1]+offset*dz+dx)
    const dir=new T.Vector3(door[0]-gate[0]+dz,0,door[1]-gate[1]-dx)
    const probe=new T.Raycaster(from,dir.clone().normalize(),0,dir.length()-.18)
    assert.equal(probe.intersectObject(archive.object).length,0,'fence across gate')
  }
})
