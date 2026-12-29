import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Color,Raycaster,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {blockStreet} from '../src/west.js'

// Checked coordinates from Geofabrik Panama, 26 Dec 2026.
// © OpenStreetMap contributors, ODbL 1.0.
const {roads}=JSON.parse(readFileSync(new URL('../public/city/-1_0.json',import.meta.url)))
const road=id=>roads.find(row=>row[0]===id)
const ground=(x,z)=>30+.009*x-.014*z
const lift=width=>.32+.015*width
const asphalt=0x686e71,servicePaving=0xf4efe2
const calle34=265035155,calle33=28878225,covered=696991672
const meshes=new Map()

function hits(id,[x,z]) {
  if(!meshes.has(id)) meshes.set(id,tileMeshes({roads:[road(id)],buildings:[]},new Set(),ground)[0])
  return new Raycaster(new Vector3(x,80,z),new Vector3(0,-1,0)).intersectObject(meshes.get(id))
}

function checkGrade(id,point,joinWidth,tint,tolerance=.001,offset=0) {
  const pavement=hits(id,point).filter(hit=>tint===undefined ||
    new Color().fromBufferAttribute(hit.object.geometry.attributes.color,hit.face.a).getHex()===tint)
  const expected=ground(...point)+lift(joinWidth)+offset
  assert.ok(pavement.some(hit=>Math.abs(hit.point.y-expected)<tolerance),
    `w${id} at ${point} expected y=${expected}, hit ${pavement.map(hit=>hit.point.y)}`)
}

function toward(a,b,distance) {
  const [dx,dz]=[b[0]-a[0],b[1]-a[1]]
  const t=distance/Math.hypot(dx,dz)
  return [a[0]+t*dx,a[1]+t*dz]
}

function pavementCall(id,tint,expectedWidth) {
  const [,width,,display]=road(id)
  const calls=[]
  let color
  const batch={tint:value=>{color=value},quad(){},triangle(){},street:(axis,width)=>calls.push({axis,width,color})}
  assert.ok(blockStreet(batch,id,display,width,lift(width),ground))
  assert.deepEqual(calls.map(({width,color})=>[width,color]),
    expectedWidth===7?[[9,0xabaea6],[7,tint]]:[[4,tint]])
  return calls.at(-1).axis.map(([x,z])=>[x,z])
}

function checkNodes(axis,points) {
  for(const point of points)
    assert.ok(axis.some(([x,z])=>Math.hypot(x-point[0],z-point[1])<.001),`missing node at ${point}`)
}

test('Calles 34 Este and 33 retain checked bends and use unstriped 7 m asphalt',()=>{
  checkNodes(pavementCall(calle34,asphalt,7),[
    [-1576.4759,50.0138],[-1549.589,65.3541],[-1533.2479,74.6778],
    [-1447.9355,122.568],[-1345.4243,180.8105]
  ])
  checkNodes(pavementCall(calle33,asphalt,7),[
    [-1469.0382,293.5904],[-1476.4279,289.4428],[-1565.5122,239.5286],[-1574.5735,234.2972]
  ])
})

test('street pavement meets the adjoining roads at the nodes and inside the mouths',()=>{
  const joins=[
    [calle34,702928750,9,[-1598.4363,37.4827],[-1576.4759,50.0138]],
    [calle34,1586604056,4,[-1576.4759,50.0138],[-1549.589,65.3541]],
    [calle34,1586604062,4,[-1549.589,65.3541],[-1533.2479,74.6778]],
    [calle34,1586604063,4,[-1533.2479,74.6778],[-1494.0776,97.0303]],
    [calle34,380231546,7,[-1494.0776,97.0303],[-1486.4459,100.293]],
    [calle34,384052614,7,[-1486.4459,100.293],[-1469.654,110.2803]],
    [calle34,146798999,4,[-1469.654,110.2803],[-1447.9355,122.568]],
    [calle34,1246878772,4,[-1447.9355,122.568],[-1345.4243,180.8105]],
    [calle34,1422723353,10,[-1336.8358,185.6106],[-1345.4243,180.8105]],
    [calle33,1422723353,10,[-1442.0962,308.6874],[-1469.0382,293.5904]],
    [calle33,1571457444,4,[-1469.0382,293.5904],[-1476.4279,289.4428]],
    [calle33,1571457453,4,[-1476.4279,289.4428],[-1565.5122,239.5286]],
    [calle33,384052614,7,[-1565.5122,239.5286],[-1574.5735,234.2972]],
    [calle33,380231546,7,[-1574.5735,234.2972],[-1677.7225,176.7736]],
    [calle33,702928750,9,[-1677.7225,176.7736],[-1574.5735,234.2972]]
  ]
  for(const [id,neighbor,width,node,next] of joins) {
    for(const point of [node,toward(node,next,1)]) {
      checkGrade(id,point,width,asphalt,.001,width===4?.024:0)
      checkGrade(neighbor,point,width)
    }
  }
})

test('each covered-way crossing is on its own 4 m unstriped service road',()=>{
  const junction=[-1426.7339,39.3518] // n14431702394
  const shared=[-1441.6894,66.0952] // n1600334034
  for(const [id,node,next] of [
    [146798984,[-1432.738,70.674],[-1411.6684,80.5175]], // n11403494729
    [834009786,[-1453.2689,11.8896],[-1428.3834,25.0843]], // n11403494730
    [1586631586,[-1422.3022,41.2099],[-1417.7605,43.1233]] // n14431702397
  ]) {
    const axis=pavementCall(id,servicePaving,4)
    checkNodes(axis,[node])
    for(const point of [node,toward(node,next,.7)]) {
      checkGrade(id,point,2,servicePaving)
      checkGrade(covered,point,2)
    }
    checkGrade(id,axis.at(-1),4,servicePaving)
  }
  checkNodes(pavementCall(834009786,servicePaving,4),[junction,shared])
  for(const id of [834009786,146798984]) checkGrade(id,shared,4,servicePaving)
  checkGrade(834009786,junction,4,servicePaving)
  // This mouth is only 4.8 m from the footway. The first pavement quad
  // interpolates into the crossing taper, so allow 1 cm at the mouth.
  for(const point of [junction,toward(junction,[-1422.3022,41.2099],.25)]) {
    checkGrade(834009786,point,4,servicePaving)
    checkGrade(1586631586,point,4,servicePaving,.01)
  }
})

test('Calle 34 Este stays at road grade through the mapped bridge footprint',()=>{
  const a=[-1447.9355,122.568],b=[-1345.4243,180.8105]
  const [dx,dz]=[b[0]-a[0],b[1]-a[1]]
  // Intersect the street axis with both long edges of w913228418.
  const edges=[
    [[-1422.1042,148.3712],[-1410.7007,129.9341]],
    [[-1417.6396,150.8819],[-1406.7309,132.1903]]
  ]
  const [start,end]=edges.map(([[x,z],[u,v]])=>
    ((x-a[0])*(v-z)-(z-a[1])*(u-x))/(dx*(v-z)-dz*(u-x)))
  assert.ok(0<start && start<end && end<1)
  for(const t of [start,(start+end)/2,end]) {
    const point=[a[0]+t*dx,a[1]+t*dz]
    checkGrade(calle34,point,7,asphalt)
    assert.ok(hits(calle34,point).every(hit=>hit.point.y<=ground(...point)+lift(7)+.001))
  }
})
