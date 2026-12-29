// Run after npm run build and npm run godot. Pass the printed project directory.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync,readdirSync} from 'node:fs'
import {join} from 'node:path'
import {gunzipSync} from 'node:zlib'
import {scenes} from './scenes.mjs'

const project=process.argv[2]
assert(project,'Pass the exported Godot project directory')
const read=(dir,name)=>readFileSync(join(dir,name))
const same=(a,b,label)=>assert(a.equals(b),label)
const sample=join(project,'scenes'), web='dist/scenes'
const {files,catalog}=scenes()
const list=dir=>readdirSync(dir,{recursive:true,withFileTypes:true})
  .filter(entry=>entry.isFile())
  .map(entry=>join(entry.parentPath,entry.name).slice(dir.length+1).replaceAll('\\','/'))
const visible=list(web)
const expected=new Set(files.keys())
for(const [name,content] of files) {
  const blob=Buffer.from(content)
  same(read(web,name),blob,'Web scene mismatch: '+name)
  same(read(sample,name),blob,'Godot scene mismatch: '+name)
  if(name.endsWith('.glb'))expected.add(name+'.gz')
}
assert.deepEqual(new Set(visible),expected,'Unexpected scene in web output')
const gzip=list('dist').filter(p=>p.endsWith('.gz'))
for(const path of gzip)
  same(gunzipSync(read('dist',path)),read('dist',path.slice(0,-3)),'Changed gzip sidecar: '+path)
const contexts=JSON.parse(read(sample,'context.json'))
assert.deepEqual(contexts.map(c=>c.key).sort(),['-1_-1','-1_0'])
const extra=['.gdignore','context.json']
for(const {key,path,bytes,sha256} of contexts) {
  assert.equal(path,'context/'+key+'.glb')
  extra.push(path)
  const blob=read(sample,path)
  assert.equal(blob.length,bytes)
  assert.equal(createHash('sha256').update(blob).digest('hex'),sha256)
  const meta=JSON.parse(blob.toString('utf8',20,20+blob.readUInt32LE(12)))
  for(const credit of ['OpenStreetMap contributors','ODbL','Copernicus WorldDEM-30','ESA WorldCover'])
    assert(meta.asset.copyright.includes(credit),credit)
  for(const n of ['Terrain','Streets','Buildings'])assert(meta.nodes.some(v=>v.name===n),n)
  assert(meta.buffers.every(b=>!b.uri)&&meta.images.every(im=>im.bufferView!=null))
}
assert.deepEqual(new Set(list(sample)),new Set([...files.keys(),...extra]),'Unexpected file in Godot scenes')
for(const p of ['project.godot','Main.tscn','map.gd','README.md'])
  same(read(project,p),read('examples/godot',p),'Stale example: '+p)
console.log(catalog.sites.length,'verified scenes,',contexts.length,'context blocks,',gzip.length,'lossless sidecars')
