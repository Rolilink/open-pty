import test from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { build } from './station.js'

const records=build(THREE)
const [station]=records
const {object}=station
const mesh=object.children[0]
object.updateMatrixWorld(true)
const near=(a,b,tolerance=0.02)=>assert.ok(Math.abs(a-b)<tolerance,`${a} differs from ${b}`)
// Independent WGS84 points from the PBF in the viewer's projected axes.
const map=([lon,lat],y=0)=>new THREE.Vector3(
  (lon-station.lon)*109967,y,(station.lat-lat)*110601)
function down(p,y,distance) {
  return new THREE.Raycaster(p.clone().setY(y),new THREE.Vector3(0,-1,0),0,distance)
    .intersectObject(object)
}

test('Villa Zaita consumes just its station, west links and elevated pedestrian ways',()=>{
  assert.equal(records.length,1)
  assert.equal(station.name,'Villa Zaita')
  assert.ok(object.isGroup && object.children.length===1 && mesh.isMesh)
  assert.equal(object.position.length(),0)
  assert.deepEqual(station.replaces,['w1286623293','w1504672443','w1504672444'])
  assert.deepEqual(station.replacesFootways,[1256145008,1264593405,1264593407])
  assert.equal(station.heightBasis,'Model estimate')
  for (const id of [1286623293,13185756254,1504672443,1504672444,1256145008,
    1264593405,1264593407,684889029,1434636885]) {
    assert.ok(station.sources.some(url=>url.endsWith('/'+id)))
  }
  assert.ok(station.sources.every(url=>new URL(url).protocol==='https:'))
  assert.ok(map([-79.5272035,9.0798723]).length()<5)
})

test('one indexed, finite mesh stands on grade and has no zero-area triangles',()=>{
  const {attributes:{position,color,normal},index}=mesh.geometry
  const bounds=new THREE.Box3().setFromObject(object)
  near(bounds.min.y,0,1e-5)
  near(bounds.max.y,station.heightM,0.006)
  assert.ok(mesh.material.vertexColors && index.count>0 && index.count<24000)
  assert.ok(index.array.every(i=>i<position.count))
  for(const a of [position,normal,color]) {
    assert.equal(a.count,position.count)
    assert.ok(a.array.every(Number.isFinite))
  }
  const p=i=>new THREE.Vector3().fromBufferAttribute(position,index.getX(i))
  for(let i=0;i<index.count;i+=3){
    const a=p(i)
    assert.ok(p(i+1).sub(a).cross(p(i+2).sub(a)).lengthSq()>1e-12)
  }
})

test('both 3.35 m Line 1 slabs and space above them are clear under the vault',()=>{
  const axes=[
    [[-79.5274346,9.0802509],[-79.5271162,9.0795869],[-79.5270119,9.0793834]],
    [[-79.5273826,9.0802756],[-79.5273072,9.0801147],[-79.526961,9.0794086]]
  ]
  for(const line of axes) for(let i=1;i<line.length;i++) {
    const a=map(line[i-1]), b=map(line[i]), d=b.clone().sub(a).normalize()
    const right=new THREE.Vector3(-d.z,0,d.x)
    for(let j=1;j<20;j++) for(const offset of [-1.675,0,1.675]) {
      const p=a.clone().lerp(b,j/20).addScaledVector(right,offset)
      assert.equal(down(p,17.5,7.09).length,0,'guideway obstruction')
      if(p.length()<45) {
        const roof=down(p,26,8.5)
        assert.ok(roof.length>0,'missing vault')
        near(down(p,11,2)[0].point.y,10.4)
      }
    }
  }
})

test('covered steps rise from mapped feet to the same clear crossing',()=>{
  const west=map([-79.526955,9.0795775]), east=map([-79.5265917,9.0797452])
  for(const [base,end] of [[map([-79.5270858,9.0798537]),west],[map([-79.5267159,9.0800077]),east]]) {
    let previous=0
    for(let j=0;j<40;j++) {
      const p=base.clone().lerp(end,(j+0.5)/40)
      const hits=down(p,12,12)
      assert.ok(hits.length>=2,'missing cover or stair')
      const y=hits.at(-1).point.y
      assert.ok(y>=previous-0.01 && y-previous<0.45)
      if(!j) assert.ok(y<0.3)
      previous=y
    }
    near(previous,6.65)
  }
  for(let i=0;i<=20;i++){
    const p=west.clone().lerp(east,i/20)
    near(down(p,9.5,4)[0].point.y,6.65)
  }
  for(const offset of [9.72,27.72]) {
    const p=west.clone().lerp(east,offset/west.distanceTo(east))
    const under=new THREE.Raycaster(p,new THREE.Vector3(0,1,0)).intersectObject(object)
    near(under[0].point.y,6.05)
  }
})
