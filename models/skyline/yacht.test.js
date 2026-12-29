// Plan © OpenStreetMap contributors (ODbL 1.0). See yacht.md.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync, readFileSync} from 'node:fs'
import {homedir} from 'node:os'
import {basename} from 'node:path'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

const asset = ext => new URL('./yacht.'+ext, import.meta.url)
const glb = readFileSync(asset('glb'))
const meta = JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)))
const {scene} = await new GLTFLoader().parseAsync(
  glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
scene.updateMatrixWorld(true)
const parts = []
scene.traverse(obj => { if (obj.isMesh) parts.push(obj) })

test('editable scene and embedded binary are free of local paths and backups', () => {
  const native = readFileSync(asset('blend'))
  assert.equal(native.toString('ascii',0,7),'BLENDER')
  assert.equal(existsSync(asset('blend1')),false)
  for (const data of [native,glb]) {
    for (const marker of ['/Users/', '/private/', '/home/', homedir(), basename(homedir())]) {
      if (marker.length>=5) assert.ok(!data.includes(marker),'local metadata')
    }
  }
  for (const label of ['Glazed hull above the parking deck','Mid Blue rail fronts','Near Divided lights','Glass prow rising to 196 m'])
    assert.ok(native.includes(label))
  assert.match(meta.asset.copyright,/OpenStreetMap contributors/)
  assert.equal(meta.buffers.length,1)
  assert.ok(!meta.buffers[0].uri && !meta.images && !meta.textures && !meta.extensionsRequired)
})

test('one mesh, four opaque vertex-coloured finishes, indexed nondegenerate triangles', () => {
  assert.equal(meta.meshes.length,1)
  assert.deepEqual(parts.map(m=>m.material.name).sort(),['Concrete','Glass','Metal','Paint'])
  const triangle = new T.Triangle()
  let triangles = 0
  for (const {geometry:g,material:m} of parts) {
    assert.ok(m.vertexColors && !m.transparent && m.color.getHex()===0xffffff)
    const pos = g.attributes.position
    assert.ok(pos.count < 65536 && g.attributes.color.count===pos.count)
    for (const attr of Object.values(g.attributes)) assert.ok(attr.array.every(Number.isFinite))
    for (let i=0; i<g.index.count; i+=3) {
      triangle.setFromAttributeAndIndices(pos,g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2))
      assert.ok(triangle.getArea()>1e-7)
      triangles++
    }
  }
  assert.ok(triangles>1000 && triangles<15000)
})

const city=JSON.parse(readFileSync(new URL('../../public/city/-1_-1.json',import.meta.url)))
const plan=JSON.parse(readFileSync(new URL('./balboa.plan.json',import.meta.url))).sites.yacht
const [X,Z]=plan.origin
const theta=plan.angle*Math.PI/180, c=Math.cos(theta), s=Math.sin(theta)
const world=(x,y,h)=>new T.Vector3(x*c-y*s,h,-x*s-y*c)
const verts=[]
for(const mesh of parts){
  const pos=mesh.geometry.attributes.position
  for(let i=0;i<pos.count;i++) verts.push(new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(mesh.matrixWorld))
}
function near(a,b,tolerance=.008){
  assert.ok(Math.abs(a-b)<tolerance,a+' vs '+b)
}
function hit(x,y,h,dx=0,dy=0,dz=-1){
  return new T.Raycaster(world(x,y,h),world(dx,dy,dz)).intersectObject(scene)[0]
}
function contains(x,z,ring){
  let inside=false
  for(let i=0;i<ring.length;i++){
    const [a,b]=ring[i], [d,e]=ring[(i+1)%ring.length]
    if((z>b)!==(z>e) && x<a+(z-b)*(d-a)/(e-b)) inside=!inside
  }
  return inside
}

test('w1573432472 upper plan and 50 residential floors above seven podium levels',()=>{
  const ref=plan.footprints
  const tower=ref.w1573432472
  const lower=ref.w1573432473
  assert.equal(Number(tower.t['building:levels']),57)
  assert.equal(Number(lower.t['building:levels']),7)
  const bands=new Set()
  for(const p of verts) {
    if(p.y<22.39 || p.y>182.4) continue
    const f=Math.round((p.y-22.412)/3.2)
    if(Math.abs(p.y-(22.412+3.2*f))<.001) bands.add(f)
  }
  assert.deepEqual([...bands].sort((a,b)=>a-b),Array.from({length:50},(_,i)=>i))
  for(const [x,z] of tower.p.slice(0,-1)) {
    for(const f of [0,10,22,38,49]) {
      assert.ok(verts.some(p=>Math.abs(p.y-22.412-3.2*f)<.001&&
        Math.hypot(p.x+X-x,p.z+Z-z)<.001),[f,x,z])
    }
  }
  for(let i=0;i<6;i++){
    const z=4.6+2.9*i
    assert.ok(verts.some(v=>Math.abs(v.y-z)<.001))
    assert.ok(verts.some(v=>Math.abs(v.y-z-.42)<.001))
  }
})

test('sloped dark prow reaches the mapped 196 m above a stepped service roof',()=>{
  near(Math.max(...verts.map(p=>p.y)),196)
  near(Math.min(...verts.map(p=>p.y)),0)
  near(hit(0,10,203)?.point.y,186.88)
  near(hit(3.8,23,201)?.point.y,182.53)
  const leading=hit(-3.9,-25,205)?.point.y
  const aft=hit(1,-6,205)?.point.y
  assert.ok(leading>194 && aft<192 && aft>190)
  near(leading-aft,19*.216)
})

test('no encroachment on Torre Miramar, the three streets or the surrounding block',()=>{
  const main=city.buildings.find(w=>w[0]==='w146641906')
  const neighbor=city.buildings.find(w=>w[0]==='w386567271')
  assert.equal(main[1],196)
  const edges=[]
  for(const id of [860209444,28878111,561329246]){
    const [,width,,points]=city.roads.find(w=>w[0]===id)
    for(let j=1;j<points.length;j++){
      const pt=([x,z])=>new T.Vector3(x-X,0,z-Z)
      edges.push([new T.Line3(pt(points[j-1]),pt(points[j])),width/2+1])
    }
  }
  const q=new T.Vector3()
  for(const p of verts){
    assert.ok(!contains(p.x+X,p.z+Z,neighbor[3][0]))
    if(p.y>7) assert.ok(contains(p.x+X,p.z+Z,main[3][0]))
    const flat=p.clone().setY(0)
    for(const [edge,r] of edges)
      assert.ok(edge.closestPointToPoint(flat,true,q).distanceTo(flat)>r,'in street')
  }
})

test('clear approach, sheltered entry, planters, recessed doors and pool terrace',()=>{
  // All measurements are features of this design, not surveys.
  for(const x of [-8,-4,0,4,8]) assert.equal(hit(x,-35,4),undefined)
  near(hit(0,-33.33,.6,0,0,1)?.point.y,3.53)
  near(hit(0,-40,2,0,1,0)?.distance,40-31.84)
  near(hit(0,-33.11,2.3)?.point.y,.14)
  for(let j=0;j<5;j++) near(hit(-6.74+.46*j,-33.1,2)?.point.y,1.12+.045*(j%3))
  near(hit(6,-26,40)?.point.y,22.53)
  for(let i=0;i<28;i++) {
    const z=5.01+.58*i+.044
    near(hit(-4,-40,z,0,1,0)?.distance,40-32.94)
  }
})
