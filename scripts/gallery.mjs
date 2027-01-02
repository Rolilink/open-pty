// SPDX-License-Identifier: CC0-1.0
// Render gallery material from the real release geometry. No external media.
import {createServer} from 'vite'
import {chromium} from 'playwright-core'
import {existsSync, mkdirSync, readFileSync, writeFileSync, renameSync} from 'node:fs'
import {spawn, execFileSync} from 'node:child_process'
import {once} from 'node:events'
import {strict as assert} from 'node:assert'

const guard=()=>{
  if(existsSync('.cache/PAUSE')||existsSync(process.env.OPEN_PTY_PAUSE||'.cache/PAUSE'))throw Error('Paused')
}
guard()
const zones=JSON.parse(readFileSync('zones/areas.json'))
const mode=process.argv[2]??'posters'
const wanted=process.argv.slice(3)
const root='.cache/share/media'
const promo=mode==='launch'||mode==='draft'
const stills=mode==='posters'||mode==='draft'
const W=promo?1920:1280,H=W*9/16, frames=promo?96:72
assert(['posters','tours','launch','draft'].includes(mode))
assert(wanted.every(id=>zones.some(z=>z.slug===id)))
mkdirSync(root,{recursive:true})

function compose(canvas,camera,target,renderer,scene,T) {
  const out=document.createElement('canvas')
  out.width=canvas.width
  out.height=canvas.height
  const g=out.getContext('2d')
  const pos=camera.position.clone(), look=target.clone()
  const sky='#93f4ef', white='#ffffff', navy='#032c46', yellow='#ffda57'
  const rect=(x,y,w,h,color)=>{g.fillStyle=color;g.fillRect(x,y,w,h)}
  function text(msg,x,y,size,color=white,bold=true) {
    g.font=(bold?'bold ':'')+size+'px "Avenir Next","Helvetica Neue",Arial,sans-serif'
    g.fillStyle=color
    g.fillText(msg,x,y)
  }
  function shade(start,end,strength) {
    const ink=g.createLinearGradient(0,start,0,end)
    ink.addColorStop(0,'rgba(0,28,48,0)')
    ink.addColorStop(1,'rgba(0,25,43,'+strength+')')
    rect(0,start,1280,end-start,ink)
  }
  function stamp(x,y){
    rect(x,y,147,43,navy)
    for(const [i,h] of [15,26,19,10].entries())rect(x+13+7*i,y+34-h,5,h,i===1?yellow:sky)
    text('Open PTY',x+48,y+29,18)
  }
  function credit() {
    shade(612,720,.95)
    text('Map data © OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright    /    Model estimates · github.com/Rolilink/open-pty',42,667,15,white,false)
    text('Modified Copernicus WorldDEM-30 © DLR 2010–2014 and Airbus 2014–2018 · EU / ESA    /    ESA WorldCover 2021 · Zanaga et al. · CC BY 4.0',42,693,14,white,false)
  }
  return function({place,zone,index,count,t,poster,promo}){
    const {id,title,pose,arc=place.camera.startsWith('street-')?4:12,zoom=place.camera.startsWith('street-')?.048:.13}=place
    const v=pos.clone(),center=look.clone()
    if(pose){
      const [x,y,z,r,b,h]=pose.map((p,i)=>i<4?p:p*Math.PI/180)
      center.set(x,y,z)
      v.set(r*Math.sin(b)*Math.cos(h),r*Math.sin(h),r*Math.cos(b)*Math.cos(h)).add(center)
    }
    const c=camera.clone()
    const f=(1-Math.cos(t*Math.PI))*.5
    const pace=promo?.78*t+.22*f:f
    const delta=v.sub(center)
    delta.applyAxisAngle(new T.Vector3(0,1,0),(index%2?-1:1)*arc*(pace-.5)*Math.PI/180)
    delta.multiplyScalar(1-zoom*(pace-.5))
    c.position.copy(center).add(delta)
    c.lookAt(center)
    c.updateMatrixWorld()
    renderer.render(scene,c)
    g.setTransform(out.width/1280,0,0,out.height/720,0,0)
    g.drawImage(canvas,0,0,1280,720)
    if(poster&&promo){
      stamp(40,38)
      shade(225,720,.89)
      text('Panama City in 3D',44,499,67)
      rect(48,537,278,60,yellow)
      g.beginPath();g.moveTo(74,553);g.lineTo(74,581);g.lineTo(95,567);g.fillStyle=navy;g.fill()
      text('Watch the film   0:36',111,574,19,navy)
    }else if(!poster){
      stamp(40,34)
      shade(350,720,.89)
      if(promo){
        const ending=index===count-1
        const x=41+12*(1-Math.min(1,t*5))**2
        text(place.kicker,x,480,23,sky)
        text(place.head,x,547,55,white)
        text(place.body,x,591,25,white,false)
        if(ending){
          rect(43,607,421,39,yellow)
          text('rolilink.github.io/open-pty/',55,635,24,navy)
        }
      }else{
        rect(42,508,58,39,yellow)
        text(id,55,536,22,navy)
        text(zone,115,536,23)
        text(title,40,607,48)
      }
      rect(0,713,1280,7,'#42737c')
      rect(0,713,1280*(index+t)/count,7,yellow)
    }
    if(!promo)credit()
    else if(!poster&&(index===0||index===count-1)){
      const line=index?'© OpenStreetMap contributors  ·  openstreetmap.org/copyright       Full credits at rolilink.github.io/open-pty/#credits':'© OpenStreetMap contributors'
      text(line,42,685,16,white,false)
    }
    return out.toDataURL('image/jpeg',poster?.94:.95).split(',')[1]
  }
}

// The original launch montage is archived. Its renderer must never replace the Blender feature.
const launch=JSON.parse(readFileSync('site/film.json'))
const feature=JSON.parse(readFileSync('site/city-film.json'))

const server=await createServer({logLevel:'error',server:{port:0,host:'127.0.0.1',hmr:false,watch:null},
  plugins:[{name:'gallery',enforce:'pre',transform(code,id){
    if(id.endsWith('/src/main.js'))return code+'\nwindow.galleryCapture=()=>{window.drawGallery=('+compose.toString()+')(canvas,camera,target,renderer,scene,T)}'
  }}]})
await server.listen()
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
async function capture(page,zone) {
  const {slug,name}=zone
  const places=promo?zone.places:stills?zone.places.filter(p=>p.preview&&p.id!==feature.id):zone.details
  const file=root+'/'+slug
  if(!places.length)return
  const track=process.env.PTY_SCORE||'.cache/score.wav'
  if(promo&&!stills)assert(existsSync(track),'Provide the original soundtrack via PTY_SCORE')
  const mix=promo?['-i',track,'-map','0:v:0','-map','1:a:0','-af',
    'volume=3dB,afade=t=in:d=0.16,afade=t=out:st=34.35:d=1.65,apad',
    '-t',String(places.length*frames/24),'-c:a','aac','-b:a','192k','-ar','48000']:['-an']
  const encoder=stills?null:spawn('ffmpeg',['-hide_banner','-loglevel','error','-nostdin','-y',
    '-framerate','24','-f','image2pipe','-c:v','mjpeg','-i','pipe:0',...mix,
    '-vf','scale=in_range=pc:out_range=tv,format=yuv420p','-c:v','libx264','-crf',promo?'20':'23',
    '-preset','fast','-movflags','+faststart',file+'.part.mp4'],{stdio:['pipe','ignore','inherit']})
  const ended=encoder&&once(encoder,'close')
  try{
    for(const [index,place] of places.entries()){
      guard()
      await page.goto(server.resolvedUrls.local[0]+'#'+place.camera)
      await page.waitForSelector('canvas[data-ready=true]',{timeout:90000})
      await page.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))))
      const label=await page.locator('#status').textContent()
      assert(!label.includes('Simplified')&&label.includes('Blender scenes'),label)
      const size=await page.evaluate(()=>{window.galleryCapture();const c=document.querySelector('canvas');return [c.width,c.height]})
      assert.deepEqual(size,[W,H])
      console.log(slug,place.camera,label.slice(0,55))
      for(let i=0;i<(stills?1:frames);i++){
        if(i%8===0)guard()
        const t=stills?.5:i/(frames-1)
        const buf=Buffer.from(await page.evaluate(o=>window.drawGallery(o),{
          place,zone:name,index,count:places.length,t,poster:mode==='posters',promo
        }),'base64')
        if(promo&&index===0&&i===Math.floor(frames/2)&&!stills){
          const still=await page.evaluate(place=>window.drawGallery({place,index:0,count:9,t:.5,poster:true,promo:true}),place)
          writeFileSync(root+'/launch-cover.jpg',Buffer.from(still,'base64'))
        }
        if(stills)writeFileSync(root+'/'+(promo?'draft-'+index:place.id)+'.jpg',buf)
        else {
          if(i===0||i===frames-1)writeFileSync('.cache/check-'+slug+'-'+index+'-'+i+'.jpg',buf)
          if(!encoder.stdin.write(buf))await once(encoder.stdin,'drain')
        }
      }
    }
  }finally{encoder?.stdin.end()}
  if(!stills){
    assert.equal((await ended)[0],0)
    const meta=JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-of','json',file+'.part.mp4']))
    assert.equal(meta.streams.length,promo?2:1)
    if(promo){
      const sound=meta.streams[1]
      assert.equal(sound.codec_name,'aac')
      assert(Math.abs(+sound.duration-frames*places.length/24)<.05)
    }
    const video=meta.streams[0]
    assert.equal(video.codec_name,'h264')
    assert.equal(+video.nb_frames,places.length*frames)
    assert.deepEqual([video.width,video.height],[W,H])
    renameSync(file+'.part.mp4',file+'.mp4')
    console.log('Validated',slug,video.nb_frames,video.duration)
  }
}
try{
  const page=await browser.newPage({viewport:{width:W,height:H},reducedMotion:'reduce'})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message.slice(0,185)))
  if(promo)await capture(page,{name:'Open PTY',slug:'open-pty-launch',places:launch})
  else for(const zone of zones)if(!wanted.length||wanted.includes(zone.slug))await capture(page,zone)
  assert.deepEqual(errors,[])
}finally{await browser.close();await server.close()}
