// SPDX-License-Identifier: MIT
// Run after a production build. Simulate a lost tile on loopback only.
import assert from 'node:assert/strict'
import {chromium} from 'playwright-core'
import {setTimeout as wait} from 'node:timers/promises'
import {existsSync} from 'node:fs'
const base=new URL(process.env.PTY_URL||'http://127.0.0.1:4178/')
assert(base.protocol==='http:'&&base.hostname==='127.0.0.1'&&!base.username&&!base.password)
function guard(){
  if(existsSync('.cache/PAUSE')||process.env.OPEN_PTY_PAUSE&&existsSync(process.env.OPEN_PTY_PAUSE))
    throw Error('Paused')
}
guard()
const browser=await chromium.launch({
    channel: 'chrome', timeout: 15000,
    args: [
      '--enable-unsafe-swiftshader', '--enable-precise-memory-info',
      '--disable-background-networking', '--disable-component-update', '--disable-sync',
      '--disable-domain-reliability', '--disable-quic', '--no-pings', '--no-first-run',
      '--force-webrtc-ip-handling-policy=disable_non_proxied_udp',
      '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost, EXCLUDE [::1]',
      // Keep Chrome background requests and redirects behind a loopback-only proxy endpoint.
      '--proxy-server=http://127.0.0.1:1', '--proxy-bypass-list=127.0.0.1;[::1];localhost',
    ],
  })
try {
  const ctx=await browser.newContext({viewport:{width:1100,height:680},
    serviceWorkers:'block',reducedMotion:'reduce'})
  const errors=[]
  let broken,hits=0
  await ctx.route('**/*',async r=>{
    const url=new URL(r.request().url())
    if(url.origin!==base.origin)return r.abort()
    if(/\/city\/-?\d+_-?\d+\.json$/.test(url.pathname)) {
      broken??=url.pathname
      if(url.pathname===broken&&++hits===1)
        return r.fulfill({status:503,contentType:'text/plain',body:'Intentional test failure'})
    }
    return r.continue()
  })
  const page=await ctx.newPage()
  page.on('pageerror',e=>errors.push(e.message))
  page.on('response',r=>{
    if(r.status()>=400&&new URL(r.url()).pathname!==broken)errors.push(r.status())
  })
  await page.goto(base.href+'#H1-control',{waitUntil:'domcontentloaded'})
  await page.waitForFunction(()=>document.querySelector('#status')?.textContent.includes('unavailable'))
  assert.equal(hits,1)
  const city=page.locator('#city')
  assert.equal(await city.getAttribute('data-ready'),'false')
  const ready=()=>page.waitForFunction(()=>document.querySelector('#city')?.dataset.ready==='true')
  async function visit(id){
    guard()
    const scans=JSON.parse(await city.getAttribute('data-stats')).scans
    await page.evaluate(k=>{location.hash=k},id)
    await page.waitForFunction(n=>JSON.parse(document.querySelector('#city').dataset.stats).scans>n,scans)
    await ready()
  }
  await visit('Z4-gamboa')
  assert.equal(hits,1)
  await visit('H1-control')
  assert.equal(hits,2)
  await page.emulateMedia({reducedMotion:'no-preference'})
  await page.evaluate(()=>{location.hash='S2-ridge'})
  await page.waitForFunction(()=>document.querySelector('#city')?.dataset.ready==='false')
  await wait(100)
  await page.mouse.move(550,340)
  await page.mouse.down({button:'right'})
  await page.mouse.up({button:'right'})
  await ready()
  assert.deepEqual(errors,[])
  console.log('A missing tile clears on departure and reloads on return. The interrupted flight settled.')
} finally {
  await browser.close()
}
