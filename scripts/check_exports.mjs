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
// Multi-tile buildings keep one owner in both engines. The owner tile's
// far mesh must include geometry that crosses the nominal square boundary.
const owners=new Map()
const known=new Set(catalog.sites.map(s=>s.id))
assert.equal(known.size,catalog.sites.length,'Duplicate scene ID')
for(const tile of catalog.tiles){
  for(const id of tile.sites){
    assert(known.has(id) && !owners.has(id),'Missing or duplicate owner for '+id)
    owners.set(id,tile.key)
  }
}
for(const site of catalog.sites)assert.equal(owners.get(site.id),site.tile,site.id)
const basilica=catalog.sites.find(s=>s.id==='basilica')
assert(basilica && basilica.tile==='-1_-1')
const owner=catalog.tiles.find(t=>t.key===basilica.tile)
assert(basilica.bounds[0]< -2000 && basilica.bounds[3]> -2000)
assert(owner.bounds[0]< -2000 && owner.bounds[2]> -2000)
const contexts=JSON.parse(read(sample,'context.json'))
const {engineViews}=await import('./street_views.mjs')
const visits=engineViews()
const ids=visits.flatMap(entry=>entry.cameras)
const keys=new Set(['-1_-1','-1_0','-2_-1','-2_0',...visits.map(v=>v.tile)])
assert.deepEqual(contexts.map(c=>c.key).sort(),[...keys].sort())
const cameras=JSON.parse(read(sample,'street_views.json'))
assert.deepEqual(cameras.map(v=>v.camera),ids)
for(const [i,v] of cameras.entries()){
  const visit=visits[Math.floor(i/3)]
  assert.equal(v.tile,visit.tile,v.camera)
  assert.equal(v.eye.length,3)
  assert.equal(v.at.length,3)
  assert([...v.eye,...v.at,v.fov].every(Number.isFinite)&&v.fov>0&&v.fov<130,v.camera)
  const [x,z]=v.tile.split('_').map(Number)
  // Allow targets at tile seams. A lobby on the neighboring edge of a
  // large building can be a short distance outside its owner's tile.
  assert(Math.abs(v.at[0]-2000*x-1000)<1150&&Math.abs(v.at[2]-2000*z-1000)<1150,v.camera)
}
const extra=['.gdignore','context.json','street_views.json']
for(const {key,path,bytes,sha256,glbBytes,glbSha256} of contexts) {
  assert.equal(path,'context/'+key+'.glb.gz')
  extra.push(path)
  const packed=read(sample,path)
  assert.equal(packed.length,bytes)
  assert.equal(createHash('sha256').update(packed).digest('hex'),sha256)
  assert(Number.isSafeInteger(glbBytes)&&glbBytes>=20&&glbBytes<=512*1024**2)
  const blob=gunzipSync(packed,{maxOutputLength:glbBytes})
  assert.equal(blob.length,glbBytes)
  assert.equal(createHash('sha256').update(blob).digest('hex'),glbSha256)
  assert.equal(blob.toString('ascii',0,4),'glTF')
  assert.equal(blob.readUInt32LE(8),glbBytes)
  const meta=JSON.parse(blob.toString('utf8',20,20+blob.readUInt32LE(12)))
  for(const credit of ['OpenStreetMap contributors','ODbL','Copernicus WorldDEM-30','ESA WorldCover'])
    assert(meta.asset.copyright.includes(credit),credit)
  for(const n of ['Terrain','Streets','Buildings'])assert(meta.nodes.some(v=>v.name===n),`${key}: missing ${n}`)
  const origin=key.split('_').map(cell=>Number(cell)*2000)
  for(const [index,node] of meta.nodes.entries()) {
    const terrain=node.name==='Terrain'
    if(!terrain&&!node.name?.startsWith('Avenue'))continue
    const label=`${key} ${node.name}`
    // Context meshes are untransformed scene roots with world-space positions.
    assert(meta.scenes[meta.scene??0].nodes.includes(index) &&
      ['matrix','translation','rotation','scale'].every(prop=>node[prop]===undefined),`${label}: expected world-space positions`)
    const primitives=meta.meshes?.[node.mesh]?.primitives
    assert(primitives?.length,`${label}: missing mesh primitives`)
    const bounds=primitives.map(p=>meta.accessors?.[p.attributes.POSITION])
    for(const [i,axis] of [0,2].entries()) {
      assert(bounds.every(b=>b?.count>0 && Number.isFinite(b.min?.[axis]) &&
        Number.isFinite(b.max?.[axis]) && b.min[axis]<=b.max[axis]),`${label}: invalid POSITION bounds`)
      const min=Math.min(...bounds.map(b=>b.min[axis])),max=Math.max(...bounds.map(b=>b.max[axis]))
      const lo=origin[i],hi=lo+2000
      // Shorelines are masked by the terrain texture over a full block grid.
      // Avenue centerlines are clipped before width, miters and verges are added.
      const fits=terrain ? Math.abs(min-lo)<=.01 && Math.abs(max-hi)<=.01 : min>=lo-20 && max<=hi+20
      const expected=terrain ? `match [${lo}, ${hi}]` : `fit within [${lo-20}, ${hi+20}]`
      assert(fits,`${label}: ${i===0?'X':'Z'} bounds [${min}, ${max}] must ${expected}`)
    }
  }
  assert(meta.buffers.every(b=>!b.uri)&&meta.images.every(im=>im.bufferView!=null))
}
assert.deepEqual(new Set(list(sample)),new Set([...files.keys(),...extra]),'Unexpected file in Godot scenes')
for(const p of ['project.godot','Main.tscn','map.gd','README.md'])
  same(read(project,p),read('examples/godot',p),'Stale example: '+p)
console.log(catalog.sites.length,'verified scenes,',contexts.length,'context blocks,',gzip.length,'lossless sidecars')
