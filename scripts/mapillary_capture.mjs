// SPDX-License-Identifier: CC0-1.0
// A direct capture is a link to a reviewed frame. No CDN link or client key
// should ever be copied into the public register.
import assert from 'node:assert/strict'

export const terms='https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data'
export function checkCapture(r){
  const {url,title,creator,profile,license,licenseUrl,attribution,date,sha256,
    captureId,capturedAt,observations,panorama,reviewed,reviewWidth}=r
  assert(typeof captureId==='string'&&/^[1-9][0-9]{5,21}$/.test(captureId))
  assert.equal(url,'https://www.mapillary.com/app/?pKey='+captureId)
  assert.equal(r.verified,true)
  assert.equal(license,'CC-BY-SA-4.0')
  assert.equal(licenseUrl,'https://creativecommons.org/licenses/by-sa/4.0/')
  assert.equal(r.terms,terms)
  assert(typeof creator==='string'&&/^[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}$/.test(creator))
  assert.equal(profile,'https://www.mapillary.com/app/user/'+creator)
  assert(typeof panorama==='boolean'&&[1024,2048].includes(reviewWidth))
  assert(Number.isSafeInteger(capturedAt)&&capturedAt>0)
  assert.equal(date,new Date(capturedAt).toISOString().slice(0,10))
  assert.equal(new Date(reviewed).toISOString().slice(0,10),reviewed)
  assert(reviewed>=date&&typeof sha256==='string'&&/^[a-f0-9]{64}$/.test(sha256))
  assert.equal(title,'Mapillary '+captureId)
  assert(attribution.includes(creator)&&attribution.includes('CC BY-SA 4.0'))
  assert(typeof observations==='string'&&observations.trim().length>15)
  assert(!('sha1' in r||'thumbnail' in r))
  const plain={...r}
  for(const k of ['profile','terms','url','licenseUrl'])delete plain[k]
  assert(!/https?:|fbcdn\.|access_token|MLY[|]/i.test(JSON.stringify(plain)))
}
