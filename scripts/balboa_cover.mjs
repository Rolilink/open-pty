// SPDX-License-Identifier: CC0-1.0
// Clean, in-engine README capture. Display map credits next to the image.
import {createServer} from 'vite'
import {chromium} from 'playwright-core'
import {existsSync,mkdirSync} from 'node:fs'
import assert from 'node:assert/strict'
const jobs={'balboa-skyline':[-770,-502,1180,-12,3.5,78,20.8]}
const guard=()=>assert(!existsSync('.cache/PAUSE')&&!existsSync(process.env.OPEN_PTY_PAUSE||'.cache/PAUSE'))
guard()
const hook=`
window.openPanorama=([x,z,radius,bearing,pitch,h,fov])=>{
  deckY=h
  inspectionName=null
  controls.minDistance=5
  controls.maxPolarAngle=Math.PI*.498
  move(x,z,radius,rad(bearing),rad(pitch),true,fov)
}
`
const server=await createServer({logLevel:'error',server:{host:'127.0.0.1',port:0,watch:null,hmr:false},
  plugins:[{name:'readme-panorama',enforce:'pre',transform(code,id){
    if(id.endsWith('/src/main.js'))return code+'\n'+hook
  }}]})
await server.listen()
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
  const page=await browser.newPage({viewport:{width:2550,height:1010},reducedMotion:'reduce'})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  await page.goto(server.resolvedUrls.local[0]+'#sky-balboa')
  const city=page.locator('#city[data-ready=true]')
  await city.waitFor({timeout:95000})
  await page.addStyleTag({content:'body > :not(canvas){visibility:hidden!important}'})
  mkdirSync('.cache/share/media',{recursive:true})
  for(const [name,pose] of Object.entries(jobs)){
    guard()
    await page.evaluate(pose=>window.openPanorama(pose),pose)
    await city.waitFor({timeout:95000})
    const state=await page.locator('#status').textContent()
    assert(!state.includes('Simplified'),state)
    assert.deepEqual(errors,[])
    await city.screenshot({type:'jpeg',quality:94,path:'.cache/share/media/'+name+'.jpg'})
    console.log(name,state)
  }
}finally{
  await browser.close()
  await server.close()
}
