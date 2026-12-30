// SPDX-License-Identifier: CC0-1.0
// Isolate a cleared GLB in neutral light. No remote assets or requests.
// Local diagnostics only. Capture actual street views for the PR as well.
import {chromium} from 'playwright-core'
import {existsSync, lstatSync, mkdirSync, readFileSync, realpathSync, writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {parseArgs} from 'node:util'
import {depthSummary} from './facade_depth.mjs'
import {loadSite} from '../src/native.js'
import {releaseSites} from './check_sources.mjs'

const {values,positionals}=parseArgs({
  allowPositionals:true,options:{bearing:{type:'string'},height:{type:'string'},label:{type:'string'}}
})
if(!positionals.length)throw Error('Provide one or more released building IDs')
const sites=positionals.map(id=>{
  const site=releaseSites.find(r=>r.id===id)
  if(!site || !/^[a-z0-9-]+$/.test(id))throw Error('Unknown or held building '+id)
  if(!site.heightM || site.heightM<5)throw Error('Select a building')
  return site
})
const label=values.label??''
if(values.label!==undefined&&!/^[a-z0-9][a-z0-9-]{0,31}$/.test(label))
  throw Error('Use a short lowercase label with digits or hyphens')
const bearing=Number(values.bearing??38)
const slice=values.height===undefined?null:Number(values.height)
if(!Number.isFinite(bearing)||Math.abs(bearing)>360)throw Error('Invalid bearing')
if(slice!==null&&(!Number.isFinite(slice)||slice<=0||sites.some(s=>slice>=s.heightM)))
  throw Error('Use a local height in metres below the roof')
function check(){
  for(const f of ['.cache/PAUSE',process.env.OPEN_PTY_PAUSE].filter(Boolean)){
    if(existsSync(f)||lstatSync(f,{throwIfNoEntry:false})?.isSymbolicLink())throw Error('Paused')
  }
}
check()
const dir='.cache/facades'
for(const path of ['.cache',dir]){
  if(!existsSync(path))mkdirSync(path)
  if(realpathSync(path)!==resolve(path)||!lstatSync(path).isDirectory())throw Error('Unsafe review path')
}
const base='https://openpty.invalid/'
const local=new Map([
  ['three.module.js','build/three.module.js'],['three.core.js','build/three.core.js'],
  ['loaders/GLTFLoader.js','examples/jsm/loaders/GLTFLoader.js'],
  ['utils/BufferGeometryUtils.js','examples/jsm/utils/BufferGeometryUtils.js'],
  ['utils/SkeletonUtils.js','examples/jsm/utils/SkeletonUtils.js']
])
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
  const page=await browser.newPage({viewport:{width:1824,height:1056},serviceWorkers:'block'})
  await page.route('**/*',route=>{
    const url=route.request().url()
    if(url===base)return route.fulfill({contentType:'text/html',body:
      '<script type="importmap">{"imports":{"three":"/three.module.js"}}</script>'})
    const f=url.startsWith(base)&&local.get(url.slice(base.length))
    if(!f)return route.abort()
    return route.fulfill({path:'node_modules/three/'+f,contentType:'text/javascript'})
  })
  await page.goto(base)
  await page.evaluate(async()=>{
    const T=await import('three')
    const {GLTFLoader}=await import('/loaders/GLTFLoader.js')
    const loader=new GLTFLoader()
    const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
    renderer.shadowMap.enabled=true
    renderer.shadowMap.type=T.PCFShadowMap
    renderer.setSize(1176,1642)
    window.contact=async({raw,title,bearing,height,slice,id,measure})=>{
      const data=Uint8Array.from(atob(raw),x=>x.charCodeAt(0))
      const content=await loader.parseAsync(data.buffer,'')
      const scene=new T.Scene(), site=content.scene
      scene.add(site)
      const bounds=new T.Box3().setFromObject(site)
      const size=bounds.getSize(new T.Vector3()),center=bounds.getCenter(new T.Vector3())
      if(Math.abs(size.y-height)>.05)throw Error(id+' expected a vertical building')
      site.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true})
      const key=new T.DirectionalLight(0xfff4dc,2.56)
      key.castShadow=true
      key.shadow.mapSize.set(2048,2048)
      const span=Math.max(height,size.x,size.z)
      Object.assign(key.shadow.camera,{left:-span*.72,right:span*.72,bottom:-span*.72,
        top:span*.72,near:.1,far:span*5})
      key.shadow.camera.updateProjectionMatrix()
      key.shadow.bias=-.000042
      key.shadow.normalBias=.018
      const fill=new T.DirectionalLight(0xe4f1ff,1.76)
      fill.castShadow=true
      fill.shadow.mapSize.set(2048,2048)
      fill.shadow.camera.copy(key.shadow.camera)
      fill.shadow.bias=key.shadow.bias
      fill.shadow.normalBias=key.shadow.normalBias
      scene.add(key,key.target,fill,fill.target,new T.HemisphereLight(0xe2f2ff,0xf6e5d6,1.03))
      const clay=new T.MeshStandardMaterial({color:0xe8e5de,roughness:.82,side:T.DoubleSide})
      const out=document.createElement('canvas')
      out.width=1824
      out.height=1056
      const g=out.getContext('2d')
      const label=(s,x,y,font,fill='#f5f7f1')=>{
        g.font=font
        g.fillStyle=fill
        g.fillText(s,x,y)
      }
      g.fillStyle='#102d36'
      g.fillRect(0,0,out.width,out.height)
      label('OPEN PTY     /     FAÇADE REVIEW',36,43,'bold 20px Arial','#8be1c8')
      label(title,34,94,'bold 39px Arial')
      const focus=slice??Math.min(height*.56,Math.max(12,height*.255))
      const depth=Math.max(size.x,size.z)
      const heading=bearing*Math.PI/180
      const sunlight=heading-1.08
      const eyeDirection=new T.Vector3(Math.sin(heading),0,Math.cos(heading))
      fill.target.position.copy(center)
      fill.position.copy(center).addScaledVector(
        new T.Vector3(Math.sin(heading+.84),.71,Math.cos(heading+.84)),span*1.95)
      key.target.position.copy(center)
      key.position.copy(center).addScaledVector(
        new T.Vector3(Math.sin(sunlight),1.06,Math.cos(sunlight)),span*1.8)
      label(measure,1130,47,'bold 22px Arial','#8be1c8')
      label('Bearing '+bearing+'°    /    Detail at '+focus.toFixed(1)+' m above base',1130,89,'bold 23px Arial')
      const width=588, h=821, aspect=width/h
      const look=(i,y,field,pitch,plain)=>{
        scene.background=new T.Color(plain?0xbcc9cb:0xd4e5e8)
        scene.overrideMaterial=plain?clay:null
        const f=field/2
        const camera=new T.OrthographicCamera(-f*aspect,f*aspect,f,-f,.01,span*10)
        const aim=new T.Vector3(center.x,bounds.min.y+y,center.z)
        camera.position.copy(aim).addScaledVector(eyeDirection,span*2.1)
        camera.position.y+=span*2.1*Math.tan(pitch*Math.PI/180)
        camera.lookAt(aim)
        camera.updateProjectionMatrix()
        renderer.render(scene,camera)
        const x=18+i*600
        g.drawImage(renderer.domElement,x,127,width,h)
        const text=['01    Oblique view','02    Glazing and slabs','03    Same detail without color'][i]
        g.fillStyle='#102d36e8'
        g.fillRect(x+15,142,i===2?359:275,43)
        label(text,x+30,170,'bold 21px Arial')
      }
      const silhouette=Math.max(height*1.05+depth*.37,
        (Math.abs(Math.cos(heading))*size.x+Math.abs(Math.sin(heading))*size.z)/aspect)*1.08
      look(0,size.y/2,silhouette,12,false)
      const extent=Math.min(silhouette,Math.max(21,Math.min(59,depth*1.04)))
      look(1,focus,extent,-9,false)
      look(2,focus,extent,-9,true)
      label('Full Blender export  /  '+id+'    •    Architectural details and finish dimensions include estimates. See the individual source register.',35,992,'21px Arial')
      label('Map data © OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright    /    Isolated mesh, no terrain or source photos',35,1023,'19px Arial','#c9dcdf')
      const result=out.toDataURL('image/jpeg',.938).split(',')[1]
      site.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose()}})
      key.shadow.dispose()
      fill.shadow.dispose()
      clay.dispose()
      return result
    }
  })
  for(const site of sites){
    check()
    const id=site.id
    const file=readFileSync(site.export)
    const raw=file.toString('base64')
    const mesh=await loadSite(site,file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength))
    const summary=depthSummary(mesh,site.heightM)
    const measure=summary.maxM==null?'No qualifying rectangular undersides':
      'Largest sampled model soffit   '+summary.maxM.toFixed(2)+' m'
    const result=await page.evaluate(args=>window.contact(args),
      {raw,title:site.name,bearing,height:site.heightM,slice,id,measure})
    const dest=dir+'/'+id+(label?'.'+label:'')+'.jpg'
    check()
    if(lstatSync(dest,{throwIfNoEntry:false})?.isSymbolicLink())throw Error('Unsafe target')
    writeFileSync(dest,Buffer.from(result,'base64'))
    console.log(dest,JSON.stringify(summary))
  }
}finally{await browser.close()}
