import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {tileMeshes,ocean} from './geometry.js'

const $ = selector => document.querySelector(selector)
const canvas = $('#city')
const renderer = new T.WebGLRenderer({canvas,antialias:true})
renderer.shadowMap.enabled = true
renderer.shadowMap.type = T.PCFShadowMap
const scene = new T.Scene()
scene.background = new T.Color(0xd6ebee)
scene.fog = new T.FogExp2(0xd6ebee,.000245)
const camera = new T.PerspectiveCamera(43,1,2,30000)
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
scene.add(sun,sun.target,new T.HemisphereLight(0xf1faff,0xb5c7d2,1.75),ocean())
async function load(file) {
  const res = await fetch('/city/'+file)
  if (!res.ok) throw Error(file)
  return res.json()
}
const manifest = await load('manifest.json')
const models = Object.entries(import.meta.glob('../models/*/index.js',{eager:true}))
  .flatMap(([path,module])=>module.build(T).map(m=>({...m,
    heightBasis:path.includes('/casco/')?'Model estimate':'Published height · Wikipedia'})))
const replaced = new Set(models.flatMap(m=>m.replaces || []))
// These two mapped storey layers share their roof elevation. Keep the
// larger envelope in the scene and both source rows in the database.
if (manifest.timestamp==='2026-12-26T21:21:21Z') replaced.add('w388733604')
for (const m of models) {
  m.object.position.set((m.lon-manifest.origin[0])*manifest.scale[0],0,
                       (manifest.origin[1]-m.lat)*manifest.scale[1])
  m.object.traverse(child=>{
    if(child.isMesh) {
      child.castShadow = child.receiveShadow = true
      child.userData.landmark = m
    }
  })
  scene.add(m.object)
}

const views = [
  ['Bayfront',-575,-818,1840,22,22],
  ['Casco Viejo',-1645,1930,330,66,33],
  ['Av. Balboa',-473,-855,1050,52,22],
  ['Downtown',91,-1540,790,34,27],
  ['Punta Pacífica',1145,-528,1010,104,23],
  ['Costa del Este',5975,-4810,1110,15,25],
  ['San Felipe',-1815,1978,315,-93,40],
  ['Teatro',-1440,1935,186,143,34],
]
const pending = new Map(), tiles = new Map(), failed = new Set()
const target = controls.target
const {bounds,size} = manifest
let dirty = true, flight, active = 0, lastUpdate = -Infinity
const rad = T.MathUtils.degToRad

function updateTiles() {
  const range = Math.min(6400,3000+controls.getDistance())
  const distance = t=>Math.hypot((t.x+.5)*size-target.x,(t.z+.5)*size-target.z)
  const desired = manifest.tiles.filter(t=>distance(t)<range+size*.71).sort((a,b)=>distance(a)-distance(b))
  for (const [t,meshes] of tiles) {
    if(distance(t)>range+size*1.25) {
      for (const m of meshes) { scene.remove(m); m.geometry.dispose() }
      tiles.delete(t)
    }
  }
  for (const t of desired) {
    if(pending.size>=3) break
    if(tiles.has(t)||pending.has(t)||failed.has(t)) continue
    pending.set(t,true)
    load(t.file).then(data=>{
      const meshes = tileMeshes(data,replaced)
      tiles.set(t,meshes)
      scene.add(...meshes)
    }).catch(e=>{failed.add(t); console.error(e)}).finally(()=>{
      pending.delete(t)
      lastUpdate = -Infinity
      dirty = true
    })
  }
  const ready = !pending.size && !flight && !failed.size
  canvas.dataset.ready = String(ready)
  $('#status').textContent = failed.size ? 'Some tiles unavailable' :
    (ready ? (active<0 ? 'Explore' : views[active][0])+'  ·  '+models.length+' landmarks' : 'Loading city…')
}

function move(x,z,d,bearing,elevation,immediate=false) {
  const to = new T.Vector3(x,0,z)
  const offset = new T.Vector3().setFromSphericalCoords(d,Math.PI/2-elevation,bearing)
  if(immediate || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    flight = null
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
  active = i
  const [,x,z,d,b,e] = views[i]
  const portrait = innerWidth/innerHeight < .75
  if (portrait && i===6) move(-1800,1911,224,rad(-99),rad(38),immediate)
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
  move(target.x,target.z,T.MathUtils.clamp(controls.getDistance()*multiplier,80,5800),
    north ? 0 : controls.getAzimuthalAngle(),Math.PI/2-controls.getPolarAngle())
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
  flight = null
  active = -1
  $('#places').selectedIndex = views.length
  for(const button of $('nav').children) button.setAttribute('aria-pressed','false')
  dirty = true
})
controls.addEventListener('change',()=>{dirty = true})
select(0,true)

function draw(now) {
  requestAnimationFrame(draw)
  if (!dirty && !flight) return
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
  camera.position.add(target).sub(previous)
  controls.update()
  const d = controls.getDistance()
  scene.fog.density = .000245 - .000042*Math.min(1,d/2000)
  const span = Math.min(2500,Math.max(400,d*.86))
  sun.position.set(-2750,3600,1650).add(target)
  sun.target.position.copy(target)
  const shadow = sun.shadow.camera
  Object.assign(shadow,{left:-span,right:span,top:span,bottom:-span,near:1,far:9000})
  shadow.updateProjectionMatrix()
  $('#north svg').style.transform = 'rotate('+controls.getAzimuthalAngle()+'rad)'
  const meters = 2*d*Math.tan(rad(camera.fov/2))/innerHeight
  const scale = [5,10,20,50,100,200,500,1000].find(n=>n/meters>=50) || 1000
  $('#scale').style.width = scale/meters+'px'
  $('#scale').textContent = scale+' m'
  if (now-lastUpdate>150 || !flight) {
    updateTiles()
    lastUpdate=now
  }
  renderer.render(scene,camera)
  canvas.dataset.stats = JSON.stringify({calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,tiles:tiles.size})
  dirty = false
}
requestAnimationFrame(draw)

function details(title,body,links=[]) {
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
  links.forEach((url,i)=>{
    const a = document.createElement('a')
    a.href = url
    a.target = '_blank'
    a.rel = 'noopener'
    a.textContent = (i?' · ':'')+new URL(url,location.href).hostname.replace('www.','')+' ↗'
    el.append(a)
  })
  $('article').hidden = false
}
$('article button').onclick = ()=>{$('article').hidden=true}
window.addEventListener('keydown',e=>{if(e.key==='Escape') $('article').hidden=true})
$('#info').onclick = ()=>details('Map guide',[
  'Drag to pan. Right-drag or use two fingers to orbit. Scroll or pinch to zoom. Tap a building for its height source.',
  'OpenStreetMap via Geofabrik · '+manifest.timestamp.slice(0,10)+' · ODbL 1.0',
  'Flat ground. Heights use OSM tags, levels × 3.2 m or type estimates. Tower heights follow Wikipedia. Casco landmark heights are model estimates. Coverage ends at the extract frame.'
],['https://www.openstreetmap.org/copyright','https://download.geofabrik.de/central-america/panama.html'])
let start
canvas.addEventListener('pointerdown',event=>{start=[event.clientX,event.clientY]})
canvas.addEventListener('click',e=>{
  if(!start || Math.hypot(e.clientX-start[0],e.clientY-start[1])>(e.pointerType==="touch"?10:5)) return
  const ray = new T.Raycaster()
  ray.setFromCamera(new T.Vector2(2*e.clientX/innerWidth-1,1-2*e.clientY/innerHeight),camera)
  const hit = ray.intersectObjects(scene.children,true)[0]
  const item = hit?.object.userData
  const m = item?.landmark
  if(m) return details(m.name,[(m.heightBasis==='Model estimate'?Math.round(m.heightM):m.heightM)+' m · '+m.heightBasis,'Original landmark reconstruction'],m.sources)
  const b = item?.records?.find(r=>r.end>hit.faceIndex)
  if(!b) { $('article').hidden = true; return }
  const basis = {height:'OSM height tag',levels:'Estimated from OSM levels × 3.2 m',type:'Estimated from building type'}
  details(b.h+' m',[basis[b.source],b.ref],['https://www.openstreetmap.org/'+(b.ref[0]==='w'?'way/':'relation/')+b.ref.slice(1)])
})
