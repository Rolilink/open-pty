// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {DoubleSide,Mesh,Raycaster,Vector3} from 'three'
import {tileMeshes} from '../src/geometry.js'
import {groundGeometry} from '../src/relief.js'
import {grade} from './display_grade.mjs'
import {surfaces} from './cinta_probes.mjs'

test('Kodak Paseo shutters meet their thresholds and clear the approach at both jambs and center',()=>{
  const read=file=>JSON.parse(readFileSync(file))
  const id='r18226470', key=read('models/streets.json').sites[id].tile
  const model=read('public/streets/'+key+'.json')[id]
  const buildings=read('public/city/'+key+'.json').buildings.filter(b=>b[0]===id)
  const [,mesh]=tileMeshes({buildings,roads:[],centro:{[id]:model}},new Set())
  mesh.traverse(o=>{if(o.isMesh)o.material.side=DoubleSide})
  mesh.updateMatrixWorld(true)
  const facade=surfaces([mesh])
  const patch=new Mesh(groundGeometry(-2300,1350,100,grade))
  const terrain=surfaces([patch])
  const [x,z]=buildings[0][3][0][0], [endX,endZ]=buildings[0][3][0].at(-1)
  const length=Math.hypot(endX-x,endZ-z),u=(endX-x)/length,v=(endZ-z)/length
  const point=(s,d)=>[x+u*s-v*d,z+v*s+u*d]
  // Along the mapped edge, sample just inside each guide, then on the
  // guide itself. The road ends before this recess, leaving ground exposed.
  for(const [a,b] of [[11.58,14.58],[21.92,24.92]]){
    for(const s of [a,a+.1,(a+b)/2,b-.1,b]){
      const guide=s===a||s===b
      const depth=guide?1.11:1.19
      const ground=Math.max(...terrain(...point(s,depth)))
      const landing=Math.max(...facade(...point(s,1.01)).filter(y=>y<ground+.25))
      assert(landing>ground && landing-ground<.055,'threshold at '+s)
      const [px,pz]=point(s,-3),[qx,qz]=point(s,depth)
      const eye=new Vector3(px,Math.max(...terrain(px,pz))+1.65,pz)
      const target=new Vector3(qx,landing+.04,qz)
      const ray=new Raycaster(eye,target.clone().sub(eye).normalize())
      const hit=ray.intersectObjects([mesh,patch],true)[0]
      assert(hit && hit.point.distanceTo(target)<.015,'visible base at '+s)
      const base=Math.min(...facade(...point(s,depth+.03),-1).filter(y=>y>landing-.025))
      assert(Math.abs(base-landing)<.012,'base seated at '+s)
      if(guide)continue
      for(const d of [.07,.42,.75,1.01]){
        const p=point(s,d)
        const floor=d<.86?Math.max(...terrain(...p)):landing
        const overhead=Math.min(...facade(...p,0).filter(y=>y>floor+.1))
        assert(Number.isFinite(overhead) && overhead-floor>2,'clearance at '+[s,d])
      }
    }
  }
})
