import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {tileMeshes,coveredOutlines} from '../src/geometry.js'
import {nativePads} from '../src/metro.js'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {promenadeCuts} from '../src/west.js'

const read=path=>JSON.parse(readFileSync(path))
const plan=read('models/skyline/cinta.plan.json')
const features=plan.features
const areas=plan.areas
const route=id=>features['w'+id].p
const sites=nativeSites()
const bytes=path=>{
  const b=readFileSync(path)
  return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
}
const base=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'),nativePads())
const ground=cutTerrain(base,[])
const blocked=new Set(sites.flatMap(s=>s.suppressedRoads))
const replaced=new Set([...coveredOutlines,...sites.flatMap(s=>[...s.replaces,...s.coveredParts??[]])])
const roads=['-1_-1','-1_0'].flatMap(k=>read('public/city/'+k+'.json').roads)
const far=read('models/far.json')
const near=new Map()
for(const a of areas) {
  const m=sites.find(m=>m.id===a.id)
  const model=await loadSite(m,bytes(m.url))
  model.position.set(m.x,m.groundM,m.z)
  model.updateMatrixWorld(true)
  near.set(a.id,model)
}

function sample(line,probe,step=1) {
  for(let i=1;i<line.length;i++) {
    const [x,z]=line[i-1],[u,v]=line[i]
    const n=Math.ceil(Math.hypot(u-x,v-z)/step)
    for(let j=0;j<n;j++) probe(x+(u-x)*j/n,z+(v-z)*j/n)
  }
  probe(...line.at(-1))
}

function triangles(objects,add) {
  for(const mesh of objects)mesh.traverse(o=>{
    if(!o.isMesh) return
    const {index,attributes:{position}}=o.geometry
    const p=i=>new T.Vector3().fromBufferAttribute(position,index?index.getX(i):i).applyMatrix4(o.matrixWorld)
    for(let i=0;i<(index?.count??position.count);i+=3)add(p(i),p(i+1),p(i+2))
  })
}

// Bucket the actual exported triangles for thousands of independent
// vertical probes on the paths, near furniture and underneath the spans.
function surfaces(objects) {
  const buckets=new Map()
  const key=(i,j)=>i+j*10000
  const bin=x=>Math.floor(x/8)
  const add=(a,b,c)=>{
    const ux=b.x-a.x,uz=b.z-a.z,vx=c.x-a.x,vz=c.z-a.z
    const det=ux*vz-uz*vx
    if(Math.abs(det)<1e-8) return
    const surface={a,b,c,ux,uz,vx,vz,det}
    for(let i=bin(Math.min(a.x,b.x,c.x));i<=bin(Math.max(a.x,b.x,c.x));i++)
      for(let j=bin(Math.min(a.z,b.z,c.z));j<=bin(Math.max(a.z,b.z,c.z));j++){
        const k=key(i,j)
        if(!buckets.has(k))buckets.set(k,[])
        buckets.get(k).push(surface)
      }
  }
  triangles(objects,add)
  return (x,z,side=1)=>{
    const hits=[]
    for(const {a,b,c,ux,uz,vx,vz,det} of buckets.get(key(bin(x),bin(z)))??[]) {
      if(det*side>0)continue
      const dx=x-a.x,dz=z-a.z
      const u=(dx*vz-dz*vx)/det,v=(ux*dz-uz*dx)/det
      if(u>=-.0002&&v>=-.0002&&u+v<=1.0002) hits.push(a.y+u*(b.y-a.y)+v*(c.y-a.y))
    }
    return hits
  }
}
const allLevels=new Map([['near',near]])
for(const level of ['mid','far']){
  const models=new Map()
  for(const {id} of areas){
    const model=silhouette(level==='mid'?read('public/'+id+'-mid.json'):far[id])
    model.position.copy(near.get(id).position)
    model.updateMatrixWorld(true)
    models.set(id,model)
  }
  allLevels.set(level,models)
}
const full=surfaces(near.values())
const roadModel=ids=>tileMeshes({roads:roads.filter(([k])=>ids.includes(k)),buildings:[]},replaced,ground,blocked)[0]
function paired(path,cut) {
  const other=path.filter(([,z])=>z>cut[1])
  return path[0][1]<cut[1]?[cut,...other]:[...other,cut]
}
const routes=[[499546982,plan.clip.cycleFrom],[147097595,plan.clip.walkTo]]

test('five independent park exports share no footprint, suppressed path or assigned furniture',()=>{
  assert.deepEqual(areas.map(a=>a.id),['cintanorte','cintabalboa','cintapaseo','cintasur','cintamirador'])
  const park=areas.map(a=>sites.find(m=>m.id===a.id))
  const ownership=park.flatMap(s=>s.suppressedRoads)
  assert.equal(new Set(ownership).size,91)
  assert.equal(ownership.length,91)
  for(const k of ownership){
    assert.equal(sites.filter(m=>m.suppressedRoads.includes(k)).length,1)
    // A returning loop splits at its own junction in the tile compiler.
    const pieces=k===695250577||k===300746737 ? 2 : 1
    assert.equal(roads.filter(([id])=>id===k).length,pieces)
    assert.equal(roadModel([k]).geometry.attributes.position.count,0)
  }
  for(const [j,a] of areas.entries()) {
    const m=park[j]
    assert.deepEqual([m.x,m.z],a.base)
    assert.deepEqual(m.replaces,a.replace)
    assert.deepEqual(m.suppressedRoads,a.suppress)
    for(const ref of a.features) {
      const f=features[ref]
      assert.ok(f.v>0 && f.date<='2026-12-26' && f.p,ref)
    }
  }
  assert.equal(park.flatMap(s=>s.replaces).length,5)
  assert.equal(areas.flatMap(a=>a.paths).length,77)
  const seats=areas.flatMap(a=>a.seats.map(([key])=>key))
  const trunks=areas.flatMap(a=>a.trees.map(([key])=>key)).filter(Boolean)
  assert.equal(new Set(seats).size,66)
  assert.equal(new Set(trunks).size,82)
  assert.equal(areas.flatMap(a=>a.trees).length-trunks.length,213)
  assert.equal(areas.flatMap(a=>a.lamps).length,59)
  assert.equal(areas.flatMap(a=>a.lowPlanting).length,180)
  assert.deepEqual(route(583575372),route(696151098))
  for(const [ref,deg,setback=0] of areas.flatMap(a=>a.seats)) {
    assert.equal(features[ref].tags.amenity,'bench')
    const [east,south]=features[ref].p
    const angle=deg*Math.PI/180
    const x=east+Math.sin(angle)*setback,z=south+Math.cos(angle)*setback
    assert.equal(setback,ref==='n4968781424'?1.12:0)
    assert.ok(full(x,z).some(y=>Math.abs(y-ground(x,z)-.83)<.025),ref)
  }
})

test('only the Calidonia part of both through paths is replaced, with continuous seams at all levels',()=>{
  for(const [n,cut] of routes){
    const line=paired(route(n),cut)
    const [x,z]=promenadeCuts[n]
    assert.ok(Math.hypot(x-cut[0],z-cut[1])<.00001)
    const tile=surfaces([roadModel([n])])
    const remaining=route(n).filter(([,z])=>z<cut[1])
    assert.ok(!blocked.has(n))
    assert.ok(tile(...remaining[Math.floor(remaining.length/2)]).length)
    assert.ok(tile(...cut).some(y=>Math.abs(y-ground(...cut)-.35)<.02))
    sample(line,(x,z)=>{
      if(Math.hypot(x-cut[0],z-cut[1])>1.5) assert.equal(tile(x,z).length,0)
    },3)
  }
  for(const [level,models] of allLevels){
    const hits=level==='near'?full:surfaces(models.values())
    for(const [n,cut] of [...routes,[314352673],[583575374]]){
      const line=cut?paired(route(n),cut):route(n)
      sample(line,(x,z)=>{
        const h=ground(x,z)
        const values=hits(x,z)
        assert.ok(values.some(y=>Math.abs(y-h-.35)<.071),[level,n,x,z,h,...values].join(' '))
        if(level==='near')assert.ok(values.every(y=>y<h+.54||y>h+2.45),'blocked '+[n,x,z,h,...values])
      },.7)
    }
  }
})

test('the mapped side paths follow the edited terrain including the pavilion thresholds',()=>{
  for(const [level,models] of allLevels)for(const a of areas){
    const own=surfaces([models.get(a.id)])
    for(const id of a.paths)sample(route(id),(x,z)=>{
      const h=ground(x,z)
      const levels=own(x,z)
      assert.ok(levels.some(y=>Math.abs(y-h-.35)<.073),[level,id,x,z,h,...levels].join(' '))
    },.7)
  }
})

const laneCounts=new Map([[82306606,3],[73332664,3],[1422723353,3],[265170931,3],
  [74465920,2],[82106782,2],[1422723375,4],[1422723374,4],[1422723373,4]])

test('each mapped bridge lands on the walks and clears the avenue below',()=>{
  const street=surfaces([roadModel([...laneCounts.keys(),860209444,1429060366])])
  for(const [level,models] of allLevels)for(const area of areas.filter(a=>a.bridges.length)){
    const hits=surfaces([models.get(area.id)])
    const [start,span,finish]=area.bridges.map(route)
    const foot=finish[0][0]===span.at(-1)[0]?finish.at(-1):finish[0]
    for(const p of [start[0],foot]){
      // The two compact meshes round each local vertex to centimetres.
      // Sample the actual end vertex, even if rounding shortened the path.
      const tip=level==='near'?p:p.map((v,i)=>area.base[i]+Math.round((v-area.base[i])*100)/100)
      assert.ok(Math.hypot(tip[0]-p[0],tip[1]-p[1])<=.0071)
      assert.ok(hits(...tip).some(y=>Math.abs(y-ground(...p)-.35)<.015),level+' '+area.id)
    }
    let probes=0,min=Infinity
    sample(span,(x,z)=>{
      const level=Math.max(...street(x,z))
      if(!Number.isFinite(level))return
      const under=hits(x,z,-1).filter(y=>y>level+.13)
      assert.ok(under.length,'missing soffit '+[area.id,x,z])
      probes++
      min=Math.min(min,Math.min(...under)-level)
    },.27)
    assert.ok(probes>=30 && min>=5,[level,area.id,probes,min].join(' '))
  }
})

// Intersect a downward-facing park triangle with an upward-facing road
// triangle in plan. The vertical gap is linear on the overlap polygon,
// so its minimum occurs at a vertex, including any edge intersections.
const orient=(a,b,p)=>(b.x-a.x)*(p.z-a.z)-(b.z-a.z)*(p.x-a.x)
function aboveRoad(face,[a,b,c]) {
  let points=face
  for(const [u,v] of [[a,b],[b,c],[c,a]]){
    const inside=[]
    let prev=points.at(-1),d=orient(u,v,prev)
    for(const p of points){
      const q=orient(u,v,p)
      if((q<=0)!==(d<=0))inside.push(prev.clone().lerp(p,d/(d-q)))
      if(q<=0)inside.push(p)
      prev=p
      d=q
    }
    if(inside.length<3)return Infinity
    points=inside
  }
  const det=orient(a,b,c)
  let min=Infinity
  for(const p of points){
    const y=a.y+((b.y-a.y)*orient(c,a,p)+(c.y-a.y)*orient(a,b,p))/det
    min=Math.min(min,p.y-y)
  }
  return min
}

test('the full width of every crossing clears both carriageways, paint and shoulders at all levels',()=>{
  const roadFaces=[]
  triangles([roadModel([1422723373,1422723374,1422723375,1429060366])],(a,b,c)=>{
    if(orient(a,b,c)<-1e-7)roadFaces.push([a,b,c])
  })
  const bounds=face=>new T.Box3().setFromPoints(face)
  const footprints=roadFaces.map(bounds)
  // Constrain only the horizontal axes when looking for vertical overlaps.
  for(const box of footprints){box.min.y=-Infinity; box.max.y=Infinity}
  const expected={cintanorte:5.23,cintabalboa:5.21,cintapaseo:5.24,cintasur:5.13}
  for(const [level,models] of allLevels)for(const [id,metres] of Object.entries(expected)){
    let min=Infinity
    triangles([models.get(id)],(a,b,c)=>{
      if(orient(a,b,c)<1e-7)return
      const face=[a,b,c],box=bounds(face)
      for(let i=0;i<roadFaces.length;i++)if(box.intersectsBox(footprints[i]))
        min=Math.min(min,aboveRoad(face,roadFaces[i]))
    })
    assert.ok(min>=5&&Math.abs(min-metres)<(level==='near' ? .005 : .02),[level,id,min,metres].join(' '))
  }
})

test('all nine tagged carriageways get their own pavement and broken lane lines',()=>{
  for(const [id,n] of laneCounts){
    const row=roads.find(r=>r[0]===id)
    assert.ok(row&&!row[2]&&!blocked.has(id))
    const mesh=roadModel([id])
    const p=mesh.geometry.attributes.position
    let raised=0
    for(let j=0;j<p.count;j++){
      const delta=p.getY(j)-ground(p.getX(j),p.getZ(j))-(.32+row[1]*.015)
      if(delta>.04)raised++
    }
    assert.ok(raised>=6*(n-1) && raised%(6*(n-1))===0,id+' lane division')
  }
})

test('surface controls stay local and grade changes remain continuous along the paths',()=>{
  const pads=read('models/skyline/cinta.grades.json').pads
  for(const {cell,ways,grade,margin,taper,ring} of pads){
    const [a,b,c,d]=cell
    for(const [x,z] of ring)assert.ok(Math.min(x-a,z-b,c-x,d-z)>=margin+taper)
    for(const id of ways)for(const [x,z] of route(id))
      assert.ok(Math.abs(ground(x,z)-grade)<.09,id+' apron')
  }
  for(const [x,z] of [[-850,-300],[-1800,1050],[-1300,0],[-1450,700]])
    assert.equal(ground(x,z),base(x,z))
  for(const [n,cut] of [...routes,[314352673],[583575374],...areas.flatMap(a=>a.paths.map(id=>[id]))]){
    let prev
    sample(cut?paired(route(n),cut):route(n),(x,z)=>{
      const h=ground(x,z)
      if(prev){
        const d=Math.hypot(x-prev.x,z-prev.z)
        const max=(cut||n===314352673||n===583575374) ? .068 : .085
        assert.ok(Math.abs(h-prev.h)<max*d+.0001,'grade '+[n,x,z])
      }
      prev={x,z,h}
    },.92)
  }
})
