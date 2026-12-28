import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {cutTerrain,locate,tunnelRoofs,driveHeight,localRoad} from '../src/centenario.js'
import {makeTerrain,groundGeometry} from '../src/relief.js'
import {buildRoad} from '../models/skyline/centenario.js'

const read=p=>JSON.parse(readFileSync(p))
const {centenario:trips,source}=read('routes.json')
const data=read('public/centenario.json')
const {ways,paths,forest}=data
const byId=new Map(ways.map(w=>[w.id,w]))
const ground=cutTerrain(makeTerrain(read('public/relief/grid.json'),
  readFileSync('public/relief/heights.bin').buffer),ways)
const length=w=>w.points.slice(1).reduce((sum,[x,,z],i)=>
  sum+Math.hypot(x-w.points[i][0],z-w.points[i][2]),0)

test('four directed trips connect town, both tunnel bores, the main crossing and the correct city ramps',()=>{
  assert.deepEqual(data.source,source)
  assert.equal(source.sha256,read('public/city/manifest.json').sha256)
  const outbound=[160390028,1262628878,1329174232,147612785]
  const inbound=[147612784,1329174229,147614169,147614184,1000539352]
  for(const [key,distance,ids] of [
    ['east',24752.64,[...outbound,147613383]],
    ['west',26738.02,[563650048,...inbound]],
    ['toAlfaro',25950.12,[...outbound,42936329,621247286]],
    ['fromAlfaro',27095.22,[147613394,1264540514,147613382,563650048,...inbound]]
  ]) {
    const trip=trips[key],path=paths[key]
    assert.deepEqual(trip.ways.filter(id=>ids.includes(id)),ids)
    assert.ok(!trip.ways.some(id=>[366354632,1227045728].includes(id)))
    assert.ok(trip.ways.every(id=>byId.has(id)||[147612784,147612785].includes(id)))
    assert.equal(trip.lengthM,distance)
    assert.equal(path.at(-1)[2],distance)
    for(let i=1;i<path.length;i++) {
      const [x,z,d]=path[i], [a,b,s]=path[i-1]
      assert.ok(d>s && Math.abs(d-s-Math.hypot(x-a,z-b))<.03)
      assert.ok(Math.hypot(...locate(path,d).map((v,j)=>v-[x,z][j]))<.01)
    }
  }
  assert.deepEqual(trips.east.restrictions,[8620113])
  assert.deepEqual(trips.west.restrictions,[14496291])
  assert.ok(length(byId.get(1262628878))>1294)
  assert.equal(byId.get(1262628878).nodes[0],1608169406)
})

test('full graded pavement clears cut terrain and the four deck ties match',()=>{
  assert.equal(byId.size,ways.length)
  assert.equal(ways.filter(w=>w.name==='Vía Centenario').length,85)
  assert.ok(!byId.has(147612784) && !byId.has(147612785))
  for(const id of [147612760,385011842]) assert.ok(byId.get(id).median)
  const nodes=new Map()
  for(const w of ways) {
    for(const i of [0,-1]) {
      const n=w.nodes.at(i),p=w.points.at(i)
      if(nodes.has(n)) assert.deepEqual(nodes.get(n),p)
      nodes.set(n,p)
    }
    for(let i=1;i<w.points.length;i++) {
      const [x,y,z]=w.points[i-1],[a,b,c]=w.points[i]
      const dx=a-x,dz=c-z,len=Math.hypot(dx,dz)
      assert.ok(len<=9.002 && Math.abs(b-y)<len*.095+.002)
      for(let k=0;k<=6;k++) for(const side of [-.5,-.25,0,.25,.5]) {
        const t=k/6,f=side*w.width/len
        const gap=y+t*(b-y)-ground(x+t*dx-f*dz,z+t*dz+f*dx)
        assert.ok(gap>0,'buried road '+w.id+' at '+i+' gap '+gap)
      }
    }
  }
  for(const id of [147612784,147612785]) {
    for(const n of read('routes.json').bridgeNodes[id]) assert.equal(nodes.get(n)[1],104)
  }
})

test('tunnel floors, side walls, collars and overlapping lids leave 5.5 m above each axis',()=>{
  const bores=ways.filter(w=>w.tunnel)
  assert.equal(bores.length,2)
  const group=new T.Group()
  group.add(buildRoad(T,bores),tunnelRoofs(T,bores))
  group.updateMatrixWorld()
  for(const w of bores) {
    const [x,y,z]=w.points[0],[u,,v]=w.points.at(-1)
    for(let s=.1;s<length(w);s+=.45) for(const offset of [-.48,0,.48]) {
      const t=s/length(w),f=w.width*offset/length(w)
      const eye=new T.Vector3(x+t*(u-x)-f*(v-z),y+1,z+t*(v-z)+f*(u-x))
      const hit=dy=>new T.Raycaster(eye,new T.Vector3(0,dy,0)).intersectObject(group)[0]?.distance
      assert.ok(Math.abs(hit(-1)-1)<.05)
      const top=hit(1)
      assert.ok(top>=4.499 && top<5.01)
    }
  }
})

test('refined terrain vertices agree at shared tile edges',()=>{
  const borders=new Map()
  let count=0
  for(const key of Object.keys(forest.tiles)) {
    const [x,z]=key.split('_').map(v=>2000*Number(v))
    const g=groundGeometry(x,z,2000,ground)
    const xyz=g.attributes.position
    for(let i=0;i<xyz.count;i++) {
      const u=xyz.getX(i),v=xyz.getZ(i)
      assert.ok(Math.abs(ground(u,v)-xyz.getY(i))<.001,'ground mismatch at '+u+','+v)
      if(u%2000 && v%2000) continue
      const k=u+','+v
      if(borders.has(k)) {
        assert.equal(borders.get(k),xyz.getY(i))
        count++
      }
      borders.set(k,xyz.getY(i))
    }
    g.dispose()
  }
  assert.ok(count>1000)
})

test('camera follows the directed carriageway through every crossing, sampled every metre',()=>{
  const height=driveHeight(data)
  for(const [key,path] of Object.entries(paths)) {
    assert.equal(data.wayIds[key].length,path.length-1)
    assert.deepEqual(data.wayIds[key].filter((id,i,a)=>id!==a[i-1]),trips[key].ways)
    let prev
    for(let d=0;d<=path.at(-1)[2];d++) {
      const y=height(key,d,...locate(path,d))
      assert.ok(Number.isFinite(y))
      if(d) assert.ok(Math.abs(y-prev)<.101,key+' '+d+' m')
      prev=y
    }
  }
})

test('all three surface roads over the lids stay at or above the finished terrain',()=>{
  const ids=new Set([1329174230,1329246665,1195949725])
  for(const t of ['-7_0','-8_0']) for(const [id,width,,points] of read('public/city/'+t+'.json').roads) {
    if(!ids.delete(id)) continue
    const top=localRoad(id,ground)
    for(let i=1;i<points.length;i++) {
      const [x,z]=points[i-1],[a,b]=points[i]
      const dx=a-x,dz=b-z,n=Math.hypot(dx,dz)
      for(let j=0;j<n;j++) for(const side of [-.5,-.25,0,.25,.5]) {
        const u=x+(dx*j-dz*side*width)/n,v=z+(dz*j+dx*side*width)/n
        const d=Math.hypot(u+14672,v-895)
        assert.ok(top(u,v)>=ground(u,v))
        if(d<83) assert.ok(top(u,v)>=116.65)
        if(d>=110) assert.equal(top(u,v),ground(u,v))
      }
    }
  }
  assert.equal(ids.size,0)
})

test('ramp merges and town forks have no higher strip or parapet across the lane',()=>{
  const height=driveHeight(data)
  for(const [key,start,end,ids] of [
    ['fromAlfaro',65,83,[1379424163,1528018131,1336586039]],
    ['fromAlfaro',262,300,[1264540514,620977821,147613382]],
    ['toAlfaro',24570,24598,[42936329,620964492,621247512]],
    ['west',26041,26050,[160389941,623840496]],
    ['west',26295,26304,[623840496,280325207,623840533]],
    ['east',24666,24695,[147613383,147613388]],
    ['east',91,102,[193107181,623840531]]
  ]) {
    const group=buildRoad(T,ids.map(id=>byId.get(id)))
    group.updateMatrixWorld()
    for(let d=start;d<=end;d+=.5) {
      const [x,z]=locate(paths[key],d)
      const y=height(key,d,x,z)
      const [u,v]=locate(paths[key],d+1)
      for(const side of (ids.includes(147613383)?[-1.45,0,1.45]:[0])) {
        const eye=new T.Vector3(x-side*(v-z),y+3,z+side*(u-x))
        const hit=new T.Raycaster(eye,new T.Vector3(0,-1,0)).intersectObject(group)[0]
        assert.ok(hit && Math.abs(hit.point.y-y)<.12,key+' at '+d+' m, delta '+(hit?.point.y-y))
      }
    }
  }
})

test('La Paz feeder forks and both Alfaro side-road joins have unobstructed centre lines',()=>{
  for(const ids of [[147613381,147613393,147613383],[88392907,147613379,1294848082],
                    [621247286,677122678,620964324]]) {
    const group=buildRoad(T,ids.map(id=>byId.get(id)))
    group.updateMatrixWorld()
    for(const id of ids) {
      const w=byId.get(id), pts=w.points
      const node=w.nodes.find(n=>ids.every(i=>byId.get(i).nodes.includes(n)))
      assert.ok(node)
      const [a,,b]=pts[w.nodes[0]===node?0:pts.length-1]
      for(let i=1;i<pts.length;i++) {
        const [x,y,z]=pts[i-1],[u,h,v]=pts[i]
        if(Math.hypot(x-a,z-b)>50) continue
        for(let j=1;j<20;j++) {
          const t=j/20
          const eye=new T.Vector3(x+(u-x)*t,y+(h-y)*t+3,z+(v-z)*t)
          const hit=new T.Raycaster(eye,new T.Vector3(0,-1,0)).intersectObject(group)[0]
          assert.ok(hit && Math.abs(3-hit.distance)<.12,'feeder '+id+' at '+i)
        }
      }
    }
  }
})
