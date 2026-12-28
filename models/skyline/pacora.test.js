// Local 2026-12-26 Geofabrik Panama axes © OpenStreetMap contributors, ODbL 1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync, existsSync} from 'node:fs'
import {homedir} from 'node:os'
import {basename} from 'node:path'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const asset = ext => new URL('./pacora.'+ext,import.meta.url)
const file = readFileSync(asset('glb'))
const meta = JSON.parse(file.toString('utf8',20,20+file.readUInt32LE(12)))
const tile = JSON.parse(readFileSync(new URL('../../public/city/13_-8.json',import.meta.url)))
const {scene} = await new GLTFLoader().parseAsync(
  file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'')
scene.updateMatrixWorld(true)
const parts=[],vertices=[]
scene.traverse(obj=>{
  if (!obj.isMesh) return
  parts.push(obj)
  const pos=obj.geometry.attributes.position
  for(let i=0;i<pos.count;i++)
    vertices.push(new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(obj.matrixWorld))
})


const X=26678.165, Z=-14568.735
const axes=[
  [173470530,[[-79.2779084,9.1014777],[-79.2768858,9.1019126]]],
  [473924313,[[-79.2779319,9.1015937],[-79.2769676,9.1020147]]],
  [1454375273,[[-79.2778963,9.101432],[-79.276865,9.1018584]]]
].map(([way,geo])=>{
  const road=tile.roads.find(r=>r[0]===way)
  assert.ok(road && road[2] && road[3].length===2)
  const [a,b]=road[3].map(([x,z])=>new T.Vector3(x-X,0,z-Z)).sort((u,v)=>u.x-v.x)
  const axis=b.clone().sub(a), width=new T.Vector3(axis.z,0,-axis.x).normalize()
  const at=(t,w=0)=>a.clone().addScaledVector(axis,t).addScaledVector(width,w)
  const bias=t=>way===173470530 ? .425*(1-t) : 0
  return {way,geo,at,bias,width}
})
const [east,west,foot]=axes
const down = new T.Vector3(0,-1,0)
function top(point,from=15) {
  return new T.Raycaster(point.clone().setY(from),down).intersectObject(scene)[0]?.point.y
}
function near(actual,expected,tol=.009) {
  assert.ok(Math.abs(actual-expected)<tol,actual+' vs '+expected)
}
test('native scene and GLB are local-path free with embedded uncompressed finishes',()=>{
  const native=readFileSync(asset('blend'))
  assert.equal(native.toString('ascii',0,7),'BLENDER')
  assert.equal(existsSync(asset('blend1')),false)
  for(const label of ['Eastbound bent 3','Westbound bent 1','Mid Dark railing','Near Railing collars'])
    assert.ok(native.includes(label))
  for(const data of [native,file]) for(const marker of ['/Users/','/private/','/home/',homedir(),basename(homedir())])
    if(marker.length>=5) assert.ok(!data.includes(marker),'private metadata')
  assert.match(meta.asset.copyright,/OpenStreetMap/)
  assert.equal(meta.buffers.length,1)
  assert.ok(!meta.buffers[0].uri && !meta.images && !meta.textures && !meta.extensionsRequired)
  assert.equal(meta.meshes.length,1)
  assert.deepEqual(parts.map(m=>m.material.name).sort(),['Concrete','Metal','Paint','Pavement'])
  const tri=new T.Triangle()
  let count=0
  for(const {geometry:g,material:m} of parts) {
    assert.ok(m.vertexColors && !m.transparent && g.index && g.attributes.position.count<65536)
    for(const attr of Object.values(g.attributes)) assert.ok(attr.array.every(Number.isFinite))
    for(let i=0;i<g.index.count;i+=3) {
      tri.setFromAttributeAndIndices(g.attributes.position,g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2))
      assert.ok(tri.getArea()>1e-8)
      count++
    }
  }
  assert.ok(count<12000)
})

function height(t) {
  const q=t-.75
  return 7.10-q*q*(76-16*q)/45
}
function vertex(p) {
  assert.ok(vertices.some(v=>v.distanceTo(p)<.001),'missing tie '+p.toArray())
}

test('all six end vertices match the tile, PBF and specified elevations',()=>{
  for(const r of axes) for(const t of [0,1]) {
    const [lon,lat]=r.geo[t], p=r.at(t)
    const dx=p.x+X-(lon+79.52)*109967,dz=p.z+Z-(8.97-lat)*110601
    assert.ok(Math.hypot(dx,dz)<.01,'tile vs PBF '+r.way)
    const roadY=t===0 ? 6 : 7
    vertex(p.setY(roadY+(r===foot ? .14 : 0)))
    if(r!==foot) {
      const sides=[-4.6,4.6].map(w=>r.at(t,w+r.bias(t)).setY(roadY+.91))
      sides.forEach(vertex)
      near(sides[0].distanceTo(sides[1]),9.20)
    }
  }
})

test('twin 9.2 m decks keep four lanes open, painted and separated',()=>{
  for(let i=1;i<64;i++) {
    const t=i/64
    assert.equal(top(east.at(t).lerp(west.at(t),.5)),undefined)
    for(const r of [east,west]) {
      for(const side of [-1,1]) {
        near(top(r.at(t,side*1.72)),height(t),.017)
        near(top(r.at(t,side*3.62)),height(t),.017)
        near(top(r.at(t,side*4.5+r.bias(t))),height(t)+.91,.011)
        const stripe=new T.Raycaster(r.at(t,side*3.49).setY(10),down)
        assert.equal(stripe.intersectObject(scene)[0]?.object.material.name,'Paint')
      }
    }
  }
  for(const r of [east,west]) vertex(r.at(.75).setY(7.1))
})

test('walkway runs continuously alongside the southern barrier with a single metal top rail',()=>{
  for(let i=1;i<64;i++) {
    const t=i/64
    for(const w of [-.77,0]) near(top(foot.at(t,w)),height(t)+.14,.011)
    // A perpendicular offset towards the road is on a skewed cross-section.
    // Its grade is bounded by the two independent chainages at that point.
    const p=foot.at(t,.77)
    const u=new T.Line3(east.at(0),east.at(1)).closestPointToPointParameter(p,true)
    const h=top(p)-.14
    assert.ok(h>=Math.min(height(t),height(u))-.010 && h<=Math.max(height(t),height(u))+.001)
    const rail=foot.at(t,-.936)
    near(top(rail),height(t)+1.3,.011)
    const hits=new T.Raycaster(rail.clone().setY(10),down).intersectObject(scene)
    assert.equal(hits[0].object.material.name,'Metal')
    near(top(foot.at(t,-1.022)),height(t)+.93,.011)
    assert.equal(top(foot.at(t,-1.05)),undefined)
    // Check the full width from the kerb to the traffic barrier at each chainage.
    const inner=east.at(t,east.bias(t)-4.60)
    const outer=foot.at(t,-.81)
    const clear=inner.clone().sub(outer).dot(east.width)
    assert.ok(clear>1.80 && clear<2.64)
    for(const f of [.08,.52,.94])
      near(top(inner.clone().lerp(outer,f)),height(t)+.14,.011)
  }
  vertex(foot.at(.75,-.987).setY(8.40))
})

test('six bents and twelve column bases meet the 6 m datum, with girders overhead',()=>{
  const bounds=new T.Box3().setFromObject(scene)
  near(bounds.min.y,0,.0001)
  near(bounds.max.y,8.4,.0001)
  const corners=vertices.filter(v=>v.y===0)
  assert.equal(new Set(corners.map(p=>[p.x,p.z].join(','))).size,48)
  for(const r of [east,west]){
    for(const t of [.25,.50,.75]){
      for(const w of r===east ? [-2.91,2.18] : [-2.25,2.25]){
        const feet=corners.filter(p=>p.distanceTo(r.at(t,w))<.92)
        assert.equal(new Set(feet.map(v=>v.toArray().join(','))).size,4)
      }
      const up=new T.Raycaster(r.at(t,.9).setY(1),new T.Vector3(0,1,0))
      near(up.intersectObject(scene)[0]?.point.y,height(t)-2.56,.005)
    }
    for(const w of [-3.12,-1.56,0,1.56,3.12]){
      const up=new T.Raycaster(r.at(.41,w).setY(1),new T.Vector3(0,1,0))
      near(up.intersectObject(scene)[0]?.point.y,height(.41)-1.59,.012)
    }
  }
})

test('pedestrian landing triangles tie directly to the two skew path ends',()=>{
  for(const [way,t] of [[1454375274,0],[1454375272,1]]) {
    const [,width,,points]=tile.roads.find(w=>w[0]===way)
    const [a,b]=points.map(([x,z])=>new T.Vector3(x-X,0,z-Z))
    near(foot.at(t).distanceTo(t ? a : b),0)
    const tangent=b.clone().sub(a).normalize()
    const north=new T.Vector3(tangent.z,0,-tangent.x)
    for(const side of t ? [-1] : [-1,1]){
      const landing=foot.at(t).addScaledVector(north,side*width/2)
      vertex(landing.setY(6.14+t))
      const corner=side<0 ? foot.at(t,-.81) : east.at(t,east.bias(t)-4.6)
      const centroid=foot.at(t).add(landing).add(corner).divideScalar(3)
      near(top(centroid),6.14+t,.001)
    }
  }
})
