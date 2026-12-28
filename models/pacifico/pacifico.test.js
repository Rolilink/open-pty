import test from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import { build } from './index.js'

// Independent city-tile outlines, Dec 26 extract (© OpenStreetMap
// contributors, ODbL). Keep only the five rings so no tile build is needed.
const plans = {
  w573290163: [
    [-8288.16,5554.26],[-8287.95,5594.46],[-8282.84,5594.43],[-8282.87,5587.62],
    [-8277.30,5587.60],[-8277.28,5593.63],[-8270.75,5593.59],[-8270.71,5601.52],
    [-8230.59,5601.32],[-8230.60,5599.05],[-8208.11,5598.94],[-8208.16,5592],
    [-8230.66,5592.11],[-8230.70,5584.63],[-8229.41,5584.62],[-8229.42,5582.93],
    [-8225.06,5583.05],[-8219.26,5582.87],[-8219.33,5568.27],[-8229.58,5568.33],
    [-8229.62,5560.34],[-8230.44,5560.35],[-8230.50,5547.89],[-8231.63,5547.90],
    [-8231.68,5539.25],[-8244.59,5539.32],[-8244.58,5541.08],[-8254.75,5541.12],
    [-8254.78,5536.41],[-8267.36,5536.48],[-8267.31,5548.20],[-8269.77,5548.22],
    [-8269.74,5554.16],
  ],
  w30902966: [[-8410.71,5903.37],[-8334.24,5971.04],[-8281.38,5912.07],[-8357.85,5844.40]],
  w30902968: [[-8497.43,6143.44],[-8410.58,6144.38],[-8408.70,6044.98],[-8495.53,6044.03]],
  w30902970: [[-8403.04,6275.68],[-8342.64,6338.52],[-8274.68,6275.68],[-8336.97,6212.85]],
  w30902972: [[-8296.25,6393.57],[-8241.60,6449.33],[-8166.30,6376.48],[-8220.99,6320.70]],
}

const models = build(T)
function cityOrigin({ lon, lat }) {
  return new T.Vector3((lon+79.52)*109967,0,(8.97-lat)*110601)
}

test('one estimated-height landmark per mapped building, with direct attribution', () => {
  assert.deepEqual(models.flatMap(m => m.replaces).sort(),Object.keys(plans).sort())
  assert.equal(new Set(models.map(m => m.name)).size,5)
  for (const m of models) {
    assert.equal(m.replaces.length,1)
    assert.equal(m.heightBasis,'Model estimate')
    assert.ok(m.sources.includes('https://www.openstreetmap.org/way/'+m.replaces[0].slice(1)))
    assert.ok(m.sources.some(url => url.includes('/wiki/File:')))
    assert.ok(m.sources.every(url => new URL(url).protocol === 'https:'))
  }
})

for (const { object, name, heightM } of models) test(name, () => {
  assert.ok(object.isGroup && object.name === name)
  assert.equal(object.children.length,1)
  const mesh = object.children[0]
  assert.ok(mesh.isMesh && mesh.material.vertexColors)
  const bounds = new T.Box3().setFromObject(object)
  const center = bounds.getCenter(new T.Vector3())
  assert.ok(Math.hypot(center.x,center.z,bounds.min.y)<1e-4)
  assert.ok(Math.abs(bounds.max.y-heightM)<0.006)
  const { index, attributes: { position, color, normal } } = mesh.geometry
  assert.ok(index.count>0 && index.count<=12000 && index.count%3===0)
  for (const attr of [position,color,normal]) {
    assert.equal(attr.count,position.count)
    assert.ok(attr.array.every(Number.isFinite))
  }
  assert.ok(color.array.every(c => c>=0 && c<=1))
  const a = new T.Vector3(), b = a.clone(), c = a.clone(), n = a.clone()
  for (let i=0;i<index.count;i+=3) {
    a.fromBufferAttribute(position,index.getX(i))
    b.fromBufferAttribute(position,index.getX(i+1))
    c.fromBufferAttribute(position,index.getX(i+2))
    const cross = b.sub(a).cross(c.sub(a))
    assert.ok(cross.lengthSq()>1e-10,'degenerate triangle '+i/3)
    cross.normalize()
    for (let j=i;j<i+3;j++) {
      n.fromBufferAttribute(normal,index.getX(j))
      assert.ok(Math.abs(n.dot(cross)-1)<0.001,'inconsistent face normal '+i/3)
    }
  }
})

// Compare silhouettes on a 0.5 m grid in city coordinates. Scan-fill only
// upward-facing triangles to catch both missing roofs and flipped winding.
function paint(mask, points) {
  const rows = points.map(p=>p.y)
  for (let row=Math.ceil(Math.min(...rows)); row<Math.max(...rows); row++) {
    const hits = []
    let a = points.at(-1)
    for (const b of points) {
      if ((a.y>row)!==(b.y>row)) hits.push(a.x+(b.x-a.x)*(row-a.y)/(b.y-a.y))
      a = b
    }
    hits.sort((a,b)=>a-b)
    for (let i=0;i<hits.length;i+=2) {
      mask.fill(1,row*320+Math.ceil(hits[i]),row*320+Math.ceil(hits[i+1]))
    }
  }
}

test('upward-facing surfaces cover the mapped plans, with limited trim overhang', () => {
  for (const m of models) {
    const id = m.replaces[0], origin = cityOrigin(m)
    const map = new Uint8Array(320*320), roof = new Uint8Array(map.length)
    const grid = (x,z) => new T.Vector2(160+2*x,160+2*z)
    paint(map,plans[id].map(([x,z])=>grid(x-origin.x,z-origin.z)))
    const { index, attributes: { position } } = m.object.children[0].geometry
    const vertex = i => grid(position.getX(index.getX(i)),position.getZ(index.getX(i)))
    for (let i=0;i<index.count;i+=3) {
      const triangle = [vertex(i),vertex(i+1),vertex(i+2)]
      if (T.ShapeUtils.isClockWise(triangle)) paint(roof,triangle)
    }
    let common = 0, union = 0, mapped = 0
    for (let i=0;i<map.length;i++) {
      common += map[i] & roof[i]
      union += map[i] | roof[i]
      mapped += map[i]
    }
    assert.ok(common/mapped>0.99,id+' missing mapped area')
    assert.ok(common/union>0.95,id+' excess overhang or misaligned plan')
  }
})

test('w794429001 passes under the entrance, with an elevated central roof light', () => {
  const m = models[0], origin = cityOrigin(m)
  const up = new T.Vector3(0,1,0)
  function clearance(x,z) {
    const start = new T.Vector3(x,0,z).sub(origin)
    return new T.Raycaster(start,up).intersectObject(m.object)[0]?.distance
  }
  for (const x of [-8227,-8225.07,-8223.15]) {
    for (let z=5568.6;z<5583;z+=0.5) {
      const h = clearance(x,z)
      assert.ok(h>5.5 && h<6.2,'drive canopy at '+[x,z])
    }
    assert.ok(clearance(x,5575)>clearance(x,5570)+0.25)
  }
})

test('four correctly oriented barrel vaults rise above paired lean-to roofs', () => {
  for (const m of models.slice(1)) {
    const ring = plans[m.replaces[0]]
    const edges = ring.map(([x,z],i) => {
      const [u,v] = ring[(i+1)%4]
      return new T.Vector3(u-x,0,v-z)
    })
    const across = edges.sort((a,b)=>b.length()-a.length())[0]
    function top(t) {
      const start = across.clone().multiplyScalar(t)
      start.y = 40
      const hit = new T.Raycaster(start,new T.Vector3(0,-1,0)).intersectObject(m.object)[0]
      return hit.point.y
    }
    assert.ok(Math.abs(top(0)-m.heightM)<0.3)
    for (const s of [-1,1]) {
      assert.ok(top(0)>top(0.25*s)+2)
      assert.ok(top(0.25*s)>top(0.38*s)+3)
      assert.ok(top(0.46*s)>7 && top(0.46*s)<11)
    }
  }
})

test('door recesses and tail slots face the intended ends of the four hangars', () => {
  // Sample at the midpoint of the corresponding OSM edge. These check
  // the depicted door poses, which are choices for this reconstruction.
  const ends = [
    [1,0,true,true], [2,3,false,false], [3,1,true,false], [4,1,true,true],
  ]
  for (const [index,edge,open,slot] of ends) {
    const m = models[index]
    const ring = plans[m.replaces[0]]
    const [x,z] = ring[edge], [u,v] = ring[(edge+1)%4]
    const center = new T.Vector3((x+u)/2,0,(z+v)/2).sub(cityOrigin(m))
    const inward = center.clone().normalize().negate()
    function recess(y) {
      const start = center.clone().addScaledVector(inward,-3).setY(y)
      return new T.Raycaster(start,inward).intersectObject(m.object)[0].distance-3
    }
    assert.ok(open ? recess(4)>8 : recess(4)<2)
    assert.ok(slot ? recess(14)>8 : Math.abs(recess(14))<0.1)
    assert.ok(Math.abs(recess(19))<0.1)
  }
})
