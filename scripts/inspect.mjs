import {chromium} from 'playwright-core'
import {mkdir,readFile,access} from 'node:fs/promises'
import assert from 'node:assert/strict'

const directory='.cache/inspection'
await mkdir(directory,{recursive:true})
const list=JSON.parse(await readFile('inspections.json','utf8'))
const cards={
  'S1-viaduct': [.42,/San Miguelito.*Model estimate.*Estimated platform/],
  'N1-station': [.42,/Villa Zaita.*Model estimate.*Estimated platform/],
  'E2-close': [.38,/Estimated station roof.*w684874791/],
  'E2-pedregal': [.42,/15 m.*OSM height tag.*w684868244/]
}
const ids=process.argv.length>2 ? process.argv.slice(2) :
  Object.keys(list).flatMap(k=>[k,k+'-1',k+'-2'])
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try {
  for(const mobile of [false,true]) {
    const viewport=mobile ? {width:390,height:844}:{width:1280,height:800}
    const page=await browser.newPage({viewport,isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'})
    const errors=[]
    page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
    page.on('console',e=>{if(e.type()==='error') errors.push(e.text())})
    const base=process.env.PTY_URL || 'http://127.0.0.1:4178/'
    for(const id of ids) {
      if(await access('.cache/PAUSE').then(()=>true,()=>false)) break
      assert.match(id,/^[a-zA-Z0-9-]+$/)
      const path=directory+'/'+(mobile?'mobile':'desktop')+'-'+id+'.jpg'
      await page.goto(base+'#'+id)
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))
      await page.waitForSelector('canvas[data-ready=true]',{timeout:45000})
      assert.equal(await page.locator('canvas').evaluate(c=>c.clientWidth),viewport.width)
      const status=await page.locator('#status').textContent()
      assert.ok(status.includes('landmarks') && !status.includes('Explore'))
      if (id in list) assert.ok(status.startsWith(list[id].name))
      await page.screenshot({path,quality:86,type:'jpeg'})
      if(cards[id]) {
        const [ratio,expected]=cards[id]
        const point=[viewport.width/2,viewport.height*ratio]
        if(mobile) await page.touchscreen.tap(...point)
        else await page.mouse.click(...point)
        await page.locator('article').waitFor({timeout:3000})
        assert.match(await page.locator('#details').textContent(),expected)
        await page.click('article button')
      }
      console.log(path,status,await page.locator('canvas').getAttribute('data-stats'))
      assert.deepEqual(errors,[])
    }
    await page.close()
  }
} finally { await browser.close() }
