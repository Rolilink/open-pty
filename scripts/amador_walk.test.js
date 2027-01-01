// SPDX-License-Identifier: MIT
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {sceneViews,engineViews} from './street_views.mjs'
import {nativeSites,loadSite,silhouette} from '../src/native.js'
import {grade} from './display_grade.mjs'
import {surfaces} from './cinta_probes.mjs'

const bytes=p=>Uint8Array.from(readFileSync(p)).buffer
const read=f=>JSON.parse(readFileSync(f))
const survey=read('models/skyline/biojardin.plan.json')
const points=k=>survey.features['w'+k].points
const sites=nativeSites()
const allFar=read('models/far.json')
async function layers(id) {
  const m=sites.find(s=>s.id===id)
  const levels={
    near:await loadSite(m,bytes(m.url)),
    mid:silhouette(read('public/'+id+'-mid.json')),
    far:silhouette(allFar[id])
  }
  return Object.fromEntries(Object.entries(levels).map(([level,obj])=>{
    obj.position.set(m.x,m.groundM,m.z)
    obj.updateMatrixWorld(true)
    return [level,surfaces([obj])]
  }))
}
const park=await layers('biojardin')
const gallery=await layers('biomuseo')
const nearest=(hits,y)=>hits.reduce((a,b)=>Math.abs(a-y)<Math.abs(b-y)?a:b,Infinity)
function along(line,offset,step,probe){
  let chain=0
  for(let i=1;i<line.length;i++){
    const [x,z]=line[i-1],[u,v]=line[i],l=Math.hypot(u-x,v-z)
    const n=Math.ceil(l/step)
    for(let j=i>1?1:0;j<=n;j++){
      const t=j/n
      probe(x+(u-x)*t-offset*(v-z)/l,z+(v-z)*t+offset*(u-x)/l,chain+l*t)
    }
    chain+=l
  }
}

// Positions in silhouettes round to centimetres. Search within that
// rounding cell only if the exact ray fell between adjacent polygons.
function project(probe,x,z,accept){
  let y=accept(probe(x,z))
  if(Number.isFinite(y))return y
  for(const [dx,dz] of [[.006,0],[-.006,0],[0,.006],[0,-.006]]){
    y=accept(probe(x+dx,z+dz))
    if(Number.isFinite(y))return y
  }
  assert.fail('Missing walking surface near '+x+','+z)
}

for(const [level,p] of Object.entries(park)){
  test('Amador · museum landings meet real gallery floors · '+level,()=>{
    for(const [x,z] of [[-2703.51,4202.44],[-2703.044,4179.16],[-2730.56,4235.95]]){
      for(const probe of [p,gallery[level]]){
        assert(Math.abs(nearest(probe(x,z),3.1)-3.1)<.01,'Unseated stair or ramp '+x+','+z)
      }
    }
    for(const side of [-.72,0,.72]){
      along(points(608734679),side,.08,(x,z)=>{
        const deck=project(p,x,z,ys=>nearest(ys,3.1))
        assert(Math.abs(deck-3.1)<.01,'Upper path dropped at '+x+','+z)
      })
    }
  })

  test('Amador · trace ramp and two crossings at their edges and centres · '+level,()=>{
    for(const key of [608734680,863562497,373567712]){
      for(const side of [-.72,0,.72]){
        let previous=null,n=0
        along(points(key),side,.08,(x,z,chain)=>{
          // The retained two-metre promenade owns the seaward end.
          if(key===863562497&&chain<1.25)return
          if(key===373567712&&chain>9)return
          const ramp=key===608734680,g=grade(x,z)
          const y=project(p,x,z,ys=>Math.max(...ys.filter(h=>h>g+.01&&h<(ramp?3.25:g+.69))))
          if(ramp&&chain<1.2)assert(Math.abs(y-g-.35)<.015,'Toe above path')
          if(previous!==null)assert(Math.abs(y-previous)<.04,'Step on w'+key+' at '+chain+' m')
          previous=y
          n++
        })
        assert(n>100)
        if(key===608734680)assert(Math.abs(previous-3.10)<.012,'Ramp misses the landing')
      }
    }
  })
}

test('Amador · every study has its own complete engine tour',()=>{
  const views=sceneViews(),rows=engineViews()
  for(const [id,tile] of Object.entries({
    biomuseo:'-2_2',biojardin:'-2_2',amadorlocal:'-2_1',amadorpaseo:'-2_1',amadorpatio:'-2_2'
  })){
    const item=views.get(id)
    assert.equal(item.tile,tile)
    assert.equal(item.cameras[0],'Z1-'+id)
    assert(item.cameras[1].startsWith('street-amador-'))
    assert.equal(item.cameras[2],item.cameras[1]+'-detail')
    assert.deepEqual(rows.filter(v=>v.cameras[0]===item.cameras[0]),[item])
  }
})

test('Amador · crossing joins the original promenade without deleting its tile',()=>{
  const key=495813261
  assert(!sites.some(m=>m.suppressedRoads?.includes(key)))
  const [,width,bridge,line]=read('public/city/-2_2.json').roads.find(r=>r[0]===key)
  assert.equal(width,2)
  assert(!bridge)
  const [x,z]=points(863562497)[0]
  let closest=Infinity
  along(line,0,.08,(u,v)=>{closest=Math.min(closest,Math.hypot(u-x,v-z))})
  assert(closest<width/2,'Shore end '+closest+' m from promenade')
})

const patio=await layers('amadorpatio')
for(const [level,p] of Object.entries(patio)){
  test('Amador · provisionally modeled garden doors meet the approach · '+level,()=>{
    for(const [walk,apron,door] of [
      [[-2801.620,4166.240],[-2804.370,4165.993],[-2805.598,4165.883]],
      [[-2814.900,4159.220],[-2813.253,4160.698],[-2812.655,4161.235]]
    ]){
      for(const side of [-.45,0,.45]){
        let last=null
        along([walk,apron,door],side,.05,(x,z,d)=>{
          // The planted garden surface passes under the new slab. Use the
          // exposed top beneath the canopy, including either side of the joint.
          const y=project((x,z)=>[...p(x,z),...park[level](x,z)],x,z,
            hits=>Math.max(...hits.filter(h=>h>1.48&&h<1.89)))
          if(d<.02)assert(Math.abs(y-grade(x,z)-.122)<.025,'Path joint')
          if(last!==null)assert(Math.abs(last-y)<.022,'Unexpected threshold step')
          last=y
        })
        assert(Math.abs(last-1.670)<.015,'Pavilion floor level')
      }
    }
  })
}

const shops=await layers('amadorlocal')
const court=await layers('amadorpaseo')
// Street-facing frame from vertices 5 and 4 of w387009648 (metres).
function pencas(u,v){
  const l=Math.hypot(19.794,13.549)
  return [-2813.319+(19.794*u-13.549*v)/l,3873.336-(13.549*u+19.794*v)/l]
}
for(const [tier,p] of Object.entries(court)){
  test('Amador · Pencas lower landing clears the parking crossfall · '+tier,()=>{
    const street=shops[tier]
    for(let i=0;i<=18;i++)for(let j=0;j<=11;j++){
      const [x,z]=pencas(4.51+i*.10,4.69+j*.10)
      const top=nearest(p(x,z),5.255)
      assert(Math.abs(top-5.255)<.01,'Landing misses the door at '+[x,z])
      assert(grade(x,z)<top-.025,'Terrain in landing')
      const up=street(x,z,0)
      // The door itself is set back at v=5.83. Ignore handle hardware
      // on the last part but check the soffit above the whole apron.
      if(j<=9)assert(up.every(y=>y<=top+.004||y>top+2.10),'Obstruction at '+[x,z])
      assert(up.some(y=>y>top+2.10&&y<top+3.05),'Missing upper slab')
    }
    const route=[[7.646,-13.126,4.413],[7.224,-14.186,4.453],[6.976,-16.319,4.476],
      [5.225,-18.877,4.621],[2.525,-22.821,4.983],[.523,-23.002,5.122],
      [-1.10,-23,5.228],[-1.476,-23.549,5.255],[-2.12,-24.5,5.255]]
    for(const side of [-.31,0,.31]){
      let last=null
      along(route.map(([x,z])=>[x-2810,z+3890]),side,.045,(x,z,d)=>{
        const h=project(p,x,z,ys=>Math.max(...ys.filter(y=>y>4&&y<5.4)))
        if(last!==null)assert(Math.abs(h-last)<.033,'Step at '+d+' m')
        last=h
      })
    }
  })
}
