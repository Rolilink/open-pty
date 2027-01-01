import {defineConfig} from 'vite'
import {globSync,lstatSync,readFileSync,realpathSync} from 'node:fs'
import {resolve} from 'node:path'
import {gzipSync} from 'node:zlib'
import {scenes} from './scripts/scenes.mjs'

const json=file=>JSON.parse(readFileSync(file))

// Do not copy public/ whole. It includes intermediate meshes that are
// intentionally absent from the release. Dev and build use the same list.
function publicFiles() {
  const raw=new Map()
  const add=file=>{
    const path='public/'+file
    if(!lstatSync(path).isFile()||realpathSync(path)!==resolve(path))throw Error(path)
    raw.set(file,path)
  }
  for(const name of ['avenidas','centenario','corridors','crossings','decks','east','north','pacora','west'])
    add(name+'.json')
  for(const file of ['relief/heights.bin','relief/grid.json','relief/districts.bin','relief/districts.json','city/manifest.json'])add(file)
  add('frontages/hilton.json')
  add('frontages/1_-2.json')
  add('riberas/-7_-4.json')
  for(const dir of ['avenidas','city','north','pacora','woodland'])
    for(const file of globSync('*.json',{cwd:'public/'+dir}))if(/^-?\d+_-?\d+\.json$/.test(file))add(dir+'/'+file)
  for(const t of json('public/city/manifest.json').tiles)
    if(!raw.has('city/'+t.file))throw Error('Missing map tile '+t.file)
  for(const key of Object.keys(json('models/centro.json').tiles)){
    if(!/^-?\d+_-?\d+$/.test(key)||!raw.has('city/'+key+'.json'))throw Error('Unknown Centro tile '+key)
    add('centro/'+key+'.json')
  }
  for(const [key,groups] of Object.entries(json('src/curb-tiles.json'))){
    if(!/^-?\d+_-?\d+$/.test(key)||!raw.has('city/'+key+'.json'))throw Error('Unknown curb tile '+key)
    for(const code of groups){
      if(!/^[a-z]{2,24}$/.test(code))throw Error('Unknown street group '+code)
      add('curbs/'+code+'/'+key+'.json')
    }
  }
  for(const key of json('src/street-tiles.json')){
    if(!/^-?\d+_-?\d+$/.test(key)||!raw.has('city/'+key+'.json'))throw Error('Unknown street tile '+key)
    add('streets/'+key+'.json')
  }
  for(const [area,keys] of Object.entries(json('src/block-tiles.json'))){
    if(!/^[a-z][a-z-]{1,48}$/.test(area))throw Error('Unknown block batch '+area)
    for(const key of keys){
      if(!/^-?\d+_-?\d+$/.test(key)||!raw.has('city/'+key+'.json'))throw Error('Unknown block tile '+key)
      add('blocks/'+area+'/'+key+'.json')
    }
  }
  raw.set('THREE-LICENSE.txt','node_modules/three/LICENSE')
  raw.set('OPEN-PTY-LICENSE.txt','LICENSE')
  raw.set('OPEN-PTY-NOTICES.txt',Buffer.from(
    'Open PTY · https://github.com/Rolilink/open-pty/blob/main/LICENSING.md\n\n'+
    readFileSync('LICENSING.md','utf8').replace(/\]\((?!https?:|#)/g,'](https://github.com/Rolilink/open-pty/blob/main/')
  ))
  for(const license of ['CC-BY-4.0','CC0-1.0','GPL-3.0-or-later']){
    const file='LICENSES/'+license+'.txt'
    raw.set(file,file)
  }
  return raw
}

function release() {
  const held=Object.keys(json('models/held.json')).concat([
    'models/native.json','models/far.json','src/models.js','scripts/authoring.mjs'
  ])
  const blocked=new Set(held.map(p=>resolve(p)))
  function resources() {
    const raw=publicFiles()
    const {files}=scenes()
    const assets=new Map([...files].map(([k,data])=>['scenes/'+k,data]))
    // Preserve ordinary GLBs for offline import. Browser downloads can
    // also use the corresponding lossless, static-host-friendly streams.
    const out=new Map([...raw,...assets])
    for(const [path,file] of out) {
      if(path.endsWith('.glb')||path==='relief/heights.bin'||path==='relief/districts.bin')
        out.set(path+'.gz',gzipSync(contents(file),{level:6}))
    }
    return out
  }
  const contents=file=>Buffer.isBuffer(file)?file:readFileSync(file)
  return {
    name:'open-pty-release',
    enforce:'pre',
    load(id) {
      if(blocked.has(id.split('?')[0]))throw Error('Excluded resource in release graph: '+id)
    },
    configureServer(server) {
      const files=resources()
      server.middlewares.use((req,res,next)=>{
        const path=req.url.split('?')[0].slice(1)
        if(!files.has(path)) {
          if(/^(scenes|public)\/|^[\w-]+-mid\.json$/.test(path)) {
            res.statusCode=404
            return res.end()
          }
          return next()
        }
        const data=contents(files.get(path))
        const mime={glb:'model/gltf-binary',json:'application/json',txt:'text/plain'}
        res.setHeader('Content-Type',mime[path.split('.').pop()]??'application/octet-stream')
        res.setHeader('Content-Length',String(data.length))
        res.setHeader('Cache-Control','no-cache')
        res.end(req.method==='HEAD'?undefined:data)
      })
    },
    generateBundle() {
      for(const [fileName,file] of resources())
        this.emitFile({type:'asset',fileName,source:contents(file)})
    }
  }
}

export default defineConfig({
  publicDir:false,
  plugins:[release()],
  // Cache the WebGL renderer and the large OSM footprint tables across
  // changes to the viewer or an individual neighborhood.
  build: {
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups:[
            {name:'three-webgl',test:/\/three\/build\/three\.module\.js$/,includeDependenciesRecursively:false},
            {name:'geography',test:/\/models\/(parts|lake)\.json$/}
          ]
        }
      }
    }
  },
  server: {
    fs: {deny:['.env','.env.*','**/*.{crt,pem}','**/.git/**','**/.cache/**','**/public/**','**/models/**/*.{glb,blend,jpg,JPG,jpeg,JPEG,png,webp,html,json,py}']},
    watch: {ignored:['**/.cache/**','**/models/**/*.{jpg,JPG,jpeg,JPEG,png,webp,html,json,py}']}
  }
})
