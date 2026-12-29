// Original test code: CC0-1.0. Tile data: © OpenStreetMap contributors, ODbL-1.0.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {existsSync, readFileSync} from 'node:fs'
import {BufferGeometry, Float32BufferAttribute, Mesh, Raycaster, Vector2, Vector3} from 'three'
import {calidoniaFurniture} from '../src/calidonia.js'
import {tileMeshes} from '../src/geometry.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads} from '../src/metro.js'

const read = path => JSON.parse(readFileSync(new URL(path,import.meta.url)))
const city = read('../public/city/-1_0.json')
const cache = '../.cache/ne-local.json'
const checked = existsSync(new URL(cache,import.meta.url)) ? read(cache) : null
const [footway] = city.roads.filter(([id])=>id===696991672)
const heights = readFileSync(new URL('../public/relief/heights.bin',import.meta.url))
const ground = makeTerrain(read('../public/relief/grid.json'),
  heights.buffer.slice(heights.byteOffset,heights.byteOffset+heights.byteLength),nativePads())
const [mesh] = tileMeshes({roads:[footway],buildings:[]},new Set(),ground)
const position = mesh.geometry.attributes.position
const fixture = []
calidoniaFurniture({tint(){},quad(a,b,c,d){
  fixture.push(a,b,c,a,c,d)
}},footway[0],footway[3],ground)
const count = fixture.length
const vertices = Array.from({length:count},(_,i)=>new Vector3().fromBufferAttribute(position,i))
const plan = ([x,z]) => new Vector2(x,z)
const project = ({x,z}) => new Vector2(x,z)
const lift = p => p.y-ground(p.x,p.z)

function streetRibbons(axis,width,overlap) {
  return axis.slice(1).map((end,i)=>{
    const a = plan(axis[i]), b = plan(end)
    const d = b.clone().sub(a).normalize()
    const n = new Vector2(-d.y,d.x).multiplyScalar(width/2)
    a.addScaledVector(d,-overlap)
    b.addScaledVector(d,overlap)
    return [a.clone().add(n),b.clone().add(n),b.clone().sub(n),a.clone().sub(n)]
  })
}

const edges = ring => ring.map((p,i)=>[p,ring[(i+1)%ring.length]])
const inside = (p,ring) => edges(ring).reduce((hit,[a,b])=>
  (a.y>p.y)!==(b.y>p.y) && p.x<a.x+(b.x-a.x)*(p.y-a.y)/(b.y-a.y) ? !hit : hit,false)

function pointToEdge(p,a,b) {
  const d = b.clone().sub(a)
  const t = d.lengthSq() ? Math.max(0,Math.min(1,p.clone().sub(a).dot(d)/d.lengthSq())) : 0
  return p.distanceTo(a.clone().addScaledVector(d,t))
}

function edgeGap(a,b,c,d) {
  const u = b.clone().sub(a), v = d.clone().sub(c), offset = c.clone().sub(a)
  const cross = u.cross(v)
  if(Math.abs(cross)>1e-9) {
    const t = offset.cross(v)/cross, s = offset.cross(u)/cross
    if(t>=0 && t<=1 && s>=0 && s<=1) return 0
  }
  return Math.min(pointToEdge(a,c,d),pointToEdge(b,c,d),pointToEdge(c,a,b),pointToEdge(d,a,b))
}

function gap(triangle,rings) {
  if(triangle.some(p=>inside(p,rings[0]) && !rings.slice(1).some(r=>inside(p,r)))) return 0
  if(rings[0].some(p=>inside(p,triangle))) return 0
  return Math.min(...rings.flatMap(r=>edges(r).flatMap(ab=>edges(triangle).map(cd=>edgeGap(...ab,...cd)))))
}

const triangles = Array.from({length:count/3},(_,i)=>vertices.slice(3*i,3*i+3))
const services = [146798984,1586631586,834009786]
const nearby = ([x,z]) => x>-1490 && x< -1390 && z> -15 && z<110
// Pinned vertices omitted by tile simplification. Exercise the full path
// of each service even in a clean checkout without the extract cache.
const omittedServiceVertices = new Map([
  [146798984,[[1,[-1432.738,70.674]]]],
  [1586631586,[[1,[-1422.3022,41.2099]]]],
  [834009786,[[5,[-1426.7339,39.3518]]]]
])

function serviceAxis(id,axis) {
  if(checked) return checked['w'+id].p
  const full = axis.slice()
  for(const [i,p] of omittedServiceVertices.get(id)) {
    if(!full.some(q=>plan(p).distanceTo(plan(q))<.02)) full.splice(i,0,p)
  }
  return full
}

test('the rendered footway keeps its two-metre width and seven simplified stations',()=>{
  assert.equal(city.roads.filter(([id])=>id===footway[0]).length,1)
  assert.equal(footway[1],2)
  assert.equal(footway[3].length,7)
})

test('nine mapped stations retain both hospital landings and all three service crossings',
  {skip:!checked && 'Requires the local checked extract'},()=>{
  const mapped = checked.w696991672
  assert.equal(mapped.nodes.length,9)
  assert.equal(mapped.tags.covered,'yes')
  assert.deepEqual(footway[3],[0,1,2,4,5,6,8].map(i=>mapped.p[i].map(n=>Number(n.toFixed(2)))))
  const shared = (way,index,node) => {
    assert.equal(mapped.nodes[index],node)
    const other = checked['w'+way]
    assert.deepEqual(other.p[other.nodes.indexOf(node)],mapped.p[index])
  }
  shared(146800483,0,6545724551)
  assert.equal(checked.w146800483.nodes[3],6545724551)
  shared(146798984,1,11403494729)
  shared(1586631586,3,14431702397)
  shared(834009786,7,11403494730)
  shared(441587659,8,14431580631)
  shared(1586604059,8,14431580631)
  const junction = way => checked['w'+way].p[checked['w'+way].nodes.indexOf(14431702394)]
  assert.deepEqual(junction(1586631586),junction(834009786))
})

test('built posts and roof clear mapped pavement and adjacent footprints in plan',t=>{
  const roads = city.roads.filter(([id,,,axis])=>id!==footway[0] && axis.some(nearby))
  const buildings = city.buildings.filter(([, , ,rings])=>rings[0].some(nearby))
  const plots = buildings.map(([id,,,rings])=>[id,rings.map(r=>r.map(plan))])
  // The shared west landing also touches a checked building part.
  if(checked) plots.push(['w1586604059',[checked.w1586604059.p.map(plan)]])
  const roadPlots = roads.flatMap(([id,width,,axis])=>{
    if(!services.includes(id)) return streetRibbons(axis,width,.09*width).map(r=>[id,[r]])
    assert.equal(width,4)
    const axes = [axis,serviceAxis(id,axis)]
    return axes.flatMap(line=>streetRibbons(line,width,.09*width).map(r=>[id,[r]]))
  })
  const path = streetRibbons(footway[3],2,.18)
  let roadGap = Infinity, wallGap = Infinity, postGap = Infinity
  const serviceGaps = new Map(services.map(id=>[id,Infinity]))
  for(const triangle of triangles) {
    const projected = triangle.map(project)
    if(triangle.some(p=>lift(p)<.5)) {
      for(const ring of path) postGap = Math.min(postGap,gap(projected,[ring]))
    }
    for(const [id,rings] of roadPlots) {
      const clearance = gap(projected,rings)
      roadGap = Math.min(roadGap,clearance)
      if(serviceGaps.has(id)) serviceGaps.set(id,Math.min(serviceGaps.get(id),clearance))
    }
    for(const [,rings] of plots) wallGap = Math.min(wallGap,gap(projected,rings))
  }
  assert.ok(postGap>.10,`post setback ${postGap}`)
  assert.ok(roadGap>.25,`road clearance ${roadGap}`)
  assert.ok(wallGap>.25,`footprint clearance ${wallGap}`)
  t.diagnostic(`Post to footway ${postGap.toFixed(2)} m, fixture to footprint ${wallGap.toFixed(2)} m`)
  for(const [id,value] of serviceGaps) t.diagnostic(`w${id} pavement clearance ${value.toFixed(2)} m`)
})

test('posts seat in the terrain and the roof clears the rendered footway in world elevation',t=>{
  assert.ok(count>0 && count<position.count)
  assert.deepEqual(Array.from(position.array.slice(0,count*3)),fixture.flat().map(Math.fround))
  const foundations = vertices.filter(p=>lift(p)<0)
  assert.ok(foundations.length>=24)
  for(const p of foundations) assert.ok(Math.abs(lift(p)+.025)<.002)
  const roof = triangles.filter(face=>face.every(p=>lift(p)>2))
  assert.ok(roof.length>0)
  assert.ok(roof.flat().every(p=>lift(p)>2.65 && lift(p)<3.55))

  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(position.array.slice(count*3),3))
  const pavement = new Mesh(geometry,mesh.material)
  const down = new Vector3(0,-1,0)
  let clearance = Infinity
  for(const [a,b,c] of roof) {
    for(let i=0;i<=4;i++) for(let j=0;j<=4-i;j++) {
      const point = a.clone().lerp(b,i/4).addScaledVector(c.clone().sub(a),j/4)
      const [hit] = new Raycaster(point,down).intersectObject(pavement)
      if(hit) clearance = Math.min(clearance,hit.distance)
    }
  }
  assert.ok(clearance>2.35 && clearance<3,`headroom ${clearance}`)
  const span = points=>[Math.min(...points.map(p=>p.y)),Math.max(...points.map(p=>p.y))]
    .map(y=>y.toFixed(2)).join(' to ')
  t.diagnostic(`Sampled pavement headroom ${clearance.toFixed(2)} m. `+
    `World Y foundations ${span(foundations)} m and roof/framing ${span(roof.flat())} m`)
})
