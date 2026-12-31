// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {read} from './credit_inventory.mjs'
import {blockViews} from './street_views.mjs'
import {checkCapture} from './mapillary_capture.mjs'

const entries = blockViews()
const totals = {
  'curundu-ancon': [685, 7],
  'betania-sur': [2575, 66],
}

for (const [area,[added,prior]] of Object.entries(totals)) {
  test(area+' · northern selection, photo provenance and editable study',()=>{
    const ledger = read('models/blocks/'+area+'.json')
    const group = ledger.sites
    assert.equal(Object.keys(group).length,added)
    assert.equal(Object.values(ledger.counts).reduce((n,r)=>n+(r.priorTagged||0)+(r.priorOther||0),0),prior)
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
      if(meta.front) {
        const undersides=mesh.faces.filter(([m,...verts])=>
          m===4 && verts.every(i=>mesh.vertices[i][2]===mesh.vertices[verts[0]][2]))
        assert(undersides.length>0,ref+' relief')
      }
    }
  })
}
