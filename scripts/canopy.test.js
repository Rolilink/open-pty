import test from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import {buildWoodland} from '../src/canopy.js'

const flat = () => 0
const slope = (x,z) => 10 + .6*x - .4*z
const down = new T.Vector3(0,-1,0)

test('empty and zero-size inputs make no geometry or ray hits',()=>{
  for (const rows of [[],[[1,2,0,5],[4,5,3,0]]]) {
    const mesh = buildWoodland(T,rows,()=>assert.fail('no ground sample expected'))
    assert.equal(mesh.geometry.index.count,0)
    assert.equal(mesh.geometry.boundingSphere.radius,0)
    assert.deepEqual(new T.Raycaster(new T.Vector3(0,5,0),down).intersectObject(mesh),[])
    mesh.geometry.dispose()
  }
})

test('one opaque batch per tile with independent bounds, picking and eviction',()=>{
  const near = buildWoodland(T,[[0,0,3,9]],flat)
  const far = buildWoodland(T,[[21000,-26000,.05,.15]],()=>-2)
  const camera = new T.PerspectiveCamera(50,1,.1,100)
  camera.position.set(0,4,20)
  camera.updateMatrixWorld()
  const frustum = new T.Frustum().setFromProjectionMatrix(
    new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
  assert.ok(frustum.intersectsObject(near))
  assert.ok(!frustum.intersectsObject(far))
  for (const mesh of [near,far]) {
    assert.ok(mesh.isMesh && mesh.frustumCulled && !mesh.castShadow)
    assert.equal(mesh.children.length,0)
    assert.ok(mesh.material.isMaterial && mesh.material.vertexColors)
    assert.equal(mesh.material.transparent,false)
    assert.equal(mesh.material.side,T.FrontSide)
    assert.equal(mesh.geometry.groups.length,0)
  }
  const ray = new T.Raycaster(new T.Vector3(21000.007,80,-26000.003),down)
  const hits = ray.intersectObjects([near,far])
  assert.equal(hits.length,1)
  assert.equal(hits[0].object,far)
  assert.ok(hits[0].point.y > -2 && hits[0].point.y <= -1.85)
  // Three can report multiple adjacent faces when the ray lands on an edge.
  ray.ray.origin.set(21000,80,-26000)
  const center = ray.intersectObject(far)
  assert.ok(center.length && center.every(hit=>hit.point.distanceTo(center[0].point)<1e-6))
  ray.ray.origin.x += .06
  assert.deepEqual(ray.intersectObjects([near,far]),[])
  const disposed = []
  for (const mesh of [near,far]) mesh.material.addEventListener('dispose',()=>disposed.push(mesh))
  near.geometry.dispose()
  assert.deepEqual(disposed,[near])
  far.geometry.dispose()
  assert.deepEqual(disposed,[near,far])
})

test('each position retains its silhouette and colour when tiles are reordered',()=>{
  const a = Object.freeze([17,3,4,9]), b = Object.freeze([-15,-3,5,14])
  const single = buildWoodland(T,[a],slope).geometry
  const both = buildWoodland(T,Object.freeze([b,a]),slope).geometry
  for (const attr of ['position','color','normal']) {
    const expected = single.attributes[attr].array
    assert.deepEqual(both.attributes[attr].array.slice(-expected.length),expected)
  }
  single.dispose()
  both.dispose()
})

test('closed crowns stay inside their estimates and sparse stems reach below sloping grade',()=>{
  let stems = 0
  const point = new T.Vector3(), a = new T.Vector3(), b = new T.Vector3()
  for (let k=0; k<256; k++) {
    const x = k-150, z = k%11, r = 2+k%7, h = 5+k%17
    const ground = slope(x,z)
    const mesh = buildWoodland(T,[[x,z,r,h]],slope)
    const {attributes:{position,normal},index,boundingBox,boundingSphere} = mesh.geometry
    const stem = position.count > 11
    if (stem) stems++
    assert.ok(Math.abs(boundingBox.max.y-ground-h)<1e-5)
    assert.ok(boundingBox.min.y<=ground+1e-5)
    for (let j=0; j<position.count; j++) {
      point.fromBufferAttribute(position,j)
      assert.ok(boundingBox.containsPoint(point))
      assert.ok(point.distanceTo(boundingSphere.center)<=boundingSphere.radius+1e-6)
      assert.ok(Math.hypot(point.x-x,point.z-z)<=r+1e-5)
      if (j<11) assert.ok(point.y>=ground-1e-5)
      if (stem && j>=11 && j%2===1) assert.ok(point.y < slope(point.x,point.z))
      assert.ok(Math.abs(point.fromBufferAttribute(normal,j).length()-1)<.01)
    }
    // The lower fan faces down. The entire upper shell should face up,
    // without folds that would double-shade a patch in plan view.
    let upper = 0, lower = 0
    for (let j=0; j<index.count; j+=3) {
      const first = index.getX(j)
      if (first>=11) continue
      if (first===0) lower++
      else upper++
      point.fromBufferAttribute(position,first)
      a.fromBufferAttribute(position,index.getX(j+1)).sub(point)
      b.fromBufferAttribute(position,index.getX(j+2)).sub(point)
      assert.ok(a.cross(b).y * (first===0 ? -1 : 1)>0,`tree ${k}, triangle ${j/3}`)
    }
    assert.equal(lower,6)
    assert.equal(upper,12)
    if (stem) {
      const ray = new T.Raycaster(new T.Vector3(x-r,ground+.1*h,z),new T.Vector3(1,0,0))
      assert.ok(ray.intersectObject(mesh).length)
    }
    mesh.geometry.dispose()
  }
  assert.ok(stems>32 && stems<96)
})

test('large tile keeps indices intact and a compact triangle and buffer budget',t=>{
  const rows = Array.from({length:8000},(_,i)=>[(i%100)*12,Math.floor(i/100)*12,5,16])
  let samples = 0
  const start = performance.now()
  const mesh = buildWoodland(T,rows,(x,z)=>{ samples++; return slope(x,z) })
  const elapsed = performance.now()-start
  const {index,attributes} = mesh.geometry
  const bytes = Object.values(attributes).reduce((sum,a)=>sum+a.array.byteLength,index.array.byteLength)
  t.diagnostic(`${rows.length} trees in ${elapsed.toFixed(1)} ms, ${index.count/3} triangles, ${bytes} bytes`)
  assert.equal(samples,rows.length)
  assert.ok(index.count/3<=20*rows.length)
  assert.ok(bytes<480*rows.length)
  assert.ok(index.array instanceof Uint32Array)
  let max = 0
  for (const n of index.array) max = Math.max(max,n)
  assert.equal(max,attributes.position.count-1)
  mesh.geometry.dispose()
})
