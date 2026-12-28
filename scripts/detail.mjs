// Run against the production preview. Collect CPU work in draw(), not GPU times.
import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {mkdir,access} from 'node:fs/promises'
const base=process.env.PTY_URL||'http://127.0.0.1:4178/'
const dir='.cache/inspection'
await mkdir(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try {
  for(const mobile of [false,true]) {
    if(await access('.cache/PAUSE').then(()=>true,()=>false)) break
    const viewport=mobile?{width:390,height:844}:{width:1280,height:800}
    const device=mobile?'mobile':'desktop'
    const page=await browser.newPage({viewport,isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'})
    const errors=[]
    page.on('pageerror',e=>errors.push(e))
    await page.addInitScript(()=>{
      window.frames07=[]
      new MutationObserver(records=>{
        for(const r of records) if(r.attributeName==='data-stats') {
          const {stats,swap,levels}=r.target.dataset
          window.frames07.push({...JSON.parse(stats),swap:Number(swap),levels})
        }
      }).observe(document,{attributes:true,subtree:true,attributeFilter:['data-stats']})
    })
    const ready=()=>page.waitForSelector('canvas[data-ready=true]',{timeout:45000})
    const levels=async()=> (await page.locator('canvas').getAttribute('data-levels')).split(',')
    const capture=async name=>{
      const path=dir+'/'+device+'-lod-'+name+'.jpg'
      await page.screenshot({path,quality:84})
      console.log(path,(await levels()).join(','))
    }
    const select=async code=>{
      await page.selectOption('#areas',code)
      await ready()
    }
    // Check the 09–12 stations, bridges and tower at all levels on a separate page
    // so its captures do not skew the existing 24 de Diciembre trial.
    const station=await browser.newPage({viewport,isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'})
    station.on('pageerror',e=>errors.push(e))
    for(const [id,index] of [['S3-andes',5],['S4-lucre',6],['N3-older',7],['N3-pair',8],['E4-pacora',9],['E4-senora',10],['S3-azucar',11],['C1-yacht',12]]) {
      await station.goto(base+'#'+id)
      const settled=async()=>{
        await station.waitForSelector('canvas[data-ready=true]',{timeout:45000})
        return (await station.locator('canvas').getAttribute('data-levels')).split(',')[index]
      }
      // A long bridge overview can start at mid detail on a phone.
      await station.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))))
      for(let n=0;n<3 && await settled()!=='near';n++)await station.click('#plus')
      for(const target of ['near','mid','far']) {
        for(let n=0;n<9 && await settled()!==target;n++)await station.click('#minus')
        assert.equal(await settled(),target)
        const path=dir+'/'+device+'-'+id+'-'+target+'.jpg'
        await station.screenshot({path,quality:84})
        console.log(path,target)
      }
    }
    await station.close()
    await page.goto(base+'#E3-dec')
    await ready()
    assert.equal((await levels())[0],'near')
    await capture('near')
    for(const target of ['mid','far']) {
      for(let n=0;n<8 && (await levels())[0]!==target;n++) {
        await page.click('#minus')
        await ready()
      }
      assert.equal((await levels())[0],target)
      await capture(target)
    }
    for(const id of ['E2-close','E3-doors','E3-campus','E3-dec','E3-doors']) await select(id)
    const rows=await page.evaluate(()=>window.frames07)
    assert.ok(rows.every(r=>r.swap<=1))
    assert.ok(rows.filter(r=>r.swap).length>=5)
    const summary={frames:rows.length,swaps:rows.filter(r=>r.swap).length}
    for(const key of ['updateMs','submitMs','calls','triangles']) {
      const a=rows.map(r=>r[key]).sort((a,b)=>a-b)
      summary[key]=[a[Math.floor(a.length*.5)],a[Math.floor(a.length*.95)],a.at(-1)]
    }
    console.log(device,'median p95 max',JSON.stringify(summary))
    for(const mid of [true,false]) {
      await page.route('**/*.glb',r=>r.abort())
      if(!mid) await page.route('**/*-mid.json',r=>r.abort())
      await page.reload()
      await ready()
      assert.equal((await levels())[0],mid?'mid':'far')
      assert.match(await page.locator('#status').textContent(),/Simplified/)
      await capture(mid?'missing-glb':'fallback')
      await page.locator('canvas').click()
      assert.match(await page.locator('#details').textContent(),/24 de Diciembre/)
    }
    assert.deepEqual(errors,[])
    await page.close()
  }
} finally {await browser.close()}
