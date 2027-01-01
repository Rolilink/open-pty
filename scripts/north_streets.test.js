// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {streetTile,mergeStreets,northRoad} from '../src/north_streets.js'
import {westernBanks,roadSurface,westernDetails} from '../src/west_approaches.js'
import {interchange} from '../src/miguelito.js'
import {read} from './credit_inventory.mjs'
import {checkCapture} from './mapillary_capture.mjs'

const groups=read('src/curb-tiles.json')
const codes=new Set(Object.values(groups).flat())
const viewSource=readFileSync('src/main.js','utf8')
const fetchLocal=k=>Promise.resolve(read('public/'+k))

test('street data is lazy and a base row cannot have two authors',async()=>{
  assert.equal(streetTile('99_99',()=>assert.fail('unrelated tile')),null)
  const key=Object.keys(groups).find(k=>groups[k].includes('miguelito')),first='miguelito'
  const layer=read('public/curbs/'+first+'/'+key+'.json')
  assert.throws(()=>mergeStreets([layer,layer]),/Multiple curbs/)
  const calls=[]
  await streetTile(key,path=>{calls.push(path);return fetchLocal(path)})
  assert.deepEqual(calls,groups[key].map(k=>'curbs/'+k+'/'+key+'.json'))
  assert.equal(northRoad(null,null,0),false)
})

test('one register per road, evidence and separate sources for real and procedural placements',()=>{
  const assigned=new Map(),nodes=new Set()
  for(const code of codes){
    const meta=read('models/curbs/'+code+'.json')
    const reg=read('evidence/curbs/'+code+'.json')
    assert(reg.photos.length>=3)
    for(const p of reg.photos){
      checkCapture(p)
      assert(p.appliesTo.includes(meta.ref)&&p.observations.length>20)
    }
    assert.equal(meta.roadViews.length,3)
    assert.equal(meta.roadViews[1]+'-detail',meta.roadViews[2])
    for(const v of meta.roadViews)assert.equal(viewSource.split("['"+v+"',").length,2)
    const ways=new Set(),types={}
    const extensions=new Set()
    let continuations=0
    let rows=0,marked=0,bridges=0,seams=0,crossings=0,supports=0
    for(const key of meta.tiles){
      const tile=read('public/city/'+key+'.json')
      const layer=read('public/curbs/'+code+'/'+key+'.json')
      const widths=new Map()
      for(const [index,[version,kind,,w,raised,inside,outside,id]] of Object.entries(layer.ways)){
        const [original,width,bridge,path]=tile.roads[index]
        assert.equal(original,id)
        assert.equal(width,w)
        assert.equal(+bridge,raised)
        assert(Number.isSafeInteger(version)&&version>0&&path.length>=2&&kind)
        if(assigned.has(id))assert.equal(assigned.get(id),code)
        assigned.set(id,code)
        if(!ways.has(id))bridges+=raised
        ways.add(id)
        widths.set(id,w)
        assert.equal(!!outside.length,!!inside.length)
        if(outside.length){
          const length=path=>path.slice(1).reduce((d,[x,z],i)=>d+Math.hypot(x-path[i][0],z-path[i][1]),0)
          const total=[...inside,...outside].reduce((r,v)=>r+length(v),0)
          assert(Math.abs(total-length(path))<.25,'check clipped road '+id)
          seams++
        }
        rows++
      }
      for(const [i,[overlap,[version,kind,,w,raised,inside,outside,id]]] of Object.entries(layer.extensions??{})){
        const [original,width,bridge,path]=tile.roads[i]
        assert.equal(id,original)
        assert.equal(w,width)
        assert(version&&kind&&!raised&&!bridge)
        const length=ls=>ls.reduce((a,p)=>a+p.slice(1).reduce((d,[x,z],j)=>d+Math.hypot(x-p[j][0],z-p[j][1]),0),0)
        const old=groups[key].map(name=>read('public/curbs/'+name+'/'+key+'.json').ways[i]).filter(Boolean)
        assert.equal(old.length,overlap?1:0)
        if(overlap){
          assert.equal(old[0][7],id)
          assert(length(old[0][6])>length(outside))
        }
        if(outside.length)assert(Math.abs(length([...inside,...outside])-length([path]))<.25,'extension '+id)
        extensions.add(id)
        widths.set(id,w)
        continuations++
      }
      for(const [id,,paths,piers,index] of layer.decks){
        assert.equal(layer.ways[index][7],id)
        assert.equal(layer.ways[index][4],1)
        assert(paths.length&&paths.every(v=>v.length>=2&&v.every(p=>p[2]>0&&p[2]<7)))
        assert(piers.every(p=>p[3]>=1.8))
        supports+=piers.length
      }
      for(const [id,,,path] of [...layer.paint,...layer.walk])
        assert(widths.has(id)&&path.length>=2)
      function claim(id,version){
        assert(Number.isSafeInteger(id)&&id>0&&version>0&&!nodes.has(id),String(id))
        nodes.add(id)
      }
      for(const [id,version,parent,,,,stripe] of layer.junctions){
        claim(id,version)
        assert(widths.has(parent))
        crossings++
        marked+=stripe
      }
      for(const [kind,x,z,angle,parent,node,version] of layer.items){
        assert([x,z,angle].every(Number.isFinite))
        if(parent)assert(widths.has(parent))
        if(node)claim(node,version)
        else assert(version===0&&parent&&['grass','verge','palm','shade','shrub','lamp'].includes(kind))
        types[kind]=(types[kind]||0)+1
      }
    }
    const totals=meta.stats
    assert.equal(ways.size,totals.ways)
    assert.equal(rows,totals.segments)
    assert.equal(bridges,totals.elevated)
    assert.equal(marked,totals.marked||0)
    assert.equal(crossings,totals.crossing)
    assert.equal(supports,totals.supports||0)
    if(!meta.districtPass)assert(seams>0)
    else {
      assert.equal(seams,totals.splitSegments)
      assert.equal(extensions.size,totals.extensions)
      assert.equal(continuations,totals.extensionSegments||0)
    }
    for(const [id,k] of Object.entries(types))assert.equal(k,totals[id])
  }
})

// Draw every item against uneven ground to catch stale references,
// undefined colors and nonfinite vertex coordinates before WebGL upload.
test('each road, overpass and street object can be drawn in its own streamed tile',async()=>{
  const elevation=(x,z)=>28+.034*x+.046*z+.03*Math.sin(z)
  let triangles=0
  const check=p=>{
    if(!p.every(Number.isFinite))assert.fail('bad point '+p)
  }
  const batch={
    tint(c){if(!Number.isInteger(c))assert.fail('invalid color')},
    triangle(a,b,c){check(a);check(b);check(c);triangles++},
    quad(a,b,c,d){this.triangle(a,b,c);this.triangle(a,c,d)},
    polygon(rings,h,base){check([h,base]);rings.flat().forEach(check)},
    street(path,w,h,e){for(const [x,z] of path)check([w,h+e(x,z)])}
  }
  for(const key of Object.keys(groups)){
    const scene=await streetTile(key,fetchLocal)
    const tile=read('public/city/'+key+'.json')
    interchange(scene,tile.roads)
    const profiles=westernBanks(scene,tile.roads)
    const start=triangles
    for(const [index] of scene.ways){
      const [id,w,,line]=tile.roads[index]
      assert(northRoad(batch,scene,index,id,line,w,.32+w*.015,roadSurface(profiles,id,elevation)))
    }
    westernDetails(batch,scene,elevation,profiles)
    if(scene.layers.every(row=>!Object.keys(row.ways).length&&!row.extensions&&!row.items.length&&!row.stairs?.length&&!row.courts?.length)){
      assert(scene.layers.some(row=>row.cover?.length),'empty cover '+key)
      assert.equal(triangles,start)
    }else assert(triangles>start&&triangles-start<390000,'check street cost '+key)
  }
  assert.throws(()=>northRoad(batch,mergeStreets([{ways:{0:[1,'primary','',10,0,[],[],42]},decks:[]}]),0,41,[],10,0,elevation),/Stale/)
})

test('Multi-18 follows both approach roads and meets the tagged span at grade',async()=>{
  const key='1_-4',tile=read('public/city/'+key+'.json')
  const scene=interchange(await streetTile(key,fetchLocal),tile.roads)
  const paths=[559472279,82225434,44883649].map(id=>scene.spans.get(tile.roads.findIndex(row=>row[0]===id))[2][0])
  assert.equal(paths[0][0][2],.47)
  assert.equal(paths.at(-1).at(-1)[2],.47)
  for(let k=0;k<paths.length;k++){
    const path=paths[k]
    if(k)assert(Math.abs(paths[k-1].at(-1)[2]-path[0][2])<.001)
    for(let i=1;i<path.length;i++){
      const [x,z,h]=path[i-1],[X,Z,H]=path[i]
      assert(Math.abs(H-h)<=.181*Math.hypot(X-x,Z-z))
    }
  }
  assert(Math.abs(Math.max(...paths[1].map(p=>p[2]))-5.93)<.001)
})

test('the blue pedestrian canopy folds back on sloping approaches at both ends',async()=>{
  const scene=await streetTile('1_-3',fetchLocal)
  const parts=new Map([...scene.spans.values()].map(p=>[p[0],p]))
  const [a,b,c]=[1229484536,1229484534,1229484533].map(i=>parts.get(i)[2][0])
  assert.deepEqual(a.at(-1).map(x=>x.toFixed(2)),b[0].map(x=>x.toFixed(2)))
  assert.deepEqual(b.at(-1).map(x=>x.toFixed(2)),c[0].map(x=>x.toFixed(2)))
  assert(b.every(p=>Math.abs(p[2]-5.93)<.01))
  for(const [id,p] of [[1229484536,a],[1229484533,c]]){
    assert.equal(parts.get(id)[3].length,1)
    const h=p[Math.floor(p.length/2)][2]
    assert(h>2.5&&h<3.9)
    for(let i=1;i<p.length;i++){
      const [x,z,u]=p[i-1],[X,Z,v]=p[i]
      assert(Math.abs(u-v)<.15*Math.hypot(X-x,Z-z))
    }
  }
})

test('western approaches meet adjoining spans even when they load from different tiles',async()=>{
  const joints=new Map(),ends=[]
  const idKey=p=>p[0].toFixed(2)+','+p[1].toFixed(2)
  let spans=0
  for(const key of Object.keys(groups)){
    const scene=await streetTile(key,fetchLocal)
    const {roads}=read('public/city/'+key+'.json')
    const profiles=westernBanks(scene,roads)
    for(const [id,p]of profiles){
      const line=roads.find(r=>r[0]===id)[3]
      const hi=p.forward?line[0]:line.at(-1),lo=p.forward?line.at(-1):line[0]
      assert(p.lift(...lo)<.01,'toe '+id)
      assert(p.lift(...hi)>1,'bank '+id)
      joints.set(idKey(hi),p.base+p.lift(...hi))
      for(const s of p.steps)assert(Math.abs(p.rise(s.s+s.d)-p.rise(s.s))<=.14*s.d)
    }
    for(const [id,,paths]of scene.spans.values()){
      if(![385918343,385918360,385885874,385885876,29426469,29426474,179141265,179183869,865813099].includes(id))continue
      spans++
      for(const path of paths){
        for(const p of [path[0],path.at(-1)])if(Math.abs(p[2]-4)>.001)ends.push(p)
        for(let j=1;j<path.length;j++){
          const [x,z,h]=path[j],[u,v,g]=path[j-1]
          assert(Math.abs(h-g)<=.14*Math.hypot(x-u,z-v)+.0001,id)
        }
      }
    }
  }
  assert.equal(spans,9)
  assert.equal(joints.size,16)
  assert.equal(ends.length,16)
  for(const p of ends)assert(Math.abs(joints.get(idKey(p))-p[2])<.001,'height seam '+p)
})
