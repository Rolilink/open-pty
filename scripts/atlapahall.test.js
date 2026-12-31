// SPDX-License-Identifier: CC0-1.0
import test from 'node:test'
import assert from 'node:assert/strict'
import {read} from './credit_inventory.mjs'
import {checkCapture} from './mapillary_capture.mjs'

const {sites,photos}=read('evidence/studies/atlapahall.json')
const ledger=read('models/blocks/francisco.json').sites
const meshes={...read('public/blocks/francisco/1_-1.json'),...read('public/blocks/francisco/1_-2.json')}

test('Atlapa · four buildings keep their OSM owners, photographs and storeys',()=>{
  assert.equal(Object.keys(sites).length,4)
  assert.equal(new Set(photos.map(p=>p.captureId)).size,14)
  for(const p of photos)checkCapture(p)
  const views=read('models/block_views.json')
  for(const [key,entry] of Object.entries(sites)){
    assert.equal(views[key].owner,entry.owner)
    assert.equal(ledger[key].method,'atlapahall')
    assert.equal(ledger[key].version,entry.version)
    assert.equal(ledger[key].study.detail,'detailed')
    assert(photos.filter(p=>p.appliesTo.includes(key)&&p.verified).length>=2)
    const faces=meshes[key].faces
    assert.equal(new Set(faces.map(([, ...ids])=>ids.sort((a,b)=>a-b).join(','))).size,faces.length)
  }
  const hall=meshes.w72925454
  assert.deepEqual(hall.groups.map(g=>g.slice(0,5)),[
    ['w72925454',12.8,'levels',0,2],
    ['w1328509084',sites.w72925454.visualPeak,'levels',0,4]
  ])
  assert.equal(hall.groups[1][1],30)
  assert(hall.faces.every(([slot])=>slot!==0),'Opaque walls must not trigger synthetic window bands')
  assert(!meshes.w1328509084)
  assert.equal(meshes.w254084122.groups[0][2],'visual estimate')
  for(const id of ['w1585020223','w1585020224'])
    assert.deepEqual(meshes[id].groups[0].slice(1,3),[4,'height'])
})

// Vertical lines through the actual Blender polygons. Use the face's
// minimum vertex as a conservative lower bound on ceiling height.
function openings(mesh,coordinate){
  const vertices=mesh.vertices.map(([x,z,y])=>[...coordinate(mesh.center[0]+x/100,mesh.center[1]+z/100),y/100])
  const polys=mesh.faces.map(([, ...indices])=>indices.map(i=>vertices[i]))
  return (x,z)=>{
    let ceiling=Infinity
    for(const poly of polys){
      let inside=false
      for(let i=0,j=poly.length-1;i<poly.length;j=i++){
        const [a,b]=poly[j],[c,d]=poly[i]
        if((b>z)!==(d>z)&&x<a+(c-a)*(z-b)/(d-b))inside=!inside
      }
      if(inside)ceiling=Math.min(ceiling,...poly.map(p=>p[2]))
    }
    return ceiling
  }
}

test('Atlapa · five paths remain open beneath the toll roof',()=>{
  const k=Math.hypot(61.44,64.58)
  const lower=openings(meshes.w254084122,(x,z)=>{
    const a=x-2195.24,b=z+1903.65
    return [(61.44*a+64.58*b)/k,(64.58*a-61.44*b)/k]
  })
  // Upper bounds on the sampled local ground and roadway relative to
  // the model origin. These are visual tests, never navigation data.
  for(const [start,end,road] of [[6.4,6.4,1.48],[19.69,20.65,1.4],
    [50.9,50.9,-1.35],[61.85,63.07,-1.43],[81.48,81.48,-1.53]]){
    for(const dx of [-1.3,0,1.3])for(let j=0;j<=24;j++){
      const y=lower(start+(end-start)*j/24+dx,.36+j*.48)
      assert(Number.isFinite(y)&&y-road>4.7,[start,dx,j,y].join(','))
    }
  }
})

test('Atlapa · parking kiosks leave all ten passages open',()=>{
  for(const [key,k,a,b,c,d] of [
    ['w1585020223',84,[2259.89,-2079.82],[2271.54,-2075.86],[2339.34,-2126.68],[2327.61,-2131.21]],
    ['w1585020224',11.93,[2240.95,-2065.72],[2243.96,-2055.36],[2255.42,-2058.65],[2252.41,-2069]]
  ]){
    const lower=openings(meshes[key],(x,z)=>[x,z])
    for(let i=0;i<(k===84?9:1);i++)for(const dx of [-1,0,1])for(let j=1;j<20;j++){
      const t=(5.93+i*8.98+dx)/k,s=j/20
      const [x,z]=[0,1].map(n=>((1-t)*b[n]+t*c[n])*(1-s)+((1-t)*a[n]+t*d[n])*s)
      const h=lower(x,z)
      assert(h>=3.4&&h<=4,[key,i,j,dx,h].join(','))
    }
  }
})
