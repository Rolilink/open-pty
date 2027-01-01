import {VertexPages} from './vertex_pages.js'
import {northRoad} from './north_streets.js'
import {coastPavingTint} from './coast_paving.js'
import {westernBanks,roadSurface,westernDetails} from './west_approaches.js'
import {lakeOutlet,approaches as lockBanks,bankGround,bankRail} from './banks.js'
import {addCentro} from './centro.js'
import {waterfront,hotel,sharedFront,arcadeLink} from './balboa_frontage.js'
import parts from '../models/parts.json' with {type:'json'}
import {stairMesh} from './hills.js'
import {streetLevel,blockStreet,shopfronts} from './west.js'
import {localRoad} from './centenario.js'
import {hospitalLink} from './hospital_link.js'
import * as T from 'three'
import {viaduct,platform,platformIds,roadClearance} from './metro.js'

// Batch by material, keeping the feature at the end of each triangle range
// for picking. Points are [east, south] throughout.
class Batch {
  // The street batch only appends positions. Retain full-precision
  // positions for building course and abutment calculations.
  constructor(paged=false){
    this.position=paged?new VertexPages():[]
    this.color=new VertexPages()
  }
  records = []
  bases = []
  courses = []
  plain = []
  tint(hex) { this.rgb = new T.Color(hex).toArray() }
  triangle(a,b,c) {
    this.position.push(...a,...b,...c)
    this.color.push(...this.rgb,...this.rgb,...this.rgb)
  }
  quad(a,b,c,d) {
    this.triangle(a,b,c)
    this.triangle(a,c,d)
  }
  polygon(rings,y,base,roof,soffit) {
    const paths = rings.map(r => r.map(([x,z]) => new T.Vector2(x,z)))
    const triangles = T.ShapeUtils.triangulateShape(paths[0],paths.slice(1))
    const verts = paths.flat().map(p=>[p.x,y,p.y])
    const wall = this.rgb
    if (roof) this.tint(roof)
    for (const [a,b,c] of triangles) this.triangle(verts[c],verts[b],verts[a])
    this.rgb = wall
    if (base == null) return
    // Elevated slabs have a visible underside from street level. Keep
    // ordinary building floors open where they intersect the terrain.
    if (soffit!==undefined) {
      this.tint(soffit)
      const lower=paths.flat().map(p=>[p.x,base,p.y])
      for(const [a,b,c] of triangles)this.triangle(lower[a],lower[b],lower[c])
      this.rgb=wall
    }
    paths.forEach((path,i) => {
      if (T.ShapeUtils.isClockWise(path) === (i===0)) path.reverse()
      let prev = path.at(-1)
      for (const p of path) {
        this.quad([prev.x,base,prev.y],[prev.x,y,prev.y],[p.x,y,p.y],[p.x,base,p.y])
        prev = p
      }
    })
  }
  street(points,width,y,elevation,overlap=.09,dense=false,triangle) {
    const vertex=(x,z)=>[x,elevation(x,z)+y,z]
    for (let i=1;i<points.length;i++) {
      const [x,z] = points[i-1], [u,v] = points[i]
      const size = Math.hypot(u-x,v-z)
      if (!size) continue
      const dx = (u-x)*width/(size*2), dz = (v-z)*width/(size*2)
      const detail=dense
      const count=Math.ceil(size/(detail?3:12))
      const edge=(f,side)=>vertex(x+(u-x)*f-side*dz,z+(v-z)*f+side*dx)
      for(let k=0;k<count;k++) {
        const from=k/count-(k===0 ? width*overlap/size : 0)
        const to=(k+1)/count+(k===count-1 ? width*overlap/size : 0)
        const bands=detail?Math.ceil(width/3):1
        for(let j=0;j<bands;j++) {
          const left=1-2*j/bands,right=1-2*(j+1)/bands
          const a=edge(from,left),b=edge(to,left),c=edge(to,right),d=edge(from,right)
          if (triangle) {
            triangle(a,b,c)
            triangle(a,c,d)
          } else this.quad(a,b,c,d)
        }
      }
    }
  }
  mesh(material) {
    const geometry = new T.BufferGeometry()
    const pos=this.position instanceof VertexPages?this.position.finish():new Float32Array(this.position)
    geometry.setAttribute('position',new T.BufferAttribute(pos,3))
    geometry.setAttribute('color',new T.BufferAttribute(this.color.finish(),3))
    // Only tiles with measured storeys need the second component. WebGL
    // supplies zero for the missing y of a scalar vertex attribute.
    if (this.courses.length || this.plain.length) {
      const data=new Float32Array(this.bases.length*2)
      this.bases.forEach((y,i)=>{data[2*i]=y})
      for(const [start,base,top,first,last] of this.courses) {
        for(let i=start;i<start+6;i++) {
          const t=(this.position[3*i+1]-base)/(top-base)
          data[2*i+1]=1+first+t*(last-first)
        }
      }
      for(const [start,count] of this.plain)
        for(let i=start;i<start+count;i++)data[2*i+1]=-1
      geometry.setAttribute('baseY',new T.BufferAttribute(data,2))
    } else if (this.bases.length) geometry.setAttribute('baseY',new T.Float32BufferAttribute(this.bases,1))
    geometry.computeVertexNormals()
    const mesh = new T.Mesh(geometry,material)
    mesh.receiveShadow = true
    mesh.userData.records = this.records
    return mesh
  }
}

// Approach way IDs adjoining the mapped bridge endpoints.
// Keep the original single draped surface. The square register identifies
// the tagged pavers. Their red and pale finishes are visual estimates.
const plazaRoads=new Set([45788517,45788520,49703438,147097594,387438771,1229705347])
const plazaWalks=new Set([600782158,600782160,696169822,696169823,696169825,696169826])
// Retain the draped roadway, including the curves beneath the painted crossings.
const naosAsphalt=new Set([168306100,661285146,661298075,661298076,661298078,661298079,700669425])
const naosConcrete=new Set([661298074,661298077,700669421,700669422,700669423,700669424,700671802,700671803])
const naosRoundabout=new Map([
  [661298078,[700669421,700669422]],
  [661298079,[700669421,700671803]]
])
const naosRingWays=new Set([...naosRoundabout.values()].flat())

// Signed double area in XZ. Street triangles wind clockwise in this plane.
const roadSide=(a,b,p)=>(b[0]-a[0])*(p[2]-a[2])-(b[2]-a[2])*(p[0]-a[0])
const roadEdges=points=>points.map((p,i)=>[p,points[(i+1)%points.length]])
const roadLerp=(a,b,t)=>a.map((value,i)=>value+(b[i]-value)*t)
const roadEpsilon=1e-8

function roadBounds(points) {
  const x=points.map(p=>p[0]),z=points.map(p=>p[2])
  return [Math.min(...x),Math.min(...z),Math.max(...x),Math.max(...z)]
}

function roadArea(points) {
  return points.slice(1,-1).reduce((area,p,i)=>area-roadSide(points[0],p,points[i+2]),0)
}

// Split a convex polygon along a cutter edge, keeping XYZ interpolation
// on the original draped approach plane until all overlap is removed.
function splitRoad(poly,a,b) {
  const inside=[],outside=[]
  for (const [p,q] of roadEdges(poly)) {
    const s=roadSide(a,b,p),t=roadSide(a,b,q)
    if (s<=roadEpsilon) inside.push(p)
    if (s>=-roadEpsilon) outside.push(p)
    if ((s>roadEpsilon && t< -roadEpsilon)||(s< -roadEpsilon && t>roadEpsilon)) {
      const cross=roadLerp(p,q,s/(s-t))
      inside.push(cross)
      outside.push(cross)
    }
  }
  return [inside,outside]
}

function clipNaosRoad(site,road,cutters) {
  const pieces=[]
  const seam=new Map()
  for (const tri of road) {
    const [x,z,u,v]=roadBounds(tri)
    let remaining=[tri]
    for (const {bounds:[a,b,c,d],edges} of cutters) {
      if (u<a || c<x || v<b || d<z) continue
      remaining=remaining.flatMap(poly=>{
        let inside=poly
        const outside=[]
        for (const [a,b] of edges) {
          const [next,fragment]=splitRoad(inside,a,b)
          if (roadArea(next)<=roadEpsilon) return [poly]
          if (roadArea(fragment)>roadEpsilon) outside.push(fragment)
          inside=next
        }
        for (const p of inside) seam.set(p,null)
        return outside
      })
    }
    pieces.push(...remaining)
  }

  // Match the visible ring grade on the cut. Share breakpoints with
  // adjacent approach fragments so their edges interpolate the same Y.
  for (const p of seam.keys()) {
    let y=-Infinity
    for (const {tri:[a,b,c],edges} of cutters) {
      if (edges.some(([a,b])=>roadSide(a,b,p)>roadEpsilon)) continue
      const area=roadSide(a,b,c)
      y=Math.max(y,(a[1]*roadSide(b,c,p)+b[1]*roadSide(c,a,p)+c[1]*roadSide(a,b,p))/area)
    }
    seam.set(p,y)
  }
  for (const poly of pieces) {
    const perimeter=[]
    let changed=false
    for (const [p,q] of roadEdges(poly)) {
      const dx=q[0]-p[0],dz=q[2]-p[2],length=dx*dx+dz*dz
      if (length<=roadEpsilon**2) continue
      const stops=new Map([[0,p]])
      for (const [point,y] of seam) {
        if (Math.abs(roadSide(p,q,point))>roadEpsilon) continue
        const t=((point[0]-p[0])*dx+(point[2]-p[2])*dz)/length
        if (t< -roadEpsilon || t>=1-roadEpsilon) continue
        stops.set(t<roadEpsilon?0:t,[point[0],y,point[2]])
        changed=true
      }
      perimeter.push(...[...stops].sort(([a],[b])=>a-b).map(([,p])=>p))
    }
    if (changed) {
      const center=poly[0].map((_,i)=>poly.reduce((sum,p)=>sum+p[i],0)/poly.length)
      for (const [a,b] of roadEdges(perimeter)) {
        if (roadSide(center,a,b)< -roadEpsilon) site.triangle(center,a,b)
      }
    } else {
      for (let i=1;i<poly.length-1;i++) {
        if (roadSide(poly[0],poly[i],poly[i+1])< -roadEpsilon) site.triangle(poly[0],poly[i],poly[i+1])
      }
    }
  }
}
const approaches=new Set([147612759,160390032,147613374,147613375,82106837,863696428])
// These short links carry the loop roads through the OSM roof.
const roofLinks=new Set([476476987,476476988,476476989,476476990])
const treadMaterial=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
const ground = new T.MeshLambertMaterial({vertexColors:true})
const facade = new T.MeshLambertMaterial({vertexColors:true})
facade.onBeforeCompile = shader => {
  // The Lambert vNormal is in camera space. Classify the untransformed
  // faces so a high viewing angle cannot shift glazing onto a roof.
  const varyings='varying vec3 local; varying float wall; varying float course;\n'
  shader.vertexShader = 'attribute vec2 baseY; '+varyings+shader.vertexShader.replace('#include <begin_vertex>',
    '#include <begin_vertex>\nlocal=position;local.y-=baseY.x;course=baseY.y;wall=1.-abs(normal.y);')
  shader.fragmentShader = varyings+shader.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    if(wall>0.5 && course>=0.) {
      float floorY = course>0. ? course-1. : local.y/3.2;
      float high = course>0. ? smoothstep(0.,.75,floorY) : smoothstep(4.,18.,local.y);
      float bands = smoothstep(.14,.2,fract(floorY))*(1.-smoothstep(.83,.9,fract(floorY)));
      float glass = mix(bands,.67,smoothstep(.16,.44,length(vec2(dFdx(floorY),dFdy(floorY)))));
      diffuseColor.rgb *= mix(vec3(1.),vec3(.29,.56,.68),glass*high);
      diffuseColor.rgb *= .72+.28*smoothstep(0.,12.,local.y);
    }
  `)
}
export const coveredOutlines=parts.omit
const palette = [0xfaf5e6,0xe1e9e4,0xf7ead6,0xe6d9cb,0xf5f3ed,0xd5e2e4]

export function tileMeshes(data,replaced,elevation=()=>0,bridges=new Set()) {
  const site = new Batch(true), blocks = new Batch()
  if(data.lakeOutlet)lakeOutlet(site)
  if(data.lockSite) {
    if(data.lockSite==='west')lockBanks(site,data.lockBase)
    elevation=bankGround(data.lockBase,elevation)
  }
  if(data.churchShore) {
    // Close the coastal terrain edge underneath the eastern wing.
    site.tint(0x97897b)
    for(const rings of data.land)for(const ring of rings)for(let i=0;i<ring.length;i++) {
      const [x,z]=ring[i],[a,b]=ring[(i+1)%ring.length]
      if(x< -1400 || x> -1300 || z<1760 || z>1940)continue
      const n=Math.ceil(Math.hypot(a-x,b-z)/2)
      const at=k=>{
        const u=x+(a-x)*k/n,v=z+(b-z)*k/n
        return [[u,elevation(u,v)+.03,v],[u,-1.6,v]]
      }
      for(let k=0;k<n;k++) {
        const [u,v]=at(k),[w,q]=at(k+1)
        site.quad(v,q,w,u)
      }
    }
  }
  if(data.channel) {
    const {points,width}=data.channel
    // Use shared cross-sections at bends. The estimated banks slope
    // down to the water and sink back into terrain at the outer edges.
    let prev
    for(let i=0;i<points.length;i++) {
      const [x,y,z]=points[i],a=points[Math.max(0,i-1)],b=points[Math.min(i+1,points.length-1)]
      const dx=b[0]-a[0],dz=b[2]-a[2],len=Math.hypot(dx,dz)
      const cap=i===0?-.02:i===points.length-1?.02:0
      const p=(s,h)=>[x+(cap*dx-s*dz)/len,y+h,z+(cap*dz+s*dx)/len]
      const w=width/2
      const row=[p(w+3,-.92),p(w+1,.45),p(w,0),p(-w,0),p(-w-1,.45),p(-w-3,-.92)]
      if(prev) for(let j=0;j<5;j++) {
        site.tint([0x859461,0x998466,0x508e8b,0x998466,0x859461][j])
        site.quad(prev[j],row[j],row[j+1],prev[j+1])
      }
      prev=row
    }
  }
  const westProfiles=westernBanks(data.streetDetails,data.roads)
  const naosRing=new Map(),naosIncoming=[]
  for (const [roadIndex,[id,width,bridge,points]] of data.roads.entries()) {
    if (bridges.has(id)) continue
    if(data.hillside?.has(id)) {
      // Keep cross slopes and subdivide through the 50 m triangle seams.
      site.tint(0xb4ab96)
      site.street(points,width+.9,.29,elevation,.08,true)
      site.tint(0x898782)
      site.street(points,width,.37,elevation,.085,true)
      continue
    }
    if(data.paths?.has(id)) {
      // The native slab includes the skewed corner triangles that
      // connect each 2 m path to the footway and the road shoulder.
      const {points:[[x,z],[u,v]],axis:[[a,b],[c,d]],top,deckAtStart}=data.paths.get(id)
      const dx=u-x,dz=v-z,len=Math.hypot(dx,dz)
      const roadLength=Math.hypot(c-a,d-b)
      const lateral=(X,Z)=>((Z-b)*(c-a)-(X-a)*(d-b))/roadLength
      const edge=(t,side,drop=0)=>{
        const s=side*width/2/len
        const X=x-s*dz,Z=z+s*dx
        const r=lateral(X,Z)
        const toe=(3.89-r)/(lateral(X+dx,Z+dz)-r)
        const atDeck=deckAtStart ? t===0 : t===1
        const f=atDeck?t:toe
        return [X+f*dx,top-(atDeck?0:.12)-drop,Z+f*dz]
      }
      site.tint(0xc3bcad)
      site.quad(edge(0,1),edge(1,1),edge(1,-1),edge(0,-1))
      site.tint(0x817768)
      for(const side of [-1,1]) {
        const t=side===1?0:1
        site.quad(edge(t,side),edge(t,side,1.3),edge(1-t,side,1.3),edge(1-t,side))
      }
      continue
    }
    // At Gonzalillo both road ends are already near deck elevation.
    // Match their lift and add a shallow estimated crown over the span.
    // The service way owned by -5_-2 crosses the Pedro Miguel bank
    // in -6_-3. Use its visual bank surface rather than the lower bed.
    const roadGround=data.lakeOutlet && id===1113747655 ?
      bankGround(data.lockBase,elevation) : streetLevel(id,localRoad(id,elevation))
    const gonzalillo=id===858710466||id===1257919934
    // An extra 8 cm of rendering clearance at the eastern shore bend.
    const y = bridge && !gonzalillo ? 4 : .32+width*.015+(id===85687069 ? .08 : 0)
    // Follow the two retained ground paths onto the Villa Lucre
    // landings. The southeast one starts on Avenida Domingo Díaz.
    if(id===1324872926 || id===1324872929) {
      const [a,b]=points
      const se=id===1324872929
      // The NW sidewalk extends 0.79 m beyond the first riser.
      const dx=a[0]-b[0],dz=a[1]-b[1],length=Math.hypot(dx,dz)
      const end=se?-.03:.76
      const p=d=>[b[0]+dx*d/length,b[1]+dz*d/length]
      const height=(x,z)=>{
        const d=((x-b[0])*dx+(z-b[1])*dz)/length
        const apron=se ? .05 : .04
        const curb=se ? .145*Math.min(1,Math.max(0,(9-length+d)/3)) : 0
        return elevation(x,z)+apron+(.35-apron)*Math.min(1,Math.max(0,(d-end)/5))+curb
      }
      site.tint(0xe9dbc5)
      site.street([a,p(end)],width,0,height,0,true)
      continue
    }
    if(blockStreet(site,id,points,width,y,roadGround)) continue
    if(gonzalillo) {
      const [a,b]=[points[0],points.at(-1)]
      const dx=b[0]-a[0],dz=b[1]-a[1]
      const start=elevation(...a),end=elevation(...b)
      const deck=(x,z)=>{
        const t=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz)))
        return start+(end-start)*t+2*t*(1-t)
      }
      const span=Math.hypot(dx,dz)
      const edge=(t,s)=>[a[0]+t*dx-s*dz/span,a[1]+t*dz+s*dx/span]
      for(const sign of [-1,1]) {
        const s=sign*(width/2+.28)
        const p=(t,h)=>{
          const [x,z]=edge(t,s)
          return [x,deck(x,z)+y+h,z]
        }
        site.tint(0x827d71)
        // Follow the crown along the fascia, closing the gap under the shoulder.
        const bands=Math.ceil(span/3)
        for(let i=0;i<bands;i++) {
          const a=i/bands,b=(i+1)/bands
          site.quad(p(a,-.62),p(b,-.62),p(b,.1),p(a,.1))
          site.quad(p(a,.1),p(b,.1),p(b,-.62),p(a,-.62))
        }
        site.tint(id===1257919934?0x995039:0x847d72)
        const count=Math.ceil(span/2.4)
        for(let j=0;j<=count;j++) {
          const t=j/count,[x,h,z]=p(t,0)
          const r=.085
          site.polygon([[[x-r,z-r],[x+r,z-r],[x+r,z+r],[x-r,z+r]]],h+1,h-.1)
        }
        for(const h of [.53,1])site.street([edge(0,s),edge(1,s)],.2,y+h,deck,0,true)
      }
      site.tint(0xc7bea9)
      site.street(points,width+.6,y-.065,deck,0,true)
      site.tint(0x838584)
      site.street(points,width,y,deck,0,true)
      continue
    }
    if (roofLinks.has(id)) {
      site.tint(0x777975)
      site.street(points,5.2,y,elevation)
      continue
    }
    if (approaches.has(id)) {
      site.tint(0x696d70)
      site.street(points,width+(width===13?1.9:1),y,elevation)
      site.tint(0xf4efe2)
      site.street(points,.18,y+.05,elevation)
      continue
    }
    if(northRoad(site,data.streetDetails,roadIndex,id,points,width,y,roadSurface(westProfiles,id,roadGround)))continue
    const dense=id===85687069 || roadGround!==elevation || (data.lockSite &&
      points.some(([x,z])=>Math.abs(x+10173)<300 && Math.abs(z+5178)<300))
    if (width>=7) {
      site.tint(0xabaea6)
      site.street(points,width+2,y-.08,roadGround,.09,dense)
    }
    const avenue=id===620917934 || id===1256119013
    site.tint(avenue || naosAsphalt.has(id) ? 0x646863 : naosConcrete.has(id) ? 0x999991 : plazaRoads.has(id) ? 0x9f5d4b : plazaWalks.has(id) ? 0xd0b598 :
      (bridge ? undefined : coastPavingTint(id)) ?? (width>=9 ? 0xfff6da : 0xf4efe2))
    let triangle
    if (naosRingWays.has(id)) {
      const cutters=[]
      naosRing.set(id,cutters)
      triangle=(a,b,c)=>{
        const tri=[a,b,c]
        cutters.push({tri,bounds:roadBounds(tri),edges:roadEdges(tri)})
        site.triangle(a,b,c)
      }
    } else if (naosRoundabout.has(id)) {
      const road=[]
      naosIncoming.push({id,road,rgb:site.rgb})
      triangle=(...tri)=>road.push(tri)
    }
    site.street(points,width,y,roadGround,.09,dense,triangle)
  }
  const roadTint=site.rgb
  // Resolve after the road pass so only ring triangles actually emitted
  // by this tile can claim wearing surface from the approaches.
  for (const {id,road,rgb} of naosIncoming) {
    site.rgb=rgb
    clipNaosRoad(site,road,naosRoundabout.get(id).flatMap(ref=>naosRing.get(ref)??[]))
  }
  site.rgb=roadTint
  westernDetails(site,data.streetDetails,elevation,westProfiles)
  // The generic ways may start several tiles away. Their ungraded
  // continuations now stream in short chunks, one owner per chunk.
  for(const [,width,,points] of data.tails||[]) {
    site.tint(0x838584)
    site.street(points,width,.76,elevation,.008,true)
  }
  const transit=data.corridors?.some(([kind])=>kind.startsWith('metro')) ||
    data.buildings.some(([ref])=>platformIds.has(ref))
  const clear=transit ? roadClearance(data.roads) : null
  for(const [kind,id,width,points,profile] of data.corridors||[]) {
    if(kind.startsWith('metro')) {
      viaduct(site,width,profile,clear,elevation)
      continue
    }
    if(kind!=='rail') continue
    if(data.lockSite && id!=='w173375733') {
      bankRail(site,id,width,points,elevation)
      continue
    }
    site.tint(0x697071)
    site.street(points,width,.68,elevation)
    site.tint(0xcdd1c8)
    site.street(points,width*.45,.72,elevation)
  }
  // Some photographed frontages have only a road, point or land-use anchor.
  // They are additional meshes. Never consume an existing building outline.
  for(const [id,mesh] of Object.entries(data.centro??{}))if(mesh.reference){
    if(data.buildings.some(([ref])=>ref===id))throw Error('New outline replaces frontage '+id)
    addCentro(blocks,id,mesh)
  }
  // Several outer rings of one OSM relation can be drawn independently
  // by the base map. A replacement already contains all those surfaces.
  const renderedSites=new Set()
  for (const [ref,h,source,rings] of data.buildings) {
    if (replaced.has(ref)) {
      if(ref==='w146804082')sharedFront(site,rings[0])
      if(ref==='w146803176' && replaced.has('w146803177')){
        const east=data.buildings.find(row=>row[0]==='w146803177')
        if(east)arcadeLink(site,rings[0],east[3][0])
      }
      continue
    }
    if(data.centro?.[ref]) {
      if(renderedSites.has(ref))continue
      renderedSites.add(ref)
      addCentro(blocks,ref,data.centro[ref])
      continue
    }
    if(platformIds.has(ref)) {
      const height=platform(blocks,rings,elevation,h,source,clear,data.offTrack)
      while(blocks.bases.length<blocks.position.length/3) blocks.bases.push(0)
      blocks.records.push({end:blocks.position.length/9,ref,h:height,source:source==='height'?source:'station'})
      continue
    }
    blocks.tint(palette[Number(ref.slice(1))%palette.length])
    // Warm roof palette in the old town, illustrative only.
    const [x,z] = rings[0][0]
    const casco = x>-2140 && x< -1230 && z>1710 && z<2320 && h<25
    const roof = casco ? [0xcc8870,0xc68b75,0xe6b89e,0xe2b499][Number(ref.slice(1))%4] : null
    let low=Infinity,high=-Infinity
    for (const [px,pz] of rings[0]) {
      const y=elevation(px,pz)
      low=Math.min(y,low)
      high=Math.max(y,high)
    }
    if(ref===hotel){
      waterfront(blocks,site,rings,elevation,low,high,data.hotelFrontage)
      continue
    }
    if(ref==='w913228418') {
      const link=hospitalLink(blocks,rings[0],(low+high)/2)
      blocks.records.push({end:blocks.position.length/9,ref,source,...link})
      continue
    }
    // The child shells share a datum, with no generic parent behind them.
    // Each exposed edge runs from the roof next door or the local ground.
    const shells=parts.sites[ref]
    if(shells) {
      const datum=(high+low)/2
      const children=[]
      for(const [id,height,source,minimum,caps,walls] of shells) {
        const levels=parts.storeys[id]
        blocks.tint(palette[Number(id.slice(1))%palette.length])
        // Triangulate the coordinates that reach the GPU. At Condado
        // Gardens float32 rounding flips a nearly collinear roof triangle.
        for(const cap of caps) {
          const plan=cap.map(ring=>ring.map(([x,z])=>[Math.fround(x),Math.fround(z)]))
          blocks.polygon(plan,datum+height,null,0xe3e4df)
        }
        for(const [a,b,c,d,from,to] of walls) {
          const y=from ? datum+from : low<1 ? -2 : low-.35
          if(levels) {
            // At a tagged terrace start the visible shaft above the podium
            // courses. Counts are mapped, uniform spacing is illustrative.
            const lower=shells.find(([ref,h])=>h===from && parts.storeys[ref])
            const first=lower ? parts.storeys[lower[0]] : from*levels/height
            const start=blocks.position.length/3
            blocks.courses.push([start,y,datum+to,first,levels])
          }
          blocks.quad([a,y,b],[a,datum+to,b],[c,datum+to,d],[c,y,d])
        }
        while(blocks.bases.length<blocks.position.length/3) blocks.bases.push(datum)
        children.push({end:blocks.position.length/9,ref:id,h:height,source,minimum,parent:ref,levels})
      }
      blocks.records.push({end:blocks.position.length/9,ref,h,source,children})
      continue
    }
    // A few waterfront structures have offshore footprints. Carry their
    // bases below the waterline rather than leaving a gap underneath.
    // OSM building=roof, layer=1. Keep the space over both Norte
    // links open, with posts only on the outer corners of the canopy.
    const portal=data.roofs?.[ref]
    const toll=portal||ref==='w179183849'||ref==='w360123295'
    const arcade=ref==='w533186431',gallery=ref==='w533186433'
    const canopy=ref==='w179141198'||toll||arcade
    const walk=ref==='w661612253'
    if(canopy||walk||gallery) {
      const top=gallery?high+9.5:arcade?high+4:walk?6.95+h:toll?(portal?.top??(ref==='w179183849'?47.6:47.1)):60.5
      blocks.tint(0x617881)
      blocks.polygon(rings,top,top-.65,0xe0eeee)
      const [a,b,c,d]=rings[0]
      // Follow the full ring at the five-corner Rivera toll plaza.
      for(const [i,j,k] of T.ShapeUtils.triangulateShape(rings[0].map(([x,z])=>new T.Vector2(x,z)),[]))
        blocks.triangle(...[i,j,k].map(index=>[rings[0][index][0],top-.65,rings[0][index][1]]))
      if(walk||gallery) {
        // Elevated hotel link. Leave the road and lobby threshold open.
        for(const [u,v] of [[b,a],[d,c]]) {
          blocks.tint(0x53768a)
          blocks.quad([u[0],top-2.8,u[1]],[u[0],top-.65,u[1]],[v[0],top-.65,v[1]],[v[0],top-2.8,v[1]])
        }
        blocks.tint(0xc3c7c1)
        blocks.polygon(rings,top-2.8,top-3)
        // Keep abutment faces and glazing rhythm visible at street scale.
        if(walk) for(let j=0;j<=11;j++) {
          const f=j/11
          const z=a[1]+f*(b[1]-a[1])
          for(const x of [a[0],c[0]]) {
            const r=j===0||j===11?.18:.08
            blocks.polygon([[[x-r,z-r],[x+r,z-r],[x+r,z+r],[x-r,z+r]]],top-.61,top-2.85)
          }
        }
      } else for(const [u,v] of rings[0])
        blocks.polygon([[[u-.18,v-.18],[u+.18,v-.18],[u+.18,v+.18],[u-.18,v+.18]]],top-.5,low-.4)
    } else {
      const top=Math.max(high+.4,(high+low)/2+h)
      blocks.polygon(rings,top,low<1 ? -2 : low-.35,roof)
      shopfronts(blocks,ref,rings,low,top)
    }
    while (blocks.bases.length<blocks.position.length/3) blocks.bases.push(low)
    blocks.records.push({end:blocks.position.length/9,ref,h:arcade?4:gallery?9.5:toll?6.6:canopy?7:h,source:gallery?'type':canopy?'canopy':source})
  }
  const buildings = blocks.mesh(facade)
  buildings.castShadow = true
  const meshes=[site.mesh(ground), buildings]
  if(data.stairs) {
    const stairs=new Batch()
    stairMesh(stairs,data.stairs,elevation)
    meshes.push(stairs.mesh(treadMaterial))
  }
  return meshes
}

export function ocean(tide) {
  const material = new T.ShaderMaterial({
    uniforms:{tide:{value:tide}},
    vertexShader:`
      varying vec3 p;
      void main(){
        p = (modelMatrix*vec4(position,1.)).xyz;
        gl_Position = projectionMatrix * viewMatrix * vec4(p,1.);
      }`,
    fragmentShader:`
      uniform sampler2D tide;
      varying vec3 p;
      void main(){
        float d = length(cameraPosition-p);
        float angle = normalize(cameraPosition-p).y;
        float a = sin(p.z*.68 + sin(p.x*.083 + p.z*.21)*2. + sin(p.z*.193)*3.);
        float b = sin(p.x*.32 + p.z*1.55 + 2.*sin(p.x*.17+p.z*.39));
        float glint = smoothstep(1.4,2.,a+b)*(1.-smoothstep(180.,1900.,d));
        vec3 water = mix(vec3(.025,.34,.39),vec3(.013,.18,.255),smoothstep(.05,.7,angle));
        water += .058*glint+.004*sin(p.z*.18+sin(p.x*.045)*4.)*(1.-smoothstep(300.,1400.,d));
        vec2 uv=vec2(p.x-2600.,-p.z-2700.)/vec2(3072.,1792.);
        if(all(greaterThanEqual(uv,vec2(0.))) && all(lessThanEqual(uv,vec2(1.)))) {
          vec2 mask=texture2D(tide,uv).rg;
          float band=sin(p.x*.025+sin(p.z*.029)*1.6)+sin(p.z*.039+p.x*.008);
          float f=smoothstep(-2.,2.,band+.15*sin(p.x*.23+sin(p.z*.11)*2.));
          vec3 mud=mix(vec3(.045,.22,.21),vec3(.19,.26,.19),f);
          water=mix(water-.05*glint*smoothstep(0.,.04,min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y))),mud,mask.r*.75)*(1.-.4*mask.g);
        }
        gl_FragColor = vec4(mix(water,vec3(.72,.87,.89),smoothstep(1500.,11500.,d)),1.);
        #include <colorspace_fragment>
      }`
  })
  const mesh = new T.Mesh(new T.PlaneGeometry(180000,180000),material)
  mesh.rotation.x = -Math.PI/2
  mesh.position.y = -1.4
  return mesh
}
