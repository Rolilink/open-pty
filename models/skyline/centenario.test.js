import test from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import { buildRoad } from './centenario.js'

const road = (id,points,extra = {}) => ({id,points,width:10,lanes:2,...extra})
const build = (...ways) => buildRoad(T,ways)
const hit = (g,p,d,far = Infinity) =>
  new T.Raycaster(new T.Vector3(...p),new T.Vector3(...d),0,far).intersectObject(g)[0]
const top = (g,x,z,y=150) => hit(g,[x,y,z],[0,-1,0])?.point.y
const near = (a,b) => assert.ok(Math.abs(a-b)<0.002, a+' != '+b)
const triangles = g => g.children.reduce((n,m) => n+m.geometry.index.count/3,0)

test('global graded pavement, indexed batches, no repeated ways or Puente decks', () => {
  const points = [[-13010,99,80],[-13010,99,80],[-12980,102,80],[-12950,104,92]]
  const way = road(13,points)
  const before = structuredClone(way)
  const g = build(way,way,road(14,[]),road(15,[points[0]]),road(147612784,points),road('w147612785',points))
  assert.deepEqual(way,before)
  assert.ok(g.isGroup && g.position.length() === 0)
  assert.equal(triangles(g),triangles(build(way)))
  assert.equal(build(road(147612784,points),road(147612785,points)).children.length,0)
  near(top(g,-12993,80,100.72),100.7) // below the raised dash
  for (const {geometry} of g.children) {
    assert.ok(geometry.index)
    for (const attr of Object.values(geometry.attributes)) assert.ok(attr.array.every(Number.isFinite))
    const t = new T.Triangle(), idx = geometry.index.array
    for (let i=0; i<idx.length; i+=3) {
      t.setFromAttributeAndIndices(geometry.attributes.position,idx[i],idx[i+1],idx[i+2])
      assert.ok(t.getArea()>0)
    }
  }
})

test('lane paint carries across split ways, with solid centre on two-way streets', () => {
  const a = road(1,[[0,7,0],[14,7,0]])
  const b = road(2,[[14,7,0],[40,7,0]])
  const g = build(b,a)
  for (const x of [2,13.5,15,27]) near(top(g,x,0),7.035)
  for (const x of [8,18,21,34]) near(top(g,x,0),7)
  const town = build({...a,oneway:false})
  near(top(town,8,0),7.035)
  near(top(town,8,4.99),7)
  assert.equal(top(town,8,5.1),undefined)
})

test('both sides share a miter at a curved width transition', () => {
  const g = build(road(1,[[0,1,0],[50,1,0]]),road(2,[[50,1,0],[90,1,30]],{width:14,lanes:3}))
  for (const z of [-5.9,-2,0,3,5.9]) {
    for (const d of [-0.025,0.025]) near(top(g,50-z/3+d,z),1)
  }
})

test('split tunnel has two open 2 m collars, continuous floor and no intermediate structures', () => {
  const g = build(road(1,[[0,2,0],[17,2,0]],{tunnel:true}),road(2,[[17,2,0],[55,2,0]],{tunnel:true}))
  for (const x of [0.1,1.9,53.1,54.9]) {
    near(top(g,x,0),8.25)
    near(hit(g,[x,3,0],[0,1,0])?.point.y,7.5)
  }
  for (const x of [2.1,16,17.5,52.9]) near(top(g,x,2),2)
  for (const z of [-4.99,0,4.99]) for (const y of [2.1,7.49]) {
    assert.equal(hit(g,[-2,y,z],[1,0,0]),undefined)
    assert.equal(hit(g,[57,y,z],[-1,0,0]),undefined)
  }
})

test('viaduct has a clear running surface, open middle span and ground-bounded supports', () => {
  const g = build(road(1,[[0,24,0],[100,24,0]],{bridge:true,groundY:[13,15]}))
  near(top(g,50,4.95),24)
  near(top(g,50,5.2),24.92)
  near(hit(g,[50,14,0],[0,1,0])?.point.y,22.35)
  assert.equal(hit(g,[50,18,-12],[0,0,1]),undefined)
  assert.ok(hit(g,[25,18,-12],[0,0,1]))
  near(new T.Box3().setFromObject(g).min.y,13+0.8*0.02-0.35)
})

// © OpenStreetMap contributors, ODbL. Mapped endpoints from the cached Panama
// extract in city.py metres. Heights below are test grades only.
test('the four mapped Puente ties retain their skew and both Vía Centenario tunnels have open floors', () => {
  const pairs = [
    [[-13020.181,-6348.320],[-13007.458,-6339.074]],
    [[-12331.040,-7139.560],[-12317.382,-7127.681]],
  ]
  for (const [i,pair] of pairs.entries()) {
    const [a,b] = pair, len = Math.hypot(b[0]-a[0],b[1]-a[1])
    for (const [j,[x,z]] of pair.entries()) {
      const g = build(road(i*2+j,[[x,104,z],[x+(i?90:-90),100,z+(i?-110:110)]],{lanes:3,width:13.4}))
      const p = g.children[0].geometry.attributes.position
      for (const sign of [-1,1]) {
        const end = new T.Vector3(x+sign*6.7*(b[0]-a[0])/len,104,z+sign*6.7*(b[1]-a[1])/len)
        let min = Infinity
        for (let k=0; k<p.count; k++) min = Math.min(min,end.distanceTo(new T.Vector3().fromBufferAttribute(p,k)))
        assert.ok(min < 0.002)
      }
    }
  }
  for (const [id,a,b] of [
    [1329174229,[-14670.467,858.153],[-14724.592,869.136]],
    [1329174232,[-14721.876,933.295],[-14611.194,893.910]],
  ]) {
    const g = build(road(id,[[a[0],50,a[1]],[b[0],52,b[1]]],{tunnel:true}))
    near(top(g,(a[0]+b[0])/2,(a[1]+b[1])/2,51.02),51)
  }
})

test('only flagged one-way verges carry rails and a single row of paired lamps', () => {
  const a = road(1,[[0,10,0],[120,10,0]],{median:true,lights:true,groundY:[9,9]})
  const b = road(2,[[120,10,-16],[0,10,-16]],{median:true})
  const g = build(a,b)
  // Two 10 m carriageways leave 6 m between their edges. Pole at z = -8.
  near(top(g,22,-8),20.65)
  near(top(g,22,-8+3.65),21.4)
  near(top(g,22,-8-3.65),21.4)
  near(top(g,68,-8),20.65)
  assert.equal(top(g,98,-8),undefined)
  assert.ok(hit(g,[40,10.77,0],[0,0,-1],5.56))
  assert.ok(hit(g,[40,10.77,-16],[0,0,1],5.56))
  for (const z of [-20.98,-11.02,-4.98,4.98])
    assert.equal(hit(g,[0,10.4,z],[1,0,0],120),undefined)
  for (const kind of [{oneway:false},{tunnel:true},{bridge:true}])
    assert.equal(triangles(build({...a,...kind})),triangles(build({...a,...kind,lights:false,median:false})))
})

test('a crossing ramp interrupts the rail and suppresses the mast, as does a pinched median', () => {
  const a = road(1,[[0,10,0],[100,10,0]],{median:true,lights:true})
  const ramp = road(2,[[22,10,-30],[22,10,15]],{width:6,lanes:1})
  const g = build(a,ramp)
  for (const x of [19.05,22,24.95]) {
    assert.equal(hit(g,[x,10.71,-25],[0,0,1],40),undefined)
    assert.equal(hit(g,[x,12,-25],[0,0,1],40),undefined)
  }
  assert.ok(hit(g,[32,10.7,0],[0,0,-1],6))
  const tight = build(a,road(3,[[100,10,-11],[0,10,-11]],{median:true}))
  near(new T.Box3().setFromObject(tight).max.y,10.035)
})

test('concrete transverse beams frame a recessed soffit without reducing clearance', () => {
  const g = build(road(1,[[0,10,0],[55,10,0]],{tunnel:true}))
  for (const sign of [-1,1]) for (const z of [-4.96,0,4.96]) {
    const ceiling = s => hit(g,[sign === 1 ? s : 55-s,11,z],[0,1,0])?.point.y
    near(ceiling(0.2),15.5)
    near(ceiling(1),15.94)
    near(ceiling(1.8),15.5)
    assert.equal(ceiling(2.1),undefined)
  }
})

test('retaining skirts follow each verge below the 0.30 m lip, including terrain dips', () => {
  // A 5.15 m drop on one side, a typical 0.76 m on the other. The
  // intermediate 5 m terrain vertex is lower than both endpoint samples.
  const elevation = (x,z) => z < 0 ? 9.24 : 4.85+Math.abs(x-5)*0.5
  const g = build(road(1,[[0,10,0],[10,10,0]],{groundY:[9.24,9.24],elevation}))
  const side = (z,y) => hit(g,[5,y,z],[0,0,-Math.sign(z)],4)
  near(side(-7,9.25).point.z,-5)
  assert.equal(side(-7,8.8),undefined)
  near(side(7,4.86).point.z,5)
  assert.equal(side(7,4.7),undefined)
  for (const z of [-4.95,2,4.95]) near(top(g,5,z),10)
  assert.equal(hit(g,[-1,8,0],[1,0,0],12),undefined)
})

test('groundY covers missing edge samples and skirts stop at bridge and tunnel mouths', () => {
  const elevation = () => NaN
  const groundY = [9,4]
  const normal = road(1,[[0,10,0],[10,10,0]],{groundY,elevation})
  const bridge = road(2,[[10,10,0],[60,10,0]],{bridge:true,groundY:[4,4]})
  const tunnel = road(3,[[60,10,0],[100,10,0]],{tunnel:true,groundY:[4,4]})
  const g = build(normal,bridge,tunnel)
  near(hit(g,[5,6.51,7],[0,0,-1]).point.z,5)
  assert.equal(hit(g,[5,6.3,7],[0,0,-1]),undefined)
  for (const x of [10.1,35,59.9,61,80,99])
    assert.equal(hit(g,[x,7,7],[0,0,-1],14),undefined)
  near(top(g,35,2),10)
  near(top(g,80,2),10)
  for (const w of [bridge,tunnel]) {
    const unexpected = () => assert.fail('structure queried skirt elevations')
    assert.equal(triangles(build({...w,elevation:unexpected})),triangles(build(w)))
  }
})

test('openEdges removes whole intersected parapets and their reflectors on the requested side', () => {
  const way = road(97,[0,10,20,30,40].map(x=>[x,24,0]),{bridge:true})
  const openEdges = [[1,15,16],[-1,20,30],[1,32,32]]
  const before = structuredClone(openEdges)
  const g = build({...way,openEdges})
  assert.deepEqual(openEdges,before)
  // Panels at 13.5 and 26 m. The first lies outside the short opening but
  // inside its omitted section. Touching a boundary alone keeps the next span.
  for (const [sign,x] of [[1,13.5],[-1,26]]) {
    assert.equal(hit(g,[x,24.64,0],[0,0,sign],5.5),undefined)
    assert.equal(top(g,x,5.2*sign),undefined)
    near(top(g,x,-5.2*sign),24.92)
    near(top(g,x,4.96*sign),24)
  }
  near(top(g,35,5.2),24.92)
  assert.equal(triangles(build(way)),triangles(build({...way,openEdges:[]})))
  const legacy = build({...way,id:147613381,openEdges:[[-1,25,28]]})
  assert.equal(top(legacy,5,5.2),undefined)
  assert.equal(top(legacy,26,-5.2),undefined)
  near(top(legacy,26,5.2),24.92)
})

test('singlePiers samples offset ground, spans the shaft and keeps existing bents', () => {
  const way = road(98,[[0,20,0],[60,20,0]],{bridge:true,piers:[30],groundY:[9,12]})
  const singlePiers = [[10,3.6],[40,-2],[50,1]]
  const g = build({...way,singlePiers,elevation:(x,z) => {
    if (x===10) { near(z,3.6); return 6 }
    return x===50 ? 17.6 : NaN
  }})
  const up = (x,z) => hit(g,[x,0,z],[0,1,0])?.point.y
  near(up(10,3.6),5.65)
  near(up(40,-2),10.65) // interpolated groundY minus embed
  near(up(10.59,4.19),5.65)
  near(up(10.61,4.19),17.5) // 1.25 m cap, 1.20 m shaft
  near(up(10,-3.19),17.5)
  near(up(10,-3.21),18.35)
  near(up(50,1),18.35) // no room for a shaft
  near(up(30,1.95),10.15)
  assert.equal(triangles(g),triangles(build(way))+48)
})
