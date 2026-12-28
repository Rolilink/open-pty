// Ephemeral localhost build only. No changes to dist, src or public.
import {build} from 'vite'
import {createServer} from 'node:http'
import {gzipSync} from 'node:zlib'
import {existsSync,readFileSync} from 'node:fs'
import {resolve,extname,sep} from 'node:path'
import {fileURLToPath} from 'node:url'
const runtime=fileURLToPath(new URL('runtime.js',import.meta.url))

function insert(source,needle,value) {
  if(source.split(needle).length!==2)throw Error('Pilot needs a new integration point for '+needle)
  return source.replace(needle,()=>value)
}

export function instrument(code,adaptive) {
  // Add only a measurement hook and an inspection stop to the control.
  code=insert(code,'const inspectionViews = []',
    "const inspectionViews = [['long','Long way · w467678477',34625,-35697,275,18,49]]")
  code=insert(code,'requestAnimationFrame(draw)\n\nfunction details',`
    window.sampleCity=()=>({
      target:[target.x,target.z], distance:controls.getDistance(),
      files:Array.from(tiles.keys(),t=>t.file),
      geometryCount:renderer.info.memory.geometries,
      geometryBytes:[...tiles.values()].flat().reduce((s,m)=>s+
        Object.values(m.geometry.attributes).reduce((n,a)=>n+a.array.byteLength,0),0),
      ...${adaptive?'pilot.stats()':'{}'}
    })
    window.sampleRecords=()=>[...tiles].flatMap(([t,ms])=>ms.flatMap(m=>
      (m.userData.records||[]).map(r=>[t.file,r.ref,r.h,r.source])))
    requestAnimationFrame(draw)

function details`)
  if(!adaptive)return code
  // Reuse the host's terrain, woodland, transit, elevations, special ways
  // and native-site logic verbatim. Keep the old disposal policy.
  code=insert(code,'const desired = manifest.tiles.filter','let desired = manifest.tiles.filter')
  code=insert(code,'  for (const [t,meshes] of tiles) {',
    '  desired=pilot.plan(desired,target,controls.getDistance())\n  for (const [t,meshes] of tiles) {')
  code=insert(code,'if(distance(t)>range+size*1.25) {','if(!desired.includes(t)&&distance(t)>range+size*1.25) {')
  const from=code.indexOf('      data.channel=streams[key]')
  const to=code.indexOf('      tiles.set(t,meshes)',from)
  const start=code.indexOf('  for (const t of desired)')
  const end=code.indexOf("  canvas.dataset.ready = String(ready)",start)
  if(!(start>0&&from>start&&to>from&&end>to))throw Error('Tile assembly changed')
  const folder=code.slice(code.indexOf('    const folder=',start),code.indexOf('    const wood=',start))
  const prepare=code.slice(from,to)
  code=code.slice(0,start)+`
  const state=pilot.update(desired,target,controls.getDistance(),streetView,native.changed)
  const ready = !native.waiting && !state.waiting && !flight && !failed.size
`+code.slice(end)
  code=insert(code,'function updateTiles() {',`
const pilot=await createPilot({
  manifest,scene,tiles,failed,
  wake:()=>requestAnimationFrame(()=>{lastUpdate=-Infinity;dirty=true}),
  folder(key) {
    ${folder}
    return folder
  },
  prepare(t,data,trees,streetView) {
    const key=t.x+'_'+t.z
${prepare}
    return meshes
  },
  rebuild(data) {
    const [empty,m]=tileMeshes({...data,roads:[],stairs:null,channel:null,
      corridors:[],tails:[],clearanceRoads:data.roads},replaced,elevation,bridgeRoads)
    empty.geometry.dispose()
    return m
  }
})
function updateTiles() {`)
  return "import {createPilot} from "+JSON.stringify(runtime)+"\n"+code
}

export async function serve(adaptive,assets=new Map(),port=0){
  const out=await build({configFile:false,publicDir:false,logLevel:'error',
    build:{write:false},plugins:[{name:'local-sample',enforce:'pre',transform(code,id){
      if(id===resolve('src/main.js'))return instrument(code,adaptive)
      if(adaptive && id===resolve('src/geometry.js'))
        return insert(code,'roadClearance(data.roads)','roadClearance(data.clearanceRoads??data.roads)')
    }}]})
  const files=new Map(out.output.map(f=>['/'+f.fileName,Buffer.from(f.code??f.source)]))
  for(const [key,value] of assets)files.set('/pilot/'+key,Buffer.from(JSON.stringify(value)))
  const root=resolve('public')+sep
  const types={'.css':'text/css','.html':'text/html','.js':'text/javascript','.json':'application/json','.glb':'model/gltf-binary'}
  const compressed=new Map()
  const server=createServer((req,res)=>{
    const url=new URL(req.url,'http://localhost').pathname
    const key=url==='/'?'/index.html':url
    if(!compressed.has(key)){
      const path=resolve('public','.'+key)
      const raw=files.get(key)??(path.startsWith(root)&&existsSync(path)&&!path.endsWith(sep)&&extname(path)?readFileSync(path):null)
      if(!raw){res.writeHead(404);res.end();return}
      compressed.set(key,gzipSync(raw,{level:6}))
    }
    const bytes=compressed.get(key)
    res.writeHead(200,{'Content-Type':types[extname(key)]??'application/octet-stream',
      'Cache-Control':'no-store','Content-Encoding':'gzip','Content-Length':bytes.length})
    res.end(bytes)
  })
  await new Promise((ok,no)=>server.once('error',no).listen(port,'127.0.0.1',ok))
  return {url:'http://127.0.0.1:'+server.address().port+'/',close:()=>server.close()}
}
