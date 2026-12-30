// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {tileMeshes} from '../src/geometry.js'
import {surfaces} from './cinta_probes.mjs'
import {signedClearance} from './block_checks.mjs'

const read=file=>JSON.parse(readFileSync(file))
const blocks=read('models/street_blocks.json')
const {sites}=read('models/streets.json')
const tiles=read('src/street-tiles.json')
const models=Object.assign({},...tiles.map(k=>read('public/streets/'+k+'.json')))
const buildings=tiles.flatMap(k=>read('public/city/'+k+'.json').buildings)
const polygon=new Map(buildings.map(([id,,,rings])=>[id,rings.map(r=>r.concat([r[0]]))]))
const src=readFileSync('src/main.js','utf8')
function highest(id){
  const [,batch]=tileMeshes({buildings:buildings.filter(b=>b[0]===id),roads:[],centro:models},new Set())
  const probe=surfaces([batch])
  return (x,z)=>Math.max(...probe(x,z))-models[id].ground
}
const names=["esquinacentral","centralgaleria","vendela","balboacinco","textura","pantera","kodak","centralapart","chichi","plazacentral","plazalulu"]
const rows=blocks.santaanacentral
const rad=a=>a*Math.PI/180

function checkRow(block,ids,levels,area='H4'){
  assert.equal(block.sites.length,ids.length)
  const log=read(block.evidence)
  assert.ok(log.context.includes('illustrative'))
  for(const [index,id]of block.sites.entries()){
    assert.equal(sites[id].levels,levels[index],id)
    const model=models[id]
    const [outer,...holes]=polygon.get(id)
    assert.ok(log.photos.filter(p=>p.appliesTo.includes(id)).length>=2)
    assert.ok(model.faces.some(f=>f[0]===5||f[0]===6),id+' inset glass')
    for(const [u,w]of model.vertices){
      const x=model.center[0]+u/100,z=model.center[1]+w/100
      assert.ok(signedClearance(x,z,outer)>=-.025,id+' boundary')
      for(const ring of holes)assert.ok(signedClearance(x,z,ring)<=.025,id+' court')
    }
    const key=ids[index]
    assert.ok(src.includes("['"+area+"-"+key+"',"))
    for(const suffix of ['','-detail']){
      const camera='street-centro-'+key+suffix
      const row=src.split('\n').find(line=>line.includes("['"+camera+"',"))
      assert.ok(row,camera)
      const [x,z,d,b,p]=row.trim().slice(1,-2).split(',').slice(2).map(Number)
      const r=d*Math.cos(rad(p)),dx=r*Math.sin(rad(b)),dz=r*Math.cos(rad(b))
      assert.ok(d>5&&Number.isFinite(dx+dz),camera)
      if(d<12){
        // Sub-12 m poses must use the viewer's close-focus branch.
        assert.ok(src.includes("if(closeFront) controls.minDistance=5"))
        assert.ok(Math.abs(p)<25.2)
      }
      // Follow the ray from the eye back to the façade. Allow the target
      // to be slightly recessed, but never put the eye in a building.
      for(const [ref,[outline,...inner]]of polygon){
        if(Math.hypot(outline[0][0]-x,outline[0][1]-z)>300)continue
        for(let f=1;f>.025;f-=.025){
          if(id===ref&&f<1)break
          const u=x+f*dx,w=z+f*dz
          if(signedClearance(u,w,outline)>.02)
            assert.ok(inner.some(h=>signedClearance(u,w,h)>=0),camera+' enters '+ref)
        }
      }
    }
  }
}
test('the 11 Santa Ana shop models respect their boundaries and street views',()=>{
  checkRow(rows,names,[3,3,8,5,3,3,3,6,6,6,3])
})

test('Vendela retains an open court, seven-level main roof and upper volume',()=>{
  const y=highest('r18298959')
  assert.equal(y(-2240,1308),-Infinity)
  assert.ok(Math.abs(y(-2269,1317)-25.6)<.02)
  assert.ok(Math.abs(y(-2260,1314)-22.4)<.02)
})

test('Kodak has a sloping roof, an open light well and the lower insert',()=>{
  const y=highest('r18226470')
  assert.equal(y(-2247,1384),-Infinity)
  assert.ok(Math.abs(y(-2225,1373)-6.4)<.02)
  assert.ok(y(-2235,1381)>y(-2235,1375)+1)
  assert.ok(y(-2235,1375)>8)
  const glazing=models.r18226470.faces.filter(f=>f[0]===6)
  assert.equal(glazing.length,4,'rear, left, right and two-level centre storefront')
  const low=glazing.map(([, ...indices])=>Math.max(...indices.map(i=>models.r18226470.vertices[i][2])))
  assert.deepEqual(low.sort((a,b)=>a-b),[640,816,816,816])
})

test('the 5-storey neighbor of Textura has no glass behind the adjoining wall',()=>{
  const m=models.w1049492516
  const glass=m.faces.filter(f=>f[0]===6)
  assert.equal(glass.length,2)
  const low=glass.map(([, ...v])=>Math.min(...v.map(i=>m.vertices[i][2])))
  assert.equal(Math.max(...low),960)
})

test('Las Gemelas 1 and Costa Sur respect their lots and the public cameras',()=>{
  checkRow(blocks.santaanaeste,['gemelas','costasur'],[13,5])
})
test('the thirteen-storey wing steps back onto the two-storey Gemelas podium',()=>{
  const id='w1050667713',y=highest(id)
  assert.deepEqual(models[id].groups.map(a=>a[4]),[13,2])
  assert.ok(Math.abs(y(-2085,1271)-41.6)<.02)
  assert.ok(Math.abs(y(-2090,1262)-41.6)<.02,'rear core')
  assert.ok(Math.abs(y(-2085,1276)-6.4)<.02,'front terrace')
  assert.ok(Math.abs(y(-2057,1261)-6.4)<.02,'east end')
  const rails=models[id].faces.filter(f=>f[0]===7&&f.slice(1).every(i=>models[id].vertices[i][2]>640))
  assert.ok(rails.length>=11*6*4,'balcony rail and recessed door frames')
})

test('Costa Sur drops one level across the full depth of the shorter wing',()=>{
  const y=highest('w385158350')
  for(const [x,z,top]of [[-2013,1148,16],[-1984,1162,12.8],[-1973,1160,12.8]])
    assert.ok(Math.abs(y(x,z)-top)<.02,[x,z,y(x,z)])
})

test('entrance paving follows the street grade at both ends of each frontage',()=>{
  // Samples from centro_grade.mjs --streets at the exposed curb. A small
  // offset keeps the in-lot pavement above the cut terrain throughout.
  for(const [id,anchors] of [
    ['w1050667713',[[-2113,1291.19,8.23],[-2083.35,1277.23,7.58],[-2063.59,1267.93,7.07]]],
    ['w385158350',[[-2020.04,1151.93,5.69],[-2003.45,1158.73,5.49],[-1978.57,1168.94,5.26]]]
  ]){
    const m=models[id]
    const paving=m.faces.filter(f=>f[0]===10).flatMap(([, ...indices])=>
      indices.map(i=>m.vertices[i])).map(([u,v,w])=>[m.center[0]+u/100,m.center[1]+v/100,m.ground+w/100])
    for(const [x,z,grade]of anchors){
      const d=([a,b])=>Math.hypot(a-x,b-z)
      const pt=paving.reduce((a,b)=>d(a)<d(b)?a:b)
      assert.ok(d(pt)<.94&&pt[2]-grade>=.09&&pt[2]-grade<.20,id+' curb at '+x)
    }
  }
})

test('the western Calle 50 group has eight independent owners and clear street views',()=>{
  checkRow(blocks.callecincuentaoeste,["artimuebles","justocalle","cincuentapatio","koroni","cincuentaalas","galindo","pedrechi","pacificocalle"],[3,4,4,3,3,4,3,4],'C2')
})

test('the mapped hip roofs keep their original colors and sloping surfaces',()=>{
  for(const [ref,color,peak] of [['w383638704',0xbd4835,1280],['w383639826',0x683017,960],['w383639824',0x853724,960]]){
    const m=models[ref]
    assert.equal(m.palette[1],color)
    const facets=m.faces.filter(f=>f[0]===1).map(([, ...v])=>v.map(i=>m.vertices[i][2]))
    assert.ok(facets.filter(t=>new Set(t).size>1).length>10)
    const ys=facets.flat()
    assert.equal(Math.max(...ys),peak)
    assert.ok(Math.min(...ys)<peak-100)
  }
})
test('the foundation at Federico Boyd preserves the four adjoining elevations',()=>{
  const model=models.w383809412
  assert.deepEqual(model.groups.map(q=>q[4]).sort(),[1,2,3,4])
  const y=highest('w383809412')
  for(const [x,z,h]of [[-865,-986,3.2],[-860,-1011,6.4],[-843,-990,9.6],[-846,-1003,12.8]])
    assert.ok(Math.abs(y(x,z)-h)<.03,[x,z,y(x,z)])
})

test('the seven shops from Galería 50 to Banco Pichincha have separate street and roof views',()=>{
  checkRow(blocks.callecincuentacentro,["galeriacincuenta","grupotova","cincuentaesquina","cincuentainterior","cincuentaanexo","madison","pichincha"],[3,3,3,3,3,5,3],'C2')
})

test('the Justo Arosemena street camera faces openings despite a small corner return',()=>{
  const m=models.w383638704
  const pane=m.faces.filter(([mat])=>mat===5||mat===6)
    .flatMap(([, ...ids])=>ids.map(i=>m.vertices[i]))
    .map(([u,v])=>[m.center[0]+u/100,m.center[1]+v/100])
  // The short end wall is at x > -1170. Look along the long street elevation.
  assert.ok(pane.some(([x,z])=>x < -1180 && z > -914))
})

test('Madison keeps both low wings and its five-storey core',()=>{
  const model=models.w383679710
  assert.deepEqual(model.groups.map(v=>v[4]).sort(),[1,1,5])
  const y=highest('w383679710')
  for(const [x,z,h]of [[-342,-1109,3.2],[-327,-1119,3.2],[-344,-1123,16]])
    assert.ok(Math.abs(y(x,z)-h)<.035,[x,z,y(x,z)])
})
test('the gallery roof and commercial annex step down on the correct side',()=>{
  const g=highest('w383673793'),a=highest('w383673792')
  for(const [fn,x,z,h] of [[g,-382,-1089,6.4],[g,-374,-1104,9.6],[a,-362,-1177,3.2],[a,-376,-1174,9.6]])
    assert.ok(Math.abs(fn(x,z)-h)<.035,[x,z,fn(x,z)])
})

test('no full-height sliver wraps around the outer end of a low annex',()=>{
  for(const [key,x,z,max]of [['w383679710',-342.79,-1104.22,320],
    ['w383679710',-322.45,-1116.79,320],['w383673792',-359.43,-1183.26,320],
    ['w383673793',-389.06,-1078.93,640]]){
    const m=models[key]
    const end=m.vertices.filter(([u,v])=>Math.hypot(m.center[0]+u/100-x,m.center[1]+v/100-z)<.06)
    assert.ok(end.length>0,key)
    assert.equal(Math.max(...end.map(p=>p[2])),max,key)
  }
})

test('the office, warehouse and church are separate models on both sides of a tile boundary',()=>{
  checkRow(blocks.callecincuentafrontenac,["frontenac","materiales","cincuentatemplo"],[5,4,3],'C2')
})

test('only the Calle 50 side of the church carries a recessed door',()=>{
  const c=models.w1286594653
  // Only the door uses metal uprights. The eastern side abuts
  // a lower building and must not contain a second entrance.
  const points=c.faces.filter(([mat])=>mat===7).flatMap(([, ...v])=>v.map(i=>c.vertices[i]))
  assert.ok(points.length)
  assert.ok(points.every(([,z])=>c.center[1]+z/100 < -2405))
})

test('the six eastern Calle 50 sites have separate camera views and no overlapping plots',()=>{
  checkRow(blocks.callecincuentaeste,["multibank","leda","ledanorte","ledasur","oldy","monitat"],[4,3,5,5,4,4],'C2')
})

test('shared side elevations start above the adjoining two-level roofs',()=>{
  for(const id of ['w1319998977','w1328660445']){
    const m=models[id]
    const panes=m.faces.filter(f=>f[0]===5||f[0]===6)
    const low=panes.map(([, ...v])=>Math.min(...v.map(i=>m.vertices[i][2])))
    assert.ok(low.filter(y=>y===640).length>=2,id+' windows above the neighbor')
    assert.ok(low.some(y=>y<50),id+' street windows')
    assert.ok(low.every(y=>y<50||y===640),id+' opening base')
  }
})

test('balcony access starts at the deck and clears the window-height wall',()=>{
  for(const id of ['w1328660444','w1328660445','w1328660456','w1317288363',
                   'w342631432','w342631460','w1470028832']){
    const m=models[id]
    // The door tracks have a low, 5 cm metal return at each occupied floor.
    const tracks=m.faces.filter(([mat,...v])=>mat===7 && v.some(i=>m.vertices[i][2]===339)
      && v.some(i=>m.vertices[i][2]===344))
    assert.ok(tracks.length>=2,id+' sliding tracks above first balcony')
  }
})

test('the passage in front of the south apartment is clear to both jambs',()=>{
  for(const suffix of ['','-detail']){
    const row=src.split('\n').find(line=>line.includes("['street-centro-ledasur"+suffix+"',"))
    const [x,z,d,b,p]=row.trim().slice(1,-2).split(',').slice(2).map(Number)
    const r=d*Math.cos(rad(p)),eye=[x+r*Math.sin(rad(b)),z+r*Math.cos(rad(b))]
    assert.ok(d<6)
    for(const a of [[2238.6,-2599.2],[2257.2,-2602.7]]){
      for(const ref of ['w1328660449','w1328660452','w1328660447']){
        const wall=polygon.get(ref)[0]
        for(let i=0;i<=20;i++){
          const f=i/20
          assert.ok(signedClearance(eye[0]*(1-f)+f*a[0],eye[1]*(1-f)+f*a[1],wall)<0,ref)
        }
      }
    }
  }
})

test('Paitilla low-rise sites keep their mapped volumes and unobstructed cameras',()=>{
  checkRow(blocks.paitillapunta,["terraras","paitillaesquina","paitillaorilla"],[3,3,4],'C2')
})

test('the irregular waterfront and narrow end of Terraras have recessed returns on every bend',()=>{
  for(const [ref,n] of [['w1470028832',14],['w342631432',11]]){
    const model=models[ref]
    const panes=model.faces.filter(([mat])=>mat===5)
    assert.equal(panes.length,n,ref+' one recessed face on every edge')
    assert.equal(polygon.get(ref)[0].length-1,n)
  }
})

test('Ocean 27 has five levels within its mapped island site',()=>{
  checkRow(blocks.oceanveintisiete,["oceanveintisiete"],[5],'C2')
})

test('Ocean 27 crosses the 2 km tile seam without splitting or duplicating its roof',()=>{
  const ref='w1488880363'
  const m=models[ref]
  assert.equal(sites[ref].tile,'0_0')
  assert.equal(tiles.filter(key=>Object.hasOwn(read('public/streets/'+key+'.json'),ref)).length,1)
  const x=m.vertices.map(([u])=>m.center[0]+u/100)
  assert.ok(Math.min(...x)<1976&&Math.max(...x)>2008)
  const top=highest(ref)
  for(const [x,z] of [[1980,400],[2004,397]])assert.ok(Math.abs(top(x,z)-15.76)<.02)
  const cap=m.faces.filter(([slot,...v])=>slot===3 && v.every(i=>m.vertices[i][2]===1600))
  assert.ok(cap.length>=18,'coping follows both ends of all nine edges')
  assert.equal(Math.max(...m.vertices.map(p=>p[2])),1600)
})

test('Ocean 27 continues the recesses around the short northern and eastern returns',()=>{
  const model=models.w1488880363
  const bays=model.faces.filter(([material])=>material===5)
  assert.equal(bays.length,polygon.get('w1488880363')[0].length-1)
})
