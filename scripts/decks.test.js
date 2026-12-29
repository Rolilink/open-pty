import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {roadDecks} from '../src/decks.js'

// Exercise only our deck output. Read the released geographic data as
// fixtures, without importing the viewer, renderer or historical models.
const read = file => readFileSync(new URL('../public/'+file, import.meta.url))
const json = name => JSON.parse(read(name+'.json'))
const {ways,ties} = roadDecks(json('decks'))
const byId = new Map(ways.map(w=>[w.id,w]))
const route = json('centenario'), north = json('north'), pacora = json('pacora')
const roads = new Map([route,north,pacora,json('east')].flatMap(d=>d.ways.map(w=>[w.id,w])))
const tiles = ['-3_1','-2_1','-7_-4','-6_-13','-8_-13','13_-8','16_-9'].map(k=>json('city/'+k))
const rows = tiles.flatMap(d=>d.roads)
const pairs = [
  [147612784,147613374,147612759], [147612785,160390032,147613375],
  [177689218,380601091,177689246], [299929521,630314572,299929520],
  [299929522,858691125,630314573], [173470530,1454375271,1454375270],
  [473924313,622353288,387214571], [603137820,52459652,621605151],
]
const xz = ([x,,z])=>[x,z]
const distance = ([x,z],[u,v])=>Math.hypot(u-x,v-z)
const mix = (a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)
const close = (a,b,eps=.001)=>assert.ok(Math.abs(a-b)<eps,`${a} outside ${b} ± ${eps}`)

// Reproduce the 50 m grid interpolation independently for the tile
// approaches, lower roads and water. No additional scene pads or cuts.
const grid = read('relief/heights.bin')
const nodes = new Map()
const key = (x,z)=>(z+42000)/50*1401+(x+24000)/50
const post = (x,z)=>nodes.get(key(x,z)) ?? grid.readUInt16LE(key(x,z)*2)/10
for(const [x,z,h,r,s] of [...ties,...north.waterLevels,...pacora.waterLevels]) {
  for(let i=Math.ceil((x-s)/50)*50;i<=x+s;i+=50)
    for(let j=Math.ceil((z-s)/50)*50;j<=z+s;j+=50) {
      const t=Math.max(0,(Math.hypot(x-i,z-j)-r)/(s-r))
      if(t<1) nodes.set(key(i,j), h+(post(i,j)-h)*t*t*(3-2*t))
    }
}
function ground(x,z) {
  const i=Math.floor(x/50)*50,j=Math.floor(z/50)*50
  const a=(x-i)/50,b=(z-j)/50
  return a+b<=1 ? (1-a-b)*post(i,j)+a*post(i+50,j)+b*post(i,j+50)
    : (a+b-1)*post(i+50,j+50)+(1-a)*post(i,j+50)+(1-b)*post(i+50,j)
}

function* probes(points,width=0) {
  for(let i=1;i<points.length;i++) {
    const a=points[i-1],b=points[i],d=distance(xz(a),xz(b))
    assert.ok(d>0)
    const count=Math.ceil(d)
    for(let j=0;j<=count;j++) {
      const [x,y,z]=mix(a,b,j/count)
      for(const k of width ? [-.5,-.25,0,.25,.5] : [0])
        yield [x+k*width*(a[2]-b[2])/d,y,z+k*width*(b[0]-a[0])/d]
    }
  }
}

test('13 unique OSM continuations, all mapped bends retained, no supports or repeated road ids',()=>{
  assert.equal(ways.length,13)
  assert.equal(ways.filter(w=>w.footway).length,3)
  for(const w of ways) {
    assert.ok(!roads.has(w.id) && w.bridge && w.width>0 && w.lanes>0)
    assert.deepEqual(w.piers,[])
    const tile=rows.find(([id])=>id===w.id)
    assert.ok(tile?.[2],String(w.id))
    for(const p of tile[3]) assert.ok(w.points.some(q=>distance(p,xz(q))<.01))
    for(let i=1;i<w.points.length;i++) {
      const a=w.points[i-1],b=w.points[i],d=distance(xz(a),xz(b))
      assert.ok(d>0 && d<=5.002 && Math.abs(a[1]-b[1])/d<.08,String(w.id))
    }
  }
  assert.throws(()=>roadDecks({ways:[ways[0],ways[0]]}),/Duplicate/)
})

test('engineered road and pedestrian landings on both banks',()=>{
  for(const [id,start,end] of pairs) {
    const w=byId.get(id)
    for(const [road,idx] of [[roads.get(start),0],[roads.get(end),-1]]) {
      assert.equal(w.width,road.deckWidth??road.width)
      const p=road.points.at(idx===0?-1:0)
      assert.deepEqual(w.points.at(idx),p)
      for(let i=1;i<road.points.length;i++) {
        const a=road.points[i-1],b=road.points[i]
        assert.ok(Math.abs(a[1]-b[1])/distance(xz(a),xz(b))<.09,String(road.id))
      }
    }
  }
  for(const path of pacora.walks) {
    const [x,z]=path.points.at(path.deckAtStart?0:-1)
    assert.deepEqual(byId.get(1454375273).points.at(path.deckAtStart?-1:0),[x,path.top,z])
  }
})

test('Américas split, both banks and all four walking approaches',()=>{
  assert.deepEqual(byId.get(863696429).points.at(-1),byId.get(147612377).points.at(-1))
  for(const [id,idx,road,at] of [
    [863696429,0,863696428,-1],[147612377,0,82106837,0],
    [1294803418,0,1294803417,-1],[1294803418,-1,1294803416,0],
    [1294803421,0,1294803420,-1],[1294803421,-1,1294803419,0]
  ]) {
    const [,width,,axis]=rows.find(([key])=>key===road)
    const deck=byId.get(id), lift=.32+width*.015
    const [x,y,z]=deck.points.at(idx)
    assert.deepEqual(axis.at(at),[x,z])
    close(y,ground(x,z)+lift)
    let last
    for(const [u,,v] of probes(axis.map(([u,v])=>[u,0,v]))) {
      const h=ground(u,v)
      if(last) assert.ok(Math.abs(h-last[1])<=.112*distance([u,v],xz(last))+1e-6)
      last=[u,h,v]
    }
    for(const [u,h,v] of probes(deck.points,deck.width)) assert.ok(h-ground(u,v)>.3)
  }
})

test('Centenario pavement follows the driveHeight contract along all four itineraries',()=>{
  for(const [name,ids] of Object.entries(route.wayIds)) {
    const path=route.paths[name],id=ids.includes(147612785)?147612785:147612784
    const first=ids.indexOf(id),last=ids.lastIndexOf(id)+1
    const start=path[first][2],end=path[last][2]
    const axis=byId.get(id).points
    let segment=1
    for(let i=first;i<last;i++) {
      const count=Math.ceil(path[i+1][2]-path[i][2])
      for(let j=0;j<=count;j++) {
        const [x,z,d]=mix(path[i],path[i+1],j/count)
        const f=(d-start)/(end-start),s=1049.14*(id===147612785?f:1-f)
        const expected=110.5-6.5*(Math.abs(s-590)/(s<590?590:459.14))**3
        while(segment<axis.length-1 && projection([x,z],xz(axis[segment-1]),xz(axis[segment]))>1) segment++
        const a=axis[segment-1],b=axis[segment]
        const actual=mix(a,b,Math.max(0,Math.min(1,projection([x,z],xz(a),xz(b)))))
        assert.ok(distance([x,z],xz(actual))<.025)
        close(actual[1],expected,.002)
      }
    }
  }
})

function projection([x,z],[a,b],[u,v]) {
  return ((x-a)*(u-a)+(z-b)*(v-b))/((u-a)**2+(v-b)**2)
}

test('lower road separation across each deck width, including Vía Veracruz',t=>{
  for(const [ids,lower] of [
    [[863696429,1294803418,1294803421],[179081749]],
    [[147612377,1294803418,1294803421],[623106687]],
    [[147612784,147612785],[62161167,62161666,63531951]]
  ]) {
    for(const id of ids) {
      const {points,width}=byId.get(id)
      for(const rid of lower) {
        let gap=Infinity
        for(const [,w,bridge,line] of rows.filter(([r])=>r===rid)) {
          assert.equal(bridge,false)
          // A single way can occupy several tile rows. Include the
          // lower road's 1 m shoulders in the crossing footprint.
          for(let i=1;i<line.length;i++) {
            const a=line[i-1],b=line[i]
            const radius=distance(a,b)+w+width+5
            if(!points.some(p=>distance(xz(p),a)<radius)) continue
            for(const [x,y,z] of probes(points,width)) {
              const f=Math.max(0,Math.min(1,projection([x,z],a,b)))
              if(distance([x,z],mix(a,b,f))<=w/2+1)
                gap=Math.min(gap,y-ground(x,z)-.32-w*.015)
            }
          }
        }
        assert.ok(Number.isFinite(gap) && gap>6,`${id} over ${rid}: ${gap}`)
        t.diagnostic(`${id} over ${rid} minimum sampled pavement gap ${gap.toFixed(2)} m`)
      }
    }
  }
})

test('channel separation for each alignment, with estimated local water levels',t=>{
  // X,Z probes inside the mapped channel crossings. Pacific nominal
  // zero, Centenario and Chagres 26, Pacora 7. For Río Señora use
  // the upstream head as a conservative bound on its descending surface.
  for(const [ids,x,z,water,min] of [
    [[147612377,1294803418,1294803421],-4939.12,2960.62,0,66],
    [[147612784,147612785],-12620,-6816,26,80],
    [[177689218],-11696,-25932,26,7],
    [[299929521,299929522],-14580,-24659,26,8],
    [[173470530,473924313,1454375273],26678,-14566,7,5],
    [[603137820],32262,-16966,pacora.streams['16_-9'].head,5],
  ]) {
    for(const id of ids) {
      const w=byId.get(id)
      let gap=Infinity
      for(const [u,h,v] of probes(w.points,w.width)) {
        if(Math.hypot(u-x,v-z)<22) gap=Math.min(gap,h-water)
      }
      assert.ok(Number.isFinite(gap) && gap>min,`${id} water gap ${gap}`)
      t.diagnostic(`${id} sampled pavement to reference water ${gap.toFixed(2)} m`)
    }
  }
})

// Local estimate of the road cut near a landing. Apply the 5 m ground
// ceiling under each adjacent road and the 28 m shoulder transition.
// This fixture deliberately excludes unrelated viewer features.
function landingTerrain(approaches) {
  const samples=new Map()
  function vertex(x,z) {
    const k=x*100000+z
    if(samples.has(k)) return samples.get(k)
    const raw=ground(x,z)
    let nearest=34,h=raw,ceiling=Infinity
    for(const {points,width} of approaches) for(let i=1;i<points.length;i++) {
      const a=points[i-1],b=points[i]
      const f=Math.max(0,Math.min(1,projection([x,z],xz(a),xz(b))))
      const [u,y,v]=mix(a,b,f)
      const d=Math.hypot(x-u,z-v)-width/2
      if(d<6) ceiling=Math.min(ceiling,y-.76)
      if(d>=nearest) continue
      nearest=d
      const t=Math.max(0,(d-6)/28)
      h=y-.76+(raw-y+.76)*t*t*(3-2*t)
    }
    samples.set(k,Math.min(h,ceiling))
    return samples.get(k)
  }
  return (x,z)=>{
    const i=Math.floor(x/5)*5,j=Math.floor(z/5)*5
    const a=(x-i)/5,b=(z-j)/5
    return a+b<=1 ? (1-a-b)*vertex(i,j)+a*vertex(i+5,j)+b*vertex(i,j+5)
      : (a+b-1)*vertex(i+5,j+5)+(1-a)*vertex(i,j+5)+(1-b)*vertex(i+5,j)
  }
}

test('deck and approach edges clear estimated ground on both banks',()=>{
  for(const [id,a,b] of pairs) {
    const approaches=[roads.get(a),roads.get(b)]
    const elevation=landingTerrain(approaches)
    const surfaces=[...approaches,byId.get(id)]
    if(id===173470530) surfaces.push(byId.get(1454375273))
    for(const w of surfaces) {
      let min=Infinity
      for(const [x,y,z] of probes(w.points,w.width)) min=Math.min(min,y-elevation(x,z))
      assert.ok(min>.25,`${w.id} estimated ground gap ${min}`)
    }
  }
})

test('Américas walks remain alongside the carriageway through the split',()=>{
  const west=byId.get(863696429),east=byId.get(147612377)
  const segments=[west,east].map(w=>[xz(w.points[0]),xz(w.points.at(-1))])
  for(const id of [1294803418,1294803421]) {
    const walk=byId.get(id)
    for(const [x,,z] of probes(walk.points)) {
      const p=[x,z]
      const offset=Math.min(...segments.map(([a,b])=>{
        const t=Math.max(0,Math.min(1,projection(p,a,b)))
        return distance(p,mix(a,b,t))
      }))
      assert.ok(offset<(west.width+walk.width)/2 && offset>(west.width-walk.width)/2)
    }
  }
})
