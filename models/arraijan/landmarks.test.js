import assert from 'node:assert/strict'
import test from 'node:test'
import * as T from 'three'
import { build } from './index.js'

// Original lon,lat pairs from the 2026-12-26 Panama PBF (© OSM contributors).
// Keeping the input corners independent of the model catches yaw, center,
// latitude sign and scale errors, including changes to asymmetric trim.
const footprints = {
  w604103611: [
    [-79.653466,8.9516539],[-79.6534147,8.9519126],
    [-79.6532643,8.9518916],[-79.6532713,8.9516189],
  ],
  w604103613: [
    [-79.6545295,8.9534561],[-79.6543278,8.9535889],
    [-79.6541809,8.9534229],[-79.65448,8.9532288],
  ],
  w1427816620: [
    [-79.6532446,8.9511272],[-79.6530254,8.9510744],
    [-79.6530577,8.9509435],[-79.6532769,8.9509963],
  ],
}
const models = build(T)
const local = (m,lon,lat) => new T.Vector3((lon-m.lon)*109967,0,(m.lat-lat)*110601)
const modelFor = id => models.find(m => m.replaces.includes(id))
const near = (actual,expected,delta) =>
  assert.ok(Math.abs(actual-expected)<delta, `${actual} differs from ${expected} by at least ${delta}`)

test('one replacement per building, independent park and fire station', () => {
  assert.equal(models.length,5)
  assert.equal(new Set(models.map(m=>m.name)).size,5)
  assert.deepEqual(models.flatMap(m=>m.replaces).sort(),Object.keys(footprints).sort())
  for (const m of models) {
    assert.equal(m.heightBasis,'Model estimate')
    assert.ok(m.sources.length>=2)
    assert.ok(m.sources.every(url=>new URL(url).protocol==='https:'))
    assert.equal(new Set(m.sources).size,m.sources.length)
    for (const id of m.replaces)
      assert.ok(m.sources.includes('https://www.openstreetmap.org/way/'+id.slice(1)))
  }
  const station = models.find(m=>m.sources.includes('https://www.openstreetmap.org/node/5733044006'))
  const pin = local(station,-79.6544623,8.9535889)
  assert.ok(pin.length()<2)
  const ray = new T.Raycaster(pin.setY(12),new T.Vector3(0,-1,0))
  assert.ok(ray.intersectObject(station.object)[0].point.y>5)
})

test('gazebo crown near park center and all paving inside the park outline', () => {
  const m = models.find(m=>m.sources.includes('https://www.openstreetmap.org/way/604103610'))
  const park = [
    [-79.653512,8.9514249],[-79.6534713,8.9516346],
    [-79.6532572,8.9516014],[-79.653282,8.9513777],
  ].map(([lon,lat])=>local(m,lon,lat))
  const position = m.object.children[0].geometry.attributes.position
  const crown = new T.Box3()
  for (let i=0; i<position.count; i++) {
    const v = new T.Vector3().fromBufferAttribute(position,i)
    if (v.y>5.1) crown.expandByPoint(v)
    park.forEach((a,j)=>{
      const b = park[(j+1)%park.length]
      assert.ok((b.x-a.x)*(v.z-a.z)-(b.z-a.z)*(v.x-a.x)>=0)
    })
  }
  const center = crown.getCenter(new T.Vector3()).setY(0)
  assert.ok(center.distanceTo(local(m,-79.6533806,8.9515097))<1)
})

for (const [id,ring] of Object.entries(footprints)) test(id+' has the four mapped wall bases', () => {
  const m = modelFor(id), {index,attributes:{position}} = m.object.children[0].geometry
  const points = ring.map(([lon,lat])=>local(m,lon,lat))
  const found = new Set()
  for (let i=0; i<index.count; i+=3) {
    const triangle = [0,1,2].map(j=>new T.Vector3().fromBufferAttribute(position,index.getX(i+j)))
    if (!triangle.some(v=>v.y>3)) continue
    const close = point => triangle.some(v=>v.distanceTo(point)<.01)
    points.forEach((p,j)=>{
      if (close(p) && close(points[(j+1)%points.length])) found.add(j)
    })
  }
  assert.equal(found.size,4)
})

for (const {name,object,heightM} of models) test(name+' mesh and bounds', () => {
  assert.ok(object.isGroup && object.name===name)
  assert.equal(object.children.length,1)
  const mesh = object.children[0]
  assert.ok(mesh.isMesh && mesh.material.vertexColors)
  assert.ok(mesh.castShadow && mesh.receiveShadow)
  const bounds = new T.Box3().setFromObject(object)
  const center = bounds.getCenter(new T.Vector3())
  assert.ok(Math.hypot(center.x,center.z,bounds.min.y)<1e-4)
  near(bounds.max.y,heightM,.0051)
  assert.ok(heightM>4 && heightM<15)
  const {index,attributes:{position,color,normal},boundingSphere} = mesh.geometry
  assert.ok(index.count>0 && index.count<=12000 && index.count%3===0)
  for (const attr of [position,color,normal]) {
    assert.equal(attr.count,position.count)
    assert.equal(attr.itemSize,3)
    assert.ok(attr.array.every(Number.isFinite))
  }
  assert.ok(color.array.every(c=>c>=0 && c<=1))
  assert.ok(index.array.every(i=>i<position.count))
  const triangle = [new T.Vector3(),new T.Vector3(),new T.Vector3()]
  const n = new T.Vector3(), face = new T.Vector3(), tmp = new T.Vector3()
  const seen = new Set()
  for (let i=0; i<index.count; i+=3) {
    triangle.forEach((v,j)=>v.fromBufferAttribute(position,index.getX(i+j)))
    const [a,b,c] = triangle
    const key = triangle.map(p=>p.toArray().map(x=>x.toFixed(4)).join(',')).sort().join('|')
    assert.ok(!seen.has(key),'duplicate triangle '+i/3)
    seen.add(key)
    face.subVectors(b,a).cross(tmp.subVectors(c,a))
    assert.ok(face.lengthSq()>1e-12,'degenerate triangle '+i/3)
    face.normalize()
    triangle.forEach((v,j)=>{
      assert.ok(boundingSphere.distanceToPoint(v)<.0001)
      n.fromBufferAttribute(normal,index.getX(i+j))
      near(n.length(),1,.0001)
      assert.ok(face.dot(n)>.9999,'normal disagrees with face '+i/3)
    })
  }
})

// Probe front-facing triangles using the same sidedness and ray picking as
// the viewer. These exercise occlusion as well as nominal point placement.
function front(m,lon,lat,yaw,x,y) {
  const q = new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),yaw*Math.PI/180)
  const origin = new T.Vector3(x,y,35).applyQuaternion(q).add(local(m,lon,lat))
  const ray = new T.Raycaster(origin,new T.Vector3(0,0,-1).applyQuaternion(q))
  const hit = ray.intersectObject(m.object)[0]
  if (!hit) return null
  const attr = hit.object.geometry.attributes.color
  return {z:35-hit.distance, color:new T.Color().fromBufferAttribute(attr,hit.face.a).getHex()}
}

test('raised church cross and open gazebo face the plaza', () => {
  const m = modelFor('w604103611')
  const facade = (x,y) => front(m,-79.65336865,8.9516364,-10.24837,x,y)
  near(facade(0,8.81).z,.89,.01)
  assert.ok(facade(0,7.6).z>facade(.86,7.6).z+.3)
  assert.ok(facade(0,12.48))
  assert.equal(facade(1.4,12.48),null)
  const gazebo = models.find(m=>m.name.startsWith('Glorieta'))
  const through = y => front(gazebo,-79.653397,8.9514013,-11.66211,-.92,y)
  assert.equal(through(2.5),null)
  assert.ok(through(4.35))
})

test('firehouse grilles are exposed and the cab sits behind the open bay', () => {
  const m = models.find(m=>m.name.startsWith('Estación'))
  const bay = (x,y) => front(m,-79.6544623,8.9535889,125.84348,x,y)
  assert.equal(bay(-5.36,1.83).color,0x24333d)
  assert.equal(bay(3.28,2.25).color,0x193446)
  assert.ok(bay(3.28,4.21).z-bay(3.28,2.25).z>2.7)
})

test('station base clears both street corridors and the municipal wall', () => {
  const m = models.find(m=>m.name.startsWith('Estación'))
  // Rendered 7 m streets 623840505 and 623840531, in the city tile frame.
  const segments = [
    [[-14792.91,1853.94],[-14800.37,1819.66]],
    [[-14800.37,1819.66],[-14800.11,1809]],
    [[-14800.11,1809],[-14788.86,1789.54]],
    [[-14746.31,1832.89],[-14788.86,1789.54]],
  ]
  const point = ([x,z])=>new T.Vector3(x,0,z)
  const roads = segments.map(([a,b])=>new T.Line3(point(a),point(b)))
  const p = m.object.children[0].geometry.attributes.position
  const [rear,front] = footprints.w604103613.map(([lon,lat])=>local(m,lon,lat))
  const hall = new T.Line3(rear,front)
  const cityOrigin = local(m,-79.52,8.97)
  const closest = new T.Vector3()
  for (let i=0; i<p.count; i++) {
    if (p.getY(i)>.001) continue
    const v = new T.Vector3().fromBufferAttribute(p,i)
    assert.ok(hall.closestPointToPoint(v,true,closest).distanceTo(v)>1)
    v.sub(cityOrigin)
    for (const road of roads)
      assert.ok(road.closestPointToPoint(v,true,closest).distanceTo(v)>4)
  }
})

test('roof surfaces cover mapped plans, including the taper and diagonal rear wall', () => {
  for (const [id,ring] of Object.entries(footprints)) {
    const m = modelFor(id)
    const [a,b,c,d] = ring.map(([lon,lat])=>local(m,lon,lat))
    const ray = new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0))
    for (let i=0; i<9; i++) {
      const u = (i+.5)/9
      const start = a.clone().lerp(b,u), end = d.clone().lerp(c,u)
      for (let j=0; j<9; j++) {
        ray.ray.origin.lerpVectors(start,end,(j+.5)/9).setY(20)
        const hit = ray.intersectObject(m.object)[0]
        assert.ok(hit && hit.point.y>3.85 && hit.face.normal.y>.5, id+' at '+i+','+j)
      }
    }
  }
})
