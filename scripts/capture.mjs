import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
import { mkdir } from 'node:fs/promises'

await mkdir('.cache/preview',{recursive:true})
const browser = await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try {
  for(const mobile of [false,true]) {
    const viewport = mobile ? {width:390,height:844}:{width:1440,height:900}
    const page = await browser.newPage({viewport,isMobile:mobile,hasTouch:mobile})
    const errors = []
    page.on('pageerror',e=>{errors.push(e.message); console.error(e.message)})
    page.on('console',msg=>{if(msg.type()==='error') {errors.push(msg.text()); console.error(msg.text())}})
    await page.goto(process.env.PTY_URL || 'http://127.0.0.1:5178')
    const ready = ()=>page.waitForSelector('canvas[data-ready=true]',{timeout:45000})
    const buttons = page.locator('nav button')
    await ready()
    for (let i=0;i<await buttons.count();i++) {
      if (i) {
        if(mobile) await page.selectOption('#places',String(i))
        else await buttons.nth(i).click()
        await ready()
      }
      assert.equal(await buttons.nth(i).getAttribute('aria-pressed'),'true')
      if(i===2) {
        const angle = await page.locator('#north svg').evaluate(svg=>({b:new DOMMatrix(getComputedStyle(svg).transform).b}))
        assert.ok(angle.b > .78 && angle.b < .80,'compass bearing')
      }
      const path = '.cache/preview/'+(mobile?'mobile':'desktop')+'-'+i+'.png'
      await page.screenshot({path,timeout:45000})
      console.log(path,await page.locator('#status').textContent(),await page.locator('canvas').getAttribute('data-stats'))
      if(i===2 || i===4) {
        const point = [viewport.width/2,viewport.height*.47]
        if(mobile) await page.touchscreen.tap(...point)
        else await page.mouse.click(...point)
        await page.locator('article').waitFor({timeout:3000})
        assert.match(await page.locator('#details').textContent(),i===2?/BICSA.*267 m/:/JW Marriott.*284.4 m/)
        await page.click('article button')
      }
    }
    await page.click('#info')
    await page.getByText('Map guide',{exact:true}).waitFor()
    await page.click('article button')
    await page.click('#plus')
    await ready()
    await page.click('#north')
    await ready()
    await page.mouse.move(viewport.width*.4,viewport.height*.45)
    await page.mouse.down()
    await page.mouse.move(viewport.width*.52,viewport.height*.5,{steps:4})
    await page.mouse.up()
    await page.waitForFunction(()=>document.querySelector('#status').textContent.startsWith('Explore'))
    assert.deepEqual(errors,[])
    await page.close()
  }
} finally {
  await browser.close()
}
