// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Color,Raycaster,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'

const {roads}=JSON.parse(readFileSync(new URL('../public/city/-1_-1.json',import.meta.url)))
const central=[618626190,618626191,1427235705]
const sideStreets=[148286758,37958761]
const road=id=>{
  const rows=roads.filter(row=>row[0]===id)
  assert.equal(rows.length,1,`w${id}`)
  return rows[0]
}
const ground=(x,z)=>25+.006*x-.009*z
const lift=width=>.32+.015*width
const render=id=>tileMeshes({roads:[road(id)],buildings:[]},new Set(),ground)[0]
const tolerance=.002

function segments(points) {
  return points.slice(1).map(([u,v],i)=>{
    const [x,z]=points[i]
    const length=Math.hypot(u-x,v-z)
    const dx=(u-x)/length,dz=(v-z)/length
    return {
      length,
      along:([a,b])=>(a-x)*dx+(b-z)*dz,
      across:([a,b])=>(b-z)*dx-(a-x)*dz,
      at:(s,t=0)=>[x+s*dx-t*dz,z+s*dz+t*dx]
    }
  })
}

function paint(mesh) {
  const {position,color}=mesh.geometry.attributes
  const [r,g,b]=new Color(0xf2edda).toArray()
  const triangles=[]
  for(let i=0;i<position.count;i+=3) {
    if(Math.abs(color.getX(i)-r)<.001 &&
      Math.abs(color.getY(i)-g)<.001 && Math.abs(color.getZ(i)-b)<.001)
      triangles.push([i,i+1,i+2].map(j=>[position.getX(j),position.getY(j),position.getZ(j)]))
  }
  return triangles
}

function hasSurface(mesh,[x,z],offset) {
  const ray=new Raycaster(new Vector3(x,60,z),new Vector3(0,-1,0))
  return ray.intersectObject(mesh).some(hit=>Math.abs(hit.point.y-ground(x,z)-offset)<tolerance)
}

test('each Avenida Central way has two lane dividers with clear road junctions',()=>{
  // Use the actual neighboring road vertices, including mouths omitted
  // from the simplified avenue. The numbers are minimum paint setbacks.
  const mouths=[
    [[387000970,4],[148286758,4]],
    [[148286758,4],[37958761,4]],
    [
      [37958761,4],[1582820590,2.5],[37958765,4],[380227015,5],
      [1569580417,2.5],[1569580415,3],[618626188,8]
    ]
  ]
  for(const [i,id] of central.entries()){
    const [,width,,points]=road(id)
    assert.equal(width,10)
    const axis=segments(points)
    const junctions=mouths[i].map(([side,gap])=>{
      const vertices=road(side)[3]
      const [vertex,distance]=vertices.map(vertex=>[vertex,Math.min(...axis.map(segment=>{
        const s=segment.along(vertex)
        return Math.hypot(segment.across(vertex),s-Math.max(0,Math.min(segment.length,s)))
      }))]).sort((a,b)=>a[1]-b[1])[0]
      assert.ok(distance<.5,`w${side} has a vertex at w${id}`)
      return [vertex,gap]
    })
    const meaningful=new Set()
    for(const triangle of paint(render(id))){
      const flat=triangle.map(([x,y,z])=>{
        assert.ok(Math.abs(y-ground(x,z)-lift(width)-.055)<tolerance)
        return [x,z]
      })
      // At a bend, choose the segment whose divider contains this triangle.
      const divider=axis.flatMap(s=>[-width/6,width/6].map(offset=>[s,offset]))
        .find(([s,offset])=>flat.every(p=>Math.abs(s.across(p)-offset)<=.085+tolerance &&
          s.along(p)>=-tolerance && s.along(p)<=s.length+tolerance))
      assert.ok(divider,`w${id} paint follows a lane boundary`)
      const [s,offset]=divider
      const stations=flat.map(p=>s.along(p))
      const lo=Math.min(...stations),hi=Math.max(...stations)
      if(hi-lo>=2.5) meaningful.add(offset)
      for(const [vertex,gap] of junctions){
        const station=s.along(vertex)
        assert.ok(hi<=station-gap+tolerance || lo>=station+gap-tolerance,
          `w${id} paint intersects junction at ${vertex}`)
      }
    }
    assert.equal(meaningful.size,2,`w${id} has a meaningful dash on both dividers`)
  }
})

test('avenue asphalt covers each full axis at the tile grade and stays 10 m wide',()=>{
  for(const id of central){
    const [,width,,points]=road(id)
    const mesh=render(id)
    for(const s of segments(points)){
      const steps=Math.ceil(s.length/.75)
      for(let i=0;i<=steps;i++){
        for(const offset of [-4.9,0,4.9]){
          const point=s.at(s.length*i/steps,offset)
          assert.ok(hasSurface(mesh,point,lift(width)),`w${id} pavement missing at ${point}`)
        }
      }
      for(const sign of [-1,1])
        assert.ok(!hasSurface(mesh,s.at(s.length/2,sign*5.05),lift(width)))
    }
  }
})

test('unstriped 7 m side streets meet Avenida Central at its grade',()=>{
  for(const [i,id] of sideStreets.entries()){
    const [,width,,points]=road(id)
    const join=road(central[i])[3].at(-1)
    assert.deepEqual(road(central[i+1])[3][0],join)
    assert.equal(width,7)
    const mesh=render(id)
    assert.equal(paint(mesh).length,0)
    for(const way of [mesh,render(central[i]),render(central[i+1])])
      assert.ok(hasSurface(way,join,lift(10)),`w${id} junction grade`)

    const ordered=points[0][0]===join[0] && points[0][1]===join[1] ? points : [...points].reverse()
    assert.deepEqual(ordered[0],join)
    const [s]=segments(ordered)
    for(const offset of [-3.45,0,3.45]){
      assert.ok(hasSurface(mesh,s.at(3,offset),lift(10)))
      assert.ok(hasSurface(mesh,s.at(15,offset),lift(width)))
    }
    for(const offset of [-3.55,3.55])
      assert.ok(!hasSurface(mesh,s.at(15,offset),lift(width)))
  }
})
