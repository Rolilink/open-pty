// Plan coordinates are metres in a common site frame. East is 10 degrees
// below +X when looking down at the plan with the nave running up the page.
export const yaw = Math.PI / 18
const origin = [9.0067, -79.48525]
const scale = [110601, 109967]

export const rubble = 0x938779
export const cut = 0xb29d80
export const brick = 0xa75d43
export const core = 0x68594b
const stones = [0x82786a, 0x786e64, 0xae9e89, 0xb4a996, 0x766558, 0x9c9181]

// Counterclockwise opening. rise=0 for a lintel, width/2 for a round arch.
export function opening(x, sill, width, spring, rise = 0, n = 10) {
  const r = width / 2
  const loop = [[x-r,sill], [x+r,sill], [x+r,spring]]
  if (rise) for (let i=1; i<n; i++) {
    const a = Math.PI*i/n
    loop.push([x+r*Math.cos(a), spring+rise*Math.sin(a)])
  }
  loop.push([x-r,spring])
  return loop
}

export function masonry(T,map) {
  const positions = [], colors = [], indices = [], uv = []
  const plain=0.5/map.image.width
  const palette = new Map()
  let frame = [0, 0, 1, 0]
  let seed = 1519
  function rand() {
    seed = seed * 16807 % 2147483647
    return seed / 2147483647
  }

  // Change the local axis to follow a wall. Its left end is u=0.
  function along([x,z], [x1,z1], draw) {
    const old = frame
    const length = Math.hypot(x1-x,z1-z)
    frame = [x,z,(x1-x)/length,(z1-z)/length]
    draw(length)
    frame = old
  }

  // Hard edges between faces. A little contact darkening at ground level
  // remains visible when the directional shadow map covers the whole city.
  function vertices(color, points, light=1, texture=null) {
    if (!palette.has(color)) palette.set(color,new T.Color(color))
    const {r,g,b} = palette.get(color)
    const [x,z,c,s] = frame
    const base = positions.length/3
    for (const [u,y,v] of points) {
      positions.push(x+u*c-v*s,y,z+u*s+v*c)
      if (texture==='wall') uv.push((x+z+u)/5.8,y/5.8)
      else if (texture==='end') uv.push(v/5.8,y/5.8)
      else if (texture==='cap') uv.push(u/5.8,v/5.8)
      else uv.push(plain,plain)
      const f = light*(0.68+0.32*Math.min(y/1.5,1))
      colors.push(r*f,g*f,b*f)
    }
    return base
  }

  function face(color, points, light=1, texture=null) {
    const base = vertices(color,points,light,texture)
    for (let i=2; i<points.length; i++) indices.push(base, base+i-1, base+i)
  }

  function block(color,x,y,z,w,h,d) {
    const l=x-w/2, r=x+w/2, f=z+d/2, b=z-d/2, t=y+h
    face(color,[[l,y,f],[r,y,f],[r,t,f],[l,t,f]])
    face(color,[[r,y,b],[l,y,b],[l,t,b],[r,t,b]])
    face(color,[[r,y,f],[r,y,b],[r,t,b],[r,t,f]])
    face(color,[[l,y,b],[l,y,f],[l,t,f],[l,t,b]])
    face(color,[[l,t,f],[r,t,f],[r,t,b],[l,t,b]],1.08)
    if (y>0) face(color,[[l,y,b],[r,y,b],[r,y,f],[l,y,f]],0.71)
  }

  // Extrude a vertical polygon with through openings. On the tower, miter
  // the ends into the next side instead of leaving overlapping corner faces.
  function panel(color, outline, holes, front, back, miter=false) {
    const loops = [outline,...holes]
    const points = loops.flat()
    const atFront = points.map(([x,y])=>[x,y,front])
    const atBack = points.map(([x,y],i)=>{
      if (miter && i<outline.length) x *= back/front
      return [x,y,back]
    })
    // The miter can change the diagonals around an opening. Triangulate
    // the inner contour independently to avoid folded interior triangles.
    function fill(points,inward) {
      const base=vertices(color,points,inward ? (miter ? 0.59 : 1.1) : 1.21,'wall')
      let offset=0
      const paths=loops.map(loop=>loop.map(()=>{
        const [x,y]=points[offset++]
        return new T.Vector2(x,y)
      }))
      for (const [a,b,c] of T.ShapeUtils.triangulateShape(paths[0],paths.slice(1))) {
        if (inward) indices.push(base+c,base+b,base+a)
        else indices.push(base+a,base+b,base+c)
      }
    }
    fill(atFront,false)
    fill(atBack,true)
    let start = 0
    for (const loop of loops) {
      for (let i=0; i<loop.length; i++) {
        const a=start+i, b=start+(i+1)%loop.length
        if (loop===outline) {
          if (miter && atFront[a][0]===atFront[b][0]) continue
          const vertical=Math.abs(atFront[a][1]-atFront[b][1])>Math.abs(atFront[a][0]-atFront[b][0])
          face(color,[atFront[b],atFront[a],atBack[a],atBack[b]],1.05+rand()*0.32,vertical?'end':'cap')
        } else {
          face(core,[atFront[a],atFront[b],atBack[b],atBack[a]],1.05+rand()*0.22,'end')
        }
      }
      start += loop.length
    }
  }

  // Radial brick or stone voussoirs on the outer face of an arch.
  function arch(x,y,r,rise,width,z,count,stone=brick) {
    const point = (i,w) => {
      const a=i*Math.PI/count
      return [x+(r+w)*Math.cos(a),y+(rise+w)*Math.sin(a),z]
    }
    for (let i=0; i<count; i++) {
      const depth = width*(0.89+rand()*0.18)
      face(stone,[point(i,0),point(i,depth),point(i+1,depth),point(i+1,0)],0.72+rand()*0.55)
    }
  }

  // A profile gives successive crest heights at equal intervals along the
  // survey line. Keep abrupt changes and roughen the intervening stonework.
  function ruin(a,b,d,profile,holes=[],color=rubble) {
    along(a,b,length=>{
      const crest = []
      const step = length/(profile.length-1)
      for(let i=1; i<profile.length; i++) {
        const change=profile[i]-profile[i-1]
        const n=Math.max(Math.ceil(step/0.78),Math.ceil(Math.abs(change)/0.76))
        for (let j=0; j<n; j++) {
          const t=j/n, y=profile[i-1]*(1-t)+profile[i]*t
          const u=step*(i-1+t)
          const h=y+(rand()-0.5)*Math.min(0.55,y*0.35)
          crest.push([u,h])
          // Exposed breaks descend in ledges, especially on the high
          // fragments. Short flats keep each missing course legible.
          if (Math.abs(change)/n>0.39) {
            crest.push([u+step*(0.32+rand()*0.44)/n,h+0.11*(rand()-0.5)])
          }
        }
      }
      crest.push([length,profile.at(-1)])
      panel(color,[[0,0],[length,0],...crest.slice().reverse()],holes,d/2,-d/2)
      for (let i=1; i<crest.length; i++) {
        const [x0,h0]=crest[i-1], [x1,h1]=crest[i]
        const h=Math.min(h0,h1)
        if (rand()<0.42 && h>0.4 && x1-x0>0.35 && Math.abs(h0-h1)<0.52) {
          const x=(x0+x1)/2, y=(h0+h1)/2, w=(x1-x0)*0.48
          const v=d*(rand()-0.5)*0.34
          const peak=[x+(rand()-0.5)*w,y+0.12+rand()*0.19,v+0.18*rand()]
          const base=[[x-w,y-0.18,v+d*0.31],[x+w,y-0.18,v+d*0.3],
            [x+w*0.8,y-0.18,v-d*0.31],[x-w,y-0.18,v-d*0.31]]
          for(let j=0; j<4; j++) face(stones[Math.floor(rand()*stones.length)],
            [base[j],base[(j+1)%4],peak])
        }
      }
    })
  }

  function finish(name) {
    const geometry=new T.BufferGeometry()
    geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3))
    geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3))
    geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
    geometry.setIndex(indices)
    geometry.rotateY(yaw)
    geometry.computeBoundingBox()
    const center=geometry.boundingBox.getCenter(new T.Vector3())
    geometry.translate(-center.x,0,-center.z)
    geometry.computeVertexNormals()
    geometry.computeBoundingSphere()
    const mesh=new T.Mesh(geometry,new T.MeshStandardMaterial({map,vertexColors:true,roughness:0.98}))
    mesh.castShadow=mesh.receiveShadow=true
    const object=new T.Group()
    object.name=name
    object.add(mesh)
    return {name,object,lat:origin[0]-center.z/scale[0],lon:origin[1]+center.x/scale[1],
      heightM:Math.round(geometry.boundingBox.max.y*1000)/1000,heightBasis:'Model estimate'}
  }
  return {face,block,along,arch,panel,ruin,finish,rand}
}
