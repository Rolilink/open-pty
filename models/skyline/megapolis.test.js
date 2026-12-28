// Plan © OpenStreetMap contributors (ODbL 1.0). See megapolis.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync, readFileSync} from 'node:fs'
import {homedir} from 'node:os'
import {basename} from 'node:path'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const asset = ext => new URL('./megapolis.'+ext, import.meta.url)
const glb = readFileSync(asset('glb'))
const meta = JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)))
const {scene} = await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts = []
scene.traverse(obj => { if (obj.isMesh) parts.push(obj) })

test('editable scene and embedded binary are free of local paths and backups', () => {
  const native = readFileSync(asset('blend'))
  assert.equal(native.toString('ascii',0,7),'BLENDER')
  assert.equal(existsSync(asset('blend1')),false)
  for (const data of [native,glb]) {
    for (const marker of ['/Users/', '/private/', '/home/', homedir(), basename(homedir())]) {
      if (marker.length>=5) assert.ok(!data.includes(marker),'local metadata')
    }
  }
  for (const label of ['North pilasters','Mid Recessed balcony','Near Entry transoms','Faceted sky lounge'])
    assert.ok(native.includes(label))
  assert.match(meta.asset.copyright,/OpenStreetMap contributors/)
  assert.equal(meta.buffers.length,1)
  assert.ok(!meta.buffers[0].uri && !meta.images && !meta.textures && !meta.extensionsRequired)
})

test('one mesh, four opaque vertex-coloured finishes, indexed nondegenerate triangles', () => {
  assert.equal(meta.meshes.length,1)
  assert.deepEqual(parts.map(m=>m.material.name).sort(),['Concrete','Glass','Metal','Paint'])
  const triangle = new T.Triangle()
  let triangles = 0
  for (const {geometry:g,material:m} of parts) {
    assert.ok(m.vertexColors && !m.transparent && m.color.getHex()===0xffffff)
    const pos = g.attributes.position
    assert.ok(pos.count < 65536 && g.attributes.color.count===pos.count)
    for (const attr of Object.values(g.attributes)) assert.ok(attr.array.every(Number.isFinite))
    for (let i=0; i<g.index.count; i+=3) {
      triangle.setFromAttributeAndIndices(pos,g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2))
      assert.ok(triangle.getArea()>1e-7)
      triangles++
    }
  }
  assert.ok(triangles>1000 && triangles<16000)
})

test('all vertices stay in w366748212, clear of hospital, Decapolis and footbridge', () => {
  // WGS84 ring from Geofabrik Panama 2026-12-26. X east, Z south in GLB.
  const ring = [[-79.5182073,8.977578],[-79.5182062,8.9773112],[-79.5178978,8.9773124],
    [-79.5178675,8.9773124],[-79.5178372,8.9773124],[-79.5172928,8.9773146],
    [-79.5172939,8.9775816]].map(([lon,lat])=>[(lon+79.51775005)*109967,(lat-8.9774464)*110601])
  const bounds = new T.Box3().setFromObject(scene)
  assert.ok(Math.abs(bounds.min.y)<.001 && Math.abs(bounds.max.y-230)<.001)
  assert.ok(bounds.max.x<57.93 && bounds.min.z> -16.58 && bounds.max.z<15)
  assert.ok(bounds.max.x>50 && bounds.min.x< -50)
  for (const part of parts) {
    const pos = part.geometry.attributes.position
    for (let i=0; i<pos.count; i++) {
      const v = new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(part.matrixWorld)
      let inside = false
      for (let j=0; j<ring.length; j++) {
        const [x,y] = ring[j], [u,w] = ring[(j+1)%ring.length]
        if ((y> -v.z)!==(w> -v.z) && v.x<x+(-v.z-y)*(u-x)/(w-y)) inside=!inside
      }
      assert.ok(inside,'outside hotel plan at '+v.toArray())
    }
  }
})

function cast(x,n,h,dx,dn,dh) {
  const c = Math.cos(.00393), s = Math.sin(.00393)
  const toGL = (u,v,w)=>new T.Vector3(c*u-s*v,w,-s*u-c*v)
  const ray = new T.Raycaster(toGL(x,n,h),toGL(dx,dn,dh))
  return ray.intersectObject(scene,true)[0]?.distance
}
function near(actual,expected) {
  assert.ok(Math.abs(actual-expected)<.012,actual+' vs '+expected)
}

test('stepped roof, north ribs, southern balconies and end wall setbacks', () => {
  for (const [x,y,height] of [[0,0,230],[33,1,228.45],[-40,2,217.65],[21,7,218],[48,3,39.4]])
    near(cast(x,y,240,0,0,-1),240-height)
  near(cast(10,20,100,0,-1,0),20-12.94)
  near(cast(4,-20,39+175/51-.14,0,1,0),20-13.21)
  near(cast(55,-4,100,-1,0,0),55-47.35)
})

test('Boulevard entrance has round columns, recessed glazing and a separate bridge threshold', () => {
  near(cast(-34,-20,2,0,1,0),20-13.99)
  near(cast(-12.9,-20,6,0,1,0),20-14.67)
  near(cast(-12.9,-20,2,0,1,0),20-10.1)
  near(cast(2, -20,10.9,0,1,0),20-14.49)
})
