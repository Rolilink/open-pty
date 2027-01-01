// SPDX-License-Identifier: CC0-1.0
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import test from 'node:test'
import assert from 'node:assert/strict'
import {districtTerrain,districtBytes} from '../src/district_relief.js'
import {groundGeometry} from '../src/relief.js'
import {grade,previousGround} from './display_grade.mjs'

const read=name=>readFileSync('public/relief/'+name)
const legacy=previousGround()
const sum=b=>createHash('sha256').update(b).digest('hex')

test('district detail is a signed delta against the pinned base heights',()=>{
  const manifest=JSON.parse(read('districts.json'))
  const fine=read('districts.bin'),base=read('heights.bin')
  assert.equal(sum(base),manifest.baseSha256)
  assert.equal(sum(fine),manifest.sha256)
  assert.equal(fine.byteLength,districtBytes)
  assert.equal(manifest.columns*manifest.rows*2,districtBytes)
  assert.equal(manifest.step,25)
  assert.equal(manifest.vertical,'EGM2008, metres')
  const heights=new Int16Array(fine.buffer,fine.byteOffset,fine.byteLength/2)
  let changed=0
  for(const dm of heights)if(dm)changed++
  assert.equal(changed,manifest.changedNodes)
  assert(changed>1000000)
  const buf=base.buffer.slice(base.byteOffset,base.byteOffset+base.byteLength)
  assert.throws(()=>districtTerrain(JSON.parse(read('grid.json')),buf,[],new ArrayBuffer(64)),/Incomplete/)
})

// Independent OSM ele tags in the pinned extract. None is used to fit the
// DEM. Sparse spot checks, all in San Miguelito, not a citywide accuracy claim.
test('restore the four tagged summit profiles without moving station pads or water',()=>{
  const peaks=[
    [7804855345,-1430.7,-10002.8,261],   // Cerro Ventana
    [13227444412,191.9,-9901.4,222],    // Cerro Sonsonate
    [14454381453,59.4,-8766.2,232],     // Cerro Oscuro
    [14454381454,-1821.9,-8998.9,209]   // Cerro Yanaso
  ]
  let now=0,old=0
  for(const [id,x,z,h] of peaks){
    const diff=Math.abs(grade(x,z)-h)
    assert(diff<11,'peak '+id)
    now+=diff
    old+=Math.abs(legacy(x,z)-h)
  }
  assert(now/peaks.length<5&&now<old/5)
  for(const [x,z] of [[-792,-12148],[1479,-6648],[1268,-8759],[4245,-7426],
                     [-3071,-21302],[-5250,-25190],[0,0],[5200,-4310],[30000,-14000]]){
    assert(Math.abs(legacy(x,z)-grade(x,z))<.001,x+','+z)
  }
})

test('Blender sampler intersects the same terrain triangles in both districts',()=>{
  let seen25=0,cut=0
  for(const [x,z] of [[-2050,-9250],[-1600,-10200],[-3025,-14850],[-7975,-19100],
                     [-1450,-8250],[1300,-7200],[2800,-9250],[1525,-15200],[-3500,-21000]]){
    const mesh=groundGeometry(Math.floor(x/50)*50,Math.floor(z/50)*50,500,grade)
    const vertices=mesh.attributes.position,index=mesh.index
    for(let i=0;i<index.count;i+=3){
      let a=0,b=0,h=0
      for(const j of [i,i+1,i+2]){
        const n=index.getX(j)
        a+=vertices.getX(n)/3
        b+=vertices.getZ(n)/3
        h+=vertices.getY(n)/3
      }
      const d=grade.step(a,b)
      if(d===25)seen25++
      if(d===5)cut++
      assert(Math.abs(h-grade(a,b))<.0002,'grade at '+[a,b,d,h,grade(a,b)])
    }
    mesh.dispose()
  }
  assert(seen25>1000&&cut>0)
})
