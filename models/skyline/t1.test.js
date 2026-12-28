// Survey checks © OpenStreetMap contributors (ODbL). See t1.md.
import assert from 'node:assert/strict'
import test from 'node:test'
import {readFileSync, existsSync} from 'node:fs'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {terminal} from '../tocumen/survey.js'

const file = ext => new URL('./t1.'+ext,import.meta.url)
const bytes = readFileSync(file('glb'))
const gltf = JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)))
const {scene} = await new GLTFLoader().parseAsync(
  bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')
scene.updateMatrixWorld(true)
const meshes = []
scene.traverse(o => { if (o.isMesh) meshes.push(o) })

// Shared 29.6° T2 frame. No viewer-side yaw, scale or global y offset in GLB.
function point(u,v,h) {
  const angle = T.MathUtils.degToRad(29.6)
  const c = Math.cos(angle), s = Math.sin(angle)
  return new T.Vector3(0.129*109967-14610.506+u*s+v*c,h,-0.093*110601+10848.442-u*c+v*s)
}
function level(u,v,y=70,up=false) {
  const ray = new T.Raycaster(point(u,v,y),new T.Vector3(0,up ? 1 : -1,0))
  return ray.intersectObject(scene)[0]?.point.y
}
function near(x,y,eps=0.006) {
  assert.ok(Math.abs(x-y)<eps, x+' versus '+y)
}

test('T1 ships one self-contained indexed GLB and a native file without a backup', () => {
  assert.ok(readFileSync(file('blend')).length>50000)
  assert.equal(existsSync(file('blend1')),false)
  assert.equal(meshes.length,1)
  assert.equal(gltf.buffers.length,1)
  assert.ok(!gltf.buffers[0].uri && !gltf.images && !gltf.textures)
  assert.ok(!JSON.stringify(gltf).includes('/Users/'))
  const [{geometry:g,material}] = meshes
  assert.ok(material.vertexColors && g.index.count/3<25000)
  assert.ok(g.attributes.position.count<65536)
  for (const attr of Object.values(g.attributes)) assert.ok(attr.array.every(Number.isFinite))
  const triangle = new T.Triangle()
  for (let i=0; i<g.index.count; i+=3) {
    triangle.setFromAttributeAndIndices(g.attributes.position,g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2))
    assert.ok(triangle.getArea()>1e-8)
  }
  const bounds = new T.Box3().setFromObject(scene)
  near(bounds.min.y,0)
  near(bounds.max.y,48.2)
})

test('three exact T2 tie points and w1329439518 passage remain connected and clear', () => {
  const {position} = meshes[0].geometry.attributes
  for (const [u,v] of terminal.slice(-3)) {
    const expected = point(u,v,12.86)
    let delta = Infinity
    for (let i=0; i<position.count; i++)
      delta = Math.min(delta,new T.Vector3().fromBufferAttribute(position,i).distanceTo(expected))
    assert.ok(delta<0.002, 'T2 roof gap '+delta)
  }
  near(level(350,60),12.86)
  near(level(350,60,0.4,true),5.35)
  assert.equal(level(341,60),undefined)
})

test('all seven mapped buildings and the flared tower have roofs at their surveyed centres', () => {
  for (const [x,z,h] of [[400,50,12.86],[515,188,18.83],[456,224,11.65],[407,275,14.68],
    [742,230,11.65],[796,273,14.68],[995,106,14.58],[661,187,48.2]]) near(level(x,z),h)
})

test('34 distinct mapped boarding bridge heads reach the aircraft side', () => {
  const cabs = [
    [1341575639,434.87,185.56], [1341575640,411.18,206.98],
    [1341575641,377.43,239.22], [1341575642,352.58,264.87],
    [1341575643,355.32,297.58], [1341575644,366.55,313.37],
    [1341575645,401.17,323.89], [1341575646,436.21,306.7],
    [1341575647,485.77,265.83], [1341575648,532.58,262.97],
    [1341575649,574.71,263.3], [1341575650,611.23,259.69],
    [1341575651,655.26,256.21], [1341575652,699.38,255.11],
    [1341575653,758.64,275.09], [1341575654,776.86,310.98],
    [1341575655,807.07,312.32], [1341575656,835.37,304.06],
    [1341575657,844.09,276.81], [1341575658,833.56,244.19],
    [1341575659,805.56,230.26], [1341575660,765.25,194.44],
    [1341575661,907.25,141.09], [1341575662,954.62,137.95],
    [1341576942,996.86,153.66], [1341576943,1038.27,142.44],
    [1341576944,1095.04,157.87], [1341576945,1124.26,151.78],
    [1341576946,1125.58,71.14], [1341576947,1091.15,72.51],
    [1341576948,1047.42,71.83], [1341576949,1005.01,71.53],
    [1341576950,960.91,73.31], [1341576951,918.47,67.87],
  ]
  assert.equal(new Set(cabs.map(c=>c[0])).size,34)
  for (const [way,x,z] of cabs)
    assert.ok(Math.abs(level(x,z)-7.64)<0.005,'missing cab w'+way)
})

test('w885494031 deck, canopy headroom, arrival lanes and merge clearance', () => {
  const start = point(487.66,123.35,6.32), end = point(660.95,121.30,6.32)
  const dir = end.clone().sub(start).normalize()
  const across = new T.Vector3(-dir.z,0,dir.x)
  for (const side of [-4.92,0,4.92]) {
    const p = start.clone().addScaledVector(across,side)
    for (const y of [6.58,11.1]) {
      p.y = y
      const ray = new T.Raycaster(p,dir,0,start.distanceTo(end))
      assert.equal(ray.intersectObject(scene).length,0)
    }
  }
  for (const t of [0.001,0.3,0.68,0.999]) {
    const x = 487.66+t*173.29, z = 123.35-t*2.05
    near(level(x,z+1,7),6.32)
    near(level(x,z,9,true),16.05,0.5)
  }
  for (const path of [
    [[474.16,101.23],[475.28,108.54],[478.44,115.9],[483.62,119.66],[488.02,120.73],[498.49,120.62],[505.11,120.52],[591.04,119.16],[676.93,117.8],[685.98,117.66],[690.77,117.65],[695.7,116.54],[698.46,114.73],[699.79,112.61],[703.03,106.61]],
    [[478.79,108.5],[481.92,112.82],[486.97,116.22],[493.15,119.08],[498.49,120.62]],
  ]) for (let i=1; i<path.length; i++) {
    const a = point(...path[i-1],2), b = point(...path[i],2)
    const d = b.clone().sub(a).normalize()
    for (const offset of [-2,0,2]) {
      const from = a.clone().addScaledVector(new T.Vector3(-d.z,0,d.x),offset)
      assert.equal(new T.Raycaster(from,d,0,a.distanceTo(b)).intersectObject(scene).length,0)
    }
  }
})
