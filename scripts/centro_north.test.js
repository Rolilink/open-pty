// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {read} from './credit_inventory.mjs'
import {blockViews} from './street_views.mjs'
import {checkCapture} from './mapillary_capture.mjs'

const entries = blockViews()
const totals = {
  'curundu-ancon': [685, 7],
  'betania-sur': [2575, 66],
  'el-dorado': [2099, 43],
  'betania-centro': [1851, 11],
  'betania-norte': [2191, 27],
  'condado-sur': [76, 2],
  'pueblo-nuevo': [2313, 61],
  'victoriano-lorenzo': [1691, 3],
  'rio-abajo-oeste': [1510, 18],
  'rio-abajo-este': [1841, 17],
  'parque-lefevre': [671, 193],
}

for (const [area,[added,prior]] of Object.entries(totals)) {
  test(area+' · northern selection, photo provenance and editable study',()=>{
    const ledger = read('models/blocks/'+area+'.json')
    const group = ledger.sites
    // Outlines later handed to a registered street scene count as prior.
    const moved=Object.entries(ledger.handedOver??{})
    for(const [ref,id] of moved)assert(!group[ref]&&read('models/native.json').find(m=>m.id===id)?.replaces.includes(ref),ref)
    assert.equal(Object.keys(group).length+moved.length,added)
    assert.equal(Object.values(ledger.counts).reduce((n,r)=>n+(r.priorTagged||0)+(r.priorOther||0),0)-moved.length,prior)
    assert.equal(ledger.windowRing.length,42)
    assert.deepEqual(ledger.windowRing[0],[-3104,-1366])
    assert(ledger.windowRing.every(p=>p.length===2&&p.every(Number.isSafeInteger)))
    const study = 'models/studies/'+area
    const sources = read(study+'.sources.json')
    const observations = read('evidence/blocks/'+area+'.json')
    const photos = observations.photos
    const primary = Object.keys(observations.sites).filter(k=>['mall','landmark','tower'].includes(group[k].observed.profile))
    assert(primary.length>=1)
    assert(photos.length>=4)
    assert.equal(new Set(photos.map(r=>r.sha256||r.sha1)).size,photos.length)
    for(const p of photos) {
      assert(p.verified && p.observations.length>=16)
      if(p.captureId)checkCapture(p)
    }
    const views=primary.filter(i=>entries.has(i))
    assert(views.length>=1)
    const glb=readFileSync(study+'.glb')
    assert.equal(glb.toString('utf8',0,4),'glTF')
    assert.equal(glb.readUInt32LE(8),glb.length)
    const info=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)))
    assert(!info.images && info.buffers.every(b=>!b.uri))
    assert.deepEqual(info.nodes.filter(v=>v.mesh!=null).map(v=>v.extras.osm).sort(),primary.sort())
    const tiles={}
    for(const ref of primary) {
      const r=group[ref]
      tiles[r.tile]??=read('public/blocks/'+area+'/'+r.tile+'.json')
      const mesh=tiles[r.tile][ref]
      const meta=observations.sites[ref]
      assert.equal(meta.version,r.version)
      assert.deepEqual(meta.view,r.observed.view)
      assert(sources.some(s=>s.url.endsWith('/'+ref.slice(1)+'/history/'+r.version)))
      assert(sources.some(s=>s.appliesTo?.includes(ref)&&s.verified))
      assert(photos.some(p=>p.appliesTo.includes(ref)),ref)
      // Projecting trims must include undersides. A recolored vertical
      // facade alone does not qualify as an individual frontage.
      if(meta.front || meta.stack) {
        const undersides=mesh.faces.filter(([m,...verts])=>
          m===4 && verts.every(i=>mesh.vertices[i][2]===mesh.vertices[verts[0]][2]))
        assert(undersides.length>0,ref+' relief')
      }
    }
  })
}

test('Blender fits western El Dorado to the released terrain, without a held pad',()=>{
  // --lattice is also consumed as pure JSON by the authoring tools.
  const result=execFileSync(process.execPath,['scripts/centro_grade.mjs','--lattice',
    '-1830','-4355','-1820','-4345'],{encoding:'utf8'})
  const {heights}=JSON.parse(result)
  assert(heights[1][1]>39&&heights[1][1]<40,'check the unpadded west frontage')
  for(const [area,id,datum,low] of [
    ['blocks/el-dorado','w853860001',40.435,38.6],
    ['blocks/el-dorado','w728888782',39.437,36.19],
    ['blocks/el-dorado','w1123199466',34.223,32.27],
    ['centro','w1280672108',39.494,36.99],
    ['centro','w1282243936',34.705,32.34],
  ]){
    const {tile}=read('models/'+area+'.json').sites[id]
    const m=read('public/'+area+'/'+tile+'.json')[id]
    assert.equal(m.ground,datum,id)
    const toe=m.ground+Math.min(...m.vertices.map(v=>v[2]))/100
    assert(Math.abs(toe-low)<.011,id+' foundation misses terrain')
  }
})

test('Condado keeps its paired shafts, vented deck and stacked relief',()=>{
  const area='blocks/condado-sur'
  const ledger=read('models/'+area+'.json')
  const pair='w603496753'
  const mesh=read('public/'+area+'/'+ledger.sites[pair].tile+'.json')[pair]
  for (const ref of ['w603496753','w1309925008','w1309925010','w603496757']) {
    const block=read('public/'+area+'/'+ledger.sites[ref].tile+'.json')[ref]
    assert(!block.groups.some(g=>g[0]===ref),'thin seam extruded to parent height in '+ref)
  }
  assert.deepEqual(mesh.groups.map(g=>g[4]).sort((a,b)=>a-b),[5,34,34])
  const tops=new Set()
  for(const [slot,...ids] of mesh.faces) {
    const h=mesh.vertices[ids[0]][2]
    if(slot===4 && h>1600 && ids.every(i=>mesh.vertices[i][2]===h))tops.add(h)
  }
  assert(tops.size>=29,'the shafts need real slab returns above the podium')
  assert(mesh.faces.some(([m])=>m===5),'ochre fins')
  assert(mesh.faces.some(([m])=>m===6),'parking openings')
  assert(mesh.faces.some(([m])=>m===3),'glazing')
})

test('San Antonio de Padua faces the eastern entrance in a single-sided viewer',()=>{
  const area='blocks/betania-norte',id='w386206416'
  const {tile}=read('models/'+area+'.json').sites[id]
  const {vertices,faces}=read('public/'+area+'/'+tile+'.json')[id]
  // Three.js vertex order is east, up, south. Test the upper end screen
  // without relying on double-sided materials to hide a reversed winding.
  let areaX=0
  for (const [slot,i,...others] of faces) {
    if(slot!==6 || vertices[i][2]<334)continue
    const a=vertices[i]
    for(let j=1;j<others.length;j++) {
      const b=vertices[others[j-1]],c=vertices[others[j]]
      areaX+=((b[2]-a[2])*(c[1]-a[1])-(b[1]-a[1])*(c[2]-a[2]))/20000
    }
  }
  assert(areaX>60,'vault end must be opaque from the street')
})

test('Pueblo Nuevo screens stay on their own frontage',()=>{
  const area='blocks/pueblo-nuevo',ledger=read('models/'+area+'.json')
  for(const [id,width,depth] of [['w387034247',36.42,98.25],['w72928361',116.59,218.15],['w411546809',90.72,116.77]]){
    const block=read('public/'+area+'/'+ledger.sites[id].tile+'.json')[id]
    const span=k=>{
      const q=block.vertices.map(v=>v[k])
      return (Math.max(...q)-Math.min(...q))/100
    }
    // A misplaced cap can hide the sky even when all triangles are valid.
    assert(Math.abs(span(0)-width)<.12 && Math.abs(span(1)-depth)<.12,id+' outside mapped extent')
    assert(block.faces.some(([m])=>m===4),id+' needs recessed soffits')
  }
})

test('San Miguelito has an open transfer deck and two through tracks',()=>{
  const area='blocks/victoriano-lorenzo', id='r19661996'
  const {tile}=read('models/'+area+'.json').sites[id]
  const {faces,vertices,center:[cx,cz]}=read('public/'+area+'/'+tile+'.json')[id]
  const local=vertices.map(([a,b,h])=>{
    const x=cx+a/100-1564.9, z=cz+b/100+6707.7
    return [(x+.012*z)/1.000144,(z-.012*x)/1.000144,h/100]
  })
  const tops=local.map(v=>v[2])
  assert.equal(Math.max(...tops),18.3)
  assert(local.filter(([,,h])=>h>=17.9).length>=10,'curved canopy')
  let piers=0
  for(const [, ...ids] of faces){
    const face=ids.map(i=>local[i])
    const low=Math.min(...face.map(p=>p[2])),high=Math.max(...face.map(p=>p[2]))
    const left=Math.min(...face.map(p=>p[1])),right=Math.max(...face.map(p=>p[1]))
    if(low<5.8 && high>1){
      piers++
      assert(left>5.4,'keep w1328255078 clear under the deck')
    }
    if(low>=14.85||high<=10.8)continue
    for (const axis of [5,22.6])
      assert(right<axis-1.75 || left>axis+1.75,'a wall seals a Line 2 track')
  }
  assert(piers>=48,'underside support visibility')
})

test('Plaza España keeps the tagged podium below the untagged shaft',()=>{
  const area='blocks/parque-lefevre', id='w1433928615'
  const {sites}=read('models/'+area+'.json')
  const {tile,levels,peak,basis}=sites[id]
  assert.equal(levels,null)
  assert.equal(peak,38.4)
  assert.equal(basis,'visual estimate')
  const {groups}=read('public/'+area+'/'+tile+'.json')[id]
  assert(groups.some(([ref,h,how,,n])=>ref==='w1433928616'&&h===6.4&&how==='levels'&&n===2))
  assert(groups.some(([ref,h,how,,n])=>ref==='w1433928614'&&h===38.4&&how==='visual estimate'&&n===null))
})
