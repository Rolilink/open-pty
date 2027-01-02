import {tileRange,nearTiles,obsolete,distanceSq,compactShading,retainFailures} from './tile_stream.js'
import {channel} from './north.js'
import {districtTile} from './centro.js'
import {stairsByTile} from './hills.js'
import {cover} from './west.js'
import {stadiumPads,crossingMeshes,tideMask} from './crossings.js'
import {buildRoad} from './roadway.js'
import {buildWoodland} from './canopy.js'
import {districtCover} from './district_cover.js'
import {cutTerrain,tunnelRoofs,locate,driveHeight} from './centenario.js'
import {roadDecks} from './decks.js'
import {canalDeckOwner,canalStructure} from '../scripts/block_roads.mjs'
import inspections from '../inspections.json'
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {makeTerrain,terrainMesh} from './relief.js'
import {districtTerrain,districtBytes} from './district_relief.js'
import {interchange} from './miguelito.js'
import {streetTile} from './north_streets.js'
import {tileMeshes,ocean,coveredOutlines} from './geometry.js'
import {nativeSites,controller} from './native.js'
import {creditCamera} from './credit_camera.js'
import {tiles as skylineTiles,terrainBytes} from '#scene-list'
import {skyline,screenDemand} from './skyline.js'
import {binary} from './binary.js'
import {tour} from './tour.js'
import {areaViews} from './area_views.js'
import {stationPads,nativePads,prepareMetro} from './metro.js'

const $ = selector => document.querySelector(selector)
const canvas = $('#city')
const renderer = new T.WebGLRenderer({canvas,antialias:true})
renderer.shadowMap.enabled = true
renderer.shadowMap.type = T.PCFShadowMap
const scene = new T.Scene()
scene.background = new T.Color(0xd6ebee)
scene.fog = new T.FogExp2(0xd6ebee,.000245)
// At ordinary fog densities, 15.5 km transmits under 0.01% of the
// shaded colour. Extend the clipping plane for the clearer lake view.
const camera = new T.PerspectiveCamera(43,1,2,15500)
const controls = new OrbitControls(camera,canvas)
controls.maxPolarAngle = Math.PI*.465
controls.minDistance = 80
controls.maxDistance = 5800
controls.screenSpacePanning = false
controls.zoomToCursor = true
controls.mouseButtons = {LEFT:T.MOUSE.PAN,MIDDLE:T.MOUSE.DOLLY,RIGHT:T.MOUSE.ROTATE}
controls.touches = {ONE:T.TOUCH.PAN,TWO:T.TOUCH.DOLLY_ROTATE}
controls.listenToKeyEvents(window)
const sun = new T.DirectionalLight(0xfff0d7,2.45)
sun.castShadow = true
sun.shadow.mapSize.set(2048,2048)
sun.shadow.normalBias = 1
sun.shadow.bias = -.00018
scene.add(sun,sun.target,new T.HemisphereLight(0xf1faff,0xb5c7d2,1.75))
async function load(file) {
  const res = await fetch('./city/'+file)
  if (!res.ok) throw Error(file)
  return res.json()
}
async function resource(file){
  if(file==='relief/heights.bin')return binary('./'+file,terrainBytes)
  if(file==='relief/districts.bin')return binary('./'+file,districtBytes)
  const res=await fetch('./'+file)
  if(!res.ok)throw Error('Missing geography '+file)
  return res.json()
}
const [manifest,corridors,grid,samples,districtSamples,route,crossings,west,east,north,pacora,avenidas,bridges]=
  await Promise.all(['city/manifest.json','corridors.json','relief/grid.json','relief/heights.bin','relief/districts.bin',
    'centenario.json','crossings.json','west.json','east.json','north.json','pacora.json',
    'avenidas.json','decks.json'].map(resource))
const models=nativeSites()
const inView=screenDemand(models)
const wake=()=>requestAnimationFrame(()=>{lastUpdate=-Infinity;dirty=true})
const updateSkyline=skyline(skylineTiles,models,wake)
const project=(lon,lat)=>[(lon-manifest.origin[0])*manifest.scale[0],(manifest.origin[1]-lat)*manifest.scale[1]]
const bridgeRoads=new Set(models.flatMap(m=>m.suppressedRoads))
const {ways:decks,ties}=roadDecks(bridges)
const raw=makeTerrain(grid,samples)
const platforms=[...nativePads(),...stationPads(raw),...stadiumPads(raw)]
const roadwayY=driveHeight(route)
const flatIds=new Set(crossings.outlet.flats.map(f=>'w'+f.id))
const streams={'-1_-7':channel(north.stream)}
for(const [tile,river] of Object.entries(pacora.streams)) streams[tile]=channel(river)
const hillside=new Set(pacora.slopes.ways)
const paths=new Map(pacora.walks.map(w=>[w.id,w]))
for(const w of west.ways)w.width=avenidas.widths[w.id]??w.width
const elevation=cutTerrain(districtTerrain(grid,samples,[...platforms,...ties,...north.waterLevels,...pacora.waterLevels,...pacora.slopes.anchors],districtSamples),[...route.ways,...crossings.ways,...east.ways,...west.ways,...north.ways,...pacora.ways,...avenidas.ways,...Object.values(streams)])
for(const w of crossings.ways) bridgeRoads.add(w.id)
scene.add(ocean(tideMask(crossings)),...crossingMeshes(crossings,elevation))
for(const w of [...decks,...route.ways,...west.ways,...east.ways,...east.curbs,...north.ways,...pacora.ways,...avenidas.ways]) {
  bridgeRoads.add(w.id)
  if(avenidas.openings[w.id]) w.openEdges=avenidas.openings[w.id]
  w.groundY=w.points.map(([x,,z])=>elevation(x,z))
  w.elevation=elevation
}
scene.add(buildRoad(T,decks),buildRoad(T,north.ways),buildRoad(T,pacora.ways),buildRoad(T,avenidas.ways))
scene.add(buildRoad(T,west.ways),cover(T,west.ways,elevation))
scene.add(buildRoad(T,[...east.ways,...east.curbs]),buildRoad(T,route.ways,route.obstacles),tunnelRoofs(T,route.ways))
const offTrack=prepareMetro(corridors,elevation)
const replaced = new Set([...coveredOutlines,...models.flatMap(m=>m.replaces || []),...models.flatMap(m=>m.coveredParts || [])])
// These two mapped storey layers share their roof elevation. Keep the
// larger envelope in the scene and both source rows in the database.
if (manifest.timestamp==='2026-12-26T21:21:21Z') replaced.add('w388733604')
function place(m) {
  const [x,z]=project(m.lon,m.lat)
  m.object.position.set(x,m.groundM ?? elevation(x,z),z)
  m.object.traverse(child=>{
    if(child.isMesh) {
      child.receiveShadow = true
      child.castShadow = true
      child.userData.landmark = m
    }
  })
  scene.add(m.object)
}

for(const m of models) if(m.object) place(m)

const updateSites=controller(models,(m,incoming)=>{
  scene.remove(m.object)
  m.object=incoming
  place(m)
},wake)

const views = [
  ['Bayfront',-575,-818,1840,22,22],
  ['Casco Viejo',-1645,1930,330,66,33],
  ['Av. Balboa',-473,-855,1050,52,22],
  ['Downtown',91,-1540,790,34,27],
  ['Punta Pacífica',1145,-528,1010,104,23],
  ['Costa del Este',5975,-4810,1110,15,25],
  ['San Felipe',-1815,1978,315,-93,40],
  ['Teatro',-1440,1935,186,143,34],
  ['Las Américas',-4957,2860,1040,32,14],
  ['Centenario',-12670,-6820,1260,67,15],
  ['Biomuseo',-2725,4204,229,-68,21],
  ['Panamá Pacífico',-8255,5570,181,95,23],
  ['Arraiján',-14665,2033,214,19,32],
  ['Miraflores',-7866,-2933,296,100,26],
  ['Panamá Viejo',3825,-4070,210,-74,27],
  ['Tocumen',14240,-10230,1170,65,39],
]
const inspectionViews = []
for (const [code,item] of Object.entries(inspections)) {
  const [lat,lon]=item.at
  const [x,z]=project(lon,lat)
  inspectionViews.push([code,item.name,x,z,item.radius*1.8,18,45])
  item.streets.forEach(({at:[lat,lon],bearing},j)=>{
    const [eyeX,eyeZ]=project(lon,lat)
    const heading=bearing*Math.PI/180
    inspectionViews.push([code+'-'+(j+1),item.name+' · '+(j+1),
      eyeX+Math.sin(heading)*80,eyeZ-Math.cos(heading)*80,80,-bearing,7])
  })
}
const crossingViews = [
  ['E1-stadium','Rommel Fernández',5557,-7285,405,148,39],
  ['E1-gate','Rommel · Entrance',5470,-7288,94,-92,3],
  ['E1-bowl','Rommel · Stands',5556,-7303,80,18,5],
  ['E1-pitch','Rommel · Pitch',5557,-7285,132,-5,26],
  ['Carew-park','Rod Carew',-2794,-7914,410,-27,42],
  ['Carew-stands','Rod Carew · Stands',-2794,-7914,320,154.5,36],
  ['Carew-diamond','Rod Carew · Diamond',-2794,-7914,153,-22,24],
  ['C4-estuary','Río Abajo · Estuary',4140,-4210,1120,10,51],
  ['C4-river','Río Abajo · Banks',3960,-4730,452,49,38],
  ['C4-bay','Corredor Sur · Viaduct',3630,-3420,807,-7,15],
  ['C4-road','Corredor Sur · Eastbound',3700,-3475,100,-54.84,4],
  ['E1-shore','Costa del Este · Approach',4480,-4206,393,-31,12],
  ['E1-access','Costa del Este · Overpass',4955,-5052,422,36,36],
  ['C3-norte','Corredor Norte · Loops',-1402,-7640,665,-31,47],
  ['C3-deck','Corredor Norte · Crossing',-1402,-7640,151,-27,13]
]
const skylineViews=[
  ['C1-bayfront','Bayfront Tower',-145,-679,159,57,16,51],
  ['street-centro-bayfront','Bayfront Tower · Calle',-149,-670,111,45,-21],
  ['street-centro-bayfront-detail','Bayfront Tower · Fachada',-148,-645,25,29,-7],
  ['C1-grandbay','Grandbay Tower',20,-658,213,51,16,64],
  ['street-centro-grandbay','Grandbay Tower · Calle',22,-652,117,61,-24.9],
  ['street-centro-grandbay-detail','Grandbay Tower · Fachada',20,-633,32,-28,-7],
  ['C1-balboaportal','Avenida Balboa · Galería oeste',-190,-681,117,28,39,9],
  ['street-centro-balboaportal','Avenida Balboa · Galería oeste · Calle',-188,-662,34,29,-7.7],
  ['street-centro-balboaportal-detail','Avenida Balboa · Galería oeste · Fachada',-182,-662,15,-32,-6],
  ['C1-innova','Innova Soft Latama',-119,-680,116,16,39,9],
  ['street-centro-innova','Innova Soft Latama · Calle',-120,-644,25,-24,-6],
  ['street-centro-innova-detail','Innova Soft Latama · Fachada',-115,-642,12.6,-28,-4],
  ['C1-baymall','PH Bay Mall',68,-651,123,24,39,10],
  ['street-centro-baymall','PH Bay Mall · Calle',64,-633,38,31,-8],
  ['street-centro-baymall-detail','PH Bay Mall · Fachada',57,-630,15,33,-6],
  ['C1-skybiz','Sky Business Center',158,-640,166,26,39,10],
  ['street-centro-skybiz','Sky Business Center · Calle',150,-610,26,19,-7],
  ['street-centro-skybiz-detail','Sky Business Center · Fachada',150,-610,14.4,-33,-5],
  ['C1-balboavelo','Marbella · Terraza comercial',-77,-675,113,22,43,11],
  ['street-centro-balboavelo','Marbella · Terraza comercial · Calle',-68,-651,35,-21,-7],
  ['street-centro-balboavelo-detail','Marbella · Terraza comercial · Fachada',-62,-649,15,20,-13],
  ['C1-abeja','Edificio La Abeja',-1332,133,76,88,24,9],
  ['street-centro-abeja','Edificio La Abeja · Calle',-1322,134,44,101,-8.6],
  ['street-centro-abeja-detail','Edificio La Abeja · Fachada',-1329.7,155.6,21.2,14,-10.5],
  ['H1-cascocatedral','La Catedral y la plaza',-1683,1922,88.549,122.784,37.577,23],
  ['street-centro-cascocatedral','Catedral · Desde la plaza',-1660.11,1924.15,44.12,82.648,-17.64,14.63],
  ['street-centro-cascocatedral-detail','Catedral · Tres portadas',-1660.11,1924.15,24.963,83.146,-16.932,14.63],
  ['street-centro-cascosuroeste','Catedral · Torre sur',-1660.35,1927.14,27.539,41.917,-18.175,14.41],
  ['street-centro-casconorte','Catedral · Torre norte',-1659.87,1921.16,26.646,130.379,-17.202,15.12],
  ['street-centro-cascoumbral','Catedral · Puertas',-1660.11,1924.15,10.779,103.814,-21.783,14.9],
  ['street-centro-cascoreloj','Catedral · Campanarios',-1660,1923,36.311,95.194,-24.14,14.9],
  ['street-centro-cascoarcosur','Catedral · Arco lateral · Sur',-1668.948,1940.329,8.8766,26.3395,-9.8],
  ['street-centro-cascoarconorte','Catedral · Arco lateral · Norte',-1666.294,1906.453,8.8761,144.4128,-9.8],
  ['H1-cascotecho','Catedral · Desde el tejado',-1686,1922,95.005,111.161,69.519,23],
  ['H1-felipebarrio','San Felipe · Conjunto provisional',-1640,1950,962,22,55],
  ['H1-felipecalles','San Felipe · Cubiertas',-1640,1950,277,-48,41],
  ['H4-santabarrio','Santa Ana · Conjunto provisional',-2296,1470,1030,22,55],
  ['H4-santacalles','Santa Ana · Cubiertas',-2296,1470,297,-48,41],
  ['Z3-saberbarrio','Ciudad del Saber · Conjunto provisional',-6860,-3360,1350,22,55],
  ['Z3-sabercalles','Ciudad del Saber · Cubiertas',-6860,-3360,389,-48,41],
  ['E1-mariabarrio','Santa María · Conjunto provisional',6968,-6430,2110,22,55],
  ['E1-mariacalles','Santa María · Cubiertas',6968,-6430,608,-48,41],
  ['street-centro-felipeplazavis0','San Felipe · Plaza 1',-1668.815,1858.7095,18.177,84.8,-8],
  ['street-centro-felipeplazavis1','San Felipe · Plaza 2',-1623.2054,1924.8187,18.177,86.7,-8],
  ['street-centro-felipemoradavis0','San Felipe · Viviendas 1',-1480.5839,2056.7194,18.177,-83.1,-8],
  ['street-centro-felipemoradavis1','San Felipe · Viviendas 2',-1520.1272,1957.1517,18.177,178.4,-8],
  ['street-centro-felipeartesvis0','San Felipe · Talleres 1',-1890.7867,1909.9783,18.177,66.7,-8],
  ['street-centro-felipeartesvis1','San Felipe · Talleres 2',-1819.8477,1932.895,18.177,108,-8],
  ['street-centro-felipemarvis0','San Felipe · Frente al mar 1',-1331.6918,2205.9753,18.177,-143.7,-8],
  ['street-centro-felipemarvis1','San Felipe · Frente al mar 2',-1316.5342,2277.3675,18.177,-39.5,-8],
  ['street-centro-felipeoestevis0','San Felipe · Oeste 1',-1988.4425,2001.726,18.177,-95.4,-8],
  ['street-centro-felipeoestevis1','San Felipe · Oeste 2',-2023.803,2061.2513,18.177,-23.2,-8],
  ['street-centro-felipenortevis0','San Felipe · Norte 1',-1609.5814,1865.3247,18.177,90.6,-8],
  ['street-centro-felipenortevis1','San Felipe · Norte 2',-1519.3027,1827.4437,18.177,63.2,-8],
  ['street-centro-santacentralvis0','Santa Ana · Avenida Central 1',-2267.045,1049.2411,22.216,10.7,-8],
  ['street-centro-santacentralvis1','Santa Ana · Avenida Central 2',-2265.8647,1114.355,22.216,19.9,-8],
  ['street-centro-santapaseovis0','Santa Ana · Paseo 1',-2252.2561,1373.8243,22.216,113.5,-8],
  ['street-centro-santapaseovis1','Santa Ana · Paseo 2',-2236.3657,1361.0996,22.216,99,-8],
  ['street-centro-santashopvis0','Santa Ana · Comercios 1',-2098.9509,1795.0693,22.216,-87.1,-8],
  ['street-centro-santashopvis1','Santa Ana · Comercios 2',-2223.1039,1739.8004,22.216,-68.2,-8],
  ['street-centro-santabarriosvis0','Santa Ana · Manzanas 1',-2450.9895,1245.517,22.216,152,-8],
  ['street-centro-santabarriosvis1','Santa Ana · Manzanas 2',-2430.3358,1227.159,22.216,-116,-8],
  ['street-centro-sabercentrovis0','Ciudad del Saber · Centro 1',-6855.9674,-3254.2752,43.423,34.9,-8],
  ['street-centro-sabercentrovis1','Ciudad del Saber · Centro 2',-6741.3502,-3205.5408,43.423,0,-8],
  ['street-centro-saberplazavis0','Ciudad del Saber · Plaza 1',-6840.7942,-3526.6388,43.423,160.8,-8],
  ['street-centro-saberplazavis1','Ciudad del Saber · Plaza 2',-6750.5994,-3670.1309,43.423,129,-8],
  ['street-centro-sabermuseovis0','Ciudad del Saber · Museo 1',-7111.1854,-3658.9125,43.423,143.9,-8],
  ['street-centro-sabermuseovis1','Ciudad del Saber · Museo 2',-7170.8919,-3699.1366,43.423,147.1,-8],
  ['street-centro-saberaccesovis0','Ciudad del Saber · Acceso 1',-7048.515,-3148.906,43.423,-143.9,-8],
  ['street-centro-saberaccesovis1','Ciudad del Saber · Acceso 2',-7092.6595,-3239.8365,43.423,-120,-8],
  ['street-centro-saberoficinavis0','Ciudad del Saber · Oficinas 1',-6783.0015,-2779.3798,43.423,-145.1,-8],
  ['street-centro-saberoficinavis1','Ciudad del Saber · Oficinas 2',-6761.2717,-2824.9201,43.423,108,-8],
  ['street-centro-mariagolfvis0','Santa María · Entorno del campo 1',6126.899,-6013.106,43.423,50.3,-8],
  ['street-centro-mariagolfvis1','Santa María · Entorno del campo 2',6212.024,-5928.8913,43.423,25,-8],
  ['street-centro-mariagreenvis0','Santa María · Área verde 1',5981.743,-6087.5271,43.423,59.9,-8],
  ['street-centro-marianortevis0','Santa María · Norte 1',6505.5108,-6656.3386,43.423,-52.1,-8],
  ['street-centro-marianortevis1','Santa María · Norte 2',6407.3676,-6578.2673,43.423,-50.4,-8],
  ['street-centro-cascolasur','Catedral · Balcón sur',-1659.12,1924.23,42.713,47.375,-18.058,14.36],
  ['street-centro-cascolanorte','Catedral · Balcón norte',-1659.12,1924.23,42.505,123.369,-17.145,15.07],
  ['H1-cascoplaza','Plaza de la Independencia',-1621,1939,89.073,41.035,36.514,15],
  ['street-centro-cascoplaza','Plaza · Desde el cruce',-1621,1939,30.193,59.831,-2.411,14.73],
  ['street-centro-cascoplaza-detail','Plaza · Acceso al quiosco',-1621,1939,9.23,167.471,-2.732,14.96],
  ['street-centro-cascobancas','Plaza · Bancos y faroles',-1619,1940,26.71,-134.165,-1.845,15.14],
  ['street-centro-cascoplinto','Plaza · Jardines y monumentos',-1610.13,1947.23,12.52,-77.218,0,13.65],
  ['street-centro-cascocruce','Plaza · Desde la esquina',-1630,1932,26.916,136.566,-8.116,14.4],
  ['street-centro-cascocalles','Plaza · Calle 7a Oeste',-1651.37,1951,21.326,171.363,-5.112,15.3],
  ['street-centro-cascoretorno','Plaza · Hacia la fachada',-1659.25,1925,32.254,51.775,-16.851,14.65],
  ['Z3-saberverde','Ciudad del Saber · Jardines',-6900,-3340,467.521,-133.025,28.628,23],
  ['street-centro-saberverde','Ciudad del Saber · Alberto Oriol Tejada',-7102,-3297,41.744,-60.977,-4.493,19.83],
  ['street-centro-saberverde-detail','Ciudad del Saber · Jardín',-6944.57,-3368.56,28.19,-54.224,0.447,24.12],
  ['C2-argentina','El Cangrejo · Vía Argentina',-690,-2105,300,-20,42],
  ['street-centro-argentina','Vía Argentina · Franjas de concreto',-778.28,-2118.0,14,-50,-1],
  ['street-centro-argentina-detail','Vía Argentina · Plazoleta de las estrellas',-706.86,-2110.19,13,98,3],
  ['street-centro-argentinacruce','Vía Argentina · Cruce a nivel',-746.15,-2115.71,14,110,2],
  ['street-centro-argentinaparque','Vía Argentina · Heliconias de la isleta',-744.18,-2113.58,12,-80,-1],
  ['street-centro-argentinaentrada','Vía Argentina · Entrada este',-483.14,-2035.78,14,70,-3],
  ['C2-argentinafrentes','El Cangrejo · Frentes de Vía Argentina',-735,-2095,190,-160,34],
  ['street-centro-argentinafrentes','Vía Argentina · Edificios de la acera sur',-716.41,-2105.32,14,170,-7],
  ['street-centro-argentinafrentes-detail','Vía Argentina · Casa ocre y toldo turquesa',-775.3,-2119.98,14,-50,-4],
  ['C2-andresbello','El Cangrejo · Parque Andrés Bello',-680,-2180,210,-15,40],
  ['street-centro-andresbello','Parque Andrés Bello · Explanada',-695.39,-2137.47,14,-15,-5],
  ['street-centro-andresbello-detail','Parque Andrés Bello · Prado y toldos',-674.96,-2134.91,12,-5,-5],
  ['street-centro-andresbellofuente','Parque Andrés Bello · Fuente',-652.17,-2129.88,12,-55,1],
  ['street-centro-andresbellocancha','Parque Andrés Bello · Cancha',-684.76,-2164.98,14,-22,0],
  ['C2-uruguay','Bella Vista · Calle Uruguay',-597,-850,230,-20,44],
  ['street-centro-uruguay','Calle Uruguay · Cruce con Calle 48 Este',-584.1,-846.51,14,-38,4],
  ['street-centro-uruguay-detail','Calle Uruguay · Adoquines, heliconias y gabinetes',-610.63,-809.21,12,-171,6],
  ['street-centro-uruguaynorte','Calle Uruguay · Calzada compartida',-574.95,-779.84,14,8,3],
  ['street-centro-uruguayplaza','Calle Uruguay · Plazoleta',-571.48,-821.26,13,169,3],
  ['street-centro-uruguaydesague','Calle 49 Este · Canal de desagüe',-584.69,-927.83,13,101,6],
  ['street-centro-uruguayjardin','Calle 47 Este · Jardín cercado',-557.95,-755.36,14,8,-2],
  ['C2-uruguayfrentes','Bella Vista · Frentes de Calle Uruguay',-600,-840,190,-215,36],
  ['street-centro-uruguayfrentes','Calle Uruguay · Esquina de madera',-593.07,-907.87,13,-95,-3],
  ['street-centro-uruguayfrentes-detail','Calle Uruguay · Muro con enredadera',-593.56,-892.19,13,-20,-4],
  ['C2-argentinaeste','El Cangrejo · Vía Argentina hacia Vía España',-590,-2075,330,-215,34],
  ['street-centro-argentinaeste','Vía Argentina · Balcones azules y ocre',-441.98,-2019.91,14,60,-9],
  ['street-centro-argentinaeste-detail','Vía Argentina · Hotel de vidrio y toldo rojo',-828.89,-2118.94,14,30,-10],
  ['street-centro-argentinaestecafe','Vía Argentina · Balcones mostaza',-604.87,-2100.9,14,30,-11],
  ['street-centro-argentinaestetorre','Vía Argentina · Gradas de la torre blanca',-378.45,-1987.77,14,50,-13],
  ['street-centro-argentinaestehigueron','Vía Argentina · Higuerón tras la cerca',-468.94,-2020.54,14,-120,-6],
  ['C2-uruguayeste','Bella Vista · Calles 47, 48 y 49 Este',-575,-850,330,-200,36],
  ['street-centro-uruguayeste','Calle Uruguay · Toldo negro del café',-596.41,-930.68,14,10,-7],
  ['street-centro-uruguayeste-detail','Calle 49 Este · Pabellón de listones',-619.88,-924.62,14,25,-6],
  ['street-centro-uruguayestecuarentayocho','Calle 48 Este · Club y portón',-528.69,-844.55,14,-62,-5],
  ['street-centro-uruguayestecuarentaysiete','Calle 47 Este · Podio con capucha',-562.42,-728.64,14,-165,-9],
  ['C2-callecincuenta','Bella Vista · Calle 50',-300,-1190,330,-55,34],
  ['street-centro-callecincuenta','Calle 50 · Separadores amarillos y jardineras',-453.0,-1078.96,14,159,4],
  ['street-centro-callecincuenta-detail','Calle 50 · Cruce peatonal desgastado',-214.29,-1236.61,14,-57,4],
  ['street-centro-callecincuentaarboles','Calle 50 · Árboles junto a la acera',-515.63,-1052.09,14,-73,3],
  ['street-centro-callecincuentapalmas','Calle 50 · Palmas y setos',-84.71,-1313.39,14,123,4],
  ['C2-cincuentaeste','Obarrio · Frentes de Calle 50',-130,-1290,330,-330,34],
  ['street-centro-cincuentaeste','Calle 50 · Torre del arco de vidrio',-239.08,-1221.39,14,60,-24],
  ['street-centro-cincuentaeste-detail','Calle 50 · Torre de pilares blancos',-72.36,-1356.5,14,70,-20],
  ['C2-cincuentaoeste','Bella Vista · Torres de Calle 50',-480,-1140,520,-300,18],
  ['street-centro-cincuentaoeste','Calle 50 · Torre de la línea dorada',-438.56,-984.5,14,42,-24],
  ['street-centro-cincuentaoeste-detail','Calle 50 · Bandas de vidrio',-491.42,-1082.51,14,6,-14],
  ['C2-cincuentalocales','Bella Vista · Locales de Calle 50',-470,-1070,260,-20,36],
  ['street-centro-cincuentalocales','Calle 50 · Hacia el oeste',-402.58,-1127.53,14,92,-14],
  ['street-centro-cincuentalocales-detail','Calle 50 · Tres torres en la esquina',-510.96,-1065.86,14,-27,-18],
  ['C2-cincuentatorres','Obarrio · Más torres de Calle 50',-130,-1330,420,-180,20],
  ['street-centro-cincuentatorres','Calle 50 · Hotel de podio negro',-130.29,-1278.33,14,-158,-26],
  ['street-centro-cincuentatorres-detail','Calle 50 · Torre VIP desde la esquina',-373.18,-1275.47,14,175,-14],
  ['C2-uruguaytorres','Bella Vista · Torres junto a Calle Uruguay',-560,-790,420,-240,22],
  ['street-centro-uruguaytorres','Calle Uruguay · Balcones en zigzag',-596.42,-736.92,14,-67,-26],
  ['street-centro-uruguaytorres-detail','Calle Aquilino de la Guardia · Torres gemelas',-425.52,-781.2,14,139,-22],
  ['C2-bellavistatorres','Bella Vista · Torres hacia Avenida Balboa',-620,-860,480,-200,20],
  ['street-centro-bellavistatorres','Avenida Balboa · Torre escalonada',-743.88,-702.42,14,97,-22],
  ['street-centro-bellavistatorres-detail','Calle Aquilino · Torre de la franja azul',-243.94,-815.95,14,129,-24],
  ['C2-cangrejotorres','El Cangrejo · Torres',-700,-2030,520,-320,18],
  ['street-centro-cangrejotorres','El Cangrejo · Torres de balcones ondulados',-771.47,-1895.35,14,17,-32],
  ['street-centro-cangrejotorres-detail','El Cangrejo · Torre de la franja lila',-665.34,-1899.48,14,-7,-14],
  ['C2-argentinalocales','El Cangrejo · Más frentes de Vía Argentina',-620,-2040,330,-30,34],
  ['street-centro-argentinalocales','Vía Argentina · Balcones sobre la terraza amarilla',-888.4,-2103.06,14,41,-8],
  ['street-centro-argentinalocales-detail','Vía Argentina · Locales de columnas ocres',-333.21,-1959.15,14,-84,-8],
  ['C1-calidoniacentral','Calidonia · Avenida Central',-2210,500,360,-20,36],
  ['street-centro-calidoniacentral','Avenida Central · Acera elevada con baranda',-2155.41,290.65,14,170,8],
  ['street-centro-calidoniacentral-detail','Avenida Central · Baldosas a cuadros y sombrillas',-2191.28,365.19,14,162,8],
  ['street-centro-calidoniacentralcerca','Avenida Central · Cerca de colores del mercado',-2276.0,753.42,14,145,5],
  ['C1-calidoniafrentes','Calidonia · Frentes de Avenida Central',-2200,440,300,-60,34],
  ['street-centro-calidoniafrentes','Avenida Central · Oficinas de retícula y bloque rojo',-2176.04,364.06,14,-150,-6],
  ['street-centro-calidoniafrentes-detail','Avenida Central · Balcones y celosías doradas',-2209.32,435.57,14,105,-10],
  ['C1-calidonialocales','Calidonia · Más frentes de Avenida Central',-2230,660,360,-330,34],
  ['street-centro-calidonialocales','Avenida Central · Balcones celestes sobre el frente mostaza',-2255.65,653.92,14,98,-10],
  ['street-centro-calidonialocales-detail','Plaza 5 de Mayo · Esquina curva',-2332.14,931.4,14,-124,-14],
  ['C1-cincodemayo','Calidonia · Plaza 5 de Mayo',-2300,890,240,-330,38],
  ['street-centro-cincodemayo','Plaza 5 de Mayo · Muro y árboles',-2337.12,915.0,14,60,0],
  ['street-centro-cincodemayo-detail','Plaza 5 de Mayo · Relieves y monolito',-2327.95,887.78,14,85,0],
  ['street-centro-cincodemayoasamblea','Plaza 5 de Mayo · Patio de la Asamblea',-2408.38,913.65,14,48,-4],
  ['C1-cincodemayofrentes','Calidonia · Asamblea Nacional',-2400,850,300,-310,32],
  ['street-centro-cincodemayofrentes','Asamblea Nacional · Torre y sala de sesiones',-2435.58,900.64,14,15,-9],
  ['street-centro-cincodemayofrentes-detail','Plaza 5 de Mayo · Edificio Gandhi',-2248.55,831.4,14,-75,-6],
  ['C1-viaductocinco','Calidonia · Viaducto de 5 de Mayo',-2250,880,380,-20,32],
  ['street-centro-viaductocinco','Plaza 5 de Mayo · Bajo los dos tableros',-2191.93,929.99,14,30,-8],
  ['street-centro-viaductocinco-detail','Plaza 5 de Mayo · Vigas y pilas del viaducto',-2340.28,798.96,14,-160,-10],
  ['C2-uruguaylocales','Bella Vista · Más frentes de Calle Uruguay',-570,-870,360,-200,34],
  ['street-centro-uruguaylocales','Calle Uruguay · Apartamentos amarillos de tejas',-702.41,-917.65,14,10,-8],
  ['street-centro-uruguaylocales-detail','Calle 47 · Casona amarilla',-775.81,-701.21,14,85,-8],
  ['street-centro-uruguaylocalespantalla','Calle Uruguay · Torre de la pantalla tejida',-533.0,-736.0,14,-138,-16],
  ['street-centro-obarriolocalescalle','Calle 50 · Bloque azul y sala de ventas',-240.4,-1208.55,14,-165,-6],
  ['C2-aquilino','Bella Vista · Calle 47 y Aquilino de la Guardia',-420,-880,420,-320,34],
  ['street-centro-aquilino','Calle 47 · Hacia Calle Uruguay',-529.75,-750.4,14,90,5],
  ['street-centro-aquilino-detail','Calle Aquilino · Acera de palmas',-309.31,-853.59,14,-150,3],
  ['street-centro-aquilinoarboles','Calle 47 · Árboles encalados',-410.88,-771.88,14,108,4],
  ['street-centro-aquilinomaceteros','Calle Aquilino · Maceteros',-513.31,-1125.87,14,-148,5],
  ['C2-aquilinotorres','Bella Vista · Torres de Aquilino y The Seawaves',-480,-950,760,-320,30],
  ['street-centro-aquilinotorres','Torre Banco General y Coral Reef',-238.05,-700.11,14,-20,-18],
  ['street-centro-aquilinotorres-detail','The Seawaves',-754.82,-1174.19,14,145,-26],
  ['street-centro-aquilinotorresmarinn','Marinn Place',-616.29,-1240.6,14,38,-16],
  ['street-centro-aquilinotorreshyatt','Hyatt Regency',-558.5,-1256.06,14,-72,-16],
  ['C2-obarriolocales','Obarrio · Soho Mall y Calle 50',-10,-1450,520,-310,24],
  ['street-centro-obarriolocales','Soho Mall · Entrada principal',77.32,-1438.66,14,29,-10],
  ['street-centro-obarriolocales-detail','Soho Mall · Terrazas',118.47,-1453.42,14,74,-8],
  ['street-centro-obarriolocalesbanco','Soho Mall · Torre del banco y mural',29.86,-1389.53,14,9,-12],
  ['street-centro-obarriolocalesesquina','Soho Mall · Esquina de vidrio violeta',-64.65,-1535.4,14,-106,-10],
  ['C2-sohocalles','Obarrio · Calles de Soho',20,-1480,420,-200,34],
  ['street-centro-sohocalles','Avenida Nicanor de Obarrio',33.97,-1390.78,14,-30,5],
  ['street-centro-sohocalles-detail','Avenida Ricardo Arango',48.76,-1615.15,14,113,5],
  ['street-centro-sohocallesesquina','Calle 54 Este · Esquina del centro comercial',-73.86,-1533.15,14,-67,5],
  ['street-centro-sohocallesmoises','Calle Moisés Levy',160.91,-1503.63,14,32,5],
  ['C2-balboaaltas','Bella Vista · Torres de Avenida Balboa',-1030,-690,700,-330,26],
  ['street-centro-balboaaltas','P.H. Costanera',-1080.69,-746.59,14,-87,-36],
  ['street-centro-balboaaltas-detail','The Palace',-1201.87,-766.31,14,-121,-22],
  ['street-centro-balboaaltasbluepark','Blue Park y Prestige',-991.04,-715.22,14,103,-28],
  ['street-centro-balboaaltasmarina','Marina Park Tower',-976.38,-515.05,14,62,-23],
  ['street-centro-balboaaltasdynasty','Dynasty Residences',-1175.61,-558.44,14,-145,-23],
  ['street-centro-balboaaltascerromar','Torre Cerromar',-949.78,-936.39,14,141,-28],
  ['C2-paitillaaltas','Punta Paitilla · Torres altas',390,-310,760,-20,26],
  ['street-centro-paitillaaltas','Bayshore desde el sur',424.44,-192.68,14,-2,-25],
  ['street-centro-paitillaaltas-detail','Entrada y torre turquesa',392.46,-313.1,14,85,-26],
  ['street-centro-paitillaaltascurvas','Torres curvas desde la bahía',251.5,-497.94,14,-165,-15],
  ['street-centro-paitillaaltasescalonado','Frente escalonado',464.15,-202.45,14,111,-25],
  ['street-centro-paitillaaltaschurchill','Winston Churchill',560.97,-281.57,14,-171,-26],
  ['C2-calledos','Bella Vista · Calle 52 y Ricardo Arias',-530,-1290,420,-330,38],
  ['street-centro-calledos','Calle 52 y Hyatt',-495.75,-1324.2,14,134,4],
  ['street-centro-calledos-detail','Muro de piedra y patio verde',-634.89,-1204.96,14,-79,4],
  ['street-centro-calledosavenida','Avenida 3 A Sur',-459.81,-1340.28,14,-81,4],
  ['street-centro-calledosricardo','Calle Ricardo Arias',-547.28,-1404.98,14,45,4],
  ['C2-cangrejooeste','El Cangrejo · Torres del oeste',-1085,-1690,620,-330,26],
  ['street-centro-cangrejooeste','Van Gogh, Vía Argentina',-1184.89,-1631.91,14,-62,-26],
  ['street-centro-cangrejooeste-detail','Miró y Vitro Loft',-1040.9,-1602.54,14,-5,-26],
  ['street-centro-cangrejooestecaribe','Del Caribe',-998.58,-1711.53,14,92,-14],
  ['street-centro-cangrejooestesolaris','Solaris',-955.94,-1798.82,14,42,-32],
  ['C2-bellavistaaltas','Bella Vista · Torres del oeste',-1250,-900,900,-320,26],
  ['street-centro-bellavistaaltas','Signature Point',-1285.6,-957.78,14,100,-24],
  ['street-centro-bellavistaaltas-detail','Creta Palace y El Alcázar',-1098.46,-1140.08,14,40,-20],
  ['street-centro-bellavistaaltasazurre','PH Azurre 42',-1269.65,-496.46,14,61,-18],
  ['street-centro-bellavistaaltasaltamira','Altamira Residences',-1286.28,-623.22,14,39,-20],
  ['street-centro-bellavistaaltasgardens','Bella Vista Gardens',-1204.77,-982.99,14,-52,-22],
  ['C2-cangrejoaltas','El Cangrejo · Más torres',-900,-1900,620,-320,28],
  ['street-centro-cangrejoaltas','P.H. Marquis · Podio',-769.23,-1868.02,14,179,-22],
  ['street-centro-cangrejoaltas-detail','Marquis y Cranc',-674.81,-1872.27,14,103,-30],
  ['street-centro-cangrejoaltasswiss','Sky Swiss y Aurora',-836.55,-1795.12,14,94,-26],
  ['street-centro-cangrejoaltasmirador','Mirador del Cangrejo',-1197.8,-2095.07,14,-112,-20],
  ['C2-paitillasur','Punta Paitilla · Torres de la bahía',345,-260,620,-330,26],
  ['street-centro-paitillasur','Torre blanca y Mediterrané',360.35,-212.73,14,60,-16],
  ['street-centro-paitillasur-detail','Plaza Paitilla Inn',395.35,-419.69,14,140,-16],
  ['street-centro-paitillasurlewis','Calle Roberto Lewis',346.51,-119.53,14,83,-26],
  ['street-centro-paitillasurredondas','Torres redondas',417.14,-338.45,14,75,-18],
  ['street-centro-paitillasurcrillon','Regent, Crillón y Maresias',361.34,-213.49,14,168,-24],
  ['C2-cangrejonorte','El Cangrejo · Torres de Vía Argentina norte',-1085,-2130,700,-330,26],
  ['street-centro-cangrejonorte','Mont Royale y Astoria',-1278.02,-2283.09,14,-120,-9],
  ['street-centro-cangrejonorte-detail','Cristal Park, Vía Argentina',-1047.59,-2009.59,14,-25,-24],
  ['street-centro-cangrejonorteargentina','Argentina Tower y Torre El Cangrejo',-1084.09,-1983.89,14,-42,-18],
  ['street-centro-cangrejonorteterrazas','Terrazas y agujas de tejas',-1060.15,-2008.6,14,34,-24],
  ['street-centro-cangrejonorteroyale','Mont Royale desde el sur',-1220.32,-2069.68,14,-45,-12],
  ['C2-crestaaltas','Bella Vista · Torres de La Cresta',-1280,-830,760,-330,28],
  ['street-centro-crestaaltas','El Botánico, entrada',-1569.37,-590.97,14,-44,-8],
  ['street-centro-crestaaltas-detail','El Botánico, pantalla y jardín vertical',-1565.87,-609.55,14,-118,-11],
  ['street-centro-crestaaltasmiranda','P.H. Miranda',-1438.18,-829.29,14,-12,-14],
  ['street-centro-crestaaltaslemon','Lemon Tower',-1080.18,-905.71,14,-118,-17],
  ['street-centro-crestaaltaspark','44 & Park',-1025.66,-728.87,14,155,-17],
  ['street-centro-crestaaltasrepublic','P.H. Republic',-975.27,-1102.01,14,-160,-9],
  ['C2-obarrioaltas','Obarrio · Torres de oficinas',-10,-1740,900,-330,28],
  ['street-centro-obarrioaltas','Torre redonda y Edificio Central',-468.9,-1515.1,14,26,-16],
  ['street-centro-obarrioaltas-detail','Edificio Central, esquina',-424.39,-1553.4,14,101,-13],
  ['street-centro-obarrioaltasbusiness','Pórtico Panama Business Tower',368.57,-2020.38,14,174,-12],
  ['street-centro-obarrioaltasfortune','Esquina Fortune Plaza',308.46,-1990.0,14,-90,-16],
  ['street-centro-obarrioaltastorres','Las dos torres de oficinas',372.39,-1837.24,14,-6,-18],
  ['street-centro-obarrioaltasdesign','Mini Design House',66.55,-1857.77,14,50,-13],
  ['street-centro-obarrioaltasredonda','La torre redonda completa',-341.27,-1605.04,14,112,-19],
  ['C2-paitillacalles','Punta Paitilla · Calles',425,-245,420,-20,38],
  ['street-centro-paitillacalles','Entrada redonda, Calle Winston Churchill',377.67,-303.45,14,77,2],
  ['street-centro-paitillacalles-detail','Palmas de Winston Churchill',353.16,-248.57,14,137,2],
  ['street-centro-paitillacallesjardinera','Jardinera blanca y aceras',474.85,-200.98,14,-95,0],
  ['street-centro-paitillacallesvalla','Valla gris',416.54,-194.63,14,55,2],
  ['street-centro-paitillacalleslewis','Subida de Calle Roberto Lewis',399.49,-157.98,14,-17,-2],
  ['C2-viaespanaaltas','Vía España · Torres altas',-900,-1410,620,-330,28],
  ['street-centro-viaespanaaltas','Metropolis y Centrum',-1034.09,-1500.23,14,-177,-14],
  ['street-centro-viaespanaaltas-detail','Frente de Centrum',-1024.56,-1420.13,14,-154,-18],
  ['street-centro-viaespanaaltashotel','Hilton Garden Inn',-984.8,-1561.22,14,50,-24],
  ['street-centro-viaespanaaltasporche','Porche y jardín del hotel',-998.09,-1579.43,14,52,-12],
  ['street-centro-viaespanaaltasmolon','Torre Molon',-694.68,-1203.4,14,-25,-26],
  ['C2-marbellaaltas','Marbella · Torres altas',0,-860,560,-330,28],
  ['street-centro-marbellaaltas','Ultramar Plaza',-125.88,-853.13,14,172,-24],
  ['street-centro-marbellaaltas-detail','Royal Center',154.23,-941.39,14,169,-16],
  ['street-centro-marbellaaltassolimar','Solimar',-125.26,-872.33,14,122,-20],
  ['street-centro-marbellaaltasalfil','Alfil',-57.04,-942.72,14,-100,-20],
  ['street-centro-marbellaaltasvista','Vista Bella Plaza',54.72,-849.13,14,128,-24],
  ['C2-argentinaoeste','El Cangrejo · Avenida Argentina oeste',-1110,-1990,560,-330,34],
  ['street-centro-argentinaoeste','Cruce de Calle Motta',-881.74,-2093.28,14,118.19999999999999,0],
  ['street-centro-argentinaoeste-detail','Sendero y jardín de la mediana',-962.37,-2049.3,14,-29.8,5],
  ['street-centro-argentinaoestebolardos','Bolardos y aceras de adoquín',-1074.35,-1995.47,14,-40.9,3],
  ['street-centro-argentinaoestefranjas','Franjas de Calle 49B Oeste',-1141.2,-1946.86,14,-150.4,4],
  ['street-centro-argentinaoestemediana','Mediana junto al hotel',-1187.28,-1921.69,14,-41.3,4],
  ['street-centro-argentinaoestepalmas','Palmas reales al oeste',-1262.39,-1884.99,14,121.0,-2],
  ['C2-argentinaaltas','El Cangrejo · Torres de Avenida Argentina',-1130,-2000,620,-330,26],
  ['street-centro-argentinaaltas','Edificio Vía Argentina',-931.99,-2064.34,14,60,-25],
  ['street-centro-argentinaaltas-detail','Edificio 71 y torre de esquinas de vidrio',-1137.89,-1940.93,14,-104,-25],
  ['street-centro-argentinaaltasdali','Dali y Atrium',-1365.23,-2042.2,14,-113,-24],
  ['street-centro-argentinaaltasvita','Vita Bella',-1387.34,-2026.2,14,-70,-20],
  ['street-centro-argentinaaltasatrium','Atrium desde el sur',-1298.33,-1862.18,14,-2,-14],
  ['C2-samuellewis','Obarrio · Avenida Samuel Lewis',-240,-1650,560,-330,34],
  ['street-centro-samuellewis','Esquina de la Avenida 3 A Sur',-436.87,-1518.18,14,-100,5],
  ['street-centro-samuellewis-detail','Explanada y poste con protección amarilla',-376.51,-1577.47,14,-99.2,4],
  ['street-centro-samuellewisiglesia','Portones de la iglesia',-292.97,-1621.35,14,-119.8,3],
  ['street-centro-samuellewisjardinera','Acera y jardinera amarilla',-206.24,-1668.86,14,-69.2,4],
  ['street-centro-samuellewisadoquines','Adoquines junto a Calle 54 Este',-155.1,-1710.64,14,-79.1,5],
  ['street-centro-samuellewisflores','Flores y postes rosados',-67.2,-1773.46,14,101.30000000000001,4],
  ['C2-santuarionacional','Obarrio · Santuario Nacional',-285,-1590,230,-330,26],
  ['street-centro-santuarionacional','Fachada del Santuario',-295.44,-1613.69,14,-149,-18],
  ['street-centro-santuarionacional-detail','Portada y balcón',-290.07,-1604.82,14,-149,-25],
  ['street-centro-santuarionacionaleste','Nave y portal desde el este',-275.74,-1621.69,14,155,-14],
  ['street-centro-santuarionacionaloeste','Fachada desde el oeste',-309.43,-1605.66,14,-101,-18],
  ['street-centro-santuarionacionalnave','Nave y ábside',-255.69,-1600.67,14,118,-12],
  ['street-centro-santuarionacionalconvento','Ala del convento',-317.3,-1597.58,14,-149,-10],
  ['C2-samuelnorte','Obarrio · Avenida Samuel Lewis, lado norte',-200,-1720,440,-150,26],
  ['street-centro-samuelnorte','Torre Banco Aliado',-144.44,-1719.5,14,-42,-24],
  ['street-centro-samuelnorte-detail','Plaza 54',-195.53,-1703.66,14,60,-18],
  ['street-centro-samuelnorteobarrio','Plaza Obarrio',-141.13,-1734.7,14,22,-12],
  ['street-centro-samuelnortetesoros','Tesoros de Panamá',-161.79,-1718.86,14,22,-24],
  ['street-centro-samuelnortebase','Base de la torre',-96.69,-1755.11,14,-10,-18],
  ['street-centro-samuelnorteisora','Plaza Isora',-218.91,-1683.62,14,40,-8],
  ['street-centro-samuelnortetempo','Tempo Design',-245.41,-1677.65,14,10,-8],
  ['street-centro-samuelnortemercurio','Joyería Mercurio',-366.49,-1592.86,14,38,-10],
  ['C2-samuelsur','Obarrio · Avenida Samuel Lewis, lado sur',-210,-1610,440,-330,26],
  ['street-centro-samuelsur','Omega',-222.9,-1659.9,14,-168,-22],
  ['street-centro-samuelsur-detail','Omega y Generali',-236.83,-1655.22,14,-98,-24],
  ['street-centro-samuelsurgenerali','Estacionamientos Generali',-185.79,-1681.84,14,176,-25],
  ['street-centro-samuelsurafra','Esquina de AFRA',-173.14,-1688.51,14,-115,-22],
  ['street-centro-samuelsurglobus','Plaza Globus',-85.73,-1742.98,14,-108,-25],
  ['street-centro-samuelsuroeste','Torres del oeste',-328.84,-1599.54,14,136,-20],
  ['street-centro-samuelsurpodio','Podio blanco',-386.61,-1548.8,14,-142,-16],
  ['street-centro-samuelsurcolumnas','Edificio de columnas',-218.88,-1595.52,14,-75,-14],
  ['C2-cruzherrera','Obarrio · Calle José de la Cruz Herrera',-130,-1420,540,-330,34],
  ['street-centro-cruzherrera','Acera junto al muro azul',-168.17,-1514.0,14,23.899999999999977,1],
  ['street-centro-cruzherrera-detail','Cerca de hierro del santuario',-231.11,-1603.12,14,49.30000000000001,2],
  ['street-centro-cruzherreracalle50','Acera y grama al sur de Calle 50',-23.55,-1247.91,14,24.69999999999999,2],
  ['street-centro-cruzherreragrama','Franja de grama y estacionamientos',-27.62,-1275.6,14,40.69999999999999,3],
  ['street-centro-cruzherrerajardin','Jardín con palmas y piedras blancas',-122.05,-1430.37,14,-7.2,3],
  ['street-centro-cruzherrerasantuario','La calle hacia el santuario',-181.75,-1514.04,14,45.89999999999998,0],
  ['C2-federicoboyd','Bella Vista · Avenida Federico Boyd',-800,-930,640,-330,34],
  ['street-centro-federicoboyd','Muro de piedra y verjas, Calle 49',-769.82,-819.44,14,30.80000000000001,7],
  ['street-centro-federicoboyd-detail','Plaza de ladrillo rojo',-796.36,-870.19,14,-7.2,7],
  ['street-centro-federicoboydbalboa','Cruce junto a Avenida Balboa',-732.68,-647.25,14,24.19999999999999,8],
  ['street-centro-federicoboydazul','Muro azul en Calle 48',-757.83,-708.08,14,-22.8,8],
  ['street-centro-federicoboydbusto','Busto en Calle 50',-813.64,-995.96,14,-8.1,7],
  ['street-centro-federicoboydcalle51','Acera hacia Calle 51',-823.73,-1064.87,14,31.899999999999977,8],
  ['street-centro-federicoboydarboles','Muro de piedra y árboles',-854.2,-1133.27,14,-3.7,7],
  ['street-centro-federicoboydobelisco','Desde Vía España, con obelisco',-856.75,-1225.68,14,168.6,7],
  ['street-centro-federicoboydmuro','Muro de contención de piedra',-812.91,-928.39,14,60,-3],
  ['street-centro-saberregreso','Ciudad del Saber · Camino de vuelta',-6944.57,-3368.56,21.824,125.672,1.812,24.59],
  ['street-centro-saberbancas','Ciudad del Saber · Área de descanso',-6866.43,-3578.53,5.338,-109.596,6.13,23.91],
  ['E1-mariaverde','Santa María · Jardines',6350,-6330,813.265,-6.054,35.304,8],
  ['street-centro-mariaverde','Santa María · Bulevar',6393,-6581,100.769,129.361,-0.933,8.68],
  ['street-centro-mariaverde-detail','Santa María · Jardines',6400,-6311,40.622,-82.788,-0.381,7.88],
  ['street-centro-mariaponiente','Santa María · Hacia el oeste',6440.16,-6165.74,42.239,106.307,0.081,8.49],
  ['street-centro-mariaoriente','Santa María · Hacia el este',6440.16,-6165.74,32.779,-73.08,-0.07,8.39],
  ['Z1-calislas','Perico y Flamenco · Conjunto provisional',-365,6324,1170,-9,56],
  ['Z1-calislas-bloque','Perico y Flamenco · Cubiertas',-673,6045,146,64,36],
  ['street-centro-calislas1','Perico y Flamenco · Fachada 1 · w74450850',-680.575,6068.77,11.016,-19.32,-3.06],
  ['street-centro-calislas2','Perico y Flamenco · Fachada 2 · w580974563',-376.45,6380.765,11.009,33.3,-2.27],
  ['street-centro-calislas3','Perico y Flamenco · Fachada 3 · w1290465124',-41.43,6469.55,18.802,93.76,-5],
  ['street-centro-calislas4','Perico y Flamenco · Fachada 4 · w387009653',-94.86,6652.1,11.009,-160.61,-2.27],
  ['street-centro-calislas5','Perico y Flamenco · Fachada 5 · w681294194',-529,5883.145,11.002,11.73,-1.1],
  ['street-centro-calislas6','Perico y Flamenco · Fachada 6 · w1135274816',-91.06,5955.455,11.009,-74.43,-2.27],
  ['street-centro-calislas7','Perico y Flamenco · Fachada 7 · w186580220',-466.665,6023.28,8.411,24.65,-2.97],
  ['H4-calchorrillo','El Chorrillo · Conjunto provisional',-2690,2260,1180,18,53],
  ['H4-calchorrillo-bloque','El Chorrillo · Cubiertas',-2815,2180,165,-118,31],
  ['street-centro-calchorrillo1','El Chorrillo · Fachada 1 · r18074646',-2724.64,2084.325,8.421,-85.84,-4.01],
  ['street-centro-calchorrillo2','El Chorrillo · Fachada 2 · w157402105',-2533.935,2296.355,14.633,-85.38,-7.13],
  ['street-centro-calchorrillo3','El Chorrillo · Fachada 3 · r2389828',-2149.045,1929.2,8.5,-98.49,-8.8],
  ['street-centro-calchorrillo4','El Chorrillo · Fachada 4 · r10133626',-2829.035,2210.685,22.262,-17.93,-8.8],
  ['street-centro-calchorrillo5','El Chorrillo · Fachada 5 · w605320867',-3038.175,2185.34,7.7,195.5,0.6],
  ['street-centro-calchorrillo6','El Chorrillo · Fachada 6 · r17630561',-2679.29,2166.05,19.958,-131.13,-5],
  ['street-centro-calchorrillo7','El Chorrillo · Fachada 7 · r17630225',-3051.06,2095.08,22.262,-82.21,-8.8],
  ['Z1-calpuerto','Balboa y el puerto · Conjunto provisional',-4594,1780,2130,-22,48],
  ['Z1-calpuerto-bloque','Balboa y el puerto · Cubiertas',-4150,1990,224,92,34],
  ['street-centro-calpuerto1','Balboa y el puerto · Fachada 1 · w1491036171',-5048.74,1872.37,11.009,-17.88,-2.27],
  ['street-centro-calpuerto2','Balboa y el puerto · Fachada 2 · w1455153186',-4057.585,2025.365,11.009,78.58,-2.27],
  ['street-centro-calpuerto3','Balboa y el puerto · Fachada 3 · w1187691339',-4462.385,2645.615,11.016,-143.97,-3.06],
  ['street-centro-calpuerto4','Balboa y el puerto · Fachada 4 · w1491022809',-3857.255,2914.205,8.5,130.46,-8.8],
  ['street-centro-calpuerto5','Balboa y el puerto · Fachada 5 · w1115599887',-4971.01,1828.315,14.633,58.43,-7.13],
  ['street-centro-calpuerto6','Balboa y el puerto · Fachada 6 · w1187691361',-4414.905,2325.915,14.633,-83.07,-7.13],
  ['street-centro-calpuerto7','Balboa y el puerto · Fachada 7 · w1441826045',-3852.745,2731.27,22.262,-56.52,-8.8],
  ['Z3-calriberas','Riberas del canal · Conjunto provisional',-8202,-3609,1460,30,50],
  ['Z3-calriberas-bloque','Riberas del canal · Cubiertas',-7697,-3906,275,-37,42],
  ['street-centro-calriberas1','Riberas del canal · Fachada 1 · w387400207',-7620.755,-3891.37,18.579,43.09,-8.8],
  ['street-centro-calriberas2','Riberas del canal · Fachada 2 · w1095218313',-7632.77,-3470.845,5.1,22,2.8],
  ['street-centro-calriberas3','Riberas del canal · Fachada 3 · w1095218311',-7806.58,-3501.34,12.657,-138.02,-5.45],
  ['street-centro-calriberas4','Riberas del canal · Fachada 4 · w670356648',-8386.96,-3959.745,11.009,47.11,-2.27],
  ['street-centro-calriberas5','Riberas del canal · Fachada 5 · w387400208',-7671.5,-3859.665,11.009,44.11,-2.27],
  ['street-centro-calriberas6','Riberas del canal · Fachada 6 · w1387430620',-8736.715,-5045.345,11.009,50.92,-2.27],
  ['street-centro-calriberas7','Riberas del canal · Fachada 7 · w388286541',-10113.14,-5491.53,11.016,-17.27,-3.06],
  ['Z1-calamador','Amador continental · Conjunto provisional',-2814,3678,1300,25,55],
  ['Z1-calamador-bloque','Amador continental · Cubiertas',-2907,3362,194,25,39],
  ['street-centro-calamador1','Amador continental · Fachada 1 · w179076729',-2920,3387.98,18.579,-0.22,-8.8],
  ['street-centro-calamador2','Amador continental · Fachada 2 · w915910493',-3019.9,3556.76,21.25,143.59,-8.8],
  ['street-centro-calamador3','Amador continental · Fachada 3 · w1187691666',-2591,3436.815,11.009,11.52,-2.27],
  ['street-centro-calamador4','Amador continental · Fachada 4 · w387006643',-2776.62,3575.75,11.009,-34.15,-2.27],
  ['street-centro-calamador5','Amador continental · Ruina 5 · w1273211945',-3335.02,3666.07,36.209,172.17,0.4],
  ['street-centro-calamador6','Amador continental · Fachada 6 · w1273211959',-2984.05,3293.56,20.017,146.7,-5],
  ['street-centro-calamador7','Amador continental · Ruina 7 · w1273211955',-3340.53,3182.49,29.016,-82.98,0.4],
  ['Z4-calgamboa','Accesos a Gamboa · Conjunto provisional',-12840,-9887,978,-26,56],
  ['Z4-calgamboa-bloque','Accesos a Gamboa · Cubiertas',-18505,-15288,208,47,34],
  ['street-centro-calgamboa1','Accesos a Gamboa · Fachada 1 · w1343029007',-12593.59,-9942.63,11.016,-112.68,-3.06],
  ['street-centro-calgamboa2','Accesos a Gamboa · Fachada 2 · w1058325062',-13081.52,-9775.9,11.009,-106.25,-2.27],
  ['street-centro-calgamboa3','Accesos a Gamboa · Fachada 3 · w1343028997',-12767.56,-9922.915,11.016,155.69,-3.06],
  ['street-centro-calgamboa4','Accesos a Gamboa · Fachada 4 · w1343028984',-12646.24,-9850.565,11.002,-177.38,-1.1],
  ['street-centro-calgamboa5','Accesos a Gamboa · Fachada 5 · w1343028983',-12858.85,-9707.81,11.016,65.27,-3.06],
  ['street-centro-calgamboa6','Accesos a Gamboa · Fachada 6 · w762250825',-18504.2,-15266.2,11.009,-11.61,-2.27],
  ['street-centro-calgamboa7','Accesos a Gamboa · Fachada 7 · w1343028991',-12546.28,-9842.845,11.002,-60.88,-1.1],
  ['H4-bancocentral','Banco Nacional · Avenida Central',-2273,1421,45,-149,29,23.9],
  ['street-centro-bancocentral','Banco Nacional · Avenida Central · Calle',-2276,1416,26,171,-13.8],
  ['street-centro-bancocentral-detail','Banco Nacional · Avenida Central · Fachada',-2277,1413,13.8,-160,-11.4],
  ['H4-esquinacentral','Balboa · Esquina de Avenida Central',-2301,1367,39,111,42,15.4],
  ['street-centro-esquinacentral','Balboa · Esquina de Avenida Central · Calle',-2296,1365,17,78,-8.4],
  ['street-centro-esquinacentral-detail','Balboa · Esquina de Avenida Central · Fachada',-2294.6,1364,12.5,124,-7],
  ['H4-centralgaleria','Avenida Central · Galería angosta',-2292,1375,32,121,44,14.2],
  ['street-centro-centralgaleria','Avenida Central · Galería angosta · Calle',-2289,1374.5,15.5,134,-10],
  ['street-centro-centralgaleria-detail','Avenida Central · Galería angosta · Fachada',-2289,1374.5,12.3,100,-6],
  ['H4-vendela','Vendela Central',-2259,1313,98,-46,43,25],
  ['street-centro-vendela','Vendela Central · Calle',-2287.5,1334,18,-108,-23],
  ['street-centro-vendela-detail','Vendela Central · Fachada',-2284,1341,12.4,-69,-6],
  ['H4-balboacinco','Balboa · Cinco niveles',-2268,1354,60,-55,44,22.4],
  ['street-centro-balboacinco','Balboa · Cinco niveles · Calle',-2279,1360,13.1,-36,-22],
  ['street-centro-balboacinco-detail','Balboa · Cinco niveles · Fachada',-2279,1357,12,-64,-4],
  ['H4-textura','Textura Telas y Costura',-2260,1365,48,45,31,13.5],
  ['street-centro-textura','Textura Telas y Costura · Calle',-2257,1367,18,60,-10],
  ['street-centro-textura-detail','Textura Telas y Costura · Fachada',-2264,1370,11.7,-18,-11],
  ['H4-pantera','Pantera',-2238,1354,48,52,31,14.8],
  ['street-centro-pantera','Pantera · Calle',-2239,1359,14,52,-13],
  ['street-centro-pantera-detail','Pantera · Fachada',-2242,1360,12,20,-8],
  ['H4-peatonal','Santa Ana · La Peatonal',-2280,1340,278,35,58,17],
  ['street-centro-peatonal','La Peatonal · Avenida Central',-2307.706,1311.356,9.2,12.9,5.3],
  ['street-centro-peatonal-detail','La Peatonal · Jardinera y banca',-2237.46,1435.17,5.6,58.3,11],
  ['street-centro-peatonalplaza','Santa Ana · Bancas de la plaza',-2307.5,1054.85,11.5,-139,7.2],
  ['street-centro-peatonalpalma','La Peatonal · Isla de palmas',-2256,1404.28,15.02,-108.1,4.1],
  ['street-centro-peatonalsur','La Peatonal · Adoquines',-2215.15,1464.6,7.42,22.4,10],
  ['street-centro-peatonalnorte','La Peatonal · Parque de Santa Ana',-2326.24,1090.06,7.3,172,8],
  ['H4-peatonaltramo','La Peatonal · Manzana comercial',-2238.6,1437.21,97,-131,49,16.3],
  ['H4-kodak','Edificio Kodak',-2229,1378,65,-123,40,13.6],
  ['street-centro-kodak','Edificio Kodak · Calle',-2228,1371,18,-111,-9],
  ['street-centro-kodak-detail','Edificio Kodak · Fachada',-2232,1374,12,-132,-6],
  ['street-centro-kodak-umbral1','Edificio Kodak · Umbral 1',-2246.0663,1388.251,12.8,-156.538,1.5],
  ['street-centro-kodak-umbral2','Edificio Kodak · Umbral 2',-2236.5811,1384.1343,12.8,-156.538,1.5],
  ['H4-centralapart','Avenida Balboa · Apartamentos',-2219,1343,53,48,33,16.7],
  ['street-centro-centralapart','Avenida Balboa · Apartamentos · Calle',-2215,1349,21,65,-17],
  ['street-centro-centralapart-detail','Avenida Balboa · Apartamentos · Fachada',-2218,1349,12,19,-7],
  ['H4-chichi','Chichi',-2204,1334,57,42,32,16.8],
  ['street-centro-chichi','Chichi · Calle',-2198,1341,20,-12,-16],
  ['street-centro-chichi-detail','Chichi · Fachada',-2200,1340,12,32,-8],
  ['H4-plazacentral','Plaza La Central',-2179,1321,67,48,30,17.4],
  ['street-centro-plazacentral','Plaza La Central · Calle',-2176,1327,26,61,-15],
  ['street-centro-plazacentral-detail','Plaza La Central · Fachada',-2176.5,1327.9,22,19,-11.5],
  ['H4-plazalulu','Plaza Lulu',-2153,1315,38,33,33,12.6],
  ['street-centro-plazalulu','Plaza Lulu · Calle',-2151,1319,19,53,-10],
  ['street-centro-plazalulu-detail','Plaza Lulu · Fachada',-2150.3,1319.5,15.9,25,-8],
  ['H4-gemelas','Las Gemelas 1',-2088,1272,111,53,29,26],
  ['street-centro-gemelas','Las Gemelas 1 · Calle',-2066,1267,38,63,-26],
  ['street-centro-gemelas-detail','Las Gemelas 1 · Fachada',-2063.5,1267.8,12.5,31,-4.8],
  ['H4-costasur','Costa Sur',-1997,1155,96,143,29,12],
  ['street-centro-costasur','Costa Sur · Calle',-1975,1166,30,68,-12],
  ['street-centro-costasur-detail','Costa Sur · Fachada',-1972,1169,19,47,-12],
  ['C1-bahiabalboa','PH Bahía Balboa',269,-547,171,83,25,51],
  ['street-centro-bahiabalboa','PH Bahía Balboa · Calle',274,-548,92,55,-23],
  ['street-centro-bahiabalboa-detail','PH Bahía Balboa · Fachada',290,-556,21.5,114,-9],
  ['C1-bahia-elevado','PH Bahía Balboa · Paso elevado',268,-548,150.077927,131.153139,-12.862829,52],
  ['C2-artimuebles','Arti Muebles',-1237,-881,46,93,24,13.73],
  ['street-centro-artimuebles','Arti Muebles · Calle',-1229.6,-878,22,109,-9.5],
  ['street-centro-artimuebles-detail','Arti Muebles · Fachada',-1230,-878,15.7,61,-10.5],
  ['C2-justocalle','Justo Arosemena · Esquina de Calle 50',-1180,-914,54,-16,30,17.12],
  ['street-centro-justocalle','Justo Arosemena · Esquina de Calle 50 · Calle',-1179,-911,25,-24,-12],
  ['street-centro-justocalle-detail','Justo Arosemena · Esquina de Calle 50 · Fachada',-1179,-911,15,33,-12],
  ['C2-cincuentapatio','Calle 50 · Edificio en L',-1160,-869,63,-132,33,17.9],
  ['street-centro-cincuentapatio','Calle 50 · Edificio en L · Calle',-1170,-883.6,30,-128,-10.8],
  ['street-centro-cincuentapatio-detail','Calle 50 · Edificio en L · Fachada',-1173,-883,16,174,-8],
  ['C2-koroni','P.H. Koroni 23',-1059,-938,41,50,57,18.01],
  ['street-centro-koroni','P.H. Koroni 23 · Calle',-1058.68,-934.65,29,40.8,-7.5],
  ['street-centro-koroni-detail','P.H. Koroni 23 · Fachada',-1056,-935,15,4,-8],
  ['C2-cincuentaalas','Calle 50 · Las dos alas',-855.23,-919.03,72,-130.4,42,24.9],
  ['street-centro-cincuentaalas','Calle 50 · Las dos alas · Calle',-856.47,-944.1,20.06,-139.38,-9.75],
  ['street-centro-cincuentaalas-detail','Calle 50 · Las dos alas · Fachada',-856.47,-944.1,13.17,178.62,-9.13],
  ['C2-galindo','Fundación Gabriel Lewis Galindo',-850,-1002,70,68,29,21.8],
  ['street-centro-galindo','Fundación Gabriel Lewis Galindo · Calle',-842,-1001,31,80,-12],
  ['street-centro-galindo-detail','Fundación Gabriel Lewis Galindo · Fachada',-841,-1002,17,117,-14.6],
  ['C2-pedrechi','Edificio Pedrechi & Pedrechi',-771,-966,53,-132,27,15],
  ['street-centro-pedrechi','Edificio Pedrechi & Pedrechi · Calle',-777,-969.6,27,-122,-7.8],
  ['street-centro-pedrechi-detail','Edificio Pedrechi & Pedrechi · Fachada',-776,-969.6,16,-165,-9.5],
  ['C2-pacificocalle','Edificio Pacifico',-701,-976,52,160,24,14.41],
  ['street-centro-pacificocalle','Edificio Pacifico · Calle',-702,-982,26,-152,-10.1],
  ['street-centro-pacificocalle-detail','Edificio Pacifico · Fachada',-702,-982,17,161,-14],
  ['C2-galeriacincuenta','Galería 50',-544,-995,55,-137,31,12.48],
  ['street-centro-galeriacincuenta','Galería 50 · Calle',-547,-1002,26,-131,-8.5],
  ['street-centro-galeriacincuenta-detail','Galería 50 · Fachada',-547,-1002,16,159,-11],
  ['C2-grupotova','Edificio Grupo Tova',-469,-1015,106,177,32,13.4],
  ['street-centro-grupotova','Edificio Grupo Tova · Calle',-458,-1020,23.7,102,-7],
  ['street-centro-grupotova-detail','Edificio Grupo Tova · Fachada',-442,-977,22,24,-9],
  ['C2-cincuentaesquina','Calle 50 · Esquina comercial',-394,-1165,42,71,43,15.17],
  ['street-centro-cincuentaesquina','Calle 50 · Esquina comercial · Calle',-389,-1158,20,54,-9],
  ['street-centro-cincuentaesquina-detail','Calle 50 · Esquina comercial · Fachada',-389,-1158,11,15,-12.5],
  ['C2-cincuentainterior','Calle 50 · Galería interior',-373,-1101,60,-162,57,15.2],
  ['street-centro-cincuentainterior','Calle 50 · Galería interior · Calle',-379,-1108,31,-133,-6.4],
  ['street-centro-cincuentainterior-detail','Calle 50 · Galería interior · Fachada',-377,-1109,17,-167,-10.5],
  ['C2-cincuentaanexo','Calle 50 · Local con anexo',-371,-1172,45,51,42,15.9],
  ['street-centro-cincuentaanexo','Calle 50 · Local con anexo · Calle',-370,-1169,19,60,-10],
  ['street-centro-cincuentaanexo-detail','Calle 50 · Local con anexo · Fachada',-371,-1168,11,22,-15],
  ['C2-madison','Madison 50',-339,-1119,52,-101,38,20.3],
  ['street-centro-madison','Madison 50 · Calle',-345,-1131,25,-115,-14],
  ['street-centro-madison-detail','Madison 50 · Fachada',-345,-1131,16,-169,-19],
  ['C2-pichincha','Banco Pichincha Panamá',-320,-1215,68,-9,29,18],
  ['street-centro-pichincha','Banco Pichincha Panamá · Calle',-318,-1199,42,46,-5.6],
  ['street-centro-pichincha-detail','Banco Pichincha Panamá · Fachada',-343,-1207,16,-60,-11.7],
  ['C2-frontenac','Edificio Frontenac',54,-1360,51,-110,34,20.45],
  ['street-centro-frontenac','Edificio Frontenac · Calle',54,-1371,28,-149,-13.3],
  ['street-centro-frontenac-detail','Edificio Frontenac · Fachada',52,-1369,17,-104,-14],
  ['C2-materiales','Casa de Materiales · Calle 50',551,-1629,87,-104,39,15.7],
  ['street-centro-materiales','Casa de Materiales · Calle 50 · Calle',536,-1656,24,-147,-11],
  ['street-centro-materiales-detail','Casa de Materiales · Calle 50 · Fachada',534,-1654,14,-107,-15],
  ['C2-cincuentatemplo','Calle 50 · Templo',1144,-2393,53,-98,34,21.37],
  ['street-centro-cincuentatemplo','Calle 50 · Templo · Calle',1130,-2391,25,-55,-8],
  ['street-centro-cincuentatemplo-detail','Calle 50 · Templo · Fachada',1129,-2396,11,-105,-18],
  ['C2-multibank','Edificio MultiBank 50',2217,-2676,74,-33,32,19.8],
  ['street-centro-multibank','Edificio MultiBank 50 · Calle',2219,-2665,36,-10,-7.6],
  ['street-centro-multibank-detail','Edificio MultiBank 50 · Fachada',2194,-2671,18,-77,-12],
  ['C2-leda','Condominio Leda',2218.47,-2603.06,44,-39.9,42,19.25],
  ['street-centro-leda','Condominio Leda · Calle',2208.45,-2603.31,18.32,-48.93,-10.69],
  ['street-centro-leda-detail','Condominio Leda · Fachada',2208.45,-2603.31,13.17,-90.93,-9.13],
  ['C2-ledanorte','Calle 50 · Edificio norte',2236.63,-2625.47,44,-130.6,42,22.39],
  ['street-centro-ledanorte','Calle 50 · Edificio norte · Calle',2234.86,-2634.19,26.02,-139.63,-15.13],
  ['street-centro-ledanorte-detail','Calle 50 · Edificio norte · Fachada',2234.86,-2634.19,13.17,178.37,-9.13],
  ['C2-ledasur','Calle 50 · Edificio sur',2246.18,-2609.77,44,28.9,42,22.08],
  ['street-centro-ledasur','Calle 50 · Edificio sur · Calle',2247.95,-2600.99,5.44,10.86,-24.3],
  ['street-centro-ledasur-detail','Calle 50 · Edificio sur · Fachada',2251.72,-2601.68,5.51,-24.8,-11.32],
  ['C2-oldy','P.H. Oldy',2322.65,-2691.31,44,49.1,42,17.91],
  ['street-centro-oldy','P.H. Oldy · Calle',2325.22,-2678.43,20.73,40.12,-14.22],
  ['street-centro-oldy-detail','P.H. Oldy · Fachada',2325.22,-2678.43,13.17,-1.88,-9.13],
  ['C2-monitat','Condominio Monitat',2332.35,-2637.82,44,-131.1,42,17.18],
  ['street-centro-monitat','Condominio Monitat · Calle',2329.86,-2650.61,20.73,-140.1,-14.22],
  ['street-centro-monitat-detail','Condominio Monitat · Fachada',2329.86,-2650.61,13.17,177.9,-9.13],
  ['C2-terraras','Terraras del Mar',324.86,-49.98,70,14.1,43,5.88],
  ['street-centro-terraras','Terraras del Mar · Calle',311.27,-53.42,18.32,-30.79,-10.69],
  ['street-centro-terraras-detail','Terraras del Mar · Fachada',311.27,-53.42,13.17,-72.79,-9.13],
  ['C2-paitillaesquina','Paitilla · Edificio de esquina',338.89,-78.84,44,82.8,42,5.72],
  ['street-centro-paitillaesquina','Paitilla · Edificio de esquina · Calle',346.24,-71.53,18.32,73.8,-10.69],
  ['street-centro-paitillaesquina-detail','Paitilla · Edificio de esquina · Fachada',346.24,-71.53,13.17,31.8,-9.13],
  ['C2-paitillaorilla','Paitilla · Edificio de cuatro pisos',290.98,-27.31,103,-49,36.5,7.36],
  ['street-centro-paitillaorilla','Paitilla · Edificio de cuatro pisos · Calle',291.67,1.73,20.73,-7.75,-14.22],
  ['street-centro-paitillaorilla-detail','Paitilla · Edificio de cuatro pisos · Fachada',281.18,-21.1,22.1,-52,-13.1],
  ['C2-oceanveintisiete','P.H. Ocean 27',1992.96,397.07,68,-40.5,38.2,8.8],
  ['street-centro-oceanveintisiete','P.H. Ocean 27 · Calle',1976.82,396.85,26.02,-53.06,-15.13],
  ['street-centro-oceanveintisiete-detail','P.H. Ocean 27 · Fachada',1976.82,396.85,17.14,-112,-18.7],
  ['C1-decapolis','Decapolis Hotel Panama City',328,-822,190,32,24,52],
  ['street-centro-decapolis','Decapolis Hotel Panama City · Calle',323,-827,95,51,-25],
  ['street-centro-decapolis-detail','Decapolis Hotel Panama City · Fachada',336,-810,46,72,-10],
  ['C1-goldentower','Hotel Las Américas Golden Tower Panamá',334,-866,178,171,24,49],
  ['street-centro-goldentower','Hotel Las Américas Golden Tower Panamá · Calle',332,-866,96,174,-26],
  ['street-centro-goldentower-detail','Hotel Las Américas Golden Tower Panamá · Fachada',326,-874,30,-151,-17],
  ['C2-ffbella','F&F Tower',176,-1423,366,56,18,139],
  ['street-centro-ffbella','F&F Tower · Calle',176,-1423,103,-137,-34],
  ['street-centro-ffbella-detail','F&F Tower · Fachada',165,-1441,25,-165,-7],
  ['C1-plazapaitilla','Plaza Paitilla',479,-795,157,-31,25,32],
  ['street-centro-plazapaitilla','Plaza Paitilla · Calle',474,-786,71,-42,-24],
  ['street-centro-plazapaitilla-detail','Plaza Paitilla · Fachada',441,-788,22,-132,-15],
  ['C1-paitillanorte','Plaza Paitilla · edificio norte',451,-856,106,-119,27,24],
  ['street-centro-paitillanorte','Plaza Paitilla · edificio norte · Calle',450,-855,65,-157,-18],
  ['street-centro-paitillanorte-detail','Plaza Paitilla · edificio norte · Fachada',435,-859,18,-63,-16],
  ['C1-cintacanchas','Bella Vista · Parque junto a las canchas',-780,-423,322,34,52,4.4],
  ['street-cinta-canchas','Bella Vista · Canchas de baloncesto',-807.9,-446.5,17,174.3,-3.6],
  ['street-cinta-canchas-detail','Bella Vista · Senderos',-764.7,-379.2,37.95,-53.18,0.15],
  ['C1-cintamiramar','Miramar · Frente al mar',-491,-496,370,23,46,3.1],
  ['street-cinta-miramar','Miramar · Paseo',-335.1,-526.9,37.9,-86.48,0.08],
  ['street-cinta-miramar-detail','Miramar · Palmas y ciclovía',-506.9,-499.3,38,103.99,0.18],
  ['C1-cintamarbella','Marbella · Parque y pasarela',-106,-551,391,-23,47,3.8],
  ['street-cinta-marbella','Marbella · Ciclovía',-150.7,-512.5,38,83.32,0.2],
  ['street-cinta-marbella-detail','Marbella · Sobre la pasarela',-244.42,-546,40,175.87,2.4,10.73],
  ['C1-cintaplaza','Plaza de la Democracia · Vista de la costa',234,-457,211,-36,67,3.5],
  ['street-cinta-plaza','Plaza de la Democracia · Fuentes',248.2,-436.54,13,-98,-1.45],
  ['street-cinta-plaza-detail','Plaza de la Democracia · Anfiteatro',269.5,-445.2,18,-55,-5.75],
  ['C1-clubdeyates','Club de Yates y Pesca · Desde la bahía',-764,-146,613,28,49,0.6],
  ['street-cinta-yates','Club de Yates y Pesca · Pantalanes',-818,-161,35,31,0.65,0.95],
  ['street-cinta-yates-detail','Club de Yates y Pesca · Lanchas',-901,-44,36,85,0.4,1.055],
  ['C1-yates-miramar','Muelle de Miramar · Club de Yates y Pesca',-577,-275,161,-151,38,0.36],
  ['C1-puertofiscal','Puerto Fiscal y Mercado de Mariscos',-1739,1258,378,108,43,1.88],
  ['street-cinta-puerto','Puerto Fiscal · Muelle',-1738,1253,44,38,-1.47,0.97],
  ['street-cinta-puerto-detail','Mercado de Mariscos · Entrada',-1945,1218,42,-148,-7.25],
  ['C1-puerto-lanchas','Puerto Fiscal · Lanchas',-1723,1255,128,24,32,0.5],
  ['sky-centro-infante','Hospital del Niño · Obra desde arriba',-1243,-60,213,23,26,30],
  ['street-centro-infante','Hospital del Niño · Obra desde la calle',-1226,-44,136,52,-13.5],
  ['sky-centro-outlets','Megapolis Outlets · Desde arriba',251,-705,344,-31,38,17],
  ['street-centro-outlets','Megapolis Outlets · Desde la calle',270,-649,51,-21,-11.6],
  ['sky-centro-financial','Tower Financial Center · Desde arriba',-427,-1169,322,-49,44,101],
  ['street-centro-financial','Tower Financial Center · Desde la calle',-427,-1169,68,24,-19],
  ['sky-centro-skypoint','P.H. Sky Point Towers · Desde arriba',169,-6274,265,-25,46,120],
  ['street-centro-skypoint','P.H. Sky Point Towers · Desde la calle',169,-6274,86,65,-16],
  ['sky-centro-regent','P.H. The Regent · Desde arriba',4676,-4439,324,26,40,84],
  ['street-centro-regent','P.H. The Regent · Desde la calle',4676,-4439,108,18,-17],
  ['sky-centro-marriott','JW Marriott Panama · Desde arriba',1431,-609,545,63,32,141],
  ['sky-centro-fenacota','Fenacota · Desde arriba',-1506,-2128,112,100,55,32],
  ['sky-centro-roque','P.H. San Roque · Desde arriba',1052,-4044,227,26,49,85],
  ['sky-centro-milenio','P.H. Millennials Torre 100 · Desde arriba',3657,-6194,256,39,50,83],
  ['sky-balboa','Avenida Balboa · YOO',-385,-716,448,-10,9,131],
  ['street-balboa','Balboa · frontage',-385,-716,110,38,-8],
  ['sky-calle50','Calle 50 · Obarrio',364,-1556,370,110,21,92],
  ['street-calle50','Calle 50 · Global Bank',364,-1556,116,-71,-8],
  ['sky-coco','Coco del Mar · shoreline',2482,-2485,432,49,16,74],
  ['street-coco','Coco del Mar · Le Mare',2429,-2481,116,-38,-8],
  ['sky-paitilla','Punta Paitilla · bay',272,-131,489,26,14,124],
  ['sky-point','Punta Paitilla · The Point',238,-126,510,-51,12,127],
  ['sky-point-top','The Point · Crown',237,-126,149,-74,21,239],
  ['street-point','The Point · Approach',244,-138,58,136,-6],
  ['street-paitilla','Paitilla · Punta Roca',260,-142,37,146,-7],
  ['sky-ocean','Costa del Este · Ocean Two',6134,-4472,486,-12,11,122],
  ['sky-ocean-top','Ocean Two · Setbacks',6134,-4472,128,-22,18,225],
  ['street-ocean','Ocean Two · Entrance',6136,-4463,54,16,-5],
  ['sky-costa','Costa del Este · Vitri',6197,-4487,514,16,11,150],
  ['street-costa','Costa del Este · frontage',6197,-4487,117,80,-8],
  ['sky-podium','Santa María · Terrace',8358,-6615,88,57,7,15],
  ['sky-santa','Santa María · east',8331,-6617,442,51,19,93],
  ['street-santa','Santa María · podium',8331,-6617,116,55,-8],
  ['sky-rivage','Balboa · Rivage',-1489,311,428,35,13,123],
  ['street-rivage','Rivage · frontage',-1489,311,87,54,-8],
  ['sky-white','Balboa · White Tower',-1044,-371,392,26,12,115],
  ['street-white','White Tower · frontage',-1019,-364,59,46,-6],
  ['sky-steps','Balboa · stepped block',-973,-1017,173,20,46,33],
  ['sky-coco-block','Coco del Mar · paired roofs',2212,-2732,168,-4,46,32],
  ['sky-costa-block','Costa del Este · setbacks',4943,-4394,174,129,48,28],
  ['sky-terraces','Calle 50 area · stepped block',-229,-2269,152,-20,52,25],
  ['sky-century','Century Tower',-1386,-3681,245,51,23,74],
  ['sky-hills','Pacific Hills',-1653,-3721,383,4,22,87],
  ['sky-condado','Condado Gardens',-676,-6293,344,24,19,102],
  ['sky-north','North · paired blocks',-765,-7227,481,82,37,86],
  ['sky-lefevre','Lefevre 75',2667,-5098,263,74,22,69],
  ['sky-alba','Torres de Alba',-983,-1632,288,14,27,68],
  ['sky-vivendi','Vivendi Green',-1203,-2840,316,-39,24,85],
  ['sky-sabana','Sabana Tower',1193,-4210,261,94,32,70],
  ...areaViews
]
const avenueViews=[
  ['C1-cinta-calidonia','Cinta Costera · Calidonia',-1241,224,548,54,61,4],
  ['C1-cintanorte','Calidonia · Canchas del norte',-934.62,-209.65,133,54,51,3],
  ['street-cinta-cancha','Canchas · Paseo peatonal',-934.62,-209.65,19.85,61,-0.8],
  ['C1-cinta-monumento','Monumento a Vasco Núñez de Balboa',-1209.19,130.35,46,64,20,7.5],
  ['street-cinta-balboa','Balboa · Plaza',-1209.19,130.35,22,55,-8.8],
  ['C1-cinta-fuente','Fuente Anayansi · Parque',-1294.42,304.27,85,33,45,4],
  ['street-cinta-fuente','Fuente Anayansi · Estanque',-1294.42,304.27,15.4,95,-1],
  ['C1-cintapaseo','Cinta Costera · Pasarela',-1484.35,466.06,172,142,36,8],
  ['street-cinta-paseo','Paseo de la bahía',-1470.76,534.16,29.1,-35,1.4],
  ['C1-cintasur','Centro Atheyna Bylon · Canchas',-1651,908,228,92,53,5],
  ['C1-cinta-atheyna','Centro de Entrenamiento Atheyna Bylon',-1618.52,812.89,141,113,33,6],
  ['C1-cinta-gazebo','Cinta Costera · Gazebo 1',-1755.2,988.87,41.5043,-45.89413,42.98893,3.7],
  ['street-cinta-gazebo','Gazebo 1 · Bancas y alero',-1755.2,988.87,16.95065,66.97451,0.29407],
  ['street-cinta-atheyna','Atheyna Bylon · Acceso sur',-1617.07,846.52,14.4913,-3.87792,-6.88033],
  ['C1-cinta-puente-sur','Cinta Costera · Pasarela sur',-1694,835,76.05919,-6.00901,41.10057,5],
  ['street-cinta-puente-sur','Pasarela sur · Sobre la avenida',-1690,839.33,25.981,-120.69098,4.50123],
  ['street-cinta-bajo-sur','Pasarela sur · Desde el andén',-1696.5,835,16.53098,-77.90035,-8.1622],
  ['C1-cintamirador','Mirador del Pacífico',-1514.93,1060.8,49,120,31,1.2],
  ['street-cinta-mirador','Mirador · Bahía de Panamá',-1507.04,1066.73,13.4,-118.5,3.7],
  ['C1-calidonia','Calidonia · Avenida Perú',-1913,175,333,13,61,22],
  ['C1-loteria','Lotería Nacional · Tower',-1875.05,205.28,220,89,32,54],
  ['street-loteria','Lotería Nacional · Calle 31',-1872,213.7,24,-43,-7.5],
  ['C1-archivo','Archivo Nacional · Calidonia',-1971,136.2,70,55,19,24],
  ['street-archivo','Archivo Nacional · Avenida Perú',-1963.736,140.342,29.25,60,-9.25],
  ['C1-urraca','Bella Vista · Parque Urracá',-882,-584,323,-9,67,9],
  ['C1-balboa','Avenida Balboa · Pasarela',-863.6475,-500.3425,107,-51,13,13.05],
  ['C1-ramp','Urracá · Park approach',-895,-522,42,42,8,8.7],
  ['C1-miramar','Torres Miramar · Bayfront',-737,-549,362,18,12,79],
  ['C1-miramar-entry','Miramar · Street entrance',-765,-550,58,-123,6,12],
  ['C1-calidonia-maranon','Calidonia · Marañón',-2042,1017,445,22,39,36],
  ['C1-espana','Palacio de España · La Exposición',-1855,52,56.932,140.4774,24.3792,23.5],
  ['street-espana','Palacio de España · Arcos',-1851,45,14.8119,151.6992,-4.5693],
  ['C1-gobernacion','Palacio Dr. Belisario Porras',-1798,-57,46.6824,-40.3141,22.0165,23.5],
  ['street-gobernacion','Gobernación · Galería',-1797,-57,26.7286,-29.4759,-8.7195],
  ['C1-artes','Antiguo Palacio de Arte',-1745,-28,40.9145,-30.6997,24.5508,23],
  ['street-artes','Palacio de Arte · Reloj',-1745,-27,25.0047,-30.2062,-9.7102],
  ['C1-porras','Parque Belisario Porras',-1802.15,11.94,186.6999,-37.7883,56.6748,18],
  ['street-porras','Parque Porras · Plaza',-1802.15,11.94,25.9472,-29.8854,-6.3224],
  ['C1-glorieta','Edificio circular · La Exposición',-1771.1,-42.4,25.9653,-29.3297,31.0178,19.62],
  ['street-glorieta','Cubierta de tejas · La Exposición',-1771.1,-42.4,16.4373,-28.7497,-2.2454],
  ['C1-marina','Marina Terraces · Calle 42',-1066.2,-415,100.5527,143.1728,57.7071,58],
  ['street-marina','Marina Terraces · Acceso',-1062.1,-427.45,19.0266,160.8337,-12.4395],
  ['C1-nuovo','Nuovo · Calle 42',-1121,-422,161.1087,-153.4349,56.2776,63],
  ['street-nuovo','Nuovo · Entrada',-1116.52,-437.27,18.751,165.6979,-12.6329],
  ['C1-aquazul','Aquazul · Calle 42',-1166.5,-429,102.7582,-136.8012,56.8159,43],
  ['street-aquazul','Aquazul · Esquina',-1164.95,-447.27,23.3303,-169.8971,-8.2656],
  ['C1-vista','Vista Balboa · Calle 40 Este',-1207,-232,162.071,-163.6731,50.4678,56],
  ['street-vista','Vista Balboa · Entrada',-1202,-245,17.4674,151.9275,-13.2843],
  ['C1-southbeach','South Beach · Calle 39 Este',-1234,-160,134.0373,-163.0339,62.5996,51],
  ['street-southbeach','South Beach · Acceso',-1229.6,-173.5,21.831,150.1885,-12.4019],
  ['C1-balboabay','Balboa Bay · Calle 40 Este',-1318,-293,145,133.6028,53.1301,55],
  ['street-balboabay','Balboa Bay · Pórtico',-1318,-309,20.1745,149.5345,-12.1437],
  ['C1-alexa','Alexa · Calle 39 Este',-1341,-223,99.4082,120.7841,56.6097,36],
  ['street-alexa','Alexa · Fachada',-1334.8,-234,18.7389,151.1892,-12.977],
  ['C1-bonanza','Bonanza Plaza · Calle 41',-1409,-432,83.3847,119.6384,36.8435,47],
  ['street-bonanza','Bonanza Plaza · Acceso',-1401,-445,14.1135,149.7436,-10.1535],
  ['C1-habana','Torre Habana · Avenida Cuba',-1498,-457,83.3906,6.2419,39.4617,43],
  ['street-habana','Torre Habana · Entrada',-1484.4,-447.3,15.8365,61.4195,-15.5146],
  ['C1-tarraco','Tarraco · Calidonia',-1529,-415,79.5864,68.8952,39.8525,38],
  ['street-tarraco','Tarraco · Pórtico',-1528.2,-406.9,6.9813,29.5388,-8.9459],
  ['C1-americana','Escuela Americana · Calle 41',-1370,-418,52.9528,147.7244,31.9226,23],
  ['street-americana','Escuela Americana · Fachada',-1371,-429.3,9.9661,151.1134,-4.4312],
  ['C1-hatillo','Edificio Hatillo · Alcaldía',-1605,-99,140.9752,-100.1093,21.6453,34],
  ['street-hatillo','Edificio Hatillo · Avenida Cuba',-1622,-109,58.1016,-118.951,-22.4141],
  ['C1-gorgas','Facultad Gorgas · Calle 35',-1598,-22,66.0076,37.5686,41.8044,22],
  ['street-gorgas','Facultad Gorgas · Entrada',-1584,-15.5,13.1828,59.4208,-14.2545],
  ['C1-latino','Hotel Latino · Calle 36',-1643,-188,63.7103,-15.4612,40.0562,25],
  ['street-latino','Hotel Latino · Portal',-1651.6,-176.8,13.5333,-28.4742,-7.2931],
  ['C1-cristorey','Iglesia Cristo Rey · Cubiertas',-1474.3,-117.5,75.3202,-132.9682,32.0775,18],
  ['street-cristorey','Cristo Rey · Avenida Justo Arosemena',-1485.2,-133.3,24.5086,-120.5792,-20.218],
  ['street-cristorey-detail','Cristo Rey · Portada',-1487.8,-129.5,9.0393,-120.2564,-22.7596],
  ['C1-escuela','Escuela Latinoamericana · Vista aérea',-1514.8,-147.5,37.8852,50.4224,31.8644,14],
  ['street-escuela','Escuela Latinoamericana · Avenida',-1511,-146,16.8286,57.2648,-8.5089],
  ['street-escuela-detail','Escuela Latinoamericana · Celosía',-1515.9,-137.94,12.5641,61.4116,-8.8825],
  ['C1-referencia','Laboratorio Central · Vista aérea',-1478.6,-51.5,48.514,142.6137,29.6501,16],
  ['street-referencia','Laboratorio Central · Calle 36',-1476,-55,13.7636,153.4349,-12.8969],
  ['street-referencia-detail','Laboratorio Central · Parasoles',-1473,-54,14.1595,126.0274,-16.1394],
  ['C1-esquina','Junto a Cristo Rey · Dos cubiertas',-1490,-91,48.0208,-9.6888,29.9857,15],
  ['street-esquina','Junto a Cristo Rey · Calle 36',-1487,-82,11.4152,-15.2551,-2.7818],
  ['street-esquina-detail','Junto a Cristo Rey · Esquina',-1506,-100,13.212,-98.7462,-5.4202],
  ['C1-mundial','Torre Mundial · Cubierta en T',-1077,-296,94.6256,-143.1301,54.4623,28],
  ['street-mundial','Torre Mundial · Avenida Balboa',-1067,-290,40.5669,26.5651,-20.4384],
  ['street-mundial-detail','Torre Mundial · Entrada',-1061.5,-287,13.8508,68.1986,-13.5919],
  ['C1-supreme','Supreme Storage · Vista aérea',-1153,-287,89.8721,106.1645,36.9311,30],
  ['street-supreme','Supreme Storage · Calle 41',-1146,-287,41.3884,111.8014,-24.3851],
  ['street-supreme-detail','Supreme Storage · Accesos',-1141,-290,15.2856,47.7263,-13.4554],
  ['C1-anayansi','Condominio Anayansi · Vista aérea',-1242,-132,83.7496,58.0791,30.8929,25],
  ['street-anayansi','Condominio Anayansi · Avenida 5a Sur',-1236,-130,41.1681,52.5238,-23.3301],
  ['street-anayansi-detail','Condominio Anayansi · Balcones',-1235,-129,13.2556,71.5651,-17.3992],
  ['C1-bellavista','P.H. Bella Vista · Dos cubiertas',-1596,-717,121.3136,24.5377,33.5241,55],
  ['street-bellavista','P.H. Bella Vista · Torre',-1596,-720,69.1362,-15.9454,-18.6108],
  ['street-bellavista-detail','P.H. Bella Vista · Entrada',-1601,-704,18.4132,3.1798,-11.7446],
  ['C1-carmana','Condominio Carmana · Terraza',-1690,-517,92.3038,107.4472,37.3507,43],
  ['street-carmana','Condominio Carmana · Avenida Central',-1688,-517,48.027,92.4896,-16.5244],
  ['street-carmana-detail','Condominio Carmana · Pórtico',-1675,-504,18.525,63.4349,-15.0621],
  ['C1-connie','P.H. Connie · Vista aérea',-1706,-479,86.7756,56.7456,32.7945,37],
  ['street-connie','P.H. Connie · Avenida Central',-1704,-479,33.8351,28.1786,-20.1473],
  ['street-connie-detail','P.H. Connie · Galería',-1696,-477,18.0733,47.2906,-11.7938],
  ['C1-clinicabv','Clínica Bella Vista · Ala baja',-1590,-418,87.241,-73.706,39.0824,29],
  ['street-clinicabv','Clínica Bella Vista · Vista de esquina',-1594,-416,27.6479,-63.4349,-13.9474],
  ['street-clinicabv-detail','Clínica Bella Vista · Calle 39 Este',-1596,-406,20.7287,-53.1301,-15.2377],
  ['C1-integral','Centro Médico Integral · Vista aérea',-1457,-272,100.005,-11.8887,39.0478,28],
  ['street-integral','Centro Médico Integral · Justo Arosemena',-1456,-267,45.5288,23.0255,-17.3275],
  ['street-integral-detail','Centro Médico Integral · Entrada',-1446,-264,25.5457,73.7398,-11.8642],
  ['C1-nacional','Hospital Nacional · Vista aérea',-1502,-294,116.8289,-138.1798,29.2022,18],
  ['street-nacional','Hospital Nacional · Avenida Cuba',-1529,-312,23.2479,-94.9697,-6.7488],
  ['street-nacional-detail','Hospital Nacional · Marquesina',-1526,-311,16.5763,-115.0169,-3.0431],
  ['C1-maternidad','Hospital Maternidad · Vista aérea',-1437,95,100.6827,-168.8453,44.0474,21],
  ['street-maternidad','Hospital Maternidad · Calle 34 Este',-1438,93,44.6447,-60.9454,-22.713],
  ['street-maternidad-detail','Hospital Maternidad · Calle 35 Este',-1435,77,15.1864,143.1301,-8.986],
  ['C1-nino','Hospital del Niño · Dos alas',-1439,158,98.4327,-109.708,43.6956,14],
  ['street-nino','Hospital del Niño · Calle 34 Este',-1436,153,39.3602,-152.1027,-12.2033],
  ['street-nino-detail','Hospital del Niño · Entrada',-1440.55,138.12,16.5082,148.8041,-0.7358],
  ['C1-escuelapanama','Escuela Panamá · Vista aérea',-1522,239,91.1427,-62.354,38.711,11],
  ['street-escuelapanama','Escuela Panamá · Calle 33',-1524,245,33.1401,-88.2643,-4.9768],
  ['street-escuelapanama-detail','Escuela Panamá · Galería',-1526,244,18.5821,-29.3578,-8.9161],
  ['C1-innfiniti','Hotel Innfiniti · Vista aérea',-1619,237,91.4221,75.3432,42.701,36],
  ['street-innfiniti','Hotel Innfiniti · Calle 33',-1619,234,51.4314,88.7811,-23.9295],
  ['street-innfiniti-detail','Hotel Innfiniti · Entrada',-1613,225,17.7919,159.444,-16.1699],
  ['C1-dunas','Residencial Las Dunas · Vista aérea',-1592,198,83.9985,18.1048,31.8614,15],
  ['street-dunas','Residencial Las Dunas · Calle 33',-1600,212,26.5553,9.0903,-17.559],
  ['street-dunas-detail','Residencial Las Dunas · Acceso',-1602,210,15.7811,-31.6075,-14.7024],
  ['C1-cancun','Residencial Turístico Cancún · Vista aérea',-1602,195,84.0047,-62.4479,43.9388,14],
  ['street-cancun','Residencial Turístico Cancún · Calle 33',-1608,207,21.4402,-58.5704,-10.2958],
  ['street-cancun-detail','Residencial Turístico Cancún · Galería',-1607.5,201.5,13.0926,-25.56,-13.1833],
  ['C1-mexico','Residencial México · Vista aérea',-1590,165,84.0008,-142.2224,44.0741,16],
  ['street-mexico','Residencial México · Avenida Ecuador',-1590,165,37.7809,152.7447,-10.7206],
  ['street-mexico-detail','Residencial México · Acceso',-1591,163,22.0265,152.2415,-12.8962],
  ['C1-ecuadoroeste','Avenida Ecuador · Isleta oeste',-1563.35,148.515,83.0185,148.0693,40.5761,14],
  ['street-ecuadoroeste','Avenida Ecuador · Palmeras',-1554.45,153.52,18.6061,88.5097,-7.2765],
  ['street-ecuadoroeste-detail','Avenida Ecuador · Setos',-1554.45,153.52,23.7053,48.4236,-10.2539],
  ['C1-basilica','Basílica Don Bosco · Vista aérea',-1984,-91,103.9519,59.8399,34.581,28],
  ['street-basilica','Basílica Don Bosco · Fachada',-1972.5,-81.7,56.8104,63.9363,-8.2889],
  ['street-basilica-detail','Basílica Don Bosco · Portal',-1969,-85,20.6877,63.4349,-13.399],
  ['C1-central34','Edificio Central · Vista aérea',-1919,-80,87.8009,-146.1038,28.578,30],
  ['street-central34','Edificio Central · Avenida Central',-1918,-80,37.5846,-149.3003,-8.0358],
  ['street-central34-detail','Edificio Central · Galería',-1924,-79,24.934,-34.992,-11.7321],
  ['C1-granja','Edificio La Granja · Vista aérea',-1963,-141,97.1648,176.8636,41.1989,27],
  ['street-granja','Edificio La Granja · Avenida Central',-1944,-132,31.7796,114.9048,-13.736],
  ['street-granja-detail','Edificio La Granja · Entrada',-1942,-128,17.6757,59.0362,-8.2489],
  ['C1-saloon','Edificio Saloon · Vista aérea',-1930,-40,87.5157,-158.9625,37.2724,29],
  ['street-saloon','Edificio Saloon · Calle Basílica',-1934,-42,33.0358,-106.1892,-12.2794],
  ['street-saloon-detail','Edificio Saloon · Detalle',-1925,-49,13.2294,-175.6013,-9.7483],
  ['C1-bac','Torre BAC · Vista aérea',-963.316,-480.694,196,18,32,69.63],
  ['street-bac','Torre BAC · Avenida Balboa',-948.033,-465.917,33.4621,72.4022,-17],
  ['street-bac-detail','Torre BAC · Autocajero',-948.033,-465.917,13.0841,51.4022,-6.5],
  ['C1-rocamar','P.H. Roca Mar · Vista aérea',-1028.644,-452.181,142,26,36,52.16],
  ['street-rocamar','P.H. Roca Mar · Desde la calle',-1031.036,-438.327,33.4621,11.0579,-17],
  ['street-rocamar-detail','P.H. Roca Mar · Acceso',-1031.036,-438.327,13.0841,-9.9421,-6.5],
  ['C1-colores','PH Colores de Bella Vista · Vista aérea',-1050.065,-510.744,235,148,38,83.02],
  ['street-colores','PH Colores de Bella Vista · Desde la calle',-1047.83,-519.558,33.4621,120.1985,-17],
  ['street-colores-detail','PH Colores de Bella Vista · Acceso',-1047.83,-519.558,13.0841,171.1985,-6.5],
  ['C1-green43','PH 43 Green View · Vista aérea',-1101.462,-470.248,194,-104,49,69.67],
  ['street-green43','PH 43 Green View · Desde la calle',-1105.152,-460.855,33.4621,25.7247,-17],
  ['street-green43-detail','PH 43 Green View · Acceso',-1105.152,-460.855,13.0841,-8.2753,-6.5],
  ['C1-belle43','PH Belle View · Vista aérea',-1122.646,-511.463,176,195,47,65.19],
  ['street-belle43','PH Belle View · Desde la calle',-1117.317,-534.079,33.4621,-167.6585,-17],
  ['street-belle43-detail','PH Belle View · Acceso',-1117.317,-534.079,13.0841,171.3415,-6.5],
  ['C1-vista42','P.H. Bella Vista · Calle 42 · Vista aérea',-1049.752,-317.585,93,81,41,24.64],
  ['street-vista42','P.H. Bella Vista · Calle 42 · Desde la calle',-1042.463,-313.731,32.8155,87.7959,-12.8],
  ['street-vista42-detail','P.H. Bella Vista · Calle 42 · Acceso',-1042.463,-313.731,13.0841,66.7959,-6.5],
  ['C1-meridien','Le Méridien Panama · Vista aérea',-588.159,-652.984,278,24,28,93.08],
  ['street-meridien','Le Méridien Panama · Desde la calle',-584.868,-640.495,33.4621,38.3333,-17],
  ['street-meridien-detail','Le Méridien Panama · Acceso',-570.77,-656.85,13.0841,69.5,-6.5],
  ['C1-vistamarina','Edificio Vista Marina · Vista aérea',-629.336,-644.416,278,-30,28,93.07],
  ['street-vistamarina','Edificio Vista Marina · Desde la calle',-626.212,-631.991,33.4621,37.4329,-17],
  ['street-vistamarina-detail','Edificio Vista Marina · Acceso',-626.212,-631.991,13.0841,16.4329,-6.5],
  ['C1-bicsa68','BICSA · Vista aérea',-315,-688,396,-12,17,133],
  ['street-bicsa68','BICSA · Desde la calle',-283.45,-653.5,55.5,35,-16.5],
  ['street-bicsa68-detail','BICSA · Acceso',-272.671,-649.237,17.6,19,-8],
  ['C1-princesa','Princesa y Condesa del Mar · Vista aérea',-452.31,-687.86,191,-12,28,65.09],
  ['street-princesa','Princesa y Condesa del Mar · Desde la calle',-450.826,-667.448,33.4621,38.6261,-17],
  ['street-princesa-detail','Princesa y Condesa del Mar · Acceso',-450.826,-667.448,13.0841,17.6261,-6.5],
  ['C1-villamar','PH Villa del Mar · Vista aérea',-535.126,-676.75,174,-24,38,60.04],
  ['street-villamar','PH Villa del Mar · Desde la calle',-530.554,-657.851,33.4621,39.5609,-17],
  ['street-villamar-detail','PH Villa del Mar · Acceso',-525.54,-659.06,16.2,27,-5.8],
  ['C1-contraloria','Contraloría General de la República · Vista aérea',-672.53,-635.75,107,44,38,39.47],
  ['street-contraloria','Contraloría General de la República · Desde la calle',-681.233,-624.562,33.4621,38.5404,-17],
  ['street-contraloria-detail','Contraloría General de la República · Acceso',-681.233,-624.562,13.0841,17.5404,-6.5],
  ['C1-davivienda','Torre Davivienda · Vista aérea',-496.534,-679.201,151,22,38,52.38],
  ['street-davivienda','Torre Davivienda · Desde la calle',-493.853,-667.061,33.4621,38.2822,-17],
  ['street-davivienda-detail','Torre Davivienda · Acceso',-493.853,-667.061,13.0841,17.2822,-6.5],
  ['C1-delfinesmar','PH Los Delfines · Mar · Vista aérea',-14.955,-650.781,329,22,28,106.74],
  ['street-delfinesmar','PH Los Delfines · Mar · Desde la calle',-21.824,-642.125,33.4621,-12.0834,-17],
  ['street-delfinesmar-detail','PH Los Delfines · Mar · Acceso',-21.824,-642.125,13.0841,-33.0834,-6.5],
  ['C1-gusromares','Edificio Gusromares · Vista aérea',-707.787,-641.703,66,124,49,23.53],
  ['street-gusromares','Edificio Gusromares · Desde la calle',-714.961,-630.666,32.8155,-9.4131,-12.8],
  ['street-gusromares-detail','Edificio Gusromares · Acceso',-714.961,-630.666,13.0841,-30.4131,-6.5],
  ['C1-waters','PH Waters on the Bay · Vista aérea',-338.459,-700.895,354,18,28,132.58],
  ['street-waters','PH Waters on the Bay · Desde la calle',-332.484,-675.731,33.4621,39.1794,-17],
  ['street-waters-detail','PH Waters on the Bay · Acceso',-332.484,-675.731,13.0841,18.1794,-6.5],
  ['C1-delfinesnorte','PH Los Delfines · Norte · Vista aérea',-15.562,-689.802,330,100,28,106.44],
  ['street-delfinesnorte','PH Los Delfines · Norte · Desde la calle',-6.074,-682.95,33.4621,79.8023,-17],
  ['street-delfinesnorte-detail','PH Los Delfines · Norte · Acceso',-6.074,-682.95,13.0841,58.8023,-6.5],
  ['C1-parqueurraca','P.H. Parque Urracá · Vista aérea',-793.632,-652.255,98,-81,54,23.07],
  ['street-parqueurraca','P.H. Parque Urracá · Desde la calle',-792.56,-641.314,32.8155,-2.7707,-12.8],
  ['street-parqueurraca-detail','P.H. Parque Urracá · Acceso',-792.56,-641.314,13.0841,-23.7707,-6.5],
  ['C1-parqueobalboa','Estacionamiento · Avenida Balboa',-1636,676,179.412,-48.0484,48.163,2.33],
  ['street-parqueobalboa','Estacionamiento · Pasillo',-1636,676,31.4436,-30.6507,3.5081],
  ['C1-crucebalboa','Cruce de Calidonia · Dos calzadas',-1759.77,831,96.0334,48.6972,39.3719,5.081],
  ['street-crucebalboa','Cruce de Calidonia · Pulsadores',-1759.77,831,14.799,-116.8957,5.826],
  ['C1-balboa32','Edificio Balboa 32 · Calidonia',-1554.6,351,42.0923,143.0081,26.8328,14],
  ['street-balboa32','Balboa 32 · Entrada',-1554.301,341.392,14.3421,137.2657,-9.4306],
  ['C1-casas32','Calle 32 Este · Dos edificios bajos',-1573,344.5,39.6314,154.9271,38.7384,10.2],
  ['street-casas32','Calle 32 Este · Dos portales',-1566.3,334.49,15.4315,152.354,-3.0798],
  ['C1-paseo32','Calle 32 Este · Paseo suroeste',-1560.83,334.81,32.1565,139.8124,37.42,6.46],
  ['street-paseo32','Calle 32 Este · Acera',-1557.6,336.96,19.8485,-119.2994,4.7465],
  ['C1-h2o','H2O on The Ocean · Avenida Balboa',-1583,444,219.4767,40.9825,15.0528,48],
  ['street-h2o','H2O · Acceso',-1569.23,452.74,26.3905,23.1293,-4.0587],
  ['C1-daniela','Edificio Daniela · Calle 31 Este',-1602.8,410,77.719,171.407,54.1558,10],
  ['street-daniela','Daniela · Entrada',-1596.6164,400.5968,12.4539,116.3481,-1.1709],
  ['C1-paseotreinta','Paseo Treinta · Esquina de Calle 31',-1554.35,433.86,47.886,54.6098,43.4299,6.08],
  ['street-paseotreinta','Paseo Treinta · Acera',-1563.8282,449.4144,20.0458,148.8207,3.8716],
  ['C1-bayview','P.H. Bay View · Avenida Haití',-2020,1050,214,21,19,48],
  ['street-bayview','Bay View · Acceso',-2035.9457,1033.3624,13.1713,-152.4276,-4.4851],
  ['C1-plazapacifico','P.H. Plaza del Pacífico',-1965.136,1014.057,105,-119,39,11.5],
  ['street-plazapacifico','Plaza del Pacífico · Acceso',-1986.779,993.844,24.1674,-119.2716,-15.75],
  ['C1-zonapaga','Zona Paga del Marañón',-2147.87,963.257,85,137,55,8.52],
  ['street-zonapaga','Marañón · Andén',-2149.372,959.417,24.1879,28.2762,0.4382],
  ['C1-calidonia-oeste','Calidonia · Calle 27 Este a Avenida Haití',-1784,820,425,62,36,53],
  ['C1-officecenter','Balboa Office Center · Calle 27 Este',-1732,691,248,29,22,69],
  ['street-officecenter','Balboa Office Center · Acceso',-1716.7491,699.3835,16.8078,106.0254,-6.1],
  ['C1-sands','The Sands · Avenida Haití',-1859,920,260,47,22,61],
  ['street-sands','The Sands · Galería',-1846.809,930.2324,20.1583,114.1014,-5.2],
  ['C1-balboaoeste','Avenida Balboa · Calidonia oeste',-1750.5229,783.7658,118,72,54,4.94],
  ['street-balboaoeste','Balboa · Calles 25 y 26 Este',-1746.2282,775.856,22.0537,-29.1361,4],
  ['C1-calidonia-sur','Calidonia · Avenida Ecuador',-1487,312,395,66,44,53],
  ['C1-destiny','Destiny Tower · Calidonia',-1432.632,250.499,313,77,18,94],
  ['street-destiny','Destiny · Entrada',-1423.02,260.254,17,77,-6.4],
  ['C1-boulevard','Café Boulevard Balboa',-1451.114,276.302,58,43,38,7.9],
  ['street-boulevard','Boulevard · Terraza',-1442.166,279.742,13.2,68,1.2],
  ['C1-element','P.H. Element · Calidonia',-1552.898,396.232,222,52,19,61],
  ['street-element','Element · Entrada',-1541.724,394.998,17.1,39,-5.2],
  ['C1-atalaya','Edificio Atalaya · Calidonia',-1524.216,368.165,87,78,22,25],
  ['street-atalaya','Atalaya · Entrada',-1524.465,377.592,13.6,81,-7.1],
  ['C1-balboasur','Balboa · Ecuador a Calle 31 Este',-1427.7749,280.273,88,48,48,6.61],
  ['street-balboasur','Balboa · Cerca de Calle 33',-1427.7749,280.273,16.08,-40.728,5.34],
  ['C1-ecuador','Avenida Ecuador · Calidonia',-1452.952,210.198,112,164,60,6.72],
  ['street-ecuador','Ecuador · Palmeras',-1452.835,209.939,26.602,35.442,-4.575],
  ['C1-yacht','P.H. Yacht Club',-1139,-194,359,93,14,92],
  ['C1-yacht-street','Yacht Club · Balboa',-1117,-183,82,69,12,17],
  ['C1-avenida','Avenida Balboa · Calidonia',-1126,-183,385,42,39,60],
  ['C1-skyres','Sky Residences · Calle 41',-1087,-252,279,81,13,86],
  ['street-skyres','Sky Residences · Entrada',-1084.663,-246.499,17.183,91.251,-11.25],
  ['C1-balboapoint','Balboa Point · Avenida Balboa',-1098,-224,89,41,18,20],
  ['street-balboapoint','Balboa Point · Galería',-1096.962,-224.734,16,61.354,-9],
  ['street-yacht','Yacht Club · Entrada',-1116.298,-182.596,15.2,60.963,-7.5],
  ['C1-torremar','Edificio Torre Miramar · Calidonia',-1134,-158,103,51,16,31],
  ['street-torremar','Torre Miramar · Entrada',-1130.888,-152.792,16.856,87.483,-10.5],
  ['C1-ensenada','La Ensenada · Calle 38',-1164,-88,192,79,18,53],
  ['street-ensenada','La Ensenada · Entrada',-1162.656,-82.417,15.965,93.878,-9.5],
  ['C1-acera','Avenida Balboa · Cruce',-1074.6,-202.5,95,111,54,6.58],
  ['street-acera','Acera · Parada Calle 39 Este',-1136.862,-117.458,13.2,63,-2.9],
  ['C1-cinta','Cinta Costera · Paitilla',241,-585,376,149,33,14],
  ['C1-italia','Cinta Costera · Turn',127,-562,134,35,20,7],
  ['C1-sur','Balboa · Sur link',411,-777,231,145,46,15],
  ['C3-rivera','Juan Rivera Reyes',-2484,-4450,198,143,39,36],
  ['C3-rivera-ramp','Camino de Cruces · Loop',-2553,-4463,224,32,49,35],
  ['C3-rivera-toll','Rivera · Toll gate',-2540,-4510,54,170,13,36],
  ['C3-pablo','Avenida Juan Pablo II',-2271,-2611,238,116,33,32],
  ['C3-pablo-ramp','Juan Pablo II · North ramps',-2340,-2917,264,98,45,31],
  ['C3-pablo-toll','Juan Pablo II · Toll gates',-2316,-2451,88,-159,19,34],
  ['S3-azucar','Pan de Azúcar · Line 1',1276,-7850,183,118,22,59],
  ['S3-steps','Pan de Azúcar · Crossing',1256.7,-7854,21,2,1,50.9],
  ['S3-below','Pan de Azúcar · Northbound',1282,-7861,54,-2,1,51],
  ['street-yoo','YOO Panamá · Desde la calle',-376.98,-672.65,35.16,27,-15],
  ['street-yoo-detail','YOO Panamá · Pórtico',-379.14,-676.84,13.76,2,-17.25],
  ['street-centro-infante-detail','Hospital del Niño · Vallado de obra',-1186.25,-27.38,26.9,72,-10.9],
  ['street-centro-outlets-detail','Megapolis Outlets · Aletas y celosía',275,-641,23,26,-21.3],
  ['C1-hilton','Hilton Panama · Fachada estimada',-303,-674,96,-4,26,24],
  ['street-centro-hilton','Hilton Panama · Avenida Balboa',-303.1,-661.55,42,-3,-19.8],
  ['street-centro-hilton-detail','Hilton Panama · Marquesina',-303.1,-661.55,15.6,-22,-7.2]
]
const pacoraViews=[
  ['E4-pacora','Panamericana · Río Pacora',26678.3,-14565.6,176,17,29,12],
  ['E4-path','Río Pacora · Footway',26680,-14560,75,113,5,13.2],
  ['E4-west','Río Pacora · West bank',26620,-14547,85,-65,14,12],
  ['E4-east','Río Pacora · East bank',26729,-14595,97,114,14,13],
  ['E4-senora','Panamericana · Río Señora',32262.25,-16965.88,103,146,29,24],
  ['E4-asphalt','Río Señora · Approach',32262.25,-16965.88,78,-65,6.5,25.5],
  ['E4-garzas','Las Garzas',29401,-16370,406,127,42],
  ['E4-cabobre','Calle San Martín · Río Cabobre',24980,-20150,139,60,29,42],
  ['E4-foot','Cerro Azul · Foothills',13771,-18722,575,132,41],
  ['E4-azul','Cerro Azul · Highlands',12322,-23644,810,171,34],
  ['E4-altos','Altos de Cerro Azul',13036,-27683,715,91,41]
]
const northViews=[
  ['N3-older','Transístmica · Chagres',-11696.58,-25921.8,284,109,28,32],
  ['N3-south','Transístmica · South bank',-11704,-25827,126,-176,9,34],
  ['N3-north','Transístmica · North bank',-11689,-26017,114,4.5,8,34],
  ['N3-road','Transístmica · Deck',-11697,-25922,95,175.5,1.4,34.3],
  ['N3-pair','Autopista · Twin decks',-14575,-24663,457,14,30,34],
  ['N3-panama','Autopista · Panamá bank',-14441,-24573,155,130,22,33],
  ['N3-colon','Autopista · Colón bank',-14716,-24743,153,-19,24,35],
  ['N3-viaduct','Autopista · Northbound',-14576,-24664,106,58.2,2,36],
  ['N2-river','Gonzalillo · Cinta Norteña',-334,-13327,87,-93,24,68],
  ['N4-calzada','Caimitillo · Calzada Larga',-3071,-21302,80,48,6,111],
  ['N4-shore','Alajuela · Southern shore',-5250,-25190,1240,54,42,73]
]
const transitViews=[
  ['S3-andes','Los Andes · Station',1253,-8779,215,-62,32,70],
  ['S3-bus','Los Andes · Zona Paga',1230,-8808,115,-109,18,64],
  ['S3-avenue','Los Andes · Transístmica',1270,-8741,96,31,2,61],
  ['S4-lucre','Villa Lucre · Station',4251,-7431,210,29,33,25],
  ['S4-entry','Villa Lucre · Access',4281,-7410,76,41,12,18],
  ['S4-avenue','Villa Lucre · Domingo Díaz',4250,-7416,114,-58.5,2,17],
  ['S2-ridge','Samaria · Stair network',2800,-8840,740,16,57],
  ['S2-climb','Samaria · Hillside steps',3345,-8895,42,53,17],
  ['S2-path','Samaria · Footpaths',2712,-8701,123,-37,34]
]
const westViews=[
  ['C2-megapolis','Megapolis · Tower',247,-824,492,20,13,109],
  ['C2-grid','Megapolis · Crown',247,-824,236,-154,21,207],
  ['C2-link','Megapolis · Walkway',234,-797,80,91,3.5,11.5],
  ['C3-dorado','El Dorado · Mall',-1701,-4296,478,110,49,50],
  ['C3-entry','El Dorado · Entrance',-1589,-4318,91,104,7,51],
  ['C3-west','El Dorado · West arcade',-1793,-4317,86,-75,36,54],
  ['C2-cut','Corredor Sur · Paitilla',489,-1123,543,32,52,12],
  ['C2-west','Sur · West mouth',433,-1176,94,-69,6,6.8],
  ['C2-east','Sur · East mouth',614,-1110,95,61.4,3,8.25],
  ['C2-tube','Sur · Tunnel',568,-1124,85,-118.6,0,8.8],
  ['C2-israel','Avenida Israel',451,-1170,177,162,32,13.5],
  ['C2-balboa','Balboa · Sur viaduct',376,-925,265,137,33,11],
  ['C3-amistad','Norte · La Amistad',-2340,-3960,370,47,36,36],
  ['C3-under','La Amistad · Underpass',-2337,-3965,83,-76,1.2,33.6],
  ['C3-toll','El Dorado · Ramps',-2390,-3851,227,13,36,40],
]
const eastViews=[
  ['E2-close','Don Bosco · Station',10955,-10298,179,12,21],
  ['E2-steps','Don Bosco · Access',10914,-10265,113,-95,18],
  ['E2-line','Don Bosco · Line 2',10954,-10292,421,40,21],
  ['E2-below','Don Bosco · Roundabout',11240,-10410,167,-157,25],
  ['E2-turn','Domingo Díaz · Crossing',12770,-11003,427,32,40],
  ['E3-ramal','Airport branch · ITSE',13314,-10989,313,-38,28],
  ['E3-rail','Airport · Metro',14292,-10614,395,-54,25],
  ['E3-sur','Corredor Sur · Airport exit',12965,-9380,564,133,42],
  ['E3-circle','Calle Aeropuerto',13407,-9860,296,-53,31],
  ['E3-t1','Tocumen · Terminal 1',14610,-10849,928,65,44],
  ['E3-doors','T1 · Departures',14562,-10708,155,-118,12],
  ['E3-link','T1 · T2 link',14391,-10551,264,92,36],
  ['E3-campus','Tocumen · Both terminals',14490,-10582,1570,-91,50],
  ['E3-dec','24 de Diciembre · Station',16389,-14752,203,34,24],
  ['E3-stairs','24 de Diciembre · Access',16439,-14730,118,68,12],
  ['E3-pan','Panamericana · Line 2',16518,-14744,552,-31,32],
  ['E3-town','24 de Diciembre · District',17288,-14236,1250,-15,44]
]
const fieldViews = [
  ...tour,...skylineViews,...avenueViews,...pacoraViews,...northViews,...transitViews,...westViews,...eastViews,...crossingViews,
  ['C1-alturas','Calidonia · Manzanas',-2100,440,798,139,44,15],
  ['C1-medallon','Calidonia · Medallón',-1955,-518,112,31,31,12],
  ['street-centro-medallon','Medallón · Galería',-1956,-519,43.76,27.49,-8],
  ['street-centro-medallon-detail','Medallón · Esquina',-1959,-523,47.11,-48.47,-7],
  ['street-centro-calidonia-color','Calidonia · Esquina verde',-2168,731,37.35,-57.17,-9],
  ['street-centro-calidonia-aleros','Calidonia · Aleros',-1920,-430,27.33,55.71,-13],
  ['C2-trama','Bella Vista · Trama urbana',-600,-2020,744,-48,38,34],
  ['street-centro-mariadelcarmen','El Cangrejo · Balcones',-467,-2641,28.54,-55.18,-11],
  ['street-centro-comercios','El Cangrejo · Locales',-497,-2067,49.96,14.04,-8],
  ['street-centro-calidonia-aleros-oeste','Calidonia · Aleros al oeste',-1915,-424,33.43,54.87,-9],
  ['C2-mariadelcarmen','El Cangrejo · P.H. María del Carmen',-467,-2641,113,-34,31,30],
  ['street-centro-mariadelcarmen-detail','El Cangrejo · Retorno de los balcones',-466,-2641,17.78,-20.56,-16],
  ['C2-francisco-oeste','San Francisco · Desde Paitilla',738,-656,1050,-148,42,45],
  ['C2-alamar','Paitilla · Torre Alamar',771,-649,135,79,36,22],
  ['street-centro-alamar','Torre Alamar · Desde el parque',771,-649,46.15,39.57,-16],
  ['street-centro-alamar-detail','Torre Alamar · Galerías',779,-649,28.19,97.39,-15],
  ['C2-saboga','Paitilla · Saboga y El Emperador',596,-283,141,-127,63,38],
  ['street-centro-saboga','Saboga · Entrada',590,-270,40.97,-127.17,-16],
  ['street-centro-saboga-detail','El Emperador · Pilotes',607,-294,44.01,-118.31,-14],
  ['C2-pacific-center','Punta Pacífica · Pacific Center',913,-906,197,-144,42,23],
  ['street-centro-pacific-center','Pacific Center · Fachada sur',884,-874,44.66,55.95,-12],
  ['street-centro-pacific-center-detail','Pacific Center · Aletas',884,-874,31.39,32.62,-19],
  ['C2-multiplaza','San Francisco · Multiplaza',991,-1701,540,-116,43,18],
  ['street-centro-multiplaza','Multiplaza · Fachada oeste',900,-1771,52.33,-72.78,-5],
  ['street-centro-multiplaza-detail','Multiplaza · Celosía',922,-1720,62.71,-63.96,-4],
  ['C2-boca','Boca la Caja · Cubiertas',1550,-1541,230,25,44,12],
  ['street-centro-boca','Boca la Caja · Calle',1499,-1467,22.78,78.57,-6],
  ['street-centro-boca-detail','Boca la Caja · Accesos',1633,-1683,14.38,-130.97,-6],
  ['C2-vistamar','Paitilla · Bal Harbour',596,-792,188,3,42,10],
  ['street-centro-bal-harbour','Bal Harbour · Acceso',602,-788,34.1,1.68,-4],
  ['street-centro-cityplaza','San Francisco · City Plaza',389,-2650,30.53,46.33,-5],
  ['C2-dupont','Punta Pacífica · Dupont',1409,-1162,281,-144,29,66],
  ['street-centro-dupont','Punta Pacífica · Dúo',1409,-1166,63.61,-172.15,-23],
  ['C2-corredor','Vía Israel · Paso elevado',196,-653,212,-105,42,12],
  ['street-centro-viaducto','Vía Israel · Bajo el viaducto',136,-607,26.42,80.18,-3],
  ['C2-torres-sur','Paitilla · Litoral',553,-392,430,-8,21,49],
  ['C2-baleares','Baleares · Coco del Mar',2717.88,-3652.92,137,249,14,49],
  ['street-centro-baleares','Baleares · Cincuentenario',2717.88,-3652.92,81.4,-48.22,-23],
  ['street-centro-baleares-detail','Baleares · Acceso',2717.88,-3652.92,31.01,-131.27,-11],
  ['C2-coco-bay','Coco Bay · Coco del Mar',2691.74,-3604.01,142,218,14,47],
  ['street-centro-coco-bay','Coco Bay · Cincuentenario',2691.74,-3604.01,65.39,-61.19,-23],
  ['street-centro-coco-bay-detail','Coco Bay · Acceso',2691.74,-3604.01,36.39,-86.69,-17],
  ['C2-icon-tower','Icon Tower · Coco del Mar',2663.43,-3532.92,210,219,18,75],
  ['street-centro-icon-tower','Icon Tower · Cincuentenario',2663.43,-3532.92,71.33,-64.84,-23],
  ['street-centro-icon-tower-detail','Icon Tower · Acceso',2663.43,-3532.92,47.18,-101.55,-16],
  ['C2-dalmare','DalMare · Coco del Mar',2568.15,-3368.65,167,222,12,55],
  ['street-centro-dalmare','DalMare · Cincuentenario',2568.15,-3368.65,76.01,-48.19,-23],
  ['street-centro-dalmare-detail','DalMare · Acceso',2568.15,-3368.65,35.51,-118.47,-15],
  ['C2-victory-sport','Victory Sport · Coco del Mar',2476.26,-3323.49,171,44,21,59],
  ['street-centro-victory-sport','Victory Sport · Cincuentenario',2476.26,-3323.49,125.48,-7.59,-23],
  ['street-centro-victory-sport-detail','Victory Sport · Acceso',2476.26,-3323.49,43.92,72.96,-14],
  ['C2-puntarenas','Puntarenas · Coco del Mar',2505.66,-3232.62,175,258,15,70],
  ['street-centro-puntarenas','Puntarenas · Cincuentenario',2505.66,-3232.62,86.83,-51.62,-23],
  ['street-centro-puntarenas-detail','Puntarenas · Acceso',2505.66,-3232.62,36.47,-107.63,-20],
  ['C2-a19','A19 Cincuentenario · Coco del Mar',2397.06,-3160.06,68,46,27,6],
  ['street-centro-a19','A19 Cincuentenario · Cincuentenario',2397.06,-3160.06,38.57,34.69,-3],
  ['street-centro-a19-detail','A19 Cincuentenario · Acceso',2397.06,-3160.06,34.53,73.02,-4],
  ['C2-riviera','Riviera del Golf · Coco del Mar',2433.63,-3075.29,151,256,12,50],
  ['street-centro-riviera','Riviera del Golf · Cincuentenario',2433.63,-3075.29,108.98,-51.61,-23],
  ['street-centro-riviera-detail','Riviera del Golf · Acceso',2433.63,-3075.29,44.19,-116.44,-18],
  ['C2-vision-tower','Vision Tower · Coco del Mar',2377.4,-2969.5,161,269,14,56],
  ['street-centro-vision-tower','Vision Tower · Cincuentenario',2377.4,-2969.5,43.74,-137.11,-23],
  ['street-centro-vision-tower-detail','Vision Tower · Acceso',2377.4,-2969.5,37.22,-103.5,-12],
  ['C2-coco-place','Coco Place · Coco del Mar',2293.1,-2945.41,88,43,15,33],
  ['street-centro-coco-place','Coco Place · Cincuentenario',2293.1,-2945.41,80.43,138.66,-23],
  ['street-centro-coco-place-detail','Coco Place · Acceso',2293.1,-2945.41,37.71,84.57,-17],
  ['C2-quartier','Boutique Quartier · Coco del Mar',2333.15,-2839.59,205,291,12,67],
  ['street-centro-quartier','Boutique Quartier · Cincuentenario',2333.15,-2839.59,97.94,-23.64,-23],
  ['street-centro-quartier-detail','Boutique Quartier · Acceso',2333.15,-2839.59,55.52,-99.34,-21],
  ['C2-panorama','Panorama · Coco del Mar',2369.16,-2825.66,205,315,14,77],
  ['street-centro-panorama','Panorama · Cincuentenario',2369.16,-2825.66,110.5,-46,-23],
  ['street-centro-panorama-detail','Panorama · Acceso',2369.16,-2825.66,92.28,-66.87,-17],
  ['C2-dovle-cincuentenario','Dovle Cincuentenario · Coco del Mar',2588.11,-3531.63,117,34,20,38],
  ['street-centro-dovle-cincuentenario','Dovle Cincuentenario · Cincuentenario',2588.11,-3531.63,51.48,117.16,-27],
  ['street-centro-dovle-cincuentenario-detail','Dovle Cincuentenario · Acceso',2588.11,-3531.63,32.83,29.64,-19],
  ['C2-next','Next · construction · Coco del Mar',2435.28,-3228.67,145,39,18,47],
  ['street-centro-next','Next · construction · Cincuentenario',2435.28,-3228.67,73.13,124.71,-24],
  ['street-centro-next-detail','Next · construction · Acceso',2435.28,-3228.67,40.51,78.8,-13],
  ['C2-victory-wellness','Victory Wellness · Coco del Mar',2416.15,-3193.97,160,45,15,54],
  ['street-centro-victory-wellness','Victory Wellness · Cincuentenario',2416.15,-3193.97,71.31,2.47,-23],
  ['street-centro-victory-wellness-detail','Victory Wellness · Acceso',2416.15,-3193.97,40.02,49.93,-19],
  ['C2-vita','PH Vita · Coco del Mar',2358.55,-2938.64,157,239,17,54],
  ['street-centro-vita','PH Vita · Cincuentenario',2358.55,-2938.64,51.32,-158.65,-25],
  ['street-centro-vita-detail','PH Vita · Acceso',2358.55,-2938.64,35.83,-112.95,-17],
  ['C2-dovle-selva','Dovle Selva · site · Coco del Mar',2512.63,-2842.62,77,247,38,6],
  ['street-centro-dovle-selva','Dovle Selva · site · Calle 79 Este',2512.63,-2842.62,39.43,-37.5,-1],
  ['street-centro-dovle-selva-detail','Dovle Selva · site · Acceso',2512.63,-2842.62,28.23,-51.94,-3],
  ['E1-pearl-este','Pearl · Costa del Este',5940,-4448,374,334,16,125],
  ['street-centro-pearl-este','Pearl · Calle',5940,-4448,73.93,62.68,-24],
  ['street-centro-pearl-este-detail','Pearl · Fachada',5940,-4448,46.83,-8.09,-24],
  ['E1-paseo-blue','Paseo del Mar · ala azul · Costa del Este',5912.02,-4435.04,77,356,21,20],
  ['street-centro-paseo-blue','Paseo del Mar · ala azul · Calle',5912.02,-4435.04,37.99,36.76,-15],
  ['street-centro-paseo-blue-detail','Paseo del Mar · ala azul · Fachada',5912.02,-4435.04,52.11,51.47,-17],
  ['E1-torre-zeus','Torre Zeus · Costa del Este',5986.2,-4471.04,205,32,17,70],
  ['street-centro-torre-zeus','Torre Zeus · Calle',5987,-4481,86.4,42.99,-21],
  ['street-centro-torre-zeus-detail','Torre Zeus · Fachada',5993,-4460,41.02,10.18,-15],
  ['E1-paseo-frames','Paseo del Mar · 50 pisos · Costa del Este',6277.14,-4505.08,245,334,13,91],
  ['street-centro-paseo-frames','Paseo del Mar · 50 pisos · Calle',6277,-4505,98.24,-51.74,-23],
  ['street-centro-paseo-frames-detail','Paseo del Mar · 50 pisos · Fachada',6277.14,-4505.08,64.08,-12.01,-23],
  ['E1-paseo-gallery','Paseo del Mar · 40 pisos · Costa del Este',6335.46,-4519.09,201,34,15,74],
  ['street-centro-paseo-gallery','Paseo del Mar · 40 pisos · Calle',6330,-4514,65.03,36.1,-24],
  ['street-centro-paseo-gallery-detail','Paseo del Mar · 40 pisos · Fachada',6337,-4509,50.03,-7.43,-22],
  ['E1-greenbay','PH Greenbay · Costa del Este',4791.29,-4893.24,154,85,21,47],
  ['street-centro-greenbay','PH Greenbay · Calle',4798,-4881,72.39,86.58,-22],
  ['street-centro-greenbay-detail','PH Greenbay · Fachada',4791.29,-4893.24,41.7,47.02,-24],
  ['E1-town-center','Town Center · Costa del Este',6067.72,-4896.02,386,118,42,18],
  ['street-centro-town-center','Town Center · Calle',6060,-4785,86.86,-93.52,-11],
  ['street-centro-town-center-detail','Town Center · Fachada',6017,-5033,56.76,-116.57,-10],
  ['E1-pacifica-este','Hospital Pacífica Salud · Costa del Este',6109.73,-5041.4,119,106,25,18],
  ['street-centro-pacifica-este','Hospital Pacífica Salud · Calle',6109.73,-5041.4,63.39,157.44,-11],
  ['street-centro-pacifica-este-detail','Hospital Pacífica Salud · Fachada',6109.73,-5041.4,51.96,73.78,-11],
  ['E1-atrio','Atrio Mall · Costa del Este',6312.97,-5753.45,158,315,27,18],
  ['street-centro-atrio','Atrio Mall · Calle',6304,-5737,53.9,-70.47,-11],
  ['street-centro-atrio-detail','Atrio Mall · Fachada',6304,-5737,36.2,-79.46,-10],
  ['E1-real-este','Plaza Real · Costa del Este',6343.7,-5670.62,143,241,26,19],
  ['street-centro-real-este','Plaza Real · Calle',6343.7,-5670.62,70.76,-59.2,-10],
  ['street-centro-real-este-detail','Plaza Real · Fachada',6343.7,-5670.62,68.52,-99.09,-12],
  ['E1-plaza507','Plaza 507 · Costa del Este',6066.17,-5156.27,121,154,22,14],
  ['street-centro-plaza507','Plaza 507 · Calle',6066.17,-5156.27,55.44,156.72,-5],
  ['street-centro-plaza507-detail','Plaza 507 · Fachada',6066.17,-5156.27,46.73,176.68,-4],
  ['E1-royal-este','Royal Plaza · Costa del Este',6140.32,-5166.43,76,156,22,12],
  ['street-centro-royal-este','Royal Plaza · Calle',6140.32,-5166.43,46.19,-167.16,-2],
  ['street-centro-royal-este-detail','Royal Plaza · Fachada',6140.32,-5166.43,51.62,162.84,-5],
  ['E1-plaza-costa','Plaza Costa del Este · Costa del Este',6184.97,-5171.43,98,214,22,13],
  ['street-centro-plaza-costa','Plaza Costa del Este · Calle',6184.97,-5171.43,53.21,-146.26,-4],
  ['street-centro-plaza-costa-detail','Plaza Costa del Este · Fachada',6184.97,-5171.43,48.34,-174.48,-3],
  ['E1-istrip','iStrip Mall Plaza · Costa del Este',5867.57,-5128.34,126,162,29,12],
  ['street-centro-istrip','iStrip Mall Plaza · Calle',5867.57,-5128.34,61.31,-123.61,-5],
  ['street-centro-istrip-detail','iStrip Mall Plaza · Fachada',5867.57,-5128.34,38.95,178.41,-7],
  ['E1-plaza770','Plaza 770 · Costa del Este',5194.34,-5120.11,96,349,21,12],
  ['street-centro-plaza770','Plaza 770 · Calle',5194.34,-5120.11,55.95,24.6,-4],
  ['street-centro-plaza770-detail','Plaza 770 · Fachada',5194.34,-5120.11,39.42,15.51,-9],
  ['E1-oceanmall','Ocean Mall · Costa del Este',4991,-4404,95,209,56,11],
  ['street-centro-oceanmall','Ocean Mall · Calle',4986,-4392,60.64,173.35,-5],
  ['street-centro-oceanmall-detail','Ocean Mall · Fachada',4972,-4407,19.38,152.1,-7],
  ['E1-rada','Rada Plaza · Costa del Este',4652,-5028,117,327,48,11],
  ['street-centro-rada','Rada Plaza · Calle',4658,-5030,48.58,-21.8,-4],
  ['street-centro-rada-detail','Rada Plaza · Fachada',4658,-5030,30.58,-9.46,-6],
  ['E1-cristal','Plaza Cristal · Costa del Este',4768,-5044,115,19,47,11],
  ['street-centro-cristal','Plaza Cristal · Calle',4800,-5026,22.91,-28.81,-5],
  ['street-centro-cristal-detail','Plaza Cristal · Fachada',4743,-5019,24.76,31.76,-4],
  ['E1-san-lucas','San Lucas Evangelista · Costa del Este',6631.45,-5372.86,103,241,26,13],
  ['street-centro-san-lucas','San Lucas Evangelista · Calle',6621,-5378,38.3,-137.12,-4],
  ['street-centro-san-lucas-detail','San Lucas Evangelista · Fachada',6624,-5378,32.03,-110.14,-4],
  ['E1-evangelica','Iglesia Evangélica China · Costa del Este',5088.28,-5109.75,91,42,24,11],
  ['street-centro-evangelica','Iglesia Evangélica China · Calle',5088,-5107,28.62,18.43,-6],
  ['street-centro-evangelica-detail','Iglesia Evangélica China · Fachada',5088.28,-5109.75,25.11,-29.45,-6],
  ['E1-rey-este','Supermercado Rey · Costa del Este',5676,-5083.18,143,152,23,14],
  ['street-centro-rey-este','Supermercado Rey · Calle',5678,-5102,55.73,-167.47,-7],
  ['street-centro-rey-este-detail','Supermercado Rey · Fachada',5681,-5102,47.33,168.93,-8],
  ['E1-fedex-este','Centro de distribución · Costa del Este',4436.69,-4590.44,113,43,32,12],
  ['street-centro-fedex-este','Centro de distribución · Calle',4444,-4569,26.04,-27.55,-5],
  ['street-centro-fedex-este-detail','Centro de distribución · Fachada',4441,-4567,19.07,3.01,-4],
  ['E1-jardines-este','Costa del Este · viviendas · Costa del Este',6338.06,-5483.42,214,39,40,13],
  ['street-centro-jardines-este','Costa del Este · viviendas · Calle',6338,-5484,27.53,-79.51,-4],
  ['street-centro-jardines-este-detail','Costa del Este · viviendas · Fachada',6333,-5485,11.77,-70.02,-6],
  ['E1-san-gerardo','San Gerardo Mayela · Costa del Este',3913,-5080,90,226,24,15],
  ['street-centro-san-gerardo','San Gerardo Mayela · Calle',3912,-5080,37.09,-147.17,-6],
  ['street-centro-san-gerardo-detail','San Gerardo Mayela · Fachada',3913,-5080,34.16,-132.61,-6],
  ['C1-jama-cal','Mezquita Jama · Calidonia',-1694,396,49,48,21,12.4],
  ['street-centro-jama-cal','Mezquita Jama · Calle',-1693,397,29.29,33.69,-10],
  ['street-centro-jama-cal-detail','Mezquita Jama · Fachada',-1687,399,18.66,80.54,-12],
  ['C1-museo-naturales','Museo de Ciencias Naturales · Calidonia',-1936,313,71,43,23,15.4],
  ['street-centro-museo-naturales','Museo de Ciencias Naturales · Calle',-1932,313,28.48,42.14,-6],
  ['street-centro-museo-naturales-detail','Museo de Ciencias Naturales · Fachada',-1934,314,27.17,92.12,-6],
  ['C1-resurreccion-cal','Iglesia Metodista La Resurrección · Calidonia',-1919,804,36,52,27,8],
  ['street-centro-resurreccion-cal','Iglesia Metodista La Resurrección · Calle',-1914,805,23.66,36.38,-4],
  ['street-centro-resurreccion-cal-detail','Iglesia Metodista La Resurrección · Fachada',-1914,806,11.75,30.96,-7],
  ['C1-plaza-presidente','Plaza Presidente · Calidonia',-2109.94,508.68,105,279,33,13.18],
  ['street-centro-plaza-presidente','Plaza Presidente · Calle',-2136,493,12.2,-114.44,-8],
  ['street-centro-plaza-presidente-detail','Plaza Presidente · Fachada',-2111,512,20.36,-57.09,-6],
  ['C1-el-costo-cal','El Costo · Calidonia',-2288,574,126,57,46,15],
  ['street-centro-el-costo-cal','El Costo · Calle',-2261,575,39.45,62.78,-4],
  ['street-centro-el-costo-cal-detail','El Costo · Fachada',-2248,575,22.22,108.43,-5],
  ['C1-novey-cal','Novey · Calidonia',-1941.29,-273.53,144,102,28,20.46],
  ['street-centro-novey-cal','Novey · Calle',-1909,-226,40.52,129.99,-3],
  ['street-centro-novey-cal-detail','Novey · Fachada',-1911,-226,24.51,124.99,-5],
  ['C1-ricardo-perez-cal','Ricardo Pérez · Calidonia',-1874.82,-812.47,127,233,29,17.23],
  ['street-centro-ricardo-perez-cal','Ricardo Pérez · Calle',-1891,-829,31.36,-129.81,-5],
  ['street-centro-ricardo-perez-cal-detail','Ricardo Pérez · Fachada',-1902,-820,22.01,-59.93,-4],
  ['C1-campus-cal','Campus universitario · Calidonia',-1302,-357,125,262,40,12],
  ['street-centro-campus-cal','Campus universitario · Calle',-1319,-353,34.14,-3.37,-4],
  ['street-centro-campus-cal-detail','Campus universitario · Fachada',-1328,-355,17.06,-28.07,-5],
  ['C1-cuba-cal','Pabellón de Cuba · Calidonia',-1743.43,83.54,69,214,22,16.98],
  ['street-centro-cuba-cal','Pabellón de Cuba · Calle',-1743,82,28.69,-119.25,-3],
  ['street-centro-cuba-cal-detail','Pabellón de Cuba · Fachada',-1744,82,15.32,-121.61,-5],
  ['C1-atencion-cinta','Atención Ciudadana · Calidonia',-1021.52,-188.19,69,22,24,7.98],
  ['street-centro-atencion-cinta','Atención Ciudadana · Calle',-1016,-189,22.26,71.57,-6],
  ['street-centro-atencion-cinta-detail','Atención Ciudadana · Fachada',-1025,-181,26.1,-15.64,-6],
  ['C1-bautista-cal','Primera Iglesia Bautista · Calidonia',-2047,510,40,84,46,12.5],
  ['street-centro-bautista-cal','Primera Iglesia Bautista · Calle',-2044,509,25.18,85.43,-5],
  ['street-centro-bautista-cal-detail','Primera Iglesia Bautista · Fachada',-2047,512,25.69,59.42,-6],
  ['C1-calvario-cal','Iglesia Bautista Calvario · Calidonia',-2298,607,33,302,52,14],
  ['street-centro-calvario-cal','Iglesia Bautista Calvario · Calle',-2297,612,15.15,-7.59,-3],
  ['street-centro-calvario-cal-detail','Iglesia Bautista Calvario · Fachada',-2297,610,11.73,-30.96,-6],
  ['C1-cinco-metro','Metro 5 de Mayo · Calidonia',-2211.9,853.24,54,79,31,9.48],
  ['street-centro-cinco-metro','Metro 5 de Mayo · Calle',-2212,853,25,-16.26,-1],
  ['street-centro-cinco-metro-detail','Metro 5 de Mayo · Fachada',-2218,860,10.63,-48.81,0],
  ['C1-tomas-metro','Metro Santo Tomás · Calidonia',-1407,-358,42,88,24,10],
  ['street-centro-tomas-metro','Metro Santo Tomás · Calle',-1406,-357,17.2,35.54,0],
  ['street-centro-tomas-metro-detail','Metro Santo Tomás · Fachada',-1403,-356,16.03,86.42,0],
  ['C1-loteria-este','Metro Lotería Este · Calidonia',-1708,262,33,270,39,9],
  ['street-centro-loteria-este','Metro Lotería Este · Calle',-1709,262,22.8,-105.26,0],
  ['street-centro-loteria-este-detail','Metro Lotería Este · Fachada',-1705,257,22.47,-149.01,-1],
  ['C1-loteria-oeste','Metro Lotería Oeste · Calidonia',-1756,282,32,92,49,9.6],
  ['street-centro-loteria-oeste','Metro Lotería Oeste · Calle',-1755,282,23.09,85.03,0],
  ['street-centro-loteria-oeste-detail','Metro Lotería Oeste · Fachada',-1758,286,10.2,-11.31,1],
  ['C2-plaza-concordia','Plaza Concordia · Bella Vista',-687,-1641,146,63,18,20],
  ['street-centro-plaza-concordia','Plaza Concordia · Calle',-631,-1636,21.24,70.71,-4],
  ['street-centro-plaza-concordia-detail','Plaza Concordia · Fachada',-627,-1639,26.28,49.64,-3],
  ['C2-mercantil-bv','Calle 50 · frente Mercantil · Bella Vista',315,-1623,220,347,27,65],
  ['street-centro-mercantil-bv','Calle 50 · frente Mercantil · Calle',324,-1612,125.16,-36.17,-23],
  ['street-centro-mercantil-bv-detail','Calle 50 · frente Mercantil · Fachada',324,-1610,49.16,45,-23],
  ['C2-xtra-bv','Super Xtra · Bella Vista',-858,-2661,185,267,24,31],
  ['street-centro-xtra-bv','Super Xtra · Calle',-863.3,-2664.2,110.83,-129.02,-4],
  ['street-centro-xtra-bv-detail','Super Xtra · Fachada',-900,-2727,48.44,-97.13,-3],
  ['C2-super99-bv','Super 99 · Bella Vista',-965.4,-2613,105,260,29,36.61],
  ['street-centro-super99-bv','Super 99 · Calle',-965.4,-2613,58.9,-129.41,-4],
  ['street-centro-super99-bv-detail','Super 99 · Fachada',-965.4,-2613,50.62,-147.99,-9],
  ['C2-el-panama-arcade','Hotel El Panamá · galería · Bella Vista',-810.2,-1411.2,202,82,29,22.08],
  ['street-centro-el-panama-arcade','Hotel El Panamá · galería · Calle',-810.2,-1411.2,50.03,54.94,-3],
  ['street-centro-el-panama-arcade-detail','Hotel El Panamá · galería · Fachada',-810.2,-1411.2,36.3,33.91,-7],
  ['C2-espana-arcade','Vía España · arquería · Bella Vista',-821.5,-1536.3,68,82,29,25.7],
  ['street-centro-espana-arcade','Vía España · arquería · Calle',-821.5,-1536.3,57.15,55,-4],
  ['street-centro-espana-arcade-detail','Vía España · arquería · Fachada',-821.5,-1536.3,43.53,34.1,-9],
  ['C2-rey-43','Rey · Calle 43 · Bella Vista',-1186,-508,110,216,45,16],
  ['street-centro-rey-43','Rey · Calle 43 · Calle',-1185.5,-509.5,62.23,165.81,-5],
  ['street-centro-rey-43-detail','Rey · Calle 43 · Fachada',-1185.5,-509.5,57.44,-173.96,-7],
  ['C2-park-plaza-bv','Park Plaza · Bella Vista',-1026,-486,52,130,59,11],
  ['street-centro-park-plaza-bv','Park Plaza · Calle',-1024.4,-488.9,41.97,162.17,-5],
  ['street-centro-park-plaza-bv-detail','Park Plaza · Fachada',-1024.4,-488.9,37.85,-176.18,-8],
  ['C2-brasil-vidrio','Vía Brasil · esquina de vidrio · Bella Vista',600,-2021,162,305,24,37],
  ['street-centro-brasil-vidrio','Vía Brasil · esquina de vidrio · Calle',582,-2025,65.36,-21.8,-25],
  ['street-centro-brasil-vidrio-detail','Vía Brasil · esquina de vidrio · Fachada',582,-2027,50.5,-37.57,-13],
  ['C2-david-ford','Distribuidora David · Bella Vista',-835,-2761,164,250,28,26],
  ['street-centro-david-ford','Distribuidora David · Calle',-859,-2770,36.06,-130.95,-3],
  ['street-centro-david-ford-detail','Distribuidora David · Fachada',-859,-2770,29.08,-109.93,-3],
  ['C2-maheli','Edificio Maheli · Bella Vista',-775,-2857,118,227,34,23],
  ['street-centro-maheli','Edificio Maheli · Calle',-774.7,-2856.9,71.13,-127.97,-3],
  ['street-centro-maheli-detail','Edificio Maheli · Fachada',-774.7,-2856.9,57.05,-106.94,-3],
  ['C2-carcepe','Plaza Carcepe · Bella Vista',-311,-2122,50,86,29,20.98],
  ['street-centro-carcepe','Plaza Carcepe · Calle',-311,-2122,38.52,64.9,-4],
  ['street-centro-carcepe-detail','Plaza Carcepe · Fachada',-311,-2122,22.4,45.18,-11],
  ['C2-mini-cangrejo','Mini Mall El Cangrejo · Bella Vista',-507.8,-1824.9,59,352,29,20.42],
  ['street-centro-mini-cangrejo','Mini Mall El Cangrejo · Calle',-507.8,-1824.9,43.24,-35.06,-6],
  ['street-centro-mini-cangrejo-detail','Mini Mall El Cangrejo · Fachada',-507.8,-1824.9,43.3,-14,-7],
  ['C2-espana-franja','Vía España · franja comercial · Bella Vista',-547.8,-1771.1,57,66,29,19.71],
  ['street-centro-espana-franja','Vía España · franja comercial · Calle',-547.8,-1771.1,43.13,38.87,-4],
  ['street-centro-espana-franja-detail','Vía España · franja comercial · Fachada',-547.8,-1771.1,29.45,17.87,-10],
  ['C2-downtown-cangrejo','Plaza Downtown Cangrejo · Bella Vista',-1013.3,-1689.1,47,60,29,30.44],
  ['street-centro-downtown-cangrejo','Plaza Downtown Cangrejo · Calle',-1013.3,-1689.1,43.13,81.98,-4],
  ['street-centro-downtown-cangrejo-detail','Plaza Downtown Cangrejo · Fachada',-1013.3,-1689.1,36.29,102.99,-7],
  ['C2-doral','Plaza Doral · Bella Vista',-180.2,-2350.8,43,86,29,25.59],
  ['street-centro-doral','Plaza Doral · Calle',-180.2,-2350.8,36.97,61.14,-4],
  ['street-centro-doral-detail','Plaza Doral · Fachada',-180.2,-2350.8,29.23,38.01,-6],
  ['C2-sunrise-plaza','Sunrise Plaza · Bella Vista',-92.2,-2500.7,43,86,29,21.33],
  ['street-centro-sunrise-plaza','Sunrise Plaza · Calle',-92.2,-2500.7,36.1,59.09,-4],
  ['street-centro-sunrise-plaza-detail','Sunrise Plaza · Fachada',-92.2,-2500.7,22.3,80.07,-9],
  ['C2-newberry','Newberry Plaza · Bella Vista',-245,-1406.2,43,272,29,15.51],
  ['street-centro-newberry','Newberry Plaza · Calle',-245,-1406.2,36.06,-115,-4],
  ['street-centro-newberry-detail','Newberry Plaza · Fachada',-245,-1406.2,17.04,-135.48,-9],
  ['C2-caldelas','Plaza Caldelas · Bella Vista',-231,-2470.2,43,18,29,25.46],
  ['street-centro-caldelas','Plaza Caldelas · Calle',-231,-2470.2,34.82,-7.94,-4],
  ['street-centro-caldelas-detail','Plaza Caldelas · Fachada',-231,-2470.2,29.19,11.93,-6],
  ['C2-valkirias','Plaza Valkirias · Bella Vista',-817.5,-1776.9,43,261,29,26.88],
  ['street-centro-valkirias','Plaza Valkirias · Calle',-817.5,-1776.9,22.1,-125.93,-6],
  ['street-centro-valkirias-detail','Plaza Valkirias · Fachada',-817.5,-1776.9,22.13,-146.89,-7],
  ['C2-cocos-bv','Cocos Plaza · Bella Vista',27,-895.5,43,274,29,10.14],
  ['street-centro-cocos-bv','Cocos Plaza · Calle',27,-895.5,36.07,-113.07,-4],
  ['street-centro-cocos-bv-detail','Cocos Plaza · Fachada',27,-895.5,22.19,-92.09,-9],
  ['C2-buro-bv','Buro Plaza · Bella Vista',-74.2,-2821.3,43,265,29,17.28],
  ['street-centro-buro-bv','Buro Plaza · Calle',-74.2,-2821.3,29.15,-115.06,-5],
  ['street-centro-buro-bv-detail','Buro Plaza · Fachada',-74.2,-2821.3,22.23,-136.1,-7],
  ['C2-transistmica-arcade','Transístmica · remates · Bella Vista',-627.9,-3103.5,43,261,29,21.68],
  ['street-centro-transistmica-arcade','Transístmica · remates · Calle',-627.9,-3103.5,43.13,-126.02,-4],
  ['street-centro-transistmica-arcade-detail','Transístmica · remates · Fachada',-627.9,-3103.5,29.27,-105,-8],
  ['C2-office-espana','Office Depot · Bella Vista',-15.3,-2388.1,66,8,29,18.78],
  ['street-centro-office-espana','Office Depot · Calle',-15.3,-2388.1,36.04,-12.03,-3],
  ['street-centro-office-espana-detail','Office Depot · Fachada',-15.3,-2388.1,29.02,-33.03,-3],
  ['C2-auto-haus','Auto Haus · Bella Vista',-632.2,-3048.1,58,178,29,22.49],
  ['street-centro-auto-haus','Auto Haus · Calle',-632.2,-3048.1,43.13,143.98,-4],
  ['street-centro-auto-haus-detail','Auto Haus · Fachada',-632.2,-3048.1,29.35,165,-9],
  ['C2-veraneras','Plaza Las Veraneras · Bella Vista',-591.9,-2716.8,47,352,29,23.19],
  ['street-centro-veraneras','Plaza Las Veraneras · Calle',-584.4,-2714.5,46.99,-36.33,-3],
  ['street-centro-veraneras-detail','Plaza Las Veraneras · Fachada',-584.4,-2714.5,35.99,-56,-3],
  ['C2-carmen-uno','Iglesia del Carmen · acceso 1 · Bella Vista',-823.6,-1324.3,43,81,29,18.06],
  ['street-centro-carmen-uno','Iglesia del Carmen · acceso 1 · Calle',-823.6,-1324.3,14.98,53.97,-3],
  ['street-centro-carmen-uno-detail','Iglesia del Carmen · acceso 1 · Fachada',-823.6,-1324.3,15.04,74.95,-3],
  ['C2-carmen-dos','Iglesia del Carmen · acceso 2 · Bella Vista',-754.1,-1426.8,43,82,29,17.39],
  ['street-centro-carmen-dos','Iglesia del Carmen · acceso 2 · Calle',-754.1,-1426.8,15.03,55.04,-3],
  ['street-centro-carmen-dos-detail','Iglesia del Carmen · acceso 2 · Fachada',-754.1,-1426.8,15.06,76.15,-3],
  ['C2-carmen-tres','Iglesia del Carmen · acceso 3 · Bella Vista',-733.8,-1417.5,43,262,29,16.82],
  ['street-centro-carmen-tres','Iglesia del Carmen · acceso 3 · Calle',-739,-1411,13.07,-32.47,-4],
  ['street-centro-carmen-tres-detail','Iglesia del Carmen · acceso 3 · Fachada',-733.8,-1417.5,8.06,-124.88,-3],
  ['C2-carmen-cuatro','Iglesia del Carmen · acceso 4 · Bella Vista',-811.6,-1303.4,43,262,29,18.62],
  ['street-centro-carmen-cuatro','Iglesia del Carmen · acceso 4 · Calle',-817,-1295,10.04,-53.13,-5],
  ['street-centro-carmen-cuatro-detail','Iglesia del Carmen · acceso 4 · Fachada',-811.6,-1303.4,11.64,-105.47,-3],
  ['C2-argentina-uno','Vía Argentina · acceso 1 · Bella Vista',-236.5,-2197.2,43,86,29,23.1],
  ['street-centro-argentina-uno','Vía Argentina · acceso 1 · Calle',-236.5,-2197.2,29.06,59.1,-3],
  ['street-centro-argentina-uno-detail','Vía Argentina · acceso 1 · Fachada',-236.5,-2197.2,15.06,80.04,-4],
  ['C2-argentina-dos','Vía Argentina · acceso 2 · Bella Vista',-301.8,-2084.6,43,86,29,19.86],
  ['street-centro-argentina-dos','Vía Argentina · acceso 2 · Calle',-301.8,-2084.6,22.02,58.77,-3],
  ['street-centro-argentina-dos-detail','Vía Argentina · acceso 2 · Fachada',-301.8,-2084.6,15.08,37.71,-4],
  ['C2-argentina-tres','Vía Argentina · acceso 3 · Bella Vista',-262.7,-2106.7,43,266,29,20.22],
  ['street-centro-argentina-tres','Vía Argentina · acceso 3 · Calle',-262.7,-2106.7,29.11,-121.07,-3],
  ['street-centro-argentina-tres-detail','Vía Argentina · acceso 3 · Fachada',-262.7,-2106.7,13.02,-102.43,-3],
  ['C2-capilla-43','Capilla de Calle 43 Este · Bella Vista',-1220,-540,61,129,55,22],
  ['street-centro-capilla-43','Capilla de Calle 43 Este · Calle',-1217,-550,27.1,163.43,-14],
  ['street-centro-capilla-43-detail','Capilla de Calle 43 Este · Fachada',-1217,-550,23.15,-174,-18],
  ['C2-iglesia-azul','Iglesia · paneles azules · Bella Vista',-1589.7,-814.8,43,266,29,27.03],
  ['street-centro-iglesia-azul','Iglesia · paneles azules · Calle',-1589.7,-814.8,29,-127.98,-4],
  ['street-centro-iglesia-azul-detail','Iglesia · paneles azules · Fachada',-1589.7,-814.8,15.11,-107.1,-8],
  ['C2-daikoji','Templo Daikoji · Bella Vista',-182,-2527,46,80,61,22],
  ['street-centro-daikoji','Templo Daikoji · Calle',-182.1,-2527.3,31.93,119.95,-4],
  ['street-centro-daikoji-detail','Templo Daikoji · Fachada',-182.1,-2527.3,19.27,97.83,-8],
  ['C2-san-marcos','Iglesia San Marcos · Bella Vista',-286.2,-2791.8,43,8,29,18.05],
  ['street-centro-san-marcos','Iglesia San Marcos · Calle',-286.2,-2791.8,29.1,-18.87,-3],
  ['street-centro-san-marcos-detail','Iglesia San Marcos · Fachada',-286.2,-2791.8,15.03,2.29,-3],
  ['C2-economia','Facultad de Economía · Bella Vista',-1738.1,-1369,95,266,29,22.39],
  ['street-centro-economia','Facultad de Economía · Calle',-1738.1,-1369,45.47,-118.26,-3],
  ['street-centro-economia-detail','Facultad de Economía · Fachada',-1738.1,-1369,55.41,-144.5,-4],
  ['C2-teatro-campus','Teatro universitario al aire libre · Bella Vista',-1487.1,-1561.7,43,163,29,38.67],
  ['street-centro-teatro-campus','Teatro universitario al aire libre · Calle',-1487.1,-1561.7,29.11,135.98,-3],
  ['street-centro-teatro-campus-detail','Teatro universitario al aire libre · Fachada',-1487.1,-1561.7,18.21,161.07,-3],
  ['C2-marcorama','Marcorama · Bella Vista',-465.7,-2583,43,183,29,28.65],
  ['street-centro-marcorama','Marcorama · Calle',-465.7,-2583,37.21,157.51,-4],
  ['street-centro-marcorama-detail','Marcorama · Fachada',-465.7,-2583,29.15,135,-6],
  ['C2-espana-locales','Vía España · locales bajos · Bella Vista',-113.9,-2461.2,43,85,29,20.73],
  ['street-centro-espana-locales','Vía España · locales bajos · Calle',-113.9,-2461.2,36.04,57.94,-3],
  ['street-centro-espana-locales-detail','Vía España · locales bajos · Fachada',-113.9,-2461.2,22.03,79,-3],
  ['C2-espana-remate','Vía España · esquina comercial · Bella Vista',-494.5,-1798.3,43,63,29,19.59],
  ['street-centro-espana-remate','Vía España · esquina comercial · Calle',-494.5,-1798.3,36.03,35.95,-4],
  ['street-centro-espana-remate-detail','Vía España · esquina comercial · Fachada',-494.5,-1798.3,22.13,57.11,-8],
  ['C2-concordia','Plaza Concordia · paso peatonal',-625,-1604,63,120,30,20.3],
  ['street-centro-concordia','Vía España · bajo el paso',-631,-1606,44.18,-21.32,-5],
  ['street-centro-concordia-detail','Plaza Concordia · escalinata',-636,-1611,14.59,65.22,-11],
  ['C2-concordia-deck','Concordia · cruce cubierto',-635,-1608.68,19.7,54.93,0.55,24.071],
  ['street-centro-concordia-south','Concordia · parada y aceras',-636,-1606,19.77,-23.96,-5],
  ['street-centro-concordia-return','Concordia · escalera lateral',-609,-1597,16.71,142.43,-11],
  ['C2-concordia-arch','Concordia · portal',-638.4,-1611,13.585,85.732,8.466,23.35],
  ['C2-omar','Parque Omar · circuito completo',1396,-3433,1250,22,59,26],
  ['street-centro-omar','Parque Omar · circuito',1541,-3080,31.04,-20.77,-2],
  ['street-centro-omar-detail','Parque Omar · tramo oriental',1660,-3266,26.99,-31.33,-4],
  ['C2-omardeportes','Parque Omar · diamante y canchas',1132,-3363,193,159,49,26],
  ['street-centro-omardeportes','Béisbol · puerta y malla',1128,-3391,12.06,175.24,-3],
  ['street-centro-omardeportes-detail','Fútbol · graderías',1222,-3039,25.18,6.84,-1],
  ['C2-omarjuegos','Parque Omar · juegos y sombra',1087,-3229,91,13,35,27],
  ['street-centro-omarjuegos','Parque Omar · parque infantil',1084,-3233,22.42,-26.57,-4],
  ['street-centro-omarjuegos-detail','Parque Omar · entrada',1340,-3056,14.82,61.7,-5],
  ['C2-omarbosque','Parque Omar · lomas y arboledas',1390,-3718,359,105,42,33],
  ['street-centro-omarbosque','Copa de los árboles · recorrido',1361,-3876,33.17,-75.96,-6],
  ['street-centro-omarbosque-detail','Parque Omar · arboleda norte',1353,-3737,28.12,-124.82,-5],
  ['C2-omar-pista','Parque Omar · pista cubierta',1322,-3038,72,117,31,26.4],
  ['street-centro-omar-pista','Pista cubierta · entrada',1325,-3038,30.39,88.09,-9],
  ['street-centro-omar-pista-detail','Pista cubierta · arcos',1332,-3038,18.8,67.62,-12],
  ['C2-omar-tenis','Parque Omar · tenis',1254,-3296,94,-101,40,26],
  ['C2-omar-piscinas','Parque Omar · piscinas',1446,-3492,115,32,39,27],
  ['street-centro-omar-porton','Parque Omar · Vía Porras',1369,-3013,30.13,60.02,-5],
  ['street-centro-omar-fuente','Parque Omar · Fuente',1253,-3165,11.32,45,-2],
  ['C2-omar-norte','Parque Omar · accesos y deportes',1278,-3119,359,179,39,28],
  ['street-centro-omar-canasta','Parque Omar · baloncesto',848,-3206,23.29,25.46,-3],
  ['street-centro-omar-apron','Pista cubierta · explanada',1335,-3043,25.1,73.74,-5],
  ['street-centro-omar-tobogan','Juegos · tobogán',1083,-3234,17.05,3.37,-3],
  ['C4-atlapa','Atlapa · enlace de Corredor Sur',2324,-2044,456,34,50,5.846],
  ['street-centro-atlapa','Atlapa · cruce sobre Cincuentenario',2311,-2021,41.24,-45,-6],
  ['street-centro-atlapa-detail','Corredor Sur · bajo el paso',2352,-2019,36.07,-35.91,-7],
  ['C4-atlapa-puente','Atlapa · salida al mar',2368,-2012.41,40,-88.95,1.47,12.873],
  ['C4-atlapa-israel','Atlapa · regreso a Vía Israel',2285,-2015.88,49,91,-1.95,15.34],
  ['street-centro-atlapa-norte','Atlapa · ramal norte',2374,-2104,46.2,163.1,-4],
  ['street-centro-atlapa-vista','Atlapa · vigas de hormigón',2331,-2020,48.98,135.83,-5],
  ['C4-atlapa-este','Atlapa · lazo y curva costera',2464,-2098,197,118,32,5.378],
  ['C4-atlapa-bahia','Atlapa · borde de la bahía',2494.5,-2059.1,32.54,-54.02,2.44,6.296],
  ['C4-atlapa-oeste','Atlapa · paso superior',2324,-2014,130,11,24,8.061],
  ['street-centro-atlapa-ramal','Atlapa · rampa y apoyos',2373,-2103,55.78,-27.95,-6],
  ['street-centro-atlapa-columnas','Vía Cincuentenario · columnas',2308,-2021,22.3,-39.47,-9],
  ['C4-atlapa-entrada','Cincuentenario · ramal superior',2360,-2097.5,32.8,121.1,1.82,13.884],
  ['street-centro-atlapa-salida','Enlace hacia el centro',2278,-2001,37.85,136.08,-8],
  ['street-centro-atlapa-arboles','Atlapa · mediana oeste',2230,-2009.42,36.63,-87.3,-4],
  ['C2-atlapa-salon','Centro de Convenciones Atlapa',2204,-2163,184,31,23,13.75],
  ['street-centro-atlapa-salon','Centro de Convenciones Atlapa · galería',2222,-2131,42.11,28.53,-13],
  ['street-centro-atlapa-salon-detail','Atlapa · salón alto',2262,-2153,47.39,16.46,-14.5],
  ['C2-atlapa-peaje','Peaje de Atlapa',2229,-1878,95,-18,24,7],
  ['street-centro-atlapa-peaje','Peaje · entrada',2235.26,-1871.3,16.45,-46.93,-14],
  ['street-centro-atlapa-peaje-detail','Peaje · entre cabinas',2211.12,-1909.6,19.07,-47.19,-9],
  ['C2-atlapa-estacionamiento','Atlapa · estacionamiento',2297,-2100,92,-155,32,7.5],
  ['street-centro-atlapa-estacionamiento','Atlapa · estacionamiento',2273,-2089,35.08,-93.27,-2],
  ['street-centro-atlapa-estacionamiento-detail','Atlapa · módulos azules',2295,-2099,16.19,-158.2,-4],
  ['C2-atlapa-control','Atlapa · control de acceso',2248,-2062,27,-133,22,7.25],
  ['street-centro-atlapa-control','Atlapa · acceso',2259,-2069,45.66,-118.81,-1],
  ['street-centro-atlapa-control-detail','Atlapa · cubierta corta',2249,-2061,16.52,-165.96,-3],
  ['street-centro-atlapa-arcada','Atlapa · bajo el alero',2263,-2129.4,38.82,-79.85,-6],
  ['street-centro-atlapa-costado','Atlapa · fachada sur',2211,-2132,39.11,-21.25,-9],
  ['street-centro-atlapa-paso','Peaje · celosías',2242,-1862,12.2,-43.22,-21],
  ['street-centro-atlapa-cabinas','Peaje · salida',2242,-1862,26.75,119.48,-9],
  ['E1-paseomar','Paseo del Mar · Río Matías Hernández',5586,-4397,210,53,33,4.325],
  ['street-centro-paseomar','Paseo del Mar · entrada oeste',5525,-4382.9,38.89,-87.64,-3],
  ['street-centro-paseomar-detail','Paseo del Mar · cruce peatonal',5464.9,-4374,27.5,-176.24,3],
  ['E1-paseomar-ronda','Río Matías Hernández · malecones',5542,-4401.03,37.03,91.9195,1.2457,6.91],
  ['E1-paseomar-mar','Paseo del Mar · la bahía',5624,-4376.14,39.152,-94.997,0.7171,6.92],
  ['E1-paseomar-avenida','Paseo del Mar · al poniente',5583,-4397.47,42.088,93.6918,-0.3376,7.36],
  ['E1-paseomar-torres','Paseo del Mar · al oriente',5584,-4384.5,42.033,-87.832,-0.7088,7.47],
  ['E1-paseomar-balaustres','Paseo del Mar · balaustrada',5594,-4374.36,8.97,-127.6,10.42,5.91],
  ['E1-paseomar-abajo','Río Matías Hernández · bajo el puente',5599,-4392,39.564,-16.1443,-0.7661,3.229],
  ['E1-paseomar-rio','Río Matías Hernández · desembocadura',5591,-4391,105,12,9,4.01],
  ['street-centro-paseomar-jardin','Paseo del Mar · palmas',5431,-4377,31.34,-73.3,-2],
  ['street-centro-paseomar-bulevar','Paseo del Mar · las torres',5288,-4340,36.96,110.92,-10],
  ['street-centro-paseomar-anden','Paseo del Río · acceso',5656,-4435,40.44,-171.61,-1],
  ['street-centro-paseomar-luces','Paseo del Mar · las farolas',5775,-4404,40.25,92.15,-6],
  ['E1-paseomar-giro','Paseo del Mar · llegada al parque',5662,-4403,105,-29,35,3.38],
  ['E1-paseomar-rotonda','Paseo del Mar · jardines',5411,-4370,148,62,28,8.27],
  ['E1-paseomar-costa','Paseo del Mar · borde del manglar',5589,-4396,131,-169,18,4.4],
  ['E1-paseomar-poniente','Paseo del Mar · arboleda',5500,-4388,102,58,30,6.33],
  ['street-centro-paseomar-bordes','Paseo del Mar · canteros',5424,-4375,42.51,-63.43,-2],
  ['street-centro-paseomar-este','Paseo del Mar · luminarias',5804,-4394,33.75,-83.09,-10],
  ['C3-loceria','PH La Locería',-1722,-2556,132,154,33,35],
  ['street-centro-loceria','PH La Locería · calle',-1749,-2559,58.56,-117.38,-14],
  ['street-centro-loceria-detail','PH La Locería · detalle',-1736,-2560,30.88,129.83,-19],
  ['C3-calzados','Mercado de Calzados',-1596,-2284,164,92,31,29],
  ['street-centro-calzados','Mercado de Calzados · calle',-1546,-2298,30.09,91.91,-4],
  ['street-centro-calzados-detail','Mercado de Calzados · detalle',-1558,-2303,27.66,102.53,-1],
  ['C3-aulas-ancon','Aulas en Ancón',-2753,-3818,125,-77,32,42],
  ['street-centro-aulas-ancon','Aulas en Ancón · calle',-2762,-3819,33.24,-86.53,-6],
  ['street-centro-aulas-ancon-detail','Aulas en Ancón · detalle',-2765,-3814,41.09,-46.97,-3],
  ['C3-talleres-curundu','Talleres de Curundú',-1615,-2384,165,131,31,34],
  ['street-centro-talleres-curundu','Talleres de Curundú · calle',-1585,-2400,43.89,124.78,-3],
  ['street-centro-talleres-curundu-detail','Talleres de Curundú · detalle',-1565,-2390,14.88,118.3,-7],
  ['street-centro-loceria-dos','La Locería II',-1708,-2560,52.22,-118.89,-12],
  ['street-centro-curundu-sur','Fila de carga',-1570,-2350,37.11,111.82,-5],
  ['street-centro-curundu-surtidor','Cubierta azul',-1472,-2102,22.48,79.7,-6],
  ['street-centro-curundu-chapa','Portal industrial',-1491,-2157,16.42,37.57,-3],
  ['street-centro-curundu-verde','Puesto de servicio',-1534,-2242,18.16,123.69,-7],
  ['C3-curundu','Curundú · vista general',-1910,-1844,671,-37,51,19],
  ['C3-curundu-ejes','Curundú · galpones',-1780,-2322,547,24,46,21],
  ['C3-sigloxxi','Centro Comercial Siglo XXI',-1582,-2848,168,170,41,36],
  ['street-centro-sigloxxi','Centro Comercial Siglo XXI · calle',-1593,-2858,40.92,-164.25,-8],
  ['street-centro-sigloxxi-detail','Centro Comercial Siglo XXI · detalle',-1577,-2853,29.79,-170.22,-9],
  ['C3-dosmares','Plaza Dos Mares',-1502,-3807,105,83,29,49],
  ['street-centro-dosmares','Plaza Dos Mares · calle',-1485,-3805,33.78,85.77,-3],
  ['street-centro-dosmares-detail','Plaza Dos Mares · detalle',-1486,-3817,34.37,123.19,-3],
  ['C3-panamaplaza','Panamá Plaza',-180,-3889,82,59,23,23],
  ['street-centro-panamaplaza','Panamá Plaza · calle',-164,-3878,15.74,50.19,-7],
  ['street-centro-panamaplaza-detail','Panamá Plaza · detalle',-192,-3888,19.28,-8.97,-4],
  ['C3-citybetania','City Plaza de Betania',-1402,-3890,115,-74,27,42],
  ['street-centro-citybetania','City Plaza de Betania · calle',-1415,-3904,25.98,-74.36,-2],
  ['street-centro-citybetania-detail','City Plaza de Betania · detalle',-1416,-3850,22.15,-108.43,-2],
  ['C3-salonbetania','Salón de La Locería',-1498,-3476,88,61,39,39],
  ['street-centro-salonbetania','Salón de La Locería · calle',-1480,-3457,38.33,40.26,-3],
  ['street-centro-salonbetania-detail','Salón de La Locería · detalle',-1484,-3477,32.93,94.8,-3],
  ['street-centro-loceria-super','Supermercado',-1426,-3364,21.96,-43.15,-3],
  ['street-centro-loceria-raenco','Raenco',-205,-3832,40.28,44.81,-4],
  ['street-centro-loceria-autos','Auto Mall',-1518,-3994,29.96,90.19,-3],
  ['street-centro-loceria-taller','Taller',-1686,-2940,36.94,47.2,-5],
  ['street-centro-loceria-casa','Casas de La Alameda',-1087,-3975,15.89,98.9,-5],
  ['street-centro-loceria-hogar','Viviendas de La Locería',-1280,-3063,23.54,-172.07,-4],
  ['C3-betaniasur','Betania sur',-1191,-3535,857,-40,48,39],
  ['C3-laalameda','La Alameda',-820,-3800,482,160,40,37],
  ['C3-tumba','Ricardo J. Alfaro',-1480,-3784,543,24,44,43],
  ['C3-superdorado','Supercentro El Dorado',-1663,-4303,331,88,28,48],
  ['street-centro-superdorado','Supercentro El Dorado · calle',-1589,-4318,45.16,93.81,-3],
  ['street-centro-superdorado-detail','Supercentro El Dorado · detalle',-1587,-4317,38.96,64.09,-3],
  ['C3-doradonorte','El Dorado · norte',-1648,-4413,174,59,33,50],
  ['street-centro-doradonorte','El Dorado · norte · calle',-1611,-4400,49.6,75.96,-4],
  ['street-centro-doradonorte-detail','El Dorado · norte · detalle',-1614,-4423,35.66,128.16,-3],
  ['C3-doradosur','El Dorado · sur',-1600,-4210,170,55,32,50],
  ['street-centro-doradosur','El Dorado · sur · calle',-1568,-4231,52.76,141.17,-4],
  ['street-centro-doradosur-detail','El Dorado · sur · detalle',-1597,-4164,48.45,18.06,-3],
  ['C3-suntower','Sun Tower Mall',-1681,-4671,179,80,32,63],
  ['street-centro-suntower','Sun Tower Mall · calle',-1668,-4684,33.54,122.83,-12],
  ['street-centro-suntower-detail','Sun Tower Mall · detalle',-1670,-4702,42.24,141.37,-9],
  ['C3-galeria','La Galería',-1523,-4516,149,-20,28,51],
  ['street-centro-galeria','La Galería · calle',-1538,-4490,22.86,-52.13,-4],
  ['street-centro-galeria-detail','La Galería · detalle',-1541,-4491,19.13,6.01,-3],
  ['C3-nikodorado','Plaza Niko',-1814,-4354,75,-61,29,44],
  ['street-centro-nikodorado','Plaza Niko · calle',-1826,-4356,30.98,-125.75,-6],
  ['street-centro-nikodorado-detail','Plaza Niko · detalle',-1827,-4350,21.72,-33.69,-5],
  ['street-centro-galeriasmiami','Galerías Miami',-1794,-4222,29.11,-43.6,-5],
  ['street-centro-plazagarbo','Plaza Garbo',-1630,-4509,24.42,99.46,-5],
  ['street-centro-doradoarcos','La Alhambra',-1528,-4391,33.81,-78.16,-4],
  ['street-centro-boulevard','Boulevard',-1849,-4083,26.5,37.3,-5],
  ['street-centro-ccomdorado','Centro Comercial Dorado',-1712,-4506,38.33,-137.37,-5],
  ['street-centro-plazadorado','P.H. Plaza Dorado',-1772,-4488,27.36,-171.57,-4],
  ['street-centro-doradopatios','Calle residencial',-1090,-4608,29.5,165.01,-4],
  ['street-centro-doradoesquina','Esquina norte',-1588,-4319,21.31,48.81,-4],
  ['C3-doradoplan','El Dorado · conjunto',-1635,-4383,610,49,47,42],
  ['C3-angelesnorte','Los Ángeles',-1195,-4474,664,80,37,52],
  ['C3-doradores','El Dorado · viviendas',-1347,-4743,412,-75,36,47],
  ['C3-caminoreal','Plaza Camino Real',-348,-4175,72,101,32,32],
  ['street-centro-caminoreal','Plaza Camino Real · calle',-343,-4182,27.6,143.07,-17],
  ['street-centro-caminoreal-detail','Plaza Camino Real · detalle',-339,-4172,27.04,75.52,-9],
  ['C3-carrollwood','Carrollwood Plaza',-551,-4516,61,125,41,39],
  ['street-centro-carrollwood','Carrollwood Plaza · calle',-547,-4522,27.2,162.3,-15],
  ['street-centro-carrollwood-detail','Carrollwood Plaza · detalle',-545,-4520,25.99,128.84,-12],
  ['C3-winifel','Winifel Plaza',-815,-4041,78,-43,32,39],
  ['street-centro-winifel','Winifel Plaza · calle',-814,-4048,21.27,177.12,-13],
  ['street-centro-winifel-detail','Winifel Plaza · detalle',-820,-4046,22.74,-135.82,-12],
  ['C3-vistaclub','Vistaclub',70,-4795,73,-51,36,45],
  ['street-centro-vistaclub','Vistaclub · calle',63,-4793,26.09,-91.66,-12],
  ['street-centro-vistaclub-detail','Vistaclub · detalle',56,-4798,21.57,-121.43,-12],
  ['C3-redencion','Iglesia Bautista Redención',-11,-4513,78,-92,31,35],
  ['street-centro-redencion','Iglesia Bautista Redención · calle',-19,-4511,19.46,-78.11,-4],
  ['street-centro-redencion-detail','Iglesia Bautista Redención · detalle',-23,-4508,26.24,-43.45,-4],
  ['street-centro-perpetuosocorro','Perpetuo Socorro',-223,-4698,24.66,110.23,-9],
  ['street-centro-nordic','Refricentro',-250,-4916,21.48,135,-9],
  ['street-centro-galeraroja','Galera Comercial',-253,-5008,16.19,86.42,-8],
  ['C3-betaniacentro','Betania · centro',-322,-4433,745,-132,52,40],
  ['C3-ingenio','El Ingenio',-162,-4586,440,14,48,30],
  ['C3-camino','Camino Real',-469,-4353,327,55,43,40],
  ['C3-padua','San Antonio de Padua',28,-5711,102,72,27,53],
  ['street-centro-padua','San Antonio de Padua · calle',50,-5711,20.78,75.26,-19],
  ['street-centro-padua-detail','San Antonio de Padua · detalle',50,-5711,25.35,116.57,-14],
  ['C3-santamariaiglesia','Santa María La Antigua',-766,-5475,66,143,27,51],
  ['street-centro-santamariaiglesia','Santa María La Antigua · calle',-764,-5478,22.71,146.78,-13],
  ['street-centro-santamariaiglesia-detail','Santa María La Antigua · detalle',-762,-5482,25.55,-156.5,-11],
  ['C3-david','Distribuidora David',235,-5288,127,21,24,39],
  ['street-centro-david','Distribuidora David · calle',257,-5263,39.93,39.72,-3],
  ['street-centro-david-detail','Distribuidora David · detalle',251,-5269,32.09,-14.47,-4],
  ['C3-edificioe','Universidad · Edificio E',-152,-6519,116,8,28,56],
  ['street-centro-edificioe','Universidad · Edificio E · calle',-156,-6490,34.9,-32.92,-7],
  ['street-centro-edificioe-detail','Universidad · Edificio E · detalle',-150,-6514,44.84,7.77,-8],
  ['C3-buenpastor','Colegio El Buen Pastor',156,-5140,123,18,32,46],
  ['street-centro-buenpastor','Colegio El Buen Pastor · calle',173,-5129,35.3,61.27,-10],
  ['street-centro-buenpastor-detail','Colegio El Buen Pastor · detalle',157,-5133,41.31,36.03,-9],
  ['street-centro-reynorte','Supermercados Rey',127,-6716,44.53,31.18,-4],
  ['street-centro-garajes','Patios cubiertos',-658,-5108,24.25,33.67,-4],
  ['C3-betanianorte','Betania · norte',96,-5600,860,-49,42,49],
  ['C3-universidad','Las universidades',127,-6477,625,36,44,55],
  ['C3-padualoma','Colina de San Antonio',27,-5712,235,79,31,55],
  ['C3-torrescien','Condado · Torres 100 y 200',-375,-6290,231,-22,22,102],
  ['street-centro-torrescien','Condado · Torres 100 y 200 · calle',-389,-6301,134.94,-6.58,-24],
  ['street-centro-torrescien-detail','Condado · Torres 100 y 200 · detalle',-389,-6292,111.59,-24.54,-25],
  ['C3-cbc','Condado Business Center',-292,-6199,178,-12,27,61],
  ['street-centro-cbc','Condado Business Center · calle',-294,-6207,142.79,-36.11,-6],
  ['street-centro-cbc-detail','Condado Business Center · detalle',-306,-6166,82.47,-52,-10],
  ['C3-terrazasrey','Terrazas del Rey',-513,-6225,233,45,27,76],
  ['street-centro-terrazasrey','Terrazas del Rey · calle',-520,-6231,190.18,50.8,-10],
  ['street-centro-terrazasrey-detail','Terrazas del Rey · detalle',-500,-6214,135.01,-35.13,-12],
  ['C3-rokasdos','Rokas · Torre 2',-437,-6528,218,-16,23,88],
  ['street-centro-rokasdos','Rokas · Torre 2 · calle',-423,-6536,182.59,-22.75,-13],
  ['street-centro-rokasdos-detail','Rokas · Torre 2 · detalle',-413,-6517,195.01,-114.8,-15],
  ['C3-greenpark','Green Park · Torre 300',-595,-6385,174,-155,25,84],
  ['street-centro-greenpark','Green Park · Torre 300 · calle',-597,-6382,99.71,-177.48,-24],
  ['street-centro-greenpark-detail','Green Park · Torre 300 · detalle',-587,-6396,84.51,163.44,-24],
  ['C3-micondado','Mi Condado',-296,-6388,202,161,24,90],
  ['street-centro-micondado','Mi Condado · calle',-297,-6386,95.87,-162.99,-22],
  ['street-centro-micondado-detail','Mi Condado · detalle',-295,-6383,111.83,159.83,-21],
  ['street-centro-condadotres','Torre 300',-306,-6336,215.41,-23.83,-17],
  ['street-centro-condadocinco','Torre 500',-207,-6361,143.68,164.63,-19],
  ['street-centro-florencia','Florencia 2',-789,-6105,55.92,-47.94,-9],
  ['street-centro-discovery','Discovery Center',-596,-6045,99.37,83.23,-3],
  ['C3-condadosur','Condado del Rey',-479,-6311,712,-85,39,80],
  ['C3-rokas','Rokas',-390,-6544,375,-165,27,107],
  ['C3-altas','Las torres',-338,-6322,367,2,21,100],
  ['C3-granestacion','La Gran Estación',1491,-6288,338,84,30,27],
  ['street-centro-granestacion','La Gran Estación · calle',1440,-6290,92.78,-103.74,-3],
  ['street-centro-granestacion-detail','La Gran Estación · detalle',1411,-6284,29.95,-103.57,-5],
  ['C3-agora','Plaza Agora',286,-4417,251,107,35,32],
  ['street-centro-agora','Plaza Agora · calle',306,-4412,28.4,81.18,-9],
  ['street-centro-agora-detail','Plaza Agora · detalle',324,-4456,36.54,105.95,-5],
  ['C3-metroplaza','Metro Plaza',1110,-4679,141,14,28,41],
  ['street-centro-metroplaza','Metro Plaza · calle',1074,-4641,42.7,-39.14,-8],
  ['street-centro-metroplaza-detail','Metro Plaza · detalle',1072,-4632,29.35,-63.43,-8],
  ['C3-octubre','Arrocha · 12 de Octubre',971,-4631,131,-87,28,47],
  ['street-centro-octubre','Arrocha · 12 de Octubre · calle',937,-4641,39.64,-105.89,-5],
  ['street-centro-octubre-detail','Arrocha · 12 de Octubre · detalle',962,-4620,36,-35.91,-6],
  ['C3-libertad','Liberty Plaza',892,-4846,94,-6,30,52],
  ['street-centro-libertad','Liberty Plaza · calle',882,-4820,31.5,-22.29,-8],
  ['street-centro-libertad-detail','Liberty Plaza · detalle',909,-4825,38.49,-35.36,-9],
  ['C3-edificiobolivar','Edificio Bolívar',324,-4919,135,-72,28,32],
  ['street-centro-edificiobolivar','Edificio Bolívar · calle',323,-4918,33.18,-84.81,-3],
  ['street-centro-edificiobolivar-detail','Edificio Bolívar · detalle',314,-4931,26.39,-130.36,-6],
  ['C3-hatopintado','Plaza Hato Pintado',1295,-4221,152,28,47,31],
  ['street-centro-hatopintado','Plaza Hato Pintado · calle',1293,-4212,43.49,-24.78,-9],
  ['street-centro-hatopintado-detail','Plaza Hato Pintado · detalle',1295,-4208,32.01,-3.87,-10],
  ['street-centro-medcom','Grupo Medcom',1128,-4584,47.3,-23,-8],
  ['street-centro-pnpatio','Porche en Pueblo Nuevo',551,-4565,25.7,-48.24,-7],
  ['street-centro-pncalle','Porche y jardín',552,-4411,12.6,-118.61,-6],
  ['C3-pueblonuevo','Pueblo Nuevo',1028,-5346,895,68,39,45],
  ['C3-octubrecorredor','12 de Octubre',965,-4689,592,-47,39,38],
  ['C3-transistmica','Vía Transístmica',445,-5280,657,-16,36,40],
  ['S1-smestacion','Estación San Miguelito',1616,-6693,189,-143,26,28],
  ['street-centro-smestacion','Estación San Miguelito · calle',1573,-6696,37.77,-92.92,-9],
  ['street-centro-smestacion-detail','Estación San Miguelito · detalle',1574,-6690,40.91,-49.09,-14],
  ['S1-elfuerte','El Fuerte',1529,-6563,165,-117,27,31],
  ['street-centro-elfuerte','El Fuerte · calle',1481,-6549,34.63,-75.4,-9],
  ['street-centro-elfuerte-detail','El Fuerte · detalle',1482,-6566,27.94,-109.09,-10],
  ['S1-machetazo','El Machetazo',1344,-6575,263,-72,27,32],
  ['street-centro-machetazo','El Machetazo · calle',1424,-6573,29,123.69,-6],
  ['street-centro-machetazo-detail','El Machetazo · detalle',1419,-6556,40.53,34.88,-7],
  ['S1-lascolinas','Las Colinas',1992,-6776,163,44,30,34],
  ['street-centro-lascolinas','Las Colinas · calle',1963,-6733,25.2,-28.61,-6],
  ['street-centro-lascolinas-detail','Las Colinas · detalle',2036,-6751,36.88,-11,-6],
  ['S1-paris','Paris',1171,-6234,175,26,34,21],
  ['street-centro-paris','Paris · calle',1209,-6204,22.5,32.28,-3],
  ['street-centro-paris-detail','Paris · detalle',1186,-6188,21.52,27.76,-4],
  ['S1-multi18','Multi-18',2257,-6778,130,17,41,29],
  ['street-centro-multi18','Multi-18 · calle',2232,-6760,20.29,-49.09,-12],
  ['street-centro-multi18-detail','Multi-18 · detalle',2236,-6781,18,-156.37,-14],
  ['S1-centimall','Cincuentenario',1011,-6766,101,142,28,38],
  ['street-centro-centimall','Cincuentenario · calle',1014,-6781,33.99,169.38,-6],
  ['street-centro-centimall-detail','Cincuentenario · detalle',1025,-6781,37.4,138.1,-4],
  ['street-centro-smtechada','Plataforma y techo',1622,-6703,35.07,149.64,-15],
  ['street-centro-smtamek','Depósito Tamek',1522,-6459,32.64,-98.47,-5],
  ['street-centro-smmateriales','Super Materiales',901,-6817,19.1,176.99,-5],
  ['street-centro-smcasa','Porche y verja',1925,-6157,13.43,-26.57,-3],
  ['street-centro-smdetalles','Envases y Detalles',1555,-6393,33.84,-62.76,-5],
  ['S1-victoriano','Victoriano Lorenzo',1617,-6492,957,-63,42,42],
  ['S1-iturralde','Mateo Iturralde',2304,-6481,637,62,36,59],
  ['C4-monteoscuro','Plaza Monte Oscuro',2050,-6114,124,141,31,23],
  ['street-centro-monteoscuro','Plaza Monte Oscuro · calle',2039,-6124,33.5,-141.07,-4],
  ['street-centro-monteoscuro-detail','Plaza Monte Oscuro · detalle',2055,-6118,29.01,175.07,-6],
  ['C4-terrano','P.H. Terrano Plaza',1611,-5087,88,34,29,33],
  ['street-centro-terrano','P.H. Terrano Plaza · calle',1616,-5074,21.42,26.57,-20],
  ['street-centro-terrano-detail','P.H. Terrano Plaza · detalle',1614,-5075,26.2,-30.83,-17],
  ['C4-arcom','Arcom',1843,-5304,128,54,28,25],
  ['street-centro-arcom','Arcom · calle',1861,-5298,29.38,62.07,-10],
  ['street-centro-arcom-detail','Arcom · detalle',1860,-5286,21.61,8.13,-11],
  ['C4-fanny','Plaza Fanny',1947,-5319,92,-132,30,21],
  ['street-centro-fanny','Plaza Fanny · calle',1942,-5323,23.85,-125.41,-6],
  ['street-centro-fanny-detail','Plaza Fanny · detalle',1949,-5331,23.92,170.86,-7],
  ['C4-discoveryra','Discovery Center',1808,-4649,119,14,34,20],
  ['street-centro-discoveryra','Discovery Center · calle',1820,-4632,27.32,33.55,-5],
  ['street-centro-discoveryra-detail','Discovery Center · detalle',1809,-4627,31.08,2.58,-9],
  ['street-centro-terranolado','Terrano · lateral',1622,-5086,27.67,69.01,-15],
  ['street-centro-rapatio','Patio y alero',1987,-6115,28.79,-162.39,-5],
  ['street-centro-ragalera','Cubierta y patio',1619,-4546,18.46,22.38,-5],
  ['C4-riooeste','Río Abajo · oeste',1788,-5324,849,-92,49,36],
  ['C4-rioalto','Río Abajo · ladera',1714,-5094,359,10,37,33],
  ['C4-sancristobal','Plaza San Cristóbal',3402,-6399,134,65,31,34],
  ['street-centro-sancristobal','Plaza San Cristóbal · calle',3398,-6427,21.99,136.85,-4],
  ['street-centro-sancristobal-detail','Plaza San Cristóbal · detalle',3420,-6397,36.98,122.83,-4],
  ['C4-gaudiano','Plaza Gaudiano',2247,-5003,80,-45,34,13],
  ['street-centro-gaudiano','Plaza Gaudiano · calle',2283,-4951,23.35,43.26,0],
  ['street-centro-gaudiano-detail','Plaza Gaudiano · detalle',2288,-4954,24.08,-4.76,0],
  ['C4-satelite','El Satélite',3533,-6039,125,49,36,15],
  ['street-centro-satelite','El Satélite · calle',3547,-6041,14.04,85.91,1],
  ['street-centro-satelite-detail','El Satélite · detalle',3549,-6045,17.8,141.84,0],
  ['C4-losyoses','P.H. Los Yoses',3096,-5613,159,84,29,19],
  ['street-centro-losyoses','P.H. Los Yoses · calle',3060,-5596,22.42,-65.77,-12],
  ['street-centro-losyoses-detail','P.H. Los Yoses · detalle',3100,-5630,24.56,177.61,-12],
  ['C4-policenter','Poli Center',2831,-5861,121,3,31,20],
  ['street-centro-policenter','Poli Center · calle',2860,-5868,35.7,151.26,-8],
  ['street-centro-policenter-detail','Poli Center · detalle',2862,-5867,39.55,99.7,-8],
  ['C4-banconalra','Banco Nacional · Río Abajo',2234,-4933,83,-20,33,14],
  ['street-centro-banconalra','Banco Nacional · Río Abajo · calle',2243,-4923,19.13,47.12,-3],
  ['street-centro-banconalra-detail','Banco Nacional · Río Abajo · detalle',2232,-4920,28.64,-5.55,-7],
  ['C4-santiagoapostol','Santiago Apóstol',2850,-5950,112,-99,32,19],
  ['street-centro-santiagoapostol','Santiago Apóstol · calle',2841,-5952,13.89,-30.26,0],
  ['street-centro-santiagoapostol-detail','Santiago Apóstol · detalle',2858,-5937,16.5,14.04,-2],
  ['street-centro-panaglass','Panaglass',2741,-5495,32.3,-3.58,-7],
  ['street-centro-carbone','Empresas Carbone',2669,-5586,25.57,120.58,-2],
  ['street-centro-repuestosra','Repuestos Mundiales',3374,-5807,33.37,44.41,-7],
  ['street-centro-raporton','Verja y cubierta',2475,-5884,24.12,48.45,-6],
  ['C4-rioeste','Río Abajo · este',2850,-5706,1012,62,49,39],
  ['C4-rioindustrial','Río Abajo · talleres',2732,-5554,438,-17,42,34],
  ['C4-portobelo','Plaza Portobelo',2163,-4762,175,-114,35,15],
  ['street-centro-portobelo','Plaza Portobelo · calle',2127,-4777,41.59,-112.78,-7],
  ['street-centro-portobelo-detail','Plaza Portobelo · detalle',2166,-4774,54.15,-149.82,-5],
  ['C4-espanauno','P. H. Plaza España I',1665,-4419,123,-43,30,26],
  ['street-centro-espanauno','P. H. Plaza España I · calle',1655,-4435,39.82,-150.8,-12],
  ['street-centro-espanauno-detail','P. H. Plaza España I · detalle',1648,-4431,41.02,-123.15,-18],
  ['C4-victorianoph','P.H. Victoriano Lorenzo',1689,-4439,124,8,34,26],
  ['street-centro-victorianoph','P.H. Victoriano Lorenzo · calle',1675,-4453,36.35,-137.77,-11],
  ['street-centro-victorianoph-detail','P.H. Victoriano Lorenzo · detalle',1685,-4463,37.54,-172.05,-11],
  ['C4-universal','Iglesia Universal',3522,-5805,110,-131,37,14],
  ['street-centro-universal','Iglesia Universal · calle',3516,-5812,40.49,-144.47,-5],
  ['street-centro-universal-detail','Iglesia Universal · detalle',3516,-5812,34.63,-154.18,-6],
  ['C4-autocentro','Auto Centro Santa Elena',3612,-5175,99,30,36,9],
  ['street-centro-autocentro','Auto Centro Santa Elena · calle',3612,-5165,18.02,-3.71,-6],
  ['street-centro-autocentro-detail','Auto Centro Santa Elena · detalle',3625,-5176,30.2,96.27,-6],
  ['C4-asuncion','Nuestra Señora de la Asunción',2972,-4226,88,58,29,12],
  ['street-centro-asuncion','Nuestra Señora de la Asunción · calle',2972,-4221,47.38,6.07,-4],
  ['street-centro-asuncion-detail','Nuestra Señora de la Asunción · detalle',2970,-4226,29.1,-108.93,-8],
  ['C4-balboamercado','Súper 99 Balboa',3670,-5911,125,-123,33,15],
  ['street-centro-balboamercado','Súper 99 Balboa · calle',3663,-5928,42.22,-163.45,-6],
  ['street-centro-balboamercado-detail','Súper 99 Balboa · detalle',3656,-5921,39.93,-131.06,-7],
  ['C4-desedas','P.H. De Sedas',1996,-4653,107,-172,30,19],
  ['street-centro-desedas','P.H. De Sedas · calle',1983,-4670,34.34,-142.8,-10],
  ['street-centro-desedas-detail','P.H. De Sedas · detalle',1989,-4675,41.12,-163.48,-9],
  ['street-centro-futuro','Plaza Futuro',3731,-6000,27.5,-129.1,-5],
  ['street-centro-litografico','Centro Litográfico',3078,-4790,24.23,-1.8,-5],
  ['street-centro-autopartes','Auto Partes Ancón',2909,-4660,29.08,-33.24,-4],
  ['street-centro-portallefevre','Portales de viviendas',1484,-4215,25.94,139.21,-5],
  ['C4-lefevrenorte','Parque Lefevre · norte',3117,-5027,1107,60,51,38],
  ['C4-viaespanalefevre','Vía España · Parque Lefevre',1814,-4527,552,72,41,37],
  ['C3-viasbetania','Betania · vías',-1476,-2860,312,45,41,34],
  ['street-centro-viasbetania','Tumba Muerto · paso elevado',-1486,-2854,41.34,-60.95,-5],
  ['street-centro-viasbetania-detail','Tumba Muerto · parada',-84,-6207,10.44,-106.7,-1],
  ['C3-viaspueblo','Pueblo Nuevo · vías',448,-5090,398,105,44,38],
  ['street-centro-viaspueblo','12 de Octubre · paso peatonal',311,-5098,23.29,-64.54,-3],
  ['street-centro-viaspueblo-detail','12 de Octubre · Medcom',1088,-4549,22.49,69.15,-2],
  ['street-centro-viadutoalfaro','Ricardo J. Alfaro · travesía',-1485,-2853,34.1,-91.68,-4],
  ['street-centro-lucesbetania','Betania · semáforos',-659,-4653,33.26,173.09,-2],
  ['street-centro-acerasescala','Betania · sombra junto a la calle',-1647,-4741,41.25,5.57,-3],
  ['street-centro-crucejuanpablo','Juan Pablo II · cruce',-1210,-2296,27.03,-87.88,-2],
  ['street-centro-pueblocalle','Pueblo Nuevo · vereda',849,-4310,26.42,37.3,-2],
  ['street-centro-agoracalle','Plaza Ágora · acceso',348,-4436,31.32,-26.57,-2],
  ['street-centro-cincobetania','Super 99 · calzada',-536,-4537,45.03,53.13,-2],
  ['street-centro-alfaroparque','Caminos de Betania',-1235,-5853,49.31,29.17,-3],
  ['street-centro-arbolesbetania','Betania · arbolado',-138,-6426,35.05,-143.13,-3],
  ['street-centro-viapueblo','Pueblo Nuevo · estación',1311,-6323,44.97,32.28,-2],
  ['S1-viasmiguelito','San Miguelito · vías',1559,-6718,371,38,46,42],
  ['street-centro-viasmiguelito','Domingo Díaz · enlace',1556,-6719,30.53,-43.67,-5],
  ['street-centro-viasmiguelito-detail','Domingo Díaz · parada',870,-6839,15.01,-126.87,-2],
  ['street-centro-elevadomiguelito','Domingo Díaz · elevado',1723,-6712,88.4,80.22,-3],
  ['street-centro-puentemiguelito','San Miguelito · pasarela',1196,-6764,25.19,-163.74,-7],
  ['street-centro-paradamiguelito','Domingo Díaz · marquesina',2593,-6558,18.45,49.4,-2],
  ['street-centro-machetazovia','El Machetazo · acceso',1500,-6519,30.67,11.31,-4],
  ['street-centro-eluertevia','El Fuerte · frente',1431,-6590,31.09,14.93,-3],
  ['street-centro-corredormulti','Multi-18 · pendiente',2177,-6703,66.47,-66.91,-4],
  ['street-centro-barriomiguelito','Barrio de Victoriano Lorenzo',2188,-6136,26.42,-114.62,-2],
  ['street-centro-puentepeatonalmiguelito','Domingo Díaz · cruce',1787,-6720,32.68,100.62,-5],
  ['S1-vistapuentes','Domingo Díaz · confluencia',1680,-6718,256,-92,20,45],
  ['C4-viasrio','Vía España · Parque Lefevre',3598,-5947,316,-59,36,25],
  ['street-centro-viasrio','Vía España · pasarela',3644,-5964,24.9,-46.64,-6],
  ['street-centro-viasrio-detail','Río Abajo · rampa',1612,-5067,26.99,105.07,-4],
  ['street-centro-balboavia','Súper 99 · puente peatonal',3639,-5944,39.05,107.97,-5],
  ['street-centro-gaudianovia','Plaza Gaudiano · cruce',2307,-4921,15.02,-143.13,-3],
  ['street-centro-banconalvia','Río Abajo · acera del banco',2279,-4918,24.06,-73.07,-2],
  ['street-centro-terrafrente','Terrano Plaza · acera',1610,-5072,15.59,45,-4],
  ['street-centro-terralateral','Terrano Plaza · desnivel',1621,-5071,36.37,-50.6,-5],
  ['street-centro-asuncionvia','Parque Lefevre · calle',2977,-4222,23.01,90,-2],
  ['street-centro-paradario','Cincuentenario · parada',3719,-5636,15.25,-113.2,-3],
  ['street-centro-satellitevia','El Satélite · vía',3597,-6029,39.8,-139.09,-4],
  ['street-centro-sevillavia','Plaza España · acera',1659,-4444,33.55,-137.49,-14],
  ['street-centro-cincuentenarioelevado','Avenida Cincuentenario · elevado',3594,-5922,36.86,-67.62,-4],
  ['street-centro-viaespanacruce','Vía España · paso y parada',3308,-5708,44.65,-97.77,-6],
  ['street-centro-accesodiscovery','Discovery · vereda',1815,-4637,63.05,43.07,-3],
  ['C4-accesorio','Río Abajo · accesos',2263,-4923,311,25,32,33],
  ['C3-enlacealfaro','Tumba Muerto · accesos',-1489,-2854,205,18,27,34],
  ['street-centro-alfaropaso','Tumba Muerto · vigas',-1489,-2854,40,-90,-4],
  ['street-centro-alfaropaso-detail','Tumba Muerto · calzada',-1489,-2854,40,70,-5],
  ['street-centro-alfarorampa','Tumba Muerto · rampa',-1498,-2799,74.4,-14.04,-4],
  ['street-centro-bolivareste','Simón Bolívar · enlace este',-857,-2875,42.48,-105.33,-4],
  ['street-centro-bolivarbajo','Simón Bolívar · bajo el paso',-860,-2878,36.48,166.45,-6],
  ['street-centro-bolivarsur','Simón Bolívar · paso sur',-1406,-2055,40.9,107.1,-4],
  ['street-centro-puentecalle80','Calle 80 B Oeste',19,-6378,41.36,-117.73,-5],
  ['street-centro-pasoamistad','Avenida de la Amistad',-2760,-3659,14.99,-6.93,-5],
  ['C3-vistabolivar','Simón Bolívar · pasos',-1405,-2052,219,50,25,31],
  ['C3-vistacruces','Amistad y Camino de Cruces',-2761,-3660,117,142,24,32],
  ['street-centro-amistadacceso','Avenida de la Amistad · acceso',-2745,-3666,94.17,121.49,-5],
  ['street-centro-pasoaltocalle','Calle 80 B Oeste · rampa',18,-6379,57.49,-102.09,-5],
  ['S1-plazanorte','Plaza Norte',-794,-7868,142,-104,29,45],
  ['street-centro-plazanorte','Plaza Norte · Calle',-799,-7861,48.19,-91.19,-5],
  ['street-centro-plazanorte-detail','Plaza Norte · Detalle',-787,-7877,34.43,-110.56,-7],
  ['S1-skyplaza','Sky Plaza',-845,-7810,129,-149,29,42],
  ['street-centro-skyplaza','Sky Plaza · Calle',-851,-7821,32.37,-97.13,-5],
  ['street-centro-skyplaza-detail','Sky Plaza · Detalle',-832,-7822,42.88,-159.44,-5],
  ['S1-midtown','Midtown Plaza',803,-6905,134,18,31,39],
  ['street-centro-midtown','Midtown Plaza · Calle',805,-6903,35.31,-55.41,-4],
  ['street-centro-midtown-detail','Midtown Plaza · Detalle',804,-6904,30.96,29.05,-4],
  ['S1-avinon','P.H. Aviñón Towers',858,-6938,183,48,21,62.1],
  ['street-centro-avinon','P.H. Aviñón Towers · Calle',863,-6937,81.73,10.44,-19],
  ['street-centro-avinon-detail','P.H. Aviñón Towers · Detalle',866,-6936,48.4,44.09,-23],
  ['S1-limajores','Residencias de Limajo',-91,-7912,102,-47,24,72.8],
  ['street-centro-limajores','Residencias de Limajo · Calle',-95,-7908,35.78,-36.87,-12],
  ['street-centro-limajores-detail','Residencias de Limajo · Detalle',-82,-7910,51.93,-13.5,-8],
  ['S1-plazaverbo','Plaza Verbo de Dios',3090,-6716,143,-61,22,56],
  ['street-centro-plazaverbo','Plaza Verbo de Dios · Calle',3101,-6710,44.85,-58.82,-8],
  ['street-centro-plazaverbo-detail','Plaza Verbo de Dios · Detalle',3099,-6709,32.6,64.23,-9],
  ['S1-rinconlocal','Rincón de Lo Nuestro',1242,-7811,104,-41,26,51.2],
  ['street-centro-rinconlocal','Rincón de Lo Nuestro · Calle',1246,-7808,32.69,33.69,-7],
  ['street-centro-rinconlocal-detail','Rincón de Lo Nuestro · Detalle',1247,-7811,20.77,140.91,-7],
  ['S1-cochezsm','Cochez y Cía.',1231,-7677,177,62,25,56],
  ['street-centro-cochezsm','Cochez y Cía. · Calle',1259,-7667,37.83,52.52,-2],
  ['street-centro-cochezsm-detail','Cochez y Cía. · Detalle',1264,-7673,25.16,118.61,-5],
  ['S1-viasamelia','Amelia Denis de Icaza',-796,-7844,445,-79,30,48],
  ['street-centro-viasamelia','Amelia Denis de Icaza · Calle',-581,-7953,13.04,-94.4,-1],
  ['street-centro-viasamelia-detail','Amelia Denis de Icaza · Detalle',1573,-7048,27.13,21.8,-7],
  ['E1-matisse','P.H. Matisse',5189,-4367,440,7,10,125],
  ['street-centro-matisse','Matisse · alzado sur',5188,-4364,100.53,28.27,-40],
  ['street-centro-matisse-detail','Matisse · entrada',5190,-4346,50.16,-32.27,-11],
  ['E1-regalia','Regalia',5006,-4304,403,16,9,111],
  ['street-centro-regalia','Regalia · terrazas',5006,-4292,71.86,5.29,-41],
  ['street-centro-regalia-detail','Regalia · vestíbulo',5007,-4290,43.13,-40.06,-10],
  ['E1-matisse-terrazas','Matisse · balcones',5189,-4365,86,34,12,118],
  ['E1-regalia-terrazas','Regalia · cintas azules',5007,-4289,75,13,11,109],
  ['E1-matisse-remate','Matisse · remate',5188,-4370,106,52,31,226],
  ['E1-regalia-remate','Regalia · remate',5006,-4304,97,13,30,196],
  ['street-centro-matisse-sombra','Matisse · paneles ondulados',5191,-4343,33.05,-2.37,-13],
  ['street-centro-matisse-esquina','Matisse · la esquina',5208,-4348,30.49,38.27,-15],
  ['street-centro-regalia-panel','Regalia · acceso',5004,-4292,65.25,-1.19,-12],
  ['street-centro-regalia-lado','Regalia · fachada este',5021,-4297,29.35,26.4,-19],
  ['S1-transfer','San Miguelito · Transfer',1520,-6670,375,152,28],
  ['S1-viaduct','San Miguelito · Viaduct',1479,-6648,205,-33,12],
  ['N1-station','Villa Zaita · Metro',-792,-12148,223,103,22],
  ['S3-line','Los Andes · Line 1',1232,-8760,470,-27,22],
  ['E2-pedregal','Pedregal · Line 2',9977,-9939,231,57,19],
  ['C3-line','12 de Octubre · Line 1',288,-5176,415,44,24],
  ['Z2-americasarco','Américas · arco sobre el Canal',-4939.12,2960.62,964,39,19.5,48],
  ['Z2-americasmapa','Américas · de orilla a orilla',-4830,2916,1590,23.2,53,40],
  ['Z2-americastrama','Américas · vigas y celosía',-4939,2960,363,59,17,83],
  ['Z2-americaspila','Américas · apoyo del vano',-5102,3028,133,-19,22,38],
  ['Z2-americasluz','Américas · luz central',-4939,2960,530,-149,6,56],
  ['Z2-americasacceso','Américas · acceso de Balboa',-4340,2705,751,103,21,28],
  ['street-puentes-americasarco','Américas · en dirección a Balboa',-5091.638,3021.607,89.973,-67.183,-3.523,61.856],
  ['street-puentes-americasarco-detail','Américas · bajo el arco',-4953.549,2963.954,99.962,-67.339,-3.657,67.301],
  ['street-puentes-americasregreso','Américas · hacia Arraiján',-4929.268,2957.381,184.64,112.661,-1.779,65.059],
  ['street-puentes-americasanden','Américas · baranda y pasarela',-4803.62,2909.4,49.905,112.721,-1.551,65.201],
  ['street-puentes-americasoeste','Américas · desde Veracruz',-5372.041,3139.899,244.858,-67.183,-3.248,38.453],
  ['street-puentes-americaseste','Américas · desde Panamá',-4252.653,2674.891,184.754,112.661,-2.677,31.606],
  ['street-puentes-americasportal','Américas · pórtico de acero',-4975.296,2976.598,65.067,112.661,-4.765,68.629],
  ['street-puentes-americasagua','Américas · navegación',-4939,2960,249.206,-157.2,-10.345,4.25],
  ['street-puentes-americaspie','Américas · al pie de la pila',-5102,3028,90.406,-152.835,-19.112,4.4],
  ['street-puentes-americasbajo','Américas · desde el agua',-4939,2960,114.605,23.268,-18.229,4.15],
  ['street-puentes-americaseje','Américas · torres del arco',-4939,2960,420.136,-83.206,-8.211,5],
  ['Z2-east','Américas · East',-4838,2918,1120,112.7,13],
  ['Z2-west','Américas · West',-4838,2918,1140,-67.3,13],
  ['Z2-deck','Américas · Deck',-4914,2949,96,-67.4,1.1],
  ['Z2-channel','Américas · Channel',-4933,2930,570,22.6,7],
  ['Z2-arch','Américas · Arch',-4880,2935,430,152,7,70],
  ['street-americas-portal','Puente de las Américas · Pórtico oeste',-5118.75,3039.05,52.53,-65.99,-8,62.17],
  ['street-americas-arch','Puente de las Américas · Bajo el arco',-4922.71,2955.77,55.90,-64.81,-10,68.55],
  ['Z4-centenariotorres','Centenario · torres y tirantes',-12632,-6788,1060,51.2,15,115],
  ['Z4-centenariomapa','Centenario · orillas y carretera',-12669,-6739,1500,48.8,56,103],
  ['Z4-centenariored','Centenario · diagrama de los cables',-12669,-6739,696,-133,7,122],
  ['Z4-centenariolado','Centenario · tablero doble',-12632,-6788,706,79,21,111],
  ['Z4-centenariovalle','Centenario · los dos accesos',-12669,-6739,1100,134,20,100],
  ['Z4-centenariocima','Centenario · coronación',-12783,-6618,173,82,28,187],
  ['street-puentes-centenariotorres','Centenario · hacia la capital',-12681.618,-6719.243,233.94,-41.726,-1.776,111.129],
  ['street-puentes-centenariotorres-detail','Centenario · anclajes',-12750.455,-6647.311,65.789,-41.726,-10.555,111.679],
  ['street-puentes-centenariocentro','Centenario · desde el vano',-12502.811,-6919.749,233.943,-41.726,-1.806,112.185],
  ['street-puentes-centenarioregreso','Centenario · en dirección oeste',-12650.387,-6781.946,254.716,138.235,-0.49,111.323],
  ['street-puentes-centenarioeste','Centenario · primera torre',-12519.937,-6933.283,259.856,138.235,-1.982,106.501],
  ['street-puentes-centenariooeste','Centenario · borde del bosque',-12833.294,-6554.417,254.496,-40.254,-1.716,106.411],
  ['street-puentes-centenariopie','Centenario · bajo el tablero',-12743,-6664,112.623,129.958,-30.997,48],
  ['street-puentes-centenariobanco','Centenario · estribo occidental',-12790,-6612,21.889,-15.945,-3.824,111.54],
  ['street-puentes-centenariocauce','Centenario · corte del Canal',-12658,-6748,293.052,-128.472,-12.494,32.6],
  ['street-puentes-centenarioagua','Centenario · desde el Canal',-12670,-6737,316.443,53.796,-11.742,32.6],
  ['street-puentes-centenarioperfil','Centenario · costillas y ménsulas',-12662,-6743,101.15,27.929,-21.761,40.5],
  ['Z4-centenarioabanico','Centenario · abanico occidental',-12783,-6618,347,55,1.2,145],
  ['Z4-centenariocable','Centenario · tirantes de la orilla este',-12467,-6970,261,-141,1.5,160],
  ['Z4-centenarioancla','Centenario · silla del tirante',-12789,-6610,111,99,20,113],
  ['Z4-centenariobosque','Centenario · ladera del acceso',-13026,-6425,392,-61,22,82],
  ['Z4-centenarioguia','Centenario · sobre la vía',-12777,-6637,317,134,14,141],
  ['Z4-east','Centenario · East',-12669,-6739,1150,139,15],
  ['Z4-west','Centenario · West',-12669,-6739,1150,-41,15],
  ['Z4-deck','Centenario · Deck',-12591,-6821,110,-41.7,1.3],
  ['Z4-channel','Centenario · Channel',-12669,-6790,730,48.5,10],
  ['C4-torre','Panamá Viejo · Mirador',3820.74,-4059.18,85,-105,10,22],
  ['C4-arcos','Panamá Viejo · Campanario',3820.74,-4059.18,107,39,26,21],
  ['H2-francisco','San Francisco de Asís · Plaza',-1448,1853,92,-96,12,18],
  ['H2-wing','San Francisco de Asís · Coast',-1402,1860,188,138,35,10],
  ['H3-bovedas','Las Bóvedas · Baluarte de Chiriquí',-1312.4,2257.9,120.7,-38.7,17.3,4],
  ['street-bovedas','Las Bóvedas · Frente',-1303.6,2242.5,26,-44.3,-1.2],
  ['street-bovedas-detail','Las Bóvedas · Puertas',-1302.4,2253.1,13.5,-89.9,-2],
  ['street-escalinata','Plaza de Francia · Escalinata',-1335.9,2271.9,26.5,-164.6,-3.4],
  ['H3-baluarte','Las Bóvedas · Mirador del baluarte',-1323.4,2274.9,23.6,38.1,4.9,6.6],
  ['H3-paseohuertas','Paseo Esteban Huertas · Pérgola',-1276.9,2158.9,23.3,33.1,0.6,7.3],
  ['H3-jardinfrancia','Plaza de Francia · Jardín',-1332.4,2230.9,43.2,94.3,21.7,1],
  ['street-jardinfrancia','Plaza de Francia · Plaza',-1326.4,2227.9,35.8,-153.4,-1.5],
  ['street-palaciojusticia','Antiguo Palacio de Justicia · Frente',-1305.4,2192.9,33.8,-63.4,-6.7],
  ['street-casasfrancia','Plaza de Francia · Casas del norte',-1325.4,2168.9,22.9,-27.7,-9.9],
  ['street-embajadafrancia','Embajada de Francia · Pórtico',-1353.4,2186.9,24.2,16.9,-7],
  ['H3-plazafrancia','Plaza de Francia · Obelisco',-1322.4,2276,85,150,27,6],
  ['street-plazafrancia','Plaza de Francia · Paseo',-1320.4,2276,21,172,-14],
  ['street-plazafrancia-detail','Plaza de Francia · Pedestales',-1320.9,2274.4,13.2,178,-5],
  ['Z3-cocolicanal','Cocolí · Vuelo sobre las cámaras',-7518,-1203,1729,38,49,22],
  ['street-canal-cocolicanal','Cocolí · Paso sobre el agua',-7976.279,-1761.567,25.029,-52.267,2.748,30.23],
  ['street-canal-cocolicanal-detail','Cocolí · Frente a la compuerta',-7676.392,-1399.023,25.25,-139.452,-7.739,25.3],
  ['Z3-cocolitorre','Cocolí · Puesto de control',-7748,-1423,102,137,15,41],
  ['street-canal-cocolitorre','Cocolí · Cuerpo de control',-7748.19,-1423.01,48.769,172.231,-3.527,40.5],
  ['street-canal-cocolitorre-detail','Cocolí · Escalinata de acceso',-7746.59,-1429.32,12.175,-150.542,-4.381,30.15],
  ['Z3-cocolipresas','Cocolí · Nueve tinas',-7407,-1313,1695,-141,60,16],
  ['street-canal-cocolipresas','Cocolí · Al borde de la tina',-7241,-1211,19.216,-105.524,13.543,24],
  ['street-canal-cocolipresas-detail','Cocolí · Pretil de la cuenca',-7715.621,-1639.344,62.797,-109.447,3.195,30.3],
  ['Z3-cocolinaves','Cocolí · Ventilación de las naves',-7578,-1461,134,11,26,31],
  ['street-canal-cocolinaves','Cocolí · Galería de servicio',-7569.51,-1432.8,27.589,-3.701,-1.662,30.5],
  ['street-canal-cocolinaves-detail','Cocolí · Umbral y escalones',-7587.21,-1458.48,8.887,-73.054,-0.838,30.2],
  ['Z3-cocolitaller','Cocolí · Talleres del Pacífico',-7128,-689,158,144,32,15],
  ['street-canal-cocolitaller','Cocolí · Cargadero del lago',-7966.248,-1866.083,11.018,-107.482,-5.051,30.2],
  ['street-canal-cocolitaller-detail','Cocolí · Acceso del Pacífico',-7161.824,-655.702,11.645,110.605,-4.926,13.8],
  ['Z3-cocolivias','Cocolí · Circuito de servicio',-7691,-1435,441,-51,37,25],
  ['street-canal-cocolivias','Cocolí · Bajo los postes',-7854.28,-1549.14,23.008,38.22,1.445,30.23],
  ['street-canal-cocolivias-detail','Cocolí · Pavimento de la esclusa',-7922.47,-1768.91,11.941,81.32,2.784,30.23],
  ['Z3-cocolilago','Cocolí · Del lago a la primera esclusa',-7817,-1571,612,-144,38,27],
  ['Z3-cocolidarsena','Cocolí · Hacia el Pacífico',-7224,-824,594,49,27,16],
  ['Z3-cocolicierres','Cocolí · Compuertas rodantes',-7663,-1386,134,98,37,23],
  ['Z3-cocolicentral','Cocolí · Vista desde las tinas',-7488,-1172,916,-43,49,21],
  ['Z3-cocolialcance','Cocolí · Alineación completa',-7517,-1201,1994,133,68,28],
  ['Z3-cocolicasetas','Cocolí · Casetas del lago',-7938,-1914,199,0,28,30],
  ['Z3-cocolipabellones','Cocolí · Galerías y torre',-7749,-1404,182,119,26,36],
  ['street-canal-cocolibaja','Cocolí · Al nivel del agua',-7093.734,-660.111,36.418,-141.743,-8.686,8],
  ['street-canal-cocolisubida','Cocolí · Curva al pie de la pendiente',-7891.21,-1451.48,26.021,-52.173,-2.709,25.28],
  ['street-canal-cocolivolado','Cocolí · Mirador en voladizo',-7749,-1423.273,25.07,-162.641,-20.062,30.4],
  ['street-canal-cocoliescalera','Cocolí · Fondo de la galería',-7582.796,-1449.904,25.349,-70.178,-3.619,30.4],
  ['street-canal-cocolitorresur','Cocolí · Paso junto a la torre',-7745.285,-1418.561,41.548,31.304,-6.218,30.3],
  ['street-canal-cocolicanalalto','Cocolí · Desde la primera cámara',-7946.812,-1743.578,65.077,37.376,-2.642,25],
  ['street-canal-cocolipasarela','Cocolí · Cruce desde la ribera',-7983.397,-1756.059,15.312,-71.216,4.045,30.18],
  ['street-canal-cocolisegunda','Cocolí · Paso desde las tinas',-7929.62,-1765.381,15.218,106.492,3.919,30.18],
  ['street-canal-cocolicurva','Cocolí · El borde de la calzada',-7955.85,-1434.08,33.384,81.984,2.73,24.24],
  ['street-canal-cocolirampa','Cocolí · En la pendiente',-7864.72,-1472.79,27.083,-51.194,-4.511,27.52],
  ['street-canal-cocolipendiente','Cocolí · Tramo intermedio',-7321.98,-867.44,31.189,-141.851,6.277,21.59],
  ['Z3-cocolivertical','Cocolí · Bordes de las tinas',-7381,-1264,600,-122,46,19],
  ['Z3-cocolipaso','Cocolí · Ambos cruces',-7953,-1756,105,-133,28,28],
  ['street-canal-cocolipuertas','Cocolí · Acceso de maquinaria',-7577.65,-1442.67,10.906,-1.948,3.417,30.81],
  ['street-canal-cocolipatio','Cocolí · Paso de servicio',-7607.11,-1479.95,16.379,-112.1,1.574,30.2],
  ['Z3-cocolirampa','Cocolí · Patio compartido',-7884.53,-1932.26,36.891,-89.787,54.41,29.5],
  ['street-canal-cocolipodio','Cocolí · Galería azul',-7745.47,-1427.66,20.651,175.039,7.653,34.5],
  ['street-canal-cocoliparqueo','Cocolí · Llegada al edificio',-7750.15,-1430.36,15.232,-125.848,16.79,35],
  ['street-canal-cocoliarmario','Cocolí · Acceso de servicio',-7171.375,-684.757,7.524,-100.045,2.59,13.84],
  ['Z3-cocolientrada','Cocolí · Retorno del lago',-7958,-1931,596.467,-149.054,22.681,20],
  ['Z3-cocolimar','Cocolí · Retorno del Pacífico',-6915,-609,569.752,31.564,23.26,10],
  ['Z3-cocolipoza','Cocolí · Borde de la laguna',-7433,-1728,303.114,142.419,25.397,25],
  ['street-canal-cocolitalud','Cocolí · Vegetación en el talud',-7140,-1357,60.11,135.674,-0.477,19.5],
  ['street-canal-cocoliterraza','Cocolí · Terraza sobre el agua',-7741.16,-1428.49,13.429,179.742,6.199,32.45],
  ['street-canal-cocolibaranda','Cocolí · Paseo de servicio',-7742.47,-1430.4,6.565,-157.758,6.296,30.81],
  ['Z3-cocoliborde','Cocolí · Ladera y marquesina',-7881.25,-1457.096,81,-102.445,33.718,26.5],
  ['street-canal-cocoliborde','Cocolí · Bajo la marquesina',-7878.949,-1459.021,15.311,-57.684,-8.746,27.072],
  ['street-canal-cocoliborde-detail','Cocolí · Entrada del sur',-7257.275,-680.523,13.457,76.1,1.111,13.661],
  ['Z3-pedroequipos','Pedro Miguel · Grúa sobre rieles',-10214,-5279,81,-39.369,38.411,32],
  ['street-canal-pedroequipos','Pedro Miguel · Brazo de la grúa',-10213.62,-5278.91,20.768,-20.446,6.358,35.2],
  ['street-canal-pedroequipos-detail','Pedro Miguel · Máquina de remolque',-10210.32,-5215.99,6.358,-8.959,0.36,30.2],
  ['street-canal-pedrotren','Pedro Miguel · Tramo inferior',-10014.56,-5041.65,10.569,16.668,-1.789,21.02],
  ['Z3-pedrotren','Pedro Miguel · Entre dos cámaras',-10160,-5178,117.903,108.094,25.684,24.9],
  ['Z3-pedroladera','Pedro Miguel · De la avenida al Canal',-10137,-5212,912.893,-61.878,42.352,23.999],
  ['Z3-pedrodarsena','Pedro Miguel · Acceso por el lago',-10153,-5178,710.322,44.297,13.183,22.003],
  ['Z3-pedrovia','Pedro Miguel · Vías de servicio',-10065,-5280,742.34,137.925,49.206,23.001],
  ['street-canal-pedrovia','Pedro Miguel · Camino del mirador',-10371.11,-5501.18,19.694,-4.81,2.183,26.95],
  ['street-canal-pedrovia-detail','Pedro Miguel · Curva en la ladera',-10276.94,-5361.23,40.994,-158.487,-1.202,26.44],
  ['Z3-pedronaves','Pedro Miguel · Talleres del Canal',-10246,-5391,296.629,-42.227,33.102,29.002],
  ['street-canal-pedronaves','Pedro Miguel · Lado norte',-10329.37,-5482.64,20.806,-99.357,-7.984,27.46],
  ['street-canal-pedronaves-detail','Pedro Miguel · Portones del taller',-10230.16,-5380.86,22.646,-44.569,-4.66,25.46],
  ['street-canal-pedrococheras','Pedro Miguel · Galería sur',-10151.17,-5324.78,18.545,-17.885,-12.045,25.33],
  ['Z3-pedropatio','Pedro Miguel · Patios y depósitos',-9926,-5152,212.005,141.34,40.969,22.999],
  ['street-canal-pedropatio','Pedro Miguel · Al pie del talud',-9999.9,-5110.63,41.652,-123.414,5.787,30.9],
  ['street-canal-pedropatio-detail','Pedro Miguel · Entrada junto al patio',-10001,-5100,13.345,-77.005,1.288,24],
  ['Z3-pedroparadas','Pedro Miguel · Paradas de Esclusas',-10836,-6059,96.482,139.399,40.142,33.8],
  ['street-canal-pedroparadas','Pedro Miguel · Paso de cebra',-10836.9,-6051.04,11.165,42.201,2.978,34.88],
  ['street-canal-pedroparadas-detail','Pedro Miguel · Espera en Esclusas',-10836.34,-6065.1,9.886,-80.862,0.58,35.15],
  ['street-canal-pedrobomberos','Pedro Miguel · Marquesina de Bomberos',-10057.11,-5460.19,9.836,-51.741,3.381,24.55],
  ['street-canal-pedroparadasmirador','Pedro Miguel · Parada del mirador',-10370.52,-5554.92,10.109,121.608,4.71,29.33],
  ['Z3-pedroparadasavenida','Pedro Miguel · Avenida Omar Torrijos',-10419,-5514,419.715,165.5,44.465,29.001],
  ['Z3-pedrocasetas','Pedro Miguel · Talleres de la ribera',-10087,-5176,213.244,-29.993,36.219,23],
  ['Z3-pedrococheras','Pedro Miguel · Fila de portones',-10230,-5380,81,11.535,36.496,27],
  ['street-canal-pedropluma','Pedro Miguel · Pluma de la grúa',-10213.82,-5279.44,15.931,103.003,-11.698,28.99],
  ['street-canal-pedrotambor','Pedro Miguel · Cabrestantes',-10214.22,-5280.25,7.244,98.484,23.512,33.91],
  ['street-canal-pedroruedas','Pedro Miguel · Ruedas sobre la guía',-10211.47,-5215.99,8.254,-21.402,2.083,30.18],
  ['street-canal-pedrotraccion','Pedro Miguel · Tren de la ribera',-10182.35,-5245.61,7.86,-56.128,4.013,30.13],
  ['street-canal-pedroanden','Pedro Miguel · Riel inferior',-10015.06,-5041.09,8.425,-60.382,4.697,21.14],
  ['street-canal-pedrogable','Pedro Miguel · Vista del testero',-10007.857,-5125.019,19.125,-138.739,-2.667,25.71],
  ['street-canal-pedroretorno','Pedro Miguel · Detrás del almacén',-10004.125,-5129.059,22.589,-176.822,-9.546,21.754],
  ['street-canal-pedroumbral','Pedro Miguel · Escalera del patio',-10000.457,-5100.903,6.732,-38.533,5.122,24.181],
  ['street-canal-pedroterrazas','Pedro Miguel · La ladera en tres niveles',-9997.335,-5129.05,21.526,84.872,-7.155,21.019],
  ['street-canal-pedroriel','Pedro Miguel · Cruce y malla',-10365.839,-5504.672,14.164,-28.573,5.437,27.111],
  ['street-canal-pedroregreso','Pedro Miguel · Regreso de los rieles',-10369.711,-5505.18,16.326,48.24,5.476,27.322],
  ['street-canal-pedrosenda','Pedro Miguel · Cebra entre paradas',-10839.869,-6055.67,10.621,-50.268,5.023,34.57],
  ['street-canal-pedrollegada','Pedro Miguel · Hacia Esclusas',-10836.9,-6051.04,24.1,-148.52,5.071,35.88],
  ['street-canal-pedrosombra','Pedro Miguel · Sombra junto al Canal',-10366.5,-5578.5,11.573,145.62,5.952,29.6],
  ['street-canal-pedropuerta','Pedro Miguel · Patio del taller',-10151.17,-5324.78,8.411,127.17,1.499,25.54],
  ['street-canal-pedrocurso','Pedro Miguel · Taller del dique',-10238.02,-5378.94,29.025,45.182,-3.022,25.8],
  ['street-canal-pedroporton','Pedro Miguel · Patio junto a la cerca',-10329.31,-5481.88,16.304,-135.946,-3.094,27.51],
  ['street-canal-pedroescalera','Pedro Miguel · Descanso de la escalera',-10000.44,-5100.33,7.574,-16.874,4.999,24.58],
  ['Z3-pedro','Pedro Miguel · Twin locks',-10173,-5178,568,137,41,24],
  ['Z3-gates','Pedro Miguel · Pacific end',-10028,-5049,135,70,30,20],
  ['Z3-upper','Pedro Miguel · Upper approach',-10314,-5304,179,-113,24,28],
  ['Z3-lake','Lago Miraflores · Both banks',-9040,-4080,3310,134,52,16.82],
  ['Z3-inlet','Lago Miraflores · Pedro Miguel',-9935,-4970,412,132,23,17],
  ['Z3-outlet','Lago Miraflores · Miraflores',-8121,-3198,442,-42,23,17],
  ['Z3-gallery','Miraflores · Viewing decks',-7815,-3001,132,-22,16,26],
  ['Z3-miraflores','Miraflores · Casa de control',-7867.518,-2932.746,111,31,15,24],
  ['Z3-miracanal','Miraflores · Las dos vías',-7868.915,-2934.178,902,136,55,13],
  ['Z3-mirapanama','Miraflores · Desde el Pacífico',-7829.11,-2893.378,488,140,23,15],
  ['Z3-miralago','Miraflores · Desde el lago',-7931.764,-2998.598,497,-45,22,18],
  ['Z3-miratecho','Miraflores · Galería y remate',-7867.518,-2932.746,99,8,53,22],
  ['Z3-miramuro','Miraflores · Muro central',-7851.334,-2926.182,192,142,16,21],
  ['Z3-miracentro','Miraflores · Entre las compuertas',-7878.691,-2944.199,193,-135,42,17],
  ['Z3-miraplanta','Miraflores · Cámaras en planta',-7867.518,-2932.746,847,136,78,14],
  ['Z3-mirasur','Miraflores · Transición al mar',-7628.691,-2687.949,210,166,31,10],
  ['Z3-miranorte','Miraflores · Entrada del lago',-8111.931,-3183.27,206,-9,37,17],
  ['Z3-miravista','Miraflores · Mirador y vías',-7855.699,-2973.615,189,-123,24,20],
  ['street-canal-miraflores','Miraflores · frente de la casa',-7867.518,-2932.746,49.312,134.293,-6.451,23.18],
  ['street-canal-miraflores-detail','Miraflores · arcos y paso',-7875.461,-2945.184,10.724,115.259,-9.446,21.09],
  ['street-canal-miracanal','Miraflores · compuertas',-7859.1,-2961.35,25.085,120.628,19.322,26.5],
  ['street-canal-miracanal-detail','Miraflores · muelle superior',-7868.72,-2995.84,20.135,-142.265,-1.281,21.05],
  ['street-canal-riel','Miraflores · riel junto a la cámara',-7864.69,-2989.991,28.443,-145.833,-0.222,21.09],
  ['street-canal-riel-detail','Miraflores · locomotora',-7868.648,-2995.909,11.27,-170.95,-1.576,21.09],
  ['street-canal-miravista','Miraflores · desde el mirador',-7878.656,-2947.027,56.261,129.191,2.129,26.64],
  ['street-canal-miracruce','Miraflores · por el paso central',-7872.148,-2928.9,13.161,134.291,-2.351,21.09],
  ['street-canal-mirapasillo','Miraflores · pared y vía',-7884.771,-2947.208,10.093,-106.875,-10.273,21.09],
  ['street-canal-miralado','Miraflores · puertas desde la cubierta',-7856.415,-2972.917,29.73,-30.079,2.68,21.09],
  ['street-canal-mirapar','Miraflores · bajo la galería',-7857.14,-2924.514,11.982,148.256,-10.872,21.09],
  ['street-canal-miracarro','Miraflores · locomotora inferior',-7746.369,-2870.717,14.152,-167.711,-0.364,15.24],
  ['street-canal-miragua','Miraflores · desde el agua',-7861.547,-2958.13,70.384,46.747,-5.462,13.8],
  ['street-canal-mirakm','Miraflores · retorno sur',-7809.075,-2935.277,53.41,49.575,-4.769,15.24],
  ['street-canal-mirabisagra','Miraflores · puerta y apoyo',-7845.87,-2967.837,15.228,23.929,-22.388,12.12],
  ['street-canal-mirabisagra-detail','Miraflores · baranda y compuerta',-7847.302,-2966.44,10.667,75.258,10.26,21.1],
  ['street-canal-miracierre','Miraflores · encuentro de las hojas',-7860.259,-2959.387,33.527,42.92,-4.791,12.8],
  ['street-canal-mirapared','Miraflores · juntas de hormigón',-7880.432,-2957.868,43.952,-149.046,-5.051,13.83],
  ['street-canal-miravia','Miraflores · riel y cubierta',-7864.532,-2991.29,22.904,-147.959,0.876,21.09],
  ['Z3-mirador','Miraflores · Plaza y mirador',-7814,-3000,157,79,36,22.1],
  ['Z3-miracine','Miraflores · Cine y marquesina',-7760,-3005,108,157,32,17],
  ['Z3-miraportal','Miraflores · Acceso desde la avenida',-7802.172,-3013.263,139,130,24,18],
  ['street-canal-mirador','Miraflores · llegada al mirador',-7798.686,-3011.965,60.693,137.336,-15.765,9.61],
  ['street-canal-mirador-detail','Miraflores · arco y entrada principal',-7798.686,-3011.965,16.257,151.139,-22.152,20.87],
  ['street-canal-mirador-lado','Miraflores · desde la isleta',-7796,-3016,57.328,158.935,-13.61,9.61],
  ['street-canal-miracine','Miraflores · fachada del cine',-7774.37,-3025.58,40.96,-178.596,-9.471,9.56],
  ['street-canal-miracine-detail','Miraflores · pórtico del cine',-7774.803,-3023.73,5.227,-143.185,-1.644,10.13],
  ['street-canal-miracine-lado','Miraflores · vidrio y sombra',-7764.55,-3024.82,32.161,174.099,-13.742,9.96],
  ['street-canal-miracine-frente','Miraflores · desde las paradas',-7776.596,-3022.847,40.055,-173.453,-11.828,9.98],
  ['street-canal-miraentrada','Miraflores · puertas del mirador',-7802.46,-3016.3,6.342,149.241,-6.791,21.9],
  ['Z3-miraloma','Miraflores · Talud y escalinata',-7881,-3081,363,129,44,15],
  ['Z3-miracalle','Miraflores · Vial de acceso',-7785,-3052,193,117,48,10],
  ['Z3-mirataller','Miraflores · Los talleres',-7904,-3095,323,-54,47,20],
  ['Z3-miracresta','Miraflores · Edificios de la loma',-7960,-3167,123,113,31,22],
  ['Z3-miraseccion','Miraflores · Desde la entrada',-7890.21,-3099.21,328,134,37,17],
  ['street-canal-miraloma','Miraflores · avenida y escalinata',-7797.28,-3019.71,53.972,135.161,-10.904,10],
  ['street-canal-miraloma-detail','Miraflores · pie de los peldaños',-7787.18,-3034,31.024,139.242,-13.914,10.24],
  ['street-canal-miratalud','Miraflores · arboleda en pendiente',-7930.84,-3188.11,75.043,57.178,-3.721,10.13],
  ['street-canal-mirallegada','Miraflores · umbral principal',-7798.327,-3012.229,5.662,140.561,0.304,21.89],
  ['street-canal-miraregresa','Miraflores · hacia la plaza',-7769,-3055,47.223,-42.015,15.689,21.9],
  ['street-canal-mirataller','Miraflores · pabellón junto al camino',-7958,-3175,39.454,42.915,-1.031,21.87],
  ['street-canal-mirataller-detail','Miraflores · borde del taller',-7972.07,-3167.61,5.3,167.013,2.271,21.86],
  ['street-canal-mirapabellon','Miraflores · pabellones escalonados',-7952.23,-3190.37,58.291,77.866,-14.353,9.2],
  ['street-canal-mirapuesto','Miraflores · caseta y parada',-7832,-3028,15.033,-176.186,0.191,21.87],
  ['street-canal-miracalle','Miraflores · calle de acceso',-7762.77,-3048.15,44.777,-129.855,0.077,10.16],
  ['street-canal-miracalle-detail','Miraflores · junto a la parada',-7775.02,-3054.78,12.115,71.679,-0.624,10.048],
  ['street-canal-mirapaso','Miraflores · andén del cine',-7774.37,-3025.58,14.043,149.22,-5.853,10.018],
  ['street-canal-miraparking','Miraflores · estacionamientos',-7754,-3061,36.008,60.724,-1.214,9.517],
  ['street-canal-mirapeaton','Miraflores · cruce sobre la mediana',-7768.2,-3053,15.097,146.846,-1.131,9.822],
  ['street-canal-miracresta','Miraflores · aleros de la terraza',-7952.23,-3190.37,15.887,175.64,-6.469,21.86],
  ['street-canal-miraarboles','Miraflores · sombra del estacionamiento',-7837,-3139,15.75,56.531,-5.502,9.29],
  ['street-canal-miramediana','Miraflores · isleta y llegada',-7764.1,-3049,38.085,-132.684,-2.065,10.128],
  ['street-canal-mirataquilla','Miraflores · acera de la entrada',-7775.428,-3023.512,7.192,179.01,-3.747,10.03],
  ['street-canal-miravidrio','Miraflores · marquesina',-7774.693,-3025.193,9.537,158.792,-12.597,10.05],
  ['street-canal-mirafachada','Miraflores · desde la acera',-7776.574,-3024.686,34.4,179.652,-11.333,10.08],
  ['street-canal-mirapendiente','Miraflores · rampa desde abajo',-7870,-3136,67.859,-148.891,-3.362,9.42],
  ['Z3-miraisla','Miraflores · Aceras y paradas',-7767,-3051,60,153,41,9.4],
  ['street-canal-miracompleta','Miraflores · entrada y cubierta',-7779.95,-3037.74,36.559,135.878,-9.939,9.74],
  ['street-canal-miracanaleta','Miraflores · escalones y guías',-7779.31,-3042.82,13.213,135.436,-10.377,10.22],
  ['street-canal-mirajardin','Miraflores · talud por debajo del pabellón',-7935.73,-3193.12,31.269,85.296,-12.88,9.23],
  ['street-canal-miradesnivel','Miraflores · por debajo del vial',-7918.16,-3183.71,35.266,64.274,-5.386,9.69],
  ['street-canal-mirabajada','Miraflores · cubierta desde arriba',-7784.507,-3038.116,20.49,-43.821,19.115,21.88],
  ['street-canal-miraancho','Miraflores · accesos y mirador',-7775.793,-3030.616,52.559,149.935,-8.921,11.17],
  ['street-canal-mirarefugio','Miraflores · abertura del separador',-7775.365,-3054.521,18.046,134.293,4.099,9.93],
  ['Z3-miratanque','Miraflores · descansos del talud',-7950.706,-3182.694,87,129,36,14],
  ['street-canal-miraventanales','Miraflores · vidrio sobre la entrada',-7773.595,-3027.633,5.755,172.989,-31.743,10.092],
  ['street-canal-mirabulevar','Miraflores · cine y vial de entrada',-7772.721,-3027.467,39.087,-176.083,-9.127,10.6],
  ['street-canal-miracurva','Miraflores · fachada desde la curva',-7778.237,-3021.665,82.111,-149.116,-3.771,12.9],
  ['Z3-lock','Miraflores · Control',-7866,-2933,189,100,26],
  ['Z3-visitor','Miraflores · Visitor center',-7815,-3001,135,111,22,24],
  ['street-amador-galera-norte','Amador · galpón a dos aguas',-2900.736,3965.296,24.851,148.49,3.511,10.022],
  ['street-amador-jardin-entrada','Amador · llegada al pabellón',-2805.6,4165.88,7.786,84.953,6.853,3.417],
  ['street-amador-pencas-bajo','Amador · acceso bajo la terraza',-2807.475,3867.179,7.904,34.394,4.542,6.126],
  ['street-amador-pencas-bajo-detail','Amador · puerta a nivel',-2812.17,3865.436,5.023,69.633,4.453,6.632],
  ['street-amador-pencas-cerca','Amador · al pie de Pencas',-2808.2,3868.4,10.309,34.601,-2.986,6.063],
  ['Z1-amador-isla','Calzada · bandera y jardín',-2765,4013,54,172,68,4.2],
  ['Z1-naosplayita','Naos · La Playita y los alquileres',-1092,6135,163.695,-138.434,30.062,4],
  ['street-amador-naosplayita','Naos · Llegada al hotel',-1093.23,6160.4,20.115,-54.108,-7.915,3.42],
  ['street-amador-naosplayita-detail','Naos · Umbral del vestíbulo',-1107.18,6154.13,5.163,41.781,-0.111,3.26],
  ['street-amador-naosplayita-lateral','Naos · Parrilla junto al mar',-1127.65,6115.25,11.589,-53.984,4.851,5.81],
  ['street-amador-naosplayita-retorno','Naos · Alquiler junto al parque',-1047.33,6096.34,8.432,-157.616,4.762,1.66],
  ['Z1-naoslaboratorio','Naos · Pabellones del Smithsonian',-1365,5940,256.88,143.673,34.772,8.5],
  ['street-amador-naoslaboratorio','Naos · Pabellón 359',-1335,5971.3,36.026,93.429,-14.086,3.732],
  ['street-amador-naoslaboratorio-detail','Naos · Fachada del 356',-1390.038,5902,14.29,80.474,-5.985,4.22],
  ['street-amador-naoslaboratorio-lateral','Naos · Entrada del 356',-1393.031,5899.104,7.863,95.686,-4.179,4.257],
  ['Z1-naosmuelle','Naos · Muelle y anexos',-1548,5747,713.566,-50.896,40.35,3],
  ['street-amador-naosmuelle','Naos · Pabellón de pesca',-1776,5535,35.511,122.347,-0.355,2.03],
  ['street-amador-naosmuelle-detail','Naos · Descanso del pabellón',-1772,5535,18.963,127.716,-0.453,1.65],
  ['street-amador-naosmuelle-lateral','Naos · Entrada a Mine Dock',-1612.546,5742.449,5.1,80.892,7.217,2.03],
  ['street-amador-naosmuelle-retorno','Naos · Costa del Smithsonian',-1421,5809,27.624,-43.531,3.009,3.1],
  ['Z1-naosculebra','Naos · Punta Culebra y la terminal',-975,6383,363.974,-63.966,37.345,4.21],
  ['street-amador-naosculebra','Naos · Aproximación a la terminal',-959.1,6277.34,10.899,24.801,-1.525,1.66],
  ['street-amador-naosculebra-detail','Naos · Acceso al acuario',-985.77,6561.61,6.858,177.743,-1.588,1.66],
  ['street-amador-naosculebra-lateral','Naos · Pabellón de mariposas',-944.86,6492.218,5.1,-68.344,0.392,1.66],
  ['Z1-naosharbour','Naos · Residencias de Naos',-1456,6118,161.719,-18.808,25.649,13],
  ['street-amador-naosharbour','Naos · Residencias de Naos',-1465.45,6094.79,12.442,141.086,7.435,12.81],
  ['street-amador-naosharbour-detail','Naos · Umbral residencial',-1466.21,6096.32,8.267,168.595,4.371,11.58],
  ['street-amador-naosharbour-lateral','Naos · Terrazas de la ladera',-1455.73,6133.93,7.74,-6.076,-21.924,6.22],
  ['Z1-naoscalzada','Naos · Avenida Amador',-1543,5720,477.194,-15.292,30.892,2],
  ['street-amador-naoscalzada','Naos · Calzada de Amador',-1858.24,5399.86,28,-138.693,0.962,2.12],
  ['street-amador-naoscalzada-detail','Naos · Cruce del parque',-915.3,6080.4,28.96,-84.746,2.018,2.12],
  ['street-amador-naoscalzada-lateral','Naos · Entrada del instituto',-1305.91,5975.88,11.171,102.879,-0.308,4.54],
  ['street-amador-naoscalzada-retorno','Naos · Parada frente al instituto',-1293.92,5984.66,8.254,154.677,-0.902,4.87],
  ['Z1-naosparque','Naos · Parque de la Calzada',-1042,6031,285.712,0,37.391,1.5],
  ['street-amador-naosparque','Naos · Retorno del parque',-916.6,6045.22,24.04,12.151,0.524,2.12],
  ['street-amador-naosparque-detail','Naos · Ingreso al circuito',-916.6,6045.22,16.346,12.149,-0.238,2.032],
  ['street-amador-naosparque-lateral','Naos · Mirador Amador',-1059.92,6029.76,13.286,-3.285,3.452,2.08],
  ['Z1-naossendero','Naos · Senderos de la isla',-1085,6220,242.275,120.964,47.632,1],
  ['street-amador-naossendero','Naos · Sendero de La Playita',-1115.08,6162.69,28.388,-154.196,5.01,5.867],
  ['street-amador-naossendero-detail','Naos · Desvío de grava',-988.13,6334.21,18.311,-168.856,4.102,2.03],
  ['street-amador-naossendero-lateral','Naos · Arranque de escalera',-940.726,6470.417,7.383,-87.839,-18.479,1.97],
  ['Z1-naosbosque','Naos · Bosque de Naos',-1260,6125,678.612,-131.955,11.229,17.85],
  ['street-amador-naosbosque','Naos · Ladera sobre la Calzada',-1438,5902,70.654,-172.947,-4.433,2.791],
  ['street-amador-naosbosque-detail','Naos · Entrada de Punta Culebra',-1087.4,6204.67,15.323,-131.823,2.233,2.67],
  ['street-amador-naosescalones','Punta Culebra · Retorno desde el mirador',-942.594,6470.34,6.316,92.881,25.307,5.78],
  ['Z1-naosmirador','Naos · Punta Culebra desde el muelle',-947,6485,140.961,119.887,44.614,3],
  ['street-amador-naospatio','La Playita · Desde el patio',-1095.44,6156.73,12.76,-25.983,-0.135,3.37],
  ['street-amador-naosvestibulo','La Playita · Entrada al hotel',-1107.18,6154.13,6.111,26.061,3.471,3.67],
  ['street-amador-naosacceso','Laboratorio · Pavimento y peldaños',-1393.031,5899.104,7.86,95.686,-3.779,4.312],
  ['street-amador-naosbancas','Muelle · Paseo de acceso',-1765.13,5529.896,17.494,85.818,1.887,2.026],
  ['street-amador-naosdomo','Punta Culebra · Umbral del domo',-946.951,6492.304,7.834,-71.833,6.45,2.03],
  ['street-amador-naosgarita','Punta Culebra · Entrada y verja',-1090.54,6207.15,10.494,-158.352,6.017,2.95],
  ['street-amador-naoscruce','Naos · Cruce del parque',-913,6074,24.775,59.931,27.605,12],
  ['street-amador-naosisleta','Naos · Refugio junto a la rotonda',-1528,5747,25.642,79.695,29.303,13],
  ['street-amador-naospie','Punta Culebra · Desde la vereda',-943.394,6470.308,9.194,-34.643,-4.242,1.97],
  ['street-amador-naosdescanso','Punta Culebra · Descanso superior',-942.494,6470.345,6.219,87.662,36.854,6.75],
  ['Z1-naospabellon','Muelle · Desde la costa',-1768,5534,81,44.397,29.624,1.8],
  ['street-amador-naosacuario','Punta Culebra · Acuario',-984.969,6560.506,8.299,117.429,4.492,2.03],
  ['street-amador-naoscontacto','Punta Culebra · Acceso lateral',-987.29,6546.987,7.885,105.956,6.189,2.03],
  ['street-amador-naosterminal','Punta Culebra · Terminal',-957.478,6280.239,11.694,12.329,4.561,2.03],
  ['street-amador-naosingreso','Punta Culebra · Llegada',-1088.15,6198.887,25.656,-102.99,-3.352,3.4],
  ['street-amador-naosrefugionorte','Isleta · Desde el norte',-1532,5755,17.561,149.036,5.064,2.1],
  ['street-amador-naosrefugiosur','Isleta · Desde el sur',-1524,5739,17.562,-30.964,5.096,2.11],
  ['street-amador-naospeaton','Parque · A pie',-912.7,6058.8,10.57,-12.707,8.432,2.07],
  ['Z1-biomuseo','Biomuseo · pliegues y galerías',-2724,4211,145,73,36,8.2],
  ['Z1-biocosta','Biomuseo · ruta de la costa',-2723,4210,352,19,57,4.5],
  ['Z1-biojardin','Jardines del Biomuseo · recorridos',-2741,4200,223,-55,56,4.6],
  ['Z1-amadorlocal','Amador · comercios y terrazas',-2807,3857,165,78,44,6.3],
  ['Z1-amador-vial','Calzada de Amador · bahía',-2679,4172,376,144,26,4.1],
  ['Z1-bioatrio','Biomuseo · techos',-2724,4211,175,15,82,9],
  ['Z1-bioistmo','Amador · desde el Canal',-2726,4214,162,-101,23,8.8],
  ['Z1-bioentrada','Biomuseo · acceso y verja',-2709,4213,103,40,14,8.5],
  ['Z1-biotarde','Amador · entre dos bahías',-2711,4203,264,165,20,7.5],
  ['Z1-amadorpaseo','Amador · playa y avenida',-2770,3860,284,148,40,4],
  ['Z1-amadorpatio','Amador · arboleda y estacionamiento',-2834,4058,202,36,58,4.5],
  ['Z1-amadorcruce','Amador · rotonda y pasos de cebra',-2764,4012,87,121,42,4.7],
  ['Z1-amadorcomercio','Amador · terrazas y bahía',-2804,3858,159,54,23,5.9],
  ['Z1-amadorcamino','Amador · recorrido completo',-2711,4030,765,71,53,3.2],
  ['street-amador-biomuseo','Amador · frente del Biomuseo',-2710,4210,54.467,107.381,-9],
  ['street-amador-biopico','Amador · galería roja',-2707,4222,52.384,82.358,-10],
  ['street-amador-biotramo-detail','Amador · entrada peatonal',-2703.5,4202.44,31.197,81.334,-13],
  ['street-amador-biomuseo-detail','Amador · acero y luz',-2710,4210,14.67,126.027,-22,4.83],
  ['street-amador-biopatio','Amador · patio cubierto',-2720,4215,14.421,148.671,-21,4.83],
  ['street-amador-bioparque','Amador · camino del jardín',-2756,4195,17.961,-56.842,-4],
  ['street-amador-bionorte','Amador · gradas del museo',-2703,4181,16.414,141.783,-10],
  ['street-amador-biocosta','Amador · paseo junto al mar',-2655,4276,119.784,23.136,-3],
  ['street-amador-biocruce','Amador · cruce del Biomuseo',-2765,4041,19.214,51.34,-1.2],
  ['street-amador-biovia','Amador · avenida y palmeras',-2657,4223,123.45,15.338,-1.7],
  ['street-amador-bioparada','Amador · parada y rampa',-2770,4052,15.306,78.69,-2],
  ['street-amador-bioplaza','Amador · plaza frente al mar',-2665,4389,40.167,94.289,-3],
  ['street-amador-pencas','Amador · terrazas de Pencas',-2814,3865,31.135,88.152,-5],
  ['street-amador-pencas-detail','Amador · entrada de Pencas',-2806.2,3874,27.94,46.753,-7],
  ['street-amador-pabellon','Amador · galería abierta',-2796,3805,32.294,84.644,-5.6],
  ['street-amador-pabellon-detail','Amador · piedra y columnas',-2792,3808,32.876,23.429,-6],
  ['street-amador-moses','Amador · alquiler de bicicletas',-2803,3910,33.942,71.03,-4.5],
  ['street-amador-moses-detail','Amador · acceso al taller',-2802.5,3910,15.866,79.046,-5.7],
  ['street-amador-bioarbustos','Amador · jardín junto a la entrada',-2705.63,4216.25,26.831,87.818,-8.6],
  ['street-amador-biomuro','Amador · borde de piedra',-2640.5,4236,111.144,15.414,-3],
  ['street-amador-biovereda','Amador · sendero de la Calzada',-2638.78,4285,99.722,-164.579,-3],
  ['street-amador-bioapoyo','Amador · soporte del atrio',-2728,4207,6.888,64.179,0,4.78],
  ['street-amador-biotramo','Amador · paseo de las dos bahías',-2640,4186,172.219,-145.578,-1.7],
  ['street-amador-bioestanque','Amador · jardines del sur',-2688,4306,60.911,27.408,-3],
  ['street-amador-biorampa','Amador · comienzo de la rampa',-2690.2,4202.1,20.709,77.408,-6],
  ['street-amador-biogaleria','Amador · desde la entrada',-2718,4207,13.356,98.746,-10,4.76],
  ['street-amador-genesis','Amador · señales de la rotonda',-2765,4010,28.279,-153.735,-5.8],
  ['street-amador-row','Amador · paseo frente a los restaurantes',-2771.85,3848,82.522,173.84,-1.9],
  ['street-amador-row-detail','Amador · entrada y estacionamiento',-2810,3863,22.274,90,-9],
  ['street-amador-playa','Amador · acceso al mar',-2738.91,3751,20.895,-155.422,-0.75],
  ['street-amador-acera','Amador · acera de los comercios',-2783,3854,49.147,0.21,-3.6],
  ['street-amador-costa','Amador · bahía desde la Calzada',-2754.83,3847.02,68.948,-2.138,-2.4],
  ['street-amador-giro','Amador · entrada desde el norte',-2766,4011,59.916,-165.778,-3],
  ['street-amador-estacionar','Amador · estacionamiento del museo',-2807,4091,40.466,140.013,-1],
  ['street-amador-estacionar-detail','Amador · columnas y acceso',-2816,4092,26.93,164.932,-1],
  ['street-amador-jardin','Amador · acceso al jardín',-2809,4164,14.633,74.055,-5.7],
  ['street-amador-jardin-detail','Amador · pabellón del jardín',-2809,4164,16.394,-169.38,-6.8],
  ['street-amador-galera','Amador · edificios en desuso',-2842.5,3996,18.005,-28.234,-3.7],
  ['street-amador-galera-detail','Amador · ángulo de los galpones',-2878,3982,18.436,-18.07,-4.6],
  ['street-amador-rompeolas','Amador · paseo entre las palmas',-2672.6,4132,109.71,14.847,-1.7],
  ['H1-control','Casco · Museo',-1536,2054,80,-95.9,1.6],
  ['Z2-town','Arraiján Centro',-14774,1830,210,-34,30],
  ['Z2-air','Howard',-8340,6100,1400,-70,34],
  ['Z2-edge','Western approach',-11850,1470,1320,48,43],
  ['Z4-gamboa','Gamboa',-19828,-16380,2020,25,42],
  ['N3-trans','Transístmica · Colón',...project(-79.62634976,9.20455868),690,16,37],
  ['N3-auto','Autopista · Colón',...project(-79.65254474,9.19298878),840,14,42]
]
const pending = new Map(), tiles = new Map(), failed = new Set()
const target = controls.target
const diagnostics={scans:0,built:0,discarded:0,bytesSaved:0}
let scanDue=false
const {bounds,size} = manifest
let deckY
let dirty = true, flight, active = 0, lastUpdate = -Infinity, inspectionName
const rad = T.MathUtils.degToRad

// Read the true desktop camera after the same terrain and control limits
// used by the public hash links. Only the local Godot exporter calls this.
export function inspectionPose(id) {
  const row=[...inspectionViews,...fieldViews].find(r=>r[0]===id)
  if(!row) throw Error('Unknown inspection camera '+id)
  inspect(id,true)
  return [row[1],camera.position.toArray(),target.toArray(),camera.fov]
}

// Dev-time engine export reads just a loaded map tile, never the
// foreground models. The production entry point drops this unused export.
export function activeBlock(x,z) {
  const owner=manifest.tiles.find(t=>t.x===x&&t.z===z)
  const meshes=tiles.get(owner)
  if(!meshes)throw Error('Load the requested block before exporting')
  // The base tiles suppress these ways. Export each entire Canal span
  // with its model, plus the Chagres links between the north approaches.
  const contextDecks=decks.filter(w=>canalDeckOwner(w,size)||north.ends.some(([id])=>id===w.id))
  // On the Canal, suppression applies to the base map only. The steel
  // model has no driving surface, so export its mapped deck exactly once.
  const districtRoads=[...north.ways,...contextDecks,...east.ways]
    .filter(w=>canalDeckOwner(w,size)||!models.some(m=>m.suppressedRoads?.includes(w.id)))
  return {meshes,roads:[...avenidas.ways,...west.ways,...districtRoads],size}
}

function updateTiles() {
  diagnostics.scans++
  const range = tileRange(controls.getDistance())
  // Keep the existing request grid and cached tiles. On narrow screens
  // cull distant detail by its full bounds, including long owner ways.
  const streetView=innerWidth<720?1-T.MathUtils.smoothstep(controls.getDistance(),600,1400):0
  const background=updateSkyline(camera.position,scene.fog.density)
  const native=updateSites(camera.position,innerWidth<720,inView(camera))
  canvas.dataset.levels=native.levels.join(',')
  canvas.dataset.swap=String(+native.changed)
  diagnostics.residency=native.residency
  const desired = nearTiles(manifest.tiles,target,size,range)
  retainFailures(failed,desired)
  for (const [t,meshes] of tiles) {
    const distance2=distanceSq(t,target,size)
    if(meshes.canopy) meshes.canopy.visible=distance2<3300**2
    for(const m of meshes) if(m.userData.detailBounds) {
      m.visible=!streetView || m.userData.detailBounds.distanceToPoint(target)<1600/streetView
    }
    if(distance2>(range+size*1.25)**2) {
      diagnostics.bytesSaved-=meshes.bytesSaved
      for (const m of meshes) {
        scene.remove(m)
        m.geometry.dispose()
        if (m.userData.surface) {
          m.material.map.dispose()
          m.material.dispose()
        }
      }
      tiles.delete(t)
    }
  }
  for (const {tile:t} of desired) {
    if(pending.size>=3) break
    if(tiles.has(t)||pending.has(t)||failed.has(t)) continue
    pending.set(t,true)
    const key=t.x+'_'+t.z
    const folder=avenidas.wood.tiles[key]?'avenidas':pacora.wood.tiles[key]?'pacora':north.wood.tiles[key]?'north':route.forest.tiles[key]?'woodland':null
    const originalWood=folder ? fetch('./'+folder+'/'+t.file).then(r=>r.json()) : null
    // Load the two Centenario banks only with their own terrain tile.
    const wood=key==='-7_-4'
      ? Promise.all([originalWood,resource('riberas/'+t.file)]).then(([base,bank])=>(base??[]).concat(bank))
      : originalWood
    const hotel=key==='-1_-1'?resource('frontages/hilton.json'):null
    Promise.all([load(t.file),wood,districtTile(key,resource),hotel,streetTile(key,resource)]).then(([data,trees,centro,facade,streets])=>{
      // Re-check the current range after the fetch. A fast zoom or jump
      // can make an old response unnecessary before any mesh work.
      if(scrubbing || obsolete(t,target,size,controls.getDistance())) {
        diagnostics.discarded++
        return
      }
      if(streets)data.streetDetails=interchange(streets,data.roads)
      if(facade)data.hotelFrontage=facade
      if(centro)data.centro=centro
      data.lakeOutlet=key==='-5_-2'
      data.channel=streams[key]
      if(data.lakeOutlet)data.lockBase=raw
      if(key==='-6_-3'||key==='-5_-3') {
        data.lockSite=key==='-6_-3'?'west':'east'
        data.lockBase=raw
      }
      data.churchShore=key==='-1_0'
      data.paths=paths
      data.hillside=hillside
      data.roofs=avenidas.roofs
      data.tails=north.tails[key] || pacora.tails[key]
      data.verges=route.forest.verges[t.x+'_'+t.z]
      const extra=crossings.wood.tiles[t.x+'_'+t.z] || west.wood.tiles[t.x+'_'+t.z]
      if(extra) trees=trees?trees.concat(extra):extra
      const cover=districtCover(data.streetDetails,t.x*size,t.z*size,trees)
      data.classColors=cover.colors
      data.trees=trees=cover.trees
      data.stairs=stairsByTile.get(t.x+'_'+t.z)
      data.offTrack=offTrack
      data.bridgeRoads=bridgeRoads
      data.corridors=(corridors[t.x+"_"+t.z] || []).filter(([,id])=>!flatIds.has(id))
      data.river=crossings.outlet.tiles[t.x+'_'+t.z]
      const meshes = tileMeshes(data,replaced,elevation,bridgeRoads)
      diagnostics.built++
      meshes.bytesSaved=0
      for(const m of meshes) {
        meshes.bytesSaved+=compactShading(m.geometry)
        m.geometry.computeBoundingBox()
        if(m.userData.records?.length)m.userData.surveyTile='tile/'+key
        m.userData.detailBounds=m.geometry.boundingBox
        m.visible=!streetView || m.userData.detailBounds.distanceToPoint(target)<1600/streetView
      }
      meshes.push(terrainMesh(data,t,size,elevation))
      if(trees) {
        meshes.canopy=buildWoodland(T,trees.map(([x,z,r,h])=>[x,z,r/10,h/10]),elevation)
        meshes.push(meshes.canopy)
      }
      diagnostics.bytesSaved+=meshes.bytesSaved
      tiles.set(t,meshes)
      scene.add(...meshes)
    }).catch(e=>{
      // Failed work from the previous view must not latch the new view.
      // Keep failures only until a tile leaves the current demand set.
      if(scrubbing || obsolete(t,target,size,controls.getDistance())) {
        diagnostics.discarded++
        return
      }
      failed.add(t)
      console.error(e)
    }).finally(()=>{
      pending.delete(t)
      lastUpdate = -Infinity
      dirty = true
    })
  }
  const ready = !background.waiting && !native.waiting && !pending.size && !flight && !failed.size
  canvas.dataset.ready = String(ready)
  $('#status').textContent = failed.size ? 'Some tiles unavailable' :
    (ready ? (active<0 ? (inspectionName || 'Explore') : views[active][0])+'  ·  '+models.length+' Blender scenes'+(background.degraded||native.degraded?' · Simplified':'') : 'Loading city…')
}

function move(x,z,d,bearing,pitch,immediate=false,fov=43) {
  if(camera.fov!==fov) {
    camera.fov=fov
    camera.updateProjectionMatrix()
  }
  const to = new T.Vector3(x,deckY ?? elevation(x,z),z)
  const offset = new T.Vector3().setFromSphericalCoords(d,Math.PI/2-pitch,bearing)
  if(immediate || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    flight = null
    lastUpdate=-Infinity
    target.copy(to)
    camera.position.copy(to).add(offset)
    controls.update()
  } else {
    flight = {start:performance.now(),from:target.clone(),to,offset,eye:camera.position.clone()}
  }
  dirty = true
  canvas.dataset.ready = 'false'
}
function select(i,immediate=false) {
  controls.minDistance=80
  closeDrive()
  deckY=undefined
  controls.maxPolarAngle=Math.PI*.465
  $('#coverage').hidden=i!==8 && i!==9
  if(!$('#coverage').hidden)$('#coverage').textContent='Mapped deck · estimated road grade'
  inspectionName=null
  active = i
  const [,x,z,d,b,e] = views[i]
  const portrait = innerWidth/innerHeight < .75
  if (portrait && i===8) move(x,z,1190,rad(67),rad(14),immediate)
  else if (portrait && i===9) move(x,z,1420,rad(97),rad(16),immediate)
  else if (portrait && i===6) move(-1800,1911,224,rad(-99),rad(38),immediate)
  else if (portrait && i===7) move(-1451,1923,245,rad(143),rad(34),immediate)
  else move(x,z,d*(portrait?1.24:1),rad(b),rad(e),immediate)
  for(const [j,el] of [...$('nav').children].entries()) el.setAttribute('aria-pressed',i===j)
  $('#places').selectedIndex = i
  $('article').hidden = true
}
$('#places').onchange = e=>select(e.target.selectedIndex)
$('#next').onclick = ()=> select((active+1)%views.length)
$('#prev').onclick = ()=> select((active<0?0:active+views.length-1)%views.length)
views.forEach(([name],i)=>{
  const button = document.createElement('button')
  button.textContent = name
  button.onclick = ()=>select(i)
  $('nav').append(button)
  $('#places').add(new Option(name,i))
})
const freeView = new Option('Explore', 'free')
freeView.disabled = true
$('#places').add(freeView)
function adjust(multiplier,north=false) {
  move(target.x,target.z,T.MathUtils.clamp(controls.getDistance()*multiplier,controls.minDistance,5800),
    north ? 0 : controls.getAzimuthalAngle(),Math.PI/2-controls.getPolarAngle(),false,camera.fov)
}
$('#north').onclick = ()=>adjust(1,true)
$('#plus').onclick = ()=>adjust(.68)
$('#minus').onclick = ()=>adjust(1.47)
function resize() {
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.75))
  renderer.setSize(innerWidth,innerHeight)
  camera.aspect = innerWidth/innerHeight
  camera.updateProjectionMatrix()
  dirty = true
}
window.addEventListener('resize',resize)
resize()
controls.addEventListener('start',()=>{
  if(!flight)return
  flight=null
  lastUpdate=-Infinity
  dirty=true
})
// A tap must pick the view the user saw. Changing target elevation on
// pointerdown can move the city between a touch and its synthesized click.
let start
const touchIds=new Set()
canvas.addEventListener('pointerdown',event=>{
  if(event.pointerType==='touch')touchIds.add(event.pointerId)
  start=[event.clientX,event.clientY]
})
for(const type of ['pointerup','pointercancel','lostpointercapture']) {
  canvas.addEventListener(type,event=>{
    touchIds.delete(event.pointerId)
    // One finger remaining after an orbit can start a new ground pan.
    if(touchIds.size===1)start=[event.clientX,event.clientY]
  })
}
canvas.addEventListener('pointermove',event=>{
  if(!start || !event.buttons || Math.hypot(event.clientX-start[0],event.clientY-start[1])<=6) return
  start=null
  // A rotation keeps the inspection height. Removing it would drop the
  // pivot from a cable fan or raised deck to the water at the first drag.
  // Match OrbitControls' modifier swap and two-finger DOLLY_ROTATE.
  const modified=event.ctrlKey||event.metaKey||event.shiftKey
  const rotating=event.pointerType==='touch'?touchIds.size>1:
    event.buttons===2?!modified:event.buttons===1&&modified
  if(!rotating){
    if(!document.body.classList.contains('travelling')) deckY=undefined
    controls.maxPolarAngle=Math.PI*.465
  }
  $('#coverage').hidden=true
  inspectionName=null
  active = -1
  $('#places').selectedIndex = views.length
  for(const button of $('nav').children) button.setAttribute('aria-pressed','false')
  dirty = true
})
controls.addEventListener('change',()=>{dirty = true})
const balboaStreet=id=>/^street-(acera|skyres|balboapoint|yacht|torremar|ensenada|destiny|boulevard|element|atalaya|ecuador|balboasur|officecenter|sands|balboaoeste|bayview|plazapacifico|zonapaga|h2o|daniela|paseotreinta|balboa32|casas32|paseo32|parqueobalboa|crucebalboa|espana|gobernacion|artes|porras|glorieta|marina|nuovo|aquazul|vista|southbeach|balboabay|alexa|bonanza|habana|tarraco|americana|hatillo|gorgas|latino|cristorey|escuela|referencia|esquina|mundial|supreme|anayansi|bellavista|carmana|connie|clinicabv|integral|nacional|maternidad|nino|escuelapanama|innfiniti|dunas|cancun|mexico|ecuadoroeste|basilica|central34|granja|saloon|bac|rocamar|colores|green43|belle43|vista42|meridien|vistamarina|bicsa68|princesa|villamar|contraloria|davivienda|delfinesmar|gusromares|waters|delfinesnorte|parqueurraca|yoo|plazafrancia|bovedas|escalinata|jardinfrancia|palaciojusticia|embajadafrancia|casasfrancia)$/.test(id.replace(/-detail$/,''))
const lockWalk=id=>id.startsWith('street-canal-')
const spanWalk=id=>id.startsWith('street-puentes-')||id.startsWith('street-americas-')
const localWalk=id=>spanWalk(id)||lockWalk(id)||id.startsWith('street-centro-')||id.startsWith('street-amador-')
const atPavement=id=>localWalk(id)||balboaStreet(id)||id==='street-loteria'||id==='street-archivo'||id.startsWith('street-cinta-')
const pavementViews=new Set(fieldViews.filter(([id])=>atPavement(id)).map(([,label])=>label))
const pavementEye=2.04
function inspect(id,immediate=true) {
  closeDrive()
  controls.minDistance=['S3-steps','C1-ramp','C1-miramar-entry','C1-archivo','C1-cinta-monumento','C1-cintamirador','C1-cinta-gazebo','C1-cinta-puente-sur','C1-boulevard','C1-daniela','C1-paseotreinta','C1-balboa32','C1-casas32','C1-paseo32','C1-parqueobalboa','C1-crucebalboa','C1-espana','C1-gobernacion','C1-artes','C1-porras','C1-glorieta','C2-concordia-deck','C2-concordia-arch','C2-omar-pista','C4-atlapa-puente','C4-atlapa-israel','C4-atlapa-bahia','C4-atlapa-entrada','C2-atlapa-control','E1-paseomar-ronda','E1-paseomar-mar','E1-paseomar-avenida','E1-paseomar-torres','E1-paseomar-balaustres','E1-paseomar-abajo','H3-baluarte','H3-paseohuertas','H3-jardinfrancia'].includes(id)||id.startsWith('street-')?12:80
  const row = [...inspectionViews,...fieldViews].find(r=>r[0]===id) ?? creditCamera(id,models,project,elevation)
  if(!row) return select(0,true)
  const [,label,x,z,d,b,pitch]=row
  // Some apartment fronts face a passage only five metres wide.
  // Keep the eye in the passage, even after OrbitControls updates.
  if(/^(?:[A-Z][0-9]-|street-centro-)(?:cal(islas|puerto|amador|riberas|gamboa|chorrillo)|felipe|peatonal|santa(central|shop|paseo|barrios|barrio|calles)|saber|maria(golf|green|este|norte|barrio|calles|verde|poniente|oriente)|argentina|andresbello|uruguay|callecincuenta|cincuenta(?:este|oeste|locales|torres)|bellavistatorres|cangrejotorres|aquilino|obarriolocales|calidonia(?:central|frentes|locales)|cincodemayo|viaductocinco)/.test(id)||areaViews.some(v=>v[0]===id)){
    $('#coverage').hidden=false
    $('#coverage').textContent='Provisional area models · building details estimated'
  }
  const closeFront=localWalk(id)&&d<12
  if(closeFront) controls.minDistance=5
  deckY=row[7] ?? ({'E2-steps':39,'E2-below':23,'E3-doors':22,'E3-t1':23,'E3-dec':36,'E2-close':43,'E3-stairs':33,'E1-gate':elevation(x,z)+10,'E1-bowl':elevation(x,z)+7,'C4-road':12.3,'C4-bay':11.5,'C3-deck':59.5,'E1-access':15.8,'Z2-deck':66.4,'Z4-deck':110.3,'H1-control':elevation(x,z)+1.1})[id]
  if(id.startsWith('street-')) {
    const radius=d*Math.cos(rad(pitch))
    // Approx. 1.69 m above the pavement at the Calidonia stops.
    const offset=atPavement(id)?pavementEye:4
    // At the western crossing the ground is a second walk beneath the
    // span. Anchor this pose 1.69 m above the verified deck surface.
    // Harbor eye heights use the floating dock or water datum. The
    // processed land grid continues beneath the clipped sea surface.
    const afloat=id.startsWith('street-cinta-yates')||id==='street-cinta-puerto'
    const onMuseumDeck=id.startsWith('street-amador-') && row[7]!=null
    const eye=(spanWalk(id)||lockWalk(id)||onMuseumDeck||afloat||id==='street-cinta-marbella-detail') ? row[7] : id==='street-cinta-puente-sur' ? 10.589+1.69 :
      elevation(x+radius*Math.sin(rad(b)),z+radius*Math.cos(rad(b)))+offset
    deckY=eye-d*Math.sin(rad(pitch))
  }
  // The elevated Balboa approach uses a sampled road point 16.9 m
  // above datum. Looking up from it needs the street polar range.
  const looksUp=id.startsWith('street-')||id==='C1-bahia-elevado'
  controls.maxPolarAngle=Math.PI*(looksUp ? .64 : deckY==null ? .465 : .499)
  const area=inspections[id.split('-')[0]]
  inspectionName=label
  const sample=area && /^[A-Z]\d(-[12])?$/.test(id)
  $('#coverage').hidden=!sample && id!=='E3-town' && !id.startsWith('N3-')
  $('#coverage').textContent=sample ?
    'OSM building coverage varies · '+area.buildings+' footprints within '+area.radius+' m of anchor' :
    'OSM building coverage varies'
  if(spanWalk(id)||id==='Z2-arch'||/^Z[24]-(americas|centenario)/.test(id)) {
    $('#coverage').hidden=false
    $('#coverage').textContent='OpenStreetMap · estimated grades, spans and supports'
  }
  if(id==='Z4-centenariobosque') {
    $('#coverage').textContent='Estimated woodland · ESA WorldCover 2021 and OpenStreetMap · #1588'
  }
  if(id.startsWith('street-amador-')||/^Z1-(bio|amador|naos)/.test(id)) {
    $('#coverage').hidden=false
    $('#coverage').textContent=/^(Z1-amadorpatio|street-amador-(galera|estacionar|jardin))/.test(id)||/naos(muelle|culebra|harbour|parque|sendero|bosque|escalones|mirador|domo|garita|pie|descanso|bancas|pabellon|acuario|contacto|terminal|ingreso)/.test(id)
      ?'Estudio provisional · volúmenes y accesos por confirmar'
      :'OpenStreetMap · alturas, jardines y acabados estimados'
  }
  if(id.startsWith('Z3-')||lockWalk(id)) {
    $('#coverage').hidden=false
    $('#coverage').textContent=/^(Z3-mira(taller|cresta)|street-canal-mira(taller|cresta|puesto|pabellon))/.test(id)
      ? 'Provisional service buildings · review #1579'
      : /^(Z3-mira(loma|calle|cine|dor|isla)|street-canal-mira(loma|calle|cine|dor|paso|entrada|llegada|peaton|completa|jardin|talud|pendiente|desnivel|regresa))/.test(id)
        ? 'Visitor approach · estimated grades, entrances and planting'
        : 'Static water · illustrative stages'
  }
  if(/^Z3-cocoli/.test(id)||id.startsWith('street-canal-cocoli')) {
    $('#coverage').textContent=/cocoli(taller|naves|casetas|escalera|borde|armario|puertas|patio)/.test(id)
      ? 'Provisional buildings · entries and roofs · #1586, #1590, #1595'
      : 'Cocolí · estimated lock stages, wall heights and roads'
  }
  if(/^Z3-pedro(equipos|vias?|patio|naves|paradas|ladera|darsena|casetas|tren|cocheras)/.test(id)||id.startsWith('street-canal-pedro')) {
    $('#coverage').textContent=/pedro(taller|patio|naves|paradas|bus|bomberos|casetas|cocheras|gable|retorno|umbral|terrazas|senda|llegada|sombra|puerta|porton|curso|escalera)/.test(id)
      ? 'Provisional entries and bus shelters · #1589'
      : 'Pedro Miguel · estimated exterior detail and grades'
  }
  if(pacoraViews.includes(row) || northViews.includes(row) || /^C3-rivera|^S3-/.test(id) || /^N[234](?:-|$)/.test(id)) {
    $('#coverage').hidden=false
    $('#coverage').textContent='Tree cover estimated · ESA WorldCover 2021 and OSM'
  }
  if(id.startsWith('S2-') && transitViews.includes(row)) {
    $('#coverage').hidden=false
    $('#coverage').textContent='Sparse mapped housing · Stair spacing and rise estimated from terrain'
  }
  if(/^Z[24]-(west|east|deck|channel)$/.test(id)||tour.includes(row)) {
    $('#coverage').hidden=false
    const span=id.startsWith('Z')||bridgeRoads.has(Number(id.slice(1)))
    $('#coverage').textContent=span?'Mapped deck · estimated road grade':'Mapped outline · OpenStreetMap'
    if(id==='w140348509')deckY=25
  }
  active=-1
  $('article').hidden=true
  for(const button of $('nav').children) button.setAttribute('aria-pressed','false')
  $('#places').selectedIndex=views.length
  const portrait=innerWidth/innerHeight<.75
  // Look along the approaches to keep the mapped span in frame.
  if(portrait && id==='w147612785') move(x,z,1290,rad(-9),rad(19),immediate)
  else if(portrait && id==='w147612377') move(x,z,1540,rad(-58),rad(16),immediate)
  else if(portrait && tour.includes(row)) move(x,z,d*(id==='w140348509'?1.5:1.14),rad(b),rad(pitch),immediate)
  else if(portrait && id==='E3-doors') move(x+11,z-21,168,rad(b),rad(8),immediate)
  else if(portrait && id==='E3-t1') move(x,z,1570,rad(148),rad(48),immediate)
  else if(portrait && id==='E3-campus') move(14427,-10563,2400,rad(150),rad(55),immediate)
  else if(portrait && /^Z1-(bio|amador|naos)/.test(id)) move(x,z,d*1.46,rad(b),rad(pitch),immediate,59)
  else if(portrait && /^Z3-cocoli/.test(id)) move(x,z,1.58*d,rad(b),rad(pitch),immediate,58)
  else if(portrait && /^Z3-pedro(equipos|vias?|patio|naves|paradas|ladera|darsena|casetas|tren|cocheras)/.test(id)) move(x,z,1.58*d,rad(b),rad(pitch),immediate,58)
  else if(portrait && id.startsWith('Z3-mira')) move(x,z,1.58*d,rad(b),rad(pitch),immediate,58)
  else if(portrait && id==='Z3-lake') move(x,z,4540,rad(46),rad(57),immediate)
  else if(portrait && (id==='Z3-visitor'||id==='Z3-gallery')) move(x,z,186,rad(b),rad(pitch),immediate)
  else if(portrait && id==='Z3-inlet') move(x,z,490,rad(57),rad(32),immediate)
  else if(portrait && id==='Z3-outlet') move(x,z,498,rad(-128),rad(31),immediate)
  else if(portrait && id==='Z3-pedro') move(x,z,660,rad(56),rad(54),immediate)
  else if(portrait && (id==='C4-torre'||id==='C4-arcos')) move(x,z,d,rad(b),rad(pitch),immediate)
  else if(portrait && id==='H2-wing') move(x,z,405,rad(127),rad(40),immediate)
  else if(portrait && id==='H2-francisco') move(x,z,114,rad(b),rad(pitch),immediate)
  else if(portrait && (id==='Z3-upper'||id==='Z3-gates')) move(x,z,d*1.38,rad(b),rad(pitch),immediate)
  else if(portrait && (id==='sky-point'||id==='sky-ocean')) {
    // Leave the stepped crown below the status line and the podium above navigation.
    deckY=139
    move(x,z,514,rad(b),rad(9),immediate)
  }
  else if(closeFront) move(x,z,d,rad(b),rad(pitch),immediate,portrait?93:78)
  else if(portrait && /^Z[24]-(americas|centenario)/.test(id)) move(x,z,d*1.58,rad(b),rad(pitch),immediate,60)
  else if(localWalk(id)) move(x,z,d,rad(b),rad(pitch),immediate,portrait?78:62)
  else if(portrait && skylineViews.includes(row)) move(x,z,d*(id.startsWith('sky-')?1.32:1),rad(b),rad(pitch),immediate)
  else if(balboaStreet(id)) move(x,z,d,rad(b),rad(pitch),immediate,portrait?78:62)
  else if(id.startsWith('street-cinta-')) move(x,z,d,rad(b),rad(pitch),immediate,portrait?78:59)
  else if(portrait && avenueViews.includes(row)) {
    // Place the sloped crown below the menu on a narrow screen.
    if(id==='C1-yacht') deckY=122
    if(id==='C1-skyres') deckY=112
    if(id==='C1-avenida') deckY=129
    if(id==='C1-h2o') deckY=65
    if(id==='C1-miramar') deckY=106
    if(id==='C1-calidonia') return move(x-12,z-6,409,rad(65),rad(71),immediate)
    // The usual portrait pullback moves inside La Ensenada. Keep
    // Anayansi's aerial position and fit the roof by widening the lens.
    if(id==='C1-anayansi') return move(x,z,d,rad(b),rad(pitch),immediate,57)
    // Pulling these tall waterfront towers back by 43% would switch
    // phones to a coarser mesh. Fit the roof with a wider lens.
    if(/^C1-(waters|bicsa68|delfinesmar|delfinesnorte|meridien|vistamarina)$/.test(id))
      return move(x,z,d,rad(b),rad(pitch),immediate,54)
    if(id==='C1-archivo') return move(x,z,200,rad(32),rad(38),immediate)
    if(id==='C1-loteria') {
      deckY=67
      return move(x,z,239,rad(89),rad(32),immediate)
    }
    // Keep the eye on the same sidewalk while fitting the four columns
    // and entrance below the narrow screen's controls.
    if(id==='street-archivo') return move(x,z,d,rad(b),rad(pitch),immediate,80)
    if(id==='street-loteria') return move(x,z,d,rad(b),rad(pitch),immediate,59)
    // At a shallow angle the portrait camera lands behind a tower.
    // Look along the carriageway from above the west side instead.
    if(id==='C1-balboa') return move(x,z,336,rad(-47),rad(49),immediate)
    if(id==='C1-ramp') return move(-894,-521,105,rad(37),rad(26),immediate)
    if(id==='C1-miramar-entry') return move(-765,-550,65,rad(-123),rad(6),immediate)
    const factor=({'C1-urraca':2.14,'C1-miramar':1.36,'C1-destiny':1.29,'C1-yacht':1.19,'C1-yacht-street':1.26,'S3-azucar':2,'S3-steps':1,'S3-below':1})[id]??1.43
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  }
  else if(id==='street-loteria') move(x,z,d,rad(b),rad(pitch),immediate,55)
  else if(portrait && id==='E4-pacora') move(x,z,323,rad(139),rad(35),immediate)
  else if(portrait && pacoraViews.includes(row)) {
    const factor=({'E4-asphalt':1,'E4-path':1,'E4-cabobre':1.65,'E4-senora':1.8})[id]??1.23
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  }
  else if(portrait && northViews.includes(row)) {
    if(id==='N3-pair') return move(x,z,699,rad(39),rad(34),immediate)
    if(id==='N3-older') return move(x,z,452,rad(140),rad(28),immediate)
    const factor=({'N3-road':1,'N3-viaduct':1,'N4-shore':1.19,'N2-river':1.28,'N4-calzada':1.1,'N3-colon':1.1,'N3-panama':1.1})[id]??1.51
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && transitViews.includes(row)) {
    if(id==='S3-andes') return move(1255,-8779,425,rad(51),rad(32),immediate)
    if(id==='S4-lucre') return move(4253,-7433,380,rad(-2),rad(35),immediate)
    if(id==='S4-entry') return move(4291,-7423,137,rad(26),rad(20),immediate)
    const factor=({'S3-avenue':1,'S4-avenue':1})[id]??1.55
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && westViews.includes(row)) {
    const factor=({'C2-tube':1,'C2-west':1,'C2-east':1,'C3-under':1,'C2-megapolis':1.13,'C3-dorado':2.16,'C3-entry':1.08,'C2-link':1.38,'C3-west':1.2})[id]??1.65
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && eastViews.includes(row)) {
    const factor=({'E2-close':2.34,'E2-steps':2.55,'E3-dec':1.78,'E3-stairs':1.59})[id]??1.72
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && crossingViews.includes(row)) {
    const factor=({'E1-bowl':1,'E1-gate':2.88,'C4-road':1,'C4-bay':.8,'C4-estuary':1.28,'C3-norte':1.73,'C3-deck':1.33,
      'E1-stadium':1.87,'Carew-park':1.96,'Carew-stands':2.36})[id]??1.82
    if(id==='C3-norte') move(x+34,z+21,d*factor,rad(b),rad(pitch),immediate)
    else move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && id==='N1-station') move(x,z,345,rad(101),rad(24),immediate)
  else if(portrait && id==='S1-transfer') move(1557,-6673,490,rad(125),rad(34),immediate)
  else move(x,z,d,rad(b),rad(pitch),immediate)
}
// Pairs of distances along the independent, directed centre lines. Returns
// use a different interchange and cannot just reverse the outbound samples.
const stops={start:[160,26560],tunnel:[1730,22921],west:[5677,19031],
             bridge:[10806,13890],east:[15100,9620],city:[24636,54]}
let stop,wide,chainage,driveHash,scrubbing=false,scrubTimer
function writeHash(hash) {
  if(location.hash===hash) return
  try {history.replaceState(null,'',hash||location.pathname+location.search)}
  catch(error) {if(error.name!=='SecurityError') throw error}
}
function settle() {
  clearTimeout(scrubTimer)
  scrubbing=false
  renderer.shadowMap.autoUpdate=true
  dirty=true
  lastUpdate=-Infinity
}
function closeDrive() {
  if(!document.body.classList.contains('travelling')) return
  document.body.classList.remove('travelling')
  settle()
  controls.minDistance=80
  if(location.hash.startsWith('#drive-')) writeHash('')
}
function drive(id,metres,preview=false) {
  if(!preview) settle()
  const key=$('#direction').value, path=route.paths[key],length=path.at(-1)[2]
  const back=key==='west'||key==='fromAlfaro', alfaro=key==='toAlfaro'||key==='fromAlfaro'
  stop=id
  if(metres==null) {
    metres=stops[id][back?1:0]+(key==='fromAlfaro'?357:0)
    if(alfaro && id==='city') metres=back?178:24639
  }
  const d=chainage=Math.round(Math.min(length,Math.max(0,metres)))
  document.body.classList.add('travelling')
  $('#stops').style.flexDirection=back?'row-reverse':'row'
  for(const btn of $('#stops').children) btn.setAttribute('aria-pressed',id===btn.value)
  $('#distance').max=Math.round(length)
  $('#distance').value=d
  $('#km').value=((d===Math.round(length)?length:d)/1000).toFixed(2)+' / '+(length/1000).toFixed(2)+' km'
  $('#zoom-road').textContent=wide?'Road':'Overview'
  $('#zoom-road').setAttribute('aria-label',wide?'Switch to road view':'Switch to overview')
  driveHash='#drive-'+(id||d)+(wide?'-wide':'')+(back?'-back':'')+(alfaro?'-alfaro':'')
  if(!preview) writeHash(driveHash)
  const [x,z]=locate(path,d)

  deckY=roadwayY(key,d,x,z)
  const portrait=innerWidth/innerHeight<.75
  const bridge=id==='bridge',portal=id==='tunnel',town=id==='start'
  const ramp=alfaro && id==='city'
  let pitch=wide?(bridge?16:39):portal?5:bridge?5:town?24:ramp?19:10
  let dist=wide?(bridge?1050:1030)*(portrait?1.22:1):116
  let bearing
  if(wide) {
    const [a,b]=locate(path,d-52),[u,v]=locate(path,d+16)
    bearing=bridge?rad(portrait?106:63):Math.atan2(a-u,b-v)+rad(portrait?15:38)
  } else {
    // Keep the eye over the directed alignment at curves and split ramps.
    const reach=portal?54:bridge?(portrait?260:185):town?123:ramp?51:112
    const [a,b]=locate(path,Math.max(0,d-reach))
    const [u,v]=locate(path,Math.max(32,d))
    const chord=Math.hypot(a-u,b-v)
    if(chord<.9*Math.min(d,reach)) pitch=Math.max(pitch,24)
    bearing=Math.atan2(a-u,b-v)
    dist=Math.max(28,chord)/Math.cos(rad(pitch))
  }
  controls.minDistance=24
  active=-1
  inspectionName='Vía Centenario'
  $('#coverage').hidden=$('article').hidden=true
  controls.maxPolarAngle=Math.PI*.495
  move(x,z,dist,bearing,rad(pitch),true)
}
$('#journey').onclick=()=>{$('#direction').value='east';wide=true;drive('bridge')}
$('#exit-drive').onclick=()=>{
  closeDrive()
  $('#places').selectedIndex=views.length
  for(const button of $('nav').children) button.setAttribute('aria-pressed','false')
}
$('#stops').onclick=e=>{if(e.target.value) drive(e.target.value)}
$('#direction').onchange=()=>drive(stop||'bridge')
$('#zoom-road').onclick=()=>{wide=!wide;drive(stop,chainage)}
$('#distance').oninput=e=>{
  clearTimeout(scrubTimer)
  scrubbing=true
  renderer.shadowMap.autoUpdate=false
  drive(null,+e.target.value,true)
  scrubTimer=setTimeout(settle,130)
}
$('#distance').onchange=()=>{settle();writeHash(driveHash)}
$('#distance').onkeydown=e=>e.stopPropagation()
function visit() {
  const id=location.hash.slice(1)
  const trip=/^drive-(start|tunnel|west|bridge|east|city|[0-9]+)(-wide)?(-back)?(-alfaro)?$/.exec(id)
  if(trip) {
    const [,point,overview,back,alfaro]=trip
    $('#direction').value=alfaro?(back?'fromAlfaro':'toAlfaro'):(back?'west':'east')
    wide=!!overview
    return point in stops?drive(point):drive(null,+point)
  }
  if(/^view-\d+$/.test(id) && views[+id.slice(5)]) select(+id.slice(5),true)
  else inspect(id)
}
visit()
window.addEventListener('hashchange',visit)
for(const [label,rows] of [['Panama City tour',tour],['High-rise districts',skylineViews],['Avenues and transfers',avenueViews],['Pacora and Cerro Azul',pacoraViews],['Chagres and the north',northViews],['San Miguelito and hillsides',transitViews],['Paitilla and El Dorado',westViews],['Eastern Metro and airport',eastViews],['Stadiums and crossings',crossingViews]]) {
  const group=document.createElement('optgroup')
  group.label=label
  for(const [code,name] of rows) group.append(new Option(name,code))
  $('#areas').append(group)
}
for (const [code,name] of [...inspectionViews,...fieldViews.slice(tour.length+skylineViews.length+avenueViews.length+pacoraViews.length+northViews.length+transitViews.length+westViews.length+eastViews.length+crossingViews.length)]) {
  $('#areas').add(new Option(code+' · '+name,code))
}
$('#areas').onchange=e=>{
  inspect(e.target.value)
  e.target.value=''
}

function draw(now) {
  requestAnimationFrame(draw)
  // Orbit and walking still render on every change. Guarantee a trailing
  // demand scan even when the user stops between two streaming ticks.
  if (!dirty && !flight && !(scanDue && now-lastUpdate>=67)) return
  if(flight) {
    const t = Math.min(1,(now-flight.start)/780)
    const k = t*t*(3-2*t)
    target.lerpVectors(flight.from,flight.to,k)
    camera.position.lerpVectors(flight.eye,flight.to.clone().add(flight.offset),k)
    if(t===1) {flight=null; lastUpdate=-Infinity}
  }
  const previous = target.clone()
  target.set(T.MathUtils.clamp(target.x,bounds[0]+200,bounds[2]-200),0,
             T.MathUtils.clamp(target.z,bounds[1]+200,bounds[3]-200))
  target.y=deckY ?? elevation(target.x,target.z)
  camera.position.add(target).sub(previous)
  const floor=elevation(camera.position.x,camera.position.z)
  const minHeight=pavementViews.has(inspectionName)?pavementEye:3
  camera.position.y=Math.max(camera.position.y,floor+minHeight)
  controls.update()
  canvas.dataset.eyeAboveGround=(camera.position.y-floor).toFixed(3)
  canvas.dataset.focusElevation=target.y.toFixed(3)
  const d = controls.getDistance()
  scene.fog.density = .000245 - .000042*Math.min(1,d/2000)
  const lake=inspectionName==='Lago Miraflores · Both banks'
  if(lake)scene.fog.density*=.65
  const horizon=lake?24000:15500
  // At the low walking eye the asphalt can be closer than 2 m in the
  // lower corners. Retain depth precision for the long aerial views.
  const foreground=pavementViews.has(inspectionName)&&d<130 ? .65 : 2
  if(camera.far!==horizon||camera.near!==foreground) {
    camera.near=foreground
    camera.far=horizon
    camera.updateProjectionMatrix()
  }
  if(innerWidth<720) scene.fog.density+=.00038*(1-T.MathUtils.smoothstep(d,600,1400))
  const span = Math.min(2500,Math.max(400,d*.86))
  sun.position.set(-2750,3600,1650).add(target)
  sun.target.position.copy(target)
  const shadow = sun.shadow.camera
  Object.assign(shadow,{left:-span,right:span,top:span,bottom:-span,near:1,far:9000})
  shadow.updateProjectionMatrix()
  $('#north svg').style.transform = 'rotate('+controls.getAzimuthalAngle()+'rad)'
  const meters = 2*d*Math.tan(rad(camera.fov/2))/innerHeight
  const scale = [.5,1,2,5,10,20,50,100,200,500,1000].find(n=>n/meters>=50) || 1000
  $('#scale').style.width = scale/meters+'px'
  $('#scale').textContent = scale+' m'
  const started=performance.now()
  canvas.dataset.swap='0'
  scanDue=!scrubbing && now-lastUpdate<(flight?150:67)
  if (!scrubbing && !scanDue) {
    updateTiles()
    lastUpdate=now
  } else if(scanDue) canvas.dataset.ready='false'
  const updateMs=performance.now()-started
  renderer.render(scene,camera)
  canvas.dataset.stats = JSON.stringify({updateMs:+updateMs.toFixed(2),submitMs:+(performance.now()-started).toFixed(2),calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,tiles:tiles.size,
    ...renderer.info.memory,distanceM:+d.toFixed(2),...diagnostics})
  dirty = false
}
requestAnimationFrame(draw)

function details(title,body,links=[],record,refs=[]) {
  const el = $('#details')
  el.replaceChildren()
  const heading = document.createElement('h2')
  heading.textContent = title
  el.append(heading)
  for(const line of body) {
    const p = document.createElement('p')
    p.textContent = line
    el.append(p)
  }
  const index=document.querySelector('meta[name="open-pty-contributors"]')
  if(record&&index){
    const a=document.createElement('a')
    a.href=index.content+'#'+record
    a.textContent=record.startsWith('tile/')?'Base survey credits':'Contributor and references'
    el.append(a,document.createElement('br'))
  }
  // This small, generated index avoids downloading the entire ledger
  // in the progressive 3D viewer. Other builds omit these web links.
  if(index&&refs.length){
    const known=new Set(document.querySelector('meta[name="open-pty-study"]')?.content.split(' ')||[])
    for(const ref of new Set(refs)){
      if(!known.has(ref))continue
      const a=document.createElement('a')
      a.href=index.content+'survey.html#'+ref
      a.textContent='Street survey · '+ref
      el.append(a,document.createElement('br'))
    }
  }
  links.forEach((url,i)=>{
    const a = document.createElement('a')
    a.href = url
    a.target = '_blank'
    a.rel = 'noopener'
    const source=new URL(url,location.href)
    const osm=source.hostname==='www.openstreetmap.org' && source.pathname.match(/^\/(way|node|relation)\/(\d+)/)
    const label=osm ? 'OSM '+osm[1][0]+osm[2] : source.pathname.endsWith('/scenes/credits.json') ? 'Scene credits' : source.hostname.replace('www.','')
    a.textContent = (i?' · ':'')+label+' ↗'
    el.append(a)
  })
  $('article').hidden = false
}
$('article button').onclick = ()=>{$('article').hidden=true}
window.addEventListener('keydown',e=>{if(e.key==='Escape') $('article').hidden=true})
$('#info').onclick = ()=>details('Map guide',[
  'Drag to pan. Right-drag or use two fingers to orbit. Scroll or pinch to zoom. Tap a building for its height source.',
  'This view includes '+models.length+' Blender scenes with checked sources. Other buildings use ordinary map outlines. Bridge decks follow the mapped roads at estimated elevations.',
  'OpenStreetMap via Geofabrik · '+manifest.timestamp.slice(0,10)+' · ODbL 1.0',
  'Vía Centenario uses OSM road and woodland outlines. Profiles, structures, lighting and tree positions are estimates.',
  'Corredor Norte and Sur sections use estimated grades and supports. Río Abajo width, tidal level and stadium heights are estimates.',
  'Eastern roads follow OSM. Airport service decks are for context only. Tap landmarks and building parts to distinguish height tags, published figures and estimates.',
  'Metro tracks follow mapped alignments. Deck heights, grades and pier locations are estimates.',
  'Terrain uses the Copernicus GLO-30 surface in EGM2008 metres. A 25 m display grid refines San Miguelito and Panamá Norte within the 50 m regional grid. Decks and water levels are model estimates. Approach transitions vary by crossing. Airport aprons and selected sites are leveled. Heights use tags, levels × 3.2 m or type estimates. Landmark sources vary. Coverage ends at the extract frame.',
  'Trees and land cover in San Miguelito and the north, east, Rivera and Pan de Azúcar supplement OSM using ESA WorldCover 10 m 2021 v200, Zanaga et al. · CC BY 4.0. Urban tint does not imply an individual mapped building.',
  north.cover.credit,
  grid.credit,
  grid.disclaimer
],['https://www.openstreetmap.org/copyright','https://download.geofabrik.de/central-america/panama.html',grid.license,north.cover.doi,north.cover.license,'./scenes/credits.json'])
canvas.addEventListener('click',e=>{
  if(!start || Math.hypot(e.clientX-start[0],e.clientY-start[1])>(e.pointerType==="touch"?10:5)) return
  const ray = new T.Raycaster()
  ray.setFromCamera(new T.Vector2(2*e.clientX/innerWidth-1,1-2*e.clientY/innerHeight),camera)
  const hit = ray.intersectObjects(scene.children,true).find(h=>h.object.visible)
  const item = hit?.object.userData
  const m = item?.landmark
  if(m) {
    if(m.id==='clubdeyates'||m.id==='puertofiscal')return details(m.name,[
      'Blender waterfront · '+m.featureRef,
      m.modelNote,
      'Static water at −1.4 m · illustrative positions'
    ],m.sources,'scene/'+m.id)
    if(m.terrainFollowing && (m.id.startsWith('cinta')||m.id==='acera'||m.id==='ecuador'||m.id==='ecuadoroeste'||m.id==='balboasur'||m.id==='balboaoeste'||m.id==='paseotreinta'||m.id==='paseo32'||m.id==='parqueobalboa'||m.id==='crucebalboa'||m.id==='porras')) return details(m.name,[
      'Selected surface · '+hit.point.y.toFixed(1)+' m ASL',
      'Estimated grades and details · '+m.modelNote,
      'Blender landscape · '+m.featureRef
    ],m.sources,'scene/'+m.id)
    if(m.id==='urraca') return details(m.name,[
      'Selected surface · '+hit.point.y.toFixed(1)+' m ASL',
      'Estimated terrain and canopy · footbridge deck at 13.05 m ASL (estimate)',
      'Blender landscape · '+m.featureRef
    ],m.sources,'scene/'+m.id)
    const height=m.heightBasis==='Model estimate'?Math.round(m.heightM):m.heightM
    const dimension=m.roofM!=null ? m.roofM+' m roof · OSM height tag' : height+' m · '+m.heightBasis
    return details(m.name,[dimension,'Blender landmark · '+(m.modelNote??'Estimated details'),
      m.replaces[0] || m.featureRef || m.name],m.sources,'scene/'+m.id,m.replaces)
  }
  const deck=item?.decks?.find(r=>r.first<=hit.faceIndex && r.end>hit.faceIndex)
  const span=deck && models.find(m=>m.id===canalStructure(deck.id))
  if(deck)return details(deck.name || 'Mapped footway',[
    'Estimated '+(deck.footway?'footway':'road')+' surface · '+hit.point.y.toFixed(1)+' m ASL',
    'OSM alignment · w'+deck.id+' · estimated width and grade',
    span?span.modelNote:'Deck only. Piers, towers and cables are omitted.'
  ],['https://www.openstreetmap.org/way/'+deck.id+'/history/'+deck.version])
  const owner = item?.records?.find(r=>r.end>hit.faceIndex)
  const b = owner?.children?.find(r=>r.end>hit.faceIndex) ?? owner
  if(!b) { $('article').hidden = true; return }
  const basis = {canopy:'Estimated open roof above local grade',station:'Estimated station roof above local grade',height:'OSM height tag',levels:'Estimated from OSM levels × 3.2 m',type:'Estimated from building type','visual estimate':'Visual estimate from open photos · floor count unknown'}
  const refs=b.reference?[b.reference]:[...new Set([b.ref,b.parent].filter(Boolean))]
  const work=b.source==='worksite estimate'
  const label=b.reference?'Estimated frontage · OSM anchor only':'Mapped outline'
  const lines=[label,work?'Low pavilion in the dated photos':basis[b.source],refs.join(' · ')]
  if(work)lines.push('OSM plan · 26 levels · 100 m')
  if(b.ref==='coco-next'||b.ref==='w1324578191')lines.push('Construction study · observed stage only')
  if(b.hotelPoint) lines.splice(1,1,'Hilton Panama · n8243944690 · estimated frontage and height',
    'Partial model · entrance and podium only · floor count unknown')
  if(b.levels&&!work) lines.push(b.levels+' OSM levels · illustrative spacing')
  if(b.centro){
    lines.push('Generated Blender mesh · estimated finishes')
    if(b.parent==='w1340639853')lines.push('Outline reports 18 levels. Highest mapped section reports 15.')
    if(b.parent==='r18586318')lines.push('Outline reports 11 levels. Highest mapped section reports 9.')
    if(b.ref==='w1317288342')lines.push('Tower count inferred from the ten-level parent.')
    if(b.parent==='w1307997344')lines.push('Marked as construction in OpenStreetMap.')
    if(['w1431075076','w1353225819'].includes(b.ref))lines.push('Partial overlap · parent assignment estimated')
  }
  if(b.minimum) lines.push('Starts '+b.minimum+' m above model grade')
  const name=b.name||tour.find(([id])=>refs.includes(id))?.[1]
  const height=b.reference||work?'≈'+b.h:b.hotelPoint?'≈'+Math.round(b.h):b.h
  details((name?name+' · ':'')+height+' m',lines,refs.map(ref=>'https://www.openstreetmap.org/'+(ref[0]==='w'?'way/':ref[0]==='n'?'node/':'relation/')+ref.slice(1)),
    b.centro||b.hotelPoint?'district/'+(b.parent||b.ref):item.surveyTile,refs)
})
