// Run in the project root. Local evidence never enters the map bundle.
import {chromium} from 'playwright-core'
import {existsSync,readFileSync,mkdirSync,writeFileSync,appendFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {serve} from './server.mjs'
const out='.cache/pilot13'
mkdirSync(out,{recursive:true})
const [mode,...specified]=process.argv.slice(2)
assert.ok(['base','adaptive'].includes(mode))
const adaptive=mode==='adaptive'
const paused=()=>{if(existsSync('.cache/PAUSE'))throw Error('Paused')}
paused()
const sites=Object.keys(JSON.parse(readFileSync('inspections.json')))
const controls=['C3-line','S3-azucar','S1-viaduct','S4-lucre','E2-close','E2-pedregal','long','view-15','view-9']
const stops=specified.length?specified:['view-0',...sites.flatMap(id=>[id,id+'-1',id+'-2']),...controls,'S4-lucre','view-0']
const server=await serve(adaptive,adaptive?(await import('./pack.mjs')).pack().assets:undefined)
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--enable-precise-memory-info']})
try{
 for(const mobile of [false,true]){
  const device=mobile?'mobile':'desktop'
  const log=out+'/'+mode+'-'+device+(specified.length?'-sample':'')+'.jsonl'
  const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1280,height:800},
    isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('response',r=>{if(!r.ok())errors.push(String(r.status()))})
  await page.addInitScript(()=>{
    performance.setResourceTimingBufferSize(12000)
    window.beginSample=(id)=>{
      window.trial={at:id?performance.now():0,frames:[],last:0,missed:0,intervals:0}
      const sample=trial
      function count(now){
        if(sample!==window.trial||sample.frames.at(-1)?.ready)return
        if(sample.prev!==undefined){
          sample.intervals++
          sample.missed+=Math.max(0,Math.round((now-sample.prev)*.06)-1)
        }
        sample.prev=now
        requestAnimationFrame(count)
      }
      requestAnimationFrame(count)
      if(id)location.hash=id
    }
    beginSample()
    new MutationObserver(list=>{
      if(!list.some(m=>m.attributeName==='data-stats'))return
      const c=document.querySelector('#city')
      const t=performance.now()
      const stat=JSON.parse(c.dataset.stats)
      trial.frames.push({...stat,at:t,ready:c.dataset.ready==='true'})
      trial.last=t
    }).observe(document,{attributes:true,subtree:true,attributeFilter:['data-stats']})
  })
  writeFileSync(log,'')
  for(const [i,id] of stops.entries()){
    paused()
    if(!i)await page.goto(server.url+'#'+id)
    else await page.evaluate(n=>beginSample(n),id)
    await page.waitForFunction(()=>trial.frames.at(-1)?.ready && window.sampleCity,undefined,{timeout:90000})
    const data=await page.evaluate(()=>{
      const {frames,at,last}=trial
      const io=performance.getEntriesByType('resource').filter(r=>r.startTime>=at&&r.startTime<=last)
      const city=io.filter(r=>/^\/(city|pilot)\//.test(new URL(r.name).pathname))
      const bytes=rows=>rows.reduce((s,r)=>s+r.encodedBodySize,0)
      const p95=key=>frames.map(r=>r[key]).sort((a,b)=>a-b)[Math.ceil(.95*frames.length)-1]
      return {...sampleCity(),requests:city.length,bytes:bytes(city),totalBytes:bytes(io),
        totalRequests:io.length,heap:performance.memory?.usedJSHeapSize,
        firstMs:(frames.find(f=>f.tiles>0)?.at??last)-at,ms:last-at,frames:frames.length,missed:trial.missed,intervals:trial.intervals,
        p95:p95('submitMs'),update95:p95('updateMs'),over16:frames.filter(r=>r.submitMs>1000/60).length,
        triangles:frames.at(-1).triangles,calls:frames.at(-1).calls,
        records:sampleRecords().length}
    })
    assert.deepEqual(errors,[])
    const row={id,i,...data}
    if(adaptive){
      assert.ok(row.requestsPeak<=2 && row.peakUploads<=1 && row.cacheBytes<=4194304)
      assert.equal(row.coarse,0)
      if(id==='long')assert.ok(row.files.includes('20_-18.json'))
    }
    if(controls.includes(id)||id==='view-0'||id==='C3'){
      const owners=await page.evaluate(()=>sampleRecords().filter(r=>
        ['w581765112','w684874791','w684868252','w581769337','w684868244','w581776360'].includes(r[1])))
      assert.ok(owners.every(r=>r[1]==='w684868244'||r[1]==='w581776360'))
      row.stations=owners
      const path=out+'/'+mode+'-'+device+'-'+id+'.jpg'
      await page.screenshot({path,quality:82,timeout:45000})
      const picks={'S3-azucar':/Pan de Azúcar/,'S1-viaduct':/San Miguelito/,'S4-lucre':/Villa Lucre/,'E2-close':/Don Bosco/,'E2-pedregal':/15 m.*684868244/}
      if(picks[id]){
        const {width,height}=page.viewportSize()
        const ratio=id==='S1-viaduct'?.42:mobile&&id==='E2-close'?.475:.5
        await (mobile?page.touchscreen.tap(width/2,height*ratio):page.mouse.click(width/2,height*ratio))
        await page.waitForSelector('#details:visible')
        const text=await page.locator('#details').textContent()
        assert.match(text,picks[id])
        row.pick=true
        await page.keyboard.press('Escape')
      }
    }
    appendFileSync(log,JSON.stringify(row)+'\n')
    if(i%12===0||i+1===stops.length)console.log(mode,device,i+1,id,Math.round(row.ms),'ms')
  }
  await page.close()
 }
}finally{await browser.close();server.close()}
