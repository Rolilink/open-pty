import {test} from 'node:test'
import {roofMask} from './roof_mask.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite} from '../src/native.js'
import {landmarks} from '../src/models.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads,prepareMetro,stationPads} from '../src/metro.js'
import {cutTerrain} from '../src/centenario.js'
import {buildRoad} from '../src/roadway.js'

import {grade as displayGrade} from './display_grade.mjs'

// Bounds in metres. Check every near vertex against the rendered grade,
// including the ends of the sloping approaches and the buried footings.
// Area scenes keep their measured bounds beside their plan.
const areaLimits=Object.fromEntries(Object.entries(JSON.parse(readFileSync('scripts/area_scenes.json')))
  .filter(([,r])=>r.limits).map(([id,r])=>[id,r.limits]))
const canalLimits={
  ...areaLimits,
  biomuseo:[-2764,-2683,4155.9,4265.3,-1.88,22.57],
  amadorlocal:[-2838,-2779,3766,3918,-2.1,11.66],
  biojardin:[-2887.2,-2571.5,3978,4447.3,-.44,13.94],
  amadorpaseo:[-2894.2,-2723.6,3567.2,4153.4,-.16,12.04],
  // Control house stands on the lock island. Inspect the supported
  // floor, water and passage arches in miraflores.test.js. The
  // closed lower envelope extends below the estimated water surface.
  miraflores:[-7888,-7847,-2954,-2912,12.65,34.7],
  miracanal:[-8183,-7508,-3255,-2566,-14.8,33.67],
  miracine:[-7788,-7733,-3031,-2977,-1.39,25.11],
  // The terrace, not the coarse terrain grid, carries the service row.
  // Walking and threshold contacts are checked on each released tier.
  miraloma:[-8040,-7618,-3250,-2803,-6.63,21.5],
  miracalle:[-7939,-7685,-3242,-3010,-.13,10.21],
  mirataller:[-7999,-7818,-3206,-3013,6.98,17.90],
  // Bounds include the Canal apron, road crowns and all workshop bases.
  cocolicanal:[-8043.16,-6995.93,-1856.19,-553.74,-11.33,46.45],
  cocolitorre:[-7763.36,-7719.51,-1436.59,-1359.4,23.71,63.82],
  cocolipresas:[-8228.97,-6665.4,-2170.66,-393.38,-1.5,28.73],
  cocolinaves:[-7949.84,-6960.08,-1992.98,-674.89,-16.78,35.7],
  cocolitaller:[-8068.22,-6874.15,-2008.81,-531.5,10.96,35.7],
  cocolivias:[-8113.71,-6854.46,-1949.09,-518.21,-0.03,37.26],
  cocoliborde:[-7904.9,-7253.79,-1473.09,-670.96,4.84,20.97],
  // The lock surface carries the rail equipment. Check the adjacent
  // grades independently in pedromiguel_approach.test.js.
  pedroequipos:[-10219.71,-9984.15,-5284.55,-5032.31,4.3,22.22],
  pedronaves:[-10385.94,-10112.71,-5490.91,-5284.19,-1.82,14.89],
  pedropatio:[-10084.88,-9761.58,-5289.7,-5010.74,-0.25,15.64],
  pedrovia:[-10377.49,-9749.03,-5537.73,-5023.42,-0.28,11.37],
  pedroparadas:[-10866.02,-9759.32,-6088.74,-5272.58,-0.52,11.55],
  // Bounds include the entire waterfront and its beach approaches.
  naosplayita:[-1139.07,-1024.58,6090.09,6192.58,-0.17,13.09],
  naoslaboratorio:[-1502.91,-1193.93,5807.87,6072.91,-0.33,14.6],
  naosmuelle:[-1786.4,-1313.38,5485.09,6002.64,-2.88,8.18],
  naosculebra:[-1100.72,-894.58,6202.85,6570.9,-0.21,6.84],
  naosharbour:[-1529.5,-1379.11,6070.1,6173.06,-0.06,17.92],
  naoscalzada:[-2075.1,-891.18,5129.19,6093.02,-0.14,8.6],
  naosparque:[-1191.88,-884.04,5988.81,6067.99,-1.92,9.15],
  naossendero:[-1769.8,-883.57,5495.63,6581.29,-0.46,5.2],
  naosbosque:[-1596.68,-909.25,5789.72,6555.48,-0.07,15.95],
  // Measure the historic square and each landscape against its local display grade.
  cascocatedral:[-1720.08,-1655.8,1897.53,1941.37,-1.88,34.15],
  cascoplaza:[-1645.29,-1596.71,1904.23,1974.28,-0.14,13.3],
  peatonal:[-2344,-2071,909,1715,-.24,8.55],
  argentina:[-876.98,-337.33,-2132.75,-1947.9,-0.17,13.36],
  andresbello:[-733.67,-611.24,-2298.59,-2111.71,-0.33,19.16],
  argentinafrentes:[-943.54,-484.9,-2160.79,-2033.9,-1.14,17.57],
  argentinaeste:[-873.12,-347.37,-2154.68,-1944.94,-1.28,69.86],
  uruguayfrentes:[-673,-539.55,-918.61,-734.36,-0.61,35.15],
  uruguayeste:[-770.34,-449.94,-1008.34,-659.35,-0.93,75.56],
  callecincuenta:[-633.31,29.12,-1398.3,-983.68,-0.33,14.03],
  calidoniacentral:[-2289.79,-2132.55,242.16,778.58,-0.21,10.18],
  cincodemayo:[-2503.99,-2131.88,737.45,1011.01,-0.31,21.34],
  calidoniafrentes:[-2327.64,-2059.43,266.17,611.89,-1.84,26.79],
  viaductocinco:[-2504.36,-1815.09,660.29,1171.46,-0.64,20.08],
  cincuentaeste:[-313.63,43.28,-1409.33,-1179.04,-1.45,89.87],
  cincuentaoeste:[-569.17,-397.72,-1253.84,-1050.49,-3.04,233.04],
  cincuentalocales:[-621.77,-319.41,-1161.55,-981.86,-0.56,31.72],
  uruguaytorres:[-831.5,-265.42,-887.26,-700.57,-1.31,124.04],
  bellavistatorres:[-910.09,-257.71,-1144.19,-649.03,-3.17,124.31],
  calidonialocales:[-2351.92,-2072.85,243.19,1061.48,-1.55,24.96],
  cincodemayofrentes:[-2502.11,-2161.56,713.9,949.61,-3.45,43.16],
  argentinalocales:[-968.58,-285.24,-2159.88,-1903.18,-4.51,30.92],
  cincuentatorres:[-572.73,-27.41,-1468.71,-1179.03,-2.21,148.67],
  cangrejotorres:[-904.01,-433.06,-2254.41,-1889.89,-2.39,168.39],
  uruguaylocales:[-840.66,-346.02,-1061.99,-652.13,-2.34,29.9],
  aquilino:[-624.58,-220.49,-1242.24,-640.37,-0.12,11.96],
  aquilinotorres:[-791.94,-163.88,-1338.02,-680.92,-3.65,139.19],
  uruguay:[-783.12,-368.63,-1021.03,-645.74,-0.12,13.59],
  sohocalles:[-274.7,586.81,-2069.1,-1364.31,-0.26,28.74],
  obarriolocales:[-261.11,155.14,-1620.01,-1149.49,-3.42,225.83],
  balboaaltas:[-1175.71,-897.71,-888.63,-495.24,-3.34,191.35],
  paitillaaltas:[264.13,583.25,-500.89,-137.48,-10.38,143.83],
  cangrejooeste:[-1192.13,-950.47,-1821.88,-1608.57,-3.25,108.1],
  calledos:[-837.33,-287.29,-1499.64,-1148.14,-0.23,16.62],
  bellavistaaltas:[-1406.07,-1101.77,-1256.84,-509.4,-7.75,127.46],
  cangrejoaltas:[-1149.07,-734.93,-2074.04,-1781.29,-3.5,110.74],
  paitillasur:[270.63,398.1,-427.42,-74.59,-5.18,99.05],
  cangrejonorte:[-1207.63,-1005.11,-2250.21,-1992.19,-5.74,130.54],
  crestaaltas:[-1575.03,-951.46,-1126.07,-576.05,-7.29,77.3],
  obarrioaltas:[-499.02,411.91,-2023.65,-1524.46,-1.23,158.04],
  paitillacalles:[257.22,612.06,-407.19,10.71,-0.12,11.2],
  viaespanaaltas:[-1058.06,-644.68,-1620.56,-1232.1,-4.98,66.98],
  marbellaaltas:[-178.37,178.1,-962.71,-792.54,-2.59,66.07],
  argentinaoeste:[-1311.12,-862.03,-2120.41,-1844.22,-0.22,17.17],
  argentinaaltas:[-1312.75,-939.43,-2096.66,-1907.57,-4.64,67.16],
  santuarionacional:[-344.21,-257.66,-1613.99,-1536.34,-0.91,25.68],
  samuelnorte:[-421.07,-61.98,-1802.31,-1572.03,-1.47,126.52],
  cruzherrera:[-256.29,18.89,-1642.1,-1201.38,-0.22,12.44],
  samuellewis:[-478.59,-30.45,-1792.22,-1488.39,-0.22,13.79],
  samuelsur:[-434.99,-40.41,-1755.14,-1487.19,-1.82,134.19],
  federicoboyd:[-886.21,-710.61,-1254.83,-590.51,-0.22,14.67],
  saberverde:[-7132.23,-6483.61,-3670.52,-2991.89,-0.22,12.76],
  mariaverde:[6010.88,6767.02,-6664.28,-5987.02,-0.16,11.19],
  amadorpatio:[-2915.2,-2780.6,3961,4169.6,-.17,13.6]
}
const read=f=>JSON.parse(readFileSync(f))

// Only the 4 m wearing course on the retained road extends south of
// the parking junction. Its ribbon overlaps each end by 36 cm.
const accessPlan=read('models/skyline/miraloma.plan.json').features.w263956805.points
const accessEnd=new T.Line3(...accessPlan.slice(3,5).map(([x,z])=>new T.Vector3(x,0,z)))
function onArrivalExit(v,dy) {
  const p=new T.Vector3(v.x,0,v.z)
  const nearest=accessEnd.closestPointToPoint(p,true,new T.Vector3())
  return p.distanceTo(nearest)<=Math.hypot(2,.36)+.005&&Math.abs(dy-.388)<.008
}
const grid=read('public/relief/grid.json'),buffer=readFileSync('public/relief/heights.bin').buffer
const raw=makeTerrain(grid,buffer)
const meta=read('public/city/manifest.json')
const data=read('public/east.json'),{ways,curbs}=data
const ground=cutTerrain(makeTerrain(grid,buffer,[...nativePads(),...stationPads(raw)]),ways)
// Atlapa follows the local cuts below the existing Corredor Sur decks.
const atlapaGround=cutTerrain(makeTerrain(grid,buffer,nativePads()),read('public/crossings.json').ways)
const layers=read('public/corridors.json')
prepareMetro(layers,ground)
const tracks=Object.values(layers).flat().filter(([kind])=>kind==='metro2'||kind==='metro1')
const sites=nativeSites()
const park=read('models/skyline/cinta.plan.json')
const strip=new Set(park.areas.map(m=>m.id))
// Check every new park vertex against the parcel and local DEM.
// Only shoreline stonework and supports for the three waterfront paths
// may extend to the bottom of the tide skirt.
const eastPlan=read('models/skyline/cinta_east.plan.json')
const parkLimits={
  cintacanchas:[-929.5,-608,-559.5,-254,17.3],
  cintamiramar:[-655,-282,-635,-272,17.1],
  cintamarbella:[-317,146,-628,-477,15.7],
  cintaplaza:[79.8,300.2,-572,-335.8,17.1]
}
function eastParkVertex(id,{x,y,z}){
  const [lo,hi,n,s,max]=parkLimits[id]
  const offset=y-ground(x,z)
  if(x<lo||x>hi||z<n||z>s||y< -1.581||y>max||offset>13.55)return false
  if(offset>=-.65)return true
  if(id==='cintacanchas' && x>=-760.4 && x<=-707.5 && z>=-533.2 && z<=-501 &&
    offset>=-1.45)return true // recessed tennis and pool rims
  if(id==='cintaplaza' && x>=218 && x<=280 && z>=-485 && z<=-393 &&
    offset>=-1.56)return true // stepped water basins
  const closeTo=(k,r)=>{
    const pts=eastPlan.features['w'+k].points
    for(let i=1;i<pts.length;i++){
      const [u,v]=pts[i-1],a=pts[i][0]-u,b=pts[i][1]-v
      if(Math.abs(x-u)>Math.abs(a)+r || Math.abs(z-v)>Math.abs(b)+r)continue
      const d=Math.min(1,Math.max(0,((x-u)*a+(z-v)*b)/(a*a+b*b)))
      if(Math.hypot(x-u-a*d,z-v-b*d)<r)return true
    }
    return false
  }
  return eastPlan.regions[id].shores.some(([k])=>closeTo(k,3.22))||
    (id==='cintaplaza'&&[300885914,697805210,1377884486].some(k=>closeTo(k,.47)))
}
// The two harbors have their own static water datum. Keep their depth
// exceptions local to the dock, the stone arms and the working quay.
function harborVertex(id,{x,y,z}) {
  if(id==='clubdeyates')
    return x>=-929.56 && x<=-508.84 && z>=-309.16 && z<=4.56 &&
      y>=-1.891 && y<=6.82 && y>=ground(x,z)-2.46
  if(id!=='puertofiscal') return false
  if(x<-1850) {
    const h=y-ground(x,z)
    return x>=-1964.76 && x<=-1906.59 && z>=1160.48 && z<=1244.52 &&
      h>=-.60 && h<=14.13
  }
  return x>=-1817.12 && x<=-1407.77 && z>=1164.43 && z<=1402.10 &&
    y>=-1.936 && y<=9.63 && y>=ground(x,z)-2.72
}
// Outside the clipped land mesh the raw DEM still returns a land height.
// Allow only the protective apron on w834011716 to run down to the sea.
// Its lower edge must stop within 18 cm below the water plane at -1.4 m.
function coastalApron(m,{x,y,z}) {
  if(y< -1.581 || !park.areas.find(a=>a.id===m.id)?.shore) return false
  const p=park.features.w834011716.p
  for(let i=1;i<p.length;i++) {
    const [u,v]=p[i-1],dx=p[i][0]-u,dz=p[i][1]-v
    if(Math.abs(x-u)>Math.abs(dx)+3.2 || Math.abs(z-v)>Math.abs(dz)+3.2) continue
    const t=Math.min(1,Math.max(0,((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz)))
    if(Math.hypot(x-u-t*dx,z-v-t*dz)<=3.2) return true
  }
  return false
}
for(const m of sites) {
  const bytes=readFileSync(m.url)
  m.object=await loadSite(m,bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
  m.object.position.set(m.x,m.groundM,m.z)
  m.object.updateMatrixWorld(true)
}
const roads=new Set(),buildings=new Set()
for(const tile of meta.tiles) {
  const d=read('public/city/'+tile.file)
  for(const [id] of d.roads) roads.add(id)
  for(const [id] of d.buildings) buildings.add(id)
}
const ray=(x,y,z,dy=1)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,dy,0))
const all=[...ways,...curbs]
for(const w of all) {
  w.elevation=ground
  w.groundY=w.points.map(([x,,z])=>ground(x,z))
}

test('six directed traces stop at public junctions, terminal decks stay separate',()=>{
  const {routes,source}=read('east.json')
  assert.deepEqual(source,data.source)
  assert.equal(source.sha256,meta.sha256)
  assert.deepEqual(Object.values(routes).map(r=>r.lengthM),[4977.75,5022,4698.27,5280.5,10359.39,9893.51])
  const ids=new Set(ways.map(w=>w.id))
  assert.equal(ids.size,131)
  for(const r of Object.values(routes)) {
    assert.ok(r.ways.every(i=>ids.has(i)))
    assert.ok(!r.underground.length)
  }
  assert.ok(routes.donToDiciembre.ways.includes(557065761))
  assert.ok(routes.diciembreToDon.ways.includes(387252345))
  assert.ok(curbs.every(w=>!ids.has(w.id)))
  assert.ok(all.every(w=>roads.has(w.id)))
  const unique=new Set([...all,...read('public/crossings.json').ways,...read('public/centenario.json').ways].map(w=>w.id))
  assert.equal(unique.size,all.length+34+read('public/centenario.json').ways.length)
})

test('Three.js loads actual GLBs at metre pads with unique replacements',()=>{
  const suppressed=new Set(landmarks(T).flatMap(m=>m.replaces))
  for(const m of sites) {
    let draws=0
    assert.equal(m.url.pathname.endsWith('/'+m.export),true)
    assert.ok(Math.abs((m.lon+79.52)*109967-m.x)<.01)
    assert.ok(Math.abs((8.97-m.lat)*110601-m.z)<.01)
    for(const id of m.replaces) {
      assert.ok(buildings.has(id)&&!suppressed.has(id),id)
      suppressed.add(id)
    }
    const bounds=new T.Box3().setFromObject(m.object)
    assert.ok(Math.abs(bounds.min.y-m.groundM)<.002)
    assert.ok(Math.abs(bounds.max.y-m.groundM-m.heightM)<.015)
    m.object.traverse(obj=>{
      if(!obj.isMesh) return
      draws++
      const p=obj.geometry.attributes.position
      assert.ok(obj.geometry.index && obj.geometry.attributes.color)
      for(let j=0;j<p.count;j++) {
        const v=new T.Vector3().fromBufferAttribute(p,j).applyMatrix4(obj.matrixWorld)
        if(Object.hasOwn(parkLimits,m.id)) {
          assert.ok(m.terrainFollowing && eastParkVertex(m.id,v),m.id+' '+v.toArray())
          continue
        }
        if(m.id==='clubdeyates'||m.id==='puertofiscal') {
          assert.ok(m.terrainFollowing && harborVertex(m.id,v),m.id+' '+v.toArray())
          continue
        }
        if(m.id==='paseomar'){
          const dy=v.y-atlapaGround(v.x,v.z)
          assert.ok(m.terrainFollowing&&v.x>=4867&&v.x<=6025&&v.z>=-4522&&v.z<=-4198)
          assert.ok(dy>=-.87&&dy<=15.13,m.id+' '+v.toArray())
          continue
        }
        if(Object.hasOwn(canalLimits,m.id)){
          const [west,east,north,south,base,top]=canalLimits[m.id]
          const dy=v.y-displayGrade(v.x,v.z)
          const exit=m.id==='miracalle'&&v.z>south&&onArrivalExit(v,dy)
          assert.ok(m.terrainFollowing&&!m.pad&&v.x>=west&&v.x<=east&&v.z>=north&&(v.z<=south||exit),m.id+' '+v.toArray())
          assert.ok(dy>=base&&dy<=top,m.id+' '+v.toArray()+' height above terrain '+dy)
          continue
        }
        if(m.id==='atlapa'){
          const dy=v.y-atlapaGround(v.x,v.z)
          assert.ok(m.terrainFollowing&&v.x>=1990&&v.x<=2666&&v.z>=-2310&&v.z<=-1772)
          assert.ok(dy>=-.47&&dy<=17.26,m.id+' '+v.toArray())
          continue
        }
        if(m.terrainFollowing) {
          // This asset has a local origin below a sloped park. Footings may
          // enter soil. Individual contact and headroom checks use the GLB.
          if(m.id==='acera') {
            // The new sidewalk has two edge returns on the inland side and
            // a single footway to the park. It gets no coastal exception.
            assert.ok(v.x>=-1162 && v.x<=-1058 && v.z>=-260 && v.z<=-61)
            assert.ok(v.y>=ground(v.x,v.z)-.63 && v.y<=ground(v.x,v.z)+6.85)
          } else if(m.id==='paseotreinta') {
            assert.ok(v.x>=-1615 && v.x<=-1549 && v.z>=389.3 && v.z<=480.9)
            assert.ok(v.y>=ground(v.x,v.z)-.16 && v.y<=ground(v.x,v.z)+3.63)
          } else if(m.id==='paseo32') {
            assert.ok(v.x>=-1577.92 && v.x<=-1541.81 && v.z>=323.84 && v.z<=346.35)
            assert.ok(v.y>=ground(v.x,v.z)-.16 && v.y<=ground(v.x,v.z)+3.49)
          } else if(m.id==='porras') {
            assert.ok(v.x>=-1864.61 && v.x<=-1739.20 && v.z>=-41.08 && v.z<=65.40)
            assert.ok(v.y>=ground(v.x,v.z)-.55 && v.y<=ground(v.x,v.z)+16.8)
          } else if(m.id==='parqueobalboa') {
            assert.ok(v.x>=-1667.87 && v.x<=-1603.99 && v.z>=627.53 && v.z<=722.29)
            assert.ok(v.y>=ground(v.x,v.z)-.14 && v.y<=ground(v.x,v.z)+3.82)
          } else if(m.id==='crucebalboa') {
            assert.ok(v.x>=-1772.77 && v.x<=-1736.38 && v.z>=824.09 && v.z<=870.12)
            assert.ok(v.y>=ground(v.x,v.z)-.05 && v.y<=ground(v.x,v.z)+3.41)
          } else if(m.id==='zonapaga') {
            assert.ok(v.x>=-2162.13 && v.x<=-2131.41 && v.z>=944.26 && v.z<=981.49)
            assert.ok(v.y>=ground(v.x,v.z)-.16 && v.y<=ground(v.x,v.z)+3.08)
          } else if(m.id==='balboaoeste') {
            assert.ok(v.x>=-1865 && v.x<=-1693 && v.z>=684 && v.z<=985)
            assert.ok(v.y>=ground(v.x,v.z)-.6 && v.y<=ground(v.x,v.z)+6.15)
          } else if(m.id==='balboasur') {
            assert.ok(v.x>=-1546 && v.x<=-1398 && v.z>=248 && v.z<=433)
            assert.ok(v.y>=ground(v.x,v.z)-.48 && v.y<=ground(v.x,v.z)+9.0)
          } else if(m.id==='ecuadoroeste') {
            assert.ok(v.x>=-1579.3 && v.x<=-1541.5 && v.z>=139.1 && v.z<=162.6)
            assert.ok(v.y>=ground(v.x,v.z)-.55 && v.y<=ground(v.x,v.z)+17)
          } else if(m.id==='concordia') {
            // Retain the sloping avenue and both sidewalks. Check the full
            // plan and grade without a flat landmark pad or a coastal apron.
            const y=v.y-ground(v.x,v.z)
            assert.ok(v.x>=-677.5 && v.x<=-574.5 && v.z>=-1666.3 && v.z<=-1531.3)
            assert.ok(y>=-.19 && y<=9.63,m.id+' '+v.toArray())
          } else if(['omar','omardeportes','omarjuegos','omarbosque'].includes(m.id)){
            // Park paths and canopy follow the hills around ten small level sports pads.
            const [west,east,north,south,base,top]={
              omar:[882,1983,-3918,-2973,-.31,6.16],
              omardeportes:[840,1507,-3519,-3009,-.18,4.39],
              omarjuegos:[1023,1518,-3768,-2957,-.41,4.41],
              omarbosque:[829,1977,-3937,-2949,-.4,18.44]
            }[m.id]
            const y=v.y-ground(v.x,v.z)
            assert.ok(v.x>=west&&v.x<=east&&v.z>=north&&v.z<=south,m.id+' '+v.toArray())
            assert.ok(y>=base&&y<=top,m.id+' '+v.toArray())
          } else if(m.id==='ecuador') {
            assert.ok(v.x>=-1528 && v.x<=-1390 && v.z>=166 && v.z<=254)
            assert.ok(v.y>=ground(v.x,v.z)-.42 && v.y<=ground(v.x,v.z)+14.7)
          } else assert.ok(m.id==='urraca'||strip.has(m.id))
          assert.ok(v.y>=ground(v.x,v.z)-.65 || coastalApron(m,v),m.name+' buried '+v.toArray())
        } else if(m.foundationDepthM!=null) {
          // Bound the soil contact at every vertex. The area tests
          // check extrema along the perimeter and across terrain facets.
          assert.equal(m.foundationDepthM,({officecenter:.78,sands:.38,bayview:1.35,plazapacifico:.60,h2o:1.30,daniela:.88,balboa32:.02,casas32:.08,espana:1.57,gobernacion:.83,artes:.64,glorieta:.24,marina:.05,nuovo:1.70,aquazul:.96,vista:.55,southbeach:.45,balboabay:.19,alexa:.14,bonanza:2.38,habana:2.54,tarraco:2.32,americana:1.43,hatillo:3.81,gorgas:1.52,latino:1.27,cristorey:1.28,escuela:.72,referencia:.75,esquina:.81,mundial:.57,supreme:.49,anayansi:.40,bellavista:1.51,carmana:2.81,connie:1.50,clinicabv:2.37,integral:1.23,nacional:3.26,maternidad:.75,nino:.53,escuelapanama:.09,innfiniti:1.38,dunas:.78,cancun:.36,mexico:.53,basilica:3.66,central34:.34,granja:3.79,saloon:.61,bac:1.79,rocamar:0.86,colores:2.04,green43:1.68,belle43:2.52,vista42:0.25,meridien:0.59,vistamarina:0.72,bicsa68:3.68,princesa:0.4,villamar:1.03,contraloria:0.72,davivienda:0.57,delfinesmar:1.83,gusromares:0.77,waters:0.24,delfinesnorte:2.41,parqueurraca:1.59,infante:2.81,outlets:11.42,bayfront:2.55,grandbay:3.6,bahiabalboa:2.63,decapolis:0.64,goldentower:0.32,plazapaitilla:2.62,paitillanorte:1.18,ffbella:1.96,murallafrancia:.68,paseohuertas:.44,embajadafrancia:.12,casasfrancia:.04})[m.id])
          const depth=ground(v.x,v.z)-m.groundM
          assert.ok(depth>=-.001 && depth<=m.foundationDepthM,m.name+' foundation '+v.toArray())
        } else if(!m.bridge) assert.ok(Math.abs(ground(v.x,v.z)-m.groundM)<.01,m.name+' pad '+v.toArray())
      }
    })
    assert.ok(draws>0 && draws<=4)
  }
})

test('station train envelopes and level platforms fit both mapped tracks',()=>{
  for(const m of sites.filter(s=>s.station)) {
    const seen=new Set()
    m.object.traverse(obj=>{if(obj.isMesh)obj.material.side=T.DoubleSide})
    for(const [line,id,,,samples] of tracks) {
      if(line!==(m.line??'metro2')) continue
      for(let i=1;i<samples.length;i++) {
        const a=samples[i-1],b=samples[i],dx=b.x-a.x,dz=b.z-a.z,len=Math.hypot(dx,dz)
        if(Math.hypot(a.x-m.x,a.z-m.z)>72) continue
        for(let j=0;j<8;j++) for(const offset of [-1.65,0,1.65]) {
          const x=a.x+dx*j/8-offset*dz/len,z=a.z+dz*j/8+offset*dx/len,y=a.y+(b.y-a.y)*j/8
          if(Math.hypot(x-m.x,z-m.z)>59) continue
          seen.add(id)
          assert.ok(Math.abs(y-m.groundM-12)<.015,m.name+' level '+y)
          const hit=ray(x,y,z).intersectObject(m.object)[0]
          assert.ok(!hit||hit.distance>=5.3,m.name+' '+id+' '+[x,z,offset,hit?.distance])
        }
      }
    }
    // The two Los Andes platform ways terminate within the probe
    // window. Include the adjoining approach and switch in the rays.
    if(m.id==='andes') {
      assert.ok(seen.has('w1434636880')&&seen.has('w1434636883'))
    } else if(m.id==='azucar') {
      assert.ok(seen.has('w1434636876')&&seen.has('w1434636878'))
    } else assert.equal(seen.size,2)
  }
})

test('eastern road grades and adaptive terrain clear all detailed lanes',()=>{
  const ends=new Map()
  for(const w of all) {
    const {id,nodes,points,width}=w
    for(const k of [0,-1]) {
      if(ends.has(nodes.at(k))) assert.deepEqual(points.at(k),ends.get(nodes.at(k)))
      ends.set(nodes.at(k),points.at(k))
    }
    for(let i=1;i<points.length;i++) {
      const [x,y,z]=points[i-1],[a,h,b]=points[i],dx=a-x,dz=b-z,len=Math.hypot(dx,dz)
      assert.ok(Math.abs(h-y)<.065*len+.002,'grade '+id)
      for(let j=0;j<=6;j++) for(const lateral of [-.5,0,.5]) {
        const t=j/6,side=width*lateral/len
        assert.ok(ground(x+dx*t-dz*side,z+dz*t+dx*side)<y+(h-y)*t,'terrain '+id+' '+i)
      }
    }
  }
})

test('all six upper decks clear their lower crossings and T1 curb meets both ramps',()=>{
  const spanIds=[387201931,387201932,29408991,29408994,485792834,493362384]
  const decks=buildRoad(T,ways.filter(w=>spanIds.includes(w.id)))
  for(const id of [387201934,29408929,560058458,1257967807,1257967809]) {
    const p=ways.find(w=>w.id===id).points
    let hits=0
    for(let i=1;i<p.length;i++) {
      const [x,y,z]=p[i-1],[u,h,v]=p[i]
      for(let j=0;j<12;j++) {
        const f=j/12
        const hit=ray(x+f*(u-x),y+f*(h-y)+.05,z+f*(v-z)).intersectObject(decks)[0]
        if(hit) {
          hits++
          assert.ok(hit.distance>4.5,id+' '+hit.distance)
        }
      }
    }
    assert.ok(hits>14,id)
  }
  const t1=sites.find(m=>m.id==='t1')
  for(const [id,k] of [[391300887,-1],[885494030,0]]) {
    const [x,y,z]=curbs.find(w=>w.id===id).points.at(k)
    // Probe 2 cm into the terminal surface to avoid a Float32 border miss.
    const step=k===0 ? -.02:.02
    const p=ray(x+step*.484,y+.2,z-step*.875,-1).intersectObject(t1.object)[0]
    assert.ok(p && Math.abs(p.point.y-y)<.02,'T1 curb '+id+' '+p?.point.y)
  }
})

import {controller,silhouette,levelFor} from '../src/native.js'
import {tour} from '../src/tour.js'

test('one owner per site, obsolete requests cannot replace a new view and failures degrade in order',async()=>{
  const at=x=>new T.Vector3(x,0,0)
  for(const phone of [true,false]) for(const m of sites) {
    assert.deepEqual([100,phone?1400:1900,4500].map(d=>levelFor(m,m.id!=='t1'?d:d===100?d:d===4500?d:2500,phone)),['near','mid','far'])
  }
  const waiting=[],shown=[]
  const rows=sites.map(s=>({...s,object:{position:at(0)}}))
  const tick=controller(rows,(m,obj)=>shown.push([m.id,obj.name]),()=>{},
    (m,level)=>new Promise((resolve,reject)=>waiting.push({level,resolve,reject})))
  tick(at(50),false)
  tick(at(50),false)
  assert.equal(waiting.length,1)
  waiting.shift().resolve({name:'near'})
  await new Promise(resolve=>setImmediate(resolve))
  tick(at(9000),false)
  assert.equal(shown.length,0)
  tick(at(40),false)
  assert.deepEqual(shown,[['diciembre','near']])
  for(const level of ['near','mid']) {
    assert.equal(waiting[0].level,level)
    waiting.shift().reject()
    await new Promise(resolve=>setImmediate(resolve))
    assert.equal(tick(at(40),false).degraded,true)
  }
  assert.ok(shown.every(([id])=>id!=='donbosco'))
  tick(at(9000),false)
  assert.equal(shown.length,2)
})

test('each lighter Blender bake preserves the roof silhouette and stays inside native bounds',()=>{
  const far=read('models/far.json')
  for(const m of sites) {
    const full=new T.Box3().setFromObject(m.object)
    const height=m.groundM+m.heightM
    // A city-scale ray grid spans more than a kilometre between sites.
    // Use one window per detached feature so none can disappear.
    const windows=[]
    if(m.id==='cocoliborde') {
      const plan=read('models/skyline/cocoliborde.plan.json')
      for(const ref of plan.regions.cocoliborde.refs) {
        const box=new T.Box3()
        for(const [x,z] of plan.features[ref].points)box.expandByPoint(new T.Vector3(x,0,z))
        box.max.y=height
        windows.push([ref,box])
      }
      assert.equal(windows.length,5)
    } else if(m.id==='pedroparadas') {
      // Include both approaches to every bus stop and the crossing.
      const plan=read('models/skyline/pedromiguel.plan.json')
      for(const ref of plan.regions.pedroparadas.refs) {
        const [[x,z]]=plan.features[ref].points
        windows.push([ref,new T.Box3(new T.Vector3(x-7,0,z-7),new T.Vector3(x+7,height,z+7))])
      }
      assert.equal(windows.length,9)
    } else if(m.id==='naoscalzada'||m.id==='naossendero') {
      // A single mask can miss all five shelter roofs along the causeway.
      // Check each of those roofs and both independent path heads.
      const plan=read('models/skyline/naos.plan.json')
      const road=m.id==='naoscalzada'
      for(const ref of plan.regions[m.id].refs) {
        const {tags,points}=plan.features[ref]
        if(!(road?['bus_stop']:['steps','track']).includes(tags.highway))continue
        const [x,z]=points[0],r=road?7:5
        windows.push([ref,new T.Box3(new T.Vector3(x-r,0,z-r),new T.Vector3(x+r,height,z+r))])
      }
      assert.equal(windows.length,road?5:2)
    } else windows.push([m.id,full])
    const samples=windows.map(([id,box])=>({id,box,roof:roofMask(m.object,box,height+2)}))
    let previous=0
    for(const data of [far[m.id],read('public/'+m.id+'-mid.json')]) {
      const model=silhouette(data)
      model.position.copy(m.object.position)
      model.updateMatrixWorld()
      const box=new T.Box3().setFromObject(model)
      assert.ok(full.clone().expandByScalar(.02).containsBox(box))
      assert.ok(Math.abs(box.max.y-height)<1.1)
      for(const {id,box:window,roof} of samples) {
        assert.ok(roof.size>0,id+' empty reference silhouette')
        const footprint=roofMask(model,window,height+2)
        const coverage=[...roof].filter(k=>footprint.has(k)).length/roof.size
        assert.ok(coverage>.65,id+' '+coverage)
      }
      const triangles=model.geometry.attributes.position.count/3
      assert.ok(triangles>previous)
      previous=triangles
    }
    let fullCount=0
    m.object.traverse(o=>{if(o.isMesh) fullCount+=o.geometry.index.count/3})
    assert.ok(previous<fullCount)
  }
})

test('tour selects five unique OSM sites and hits road decks below both crowns',()=>{
  const legacy=landmarks(T)
  assert.equal(new Set(tour.map(r=>r[0])).size,5)
  for(const [ref,name,x,z,,,,target] of tour) {
    const owners=[...legacy,...sites].filter(m=>m.replaces.includes(ref)||m.replacesRoads?.includes(Number(ref.slice(1))))
    assert.equal(owners.length,1,ref)
    const m=owners[0]
    assert.ok(m.name.startsWith(name))
    if(!m.deckEnds) continue
    m.object.position.set((m.lon+79.52)*109967,0,(8.97-m.lat)*110601)
    m.object.updateMatrixWorld(true)
    const y=ray(x,target+2,z,-1).intersectObject(m.object)[0]?.point.y
    assert.ok(Math.abs(target-y)<1.5 && m.heightM-y>45,ref+' deck '+y)
  }
})

test('both departure decks match the approach edges and ground transitions',()=>{
  const t1=sites.find(m=>m.id==='t1')
  const t2=landmarks(T).find(m=>m.replaces.includes('w553554329'))
  t2.object.position.set((t2.lon+79.52)*109967,t1.groundM,(8.97-t2.lat)*110601)
  t2.object.updateMatrixWorld(true)
  const ramps=buildRoad(T,curbs)
  for(const {id,points} of curbs) {
    const arrival=points[0][1]<points.at(-1)[1]
    const first=id===391300887 || id===885494030
    const deck=first?t1:t2
    const [x,y,z]=points.at(arrival?-1:0)
    const [u,h,v]=points.at(arrival?0:-1)
    assert.ok(Math.abs(h-ground(u,v)-.38)<.01,id+' ground end')
    const angle=(first?61.08:60.4)*Math.PI/180
    for(const side of [-3.8,-1.75,1.75,3.8]) {
      const a=x+side*Math.sin(angle),b=z+side*Math.cos(angle)
      for(const t of [-.12,0,.12]) {
        const r=ray(a+t*Math.cos(angle),y+.35,b-t*Math.sin(angle),-1)
        const top=r.intersectObjects([ramps,deck.object])[0]?.point.y
        assert.ok(Math.abs(top-y)<.07,id+' lane '+side+' step '+(top-y))
      }
    }
  }
})

test('24 de Diciembre stair feet reach grade and the crossing clears both through roads',()=>{
  const site=sites.find(s=>s.id==='diciembre')
  for(const [x,z] of [[16476.8,-14725.3],[16414.1,-14775.4]]) {
    const h=ground(x,z)
    const hit=ray(x,h+1,z,-1).intersectObject(site.object)[0]
    assert.ok(hit && Math.abs(hit.point.y-h)<.5,'stair toe '+x+' '+hit?.point.y)
  }
  for(const id of [387252345,557065761]) {
    let hitCount=0
    const pts=ways.find(w=>w.id===id).points
    for(let i=1;i<pts.length;i++) {
      const [x,y,z]=pts[i-1],[u,h,v]=pts[i],len=Math.hypot(u-x,v-z)
      if(Math.hypot(x-site.x,z-site.z)>105) continue
      for(let d=0;d<len;d+=2) for(const lateral of [-3.6,0,3.6]) {
        const r=ray(x+(u-x)*d/len-(v-z)*lateral/len,y+(h-y)*d/len,z+(v-z)*d/len+(u-x)*lateral/len)
        const hit=r.intersectObject(site.object)[0]
        if(!hit) continue
        hitCount++
        assert.ok(hit.distance>=4.5,id+' '+hit.distance)
      }
    }
    assert.ok(hitCount>45)
  }
})

import {carriagewayWidth} from '../src/west.js'
import {tileMeshes} from '../src/geometry.js'

test('Los Andes, Pan de Azúcar and Villa Lucre station structures clear through lanes and bus roads',()=>{
  const step=process.env.PTY_DENSE_CHECK? .6:3
  const selected=new Map()
  for(const {file} of meta.tiles) for(const road of read('public/city/'+file).roads) {
    if(road[1]>=4 && road[3].some(([x,z])=>sites.filter(s=>s.station && s.line).some(m=>Math.hypot(m.x-x,m.z-z)<380)))
      selected.set(road[0],road)
  }
  for(const m of sites.filter(s=>s.station && s.line)) {
    const covered=new Set()
    let checks=0,minimum=Infinity
    m.object.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
    for(const [id,raw,,points] of selected.values()) {
      const width=carriagewayWidth(id,raw)
      for(let i=1;i<points.length;i++){
        const [x,z]=points[i-1],[u,v]=points[i]
        const length=Math.hypot(u-x,v-z)
        for(let d=0;d<length;d+=step) {
          const a=x+(u-x)*d/length,b=z+(v-z)*d/length
          if(Math.hypot(a-m.x,b-m.z)>150)continue
          for(const offset of [0,2,-2,3.5,-3.5,width/2-.05,-width/2+.05]) {
            if(Math.abs(offset)>=width/2)continue
            const px=a-(v-z)*offset/length,pz=b+(u-x)*offset/length
            const hit=ray(px,ground(px,pz)+.32+raw*.015,pz).intersectObject(m.object)[0]
            if(!hit)continue
            covered.add(id)
            minimum=Math.min(minimum,hit.distance)
            checks++
            assert.ok(hit.distance>=4.5,[id,px,pz,offset,hit.distance].join(' '))
          }
        }
      }
    }
    if(process.env.PTY_DENSE_CHECK) console.log(m.name,checks,'overhead samples, minimum',minimum)
    for(const id of m.id==='azucar'?[1327078385,1327078386]:m.id==='andes'?[1317721362,1317721365,1317721360,1427235710]:[1242057342,81947016])
      assert.ok(covered.has(id),id)
  }
})

test('Villa Lucre ground paths meet their stair thresholds and elevated ways have one owner',()=>{
  const m=sites.find(s=>s.id==='lucre')
  const d=read('public/city/2_-4.json')
  const paths=d.roads.filter(([id])=>[1324872926,1324872929].includes(id))
  assert.equal(paths.length,2)
  assert.deepEqual(m.suppressedRoads.filter(id=>d.roads.some(r=>r[0]===id)),[1324872927])
  const [mesh]=tileMeshes({roads:paths,buildings:[]},new Set(),ground)
  for(const [id,,,[a,b]] of paths) {
    const dx=a[0]-b[0],dz=a[1]-b[1],length=Math.hypot(dx,dz)
    const nw=id===1324872926
    const sample=t=>{
      const side=nw ? .55:0 // clear the split rail at the mapped centre
      return ray(b[0]+(t*dx+side*dz)/length,m.groundM+1,b[1]+(t*dz-side*dx)/length,-1)
    }
    const path=sample(nw ? .85:.06).intersectObject(mesh)[0]
    const landing=sample(nw ? .7:-.06).intersectObject(m.object)[0]
    assert.ok(path&&landing&&Math.abs(path.distance-landing.distance)<.025,id+' '+path?.distance+' '+landing?.distance)
  }
})

test('Villa Lucre has no columns inside the two Domingo Díaz carriageways',()=>{
  const m=sites.find(s=>s.id==='lucre')
  m.object.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
  // The longer eastbound road belongs to the next tile to the north.
  for(const [tile,id] of [['2_-5',81947016],['2_-4',1242057342]]) {
    const [,,,points]=read('public/city/'+tile+'.json').roads.find(([n])=>n===id)
    let tested=0
    for(let i=1;i<points.length;i++) {
      const [x,z]=points[i-1],[a,b]=points[i],length=Math.hypot(a-x,b-z)
      const dx=(a-x)/length,dz=(b-z)/length
      const center=dx*(m.x-x)+dz*(m.z-z)
      const start=Math.max(0,center-100),end=Math.min(length,center+100)
      if(start>=end) continue
      tested+=end-start
      for(let j=-21;j<=21;j++) for(const height of [.3,2.3,4.5]) {
        const origin=new T.Vector3(x+start*dx-j*.25*dz,m.groundM+.485+height,z+start*dz+j*.25*dx)
        const r=new T.Raycaster(origin,new T.Vector3(dx,0,dz),0,end-start)
        assert.ok(!r.intersectObject(m.object).length,[id,j,height].join(' '))
      }
    }
    assert.ok(tested>180)
  }
})
