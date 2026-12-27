import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {build as skyline} from '../models/skyline/index.js'
import {build as casco} from '../models/casco/index.js'
import {tileMeshes} from '../src/geometry.js'

const read = file=>JSON.parse(readFileSync('public/city/'+file))
const manifest = read('manifest.json')
const models = [...skyline(T),...casco(T)]
const replaced = new Set(models.flatMap(m=>m.replaces))

test('landmarks replace nearby map footprints and never render the same footprint twice',()=>{
  const seen = new Set()
  const names = new Set()
  for (const tile of manifest.tiles) {
    const data = read(tile.file)
    const matches = data.buildings.filter(([id])=>replaced.has(id))
    if(!matches.length) continue
    const [ground,blocks] = tileMeshes(data,replaced)
    assert.equal(blocks.userData.records.length,data.buildings.length-matches.length)
    assert.ok(blocks.userData.records.every(({ref})=>!replaced.has(ref)))
    for(const mesh of [ground,blocks]) {
      assert.ok(mesh.geometry.attributes.position.array.every(Number.isFinite))
      mesh.geometry.dispose()
    }
    for(const [ref,,,rings] of matches) {
      seen.add(ref)
      const box = new T.Box2().setFromPoints(rings[0].map(p=>new T.Vector2(...p)))
      for(const m of models.filter(m=>m.replaces.includes(ref))) {
        const x = (m.lon-manifest.origin[0])*manifest.scale[0]
        const z = (manifest.origin[1]-m.lat)*manifest.scale[1]
        const distance = box.distanceToPoint(new T.Vector2(x,z))
        assert.ok(distance < 100,m.name+' peripheral part')
        if(distance < 2) names.add(m.name)
      }
    }
  }
  assert.equal(names.size,models.length)
  assert.ok(seen.size>0)
})
