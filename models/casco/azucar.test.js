import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename } from 'node:path'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const file=ext=>readFileSync(new URL('./azucar.'+ext,import.meta.url))
const glb=file('glb')
const {scene}=await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts=[]
scene.traverse(o=>{if (o.isMesh) parts.push(o)})
const angle=T.MathUtils.degToRad(88.017274023)
const up=new T.Vector3(0,1,0)
const local=(x,y,s)=>new T.Vector3(x,y,s).applyAxisAngle(up,angle)
const map=(lon,lat,y=0)=>new T.Vector3(
  (lon+79.50839651895568)*109967,y,(9.040977794052496-lat)*110601)
const cast=(p,d)=>new T.Raycaster(p,d).intersectObject(scene)[0]
const roof=(x,s)=>cast(local(x,25,s),new T.Vector3(0,-1,0))?.point.y
const near=(a,b,e=.03)=>assert.ok(Math.abs(a-b)<e,`${a} differs from ${b}`)

test('Pan de Azúcar has editable named parts, three detail levels and portable files',()=>{
  const blend=file('blend')
  assert.equal(blend.toString('ascii',0,7),'BLENDER')
  for (const part of ['Round median shafts','Rounded station vault','Transfer deck and lift lobbies',
    'Mid Exposed red utility main','Near West street treads','East lift core']) {
    assert.ok(blend.includes(part),part)
  }
  for (const data of [blend,glb]) {
    for (const s of ['/Users/','/home/','/private/tmp/',homedir(),basename(homedir())]) {
      if (s.length>3) assert.ok(!data.includes(s),'unexpected workstation metadata')
    }
  }
  const doc=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)))
  assert.ok(doc.asset.copyright.includes('OpenStreetMap'))
  assert.ok(!doc.images && !doc.extensionsRequired && doc.buffers.every(b=>!b.uri))
  assert.equal(doc.meshes.flatMap(m=>m.primitives).length,4)
})

test('four vertex-coloured finishes retain metric geometry and a level origin',()=>{
  assert.deepEqual(parts.map(m=>m.name).sort(),['Concrete','Glass','Metal','Paint'])
  let tris=0, radius=0
  for (const mesh of parts) {
    const {attributes:{position:p,normal,color},index}=mesh.geometry
    assert.ok(mesh.material.vertexColors && !mesh.material.map)
    for (const a of [p,normal,color]) {
      assert.equal(a.count,p.count)
      assert.ok(a.array.every(Number.isFinite))
    }
    assert.ok(index.array.every(i=>i<p.count))
    tris+=index.count/3
    const verts=Array.from({length:p.count},(_,i)=>
      new T.Vector3().fromBufferAttribute(p,i).applyMatrix4(mesh.matrixWorld))
    for (const v of verts) radius=Math.max(radius,Math.hypot(v.x,v.z))
    const t=new T.Triangle()
    for(let j=0;j<index.count;j+=3) {
      t.setFromPointsAndIndices(verts,index.getX(j),index.getX(j+1),index.getX(j+2))
      assert.ok(t.getArea()>1e-7)
    }
  }
  assert.ok(tris<15000 && radius<61)
  const bounds=new T.Box3().setFromObject(scene)
  near(bounds.min.y,0)
  near(bounds.max.y,23.5)
})

const down = new T.Vector3(0,-1,0)
const floorAt = (x,h,s)=>cast(local(x,h,s),down)?.point.y

test('all 36 w581765112 corners, two lift shafts and the mapped crossing',()=>{
  const verts=parts.flatMap(m=>{
    const p=m.geometry.attributes.position
    return Array.from({length:p.count},(_,i)=>new T.Vector3()
      .fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld))
  })
  const outline=[
    [-79.5085309,9.0405965], [-79.5085378,9.0406424], [-79.5085383,9.0407148],
    [-79.5085356,9.0408845], [-79.5085329,9.0409788], [-79.5085272,9.0410501],
    [-79.5085186,9.0411086], [-79.5085166,9.0411654], [-79.5085129,9.0412735],
    [-79.5085057,9.0413136], [-79.5084891,9.0413707], [-79.5084644,9.0414179],
    [-79.5084213,9.0414547], [-79.5083868,9.0414676], [-79.50838,9.0414701],
    [-79.50834,9.0414679], [-79.5083156,9.0414524], [-79.508278,9.0414099],
    [-79.5082616,9.0413623], [-79.5082542,9.0413114], [-79.5082546,9.0412565],
    [-79.5082587,9.0411578], [-79.5082613,9.0410934], [-79.5082637,9.041029],
    [-79.5082911,9.0406663], [-79.5082981,9.0406104], [-79.5083093,9.0405754],
    [-79.5083254,9.0405411], [-79.5083528,9.0405106], [-79.5083835,9.0404909],
    [-79.5084143,9.0404855], [-79.5084319,9.0404871], [-79.5084427,9.0404881],
    [-79.5084725,9.0405035], [-79.508496,9.0405262], [-79.508518,9.0405584],
  ]
  for(const p of outline) assert.ok(verts.some(v=>v.distanceTo(map(...p,18.42))<.014))
  near(roof(0,0),23.5)
  for(const p of [[-79.5085628,9.0412641],[-79.5082085,9.0411038]]){
    near(cast(map(...p,-1),up)?.point.y,0)
    near(cast(map(...p,12),down)?.point.y,10.24)
  }
  for(const p of [[-79.5085663,9.0411668],[-79.5085166,9.0411654],[-79.5082587,9.0411578],[-79.5082062,9.0411563]]){
    near(cast(map(...p,8),down)?.point.y,6.65)
    near(cast(map(...p,8),up)?.point.y,9.57)
  }
})

// Intersect every triangle with an oriented box per segment. Only
// the 1 cm bearing contact tolerance is omitted under the rail slabs.
function clear(line,half,low,high){
  for(let i=1;i<line.length;i++){
    const a=line[i-1], v=line[i].clone().sub(a)
    const rotation=new T.Quaternion().setFromUnitVectors(v.clone().normalize(),new T.Vector3(1,0,0))
    const envelope=new T.Box3(new T.Vector3(0,low,-half),new T.Vector3(v.length(),high,half))
    for(const {geometry:{attributes:{position:p},index},matrixWorld} of parts){
      const vs=Array.from({length:p.count},(_,j)=>new T.Vector3()
        .fromBufferAttribute(p,j).applyMatrix4(matrixWorld).sub(a).applyQuaternion(rotation))
      const tri=new T.Triangle()
      for(let j=0;j<index.count;j+=3){
        tri.setFromPointsAndIndices(vs,index.getX(j),index.getX(j+1),index.getX(j+2))
        assert.ok(!envelope.intersectsTriangle(tri),'intrusion into travel corridor')
      }
    }
  }
}

test('both covered Line 1 alignments clear the platforms and canopy',()=>{
  for(const points of [
    [[-53.778,3.293],[39.423,3.738],[54.383,4.341]],
    [[54.185,-.805],[39.281,-1.52],[-40.001,-1.937],[-54.382,-2.01]]
  ]) clear(points.map(([x,s])=>local(x,0,s)),1.675,10.41,18)
  for(const x of [-43,-22,-1,28,44])for(const s of [-1.6,3.62]) near(floorAt(x,12,s),10.4)
  for(const x of [-40,-25,0,19,43])for(const s of [-5.07,6.75]) near(floorAt(x,15,s),13.04)
})

test('both Transístmica carriageways and west service lane have 5 m clearance',()=>{
  const tile=JSON.parse(readFileSync(new URL('../../public/city/0_-4.json',import.meta.url)))
  for(const id of [1327078385,1327078386,1262591444,1327078383,1327078384,1327078387,1427235708,559463923]){
    const [,width,,points]=tile.roads.find(row=>row[0]===id)
    clear(points.map(([x,z])=>new T.Vector3(x-1276,0,z+7850.215)),width/2,-.01,5)
  }
})

test('opposed street flights and both platform stairs have continuous treads and headroom',()=>{
  for(const [a,b,s,low,high,n] of [
    [-7.616,14,-19.398,0,6.65,40],[54.124,31.34,20.56,0,6.65,40],
    [14,0,-7.52,6.65,13.04,38],[14,0,8.72,6.65,13.04,38]
  ]){
    for(let i=0;i<n;i++){
      const x=a+(b-a)*(i+.5)/n,h=low+(high-low)*(i+1)/n
      near(floorAt(x,h+.22,s+.54),h,.005)
      assert.ok((cast(local(x,h+.02,s+.54),up)?.point.y??Infinity)-h>2.1)
    }
  }
  near(cast(map(-79.5085752,9.0409151,1).add(local(.08,0,.48)),down).point.y,6.65/40)
  near(cast(map(-79.5081926,9.0414604,1).add(local(-.08,0,.48)),down).point.y,6.65/40)
})
