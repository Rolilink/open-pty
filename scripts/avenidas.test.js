import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import {cutTerrain} from '../src/centenario.js'
import {buildRoad} from '../models/skyline/centenario.js'
import {tileMeshes} from '../src/geometry.js'
const read=f=>JSON.parse(readFileSync(f))
const {source,ways,routes,roofs,openings,widths}=read('public/avenidas.json')
const prior=read('public/west.json').ways
const all=ways.concat(prior)
for(const w of all){w.openEdges=openings[w.id];w.width=widths[w.id]??w.width}
const refs=new Map(all.map(w=>[w.id,w]))
const base=makeTerrain(read('public/relief/grid.json'),readFileSync('public/relief/heights.bin').buffer,nativePads())
const ground=cutTerrain(base,all)
const mesh=list=>buildRoad(T,list.map(w=>({...w,elevation:ground,groundY:w.points.map(([x,,z])=>ground(x,z))})))
const fresh=mesh(ways),earlier=mesh(prior)
const buildings=[],roads=[]
for(const key of ['0_-1','-2_-2','-2_-3']) {
  const tile=read('public/city/'+key+'.json')
  buildings.push(...tile.buildings.filter(([id])=>roofs[id]))
  roads.push(...tile.roads.filter(([id])=>[697805211,1377884487].includes(id)))
}
const [surface,tolls]=tileMeshes({roads,buildings,roofs},new Set(),ground)
const ray=(x,y,z,up=1)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,up,0))
function* section(w,step=1,sides=[0]) {
  let at=0
  for(let i=1;i<w.points.length;i++){
    const [x,y,z]=w.points[i-1],[u,h,v]=w.points[i]
    const dx=u-x,dz=v-z,L=Math.hypot(dx,dz)
    for(let k=0;k<Math.ceil(L/step);k++) for(const side of sides) {
      const f=(k+.5)/Math.ceil(L/step)
      yield [x+f*dx-side*dz/L,y+f*(h-y),z+f*dz+side*dx/L,at+L*f]
    }
    at+=L
  }
}
test('twenty-five public movements retain one owner and tie to the earlier Sur and Norte roads',()=>{
  assert.equal(refs.size,all.length)
  assert.equal(ways.length,71)
  assert.equal(Object.keys(routes).length,25)
  assert.equal(source.sha256,read('public/city/manifest.json').sha256)
  for(const r of Object.values(routes)) {
    assert.ok(r.ways.every(id=>refs.has(id)))
    assert.ok(!r.underground.length)
  }
  for(const layer of ['crossings','east','centenario','north','pacora']) {
    assert.ok(!read('public/'+layer+'.json').ways.some(w=>ways.some(v=>v.id===w.id)))
  }
  const known=new Map()
  for(const w of prior)for(const [x,y,z] of w.points)known.set([x,z]+'',y)
  let ties=0
  const joins=new Map()
  for(const w of ways)for(let i=0;i<w.points.length;i++){
    const [x,y,z]=w.points[i],key=[x,z]+''
    if(known.has(key)){
      assert.ok(Math.abs(known.get(key)-y)<.005,[w.id,x,z,known.get(key),y].join(' '))
      ties++
    }
    if(joins.has(key)) assert.equal(joins.get(key),y)
    joins.set(key,y)
    if(i>0){
      const [a,h,b]=w.points[i-1]
      assert.ok(Math.abs(y-h)<=.07*Math.hypot(x-a,z-b)+.002,w.id)
    }
  }
  assert.ok(ties>=9,ties)
})
test('five toll canopies clear the affected lane envelopes',()=>{
  assert.equal(buildings.length,5)
  for(const [id,{ways:ids}] of Object.entries(roofs)) {
    let count=0
    for(const ref of ids) for(const [x,y,z] of section(refs.get(ref),.5,[-2,0,2])){
      const hit=ray(x,y+.01,z).intersectObject(tolls)[0]
      if(!hit)continue
      assert.ok(hit.distance>4.8,[id,ref,x,z,hit.distance].join(' '))
      count++
    }
    assert.ok(count>32,id+' '+count)
  }
})
test('lower motorway and Italia traffic has headroom under the new spans',()=>{
  const probes=[29419208,82220763,1307789573,82220761,146815253]
  const upper=mesh(ways.filter(w=>w.bridge))
  for(const id of probes) {
    let count=0
    for(const [x,y,z] of section(refs.get(id),1,id===146815253?[-2,0,2]:[-3.6,0,3.6])) {
      if(x<0 && Math.abs(z+4450)>90 && Math.abs(z+2605)>100) continue
      const hit=ray(x,y+.02,z).intersectObject(upper)[0]
      if(!hit)continue
      assert.ok(hit.distance>4.5,[id,x,y,z,hit.distance].join(' '))
      count++
    }
    assert.ok(count>18,id+' '+count)
  }
})
test('graded roads remain above relief across the modeled lanes',()=>{
  for(const w of ways)for(const [x,y,z] of section(w,1,[-w.width*.47,0,w.width*.47])){
    assert.ok(y>ground(x,z),[w.id,x,y,z,ground(x,z)].join(' '))
  }
})
test('lane centres through the forks stay clear of steps and crossing barriers',()=>{
  // Evaluate both projects at each new centre and only the new roads at
  // earlier motorway centres. Include two independent surface crossings.
  const overlays=[fresh,earlier,surface], additions=[fresh,surface]
  let samples=0
  for(const w of all) {
    const current=ways.includes(w)
    if(!current && ![29419208,82220763,1307789573,82220761].includes(w.id))continue
    for(const [x,y,z,d] of section(w,process.env.PTY_DENSE_CHECK?1:4)){
      if(!current && Math.abs(z+4450)>340 && Math.abs(z+2605)>500)continue
      const hit=ray(x,y+4.6,z,-1).intersectObjects(current?overlays:additions)[0]
      if(current)assert.ok(hit && hit.point.y>=y-.04,[w.id,d,'missing road'].join(' '))
      if(hit)assert.ok(hit.point.y-y<.09,[w.id,d,x,z,hit.point.y-y].join(' '))
      samples++
    }
  }
  assert.ok(samples>3000,samples)
})
test('both Balboa inner lanes pass below the Sur viaduct and meet the generic toes',()=>{
  for(const [ref,deck] of [[82306566,557461660],[557454119,74465912]]){
    const upper=mesh([refs.get(deck)])
    upper.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
    for(const side of [-1,0,1]){
      let count=0
      for(const [x,y,z] of section(refs.get(ref),.25,[side])){
        const h=ray(x,y+.03,z).intersectObject(upper)[0]
        if(!h)continue
        assert.ok(h.distance>4.5,[ref,x,z,side,h.distance].join(' '))
        count++
      }
      assert.ok(count>100)
    }
  }
  const tile=read('public/city/0_-1.json')
  for(const [ref,end,road] of [[49863765,0,82306593],[82306571,-1,1257548739],
    [82306565,-1,1360885009],[557454119,-1,1422723354],[82306566,0,557494941],
    [618333152,0,82306588],[82306566,0,1262198714]]){
    const [x,y,z]=refs.get(ref).points.at(end)
    const [toes]=tileMeshes({roads:tile.roads.filter(([id])=>id===road),buildings:[]},new Set(),ground)
    const top=ray(x,35,z,-1).intersectObject(toes)[0]?.point.y
    assert.ok(Math.abs(y-top)<.05,[road,y,top].join(' '))
  }
})
test('nineteen narrow support shafts reach the terrain at their actual offsets',()=>{
  let columns=0
  for(const w of ways)for(const [s,offset] of w.singlePiers??[]){
    let at=0
    for(let i=1;i<w.points.length;i++){
      const [x,y,z]=w.points[i-1],[u,h,v]=w.points[i]
      const length=Math.hypot(u-x,v-z)
      if(at+length<s){at+=length;continue}
      const f=(s-at)/length
      const X=x+(u-x)*f-(v-z)*offset/length,Z=z+(v-z)*f+(u-x)*offset/length
      const top=y+(h-y)*f,foot=ground(X,Z)
      assert.ok(top-foot>2.5,[w.id,s,top,foot].join(' '))
      for(const Y of [foot+.01,top-2.54]){
        const probe=new T.Raycaster(new T.Vector3(X-1,Y,Z),new T.Vector3(1,0,0),0,1)
        assert.ok(probe.intersectObject(fresh).length,[w.id,s,X,Y,Z].join(' '))
      }
      columns++
      break
    }
  }
  assert.equal(columns,19)
})
