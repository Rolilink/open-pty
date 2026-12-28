import test from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { build } from './beisbol.js'

const records = build(THREE)
const [stadium] = records
const {object,lat,lon,heightM} = stadium
const [mesh] = object.children
const {attributes,index} = mesh.geometry
const near = (a,b,eps=.01)=>assert.ok(Math.abs(a-b)<eps,`${a} differs from ${b}`)
const point = i=>new THREE.Vector3().fromBufferAttribute(attributes.position,i)
const down = (x,z)=>new THREE.Raycaster(new THREE.Vector3(x,50,z),
  new THREE.Vector3(0,-1,0)).intersectObject(object).map(hit=>hit.point.y)

test('Rod Carew is the main stadium west of C3 and S3, leaving the youth stand alone',()=>{
  assert.equal(records.length,1)
  assert.equal(stadium.name,'Estadio Nacional Rod Carew')
  assert.deepEqual(stadium.replaces,['w179147526'])
  assert.equal(stadium.heightBasis,'Model estimate')
  near((lon+79.52)*109967,-2793.58)
  near((8.97-lat)*110601,-7914.06)
  for (const [y,x,d] of [[9.01235,-79.52756,3779.41],[9.049169,-79.508445,4150.57]]) {
    assert.ok(lon<x)
    near(Math.hypot((lon-x)*109967,(lat-y)*110601),d)
  }
  for (const way of [1313061742,179147526,805806990,805806991,805806992,805806993]) {
    assert.ok(stadium.sources.includes('https://www.openstreetmap.org/way/'+way))
  }
  assert.ok(stadium.sources.every(url=>new URL(url).protocol==='https:'))
})

test('one indexed mesh fits the pad and has finite, nondegenerate triangles',()=>{
  assert.ok(object.isGroup && object.children.length===1 && mesh.isMesh)
  assert.equal(object.position.length(),0)
  assert.ok(mesh.material.vertexColors && !mesh.material.map)
  assert.ok(index.count>0 && index.count<=6000*3)
  const {position,normal,color}=attributes
  for (const a of [position,normal,color]) {
    assert.equal(a.count,position.count)
    assert.ok(a.array.every(Number.isFinite))
  }
  assert.ok(index.array.every(i=>i<position.count))
  for (let i=0;i<position.count;i++) {
    const p=point(i)
    assert.ok(Math.hypot(p.x,p.z)<116)
  }
  for (let i=0;i<index.count;i+=3) {
    const a=point(index.getX(i)), b=point(index.getX(i+1)), c=point(index.getX(i+2))
    assert.ok(b.sub(a).cross(c.sub(a)).lengthSq()>1e-8)
  }
  const bounds = new THREE.Box3().setFromObject(object)
  near(bounds.min.y,0)
  near(bounds.max.y,heightM)
})

test('projected PBF vertices anchor the field, curved shell and outfield wall',()=>{
  // Independent samples from w179147526 and w805806990 in lon, lat order.
  for (const [x,y] of [[-79.544781,9.0407789],[-79.5454121,9.0405974],
    [-79.5464018,9.0414474],[-79.5458731,9.0420027],[-79.5447707,9.0418901],
    [-79.5450658,9.0421908],[-79.5452629,9.0422504]]) {
    const east=(x-lon)*109967, south=(lat-y)*110601
    let distance=Infinity
    for (let i=0;i<attributes.position.count;i++) {
      const p=point(i)
      distance=Math.min(distance,Math.hypot(p.x-east,p.z-south))
    }
    assert.ok(distance<.01)
  }
})

test('open diamond has four bases, a raised mound, two foul poles and clear outfield',()=>{
  const along=(angle,length)=>{
    const a=angle*Math.PI/180
    return down(-18.05+length*Math.sin(a),40.35-length*Math.cos(a))
  }
  for (const [angle,distance] of [[0,0],[-19.5,27.432],[70.5,27.432],[25.5,27.432*Math.SQRT2]]) {
    near(along(angle,distance)[0],.56)
  }
  near(along(25.5,18.44)[0],.65)
  near(along(-19.5,96.76)[0],16.18)
  near(along(70.5,99.14)[0],16.18)
  near(along(25.5,123.49)[0],3.41)
  for (let angle=-14;angle<=65;angle+=3) {
    for (let distance=51;distance<95;distance+=4) near(along(angle,distance)[0],.23)
  }
})

test('two seating tiers, roof, press box and lighting frame the open field',()=>{
  const levels=down(0,83)
  assert.ok(levels.some(y=>y>26 && y<28))
  assert.ok(levels.some(y=>y>15 && y<22))
  near(levels.at(-1),10.8)
  near(down(-44,88)[0],25.42)
  near(down(-32,-72)[0],heightM)
  near(down(74,-35)[0],heightM)
  near(down(14,-82)[0],16.3)
})
