import * as T from 'three'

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
  const detailed = (tile.x===-3 && tile.z===1) || (tile.x===-7 && tile.z===-4)
  surface.width=surface.height=detailed ? 1536 : 512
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
  fill(data.green,'#83b58b')
  const colors={apron:'#a6aca5',mangrove:'#529378',wetland:'#55959b'}
  for(const layer of ['wetland','mangrove','apron']) {
    for(const [kind,,width,shape] of data.corridors) {
      if(!width && kind===layer) fill([shape],colors[kind])
    }
  }
  fill(data.water,'#419ba8')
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
  const geometry=new T.PlaneGeometry(size,size,size/50,size/50)
  geometry.rotateX(-Math.PI/2)
  geometry.translate(x+size/2,0,z+size/2)
  const points=geometry.attributes.position
  for(let i=0;i<points.count;i++) points.setY(i,elevation(points.getX(i),points.getZ(i)))
  geometry.computeVertexNormals()
  const mesh=new T.Mesh(geometry,material)
  mesh.receiveShadow=true
  mesh.userData.surface=true
  return mesh
}
