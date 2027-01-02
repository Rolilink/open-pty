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
const zones=JSON.parse(readFileSync('zones/areas.json'))
const feature=JSON.parse(readFileSync('site/city-film.json'))
const cameras=zones.flatMap(z=>z.places.filter(p=>p.preview))
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
  for(const mobile of [false,true]){
    const name=(online?'public-':'local-')+(mobile?'phone':'desktop')
    const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1440,height:960},
      reducedMotion:'reduce',hasTouch:mobile,isMobile:mobile})
    const failures=[],files=[]
    page.on('pageerror',e=>failures.push(e.message.slice(0,180)))
    page.on('response',res=>{
      if(!res.url().startsWith(base)||res.status()>=400)failures.push([res.status(),res.url().slice(0,122)])
      files.push(res.url().slice(base.length))
    })
    // Keep smoke tests offline and exercise the fallback for an unavailable attachment.
    const film='https://github.com/user-attachments/assets/58aec13a-def5-4bd5-ba48-b9ed34eaa19c'
    let filmRequests=0
    await page.route(film,route=>{filmRequests++;return route.abort()})
    await page.goto(base,{waitUntil:'load',timeout:70000})
    await page.waitForFunction(()=>document.querySelector('#image')?.naturalWidth>300)
    await page.screenshot({path:'.cache/'+name+'.jpg',type:'jpeg',quality:91,fullPage:mobile})
    assert.deepEqual(failures,[])
    assert(!files.some(p=>p.startsWith('map/')||p.endsWith('.mp4')))
    assert.equal(await page.locator('.routes a').first().getAttribute('data-id'),feature.id)
    assert.equal(await page.locator('.routes a[aria-current=true]').getAttribute('data-id'),feature.id)
    assert.equal(await page.locator('#title').innerText(),feature.short.title)
    assert.equal(await page.locator('#image').getAttribute('alt'),feature.alt)
    assert.equal(await page.locator('#enter').getAttribute('href'),'./map/#'+feature.short.camera)
    assert.equal(await page.locator('header .watch').getAttribute('href'),'#film')
    assert.equal(await page.locator('#tour').getAttribute('href'),'#film')
    await page.locator('#tour').click()
    await page.locator('dialog[open]').waitFor()
    assert.equal(await page.locator('video').getAttribute('src'),'./media/open-pty.mp4')
    assert.equal(await page.locator('#film-title').textContent(),feature.title+' · 1:56')
    const chapterButtons=page.locator('#chapters button')
    assert.equal(await chapterButtons.count(),5)
    const player=page.locator('video')
    await player.evaluate(async v=>{v.muted=true;await v.play();v.pause()})
    for(const [i,seconds] of [0,18,38,78,96].entries()){
      await chapterButtons.nth(i).click()
      await page.waitForFunction(t=>{
        const v=document.querySelector('video')
        return !v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-t)<1.5
      },seconds)
      assert.equal(await chapterButtons.nth(i).getAttribute('aria-current'),'true')
    }
    await page.locator('#alternate').click()
    await page.waitForFunction(()=>document.querySelector('video').getAttribute('src')==='./media/plaza-de-francia.mp4')
    assert.equal(page.url(),base+'#plaza-film')
    assert(await page.locator('#chapters').isHidden())
    assert.equal(await page.locator('#download').getAttribute('href'),'./media/plaza-de-francia.mp4')
    assert.equal(await page.locator('#alternate').getAttribute('href'),'#film')
    await page.locator('#alternate').click()
    await page.locator('#chapters').waitFor()
    await page.keyboard.press('Escape')
    assert.equal(page.url(),base+'#show-'+feature.id)
    const bridge=page.locator('#bridge-watch')
    await bridge.scrollIntoViewIfNeeded()
    await bridge.locator('img').evaluate(img=>img.decode())
    assert.equal(filmRequests,0)
    assert.equal(await bridge.getAttribute('href'),'#bridge-film')
    assert.equal(await bridge.getAttribute('data-film'),film)
    await bridge.click()
    await page.locator('dialog[open]').waitFor()
    await page.locator('video').evaluate(v=>v.play().catch(()=>{}))
    await page.locator('#film-error').waitFor({state:'visible'})
    assert(filmRequests>0)
    assert(await page.locator('#chapters').isHidden())
    assert(await page.locator('#alternate').isHidden())
    assert.equal(await page.locator('#download').getAttribute('href'),'https://github.com/Rolilink/open-pty/pull/532#issuecomment-8272757715')
    assert.equal(await page.locator('#download').getAttribute('download'),null)
    assert.equal(await page.locator('#transcript').getAttribute('href'),base+'map/#Z2-arch')
    await page.keyboard.press('Escape')
    assert.equal(await page.locator('video').getAttribute('src'),null)
    assert.equal(page.url(),base+'#bridge')
    assert.equal(await page.locator('.routes a').count(),cameras.length)
    for(const p of cameras){
      guard()
      await page.locator('[data-id="'+p.id+'"]').click()
      assert.equal(await page.locator('#title').textContent(),p.preview)
      assert.equal(await page.locator('#enter').getAttribute('href'),'./map/#'+p.camera)
      const zone=zones.find(z=>z.places.some(place=>place.id===p.id))
      assert.equal(await page.locator('#tour').getAttribute('href'),p.id===feature.id?'#film':'#tour-'+zone.slug)
      await page.locator('#image').evaluate(img=>img.decode())
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
    }
    for(const z of zones){
      await page.selectOption('#area',z.slug)
      assert.deepEqual(await page.locator('.issue').evaluateAll(ns=>ns.map(a=>+a.href.split('/').pop())),z.places.flatMap(p=>p.districts))
      assert.equal(await page.locator('#epic').getAttribute('href'),'https://github.com/Rolilink/open-pty/issues/'+z.epic)
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
    }
    const shots=mobile?['film','plaza-film']:['film','plaza-film',...zones.filter(z=>z.details.length).map(z=>'tour-'+z.slug)]
    for(const hash of shots){
      await page.goto(base+'#'+hash)
      const v=page.locator('video')
      await v.waitFor({state:'visible'})
      assert(await page.locator('#film-error').isHidden())
      assert.equal(await page.locator('#download').getAttribute('download'),'')
      const duration=await v.evaluate(async video=>{
        video.muted=true
        await video.play()
        return video.duration
      })
      assert(Math.abs(duration-(hash==='film'?feature.seconds:hash==='plaza-film'?feature.short.seconds:zones.find(z=>'tour-'+z.slug===hash).details.length*3))<.1)
      await page.waitForFunction(()=>document.querySelector('video').currentTime>.16)
      await page.keyboard.press('Escape')
      assert.equal(await page.locator('dialog[open]').count(),0)
    }
    await page.locator('[data-id="C1"]').click()
    console.log(name,cameras.length,'views, six epics and 37 corregimientos,',shots.length,'videos, no preloaded video or 3D')
    const siteRequests=files.length
    await page.locator('#enter').click()
    await page.waitForURL('**/map/#sky-balboa')
    await page.waitForSelector('#city[data-ready="true"]',{timeout:100000})
    const status=await page.locator('#status').textContent()
    assert(status.includes('Blender scenes')&&!status.includes('Simplified'),status)
    const first=await page.evaluate(()=>({
      tiles:JSON.parse(document.querySelector('#city').dataset.stats).tiles,
      bytes:performance.getEntriesByType('resource').reduce((n,r)=>n+r.encodedBodySize,0),
      width:innerWidth}))
    const firstFiles=files.slice(siteRequests)
    assert(first.tiles>0&&first.tiles<100)
    assert.equal(await page.locator('#load-hint').isVisible(),false)
    await page.screenshot({path:'.cache/'+name+'-3d.jpg',type:'jpeg',quality:90})
    const start=files.length
    for(const hash of ['street-yoo','sky-costa']){
      await page.goto(base+'map/#'+hash)
      await page.waitForSelector('#city[data-ready="true"]',{timeout:100000})
      const label=await page.locator('#status').textContent()
      assert(label.includes('Blender scenes')&&!label.includes('Simplified'),label)
    }
    console.log(name,first,firstFiles.length,'initial files,',files.length-start,'on demand',
      files.filter(f=>f.endsWith('.glb.gz')).length,'compressed meshes')
    assert(files.length>start&&files.slice(start).some(p=>p.startsWith('map/city/')))
    // Centenario woodland belongs to a remote tile. Confirm the packaged
    // route, successful body and on-demand load in both layout sizes.
    const bank='map/riberas/-7_-4.json'
    assert(!firstFiles.includes(bank))
    const response=page.waitForResponse(r=>r.url()===base+bank,{timeout:60000})
    await page.goto(base+'map/#Z4-centenariotorres')
    const trees=await response
    assert.equal(trees.status(),200)
    assert.deepEqual(await trees.json(),JSON.parse(readFileSync('public/riberas/-7_-4.json')))
    await page.waitForSelector('#city[data-ready="true"]',{timeout:100000})
    if(!mobile) {
      const elevated=()=>Number(document.querySelector('#city').dataset.focusElevation)
      await page.waitForFunction(()=>document.querySelector('#city').dataset.focusElevation==='115.000')
      const drag=async(button,end)=>{
        await page.mouse.move(720,480)
        await page.mouse.down({button})
        await page.mouse.move(end,480,{steps:8})
        await page.mouse.up({button})
        await page.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(true)))))
      }
      await drag('right',799)
      assert.equal(await page.evaluate(elevated),115,'rotation holds the elevated pivot')
      await drag('left',662)
      assert.notEqual(await page.evaluate(elevated),115,'pan resumes terrain following')
    }
    assert.deepEqual(failures,[])
    await page.locator('.brand').click()
    await page.waitForURL(base)
    await page.close()
  }
}finally{await browser.close();await host?.close()}
console.log('ATLAS_OK')
