import { masonry } from './geometry.js'

// Puente Centenario, Culebra Cut. Original geometry, X east, Y above sea
// level, Z south. Horizontal units match scripts/city.py.
// Alignment and endpoints © OpenStreetMap contributors (ODbL 1.0)
// https://www.openstreetmap.org/copyright via Geofabrik Panama 2026-12-26.
// Wikimedia licenses: https://creativecommons.org/licenses/by-sa/4.0/
// https://creativecommons.org/licenses/by/2.0/ https://creativecommons.org/licenses/by/3.0/
// https://creativecommons.org/licenses/by-sa/2.0/ https://creativecommons.org/licenses/by-sa/3.0/
// Terrain sanity check only: Copernicus WorldDEM-30 © DLR e.V. 2010-2014
// and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS
// by the European Union and ESA; all rights reserved.
// The two motorway ways run in opposite directions. Preserve node order.
const roads = [147612784, 147612785]
const ends = [
  [-79.6321340, 9.0345524], [-79.6384008, 9.0273984],
  [-79.6382851, 9.0273148], [-79.6320098, 9.0344450]
]
const east = 109967, north = 110601
const lon = ends.reduce((sum,p)=>sum+p[0],0)/4
const lat = ends.reduce((sum,p)=>sum+p[1],0)/4
const commons = 'https://commons.wikimedia.org/wiki/File:'
const sources = [
  ...[...roads,974370432,603141917].map(id=>'https://www.openstreetmap.org/way/'+id),
  // Wikipedia contributors, CC BY-SA 4.0. Length 1,052 m, width 34.10 m,
  // 420 m main span, six lanes, 184 m pylons and 80 m navigation clearance.
  'https://de.wikipedia.org/wiki/Puente_Centenario',
  'https://en.wikipedia.org/wiki/Centennial_Bridge,_Panama',
  'https://en.wikipedia.org/wiki/Culebra_Cut',
  // Wikimedia Commons. Reference only, no photo data or textures.
  commons+'Centennial_Bridge.jpg', // Cracker Ken, CC BY 2.0
  commons+'Centennial_Bridge_in_Panama.JPG', // Jean-Philippe Boulet, CC BY 3.0
  commons+'Puente_Centenario_desde_arriba.jpg', // Edward Ortiz, CC BY-SA 4.0
  commons+'Puente_Centenario_sobre_el_Canal_de_Panam%C3%A1.JPG', // GQuirosR, CC BY-SA 3.0
  commons+'Centennial_Bridge_Panama_Canal.jpg', // Gregg Sloan, CC BY-SA 2.0
  commons+'PUENTE_CENTENARIO_PANAMA_2008.jpg' // IMAGEN09, CC BY-SA 2.0
]

const concrete = 0xd9d6ca, shadow = 0xa9a79f, asphalt = 0x53585d
const sheath = 0xf9f8f1, pylon = 0xf4f1e8, steel = 0x79848a, white = 0xf7f4dd
// Treat the published pylon dimension as rising from nominal canal level.
// The resulting top elevation and the two road grades are model estimates.
const water = 26, top = water+184, tieIn = 104
const halfWidth = 17.05, depth = 4, crest = 590

function alignment(T) {
  const [neLeft,swLeft,swRight,neRight] = ends.map(([x,y])=>
    new T.Vector3((x-lon)*east,0,(lat-y)*north))
  const start = swLeft.clone().lerp(swRight,0.5)
  const end = neLeft.clone().lerp(neRight,0.5)
  // Mean of both ways resampled by distance from the SW end. Only the
  // first 210 m curve. Retain the mapped ~1,049 m run for exact tie-ins.
  const bend = start.clone().add(new T.Vector3(130.94,0,-163.74))
  const tangent = end.clone().sub(bend).normalize()
  const curve = new T.CubicBezierCurve3(start,
    start.clone().add(new T.Vector3(36.575,0,-59.685)),
    bend.clone().addScaledVector(tangent,-70),bend)
  const length = 210+bend.distanceTo(end)
  const first = swRight.clone().sub(swLeft).normalize()
  const last = neRight.clone().sub(neLeft).normalize()
  const swOffset = start.distanceTo(swRight), neOffset = end.distanceTo(neRight)

  // Estimated vertical curve. Nominal 26 m canal
  // surface + 80 m clearance + 4 m box girder + 0.5 m crown allowance.
  function grade(s) {
    const t = Math.abs(s-crest)/(s<crest ? crest : length-crest)
    return 110.5-(110.5-tieIn)*t**3
  }
  function section(s) {
    const p = s<210 ? curve.getPoint(s/210) : bend.clone().addScaledVector(tangent,s-210)
    const d = s<210 ? curve.getTangent(s/210) : tangent
    const r = new T.Vector3(-d.z,0,d.x)
    // Follow the actual end cuts, including the slightly skew SW joint.
    if (s<55) r.lerp(first,1-s/55).normalize()
    if (length-s<55) r.lerp(last,1-(length-s)/55).normalize()
    const y = grade(s)
    // OSM half-separation grows from 7.86 to 9.3 m through the bend.
    // Taper just the reservation, keeping the six 3.6 m lanes continuous.
    const t = Math.min(1,s/210)
    const axis = s<210 ? swOffset+(9.3-swOffset)*t*t :
      9.3+(neOffset-9.3)*(s-210)/(length-210)
    return {p,r,y,axis,point:(offset,h=0)=>[p.x+r.x*offset,y+h,p.z+r.z*offset]}
  }
  return {length,section}
}

function deck(g, {length,section}) {
  // Cross sections run from left to right over the top, then back below.
  const cuts = []
  for (let s=0;s<length;s+=s<210?10:20) cuts.push(section(s))
  cuts.push(section(length))
  function sweep(color,profile,solid=false,side=0) {
    const rings = cuts.map(c=>profile.map(([x,h])=>c.point(x+side*c.axis,h)))
    for (let i=1;i<rings.length;i++) {
      const a = rings[i-1], b = rings[i]
      for (let j=0;j<profile.length-(solid?0:1);j++) {
        const k = (j+1)%profile.length
        g.face(color,a[j],a[k],b[k],b[j])
      }
    }
    if (solid) {
      g.face(color,...rings[0].slice().reverse())
      g.face(color,...rings.at(-1))
    }
  }
  // Share the top edge with the asphalt instead of layering two nearly
  // coplanar surfaces. The four tie-in vertices are exact way endpoints.
  sweep(concrete,[[halfWidth,0],[halfWidth,-0.72],[11,-1.32],[8,-depth],
    [-8,-depth],[-11,-1.32],[-halfWidth,-0.72],[-halfWidth,0]])
  const paving = cuts.map(c=>[-halfWidth,-c.axis,c.axis,halfWidth].map(x=>c.point(x)))
  for (let i=1;i<paving.length;i++) {
    const a=paving[i-1], b=paving[i]
    for (let j=0;j<3;j++) g.face(asphalt,a[j],a[j+1],b[j+1],b[j])
  }
  for (const [c,sign] of [[cuts[0],-1],[cuts.at(-1),1]]) {
    for (const part of [[[-halfWidth,0],[halfWidth,0],[halfWidth,-0.72],[-halfWidth,-0.72]],
      [[-halfWidth,-0.72],[halfWidth,-0.72],[11,-1.32],[-11,-1.32]],
      [[-11,-1.32],[11,-1.32],[8,-depth],[-8,-depth]]]) {
      const cap = part.map(([x,h])=>c.point(x,h))
      g.face(shadow,...(sign<0 ? cap.reverse() : cap))
    }
  }
  const median = cuts.map(c=>[c.point(6.42-c.axis,0.2),c.point(c.axis-6.42,0.2)])
  for (let i=1;i<median.length;i++) {
    const [a,b]=median[i-1], [d,c]=median[i]
    g.face(shadow,a,b,c,d)
  }
  for (const side of [-1,1]) {
    for (const [x,track] of [[-6.28*side,side],[16.77*side,0]]) {
      sweep(concrete,[[x-0.28,0],[x-0.16,0.99],[x+0.16,0.99],[x+0.28,0]],true,track)
    }
    for (const offset of [-5.4,5.4]) {
      const x = side*offset
      sweep(offset<0?0xffcd58:white,[[x-0.115,0.055],[x+0.115,0.055]],false,side)
    }
    for (let s=4;s<length-5;s+=13) {
      const a=section(s), b=section(s+4.5)
      for (const offset of [-1.8,1.8]) {
        const x=side*(a.axis+offset), u=side*(b.axis+offset)
        g.face(white,a.point(x-0.1,0.07),a.point(x+0.1,0.07),
          b.point(u+0.1,0.07),b.point(u-0.1,0.07))
      }
    }
  }
}

// Solid stays keep their silhouettes in profile and when viewed from above.
function stay(T,g,from,to,radius,offsets) {
  const a = new T.Vector3(...from), b = new T.Vector3(...to)
  const d = b.clone().sub(a).normalize()
  const u = new T.Vector3(-d.z,0,d.x).normalize()
  const v = d.clone().cross(u)
  const ring = Array.from({length:6},(_,i)=>{
    const t = i*Math.PI/3
    return u.clone().multiplyScalar(radius*Math.cos(t)).addScaledVector(v,radius*Math.sin(t))
  })
  for (let i=0;i<ring.length;i++) {
    const m=ring[i], n=ring[(i+1)%ring.length]
    g.face(sheath,a.clone().add(m).toArray(),a.clone().add(n).toArray(),
      b.clone().add(n).toArray(),b.clone().add(m).toArray())
    for (const point of [m,n,n,m]) point.toArray(offsets,offsets.length)
  }
}

const towers = [400,820]

function cables(T,g,{section}) {
  // A single median plane, four semi-fans. 32 stays counted in the
  // clear main fan in Cracker Ken's side view. Mirrored count, spacing,
  // back spans, anchor elevations and 160–200 mm diameters estimated.
  const offsets=[]
  for (const station of towers) for (const side of [-1,1]) {
    const main = (station===towers[0])===(side===1)
    const root = section(station+side*3.3)
    for (let i=0;i<32;i++) {
      const f=i/31
      const foot = section(station+side*(19+f*(main?184:178)))
      stay(T,g,root.point(0,top-6-54*(1-f)-root.y),foot.point(0,-0.3),0.08+0.02*f,offsets)
    }
  }
  return offsets
}

// At channel distance a projected stay can fall between pixel samples.
// Aim for 0.8 px there, leaving close views and the physical mesh unchanged.
function filterStays(T,mesh,offsets) {
  const radial = new Float32Array(mesh.geometry.attributes.position.count*3)
  radial.set(offsets) // Cable faces come first. Other vertices have zero offset.
  mesh.geometry.setAttribute('stayOffset',new T.BufferAttribute(radial,3))
  const size = new T.Vector2()
  mesh.onBeforeRender = renderer=>renderer.getDrawingBufferSize(size)
  mesh.material.onBeforeCompile = shader=>{
    shader.uniforms.stayViewport = {value:size}
    shader.vertexShader = 'attribute vec3 stayOffset; uniform vec2 stayViewport;\n'+
      shader.vertexShader.replace('#include <begin_vertex>',`
        #include <begin_vertex>
        float viewDepth = -(modelViewMatrix * vec4(position,1.)).z;
        float minRadius = 0.8 * viewDepth / (stayViewport.y * projectionMatrix[1][1]);
        transformed += stayOffset * clamp(minRadius/max(length(stayOffset),0.08)-1.,0.,2.25);
      `)
  }
}

// Slight taper and chamfered corners inferred from the side and canal views.
// Both halves retain their base footprint and the narrow vertical reveal.
function shaft(g,base,height,width,length,taper) {
  const ring = (y,scale)=>{
    const x=width*scale/2, z=length*scale/2, bevel=0.17*x, joint=0.1*x
    return [[-x,y,z-bevel],[-x+bevel,y,z],[x-bevel,y,z],[x,y,z-bevel],
      [x,y,joint],[x,y,-joint],[x,y,-z+bevel],[x-bevel,y,-z],
      [-x+bevel,y,-z],[-x,y,-z+bevel],[-x,y,-joint],[-x,y,joint]]
  }
  const bottom=ring(base,1), cap=ring(base+height,taper)
  for (let i=0;i<cap.length;i++) {
    const j=(i+1)%cap.length
    g.face(i===4||i===10 ? shadow : pylon,bottom[i],bottom[j],cap[j],cap[i])
  }
  g.face(pylon,...cap.filter((_,i)=>i%6<4))
}

function supports(g,{length,section}) {
  function at(s,draw) {
    const {p,r,y,axis} = section(s)
    g.turn(p.x,p.z,-Math.atan2(r.z,r.x)*180/Math.PI,()=>draw(y,axis))
  }
  // Canal centerline crosses near station 605. Allow for the west bank
  // setback. Footings below the nominal water datum extend into terrain.
  for (const station of towers) {
    at(station,y=>{
      g.block(shadow,0,0,0,12,water,15)
      shaft(g,water,y-water-depth+0.25,8.5,10.2,0.91)
      shaft(g,y-depth,top-y+depth,5.2,7.8,0.9)
    })
  }
  // Estimated approach pier spacing and median lights.
  for (const s of [5,53,101,149,201,length-31,length-5]) at(s,y=>{
    for (const x of [-4.8,4.8]) g.block(concrete,x,0,0,3.3,y-depth-2,4.2)
    g.block(shadow,0,y-depth-2,0,15.5,2.24,5.8)
  })
  for (let s=18;s<length-8;s+=34) {
    if (towers.some(t=>Math.abs(s-t)<8)) continue
    at(s,(y,axis)=>{
      for (const side of [-1,1]) {
        const x = side*(axis-7)
        g.block(steel,x,y+0.18,0,0.18,5.75,0.18)
        g.block(white,x,y+5.93,0,0.54,0.43,0.54)
      }
    })
  }
}

export function build(THREE) {
  const road = alignment(THREE)
  const g = masonry(THREE,0)
  const offsets = cables(THREE,g,road)
  deck(g,road)
  supports(g,road)
  const name = 'Puente Centenario'
  const object = g.finish(name)
  filterStays(THREE,object.children[0],offsets)
  return [{name,lat,lon,object,heightM:top,heightBasis:'Model estimate',
    sources:[...sources],replacesRoads:[...roads],
    deckEnds:ends.map(([x,y])=>[x,y,tieIn])}]
}
