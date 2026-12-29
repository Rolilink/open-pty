import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Color,Raycaster,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {blockStreet} from '../src/west.js'

// Checked junctions from Geofabrik Panama, 26 Dec 2026.
// © OpenStreetMap contributors, ODbL 1.0.
const {roads}=JSON.parse(readFileSync(new URL('../public/city/-1_0.json',import.meta.url)))
const road=id=>roads.find(row=>row[0]===id)
const ground=(x,z)=>30+.009*x-.014*z
const lift=width=>.32+.015*width
const asphalt=0x686e71,paint=0xf2edda
const marked=384052614,unmarked=380231546

function pavement(id) {
  const [,width,,display]=road(id)
  const ribbons=[], stripes=[]
  let tint
  const batch={
    tint(value) { tint=value },
    street(axis,width) { ribbons.push({axis,width,tint}) },
    quad(...vertices) { if(tint===paint) stripes.push(vertices) },
    triangle() {},
    tree() {}
  }
  assert.ok(blockStreet(batch,id,display,width,lift(width),ground))
  const surfaces=ribbons.filter(r=>r.tint===0xabaea6 || r.tint===asphalt)
  assert.deepEqual(surfaces.map(r=>[r.width,r.tint]),[[9,0xabaea6],[7,asphalt]])
  assert.deepEqual(surfaces[0].axis,surfaces[1].axis)
  const {axis}=surfaces[1]
  for(const point of display)
    assert.ok(axis.some(([x,z])=>Math.hypot(x-point[0],z-point[1])<.008))
  return {axis,stripes}
}

const junctions=new Map([
  [marked,[
    [265039136,384052613,563396145],[],[28878302],[28878300],[28878268],
    [387003176],[176584225],[28878254],[380227012],[28878221],[28878225],
    [384060298],[380227014],[265035155]
  ]],
  [unmarked,[
    [265035155],[380227014],[384060298],[28878225],[28878221],[380227012],
    [28878254],[176584225],[1224676423],[387003176],[28878268],[28878300],
    [28878302,384052613]
  ]]
])

test('Avenida México restores the vertices omitted by the display tile',()=>{
  for(const [id,omitted] of [
    [marked,[[2,-1863.7207,758.3358],[4,-1789.8669,630.4589],[9,-1602.0103,304.2302]]],
    [unmarked,[[2,-1535.9971,169.3191],[7,-1722.6331,493.0482],[8,-1737.7205,520.1454]]]
  ]) {
    const {axis}=pavement(id)
    assert.equal(axis.length,junctions.get(id).length)
    for(const [i,x,z] of omitted) assert.deepEqual(axis[i],[x,z])
  }
})

test('only the two-lane carriageway has paint and it clears every highway junction',()=>{
  assert.equal(pavement(unmarked).stripes.length,0)
  const {axis,stripes}=pavement(marked)
  assert.ok(stripes.length>0)
  for(const [i,neighbors] of junctions.get(marked).entries()) {
    const [x,z]=axis[i]
    const clearance=neighbors.includes(28878300)?6.5:neighbors.length?5.5:1
    for(const vertices of stripes) {
      // Project the node onto the full dash edge to include dash interiors.
      const [[a,,b],[u,,v]]=vertices
      const dx=u-a,dz=v-b
      const t=Math.max(0,Math.min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
      assert.ok(Math.hypot(a+t*dx-x,b+t*dz-z)>=clearance-.001,
        `paint reaches the junction or bend at ${axis[i]}`)
    }
  }
})

test('both carriageways meet every mapped adjoining road at grade',()=>{
  const meshes=new Map()
  const ray=new Raycaster()
  function height(id,[x,z],tint) {
    if(!meshes.has(id)) meshes.set(id,tileMeshes({roads:[road(id)],buildings:[]},new Set(),ground)[0])
    ray.set(new Vector3(x,80,z),new Vector3(0,-1,0))
    const hit=ray.intersectObject(meshes.get(id)).find(hit=>tint===undefined ||
      new Color().fromBufferAttribute(hit.object.geometry.attributes.color,hit.face.a).getHex()===tint)
    assert.ok(hit,`w${id} has pavement at ${x}, ${z}`)
    return hit.point.y
  }
  for(const [id,neighborsByVertex] of junctions) {
    const {axis}=pavement(id)
    neighborsByVertex.forEach((neighbors,i)=>{
      const point=axis[i]
      for(const neighbor of neighbors) {
        const delta=height(id,point,asphalt)-height(neighbor,point)
        const expected=neighbor===28878225 || neighbor===265035155?0:neighbor===1224676423?.024:-.012
        assert.ok(Math.abs(delta-expected)<.001,`w${id} meets w${neighbor} at ${point}, grade delta ${delta}`)
      }
    })
  }
})
