// SPDX-License-Identifier: MIT
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {gzipSync} from 'node:zlib'

const sha=bytes=>createHash('sha256').update(bytes).digest('hex')

// Only the offline sample uses these paths. The web catalogue and Blender
// files remain byte-identical. Use the same envelope as terrain blocks so
// Godot verifies both representations and opens just one asset at a time.
export function packScenes(files,checkPause=()=>{}){
  const catalog=JSON.parse(files.get('catalog.json'))
  const packed=new Map(files)
  let original=0,compressed=0
  const records=[...catalog.tiles.map(t=>t.far),...catalog.sites.map(s=>s.near)]
  for(const item of records){
    checkPause()
    const {path,sha256,bytes}=item
    const input=packed.get(path)
    assert(/^(models|tiles)\/[a-zA-Z0-9_-]+\.glb$/.test(path),path)
    assert(input && input.length===bytes && bytes>=20 && bytes<=512*1024**2,path)
    assert.equal(input.toString('ascii',0,4),'glTF')
    assert.equal(input.readUInt32LE(8),bytes)
    assert.equal(sha(input),sha256,path)
    const output=gzipSync(input,{level:6})
    const name=path+'.gz'
    assert(!packed.has(name),name)
    Object.assign(item,{path:name,bytes:output.length,sha256:sha(output),
      glbBytes:bytes,glbSha256:sha256})
    packed.delete(path)
    packed.set(name,output)
    original+=bytes
    compressed+=output.length
  }
  packed.set('catalog.json',Buffer.from(JSON.stringify(catalog)))
  return {files:packed,count:records.length,original,compressed}
}
