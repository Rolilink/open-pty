import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {tileMeshes} from '../src/geometry.js'

const tile=JSON.parse(readFileSync(new URL('../public/city/-1_-1.json',import.meta.url)))
const e=(x,z)=>12+.013*x-.021*z
const asphalt=0x686e71,concrete=0xaaa49a,paint=0xf2edda,verge=0xabaea6
const road=id=>tile.roads.find(row=>row[0]===id)
const mesh=id=>tileMeshes({roads:[road(id)],buildings:[],green:[],water:[],land:[]},new Set(),e)[0]
const near=(a,b,tolerance=.001)=>assert.ok(Math.abs(a-b)<tolerance,`${a} vs ${b}`)
const dot=([x,z],[u,v])=>x*u+z*v
const subtract=([x,z],[u,v])=>[x-u,z-v]
const ranges=(points,axis)=>points.map(p=>dot(p,axis))
const bounds=values=>[Math.min(...values),Math.max(...values)]
const frames=points=>points.slice(1).map((end,i)=>{
  const start=points[i],delta=subtract(end,start),length=Math.hypot(...delta)
  const direction=delta.map(v=>v/length),normal=[-direction[1],direction[0]]
  return {
    length,
    along:p=>dot(subtract(p,start),direction),
    across:p=>dot(subtract(p,start),normal),
    at:s=>start.map((v,j)=>v+s*direction[j])
  }
})
function faces(object) {
  const {position,color}=object.geometry.attributes
  const hex=i=>new T.Color(color.getX(i),color.getY(i),color.getZ(i)).getHex()
  return Array.from({length:position.count/3},(_,i)=>({
    color:hex(i*3),
    points:[0,1,2].map(j=>[position.getX(i*3+j),position.getZ(i*3+j)]),
    heights:[0,1,2].map(j=>position.getY(i*3+j))
  }))
}

// Convex triangle overlap in plan. Shared edges and Float32 rounding
// at the boundaries do not count as overlap.
function overlaps(a,b) {
  return [a,b].every(poly=>poly.every((p,i)=>{
    const [dx,dz]=subtract(poly[(i+1)%3],p)
    const axis=[-dz,dx],length=Math.hypot(dx,dz)
    const [lo,hi]=bounds(ranges(a,axis)),[u,v]=bounds(ranges(b,axis))
    return length===0 || Math.min(hi,v)-Math.max(lo,u)>.001*length
  }))
}

const avenues=[
  [28878053,asphalt,[
    [317440935,[-1423.8527,-524.4368],860209443,7],
    [317443963,[-1447.4406,-481.7337],28878456,6],
    [12242533599,[-1472.4251,-438.4998],1323034165,4],
    [317440987,[-1485.0603,-415.9261],28878111,6],
    [317441107,[-1521.1955,-351.7775],28878137,6],
    [14391581537,[-1546.7408,-306.6634],1581295577,4],
    [14391581544,[-1553.2289,-295.2051],1581295577,4],
    [317441105,[-1558.4303,-286.0363],28878128,6]
  ],[28878129,619834153]],
  [386989162,concrete,[
    [317441102,[-1449.2111,-224.1882],265035144,6],
    [317441114,[-1411.8113,-290.1064],28878137,6],
    [317441010,[-1375.4782,-354.1665],28878111,6],
    [317440938,[-1337.5946,-418.2266],28878456,6],
    [4993058164,[-1310.6307,-483.8462],1413152632,6]
  ],[28878128,28878447]]
]

for(const [id,color] of [...avenues,[28878456,concrete],[28878447,asphalt]]) {
  test(`w${id} retains the tile centreline, grade and footprint clearance`,()=>{
    const object=mesh(id)
    // The bus marker is emitted before the road and checked independently
    // in hospital_stops.test.js. Keep every pavement and paint triangle.
    const triangles=faces(object).slice(id===386989162?174/3:0)
    const [,width,,points]=road(id),axis=frames(points),avenue=width===9
    assert.deepEqual(new Set(triangles.map(t=>t.color)),new Set([color,avenue?paint:verge]))
    const paved=triangles.filter(t=>t.color===color)
    const roadWidth=avenue?11:7, lift=.32+.015*width
    for(const f of axis) {
      const edges=paved.flatMap(t=>{
        const [lo,hi]=bounds(t.points.map(f.along))
        return lo>=-1 && hi<=f.length+1 && t.points.every(p=>Math.abs(f.across(p))<=roadWidth/2+.001)
          ? t.points.map(f.across) : []
      })
      const [left,right]=bounds(edges)
      near(left,-roadWidth/2)
      near(right,roadWidth/2)
      for(let i=0;i<=20;i++) {
        const [x,z]=f.at(f.length*i/20)
        const ray=new T.Raycaster(new T.Vector3(x,100,z),new T.Vector3(0,-1,0))
        const hits=ray.intersectObject(object)
        assert.ok(hits.some(hit=>Math.abs(hit.point.y-e(x,z)-lift)<.001))
      }
    }
    const surface=triangles.filter(t=>t.color!==paint)
    const [x0,x1]=bounds(points.map(p=>p[0])),[z0,z1]=bounds(points.map(p=>p[1]))
    for(const [ref,,,rings] of tile.buildings) {
      const [u0,u1]=bounds(rings[0].map(p=>p[0])),[v0,v1]=bounds(rings[0].map(p=>p[1]))
      if(u0>x1+8 || u1<x0-8 || v0>z1+8 || v1<z0-8)continue
      const paths=rings.map(r=>r.map(p=>new T.Vector2(...p)))
      const indices=T.ShapeUtils.triangulateShape(paths[0],paths.slice(1))
      const vertices=paths.flat()
      for(const tri of indices) {
        const polygon=tri.map(i=>vertices[i].toArray())
        assert.ok(!surface.some(t=>overlaps(t.points,polygon)),`w${id} overlaps ${ref}`)
      }
    }
  })
}

for(const [id,,junctions,additional] of avenues) {
  test(`w${id} has three aligned dashed dividers in every span and clear junctions`,()=>{
    const axis=frames(road(id)[3])
    const dashes=faces(mesh(id)).filter(t=>t.color===paint)
    const offsets=axis.map((_,i)=>axis.slice(0,i).reduce((sum,f)=>sum+f.length,0))
    const locate=(point,fit)=>{
      const i=axis.findIndex(f=>fit(f,point))
      assert.ok(i>=0,`No matching axis for ${point}`)
      return [axis[i],offsets[i]]
    }
    const spans=junctions.slice(1).map(()=>new Set())
    const bendDividers=new Set()
    const stations=junctions.map(([,p])=>{
      const [f,offset]=locate(p,(f,q)=>Math.abs(f.across(q))<.6 && f.along(q)>=-.01 && f.along(q)<=f.length+.01)
      return offset+f.along(p)
    })
    for(const dash of dashes) {
      const [f,offset]=locate(dash.points,(f,ps)=>ps.every(p=>
        f.along(p)>=-.001 && f.along(p)<=f.length+.001 && Math.abs(f.across(p))<=2.836))
      const [lo,hi]=bounds(dash.points.map(p=>offset+f.along(p)))
      const [left,right]=bounds(dash.points.map(f.across))
      const divider=Math.round((left+right)/5.5)
      assert.ok([-1,0,1].includes(divider))
      near(left,divider*2.75-.085)
      near(right,divider*2.75+.085)
      assert.ok(hi-lo>=.249 && hi-lo<=3.201)
      dash.points.forEach(([x,z],i)=>near(dash.heights[i],e(x,z)+.51))
      const span=stations.findIndex(s=>s>hi)-1
      assert.ok(span>=0)
      spans[span].add(divider)
      // n4993058165 is a bend on the rendered axis with no joining road.
      const lastBend=offsets.at(-1)
      if(id===386989162 && lo>=lastBend-.001 && lo<lastBend+3) bendDividers.add(divider)
      junctions.forEach(([node,,,gap],i)=>{
        const s=stations[i]
        assert.ok(hi<=s-gap+.025 || lo>=s+gap-.025,`Paint enters n${node}`)
      })
    }
    spans.forEach((lanes,i)=>{
      const clear=stations[i+1]-stations[i]-junctions[i][3]-junctions[i+1][3]
      // The last Cuba driveway and Calle 39 leave less than one metre
      // between clearances, too short for a dash.
      const terminal=id===28878053 && junctions[i][0]===14391581544
      if(terminal) assert.ok(clear>0 && clear<1)
      const expected=terminal?[]:[-1,0,1]
      assert.deepEqual(lanes,new Set(expected),`Span after n${junctions[i][0]}`)
    })
    if(id===386989162) assert.deepEqual(bendDividers,new Set([-1,0,1]))
    for(const join of new Set([...junctions.map(row=>row[2]),...additional])) {
      const crossing=faces(mesh(join)).filter(t=>t.color!==paint)
      assert.ok(!dashes.some(d=>crossing.some(t=>overlaps(d.points,t.points))),`Paint overlaps w${join}`)
    }
  })
}
