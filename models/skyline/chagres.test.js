// Local 2026-12-26 Geofabrik Panama axes © OpenStreetMap contributors, ODbL 1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync, existsSync} from 'node:fs'
import {homedir} from 'node:os'
import {basename} from 'node:path'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const asset = ext => new URL('./chagres.'+ext,import.meta.url)
const file = readFileSync(asset('glb'))
const meta = JSON.parse(file.toString('utf8',20,20+file.readUInt32LE(12)))
const tile = JSON.parse(readFileSync(new URL('../../public/city/-8_-13.json',import.meta.url)))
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

const X=-14578.845, Z=-24658.40
const raw = new Map([
  [299929521,[[-79.6537901,9.1937615],[-79.6525446,9.1929887],[-79.6512903,9.1922205]]],
  [299929522,[[-79.6538592,9.1936676],[-79.6526063,9.1929106],[-79.6513568,9.1921368]]]
])
const axes=[...raw].map(([id,geo])=>{
  const road=tile.roads.find(w=>w[0]===id)
  assert.ok(road && road[2])
  const p=road[3].map(([x,z])=>new T.Vector3(x-X,0,z-Z)).sort((a,b)=>a.x-b.x)
  assert.equal(p.length,3)
  const first=p[0].distanceTo(p[1]),length=first+p[1].distanceTo(p[2])
  const turn=first/length
  function at(t,w=0) {
    const j=t<=turn ? 0 : 1
    const dir=p[j+1].clone().sub(p[j]).normalize()
    return p[j].clone().addScaledVector(dir,length*(j ? t-turn : t))
      .add(new T.Vector3(dir.z*w,0,-dir.x*w))
  }
  return {id,geo,p,length,turn,at}
})
const down = new T.Vector3(0,-1,0)
function top(point,from=15) {
  return new T.Raycaster(point.clone().setY(from),down).intersectObject(scene)[0]?.point.y
}
function near(actual,expected,tol=.009) {
  assert.ok(Math.abs(actual-expected)<tol,actual+' vs '+expected)
}
function level(t) {
  const d=t-.375
  return 11-d*d*(5.102222222222222+4.124444444444444*d)
}

test('native scene and GLB are local-path free with embedded uncompressed finishes',()=>{
  const native=readFileSync(asset('blend'))
  assert.equal(native.toString('ascii',0,7),'BLENDER')
  assert.equal(existsSync(asset('blend1')),false)
  for(const label of ['NW bent 07','SE bent 01','Mid SE flanged','Near NW weathered'])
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
  assert.ok(count<9000)
})

test('six tile controls match the PBF and the pavement, including symmetric 11.4 m ends',()=>{
  for(const {p,geo,length,turn,at} of axes) {
    assert.ok(length>323 && length<324)
    for(let i=0;i<3;i++) {
      const [lon,lat]=geo[i]
      const east=(lon+79.52)*109967, south=(8.97-lat)*110601
      assert.ok(Math.hypot(p[i].x+X-east,p[i].z+Z-south)<.01)
      const q=p[i].clone().setY([10.5,level(turn),8][i])
      assert.ok(vertices.some(v=>v.distanceTo(q)<.001),'missing tile vertex')
      if(i===1) continue
      for(const side of [-1,1]) {
        const outer=at(i/2,5.7*side).setY(q.y+1.05)
        assert.ok(vertices.some(v=>v.distanceTo(outer)<.001),'outer corner')
      }
    }
  }
})

test('two open lanes per direction, paired parapets and clear median gap',()=>{
  const [north,south]=axes
  for(let j=1;j<100;j++){
    const t=j/100
    const mid=north.at(t).lerp(south.at(t),.5)
    assert.equal(top(mid),undefined,'median obstruction at '+t)
    for (const {id,at,turn} of axes) {
      const offset=(id===299929521?1:-1)*.38*Math.min(t/turn,(1-t)/(1-turn))
      for(const w of [-3.52,-1.8,1.8,3.52]) near(top(at(t,w)),level(t),.052)
      for(const sign of [-1,1]) {
        near(top(at(t,sign*5.58+offset)),level(t)+1.05,.052)
        assert.equal(top(at(t,sign*5.72+offset)),undefined)
      }
    }
  }
})

test('each crown is over mapped water with white paint and a level top at 36 m ASL',()=>{
  function contains([x,z],ring) {
    let inside=false
    for(let i=1;i<ring.length;i++){
      const [a,b]=ring[i-1],[c,d]=ring[i]
      if ((b>z)!==(d>z) && x<a+(z-b)*(c-a)/(d-b)) inside=!inside
    }
    return inside
  }
  for(const {at} of axes) {
    const p=at(.375)
    assert.ok(tile.water.some(poly=>contains([p.x+X,p.z+Z],poly[0])))
    near(top(at(.375,1.8))+25,36,.022)
    for(const w of [-3.67,3.67]){
      const ray=new T.Raycaster(at(.25,w).setY(16),down)
      assert.equal(ray.intersectObject(scene)[0].object.material.name,'Paint')
    }
  }
})

test('14 bents with two grade-level columns each, cap and five girders per carriageway',()=>{
  const box=new T.Box3().setFromObject(scene)
  near(box.min.y,0,.0001)
  near(box.max.y,12.05,.0001)
  const feet=new Set(vertices.filter(p=>p.y===0).map(p=>[p.x,p.z].join(',')))
  assert.equal(feet.size,112)
  for(const {turn,at} of axes){
    for(const t of [.125,.25,.375,turn,.625,.75,.875]){
      for(const offset of [-2.88,2.88]){
        const base=at(t,offset)
        const hits=vertices.filter(v=>v.y===0 && v.distanceTo(base)<1.12)
        assert.ok(hits.length>=4)
        near(top(base,level(t)-1.82),level(t)-2.04,.01)
      }
      const under=new T.Raycaster(at(t,1.1).setY(1),new T.Vector3(0,1,0))
      near(under.intersectObject(scene)[0]?.point.y,level(t)-3.25,.01)
    }
    for(const w of [-4.16,-2.08,0,2.08,4.16]){
      const ray=new T.Raycaster(at(.19,w).setY(1),new T.Vector3(0,1,0))
      near(ray.intersectObject(scene)[0]?.point.y,level(.19)-2.04,.052)
    }
  }
})
