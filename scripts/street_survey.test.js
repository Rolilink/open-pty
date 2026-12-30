// SPDX-License-Identifier: CC0-1.0
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {records} from './credit_map.mjs'
import {streetSurvey} from './street_survey.mjs'
import {read} from './credit_inventory.mjs'
const db=records()
const study=streetSurvey(db)
const all=new Map(study.sites.map(s=>[s.id,s]))

test('the study has one outline per surveyed parent and no duplicate contributors',()=>{
  const {survey,pin,criteria}=read('models/streets.json')
  assert.equal(study.pin,pin)
  assert.equal(study.minimum,criteria.minimumLevels)
  assert.equal(all.size,study.sites.length)
  assert.equal(all.size,Object.keys(survey).length)
  const m=new Map(db.places.map(s=>[s.id,s]))
  for(const {id,version,areas,levels,owner,shape,by,detail} of study.sites){
    assert.deepEqual(areas,survey[id].areas)
    assert.equal(version,survey[id].version)
    assert.equal(levels,survey[id].levels)
    assert(shape[0].length>=6)
    if(owner){
      assert(m.has(owner))
      assert.equal(db.edits[m.get(owner).edits[0]].by,by)
      assert.equal(m.get(owner).detail,detail)
      assert(!owner.startsWith('tile/'))
    }else assert.equal(by,undefined)
  }
})

test('unknown floors stay unknown for estimates and shared tower sites',()=>{
  assert.equal(all.get('w105559827').owner,'scene/bayfront')
  assert.equal(all.get('w105559827').levels,null)
  assert.equal(all.get('w894389293').owner,'scene/globalbank')
  assert.equal(all.get('w894389293').levels,null)
  assert.equal(all.get('w385324956').owner,'scene/globalbank')
  assert.equal(all.get('w918964589').areas.length,2)
  assert.equal(all.get('w383679710').levels,5)
  assert.equal(all.get('w383679710').owner,'district/w383679710')
  assert.equal(all.get('w1488880363').levels,5)
  assert.equal(all.get('w1488880363').owner,'district/w1488880363')
})
