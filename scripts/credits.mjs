// SPDX-License-Identifier: CC0-1.0
// One change file per set of edits with the same credits. The per-asset
// parent detects conflicts without serializing unrelated neighborhood work.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {existsSync,lstatSync,readFileSync,readdirSync,writeFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {inventory,read} from './credit_inventory.mjs'

const baseline='credits/baseline.json', folder='credits/changes/'
const keyPattern=/^(?:scene|tile|district)\/[a-zA-Z0-9_-]+$/
const digest=/^[a-f0-9]{64}$/
const keyName=/^[a-z][a-z0-9-]{2,75}$/
const valid=(s,n=100)=>typeof s==='string'&&s.trim()===s&&s.length>0&&s.length<=n&&
  !/[\u0000-\u001f<>\u007f]|https?:|[A-Za-z0-9._-]+@|(?:\bsk-|MLY\|)/i.test(s)
const keys=(o,names)=>assert.deepEqual(Object.keys(o).sort(),names.split(' ').sort())
export function checkEntry(e){
  keys(e,'key day by issue summary detail agents changes')
  assert(keyName.test(e.key)&&typeof e.key==='string'&&!/^[a-f0-9]{12}$/.test(e.key)&&!Object.hasOwn(Object.prototype,e.key),'Use a short slug')
  assert(valid(e.day,10)&&new Date(e.day).toISOString().slice(0,10)===e.day,'Date')
  assert(valid(e.by,64)&&valid(e.summary,245),'Public contributor and summary')
  assert(Number.isSafeInteger(e.issue)&&e.issue>0,'Zone issue')
  assert(['quick','detailed'].includes(e.detail),'Choose quick or detailed')
  assert(Array.isArray(e.agents)&&e.agents.length<=30,'List the agents used, or [] for human work')
  for(const a of e.agents){
    keys(a,'role agent model openWeights'+(a.scope===undefined?'':' scope'))
    if(a.scope!==undefined)assert(valid(a.scope,140),'Use a short public task description')
    assert(['modeling','review','research','rendering','coordination'].includes(a.role),'Agent role')
    assert(valid(a.agent)&&valid(a.model),'Record the tool and the actual model')
    assert(['yes','no','unknown'].includes(a.openWeights),'State weight availability')
  }
  assert(e.changes&&Object.keys(e.changes).length,'No changed assets')
  for(const [id,row] of Object.entries(e.changes)){
    keys(row,'before after')
    assert(keyPattern.test(id),id)
    assert(row.before!==row.after && [row.before,row.after].every(d=>d===null||digest.test(d)),id)
  }
}

export function loadCredits(){
  assert.equal(createHash('sha256').update(readFileSync(baseline)).digest('hex'),
    '7b01beeaa90f1742ace6973d273c02eaccb6d3776a096271917b28205a10fe71','Never overwrite the historical import. Add a change record.')
  const base=read(baseline)
  const events=readdirSync(folder).filter(f=>f.endsWith('.json')).sort().map(f=>{
    assert(lstatSync(folder+f).isFile())
    const e=read(folder+f)
    checkEntry(e)
    assert.equal(f,e.key+'.json')
    return e
  })
  return {base,events}
}

// Replay by content, independent of filenames, clock skew or PR ordering.
export function replay({base,events}){
  const state=new Map()
  for(const [id,entry] of Object.entries(base.items)){
    assert(keyPattern.test(id)&&digest.test(entry.digest)&&entry.edits.length,id)
    assert(entry.edits.every(k=>Object.hasOwn(base.commits,k)),id)
    state.set(id,{...entry})
  }
  const pending=new Map()
  for(const e of events){
    checkEntry(e)
    for(const [id,change] of Object.entries(e.changes)){
      if(!pending.has(id))pending.set(id,new Map())
      const links=pending.get(id)
      assert(!links.has(change.before),id+' has competing edits. Rebase and regenerate the entry.')
      links.set(change.before,{e,...change})
    }
  }
  for(const [id,links] of pending){
    let row=state.get(id)||{digest:null,edits:[]}
    while(links.size){
      const link=links.get(row.digest)
      assert(link,id+' has a missing parent. Check the record history.')
      links.delete(row.digest)
      row={digest:link.after,edits:[link.e.key,...row.edits],detail:link.e.detail,
           ...(row.agentSource?{agentSource:row.agentSource}:{})}
    }
    state.set(id,row)
  }
  return state
}

export function changed(items,state){
  const deltas={}
  for(const id of [...new Set([...items.keys(),...state.keys()])].sort()){
    const before=state.get(id)?.digest??null,after=items.get(id)?.digest??null
    if(before!==after)deltas[id]={before,after}
  }
  return deltas
}

export function verify(items=inventory(),ledger=loadCredits()){
  const state=replay(ledger)
  const dirty=Object.keys(changed(items,state))
  assert(!dirty.length,'Missing contribution record for '+dirty.slice(0,15).join(', ')+
    '. Run npm run credits -- status and follow credits/README.md.')
  return {items,state,...ledger}
}

export function record(form,delta){
  const {only,...info}=form
  if(only!==undefined){
    assert(Array.isArray(only)&&only.every(id=>Object.hasOwn(delta,id)),'Select changed assets only')
    delta=Object.fromEntries(only.map(id=>[id,delta[id]]))
  }
  const e={...info,changes:delta}
  checkEntry(e)
  return e
}

if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  assert(!existsSync('.cache/PAUSE')&&!existsSync(process.env.OPEN_PTY_PAUSE||'.cache/PAUSE'),'Paused')
  const cmd=process.argv[2]||'check'
  const items=inventory(),ledger=loadCredits()
  if(cmd==='check'){
    verify(items,ledger)
    console.log(items.size,'released features have current records')
  }else{
    const delta=changed(items,replay(ledger))
    if(cmd==='status') console.log(Object.keys(delta).join('\n')||'All features recorded')
    else{
      assert(cmd==='record','Use status, record or check')
      const e=record(read(process.argv[3]),delta)
      assert(!Object.hasOwn(ledger.base.commits,e.key))
      assert(!lstatSync(folder.slice(0,-1)).isSymbolicLink())
      const path=folder+e.key+'.json'
      writeFileSync(path,JSON.stringify(e,null,2)+'\n',{flag:'wx'})
      console.log('Registered',Object.keys(e.changes).length,'feature changes in',path)
    }
  }
}
