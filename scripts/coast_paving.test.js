// SPDX-License-Identifier: CC0-1.0
import assert from 'node:assert/strict'
import test from 'node:test'
import register from '../src/coast-paving.json' with {type:'json'}
import {coastPavingTint} from '../src/coast_paving.js'

test('San Felipe distinguishes concrete, pavers and the observed brick tone', () => {
  const {osmSurfaces, estimatedTones} = register.districts[147]
  assert.equal(osmSurfaces[179808022], 'concrete')
  assert.equal(osmSurfaces[28878042], 'paving_stones')
  assert.equal(osmSurfaces[380068735], 'paving_stones')
  assert.equal(estimatedTones[380068735], 'brick-tone')
  const tints = [179808022, 28878042, 380068735].map(coastPavingTint)
  assert.ok(tints.every(Number.isInteger))
  assert.equal(new Set(tints).size, 3)
})

test('Avenida Central uses tags where available and estimates short gaps', () => {
  const {osmSurfaces, estimatedTones} = register.districts[149]
  assert.equal(osmSurfaces[140590574], 'paving_stones')
  assert.equal(osmSurfaces[824615510], 'asphalt')
  assert.equal(osmSurfaces[147099923], undefined)
  assert.equal(estimatedTones[147099923], 'paving-tone')
  assert.equal(coastPavingTint(147099923), coastPavingTint(140590574))
  assert.notEqual(coastPavingTint(824615510), coastPavingTint(140590574))
})

test('Ciudad del Saber crossing roads use dark asphalt beside concrete paths', () => {
  for (const id of [1206696778, 85687352]) {
    assert.equal(register.districts[150].osmSurfaces[id], 'asphalt')
    assert.equal(coastPavingTint(id), 0x656763)
    assert.ok(coastPavingTint(id) < coastPavingTint(1032410468))
  }
})

test('Santa María corridors share a warm grey tint and retain pavement tags', () => {
  for (const id of [180572126, 180572156, 180572140, 180572141,
    366213779, 366213780, 572285833, 572285832]) {
    assert.equal(coastPavingTint(id), 0x77736b)
  }
  assert.equal(register.districts[153].osmSurfaces[180572140], 'asphalt')
  assert.equal(register.districts[153].osmSurfaces[366213779], undefined)
})

test('dedicated and out-of-window ways use the existing tint selection', () => {
  for (const id of [
    45788517, 45788520, 49703438, 147097594, 387438771, 1229705347,
    600782158, 600782160, 696169822, 696169823, 696169825, 696169826,
    661298078, 700669421, 26488145, 85687069, -1,
  ]) {
    assert.equal(coastPavingTint(id), undefined, String(id))
  }
})

test('the six Canal studies use distinct ground ways with explicit surface tags', () => {
  const expected = {
    'perico-flamenco': 18, 'el-chorrillo': 65, 'balboa-puerto': 141,
    riberas: 52, 'amador-sur': 51, 'gamboa-sur': 17,
  }
  const owners = new Set()
  for(const [key, {osmSurfaces, estimatedTones}] of Object.entries(register.districts)) {
    if(Object.hasOwn(expected, key)) assert.deepEqual(estimatedTones, {})
    for(const id of new Set([...Object.keys(osmSurfaces), ...Object.keys(estimatedTones)])) {
      assert(!owners.has(id), 'duplicate road owner '+id)
      assert(Number.isInteger(coastPavingTint(Number(id))), id)
      owners.add(id)
    }
  }
  for(const [key, count] of Object.entries(expected)) {
    assert.equal(Object.keys(register.districts[key].osmSurfaces).length, count, key)
  }
  assert.equal(coastPavingTint(36883764), 0x656763)
  assert.equal(coastPavingTint(36883781), 0xa7a399)
})
