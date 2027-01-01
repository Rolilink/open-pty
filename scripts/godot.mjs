import {createServer} from 'vite'
import {chromium} from 'playwright-core'
import {existsSync,lstatSync,mkdirSync,mkdtempSync,readdirSync,readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {join} from 'node:path'
import assert from 'node:assert/strict'
import {packScenes} from './godot_pack.mjs'
import {scenes} from './scenes.mjs'
import {gunzipSync} from 'node:zlib'

function checkPause() {
  if(existsSync('.cache/PAUSE')||existsSync(process.env.OPEN_PTY_PAUSE||'.cache/PAUSE'))
    throw Error('Paused')
}
checkPause()
const {catalog,files}=scenes()
const {terrain,cover}=JSON.parse(files.get('credits.json'))
const notice=[
  'Map data © OpenStreetMap contributors, ODbL 1.0. https://www.openstreetmap.org/copyright',
  'Derived data: https://github.com/Rolilink/open-pty. Retain scenes/credits.json.',
  terrain.credit,terrain.disclaimer,terrain.terms,
  cover.credit,cover.creator,cover.doi,cover.terms,cover.changes
].join(' ')
// Context blocks contain terrain even when they have no detailed buildings.
const {engineCameras}=await import('./street_views.mjs')
const visits=engineCameras()
const keys=[...new Set(['-1_-1','-1_0','-2_-1','-2_0',...visits.map(v=>v.tile)])]
const extra=[]
const map=JSON.parse(readFileSync('public/city/manifest.json'))
assert.equal(map.size,2000)
assert(keys.every(key=>map.tiles.some(t=>t.x+'_'+t.z===key)))
assert(catalog.tiles.some(t=>keys.includes(t.key)))
const sha=b=>createHash('sha256').update(b).digest('hex')
const contexts=[]
const server=await createServer({logLevel:'error',
  optimizeDeps:{include:['three/addons/exporters/GLTFExporter.js']},
  server:{host:'127.0.0.1',port:0,hmr:false,watch:null}})
let browser
try {
  await server.listen()
  browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
  const page=await browser.newPage({viewport:{width:960,height:700},reducedMotion:'reduce'})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  await page.goto(server.resolvedUrls.local[0]+'#C1-calidonia-sur')
  await page.waitForSelector('canvas[data-ready=true]',{timeout:60000})
  const live=await page.evaluate(async()=>await (await fetch('/scenes/catalog.json')).json())
  assert.deepEqual(live,JSON.parse(files.get('catalog.json')))
  for(const key of keys) {
    checkPause()
    // The original four context blocks are visible at startup. Move to
    // the relevant street before asking the streaming viewer for a new one.
    const visit=visits.find(v=>v.tile===key)
    if(visit&& !['-1_-1','-1_0','-2_-1','-2_0'].includes(key)){
      // Adjacent blocks often remain cached. A jump across town can evict
      // them. Set the exact pose synchronously and wait for this render to
      // finish streaming before handing its meshes to the exporter.
      await page.evaluate(async id=>{
        const {inspectionPose}=await import('/src/main.js')
        inspectionPose(id)
      },visit.camera)
      await page.waitForSelector('canvas[data-ready=true]',{timeout:90000})
    }
    const chunks=await page.evaluateHandle(async({key,notice})=>{
      const {contextFile}=await import('/scripts/godot_context.js')
      return contextFile(...key.split('_').map(Number),notice)
    },{key,notice})
    // Transfer and store one compressed tile at a time. Passing a 180 MB
    // uncompressed GLB as one base64 string briefly needs several copies.
    const size=await chunks.evaluate(file=>file.size)
    assert(Number.isSafeInteger(size)&&size>0&&size<512*1024**2)
    const packed=Buffer.alloc(size),step=3*1024*1024
    try{
      for(let start=0;start<size;start+=step){
        checkPause()
        const part=await chunks.evaluate((file,{start,step})=>new Promise((done,fail)=>{
          const reader=new FileReader()
          reader.onload=()=>done(reader.result.split(',')[1])
          reader.onerror=()=>fail(reader.error)
          reader.readAsDataURL(file.slice(start,start+step))
        }),{start,step})
        assert.equal(packed.write(part,start,'base64'),Math.min(size-start,step))
      }
    }finally{await chunks.dispose()}
    const bytes=gunzipSync(packed,{maxOutputLength:512*1024**2})
    assert.equal(bytes.toString('ascii',0,4),'glTF')
    assert.equal(bytes.readUInt32LE(8),bytes.length)
    const meta=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)))
    assert.equal(meta.asset.copyright,notice)
    assert(meta.nodes.some(n=>n.name==='Terrain')&&meta.images?.every(i=>i.bufferView!=null))
    // Repeated street triangles and terrain compress well. Preserve every
    // byte of the stand-alone GLB, including the required source notice.
    const path='context/'+key+'.glb.gz'
    contexts.push({key,path,sha256:sha(packed),bytes:packed.length,
      glbBytes:bytes.length,glbSha256:sha(bytes)})
    files.set(path,packed)
    console.log(key,bytes.length,'GLB bytes,',packed.length,'gzip bytes')
  }
  const cameras=visits.map(v=>v.camera)
  const poses=await page.evaluate(async ids=>{
    const {inspectionPose}=await import('/src/main.js')
    return ids.map(inspectionPose)
  },cameras)
  assert.equal(poses.length,cameras.length)
  for(const [i,[name,eye,at,fov]]of poses.entries()){
    const owner=visits[i]
    assert(keys.includes(owner.tile))
    assert.equal(eye.length,3)
    assert.equal(at.length,3)
    assert([...eye,...at,fov].every(Number.isFinite)&&fov>0&&fov<130)
    assert(Math.hypot(eye[0]-at[0],eye[1]-at[1],eye[2]-at[2])>5)
    extra.push({camera:cameras[i],tile:owner.tile,name,eye,at,fov})
  }
  assert.deepEqual(errors,[])
} finally {
  await browser?.close()
  await server.close()
}

checkPause()
mkdirSync('.cache',{recursive:true})
const archive=packScenes(files,checkPause)
console.log(archive.count,'near and far GLBs',archive.original,'bytes to',archive.compressed,'gzip bytes')
const project=new Map([...archive.files].map(([file,blob])=>['scenes/'+file,blob]))
project.set('scenes/context.json',JSON.stringify(contexts))
project.set('scenes/street_views.json',JSON.stringify(extra))
// Avoid pre-import when opening the project in the editor.
project.set('scenes/.gdignore','')
project.set('LICENSE',readFileSync('LICENSE'))
for(const file of ['project.godot','Main.tscn','map.gd','README.md'])
  project.set(file,readFileSync('examples/godot/'+file))

// Count regular files without following links or pruning existing work.
function usage(path) {
  const info=lstatSync(path)
  if(info.isDirectory())return readdirSync(path).reduce((n,f)=>n+usage(join(path,f)),0)
  return info.isFile()?info.size:0
}
const needed=[...project.values()].reduce((n,blob)=>n+Buffer.byteLength(blob),0)
console.log('Project bytes',needed)
if(!lstatSync('.cache').isDirectory()||usage('.cache')+needed>512*1024**2)
  throw Error('The new sample would exceed the 512 MiB cache limit. Move a previous project out of .cache and retry.')
const folder=mkdtempSync('.cache/open-pty-godot-')
for(const dir of ['models','tiles','context'])mkdirSync(join(folder,'scenes',dir),{recursive:true})
for(const [file,blob] of project)writeFileSync(join(folder,file),blob)
console.log('Open in Godot 4:',join(folder,'project.godot'))
