// Original test code: CC0-1.0. Road data: © OpenStreetMap contributors, ODbL-1.0.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Color,Raycaster,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'

const {roads}=JSON.parse(readFileSync(new URL('../public/city/-1_-1.json',import.meta.url)))
const peru=619834152,calle38=28878129,cuba=28878053,cubaSouth=619834153,driveway=1581295577
const road=id=>{
  const rows=roads.filter(row=>row[0]===id)
  assert.equal(rows.length,1,`w${id}`)
  return rows[0]
}
const ground=(x,z)=>30+.009*x-.014*z
const lift=width=>.32+.015*width
const tolerance=.001
const asphalt=0x686e71,verge=0xb7bcb6,paint=0xf2edda,drivePaving=0xf4efe2
const render=id=>tileMeshes({roads:[road(id)],buildings:[]},new Set(),ground)[0]

function frame([x,z],[u,v]) {
  const length=Math.hypot(u-x,v-z),dx=(u-x)/length,dz=(v-z)/length
  return {
    length,
    along:([a,b])=>(a-x)*dx+(b-z)*dz,
    across:([a,b])=>(b-z)*dx-(a-x)*dz,
    at:(s,t=0)=>[x+s*dx-t*dz,z+s*dz+t*dx]
  }
}

function triangles(mesh,hex,offset) {
  const {position,color}=mesh.geometry.attributes
  const tint=new Color()
  const result=[]
  for(let i=0;i<position.count;i+=3) {
    if(tint.fromBufferAttribute(color,i).getHex()!==hex) continue
    const vertices=[i,i+1,i+2].map(j=>[position.getX(j),position.getY(j),position.getZ(j)])
    // The standalone stop shares the road's mesh. Only use pavement or
    // marking vertices at the relevant height above the test terrain.
    if(offset!==undefined && vertices.some(([x,y,z])=>Math.abs(y-ground(x,z)-offset)>tolerance)) continue
    result.push(vertices.map(([x,,z])=>[x,z]))
  }
  return result
}

function surface(mesh,[x,z],offset,hex) {
  const ray=new Raycaster(new Vector3(x,80,z),new Vector3(0,-1,0))
  const tint=new Color(),color=mesh.geometry.attributes.color
  return ray.intersectObject(mesh).some(hit=>Math.abs(hit.point.y-ground(x,z)-offset)<tolerance &&
    (hex===undefined || tint.fromBufferAttribute(color,hit.face.a).getHex()===hex))
}

test('Avenida Perú | the two branches use a separate surface at the junction',()=>{
  const mouth=road(peru)[3].at(-1)
  const slab=render(peru)
  for(const [id,drop] of [[383633280,.012],[387000970,0]]) {
    const [,width,,points]=road(id)
    assert.deepEqual(points[0],mouth)
    const branch=render(id),axis=frame(mouth,points[1])
    for(const across of [-1.75,0,1.75]) {
      const p=axis.at(0,across)
      assert.ok(surface(branch,p,lift(width)-drop,asphalt))
      assert.ok(!surface(branch,p,lift(10)),`w${id} has coplanar pavement`)
    }
    assert.ok(surface(branch,points.at(-1),lift(width),asphalt))
    assert.ok(surface(slab,mouth,lift(10),asphalt))
  }
})

const [, , ,display]=road(peru)
// The two service mouths are actual vertices of their respective tile ways.
const peruPath=[display[0],road(1581295583)[3][0],display[1],road(1568120363)[3][0],display.at(-1)]
const peruFrames=peruPath.slice(1).map((end,i)=>frame(peruPath[i],end))

test('Avenida Perú has a continuous 10 m asphalt ribbon and 12 m verge on terrain',()=>{
  assert.equal(road(peru)[1],10)
  const mesh=render(peru)
  for(const axis of peruFrames) {
    for(const along of [0,axis.length/2,axis.length]) {
      for(const across of [-4.9,0,4.9])
        assert.ok(surface(mesh,axis.at(along,across),lift(10),asphalt))
    }
    for(const side of [-1,1]) {
      const middle=axis.length/2
      assert.ok(!surface(mesh,axis.at(middle,side*5.05),lift(10),asphalt))
      assert.ok(surface(mesh,axis.at(middle,side*5.95),lift(10)-.08,verge))
      assert.ok(!surface(mesh,axis.at(middle,side*6.05),lift(10)-.08,verge))
    }
  }
})

test('both Perú dividers clear all five mapped junctions and resume between them',()=>{
  assert.deepEqual(road(calle38)[3][0],peruPath[0])
  assert.deepEqual(road(28878137)[3].at(-1),peruPath[2])
  for(const continuation of [383633280,387000970])
    assert.deepEqual(road(continuation)[3][0],peruPath.at(-1))
  const dashes=triangles(render(peru),paint,lift(10)+.055)
  const clearances=[6,4,6,4,7]
  const fullDashes=peruFrames.map(()=>new Set())
  for(const triangle of dashes) {
    const index=peruFrames.findIndex(axis=>triangle.every(p=>
      axis.along(p)>=-.01 && axis.along(p)<=axis.length+.01 &&
      Math.abs(Math.abs(axis.across(p))-10/6)<.095))
    assert.ok(index>=0,'paint follows one of the two lane dividers')
    const axis=peruFrames[index]
    const stations=triangle.map(axis.along),lo=Math.min(...stations),hi=Math.max(...stations)
    if(hi-lo>=3) fullDashes[index].add(Math.sign(axis.across(triangle[0])))
    for(const [i,join] of peruPath.entries()) {
      if(Math.abs(axis.across(join))>clearances[i]) continue
      const station=axis.along(join)
      assert.ok(hi<=station-clearances[i]+.01 || lo>=station+clearances[i]-.01,
        `paint reaches junction ${join}`)
    }
  }
  assert.deepEqual(fullDashes.map(lanes=>lanes.size),[2,2,2,0])
})

test('Calle 38 and both driveway mouths meet the avenues at pavement grade',()=>{
  for(const [id,width,hex,ties] of [
    [calle38,7,asphalt,[[peru,10],[cuba,9]]],
    [driveway,4,drivePaving,[[cuba,9],[cuba,9]]]
  ]) {
    assert.equal(road(id)[1],width)
    const mesh=render(id),points=road(id)[3]
    assert.equal(triangles(mesh,paint).length,0)
    for(const [i,[avenue,avenueWidth]] of ties.entries()) {
      const path=i===0?points:[...points].reverse()
      const [mouth,next]=path
      const axis=frame(mouth,next)
      const avenueMesh=render(avenue)
      assert.ok(surface(avenueMesh,mouth,lift(avenueWidth)))
      assert.ok(surface(mesh,mouth,lift(avenueWidth)-(id===driveway?.002:0),hex))
      const vertices=triangles(mesh,hex).flat()
      assert.ok(vertices.some(p=>Math.hypot(p[0]-mouth[0],p[1]-mouth[1])<1.4),
        `w${id} has a pavement vertex near ${mouth}`)
      assert.ok(surface(mesh,axis.at(3,width/2-.05),lift(avenueWidth)-(id===driveway?.002:0),hex))
      if(avenue===cuba) {
        const clear=id===driveway?3.7:5.7
        for(const triangle of triangles(avenueMesh,paint,lift(9)+.055))
          assert.ok(triangle.every(p=>Math.hypot(p[0]-mouth[0],p[1]-mouth[1])>=clear))
      }
    }
    if(id===calle38) {
      const axis=frame(points[0],points.at(-1))
      for(const offset of [-3.45,0,3.45])
        assert.ok(surface(mesh,axis.at(axis.length/2,offset),lift(width),hex))
      assert.ok(surface(render(cubaSouth),points.at(-1),lift(9)))
    }
  }
})
