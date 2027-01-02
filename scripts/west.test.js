import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {makeTerrain,groundGeometry} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {nativePads} from '../src/metro.js'
import {cover} from '../src/west.js'
import {tileMeshes} from '../src/geometry.js'
import {buildRoad} from '../src/roadway.js'

const read=f=>JSON.parse(readFileSync(f))
const {source,routes,ways,wood}=read('public/west.json')
const index=new Map(ways.map(w=>[w.id,w]))
const height=makeTerrain(read('public/relief/grid.json'),readFileSync('public/relief/heights.bin').buffer,nativePads())
const ground=cutTerrain(height,ways)
const ray=(x,y,z,dy)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,dy,0))
for(const w of ways) {
  w.elevation=ground
  w.groundY=w.points.map(([x,,z])=>ground(x,z))
}
const meshes=buildRoad(T,ways)
const above=cover(T,ways,ground)
const roadGroup=new T.Group()
roadGroup.add(meshes,above)
roadGroup.updateMatrixWorld()
function subset(ids=[],refs=[]) {
  const data={roads:[],buildings:[]}
  for(const key of ['0_-1','-2_-2','-2_-3']) {
    const tile=read('public/city/'+key+'.json')
    data.roads.push(...tile.roads.filter(([id])=>ids.includes(id)))
    data.buildings.push(...tile.buildings.filter(([id])=>refs.includes(id)))
  }
  assert.equal(data.roads.length,ids.length)
  assert.equal(data.buildings.length,refs.length)
  return tileMeshes(data,new Set(),ground)
}

test('both Sur directions, both Norte directions and four El Dorado ramps preserve continuous directed edges',()=>{
  assert.equal(source.sha256,read('public/city/manifest.json').sha256)
  assert.equal(index.size,33)
  assert.equal(ways.length,index.size)
  for(const layer of ['centenario','crossings','east']) {
    assert.ok(!read('public/'+layer+'.json').ways.some(w=>index.has(w.id)))
  }
  assert.deepEqual(routes.surOut.underground,[26488072])
  assert.deepEqual(routes.surBack.underground,[386415590])
  assert.equal(Object.keys(routes).length,8)
  for(const r of Object.values(routes)) {
    const sequence=r.ways.map(id=>index.get(id))
    assert.deepEqual([sequence[0].nodes[0],sequence.at(-1).nodes[1]],r.nodes)
    for(let i=1;i<sequence.length;i++) {
      assert.equal(sequence[i-1].nodes[1],sequence[i].nodes[0])
      assert.deepEqual(sequence[i-1].points.at(-1),sequence[i].points[0])
    }
  }
  assert.equal(Object.values(wood.tiles).flat().length,1015)
})

test('grade, seams and full pavement width clear the terrain',()=>{
  let checks=0
  for(const w of ways) for(let i=1;i<w.points.length;i++) {
    const [x,y,z]=w.points[i-1],[a,b,c]=w.points[i],dx=a-x,dz=c-z,L=Math.hypot(dx,dz)
    assert.ok(L>0 && L<7.002 && Math.abs(b-y)<.065*L+.002)
    for(let k=0;k<=8;k++) for(let j=-4;j<=4;j++) {
      const t=k/8,s=j/8*w.width/L
      const gap=y+(b-y)*t-ground(x+dx*t-dz*s,z+dz*t+dx*s)
      assert.ok(gap>.01,w.id+' terrain '+gap)
      checks++
    }
  }
  assert.ok(checks>150000)
  for(const z of [-8000,-6000,-4000,-2000]) {
    const mesh=groundGeometry(-4000,z,2000,ground)
    const v=mesh.attributes.position
    for(let i=0;i<v.count;i++)
      assert.ok(Math.abs(ground(v.getX(i),v.getZ(i))-v.getY(i))<.001)
    mesh.dispose()
  }
})

test('both tubes have pavement and continuous overhead clearance across both lanes, including mitered bends',()=>{
  const group=new T.Group()
  const bores=ways.filter(w=>w.tunnel)
  group.add(buildRoad(T,bores),cover(T,bores,ground))
  group.updateMatrixWorld()
  for(const w of bores) for(let i=1;i<w.points.length;i++) {
    const [x,y,z]=w.points[i-1],[a,,c]=w.points[i],dx=a-x,dz=c-z
    for(const t of [.125,.375,.625,.875]) for(const side of [-3.45,-1.75,0,1.75,3.45]) {
      const offset=side/Math.hypot(dx,dz)
      const X=x+dx*t-dz*offset,Z=z+dz*t+dx*offset
      const hit=dy=>ray(X,y+1,Z,dy).intersectObject(group)[0]?.distance
      assert.ok(Math.abs(hit(-1)-1)<.05)
      const top=hit(1)
      assert.ok(top>=4.499 && top<5.01,w.id+' roof '+[i,t,side,top])
    }
  }
})

test('actual surface roads clear the viaduct crossings and remain above the tunnel roof',()=>{
  const [roads]=subset([619873990,152176395,619201450,619201451,82306585,82306593,1257548739,49863694,372145818,82306572])
  for(const [x,z] of [[-2332.1,-3970.8],[-2344.6,-3967.9],[-2330.9,-3961.3],[-2343.3,-3958.4],
    [410.7,-877.9],[374.7,-870.9],[397.4,-929.3],[361.5,-916.3],[349.7,-1014.7],
    [345.3,-972],[355.9,-1005.9],[363,-996.3]]) {
    const street=ray(x,65,z,-1).intersectObject(roads)[0]?.point.y
    const bottom=ray(x,street,z,1).intersectObject(meshes)[0]?.distance
    assert.ok(Number.isFinite(street)&&bottom>4.5,[x,z,street,bottom].join(' '))
  }
  for(const [x,z] of [[472,-1179],[466,-1171],[464,-1182],[459,-1174],[434,-1184],[436,-1175]]) {
    const street=ray(x,22,z,-1).intersectObject(roads)[0]?.point.y
    assert.ok(street>13.05&&street<16)
  }
})

test('the two toll roofs and hotel link leave room for the lower streets',()=>{
  const [,shells]=subset([],['w179183849','w360123295','w661612253'])
  for(const [x,y,z,h] of [[-2455,41,-3874,5],[-2447,41,-3877,5],[-2309,40.5,-3856,5],[234,7.33,-800.7,3.5]]) {
    const bottom=ray(x,y,z,1).intersectObject(shells)[0]?.distance
    assert.ok(bottom>h && bottom<7,x+' '+bottom)
  }
})

import {levelFor,nativeSites} from '../src/native.js'

const areaScenes=JSON.parse(readFileSync('scripts/area_scenes.json'))

test('native sites resist small zoom reversals and preserve named colour groups',()=>{
  for(const m of nativeSites().slice(3)) {
    const bytes=readFileSync(m.export)
    const doc=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)))
    const names=doc.materials.map(m=>m.name.split(' ').at(-1)).sort()
    // Both crossings keep their detail across the approach. Américas
    // groups its kerbs and deck fittings under the Asphalt material.
    const spanRadius={americas:1050,centenariotorres:770}[m.id]
    const finishes=m.bridge&&m.id!=='centenariotorres'
      ? ['Concrete','Metal','Paint',['chagres','pacora'].includes(m.id)?'Pavement':'Asphalt']
      : m.id==='ecuadoroeste'
        ? ['Concrete','Leaf','Trunk','Turf']
        : m.id==='naosbosque' ? ['Bark','Blossoms','Ground','Vegetation']
        // Street scenes group floors and planting for src/street_finish.js.
        : ['argentina','andresbello','uruguay','callecincuenta','calidoniacentral','cincodemayo','aquilino','sohocalles','calledos','paitillacalles','argentinaoeste'].includes(m.id)
          ? ['Concrete','Foliage','Ground','Metal']
        : m.id==='viaductocinco' ? ['Concrete','Ground','Metal']
        : ['cincodemayofrentes','cincuentaeste','cangrejotorres','cangrejonorte','argentinaaltas'].includes(m.id) ? ['Concrete','Glass','Metal']
        // Area scenes: floors carry planting, fronts carry glass and tiled roofs.
        : areaScenes[m.id] ? areaScenes[m.id].streets.length||areaScenes[m.id].planted
          ? ['Concrete','Foliage','Ground','Metal'] : ['Concrete','Glass','Ground','Metal']
        : ['argentinafrentes','argentinaeste','uruguayfrentes','uruguayeste','cincuentaoeste','cincuentalocales','cincuentatorres','calidonialocales',
          'uruguaylocales','obarriolocales','argentinalocales','uruguaytorres',
          'bellavistatorres','aquilinotorres',
          'calidoniafrentes','balboaaltas','paitillaaltas','cangrejooeste',
          'bellavistaaltas','cangrejoaltas','paitillasur','crestaaltas','obarrioaltas','viaespanaaltas','marbellaaltas'].includes(m.id)
          ? ['Concrete','Foliage','Glass','Metal']
        : ['Concrete','Glass','Metal','Paint']
    // A ruin has no glass. Area scenes may leave out a group but never add one.
    if(areaScenes[m.id])assert.ok(names.length>=2&&new Set(names).size===names.length&&names.every(n=>finishes.includes(n)),m.id+' '+names)
    else assert.deepEqual(names,finishes.sort())
    const primitives=doc.meshes.flatMap(m=>m.primitives)
    assert.equal(primitives.length,names.length)
    assert.ok(primitives.length<=4)
    assert.ok(primitives.every(p=>p.attributes.COLOR_0!=null && p.indices!=null))
    const lockRadius={naoscalzada:905,naossendero:895,naosbosque:755,
      cocolicanal:910,cocolipresas:1120,cocolitaller:980,
      cocolivias:940,cocoliborde:895,cocolinaves:960,pedroparadas:1210}[m.id]
    const phoneRadius=spanRadius??lockRadius??m.nearRadius??510
    assert.equal(levelFor(m,phoneRadius-1,true,'mid'),'near')
    assert.equal(levelFor(m,phoneRadius+10,true,'near'),'near')
    assert.equal(levelFor(m,phoneRadius+10,true,'mid'),'mid')
    assert.equal(levelFor(m,Math.ceil(phoneRadius*1.08),true,'near'),'mid')
    if(m.nearRadius) {
      assert.ok(m.nearRadius>=150&&m.nearRadius<=420,m.id)
      assert.equal(levelFor(m,phoneRadius+10,false,'near'),'near')
    }else if(spanRadius||lockRadius) {
      assert.equal(levelFor(m,560,true,'mid'),'near')
      assert.equal(levelFor(m,phoneRadius+10,false,'near'),'near')
    }else assert.equal(levelFor(m,560,true,'near'),'mid')
    assert.equal(levelFor(m,2100,false,'mid'),'mid')
    assert.equal(levelFor(m,2250,false,'mid'),'far')
  }
})

test('three-way junctions at the western Sur portal keep the full motorway surface through both bends',()=>{
  for(const [before,after,branch] of [[82306610,630792032,1126499083],[82306567,630792031,176099323]]) {
    const group=buildRoad(T,[before,after,branch].map(id=>index.get(id)))
    group.updateMatrixWorld()
    const [x,y,z]=index.get(before).points.at(-1)
    const tangent=([u,,v])=>{
      const d=Math.hypot(u-x,v-z)
      return [(u-x)/d,(v-z)/d]
    }
    const [ax,az]=tangent(index.get(before).points.at(-2))
    const [bx,bz]=tangent(index.get(after).points[1])
    const length=Math.hypot(bx-ax,bz-az)
    const dx=(bx-ax)/length,dz=(bz-az)/length
    for(let j=-40;j<=40;j++) for(const s of [-.7,-.35,-.15,-.04,.04,.15,.35,.7]) {
      const X=x-dz*j/10+dx*s,Z=z+dx*j/10+dz*s
      const depth=ray(X,y+1,Z,-1).intersectObject(group)[0]?.distance
      assert.ok(Math.abs(depth-1)<.05,[before,after,s,j,depth].join(' '))
    }
  }
})
