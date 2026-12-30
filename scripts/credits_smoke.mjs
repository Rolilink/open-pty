// SPDX-License-Identifier: CC0-1.0
import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {existsSync,readFileSync} from 'node:fs'
import {preview} from 'vite'
const guard=()=>assert(!existsSync('.cache/PAUSE')&&!existsSync(process.env.OPEN_PTY_PAUSE||'.cache/PAUSE'))
guard()
const online=process.argv.includes('--public')
const host=online?null:await preview({configFile:false,root:process.cwd(),base:'/open-pty/',
  preview:{port:0,host:'127.0.0.1'},build:{outDir:'.cache/pages'},logLevel:'error'})
const base=online?'https://rolilink.github.io/open-pty/':host.resolvedUrls.local[0]
assert(base.endsWith('/open-pty/'),base)
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
  for(const mobile of [false,true]){
    const name=(online?'public-':'local-')+(mobile?'phone':'desktop')
    const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1450,height:970},
      reducedMotion:'reduce',hasTouch:mobile,isMobile:mobile})
    page.setDefaultTimeout(16000)
    const issues=[],files=[]
    page.on('pageerror',e=>issues.push(e.message.slice(0,170)))
    page.on('request',r=>files.push(r.url()))
    const capture=async id=>page.screenshot({type:'jpeg',quality:91,path:'.cache/'+name+'-credits-'+id+'.jpg'})
    const checkSize=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    const loaded=async()=>page.waitForFunction(()=>document.querySelector('figure img')?.naturalWidth>0)
    const result=async id=>page.waitForFunction(id=>document.getElementById('results').value===id,id)
    try{
      guard()
      await page.goto(base)
      const nav=page.locator('.people')
      assert(await nav.isVisible())
      await checkSize()
      const start=files.length
      await nav.click()
      await result('scene/princesa')
      await checkSize()
      await loaded()
      await capture('map')
      const summary=await page.locator('#count').innerText()
      console.log(name,summary)
      assert(!files.slice(start).some(x=>/\.(glb|mp4|gz)$/.test(x)))
      const source=await page.locator('figure img').getAttribute('src')
      await page.getByLabel('Next photo').click()
      await loaded()
      assert.notEqual(source,await page.locator('figure img').getAttribute('src'))
      if(mobile){
        await page.locator('#card').scrollIntoViewIfNeeded()
        await capture('profile')
        await page.locator('#toggle').click()
      }
      await page.selectOption('#tier','tile')
      assert((await page.locator('#count').innerText()).includes('survey'))
      await page.selectOption('#tier','quick')
      assert((await page.locator('#results').inputValue()).startsWith('district/'))
      await page.selectOption('#tier','detailed')
      await page.selectOption('#weights','yes')
      if(await page.locator('#results').isDisabled()){
        assert((await page.locator('#card').innerText()).includes('No matching'))
      }else assert((await page.locator('#card').innerText()).includes('Yes'))
      await page.selectOption('#weights','unknown')
      assert((await page.locator('#card').innerText()).includes('Unconfirmed'))
      await page.locator('button[type=reset]').click()
      await page.fill('#query','Meridien')
      await result('scene/meridien')
      await page.locator('#map').press('ArrowRight')
      await page.locator('#in').click()
      await page.locator('#fit').click()
      await checkSize()
      await page.locator('#query').fill('Madison 50')
      await result('district/w383679710')
      await loaded()
      await checkSize()
      for(const [name,id] of [['From above','C2-madison'],['Street level','street-centro-madison'],['Façade detail','street-centro-madison-detail']]){
        const button=page.getByRole('link',{name,exact:true})
        assert.equal(await button.getAttribute('href'),'../map/#'+id)
      }
      await capture('madison')
      await page.locator('#query').fill('w1488880363')
      await result('district/w1488880363')
      await loaded()
      await checkSize()
      assert.equal(await page.getByRole('link',{name:'From above',exact:true}).getAttribute('href'),'../map/#C2-oceanveintisiete')
      await capture('ocean27')
      await page.locator('#query').fill('w146804082')
      await result('scene/princesa')
      await loaded()
      await page.locator('#card summary').click()
      assert(await page.locator('#card li').count()>=2)
      if(!mobile){
        await page.goto(base+'contributors/#scene/yoo')
        await result('scene/yoo')
        await loaded()
        await capture('close')
        await page.getByRole('link',{name:'View in 3D'}).click()
        await page.waitForURL('**/map/#credit-yoo')
        await page.waitForSelector('#city[data-ready="true"]',{timeout:100000})
        assert(/yoo/i.test(await page.locator('#status').innerText()))
        await capture('three')
      }else{
        await page.goto(base+'contributors/#district/r17586597')
        await result('district/r17586597')
        await checkSize()
      }
      await page.goto(base+'contributors/#district/w385158354')
      await result('district/w385158354')
      await loaded()
      const area=await page.locator('#card').innerText()
      assert.ok(area.includes('Area photos')&&area.includes('illustrative'))
      await checkSize()
      // Coverage comes from the pinned street survey independently of
      // the latest contributor filters. Follow a real record in both directions.
      await page.goto(base+'contributors/')
      await page.locator('a[href="./survey.html"]:visible').first().click()
      await page.waitForSelector('#card .summary')
      const study=JSON.parse(readFileSync('models/streets.json')).survey
      const counts=Object.values(study)
      assert.equal(await page.locator('#results option').count(),counts.length)
      // Check that layout and the first ResizeObserver callback leave a map,
      // including markers and coastline, on the visible canvas.
      await page.waitForFunction(()=>{
        const m=document.getElementById('map'),g=m.getContext('2d')
        const colors=new Set()
        for(let x=1;x<6;x++)for(let y=1;y<6;y++)
          colors.add(g.getImageData(m.width*x/6,m.height*y/6,1,1).data.join())
        return colors.size>=2&&!colors.has('0,0,0,255')
      })
      await capture('survey')
      if(mobile)await page.locator('#toggle').click()
      await page.selectOption('#zone','Isla Oeste')
      const west=counts.filter(s=>s.areas.includes('Isla Oeste'))
      assert.equal(await page.locator('#results option').count(),west.length)
      await page.selectOption('#floors','known')
      if(!west.some(s=>s.levels>=3))assert(await page.locator('#results').isDisabled())
      await page.locator('button[type=reset]').click()
      await page.getByRole('button',{name:'Unknown floors'}).click()
      assert.equal(await page.locator('#results option').count(),counts.filter(s=>s.levels===null).length)
      await page.selectOption('#zone','Balboa')
      await page.selectOption('#owner','no')
      const remaining=await page.locator('#results option').count()
      assert(remaining<=counts.filter(s=>s.areas.includes('Balboa')&&s.levels===null).length)
      const missing=await page.locator('#results option').evaluateAll(q=>q.map(a=>a.value))
      assert(!missing.includes('w105559827'))
      await checkSize()
      await page.goto(base+'contributors/survey.html#w894389293')
      await result('w894389293')
      assert((await page.locator('#card').innerText()).includes('Unknown floor count'))
      await checkSize()
      await capture('globalbank')
      await page.goto(base+'contributors/survey.html#w1488880363')
      await result('w1488880363')
      await page.locator('#map').press('ArrowRight')
      await page.locator('#in').click()
      await checkSize()
      await capture('island')
      await page.getByRole('link',{name:'Credits, photos and 3D'}).click()
      await result('district/w1488880363')
      await loaded()
      await page.goto(base+'contributors/survey.html#w366748213')
      await result('w366748213')
      await checkSize()
      await capture('decapolis')
      if(!mobile){
        await page.getByRole('link',{name:'View surroundings'}).click()
        await page.waitForSelector('#city[data-ready="true"]',{timeout:100000})
        assert.match(page.url(),/#block-323_-829$/)
        await capture('block')
      }
      assert.deepEqual(issues,[])
      console.log(name,'filters, history, photos, map links OK')
    }catch(error){
      console.error('Client errors',issues)
      await capture('failure')
      throw error
    }finally{await page.close()}
  }
}finally{
  await browser.close()
  if(host)await host.close()
}
