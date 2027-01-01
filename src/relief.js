import * as T from 'three'
import {paintCover,hillTint} from './district_cover.js'

export function makeTerrain(info, buffer, anchors=[]) {
  const {bounds:[west,north],columns,rows,step} = info
  const dm = new Uint16Array(buffer)
  if(dm.length!==columns*rows) throw Error('Incomplete terrain')
  const heights = Float32Array.from(dm,n=>n/10)
  // Match deck abutments in a short local transition. The DSM does not
  // resolve the road surface. Taper to the source outside this area.
  for(const [x,z,y,inner=72,outer=240] of anchors) {
    const col = Math.round((x-west)/step), row = Math.round((z-north)/step)
    const radius=Math.ceil(outer/step)
    for(let j=row-radius;j<=row+radius;j++) for(let i=col-radius;i<=col+radius;i++) {
      const d = Math.hypot(west+i*step-x,north+j*step-z)
      const k = j*columns+i
      heights[k] += (y-heights[k])*(1-T.MathUtils.smoothstep(d,inner,outer))
    }
  }
  // Match PlaneGeometry's SW-to-NE diagonal, including at tile seams.
  return (x,z)=>{
    const u=T.MathUtils.clamp((x-west)/step,0,columns-1)
    const v=T.MathUtils.clamp((z-north)/step,0,rows-1)
    const i=Math.min(columns-2,Math.floor(u)),j=Math.min(rows-2,Math.floor(v))
    const k=j*columns+i, a=u-i,b=v-j
    const nw=heights[k],ne=heights[k+1],sw=heights[k+columns],se=heights[k+columns+1]
    return a+b<1 ? nw*(1-a-b)+ne*a+sw*b : se*(a+b-1)+ne*(1-b)+sw*(1-a)
  }
}

export function terrainMesh(data,tile,size,elevation) {
  const surface = document.createElement('canvas')
  // Keep the narrow grass margins and walk junctions distinct at the waterfront.
  const park=tile.x===-1 && (tile.z===-1 || tile.z===0)
  const detailed = park || data.churchShore || data.river || data.channel || (tile.x===-3 && tile.z===1) || (tile.x===-7 && tile.z===-4)
  surface.width=surface.height=detailed ? 1536 : data.trees && tile.z<=-11 ? 1024 : 512
  const ctx = surface.getContext('2d')
  const x=tile.x*size,z=tile.z*size
  const factor=surface.width/size
  ctx.setTransform(factor,0,0,factor,-x*factor,-z*factor)
  function fill(polygons,color) {
    ctx.fillStyle=color
    for(const rings of polygons) {
      ctx.beginPath()
      for(const points of rings) {
        ctx.moveTo(...points[0])
        for(let i=1;i<points.length;i++) ctx.lineTo(...points[i])
        ctx.closePath()
      }
      ctx.fill('evenodd')
    }
  }
  fill(data.land,'#c6caba')
  paintCover(ctx,data.classColors,x,z,size)
  if(data.verges) fill(data.verges,'#a4bb80')
  fill(data.green,'#83b58b')
  if(data.trees) {
    // Bake ambient shade into the ground once per tile, with no shadow
    // pass or additional texture on the canopy mesh.
    const stamp=document.createElement('canvas')
    stamp.width=stamp.height=24
    const c=stamp.getContext('2d')
    const grad=c.createRadialGradient(12,12,0,12,12,12)
    grad.addColorStop(0,'#123721af')
    grad.addColorStop(.53,'#25533783')
    grad.addColorStop(1,'#295b3800')
    c.fillStyle=grad
    c.fillRect(0,0,24,24)
    for(const [x,z,r] of data.trees) {
      const d=r*(tile.z<=-11 ? .217 : .165)
      ctx.drawImage(stamp,x-d+1.6,z-d-1,d*2,d*2)
    }
  }
  // A soft contact shadow distinguishes stair flights from flat
  // paths when several steps fit into one screen pixel.
  if(data.stairs) {
    ctx.strokeStyle='rgba(79,53,35,.48)'
    ctx.lineWidth=3.3
    ctx.lineJoin='round'
    for(const {points} of data.stairs) {
      ctx.beginPath()
      ctx.moveTo(...points[0])
      for(const point of points.slice(1)) ctx.lineTo(...point)
      ctx.stroke()
    }
  }
  const colors={apron:'#a6aca5',mangrove:'#529378',wetland:'#55959b'}
  for(const layer of ['wetland','mangrove','apron']) {
    for(const [kind,,width,shape] of data.corridors) {
      if(!width && kind===layer) fill([shape],colors[kind])
    }
  }
  if(data.tails) {
    ctx.lineJoin='round'
    ctx.strokeStyle='#838584'
    for(const [,width,,pts] of data.tails) {
      ctx.lineWidth=width*.85
      ctx.beginPath()
      for(const p of pts) ctx.lineTo(...p)
      ctx.stroke()
    }
  }
  fill(data.water,'#419ba8')
  if(data.river) fill(data.river,'#3896a6')
  // Runways and taxiways follow the terrain and apron mask.
  for(const [kind,,width,shape] of data.corridors) {
    if(!width || !['runway','taxiway'].includes(kind)) continue
    ctx.lineWidth=width
    ctx.strokeStyle=kind==='runway'?'#687777':'#8b928c'
    ctx.beginPath()
    ctx.moveTo(...shape[0])
    for(const pt of shape.slice(1)) ctx.lineTo(...pt)
    ctx.stroke()
    if(kind==='runway') {
      ctx.setLineDash([24,18])
      ctx.lineWidth=3
      ctx.strokeStyle='#f5f2db'
      ctx.stroke()
      ctx.setLineDash([])
    }
  }
  // A narrower ground stripe fills sub-triangle gaps where a long road
  // ribbon crosses the crest of a hill.
  for(const [id,width,bridge,pts] of data.roads) {
    if(bridge || width<5 || data.bridgeRoads.has(id)) continue
    ctx.strokeStyle=width>=9?'#fff6da':'#f4efe2'
    ctx.lineWidth=width*.8
    ctx.lineJoin='round'
    ctx.beginPath()
    ctx.moveTo(...pts[0])
    for (const pt of pts.slice(1)) ctx.lineTo(...pt)
    ctx.stroke()
  }
  const map = new T.CanvasTexture(surface)
  map.colorSpace=T.SRGBColorSpace
  const material=new T.MeshLambertMaterial({map,alphaTest:.45})
  const geometry=groundGeometry(x,z,size,elevation)
  // Reinforce relief around Samaria without inventing roofs. Evaluate
  // the same world-space slope on both sides of every 2 km tile edge.
  if(data.classColors || (tile.x>=0 && tile.x<=1 && tile.z>=-6 && tile.z<=-4)) {
    const p=geometry.attributes.position,tints=[]
    for(let j=0;j<p.count;j++) {
      const u=p.getX(j),v=p.getZ(j)
      const fade=1-T.MathUtils.smoothstep(Math.hypot(u-2827,v+8969),720,1100)
      const slope=(elevation(u-25,v-25)-elevation(u+25,v+25))/50
      const local=hillTint(u,v,elevation)
      const shade=local*(1-fade)+T.MathUtils.clamp(.24+slope*1.45,.02,.62)*fade
      tints.push(1-shade,1-shade*.82,1-shade*.88)
    }
    geometry.setAttribute('color',new T.Float32BufferAttribute(tints,3))
    material.vertexColors=true
  }
  const mesh=new T.Mesh(geometry,material)
  mesh.receiveShadow=true
  mesh.userData.surface=true
  return mesh
}

// Replace cells locally without paying for a dense grid over entire tiles.
export function groundGeometry(x,z,size,elevation) {
  const pos=[],uv=[],indices=[],ids=new Map()
  function index(a,b) {
    const key=(a-x)*(size+1)+(b-z)
    if(ids.has(key)) return ids.get(key)
    const id=pos.length/3
    ids.set(key,id)
    pos.push(a,elevation.vertex?elevation.vertex(a,b):elevation(a,b),b)
    uv.push((a-x)/size,1-(b-z)/size)
    return id
  }
  for(let i=x;i<x+size;i+=50) for(let j=z;j<z+size;j+=50) {
    const step=elevation.step?.(i,j) ?? (elevation.refined?.(i,j)?5:50)
    for(let a=i;a<i+50;a+=step) for(let b=j;b<j+50;b+=step) {
      const nw=index(a,b),ne=index(a+step,b),sw=index(a,b+step),se=index(a+step,b+step)
      indices.push(nw,sw,ne,sw,se,ne)
    }
  }
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
  g.setIndex(indices)
  g.computeVertexNormals()
  return g
}
