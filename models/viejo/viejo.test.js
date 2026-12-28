import test from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import {build} from './index.js'

const records=build(T)
const [tower,cathedral,cabildo,terrin,alarcon,domingo]=records
const geometry=r=>r.object.children[0].geometry
const vector=(...args)=>new T.Vector3(...args)

test('six independently pickable sites, two generated building extrusions',()=>{
  assert.equal(records.length,6)
  assert.equal(new Set(records.map(r=>r.name)).size,6)
  assert.deepEqual(records.flatMap(r=>r.replaces),['w669457331','w1095209538'])
  for(const r of records) {
    assert.equal(r.heightBasis,'Model estimate')
    assert.ok(r.lat>9.0064 && r.lat<9.0085 && r.lon>-79.4862 && r.lon< -79.4848)
    assert.ok(r.sources.every(s=>new URL(s).protocol==='https:'))
    assert.ok(r.sources.some(s=>s.startsWith('https://commons.wikimedia.org/wiki/File:')))
    for(const id of r.replaces) assert.ok(r.sources.includes('https://www.openstreetmap.org/way/'+id.slice(1)))
  }
  assert.equal(tower.heightM,28.5)
  assert.ok(tower.sources.some(s=>s.includes('uninorte.edu.co')))
  assert.ok(records.slice(1).every(r=>r.heightM>4 && r.heightM<10))
})

test('repeated builds have identical data and independent objects',()=>{
  const second=build(T)
  const texture=r=>r.object.children[0].material.map
  assert.equal(new Set(records.map(texture)).size,1)
  assert.notEqual(texture(second[0]),texture(tower))
  assert.deepEqual(texture(second[0]).image.data,texture(tower).image.data)
  for(const [i,r] of records.entries()) {
    assert.notEqual(second[i].object,r.object)
    assert.notEqual(geometry(second[i]),geometry(r))
    for(const k of ['position','normal','color','uv']) {
      assert.deepEqual(geometry(r).attributes[k].array,geometry(second[i]).attributes[k].array)
    }
    assert.deepEqual(geometry(r).index.array,geometry(second[i]).index.array)
  }
})

for (const r of records) test(r.name+' — ground, normals and triangle quality',()=>{
  const {object,name,heightM}=r
  assert.equal(object.name,name)
  assert.ok(object.isGroup && object.position.length()===0)
  assert.equal(object.children.length,1)
  const [mesh]=object.children
  assert.ok(mesh.isMesh && mesh.material.vertexColors && mesh.material.side===T.FrontSide)
  assert.ok(mesh.castShadow && mesh.receiveShadow)
  const {attributes,index,boundingBox:box,boundingSphere:sphere}=geometry(r)
  const {position,normal,color}=attributes
  const center=box.getCenter(vector())
  assert.ok(Math.hypot(center.x,center.z,box.min.y)<0.0001)
  assert.ok(Math.abs(box.max.y-heightM)<0.001)
  for(const attr of Object.values(attributes)){
    assert.equal(attr.count,position.count)
    assert.ok(attr.array.every(Number.isFinite))
  }
  assert.ok(color.array.every(n=>n>=0 && n<=1))
  assert.ok(index.count>0 && index.count<18000 && index.count%3===0)
  assert.ok(index.array.every(i=>i<position.count))
  const v=vector(), tri=new T.Triangle()
  for(let i=0;i<position.count;i++) {
    assert.ok(Math.abs(v.fromBufferAttribute(normal,i).length()-1)<1e-5)
    assert.ok(v.fromBufferAttribute(position,i).distanceTo(sphere.center)<=sphere.radius+1e-5)
  }
  for(let i=0;i<index.count;i+=3) {
    const a=index.getX(i)
    tri.setFromAttributeAndIndices(position,a,index.getX(i+1),index.getX(i+2))
    assert.ok(tri.getArea()>1e-6,'tiny triangle '+i/3)
    assert.ok(tri.getNormal(v).dot(vector().fromBufferAttribute(normal,a))>0.9,'folded face '+i/3)
  }
})

// Independent WGS84 control points from the Geofabrik Panama PBF, including
// wall ends well away from each object's centre. Coordinates are lon,lat.
test('mapped ground corners and wall ends stay registered after centering',()=>{
  const checks=[
    [tower,669457331,[[-79.485298,9.0067374],[-79.4852118,9.0066673],[-79.485224,9.0067488]]],
    [cathedral,1095209540,[[-79.485305,9.0071729],[-79.485256,9.0069118]]],
    [cathedral,1095209539,[[-79.4851996,9.0071926],[-79.4849857,9.006806]]],
    [cabildo,1095209538,[[-79.4852088,9.006651],[-79.4850674,9.0065263]]],
    [cabildo,1095209548,[[-79.4848654,9.0065915]]],
    [terrin,1095209545,[[-79.485867,9.0069592],[-79.4854332,9.0069409]]],
    [alarcon,1095209534,[[-79.4852479,9.0077239],[-79.4853726,9.007594]]],
    [domingo,1095209530,[[-79.4859177,9.0083667],[-79.4855214,9.0084145]]],
    [domingo,1095209532,[[-79.4859645,9.0077769],[-79.4859974,9.0080077]]]
  ]
  for(const [r,id,points] of checks) {
    assert.ok(r.sources.includes('https://www.openstreetmap.org/way/'+id))
    const p=geometry(r).attributes.position
    for(const [lon,lat] of points) {
      const x=(lon-r.lon)*109967, z=(r.lat-lat)*110601
      let nearest=Infinity
      for(let i=0;i<p.count;i++) if(p.getY(i)===0) {
        nearest=Math.min(nearest,Math.hypot(x-p.getX(i),z-p.getZ(i)))
      }
      assert.ok(nearest<1.35,id+' missed corner by '+nearest+' m')
    }
  }
})

const rotate=v=>v.applyAxisAngle(vector(0,1,0),Math.PI/18)
function firstHit(record,origin,direction,far) {
  const start=rotate(vector(...origin))
  start.x-=(record.lon+79.48525)*109967
  start.z-=(9.0067-record.lat)*110601
  const ray=new T.Raycaster(start,rotate(vector(...direction)),0,far)
  return ray.intersectObject(record.object,true)[0]?.distance ?? Infinity
}

// Stop just inside the masonry, before any stair or handrail.
function facade(side,x,y) {
  const [u,v]=[[1,0],[0,1],[-1,0],[0,-1]][side]
  return firstHit(tower,[-0.78+u*x-8*v,y,-0.22+v*x+8*u],[v,0,-u],5.01)
}
test('twelve belfry openings, curved heads, solid piers and ring below',()=>{
  for(let side=0;side<4;side++) {
    for(const x of [-2.49,0,2.49]) {
      assert.equal(facade(side,x,24.58),Infinity)
      assert.equal(facade(side,x,26.73),Infinity)
      assert.ok(facade(side,x+0.66,26.73)<4)
      assert.ok(facade(side,x,27.42)<4)
      assert.ok(facade(side,x,22.78)<4)
    }
    for(const x of [-1.23,1.23]) assert.ok(facade(side,x,24.58)<4)
  }
})
test('plaza breach, eastern arch, north stair chase and solid south base',()=>{
  assert.equal(facade(1,0,3.8),Infinity)
  assert.ok(facade(1,0,1.88)<3.3)
  assert.equal(facade(3,2.4,3.6),Infinity)
  assert.ok(facade(3,2.4,5.45)<3.3)
  assert.ok(facade(0,0,3.8)<3.3)
  const chase=facade(2,-1.41,13.54)
  assert.ok(chase>4.4 && chase<4.65)
  assert.equal(facade(2,0.85,18.2),Infinity)
})

test('open nave, asymmetric walls and actual west window voids',()=>{
  for(const z of [-43.88,-36.74,-29.23]){
    assert.equal(firstHit(cathedral,[0,5.52,z],[1,0,0],5),Infinity)
    assert.ok(firstHit(cathedral,[0,2.25,z],[1,0,0],5)<3)
  }
  for(const z of [-47,-35,-20]){
    assert.equal(firstHit(cathedral,[13.45,0.94,z],[0,1,0],30),Infinity)
    assert.ok(Math.abs(firstHit(cathedral,[13.45,25,z],[0,-1,0],30)-24.68)<0.02)
  }
  assert.equal(firstHit(cathedral,[13,1.1,-57],[0,0,1],10),Infinity)
  assert.ok(firstHit(cathedral,[20,1.1,-57],[0,0,1],10)<6)
  assert.equal(firstHit(cathedral,[28,4.5,-34],[-1,0,0],6),Infinity)
})

test('walkway clears the chancel steps and the west wall stub',()=>{
  // Sample the centreline and both edges of the deck from above.
  for(const offset of [-0.72,0,0.72]) for(let j=0;j<=36;j++) {
    const t=0.04+j/40
    const x=14.25-6.6*t-0.802*offset, z=-10.1+8.85*t-0.598*offset
    const y=10-firstHit(cathedral,[x,10,z],[0,-1,0],12)
    assert.ok(Math.abs(y-(0.35+0.65*t))<0.002,'clearance at '+[x,z,y])
  }
})

test('Terrín arch, Alarcón window and Cabildo yard remain open',()=>{
  assert.equal(firstHit(terrin,[-31.85,1.6,-43.2],[0,0,-1],3),Infinity)
  assert.ok(firstHit(terrin,[-31.85,2.32,-43.2],[0,0,-1],3)<2)
  assert.equal(firstHit(alarcon,[10,2.5,-79.25],[1,0,0],4),Infinity)
  assert.ok(firstHit(alarcon,[10,4.7,-79.25],[1,0,0],4)<3)
  assert.equal(firstHit(cabildo,[12.5,12,16],[0,-1,0],13),Infinity)
  assert.ok(firstHit(cabildo,[10.2,12,16],[0,-1,0],13)<12)
})

test('Santo Domingo clears the edge of the mapped path',()=>{
  // w550789882 segment beside the southern frontage, 1.8 m wide in tile 1_-3.
  for(let x=-57;x<=-2;x+=0.5) {
    const northEdge=-129.13-(x+62.18)*1.67/64.27-0.9
    assert.equal(firstHit(domingo,[x,12,northEdge],[0,-1,0],13),Infinity)
  }
  assert.ok(firstHit(domingo,[-47,12,-131.53],[0,-1,0],13)<7)
})
