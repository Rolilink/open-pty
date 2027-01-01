// SPDX-License-Identifier: MIT
// Profile an already served production build from the repository root.
// PTY_URL=http://127.0.0.1:4178/ node scripts/route_profile.mjs --label baseline --device desktop
// node scripts/route_profile.mjs --label phone-long --device phone --long
// node scripts/route_profile.mjs --label centenario-hill --hill
// Choose a new label each time. Report in .cache/<label>.json. Phone emulates viewport, DPR and touch on local Chrome.
// Request routing disables Chrome's HTTP cache. The same page keeps app caches through the return.
// Frame intervals measure rAF cadence. A stats mutation marks a CPU-side renderer submission.
import { lstatSync } from 'node:fs'
import { mkdir, writeFile } from 'node:fs/promises'
import { arch, cpus, platform } from 'node:os'
import { parseArgs } from 'node:util'

const pauseMarkers = [
  '.cache/PAUSE', process.env.OPEN_PTY_PAUSE,
].filter(Boolean)
const pauseMarker = () => pauseMarkers.find(path => lstatSync(path, { throwIfNoEntry: false }))
const stopLimitMs = 32000
const longFrameMs = 50
const quietMs = 400

// Released centenario.json east trace, Vía Centenario w425616182. The modeled
// roadway rises 50.86 to 54.86 m. The target crosses x = -6000 m at chainage
// 18520.33 m, from cell -4_-4 into -3_-4. Rewind the same trace with its
// eastbound road camera facing forward, so both legs use the same edge.
const hillReplay = { lowM: 18480, highM: 18570, edgeM: 18520.33, stepM: 2, intervalMs: 67 }

function installSampler({ start, stopLimitMs, quietMs, longFrameMs }) {
  const hill = start.chainageM != null
  const now = () => performance.now()
  const heap = () => performance.memory?.usedJSHeapSize ?? null
  const peak = (left, right) => right == null ? left : Math.max(left ?? right, right)
  const numeric = value => Number.isFinite(value) ? value : null
  const round = value => Math.round(value * 100) / 100
  function summary(samples) {
    if (!samples.length) return null
    samples.sort((a, b) => a - b)
    const middle = Math.floor(samples.length / 2)
    return {
      median: round((samples[middle] + samples[Math.floor((samples.length - 1) / 2)]) / 2),
      p95: round(samples[Math.ceil(samples.length * .95) - 1]),
      max: round(samples.at(-1)),
    }
  }

  let peakHeap = heap()
  let current
  const driveHash = metres => '#drive-' + metres
  const atDrivePosition = metres => location.hash === driveHash(metres) &&
    document.body?.classList.contains('travelling') &&
    document.querySelector('#direction')?.value === 'east' &&
    document.querySelector('#distance')?.value === String(metres)
  function begin(stop, started = now()) {
    const motion = stop.motion
    current = {
      stop, started, previousFrame: null, frames: 0, intervals: [], submissions: 0,
      firstRender: null, firstNonempty: null, firstUsable: null, usable: null, readySince: null,
      snapshot: null, minEye: null, calls: [], triangles: [], peakHeap: heap(), reversing: !!stop.reverse,
      minTiles: null, updateMs: [], submitMs: [], previousSubmission: null, submissionGaps: [],
      motion: motion ? {
        confirmed: motion.fromM, pending: null, nextAt: started, steps: 0,
        progress: [{ atMs: 0, chainageM: motion.fromM, travelledM: 0 }],
      } : null,
    }
  }
  begin(start, 0) // Navigation time origin, including document and module loading.

  new MutationObserver(records => {
    if (!current) return
    const canvas = records.find(record => record.target.id === 'city')?.target
    if (!canvas) return
    const { stats, ready, levels, eyeAboveGround } = canvas.dataset
    let data
    try { data = JSON.parse(stats) } catch { return }
    if (!data || typeof data !== 'object') return
    const stamp = now()
    const eye = eyeAboveGround?.trim() ? numeric(Number(eyeAboveGround)) : null
    const calls = numeric(data.calls)
    const triangles = numeric(data.triangles)
    const tiles = numeric(data.tiles)
    const residency = {}
    for (const key of ['detail', 'inactive', 'inFlight']) {
      const value = numeric(data.residency?.[key])
      if (value !== null) residency[key] = value
    }
    const diagnostics = {}
    for (const key of ['geometries', 'textures', 'scans', 'built', 'discarded', 'bytesSaved', 'distanceM']) {
      const value = numeric(data[key])
      if (value !== null) diagnostics[key] = value
    }
    if (Object.keys(residency).length) diagnostics.residency = residency
    current.snapshot = {
      ready: ready == null ? null : ready === 'true',
      levels: levels == null ? null : levels ? levels.split(',') : [],
      eyeAboveGroundM: eye, calls, triangles, tiles, diagnostics,
    }
    current.submissions += records.filter(record => record.target === canvas).length
    current.firstRender ??= stamp
    if (hill) {
      if (tiles !== null) current.minTiles = Math.min(current.minTiles ?? tiles, tiles)
      if (numeric(data.updateMs) !== null) current.updateMs.push(data.updateMs)
      if (numeric(data.submitMs) !== null) current.submitMs.push(data.submitMs)
      if (current.motion && current.previousSubmission !== null) {
        current.submissionGaps.push(stamp - current.previousSubmission)
      }
      current.previousSubmission = stamp
    }
    const motion = current.motion
    if (motion?.pending != null && atDrivePosition(motion.pending)) {
      const { fromM, toM, edgeM } = current.stop.motion
      const crossed = (motion.confirmed < edgeM) !== (motion.pending < edgeM)
      motion.confirmed = motion.pending
      motion.pending = null
      motion.steps++
      if (crossed || motion.steps === 1 || motion.steps % 10 === 0 || motion.confirmed === toM) {
        motion.progress.push({
          atMs: round(stamp - current.started), chainageM: motion.confirmed,
          travelledM: Math.abs(motion.confirmed - fromM), crossedEdge: crossed,
        })
      }
    }
    if (eye !== null) current.minEye = Math.min(current.minEye ?? eye, eye)
    if (calls !== null) current.calls.push(calls)
    if (triangles !== null) current.triangles.push(triangles)
    const nonempty = calls > 0 && triangles > 0 && (tiles === null || tiles > 0)
    if (nonempty) current.firstNonempty ??= stamp
    const atStop = current.stop.chainageM == null || atDrivePosition(current.stop.chainageM)
    if (atStop && nonempty && ready === 'true' && !(residency.inFlight > 0)) current.readySince ??= stamp
    else {
      current.readySince = null
      current.usable = null
    }
  }).observe(document, { subtree: true, attributes: true, attributeFilter: ['data-stats'] })

  function frame(stamp) {
    requestAnimationFrame(frame)
    const used = heap()
    peakHeap = peak(peakHeap, used)
    if (!current) return
    const phase = current
    phase.peakHeap = peak(phase.peakHeap, used)
    phase.frames++
    if (phase.previousFrame !== null) phase.intervals.push(stamp - phase.previousFrame)
    phase.previousFrame = stamp
    const time = now()
    const motion = phase.motion
    if (!motion && !phase.reversing && phase.readySince !== null && time - phase.readySince >= quietMs) {
      phase.usable ??= time
      phase.firstUsable ??= time
    }
    const settled = phase.usable !== null && time - phase.usable >= phase.stop.dwellMs
    const reached = motion && motion.confirmed === phase.stop.motion.toM
    if (!settled && !reached && time - phase.started < (phase.stop.limitMs ?? stopLimitMs)) {
      if (motion && motion.pending === null && time >= motion.nextAt) {
        const { toM, stepM, intervalMs } = phase.stop.motion
        const remaining = toM - motion.confirmed
        motion.pending = motion.confirmed + Math.sign(remaining) * Math.min(stepM, Math.abs(remaining))
        motion.nextAt = time + intervalMs
        // Slider previews suppress streaming scans. Drive hashes use normal
        // streaming and replace the bookmark without adding history entries.
        // Wait for the viewer's next matching submission before advancing.
        location.replace(driveHash(motion.pending))
      }
      return
    }

    const offset = value => value === null ? null : round(value - phase.started)
    current = null
    phase.resolve({
      ...phase.stop, settled, wallMs: offset(time), firstRenderMs: offset(phase.firstRender),
      firstNonemptyMs: offset(phase.firstNonempty), firstUsableMs: offset(phase.firstUsable),
      animationFrames: phase.frames, submissions: phase.submissions,
      ...(motion ? {
        reached, confirmedSteps: motion.steps, progress: motion.progress,
        motionFrameIntervalsMs: phase.intervals.map(round),
        submissionGapsMs: summary(phase.submissionGaps),
        longSubmissionGaps: phase.submissionGaps.filter(gap => gap >= phase.stop.motion.intervalMs + longFrameMs).length,
      } : {}),
      frameIntervalsMs: summary(phase.intervals),
      longFrames: phase.intervals.filter(interval => interval >= longFrameMs).length,
      minEyeAboveGroundM: phase.minEye, calls: summary(phase.calls), triangles: summary(phase.triangles),
      ...(hill ? {
        minResidentTiles: phase.minTiles, updateMs: summary(phase.updateMs), submitMs: summary(phase.submitMs),
      } : {}),
      peakJsHeapBytes: phase.peakHeap, endJsHeapBytes: used, snapshot: phase.snapshot,
    })
  }
  requestAnimationFrame(frame)
  const wait = () => new Promise(resolve => { current.resolve = resolve })
  const startup = wait()
  window.ptyRouteProfile = {
    startup,
    heapPeak: () => peakHeap,
    step(stop) {
      const picker = document.querySelector('#areas')
      if (stop.view && !Array.from(picker?.options ?? []).some(option => option.value === stop.view)) {
        throw new Error('Camera unavailable: ' + stop.view)
      }
      begin(stop)
      this.result = wait()
      if (stop.hash) location.hash = stop.hash
      if (stop.view) {
        picker.value = stop.view
        picker.dispatchEvent(new Event('change', { bubbles: true }))
      }
      if (stop.zoom) document.querySelector(stop.zoom).click()
      // At an already reached endpoint, commit the distance control to ask
      // the viewer for a fresh scan and submission to start the dwell.
      if (stop.chainageM != null && !stop.hash) {
        document.querySelector('#distance').dispatchEvent(new Event('change', { bubbles: true }))
      }
      return this.result
    },
    finishReversal() {
      if (current) {
        current.reversing = false
        if (current.readySince !== null) current.readySince = now()
      }
      return this.result
    },
  }
}

async function profile() {
  const paused = pauseMarker()
  if (paused) return console.log('Paused at ' + paused)
  const { values } = parseArgs({ options: {
    label: { type: 'string' }, device: { type: 'string', default: 'desktop' }, long: { type: 'boolean' },
    hill: { type: 'boolean' },
  } })
  const { label, device, long = false, hill = false } = values
  if (long && hill) throw new Error('--hill and --long are mutually exclusive.')
  if (!label || !/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(label)) {
    throw new Error('Use --label with 1–64 letters, digits, underscores or hyphens, starting with a letter or digit.')
  }
  if (!['desktop', 'phone'].includes(device)) throw new Error('--device must be desktop or phone.')
  let base
  try { base = new URL(process.env.PTY_URL ?? 'http://127.0.0.1:4178/') } catch {}
  if (!base || !['http:', 'https:'].includes(base.protocol) ||
      !['127.0.0.1', '[::1]', 'localhost'].includes(base.hostname) ||
      base.username || base.password || base.hash || base.search) {
    throw new Error('PTY_URL must be an HTTP(S) loopback URL with no credentials or fragment.')
  }
  if (lstatSync('.cache/'+label+'.json', {throwIfNoEntry:false})) {
    throw new Error('Choose a new label to preserve the existing run.')
  }
  const phone = device === 'phone'
  const viewport = phone ? { width: 390, height: 844 } : { width: 1280, height: 800 }
  const deviceScaleFactor = phone ? 2 : 1
  const { lowM, highM, edgeM, stepM, intervalMs } = hillReplay
  const start = hill
    ? { name: 'Cold start at lower Centenario', hash: 'drive-' + lowM, chainageM: lowM, dwellMs: 1000, limitMs: 14000 }
    : { name: 'Cold start at Casco', hash: 'H1-control', dwellMs: 600 }
  const motion = (name, fromM, toM) => ({ name, motion: { fromM, toM, edgeM, stepM, intervalMs }, limitMs: 8500 })
  const route = hill ? [
    motion('Climb Centenario', lowM, highM),
    { name: 'Settle at upper Centenario', chainageM: highM, dwellMs: 1000, limitMs: 6000 },
    motion('Rewind Centenario', highM, lowM),
    { name: 'Settle after return', chainageM: lowM, dwellMs: 2000, limitMs: 6000 },
  ] : [
    { name: 'Samaria ridge', view: 'S2-ridge' },
    { name: 'Samaria hillside steps', view: 'S2-climb' },
    { name: 'Pull back from the stairs', zoom: '#minus' },
    { name: 'Pan de Azúcar upper crossing', view: 'S3-steps' },
    { name: 'Pan de Azúcar below the crossing', view: 'S3-below' },
    { name: 'Reverse the camera', reverse: true },
    { name: 'Coco del Mar street', view: 'street-coco' },
    { name: 'Costa del Este entrance', view: 'street-centro-matisse-detail' },
    ...(long ? [
      { name: 'Calidonia covered crossing', view: 'C2-concordia-deck' },
      { name: 'San Miguelito footbridge', view: 'street-centro-puentemiguelito' },
      { name: 'Miraflores viewing decks', view: 'Z3-gallery' },
    ] : []),
    { name: 'Centenario east approach', hash: 'drive-east-back' },
    { name: 'Centenario Canal deck', hash: 'drive-bridge-back' },
    { name: 'Centenario west approach', hash: 'drive-west-back' },
    { name: 'Return to Casco', view: start.hash, dwellMs: 2000 },
  ].map(stop => ({ dwellMs: 600, ...stop }))

  const { chromium } = await import('playwright-core')
  const launchStarted = performance.now()
  const browser = await chromium.launch({
    channel: 'chrome', timeout: hill ? 10000 : 15000,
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
  const byOrigin = Object.create(null)
  const originCounts = origin => byOrigin[origin] ??= { requests: 0, finished: 0, failed: 0, httpErrors: 0, blocked: 0 }
  const failedAssets = []
  const stops = []
  let pageErrors = 0
  let peakJsHeapBytes = null
  let failure = null
  let stage = 'browser setup'
  let tick
  const began = hill ? launchStarted : performance.now()
  const limitMs = hill ? 42000 : stopLimitMs * (route.length + 1) + 20000
  const wall = () => Math.round(performance.now() - began)

  try {
    await Promise.race([
      new Promise((_, reject) => {
        tick = setInterval(() => {
          if (pauseMarker() || wall() > limitMs) reject(new Error('Run interrupted'))
        }, 250)
      }),
      (async () => {
        const context = await browser.newContext({ viewport, isMobile: phone, hasTouch: phone,
          deviceScaleFactor, reducedMotion: 'no-preference', serviceWorkers: 'block' })
        await context.route('**/*', async requestRoute => {
          const { origin } = new URL(requestRoute.request().url())
          if (origin === base.origin) return requestRoute.continue()
          originCounts(origin).blocked++
          return requestRoute.abort('blockedbyclient')
        })
        await context.routeWebSocket('**/*', socket => {
          const counts = originCounts(new URL(socket.url()).origin)
          counts.requests++
          counts.blocked++
          counts.failed++
          return socket.close()
        })
        context.on('request', request => originCounts(new URL(request.url()).origin).requests++)
        context.on('requestfinished', request => originCounts(new URL(request.url()).origin).finished++)
        function recordFailure(request, reason) {
          const { origin, pathname } = new URL(request.url())
          failedAssets.push({ origin, path: origin === base.origin ? pathname : null, type: request.resourceType(), reason })
        }
        context.on('requestfailed', request => {
          originCounts(new URL(request.url()).origin).failed++
          recordFailure(request, request.failure()?.errorText ?? 'request failed')
        })
        context.on('response', response => {
          if (response.status() < 400) return
          originCounts(new URL(response.url()).origin).httpErrors++
          recordFailure(response.request(), response.status())
        })

        const page = await context.newPage()
        page.setDefaultTimeout(5000)
        page.on('pageerror', () => pageErrors++)
        await page.addInitScript(installSampler, { start, stopLimitMs, quietMs, longFrameMs })

        stage = start.name
        const navigation = new URL(base)
        navigation.hash = start.hash
        const navigationStarted = wall()
        await page.goto(navigation.href, { waitUntil: 'commit', timeout: start.limitMs ?? stopLimitMs })
        const cold = await page.evaluate(() => window.ptyRouteProfile.startup)
        stops.push({ ...cold, measuredThroughMs: wall() - navigationStarted })

        for (const stop of route) {
          if (pauseMarker()) return
          const previous = stops.at(-1)
          if (hill && !(previous.settled || previous.reached)) {
            failure = 'Hill phase did not finish at ' + previous.name
            break
          }
          stage = stop.name
          const started = wall() - navigationStarted
          if (stop.reverse) {
            await page.evaluate(step => {
              void window.ptyRouteProfile.step(step)
            }, stop)
            // OrbitControls maps a horizontal drag of one canvas height to 360°.
            const dx = viewport.height / 4
            const left = (viewport.width - dx) / 2
            const y = viewport.height / 2
            for (let swipe = 0; swipe < 2; swipe++) {
              await page.mouse.move(left, y)
              await page.mouse.down({ button: 'right' })
              await page.mouse.move(left + dx, y, { steps: 8 })
              await page.mouse.up({ button: 'right' })
            }
          }
          const row = await page.evaluate(step => step.reverse
            ? window.ptyRouteProfile.finishReversal()
            : window.ptyRouteProfile.step(step), stop)
          stops.push({ ...row, startedAtMs: started, measuredThroughMs: wall() - navigationStarted })
          if (stop.zoom) {
            const from = previous.snapshot?.diagnostics?.distanceM
            const to = row.snapshot?.diagnostics?.distanceM
            // Earlier releases did not report the camera radius.
            if (Number.isFinite(from) && !(to > from + 1)) {
              failure = 'No zoom displacement at ' + stage
              break
            }
          }
        }
        peakJsHeapBytes = await page.evaluate(() => window.ptyRouteProfile.heapPeak())
      })(),
    ])
  } catch (error) {
    failure = error.message.startsWith('page.evaluate: Error: Camera unavailable:')
      ? error.message.split('\n')[0] : 'Interrupted or failed at ' + stage
  } finally {
    clearInterval(tick)
    const end = stops.at(-1)
    const returned = end?.settled && (hill ? end.chainageM === lowM : end.view === start.hash)
    const report = {
      label, url: base.origin + base.pathname, device, viewport, deviceScaleFactor, long,
      ...(hill ? { hill: hillReplay, measurementNotes: {
        progress: 'Viewer distance control read back with a matching render submission. Cell crossing is inferred from the released route target, not measured at the camera eye.',
        tiles: 'Resident scene tile count is a coverage proxy. Per-frame frustum-visible tiles are unavailable.',
        clearance: 'Viewer eye height relative to sampled modeled ground.',
        frames: 'rAF cadence includes waypoint wait time. Long frames are at least 50 ms. Long submission gaps are at least replay interval plus 50 ms.',
        submissions: 'CPU-side stats mutations. submitMs includes tile update and renderer submission, with no GPU completion or presentation timing.',
      } } : {}),
      chrome: browser.version(), host: { platform: platform(), arch: arch(), cpu: cpus()[0]?.model },
      wallMs: wall(), limits: { stopLimitMs, limitMs, quietMs, longFrameMs },
      complete: stops.length === route.length + 1 && stops.every(stop => stop.motion ? stop.reached : stop.settled) && !failure,
      failure, stops, byOrigin, failedAssets, pageErrors, httpCache: 'disabled by request routing',
      jsHeap: {
        peakBytes: peakJsHeapBytes,
        endAfterReturnBytes: returned ? end.endJsHeapBytes : null,
        scope: 'Sampled Chrome JavaScript heap. No total process or GPU memory measurement.',
      },
    }
    await browser.close()
    if (pauseMarker()) return console.log('Paused')
    await mkdir('.cache', { recursive: true })
    const output = '.cache/' + label + '.json'
    await writeFile(output, JSON.stringify(report, null, 2) + '\n', { flag: 'wx' })
    console.log(output)
    if (!report.complete || report.pageErrors || report.failedAssets.length) process.exitCode = 1
  }
}

await profile().catch(error => {
  console.error(String(error.message).split('\n')[0])
  process.exitCode = 1
})
