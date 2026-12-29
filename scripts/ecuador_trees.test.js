// Original checks by Sol for Open PTY, CC0 1.0.
// OSM records © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync,readFileSync} from 'node:fs'
import {ShapeUtils,Vector2,Vector3} from 'three'
import {calidoniaFurniture} from '../src/calidonia.js'
import {mexicoTree,mexicoTreeOwner,mexicoTrees} from '../src/mexico_trees.js'
import {blockStreet} from '../src/west.js'
import {tileMeshes} from '../src/geometry.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'
import {cutTerrain} from '../src/centenario.js'
import {loadSite,nativeSites,silhouette} from '../src/native.js'

const read=file=>JSON.parse(readFileSync(file))
const bytes=file=>new Uint8Array(readFileSync(file)).buffer
const city=read('public/city/-1_0.json')
const ground=cutTerrain(makeTerrain(read('public/relief/grid.json'),
  bytes('public/relief/heights.bin'),nativePads()),[])
const mapped=[
  [-1589.3531,271.6914],[-1584.5915,262.9871],[-1544.9814,254.0947],
  [-1562.884,252.7454],[-1491.4384,206.2156],[-1500.3458,201.2385],
  [-1494.1986,170.967],[-1481.9373,175.3136],[-1456.348,185.2677],
  [-1519.7879,151.0588],[-1514.8174,142.1555],[-1502.5671,121.3735],
  [-1509.3741,133.4622],[-1498.0914,113.8416],[-1493.4178,105.5244]
]
const displays=new Map([
  [6545724538,[-1546.0128,255.9354]],
  [6545724549,[-1498.2492,113.755]],
  [6545724550,[-1493.6282,105.4089]]
])
const owner=city.roads.filter(([id])=>id===mexicoTreeOwner)
function capture(draw) {
  const faces=[]
  let tint
  draw({
    tint(value){tint=value},
    triangle(a,b,c){faces.push({tint,vertices:[a,b,c]})},
    quad(a,b,c,d){this.triangle(a,b,c);this.triangle(a,c,d)}
  })
  return faces
}
const shapes=mexicoTrees.map(tree=>capture(batch=>mexicoTree(batch,ground,tree)))

test('checked OSM nodes retain their mapped position and each renders once through its tile owner',()=>{
  assert.equal(mexicoTreeOwner,384052614)
  assert.equal(owner.length,1)
  assert.equal(owner[0][1],7)
  assert.deepEqual(mexicoTrees.map(([id,node])=>[id,node]),mapped.map((p,i)=>[6545724536+i,p]))
  const cache=existsSync('.cache/ne-local.json')?read('.cache/ne-local.json'):null
  for(const [id,node,,,,,,,display] of mexicoTrees) {
    if(cache) {
      assert.deepEqual(cache['n'+id].p,node)
      assert.equal(cache['n'+id].tags.natural,'tree')
    }
    assert.deepEqual(display,displays.get(id))
    if(display) assert.ok(Math.hypot(display[0]-node[0],display[1]-node[1])<=2.5)
  }
  const route=capture(batch=>calidoniaFurniture(batch,mexicoTreeOwner,owner[0][3],ground))
  assert.deepEqual(route,shapes.flat())
  assert.deepEqual(capture(batch=>calidoniaFurniture(batch,380231546,[],ground)),[])
  const meshes=tileMeshes({roads:owner,buildings:[]},new Set(),ground)
  const position=meshes[0].geometry.attributes.position
  const treeVertices=route.flatMap(({vertices})=>vertices).flat()
  assert.deepEqual(position.array.slice(0,treeVertices.length),Float32Array.from(treeVertices))
})

test('tapered stems sit at exact grade and varied crowns stay within their offset envelopes',()=>{
  for(const [i,[id,node,bottom,radius,depth,flare,,[dx,dz],display=node]] of mexicoTrees.entries()) {
    const [x,z]=display, y=ground(x,z)
    const faces=shapes[i]
    const roots=faces.slice(0,16).flatMap(f=>f.vertices).filter(p=>p[1]===ground(p[0],p[2]))
    assert.equal(new Set(roots).size,8)
    const extent=Math.max(...roots.map(([a,,b])=>Math.hypot(a-x,b-z)))
    assert.ok(Math.abs(extent-flare)<1e-9)
    assert.ok(roots.every(([a,,b])=>Math.hypot(a-x,b-z)<=flare+1e-9))
    const points=faces.flatMap(f=>f.vertices)
    assert.ok(points.every(p=>p.every(Number.isFinite)&&p[1]>=ground(p[0],p[2])-1e-9),String(id))
    const greens=faces.filter(({tint})=>((tint>>8)&255)>(tint>>16))
    assert.ok(new Set(greens.map(f=>f.tint)).size>=5)
    const crown=greens.flatMap(f=>f.vertices)
    assert.ok(crown.every(([a,h,b])=>Math.hypot(a-x-dx,b-z-dz)<=radius &&
      h>=y+bottom && h<=y+bottom+depth+.01),String(id))
    assert.ok(Math.max(...crown.map(p=>p[1]))>y+bottom+depth*.94)
  }
})

const plan=read('models/skyline/ecuador.plan.json')
const project=vertices=>vertices.map(([x,,z])=>[x,z])
function box(points) {
  return [Math.min(...points.map(p=>p[0])),Math.max(...points.map(p=>p[0])),
    Math.min(...points.map(p=>p[1])),Math.max(...points.map(p=>p[1]))]
}
const boxesMeet=([a,b,c,d],[u,v,s,t])=>a<=v&&u<=b&&c<=t&&s<=d
function overlap(a,b) {
  for(const polygon of [a,b]) {
    for(let i=0;i<polygon.length;i++) {
      const [x,z]=polygon[i],[u,v]=polygon[(i+1)%polygon.length]
      const dot=([p,q])=>(v-z)*p-(u-x)*q
      const left=a.map(dot),right=b.map(dot)
      if(Math.max(...left)<Math.min(...right)||Math.max(...right)<Math.min(...left)) return false
    }
  }
  return true
}
const bounds=shapes.map(faces=>box(faces.flatMap(f=>project(f.vertices))))
function reaches(i,polygon) {
  const extent=box(polygon)
  return boxesMeet(bounds[i],extent) && shapes[i].some(({vertices})=>{
    const triangle=project(vertices)
    return boxesMeet(box(triangle),extent)&&overlap(triangle,polygon)
  })
}
function ribbon([x,z],[u,v],width) {
  const length=Math.hypot(u-x,v-z)
  const dx=(u-x)/length,dz=(v-z)/length
  const left=-dz*width/2,right=dx*width/2,cap=width*.09
  return [[x+left-dx*cap,z+right-dz*cap],[u+left+dx*cap,v+right+dz*cap],
    [u-left+dx*cap,v-right+dz*cap],[x-left-dx*cap,z-right-dz*cap]]
}

test('road overhangs retain 4.7 m above pavement and the Calle 33 flare clears its verge',()=>{
  const cache=existsSync('.cache/ne-local.json')?read('.cache/ne-local.json'):null
  const calle33Flare=shapes[2].slice(0,16).map(f=>project(f.vertices))
  for(const [id,width,,tileAxis] of city.roads) {
    // Check the tile ribbons and the checked axes used for the México pass.
    const exact=cache?.['w'+id]?.p??plan.features['w'+id]?.p
    const axes=[tileAxis]
    if(exact&&[384052614,380231546,28878225,380227014,384060298].includes(id)) axes.push(exact)
    for(const axis of axes) for(let j=1;j<axis.length;j++) {
      const road=ribbon(axis[j-1],axis[j],width), extent=box(road)
      for(const [i,faces] of shapes.entries()) {
        if(!boxesMeet(bounds[i],extent)) continue
        for(const {vertices} of faces) {
          const triangle=project(vertices)
          if(!boxesMeet(box(triangle),extent)||!overlap(triangle,road)) continue
          const floor=Math.min(...vertices.map(p=>p[1]))
          const pavement=Math.max(...triangle.map(p=>ground(...p)))+.55
          assert.ok(floor-pavement>4.7,`w${id}, n${mexicoTrees[i][0]}`)
        }
      }
      if(id===28878225) {
        const verge=ribbon(axis[j-1],axis[j],width+2)
        assert.ok(calle33Flare.every(t=>!overlap(t,verge)))
      }
    }
  }
})

test('crowns and trunks clear adjacent buildings and the Ecuador modeled median and walk',async()=>{
  for(const [id,,,rings] of city.buildings) {
    if(!bounds.some(b=>boxesMeet(b,box(rings[0])))) continue
    const [outer,...holes]=rings.map(r=>r.map(([x,z])=>new Vector2(x,z)))
    const triangles=ShapeUtils.triangulateShape(outer,holes)
    const points=[...outer,...holes.flat()].map(p=>p.toArray())
    for(const face of triangles) for(let i=0;i<shapes.length;i++) {
      assert.ok(!reaches(i,face.map(j=>points[j])),`${id}, n${mexicoTrees[i][0]}`)
    }
  }
  const far=read('models/far.json')
  for(const id of ['ecuador','nino']) {
    const site=nativeSites().find(s=>s.id===id)
    if(id==='ecuador') assert.deepEqual([site.x,site.z],plan.base)
    const levels=[silhouette(far[id]),silhouette(read('public/'+id+'-mid.json')),
      await loadSite(site,bytes(site.url))]
    for(const scene of levels) {
      scene.position.set(site.x,site.groundM,site.z)
      scene.updateMatrixWorld(true)
      scene.traverse(mesh=>{
        if(!mesh.isMesh) return
        const {index,attributes:{position}}=mesh.geometry
        for(let k=0;k<(index?.count??position.count);k+=3) {
          const triangle=[k,k+1,k+2].map(j=>{
            const v=new Vector3().fromBufferAttribute(position,index?index.getX(j):j)
              .applyMatrix4(mesh.matrixWorld)
            return [v.x,v.z]
          })
          for(let i=0;i<shapes.length;i++) {
            assert.ok(!reaches(i,triangle),`${id} mesh, n${mexicoTrees[i][0]}`)
          }
        }
      })
    }
  }
})

test('the eight median trees have soil beneath the trunks and both beds clear the carriageways',()=>{
  const audit=read('models/skyline/ecuadoroeste-audit.json')
  const colors=new Set([0x759044,0xe5b94c,0xb38539])
  const beds=capture(batch=>{
    batch.street=()=>{}
    batch.tree=()=>{}
    blockStreet(batch,mexicoTreeOwner,owner[0][3],7,.425,ground)
  }).filter(f=>colors.has(f.tint))
  const turf=beds.filter(f=>f.tint===0x759044)
  assert.ok(turf.length>=100)
  for(const [id,node,,,,,,,station=node] of mexicoTrees){
    const [x,z]=station
    const probe=[[x-.001,z],[x,z+.001],[x+.001,z]]
    const expected=id<=6545724537 || id>=6545724545
    assert.equal(turf.some(t=>overlap(project(t.vertices),probe)),expected,String(id))
  }
  for(const {tint,vertices} of beds){
    const tri=project(vertices)
    for(const [x,y,z] of vertices){
      const h=y-ground(x,z)
      if(tint===0x759044)assert.ok(Math.abs(h-.49)<.0001)
      else assert.ok(h>=.1799&&h<=.5501)
    }
    for(const id of [384052614,380231546,28878225,265035155,380227014,384060298]){
      const road=city.roads.find(r=>r[0]===id)
      const axis=audit.ways['w'+id].vertices_xz_m
      for(let j=1;j<axis.length;j++){
        const poly=ribbon(axis[j-1],axis[j],road[1])
        assert.ok(!overlap(tri,poly),'bed reaches w'+id)
      }
    }
  }
})
