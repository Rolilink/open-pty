// SPDX-License-Identifier: MIT
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {Color,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {grade} from './display_grade.mjs'

const tile=JSON.parse(readFileSync(new URL('../public/city/-1_2.json',import.meta.url)))
const rows=new Map(tile.roads.map(row=>[row[0],row]))
const junctions=[
  [661298078,[700669421,700669422],70.26],
  [661298079,[700669421,700671803],105.79]
]
const asphalt=0x646863,concrete=0x999991,base=0xabaea6
const tolerance=.001

function mesh(ids) {
  const [surface]=tileMeshes({...tile,roads:ids.map(id=>rows.get(id)),buildings:[]},new Set(),grade)
  surface.updateMatrixWorld(true)
  return surface
}

function faces(mesh,tint) {
  const color=new Color(tint)
  const {position,color:rgb}=mesh.geometry.attributes
  const triangles=[]
  for (let i=0;i<position.count;i+=3) {
    if (Math.abs(rgb.getX(i)-color.r)>1e-6 ||
        Math.abs(rgb.getY(i)-color.g)>1e-6 || Math.abs(rgb.getZ(i)-color.b)>1e-6) continue
    triangles.push([i,i+1,i+2].map(j=>
      new Vector3().fromBufferAttribute(position,j).applyMatrix4(mesh.matrixWorld)))
  }
  return triangles
}

// Intersect each world-space triangle with a vertical X slice, retaining
// the endpoint grades for tests at the asphalt/concrete material transition.
function sections(triangles,x) {
  return triangles.flatMap(tri=>{
    const hits=[]
    for (let i=0;i<3;i++) {
      const a=tri[i],b=tri[(i+1)%3]
      if ((a.x>x)===(b.x>x)) continue
      const t=(x-a.x)/(b.x-a.x)
      hits.push({z:a.z+(b.z-a.z)*t,y:a.y+(b.y-a.y)*t})
    }
    return hits.length===2?[hits.sort((a,b)=>a.z-b.z)]:[]
  })
}

function union(segments) {
  const result=[]
  for (const [low,high] of [...segments].sort(([a],[b])=>a.z-b.z)) {
    const last=result.at(-1)
    if (!last || low.z>last[1].z+tolerance) result.push([low,high])
    else if (high.z>last[1].z) last[1]=high
  }
  return result
}

function overlap(a,b) {
  return a.reduce((sum,[low,high])=>sum+b.reduce((length,[start,end])=>
    length+Math.max(0,Math.min(high.z,end.z)-Math.max(low.z,start.z)),0),0)
}

const shape=triangles=>triangles.map(tri=>tri.flatMap(p=>p.toArray()).join(',')).sort()
const full=mesh(tile.roads.map(row=>row[0]))
const fullAsphalt=new Set(shape(faces(full,asphalt)))

for (const [approach,owners,originalOverlap] of junctions) {
  test('w'+approach+' has one wearing surface at the Naos roundabout',t=>{
    const incoming=mesh([approach])
    const ringOnly=mesh(owners)
    const joined=mesh([approach,...owners])
    const original=faces(incoming,asphalt)
    const clipped=faces(joined,asphalt)
    const ring=faces(joined,concrete)
    assert(original.length && clipped.length && ring.length)
    assert.deepEqual(shape(ring),shape(faces(ringOnly,concrete)))
    assert.deepEqual(shape(faces(joined,base)),shape([...faces(incoming,base),...faces(ringOnly,base)]))
    assert(shape(clipped).every(tri=>fullAsphalt.has(tri)), 'clip must reach the full tile mesh')
    assert.deepEqual(joined.userData.records,incoming.userData.records)

    const away=tri=>tri.every(p=>p.x< -1536)
    assert.deepEqual(shape(clipped.filter(away)),shape(original.filter(away)))
    for (const [a,b,c] of clipped) {
      assert((b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x)<0,'upward winding')
    }

    let before=0,after=0,seams=0,maxStep=0
    const step=.043
    for (let x=-1531.013;x< -1482;x+=step) {
      const a=union(sections(original,x)),b=union(sections(clipped,x)),r=union(sections(ring,x))
      before+=overlap(a,r)*step
      after+=overlap(b,r)*step

      // The full paved footprint and every gap must survive the trim.
      const expected=union([...a,...r]),actual=union([...b,...r])
      assert.equal(actual.length,expected.length,'coverage intervals at X='+x)
      for (const [i,pair] of actual.entries()) for (const [j,end] of pair.entries())
        assert(Math.abs(end.z-expected[i][j].z)<tolerance,'width/extent at X='+x)

      for (const [low,high] of b) for (const [start,end] of r) {
        for (const [p,q] of [[low,end],[high,start]]) {
          if (Math.abs(p.z-q.z)>tolerance) continue
          seams++
          maxStep=Math.max(maxStep,Math.abs(p.y-q.y))
        }
      }
    }
    assert(Math.abs(before-originalOverlap)<.05,'fixture has the original overlapping approaches')
    assert(after<.003,'asphalt on concrete: '+after+' m²')
    assert(seams>50,'both surfaces must meet along the cut, got '+seams)
    assert(maxStep<.002,'maximum boundary grade mismatch: '+maxStep+' m')
    t.diagnostic('sampled overlap '+before.toFixed(3)+' → '+after.toFixed(5)+
      ' m²; '+seams+' seam samples, max grade mismatch '+maxStep.toFixed(6)+' m')
  })
}
