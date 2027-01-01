// SPDX-License-Identifier: MIT
import test from 'node:test'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
import {packScenes} from './godot_pack.mjs'

const sha=b=>createHash('sha256').update(b).digest('hex')

function fixture(){
  const files=new Map()
  function sample(path,size){
    const data=Buffer.alloc(size)
    data.write('glTF')
    data.writeUInt32LE(2,4)
    data.writeUInt32LE(data.length,8)
    files.set(path,data)
    return {path,sha256:sha(data),bytes:data.length}
  }
  const catalog={tiles:[{far:sample('tiles/-3_4-0123.glb',64)}],
    sites:[{near:sample('models/torre-abc.glb',100),mid:{path:'models/torre.json'}}]}
  files.set('catalog.json',Buffer.from(JSON.stringify(catalog)))
  for(const k of ['models/torre.json','credits.json','context/1_2.glb.gz'])files.set(k,Buffer.from(k))
  return files
}

test('Godot packs each distance independently and preserves all original bytes',()=>{
  const source=fixture(),before=Array.from(source,([k,v])=>[k,sha(v)])
  let checks=0
  const {files,count,original,compressed}=packScenes(source,()=>{checks++})
  assert.equal(count,2)
  assert.equal(checks,count)
  assert.equal(files.size,source.size)
  const data=JSON.parse(files.get('catalog.json'))
  let inBytes=0,outBytes=0
  for(const row of [data.tiles[0].far,data.sites[0].near]){
    assert.ok(row.path.endsWith('.glb.gz'))
    const old=row.path.slice(0,-3),packed=files.get(row.path)
    assert(!files.has(old))
    assert.equal(packed.length,row.bytes)
    assert.equal(sha(packed),row.sha256)
    const restored=gunzipSync(packed,{maxOutputLength:row.glbBytes})
    assert.equal(restored.length,row.glbBytes)
    assert.equal(sha(restored),row.glbSha256)
    assert.deepEqual(restored,source.get(old))
    inBytes+=restored.length
    outBytes+=packed.length
  }
  assert.equal(original,inBytes)
  assert.equal(compressed,outBytes)
  for(const name of [data.sites[0].mid.path,'credits.json','context/1_2.glb.gz'])
    assert.equal(files.get(name),source.get(name))
  assert.deepEqual(Array.from(source,([k,v])=>[k,sha(v)]),before)
})

test('missing or damaged GLBs, conflicting packed names and pauses abort the sample',()=>{
  const k='models/torre-abc.glb',a=fixture(),b=fixture(),c=fixture()
  a.delete(k)
  b.get(k)[35]^=1
  c.set(k+'.gz',Buffer.alloc(1))
  for(const files of [a,b,c])assert.throws(()=>packScenes(files))
  assert.throws(()=>packScenes(fixture(),()=>{throw Error('Paused')}),/Paused/)
})
