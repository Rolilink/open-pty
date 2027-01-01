// SPDX-License-Identifier: MIT
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'

const text = path => readFileSync(path, 'utf8')

test('Package metadata and local license texts agree with the reuse guide', () => {
  assert.equal(JSON.parse(text('package.json')).license, 'MIT')
  assert.equal(JSON.parse(text('package-lock.json')).packages[''].license, 'MIT')
  const mit = text('LICENSE')
  assert.match(mit, /MIT License[\s\S]+Permission is hereby granted/)
  assert.doesNotMatch(mit, /<year>|<copyright holders>/)
  const scope = text('LICENSING.md')
  for (const [name, sha] of Object.entries({
    'GPL-3.0-or-later': 'fb981668c18a279e285fc4d83fba1e836cc84dd4daa73c9697d3cfd2d8aca6e0',
    'CC-BY-4.0': '9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411',
    'CC0-1.0': 'a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499'
  })) {
    const file = 'LICENSES/' + name + '.txt'
    assert.ok(scope.includes('(' + file + ')'))
    const legal = text(file).replaceAll('\r\n','\n').trimEnd() + (name === 'CC-BY-4.0' ? '\n\n' : '\n')
    assert.equal(createHash('sha256').update(legal).digest('hex'), sha, file)
  }
  for (const file of ['README.md', 'GUIDE.md', 'CONTRIBUTING.md']) {
    assert.ok(text(file).includes('(LICENSING.md)'), file)
  }
  for (const term of ['models/held.json', 'CC0', 'ODbL', 'Copernicus', 'Mapillary', 'Blender', 'CC BY 4.0']) {
    assert.ok(scope.includes(term), term)
  }
})
