// A current Commons template can list versions added long after the upload.
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import assert from 'node:assert/strict'

const json = path => JSON.parse(readFileSync(path,'utf8'))
const register = stem => json('models/'+stem+'.sources.json')
const credits = readFileSync('SOURCES.md','utf8')

test('the historical Commons declarations and licence versions stay paired', () => {
  const cases = [
    ['skyline/globalbank',16916665,16311278],
    ['skyline/miramar',16953030,16311278],
    ['casco/roca',18008263,17142282],
    ['skyline/ocean',33190568,19551160],
    ['skyline/vitri',44004636,41506110],
    ['skyline/skyres',33914708,19551160],
    ['skyline/balboapoint',33914708,19551160],
    ['skyline/acera',33914708,19551160],
  ]
  for (const [file,revision,template] of cases) {
    const photo = register(file).filter(x => x.creator==='123Hollic' && x.date<'2011-01-01')
    assert.equal(photo.length,1,file)
    const [entry] = photo
    assert.equal(entry.license,'CC-BY-SA-3.0',file)
    assert.equal(entry.licenseUrl,'https://creativecommons.org/licenses/by-sa/3.0/')
    assert.match(entry.attribution,/CC[ -]BY-SA[ -]3\.0/)
    for (const id of [revision,12667874,template]) {
      assert.ok(entry.authority.includes(String(id)),file+' missing revision '+id)
      assert.ok(credits.includes('oldid='+id))
    }
  }
  for (const site of ['skyres','balboapoint']) {
    const generator = readFileSync('models/skyline/'+site+'.py','utf8')
    assert.match(generator,/123Hollic, Sky Residence\.JPG[^)]*CC BY-SA 3\.0/)
  }
  const article = register('casco/roca').find(x => x.url.startsWith('https://es.wikipedia.org/'))
  assert.equal(article.license,'CC-BY-SA-4.0')
  const later = register('skyline/vitri').find(x => x.creator==='123Hollic' && x.date==='2017-07-25')
  assert.equal(later.license,'CC-BY-SA-4.0')
})

test('Miramar Plaza export and Blender generator retain the same photo credit', () => {
  const stem = 'models/skyline/miramar'
  const raw = readFileSync(stem+'.glb')
  assert.equal(raw.toString('ascii',16,20),'JSON')
  const {asset} = JSON.parse(raw.toString('utf8',20,20+raw.readUInt32LE(12)))
  const note = 'Torres Miramar.jpg by 123Hollic, CC BY-SA 3.0.'
  assert.ok(asset.copyright.includes(note))
  assert.ok(readFileSync(stem+'.py','utf8').includes(note))
})
