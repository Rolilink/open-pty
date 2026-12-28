// Geofabrik Panama 2026-12-26, © OpenStreetMap contributors ODbL. See andes.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync, existsSync} from 'node:fs'
import {homedir} from 'node:os'
import {basename} from 'node:path'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const asset = ext => new URL('./andes.'+ext,import.meta.url)
const file = readFileSync(asset('glb'))
const doc = JSON.parse(file.toString('utf8',20,20+file.readUInt32LE(12)))
const {scene} = await new GLTFLoader().parseAsync(
  file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'')
scene.updateMatrixWorld(true)
const meshes=[]
scene.traverse(o=>{ if(o.isMesh) meshes.push(o) })

// (x,y,z) in station grid across to NE, along to NW, height above shared pad.
const s=.519, c=Math.sqrt(1-s*s)
const world=(x,y,z)=>new T.Vector3(c*x-s*y,z,-s*x-c*y)
const up=new T.Vector3(0,1,0)
function near(actual,expected,tol=.009) {
  assert.ok(Math.abs(actual-expected)<tol,actual+' versus '+expected)
}
function top(x,y,h=30) {
  return new T.Raycaster(world(x,y,h),up.clone().negate()).intersectObject(scene)[0]?.point.y
}
function clear(from,to,label) {
  const d=to.clone().sub(from)
  const ray=new T.Raycaster(from,d.clone().normalize(),0,d.length())
  const hit=ray.intersectObject(scene)[0]
  assert.ok(!hit,label+' blocked '+hit?.point.toArray())
}

test('source and export contain named parts and no local paths or backups',()=>{
  const native=readFileSync(asset('blend'))
  assert.equal(native.toString('ascii',0,7),'BLENDER')
  for(const key of ['Median pier pairs','Mid West street stairs','Near East corridor glazing',
    'Vault with daylight strip','Zona Paga I','Zona Paga R']) assert.ok(native.includes(key))
  for(const bytes of [native,file]) for(const marker of ['/Users/','/private/','/home/',homedir(),basename(homedir())])
    if(marker.length>=5) assert.ok(!bytes.includes(marker),'machine metadata')
  assert.equal(existsSync(asset('blend1')),false)
  assert.match(doc.asset.copyright,/OpenStreetMap/)
  assert.ok(!doc.images && !doc.textures && !doc.extensionsRequired && !doc.buffers[0].uri)
})

test('four self-contained finishes, valid indexed triangles and Y-up bounds',()=>{
  assert.deepEqual(meshes.map(m=>m.material.name).sort(),['Concrete','Glass','Metal','Paint'])
  assert.equal(doc.meshes.length,1)
  const t=new T.Triangle()
  let count=0
  for(const {geometry:g,material:m} of meshes) {
    assert.ok(m.vertexColors && g.index && g.attributes.position.count<65536)
    for(const a of Object.values(g.attributes)) assert.ok(a.array.every(Number.isFinite))
    for(let i=0;i<g.index.count;i+=3) {
      t.setFromAttributeAndIndices(g.attributes.position,g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2))
      assert.ok(t.getArea()>1e-7)
      count++
    }
  }
  assert.ok(count<22500)
  const bounds=new T.Box3().setFromObject(scene)
  near(bounds.min.y,0)
  near(bounds.max.y,22.65)
  for(const along of [-53,-32,-10,0,25,52]) near(top(0,along),22.65)
  assert.ok(top(14.55,0)>18 && top(14.55,35)===undefined)
})

test('both PBF track prisms clear through 17.5 m with bearings at 10.4 m',()=>{
  // Relative east and north control points of w1434636880, w1434636883.
  const axes=[
    [[-30.09,45.52],[17.75,-33.23],[26.39,-47.18]],
    [[30.91,-44],[-17.28,35.31],[-24.53,47.83]]
  ]
  const box=new T.Box3(), t=new T.Triangle()
  for(const axis of axes) for(let i=1;i<axis.length;i++) {
    const [x,n]=axis[i-1], [u,v]=axis[i]
    const len=Math.hypot(u-x,v-n)
    const dx=(u-x)/len,dn=(v-n)/len
    box.set(new T.Vector3(-1.675,10.402,0),new T.Vector3(1.675,17.5,len))
    for(const {geometry:g,matrixWorld} of meshes) {
      const p=g.attributes.position
      const vectors=Array.from({length:p.count},(_,j)=>{
        const point=new T.Vector3().fromBufferAttribute(p,j).applyMatrix4(matrixWorld)
        const e=point.x-x, north=-point.z-n
        return new T.Vector3(e*dn-north*dx,point.y,e*dx+north*dn)
      })
      for(let k=0;k<g.index.count;k+=3) {
        t.set(vectors[g.index.getX(k)],vectors[g.index.getX(k+1)],vectors[g.index.getX(k+2)])
        assert.ok(!box.intersectsTriangle(t),'obstruction in train volume')
      }
    }
  }
  for(const x of [-2.07,3.56]) for(const y of [-39,-13,13,39]) near(top(x,y,13),10.4)
  for(const y of [-40,0,40]) {
    near(top(-5,y,14),13)
    near(top(6.5,y,14),13)
  }
})

test('covered arterial lanes and bus services stay open at road level',()=>{
  for(const [name,a,b,half] of [
    ['w1317721365',[-6.48,52.24],[-8.87,-50.28],4.8],
    ['w1317721362',[8.4,-50.13],[9.19,49.16],4],
    ['w1427235709',[-18.62,30.51],[-18.55,11.6],1.8],
    ['w1427235711',[-14.15,145.85],[-18.62,30.51],1.8],
    ['w1427235710',[-18.55,11.6],[-17.71,-31.06],1.8],
    ['w1317721360',[16.69,11.71],[16.91,29.82],1.8],
    ['w1317721359',[16.91,29.82],[15.70,97.43],1.8],
    ['w1262675175',[15.30,-63.96],[16.69,11.71],1.8],
  ]) for(const offset of [-half,0,half]) for(const height of [.3,2.3,4.5]) {
    clear(world(a[0]+offset,a[1],height),world(b[0]+offset,b[1],height),name)
  }
})

test('all twelve mapped bus stops are sheltered and clear at pedestrian height',()=>{
  for(const [y,x] of [[125.28,-25.43],[98.1,-25.54],[69.69,-25.03],[42.42,-25.54],
    [14.58,-25.71],[-14.23,-25.95],[95.12,23.71],[66.55,23.61],[39.89,23.49],
    [-42,23.45],[-14.76,23.76],[10,23.61]]) {
    near(top(x,y,5),4.53)
    clear(world(x,y,0),world(x,y,2.4),'shelter')
  }
})

test('both galleries connect through the bridges and descend to grade',()=>{
  for(const [x,v,y,d] of [[-12.3,-34.52,29.72,1],[12.68,33.25,11.76,-1]]) {
    clear(world(x,-12.1,14.5),world(Math.sign(x)*8,-12.1,14.5),'upper entry')
    clear(world(x,10.9,8),world(x,17.2,8),'lower entry')
    clear(world(x,17.2,8),world(v+1,17.2,8),'bridge corridor')
    clear(world(v+1,17.2,8),world(v+1,y,8),'street exit')
    for(const [across,start,dir,h] of [[x,-9,1,13],[v+1,y,d,6.5]]) {
      for(let step=0;step<39;step++) {
        const along=start+dir*(7.2*Math.floor(step/13)+(step%13+.5)*5.4/13)
        const z=h-step/6
        near(top(across,along,z+1),z)
        clear(world(across,along,z+.02),world(across,along,z+2.1),'stair headroom')
      }
    }
  }
})
